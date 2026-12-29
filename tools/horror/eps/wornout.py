"""Nightmare Minutes EP112, told: my sister never gets out of bed, and every morning her shoes are worn through.
Rule for the pictures: RASPBERRY belongs only to what is being worn out (her dancing shoes, the wheels of my skates). Upstairs is cream, moss and wood; below is silver, ink and candle light."""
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


SHOTS = (("0", "shoes1-0.32", "hook"), ("shoes1-0.32", "a2-0.16", "hole"), ("a2-0.16", "b1-0.16", "eye"),
         ("b1-0.16", "asleep1-0.62", "share"), ("asleep1-0.62", "b2-0.16", "asleep"), ("b2-0.16", "o1-0.16", "earm"), ("o1-0.16", "went1-0.16", "knock"), ("went1-0.16", "o2-0.16", "went"),
         ("o2-0.16", "o3-0.18", "jump"), ("o3-0.18", "trees1-0.40", "down"), ("trees1-0.40", "o4-0.18", "trees"), ("o4-0.18", "s1-0.18", "water"), ("s1-0.18", "o5-0.16", "heavy"), ("o5-0.16", "p1-0.40", "only"),
         ("p1-0.40", "wait1-0.72", "side"), ("wait1-0.72", "p2-0.18", "waiting"), ("p2-0.18", "wore2-0.72", "long"), ("wore2-0.72", "p3-0.20", "feet"),
         ("p3-0.20", "s2-0.14", "why"), ("s2-0.14", "s3-0.20", "up"), ("s3-0.20", "p4-0.16", "thru"), ("p4-0.16", "q1-0.30", "used"),
         ("q1-0.30", "q2-0.20", "bike"), ("q2-0.20", "midn1-0.40", "stay"), ("midn1-0.40", "0+71.62", "midn"), ("0+71.62", "q3-0.22", "knocks"), ("q3-0.22", "r1-0.30", "below"),
         ("r1-0.30", "out1-0.42", "gone"), ("out1-0.42", "r2-0.34", "wheels"), ("r2-0.34", "held1-0.34", "seen"), ("held1-0.34", "next2-0.10", "held"), ("next2-0.10", "r3-0.22", "all"),
         ("r3-0.22", "two1-0.24", "dizzy"), ("two1-0.24", "r4-0.22", "sit"), ("r4-0.22", "t1-0.12", "bow"), ("t1-0.12", "u1-0.26", "tomo"),
         ("u1-0.26", "u2-0.20", "week"), ("u2-0.20", "u3-0.22", "eight"), ("u3-0.22", "end", "wear"))

ROOM = ("hook", "hole", "eye", "share", "asleep", "earm", "knock", "went", "jump", "bike", "stay", "midn", "knocks", "below", "gone", "wheels", "week", "eight", "wear")
LAKE = ("trees", "water", "heavy", "only", "side")
HALL = ("waiting", "long", "feet", "why", "up", "thru", "used", "seen", "held", "all", "dizzy", "sit", "bow", "tomo")
KNOCKS = (71.78, 72.20, 72.62)                                  # three times, from below
TAPS = (17.84, 18.24, 18.64)                                    # and hers
SX, WX, HY, FL = 40.0, 200.0, 34.0, 0.90                        # the cut house, the lake, the hall, its floor
DOWN = ((23.70, -1.15), (24.80, -2.05), (25.80, -4.60), (27.40, -8.30))      # how deep she is, and when
LAND = 30.98                                                    # when the water takes her bed
RIDE_Y = -4.0                                                   # where on the lake that is


def curve(t, P):
    """A smooth way through (time, value)."""
    import dstage
    import numpy as np
    return float(dstage.pchip(np.array([a for a, _ in P], float), np.array([[b] for _, b in P], float), t)[0])


def bedpath(t):
    """Her bed on (or over) the lake: how far along it (y of its head end is 2.2 behind), how high."""
    y = RIDE_Y + 0.42 * max(0.0, t - LAND - 0.4) * ease(t, LAND + 0.2, LAND + 1.4)
    z = curve(max(26.9, min(LAND, t)), ((26.9, 10.4), (28.4, 6.9), (29.8, 3.7), (LAND, -0.10)))
    if t > LAND:
        u = t - LAND
        z = -0.28 + 0.18 * math.exp(-3.2 * u) * math.cos(6.0 * u) + 0.012 * math.sin(1.9 * u) * min(1.0, u)
    return y, z


R_ = 3.9                                                        # the round we skate


def track(s):
    """Place and heading after s metres of the round: x, y (world), the turn of somebody who looks ahead."""
    a = -2.2 + s / R_
    return WX + R_ * math.cos(a), HY + R_ * math.sin(a), a + math.pi


def rolled(T, t):
    """Metres I have skated."""
    return 2.45 * (t - T("held1") + 0.34)


def shot(T, t):
    for a, b, n in SHOTS:
        if t < T(b) - 1e-6:
            return n, T(a), T(b)
    a, b, n = SHOTS[-1]
    return n, T(a), T(b)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="wornout"))
    down, lake, ring = [], [], []
    a, b = T("o3-0.18"), T("trees1-0.40")
    n = 14
    for i in range(n + 1):
        t = a + (b - 0.002 - a) * i / n
        z = curve(t, DOWN)
        down.append((f"0+{t:.4f}", (SX + 0.35 - 0.5 * i / n, -5.6, z + 0.75), (SX, 1.2, z + 0.42), 25.5))
    a, b = T("s1-0.18"), T("o5-0.16")
    for i in range(5):
        t = a + (b - 0.002 - a) * i / 4
        y, z = bedpath(t)
        lake.append((f"0+{t:.4f}", (WX + 0.62 - 0.05 * i, y + 1.55 - 0.05 * i, 0.98), (WX + 0.03, y - 0.95, 0.62), 36 + 0.6 * i))
    a, b = T("held1-0.34"), T("next2-0.10")
    for i in range(7):
        t = a + (b - 0.002 - a) * i / 6
        s_ = rolled(T, t)
        x, y, _ = track(s_ + 2.15)
        X, Y, _ = track(s_ - 0.25)
        c = 0.93
        ring.append((f"0+{t:.4f}", (WX + (x - WX) * c, HY + (y - HY) * c, FL + 1.22), (X, Y, FL + 1.10), 27))
    A = dict(
        hook=[("0", (0.16, -0.62, 1.12), (-0.80, 1.34, 0.70), 26), ("worn1-2.2", (0.12, -0.70, 0.86), (-0.74, 1.26, 0.60), 26), ("1", (0.04, -0.52, 0.42), (-0.52, 0.98, 0.30), 28)],
        hole=[("0", (-0.02, 0.18, 1.26), (-0.36, 0.86, 1.03), 40), ("1", (-0.06, 0.24, 1.24), (-0.36, 0.86, 1.05), 44)],
        eye=[("0", (0.15, -0.72, 1.15), (0.13, 0.30, 1.13), 46), ("1", (0.14, -0.62, 1.155), (0.126, 0.30, 1.150), 74)],
        share=[("0", (0.10, -2.30, 2.36), (0.0, 1.30, 0.26), 21.5), ("1", (0.04, -2.06, 2.28), (-0.02, 1.36, 0.30), 22.5)],
        asleep=[("0", (1.92, 0.86, 1.22), (0.90, 1.64, 0.96), 27), ("1", (1.86, 0.98, 1.18), (0.94, 1.64, 0.97), 32)],
        earm=[("0", (1.40, 0.44, 1.42), (1.04, 1.62, 1.00), 34), ("1", (1.32, 0.60, 1.36), (1.04, 1.62, 1.01), 40)],
        knock=[("0", (0.22, 0.34, 0.98), (-0.72, 1.46, 0.70), 28), ("1", (0.12, 0.50, 0.94), (-0.70, 1.46, 0.70), 32)],
        went=[("0", (0.98, 0.42, 1.18), (-0.98, 1.24, 0.52), 21), ("1", (0.72, 0.52, 1.24), (-0.98, 1.20, -0.42), 21)],
        jump=[("0", (0.62, 0.05, 2.42), (-0.86, 1.22, -0.10), 17), ("1", (0.30, 0.25, 2.36), (-0.96, 1.22, -0.70), 17)],
        down=down,
        trees=[("0", (WX + 3.3, -10.6, 11.0), (WX, -5.0, 10.6), 27), ("0+28.5", (WX + 3.2, -11.0, 6.6), (WX, -5.0, 7.2), 27), ("1", (WX + 3.0, -11.4, 2.7), (WX, -5.0, 3.6), 26)],
        water=[("0", (WX + 2.0, -0.7, 0.62), (WX, -5.1, 2.30), 27), ("0+30.95", (WX + 1.9, -0.7, 0.62), (WX, -5.1, 0.66), 31), ("1", (WX + 1.6, -0.6, 0.66), (WX, -4.6, 0.58), 34)],
        heavy=lake,
        only=[("0", (WX + 2.0, -11.6, 4.1), (WX - 0.3, 4.0, 0.3), 27), ("1", (WX + 1.2, -10.8, 4.9), (WX - 0.3, 6.0, 0.3), 27)],
        side=[("0", (WX + 1.15, 8.9, 1.95), (WX + 0.1, 30, 3.0), 25), ("1", (WX + 0.95, 10.4, 1.80), (WX + 0.1, 32, 3.2), 28)],
        waiting=[("0", (WX + 0.9, 19.4, 1.55), (WX, 27.2, FL + 1.10), 40), ("1", (WX + 0.5, 21.6, 1.75), (WX, 27.2, FL + 1.18), 42)],
        long=[("0", (WX - 1.5, 29.3, FL + 1.42), (WX + 0.02, 33.3, FL + 1.32), 36), ("1", (WX - 0.2, 29.4, FL + 1.38), (WX + 0.02, 33.3, FL + 1.32), 38)],
        feet=[("0", (WX + 0.25, 29.6, FL + 1.20), (WX + 0.05, 33.2, FL + 1.20), 38), ("wore2+0.05", (WX + 0.25, 29.7, FL + 0.70), (WX + 0.06, 33.2, FL + 0.72), 40), ("feet1-0.06", (WX + 0.2, 29.8, FL + 0.17), (WX + 0.07, 33.2, FL + 0.32), 43), ("1", (WX + 0.15, 30.0, FL + 0.16), (WX + 0.07, 33.2, FL + 0.31), 45)],
        why=[("0", (WX + 1.75, 23.0, FL + 1.02), (WX + 1.74, 27.2, FL + 0.90), 32), ("1", (WX + 1.80, 23.5, FL + 1.04), (WX + 1.78, 27.2, FL + 0.94), 34)],
        up=[("0", (WX + 2.18, 26.02, FL + 1.10), (WX + 0.98, 26.80, FL + 1.27), 40), ("1", (WX + 2.02, 26.12, FL + 1.12), (WX + 0.98, 26.80, FL + 1.29), 47)],
        thru=[("0", (WX + 0.42, 25.15, FL + 0.44), (WX + 0.64, 27.7, FL + 0.76), 35), ("1", (WX + 0.40, 25.50, FL + 0.44), (WX + 0.66, 27.7, FL + 0.74), 38)],
        used=[("0", (WX + 1.00, 25.5, FL + 1.16), (WX + 0.98, 27.6, FL + 1.16), 36), ("looked1+0.30", (WX + 1.00, 25.5, FL + 1.12), (WX + 0.92, 27.6, FL + 1.10), 37), ("used1-0.10", (WX + 0.80, 24.75, FL + 0.30), (WX + 0.62, 28.4, FL + 0.66), 29), ("1", (WX + 0.78, 24.85, FL + 0.28), (WX + 0.56, 28.4, FL + 0.64), 30)],
        bike=[("0", (0.44, -0.98, 1.50), (-0.80, 0.92, 0.66), 23), ("1", (0.30, -0.78, 1.44), (-0.80, 0.94, 0.70), 24.5)],
        stay=[("0", (-0.10, -2.30, 2.32), (0.0, 1.34, 0.28), 21.5), ("1", (-0.04, -2.10, 2.26), (0.0, 1.38, 0.30), 22.3)],
        midn=[("0", (1.62, 0.52, 1.20), (0.66, 1.80, 0.96), 27), ("1", (1.52, 0.66, 1.16), (0.72, 1.80, 0.97), 30)],
        knocks=[("0", (0.02, -1.00, 0.26), (-0.86, 0.80, 0.26), 23), ("1", (-0.02, -0.94, 0.25), (-0.86, 0.80, 0.26), 24)],
        below=[("0", (-0.02, -0.98, 0.16), (-0.04, 1.60, 0.72), 17.5), ("1", (-0.02, -0.80, 0.16), (-0.04, 1.60, 0.74), 18.5)],
        gone=[("0", (-0.78, -0.55, 0.66), (0.50, 0.78, 0.66), 26), ("1", (-0.66, -0.40, 0.62), (0.50, 0.78, 0.64), 29)],
        wheels=[("0", (-0.58, 0.34, 1.16), (0.56, 1.00, 1.02), 31), ("1", (-0.50, 0.38, 1.14), (0.56, 1.00, 1.03), 34)],
        seen=[("0", (WX + 0.55, 28.6, FL + 0.92), (WX, 35.5, FL + 0.92), 27), ("1", (WX + 0.35, 28.9, FL + 0.80), (WX, 33.5, FL + 0.86), 28)],
        held=ring,
        all=[("0", (WX + 0.6, 27.4, FL + 2.7), (WX + 0.1, 33.9, FL + 0.35), 19), ("1", (WX - 0.3, 27.2, FL + 3.3), (WX + 0.0, 33.9, FL + 0.35), 18.5)],
        dizzy=[("0", (WX - 0.4, 28.9, FL + 1.45), (WX + 0.1, 35.0, FL + 1.22), 24, -7.0), ("1", (WX + 0.4, 28.9, FL + 1.45), (WX - 0.1, 35.0, FL + 1.22), 25, 8.0)],
        sit=[("0", (WX - 1.9, 27.9, FL + 1.15), (WX + 0.1, 35.0, FL + 0.72), 25), ("first1-0.30", (WX - 0.6, 28.1, FL + 1.75), (WX + 0.1, 35.0, FL + 0.66), 24), ("1", (WX + 0.6, 28.5, FL + 2.45), (WX, 35.0, FL + 0.70), 23)],
        bow=[("0", (WX + 0.05, 28.0, FL + 1.10), (WX + 0.10, 33.0, FL + 1.22), 37), ("1", (WX + 0.05, 28.3, FL + 1.08), (WX + 0.08, 33.0, FL + 1.15), 40)],
        tomo=[("0", (WX - 0.62, 31.95, FL + 1.22), (WX + 0.42, 32.98, FL + 1.52), 38), ("1", (WX - 0.55, 32.02, FL + 1.24), (WX + 0.42, 32.98, FL + 1.53), 43)],
        week=[("0", (0.34, -1.30, 0.92), (-0.72, 1.25, 0.60), 25), ("sleeps1+0.50", (0.26, -1.05, 0.78), (-0.70, 1.20, 0.58), 26), ("great1-0.10", (0.02, -0.18, 0.30), (-0.44, 0.74, 0.08), 32), ("1", (0.00, -0.10, 0.28), (-0.44, 0.74, 0.07), 35)],
        eight=[("0", (0.98, -1.72, 0.42), (0.34, -0.86, 0.09), 36), ("now1-0.10", (0.72, -1.86, 0.34), (0.32, -0.86, 0.08), 38), ("1", (0.42, -1.92, 0.27), (0.34, -0.90, 0.07), 38)],
        wear=[("0", (-0.86, -0.20, 0.98), (0.56, 0.88, 0.84), 27), ("1", (-0.74, -0.08, 0.98), (0.56, 0.88, 0.88), 31)],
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
    import soiree as M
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
    st.make = dict(rm=lambda: M.Room(m), cu=lambda: M.Cut(m), lk=lambda: M.Lake(m), ha=lambda: M.Hall(m), bh=lambda: M.Bed(m, "wo_q0"), bm=lambda: M.Bed(m, "wo_q1"), sis=lambda: M.sis_(m), me=lambda: M.me_(m), arm=lambda: M.arms_(m),
                   tl=lambda: M.tall_(m), ld=lambda: M.lady0_(m), fk=lambda: M.Folk(m, 44), new=lambda: [M.Shoe(m, f"wo_nw{i}", (1, -1)[i], 0) for i in (0, 1)], old=lambda: [M.Shoe(m, f"wo_ol{i}", (1, -1)[i], 1) for i in (0, 1)],
                   lan=lambda: M.Lantern(m), sk=lambda: [M.Skate(m, f"wo_lk{i}") for i in (0, 1)], hung=lambda: M.laces_(m), cast=lambda: M.Cast(m), flip=lambda: M.Flipper(m), well=lambda: M.Welly(m), gl=lambda: M.SA.Glint(m), dust=lambda: M.BA.Flocks("wo_dust", 90, m["wo_lace"], 0.0045, 5))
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


WARM, PALE, COOL, COLD = (1.0, 0.76, 0.50), (1.0, 0.90, 0.76), (0.80, 0.88, 1.0), (0.62, 0.76, 1.0)


def animate(st, f):
    import birch as BI
    import soiree as M
    import biscuit as BC
    import tangren as TG
    from mathutils import Matrix, Vector as V3
    PI, S, C, G2 = math.pi, math.sin, math.cos, math.pi / 2
    tr, rot, B, I4 = Matrix.Translation, Matrix.Rotation, M.B, Matrix.Identity(4)
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0 if t >= 0 else t
    cam = V3(f["cam"].translation)
    sc = st.sc
    if len(st.got) < len(st.make):
        for k in st.make:
            if k not in st.got:
                st.got[k] = st.make[k]()
        calm()
    g = st.got
    rm, cu, lk, ha, bh, bm, si, me, tl, ld, fk, new, old, sk, cast, gl = (g[k] for k in ("rm", "cu", "lk", "ha", "bh", "bm", "sis", "me", "tl", "ld", "fk", "new", "old", "sk", "cast", "gl"))
    if not hasattr(st, "says"):
        st.says = {k: BI.words("wornout", [k]) for k in ("s1", "s2", "s3", "t1", "u3")}
        st.rest = [[h.location.copy() for h, _ in q.wh] for q in sk]
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    # ---- everything away
    me.hide(), si.hide(), tl.hide(), fk.set(), cast.set(), gl.set(), g["flip"].set(), g["well"].set(), g["dust"].set(None)
    ld.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
    for q in (*new, *old):
        q.set()
    for q, L in zip(sk, st.rest):
        q.set()
        for (h, _), p_ in zip(q.wh, L):
            h.matrix_basis = tr(p_)
    g["hung"].matrix_world = g["lan"].e.matrix_world = M.FAR
    for q in g["arm"]:
        q.place()
    if w not in ROOM:
        rm.set(False)
    if w != "down":
        cu.set(False)
        cu.cat.pose(M.FAR)
        cu.cat.bow.matrix_world = M.FAR
    if w not in LAKE + HALL:
        lk.set(False)
    if w not in HALL + LAKE:
        ha.set(False)
    if w in HALL or w == "eye":
        bh.off()
    if w not in ROOM or w in ("eye", "week", "hook"):
        bm.off()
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

    def upstairs(lamp=60.0, down=0.0, glow=0.0, lift=0.0, day=0.0, x=0.55, b=1.0, warm=26.0):
        """Our room: night with the little lamp, or morning."""
        st.sky((0.24, 0.24, 0.22), (0.13, 0.14, 0.14), 1.0)
        haze((0.10, 0.12, 0.16))
        st.amb.default_value = b + 0.9 * day
        sun(0.0, (1, 1, 1), (0, 0, -1))
        sc.view_settings.exposure = x
        rm.set(True, down, ((0.66, 0.70, 0.66), 1.25) if day else ((0.20, 0.27, 0.40), 0.5), lamp, glow, lift, not day)
        if day:
            F(3, (0.0, 2.10, 1.75), (0.0, -0.5, 0.4), 1.0, 46 * day, (1.0, 0.95, 0.86)), F(2, (0.2, -2.2, 2.35), (0, 1.0, 0.5), 1.5, 34 * day, (1.0, 0.93, 0.82))
        else:
            F(2, (0.0, -2.0, 2.3), (0, 1.0, 0.5), 1.4, warm, (1.0, 0.80, 0.56))

    def below(x=0.5, b=2.2, s=0.9):
        st.sky((0.022, 0.030, 0.052), (0.006, 0.008, 0.018), 1.0)
        haze((0.030, 0.040, 0.066))
        st.amb.default_value = b
        sun(s, (0.62, 0.74, 1.0), (0.30, 0.45, -0.80))
        sc.view_settings.exposure = x

    def inside(hour, e=1.0, x=0.45):
        """The hall. The clock is always right."""
        below(x, 1.7, 0.0)
        ha.set(True, t, hour, e), lk.set(True, t, (), False)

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
    HANG_ = both(((-0.255, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)))
    face_ = lambda dx, dy: math.atan2(dx, -dy)    # noqa: E731

    def looks(s, face):
        fc = dict(lids=1 - blink(s), smile=0.0, jaw=0.0, gaze=(0.0, 0.0))
        fc.update(face or {})
        return fc

    def kid(p, x, y, turn=0.0, z=0.0, hands=None, signs=("rest", "rest"), how="stand", face=None, lean=0.0, feet=None, muffs=False, spin=0.0, keep=((1,) * 4, (1,) * 4), **kw):
        """My sister or me, on our feet (or on the edge of a bed)."""
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        kw.setdefault("hint", (0.55, 0.35, -0.60))
        X = tr((x, y, z + (p.off if how == "sit" else 0.0))) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        if hands:
            kw["hands"] = own(hands)(X)
        (p.sit if how == "sit" else p.stand)(x, y, turn, z=z, face=looks(0.0 if p is me else 1.3, face), lean=lean, **kw)
        if how == "sit":                                        # they do not reach the floor
            for lg in p.g.legs:
                lg.location.z += z / p.k
        if p is me:
            me.wear(feet or "socks", muffs, spin, keep)
        else:
            si.legs(True), si.shoe(feet or "worn")
        return X

    edge = lambda up: 1.40 - 0.24 * ease(up, 0.15, 0.75)        # who sits up takes the quilt along    # noqa: E731
    quilt = lambda who, x, y: float(M.cover(who)(x, y))    # noqa: E731

    def resting(who, dx, y=1.24):
        """Two hands on the quilt, in the bed's own frame."""
        sl = (quilt(who, dx, y + 0.02) - quilt(who, dx, y - 0.10)) / 0.12
        n = V3((0, sl, -1)).normalized()
        return tuple(((s * dx, y, quilt(who, s * dx, y) + 0.040), (-s * 0.28, -0.92, -0.92 * sl), tuple(n)) for s in (-1, 1))

    def lying(p, at, up=0.0, hands="rest", signs=("rest", "rest"), mineown=False, hint=(0.85, -0.30, -0.40), nod=0.45, yaw=0.0, tilt=0.0, face=None, muffs=False, who=None):
        """Somebody in bed. hands in the bed's frame (mineown: in their own)."""
        s = ease(up, 0.15, 0.75)
        Q = at @ M.BE.propped(0.0, 1.285 * p.k, up, 0.0, 1.60 - 0.20 * s, 0.83 + 0.22 * s)
        if hands == "rest":
            hands = resting(who or ("me" if p is me else "sis"), 0.150 if p is me else 0.165, 1.24 - 0.12 * s)
        for h, q in zip(p.g.hands, signs):
            h.sign(*(q if isinstance(q, tuple) else (q,)))
        X = Q @ Matrix.Scale(p.k, 4)
        H = own(hands)(X if mineown else at) if hands else (None, None)
        p.stand(Q.translation.x, Q.translation.y, at.to_euler().z, z=Q.translation.z, lean=-(1.15 - up), nod=nod, head=yaw, tilt=tilt, hands=H, hint=hint, face=looks(0.0 if p is me else 1.3, face))
        if p is me:
            me.wear("none", muffs)
            BC.legs(me, False)
        else:
            si.legs(False)
        return X

    def prone(at, lift=0.0, nod=-0.85, yaw=0.0, face=None, muffs=True):
        """Me under her quilt, my head out at the foot end."""
        X = at @ tr((0.0, 1.250, 0.545 + lift)) @ rot(1.42, 4, "X")
        me.stand(X.translation.x, X.translation.y, at.to_euler().z, z=X.translation.z, lean=1.42, nod=nod, head=yaw, hands=own(both(((-0.125, 0.225, 0.545), (0.05, -0.93, -0.36), (0.0, 0.30, -0.95))))(at), hint=(0.75, 0.40, 0.10), face=looks(0.0, face))
        for h in me.g.hands:
            h.sign("hang")
        me.wear("none", muffs)
        BC.legs(me, False)

    ft = lambda p, k=0.10: ((-0.090, k, 0.0, 0), (0.090, -k, 0.0, 0))    # noqa: E731

    def grown(p, X, face, hands=None, curl=None, lean=0.02, **kw):
        """The two who are really there. hands: in their own frame or matrices."""
        fc = dict(dict(lids=0.94 * (1 - blink(0.6 if p is tl else 2.2)), smile=0.45, jaw=0.0, gaze=(0.0, 0.0), nod=0.0, yaw=0.0), **face)
        H = own(hands)(X @ Matrix.Scale(p.k, 4)) if hands else (None, None)
        if p.man:
            p.pose(X, fc, None, hands=H, lean=lean, **kw)
            M.tails(p)
        else:
            p.pose(X, fc, hands=H, lean=lean, **kw)
            for o in p.gown:
                o.scale = (1, 1, 1)
            p.puddle.scale = (1e-4,) * 3
        for h, c in zip(p.g.hands, curl or (((0.26, 0.30, 0.34, 0.40), 0.25),) * 2):
            h.set(*c)

    def pair(c, ph, i, j, q=0):
        """A gentleman and a lady of the crowd, ph: where he stands seen from the middle."""
        d = V3((C(ph), S(ph), 0))
        return [(i, M.LEAD, tr(V3(c) + d * 0.51) @ rot(face_(-d.x, -d.y), 4, "Z")), (j, M.FOLLOW, tr(V3(c) - d * 0.51) @ rot(face_(d.x, d.y), 4, "Z"))]

    def mainpair(c, ph):
        """The tall one and my sister: hands at arm's length, and she comes up to his buttons."""
        d = V3((C(ph), S(ph), 0))
        r = V3((-d.y, d.x, 0))                                  # his own right
        c = V3(c)
        A, Z = c + d * 0.56, c - d * 0.40
        hop = 0.020 * abs(S(PI * 1.235 * t))
        P = [c + d * 0.03 + r * s_ * 0.27 + V3((0, 0, 1.17 + hop)) for s_ in (1, -1)]
        X = tr(A) @ rot(face_(-d.x, -d.y), 4, "Z")
        H = [B.grip(P[i] + d * 0.120 - V3((0, 0, 0.034)), (-d + V3((0, 0, 0.10))).normalized(), (V3((0, 0, 1)) + d * 0.10).normalized()) for i in (0, 1)]
        grown(tl, X, dict(nod=0.30, yaw=0.12 * S(0.9 * t), smile=0.5), H, (((0.30, 0.34, 0.38, 0.44), 0.35),) * 2, 0.06, hint=(0.85, 0.25, -0.45), feet=ft(tl, 0.12 * S(PI * 1.235 * t)))
        Hs = [B.grip(P[1 - i] - d * 0.085 + V3((0, 0, 0.032)), (d - V3((0, 0, 0.12))).normalized(), (V3((0, 0, -1)) - d * 0.12).normalized()) for i in (0, 1)]
        kid(si, Z.x, Z.y, face_(d.x, d.y), Z.z + hop, hands=Hs, signs=("hang", "hang"), step=0.27 * S(PI * 1.235 * t), nod=-0.22, head=-0.10 * S(0.9 * t), face=dict(smile=0.55, gaze=(0.0, 0.25)), hint=(0.70, 0.30, -0.50))

    RING = [(-24 + 32.5 * i, 4.35, i % 3) for i in range(8)]    # couples round the main one, never between it and us

    def ball(sp=0.85, orbit=0.0):
        L = []
        for i, (a, r, k) in enumerate(RING):
            q = math.radians(a) + orbit * S(0.35 * t + i)
            L += pair((WX + r * C(q), HY + 0.2 + r * S(q), FL), 0.9 * i + sp * t * (1 if i % 2 else 1), 2 * k, 2 * k + 1)
        return L

    SEATS = [(r * C(math.radians(a)), r * S(math.radians(a))) for r, A_ in ((2.35, (-38, 8, 52, 96, 142, 190, 222)), (4.35, (-52, -24, 4, 30, 56, 82, 108, 134, 160, 186, 212, 238))) for a in A_]

    def seated(skip=lambda x, y: False):
        L = []
        for i, (x, y) in enumerate(SEATS):
            if skip(x, y):
                continue
            a = face_(-x, -y - 1.2) + 0.5 * S(5.1 * i)
            L.append((i % 6, M.SITS, tr((WX + x, HY + y, FL + 0.004 * S(1.5 * t + i))) @ rot(a, 4, "Z")))
        return L

    MH, MM = tr((M.SIS, 0, 0)), tr((M.MY, 0, 0))
    rolling = lambda s_: -s_ / (0.0305 * 0.88)    # noqa: E731
    LF = M.Skate.LIFT * 0.88
    BAL = both(((-0.400, -0.080, 1.090), (-0.88, -0.20, 0.14), (0.05, -0.12, -0.99)))
    HIPS = both(((-0.115, -0.235, 0.90), (0.92, -0.10, -0.20), (0, 0.98, -0.05)))
    KNEE = both(((-0.085, -0.330, 0.765), (0.10, -0.93, -0.30), (0, 0.30, -0.95)))

    def bedside(q, dz=0.0):
        for i, o in enumerate(q):
            o.set(tr((-0.345 + 0.125 * i, 0.72 - 0.02 * i, 0.0165 + dz)) @ rot(0.30 - 0.22 * i, 4, "Z") @ Matrix.Scale(1.045, 4))

    def hang_():
        """My skates have been there all along."""
        g["hung"].matrix_world = I4
        for q, X in zip(sk, M.HUNG):
            q.set(tr((M.MY - 1.04, 0, 0)) @ X)

    hero, wide = (0, 0, 1.0), 1.0
    # ================================================================ our room
    if w in ("hook", "week"):
        day = w == "week"
        upstairs(0.0 if day else 52.0, day=1.0 if day else 0.0, x=0.40 if day else 0.58)
        bh.put(MH, "sis", quilt="wo_q0")
        br = 0.5 + 0.5 * S(1.5 * t)
        lying(si, MH, 0.02 + 0.006 * br, yaw=0.74, nod=0.46, tilt=0.04, face=dict(lids=0.0, smile=0.50 + 0.08 * br))
        bedside(new)
        F(0, (0.55, -0.75, 1.25), (-0.40, 0.75, 0.1), 0.7, 9 if day else 8, PALE), key(1, (-1.0, 1.6, 0.95), 5, -0.5, 0.45, 1.6, 0.7, PALE)
        hero, wide = (-0.9, 1.45, 0.9), 2.2
        if day:
            k = ease(t, T("sleeps1") + 0.5, T("great1") - 0.1)
            hero, wide = V3((-0.9, 1.45, 0.9)).lerp(V3((-0.36, 0.70, 0.05)), k), 2.2 - 0.6 * k
            q = t - T("great1") - 0.10
            if 0 < q < 0.75:
                gl.set(V3((-0.318, 0.600, 0.066)).lerp(cam, 0.10), cam, 0.085 * S(PI * q / 0.75) ** 0.7, 0.5 + 1.2 * q)
    elif w == "hole":
        upstairs(0.0, day=1.0, x=0.42)
        bh.put(MH, "sis", quilt="wo_q0")
        lying(si, MH, 0.02, yaw=0.40, nod=0.42, face=dict(lids=0.0, smile=0.4))
        d = (V3((-0.36, 0.86, 1.04)) - V3((-0.03, 0.20, 1.25))).normalized()
        q = ease(t, t0 + 0.15, T("worn1") + 0.28)
        c = V3((-0.03, 0.20, 1.25)) + d * 0.50 + V3((0, 0, 0.012 * S(2.0 * t)))
        upv = (V3((0, 0, 1)) - d * d.z).normalized()
        rt = d.cross(upv)
        X = Matrix((rt, -upv, d)).transposed()                  # sole to us, toe up
        X = tr(c) @ (X.to_4x4() @ rot(-1.05 * (1 - q), 4, "Y") @ rot(0.05 * S(1.3 * t), 4, "Z")) @ tr((0, 0.045, 0))
        old[0].set(X)
        for a_, s_ in zip(g["arm"], (-1, 1)):
            R = X.to_3x3()
            a_.h.set((0.42, 0.46, 0.50, 0.56), 0.35)
            W = X @ V3((s_ * 0.070, 0.108, 0.030))
            a_.place(B.grip(W, (R @ V3((-s_ * 0.22, -0.95, 0.02))).normalized(), (R @ V3((-s_ * 0.94, 0.22, 0.10))).normalized()), cam + rt * s_ * 0.24 - upv * 0.34 + d * 0.02, rt * s_ * 0.75 - upv * 0.60, 0.27)
        F(0, cam + V3((0.35, -0.05, 0.40)), c, 0.4, 2.4, PALE)
        hero, wide = c, 1.0
    elif w == "eye":
        upstairs(0.0, day=1.0, x=0.40)
        kid(me, 0.15, 0.30, 0.0, 0.0, hands=(B.grip(V3((0.128, 0.215, 0.948)), V3((0.0, 0.02, 1.0)), V3((0.0, -1.0, 0.02))), None), signs=("hang", "rest"), face=dict(smile=0.35, gaze=(0.10, 0.0), lids=1.12 * (1 - blink(-t0 + 0.72))), hint=(0.65, 0.10, -0.70))
        old[0].set(tr((0.122, 0.150, 1.052)) @ rot(-G2, 4, "X") @ rot(0.03 * S(1.7 * t), 4, "Z"))
        F(0, (0.75, -0.95, 1.65), (0.15, 0.2, 1.1), 0.6, 11, PALE), F(1, (0.10, -0.75, 1.20), (0.126, 0.22, 1.15), 0.25, 1.6, PALE)
        hero, wide = (0.126, 0.215, 1.152), 1.2
    elif w in ("share", "asleep"):
        upstairs(56.0, x=0.56)
        bh.put(MH, "sis", edge(0.80), quilt="wo_q0"), bm.put(MM, "me", quilt="wo_q1"), hang_()
        o = 0.5 + 0.5 * S(2.1 * t)
        lying(si, MH, 0.80, nod=0.10 + 0.05 * S(1.05 * t), yaw=0.62, tilt=0.10 * S(1.05 * t), face=dict(smile=0.30 - 0.15 * o, jaw=0.10 + 0.16 * o, lids=0.85 * (1 - blink(1.3)), gaze=(0.3, 0.0)))
        q = 0.0 if w == "share" else ease(t, T("asleep1") - 0.60, T("asleep1") + 0.75)
        nodoff = q * (0.75 + 0.25 * ease(t, T("asleep1") + 0.4, T("ends1") + 0.4))
        lying(me, MM, 0.10, yaw=-0.42 if w == "share" else 0.34 - 0.10 * q, nod=0.36 + 0.10 * q, tilt=0.05 + 0.10 * q, face=dict(lids=(1 - blink(0.0)) * (1 - 0.35 * q) if nodoff < 0.55 else max(0.0, 0.65 - 0.65 * (nodoff - 0.55) / 0.35), smile=0.30, gaze=(-0.25 if w == "share" else -0.10, 0.10 - 0.2 * q)))
        if w == "share":
            hero, wide = (0.0, 1.5, 0.9), 3.0
        else:
            key(0, (1.0, 1.55, 1.0), 5, 0.4, 0.45, 1.0, 0.5, PALE)
            hero, wide = (1.02, 1.55, 1.0), 1.6
    elif w == "earm":
        upstairs(44.0, x=0.62)
        bh.put(MH, "sis", quilt="wo_q0"), bm.put(MM, "me", quilt="wo_q1"), hang_()
        lying(si, MH, 0.02, nod=0.4)
        q = ease(t, T("earm1") - 0.10, T("earm1") + 0.45)
        pat = 0.012 * S(16 * t) * (1 - q)
        HE = both(((-0.262 - pat, -0.055, 1.335), (0.30, 0.20, 0.93), (0.95, 0.05, -0.30)))
        RS = resting("me", 0.150, 1.24)
        lying(me, MM, 0.16, hands=HE if q < 0.02 else [B.grip((MM @ tr((0, 0, 0))) @ V3(RS[i][0]), V3(RS[i][1]).normalized(), V3(RS[i][2]).normalized()) for i in (0, 1)] if q > 0.98 else None, signs=("open", "open") if q < 0.5 else ("rest", "rest"), mineown=q < 0.02, nod=0.26, yaw=0.16, muffs=True, face=dict(lids=1.10 * (1 - blink(0.4)), smile=0.50 + 0.45 * ease(t, T("b2") + 0.4, T("earm1") + 0.3), gaze=(0.35 * S(2.2 * u), 0.0)))
        if 0.02 <= q <= 0.98:                                   # the hands come down
            Q = MM @ M.BE.propped(0.0, 1.285 * me.k, 0.16, 0.0, 1.60 - 0.20 * ease(0.16, 0.15, 0.75), 0.83 + 0.22 * ease(0.16, 0.15, 0.75)) @ Matrix.Scale(me.k, 4)
            A_, Z_ = own(HE)(Q), own(RS)(MM)
            H = []
            for a_, z_ in zip(A_, Z_):
                p_ = a_.translation.lerp(z_.translation, q) + V3((0, -0.05 * S(PI * q), 0.10 * S(PI * q)))
                H.append(tr(p_) @ a_.to_quaternion().slerp(z_.to_quaternion(), q).to_matrix().to_4x4())
            lying(me, MM, 0.16, hands=H, signs=(("open", "rest", q), ("open", "rest", q)) if False else (("rest", "open", 1 - q),) * 2, nod=0.26, yaw=0.16, muffs=True, face=dict(lids=1.10 * (1 - blink(0.4)), smile=0.50 + 0.45 * ease(t, T("b2") + 0.4, T("earm1") + 0.3), gaze=(0.35 * S(2.2 * u), 0.0)))
        key(0, (1.04, 1.6, 1.0), 6, 0.5, 0.45, 1.2, 0.5, PALE)
        hero, wide = (1.04, 1.52, 1.02), 1.4
    elif w == "knock":
        upstairs(40.0, x=0.62)
        bh.put(MH, "sis", quilt="wo_q0"), bm.put(MM, "me", quilt="wo_q1"), hang_()
        tap = sum(0.135 * max(0.0, 1 - abs((t - (q - 0.13)) / 0.13)) for q in TAPS)
        a_ = ease(t, t0 + 0.25, t0 + 0.95)
        R0 = resting("sis", 0.165, 1.24)
        KN = ((0.430, 1.345, 0.640 + tap), (0.62, -0.30, -0.72 + 2.6 * tap), (-0.72, -0.10, -0.66))
        L1 = mix3(R0[1], KN, a_)
        L1 = (tuple(V3(L1[0]) + V3((0, 0, 0.09 * S(PI * a_)))), L1[1], L1[2])
        lying(si, MH, 0.02, hands=(R0[0], L1), signs=("rest", ("rest", "fist", a_)), hint=(0.75, 0.10, -0.40), nod=0.46, yaw=0.88, face=dict(lids=1.0 * (1 - blink(1.3)), smile=0.55, gaze=(0.10, -0.1 - 0.3 * a_)))
        lying(me, MM, 0.02, yaw=-0.3, muffs=True)
        key(0, (-0.9, 1.5, 0.95), 7, 0.5, 0.5, 1.6, 0.6, PALE)
        hero, wide = (-0.62, 1.40, 0.80), 1.8
    elif w in ("went", "jump"):
        d = curve(t, ((T("went1") - 0.30, 0.0), (T("went1") + 0.45, 0.10), (T("with1") + 0.2, 1.10), (T("with1") + 1.7, 2.30), (T("o3"), 2.75)))
        gw = ease(t, T("went1") - 0.1, T("went1") + 0.8)
        upstairs(46.0, down=d, glow=0.85 * gw + 0.02, x=0.58)
        at = tr((M.SIS, 0, -d))
        bh.put(at, "sis", quilt="wo_q0"), bm.put(MM, "me" if w == "went" else "", quilt="wo_q1"), hang_()
        lying(si, at, 0.02, nod=0.36, yaw=0.25, face=dict(lids=0.75, smile=0.55))
        F(0, (M.SIS + 0.3, 0.2, 1.9 - 0.5 * d), (M.SIS, 1.3, 0.7 - d), 0.6, 20, PALE)
        hero, wide = (M.SIS, 1.2, 0.7 - d), 3.0
        if w == "jump":
            q = max(0.0, t - T("jump1") + 0.35)
            k = ease(t, T("jump1") - 0.45, T("jump1") + 0.28)
            z = max(-2.0, 1.75 * q - 3.1 * q * q)
            kid(me, 0.28 - 1.22 * k, 1.16, -G2, z, hands=both(((-0.330, -0.100, 1.500 + 0.05 * S(9 * t)), (-0.45, -0.25, 0.86), (0.35, -0.85, -0.2))), signs=("open", "open"), step=0.30, muffs=True, nod=0.25, face=dict(lids=1.2, jaw=0.75, smile=0.35), lean=0.10 * k)
            F(1, (0.5, 0.2, 2.3), (-0.4, 1.2, 0.6), 0.6, 16, PALE)
            hero, wide = (-0.5, 1.16, 0.8 + z * 0.6), 2.6
    # ================================================================ down
    elif w == "down":
        z = curve(t, DOWN)
        st.sky((0.05, 0.05, 0.06), (0.02, 0.02, 0.03), 1.0)
        haze((0.05, 0.05, 0.06))
        st.amb.default_value = 2.4
        sun(0.0, (1, 1, 1), (0, 0, -1))
        sc.view_settings.exposure = 0.50
        cu.set(True, t, z)
        at = cu.bed(z)
        bh.put(at, "peek", quilt="wo_q0")
        lying(si, at, 0.10, nod=0.30, yaw=-0.25, face=dict(lids=0.55, smile=0.5))
        prone(at, 0.0, nod=-1.00, yaw=0.55 * S(1.6 * (t - t0) + 0.4), face=dict(lids=1.15, jaw=0.35, gaze=(0.3 * S(1.6 * (t - t0)), 0.2)))
        cu.cat.pose(tr((SX - 1.98, 0.62, M.KZ)) @ rot(1.10, 4, "Z"), how="sit", head=(0.35 - 0.9 * ease(t, 24.5, 25.3), -0.50 + 1.1 * ease(t, 24.3, 25.5), 0.10), lids=1.0, gaze=(0, 0), tail=0.2 * S(2 * t))
        cu.cat.bow.matrix_world = cu.cat.neck.matrix_world @ tr((0, 0, 0.03))
        F(0, (SX - 0.8, -3.4, z + 2.4), (SX, 1.2, z + 0.5), 1.0, 130, (1.0, 0.88, 0.70)), F(1, (SX + 2.4, -2.6, z - 1.0), (SX, 0.6, z), 1.0, 60, (0.75, 0.85, 1.0))
        hero, wide = (SX, 1.2, z + 0.7), 6.0
    elif w in LAKE:
        y, z = bedpath(t)
        if w == "side":
            y = 14.0 + 0.42 * (t - t0)
        at = tr((WX, y, z)) @ rot(PI, 4, "Z") @ rot(0.012 * S(1.3 * t) * (t > LAND), 4, "Y")
        below()
        rings = []
        for i in range(4):                                      # the water has noticed
            q = t - LAND + 0.10 - 0.55 * i
            if q > 0 and w == "water":
                rings.append((WX, y - 1.19, 1.0 + 1.35 * q, 2.6 * math.exp(-0.9 * q)))
        lk.set(True, t, rings, True, (0.0, 0.0 if w != "side" else 16.0))
        ha.set(True, t, 0.30, 0.9)
        bh.put(at, "peek", 1.18, quilt="wo_q0")
        if t < LAND + 0.8:                                      # the piece of our floor stays below
            p_ = at @ tr((0, 1.19, -max(0.0, 2.2 * (t - LAND)))) @ rot(G2, 4, "Z")
            cu.pl.matrix_world = p_
        up = 0.75 if w != "trees" else 0.55
        g["lan"].e.matrix_world = at @ tr((0.50, 0.150, 0.52)) @ rot(0.05 * S(2.1 * t), 4, "X")
        sy = dict(lids=1 - blink(1.3), smile=0.35)
        yw, nd = 0.10 * S(0.8 * t), 0.05
        if w == "heavy":
            q = ease(t, T("heavy1") + 0.10, T("heavy1") + 0.55)
            sy = dict(lids=1 - blink(1.3), smile=0.20 - 0.25 * q, jaw=lips("s1"), gaze=(-0.1, -0.35 * q))
            nd, yw = 0.05 + 0.22 * q, -0.10
        lying(si, at, up, nod=nd, yaw=yw, face=sy, who="peek")
        if w in ("water", "heavy", "trees"):
            if w == "heavy":
                q = ease(t, T("heavy1") + 0.35, T("heavy1") + 0.75)
                prone(at, 0.0, nod=-1.12, yaw=-0.10, face=dict(lids=1.18 * (1 - blink(0.9)), smile=-0.15, jaw=0.0, gaze=(0.45 * S(1.5 * (t - t0)) * (1 - q), 0.35 * q)))
            else:
                prone(at, 0.0, nod=-1.05, yaw=0.45 * S(1.1 * t), face=dict(lids=1.12, jaw=0.45 if w == "trees" else 0.25, smile=0.3, gaze=(0, 0.3)))
        c = V3((WX, y - 1.0, z + 0.7))
        if w == "trees":
            F(0, c + V3((-3.0, -5.0, 2.0)), c, 1.2, 300, PALE), F(1, (WX - 9.0, -14.0, 14.0), (WX - 6, -2.0, 6.0), 4.0, 2600, COOL), F(2, (WX + 6.5, -13.0, 13.0), (WX + 9, 0.0, 6.0), 4.0, 1500, COOL)
            hero, wide = c, 8.0
        elif w == "water":
            F(0, c + V3((2.8, 3.6, 2.6)), c, 1.0, 150, PALE), F(1, c + V3((-3.6, 1.0, 2.6)), c, 1.4, 130, COOL), F(2, (WX - 9.0, -10.0, 13.0), (WX - 9, 0.0, 6.0), 4.0, 1500, COOL)
            hero, wide = c, 4.0
        elif w == "heavy":
            F(0, c + V3((1.3, 2.4, 1.1)), c + V3((0, 0.3, 0.1)), 0.6, 34, PALE), F(1, c + V3((-2.0, 0.6, 1.4)), c, 0.8, 26, COOL)
            hero, wide = at @ V3((0.0, 0.05, 0.75)), 2.4
        elif w == "only":
            L = []
            for i, (x, yy, a, q) in enumerate(((-2.9, 1.2, 0.22, 6), (2.7, 3.6, -0.18, 7), (-1.0, 6.6, 0.05, 8), (4.9, 8.6, -0.25, 6), (-4.9, 9.4, 0.28, 7), (1.6, 12.4, -0.06, 8), (-2.7, 15.4, 0.12, 6), (3.6, 16.8, -0.14, 7), (0.2, 20.2, 0.02, 8), (-6.8, 3.4, 0.4, 8))):
                L.append((q, i % 2, tr((WX + x, yy + 0.40 * (t - t0), -0.28 + 0.012 * S(1.9 * t + i))) @ rot(PI + a + 0.03 * S(0.7 * t + i), 4, "Z")))
            fk.set(L)
            F(0, (WX - 5.0, -9.0, 9.0), (WX, 3.0, 0.5), 3.0, 1100, COOL), F(1, (WX + 3.0, -10.0, 6.0), (WX, 0.0, 0.5), 1.5, 420, PALE), F(2, (WX - 9.0, 2.0, 14.0), (WX - 10, 14.0, 6.0), 4.0, 1800, COOL)
            hero, wide = (WX, 3.0, 0.5), 10.0
        else:
            fk.set([(q, 0, tr((WX + x, yy + 0.42 * (t - t0), -0.28 + 0.012 * S(1.9 * t + i))) @ rot(PI + a, 4, "Z")) for i, (x, yy, a, q) in enumerate(((-3.1, 17.4, 0.12, 6), (3.6, 19.2, -0.14, 8), (-1.0, 22.3, 0.04, 7)))])
            F(0, (WX - 3.0, 9.5, 4.0), (WX, 13.0, 0.7), 1.2, 110, COOL), F(1, (WX + 3.4, 11.0, 2.6), (WX, 13.2, 0.8), 0.8, 60, PALE)
            hero, wide = (WX, 24.0, 2.0), 10.0
    # ================================================================ the hall
    elif w == "waiting":
        inside(0.45, 1.1, 0.50)
        P0 = lambda s_: ((-0.170, -0.440, 1.050 + 0.012 * S(1.4 * t + s_)), (0.04, -0.98, 0.14), (0.10, 0.12, 0.98))    # noqa: E731
        BK = ((0.110, 0.165, 0.930), (-0.86, 0.10, -0.40), (0.05, 0.95, 0.15))
        CU = (((0.10, 0.12, 0.16, 0.22), 0.2), ((0.5, 0.55, 0.6, 0.65), 0.4))
        grown(tl, tr((WX, 27.15, FL)), dict(nod=0.10, gaze=(0, -0.1), smile=0.45), (P0(0), BK), CU, 0.06, hint=(0.75, 0.45, -0.55))
        grown(ld, tr((WX - 0.98, 27.05, FL)) @ rot(0.12, 4, "Z"), dict(nod=0.06, smile=0.5), (P0(1), HANG_[1]), CU, 0.05, hint=(0.75, 0.45, -0.55))
        fk.set([(i, M.WAITS, tr((WX + x, y_, FL)) @ rot(a, 4, "Z")) for i, x, y_, a in ((0, 0.98, 27.05, -0.12), (2, -2.45, 27.75, 0.3), (1, 2.45, 27.75, -0.3), (3, -0.52, 28.3, 0.05), (4, 0.56, 28.35, -0.05), (5, -1.65, 28.9, 0.1), (3, 1.62, 28.95, -0.1), (2, 0.0, 29.5, 0.0), (0, -1.0, 29.9, 0.0), (1, 1.05, 29.95, 0.0), (5, 3.3, 28.9, -0.4), (4, -3.3, 28.9, 0.4))])
        F(0, (WX + 1.8, 21.5, 3.6), (WX, 27.2, FL + 1.2), 0.9, 210, PALE), F(1, (WX - 3.6, 22.5, 3.2), (WX, 27.2, FL + 1.1), 1.2, 90, COOL)
        hero, wide = (WX, 27.0, FL + 1.3), 5.0
    elif w in ("long", "feet"):
        inside(1.35, 1.1, 0.48)
        mainpair((WX, 33.2, FL), -0.60 * (t - 47.70))
        X = pair((WX + 2.15, 33.9, FL), -0.9 * t + 1.2, 2, 1)
        _, _, Q = X[1]
        ld.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))
        M.attitude(ld, M.FOLLOW, 1, Q)
        fk.set([X[0]] + ball() + pair((WX - 2.05, 34.3, FL), 0.95 * t, 0, 3))
        F(0, (WX - 1.6, 28.8, FL + 3.0), (WX, 33.2, FL + 1.1), 1.0, 170, PALE), F(1, (WX + 3.8, 29.8, FL + 2.4), (WX, 33.2, FL + 0.8), 1.0, 80, COOL)
        if w == "feet":
            F(2, (WX + 0.4, 29.2, FL + 0.9), (WX, 33.2, FL + 0.2), 0.7, 60, PALE)
        hero, wide = (WX, 32.8, FL + 1.0), 3.4
    elif w in ("why", "up", "thru", "used"):
        inside(2.05 if w in ("why", "up") else 2.75, 1.0, 0.48)
        fk.set([q for q in ball(0.7) if True])
        cx, cy = WX + 1.81, 27.24
        if w in ("why", "up"):
            a = face_(0.86, -0.50)
            q = ease(t, T("up1") - 0.9, T("up1") - 0.1)
            fc = dict(lids=1 - blink(1.3), smile=0.10, gaze=(0.0, -0.10))
            hd, nd = 0.10, 0.14
            if w == "why":
                q2 = ease(t, T("asked1") + 0.9, t1 - 0.2)
                fc.update(smile=0.25 - 0.2 * q2)
            else:
                fc.update(jaw=lips("s2"), smile=0.05, lids=(1.0 + 0.10 * q) * (1 - blink(1.3)), gaze=(0.0, -0.1 + 0.35 * q))
                nd = 0.14 - 0.22 * q
            sx_, mx_ = (WX + 1.26, WX + 2.32) if w == "why" else (WX + 0.98, WX + 2.62)    # on this side of the column, so that we see them both
            kid(si, sx_, 26.80 if w == "up" else 26.30, a, FL, hands=(HANG_[0], HANG_[1]) if w == "up" else HANG_, signs=("rest", "rest"), nod=nd, head=hd, lean=0.06, face=fc)
            kid(me, mx_, 26.92 if w == "up" else 26.40, face_(-0.93, -0.36), FL, hands=both(((-0.085, 0.175, 0.92), (0.80, 0.25, -0.50), (0.1, 0.95, 0.2))), hint=(0.80, 0.55, -0.35), muffs=False, head=0.08, nod=-0.14, lean=0.06, face=dict(jaw=0.45 * abs(S(7 * t)) * (1 - ease(t, T("asked1") + 0.7, T("asked1") + 1.0)) if w == "why" else 0.10, gaze=(0, 0.2)))
            c = V3((WX + 1.8, 26.8, FL + 1.05))
            F(0, c + V3((0.6, -2.6, 1.3)), c, 0.8, 46, PALE), F(1, c + V3((-2.4, -1.4, 1.0)), c, 0.8, 22, COOL)
            if w == "up":
                key(2, (WX + 0.98, 26.8, FL + 1.3), 7, -0.7, 0.35, 1.2, 0.5, PALE)
            hero, wide = ((WX + 1.8, 26.8, FL + 1.0), 3.0) if w == "why" else ((WX + 1.02, 26.74, FL + 1.32), 1.5)
        elif w == "thru":
            q = ease(t, t0 + 0.15, T("never2") + 0.75)
            a = face_(cam.x - (WX + 0.78), cam.y - 27.7)
            X = kid(si, WX + 0.78, 27.70, a, FL, hands=(((-0.30, -0.16, 0.98), (-0.70, -0.45, -0.20), (0.20, 0.0, -0.98)), ((0.30, -0.10, 0.98), (0.70, -0.45, -0.20), (-0.20, 0.0, -0.98))), nod=0.30 - 0.12 * ease(t, T("through1"), T("through1") + 0.5), head=0.0, lean=-0.10 * q, face=dict(jaw=lips("s3"), smile=0.10, gaze=(0.0, -0.30 + 0.35 * ease(t, T("through1"), T("through1") + 0.5))))
            si.g.legs[0].rotation_euler.x = -1.08 * q           # look: that is all there is left of the sole
            si.g.legs[1].rotation_euler.x = 0.10 * q
            c = V3((WX + 0.7, 27.3, FL + 0.7))
            F(0, c + V3((1.2, -2.2, 1.6)), c, 0.8, 42, PALE), F(1, c + V3((-0.5, -2.0, -0.2)), c + V3((0, 0, -0.2)), 0.5, 9, PALE), F(2, c + V3((-2.4, -1.2, 1.2)), c, 0.8, 20, COOL)
            hero, wide = (WX + 0.68, 27.2, FL + 0.6), 3.2
        else:
            q = ease(t, T("looked1") - 0.15, T("looked1") + 0.45)
            a = face_(cam.x - (WX + 1.15) - 0.6, cam.y - 27.6)
            kid(si, WX + 1.15, 27.60, a, FL, hands=both(((-0.115, -0.265, 1.010), (0.88, -0.22, -0.10), (0.10, 0.97, -0.10))), signs=("hang", "hang"), nod=0.05 + 0.35 * q, head=0.30 - 0.75 * q, face=dict(lids=1 - 0.25 * q - blink(1.3) * (1 - q), smile=0.0, gaze=(-0.2 * q, -0.4 * q)))
            x_ = 2.6 - 1.25 * (t - T("looked1") + 0.2)          # somebody comes past
            a_, y_ = 0.8 * t, 28.75
            P_ = pair((WX + x_, y_, FL), a_, 4, 1)
            M.attitude(ld, M.FOLLOW, 1, P_[1][2])
            fk.set([P_[0]] + [q_ for q_ in ball(0.7)])
            c = V3((WX + 1.1, 27.5, FL + 1.15))
            F(0, c + V3((0.9, -2.2, 1.1)), c, 0.7, 36, PALE), F(1, (WX - 1.6, 25.8, FL + 1.6), (WX + 0.2, 28.7, FL + 0.3), 0.8, 70, PALE)
            hero, wide = V3(c).lerp(V3((WX + 0.4, 28.5, FL + 0.4)), ease(t, T("looked1"), T("used1"))), 2.4
    elif w == "seen":
        inside(0.12, 1.1, 0.50)
        s_ = 1.75 * (t - t0)
        y = 37.4 - s_
        wob = S(2.6 * t)
        kid(me, WX + 0.05 * S(1.3 * t), y, 0.06 * S(1.3 * t), FL + LF, hands=BAL, signs=("open", "open"), feet="skates", spin=rolling(s_), step=0.09 * wob, lean=0.05, tilt=0.05 * wob, face=dict(smile=0.85, jaw=0.15, gaze=(0, -0.1)))
        L = []
        for i in range(12):
            sd, j = (-1, 1)[i % 2], i // 2
            x, yy = sd * (1.12 + 0.10 * S(4 * i) + 0.10 * j * 0.5), 31.2 + 1.22 * j + 0.3 * (i % 2)
            L.append(((i * 5 + j) % 6, M.LOOKS, tr((WX + x, yy, FL)) @ rot(face_(-x * 0.9, max(-0.6, min(0.6, (y - yy) * 0.35)) - 0.35), 4, "Z")))
        fk.set(L)
        F(0, (WX + 1.4, 28.6, FL + 2.6), (WX, 33.5, FL + 0.8), 0.8, 150, PALE), F(1, (WX - 2.0, 29.0, FL + 1.2), (WX, 33.0, FL + 0.6), 0.8, 60, COOL)
        hero, wide = (WX, y - 0.1, FL + 0.9), 4.0
    elif w in ("held", "all"):
        inside(0.60, 1.1, 0.50)
        s_ = rolled(T, t)
        x, y, a = track(s_)
        wob = S(2.9 * t)
        kid(me, x, y, a, FL + LF, hands=BAL, signs=("open", "open"), feet="skates", spin=rolling(s_), step=0.12 * wob, lean=0.10, face=dict(smile=0.80, jaw=0.45 * ease(t, T("held1"), T("held1") + 0.2), lids=1.12, gaze=(0, 0)), head=-0.20)
        g1 = 0.47 + 0.55 * (1 - ease(t, T("held1") - 0.32, T("held1") + 0.06))
        g2 = 1.16 + 1.3 * (1 - ease(t, T("held1") + 0.20, T("next2") - 0.16))
        for p, d, i in ((ld, g1, 0), (tl, g2, 1)):
            x, y, a = track(s_ - d)
            M.attitude(p, M.HANG, i, tr((x, y, FL)) @ rot(a, 4, "Z"))
        L = []
        if w == "all":
            for j in range(17):
                x, y, a = track(s_ - 1.80 - 0.60 * j)
                L.append(((j * 5 + 2) % 6, M.HANG if j < 16 else M.WAVE, tr((x, y, FL)) @ rot(a, 4, "Z")))
        else:
            for j, (x, y) in enumerate(((0.4, 0.8), (-0.8, 1.6), (1.5, 1.9), (-1.8, 0.4), (0.3, 2.6), (-0.4, -0.5), (1.7, -0.2))):
                X, Y, _ = track(s_)
                L.append(((j * 5) % 6, M.LOOKS, tr((WX + x, HY + y, FL)) @ rot(face_(X - WX - x, Y - HY - y), 4, "Z")))
        fk.set(L)
        X, Y, a = track(s_)
        c = V3((X, Y, FL + 1.1))
        if w == "held":
            key(0, c, 26, 0.4, 0.9, 1.9, 0.8, PALE)
            hero, wide = c, 2.6
        else:
            F(0, (WX - 3.0, 29.6, FL + 3.4), (WX, 34.0, FL + 0.8), 1.2, 240, PALE), F(1, (WX + 4.0, 30.0, FL + 2.8), (WX, 34.0, FL + 0.6), 1.2, 110, COOL)
            hero, wide = (WX, HY, FL + 0.8), 6.0
    elif w == "dizzy":
        inside(1.0, 1.1, 0.50)
        sw = 0.12 * S(1.9 * t)
        M.attitude(ld, M.DIZZY, 0, tr((WX - 1.05 + sw, 32.2, FL)) @ rot(0.3 + 0.35 * t, 4, "Z"))
        M.attitude(tl, M.DIZZY, 1, tr((WX + 1.00 - sw, 32.7, FL)) @ rot(-0.4 - 0.25 * t, 4, "Z"))
        L = []
        for i, (x, y) in enumerate(((0.05, 34.1), (-2.2, 34.0), (2.4, 34.3), (-1.0, 35.6), (1.3, 35.9), (-3.1, 35.9), (3.4, 36.3), (0.2, 37.4), (-1.9, 37.6), (2.3, 38.0), (-2.7, 32.0), (2.9, 32.1), (-0.8, 39.0), (0.9, 39.2))):
            q = 0.16 * S(1.7 * t + 1.9 * i)
            L.append((i % 6, M.DIZZY, tr((WX + x + q, y + 0.5 * q, FL)) @ rot(0.9 * i + (0.30 if i % 2 else -0.26) * t, 4, "Z") @ rot(0.05 * S(1.7 * t + i), 4, "Y")))
        fk.set(L)
        s_ = 1.5 * (t - t0)
        a = -2.35 + s_ / 1.05
        kid(me, WX + 0.02 + 0.62 * C(a), 31.3 + 0.42 * S(a), a + PI, FL + LF, hands=BAL, signs=("open", "open"), feet="skates", spin=rolling(s_), step=0.10 * S(3 * t), lean=0.06, face=dict(smile=0.8, jaw=0.2))
        F(0, (WX - 1.6, 28.4, FL + 2.8), (WX, 33.0, FL + 1.0), 1.0, 170, PALE), F(1, (WX + 3.6, 29.0, FL + 2.2), (WX, 33.0, FL + 0.9), 1.0, 80, COOL)
        hero, wide = (WX, 32.0, FL + 1.2), 4.5
    elif w in ("sit", "bow", "tomo"):
        inside(2.0 if w == "sit" else 3.0, 1.0, 0.48)
        if w == "sit":
            fk.set(seated(lambda x, y: (abs(x - 0.35) < 0.3 and y < -1.8)))
            q = ease(t, t0 - 0.6, t0 + 1.6)
            s_ = 1.4 * q
            kid(me, WX - 0.9 + 0.9 * q, 32.1 - 0.35 * q, -0.55 * (1 - q) + 0.25 * S(0.7 * t), FL + LF, hands=[mix3(a_, b_, ease(t, t0 + 1.0, t0 + 1.6)) for a_, b_ in zip(BAL, HIPS)], signs=(("open", "rest", ease(t, t0 + 1.0, t0 + 1.5)),) * 2 if False else ("rest", "rest"), hint=(0.85, 0.35, -0.40), feet="skates", spin=rolling(s_), step=0.08 * S(3 * t) * (1 - q), head=0.35 * S(0.9 * t), face=dict(smile=0.75))
            F(0, (WX - 2.0, 28.0, FL + 3.2), (WX, 33.5, FL + 0.5), 1.0, 190, PALE), F(1, (WX + 3.8, 28.8, FL + 2.6), (WX, 33.5, FL + 0.5), 1.0, 90, COOL)
            hero, wide = (WX, 32.6, FL + 0.8), 5.0
        else:
            fk.set(seated(lambda x, y: y < 1.0))
            q = ease(t, T("bowed1") - 0.45, T("bowed1") + 0.35)
            if w == "tomo":
                q = 0.62
            W_, B_ = (((-0.262, -0.03, 0.80), (0.05, -0.12, -0.99), (0.98, 0.05, -0.05)), HANG_[1]), (((-0.060, -0.420, 0.980), (0.86, -0.05, 0.30), (0.10, 0.90, 0.35)), ((0.330, 0.120, 0.930), (0.60, 0.45, -0.50), (0.10, 0.40, -0.90)))
            H = [mix3(a_, b_, q) for a_, b_ in zip(W_, B_)]
            fc = dict(nod=0.12 * q + 0.08, lids=(1.0 - 0.45 * q) * (1 - blink(0.6)), smile=0.35)
            if w == "tomo":
                H[0] = ((-0.175, -0.430, 1.060 + 0.01 * S(2 * t)), (0.04, -0.98, 0.14), (0.10, 0.12, 0.98))
                fc = dict(nod=-0.12, tilt=0.10, lids=1.0 * (1 - blink(0.6)), smile=0.50, jaw=lips("t1"), gaze=(0.0, -0.05))
            grown(tl, tr((WX + 1.08, 33.0, FL)) @ rot(-G2, 4, "Z"), fc, H, (((0.12, 0.12, 0.15, 0.20), 0.1),) * 2, 0.02 + 0.60 * q, hint=(0.80, 0.30, -0.45))
            kid(me, WX - 0.86, 33.0, G2 - 0.06, FL + LF, hands=HANG_, feet="skates", nod=-0.30 + 0.22 * q, face=dict(smile=0.45, lids=1.05 * (1 - blink(0.0)), gaze=(0, 0.1)))
            c = V3((WX, 32.9, FL + 1.1))
            F(0, c + V3((-0.8, -3.4, 1.8)), c, 0.8, 78, PALE), F(1, c + V3((2.6, -2.2, 1.0)), c, 0.8, 34, COOL)
            if w == "tomo":
                key(2, (WX + 0.42, 32.98, FL + 1.55), 9, 0.5, 0.35, 1.3, 0.5, PALE)
            hero, wide = ((WX, 32.9, FL + 1.1), 4.0) if w == "bow" else ((WX + 0.40, 32.95, FL + 1.55), 1.8)
    # ================================================================ up here again
    elif w == "bike":
        upstairs(0.0, day=1.0, x=0.42)
        bh.put(MH, "off", 1.16, quilt="wo_q0"), bm.put(MM, "", quilt="wo_q1"), hang_()
        cast.set(MH, tr((-0.30, 0.10, 0.268)) @ rot(0.55, 4, "Z") @ rot(-0.22, 4, "X"))
        q = ease(t, T("fell1") - 0.2, T("fell1") + 0.5)
        lying(si, MH, 0.80, hands=(((-0.030, -0.262, 1.040), (0.93, -0.05, 0.10), (0.10, 0.98, 0.05)), ((0.045, -0.300, 1.000), (-0.93, -0.02, 0.12), (-0.10, 0.98, 0.05))), mineown=True, signs=("hang", "hang"), hint=(0.85, 0.10, -0.55), nod=0.06 + 0.10 * q, yaw=0.30 - 0.12 * q, tilt=0.06, face=dict(smile=-0.35, lids=0.80 * (1 - blink(1.3)), gaze=(0.1, 0.10 - 0.55 * q)))
        F(0, (0.6, -1.4, 2.1), (-0.95, 0.9, 0.8), 1.0, 20, PALE)
        hero, wide = (-0.90, 0.80, 0.85), 2.6
    elif w in ("stay", "midn", "knocks", "below"):
        kn = sum(math.exp(-7.0 * (t - q)) for q in KNOCKS if t >= q)
        lift = 0.020 * sum(max(0.0, S(PI * (t - q) / 0.16)) if q <= t < q + 0.16 else 0.0 for q in KNOCKS)
        gw = min(1.0, kn) * 0.9 if w == "knocks" else 0.55 + 0.12 * S(5 * t) if w == "below" else 0.0
        upstairs({"stay": 50.0, "midn": 34.0, "knocks": 26.0, "below": 24.0}[w] * (1 - 0.35 * min(1.0, kn) * (0.5 + 0.5 * S(60 * t))), glow=gw, lift=lift, x=0.60 if w != "below" else 0.66, warm=26.0 if w == "stay" else 20.0)
        at = tr((M.SIS, 0, lift))
        bh.put(at, "off", 1.16 if w != "midn" else 1.18, quilt="wo_q0"), bm.put(MM, "" if w == "below" else "me", quilt="wo_q1"), hang_()
        cast.set(at)
        if w == "stay":
            q = ease(t, T("stay1") + 0.1, T("stay1") + 0.7)
            lying(si, at, 0.55, nod=0.25 + 0.15 * q, yaw=0.45 - 0.15 * q, face=dict(smile=-0.15, gaze=(0.2, -0.4 * q)), who="off")
            lying(me, MM, 0.15, yaw=-0.45, nod=0.36, face=dict(smile=0.0, gaze=(-0.3, 0.0)))
            F(1, (-0.2, -1.6, 0.9), (-0.3, 0.6, 0.3), 0.8, 7, PALE)
            hero, wide = (0.0, 1.4, 0.9), 3.0
        elif w == "midn":
            q = ease(t, T("some1") - 0.05, T("some1") + 0.22)
            lying(si, at, 0.20, nod=0.36, yaw=0.45, face=dict(lids=0.9, smile=-0.1), who="off")
            lying(me, MM, 0.10 + 0.22 * q, yaw=0.30 - 0.70 * ease(t, T("some1") + 0.35, T("some1") + 0.85), nod=0.42 - 0.12 * q, face=dict(lids=0.12 + 1.06 * q, smile=0.12 - 0.3 * q, jaw=0.18 * q, gaze=(-0.2 * q, -0.1)))
            key(0, (1.0, 1.55, 1.0), 6, 0.4, 0.5, 1.2, 0.5, PALE)
            hero, wide = (1.0, 1.55, 1.0), 1.7
        elif w == "knocks":
            lying(si, at, 0.45, nod=0.3, yaw=0.5, face=dict(lids=1.1), who="off")
            n = 90
            import numpy as np
            r = np.random.default_rng(9)
            q = max(0.0, max([t - k_ for k_ in KNOCKS if t >= k_] or [0.0]))
            if q > 0:                                           # dust out of the cracks
                e_ = r.uniform(0, 1, n)
                P = np.where((r.uniform(size=n) < 0.6)[:, None], np.stack([M.HOLE[0] + (M.HOLE[1] - M.HOLE[0]) * e_, np.full(n, M.HOLE[2]), np.zeros(n)], 1), np.stack([np.full(n, M.HOLE[1]), M.HOLE[2] + (M.HOLE[3] - M.HOLE[2]) * e_ * 0.6, np.zeros(n)], 1))
                vz, vx = r.uniform(0.3, 1.0, n), r.normal(0, 0.10, (n, 2))
                P[:, 2] = np.maximum(0.004, vz * q - 1.9 * q * q)
                P[:, :2] += vx * min(q, 0.5)
                g["dust"].set(P)
            F(0, (0.4, -1.6, 0.9), (-0.8, 0.5, 0.1), 0.6, 7, PALE)
            hero, wide = (-0.8, 0.10, 0.10), 2.0
        else:
            lying(si, at, 0.62, hands=(((-0.150, -0.330, 0.880), (0.20, -0.92, -0.20), (0.05, 0.10, -0.99)), ((0.300, -0.215, 0.840), (0.45, -0.80, -0.30), (0.0, 0.10, -0.99))), mineown=True, nod=0.50, yaw=0.95, tilt=-0.10, face=dict(lids=1.1 * (1 - blink(1.3)), jaw=0.12, gaze=(0.0, -0.50)), who="off")
            X = V3((M.MY + 0.555, 1.32, 0.640))
            for h in me.g.hands:
                h.sign("hang")
            me.stand(X.x, X.y, -G2, z=X.z, lean=1.36, nod=-0.42, head=0.55 + 0.12 * S(1.5 * t), hands=(B.grip(V3((M.MY - 0.445, 1.475, 0.640)), V3((-0.90, 0.0, -0.42)), V3((0.42, 0.0, -0.90))), B.grip(V3((M.MY - 0.445, 1.165, 0.640)), V3((-0.90, 0.0, -0.42)), V3((0.42, 0.0, -0.90)))), hint=(0.75, 0.40, 0.25), face=looks(0.0, dict(lids=1.12 * (1 - blink(0.0)), jaw=0.15, gaze=(0, -0.35))))
            BC.legs(me, True), me.wear("socks")
            F(0, (0.0, -0.9, 0.5), (0.0, 1.4, 0.9), 0.6, 8, PALE), F(1, (-0.25, 0.9, 0.05), (0.0, 1.6, 1.0), 0.5, 4.5, COLD)
            hero, wide = (0.0, 1.45, 0.95), 2.6
    elif w in ("gone", "wheels", "wear"):
        upstairs(50.0, x=0.58, glow=0.0 if w != "wear" else 0.35 * ease(t, T("tomo2") + 0.1, T("tomo2") + 0.4))
        bh.put(MH, "sis" if w == "wear" else "off", 1.40 if w == "wear" else 1.16, quilt="wo_q0"), bm.put(MM, "", quilt="wo_q1")
        if w == "wear":
            lying(si, MH, 0.02, nod=0.42, yaw=0.3, face=dict(lids=0.0, smile=0.4))
            bedside(new)
        else:
            cast.set(MH)
            lying(si, MH, 0.45, nod=0.3, yaw=0.55, face=dict(lids=0.95 * (1 - blink(1.3)), smile=0.0), who="off")
        ex, ey, ez = 0.655, 0.86, 0.225
        if w == "gone":
            hang_()
            q = ease(t, T("gone1") - 0.5, T("gone1") + 0.2)
            kid(me, ex, ey, -G2, ez, hands=KNEE, how="sit", feet="sneakers", nod=0.42 + 0.08 * S(1.1 * t), head=-0.05, face=dict(smile=-0.15, lids=0.85 * (1 - blink(0.0)), gaze=(0, -0.5)))
            me.g.legs[0].rotation_euler.x = -0.30 * q * (0.8 + 0.2 * S(5 * t))
            me.g.legs[1].rotation_euler.x = 0.06 * S(2.0 * t)
            F(0, (-0.9, -0.6, 1.4), (0.55, 0.8, 0.6), 0.6, 11, PALE)
            hero, wide = (0.40, 0.80, 0.70), 1.8
        elif w == "wheels":
            g["hung"].matrix_world = M.FAR
            Y = tr((ex, ey, ez + me.off)) @ rot(-G2, 4, "Z") @ Matrix.Scale(me.k, 4)
            c = V3((0.010, -0.385, 1.045))
            zs = V3((0.10, 0.93, -0.36)).normalized()
            ys = (V3((1.0, 0.0, 0.10)) - zs * zs.dot(V3((1.0, 0.0, 0.10)))).normalized()
            xs = ys.cross(zs)
            Q = Matrix((xs, ys, zs)).transposed().to_4x4()
            sp = 26.0 * max(0.0, t - T("wheels1") + 0.12) - 5.0 * max(0.0, t - T("wheels1") + 0.12) ** 2
            X = Y @ tr(c) @ Q @ Matrix.Scale(1.10, 4)
            sk[0].set(X)
            for i, (h, _) in enumerate(sk[0].wh):
                h.rotation_euler.x = sp if i in (0, 1) else 0.0
            Rm, sR = Y.to_3x3().normalized(), X.to_3x3().normalized()
            hl = B.grip(X @ V3((0.0, 0.085, 0.085)), (sR @ V3((-0.25, -0.62, -0.72))).normalized(), (sR @ V3((-0.10, -0.75, 0.66))).normalized())
            fl_ = ease(t, T("wheels1") - 0.35, T("wheels1") - 0.10) - ease(t, T("wheels1") + 0.05, T("wheels1") + 0.35)
            tip = X @ V3((0.046, -0.140, -0.090)) + Rm @ V3((-0.03, -0.02, 0.10)) * (1 - fl_)
            F_ = (Rm @ V3((0.42, -0.30, -0.10))).normalized()
            n_ = (Rm @ V3((0.20, 0.10, -0.97))).normalized()
            n_ = (n_ - F_ * n_.dot(F_)).normalized()
            hr = B.grip(tip - F_ * 0.176 * 0.80 - F_.cross(n_) * 0.0285 * 0.80, F_, n_)
            kid(me, ex, ey, -G2, ez, hands=(hr, hl), signs=("point", "hang"), how="sit", feet="sneakers", nod=0.20 - 0.18 * ease(t, T("wheels1") + 0.35, T("wheels1") + 0.8), head=0.0, face=dict(smile=0.35 + 0.6 * ease(t, T("wheels1") + 0.1, T("wheels1") + 0.6), gaze=(0, -0.45 + 0.45 * ease(t, T("wheels1") + 0.35, T("wheels1") + 0.8))), hint=(0.75, 0.25, -0.50))
            F(0, (-0.75, 0.0, 1.55), (0.45, 0.86, 1.0), 0.5, 9, PALE)
            hero, wide = X.translation, 1.6
        else:
            Y = tr((ex, ey, ez + me.off)) @ rot(-G2, 4, "Z") @ Matrix.Scale(me.k, 4)
            Rm = Y.to_3x3().normalized()
            q = ease(t, T("tomo2") - 0.15, T("tomo2") + 0.25)
            b_ = 0.012 * S(2.4 * t)
            A_, Z_ = Y @ V3((-0.300, -0.250, 1.130 + b_)), Y @ V3((0.300, -0.250, 1.130 - b_))
            up_, o_ = Rm @ V3((0, 0.10, 0.99)), Rm @ V3((0, -1, 0))
            H = (TG.fist(0, A_, Rm @ V3((0, 0, 1)), Rm @ V3((-0.35, -0.90, 0.1)), 0.80), TG.fist(1, Z_, Rm @ V3((0, 0, 1)), Rm @ V3((0.35, -0.90, 0.1)), 0.80))
            # flipper: held by the strap end, blade up; boot: by its leg
            fz = (Rm @ V3((0.10, -0.99, 0.0))).normalized()
            fy = (Rm @ V3((0.0, 0.0, -1.0)))
            g["flip"].set(tr(A_ + Rm @ V3((0, 0, 0.075))) @ Matrix((fy.cross(fz), fy, fz)).transposed().to_4x4() @ Matrix.Scale(0.80, 4))
            g["well"].set(tr(Z_ - V3((0, 0, 0.245)) + Rm @ V3((0.0, -0.016, 0.0))) @ (Rm @ rot(-0.25, 3, "Z")).to_4x4() @ Matrix.Scale(0.88, 4))
            kid(me, ex, ey, -G2, ez, hands=H, signs=("fist", "fist"), how="sit", feet="socks", nod=0.06, head=(0.45 - 0.9 * ease(t, t0 + 0.55, t0 + 0.85)) * (1 - q), face=dict(smile=0.30 + 0.35 * q, jaw=lips("u3") * q, gaze=(0, 0), lids=(1 + 0.08 * q) * (1 - blink(0.0))), hint=(0.75, 0.30, -0.55))
            F(0, (-0.85, -0.1, 1.6), (0.55, 0.86, 0.95), 0.6, 12, PALE)
            hero, wide = (0.42, 0.86, 1.05), 2.0
    elif w == "eight":
        upstairs(0.0, day=1.0, x=0.42)
        bh.put(MH, "sis", quilt="wo_q0"), bm.put(MM, "", quilt="wo_q1")
        lying(si, MH, 0.02, nod=0.42, yaw=0.3, face=dict(lids=0.0, smile=0.4))
        q = t - T("left1") + 0.10                               # one more says goodbye
        A_ = tr((0.21, -0.72, 0.012 + LF)) @ rot(0.98, 4, "Z") @ Matrix.Scale(0.88, 4)
        B_ = tr((0.47, -0.88, 0.064)) @ rot(-0.12, 4, "Z") @ Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))) @ Matrix.Scale(0.88, 4)      # on its side, its sole to us
        sk[0].set(A_, 0.0, (1, 0, 1, 1)), sk[1].set(B_, 0.0, (1, 0, 0, 0))
        if q > 0:
            h, _ = sk[1].wh[0]
            W0 = B_ @ tr(st.rest[1][0])
            p0 = W0.translation
            fall = min(1.0, q / 0.17)
            s_ = 0.42 * max(0.0, q - 0.10) - 0.10 * max(0.0, q - 0.10) ** 2
            s_ = min(s_, 0.44)
            z_ = p0.z + (0.0305 * 0.88 + 0.005 - p0.z) * fall * fall
            d = V3((-0.62, -0.78, 0)).normalized()
            P = V3((p0.x, p0.y, 0)) + d * (0.02 * fall + s_) + V3((0, 0, z_))
            ax = V3((-d.y, d.x, 0))                             # it rolls about this
            k = ease(q, 0.0, 0.17)
            R1 = Matrix((ax, V3((0, 0, 1)).cross(ax), V3((0, 0, 1)))).transposed().to_4x4()
            R1 = rot(-(s_ + 0.02) / 0.027, 4, ax) @ R1
            tip_ = ease(q, 1.15, 1.45)
            Q = W0.to_quaternion().slerp((rot(1.50 * tip_, 4, d) @ R1).to_quaternion(), k)
            P.z -= 0.0305 * 0.88 * 0.42 * tip_
            h.matrix_basis = B_.inverted() @ (tr(P) @ Q.to_matrix().to_4x4() @ Matrix.Scale(0.88, 4))
        F(0, (0.9, -1.9, 1.2), (0.35, -0.85, 0.1), 0.5, 8, PALE)
        hero, wide = (0.36, -0.90, 0.09), 1.5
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
    import soiree as M
    import belfry as BF
    mesh = lambda L: [o for o in L if o.type in ("MESH", "CURVE")]    # noqa: E731
    ob = lambda e: mesh(M.fam(e))    # noqa: E731
    return dict(me=mesh(q["me"].objs()), sis=mesh(q["sis"].objs()), tall=mesh(BF.objs_(q["tl"])), lady=mesh(BF.objs_(q["ld"])), bed=mesh(q["bh"].all), skates=[o for x in q["sk"] for o in ob(x.e)], shoes=[o for x in q["new"] + q["old"] for o in ob(x.e)],
                cast=ob(q["cast"].e), wheel=ob(q["cast"].w), flip=ob(q["flip"].e), boot=ob(q["well"].e)), ("fill", "wo_la", "wo_hg", "wo_dust", "wo_wn", "sa_gl", "wo_fall", "wo_rgs")



CAPS = [("0", "shoes1-0.32", 1165), ("s3-0.20", "p4-0.16", 1640), ("u1-0.26", "u2-0.20", 1640)]    # off the red shoes
RIDE, STILL = [], []
BLACK = []
PAIRS = [("me", "sis"), ("me", "tall"), ("me", "lady"), ("sis", "tall"), ("tall", "lady"), ("sis", "lady"), ("sis", "wheel"), ("sis", "cast")]
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.4, fadein=0.01, **k):
    """The silver waltz, bars 0..9 of 1.62 s."""
    return ("tune112", at, to, vol, dict(loop=False, start=0.02 + 1.62 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.6, fadein=0.05, **k):
    """What is under the floor, bars 0..3 of 3.8 s."""
    return ("low112", at, to, vol, dict(loop=False, start=0.02 + 3.8 * bar, fade=fade, fadein=fadein, **k))


AIR = lambda n, a, b, v, start=0.0, **k: (n, a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MIX = [
    # every morning
    AIR("room112", "0", "shoes1-0.32", 0.18), tune("0", "shoes1-0.36", 0.20, 0, 0.3), AIR("day110", "shoes1-0.32", "b1-0.16", 0.18), one("sole112", "shoes1-0.20", 1.45, 0.50), low("worn1-0.10", "b1-0.20", 0.22, 0, 0.4),
    # we share a room
    AIR("room112", "b1-0.16", "b2-0.16", 0.20, 3.0), one("hum112", "b1-0.10", 6.3, 0.46, 0.0, fade=0.4), AIR("room112", "b2-0.16", "earm1+0.10", 0.20, 6.0), one("muffs112", "earm1-0.02", 1.6, 0.52), AIR("room112", "earm1+0.10", "o1-0.16", 0.12, 7.0, lp=900),
    # three times
    AIR("room112", "o1-0.16", "o3-0.18", 0.16, 1.0), one("taps112", "0+17.84", 1.6, 0.66, 0.02), one("sink112", "went1-0.12", 4.0, 0.58, 0.02, fade=0.5), low("with1-0.20", "o2+0.10", 0.20, 1, 0.3), one("jump112", "jump1-0.35", 1.5, 0.62),
    # down
    one("ride112", "o3-0.30", 4.2, 0.46, 0.0, fade=0.6), low("o3-0.10", "trees1-0.40", 0.18, 2, 0.4), one("trees112", "trees1-0.44", 4.4, 0.46, 0.0, fade=0.5), tune("trees1-0.36", "o4-0.10", 0.16, 4, 0.5),
    AIR("lake112", "o4-0.18", "wait1-0.72", 0.30), one("splash112", "0+30.98", 3.2, 0.62, 0.10, fade=0.4), low("float1+0.10", "o5-0.10", 0.18, 3, 0.4), one("beds112", "only1-0.45", 2.7, 0.46, 0.0, fade=0.5),
    # music
    tune("music1-0.66", "wait1-0.72", 0.14, 0, 0.05, 0.6, lp=1500), tune("wait1-0.72", "p2-0.18", 0.22, 1, 0.05), tune("p2-0.18", "p3-0.20", 0.24, 2, 0.3), AIR("feet112", "p2-0.18", "p3-0.20", 0.30), low("wore2-0.10", "p3-0.20", 0.22, 0, 0.3),
    AIR("feet112", "p3-0.20", "q1-0.30", 0.14, 3.0, lp=1800), tune("p3-0.20", "nobody1-0.20", 0.13, 6, 0.4, 0.3, lp=1700), low("nobody1-0.10", "s3-0.20", 0.24, 1, 0.3), tune("s3-0.20", "through1-0.10", 0.10, 0, 0.3, 0.3, lp=1500), low("through1-0.05", "p4+0.60", 0.22, 2, 0.4),
    one("silk112", "looked1-0.35", 2.3, 0.42, 0.0, fade=0.3), low("used1-0.60", "q1-0.32", 0.24, 3, 0.2),
    # she can't
    AIR("day110", "q1-0.30", "q2-0.20", 0.18, 4.0), one("bike112", "fell1-0.12", 1.9, 0.54, 0.0, fade=0.2), AIR("room112", "q2-0.20", "out1-0.42", 0.20, 2.0), low("midn1-0.30", "some1+0.10", 0.18, 0, 0.4),
    one("below112", "0+71.78", 2.2, 0.92, 0.02, fade=0.3), low("below1-0.05", "r1-0.30", 0.26, 1, 0.3),
    # wheels
    one("sneak112", "gone1-0.42", 1.2, 0.36), AIR("room112", "out1-0.42", "r2-0.34", 0.16, 7.0), one("wheel112", "wheels1-0.10", 1.9, 0.56, 0.0, fade=0.3), tune("wheels1+0.35", "r2-0.34", 0.16, 8, 0.08),
    AIR("skate112", "r2-0.34", "held1-0.34", 0.34), tune("r2-0.34", "held1-0.34", 0.20, 0, 0.05), AIR("skate112", "held1-0.34", "r3-0.22", 0.32, 1.0), one("hold112", "held1+0.02", 1.4, 0.62), one("all112", "next2-0.05", 2.2, 0.50), tune("held1-0.34", "r3-0.22", 0.22, 2, 0.06),
    one("dizzy112", "r3-0.22", 2.35, 0.32, 0.0, fade=0.15), AIR("skate112", "r3-0.22", "two1-0.24", 0.18, 3.0), one("sit112", "two1-0.10", 4.2, 0.60, 0.0, fade=0.4), low("first1-0.10", "r4+0.10", 0.14, 0, 0.5),
    # three o'clock
    one("three112", "three3-0.30", 4.0, 0.46, 0.0, fade=0.8), one("bow112", "bowed1-0.55", 1.8, 0.40), low("t1-0.10", "u1-0.20", 0.20, 3, 0.2),
    # last week
    AIR("day110", "u1-0.26", "u3-0.22", 0.18, 8.0), tune("u1-0.20", "great1-0.02", 0.16, 0, 0.12), one("great112", "great1+0.10", 1.7, 0.42), tune("skates1-0.20", "left1-0.06", 0.15, 5, 0.08), one("off112", "left1-0.10", 1.75, 0.66, 0.10),
    AIR("room112", "u3-0.22", "end", 0.20, 4.0), one("rubber112", "u3-0.10", 0.95, 0.42), low("wear1+0.05", "end", 0.20, 0, 0.05, 0.1), one("below112", "tomo2+0.42", 0.70, 0.40, 0.02, fade=0.06),
]
SOUND = dict(drone=[("0", 0.0), ("worn1", 0.05), ("b1", 0.03), ("went1", 0.07), ("o3", 0.05), ("trees1", 0.0), ("wore2", 0.06), ("p3", 0.04), ("nobody1", 0.07), ("q1", 0.0), ("midn1", 0.05), ("below1", 0.08), ("r1", 0.0), ("tomo1", 0.05), ("u1", 0.0)],
             booms=[("0+30.98", 0.24), ("feet1+0.02", 0.18), ("up1+0.05", 0.20), ("used1+0.10", 0.16), ("below1+0.05", 0.20), ("tomo1+0.10", 0.14)], heart=[], sting=[])
EP = dict(
    slug="wornout", look="argent", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[], still=STILL,
    gap=0.55,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="My sister never gets out of bed at night. ... And every morning, her shoes are worn through.", pre=0.30, post=0.35, marks={"never1": "never", "bed1": "bed", "shoes1": "shoes", "worn1": "worn"}),
        dict(id="a2", text="These are from Monday.", post=0.50, marks={"these1": "These", "monday1": "Monday"}),
        dict(id="b1", text="We share a room. But every night, she hums me a song, and I'm asleep before it ends.", post=0.40,
             marks={"room1": "room", "hums1": "hums", "asleep1": "asleep", "ends1": "ends"}),
        dict(id="b2", text="So one night, I wore earmuffs.", post=0.60, marks={"earm1": "earmuffs"}),
        dict(id="o1", text="She knocked on her bed. Three times. ... And it went down. With her in it.", post=0.35, marks={"knock1": "knocked", "three1": "Three", "went1": "went", "with1": "With"}),
        dict(id="o2", text="So I jumped.", post=0.70, marks={"jump1": "jumped"}),
        dict(id="o3", text="We went past the kitchen. And the cellar. And then, there were trees. Silver ones.", post=0.45,
             marks={"kitch1": "kitchen", "cellar1": "cellar", "trees1": "trees", "silver1": "Silver"}),
        dict(id="o4", text="And then, water. And her bed just floated.", post=0.40, marks={"water1": "water", "float1": "floated"}),
        dict(id="s1", voice="sis112", text="It's heavier tonight.", post=0.40, marks={"heavy1": "heavier"}),
        dict(id="o5", gain=1.32, text="It wasn't the only one.", post=0.80, marks={"only1": "only"}),
        dict(id="p1", text="On the other side, there was music. And they were already waiting.", post=0.45, marks={"other1": "other", "music1": "music", "wait1": "waiting"}),
        dict(id="p2", text="They've been dancing for so long, they wore out their shoes. ... And then they wore out their feet.", post=0.70,
             marks={"long1": "long", "wore1": "wore", "wore2": "wore@2", "feet1": "feet"}),
        dict(id="p3", text="I asked her why she does it.", post=0.25, marks={"asked1": "asked"}),
        dict(id="s2", voice="sis112", text="If nobody comes down to dance, ... they come up.", post=0.45, marks={"nobody1": "nobody", "up1": "up"}),
        dict(id="s3", voice="sis112", text="And never let your shoes wear through before three.", post=0.35, marks={"never2": "never", "through1": "through"}),
        dict(id="p4", gain=1.18, text="I asked what happens then. She looked at where their feet used to be.", post=0.70, marks={"asked2": "asked", "looked1": "looked", "used1": "used"}),
        dict(id="q1", text="The next day, my sister fell off her bike.", post=0.45, marks={"next1": "next", "fell1": "fell"}),
        dict(id="q2", text="So that night, her bed stayed up here. And at midnight, somebody knocked. Three times.", post=1.75,
             marks={"stay1": "stayed", "midn1": "midnight", "some1": "somebody", "three2": "Three"}),
        dict(id="q3", text="From below.", post=0.70, marks={"below1": "below"}),
        dict(id="r1", text="My shoes would be gone by one o'clock. ... But shoes wear out. Wheels don't.", post=0.80,
             marks={"gone1": "gone", "out1": "out", "wheels1": "Wheels"}),
        dict(id="r2", text="They had never seen wheels. ... One of them held on to me. Then the next one. Then all of them.", post=0.80,
             marks={"seen1": "seen", "held1": "held", "next2": "next", "all1": "all"}),
        dict(id="r3", text="By one, they were dizzy. By two, they sat down. For the first time in three hundred years.", post=0.55,
             marks={"dizzy1": "dizzy", "two1": "two", "sit1": "sat", "first1": "first", "years1": "years"}),
        dict(id="r4", text="And at three, the tall one bowed.", post=0.30, marks={"three3": "three", "bowed1": "bowed"}),
        dict(id="t1", voice="tall112", text="Tomorrow?", post=0.70, marks={"tomo1": "Tomorrow"}),
        dict(id="u1", text="That was last week. My sister sleeps all night now. Her shoes look great.", post=0.45, marks={"week1": "week", "sleeps1": "sleeps", "great1": "great"}),
        dict(id="u2", gain=1.22, text="My skates had eight wheels. ... Now they have three.", post=0.65, marks={"skates1": "skates", "eight1": "eight", "now1": "Now", "left1": "three"}),
        dict(id="u3", text="What should I wear tomorrow?", post=0.35, marks={"wear1": "wear", "tomo2": "tomorrow"}),
        dict(id="tip", hold=0.05),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

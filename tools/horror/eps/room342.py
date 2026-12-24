"""Nightmare Minutes EP38: The Hotel Says My Mother Was Never Here. A told story, no gore.
Folklore (docs/horror/SLATE.md, story 38): the vanishing hotel room, told since the 1890s: a mother and her child at a Paris World's Fair, a doctor,
an errand across the city, and a room with other paper on the walls. The plague is the usual ending; the older papers and the last page are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

CX, RX, WX, VX = 40.0, 80.0, 120.0, 160.0                       # as in belle.py
KX_, KZ_, CT = 0.27, 1.788, 1.06


def look(p, q, ln, *cut):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    """keys: (time, value or tuple), eased between."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = ease(t, a, b)
            return tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return keys[-1][1]


SHOTS = (("0", "a2-0.20", "hook"), ("a2-0.20", "roses-0.45", "carry"), ("roses-0.45", "a3-0.30", "rose"), ("a3-0.30", "full-0.20", "tower"), ("full-0.20", "a4-0.35", "mother"), ("a4-0.35", "quiet-0.25", "doctor"), ("quiet-0.25", "a5-0.35", "note"),
         ("a5-0.35", "a6-0.35", "cab"), ("a6-0.35", "a7-0.30", "clerk"), ("a7-0.30", "a8-0.40", "book"), ("a8-0.40", "a9-0.35", "blue"), ("a9-0.35", "a10-0.35", "deny"), ("a10-0.35", "a11-0.35", "men"), ("a11-0.35", "a12-0.30", "wet"), ("a12-0.30", "a17-0.40", "wall"),
         ("a17-0.40", "tear-0.55", "run"), ("tear-0.55", "v2-0.45", "rip"), ("v2-0.45", "a18-0.35", "guests"), ("a18-0.35", "end", "last"))
DESK, CORR, ROOM, WALL = ("hook", "clerk", "book", "rip", "guests"), ("carry", "deny", "men", "run"), ("rose", "tower", "mother", "doctor", "note", "blue"), ("wet", "wall", "last")
GAIN = 1.5                                                      # all the small lights together
GOLD, WARM, ROSE, BLUE, MOON = (1.0, 0.70, 0.42), (1.0, 0.80, 0.58), (1.0, 0.62, 0.58), (0.52, 0.72, 1.0), (0.50, 0.62, 1.0)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import belle as A
    import birch as BI
    import nstage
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
    st.desk, st.corr, st.room, st.wall, st.cab = A.Desk(m, random.Random(4), sc), A.Corridor(m), A.Room(m, random.Random(5)), A.Wall(m), A.Cab(m, random.Random(7))
    st.out = A.Outside(m, random.Random(6), (st.room.wx, 0, 0), "p_out")
    st.ck, st.dr, st.w1, st.w2 = A.people(m)
    st.mo, st.da, st.gm = A.women(m)
    st.tools = A.Trade(m)
    st.bag = A.bag(m, A.H.empty("p_bagc"), "p_bagc")
    st.bag2 = A.bag(m, A.H.empty("p_bagd"), "p_bagd")
    st.recipe = A.sheet("p_recipe", [[(x, 0.0025 * math.cos(x * 30), z) for x in (-0.0525, -0.026, 0, 0.026, 0.0525)] for z in (-0.075, 0.075)], [[(q, v) for q in (0, 0.25, 0.5, 0.75, 1)] for v in (0, 1)], m["recipe"])
    st.ghost = A.Bulge(m)
    st.hand = {k: A.E.myhand("me" + k, m, m["meskin"], m["bone"], m["suit"], s, size=0.98) for k, s in (("l", -1), ("r", 1))}
    st.area = [A.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 16
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e * GAIN, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Finger and thumb of a hand (scaled by k) on something small. Returns the matrix of its wrist."""
    import bengal as B
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def clerk(st, t, u=0.0, smile=0.7, tilt=0.0, nod=0.03, yaw=0.0, x=-0.12):
    """He stands behind his counter with folded hands. u: how far he leans to us."""
    import bengal as B
    from mathutils import Matrix, Vector as V3
    for h in st.ck.hands:
        h.set((0.20, 0.24, 0.28, 0.34), 0.20)
    y = 1.02 - 0.05 * u
    a, b = V3((x - 0.185, y - 0.44, CT + 0.045)), V3((x + 0.185, y - 0.46, CT + 0.062))
    st.ck.pose(Matrix.Translation((x, y, 0)), lean=0.02 + 0.05 * u, nod=nod, tilt=tilt, turn=0.01 * math.sin(0.9 * t), hands=(B.grip(a, V3((0.95, -0.32, -0.10)), V3((0.05, 0, -1))), B.grip(b, V3((-0.95, -0.30, -0.10)), V3((-0.05, 0, -1)))), hint=(0.8, 0.45, -0.6))
    st.ck.look(yaw, 0, 0.90, smile)


def seated(st, t, lids=0.8, nod=0.06, turn=0.0, tilt=0.03):
    """My mother in her chair, hands in her lap."""
    import bengal as B
    from mathutils import Matrix, Vector as V3
    Mc = st.room.chair.matrix_basis
    R = Mc.to_3x3()
    for h in st.mo.hands:
        h.set((0.25, 0.28, 0.32, 0.38), 0.25)
    a, b = Mc @ V3((-0.120, -0.235, 0.615)), Mc @ V3((0.115, -0.255, 0.632))
    st.mo.pose(Mc @ Matrix.Translation((0, -0.02, 0.46)), nod=nod + 0.012 * math.sin(1.4 * t), turn=turn, tilt=tilt, hands=(B.grip(a, R @ V3((0.88, -0.42, -0.05)), R @ V3((0.05, 0.1, -1))), B.grip(b, R @ V3((-0.90, -0.36, -0.10)), R @ V3((-0.05, 0.1, -1)))))
    st.mo.look(0, 0, lids, 0.45)


def animate(st, f):
    import belle as A
    import bengal as B
    import birch as BI
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    st.sky((0.045, 0.032, 0.030), (0.016, 0.013, 0.020), 1.0), BI.mist((0.0, 0.0, 0.0))
    st.sun.data.energy = 0.0
    st.sc.view_settings.exposure = 0.45 if w in ("blue", "wet", "wall", "last", "cab", "tower") else 0.22
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    cam = f["cam"].translation
    # ---- places
    key, page, pen = None, None, None
    if w == "guests":
        u = ease(t, t0 + 0.05, T("v2+0.75"))
        kp = V3((-0.035, 0.52 - 0.10 * u, 1.36 + 0.07 * u))
        key = tr(kp) @ rot(PI + 0.25 + 0.3 * S(3.0 * t) * math.exp(-0.8 * max(0, t - T("v2+0.75"))), 4, "Z") @ rot(0.10 * S(5.0 * t), 4, "Y") @ Matrix.Scale(1.45, 4)
    if w == "rip":
        page = path(t, (t0 + 0.10, 0.04), (T("tear+0.10"), 0.30), (T("tear+0.75"), 1.0))
    st.desk.set(w in DESK, 0.55 if w == "rip" else 1.0, key, pen, page)
    st.corr.set(w in CORR, dict(run=0.55, deny=0.8, men=0.8).get(w, 1.0))
    st.room.set(w in ROOM, "blue" if w == "blue" else "rose", dict(blue=0.45, tower=0.25).get(w, 1.0))
    st.out.set(w in ROOM, *dict(tower=(-0.55, 0.074, -6.2), mother=(-3.3, 0.050, -5.0), blue=(0.0, 0.040, -5.0)).get(w, (0.0, 0.040, -5.0)))
    if w in ("wet", "wall"):
        P = lambda a, k: 0.0 if t < T(a) else max(0.002, 1.02 * ease(t, T(a), T(a) + k))    # noqa: E731
        pull = (P("pull-0.10", 1.05), P("under1-0.10", 0.95), P("under2-0.10", 0.75), P("under3-0.10", 0.75)) if w == "wall" else (0, 0, 0, 0)
        st.wall.set(True, tuple(1.0 if q >= 1.0 else q for q in pull), ease(t, T("wet-0.25"), T("wet+1.0")) if w == "wet" else 0.0)
    else:
        pull = (0, 0, 0, 0)
        st.wall.set(False)
    st.ghost.set(w == "last", ease(t, T("never2-0.55"), T("never2+0.85")) if w == "last" else 0.0, t)
    if w == "cab":
        s = t - t0
        n = 3 * s / (t1 - t0)
        q = n % 1.0
        st.cab.set(True, 7.5 * s, 24.0 - 48.0 * q, 0.005 * S(13 * s) * S(3.1 * s) + 0.004 * S(21 * s))
    else:
        st.cab.set(False)
    # ---- everybody is away unless the shot wants them
    for g in (st.ck, st.dr, st.w1, st.w2, st.mo, st.da, st.gm):
        g.hide()
    A.show(A.fam(st.bag) + A.fam(st.bag2) + [st.recipe], False), st.tools.hide()
    for h in st.hand.values():
        h.place()
    # ---- shot by shot
    if w == "hook":
        clerk(st, t, 0.0, 0.55 + 0.40 * ease(t, T("never-0.3"), T("never+0.3")), 0.05 * ease(t, T("never-0.3"), T("never+0.5")))
        fill(st, 0, (0.75, -0.6, 2.15), (-0.10, 0.95, 1.5), 0.6, 22, WARM), fill(st, 1, (-1.05, 0.3, 1.9), (-0.1, 1.0, 1.55), 0.4, 9, ROSE), fill(st, 2, (0.75, 0.9, 2.3), (KX_, 1.7, KZ_), 0.3, 6, GOLD)
    if w == "carry":
        A.show(A.fam(st.bag), True)
        b = 0.010 * abs(S(5.6 * t))
        fw = f["cam"].to_3x3() @ V3((0, 0, -1))
        yw = math.atan2(-fw.x, fw.y)
        Mb = tr((cam.x, cam.y, cam.z - 0.845 + b)) @ rot(yw, 4, "Z") @ tr((0.150, 0.60, 0)) @ rot(0.10 + 0.03 * S(5.6 * t), 4, "Z") @ rot(0.04 * S(5.6 * t), 4, "X")
        st.bag.matrix_world = Mb
        st.hand["r"].set((0.86, 0.90, 0.92, 0.94), 0.70)
        st.hand["r"].place(B.grip(Mb @ V3((0.046, -0.068, 0.462)), Mb.to_3x3() @ V3((-0.30, 0.62, -0.72)), Mb.to_3x3() @ V3((-0.92, -0.30, 0.12))))
        fill(st, 0, (CX + 0.55, cam.y - 0.6, 2.2), (CX - 0.2, cam.y + 1.4, 1.1), 0.8, 14, WARM)
    if w == "rose":
        seated(st, t, 0.85, 0.05, -0.18)
        fill(st, 0, (RX + 1.1, 0.5, 2.4), (RX + 0.1, 3.0, 0.9), 0.8, 34, WARM), fill(st, 1, (RX - 1.0, 0.7, 2.0), (RX + 0.5, 3.0, 1.0), 0.7, 13, ROSE)
    if w == "tower":
        fill(st, 0, (st.room.wx + 0.4, 3.2, 2.2), (st.room.wx, 4.4, 0.9), 0.6, 3.0, WARM)
    if w == "mother":
        u = ease(t, T("tired-0.3"), T("tired+0.7"))
        seated(st, t, 0.80 - 0.45 * u, 0.05 + 0.13 * u, 0.02, 0.03 + 0.06 * u)
        fill(st, 0, (RX + 1.25, 1.7, 1.9), (RX + 0.62, 3.0, 1.1), 0.6, 15, WARM), fill(st, 1, (RX - 0.3, 1.8, 1.5), (RX + 0.6, 3.0, 1.1), 0.5, 5, ROSE)
    if w == "doctor":
        u = ease(t, t0 - 0.4, T("eyes-0.10"))
        seated(st, t, 0.45, -0.06, -0.55, 0.05)
        st.dr.hands[1].set((0.10, 0.55, 0.65, 0.70), 0.35)
        st.dr.pose(tr((RX - 0.02, 2.62, 0)) @ rot(1.18, 4, "Z"), lean=0.10 + 0.20 * u, nod=0.10 + 0.20 * u, turn=0.05, hands=(None, None))
        st.dr.look(0, -6, 0.85, 0.0)
        fill(st, 0, (RX + 1.15, 1.5, 2.1), (RX + 0.35, 2.8, 1.2), 0.6, 18, WARM), fill(st, 1, (RX - 0.8, 1.4, 1.7), (RX + 0.1, 2.6, 1.4), 0.5, 7, ROSE)
    if w == "note":
        u, v = ease(t, t0 - 0.2, t0 + 0.7), ease(t, T("sent-0.15"), T("sent+0.75"))
        M = tr((RX + 0.02, 2.30, 0)) @ rot(0.10, 4, "Z")
        at = V3((RX + 0.13, 1.92, 1.02)).lerp(V3((RX + 0.150, 1.720, 1.365)), v)
        Mr = tr(at) @ rot(0.25, 4, "Z") @ rot(-0.35, 4, "X")
        A.show([st.recipe], v > 0.02)
        st.recipe.matrix_world = Mr
        st.dr.pose(M, lean=0.03 + 0.02 * v, nod=0.16 * (1 - u) + 0.03, turn=0.55 * (1 - u), hands=(None, hold(st.dr.hands[1], Mr @ V3((0.0, 0, -0.060)), V3((-0.42, -0.55, 0.72)), V3((-0.60, 0.70, 0.18)), 0.0035, st.dr.k)), hint=(0.8, 0.45, -0.6))
        st.dr.look(0, 0, 0.80, 0.0)
        fill(st, 0, (RX + 0.95, 1.0, 2.0), (RX + 0.05, 2.2, 1.6), 0.6, 15, WARM), fill(st, 1, (RX - 0.9, 1.3, 1.7), (RX, 2.2, 1.5), 0.4, 6, ROSE)
    if w == "cab":
        q = ((t - t0) * 7.5 / 9.0) % 1.0                        # a street lamp goes by
        fill(st, 0, (VX + 0.9 - 1.8 * q, 1.5, 1.6), (VX, 0.0, 1.2), 0.3, 4.0 * math.exp(-((q - 0.5) / 0.16) ** 2), GOLD), fill(st, 1, (VX + 0.5, -0.5, 1.9), (VX, 0.55, 1.2), 0.5, 3.0, WARM)
    if w == "clerk":
        u, v = ease(t, t0 + 0.15, T("smiled+0.25")), ease(t, T("v1-0.1"), T("v1+0.6"))
        clerk(st, t, 0.5 + 0.5 * v, 0.10 + 0.88 * u, 0.09 * v, 0.02 + 0.05 * v)
        st.ck.look(0, 0, 0.92 * (1 - 0.95 * math.exp(-((t - T("alone-0.02")) / 0.07) ** 2)), 0.10 + 0.88 * u)
        fill(st, 0, (0.62, -0.05, 1.95), (-0.10, 0.9, 1.6), 0.45, 9, WARM), fill(st, 1, (-0.95, 0.35, 1.7), (-0.1, 0.95, 1.6), 0.35, 5, ROSE)
    if w == "book":
        # my name at 341, and nothing between 341 and 343
        a, b = V3((0.092, 0.176, CT + 0.050)), V3((0.062, 0.166, CT + 0.050))
        tip = path(t, (t0 - 0.1, tuple(a + V3((0.10, -0.12, 0.10)))), (T("mine-0.05"), tuple(a)), (T("hers-0.35"), tuple(a + V3((0.075, 0, 0)))), (T("hers+0.10"), tuple(b + V3((0.0, 0, 0.004)))), (t1, tuple(b + V3((0.085, 0, 0)))))
        Fd = V3((-0.46, 0.80, -0.38)).normalized()
        st.hand["r"].set((0.12, 0.80, 0.88, 0.92), 0.55), st.hand["r"].place(B.grip(V3(tip) - Fd * 0.168 + V3((-0.020, -0.010, 0.014)), Fd, V3((0.10, -0.30, -1))))
        fill(st, 0, (-0.5, 0.75, 1.95), (0.08, 0.12, CT), 0.35, 6.5, WARM), fill(st, 1, (0.7, -0.4, 1.9), (0.1, 0.1, CT), 0.5, 3.2, ROSE)
    if w == "blue":
        fill(st, 0, (RX + 1.1, 0.5, 2.4), (RX + 0.1, 3.0, 0.9), 0.8, 30, BLUE), fill(st, 1, (RX - 1.0, 0.7, 2.0), (RX + 0.5, 3.0, 1.0), 0.7, 20, (0.8, 0.9, 1.0))
    if w == "deny":
        no = 0.16 * S(4.2 * (t - T("never3-0.35"))) * ease(t, T("never3-0.35"), T("never3-0.05")) * (1 - ease(t, T("never3+0.6"), T("never3+1.0")))
        st.dr.pose(tr((CX - 0.12, 2.05, 0)) @ rot(0.06, 4, "Z"), lean=0.02, nod=0.04, turn=no, hands=(None, None))
        st.dr.look(0, 0, 0.86, 0.0)
        fill(st, 0, (CX + 0.55, 0.9, 2.0), (CX - 0.1, 2.0, 1.6), 0.5, 11, WARM), fill(st, 1, (CX - 0.62, 1.2, 1.6), (CX - 0.1, 2.0, 1.6), 0.35, 4.5, BLUE)
    if w == "men":
        s = 0.62 * (t - t0)
        st.tools.walk(st, s, t, CX)
        fill(st, 0, (CX + 0.5, 0.2, 2.3), (CX, 2.6, 1.0), 0.8, 17, WARM), fill(st, 1, (CX - 0.4, 3.6, 2.3), (CX, 2.0, 1.2), 0.6, 9, GOLD), fill(st, 2, (CX + 0.45, -1.5, 2.1), (CX - 0.1, 0.8, 1.3), 0.5, 9, WARM)
    if w == "wet":
        u, v = ease(t, T("put-0.35"), T("put+0.30")), ease(t, T("wet-0.30"), T("wet+0.35"))
        at = V3((WX + 0.045, -0.034, 1.345)) + V3((0.05, -0.26, -0.24)) * (1 - u) + V3((0.085, -0.120, -0.105)) * v
        st.hand["r"].set((0.06 + 0.10 * v, 0.05 + 0.12 * v, 0.06 + 0.14 * v, 0.08 + 0.16 * v), 0.02)
        st.hand["r"].place(B.grip(at, V3((-0.10, 0.02 + 0.10 * v, 1)), V3((0.35 * v, 1, 0.0))))
        fill(st, 0, (WX + 0.75, -0.75, 1.95), (WX, 0, 1.4), 0.4, 6.5, BLUE), fill(st, 1, (WX - 0.8, -0.30, 1.75), (WX, 0, 1.4), 0.25, 3.4, GOLD)
    if w == "wall":
        for k in range(4):
            if 0 < pull[k] < 0.97:
                p, q = st.wall.grip(k, pull[k])
                g = (q - p).normalized()
                at = p + g * 0.020
                hr = st.hand["r"]
                hr.place(hold(hr, at, V3((-0.30, 0.52, 0.80)), V3((-0.30, 0.86, -0.40)), 0.0035))
        fill(st, 0, (WX + 0.75, -0.95, 2.05), (WX, 0, 1.4), 0.4, 8.0, WARM), fill(st, 1, (WX - 0.95, -0.45, 1.6), (WX, 0, 1.4), 0.3, 3.6, BLUE)
    if w == "run":
        fill(st, 0, (CX + 0.5, cam.y - 1.2, 2.3), (CX, cam.y - 3.0, 1.0), 0.8, 8, WARM)
    if w == "rip":
        pv = st.desk.page.data.vertices
        at = V3(pv[16 * 14 + 12].co)
        d = V3(pv[14 * 14 + 12].co) - V3(pv[17 * 14 + 12].co)
        F = V3((-0.35, -0.72, -0.42)).normalized()
        wr = hold(st.ck.hands[1], at, F, V3((-0.75, 0.20, -0.55)), 0.0035, st.ck.k)
        st.ck.hands[0].set((0.10, 0.12, 0.16, 0.20), 0.05)
        ue = ease(t, T("mine2-0.75"), T("mine2-0.10"))
        st.ck.pose(tr((0.03, 0.98, 0)), lean=0.09, nod=0.26 - 0.22 * ue, turn=0.02, tilt=0.06 * ue, hands=(B.grip(V3((-0.215, 0.37, CT + 0.062)), V3((0.55, -0.80, -0.16)), V3((0.05, 0, -1))), wr), hint=(0.8, 0.45, -0.6))
        st.ck.look(0, 0, 0.72 + 0.20 * ue, 0.95 * ue)
        del d
        fill(st, 0, (0.75, -0.5, 1.95), (0.05, 0.7, 1.35), 0.5, 11, WARM), fill(st, 1, (-0.95, 0.2, 1.8), (0.0, 0.8, 1.4), 0.35, 6, ROSE)
    if w == "guests":
        kp = key.translation
        Fd = V3((-0.55, -0.80, 0.02)).normalized()
        wr = hold(st.ck.hands[0], kp + V3((0, 0, -0.006)), V3((-0.80, -0.50, -0.20)), V3((0.42, -0.86, -0.25)), 0.0052, st.ck.k)
        del Fd
        st.ck.pose(tr((0.44, 0.92, 0)) @ rot(-0.30, 4, "Z"), lean=0.05, nod=0.05, turn=-0.06, hands=(wr, None), hint=(0.8, 0.45, -0.6))
        st.ck.look(0, 0, 0.9, 0.9)
        v = ease(t, T("v2+0.5"), T("v2+1.2"))
        st.da.pose(tr((-0.10, -0.62, 0)) @ rot(PI - 0.05, 4, "Z"), nod=0.03 + 0.04 * v, turn=-0.10 * v, hands=(None, None)), st.da.look(0, 2, 0.95, 0.60 + 0.35 * v)
        st.gm.pose(tr((-0.60, -0.80, 0)) @ rot(PI - 0.22, 4, "Z") @ Matrix.Scale(0.94, 4), nod=0.08, tilt=0.05, turn=0.05 * S(0.8 * t), hands=(None, None)), st.gm.look(0, 0, 0.62, 0.45)
        fill(st, 0, (0.35, 0.75, 2.15), (-0.30, -0.7, 1.4), 0.5, 19, WARM), fill(st, 1, (-1.2, 0.4, 1.9), (-0.3, -0.7, 1.3), 0.5, 8, ROSE), fill(st, 2, (-0.6, 1.5, 2.2), (0.3, 0.6, 1.3), 0.4, 4, GOLD)
    if w == "last":
        fill(st, 0, (WX + 0.95, -0.42, 1.95), (WX, 0, 1.40), 0.22, 9.0, WARM), fill(st, 1, (WX - 0.9, -0.7, 1.5), (WX, 0, 1.4), 0.4, 1.8, BLUE)


FOCUS = dict(hook=(-0.10, 0.95, 1.55), carry=(CX - 0.3, 0.9, 1.2), rose=(RX + 0.55, 2.95, 1.2), tower=(RX + 0.42, 25.0, 2.0), mother=(RX + 0.60, 2.95, 1.30), doctor=(RX + 0.25, 2.6, 1.45), note=(RX + 0.05, 2.12, 1.58), cab=(VX, 12.0, 1.5), clerk=(-0.12, 0.85, 1.58), book=(0.10, 0.10, CT),
             blue=(RX, 3.0, 1.0), deny=(CX - 0.1, 1.95, 1.6), wet=(WX, -0.02, 1.42), wall=(WX, -0.01, 1.42), run=(CX, -1.0, 1.0), rip=(0.10, 0.45, 1.30), guests=(-0.15, -0.55, 1.45), last=(WX, -0.02, 1.4))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    p = (CX, 5.0 - 0.62 * (f["t"] - t0), 1.4) if w == "men" else FOCUS[w]
    return max(0.10, -(f["cam"].inverted() @ V3(p)).z)


def movers(st):
    import belle as A
    mesh = lambda *r: [o for q in r for o in A.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), clerk=st.ck.parts(), doctor=st.dr.parts(), one=st.w1.parts(), two=st.w2.parts(), mother=st.mo.parts(), daughter=st.da.parts(), granny=st.gm.parts(), bag=mesh(st.bag), bag2=mesh(st.bag2), rolls=mesh(st.tools.rolls), pail=mesh(st.tools.pail), key=mesh(st.desk.key)), (
        "moon", "cam", "l_hairt", "l_beard", "l_groom", "h_hair", "p_strip", "p_note", "p_paste", "p_glass", "p_rim")


CAMERA = [
    ("0.0", *look((0.06, -0.62, 1.60), (0.045, 1.2, 1.555), 30)), ("a2-0.20", *look((0.05, -0.44, 1.61), (0.045, 1.2, 1.580), 31)),
    ("a2-0.20", *look((CX + 0.12, -1.75, 1.46), (CX - 0.55, 1.45, 1.18), 21, "cut")), ("roses-0.45", *look((CX + 0.16, 0.05, 1.46), (CX - 0.80, 1.55, 1.22), 21)),
    ("roses-0.45", *look((RX + 0.35, 0.22, 1.55), (RX - 0.06, 3.6, 1.14), 20, "cut")), ("a3-0.30", *look((RX + 0.35, 0.80, 1.50), (RX + 0.02, 3.6, 1.14), 21)),
    ("a3-0.30", *look((RX + 0.13, 3.05, 1.50), (RX + 0.13, 34.0, 5.2), 27, "cut")), ("full-0.20", *look((RX + 0.14, 3.60, 1.56), (RX + 0.06, 34.0, 5.4), 28)),
    ("full-0.20", *look((RX + 0.22, 1.40, 1.32), (RX + 0.60, 3.05, 1.12), 36, "cut")), ("a4-0.35", *look((RX + 0.30, 1.62, 1.30), (RX + 0.60, 3.05, 1.18), 38)),
    ("a4-0.35", *look((RX - 0.05, 0.95, 1.46), (RX + 0.27, 2.85, 1.28), 31, "cut")), ("quiet-0.25", *look((RX + 0.02, 1.15, 1.45), (RX + 0.28, 2.85, 1.30), 32)),
    ("quiet-0.25", *look((RX + 0.10, 1.12, 1.56), (RX + 0.04, 2.25, 1.545), 36, "cut")), ("a5-0.35", *look((RX + 0.10, 1.02, 1.56), (RX + 0.07, 2.25, 1.50), 34)),
    ("a5-0.35", *look((VX + 0.05, -0.62, 1.30), (VX, 0.6, 1.36), 29, "cut")), ("a6-0.35", *look((VX + 0.03, -0.40, 1.32), (VX, 0.6, 1.37), 30)),
    ("a6-0.35", *look((-0.02, 0.02, 1.62), (-0.115, 0.95, 1.575), 40, "cut")), ("a7-0.30", *look((-0.04, 0.12, 1.62), (-0.115, 0.95, 1.585), 42)),
    ("a7-0.30", *look((0.085, -0.30, 1.52), (0.075, 0.120, 1.075), 41, "cut")), ("a8-0.40", *look((0.070, -0.16, 1.39), (0.066, 0.098, 1.085), 43)),
    ("a8-0.40", *look((RX + 0.35, 0.22, 1.55), (RX - 0.06, 3.6, 1.14), 20, "cut")), ("nobag-0.20", *look((RX + 0.35, 0.80, 1.50), (RX - 0.25, 3.6, 1.05), 21)), ("a9-0.35", *look((RX + 0.30, 0.55, 1.50), (RX - 0.05, 2.1, 0.62), 22)),
    ("a9-0.35", *look((CX + 0.10, 1.02, 1.62), (CX - 0.11, 2.0, 1.60), 42, "cut")), ("a10-0.35", *look((CX + 0.08, 1.10, 1.62), (CX - 0.11, 2.0, 1.60), 44)),
    ("a10-0.35", *look((CX + 0.42, -1.35, 1.42), (CX - 0.18, 3.0, 1.10), 23, "cut")), ("a11-0.35", *look((CX + 0.42, -1.75, 1.42), (CX - 0.18, 2.6, 1.10), 23)),
    ("a11-0.35", *look((WX + 0.10, -0.92, 1.50), (WX, 0, 1.41), 40, "cut")), ("a12-0.30", *look((WX + 0.07, -0.74, 1.47), (WX, 0, 1.42), 42)),
    ("a12-0.30", *look((WX + 0.05, -1.22, 1.48), (WX, 0, 1.42), 38, "cut")), ("year1+0.3", *look((WX + 0.03, -0.92, 1.48), (WX, 0, 1.46), 40)), ("year3+0.2", *look((WX + 0.02, -0.68, 1.50), (WX, 0, 1.485), 42)), ("a16-0.10", *look((WX + 0.02, -0.72, 1.50), (WX, 0, 1.48), 42)), ("a17-0.40", *look((WX + 0.04, -1.30, 1.50), (WX, 0, 1.44), 37)),
    ("a17-0.40", *look((CX + 0.10, 4.30, 1.50), (CX - 0.05, -2.0, 1.05), 20, "cut")), ("tear-0.55", *look((CX - 0.05, 0.20, 1.46), (CX - 0.02, -3.0, 1.00), 20)),
    ("tear-0.55", *look((0.02, -0.72, 1.56), (0.05, 0.75, 1.36), 33, "cut")), ("v2-0.45", *look((0.05, -0.48, 1.54), (0.06, 0.75, 1.38), 36)),
    ("v2-0.45", *look((-0.30, 1.30, 1.60), (-0.12, -0.65, 1.38), 28, "cut")), ("a18-0.35", *look((-0.27, 1.14, 1.60), (-0.12, -0.65, 1.39), 29)),
    ("a18-0.35", *look((WX - 0.42, -1.02, 1.46), (WX, 0, 1.40), 36, "cut")), ("end", *look((WX - 0.30, -0.70, 1.45), (WX, 0, 1.405), 40)),
]

EP = dict(
    slug="room342", look="belle", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    pairs=[("handr", "bag"), ("clerk", "key"), ("one", "rolls"), ("two", "pail")],
    mix=[
        ("desk_bell", 0.0, 2.4, 0.4, dict(loop=False, fade=0.2, fadein=0.002)),
        ("kitchen_clock", 0, "a2-0.20", 0.18, dict(fade=0.05, fadein=0.03)),
        ("bare_steps", "a2-0.20", "roses-0.45", 0.3, dict(loop=False, fade=0.2, fadein=0.002, lp=1500)),
        ("lamp_buzz", "a2-0.20", "roses-0.45", 0.09, dict(fade=0.05, fadein=0.03, lp=1600)),
        ("latch_door", "roses-0.55", "a3-0.35", 0.3, dict(loop=False, fade=0.2, fadein=0.002)),
        ("hearth", "roses-0.45", "a3-0.30", 0.2, dict(fade=0.05, fadein=0.03)),
        ("curtain_wind", "a3-0.30", "full-0.20", 0.26, dict(fade=0.05, fadein=0.03)),
        ("midnight_bells", "a3-0.10", "full-0.20", 0.22, dict(loop=False, fade=0.2, fadein=0.002, lp=1800)),
        ("hearth", "full-0.20", "a4-0.35", 0.2, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("cloth_tilt", "tired-0.2", "a4-0.35", 0.16, dict(loop=False, fade=0.2, fadein=0.002)),
        ("kitchen_clock", "a4-0.35", "a5-0.35", 0.21, dict(fade=0.05, fadein=0.03, start=1.0)),
        ("paper_flutter", "sent+0.05", "a5-0.35", 0.34, dict(loop=False, fade=0.2, fadein=0.002)),
        ("coach", "a5-0.35", "a6-0.35", 0.56, dict(fade=0.05, fadein=0.03)),
        ("home_door", "a6-0.50", "smiled", 0.32, dict(loop=False, fade=0.2, fadein=0.002)),
        ("kitchen_clock", "a6-0.35", "a8-0.40", 0.2, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("env_slide", "hers-0.35", "hers+0.7", 0.15, dict(loop=False, fade=0.2, fadein=0.002, lp=3200)),
        ("latch_door", "a8-0.50", "nobag", 0.4, dict(loop=False, fade=0.2, fadein=0.002)),
        ("lamp_buzz", "a8-0.40", "a9-0.35", 0.13, dict(fade=0.05, fadein=0.03, lp=1800)),
        ("curtain_wind", "a8-0.40", "a9-0.35", 0.17, dict(fade=0.05, fadein=0.03, lp=1400)),
        ("kitchen_clock", "a9-0.35", "a10-0.35", 0.2, dict(fade=0.05, fadein=0.03, start=3.0)),
        ("many_steps", "a10-0.35", "a11-0.35", 0.3, dict(fade=0.05, fadein=0.03, lp=1500)),
        ("trunk_creak", "a10+0.6", "a10+4.0", 0.16, dict(loop=False, fade=0.2, fadein=0.002, lp=2400)),
        ("palm_wet", "put+0.20", "put+0.72", 0.42, dict(loop=False, fade=0.2, fadein=0.002)),
        ("palm_wet", "wet-0.22", "wet+0.6", 0.52, dict(loop=False, fade=0.2, fadein=0.002, start=0.5)),
        ("slow_drips", "wet+0.2", "a12-0.30", 0.28, dict(fade=0.05, fadein=0.03)),
        ("wall_rip", "pull-0.12", "her+0.4", 0.62, dict(loop=False, fade=0.2, fadein=0.002)),
        ("wall_rip", "under1-0.12", "under1+1.6", 0.6, dict(loop=False, fade=0.2, fadein=0.002, rate=0.94)),
        ("wall_rip", "under2-0.12", "under2+1.2", 0.56, dict(loop=False, fade=0.2, fadein=0.002, rate=1.18)),
        ("wall_rip", "under3-0.12", "under3+1.2", 0.56, dict(loop=False, fade=0.2, fadein=0.002, rate=1.28)),
        ("lamp_buzz", "a12-0.30", "a17-0.40", 0.12, dict(fade=0.05, fadein=0.03, lp=1800)),
        ("hall_run", "a17-0.42", "tear-0.30", 0.52, dict(loop=False, fade=0.2, fadein=0.002)),
        ("page_rip", "tear+0.02", "mine2-0.2", 0.6, dict(loop=False, fade=0.2, fadein=0.002)),
        ("kitchen_clock", "tear-0.55", "v2-0.45", 0.18, dict(fade=0.05, fadein=0.03)),
        ("desk_bell", "v2-0.42", "v2+1.6", 0.4, dict(loop=False, fade=0.2, fadein=0.002)),
        ("keys_small", "v2+0.35", "a18-0.35", 0.36, dict(loop=False, fade=0.2, fadein=0.002)),
        ("kitchen_clock", "v2-0.45", "a18-0.35", 0.18, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("lamp_buzz", "a18-0.35", "end", 0.13, dict(fade=0.05, fadein=0.03, lp=1800)),
        ("wall_push", "never2-0.60", "end", 0.62, dict(loop=False, fade=0.2, fadein=0.002)),
    ],
    sound=dict(drone=[("0", 0.30), ("a3", 0.18), ("a4", 0.40), ("a6", 0.50), ("a8", 0.58), ("a10", 0.40), ("a11", 0.62), ("a13", 0.55), ("a15", 0.72), ("a17", 0.60), ("v2", 0.20), ("a18", 0.55), ("end", 0.62)], booms=[("never", 0.30), ("sent", 0.26), ("alone", 0.34), ("wet", 0.36), ("year1", 0.32), ("year2", 0.34), ("year3", 0.38), ("a16", 0.40), ("mine2", 0.46), ("never2+0.2", 0.46)], heart=[("a11", "a12-0.4")], sting=[]),
    say=[
        dict(id="a1", text="The hotel says my mother was never here.", post=0.55, marks={"never": "never"}),
        dict(id="a2", text="But I carried her bag up to room 342 myself. It had roses on the walls.", post=0.75, marks={"roses": "It"}),
        dict(id="a3", text="Paris, 1889. The World's Fair. ... The whole city was full, and she was tired from the ship.", post=0.75, marks={"full": "The@2", "tired": "tired"}),
        dict(id="a4", text="The house doctor came. He looked at her eyes. ... He went very quiet. And then he sent me across the city, for medicine.", post=0.75, marks={"eyes": "eyes", "quiet": "He@2", "sent": "And"}),
        dict(id="a5", text="The carriage took four hours. And I'd swear we passed that tower three times.", post=0.8, marks={"swear": "And"}),
        dict(id="a6", text="When I got back, the clerk smiled at me.", post=0.35, marks={"smiled": "smiled"}),
        dict(id="v1", text="Sir... you arrived alone.", post=0.75, voice="clerk", marks={"alone": "alone"}),
        dict(id="a7", text="My name was in the book. ... Hers wasn't.", post=0.95, marks={"mine": "name", "hers": "Hers"}),
        dict(id="a8", text="So he showed me room 342. Blue paper on the walls. A different bed. No bag.", post=0.85, marks={"nobag": "No"}),
        dict(id="a9", text="The doctor said we'd never met.", post=0.80, marks={"never3": "never"}),
        dict(id="a10", text="People will tell you it was the plague. That she was gone within the hour, and with the whole world in town, nobody could ever find out.", post=0.8),
        dict(id="a11", text="Maybe. ... But I put my hand on that wall. And it was wet.", post=0.8, marks={"put": "put", "wet": "wet"}),
        dict(id="a12", text="So I pulled. ... And there were her roses.", post=0.75, marks={"pull": "pulled", "her": "And"}),
        dict(id="a13", text="And under the roses, another paper, with a date in pencil. 1878.", post=0.6, marks={"under1": "under", "year1": "1878"}),
        dict(id="a14", text="Under that, 1867. And under that, 1855.", post=0.75, marks={"under2": "Under", "year2": "1867", "under3": "And", "year3": "1855"}),
        dict(id="a15", text="Every World's Fair.", post=0.6),
        dict(id="a16", text="She wasn't the first.", post=0.95),
        dict(id="a17", text="I ran down to the desk. And the clerk was tearing a page out of the book. ... Mine.", post=1.0, marks={"tear": "And", "mine2": "Mine"}),
        dict(id="v2", text="Welcome to Paris. Room 342.", post=0.75, voice="clerk"),
        dict(id="a18", text="And now the hotel says I was never here, either.", post=1.1, marks={"never2": "never"}),
    ],
    spoken={"342": "three forty-two", "1889": "eighteen eighty-nine", "1878": "eighteen seventy-eight", "1867": "eighteen sixty-seven", "1855": "eighteen fifty-five"},
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

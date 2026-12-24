"""Nightmare Minutes EP34: Something Keeps Putting Bricks Under My Bed. A told story, no gore.
Folklore (docs/horror/SLATE.md, story 34): the Tokoloshe of southern Africa, small, comes at night, and beds stand on bricks so that he
cannot reach the sleeper. The bed that keeps growing, and why, is ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

BH, TOP, HX, BYH = 0.085, 0.50, 60.0, -0.62                     # as in gogo.py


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


SHOTS = (("0", "alone-0.30", "hook"), ("alone-0.30", "a2-0.30", "alone"), ("a2-0.30", "four-0.25", "hut"), ("four-0.25", "b2-0.30", "legs4"), ("b2-0.30", "c2-0.30", "shadow"), ("c2-0.30", "a3-0.35", "reach"),
         ("a3-0.35", "a4-0.35", "truck"), ("a4-0.35", "a5-0.30", "one"), ("a5-0.30", "sounds-0.25", "two"), ("sounds-0.25", "a6-0.30", "photo"), ("a6-0.30", "slept-0.20", "grow"), ("slept-0.20", "a7-0.35", "sleep"),
         ("a7-0.35", "a9-0.30", "five"), ("a9-0.30", "now-0.25", "grow2"), ("now-0.25", "a10-0.35", "chair"), ("a10-0.35", "around-0.40", "pov1"), ("around-0.40", "heard-0.25", "clock"), ("heard-0.25", "a11-0.30", "heard"),
         ("a11-0.30", "with-0.30", "lift"), ("with-0.30", "a12-0.35", "pov2"), ("a12-0.35", "a13-0.40", "feet"), ("a13-0.40", "a14-0.35", "under"), ("a14-0.35", "a15-0.40", "small"), ("a15-0.40", "end+9", "last"))
HUT = ("hut", "legs4", "shadow", "reach", "small")
NIGHT = ("sleep", "pov1", "clock", "heard", "lift", "pov2", "feet", "under")
#          sky low, sky high, strength, haze, sun power, sun colour, sun direction, exposure
MORN = ((1.0, 0.86, 0.68), (0.52, 0.68, 0.86), 1.5, (0.86, 0.80, 0.70), 5.0, (1.0, 0.80, 0.56), (-0.36, -1.0, -0.74), 0.0)
GREY = ((0.66, 0.72, 0.78), (0.50, 0.58, 0.68), 1.3, (0.62, 0.68, 0.74), 0.8, (0.90, 0.95, 1.0), (-0.36, -1.0, -0.90), 0.0)
DARK = ((0.085, 0.080, 0.095), (0.012, 0.020, 0.040), 1.0, (0.070, 0.066, 0.080), 0.0, (0.6, 0.8, 1.0), (-0.36, -1.0, -0.5), 0.55)
INHUT = (*DARK[:7], 0.95)
LATE = ((1.0, 0.50, 0.26), (0.20, 0.27, 0.42), 1.0, (0.72, 0.44, 0.30), 2.2, (1.0, 0.56, 0.28), (0.80, 0.52, -0.22), 0.0)
CANDLE, CITY, WARM, COOL = (1.0, 0.56, 0.22), (0.55, 0.78, 1.0), (1.0, 0.80, 0.58), (0.72, 0.86, 1.0)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def bricks(T, t, w):
    """How many stand under every leg."""
    if w == "grow":
        return 2 if t < T("three-0.02") else 3 if t < T("four2-0.02") else 4
    if w == "grow2":
        return 5 if t < T("six-0.02") else 6 if t < T("seven-0.02") else 7
    return dict(one=1, two=2, photo=2, sleep=4, five=5, chair=7, pov1=7, clock=7, heard=7, lift=7, pov2=8, feet=8, under=8).get(w, 8)


def build(st):
    import bpy
    import birch as BI
    import gogo as K
    import nightcar as N
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 700
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = K.mats()
    st.bed = K.Bed(m)
    st.stk, st.stkh = K.Stacks(m, "c", 1, 8, 4), K.Stacks(m, "h", 3, 4)
    st.room = K.Room(m, random.Random(4), sc)
    st.city = K.city(m, random.Random(9))
    st.hut = K.Hut(m, random.Random(6), sc)
    st.shadow = K.Shadow(m, sc, bpy.app.tempdir)
    st.gogo = K.Gogo(m)
    st.tk = K.Toko(m)
    st.reach = {k: K.Reach(m, "rk" + k, s, q) for k, s, q in (("r", 1, 1.38), ("small", 1, 0.66))}
    st.hand = K.E.myhand("meh", m, m["me"], m["men"], m["pj"], 1, size=0.98)
    st.feet = K.Shins(m)
    st.sleeper = K.sleeper(m)
    st.loose = [K.brick(m, "k_loose", 41 + k, k == 1) for k in range(2)]
    st.edge = K.blankside(m)
    st.truck = N.Pickup(N.mats(), sc)
    for o in list(K.fam(st.truck.root)):
        if o.name.startswith(("n_crate", "n_can")):
            bpy.data.objects.remove(o)
    st.truckobs = [o for o in K.fam(st.truck.root) if o.type != "EMPTY"]
    st.area = [K.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 16
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bengal as B
    import birch as BI
    import gogo as K
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    hut, night, truck = w in HUT, w in NIGHT, w == "truck"
    city = not hut and not truck
    n = bricks(T, t, w)
    grey = (w == "grow" and n == 4) or (w == "grow2" and n == 6) or w in ("five", "two")
    lo, hi, k, mi, se, scol, sdir, ex = DARK if night else INHUT if hut else LATE if truck else GREY if grey else MORN
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 0.0 if hut else se, scol, 0.012
    st.sun.matrix_world = V3(sdir).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    for a in st.area:
        a.data.energy = 0.0
    # ---- places
    chair = None
    if w in ("chair", "last", "pov1", "clock", "heard", "grow2") and not (w == "grow2" and n < 7):
        chair = tr((0.95, 1.12, 0)) @ rot(-PI / 2 - 0.16, 4, "Z")
    if w == "hook":
        chair = tr((0.95, 1.12, 0)) @ rot(-PI / 2 - 0.16, 4, "Z")
    minutes = 184 + 0.4 * (t - t0) if night else 426
    sway = 0.0
    if w == "pov2":
        sway = 0.050 * math.exp(-0.5 * max(0, t - t0 - 0.9)) * S(5.2 * (t - t0 - 0.9)) * ease(t, t0 + 0.9, t0 + 1.0)
    st.room.set(city, minutes, chair, sway, 1.0 if w == "photo" else 0.0)
    st.city.set(city, 1.0 if night else 0.05)
    flick = st.hut.set(hut or truck, t, 0.0 if truck else 1.0, truck, truck, truck)
    # ---- the bed and what it stands on
    lift = 0.0
    if w == "lift":
        a, b = T("a11+0.05"), T("slowly+0.15")
        lift = 0.112 * ease(t, a, b) - (0.112 - BH) * ease(t, t1 - 0.55, t1 - 0.25)
        lift += 0.0016 * S(31 * t) * ease(t, a, a + 0.2) * (1 - ease(t, b - 0.2, b))
    if w == "pov2":
        lift = -BH * (1 - ease(t, t0 - 0.4, t0 + 1.9))
    if w == "under":
        lift = 0.030 * ease(t, T("making-0.05"), T("making+0.75"))
    G = tr((HX, BYH, 0)) if hut or truck else Matrix.Identity(4)
    quilt = "in" if w in ("sleep", "pov1", "heard", "lift", "pov2", "feet", "under", "clock") else "open" if w in ("one",) else "made"
    if truck:
        g = T("a4-0.35") - T("a3-0.35")
        u = (t - t0) / g
        y = -10.2 - 6.0 * u
        x = HX + float(st.hut.way(y))
        dx = float(st.hut.way(y - 1.0)) - float(st.hut.way(y))
        z = float(K.ground(0, y)) + 0.006 * S(17 * t) + 0.004 * S(29 * t)
        pitch = math.atan2(float(K.ground(0, y - 1.5)) - float(K.ground(0, y + 1.5)), 3.0)
        st.truck.place(x, y, PI + math.atan2(dx, 1.0) * -1.0, z)
        M = st.truck.root.matrix_world.copy()
        M = M @ rot(pitch, 4, "X") @ rot(0.010 * S(5.0 * t), 4, "Y")
        st.truck.root.matrix_world = M
        st.bed.set(M @ tr((0, -2.68, 0.75)) @ Matrix.Scale(0.92, 4), "made")
    else:
        st.truck.place(0, -900, 0)
        st.bed.set(G @ tr((0, 0, (4 if hut else n) * BH + lift)), quilt, True)
    K.show(st.truckobs, truck), st.truck.lights(0.55 if truck else 0.0, 0.0, 0.0, 1.0, 0.25)
    st.stk.set(Matrix.Identity(4) if city else None, n), st.stkh.set(G if hut or truck else None, 4)
    # ---- everybody is away unless the shot wants them
    st.gogo.hide(), st.tk.hide(), st.hand.place(), st.feet.set(None), st.shadow.set(k=0.0)
    for r in st.reach.values():
        r.set()
    for o in st.loose:
        K.show([o], False)
    K.show(st.sleeper, w == "sleep"), K.show([st.edge], w == "heard")
    for o in st.sleeper:
        o.matrix_world = tr((0, 0, n * BH))
    st.edge.matrix_world = tr((0, 0, n * BH))
    # ---- light in the city room
    if city and not night:
        e = 0.62 if grey else 1.0
        fill(st, 0, (1.06, 1.88, 1.50), (0.3, -0.4, 0.5), 0.9, 50 * e, (0.86, 0.92, 1.0) if grey else (1.0, 0.92, 0.82)), fill(st, 1, (0.3, -2.45, 2.25), (0.0, 0.6, 0.6), 1.7, 40 * e, (0.86, 0.92, 1.0))
    if city and night:
        fill(st, 0, (1.06, 1.90, 1.62), (0.1, -0.6, 0.4), 0.75, 26.0, CITY), fill(st, 1, (1.45, -2.2, 2.3), (0.0, 0.4, 0.4), 1.4, 10.0, (0.44, 0.66, 0.95))
    if hut:
        fill(st, 0, (HX - 0.9, -1.4, 1.7), (HX + 0.3, 0.3, 0.7), 0.9, 26.0 * flick, (1.0, 0.66, 0.36)), fill(st, 1, (HX + 0.3, 1.0, 2.6), (HX + 0.1, 0.0, 0.3), 1.0, 10.0, (0.45, 0.62, 0.95))
    if truck:
        fill(st, 0, (HX + 0.1, -1.75, 1.6), (HX, 0.4, 0.0), 0.7, 70.0, (1.0, 0.66, 0.42)), fill(st, 1, (HX, 1.2, 2.5), (HX, 0.0, 0.0), 1.0, 26.0, (0.60, 0.70, 0.95))
    # ---- shot by shot
    if w == "hook":
        fill(st, 2, (1.5, -1.6, 0.9), (0.46, 0.0, 0.4), 0.6, 7.0, WARM)
    if w == "alone":
        fill(st, 2, (0.6, -0.4, 2.2), (-1.6, -0.9, 1.3), 0.8, 13.0, (1.0, 0.92, 0.82))
    if w in ("hut", "legs4", "shadow"):
        sm = path(t, (T("a2"), 0.30), (T("a2+1.6"), 0.65))
        Gm = tr((HX + 0.40, BYH + 0.78, 4 * BH + TOP + 0.012)) @ rot(0.75, 4, "Z")
        hands = [None, None]
        R3 = Gm.to_3x3()
        on = lambda x, y, z: Gm @ V3((x, y, z))    # noqa: E731
        hands = [B.grip(on(s * 0.085, -0.300, 0.155), R3 @ V3((-s * 0.30, -1, -0.10)), R3 @ V3((0, 0.05, -1))) for s in (-1, 1)]
        nod, turn, lk = 0.10 + 0.02 * S(1.3 * t), -0.30, (0, -4)
        if w == "hut":                                          # she looks at you, then down at the bricks
            u = ease(t, T("a2+1.3"), T("a2+2.1"))
            nod, turn, lk = 0.06 + 0.20 * u, -0.28 - 0.25 * u, (-6 * u, -4 - 14 * u)
        if w == "shadow":
            u = ease(t, T("small_-0.45"), T("small_+0.10"))
            H0, a0 = hands[0], V3((HX + 0.80, -0.14, 1.055 + 0.006 * S(2.1 * t)))
            p = H0.translation.lerp(a0, u) + V3((0, 0, 0.10 * S(PI * u)))
            H1 = B.grip(p, V3((0.93, 0.05, 0.06)), V3((0.0, 0.10, -1)))
            hands[0] = B.grip(p, (R3 @ V3((0.30, -1, -0.10))).lerp(V3((0.93, 0.05, 0.06)), u), V3((0.0, 0.10, -1)))
            v = ease(t, T("night_-0.10"), T("night_+0.45"))
            nod, turn, lk = 0.05 + 0.10 * u - 0.12 * v, -0.10 + 0.35 * u - 0.62 * v, (8 * u - 10 * v, -10 * u + 9 * v)
        st.gogo.pose(Gm, nod, turn, 0.02 * S(1.1 * t), hands, lk, 0.80, sm, swing=0.05 * S(2.0 * t))
        for h in st.gogo.g.hands:
            h.set((0.16, 0.18, 0.20, 0.22), 0.15)
        if w == "shadow":
            st.gogo.g.hands[0].set(tuple(0.16 - 0.12 * u for _ in range(4)), 0.05)
            g = ease(t, T("small_+0.05"), T("small_+0.70"))
            fl = 0.010 * S(9.1 * t) + 0.006 * S(17 * t + 1)
            st.shadow.set(0.715 + 0.004 * S(7.3 * t), 0.0, 1.00 + fl, 0.90 * g, ease(t, T("night_+0.05"), T("night_+0.9")), 0.02 * S(1.7 * t))
            fill(st, 0, (HX - 0.7, -1.5, 1.9), (HX + 0.9, 0.9, 0.8), 0.9, 34.0 * flick, (1.0, 0.70, 0.42)), fill(st, 2, (HX + 0.9, -0.9, 2.0), (HX + 1.35, 1.6, 0.6), 0.5, 13.0 * flick, (1.0, 0.72, 0.44))
    if w == "legs4":
        fill(st, 2, (HX + 1.5, -1.5, 0.9), (HX + 0.46, -0.6, 0.2), 0.5, 12.0 * flick, CANDLE)
    if w == "reach":
        a, b, c = T("c2+0.25"), T("high+0.10"), T("reach_-0.10")
        p = path(t, (a, (0.24, 0.30, 0.10)), (a + 0.85, (0.415, 0.110, 0.225)), (b, (0.430, 0.100, 0.345)), (c, (0.440, 0.094, 0.470)), (c + 0.45, (0.440, 0.094, 0.505)), (c + 0.95, (0.436, 0.096, 0.485)), (t1 + 0.35, (0.40, 0.13, 0.380)))
        st.reach["small"].set(G @ B.grip(p, V3((0.12, -0.10, 1.0)), V3((0.75, -0.62, 0.0))), path(t, (a, 0.35), (a + 0.8, 0.30), (c, 0.12), (c + 0.45, 0.0), (c + 1.0, 0.34)) + 0.05 * S(6 * t) * (t < c), 0.15)
        fill(st, 2, (HX + 1.35, -1.15, 1.45), (HX + 0.46, -0.6, 0.3), 0.5, 16.0 * flick, CANDLE)
    if w == "one":
        u = ease(t, T("first-0.10"), T("first+0.55"))
        v = ease(t, T("first+0.15"), T("first+0.80"))
        st.feet.set([tr((0.60 + 0.165 * k + 0.02 * k, 0.70 + 0.05 * k, 0.26 * (1 - q))) @ rot(PI / 2 - 0.10 + 0.16 * k, 4, "Z") @ rot(-0.30 * (1 - q), 4, "X") for k, q in ((0, u), (1, v))] if False else
                    [tr((0.655, 0.36 + 0.21 * k, 0.24 * (1 - q))) @ rot(PI / 2 + (0.10 if k else -0.12), 4, "Z") @ rot(0.34 * (1 - q), 4, "X") for k, q in ((0, u), (1, v))], T("one1") < t)
        fill(st, 2, (1.55, -0.9, 1.2), (0.5, 0.2, 0.0), 0.6, 8.0, WARM)
    if w == "two":
        u = ease(t, T("two_-0.05"), T("two_+0.50"))
        p = V3((0.66, -0.150, 0.250)).lerp(V3((0.555, -0.075, 0.176)), u) + V3((0.0, 0.0, 0.0015 * S(2 * t)))
        p += V3((-0.030, 0, 0)) * ease(t, T("two_+0.7"), T("two_+1.3"))
        st.hand.set((0.20, 0.24, 0.30, 0.38), 0.12), st.hand.place(B.grip(p + V3((0.115, -0.052, 0.062)), V3((-0.86, 0.36, -0.42)), V3((-0.36, 0.05, -0.90))))
        fill(st, 2, (1.4, -1.2, 0.9), (0.46, 0.0, 0.1), 0.6, 20.0, WARM)
    if w == "photo":
        r = st.room
        u = ease(t, T("her-0.25"), T("her+0.35"))
        yaw = 0.60 - 0.22 * u
        Mp = tr((r.nx + 0.115, r.ny + 0.075, r.nz)) @ rot(yaw, 4, "Z") @ rot(-0.16, 4, "X")
        r.photo.matrix_world = Mp
        g = ease(t, T("sounds+0.35"), T("her-0.35")) - ease(t, T("tuck-0.10"), T("tuck+0.60"))
        e = Mp @ V3((0.074, -0.004, 0.105))
        p = e + (V3((0.30, -0.34, 0.10)) * (1 - g))
        st.hand.set((0.42, 0.46, 0.52, 0.60), 0.42)
        st.hand.place(B.grip(p + V3((0.080, -0.098, 0.030)), V3((-0.56, 0.80, -0.10)), V3((-0.72, -0.50, 0.12))))
        fill(st, 2, (-0.2, 0.6, 1.5), (-0.8, 1.7, 0.6), 0.5, 5.0, WARM)
    else:
        st.room.photo.matrix_world = tr((st.room.nx + 0.115, st.room.ny + 0.075, st.room.nz)) @ rot(0.38 if w not in ("one", "two") else 0.60, 4, "Z") @ rot(-0.16, 4, "X") if city else K.FAR
    if w in ("grow", "grow2", "chair"):
        fill(st, 2, (1.55, -2.3, 1.7), (0.0, 0.4, 0.5), 0.9, 15.0 if not grey else 8.0, WARM if not grey else COOL)
    if w == "sleep":
        fill(st, 2, (-0.7, 1.3, 1.9), (0.0, 0.8, 0.8), 0.5, 3.6, (0.50, 0.72, 1.0))
    if w == "five":
        fill(st, 2, (1.30, -0.95, 0.75), (0.46, 0.0, 0.40), 0.45, 5.5, (0.92, 0.95, 1.0))
    if w in ("pov1", "pov2"):
        fill(st, 2, (0.95, 1.7, 2.2), (0.0, -0.4, 1.2), 0.6, 3.2, CITY)
    if w == "clock":
        fill(st, 2, (0.2, 0.7, 1.9), (-0.85, 1.6, 0.6), 0.5, 11.0, CITY)
    if w == "heard":
        a = T("heard-0.02")
        u = path(t, (a, 0.0), (a + 0.42, 0.42), (a + 0.62, 0.42), (a + 1.10, 1.0))
        bx, by, yaw = 0.985 - 0.46 * u, 0.36 + 0.10 * u, 0.55 - 0.40 * u
        o = st.loose[0]
        K.show([o], True)
        o.matrix_world = tr((bx, by, 0.001)) @ rot(yaw, 4, "Z")
        h = tr((bx, by, 0)) @ rot(yaw, 4, "Z")
        st.reach["r"].set(h @ B.grip(V3((-0.205, 0.020, 0.150)), V3((0.93, -0.06, 0.02)), V3((0.05, 0.0, -1.0))), (0.30, 0.34, 0.36, 0.34), 0.25)
        fill(st, 2, (1.55, -0.5, 1.9), (0.75, 0.4, 0.0), 0.5, 13.0, CITY)
    if w == "lift":
        a, b = T("a11+0.75"), T("slowly+0.35")
        u = path(t, (a, 0.0), (b, 1.0))
        z = n * BH + 0.004 + 0.020 * (1 - ease(t, b - 0.05, b + 0.18))
        q = V3((0.46, 0.02, z)) + V3((-0.26, 0.30, 0.0)) * (1 - u)
        o = st.loose[1]
        K.show([o], u > 0.0)
        o.matrix_world = tr(q) @ rot(0.35 * (1 - u), 4, "Z")
        g = path(t, (b + 0.14, 0.0), (b + 0.66, 1.0))
        hq = q + V3((-0.074, 0.092, BH + 0.026)) + V3((-0.12, 0.42, -0.06)) * g + V3((0, 0, 0.024 * S(PI * min(1, g * 2.5))))
        c = 0.34 - 0.16 * ease(t, b + 0.12, b + 0.30)
        st.reach["r"].set(B.grip(hq, V3((0.03, -1.0, 0.06)), V3((0.0, -0.06, -1.0))) if u > 0.0 else None, (c, c, c, c), 0.10, up=True)
        fill(st, 2, (1.45, -0.7, 1.25), (0.46, 0.05, 0.62), 0.45, 15.0, CITY), fill(st, 3, (-0.7, -0.9, 0.30), (0.46, 0.1, 0.60), 0.4, 5.0, (0.9, 0.72, 0.5))
    if w in ("feet", "under"):
        I = Matrix.Identity(4)
        if w == "feet":
            a, b = T("some-0.10"), T("out_+0.55")
            u, v = path(t, (a, 0.0), (b, 1.0)), path(t, (a + 0.30, 0.0), (b + 0.30, 1.0))
            st.tk.pose(I, (u, v), hold=False, body=False)
            for e, s, q in zip(st.tk.toes, (-1, 1), (0.0, 0.6)):    # and when they are out, they spread
                e.scale = (1 + 0.10 * ease(t, b + 0.45 + q * 0.3, b + 0.95 + q * 0.3), 1, 1)
            fill(st, 2, (0.9, -2.1, 0.9), (0.0, -0.3, 0.2), 0.5, 4.5 + 12.5 * ease(t, a - 0.35, a + 0.45), CITY)
        else:
            op = ease(t, T("a13+0.35"), T("a13+0.60")) * (1 - 0.97 * math.exp(-((t - T("never+0.30")) / 0.075) ** 2))
            v = ease(t, T("never-0.15"), T("never+0.55"))
            r = ease(t, T("making-0.05"), T("making+0.75"))
            st.tk.pose(I, (1, 1), head=(0.06 - 0.10 * r, 0.16 * v - 0.06 * r, 0.10 * v), open_=op, hold=True, curl=0.52)
            fill(st, 2, (0.75, -1.5, 1.05), (0.0, 0.1, 0.4), 0.45, 9.0, CITY), fill(st, 3, (-0.85, 0.7, 0.35), (0.0, 0.6, 0.6), 0.5, 3.4 * ease(t, T("a13-0.1"), T("a13+1.4")), (1.0, 0.72, 0.45))
    if w == "small":
        v = ease(t, T("maybe-0.05"), T("maybe+0.55"))
        bl = 1 - 0.97 * math.exp(-((t - T("maybe+0.85")) / 0.075) ** 2)
        st.tk.pose(G @ tr((0.03, 0.52, 0)) @ Matrix.Scale(0.40, 4), (1, 1), head=(-0.06 - 0.16 * v, 0.16 * v, 0.05), open_=bl, hold=False, curl=0.35, big=1.32)
        fill(st, 2, (HX + 0.5, -1.75, 0.8), (HX, 0.0, 0.2), 0.4, 15.0, (0.62, 0.80, 1.0)), fill(st, 0, (HX - 1.0, -1.0, 1.2), (HX, 0.1, 0.2), 0.5, 7.0 * flick, CANDLE), fill(st, 1, (HX + 0.3, 1.2, 0.5), (HX, 0.2, 0.2), 0.5, 5.0, (0.55, 0.72, 1.0))
    if w == "last":
        fill(st, 2, (1.5, -1.6, 0.9), (0.46, 0.0, 0.4), 0.6, 7.0, WARM)


FOCUS = dict(alone=(-1.55, -0.70, 1.40), hut=(HX + 0.42, 0.10, 1.35), legs4=(HX + 0.46, -0.62, 0.20), shadow=(HX + 0.90, 0.40, 1.00), reach=(HX + 0.46, -0.55, 0.42), truck=(HX, -1.5, 0.3), one=(0.50, 0.15, 0.10), two=(0.50, -0.03, 0.14),
             photo=(-0.80, 1.72, 0.62), grow=(0.2, 0.3, 0.6), grow2=(0.2, 0.3, 0.6), sleep=(0.0, 0.9, 1.0), five=(0.46, -0.03, 0.40), chair=(0.4, 0.3, 0.9), clock=(-0.84, 1.60, 0.59), heard=(0.80, 0.42, 0.05), lift=(0.44, 0.02, 0.65),
             under=(0.0, 0.32, 0.62), small=(HX + 0.02, 0.0, 0.25))


def focus(st, f):
    from mathutils import Vector as V3
    t = f["t"]
    w, t0, t1 = shot(st.T, t)
    P = FOCUS.get(w)
    if w in ("hook", "last"):
        P = (0.44, 0.02, 0.42)
    if w == "feet":
        P = (0.0, -0.30, 0.20)
    if w == "pov1":
        return 1.9
    if w == "pov2":
        return 1.3
    return max(0.12, -(f["cam"].inverted() @ V3(P)).z)


def movers(st):
    import gogo as K
    mesh = lambda *r: [o for q in r for o in K.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(hand=mesh(st.hand.root), rhand=mesh(st.reach["r"].h.root), shand=mesh(st.reach["small"].h.root), feet=mesh(*st.feet.e), gogo=st.gogo.parts(), toko=st.tk.parts(), tkh=mesh(*[h.root for h in st.tk.hand]), tkb=[st.tk.brick],
                bed=st.bed.hard, quilt=list(st.bed.q.values()), chair=st.room.ch, loose=list(st.loose), stacks=st.stk.all, stackh=st.stkh.all), ("k_mark", "k_shadow", "h_hair", "k_quilt", "k_pillow", "k_tuft")


def _grow(a, b, ln):
    return look((1.47, -2.02, 1.02), (0.10, 0.55, 0.84), ln, *(("cut",) if a else ()))


E0 = look((1.02, -0.86, 0.115), (0.40, 0.08, 0.50), 24)          # the first picture and the last one
CAMERA = [
    ("0.0", *E0), ("0.9", *look((1.05, -0.95, 0.24), (0.38, 0.10, 0.60), 24)), ("alone-0.30", *look((1.30, -1.55, 1.12), (0.22, 0.40, 1.00), 22)),
    ("alone-0.30", *look((0.42, -1.42, 1.50), (-1.58, -0.72, 1.34), 27, "cut")), ("a2-0.30", *look((0.10, -1.28, 1.48), (-1.58, -0.64, 1.36), 31)),
    ("a2-0.30", *look((HX + 0.66, -1.96, 1.32), (HX + 0.06, 0.35, 0.92), 19, "cut")), ("four-0.25", *look((HX + 0.60, -1.72, 1.26), (HX + 0.12, 0.35, 0.92), 20)),
    ("four-0.25", *look((HX + 1.12, -1.46, 0.36), (HX + 0.44, -0.58, 0.22), 29, "cut")), ("b2-0.30", *look((HX + 1.06, -1.40, 0.28), (HX + 0.44, -0.58, 0.24), 31)),
    ("b2-0.30", *look((HX + 0.42, -1.76, 1.24), (HX + 0.86, 0.42, 0.88), 31, "cut")), ("c2-0.30", *look((HX + 0.44, -1.68, 1.22), (HX + 1.02, 0.42, 0.84), 34)),
    ("c2-0.30", *look((HX + 1.10, -0.98, 1.10), (HX + 0.47, -0.50, 0.40), 27, "cut")), ("a3-0.35", *look((HX + 1.04, -0.94, 1.02), (HX + 0.47, -0.50, 0.42), 29)),
    ("a3-0.35", *look((HX - 0.04, 1.84, 1.62), (HX + 0.02, -2.15, -1.05), 18, "cut")), ("a4-0.35", *look((HX - 0.02, 1.74, 1.60), (HX + 0.04, -2.15, -0.85), 19)),
    ("a4-0.35", *look((1.26, -0.88, 0.70), (0.56, 0.24, 0.05), 36, "cut")), ("a5-0.30", *look((1.18, -0.78, 0.60), (0.56, 0.22, 0.07), 38)),
    ("a5-0.30", *look((0.98, -0.72, 0.38), (0.49, 0.02, 0.13), 33, "cut")), ("sounds-0.25", *look((0.92, -0.64, 0.34), (0.49, 0.02, 0.13), 35)),
    ("sounds-0.25", *look((-0.40, 0.92, 0.98), (-0.83, 1.74, 0.63), 36, "cut")), ("a6-0.30", *look((-0.46, 1.02, 0.92), (-0.82, 1.74, 0.63), 39)),
    ("a6-0.30", *_grow(1, 0, 21)), ("slept-0.20", *_grow(0, 0, 21)),
    ("slept-0.20", *look((1.12, -0.86, 1.56), (0.02, 0.86, 0.80), 24, "cut")), ("a7-0.35", *look((1.00, -0.62, 1.50), (0.02, 0.92, 0.82), 26)),
    ("a7-0.35", *look((1.02, -0.80, 0.52), (0.45, 0.02, 0.33), 31, "cut")), ("a8-0.10", *look((0.98, -0.74, 0.50), (0.45, 0.02, 0.34), 33)), ("a9-0.30", *look((0.72, -0.42, 0.44), (0.45, 0.0, 0.385), 40)),
    ("a9-0.30", *_grow(1, 0, 21)), ("now-0.25", *_grow(0, 0, 21)),
    ("now-0.25", *look((1.38, -2.10, 0.62), (0.30, 0.55, 1.00), 21, "cut")), ("a10-0.35", *look((1.30, -1.90, 0.62), (0.30, 0.55, 1.06), 22)),
    ("a10-0.35", *look((0.02, 1.64, 1.44), (0.0, -0.9, 1.40), 18, "cut")), ("around-0.40", *look((0.02, 1.62, 1.44), (0.0, -0.9, 1.46), 19)),
    ("around-0.40", *look((-0.32, 1.12, 1.36), (-0.87, 1.61, 0.62), 46, "cut")), ("heard-0.25", *look((-0.38, 1.18, 1.26), (-0.86, 1.61, 0.61), 52)),
    ("heard-0.25", *look((0.44, 0.92, 1.50), (0.84, 0.32, 0.0), 24, "cut")), ("a11-0.30", *look((0.46, 0.88, 1.44), (0.82, 0.34, 0.0), 25)),
    ("a11-0.30", *look((1.00, -0.84, 0.80), (0.42, 0.06, 0.63), 31, "cut")), ("with-0.30", *look((0.94, -0.76, 0.77), (0.42, 0.06, 0.65), 33)),
    ("with-0.30", *look((0.02, 1.62, 1.42), (0.0, 0.0, 1.62), 18, "cut")), ("with+1.7", *look((0.02, 1.62, 1.50), (0.0, 0.0, 1.76), 18)), ("a12-0.35", *look((0.02, 1.62, 1.505), (0.0, 0.0, 1.76), 18)),
    ("a12-0.35", *look((0.16, -1.62, 0.20), (0.0, 0.0, 0.36), 24, "cut")), ("a13-0.40", *look((0.10, -1.36, 0.17), (0.0, 0.0, 0.30), 25)),
    ("a13-0.40", *look((0.14, -1.42, 0.44), (0.0, 0.3, 0.54), 27, "cut")), ("a14-0.35", *look((0.07, -0.86, 0.50), (0.01, 0.3, 0.57), 30)),
    ("a14-0.35", *look((HX + 0.30, -1.66, 0.38), (HX + 0.02, -0.15, 0.30), 32, "cut")), ("a15-0.40", *look((HX + 0.20, -1.20, 0.32), (HX + 0.02, -0.12, 0.25), 37)),
    ("a15-0.40", *look((1.30, -1.70, 0.95), (0.22, 0.40, 0.95), 22, "cut")), ("end-0.45", *E0), ("end", *E0),
]

EP = dict(
    slug="bricks", look="gogo", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    pairs=[("hand", "stacks"), ("rhand", "loose"), ("shand", "stackh"), ("feet", "bed"), ("tkh", "tkb"), ("toko", "bed"), ("toko", "stacks"), ("gogo", "bed"), ("rhand", "stacks"), ("shand", "bed"), ("rhand", "bed"), ("tkh", "stacks")],
    mix=[
        ("dawn", 0, "a2-0.30", 0.24, dict(fade=0.05, fadein=0.03)), ("kitchen_clock", 0, "a2-0.30", 0.14, dict(fade=0.05, fadein=0.03, lp=2600)),
        ("brick_set", 0.0, 1.1, 0.62, dict(loop=False, fade=0.2, fadein=0.002)), ("latch_shut", "alone-0.30", "alone+0.2", 0.22, dict(loop=False, fade=0.2, fadein=0.002)),
        ("night_plains", "a2-0.30", "c2-0.30", 0.34, dict(fade=0.05, fadein=0.03)), ("hearth", "a2-0.30", "a3-0.35", 0.12, dict(fade=0.05, fadein=0.03, lp=1800)),
        ("candle_flare", "a2-0.28", "a2+0.8", 0.22, dict(loop=False, fade=0.2, fadein=0.002)), ("bed_creak", "a2+0.9", "a2+2.0", 0.20, dict(loop=False, fade=0.2, fadein=0.002)),
        ("brick_set", "four-0.24", "four+0.8", 0.34, dict(loop=False, fade=0.2, fadein=0.002, rate=0.94)), ("cloth_tilt", "small_-0.45", "small_+0.4", 0.24, dict(loop=False, fade=0.2, fadein=0.002)),
        ("breath_cold", "small_+0.10", "night_-0.1", 0.20, dict(loop=False, fade=0.2, fadein=0.002, lp=2200)), ("clay_crack", "night_+0.02", "night_+1.4", 0.22, dict(loop=False, fade=0.2, fadein=0.002)),
        ("night_plains", "c2-0.30", "a3-0.35", 0.24, dict(fade=0.05, fadein=0.03, lp=1500)), ("clay_crack", "c2+0.25", "c2+1.9", 0.28, dict(loop=False, fade=0.2, fadein=0.002, start=0.1)),
        ("paws", "high-0.35", "reach_+0.1", 0.18, dict(fade=0.05, fadein=0.03)), ("clay_crack", "reach_+0.4", "a3-0.35", 0.30, dict(loop=False, fade=0.2, fadein=0.002, rate=0.9)),
        ("noon_field", "a3-0.35", "a4-0.35", 0.24, dict(fade=0.05, fadein=0.03, lp=3000)), ("truck_rumble", "a3-0.35", "a4-0.35", 0.34, dict(fade=1.6, fadein=0.03, lp=900)),
        ("curtain_wind", "notb-0.4", "a4-0.35", 0.26, dict(fade=0.1, fadein=0.4)), ("dawn", "a4-0.35", "a6-0.30", 0.30, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("bare_steps", "first+0.1", "one1-0.05", 0.40, dict(loop=False, fade=0.1, fadein=0.03)), ("wool_coat", "first-0.1", "first+0.9", 0.24, dict(loop=False, fade=0.2, fadein=0.002)),
        ("hand_pats", "two_-0.02", "two_+0.25", 0.34, dict(loop=False, fade=0.2, fadein=0.002, lp=1800)), ("kitchen_clock", "sounds-0.25", "a6-0.30", 0.17, dict(fade=0.05, fadein=0.03)),
        ("cup_down", "her-0.05", "her+0.6", 0.36, dict(loop=False, fade=0.2, fadein=0.002)), ("dawn", "a6-0.30", "slept-0.20", 0.26, dict(fade=0.05, fadein=0.03, start=5.0)),
        ("brick_set", "three-0.06", "four2-0.08", 0.62, dict(loop=False, fade=0.2, fadein=0.002)), ("brick_set", "four2-0.06", "slept-0.20", 0.66, dict(loop=False, fade=0.2, fadein=0.002, rate=0.95)),
        ("old_sleep", "slept-0.20", "a7-0.35", 0.36, dict(fade=0.05, fadein=0.03)), ("ice_hum", "a7-0.35", "a9-0.30", 0.22, dict(fade=0.05, fadein=0.03)),
        ("kitchen_clock", "a7-0.35", "a9-0.30", 0.20, dict(fade=0.05, fadein=0.03, start=1.0)), ("slow_drips", "five_", "a9-0.30", 0.22, dict(fade=0.1, fadein=0.2)),
        ("dawn", "a9-0.30", "a10-0.35", 0.26, dict(fade=0.05, fadein=0.03, start=1.0)), ("brick_set", "six-0.06", "seven-0.08", 0.66, dict(loop=False, fade=0.2, fadein=0.002, rate=0.91)),
        ("brick_set", "seven-0.06", "now-0.25", 0.70, dict(loop=False, fade=0.2, fadein=0.002, rate=0.87)), ("trunk_creak", "now+0.1", "now+1.4", 0.26, dict(loop=False, fade=0.2, fadein=0.002)),
        ("suburb_night", "a10-0.35", "a12-0.35", 0.24, dict(fade=0.05, fadein=0.03, lp=1600)), ("kitchen_clock", "a10-0.35", "around-0.40", 0.24, dict(fade=0.05, fadein=0.03, lp=2600)),
        ("kitchen_clock", "around-0.40", "heard-0.25", 0.44, dict(fade=0.05, fadein=0.03)), ("brick_drag", "heard-0.18", "a11-0.30", 0.64, dict(loop=False, fade=0.2, fadein=0.002)),
        ("brick_drag", "around+0.35", "heard-0.20", 0.15, dict(loop=False, fade=0.2, fadein=0.002, lp=900)), ("bed_creak", "a11+0.02", "slowly+0.2", 0.62, dict(loop=False, fade=0.2, fadein=0.002)),
        ("ship_under", "a11-0.30", "with-0.30", 0.22, dict(fade=0.05, fadein=0.03, lp=700)), ("brick_drag", "a11+0.72", "slowly+0.36", 0.55, dict(loop=False, fade=0.2, fadein=0.002, start=0.7)),
        ("brick_set", "slowly+0.42", "with-0.30", 0.78, dict(loop=False, fade=0.2, fadein=0.002, rate=0.84)),
        ("bed_creak", "with-0.28", "a12-0.35", 0.50, dict(loop=False, fade=0.2, fadein=0.002, rate=0.86)), ("ship_under", "with-0.30", "a12-0.35", 0.24, dict(fade=0.05, fadein=0.03, lp=700)),
        ("night_plains", "a12-0.35", "a13-0.40", 0.18, dict(fade=0.05, fadein=0.03, lp=900)), ("bed_slide", "some-0.12", "out_+0.60", 0.40, dict(loop=False, fade=0.2, fadein=0.002, rate=0.9)),
        ("clay_crack", "some+0.1", "a13-0.6", 0.44, dict(loop=False, fade=0.2, fadein=0.002)), ("ice_hum", "a13-0.40", "a14-0.35", 0.24, dict(fade=0.05, fadein=0.03)),
        ("breath_cold", "a13-0.2", "never-0.1", 0.34, dict(loop=False, fade=0.2, fadein=0.002, rate=0.8, lp=1600)),
        ("clay_crack", "never-0.1", "making-0.2", 0.34, dict(loop=False, fade=0.2, fadein=0.002, rate=0.85)),
        ("bed_creak", "making-0.05", "a14-0.35", 0.56, dict(loop=False, fade=0.2, fadein=0.002, rate=0.8)), ("night_plains", "a14-0.35", "a15-0.40", 0.34, dict(fade=0.05, fadein=0.03, start=3.0)),
        ("hearth", "a14-0.35", "a15-0.40", 0.12, dict(fade=0.05, fadein=0.03, lp=1800)), ("clay_crack", "maybe-0.05", "maybe+1.0", 0.30, dict(loop=False, fade=0.2, fadein=0.002, rate=1.2)),
        ("dawn", "a15-0.40", "end", 0.28, dict(fade=0.05, fadein=0.03)), ("kitchen_clock", "a15-0.40", "end", 0.16, dict(fade=0.05, fadein=0.03, lp=2600)),
        ("brick_set", "eight-0.06", "eight+1.0", 0.80, dict(loop=False, fade=0.2, fadein=0.002, rate=0.80)),
    ],
    sound=dict(drone=[(0, 0.9), ("a2-0.3", 0.5), ("b2-0.3", 0.7), ("c2-0.3", 0.8), ("a3-0.35", 0.6), ("a4-0.35", 0.4), ("a5-0.3", 0.5), ("a6-0.3", 0.6), ("a7-0.35", 1.2), ("a9-0.3", 0.9), ("a10-0.35", 0.9), ("heard-0.25", 1.4), ("a11-0.3", 1.5), ("a12-0.35", 0.6),
                      ("out_", 1.7), ("a13-0.4", 1.0), ("making", 1.5), ("a14-0.35", 0.6), ("a15-0.4", 1.0), ("end-0.2", 1.3)],
               booms=[(0.02, 0.40), ("a7-0.33", 0.44), ("a11-0.28", 0.42), ("out_-0.02", 0.42), ("making-0.02", 0.44), ("eight-0.02", 0.44)], heart=[("a10+0.4", "a11-0.3")], sting=[]),
    say=[
        dict(id="a1", text="Every morning, there's one more brick under my bed. And I live alone.", post=0.75, marks={"more": "more", "alone": "And"}),
        dict(id="a2", text="My gogo... my grandmother... kept her bed up on bricks. Four under every leg.", post=0.55, marks={"granny": "grandmother", "four": "Four"}),
        dict(id="b2", text="Because of the Tokoloshe, she said. He's small. He comes at night.", post=0.6, marks={"toko": "Tokoloshe", "small_": "small", "night_": "comes"}),
        dict(id="c2", text="And if your bed is high enough... he can't reach you.", post=0.85, marks={"high": "high", "reach_": "reach"}),
        dict(id="a3", text="When she died, I took her bed back to the city. The bed. Not the bricks.", post=0.75, marks={"city": "city", "notb": "Not"}),
        dict(id="a4", text="The first morning, there was one. One brick, under every leg.", post=0.6, marks={"first": "first", "one1": "one"}),
        dict(id="a5", text="The next morning, two. And I know how that sounds, but I wasn't scared. I thought... it's her. She's still tucking me in.", post=0.7, marks={"two_": "two", "sounds": "And", "her": "her", "tuck": "tucking"}),
        dict(id="a6", text="Three... ... Four. ... I hadn't slept that well in years.", post=0.75, marks={"three": "Three", "four2": "Four", "slept": "I"}),
        dict(id="a7", text="Then... five.", post=0.45, marks={"five_": "five"}),
        dict(id="a8", text="My gogo never used five.", post=0.9, marks={"never5": "never"}),
        dict(id="a9", text="Six... ... Seven. ... Now I need a chair to get into bed.", post=0.7, marks={"six": "Six", "seven": "Seven", "now": "Now"}),
        dict(id="a10", text="So last night, I didn't sleep. I just lay there, and I listened. And around three... I heard the bricks.", post=1.15, marks={"listen": "listened", "around": "And@2", "heard": "I@4"}),
        dict(id="a11", text="The bed went up. Slowly. ... With me in it.", post=1.2, marks={"slowly": "Slowly", "with": "With"}),
        dict(id="a12", text="And then, right underneath me... somebody stretched out his legs.", post=1.5, marks={"under_": "underneath", "some": "somebody", "out_": "stretched"}),
        dict(id="a13", text="He's not trying to reach me. He never was. ... He was making room.", post=0.95, marks={"never": "never", "making": "making"}),
        dict(id="a14", text="Gogo said he was small. ... Maybe he was, back then.", post=0.9, marks={"maybe": "Maybe"}),
        dict(id="a15", text="This morning, there were eight.", post=1.3, marks={"eight": "eight"}),
    ],
    spoken={"gogo": "goh-goh", "Gogo": "Goh-goh", "Tokoloshe": "Tockoh-loshee"},
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

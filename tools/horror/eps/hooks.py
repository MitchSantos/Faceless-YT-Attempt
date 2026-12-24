"""Nightmare Minutes EP36: Open Any Door You Like. Just Not That One. A told story, no gore.
Folklore (docs/horror/SLATE.md, story 36): Bluebeard (Charles Perrault, 1697): every key in the house, one forbidden door, and a stain
that comes back on the other side of the key. The house-sitter, the seven hooks and the knocking are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

YE, YR, KX_, KZ_ = 5.40, 7.70, 0.225, 0.70                      # as in barbe.py
CX, PX, SX, TX, TZ = 40.0, 80.0, 120.0, 160.0, 0.76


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


SHOTS = (("0", "knock-0.10", "hook"), ("knock-0.10", "v2-0.25", "knock"), ("v2-0.25", "a2-0.30", "pipes"), ("a2-0.30", "big-0.25", "give"), ("big-0.25", "a3-0.30", "fan"), ("a3-0.30", "pool_-0.20", "clocks"), ("pool_-0.20", "a4-0.35", "pool"),
         ("a4-0.35", "a5-0.35", "phone"), ("a5-0.35", "a6-0.35", "walk"), ("a6-0.35", "a7-0.40", "lock"), ("a7-0.40", "six-0.20", "reveal"), ("six-0.20", "little-0.25", "row"), ("little-0.25", "a8-0.40", "red"), ("a8-0.40", "a9-0.35", "empty"),
         ("a9-0.35", "then_-0.25", "scrub"), ("then_-0.25", "a10-0.35", "flip"), ("a10-0.35", "a11-0.35", "car"), ("a11-0.35", "v3-0.25", "check"), ("v3-0.25", "a12-0.55", "show"), ("a12-0.55", "a13-0.40", "seven"), ("a13-0.40", "down-0.15", "new"), ("down-0.15", "end+9", "hole"))
HALL = ("hook", "knock", "pipes", "give", "phone", "walk", "lock", "reveal", "car", "check", "show", "new", "hole")
ROOM = ("reveal", "row", "red", "empty", "show", "seven")
GAIN = 2.4                                                      # all the small lights together
GOLD, MOON, WARM, COOL = (1.0, 0.70, 0.42), (0.46, 0.64, 1.0), (1.0, 0.80, 0.58), (0.66, 0.82, 1.0)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import barbe as A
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
    ks = A.Keys(m)
    st.hall, st.seven = A.Hall(m, random.Random(4), sc), A.Seven(m, random.Random(5), ks)
    st.clocks, st.pool, st.sink, st.table = A.Clocks(m, random.Random(8)), A.Pool(m, random.Random(9)), A.Sink(m, random.Random(10)), A.Table(m)
    st.phone = A.Phone(m)
    st.bunch, st.small = A.Bunch(m, ks, "mine", 22, 2), A.Small(m, ks)
    st.host = A.Host(m)
    st.others, st.new = A.Others(m), A.newcomer(m)
    st.hand = {k: A.E.myhand("me" + k, m, m["me"], m["men"], m["jumper"], s, size=0.98) for k, s in (("l", -1), ("r", 1))}
    st.dot = A.D.loft("a_dot", [[(math.cos(a) * r, math.sin(a) * r, z) for a in [2 * math.pi * i / 20 for i in range(20)]] for r, z in ((0.0034, 0.0), (0.0032, 0.0012), (0.0022, 0.0024), (0.0002, 0.0030))], m["drop"], None)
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


def host_hook(st, t, u, back=False):
    """He holds out all the keys and points over his shoulder at the small door."""
    import bengal as B
    from mathutils import Matrix, Vector as V3
    M = Matrix.Translation((-0.44, -1.12, 0)) @ Matrix.Rotation(0.20, 4, "Z")
    w = V3((-0.30, -1.52, 1.17 + 0.004 * math.sin(1.7 * t)))
    a, b = V3((-0.16, -1.00, 0.98)), V3((-0.06, -0.86, 1.30))
    p = a.lerp(b, u) + V3((0, 0, 0.05 * math.sin(math.pi * u)))
    st.host.hands[0].set((0.86, 0.90, 0.92, 0.94), 0.70), st.host.hands[1].set((0.55 - 0.52 * u, 0.55 + 0.35 * u, 0.6 + 0.32 * u, 0.6 + 0.34 * u), 0.55)
    F = V3((0.1, -0.35, -1)).lerp(V3((0.10, 1.0, -0.02)), u)
    st.host.pose(M, lean=0.03, nod=0.05, turn=-0.18 + 0.10 * u, tilt=-0.03 * u, hands=(B.grip(w, V3((0.22, -1, -0.12)), V3((0.1, -0.05, -1))), B.grip(p, F, V3((-0.9, 0.1, -0.35)))), hint=(0.8, 0.45, -0.6))
    st.bunch.set(Matrix.Translation(w + V3((0.020, -0.086, -0.058))) @ Matrix.Rotation(0.5, 4, "Z"), 74, -47, False, False, 0.05 * math.sin(3.1 * t) * math.exp(-0.25 * t))


def animate(st, f):
    import barbe as A
    import bengal as B
    import birch as BI
    import gloam as Z
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    st.sky((0.020, 0.030, 0.050), (0.008, 0.014, 0.030), 1.0), BI.mist((0.0, 0.0, 0.0))
    st.sun.data.energy = 0.0
    night = w in ("phone", "walk", "lock", "reveal", "car")
    st.sc.view_settings.exposure = 0.55 if w in ("walk", "lock", "reveal", "row", "red", "empty", "seven") else 0.35
    st.cam_o.data.dof.aperture_fstop = 5.6
    for a in st.area:
        a.data.energy = 0.0
    # ---- places
    open_, feet, shake, lamps, slit, car, mask = 0.0, None, 0.0, 1.0, 1.0, None, None
    if w in ("hook", "knock", "pipes", "walk"):
        feet = 0.10
    if w == "knock":
        k0 = T("knock+0.10")
        for k in range(3):
            q = t - (k0 + 0.34 * k)
            if q > 0:
                shake += math.exp(-16 * q) * C(62 * q)
        feet = path(t, (k0 + 1.1, 0.10), (k0 + 1.9, -0.06))
    if w == "phone":
        lamps = 0.30
    if w == "walk":
        lamps, feet = 0.03, None if t > T("opened-0.10") else 0.10 - 0.30 * ease(t, T("eighth+0.1"), T("opened-0.10"))
    if w == "lock":
        lamps = 0.03
    if w == "reveal":
        lamps, open_ = 0.03, 102 * ease(t, t0 + 0.10, T("hooks_-0.05"))
    if w == "car":
        lamps = 0.05
        u = ease(t, t0 + 0.05, T("due-0.10"))
        car = (-3.4 + 3.75 * u, 0.95, 620 * u)
    if w == "new":
        lamps, car = 0.40, (0.25, 1.75, 900)
    if w == "check":
        lamps = 0.85
    if w == "show":
        lamps, open_ = 0.60 - 0.25 * ease(t, t0, t1), 102 * ease(t, T("show-0.10"), T("show+1.1"))
    if w == "hole":
        lamps = 1.0
        mask = (KX_, YE + 0.060, KZ_)
    st.hall.set(w in HALL or w in ROOM, lamps, open_, slit, feet, shake, car, mask)
    st.seven.set(w in ROOM, 0.62 if w == "seven" else 1.0, w == "seven", 0.05 if w == "seven" else 0.012, t)
    st.clocks.set(w == "clocks", t), st.pool.set(w == "pool", t), st.table.set(w == "fan")
    # ---- everybody is away unless the shot wants them
    st.host.hide(), st.new.hide(), st.others.hide(), st.bunch.set(), st.small.set(), st.phone.set(), st.sink.set(False)
    A.show([st.dot], False)
    for h in st.hand.values():
        h.place()
    # ---- shot by shot
    if w == "hook":
        host_hook(st, t, ease(t, T("just-0.25"), T("just+0.30")))
        st.host.look(2, -1, 0.92, 0.35)
        fill(st, 0, (0.75, -2.5, 2.1), (-0.40, -1.2, 1.35), 0.8, 26, WARM), fill(st, 1, (-1.0, -0.2, 2.2), (-0.4, -1.1, 1.5), 0.5, 16, COOL)
    if w == "knock":
        fill(st, 0, (-0.8, 3.4, 1.9), (0.0, YE, 0.8), 0.8, 13, COOL)
    if w == "pipes":
        M = tr((-0.44, -1.12, 0)) @ rot(0.20, 4, "Z")
        u = ease(t, T("v2+0.55"), T("v2+1.15"))
        st.host.pose(M, lean=0.03, nod=0.03 + 0.05 * u, turn=-0.24, tilt=0.05 * u)
        bl = 1 - 0.95 * math.exp(-((t - T("v2+0.35")) / 0.07) ** 2)
        st.host.look(1, 0, 0.95 * bl, 0.10 + 0.85 * u)
        fill(st, 0, (0.45, -2.15, 1.62), (-0.42, -1.2, 1.60), 0.5, 11, WARM), fill(st, 1, (-1.05, -0.55, 2.0), (-0.45, -1.1, 1.6), 0.4, 12, COOL)
    if w == "give":
        M = tr((-0.10, -1.10, 0)) @ rot(0.05, 4, "Z")
        u = ease(t, t0 + 0.7, T("every+0.75"))
        g = ease(t, T("every+0.80"), T("every+1.5"))
        c = V3((0.045, -1.905, 1.315 - 0.110 * u))
        wh = c + V3((-0.050, 0.092, 0.034)) + V3((-0.05, 0.16, 0.10)) * g
        cu = 0.88 - 0.55 * ease(t, T("every+0.72"), T("every+0.95"))
        st.host.hands[0].set((cu, cu, cu, cu), 0.70 * cu)
        st.host.pose(M, lean=0.05, nod=0.12, hands=(B.grip(wh, V3((0.42, -1, -0.20)), V3((0.1, -0.05, -1))), None))
        st.bunch.set(tr(c) @ rot(0.35, 4, "Z") @ rot(-0.95 * ease(t, T("every+0.35"), T("every+1.0")), 4, "X"), 74 + 30 * u, -60 - 14 * u, False, False, 0.05 * S(5 * t) * (1 - u))
        st.hand["l"].set((0.18, 0.20, 0.24, 0.30), 0.10), st.hand["l"].place(B.grip(V3((-0.020, -2.175, 1.015 + 0.012 * u)), V3((0.18, 1, 0.16)), V3((0.05, -0.18, 1))))
        fill(st, 0, (0.75, -2.3, 2.0), (0.0, -1.8, 1.1), 0.6, 18, WARM), fill(st, 1, (-0.95, -1.4, 1.9), (0.0, -1.7, 1.2), 0.5, 10, COOL)
    if w == "fan":
        st.bunch.set(tr((TX, 0.02, TZ + 0.018)) @ rot(-PI / 2, 4, "X") @ rot(PI, 4, "Y"), 316, 180)
        u = ease(t, T("small-0.65"), T("small+0.05"))
        tip = V3((TX + 0.004, -0.036, TZ + 0.030)) + V3((0.13, -0.10, 0.07)) * (1 - u) + V3((0, 0, 0.003 * S(3 * t)))
        Fd = V3((-0.50, 0.75, -0.36)).normalized()
        st.hand["r"].set((0.12, 0.80, 0.88, 0.92), 0.55), st.hand["r"].place(B.grip(tip - Fd * 0.168 + V3((-0.020, -0.010, 0.014)), Fd, V3((0.10, -0.30, -1))))
        fill(st, 0, (TX - 0.7, 0.55, TZ + 0.75), (TX, 0, TZ), 0.35, 11, GOLD), fill(st, 1, (TX + 0.8, -0.5, TZ + 0.9), (TX, 0, TZ), 0.6, 5.5, COOL)
    if w == "clocks":
        fill(st, 0, (CX + 1.4, -1.8, 2.2), (CX, 1.6, 1.4), 1.0, 26, COOL)
    if w == "pool":
        fill(st, 0, (PX, -1.6, 2.3), (PX, 5, 0.8), 1.0, 30, COOL)
    if w == "phone":
        e, q = V3((0.02, 0.90, 1.52)), V3((0.02, 1.215, 1.345))
        z_ = (e - q).normalized()
        y_ = (V3((0, 0, 1)) - z_ * z_.z).normalized()
        n = 7.0 + ease(t, T("msg+0.30"), T("msg+0.55"))
        bz = 0.0009 * S(170 * t) * (T("msg+0.20") < t < T("msg+0.75"))
        Mp = tr(q + V3((bz, 0, 0.003 * S(1.3 * t)))) @ Matrix((y_.cross(z_), y_, z_)).transposed().to_4x4() @ rot(0.04, 4, "Z")
        st.phone.set(Mp, max(0.01, n) if n > 7 else 7.0)
        R = Mp.to_3x3()
        st.hand["l"].set((0.16, 0.17, 0.18, 0.20), 0.05), st.hand["l"].place(B.grip(Mp @ V3((0.004, -0.120, -0.034)), R @ V3((-0.06, 1, -0.02)), R @ V3((0.0, 0, 1))))
        fill(st, 0, q + z_ * 0.42 + V3((0.12, 0, 0.16)), q, 0.25, 0.9, COOL), fill(st, 1, (0.8, 0.8, 2.2), (0, 1.2, 1.2), 0.5, 5, GOLD)
    if w == "walk":
        fill(st, 0, (0.75, 1.0, 2.4), (0.0, 4.6, 0.9), 1.0, 22, MOON), fill(st, 1, (-0.7, 3.6, 2.4), (0, YE, 0.7), 0.7, 9, MOON)
    if w == "lock":
        a, b = T("a6-0.30"), T("prick-0.02")
        i = ease(t, a, a + 0.55)
        tu = ease(t, a + 0.75, b)
        j = ease(t, b, b + 0.16)
        away = ease(t, b + 0.10, b + 0.60)
        ky = 5.367 - 0.060 * (1 - i)
        an = PI / 2 + 0.50 * tu
        st.small.set(tr((KX_, ky, KZ_ - 0.003)) @ rot(an, 4, "Y") @ rot(PI / 2, 4, "X"), t > T("prick+0.10"), False)
        F = V3((-0.40, 0.90, 0.16)).normalized()
        nn = V3((-0.85, -0.42, 0.30))
        q = rot(0.40 * tu, 3, "Y")
        at = V3((KX_, ky - 0.006, KZ_ - 0.003))
        wr = hold(st.hand["r"], at, q @ F, q @ nn, 0.0050)
        if j > 0:
            wr = tr(V3((0.055, -0.085, -0.012)) * j + V3((-0.02, -0.010, 0.030)) * away) @ wr
            st.hand["r"].set((0.40 - 0.10 * j, 0.62, 0.74, 0.84), 0.55 - 0.25 * j)
        st.hand["r"].place(wr)
        if t > b + 0.05:
            h = st.hand["r"]
            A.show([st.dot], True)
            st.dot.matrix_world = h.root.matrix_world @ tr(Z.thumbtip(h, 0.55 - 0.25 * j) + V3((-0.004, 0.0065, 0.004))) @ rot(-PI / 2, 4, "X") @ Matrix.Scale(0.35 + 0.65 * ease(t, b + 0.05, T("drop+0.1")), 4)
        fill(st, 0, (-0.30, 4.80, 1.15), (KX_, YE, KZ_), 0.35, 3.2, GOLD), fill(st, 1, (0.85, 4.8, 1.3), (KX_, YE, KZ_), 0.4, 3.0, MOON)
    if w == "reveal":
        fill(st, 0, (0.75, 3.0, 2.3), (0.0, YE, 0.9), 0.8, 24 * (1 - 0.85 * ease(t, t0 + 1.0, t1)), MOON)
    if w in ("row", "red", "empty"):
        fill(st, 0, (-0.75, 6.1, 1.95), (0.1, YR, 1.65), 0.5, 7.5, GOLD), fill(st, 1, (0.85, 6.3, 1.4), (0.2, YR, 1.7), 0.5, 3.0, COOL)
    if w in ("scrub", "flip"):
        P = A.Sink.at
        run = w == "scrub"
        gone = ease(t, T("scrub+0.55"), T("gone-0.05"))
        if run:
            an = 0.05 * S(9 * t)
            K_ = tr(P(-0.012, -0.030, 0.955)) @ rot(-0.95, 4, "X") @ rot(0.35 + an * 0.4, 4, "Y")
            st.small.set(K_, gone < 0.98, True)
            sc_ = 1 - 0.75 * gone
            st.small.f.matrix_local = tr((0, 0, -0.0042 * (1 - sc_))) @ Matrix.Diagonal((sc_, 1, sc_, 1))
            u = ease(t, T("scrub-0.45"), T("scrub-0.10")) * (1 - ease(t, T("gone-0.15"), T("gone+0.35")))
            ph = 15.5 * (t - T("scrub"))
            sp = K_ @ V3((0.014 * S(ph) + 0.008, -0.0205, 0.002 + 0.007 * C(ph))) + V3((0.13, -0.05, 0.055)) * (1 - u)
            Ms = tr(sp) @ rot(-0.95 + PI / 2 - PI / 2, 4, "X") @ rot(PI / 2, 4, "X") @ rot(0.35, 4, "Z")
            hr = Ms.to_3x3()
            st.hand["r"].set((0.42, 0.44, 0.48, 0.55), 0.30)
            Fd, nd = V3((-0.62, 0.55, -0.42)), V3((-0.25, 0.42, -0.90))
            st.hand["r"].place(B.grip(sp - Fd.normalized() * 0.118 - nd.normalized() * 0.036, Fd, nd))
            del hr
        else:
            u = ease(t, T("over-0.35"), T("over+0.35"))
            K_ = tr(P(0.0, -0.050, 1.050 + 0.002 * S(1.4 * t))) @ rot(-0.82, 4, "X") @ rot(PI * u, 4, "Z")
            st.small.set(K_, False, True)
            Ms = None
            st.small.f.matrix_local = Matrix.Identity(4)
        st.sink.set(True, t, run, Ms)
        q = K_.translation - (K_.to_3x3() @ V3((0, 0, 1))) * (0.031 if run else 0.036)
        roll = 0.0 if run else 0.10 * S(PI * ease(t, T("over-0.35"), T("over+0.35")))
        F = V3((0.62, 0.70, 0.36)).normalized() if run else V3((0.46, 0.66, 0.58)).normalized()
        wl = hold(st.hand["l"], q, F, V3((0.55 + roll, -0.62, -0.30)) if run else V3((0.62, -0.62 + roll, 0.26)), 0.0050)
        st.hand["l"].place(wl)
        fill(st, 0, (SX - 0.55, 0.45, 1.75), (SX, 0, 0.9), 0.35, 3.6, GOLD), fill(st, 1, (SX + 0.7, -0.5, 1.7), (SX, 0, 0.92), 0.5, 2.6, COOL)
    if w == "car":
        u = ease(t, T("due-0.3"), t1 + 0.4)
        st.host.pose(tr((0.16 - 0.10 * u, -4.7 + 0.95 * u, 0)) @ rot(PI, 4, "Z"), feet=((-0.085, 0, 0, 0), (0.085, 0, 0, 0)), hands=(("swing", 0.05), ("swing", -0.05)))
        A.show(st.host.parts(), True)
        fill(st, 0, (0.8, 0.2, 2.2), (0, -3.0, 1.2), 0.8, 7, MOON)
    if w == "check":
        M = tr((-0.10, -1.22, 0)) @ rot(0.05, 4, "Z")
        u, v = ease(t, T("held-0.10"), T("light+0.05")), ease(t, T("smiled-0.05"), T("smiled+0.55"))
        at = V3((0.095, -1.60, 1.34)).lerp(V3((0.098, -1.640, 1.640)), u)
        K_ = tr(at) @ rot(0.22 * S(0.9 * t) * u + 0.1, 4, "Z") @ rot(-0.10, 4, "X") @ rot(PI, 4, "Y")
        h = st.host.hands[1]
        F, n = V3((-0.42, -0.36, 0.82)).normalized(), V3((-0.55, 0.80, 0.08))
        st.small.set(tr(at) @ rot(0.22 * S(0.9 * t) * u + 0.10, 4, "Z"), True, True)
        wr = hold(h, at + V3((0, 0, -0.043)), F, n, 0.0050, st.host.k)
        del K_
        st.host.pose(M, lean=0.02, nod=-0.02 + 0.10 * (1 - u) + 0.08 * v, turn=0.24 * u * (1 - v) - 0.12 * v, tilt=0.05 * v, hands=(None, wr), hint=(0.8, 0.45, -0.6))
        st.host.look(12 * u * (1 - v), 3 * u * (1 - v), 0.92 - 0.10 * v, 0.05 + 0.95 * v)
        fill(st, 0, (0.62, -2.25, 1.66), (-0.05, -1.35, 1.6), 0.5, 12, WARM), fill(st, 1, (-1.0, -0.6, 2.1), (-0.1, -1.2, 1.6), 0.45, 13, COOL)
    if w == "show":
        M = tr((-0.46, 2.45, 0)) @ rot(0.36, 4, "Z")
        u = ease(t, T("v3+0.05"), T("show+0.35"))
        st.host.hands[1].set((0.10, 0.12, 0.15, 0.20), 0.05)
        p = V3((-0.16, 2.28, 0.92)).lerp(V3((0.13, 2.60, 1.20)), u)
        st.host.pose(M, lean=0.02 + 0.02 * u, nod=0.10 + 0.05 * u, turn=-0.15, tilt=0.06 * u, hands=(None, B.grip(p, V3((0.5, -0.2, -0.8)).lerp(V3((0.75, 0.75, 0.05)), u), V3((-0.3, -0.7, 0.2)).lerp(V3((0.0, -0.15, 1)), u))), hint=(0.8, 0.45, -0.6))
        st.host.look(0, 0, 0.9, 0.85)
        fill(st, 0, (0.8, 0.6, 2.1), (-0.5, 2.4, 1.4), 0.7, 15, WARM), fill(st, 1, (-1.05, 3.4, 2.2), (-0.6, 2.5, 1.5), 0.4, 9, COOL)
    if w == "seven":
        st.others.pose(t, ease(t, T("seven-0.35"), T("seven+0.75")), 1 - 0.95 * math.exp(-((t - T("seven+1.45")) / 0.07) ** 2))
        fill(st, 0, (0.1, 5.75, 2.05), (0.0, YR, 1.2), 0.6, 5.5, COOL)
    if w == "new":
        u, v = ease(t, t0 - 0.6, T("new+0.9")), ease(t, T("new+1.3"), T("new+1.8")) * (1 - ease(t, T("new+2.3"), T("new+2.9")))
        st.new.pose(tr((0.50 - 0.21 * u, -4.9 + 0.98 * u, 0.018 * abs(S(9 * t)) * (u < 0.97))) @ rot(PI - 0.10, 4, "Z"), nod=0.04 * S(1.5 * t), turn=0.20 * S(0.8 * t), tilt=0.06 * v,
                    hands=[B.grip(V3((-0.02, -3.62, 0.96)).lerp(V3((-0.15, -3.60, 1.24)), v), V3((0, 1, 0.5)), V3((0.2, -0.3, -1))), None] if v > 0.01 else (None, None))
        fill(st, 0, (0.8, 0.2, 2.2), (0, -3.0, 1.2), 0.8, 9, COOL)
    if w == "hole":
        st.cam_o.data.dof.aperture_fstop = 32.0
        c, d = f["cam"].translation, f["cam"].to_3x3() @ V3((0, 0, -1))
        u = ease(t, T("down+0.2"), T("down+1.4"))
        q = c + d * ((YE + 0.060 - c.y) / d.y)
        st.hall.mask.location = V3(mask).lerp(q + V3((0, 0, -0.0012)), u)
        host_hook(st, t - t1 + 30, ease(t, T("second+0.6"), T("knock2+0.2")))
        A.show(st.host.parts(), True)
        gl = ease(t, T("knock2-0.3"), T("knock2+0.2"))
        st.new.pose(tr((0.36, -2.05, 0)) @ rot(PI + 0.32, 4, "Z"), nod=0.02 + 0.02 * S(1.1 * t), turn=0.10 - 0.05 * gl, tilt=0.05 * S(0.8 * t))
        st.new.look(0, -2, 1.0, 0.65 * (1 - 0.8 * gl))
        fill(st, 0, (0.75, -0.4, 2.2), (0.1, -2.3, 1.4), 0.7, 34, WARM), fill(st, 1, (-0.9, 0.6, 2.2), (-0.4, -1.1, 1.3), 0.6, 26, COOL)


FOCUS = dict(hook=(-0.42, -1.25, 1.5), knock=(0.0, YE, 0.7), pipes=(-0.42, -1.25, 1.6), give=(0.03, -1.90, 1.15), fan=(TX, -0.02, TZ), clocks=(CX, 1.45, 1.6), pool=(PX + 0.3, 2.2, 0.1), phone=(0.02, 1.215, 1.345), walk=(0.0, YE, 0.7), lock=(KX_, 5.36, KZ_),
             reveal=(0.0, 6.4, 1.3), row=(0.0, YR - 0.10, 1.7), red=(0.0, YR - 0.11, 1.69), empty=(0.81, YR - 0.05, 1.86), scrub=(SX, -0.03, 0.955), flip=(SX, -0.05, 1.05), car=(0.0, -3.2, 1.4), new=(0.0, -3.2, 1.3), check=(0.05, -1.50, 1.63), show=(-0.55, 2.4, 1.5), seven=(0.0, YR - 0.6, 1.4),
             hole=(-0.1, -1.8, 1.3))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    return max(0.10, -(f["cam"].inverted() @ V3(FOCUS[w])).z)


def movers(st):
    import barbe as A
    mesh = lambda *r: [o for q in r for o in A.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(handl=mesh(st.hand["l"].root), handr=mesh(st.hand["r"].root), host=st.host.parts(), new=st.new.parts(), others=st.others.parts(), bunch=st.bunch.obs, small=[st.small.o], phone=[o for o in st.phone.obs if o.type == "MESH"], sponge=[st.sink.sp], leaf=[o for o in st.hall.leafobs if o.type == "MESH"]), ("a_spot", "a_dot", "a_mask", "l_hairt", "l_beard", "h_hair", "a_key", "a_ring", "a_streamo", "a_foam", "a_water")


E0 = look((0.16, -2.72, 1.50), (-0.13, -1.0, 1.30), 23)
CAMERA = [
    ("0.0", *E0), ("knock-0.10", *look((0.14, -2.62, 1.50), (-0.13, -1.0, 1.32), 24)),
    ("knock-0.10", *look((0.10, 3.55, 0.92), (0.0, YE, 0.62), 28, "cut")), ("v2-0.25", *look((0.08, 3.95, 0.80), (0.0, YE, 0.56), 29)),
    ("v2-0.25", *look((-0.08, -2.02, 1.60), (-0.42, -1.18, 1.575), 41, "cut")), ("a2-0.30", *look((-0.10, -1.94, 1.60), (-0.42, -1.18, 1.58), 43)),
    ("a2-0.30", *look((0.10, -2.60, 1.52), (0.00, -1.75, 1.14), 27, "cut")), ("big-0.25", *look((0.09, -2.50, 1.48), (0.01, -1.80, 1.11), 29)),
    ("big-0.25", *look((TX + 0.02, -0.30, TZ + 0.44), (TX, 0.00, TZ), 42, "cut")), ("a3-0.30", *look((TX + 0.01, -0.24, TZ + 0.30), (TX, -0.035, TZ), 46)),
    ("a3-0.30", *look((CX + 0.55, -1.70, 1.30), (CX - 0.05, 1.6, 1.62), 19, "cut")), ("pool_-0.20", *look((CX + 0.35, -1.00, 1.42), (CX - 0.05, 1.6, 1.74), 20)),
    ("pool_-0.20", *look((PX + 0.30, -1.75, 1.45), (PX, 4.0, 0.62), 19, "cut")), ("a4-0.35", *look((PX + 0.20, -1.15, 1.25), (PX, 4.0, 0.62), 20)),
    ("a4-0.35", *look((0.02, 0.90, 1.52), (0.02, 1.215, 1.350), 47, "cut")), ("a5-0.35", *look((0.02, 0.935, 1.501), (0.02, 1.215, 1.347), 50)),
    ("a5-0.35", *look((0.06, 1.60, 1.52), (0.0, YE, 0.90), 22, "cut")), ("a6-0.35", *look((0.04, 3.30, 1.46), (0.0, YE, 0.72), 24)),
    ("a6-0.35", *look((0.010, 5.08, 0.840), (0.238, 5.36, 0.698), 50, "cut")), ("a7-0.40", *look((0.030, 5.12, 0.825), (0.236, 5.36, 0.700), 55)),
    ("a7-0.40", *look((0.05, 3.75, 1.02), (0.0, 7.0, 1.06), 23, "cut")), ("six-0.20", *look((0.01, 5.52, 1.12), (0.0, YR, 1.60), 23)),
    ("six-0.20", *look((-0.46, 6.55, 1.66), (-0.50, YR, 1.765), 31, "cut")), ("little-0.25", *look((0.24, 6.55, 1.66), (0.26, YR, 1.765), 32)),
    ("little-0.25", *look((-0.66, 7.16, 1.685), (-0.68, YR - 0.1, 1.735), 29, "cut")), ("red_-0.08", *look((0.12, 7.16, 1.685), (0.12, YR - 0.1, 1.735), 29)),
    ("red_-0.08", *look((-0.010, 7.31, 1.715), (-0.022, YR - 0.08, 1.7225), 60, "cut")), ("a8-0.40", *look((-0.012, 7.35, 1.715), (-0.022, YR - 0.08, 1.7215), 66)),
    ("a8-0.40", *look((0.42, 6.62, 1.70), (0.74, YR, 1.80), 32, "cut")), ("a9-0.35", *look((0.72, 7.18, 1.80), (0.80, YR, 1.845), 40)),
    ("a9-0.35", *look((SX + 0.03, -0.34, 1.44), (SX, -0.01, 0.92), 37, "cut")), ("then_-0.25", *look((SX + 0.02, -0.28, 1.32), (SX, -0.02, 0.94), 42)),
    ("then_-0.25", *look((SX + 0.01, -0.285, 1.290), (SX + 0.002, -0.062, 1.034), 50, "cut")), ("a10-0.35", *look((SX, -0.225, 1.235), (SX + 0.002, -0.058, 1.040), 56)),
    ("a10-0.35", *look((0.10, -0.70, 1.52), (0.0, -3.2, 1.30), 25, "cut")), ("a11-0.35", *look((0.08, -0.95, 1.52), (0.0, -3.2, 1.34), 26)),
    ("a11-0.35", *look((0.13, -2.32, 1.60), (0.015, -1.35, 1.575), 34, "cut")), ("v3-0.25", *look((0.11, -2.20, 1.61), (0.015, -1.35, 1.60), 36)),
    ("v3-0.25", *look((0.28, 0.45, 1.52), (-0.14, 3.0, 1.22), 25, "cut")), ("a12-0.55", *look((0.24, 0.85, 1.50), (-0.08, 3.4, 1.18), 26)),
    ("a12-0.55", *look((0.03, 5.60, 1.56), (0.0, YR, 1.30), 16, "cut")), ("a13-0.40", *look((0.02, 5.68, 1.54), (0.0, YR, 1.31), 16)),
    ("a13-0.40", *look((0.06, -0.55, 1.42), (0.05, -3.2, 1.22), 26, "cut")), ("down-0.15", *look((0.07, -0.85, 1.40), (0.05, -3.2, 1.22), 27)),
    ("down-0.15", *look((KX_ + 0.012, 5.80, 0.735), (KX_ - 0.002, 5.46, 0.700), 58, "cut")), ("down+1.4", *look((KX_ + 0.003, 5.62, 0.700), (KX_ - 0.004, 5.46, 0.6975), 60)), ("second+0.4", *look((KX_ + 0.0020, 5.532, 0.6965), (-0.14, -1.8, 1.10), 62)), ("end", *look((KX_ + 0.0015, 5.516, 0.6975), (-0.15, -1.8, 1.14), 64)),
]

EP = dict(
    slug="hooks", look="barbe", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    pairs=[("handr", "small"), ("handl", "small"), ("host", "small"), ("host", "bunch"), ("handl", "bunch"), ("handl", "phone"), ("handr", "bunch"), ("handr", "sponge"), ("small", "sponge"), ("small", "leaf")],
    mix=[
        ("kitchen_clock", 0, "a3-0.30", 0.20, dict(fade=0.05, fadein=0.03)),
        ("keys_jingle", 0.0, 1.5, 0.42, dict(loop=False, fade=0.2, fadein=0.002)),
        ("wool_coat", "just-0.25", "just+0.5", 0.20, dict(loop=False, fade=0.2, fadein=0.002)),
        ("door_three", "knock+0.10", "v2-0.25", 0.78, dict(loop=False, fade=0.2, fadein=0.002)),
        ("bare_steps", "knock+1.25", "knock+2.1", 0.12, dict(loop=False, fade=0.2, fadein=0.002, lp=900)),
        ("keys_jingle", "every+0.70", "big-0.25", 0.58, dict(loop=False, fade=0.2, fadein=0.002)),
        ("keys_small", "small-0.15", "a3-0.35", 0.42, dict(loop=False, fade=0.2, fadein=0.002)),
        ("clock_room", "a3-0.30", "pool_-0.20", 0.40, dict(fade=0.05, fadein=0.03)),
        ("pool_vault", "pool_-0.20", "a4-0.35", 0.46, dict(fade=0.05, fadein=0.03)),
        ("kitchen_clock", "a4-0.35", "a6-0.35", 0.17, dict(fade=0.05, fadein=0.03, start=1.0)),
        ("phone_buzz", "msg+0.18", "a5-0.35", 0.52, dict(loop=False, fade=0.2, fadein=0.002)),
        ("bare_steps", "a5-0.30", "opened+0.1", 0.30, dict(loop=False, fade=0.2, fadein=0.002, lp=1700)),
        ("key_lock", "a6-0.30", "a7-0.40", 0.66, dict(loop=False, fade=0.2, fadein=0.002)),
        ("breath_in", "prick-0.02", "prick+0.8", 0.30, dict(loop=False, fade=0.2, fadein=0.002)),
        ("latch_door", "a7-0.42", "hooks_+0.6", 0.36, dict(loop=False, fade=0.2, fadein=0.002)),
        ("trunk_creak", "a7-0.30", "six", 0.40, dict(loop=False, fade=0.2, fadein=0.002, rate=0.9)),
        ("lamp_buzz", "a7-0.30", "a9-0.35", 0.17, dict(fade=0.05, fadein=0.03)),
        ("keys_small", "little-0.20", "little+0.7", 0.18, dict(loop=False, fade=0.2, fadein=0.002, lp=2600)),
        ("kitchen_tap", "a9-0.35", "then_-0.25", 0.36, dict(fade=0.05, fadein=0.03)),
        ("sponge_rub", "scrub-0.12", "gone+0.05", 0.37, dict(fade=0.05, fadein=0.03)),
        ("slow_drips", "then_-0.25", "a10-0.35", 0.26, dict(fade=0.05, fadein=0.03)),
        ("gravel_stop", "a10-0.30", "due+0.2", 0.52, dict(loop=False, fade=0.2, fadein=0.002)),
        ("car_door", "due-0.05", "a11-0.50", 0.46, dict(loop=False, fade=0.2, fadein=0.002)),
        ("home_door", "a11-0.62", "held-0.2", 0.46, dict(loop=False, fade=0.2, fadein=0.002)),
        ("kitchen_clock", "a10-0.35", "v3-0.25", 0.20, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("keys_small", "held-0.05", "held+0.8", 0.34, dict(loop=False, fade=0.2, fadein=0.002)),
        ("trunk_creak", "show-0.15", "a12-0.60", 0.44, dict(loop=False, fade=0.2, fadein=0.002, rate=0.85)),
        ("iron_bolt", "a12-0.60", "seven-0.3", 0.62, dict(loop=False, fade=0.2, fadein=0.002)),
        ("lamp_buzz", "a12-0.55", "a13-0.40", 0.20, dict(fade=0.05, fadein=0.03)),
        ("dawn", "a13-0.40", "down-0.15", 0.28, dict(fade=0.05, fadein=0.03)),
        ("knock_glass", "new+1.05", "down-0.15", 0.30, dict(loop=False, fade=0.2, fadein=0.002, lp=2600)),
        ("kitchen_clock", "down-0.15", "end", 0.16, dict(fade=0.05, fadein=0.03, lp=1200, start=3.0)),
        ("dawn", "down-0.15", "end", 0.12, dict(fade=0.05, fadein=0.03, lp=900, start=3.0)),
        ("keys_jingle", "second+0.10", "end-0.1", 0.24, dict(loop=False, fade=0.2, fadein=0.002, lp=1500)),
    ],
    sound=dict(drone=[("0", 0.30), ("knock", 0.34), ("a3-0.4", 0.14), ("a4", 0.30), ("a6", 0.62), ("a7", 0.52), ("a8", 0.66), ("a9", 0.44), ("a10", 0.72), ("a11", 0.60), ("v3", 0.72), ("a12", 0.42), ("a13-0.4", 0.12), ("down", 0.34), ("end", 0.62)],
               booms=[("0.02", 0.30), ("red_-0.08", 0.36), ("already", 0.30), ("over+0.10", 0.46), ("car", 0.34), ("a12-0.55", 0.40)], heart=[("a10+0.2", "a11-0.2")], sting=[]),
    say=[
        dict(id="v1", text="Open any door you like. Just not that one.", post=0.25, voice="host", marks={"just": "Just"}),
        dict(id="knock", hold=1.20),
        dict(id="a1", text="Something knocked, behind the little door.", post=0.35),
        dict(id="v2", text="Old pipes.", post=0.75, voice="host"),
        dict(id="a2", text="I look after houses for rich people. And this one gave me every key he had. Twenty-two big ones... and one small one.", post=0.7, marks={"every": "And", "big": "Twenty-two", "small": "small"}),
        dict(id="a3", text="The first week was great. He had a room just for clocks. He had a swimming pool, in the cellar.", post=0.65, marks={"clocks_": "He", "pool_": "He@2"}),
        dict(id="a4", text="But every night, at nine, he sent me the same message.", post=1.5, marks={"nine": "nine", "msg": "message"}),
        dict(id="a5", text="So on the eighth night... I opened it.", post=0.7, marks={"eighth": "eighth", "opened": "opened"}),
        dict(id="a6", text="The key was sharp. It pricked my thumb. ... One drop.", post=0.8, marks={"prick": "pricked", "drop": "One"}),
        dict(id="a7", text="There was no treasure. Just hooks on a wall. Six bunches of keys. Six names. And on every little key... one red spot.", post=0.75, marks={"hooks_": "Just", "six": "Six", "names": "Six@2", "little": "And", "red_": "red"}),
        dict(id="a8", text="The seventh hook was empty. ... It already had my name on it.", post=0.9, marks={"seventh": "seventh", "already": "It", "name": "name"}),
        dict(id="a9", text="I ran to the sink. I scrubbed that key until the spot was gone. ... And then I turned it over.", post=1.3, marks={"scrub": "I@2", "gone": "gone", "then_": "And", "over": "over"}),
        dict(id="a10", text="That's when I heard his car. ... He wasn't due back for two weeks.", post=0.8, marks={"car": "car", "due": "He"}),
        dict(id="a11", text="He never asked if I'd opened it. He just held the little key up to the light. ... And he smiled.", post=0.9, marks={"held": "He@2", "light": "light", "smiled": "And"}),
        dict(id="v3", text="Then let me show you your room.", post=1.3, voice="host", marks={"show": "show"}),
        dict(id="a12", text="It's not so bad in here. ... There are seven of us now.", post=1.4, marks={"seven": "There"}),
        dict(id="a13", text="This morning, somebody new came to look after the house. So I got down to the keyhole. ... And the second he stops talking... I'm going to knock.", post=0.55, marks={"new": "somebody", "down": "So", "second": "And", "knock2": "knock"}),
    ],
    spoken={},
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

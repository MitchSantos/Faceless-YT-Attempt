"""Nightmare Minutes EP29: Never Get On the Silver Train. Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 29): Silverpilen, the unpainted test train of the Stockholm metro, and Kymlinge, the station that was built and
never opened ("only the dead get off at Kymlinge"). The passengers, the newspaper, the old lady and the ending are ours. The end is the beginning."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

KY, TX = 100.0, 200.0                                           # as in metro.py


def look(p, q, ln, *cut):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -90 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(t, *keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * (t - a) / (b - a)
    return keys[-1][1]


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "except-0.25", "green"), ("except-0.25", "a3-0.25", "bare"), ("a3-0.25", "whoever-0.25", "clock"), ("whoever-0.25", "a4-0.25", "faces"), ("a4-0.25", "then-0.30", "missed"),
         ("then-0.30", "this+0.20", "comes"), ("this+0.20", "w1-0.12", "door"), ("w1-0.12", "stop-0.25", "in1"), ("stop-0.25", "w1b-0.25", "ride"), ("w1b-0.25", "march-0.30", "news"), ("march-0.30", "w1b_e+0.15", "date"), ("w1b_e+0.15", "rw1", "stare"),
         ("rw1", "b1-0.15", "door"), ("b1-0.15", "b2-0.25", "shut"), ("b2-0.25", "full-0.20", "green2"), ("full-0.20", "b3-0.25", "warm"), ("b3-0.25", "b4-0.25", "slows"), ("b4-0.25", "instock-0.25", "built"), ("instock-0.25", "w2-0.12", "dark"),
         ("w2-0.12", "doors2-0.20", "step"), ("doors2-0.20", "stairs-0.45", "leaves"), ("stairs-0.45", "rw2", "blind"), ("rw2", "d1-0.15", "dark"), ("d1-0.15", "d2-0.25", "stand"), ("d2-0.25", "walk-0.25", "pair"), ("walk-0.25", "d3-0.25", "file"),
         ("d3-0.25", "d4-0.30", "sleeve"), ("d4-0.30", "d5-0.30", "yet"), ("d5-0.30", "took-0.25", "home"), ("took-0.25", "look-0.40", "up"), ("look-0.40", "end+9", "last"))
SILVER = ("hook", "bare", "faces", "comes", "door", "in1", "ride", "news", "date", "stare", "shut", "up", "last", "blind")
RAW = ("slows", "built", "dark", "step", "leaves", "blind", "stand", "pair", "file", "sleeve", "yet")
INGREEN = ("warm", "slows", "dark", "stand", "pair", "sleeve", "yet", "built", "step", "leaves", "file")
IDLE = ("hook", "door", "faces", "last", "in1", "shut")
WARM, COLD = (1.0, 0.76, 0.48), (0.62, 0.86, 1.0)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import metro as M
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 600
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 5.6
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = M.mats()
    st.sil, st.grn = M.Car(m, "silver", sc).train(sc), M.Car(m, "green", sc).train(sc)
    st.tile, st.raw, st.tube = M.Stop(m, "tile", sc), M.Stop(m, "raw", sc, KY), M.Tube(m)
    st.p, st.news = M.people(m), M.Paper(m)
    st.me = E.myhand("me", m, m["skinm"], m["nail"], m["mine"], -1, 0.080, 0.62, size=0.92)
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
    sc.view_settings.exposure = 0.75
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


# who sits and stands where, in the car: (kind of place, x or side, y, turned by)
SEATS = dict(red=(-1, -0.546), old=(-1, 0.546), paper=(1, -1.145), cap=(1, 1.145), man=(-1, 1.66))
STANDS = dict(tall=(-0.35, -1.20), young=(0.22, 1.00))


def animate(st, f):
    import bengal as B
    import birch as BI
    import metro as M
    from mathutils import Matrix, Vector as V3
    T, t, m, P = st.T, f["t"], st.m, st.p
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    cam = f["cam"].translation
    for a in st.area:
        a.data.energy = 0
    for g in P.values():
        g.hide()
    st.news.put(), st.me.place()
    st.sky((0.010, 0.013, 0.015), (0.010, 0.013, 0.015), 1.0 if w not in RAW else 0.35)
    st.sun.data.energy = 0
    BI.mist((0.006, 0.008, 0.010) if w in RAW else (0.014, 0.019, 0.018))
    si, gr = st.sil, st.grn
    si.put(on=False), gr.put(on=False)
    X = 0.0
    st.tile.root.location, st.raw.root.location = (0, 0, 0), (KY, 0, 0)
    dr, lk, sway, run = 0.0, 1.0, 0.0, 0.0
    tl = [1.0] * 4                                              # the station's own lights
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    slow = lambda a, b, v: v * (b - a) / 3 * (1 - ease_int((t - a) / (b - a))) if t < b else 0.0    # noqa: E731
    lamp = lambda *ks: min(stutter((t - T(a)) * 24) for a in ks)    # noqa: E731
    # ---- where the trains are
    if w in ("hook", "last"):
        X, dr = 0.0, ease(t, 0.18, 0.95) if w == "hook" else 0.0
        si.put(0, 0)
    elif w == "green":
        gr.put(0, 13.0 - 7.2 * (t - t0))
    elif w == "bare":
        si.put(0, 4.0)
    elif w == "clock":
        k = [T("midnight") + 0.10 + 0.22 * i for i in range(4)]
        tl = [1.0 if t < a else 0.10 if (t - a) % 0.17 < 0.06 and t < a + 0.35 else 0.0 for a in k[::-1]]
        tl[1] = max(tl[1], 0.16)
    elif w == "faces":
        si.put(0, 0.0)
    elif w == "missed":
        gr.put(0, -34.0 - 9.0 * (t - t0) - 1.5 * (t - t0) ** 2)
    elif w == "comes":
        si.put(0, 8.6 + slow(t0 - 0.3, T("this+1.6"), 17.0))
        tl = [0.55 + 0.45 * (S(37 * t) > -0.3)] * 4
    elif w == "door":
        si.put(0, 0)
        dr = ease(t, t0 + 0.12, t0 + 0.85)
        if t > T("c1_e"):
            dr = 1.0
    elif w == "in1":
        si.put(0, 0)
        dr = 1 - ease(t, T("warm+0.55"), T("warm+1.25"))
    elif w == "ride":
        si.put(0, 0)
        st.tile.root.location.y = 31.0 - 17.0 * (t - t0) if t - t0 < 5 else 200
        sway = 1.0
    elif w in ("news", "date", "stare"):
        X, sway, run = TX, 0.8, 15.0 * (t - t0)
        si.put(TX, 0)
        if w == "stare":
            lk = 1.0 if (t - t0) % 1.1 > 0.12 else 0.35
    elif w == "shut":
        dr = 1 - ease(t, T("doors-0.05"), T("doors+0.62"))
        go = max(0.0, t - T("every+1.0"))
        si.put(0, -0.9 * go * go)
    elif w == "green2":
        y = slow(t0 - 0.6, T("green2_+0.75"), 13.0)
        gr.put(0, y)
        dr = ease(t, T("green2_+0.80"), T("green2_+1.45"))
    elif w == "warm":
        X, sway, run = TX, 0.8, 13.0 * (t - t0)
        gr.put(TX, 0)
    elif w == "slows":
        X = KY
        gr.put(KY, 0)
        st.raw.root.location.y = 0.0 + slow(t0 - 1.2, T("where+1.2"), 9.0) * 1.0
        sway = 1.2 * (1 - ease(t, T("where+0.6"), T("where+1.6")))
        lk = (0.92 if t < T("slows+0.3") else 0.66) * lamp("slows+0.2", "where+0.5")
    elif w == "built":
        X = KY
        gr.put(KY, 1.2 * slow(t0 - 0.8, T("built+1.9"), 2.0))
        lk = 0.62
    elif w == "dark":
        X, lk = KY, 0.50 * (lamp("instock+1.2") if t < T("c2-0.1") else 1.0)
        gr.put(KY, 0)
        dr = ease(t, T("instock+0.10"), T("instock+1.0"))
        if t > T("c2_e"):
            dr = 1.0
    elif w == "step":
        X, lk, dr = KY, 0.50, 1.0
        gr.put(KY, 0)
    elif w == "leaves":
        X, lk = KY, 0.55
        dr = 1 - ease(t, T("doors2-0.05"), T("doors2+0.55"))
        gr.put(KY, -0.95 * max(0.0, t - T("doors2+0.75")) ** 2)
    elif w == "blind":
        gr.put(on=False)
    elif w in ("stand", "pair", "file", "sleeve", "yet"):
        X, lk, dr = KY, 0.62 * lamp("d2-0.75", "d4-0.6"), 1.0
        gr.put(KY, 0)
        if w == "yet":
            dr = 1 - ease(t, T("d4_e+0.15"), T("d4_e+0.75"))
    elif w == "home":
        go = max(0.0, t - T("d5+0.1"))
        gr.put(0, -2.0 - 1.1 * go * go)
    elif w == "up":
        si.put(0, slow(t0 + 0.2, T("look+0.2"), 9.0) + 0.0)
    si.doors(dr), gr.doors(dr)
    si.light(lk if w in SILVER else 0.0, 70.0), gr.light(lk if w in INGREEN + ("green", "missed", "green2", "home") else 0.0, 66.0)
    si.sway(t, sway), gr.sway(t, sway)
    st.tube.run(run)
    st.tile.light(1.0 if w not in RAW else 0.0, m, 95.0, tl if w not in RAW else [0.0] * 4)
    st.tile.time(1, 13 if w != "home" else 52)
    m["tubepk"].inputs["Emission Strength"].default_value = 7.0 * (tl[1] if w == "clock" else tl[0])
    # ---- who is in them
    crew = w in ("hook", "door", "in1", "ride", "news", "date", "stare", "shut", "last", "warm", "slows", "dark", "step", "leaves", "faces", "built", "comes", "green2")
    car = si if w in SILVER else gr
    yy = car.root.location.y
    if crew:
        for n, (s, y) in SEATS.items():
            M_ = M.bench(X, y + yy, s)
            sh = 0.012 * S(3.1 * t + y * 5) * min(1, sway)
            kw = dict(nod=0.10 + 0.015 * S(0.9 * t + y), turn=sh, tilt=0.0)
            if w in ("warm", "slows"):
                kw["turn"] = dict(red=0.35, old=0.0, paper=0.0, cap=-0.25, man=0.3).get(n, 0) * S(0.8 * t + y) * (1 if w == "warm" else 0.3)
            eye(T, t, w, n, kw, P, cam, M_)
            if n in ("red", "old"):
                P[n].sit(M_, hands=lap(M_, B, V3) if n != "old" or w not in ("slows",) else (None, None), **kw)
            elif n == "paper":
                down = ease(t, T("got1+0.10"), T("got1+0.90")) if w == "stare" else ease(t, T("silver-0.1"), T("silver+0.6")) if w == "hook" else 0.0
                N = M_ @ tr((0, -0.42 + 0.02 * down, 1.14 - 0.30 * down)) @ rot(-0.18 - 0.35 * down, 4, "X")
                hold = []
                for q in (-1, 1):
                    g = N @ V3((q * 0.262, 0.010, -0.075))
                    F = (N.to_3x3() @ V3((-q * 0.10, -0.55, 0.82))).normalized()
                    hold.append(B.grip(g - F * 0.115 + N.to_3x3() @ V3((q * 0.035, 0.0, 0)), F, N.to_3x3() @ V3((-q, 0.0, 0.0))))
                P[n].pose(M_, hands=tuple(hold), **dict(M.SIT, **kw))
                for h in P[n].hands:
                    h.set([0.46, 0.50, 0.54, 0.60], 0.40)
                st.news.put(N @ rot(PI, 4, "Z") @ rot(PI, 4, "Z"))
            else:
                P[n].pose(M_, hands=lap(M_, B, V3, P[n].k), **dict(M.SIT, **kw))
            if hasattr(P[n], "look"):
                P[n].look(lids=blink("got1+1.2") if w == "stare" else 1.0)
        for n, (x, y) in STANDS.items():
            M_ = tr((X + x, y + yy, 0)) @ rot(PI / 2 + (0.10 if n == "tall" else -0.12) + (PI if w in ("warm", "slows", "dark", "step", "leaves", "built") and n == "tall" else 0), 4, "Z") @ rot(0.012 * S(2.3 * t + y) * min(1, sway), 4, "X")
            kw = dict(nod=0.08, turn=0.0)
            eye(T, t, w, n, kw, P, cam, M_)
            P[n].pose(M_, **kw)
            if n == "tall":
                P[n].look(lids=1.0)
    if w in ("stand", "pair", "file", "sleeve", "yet"):
        leave(st, T, t, w, t0, X, M, B, V3, tr, rot)
    # ---- light that belongs to the shot
    if w in ("hook", "door", "last", "shut"):
        fill(st, 0, (2.4, 0.0, 2.55), (-0.8, 0.0, 1.0), 0.8, 30, (0.80, 1.0, 0.97))
    if w in ("bare", "faces"):
        fill(st, 0, (4.4, -2.0, 1.0), (1.4, 1.5, 1.2), 1.2, 55 if w == "bare" else 12, COLD)
    if w in ("comes", "up"):
        y = si.root.location.y - 8.4
        fill(st, 0, (0.3, y, 0.9), (2.4, y - 9, 0.6), 0.6, 420 if w == "comes" else 260, (1.0, 0.95, 0.84))
    if w == "green":
        fill(st, 0, (4.4, -2.0, 1.2), (1.4, 2.0, 1.2), 1.4, 45, (1.0, 0.92, 0.76))
    if w in ("in1", "ride", "news", "date", "stare"):
        fill(st, 0, (X - 0.9, 0.3, 1.9), (X + 1.0, -0.6, 1.0), 0.5, 14, COLD)
    if w in ("warm", "slows", "dark", "stand"):
        fill(st, 0, (X - 0.9, -0.3, 1.9), (X + 1.0, 0.3, 1.0), 0.5, 12 * lk, WARM)
    if w in RAW and w != "blind":
        fill(st, 1, *(((KY + 3.4, -8.5, 2.4), (KY + 2.4, 0.0, 1.0)) if w in ("built", "file") else ((KY + 6.2, -6.5, 2.7), (KY + 1.6, 1.5, 0.9))), 2.0, dict(built=520, file=300, leaves=230, step=130).get(w, 70), (0.42, 0.60, 1.0))
        if w in ("built", "leaves", "file"):                    # what the windows throw on the platform
            fill(st, 2, (KY + 1.62, -1.0 if w != "leaves" else yy_(gr) - 0.5, 1.7), (KY + 5.0, -1.2 if w != "leaves" else yy_(gr) - 0.7, 0.0), 1.6, 130 * lk, WARM)
        if w == "yet":
            fill(st, 2, (KY + 3.2, 0.0, 2.9), (KY + 6.8, 0.0, 1.3), 0.8, 120 * lk, WARM), fill(st, 0, (KY - 0.6, -0.55, 1.75), (KY + 1.6, 0.1, 1.3), 0.4, 20 * lk, WARM)
        if w in ("dark", "stand", "step"):       # what falls out of the door onto the wall across
            fill(st, 2, (KY + 1.6, 0.0, 1.95), (KY + 6.8, -0.1, 1.35), 0.7, 150 * lk, WARM)
    if w == "blind":                                            # the last light goes, then another one comes
        q, r = 1 - ease(t, t0 + 0.2, T("stairs+0.9")), ease(t, T("got2+0.05"), T("got2+1.5"))
        fill(st, 0, (KY + 0.2, -14 + 6 * (1 - q), 1.3), (KY + 6.8, 4.5, 1.2), 0.8, 420 * q, WARM)
        fill(st, 1, (KY + 0.4, 23 - 8 * r, 0.9), (KY + 6.8, 4.5, 1.2), 0.5, 1500 * r ** 1.5, (0.80, 0.95, 1.0))
        fill(st, 2, (KY + 3.0, 1.5, 2.8), (KY + 6.8, 4.5, 1.0), 1.4, 240, (0.42, 0.60, 1.0))
    if w in ("hook", "door", "last", "faces", "shut"):          # a little on their faces
        fill(st, 1, (1.2, -0.1, 1.15), (-1.0, 0.0, 1.20), 0.5, 7, COLD)
    if w == "home":
        fill(st, 0, (5.6, 2.0, 2.5), (6.4, 4.5, 0.6), 0.8, 20, WARM)
    # ---- your own arm
    if w == "sleeve":
        G, F, n = V3((KY - 0.665, 0.150, 0.655)), V3((0.93, -0.30, -0.10)).normalized(), V3((0.05, 0.05, -1))
        st.me.set([0.34, 0.38, 0.42, 0.48], 0.3), st.me.place(B.grip(G, F, n))
        fill(st, 0, (KY - 0.55, -0.4, 1.7), (KY - 0.75, 0.25, 0.7), 0.35, 5.5 * lk / 0.6, WARM)


def stutter(n):
    """A tired lamp: n frames after it starts to fail. Steady before and after, soft dips in between."""
    v = (1.0, 0.72, 0.42, 0.36, 0.55, 0.84, 0.90, 0.66, 0.46, 0.60, 0.86, 0.97, 1.0)
    if n <= 0 or n >= len(v) - 1:
        return 1.0
    i = int(n)
    return v[i] + (v[i + 1] - v[i]) * (n - i)


def ease_int(u):
    """How far a train that slows down evenly has come: 0..1."""
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 2


def yy_(car):
    return car.root.location.y


def lap(M_, B, V3, k=1.0):
    """Hands on the knees."""
    R3 = M_.to_3x3()
    return tuple(B.grip(M_ @ V3((s * 0.105, -0.285, 0.640 * (0.5 + 0.5 * k))), R3 @ V3((-s * 0.10, -1, -0.12)), R3 @ V3((0, 0.05, -1))) for s in (-1, 1))


def eye(T, t, w, n, kw, P, cam, M_):
    """Every head turns to the lens: after "silver" in the first picture, after "every" when the doors are shut, and when the paper comes down."""
    d = M_.inverted() @ cam
    a = math.atan2(d[0], -d[1])
    e = math.atan2(d[2] - 1.28 if n in ("red", "old", "paper", "cap", "man") else d[2] - 1.6, math.hypot(d[0], d[1]))
    lag = dict(red=0.0, old=0.10, tall=0.22, young=0.05, cap=0.16, man=0.28, paper=0.30)[n]
    q = 0.0
    if w == "hook":
        q = ease(t, T("silver-0.15") + lag, T("silver+0.35") + lag)
    if w == "shut":
        q = ease(t, T("every-0.10") + lag, T("every+0.45") + lag)
    if w == "stare":
        q = ease(t, T("got1+0.05") + lag, T("got1+0.60") + lag)
    if w == "last":
        q = 0.0
    if w == "leaves" and n == "old":
        q = ease(t, T("doors2+0.2"), T("doors2+0.9"))
    a = max(-1.25, min(1.25, a))
    kw["turn"] = kw["turn"] * (1 - q) + a * q
    kw["nod"] = kw["nod"] * (1 - q) - e * 0.9 * q


# when each of them gets up, and where they walk
def leave(st, T, t, w, t0, X, M, B, V3, tr, rot):
    P, PI, S = st.p, math.pi, math.sin
    up0 = T("stands-0.15")
    order = dict(tall=0.0, young=0.25, paper=0.10, cap=0.35, man=0.55)

    def at(n):
        s, y = SEATS[n]
        return M.bench(X, y, s)

    def rise(g, M_, q, **kw):
        k = q * q * (3 - 2 * q)
        g.pose(M_ @ tr((0, -0.34 * k, 0)), drop=0.288 * (1 - k), lean=0.42 * S(PI * k) ** 1.2, feet=tuple((x * (1 - 0.3 * k), y * (1 - k), 0, 0) for x, y in ((-0.12, -0.42), (0.12, -0.40))), knees=(0.06, 0.06), hands=(None, None) if k > 0.3 else lap(M_, B, V3, g.k), **kw)

    def go(g, pts, s, girl=False, **kw):
        """Along a line of points, s metres."""
        d = 0.0
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if s <= d + L or b is pts[-1]:
                u = (s - d) / L
                h = math.atan2(b[0] - a[0], -(b[1] - a[1]))
                # round the corners a little
                M_ = tr((X + a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 0)) @ rot(h, 4, "Z")
                (g.walk)(M_, s, **kw)
                return M_
            d += L
    if w == "stand":
        for n in ("paper", "cap", "man"):
            rise(P[n], at(n), min(1, max(0, (t - up0 - order[n]) / 1.0)))
        for n, (x, y) in STANDS.items():
            q = ease(t, up0 + order[n], up0 + order[n] + 0.9)
            P[n].pose(tr((X + x, y, 0)) @ rot((-PI / 2 if n == "tall" else PI / 2) + (0.10 if n == "tall" else -0.12) + (PI * q if n == "tall" else 0), 4, "Z"), nod=0.05)
        P["red2"].pose(tr((X - 0.60 + 0.55 * ease(t, up0 + 0.5, up0 + 1.6), -0.42, 0)) @ rot(PI / 2, 4, "Z"), step=0.55 * ease(t, up0 + 0.5, up0 + 1.6)) if t > up0 + 0.45 else None
        P["old"].sit(at("old"), hands=(None, None))
    if w == "pair":
        s = 0.62 * (t - t0)
        go(P["paper"], [(0.10, -2.4), (0.10, -0.35), (0.9, 0.0), (3.0, 0.0)], 0.75 + s, nod=0.06)
        go(P["red2"], [(-0.30, -3.6), (-0.10, -0.55), (0.9, 0.0), (3.0, 0.0)], 0.85 + s, True, nod=0.05)
        P["cap"].pose(tr((X + 0.35, -4.4 + 0.5 * s, 0)) @ rot(PI, 4, "Z"), nod=0.05)
        P["old"].sit(at("old"))
    if w == "file":
        s = 0.62 * (t - t0)
        way = [(-0.6, -0.9), (0.75, 0.0), (2.5, 0.05), (3.6, -2.2), (3.7, -9.0)]
        for n, off in (("tall", 4.35), ("paper", 3.30), ("red2", 2.30), ("cap", 1.25), ("young", 0.25)):
            go(P[n], way, max(0.02, off + s), n in ("red2", "young"), nod=0.08)
        P["man"].pose(tr((X + 0.1, 1.5, 0)) @ rot(PI / 2 + 0.8, 4, "Z"))
        P["old"].sit(at("old"))
    if w == "sleeve":
        q = ease(t, T("lets-0.15"), T("lets+0.55"))
        M_ = at("old")
        F = V3((0.10, -0.95, -0.42 + 0.35 * q)).normalized()
        c = V3((X - 0.835, 0.205, 0.735)) + V3((-0.02, 0.10, 0.13)) * q
        P["old"].sit(M_, hands=(B.grip(c - F * 0.085 + V3((0, 0, 0.012)), F, V3((0, -0.25, -1))), lap(M_, B, V3)[1]), nod=0.12, turn=-0.5)
        P["old"].hands[0].set([0.62 - 0.45 * q, 0.66 - 0.46 * q, 0.68 - 0.44 * q, 0.70 - 0.42 * q], 0.55 - 0.40 * q)
    if w == "yet":
        k = ease(t, T("yet-0.55"), T("yet+0.10"))
        b = ease(t, T("d4_e-0.10"), T("d4_e+0.40"))
        P["old2"].pose(tr((X + 1.62 + 0.30 * b, 0.10, 0)) @ rot(PI / 2 + 0.20 - 1.72 * k * (1 - b), 4, "Z"), nod=0.04, turn=-1.05 * k * (1 - b), step=0.30 * b)


def focus(st, f):
    from mathutils import Vector
    T, t = st.T, f["t"]
    w, t0, _ = shot(T, t)
    c = f["cam"].translation
    ys, yg = st.sil.root.location.y, st.grn.root.location.y
    P = dict(hook=(-0.7, 0, 1.2), door=(-0.7, 0, 1.2), last=(1.4, 0, 1.2), shut=(0.6, 0, 1.3), green=(1.4, 3, 1.3), bare=(1.4, 1.0, 1.2), clock=(3.3, 1.6, 2.4), faces=(-0.6, -0.6, 1.2), missed=(0.5, -14, 1), comes=(0, ys - 8, 1), in1=(1.3, 0, 1.2), ride=(1.4, 0, 1.2),
             news=(TX + 0.8, -1.1, 1.2), date=(TX + 0.62, -1.1, 1.2), stare=(TX + 0.9, -1.0, 1.25), green2=(1.4, 0, 1.2), warm=(TX - 0.95, 0.5, 1.2), slows=(KY + 1.2, 0, 1.2), built=(KY + 1.4, 0, 1.2), dark=(KY + 2.6, 0, 1.3), step=(KY + 5, 0, 1.3),
             leaves=(KY + 1.4, 0, 1.2), blind=(KY + 6.8, 4.5, 1.2), stand=(KY + 0.6, 0, 1.3), pair=(KY + 0.1, -0.7, 1.4), file=(KY + 2.6, 0, 1.3), sleeve=(KY - 0.80, 0.18, 0.7), yet=(KY + 1.6, 0.1, 1.4), home=(3, 2, 1.2), up=(6.8, 4.5, 1.2))[w]
    del yg
    return max(0.12, (Vector(P) - c).length)


def movers(st):
    import timber as W
    mesh = lambda q, *a: [o for o in W.fam(q) if o.type == "MESH" and (not a or o.name.startswith(a))]    # noqa: E731
    noh = lambda g: [o for o in g.parts() if not o.name.startswith(("l_beard", "h_hair", "h_brow", "h_lash"))]    # noqa: E731
    out = {k: noh(g) for k, g in st.p.items()}
    for n, c in (("sil", st.sil), ("grn", st.grn)):
        out[n] = [o for o in c.own if o.type == "MESH" and o.name.startswith(("t_seat", "t_back", "t_leaf", "t_pole", "t_screen", "t_skin"))]
    out["news"], out["me"] = mesh(st.news.root), mesh(st.me.root)
    return out, ("t_", "p_", "u_", "h_hair", "l_beard", "n_")


CAMERA = [
    (0, *look((3.42, 0.0, 1.42), (-1.0, 0.0, 1.16), 25)), ("a2-0.25", *look((2.55, 0.0, 1.40), (-1.0, 0.0, 1.19), 25)),
    ("a2-0.25", *look((4.0, -6.0, 1.55), (0.7, 4.0, 1.30), 26, "cut")), ("except-0.25", *look((3.9, -5.6, 1.55), (0.7, 4.0, 1.30), 26)),
    ("except-0.25", *look((2.62, -2.9, 1.30), (1.30, 3.4, 1.22), 27, "cut")), ("a3-0.25", *look((2.50, -1.1, 1.28), (1.30, 5.2, 1.22), 27)),
    ("a3-0.25", *look((3.9, -3.2, 1.52), (3.1, 3.0, 2.10), 30, "cut")), ("whoever-0.25", *look((3.85, -2.6, 1.52), (3.1, 3.0, 2.10), 31)),
    ("whoever-0.25", *look((2.42, -0.14, 1.36), (-1.0, -0.50, 1.20), 36, "cut")), ("a4-0.25", *look((2.12, -0.17, 1.35), (-1.0, -0.51, 1.21), 40)),
    ("a4-0.25", *look((3.4, 1.35, 1.55), (0.7, -17.0, 1.2), 28, "cut")), ("then-0.30", *look((3.3, 0.45, 1.55), (0.7, -17.0, 1.2), 28)),
    ("then-0.30", *look((3.5, -6.0, 1.52), (0.9, 10.0, 1.15), 28, "cut")), ("this+0.20", *look((3.5, -5.7, 1.52), (0.8, 8.0, 1.20), 28)),
    ("this+0.20", *look((3.42, 0.0, 1.46), (-1.0, 0.0, 1.16), 25, "cut")), ("c1", *look((3.05, 0.0, 1.46), (-1.0, 0.0, 1.16), 25)), ("w1-0.12", *look((2.85, 0.0, 1.46), (-1.0, 0.0, 1.16), 25)),
    ("w1-0.12", *look((-1.02, 0.0, 1.26), (2.0, 0.03, 1.17), 18, "cut")), ("stop-0.25", *look((-1.02, 0.0, 1.25), (2.0, 0.03, 1.17), 19)),
    ("stop-0.25", *look((-0.80, 0.0, 1.30), (1.6, 0.06, 1.32), 27, "cut")), ("w1b-0.25", *look((-0.55, 0.0, 1.31), (1.6, 0.06, 1.33), 29)),
    ("w1b-0.25", *look((TX - 0.80, -0.35, 1.28), (TX + 1.05, -1.14, 1.10), 30, "cut")), ("march-0.30", *look((TX - 0.58, -0.45, 1.28), (TX + 1.05, -1.14, 1.12), 32)),
    ("march-0.30", *look((TX + 0.10, -1.16, 1.31), (TX + 0.72, -1.275, 1.245), 33, "cut")), ("w1b_e+0.15", *look((TX + 0.17, -1.18, 1.31), (TX + 0.72, -1.285, 1.25), 34)),
    ("w1b_e+0.15", *look((TX - 0.62, -0.30, 1.30), (TX + 1.05, -1.05, 1.18), 27, "cut")), ("rw1", *look((TX - 0.42, -0.42, 1.30), (TX + 1.05, -1.08, 1.20), 29)),
    ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"),
    ("b1-0.15", *look((3.30, 0.0, 1.50), (-0.8, 0.0, 1.30), 27, "cut")), ("b2-0.25", *look((3.15, 0.0, 1.50), (-0.8, 0.0, 1.32), 27)),
    ("b2-0.25", *look((3.9, -2.9, 1.52), (0.9, 1.4, 1.22), 25, "cut")), ("full-0.20", *look((3.5, -2.2, 1.50), (0.9, 0.9, 1.22), 25)),
    ("full-0.20", *look((TX + 0.55, -0.95, 1.50), (TX - 1.05, 0.62, 1.10), 26, "cut")), ("b3-0.25", *look((TX + 0.12, -0.50, 1.40), (TX - 1.05, 0.52, 1.14), 27)),
    ("b3-0.25", *look((KY - 1.02, 0.0, 1.26), (KY + 1.6, -0.62, 1.22), 20, "cut")), ("b4-0.25", *look((KY - 1.02, 0.0, 1.26), (KY + 1.6, -0.20, 1.22), 20)),
    ("b4-0.25", *look((KY + 3.3, -7.4, 1.42), (KY + 1.7, 2.5, 1.30), 23, "cut")), ("instock-0.25", *look((KY + 3.2, -6.5, 1.44), (KY + 1.6, 2.5, 1.32), 23)),
    ("instock-0.25", *look((KY - 1.05, 0.0, 1.30), (KY + 6.8, 0.0, 1.40), 21, "cut")), ("c2", *look((KY - 0.75, 0.0, 1.32), (KY + 6.8, 0.0, 1.42), 23)), ("w2-0.12", *look((KY - 0.6, 0.0, 1.33), (KY + 6.8, 0.0, 1.42), 23)),
    ("w2-0.12", *look((KY + 1.2, 0.0, 1.50), (KY + 6.8, -0.3, 1.45), 23, "cut")), ("doors2-0.20", *look((KY + 3.3, 0.0, 1.52), (KY + 6.8, -1.6, 1.42), 23)),
    ("doors2-0.20", *look((KY + 4.1, -0.9, 1.50), (KY + 0.9, 0.35, 1.25), 24, "cut")), ("stairs-0.45", *look((KY + 4.3, -0.9, 1.50), (KY + 0.9, -0.80, 1.25), 24)),
    ("stairs-0.45", *look((KY + 2.9, 3.6, 1.50), (KY + 6.8, 4.5, 1.28), 24, "cut")), ("rw2", *look((KY + 3.6, 3.75, 1.50), (KY + 6.8, 4.5, 1.28), 24)),
    ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"),
    ("d1-0.15", *look((KY - 0.98, 0.06, 1.20), (KY + 1.0, -1.20, 1.22), 18, "cut")), ("d2-0.25", *look((KY - 0.98, 0.06, 1.20), (KY + 1.0, -1.05, 1.30), 18.5)),
    ("d2-0.25", *look((KY + 0.02, 1.02, 1.42), (KY + 0.12, -1.4, 1.36), 27, "cut")), ("walk-0.25", *look((KY + 0.0, 1.12, 1.42), (KY + 0.16, -1.4, 1.38), 27)),
    ("walk-0.25", *look((KY + 5.4, -3.5, 1.18), (KY + 1.5, 0.0, 1.20), 27, "cut")), ("d3-0.25", *look((KY + 5.6, -3.8, 1.16), (KY + 1.6, -0.1, 1.20), 27)),
    ("d3-0.25", *look((KY - 0.98, -0.08, 1.24), (KY - 0.76, 0.20, 0.72), 27, "cut")), ("d4-0.30", *look((KY - 0.98, -0.08, 1.24), (KY - 0.77, 0.21, 0.73), 29)),
    ("d4-0.30", *look((KY - 0.85, -0.10, 1.34), (KY + 1.6, 0.10, 1.30), 28, "cut")), ("d5-0.30", *look((KY - 0.75, -0.08, 1.34), (KY + 1.6, 0.10, 1.30), 29)),
    ("d5-0.30", *look((3.2, -4.6, 1.52), (4.6, 4.5, 1.30), 25, "cut")), ("took-0.25", *look((3.4, -3.4, 1.52), (5.2, 4.5, 1.30), 25)),
    ("took-0.25", *look((3.9, 2.4, 1.52), (7.6, 4.6, 1.35), 24, "cut")), ("look-0.40", *look((5.0, 3.4, 1.55), (8.6, 4.6, 1.55), 24)),
    ("look-0.40", *look((4.1, 0.0, 1.43), (-1.0, 0.0, 1.16), 25, "cut")), ("end", *look((3.42, 0.0, 1.42), (-1.0, 0.0, 1.16), 25)),
]

EP = dict(
    slug="silver", spoken={"Kymlinge": "Shimlingeh"}, look="tunnel", build=build, animate=animate, focus=focus, movers=movers, black=[], black_from=None, live=True, camera=CAMERA,
    choices=[dict(id="c1", title="THE DOORS ARE OPEN", a="GET ON", b="WAIT", wrong="a", rewind="rw1", again="b1-0.15"), dict(id="c2", title="THIS STATION NEVER OPENED", a="GET OFF", b="STAY ON", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("red", "sil"), ("old", "sil"), ("paper", "sil"), ("cap", "sil"), ("man", "sil"), ("tall", "sil"), ("young", "sil"), ("red", "grn"), ("old", "grn"), ("paper", "grn"), ("cap", "grn"), ("man", "grn"), ("tall", "grn"), ("young", "grn"), ("red2", "grn"), ("old2", "grn"), ("paper", "red2"), ("paper", "tall"),
           ("tall", "young"), ("red2", "tall"), ("red2", "cap"), ("cap", "young"), ("old", "me")],
    mix=[
        # the platform, the silver train that stands there
        ("metro_hall", 0, "a2-0.25", 0.30, dict(fade=0.05, fadein=0.01, start=2.0)), ("metro_idle", 0, "a2-0.25", 0.26, dict(fade=0.05, fadein=0.01)), ("doors_open", "0+0.10", "0+1.6", 0.95, dict(loop=False)), ("mask_cloth", "silver-0.15", "silver+0.8", 0.42, dict(loop=False)),
        ("metro_in", "a2-0.25", "except-0.25", 0.40, dict(loop=False, fade=0.04, fadein=0.04, start=1.35)), ("metro_hall", "a2-0.25", "a4-0.25", 0.34, dict(fade=0.05, fadein=0.05, start=5.0)), ("metro_idle", "except-0.25", "a3-0.25", 0.22, dict(fade=0.05, fadein=0.05)),
        *[("tube_out", f"midnight+{0.10 + 0.22 * i:.2f}", f"midnight+{0.10 + 0.22 * i + (0.21 if i < 3 else 1.5):.2f}", 0.42 + 0.08 * i, dict(loop=False, fade=0.02)) for i in range(4)], ("metro_idle", "whoever-0.25", "a4-0.25", 0.34, dict(fade=0.05, fadein=0.05, start=3.0)),
        ("metro_out", "a4-0.25", "then-0.30", 0.55, dict(loop=False, fade=0.05, fadein=0.05, start=2.2)), ("metro_hall", "a4-0.25", "w1-0.12", 0.36, dict(fade=0.05, fadein=0.05)), ("metro_in", "this-2.4", "this+1.7", 0.72, dict(loop=False, fade=0.3, fadein=0.3, start=2.0)),
        ("doors_open", "this+0.30", "this+1.8", 0.95, dict(loop=False)), ("metro_idle", "this+0.20", "stop-0.25", 0.30, dict(fade=0.05, fadein=0.1)),
        # get on
        ("doors_shut", "warm+0.53", "warm+2.0", 0.90, dict(loop=False)), ("metro_out", "stop-0.55", "w1b-0.25", 0.40, dict(loop=False, fade=0.4, fadein=0.3, start=1.0)), ("metro_ride", "stop-0.25", "rw1", 0.44, dict(fade=0.03, fadein=0.8)),
        ("news_down", "got1+0.06", "got1+1.5", 0.85, dict(loop=False)), ("tube_out", "got1+1.05", "got1+1.6", 0.40, dict(loop=False, fade=0.05)),
        # wait
        ("metro_hall", "b1-0.15", "full-0.20", 0.34, dict(fade=0.05, fadein=0.05, start=4.0)), ("metro_idle", "b1-0.15", "every+1.2", 0.26, dict(fade=0.3, fadein=0.05)), ("doors_shut", "doors-0.07", "doors+1.4", 0.95, dict(loop=False)), ("mask_cloth", "every-0.10", "every+0.8", 0.50, dict(loop=False)),
        ("metro_out", "every+0.95", "b2+0.10", 0.62, dict(loop=False, fade=0.35, fadein=0.1)), ("metro_in", "b2-0.25", "full-0.20", 0.60, dict(loop=False, fade=0.05, fadein=0.05, start=3.1)), ("doors_open", "green2_+0.78", "green2_+2.2", 0.80, dict(loop=False)),
        ("metro_ride", "full-0.20", "where+0.4", 0.34, dict(fade=1.1, fadein=0.05, start=2.0)), ("metro_in", "slows+0.0", "b4-0.25", 0.42, dict(loop=False, fade=0.3, fadein=0.5, start=2.35, lp=1400)), ("tube_out", "slows+0.32", "slows+0.9", 0.30, dict(loop=False, fade=0.05)),
        # the station nobody opened
        ("mine_air", "b4-0.25", "rw2", 0.27, dict(fade=0.04, fadein=0.05)), ("metro_idle", "b4-0.25", "doors2+0.8", 0.20, dict(fade=0.4, fadein=0.05)), ("doors_open", "instock+0.08", "instock+1.6", 0.85, dict(loop=False)), ("bare_steps", "off-0.10", "doors2-0.15", 0.30, dict(fade=0.05, fadein=0.03)),
        ("doors_shut", "doors2-0.07", "doors2+1.4", 0.95, dict(loop=False)), ("metro_out", "doors2+0.65", "got2+0.8", 0.42, dict(loop=False, fade=0.6, fadein=0.1)), ("metro_in", "got2+0.0", "rw2", 0.80, dict(loop=False, fade=0.02, fadein=0.5, start=1.0)),
        # stay
        ("mine_air", "d1-0.15", "d5-0.30", 0.24, dict(fade=0.05, fadein=0.05, start=6.0)), ("metro_idle", "d1-0.15", "d5-0.30", 0.26, dict(fade=0.05, fadein=0.05)), ("wool_coat", "stands-0.20", "stands+1.1", 0.62, dict(loop=False)), ("sari_move", "stands+0.10", "stands+1.4", 0.45, dict(loop=False)),
        ("many_steps", "d2-0.25", "walk-0.25", 0.62, dict(fade=0.05, fadein=0.05)), ("many_steps", "walk-0.25", "d3-0.25", 0.95, dict(fade=0.05, fadein=0.05, start=3.0)), ("many_steps", "d3-0.25", "d4+0.4", 0.36, dict(fade=0.8, fadein=0.05, start=6.0, lp=1500)),
        ("wool_coat", "lets-0.20", "lets+0.8", 0.55, dict(loop=False)), ("doors_shut", "d4_e+0.13", "d5-0.02", 0.95, dict(loop=False, fade=0.1)),
        ("metro_hall", "d5-0.30", "end", 0.36, dict(fade=0.02, fadein=0.05, start=1.0)), ("metro_out", "d5-0.30", "took+0.6", 0.46, dict(loop=False, fade=0.8, fadein=0.05, start=0.6)), ("bare_steps", "took-0.25", "look-0.45", 0.34, dict(fade=0.05, fadein=0.05)),
        ("metro_in", "hear-2.2", "look-0.40", 0.34, dict(loop=False, fade=0.05, fadein=1.2, start=1.2, lp=900)), ("metro_idle", "look-0.40", "end", 0.30, dict(fade=0.01, fadein=0.03, start=4.0)),
    ],
    sound=dict(drone=[(0, 0.9), ("silver", 1.3), ("a2", 0.4), ("except", 0.7), ("a3", 0.6), ("midnight", 0.9), ("whoever", 1.1), ("a4", 0.4), ("then", 1.0), ("c1", 0.9), ("w1", 0.6), ("stop", 0.9), ("w1b", 1.1), ("got1", 1.6), ("rw1", 0.1), ("b1", 0.6), ("every", 1.3), ("b2", 0.3), ("full", 0.15), ("b3", 0.4),
                      ("where", 1.1), ("b4", 1.0), ("instock", 1.2), ("c2", 0.9), ("w2", 0.8), ("stairs", 1.4), ("got2", 1.8), ("rw2", 0.1), ("d1", 0.5), ("stands", 1.4), ("d2", 1.0), ("walk", 1.2), ("d3", 0.8), ("yet", 1.1), ("d5", 0.3), ("hear", 0.8), ("look", 1.5), ("end", 1.0)],
               booms=[("silver+0.02", 0.42), ("this+0.18", 0.40), ("march-0.28", 0.34), ("got1+0.45", 0.62), ("every+0.05", 0.55), ("stairs-0.42", 0.52), ("stands-0.10", 0.62), ("yet-0.02", 0.30), ("look-0.38", 0.70)],
               heart=[("c1", "c1_e"), ("c2", "c2_e"), ("stairs", "got2+1.9")], sting=[]),
    say=[
        dict(id="a1", text="Never get on the silver one.", pre=0.75, post=0.95, marks={"silver": "silver"}),
        dict(id="a2", text="Back then, every train in Stockholm was green. Except one. That one was never painted.", post=0.6, marks={"green": "green", "except": "except", "painted": "painted"}),
        dict(id="a3", text="People said it only came after midnight. And whoever got on... never got off.", post=0.8, marks={"midnight": "midnight", "whoever": "whoever", "never2": "never"}),
        dict(id="a4", text="Tonight you missed the last train home. And then... this one comes.", post=1.1, marks={"missed": "missed", "then": "then", "this": "this"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You get on. It's warm in here. It doesn't stop at the next station. Or the one after that.", post=0.55, marks={"warm": "warm", "stop": "doesn't", "after": "after"}),
        dict(id="w1b", text="The man across from you is reading today's paper. March ninth, nineteen sixty-eight.", post=0.25, marks={"across": "across", "march": "march"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="You wait. The doors close. And every face behind the glass turns to you.", pre=1.7, post=1.0, marks={"doors": "doors", "every": "every"}),
        dict(id="b2", text="Then a green one comes. Warm. Full of people. An old lady makes room for you.", post=0.7, marks={"green2_": "green", "full": "full", "lady": "lady"}),
        dict(id="b3", text="But it slows down... where no train ever stops.", post=0.9, marks={"slows": "slows", "where": "where"}),
        dict(id="b4", text="They built this station, and never opened it. In Stockholm they say, only the dead get off at Kymlinge.", post=0.9, marks={"built": "built", "instock": "in", "dead": "dead"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You get off. The doors close. And there are no stairs.", post=0.5, marks={"off": "off", "doors2": "doors", "stairs": "there"}),
        dict(id="got2", hold=2.0),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="You stay. And everybody else... stands up.", pre=1.7, post=1.0, marks={"stands": "stands"}),
        dict(id="d2", text="The man with the paper. The girl in the red hat. One by one, they walk out into the dark... as if they were home.", post=0.8, marks={"man": "man", "red": "red", "walk": "they", "home": "home"}),
        dict(id="d3", text="The old lady lets go of your sleeve.", post=0.45, marks={"lets": "lets"}),
        dict(id="d4", voice="lily", text="Not yet, dear.", post=1.1, marks={"yet": "yet"}),
        dict(id="d5", text="They took the silver train off the rails years ago. So if you hear doors open behind you... don't look back.", post=1.2, marks={"took": "off", "hear": "hear", "look": "don't"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

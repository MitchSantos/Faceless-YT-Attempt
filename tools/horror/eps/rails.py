"""Nightmare Minutes EP32: They Push Your Car Off the Tracks. A told story, no gore.
Folklore (docs/horror/SLATE.md, story 32): the haunted railroad crossing, best known from San Antonio, Texas: a car stopped on the tracks rolls uphill by
itself, and baby powder on the trunk shows small handprints. What happens the next mornings, the map, the ride and the ending are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402


def look(p, q, ln, *cut):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


SHOTS = (("0", "a2-0.25", "hook"), ("a2-0.25", "a3-0.25", "cross"), ("a3-0.25", "neutral-0.45", "stop"), ("neutral-0.45", "hands-0.60", "gear"), ("hands-0.60", "a4-0.20", "off"), ("a4-0.20", "a5-0.30", "roll"),
         ("a5-0.30", "kids-0.45", "train"), ("kids-0.45", "a6-0.30", "under"), ("a6-0.30", "a7-0.30", "powder"), ("a7-0.30", "a8-0.35", "cute"), ("a8-0.35", "a9-0.25", "gone"), ("a9-0.25", "next2-0.20", "brake"),
         ("next2-0.20", "a10-0.25", "two"), ("a10-0.25", "a11-0.25", "more"), ("a11-0.25", "a12-0.30", "nights"), ("a12-0.30", "a13-0.30", "map"), ("a13-0.30", "school2-0.55", "push"), ("school2-0.55", "a14-0.35", "front"),
         ("a14-0.35", "a15-0.30", "doors"), ("a15-0.30", "more2-0.45", "sank"), ("more2-0.45", "a16-0.25", "seat"), ("a16-0.25", "a17-0.25", "belts"), ("a17-0.25", "a18-0.25", "mirror"), ("a18-0.25", "left-0.45", "wait"), ("left-0.45", "k1-0.35", "sides"),
         ("k1-0.35", "a19-0.35", "now"), ("a19-0.35", "anyway-0.55", "closed"), ("anyway-0.55", "a20-0.40", "up"), ("a20-0.40", "bell-0.20", "walk"), ("bell-0.20", "a21-0.35", "bell"), ("a21-0.35", "a22-0.30", "since"),
         ("a22-0.30", "way-0.50", "gap"), ("way-0.50", "a23-0.30", "one"), ("a23-0.30", "end+9", "window"))
CROSS = ("cross", "stop", "gear", "off", "roll", "train", "under", "powder", "cute", "mirror", "wait", "sides", "now")
STREET = ("hook", "gone", "brake", "two", "more", "nights", "push", "doors", "sank", "seat", "belts", "since", "gap", "one", "window")
SCH = ("front", "closed", "up", "walk", "bell")
INSIDE = ("gear", "off", "brake", "seat", "belts", "mirror", "wait", "sides", "now", "one", "window")
HOMEX, DR = 7.7, 3.55                                          # the car in the driveway
HM = "home"


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import hunan as HU
    import nstage
    import rails as X
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 600
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 5.6
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = X.mats()
    rng = random.Random(5)
    st.x, st.tr = X.Cross(m, sc, rng), X.Train(m, sc)
    st.st, st.sch, st.map = X.Street(m, sc, rng, st.x.oaks), X.School(m, sc, rng, st.x.oaks), X.Map(m, sc)
    st.cab, st.ride = X.N.Cabin(m, sc), X.Ride(m, sc)
    st.back = X.Back(m, st.cab)
    st.kids, st.tin = X.children(m), X.Tin(m)
    st.tin.put()
    st.me = [E.myhand(f"me{s}", m, m["mine"], m["nail"], m["hoodie"], s, size=0.94) for s in (-1, 1)]
    import lift
    st.tip = lift.Tip(st.me[1])
    st.n = next(o for o in X.fam(st.cab.root) if o.name.startswith("n_lab") and o.data.body == "D")
    st.halo = [HU.halo(f"x_h{k}", (1.0, 0.10, 0.03)) for k in range(4)]
    st.head = [HU.halo(f"x_e{k}", (1.0, 0.93, 0.78)) for k in range(3)]
    st.puff = E.Puffs("x_puff", 9, True)
    pw, _ = X.V.emit("x_speck", (0.80, 0.79, 0.78), 0.25)
    st.specks = E.Specks("x_specks", 420, pw, 0.0022, 5, 0.9)
    st.area = []
    for k in range(4):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.view_settings.exposure = 0.35
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 28
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def car(st, T, t, w, t0, t1):
    """Where the car is in its place: (matrix, metres rolled)."""
    import rails as X
    tr, rot, V3 = X.tr, X.rot, X.V3
    if w == "cross":
        y = -31 + 7.0 * (t - t0)
        return X.on_road(y), y
    if w == "stop":
        y = 0.35 - 9.0 * (1 - ease(t, t0 - 1.2, T("stop_+0.55")))
        return X.on_road(y), y
    if w in ("gear", "off"):
        return X.on_road(0.35), 0.0
    if w == "roll":
        y = 0.35 + 3.6 * ease(t, t0 + 0.15, t1 + 2.0) ** 1.3 * 1.6
        return X.on_road(y), y
    if w == "train":
        y = 5.4 + 1.25 * (t - t0)
        return X.on_road(y), y
    if w == "powder":
        return X.on_road(15.0), 0.0
    if w == "cute":
        y = 17 + 2.2 * (t - t0) + 3.2 * max(0, t - t0) ** 2
        return X.on_road(y), y
    if w == "gone":
        return tr((X.LANE, 13.0, 0.03)), 0.0
    if w == "brake":
        return tr((X.LANE, 13.0, 0.03)), 0.0
    if w in ("two", "more"):
        return tr((X.LANE, 38.0, 0.03)), 0.0
    if w == "nights":
        return tr((X.LANE, 55.0, 0.03)), 0.0                    # it stays, the street goes by
    if w == "push":
        return tr((X.LANE, 55.0, 0.03)), 0.62 * (t - t0)
    if w in ("mirror", "wait", "sides", "now"):
        y = -64 + 9.0 * (t - t0) if w == "mirror" else -5.2 - 7.0 * (1 - ease(t, t0 - 1.0, T("stopped+0.45"))) if w == "wait" else -5.2 if w == "sides" else -5.2 + 6.0 * ease(t, T("k1_e+0.05"), T("k1_e+2.3"))
        return X.on_road(y), y
    if w in SCH:
        x = -0.6 + 10.5 * (1 - ease(t, t0 - 1.0, t0 + 1.7)) if w == "closed" else -0.6
        return tr((x, 1.75, 0.03)) @ rot(math.pi / 2, 4, "Z"), -x
    return tr((HOMEX, DR, 0.165)) @ rot(-math.pi / 2, 4, "Z"), 0.0


NIGHTS = 0.62


def night(st, t):
    """In the shot of many mornings: which one, and how light it is (0 night .. 1 dawn)."""
    s = (t - st.T("a11-0.25")) / NIGHTS
    n = int(s)
    u = s - n
    return min(n, 3), ease(u, 0.12, 0.50) if n < 3 else ease(min(s - 3, 1), 0.12, 0.50)


def animate(st, f):
    import bengal as B
    import birch as BI
    import numpy as np
    import rails as X
    T, t, m = st.T, f["t"], st.m
    tr, rot, V3 = X.tr, X.rot, X.V3
    S, C, PI = math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    cam = f["cam"].translation
    inside = w in INSIDE
    M, roll = car(st, T, t, w, t0, t1)
    Mi = M.inverted() if inside else None
    # ---- which place it is
    st.x.show(w in CROSS), st.st.show(w in STREET), st.sch.show(w in SCH), st.map.show(w == "map")
    for p in (st.x, st.st, st.sch):
        p.at(Mi if inside else None)
    st.map.at()
    if w == "nights":
        st.st.at(tr((0, -17.0 * night(st, t)[0], 0)))
    if w == "push":
        st.st.at(tr((0, -0.62 * (t - t0), 0)))
    # ---- the car
    st.cab.show(inside)
    if not inside:
        for o in st.back.fog:
            o.hide_render = True
    sink, door, prints, dust, own, brake = (0, 0, 0), 0.0, 0.0, 0.0, 1.0 if w in ("cross", "stop", "roll", "train", "powder", "cute", "closed") else 0.0, 0.0
    if w == "hook":
        prints, dust = 1.0, 0.75
    if w == "stop":
        brake = 1.0
    if w == "powder":
        n = len(st.ride.pr)
        order = (4, 7, 1, 8, 5, 2, 9, 0, 6, 3)
        a = [0.0] * n
        for j, k in enumerate(order):
            at = T("there_") + 0.02 + (0.0 if j == 0 else 0.42 if j == 1 else 0.70 + 0.13 * j)
            a[k] = ease(t, at, at + 0.10)
        prints, dust = a, 0.95 * ease(t, T("powder_+0.05"), T("powder_+0.9"))
    if w == "gone":
        prints, dust = 0.0, 0.0
    if w == "more":
        n = len(st.ride.pr)
        prints = [ease(t, T("fresh-0.05") + 0.085 * j, T("fresh-0.05") + 0.085 * j + 0.07) for j in (3, 7, 0, 5, 9, 2, 6, 1, 8, 4)][:n]
        dust = 0.9 * ease(t, t0 + 0.05, t0 + 0.55)
    if w in ("nights", "push"):
        prints, dust = 1.0, 0.8
    if w in ("doors", "sank"):
        door = 1.05 * (ease(t, T("opened-0.25"), T("opened+0.75")) if w == "doors" else 1.0)
        prints, dust = 0.55, 0.4
    if w == "sank":
        g = lambda a: 1 - math.exp(-7 * max(0, t - a)) * C(17 * max(0, t - a))    # noqa: E731
        k = 0.020 * g(T("sank_-0.02")) + 0.024 * g(T("little1+0.02"))
        sink = (k, k, 0.2 * k)
    if w == "closed":
        sink, brake = (0.075, 0.075, 0.02), 1.0 if t < t0 + 2.0 else 0.6
    if w == "up":
        door = 1.05 * ease(t, T("anyway-0.45"), T("anyway+0.40"))
        g = lambda a: 1 - math.exp(-7 * max(0, t - a)) * C(17 * max(0, t - a))    # noqa: E731
        k = 0.075 - 0.024 * g(T("up_-0.75")) - 0.022 * g(T("up_-0.20")) - 0.024 * g(T("up_+0.35"))
        sink = (k, k, 0.25 * k)
    if w in ("walk", "bell"):
        door, sink = 1.05, (0.005, 0.005, 0)
    if w == "gap":
        sink = (0.088, 0.012, 0.012)
        prints = 0.0
    if w == "since":
        sink = (0.070, 0.012, 0.0)
    st.ride.put(None if inside or w in ("under", "map", "front") else M, sink, roll)
    st.ride.car.door.rotation_euler = (0, 0, door)
    st.ride.prints(prints), st.ride.dust(dust)
    st.ride.car.lights(own * (0.35 if w == "closed" else 1.0) if not inside else 0.0, brake)
    if w in ("under", "map", "front"):
        st.ride.car.lights(0.0)
    # ---- inside it
    sit, belt, fog = [0, 0, 0], [0, 0, 0], (0.0, 0.0)
    if w in ("belts", "mirror", "wait", "sides", "now"):
        sit = [1, 1, 1]
    if w == "seat":
        sit = [ease(t, t0 + 0.30, t0 + 0.75), ease(t, T("more2+0.55"), T("more2+1.0")), ease(t, T("more2-0.05"), T("more2+0.40"))]
    if w == "belts":
        belt = [ease(t, T(q) - 0.42, T(q) + 0.04) for q in ("one1", "two3", "three")]
        belt = [belt[0], belt[2], belt[1]]
    if w in ("mirror", "wait", "sides", "now"):
        belt = [1, 1, 1]
    if w in ("one", "window"):
        sit, belt = [1, 0, 0], [1, 0, 0]
    if w == "window":
        k = ease(t, T("window+0.42"), T("window+0.72"))
        a = 0.35 + 0.65 * ease(t, t0, T("window"))
        fog = ((1.0 - k) * a, 1.0 if k > 0 else 0.0)
    st.back.set(sit, belt, fog)
    grip = st.back.pull(ease(t, T("brake_-0.05"), T("hard+0.10")) if w == "brake" else 0.0)
    if inside:
        mph = dict(gear=0, off=1 + 2 * ease(t, T("hands+0.6"), T("a4"))).get(w, 0)
        if w == "mirror":
            mph = 21
        rear = 1.0 if w in ("one", "window") else 0.0
        st.cab.gauge(mph, 0.03 * S(t * 1.3) if w == "mirror" else 0.0, rear, 1.0 if w not in ("brake", "seat", "belts", "one", "window") else 0.0)
        st.n.data.body = "N" if w == "off" or w == "gear" and t > T("neutral+0.12") else "D"
        st.cab.lamps(0.9 if w in ("gear", "off") else 0.0)
        for i in (0, 1):
            st.cab.door[i].rotation_euler = (0, 0, 0 if w != "seat" else (0, 1.02)[i])
        st.cab.aim(cam, V3((0.05, -1.10, 0.86)) if w == "mirror" else X.N.BACKWIN)
    else:
        st.cab.gauge(0, 0, 0, 0, 0), st.cab.lamps(0.0)
    # ---- the crossing: lamps, train, children
    fl = int((t + 0.1) / 0.52) % 2
    ring = w in ("cross", "stop", "gear", "off", "roll", "train", "under", "powder", "cute")
    st.x.set(1.0 * (fl == 0) if ring else 0.0, 1.0 * (fl == 1) if ring else 0.0, 1.0)
    bpyu = __import__("bpy").context.view_layer.update
    if w in CROSS and not inside:
        bpyu()
    for k in range(4):
        e = st.x.disc[k // 2]
        lit = ring and not inside and (k % 2 == fl)
        q = (e.matrix_world if w in CROSS else X.Matrix()) @ V3(((-1, 1)[k % 2] * 0.42, -0.30, 2.72))
        fr = max(0.0, (e.matrix_world.to_3x3() @ V3((0, -1, 0))).normalized().dot((cam - q).normalized()))
        st.halo[k](q, cam, 1.15, 0.75 * fr ** 0.7 if lit else 0.0)
    tx = None
    V = 15.0
    if w == "train":
        tx = 1.75 - V * (t - T("bus+0.25"))
    if w == "under":
        tx = -st.tr.length + 1.0 - 11.0 * (t - T("else_+0.10"))
    st.tr.set(tx)
    for k in range(3):
        on = w == "train" and tx is not None and tx > -6
        q = V3(((tx or 0) - 0.2, (0.0, -0.92, 0.92)[k], 0.97 + (2.62, 1.36, 1.36)[k]))
        st.head[k](q + (cam - q).normalized() * 0.6, cam, (1.9, 1.0, 1.0)[k], (0.85, 0.5, 0.5)[k] if on else 0.0)
    for g in st.kids:
        g.hide()
    if w == "under":
        for i, g in enumerate(st.kids):
            x, y = -1.75 + 0.72 * i, -4.3 - 0.55 * (i % 2)
            at = cam.x + (x - cam.x) * (cam.y / (cam.y - y))
            if tx + st.tr.length - 2.0 > at and t > t0 + 0.0:
                g.stand(x, y, PI + 0.10 * (3 - i), float(X.land(x, y)), head=0.0)
    if w == "cute":
        n = int((t + 0.1) / 0.52) - int((t0 + 0.1) / 0.52)
        if n >= 2:
            for i, g in enumerate(st.kids):
                y = -7.0 + 3.9 * (n - 2) + (0.55 * (i % 2))
                x = -0.55 + 0.66 * (i - 3) + 0.9
                g.stand(x, y, PI + 0.06 * (3 - i), float(X.rise(y)) + 0.02, step=0.0)
    # ---- the school
    door_, li, bell = 0.0, 0.0, 0.0
    P = []
    if w in ("walk", "bell"):
        s = t - T("a20-0.40")
        for k, (x, v, d) in enumerate(((-2.05, 3.4, 0.0), (2.15, 3.0, 0.45), (-1.45, 2.7, 0.9), (2.95, 2.9, 1.3))):
            y1 = 4.0 + v * max(0.0, s - d)
            for j in range(56):
                y = y1 - 0.24 * j
                if y > 3.7:
                    q = min(y, 18.6)
                    P.append((x * (1 - 0.45 * ease(q, 13, 18.6)) + 0.16 * S(q * 0.9 + k), q, 1.0 if j == 0 else 0.80 * math.exp(-j * 0.035)))
        door_ = 0.75 * ease(t, T("some+0.10"), T("bell+0.4"))
        li = ease(t, T("some+0.05"), T("some+0.9"))
        a = max(0.0, t - T("bell-0.05"))
        bell = 0.62 * S(2 * PI * a / 1.05) * min(1, a * 2.2)
    if w in SCH:
        st.sch.walk(P, t), st.sch.set(door_, li, bell)
    # ---- the map
    if w == "map":
        k = 0.02 + 0.50 * ease(t, T("line_-0.15"), T("past-0.05")) + 0.48 * ease(t, T("past+0.05"), T("school_+0.35"))
        st.map.line(k)
        p = st.map.tip(k)
        d = V3((-0.10, -0.20, 0.97)).normalized()
        Mp = tr(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        st.map.pen.matrix_local = Mp
        pen = (p, d)
    # ---- hands
    L, R = st.me
    for h in st.me:
        h.place()
    st.tin.put()
    cc = lambda a, th: R.set(a, th)    # noqa: E731
    if w == "hook":                                             # a grown hand held over one of the small ones
        c = M @ V3((0.10, -2.31, 1.00))
        k = ease(t, 0.05, 0.75)
        G = c + V3((-0.115 + 0.0, -0.055, 0.030)) + V3((-0.20, -0.25, 0.10)) * (1 - k)
        cc([0.10, 0.06, 0.10, 0.16], 0.15), R.place(B.grip(G, V3((0.90, 0.10, 0.34)), V3((0.38, 0.0, -0.92))))
    if w == "gear":
        k = ease(t, T("neutral-0.10"), T("neutral+0.10"))
        g = V3((0, 0.265 + 0.030 * k, 0.690))
        cc([0.62, 0.66, 0.70, 0.74], 0.55), R.place(B.grip(g + V3((0.020, -0.075, 0.052)), V3((-0.20, 0.90, -0.42)), V3((-0.22, -0.38, -0.90))))
    if w in ("off", "mirror", "wait"):
        off = 0.0 if w != "off" else 0.13 * ease(t, T("hands-0.10"), T("hands+0.55"))
        for i, a in enumerate((2.62, 0.36)):
            if w == "mirror" and i == 1 and t < T("drove-0.10"):
                continue
            G, tan = X.rim(st.cab, a)
            X.hold(st.me[i], G + V3((0, -0.6 * off, 0.35 * off)), tan, (-1, 1)[i], off=off, **(dict(fd=(-0.66, 0.62, 0.42)) if w != "off" else {}))
        if w == "mirror" and t < T("drove-0.10"):               # it turns the mirror away
            k = ease(t, T("mirror_-0.35"), T("mirror_+0.05")) * (1 - ease(t, T("mirror_+0.55"), T("drove-0.15")))
            v = ease(t, T("mirror_+0.02"), T("mirror_+0.45"))
            tip = X.N.MIR + V3((0.050, -0.022 - 0.016 * v, -0.036 + 0.004 * v))
            st.tip.put(tip + V3((0.10, -0.22, -0.16)) * (1 - k) * 1.5, V3((-0.34, 0.66, 0.66)), V3((-0.50, 0.45, -0.74)))
            st.cab.mir.matrix_local = st.cab.mir.matrix_local @ rot(-0.62 * v, 4, "X")
    if w == "brake":
        F = V3((-0.12, 0.86, 0.10)).normalized()
        d = (st.back.lever.matrix_world.to_3x3() @ V3((0, 1, 0))).normalized()
        n = V3((-0.55, 0, -0.85))
        n = (n - d * n.dot(d)).normalized()
        F = n.cross(d).normalized()
        F = F if F.x < 0 else -F
        F = (F * 0.92 + d * 0.38).normalized()
        n = (n - F * n.dot(F)).normalized()
        cc([0.80, 0.84, 0.88, 0.92], 0.55), R.place(B.grip(grip - F * 0.070 - n * 0.030, F, n))
    if w in ("powder", "more"):
        a, b = ("powder_-0.05", "powder_+0.95") if w == "powder" else ("a10-0.30", "a10+0.45")
        k = ease(t, T(a) - 0.35, T(a) + 0.05) * (1 - ease(t, T(b), T(b) + 0.35))
        if k > 0.01:
            s = 0.5 + 0.5 * S((t - T(a)) * 21)
            q = M @ V3((-0.02 - 0.30 * C((t - T(a)) * 3.0), -2.34, 1.30 + 0.05 * s)) + V3((0.30, -0.25, 0.30)) * (1 - k)
            Mt = tr(q) @ rot(PI - 0.42 + 0.16 * s, 4, "X") @ rot(0.25, 4, "Y")
            st.tin.put(Mt)
            R3 = Mt.to_3x3()
            cc([0.60, 0.62, 0.64, 0.66], 0.62), R.place(B.grip(q + R3 @ V3((0.0, 0.052, -0.02)) + V3((0.082, -0.018, 0.0)), V3((-0.90, 0.30, -0.10)), V3((-0.25, 0.60, -0.40))))
    if w == "map":
        p, d = pen
        G = p + d * 0.050
        F = V3((-0.62, 0.42, -0.66)).normalized()
        cc([0.52, 0.60, 0.78, 0.86], 0.62), R.place(B.grip(G - F * 0.092 + V3((0.016, 0.000, 0.012)), F, V3((-0.55, 0.10, -0.80))))
    # ---- powder in the air
    st.puff.hide()
    on = None
    if w in ("powder", "more"):
        a = T("powder_") if w == "powder" else T("a10-0.20")
        s = t - a
        if s > 0:
            r = np.random.default_rng(3)
            for k in range(7):
                b = 0.13 * k
                u = s - b
                if u > 0:
                    q = M @ V3((-0.02 - 0.30 * C(b * 3.0), -2.33, 1.10)) + V3((r.normal() * 0.10, -0.04 - 0.10 * u, 0.06 - 0.16 * min(u, 1.0) + 0.02 * u))
                    st.puff.set(k, tuple(q), tuple(cam), 0.13 + 0.17 * min(u, 2.0), 0.34 * math.exp(-1.6 * u), (0.42, 0.40, 0.42) if w == "powder" else (0.62, 0.50, 0.52), 0.25 * u)
            n = st.specks.n
            u = (s - st.specks.r[:, 0] * 0.95)[:, None]
            x = -0.02 - 0.30 * np.cos(st.specks.r[:, 0] * 0.95 * 3.0)
            p0 = np.array([tuple(M @ V3((float(a_), -2.34, 1.18))) for a_ in x]) + (st.specks.r[:, 1:4] - 0.5) * np.array((0.10, 0.07, 0.05))
            on = p0 + np.array((0, 0, -1.0)) * 0.55 * np.clip(u, 0, 0.42) + (st.specks.r[:, 1:4] - 0.5) * 0.16 * np.clip(u, 0, 1)
            on[(u[:, 0] < 0) | (u[:, 0] > 0.42)] = (0, 0, -400)
            del n
    st.specks.set(on, 0.0)
    # ---- light
    lights(st, T, t, w, t0, cam, M, inside, fl if ring else -1)


NIGHT = dict(lo=(0.052, 0.043, 0.088), hi=(0.011, 0.013, 0.036), k=1.0, mist=(0.060, 0.050, 0.092), sun=0.55, col=(0.62, 0.66, 1.0), d=(0.45, 0.62, -0.62), ang=0.03)
DAWN = dict(lo=(0.78, 0.440, 0.400), hi=(0.150, 0.185, 0.370), k=0.70, mist=(0.44, 0.285, 0.305), sun=1.6, col=(1.0, 0.60, 0.40), d=(-0.80, -0.42, -0.26), ang=0.08)
SCHL = dict(lo=(0.80, 0.520, 0.440), hi=(0.200, 0.245, 0.430), k=0.74, mist=(0.47, 0.330, 0.330), sun=2.0, col=(1.0, 0.66, 0.46), d=(-0.72, 0.42, -0.34), ang=0.08)
DAY = dict(lo=(0.86, 0.700, 0.580), hi=(0.240, 0.360, 0.620), k=0.85, mist=(0.60, 0.500, 0.440), sun=3.2, col=(1.0, 0.82, 0.62), d=(-0.62, -0.30, -0.62), ang=0.03)


EXPO = dict(cross=0.95, stop=1.0, gear=0.9, off=0.9, roll=1.0, train=0.95, under=1.0, powder=0.5, cute=0.85, map=-0.25, brake=0.8, seat=0.75, belts=0.75, mirror=0.45, wait=0.45, sides=0.45, now=0.7, one=0.8, window=0.6, sank=0.55, doors=0.5, up=0.5, front=0.35)


def lights(st, T, t, w, t0, cam, M, inside, fl):
    import birch as BI
    import rails as X
    V3 = X.V3
    a = NIGHT if w in ("cross", "stop", "gear", "off", "roll", "train", "under", "powder", "cute") else SCHL if w in SCH else DAY if w in ("since", "gap") else DAWN
    mix, b = 0.0, NIGHT
    st.sc.view_settings.exposure = EXPO.get(w, 0.35)
    if w == "nights":
        mix = 1 - night(st, t)[1]
    if w == "map":
        a = NIGHT
    lp = lambda p, q: tuple(x * (1 - mix) + y * mix for x, y in zip(p, q))    # noqa: E731
    st.sky(lp(a["lo"], b["lo"]), lp(a["hi"], b["hi"]), (a["k"] * (1 - mix) + b["k"] * mix) * (0.10 if w == "window" else 1.0)), BI.mist(tuple(x * (0.12 if w == "window" else 1.0) for x in lp(a["mist"], b["mist"])))
    d = V3(a["d"])
    if inside:
        d = M.to_3x3().inverted() @ d
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = a["sun"] * (1 - mix) + b["sun"] * mix if w not in ("map", "window") else 0.0, a["col"], a["ang"]
    st.sun.matrix_world = d.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.st.set(1.0 if w == "nights" and mix > 0.5 else 0.35 if w in STREET and a is DAWN else 0.0, 0.9 if a is DAWN else 0.0)
    for k in range(4):
        fill(st, k, (0, 0, 80), (0, 0, 0), 1, 0, (1, 1, 1))
    red = (1.0, 0.07, 0.03)
    if w == "hook":
        fill(st, 0, M @ V3((-1.0, -3.6, 2.2)), M @ V3((0, -2.3, 0.9)), 1.1, 34, (1.0, 0.80, 0.72))
    if w in ("gear", "off"):
        fill(st, 0, (-0.10, 0.05, 1.37), (-0.15, 0.45, 0.80), 0.35, 4.5, (0.60, 0.66, 1.0)), fill(st, 1, (0.95, 0.35, 1.25), (0.0, 0.25, 0.75), 0.35, 34 if fl == 1 else 2, red), fill(st, 2, (-1.1, 0.5, 1.45), (0.0, 0.2, 0.8), 0.6, 22, (0.55, 0.62, 1.0))
    if w == "doors":
        fill(st, 0, (4.4, -2.6, 2.6), (7.4, 2.8, 0.8), 1.6, 420, (1.0, 0.80, 0.70))
    if w == "roll":
        fill(st, 0, (6.5, 7.5, 5.0), (1.7, 2.0, 1.2), 2.5, 520, (0.62, 0.68, 1.0))
    if w == "stop":
        fill(st, 0, (-5.0, 3.5, 5.0), (1.7, 0.0, 1.2), 2.5, 460, (0.62, 0.68, 1.0))
    if w == "train":
        fill(st, 0, (-3.5, 15.5, 6.0), (1.7, 7.0, 1.4), 2.5, 620, (0.62, 0.68, 1.0))
    if w == "under":
        fill(st, 0, (0, -17, 4.5), (0, -4, 1.4), 5.0, 1500, (0.62, 0.66, 1.0)), fill(st, 1, (3.4, 4.0, 2.4), (0, 0, 1.0), 0.6, 60 if fl == 1 else 8, red)
    if w == "powder":
        fill(st, 0, M @ V3((-0.9, -3.5, 2.0)), M @ V3((0, -2.25, 0.92)), 0.35, 26, (0.86, 0.90, 1.0)), fill(st, 1, M @ V3((2.2, -6.0, 1.6)), M @ V3((0, -2.2, 0.9)), 0.5, 90 if fl == 1 else 6, red)
    if w == "cute":
        fill(st, 0, (0, -24, 6), (0, 0, 1.6), 5.0, 2600, (0.62, 0.66, 1.0)), fill(st, 1, (3.8, -5.0, 3.8), (0, 4, 1.8), 0.6, 420 if fl == 0 else 60, red)
    if w == "brake":
        fill(st, 0, (1.05, 0.25, 1.40), (0.05, -0.05, 0.6), 0.5, 40, (1.0, 0.74, 0.62)), fill(st, 1, (-0.25, 0.10, 1.37), (0.08, -0.05, 0.55), 0.35, 2.5, (0.72, 0.78, 1.0))
    if w in ("seat", "belts", "one"):
        fill(st, 0, (1.35, -0.80, 1.45), (0.0, -1.05, 0.60), 0.35, 120, (1.0, 0.74, 0.60)), fill(st, 1, (0.0, -0.25, 1.37), (0.0, -1.05, 0.62), 0.5, 2.2, (0.86, 0.84, 1.0)), fill(st, 2, (-1.25, -0.8, 1.45), (0.0, -1.05, 0.62), 0.6, 9, (0.62, 0.68, 1.0))
    if w == "window":
        fill(st, 0, (0.0, -0.70, 1.36), (0.0, -1.6, 1.0), 0.5, 3.0, (0.80, 0.80, 1.0))
    if w in ("mirror", "wait", "sides", "now"):
        fill(st, 0, (1.35, -0.75, 1.55), (0.0, -1.05, 0.60), 0.6, 70, (1.0, 0.74, 0.60)), fill(st, 1, (0.0, -0.20, 1.37), (0.0, -1.05, 0.62) if w == "now" else (-0.2, 0.5, 0.90), 0.5, 5.5, (0.86, 0.84, 1.0)), fill(st, 2, (-1.25, 0.3, 1.45), (-0.2, 0.4, 0.90), 0.6, 30, (1.0, 0.76, 0.64))
    if w == "map":
        fill(st, 0, (-0.55, 0.42, 0.70), (0.0, 0.0, 0.0), 0.14, 9.5, (1.0, 0.76, 0.52)), fill(st, 1, (0.6, -0.4, 0.9), (0, 0, 0), 0.6, 2.6, (0.55, 0.65, 1.0))
    if w in ("more", "push"):
        fill(st, 0, M @ V3((-1.3, -4.4, 2.6)), M @ V3((0, -2.3, 0.9)), 1.4, 46, (1.0, 0.82, 0.76))
    if w in ("sank", "up"):
        q = M @ V3((2.4, -2.2, 1.6))
        fill(st, 0, q, M @ V3((0.8, -1.4, 0.5)), 0.9, 75, (1.0, 0.84, 0.76))
    if w == "gap":
        fill(st, 0, M @ V3((0.0, -6.5, 3.0)), M @ V3((0, -2.3, 0.6)), 2.0, 90, (1.0, 0.92, 0.84))


FOCUS = dict(hook=(HOMEX - 2.32, DR - 0.1, 1.10), gear=(0, 0.27, 0.70), off=(-0.3, 0.36, 1.0), brake=(0.07, -0.05, 0.62), map=(0.0, 0.05, 0.0), seat=(0.0, -0.95, 0.5), belts=(0.0, -1.05, 0.7), mirror=(0, 0.42, 1.34), one=(-0.3, -1.05, 0.7),
             window=(0.12, -1.70, 1.17), sank=(HOMEX - 1.42, DR - 0.9, 0.5), gap=(HOMEX - 2.3, DR, 0.6), up=(0.85, 2.60, 0.5))


def focus(st, f):
    import rails as X
    t = f["t"]
    w, t0, t1 = shot(st.T, t)
    c = f["cam"].translation
    P = FOCUS.get(w)
    if w == "mirror" and t > st.T("drove-0.3"):
        return 6.0
    if w in ("powder", "more", "push"):
        M, _ = car(st, st.T, t, w, t0, t1)
        P = M @ X.V3((0, -2.30, 0.93))
    if w == "under":
        return 9.0
    if P is None:
        return 11.0
    return max(0.12, -(f["cam"].inverted() @ X.V3(P)).z)


def movers(st):
    X = __import__("rails")
    mesh = lambda *r: [o for q in r for o in X.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = dict(meR=mesh(st.me[1].root), meL=mesh(st.me[0].root), wheel=mesh(st.cab.wheel), gear=[o for o in st.cab.all if o.name.startswith(("n_gear", "n_dashb", "n_console", "n_rail"))], tin=mesh(st.tin.root), train=[o for o in st.tr.objs if o.type == "MESH"],
               car=[o for o in st.ride.car.all if o.name.startswith(("n_body", "n_top", "n_xpan"))], kids=[o for g in st.kids for o in g.parts()], belts=[b[0] for b in st.back.belt], seat=[o for o in st.cab.all if o.name.startswith(("n_bench", "n_bback", "n_sback", "n_scush"))],
               houses=[o for o in st.st.objs if o.name.startswith(("s_body", "s_mpost", "s_lp"))], lever=mesh(st.back.lever))
    return out, ("x_h", "x_e", "x_puff", "x_specks", "h_hair", "x_fog")


def rel(p, y, z=0.0):
    """A place given beside the car when it stands on the road at y."""
    import rails as X
    return tuple(X.on_road(y) @ X.V3(p))


_H = lambda y: 0.95 * min(1, max(0, (y + 34) / 29)) ** 2 * (3 - 2 * min(1, max(0, (y + 34) / 29))) + 2.3 * min(1, max(0, (y - 4.5) / 62)) ** 2 * (3 - 2 * min(1, max(0, (y - 4.5) / 62)))    # noqa: E731
LX = 1.75
BACKP = look((0.05, 0.18, 1.24), (0.0, -1.10, 0.72), 21)
CAMERA = [
    ("0.0", *look((HOMEX - 3.10, DR + 0.30, 1.50), (HOMEX - 2.25, DR - 0.02, 0.965), 25)), ("a2-0.25", *look((HOMEX - 2.96, DR + 0.20, 1.44), (HOMEX - 2.25, DR - 0.06, 0.965), 28)),
    ("a2-0.25", *look((-2.6, -25.0, 2.3), (1.3, 0, 2.5), 25, "cut")), ("a3-0.25", *look((-2.2, -20.5, 2.2), (1.3, 0, 2.3), 26)),
    ("a3-0.25", *look((-6.6, -0.72, 1.95), (1.4, 0.2, 1.55), 24, "cut")), ("neutral-0.45", *look((-5.9, -0.72, 1.85), (1.5, 0.2, 1.55), 25)),
    ("neutral-0.45", *look((0.16, -0.10, 1.24), (-0.10, 0.42, 0.80), 21, "cut")), ("hands-0.60", *look((0.15, -0.08, 1.22), (-0.10, 0.42, 0.82), 23)),
    ("hands-0.60", *look((-0.33, -0.30, 1.35), (-0.30, 0.50, 1.02), 17, "cut")), ("a4-0.20", *look((-0.33, -0.27, 1.34), (-0.30, 0.50, 1.04), 18)),
    ("a4-0.20", *look((5.4, 6.6, 1.95), (1.6, 1.0, 1.45), 23, "cut")), ("a5-0.30", *look((4.9, 7.4, 2.0), (1.6, 3.0, 1.60), 23)),
    ("a5-0.30", *look((-1.3, 13.6, 2.45), (1.2, 0, 2.75), 21, "cut")), ("kids-0.45", *look((-1.0, 12.8, 2.40), (0.6, 0, 2.75), 22)),
    ("kids-0.45", *look((0.45, 3.9, 1.20), (0.30, 0, 1.42), 29, "cut")), ("a6-0.30", *look((0.40, 3.3, 1.18), (0.30, 0, 1.42), 33)),
    ("a6-0.30", *look((1.35, 11.75, 2.72), (1.78, 12.75, 2.13), 23, "cut")), ("a7-0.30", *look((1.50, 11.95, 2.62), (1.76, 12.75, 2.12), 27)),
    ("a7-0.30", *look((-0.2, 27.0, 2.95), (0.4, 0, 2.05), 27, "cut")), ("a8-0.35", *look((-0.2, 26.6, 2.90), (0.4, 0, 2.05), 30)),
    ("a8-0.35", *look((-2.5, -4.2, 1.60), (8.2, 3.0, 1.50), 21, "cut")), ("wasnt-0.10", *look((-2.5, -4.1, 1.60), (8.2, 3.2, 1.45), 21)), ("street_-0.05", *look((-2.3, -3.2, 1.55), (1.9, 14.0, 1.05), 23)), ("a9-0.25", *look((-2.1, -2.2, 1.50), (1.8, 14.0, 1.0), 25)),
    ("a9-0.25", *look((-0.16, -0.42, 1.12), (0.10, 0.05, 0.62), 22, "cut")), ("next2-0.20", *look((-0.14, -0.40, 1.08), (0.10, 0.03, 0.63), 25)),
    ("next2-0.20", *look((-0.6, 7.0, 1.55), (1.2, 40.0, 1.2), 24, "cut")), ("a10-0.25", *look((-0.5, 10.5, 1.50), (1.3, 40.0, 1.1), 27)),
    ("a10-0.25", *look((1.45, 34.80, 1.55), (1.76, 35.75, 0.96), 23, "cut")), ("a11-0.25", *look((1.55, 34.95, 1.48), (1.76, 35.75, 0.95), 26)),
    ("a11-0.25", *look((-1.7, 48.0, 1.9), (2.0, 58.0, 1.0), 22, "cut")), ("a12-0.30", *look((-1.6, 48.5, 1.85), (2.0, 58.0, 1.0), 23)),
    ("a12-0.30", *look((0.02, -0.33, 0.62), (0.01, -0.10, 0.0), 23, "cut")), ("past-0.10", *look((0.03, -0.20, 0.52), (0.02, 0.02, 0.0), 25)), ("a13-0.30", *look((0.07, 0.02, 0.36), (0.045, 0.19, 0.0), 27)),
    ("a13-0.30", *look((1.30, 50.60, 1.12), (1.75, 53.0, 0.98), 22, "cut")), ("school2-0.55", *look((1.55, 51.05, 1.22), (1.75, 53.0, 1.02), 24)),
    ("school2-0.55", *look((0.7, -8.0, 1.55), (0.0, 22, 4.3), 24, "cut")), ("a14-0.35", *look((0.5, -6.0, 1.55), (0.0, 22, 4.4), 26)),
    ("a14-0.35", *look((4.3, -0.9, 1.45), (7.3, 2.9, 0.86), 21, "cut")), ("a15-0.30", *look((4.6, -0.5, 1.38), (7.2, 2.8, 0.82), 23)),
    ("a15-0.30", *look((5.45, 0.75, 0.60), (6.45, 2.80, 0.62), 24, "cut")), ("more2-0.45", *look((5.55, 0.88, 0.58), (6.45, 2.80, 0.62), 26)),
    ("more2-0.45", *look((0.02, 0.10, 1.26), (0.05, -1.05, 0.62), 21, "cut")), ("a16-0.25", *look((0.02, 0.02, 1.24), (0.03, -1.05, 0.62), 22)),
    ("a16-0.25", *look((0.02, -0.14, 1.16), (0.0, -1.10, 0.74), 20, "cut")), ("a17-0.25", *look((0.02, -0.22, 1.13), (0.0, -1.10, 0.74), 22)),
    ("a17-0.25", *look((-0.30, -0.16, 1.22), (0.0, 0.43, 1.30), 32, "cut")), ("mirror_+0.45", *look((-0.30, -0.16, 1.22), (0.0, 0.43, 1.30), 32)), ("drove+0.10", *look((-0.33, -0.22, 1.27), (-0.27, 0.70, 1.13), 19)), ("a18-0.25", *look((-0.33, -0.22, 1.27), (-0.27, 0.70, 1.13), 19)),
    ("a18-0.25", *look((-0.33, -0.22, 1.27), (-0.24, 0.70, 1.13), 19, "cut")), ("left-0.45", *look((-0.33, -0.20, 1.27), (-0.24, 0.70, 1.13), 19)),
    ("left+0.25", *look((-0.28, -0.12, 1.22), (-1.3, 0.12, 1.16), 21)), ("right-0.35", *look((-0.28, -0.12, 1.22), (-1.3, 0.16, 1.16), 22)), ("right+0.45", *look((-0.30, -0.10, 1.22), (0.8, 0.22, 1.16), 21)), ("k1-0.35", *look((-0.28, -0.10, 1.22), (0.8, 0.24, 1.16), 22)),
    ("k1-0.35", *look((0.02, -0.02, 1.20), (0.0, -1.10, 0.78), 20, "cut")), ("a19-0.35", *look((0.02, -0.10, 1.18), (0.0, -1.10, 0.78), 22)),
    ("a19-0.35", *look((4.6, -6.6, 1.75), (-1.0, 14, 3.3), 20, "cut")), ("anyway-0.55", *look((4.2, -6.2, 1.70), (-1.0, 14, 3.3), 21)),
    ("anyway-0.55", *look((1.80, 3.55, 0.72), (0.62, 2.45, 0.62), 17, "cut")), ("a20-0.40", *look((1.72, 3.50, 0.70), (0.62, 2.45, 0.62), 18)),
    ("a20-0.40", *look((0.0, 3.9, 1.60), (0.0, 20, 1.55), 21, "cut")), ("bell-0.20", *look((0.0, 5.4, 1.60), (0.0, 20, 1.75), 23)),
    ("bell-0.20", *look((0.0, 10.8, 1.6), (0.0, 21, 2.2), 24, "cut")), ("rang+0.45", *look((0.0, 10.8, 1.6), (0.0, 21, 9.3), 44)), ("a21-0.35", *look((0.0, 10.6, 1.6), (0.0, 21, 9.5), 52)),
    ("a21-0.35", *look((1.6, -2.4, 1.55), (8.0, 3.8, 1.15), 21, "cut")), ("a22-0.30", *look((1.8, -2.0, 1.52), (8.0, 3.8, 1.12), 22)),
    ("a22-0.30", *look((2.35, 3.50, 0.95), (5.4, 3.55, 0.70), 25, "cut")), ("way-0.50", *look((2.65, 3.50, 0.92), (5.4, 3.55, 0.70), 27)),
    ("way-0.50", *look((0.12, -0.02, 1.16), (-0.36, -1.08, 0.70), 24, "cut")), ("a23-0.30", *look((0.08, -0.12, 1.13), (-0.38, -1.08, 0.70), 27)),
    ("a23-0.30", *look((0.06, -0.72, 1.16), (0.10, -1.70, 1.13), 27, "cut")), ("window+0.30", *look((0.09, -0.90, 1.16), (0.12, -1.70, 1.10), 33)), ("end", *look((0.11, -1.06, 1.15), (0.13, -1.70, 1.09), 40)),
]


EP = dict(
    slug="rails", look="sunup", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    pairs=[("meR", "gear"), ("meR", "lever"), ("meR", "wheel"), ("meL", "wheel"), ("meR", "tin"), ("tin", "car"), ("meR", "car"), ("car", "train"), ("kids", "train"), ("belts", "seat"), ("car", "houses"), ("meR", "seat"), ("meR", "belts")],
    mix=[
        ("dawn", 0, "a2-0.25", 0.30, dict(fade=0.05, fadein=0.03)), ("wool_coat", 0.05, 1.2, 0.35, dict(loop=False, fade=0.3)), ("hand_pats", 0.0, 0.35, 0.55, dict(loop=False, fade=0.1, fadein=0.002)),
        ("night_plains", "a2-0.25", "neutral-0.45", 0.42, dict(fade=0.05, fadein=0.03)), ("xing_bell", "a2-0.25", "a3-0.25", 0.26, dict(fade=0.03, fadein=0.03, lp=2600)), ("cabin_road", "a2-0.25", "a3-0.25", 0.40, dict(fade=0.05, fadein=0.03, lp=1400)),
        ("xing_bell", "a3-0.25", "neutral-0.45", 0.46, dict(fade=0.03, fadein=0.02)), ("tyre_creep", "a3-0.25", "stop_+0.55", 0.60, dict(fade=0.15, fadein=0.03)), ("car_idle", "a3-0.25", "neutral-0.45", 0.34, dict(fade=0.05, fadein=0.03)),
        ("xing_bell", "neutral-0.45", "a4-0.20", 0.26, dict(fade=0.03, fadein=0.02, lp=900)), ("car_idle", "neutral-0.45", "a4-0.20", 0.34, dict(fade=0.05, fadein=0.03, lp=700)), ("gear_shift", "neutral-0.13", "neutral+0.45", 0.95, dict(loop=False, fade=0.05, fadein=0.002)),
        ("wool_coat", "hands-0.10", "hands+0.9", 0.42, dict(loop=False, fade=0.3)), ("tyre_creep", "hands+0.55", "a4-0.20", 0.40, dict(fade=0.05, fadein=0.4, lp=800)),
        ("xing_bell", "a4-0.20", "a5-0.30", 0.40, dict(fade=0.03, fadein=0.02)), ("tyre_creep", "a4-0.20", "a5-0.30", 0.95, dict(fade=0.05, fadein=0.03, start=1.0)), ("night_plains", "a4-0.20", "a5-0.30", 0.36, dict(fade=0.05, fadein=0.03, start=3.0)),
        ("freight_pass", "a5-0.30", "a6-0.26", 0.62, dict(loop=False, fade=0.18, fadein=0.03)), ("train_horn", "bus-0.02", "bus+2.9", 0.40, dict(loop=False, fade=0.5, fadein=0.005)), ("xing_bell", "a5-0.30", "a6-0.30", 0.26, dict(fade=0.03, fadein=0.02)),
        ("night_plains", "a6-0.30", "a7-0.30", 0.36, dict(fade=0.05, fadein=0.03)), ("xing_bell", "a6-0.30", "a7-0.30", 0.16, dict(fade=0.03, fadein=0.02, lp=2400)), ("powder_shake", "powder_-0.08", "powder_+1.05", 0.90, dict(loop=False, fade=0.1)), ("hand_pats", "there_-0.01", "a7-0.34", 0.95, dict(loop=False, fade=0.1, fadein=0.002)),
        ("xing_bell", "a7-0.30", "a8-0.35", 0.34, dict(fade=0.02, fadein=0.02)), ("cabin_road", "a7-0.30", "a7+1.6", 0.32, dict(fade=1.2, fadein=0.03, lp=1200)), ("night_plains", "a7-0.30", "a8-0.35", 0.40, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("dawn", "a8-0.35", "a9-0.25", 0.46, dict(fade=0.05, fadein=0.03, start=1.0)), ("car_idle", "a9-0.25", "next2-0.20", 0.10, dict(fade=0.05, fadein=0.03, lp=500)), ("brake_ratchet", "hard-0.28", "hard+0.55", 0.85, dict(loop=False, fade=0.1, fadein=0.002)), ("wool_coat", "a9-0.10", "hard-0.2", 0.35, dict(loop=False, fade=0.2)),
        ("dawn", "next2-0.20", "a10-0.25", 0.46, dict(fade=0.05, fadein=0.03, start=5.0)), ("dawn", "a10-0.25", "a11-0.25", 0.26, dict(fade=0.05, fadein=0.03, start=2.0)), ("powder_shake", "a10-0.25", "a10+0.55", 0.80, dict(loop=False, fade=0.1)), ("hand_pats2", "fresh-0.07", "a11-0.28", 0.95, dict(loop=False, fade=0.1, fadein=0.002)),
        ("suburb_night", "a11-0.25", "a12-0.30", 0.40, dict(fade=0.05, fadein=0.03)), ("tyre_creep", "a11-0.25", "a12-0.30", 0.85, dict(fade=0.05, fadein=0.03, start=2.0)),
        ("kitchen_clock", "a12-0.30", "a13-0.30", 0.34, dict(fade=0.05, fadein=0.03)), ("pencil", "line_-0.15", "past-0.02", 0.80, dict(fade=0.05, fadein=0.03)), ("pencil", "past+0.06", "school_+0.38", 0.85, dict(fade=0.05, fadein=0.03, start=0.6)),
        ("dawn", "a13-0.30", "school2-0.55", 0.34, dict(fade=0.05, fadein=0.03, start=3.0)), ("tyre_creep", "a13-0.30", "school2-0.55", 1.00, dict(fade=0.05, fadein=0.03, start=0.5)), ("curtain_wind", "school2-0.55", "a14-0.35", 0.42, dict(fade=0.05, fadein=0.03, lp=1600)),
        ("dawn", "a14-0.35", "a15-0.30", 0.46, dict(fade=0.05, fadein=0.03, start=6.0)), ("latch_open", "opened-0.32", "opened+0.5", 0.70, dict(loop=False, fade=0.2, fadein=0.002)), ("dawn", "a15-0.30", "a16-0.25", 0.22, dict(fade=0.05, fadein=0.03, start=1.0)),
        ("spring_sink", "sank_-0.06", "little1-0.02", 0.95, dict(loop=False, fade=0.05, fadein=0.002)), ("spring_sink", "little1-0.02", "more2-0.45", 0.90, dict(loop=False, fade=0.05, fadein=0.002, rate=0.94)),
        ("spring_sink", "more2-0.06", "more2+0.50", 0.70, dict(loop=False, fade=0.05, fadein=0.002, rate=0.90, lp=1500)), ("wool_coat", "more2-0.05", "more2+0.6", 0.60, dict(loop=False, fade=0.2, lp=1800)), ("spring_sink", "more2+0.50", "more2+1.5", 0.60, dict(loop=False, fade=0.2, fadein=0.002, rate=0.98, lp=1500)),
        ("belt_click", "one1-0.42", "one1+0.27", 0.85, dict(loop=False, fade=0.05, fadein=0.002)), ("belt_click", "two3-0.42", "two3+0.27", 0.90, dict(loop=False, fade=0.05, fadein=0.002)), ("belt_click", "three-0.42", "three+0.27", 1.00, dict(loop=False, fade=0.05, fadein=0.002)),
        ("cabin_road", "a17-0.25", "stopped+0.45", 0.40, dict(fade=0.5, fadein=0.03)), ("latch_shut", "mirror_+0.02", "mirror_+0.4", 0.20, dict(loop=False, fade=0.2, fadein=0.002)), ("car_idle", "stopped", "k1_e+0.3", 0.22, dict(fade=0.4, fadein=0.5, lp=600)), ("wool_coat", "left-0.3", "left+0.6", 0.30, dict(loop=False, fade=0.3)), ("wool_coat", "right-0.3", "right+0.6", 0.30, dict(loop=False, fade=0.3)),
        ("cabin_road", "k1_e+0.08", "a19-0.35", 0.52, dict(fade=0.05, fadein=0.6, start=3.0)), ("curtain_wind", "a19-0.35", "a20-0.40", 0.36, dict(fade=0.05, fadein=0.03, start=2.0, lp=1600)), ("tyre_creep", "a19-0.35", "a19+1.5", 0.60, dict(fade=0.4, fadein=0.03)), ("latch_open", "anyway-0.52", "anyway+0.3", 0.75, dict(loop=False, fade=0.2, fadein=0.002)),
        ("spring_up", "up_-0.80", "up_-0.22", 0.85, dict(loop=False, fade=0.05, fadein=0.002)), ("spring_up", "up_-0.24", "up_+0.32", 0.80, dict(loop=False, fade=0.05, fadein=0.002, rate=1.06)), ("spring_up", "up_+0.31", "a20-0.40", 0.80, dict(loop=False, fade=0.1, fadein=0.002, rate=0.95)),
        ("grass_run", "a20-0.40", "bell-0.20", 0.75, dict(fade=0.25, fadein=0.05)), ("curtain_wind", "a20-0.40", "a21-0.35", 0.30, dict(fade=0.05, fadein=0.03, lp=1400)), ("home_door", "some+0.05", "some+1.3", 0.40, dict(loop=False, fade=0.3)), ("school_bell", "bell+0.14", "a21+0.9", 0.80, dict(loop=False, fade=0.9, fadein=0.002)),
        ("dawn", "a21-0.35", "way-0.50", 0.44, dict(fade=0.05, fadein=0.05, start=4.0)), ("spring_sink", "way-0.45", "way+0.9", 0.45, dict(loop=False, fade=0.3, fadein=0.002, rate=0.86, lp=1200)), ("dawn", "way-0.50", "a23-0.30", 0.14, dict(fade=0.05, fadein=0.03, lp=900)),
        ("ice_hum", "a23-0.30", "end", 0.36, dict(fade=0.05, fadein=0.3)), ("breath_cold", "a23+0.1", "window-0.1", 0.55, dict(loop=False, fade=0.4, fadein=0.05, lp=2400)), ("palm_glass", "window+0.41", "end", 1.00, dict(loop=False, fade=0.1, fadein=0.002)),
    ],
    sound=dict(drone=[(0, 1.2), ("mine", 1.5), ("a2-0.25", 0.6), ("rule", 0.9), ("a3-0.25", 0.7), ("hands", 1.1), ("a4-0.2", 1.0), ("uphill", 1.4), ("a5-0.3", 0.3), ("kids", 1.0), ("a6-0.3", 0.5), ("there_", 1.3), ("little", 1.5), ("a7-0.3", 0.9), ("cute+0.2", 1.6), ("stops", 1.2), ("a8-0.35", 0.6),
                      ("wasnt", 1.0), ("street_", 1.3), ("a9-0.25", 0.7), ("hard", 0.6), ("next2-0.2", 1.3), ("a10-0.25", 0.8), ("fresh", 1.5), ("a11-0.25", 1.1), ("a12-0.3", 0.9), ("past", 1.2), ("school_", 1.4), ("a13-0.3", 0.8), ("trying", 1.1), ("school2-0.55", 1.6), ("a14-0.35", 0.6), ("waited", 0.9),
                      ("a15-0.3", 0.5), ("sank_", 1.1), ("more2", 1.4), ("a16-0.25", 0.5), ("one1", 1.0), ("three", 1.6), ("a17-0.25", 0.9), ("mirror_", 1.3), ("a18-0.25", 0.8), ("left", 0.7), ("right", 1.0), ("k1-0.35", 0.2), ("k1_e", 1.3), ("a19-0.35", 0.8), ("anyway", 0.9), ("up_", 0.6), ("a20-0.4", 0.9),
                      ("bell", 0.3), ("a21-0.35", 0.25), ("a22-0.3", 0.6), ("way", 1.4), ("a23-0.3", 0.9), ("window", 1.3), ("window+0.42", 1.8), ("end-0.2", 1.4)],
               booms=[(0.02, 0.50), ("cute+0.22", 0.46), ("wasnt-0.02", 0.34), ("street_-0.05", 0.40), ("two-0.02", 0.38), ("school2-0.55", 0.52), ("k1_e+0.05", 0.44), ("way-0.02", 0.46), ("window+0.43", 0.58)], heart=[("a16-0.2", "a17-0.3"), ("left-0.3", "k1_e+0.2")]),
    say=[
        dict(id="a1", text="These handprints aren't mine.", post=0.65, marks={"prints": "handprints", "mine": "mine"}),
        dict(id="a2", text="There's a railroad crossing outside my town. And everybody knows the rule.", post=0.45, marks={"crossing": "crossing", "rule": "rule"}),
        dict(id="a3", text="Stop on the tracks. Put it in neutral. Take your hands off the wheel.", post=0.55, marks={"stop_": "Stop", "neutral": "neutral", "hands": "hands"}),
        dict(id="a4", text="And it starts to roll. Uphill. All by itself.", post=0.55, marks={"roll": "roll", "uphill": "Uphill", "itself": "itself"}),
        dict(id="a5", text="They say a school bus stalled here once, a long time ago. And the kids don't let it happen to anybody else.", post=0.75, marks={"bus": "bus", "stalled": "stalled", "kids": "And", "else_": "else"}),
        dict(id="a6", text="So you put baby powder on the trunk. And there they are. Little hands.", post=0.75, marks={"powder_": "powder", "there_": "there", "little": "Little"}),
        dict(id="a7", text="Cute story. And that's where everybody stops telling it.", post=0.7, marks={"cute": "Cute", "stops": "stops"}),
        dict(id="a8", text="Because the next morning, my car wasn't in the driveway. It was in the street.", post=0.5, marks={"wasnt": "wasn't", "street_": "It"}),
        dict(id="a9", text="So I pulled the parking brake. Hard. Next morning? Two houses down.", post=0.5, marks={"brake_": "brake", "hard": "Hard", "next2": "Next", "two": "Two"}),
        dict(id="a10", text="More powder. Fresh hands.", post=0.55, marks={"fresh": "Fresh"}),
        dict(id="a11", text="Every night, a little further. Always the same way.", post=0.5, marks={"always": "Always"}),
        dict(id="a12", text="So I got a map, and I drew a line. Past the tracks. To the old elementary school.", post=0.75, marks={"line_": "drew", "past": "Past", "school_": "elementary"}),
        dict(id="a13", text="They weren't saving me. They were trying to get to school.", post=1.0, marks={"saving": "saving", "trying": "trying", "school2": "school"}),
        dict(id="a14", text="So Monday morning, seven thirty, I opened the back doors. And I waited.", post=0.75, marks={"opened": "opened", "waited": "waited"}),
        dict(id="a15", text="The car sank... a little. ... Then a little more.", post=0.8, marks={"sank_": "sank", "little1": "little", "more2": "Then"}),
        dict(id="a16", text="And the seat belts clicked. One... ... Two... ... Three.", post=0.75, marks={"clicked": "clicked", "one1": "One", "two3": "Two", "three": "Three"}),
        dict(id="a17", text="I didn't look in the mirror. I just drove.", post=0.6, marks={"mirror_": "mirror", "drove": "drove"}),
        dict(id="a18", text="At the tracks, I stopped. I looked left... I looked right.", post=0.75, marks={"stopped": "stopped", "left": "left", "right": "right"}),
        dict(id="k1", text="Okay. Now.", voice="whisper", post=1.6),
        dict(id="a19", text="That school's been closed for thirty years. I opened the doors anyway. And the car came back up.", post=0.95, marks={"closed": "closed", "anyway": "doors", "up_": "up"}),
        dict(id="a20", text="Somewhere inside, a bell rang.", post=1.9, marks={"some": "Somewhere", "bell": "bell", "rang": "rang"}),
        dict(id="a21", text="My car hasn't moved since.", post=0.7, marks={"moved": "moved"}),
        dict(id="a22", text="There's just one thing. It never came back up... all the way.", post=0.9, marks={"never": "never", "way": "all"}),
        dict(id="a23", text="And some mornings, on the inside of the back window...", post=1.75, marks={"inside_": "inside", "window": "window"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

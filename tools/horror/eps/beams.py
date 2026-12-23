"""Nightmare Minutes EP24: The Truck That Keeps Flashing Its Lights. Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 24): an American road legend, told as "High Beams" or "The Killer in the Backseat": a driver is followed at night by a
truck that keeps switching its high beams on, and the truck turns out to be the one that is helping. The belt light, the ending and what sits there are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if d[1] < 0 and y < 0 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# (from, until, name of the shot)
SHOTS = (("0", "a1+1.42", "hook"), ("a1+1.42", "a1+3.02", "front"), ("a1+3.02", "a2-0.25", "again"), ("a2-0.25", "later-0.45", "gas"), ("later-0.45", "a3-0.25", "there"), ("a3-0.25", "every-0.20", "above"),
         ("every-0.20", "w1-0.12", "those"), ("w1-0.12", "w1b-0.30", "pull"), ("w1b-0.30", "rw1", "opens"), ("rw1", "b1-0.15", "those"), ("b1-0.15", "seeit-0.25", "side"), ("seeit-0.25", "since-0.25", "icon"),
         ("since-0.25", "b3-0.25", "since"), ("b3-0.25", "b4-0.20", "alone"), ("b4-0.20", "w2-0.12", "ducks"), ("w2-0.12", "smaller-0.20", "floor"), ("smaller-0.20", "rw2", "small"), ("rw2", "d1-0.15", "ducks"),
         ("d1-0.15", "leaves-0.25", "close"), ("leaves-0.25", "d3-0.20", "flood"), ("d3-0.20", "jump-0.15", "gas2"), ("jump-0.15", "t1-0.30", "run"), ("t1-0.30", "d4-0.30", "says"), ("d4-0.30", "d5-0.30", "look"),
         ("d5-0.30", "pullsout-0.25", "night"), ("pullsout-0.25", "d6-0.15", "out"), ("d6-0.15", "d7-0.25", "head"), ("d7-0.25", "follow-0.25", "back"), ("follow-0.25", "end+9", "follow"))
INSIDE = ("hook", "again", "those", "opens", "icon", "alone", "ducks", "floor", "small", "flood", "back", "follow", "look")
STOP1, STOP2 = ("gas", "since"), ("gas2", "run", "says", "look", "night", "out", "back")
FLASH = ("0-0.02", "a1+3.52", "again-0.04", "those-0.04", "those+0.62", "flash2+0.02")
PX, PY = -5.7, -6.6                        # where the truck stops, at the second station


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def pulse(s, on=((0.0, 0.17), (0.27, 0.56))):
    """Two quick flashes, s seconds after the first one starts."""
    return max([min(1.0, max(0.0, (s - a) / 0.03)) * min(1.0, max(0.0, (b - s) / 0.05 + 1)) if a <= s < b + 0.05 else 0.0 for a, b in on])


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import hunan as HU
    import nstage
    import nightcar as N
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.015, 600
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 7.0
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = N.mats()
    rng = random.Random(5)
    corn = [N.corn(rng, m) for _ in range(4)]
    st.road, st.cab, st.car, st.truck, st.stop, st.it = N.Road(m, corn), N.Cabin(m, sc), N.Sedan(m, sc), N.Pickup(m, sc), N.Stop(m, corn, sc), N.Passenger(m)
    st.man = N.driver(m)
    st.me = [E.myhand(f"me{s}", m, m["mine"], m["nail"], m["hoodie"], s, size=0.94) for s in (-1, 1)]
    st.halo = [HU.halo(n, c) for n, c in (("n_h0", (1.0, 0.88, 0.62)), ("n_h1", (1.0, 0.88, 0.62)), ("n_h2", (1.0, 0.94, 0.80)), ("n_h3", (1.0, 0.94, 0.80)), ("n_h4", (1.0, 0.05, 0.02)))]
    st.glare = [HU.halo(n, (1.0, 0.88, 0.62)) for n in ("n_g0", "n_g1")]                 # the same glow, for the mirror only
    for n in ("n_g0", "n_g1"):
        o = bpy.data.objects[n]
        o.visible_camera, o.visible_glossy = False, True
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.W = BI.words("beams", ("t1",))
    sc.view_settings.exposure = 0.55
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def speed(T, t, w):
    """Metres a second."""
    if w == "above":
        return 12 - 7.5 * ease(t, T("slow+0.10"), T("slow+0.75")) + 12.5 * ease(t, T("speed+0.15"), T("speed+1.0"))
    if w == "pull":
        return 9 * (1 - ease(t, T("w1-0.12"), T("w1+1.55")))
    if w == "close":
        return 12 - 5 * ease(t, T("d1"), T("d1+1.2"))
    return dict(front=11, again=11, there=10, side=11, icon=11, alone=10, ducks=10, floor=17, small=16, flood=7, head=9, follow=10, hook=11, those=11).get(w, 0.0)


def driven(T, t, w, t0):
    n = max(1, int((t - t0) * 24))
    h = (t - t0) / n
    return 7.0 + sum(speed(T, t0 + (i + 0.5) * h, w) * h for i in range(n))


def gap(T, t, w):
    """How far behind (centre to centre) the truck is."""
    if w == "there":
        return 78 - 40 * ease(t, T("later+0.6"), T("a3+0.6"))
    if w == "above":
        lag = 0.28
        return 11.0 + 1.1 * (ease(t, T("slow+0.10"), T("slow+0.75")) - ease(t, T("slow+0.10") + lag, T("slow+0.95"))) * -1 + 1.3 * (ease(t, T("speed+0.15"), T("speed+1.0")) - ease(t, T("speed+0.15") + lag, T("speed+1.2")))
    if w == "pull":
        return 12.5 - 3.0 * ease(t, T("w1-0.1"), T("does+0.35"))
    if w == "small":
        return 13 + 26 * ease(t, T("smaller-0.2"), T("smaller+1.4")) + 75 * ease(t, T("smaller2-0.2"), T("smaller2+2.2"))
    if w == "close":
        return 44 - 36.5 * ease(t, T("d1+0.1"), T("pulls+1.25"))
    if w == "flood":
        return 7.0
    return dict(side=9.5, opens=9.5, front=9.0, hook=8.0, again=8.0, those=8.0, alone=8.5, ducks=8.5).get(w, 11.0)


def animate(st, f):
    import bengal as B
    import birch as BI
    import nightcar as N
    from mathutils import Matrix, Vector
    T, t, m = st.T, f["t"], st.m
    tr, rot = Matrix.Translation, Matrix.Rotation
    S, C, PI, V3 = math.sin, math.cos, math.pi, Vector
    w, t0, t1 = shot(T, t)
    u = (t - t0) / (t1 - t0)
    cam = f["cam"].translation
    inside = w in INSIDE
    d = driven(T, t, w, t0)
    hum = lambda a, k=1.0: a * k * (S(t * 23.0) + 0.7 * S(t * 37.0 + 1.0) + 0.6 * S(t * 11.0))    # noqa: E731
    # ---- which pieces are there
    stop = w in STOP1 + STOP2
    st.road.set(26.0 if stop else d, -12.0 if stop else -1.55 * ease(t, T("w1+0.1"), T("w1+1.55")) if w == "pull" else -1.55 if w == "opens" else 0.0, True, not stop)
    st.stop.place(0.0 if stop else None, 12.0 if w == "look" else 0.0)
    st.stop.lights(1.0 if stop else 0.0)
    st.cab.show(inside)
    st.car.place(None if inside else 0.0, -4.2 * (1 - ease(t, t0 - 0.4, t0 + 1.15)) if w == "gas2" else 0.0)
    # ---- the truck
    hi = max([pulse(t - T(q)) for q in FLASH if abs(t - T(q)) < 1.2] + [0.0])
    if w == "ducks":
        hi = max(pulse(t - T("flash2+0.02"), ((0.0, 0.17),)), ease(t, T("flash2+0.28"), T("flash2+0.31")) * (1 - ease(t, T("ducks+0.75"), T("ducks+0.80"))))
    on, brake, tail = 1.0, 0.0, 1.0
    g = gap(T, t, w)
    X = tr((0, -g, hum(0.0022)))
    if w == "there":
        on = ease(t, T("later+0.93"), T("later+1.0"))
    if w == "pull":
        on = 1.0 - (t > T("goout+0.02"))
        X = tr((0.15 * (1 - ease(t, T("w1+0.4"), T("does"))) - 0.05, -g, 0))
    if w == "opens":
        on = 0.0
    if w == "small":
        on = 1.0 - (t > T("nolight-0.12"))
    if w in ("close", "flood"):
        hi = max(hi, ease(t, T("leaves-0.42"), T("leaves-0.36")))
    if w == "gas2":
        X = tr((PX, PY - 9.5 * (1 - ease(t, t0 - 0.2, t0 + 1.55)), 0))
    if w in ("run", "says", "look", "night"):
        X = tr((PX, PY, 0))
    if w in ("night", "look", "says"):
        on = 0.55
    if w == "out":
        q = ease(t, t0 - 0.25, t0 + 3.4)
        x_ = lambda q: PX - 6.3 * N.ease(q, 0.10, 0.95)    # noqa: E731
        y_ = lambda q: PY + 21 * q    # noqa: E731
        X = tr((x_(q), y_(q), 0)) @ rot(math.atan2(-(x_(q + 0.02) - x_(q)), y_(q + 0.02) - y_(q)), 4, "Z")
    if w in ("head", "follow"):
        X = tr((0.0, 9.0 + 0.10 * S(t * 0.9), hum(0.0025)))
    there = w not in ("gas", "since", "floor", "icon", "back")
    st.truck.place(0.0 if there else None)
    if there:
        st.truck.root.matrix_world = X
    st.truck.lights(on if there else 0.0, hi if there else 0.0, brake, tail, 5.0 if w in ("head", "follow") else 1.0)
    st.truck.front.hide_render = not there or w in ("head", "follow", "out")
    # ---- your car
    if inside:
        mph = 55 + 42 * ease(t, T("w2+0.1"), T("smaller+0.6")) if w == "floor" else 97 if w == "small" else 0 if w in ("opens", "look", "back") else 31 if w == "flood" else 54 + round(1.4 * S(t * 0.7))
        belt = 0.0 if w in ("back", "look", "follow") else 1.0
        dome = 0.0
        door = [0.0, 0.0]
        own = 1.0
        if w == "opens":
            dome = (t > T("yours-0.06")) * (1 - (t > T("got1+0.92")))
            door[1] = 1.02 * ease(t, T("opens"), T("yours+0.55"))
            own = 0.35
        if w == "look":
            dome, door, own = 1.0, [-1.40, 0.92 + 0.05 * S(t * 1.4)], 0.0
        fl3 = pulse(t - T("flash3-0.05"), ((0.0, 0.20), (0.34, 0.62), (1.45, 9.0))) if w == "follow" else 0.0
        st.cab.gauge(mph, 0.035 * S(t * 1.3) + 0.02 * S(t * 2.9), belt, 1.0 if w != "look" else 0.0, dome, fl3)
        st.cab.lamps(0.14 + 1.1 * fl3 if w == "follow" else own if w != "back" else 0.0)
        for i in (0, 1):
            st.cab.door[i].rotation_euler = (0, 0, door[i])
        to = V3((0.0, min(-g + 2.5, -3.0), 0.98))
        if w == "small":
            to = to.lerp(V3((-0.02, -0.98, 1.20)), ease(t, T("nolight+0.15"), T("nolight+1.3")))
        v = st.cab.aim(cam, to if w not in ("back", "look") else N.BACKWIN)
    else:
        st.cab.lamps(0.0), st.cab.gauge(0, 0, 0, 0, 0)
        st.car.lights(0.0 if w in STOP1 else 0.12 if w == "head" else 1.0 if w != "gas2" else 0.8, ease(t, T("slow+0.05"), T("slow+0.15")) * (1 - ease(t, T("slow+1.3"), T("slow+1.4"))) if w == "above" else 1.0 if w == "gas2" or (w == "pull" and t < T("w1+3.0")) else ease(t, T("d1"), T("d1+0.1")) * (1 - ease(t, T("d1+1.4"), T("d1+1.5"))) if w == "close" else 0.0)
        a = 0.0
        if w == "gas":
            a = 0.62 * (1 - ease(t, T("only-0.25"), T("there+0.10")))
        if w == "since":
            a = 0.66 * (1 - ease(t, t0 + 0.35, t0 + 1.75) ** 1.5)
        st.car.door.rotation_euler = (0, 0, a)
    # ---- the glow of the lamps in the haze
    for k in range(2):
        q = X @ st.truck.LAMP[k]
        r = 1.0 + 0.012 * g
        far = math.exp(-0.009 * g) if w in ("small", "there") else 1.0
        fr = (cam - q).normalized().dot((X.to_3x3() @ V3((0, 1, 0))))
        s = (0.55 * on + 2.4 * hi) * far * max(0.0, fr) ** 1.2 if there else 0.0
        st.halo[k](q + (cam - q).normalized() * 0.35, cam, r * (0.75 + 0.75 * hi), s)
        s = (1.0 * on + 2.6 * hi) * far if inside and there and w not in ("look", "follow") else 0.0
        st.glare[k](q + ((v if inside else cam) - q).normalized() * 0.35, v if inside else cam, r * (0.50 + 0.65 * hi), s)
        q = V3(((-1, 1)[k] * 0.63, 2.26, 0.66))
        fr = max(0.0, (cam - q).normalized().y)
        if w in ("head", "follow"):                             # what his lamps do to the haze ahead: it is seen through his cab
            q = X @ V3((-0.5 + 1.6 * k, 15.0, 0.9))
            st.halo[2 + k](q, cam, 4.2, 0.34)
        else:
            st.halo[2 + k](q + (cam - q).normalized() * 0.2, cam, 0.62, 0.30 * fr ** 1.5 * (not inside and w not in STOP1 + STOP2))
    st.halo[4](N.ICON + V3((-0.004, -0.012, 0.004)), cam, 0.055, 0.30 if w in ("hook", "again", "those", "icon", "small") else 0.0)
    # ---- the night
    st.sky((0.034, 0.026, 0.062), (0.009, 0.010, 0.030), 1.0)
    BI.mist((0.029, 0.022, 0.050))
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 0.42 if w not in ("opens", "pull") else 0.62, (0.62, 0.62, 1.0), 0.03
    st.sun.matrix_world = V3((0.45, 0.62, -0.62)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    for k in range(3):
        fill(st, k, (0, 0, 60), (0, 0, 0), 1, 0, (1, 1, 1))
    if inside and w not in ("look",):
        fill(st, 0, (-0.10, 1.35, 1.36), (0.0, 0.0, 1.05), 0.7, 2.6 if w in ("opens", "flood") else 1.1, (0.62, 0.58, 1.0))      # a little sky through the windshield
    if w == "opens":                                            # the moon through the side window: the seat has to be seen to be empty
        fill(st, 1, (0.02, -0.52, 1.38), (0.32, -1.08, 0.70), 0.35, 2.8 * (1 - 0.7 * ease(t, T("yours"), T("yours+0.3"))), (0.52, 0.60, 1.0))
    if w == "flood":                                            # what the ceiling throws back down
        fill(st, 1, (0.12, -0.42, 1.40), (0.05, -0.60, 0.5), 0.5, 3.4, (1.0, 0.93, 0.78))
    if w == "small" and t > T("got2+0.4"):
        fill(st, 1, (-0.20, 0.46, 1.02), (-0.16, -0.16, 1.22), 0.3, 1.5, (0.62, 0.76, 1.0)), fill(st, 2, (-0.16, -0.62, 1.40), (-0.16, 0.06, 1.20), 0.3, 1.3, (0.80, 0.88, 1.0))
    if w == "floor":
        fill(st, 1, (-0.36, 0.52, 1.00), (-0.36, 0.0, 0.95), 0.25, 0.9, (0.62, 0.76, 1.0))
    if w == "night":
        fill(st, 1, (PX - 4.6, PY - 1.8, 2.6), (PX - 1.5, PY, 1.3), 1.2, 70, (0.92, 0.86, 1.0))
    if w == "out":                                              # his cab light: one can see him drive
        st.truck.dial.energy = 6.0
    if w == "look":
        fill(st, 1, (-3.2, -2.6, 3.2), (-0.6, -1.0, 0.7), 1.6, 340, (1.0, 0.95, 0.86))
    # ---- hands on the wheel
    for h in st.me:
        h.place()
    if w in ("hook", "again", "those", "icon", "floor", "small", "back", "follow"):
        for i, a in enumerate((2.62, 0.52)):
            if i == 1 and w == "small":
                pass
            G, tan = _rim(st, a)
            hold(st.me[i], G, tan, (-1, 1)[i])
    # ---- the one in the back
    st.it.hide()
    it(st, T, t, w, X, B)
    # ---- the man
    st.man.hide()
    man(st, T, t, w, X, B, cam)


def _rim(st, a):
    """A place on the wheel's rim, and which way the rim runs there."""
    from mathutils import Vector
    M = st.cab.wheel.matrix_local
    return M @ Vector((0.180 * math.cos(a), 0.176 * math.sin(a), 0)), (M.to_3x3() @ Vector((-math.sin(a), math.cos(a), 0))).normalized()


def hold(h, G, tan, s, curl=0.80, thumb=0.35, fd=(-0.20, 0.86, 0.46), pn=(-0.62, 0.10, -0.60)):
    """A fist round the rim at G."""
    import bengal as B
    from mathutils import Vector as V3
    F = V3((fd[0] * s, fd[1], fd[2]))
    F = (F - tan * F.dot(tan)).normalized()
    n = V3((pn[0] * s, pn[1], pn[2]))
    n = (n - F * n.dot(F)).normalized()
    h.set([curl] * 4, thumb), h.place(B.grip(G - F * 0.068 - n * 0.028, F, n))


def it(st, T, t, w, X, B):
    """Where the passenger is, if anywhere."""
    from mathutils import Vector as V3
    S = math.sin
    P = st.it
    mix = lambda a, b, k: V3(a).lerp(V3(b), k)    # noqa: E731
    cam = V3((0.10, 0.30, 1.15))
    if w == "opens" and t > T("got1-0.45"):                     # up from behind the empty seat
        e, k = ease(t, T("got1-0.40"), T("got1+0.10")), ease(t, T("got1+0.10"), T("got1+0.80"))
        hd = mix((0.40, -0.86, 0.74), (0.24, -0.72, 1.23), k)
        h = B.grip(mix((0.32, -0.62, 0.86), (0.285, -0.500, 1.120), e), V3((-0.30, 0.42, 0.86)), V3((-0.25, 0.90, -0.30)))
        P.pose(hd, (-0.14, -0.12, 1.20), hd + V3((0.10, -0.14, -0.36)), (-0.2, 0.3, 1), (-0.4, 1, 0), roll=0.16 * k, hands=(h, None), curl=(0.75 - 0.42 * e, 0.3), eyes=1.1 * k)
    if w == "since":                                            # long fingers on the edge of the door
        q = st.car.door.rotation_euler.z
        if q > 0.10:
            from mathutils import Matrix
            D_ = Matrix.Translation((0.905, -0.475, 0)) @ Matrix.Rotation(q, 4, "Z")
            k = 1 - ease(q, 0.10, 0.24)
            G = D_ @ V3((-0.030 - 0.10 * k, -0.752, 0.965))
            h = B.grip(G - D_.to_3x3() @ V3((0.105, 0.012, -0.012)), D_.to_3x3() @ V3((1, -0.05, 0.05)), D_.to_3x3() @ V3((0, 1, 0)))
            P.pose((0.35, -1.05, 0.98), (1.5, -1.4, 0.9), (0.42, -1.02, 0.62), (0, 0, 1), (1, 0, 0), hands=(None, h), curl=(0.3, (0.62, 0.55, 0.52, 0.60)), eyes=0.0)
    if w == "alone":                                            # and very slowly something comes up into the window
        e = ease(t, T("alone+0.55"), T("b4+0.6"))
        tip(P, 1.42 * (1 - e), (0.0, -9, 1.2), (0, -1, 0), 1)
    if w == "ducks" and t < T("ducks+0.75"):
        e = ease(t, T("ducks-0.06"), T("ducks+0.40")) ** 1.4
        k = ease(t, T("behind-0.1"), T("behind+0.5"))           # it turns from the lights towards you
        a = 3.14159 * k                                         # its face comes round, the shoulders stay
        tip(P, 1.42 * e, V3((0.03 + 4 * S(a), -1.0 - 4 * math.cos(a), 1.2)) if k < 1 else cam, (0, -1, 0), 1 if k < 0.5 else -1)
    if w == "small" and t > T("nolight+1.2"):                   # two eyes in a black mirror, then the fingers
        o, k = ease(t, T("w2_e+0.05"), T("w2_e+0.45")), ease(t, T("got2+0.40"), T("got2+1.25"))
        c = V3((-0.16, -0.16, 1.23))
        hs = []
        for s in (-1, 1):
            a, b = c + V3((s * 0.34, -0.10, -0.12)), c + V3((s * 0.125, 0.080, -0.045))
            hs.append(B.grip(a.lerp(b, k), V3((-s * 0.72, 0.55 - 0.5 * k, 0.42)), V3((-s * 0.35, -0.90, 0.1))))
        P.pose((-0.02, -0.98, 1.20), N_mir(), (-0.01, -0.96, 0.82), (0, 0, 1), (0, 1, 0), hands=tuple(hs) if k > 0 else (None, None), curl=(0.20 + 0.45 * k, 0.20 + 0.45 * k), eyes=1.5 * o)
    if w == "flood":                                            # flat on the floor, in all that light, not breathing
        hold_ = S(t * 60) * 0.0
        P.pose((0.045, -0.555, 0.640 + hold_), (0.09, 0.34, 1.22), (0.40, -0.76, 0.63), (-1, 0.12, 0.10), (0, 0.25, 1), roll=0.30, hands=(B.grip((0.17, -0.44, 0.70), (0.25, 0.35, 0.90), (0.1, 1, -0.3)), B.grip((-0.07, -0.70, 0.545), (-0.80, 0.30, 0.10), (0, 0, -1))), curl=((0.30, 0.25, 0.32, 0.40), 0.12), eyes=0.35)
    if w in ("head", "follow"):
        up = ease(t, T("situp-0.15"), T("situp+1.35")) if w == "head" else 1 - ease(t, T("flash3+0.52"), T("flash3+0.90"))
        turn = ease(t, T("situp+1.5"), T("situp+2.0")) if w == "head" else ease(t, T("flash3-0.6"), T("flash3-0.05"))
        hd = X @ mix((-0.20, -0.62, 1.00), (-0.20, -0.62, 1.585), up)
        if up > 0.01:
            fw = X @ V3((-0.6, 6, 1.5))
            bk = X @ V3((0.1, -9, 1.5))
            sd = X @ V3((4, -0.6, 1.5))
            P.pose(hd, (fw.lerp(sd, min(1, 2 * turn)) if turn < 0.5 else sd.lerp(bk, 2 * turn - 1)), face=(0, 1, 0), roll=0.06 * up, eyes=1.6 * turn * (w == "follow"))


def tip(P, th, look_, chest, side):
    """Sitting on the back seat, tipped over sideways by th; the eyes stay where they look."""
    from mathutils import Vector as V3
    q = V3((0.03 - 0.23 * math.sin(th), -1.02, 0.47))
    hd = q + 0.77 * V3((math.sin(th), 0.0, math.cos(th)))
    P.pose(hd, V3(look_) + V3((0, 0, hd.z - 1.2)) * (th < 0.02), face=chest, roll=side * th)


def N_mir():
    import nightcar as N
    return N.MIR


def man(st, T, t, w, X, B, cam):
    import birch as BI
    from mathutils import Matrix, Vector as V3
    g, tr, rot, S = st.man, Matrix.Translation, Matrix.Rotation, math.sin
    j = BI.talk(st.W, t) if w == "says" else 0.0
    for k in g.mouth:
        k.value = j if k.name == "open" else 0.0
    if w in ("head", "follow", "out"):                          # at the wheel
        g.pose(X @ tr((-0.40, -0.22, SEAT)) @ rot(math.pi, 4, "Z"), drop=0.62, lean=-0.05, feet=((-0.12, -0.52, 0.12, 0), (0.12, -0.52, 0.12, 0)), nod=0.05 + 0.02 * S(t * 1.1), turn=0.05 * S(t * 0.7), hands=(None, None))
    if w == "run":
        k = ease(t, T("jump+0.1"), T("run+1.0"))
        g.pose(tr((PX + 1.62, PY + 2.05 + 0.25 * k, 0)) @ rot(math.pi - 0.55, 4, "Z"), nod=0.02, turn=-0.05)
    if w == "says":
        a = math.pi - 0.72
        q = ease(t, T("satup-0.25"), T("satup+0.15")) * (1 - ease(t, T("hit-0.35"), T("hit-0.05")))
        g.pose(tr((PX + 1.62, PY + 2.30, 0.004 * S(t * 1.6))) @ rot(a, 4, "Z"), nod=0.05 + 0.05 * q + 0.03 * S(t * 2.2), turn=0.55 * q, tilt=0.03)
    if w == "look":
        g.pose(tr((-1.30, -1.56, 0)) @ rot(math.pi * 0.62, 4, "Z"), lean=0.16, nod=0.30, turn=-0.10)
    if w == "floor":
        fill(st, 1, (-0.36, 0.52, 1.00), (-0.36, 0.0, 0.95), 0.25, 0.9, (0.62, 0.76, 1.0))
    if w == "night":
        k = ease(t, T("night-0.35"), T("night+0.05")) * (1 - ease(t, T("night+0.55"), T("night+0.95")))
        M = tr((PX - 1.55, PY + 0.15, 0)) @ rot(-0.50 + math.pi * 0 , 4, "Z")
        hd = M @ V3((-0.13, -0.17, 1.80))
        dn = M @ V3((-0.34, -0.06, 0.92))
        R3 = M.to_3x3()
        g.pose(M, nod=0.05 + 0.16 * k, turn=0.10, hands=(B.grip(dn.lerp(hd, k), R3 @ (V3((0.0, -0.05, -1)).lerp(V3((0.62, -0.30, 0.70)), k)), R3 @ V3((0.5 - 0.3 * k, 1.0, -0.2))), None))


SEAT = 0.66


def focus(st, f):
    from mathutils import Vector
    import nightcar as N
    w, *_ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    if w in ("hook", "again", "those", "small"):
        return 2.2 if not (w == "small" and t > T("w2_e")) else 1.5
    P = {"icon": N.ICON, "floor": (-0.36, 0.55, 0.95), "opens": (0.35, -0.75, 1.1), "since": (0.95, -1.0, 0.9), "alone": (0.02, -0.95, 1.1), "ducks": (0.02, -0.95, 1.1), "flood": (0.04, -0.55, 0.65), "says": (PX + 1.62, PY + 2.2, 1.6), "look": (0.2, -0.9, 0.7),
         "night": (PX - 1.5, PY, 1.5), "head": (0, 8.3, 1.5), "follow": (0, 8.3, 1.5), "back": N.ICON, "gas": (0, -0.5, 1), "gas2": (0, 0, 1), "run": (PX + 1.6, PY + 2, 1.5), "out": (PX, PY + 3, 1)}.get(w, (0, -1.0, 0.9))
    return max(0.15, (Vector(P) - c).length)


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = {"it": [o for o in st.it.obs if "eye" not in o.name], "me0": mesh(st.me[0].root), "me1": mesh(st.me[1].root), "wheel": [o for o in mesh(st.cab.wheel)], "cab": [o for o in st.cab.all if o.name.split(".")[0] in ("n_sback", "n_shead", "n_bench", "n_bback", "n_roof", "n_floor", "n_dashb", "n_doorr", "n_scush")],
           "truck": st.truck.all, "man": [o for o in st.man.parts() if not o.name.startswith("h_hair")], "car": st.car.all, "stop": [o for o in st.stop.all if o.name.split(".")[0] in ("n_col", "n_isl", "n_pump", "n_spole", "n_shopb")]}
    return out, ("n_rows", "n_srows", "n_h", "n_g", "h_hair")


def once(n, a, secs, g):
    b, d = (a.rsplit("+", 1) if "+" in a else (a.rsplit("-", 1)[0], "-" + a.rsplit("-", 1)[1]))
    return (n, a, f"{b}{float(d) + secs:+.3f}", g, dict(loop=False, fadein=0.002, fade=0.06))


def flash(a, g):
    """The click and the push of air of two quick flashes."""
    return once("beam_flash", a, 1.05, g)


CAB = look((-0.13, -0.20, 1.225), (-0.015, 0.50, 1.175), 27)
MIRR = look((-0.16, -0.16, 1.23), (-0.02, 0.44, 1.275), 40)
BACK = look((0.10, 0.30, 1.15), (0.02, -1.5, 1.09), 29)


EP = dict(
    slug="beams", look="beams", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True,
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="PULL OVER", b="KEEP DRIVING", wrong="a", rewind="rw1", again="b1-0.15"), dict(id="c2", title="NOW WHAT?", a="LOSE THE TRUCK", b="LET HIM CATCH UP", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("it", "cab"), ("it", "truck"), ("man", "truck"), ("man", "car"), ("truck", "stop"), ("car", "stop"), ("me0", "wheel"), ("me1", "wheel"), ("man", "stop"), ("it", "man")],
    black=[("got1+1.02", "rw1"), ("got2+1.48", "rw2")], mute=[("got1+1.20", "rw1"), ("got2+1.65", "rw2")],
    camera=[
        (0, *look((-0.13, -0.10, 1.235), (-0.01, 0.50, 1.195), 30)), ("a1+1.42", *look((-0.13, -0.13, 1.232), (-0.01, 0.50, 1.190), 30)),
        ("a1+1.42", *look((-3.6, 7.6, 0.85), (0.15, -4.0, 1.10), 31, "cut")), ("a1+3.02", *look((-3.4, 7.0, 0.85), (0.15, -4.0, 1.10), 31)),
        ("a1+3.02", *look((-0.15, -0.12, 1.235), (-0.02, 0.45, 1.265), 36, "cut")), ("a2-0.25", *look((-0.16, -0.10, 1.235), (-0.02, 0.44, 1.275), 39)),
        ("a2-0.25", *look((5.8, -13.2, 1.90), (0.9, 0.5, 2.25), 28, "cut")), ("only-0.25", *look((4.9, -9.6, 1.65), (0.6, 0.0, 1.75), 29)),
        ("only-0.25", *look((6.1, -4.3, 1.42), (0.25, -0.45, 1.02), 31, "cut")), ("later-0.45", *look((5.5, -4.0, 1.38), (0.30, -0.60, 0.98), 32)),
        ("later-0.45", *look((-2.7, 8.6, 1.55), (0.15, -12, 0.95), 30, "cut")), ("a3-0.25", *look((-2.5, 7.8, 1.50), (0.15, -12, 0.95), 31)),
        ("a3-0.25", *look((7.2, 11.0, 6.6), (-0.4, -4.2, 0.2), 33, "cut")), ("every-0.20", *look((6.4, 10.0, 6.1), (-0.4, -4.2, 0.3), 33)),
        ("every-0.20", *MIRR, "cut"), ("those+0.7", *look((-0.15, -0.17, 1.23), (-0.02, 0.44, 1.250), 36)), ("c1", *CAB), ("w1-0.12", *CAB),
        ("w1-0.12", *look((-3.6, 6.6, 1.05), (0.2, -4.5, 1.05), 29, "cut")), ("w1b-0.30", *look((-3.2, 5.8, 1.05), (0.15, -4.5, 1.05), 30)),
        ("w1b-0.30", *look((-0.15, -0.11, 1.21), (0.50, -1.15, 0.98), 24, "cut")), ("got1", *look((-0.14, -0.13, 1.21), (0.50, -1.12, 0.99), 25)), ("rw1", *look((-0.15, -0.10, 1.21), (0.47, -1.10, 1.03), 25)),
        ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"),
        ("b1-0.15", *look((-7.4, -25.0, 6.4), (0.0, -8.0, 0.7), 38, "cut")), ("seeit-0.25", *look((-6.7, -22.6, 5.8), (0.0, -7.4, 0.7), 38)),
        ("seeit-0.25", *look((-0.15, -0.12, 1.21), (0.0, 0.50, 1.10), 30, "cut")), ("red-0.10", *look((-0.09, 0.06, 1.16), (0.012, 0.566, 1.035), 36)), ("b2-0.10", *look((-0.03, 0.285, 1.085), (0.018, 0.566, 1.020), 48)), ("since-0.25", *look((-0.025, 0.295, 1.083), (0.018, 0.566, 1.020), 48)),
        ("since-0.25", *look((3.6, -3.9, 1.32), (0.95, -0.95, 0.90), 40, "cut")), ("b3-0.25", *look((3.3, -3.5, 1.28), (0.95, -0.98, 0.90), 42)),
        ("b3-0.25", *look((0.10, 0.36, 1.15), (0.02, -1.5, 1.09), 29, "cut")), ("b4-0.20", *BACK),
        ("b4-0.20", *BACK), ("c2", *look((0.10, 0.27, 1.15), (0.02, -1.5, 1.09), 30)), ("w2-0.12", *look((0.10, 0.27, 1.15), (0.02, -1.5, 1.09), 30)),
        ("w2-0.12", *look((-0.35, -0.16, 1.25), (-0.358, 0.56, 0.985), 27, "cut")), ("smaller-0.20", *look((-0.355, -0.02, 1.20), (-0.358, 0.56, 0.975), 31)),
        ("smaller-0.20", *MIRR, "cut"), ("nolight", *look((-0.16, -0.15, 1.23), (-0.02, 0.44, 1.285), 45)), ("w2_e", *look((-0.16, -0.14, 1.23), (-0.02, 0.44, 1.295), 48)), ("got2+0.6", *look((-0.16, -0.14, 1.23), (-0.02, 0.44, 1.300), 48)), ("got2+1.4", *look((-0.16, -0.17, 1.23), (-0.02, 0.44, 1.295), 40)), ("rw2", *look((-0.16, -0.17, 1.23), (-0.02, 0.44, 1.295), 40)),
        ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"),
        ("d1-0.15", *look((-3.9, 7.2, 0.95), (0.25, -5.0, 1.10), 30, "cut")), ("leaves-0.25", *look((-3.6, 6.5, 0.95), (0.2, -4.6, 1.10), 31)),
        ("leaves-0.25", *look((0.10, 0.32, 1.17), (0.02, -1.5, 1.10), 29, "cut")), ("d2-0.10", *look((0.10, 0.31, 1.18), (0.02, -1.4, 1.08), 29)), ("eleven+0.9", *look((0.09, 0.28, 1.24), (0.04, -0.62, 0.72), 30)), ("d3-0.20", *look((0.085, 0.22, 1.22), (0.045, -0.60, 0.68), 33)),
        ("d3-0.20", *look((6.3, 10.5, 1.55), (-1.9, -3.0, 1.35), 27, "cut")), ("jump-0.15", *look((5.9, 9.9, 1.55), (-1.9, -3.0, 1.35), 27)),
        ("jump-0.15", *look((-1.30, 0.30, 1.50), (PX + 1.0, PY + 2.4, 1.30), 26, "cut")), ("jump+0.45", *look((-1.36, -0.55, 1.62), (PX + 1.4, PY + 2.4, 1.35), 26)), ("run+0.2", *look((-1.45, -1.70, 1.55), (PX + 1.5, PY + 2.4, 1.45), 26)), ("run+0.8", *look((-1.80, -2.65, 1.64), (PX + 1.6, PY + 2.35, 1.50), 27)), ("t1-0.30", *look((-2.35, -3.10, 1.60), (PX + 1.62, PY + 2.3, 1.55), 28)),
        ("t1-0.30", *look((PX + 2.62, PY + 3.62, 1.64), (PX + 1.62, PY + 2.30, 1.60), 42, "cut")), ("d4-0.30", *look((PX + 2.54, PY + 3.50, 1.64), (PX + 1.62, PY + 2.30, 1.61), 44)),
        ("d4-0.30", *look((-1.90, -0.98, 1.32), (0.20, -0.90, 0.78), 29, "cut")), ("empty-0.05", *look((-1.72, -0.95, 1.27), (0.22, -0.90, 0.74), 29)), ("d5-0.30", *look((-1.62, -0.94, 1.24), (0.25, -0.90, 0.72), 29)),
        ("d5-0.30", *look((PX - 3.0, PY - 2.75, 1.62), (PX - 1.25, PY + 0.4, 1.36), 33, "cut")), ("pullsout-0.25", *look((PX - 2.9, PY - 2.6, 1.62), (PX - 1.25, PY + 0.4, 1.38), 34)),
        ("pullsout-0.25", *look((PX + 2.0, PY - 6.6, 1.75), (PX - 0.2, PY + 2.0, 1.15), 30, "cut")), ("d6-0.15", *look((PX + 1.8, PY - 5.6, 1.72), (PX - 1.6, PY + 6.0, 1.20), 31)),
        ("d6-0.15", *look((0.55, 2.6, 1.95), (-0.12, 8.3, 1.52), 44, "cut")), ("situp-0.2", *look((0.36, 4.5, 1.84), (-0.20, 8.3, 1.55), 50)), ("d7-0.25", *look((0.12, 5.6, 1.77), (-0.23, 8.3, 1.56), 52)),
        ("d7-0.25", *look((-0.20, -0.16, 1.24), (-0.02, 0.55, 1.09), 28, "cut")), ("follow-0.25", *look((-0.16, -0.06, 1.21), (0.0, 0.56, 1.06), 31)),
        ("follow-0.25", *look((-0.22, -0.05, 1.26), (-0.12, 9.0, 1.26), 36, "cut")), ("flash3-0.1", *look((-0.20, 0.05, 1.27), (-0.16, 9.0, 1.42), 56)), ("end", *look((-0.20, 0.10, 1.27), (-0.18, 9.0, 1.45), 66)),
    ],
    mix=[
        ("cabin_road", 0, "a1+1.42", 0.50, dict(fade=0.04, fadein=0.02)), flash("0+0.0", 0.95), ("truck_rumble", "a1+1.42", "a1+3.02", 0.55, dict(fade=0.04, fadein=0.04)), ("corn_night", "a1+1.42", "a1+3.02", 0.30, dict(fade=0.04, fadein=0.04)),
        ("cabin_road", "a1+3.02", "a2-0.25", 0.48, dict(fade=0.04, fadein=0.04, start=4.0)), flash("a1+3.52", 0.85), flash("again-0.04", 0.95),
        ("corn_night", "a2-0.25", "later-0.45", 0.62, dict(fade=0.05, fadein=0.05)), ("shop_hum", "a2-0.25", "later-0.45", 0.24, dict(fade=0.05, fadein=0.05)), once("latch_shut", "there-0.02", 1.0, 0.42),
        ("corn_night", "later-0.45", "a3-0.25", 0.50, dict(fade=0.05, fadein=0.05, start=3.0)), ("truck_rumble", "later+0.90", "a3-0.25", 0.34, dict(fade=0.05, fadein=1.2)),
        ("truck_rumble", "a3-0.25", "slow+0.15", 0.50, dict(fade=0.25, fadein=0.05)), ("truck_rumble", "slow+0.05", "speed+0.25", 0.42, dict(fade=0.3, fadein=0.25, rate=0.80)), ("truck_rumble", "speed+0.05", "every-0.20", 0.58, dict(fade=0.05, fadein=0.4, rate=1.18)), ("corn_night", "a3-0.25", "every-0.20", 0.28, dict(fade=0.05)),
        ("cabin_road", "every-0.20", "w1-0.12", 0.46, dict(fade=0.05, fadein=0.05, start=2.0)), flash("those-0.04", 0.85), flash("those+0.62", 0.95),
        ("gravel_stop", "w1+0.10", "w1+2.6", 0.75, dict(loop=False, fade=0.1)), ("truck_rumble", "w1-0.12", "goout+0.12", 0.55, dict(fade=0.35, fadein=0.05, rate=0.86)), ("gravel_stop", "does-0.75", "does+1.6", 0.55, dict(loop=False, fade=0.1, rate=0.86)), once("lock_snap", "goout-0.02", 0.9, 0.80),
        ("corn_night", "w1+0.3", "got1+0.9", 0.62, dict(fade=0.03, fadein=1.2)), once("latch_open", "opens-0.02", 1.0, 1.15), ("wool_coat", "got1-0.42", "got1+0.6", 0.50, dict(loop=False, fadein=0.05, fade=0.2)), ("breath_cold", "got1+0.05", "got1+1.1", 0.75, dict(loop=False, fadein=0.05, fade=0.2)), once("lights_out", "got1+0.92", 1.2, 1.10),
        ("truck_rumble", "b1-0.15", "seeit-0.25", 0.50, dict(fade=0.05, fadein=0.05)), ("corn_night", "b1-0.15", "seeit-0.25", 0.40, dict(fade=0.05, fadein=0.05)), ("cabin_road", "seeit-0.25", "since-0.25", 0.40, dict(fade=0.05, fadein=0.05, start=1.0)), once("belt_chime", "red-0.12", 2.3, 0.80),
        ("corn_night", "since-0.25", "b3-0.25", 0.55, dict(fade=0.05, fadein=0.05, start=2.0)), ("shop_hum", "since-0.25", "b3-0.25", 0.26, dict(fade=0.05, fadein=0.05)), once("latch_shut", "since+1.385", 0.5, 1.10),
        ("cabin_road", "b3-0.25", "w2-0.12", 0.36, dict(fade=0.05, fadein=0.05, start=5.0)), ("truck_rumble", "b3-0.25", "w2-0.12", 0.20, dict(fade=0.05, fadein=0.05)), flash("flash2+0.02", 1.0), ("wool_coat", "ducks-0.05", "ducks+0.7", 0.80, dict(loop=False, fadein=0.02, fade=0.2, rate=1.15)), once("lock_snap", "ducks+0.76", 0.5, 0.45),
        ("floor_it", "w2+0.02", "w2+3.2", 0.85, dict(loop=False, fade=0.4)), ("cabin_road", "w2-0.12", "nolight-0.10", 0.56, dict(fade=0.4, fadein=0.05, rate=1.16)), ("cabin_road", "nolight-0.30", "got2+1.3", 0.34, dict(fade=0.05, fadein=0.3, rate=1.10)),
        ("breath_in", "got2-0.10", "got2+1.3", 0.70, dict(loop=False, fadein=0.10, fade=0.1)), once("lights_out", "got2+1.36", 1.2, 1.15),
        ("cabin_road", "d1-0.15", "d2+0.2", 0.18, dict(fade=0.5, fadein=0.05)), ("truck_rumble", "d1-0.15", "leaves-0.25", 0.62, dict(fade=0.05, fadein=2.2)), once("beam_flash", "leaves-0.42", 0.16, 1.10), ("truck_rumble", "leaves-0.25", "d3-0.20", 0.40, dict(fade=0.05, fadein=0.05, start=2.0)), ("cabin_road", "leaves-0.25", "d3-0.20", 0.30, dict(fade=0.05, fadein=0.05)),
        ("corn_night", "d3-0.20", "d4-0.30", 0.42, dict(fade=0.05, fadein=0.05)), ("truck_rumble", "d3-0.20", "t1-0.30", 0.55, dict(fade=0.05, fadein=0.05, rate=0.90)), ("gravel_stop", "d3-0.10", "jump-0.15", 0.50, dict(loop=False, fade=0.1, fadein=0.05)), once("latch_open", "jump-0.14", 0.9, 0.95),
        ("gravel_walk", "jump+0.30", "t1-0.25", 0.95, dict(fade=0.08, fadein=0.03, rate=1.55)), ("truck_rumble", "t1-0.30", "d4-0.30", 0.26, dict(fade=0.05, fadein=0.05, rate=0.84)),
        ("corn_night", "d4-0.30", "d6-0.15", 0.55, dict(fade=0.05, fadein=0.05, start=1.5)), ("shop_hum", "d4-0.30", "d5-0.30", 0.22, dict(fade=0.05, fadein=0.05)), ("truck_rumble", "climbs+0.20", "pullsout-0.10", 0.45, dict(fade=0.2, fadein=0.25, rate=0.84)), ("truck_rumble", "pullsout-0.25", "d6-0.15", 0.85, dict(fade=0.05, fadein=0.15, rate=1.08)), ("gravel_walk", "pullsout-0.10", "d6-0.15", 0.45, dict(fade=0.1, rate=1.7)),
        ("truck_rumble", "d6-0.15", "d7-0.25", 0.55, dict(fade=0.05, fadein=0.05, start=3.0)), ("wool_coat", "situp-0.10", "situp+1.3", 0.62, dict(loop=False, fadein=0.05, fade=0.3)),
        once("latch_shut", "d7-0.18", 1.0, 0.95), ("corn_night", "d7-0.25", "follow-0.25", 0.22, dict(fade=0.05, fadein=0.05)), ("cabin_road", "follow-0.25", "end", 0.48, dict(fade=0.02, fadein=0.05)), flash("flash3-0.05", 0.95), once("beam_flash", "flash3+1.40", 0.16, 1.0),
    ],
    sound=dict(drone=[(0, 0.8), ("a1+1.42", 0.6), ("a2", 0.35), ("only", 0.5), ("later", 0.7), ("there", 0.6), ("a3", 0.6), ("those", 0.9), ("c1", 0.9), ("w1", 0.5), ("goout", 0.9), ("w1b", 0.5), ("yours", 0.9), ("got1", 1.5), ("got1+0.92", 1.9), ("rw1", 0.1), ("b1", 0.5), ("seeit", 0.5), ("red", 0.8), ("since", 1.0), ("b3", 0.35), ("alone", 0.6),
                      ("b4", 1.3), ("ducks", 1.5), ("c2", 0.9), ("w2", 0.5), ("smaller2", 0.4), ("nolight", 0.25), ("w2_e", 0.7), ("got2", 1.7), ("got2+1.36", 1.9), ("rw2", 0.1), ("d1", 0.5), ("leaves", 0.6), ("d2", 0.7), ("moves", 1.6), ("d3", 0.4), ("t1", 0.15), ("d4", 0.4), ("empty", 0.5), ("d5", 0.10), ("d6", 0.4), ("situp", 1.6), ("d7", 0.5), ("follow", 0.6), ("flash3", 1.2), ("end", 0.8)],
               booms=[("goout-0.02", 0.40), ("yours-0.06", 0.55), ("since+1.50", 0.40), ("flash2+0.30", 0.62), ("nolight-0.12", 0.36), ("w2_e+0.10", 0.50), ("moves-0.45", 0.62), ("situp+0.10", 0.55), ("flash3+0.29", 0.36)],
               heart=[("c1", "c1_e"), ("c2", "c2_e"), ("nolight", "got2"), ("d2", "d3-0.3")], sting=[]),
    say=[
        dict(id="a1", text="That truck has been on your tail for twelve miles. And he just flashed his lights. Again.", pre=0.45, post=0.5, marks={"truck": "truck", "twelve": "twelve", "flash1": "flashed", "again": "again"}),
        dict(id="a2", text="You stopped for gas, at the last station before the cornfields. You were the only car there. Two minutes later... there he was.", post=0.55, marks={"stopped": "stopped", "station": "station", "corn": "cornfields", "only": "only", "later": "later", "there": "there"}),
        dict(id="a3", text="You slow down, he slows down. You speed up, he speeds up. And every few miles... those lights.", post=0.6, marks={"slow": "slow", "speed": "speed", "every": "every", "those": "those"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You pull over. So does he. And then... his lights go out.", post=0.7, marks={"pull": "pull", "does": "does", "goout": "out"}),
        dict(id="w1b", text="In the dark, a car door opens. Not his. Yours.", post=0.5, marks={"dark": "dark", "opens": "opens", "nothis": "not", "yours": "yours"}),
        dict(id="got1", hold=1.5),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you keep driving. And that's when you see it. A little red light on the dashboard.", pre=1.7, post=0.45, marks={"keep": "keep", "seeit": "see", "red": "red", "dash": "dashboard"}),
        dict(id="b2", text="Rear seat belt. It's been on since the gas station.", post=0.55, marks={"rear": "rear", "since": "since"}),
        dict(id="b3", text="But you're alone in this car.", post=0.8, marks={"alone": "alone"}),
        dict(id="b4", text="He flashes again. And behind you... something ducks.", post=1.1, marks={"flash2": "flashes", "behind": "behind", "ducks": "ducks"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You floor it. His lights get smaller. And smaller. And now... there's no light at all.", post=0.6, marks={"floor": "floor", "smaller": "smaller", "smaller2": "smaller@2", "nolight": "no"}),
        dict(id="got2", hold=2.6),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you slow down. He pulls up close behind you. And this time, he leaves them on.", pre=1.7, post=0.5, marks={"slow2": "slow", "pulls": "pulls", "leaves": "leaves"}),
        dict(id="d2", text="Eleven miles. And nothing behind you moves.", post=0.7, marks={"eleven": "eleven", "moves": "moves"}),
        dict(id="d3", text="You see a gas station. You jump out, and you run.", post=0.5, marks={"gas2": "gas", "jump": "jump", "run": "run"}),
        dict(id="t1", text="Every time it sat up... I hit the lights.", voice="trucker", post=0.8, marks={"satup": "sat", "hit": "hit"}),
        dict(id="d4", text="You both look in the back. It's empty.", post=0.9, marks={"both": "both", "empty": "empty"}),
        dict(id="d5", text="So he says good night, climbs back in his truck, and pulls out.", post=0.5, marks={"night": "night", "climbs": "climbs", "pullsout": "pulls"}),
        dict(id="d6", text="And right behind his head... something sits up.", post=1.1, marks={"head": "head", "situp": "sits"}),
        dict(id="d7", text="So you get back in your car. You follow him. And you flash your lights.", post=1.6, marks={"back": "back", "follow": "follow", "flash3": "flash"}),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

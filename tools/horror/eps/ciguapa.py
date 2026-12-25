"""Nightmare Minutes EP33, decision: The Footprints Lead Away (La Ciguapa, Dominican Republic). No gore; nobody is hurt on screen.
Dominican folklore: a small brown woman of the mountains, hair down to the ground, feet that point backwards, so whoever follows her tracks goes the
wrong way. The house, the dog, the fork in the path and the cousin are ours. Fair clues: toes away from the door = she walked in; toes toward you on
the left path = she went down there; toes away on the right = she came from there."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

RX, PX, CX = 40.0, 90.0, 150.0


def look(p, q, ln, *cut, turns=0):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 * turns, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(t, *keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = (t - a) / (b - a)
            return x + (y - x) * u * u * (3 - 2 * u)
    return keys[-1][1]


SHOTS = (("0", "a2-0.30", "hook"), ("a2-0.30", "rain-0.45", "wide"), ("rain-0.45", "dog-0.50", "drip"), ("dog-0.50", "a3-0.25", "dog"), ("a3-0.25", "bare-0.70", "door"), ("bare-0.70", "steps-0.65", "print"),
         ("steps-0.65", "trees-0.75", "steps"), ("trees-0.75", "a4-0.25", "off"), ("a4-0.25", "w1-0.10", "ask1"), ("w1-0.10", "heels-0.75", "room"), ("heels-0.75", "w1b-0.25", "heels"), ("w1b-0.25", "rw1", "eyes"),
         ("rw1", "who-0.60", "ask1"), ("who-0.60", "hair-0.30", "her"), ("hair-0.30", "feet-0.45", "hair"), ("feet-0.45", "b2-0.30", "feet"), ("b2-0.30", "b3-0.30", "appear"), ("b3-0.30", "splits-0.55", "run"),
         ("splits-0.55", "left-0.45", "fork"), ("left-0.45", "right-0.45", "lprint"), ("right-0.45", "b3_e+0.25", "rprint"), ("b3_e+0.25", "w2-0.10", "ask2"), ("w2-0.10", "w2b-0.15", "vines"), ("w2b-0.15", "rw2", "above"),
         ("rw2", "run2-0.45", "ask2"), ("run2-0.45", "d2-0.35", "down"), ("d2-0.35", "pair-0.45", "morn"), ("pair-0.45", "end+9", "last"))
YARD = ("hook", "wide", "drip", "dog", "door", "print", "steps", "off", "ask1", "her", "hair", "feet", "appear")
#          sky low, sky high, strength, mist, moon power, moon colour, moon direction, exposure
NIGHT = ((0.016, 0.066, 0.060), (0.003, 0.012, 0.022), 1.0, (0.013, 0.050, 0.046), 0.6, (0.55, 0.86, 1.0), (-0.62, -0.42, -0.42), 0.75)
DAWN = ((0.95, 0.62, 0.36), (0.20, 0.36, 0.52), 0.60, (0.50, 0.40, 0.29), 3.2, (1.0, 0.74, 0.46), (-0.80, 0.34, -0.36), 0.0)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import campo as K
    import nstage
    import timber as TI
    import wolf as WF
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 400
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = K.mats()
    P = K.Plants(m, random.Random(1))
    st.way = K.trail(K.WAY, 16, 0.075, 1, "bare", None, seed=3)      # from the steps to the trees, toes to the trees
    st.house = K.House(m, "gran", (0, 0, 0), "teal", "coral", 3, True, sc)
    st.mud = K.Mud("yard_mud", m, *K.YARD, st.way, seed=3)
    K.yard(m, random.Random(3), P, sc, 0.0, "yard")
    st.cous = K.House(m, "cous", (CX, 0, 0), "mango", "sky", 8, True, sc)
    x0, x1, y0, y1 = K.YARD
    away = [(CX + x, y) for x, y in ((0.10, -2.55), (0.18, -4.2), (0.36, -5.8), (0.75, -7.4), (1.10, -9.0))]
    p2 = (K.trail([(CX - 0.42, -9.1), (CX - 0.46, -6.0), (CX - 0.22, -2.6)], 12, 0.095, 1, "boot", None, seed=6)
          + K.trail([(CX - 1.02, -9.1), (CX - 1.00, -6.0), (CX - 0.74, -2.6)], 30, 0.062, 1, "paw", None, seed=7, jitter=0.12) + K.trail(away, 16, 0.075, 1, "bare", None, seed=3))
    st.mud2 = K.Mud("cous_mud", m, CX + x0, CX + x1, y0, y1, p2, seed=9)
    K.yard(m, random.Random(8), P, sc, CX, "cous")
    st.path = K.Path(m, random.Random(5), P)
    st.hills = [K.hills(m, 0.0, seed=2, name="hills0"), K.hills(m, CX, seed=5, name="hills1"), K.hills(m, PX, seed=8, name="hills2"), K.hills(m, 0.0, 44, 11, "hills3", -1), K.hills(m, CX, 44, 7, "hills4", -1)]
    # mud on the steps and the porch
    st.stains = []
    for k, (x, y, z, s) in enumerate(((0.075, -2.10, K.F - 0.2725, 1), (-0.075, -1.80, K.F - 0.1325, -1), (0.080, -1.32, K.F, 1), (-0.070, -0.82, K.F, -1), (0.075, -0.32, K.F, 1))):
        for h in (0, CX):
            o = K.stain("step_print", m, "bare", s, 3 + k)
            o.location, o.rotation_euler = (h - x, y, z + 0.001), (0, 0, math.pi + 0.10 * s)
            st.stains.append((k, h, o))
    K.room(m, random.Random(4), sc)
    st.her = K.Ciguapa(m)
    st.dog = WF.Wolf(sc, fur=17000, seed=5, coat=((0.120, 0.080, 0.045), (0.27, 0.185, 0.105), (0.46, 0.36, 0.23)), hair=0.30)
    st.torch = K.torch(sc)
    em, _ = K.V.emit("c_glow", (1.0, 0.55, 0.20), 0.95)
    st.glow = K.V.box("c_glowb", (CX, 2.3, K.F + 1.2), (1.56, 0.02, 2.36), em, 0)
    st.drops = K.E.Specks("c_drops", 60, m["water"], 0.0042, 5, 2.6)
    st.mist = TI.Mist(random.Random(2), [(-3.0, 3.6, 7, 2.4, 0.05), (4.0, 7.0, 9, 3.4, 0.06), (-2.0, 14.0, 14, 5.5, 0.07), (0.0, 26.0, 26, 9.0, 0.08), (1.0, -10.8, 5, 1.6, 0.05), (-2.0, -15.0, 9, 3.4, 0.07), (0.0, -24.0, 16, 6.0, 0.08),
                                             (PX - 1.5, 8.0, 5, 2.2, 0.05), (PX + 2.0, 12.0, 7, 3.4, 0.07), (PX, 20.0, 12, 6.0, 0.08),
                                             (CX - 3.0, 3.6, 7, 2.4, 0.05), (CX + 4.0, 7.0, 9, 3.4, 0.06), (CX, 16.0, 16, 6.0, 0.08), (CX, 28.0, 26, 9.0, 0.08)])
    st.area = [_lamp(sc, f"fill{k}") for k in range(4)]
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 16
    return sc


def _lamp(sc, name):
    import bpy
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    o.visible_camera = o.visible_glossy = False
    sc.collection.objects.link(o)
    return o


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


LAMP, TEAL, WARM = (1.0, 0.56, 0.20), (0.45, 0.85, 1.0), (1.0, 0.80, 0.58)


def steps(st, u, z=0.0):
    """She walks from the trees to the door in her own prints. u counts steps. Returns (body matrix, feet)."""
    from mathutils import Matrix
    W = st.way[::-1]
    n = len(W)
    u = min(n - 1.001, max(1.0, u))
    j = int(u)
    v = u - j
    e = v * v * (3 - 2 * v)
    a, b, c = W[j - 1], W[j], W[min(n - 1, j + 1)]              # a lifts off and lands on c, b stands
    mov = [a[i] + (c[i] - a[i]) * e for i in range(3)]
    tr, rot = Matrix.Translation, Matrix.Rotation
    lift = 0.060 * math.sin(math.pi * v)
    up = tr((mov[0], mov[1], z + lift - 0.012)) @ rot(-mov[2], 4, "Z") @ rot(0.34 * math.sin(math.pi * v) * (1 - 0.4 * v), 4, "X")
    dn = tr((b[0], b[1], z - 0.012)) @ rot(-b[2], 4, "Z")
    x, y, h = (mov[0] + b[0]) / 2, (mov[1] + b[1]) / 2, (mov[2] + b[2]) / 2
    ft = {a[3]: up, b[3]: dn}
    M = tr((x, y, z + 0.010 * abs(math.sin(math.pi * v)))) @ rot(-h, 4, "Z")
    return M, (ft[-1], ft[1])


def animate(st, f):
    import birch as BI
    import campo as K
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    cam, CM = f["cam"].translation, f["cam"]
    day = w in ("morn", "last")
    lo, hi, k, mi, se, scol, sdir, ex = DAWN if day else NIGHT
    inside = w in ("room", "heels", "eyes")
    st.sky(lo, hi, k * (0.10 if inside else 1.0)), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se * (0 if inside else 0.15 if w == "drip" else 1), scol, 0.03
    st.sun.matrix_world = V3(sdir).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    st.mist.set(t, cam, tuple(min(1.0, a * 1.5) for a in mi), 0.0 if inside else 1.0 if day else 4.0)
    for a in st.area:
        a.data.energy = 0
    st.torch(CM, 0.0)
    st.her.hide(), st.her.dressed("none")
    st.dog.pose(0, -400, 0, gait="stand", t=0.0, eyes=0.0)
    st.drops.set(None)
    st.glow.hide_render = w != "down"
    n = len(st.way)
    # prints: all there, unless we watch them come
    seen = lambda i: 1.0    # noqa: E731
    if w in ("her", "hair"):
        seen = lambda i: 0.0    # noqa: E731
    if w == "feet":
        u = steps_at(T, t)
        seen = lambda i: 1.0 if (n - 1 - i) <= int(u) - 2 + 0 else ease(u - (n - 1 - i), 0.0, 0.10) if (n - 1 - i) <= int(u) else 0.0    # noqa: E731
    if w == "appear":
        a, b = T("when-0.05"), T("door2+0.30")
        seen = lambda i: ease(t, a + (b - a) * (n - 1 - i) / (n - 1) - 0.02, a + (b - a) * (n - 1 - i) / (n - 1) + 0.09)    # noqa: E731
    st.mud.set(seen) if w in YARD else None
    st.mud2.set((lambda i: 0.0) if w == "down" else None) if w in ("down", "morn", "last") else None
    porch = w not in ("her", "hair", "feet")
    if w == "appear":
        a = T("door2+0.36")
        for k_, h, o in st.stains:
            o.hide_render = t < a + 0.17 * k_
    else:
        for k_, h, o in st.stains:
            o.hide_render = not porch or w == "down"
    st.house.swing(lerp(t, (T("went-0.15"), 0.16), (T("went+0.9"), 1.02)) if w == "appear" else 0.16 if w in ("her", "hair", "feet") else 1.02 + 0.012 * S(0.9 * t))
    st.cous.swing(1.25 if w == "down" else 1.02 + 0.012 * S(0.9 * t))
    st.house.rock(0.035 * S(1.9 * t)), st.cous.rock(0.0)
    st.house.light_up(t, 26.0 if w in YARD else 0.0), st.cous.light_up(t, 26.0 if w == "down" else 0.0)
    walk = lambda x, y, h, **kw: st.dog.pose(x, y, h, t=t, eyes=kw.pop("eyes", 0.0), s=0.54, **kw)    # noqa: E731
    if w in YARD and w not in ("her", "hair"):                    # what the lamp gives the wet ground
        fill(st, 3, (0.55, -1.95, 2.45), (0.15, -4.6, 0.0), 0.30, 66 if w != "feet" else 34, (1.0, 0.62, 0.28))
    if w == "hook":
        fill(st, 0, (-2.6, -6.5, 1.1), (0.1, -4.5, 0.0), 0.6, 45, TEAL)
    elif w == "wide":
        fill(st, 0, (-5.0, -9.0, 5.0), (0, -1.0, 0.5), 3.0, 170, TEAL)
    elif w == "drip":
        q = [((-0.4 + 0.19 * i) * 1.0 + 0.72 - 0.35, -2.03, 2.57 - 4.9 * (((t * 0.9 + 0.37 * i) % 1.0) ** 2) * 0.55) for i in range(8)]
        st.drops.set([V3(p) for p in q] + [V3((0, -400, 0))] * 52)
        fill(st, 0, (-1.4, -3.4, 2.6), (0.7, -1.2, 2.0), 0.8, 16, TEAL)
    elif w == "dog":
        back = 0.36 * ease(t, T("porch-0.6"), T("porch+0.5"))
        walk(-0.62, -4.95 - back, 180 + 8, dist=-back, gait="walk" if 0.01 < back < 0.35 else "stand", low=0.55, crouch=0.03, look=(4 * S(0.8 * t), -6))
        fill(st, 0, (-2.8, -6.6, 1.6), (-0.4, -5.0, 0.3), 0.8, 34, TEAL)
        fill(st, 1, (1.6, -3.4, 1.9), (-0.5, -5.1, 0.3), 0.5, 34, LAMP)
    elif w == "door":
        fill(st, 0, (-1.6, -4.2, 2.0), (0, 0, 1.2), 0.8, 22, TEAL)
    elif w in ("print", "steps"):
        fill(st, 0, (-1.7, -4.2, 0.60), (0.1, -3.2, 0.0), 0.35, 20, TEAL)
    elif w == "off":
        fill(st, 0, (-2.6, -7.8, 1.5), (0.5, -6.6, 0.0), 0.8, 80, TEAL)
    elif w == "ask1":
        fill(st, 0, (-2.4, -5.6, 1.9), (0, -2.4, 0.3), 0.7, 34, TEAL)
    elif inside:
        M = tr((RX + 0.72, 1.72, 0)) @ rot(-0.30, 4, "Z")
        st.her.dressed("cover")
        op = ease(t, T("blinks-0.05"), T("blinks+0.10")) * (1 - lerp(t, (T("blinks+0.42"), 0), (T("blinks+0.49"), 1), (T("blinks+0.60"), 0))) if w == "eyes" else 0.0
        st.her.pose(M, nod=0.0)
        st.her.look(0, 0, op)
        st.her.part(ease(t, T("blinks-0.42"), T("blinks+0.22")) if w == "eyes" else 0.0)
        off = 1.0 if t < T("got1+0.55") else 0.35 if t < T("got1+0.65") else 1.0 if t < T("got1+1.05") else 0.25 if t < T("got1+1.12") else 0.9
        aim = (0.0, 0.0, -1.0)
        if w == "room":                                         # the light finds her
            a = ease(t, T("corner-0.55"), T("corner+0.25"))
            aim = (-0.42 * (1 - a), 0.05 * (1 - a), -1.0)
        st.torch(CM, dict(room=150.0, heels=55.0, eyes=26.0)[w] * off, aim, (0.10, -0.10, 0.0) if w != "eyes" else (0.035, 0.03, 0.0), 46 if w == "room" else 52)
        fill(st, 0, (RX - 1.0, -1.6, 2.3), (RX + 0.3, 1.8, 0.8), 1.2, 3.0, TEAL)
    elif w in ("her", "hair"):
        u = 1.2 + 1.25 * (t - T("who-0.60")) if w == "her" else 6.2 + 0.9 * (t - T("hair-0.30"))
        M, ft = steps(st, u)
        st.her.dressed("mane")
        st.her.pose(M, feet=ft, nod=0.05, turn=0.05 * S(1.2 * t))
        st.her.look(0, -4, 0.74)
        y = M.translation.y
        fill(st, 0, (-1.9, y + 2.4, 1.9), (M.translation.x, y, 1.0), 0.6, 60, (0.70, 0.90, 1.0))
        fill(st, 1, (2.3, y - 1.2, 2.7), (M.translation.x, y, 1.1), 0.5, 34, (0.62, 0.92, 1.0))
    elif w == "feet":
        M, ft = steps(st, steps_at(T, t))
        st.her.dressed("mane")
        st.her.pose(M, feet=ft)
        y = M.translation.y
        fill(st, 0, (2.6, y + 1.1, 1.0), (M.translation.x, y, 0.1), 0.5, 22, (0.70, 0.92, 1.0))
        fill(st, 1, (-1.6, y - 1.3, 1.2), (M.translation.x, y, 0.1), 0.4, 24, TEAL)
    elif w == "appear":
        fill(st, 0, (-3.2, -7.4, 1.4), (0.3, -5.5, 0.0), 0.7, 60, TEAL)
    elif w == "run":
        y = cam.y
        walk(PX + 0.32, y + 2.1 + 0.10 * S(2.1 * t), 180, dist=y, gait="run")
        st.torch(CM, 120.0, (0, -0.12, -1), (0.1, -0.1, 0), 56)
        fill(st, 0, (PX - 2.0, y + 1, 3.0), (PX, y + 4, 0), 1.4, 40, TEAL)
    elif w in ("fork", "ask2", "lprint", "rprint"):
        if w in ("fork", "ask2"):
            u = t if t < T("rw2") else T("c2") + max(0.0, t - T("d1-0.15"))
            if w == "fork":
                walk(PX + 0.32, 0.55, 180, gait="stand", look=(10 * S(1.4 * t), -4), low=0.3)
            st.torch(CM, 120.0, (0, 0.15, -1), (0.12, -0.10, 0), 74)
            fill(st, 0, (PX - 2.4, 1.2, 3.2), (PX, 3.0, 0), 0.9, 46, TEAL)
        else:                                                   # low light from the outer side: every toe has a shadow
            sd = -1 if w == "lprint" else 1
            fill(st, 0, (PX + sd * 2.1, 2.5, 0.85), (PX + sd * 0.55, 2.9, 0.0), 0.35, 26, (1.0, 0.86, 0.68))
            fill(st, 1, (PX + sd * 0.4, 0.6, 2.4), (PX + sd * 0.6, 3.2, 0.0), 0.8, 26, TEAL)
    elif w in ("vines", "above"):
        q = PX + float(K.arm(-1, 4.6))
        st.her.dressed("fall")
        M = Matrix(((1, 0, 0, q), (0, 0, -1, 5.76), (0, 1, 0, K.BOUGH + 0.205), (0, 0, 0, 1)))
        hands = [K.B.grip(V3((q + s * 0.110, 4.80, K.BOUGH + 0.035)), V3((-s * 0.35, 0.1, -1)), V3((-s, 0, -0.2))) for s in (-1, 1)]
        st.her.pose(M, hands=hands, hint=(0.9, 0.3, 0.3))
        st.her.look(0, -4, 1.0 - 0.96 * lerp(t, (T("got2+0.55"), 0), (T("got2+0.62"), 1), (T("got2+0.74"), 0)))
        off = 1.0 if t < T("got2+1.0") else 0.3 if t < T("got2+1.08") else 1.0
        st.torch(CM, (80.0 if w == "vines" else 24.0) * off, (0, 0, -1), (0.06, -0.05, 0), 64)
        fill(st, 0, (q - 1.5, 6.4, 1.2), (q, 4.4, 2.2), 0.5, 16, TEAL)
    elif w == "down":
        y = cam.y
        walk(CX + 0.46, y + 2.2, 182, dist=y, gait="run")
        st.torch(CM, 60.0, (0, -0.10, -1), (0.1, -0.1, 0), 56)
        fill(st, 0, (CX, 1.6, 1.9), (CX, -4.0, 0.2), 0.9, 120, LAMP)
        fill(st, 1, (CX - 4.0, y, 3.4), (CX, y + 4, 0.5), 1.6, 60, TEAL)
    elif day:
        fill(st, 0, (CX - 3.4, -7.0, 2.6), (CX, -4.0, 0.6), 1.6, 60, WARM)
        fill(st, 1, (CX + 2.5, -8.5, 3.0), (CX, 0, 1.4), 2.4, 160, (1.0, 0.88, 0.74))


def steps_at(T, t):
    """How far she has come in the close shot of her feet."""
    return 7.35 + 1.05 * (t - T("feet-0.45"))


def focus(st, f):
    from mathutils import Vector
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    c = f["cam"].translation
    P = {"hook": (0.05, -4.0, 0.0), "wide": (0, -1.5, 1.2), "drip": (0.72, -1.02, 2.1), "dog": (-0.45, -5.2, 0.4), "door": (0, 0, 1.4), "print": (st.way[2][0], st.way[2][1], 0), "steps": (0, -1.9, 0.25), "off": (0.35, -6.0, 0),
         "ask1": (0, -2.0, 0.6), "room": (RX + 0.72, 1.72, 1.2), "heels": (RX + 0.72, 1.62, 0.05), "eyes": (RX + 0.72, 1.62, 1.46), "her": (0.9, -8.6, 1.0), "hair": (0.5, -6.6, 1.0), "feet": (0.30, c.y + 0.05, 0.10), "appear": (0.1, -4.6, 0.0),
         "run": (PX, c.y + 3.2, 0.4), "fork": (PX, 2.6, 0.1), "ask2": (PX, 2.1, 0.0), "lprint": (st.path.left[2][0], st.path.left[2][1], 0), "rprint": (st.path.right[2][0], st.path.right[2][1], 0),
         "vines": (PX - 0.66, 4.2, 1.5), "above": (PX + AX, 4.29, 2.86), "down": (CX, c.y + 4.0, 0.8), "morn": (CX - 0.4, -4.4, 0.0), "last": (CX + 0.05, -4.0, 0.0)}[w]
    return max(0.15, (Vector(P) - c).length)


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    hair = {o.name for o in st.her.mane + st.her.veil + st.her.fall}
    return dict(her=[o for o in st.her.parts() if o.name not in hair], door=mesh(st.house.hinge), door2=mesh(st.cous.hinge), dog=[st.dog.ob]), ("cig_mane", "cig_cover", "cig_fall", "b_mist", "c_drops", "step_print", "wolf", "f_")


L1, R1 = -0.62, 0.62
AX = -(0.62 * 1.25 ** 0.9 + 0.025)                                        # where she hangs over the left path
ASK1 = look((0.34, -6.10, 1.62), (0.02, -1.55, 0.92), 27)
ASK2 = look((PX, 0.30, 1.50), (PX, 2.45, 0.05), 21)
CAMERA = [
    (0, *look((0.46, -6.15, 0.62), (0.05, -2.6, 0.30), 28)), ("donot-0.40", *look((0.34, -5.30, 0.60), (0.0, -1.4, 0.76), 28)), ("a2-0.30", *look((0.24, -4.55, 0.56), (0.0, -0.6, 1.22), 30)),
    ("a2-0.30", *look((-2.7, -9.2, 1.9), (0.25, 0.0, 1.70), 26, "cut")), ("rain-0.45", *look((-2.1, -8.2, 1.8), (0.25, 0.0, 1.62), 27)),
    ("rain-0.45", *look((-0.55, -3.05, 1.72), (0.66, -1.25, 2.24), 30, "cut")), ("dog-0.50", *look((-0.40, -2.95, 1.76), (0.66, -1.25, 2.20), 31)),
    ("dog-0.50", *look((-1.50, -6.95, 0.66), (-0.05, -2.6, 0.66), 30, "cut")), ("a3-0.25", *look((-1.50, -7.15, 0.62), (-0.10, -2.6, 0.68), 30)),
    ("a3-0.25", *look((0.22, -3.45, 1.62), (0.0, 0.0, 1.45), 30, "cut")), ("bare-0.70", *look((0.16, -2.75, 1.60), (0.0, 0.0, 1.45), 32)),
    ("bare-0.70", *look((0.30, -4.35, 0.62), (0.0, -3.34, 0.0), 34, "cut")), ("steps-0.65", *look((0.26, -4.22, 0.56), (0.0, -3.36, 0.0), 35)),
    ("steps-0.65", *look((0.42, -3.55, 1.15), (0.0, -1.55, 0.30), 32, "cut")), ("trees-0.75", *look((0.36, -3.70, 1.05), (0.0, -1.85, 0.18), 32)),
    ("trees-0.75", *look((-0.10, -2.30, 1.55), (0.45, -7.2, 0.05), 25, "cut")), ("a4-0.25", *look((-0.06, -2.55, 1.50), (0.62, -8.2, 0.42), 26)),
    ("a4-0.25", *ASK1, "cut"), ("c1", *ASK1), ("w1-0.10", *ASK1),
    ("w1-0.10", *look((RX - 0.55, -2.10, 1.55), (RX - 0.35, 1.8, 1.05), 25, "cut")), ("corner+0.3", *look((RX - 0.32, -1.35, 1.55), (RX + 0.50, 1.8, 0.98), 26)), ("heels-0.75", *look((RX - 0.26, -1.20, 1.54), (RX + 0.55, 1.8, 0.95), 27)),
    ("heels-0.75", *look((RX + 0.22, 0.05, 0.42), (RX + 0.70, 1.62, 0.16), 34, "cut")), ("w1b-0.25", *look((RX + 0.28, 0.24, 0.34), (RX + 0.70, 1.62, 0.13), 36)),
    ("w1b-0.25", *look((RX + 0.36, 0.52, 1.46), (RX + 0.70, 1.60, 1.42), 34, "cut")), ("got1", *look((RX + 0.515, 1.00, 1.47), (RX + 0.70, 1.60, 1.455), 38)), ("rw1", *look((RX + 0.545, 1.10, 1.47), (RX + 0.70, 1.60, 1.46), 40)),
    ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"), ("who-0.60", *look((0.30, -5.80, 1.60), (0.02, -1.55, 0.95), 27)),
    ("who-0.60", *look((-0.35, -4.9, 1.25), (0.94, -8.5, 0.92), 37, "cut")), ("hair-0.30", *look((-0.25, -5.10, 1.20), (0.72, -7.4, 0.90), 36)),
    ("hair-0.30", *look((-0.95, -4.9, 1.50), (0.50, -6.72, 1.02), 30, "cut")), ("feet-0.45", *look((-0.95, -4.75, 1.10), (0.42, -6.45, 0.55), 30)),
    ("feet-0.45", *look((1.72, -6.14, 0.26), (0.26, -6.12, 0.15), 36, "cut")), ("b2-0.30", *look((1.62, -4.24, 0.24), (0.18, -4.22, 0.14), 36)),
    ("b2-0.30", *look((-1.25, -10.1, 2.75), (0.38, -4.8, 0.10), 26, "cut")), ("went-0.2", *look((-0.70, -8.2, 2.35), (0.12, -2.6, 0.55), 27)), ("b3-0.30", *look((-0.40, -7.0, 2.05), (0.02, -1.0, 1.10), 28)),
    ("b3-0.30", *look((PX - 0.15, -9.5, 1.45), (PX, -4.0, 0.62), 24, "cut")), ("splits-0.55", *look((PX - 0.05, -3.4, 1.45), (PX, 2.0, 0.70), 24)),
    ("splits-0.55", *look((PX, -1.7, 1.62), (PX, 2.6, 0.70), 22, "cut")), ("left-0.45", *look((PX, -0.95, 1.58), (PX, 2.6, 0.45), 22)),
    ("left-0.45", *look((PX + L1 + 0.55, 1.75, 0.62), (PX + L1 - 0.02, 2.95, 0.0), 32, "cut")), ("right-0.45", *look((PX + L1 + 0.50, 1.85, 0.56), (PX + L1 - 0.02, 2.95, 0.0), 33)),
    ("right-0.45", *look((PX + R1 - 0.55, 1.75, 0.62), (PX + R1 + 0.02, 2.95, 0.0), 32, "cut")), ("b3_e+0.25", *look((PX + R1 - 0.50, 1.85, 0.56), (PX + R1 + 0.02, 2.95, 0.0), 33)),
    ("b3_e+0.25", *ASK2, "cut"), ("c2", *ASK2), ("w2-0.10", *ASK2),
    ("w2-0.10", *look((PX - 0.42, 1.45, 1.55), (PX + AX, 4.6, 1.10), 33, "cut")), ("w2b-0.15", *look((PX + AX, 2.95, 1.55), (PX + AX, 4.6, 1.42), 33)),
    ("w2b-0.15", *look((PX + AX, 3.25, 1.55), (PX + AX, 4.45, 1.70), 29, "cut")), ("w2b+0.70", *look((PX + AX, 3.98, 1.60), (PX + AX, 4.28, 2.80), 28)), ("rw2", *look((PX + AX, 4.05, 2.02), (PX + AX, 4.27, 2.86), 28)),
    ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"), ("run2-0.45", *look((PX + 0.12, -0.35, 1.68), (PX + 0.45, 2.6, 0.20), 22)),
    ("run2-0.45", *look((CX - 0.10, -11.5, 1.50), (CX, -2.0, 1.25), 25, "cut")), ("d2-0.35", *look((CX + 0.02, -5.3, 1.52), (CX, 0.0, 1.45), 27)),
    ("d2-0.35", *look((CX + 0.35, -6.9, 1.25), (CX - 0.55, -4.0, 0.0), 28, "cut")), ("pair-0.45", *look((CX + 0.20, -6.3, 1.05), (CX - 0.62, -3.9, 0.0), 29)),
    ("pair-0.45", *look((CX + 0.72, -5.95, 0.34), (CX + 0.16, -3.6, 0.16), 28, "cut")), ("leading-0.10", *look((CX + 0.62, -5.80, 0.40), (CX + 0.10, -3.2, 0.24), 28)), ("door3+0.35", *look((CX + 0.50, -5.90, 0.52), (CX + 0.05, -2.6, 0.46), 28)), ("end", *look((CX + 0.46, -6.05, 0.64), (CX + 0.05, -2.5, 0.36), 28)),
]

EP = dict(
    slug="ciguapa", look="bohio", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    black=[("got1+1.60", "rw1"), ("got2+1.60", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.75", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="GO INSIDE", b="STAY OUTSIDE", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHICH PATH?", a="LEFT: TOES POINT AT YOU", b="RIGHT: TOES POINT AWAY", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("her", "door"), ("dog", "door2")], sheets=((), (0, 0, 0)), trunks=(),
    mix=[
        # tree frogs all night long, and they stop whenever she is close
        ("frog_pond", 0, "sure-0.10", 0.33, dict(fade=0.04, fadein=0.02)), ("frog_pond", "b1-0.15", "hair-0.30", 0.22, dict(fade=0.8, fadein=0.05, start=4.0)), ("frog_pond", "b3-0.20", "nobody-0.05", 0.28, dict(fade=0.05, fadein=0.05, start=2.0)),
        ("frog_pond", "d1-0.15", "d2-0.30", 0.30, dict(fade=0.05, start=6.0)),
        ("island_night", 0, "c1_e", 0.20, dict(fade=0.05, fadein=0.02)), ("island_night", "b1-0.15", "d2-0.30", 0.19, dict(fade=0.05, start=2.0)),
        ("slow_drips", 0, "c1_e", 0.30, dict(fade=0.05, fadein=0.02)), ("slow_drips", "c1_e", "got1", 0.25, dict(fade=0.05, start=5.0, lp=1400)), ("slow_drips", "b1-0.15", "b3-0.20", 0.28, dict(fade=0.05, start=3.0)), ("slow_drips", "nobody-0.10", "got2", 0.50, dict(fade=0.05, start=1.0)),
        ("thunder_far", "mountains-0.20", "dog+1.2", 0.26, dict(loop=False, fade=1.2, fadein=0.5)), ("thunder_far", "d1+0.20", "d2-0.30", 0.22, dict(loop=False, fade=0.3, fadein=0.4)),
        # our own feet in the mud, and the dog's
        ("wet_steps", 0, "donot-0.25", 0.40, dict(fade=0.3, fadein=0.02)), ("paws", "dog-0.45", "a3-0.25", 0.46, dict(fade=0.05)), ("bare_steps", "steps-0.60", "a4-0.25", 0.26, dict(fade=0.9, fadein=0.05, rate=0.86, lp=2400)),
        ("porch_steps", "c1_e", "corner+0.30", 0.55, dict(fade=0.15, fadein=0.02)), ("home_door", "c1_e+0.10", "corner-0.10", 0.46, dict(loop=False, fade=0.2, rate=0.78)), ("breath_in", "heels-0.25", "facing+0.9", 0.26, dict(loop=False, fade=0.2)),
        ("comb_hair", "blinks-0.12", "got1+0.3", 0.30, dict(loop=False, fade=0.2, fadein=0.03, rate=0.70)), ("lamp_out", "got1-0.02", "got1+0.70", 0.50, dict(loop=False, fade=0.1)), ("breath_cold", "got1+0.30", "got1+1.62", 0.70, dict(loop=False, fade=0.03, rate=0.84)),
        # her, walking
        ("bare_steps", "who-0.45", "b2-0.25", 0.52, dict(fade=0.06, fadein=0.15, rate=0.80)), ("comb_hair", "hair-0.10", "feet-0.30", 0.30, dict(loop=False, fade=0.2, rate=0.74)),
        ("bare_steps", "b2-0.10", "went-0.15", 0.50, dict(fade=0.10, fadein=0.05, rate=0.86, start=0.5)), ("home_door", "went-0.30", "b3-0.20", 0.40, dict(loop=False, fade=0.2, rate=0.86)),
        ("run_leaves", "b3-0.10", "splits-0.30", 0.46, dict(fade=0.25, fadein=0.02)), ("paws", "b3-0.10", "left-0.40", 0.34, dict(fade=0.25, rate=1.25)), ("breath_cold", "splits-0.30", "c2", 0.26, dict(loop=False, fade=0.6)),
        ("walk_leaves", "c2_e", "long+0.10", 0.44, dict(fade=0.5, fadein=0.03)), ("comb_hair", "long-0.05", "w2b-0.10", 0.26, dict(loop=False, fade=0.3, rate=0.62)), ("trunk_creak", "w2b-0.30", "got2+0.40", 0.42, dict(loop=False, fade=0.1, rate=0.78)),
        ("trunk_creak", "got2-0.02", "got2+1.62", 0.70, dict(loop=False, fade=0.03, rate=1.10, start=0.4)), ("breath_cold", "got2+0.20", "got2+1.62", 0.75, dict(loop=False, fade=0.03, rate=0.76)),
        ("run_leaves", "d1-0.10", "cousin+0.20", 0.46, dict(fade=0.4, fadein=0.05)), ("paws", "d1-0.10", "cousin+0.70", 0.34, dict(fade=0.3, rate=1.25)), ("dog_bark", "cousin+0.10", "d2-0.35", 0.24, dict(loop=False, fade=0.2, lp=3200)),
        # and the birds the next morning; at the last line even they stop
        ("dawn", "d2-0.35", "leading+0.05", 0.53, dict(fade=0.05, fadein=0.05)), ("slow_drips", "d2-0.35", "end", 0.22, dict(fade=0.3)), ("bare_steps", "door3+0.55", "end", 0.50, dict(fade=0.3, fadein=0.05, rate=0.80, lp=1800)),
    ],
    sound=dict(drone=[(0, 0.60), ("a2", 0.30), ("dog", 0.45), ("a3", 0.38), ("steps", 0.52), ("gone", 0.38), ("sure", 0.68), ("c1", 0.68), ("w1", 0.45), ("corner", 0.75), ("facing", 0.52), ("w1b", 0.19), ("got1", 1.20), ("rw1", 0.08), ("b1", 0.30), ("who", 0.68), ("backwards", 0.90), ("b2", 0.45), ("went", 0.90), ("b3", 0.60), ("splits", 0.38),
                      ("c2", 0.68), ("w2", 0.38), ("long", 0.26), ("w2b", 0.15), ("got2", 1.27), ("rw2", 0.08), ("d1", 0.52), ("d2-0.3", 0.11), ("d3", 0.22), ("leading", 0.60), ("door3", 0.90), ("end", 0.52)],
               booms=[("sure-0.05", 0.36), ("corner-0.05", 0.50), ("got1", 0.62), ("backwards-0.05", 0.55), ("went-0.04", 0.55), ("got2", 0.62), ("door3+0.02", 0.60)],
               heart=[("c1", "c1_e"), ("facing", "got1"), ("c2", "c2_e"), ("long", "got2")], sting=[]),
    say=[
        dict(id="a1", text="If you come home at night, and there are footprints leading away from the door... do not go inside.", pre=0.30, post=0.6, marks={"prints": "footprints", "leading1": "leading", "donot": "do"}),
        dict(id="a2", text="You're at your grandma's house, up in the mountains of the Dominican Republic. It just stopped raining. And her dog won't go near the porch.", post=0.6, marks={"grandma": "grandma's", "mountains": "mountains", "rain": "It", "dog": "dog", "porch": "porch"}),
        dict(id="a3", text="The door is open. The footprints are bare. They come down the steps, and they walk off into the trees.", post=0.6, marks={"open": "open", "bare": "bare", "steps": "They", "trees": "walk"}),
        dict(id="a4", text="So whoever was in there is gone. Right?", post=0.4, marks={"gone": "gone", "sure": "Right"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You go in. There's a woman in the corner. You can see her heels, so she's facing the wall.", pre=0.1, post=0.7, marks={"corner": "corner", "heels": "heels", "facing": "facing"}),
        dict(id="w1b", text="And then she blinks.", post=0.35, marks={"blinks": "blinks"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you stay outside. And you remember who your grandma said lives up here. The Ciguapa. Hair down to the ground. And her feet... are on backwards.", pre=1.7, post=0.8, marks={"remember": "remember", "who": "The", "hair": "Hair", "feet": "feet", "backwards": "backwards"}),
        dict(id="b2", text="So when her footprints walk away from a door... she just went in.", post=0.7, marks={"when": "footprints", "door2": "door", "went": "went"}),
        dict(id="b3", text="You take the dog, and you run. But the path splits. On the left, the toes point at you. On the right, they point away.", post=0.5, marks={"run": "run", "splits": "path", "left": "left", "right": "right", "away": "away"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You go left. There's nobody here. Just vines, hanging over the path. Long, black, wet vines.", pre=0.1, post=0.7, marks={"nobody": "nobody", "vines": "vines", "long": "Long", "wet": "wet"}),
        dict(id="w2b", text="They're not vines.", post=0.55, marks={"not": "not"}),
        dict(id="got2", hold=2.0),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you go right, where she came from. And you run all the way down to your cousin's house.", pre=1.7, post=0.8, marks={"goright": "right", "came": "came", "run2": "And", "cousin": "cousin's"}),
        dict(id="d2", text="In the morning, your footprints are still there in the mud. And the dog's, right next to them.", post=0.6, marks={"morning": "morning", "still": "still", "dogs": "dog's"}),
        dict(id="d3", text="And one more pair. Bare. Leading away... from the door.", post=2.6, marks={"pair": "one", "bare2": "Bare", "leading": "Leading", "door3": "door"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

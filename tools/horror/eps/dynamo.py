"""EP69 My Bike Light Only Works When I'm Moving (Netherlands, the witte wieven), decision video.

"Keep your light on, and they'll stay behind it." They do. All the way home.
Clues: a boy whose bike stands still and whose light is on; whatever the lamp doesn't reach is full of fog; "behind it".
"""
from pathlib import Path
import math
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)), sys.path.insert(0, str(HERE.parent / "explainer"))

SAY = [
    dict(id="a1", text="My bike light only works when I'm moving.", pre=0.40, post=0.45, marks={"light": "light", "moving": "moving"}),
    dict(id="a2", text="So in the fog ... you don't stop.", post=0.75, marks={"fog": "fog", "stop": "stop"}),
    dict(id="b1", text="It's eleven minutes home from practice. Across the heath, past the three hills.", post=0.40, marks={"eleven": "eleven", "heath": "heath", "hills": "hills"}),
    dict(id="b2", text="There are people buried in those hills. From before there were roads. ... And some nights, the fog comes out of them.", post=0.50, marks={"buried": "buried", "roads": "roads", "comes": "comes"}),
    dict(id="k1", text="Keep your light on, kid. ... And they'll stay behind it.", voice="coach", post=0.60, marks={"keep": "Keep", "behind1": "behind"}),
    dict(id="d1", text="Halfway home, there's a boy next to the path. With a flat tire.", post=0.40, marks={"half": "Halfway", "boy": "boy", "flat": "flat"}),
    dict(id="s1", text="Hey! ... Do you have a pump?", voice="lad", post=0.45, marks={"hey": "Hey", "pump": "pump"}),
    dict(id="c1", hold=6.0),
    dict(id="w1", text="I stopped. And my light went out. ... His didn't.", pre=0.1, post=1.30, marks={"stopped": "stopped", "out": "out", "his": "His"}),
    dict(id="got1", hold=2.1),
    dict(id="rw1", hold=1.7),
    dict(id="e1", text="I yelled: I'll send somebody! ... And I kept riding.", pre=1.7, post=0.55, marks={"send": "send", "kept": "kept"}),
    dict(id="e2", text="And then I thought about it. ... He was standing still. And his light was on.", post=0.80, marks={"thought": "thought", "still": "still", "on": "on"}),
    dict(id="f1", text="After that, the fog kept up with me.", post=0.70, marks={"after": "After", "up": "up"}),
    dict(id="f2", text="And then, the gate. It's always open. ... It wasn't open.", post=0.45, marks={"gate": "gate", "open1": "open", "wasnt": "wasn't"}),
    dict(id="c2", hold=6.0),
    dict(id="w2", text="I ran. But without a light, you don't run straight in the fog. ... You run in a circle.", pre=0.1, post=0.40, marks={"ran": "ran", "straight": "straight", "circle": "circle"}),
    dict(id="s2", text="Did you find a pump?", voice="lad2", post=0.60, marks={"find": "find"}),
    dict(id="got2", hold=2.1),
    dict(id="rw2", hold=1.7),
    dict(id="g1", text="I picked up the front wheel. And I spun it. ... And the light came on.", pre=1.7, post=0.55, marks={"picked": "picked", "spun": "spun", "came": "came"}),
    dict(id="g2", text="I got the gate open with my foot. And I didn't stop until I was home.", post=0.70, marks={"foot": "foot", "until": "until"}),
    dict(id="h1", text="I put my bike in the hall. I locked the door. And the light went out.", post=0.80, marks={"hall": "hall", "locked": "locked", "went": "went"}),
    dict(id="h2", text="And Coach was right. They stayed behind it. ... All the way home.", post=1.20, marks={"right": "right", "behind2": "behind", "way": "way"}),
    dict(id="i1", text="My bike light only works when it's moving.", post=0.90, marks={"only": "only", "moving2": "moving"}),
    dict(id="v1", text="Don't stop.", voice="fogs", post=0.20, marks={"dont": "Don't"}),
    dict(id="tip", hold=1.9),
]
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

PI, S, C = math.pi, math.sin, math.cos
END = 111.71
RX, HX, BX, MX = 90.0, 160.0, 205.0, 235.0                      # the rink, the hall at home, my room, the hill cut open
GY, LY, HY = 86.0, 44.0, 122.0                                  # along the path: the gate, the boy, our house
HB = (HX - 0.50, 2.55)                                          # my bike in the hall


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def px(y):
    """The middle of the path (as in heath.py)."""
    return 0.85 * S(y / 17.0) + 0.30 * S(y / 7.3 + 1.0)


def way(y):
    return -math.atan((px(y + 0.05) - px(y - 0.05)) / 0.1)


def at_bike(y, p, x=None, a=None):
    """A place seen from the bike that stands at y on the path: right, ahead, up."""
    a, p = way(y) if a is None else a, (*p, 0.0)[:3]
    return ((px(y) if x is None else x) + p[0] * C(a) - p[1] * S(a), y + p[0] * S(a) + p[1] * C(a), p[2])


SHOTS = (("0", "a2-0.15", "hook"), ("a2-0.15", "b1-0.15", "stop"), ("b1-0.15", "heath-0.15", "rink"), ("heath-0.15", "b2-0.15", "heath"), ("b2-0.15", "comes-1.30", "hills"), ("comes-1.30", "k1-0.25", "fogout"), ("k1-0.25", "d1-0.15", "coach"),
         ("d1-0.15", "s1-0.20", "half"), ("s1-0.20", "w1-0.10", "ask1"), ("w1-0.10", "his-0.15", "stopw"), ("his-0.15", "rw1", "his"), ("rw1", "e1-0.15", "ask1"), ("e1-0.15", "e2-0.15", "pass"), ("e2-0.15", "still-0.85", "think"),
         ("still-0.85", "f1-0.15", "still"), ("f1-0.15", "f2-0.15", "after"), ("f2-0.15", "wasnt-0.35", "gate"), ("wasnt-0.35", "w2-0.10", "ask2"), ("w2-0.10", "straight+0.55", "run"), ("straight+0.55", "s2-0.15", "circle"),
         ("s2-0.15", "rw2", "pump"), ("rw2", "g1-0.15", "ask2"), ("g1-0.15", "came-0.20", "spin"), ("came-0.20", "g2-0.15", "came"), ("g2-0.15", "until-0.45", "foot"), ("until-0.45", "h1-0.15", "home"), ("h1-0.15", "locked-0.35", "hall"),
         ("locked-0.35", "went-0.60", "lock"), ("went-0.60", "h2-0.15", "out"), ("h2-0.15", "way-0.35", "right"), ("way-0.35", "i1-0.15", "way"), ("i1-0.15", "v1-0.15", "bed"), ("v1-0.15", "end+9", "dont"))
MOOR = ("hook", "stop", "heath", "fogout", "half", "ask1", "stopw", "his", "pass", "think", "still", "after", "gate", "ask2", "run", "circle", "pump", "spin", "came", "foot", "home")
HALL = ("hall", "lock", "out", "right", "way", "dont")
CIRC = (px(LY) + 7.6, LY + 1.0, 5.6)                            # where I run


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def slow(s, v, a, d):
    """Metres and speed of something that rolls at v and comes to a stop between a and a + d."""
    if s <= a:
        return v * s, v
    q = min(1.0, (s - a) / d)
    return v * a + v * d * (q - q * q / 2), v * (1 - q)


def start(s, v, a, d):
    """The same for somebody who pushes off at a."""
    q = min(1.0, max(0.0, (s - a) / d))
    return v * d * q * q / 2 + v * max(0.0, s - a - d), v * q


def ride(w, T, t):
    """Where my bike is on the path, and how fast it goes."""
    t0 = shot(T, t)[1]
    s = t - t0
    if w == "hook":
        d, v = slow(s, 1.7, 1.25, 0.95)
        return 7.0 + d, v
    if w == "stop":
        d, v = start(s, 2.7, 0.30, 1.0)
        return 9.4 + d, v
    if w == "heath":
        return 27.5 + 3.1 * s, 3.1
    if w == "half":
        return 21.6 + 2.8 * s, 2.8
    if w == "ask1":
        c = T("c1")
        if t < T("rw1"):
            return 40.3 - 2.0 * (c - min(t, c)), 2.0
        return 40.3 + 1.7 * max(0.0, t - T("rw1_e")), 1.7
    if w == "stopw":
        d, v = slow(s, 1.9, 0.20, 1.30)
        return 40.6 + d, v
    if w == "his":
        return 42.07, 0.0
    if w == "pass":
        return 44.6 + 2.3 * s, 2.3
    if w == "think":
        return 54.0 + 2.9 * s, 2.9
    if w == "after":
        return 61.0 + 3.2 * s, 3.2
    if w == "gate":
        d, v = slow(s, 2.9, 1.55, 1.50)
        return 75.85 + d, v
    if w in ("ask2", "spin", "came"):
        return 82.6, 0.0
    if w == "foot":
        return GY - 1.12, 0.0
    if w == "home":
        return 101.0 + 3.0 * s, 3.0
    return 0.0, 0.0


def cam_at(w, T, t):
    """Where I look from, at what, through which lens."""
    n, t0, t1 = shot(T, t)
    u, s = (t - t0) / (t1 - t0), t - t0
    y, v = ride(w, T, t)
    B = lambda *p: at_bike(y, p)                                # noqa: E731
    mix = lambda a, b, k: tuple(p + (q - p) * k for p, q in zip(a, b))                                                       # noqa: E731
    X = HX
    if w == "hook":
        return B(*mix((0.62, 1.95, 0.86), (0.74, 2.55, 1.02), ease(s, 1.1, 2.6))), B(*mix((-0.02, 0.10, 0.80), (-0.05, -0.3, 0.98), ease(s, 1.1, 2.6))), 30
    if w == "dont":
        k = ease(s, 0.0, T("tip") - t0)
        return mix((HB[0] + 0.86, HB[1] + 2.30, 1.02), (HB[0] + 0.62, HB[1] + 1.95, 0.86), k), mix((HB[0] + 0.12, HB[1] - 0.35, 0.92), (HB[0] - 0.02, HB[1] + 0.10, 0.80), k), 27 + 3 * k
    if w in ("stop", "half", "gate"):
        lo = {"stop": 0.45, "half": 0.62, "gate": 0.70}[w]
        return B(0, -0.42, 1.60), B(0.0 + (0.5 * ease(s, 2.0, 4.0) if w == "half" else 0), 3.2, lo), 21
    if w == "ask1":
        b = (px(LY) + 1.60, LY + 0.1, 1.02)
        return B(0.0, -0.30, 1.56), b, 30 + 6 * ease(t, t0, T("c1")) if t < T("rw1") else 36
    if w == "rink":
        return (RX + 1.1 - 0.25 * u, -4.6, 1.45), (RX - 0.05 + 0.25 * u, 1.5, 1.22), 24
    if w == "heath":
        return (px(24) + 3.4 - 0.4 * u, 22.5 + 2.0 * u, 4.4 + 0.5 * u), (px(45) - 8.2, 46.0 + 2 * u, 1.0), 24
    if w == "hills":
        k = ease(u, 0.12, 0.92)
        return mix((MX + 1.5, -9.6, 2.35), (MX + 0.22, -2.55, 1.18), k), mix((MX, 0.2, 1.25), (MX - 0.12, 0.62, 0.56), k), 26 + 4 * k
    if w == "fogout":
        return (px(44) - 3.0 + 0.9 * u, 44.0, 1.60), (-15.8, 53.1, 2.75), 32 + 3 * u
    if w == "coach":
        return (RX - 0.62, -0.52 + 0.24 * u, 1.55), (RX - 1.00, 0.72, 1.58), 33 + 3 * u
    if w == "stopw":
        return B(-1.25 + 0.15 * u, 2.55, 1.30), B(0.10, 0.05, 1.05), 29
    if w == "his":
        k = ease(t, T("his") + 0.75, T("his") + 1.95)
        c = B(0.12, -0.10, 1.50)
        L = (px(LY) + 1.92, LY - 0.45, 0.45)
        return mix((L[0] - 0.75, L[1] - 1.05, 0.52), c, k), mix(L, (px(LY) + 1.50, LY + 0.1, 1.22), k), 32 - 2 * k
    if w == "pump":
        k = ease(s, 0.2, 3.0)
        return (px(LY) + 0.72, LY - 2.55 + 0.55 * k, 1.50), (px(LY) + 1.46, LY + 0.1, 1.28), 28 + 2 * k
    if w == "pass":
        return B(1.05 - 0.10 * u, 2.65, 1.42), B(0.42, -1.0, 1.22), 27
    if w == "think":
        return B(-0.42, 1.62, 1.46), B(0.02, 0.0, 1.41), 36 + 3 * u
    if w == "still":
        k = ease(t, T("still") + 0.55, T("on") - 0.05)
        q = (px(LY) + 1.95, LY - 0.30)
        return (q[0] - 0.95 + 0.10 * u, q[1] - 1.35, 0.42 + 0.32 * k), mix((q[0] + 0.10, q[1], 0.17), (q[0], q[1] - 0.12, 0.80), k), 40 - 6 * k
    if w == "after":
        return B(-2.30 + 0.5 * u, 2.85, 1.42), B(0.30, -1.25, 1.10), 24
    if w == "ask2":
        return B(-0.40, 3.05, 1.50), B(0.02, -0.4, 0.98), 22
    if w == "run":
        a = 0.25 + 0.95 * u
        c, r = (px(60) - 5.2, 58.0), 9.0
        p = (c[0] + r * C(a), c[1] + r * S(a), 1.50)
        return p, (p[0] - 3 * S(a + 0.25), p[1] + 3 * C(a + 0.25), 1.22), 20
    if w == "circle":
        return (CIRC[0] - 0.8, CIRC[1] - 7.0 + 0.6 * u, 17.0 - 1.2 * u), (CIRC[0] - 0.5, CIRC[1] - 0.2, 0.0), 24
    if w == "spin":
        return B(-1.30 + 0.15 * u, 2.35 - 0.10 * u, 1.16), B(0.04, 0.10, 0.96), 29 + u
    if w == "came":
        return B(-0.10, -0.62, 1.56), B(0.02, 2.0, 1.20), 23 + u
    if w == "foot":
        return (px(GY) - 2.05, GY - 3.70, 1.28), (px(GY) + 0.05, GY - 0.35, 0.84), 25 + u
    if w == "home":
        return (px(97) - 0.5, 97.0 + 1.2 * u, 1.75), (px(HY) + 0.1, 121.0, 2.35), 26
    if w == "hall":
        return (X + 0.42, 5.05 - 0.15 * u, 1.46), (X - 0.22, 1.6, 0.96), 23
    if w == "lock":
        return (X - 0.10, 0.92 - 0.10 * u, 1.34), (X - 0.35, 0.0, 1.07), 30
    if w == "out":
        return (HB[0] + 0.62 - 0.05 * u, HB[1] + 2.02, 0.90), (HB[0] - 0.02, HB[1] + 0.35, 0.78), 31
    if w == "right":                                            # along the bike, from the lamp to what is behind it
        k = ease(u, 0.05, 0.98)
        a = 0.62 + 1.55 * k
        c = (X + 0.10, HB[1] + 0.05)
        return (c[0] + 0.62 * C(a) * 0.55 + 0.10, c[1] + 2.15 * C(0.30 + 0.9 * k), 0.95 + 0.30 * k), mix((HB[0], HB[1] + 0.3, 0.76), (X + 0.02, 0.9, 1.02), k), 27 - 5 * k
    if w == "way":
        return (X - 0.10, HB[1] + 0.95 - 0.22 * u, 1.34), (X + 0.03, 0.95, 1.18), 23 + 2 * u
    if w == "bed":
        return (BX + 0.62, -1.15 + 0.12 * u, 0.62), (BX - 0.02, 2.0, 0.42), 30 + u
    raise KeyError(w)


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="dynamo"))
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), (END + 0.3 if b.startswith("end") else T(b)) - 0.012
        n = max(2, round((t1 - t0) / 0.24))
        ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        if w == "ask1" and a == "s1-0.20":
            ts = sorted([q for q in ts if q < T("c1") - 0.10] + [T("c1"), T("c1") + 0.10, t1])
        if w == "ask1" and a == "rw1":
            ts = sorted([t0, T("rw1_e")] + [q for q in ts if q > T("rw1_e") + 0.08])
        for i, q in enumerate(ts):
            p = cam_at(w, _Tx(T, END), q + (0.0 if i else 1e-6))
            out.append((f"{q:.3f}", *look(*p, *(("cut",) if i == 0 else ()))))
    return out


def _Tx(T, e):
    return lambda x: 1e4 if isinstance(x, str) and x.startswith("end+") else T(x)


def build(st):
    import bpy
    import heath as M
    import birch as BI
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    mj = dict(m, puff=m["jackn"])
    st.make = dict(land=lambda: M.Heath(m, random.Random(3), sc), fog=lambda: M.Fog(random.Random(4)), gate=lambda: M.Gate(m), house=lambda: M.House(m, random.Random(3)), rink=lambda: M.Rink(m, random.Random(3)), mound=lambda: M.Mound(m, random.Random(3)),
                   hall=lambda: M.Hall(m, random.Random(3)), room=lambda: M.Room(m, random.Random(3)), bike=lambda: M.Bike(m, sc), his=lambda: M.Bike(m, sc, "lb", "frame2", False, True), ik=lambda: M.ik(m), coach=lambda: M.coach(m), lad=lambda: M.Lad(m),
                   w0=lambda: M.Wief(m, "w0", 1), w1=lambda: M.Wief(m, "w1", 2), w2=lambda: M.Wief(m, "w2", 3), ar=lambda: M.GG.Arm("ar", mj, 1), al=lambda: M.GG.Arm("al", mj, -1), trail=lambda: M.Trail(m, CIRC[:2], CIRC[2], PI - 0.35, PI - 0.55 - 2 * PI))
    st.got = {}
    st.says = {k: BI.words(EP["slug"], v) for k, v in dict(coach=("k1",), lad=("s1", "s2")).items()}
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.hero = V3((0, 0, 0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import bpy
    import birch as BI
    import heath as M
    from mathutils import Matrix, Vector as V3
    T, t = _Tx(st.T, END), f["t"]
    tr, rot, G_ = Matrix.Translation, Matrix.Rotation, M.B.grip
    w, t0, t1 = shot(T, t)
    t1 = min(t1, END)
    u, s = (t - t0) / (t1 - t0), t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), M4.translation.copy()
    L_ = lambda x, y, z: M4 @ V3((x, y, z))                     # noqa: E731
    m = st.m
    ice, pale, warm = (0.52, 0.74, 1.0), (0.80, 0.90, 1.0), (1.0, 0.78, 0.50)
    away = dict(land=lambda q: q.set(False), fog=lambda q: (M.show([c[0] for c in q.m.c], False), q.hide()), gate=lambda q: q.set(False), house=lambda q: q.set(False), rink=lambda q: q.set(False), mound=lambda q: q.set(False), hall=lambda q: q.set(False), room=lambda q: q.set(False),
                bike=lambda q: q.hide(), his=lambda q: q.hide(), ik=lambda q: q.hide(), coach=lambda q: q.hide(), lad=lambda q: q.hide(), w0=lambda q: q.hide(), w1=lambda q: (q.hide(), setattr(q.stand, "scale", (1, 1, 1))), w2=lambda q: q.hide(), ar=lambda q: q.place(), al=lambda q: q.place(), trail=lambda q: q.set(0.0))

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            for q in bpy.data.materials:
                q.cycles.emission_sampling = "NONE"
            away[k](st.got[k])
        return st.got[k]
    # ------------------------------------------------ light
    k_air, en, d_, exp, amb = 0.085, 0.5, (0.40, 0.45, -0.70), 1.0, 1.7
    if w in ("heath", "fogout"):
        k_air, en, exp, amb = (0.010, 1.6, 1.15, 2.0) if w == "heath" else (0.030, 1.5, 1.1, 2.0)
    if w in ("rink", "coach"):
        k_air, en, exp, amb = 0.05, 0.6, 0.85, 1.8
    if w == "hills":
        k_air, en, exp, amb = 0.015, 1.4, 0.62, 1.8
    if w == "circle":
        k_air, en, exp, amb = 0.020, 1.7, 1.15, 2.2
    if w == "home":
        k_air = 0.050
    if w in HALL:
        k_air, en, exp, amb = 0.0, 0.0, 0.55, 0.7
    if w == "bed":
        k_air, en, exp, amb = 0.0, 0.0, 0.70, 0.55
    if w in ("run", "pump", "his", "ask2"):
        en, amb, exp = 0.8, 2.0, 1.05
    st.sky((0.040, 0.056, 0.066), (0.012, 0.018, 0.028), 1.0), BI.mist((0.040, 0.056, 0.066))
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, (0.60, 0.76, 1.0), 0.10
    st.sun.matrix_world = V3(d_).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for q in range(4):
        fill(st, q, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))
    for k in list(st.got):
        away[k](st.got[k])
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    y, v = ride(w, T, t)
    lamp = min(1.0, v / 1.35) ** 0.8 * (1 - 0.05 * (0.5 + 0.5 * S(23 * t)) * (1 if v < 2.4 else 0.4))
    fog = lambda k=1.0: (M.show([c[0] for c in need("fog").m.c], True), need("fog").sheets(t, cam, (0.050, 0.068, 0.078), k))                                                     # noqa: E731
    P_ = lambda x, y_, z=0.0: V3((x, y_, z))                    # noqa: E731
    B_ = lambda *p: V3(at_bike(y, p))                           # noqa: E731

    def three(L, **face):
        """The three of them: (x, y, turn, how much of her, wind) each."""
        for i, q in enumerate(L):
            if q is None or q[3] < 0.01:
                continue
            x, yy, a, k, wind = q
            z = M.lz(x, yy) if w in MOOR else 0.0
            a = a if a is not None else math.atan2(cam.x - x, yy - cam.y)          # she looks at me
            need(f"w{i}").stand_(tr((x, yy, z + 0.02 * S(0.9 * t + 2 * i))) @ rot(a, 4, "Z") @ Matrix.Scale((0.97, 1.05, 1.0)[i], 4), t + 1.7 * i, k, wind, z0=z + 0.10, z1=z + 1.05, **dict(dict(lids=0.70, smile=0.12), **face))

    def puffs(L):
        """Clouds near somebody's feet: (x, y, z, radius, strength)."""
        p = need("fog").p
        for i, (a, b, c, r, k) in enumerate(L):
            far = max(0.0, min(1.0, ((V3((a, b, c)) - cam).length - 0.5 * r - 0.6) / 1.6))
            if w in MOOR and w != "fogout":
                c = max(c, 0.66 * r)                            # a cloud that cuts into the ground shows a line
            if w == "fogout":
                d_c = (cam - V3((a, b, c))).normalized()
                a, b, c = a + d_c.x * 1.7 * r, b + d_c.y * 1.7 * r, c + 0.42 * r
            p.set(i, (a, b, c), cam, r, float(k * far), (0.105, 0.135, 0.150), 0.35 * t + 1.9 * i)

    def grips(bk, right=True, left=True, k=1.0):
        """My own two hands on the handlebar."""
        for nm, sd, on in (("ar", 1, right), ("al", -1, left)):
            if not on:
                continue
            h = need(nm)
            p, a = bk.hand(sd)
            H_ = M.hold_(h.h, p, a, bk.M.to_3x3() @ V3((-sd * 0.30, 0.70, -0.55)), sd > 0)
            h.place(H_, L_(sd * 0.235, -0.36, 0.06), CM @ V3((sd * 0.75, -0.55, 0.1)), 0.34)

    def lad(face, raise_=0.0, gone=0.0, z=0.6, lean=0.03, turn=-0.35, beam=1.0, e=120.0):
        """The boy beside the path, and his bike with the flat tire and the lamp that burns."""
        X_ = px(LY)
        q = need("his")
        q.set(tr((X_ + 1.98, LY + 0.02, 0.0)) @ rot(PI - 0.38, 4, "Z"), 0.0, -0.25, 1.0, cam, kick=True, e=e, glow=0.55, beam=beam)
        a = need("lad")
        A = tr((X_ + 1.32, LY + 0.12, 0)) @ rot(turn, 4, "Z")
        p, dr = q.hand(1 if (q.hand(1)[0] - A.translation).length < (q.hand(-1)[0] - A.translation).length else -1)
        hl = M.hold_(a.g.hands[1], p, dr, V3((0.85, -0.20, -0.40)), False)
        w_ = 0.20 * S(9.5 * t) * raise_
        hr = A @ (G_(V3((-0.335, -0.215, 1.300)), V3((-0.10 + w_, -0.14, 0.98)), V3((-0.05, -0.99, -0.12)))) if raise_ > 0.02 else None
        if hr is not None and raise_ < 0.999:
            dn = A @ G_(V3((-0.250, -0.060, 0.700)), V3((-0.05, -0.12, -0.99)), V3((0.98, -0.1, 0.0)))
            hr = dn.lerp(hr, raise_)
        a.g.hands[0].set((0.10, 0.10, 0.12, 0.16), 0.15)
        a.pose(A, face, lean=lean, hands=(hr, hl), hint=(0.72, 0.25, -0.70), nod=-0.04)
        a.gone(gone, z)
        st.hero = a.eye.copy()
        return a, q
    # ------------------------------------------------ what there is
    if w in MOOR:
        need("land").set(True, t)
        if w not in ("circle",):
            fog({"heath": 1.1, "fogout": 1.0, "home": 0.8}.get(w, 1.0))
    if w in ("gate", "ask2", "spin", "came", "foot", "after"):
        need("gate").set(True)
    # ------------------------------------------------ the bike and me
    if w in ("hook", "stopw", "pass", "think", "after", "heath", "home"):
        bk, me = need("bike"), need("ik")
        ln_ = 0.012 * S(2 * PI * y / 4.1)
        dn = ease(t, T("stopped") + 0.10, T("stopped") + 0.85) if w == "stopw" else ease(s, 1.55, 2.15) if w == "hook" else 0.0
        bk.set(M.roll_(y, 0.03 * S(y / 1.9), ln_ * (1 - dn)), y, 0.03 * S(2.1 * t) * (1 - dn), lamp, cam, pedal=-y / 0.337 / 2.1 if v > 0.4 or w != "hook" else None)
        face = dict(lids=blink, gaze=(0, -4))
        turn = 0.0
        if w == "hook":
            face.update(gaze=(0, -16 * ease(s, 1.9, 2.4)), smile=0.0)
        if w == "stopw":
            turn = -0.55 * ease(t, T("out") + 0.35, T("out") + 0.95)
            face.update(gaze=(-14 * ease(t, T("stopped"), T("stopped") + 0.4), -4 - 16 * ease(t, T("out") - 0.10, T("out") + 0.15) * (1 - ease(t, T("out") + 0.45, T("out") + 0.8))))
        if w == "pass":
            k = ease(t, t0 + 0.1, t0 + 0.7) * (1 - ease(t, T("kept") - 0.35, T("kept") + 0.25))
            turn = -0.80 * k
            face.update(gaze=(-16 * k, -2), jaw=0.55 * max(0.0, S(9 * (t - T("e1")))) * ease(t, T("send") - 0.45, T("send") - 0.35) * (1 - ease(t, T("send") + 0.55, T("send") + 0.65)))
        if w == "think":
            k = ease(t, T("thought") + 0.05, T("thought") + 0.55)
            face.update(gaze=(5 * S(1.3 * t) * (1 - k), -3 + 2 * k), lids=blink * (1 + 0.10 * k))
            turn = 0.08 * S(1.1 * t) * (1 - k)
        me.ride(bk, t, 0.30, face, nod=0.02 * S(2 * PI * y / 4.1), turn=turn, down=dn)
        st.hero = me.eye.copy()
        if w == "hook":
            st.hero = bk.eye.copy() if s < 1.9 else B_(0, -0.05, 1.1)
            fill(st, 0, B_(-1.7, 1.9, 2.1), B_(0, 0.0, 0.9), 0.8, 14, ice), fill(st, 1, B_(1.5, -1.6, 2.2), B_(0, 0.0, 1.1), 0.6, 20, pale), fill(st, 2, B_(0.55, 1.25, 1.75), me.eye, 0.4, 3.6, pale)
            k = ease(s, 1.95, 2.55)
            three([(*B_(-1.05, -1.75 - 0.5 * (1 - k))[:2], way(y) + PI - 0.25, 0.85 * k, (0.05, 0.0)), (*B_(0.25, -2.45 - 0.5 * (1 - k))[:2], way(y) + PI, 0.95 * k, (0.05, 0.03)), (*B_(1.30, -1.85 - 0.5 * (1 - k))[:2], way(y) + PI + 0.3, 0.8 * k, (-0.05, 0.0))], lids=0.75)
        elif w == "heath":
            st.hero = V3((px(y), y, 1.0))
        elif w == "home":
            need("house").set(True, cam)
            st.hero = V3((px(HY), HY - 1, 2.0))
            fill(st, 0, B_(-0.6, -3.0, 2.6), B_(0, 0, 1.1), 1.0, 26, ice)
        else:
            c = me.eye
            fill(st, 0, B_(-1.5, 1.7, 1.9), c, 0.6, 15 if w != "after" else 30, pale), fill(st, 1, B_(1.3, -1.2, 2.3), c, 0.5, 18, ice), fill(st, 2, bk.eye + V3((0, 0.05, 0.12)), c, 0.25, 1.3 * lamp, warm)
        if w in ("stopw", "pass"):
            a, q = lad(dict(lids=blink, smile=0.45, gaze=(4, 0)), raise_=0.0 if w == "stopw" else ease(s, 0.2, 0.7), turn=-0.35 if w == "stopw" else PI - 0.5, **(dict(beam=0.0, e=26.0) if w == "stopw" else {}))     # his beam must not look like mine
            st.hero = me.eye.copy()
            if w == "stopw":
                fill(st, 3, q.eye, me.eye, 0.25, 7.0, ice)
        if w == "after":
            for_ = [(-1.55, -2.0), (0.10, -2.75), (1.55, -2.1)]
            three([(*B_(a + 0.10 * S(1.2 * t + i), b + 0.25 * S(0.8 * t + 2 * i))[:2], way(y) + PI + (-0.2, 0, 0.2)[i], 0.85 * ease(s, 0.1 + 0.25 * i, 1.0 + 0.25 * i), (0.10, 0.22)) for i, (a, b) in enumerate(for_)], lids=0.7)
            fill(st, 2, B_(2.4, 1.3, 2.3), B_(0.4, -2.4, 1.2), 0.8, 75, pale)
            puffs([(*B_(-3.2 + 0.72 * i, -2.7 - 0.9 * abs(S(1.7 * i)))[:2], 0.45 + 0.25 * S(2.3 * i + t), 1.05 + 0.35 * S(1.1 * i), 0.55) for i in range(11)] + [(*B_(-4.2 + 1.2 * i, -4.6)[:2], 1.2 + 0.3 * S(1.3 * i), 1.9, 0.5) for i in range(8)])
    if w in ("stop", "half", "ask1", "gate"):                   # what I see over the handlebar
        bk = need("bike")
        bk.set(M.roll_(y, 0, 0.010 * S(2 * PI * y / 4.1)), y, 0.035 * S(1.9 * t + 1), lamp, cam)
        grips(bk)
        st.hero = B_(0, 2.6, 0.4)
        fill(st, 0, L_(0.0, 0.35, 0.15), B_(0, 0.1, 0.95), 0.5, 1.6, pale)
        if w == "stop":
            k = 1 - ease(t, t0 + 0.55, t0 + 1.35)
            c = 9.4
            fill(st, 2, (px(c + 1.5) + 0.5, c + 0.8, 2.6), (px(c + 4.2), c + 4.2, 1.2), 0.8, 60, pale)
            three([(px(c + 3.6) - 1.05 - 0.9 * (1 - k), c + 3.7 + 0.8 * (1 - k), 0.25, 0.95 * k, (0.06, 0)), (px(c + 4.6) + 0.18, c + 4.8 + 1.6 * (1 - k), 0.0, 0.95 * k, (0.04, 0.05)), (px(c + 3.8) + 1.25 + 0.9 * (1 - k), c + 3.9 + 0.8 * (1 - k), -0.25, 0.9 * k, (-0.06, 0))], lids=0.75)
        if w in ("half", "ask1"):
            jaw = BI.talk(st.says["lad"], t) if t < T("c1") else 0.0
            a, q = lad(dict(lids=blink, smile=0.50, jaw=jaw, gaze=(0, 1)), raise_=ease(t, T("s1") - 0.75, T("s1") - 0.30) * (1 - ease(t, T("pump") - 0.75, T("pump") - 0.30)) if t < T("rw1") else 0.0)
            fill(st, 1, P_(px(LY) + 0.75, LY - 1.25, 1.75), a.eye, 0.45, 9.0, pale)
            if w == "half":
                st.hero = B_(0.4, 4.0, 0.6) if s < 2.2 else V3((px(LY) + 1.4, LY, 1.0))
        if w == "gate":
            st.hero = B_(0, 2.0, 0.6) if s < 1.0 else V3((px(GY), GY, 0.8))
            three([None, None, None])
    if w == "ask2":                                             # nothing turns, nothing burns
        bk, me = need("bike"), need("ik")
        bk.set(M.roll_(y, 0, 0.0), y, 0.0, 0.0, cam)
        q = ease(t, t0, t0 + 1.0)
        c = min(t, T("c2")) if t < T("rw2") else T("c2")
        k = ease(c, T("wasnt") - 0.10, T("wasnt") + 1.45)
        me.ride(bk, t, 0.30, dict(lids=blink, gaze=(0, -14)), turn=0.32 * S(1.4 * c), down=1.0)
        st.hero = me.eye.copy()
        three([(*B_(-1.15, -2.3 + 0.75 * k)[:2], way(y) + PI - 0.3, 0.85 * k, (0.06, 0.05)), (*B_(0.12, -2.9 + 0.95 * k)[:2], way(y) + PI, 0.95 * k, (0.05, 0.05)), (*B_(1.30, -2.35 + 0.75 * k)[:2], way(y) + PI + 0.3, 0.85 * k, (-0.06, 0.05))], lids=0.75)
        fill(st, 0, B_(-1.7, 2.2, 2.2), B_(0, 0.1, 1.0), 0.7, 34, pale), fill(st, 1, B_(1.5, -1.0, 2.3), me.eye, 0.5, 16, ice)
    if w == "his":                                              # his didn't
        up = T("got1")
        a, q = lad(dict(lids=blink, smile=0.42 + 0.10 * ease(t, up - 0.6, up + 0.3), gaze=(0, 0)), gone=ease(t, up - 0.25, up + 1.25), z=0.35 + 1.25 * ease(t, up - 0.25, up + 1.45))
        k = ease(t, up - 0.75, up + 0.55)
        X_ = px(LY)
        three([(X_ + 0.30, LY + 0.95 - 0.75 * k, -0.15, 0.95 * k, (0.05, 0.03)), (X_ + 1.00, LY + 1.35 - 0.75 * k, -0.35, k, (0.05, 0.03)), (X_ + 2.55, LY + 1.10 - 0.55 * k, -0.60, 0.95 * k, (-0.05, 0.03))], lids=0.80, smile=0.15)
        puffs([(X_ + 1.3 + 0.45 * C(1.9 * i), LY - 0.10 + 0.3 * S(1.9 * i), 0.15 + 0.16 * i * ease(t, up - 0.3, up + 1.3), 0.50, 0.60 * ease(t, up - 0.3, up + 0.6)) for i in range(7)])
        fill(st, 1, P_(X_ + 0.3, LY - 1.5, 1.8), a.eye, 0.5, 8.0, pale)
        if t < T("his") + 1.2:
            st.hero = q.M @ V3((0, 0.62, 0.35))
    if w == "pump":                                             # and there he is again
        up = T("got2")
        jaw = BI.talk(st.says["lad"], t)
        a, q = lad(dict(lids=blink if t < up - 0.2 else 1.0, smile=0.50, jaw=jaw, gaze=(0, 1)), gone=ease(t, up - 0.10, up + 1.1), z=0.35 + 1.35 * ease(t, up - 0.10, up + 1.2))
        k = ease(t, T("s2") + 0.55, up + 0.55)
        X_ = px(LY)
        three([(X_ + 0.13, LY + 0.55 - 0.65 * k, -0.10, 0.95 * k, (0.05, 0.03)), (X_ + 0.92, LY + 1.25 - 0.65 * k, -0.35, k, (0.05, 0.03)), (X_ + 2.48, LY + 0.80 - 0.65 * k, -0.60, 0.95 * k, (-0.05, 0.03))], lids=0.85, smile=0.22)
        puffs([(X_ + 1.3 + 0.45 * C(1.9 * i), LY - 0.05 + 0.3 * S(1.9 * i), 0.15 + 0.16 * i * ease(t, up - 0.1, up + 1.1), 0.50, 0.60 * ease(t, up - 0.1, up + 0.6)) for i in range(7)])
        fill(st, 1, P_(X_ + 0.3, LY - 1.6, 1.8), a.eye, 0.5, 9.0, pale)
    if w == "still":                                            # what I had seen, and not understood
        a, q = lad(dict(lids=1.0, smile=0.5))
        k = ease(t, T("still") + 0.55, T("on") - 0.05)
        st.hero = (q.M @ V3((0, 0.60, 0.34))).lerp(q.eye, k)
        fill(st, 0, P_(px(LY) + 0.6, LY - 1.9, 1.3), q.M @ V3((0, 0.6, 0.4)), 0.6, 13, pale)
    if w == "run":
        a = 0.25 + 0.95 * u
        c, r = (px(60) - 5.2, 58.0), 9.0
        W = lambda b, d: (c[0] + (r + d) * C(b), c[1] + (r + d) * S(b))                                                      # noqa: E731
        q0, q1, q2 = W(0.62, 1.15), W(0.95, -1.35), W(1.42, 0.55)
        three([(*q0, None, 0.90, (0.08, 0)), (*q1, None, 0.90, (-0.08, 0)), (*q2, None, 0.9 * ease(s, 0.5, 1.5), (0.05, 0.05))], lids=0.75)
        fill(st, 2, L_(0.5, 0.9, 0.3), L_(0, -0.2, -5.0), 0.6, 60, pale)
        st.hero = L_(0, 0, -4.0)
    if w == "circle":                                           # from high above one sees it
        lad(dict(lids=1.0, smile=0.5))
        k = 0.05 + 0.93 * (u - 0.08 * S(2 * PI * u) / (2 * PI)) ** 0.92
        q = need("trail")
        q.set(k)
        me = need("ik")
        a, b = q.at(k), q.at(min(1.0, k + 0.004))
        g = math.atan2(b[0] - a[0], -(b[1] - a[1]))
        r = M.BT.stride(k * 2 * PI * CIRC[2] / 1.0, 1.0, 1.55, 0.7)
        me.pose(tr((a[0], a[1], M.lz(*a))) @ rot(g, 4, "Z") @ Matrix.Scale(1.0, 4), dict(lids=1.0), drop=r["drop"], lean=0.22, twist=r["twist"], feet=r["feet"], hands=r["hands"])
        st.hero = V3((CIRC[0], CIRC[1], 0))
        fill(st, 0, (a[0], a[1] - 1.0, 5.0), (a[0], a[1], 0), 1.0, 90, pale)
        three([(CIRC[0] + 0.75 * C(2.1 * i + 0.4), CIRC[1] + 0.75 * S(2.1 * i + 0.4), g + 0.2 * (i - 1) - PI / 2, 0.95 * ease(s, 0.2, 1.0), (0.05, 0.02)) for i in range(3)], lids=0.8)      # and they stand in the middle of it
        fill(st, 1, (px(LY) + 1.2, LY - 1.5, 4.0), (px(LY) + 1.5, LY, 0.6), 0.6, 60, ice)
    if w in ("spin", "came"):                                   # with my hand
        bk = need("bike")
        up = ease(t, T("picked") - 0.25, T("picked") + 0.35) if w == "spin" else 1.0
        n = [T("spun") - 0.05 + 0.62 * i for i in range(3)]
        turned, sp = 0.0, 0.0
        for q in n:
            z = max(0.0, t - q)
            turned += 1.5 * z - 0.18 * z * z if z < 4 else 3.1
            sp += (1.0 - 0.16 * z) * ease(z, 0.0, 0.30) if z > 0 else 0.0
        on = min(1.0, 0.42 * sp) if t > T("spun") else 0.0
        bk.set(M.roll_(y, 0, 0.0), y, 0.0, on * (0.55 if w == "came" else 1.0), cam, front=y + turned, lift=0.24 * up, e=170 if w == "spin" else 75)
        B3 = bk.M.to_3x3()
        if w == "spin":
            me = need("ik")
            i = max([j for j, q in enumerate(n) if t > q - 0.31], default=0)
            z = min(1.0, max(0.0, (t - n[i] + 0.31) / 0.62)) if t < n[-1] + 0.31 else 1.0
            k = ease(t, T("picked") - 0.05, T("picked") + 0.60)
            q = 2.00 - 1.15 * ease(z, 0.1, 0.9)                 # along the side of the tire, over the top and away
            N_, F = B3 @ V3((0.93, 0.05, -0.36)), B3 @ V3((0.10, 0.80, -0.58))
            g = bk.M @ V3((-0.034 - 0.045 * (1 - S(PI * z) ** 0.7), 0.62 + 0.315 * C(q), 0.345 + 0.315 * S(q)))
            stroke = G_(g - F.normalized() * 0.12 - N_.normalized() * 0.012, F, N_)
            p, a = bk.hand(1)
            hr = M.hold_(me.g.hands[0], p, a, B3 @ V3((-0.20, 0.55, -0.80)), True)
            p, a = bk.hand(-1)
            hl = M.hold_(me.g.hands[1], p, a, B3 @ V3((0.20, 0.55, -0.80)), False)
            if k > 0.02:
                me.g.hands[1].set((0.22, 0.26, 0.30, 0.34), 0.25)
                hl = hl.lerp(stroke, k)
            A = B_(0.02, -0.16)
            me.pose(tr((A.x, A.y, 0)) @ rot(way(y) + PI, 4, "Z"), dict(lids=blink, gaze=(-4, -20)), lean=0.12 + 0.36 * k, drop=0.03, feet=((-0.20, 0.10, 0, 0), (0.20, -0.10, 0, 0)), hands=(hr, hl), hint=(0.80, 0.30, -0.55), nod=0.12)
            st.hero = bk.M @ V3((0, 0.60, 0.60))
            g = ease(t, t0 + 0.2, t1)
            three([(*B_(-1.15 - 0.15 * g, -1.55 + 1.35 * g)[:2], None, 0.9, (0.04, 0.05)), (*B_(0.35, -1.95 + 0.55 * g)[:2], None, 0.95, (0.04, 0.05)), (*B_(1.30 + 0.05 * g, -1.60 + 1.50 * g)[:2], None, 0.9, (-0.05, 0.05))], lids=0.80, smile=0.10)
            fill(st, 0, B_(-0.95, 1.75, 1.75), bk.M @ V3((0, 0.4, 0.8)), 0.5, 9, pale), fill(st, 1, B_(1.6, 0.6, 2.2), me.eye, 0.5, 12, ice), fill(st, 2, bk.eye + V3((0, 0.05, 0.25)), me.eye, 0.25, 1.6 * on, warm)
        else:
            grips(bk)
            k, g = 1 - ease(s, 0.55, 1.45), ease(s, 0.45, 1.6)
            st.hero = B_(0.0, 2.0, 1.4)
            fill(st, 0, L_(-0.10, 0.45, 0.05), bk.M @ V3((0, 0.6, 0.6)), 0.5, 2.0, pale), fill(st, 1, bk.eye + V3((0, 0.05, 0.10)), B_(0.1, 2.0, 1.45), 0.25, 3.0, warm)
            three([(*B_(-0.92 - 0.3 * g, 2.00 + 0.6 * g)[:2], None, 0.92 * k, (0.05 + 0.1 * g, -0.1 * g)), (*B_(0.10, 1.90 + 1.1 * g)[:2], None, k, (0.04, -0.2 * g)), (*B_(1.08 + 0.3 * g, 2.10 + 0.6 * g)[:2], None, 0.92 * k, (-0.05 - 0.1 * g, -0.1 * g))], lids=0.85 - 0.45 * g, smile=0.12)
    if w == "foot":                                             # the wheel turns, my foot finds the gate
        bk, me = need("bike"), need("ik")
        x = px(GY) + 0.10
        k = ease(t, T("foot") - 0.55, T("foot") - 0.12)
        o = ease(t, T("foot") - 0.10, T("foot") + 0.85)
        bk.set(tr((x + 0.02, GY - 1.12 + 0.35 * o, 0)), y, 0.0, 0.95, cam, front=y + 1.9 * s, lift=0.20)
        need("gate").set(True, 0.92 * o, 1.0)
        A = tr((x - 0.56, GY - 0.86 + 0.30 * o, 0)) @ rot(PI, 4, "Z")
        p, dr = bk.hand(-1)
        hr = M.hold_(me.g.hands[0], p, dr, V3((0.85, 0.30, -0.35)), True)
        me.pose(A, dict(lids=blink, gaze=(0, -10)), lean=-0.05 + 0.02 * k, drop=0.03, feet=((-0.10, 0.02, 0, 0), (0.085, -0.02 - 0.60 * k * (1 - 0.55 * o), 0.36 * k * (1 - 0.8 * o), -0.55 * k * (1 - o))), hands=(hr, None), hint=(0.75, 0.45, -0.55), nod=0.10)
        st.hero = V3((x - 0.3, GY - 0.8, 0.9))
        fill(st, 0, (x - 2.0, GY - 2.4, 2.2), (x - 0.5, GY - 0.8, 1.0), 0.7, 34, pale), fill(st, 1, (x + 1.6, GY + 0.6, 2.2), (x - 0.4, GY - 0.7, 1.2), 0.6, 16, ice)
    # ------------------------------------------------ the rink
    if w in ("rink", "coach"):
        need("rink").set(True, cam)
        co = need("coach")
        if w == "rink":
            bk, me = need("bike"), need("ik")
            d = 0.3 + 1.05 * s
            bk.set(tr((RX - 0.35 + d, 0.25 - 0.10 * d, 0)) @ rot(-PI / 2 - 0.10, 4, "Z"), d, 0.02 * S(3 * t), min(1.0, 0.25 + 0.6 * s), cam)
            me.ride(bk, t, 0.30, dict(lids=blink, gaze=(0, -3)), turn=0.0)
            co.pose(tr((RX - 1.02, 1.05, 0)) @ rot(0.55, 4, "Z"), dict(lids=blink, smile=0.35, gaze=(4, 0)), hands=(None, None))
            st.hero = me.eye.copy()
            fill(st, 0, (RX - 1.0, -1.2, 2.4), (RX + 0.6, 0.2, 1.2), 0.7, 30, warm), fill(st, 1, (RX + 3.4, -1.0, 2.4), me.eye, 0.6, 26, ice)
        else:
            A = tr((RX - 1.00, 0.78, 0)) @ rot(0.28, 4, "Z")
            k = ease(t, T("behind1") - 0.85, T("behind1") - 0.45) * (1 - ease(t, T("k1_e") + 0.10, T("k1_e") + 0.45))
            g = G_(V3((-0.300, -0.330, 1.330)), V3((0.02 + 0.06 * S(7 * t) * k, -0.10, 0.99)), V3((-0.10, -0.98, -0.10)))
            r_ = G_(V3((-0.255, -0.080, 0.760)), V3((-0.05, -0.12, -0.99)), V3((0.98, -0.1, 0.0)))
            co.g.hands[0].set((0.05, 1.05, 1.10, 1.12) if k > 0.3 else (0.25, 0.28, 0.32, 0.36), 0.75 if k > 0.3 else 0.25)
            q = ease(t, T("behind1") + 0.05, T("behind1") + 0.55)
            co.pose(A, dict(lids=blink * (1 - 0.12 * q), smile=0.32 * (1 - 0.8 * q), jaw=BI.talk(st.says["coach"], t), gaze=(7 * q, -2 + 3 * q)), lean=0.05, hands=(A @ r_.lerp(g, k), None), hint=(0.75, 0.30, -0.60), nod=0.04 - 0.04 * q, turn=0.10 * q)
            st.hero = co.eye.copy()
            fill(st, 0, (RX - 1.75, -0.55, 2.15), co.eye, 0.5, 13, (1.0, 0.88, 0.70)), fill(st, 1, (RX + 0.35, -0.15, 1.75), co.eye, 0.4, 6.5, ice)
    # ------------------------------------------------ the hill
    if w == "hills":
        need("mound").set(True)
        W = tr((MX - 0.79, 0.66, 0.285)) @ Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
        a = need("w1")
        hd = [W @ G_(V3((q * 0.085, -0.150 - 0.012 * (q > 0), 1.030 + 0.02 * q)), V3((-q * 0.96, -0.08, 0.10)), V3((0, 0.99, 0.05))) for q in (-1, 1)]
        a.stand.scale = (0.80, 0.42, 1.0)
        a.stand_(W, 0.35 * t, 1.0, wind=(0.0, 0.13), hands=hd, hint=((-0.8, 0.1, -0.5), (0.8, 0.1, -0.5)), z0=-3.0, z1=-2.0, lids=0.0, smile=0.06, yaw=0.85, nod=0.05, turn=0.12)
        st.hero = V3((MX, 0.3, 0.8)).lerp(a.eye, ease(u, 0.3, 0.9))
        fill(st, 0, (MX - 2.6, -5.0, 4.6), (MX, 0, 0.9), 2.0, 95, pale), fill(st, 1, (MX + 0.25, -0.75, 1.15), (MX + 0.3, 0.7, 0.35), 0.30, 16 * ease(u, 0.1, 0.8), (1.0, 0.90, 0.76))
    if w == "fogout":
        k = ease(t, T("comes") - 0.10, T("comes") + 0.75)
        L = []
        for i in range(34):                                     # three streams run down the middle hill, one down each of the others
            j = 1 if i < 24 else (0, 2)[i % 2]
            a, b, r, h = M.MND[j]
            q = (0.17 * (t - t0) + 0.618 * i) % 1.0
            g = (-0.95, -0.30, 0.45)[i % 3] + 0.10 * S(3.1 * i) + 0.22 * S(4 * q + i % 3) if j == 1 else -0.35 + 0.35 * S(2.2 * i)
            dd = 0.3 + (r * 1.10) * q
            x, yy = a + dd * C(g), b + dd * S(g) - 0.4
            L.append((x, yy, M.lz(x, yy) + 0.16, 0.62 + 1.25 * q, 0.50 * min(1.0, 5 * q) * (1 - 0.55 * q) * ease(s, 0.05, 0.9)))
        puffs(L)
        a, b, r, h = M.MND[1]
        three([(a - 0.95, b - 0.20, None, 0.95 * k, (0.10, 0.03)), (a + 0.05, b - 0.45, None, k, (0.10, 0.03)), (a + 0.98, b + 0.10, None, 0.95 * k, (0.10, 0.03))], lids=0.7)
        fill(st, 1, (a + 3.0, b - 3.5, h + 2.5), (a, b, h + 1.2), 0.8, 70, pale)
        st.hero = V3((a, b, 3.0))
    # ------------------------------------------------ home
    if w in HALL:
        lit = {"hall": 1.0, "lock": 1.0, "out": 1.0}.get(w, 0.0)
        hl = need("hall")
        bk = need("bike")
        BM = tr((HB[0], HB[1], 0)) @ rot(0.05, 4, "Z") @ rot(-0.055, 4, "Y")
        if w == "hall":
            me = need("ik")
            d = 0.55 * (1 - ease(s, 0.0, 1.0))
            on = 0.75 * (1 - 0.75 * ease(s, 0.5, 1.3))
            hl.set(True, 1.0)
            bk.set(tr((0, -d, 0)) @ BM, -d, 0.0, on, cam, e=60)
            A = tr((HB[0] + 0.60, HB[1] - 0.12 - d, 0)) @ rot(PI, 4, "Z")
            p, dr = bk.hand(1)
            h1 = M.hold_(me.g.hands[1], p, dr, V3((-0.85, 0.30, -0.35)), False)
            r, q = M.BT.stride(-d, 1.0, 1.0, 0.5), ease(d, 0.0, 0.25)
            r.update(drop=r["drop"] * q, twist=r["twist"] * q, feet=[((-0.095, 0.095)[i] * (1 - q) + x * q, (0.02, -0.03)[i] * (1 - q) + a_ * q, z * q, e_ * q) for i, (x, a_, z, e_) in enumerate(r["feet"])])
            me.pose(A, dict(lids=blink, gaze=(6, -8)), lean=0.06, drop=r["drop"], twist=r["twist"], feet=r["feet"], hands=(None, h1), hint=(0.75, 0.45, -0.55), nod=0.12, turn=0.25)
            st.hero = me.eye.copy()
            fill(st, 0, (HX + 0.5, 4.6, 2.3), (HB[0] + 0.4, HB[1], 1.1), 0.7, 14, (1.0, 0.86, 0.66))
        if w == "lock":
            hl.set(True, 1.0, ease(t, T("locked") + 0.02, T("locked") + 0.42))
            q = ease(t, T("locked") + 0.02, T("locked") + 0.42)
            bk.set(BM, 0, 0, 0.16, cam, e=50, kick=True)
            K_ = V3((HX - 0.36, 0.030, 1.10))
            h = need("ar")
            Z = M.KH.Z
            F_, n_ = V3((-0.44 + 0.16 * q, -0.86, 0.24)), V3((-0.62 - 0.10 * q, 0.42, 0.66 - 0.95 * q))
            n_ = (n_ - F_.normalized() * n_.dot(F_.normalized())).normalized()
            Z.pinch(h.h, K_, F_, n_, 0.010, (0.62, 0.74, 0.84))
            R = G_(V3((0, 0, 0)), F_, n_)
            H_ = G_(K_ - R.to_3x3() @ Z._PIN[(h.h.name if hasattr(h.h, "name") else id(h.h), 0.010)][3], F_, n_)
            h.place(H_, L_(0.20, -0.44, 0.02), CM @ V3((0.75, -0.60, 0.05)), 0.33)
            st.hero = K_
            fill(st, 0, (HX + 0.35, 1.3, 1.9), K_, 0.5, 5.0, (1.0, 0.86, 0.66))
        if w == "out":                                          # the wheel has run down
            q = min(1.0, max(0.0, (T("went") + 0.10 - t) / 0.9))
            hl.set(True, 1.0 - 0.94 * ease(t, t0 - 0.2, t0 + 0.05) if False else 0.10, 1.0)
            bk.set(BM, 0, 0, 0.62 * q ** 0.7 * (0.88 + 0.12 * S(31 * t) * (q < 0.8)), cam, front=-0.9 * q * q, e=80, kick=True)
            st.hero = bk.eye.copy()
            fill(st, 0, (HX + 0.6, HB[1] + 1.9, 2.1), (HB[0], HB[1] + 0.4, 0.8), 0.7, 11, ice)
        if w in ("right", "way", "dont"):                       # behind it
            hl.set(True, 0.0, 1.0)
            Q_ = [(HX - 0.42, 1.06, 0.28), (HX + 0.10, 0.62, 0.0), (HX + 0.52, 1.12, -0.28)]
            k = ease(s, 0.9, 2.3) if w == "right" else 1.0
            if w == "dont":
                on = 0.95 * ease(s, 0.05, 0.75)
                sp = 1.45 * s + 0.25
                bk.set(BM, 0, 0, on, cam, front=sp, e=70, kick=True)
                st.hero = bk.eye.copy()
                fill(st, 0, (HX + 0.7, HB[1] + 1.9, 2.1), (HB[0], HB[1] + 0.3, 0.8), 0.7, 10, ice), fill(st, 1, bk.eye + V3((0.30, -0.1, 0.45)), (HX, 0.9, 1.3), 0.4, 5.0 * on, warm)
            else:
                bk.set(BM, 0, 0, 0.0, cam, kick=True)
                st.hero = V3((HB[0], HB[1] + 0.4, 0.8)).lerp(V3((HX, 0.9, 1.3)), ease(u, 0.3, 0.9) if w == "right" else 1.0)
                fill(st, 0, (HX + 0.6, HB[1] + 1.7, 2.2), (HB[0], HB[1], 0.8), 0.7, 11, ice)
            fill(st, 2, (HX, 0.55, 2.42), (HX, 1.5, 0.5), 0.7, 12, ice)
            three([(x + 0.012 * S(0.7 * t + i), yy, PI + a_ * -1, 0.95 * k, (0.03, 0.02)) for i, (x, yy, a_) in enumerate(Q_)], lids=0.72 + 0.12 * (w == "dont"), smile=0.14)
            puffs([(HX - 0.75 + 0.30 * i, 0.55 + 0.75 * abs(S(1.9 * i)) + 0.35 * ((0.10 * t + 0.31 * i) % 1.0), 0.06 + 0.05 * S(1.3 * i), 0.46, 0.40 * k) for i in range(6)])
    if w == "bed":                                              # somewhere in our house a wheel is turning
        k = ease(t, T("only") - 0.10, T("only") + 0.55) * (0.90 + 0.10 * S(21 * t))
        need("room").set(True, k)
        fill(st, 0, (BX + 1.4, -0.6, 2.2), (BX, 0.8, 0.5), 0.8, 8, ice)
        st.hero = V3((BX, 2.0, 0.3))
    # ------------------------------------------------ the air, and the lens
    bpy.context.view_layer.update()
    M.thick(k_air)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"hook": 0.9, "stop": 1.6, "rink": 0.9, "heath": 0.4, "hills": 0.7, "fogout": 0.5, "coach": 1.1, "half": 1.4, "ask1": 1.2, "stopw": 1.0, "his": 1.1, "pump": 1.1, "pass": 1.0, "think": 1.0, "still": 1.2, "after": 0.9, "gate": 1.3, "ask2": 1.2,
                                "run": 0.6, "circle": 0.4, "spin": 1.7, "came": 1.3, "foot": 0.9, "home": 0.6, "hall": 1.1, "lock": 1.6, "out": 1.2, "right": 1.4, "way": 1.2, "bed": 0.9, "dont": 1.1}[w]
    st.cam_o.data.dof.focus_distance = focus(st, f)


def focus(st, f):
    from mathutils import Vector as V3
    return max(0.10, -(f["cam"].inverted() @ V3(st.hero)).z)


CHOICES = [dict(id="c1", title="WHAT DO YOU DO?", a="STOP", b="KEEP RIDING", wrong="a", rewind="rw1", again="e1-0.15"), dict(id="c2", title="THE GATE IS SHUT", a="RUN", b="SPIN THE WHEEL", wrong="a", rewind="rw2", again="g1-0.15")]
BLACK = [("got1+1.60", "rw1"), ("got2+1.45", "rw2")]
MUTE = [("got1+1.75", "rw1"), ("got2+1.60", "rw2")]
PAIRS = [("me", "bike"), ("me", "gate"), ("me", "hall"), ("me", "coach"), ("me", "lad"), ("me", "rink"), ("lad", "his"), ("coach", "rink"), ("hand", "bike"), ("hand", "hall"), ("bike", "gate"), ("bike", "hall"), ("bike", "rink"), ("bike", "his"), ("wief", "hall"), ("wief", "lad"), ("wief", "his"), ("wief", "gate"), ("wief", "bike"), ("wief", "mound")]


def movers(st):
    import heath as M
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    g = st.got
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = lambda b: [o for o in M.fam(b.g.root) + M.fam(b.h.root) + [o for q in b.g.hands for o in M.fam(q.root)] + [o for q in b.g.arms for e in q for o in M.fam(e)] if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(me=man(g["ik"]), coach=man(g["coach"]), lad=man(g["lad"]), bike=mesh(g["bike"].root), his=mesh(g["his"].root), gate=mesh(g["gate"].root), hall=mesh(g["hall"].root), rink=mesh(g["rink"].root), mound=mesh(g["mound"].root), hand=g["ar"].objs() + g["al"].objs(),
                wief=[o for k in ("w0", "w1", "w2") for o in g[k].objs()]), ("ik_", "la_", "co_", "bk", "lb", "ht_", "hl_", "rk_", "md_", "gt_", "ar", "al", "w0", "w1", "w2", "l_", "h_")


CAPS = []

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    """One sound; `hit` is where in the file its first strike lies, so that `at` is what the eye sees."""
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(name, at, to, vol, **k):
    return (name, at, to, vol, dict(dict(loop=False, fade=0.3, fadein=0.02), **k))


def hum(at, to, speed, vol=0.30, **k):
    """My light: it sings as fast as I ride (metres a second)."""
    return ("dyn_ride", at, to, vol, dict(dict(loop=False, fade=0.05, fadein=0.04, rate=speed / 2.8), **k))


MIX = [
    # hook: a hum that sinks, and a light that goes out with it
    ("heath_fog", "0", "b1-0.15", 0.26, LOOP), hum("0", "1.25", 1.7, 0.42), one("dyn_stop", "1.25", 1.75, 0.42, fade=0.1), tune("fog_hum", "0.90", "a2-0.05", 0.12, start=1.5, fade=0.35, fadein=0.8),
    one("dyn_start", "a2+0.15", 2.85, 0.38, fade=0.05),
    # practice, the heath, the hills
    ("rink_air", "b1-0.15", "heath-0.15", 0.30, LOOP), hum("b1-0.15", "heath-0.15", 1.4, 0.18), hum("heath-0.15", "b2-0.15", 3.1), ("heath_fog", "heath-0.15", "b2-0.15", 0.24, LOOP),
    ("heath_fog", "b2-0.15", "comes-1.30", 0.20, dict(LOOP, lp=700)), ("heath_fog", "comes-1.30", "k1-0.25", 0.24, LOOP), one("fog_rise", "comes+0.45", 3.9, 0.27, 2.0, fade=0.3), tune("fog_hum", "comes-0.20", "k1-0.25", 0.12, fade=0.1, fadein=0.6),
    ("rink_air", "k1-0.25", "d1-0.15", 0.30, dict(LOOP, lp=2600)),
    # somebody beside the path
    hum("d1-0.15", "s1-0.20", 2.8), ("heath_fog", "d1-0.15", "c1", 0.24, LOOP), hum("s1-0.20", "c1", 2.0, 0.26, fade=0.10), ("heath_fog", "c1", "c1_e", 0.10, dict(LOOP, lp=500)),
    # I stop
    ("heath_fog", "w1-0.10", "his-0.15", 0.26, LOOP), hum("w1-0.10", "w1+0.10", 1.9, 0.34, fade=0.02), one("dyn_stop", "w1+0.10", 2.3, 0.40), tune("fog_hum", "his-0.60", "got1+1.60", 0.20, fade=0.03, fadein=0.9),
    ("heath_fog", "his-0.15", "got1+1.60", 0.18, dict(LOOP, lp=600)), one("fog_rise", "got1+1.55", 2.2, 0.62, 2.0, fade=0.04),
    ("vhs_rewind", "rw1", "rw1+1.6", 0.5, ONE),
    # I ride on
    hum("rw1_e", "e1-0.15", 1.7, 0.28), ("heath_fog", "rw1_e", "f2-0.15", 0.24, LOOP), hum("e1-0.15", "e2-0.15", 2.3, 0.28), hum("e2-0.15", "still-0.85", 2.9, 0.28), tune("fog_hum", "still-0.60", "f1-0.15", 0.13, start=2.0, fade=0.1, fadein=0.8),
    hum("f1-0.15", "f2-0.15", 3.2), tune("fog_hum", "after+0.10", "f2-0.15", 0.17, start=1.2, rate=1.14, fade=0.1, fadein=0.5),
    # the gate
    ("heath_fog", "f2-0.15", "c2", 0.24, LOOP), hum("f2-0.15", "f2+1.40", 2.9, 0.30, fade=0.03), one("dyn_stop", "f2+1.40", 2.0, 0.36, rate=0.85), tune("fog_hum", "wasnt-0.35", "c2", 0.16, start=1.0, fade=0.1, fadein=0.8), ("heath_fog", "c2", "c2_e", 0.10, dict(LOOP, lp=500)),
    # I run
    ("skates_run", "w2-0.10", "straight+0.55", 0.46, dict(LOOP, loop=True)), ("heath_fog", "w2-0.10", "s2-0.15", 0.24, LOOP), ("skates_run", "straight+0.55", "s2-0.15", 0.26, dict(LOOP, lp=1500, loop=True)), tune("fog_hum", "straight+0.55", "s2-0.15", 0.22, start=1.4, fade=0.1, fadein=0.3),
    ("heath_fog", "s2-0.15", "got2+1.45", 0.14, dict(LOOP, lp=600)), one("fog_rise", "got2+1.40", 2.2, 0.62, 2.0, fade=0.04),
    ("vhs_rewind", "rw2", "rw2+1.6", 0.5, ONE),
    # the front wheel
    ("heath_fog", "rw2_e", "h1-0.15", 0.24, LOOP), tune("fog_hum", "rw2_e", "spun+0.60", 0.17, start=1.0, fade=0.5, fadein=0.3), one("dyn_spin", "spun-0.05", 2.95, 0.52, 0.02, fade=0.08), one("fog_rise", "came+0.55", 2.3, 0.24, 2.0, rate=1.5, fade=0.5),
    hum("g2-0.15", "until-0.45", 1.9, 0.30, start=0.4), one("gate_kick", "foot-0.11", 3.0, 0.62, 0.02, fade=0.4), hum("until-0.45", "h1-0.15", 3.0, 0.26),
    # indoors
    ("clock_room", "h1-0.15", "v1-0.15", 0.17, LOOP), one("dyn_stop", "h1-0.15", 1.1, 0.22, rate=1.25), one("bike_set", "h1+0.85", 1.5, 0.36, 0.02), one("key_lock", "locked+0.02", 1.7, 0.46, 0.0), one("lamp_off", "went-0.60", 0.9, 0.34),
    one("fog_rise", "h2+0.60", 3.2, 0.26, 2.0, fade=0.6), tune("fog_hum", "right+0.20", "i1-0.15", 0.19, fade=0.15, fadein=1.0),
    # under the door
    hum("i1-0.15", "v1-0.15", 1.4, 0.20, lp=700, fadein=0.7), hum("v1-0.15", "end", 1.7, 0.24, fadein=0.02), tune("fog_hum", "v1-0.10", "end", 0.17, start=1.5, fade=0.1, fadein=0.3),
]
SOUND = dict(drone=[("0", 0.12), ("a2", 0.08), ("b1-0.15", 0.02), ("heath-0.15", 0.08), ("b2-0.15", 0.16), ("comes", 0.24), ("k1-0.25", 0.03), ("d1-0.15", 0.12), ("s1-0.20", 0.24), ("c1", 0.40), ("w1", 0.20), ("out", 0.30), ("got1", 0.46), ("rw1", 0.10),
                    ("e1", 0.12), ("e2", 0.16), ("still", 0.26), ("f1", 0.20), ("f2", 0.24), ("wasnt", 0.32), ("c2", 0.40), ("w2", 0.26), ("circle", 0.36), ("s2", 0.40), ("got2", 0.46), ("rw2", 0.14), ("spun", 0.18), ("came", 0.06), ("g2", 0.05),
                    ("h1-0.15", 0.02), ("went", 0.14), ("right", 0.26), ("way", 0.22), ("i1", 0.14), ("v1-0.15", 0.24), ("tip", 0.12)],
             booms=[("out", 0.24), ("got1+1.60", 0.34), ("on", 0.24), ("wasnt", 0.22), ("circle", 0.20), ("got2+1.45", 0.34), ("went", 0.18), ("v1-0.12", 0.14)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[])
EP = dict(
    slug="dynamo", look="witte", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=CHOICES,
    pairs=PAIRS, black=BLACK, mute=MUTE,
    mix=MIX, sound=SOUND,
    spoken={},
    say=SAY,
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

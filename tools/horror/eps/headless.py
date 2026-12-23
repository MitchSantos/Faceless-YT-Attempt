"""Nightmare Minutes EP26, decision video: Never Take Off Grandpa's Gold Ring (the Dullahan, Ireland). No blood; nobody is hurt on screen.
Folklore: a rider on a black horse who carries his own head; where he stops and calls a name, that person dies (https://en.wikipedia.org/wiki/Dullahan).
That he can not bear gold is told in modern retellings. The grandfather, the ring, the borrowed voice and the last line are ours. Set: gloam.py."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

_V = HERE.parents[1] / "assets/horror/headless_vo.json"
MK = json.loads(_V.read_text())["marks"] if _V.exists() else {}


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lin(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def lerp(t, *keys):
    """Smooth lines through (time, value)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * ease(t, a, b)
    return keys[-1][1]


def sec(x):
    """A moment like "a2-0.20" in seconds."""
    m, o = (x[:-5], float(x[-5:])) if x[-5:-4] in "+-" and len(x) > 5 else (x, 0.0)
    return (MK.get(m, 0.0) if not m.replace(".", "").isdigit() else float(m)) + o


def run(a, b, p0, p1, q0, q1, ln, bob=0.045, step=0.36):
    """The camera of somebody who runs: even speed, a dip at every step."""
    A, B_ = sec(a), sec(b)
    n = max(2, int(round((B_ - A) / (step / 2))))
    out = []
    for k in range(n + 1):
        u = k / n
        p, q = ([x + (y - x) * u for x, y in zip(*r)] for r in ((p0, p1), (q0, q1)))
        dz, dx = bob * (1 if k % 2 else -1), 0.35 * bob * math.sin(k * math.pi / 2)
        p[2] += dz
        p[0] += dx
        q[2] += dz * 0.4
        out.append((f"{a}+{u * (B_ - A):.3f}", *look(tuple(p), tuple(q), ln, *(("cut",) if k == 0 else ()))))
    return out


# (from, until, name of the shot, light)
SHOTS = (("0", "look-0.25", "hook", "sunset"), ("look-0.25", "a2-0.35", "eyes", "sunset"), ("a2-0.35", "sleep-0.30", "wash", "kitchen"), ("sleep-0.30", "a3-0.35", "sleep", "lamp"), ("a3-0.35", "walked-0.45", "nurse", "ward"),
         ("walked-0.45", "a4-0.35", "palm", "day"), ("a4-0.35", "v1-0.25", "phone", "window"), ("v1-0.25", "he-0.25", "call", "window"), ("he-0.25", "a5-0.35", "gold", "window"), ("a5-0.35", "sun-0.20", "run", "low"),
         ("sun-0.20", "a6-0.35", "gates", "low"), ("a6-0.35", "at-0.30", "past", "last"), ("at-0.30", "a6_e-0.45", "window", "last"), ("a6_e-0.45", "w1+0.05", "c1", "last"), ("w1+0.05", "up-0.30", "wall", "last"),
         ("up-0.30", "rw1", "dark", "last"), ("rw1", "b1-0.15", "c1", "last"), ("b1-0.15", "b2-0.30", "put", "last"), ("b2-0.30", "b3-0.35", "stops", "last"), ("b3-0.35", "in-0.45", "lower", "last"),
         ("in-0.45", "v2_e-0.05", "talk", "last"), ("v2_e-0.05", "w2", "c2", "last"), ("w2", "rw2", "pick", "last"), ("rw2", "d1-0.15", "c2", "last"), ("d1-0.15", "all-0.30", "still", "night0"),
         ("all-0.30", "d2-0.35", "night", "night"), ("d2-0.35", "first-0.25", "dawn", "dawn"), ("first-0.25", "d3-0.35", "name", "dawn"), ("d3-0.35", "puts-0.45", "bring", "ward"), ("puts-0.45", "v3-0.35", "puts", "ward"),
         ("v3-0.35", "d4-0.45", "same", "ward"), ("d4-0.45", "end+9", "last", "wardnight"))
KITCHEN, WARD = ("wash", "phone", "call", "gold"), ("sleep", "nurse", "bring", "puts", "same", "last")
# sky a, sky b, how far; sun: where from, colour, energy; how much cold air; the head's light, its mist; exposure
LIGHT = dict(sunset=("sunset", None, 0, (-0.105, -1, 0.10), (1.0, 0.42, 0.16), 2.2, 0.35, 0.75, 0.40), low=("sunset", "dusk", 0.25, (-0.105, -1, 0.07), (1.0, 0.36, 0.14), 1.7, 0.40, 0.9, 0.6),
             last=("sunset", "dusk", 0.82, (-0.105, -1, 0.06), (1.0, 0.28, 0.15), 0.55, 0.55, 1.0, 0.32), kitchen=("sunset", None, 0, (-0.105, -1, 0.10), (1.0, 0.42, 0.16), 2.0, 0.35, 0.0, 0.0),
             window=("sunset", "dusk", 0.10, (-0.105, -1, 0.10), (1.0, 0.40, 0.15), 1.8, 0.35, 0.0, 0.0), lamp=("night", None, 0, (0.4, -1, 0.8), (0.5, 0.65, 1.0), 0.25, 0.5, 0.0, 0.0),
             ward=("dawn", None, 0, (-0.55, -1, 0.75), (1.0, 0.88, 0.72), 1.9, 0.8, 0.0, 0.0), day=("dawn", None, 0, (0.6, -0.5, 0.8), (1.0, 0.90, 0.78), 2.2, 0.5, 0.0, 0.0),
             night0=("dusk", "night", 0.45, (0.5, 0.6, 0.8), (0.45, 0.62, 1.0), 0.16, 0.6, 1.0, 0.8), night=("night", None, 0, (0.5, 0.6, 0.8), (0.45, 0.62, 1.0), 0.20, 0.5, 1.0, 0.9),
             dawn=("dawn", None, 0, (0.35, 1.0, 0.16), (1.0, 0.60, 0.34), 2.5, 0.35, 0.55, 0.30), wardnight=("dusk", "night", 0.35, (0.5, -1, 0.8), (0.45, 0.60, 1.0), 0.25, 0.5, 0.0, 0.0))
RY = -2.05                                                      # where the horse stands before the ring


def shot(T, t):
    return next(((n, T(a), T(b), li) for a, b, n, li in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import gloam as Z
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.015, 1600
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 7.0
    st.sky, st.sc = Z.Sky(sc), sc
    m = st.m = Z.mats()
    rng = random.Random(3)
    st.road = Z.Road(sc, m)
    st.kit, st.ward = Z.Kitchen(sc, m, rng), Z.Ward(sc, m, rng, st.road.win)
    st.horse, st.man = Z.Steed(sc, m), Z.Dullahan(m)
    st.ring = Z.Ring(m)
    st.me = [E.myhand(f"me{s}", m, m["mine"], m["minen"], m["hoodie"], s, size=0.98) for s in (-1, 1)]
    st.nurse = E.myhand("nurse", m, m["glove"], m["glove"], m["scrub"], 1, 0.120, 0.60, size=0.97)
    st.slab = Z.near_mesh(rng, bpy.data.materials["g_rock2"], 3, 0.22)
    st.slab = Z.D.put(st.slab, 0.0, 0.0, 0.0, (0.115, 0.090, 0.030), 0.4)
    st.slab.name = "g_slab"
    peb = Z.near_mesh(rng, bpy.data.materials["g_rock"], 3, 0.2)
    peb = Z.D.put(peb, 0.003, 0.012, 0.037, (0.015, 0.0105, 0.0125), 0.2)
    st.road.obs += [st.slab, peb]
    st.puffs = E.Puffs("l_puff", 7, True)
    st.far = Z.HU.halo("l_far", (0.62, 1.0, 0.26))
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    st.W = {k: BI.words("headless", (k,)) for k in ("v2", "v3")}
    st.rider = st.man.all() + [o for o in Z.fam(st.horse.root) + Z.fam(st.horse.tack)]
    hos = set(Z.fam(st.road.hos))
    st.hos, st.out = [o for o in st.road.obs if o in hos], [o for o in st.road.obs if o not in hos]
    sc.view_settings.exposure = 0.50
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    act(st, f)
    st.cam_o.data.dof.focus_distance = focus(st, f)            # after everybody is in place


def act(st, f):
    import birch as BI
    import gloam as Z
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, li = shot(T, t)
    u = (t - t0) / (t1 - t0)
    cam = f["cam"].translation
    B, grip, H = Z.B, Z.B.grip, st.horse
    inside = w in KITCHEN + WARD
    m["goldk"].default_value = dict(last=0.16, sleep=0.12, puts=0.08, bring=0.08, nurse=0.06, put=0.06, c2=0.06, stops=0.08, night=0.05, call=0.06).get(w, 0.035)
    # ---- the light of the hour
    a, b, k, sd, col, e, east, glow, hz = LIGHT[li]
    turn = 0.0
    if w in ("still", "night"):
        turn = 0.06 * (t - T("d1")) + 1.15 * ease(t, T("all-0.30"), T("d2+0.4"))
    if w == "still":
        k = 0.35 + 0.65 * ease(t, t0, t1 - 0.2)
    if w == "gates":
        k = 0.25 + 0.35 * u
    st.sky.set(a, b, k, turn=turn, drift=0.012 * t + (0.5 * ease(t, T("all-0.30"), T("d2+0.4")) if w == "night" else 0), east=1.0 if w in ("run", "window", "dark") else east)
    if w == "dawn":
        e = e * ease(t, t0 - 0.4, T("comes+0.75"))
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, 0.03
    st.sun.matrix_world = (-V3(sd)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    for k_ in range(3):
        fill(st, k_, (0, 0, 80), (0, 0, 0), 1, 0, (1, 1, 1))
    for k_ in range(7):
        st.puffs.set(k_, (0, 0, -50), cam, 1, 0, (1, 1, 1))
    # ---- what is there at all
    Z.show(st.kit.obs, w in KITCHEN), Z.show(st.ward.obs, w in WARD), Z.show(st.hos, w not in WARD), Z.show(st.rider, not inside and w != "palm")
    for h in st.me + [st.nurse]:
        h.place()
    st.ring.place()
    st.far((0, 0, -60), cam, 1, 0)
    gates = [1.0] * 4
    if w == "gates":
        gates = [ease(t, T("every-0.95") + 1.02 * (3 - j), T("every-0.95") + 1.02 * (3 - j) + 1.15) for j in range(4)]
    dark = 1 - (ease(t, T("dark+0.02"), T("dark+0.07")) if w == "dark" else 0.0)
    if w in ("run", "hook", "eyes"):
        gates = [0.0 if w == "run" else 1.0] * 4
    st.road.set(cam, gates, dark, 1.0, float(w not in WARD))
    if inside:
        rooms(st, T, t, w, t0, t1, cam)
        return
    # ---- the rider
    Y = lambda *p: lerp(t, *p)    # noqa: E731
    p = dict(x=0.0, y=-60.0, run=0.0, amp=1.0, brace=0.0, neck=0.0, nod=0.0, yaw=0.0, wind=0.05, rear=0.0, paw=0.0, heading=180.0)
    q = dict(wind=0.05, hold=(0.42, -0.34, 2.13), look=(0.0, 0.0), jaw=0.0, smile=0.0, lids=0.0, lean=0.0, twist=0.0, rein=0.0, tip=0.0, roll=0.0)
    up = V3((8.0, 60.0, 12.0))                                  # what he looks for: the bright window
    aim, dist = up, None
    seek = (0.24 * S(t * 1.7) + 0.10 * S(t * 4.1), 0.05 * S(t * 2.3))
    if w in ("hook", "eyes"):
        y0 = -4.35 if w == "hook" else -2.70
        p["y"] = y0 + 0.62 * (t - t0)
        aim = V3((3.0 * S(1.1 * t + 0.4), 9.0, 2.6 + 0.5 * S(0.8 * t)))
        q.update(look=seek, smile=0.15 + 0.35 * (w == "eyes") * ease(t, T("look"), T("look+1.0")), hold=(0.44, -0.36, 2.13 + 0.03 * S(t * 1.4)))
    if w == "gates":
        p.update(y=-76 + 8.2 * (t - t0), run=1.0, wind=0.9)
        q.update(wind=0.95, lean=0.10)
    if w in ("past", "window", "c1"):
        y = {"past": -8.6, "window": -7.6, "c1": -6.0}[w] + (0.80 if w != "c1" else 1.1) * (t - t0)
        p["y"], p["wind"] = y, 0.10
        aim = up if w != "past" else V3((1.6, 9.0, 5.2))
        q.update(look=(0.0, 0.0) if w != "past" else (0.10 + 0.05 * S(t * 1.3), 0.10), smile=0.3, hold=(0.45, -0.38, 2.15), tip=-0.04)
    if w in ("wall", "dark"):
        g = T("rides+0.25")
        p.update(y=2.3 + 5.4 * (t - T("past-0.25")) if w == "wall" else 9 + 6.5 * (t - t0), run=1.0, wind=0.9)
        q.update(wind=0.95, lean=0.16, hold=(0.46, -0.42, 2.12))
        _ = g
    if w == "put":
        p.update(y=-34 + 5.0 * (t - t0), run=1.0, wind=0.8)
        q.update(wind=0.8, lean=0.10)
    if w == "stops":
        s0, s1 = T("stops-0.10"), T("stops+0.55")
        v = 9.0
        k = lin(t, s0, s1)
        y1 = RY - v * (s1 - s0) * 0.5                           # he brakes from full gallop to nothing
        y = y1 - v * (s0 - t) if t < s0 else y1 + v * (s1 - s0) * (k - 0.5 * k * k)
        br = ease(t, s0 - 0.05, s0 + 0.18) * (1 - ease(t, s1 + 0.25, s1 + 0.75))
        x = Y((T("left-0.30"), 0.0), (T("left+0.45"), 0.62), (T("right-0.28"), 0.62), (T("right+0.55"), -0.62), (T("cant-0.12"), -0.62), (T("cant+0.35"), -0.25))
        dx = (x - Y((T("left-0.34"), 0.0), (T("left+0.41"), 0.62), (T("right-0.32"), 0.62), (T("right+0.51"), -0.62), (T("cant-0.16"), -0.62), (T("cant+0.31"), -0.25))) / 0.04
        mv = min(1.0, abs(dx) * 1.2)
        p.update(x=x, y=y - 0.10 * mv, run=1 - ease(t, s0, s1), amp=max(1 - ease(t, s0, s1), 0.8 * mv), brace=br, wind=0.9 * (1 - ease(t, s0, s1 + 0.1)) - 0.25 * br, neck=-14 * br + 6 * mv, nod=16 * br, yaw=-16 * max(-1, min(1, dx * 0.9)),
                 heading=180 - 15 * max(-1, min(1, dx * 0.9)) + 38 * ease(t, T("cant-0.25"), T("cant+0.30")) * (1 - ease(t, T("cant+1.0"), T("cant+1.45"))), rear=0.55 * ease(t, T("cant-0.02"), T("cant+0.42")) * (1 - ease(t, T("cant+0.85"), T("cant+1.30"))))
        q.update(wind=0.9 * (1 - k) + 0.05, lean=0.10 * (1 - k) - 0.22 * br, rein=br, look=(0.2 * S(t * 3), -0.25 * k))
        aim = up.lerp(V3((0.0, 0.0, 0.0)), 0.96 * ease(t, s1, s1 + 0.5))
        dist = y + (x - 0) * 1.4
        for k_ in range(5):                                     # gravel dust from his hooves
            d_ = lin(t, s0 + 0.04 * k_, s0 + 1.7)
            if 0 < d_ < 1:
                st.puffs.set(k_, V3((-0.5 + 0.25 * k_, RY - 0.4 + 0.5 * d_, 0.12 + 0.30 * d_)), cam, 0.35 + 0.75 * d_, 0.42 * (1 - d_) ** 1.3 * min(1, d_ * 8), (0.30, 0.20, 0.20), t * 0.5)
    if w in ("lower", "talk", "c2", "pick", "still", "night"):
        lo = ease(t, T("b3-0.10"), T("head+0.95")) if w == "lower" else 1.0
        if w in ("still", "night"):
            lo = 1 - ease(t, T("d1-0.15"), T("dont+0.75"))
        A0, A1 = V3((0.44, -0.36, 2.13)), V3((0.47, -0.78, 1.72))
        h_ = A0.lerp(A1, lo)
        p.update(y=RY, amp=0.0, paw=0.0, neck=2 * S(t * 0.7), nod=2 * S(t * 0.9), yaw=6 * S(t * 0.45))
        aim = V3((0.30 * S(t * 0.9), 2.0, 0.55 + 0.1 * S(t * 0.7)))
        q.update(hold=tuple(h_), lean=0.16 * lo, look=(0.34 * S(t * 1.25 + 0.5), -0.08 + 0.10 * S(t * 1.9)), smile=0.2 + 0.3 * lo)
        if w == "talk":
            j = BI.talk(st.W["v2"], t)
            q.update(jaw=1.15 * j, smile=0.45 - 0.35 * j + 0.40 * ease(t, T("v2_e-0.25"), T("v2_e")), tip=0.10 * S(t * 2.2) * (j > 0))
            aim = V3((0.55 + 0.45 * S(t * 0.8), 1.6, 0.95))
        if w in ("c2", "pick"):
            aim = V3((0.0, 0.0, 0.02)) if w == "pick" else V3((0.05, 0.4, 0.15))
            q.update(look=(0.1 * S(t * 1.3), -0.10), smile=0.55)
        if w == "still":
            aim = V3((0.0, 6.0, 1.7))
            q.update(look=(0.30 * S(t * 0.8), 0.04 * S(t)))
        if w == "night":
            aim = V3((0.0, 6.0, 1.7))
            q.update(look=(0.42 * S(t * 5.3) * (S(t * 3.1) > -0.3), 0.1 * S(t * 4.1)))
            p.update(neck=5 * S(t * 3.1), nod=4 * S(t * 4.3), yaw=12 * S(t * 2.3))
        if w == "pick":
            up_ = ease(t, T("got2-0.60"), T("got2+0.05")) * (1 - ease(t, T("got2+0.55"), T("got2+0.95")))
            g = max(0.0, t - T("got2+0.55"))
            p.update(rear=0.80 * up_, y=RY + 2.5 * g * g + 0.25 * g, run=ease(t, T("got2+0.5"), T("got2+0.9")), amp=ease(t, T("got2+0.6"), T("got2+0.9")), wind=0.5 * ease(t, T("got2-0.5"), T("got2+0.8")), paw=ease(t, T("nothing"), T("nothing+0.2")) * (1 - ease(t, T("got2-0.75"), T("got2-0.60"))))
            r = ease(t, T("pick+0.55"), T("nothing+0.3"))
            q.update(hold=tuple(A1.lerp(V3((0.44, -0.30, 2.16)), r)), lean=0.16 * (1 - r) - 0.12 * up_, smile=0.5 + 0.5 * r, jaw=0.5 * ease(t, T("got2-0.5"), T("got2+0.1")))
            aim = V3((0.0, 0.0, 0.02)).lerp(V3((0.0, 3.0, 1.0)), r)
    if w in ("dawn", "name"):
        p.update(y=RY, amp=0.0, neck=2 * S(t * 0.7), nod=2 * S(t * 0.9))
        a0, a1_ = T("turns-0.25"), T("turns+1.35")
        k = ease(t, a0, a1_)
        p.update(heading=180 - 108 * k, x=-0.35 * k, amp=0.85 * (ease(t, a0, a0 + 0.2) - ease(t, a1_ - 0.25, a1_)))
        dist = 1.5 * k
        aim = V3((0.0, 6.0, 1.9))
        q.update(look=(0.2 * S(t * 0.9), 0), smile=0.25)
        if w == "name":
            g = max(0.0, t - T("name+0.75"))
            r = ease(t, T("looks-0.42"), T("looks+0.10"))
            aim = V3((3.5, 2.5, 1.9)).lerp(V3(cam), r)
            j = ease(t, T("says+0.02"), T("says+0.22")) * (1 - ease(t, T("name-0.02"), T("name+0.16"))) + 0.7 * ease(t, T("name+0.14"), T("name+0.30")) * (1 - ease(t, T("name+0.42"), T("name+0.62")))
            q.update(look=(0.35 * (1 - r), 0.0), jaw=0.85 * j, smile=0.3 + 0.5 * ease(t, T("name+0.55"), T("name+0.95")), hold=(0.50, -0.30, 2.10), tip=0.05)
            _ = g
    wx, wy = p.pop("x"), p.pop("y")
    hd = p.pop("heading")
    H.ride(wx, wy, hd, dist=(wy if dist is None else dist) + 200.0, t=t, **p)
    aim_ = aim
    sway = 0.02 * S(t * 2.4)
    q["twist"] += sway
    st.man.pose(H, cam, t=t, aim=aim_, glow=glow * (0.92 + 0.08 * S(t * 7.0) * S(t * 3.1)), haze=hz, **q)
    if li in ("last", "night0", "night", "low"):                # a little of the evening sky from our side, or he is only a hole in it
        y_ = wy + (3.2 if w not in ("window",) else -2.2)
        fill(st, 0, (1.9, y_, 3.6), (0, wy, 1.5), 2.2, {"last": 135, "low": 34, "night0": 60, "night": 30}[li], (0.80, 0.60, 0.95) if li != "night" else (0.45, 0.62, 1.0))
    if li == "sunset":
        fill(st, 0, (1.8, wy + 3.2, 3.2), (0, wy, 1.5), 2.2, 75, (0.95, 0.66, 0.80))
    # breath of the horse in the cold
    if w in ("lower", "still", "night", "dawn", "c2") or (w == "stops" and t > T("stops+0.7")):
        for k_ in (5, 6):
            z = (t * 0.55 + 0.5 * k_) % 1.0
            nose = 0.5 * (H.bits[0] + H.bits[1]) + V3((0, 0.16, -0.05)) if w != "dawn" else 0.5 * (H.bits[0] + H.bits[1])
            st.puffs.set(k_, nose + V3((0.12 * z * (-1) ** k_, 0.42 * z, -0.10 * z)), cam, 0.09 + 0.30 * z, 0.14 * (1 - z) ** 1.5 * min(1, z * 6), (0.42, 0.36, 0.44) if li != "night" else (0.16, 0.19, 0.28), t * 0.4)
    ours(st, T, t, w, t0, u, cam, f)


LIE = 0.0438                                                    # the ring's middle above the road when it lies on the stone


def lying():
    """The ring on its stone, tipped a little so that one sees through it."""
    from mathutils import Matrix
    return Matrix.Translation((0.004, 0.030, LIE)) @ Matrix.Rotation(-0.75, 4, "X")


def ours(st, T, t, w, t0, u, cam, f):
    """Your hands out on the road, and the ring."""
    import gloam as Z
    from mathutils import Matrix, Vector as V3
    tr, rot, S = Matrix.Translation, Matrix.Rotation, math.sin
    grip, R = Z.B.grip, st.me[1]
    M = f["cam"]
    c3 = M.to_3x3()
    see = lambda x, y, d: M @ V3((x, y, -d))    # noqa: E731    # a place in the picture: right, up, how far away
    if w == "palm":
        k = ease(t, T("walked+0.45"), T("walked+1.05"))
        c = tuple(a + (b - a) * k for a, b in zip((0.20, 0.23, 0.26, 0.28), (0.86, 0.90, 0.92, 0.94)))
        R.set(c, 0.25 + 0.55 * k)
        G = grip(see(0.040, -0.150 + 0.010 * S(t * 7), 0.43), c3 @ V3((-0.28, 0.80, -0.52)), c3 @ V3((-0.05, 0.62, 0.78)))
        R.place(G)
        st.ring.place(G @ tr((0.004, -0.0235, 0.055)) @ rot(math.pi / 2 - 0.25, 4, "X"))
    if w == "run":
        for i, s in enumerate((-1, 1)):
            q = S(2 * math.pi * (t - t0) / 0.72 + math.pi * i)
            st.me[i].set((0.90, 0.93, 0.94, 0.94), 0.8)
            st.me[i].place(grip(see(s * (0.150 - 0.03 * max(0, q)), -0.225 + 0.085 * q, 0.40 + 0.07 * q), c3 @ V3((-s * 0.42, 0.62, -0.60)), c3 @ V3((-s * 0.80, -0.35, 0.10))))
    if w == "c1":
        R.set((0.20, 0.23, 0.26, 0.28), 0.22)
        k = ease(t, t0 - 0.30, t0 + 0.55)
        G = grip(see(0.062, -0.330 + 0.145 * k, 0.43), c3 @ V3((-0.30, 0.78, -0.55)), c3 @ V3((-0.05, 0.64, 0.77)))
        R.place(G)
        st.ring.place(G @ tr((0.003, -0.0232, 0.060)) @ rot(math.pi / 2 - 0.45, 4, "X"))
    if w == "wall":
        k = 1 - ease(t, T("jump+0.10"), T("jump+0.45"))
        if k > 0.01:                                            # one hand on the wall as you go over
            st.me[0].set((0.30, 0.32, 0.34, 0.36), 0.2)
            st.me[0].place(grip((-1.80, 1.60, 1.12), (-0.95, 0.15, -0.20), (-0.05, 0, -1)))
    if w in ("put", "pick", "c2"):
        F, n = V3((-0.42, -0.62, -0.66)), V3((-0.62, -0.25, 0.60)) * 1.0
        n = V3((-0.80, 0.10, -0.55))
        L = lying()
        top = L.translation + V3((0.0, -0.007, 0.0085))
        away = V3((0.17, 0.34, 0.20))
        if w == "put":
            a_, b_ = T("put-0.05"), T("down+0.10")
            k = ease(t, a_, b_)
            off = ease(t, T("down+0.30"), T("down+0.95"))
            p = top + away * (1 - k) + (away * off if off > 0 else V3())
            Z.pinch(R, p, F, n, 0.021 + 0.022 * ease(t, T("down+0.14"), T("down+0.30")))
            st.ring.place(tr(p - top) @ L if t < T("down+0.14") else L)
        elif w == "c2":
            Z.pinch(R, top + away * 0.42 + V3((0.004 * S(t * 9), 0, 0.003 * S(t * 7))), F, n, 0.043)
            st.ring.place(L)
        else:
            k = ease(t, t0 - 0.05, T("pick+0.30"))
            off = ease(t, T("pick+0.45"), T("pick+1.25"))
            p = top + away * 0.42 * (1 - k) + away * 1.25 * off
            Z.pinch(R, p, F, n, 0.043 - 0.022 * ease(t, T("pick+0.20"), T("pick+0.38")))
            st.ring.place(L if t < T("pick+0.38") else tr(p - top) @ L)
    if w in ("stops", "lower", "talk", "still", "night", "dawn", "name"):
        st.ring.place(lying())
    if w in ("stops", "c2", "put", "pick", "still", "night"):   # a glint that stays warm when everything else goes blue
        fill(st, 1, (0.45, 1.15, 0.95), (0, 0, 0.03), 0.30, 7.5 if w in ("put", "pick", "c2") else 4.5, (1.0, 0.70, 0.54))
    if w == "wall":
        fill(st, 1, (-3.9, 0.8, 2.6), (-1.8, 1.5, 1.0), 0.8, 16, (0.62, 0.55, 1.0))
    if w == "c1":
        fill(st, 1, see(-0.42, 0.28, 0.05), see(0.03, -0.16, 0.43), 0.25, 1.9, (1.0, 0.72, 0.58))


def rooms(st, T, t, w, t0, t1, cam):
    """The kitchen, and the room on the top floor."""
    import birch as BI
    import gloam as Z
    from mathutils import Matrix, Vector as V3
    tr, rot, S = Matrix.Translation, Matrix.Rotation, math.sin
    grip, K, W = Z.B.grip, st.kit, st.ward
    u = (t - t0) / (t1 - t0)
    for h in K.old:
        h.place()
    if w in KITCHEN:
        A = K.at
        st.kit.stream.set((0, 0, -50), (0, 0, -50.1), (0, 0, -50.2))
        buzz = 0.0
        if w == "phone":
            z = (t - T("phone+0.05")) % 1.55
            buzz = float(t > T("phone+0.05")) * (z < 0.95)
        K.call(0 if w in ("wash", "gold") else 1 if w == "phone" and t > T("phone+0.05") else 2 if w == "call" else 0, t - T("v1") + 1.0, buzz, t)
        fill(st, 0, A(0.35, 1.3, 2.25), A(0, -0.2, 0.95), 0.9, 15, (1.0, 0.74, 0.48))
        fill(st, 1, A(-0.25, -1.55, 2.25), A(0.0, -0.10, 0.90), 0.5, 48, (1.0, 0.50, 0.26))
        sit = tr(A(-0.300, -0.222, K.TOP + 0.0150)) @ rot(0.34, 4, "X")
        if w == "wash":                                         # forty years at the same sink
            h0, h1 = K.old                                      # h0 wears it: back of the hand to us
            c = Z.mixc("soft", "flat", 0.55 + 0.15 * S(t * 1.6))
            rub = S(t * 3.4)
            h0.set(c, 0.25)
            h0.place(grip(A(0.655 + 0.008 * S(t * 1.7), -0.150, 0.992 + 0.006 * S(t * 2.1)), V3((-0.86, -0.46, -0.16)), V3((-0.16, -0.12, -1))))
            h1.set((0.42, 0.45, 0.48, 0.52), 0.55)
            h1.place(grip(A(0.395 + 0.020 * rub, -0.145, 0.978 + 0.006 * rub), V3((0.64, -0.70, -0.26)), V3((0.26, -0.08, 1))))
            G, r = Z.on_finger(h0, 2, c, 0.27)
            st.ring.place(G, r)
            K.stream.set(A(0.5, -0.372, 1.095), A(0.5, -0.362, 1.05), A(0.5, -0.35, 0.83))
        elif w == "phone":
            st.ring.place(sit)
        elif w == "call":
            R = st.me[1]
            F, n = V3((-0.10, -0.80, -0.55)), V3((-0.60, 0.25, -0.70))
            top = sit.translation + V3((0, 0.006, 0.003))
            k, off = ease(t, T("before-0.25"), T("before+0.32")), ease(t, T("before+0.48"), T("before+1.0"))
            p = top + V3((-0.05, 0.34, 0.20)) * (1 - k) + V3((0.0, 0.10, 0.14)) * off
            Z.pinch(R, p, F, n, 0.043 - 0.022 * ease(t, T("before+0.30"), T("before+0.44")))
            st.ring.place(sit if t < T("before+0.44") else tr(p - top) @ sit)
        elif w == "gold":                                       # held up against the window; far out something green moves
            R = st.me[1]
            p = A(-0.02, -0.02, 1.395 + 0.003 * S(t * 2))
            Z.pinch(R, p + V3((0, 0, -0.0105)), V3((0.35, -0.42, 0.84)), V3((0.92, 0.20, -0.30)), 0.0060)
            st.ring.place(tr(p) @ rot(math.pi / 2, 4, "X") @ rot(0.5 + 0.25 * S(t * 1.1), 4, "Y"))
            far = V3((-108.5 + 1.6 * (t - t0), -205.0, 6.6))
            st.far(far, cam, 5.5, 0.9 * ease(t, t0 + 0.25, t0 + 0.8))
        return
    # ---- the room
    A = W.at
    wt = T("rw1") * 0
    _ = wt
    pose = dict(look=(-0.55, 1, 0.05), lids=0.30, smile=0.3, breath=S(t * 1.5))
    glass = (0.80, 0.90, 1.0)
    if w != "last" and w != "sleep":
        fill(st, 0, A(0.1, 3.6, 2.5), A(0.9, 1.4, 0.8), 1.3, 30, (1.0, 0.87, 0.72)), fill(st, 1, A(0.0, 0.25, 1.75), A(0.8, 1.5, 0.8), 1.1, 24, glass)
    W.lk.inputs["Emission Strength"].default_value = 3.0 if w in ("sleep", "last") else 0.6
    base = [(V3((0.86, W.by - 0.20, W.top + 0.165)), V3((-0.75, 0.30, -0.10)), V3((0, 0, -1))), (V3((0.90, W.by + 0.24, W.top + 0.150)), V3((-0.80, -0.35, -0.08)), V3((0, 0, -1)))]
    if w == "sleep":                                            # his hand beside his face, the ring on it
        fill(st, 0, A(1.05, 2.75, 1.75), A(1.2, 1.42, 1.25), 0.30, 15.0, (1.0, 0.66, 0.36)), fill(st, 1, A(0.1, 0.3, 1.9), A(1.2, 1.4, 1.2), 1.0, 9.0, (0.45, 0.60, 1.0))
        br = 0.004 * S(t * 1.9)
        base[0] = (V3((1.012 - br, W.by - 0.070, W.top + 0.440 + br)), V3((0.22, 0.86, 0.30)), V3((0.846, -0.05, -0.533)))
        pose.update(look=(-0.35, 0.80, 0.22), roll=0.16, lids=1.0, smile=0.15, hands=base, curls=((0.20, 0.23, 0.26, 0.31), "rest"), thumbs=(0.2, 0.2))
        W.pose(**pose)
        G, r = Z.on_finger(W.hands[0], 2, (0.20, 0.23, 0.26, 0.31), 0.27)
        st.ring.place(G, r)
    if w == "nurse":                                            # she slides it off
        c = (0.10, 0.10, 0.10, 0.14)
        base[0] = (V3((0.80, W.by + 0.02, W.top + 0.190)), V3((-0.95, 0.28, 0.08)), V3((0, 0.10, -1)))
        pose.update(hands=base, curls=(c, "rest"))
        W.pose(**pose)
        k = lerp(t, (t0 + 0.55, 0.0), (T("nurse+0.75"), 0.50), (T("nurse+0.95"), 0.50), (T("scan+0.25"), 1.45))
        slide(st, W.hands[0], c, k, st.nurse, V3((0.86, -0.12, -0.42)), V3((-0.05, 1.0, -0.12)), t)
    if w == "bring":                                            # you hold it out to him
        q = ease(t, t0 - 0.3, T("bring+0.35"))
        L_ = st.me[1]
        L_.set((0.20, 0.23, 0.26, 0.28), 0.2)
        G = grip(A(0.46 + 0.10 * q, W.by + 0.86 - 0.16 * q, 1.13), V3((0.62, -0.75, 0.10)), V3((-0.10, 0.10, 1)))
        L_.place(G)
        st.ring.place(G @ tr((0.003, -0.0232, 0.060)) @ rot(math.pi / 2 - 0.35, 4, "X"))
        d = G.translation - A(*W.hc)
        pose.update(look=tuple((d.normalized() * 0.8 + V3((0, 0.35, 0.05)))), eyes=(0.0, -0.10 + 0.16 * ease(t, T("bring+0.9"), T("bring+1.2"))), smile=0.2 + 0.8 * ease(t, T("bring+0.2"), T("bring+0.9")), lids=0.35 - 0.1 * q)
        W.pose(**pose)
    if w == "puts":
        L_ = st.me[0]
        c = (0.08, 0.08, 0.08, 0.12)
        L_.set(c, 0.15)
        L_.place(grip(A(0.655, W.by + 0.66, W.top + 0.330 + 0.002 * S(t * 2)), V3((0.70, -0.71, 0.02)), V3((0.06, 0.06, -1))))
        W.pose(**pose)
        k = lerp(t, (t0 + 0.10, 1.35), (T("puts+0.30"), 1.02), (T("finger+0.12"), 0.0))
        w_, F, n = slide(st, L_, c, k, W.hands[1], V3((-0.80, 0.57, -0.18)), V3((-0.58, -0.81, 0.0)), t, off=ease(t, T("finger+0.40"), T("finger+1.0")))
        base[1] = (w_ - W.o0, F, n)
        curl = W.hands[1].last
        pose.update(hands=base, curls=("rest", tuple(curl[:4])), thumbs=(0.2, curl[4]))
        W.pose(**pose)
    if w == "same":
        j = BI.talk(st.W["v3"], t)
        q = ease(t, T("wants-0.20"), T("wants+0.25")) * (1 - ease(t, T("never-0.45"), T("never-0.08")))
        me = V3((0.86, 2.40, 1.46)) - W.hc
        win = V3((0.10, 0.2, 1.40)) - W.hc
        d = me.normalized().lerp(win.normalized(), 0.62 * q)
        nod = 0.05 * S((t - T("never")) * 7) * (t > T("never")) * (1 - ease(t, T("never+0.9"), T("never+1.3")))
        pose.update(look=tuple(d), eyes=(-0.42 * q, 0.02), jaw=0.80 * j, smile=0.75 - 0.55 * ease(t, T("wants-0.3"), T("wants+0.1")) + 0.45 * ease(t, T("v3_e-0.1"), T("v3_e+0.3")), lids=0.30 + 0.70 * max(0.0, 1 - abs((t - t0) % 2.9 - 1.6) / 0.09), tip=nod)
        W.pose(**pose)
    if w == "last":                                             # and out there, where the road comes over the hill
        W.pose(**pose)
        fill(st, 0, A(1.35, 2.75, 1.75), A(0.05, 1.3, 1.45), 0.35, 11.0, (1.0, 0.70, 0.42)), fill(st, 1, A(-0.9, 2.4, 1.9), A(0.0, 1.3, 1.45), 0.6, 2.2, (0.55, 0.66, 1.0))
        L_ = st.me[0]
        c = (0.10, 0.12, 0.13, 0.18)
        L_.set(c, 0.12)
        L_.place(grip(A(0.030, 1.30, 1.325 + 0.003 * S(t * 1.8)), V3((-0.10, -0.12, 1)), V3((0.12, -1, -0.10))))
        G, r = Z.on_finger(L_, 2, c, 0.27)
        st.ring.place(G, r)
        far = A(-0.33, 0, 1.62) - cam
        st.far(cam + far.normalized() * 60, cam, 1.15 + 0.10 * S(t * 7), 1.25 * ease(t, T("why+0.05"), T("why+0.75")))


def slide(st, h, c, k, by, F, n, t, off=0.0):
    """The ring on the ring finger of hand h, k from its place (0) to the fingertip (1) and beyond, held by the finger and thumb of hand by."""
    import gloam as Z
    from mathutils import Matrix, Vector as V3
    u = 0.27 + 0.73 * min(1.0, k)
    G, r = Z.on_finger(h, 2, c, u)
    G0, r0 = Z.on_finger(h, 2, c, 0.27)
    ax = G.to_3x3() @ V3((0, 0, 1))
    if k > 1:
        d = (k - 1)
        G = Matrix.Translation(ax * 0.075 * d + V3((0, 0, 0.055 * d))) @ G
    st.ring.place(G, r0)
    at = G.translation + (G.to_3x3() @ V3((0, 1, 0))) * r0 * 0.35 + (-F).normalized() * 0.004 + V3((-0.05, 0.09, 0.10)) * off
    w_ = Z.pinch(by, at, F, n, 2.05 * r0 + 0.020 * min(1.0, off * 3))
    return w_, F, n


def focus(st, f):
    from mathutils import Vector
    w, *_ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    A, W = st.kit.at, st.ward.at
    by = st.ward.by
    if w == "window":
        return 2.0 + 60 * ease(t, T("window-0.35"), T("window+0.15"))
    if w == "last":
        return max(0.2, (st.ring.o.matrix_world.translation - c).length) + 9 * ease(t, T("why-0.1"), T("why+0.45"))
    if w == "gold":
        return max(0.2, (st.ring.o.matrix_world.translation - c).length) + 6 * ease(t, T("gold+0.10"), T("gold+0.40"))
    if w in ("c1", "palm", "wash", "nurse", "puts", "put", "sleep", "call", "phone"):
        d = max(0.12, (st.ring.o.matrix_world.translation - c).length)
        return d if w != "c1" else 0.70
    if w == "c2":
        return 0.62
    if w in ("run", "gates"):
        return 14.0
    P = {"dark": (14, 165, 25), "bring": st.ward.o0 + st.ward.hc, "same": st.ward.o0 + st.ward.hc}.get(w, st.man.eye if w not in ("stops", "pick", "night") else (0, -1.0, 1.0))
    _ = A, W, by
    return max(0.15, (Vector(P) - c).length)


def movers(st):
    import gloam as Z
    mesh = lambda *r: [o for q in r for o in Z.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = [o for o in st.man.all() if o.type == "MESH" and not o.name.startswith(("dulla_hair", "dulla_tail", "dulla_back", "dulla_brow"))]
    out = {"horse": [st.horse.ob], "man": man, "me0": mesh(st.me[0].root), "me1": mesh(st.me[1].root), "nurse": mesh(st.nurse.root), "ring": [st.ring.o], "head": [o for o in man if o.name.startswith("dulla")],
           "coat": [o for o in man if not o.name.startswith("dulla")], "gates": [o for g in st.road.gate for o in mesh(g)], "old0": mesh(st.kit.old[0].root), "old1": mesh(st.kit.old[1].root), "gp0": mesh(st.ward.hands[0].root), "gp1": mesh(st.ward.hands[1].root),
           "gpf": [st.ward.head.ob], "bed": [o for o in st.ward.obs if o.name.startswith(("w_blanket", "w_pil", "w_bar", "w_leg"))], "sink": [o for o in st.kit.obs if o.name.startswith(("k_sinkp", "k_top", "k_tap", "k_saucer", "p_b"))],
           "wall": [o for o in st.road.obs if o.name.startswith("g_wall")]}
    return out, ("g_tufts", "g_strip", "g_gravel", "g_puddle")


def once(n, a, secs, g):
    b, d = (a.rsplit("+", 1) if "+" in a else (a.rsplit("-", 1)[0], "-" + a.rsplit("-", 1)[1]))
    return (n, a, f"{b}{float(d) + secs:+.3f}", g, dict(loop=False, fadein=0.002, fade=0.06))


def _k(x, y, z):
    return (-118.0 + x, -60.0 + y, 1.2 + z)


def _w(x, y, z):
    """The room's own axes; the window's place follows from the hospital (gloam.Road)."""
    return (14.0 + (-20.8 + 2.75 * 9) + x, 165.0 - 0.4 + y, 15.0 - 0.4 + 2.4 + 3.3 * 3 - 1.55 + z)


C1 = look((0.34, 1.35, 1.62), (-0.12, -6.0, 1.50), 30)
C2 = look((0.075, 0.46, 0.185), (-0.06, -2.0, 0.62), 24)
EP = dict(
    slug="headless", look="gloaming", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True,
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="GET OFF THE ROAD", b="DROP THE RING", wrong="a", rewind="rw1", again="b1-0.15"), dict(id="c2", title="NOW WHAT?", a="PICK IT UP", b="DON'T MOVE", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("head", "horse"), ("head", "coat"), ("coat", "horse"), ("horse", "gates"), ("coat", "gates"), ("horse", "wall"), ("coat", "wall"), ("me1", "ring"), ("me0", "ring"), ("me1", "horse"), ("old0", "old1"), ("old0", "sink"), ("old1", "sink"), ("nurse", "gp1"), ("nurse", "bed"),
           ("gp1", "bed"), ("gp0", "bed"), ("gp1", "me0"), ("gp1", "gpf"), ("me1", "sink")],
    black=[("got1+1.60", "rw1"), ("got2+1.70", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.85", "rw2")],
    camera=[
        (0, *look((0.55, 1.55, 1.42), (-0.16, -4.0, 1.66), 40)), ("look-0.25", *look((0.45, 1.30, 1.44), (-0.18, -3.4, 1.72), 42)),
        ("look-0.25", *look((-0.62, 0.10, 1.76), (-0.43, -2.3, 1.86), 58, "cut")), ("a2-0.35", *look((-0.58, 0.55, 1.78), (-0.43, -1.1, 1.86), 58)),
        ("a2-0.35", *look(_k(0.46, 0.36, 1.50), _k(0.52, -0.26, 0.98), 34, "cut")), ("ring-0.10", *look(_k(0.49, 0.18, 1.34), _k(0.54, -0.23, 0.99), 40)), ("sleep-0.30", *look(_k(0.50, 0.08, 1.26), _k(0.54, -0.22, 0.99), 46)),
        ("sleep-0.30", *look(_w(0.62, 2.40, 1.56), _w(1.155, 1.44, 1.285), 60, "cut")), ("a3-0.35", *look(_w(0.66, 2.32, 1.53), _w(1.155, 1.44, 1.275), 62)),
        ("a3-0.35", *look(_w(0.56, 2.10, 1.24), _w(0.64, 1.47, 0.86), 44, "cut")), ("walked-0.45", *look(_w(0.52, 2.02, 1.20), _w(0.57, 1.47, 0.88), 46)),
        *run("walked-0.45", "a4-0.35", (0.0, 60.0, 1.64), (0.0, 57.4, 1.62), (0.05, 53.4, 0.62), (0.05, 50.8, 0.62), 32, 0.012, 0.56),
        ("a4-0.35", *look(_k(-0.36, 0.46, 1.44), _k(-0.37, -0.34, 1.02), 32, "cut")), ("v1-0.25", *look(_k(-0.36, 0.36, 1.38), _k(-0.37, -0.32, 0.98), 34)),
        ("v1-0.25", *look(_k(-0.36, 0.10, 1.24), _k(-0.372, -0.225, 0.90), 38, "cut")), ("he-0.25", *look(_k(-0.36, 0.08, 1.20), _k(-0.372, -0.225, 0.91), 39)),
        ("he-0.25", *look(_k(0.02, 0.34, 1.42), _k(-0.025, -0.62, 1.405), 42, "cut")), ("a5-0.35", *look(_k(0.02, 0.30, 1.42), _k(-0.025, -0.62, 1.405), 46)),
        *run("a5-0.35", "sun-0.20", (0.1, 34.0, 1.62), (0.1, 41.0, 1.62), (7.0, 120.0, 9.0), (8.0, 127.0, 9.5), 30),
        *run("sun-0.20", "a6-0.35", (0.25, -6.4, 1.62), (0.25, 7.6, 1.62), (0.0, -30.0, 0.9), (0.0, -16.0, 1.0), 30, 0.030, 0.40),
        ("a6-0.35", *look((0.62, -2.2, 1.52), (-0.18, -8.0, 1.80), 44, "cut")), ("at-0.30", *look((0.50, -2.6, 1.54), (-0.22, -6.8, 1.83), 46)),
        ("at-0.30", *look((-0.98, -9.45, 1.96), (0.14, -1.0, 2.40), 40, "cut")), ("window-0.25", *look((-0.98, -8.95, 1.97), (0.22, 0.0, 2.52), 41)), ("a6_e-0.45", *look((-1.10, -7.60, 2.05), (13.4, 160.0, 25.6), 76)),
        ("a6_e-0.45", *look((0.34, 1.20, 1.62), (-0.12, -6.0, 1.50), 30, "cut")), ("c1", *C1), ("w1+0.05", *C1),
        ("w1+0.05", *look((-0.70, 1.35, 1.62), (-2.6, 2.1, 0.85), 28, "cut")), ("jump+0.10", *look((-1.90, 1.80, 1.84), (-3.2, -1.8, 1.10), 28)), ("jump+0.55", *look((-3.45, 2.3, 1.22), (-0.2, -1.35, 1.55), 26)), ("rides-0.05", *look((-3.45, 2.3, 1.24), (-0.2, 0.75, 1.55), 26)), ("past-0.25", *look((-3.45, 2.3, 1.24), (-0.2, 2.35, 1.55), 26)), ("past+0.15", *look((-3.45, 2.3, 1.24), (-0.1, 4.5, 1.55), 26)), ("past+0.45", *look((-3.45, 2.3, 1.25), (0.0, 6.1, 1.60), 27)), ("up-0.30", *look((-3.45, 2.3, 1.26), (0.2, 8.6, 1.75), 28)),
        ("up-0.30", *look((-3.2, 3.2, 1.30), (6.6, 100.0, 11.5), 32, "cut")), ("window1", *look((-3.2, 3.4, 1.34), (10.5, 130.0, 19.0), 50)), ("got1", *look((-3.2, 3.5, 1.36), (14.0, 165.0, 26.6), 72)), ("rw1", *look((-3.2, 3.6, 1.37), (14.8, 165.0, 27.0), 82)),
        ("rw1", "@c1", "cut"), ("b1-0.15", "@c1"),
        ("b1-0.15", *look((0.13, 0.56, 0.36), (0.02, -0.10, 0.10), 34, "cut")), ("down", *look((0.11, 0.47, 0.27), (0.01, -0.12, 0.08), 36)), ("b2-0.30", *look((0.08, 0.42, 0.19), (-0.01, -0.80, 0.16), 34)),
        ("b2-0.30", *look((0.09, 0.46, 0.165), (-0.02, -3.0, 0.92), 22, "cut")), ("left-0.4", *look((0.08, 0.45, 0.160), (0.0, -2.0, 0.78), 22)), ("b3-0.35", *look((0.06, 0.43, 0.155), (-0.02, -2.0, 0.82), 22)),
        ("b3-0.35", *look((0.85, 1.15, 1.42), (-0.22, -1.9, 1.62), 36, "cut")), ("in-0.45", *look((0.55, 0.85, 1.36), (-0.34, -1.6, 1.52), 40)),
        ("in-0.45", *look((-0.10, 0.62, 1.16), (-0.46, -1.27, 1.385), 50, "cut")), ("v2_e-0.05", *look((-0.22, 0.16, 1.22), (-0.46, -1.27, 1.385), 54)),
        ("v2_e-0.05", *look((0.080, 0.49, 0.190), (-0.06, -2.0, 0.62), 24, "cut")), ("c2", *C2), ("w2", *C2),
        ("w2", *C2), ("nothing-0.2", *look((0.085, 0.54, 0.215), (-0.07, -2.0, 0.80), 24)), ("got2-0.5", *look((0.08, 0.72, 0.36), (-0.05, -2.0, 1.20), 23)), ("got2+0.5", *look((0.07, 0.95, 0.42), (-0.03, -2.0, 1.45), 22)), ("rw2", *look((0.06, 1.0, 0.40), (-0.02, -2.0, 1.55), 22)),
        ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"),
        ("d1-0.15", *look((0.42, 1.95, 1.22), (-0.10, -2.0, 1.45), 30, "cut")), ("all-0.30", *look((0.36, 1.70, 1.24), (-0.12, -2.0, 1.50), 31)),
        ("all-0.30", *look((0.52, 1.10, 0.200), (-0.05, -2.0, 1.72), 20, "cut")), ("d2-0.35", *look((0.44, 1.00, 0.205), (-0.05, -2.0, 1.80), 20)),
        ("d2-0.35", *look((0.42, 1.90, 1.24), (-0.08, -2.0, 1.45), 30, "cut")), ("first-0.25", *look((0.40, 1.70, 1.26), (0.05, -2.0, 1.45), 31)),
        ("first-0.25", *look((0.30, 1.05, 1.66), (0.02, -1.75, 1.72), 38, "cut")), ("looks+0.10", *look((0.28, 0.85, 1.70), (0.02, -1.6, 1.82), 46)), ("d3-0.35", *look((0.24, 0.55, 1.74), (0.02, -1.6, 1.85), 54)),
        ("d3-0.35", *look(_w(0.24, 2.72, 1.54), _w(1.06, 1.45, 1.25), 38, "cut")), ("puts-0.45", *look(_w(0.29, 2.62, 1.52), _w(1.08, 1.45, 1.26), 40)),
        ("puts-0.45", *look(_w(0.60, 2.46, 1.31), _w(0.80, 1.92, 0.99), 44, "cut")), ("v3-0.35", *look(_w(0.62, 2.40, 1.28), _w(0.79, 1.94, 0.99), 47)),
        ("v3-0.35", *look(_w(0.80, 2.46, 1.44), _w(1.25, 1.42, 1.36), 42, "cut")), ("wants-0.1", *look(_w(0.80, 2.40, 1.44), _w(1.22, 1.42, 1.37), 43)), ("never-0.2", *look(_w(0.82, 2.36, 1.45), _w(1.22, 1.42, 1.38), 44)), ("d4-0.45", *look(_w(0.84, 2.28, 1.45), _w(1.25, 1.42, 1.385), 48)),
        ("d4-0.45", *look(_w(0.05, 1.90, 1.50), _w(-0.02, 0.0, 1.53), 40, "cut")), ("end", *look(_w(0.05, 1.82, 1.50), _w(-0.03, 0.0, 1.55), 43)),
    ],
    mix=[
        # the road at sunset: wind in the grass, and his horse
        ("curtain_wind", 0, "a2-0.35", 0.30, dict(fade=0.05, fadein=0.02, lp=1500)), ("hooves_slow", 0, "a2-0.35", 0.62, dict(fade=0.05, fadein=0.01)), ("horse_breath", "nohead-0.55", "holding+0.6", 0.30, dict(loop=False, fade=0.4, fadein=0.03)), ("wool_coat", "holding-0.1", "holding+1.1", 0.30, dict(loop=False, fade=0.3)),
        # his forty years with it
        ("kitchen_tap", "a2-0.35", "sleep-0.30", 0.24, dict(fade=0.05, fadein=0.05)), ("kitchen_clock", "a2-0.35", "sleep-0.30", 0.26, dict(fade=0.05, fadein=0.05)), ("old_sleep", "sleep-0.30", "a3-0.35", 0.62, dict(loop=False, fade=0.05, fadein=0.05)),
        ("ward_quiet", "a3-0.35", "walked-0.45", 0.40, dict(fade=0.05, fadein=0.05)), ("wool_coat", "nurse-0.3", "nurse+0.7", 0.16, dict(loop=False, fade=0.3)), ("gravel_walk", "walked-0.45", "a4-0.35", 0.55, dict(fade=0.05, fadein=0.03)), ("dawn", "walked-0.45", "a4-0.35", 0.34, dict(fade=0.05, fadein=0.05)),
        # the call
        ("kitchen_clock", "a4-0.35", "a5-0.35", 0.30, dict(fade=0.05, fadein=0.05)), *[("phone_buzz", f"phone+{0.05 + 1.55 * k:.2f}", f"phone+{1.10 + 1.55 * k:.2f}", 0.46, dict(loop=False, fade=0.05, fadein=0.003)) for k in range(1)],
        ("curtain_wind", "a4-0.35", "a5-0.35", 0.18, dict(fade=0.05, fadein=0.2, lp=700)), ("ring_stone", "gold-0.32", "gold+0.6", 0.16, dict(loop=False, fade=0.2, fadein=0.002)),
        # you run, and the gates open one after the other, each one nearer
        ("gravel_walk", "a5-0.35", "sun-0.20", 0.90, dict(fade=0.05, fadein=0.03, rate=1.62)), ("breath_in", "a5-0.30", "sun-0.20", 0.30, dict(fade=0.05, fadein=0.03, rate=1.3)), ("curtain_wind", "a5-0.35", "a6-0.35", 0.34, dict(fade=0.05, fadein=0.05, lp=1500)),
        *[("iron_gate", f"every+{-1.00 + 1.02 * k:.2f}", f"every+{1.6 + 1.02 * k:.2f}", 0.20 + 0.10 * k, dict(loop=False, fade=0.5, fadein=0.02, rate=(0.92, 1.06, 0.98, 0.86)[k], lp=(1100, 1700, 2800, 6000)[k])) for k in range(4)],
        ("hooves_run", "behind-0.6", "a6-0.35", 0.46, dict(fade=0.05, fadein=3.2, lp=1800)),
        # right next to you, at a walk
        ("hooves_slow", "a6-0.35", "w1+0.05", 0.60, dict(fade=0.05, fadein=0.05)), ("curtain_wind", "a6-0.35", "rw1", 0.32, dict(fade=0.05, fadein=0.05, lp=1500)), ("horse_breath", "even-0.2", "at-0.3", 0.34, dict(loop=False, fade=0.2, fadein=0.05)), ("breath_cold", "at-0.2", "at+2.4", 0.24, dict(loop=False, fade=0.4, rate=0.8)),
        # over the wall
        ("run_leaves", "w1+0.05", "jump+0.60", 0.62, dict(fade=0.1, fadein=0.03)), ("wool_coat", "jump+0.05", "jump+0.9", 0.40, dict(loop=False, fade=0.3)), ("body_fall", "jump+0.48", "jump+2.0", 0.34, dict(loop=False, fade=0.4, fadein=0.01, rate=1.15)),
        ("hooves_run", "jump+0.10", "past+0.5", 0.92, dict(fade=0.5, fadein=0.35)), ("hooves_run", "past+0.10", "dark+0.6", 0.40, dict(fade=1.4, fadein=0.4, lp=1000, start=2.0)), ("lamp_out", "dark-0.03", "dark+1.4", 0.40, dict(loop=False, fade=0.5, fadein=0.002)),
        # the ring on the stone
        ("curtain_wind", "b1-0.15", "c2", 0.26, dict(fade=0.05, fadein=0.05, lp=1300)), ("hooves_run", "b1-0.15", "b2-0.30", 0.52, dict(fade=0.05, fadein=2.6, lp=1500)), ("wool_coat", "put-0.2", "put+0.6", 0.30, dict(loop=False, fade=0.3)), ("ring_stone", "down+0.12", "down+1.4", 0.52, dict(loop=False, fade=0.3, fadein=0.001)),
        ("hooves_run", "b2-0.30", "stops+0.25", 1.05, dict(fade=0.30, fadein=0.02, start=1.0)), ("gravel_stop", "stops-0.05", "stops+2.0", 0.72, dict(loop=False, fade=0.5, fadein=0.01)), ("horse_breath", "stops+0.55", "left+0.3", 0.50, dict(loop=False, fade=0.3, fadein=0.03)),
        ("hooves_slow", "left-0.35", "left+0.55", 0.72, dict(loop=False, fade=0.12, fadein=0.03)), ("hooves_slow", "right-0.32", "right+0.62", 0.72, dict(loop=False, fade=0.12, fadein=0.03, start=1.0)), ("horse_breath", "cant-0.10", "b3-0.35", 0.66, dict(loop=False, fade=0.3, fadein=0.02, rate=1.22)), ("hooves_slow", "cant+1.0", "b3-0.2", 0.80, dict(loop=False, fade=0.1, fadein=0.02, start=0.5)),
        # he bends down to you
        ("wool_coat", "b3-0.10", "head+1.0", 0.46, dict(loop=False, fade=0.4, fadein=0.05, rate=0.8)), ("horse_breath", "talk-0.2", "v2-0.2", 0.22, dict(loop=False, fade=0.4, rate=0.85)), ("breath_cold", "v2-0.55", "v2+0.3", 0.34, dict(loop=False, fade=0.2, rate=0.75)),
        ("curtain_wind", "c2", "rw2", 0.26, dict(fade=0.05, fadein=0.05, lp=1300)), ("ring_stone", "pick+0.34", "pick+1.0", 0.24, dict(loop=False, fade=0.2, fadein=0.001, rate=1.1)), ("wool_coat", "pick+0.5", "pick+1.4", 0.40, dict(loop=False, fade=0.3)),
        ("hooves_slow", "nothing", "got2-0.55", 0.66, dict(loop=False, fade=0.1, fadein=0.02)), ("horse_breath", "got2-0.62", "got2+1.0", 0.90, dict(loop=False, fade=0.3, fadein=0.02, rate=1.35)), ("hooves_run", "got2+0.45", "rw2", 1.15, dict(fade=0.03, fadein=0.03, start=0.5)),
        # all night
        ("marsh_night", "d1-0.15", "d2-0.35", 0.46, dict(fade=0.4, fadein=0.3)), ("curtain_wind", "d1-0.15", "d2-0.35", 0.22, dict(fade=0.3, fadein=0.05, lp=900)), ("horse_breath", "neither-0.1", "all+0.8", 0.26, dict(loop=False, fade=0.8, rate=0.85)),
        # and at sunrise he goes
        ("marsh_dawn", "d2-0.35", "d3-0.35", 0.50, dict(fade=0.05, fadein=0.5)), ("hooves_slow", "turns-0.25", "turns+1.4", 0.66, dict(loop=False, fade=0.15, fadein=0.03)), ("wool_coat", "looks-0.45", "looks+0.4", 0.34, dict(loop=False, fade=0.3)),
        ("breath_cold", "says-0.1", "d3-0.38", 0.42, dict(loop=False, fade=0.4, fadein=0.05, rate=0.72)),
        # the room on the top floor
        ("ward_quiet", "d3-0.35", "d4-0.45", 0.36, dict(fade=0.05, fadein=0.05)), ("wool_coat", "puts-0.2", "puts+0.8", 0.18, dict(loop=False, fade=0.3)), ("ring_stone", "finger+0.30", "finger+0.9", 0.07, dict(loop=False, fade=0.2, fadein=0.002, rate=0.9)),
        ("ward_quiet", "d4-0.45", "end", 0.26, dict(fade=0.8, fadein=0.05)), ("curtain_wind", "d4-0.45", "end", 0.24, dict(fade=0.8, fadein=0.2, lp=900)), ("hooves_slow", "why+0.1", "end", 0.30, dict(fade=0.5, fadein=0.5, lp=900)),
    ],
    sound=dict(drone=[(0, 0.9), ("holding", 0.7), ("look", 1.0), ("a2-0.35", 0.25), ("sleep", 0.2), ("a3", 0.2), ("walked", 0.3), ("a4", 0.5), ("v1", 0.7), ("gold", 0.9), ("a5", 0.7), ("behind", 0.9), ("falls", 1.2), ("a6-0.35", 0.8), ("at", 1.0), ("c1", 0.9), ("w1", 0.8), ("past", 0.6), ("window1", 0.6),
                      ("dark", 1.1), ("got1", 1.0), ("rw1", 0.1), ("b1", 0.6), ("b2", 0.9), ("stops+0.6", 0.4), ("cant", 0.8), ("b3", 0.7), ("in", 0.9), ("v2", 0.6), ("c2", 0.9), ("w2", 0.6), ("nothing", 1.0), ("got2", 1.3), ("rw2", 0.1), ("d1", 0.6), ("all", 0.5), ("d2", 0.25), ("first", 0.5), ("says", 0.8),
                      ("d3-0.35", 0.12), ("v3", 0.18), ("wants", 0.6), ("d4", 0.7), ("end", 0.3)],
               booms=[("nohead", 0.34), ("falls+0.35", 0.24), ("a6-0.35", 0.20), ("dark", 0.36), ("stops+0.50", 0.28), ("v2-0.10", 0.26), ("got2+0.05", 0.40), ("name", 0.26), ("wants", 0.22), ("why+0.35", 0.26)], heart=[("c1", "c1_e"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="That rider has no head. He's holding it up... so it can look for your grandpa.", pre=0.35, post=0.7, marks={"rider": "rider", "nohead": "no", "holding": "holding", "look": "look", "grandpa": "grandpa"}),
        dict(id="a2", text="For forty years, your grandpa never took off his gold ring. Not to wash. Not to sleep.", post=0.6, marks={"forty": "forty", "ring": "ring", "wash": "wash", "sleep": "sleep"}),
        dict(id="a3", text="This morning, a nurse did. For a scan. And you walked home with it.", post=0.7, marks={"nurse": "nurse", "scan": "scan", "walked": "walked"}),
        dict(id="a4", text="At sunset, the phone rings.", post=0.4, marks={"sunset": "sunset", "phone": "phone"}),
        dict(id="v1", text="Bring my ring back! Before dark. He can't cross gold!", voice="grampst", post=0.6, marks={"before": "before", "he": "He", "gold": "gold"}),
        dict(id="a5", text="So you run. The sun is going down. And behind you, every gate on the road falls open.", post=0.6, marks={"run": "run", "sun": "sun", "behind": "behind", "every": "every", "falls": "falls"}),
        dict(id="a6", text="He doesn't even look at you. He's looking at that window, up on the hill.", post=0.5, marks={"even": "even", "at": "at@2", "window": "window"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You jump the wall, and he rides right past you. And up on the hill, one window goes dark.", post=0.3, marks={"jump": "jump", "rides": "rides", "past": "past", "up": "up", "window1": "window", "dark": "dark"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you put the ring down, right in the middle of the road.", pre=1.7, post=0.5, marks={"put": "put", "down": "down", "middle": "middle"}),
        dict(id="b2", text="And the horse stops. He tries the left. He tries the right. He can't cross it.", post=0.8, marks={"stops": "stops", "left": "left", "right": "right", "cant": "can't"}),
        dict(id="b3", text="Then the head starts to talk. In your grandpa's voice.", post=0.5, marks={"head": "head", "talk": "talk", "in": "In"}),
        dict(id="v2", text="Good job, kid. Now bring me my ring.", voice="grampsh", post=0.6, marks={"now": "Now", "ring2": "ring"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You pick it up. And now there's nothing in his way.", post=0.4, marks={"pick": "pick", "nothing": "nothing"}),
        dict(id="got2", hold=2.3),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you don't move. And neither does he. All night.", pre=1.7, post=1.0, marks={"dont": "don't", "neither": "neither", "all": "All"}),
        dict(id="d2", text="When the sun comes up, he turns around. But first, he looks at you. And he says your name.", post=1.0, marks={"comes": "comes", "turns": "turns", "first": "first", "looks": "looks", "says": "says", "name": "name"}),
        dict(id="d3", text="You bring your grandpa his ring. And he puts it on your finger.", post=0.6, marks={"bring": "bring", "puts": "puts", "finger": "finger"}),
        dict(id="v3", text="I did the same for your grandma. He wants you now. Never take it off.", voice="gramps", post=0.7, marks={"same": "same", "wants": "wants", "never": "Never"}),
        dict(id="d4", text="And now you know why he never did.", post=1.9, marks={"why": "why"}),
    ],)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

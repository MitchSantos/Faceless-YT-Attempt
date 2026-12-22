"""Nightmare Minutes EP17, told: Seven Shadows (the Hide-Behind). No blood, nobody is hurt on screen.
Folklore of the American lumber camps: the thing that is always behind something, however fast you turn, and the men who walked out to the
timber and did not come back. Old Pete, his mirror, the widest pine and the count of the shadows are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

MX, MY = -13.0, 9.0                       # the tree with the mirror
PX, PY, PR = 16.0, 8.0, 1.02              # the widest pine
AX, AY = -11.0, -13.0                     # the tree with the axe in it
CX, CY = 48.0, 0.0                        # the clearing
WALK = 0.85                               # how fast they go home, metres a second
GAP = 1.42                                # from man to man


def look(p, q, ln, *cut, turns=0):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])) + 360 * turns, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(t, *keys):
    """Straight lines through (time, value)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * (t - a) / (b - a)
    return keys[-1][1]


# (from, until, name of the shot, light)
SHOTS = (("0", "a2-0.25", "hook", "day"), ("a2-0.25", "a3-0.25", "camp", "day"), ("a3-0.25", "tree-0.20", "turns", "day"), ("tree-0.20", "rock-0.22", "tree", "day"), ("rock-0.22", "or-0.25", "rock", "day"), ("or-0.25", "a4-0.30", "you", "day"),
         ("a4-0.30", "all-0.15", "alone", "day"), ("all-0.15", "b1-0.35", "axe", "day"), ("b1-0.35", "hung-0.60", "pete", "eve"), ("hung-0.60", "looked-0.25", "hang", "eve"), ("looked-0.25", "b2-0.30", "over", "eve"), ("b2-0.30", "b3-0.35", "glass", "eve"),
         ("b3-0.35", "sat-0.25", "pine", "eve"), ("sat-0.25", "b4-0.22", "sits", "eve"), ("b4-0.22", "b5-0.35", "none", "dusk"), ("b5-0.35", "heard-0.25", "listen", "night"), ("heard-0.25", "c1-0.45", "orbit", "night"),
         ("c1-0.45", "scratch-0.55", "dawn", "dawn"), ("scratch-0.55", "c2-0.30", "alive", "dawn"), ("c2-0.30", "sun-0.30", "file", "low"), ("sun-0.30", "c3-0.30", "front", "low"), ("c3-0.30", "end+9", "count", "low"))
# low sky, high sky, strength, mist, sun strength, sun colour, exposure
LIGHT = dict(day=((0.60, 0.69, 0.78), (0.18, 0.33, 0.56), 0.85, (0.40, 0.50, 0.60), 7.5, (1.0, 0.72, 0.38), 0.25),
             eve=((0.62, 0.58, 0.60), (0.18, 0.26, 0.46), 0.70, (0.37, 0.41, 0.49), 6.5, (1.0, 0.60, 0.27), 0.25),
             dusk=((0.20, 0.25, 0.36), (0.055, 0.085, 0.17), 0.60, (0.115, 0.155, 0.235), 0.5, (0.65, 0.72, 1.0), 0.45),
             night=((0.060, 0.105, 0.170), (0.020, 0.040, 0.082), 1.0, (0.036, 0.066, 0.108), 3.2, (0.48, 0.68, 1.0), 0.45),
             dawn=((0.98, 0.74, 0.52), (0.28, 0.38, 0.58), 0.80, (0.62, 0.50, 0.41), 8.0, (1.0, 0.70, 0.40), 0.05),
             low=((0.74, 0.72, 0.72), (0.20, 0.34, 0.56), 0.62, (0.43, 0.47, 0.51), 9.0, (1.0, 0.70, 0.36), 0.10))
SUN = dict(hook=(-0.75, -0.55, -0.42), camp=(0.45, -0.85, -0.38), turns=(-0.80, -0.45, -0.42), tree=(-0.85, 0.35, -0.42), rock=(-0.75, -0.50, -0.42), you=(-0.80, -0.45, -0.42), alone=(0.60, -0.70, -0.42), axe=(-0.80, 0.30, -0.45),
           pete=(-0.75, -0.55, -0.36), hang=(-0.55, 0.65, -0.36), over=(-0.70, 0.55, -0.36), glass=(-0.80, 0.45, -0.36), pine=(-0.80, 0.42, -0.36), sits=(-0.85, 0.35, -0.36), none=(-0.5, 0.5, -0.7), listen=(-0.55, 0.45, -0.62), orbit=(-0.35, -0.70, -0.60),
           dawn=(-0.25, 0.92, -0.26), alive=(-0.70, 0.62, -0.26), file=(-0.85, 0.35, -0.36), front=(0.30, -0.90, -0.34), count=(-0.92, 0.10, -0.40))


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import timber as W
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 400
    st.cam_o.data.dof.use_dof = True
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = W.mats()
    st.trees = W.forest(random.Random(11), m)
    L = W.Logger
    st.pete = L(m, "pete", 1.12, "wool1", "pants", "felt", "felt", "white", 1.0, 3, 12000, True)
    st.gone = L(m, "gone", 1.14, "wool5", "pants2", "toque", "knitr", "red", 0.5, 5, 5000)
    st.me = L(m, "me", 1.15, "wool4", "pants", "cap", "felt2", "brown", 1.0, 7, 4500)
    st.men = [L(m, "ma", 1.18, "wool2", "pants2", "toque", "knitg", "black", 1.0, 9, 3500), L(m, "mb", 1.10, "wool3", "pants", "felt", "felt2", "brown", 0.5, 11, 3500),
              L(m, "mc", 1.16, "wool6", "pants", "cap", "felt", "red", 1.0, 13, 3500), L(m, "md", 1.12, "wool2", "pants2", "felt", "felt", "black", 0.5, 15, 3500)]
    st.axes = [W.Axe(m, f"axe{k}") for k in range(5)]
    st.thing, st.glass, st.lamp = W.Hider(sc, m), W.Glass(m), W.Lantern(m, sc)
    st.tw = dict(a=W.Twigs(m, "ta", 0.192, length=0.36, s=1, seed=1), b=W.Twigs(m, "tb", 0.192, length=0.34, s=-1, seed=2),
                 sl=W.Twigs(m, "tsl", 0.077, 4, 0.200, 0.030, 0.0070, 3), sr=W.Twigs(m, "tsr", 0.077, 4, 0.200, 0.030, 0.0070, 4), p=W.Twigs(m, "tp", PR * 0.985, 4, 0.40, 0.078, 0.0125, 5, -1))
    st.over = W.laid(m, "tr", bpy.data.objects["t_boulder"], (1.30, 1.38, 1.46, 1.535), 9.75, 0.52, 0.0125, 6)
    st.paw = W.Limb(1, dict(m, skin=m["thing"], cloth=m["thing"]))
    for o in [o for e in (st.paw.u, st.paw.f, st.paw.h) for o in W.fam(e)]:
        if o.name.startswith("g_sleeve"):
            bpy.data.objects.remove(o)
        elif o.name.startswith("g_nail"):
            o.data.materials.clear(), o.data.materials.append(m["claw"])
    st.fall = W.Fall(m)
    st.mist = W.Mist(random.Random(2), [(x, y, hw, h, k) for x, y, hw, h, k in ((0.5, 9.0, 7, 1.7, 0.30), (-3.0, 16.0, 9, 2.4, 0.34), (4.0, -13.0, 8, 2.0, 0.30), (MX + 1.0, MY + 6.0, 7, 1.8, 0.30), (PX, PY + 5.0, 8, 2.0, 0.30), (PX - 2.0, PY - 13.0, 9, 2.4, 0.42), (AX, AY + 4.5, 7, 1.7, 0.32), (CX, CY + 15.0, 11, 2.2, 0.30))])
    import hollow as HO
    from mathutils import Vector
    r = W.trunk("mirror", 1.86)
    HO.log("t_stub", Vector((MX, MY - r + 0.05, 1.868)), Vector((MX + 0.012, MY - r - 0.150, 1.885)), 0.0125, m["bark"], 3, None, m["cutw"])
    r = W.trunk("axe", 1.12)
    nt = W._loft("t_notch", [(-0.105, 0.002, 0.002, 0), (-0.060, 0.020, 0.030, 0), (0.0, 0.026, 0.046, 0), (0.060, 0.020, 0.030, 0), (0.105, 0.002, 0.002, 0)], m["cutw"], None, 24, 1.0)
    nt.matrix_world = W.tr((AX, AY - r + 0.006, 1.12)) @ W.rot(math.pi / 2, 4, "Y")
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 0
    return sc


GOLD = dict(day=0.30, eve=0.22, dusk=0.035, night=0.010, dawn=0.24, low=0.20)      # how much the needles shine by themselves


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def file_y(T, t):
    """Where the last man is in the clearing."""
    return CY - 4.2 + WALK * (t - T("c3-0.30"))


def animate(st, f):
    import birch as BI
    import timber as W
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    on = lambda *a: w in a    # noqa: E731
    # ---- light
    lo, hi, k, mi, se, scol, ex = LIGHT[lk]
    if w == "none":                                             # the last of the light goes
        q = (t - t0) / (t1 - t0)
        mi, k = tuple(a * (1.25 - 0.5 * q) for a in mi), k * (1.25 - 0.5 * q)
    if w == "count":
        mi, k = (0.35, 0.38, 0.41), 0.50
    st.sky(lo, hi, k), BI.mist(mi)
    for q in st.m["glow"]:
        q.default_value = GOLD[lk]
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.012
    st.sun.matrix_world = V3(SUN[w]).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    for a in st.area:
        a.data.energy = 0
    for g in (st.pete, st.gone, st.me, *st.men):
        g.hide()
    for a in st.axes:
        a.hide()
    st.thing.hide(), st.glass.hide(), st.lamp.set()
    st.thing.show(w != "count")
    for a in st.tw.values():
        a.set()
    for e in (st.paw.u, st.paw.f, st.paw.h, *[q for q, _ in st.over]):
        e.matrix_world = W.FAR
    st.fall.set(t, cam, dict(axe=1.0, day=0.6).get(w, 0.25 if lk in ("dusk", "night") else 0.6))
    st.mist.set(t, cam, tuple(min(1.0, a * 1.25) for a in mi), 0.35 if lk == "night" else 0.8)
    at = lambda x, y, h=0.0, z=0.0: tr((x, y, z)) @ rot(h, 4, "Z")    # noqa: E731
    br = 0.004 * S(t * 1.6)
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    X = lambda n, z: (W.KEY[n][0], W.KEY[n][1], z)    # noqa: E731
    # ---- shot by shot
    if w == "hook":
        x, y, _ = W.KEY["hook"]
        q = ease(t, T("a1+0.42"), T("a1+0.95"))
        st.tw["a"].set(tr((x, y, 1.80)) @ rot(PI * 1.10, 4, "Z"), -2.1 * q, 0.03, t)
        x, y, _ = W.KEY["back"]
        q = ease(t, T("turning+0.40"), T("turning+0.92"))
        st.tw["b"].set(tr((x, y, 1.72)) @ rot(PI * 0.42 + 2.1 * q, 4, "Z"), 0.0, 0.03, t)
    elif w == "camp":
        for i, (g, a) in enumerate(zip((st.men[0], st.me, st.men[1], st.men[2]), st.axes)):
            s = 0.95 * (t - t0)
            y = -1.4 + 1.55 * i + s
            g.walk(at(W.trail(y) + (-0.55, 0.30, -0.62, 0.42)[i], y, PI), s + 0.37 * i, a, nod=0.06)
        h1, h2, h3 = ease(t, T("hide+0.02"), T("hide+0.36")), ease(t, T("hide+0.42"), T("hide+0.85")), ease(t, T("hide+0.55"), T("a2_e+0.02"))
        x, y = 0.30 + 0.70 * h3 ** 2.2, -4.30 + 1.46 * min(1, h3 * 1.9)
        sp = 0.55 - 0.1 * h1
        hh = [("up", sp), ("up", 0.30)]
        P = at(x, y, PI * 0.96 * (1 - h1) + 0.05 * h1)
        if h2 > 0:
            R3 = P.to_3x3()
            for i, s in enumerate((-1, 1)):
                sh = P @ V3((s * 0.07, 0, 2.55))
                a, b = sh + R3 @ V3((s * 0.55, 0.05 * s, 0.80)), sh + R3 @ V3((s * 0.18, -0.10, -1.24))
                d = V3((s * 0.45, 0, 1)) * (1 - h2) + V3((s * 0.05, -0.05, -1)) * h2 + V3((s * 0.8, -0.2, 0)) * S(PI * h2)
                hh[i] = (a * (1 - h2) + b * h2 + R3 @ V3((s * 0.42 * S(PI * h2), -0.15 * S(PI * h2), 0)), R3 @ d, R3 @ V3((-s * h2, -1 + h2, 0.01)))
        st.thing.pose(P, hands=hh, feet=((-0.07, -0.02, 0), (0.07, 0.03, 0)) if h3 <= 0 else ((-0.07, 0.25 * S(9 * h3), 0.10 * abs(S(9 * h3))), (0.07, -0.25 * S(9 * h3), 0.0)), turn=0.0, nod=0.12, lids=h1 * blink("hide+0.40"), glow=1.6)
    elif w == "turns":
        x, y, _ = W.KEY["hook"]
        if t < T("already-0.10"):                               # behind that one
            q = ease(t, T("fast+0.36"), T("fast+0.92"))
            st.thing.pose(at(x - 0.40 + 0.42 * q, y - 0.46 + 0.04 * q, 0.0), hands=("down", "down"), feet=((-0.07, 0.22 * S(7 * q), 0.05 * S(7 * q) ** 2), (0.07, -0.22 * S(7 * q), 0)), nod=0.18, lids=1.0, glow=1.6)
        else:                                                   # and now behind this one
            x, y, _ = W.KEY["thin"]
            q = ease(t, T("already+0.62"), T("already+1.25"))
            st.thing.pose(at(x + 0.34 - 0.47 * q, y + 0.64, 0.0), hands=("down", "down"), feet=((-0.07, 0.22 * S(7 * q), 0.05 * S(7 * q) ** 2), (0.07, -0.22 * S(7 * q), 0)), nod=0.18, lids=1.0, glow=1.6)
    elif w == "tree":
        x, y, _ = W.KEY["hook"]
        q = ease(t, t0 + 0.02, t0 + 0.55)
        st.tw["a"].set(tr((x, y, 1.95)) @ rot(PI * 1.10, 4, "Z"), -1.6 * (1 - q), 0.035, t)
        st.tw["b"].set(tr((x, y, 1.42)) @ rot(-PI * 0.08, 4, "Z"), 1.6 * (1 - ease(t, t0 + 0.12, t0 + 0.68)), 0.035, t)
        e = ease(t, t0 + 0.45, t0 + 1.05)                       # and one eye round the side
        st.thing.pose(at(x + 0.02, y + 0.42, 0.0), head=(-0.13 - 0.15 * e, -0.10, 2.02), mid=(0.0, 0.06), neck=(0.34, 0.06, -0.16), hands=(None, None), hip=(0.06, 0.10, -0.42), tilt=-0.35, nod=0.05, lids=e, glow=1.6)
    elif w == "rock":
        rx, ry = 1.55, 9.6
        e = ease(t, t0 + 0.10, t0 + 0.75)
        st.thing.pose(at(rx + 0.02, ry + 1.32, 0.0), head=(-0.12, -0.72, 0.74 + 0.40 * e), mid=(0.0, -0.12), neck=(0.14, 0.24, -0.10), hip=(0.0, 0.40, -1.02), hands=(None, None), feet=((-0.40, 0.50, 0), (0.40, 0.55, 0)), nod=0.16, tilt=0.20, lids=e * blink("rock+0.62"), glow=1.6)
        for k_, (e_, p_) in enumerate(st.over):                 # they drum on the stone
            e_.matrix_world = tr(p_ + V3((0, 0, 0.0))) @ rot(-0.045 * max(0, S(t * 6.0 - k_ * 0.9)), 4, "X") @ tr(-p_)
    elif w == "you":
        g = st.gone
        e = ease(t, T("a3_e-0.62"), T("a3_e+0.02"))
        g.pose(at(0.0, 2.2 + br), turn=-0.10 + 0.06 * S(t * 0.8), nod=0.02, tilt=0.02)
        side = lerp(t, (T("or+0.55"), 0), (T("or+0.70"), 26), (T("a3_e-0.55"), 26), (T("a3_e-0.40"), -4), (t1, -4))
        g.look(yaw=side, pitch=0, lids=(1.0 + 0.15 * e) * blink("or+0.10", "or+0.60"))
        for n, i, lag in (("sl", 0, 0.0), ("sr", 1, 0.16)):
            q = ease(t, T("or+0.72") + lag, T("or+1.62") + lag)
            sh = g.shoulder(g.T, i)
            st.tw[n].set(tr(sh + V3(((0.004, -0.004)[i], 0.004, 0.0))) @ rot(PI / 2, 4, "Y") @ rot(0.10 + (0.4 if i else -0.4), 4, "X") @ rot(PI * 0.78, 4, "Z"), -2.1 * (1 - q), 0.05 * q, t)
        st.thing.pose(at(0.0, 2.2 + 0.30, 0.0), head=(0.015, -0.17 * e, 3.06 - 1.10 * e), mid=(0.0, 0.10 + 0.10 * e), hands=("down", "down"), hip=(0, 0.12, 0), nod=0.30 * e, tilt=0.10 * e, lids=ease(t, T("a3_e-0.20"), T("a3_e+0.10")), glow=1.5)
        fill(st, 0, (-0.75, 0.6, 1.35), (0.0, 2.2, 1.66), 0.7, 24, (1.0, 0.88, 0.76))
    elif w == "alone":
        g = st.gone
        s = 1.05 * (t - t0)
        y = 0.6 + s
        g.walk(at(W.trail(y), y, PI), s, st.axes[0], nod=0.05)
        a, b = T("walk+0.35"), T("walk+1.15")
        h2, h3 = ease(t, a, b - 0.2), ease(t, a + 0.10, b + 0.10)
        s2 = 1.05 * max(0.0, t - b)
        yy = 3.05 - 0.10 * h3
        y0 = y - 0.62
        px, py = -1.18, 2.62
        q = h3
        tx, ty = W.trail(y0), y0
        P = at(px * (1 - q) + tx * q, py * (1 - q) + ty * q, PI)
        hh = [("up", 0.45), ("up", 0.25)]
        if h2 > 0:
            R3 = P.to_3x3()
            for i, s_ in enumerate((-1, 1)):
                sh = P @ V3((s_ * 0.07, 0, 2.55))
                u, d_ = sh + R3 @ V3((s_ * 0.52, 0.05 * s_, 0.82)), sh + R3 @ V3((s_ * 0.18, -0.10, -1.24))
                d = V3((s_ * 0.45, 0, 1)) * (1 - h2) + V3((s_ * 0.05, -0.05, -1)) * h2 + V3((s_ * 0.8, -0.2, 0)) * S(PI * h2)
                hh[i] = (u * (1 - h2) + d_ * h2 + R3 @ V3((s_ * 0.42 * S(PI * h2), 0, 0)), R3 @ d, R3 @ V3((-s_ * h2, -1 + h2, 0.01)))
        if h3 <= 0:
            st.thing.pose(P, hands=hh, nod=0.0, lids=0.0)
        else:
            st.thing.walk(P, 1.05 * (t - a), hands=hh if h2 < 1 else ("down", "down"), nod=0.30 * h3, lids=1.0)
    elif w == "axe":
        r = W.trunk("axe", 1.12)
        q = max(0.0, t - T("axe") + 9)
        al = V3((0.88, 0.06, 0.42)).normalized()
        p = V3((AX, AY - r + 0.050 - 0.146, 1.12))
        st.axes[0].hold(p, al, V3((0, 1, 0)), 0.785, 1.05)
    elif w in ("pete", "hang", "over", "glass"):
        g = st.pete
        dy = 0.95 if w == "hang" else 0.78 if w == "over" else 0.74
        M = at(MX, MY - W.trunk("mirror", 1.6) - dy, PI)
        hz = 1.625
        gy = MY - W.trunk("mirror", 1.6) - 0.100
        if w == "pete":
            M = at(MX, MY - 1.6 + br, 0.0)
            tn = lerp(t, (t0, -0.35), (T("b1+0.9"), -0.35), (T("b1+1.5"), 0.30), (T("pete-0.15"), 0.30), (T("pete+0.35"), 0.02), (t1, 0.0))
            g.pose(M, turn=tn, nod=0.02)
            g.look(yaw=30 * math.tanh(4 * (tn - (0.0 if t > T("pete-0.1") else tn))) + (14 if t < T("b1+1.2") else -12 if t < T("pete-0.15") else 0), lids=blink("b1+1.2", "pete+0.7"))
            fill(st, 0, (MX - 1.05, MY - 3.3, 1.30), (MX, MY - 1.6, 1.66), 0.7, 26, (1.0, 0.87, 0.74))
        else:
            q = ease(t, T("hung-0.35"), T("hung+0.30")) if w == "hang" else 1.0
            rel = ease(t, T("hung+0.42"), T("hung+0.95")) if w == "hang" else 1.0
            lift = V3((0.0, -0.10 * (1 - q), -0.30 * (1 - q) + 0.028 * S(PI * q)))
            yaw = dict(hang=0.0, over=math.radians(9.0), glass=math.radians(GLASS_YAW))[w]
            sway = 0.10 * math.exp(-2.4 * max(0, t - T("hung+0.42"))) * S(6.5 * max(0, t - T("hung+0.42"))) if w == "hang" else 0.0
            c = V3((MX + 0.006, gy, hz)) + lift
            piv = V3((0, 0.012, 0.235))
            st.glass.root.matrix_world = tr(c + piv) @ rot(yaw, 4, "Z") @ rot(math.radians(-2.0), 4, "X") @ rot(sway, 4, "Y") @ tr(-piv)
            hn = None
            if w == "hang":                                     # his right hand carries it up by the rim, then falls
                g.pose(M, turn=0.0, nod=0.06 - 0.10 * q, lean=0.03)
                grab = c + V3((0.118, -0.018, -0.045))
                rest = g.shoulder(g.T, 0) + V3((0.07, 0.10, -0.50))
                w_ = V3((0.045, -0.105, -0.055))
                hp = (grab + w_) * (1 - rel) + rest * rel + V3((0.05, -0.16, 0)) * S(PI * rel)
                hn = W.B.grip(hp, V3((-0.30, 0.86, 0.34)) * (1 - rel) + V3((0.05, 0.25, -1)) * rel, V3((-0.90, -0.25, 0.1)))
                g.hands[0].set([round(x, 2) for x in ([0.34 + 0.0 * rel, 0.40, 0.46, 0.52])], round(0.42 - 0.1 * rel, 2))
            tn = 0.0
            if w == "over":
                tn = 0.0
            g.pose(M, turn=tn, nod=0.06 - 0.10 * q, lean=0.03, hands=(hn, None))
            e = ease(t, T("standing"), T("right+0.4")) if w == "glass" else 0.0
            yaw_ = 0.0
            if w == "over":
                yaw_ = lerp(t, (T("looked+0.10"), 0), (T("looked+0.28"), -24), (t1, -24))
            elif w == "glass":
                yaw_ = -24
            g.look(yaw=yaw_, pitch=0, lids=(1.0 + 0.20 * e) * blink("looked+0.12", "tall-0.1"))
            if w in ("over", "glass"):
                e = ease(t, T("standing-0.55"), T("right+0.45")) if w == "glass" else 0.0
                hx, hy, ang = THING_AT
                st.thing.pose(at(MX + hx, M.translation.y + hy, PI + ang), head=(0.0, -0.10 - 0.42 * e, 3.06 - 1.42 * e), mid=(0.0, 0.05 + 0.10 * e), nod=0.05 + 0.10 * e, tilt=-0.12 * e, lids=ease(t, T("right-0.05"), T("right+0.35")) if w == "glass" else 0.0, glow=1.7)
                fill(st, 0, (MX - 0.55, MY - 0.32, 1.28), (MX, M.translation.y, 1.66), 0.35, 5.0, (1.0, 0.88, 0.76))
                fill(st, 1, (MX - 1.7, M.translation.y - 0.1, 2.3), (MX - 0.35, M.translation.y - 0.5, 1.85), 0.5, 16, (0.62, 0.78, 1.0))
            else:
                fill(st, 0, (MX + 2.0, MY - 1.6, 1.35), (MX, MY - 0.7, 1.62), 0.8, 26, (1.0, 0.86, 0.72))
    elif w in ("pine", "sits", "none", "listen", "orbit", "dawn", "alive"):
        g = st.pete
        SITY = PY - PR * 1.12 - 0.205
        if w == "pine":
            s = min(1.0 * (t - t0), 3.55)
            s = s if s < 3.0 else 3.0 + 0.55 * math.sin(math.pi / 2 * min(1.0, (t - t0 - 3.0) / 0.86))
            g.walk(at(PX, PY - 5.75 + s, PI), s, nod=-0.10, swing=0.9)
        else:
            d = ease(t, T("sat-0.10"), T("sat+0.95")) if w == "sits" else 1.0
            ft = ((-0.13, -0.24 - 0.20 * d, 0, 0), (0.14, -0.24 - 0.27 * d, 0, 0))
            tn, nd, lids, yaw_ = 0.0, 0.05 - 0.10 * d, 1.0, 0.0
            if w == "none":
                yaw_ = lerp(t, (T("b4+0.5"), 0), (T("nothing+0.2"), 26), (T("nothing+0.9"), 26), (T("nothing+1.1"), -26), (T("nowhere-0.2"), -26), (T("nowhere"), 0), (t1, 0))
                tn = 0.30 * math.sin(math.radians(yaw_)) / math.sin(math.radians(26)) * 0.5
                lids = blink("nothing+0.05", "nowhere-0.05", "nowhere+0.9")
            elif w == "listen":
                yaw_ = lerp(t, (T("b5+0.4"), 18), (T("b5+0.6"), 18), (T("b5+0.85"), -22), (T("b5+1.9"), -22), (T("b5+2.1"), 24), (t1, 24))
                tn, nd, lids = 0.012 * yaw_, 0.0, 1.05 * blink("b5+0.7", "b5+2.0")
            elif w == "orbit":
                tn, nd = 0.35 * ease(t, T("round+1.2"), T("round+2.4")), 0.02
            elif w == "dawn":
                nd, tn, lids = 0.16 * (1 - ease(t, T("five-0.3"), T("five+0.6"))) - 0.05, 0.10, ease(t, T("c1+0.4"), T("c1+0.8"))
            elif w == "alive":
                nd, tn, lids = -0.12, 0.10, 0.85 * blink("scratch+0.25")
            hands = [None, None]
            g.pose(at(PX, SITY + 0.04 * (1 - d), 0.0), drop=0.652 * d, lean=-0.10 * d, feet=ft, knees=(0.25 * d, 0.32 * d), nod=nd, turn=tn, hands=hands)
            if d > 0.5:                                         # his hands come to rest on his knees
                hh = []
                for i, s in enumerate((-1, 1)):
                    kn = g.leg[i][1].matrix_world.translation
                    q = ease(d, 0.5, 1.0)
                    dn = g.shoulder(g.T, i) + V3((s * 0.10, -0.12, -0.42))
                    hp = dn * (1 - q) + (kn + V3((s * 0.012, 0.075, 0.108))) * q
                    hh.append(W.B.grip(hp, V3((-s * 0.10, -0.80, -0.42 - 0.6 * (1 - q))), V3((0, 0.45, -0.9))))
                    g.hands[i].set([0.34, 0.36, 0.38, 0.40], 0.20)
                g.pose(at(PX, SITY + 0.04 * (1 - d), 0.0), drop=0.652 * d, lean=-0.10 * d, feet=ft, knees=(0.25 * d, 0.32 * d), nod=nd, turn=tn, hands=hh, hint=(0.95, 0.15, -0.35))
            g.look(yaw=yaw_, pitch=0, lids=lids, mouth=0.75 * ease(t, T("scratch+0.1"), T("scratch+0.8")) if w == "alive" else 0.0)
        if w == "none":
            q = ease(t, T("nowhere-0.35"), T("nowhere+0.55")) - ease(t, T("nowhere+0.95"), T("b4_e+0.25"))
            st.tw["p"].set(tr((PX, PY, 0.98)) @ rot(-PI / 2 + NONE_A, 4, "Z"), 0.42 * (1 - q), 0.006, t)
            fill(st, 0, (PX - 0.7, PY - 3.0, 0.62), (PX, PY - 1.5, 0.95), 0.6, 9.0, (0.86, 0.90, 1.0))
            fill(st, 1, (PX + 1.9, PY - 1.9, 1.6), (PX + 0.6, PY - 0.9, 1.0), 0.4, 9.0, (0.60, 0.76, 1.0))
        elif w in ("listen", "orbit"):
            st.lamp.set(at(PX + 0.62, PY - 1.92, 0.4), 26 if w == "listen" else 30, t)
            if w == "listen":                                   # something crosses behind the tree
                q = lerp(t, (t0, 0.0), (t1, 1.0))
                a = math.radians(208 - 236 * q)
                st.thing.walk(at(PX + 2.9 * C(a), PY + 2.9 * S(a) * (1 if S(a) > 0 else 0.5), a + PI), 1.2 * (t - t0), hands=("down", "down"), nod=0.25, lids=1.0, glow=1.5)
            else:
                a = math.radians(ORBIT(T, t))
                R3 = f["cam"].to_3x3()
                ah = a + math.radians(33 + 3 * S(t * 2.2))
                zz = 1.98 + 0.03 * S(t * 2.2)
                wr = V3((PX + (PR * 0.955 + 0.075) * C(ah - 0.24), PY + (PR * 0.955 + 0.075) * S(ah - 0.24), zz - 0.02))
                sh = cam + R3 @ V3((-0.50, -0.62, -0.05))
                nrm = V3((C(ah), S(ah), 0))
                fill(st, 0, tuple(cam + R3 @ V3((0.5, 1.1, 0.4))), tuple(wr), 0.6, 30, (0.55, 0.74, 1.0))
                st.paw.reach(sh, wr, V3((0, 0, -1)) + nrm * 0.5, -nrm, V3((-S(ah - 0.1), C(ah - 0.1), 0.10)) - nrm * 0.12)
        elif w == "dawn":
            for i, (g2, a) in enumerate(zip((st.men[0], st.me, st.men[1], st.men[2], st.men[3]), st.axes)):
                s = 1.05 * (t - t0)
                y = PY - 11.6 - 1.15 * i + s
                g2.walk(at(PX - 0.55 + (-0.75, 0.35, -0.10, 0.85, -0.95)[i], y, 0.03 * (-1) ** i), s + 0.41 * i, a if i % 2 == 0 else None, nod=0.04)
        elif w == "alive":
            fill(st, 0, (PX - 0.8, PY - 3.1, 0.62), (PX, PY - 1.5, 0.95), 0.6, 13, (1.0, 0.88, 0.76))
    elif w in ("file", "front", "count"):
        order = (st.men[0], st.pete, st.men[1], st.men[2], st.men[3], st.me)
        ax = dict(zip((0, 2, 3, 4, 5), st.axes))
        for i, g in enumerate(order):
            if w == "count":
                y = file_y(T, t) + GAP * (5 - i)
                x = CX + 1.70 + 0.07 * S(i * 1.9)
                s = WALK * (t - t0) + 0.43 * i
            else:
                s = WALK * (t - T("c2-0.30"))
                y = -1.0 + GAP * (5 - i) + s
                x = W.trail(y)
                s += 0.43 * i
            g.walk(at(x, y, PI), s, ax.get(i), nod=0.10 if i != 1 else 0.16, turn=0.0)
            g.look(lids=1.0)
        if w == "front":
            fill(st, 0, (-1.8, 14.4, 1.5), (0.2, 9.0, 1.4), 1.2, 60, (1.0, 0.84, 0.66))
        if w == "count":                                        # nothing stands there. Its shadow does.
            q = ease(t, T("c4_e+0.05"), T("c4_e+0.95"))
            y = file_y(T, t) - 1.30
            P = at(CX + 1.70, y, PI)
            R3 = P.to_3x3()
            hh = ["down", "down"]
            sh = P @ V3((0.07, 0, 2.55))
            a, b = sh + R3 @ V3((0.20, -0.02, -1.27)), sh + V3((0.0, 1.06, -0.52))
            hh[0] = (a * (1 - q) + b * q + V3((0, 0.25 * S(PI * q), 0)), V3((0, 0.9 * q + 0.05, -1 + 0.72 * q)), V3((0, 0.3, -1 * q + 0.01)) if q > 0.5 else V3((1, 0, 0)))
            st.thing.walk(P, WALK * (t - t0), hands=hh, nod=0.20, lids=0.0)


def ORBIT(T, t):
    """The angle of whatever walks round the pine."""
    return 38 + 112 * ((t - T("heard-0.25")) / (T("c1-0.45") - T("heard-0.25"))) + 4 * math.sin(t * 1.9)


GLASS_YAW, THING_AT, NONE_A = 11.5, (-0.31, -0.87, 0.05), 0.50


def orbit_keys():
    """The camera goes round the pine at the height of a very tall head."""
    out, n = [], 12
    for k in range(n + 1):
        u = k / n
        a = math.radians(38 + 112 * u)
        r, z = 2.55, 2.30 - 0.18 * u
        p = (PX + r * math.cos(a), PY + r * math.sin(a), z)
        b = a + math.radians(34)
        q = (PX + PR * 1.05 * math.cos(b), PY + PR * 1.05 * math.sin(b), z - 0.42 - 0.20 * u)
        d = [y - x for x, y in zip(p, q)]
        yaw = math.degrees(math.atan2(d[0], d[1]))
        while out and yaw - out[-1][1][1] > 180:
            yaw -= 360
        while out and yaw - out[-1][1][1] < -180:
            yaw += 360
        out.append((u, (p, yaw, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, 24)))
    return out


ORB = orbit_keys()
OT0, OT1 = 53.84 - 0.25, 59.84 - 0.45     # heard-0.25 and c1-0.45 in the recorded narration


def focus(st, f):
    from mathutils import Vector
    w, *_ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    P = dict(hook=(0.95, -3.55, 1.7) if t < T("turning") else (-0.92, -9.0, 1.7), camp=(0.4, -4.2, 2.2), turns=(0.95, -3.55, 1.6) if t < T("already") else (-1.45, 9.4, 1.6), tree=(0.95, -3.75, 1.9), rock=(1.5, 9.0, 0.9), you=(0.0, 2.05, 1.62),
             alone=(0.0, 3.0, 1.4), axe=(AX, AY - 0.3, 1.12), pete=(MX, MY - 1.75, 1.6), hang=(MX, MY - 0.6, 1.6), over=(MX, MY - 0.25, 1.6), pine=(PX, PY - 2.0, 1.2), sits=(PX, PY - 1.4, 0.9), none=(PX, PY - 1.6, 0.85),
             listen=(PX, PY - 1.6, 0.8), orbit=(PX + PR * math.cos(math.radians(ORBIT(T, t) + 30)), PY + PR * math.sin(math.radians(ORBIT(T, t) + 30)), 1.9), dawn=(PX - 0.5, PY - 8.0, 1.2) if t > T("c1+0.9") else (PX, PY - 1.4, 0.9), alive=(PX, PY - 1.6, 0.85),
             file=(0.0, 3.6 + WALK * (t - T("c2")), 1.3), front=(0.0, 8.0, 1.3), count=(CX, file_y(T, t) + 1.5, 0.0)).get(w)
    if w == "glass":                                            # the picture in the mirror is further away than the mirror
        return (Vector((MX, MY - 0.3, 1.62)) - c).length + 0.72 + 0.75 * ease(t, T("tall-0.2"), T("tall+0.3"))
    return max(0.2, (Vector(P) - c).length)


def movers(st):
    import timber as W
    mesh = lambda *r: [o for q in r for o in W.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = lambda g: [o for o in g.parts() if not o.name.startswith(("l_beard", "h_hair"))]    # noqa: E731
    out = {g.name: man(g) for g in (st.pete, st.gone, st.me, *st.men)}
    out.update({f"axe{k}": mesh(a.root) for k, a in enumerate(st.axes)})
    out.update(thing=st.thing.parts(), glass=mesh(st.glass.root), lamp=mesh(st.lamp.root))
    return out, ("larch", "t_ground", "t_litter", "t_grass", "t_fern", "t_fall", "b_mist", "l_beard", "w_fur", "w_twigs", "w_tufts", "ta_", "tb_", "tsl_", "tsr_", "tp_", "tr_", "t_notch", "t_stub", "g_", "w_")


FY = -1.0 + WALK * (67.94 - 0.30 - 65.09 + 0.30)               # where the last man is when the picture moves to the front
CAMERA = [
    (0, *look((-0.02, -6.05, 1.62), (0.40, -3.55, 1.77), 31)), ("a1+0.30", *look((0.0, -6.0, 1.62), (0.66, -3.55, 1.78), 33)), ("dont-0.05", *look((0.03, -5.92, 1.62), (0.66, -3.55, 1.76), 34)),
    ("turning-0.08", *look((0.03, -5.92, 1.62), (0.66, -3.55, 1.76), 34)), ("turning+0.38", *look((-0.02, -6.04, 1.62), (-0.62, -9.0, 1.72), 33, turns=1)), ("a2-0.25", *look((-0.04, -6.16, 1.62), (-0.60, -9.0, 1.70), 34, turns=1)),
    ("a2-0.25", *look((-0.30, -8.35, 1.60), (0.12, -3.0, 2.02), 25, "cut")), ("a3-0.25", *look((-0.26, -7.75, 1.62), (0.18, -3.0, 2.06), 26)),
    ("a3-0.25", *look((0.0, 3.0, 1.62), (-4.0, 5.2, 1.70), 29, "cut")), ("fast-0.10", *look((0.0, 3.0, 1.62), (-4.0, 5.0, 1.70), 29)), ("fast+0.36", *look((0.0, 3.0, 1.62), (0.60, -3.55, 1.75), 32, turns=-1)), ("already-0.16", *look((0.02, 2.86, 1.62), (0.64, -3.55, 1.75), 33, turns=-1)),
    ("already+0.34", *look((0.0, 3.05, 1.62), (-1.20, 9.4, 1.75), 32, turns=-1)), ("tree-0.20", *look((-0.02, 3.25, 1.62), (-1.22, 9.4, 1.75), 33, turns=-1)),
    ("tree-0.20", *look((0.42, -5.62, 1.66), (0.90, -3.55, 1.78), 38, "cut")), ("rock-0.22", *look((0.45, -5.50, 1.66), (0.90, -3.55, 1.80), 39)),
    ("rock-0.22", *look((0.72, 6.75, 1.30), (1.48, 9.4, 0.84), 34, "cut")), ("or-0.25", *look((0.76, 6.90, 1.29), (1.48, 9.4, 0.86), 35)),
    ("or-0.25", *look((0.10, 0.86, 1.63), (0.0, 2.2, 1.66), 37, "cut")), ("or+0.70", *look((0.09, 0.84, 1.64), (0.0, 2.2, 1.68), 36)), ("a4-0.30", *look((0.06, 0.70, 1.70), (0.0, 2.2, 1.80), 34)),
    ("a4-0.30", *look((0.42, -2.30, 1.60), (-0.10, 3.2, 1.72), 28, "cut")), ("all-0.15", *look((0.36, -1.30, 1.62), (0.02, 4.4, 1.72), 29)),
    ("all-0.15", *look((AX - 0.95, AY - 3.10, 1.42), (AX - 0.12, AY, 1.26), 29, "cut")), ("b1-0.35", *look((AX - 0.72, AY - 2.30, 1.36), (AX - 0.14, AY, 1.18), 32)),
    ("b1-0.35", *look((MX - 0.42, MY - 3.05, 1.58), (MX, MY - 1.6, 1.52), 33, "cut")), ("hung-0.60", *look((MX - 0.36, MY - 2.80, 1.58), (MX, MY - 1.6, 1.56), 35)),
    ("hung-0.60", *look((MX + 1.62, MY - 1.75, 1.60), (MX, MY - 0.62, 1.50), 31, "cut")), ("looked-0.25", *look((MX + 1.46, MY - 1.78, 1.62), (MX, MY - 0.58, 1.54), 33)),
    ("looked-0.25", *look((MX + 0.42, MY - 1.52, 1.80), (MX - 0.02, MY - 0.20, 1.60), 33, "cut")), ("b2-0.30", *look((MX + 0.40, MY - 1.42, 1.79), (MX - 0.02, MY - 0.20, 1.61), 35)),
    ("b2-0.30", *look((MX + 0.27, MY - 0.72, 1.66), (MX + 0.005, MY - 0.27, 1.625), 33, "cut")), ("standing-0.6", *look((MX + 0.27, MY - 0.70, 1.62), (MX + 0.005, MY - 0.27, 1.630), 34)), ("b3-0.35", *look((MX + 0.26, MY - 0.66, 1.62), (MX + 0.004, MY - 0.27, 1.632), 36)),
    ("b3-0.35", *look((PX + 1.35, PY - 8.6, 0.62), (PX, PY - 0.6, 9.2), 24, "cut")), ("b3+0.15", *look((PX + 1.35, PY - 8.6, 0.62), (PX, PY - 0.6, 8.6), 24)), ("found+0.75", *look((PX + 1.30, PY - 8.3, 0.80), (PX, PY - 0.8, 1.75), 26)), ("sat-0.25", *look((PX + 1.28, PY - 8.1, 0.84), (PX, PY - 0.8, 1.60), 27)),
    ("sat-0.25", *look((PX + 1.35, PY - 4.10, 1.12), (PX + 0.02, PY - 1.30, 0.98), 28, "cut")), ("b4-0.22", *look((PX + 1.22, PY - 3.90, 1.04), (PX + 0.02, PY - 1.30, 0.80), 29)),
    ("b4-0.22", *look((PX - 0.42, PY - 2.72, 0.98), (PX + 0.10, PY - 1.40, 0.88), 32, "cut")), ("b5-0.35", *look((PX - 0.34, PY - 2.48, 0.96), (PX + 0.12, PY - 1.40, 0.89), 34)),
    ("b5-0.35", *look((PX - 0.75, PY - 6.6, 1.12), (PX + 0.05, PY - 0.9, 1.22), 27, "cut")), ("heard-0.25", *look((PX - 0.68, PY - 6.2, 1.10), (PX + 0.05, PY - 0.9, 1.18), 28)),
    *[(OT0 + (OT1 - OT0) * u, *k, *(("cut",) if i == 0 else ())) for i, (u, k) in enumerate(ORB)],
    ("c1-0.45", *look((PX + 0.72, PY - 1.02, 1.12), (PX - 0.60, PY - 8.0, 1.12), 27, "cut")), ("scratch-0.55", *look((PX + 0.66, PY - 1.05, 1.12), (PX - 0.58, PY - 8.0, 1.14), 28)),
    ("scratch-0.55", *look((PX - 0.62, PY - 2.70, 0.92), (PX, PY - 1.40, 0.86), 33, "cut")), ("c2-0.30", *look((PX - 0.54, PY - 2.56, 0.93), (PX, PY - 1.40, 0.88), 34)),
    ("c2-0.30", *look((3.75, 1.9, 1.24), (0.1, 3.0, 1.34), 23, "cut")), ("sun-0.30", *look((3.75, 1.9 + WALK * 2.85, 1.24), (0.1, 3.0 + WALK * 2.85, 1.34), 23)),
    ("sun-0.30", *look((-0.95, 14.9, 2.20), (0.30, 6.8, 1.10), 34, "cut")), ("c3-0.30", *look((-0.95, 15.1, 2.25), (0.36, 8.0, 1.10), 34)),
    ("c3-0.30", *look((CX - 1.4, CY - 9.2, 3.0), (CX + 1.66, CY - 0.8, 1.55), 40, "cut")), ("c3_e+0.10", *look((CX - 1.4, CY - 7.5, 3.2), (CX + 1.62, CY + 0.9, 1.45), 39)), ("ground+0.55", *look((CX - 2.1, CY - 6.6, 5.9), (CX - 0.55, CY + 1.4, 0.0), 27)), ("c4_e+0.1", *look((CX - 1.9, CY - 5.0, 6.0), (CX + 0.10, CY + 2.6, 0.0), 27)),
    ("end", *look((CX - 1.7, CY - 4.2, 5.4), (CX - 0.22, CY + 1.9, 0.0), 29)),
]

EP = dict(
    slug="larch", look="larch", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA, trunks=("t_key",),
    pairs=[("gone", "thing"), ("pete", "glass"), ("pete", "thing"), ("me", "ma"), ("ma", "pete"), ("me", "md"), ("mc", "mb"), ("mc", "md"), ("axe0", "me"), ("axe1", "ma"), ("axe4", "md"), ("axe2", "mc")],
    mix=[
        ("larch_day", 0, "a4-0.30", 0.50, dict(fade=0.05, fadein=0.02)), ("twig_drum", "a1+0.28", "a1+1.6", 0.85, dict(loop=False, fadein=0.01)), ("wool_coat", "turning-0.05", "turning+0.5", 0.30, dict(loop=False, rate=1.5)), ("twig_drum", "turning+0.36", "a2-0.25", 0.75, dict(loop=False, fadein=0.01, rate=1.15)),
        ("file_steps", "a2-0.25", "a3-0.25", 0.34, dict(fade=0.05, fadein=0.05)), ("trunk_creak", "hide+0.05", "a3-0.20", 0.95, dict(loop=False, fadein=0.05, start=0.3)),
        ("wool_coat", "fast-0.05", "fast+0.5", 0.34, dict(loop=False, rate=1.5)), ("trunk_creak", "fast+0.40", "already-0.2", 0.55, dict(loop=False, start=1.6, fadein=0.02)), ("wool_coat", "already-0.12", "already+0.45", 0.34, dict(loop=False, rate=1.4)), ("trunk_creak", "already+0.65", "tree-0.22", 0.55, dict(loop=False, start=1.4, fadein=0.02, rate=1.1)),
        ("twig_drum", "tree-0.15", "rock-0.24", 1.00, dict(loop=False, fadein=0.01, rate=1.1)), ("twig_drum", "rock-0.10", "or-0.27", 0.85, dict(loop=False, fadein=0.01, start=0.9)), ("trunk_creak", "or+0.55", "a4-0.32", 0.85, dict(loop=False, fadein=0.05, rate=0.85)),
        ("larch_day", "a4-0.30", "b1-0.35", 0.46, dict(fade=0.05, fadein=0.03, start=4.0)), ("walk_leaves", "a4-0.30", "all-0.15", 0.55, dict(fade=0.05, fadein=0.03)), ("trunk_creak", "walk+0.35", "all-0.15", 0.75, dict(loop=False, fadein=0.05, start=0.3)), ("hatchet_floor", "all-0.17", "all+0.75", 0.70, dict(loop=False, fadein=0.002, fade=0.35, rate=0.85)),
        ("larch_day", "b1-0.35", "b4-0.22", 0.42, dict(fade=0.4, fadein=0.03, start=7.0)), ("tin_tap", "hung+0.36", "hung+1.4", 0.42, dict(loop=False, fadein=0.004)), ("trunk_creak", "tall-0.1", "standing-0.2", 0.45, dict(loop=False, fadein=0.2, rate=0.75)), ("trunk_creak", "standing-0.05", "b3-0.36", 0.95, dict(loop=False, fadein=0.05, rate=0.90, start=0.3)),
        ("walk_leaves", "b3-0.35", "sat-0.30", 0.55, dict(fade=0.1, fadein=0.03, start=1.0)), ("wool_coat", "sat-0.15", "b4-0.2", 0.55, dict(loop=False, fadein=0.03)),
        ("hollow_night", "b4+0.6", "c1-0.45", 0.55, dict(fade=0.05, fadein=2.0)), ("twig_drum", "nowhere-0.35", "b5-0.40", 0.80, dict(loop=False, fadein=0.05, rate=0.85)),
        ("tall_steps", "b5-0.10", "heard-0.25", 0.50, dict(fade=0.05, fadein=0.3)), ("tall_steps", "heard-0.25", "c1-0.45", 1.05, dict(fade=0.05, fadein=0.03, start=1.0)), ("twig_drum", "round-0.2", "c1-0.9", 0.55, dict(loop=False, fadein=0.1, rate=0.8)),
        ("dawn", "c1-0.45", "c2-0.30", 0.55, dict(fade=0.05, fadein=0.05)), ("file_steps", "c1-0.45", "scratch-0.55", 0.34, dict(fade=0.05, fadein=0.4)),
        ("larch_day", "c2-0.30", "end", 0.40, dict(fade=0.02, fadein=0.05, start=2.0)), ("file_steps", "c2-0.30", "end", 0.62, dict(fade=0.02, fadein=0.05, start=1.0)), ("tall_steps", "ground-0.2", "end", 0.60, dict(fade=0.02, fadein=0.8, start=2.0)), ("trunk_creak", "c4_e+0.05", "end", 0.90, dict(loop=False, fade=0.05, fadein=0.05, rate=0.9)),
    ],
    sound=dict(drone=[(0, 0.9), ("a2", 0.5), ("hide", 0.9), ("a3", 0.6), ("tree", 0.9), ("or", 1.0), ("a3_e", 1.6), ("a4", 0.4), ("all", 0.7), ("b1", 0.25), ("looked", 0.5), ("tall", 0.9), ("standing", 1.2), ("right+0.4", 1.9), ("b3", 0.5), ("sat", 0.4), ("nothing", 0.5), ("nowhere", 1.0), ("b5", 0.8), ("heard", 1.2), ("b5_e", 1.7),
                      ("c1-0.45", 0.06), ("c2", 0.05), ("c3", 0.12), ("c3_e+0.5", 0.45), ("ground", 0.8), ("seven", 1.6), ("end", 0.9)],
               booms=[("a1+0.12", 0.40), ("turning+0.36", 0.34), ("hide+0.05", 0.45), ("tree-0.18", 0.30), ("rock-0.20", 0.30), ("a3_e-0.10", 0.55), ("right+0.02", 0.62), ("nowhere-0.30", 0.34), ("seven-0.04", 0.66)], heart=[("tall", "b3-0.4"), ("heard", "b5_e")]),
    say=[
        dict(id="a1", text="There's something behind you. Don't bother turning around.", pre=0.35, post=0.7, marks={"behind": "behind", "dont": "don't", "turning": "turning"}),
        dict(id="a2", text="The loggers had a name for it. The Hide-Behind.", post=0.6, marks={"loggers": "loggers", "hide": "hide-behind"}),
        dict(id="a3", text="However fast you turn... it's already behind something. A tree. A rock. Or you.", post=0.9, marks={"fast": "fast", "already": "already", "tree": "tree", "rock": "rock", "or": "or", "you2": "or"}),
        dict(id="a4", text="Every fall, some man would walk out to cut timber. And all we'd ever find... was his axe.", post=0.8, marks={"walk": "walk", "all": "all", "axe": "axe"}),
        dict(id="b1", text="Only one of us ever saw it. Old Pete. He hung his shaving mirror on a branch, and he looked over his own shoulder.", post=0.9, marks={"pete": "pete", "hung": "hung", "looked": "looked"}),
        dict(id="b2", text="It was tall. It was thin as a sapling. And it was standing right behind him.", post=0.9, marks={"tall": "tall", "thin": "thin", "standing": "standing", "right": "right"}),
        dict(id="b3", text="Pete didn't run. He found the widest pine in the forest, and he sat down with his back against it.", post=0.45, marks={"found": "found", "sat": "sat"}),
        dict(id="b4", text="If there's nothing behind you... it has nowhere to hide.", post=0.8, marks={"nothing": "nothing", "nowhere": "nowhere"}),
        dict(id="b5", text="He sat there all night. And all night long, he heard it walking. Round... and round the tree.", post=1.2, marks={"heard": "heard", "round": "round"}),
        dict(id="c1", text="At sunrise, the five of us went out and found him. Not a scratch.", post=0.6, marks={"five": "five", "scratch": "scratch"}),
        dict(id="c2", text="So we walked him home. Single file, with the sun low in the trees.", post=0.9, marks={"walked": "walked", "single": "single", "sun": "sun"}),
        dict(id="c3", text="Six men.", post=0.9, marks={"six": "six"}),
        dict(id="c4", text="And on the ground beside us... seven shadows.", post=1.6, marks={"ground": "ground", "seven": "seven"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

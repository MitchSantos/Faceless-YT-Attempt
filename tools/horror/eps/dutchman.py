"""Nightmare Minutes EP25, told: The Ship That Asks You To Carry Her Mail (the Flying Dutchman, Cape of Good Hope). No blood, nobody is hurt on screen.
Folklore: the captain swore he would round the Cape if it took him until the end of time, and he still tries; his crew hails passing ships and begs them
to take letters home, addressed to people who died long ago, and who takes them has bad luck (https://en.wikipedia.org/wiki/Flying_Dutchman).
The red glow is in the log of a royal midshipman, 1881. The letter to mother, the handwriting, the flag and the last line are ours."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

_V = HERE.parents[1] / "assets/horror/dutchman_vo.json"
MK = json.loads(_V.read_text())["marks"] if _V.exists() else {}


def look(p, q, ln, *cut, turns=0):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    return (p, math.degrees(math.atan2(d[0], d[1])) + 360 * turns, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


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


def ride(a, b, p0, p1, q0, q1, ln):
    """The camera rolls along at one speed from a to b (and does not slow down before the cut)."""
    d = sec(b) - sec(a)
    out = []
    for k, u in enumerate((0.0, 0.05 / d, 1 - 0.05 / d, 1.0)):
        p, q = ([x + (y - x) * u for x, y in zip(*r)] for r in ((p0, p1), (q0, q1)))
        out.append((f"{a}+{u * d:.3f}", *look(tuple(p), tuple(q), ln, *(("cut",) if k == 0 else ()))))
    return out


DK, RAIL = 1.35, 2.37
FARG = (0.0, -150.0, 5.0)                                        # the graveyard
# (from, until, name of the shot, light)
SHOTS = (("0", "a2-0.35", "hook", "red"), ("a2-0.35", "fog-0.30", "watch", "fog"), ("fog-0.30", "breath-0.25", "log", "fog"), ("breath-0.25", "a3-0.35", "limp", "fog"), ("a3-0.35", "every-0.25", "comes", "fog"),
         ("every-0.25", "a4-0.35", "sails", "red"), ("a4-0.35", "held-0.45", "row", "fog"), ("held-0.45", "v1-0.35", "held", "red"), ("v1-0.35", "just-0.25", "please", "red"), ("just-0.25", "a5-0.40", "just", "red"),
         ("a5-0.40", "swore-0.25", "knows", "fog"), ("swore-0.25", "a6-0.40", "cape", "cape"), ("a6-0.40", "people-0.30", "never", "red"), ("people-0.30", "dead-0.25", "name", "red"), ("dead-0.25", "a7-0.40", "grave", "day"),
         ("a7-0.40", "took-0.30", "tired", "red"), ("took-0.30", "a8-0.40", "took", "red"), ("a8-0.40", "a9-0.35", "names", "fog"), ("a9-0.35", "a10-0.35", "same", "fog"), ("a10-0.35", "a11-0.40", "page", "fog"),
         ("a11-0.40", "a12-0.35", "wrote", "fog"), ("a12-0.35", "flag-0.35", "empty", "fog"), ("flag-0.35", "a13-0.45", "flag", "red"), ("a13-0.45", "tonight-0.30", "old", "fog"), ("tonight-0.30", "rowing-0.45", "lights", "fog"),
         ("rowing-0.45", "a14-0.40", "across", "fog"), ("a14-0.40", "end+9", "hand", "red"))
# low sky, high sky, strength, mist, moon light, its colour, exposure
LIGHT = {"fog": ((0.040, 0.046, 0.034), (0.017, 0.021, 0.017), 1.0, (0.040, 0.046, 0.034), 0.22, (0.75, 0.92, 0.86), 0.50), "red": ((0.050, 0.040, 0.030), (0.020, 0.019, 0.016), 1.0, (0.050, 0.040, 0.030), 0.18, (0.75, 0.92, 0.86), 0.50),
         "cape": ((0.060, 0.070, 0.060), (0.012, 0.017, 0.020), 1.0, (0.055, 0.064, 0.055), 0.40, (0.75, 0.92, 0.96), 0.50), "day": ((0.200, 0.215, 0.180), (0.110, 0.125, 0.120), 1.0, (0.180, 0.195, 0.165), 0.90, (0.95, 0.98, 0.92), 0.30)}
LAMPW = (1.0, 0.82, 0.60)                                         # our deck lamp on other people
WARM, COLD, RED = (1.0, 0.74, 0.44), (0.62, 0.86, 0.84), (1.0, 0.17, 0.05)
YB = 3.45                                                        # the middle of the boat when she lies at the other ship's side, bow toward us


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import dutch as Z
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 500
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = Z.mats()
    st.sea = Z.U.sea(m)
    st.water = bpy.data.objects["u_water"]
    st.ship, st.us, st.jol, st.row = Z.Dutchman(m, sc), Z.Coaster(m, sc), Z.Jol(m), Z.Rowers(m)
    st.cap, st.me, st.liner = Z.captain(m), Z.sailor(m), Z.Liner(m)
    st.bundle, st.page, st.grave, st.cape = Z.Bundle(m), Z.page(m), Z.grave(m), Z.cape(m)
    st.mom = Z.letter(m, "mom", Z.MOM, "new")
    st.old = [Z.letter(m, f"old{k}", Z.NAMES[k], "old", 11 + k) for k in range(4)]
    st.mine = [Z.E.myhand(f"mine{k}", m, m["mine"], m["minen"], m["oil"], s) for k, s in enumerate((-1, 1))]
    st.disc, st.disck = Z.V.emit("d_moon", (0.92, 1.0, 0.94), 1.0)
    st.moon = Z.K.disc("d_moon", 0.55, st.disc, None, 0, 0.01, 48)
    st.moonh = Z.HU.halo("d_moonh", (0.80, 1.0, 0.92))
    st.drops = Z.U.Drops(m, "d_drops", 6)
    st.puffs = Z.E.Puffs("d_puff", 6, True)
    st.area = [_lamp(sc, f"fill{k}", "AREA") for k in range(4)]
    xs = [v[0] for v in st.us.wrote[1].bound_box]
    st.wx = (min(xs), max(xs))
    n = m["pane"].node_tree.nodes
    st.panec = next(q for q in n if q.type == "EMISSION" or q.type == "BSDF_PRINCIPLED")
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    st.said, st.asks = BI.words("dutchman", ("v1",)), BI.words("dutchman", ("a14",))
    return sc


def _lamp(sc, name, kind):
    import bpy
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
    o.visible_camera = o.visible_glossy = False
    if kind == "POINT":
        o.data.shadow_soft_size = 0.05
    sc.collection.objects.link(o)
    return o


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import birch as BI
    import dutch as Z
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    R3 = f["cam"].to_3x3()
    m, us, ship, jol = st.m, st.us, st.ship, st.jol
    lo, hi, k, mi, se, scol, ex = LIGHT[lk]
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.20
    st.sun.matrix_world = V3((0.35, 0.55, -0.75)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    st.cam_o.data.dof.aperture_fstop = dict(log=4.5, names=5.6, same=5.6, page=6.3, comes=5.6, sails=9.0, knows=9.0, cape=9.0, flag=5.6, limp=5.6, old=9.0, across=5.6, name=5.6, just=5.0).get(w, 4.0)
    st.sea(t)
    for a in st.area:
        a.data.energy = 0
    FAR = Matrix.Translation((0, -900, -200))
    AT = lambda x, y, a, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    bob = 0.018 * S(1.1 * t) + 0.010 * S(1.9 * t + 1)
    said, asks = BI.talk(st.said, t), BI.talk(st.asks, t)
    late = t >= T("a13-0.45") or w == "hook"                    # a long time ago
    show = dict(us=True, jol=False, cap=False, me=False, row=False, liner=None, ship=None, grave=False, cape=False, moon=False)
    lit = dict(lamp=1.0, bulk=1.0, top=1.0, red=0.0, pane=1.0)
    st.bundle.set(None)
    for o in (st.mom, st.page, *st.old, us.pencil):
        o.matrix_world = FAR
    for h in st.mine:
        h.root.matrix_world = FAR
    st.us.root.matrix_world = Matrix.Identity(4)
    st.water.scale = (1, 1, 1)
    m["writeto"].default_value = 9.0
    Z.tint(m, "skinme", (0.44, 0.275, 0.205) if not late else (0.215, 0.200, 0.160), (0.55, 0.375, 0.290) if not late else (0.330, 0.310, 0.250))
    Z.tint(m, "oil", *(((0.35, 0.105, 0.018), (0.50, 0.165, 0.026)) if not late else ((0.200, 0.080, 0.026), (0.380, 0.150, 0.040))))
    Z.tint(m, "paint", *(((0.036, 0.056, 0.060), (0.052, 0.082, 0.088)) if not late else ((0.090, 0.036, 0.016), (0.048, 0.054, 0.046))))
    Z.tint(m, "steelw", *(((0.300, 0.305, 0.280), (0.420, 0.430, 0.400)) if not late else ((0.120, 0.048, 0.022), (0.215, 0.195, 0.150))))
    us.weed.hide_render = us.weed.hide_viewport = not late
    st.panec.inputs["Color" if st.panec.type == "EMISSION" else "Emission Color"].default_value = (1.0, 0.16, 0.045, 1) if late else (1.0, 0.66, 0.30, 1)
    B = Z.B

    def hold(M, p, d, n):
        """A hand in somebody's own frame."""
        q = M.to_3x3()
        return B.grip(M @ V3(p), q @ V3(d), q @ V3(n))

    def standing(who, X, y=2.02, **kw):
        """Someone stands in the bow, looking the way the boat goes."""
        M = X @ tr((0, y, 0.045)) @ rot(PI, 4, "Z")
        who.pose(M, feet=((-0.12, 0.02, 0.0, 0.0), (0.12, -0.04, 0.0, 0.0)), **kw)
        return M

    def offer(who, X, thing, at, tip, hk=1.0, **kw):
        """Both hands under something flat that is held up to us. at: its middle in the world, tip: how far its face looks up."""
        L = tr(at) @ rot(PI / 2 - tip, 4, "X") @ rot(0.03 * S(0.9 * t), 4, "Z")
        thing(L)
        th, q = (0.034 if who is st.cap else 0.0), L.to_3x3()
        hw = 0.103 if who is st.cap else 0.110
        hs = [B.grip(L @ V3((s * (hw + 0.012), -0.128, -th * 0.55 - (0.018 if th else 0.028))), q @ V3((-s * 0.34, 1.0, 0.03 if th else -0.05)), q @ V3((0, 0.02 if th else -0.05, 1))) for s in (-1, 1)]
        for h in who.hands:
            h.set((0.10, 0.12, 0.16, 0.22) if who is st.cap else (0.0, 0.01, 0.03, 0.06), 0.0)
        return standing(who, X, hands=hs, **kw)

    X = AT(0.0, YB, PI, bob) @ rot(0.012 * S(0.9 * t), 4, "Y")
    if w in ("hook", "hand"):                                   # the same picture: somebody in a boat holds a letter up to the lens
        # the last second of the film runs into the first
        u = (t if w == "hook" else t - T("end"))
        brt = 0.010 * S(1.3 * u)
        us.root.matrix_world = AT(9.5, 26.0, 0.42 + PI, -0.25)
        lit.update(lamp=0.0, bulk=0.0, top=0.0, red=6.0, pane=1.3)
        nod = -0.20 + brt
        if w == "hand":
            nod += 0.16 * (1 - ease(t, T("please-0.25"), T("please+0.15"))) + 0.05 * ease(t, T("home2-0.6"), T("home2")) * (1 - ease(t, T("home2+0.3"), T("home2+0.9")))
        else:
            nod += 0.0
        at = V3((0.02, 0.85 + 0.010 * S(1.1 * u), 1.555 + 0.010 * S(1.3 * u + 0.4)))
        X = AT(0.0, YB, PI, 0.018 * S(1.1 * u) + 0.010 * S(1.9 * u + 1))
        offer(st.me, X, lambda L: setattr(st.mom, "matrix_world", L), at, 0.36, nod=nod, lean=0.10, turn=0.03 * S(0.7 * u))
        speak(st.me, asks if w == "hand" else 0.0)
        show.update(me=True, jol=True, row=True)
        st.row.pose(jol_at(st, X), X, 0.4, 0.0, 1.0)
        fill(st, 0, (-0.9, -0.45, 2.8), (0, 1.2, 1.55), 0.35, 22, LAMPW), fill(st, 1, (1.9, 5.2, 2.8), (0, 1.4, 1.4), 0.9, 120, RED), fill(st, 2, (-2.6, 3.4, 3.2), (0, 1.5, 1.5), 0.9, 26, COLD)
    elif w in ("watch", "lights"):                              # at the rail, from behind
        M = AT(0.85, -0.36, PI, DK)
        an = 0.0 if w == "watch" else 0.25 * ease(t, T("lights-0.4"), T("lights+0.2"))
        g = [B.grip((0.85 + s * 0.24, -0.135, RAIL + 0.060), (-s * 0.35, 0.94, 0.03), (0, 0, -1)) for s in (1, -1)]
        sh = S(1.05 * (t - t0) - 0.6)
        st.me.pose(M, lean=0.24 + 0.05 * sh, tilt=0.05 * sh, roll=0.035 * sh, feet=((-0.11, 0.05, 0, 0), (0.11, 0.12, 0, 0)), nod=-0.02 + 0.03 * S(0.9 * t), turn=(0.62 * S(1.25 * (t - t0) - 1.2)) if w == "watch" else 0.12 * (1 - an * 4) - an * 0.3, hands=g)
        for h in st.me.hands:
            h.set((0.42, 0.44, 0.46, 0.50), 0.3)
        show.update(me=True)
        if w == "watch":
            fill(st, 0, (-2.4, -2.6, 4.2), (0.8, -0.5, 2.4), 0.5, 26, WARM)
        else:
            lit.update(lamp=0.0, bulk=0.0, top=0.0, red=1.5, pane=1.2)
            q = ease(t, T("lights-0.25"), T("another+0.6"))
            yl = 80.0 - 24.0 * q
            show["liner"] = (AT(2.6 - 0.30 * yl, yl, -PI / 2 + 0.62, -0.2), 0.45 + 1.0 * q)
            fill(st, 0, (3.4, -3.8, 3.6), (0.8, -0.5, 2.3), 0.6, 30, RED), fill(st, 1, (-1.2, 2.8, 4.2), (0.8, -0.4, 2.6), 0.8, 16, COLD)
    elif w == "log":                                            # the pencil writes: Fog. No wind.
        q = min(1.0, max(0.0, (t - t0 - 0.12) / (t1 - t0 - 0.38)))
        x = st.wx[0] - 0.001 + (st.wx[1] - st.wx[0] + 0.002) * q
        m["writeto"].default_value = x
        up = 0.010 * ease(t, t1 - 0.24, t1 - 0.05)
        L = us.log.matrix_world
        tip = L @ V3((0.092 + x + 0.0015, 0.0018 + 0.0032 * S(34 * t) * (0 < q < 1), 0.0222 + up))
        d = V3((-0.30, 0.52, 0.80)).normalized()                 # up along the pencil, toward the hand
        us.pencil.matrix_world = tr(tip) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        at = tip + d * 0.058 + V3((-0.052, 0.098, 0.004))
        h = st.mine[1]
        h.set((0.52, 0.58, 0.70, 0.78), 0.62)
        h.place(B.grip(at, V3((0.26, -0.93, -0.18)), V3((0.62, 0.10, -0.75))))
        fill(st, 0, (0.7, -1.2, DK + 2.1), (1.25, -1.95, DK + 0.86), 0.3, 3.0, WARM)
    elif w == "limp":
        fill(st, 0, (1.0, -5.2, DK + 5.6), (4.6, -3.2, DK + 8.0), 0.8, 95, (0.86, 0.95, 0.86)), fill(st, 1, (3.2, 0.2, DK + 6.0), (4.6, -3.2, DK + 8.2), 0.5, 60, WARM)
        lit.update(top=0.16)
    elif w == "comes":
        u = t - t0
        y = 158.0 - 29.0 * u + 1.9 * u * u
        show["ship"] = (AT(-3.4, y, -PI / 2 + 0.16, -0.15), 1.5, 2.2)
        M = AT(1.02, -0.42, PI, DK)
        a = ease(t, T("came-0.25"), T("came+0.35"))
        g = [B.grip((1.02 + s * 0.22, -0.135, RAIL + 0.060), (-s * 0.30, 0.95, 0.03), (0, 0, -1)) for s in (1, -1)]
        st.me.pose(M, lean=0.20 - 0.18 * a, feet=((-0.11, 0.05, 0, 0), (0.11, 0.12, 0, 0)), nod=0.06 - 0.24 * a, turn=0.24, hands=g)
        for h in st.me.hands:
            h.set((0.42, 0.44, 0.46, 0.50), 0.3)
        show.update(me=True)
        fill(st, 0, (-1.4, -2.6, 4.0), (1.0, -0.5, 2.4), 0.5, 20, WARM)
    elif w == "sails":
        show["ship"] = (AT(1.0, 31.0 - 0.9 * (t - t0), -PI / 2 + 0.34, -0.15), 1.35, 0.8)
        fill(st, 0, (-14, 10, 20), (0, 28, 17), 4.0, 4200, COLD)
    elif w == "row":
        q = (t - t0) / (t1 - t0)
        y = 9.6 - (9.6 - 5.0) * (1 - (1 - q) ** 1.25)
        X = AT(0.35 - 0.25 * q, y, PI + 0.10 * (1 - q), bob)
        show["ship"] = (AT(3.0, 37.0, PI + 0.10, -0.15), 1.0, 0.8)
        up = ease(t, T("stood-0.40"), T("stood+0.40"))
        st.row.pose(jol_at(st, X), X, t, 2.6, 0.0)
        M = X @ tr((0, 1.62 + 0.40 * up, 0.045)) @ rot(PI, 4, "Z")
        st.cap.pose(M, drop=0.40 * (1 - up), lean=0.16 * (1 - up) + 0.05, feet=((-0.12, -0.36 * (1 - up) + 0.02, 0.0, 0.0), (0.12, -0.40 * (1 - up) - 0.04, 0.0, 0.0)), nod=0.10 - 0.20 * up, hands=[hold(M, (s * 0.10, -0.33, 0.86 + 0.34 * up), (-s * 0.55, -0.80, 0.10), (-s * 0.2, 0.1, 1.0)) for s in (-1, 1)])
        st.bundle.set(M @ tr((0, -0.385, 0.920 + 0.34 * up)) @ rot(0.35, 4, "X"))
        for h in st.cap.hands:
            h.set((0.20, 0.22, 0.26, 0.30), 0.15)
        show.update(jol=True, cap=True, row=True)
        fill(st, 0, (-1.6, -0.2, 5.2), (0.2, y - 2, 1.0), 0.8, 330, WARM), fill(st, 1, (3.0, 20.0, 5.0), (0, y, 0.8), 1.6, 700, RED)
    elif w in ("held", "please", "just", "never", "name", "tired", "took"):
        show.update(us=False, jol=True, cap=True, row=True)     # we stand at our own wall: it would be in the lens
        show["ship"] = (AT(3.6 if w != "please" else 5.0, 31.0, PI + 0.10, -0.15), 1.0, 0.8)
        up = ease(t, t0 + 0.05, T("held+0.55")) if w == "held" else 1.0
        at = V3((0.0, 1.02 - 0.16 * up, 1.12 + 0.42 * up + 0.010 * S(1.1 * t) - dict(please=0.10, tired=0.16).get(w, 0.0)))
        nod, turn, lean = -0.27 + 0.12 * (1 - up), 0.03 * S(0.8 * t), 0.06
        if w == "please":
            nod += 0.10 * ease(t, T("gone"), T("gone+0.7")) - 0.05 * ease(t, T("gone+1.0"), T("gone+1.4"))
            turn += 0.05 * S(1.7 * (t - T("v1"))) * (t < T("gone+0.9"))
        elif w == "tired":
            nod += 0.02 + 0.22 * ease(t, T("tired-0.20"), T("tired+0.55"))
            lean += 0.04 * ease(t, T("tired-0.20"), T("tired+0.55"))
        elif w == "took":
            nod += 0.05 + 0.10 * ease(t, T("took"), T("took+0.6"))
        got = ease(t, T("took+0.10"), T("took+0.95")) if w == "took" else 0.0
        tip = 0.42 + (0.12 if w in ("name", "just") else 0)
        if got > 0:                                             # his hands stay, the letters go with ours
            offer(st.cap, X, lambda L: None, at + V3((0, 0.14 * got, -0.50 * got)), tip + 0.25 * got, nod=nod, turn=turn, lean=lean)
            for h in st.cap.hands:
                h.set([x + 0.16 * got for x in (0.10, 0.12, 0.16, 0.22)], 0.0)
        else:
            offer(st.cap, X, st.bundle.set, at, tip, nod=nod, turn=turn, lean=lean)
        speak(st.cap, said if w in ("please", "just") else 0.0)
        st.row.pose(jol_at(st, X), X, 0.4 + 0.10 * S(0.5 * t), 1.0, 0.0 if w == "held" else 0.55)
        if w in ("never", "took"):                              # our own hand
            L = tr(at) @ rot(PI / 2 - tip, 4, "X")
            if w == "never":
                q = ease(t, t0 + 0.10, T("never+0.55")) * 0.82 - 0.62 * ease(t, T("never+0.70"), T("never+1.05"))
            else:
                q = ease(t, t0 - 0.30, T("took+0.05"))
                L = tr(V3((0.16, -0.10, -0.26)) * got) @ L
                st.bundle.set(L)
            q3 = L.to_3x3()
            p = L @ V3((0.165 + 0.10 * (1 - q), 0.020 - 0.02 * (1 - q), 0.052 + 0.30 * (1 - q)))
            st.mine[1].set((0.20 + 0.10 * q, 0.22 + 0.12 * q, 0.26 + 0.12 * q, 0.30 + 0.12 * q), 0.05 + 0.10 * q)
            st.mine[1].place(B.grip(p, q3 @ V3((-1.0, 0.14, -0.16 - 0.30 * (1 - q))), q3 @ V3((-0.10, 0.0, -1.0))))
        if w in ("just", "please", "held"):
            st.drops.set([at + V3((x, -0.02, -0.085)) for x in (-0.09, 0.05, 0.10)], t, 0.0, 0.0050, 0.7)
        k0 = dict(name=1.1, just=1.1, tired=0.85).get(w, 1.0)
        fill(st, 0, (-0.9, -0.55, 2.35), (0, 1.2, 1.55), 0.35, 23 * k0, LAMPW), fill(st, 1, (1.9, 5.2, 2.8), (0, 1.4, 1.4), 0.9, 150, RED), fill(st, 2, (-2.6, 3.4, 3.2), (0, 1.5, 1.5), 0.9, 90, COLD), fill(st, 3, (0.55, 0.0, 1.30), (0, 1.35, 1.68), 0.30, 5.0, LAMPW)
    elif w == "knows":
        show.update(us=False)
        u = t - t0
        show["ship"] = (AT(-9.0 + 2.6 * u, 52.0, 0.12, -0.15), 1.2, 1.5)
        fill(st, 0, (-30, 18, 34), (-4, 50, 12), 6.0, 26000, COLD)
    elif w == "cape":
        cape_night(st, T, t, t0, t1, show, tr, rot)
    elif w == "grave":
        show.update(us=False, grave=True)
        g = V3(FARG)
        st.grave.matrix_world = tr(g)
        fill(st, 0, tuple(g + V3((-2.2, -2.0, 2.4))), tuple(g + V3((0, 0, 0.6))), 0.8, 120, (0.84, 0.95, 0.90))
    elif w == "names":                                          # on the hatch, beside the lantern
        O = V3((2.05, -2.42, DK + 0.846))
        flat = lambda k, dx=0.0, dy=0.0, up=0.0, a=0.0: tr(O + V3((dx, dy, 0.004 + 0.0052 * k + up))) @ rot(a, 4, "Z")    # noqa: E731
        go = [T("names+0.62"), T("streets-0.16"), T("streets+1.30"), T("new-0.28")]
        st.mom.matrix_world = flat(0, 0, 0, 0, 0.02)
        act = None
        for i, a in enumerate(go):
            q = ease(t, a, a + 0.42) if i < 3 else 0.15 * ease(t, T("bottom-0.35"), T("bottom+0.75")) + 0.85 * ease(t, a, a + 0.42)
            if q >= 1:
                continue
            st.old[i].matrix_world = flat(4 - i, 0.42 * q, -0.06 * q, 0.10 * S(PI * min(1, q * 0.9)), (0.05, -0.04, 0.03, -0.05)[i] - 0.5 * q)
        # the right hand slides them off, one by one
        j = max([0] + [i for i, a in enumerate(go) if t >= a - 0.42])
        a = go[j]
        q, r = ease(t, a, a + 0.42), ease(t, a - 0.42, a - 0.04)
        if t > T("bottom-0.8"):
            j, a = 3, go[3]
            q, r = 0.15 * ease(t, T("bottom-0.35"), T("bottom+0.75")) + 0.85 * ease(t, a, a + 0.42), ease(t, T("bottom-0.75"), T("bottom-0.38"))
        gone = ease(t, a + 0.42, a + 0.55) if j < 3 else ease(t, a + 0.42, a + 0.9)
        L = flat(4 - j, 0.42 * q, -0.06 * q, 0.10 * S(PI * min(1, q * 0.9)), (0.05, -0.04, 0.03, -0.05)[j] - 0.5 * q)
        q3 = L.to_3x3()
        off = 0.16 * (1 - r) + 0.14 * gone
        p = L @ V3((0.172 + off, -0.040 - 0.3 * off, 0.024 + 0.25 * off))
        st.mine[1].set((0.12, 0.16, 0.22, 0.28), 0.30), st.mine[1].place(B.grip(p, q3 @ V3((-0.93, 0.34, -0.12)), q3 @ V3((-0.14, 0, -1))))
        if t > T("mother-0.45"):                                # and touches the name
            u = ease(t, T("mother-0.45"), T("mother+0.15"))
            p = O + V3((-0.035 + 0.13 + 0.12 * (1 - u), -0.128 - 0.14 * (1 - u), 0.052 + 0.05 * (1 - u) + 0.0012 * S(21 * t) * u))
            st.mine[1].set((0.10, 0.42, 0.52, 0.58), 0.45), st.mine[1].place(B.grip(p, V3((-0.70, 0.62, -0.22)), V3((-0.10, -0.10, -1))))
        fill(st, 0, (O.x - 0.80, O.y + 0.22, O.z + 0.62), tuple(O), 0.12, 7.0, WARM), fill(st, 1, (O.x + 1.0, O.y + 0.7, O.z + 1.4), tuple(O), 0.5, 4.0, COLD)
    elif w == "same":                                           # beside what we wrote an hour ago
        q = ease(t, t0 - 0.25, t0 + 0.35)
        L = us.log.matrix_world
        st.mom.matrix_world = L @ tr((0.030 - 0.02 * (1 - q), -0.096 - 0.10 * (1 - q), 0.030 + 0.03 * (1 - q))) @ rot(0.03, 4, "Z")
        p = st.mom.matrix_world @ V3((-0.186, -0.075, 0.026))
        q3 = st.mom.matrix_world.to_3x3()
        st.mine[0].set((0.12, 0.16, 0.22, 0.28), 0.30), st.mine[0].place(B.grip(p, q3 @ V3((0.98, 0.06, -0.12)), q3 @ V3((0.14, 0, -1))))
        fill(st, 0, (0.7, -1.2, DK + 2.1), (1.25, -1.95, DK + 0.86), 0.3, 3.6, WARM)
    elif w == "page":
        c = V3((1.35, -1.55, DK + 1.28))
        P = tr(c) @ rot(PI, 4, "Z") @ rot(0.62 + 0.02 * S(1.1 * t), 4, "X") @ rot(0.02 * S(0.8 * t), 4, "Z")
        st.page.matrix_world = P
        q3 = P.to_3x3()
        for s, h in zip((-1, 1), st.mine):
            h.set((0.0, 0.01, 0.03, 0.06), 0.0)
            h.place(B.grip(P @ V3((s * 0.112, -0.120, -0.030)), q3 @ V3((-s * 0.45, 0.88, -0.06)), q3 @ V3((-s * 0.05, -0.06, 1))))
        n = q3 @ V3((0, 0, 1))
        fill(st, 0, tuple(c + n * 0.55 + V3((-0.45, 0, 0.25))), tuple(c), 0.18, 2.4, WARM), fill(st, 1, tuple(c + n * 0.4 + V3((0.55, 0.1, 0.1))), tuple(c), 0.25, 0.8, COLD)
    elif w == "wrote":                                          # and then I looked up
        M = AT(1.35, -1.15, 0.0, DK)
        up = ease(t, T("notyet-0.05"), T("notyet+0.45"))
        at = M @ V3((0.0, -0.42, 1.20))
        P = tr(at) @ rot(0.62, 4, "X")
        P = tr(at) @ rot(PI, 4, "Z") @ rot(0.70, 4, "X")
        st.page.matrix_world = P
        q3 = P.to_3x3()
        hs = [B.grip(P @ V3((-s * 0.112, -0.120, -0.030)), q3 @ V3((s * 0.45, 0.88, -0.06)), q3 @ V3((s * 0.05, -0.06, 1))) for s in (-1, 1)]
        st.me.pose(M, lean=0.05, nod=0.34 - 0.52 * up, turn=0.05 * S(1.3 * t) * (1 - up), hands=hs)
        for h in st.me.hands:
            h.set((0.0, 0.01, 0.03, 0.06), 0.0)
        speak(st.me, 0.0)
        show.update(me=True)
        gl = ease(t, T("notyet-0.25"), T("notyet+0.7"))
        fill(st, 0, (1.05, -2.1, DK + 0.95), (1.35, -1.2, DK + 1.55), 0.12, 5.5 * (1 - 0.5 * gl), WARM), fill(st, 1, (1.9, -3.4, DK + 4.6), (1.35, -1.2, DK + 1.6), 0.7, 95 * gl, RED), fill(st, 2, (-1.2, 1.6, DK + 2.6), (1.35, -1.1, DK + 1.6), 0.6, 26, COLD)
        lit.update(lamp=1.0 - 0.5 * gl)
    elif w == "empty":
        gl = 0.45 + 0.55 * ease(t, t0, T("still+0.6"))
        M = AT(1.02, -0.42, PI, DK)
        g = [B.grip((1.02 + s * 0.22, -0.135, RAIL + 0.060), (-s * 0.30, 0.95, 0.03), (0, 0, -1)) for s in (1, -1)]
        st.me.pose(M, lean=0.10, feet=((-0.11, 0.05, 0, 0), (0.11, 0.12, 0, 0)), nod=-0.10 - 0.30 * ease(t, T("still+0.2"), T("still+1.0")), turn=0.45 * S(1.5 * (t - t0) - 0.6) * (1 - ease(t, T("still-0.1"), T("still+0.5"))), hands=g)
        for h in st.me.hands:
            h.set((0.42, 0.44, 0.46, 0.50), 0.3)
        show.update(me=True)
        lit.update(red=1.2 * gl, lamp=1 - 0.8 * gl)
        fill(st, 0, (-1.4, -2.6, 4.0), (1.0, -0.5, 2.4), 0.5, 20 * (1 - 0.6 * gl), WARM), fill(st, 1, (3.0, -4.2, 5.2), (1.0, -0.5, 2.4), 0.7, 90 * gl, RED)
    elif w == "flag":
        lit.update(lamp=0.0, bulk=0.0, top=0.0, red=2.6, pane=0.0)
        fill(st, 0, (3.0, -1.2, DK + 5.0), (5.6, -2.4, DK + 8.4), 0.7, 240, RED), fill(st, 1, (0.6, -6.0, DK + 9.6), (5.4, -2.6, DK + 8.4), 0.8, 130, (0.86, 0.95, 0.86))
    elif w == "old":
        lit.update(lamp=0.0, bulk=0.0, top=0.0, red=3.2, pane=1.4)
        fill(st, 0, (-10, 13, 9), (-3, 0, 2), 3.0, 5200, COLD), fill(st, 1, (-3.0, 6.0, 0.8), (-3, 0, 2.0), 1.6, 420, RED)
    elif w == "across":                                         # in the boat, the lights ahead
        show.update(us=False, me=True, jol=True, row=True)
        X = AT(0.0, 40.0 + 0.9 * (t - t0), 0.0, bob)
        st.row.pose(jol_at(st, X), X, t, 2.6, 0.0)
        M = standing(st.me, X, 2.02, lean=0.05, nod=-0.05, turn=0.06 * S(0.7 * t), hands=(None, None))
        show["liner"] = (AT(1.8, 40.0 + 44.0, -PI / 2 - 0.26, -0.2), 1.3)
        fill(st, 0, (-1.8, 35.0, 3.8), (0, 40.5, 1.0), 0.8, 300, RED), fill(st, 1, (2.6, 47.0, 4.6), (0, 41.0, 1.2), 0.9, 330, (0.92, 1.0, 0.92))
    if w not in ("held", "please", "just"):
        st.drops.set(None)
    for i in range(6):                                          # fog that drifts over the water
        a = dict(watch=0.55, comes=0.45, empty=0.50, lights=0.40, row=0.30, across=0.30).get(w, 0.0)
        if a <= 0:
            st.puffs.set(i, V3((0, -900, -200)), cam, 0.1, 0.0, mi, 0.0)
            continue
        dr = {"across": 46.0}.get(w, 9.0)
        x = (i * 9.7 + 0.55 * t + 40) % 46 - 30 + cam.x * 0.5
        st.puffs.set(i, V3((x if w != "across" else x + 8, dr + 5.5 * (i % 3) + 1.3 * i, 1.7 + 1.3 * (i % 2))), cam, 5.0 + 1.4 * (i % 4), a, tuple(1.75 * q for q in mi), 0.10 * t + 3.1 * i)
    # what is in the picture
    if not show["jol"]:
        jol.root.matrix_world = FAR
    if not show["row"]:
        st.row.hide()
    if not show["cap"]:
        st.cap.hide()
    if not show["me"]:
        st.me.hide()
    if not show["grave"]:
        st.grave.matrix_world = FAR
    if not show["cape"]:
        st.cape.matrix_world = FAR
    if not show["moon"]:
        st.moon.matrix_world = FAR
        st.moonh((0, 0, -400), cam, 1, 0)
    if not show["us"]:
        us.root.matrix_world = FAR
        lit = dict(lamp=0.0, bulk=0.0, top=0.0, red=0.0, pane=0.0)
    if show["ship"]:
        M, k_, h_ = show["ship"][:3]
        ship.set(M, k_, t, cam, show["ship"][3] if len(show["ship"]) > 3 else 1.0, h_)
    else:
        ship.set(None)
    if show["liner"]:
        st.liner.set(show["liner"][0], cam, show["liner"][1])
    else:
        st.liner.set(None)
    us.fly(t, 0.0 if t < T("flag-0.6") and w != "hook" else 1.0)
    us.lights(t, cam, **lit)


def jol_at(st, X):
    st.jol.root.matrix_world = X
    return st.jol


def speak(g, k):
    face, smile, lips = g.mouth
    face.value, smile.value, lips.value = min(1.0, k * 1.1), 0.0, min(1.0, k * 1.1)


def cape_night(st, T, t, t0, t1, show, tr, rot):
    """She runs at the last rock, and never gets by. Nights go over her, faster and faster."""
    import birch as BI
    from mathutils import Vector as V3
    S, C, PI = math.sin, math.cos, math.pi
    show.update(us=False, cape=True, moon=True)
    st.cape.matrix_world = tr((1.5, 19.0, 0))
    st.water.scale = (0.30, 0.30, 0.30)
    a = T("so-0.35")
    u = t - t0
    ph = 0.16 * u if t < a else 0.16 * (a - t0) + 0.16 * (t - a) + 0.42 * (t - a) ** 1.7      # nights gone by
    n = ph - math.floor(ph)
    day = max(0.0, S(2 * PI * (n - 0.62) / 0.76 * 1.0)) if 0.62 < n < 1.0 else 0.0
    lo, hi, k, mi, se, scol, ex = LIGHT["cape"]
    d = 0.75 * day * (t >= a)
    mx = lambda p, q: tuple(x + (y - x) * d for x, y in zip(p, q))    # noqa: E731
    st.sky(mx(lo, (0.30, 0.31, 0.25)), mx(hi, (0.13, 0.16, 0.16)), 1.0), BI.mist(mx(mi, (0.28, 0.29, 0.235)))
    st.sun.data.energy = se + 1.1 * d
    v = min(1.0, n / 0.62)
    an = PI * (0.92 - 0.84 * v)
    p = V3((6.6 * C(an), 26.0, 2.2 + 7.6 * S(an)))
    on = min(1.0, 6 * v, 6 * (1 - v)) if n < 0.62 else 0.0
    cam = st.cam_o.matrix_world.translation
    st.disck.inputs["Emission Strength"].default_value = 1.1 * on
    st.moon.matrix_world = tr(p) @ (cam - p).to_track_quat("Z", "Y").to_matrix().to_4x4() if on > 0.01 else tr((0, -900, -200))
    st.moonh(p + (cam - p).normalized() * 0.3, cam, 2.8, 0.30 * on)
    # forward to the rock, and thrown back again
    q = 0.5 - 0.5 * C(2 * PI * min(1.0, u / (a - t0 + 0.9)) * 0.5) if t < a + 0.9 else 1.0
    x = -4.6 + 3.7 * q - (0.0 if t < a else 0.75 * (0.5 - 0.5 * C(2 * PI * (ph - (0.16 * (a - t0))) * 1.0)))
    M = tr((x, 12.5, -0.02 + 0.02 * S(5 * t))) @ rot(0.10, 4, "Z") @ rot(0.05 * S(3.1 * t), 4, "X") @ rot(-0.045 * S(4.3 * t), 4, "Y")
    show["ship"] = (M, 1.05, 0.8, 0.115)


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    P = FOCUS.get(shot(T, t)[0])
    P = P(T, t) if callable(P) else P
    return max(0.12, (f["cam"].inverted() @ V3(P)).z * -1) if P else 3.0


FOCUS = dict(hook=(0.02, 1.05, 1.58), hand=(0.02, 1.10, 1.60), watch=(0.85, -0.6, 2.6), log=(1.21, -1.985, DK + 0.885), limp=(4.6, -3.0, DK + 8), comes=lambda T, t: (0.8, -0.4 + 40 * ease(t, T("came"), T("came+0.8")), 2.6), sails=(0, 28, 15), row=lambda T, t: (0.2, 14.0 - 8.5 * (t - T("a4-0.35")) / 3.4, 1.0),
             held=(0, 1.05, 1.60), please=(0, 1.32, 1.62), just=(0, 0.88, 1.54), knows=(0, 50, 8), cape=(0, 13, 1), never=(0, 0.95, 1.56), name=(0, 0.87, 1.54), grave=(FARG[0], FARG[1] - 0.08, FARG[2] + 0.6), tired=(0, 1.30, 1.60), took=(0, 0.95, 1.56),
             names=(2.05, -2.42, DK + 0.87), same=(1.27, -1.90, DK + 0.89), page=(1.35, -1.55, DK + 1.28), wrote=(1.35, -1.30, DK + 1.62), empty=(0.9, -0.3, 2.6), flag=(5.6, -2.6, DK + 8.4), old=(0, 0, 3), lights=lambda T, t: (0.85, -0.5 + 30 * ease(t, T("lights-0.2"), T("lights+0.6")), 2.6), across=(0, 42.0, 1.5))


def movers(st):
    import dutch as Z
    mesh = lambda *r: [o for q in r for o in Z.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = dict(cap=mesh(st.cap.root), me=mesh(st.me.root), bundle=mesh(st.bundle.root), mom=mesh(st.mom), page=mesh(st.page), jol=mesh(st.jol.root), mineL=[st.mine[0].ob], mineR=[st.mine[1].ob], pencil=mesh(st.us.pencil))
    for n, g in (("cap", st.cap), ("me", st.me)):
        out[n + "R"], out[n + "L"] = [g.hands[0].ob], [g.hands[1].ob]
        out[n + "legs"] = mesh(*[q for lg in g.leg for q in lg])
    for k, g in enumerate(st.row.p):
        out[f"row{k}"] = mesh(g.root)
        out[f"row{k}legs"] = mesh(*[q for lg in g.leg for q in lg])
    out["oars"] = mesh(*st.jol.oars)
    return out, ("d_red", "c_h", "o_h", "d_moonh", "d_weed", "c_weed")


def over(dy, d):
    """In front of the letter: how far up the page, how far away."""
    c, up, n = (1.35, -1.55, DK + 1.28), (0, -math.cos(0.62), math.sin(0.62)), (0, math.sin(0.62), math.cos(0.62))
    q = tuple(a + b * dy for a, b in zip(c, up))
    return tuple(a + b * d for a, b in zip(q, n)), q


CAMERA = [
    ("0.0", *look((0.05, 0.0, 2.05), (0.02, 1.60, 1.56), 31)), ("a2-0.35", *look((0.04, 0.12, 2.00), (0.02, 1.60, 1.57), 33)),
    ("a2-0.35", *look((2.25, -2.90, DK + 1.85), (0.30, 0.9, DK + 1.15), 25, "cut")), ("fog-0.30", *look((2.00, -2.60, DK + 1.80), (0.30, 0.9, DK + 1.22), 26)),
    ("fog-0.30", *look((1.22, -1.66, DK + 1.22), (1.20, -1.99, DK + 0.88), 42, "cut")), ("breath-0.25", *look((1.20, -1.68, DK + 1.18), (1.18, -1.99, DK + 0.88), 44)),
    ("breath-0.25", *look((1.7, -0.9, DK + 3.0), (4.7, -3.1, DK + 7.5), 34, "cut")), ("a3-0.35", *look((1.8, -0.95, DK + 3.1), (4.7, -3.1, DK + 7.8), 36)),
    ("a3-0.35", *look((1.90, -2.55, DK + 1.72), (0.1, 5.0, DK + 1.75), 27, "cut")), ("every-0.25", *look((1.80, -2.25, DK + 1.72), (-0.2, 5.0, DK + 1.95), 28)),
    ("every-0.25", *look((-0.6, -0.25, DK + 1.60), (1.0, 29.0, 9.0), 25, "cut")), ("a4-0.35", *look((-0.6, -0.20, DK + 1.60), (1.4, 28.0, 19.5), 25)),
    ("a4-0.35", *look((0.30, -0.35, DK + 1.75), (0.5, 11.0, 1.15), 34, "cut")), ("held-0.45", *look((0.30, -0.25, DK + 1.65), (0.12, 5.0, 1.30), 33)),
    ("held-0.45", *look((0.05, -0.04, 2.14), (0.0, 1.60, 1.42), 26, "cut")), ("v1-0.35", *look((0.04, 0.04, 2.10), (0.0, 1.60, 1.56), 28)),
    ("v1-0.35", *look((0.12, 0.20, 1.74), (0.0, 1.40, 1.68), 33, "cut")), ("just-0.25", *look((0.08, 0.32, 1.72), (0.0, 1.40, 1.69), 35)),
    ("just-0.25", *look((-0.18, 0.16, 1.94), (0.0, 0.92, 1.53), 32, "cut")), ("a5-0.40", *look((-0.13, 0.22, 1.90), (0.0, 0.92, 1.54), 34)),
    *ride("a5-0.40", "swore-0.25", (0.0, 0.0, 3.4), (2.2, 0.0, 3.3), (-6.0, 52.0, 12.0), (-1.0, 52.0, 11.5), 27),
    ("swore-0.25", *look((0.0, 0.0, 0.62), (0.0, 15.0, 2.9), 26, "cut")), ("so-0.35", *look((0.0, 0.35, 0.60), (0.1, 15.0, 2.9), 26)), ("a6-0.40", *look((0.0, 0.9, 0.58), (0.2, 15.0, 2.8), 26)),
    ("a6-0.40", *look((0.12, 0.02, 2.08), (0.06, 1.40, 1.52), 29, "cut")), ("people-0.30", *look((0.12, -0.03, 2.10), (0.06, 1.40, 1.52), 29)),
    ("people-0.30", *look((0.0, 0.38, 1.83), (0.0, 0.88, 1.53), 34, "cut")), ("dead-0.25", *look((0.0, 0.46, 1.78), (0.0, 0.88, 1.53), 36)),
    ("dead-0.25", *look((0.03, FARG[1] - 1.72, FARG[2] + 0.80), (0.0, FARG[1], FARG[2] + 0.60), 34, "cut")), ("a7-0.40", *look((0.03, FARG[1] - 2.15, FARG[2] + 0.84), (0.0, FARG[1], FARG[2] + 0.62), 33)),
    ("a7-0.40", *look((-0.20, 0.36, 1.66), (0.0, 1.38, 1.68), 36, "cut")), ("took-0.30", *look((-0.16, 0.48, 1.63), (0.0, 1.38, 1.66), 38)),
    ("took-0.30", *look((0.12, 0.02, 2.08), (0.06, 1.40, 1.52), 29, "cut")), ("a8-0.40", *look((0.12, -0.04, 2.08), (0.07, 1.40, 1.48), 29)),
    ("a8-0.40", *look((2.08, -2.66, DK + 1.42), (2.08, -2.40, DK + 0.85), 40, "cut")), ("bottom-0.20", *look((2.07, -2.65, DK + 1.38), (2.07, -2.41, DK + 0.85), 41)), ("new-0.05", *look((2.06, -2.64, DK + 1.35), (2.06, -2.41, DK + 0.85), 42)), ("mother+0.3", *look((2.05, -2.60, DK + 1.28), (2.045, -2.42, DK + 0.85), 42)), ("a9-0.35", *look((2.05, -2.595, DK + 1.27), (2.045, -2.42, DK + 0.85), 42)),
    ("a9-0.35", *look((1.262, -1.555, DK + 1.31), (1.250, -1.945, DK + 0.88), 39, "cut")), ("a10-0.35", *look((1.262, -1.590, DK + 1.275), (1.250, -1.945, DK + 0.88), 40)),
    ("a10-0.35", *look(*over(0.048, 0.315), 40, "cut")), ("worry-0.10", *look(*over(0.042, 0.315), 40)), ("worry+0.50", *look(*over(0.022, 0.318), 40)), ("cape2-0.85", *look(*over(0.012, 0.322), 40)), ("any", *look(*over(-0.024, 0.330), 40)), ("a11-0.40", *look(*over(-0.004, 0.400), 40)),
    ("a11-0.40", *look((1.28, -2.52, DK + 1.55), (1.35, -1.25, DK + 1.47), 33, "cut")), ("a12-0.35", *look((1.30, -2.34, DK + 1.55), (1.35, -1.25, DK + 1.52), 35)),
    ("a12-0.35", *look((1.90, -2.55, DK + 1.72), (0.1, 5.0, DK + 1.75), 27, "cut")), ("flag-0.35", *look((1.86, -2.45, DK + 1.72), (0.0, 5.0, DK + 1.85), 27)),
    ("flag-0.35", *look((1.7, -0.9, DK + 3.0), (5.2, -2.7, DK + 7.6), 32, "cut")), ("a13-0.45", *look((1.9, -1.0, DK + 3.2), (5.3, -2.7, DK + 7.8), 34)),
    ("a13-0.45", *look((-12.8, 13.2, 2.2), (-2.6, -2.6, 4.9), 22, "cut")), ("tonight-0.30", *look((-11.2, 12.2, 2.1), (-2.2, -2.6, 4.9), 22)),
    ("tonight-0.30", *look((2.75, -3.60, DK + 1.95), (0.55, 0.9, DK + 1.15), 24, "cut")), ("rowing-0.45", *look((2.35, -3.10, DK + 1.88), (0.75, 0.9, DK + 1.35), 27)),
    *ride("rowing-0.45", "a14-0.40", (-0.42, 36.9, 1.95), (-0.30, 39.1, 1.88), (0.25, 44.0, 1.72), (0.30, 46.2, 1.77), 30),
    ("a14-0.40", *look((0.09, 0.26, 1.92), (0.0, 1.40, 1.60), 35, "cut")), ("gone2+0.9", *look((0.08, 0.20, 1.95), (0.0, 1.42, 1.59), 34)), ("home2-0.2", *look((0.05, 0.05, 2.06), (0.01, 1.56, 1.56), 30)), ("end", *look((0.05, 0.0, 2.05), (0.02, 1.60, 1.56), 31)),
]

EP = dict(
    slug="dutchman", look="varnish", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    pairs=[("capR", "bundle"), ("capL", "bundle"), ("capR", "cap"), ("capL", "cap"), ("meR", "mom"), ("meL", "mom"), ("meR", "page"), ("meL", "page"), ("meR", "me"), ("meL", "me"), ("mineR", "bundle"), ("mineR", "capL"), ("mineR", "capR"), ("mineR", "mom"), ("mineL", "mom"), ("mineL", "page"), ("mineR", "page"), ("mineR", "pencil"),
           ("caplegs", "jol"), ("melegs", "jol"), ("row0legs", "jol"), ("row1legs", "jol"), ("row2legs", "jol"), ("row3legs", "jol"), ("row0", "row1"), ("row2", "row3"), ("row0", "row2"), ("row1", "row3"), ("row0legs", "row2"), ("row1legs", "row3"), ("cap", "row2"), ("cap", "row3"), ("me", "row2"), ("me", "row3"), ("cap", "bundle"), ("me", "mom"), ("me", "page")],
    mix=[
        ("boat_night", 0, "a2-0.35", 0.55, dict(fade=0.05, fadein=0.05, start=2.0)), ("ship_under", 0, "a2-0.35", 0.34, dict(loop=False, fade=0.3, fadein=0.05, lp=1500)), ("ship_bell", "dont+0.30", "a2+1.6", 0.42, dict(loop=False, fade=0.6, fadein=0.002, start=1.72)),
        ("boat_night", "a2-0.35", "a4-0.35", 0.34, dict(fade=0.05, fadein=0.05, lp=2600)), ("ship_bell", "a2+0.95", "fog-0.2", 0.26, dict(loop=False, fade=0.5, fadein=0.002, lp=2600)), ("wool_coat", "watch-0.4", "watch+0.8", 0.20, dict(loop=False, fade=0.3, lp=2600)),
        ("pencil", "fog-0.20", "breath-0.25", 0.55, dict(loop=False, fade=0.08, fadein=0.01)), ("cloth_tilt", "breath-0.15", "wind+0.5", 0.13, dict(loop=False, fade=0.4, fadein=0.05, lp=1800)),
        ("ship_under", "came-0.35", "every-0.20", 0.40, dict(loop=False, fade=0.3, fadein=0.5, lp=700)), ("ship_under", "every-0.25", "a4-0.35", 0.70, dict(loop=False, fade=0.25, fadein=0.03)), ("flag_gale", "every-0.25", "a4-0.35", 0.26, dict(fade=0.2, fadein=0.03, rate=0.62, lp=900)),
        ("boat_night", "a4-0.35", "a5-0.40", 0.50, dict(fade=0.05, fadein=0.05, start=3.0)), ("oar_row", "a4-0.35", "stood+0.2", 0.50, dict(fade=0.5, fadein=0.03)), ("cart_creak", "stood-0.35", "stood+0.9", 0.22, dict(loop=False, fade=0.3, fadein=0.03, rate=0.8)), ("slow_drips", "held-0.45", "a5-0.40", 0.46, dict(fade=0.1, fadein=0.1)),
        ("ship_under", "v1-0.35", "a5-0.40", 0.24, dict(fade=0.1, fadein=0.3, lp=600)),
        ("boat_night", "a5-0.40", "swore-0.25", 0.30, dict(fade=0.05, fadein=0.05, lp=1400)), ("ship_under", "a5-0.40", "swore-0.25", 0.50, dict(loop=False, fade=0.1, fadein=0.05, lp=1200, start=1.0)),
        ("cape_sea", "swore-0.25", "a6-0.40", 0.40, dict(fade=0.05, fadein=0.05)), ("arctic_wind", "swore-0.25", "a6-0.40", 0.26, dict(fade=0.05, fadein=0.05)), ("thunder_far", "around-0.1", "forever+0.4", 0.24, dict(loop=False, fade=0.5, fadein=0.05)), ("arctic_wind", "so-0.35", "a6-0.40", 0.26, dict(fade=0.05, fadein=0.3, rate=1.45, start=2.0)),
        ("boat_night", "a6-0.40", "dead-0.25", 0.48, dict(fade=0.05, fadein=0.05)), ("slow_drips", "a6-0.40", "dead-0.25", 0.36, dict(fade=0.1, fadein=0.1)), ("wool_coat", "never-0.2", "never+1.2", 0.16, dict(loop=False, fade=0.3)),
        ("curtain_wind", "dead-0.25", "a7-0.40", 0.42, dict(fade=0.05, fadein=0.05, lp=900)), ("church_bell", "dead-0.20", "a7-0.45", 0.30, dict(loop=False, fade=0.5, fadein=0.005, lp=1400)),
        ("boat_night", "a7-0.40", "a8-0.40", 0.48, dict(fade=0.05, fadein=0.05, start=4.0)), ("breath_cold", "tired-0.3", "took-0.3", 0.26, dict(loop=False, fade=0.3)), ("wool_coat", "took-0.1", "took+0.9", 0.34, dict(loop=False, fade=0.3)), ("paper_flutter", "took+0.12", "took+1.0", 0.40, dict(loop=False, fade=0.3, fadein=0.02, lp=3500)),
        ("boat_night", "a8-0.40", "a12-0.35", 0.22, dict(fade=0.05, fadein=0.05, lp=1300, start=1.0)), ("paper_flutter", "names+0.55", "names+1.15", 0.62, dict(loop=False, fade=0.15, fadein=0.01)), ("paper_flutter", "streets-0.22", "streets+0.4", 0.60, dict(loop=False, fade=0.15, fadein=0.01, rate=1.08)), ("paper_flutter", "streets+1.24", "streets+1.85", 0.60, dict(loop=False, fade=0.15, fadein=0.01, rate=0.93)),
        ("paper_flutter", "bottom-0.40", "bottom+0.7", 0.42, dict(loop=False, fade=0.3, fadein=0.05, rate=0.62)), ("paper_flutter", "new-0.32", "new+0.4", 0.66, dict(loop=False, fade=0.2, fadein=0.01)), ("koto_one", "new-0.02", "mother+0.8", 0.42, dict(loop=False, fade=0.8, fadein=0.003, rate=0.749)),
        ("paper_flutter", "a9-0.38", "hand+0.2", 0.36, dict(loop=False, fade=0.2, fadein=0.01, rate=0.9)), ("paper_flutter", "a10-0.40", "dear+0.5", 0.50, dict(loop=False, fade=0.3, fadein=0.01, rate=0.8)), ("koto_one", "hand+0.02", "a10-0.4", 0.34, dict(loop=False, fade=0.5, fadein=0.003, rate=0.707)),
        ("ship_under", "cape2-0.4", "a12+0.3", 0.30, dict(fade=0.5, fadein=1.4, lp=500)), ("breath_in", "notyet+0.05", "notyet+0.9", 0.34, dict(loop=False, fade=0.3)),
        ("boat_night", "a12-0.35", "flag-0.35", 0.26, dict(fade=0.05, fadein=0.05, lp=1500)), ("flag_gale", "still+0.35", "flag-0.35", 0.34, dict(fade=0.05, fadein=0.8, lp=700)),
        ("flag_gale", "flag-0.35", "a13-0.45", 0.72, dict(fade=0.05, fadein=0.02)), ("ship_under", "flying-0.1", "a13-0.45", 0.60, dict(loop=False, fade=0.2, fadein=0.1)),
        ("cape_sea", "a13-0.45", "tonight-0.30", 0.40, dict(fade=0.05, fadein=0.05, lp=1500)), ("ship_under", "a13-0.45", "tonight-0.30", 0.48, dict(loop=False, fade=0.1, fadein=0.03, start=1.5)), ("flag_gale", "a13-0.45", "rowing-0.45", 0.24, dict(fade=0.1, fadein=0.05, lp=1500)), ("ship_bell", "long+0.1", "tonight+0.4", 0.24, dict(loop=False, fade=0.5, fadein=0.002, rate=0.84, lp=1800)),
        ("boat_night", "tonight-0.30", "rowing-0.45", 0.30, dict(fade=0.05, fadein=0.05, lp=2200)), ("fog_horn", "lights+0.75", "rowing+0.9", 0.62, dict(loop=False, fade=0.8, fadein=0.05)),
        ("oar_row", "rowing-0.45", "a14-0.40", 0.46, dict(fade=0.05, fadein=0.03, start=2.42)), ("boat_night", "rowing-0.45", "a14-0.40", 0.30, dict(fade=0.05, fadein=0.05)),
        ("boat_night", "a14-0.40", "end", 0.55, dict(fade=0.05, fadein=0.05, start=5.0)), ("ship_under", "home2+0.2", "end", 0.34, dict(loop=False, fade=0.05, fadein=0.5, lp=1500))],
    sound=dict(drone=[(0, 1.2), ("ship", 1.0), ("dont-0.3", 1.5), ("a2-0.1", 0.4), ("breath", 0.25), ("came", 0.9), ("every-0.25", 1.6), ("a4", 0.7), ("held", 0.9), ("v1", 0.6), ("a5", 0.6), ("swore", 0.9), ("so", 1.2), ("a6", 0.8), ("dead", 0.5), ("a7", 0.4), ("tired", 0.4), ("took", 0.9), ("a8", 0.35),
                      ("bottom", 0.7), ("new", 1.2), ("a9", 1.3), ("hand+0.6", 0.8), ("a10", 0.6), ("cape2", 1.0), ("notyet", 1.6), ("a12", 0.8), ("still", 1.0), ("flag-0.35", 1.8), ("a13-0.4", 1.0), ("tonight", 0.8), ("rowing", 0.8), ("a14", 0.9), ("home2", 1.3), ("end", 1.2)],
               booms=[("every-0.25", 0.50), ("took+0.10", 0.34), ("new-0.02", 0.36), ("hand-0.02", 0.46), ("notyet-0.02", 0.50), ("flag-0.35", 0.58), ("a14-0.40", 0.40)], heart=[("a9-0.3", "a10-0.4"), ("a11-0.4", "a12-0.3")]),
    cap_y=[("0", "a2-0.35", 330), ("a10-0.35", "a11-0.40", 236), ("a14-0.40", "end+9", 330)],      # the letters stay readable
    say=[
        dict(id="a1", text="If a ship ever asks you to carry her mail... don't.", pre=0.45, post=0.5, marks={"ship": "ship", "mail": "mail", "dont": "don't"}),
        dict(id="a2", text="Four in the morning, off the Cape of Good Hope. I had the watch. Thick fog. And not a breath of wind.", post=0.5, marks={"cape": "cape", "watch": "watch", "fog": "fog", "breath": "breath", "wind": "wind"}),
        dict(id="a3", text="Then a ship came out of it. Old. Wooden. With every sail full.", post=0.8, marks={"came": "came", "old": "old", "wooden": "wooden", "every": "every", "full": "full"}),
        dict(id="a4", text="They rowed across. And a man stood up, and held out a bundle of letters.", post=0.5, marks={"rowed": "rowed", "stood": "stood", "held": "held", "bundle": "bundle"}),
        dict(id="v1", text="Please. We've been gone so long. Just see that they get home.", voice="dutch", post=0.7, marks={"gone": "gone", "just": "just", "home1": "home"}),
        dict(id="a5", text="Every sailor knows that ship. The captain swore he'd get around this Cape, if it took him forever. So... it's taking him forever.", post=0.6, marks={"knows": "knows", "swore": "swore", "around": "around", "forever": "forever", "so": "so", "taking": "taking"}),
        dict(id="a6", text="And you never take the letters. The people they're written to have been dead for three hundred years.", post=0.6, marks={"never": "never", "people": "people", "dead": "dead", "hundred": "hundred"}),
        dict(id="a7", text="But he looked so tired. So I took them.", post=0.8, marks={"tired": "tired", "took": "took"}),
        dict(id="a8", text="Names I'd never heard. Streets that aren't there anymore. And then, at the bottom... a new one. It was to my mother.", post=0.7, marks={"names": "names", "streets": "streets", "bottom": "bottom", "new": "new", "mother": "mother"}),
        dict(id="a9", text="In my handwriting.", post=0.7, marks={"hand": "handwriting"}),
        dict(id="a10", text="Dear Mom. Don't worry. We'll be around the Cape any day now.", post=0.7, marks={"dear": "dear", "worry": "worry", "cape2": "cape", "any": "any"}),
        dict(id="a11", text="I never wrote that. Not yet.", post=0.9, marks={"wrote": "wrote", "notyet": "not"}),
        dict(id="a12", text="And then I looked up. There was still no wind. And our flag... was flying.", post=1.0, marks={"looked": "looked", "still": "still", "flag": "flag", "flying": "flying"}),
        dict(id="a13", text="That was a long time ago. But tonight, there are lights in the fog. Another ship. So we're rowing across.", post=0.6, marks={"long": "long", "tonight": "tonight", "lights": "lights", "another": "another", "rowing": "rowing"}),
        dict(id="a14", text="Please. We've been gone so long. Just see that it gets home.", post=1.3, marks={"please": "please", "gone2": "gone", "home2": "home"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

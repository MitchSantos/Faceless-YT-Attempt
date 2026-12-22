"""Nightmare Minutes EP12: The House That Turned Its Back (Baba Yaga). Decision video, no gore.
Folklore (docs/horror/SLATE.md, story 12): the hut on chicken legs that turns for the old words, the fence with one post still empty, the white,
red and black riders, the hands that grind her corn, and the guest who only asks about what she saw outside. The turns are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

X = 300.0
HX, HY = 0.0, 9.0                         # her house
MX, MY = 120.0, 7.0                       # yours
RY = -9.0                                 # the riders' road
EYE = 1.52
UP = 2.0                                  # how high the floor is when the house stands


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if d[1] < 0 and y < 0 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def around(a, r, z):
    """A place on a ring round her house; a = 0 is on your side."""
    a = math.radians(a)
    return (HX + r * math.sin(a), HY - r * math.cos(a), z)


# (from, until, name of the shot)
SHOTS = (("0", "a2-0.30", "hook"), ("a2-0.30", "fire-0.62", "wood"), ("fire-0.62", "baba-0.52", "cold"), ("baba-0.52", "a3-0.30", "chimney"), ("a3-0.30", "red-0.22", "rwhite"),
         ("red-0.22", "black-0.20", "rred"), ("black-0.20", "a5-0.35", "rblack"), ("a5-0.35", "except-0.30", "skulls"), ("except-0.30", "b1-0.35", "empty"), ("b1-0.35", "w1", "back"),
         ("w1", "with-0.12", "orb1"), ("with-0.12", "round-0.06", "orb2"), ("round-0.06", "w2-0.15", "orb3"), ("w2-0.15", "following-0.60", "tracks"), ("following-0.60", "rw1", "follow"),
         ("rw1", "back-0.35", "back"), ("back-0.35", "front-0.35", "claw"), ("front-0.35", "b4-0.45", "turn"), ("b4-0.45", "pair-0.45", "she"), ("pair-0.45", "b5-0.35", "hands"),
         ("b5-0.35", "but5-0.20", "speak"), ("but5-0.20", "q2-0.30", "poke"), ("q2-0.30", "w4-0.30", "ask"), ("w4-0.30", "got2", "last"), ("got2", "rw2", "grab"), ("rw2", "outside-0.40", "ask"),
         ("outside-0.40", "d2-0.30", "window"), ("d2-0.30", "red2-0.42", "dw"), ("red2-0.42", "black2-0.62", "dr"), ("black2-0.62", "d3-0.35", "db"), ("d3-0.35", "d4-0.30", "clever"),
         ("d4-0.30", "comes-0.30", "gives"), ("comes-0.30", "d5-0.35", "skull"), ("d5-0.35", "d6-0.40", "way"), ("d6-0.40", "end+9", "home"))
ROOM = ("she", "hands", "speak", "poke", "ask", "last", "grab", "window", "clever", "gives", "skull")
RIDE = ("rwhite", "rred", "rblack", "dw", "dr", "db")
MINE = ("cold", "home")
UPS = "d6_e+0.95"                         # your own house stands up


def shot(T, t):
    return next(n for a, b, n in SHOTS if T(a) <= t < T(b))


def build(st):
    import bpy
    from mathutils import Vector
    import bengal as B
    import birch as Y
    import hollow as HO
    import hunan as HU
    import nstage
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_end = 2000
    st.cam_o.data.clip_start = 0.02
    st.sky = Y.sky(sc)
    m = st.m = Y.mats()
    Y.land(random.Random(21), m)
    st.hut = Y.House("yh", m, sc, 3)
    st.own = Y.House("yo", m, sc, 57, roof="thatch")
    st.tops = Y.fence(m, random.Random(8))
    st.sk = Y.Skulls(m, len(st.tops) + 1)
    st.rider = Y.Rider(sc)
    st.room = Y.inside(random.Random(7), sc, m)
    st.y = Y.Yaga(sc, m)
    st.words = Y.words("yaga", ("b5", "w4", "d2", "d3"))
    gh = Y.fading(st.y.skin, -0.105, -0.022)
    kw = dict(size=1.10, long=1.12, thin=0.86, knob=0.22)
    st.hr = B.Hand("ghr", gh, st.y.nail, s=1, arm=0.22, **kw)
    st.hl = B.Hand("ghl", gh, st.y.nail, s=-1, arm=0.22, **kw)
    st.hy = B.Hand("yhand", st.y.skin, st.y.nail, s=1, arm=0.50, size=1.34, long=1.15, thin=0.84, knob=0.24)
    Y.D.loft("yh_sleeve", [[(math.cos(a) * r * (1 + 0.05 * math.sin(5 * a)), math.sin(a) * r * (1 + 0.05 * math.sin(5 * a)), z) for a in [2 * math.pi * i / 40 for i in range(40)]] for z, r in ((-1.00, 0.125), (-0.80, 0.108), (-0.62, 0.096), (-0.45, 0.086), (-0.27, 0.078), (-0.205, 0.074), (-0.200, 0.066))], st.y.dress, st.hy.root, cap=False)
    st.staff = HO.log("y_staff", (0, 0.004, -1.10), (0, 0, 0.0), 0.0165, m["log"], 77, None, m["end"])
    # tracks in the mud: your boots, and something with three toes
    mud = Y.air(Y.D.mat("y_mud", (0.020, 0.015, 0.011), 0.22, (0.012, 0.009, 0.007), 14, 0.3))
    mud.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.7
    st.prints = []

    def pr(parts, a, r, h, grow=1.0):
        bm = Y.bmesh.new()
        x, y, _ = around(a, r, 0)
        M = Y.tr((x, y, 0.024)) @ Y.rot(math.radians(h), 4, "Z") @ Y.Matrix.Scale(grow, 4)
        for cx, cy, sx, sy, an in parts:
            q = [bm.verts.new(M @ (Vector((cx, cy, 0)) + Y.rot(math.radians(an), 3, "Z") @ Vector((sx * math.cos(b), sy * math.sin(b), 0)))) for b in [2 * math.pi * i / 22 for i in range(22)]]
            bm.faces.new(q)
        st.prints.append(Y.D.obj("y_print", bm, mud))
    boot = [(0, -0.075, 0.050, 0.088, 0), (0, 0.085, 0.036, 0.046, 0)]
    claw = [(0, 0, 0.062, 0.070, 0)] + [q for an, L in ((-38, 0.50), (0, 0.60), (38, 0.48), (180, 0.27)) for q in ((math.sin(math.radians(an)) * L * 0.55, -math.cos(math.radians(an)) * L * 0.55, 0.044, L * 0.42, an), (math.sin(math.radians(an)) * (L + 0.12), -math.cos(math.radians(an)) * (L + 0.12), 0.016, 0.060, an))]
    for k in range(18):
        pr(boot, 20 + 5.4 * k, 4.25 + (0.10 if k % 2 else -0.10), 90 + 20 + 5.4 * k + (6 if k % 2 else -6))
    for k in range(7):
        pr(claw, 16 + 11.5 * k, 4.18 + (0.36 if k % 2 else -0.40), 90 + 16 + 11.5 * k, 0.95)
    # sparks from her chimney, the moon, soft sheets of mist, a few lamps to lend
    st.sparks = B.fireflies(26, random.Random(11))
    for o, s, _, _, _ in st.sparks:
        o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.42, 0.08, 1)
    mm, _ = Y.V.emit("moondisc", (0.86, 0.96, 0.92), 3.2)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type="NGON")
    st.disc = bpy.context.object
    st.disc.name = "y_moon"
    st.disc.data.materials.append(mm)
    st.disc.visible_shadow = st.disc.visible_diffuse = False
    st.discm = mm.node_tree.nodes["Principled BSDF"].inputs
    st.halo = HU.halo("y_halo", (0.55, 0.85, 0.80))
    st.halom = bpy.data.materials["y_halo"].node_tree.nodes
    st.warm = [HU.halo("y_warm%d" % k, (1.0, 0.45, 0.12)) for k in range(5)]
    st.veil = B.mistcards(random.Random(13))
    st.veils = [o for o in bpy.data.objects if o.name.startswith("b_mist")]
    st.pl = []
    for k in range(6):
        li = bpy.data.lights.new("lend%d" % k, "POINT")
        li.color, li.shadow_soft_size, li.energy = (1.0, 0.45, 0.14), 0.05, 0
        o = bpy.data.objects.new("lend%d" % k, li)
        o.visible_camera = False
        sc.collection.objects.link(o)
        st.pl.append(o)
    li = bpy.data.lights.new("fillr", "AREA")
    li.size, li.energy = 2.5, 0
    st.fill = bpy.data.objects.new("fillr", li)
    st.fill.visible_camera = st.fill.visible_glossy = False
    sc.collection.objects.link(st.fill)
    sc.view_settings.exposure = 0.6
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 3.2
    st.sc = sc
    return sc


NIGHT = dict(mist=(0.016, 0.034, 0.034), lo=(0.026, 0.056, 0.056), hi=(0.004, 0.012, 0.016), sun=(0.55, 0.62, -0.62), e=1.5, col=(0.58, 0.86, 0.88), ex=0.95)
DUSK = dict(mist=(0.105, 0.110, 0.095), lo=(0.250, 0.200, 0.140), hi=(0.030, 0.058, 0.066), sun=(0.80, 0.35, -0.42), e=1.6, col=(1.0, 0.74, 0.50), ex=0.75)
WHITE = dict(mist=(0.560, 0.600, 0.600), lo=(0.700, 0.730, 0.720), hi=(0.320, 0.400, 0.430), sun=(-0.35, 0.85, -0.42), e=2.6, col=(0.95, 0.98, 1.0), ex=0.25)
RED = dict(mist=(0.480, 0.085, 0.024), lo=(0.900, 0.190, 0.040), hi=(0.140, 0.026, 0.030), sun=(0.03, 0.99, -0.10), e=3.6, col=(1.0, 0.33, 0.10), ex=0.35)
BLACK = dict(mist=(0.006, 0.013, 0.015), lo=(0.012, 0.028, 0.032), hi=(0.002, 0.005, 0.008), sun=(-0.60, 0.62, -0.50), e=1.7, col=(0.50, 0.78, 0.90), ex=1.0)
MOOD = dict(hook=NIGHT, wood=DUSK, cold=DUSK, chimney=NIGHT, rwhite=WHITE, rred=RED, skulls=NIGHT, empty=NIGHT, back=NIGHT, claw=NIGHT, orb1=NIGHT, orb2=NIGHT, orb3=NIGHT, tracks=NIGHT, follow=NIGHT, turn=NIGHT,
            dw=WHITE, dr=RED, db=BLACK, way=BLACK, home=BLACK)


def blend(a, b, k):
    mix = lambda p, q: tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k    # noqa: E731
    return {n: mix(a[n], b[n]) for n in a}


def house(T, t, w):
    """Where her house is: P(u), steps u, how far it kneels, door, light in the windows, lean."""
    turn = lambda h0: (lambda u: (HX, HY, h0 + 34.0 * u))    # noqa: E731
    sway = (0.012 * math.sin(t * 1.3), 0.016 * math.sin(t * 0.9 + 1))
    g = 2.6
    if w == "hook":                                             # it hears you, and turns away
        u = 4.59 * ease(t, 0.55, T("turned+1.15"))
        return (lambda q: (HX, HY, -24.0 - 34.0 * q)), u, 0.0, 0.0, g, sway
    if w in ("orb1", "orb2", "orb3"):
        a = orbit(T, t, w)
        return (lambda u: (HX, HY, 180 + 34.0 * u)), a / 34.0, 0.0, 0.0, g, sway
    if w == "tracks":
        return (lambda u: (HX, HY, 180 + 34.0 * u)), 9.0, 0.0, 0.0, g, sway
    if w == "follow":                                           # off its place, and coming
        u0 = max(0.0, t - T("following-0.60"))
        u = 0.35 + 1.55 * u0 if t < T("got1") else 0.35 + 1.55 * (T("got1") - T("following-0.60"))
        u = min(u, 2.0)
        d = (0.655, -0.756)
        lean = ease(t, T("got1-0.35"), T("got1+0.95"))
        return (lambda q: (HX + 0.2 + d[0] * 0.95 * q, HY - 0.1 + d[1] * 0.95 * q, 41)), u, 0.42 * lean, ease(t, T("got1-0.10"), T("got1+0.75")), g + 2 * lean, (0.30 * lean, sway[1])
    if w == "claw":
        return turn(180), 0.42 * ease(t, T("back-0.10"), T("back+1.0")), 0.0, 0.0, g, (sway[0], sway[1] + 0.03 * math.sin(t * 21) * ease(t, T("back"), T("back+0.3")) * (1 - ease(t, T("back+0.5"), T("back+1.1"))))
    if w == "turn":
        u = 0.42 + (180 / 34.0 - 0.42) * ease(t, T("front-0.35"), T("b3_e+0.05"))
        k = ease(t, T("b3_e+0.15"), T("b3_e+1.55"))
        return (lambda q: (HX, HY, 180 - 34.0 * q)), u, k, ease(t, T("b3_e+1.35"), T("b3_e+2.10")), g + 1.0 * k, (0.05 * math.sin(math.pi * k), sway[1] * (1 - k))
    return turn(180), 0.0, 0.0, 0.0, g, sway


def orbit(T, t, w):
    """Degrees you have gone round, with jumps while the words say round and round."""
    a0, a1, q0, q1 = {"orb1": ("w1", "with-0.12", 0, 56), "orb2": ("with-0.12", "round-0.06", 118, 150), "orb3": ("round-0.06", "w2-0.15", 205, 292)}[w]
    return q0 + (q1 - q0) * (t - T(a0)) / (T(a1) - T(a0))


def animate(st, f):
    from mathutils import Matrix, Vector
    import bengal as B
    import birch as Y
    T, t = st.T, f["t"]
    w = shot(T, t)
    cam = f["cam"]
    cp = cam.translation
    tr, rot = Matrix.Translation, Matrix.Rotation
    flick = lambda k: 1 + 0.10 * math.sin(t * 9.1 + k * 2) * math.sin(t * 5.3 + 1 + k) + 0.05 * math.sin(t * 17.0 + 2 * k)    # noqa: E731
    room = w in ROOM
    # ---- the air
    M = MOOD.get(w, NIGHT)
    if w == "rblack":                                           # the last light goes with him
        M = blend(DUSK, BLACK, ease(t, T("black"), T("came+0.7")))
    Y.mist(M["mist"])
    st.sky((0, 0, 0) if room else M["lo"], (0, 0, 0) if room else M["hi"], 0.0 if room else 1.0)
    st.sun.rotation_euler = Vector(M["sun"]).to_track_quat("-Z", "Y").to_euler()
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = 0.0 if room else M["e"], M["col"], 0.03
    st.sc.view_settings.exposure = 0.75 if room else M["ex"]
    lamps, halos = [], []                                       # (place, watts, colour or None), (place, radius, strength)
    # ---- the disc: a pale sun, a red sun, the moon
    d, r, col, k = {"rwhite": ((0.10, -1, 0.17), 13, (1.0, 1.0, 0.98), 1.2), "dw": ((0.05, -1, 0.16), 15, (1.0, 1.0, 0.98), 1.3), "rred": ((-0.02, -1, 0.10), 34, (1.0, 0.30, 0.06), 3.0), "dr": ((-0.03, -1, 0.115), 40, (1.0, 0.30, 0.06), 3.0),
                    "empty": ((0.24, 1, 0.40), 21, (0.86, 0.97, 0.93), 2.4), "back": ((-0.36, 1, 0.66), 13, (0.86, 0.97, 0.93), 2.0), "turn": ((-0.36, 1, 0.66), 13, (0.86, 0.97, 0.93), 2.0), "hook": ((-0.55, 1, 0.75), 14, (0.86, 0.97, 0.93), 2.0)}.get(w, (None, 0, None, 0))
    if d:
        n = Vector(d).normalized()
        st.disc.matrix_world = tr(cp + n * 380) @ (-n).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(r, 4)
        st.discm["Emission Color"].default_value, st.discm["Emission Strength"].default_value = (*col, 1), k
        for q in st.halom:
            if q.type == "EMISSION":
                q.inputs["Color"].default_value = (*col, 1)
        st.halo(cp + n * 378, cp, r * 4.5, 0.40)
    else:
        st.disc.matrix_world = Y.FAR
        st.halo((0, -500, 0), cp, 1, 0)
    # ---- low sheets of mist across the view
    ys = {"rwhite": (-11, -13.5, -17, -8), "dw": (-11, -13.5, -17, -8), "rred": (-11, -14, -18, -24), "dr": (-11, -14, -18, -24), "rblack": (-18, -24, -30, -34), "db": (-15, -19, -25, -32), "wood": (-17, -12, -7, -2), "way": (-12, -16, -21, -27),
          "back": (12.5, 15, 18.5, 23), "turn": (12.5, 15, 18.5, 23), "hook": (13, 15.5, 19, 24), "chimney": (12.5, 15, 18.5, 23), "empty": (12.5, 15, 18.5, 23), "cold": (11, 13.5, 17, 22), "home": (11, 13.5, 17, 22)}.get(w)
    for k, (o, (q, v, kk, s0)) in enumerate(zip(st.veils, st.veil)):
        o.location = (MX if w in MINE else 0, ys[k], 0.0) if ys else (0, -500, 0)
        q.default_value[0], kk.default_value = t * v, s0 * (3.2 if w in ("rwhite", "dw") else 2.2 if w in ("rred", "dr", "wood", "cold") else 0.9)
        next(n for n in o.data.materials[0].node_tree.nodes if n.type == "EMISSION").inputs["Color"].default_value = (*[min(1, c * (1.3 if w in ("rwhite", "dw") else 2.4)) for c in M["mist"]], 1)
    # ---- her house
    if room or w in RIDE or w in MINE or w in ("wood", "way"):
        st.hut.pose()
    else:
        P, u, kn, door, glow, lean = house(T, t, w)
        x, y, h = P(u)
        F = Y.gait(P, u, spread=Y.HIP)
        a = math.radians(h)
        fw = 0.44 * kn                                          # kneeling, the feet are ahead of it
        bob = 0.030 * math.sin(4 * math.pi * u) if u else 0.0
        back = (-math.sin(a) * fw, math.cos(a) * fw)
        st.hut.pose(x + back[0], y + back[1], h, UP - 1.50 * kn + bob - 0.02 * abs(lean[0]) * 6 + 0.010 * math.sin(t * 1.7), lean, F, door, glow * flick(0), (30 + 60 * door) * flick(1))
        st.under = Vector((x, y, 1.62 - 1.1 * kn))
        lamps.append((st.under, 16 * flick(2) * (1 - 0.8 * kn), None))
        if door > 0.05 and w == "turn":                         # light falls out of the door
            lamps.append((Vector((x + math.sin(a) * 1.75, y - math.cos(a) * 1.75, 1.25)), 48 * door * flick(3), None))
        if door > 0.05 and w == "follow":
            lamps.append((st.hut.root.matrix_world @ Vector((0, -1.55, 0.75)), 60 * door * flick(3), None))
        for s in (-1, 1):
            q = st.hut.root.matrix_world @ Vector((s * 0.83, -1.42, 0.85))
            if (st.hut.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).dot(cp - q) > 0:
                halos.append((q, 0.75, 0.16))
        # sparks from the chimney
        top = st.hut.root.matrix_world @ st.hut.top
        for j, (o, s, _, ph, sp) in enumerate(st.sparks):
            v = (t * (0.42 + 0.20 * sp) + ph) % 1.0
            o.location = top + Vector((0.55 * v * math.sin(ph * 7 + 2.4 * v) + 0.25 * v, 0.35 * v * math.cos(ph * 5 + 2 * v), 2.6 * v ** 0.8))
            o.scale = (0.9 * (1 - 0.6 * v),) * 3
            s.default_value = 16 * (1 - v) ** 1.5
        halos.append((top + Vector((0, 0, 0.15)), 1.0, 0.20 * flick(4)))
        lamps.append((top + Vector((0, 0, 0.35)), 14 * flick(4), None))
    if room or w in RIDE or w in MINE or w in ("wood", "way"):
        for o, s, _, _, _ in st.sparks:
            o.location, s.default_value = (0, -500, 0), 0
    # ---- your house
    if w in MINE:
        rise = ease(t, T(UPS), T(UPS) + 1.35) if w == "home" else 0.0
        jolt = 0.05 * ease(t, T(UPS) - 0.35, T(UPS) - 0.25) * (1 - rise) if w == "home" else 0
        u = 4.7 * ease(t, T(UPS) + 0.80, T(UPS) + 3.55) if w == "home" else 0.0
        lit = ease(t, T(UPS) + 0.35, T(UPS) + 0.95) if w == "home" else 0.0    # and somebody lights the windows
        P = lambda q: (MX, MY, 34.0 * q)    # noqa: E731
        x, y, h = P(u)
        F = Y.gait(P, u)
        fw = 0.40 * (1 - rise)
        F = [(a, b - 0.40 * (1 - ease(u, 0.0, 0.3)), c, d_, e) for a, b, c, d_, e in F]
        shake = 0.012 * math.sin(t * 31) * math.sin(math.pi * rise)
        st.own.pose(x + shake, y - 0.40 * ease(rise, 0.0, 1.0) * 0 + fw * 0, h, 0.12 + jolt + 1.88 * rise + (0.03 * math.sin(4 * math.pi * u) if u else 0), (0.05 * math.sin(math.pi * rise) + 0.004, 0.03 * math.sin(2 * math.pi * rise)), F if rise > 0 or jolt else None,
                    0.16 if w == "cold" else 0.0, 2.4 * lit * flick(0), 26 * lit * flick(1))
    else:
        st.own.pose()
    # ---- the skulls
    n = len(st.tops)
    for k, (q, h) in enumerate(st.tops):
        gl = 1.0
        if w == "skulls":                                       # one after the other, just ahead of you
            u = (t - T("skull-0.35")) / 0.42
            order = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6}.get(k, 7)
            gl = ease(u - order, 0.0, 0.8)
        if k == n - 1 or room or w in RIDE or w in MINE or w in ("wood", "way"):
            st.sk.place(k)                                      # the post on the right of the gate has none
            continue
        hd = h + 7 * math.sin(k * 2.3)
        if w == "skulls":                                       # and each one turns to look at you
            hc = math.degrees(math.atan2(cp.x - q.x, -(cp.y - q.y)))
            hd += (hc - hd) * ease(u - order, 0.2, 1.6) * 0.88
        st.sk.place(k, tr(q + Vector((0, 0, 0.128))) @ rot(math.radians(hd), 4, "Z") @ rot(0.06 * math.sin(k * 1.7), 4, "Y") @ Matrix.Scale(1.06, 4), gl * flick(k))
        if w == "skulls" and k < 4 and gl > 0.02:
            lamps.append((q + Vector((0, 0, 0.128)) + rot(math.radians(hd), 3, "Z") @ Vector((0, -0.26, 0.05)), 0.45 * gl, None))
            halos.append((q + Vector((0, 0, 0.13)) + rot(math.radians(hd), 3, "Z") @ Vector((0, -0.10, 0.0)), 0.17, 0.10 * gl))
    if w in ("back", "turn", "empty"):                          # their light on the posts beside you
        for k in (0, n - 2):
            q, h = st.tops[k]
            lamps.append((q + Vector((0, 0, 0.13)) + rot(math.radians(h), 3, "Z") @ Vector((0, -0.22, 0)), 1.6 * flick(k), None))
            halos.append((q + Vector((0, 0, 0.13)), 0.34, 0.16))
    # ---- the fire you are given
    SK = None
    gl = 1.0
    if w in ("gives", "skull"):
        a = ease(t, T("d4-0.30"), T("comes-0.35"))
        q = Vector((X + 0.02, -0.30 - 0.12 * a, 1.36 + 0.06 * a)) if w == "gives" else Vector((X + 0.02, -0.44, 1.42))
        SK = tr(q + Vector((0, 0.004 * math.sin(t * 1.4), 0.004 * math.sin(t * 1.9)))) @ rot(0.03 * math.sin(t * 1.1), 4, "Y")
        gl = 0.0 if w == "gives" else ease(t, T("comes+0.35"), T("comes+0.85"))
    elif w in ("way", "home"):
        SK = cam @ tr((*((0.150, -0.300) if w == "home" else (0.120, -0.235)), -0.86)) @ tr((0, 0.006 * math.sin(t * 5.2) - (0.085 * ease(t, T(UPS) + 0.05, T(UPS) + 0.9) if w == "home" else 0), 0)) @ rot(math.radians(-90), 4, "X") @ rot(math.radians(180 + 62), 4, "Z") @ rot(0.05 * math.sin(t * 2.6), 4, "Y")
        if w == "home":
            gl = 1 - 0.55 * ease(t, T(UPS) - 0.5, T(UPS) + 0.2)
    if SK is None:
        st.sk.place(n)
        st.staff.matrix_world = Y.FAR
    else:
        st.sk.place(n, SK, gl * flick(7))
        st.staff.matrix_world = SK @ tr((0, 0.012, -0.050)) @ Matrix.Diagonal((1, 1, 0.43 if room else 1.0, 1))
        if gl > 0.01:
            q = SK @ Vector((0, -0.19, 0.0))
            lamps.append((q, (0.55 if w == "skull" else 5) * gl * flick(7), None))
            if w in ("way", "home"):                            # two beams fall on the path ahead
                lamps.append((SK @ Vector((0, -1.5, 0.35)), 85 * gl * flick(8), None))
                lamps.append((SK @ Vector((-0.3, -4.2, 0.9)), 170 * gl * flick(9), None))
            halos.append((SK @ Vector((0, -0.045, 0.004)), 0.20, (0.14 if w == "skull" else 0.30) * gl))
    # ---- tracks
    for o in st.prints:
        o.hide_render = o.hide_viewport = w not in ("tracks", "follow")
    # ---- the riders
    R = st.rider
    if w in RIDE:
        coat, cloak = {"w": ((0.72, 0.70, 0.66), (0.78, 0.77, 0.73)), "r": ((0.240, 0.040, 0.016), (0.420, 0.030, 0.018)), "b": ((0.010, 0.010, 0.012), (0.016, 0.017, 0.020))}[w[1]]
        R.dress(coat, cloak)
        if w == "rwhite":
            s = 1.45 * (t - T("a3-0.30"))
            R.pose(-3.3 + s, RY, 90, s, t, 0.0, look=-14 * ease(t, T("a3+1.4"), T("a3+2.6")), wind=0.16)
        elif w == "dw":
            s = 1.35 * (t - T("d2-0.30"))
            R.pose(-1.75 + s, RY, 90, s, t, 0.0, wind=0.18)
        elif w == "rred":
            s = 4.6 * (t - T("red-0.22"))
            R.pose(2.0 - s, RY, -90, s, t, 1.0, wind=0.85)
        elif w == "dr":
            s = 2.3 * (t - T("red2-0.42"))
            R.pose(2.6 - s, RY, -90, s, t, 1.0, wind=0.60)
        elif w == "rblack":
            s = 3.72 * (t - T("black-0.20"))
            R.pose(-0.72 + 0.35 * math.sin((s - 18) * 0.12), -22.6 + s, 180 - 2, s, t, 1.0, wind=0.55)
        else:
            R.pose(-0.25, RY - 1.2, 180 - 24, 0.12, t, 0.0, look=-20 + 14 * ease(t, T("black2"), T("night+0.4")), nod=6 * math.sin(t * 0.8), wind=0.10)
    else:
        R.pose()
        for q in R.band:
            for p in q.points:
                p.co = (0, -500, 0, 1)
    # ---- her room
    L = st.room
    for o in (L["stove"], L["cl"], L["key"], L["cool"]):
        o.data.energy = 0
    if room:
        L["stove"].data.energy = 34 * flick(1)
        L["cl"].data.energy = 5.5 * flick(3)
        L["key"].data.energy = {"hands": 7, "grab": 8, "gives": 9, "skull": 4}.get(w, 13)
        L["cool"].data.energy = {"window": 12}.get(w, 9)
        if w == "grab":
            lamps.append((cp + Vector((-0.25, 0.10, 0.25)), 2.6 * flick(5), None))
        if w == "hands":
            lamps.append((Vector((X - 0.95, -0.55, 1.45)), 5.0 * flick(5), None))
        L["night"].default_value = 0.35 + (1.1 * ease(t, T("outside-0.3"), T("outside+0.5")) if w == "window" else 0)
        for k, (o, s) in enumerate(L["fire"]):
            q = 0.75 + 0.45 * math.sin(t * (7 + 1.3 * k) + k * 2.1) * math.sin(t * 4.1 + k)
            o.scale, s.default_value = (0.9, 0.9, max(0.25, q)), 4.5 * flick(k)
            o.rotation_euler = (0, 0.14 * math.sin(t * 6 + k * 1.7), 0)
        o, s = L["candle"]
        o.scale, o.rotation_euler, s.default_value = (1, 1, flick(3)), (0.06 * math.sin(t * 3.1), 0.05 * math.sin(t * 4.3), 0), 8 * flick(3)
        halos.append((Vector(o.location) + Vector((0, 0, 0.02)), 0.17, 0.20 * flick(3)))
        # the mill and the two hands: they stop when you ask about them
        stop = T("w3_e+0.05")
        run = min(t, stop) if t < T("rw2") else t
        ang = 2 * math.pi * 0.55 * run
        if w in ("last", "grab") or w == "ask" and t >= T("w3") and t < T("rw2"):
            e = min(1.0, max(0.0, (t - stop + 0.5) / 0.5)) if t > stop - 0.5 else 0
            ang = 2 * math.pi * 0.55 * (stop - 0.5 + 0.5 * (e - e * e / 2)) if t > stop - 0.5 else ang
        L["mill"].rotation_euler = (0, 0, ang)
        c = Vector((X + Y.QX, Y.QY, 0))
        peg = c + Vector((0.135 * math.cos(ang), 0.135 * math.sin(ang), Y.TZ + 0.086 + 0.185))
        fd = Vector((0.98, 0.16, -0.16))                        # the right hand comes from the left, out of nothing
        fd = (fd + 0.20 * Vector((math.cos(ang), math.sin(ang), 0))).normalized()
        side = Vector((0, 0, 1))
        pl = fd.cross(side).normalized()                        # which way the palm looks
        X_, Z_ = side, fd
        Y_ = Z_.cross(X_).normalized()
        X_ = Y_.cross(Z_).normalized()
        G = Matrix((X_, Y_, Z_)).transposed().to_4x4()
        GR = tr(peg) @ G @ tr((0.0, 0.031 * 1.10, -0.092 * 1.10))
        cu, th = [0.80, 0.82, 0.84, 0.86], 0.85
        # the other one feeds it
        ph = (run * 0.36) % 1.0
        go = ease(ph, 0.02, 0.30) - ease(ph, 0.55, 0.85)        # 0 in the bowl, 1 over the stone
        a, b = Vector((X + Y.QX + 0.385, Y.QY + 0.06, Y.TZ + 0.120)), Vector((X + Y.QX + 0.010, Y.QY + 0.01, Y.TZ + 0.300))
        q = a.lerp(b, go) + Vector((0, 0, 0.085 * math.sin(math.pi * go)))
        fl = Vector((-0.50, 0.10, -0.86)).normalized()
        GL = B.grip(q - fl * 0.165, fl, Vector((-0.70, -0.30, 0.50)))
        cl = [0.42 + 0.10 * math.sin(t * 6 + k) * (go > 0.8) for k in range(4)]
        if w == "grab":                                         # let go, look round, and come
            e, g = ease(t, T("got2"), T("got2+0.45")), ease(t, T("got2+0.42"), T("got2+1.18"))
            tgt = cam.to_3x3()
            for i, (H_, G0) in enumerate(((st.hr, GR), (st.hl, GL))):
                s = (1, -1)[i]
                p0 = G0.translation
                p1 = c + Vector((0.20 * s + 0.10, -0.12, 1.30))
                p2 = cp + tgt @ Vector((0.085 * s, -0.115, -0.30))
                p = p0.lerp(p1, e).lerp(p2, g) + Vector((0, 0, 0.05 * math.sin(math.pi * g)))
                fdir = (Vector((0, 0, 1)) * (1 - 0.75 * g) + (cp - p).normalized() * (0.45 + 0.9 * g)).normalized()
                q0 = G0.to_quaternion()
                q1 = B.grip(p, fdir, (cp - p).normalized() + Vector((0, 0, -0.35))).to_quaternion()
                H_.place(tr(p) @ q0.slerp(q1, e).to_matrix().to_4x4())
                wv = [0.80 * (1 - e) + e * (0.16 + 0.15 * math.sin(t * 10 + 1.1 * k + 2 * i)) * (1 - 0.4 * g) for k in range(4)]
                H_.set([round(max(0, v), 3) for v in wv], round(0.8 * (1 - e) + 0.05, 3))
        else:
            st.hr.place(GR), st.hl.place(*([] if w in ("gives", "skull") else [GL]))
            st.hr.set(cu, th), st.hl.set([round(v, 3) for v in cl], 0.45)
        # Baba Yaga
        jaw = Y.talk(st.words, t) if w in ("speak", "poke", "last", "clever") else 0.0
        smile = {"she": 0.0, "speak": 0.18, "poke": 0.0, "window": 0.25, "clever": 0.55, "gives": 0.45, "skull": 0.45}.get(w, 0.12)
        nod, turn, tilt, lean, eyes, lids = 0.10, 0.0, 0.0, 0.10, (0.0, 0.0), 0.12
        if w == "she":                                          # she knew before you came in
            q = ease(t, T("waiting+0.15"), T("waiting+0.95"))
            nod, lids, eyes = 0.34 - 0.26 * q, 0.55 - 0.45 * q, (0.0, -0.20 + 0.28 * q)
        elif w == "speak":
            nod, turn, tilt = 0.07 + 0.03 * math.sin(t * 2.3), -0.10, 0.05
            eyes = (0.10, 0.02)
        elif w == "poke":
            q = ease(t, T("but5"), T("poking"))
            lean, nod, lids, eyes = 0.10 + 0.14 * q, 0.02 - 0.02 * q, 0.02, (0.0, 0.02)
        elif w == "ask":
            turn, eyes, nod = -0.06, (0.02, 0.0), 0.06
            if T("w3") <= t < T("rw2"):
                smile = 0.12 + 0.25 * ease(t, T("w3+0.5"), T("w4"))
        elif w == "last":
            q = ease(t, T("last"), T("w4_e+0.1"))
            smile, tilt, lean, nod, lids = 0.35 + 0.65 * q, 0.16 * q, 0.16 + 0.06 * q, 0.0, 0.0
        elif w == "window":
            q = ease(t, T("outside-0.25"), T("outside+0.35"))
            turn, eyes, nod = 0.36 * q, (0.42 * q, 0.02), 0.05
        elif w == "clever":
            nod = 0.05 + 0.10 * math.sin(math.pi * ease(t, T("d3-0.05"), T("d3+0.75")))
            lids = 0.18 + 0.82 * max(0.0, 1 - abs(t - T("d3_e+0.02")) / 0.14)
            tilt = -0.06
        blink = max([0.0] + [1 - abs(t - T(q)) / 0.10 for q in ("just+0.9", "b5+0.9", "poking+0.75", "q2+0.35", "d1+0.8", "d4+0.5")])
        lids = max(lids, min(1.0, blink) if w not in ("last",) else lids)
        tap = [0.0, 0.0]
        if w in ("poke", "ask", "speak"):
            tap = [0.018 * max(0, math.sin(t * 5.0)) ** 3, 0.0]
        hz = Y.TZ + 0.086
        hands = [Vector((X - 0.17, 0.36, hz + tap[0])), Vector((X + 0.40, 0.26, hz + tap[1]))]
        if w == "hands":                                        # hers are in her lap
            hands = [Vector((X - 0.05, 0.52, 0.62)), Vector((X + 0.30, 0.52, 0.62))]
        fg = [Vector((0.16, -0.98, -0.12)), Vector((-0.45, -0.88, -0.10))]
        off = ()
        if w == "gives":
            off = (0,)
            g = SK @ Vector((0, 0.012, -0.30))                  # her fist round the staff
            fd = Vector((0.40, -0.90, 0.10)).normalized()         # straight out of her sleeve, to you
            Z_, X_ = fd, Vector((0, 0, 1))
            Y_ = Z_.cross(X_).normalized()
            st.hy.place(tr(g) @ Matrix((X_, Y_, Z_)).transposed().to_4x4() @ tr((0, 0.031 * 1.34, -0.092 * 1.34)))
            st.hy.set([0.80, 0.82, 0.84, 0.86], 0.85)
        else:
            st.hy.place()
        if w == "skull":
            st.y.pose()
        else:
            st.y.pose(X + 0.12, 0.90, 0.50, 0, lean, nod, turn, tilt, hands=hands, palms=(Vector((0, 0, -1)),) * 2, fingers=fg, off=off)
        st.y.face(jaw, smile, lids, eyes)
    else:
        st.y.pose(), st.hr.place(), st.hl.place(), st.hy.place()
        L["night"].default_value = 0
    # ---- lamps, halos, a soft fill
    for k, o in enumerate(st.pl):
        if k < len(lamps):
            o.location, o.data.energy = lamps[k][0], lamps[k][1]
        else:
            o.location, o.data.energy = (0, -500, 0), 0
    for k, put in enumerate(st.warm):
        if k < len(halos):
            put(halos[k][0], cp, halos[k][1], halos[k][2])
        else:
            put((0, -500, 0), cp, 0.1, 0.0)
    st.fill.data.energy = 0
    F = {"hook": (34, (0.55, 0.85, 0.85), (-3.6, 3.6, 3.4), (0.62, 1.0, -0.12)), "follow": (26, (0.45, 0.80, 0.85), (4.6, 4.2, 3.2), (-0.8, 1.0, -0.2)), "claw": (16, (0.55, 0.85, 0.85), (-1.8, 6.4, 1.6), (0.7, 1.0, -0.4)), "home": (30, (0.45, 0.75, 0.85), (MX - 3.5, 0.5, 3.6), (0.5, 1.0, -0.35)), "cold": (30, (1.0, 0.75, 0.5), (MX - 3.5, 0.5, 3.0), (0.5, 1.0, -0.25)),
         "orb1": (30, (0.55, 0.85, 0.85), tuple(cp + Vector((0, 0, 1.6))), tuple(Vector((HX, HY, 1.9)) - cp)), "orb2": (44, (0.55, 0.85, 0.85), tuple(cp + Vector((0, 0, 1.6))), tuple(Vector((HX, HY, 1.9)) - cp)), "orb3": (44, (0.55, 0.85, 0.85), tuple(cp + Vector((0, 0, 1.6))), tuple(Vector((HX, HY, 1.9)) - cp)),
         "tracks": (22, (0.60, 0.88, 0.85), (5.2, 9.0, 1.9), (-0.8, 0.35, -0.9)), "back": (70, (0.55, 0.85, 0.85), (-3.6, 0.8, 4.2), (0.42, 1.0, -0.22)), "turn": (70, (0.55, 0.85, 0.85), (-3.6, 0.8, 4.2), (0.42, 1.0, -0.22)), "rblack": (60, (0.45, 0.72, 0.90), (1.6, -5.5, 2.6), (-0.5, -1.0, -0.2)), "db": (95, (0.45, 0.72, 0.90), (1.6, -5.8, 2.8), (-0.5, -1.0, -0.3)), "rred": (30, (1.0, 0.35, 0.15), (1.0, -4.0, 2.0), (-0.2, -1.0, -0.1)), "dr": (30, (1.0, 0.35, 0.15), (1.0, -4.0, 2.0), (-0.2, -1.0, -0.1))}.get(w)
    if F:
        st.fill.data.energy, st.fill.data.color = F[0], F[1]
        st.fill.matrix_world = tr(F[2]) @ Vector(F[3]).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    T, t = st.T, f["t"]
    w = shot(T, t)
    if w == "rblack":
        return max(1.2, 19.0 - 3.72 * (t - T("black-0.20")))
    if w == "follow":
        return 3.2
    return {"hook": 4.6, "wood": 9, "cold": 6.5, "chimney": 10, "rwhite": 5.4, "rred": 5.4, "dw": 5.6, "dr": 6.0, "db": 5.8, "skulls": 1.15, "empty": 1.6, "back": 7.5, "orb1": 4.2, "orb2": 4.2, "orb3": 4.2, "tracks": 2.4, "claw": 1.9, "turn": 7.0,
            "she": 2.2, "hands": 0.80, "speak": 1.35, "poke": 1.15, "ask": 1.75, "last": 1.05, "grab": 1.0, "window": 1.4, "clever": 1.25, "gives": 0.95, "skull": 0.62, "way": 1.1 if False else 6.0, "home": 7.5}[w]


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    legs = lambda h: [o for l in h.legs for o in mesh(l.th, l.sh, l.ft)]    # noqa: E731
    return {"hut": mesh(st.hut.root), "hutlegs": legs(st.hut), "own": mesh(st.own.root), "ownlegs": legs(st.own), "steed": [st.rider.h.ob] + st.rider.hoof, "rider": mesh(st.rider.root), "yaga": mesh(st.y.root), "yarms": [o for a in st.y.arms for o in mesh(a.u, a.f, a.h)],
            "ghr": mesh(st.hr.root), "ghl": mesh(st.hl.root), "yhand": mesh(st.hy.root), "mill": mesh(st.room["mill"]), "staff": [st.staff], "skull": [st.sk.s[-1][0]]}, \
        ("y_ground", "y_path", "y_litter", "y_grass", "y_fern", "y_print", "y_moon", "y_halo", "y_warm", "b_mist", "fly", "y_ember", "yr_flour", "yr_bowl", "yr_corn", "yr_flame", "yr_cflame", "y_rein", "y_bridle")


BACK = look((0.20, 0.35, EYE), (0.05, 9.0, 2.55), 27)
ASK = look((X + 0.10, -1.42, 1.52), (X - 0.08, 0.60, 1.24), 27)

EP = dict(
    slug="yaga", look="lacquer", build=build, animate=animate, focus=focus, movers=movers, black_from="end-0.22",
    black=[("got1+1.05", "rw1"), ("got2+1.12", "rw2")], mute=[("got1+1.30", "rw1"), ("got2+1.35", "rw2")],
    camera=[
        (0, *look((-1.95, 4.75, 0.55), (-0.10, 8.7, 2.15), 21)), ("turned", *look((-1.75, 4.25, 0.80), (0.0, 9.0, 2.45), 21)), ("a2-0.30", *look((-1.55, 3.75, 1.05), (0.03, 9.0, 2.50), 21)),
        ("a2-0.30", *look((0.0, -30.0, EYE), (0.3, -18.0, 1.85), 24, "cut")), ("fire-0.62", *look((0.05, -26.6, EYE), (0.2, -14.0, 1.80), 24)),
        ("fire-0.62", *look((MX - 1.6, 0.55, 1.15), (MX + 0.05, MY, 1.35), 27, "cut")), ("baba-0.52", *look((MX - 1.35, 1.15, 1.15), (MX + 0.05, MY, 1.35), 28)),
        ("baba-0.52", *look((1.9, -1.0, 1.35), (0.45, 9.2, 4.15), 32, "cut")), ("a3-0.30", *look((1.7, -0.4, 1.35), (0.45, 9.2, 4.35), 36)),
        ("a3-0.30", *look((0.25, -3.3, 1.05), (-0.9, RY, 1.75), 25, "cut")), ("red-0.22", *look((0.35, -3.6, 1.05), (1.0, RY, 1.75), 26)),
        ("red-0.22", *look((0.0, -3.9, 0.85), (0.35, RY, 1.75), 26, "cut")), ("black-0.20", *look((0.0, -3.9, 0.85), (-0.55, RY, 1.75), 26)),
        ("black-0.20", *look((0.62, -3.5, 1.10), (-0.25, -16.0, 1.75), 29, "cut")), ("came-0.3", *look((0.62, -3.5, 1.10), (-0.40, -12.0, 1.80), 27)), ("a5-0.35", *look((0.62, -3.5, 1.10), (-0.60, -9.0, 1.70), 26)),
        ("a5-0.35", *look((-0.62, 1.72, 1.60), (-1.42, 2.95, 1.66), 27, "cut")), ("except-0.30", *look((-1.45, 1.95, 1.63), (-2.60, 3.35, 1.68), 28)),
        ("except-0.30", *look((0.72, 1.30, 1.42), (1.10, 2.78, 1.80), 33, "cut")), ("b1-0.35", *look((0.80, 1.62, 1.48), (1.10, 2.78, 1.83), 37)),
        ("b1-0.35", *look((0.25, -0.65, EYE), (0.05, 9.0, 2.55), 26, "cut")), ("c1", *BACK), ("w1", *BACK),
        ("w1", *look(around(0, 4.35, EYE), (HX, HY, 2.10), 20, "cut")), *[(f"w1+{0.1 * k:.1f}", *look(around(56 * 0.1 * k / 1.36, 4.35, EYE), (HX, HY, 2.10), 20)) for k in range(1, 13)], ("with-0.12", *look(around(56, 4.35, EYE), (HX, HY, 2.10), 20)),
        ("with-0.12", *look(around(118, 4.35, EYE), (HX, HY, 2.10), 20, "cut")), ("with+0.17", *look(around(134, 4.35, EYE), (HX, HY, 2.10), 20)), ("round-0.06", *look(around(150, 4.35, EYE), (HX, HY, 2.10), 20)),
        ("round-0.06", *look(around(205, 4.35, EYE), (HX, HY, 2.10), 20, "cut")), *[(f"round+{0.12 * k - 0.06:.2f}", *look(around(205 + 87 * 0.12 * k / 1.74, 4.35, EYE), (HX, HY, 2.10), 20)) for k in range(1, 14)], ("w2-0.15", *look(around(292, 4.35, EYE), (HX, HY, 2.10), 20)),
        ("w2-0.15", *look(around(118, 4.25, 1.50), around(100, 4.25, 0.0), 26, "cut")), ("tracks+0.3", *look(around(116, 4.25, 1.42), around(94, 4.25, 0.0), 27)), ("following-0.60", *look(around(112, 4.25, 1.25), around(70, 4.25, 0.05), 28)),
        ("following-0.60", *look((3.55, 5.05, 1.40), (0.9, 8.3, 1.95), 21, "cut")), ("got1", *look((3.62, 4.97, 1.38), (1.2, 7.8, 2.15), 21)), ("rw1", *look((3.66, 4.92, 1.36), (1.4, 7.6, 1.95), 21)),
        ("rw1", "@c1", "cut"), ("b2-0.15", "@c1"), ("back-0.35", *look((0.12, 1.55, EYE), (0.05, 9.0, 2.55), 29)),
        ("back-0.35", *look((-0.95, 6.85, 0.42), (-0.52, 8.95, 0.42), 27, "cut")), ("front-0.35", *look((-0.90, 6.95, 0.46), (-0.52, 8.95, 0.62), 27)),
        ("front-0.35", *look((0.10, 1.35, EYE), (0.03, 9.0, 2.45), 25, "cut")), ("b3_e+0.2", *look((0.06, 2.05, EYE), (0.02, 9.0, 2.30), 25)), ("b4-0.45", *look((0.02, 4.15, 1.50), (0.0, 9.0, 1.45), 26)),
        ("b4-0.45", *look((X + 0.10, -1.80, 1.50), (X + 0.06, 0.70, 1.38), 25, "cut")), ("pair-0.45", *look((X + 0.10, -1.25, 1.50), (X + 0.09, 0.70, 1.46), 27)),
        ("pair-0.45", *look((X - 0.36, -0.86, 1.36), (X - 0.40, -0.12, 1.02), 28, "cut")), ("just-0.3", *look((X - 0.40, -0.84, 1.28), (X - 0.43, -0.12, 1.05), 28)), ("b5-0.35", *look((X - 0.46, -0.88, 1.20), (X - 0.47, -0.12, 1.09), 27)),
        ("b5-0.35", *look((X + 0.30, -0.78, 1.52), (X + 0.10, 0.62, 1.60), 32, "cut")), ("but5-0.20", *look((X + 0.27, -0.68, 1.53), (X + 0.10, 0.62, 1.62), 34)),
        ("but5-0.20", *look((X + 0.02, -0.55, 1.44), (X + 0.11, 0.62, 1.60), 36, "cut")), ("q2-0.30", *look((X + 0.04, -0.42, 1.46), (X + 0.11, 0.58, 1.58), 40)),
        ("q2-0.30", *look((X + 0.10, -1.52, 1.52), (X - 0.08, 0.60, 1.25), 26, "cut")), ("c2", *ASK), ("w4-0.30", *look((X + 0.10, -1.38, 1.52), (X - 0.08, 0.60, 1.25), 27)),
        ("w4-0.30", *look((X + 0.10, -0.45, 1.50), (X + 0.12, 0.62, 1.60), 38, "cut")), ("got2", *look((X + 0.10, -0.36, 1.51), (X + 0.13, 0.58, 1.59), 43)),
        ("got2", *look((X + 0.02, -1.15, 1.42), (X - 0.26, -0.10, 1.14), 25, "cut")), ("rw2", *look((X + 0.02, -1.18, 1.42), (X - 0.24, -0.10, 1.18), 25)),
        ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"), ("outside-0.40", *look((X + 0.12, -1.18, 1.52), (X + 0.02, 0.60, 1.35), 29)),
        ("outside-0.40", *look((X - 0.30, -0.62, 1.54), (X + 0.16, 0.66, 1.60), 32, "cut")), ("d2-0.30", *look((X - 0.32, -0.55, 1.54), (X + 0.22, 0.66, 1.60), 33)),
        ("d2-0.30", *look((0.10, -3.3, 0.55), (-0.45, RY, 1.75), 27, "cut")), ("red2-0.42", *look((0.10, -3.3, 0.55), (0.55, RY, 1.75), 28)),
        ("red2-0.42", *look((0.0, -3.1, 0.50), (0.25, RY, 1.85), 26, "cut")), ("black2-0.62", *look((0.0, -3.1, 0.50), (-0.55, RY, 1.85), 27)),
        ("black2-0.62", *look((0.55, -4.35, 0.78), (-0.15, RY - 1.2, 1.75), 26, "cut")), ("d3-0.35", *look((0.50, -4.75, 0.82), (-0.15, RY - 1.2, 1.80), 29)),
        ("d3-0.35", *look((X + 0.22, -0.62, 1.54), (X + 0.11, 0.62, 1.60), 33, "cut")), ("d4-0.30", *look((X + 0.20, -0.52, 1.54), (X + 0.11, 0.62, 1.61), 35)),
        ("d4-0.30", *look((X + 0.06, -1.32, 1.46), (X + 0.03, -0.30, 1.38), 29, "cut")), ("comes-0.30", *look((X + 0.05, -1.25, 1.46), (X + 0.02, -0.40, 1.40), 31)),
        ("comes-0.30", *look((X - 0.10, -1.00, 1.42), (X + 0.02, -0.42, 1.415), 37, "cut")), ("thank-0.1", *look((X - 0.06, -0.96, 1.42), (X + 0.02, -0.42, 1.415), 40)), ("thank+0.22", *look((X - 0.06, -0.96, 1.42), (X + 0.02, -0.42, 1.350), 40)), ("thank+0.55", *look((X - 0.05, -0.95, 1.42), (X + 0.02, -0.42, 1.420), 41)), ("d5-0.35", *look((X - 0.05, -0.94, 1.42), (X + 0.02, -0.42, 1.418), 41)),
        ("d5-0.35", *look((0.2, -3.0, EYE), (0.0, -16.0, 1.30), 24, "cut")), ("d6-0.40", *look((0.1, -6.6, EYE), (0.0, -20.0, 1.35), 24)),
        ("d6-0.40", *look((MX - 0.10, -3.4, EYE), (MX + 0.05, MY, 1.75), 27, "cut")), ("right+0.6", *look((MX - 0.10, -1.35, EYE), (MX + 0.05, MY, 1.85), 27)), (UPS + "+0.2", *look((MX - 0.10, -1.25, EYE), (MX + 0.05, MY, 1.95), 27)), (UPS + "+1.6", *look((MX - 0.10, -1.40, EYE), (MX + 0.05, MY, 2.55), 26)), ("end", *look((MX - 0.10, -1.55, EYE), (MX + 0.05, MY, 2.60), 26)),
    ],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="WALK AROUND IT", b="SAY THE RHYME", wrong="a", rewind="rw1", again="b2-0.15"),
             dict(id="c2", title="WHAT DO YOU ASK?", a="ABOUT THE HANDS", b="ABOUT THE RIDERS", wrong="a", rewind="rw2", again="d1-0.15")],
    mix=[
        # tonight: it hears you, and turns its back
        ("hollow_night", 0, "a2-0.30", 0.42, dict(fade=0.4, fadein=0.05)), ("hut_turn", 0.35, "a2-0.35", 0.95, dict(loop=False, fadein=0.03)), ("claw_step", 0.72, "turned+0.4", 0.75, dict(loop=False, fadein=0.003)), ("claw_step", "turned-0.55", "a2-0.35", 0.62, dict(loop=False, fadein=0.003, rate=1.08)),
        ("claw_step", "turned+0.55", "a2-0.30", 0.55, dict(loop=False, fadein=0.003, rate=0.94)),
        ("walk_leaves", "a2-0.30", "fire-0.62", 0.55, dict(fade=0.15)), ("hollow_night", "a2-0.30", "a3-0.30", 0.28, dict(fade=0.4, start=2.0)), ("lamp_out", "fire-0.10", "baba-0.55", 0.40, dict(loop=False, fadein=0.02)),
        ("hearth", "baba-0.52", "a3-0.30", 0.22, dict(fade=0.2)),
        # three riders
        ("dawn", "a3-0.30", "red-0.22", 0.30, dict(fade=0.12, fadein=0.12)), ("hooves_slow", "a3-0.30", "red-0.22", 0.60, dict(fade=0.10)), ("horse_breath", "three-0.2", "red-0.25", 0.34, dict(loop=False, fadein=0.05)),
        ("hooves_run", "red-0.22", "black-0.20", 0.75, dict(fade=0.06, fadein=0.02, start=1.0)), ("hooves_run", "black-0.20", "a5-0.35", 0.62, dict(fade=0.20, fadein=1.8)), ("curtain_wind", "came-0.3", "a5-0.3", 0.45, dict(loop=False, fadein=0.4)),
        # the fence
        ("hollow_night", "a5-0.35", "w1", 0.40, dict(fade=0.4)), ("candle_flare", "skull+0.02", "skull+1.0", 0.45, dict(loop=False, fadein=0.003)), ("candle_flare", "skull+0.46", "skull+1.5", 0.50, dict(loop=False, fadein=0.003, rate=0.93)), ("candle_flare", "skull+0.88", "skull+2.0", 0.55, dict(loop=False, fadein=0.003, rate=0.87)),
        ("breath_in", "except+0.55", "b1-0.3", 0.40, dict(loop=False, fadein=0.05)), ("hut_turn", "q1+0.9", "c1", 0.30, dict(loop=False, fadein=0.3, start=1.5)),
        # round and round
        ("walk_leaves", "w1", "w2-0.15", 0.60, dict(fade=0.08, start=1.0)), ("hut_turn", "w1+0.05", "w2-0.15", 0.70, dict(loop=False, fadein=0.05)), *[("claw_step", f"w1+{0.45 + 0.88 * k:.2f}", f"w1+{1.4 + 0.88 * k:.2f}", 0.50, dict(loop=False, fadein=0.003, rate=1 + 0.05 * (k % 3))) for k in range(4)],
        ("hollow_night", "w2-0.15", "got1", 0.30, dict(fade=0.1, start=3.0)), ("claw_step", "following-0.55", "following+0.6", 0.85, dict(loop=False, fadein=0.003)), ("claw_step", "following+0.10", "got1+0.3", 1.0, dict(loop=False, fadein=0.003, rate=0.94)), ("claw_step", "following+0.75", "got1+0.9", 1.15, dict(loop=False, fadein=0.003, rate=0.88)),
        ("hut_turn", "following+0.2", "rw1", 0.80, dict(loop=False, fadein=0.05, start=0.8)), ("latch_door", "got1-0.15", "rw1", 0.80, dict(loop=False, fadein=0.01)), ("wolf_growl", "got1+0.05", "rw1", 0.50, dict(loop=False, fadein=0.02, rate=0.75)),
        # the rhyme
        ("hollow_night", "b2-0.15", "b4-0.45", 0.36, dict(fade=0.3, start=1.0)), ("claw_step", "back+0.05", "front-0.4", 0.80, dict(loop=False, fadein=0.003)), ("hut_turn", "back+0.2", "front-0.3", 0.55, dict(loop=False, fadein=0.1)),
        ("hut_turn", "front-0.35", "b3_e+0.4", 1.0, dict(loop=False, fadein=0.05)), *[("claw_step", f"front+{0.05 + 0.62 * k:.2f}", f"front+{1.0 + 0.62 * k:.2f}", 0.62, dict(loop=False, fadein=0.003, rate=1 + 0.06 * (k % 2))) for k in range(5)],
        ("hut_turn", "b3_e+0.15", "b4-0.45", 0.75, dict(loop=False, fadein=0.05, start=2.0)), ("claw_step", "b3_e+1.25", "b4-0.4", 0.80, dict(loop=False, fadein=0.003, rate=0.80)), ("latch_door", "b3_e+1.30", "b4-0.1", 0.75, dict(loop=False, fadein=0.01)),
        # her room
        ("stove_fire", "b4-0.45", "got2", 0.42, dict(fade=0.1, fadein=0.15)), ("quern", "b4-0.45", "w3_e+0.05", 0.34, dict(fade=0.35, fadein=0.3)), ("quern", "pair-0.45", "b5-0.35", 0.45, dict(fade=0.2, fadein=0.05, start=2.0)),
        ("bones_rattle", "just+0.35", "b5-0.3", 0.22, dict(loop=False, fadein=0.05)), ("breath_in", "q2-0.25", "q2+1.0", 0.35, dict(loop=False, fadein=0.05)),
        ("bones_rattle", "got2+0.05", "got2+0.6", 0.55, dict(loop=False, fadein=0.01)), ("cloth_tilt", "got2+0.42", "rw2", 0.85, dict(loop=False, fadein=0.01)),
        ("stove_fire", "d1-0.15", "d2-0.30", 0.42, dict(fade=0.1)), ("quern", "d1-0.15", "d2-0.30", 0.30, dict(fade=0.15)), ("curtain_wind", "outside-0.35", "d2-0.3", 0.42, dict(loop=False, fadein=0.05)),
        ("dawn", "d2-0.30", "red2-0.42", 0.36, dict(fade=0.10, fadein=0.10)), ("hooves_slow", "d2-0.30", "red2-0.42", 0.62, dict(fade=0.08, start=1.0)), ("hooves_run", "red2-0.42", "black2-0.62", 0.75, dict(fade=0.06, fadein=0.02, start=1.1)),
        ("hollow_night", "black2-0.62", "d3-0.35", 0.42, dict(fade=0.10, fadein=0.10)), ("horse_breath", "black2+0.35", "d3-0.35", 0.62, dict(loop=False, fadein=0.03)),
        ("stove_fire", "d3-0.35", "d5-0.35", 0.42, dict(fade=0.1)), ("quern", "d3-0.35", "d4-0.30", 0.26, dict(fade=0.4)), ("cloth_tilt", "d4-0.25", "gives+0.9", 0.45, dict(loop=False, fadein=0.03)), ("candle_flare", "comes+0.33", "thank+0.6", 0.95, dict(loop=False, fadein=0.003, rate=0.85)),
        # home
        ("walk_leaves", "d5-0.35", "d6-0.40", 0.62, dict(fade=0.12)), ("hollow_night", "d5-0.35", "right+0.9", 0.36, dict(fade=0.9, start=1.5)), ("walk_leaves", "d6-0.40", "right-0.1", 0.48, dict(fade=0.5, start=2.0)),
        ("bed_creak", UPS + "-0.42", UPS + "+0.35", 0.70, dict(loop=False, fadein=0.01)), ("hut_turn", UPS + "-0.02", "end-0.22", 1.15, dict(loop=False, fadein=0.05)), ("claw_step", UPS + "+0.75", "end-0.2", 0.95, dict(loop=False, fadein=0.003)), ("claw_step", UPS + "+1.55", "end-0.2", 0.90, dict(loop=False, fadein=0.003, rate=0.93)), ("claw_step", UPS + "+2.40", "end-0.2", 0.85, dict(loop=False, fadein=0.003, rate=1.05)),
    ],
    sound=dict(drone=[(0, 0.9), ("a2", 0.3), ("fire", 0.45), ("baba", 0.9), ("a3", 0.25), ("red", 0.8), ("black", 1.1), ("a5", 0.6), ("except", 1.0), ("b1", 0.4), ("c1", 0.9), ("w1", 0.6), ("tracks", 1.0), ("following", 1.5), ("got1", 1.8), ("rw1", 0.1), ("b2", 0.3), ("front", 0.9), ("b3", 0.7), ("b4", 0.5), ("just", 0.9), ("b5", 0.5),
                      ("but5", 0.9), ("q2", 0.4), ("c2", 0.9), ("w3", 0.4), ("w4", 1.2), ("got2", 1.7), ("rw2", 0.1), ("d1", 0.3), ("outside", 0.5), ("d2", 0.2), ("red2", 0.7), ("black2", 1.0), ("d3", 0.3), ("d4", 0.2), ("d5", 0.3), ("d6", 0.3), ("right", 0.15), (UPS, 0.6), (UPS + "+0.6", 1.6), ("end", 1.2)],
               booms=[("baba-0.05", 0.35), ("black+0.05", 0.40), ("except+0.05", 0.40), ("following+0.78", 0.55), ("just+0.05", 0.35), ("last+0.05", 0.30), ("black2+0.05", 0.35), (UPS + "+0.05", 0.60)], heart=[("c1", "c1_e"), ("c2", "c2_e"), ("right", UPS + "-0.5")], sting=[("got1+0.02", 0.08), ("got2+0.02", 0.08)]),
    say=[
        dict(id="a1", text="This house has legs. And it just turned its back on you.", post=0.65, marks={"legs": "legs", "turned": "turned"}),
        dict(id="a2", text="You're deep in the woods of old Russia. Your fire at home went out, and only Baba Yaga can give you a new one.", post=0.6, marks={"fire": "fire", "baba": "baba"}),
        dict(id="a3", text="On the way here, three riders passed you.", post=0.15, marks={"three": "three"}),
        dict(id="a4", text="One white. One red. One black. And behind the black one... came the night.", post=0.8, marks={"white": "white", "red": "red", "black": "black", "came": "came"}),
        dict(id="a5", text="There's a skull on every post of her fence. Except one.", post=0.9, marks={"skull": "skull", "except": "except"}),
        dict(id="b1", text="And there's no door on this side.", post=0.3, marks={"door": "door"}),
        dict(id="q1", text="Your grandmother taught you a rhyme for this. It always sounded so silly.", post=0.15, marks={"rhyme": "rhyme", "silly": "silly"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You walk around it. It turns with you. Round and round.", post=0.45, marks={"with": "with", "round": "round"}),
        dict(id="w2", text="Then you see the tracks. It isn't turning. It's following you.", post=0.1, marks={"tracks": "tracks", "following": "following"}),
        dict(id="got1", hold=2.0),
        dict(id="rw1", hold=1.7),
        dict(id="b2", text="Little house, little house. Turn your back to the trees... and your front to me.", pre=1.7, post=0.45, marks={"back": "back", "front": "front"}),
        dict(id="b3", text="And it does.", post=2.6),
        dict(id="b4", text="She's waiting inside. And at her table, a pair of hands is grinding the flour. Just... the hands.", post=0.8, marks={"waiting": "waiting", "pair": "pair", "just": "just"}),
        dict(id="b5", text="You get one question. But I don't like people poking around in my house.", voice="yaga", post=0.6, marks={"one": "one", "but5": "but", "poking": "poking"}),
        dict(id="q2", text="What do you ask her?", post=0.1),
        dict(id="c2", hold=6.0),
        dict(id="w3", text="Whose hands are those?", post=0.7),
        dict(id="w4", text="The last guest who asked me that.", voice="yaga", post=0.1, marks={"last": "last"}),
        dict(id="got2", hold=2.0),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you ask about the riders. The ones you saw outside.", pre=1.7, post=0.6, marks={"riders": "riders", "outside": "outside"}),
        dict(id="d2", text="The white one is my morning. The red one is my sun. And the black one... is my night.", voice="yaga", post=0.7, marks={"morning": "morning", "red2": "red", "sun": "sun", "black2": "black", "night": "night"}),
        dict(id="d3", text="Clever. You only asked about what's outside.", voice="yaga", post=0.7),
        dict(id="d4", text="So she gives you your fire. It comes in a skull. You say thank you.", post=0.7, marks={"gives": "gives", "comes": "comes", "thank": "thank"}),
        dict(id="d5", text="It lights your way, all the way home.", post=0.7, marks={"home": "home"}),
        dict(id="d6", text="And there's your house. Right where you left it.", post=4.6, marks={"house": "house", "right": "right"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

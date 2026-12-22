"""Nightmare Minutes EP18, told: The Ladle (funayurei). No blood, nobody is hurt on screen.
Japanese sea folklore: the drowned come up round a boat on a foggy night and ask for a ladle. With a good one they fill the boat; so fishermen
carried one without a bottom. The grandfather, the one that looks through the hole and the new bottom are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

import math  # noqa: E402
import os  # noqa: E402
import random  # noqa: E402

SEAT = 0.62
OX = 60.0                                 # the other boat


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


# (from, until, name of the shot, light)
SHOTS = (("0", "a2-0.20", "hook", "night"), ("a2-0.20", "a3-0.35", "cut", "night"), ("a3-0.35", "bailing-0.70", "sea", "clear"), ("bailing-0.70", "couldnt-0.75", "bail", "clear"), ("couldnt-0.75", "a4-0.30", "drop", "clear"),
         ("a4-0.30", "climbed-0.65", "fog", "fog"), ("climbed-0.65", "asked-0.35", "hold", "night"), ("asked-0.35", "b1-0.45", "asked", "night"), ("b1-0.45", "b2-0.30", "fill", "night"),
         ("b2-0.30", "all-0.15", "gave", "night"), ("all-0.15", "poured+1.75", "scoop", "night"), ("poured+1.75", "not-0.35", "around", "night"), ("not-0.35", "b3-0.40", "dry", "night"),
         ("b3-0.40", "up-0.30", "stop", "night"), ("up-0.30", "looked-0.30", "raise", "night"), ("looked-0.30", "c1-0.45", "hole", "night"), ("c1-0.45", "c2-0.35", "dawn", "dawn"),
         ("c2-0.35", "hanging-0.30", "again", "clear"), ("hanging-0.30", "c3-0.35", "peg", "clear"), ("c3-0.35", "v2-0.30", "bottom", "clear"), ("v2-0.30", "end+9", "last", "fog"))
# low sky, high sky, strength, mist, moon, its colour, exposure, how thick the sheets of mist are
LIGHT = dict(night=((0.034, 0.066, 0.080), (0.007, 0.016, 0.028), 1.0, (0.022, 0.044, 0.054), 0.60, (0.50, 0.75, 1.0), 0.60, 0.8),
             fog=((0.044, 0.082, 0.096), (0.012, 0.026, 0.038), 1.0, (0.032, 0.060, 0.070), 0.70, (0.50, 0.75, 1.0), 0.60, 1.2),
             clear=((0.030, 0.058, 0.086), (0.006, 0.012, 0.030), 1.0, (0.017, 0.034, 0.050), 1.00, (0.50, 0.70, 1.0), 0.60, 0.3),
             dawn=((1.00, 0.66, 0.50), (0.34, 0.44, 0.60), 0.75, (0.68, 0.52, 0.46), 2.6, (1.0, 0.70, 0.48), 0.00, 0.5))
SUN_WAY = (-0.20, -0.97, -0.125)
FIRES = ((-1.9, -2.7, 0.42, 1.0), (2.3, -1.7, 0.50, 1.1), (-2.7, 0.4, 0.46, 1.0), (1.8, 1.7, 0.40, 0.9), (-1.5, 3.2, 0.55, 1.1), (3.7, 0.3, 0.60, 1.2), (0.7, 4.3, 0.50, 1.0), (-4.3, -1.3, 0.62, 1.2),
         (1.2, -4.2, 0.36, 0.9), (-3.6, 3.0, 0.52, 1.1), (4.6, 3.3, 0.60, 1.2), (-0.9, -5.3, 0.40, 1.0))
HEADS = ((-1.28, -1.25), (-1.42, -0.35), (-1.24, 0.62), (1.22, -1.05), (1.46, -0.22), (1.26, 0.66), (-1.75, -2.05), (1.70, 1.55), (-1.60, 1.60), (1.85, -1.95), (0.50, 3.45))
GRIPS = ((-1, -1.66), (-1, -1.24), (-1, -0.91), (-1, -0.60), (-1, -0.17), (-1, 0.30), (-1, 0.98), (1, -1.66), (1, -1.16), (1, -0.74), (1, 0.02), (1, 0.33), (1, 1.05), (1, 1.42), (-1, 1.36), (-1, -1.08), (-1, -0.75), (-1, 0.10), (1, -0.96), (1, 0.19))


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import umi as U
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 500
    st.cam_o.data.dof.use_dof = True
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = U.mats()
    st.wave = U.sea(m)
    st.boat, st.other = U.Boat("boat", m, sc), U.Boat("other", m, sc)
    st.lamp = U.Light(sc)
    st.man = U.Fisher(m)
    st.good, st.cut, st.new = U.Ladle(m, "good", "lg"), U.Ladle(m, "cut", "lc"), U.Ladle(m, "new", "ln")
    st.plug = U.plug(m)
    st.pour, st.pour2, st.drops = U.Pour(m, "pour", 1), U.Pour(m, "pour2", 2), U.Drops(m, "drops", 16)
    st.fires = U.Fires(m, len(FIRES), sc)
    st.faces, st.body = U.Faces(m, len(HEADS)), U.Body(m)
    st.grips = U.Grips(m, [(("grip", "grip2")[i % 2], s) for i, (s, _) in enumerate(GRIPS)])
    st.live = [U.B.Hand(f"live{k}", m["pale"], m["palen"], s=s, size=1.04, long=1.16, thin=0.84, knob=0.16, arm=1.25) for k, s in enumerate((-1, 1))]
    st.rod = U.rod(m)
    st.mist = U.W.Mist(random.Random(2), [(0.0, 7.5, 9, 1.9, 0.055), (-4.5, 3.0, 7, 1.4, 0.045), (5.0, 4.0, 7, 1.5, 0.045), (2.5, -6.0, 6, 1.0, 0.030), (-5.0, -4.0, 7, 1.2, 0.040), (0.0, 14.0, 14, 2.6, 0.060), (OX, 6.5, 9, 1.8, 0.055), (OX - 5, 1.0, 7, 1.3, 0.040), (7.5, -2.0, 7, 1.5, 0.045)])
    st.halo = U.HU.halo("f_sunglow", (1.0, 0.52, 0.26))         # the sun that comes up, far away
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type="NGON")
    st.disc = bpy.context.object
    st.disc.name = "f_sun"
    st.disc.data.materials.append(U.V.emit("f_sun", (1.0, 0.62, 0.36), 3.2)[0])
    st.disc.visible_shadow = st.disc.visible_diffuse = st.disc.visible_glossy = False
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
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    st.said = BI.words("ladle", ("v1", "v2"))
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def sway(t):
    """How the boat lies on the water."""
    from mathutils import Matrix
    return Matrix.Translation((0, 0, 0.014 * math.sin(1.05 * t))) @ Matrix.Rotation(0.022 * math.sin(0.83 * t + 0.6), 4, "Y") @ Matrix.Rotation(0.009 * math.sin(0.66 * t), 4, "X")


def sit(st, Bm, hands=(None, None), lean=0.02, nod=0.0, turn=0.0, tilt=0.0, twist=0.0, hint=(0.80, 0.35, -0.45), fingers=((0.42, 0.45, 0.48, 0.50), (0.42, 0.45, 0.48, 0.50)), dy=0.0, dx=0.0):
    """Grandfather on his beam. hands: boat-space matrices, None rests on the knee, or ("rod", u) holds something he already holds."""
    import umi as U
    from mathutils import Matrix, Vector as V3
    g = st.man
    M = Bm @ Matrix.Translation((dx, SEAT + 0.045 + dy, U.FLOOR))
    kw = dict(drop=0.262, lean=lean, feet=((-0.125, -0.395, 0, 0), (0.120, -0.360, 0, 0)), knees=(0.22, 0.22), nod=nod, turn=turn, tilt=tilt, twist=twist, hint=hint)
    g.pose(M, **kw)
    out, R3 = [], Bm.to_3x3()
    for i, h in enumerate(hands):
        s = (-1, 1)[i]
        if h is None:
            kn = g.leg[i][1].matrix_world.translation
            h = U.B.grip(kn + R3 @ V3((s * 0.006, 0.095, 0.112)), R3 @ V3((-s * 0.12, -0.86, -0.36)), R3 @ V3((0, 0.35, -0.92)))
        else:
            h = Bm @ h
            if os.environ.get("REACH"):
                d = (h.translation - g.shoulder(g.T, i)).length - 2 * g.A * g.k
                if d > 0.004:
                    print(f"REACH arm {i} is {d * 100:.1f} cm too short")
        out.append(h)
        g.hands[i].set(fingers[i], 0.25)
    g.pose(M, hands=out, **kw)
    return M


def holds(st, i, at, along, up=(0, 0, 1), side=1):
    """His fist i round a handle (boat space)."""
    import umi as U
    return U.fist(at, along, up, side, 0.94 * st.man.k)


FIST = (0.93, 0.95, 0.95, 0.93)


def animate(st, f):
    import birch as BI
    import umi as U
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    R3 = f["cam"].to_3x3()
    # ---- light and water
    lo, hi, k, mi, se, scol, ex, thick = LIGHT[lk]
    if w == "fog":                                              # it comes down while we look
        q = ease(t, t0, T("fog+1.2"))
        a = LIGHT["clear"]
        mix = lambda x, y: tuple(p + (r - p) * q for p, r in zip(x, y))    # noqa: E731
        lo, hi, mi, thick = mix(a[0], lo), mix(a[1], hi), mix(a[3], mi), a[7] + (1.8 - a[7]) * q
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.05
    st.sun.matrix_world = V3((0.35, 0.75, -0.55) if lk != "dawn" else SUN_WAY).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sun.data.specular_factor = 0.005 if lk == "dawn" else 1.0
    q = cam - V3(SUN_WAY).normalized() * 200
    st.halo(q, cam, 46, 0.55 if lk == "dawn" else 0.0)
    st.disc.hide_render = st.disc.hide_viewport = lk != "dawn"
    st.disc.matrix_world = tr(q) @ (cam - q).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(4.4, 4)
    st.sc.view_settings.exposure = ex
    st.wave(t * (0.6 if lk == "dawn" else 1.0))
    st.mist.set(t, cam, tuple(min(1.0, a * 1.5) for a in mi) if lk != "dawn" else (1.0, 0.80, 0.68), thick * (10 if lk != "dawn" else 2.2))
    for a in st.area:
        a.data.energy = 0
    for q in (st.good, st.cut, st.new):
        q.place(), q.fill(None)
    st.plug.matrix_world = U.FAR
    st.pour.set(), st.pour2.set(), st.drops.set(), st.body.hide(), st.lamp.set(), st.other.set()
    for h in st.live:
        h.place()
    st.rod.matrix_world = U.FAR
    for q in range(len(GRIPS)):
        st.grips.put(q)
    for q in range(len(HEADS)):
        st.faces.put(q)
    st.faces.mouth(BI.talk(st.said, t))
    Bm = sway(t)
    st.boat.set(Bm)
    TIP = U.TIP
    lamp = lambda on=1.0, M=Bm: st.lamp.set(M @ tr(TIP), on, t, (0.05 * S(1.3 * t), 0.06 * S(1.05 * t + 1)))    # noqa: E731
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    man = st.man
    night = lk in ("night", "fog")
    fires = lambda on=1.0, near=None, power=9.0, dx=0.0: st.fires.set([(x + dx, y, z, s, on if not callable(on) else on(i)) for i, (x, y, z, s) in enumerate(FIRES)], t, cam, power, near)    # noqa: E731

    def toward(x, y, tx, ty):
        return math.atan2(tx - x, -(ty - y))

    def crowd(up=0.030, only=None, nod=-0.10, to=None, rise=None):
        """The heads round the boat, their eyes a little above the water."""
        for i, (x, y) in enumerate(HEADS):
            if only and i not in only:
                continue
            z = up + 0.018 * S(1.1 * t + i * 1.7) + 0.012 * S(i * 2.3)
            if rise:
                z = z - 0.36 * (1 - rise(i))
            a, b = to if to else (0.0, SEAT)
            st.faces.put(i, x + 0.02 * S(0.8 * t + i), y, z, toward(x, y, a, b), nod, 0.10 * S(i * 1.3 + 0.5 * t))

    def rails(only=None, came=None):
        """Hands on the rail."""
        for i, (s, y) in enumerate(GRIPS):
            if only and i not in only:
                continue
            q = came(i) if came else 1.0
            if q > 0.01:
                st.grips.put(i, Bm @ U.hook(s, y + 0.006 * S(0.9 * t + i), 0.20 * S(y * 2.6 + 0.8 * s), 0.24 * (1 - q) - 0.004 * S(1.7 * t + 2 * i)))
    if w not in ("fill", "dawn", "peg"):
        lamp()
    man.look(lids=blink("a3+1.2", "asked+0.5", "gave+0.3", "stopped+0.9", "looked+0.6"))
    # ---- shot by shot
    if w == "hook":
        fires(1.0, (-1.9, -2.7, 0.4))
        for i, (x, y, z) in enumerate(((-1.30, 0.30, 0.10), (-1.46, -0.20, 0.08), (-1.80, 0.12, 0.06), (-1.95, 0.70, 0.05))):
            st.faces.put(i, x, y, z + 0.012 * S(1.1 * t + 1.7 * i), toward(x, y, 0.0, 0.0), -0.45, 0.12 * S(1.9 * i + 0.4 * t))
        q = lerp(t, (0.0, 0.42), (T("water+0.1"), 0.62), (T("ladle-0.1"), 1.0))
        wr = V3((-0.760 - 0.16 * (1 - q), -0.10, 0.655 - 0.42 * (1 - q) + 0.006 * S(1.9 * t)))
        F = V3((0.74, 0.06, 0.64)).normalized()
        c = ease(t, T("give+0.42"), T("give+0.80"))             # it takes what it is given
        op = 0.30 * (1 - ease(t, T("water"), T("ladle+0.1")))
        st.live[1].set([min(0.9, a + op + 0.85 * c) for a in (0.12, 0.07, 0.10, 0.17)], 0.75 * c)
        M = U.B.grip(wr, F, V3((-0.62, -0.10, 0.78)))
        st.live[1].place(Bm @ M)
        st.drops.set([Bm @ (wr - F * a + V3((0, 0, -0.025))) for a in (0.02, 0.09, 0.17, 0.26)], t, 0.0, 0.0050, 0.7)
        q = ease(t, T("give-0.35"), T("give+0.38"))             # the end of a handle comes into the palm
        palm = M @ V3((0, -0.034, 0.066))
        ax = (M.to_3x3() @ V3((1, 0, 0))).normalized()
        along = V3((-0.16, -0.98, 0.10))
        along = (along - (M.to_3x3() @ V3((0, 0, 1))) * along.dot(M.to_3x3() @ V3((0, 0, 1)))).normalized()
        at = palm + V3((0.30, 0.42, 0.22)) * (1 - q)
        L = st.cut.held(at, along, (0, 0, 1), 0.86)
        st.cut.place(Bm @ L)
        g = L @ U.Ladle.at(0.10)
        h1 = holds(st, 0, g, along, (-0.9, -0.1, 0.10), -1)
        sit(st, Bm, (h1, None), lean=0.10, turn=-0.4, nod=0.12, dx=-0.05, fingers=(FIST, (0.42, 0.45, 0.48, 0.50)))
        fill(st, 0, (-0.30, -0.75, 1.55), (-0.70, -0.05, 0.70), 0.4, 8, (1.0, 0.80, 0.56))
        fill(st, 1, (-1.1, -0.9, 1.2), (-1.5, 0.15, 0.0), 0.5, 26, (0.55, 0.84, 1.0))
    elif w in ("cut", "bottom"):
        fires(0.0)
        cup = V3((0.0, 0.155, 1.285))
        along = V3((0.30, 0.0, -1.0))
        L = st.cut.held((0, 0, 0), along, (0, 1, 0), 0.5)
        L = tr(cup - L.translation) @ L
        if w == "bottom":                                       # the side first, then what somebody did
            q = ease(t, T("given-0.45"), T("new+0.35"))
            tw = -1.25 * (1 - q) + 0.05 * S(1.2 * t)
            L = tr(cup) @ rot(tw, 4, "Z") @ rot(0.16 * (1 - q), 4, "X") @ tr(-cup) @ L
            st.new.place(Bm @ L)
            fill(st, 0, (0.62, -0.10, 1.62), tuple(cup), 0.25, 5.0, (1.0, 0.62, 0.30))
            fill(st, 1, (-0.70, -0.30, 1.20), tuple(cup), 0.5, 3.0, (0.60, 0.82, 1.0))
        else:
            st.cut.place(Bm @ L)
            q = max(0.0, t - T("cut-0.02"))                     # the round of wood lets go and falls
            tip = min(1.0, q / 0.30)
            fall = 4.9 * max(0.0, q - 0.22) ** 2
            P = L @ tr((0, 0, -0.054 - 0.03 * tip - 0.10 * max(0, q - 0.22))) if fall < 1.1 else U.FAR
            st.plug.matrix_world = Bm @ tr((0, 0, -fall)) @ P @ tr((0, 0.0, 0)) @ rot(-0.9 * tip ** 2 - 3.0 * max(0, q - 0.22), 4, "X") if fall < 1.1 else U.FAR
            fill(st, 0, (-0.45, -0.15, 1.05), (0.0, 0.50, 1.30), 0.35, 5.0, (1.0, 0.80, 0.58))
        g = L @ U.Ladle.at(0.42)
        h1 = holds(st, 1, g, L.to_3x3() @ V3((0, 1, 0.2)), (-0.75, -0.35, 0.25), -1)
        sit(st, Bm, (None, h1), nod=0.02 if w == "cut" else 0.10, lean=0.0, fingers=((0.42, 0.45, 0.48, 0.50), FIST), hint=(0.9, 0.2, -0.6))
    elif w in ("sea", "again", "fog"):
        if w == "fog":
            fires(lambda i: ease(t, T("fog-0.1") + 0.17 * i, T("fog+0.35") + 0.17 * i), (0, -1.5, 0.5))
            crowd(0.045, None, rise=lambda i: ease(t, T("drowned-0.35") + 0.13 * i, T("drowned+0.75") + 0.13 * i))
        else:
            fires(0.0)
        rodm(st, Bm, t)
        if w == "again":
            st.new.place(Bm @ hung(st.new, t))
            st.drops.set([Bm @ (hung(st.new, t) @ V3((0, 0, -0.08)))], t, 0.0, 0.006, 0.8)
        fill(st, 0, (0.6, -2.6, 1.3), (0, SEAT, 1.2), 0.8, 9, (1.0, 0.74, 0.46))
        sx = 1 if w == "sea" else -1
        fill(st, 1, (2.4 * sx, -4.6, 1.8), (0.4 * sx, -1.0, 0.4), 1.5, 95, (0.46, 0.68, 1.0))
        if w == "again":
            fill(st, 2, (-1.4, -3.4, 0.9), (-0.4, -2.3, 0.3), 0.4, 5, (1.0, 0.70, 0.40))
    elif w in ("bail", "drop"):
        fires(0.0)
        q = ease(t, t0 + 0.02, t0 + 0.62) if w == "bail" else ease(t, t0 + 0.02, t0 + 0.66)
        cup = V3((0.86 - 0.02 * q, 0.12, 0.56 + 0.12 * q))
        lad = st.good if w == "bail" else st.cut
        along = V3((-0.62, 0.72, 0.16))
        L = lad.held((0, 0, 0), along, (0, 0, 1), 0.5)
        L = tr(cup - L.translation) @ L
        lad.place(Bm @ L)
        g = L @ U.Ladle.at(0.86)
        h1 = holds(st, 1, g, along, (0.70, -0.35, 0.10), -1)
        sit(st, Bm, (None, h1), lean=0.46 - 0.30 * q, turn=0.55, nod=0.18 + 0.10 * (1 - q), twist=0.42, dx=0.17, fingers=((0.42, 0.45, 0.48, 0.50), FIST), hint=(0.6, 0.5, -0.5))
        lp = Bm @ cup
        if w == "bail":
            lad.fill(0.046 + 0.002 * S(17 * t))
            st.drops.set([lp + V3((0.088 * C(a), 0.088 * S(a), -0.058)) for a in (0.3, 1.9, 3.5, 5.1)], t, 0.0, 0.0046, 0.42)
        else:
            u = t - t0
            lev = 0.046 - 0.115 * ease(u, 0.12, 0.95)
            lad.fill(lev if lev > -0.054 else None)
            am = 1 - ease(u, 0.75, 1.45)
            st.pour.set(lp + V3((0, 0, -0.054)), 0.076, max(0.02, lp.z - 0.054), t, am)
            st.drops.set([lp + V3((0.084 * C(a), 0.084 * S(a), -0.058)) for a in (0.3, 1.9, 3.5, 5.1)], t, 0.0, 0.0046, 0.5)
        fill(st, 0, (1.75, -0.95, 1.50), tuple(cup), 0.5, 8, (0.62, 0.82, 1.0))
        fill(st, 1, (0.45, -0.75, 1.10), tuple(cup), 0.35, 5, (1.0, 0.66, 0.34))
    elif w == "hold":
        fires(1.0, (-1.9, -1.0, 0.4))
        crowd(0.050, (0, 1, 2, 6, 8), to=(0.0, 0.1))
        rails((0, 1, 2, 3, 4, 5), came=lambda i: ease(t, T("climbed-0.95") + 0.62 * i, T("climbed-0.45") + 0.62 * i))
        sit(st, Bm, turn=-0.5)
        fill(st, 0, (0.30, -0.70, 1.30), (-0.62, -1.0, 0.50), 0.4, 5, (1.0, 0.72, 0.44))
        fill(st, 1, (-0.35, -1.0, 1.20), (-1.35, -0.9, 0.0), 0.5, 7, (0.60, 0.86, 1.0))
    elif w == "asked":
        fires(lambda i: float(i != 2), (-1.9, -2.7, 0.4))
        for i, (x, y, z) in enumerate(((-1.10, 0.02, 0.150), (-1.34, 0.36, 0.115), (-1.40, -0.27, 0.105), (-1.78, 0.10, 0.075), (-1.90, 0.62, 0.060), (-1.95, -0.52, 0.060))):
            st.faces.put(i, x + 0.015 * S(0.8 * t + i), y, z + 0.012 * S(1.1 * t + 1.7 * i), toward(x, y, 0.20, 0.05), -0.50 + 0.03 * i, 0.12 * S(1.9 * i + 0.4 * t))
        rails((4, 5))
        sit(st, Bm, turn=-0.7, nod=0.2)
        fill(st, 0, (-0.10, -0.25, 1.35), (-1.20, 0.05, 0.10), 0.35, 9, (1.0, 0.74, 0.46))
        fill(st, 1, (-1.2, 1.5, 0.9), (-1.35, 0.1, 0.10), 0.5, 7, (0.50, 0.80, 1.0))
    elif w == "fill":
        dn = lerp(t, (t0, 0.30), (T("fill"), 0.41), (T("sea-0.10"), 0.62), (t1, 1.30))
        Bo = tr((OX, 0, -dn)) @ rot(0.10 * ease(t, T("fill"), t1), 4, "Y") @ rot(-0.07 * ease(t, T("fill"), t1), 4, "X") @ sway(t)
        st.other.set(Bo)
        wet = (Bo @ TIP).z - 0.31
        lamp(1.0 if wet > 0.02 else max(0.0, 1 + (wet - 0.02) / 0.05), Bo)
        fires(lambda i: float(i not in (0, 8, 11)), (OX - 1.5, -1.8, 0.4), 14.0, OX)
        fill(st, 0, (OX - 2.6, -3.4, 2.2), (OX - 0.2, 0, 0.2), 1.2, 34, (0.50, 0.74, 1.0))
        for i, (x, y) in enumerate(HEADS[:9]):
            st.faces.put(i, OX + x * 1.02, y, 0.04 + 0.018 * S(1.1 * t + i * 1.7), toward(x, y, 0, 0.0), 0.02, 0.1 * S(i))
        c = ((t - t0) / 1.5) % 1.0 if t < t0 + 3.0 else 0.99    # one of them empties a good ladle into it
        tilt = ease(c, 0.18, 0.42) - ease(c, 0.72, 0.95)
        lift = ease(c, 0.0, 0.25) - ease(c, 0.75, 1.0)
        cup = V3((OX - 0.62 + 0.16 * lift, -0.55, 0.10 + 0.52 * lift - 0.9 * ease(t, t0 + 2.8, t0 + 3.7)))
        L = tr(cup) @ rot(PI / 2 + 0.25, 4, "Z") @ rot(0.0, 4, "X") @ rot(1.75 * tilt, 4, "Y")
        st.good.place(L)
        st.good.fill(0.040 - 0.07 * tilt if tilt < 0.6 else None)
        g = L @ U.Ladle.at(0.55)
        ax = L.to_3x3() @ V3((0, 1, 0.2))
        st.live[0].set(FIST, 0.85)
        st.live[0].place(U.fist(g, ax, V3((0.62, 0.05, 0.78)), 1))
        if 0.24 < c < 0.86:
            lip = L @ V3((0.088, 0, 0.056))
            st.pour.set(lip, 0.045, max(0.02, lip.z), t, ease(c, 0.24, 0.34) - ease(c, 0.66, 0.86), (0.10, 0.0), 0.011)
        man.hide()
        st.boat.set()
    elif w == "gave":
        fires(1.0, (-2.4, 0.2, 0.4))
        crowd(0.060, (0, 1, 2, 6), to=(-0.3, 0.3))
        rails((1, 5))
        q = ease(t, t0, T("gave+0.10"))                         # he holds it out
        u = ease(t, T("gave+0.05"), T("gave+0.70"))             # a hand comes up and closes
        r = ease(t, T("gave+0.95"), T("gave+1.20"))             # he lets go
        z = ease(t, T("gave+1.25"), t1 + 0.25)
        along = V3((0.80, 0.55, 0.12))
        cup = V3((-0.78 - 0.26 * q, 0.10, 0.86 - 0.09 * q)) + V3((-0.10, -0.05, -0.30)) * z
        L = st.cut.held((0, 0, 0), along, (0, 0, 1), 0.5)
        L = tr(cup - L.translation) @ L
        st.cut.place(Bm @ L)
        h1 = holds(st, 0, (tr(-V3((-0.10, -0.05, -0.30)) * z) @ L) @ U.Ladle.at(0.86) + V3((0.10, 0.10, 0.02)) * z, along, (-0.35, -0.55, 0.20), -1)
        cl = 1 - 0.75 * r
        sit(st, Bm, (h1, None), lean=0.16, turn=-0.75, nod=0.22, twist=-0.30, dx=-0.15, fingers=([a * cl for a in FIST], (0.42, 0.45, 0.48, 0.50)), hint=(0.6, 0.5, -0.5))
        g = L @ U.Ladle.at(0.26)
        H = U.fist(g + V3((-0.05, 0, -0.55)) * (1 - u), along, (0.12, -0.10, 1.0), 1)
        c = ease(t, T("gave+0.55"), T("gave+0.95"))
        st.live[0].set([0.18 + (a - 0.18) * c for a in FIST], 0.85 * c)
        st.live[0].place(Bm @ H)
        st.drops.set([Bm @ (H.translation + V3((0.0, 0.0, -0.05 * a))) for a in (1, 3, 5)], t, 0.0, 0.005, 0.7)
        fill(st, 0, (-0.10, -1.30, 1.45), (-0.9, 0.1, 0.75), 0.5, 10, (0.62, 0.84, 1.0))
    elif w in ("scoop", "around", "dry"):
        per = 3.30 if w == "scoop" else 1.75
        c = (t - (T("scooped-0.75") if w == "scoop" else t0 - 0.2)) / per
        c = max(0.0, c) % 1.0
        s, y = -1, -0.90
        lift = ease(c, 0.05, 0.34) - ease(c, 0.76, 0.98)
        over = ease(c, 0.24, 0.44) - ease(c, 0.70, 0.86)
        tilt = ease(c, 0.40, 0.58) - ease(c, 0.68, 0.82)
        cup = V3((s * (1.10 - 0.62 * over), y, -0.05 + 0.86 * lift))
        L = tr(cup) @ rot(-s * (PI / 2 - 0.20), 4, "Z") @ rot(-s * 1.9 * tilt, 4, "Y")
        st.cut.place(Bm @ L)
        ax = L.to_3x3() @ V3((0, 1, 0.2))
        g = L @ U.Ladle.at(0.66)
        h = st.live[1 if s > 0 else 0]
        h.set(FIST, 0.85)
        h.place(Bm @ U.fist(g, ax, V3((-s * 0.55, 0.02, 0.85)), -s))
        lp = Bm @ cup
        rise = c < 0.34
        st.cut.fill(0.040 - 0.10 * ease(c, 0.08, 0.27) if 0.03 < c < 0.27 else None)
        st.pour.set(lp + V3((0, 0, -0.054)), 0.074, max(0.02, lp.z - 0.054), t, ease(c, 0.06, 0.12) - ease(c, 0.24, 0.36)) if rise else st.pour.set()
        if w == "scoop":
            fires(1.0, (-2.0, -1.2, 0.5))
            crowd(0.070, (0, 1, 2, 6), to=(-0.6, -0.6))
            rails((0, 3, 4))
            sit(st, Bm, turn=-0.45, nod=0.12)
            fill(st, 0, (0.0, -1.7, 1.5), (-0.9, -0.8, 0.6), 0.5, 9, (0.62, 0.84, 1.0))
        elif w == "around":
            fires(lambda i: (0.85 + 0.25 * S(2.1 * t + i * 1.9)) * (i not in (8, 11, 0, 7)), (0, 0, 0.5), 30.0)
            fill(st, 0, (-1.5, -2.5, 3.4), (0, 0, 0.3), 2.0, 60, (0.46, 0.72, 1.0))
            crowd(0.050)
            rails([i for i in range(len(GRIPS)) if i not in (2, 15, 16)])   # the one that scoops needs its place
            sit(st, Bm, nod=0.30)
            man.look(lids=0.05)
        else:
            fires(1.0, (0, 0, 0.5), 26.0)
            crowd(0.095, nod=-0.80)
            rails([i for i in range(len(GRIPS)) if i not in (2, 15, 16)])
            sit(st, Bm, nod=0.25, turn=0.10 * S(0.5 * t))
            fill(st, 0, (0.2, -1.6, 2.6), (0, 0.0, 0.1), 0.8, 34, (0.60, 0.80, 1.0))
            fill(st, 1, (-2.0, 0.6, 2.6), (-1.3, -0.2, 0.0), 0.8, 26, (0.56, 0.84, 1.0))
            fill(st, 2, (2.0, 0.6, 2.6), (1.3, -0.2, 0.0), 0.8, 26, (0.56, 0.84, 1.0))
    elif w == "stop":
        fires(1.0, (-1.9, -2.7, 0.5))
        crowd(0.050, (1, 2, 6), to=(-0.3, 0.2))
        rails((0, 4))
        q = ease(t, T("stopped-0.25"), T("stopped+1.55"))
        x, y, z = -1.08, -0.86, 0.02 + 0.40 * q
        nod, til = 0.10 - 0.16 * q, -0.38 * ease(t, T("stopped+0.8"), T("stopped+1.9"))
        P = tr((x, y, z)) @ rot(toward(x, y, -0.35, -0.55), 4, "Z")
        st.faces.put(3, x, y, z, toward(x, y, -0.35, -0.55), nod, til)
        st.body.set(P @ tr((0, 0, -0.130 + 0.05)))
        cup = V3((-0.84, -0.70, 0.76 + 0.012 * S(1.3 * t))) + V3((0.0, 0.0, 0.06)) * (1 - ease(t, t0, t0 + 0.5))
        along = V3((-0.62, 0.62, -0.42))
        L = st.cut.held((0, 0, 0), along, (-0.25, -0.35, 0.9), 0.5)
        L = tr(cup - L.translation) @ L @ rot(0.10 * S(0.9 * t), 4, "Z")
        st.cut.place(Bm @ L)
        st.live[0].set(FIST, 0.85)
        st.live[0].place(Bm @ U.fist(L @ U.Ladle.at(0.62), along, (0.25, 0.05, 1.0), 1))
        fill(st, 0, (-0.10, -1.45, 1.10), (-1.0, -0.85, 0.40), 0.4, 8, (1.0, 0.72, 0.42))
    elif w == "raise":
        fires(1.0, (-1.6, -2.4, 0.5))
        crowd(0.050, (6, 9, 3), to=(0.2, 0.0))
        rails((0, 7, 8))
        q = ease(t, t0 + 0.05, T("lantern+0.55"))
        lamp_c = Bm @ TIP + V3((0, 0, -0.165))
        d = (lamp_c - cam)
        cup = cam + d * 0.66 + V3((-0.55, 0.0, -0.62)) * (1 - q)
        ax = d.normalized()
        L = st.cut.held((0, 0, 0), V3((-0.72, -0.12, -0.70)), -ax, 0.5)
        L = tr(cup - L.translation) @ L
        st.cut.place(L)
        st.live[0].set(FIST, 0.85)
        st.live[0].place(U.fist(L @ U.Ladle.at(0.70), L.to_3x3() @ V3((0, 1, 0.2)), (0.25, 0.30, 0.95), 1))
        sit(st, Bm, turn=0.15, nod=-0.10)
        fill(st, 0, (-0.3, 0.9, 1.9), tuple(cup), 0.4, 2.0, (0.62, 0.84, 1.0))
    elif w == "hole":
        fires(1.0, (-2.2, -1.8, 0.5))
        crowd(0.040, (6,), to=(-0.3, 0.2))
        x, y = -0.985, -0.665
        q = ease(t, t0, T("through+0.2"))
        z = 1.030 + 0.006 * S(1.4 * t)
        hd = toward(x, y, -0.30, 0.42)
        P = tr((x, y, z)) @ rot(hd, 4, "Z")
        st.faces.put(3, x, y, z, hd, 0.02, 0.16 * q + 0.03 * S(0.8 * t))
        st.body.set(P @ tr((0, 0, -0.130 + 0.05)))
        e = P @ V3((0, -0.105, 0.0))
        c2 = V3((-0.36, 0.33, 1.115))
        cup = e + (c2 - e).normalized() * (0.30 - 0.05 * q)
        L = st.cut.held((0, 0, 0), V3((-0.55, 0.42, -0.95)), c2 - e, 0.5)
        L = tr(cup - L.translation) @ L
        st.cut.place(L)
        st.live[0].set(FIST, 0.85)
        st.live[0].place(U.fist(L @ U.Ladle.at(0.70), L.to_3x3() @ V3((0, 1, 0.2)), (0.20, 0.10, 1.0), 1))
        sit(st, Bm, turn=-0.6)
        st.faces.mouth(0.16 * ease(t, T("through+0.7"), T("through+1.7")))
        fill(st, 0, (-0.52, -0.30, 1.30), tuple(e), 0.18, 1.6, (1.0, 0.72, 0.42))
        fill(st, 1, (-0.20, 0.10, 0.80), tuple(cup), 0.3, 1.2, (0.62, 0.84, 1.0))
    elif w == "dawn":
        fires(0.0)
        st.lamp.set(Bm @ tr(TIP), 0.0, t, (0.03 * S(1.3 * t), 0.03 * S(1.05 * t + 1)))
        sit(st, Bm, nod=0.05 + 0.25 * ease(t, T("so"), T("so+0.5")), turn=-0.5 * ease(t, T("gone-0.6"), T("gone")) + 1.0 * ease(t, T("gone+0.2"), T("so+0.2")))
    elif w == "peg":
        fires(0.0)
        lamp()
        L = hung(st.new, t)
        st.new.place(Bm @ L)
        st.drops.set([Bm @ (L @ V3((0.05 * S(a), 0.05 * C(a), -0.085))) for a in (0.4, 2.6, 4.4)], t, 0.0, 0.0055, 0.75)
        sit(st, Bm, lean=0.16, nod=0.10, turn=-0.12)
        fill(st, 0, (-1.55, -3.2, 0.95), (-0.35, -2.3, 0.3), 0.4, 7, (0.62, 0.84, 1.0))
        fill(st, 1, (-0.95, -1.5, 0.80), (-0.35, -2.3, 0.3), 0.3, 7, (1.0, 0.66, 0.34))
    elif w == "last":
        go = 1 - ease(t, T("v2_e+0.55"), T("v2_e+0.80"))
        lamp(0.001 + go)
        fires(lambda i: 1.1 * go * (i != 1), (1.6, -2.2, 0.5), 22.0)
        fill(st, 1, (0.6, -2.2, 1.5), (0.1, 0.5, 1.2), 0.5, 10 * go, (1.0, 0.76, 0.50))
        fill(st, 2, (3.4, -1.2, 1.6), (1.1, -0.6, 0.1), 0.8, 24 * go, (0.46, 0.76, 1.0))
        crowd(0.055)
        rails()
        L = st.new.held((0.10, 0.16, 1.02), (0.55, 0.60, -0.50), (0.1, -0.7, 0.6), 0.5)
        st.new.place(Bm @ L)
        h1 = holds(st, 1, L @ U.Ladle.at(0.55), L.to_3x3() @ V3((0, 1, 0.2)), (-0.6, -0.5, 0.3), -1)
        sit(st, Bm, (None, h1), nod=0.06, turn=0.62, fingers=((0.42, 0.45, 0.48, 0.50), FIST))
        q = ease(t, t0 + 0.05, T("v2+0.95"))                    # and one more, right in front of us
        F = (R3 @ V3((-0.10, 0.62, -0.62))).normalized()
        wr = cam + R3 @ V3((0.075, -0.205 - 0.40 * (1 - q), -0.62))
        st.live[1].set((0.12, 0.07, 0.10, 0.17), 0.0)
        st.live[1].place(U.B.grip(wr, F, V3((0, 0, 1)) - F * F.z))
        fill(st, 0, tuple(cam + V3((0.1, 0.2, 0.9))), tuple(wr), 0.4, 2.0 * go, (0.50, 0.80, 1.0))
        if t > T("v2_e+0.80"):
            st.sc.view_settings.exposure = -10


def hung(lad, t):
    """Where the ladle hangs, on the peg at the bow (boat space)."""
    import umi as U
    from mathutils import Matrix, Vector
    a = U.rail(-1, -2.30, -0.036) + Vector((-0.112, 0, -0.012))
    L = lad.held((0, 0, 0), (0, 0, 1), (-0.90, -0.45, 0), 1.0)
    p = L @ (U.Ladle.at(1.0) + Vector((0, 0.045, 0.010)))
    return Matrix.Translation(a) @ Matrix.Rotation(0.075 + 0.035 * math.sin(1.35 * t), 4, "Y") @ Matrix.Rotation(0.05 * math.sin(1.1 * t + 1), 4, "X") @ Matrix.Translation(-p) @ L


def rodm(st, Bm, t):
    """He fishes: both hands on a bamboo rod."""
    import umi as U
    from mathutils import Matrix, Vector as V3
    d = V3((0.80, -0.62, 0.40 + 0.015 * math.sin(0.9 * t))).normalized()
    a = V3((-0.02, 0.36, 0.80))
    y = V3((0, 0, 1)).cross(d).normalized()
    M = Matrix((d.cross(y) * -1, y, d)).transposed().to_4x4()
    M = Matrix((y.cross(d), y, d)).transposed().to_4x4()
    M.translation = a
    st.rod.matrix_world = Bm @ M
    hs = [holds(st, 0, a + d * 0.06, d, (0.45, -0.30, 0.55), 1), holds(st, 1, a + d * 0.32, d, (-0.45, -0.55, 0.35), -1)]
    sit(st, Bm, hs, nod=0.10, turn=0.30, fingers=(FIST, FIST))


def focus(st, f):
    from mathutils import Vector
    w, t0, t1, _ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    P = dict(hook=(-0.68, -0.08, 0.72), cut=(0.0, 0.12, 1.29) if t < T("cut+0.15") else (0.0, 0.50, 1.31), sea=(0, 0, 0.9), bail=(0.86, 0.0, 0.66), drop=(0.86, 0.0, 0.64), fog=(0, -1.0, 0.9) if t < T("drowned-0.4") else (0, -1.5, 0.4),
             hold=(-0.55, lerp(t, (T("climbed-0.6"), -1.2), (T("asked-0.35"), -0.74)), 0.5), asked=(-1.06, 0.02, 0.16), fill=(OX, -0.8, 0.5), gave=(-0.85, 0.22, 0.78), scoop=(-0.85, -0.86, 0.6), around=(0, 0, 0.8), dry=(0.0, 0.0, 0.5),
             stop=(-0.98, -0.80, 0.42), dawn=(0, 0, 0.9), again=(0, 0, 0.9), peg=(-0.36, -2.3, 0.3), bottom=(0.0, 0.10, 1.285), last=(0.3, 0.3, 1.0)).get(w)
    if w == "raise":
        return (Vector((0.24, -0.62, 1.49)) - c).length * 0.70
    if w == "hole":
        return (Vector((-0.95, -0.58, 1.03)) - c).length - 0.02
    return max(0.2, (Vector(P) - c).length)


def movers(st):
    import umi as U
    mesh = lambda *r: [o for q in r for o in U.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = dict(gramps=[o for o in st.man.parts() if not o.name.startswith(("l_beard", "h_hair"))], good=mesh(st.good.root), cut=mesh(st.cut.root), new=mesh(st.new.root), lamp=mesh(st.lamp.c.o), body=mesh(st.body.root))
    out.update({f"live{k}": [h.ob] for k, h in enumerate(st.live)})
    out.update({f"face{k}": [o for o in U.fam(e) if o.type == "MESH" and o.name.startswith(("h_face", "h_ear"))] for k, (e, *_ ) in enumerate(st.faces.all)})
    return out, ("u_water", "b_mist", "k_", "f_", "d_", "pour", "drops", "h_", "l_", "u_rod", "b_hang", "g_", "ch_")


CAMERA = [
    (0, *look((0.02, -0.28, 1.62), (-0.90, 0.02, 0.44), 33)), ("a2-0.20", *look((-0.05, -0.26, 1.54), (-0.88, 0.02, 0.48), 34)),
    ("a2-0.20", *look((-0.02, -0.40, 1.29), (0.0, 0.30, 1.29), 37, "cut")), ("a3-0.35", *look((-0.01, -0.33, 1.295), (0.0, 0.30, 1.30), 38)),
    ("a3-0.35", *look((3.2, -6.2, 1.55), (0.05, -0.1, 0.95), 33, "cut")), ("bailing-0.70", *look((2.8, -5.5, 1.40), (0.05, -0.1, 0.95), 34)),
    ("bailing-0.70", *look((1.66, -0.88, 1.12), (0.74, 0.20, 0.62), 34, "cut")), ("couldnt-0.75", *look((1.64, -0.86, 1.12), (0.74, 0.20, 0.63), 34)),
    ("couldnt-0.75", *look((1.72, -0.95, 0.98), (0.76, 0.16, 0.50), 33, "cut")), ("a4-0.30", *look((1.68, -0.90, 0.97), (0.76, 0.16, 0.51), 33)),
    ("a4-0.30", *look((-2.6, -7.2, 1.35), (0.0, -0.5, 0.86), 33, "cut")), ("climbed-0.65", *look((-2.1, -5.9, 1.10), (0.0, -0.5, 0.80), 34)),
    ("climbed-0.65", *look((0.20, -1.22, 1.10), (-0.74, -1.18, 0.38), 30, "cut")), ("asked-0.35", *look((0.20, -0.66, 1.06), (-0.74, -0.74, 0.40), 30)),
    ("asked-0.35", *look((0.16, 0.06, 1.42), (-1.16, 0.06, 0.20), 33, "cut")), ("b1-0.45", *look((0.06, 0.06, 1.34), (-1.16, 0.04, 0.17), 35)),
    ("b1-0.45", *look((OX - 2.3, -4.6, 1.35), (OX, -0.3, 0.62), 32, "cut")), ("b2-0.30", *look((OX - 2.0, -4.1, 1.15), (OX, -0.3, 0.42), 33)),
    ("b2-0.30", *look((0.34, -0.86, 1.34), (-0.82, 0.18, 0.74), 29, "cut")), ("all-0.15", *look((0.30, -0.82, 1.30), (-0.86, 0.16, 0.68), 30)),
    ("all-0.15", *look((0.12, -0.42, 1.36), (-0.92, -0.92, 0.58), 27, "cut")), ("poured+1.75", *look((0.06, -0.44, 1.32), (-0.92, -0.92, 0.60), 28)),
    ("poured+1.75", *look((-3.1, -4.4, 2.7), (0.0, -0.1, 0.60), 31, "cut")), ("not-0.35", *look((-4.6, -2.3, 2.5), (0.0, 0.0, 0.62), 31)),
    ("not-0.35", *look((0.0, -0.75, 4.15), (0.0, -0.18, 0.0), 28, "cut")), ("b3-0.40", *look((0.0, -0.65, 3.75), (0.0, -0.14, 0.0), 29)),
    ("b3-0.40", *look((0.12, -0.52, 1.06), (-0.98, -0.86, 0.50), 33, "cut")), ("up-0.30", *look((0.02, -0.55, 1.02), (-0.98, -0.86, 0.52), 34)),
    ("up-0.30", *look((-0.30, 1.35, 1.52), (0.24, -0.62, 1.46), 40, "cut")), ("looked-0.30", *look((-0.27, 1.24, 1.52), (0.24, -0.62, 1.47), 42)),
    ("looked-0.30", *look((-0.36, 0.33, 1.115), (-0.955, -0.60, 1.045), 40, "cut")), ("c1-0.45", *look((-0.42, 0.24, 1.105), (-0.955, -0.60, 1.040), 41)),
    ("c1-0.45", *look((-3.4, -7.6, 1.55), (0.0, 0.0, 1.00), 32, "cut")), ("c2-0.35", *look((-3.7, -8.1, 1.65), (0.0, 0.0, 1.05), 32)),
    ("c2-0.35", *look((-3.0, -5.9, 1.25), (-0.05, -0.9, 0.92), 33, "cut")), ("hanging-0.30", *look((-2.5, -5.2, 1.05), (-0.10, -1.2, 0.80), 34)),
    ("hanging-0.30", *look((-1.35, -3.30, 0.62), (-0.28, -2.00, 0.52), 30, "cut")), ("c3-0.35", *look((-1.22, -3.14, 0.56), (-0.28, -2.00, 0.50), 31)),
    ("c3-0.35", *look((-0.03, -0.42, 1.30), (0.0, 0.30, 1.28), 36, "cut")), ("v2-0.30", *look((0.0, -0.26, 1.29), (0.0, 0.30, 1.28), 38)),
    ("v2-0.30", *look((2.25, -2.75, 0.52), (0.14, 0.25, 0.92), 34, "cut")), ("end", *look((2.10, -2.55, 0.52), (0.14, 0.25, 0.94), 34)),
]

EP = dict(
    slug="ladle", look="umi", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    pairs=[("gramps", "good"), ("gramps", "cut"), ("gramps", "new"), ("gramps", "lamp"), ("live1", "gramps"), ("cut", "face3"), ("live1", "body")],
    mix=[
        ("boat_night", 0, "a3-0.35", 0.42, dict(fade=0.05, fadein=0.02, start=5.6)), ("slow_drips", "a1-0.2", "a2-0.2", 0.80, dict(fade=0.1, fadein=0.02, start=2.3)), ("wool_coat", "give-0.35", "give+0.5", 0.28, dict(loop=False)), ("wood_bolt", "give+0.40", "a2-0.1", 0.45, dict(loop=False, rate=1.3)),
        ("lid_knock", "cut-0.02", "cut+0.9", 0.75, dict(loop=False, fadein=0.004, rate=1.15)), ("board_drop", "cut+0.62", "a3-0.4", 0.30, dict(loop=False, fadein=0.004, rate=1.5)),
        ("boat_night", "a3-0.35", "a4-0.30", 0.50, dict(fade=0.05, fadein=0.03)), ("loch_shore", "a3-0.35", "bailing-0.70", 0.35, dict(fade=0.05, fadein=0.05)),
        ("ladle_pour", "bailing-0.62", "couldnt-0.75", 0.40, dict(loop=False, fade=0.05, fadein=0.05, start=2.2)), ("ladle_pour", "couldnt-0.60", "a4-0.25", 0.95, dict(loop=False, fade=0.10, fadein=0.03, start=1.15)),
        ("boat_night", "a4-0.30", "climbed-0.65", 0.36, dict(fade=0.05, fadein=0.05, start=4.0, lp=1800)), ("hollow_night", "a4-0.30", "b1-0.45", 0.50, dict(fade=0.3, fadein=1.2)), ("water_out", "drowned-0.45", "climbed-0.65", 0.60, dict(loop=False, fade=0.05, fadein=0.4, lp=2200)),
        ("rail_hands", "climbed-0.80", "asked-0.35", 1.25, dict(loop=False, fade=0.05, fadein=0.02, start=0.75)), ("boat_night", "climbed-0.65", "b1-0.45", 0.24, dict(fade=0.05, fadein=0.03, start=1.4, lp=1500)), ("slow_drips", "asked-0.35", "b1-0.45", 0.90, dict(fade=0.05, fadein=0.03, start=4.0)),
        ("ladle_pour", "b1-0.35", "fill+0.2", 0.60, dict(loop=False, fade=0.2, fadein=0.05, start=1.2)), ("boat_fill", "fill-0.55", "b2-0.30", 0.85, dict(loop=False, fade=0.05, fadein=0.5)),
        ("boat_night", "b2-0.30", "b3-0.40", 0.30, dict(fade=0.05, fadein=0.03, start=6.5, lp=2600)), ("rail_hands", "gave+0.30", "all-0.15", 0.80, dict(loop=False, fade=0.05, fadein=0.02, start=2.0)),
        ("ladle_pour", "scooped-0.72", "scooped+2.0", 0.95, dict(loop=False, fade=0.3, fadein=0.05, start=1.15)), ("ladle_pour", "scooped+2.58", "poured+1.75", 0.85, dict(loop=False, fade=0.05, fadein=0.05, start=1.15)),
        ("ladle_pour", "poured+1.60", "poured+3.3", 0.60, dict(loop=False, fade=0.3, fadein=0.05, start=1.2, rate=1.08)), ("ladle_pour", "poured+3.35", "not-0.35", 0.60, dict(loop=False, fade=0.2, fadein=0.05, start=1.2)),
        ("ladle_pour", "not-0.45", "not+1.2", 0.45, dict(loop=False, fade=0.3, fadein=0.05, start=1.2, rate=0.94)), ("ladle_pour", "not+1.30", "not+3.0", 0.38, dict(loop=False, fade=0.3, fadein=0.05, start=1.2)), ("ladle_pour", "not+3.05", "b3-0.40", 0.30, dict(loop=False, fade=0.05, fadein=0.05, start=1.2, rate=1.05)),
        ("slow_drips", "b3-0.40", "c1-0.45", 1.00, dict(fade=0.05, fadein=0.05, start=1.5)), ("hollow_night", "stopped", "c1-0.45", 0.45, dict(fade=0.05, fadein=1.8, start=3.0)), ("water_out", "stopped-0.15", "up-0.30", 0.30, dict(loop=False, fade=0.2, fadein=0.5, lp=1500)), ("wood_bolt", "up-0.10", "lantern+0.6", 0.35, dict(loop=False, rate=0.8)),
        ("loch_shore", "c1-0.45", "c2-0.35", 0.75, dict(fade=0.05, fadein=0.05)), ("dawn", "c1-0.45", "c2-0.35", 0.22, dict(fade=0.05, fadein=0.3)),
        ("boat_night", "c2-0.35", "v2-0.30", 0.42, dict(fade=0.05, fadein=0.03, start=5.4)), ("slow_drips", "hanging-0.30", "v2-0.30", 0.85, dict(fade=0.05, fadein=0.03, start=2.4)), ("wood_bolt", "hanging-0.10", "c3-0.35", 0.50, dict(loop=False, rate=0.9)),
        ("hollow_night", "v2-0.30", "v2_e+0.62", 0.55, dict(fade=0.03, fadein=0.05, start=1.0)), ("rail_hands", "v2-0.20", "v2_e+0.6", 1.10, dict(loop=False, fade=0.05, fadein=0.02, start=0.85)), ("lamp_out", "v2_e+0.55", "end", 0.55, dict(loop=False, fadein=0.01)), ("boat_night", "v2_e+0.80", "end", 0.40, dict(fade=0.02, fadein=0.05, start=0.8)),
    ],
    sound=dict(drone=[(0, 0.8), ("a2", 0.5), ("a3-0.3", 0.18), ("couldnt", 0.25), ("fog", 0.6), ("drowned", 1.1), ("climbed", 0.9), ("asked", 0.5), ("v1", 1.4), ("b1", 0.6), ("fill", 0.9), ("sea+0.6", 1.2), ("b2", 0.6), ("all", 0.7), ("not", 0.5), ("b3-0.3", 0.35), ("stopped+0.6", 0.9), ("lantern", 1.0), ("looked", 1.5), ("through+0.6", 2.0),
                      ("c1-0.45", 0.06), ("c2", 0.15), ("hanging", 0.5), ("c3", 0.5), ("new", 1.2), ("c3_e+0.6", 1.0), ("v2", 1.7), ("v2_e+0.55", 0.3), ("end", 0.3)],
               booms=[("water+0.02", 0.30), ("drowned-0.10", 0.42), ("v1-0.12", 0.50), ("stopped-0.10", 0.36), ("looked-0.28", 0.58), ("hanging-0.28", 0.34), ("bottom-0.02", 0.60), ("v2-0.28", 0.55)], heart=[("asked", "b1-0.5"), ("stopped+0.5", "c1-0.5")]),
    say=[
        dict(id="a1", text="If something in the water asks you for a ladle... give it one.", pre=0.35, post=0.45, marks={"water": "water", "ladle": "ladle", "give": "give"}),
        dict(id="a2", text="But cut the bottom out first.", post=0.8, marks={"cut": "cut"}),
        dict(id="a3", text="My grandfather fished at night, and he always carried two. One for bailing. And one that couldn't hold a drop.", post=0.8, marks={"carried": "carried", "bailing": "bailing", "couldnt": "couldn't", "drop": "drop"}),
        dict(id="a4", text="Because when the fog came down, the drowned came up. They never climbed in. They just held on to the boat... and asked.", post=0.7, marks={"fog": "fog", "drowned": "drowned", "climbed": "climbed", "held": "held", "asked": "asked"}),
        dict(id="v1", text="Lend us a ladle.", voice="drowned", post=1.0),
        dict(id="b1", text="Give them a good one, and they'll fill your boat with the sea.", post=0.8, marks={"good": "good", "fill": "fill", "sea": "sea"}),
        dict(id="b2", text="So he gave them the other. And all night long they scooped, and poured... and scooped, and poured... and not one drop came in.", post=0.9, marks={"gave": "gave", "all": "all", "scooped": "scooped", "poured": "poured", "not": "not"}),
        dict(id="b3", text="Then one of them stopped. It held the ladle up to his lantern... and it looked at him. Through the hole.", post=1.3, marks={"stopped": "stopped", "up": "up", "lantern": "lantern", "looked": "looked", "through": "through"}),
        dict(id="c1", text="At sunrise, they were gone. So was the ladle.", post=0.8, marks={"gone": "gone", "so": "so"}),
        dict(id="c2", text="The next night, it was back. Hanging on the side of his boat.", post=0.8, marks={"back": "back", "hanging": "hanging"}),
        dict(id="c3", text="And somebody had given it a new bottom.", post=1.3, marks={"given": "given", "new": "new", "bottom": "bottom"}),
        dict(id="v2", text="Lend us a ladle.", voice="drowned", post=1.5),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

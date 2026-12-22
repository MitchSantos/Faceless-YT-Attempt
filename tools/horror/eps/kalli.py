"""Nightmare Minutes EP15: The Twelfth Night (the kallikantzaroi). Told story, nobody is hurt on screen.
Folklore of Greece: the goblins who saw at the tree that holds up the world, come up for the twelve nights of Christmas, come down
the chimney if the fire dies, must count the holes of a colander on the door, and cannot say three. The two-holed colander, the
nail and the goblin that learns to skip a number are ours."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

import math  # noqa: E402
import random  # noqa: E402

X, TX = 300.0, 700.0                       # her room; the tree under the world
S_ = 1.25                                  # how big they are
DS = 0.008                                 # the top of the doorstep
RD, DX = 1.75, 0.62                        # the door in her room
HOLES = {1: 27, 2: 26, 3: 25, 4: 24, 5: 23, 6: 22}     # six neighbours along the top of the colander


def look(p, q, ln, *cut):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if d[1] < 0 and y < 0 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# (from, until, name of the shot)
SHOTS = (("0", "a2-0.28", "hook"), ("a2-0.28", "a3-0.22", "well"), ("a3-0.22", "holds-0.52", "saw"), ("holds-0.52", "a4-0.28", "tree"), ("a4-0.28", "and4-0.20", "chimney"), ("and4-0.20", "a5-0.28", "hang"),
         ("a5-0.28", "but-0.24", "inside"), ("but-0.24", "if-0.28", "third"), ("if-0.28", "a6-0.32", "poof"), ("a6-0.32", "start+0.70", "room"), ("start+0.70", "used-0.25", "loop"), ("used-0.25", "b1-0.28", "bed"), ("b1-0.28", "stopped+0.75", "stop"),
         ("stopped+0.75", "b2-0.24", "eyes"), ("b2-0.24", "they-0.24", "stolen"), ("they-0.24", "v2-0.30", "own"), ("v2-0.30", "b3-0.26", "done"), ("b3-0.26", "c1-0.30", "latch"), ("c1-0.30", "hit-0.10", "hammer"),
         ("hit-0.10", "v3-0.22", "nail"), ("v3-0.22", "c2-0.36", "gone"), ("c2-0.36", "c3-0.30", "dawn"), ("c3-0.30", "v4-0.26", "again"), ("v4-0.26", "end+9", "four"))
IN = ("room", "bed", "stop", "eyes", "latch", "hammer", "again")
CAVE = ("saw", "tree")
BOOM = "h3+0.42"                           # the one who said it is gone
BOOM1 = "gone+0.02"
BANG = "hit+0.02"
LAND = "hang+0.26"                         # the colander sits on its nail


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import aegean as A
    import birch as BI
    import detail as D
    import eire as E
    import hunan as HU
    import nstage
    import village as V
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.012, 2000
    st.cam_o.data.dof.use_dof = True
    rng = random.Random(4)
    m = st.m = A.mats()
    st.sky = BI.sky(sc)
    st.out = A.outside(sc, m, rng)
    st.cave = A.cavern(sc, m, random.Random(4))
    st.stars, st.starb = A.stars(sc)
    st.moon = E.moon(sc)
    st.col, st.bowl = A.Colander(m), A.Bowl(m)
    st.wide = A.Colander(m, "widec", 0.0098)                 # the same one seen from the inside: wider holes, so an eye fits
    g = st.g = A.gobmats()
    st.k = [A.Kalli(sc, g, seed) for seed in (1, 7, 12)]
    st.ya = A.yiayia(sc)
    st.room = A.Room(sc, m, random.Random(4))
    st.prints, st.printg = A.prints(m, st.out["root"], PRINTS)
    st.hammer, st.nail = A.hammer(m), A.loose(m)
    st.beam = A.beam()
    st.me = E.myhand("me", dict(), st.ya.skin, st.ya.nail, bpy.data.materials["a_dress"], cuff=0.075, length=0.95, size=0.94)
    st.smoke, st.reek, st.plume = E.Puffs("a_smoke", 15, True), E.Puffs("a_reek", 7, True), E.Puffs("a_plume", 16, True)
    em, st.sparkb = V.emit("a_spark", (1.0, 0.42, 0.08), 6.0)
    st.spark = E.Specks("a_sparks", 110, em, 0.0052, 5, 0.35)
    st.dust = E.Specks("a_sawdust", 420, D.mat("a_dustp", (0.62, 0.38, 0.17), 1.0), 0.0075, 6, 0.55)
    st.halo = HU.halo("a_glint", (1.0, 0.62, 0.28))

    def lamp(name, kind, col, size=0.5):
        li = bpy.data.lights.new(name, kind)
        li.color, li.energy = col, 0
        if kind == "AREA":
            li.size = size
        elif kind == "SPOT":
            li.shadow_soft_size, li.spot_size, li.spot_blend = 0.004, math.radians(26), 0.5
        else:
            li.shadow_soft_size = size
        o = bpy.data.objects.new(name, li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        return o
    st.fill, st.rim, st.spot, st.bang = lamp("fillk", "AREA", (1.0, 0.6, 0.3)), lamp("rimk", "AREA", (0.55, 0.72, 1.0)), lamp("spotk", "SPOT", (1.0, 0.56, 0.22)), lamp("bangk", "POINT", (1.0, 0.45, 0.12), 0.12)
    st.cavel = [lamp(f"cave{k}", "AREA", c, z) for k, (c, z) in enumerate((((1.0, 0.46, 0.15), 1.6), ((1.0, 0.40, 0.12), 1.4), ((0.42, 0.58, 1.0), 3.0), ((1.0, 0.52, 0.20), 1.2)))]
    mesh = lambda r: [o for o in fam(r) if o.type != "EMPTY"]    # noqa: E731
    st.group = dict(out=mesh(st.out["root"]) + [st.stars], cave=mesh(st.cave["root"]), room=mesh(st.room.root) + mesh(st.room.chair) + mesh(st.room.bed) + st.room.feet)
    st.W = BI.words("kalli", ("v1", "v2", "v3", "v4"))
    st.was = None
    sc.cycles.transparent_max_bounces = 64                      # smoke is many thin sheets, one behind the other
    sc.view_settings.exposure = 0.6
    st.sc = sc
    return sc


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


def path(keys, t, out, lift=0.035):
    """A finger that goes from hole to hole: (time it is there, place). Between two holes it comes away a little (out: away from the door)."""
    if t <= keys[0][0]:
        return keys[0][1], 1.0
    for (t0, a, *_), (t1, b, *w) in zip(keys, keys[1:]):
        if t < t1:
            d = min(w[0] if w else 0.26, t1 - t0)
            k = ease(t, t1 - d, t1)
            return a.lerp(b, k) + out * (lift * math.sin(math.pi * k) + 0.010 * (1 - k) * min(1, (t - t0) / 0.1)), k
    return keys[-1][1] + out * 0.010 * min(1, (t - keys[-1][0]) / 0.1), 1.0


def animate(st, f):
    import numpy as np
    import aegean as A
    import birch as BI
    from mathutils import Matrix, Vector
    V3, S, PI = Vector, math.sin, math.pi
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, a0, b0 = shot(T, t)
    cam = f["cam"].translation
    u = (t - a0) / (b0 - a0)
    inn, cave = w in IN, w in CAVE
    out = not inn and not cave
    where = "room" if inn else "cave" if cave else "out"
    if where != st.was:                                         # only the place we are in exists
        for k, obs in st.group.items():
            for o in obs:
                o.hide_render = o.hide_viewport = k != where
        st.was = where
    flick = 1 + 0.10 * S(t * 11.0) + 0.07 * S(t * 17.3 + 1) + 0.05 * S(t * 29 + 2)
    day = w == "dawn"
    # ---- light
    for o in (st.fill, st.rim, st.spot, st.bang, *st.cavel, st.out["under"], st.out["chimlamp"]):
        o.data.energy = 0

    def lit(o, at, aim, e, col=None, size=None):
        o.matrix_world = tr(at) @ (V3(aim) - V3(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        o.data.energy = e
        if col:
            o.data.color = col
        if size:
            o.data.size = size
    sd = V3((0.55, 0.75, -0.75))
    if out:
        st.sky(*(((0.055, 0.095, 0.200), (0.008, 0.016, 0.050), 0.9) if not day else ((0.95, 0.50, 0.30), (0.16, 0.26, 0.52), 0.75)))
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = (2.0, (0.55, 0.70, 1.0), 0.03) if not day else (3.4, (1.0, 0.66, 0.40), 0.02)
        if w == "chimney":
            sd = V3((0.45, -1.0, -0.42))
        elif w == "well":
            sd = V3((0.80, -0.35, -0.62))
        elif day:
            sd = V3((0.85, 0.60, -0.42))
        elif w in ("hang", "inside"):
            sd = V3((0.30, 0.85, -0.70))
        elif w == "loop":                                       # the moon goes over
            sd = V3((1.25 - 2.5 * u, 0.80, -0.55 - 0.55 * S(PI * u)))
        st.sun.rotation_euler = sd.to_track_quat("-Z", "Y").to_euler()
        st.out["under"].data.energy = 0 if day else 3.4 * flick
        st.m["crackb"].inputs["Emission Strength"].default_value = 0 if day else 2.4 * flick
        st.m["warmb"].inputs["Emission Strength"].default_value = 0.0 if day else 2.0
        st.starb.inputs["Emission Strength"].default_value = 0 if day else 2.0
        st.stars.hide_render = day
        st.moon(-sd if w == "chimney" else (-0.55, -0.9, 0.42), cam, 0.0 if day else 1.0)
    else:
        st.sky((0, 0, 0), (0, 0, 0), 0.0)
        st.sun.data.energy = 0
        st.moon((0, 1, 0), cam, 0)
        st.stars.hide_render = True
    # ---- her room
    if inn:
        lift = 0.0
        if w == "latch":
            lift = 0.42 * ease(t, T("latch-0.05"), T("latch+0.12")) * (1 - 0.8 * ease(t, T("latch+0.16"), T("latch+0.30"))) + 0.95 * ease(t, T("lift"), T("b3_e+0.35")) * (1 + 0.03 * S(t * 38))
        elif w == "hammer":
            lift = 0.93 + 0.05 * S(t * 31)
        feet = None
        if w in ("room", "bed", "again"):
            feet = 0.16 * S((t - a0) * 1.9 + 0.6) + 0.03 * S(t * 9)
        elif w == "stop":
            z = T("stopped-0.10")
            q = min(t, z)
            feet = 0.16 * S((q - a0) * 2.6 + 0.4) + 0.03 * S(q * 9)
        elif w == "latch":
            feet = -0.30
        st.room.set(t, 0.42 if w == "eyes" else 0.90 if w != "again" else 1.0, lift, feet)
        if w == "latch":
            lit(st.fill, (X + DX - 0.75, RD - 0.50, 1.40), (X + DX - 0.35, RD + 0.18, 1.0), 20.0 * flick, (1.0, 0.66, 0.38), 0.25)
            lit(st.rim, (X + DX + 0.35, RD - 0.15, 0.80), (X + DX - 0.35, RD + 0.18, 1.0), 2.5, (0.55, 0.72, 1.0), 0.2)
        elif w in ("eyes",):
            lit(st.rim, (X - 0.55, -0.70, 1.75), (X - 0.65, 0.35, 1.20), 2.2, (0.55, 0.70, 1.0), 0.5)
        elif w in ("room", "again"):
            lit(st.fill, (X - 1.15, -0.70, 1.15), (X - 0.62, 0.35, 1.10), 5 * flick, (1.0, 0.62, 0.32), 0.4)
        elif w == "hammer":
            lit(st.fill, (X - 0.75, RD - 0.70, 0.80), (X + DX, RD - 0.3, 0.95), 9 * flick, (1.0, 0.58, 0.27), 0.5)
            lit(st.rim, (X + 1.7, RD - 1.4, 1.9), (X + DX, RD - 0.3, 0.9), 6, (0.50, 0.68, 1.0), 0.6)
    else:
        st.room.off()
    st.room.chair.matrix_world = st.room.bed.matrix_world = A.FAR
    CH = (X - 0.62, 0.40)
    if w in ("room", "eyes", "again", "bed"):
        st.room.chair.matrix_world = tr((*CH, 0)) @ rot(math.radians(SIT), 4, "Z")
    if w == "bed":
        st.room.bed.matrix_world = tr((X + 0.62, -0.95, 0.16))
    # ---- grandmother
    Y = st.ya
    hm = nl = A.FAR
    if w in ("room", "eyes", "again", "bed"):
        Y.sit("sit")
        M = tr((*CH, 0.44)) @ rot(math.radians(SIT), 4, "Z") @ Matrix.Scale(0.80, 4)
        br = 0.010 * S(t * 1.6)
        op = ease(t, T("stopped+0.95"), T("stopped+1.12")) if w == "eyes" else 1.0 if w == "again" else 0.0
        side = 0.62 * ease(t, T("stopped+1.45"), T("stopped+1.62")) if w == "eyes" else 0.55 if w == "again" else 0.0
        turn = 0.30 * ease(t, T("stopped+1.55"), T("stopped+2.2")) if w == "eyes" else 0.42 if w == "again" else 0.0
        nod = 0.30 * (1 - op) + (0.02 * S(t * 1.6) if op < 1 else 0)
        ham = w == "again"
        h = [M @ V3((-0.13, -0.38, 0.215)), M @ V3((0.10, -0.40, 0.200))]
        R = M.to_3x3().normalized()
        Y.face(jaw=0.06 * (1 - op), lids=1 - 0.92 * op if w == "eyes" else (0.18 if ham else 1.0), look=(side, 0.0))
        Y.pose(CH[0], CH[1], 0.44, SIT, lean=0.03 + br, nod=nod, turn=turn, tilt=0.10 * (1 - op), s=0.80, hands=h, palms=[R @ V3((0, 0.2, -1)) if not (ham and i == 0) else R @ V3((0, -0.35, -1)) for i in (0, 1)],
               fingers=[R @ V3((0.55, -0.75, -0.18)), R @ V3((-0.55, -0.75, -0.18))])
        Y.grip(0, ham), Y.grip(1, False)
        if ham:
            hm = Y.arms[0].h.matrix_world @ tr((0, -0.024, -0.100)) @ rot(PI, 4, "Z") @ Matrix.Scale(1 / Y.arms[0].K, 4)
    elif w == "hammer":
        Y.sit("kneel"), Y.grip(0, True), Y.grip(1, True)
        gx, gy = X + DX - 0.02, RD - 0.52
        up = ease(t, T("nail+0.15"), T("nail+0.62"))
        dn = ease(t, T("hit-0.26"), T("hit-0.05")) ** 2
        sh = ease(t, T("hammer-0.35"), T("hammer+0.15"))
        have = ease(t, T("nail-0.55"), T("nail-0.02"))
        P = V3((X + DX + 0.002, RD + 0.165, 0.776))             # where the nail goes in
        head = P + V3((0, -0.314, 0))
        lh = P + V3((0, -0.125, 0)) + V3((-0.10, -0.28, 0.10)) * (1 - have)      # the fist round the nail
        # the hammer: held up in front of her, then back over the shoulder, then down
        ax0, ax1, ax2 = V3((-0.10, 0.12, 0.98)), V3((0.05, -0.50, 0.86)), V3((-0.10, 0.10, 0.99))
        g0, g1, g2 = V3((gx + 0.06, gy + 0.29, 0.98)), V3((gx + 0.28, gy - 0.08, 1.20)), None
        fc = V3((0, 1, 0))
        ax2 = (V3((-1.0, 0.0, 0.10))).normalized()              # at the blow the handle lies across the door
        g2 = head - ax2 * 0.215 - fc * 0.062
        ax1 = V3((-0.35, -0.72, 0.60))
        ax = ax0.lerp(ax1, up).lerp(ax2, dn).normalized()
        gp = (V3((gx + 0.30, gy - 0.05, 0.62)).lerp(g0, sh)).lerp(g1, up).lerp(g2, dn)
        fz = V3((0, 1, 0.0)).lerp(V3((0, 0.5, 0.87)), up).lerp(fc, dn)
        zz = -(fz - ax * fz.dot(ax)).normalized()               # its face looks along -Z
        yy = zz.cross(ax)
        hm = tr(gp) @ Matrix((ax, yy, zz)).transposed().to_4x4()
        # the fist: its X lies along the handle, its palm on it
        fd = (V3((0, 1, 0.15)) - ax * V3((0, 1, 0.15)).dot(ax)).normalized() if up < 0.5 else (V3((-0.2, 0.6, 0.5)) - ax * V3((-0.2, 0.6, 0.5)).dot(ax)).normalized()
        pn = fd.cross(ax).normalized()
        if pn.x > 0:
            pn = -pn
        K = Y.arms[0].K
        wr = gp - fd * 0.100 * K - pn * 0.024 * K
        lf = V3((0.62, 0.0, 0.78)).normalized()
        lp = V3((0.0, 1.0, 0.0)).cross(lf)
        lw_ = lh - lf * 0.100 * K - lp * 0.024 * K
        nl = tr(lh + V3((0, 0.125, 0))) if have > 0 else A.FAR
        Y.face(jaw=0.10 * dn, lids=0.10, look=(-0.05, -0.30 + 0.1 * up), smile=0.0)
        Y.pose(gx, gy, 0.215, 180, lean=0.10 + 0.05 * dn, nod=0.16, turn=0.34, s=0.80, hands=(wr, lw_), palms=(pn, lp), fingers=(fd, lf))
    else:
        Y.pose(), Y.sit("none")
    st.hammer.matrix_world, st.nail.matrix_world = hm, nl
    # ---- what hangs on the door
    ON = tr((0, A.DY - 0.006, A.HANG))
    st.bowl.third()
    cm = bw = A.FAR
    me = A.FAR
    st.wide.root.matrix_world = ON if w == "inside" else A.FAR
    if w in ("hook", "third", "poof", "four", "well", "loop"):
        cm = ON
    elif w == "hang":
        ld = T(LAND)
        k = 1 - (1 - min(1.0, max(0.0, (t - ld + 1.95) / 1.95))) ** 1.8
        sw = 0.10 * math.exp(-max(0, t - ld) * 1.9) * S(max(0, t - ld) * 9.0)
        off = V3((0.40, -0.34, 0.14)) * (1 - k) + V3((0, -0.05, 0.030)) * (1 - ease(t, ld - 0.14, ld))
        peg = V3((0, A.DY - 0.006, A.PEG))
        cm = tr(off) @ tr(peg) @ rot(sw, 4, "Y") @ tr((0, 0, A.HANG - A.PEG))
        if t < ld - 1.95:
            cm = A.FAR
        lv = ease(t, ld + 0.10, ld + 0.75)
        if t > ld - 1.95 and lv < 1:                            # her hand by the right ear of it
            q = tr(off) @ tr(peg) @ tr((0, 0, A.HANG - A.PEG))
            import bengal as B
            fd, pn = V3((-0.70, 0.50, -0.40)).normalized(), V3((-0.45, 0.05, -0.88))
            at = q @ V3((0.128 + 0.026, -0.010, 0.012)) + V3((0.50, -0.50, 0.05)) * lv
            pn = (pn - fd * pn.dot(fd)).normalized()
            me = B.grip(at - fd * 0.082 - pn * 0.026, fd, pn)
        st.me.set([0.55 - 0.35 * min(1, lv * 5)] * 4, 0.62 - 0.4 * min(1, lv * 5))
    elif w in ("stolen", "own", "done", "nail", "gone"):
        bw = ON
        if w == "stolen":
            cm = tr((0.10, -3.02, A.LANE + 0.066)) @ rot(math.radians(24), 4, "Z") @ rot(math.radians(-63), 4, "X")
        if w == "nail":
            hz = T(BANG)
            b2 = hz + 0.42
            o1 = 0.055 * ease(t, hz - 0.02, hz + 0.03) + 0.060 * ease(t, b2 - 0.02, b2 + 0.03)
            pull = ease(t, hz + 0.88, hz + 1.12)
            if t >= hz - 0.02:
                st.bowl.third(o1 * (1 - pull) if pull < 1 else None, True)
            j = 0.05 * (math.exp(-max(0, t - hz) * 9) * S(max(0, t - hz) * 55) * (t >= hz) + math.exp(-max(0, t - b2) * 9) * S(max(0, t - b2) * 55) * (t >= b2))
            bw = tr((0, A.DY - 0.006, A.PEG)) @ rot(j, 4, "Y") @ rot(0.5 * abs(j), 4, "X") @ tr((0, 0, A.HANG - A.PEG))
        elif w == "gone":
            st.bowl.third(None, True)
    elif day:
        bw = tr((0, A.DY - 0.006, A.HANG))
        st.bowl.third(None, True)
    st.col.root.matrix_world, st.bowl.root.matrix_world = cm, bw
    st.me.place(me)
    # ---- them
    K0, K1, K2 = st.k
    pose = {}
    off = V3((0, -1, 0))
    C = lambda n: (st.wide if w == "inside" else st.col).world(HOLES[n], 0.004)    # noqa: E731
    if w == "well":
        up = ease(t, T("come-0.30"), T("come+0.75"))
        wx, wy = A.WELL
        st.out["lid"].rotation_euler.y = 1.95 * ease(t, a0 + 0.05, T("come-0.1")) ** 1.3 + 0.06 * S(t * 23) * (1 - ease(t, a0, a0 + 0.5))
        hz = A.LANE - 0.46 + 0.36 * up
        rimz = A.LANE + 0.315
        hd = [None, None]
        for i, (d, q) in enumerate(((0.0, (0.05, -0.415)), (0.35, (0.36, -0.22)))):
            k = ease(t, T("come-0.62") + d, T("come-0.30") + d)
            hd[i] = V3((wx + q[0] * (0.62 + 0.38 * ease(k, 0.55, 1)), wy + q[1] * (0.62 + 0.38 * ease(k, 0.55, 1)), rimz + 0.028 - 0.30 * (1 - ease(k, 0, 0.6)) + 0.05 * S(k * PI)))      # up inside, then over the rim
        pose[0] = dict(x=wx - 0.02, y=wy + 0.05, z=hz, heading=28, lean=0.25, nod=0.05, turn=0.30 * S((t - a0) * 1.4) * up, hands=hd, s=S_)
        st.k[0].face(smile=0.35 + 0.5 * ease(t, T("twelve"), T("twelve+0.6")), lids=0.55 * (1 - ease(t, T("come+0.2"), T("come+0.5"))), look=(0.15, 0.05))
        # one is out already, and goes up the steps to the door
        q = (t - a0) * 0.42
        y1 = -2.62 + q * 0.55
        stp = [A.LANE, -0.51, -0.34, -0.17, 0.0]
        lvl = min(4, max(0, int((y1 + 0.10 - (-2.66)) / 0.34) + 1)) if y1 > -2.76 else 0
        pose[1] = dict(x=0.42, y=-2.98 + 0.10 * S(t * 4), z=A.LANE + 0.02 * abs(S(t * 8)), heading=165, lean=0.45, nod=-0.10, turn=0.25 * S(t * 1.7), s=S_)
        del q, y1, stp, lvl
        st.k[1].face(smile=0.6)
    else:
        st.out["lid"].rotation_euler.y = 0.0
    if cave:
        x = 0.26 * S((t - a0) * 5.2)
        st.cave["saw"].location.x = x
        for i, sd_ in enumerate((-1, 1)):
            gx = TX + sd_ * 2.76 + x
            fw = V3((-sd_, 0.10, 0.10))
            h_ = [(V3((gx, 0.15, 0.532 + q)), fw, V3((0, (1, -1)[j] * -sd_, 0))) for j, q in enumerate((0.105, -0.085) if sd_ < 0 else (-0.085, 0.105))]
            body = TX + sd_ * 3.22 + 0.45 * x
            pose[i] = dict(x=body, y=0.12, z=0.0, heading=74 if sd_ < 0 else -74, lean=0.30 + 0.35 * x * sd_ * -1, nod=0.0, turn=-0.30 * sd_ * -1, hold=h_, s=1.5)
            st.k[i].face(jaw=0.12 + 0.10 * S(t * 5.2 + i), smile=0.55, look=(0.2 * -sd_, 0))
        st.dust.set(sawdust(st, t, x), t * 0.5)
        lit(st.cavel[0], (TX - 3.9, -3.2, 0.9), (TX - 0.2, 0, 1.4), (330 if w == "tree" else 150) * flick)
        lit(st.cavel[1], (TX + 3.9, 2.6, 0.7), (TX, 0.4, 1.0), 260 * flick)
        lit(st.cavel[2], (TX + 1.8, -7.2, 4.6), (TX, 0, 1.8), 620)
        if w == "saw":
            lit(st.rim, (TX - 1.9, -2.6, 1.9), (TX - 2.9, 0.1, 0.6), 34, (0.62, 0.77, 1.0), 0.8)
            lit(st.fill, (TX - 2.3, -1.7, 0.2), (TX - 2.9, 0.1, 0.7), 26 * flick, (1.0, 0.56, 0.24), 0.6)
        lit(st.cavel[3], (TX + 3.1, -3.3, 0.7), (TX + 1.0, 0, 0.7), 110 * flick)
    else:
        st.dust.set(None)
    if w == "chimney":
        cx, cy = A.CHIM
        gz = A.ROOF + 0.955
        st.out["chimlamp"].data.energy = 11 * flick
        cough = math.exp(-((t - T("chimney-0.35")) / 0.20) ** 2)
        wv = 0.10 * S(t * 13) * ease(t, a0 + 0.8, a0 + 1.2)
        pose[0] = dict(x=cx + 0.01, y=cy + 0.075, z=gz, heading=22, lean=0.42 - 0.34 * ease(t, a0 + 0.75, a0 + 1.05) - 0.10 * cough, nod=0.55 - 0.55 * ease(t, a0 + 0.75, a0 + 1.05), turn=0.10 + 0.35 * ease(t, a0 + 1.0, a0 + 1.4),
                       tilt=0.10 * S(t * 3), hands=(V3((cx + 0.10 + wv, cy - 0.36, gz + 0.72)) if t > a0 + 0.95 else V3((cx - 0.24, cy - 0.20, gz + 0.07)), V3((cx + 0.285, cy - 0.09, gz + 0.07))), s=S_)
        st.k[0].face(jaw=0.55 * cough + 0.15, lids=0.75 * ease(t, a0 + 0.8, a0 + 1.0), smile=0.0)
        pose[1] = dict(x=cx + 1.35, y=cy + 0.95, z=A.ROOF + 0.02, heading=-62, lean=0.40, nod=-0.15, turn=0.2 * S(t * 2), s=S_)
        st.k[1].face(smile=0.2)
    if w in ("hook", "four", "third", "inside", "poof", "loop"):
        keys = None
        if w == "hook":
            e = T("a1")
            hv = C(3) + off * 0.030
            keys = [(0.0, C(6) + off * 0.006), (e + 2.20, C(6) + off * 0.02), (e + 2.72, C(1), 0.45), (e + 3.22, C(2)), (e + 3.60, C(1), 0.22), (T("v1"), C(1), 0.01), (T("v1+0.82"), C(2)), (T("v1+1.42"), hv, 0.28), (T("v1+1.80"), C(1), 0.26),
                    (T("v1+2.46"), C(2)), (T("v1+3.05"), hv, 0.28), (T("v1_e+0.20"), hv)]
        elif w == "four":
            hv = C(3) + off * 0.026
            keys = [(a0, C(1) + off * 0.03), (T("k1+0.03"), C(1)), (T("k2+0.03"), C(2)), (T("k2+0.42"), hv, 0.24), (T("k4-0.18"), hv), (T("k4+0.04"), C(4), 0.20), (T("k5+0.04"), C(5)), (T("k6+0.04"), C(6))]
        elif w == "third":
            hv = C(3) + off * 0.020
            keys = [(a0, C(2)), (T("but+0.35"), C(2)), (T("holy-0.10"), hv, 0.32), (T("holy+0.75"), hv), (T("holy+1.25"), C(1) + off * 0.05, 0.30)]
        elif w == "loop":                                       # the whole night in three seconds
            keys = [(a0, C(1) + off * 0.02), (a0 + 0.24, C(1), 0.2)] + [(a0 + 0.24 + 0.29 * k, C(1 + k % 2), 0.22) for k in range(1, 12)]
        elif w == "inside":
            keys = [(a0, C(2)), (a0 + 0.55, C(1)), (a0 + 1.10, C(2)), (a0 + 1.60, C(1)), (a0 + 2.10, C(2)), (a0 + 2.7, C(1)), (a0 + 3.3, C(2))]
        else:
            keys = [(a0, C(1)), (T("if+0.25"), C(2)), (T("if+0.75"), C(3))]
        P, _ = path(keys, t, off, 0.045 if w == "four" and T("k4-0.18") < t < T("k4+0.05") else 0.030)
        trem = 0.0
        if w == "hook":
            trem = ease(t, T("v1+1.35"), T("v1+1.45")) * (t < T("v1+1.55")) + (t > T("v1+3.0"))
        elif w == "third":
            trem = ease(t, T("holy-0.10"), T("holy+0.1")) * (1 - ease(t, T("holy+0.75"), T("holy+0.95")))
        elif w == "four":
            trem = ease(t, T("k2+0.36"), T("k2+0.50")) * (t < T("k4-0.18"))
        P = P + V3((0.0022 * S(t * 47), 0.0015 * S(t * 61), 0.0022 * S(t * 53))) * trem
        # its head: looks where it points; at the start and the end it looks at us
        at = 0.0
        if w == "hook":
            at = 1 - ease(t, T("something+0.55"), T("something+1.15"))
        elif w == "four":
            at = ease(t, T("k6+0.12"), T("end-0.18"))
        jaw = BI.talk(st.W, t) * 1.1
        gr = 0.25
        if w in ("hook", "four"):
            gr = 0.15 + 0.85 * at
        elif w == "third":
            gr = 0.0
        if w == "inside":                                       # its right eye comes up to the metal, from hole to hole
            kw = dict(x=0, y=-0.5, z=0, heading=180, lean=0.10, nod=0.0, turn=0.0, tilt=0.10 * S(t * 1.1), s=S_)
            st.k[0].pose(t=t, **kw)
            st.sc.view_layers[0].update()
            e = st.k[0].eyes[0].matrix_world.translation
            sw = ease(t, a0 + 1.5, a0 + 1.9) - ease(t, a0 + 2.9, a0 + 3.3)
            g = V3((-0.018 + 0.036 * sw, -0.072 + 0.006 * S(t * 1.5), 0.806 + 0.008 * S(t * 2.2)))
            kw.update(x=g.x - e.x, y=-0.5 + g.y - e.y, z=g.z - e.z, point=(0, P, V3((0.10, 0.90, 0.42))))
            pose[0] = kw
            st.k[0].face(jaw=0.05, smile=0.2, lids=0.05, look=(0.12 * S(t * 2.4), 0.0))
        elif w != "poof":
            pose[0] = dict(x=GX, y=GY, z=DS, heading=GH, lean=0.28 + 0.02 * S(t * 2.1), nod=-0.24 + 0.16 * at, turn=0.12 + 0.07 * S(t * (1.3 if w != "loop" else 11)) * (1 - at) - 0.76 * at, tilt=0.14 * at + (0.05 * S(t * 10.8) if w == "loop" else 0), point=(1, P, V3(FD)), s=S_)
            st.k[0].face(jaw=jaw, smile=gr, lids=0.10 * (1 - at) + 0.25 * trem, look=(0.16 * (1 - at) - 0.10 * at, 0.16 * (1 - at)))
        else:
            bm = T(BOOM1)
            say_ = ease(t, T("if+0.45"), T("if+0.62")) * (1 - ease(t, T("if+0.95"), T("if+1.10")))
            fear = ease(t, T("if+1.05"), T("if+1.25"))
            if t < bm + 0.06:
                pose[0] = dict(x=GX, y=GY, z=DS, heading=GH, lean=0.28, nod=-0.22 + 0.14 * fear, turn=0.12 - 0.62 * fear, point=(1, P, V3(FD)), s=S_)
                st.k[0].face(jaw=0.65 * say_ + 0.25 * fear, smile=0.45 * say_, lids=-0.25 * fear, look=(-0.2 * fear, 0))
            cl = ease(t, bm + 0.16, bm + 0.42)
            jump = 0.05 * S(PI * min(1, max(0, (t - bm) / 0.28))) if t > bm else 0
            q = dict(x=0.48, y=-0.38, z=DS + jump, heading=-66, lean=0.28 - 0.10 * cl, nod=-0.08, turn=0.02 + 0.45 * ease(t, bm + 0.9, bm + 1.3), s=S_)
            st.k[1].pose(t=t, **q)
            st.sc.view_layers[0].update()
            mth = st.k[1].g.matrix_world @ V3((0, -0.105, -0.052))
            q["hands"] = (mth + V3((0.035, -0.045, -0.075)) if cl > 0.02 else None, mth + V3((0.045, 0.060, -0.085)) if cl > 0.02 else None)
            if 0.02 < cl < 1:
                R0 = tr((q["x"], q["y"], q["z"])) @ rot(math.radians(q["heading"]), 4, "Z")
                q["hands"] = tuple((R0 @ V3(((-1, 1)[i] * 0.19, -0.21, 0.41))).lerp(q["hands"][i], cl) for i in (0, 1))
            pose[1] = q
            st.k[1].face(jaw=0.35 * (1 - cl) * (t > T("if+0.5")), lids=-0.3 * (t > bm), look=(0.0 if t < bm + 1.0 else 0.35 * S((t - bm) * 5), 0))
            burst(st, t - bm, V3((-0.40, -0.34, 0.42)), cam)
    if w not in ("poof", "gone"):
        st.smoke.hide(), st.spark.set(None)
    if w in ("stolen", "own", "done"):
        two = [st.bowl.world(k, 0.004) for k in (0, 1)]
        if w == "done":
            keys = [(a0, two[0] + off * 0.03), (T("g1+0.03"), two[0]), (T("g2+0.03"), two[1]), (T("done-0.1"), two[1] + off * 0.05, 0.22), (T("done+0.5"), V3((0.20, -0.20, 0.92)), 0.35)]
        else:
            keys = [(a0, two[0] + off * 0.02), (a0 + 0.5, two[1] + off * 0.02), (a0 + 1.0, two[0] + off * 0.02), (a0 + 1.6, two[1] + off * 0.02), (T("only-0.15"), V3((-0.30, -0.42, 0.62)), 0.45)]
        P, _ = path(keys, t, off)
        at = ease(t, T("done+0.02"), T("done+0.45")) if w == "done" else 0.0
        pose[0] = dict(x=GX - 0.02, y=GY, z=DS, heading=GH, lean=0.28 + 0.02 * S(t * 2.1), nod=-0.24 + 0.16 * at, turn=0.12 + 0.07 * S(t * 1.3) * (1 - at) - 0.76 * at, tilt=0.12 * at, point=(1, P, V3(FD)) if w != "stolen" and not (w == "own" and t > T("only-0.35")) else None, s=S_)
        st.k[0].face(jaw=BI.talk(st.W, t) * 1.1, smile=0.35 + 0.65 * at, look=(-0.10 * at, 0.08))
        nd = 0.10 * S(t * 7) * at
        pose[1] = dict(x=0.50, y=-0.38, z=DS, heading=-66, lean=0.30, nod=-0.16 + nd, turn=0.08 * S(t * 1.1 + 1) + (0.75 * (1 + 0.1 * S(t * 2)) if w == "stolen" else 0.0), s=S_)
        st.k[1].face(smile=0.5 + 0.4 * at, lids=0.1)
        if w == "own":
            del pose[1]
        if w == "stolen":
            pose[2] = dict(x=-0.62, y=-1.50, z=-0.17, heading=24, lean=0.26, nod=0.06, turn=0.14 * S(t * 1.4), tilt=0.12, s=S_)
            st.k[2].face(smile=0.5)
    if w == "gone":
        bm = T(BOOM)
        two = [st.bowl.world(k, 0.004) for k in (0, 1, 2)]
        src = st.bowl.world(2, 0.012)
        keys = [(a0, two[0] + off * 0.04), (T("h1+0.03"), two[0]), (T("h2+0.03"), two[1]), (T("h2+0.62"), two[2] + off * 0.035, 0.34), (T("h3+0.02"), two[2] + off * 0.006, 0.2)]
        P, _ = path(keys, t, off)
        fear = ease(t, T("h3+0.10"), T("h3+0.30"))
        th = ease(t, T("h2+0.30"), T("h2+0.62"))                # it looks into the new hole
        if t < bm + 0.05:
            pose[0] = dict(x=GX, y=GY, z=DS, heading=GH, lean=0.28 + 0.06 * th, nod=-0.20 + 0.06 * th, turn=0.10 - 0.10 * fear, tilt=0.16 * th, point=(1, P, V3(FD)), s=S_)
            st.k[0].pose(t=t, **pose[0])
            st.sc.view_layers[0].update()
            st.k[0].face(jaw=BI.talk(st.W, t) * 1.1 + 0.3 * fear, smile=0.5 * (1 - th), lids=0.15 * th * (1 - fear) - 0.35 * fear, look=(0.14, 0.12))
        dst = V3(st.k[0].eye()) if t < bm + 0.05 else src + V3((-0.22, -0.62, -0.16))
        lit(st.spot, src, dst, 9 * flick)
        st.beam(src, dst, 0.007, 0.050 if t < bm + 0.05 else 0.085, 0.50 * flick)
        burst(st, t - bm, V3((-0.38, -0.36, 0.42)), cam)
        v = t - bm - 0.30                                       # the other one does not wait to be asked
        r = max(0.0, v)
        hop = 0.22 * abs(S(PI * min(3, r * 2.6)))
        y1 = -0.38 - 1.0 * r * r
        pose[1] = dict(x=0.50 + 0.35 * r + 1.5 * r * r, y=y1, z=DS + hop, heading=-66 - 170 * ease(v, 0.0, 0.30) * -1, lean=0.30, nod=-0.10, turn=-0.05 - 0.25 * fear * (v < 0), s=S_)
        st.k[1].face(jaw=0.35 * (t > bm), smile=0.3 * (t < T("h2+0.5")), lids=-0.35 * (t > bm), look=(0.0, 0.0))
    elif w == "nail" and t > T(BANG + "+1.12"):
        src = st.bowl.world(2, 0.010)
        st.beam(src, src + V3((0.10, -1.0, 0.05)), 0.007, 0.075, 0.40 * ease(t, T(BANG + "+1.10"), T(BANG + "+1.20")))
    else:
        st.beam(k=0)
    for i, k in enumerate(st.k):
        if i in pose:
            k.pose(t=t + 1.7 * i, **pose[i])
        else:
            k.hide()
    # ---- a little help for the dark sides
    if w in ("hook", "four", "third", "done", "own", "inside", "loop"):
        lit(st.fill, (0.10, -0.95, 0.16), (-0.25, -0.25, 0.62), 5.5 * flick, (1.0, 0.58, 0.27), 0.5)
        lit(st.rim, (0.45, -1.45, 1.65), (-0.2, -0.3, 0.65), 15 if w != "loop" else 5, (0.62, 0.77, 1.0), 0.45)
    elif w == "poof":
        lit(st.fill, (0.05, -1.15, 0.18), (0.0, -0.3, 0.60), 7 * flick, (1.0, 0.58, 0.27), 0.6)
        lit(st.rim, (0.10, -1.75, 1.75), (0.0, -0.3, 0.6), 18, (0.62, 0.77, 1.0), 0.5)
        k = max(0, t - T(BOOM1))
        if t >= T(BOOM1):
            st.bang.matrix_world, st.bang.data.energy = tr((-0.34, -0.46, 0.50)), 30 * math.exp(-k * 7)
    elif w == "gone":
        lit(st.rim, (0.30, -1.55, 1.60), (0.0, -0.3, 0.65), 11, (0.62, 0.77, 1.0), 0.45)
        lit(st.fill, (0.05, -0.95, 0.16), (0.0, -0.25, 0.62), 4.0 * flick, (1.0, 0.58, 0.27), 0.5)
        k = max(0, t - T(BOOM))
        if t >= T(BOOM):
            st.bang.matrix_world, st.bang.data.energy = tr((-0.34, -0.46, 0.50)), 30 * math.exp(-k * 7)
    elif w == "nail":
        lit(st.rim, (-0.45, -0.75, 1.35), (0, 0, 0.8), 9, (0.70, 0.82, 1.0), 0.4)
        lit(st.fill, (0.55, -0.75, 0.45), (0, 0, 0.8), 2.4 * flick, (1.0, 0.56, 0.24), 0.4)
    elif w == "well":
        lit(st.rim, (-2.2, -2.6, 0.9), (-0.95, -3.5, -0.2), 16, (0.55, 0.72, 1.0), 0.7)
        lit(st.fill, (0.10, -4.9, 0.35), (-0.95, -3.55, -0.10), 14, (0.70, 0.80, 1.0), 0.6)
    elif w == "stolen":
        lit(st.rim, (-1.1, -3.6, 0.35), (0.1, -3.0, -0.6), 6, (0.60, 0.75, 1.0), 0.5)
        lit(st.fill, (0.10, -2.00, 0.95), (0, -0.4, 0.5), 16, (0.75, 0.84, 1.0), 0.5)
    elif w == "chimney":
        lit(st.fill, (-0.20, -0.75, 4.7), (-1.25, 1.1, 4.5), 26, (0.66, 0.79, 1.0), 0.7)
    elif w == "hang":
        lit(st.rim, (-0.80, -0.75, 1.55), (0, 0, 0.85), 7, (0.62, 0.77, 1.0), 0.4)
        lit(st.fill, (0.65, -0.55, 0.30), (0, 0, 0.8), 1.8 * flick, (1.0, 0.56, 0.24), 0.4)
    # the eyes shine a little more where there is nothing else to see
    st.g["eyeb"].inputs["Emission Strength"].default_value = {"hang": 1.5, "well": 0.85, "stolen": 0.9, "tree": 0.9, "saw": 0.7}.get(w, 0.60)
    # ---- smoke from the chimney, and from what is left on the step
    if w == "chimney":
        cx, cy = A.CHIM
        for k in range(16):
            v = ((t * 0.55 + k / 16) % 1.0)
            at = V3((cx + 0.10 * S(k * 2.4 + t) * (0.4 + v) + 0.25 * v * v, cy - 0.02 + 0.08 * S(k * 1.7) * (0.4 + v), A.ROOF + 0.95 + 1.55 * v))
            hot = math.exp(-v * 7)
            st.plume.set(k, at, cam, 0.16 + 0.42 * v, 0.62 * S(PI * min(1, v * 1.1 + 0.06)) ** 0.8, (0.115 + 0.55 * hot, 0.135 + 0.20 * hot, 0.190 + 0.02 * hot), t * 0.4)
    else:
        st.plume.hide()
    if day:
        fade = 1 - 0.55 * u
        st.printg.inputs["Emission Strength"].default_value = 1.5 * fade * (1 + 0.25 * S(t * 7) * S(t * 3.1))
        for k in range(7):
            e = PRINTS[k % 2]
            v = (t * 0.40 + k / 7) % 1.0
            st.reek.set(k, V3((e[0] + 0.03 * S(t * 1.7 + k * 2) * v, e[1], 0.02 + 0.42 * v)), cam, 0.035 + 0.11 * v, 0.34 * fade * S(PI * min(1, v + 0.05)), (0.62, 0.58, 0.60), t * 0.3)
    else:
        st.reek.hide()
    for e in st.prints:
        e.location.z = 0.0090 if day or w == "again" else -30
    # the nail comes through the door, and the camera feels it
    if w == "nail":
        j = sum(math.exp(-(t - q) * 9) * S((t - q) * 70) for q in (T(BANG), T(BANG) + 0.42) if t >= q)
        st.cam_o.matrix_world = st.cam_o.matrix_world @ rot(0.010 * j, 4, "X") @ rot(0.006 * j, 4, "Y")
    st.halo(V3((0, 0, 0)), cam, 0.1, 0.0)


def burst(st, v, at, cam):
    """Gone: a clap of smoke with sparks in it that rises and thins out. v: seconds since."""
    import numpy as np
    from mathutils import Vector
    if v < -0.02:
        st.smoke.hide(), st.spark.set(None)
        return
    v = max(0.0, v)
    g = 1 - math.exp(-v * 6.5)
    rng = random.Random(3)
    for k in range(15):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 0.7), rng.gauss(0.15, 0.9))).normalized()
        c = at + d * (0.10 + 0.34 * g * rng.uniform(0.6, 1.1)) + Vector((0, 0, 0.30 * v * rng.uniform(0.5, 1.2)))
        c.y = min(c.y, -0.22)
        hot = math.exp(-v * 6)
        a = min(1, v / 0.05 + 0.4) * math.exp(-max(0, v - 0.18) * rng.uniform(1.9, 3.2)) * 1.15
        st.smoke.set(k, c, cam, 0.17 + 0.20 * g + 0.10 * v, a, (0.30 + 0.65 * hot, 0.32 + 0.20 * hot, 0.40 - 0.10 * hot), v * 0.8)
    r = st.spark.r
    n = st.spark.n
    q = np.random.default_rng(4).normal(size=(n, 3))
    q /= np.linalg.norm(q, axis=1)[:, None]
    p = np.array(at) + q * (0.08 + 0.55 * r[:, :1] * (1 - math.exp(-v * 5))) + np.array([0, 0, 1.0]) * (0.35 * v * (0.3 + r[:, 1:2])) + 0.03 * np.sin(v * 6 + r * 20)[:, :3]
    p[:, 1] = np.minimum(p[:, 1], -0.03)
    st.spark.set(p if v < 1.9 else None, v)
    st.sparkb.inputs["Emission Strength"].default_value = 6.0 * math.exp(-v * 1.5)


def sawdust(st, t, x):
    """What the saw throws out on both sides of the cut."""
    import numpy as np
    r = st.dust.r
    v = (t * 1.35 + r[:, 0]) % 1.0
    s = np.where(r[:, 1] > 0.5, 1.0, -1.0)
    px = TX + s * (2.02 + 0.10 * r[:, 2] + 0.55 * v * (0.3 + r[:, 3]))
    pz = 0.53 + 0.25 * v * r[:, 2] - 1.15 * v * v
    return np.stack([px, 0.18 - 0.30 * v * (r[:, 3] - 0.2) + 0.10 * r[:, 2], np.maximum(pz, 0.02)], 1)


GX, GY, GH = -0.44, -0.35, 74              # where it crouches and which way it faces
FD = (0.74, 0.46, 0.46)                    # how its finger lies when it counts
PRINTS = ((-0.330, -0.192, 74), (-0.430, -0.542, 74))   # where its hooves were
SIT = -14                                  # her chair, half to the fire and half to us


def focus(st, f):
    from mathutils import Vector
    w, *_ = shot(st.T, f["t"])
    c, T, t = f["cam"].translation, st.T, f["t"]
    P = {"hook": (-0.10, -0.25, 0.74), "four": (-0.10, -0.25, 0.74), "loop": (-0.10, -0.15, 0.80), "well": (-0.95, -3.75, -0.05), "saw": (TX - 2.6, -0.1, 0.6), "tree": (TX, -1.6, 1.0), "chimney": (-1.25, 0.95, 4.4), "hang": (0, 0.0, 0.85), "inside": (-0.02, -0.06, 0.80), "third": (0.0, 0.0, 0.88),
         "poof": (0.05, -0.50, 0.65), "room": (X - 0.4, 0.8, 0.8), "bed": (X + DX, RD, 0.2), "stop": (X + DX, RD, 0.05), "eyes": (X - 0.90, 0.30, 1.28), "stolen": (0.10, -3.0, -0.55), "own": (0, 0, 0.82), "done": (-0.12, -0.25, 0.78), "latch": (X + DX - 0.36, RD + 0.16, 1.02),
         "hammer": (X + DX, RD - 0.25, 0.95), "nail": (0, 0.04, 0.80), "gone": (-0.12, -0.25, 0.76), "dawn": (-0.38, -0.31, 0.02), "again": (X - 0.1, 0.9, 0.8)}[w]
    if w == "stolen":
        k = ease(t, T("b2+1.3"), T("b2+2.0"))
        return max(0.2, (Vector(P) - c).length * (1 - k) + (Vector((0, -0.4, 0.6)) - c).length * k)
    return max(0.06, (Vector(P) - c).length)


def movers(st):
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    hair = ("k_bodyfur", "k_legfur", "k_headfur", "k_armfur", "k_tailfur", "k_goatee", "k_eartuft")
    out = {f"kalli{i}": [o for o in k.meshes() if not o.name.startswith(hair)] for i, k in enumerate(st.k)}
    ya = st.ya
    out["yaya"] = [o for r in (ya.root, *[e for a in ya.arms for e in (a.u, a.f, a.h)]) for o in mesh(r) if not o.name.startswith(("y_hairm", "y_fringe"))]
    out.update(colander=mesh(st.col.root), bowl=mesh(st.bowl.root), hammer=mesh(st.hammer), hand=mesh(st.me.root))
    return out, (*hair, "y_hairm", "y_fringe", "a_smoke", "a_reek", "a_plume", "a_sparks", "a_sawdust", "a_glint", "abeam", "a_stars", "e_moon", "e_halo", "room_flame", "room_foot", "print", "anail", "Plane", "Cube", "cave_heap", "isle_basil")


HOOK = look((0.26, -1.24, 0.84), (-0.135, -0.10, 0.70), 28)
ROOM = look((X + 0.66, -1.90, 1.10), (X - 0.10, 1.3, 0.78), 22)

# one claw on tin: when it can be heard, and how it sounds through a door
TAP = dict(loop=False, fadein=0.002, fade=0.05, start=0.252)
FAR_ = dict(TAP, lp=1100)
TAPS = [("tin_tap", a, a + "+0.17", g, TAP) for a, g in (("a1+2.70", 0.55), ("a1+3.20", 0.55), ("a1+3.60", 0.50), *((f"start+{0.94 + 0.29 * k:.2f}", 0.42) for k in range(11)), ("v1", 0.40), ("v1+0.80", 0.40), ("v1+1.78", 0.40), ("v1+2.44", 0.40), *((f"a5+{x:.2f}", 0.55) for x in (0.27, 0.82, 1.32, 1.82, 2.42, 3.02)),
                                                         ("if+0.23", 0.5), ("if+0.73", 0.6), ("g1", 0.5), ("g2", 0.5), ("h1", 0.5), ("h2", 0.5), ("k1", 0.5), ("k2", 0.5), ("k4", 0.6), ("k5", 0.5), ("k6", 0.5))]
TAPS += [("tin_tap", a, a + "+0.17", 0.75, FAR_) for a in [f"a6+{0.55 + 0.62 * i + 0.40 * (i // 2):.2f}" for i in range(2)] + [f"used+{-0.10 + 0.62 * i + 0.40 * (i // 2):.2f}" for i in range(5)] + [f"c3+{0.30 + 0.62 * i + 0.40 * (i // 2):.2f}" for i in range(6)]]

EP = dict(
    slug="kalli", look="aegean", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True,
    camera=[
        (0, *HOOK), ("something+1.2", *HOOK), ("v1", *look((0.24, -1.06, 0.88), (-0.125, -0.08, 0.76), 29)), ("a2-0.28", *look((0.22, -0.96, 0.89), (-0.12, -0.06, 0.78), 30)),
        ("a2-0.28", *look((-0.15, -5.35, 0.02), (-0.80, -3.30, -0.18), 27, "cut")), ("a3-0.22", *look((-0.28, -5.05, -0.02), (-0.85, -3.35, -0.12), 28)),
        ("a3-0.22", *look((TX - 1.45, -3.60, 1.10), (TX - 2.42, 0.0, 0.72), 30, "cut")), ("holds-0.52", *look((TX - 1.30, -3.80, 1.10), (TX - 2.25, 0.0, 0.72), 29)),
        ("holds-0.52", *look((TX + 0.35, -6.3, 1.05), (TX, 0, 1.55), 22, "cut")), ("a4-0.28", *look((TX + 0.35, -7.9, 1.00), (TX, 0, 3.35), 20)),
        ("a4-0.28", *look((-0.30, -0.95, 4.10), (-1.22, 1.1, 4.42), 27, "cut")), ("and4-0.20", *look((-0.36, -0.80, 4.12), (-1.22, 1.1, 4.45), 28)),
        ("and4-0.20", *look((-0.34, -0.92, 1.00), (0.06, 0.05, 0.86), 30, "cut")), ("a5-0.28", *look((-0.28, -0.76, 0.98), (0.02, 0.05, 0.83), 31)),
        ("a5-0.28", *look((0.0, 0.086, 0.806), (0.0, -0.30, 0.806), 17, "cut")), ("but-0.24", *look((0.0, 0.078, 0.806), (0.0, -0.30, 0.806), 17)),
        ("but-0.24", *look((0.16, -0.94, 0.90), (-0.145, -0.08, 0.755), 32, "cut")), ("if-0.28", *look((0.14, -0.86, 0.90), (-0.135, -0.08, 0.77), 33)),
        ("if-0.28", *look((0.05, -1.75, 0.82), (0.02, -0.30, 0.62), 27, "cut")), ("a6-0.32", *look((0.09, -1.58, 0.80), (0.06, -0.30, 0.62), 28)),
        ("a6-0.32", *ROOM, "cut"), ("start+0.70", *look((X + 0.63, -1.76, 1.08), (X - 0.10, 1.3, 0.76), 22)),
        ("start+0.70", *look((0.10, -1.42, 0.90), (-0.09, -0.06, 0.74), 29, "cut")), ("used-0.25", *look((0.08, -1.28, 0.91), (-0.09, -0.06, 0.76), 29)),
        ("used-0.25", *look((X + 0.60, -1.62, 0.86), (X + 0.58, 1.5, 0.42), 25, "cut")), ("b1-0.28", *look((X + 0.60, -1.55, 0.85), (X + 0.60, 1.5, 0.40), 26)),
        ("b1-0.28", *look((X + DX - 0.16, 0.62, 0.21), (X + DX, RD + 0.1, 0.13), 26, "cut")), ("stopped+0.75", *look((X + DX - 0.10, 0.88, 0.17), (X + DX, RD + 0.1, 0.10), 27)),
        ("stopped+0.75", *look((X - 1.14, -0.32, 1.27), (X - 0.68, 0.25, 1.25), 42, "cut")), ("b2-0.24", *look((X - 1.11, -0.27, 1.27), (X - 0.64, 0.23, 1.25), 42)),
        ("b2-0.24", *look((0.30, -3.72, -0.50), (0.03, -1.2, 0.02), 24, "cut")), ("they-0.24", *look((0.34, -3.95, -0.36), (0.02, -1.0, 0.18), 24)),
        ("they-0.24", *look((0.16, -1.10, 0.88), (0.0, 0.05, 0.80), 30, "cut")), ("v2-0.30", *look((0.09, -0.62, 0.84), (0.0, 0.05, 0.80), 32)),
        ("v2-0.30", *look((0.06, -1.24, 0.86), (0.0, -0.10, 0.73), 27, "cut")), ("b3-0.26", *look((0.05, -1.14, 0.86), (0.0, -0.10, 0.73), 28)),
        ("b3-0.26", *look((X + DX - 0.02, RD - 0.26, 1.12), (X + DX - 0.33, RD + 0.18, 1.01), 34, "cut")), ("c1-0.30", *look((X + DX - 0.05, RD - 0.21, 1.11), (X + DX - 0.33, RD + 0.18, 1.02), 36)),
        ("c1-0.30", *look((X - 0.50, RD - 0.27, 1.13), (X + DX + 0.02, RD - 0.33, 0.97), 25, "cut")), ("hit-0.10", *look((X - 0.38, RD - 0.23, 1.10), (X + DX + 0.02, RD - 0.27, 0.95), 26)),
        ("hit-0.10", *look((0.40, -0.34, 0.86), (0.015, 0.02, 0.795), 33, "cut")), ("v3-0.22", *look((0.37, -0.31, 0.85), (0.010, 0.01, 0.790), 34)),
        ("v3-0.22", *look((0.05, -1.24, 0.86), (0.0, -0.10, 0.72), 27, "cut")), ("h3+0.3", *look((-0.02, -1.08, 0.84), (-0.05, -0.12, 0.73), 28)), ("c2-0.36", *look((0.02, -1.16, 0.84), (0.0, -0.14, 0.70), 27)),
        ("c2-0.36", *look((0.30, -2.10, 1.05), (-0.06, -0.10, 0.46), 27, "cut")), ("burned-0.2", *look((-0.08, -1.18, 0.66), (-0.34, -0.30, 0.05), 28)), ("c3-0.30", *look((-0.14, -1.02, 0.56), (-0.36, -0.31, 0.02), 29)),
        ("c3-0.30", *ROOM, "cut"), ("hear", *look((X + 0.60, -1.35, 1.05), (X + 0.10, 1.3, 0.72), 24)), ("v4-0.26", *look((X + 0.58, -0.85, 0.95), (X + 0.36, 1.5, 0.50), 25)),
        ("v4-0.26", *look((0.22, -0.96, 0.89), (-0.12, -0.06, 0.78), 30, "cut")), ("k6+0.1", *look((0.24, -1.06, 0.88), (-0.125, -0.08, 0.76), 29)), ("end", *HOOK),
    ],
    mix=[
        *TAPS,
        ("island_night", 0, "a3-0.22", 0.42, dict(fade=0.15)), ("snicker", 0.02, 0.62, 0.42, dict(loop=False, fadein=0.01, fade=0.15)),
        ("lid_lift", "a2-0.20", "a2+2.4", 0.70, dict(loop=False, fadein=0.05, start=0.9)), ("claw_bed", "come-0.45", "come+0.9", 0.35, dict(loop=False, fadein=0.02)), ("snicker", "twelve+0.75", "a3-0.25", 0.45, dict(loop=False, fadein=0.02, start=0.55)),
        ("two_saw", "a3-0.22", "a4-0.28", 0.62, dict(fade=0.06, fadein=0.05)), ("hearth", "a3-0.22", "a4-0.28", 0.20, dict(fade=0.05)),
        ("island_night", "a4-0.28", "a6-0.32", 0.44, dict(fade=0.15, start=2.0)), ("hearth", "a4-0.28", "and4-0.20", 0.40, dict(fade=0.08, start=2.0)), ("horse_breath", "chimney-0.45", "chimney+0.6", 0.32, dict(loop=False, fadein=0.02, rate=1.7)),
        ("tongs_take", LAND + "-0.06", LAND + "+0.9", 0.55, dict(loop=False, fadein=0.004, start=0.40)), ("poof", BOOM1 + "-0.02", BOOM1 + "+1.7", 1.15, dict(loop=False, fadein=0.003, start=0.21)),
        ("hearth", "a6-0.32", "start+0.70", 0.50, dict(fade=0.05)), ("island_night", "start+0.70", "used-0.25", 0.40, dict(fade=0.05, start=5.0)), ("hearth", "used-0.25", "stopped-0.05", 0.50, dict(fade=0.3, start=2.0)), ("old_sleep", "used-0.25", "b1-0.35", 0.40, dict(fade=0.2)), ("hearth", "stopped-0.05", "b2-0.24", 0.20, dict(fade=0.05, start=3.0)), ("breath_in", "stopped+0.90", "b2-0.25", 0.45, dict(loop=False, fadein=0.03)),
        ("island_night", "b2-0.24", "b3-0.26", 0.44, dict(fade=0.05, start=4.0)), ("snicker", "b2+0.10", "b2+1.5", 0.30, dict(loop=False, lp=2400)), ("snicker", "done+0.72", "b3-0.26", 0.75, dict(loop=False, fadein=0.01)),
        ("hearth", "b3-0.26", "hit-0.10", 0.40, dict(fade=0.03, start=5.0)), ("latch_door", "latch-0.06", "latch+0.45", 0.55, dict(loop=False, fadein=0.004, fade=0.1, start=0.75)), ("wood_bolt", "lift-0.05", "c1-0.32", 0.75, dict(loop=False, fadein=0.02)),
        ("tongs_take", "hammer-0.42", "hammer+0.7", 0.40, dict(loop=False, fadein=0.01, rate=0.9)), ("tongs_take", "nail-0.52", "nail+0.4", 0.30, dict(loop=False, fadein=0.01, rate=1.5)), ("breath_in", "nail+0.35", "hit-0.12", 0.40, dict(loop=False, fadein=0.03)),
        ("nail_blow", BANG + "-0.012", BANG + "+0.40", 1.30, dict(loop=False, fadein=0.001, fade=0.02, start=0.075)), ("nail_blow", BANG + "+0.408", BANG + "+1.3", 1.35, dict(loop=False, fadein=0.001, fade=0.2, start=0.475)),
        ("blade_wall", BANG + "+0.86", BANG + "+1.5", 0.45, dict(loop=False, fadein=0.01)), ("island_night", "hit-0.10", "c2-0.36", 0.34, dict(fade=0.1, start=1.0)),
        ("poof", BOOM + "-0.02", BOOM + "+1.8", 1.20, dict(loop=False, fadein=0.003, start=0.21)), ("scamper", BOOM + "+0.30", "c2-0.30", 0.85, dict(loop=False, fadein=0.01)),
        ("dawn", "c2-0.36", "c3-0.30", 0.62, dict(fade=0.1)), ("church_bell", "c2-0.10", "c3-0.32", 0.34, dict(loop=False, fade=0.4)), ("hearth", "burned-0.3", "c3-0.30", 0.20, dict(fade=0.1, start=6.0)),
        ("hearth", "c3-0.30", "v4-0.26", 0.46, dict(fade=0.05, start=1.0)), ("island_night", "v4-0.26", "end", 0.46, dict(fade=0.03, start=3.0)), ("snicker", "k6+0.55", "end", 0.45, dict(loop=False, fadein=0.02, start=0.70)),
    ],
    sound=dict(drone=[(0, 0.7), ("counting", 1.0), ("v1", 0.9), ("a2", 0.45), ("a3", 0.7), ("holds", 1.2), ("a4", 0.4), ("a5", 0.6), ("but", 1.0), ("gone", 1.2), ("gone+0.1", 0.2), ("a6", 0.15), ("b1", 0.4), ("stopped", 0.9), ("stopped+0.15", 0.05), ("stopped+0.9", 0.5), ("b2", 0.6),
                      ("only", 1.0), ("v2", 0.8), ("done", 1.3), ("b3", 0.9), ("lift", 1.5), ("c1", 0.7), ("nail", 1.1), ("hit-0.12", 1.4), ("hit", 0.2), ("v3", 0.6), ("h3", 1.4), (BOOM + "+0.05", 0.1), ("c2", 0.1), ("c3", 0.4), ("hear", 0.9), ("v4", 0.8), ("k4", 1.2), ("k6", 1.5), ("end", 1.6)],
               booms=[("holds-0.50", 0.36), (BOOM1, 0.30), ("own-0.05", 0.30), ("done-0.05", 0.34), ("k4-0.02", 0.42)], heart=[("but", "gone-0.1"), ("stopped+0.8", "b2-0.3"), ("lift", "nail"), ("h2+0.3", "h3+0.4")]),
    say=[
        dict(id="a1", text="There's something on my grandmother's doorstep. And it's counting.", pre=0.35, post=0.45, marks={"something": "something", "counting": "counting"}),
        dict(id="v1", text="One... two... One... two...", voice="kalli", post=0.45),
        dict(id="a2", text="In Greece, they come up from under the ground, for the twelve nights of Christmas.", post=0.35, marks={"come": "come", "twelve": "twelve"}),
        dict(id="a3", text="The rest of the year, they're down there, sawing at the tree that holds up the world.", post=0.5, marks={"sawing": "sawing", "holds": "holds"}),
        dict(id="a4", text="You keep the fire lit, so they can't come down the chimney. And on the door... you hang a colander.", post=0.5, marks={"chimney": "chimney", "and4": "and", "hang": "hang"}),
        dict(id="a5", text="They can't walk past it. They have to count the holes. But three is a holy number. If they say it... they're gone.", post=0.9, marks={"have": "have", "but": "but", "holy": "holy", "if": "if", "gone": "gone"}),
        dict(id="a6", text="So all night long, they start again. One, two. One, two. I used to fall asleep to it.", post=0.6, marks={"start": "start", "used": "used", "asleep": "asleep"}),
        dict(id="b1", text="But last year, on the twelfth night... it stopped.", post=1.1, marks={"stopped": "stopped"}),
        dict(id="b2", text="Our colander was at the bottom of the steps. They had hung up their own. And it only had two holes.", post=0.7, marks={"they": "they", "own": "own", "only": "only", "two": "two"}),
        dict(id="v2", text="One. Two. Done.", voice="kalli", post=0.8, marks={"g1": "one", "g2": "two", "done": "done"}),
        dict(id="b3", text="And the latch began to lift.", post=0.9, marks={"latch": "latch", "lift": "lift"}),
        dict(id="c1", text="My grandmother got a hammer. And one long nail.", post=0.5, marks={"hammer": "hammer", "nail": "nail"}),
        dict(id="hit", hold=1.7),
        dict(id="v3", text="One. Two... Three?", voice="kalli", post=1.7, marks={"h1": "one", "h2": "two", "h3": "three"}),
        dict(id="c2", text="In the morning, there were two hoofprints, burned into the step.", post=0.9, marks={"burned": "burned"}),
        dict(id="c3", text="Tonight is the twelfth night again. And I can hear it counting.", post=0.6, marks={"hear": "hear"}),
        dict(id="v4", text="One. Two... Four. Five. Six.", voice="kalli", post=0.35, marks={"k1": "one", "k2": "two", "k4": "four", "k5": "five", "k6": "six"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

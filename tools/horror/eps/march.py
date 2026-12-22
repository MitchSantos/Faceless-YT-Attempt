"""Nightmare Minutes EP22, decision: This One Is Mine (the Night Marchers, Hawaii). No gore; nobody is hurt on screen.
Hawaiian belief, told with respect: the huaka'i po, a procession of old warriors with torches, drums and conch shells, still walks its paths at night.
Do not look, lie down; and if one of your own family walks with them, you are safe. The camper, the grandmother's voice and the flower are ours."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

SP = 0.85                                                       # how fast they walk
N = 11


def look(p, q, ln, *cut, turns=0):
    """Camera key from a place and the point it looks at."""
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 * turns, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(t, *keys):
    """Smooth lines through (time, value)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = (t - a) / (b - a)
            return x + (y - x) * u * u * (3 - 2 * u)
    return keys[-1][1]


# (from, until, name of the shot)
SHOTS = (("0", "a2-0.30", "hook"), ("a2-0.30", "midnight-0.35", "camp"), ("midnight-0.35", "a3-0.30", "tent"), ("a3-0.30", "none-0.30", "ridge"), ("none-0.30", "a4-0.25", "feet"),
         ("a4-0.25", "path-0.35", "march"), ("path-0.35", "a4_e+0.25", "aim"), ("a4_e+0.25", "run-0.25", "ask1"), ("run-0.25", "never+0.10", "run"), ("never+0.10", "got1", "ahead"), ("got1", "rw1", "ring"),
         ("rw1", "lie-0.30", "ask1"), ("lie-0.30", "closer-1.40", "down"), ("closer-1.40", "stop-0.15", "side"), ("stop-0.15", "v1-0.25", "stops"), ("v1-0.25", "b3-0.25", "chief"), ("b3-0.25", "v2-0.25", "step"),
         ("v2-0.25", "b4-0.25", "stand"), ("b4-0.25", "b4_e+0.20", "gran"), ("b4_e+0.20", "because-0.20", "her"), ("because-0.20", "got2", "come"), ("got2", "rw2", "gone"), ("rw2", "hand-0.60", "her"),
         ("hand-0.60", "d2-0.35", "hair"), ("d2-0.35", "d3-0.35", "sea"), ("d3-0.35", "except-0.20", "dawn"), ("except-0.20", "end+9", "prints"))
#          sky low, sky high, strength, mist, moon power, moon colour, moon direction, exposure, mist cards
NIGHT = ((0.012, 0.062, 0.076), (0.002, 0.009, 0.024), 1.0, (0.011, 0.046, 0.054), 0.55, (0.50, 0.80, 1.0), (-0.45, 0.50, -0.70), 0.75, 1.0)
DAWN = ((0.95, 0.42, 0.26), (0.13, 0.21, 0.42), 0.55, (0.36, 0.22, 0.21), 3.0, (1.0, 0.66, 0.42), (0.42, 0.86, -0.30), -0.05, 0.5)


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import oahu as O
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 700
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = O.mats()
    st.beach, st.tent = O.Beach(m, random.Random(4), sc), O.Tent(m, sc)
    st.stars, st.stark = O.A.stars(sc, 1100, 3)
    st.far = O.Far_(st.beach)
    q = O.model(m)
    st.men = [O.Marcher(q, m, f"m{k}", 1.13 + 0.05 * ((k * 7) % 5) / 4) for k in range(N)]
    st.fires = O.Torches(m, N, sc, 4)
    st.tu = O.Tutu(m, sc)
    st.you = O.you(m)
    st.patch = O.patches(m)
    st.mine = [O.E.myhand(f"mine{k}", m, m["kid"], m["minen2"], m["hood"], s, size=0.90) for k, s in enumerate((-1, 1))]
    st.old = O.B.Hand("oldh", st.tu.y.skinm, m["brownn"], s=1, size=0.92, long=1.02, thin=0.84, knob=0.24, arm=0.40)
    st.fl = O.plumeria(m, None, "fl", 1.12)
    st.lids = O.Lids()
    st.water = [O.HU.halo(f"o_under{k}", (0.95, 0.42, 0.10) if k % 2 else (0.25, 0.75, 0.62)) for k in range(12)]
    st.mist = O.W.Mist(random.Random(2), [(-2.0, 9.0, 6, 1.6, 0.050), (2.5, 13.0, 7, 2.2, 0.060), (-1.0, 18.0, 8, 3.0, 0.075), (1.0, 25.0, 11, 4.5, 0.090), (0.0, 36.0, 18, 7.0, 0.100), (0.5, 6.2, 4, 0.8, 0.030)])
    em, _ = O.V.emit("o_ember", (1.0, 0.40, 0.08), 16)
    st.ember = O.E.Specks("o_embers", 150, em, 0.0042, 5, 0.6)
    st.ember.o.visible_shadow = False
    st.area = [_lamp(sc, f"fill{k}") for k in range(4)]
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    st.said, st.hers = BI.words("march", ("v1",)), BI.words("march", ("v2",))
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


FIRE, TEAL, PINK = (1.0, 0.50, 0.19), (0.42, 0.78, 1.0), (1.0, 0.66, 0.50)
STOPY = 4.50                                                    # where the first one stands still


def tread(p0, p1, u, n, lift=0.055, wide=0.078):
    """Small steps from p0 to p1 (x, y, heading). u 0..1, n steps. Returns (middle x, y, heading, feet in the world [(x, y, z)] * 2)."""
    at = lambda k: [a + (b - a) * min(1.0, max(0.0, k)) for a, b in zip(p0, p1)]    # noqa: E731
    s = u * n
    ft = []
    for i in (0, 1):                                            # foot i moves in the steps i, i + 2, ...
        sd = (-1, 1)[i]
        k = 0
        z = 0.0
        pos = 0.0
        while i + 2 * k < n:
            a = i + 2 * k
            goal = min(1.0, (a + 1.5) / n)
            v = min(1.0, max(0.0, s - a))
            e = v * v * (3 - 2 * v)
            if v > 0:
                z = lift * math.sin(math.pi * v) if v < 1 else 0.0
                pos = pos + (goal - pos) * e
            k += 1
        if u >= 1:
            pos = 1.0
        x, y, h = at(pos)
        ft.append((x + sd * wide * math.cos(h), y + sd * wide * math.sin(h), z))
    x, y, h = at(u)
    return x, y, h, ft


def animate(st, f):
    import birch as BI
    import numpy as np
    import oahu as O
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1 = shot(T, t)
    cam, CM = f["cam"].translation, f["cam"]
    day = w in ("dawn", "prints")
    lo, hi, k, mi, se, scol, sdir, ex, thick = DAWN if day else NIGHT
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.03
    st.sun.matrix_world = V3(sdir).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex + (1.75 if w == "prints" else 0.0)
    st.stark.inputs["Emission Strength"].default_value = 0.0 if day else 2.2
    st.stars.hide_render = day
    st.beach.set(t, 0.02 if day else 0.10, (1.0, 0.75, 0.62) if day else (0.12, 0.72, 0.78))
    st.mist.set(t, cam, tuple(min(1.0, a * 1.6) for a in mi), thick * (4.5 if not day else 1.2))
    for a in st.area:
        a.data.energy = 0
    for q in st.men:
        q.hide()
    st.tu.hide(), st.you.hide(), st.far.set(t), st.old.place(), st.lids.set()
    for h in st.mine:
        h.place()
    for q in st.water:
        q((0, 0, -400), cam, 1, 0)
    st.fl.matrix_world = O.FAR
    lying = w in ("hook", "down", "side", "stops", "chief", "step", "stand", "gran", "her", "come", "hair", "prints")
    st.beach.dip.value = 1.0 if lying else 0.0
    st.patch[0].hide_render, st.patch[1].hide_render = not (lying and not day), not (lying and day)
    st.tent.set(t, w in ("camp", "tent", "aim", "dawn", "march", "ridge"), 0.0 if day else 1.0)
    spots, near, power = [(0, 0, -400, 1, 0)] * N, (O.WX, 4.5, 2.0), 24.0
    gz = lambda x, y: float(O.height(x, y))    # noqa: E731

    def walker(k, y, x=None, **kw):
        """Number k on the path, toward the sea."""
        nonlocal spots
        x = O.WX + 0.05 * S(k * 2.4) if x is None else x
        a = st.men[k]
        a.carry(tr((x, y, gz(x, y))) @ rot(kw.pop("h", 0.0), 4, "Z"), -y + 0.37 * k, t, 1.7 * k, torch=True, **kw)
        spots[k] = (*a.tip, 1.0, 1.0)

    def line(y0, n=N, gap=1.50, first=0, **kw):
        for k in range(first, n):
            walker(k, y0 + gap * k, **kw)

    def lay(grab=0.0, head=0.12):
        O.lie(st.you, t, grab, head, 1.0)
    if w == "hook":
        line(5.35 - SP * t, 7, 1.42)
        near = (O.WX, 3.8, 2)
        g = 0.35 + 0.35 * ease(t, T("donot-0.1"), T("donot+0.3"))
        st.mine[0].set((g, g + 0.05, g + 0.08, g + 0.04), 0.2)
        st.mine[0].place(O.B.grip(V3((0.60, 3.72, 0.034)), V3((0.05, 1, -0.10)), V3((0, 0, -1))))
        fill(st, 0, (1.9, 2.6, 1.3), (-0.4, 4.4, 0.5), 0.9, 5, TEAL)
    elif w == "camp":
        fill(st, 0, (5.0, -4.0, 5.0), (-0.5, 4, 0.5), 4.0, 90, TEAL)
    elif w == "tent":
        st.far.set(t, lerp(t, (T("horn+0.25"), 0.0), (T("a3-0.30"), 0.10)))
        fill(st, 0, (-0.30, 0.30, 0.55), (-0.10, 1.1, 0.95), 0.12, 1.3, FIRE)
    elif w == "ridge":
        st.far.set(t, lerp(t, (t0 - 0.6, 0.06), (t1 + 0.6, 0.92)))
        fill(st, 0, (0, -8.0, 7.0), (0, 14, 4), 6.0, 260, TEAL)
    elif w == "feet":
        line(6.55 + SP * (T("footprint") - t), 5, 1.42)
        near = (O.WX, 6.5, 2)
        fill(st, 0, (1.6, 5.2, 0.9), (-0.5, 6.5, 0.2), 0.7, 5, TEAL)
    elif w == "march":
        line(7.6 + SP * (t1 - t))
        near = (O.WX, 8.5, 2)
        fill(st, 0, (2.2, 5.0, 2.8), (-0.5, 9, 1.2), 1.2, 22, TEAL)
    elif w == "aim":
        line(11.6 + SP * (t1 - t))
        near = (O.WX, 12.5, 2)
        fill(st, 0, (-3.0, -5.0, 4.0), (0, 1, 0.6), 2.5, 50, TEAL)
    elif w == "ask1":
        u = t if t < T("rw1") else T("c1") + max(0.0, t - T("b1-0.15"))
        line(9.9 - SP * (u - T("a4_e+0.25")))
        near = (O.WX, 7.0, 2)
        fill(st, 0, (2.6, 3.0, 3.0), (-0.5, 8, 0.8), 1.6, 26, TEAL)
    elif w in ("run", "ahead", "ring"):
        near = (1.5, -9.0, 2)
        if w == "run":
            fill(st, 0, (0.5, 1.5, 4.0), (1.5, -7, 0), 3.0, 60, TEAL)
        else:
            up = w == "ring"
            for k, (x, y) in enumerate(((1.45, -9.55), (0.35, -9.30), (2.55, -9.30), (-0.62, -8.75), (3.50, -8.70))):
                on = ease(t, T("never+0.10") + 0.13 * k, T("never+0.10") + 0.13 * k + 0.16) * (1.0 + 0.8 * math.exp(-((t - T("never+0.24") - 0.13 * k) / 0.10) ** 2))
                a = st.men[k]
                hd = PI + math.atan2(-(1.5 - x), 6.4 + y + 10.0 - 7.0) * 0.0 + (0.34 * (x - 1.5) / 2.0)
                a.carry(tr((x, y, gz(x, y))) @ rot(hd, 4, "Z"), 0, t, 1.7 * k, stand=True, nod=0.10 + (0.26 * ease(t, T("got1-0.10"), T("got1+0.45"))), turn=0.0)
                spots[k] = (*a.tip, 1.0, min(1.35, on))
            fill(st, 0, (1.5, -4.0, 2.6), (1.5, -9.4, 1.2), 1.4, 12 * ease(t, T("never+0.10"), T("never+0.4")), FIRE)
            power = 22
    elif w == "down":
        a = T("b1-0.15")
        line(max(STOPY + 1.0, 11.4 - SP * (T("c1") + t - a - T("a4_e+0.25"))))
        near = (O.WX, 7.0, 2)
        d = ease(t, T("lie+0.22"), T("lie+0.62"))
        g = 0.12 + 0.34 * ease(t, T("shut-0.3"), T("shut+0.2"))
        for i, h in enumerate(st.mine):
            sd = (-1, 1)[i]
            h.set((g, g + 0.04, g + 0.07, g + 0.03), 0.2)
            q = V3((O.LX + sd * 0.165, 3.84, 0.035)) * d + (CM @ V3((sd * 0.24, -0.34, -0.42))) * (1 - d)
            h.place(O.B.grip(q, V3((-sd * 0.16, 1, -0.10 - 0.3 * (1 - d))), V3((0, 0, -1))))
        fill(st, 0, (2.2, 2.4, 1.8), (0.7, 4, 0), 1.2, 9, TEAL)
        fill(st, 1, (-0.2, 5.6, 1.9), (0.7, 3.9, 0), 0.5, 6 + 10 * ease(t, T("lie"), T("shut")), FIRE)
        k = ease(t, T("shut-0.05"), T("shut+0.34"))
        if k > 0:
            hit = max(math.exp(-((t - b) / 0.10) ** 2) for b in [T("shut+0.10") + 0.62 * j for j in range(4)])
            st.lids.set(CM, k, 0.10 + 0.07 * S(9 * t) * S(5.3 * t) + 0.06 * ease(t, T("shut"), t1) + 0.10 * hit)
    elif w in ("side", "stops"):
        y = STOPY + SP * max(0.0, T("stop+0.15") - t)
        still = t > T("stop+0.15")
        if still:
            for k in range(6):
                a = st.men[k]
                x = O.WX + 0.05 * S(k * 2.4)
                a.carry(tr((x, STOPY + 1.5 * k, 0)), 0, t, 1.7 * k, stand=True)
                spots[k] = (*a.tip, 1.0, 1.0)
        else:
            line(y, 7)
        near = (O.WX, STOPY, 2)
        lay(0.35 + 0.4 * ease(t, T("stop"), T("stop+0.5")))
        fill(st, 0, (2.4, 1.6, 1.5), (0.6, 3.6, 0.1), 0.9, 7, TEAL)
        fill(st, 1, (-0.5, 5.2, 2.0), (0.6, 3.6, 0.1), 0.4, 8 if still else 8 * ease(t, t0, T("stop")), FIRE)
    elif w in ("chief", "step", "stand", "gran", "her", "come"):
        # he looks at you; the others wait behind him
        bow = ease(t, T("v2_e-0.25"), T("v2_e+0.65"))
        a = st.men[0]
        stare = ease(t, T("come-0.1"), T("come+0.5")) if w == "come" else 0.0
        say = BI.talk(st.said, t) if w == "chief" else 0.0
        a.carry(tr((O.WX - 0.05, STOPY + 0.05, 0)) @ rot(1.02, 4, "Z"), 0, t, 0.0, stand=True, nod=0.40 + 0.05 * say + (0.10 * bow if w != "come" else -0.10 * stare), turn=0.0)
        spots[0] = (*a.tip, 1.0, 1.0)
        for k in range(1, 7):
            a = st.men[k]
            x = O.WX + 0.05 * S(k * 2.4) - 0.10
            a.carry(tr((x, STOPY + 0.35 + 1.45 * k, 0)), 0, t, 1.7 * k, stand=True, nod=0.02 + 0.10 * stare, turn=0.62 * stare)
            spots[k] = (*a.tip, 1.0, 1.0)
        near = (O.WX, STOPY, 2)
        lay(0.7) if w not in ("her", "come") else None
        if w == "chief":
            fill(st, 0, (2.2, 1.8, 2.2), (0.6, 3.4, 0.1), 1.0, 12, TEAL)
            fill(st, 1, (0.3, 4.6, 2.2), (0.75, 3.3, 0.1), 0.4, 11, FIRE)
        else:
            tu = st.tu
            H1 = -2.03                                          # face to face with him
            if w == "step":
                x, y, h, ft = tread((0.30, 5.75, 0.10), (O.SX, O.SY, H1), min(1.0, max(0.0, (t - t0 - 0.05) / (T("know-0.55") - t0))) if t < T("know-0.55") else 1.0, 6)
            elif w in ("stand", "gran"):
                x, y, h, ft = tread((O.SX, O.SY, H1), (O.SX, O.SY, H1), 1.0, 2)
            else:
                x, y, h, ft = tread((O.SX, O.SY, O.SH), (O.SX, O.SY, O.SH), 1.0, 2)
            M = tr((x, y, 0)) @ rot(h, 4, "Z")
            Mi = M.inverted()
            loc = [tuple((Mi @ V3(q)) / tu.K) for q in ft]
            kw = dict(feet=loc, t=t, sway=(0.25 * S(1.1 * t), 0.2 * S(0.9 * t + 1)))
            if w == "step":
                kw["sway"] = (0.3 * S(2.6 * t), 0.5 * ease(t, t0, t0 + 0.4) * (1 - ease(t, T("know-0.7"), T("know-0.2"))))
            if w in ("stand", "gran"):
                j = BI.talk(st.hers, t)
                kw.update(nod=-0.10 + 0.03 * j, turn=0.10 if w == "stand" else lerp(t, (T("its-0.2"), 0.05), (T("died+0.8"), 0.62)), jaw=0.5 * j, smile=0.2, lids=0.15, look=(0, 0.16))
            if w in ("her", "come"):
                k = ease(t, T("because-0.4"), T("come"))
                R3 = M.to_3x3()
                kw.update(nod=0.42 + 0.05 * S(0.9 * t), tilt=0.10, turn=0.04, smile=0.75, lids=0.16 + 0.10 * ease(t, T("crying-1.2"), T("crying")), look=(0, -0.30))
                if w == "come":
                    q = V3((0.42, 3.72, 0.98)) * k + V3((0.20, 3.95, 0.80)) * (1 - k)
                    kw["hands"] = (O.B.grip(q, (V3((0.80, 3.25, 0.72)) - q).normalized() + V3((0, 0, 0.12)), V3((0, 0, 1)) + R3 @ V3((0.15, 0, 0))), None)
                    tu.g.hands[0].set((0.16, 0.12, 0.14, 0.20), 0.0)
                else:
                    tu.g.hands[0].set((0.25,) * 4, 0.2)
            tu.pose(M, **kw)
            for j, (a0, sp) in enumerate((("crying-0.7", 2.4), ("crying-0.1", 2.8), ("crying+1.3", 2.4), ("crying+2.2", 2.8))):
                u = (t - T(a0)) / sp if w in ("her", "come") and t < T("rw2") else -1
                tu.tear(j, None if u <= 0 or u >= 1 else u)
            if w == "step":
                fill(st, 0, (2.3, 2.6, 1.2), (0.1, 4.2, 0.2), 0.8, 8, TEAL)
                fill(st, 1, (0.9, 5.6, 1.6), (0.1, 4.2, 0.2), 0.4, 8, FIRE)
                fill(st, 2, (1.05, 3.35, 0.32), (0.10, 4.25, 0.04), 0.30, 1.7, (1.0, 0.70, 0.46))
            elif w == "stand":
                fill(st, 0, (2.0, 2.4, 1.8), (-0.2, 4.4, 1.1), 0.9, 15, TEAL)
                fill(st, 1, (0.3, 6.0, 2.2), (0.1, 4.2, 1.2), 0.5, 22, FIRE)
            elif w == "gran":
                fill(st, 0, (1.9, 3.0, 2.0), (0.1, 4.2, 1.35), 0.8, 10, TEAL)
                fill(st, 1, (0.0, 3.2, 2.1), (0.1, 4.2, 1.35), 0.4, 11, FIRE)
            else:
                fill(st, 0, (2.2, 3.6, 1.9), (0.1, 4.2, 1.2), 0.9, 7, TEAL)
                fill(st, 1, (-0.5, 2.9, 1.5), (0.12, 4.2, 1.25), 0.6, 8, FIRE)
                fill(st, 2, (0.95, 3.25, 0.30), (0.12, 4.2, 0.03), 0.30, 1.5, (1.0, 0.70, 0.46))
                fill(st, 3, (0.62, 3.20, 1.22), (0.10, 4.2, 1.44), 0.42, 3.5, (1.0, 0.74, 0.50))
        if w == "her":                                          # you want to look; you keep them shut
            if t < T("look-0.20"):
                k = 0.60 + 0.06 * S(1.9 * t) + 0.05 * S(4.7 * t)
            elif t < T("rw2"):
                k = 0.62 * (1 - ease(t, T("look-0.20"), T("look+0.25")))
            else:
                u = max(0.0, t - T("d1-0.15"))
                k = 0.60 + 0.40 * ease(u, 0.15, 0.62)
            st.lids.set(CM, k, 0.12 + 0.05 * S(9 * t) * S(5.3 * t))
    elif w == "gone":                                           # you go with her
        line(-9.6 - SP * (t - t0) * 0.8, 5, 1.30)
        near = (-0.3, -4.5, 2)
        y = -3.0 - 0.62 * (t - t0)
        a, b = st.you, st.tu
        Ma = tr((0.30, y, gz(0.3, y))) @ Matrix.Scale(O.CK, 4)
        Mb = tr((-0.42, y - 0.03, gz(-0.4, y)))
        J = V3((-0.06, y - 0.07, 0.80 + gz(0, y)))
        a.pose(Ma, nod=0.10, turn=0.0, hands=[O.B.grip(J + V3((0.045, 0, 0.02)), V3((-0.25, -0.1, -1)), V3((-1, 0, 0))), None], step=0.62 * (t - t0))
        a.hands[0].set((0.5, 0.52, 0.55, 0.5), 0.3)
        u = 0.62 * (t - t0) / 0.31
        ft = [((-1, 1)[i] * 0.075, 0.13 * S(PI * u + PI * i), 0.045 * max(0, C(PI * u + PI * i))) for i in (0, 1)]
        b.pose(Mb, feet=ft, nod=0.10, turn=0.45, hands=[None, O.B.grip(J + V3((-0.045, 0, 0.02)), V3((0.25, -0.1, -1)), V3((1, 0, 0)))], t=t, smile=0.6, sway=(0.2 * S(PI * u), 0.4))
        b.g.hands[1].set((0.5, 0.52, 0.55, 0.5), 0.3)
        for j in range(4):
            b.tear(j, None)
        fill(st, 0, (2.4, 0.5, 3.0), (0, -4, 0.8), 1.4, 40, TEAL)
        fill(st, 1, (-0.6, -6.8, 1.8), (0, -3.6, 0.9), 0.5, 16, FIRE)
    elif w == "hair":
        lay(0.5, 0.12)
        near = (O.WX, STOPY, 2)
        for k in range(3):
            a = st.men[k]
            a.carry(tr((O.WX - 0.15, STOPY + 0.35 + 1.45 * k, 0)), 0, t, 1.7 * k, stand=True)
            spots[k] = (*a.tip, 1.0, 1.0)
        # one hand, once
        a, b, c = T("hand+0.05"), T("once+0.25"), T("once+0.95")
        i, s_, o = ease(t, a - 0.75, a), ease(t, a + 0.05, b), ease(t, b, c)
        p = V3((O.LX - 0.055, O.LY + 0.150 - 0.215 * s_, 0.352 - 0.018 * S(PI * s_) + 0.012))
        off = V3((-0.40, 0.42, 0.52)) * (1 - i) + V3((-0.42, 0.10, 0.60)) * o
        g = 0.20 + 0.06 * S(PI * s_)
        st.old.set((g, g + 0.02, g + 0.05, g + 0.10), 0.10)
        st.old.place(O.B.grip(p + off, V3((0.42, -0.62, -0.32 + 0.10 * s_)), V3((0.05, -0.20, -1))))
        u = (t - T("once+0.45")) / 0.55                         # she leaves you her flower
        fx = V3((0.30, 3.93, 0.022))
        if u > 0:
            v = min(1.0, u)
            st.fl.matrix_world = tr(fx + V3((0.10 * (1 - v), 0.06 * (1 - v), 0.62 * (1 - v * v)))) @ rot(3.0 * (1 - v), 4, "X") @ rot(2.2 * (1 - v), 4, "Y") @ rot(0.6, 4, "Z")
        fill(st, 0, (2.2, 3.0, 1.6), (0.7, 3.6, 0.15), 0.8, 13, TEAL)
        fill(st, 1, (-0.5, 4.9, 1.5), (0.7, 3.6, 0.2), 0.4, 20, FIRE)
        fill(st, 2, (1.5, 4.3, 1.1), (0.75, 3.55, 0.25), 0.5, 5, FIRE)
    elif w == "sea":
        y0 = -18.4 - 1.05 * (t - t0)
        near = (O.WX, -8.0, 2)
        power = 30
        lv = st.beach.water.location.z
        for k in range(10):
            y = y0 + 1.42 * k
            x = O.WX + 0.05 * S(k * 2.4)
            walker(k, y)
            tip = V3(spots[k][:3])
            deep = tip.z - lv
            if deep < 0.02:                                     # the fire goes on burning under the water
                spots[k] = (0, 0, -400, 1, 0)
                a_ = min(1.0, max(0.0, 1.0 + (deep + 0.10) * 0.55))
                st.water[k]((x + 0.05 * S(3 * t + k), y + 0.05 * S(2.3 * t), lv + 0.012), (x, y, lv + 9), 1.15 + 0.55 * (1 - a_), 1.0 * a_ * (1 + 0.15 * S(7 * t + k)))
            elif k < 10:                                        # its light on the water
                st.water[k]((x, y - 0.35, lv + 0.010), (x, y, lv + 9), 0.9, 0.10 if y < -11.4 else 0.0)
        # she is the last one, and she looks back
        yt = y0 + 1.42 * 10 - 0.10
        u = -yt / 0.31
        tu = st.tu
        ft = [((-1, 1)[i] * 0.075, 0.13 * S(PI * u + PI * i), 0.045 * max(0, C(PI * u + PI * i))) for i in (0, 1)]
        tu.pose(tr((O.WX, yt, gz(O.WX, yt))), feet=ft, nod=0.05, turn=1.05 * ease(t, T("walk+0.2"), T("walk+0.9")) * (1 - ease(t, T("sea+0.5"), T("sea+1.1"))), t=t, smile=0.7, sway=(0.2 * S(PI * u), 0.4))
        for j in range(4):
            tu.tear(j, None)
        fill(st, 0, (2.6, -1.0, 3.4), (-0.5, -7, 0.6), 1.6, 60, TEAL)
    elif w == "dawn":
        fill(st, 0, (0, -9, 6), (0, 0, 0), 5, 60, PINK)
    elif w == "prints":
        st.fl.matrix_world = tr((0.30, 3.93, 0.020)) @ rot(0.6, 4, "Z")
        fill(st, 0, (-1.4, 3.0, 0.9), (0.2, 4.1, 0), 0.6, 5, PINK)
    st.fires.set(spots, t, cam, power, near)
    # sparks over the torches
    live = [q for q in spots if q[4] > 0.5]
    if live:
        r = st.ember.r
        n = len(r)
        idx = (r[:, 0] * len(live)).astype(int) % len(live)
        life = (t * (0.45 + 0.4 * r[:, 1]) + r[:, 2]) % 1.0
        P = np.array([live[i][:3] for i in idx]) + np.stack([0.10 * np.sin(9 * r[:, 3] + 3 * t) * life + 0.18 * life * (r[:, 1] - 0.3), 0.10 * np.cos(7 * r[:, 2] + 2.6 * t) * life, 0.18 + 1.0 * life], -1)
        P[life > 0.85] = (0, 0, -400)
        st.ember.set(P, t * 0.6)
    else:
        st.ember.set(None)


def focus(st, f):
    from mathutils import Vector
    import oahu as O
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    c = f["cam"].translation
    P = {"hook": (O.WX, 4.4, 0.5), "camp": (0, 1, 0.8), "tent": (-0.1, 1.1, 1.0), "ridge": (4, 60, 20), "feet": (O.WX + 0.1, 6.5, 0.15), "march": (O.WX, 8.6, 1.4), "aim": (0, 0.5, 0.9), "ask1": (O.WX, 7.5, 1.3), "run": (1.5, -9, 1), "ahead": (1.4, -9.4, 1.4),
         "ring": (1.4, -9.4, 1.6), "down": (0.75, 3.95, 0.02), "side": (0.60, 3.70, 0.12), "stops": (0.45, 3.85, 0.08), "chief": (0.75, 3.40, 0.2), "step": (0.12, 4.15, 0.1), "stand": (0.05, 4.25, 1.3), "gran": (0.12, 4.20, 1.38),
         "her": (0.20, 4.10, 0.1), "come": (0.30, 4.0, 1.25), "gone": (0, -3.6, 0.9), "hair": (0.76, 3.62, 0.27), "sea": (-0.5, -9, 0.5), "dawn": (0, -4, 0), "prints": (0.16, 4.15, 0.0)}[w]
    if w == "her" and t < T("rw2"):
        k = ease(t, T("look+0.1"), T("look+1.6"))
        P = [a + (b - a) * k for a, b in zip(P, (0.16, 4.15, 1.36))]
    if w == "hook" and t > T("donot"):
        P = (0.6, 3.8, 0.02)
    if w == "prints" and t < T("two-0.1"):
        P = (0.75, 3.3, 0.0)
    return max(0.15, (Vector(P) - c).length)


def movers(st):
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    mesh = lambda *r: [o for q in r for o in fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = {}
    for k, a in enumerate(st.men):
        out[f"m{k}"] = [o for o in a.parts() if not o.name.startswith("c_cape")]
        out[f"cape{k}"] = [a.cape]
        out[f"spear{k}"], out[f"torch{k}"] = mesh(a.spear), mesh(a.torch)
    out.update(tu=st.tu.parts(), you=st.you.parts(), left=mesh(st.mine[0].root), right=mesh(st.mine[1].root), old=mesh(st.old.root))
    return out, ("o_", "a_star", "u_water", "f_", "fl", "tu_hair", "h_short", "b_mist", "mdl", "c_", "m0", "m1")


ASK1 = look((0.30, 1.75, 1.52), (-0.38, 8.0, 1.28), 42)
HER = look((0.80, 3.42, 0.135), (0.20, 4.20, 0.10), 27)
CAMERA = [
    (0, *look((1.02, 3.00, 0.24), (-0.62, 5.05, 1.02), 23)), ("late", *look((0.94, 3.10, 0.23), (-0.62, 4.75, 1.10), 24)), ("donot-0.12", *look((0.86, 3.18, 0.22), (-0.62, 4.45, 1.18), 26)),
    ("donot+0.20", *look((0.80, 3.24, 0.21), (0.50, 3.92, 0.00), 27)), ("a2-0.30", *look((0.80, 3.26, 0.20), (0.50, 3.92, 0.00), 28)),
    ("a2-0.30", *look((3.2, -6.6, 1.55), (0.25, 3.4, 2.15), 25, "cut")), ("midnight-0.35", *look((2.7, -5.7, 1.45), (0.20, 3.4, 2.05), 26)),
    ("midnight-0.35", *look((0.16, -0.55, 0.66), (-0.12, 3.0, 1.05), 22, "cut")), ("horn+0.1", *look((0.13, -0.40, 0.68), (-0.10, 3.0, 1.12), 23)), ("a3-0.30", *look((0.06, -0.10, 0.76), (0.0, 3.0, 1.22), 25)),
    ("a3-0.30", *look((0.4, 3.4, 1.7), (3.0, 100, 27), 40, "cut")), ("none-0.30", *look((0.4, 4.4, 1.7), (3.0, 100, 24), 45)),
    ("none-0.30", *look((1.75, 5.35, 0.42), (-0.60, 6.62, 0.46), 38, "cut")), ("a4-0.25", *look((1.62, 5.42, 0.26), (-0.60, 6.62, 0.27), 44)),
    ("a4-0.25", *look((0.62, 3.6, 0.80), (-0.45, 9.0, 1.42), 38, "cut")), ("path-0.35", *look((0.55, 3.9, 0.74), (-0.45, 9.0, 1.46), 40)),
    ("path-0.35", *look((1.15, -4.3, 2.25), (-0.18, 6, 0.95), 29, "cut")), ("a4_e+0.25", *look((1.05, -3.9, 2.00), (-0.18, 6, 1.00), 31)),
    ("a4_e+0.25", *ASK1, "cut"), ("c1", *ASK1), ("w1", *ASK1), ("run-0.25", *look((0.32, 1.72, 1.50), (-0.36, 8.0, 1.26), 42)),
    ("run-0.25", *look((1.50, 0.6, 1.50), (1.55, -10, 0.55), 24, "cut")), ("run", *look((1.50, 0.0, 1.48), (1.55, -10, 0.55), 24)), ("never-0.1", *look((1.52, -4.9, 1.46), (1.55, -11, 0.75), 24)), ("never+0.10", *look((1.52, -5.5, 1.46), (1.55, -11, 0.80), 24)),
    ("never+0.10", *look((1.52, -5.6, 1.46), (1.50, -9.5, 1.45), 25, "cut")), ("never+0.7", *look((1.52, -6.15, 1.42), (1.50, -9.5, 1.50), 25)), ("got1", *look((1.52, -5.95, 1.40), (1.50, -9.5, 1.50), 26)),
    ("got1", *look((1.50, -7.45, 0.42), (1.45, -9.45, 1.62), 22, "cut")), ("rw1", *look((1.50, -7.60, 0.38), (1.45, -9.45, 1.66), 22)),
    ("rw1", "@c1", "cut"), ("b1", "@c1"), ("lie-0.30", *look((0.44, 1.95, 1.50), (-0.28, 8.0, 1.20), 42)),
    ("lie-0.30", *look((0.72, 2.30, 1.48), (0.30, 6.0, 0.70), 26, "cut")), ("lie+0.10", *look((0.76, 2.60, 1.10), (0.62, 4.6, 0.10), 26)), ("lie+0.62", *look((0.79, 3.24, 0.24), (0.74, 4.02, 0.00), 26)), ("lie+0.95", *look((0.79, 3.26, 0.205), (0.74, 4.02, 0.00), 26)), ("closer-1.40", *look((0.79, 3.27, 0.20), (0.74, 4.02, 0.01), 27)),
    ("closer-1.40", *look((1.95, 2.72, 0.42), (0.15, 4.35, 0.26), 29, "cut")), ("stop-0.15", *look((1.82, 2.84, 0.34), (0.15, 4.35, 0.24), 31)),
    ("stop-0.15", *look((1.78, 3.50, 0.40), (0.02, 4.12, 0.30), 29, "cut")), ("v1-0.25", *look((1.66, 3.55, 0.36), (0.02, 4.12, 0.28), 31)),
    ("v1-0.25", *look((-1.72, 4.88, 2.30), (0.48, 3.32, 0.40), 26, "cut")), ("b3-0.25", *look((-1.60, 4.80, 2.24), (0.50, 3.32, 0.40), 28)),
    ("b3-0.25", *look((1.62, 3.42, 0.20), (0.02, 4.35, 0.24), 34, "cut")), ("v2-0.25", *look((1.50, 3.48, 0.17), (0.02, 4.30, 0.22), 36)),
    ("v2-0.25", *look((0.95, 2.05, 0.92), (-0.24, 4.38, 1.22), 29, "cut")), ("b4-0.25", *look((0.88, 2.20, 0.94), (-0.24, 4.38, 1.24), 30)),
    ("b4-0.25", *look((0.86, 3.42, 1.50), (0.08, 4.24, 1.36), 40, "cut")), ("b4_e+0.20", *look((0.72, 3.50, 1.46), (0.08, 4.24, 1.38), 44)),
    ("b4_e+0.20", *HER, "cut"), ("c2", *HER), ("w2", *HER), ("look-0.20", *HER), ("look+0.35", *look((0.80, 3.36, 0.20), (0.18, 4.20, 0.30), 28)), ("look+1.7", *look((0.82, 3.22, 0.58), (0.14, 4.20, 1.28), 34)), ("because-0.20", *look((0.78, 3.27, 0.66), (0.14, 4.20, 1.33), 42)),
    ("because-0.20", *look((0.98, 3.02, 0.74), (0.08, 4.22, 1.20), 29, "cut")), ("got2", *look((0.94, 3.08, 0.74), (0.06, 4.22, 1.22), 31)),
    ("got2", *look((1.05, -0.10, 1.45), (-0.25, -6.0, 0.72), 34, "cut")), ("rw2", *look((1.00, -0.45, 1.42), (-0.25, -6.4, 0.72), 35)),
    ("rw2", "@c2", "cut"), ("d1-0.15", "@c2"), ("hand-0.60", *HER),
    ("hand-0.60", *look((1.80, 4.30, 0.66), (0.70, 3.50, 0.27), 38, "cut")), ("d2-0.35", *look((1.70, 4.26, 0.60), (0.69, 3.53, 0.25), 40)),
    ("d2-0.35", *look((1.75, -0.6, 2.25), (-0.55, -14, -0.10), 30, "cut")), ("d3-0.35", *look((1.45, -1.9, 2.05), (-0.55, -15, -0.05), 32)),
    ("d3-0.35", *look((-1.5, 6.9, 1.75), (0.05, -10, 0.75), 27, "cut")), ("except-0.20", *look((-1.35, 6.1, 1.65), (0.10, -10, 0.72), 28)),
    ("except-0.20", *look((1.55, 2.55, 1.50), (0.70, 3.30, 0.0), 30, "cut")), ("two+0.35", *look((1.02, 3.10, 1.02), (0.22, 4.05, 0.0), 32)), ("right+0.4", *look((0.84, 3.38, 0.80), (0.18, 4.14, 0.0), 35)), ("end", *look((0.72, 3.52, 0.66), (0.18, 4.14, 0.0), 37)),
]

EP = dict(
    slug="march", look="lava", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    black=[("got1+1.60", "rw1"), ("got2+1.70", "rw2")], mute=[("got1+1.75", "rw1"), ("got2+1.85", "rw2")],
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="RUN", b="LIE FACE DOWN", wrong="a", rewind="rw1", again="b1-0.15"),
             dict(id="c2", title="WHAT DO YOU DO?", a="LOOK AT HER", b="KEEP YOUR EYES SHUT", wrong="a", rewind="rw2", again="d1-0.15")],
    pairs=[("tu", "m0"), ("tu", "torch0"), ("tu", "spear0"), ("tu", "you"), ("m0", "you"), ("spear0", "you"), ("torch0", "m0"), ("spear0", "m0"), ("spear0", "cape0"), ("torch0", "cape0"), ("spear1", "cape0"), ("m0", "m1"), ("m1", "m0"), ("spear0", "m1"), ("torch1", "cape0"), ("m0", "cape0"), ("old", "you"), ("spear0", "m2"), ("spear1", "m3"), ("spear2", "m4")],
    mix=[
        # the sea is always there
        ("loch_shore", 0, "a2-0.30", 0.42, dict(fade=0.05, fadein=0.02)), ("loch_shore", "a2-0.30", "midnight-0.35", 0.62, dict(fade=0.05, fadein=0.05, start=3.0)), ("loch_shore", "midnight-0.35", "a3-0.30", 0.34, dict(fade=0.05, start=7.0, lp=900)),
        ("loch_shore", "a3-0.30", "run-0.25", 0.36, dict(fade=0.05, start=1.0)), ("loch_shore", "run-0.25", "rw1", 0.85, dict(fade=0.05, fadein=0.05, start=5.0)), ("loch_shore", "b1-0.15", "got2", 0.36, dict(fade=0.05, start=2.0)),
        ("loch_shore", "got2", "rw2", 0.70, dict(fade=0.05, start=8.0)), ("loch_shore", "d1-0.15", "d2-0.35", 0.34, dict(fade=0.05, start=4.0)), ("loch_shore", "d2-0.35", "d3-0.35", 0.72, dict(fade=0.05, start=6.0)), ("loch_shore", "d3-0.35", "end", 0.52, dict(fade=0.9, start=1.0)),
        # the drums: far, closer, on top of you; and then not at all
        ("pahu_near", 0, "donot+0.05", 0.30, dict(fade=0.35, fadein=0.01)), ("pahu_far", "donot-0.10", "a2-0.10", 0.20, dict(fade=0.25, fadein=0.15)),
        ("pahu_far", "horn+1.4", "a4-0.25", 0.26, dict(fade=0.10, fadein=1.2)), ("pahu_near", "a4-0.25", "path-0.35", 0.27, dict(fade=0.05, fadein=0.03)), ("pahu_far", "path-0.35", "c1", 0.36, dict(fade=0.05, fadein=0.03)), ("pahu_near", "c1", "c1_e", 0.17, dict(fade=0.05, fadein=0.05)),
        ("pahu_near", "c1_e", "never+0.05", 0.30, dict(fade=0.08, fadein=0.03)), ("pahu_near", "got1", "got1+1.60", 0.34, dict(fade=0.02, fadein=0.01)),
        ("pahu_near", "b1-0.15", "lie-0.30", 0.20, dict(fade=0.05)), ("pahu_near", "lie-0.30", "stop+0.12", 0.33, dict(fade=0.02, fadein=0.05)),
        ("pahu_near", "got2", "got2+1.70", 0.36, dict(fade=0.02, fadein=0.01)), ("pahu_near", "start-0.10", "walk+0.6", 0.28, dict(fade=1.2, fadein=0.02)), ("pahu_far", "walk-0.2", "d3-0.35", 0.30, dict(fade=1.6, fadein=1.0)),
        # the shell horn
        ("conch", "horn+0.05", "a3+0.9", 0.36, dict(loop=False, fade=0.6)), ("conch", "never+0.16", "got1+1.55", 0.40, dict(loop=False, fade=0.05, fadein=0.02, start=0.30, rate=0.92)), ("conch", "d2-0.30", "d2+4.6", 0.30, dict(loop=False, fade=1.0)),
        # feet and fire
        ("bare_steps", 0, "a2-0.30", 0.62, dict(fade=0.05)), ("hearth", 0, "a2-0.30", 0.85, dict(fade=0.05, fadein=0.02)), ("bare_steps", "none-0.30", "a4-0.25", 0.85, dict(fade=0.05)), ("many_steps", "a4-0.25", "path-0.35", 0.50, dict(fade=0.05)), ("hearth", "a4-0.25", "path-0.35", 1.0, dict(fade=0.05)),
        ("snow_run", "run-0.20", "never+0.25", 0.62, dict(fade=0.15, fadein=0.03)), *[("candle_flare", f"never+{0.10 + 0.13 * k:.2f}", f"never+{1.5 + 0.13 * k:.2f}", 0.34, dict(loop=False, fadein=0.004)) for k in range(5)], ("hearth", "never+0.3", "got1+1.60", 1.0, dict(fade=0.03, fadein=0.2)),
        ("body_fall", "lie+0.28", "lie+2.0", 0.42, dict(loop=False, fadein=0.01, rate=1.1)), ("many_steps", "lie+0.6", "stop+0.14", 0.60, dict(fade=0.06, fadein=0.6, start=2.0)), ("hearth", "closer-1.40", "d2-0.35", 1.15, dict(fade=0.10, fadein=0.4)),
        ("bare_steps", "b3-0.20", "know-0.50", 0.80, dict(fade=0.12, fadein=0.03, start=0.4)), ("breath_in", "crying-0.15", "crying+1.0", 0.30, dict(loop=False, fade=0.2)), ("bare_steps", "got2", "got2+1.70", 0.55, dict(fade=0.03)),
        ("comb_hair", "hand-0.02", "once+0.40", 0.62, dict(loop=False, fade=0.2, fadein=0.05, rate=0.82, lp=2600)), ("many_steps", "start+0.1", "sea+0.8", 0.45, dict(fade=1.0, fadein=0.3)),
        ("dawn", "d3-0.35", "end", 0.55, dict(fade=0.9, fadein=0.5)),
    ],
    sound=dict(drone=[(0, 0.7), ("a2", 0.25), ("horn", 0.5), ("a3", 0.6), ("none", 0.7), ("a4", 0.8), ("path", 0.9), ("c1", 0.9), ("w1", 1.0), ("never", 1.1), ("got1", 1.2), ("rw1", 0.1), ("b1", 0.6), ("lie", 0.8), ("closer", 1.1), ("stop+0.10", 1.2), ("stop+0.20", 0.35),
                      ("v1", 0.8), ("b3", 0.5), ("v2", 0.35), ("b4", 0.25), ("c2", 0.8), ("w2", 0.5), ("come", 0.8), ("got2", 0.9), ("rw2", 0.1), ("d1", 0.5), ("hand-0.4", 0.15), ("d2", 0.5), ("sea", 0.35), ("d3", 0.12), ("except", 0.10), ("two", 0.45), ("end", 0.2)],
               booms=[("donot+0.16", 0.42), ("never+0.12", 0.32), ("got1", 0.34), ("stop+0.15", 0.32), ("v1-0.25", 0.34), ("died+0.10", 0.24), ("got2", 0.30), ("two+0.02", 0.40)], heart=[("c1", "c1_e"), ("shut", "stop"), ("c2", "c2_e")], sting=[]),
    say=[
        dict(id="a1", text="If you ever hear drums on a beach in Hawaii, late at night... do not look up.", pre=0.35, post=0.6, marks={"drums": "drums", "beach": "beach", "late": "late", "donot": "do"}),
        dict(id="a2", text="You're camping by yourself, on the beach where your grandma grew up. And around midnight, you hear a shell horn.", post=0.8, marks={"camping": "camping", "grandma": "grandma", "midnight": "midnight", "horn": "horn"}),
        dict(id="a3", text="Then you see torches. A long line of them, coming down the mountain. And none of them leave a footprint.", post=0.6, marks={"torches": "torches", "line": "line", "none": "none", "footprint": "footprint"}),
        dict(id="a4", text="The Night Marchers. Old warriors, still walking the same path. And your tent is right on it.", post=0.5, marks={"warriors": "warriors", "path": "path", "tent": "tent"}),
        dict(id="c1", hold=6.0),
        dict(id="w1", text="You run. But they were never behind you.", post=0.3, marks={"run": "run", "never": "never"}),
        dict(id="got1", hold=2.1),
        dict(id="rw1", hold=1.7),
        dict(id="b1", text="So you do what your grandma taught you. You lie face down in the sand. You shut your eyes. And the drums get closer.", pre=1.7, post=0.7, marks={"taught": "taught", "lie": "lie", "shut": "shut", "closer": "closer"}),
        dict(id="b2", text="And then they stop. Right next to you.", post=0.9, marks={"stop": "stop", "next": "next"}),
        dict(id="v1", text="This one saw us.", voice="chief", post=0.9),
        dict(id="b3", text="And then somebody else speaks. And you know that voice.", post=0.6, marks={"else": "else", "know": "know"}),
        dict(id="v2", text="No. This one is mine.", voice="tutu", post=0.8),
        dict(id="b4", text="It's your grandma. She died when you were ten.", post=0.5, marks={"its": "grandma", "died": "died"}),
        dict(id="c2", hold=6.0),
        dict(id="w2", text="You look up, just to see her one more time. And she's crying. Because now, you have to come with her.", post=0.4, marks={"look": "look", "crying": "crying", "because": "because", "come": "come"}),
        dict(id="got2", hold=2.1),
        dict(id="rw2", hold=1.7),
        dict(id="d1", text="So you keep your eyes shut. And a hand touches your hair, just once.", pre=1.7, post=1.0, marks={"keep": "keep", "hand": "hand", "once": "once"}),
        dict(id="d2", text="Then the drums start again. And they walk on, into the sea.", post=0.8, marks={"start": "start", "walk": "walk", "sea": "sea"}),
        dict(id="d3", text="In the morning, there isn't one footprint on that beach. Except for two... right next to where you were lying.", post=2.6, marks={"morning": "morning", "isnt": "isn't", "except": "Except", "two": "two", "right": "right"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

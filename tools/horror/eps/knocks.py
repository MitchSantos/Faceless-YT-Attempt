"""Nightmare Minutes EP28, told: If You Hear Three Knocks in the Wall. No gore, nobody is hurt on screen.
Folklore (docs/horror/SLATE.md, story 28): the tommyknockers of the American mines, the last bite of the pasty, the knock before a fall, the men
who asked for the mine to stay open. The grandfather, the new man and the kitchen wall are ours. The end is the beginning."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402

LY, LZ, KX, GX = 3.42, 1.16, 60.0, 150.0                        # as in mine.py
MK = json.loads((HERE.parents[1] / "assets/horror/knocks_vo.json").read_text())["marks"]
KN = (0.35, 0.90, 1.45)                                         # the three knocks inside a silent stretch
SEAT = (0.625, 4.02)


def sec(x):
    m, o = (x[:-5], float(x[-5:])) if x[-5:-4] in "+-" and len(x) > 5 else (x, 0.0)
    return MK.get(m, 0.0) + o


def look(p, q, ln, *cut):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -90 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(t, *keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * (t - a) / (b - a)
    return keys[-1][1]


SHOTS = (("0", "get-0.20", "hook"), ("get-0.20", "a2-0.25", "flash"), ("a2-0.25", "last-0.30", "gold"), ("last-0.30", "a3-0.25", "crust"), ("a3-0.25", "big-0.20", "small"), ("big-0.20", "little-0.20", "hands"), ("little-0.20", "hardly-0.25", "face"), ("hardly-0.25", "tapping-0.60", "gone"),
         ("tapping-0.60", "a4-0.30", "ear"), ("a4-0.30", "said2-0.25", "bad"), ("said2-0.25", "b1-0.30", "friend"), ("b1-0.30", "laughed-0.15", "found"), ("laughed-0.15", "b2-0.25", "ate"), ("b2-0.25", "b3-0.30", "silent"),
         ("b3-0.30", "fourth-0.35", "days"), ("fourth-0.35", "waited-0.40", "whole"), ("waited-0.40", "b5-0.30", "wait"), ("b5-0.30", "ran-0.25", "grab"), ("ran-0.25", "behind-0.15", "run"), ("behind-0.15", "c1-0.35", "fall"),
         ("c1-0.35", "leave-0.30", "ask"), ("leave-0.30", "so-0.35", "open"), ("so-0.35", "c2-0.30", "out"), ("c2-0.30", "every-0.35", "where"), ("every-0.35", "leave2-0.35", "tap"), ("leave2-0.35", "c3-0.30", "leave"), ("c3-0.30", "end+9", "last"))
KITCHEN, HILL = ("hook", "tap", "leave", "last"), ("ask", "open", "out", "where")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)))


def flash(T, t, w, t0, t1):
    """The hook shows the end of the roof fall for a moment: the same scene, by the clock of the real one."""
    return ("fall", T("down-2.25") + t - t0, T("behind-0.15"), T("c1-0.35")) if w == "flash" else (w, t, t0, t1)


def build(st):
    import bpy
    import birch as BI
    import eire as E
    import mine as M
    import nstage
    from mathutils import Vector
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun = sc.camera, bpy.data.objects["moon"]
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.cam_o.data.dof.aperture_fstop = 5.6
    st.sky, st.sc = BI.sky(sc), sc
    m = st.m = M.mats()
    st.drift, st.kit, st.mouth = M.Drift(m, random.Random(3)), M.Kitchen(m, random.Random(3)), M.Mouth(m, random.Random(3))
    st.stars = __import__("arctic").stars(random.Random(8), 700)
    st.stars = bpy.data.objects["stars"]
    st.sign = st.mouth.sign(m, "MINE CLOSED", (0, -0.262, 2.47), "Inter-Black.otf")
    st.gp = M.Miner(m, "gp", 1.12, "denim", "khaki", "brown", 0.5, 3, 7000)
    st.nw = M.Miner(m, "nw", 1.16, "wool3", "pants2", "black", 0.0, 5, 4000)
    st.men = [M.Miner(m, "ma", 1.10, "wool5", "pants", "white", 1.0, 9, 5000), M.Miner(m, "mb", 1.17, "wool6", "khaki", "red", 0.5, 11, 4000)]
    st.tom = [M.Tommy(m, f"t{k}", (0.41, 0.38, 0.43)[k], ("wool6", "khaki", "denim")[k], "white", 11 + k, 7000) for k in range(3)]
    st.stick, st.candle = M.sticking_tommy(m, (0.735, 3.03, 1.53))
    st.crust, st.pasty, st.bit = M.pasty("crustp", m, None, 0.42, 1.0, 5), M.pasty("wholep", m), M.pasty("bitp", m, None, 0.74, 1.0, 5)
    st.pail, st.dust, st.fall, st.sparks = M.Pail(m), M.Dust(m), M.Fall(m), M.Sparks(m, 26)
    st.box = M.H.empty("box")
    for k, (c, s) in enumerate((((0, 0, 0.225), (0.42, 0.34, 0.45)), ((0, -0.178, 0.12), (0.40, 0.016, 0.10)), ((0, -0.178, 0.34), (0.40, 0.016, 0.10)))):
        M.bx("k_box", c, s, m["board"], st.box, 0.006)
    ch = M.D.mat("k_chalk", (0.80, 0.79, 0.74), 1.0, (0.55, 0.54, 0.50), 90, 0.5)
    st.chalk = [M.D.tube("k_chalko", [Vector((0.006 * abs(k - 1), -0.046 + 0.044 * k, 0.085)), Vector((0.006 * abs(k - 1) - 0.002, -0.043 + 0.044 * k, 0.0)), Vector((0.006 * abs(k - 1), -0.049 + 0.044 * k, -0.085))], 0.0062, ch, None) for k in range(3)]
    st.me = E.myhand("me", m, m["skinm"], m["nail"], m["denim"], 1, 0.085, 0.60, size=0.96)
    st.pinch = E.myhand("gph", m, m["skinm"], m["nail"], m["denim"], 1, 0.085, 0.60, size=1.0)
    st.area = []
    for k in range(3):
        li = bpy.data.lights.new(f"fill{k}", "AREA")
        o = bpy.data.objects.new(f"fill{k}", li)
        o.visible_camera = o.visible_glossy = False
        sc.collection.objects.link(o)
        st.area.append(o)
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


WARM, COLD = (1.0, 0.68, 0.38), (0.46, 0.62, 1.0)
RUN = 3.1


def animate(st, f):
    import bengal as B
    import birch as BI
    import mine as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t, t0, t1 = flash(T, t, shot(T, t)[0], *shot(T, t)[1:])
    cam = f["cam"].translation
    on = lambda *a: w in a    # noqa: E731
    at = lambda x, y, h=0.0, z=0.0: tr((x, y, z)) @ rot(h, 4, "Z")    # noqa: E731
    # ---- everything away
    for a in st.area:
        a.data.energy = 0
    for g in (st.gp, st.nw, *st.men):
        g.hide(), g.lamp.set(0)
    for g in st.tom:
        g.hide(), g.light(0)
    for e in (st.crust, st.pasty, st.bit, st.pail.root, st.box, *st.chalk):
        e.matrix_world = M.FAR
    st.me.place(), st.pinch.place()
    st.dust.hide(), st.fall.hide(), st.sparks.set(), st.drift.rest()
    under = w not in KITCHEN + HILL
    st.candle(dict(gold=42.0, crust=11.0, whole=11.0, silent=8.0, friend=9.0, bad=5.0).get(w, 24.0) if under and w not in ("small", "hands", "face", "gone", "run", "fall") else 0.0, t)
    st.stars.hide_render = w not in ("out", "where")
    st.sun.data.energy = 0
    st.kit.lamp.set(0)
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    sc = st.sc
    knocks = [T(k) + a for k in ("k0", "kk") for a in KN]
    # ---- light
    if under:
        st.sky((0, 0, 0), (0, 0, 0), 0), BI.mist((0.004, 0.003, 0.0025))
        sc.view_settings.exposure = 0.75
        st.dust.motes(t, cam + (f["cam"].to_3x3() @ V3((0, 0, -1.6))))
    elif w in KITCHEN:
        st.sky((0.010, 0.014, 0.024), (0.006, 0.010, 0.020), 1.0), BI.mist((0.01, 0.01, 0.01))
        sc.view_settings.exposure = 0.55
        q = 1.0 if w != "last" else 1.0
        fill(st, 0, (KX + 1.35, -1.25, 2.35), (KX + 0.1, 0, 1.4), 0.22, 14 * q, (1.0, 0.66, 0.34))
        fill(st, 1, (KX - 2.1, -1.9, 1.9), (KX, 0, 1.3), 0.45, 20, (0.34, 0.50, 1.0))
    # ---- the kitchen
    if w in KITCHEN:
        hits = knocks[:3]
        taps = []
        if w == "tap":
            st.kit.lamp.set(0.85, t)
            taps = [T("every") + 0.2 + 0.31 * k + 0.05 * S(k * 2.7) for k in range(16)]
        gone = w in ("tap",)
        st.kit.set(t, hits, crust=0.0 if gone else 1.0)
        if w == "tap":                                          # light ones: the paper hardly moves, the cups do
            r = sum(math.exp(-(t - h) / 0.16) * S(46 * (t - h)) for h in taps if t > h)
            for k, c in enumerate(st.kit.cups):
                c.rotation_euler = (0.045 * r * C(k * 1.9), 0.03 * r * S(k * 2.3), 0)
        if w == "hook":                                         # the lamp on the old helmet answers: a spark at each knock, and after the third it burns
            z = sum(math.exp(-(t - h) / 0.11) for h in hits if t > h)
            st.kit.lamp.set(min(1.3, z + 0.85 * ease(t, hits[2] + 0.02, hits[2] + 0.30)), t)
            st.dust.grit([(h, (KX + 0.10, -0.035, 1.44), 0.055, 0.012, 1.0) for h in hits], t, 1.064)
        if w == "last":                                         # it burns until the word, then it goes out
            st.kit.lamp.set(0.85 * (1 - ease(t, T("stopped2-0.10"), T("stopped2+0.12"))), t)
        if w == "leave":
            st.kit.lamp.set(0.85, t)
            q = ease(t, T("leave2-0.30"), T("leave2+0.45"))
            r = ease(t, T("leave2+0.75"), T("leave2+1.45"))
            c = V3((KX + 0.02, -0.060, 1.075)) + V3((0.10, -0.22, 0.13)) * (1 - q)
            st.kit.crust.matrix_world = tr(c) @ rot(0.55, 4, "Z") @ tr((-0.068, 0, 0))
            F = V3((-0.38, 0.86, -0.34)).normalized()
            wp = c + V3((0, 0, 0.020)) - F * 0.150 + V3((0.13, -0.30, 0.05)) * r
            st.me.set([0.34 - 0.16 * r, 0.40 - 0.18 * r, 0.46 - 0.18 * r, 0.52 - 0.2 * r], 0.46 - 0.3 * r)
            st.me.place(B.grip(wp + V3((0, 0, 0.030)), F, (-0.35, 0.10, -1)))
            for o in st.kit.crumbs:
                o.hide_render = False
            fill(st, 2, (KX + 0.55, -1.3, 1.75), (KX + 0.08, -0.15, 1.12), 0.3, 3.0, (1.0, 0.74, 0.46))
        return
    # ---- outside
    if w in HILL:
        g = st.mouth
        if w == "ask":
            st.sky((0.66, 0.42, 0.27), (0.16, 0.22, 0.38), 0.8), BI.mist((0.30, 0.24, 0.22))
            st.sun.data.energy, st.sun.data.color, d = 3.2, (1.0, 0.62, 0.34), (-0.55, 0.62, -0.42)
            sc.view_settings.exposure = 0.35
            g.open(0.0)
            for k, (m_, x, y, h) in enumerate(((st.gp, 0.10, -4.6, PI + 0.05), (st.nw, 0.95, -4.9, PI + 0.18), (st.men[0], -0.78, -4.8, PI - 0.15), (st.men[1], -1.52, -4.3, PI - 0.28))):
                m_.pose(at(GX + x, y, h, float(g.h(x, y)) + 0.02), nod=0.10 if k else 0.02, turn=0.05 * S(0.5 * t + k), drop=0.006 * S(1.3 * t + k) + 0.006)
        else:
            q = w == "open"
            st.sky((0.090, 0.115, 0.170) if q else (0.040, 0.062, 0.115), (0.030, 0.046, 0.092) if q else (0.010, 0.017, 0.042), 1.0), BI.mist((0.040, 0.055, 0.086) if q else (0.018, 0.028, 0.050))
            st.sun.data.energy, st.sun.data.color, d = 1.5, (0.52, 0.68, 1.0), (-0.5, 0.6, -0.7)
            sc.view_settings.exposure = 0.95
            g.open(ease(t, T("leave-0.25"), T("few+0.35")) if q else 1.0)
        st.sign.hide_render = False
        for o in M.fam(st.sign):
            o.hide_render = w != "ask"
        st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        if w == "out":
            v = 0.46
            for k, h in enumerate(st.tom):
                s = v * (t - t0) + 1.55 - 0.78 * k
                x, y = 0.02 + 0.05 * (-1) ** k + 0.10 * max(0, s - 1.6), 0.35 - s
                h.walk(at(GX + x, y, 0.10, float(g.h(x, y)) + 0.035), s / 0.41 * 1.0, nod=0.0, turn=0.25 * S(0.9 * t + 2 * k) if k != 1 else 0.0)
                h.look(yaw=14 * S(0.8 * t + k), lids=min(1, abs((t * 0.7 + k * 0.37) % 1 - 0.5) / 0.05)), h.light(1.0, t, k)
            P = []
            for k in range(16):
                s = v * (t - t0) + 1.55 - 0.78 * (k + 3)
                P.append(V3((GX + 0.10 * S(k * 1.7), 0.35 - s, 0.62 + 0.02 * S(6 * t + k))) if 0.35 - s < 4.1 else None)
            st.sparks.set(P, 0.0105, t)
            fill(st, 0, (GX + 1.2, -4.2, 1.1), (GX, -2.0, 0.45), 0.6, 13.0, WARM)
        if w == "where":
            P = []
            for k in range(26):
                u = 0.040 * k + 0.012 * (t - t0)
                x, y = 1.9 + 8.2 * S(2.9 * u) * (0.35 + u) + 1.2 * S(7 * u), 1.4 + 17.0 * u
                P.append(V3((GX + x, y, float(g.h(x, y)) + 0.62)))
            st.sparks.set(P, 0.062, t)
        return
    # ---- half a mile down
    gp, nw = st.gp, st.nw
    seat = at(*SEAT, -PI / 2)
    sit = dict(drop=0.285, lean=0.02, feet=((-0.13, -0.42, 0, 0), (0.13, -0.38, 0, 0)), knees=(0.10, 0.10))
    on_ledge = lambda e, q=0.0, dx=0.0: setattr(e, "matrix_world", tr((0.875, LY - 0.05, LZ - 0.006 + 0.0)) @ rot(2.2 + q, 4, "Z") @ tr((dx, 0, 0)))    # noqa: E731
    if w == "gold":
        st.box.matrix_world = at(SEAT[0], SEAT[1], -PI / 2)
        st.pail.root.matrix_world = tr((0.16, 3.66, 0.045))
        c = V3((0.24, 3.90, 1.02)) + V3((0.10, 0.02, 0.22)) * ease(t, T("under+0.2"), T("under+0.9")) * (1 - ease(t, T("every2"), T("every2+0.8")))
        F = V3((0.25, -0.35, 0.75)).normalized()
        gp.pose(seat, nod=0.12, turn=-0.30, hands=(None, B.grip(c - F * 0.10, F, V3((1, 0.2, 0.1)))), **sit)
        gp.hands[1].set([0.55, 0.6, 0.62, 0.7], 0.6)
        st.crust.matrix_world = tr(c + F * 0.02 + V3((0.03, 0, 0.02))) @ rot(1.3, 4, "Z") @ rot(-0.9, 4, "Y") @ tr((-0.07, 0, 0))
        gp.look(yaw=-8, lids=blink("half", "every2+0.3")), gp.lamp.set(0.75, t)
        nw.pose(at(-0.35, 6.9, PI + 0.25), nod=0.1, lean=0.08), nw.lamp.set(1.0, t, 2)
        st.men[1].pose(at(0.42, 8.6, PI - 0.4), nod=0.0), st.men[1].lamp.set(0.8, t, 3)
        fill(st, 0, (-0.7, 1.6, 1.8), (0.4, 4.0, 0.9), 0.7, 24, WARM)
        fill(st, 1, (0.0, 11.5, 1.9), (0.0, 7.0, 0.8), 0.9, 26, (0.60, 0.74, 1.0))
    elif w == "crust":
        q, r = ease(t, t0 + 0.05, T("last+0.40")), ease(t, T("last+0.75"), T("last+1.55"))
        c = V3((0.865, LY - 0.05, LZ + 0.012)) + V3((-0.22, -0.05, 0.13)) * (1 - q)
        st.crust.matrix_world = tr(c + V3((0, 0, -0.016))) @ rot(2.2, 4, "Z") @ tr((-0.070, 0, 0))
        F = V3((0.90, 0.30, -0.36)).normalized()
        st.pinch.set([0.34 - 0.16 * r, 0.40 - 0.18 * r, 0.46 - 0.18 * r, 0.52 - 0.2 * r], 0.46 - 0.3 * r)
        st.pinch.place(B.grip(c + V3((0, 0, 0.034)) - F * 0.150 + V3((-0.34, -0.12, 0.10)) * r, F, (0.10, 0.1, -1)))
        fill(st, 0, (0.10, LY - 0.9, 1.9), (0.86, LY, 1.15), 0.35, 1.7, WARM), fill(st, 1, (0.2, LY + 1.1, 1.75), (0.95, LY, 1.2), 0.35, 2.0, COLD)
    elif w in ("small", "gone", "hands", "face"):
        P = ((-0.30, 6.0, 0.20), (0.28, 6.35, -0.20), (0.02, 7.4, 0.0))
        lit = [ease(t, a, a + 0.12) for a in ((T("a3+0.15"), T("two-0.05"), T("two+0.30")) if w == "small" else (t0 - 1,) * 3)]
        if w == "gone":
            lit = [1 - ease(t, a, a + 0.07) for a in (T("ever2-0.1"), T("see-0.15"), T("hardly+0.05"))]
        for k, g in enumerate(st.tom):
            x, y, h = P[k]
            if w in ("hands", "face") and k == 0:
                x, y, h = 0.0, 6.0, 0.0
            kw = dict(turn=0.10 * S(0.8 * t + 2 * k), nod=0.02)
            M_ = at(x, y, h, 0.012)
            if w == "hands" and k == 0:
                g.pose(M_, **kw)
                u = ease(t, t0 - 0.2, T("big+0.35"))
                hd = [B.grip(V3((s * 0.072, 5.862, 0.285 + 0.125 * u)), V3((s * 0.16, -0.05, 1)), V3((-s * 0.25 * 1, 1 - 2 * ease(t, T("big+0.30"), T("big+0.75")), 0.02))) for s in (-1, 1)]
                g.pose(M_, hands=hd, **kw)
                for j, q in enumerate(g.hands):
                    c = [0.10 + 0.16 * max(0, S(5.5 * t + 0.9 * i + j)) for i in range(4)]
                    q.set(c, 0.1)
            else:
                g.pose(M_, **kw)
                for q in g.hands:
                    q.set([0.25, 0.3, 0.32, 0.36], 0.25)
            g.look(yaw=6 * S(0.9 * t + k) if w != "face" else lerp(t, (t0, 16), (t0 + 0.35, 16), (t0 + 0.5, 0), (t1, 0)), lids=blink("little+0.35") if w == "face" else 1.0), g.light(lit[k], t, k)
        k = max(lit)
        fill(st, 0, (0.75, 4.7, 1.45), (0, 6.2, 0.4), 0.5, dict(small=11, gone=11, hands=9, face=5.5)[w] * k, WARM)
        fill(st, 1, (-0.5, 9.5, 1.7), (0, 6.6, 0.4), 0.7, 14 * k + 10 * (w == "gone") * (1 - k), (0.55, 0.70, 1.0))
        fill(st, 2, (-0.62, 5.0, 1.0), (0, 6.0, 0.45), 0.4, dict(small=2.0, gone=2.0, hands=2.0, face=1.6)[w] * k, COLD)
        if w == "gone" and k < 0.02:                            # when the last lamp is out, there is nobody there
            for g in st.tom:
                g.hide()
    elif w == "ear":
        br = 0.006 * S(1.8 * t)
        G = at(0.66, 3.98, -0.32)
        F = V3((0.10, -0.12, 1)).normalized()
        gp.pose(G, tilt=0.30, turn=0.10, nod=0.02 + br, roll=0.07, hands=(None, B.grip(V3((0.905, 3.80, 1.36)), F, V3((1, 0, 0)))))
        gp.hands[1].set([0.05, 0.04, 0.05, 0.08], 0.05)
        gp.look(yaw=lerp(t, (t0, 0), (T("tapping"), 0), (T("tapping+0.12"), 18), (t1, 18)), lids=blink("tapping+0.75")), gp.lamp.set(0.9, t)
        st.dust.grit([(T("tapping") + 0.1 + 0.42 * k, (0.90, 3.72 + 0.10 * k, 1.86), 0.03, 0.05, 0.6) for k in range(4)], t)
        fill(st, 0, (-0.75, 2.9, 1.75), (0.7, 3.95, 1.5), 0.6, 13, WARM)
        fill(st, 1, (-0.2, 6.6, 1.9), (0.7, 4.0, 1.5), 0.5, 9, COLD)
    elif w == "bad":                                            # from inside the hole
        on_ledge(st.crust, 0.0, -0.070)
        q = ease(t, T("some-0.1"), T("some+0.8"))
        st.men[0].pose(at(0.06 + 0.08 * q, LY - 0.27, PI / 2 + 0.10), lean=0.16 + 0.10 * q, nod=0.10, turn=0.10)
        nw.pose(at(-0.10, LY + 0.34, PI / 2 - 0.10), lean=0.12, nod=0.10 + 0.05 * S(2.2 * t), turn=-0.25 * ease(t, T("bad-0.2"), T("bad+0.3")))
        for k, g in enumerate((st.men[0], nw)):
            g.look(yaw=0, pitch=-10, lids=0.75 * blink("bad-0.1")), g.lamp.set(0.10, t, k)
        fill(st, 0, (0.50, LY - 0.75, 1.02), (0.05, LY, 1.55), 0.30, 5.0, WARM), fill(st, 2, (0.55, LY + 0.75, 1.55), (-0.05, LY + 0.3, 1.5), 0.30, 7.0, WARM)
        fill(st, 1, (-0.6, LY - 1.6, 1.95), (0.0, LY, 1.5), 0.6, 14, COLD)
    elif w == "friend":
        r = ease(t, T("only-0.3"), T("only+0.45"))              # it comes out, feels for the crust, and pulls it in
        b = ease(t, T("friends-0.05"), T("friends+0.80"))
        g = st.tom[0]
        z0 = LZ + 0.090 - 0.507
        c = V3((0.875, LY - 0.03, LZ + 0.004))
        pull = V3((0.30, 0.055, 0.004)) * b
        w0 = V3((1.24, LY + 0.05, LZ + 0.075)) * (1 - r) + V3((0.985, LY + 0.012, LZ + 0.078)) * r + pull
        P_ = at(1.165 + 0.24 * b, LY + 0.075, -PI / 2, z0)
        F = V3((-1, -0.22, -0.32 - 0.05 * r)).normalized()
        hm = B.grip(w0, F, V3((-0.3, 0, -1)))
        g.pose(P_, hands=(None, hm))
        cu = ease(t, T("only+0.45"), T("friends-0.05"))
        g.hands[1].set([0.10 + 0.34 * cu, 0.10 + 0.38 * cu, 0.12 + 0.38 * cu, 0.14 + 0.40 * cu], 0.10 + 0.35 * cu)
        for e in (g.root, g.arms[0][0], g.arms[0][1], g.hands[0].root):
            e.matrix_world = M.FAR
        st.crust.matrix_world = tr(c + pull + V3((0, 0, -0.010))) @ rot(2.2, 4, "Z") @ tr((-0.070, 0, 0))
        st.pail.root.matrix_world = M.FAR
        fill(st, 0, (0.05, LY - 0.55, 1.62), (0.95, LY, 1.20), 0.30, 3.4, WARM)
        fill(st, 1, (0.2, LY + 1.1, 1.75), (0.95, LY, 1.2), 0.35, 2.5, COLD)
    elif w in ("found", "ate"):
        q = ease(t, T("found-0.10"), T("found+0.55"))
        G = at(0.10, LY - 0.08, 0.38)
        h2 = lerp(t, (T("laughed-0.1"), 0), (T("laughed+0.12"), 1), (T("laughed+0.85"), 1), (T("laughed+1.15"), 0)) if w == "ate" else 0.0
        e = ease(t, T("ate-0.45"), T("ate-0.05")) if w == "ate" else 0.0
        o = ease(t, T("ate+0.45"), T("ate+0.95")) if w == "ate" else 0.0
        jaw = 0.55 * h2 * (0.6 + 0.4 * abs(S(11 * t))) + 0.75 * max(0, 1 - abs(t - T("ate-0.05")) / 0.22) + (0.28 * abs(S(7.5 * t)) if t > T("ate+0.15") else 0)
        kw = dict(nod=0.10 - 0.26 * h2 + 0.10 * e, turn=0.10 - 0.1 * e, lean=0.03 - 0.06 * h2)
        nw.pose(G, **kw)
        mouth = nw.T @ V3((0.0, -0.150, 1.392))
        c = V3((0.24, LY - 0.40, 1.30)) + V3((0, 0, -0.16)) * (1 - q)
        c = c * (1 - e) + (mouth + V3((0.012, -0.050, -0.012))) * e
        c = c + V3((0.14, -0.10, -0.24)) * o
        F = V3((-0.35, 0.22, 0.90)).normalized()
        nw.pose(G, hands=(None, B.grip(c - F * 0.112 + V3((0.012, -0.036, 0)), F, V3((-0.35, 0.94, 0)))), **kw)
        nw.hands[1].set([0.50, 0.52, 0.60, 0.68], 0.62)
        eaten = w == "ate" and t > T("ate+0.02")
        (st.bit if eaten else st.crust).matrix_world = tr(c) @ rot(0.4, 4, "Z") @ rot(-1.25, 4, "Y") @ tr((-0.085 if eaten else -0.070, 0, -0.015))
        nw.look(yaw=10 * (1 - e), pitch=-14 * (1 - h2) * (1 - e), lids=(1 - 0.55 * h2) * blink("found+0.5", "ate+0.7"), mouth=min(1, jaw)), nw.lamp.set(0.5, t)
        fill(st, 0, (-0.62, LY - 1.7, 1.75), (0.15, LY - 0.1, 1.45), 0.5, 15, WARM)
        fill(st, 1, (0.0, LY + 2.6, 1.95), (0.1, LY, 1.4), 0.6, 14, COLD)
    elif w == "silent":
        fill(st, 0, (0.10, LY - 0.9, 1.9), (0.86, LY, 1.15), 0.35, 1.7, WARM), fill(st, 1, (0.2, LY + 1.1, 1.75), (0.95, LY, 1.2), 0.35, 2.5, COLD)
    elif w == "days":
        for k, o in enumerate(st.chalk):
            z = ease(t, T("days") - 0.25 + 0.42 * k, T("days") + 0.0 + 0.42 * k)
            o.matrix_world = tr((0.772, 4.632, 1.36)) @ rot(0.75, 4, "Z") @ Matrix.Diagonal((1, 1, max(1e-4, z), 1)) if z > 0.01 else M.FAR
        st.box.matrix_world = at(SEAT[0], SEAT[1], -PI / 2)
        gp.pose(seat, nod=-0.05, turn=0.45, tilt=0.12, **sit)
        gp.look(yaw=20, lids=blink("nothing+0.2")), gp.lamp.set(0.6, t)
        fill(st, 0, (-0.75, 3.2, 1.7), (0.7, 4.3, 1.3), 0.5, 13, WARM)
        fill(st, 1, (-0.3, 6.8, 1.9), (0.6, 4.4, 1.3), 0.5, 10, COLD)
    elif w == "whole":
        q, r = ease(t, t0 + 0.02, T("whole-0.10")), ease(t, T("whole+0.10"), T("whole+0.80"))
        c = V3((0.875, LY - 0.02, LZ + 0.012)) + V3((-0.24, -0.06, 0.12)) * (1 - q)
        st.pasty.matrix_world = tr(c + V3((0, 0, -0.016))) @ rot(1.75, 4, "Z")
        F = V3((0.92, 0.10, -0.30)).normalized()
        st.pinch.set([0.36 - 0.18 * r, 0.40 - 0.18 * r, 0.44 - 0.18 * r, 0.50 - 0.2 * r], 0.52 - 0.35 * r)
        st.pinch.place(B.grip(c + V3((0, 0, 0.050)) - F * 0.150 + V3((-0.34, -0.12, 0.12)) * r, F, (0.10, 0.05, -1)))
        fill(st, 0, (0.10, LY - 0.9, 1.9), (0.86, LY, 1.15), 0.35, 1.7, WARM), fill(st, 1, (0.2, LY + 1.1, 1.75), (0.95, LY, 1.2), 0.35, 2.0, COLD)
    elif w == "wait":
        st.box.matrix_world = at(SEAT[0], SEAT[1], -PI / 2)
        st.pasty.matrix_world = tr((0.875, LY - 0.02, LZ - 0.004)) @ rot(1.75, 4, "Z")
        h = knocks[3:]
        n = ease(t, h[0], h[0] + 0.10)
        jolt = sum(math.exp(-(t - a) / 0.12) * (1 - math.exp(-(t - a) / 0.02)) for a in h if t > a)
        tn = lerp(t, (t0, 0.10), (T("waited+0.4"), 0.10), (T("waited+1.0"), -0.10), (h[2] + 0.35, -0.10), (h[2] + 0.75, 0.55), (t1, 0.62))
        gp.pose(seat, nod=0.05 * (1 - n) - 0.03 - 0.03 * jolt, turn=tn, **sit)
        gp.look(yaw=lerp(t, (t0, 6), (T("waited+0.8"), -10), (h[0], -10), (h[0] + 0.12, 0), (h[1] + 0.1, 0), (h[1] + 0.2, 24), (t1, 26)), lids=(1.0 + 0.12 * n) * blink("waited+0.35", "waited+1.3")), gp.lamp.set(0.6, t)
        st.dust.grit([(a, (0.90, SEAT[1] - 0.02, 1.62), 0.035, 0.12, 1.0) for a in h], t)
        fill(st, 0, (-0.85, 3.25, 1.75), (0.7, 4.0, 1.35), 0.5, 13, WARM)
        fill(st, 1, (-0.3, 6.2, 1.9), (0.6, 4.1, 1.35), 0.5, 10, COLD)
    elif w == "grab":
        q = ease(t, T("grabbed-0.15"), T("grabbed+0.22"))
        y = ease(t, T("grabbed+0.30"), T("grabbed+1.30"))
        Gn = at(-0.34, 3.62 - 0.35 * y, 0.35 - 0.25 * y)
        nw.pose(Gn, lean=0.02 + 0.16 * y, nod=0.05 - 0.15 * q, turn=0.65 * q - 0.3 * y, feet=((-0.085, -0.10 * y, 0, 0), (0.085, 0.16 * y, 0.02 * y, 0.3 * y)))
        nw.look(yaw=20 * q, lids=1.0 + 0.1 * q, mouth=0.45 * q)
        grab = nw.T @ V3((0.215, -0.045, 1.215))
        Gg = at(0.40 - 0.03 * q, 3.98 - 0.34 * y, -PI / 2 + 0.55 + 0.45 * y)
        F = (grab - V3((0.36, 3.95, 1.32))).normalized()
        hand = B.grip(grab - F * 0.134 + V3((0.30, 0.22, -0.20)) * (1 - q), F, V3((-0.25, 0.2, -1)))
        gp.pose(Gg, lean=0.10 * q, turn=0.05, hands=(hand, None))
        gp.hands[0].set([0.2 + 0.6 * q, 0.2 + 0.62 * q, 0.2 + 0.65 * q, 0.2 + 0.7 * q], 0.2 + 0.4 * q)
        gp.look(lids=1.05)
        gp.lamp.set(0.8, t), nw.lamp.set(0.8, t, 2)
        fill(st, 0, (-0.2, 1.7, 1.9), (0.0, 3.8, 1.3), 0.6, 22, WARM)
        fill(st, 1, (0.1, 6.8, 1.9), (0.0, 3.8, 1.3), 0.6, 18, COLD)
    elif w in ("run", "fall"):
        s = RUN * (t - T("ran-0.25"))
        for g, x, y, ph in ((gp, 0.27, 3.6, 0.0), (nw, -0.42, 2.95, 1.1)):
            yy = y - s
            if yy > -11.0:
                g.run(at(x, yy, 0.0, 0.02), s + ph, turn=0.10 * S(2 * t))
                g.look(lids=1.1, mouth=0.35), g.lamp.set(1.0, t, ph)
        sh = 0.0
        if w == "fall":
            t2, v = T("behind-0.10"), 19.4 / (T("down+0.05") - T("behind-0.10"))
            time_at = lambda y: t2 + (13.5 - y) / v    # noqa: E731
            front = 13.5 - v * (t - t2)
            st.fall.set(time_at, t), st.drift.broken(front, t)
            for k in range(34):                                 # the dust runs ahead of the stones
                r_ = st.dust.gr[k]
                y = front + 2.3 + 4.6 * r_[0] - 2.0 * ease(t, T("down-0.35"), T("down+0.35"))
                a = 0.95 * ease(t, t2 - 0.1, t2 + 0.6)
                near = max(0.0, y - (cam.y + 0.55))
                a = float(a * ease(y - cam.y, 0.9, 1.9))
                if k == 0:                                      # the last one reaches the lens and closes the picture
                    q = ease(t, T("down-0.05"), T("down+0.42"))
                    st.dust.c.set(0, (cam.x, cam.y + 1.5 - 0.9 * q, cam.z), cam, 1.0 + 2.2 * q, 1.6 * q, (0.050, 0.036, 0.024), 0.2)
                    continue
                st.dust.c.set(k, (1.5 * (r_[1] - 0.5), y, 0.35 + 1.5 * r_[2]), cam, 0.95 + 0.55 * r_[3], a * (0.9 if near > 0 else 1.3), (0.062 * (0.5 + r_[4] * 0.8), 0.043 * (0.5 + r_[4] * 0.8), 0.028 * (0.5 + r_[4] * 0.8)), 0.5 * t)
        else:
            st.dust.grit([(t0 + 0.12 * k, (0.1 * S(k), 2.2 - 0.9 * k, 2.0), 0.5, 0.25, 1.0) for k in range(5)], t)
        fill(st, 0, (0.2, cam.y - 0.3, 1.95), (0.0, cam.y + 3.0, 1.0), 0.7, 34, WARM)
        fill(st, 1, (0.0, min(12, 3.6 - s + 4.0), 1.9), (0.0, 3.0 - s, 1.2), 0.7, 22, COLD)
        if w == "fall":
            fill(st, 2, (0.0, max(cam.y + 0.6, front - 3.4), 1.05), (0.0, front + 1.6, 1.3), 0.9, 30 * ease(front - cam.y, -1.0, 4.0), (1.0, 0.80, 0.56))
        del sh


def focus(st, f):
    from mathutils import Vector
    T, t = st.T, f["t"]
    w, t, t0, _ = flash(T, t, shot(T, t)[0], *shot(T, t)[1:])
    c = f["cam"].translation
    s = RUN * (t - T("ran-0.25"))
    P = dict(hook=(KX, 0, 1.4), tap=(KX + 0.2, -0.1, 1.7), leave=(KX, -0.08, 1.1), last=(KX, 0, 1.4), gold=(0.55, 3.9, 1.2), crust=(0.86, LY - 0.05, LZ), small=(0, 6.1, 0.4), gone=(0, 6.1, 0.4), hands=(0, 5.87, 0.45), face=(0, 5.93, 0.62),
             ear=(0.7, 3.9, 1.55), bad=(0.12, LY, 1.5), friend=(0.88, LY, LZ), found=(0.2, LY - 0.3, 1.4), ate=(0.12, LY - 0.2, 1.5), silent=(0.95, LY, LZ), days=(0.74, 4.66, 1.36), whole=(0.86, LY, LZ), wait=(0.55, 4.0, 1.4), grab=(0, 3.7, 1.4),
             run=(0, 3.0 - s, 1.3), fall=(0, max(c.y + 1.2, 3.0 - s), 1.3), ask=(GX, -4.6, 1.3), open=(GX, -0.1, 1.2), out=(GX, -1.3, 0.5), where=(GX, 9, 5))[w]
    return max(0.12, (Vector(P) - c).length)


def movers(st):
    import timber as W
    mesh = lambda *r: [o for q in r for o in W.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    man = lambda g: [o for o in g.parts() if not o.name.startswith(("l_beard", "h_hair", "k_flame", "k_taper"))]    # noqa: E731
    out = {g.name: man(g) for g in (st.gp, st.nw, *st.men, *st.tom)}
    out.update(box=mesh(st.box), pail=mesh(st.pail.root), me=mesh(st.me.root), pinch=mesh(st.pinch.root), posts=[o for e, p, y in st.drift.sets for q in p for o in W.fam(q) if o.name.startswith(("k_post", "k_cap"))], slab=[st.drift.slab])
    return out, ("k_", "g_", "q_", "l_beard", "stars", "h_hair")


H0 = look((KX - 0.02, -1.62, 1.46), (KX - 0.02, 0.0, 1.415), 30)
HK = lambda d: look((KX - 0.02 - 0.11 * (1.62 - d), -d, 1.46 + 0.17 * (1.62 - d)), (KX - 0.02 - 0.14 * (1.62 - d), 0.0, 1.415 + 0.24 * (1.62 - d)), 30)    # each knock throws us closer  # noqa: E731
R0 = 3.05                                                       # how far ahead of them the camera runs


def runner(a, b, d0, x, z, ln, zq=1.25):
    """The camera goes backwards ahead of the runners."""
    A, B_ = sec(a), sec(b)
    out = []
    for k in range(5):
        u = A + (B_ - A) * k / 4
        y = 2.95 - RUN * (u - sec("ran-0.25")) - d0
        out.append((u, *look((x, y, z), (-0.05, y + d0, zq), ln, *(("cut",) if k == 0 else ()))))
    return out


CAMERA = [
    (0, *H0), ("k0+0.35", *H0), ("k0+0.42", *HK(1.40)), ("k0+0.90", *HK(1.38)), ("k0+0.97", *HK(1.18)), ("k0+1.45", *HK(1.16)), ("k0+1.52", *HK(0.98)), ("get-0.20", *HK(0.95)),
    ("get-0.20", *look((0.16, -5.5, 0.62), (0.0, 2.0, 1.22), 23, "cut")), ("a2-0.25", *look((0.14, -6.0, 0.60), (0.0, 2.0, 1.22), 23)),
    ("a2-0.25", *look((-0.48, 0.85, 1.34), (0.26, 4.0, 1.02), 24, "cut")), ("last-0.30", *look((-0.40, 1.65, 1.32), (0.34, 4.0, 1.04), 26)),
    ("last-0.30", *look((0.26, LY - 0.78, 1.52), (0.85, LY + 0.02, 1.215), 36, "cut")), ("a3-0.25", *look((0.31, LY - 0.70, 1.49), (0.86, LY + 0.02, 1.215), 38)),
    ("a3-0.25", *look((-0.05, 4.15, 0.56), (0.0, 6.3, 0.46), 31, "cut")), ("big-0.20", *look((-0.05, 4.40, 0.55), (0.0, 6.3, 0.46), 33)),
    ("big-0.20", *look((0.03, 5.22, 0.50), (0.0, 6.0, 0.475), 44, "cut")), ("little-0.20", *look((0.02, 5.28, 0.50), (0.0, 6.0, 0.48), 46)),
    ("little-0.20", *look((0.09, 5.45, 0.585), (0.0, 6.0, 0.665), 45, "cut")), ("hardly-0.25", *look((0.08, 5.49, 0.585), (0.0, 6.0, 0.665), 47)),
    ("hardly-0.25", *look((-0.05, 4.40, 0.55), (0.0, 6.3, 0.46), 33, "cut")), ("tapping-0.60", *look((-0.05, 4.55, 0.55), (0.0, 6.3, 0.46), 34)),
    ("tapping-0.60", *look((-0.28, 2.86, 1.52), (0.66, 3.96, 1.53), 38, "cut")), ("a4-0.30", *look((-0.20, 2.95, 1.52), (0.68, 3.96, 1.54), 41)),
    ("a4-0.30", *look((1.36, LY + 0.055, LZ + 0.115), (0.10, LY + 0.02, 1.40), 21, "cut")), ("said2-0.25", *look((1.30, LY + 0.055, LZ + 0.115), (0.10, LY + 0.02, 1.42), 22)),
    ("said2-0.25", *look((0.24, LY - 0.72, 1.45), (0.90, LY + 0.03, 1.215), 39, "cut")), ("b1-0.30", *look((0.30, LY - 0.64, 1.43), (0.93, LY + 0.04, 1.225), 42)),
    ("b1-0.30", *look((-0.42, LY - 1.62, 1.42), (0.14, LY - 0.1, 1.40), 36, "cut")), ("laughed-0.15", *look((-0.38, LY - 1.50, 1.43), (0.14, LY - 0.1, 1.42), 37)),
    ("laughed-0.15", *look((-0.20, LY - 1.10, 1.46), (0.12, LY - 0.1, 1.50), 40, "cut")), ("b2-0.25", *look((-0.17, LY - 1.00, 1.47), (0.12, LY - 0.1, 1.50), 42)),
    ("b2-0.25", *look((0.24, LY - 0.72, 1.45), (0.90, LY + 0.03, 1.215), 38, "cut")), ("b3-0.30", *look((0.50, LY - 0.36, 1.34), (1.00, LY + 0.05, 1.25), 44)),
    ("b3-0.30", *look((-0.10, 3.78, 1.42), (0.70, 4.60, 1.33), 34, "cut")), ("fourth-0.35", *look((-0.04, 3.84, 1.41), (0.70, 4.60, 1.33), 36)),
    ("fourth-0.35", *look((0.26, LY - 0.78, 1.52), (0.85, LY + 0.02, 1.215), 36, "cut")), ("waited-0.40", *look((0.31, LY - 0.70, 1.49), (0.86, LY + 0.02, 1.215), 38)),
    ("waited-0.40", *look((-0.62, 3.42, 1.36), (0.64, 3.95, 1.33), 33, "cut")), ("kk+0.10", *look((-0.52, 3.46, 1.37), (0.64, 3.96, 1.36), 36)), ("b5-0.30", *look((-0.40, 3.52, 1.38), (0.64, 3.98, 1.38), 38)),
    ("b5-0.30", *look((0.02, 1.72, 1.50), (0.0, 3.8, 1.29), 31, "cut")), ("ran-0.25", *look((0.02, 1.30, 1.50), (0.0, 3.5, 1.27), 31)),
    *runner("ran-0.25", "behind-0.15", 2.0, 0.02, 1.20, 27),
    ("behind-0.15", *look((-0.06, -5.7, 1.05), (0.0, 2.0, 1.12), 25, "cut")), ("down+0.60", *look((-0.06, -6.3, 1.02), (0.0, 2.0, 1.12), 25)), ("c1-0.35", *look((-0.06, -6.8, 1.00), (0.0, 2.0, 1.12), 25)),
    ("c1-0.35", *look((GX + 0.55, -10.2, 1.62), (GX - 0.05, 0.0, 1.95), 27, "cut")), ("leave-0.30", *look((GX + 0.45, -8.9, 1.60), (GX - 0.05, 0.0, 1.90), 28)),
    ("leave-0.30", *look((GX - 0.55, -5.6, 1.30), (GX + 0.02, 0.0, 1.45), 29, "cut")), ("so-0.35", *look((GX - 0.42, -4.5, 1.26), (GX + 0.02, 0.0, 1.35), 30)),
    ("so-0.35", *look((GX + 0.55, -3.25, 0.50), (GX - 0.02, -1.0, 0.60), 30, "cut")), ("c2-0.30", *look((GX + 0.62, -4.55, 0.52), (GX - 0.02, -2.0, 0.60), 30)),
    ("c2-0.30", *look((GX - 4.2, -9.5, 2.0), (GX + 2.2, 9.0, 5.6), 25, "cut")), ("every-0.35", *look((GX - 4.0, -9.0, 2.3), (GX + 2.2, 9.0, 6.0), 25)),
    ("every-0.35", *look((KX + 0.40, -1.12, 1.62), (KX + 0.40, 0.0, 1.74), 32, "cut")), ("leave2-0.35", *look((KX + 0.37, -1.02, 1.60), (KX + 0.38, 0.0, 1.73), 32)),
    ("leave2-0.35", *look((KX - 0.10, -0.66, 1.31), (KX + 0.03, -0.05, 1.115), 34, "cut")), ("c3-0.30", *look((KX - 0.09, -0.62, 1.30), (KX + 0.03, -0.05, 1.115), 35)),
    ("c3-0.30", *look((KX - 0.02, -1.92, 1.47), (KX - 0.02, 0.0, 1.415), 30, "cut")), ("end", *H0),
]

EP = dict(
    slug="knocks", look="brass", choices=[], build=build, animate=animate, focus=focus, movers=movers, black=[("a2-0.37", "a2-0.25"), ("down+0.50", "c1-0.35")], black_from=None, live=True, camera=CAMERA,
    pairs=[("gp", "posts"), ("gp", "nw"), ("nw", "ma"), ("nw", "posts"), ("gp", "slab"), ("ma", "slab"), ("nw", "slab"), ("gp", "box"), ("gp", "pail"), ("t0", "t1"), ("t1", "t2"), ("gp", "ma"), ("ma", "mb")],
    mix=[
        ("wall_three", "k0+0.35", "k0+2.8", 1.25, dict(loop=False, fadein=0.001)), ("lamp_on", "k0+1.47", "k0+2.3", 0.30, dict(loop=False, fadein=0.001)), ("kitchen_clock", 0, "get-0.20", 0.30, dict(fade=0.02, fadein=0.02)), ("cave_in", "get-0.20", "a2-0.10", 0.95, dict(loop=False, fadein=0.03, fade=0.15, start=0.95)), ("drift_run", "get-0.20", "get+1.3", 0.60, dict(loop=False, fadein=0.03, fade=0.3)),
        ("mine_air", "a2-0.25", "kk-0.02", 0.60, dict(fade=0.05, fadein=0.05)), ("wool_coat", "under", "under+0.8", 0.30, dict(loop=False)), ("wool_coat", "last-0.30", "last+0.6", 0.32, dict(loop=False, rate=1.1)),
        ("candle_flare", "a3+0.12", "a3+0.9", 0.28, dict(loop=False, fadein=0.005)), ("candle_flare", "two-0.08", "two+0.7", 0.24, dict(loop=False, fadein=0.005)), ("candle_flare", "two+0.27", "two+1.0", 0.22, dict(loop=False, fadein=0.005)),
        ("lamp_out", "ever2-0.12", "ever2+0.4", 0.26, dict(loop=False, fadein=0.005)), ("lamp_out", "see-0.17", "see+0.4", 0.26, dict(loop=False, fadein=0.005)),
        ("rock_taps", "tapping-0.45", "b2-0.30", 0.62, dict(fade=1.2, fadein=0.02)), ("wool_coat", "only-0.3", "only+0.6", 0.20, dict(loop=False, rate=1.6)),
        ("wool_coat", "found-0.1", "found+0.8", 0.30, dict(loop=False)), ("crust_bite", "ate-0.07", "ate+1.8", 0.85, dict(loop=False, fadein=0.001)),
        ("chalk_three", "days-0.25", "days+1.4", 0.75, dict(loop=False, fadein=0.001)), ("wool_coat", "fourth-0.35", "fourth+0.8", 0.32, dict(loop=False)),
        ("rock_three", "kk+0.35", "b5-0.3", 1.30, dict(loop=False, fadein=0.001)), ("breath_in", "b4-0.35", "b4+0.1", 0.40, dict(loop=False, fadein=0.02)),
        ("wool_coat", "grabbed-0.1", "grabbed+0.6", 0.50, dict(loop=False, rate=1.3)), ("drift_run", "ran-0.25", "behind+1.45", 0.85, dict(loop=False, fadein=0.02)), ("cave_in", "down-3.20", "c1-0.4", 1.05, dict(loop=False, fadein=0.02)),
        ("mountain_night", "c1-0.35", "every-0.35", 0.42, dict(fade=0.3, fadein=0.6)), ("hut_turn", "leave-0.2", "few+0.4", 0.45, dict(loop=False, fadein=0.05)), ("rock_taps", "so-0.2", "c2-0.3", 0.12, dict(fade=0.4, fadein=0.3)),
        ("kitchen_clock", "every-0.35", "end", 0.30, dict(fade=0.02, fadein=0.03)), ("wall_taps", "every", "leave2-0.3", 0.80, dict(loop=False, fadein=0.001)), ("cup_down", "leave2+0.42", "leave2+1.2", 0.22, dict(loop=False, fadein=0.002)),
        ("lamp_off", "stopped2+0.0", "stopped2+0.8", 0.42, dict(loop=False, fadein=0.001)),
    ],
    sound=dict(drone=[(0, 0.9), ("a2", 0.35), ("half", 0.6), ("a3", 0.5), ("little", 0.8), ("hardly", 0.5), ("tapping", 0.15), ("a4", 0.35), ("bad", 0.8), ("said2", 0.3), ("b1", 0.4), ("ate", 0.8), ("b2", 1.1), ("stopped", 0.05), ("b3", 0.5), ("fourth", 0.6), ("waited", 0.9),
                      ("kk", 0.04), ("b4", 1.0), ("b5", 1.3), ("ran", 1.8), ("behind", 2.0), ("down", 1.6), ("c1-0.5", 0.10), ("c1", 0.25), ("so", 0.45), ("c2", 0.4), ("every", 0.6), ("leave2", 0.4), ("c3", 0.5), ("stopped2", 1.3), ("end", 0.9)],
               booms=[("get-0.20", 0.55), ("a2-0.25", 0.30), ("little-0.20", 0.30), ("ate+0.0", 0.34), ("stopped+0.05", 0.50), ("stopped2-0.02", 0.60)], heart=[("waited-0.4", "kk"), ("b4", "ran-0.3")]),
    say=[
        dict(id="k0", hold=1.95),
        dict(id="a1", text="If you ever hear three knocks inside your wall... get out of the house.", post=0.8, marks={"three": "three", "get": "get"}),
        dict(id="a2", text="My grandfather worked in a gold mine, half a mile under the ground. And every day, he left them the last bite of his lunch.", post=0.55, marks={"gold": "gold", "half": "half", "under": "under", "every2": "every", "last": "last"}),
        dict(id="a3", voice="gramps", text="Tommyknockers. Two feet tall. Big hands. Little lamps. You hardly ever see 'em. You hear 'em. Tapping, in the rock.", post=0.8, marks={"two": "two", "big": "big", "little": "little", "hardly": "hardly", "ever2": "ever", "see": "see", "tapping": "tapping"}),
        dict(id="a4", text="Some men said they were bad luck. He said they were the only friends you had down there.", post=0.8, marks={"some": "some", "bad": "bad", "said2": "he", "only": "only", "friends": "friends"}),
        dict(id="b1", text="Then a new man found the crust. He laughed... and he ate it.", post=0.7, marks={"new": "new", "found": "found", "laughed": "laughed", "ate": "ate"}),
        dict(id="b2", text="And the tapping stopped.", post=1.3, marks={"stopped": "stopped"}),
        dict(id="b3", text="Three days, nothing. On the fourth, my grandfather left them his whole lunch. And he waited.", post=0.9, marks={"days": "days", "nothing": "nothing", "fourth": "fourth", "whole": "whole", "waited": "waited"}),
        dict(id="kk", hold=2.05),
        dict(id="b4", text="Three knocks. Right behind his head.", post=0.55, marks={"right": "right"}),
        dict(id="b5", text="He didn't ask why. He grabbed the new man, and he ran.", post=0.45, marks={"ask": "ask", "grabbed": "grabbed", "ran": "ran"}),
        dict(id="b6", text="And behind them... the whole mountain came down.", post=1.9, marks={"behind": "behind", "down": "down"}),
        dict(id="c1", text="When that mine closed for good, the men asked the company for one thing. Leave the door open a few more days... so the knockers could get out.", post=1.1, marks={"closed": "closed", "leave": "leave", "few": "few", "so": "so"}),
        dict(id="c2", text="Nobody knows where they all went. But every night, there's tapping in my kitchen wall. So I leave them a crust.", post=0.9, marks={"nobody": "nobody", "every": "every", "wall": "wall", "leave2": "leave"}),
        dict(id="c3", text="Tonight... it stopped.", post=1.7, marks={"tonight": "tonight", "stopped2": "stopped"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

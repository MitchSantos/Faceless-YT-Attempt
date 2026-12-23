"""Nightmare Minutes EP30, told: I Promised Her I'd Never Tell Anyone. No gore; the old man looks asleep.
Folklore (docs/horror/SLATE.md, story 30): Yuki-onna, the woman in the snow, as Lafcadio Hearn wrote her down in "Kwaidan" (1904): the hut, the breath, the promise, the wife who does
not age, the children for whose sake she spares him. The red umbrella, the tea, "Thank them", and the last thirty years are ours. The end is the beginning."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402

HU, ME, OLD, DY, HX1, HY = -40.0, -0.42, 0.42, -0.42, 1.55, 60.0             # as in fuyu.py and iwate.py
MK = json.loads((HERE.parents[1] / "assets/horror/yuki_vo.json").read_text())["marks"]
SEW, FARP, BED = (1.05, 0.75), (1.95, 1.25), (0.55, -0.35)                   # where she sews; far from the fire; where I lie at the end


def look(p, q, ln, *cut):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, ln, *cut)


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


SHOTS = (("0", "a2-0.25", "hook", "hut"), ("a2-0.25", "a3-0.30", "storm", "road"), ("a3-0.30", "a4-0.30", "sleep", "dark"), ("a4-0.30", "a5-0.30", "wake", "hut"), ("a5-0.30", "slowly-0.25", "breath", "hut"), ("slowly-0.25", "a6-0.30", "candle", "hut"),
         ("a6-0.30", "a7-0.40", "over", "hut"), ("a7-0.40", "a8-0.35", "morning", "dawn"), ("a8-0.35", "name-0.35", "meet", "day"), ("name-0.35", "a9-0.35", "under", "day"), ("a9-0.35", "a10-0.35", "kids", "lamp"), ("a10-0.35", "tea-0.50", "far", "lamp"),
         ("tea-0.50", "twenty-0.50", "tea", "lamp"), ("twenty-0.50", "a11-0.35", "ages", "lamp"), ("a11-0.35", "seem-0.25", "sew", "lamp"), ("seem-0.25", "y2-0.55", "once", "lamp"), ("y2-0.55", "a12-0.20", "tell", "lamp"), ("a12-0.20", "a14-0.35", "told", "lamp"),
         ("a14-0.35", "y4-0.40", "row", "cold"), ("y4-0.40", "a15-0.35", "thank", "cold"), ("a15-0.35", "a16-0.35", "gone", "cold"), ("a16-0.35", "a17-0.45", "empty", "grey"), ("a17-0.45", "last+1.55", "door", "now"), ("last+1.55", "end+9", "above", "now"))
# low sky, high sky, strength, mist, moon light, its colour, exposure
CO = (0.62, 0.76, 1.0)
LIGHT = {"hut": ((0.30, 0.40, 0.58), (0.10, 0.15, 0.27), 0.8, (0.215, 0.290, 0.430), 0.0, CO, 0.70), "dark": ((0.10, 0.15, 0.26), (0.03, 0.05, 0.10), 0.8, (0.040, 0.060, 0.100), 0.0, CO, 0.90),
         "road": ((0.075, 0.110, 0.185), (0.016, 0.028, 0.062), 1.0, (0.050, 0.075, 0.120), 0.5, CO, 0.55), "dawn": ((0.62, 0.66, 0.74), (0.34, 0.42, 0.56), 1.0, (0.40, 0.44, 0.52), 0.0, (1.0, 0.9, 0.8), 0.30),
         "day": ((0.42, 0.50, 0.64), (0.20, 0.28, 0.42), 1.0, (0.30, 0.36, 0.46), 0.6, CO, 0.30), "lamp": ((0.050, 0.065, 0.095), (0.030, 0.036, 0.050), 0.6, (0.030, 0.040, 0.060), 0.0, CO, 0.45),
         "cold": ((0.16, 0.22, 0.34), (0.06, 0.09, 0.16), 0.8, (0.120, 0.165, 0.260), 0.0, CO, 0.45), "grey": ((0.30, 0.34, 0.40), (0.16, 0.20, 0.26), 0.8, (0.100, 0.115, 0.140), 0.0, CO, 0.40), "now": ((0.26, 0.34, 0.50), (0.09, 0.13, 0.24), 0.8, (0.190, 0.250, 0.370), 0.0, CO, 0.45)}
WARM, COLD, FIRE = (1.0, 0.72, 0.46), (0.60, 0.78, 1.0), (1.0, 0.52, 0.20)
YEARS = (((0.62, 0.78, 1.0), 1.5), ((1.0, 0.72, 0.80), 1.7), ((0.72, 1.0, 0.55), 2.1), ((1.0, 0.56, 0.24), 1.7))      # the light in the paper: winter, spring, summer, autumn


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import fuyu as F
    import nstage
    J = F.J
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 500
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = F.mats()
    have = set(bpy.data.objects)

    def new():
        nonlocal have
        q = [o for o in bpy.data.objects if o not in have and o.type != "EMPTY"]
        have = set(bpy.data.objects)
        return q
    st.hut = F.Hut(m, sc, random.Random(3))
    st.place = dict(hut=new())
    st.room = J.Room(m, sc, random.Random(3))
    F.outside(m)
    st.lamp, st.tea, st.sew, st.row = F.Andon(m, sc), F.Tea(m), F.Sewing(m), F.Row(m, sc)
    st.obi = F.V.grid("o_obi", 260, 16, lambda u, v: (-0.10 + 1.15 * u + 0.10 * F.np.sin(9 * u) * (1 - u), 0.10 + 0.45 * u ** 2 + 0.22 * F.np.sin(5.2 * u) + 0.150 * (v - 0.5) * (0.75 + 0.25 * F.np.sin(13 * u)), 0.006 + 0.040 * F.np.abs(F.np.sin(8.5 * u + 0.4)) ** 3 * (0.4 + 0.6 * v)), m["obi"])
    st.place["room"] = new()
    st.yard, st.lan, st.umb = J.Yard(m, random.Random(6)), J.U.Light(sc), F.Umbrella(m)
    st.wa, st.wb = F.Walker(m, "w1", 1.08, 3), F.Walker(m, "w2", 1.0, 5)
    st.place["road"] = new()
    st.old, st.y = F.old_man(m), F.Yuki(m)
    st.mine = J.E.myhand("mine", m, m["kid"], m["nail"], m["indigo2"], 1, size=0.94)
    st.mist = F.Mist(16)
    fl, st.flakek = J.V.emit("z_flake", (0.84, 0.90, 1.0), 0.50)
    st.flakes = J.E.Specks("z_flakes", 1500, fl, 0.0056, 5, 0.9)
    st.flakes.o.visible_shadow = False
    st.halo = J.HU.halo("z_lh", (1.0, 0.66, 0.32))
    st.area = [_lamp(sc, f"fill{k}", "AREA") for k in range(4)]
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 28
    st.said = BI.words("yuki", ("y1", "y2", "y3", "y4"))
    return sc


def _lamp(sc, name, kind):
    import bpy
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
    o.visible_camera = o.visible_glossy = False
    sc.collection.objects.link(o)
    return o


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import birch as BI
    import fuyu as F
    import numpy as np
    from mathutils import Matrix, Vector as V3
    J, B = F.J, F.B
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    lo, hi, k, mi, se, scol, ex = LIGHT[lk]
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.05
    st.sun.matrix_world = V3((0.46, 0.50, -0.55)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    for a in st.area:
        a.data.energy = 0
    y, old, mist = st.y, st.old, st.mist
    here = "hut" if lk in ("hut", "dark", "dawn") else "road" if lk in ("road", "day") else "room"
    for n, q in st.place.items():
        for o in q:
            o.hide_render = o.hide_viewport = n != here
    y.gone(), old.hide(), st.wa.hide(), st.wb.hide(), st.umb.put(), st.lan.set(), mist.off(), st.halo((0, 0, -400), cam, 1, 0)
    st.tea.put(), st.sew.put(), st.lamp.set()
    st.mine.root.matrix_world = J.FAR
    st.obi.hide_render = st.obi.hide_viewport = w != "gone"
    br = 0.008 * S(1.5 * t)
    said = BI.talk(st.said, t)
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.10 for a in ks])    # noqa: E731
    room, hut = dict(fire=0.8, blue=1.0), dict(open_=1.0)
    snow = None
    flat = lambda x, y_, s, z=0.045: B.grip(V3((x + s * 0.27, y_, z)), V3((0.0, -1, -0.12)), V3((0, 0.05, -1)))    # noqa: E731

    def white(k):
        """Her breath on the eye that looks."""
        if k > 0.003:
            mist.p.set(15, cam + f["cam"].to_3x3() @ V3((0, 0, -0.06)), cam, 0.42, float(min(1.0, k)), (0.80, 0.90, 1.0), w=float(0.2 * t))

    if here == "hut":
        if w not in ("wake", "sleep"):
            F.lay(old, HU + OLD, -0.52, turn=0.15)
        else:
            F.lay(old, HU + OLD, -0.52, turn=0.15, nod=0.004 * S(1.6 * t))
        old.look(lids=0.0)
    if w == "hook":
        y.dressed("white", "swept")
        q = ease(t, T("anyone-0.15"), T("anyone+0.75"))
        y.kneel((HU + OLD, 0.27, 0), 0, lean=0.80 + br, nod=0.42 - 0.05 * q, turn=-0.62 * q, hands=[flat(HU + OLD, -0.30, s) for s in (-1, 1)])
        y.look(yaw=-20 * q, lids=0.72 + 0.28 * q, mouth=0.0, jaw=0.22 * (1 - q))
        mist.stream(y.mouth(0.01), V3((HU + OLD, -0.55, 0.30)), cam, t, k=1.15 * (1 - 0.75 * q))
        fill(st, 0, (HU - 0.7, -0.9, 0.9), (HU + 0.4, -0.1, 0.5), 0.6, 8, (0.60, 0.76, 1.0))
        white(0.92 * (1.0 - ease(t, 0.0, 0.62))), hut.update(light=0.62)
        snow = "door"
    elif w == "storm":
        g = lambda x, yy: float(J.ground(x, yy))    # noqa: E731
        s = 0.95 * (t - t0)
        ya, yb = HY - 9.0 - s, HY - 9.7 - s
        st.wa.walk(tr((-0.32, ya, g(-0.3, ya) - 0.03)) @ rot(0.05, 4, "X"), 0.6 + s, nod=0.18), st.wb.walk(tr((0.36, yb, g(0.3, yb) - 0.03)) @ rot(0.05, 4, "X"), 0.9 + s, nod=0.18)
        h = st.wa.g.hands[0].root.matrix_world.translation
        st.lan.set(tr(V3((h.x - 0.02, h.y - 0.02, h.z - 0.02))), 1.15, t, (0.20 * S(2.3 * t), 0.16 * S(1.9 * t + 1)))
        at = V3((h.x, h.y, h.z - 0.20))
        st.halo(at + (cam - at).normalized() * 0.15, cam, 0.62, 0.34)
        fill(st, 0, (2.4, HY - 5.5, 3.5), (0, HY - 9.5, 1.0), 1.5, 60, COLD)
        snow = "storm"
    elif w in ("sleep", "wake"):
        wk = w == "wake"
        sh = 0.0 if wk else (0.012 * S(31 * t) * S(7 * t) if t > T("one-0.2") else 0.004 * S(26 * t) * S(3 * t))
        hut.update(open_=1.0 if wk else 0.012 + abs(sh), snow=1.0 if wk else 0.0, light=0.55 if wk else 0.9)
        fill(st, 0, (HU - 0.9, -1.4, 1.5), (HU + 0.5, -0.5, 0.2), 0.8, 7.0 if wk else 17.0, (0.50, 0.68, 1.0))
        if wk:
            a = T("open-0.35")
            q = ease(t, a - 0.45, a) * (1 - ease(t, a + 0.10, a + 1.0))
            if t >= a:
                y.dressed("white", "long"), y.stand((HU + HX1 + 0.18, DY, 0.02), -PI / 2, nod=0.10, sway=(0.35 * S(2.1 * t), 0.2 * S(1.7 * t))), y.look(lids=0.9)
            if q > 0:
                mist.cloud((HU + HX1 + 0.20, DY, 0.95), cam, t, r=0.42, k=1.7 * q, size=0.50, n=14)
            snow = "door"
    elif w in ("breath", "candle"):
        cl = w == "candle"
        y.dressed("white", "swept")
        y.kneel((HU + OLD, 0.27 if not cl else 0.13, 0), 0, lean=(0.80 if not cl else 0.56) + br, nod=0.42 if not cl else 0.20, hands=[flat(HU + OLD, -0.30 if not cl else -0.45, s) for s in (-1, 1)])
        y.look(lids=0.60, mouth=0.0, jaw=0.22, pitch=4)
        mist.stream(y.mouth(0.01), V3((HU + OLD, -0.56, 0.29)), cam, t, k=1.25, speed=0.42)
        if cl:
            fill(st, 0, (HU + OLD - 0.55, -0.95, 0.55), y.eyes(), 0.35, 3.2, (0.62, 0.78, 1.0))
        else:
            fill(st, 0, (HU - 0.7, -0.9, 0.9), (HU + 0.4, -0.1, 0.5), 0.6, 8, (0.60, 0.76, 1.0))
        hut.update(light=0.62)
        snow = "door"
    elif w in ("over", "above"):
        ov = w == "over"
        x, yy = (HU + ME, 0.27) if ov else BED
        c = ease(t, t0 - 0.2, t0 + (1.1 if ov else 1.3))
        bl = ease(t, T("know+0.25"), T("know+0.8")) if ov else ease(t, T("end-1.55"), T("end-1.0"))
        y.dressed("white", "hang")
        y.kneel((x, yy, 0), 0, lean=0.62 + 0.24 * c + br + 0.03 * bl, nod=0.40 + 0.04 * c, tilt=(0.10 * S(0.7 * (t - t0)) if t < T("but-0.12") or not ov else 0.13 * ease(t, T("but-0.12"), T("know"))) * c, hands=[flat(x, yy - 0.57, s) for s in (-1, 1)])
        y.look(lids=(0.55 + 0.40 * c) * blink("young+0.9", "live+0.3") + (0.10 * ease(t, T("ever"), T("ever+0.5")) if ov else 0.0) - 0.25 * bl, mouth=0.05, jaw=max(said, 0.24 * bl))
        e = y.eyes()
        fill(st, 0, (cam.x + 0.085, cam.y + 0.03, cam.z - 0.01), e, 0.09, 1.7 * (0.45 + 0.55 * c), (0.66, 0.80, 1.0)), fill(st, 1, (x - 0.9, yy - 0.2, 1.1), e, 0.5, 3.0, (0.55, 0.72, 1.0))
        if bl > 0:
            mist.stream(y.mouth(0.01), cam + V3((0.0, 0.10, 0.03)), cam, t, k=1.5 * bl, r1=0.11, n=14, speed=0.8)
            white(ease(t, T("know+0.70"), T("a7-0.45")) if ov else ease(t, T("end-1.05"), T("end-0.30")))
        hut.update(light=0.5)
        if not ov:
            room.update(door=1.0, hall=0.8, fire=0.1, blue=1.2)
    elif w == "morning":
        hut.update(frozen=1.0, light=0.45, snow=1.0)
        q, bk = ease(t, t0 + 0.15, T("frozen-0.15")), ease(t, T("frozen+0.15"), T("frozen+0.8"))
        p = V3((HU + 0.14 - 0.42 * (1 - q) - 0.16 * bk, -0.98 - 0.22 * (1 - q), 0.42 + 0.10 * (1 - q) + 0.10 * bk))
        st.mine.set((0.12 + 0.30 * bk, 0.12 + 0.32 * bk, 0.15 + 0.34 * bk, 0.20 + 0.34 * bk), 0.05), st.mine.place(B.grip(p, V3((0.80, 0.42, -0.24)), V3((0.0, 0.1, -1))))
        fill(st, 0, (HU - 0.6, -1.5, 1.6), (HU + OLD, -0.8, 0.2), 0.8, 9, (0.90, 0.92, 1.0))
        old.look(lids=0.0)
        snow = "door"
    elif w in ("meet", "under"):
        g = lambda x, yy: float(J.ground(x, yy))    # noqa: E731
        s = 1.75 * min(1.0, (t - T("a8-0.35")) / (T("name-0.35") - T("a8-0.35")))
        px, py = 0.05, HY - 8.65 + s
        go = w == "meet"
        z = g(px, py)
        q = ease(t, T("means-0.3"), T("means+0.4"))
        hand = V3((px - 0.20, py + 0.17, z + 1.00 + 0.010 * abs(S(5 * s))))
        y.dressed("wife")
        y.stand((px, py, z), PI, hands=(None, B.grip(hand + V3((-0.01, -0.075, -0.01)), V3((0.25, 0.92, 0.25)).normalized(), V3((1, -0.25, 0)))), nod=0.10 - 0.09 * (1 if go else ease(t, t0, t0 + 0.7)), tilt=0.09 * q, step=s if go else None)
        y.look(lids=(1.0 if not go else 0.8) * blink("name+0.6", "a8_e+0.5"), mouth=0.28 + 0.34 * q)
        y.hands[1].set((0.86, 0.88, 0.90, 0.90), 0.7)
        st.umb.put(tr(hand + V3((0.03, 0.03, 0))) @ rot(0.10, 4, "X") @ rot(0.15 + 0.02 * S(1.3 * t), 4, "Y"))
        fill(st, 0, (0.50, py + 1.25, z + 1.55), (px, py, z + 1.30), 0.5, 11 if go else 12, (1.0, 0.90, 0.82))
        snow = "soft"
    elif w in ("kids", "row", "empty", "thank"):
        if w == "empty":
            st.row.set(0, t, empty=True), room.update(fire=0.0, blue=3.2)
            fill(st, 0, (2.4, -0.4, 1.5), (0, -1.7, 0.1), 1.2, 60, (0.80, 0.88, 1.0)), fill(st, 1, (-0.3, -0.3, 2.1), (0, -1.75, 0), 1.4, 14, (0.86, 0.90, 1.0))
        elif w == "kids":
            st.row.set(1, t)
            y.dressed("wife")
            sw = 0.10 * S(1.2 * (t - t0))
            y.kneel((1.32, -0.30, 0), 0, lean=0.20 + br, nod=0.34, turn=-0.25 + 0.15 * S(0.9 * t), hands=[B.grip(V3((1.32 + s * 0.12 + sw * 0.6, -0.90, 0.235)), V3((-s * 0.25, -1, -0.10)), V3((0, 0.1, -1))) for s in (-1, 1)])
            y.look(lids=0.62, mouth=0.42)
            fill(st, 0, (-0.3, -0.3, 2.1), (0, -1.75, 0), 1.4, 42, WARM), fill(st, 1, (0.5, -1.4, 1.3), (1.3, -0.4, 0.8), 0.5, 7, WARM)
            room.update(blue=1.4)
        else:
            st.row.set(1, t)
            x, yy = 0.10, -0.16
            y.dressed("white", "long")
            dn = ease(t, T("y4-0.55"), T("y4-0.05")) if w == "thank" else 0.0
            tn = lerp(t, (t0, -0.55), (t0 + 0.75 * (t1 - t0), 0.55), (t1, 0.40)) if w == "row" else 0.40 * (1 - dn)
            M = V3((x, yy, 0))
            y.kneel((x, yy, 0), 0, lean=0.08 + br, nod=0.24 - 0.20 * dn, turn=tn)
            mo = y.mouth(0.050)
            hr = B.grip(mo.lerp(V3((x - 0.02, yy - 0.26, 0.31)), dn) + V3((-0.095, 0.0, -0.045)), V3((0.93, -0.05 + 0.35 * tn, 0.22 - 0.3 * dn)).normalized(), V3((-0.35 * tn, 1.0, 0.0)))        # her sleeve before her mouth
            hl = B.grip(M + V3((0.09, -0.235, 0.262)), V3((-0.6, -0.72, -0.1)), V3((0, 0.08, -1)))
            y.kneel((x, yy, 0), 0, lean=0.08 + br, nod=0.24 - 0.20 * dn, turn=tn, hands=[hr, hl], hint=(0.30, 0.10, -1.0))
            y.look(lids=(0.72 + 0.25 * dn) * blink("y4_e+0.35"), mouth=0.0, jaw=said)
            fill(st, 0, (-0.2, -0.9 if w == "thank" else -1.2, 2.0 if w == "row" else 1.25), (0.1, -0.5, 0.5) if w == "row" else y.eyes(), 1.2 if w == "row" else 0.4, 40 if w == "row" else 5.5, COLD), fill(st, 1, (2.4, 0.2, 1.4), (0, -0.5, 0.6), 0.8, 22, COLD)
            room.update(fire=0.0, blue=1.5)
            if w == "thank":
                a = T("not2+0.25")
                mist.stream(y.mouth(0.01), y.mouth(0.01) + V3((0.09, -0.20, -0.03)), cam, t, k=0.7 * said, r1=0.07, n=8, speed=0.9)
    elif w == "far":
        y.dressed("wife")
        y.kneel((*FARP, 0), -PI / 2 - 0.15, nod=0.06 + br, turn=0.0), y.look(lids=blink("fire+0.4"), mouth=0.20)
        fill(st, 0, (-1.45, 0.55, 0.45), (0.6, 0.9, 0.7), 0.4, 12, FIRE), fill(st, 1, (2.45, 0.2, 1.5), (FARP[0], FARP[1], 0.7), 0.6, 13, COLD), fill(st, 2, (-0.6, -0.8, 2.1), (0.8, 0.9, 0.3), 0.8, 14, WARM)
        room.update(fire=1.7, blue=1.5)
    elif w == "tea":
        st.tea.put(tr((0.30, -0.35, 0.0)), ice=float(ease(t, T("tea-0.1"), T("cold+0.45"))))
        q = ease(t, T("tea-0.1"), T("cold+0.45"))
        fill(st, 0, (-0.2, 0.25, 0.7), (0.30, -0.35, 0), 0.4, 10 * (1 - 0.45 * q), tuple(a + (b - a) * q for a, b in zip(WARM, COLD))), fill(st, 1, (0.9, -0.5, 0.5), (0.30, -0.35, 0.05), 0.3, 1.4, COLD)
        room.update(fire=0.4, blue=1.2)
        if q < 0.6:
            c = V3((0.30, -0.35, 0.09))
            for i in range(5):
                u = (i / 5 + 0.45 * t) % 1.0
                mist.p.set(i, c + V3((0.012 * S(5 * u + i), 0.010 * C(4 * u + i), 0.16 * u)), cam, 0.016 + 0.030 * u, float(0.16 * u * (1 - u) * 4 * (1 - q / 0.6)), (0.95, 0.93, 0.90), w=float(0.6 * t + i))
    elif w in ("ages", "sew", "once", "tell", "told"):
        P = V3((*SEW, 0))
        dk = T("a12_e+1.05")                                    # the lamp is out; when there is light again, she is somebody else
        if w == "told" and t >= dk:
            cu = ease(t, dk + 0.12, dk + 1.0)
            y.dressed("white", "long")
            y.kneel(P, -PI / 2, nod=0.10 - 0.06 * cu + br), y.look(lids=0.95, mouth=0.0, jaw=said)
            fill(st, 0, (0.1, 0.0, 1.3), (1.05, 0.75, 0.9), 0.5, 9.5 * cu, COLD), fill(st, 1, (2.4, 1.4, 1.3), (1.05, 0.75, 0.8), 0.6, 12 * cu, COLD)
            mist.stream(y.mouth(0.01), y.mouth(0.01) + V3((-0.24, -0.10, -0.04)), cam, t, k=0.8 * said + 0.12 * cu, r1=0.08, n=9, speed=0.7)
            st.lamp.set((1.62, 0.55, 0), 0.02 + 0.13 * cu, t, col=(0.45, 0.68, 1.0)), room.update(fire=0.0, blue=0.10 + 1.7 * cu)
        else:
            y.dressed("wife")
            if w == "ages":
                u = (t - t0) / (t1 - t0) * 6.0
                i = min(5, int(u))
                a, b = YEARS[i % 4], YEARS[(i + 1) % 4]
                q = ease(u - i, 0.80, 1.0) if i < 5 else 0.0
                col, en = tuple(p + (r - p) * q for p, r in zip(a[0], b[0])), a[1] + (b[1] - a[1]) * q
                y.kneel(P, -PI / 2, nod=0.04 + br, tilt=0.02 * S(1.1 * t)), y.look(lids=blink("twenty+0.9", "older+0.2"), mouth=0.24)
                st.m["shojik"].inputs["Emission Color"].default_value = (*col, 1)
                fill(st, 0, (-0.2, 0.0, 1.7), (1.05, 0.75, 0.8), 0.7, 20, tuple(0.35 + 0.65 * c for c in col)), fill(st, 1, (2.4, -0.4, 1.5), (0.8, 0.6, 0.8), 0.8, 18 * en, col)
                room.update(fire=0.3, blue=1.1 * en)
            else:
                per = 1.55
                u = ((t - T("a11-0.35")) / per) % 1.0
                hold = T("once-0.10")
                if t >= hold:
                    u = min(0.52, ((hold - T("a11-0.35")) / per) % 1.0 + 0.25 * ease(t, hold, hold + 0.4))
                pull = ease(u, 0.0, 0.55) if u < 0.62 else 1 - ease(u, 0.66, 1.0)
                up = ease(t, T("y2-0.50"), T("y2+0.05"))
                sag = ease(t, T("a12+0.1"), T("a12_e+0.9")) if w == "told" else 0.0
                G = tr(P) @ rot(-PI / 2, 4, "Z")
                n = st.sew.put(G, t, pull)
                R3 = G.to_3x3()
                d = R3 @ V3((0.52, -0.66, -0.42)).normalized()
                hr = B.grip(n - d * 0.148 + V3((0, 0, 0.022)), d, R3 @ V3((-0.2, 0.35, -0.95)))
                hl = B.grip(G @ V3((0.140, -0.165, 0.335)), R3 @ V3((-0.62, -0.74, -0.16)), R3 @ V3((0, 0.12, -1)))
                y.kneel(P, -PI / 2, lean=0.10 - 0.05 * up + br, nod=0.42 - 0.38 * up + 0.20 * sag, tilt=0.05 * up * (1 - sag), hands=[hr, hl])
                y.hands[0].set((0.52, 0.56, 0.72, 0.80), 0.55)
                y.look(lids=(0.62 + 0.38 * up - 0.35 * sag) * blink("face1+0.2", "a12-0.15"), mouth=0.22 - 0.22 * ease(t, hold, hold + 0.5), jaw=said)
                kl = 1.0 - sag
                kl = 0.0 if t >= T("a12_e+0.98") and w == "told" else kl
                st.lamp.set((1.62, 0.55, 0), 1.0 * max(0.0, kl), t)
                fill(st, 0, (-0.2, 0.0, 1.7), (1.05, 0.75, 0.7), 0.7, 21 * kl, WARM), fill(st, 1, (2.4, -0.6, 1.5), (0.8, 0.6, 0.8), 0.8, 15 * kl, COLD)
                room.update(fire=0.5 * kl, blue=1.0 * (0.10 + 0.90 * kl))
    elif w == "gone":
        room.update(door=1.0, hall=1.0, fire=0.0, blue=1.4)
        q = ease(t, t0 - 0.1, T("only+0.6"))
        c = V3((0.20 - 0.2 * q, 0.55 + 2.6 * q, 0.72 + 0.10 * q))
        mist.cloud(c, cam, t, r=0.34 + 0.25 * q, k=2.2 * (1 - q) ** 0.8, size=0.46, n=14)
        fill(st, 0, (0.0, 2.9, 1.7), (0.0, 0.4, 0.0), 0.9, 34, COLD), fill(st, 1, (-1.4, -1.6, 1.9), (0.2, 0.4, 0.0), 0.8, 9, COLD)
        snow = "in"
    elif w == "door":
        q = ease(t, T("last+0.15"), T("last+1.45"))
        room.update(door=0.9 * q, hall=1.1 * q, fire=0.25, blue=1.0)
        st.lamp.set((-0.95, 1.55, 0), 0.75 * (1 - 0.92 * ease(t, T("last+0.8"), T("last+1.4"))), t)
        fill(st, 0, (0.0, -1.6, 2.1), (0.0, 1.5, 0.3), 0.8, 12 * (1 - 0.5 * q), WARM), fill(st, 1, (0.0, 2.9, 1.5), (0.0, 0.0, 0.0), 0.7, 30 * q, COLD)
        if q > 0.1:
            mist.cloud((0.0, 2.1 - 0.9 * q, 0.25), cam, t, r=0.42, k=1.6 * q, size=0.40, n=12)
        snow = "in"
    if w != "ages":
        st.m["shojik"].inputs["Emission Color"].default_value = (0.62, 0.78, 1.0, 1)
    if here == "hut":
        st.hut.set(**hut)
    if here == "room":
        if w not in ("kids", "row", "thank", "empty"):
            st.row.set(0, t)
        st.room.set(t, **room)
    # snow in the air
    if snow is None:
        st.flakes.set()
        return
    r = st.flakes.r
    vx, vz, hv, dist, b = {"door": (-0.24, -0.085, 1.0, 2.2, (2.4, 2.2, 1.2)), "storm": (0.34, -0.22, 1.0, 3.2, (3.2, 3.6, 2.6)), "soft": (0.03, -0.075, 0.75, 3.2, (3.2, 3.6, 2.6)), "in": (0.03, -0.10, 0.9, 3.4, (3.0, 3.0, 1.8))}[snow]
    c = cam + f["cam"].to_3x3() @ V3((0, 0, -dist)) if snow != "door" else V3((HU + 1.7, DY, 0.9))
    b = np.array(b)
    q = np.stack([r[:, 0] + vx * t, r[:, 1] + 0.012 * t, r[:, 2] + vz * t], 1) + 0.012 * np.sin(t * 0.9 + r[:, 3:4] * 20)
    p = ((q - np.array(tuple(c)) / (2 * b)) % 1.0 - 0.5) * 2 * b + np.array(tuple(c))
    dc = np.linalg.norm(p - np.array(tuple(cam)), axis=1)
    gone = (r[:, 3] > hv) | (dc < 0.55)
    if snow == "door":                                          # it only comes in through the door, and not far
        ins = p[:, 0] < HU + HX1 + 0.05
        gone = (r[:, 3] > hv) | (dc < 0.80) | (ins & ((np.abs(p[:, 1] - DY) > 0.40) | (p[:, 2] > 1.55) | (p[:, 0] < HU + 0.15 + 1.1 * r[:, 3]))) | (p[:, 2] < 0.10)
    if snow == "in":
        gone |= (p[:, 1] < 2.10 - 0.9 * r[:, 3]) | ((p[:, 1] < 2.35) & ((np.abs(p[:, 0]) > 0.75) | (p[:, 2] > 1.65))) | (p[:, 2] < 0.05)
    p[gone] = (0, -400, 0)
    st.flakes.set(p, 0.0)


def focus(st, f):
    from mathutils import Vector as V3
    w = shot(st.T, f["t"])[0]
    P = FOCUS.get(w)
    if P is None:
        return 3.0
    return max(0.12, (f["cam"].inverted() @ V3(P)).z * -1)


FOCUS = dict(hook=(HU + 0.30, -0.35, 0.46), storm=(0.0, HY - 10.5, 1.2), sleep=(HU + 0.9, -0.45, 0.4), wake=(HU + 1.4, DY, 0.9), breath=(HU + OLD, -0.38, 0.45), candle=(HU + OLD, -0.36, 0.46), over=(HU + ME, -0.36, 0.55), morning=(HU + OLD, -0.60, 0.25), meet=(0.05, HY - 7.4, 1.2), under=(0.05, HY - 6.9, 1.35),
             kids=(-0.4, -1.6, 0.2), far=(1.8, 1.2, 0.8), tea=(0.30, -0.35, 0.07), ages=(1.0, 0.75, 0.85), sew=(1.0, 0.75, 0.75), once=(0.95, 0.75, 0.82), tell=(0.95, 0.75, 0.86), told=(0.97, 0.75, 0.86), row=(0.1, -0.3, 0.7), thank=(0.10, -0.26, 0.86), gone=(0.3, 0.8, 0.2), empty=(-0.4, -1.8, 0.2),
             door=(0.0, 2.2, 0.8), above=(BED[0], BED[1] - 0.62, 0.55))


def movers(st):
    J = __import__("iwate")
    mesh = lambda *r: [o for q in r for o in J.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    y = st.y
    out = dict(her=mesh(y.root), herR=[y.hands[0].ob], herL=[y.hands[1].ob], lapw=[y.lap["white"]], lapc=[y.lap["wife"]], old=mesh(st.old.root), umb=mesh(st.umb.root), wa=mesh(st.wa.g.root), wb=mesh(st.wb.g.root), lan=mesh(st.lan.c.o), sew=mesh(st.sew.root), needle=[st.sew.needle], mine=mesh(st.mine.root),
               lamp=mesh(st.lamp.root), leaf=mesh(st.hut.door), cover=[o for o in st.hut.cover if o.name.startswith("u_cover")], quilts=[o for o in st.row.quilts if o.name.startswith("w_quilt")])
    return out, ("z_flakes", "z_lh", "f_mist", "h_kohl", "u_drift", "y_hang", "y_fall", "y_swept")


OV, AB = (HU + ME, -0.80, 0.16), (BED[0], BED[1] - 1.07, 0.16)
CAMERA = [
    ("0.0", *look((HU - 0.62, -0.50, 0.40), (HU + OLD, -0.42, 0.46), 25)), ("a2-0.25", *look((HU - 0.44, -0.50, 0.41), (HU + OLD, -0.40, 0.47), 28)),
    ("a2-0.25", *look((0.10, HY - 5.4, 1.25), (0.0, HY - 10.0, 1.05), 26, "cut")), ("a3-0.30", *look((0.02, HY - 8.6, 1.20), (0.0, HY - 14.0, 1.02), 27)),
    ("a3-0.30", *look((HU - 0.72, -0.72, 0.40), (HU + 1.0, -0.42, 0.62), 21, "cut")), ("a4-0.30", *look((HU - 0.55, -0.68, 0.40), (HU + 1.0, -0.42, 0.64), 22)),
    ("a4-0.30", *look((HU - 0.62, -0.60, 0.36), (HU + 1.0, -0.42, 0.74), 22, "cut")), ("a5-0.30", *look((HU - 0.50, -0.58, 0.37), (HU + 1.0, -0.42, 0.80), 25)),
    ("a5-0.30", *look((HU - 0.20, -0.95, 0.44), (HU + OLD, -0.30, 0.50), 27, "cut")), ("slowly-0.25", *look((HU - 0.12, -0.90, 0.43), (HU + OLD, -0.33, 0.48), 30)),
    ("slowly-0.25", *look((HU + OLD - 0.13, -1.12, 0.53), (HU + OLD, -0.30, 0.47), 28, "cut")), ("a6-0.30", *look((HU + OLD - 0.10, -1.02, 0.52), (HU + OLD, -0.30, 0.46), 32)),
    ("a6-0.30", *look(OV, (HU + ME, -0.29, 0.62), 21, "cut")), ("but-0.12", *look((OV[0], OV[1] + 0.03, OV[2] + 0.01), (HU + ME, -0.31, 0.58), 27)),
    ("but-0.12", *look((OV[0] + 0.02, OV[1] + 0.05, OV[2] + 0.03), (HU + ME, -0.420, 0.475), 40, "cut")), ("a7-0.40", *look((OV[0] + 0.01, OV[1] + 0.09, OV[2] + 0.06), (HU + ME, -0.425, 0.475), 46)),
    ("a7-0.40", *look((HU - 0.55, -0.90, 1.05), (HU + OLD + 0.05, -0.75, 0.15), 24, "cut")), ("a8-0.35", *look((HU - 0.40, -0.86, 0.95), (HU + OLD + 0.05, -0.68, 0.18), 26)),
    ("a8-0.35", *look((0.0, HY - 3.6, 1.38), (0.02, HY - 8.4, 1.22), 24, "cut")), ("name-0.35", *look((0.0, HY - 3.9, 1.38), (0.02, HY - 7.0, 1.24), 25)),
    ("name-0.35", *look((0.0, HY - 5.10, 1.42), (0.03, HY - 6.9, 1.36), 33, "cut")), ("a9-0.35", *look((0.02, HY - 5.35, 1.42), (0.04, HY - 6.9, 1.38), 38)),
    ("a9-0.35", *look((-2.45, -0.35, 1.35), (0.2, -1.55, 0.18), 20, "cut")), ("a10-0.35", *look((-1.95, -0.35, 1.25), (0.5, -1.45, 0.24), 21)),
    ("a10-0.35", *look((-2.40, -0.35, 0.72), (0.6, 0.95, 0.62), 21, "cut")), ("tea-0.50", *look((-2.32, -0.25, 0.72), (0.8, 1.0, 0.64), 23)),
    ("tea-0.50", *look((0.30, -0.64, 0.27), (0.30, -0.35, 0.045), 44, "cut")), ("twenty-0.50", *look((0.30, -0.60, 0.26), (0.30, -0.35, 0.048), 48)),
    ("twenty-0.50", *look((0.12, 0.62, 0.88), (1.05, 0.75, 0.86), 33, "cut")), ("a11-0.35", *look((0.20, 0.63, 0.88), (1.05, 0.75, 0.87), 38)),
    ("a11-0.35", *look((-0.55, 0.35, 0.95), (1.05, 0.72, 0.62), 30, "cut")), ("seem-0.25", *look((-0.38, 0.38, 0.93), (1.05, 0.72, 0.64), 32)),
    ("seem-0.25", *look((0.22, 0.42, 0.74), (0.98, 0.74, 0.76), 33, "cut")), ("y2-0.55", *look((0.26, 0.44, 0.75), (0.98, 0.74, 0.78), 36)),
    ("y2-0.55", *look((0.14, 0.64, 0.86), (1.05, 0.75, 0.86), 33, "cut")), ("a12-0.20", *look((0.18, 0.65, 0.86), (1.05, 0.75, 0.86), 36)),
    ("a12-0.20", *look((0.18, 0.65, 0.86), (1.05, 0.75, 0.86), 31)), ("a14-0.35", *look((0.24, 0.66, 0.86), (1.05, 0.75, 0.86), 36)),
    ("a14-0.35", *look((-2.30, -1.22, 0.90), (0.30, -0.95, 0.36), 21, "cut")), ("y4-0.40", *look((-2.00, -1.18, 0.88), (0.30, -0.95, 0.38), 22)),
    ("y4-0.40", *look((0.02, -1.12, 0.92), (0.10, -0.25, 0.86), 34, "cut")), ("a15-0.35", *look((0.04, -1.05, 0.91), (0.10, -0.25, 0.87), 38)),
    ("a15-0.35", *look((0.10, -1.75, 1.05), (0.10, 2.3, 0.72), 22, "cut")), ("a16-0.35", *look((0.10, -1.45, 1.00), (0.10, 2.3, 0.72), 23)),
    ("a16-0.35", *look((-2.45, -0.35, 1.35), (0.2, -1.55, 0.18), 20, "cut")), ("a17-0.45", *look((-2.15, -0.35, 1.28), (0.3, -1.50, 0.20), 20.5)),
    ("a17-0.45", *look((0.0, -1.70, 0.62), (0.0, 2.3, 0.80), 25, "cut")), ("last+1.55", *look((0.0, -1.45, 0.60), (0.0, 2.3, 0.80), 28)),
    ("last+1.55", *look(AB, (AB[0], AB[1] + 0.52, 0.62), 20, "cut")), ("end", *look((AB[0], AB[1] + 0.05, AB[2] + 0.02), (AB[0], AB[1] + 0.49, 0.58), 33)),
]


EP = dict(
    slug="yuki", look="snowblind", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"Yuki": "You-kee"},
    pairs=[("her", "old"), ("herR", "old"), ("herL", "old"), ("herR", "her"), ("herL", "her"), ("herR", "herL"), ("herL", "umb"), ("her", "umb"), ("wa", "wb"), ("lan", "wa"), ("lan", "wb"), ("herR", "sew"), ("herL", "sew"), ("her", "sew"), ("her", "lamp"), ("lapc", "lamp"), ("lapw", "lamp"), ("mine", "old"), ("her", "quilts"), ("herR", "quilts"),
           ("herL", "quilts"), ("lapc", "quilts"), ("lapw", "quilts"), ("her", "leaf"), ("lapw", "old")],
    mix=[
        ("arctic_wind", 0, "a2-0.25", 0.34, dict(fade=0.05, fadein=0.03)), ("breath_cold", 0.12, "a2-0.30", 0.95, dict(loop=False, fade=0.3, fadein=0.02)), ("ice_hum", 0, "a2-0.25", 0.30, dict(fade=0.05, fadein=0.03)), ("koto_one", "anyone+0.15", "a2+0.9", 0.75, dict(loop=False, fade=0.8, fadein=0.005, rate=0.944)),
        ("arctic_wind", "a2-0.25", "a3-0.30", 0.85, dict(fade=0.05, fadein=0.03, start=1.5)), ("snow_steps", "a2-0.20", "a3-0.35", 0.55, dict(fade=0.05, fadein=0.03)),
        ("arctic_wind", "a3-0.30", "a4-0.30", 0.42, dict(fade=0.05, fadein=0.03, start=4.0, lp=520)), ("beam_crack", "slept-0.1", "slept+1.4", 0.22, dict(loop=False, fade=0.4, lp=1800)), ("beam_crack", "one-0.10", "a4-0.35", 0.45, dict(loop=False, fade=0.2, fadein=0.005)),
        ("arctic_wind", "a4-0.30", "a5-0.30", 0.62, dict(fade=0.05, fadein=0.03, start=2.0)), ("snow_night", "a4-0.30", "a5-0.30", 0.35, dict(fade=0.05, fadein=0.03)),
        ("ice_hum", "a5-0.30", "a6-0.30", 0.42, dict(fade=0.05, fadein=0.05)), ("arctic_wind", "a5-0.30", "a6-0.30", 0.22, dict(fade=0.05, fadein=0.03, start=5.0, lp=900)), ("breath_cold", "a5-0.15", "slowly-0.30", 0.80, dict(loop=False, fade=0.3, fadein=0.02)), ("breath_cold", "slowly+0.55", "a6-0.35", 0.95, dict(loop=False, fade=0.3, fadein=0.02)),
        ("sari_move", "a6-0.20", "a6+1.4", 0.90, dict(loop=False, fade=0.3)), ("ice_hum", "a6-0.30", "a7-0.40", 0.34, dict(fade=0.05, fadein=0.03, start=3.0)), ("arctic_wind", "a6-0.30", "a7-0.40", 0.16, dict(fade=0.05, fadein=0.03, lp=700)), ("breath_cold", "know+0.25", "a7-0.40", 1.10, dict(loop=False, fade=0.1, fadein=0.02)),
        ("snow_night", "a7-0.40", "a8-0.35", 0.42, dict(fade=0.05, fadein=0.05, start=2.0)), ("ice_groan", "frozen-0.10", "a8-0.40", 0.42, dict(loop=False, fade=0.4, fadein=0.01)), ("wool_coat", "a7-0.10", "frozen", 0.25, dict(loop=False, fade=0.2, lp=2600)),
        ("snow_night", "a8-0.35", "a9-0.35", 0.42, dict(fade=0.05, fadein=0.03)), ("snow_steps", "a8-0.30", "name-0.35", 0.50, dict(fade=0.05, fadein=0.03, rate=0.85)), ("koto_song", "girl-0.10", "a10-0.45", 0.44, dict(loop=False, fade=0.8, fadein=0.01)),
        ("hearth", "a9-0.35", "a10-0.35", 0.30, dict(fade=0.05, fadein=0.03)), ("hearth", "a10-0.35", "tea-0.50", 0.62, dict(fade=0.05, fadein=0.03, start=1.0)),
        ("hearth", "tea-0.50", "twenty-0.50", 0.12, dict(fade=0.05, fadein=0.03)), ("ice_groan", "cold-0.75", "twenty-0.45", 0.62, dict(loop=False, fade=0.25, fadein=0.01, rate=1.5)), ("koto_one", "cold-0.05", "twenty+0.6", 0.62, dict(loop=False, fade=0.6, fadein=0.005)),
        ("curtain_wind", "twenty-0.50", "a11-0.35", 0.30, dict(fade=0.05, fadein=0.05, lp=900)), ("koto_song", "twenty-0.20", "a11-0.40", 0.40, dict(loop=False, fade=0.4, fadein=0.01, start=2.05)),
        ("hearth", "a11-0.35", "y2-0.55", 0.34, dict(fade=0.05, fadein=0.03, start=3.0)), ("curtain_wind", "a11-0.35", "y2-0.55", 0.16, dict(fade=0.05, fadein=0.03, lp=800)), ("koto_one", "once-0.02", "y2+0.3", 0.55, dict(loop=False, fade=0.6, fadein=0.005, rate=0.89)),
        ("curtain_wind", "y2-0.55", "a12_e+1.02", 0.12, dict(fade=0.05, fadein=0.05, lp=600)), ("lamp_out", "a12_e+0.92", "a12_e+1.6", 0.80, dict(loop=False, fade=0.2, fadein=0.005)), ("ice_hum", "a12_e+1.10", "a14-0.35", 0.62, dict(fade=0.05, fadein=0.5)), ("ice_groan", "a12_e+1.15", "y3+0.1", 0.45, dict(loop=False, fade=0.4, fadein=0.02)),
        ("ice_hum", "a14-0.35", "a15-0.35", 0.30, dict(fade=0.05, fadein=0.05, start=2.0)), ("sari_move", "y4-0.60", "y4+0.4", 0.80, dict(loop=False, fade=0.2)), ("arctic_wind", "a14-0.35", "a15-0.35", 0.14, dict(fade=0.05, fadein=0.05, lp=500)),
        ("arctic_wind", "a15-0.35", "a16-0.35", 0.70, dict(fade=0.05, fadein=0.03, start=2.5)), ("slide_door", "a15-0.34", "a15+0.5", 0.60, dict(loop=False, fade=0.2, fadein=0.005, start=0.4)), ("snow_night", "a15-0.35", "a16-0.35", 0.42, dict(fade=0.05, fadein=0.03)),
        ("curtain_wind", "a16-0.35", "a17-0.45", 0.30, dict(fade=0.05, fadein=0.05, lp=700)), ("koto_song", "thirty", "a17-0.30", 0.32, dict(loop=False, fade=0.8, fadein=0.01)),
        ("curtain_wind", "a17-0.45", "last+0.2", 0.16, dict(fade=0.2, fadein=0.05, lp=600)), ("slide_door", "last+0.12", "last+1.45", 1.00, dict(loop=False, fade=0.1, fadein=0.005, rate=0.9)), ("arctic_wind", "last+0.30", "last+1.55", 0.62, dict(fade=0.05, fadein=0.8)), ("lamp_out", "last+1.05", "last+1.55", 0.60, dict(loop=False, fade=0.1, fadein=0.005)),
        ("ice_hum", "last+1.55", "end", 0.40, dict(fade=0.05, fadein=0.03)), ("arctic_wind", "last+1.55", "end", 0.26, dict(fade=0.03, fadein=0.03, start=5.0)), ("sari_move", "last+1.6", "last+2.9", 0.85, dict(loop=False, fade=0.3)), ("breath_cold", "end-1.55", "end", 1.15, dict(loop=False, fade=0.08, fadein=0.02))],
    sound=dict(drone=[(0, 0.8), ("anyone", 1.0), ("a2-0.25", 0.5), ("a3-0.3", 0.8), ("one", 1.0), ("a4-0.3", 1.0), ("open-0.35", 1.7), ("a5", 1.1), ("candle", 1.3), ("a6-0.3", 1.0), ("bent+0.8", 1.6), ("young", 1.1), ("know", 1.5), ("a7-0.4", 0.7), ("frozen", 0.8), ("a8-0.35", 0.15), ("a10-0.35", 0.25), ("cold", 0.7), ("twenty", 0.5), ("older", 0.9),
                      ("a11", 0.35), ("face1", 0.6), ("once", 1.2), ("y2", 1.3), ("a12_e", 1.0), ("a12_e+1.0", 0.2), ("y3-0.4", 1.6), ("a14", 1.0), ("y4", 1.1), ("a15-0.35", 0.7), ("a16-0.35", 0.35), ("a17", 0.6), ("last+0.2", 1.1), ("last+1.55", 1.5), ("end-1.5", 1.7), ("end-0.2", 0.8), ("end", 0.8)],
               booms=[("open-0.35", 0.60), ("bent+0.85", 0.42), ("know+0.02", 0.46), ("once-0.05", 0.40), ("y3-0.55", 0.56), ("last+1.56", 0.56)], heart=[("a6-0.2", "know+0.2"), ("y2-0.4", "a12_e+0.9")]),
    say=[
        dict(id="a1", text="I promised I would never tell anyone this.", post=0.55, marks={"never": "never", "anyone": "anyone"}),
        dict(id="a2", text="I was eighteen. A storm caught me and the old man I worked for.", post=0.45, marks={"eighteen": "eighteen", "storm": "storm", "man": "man"}),
        dict(id="a3", text="We slept in an empty hut. No fire. One door.", post=0.6, marks={"slept": "slept", "nofire": "fire", "one": "One"}),
        dict(id="a4", text="I woke up with snow on my face. The door was open.", post=0.8, marks={"woke": "woke", "open": "open"}),
        dict(id="a5", text="And a woman in white was breathing on him. Slowly. The way you blow on a candle.", post=0.7, marks={"woman": "woman", "breathing": "breathing", "slowly": "Slowly", "candle": "candle"}),
        dict(id="a6", text="Then she bent down over me.", post=0.7, marks={"bent": "bent"}),
        dict(id="y1", text="You are young. I will let you live. But if you ever tell anyone... I will know.", voice="yuki", post=1.6, marks={"young": "young", "live": "live", "but": "But", "ever": "ever", "know": "know"}),
        dict(id="a7", text="In the morning the old man was frozen. I said it was the cold.", post=0.6, marks={"frozen": "frozen", "cold0": "cold"}),
        dict(id="a8", text="The next winter I met a girl on that road. Her name was Yuki. It means snow.", post=1.0, marks={"girl": "girl", "name": "Her", "means": "means"}),
        dict(id="a9", text="We had ten children. She was a good mother.", post=0.5, marks={"ten": "ten", "mother": "mother"}),
        dict(id="a10", text="But she never sat near the fire. Her tea was always cold. And in twenty years... she never got older.", post=0.7, marks={"fire": "fire", "tea": "Her", "cold": "cold", "twenty": "twenty", "older": "older"}),
        dict(id="a11", text="One night she was sewing by the lamp. And I said, you look like somebody I saw once.", post=0.9, marks={"sewing": "sewing", "lamp": "lamp", "seem": "you", "face1": "somebody", "once": "once"}),
        dict(id="y2", text="Tell me.", voice="yuki", post=0.6),
        dict(id="a12", text="So I told her.", post=2.3, marks={"told": "told"}),
        dict(id="y3", text="That was me.", voice="yuki", post=1.0),
        dict(id="a14", text="She looked at the children for a long time.", post=0.9, marks={"children": "children"}),
        dict(id="y4", text="Thank them. Not me.", voice="yuki", post=1.0, marks={"not2": "Not"}),
        dict(id="a15", text="And then the door was open, and there was only snow.", post=0.9, marks={"only": "only"}),
        dict(id="a16", text="That was thirty years ago. The children are grown. They moved away.", post=1.0, marks={"thirty": "thirty", "away": "away"}),
        dict(id="a17", text="And I just told you.", post=4.6, marks={"last": "you"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

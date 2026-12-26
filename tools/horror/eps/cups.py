"""Nightmare Minutes EP82, told: Every Cup in His Kitchen Is Upside Down (after the vodnik, the water man of Czech and Slovak millponds). No gore.
The first picture of the video is the last one: every cup stands right side up, but the green one."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a2-0.12", "hook"), ("a2-0.12", "b1-0.15", "allup"), ("b1-0.15", "rules-0.29", "mill"), ("rules-0.29", "m1-0.12", "rules"), ("m1-0.12", "stove1-1.31", "rule1"), ("stove1-1.31", "b2-0.15", "rule2"),
         ("b2-0.15", "mygreen-0.25", "nice"), ("mygreen-0.25", "b3-0.17", "ribbon"), ("b3-0.17", "rained-0.37", "drip"), ("rained-0.37", "c1-0.20", "dry"), ("c1-0.20", "c2-0.23", "tap"), ("c2-0.23", "k1-0.25", "ear"),
         ("k1-0.25", "c3-0.24", "inside"), ("c3-0.24", "window-0.95", "turn"), ("window-0.95", "across-0.10", "out"), ("across-0.10", "straight-0.12", "pond"), ("straight-0.12", "c5-0.18", "hale"), ("c5-0.18", "still-0.23", "son"),
         ("still-0.23", "d1-0.20", "home"), ("d1-0.20", "d2-0.22", "who"), ("d2-0.22", "newone-0.20", "shelf"), ("newone-0.20", "m2-0.35", "newcup"), ("m2-0.35", "e1-0.20", "behind"), ("e1-0.20", "lit-0.35", "other"),
         ("lit-0.35", "e2-0.15", "lit"), ("e2-0.15", "smaller1-0.48", "dry2"), ("smaller1-0.48", "smaller2-0.36", "small1"), ("smaller2-0.36", "e3-0.16", "small2"), ("e3-0.16", "spider+0.49", "spider"), ("spider+0.49", "f1-0.15", "under"),
         ("f1-0.15", "others+0.32", "night"), ("others+0.32", "f2-0.19", "lights"), ("f2-0.19", "except-0.22", "every"), ("except-0.22", "end", "one"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "one":
            return w, T(a), T(b)


GX, GY, GZ = 0.892, 1.795, 1.305                                # the end of the shelf at the height of my eyes: the green cup
HX, HY = -0.484, 1.795                                          # the boy's cup, on the same shelf
EDGE = 1.7415                                                   # as far as it gets, one knock at a time
FAR_X = 2000.0
NEAR = ((GX - 0.13, 1.115, 1.452), (GX - 0.036, GY, 1.357), 46)  # the first picture and the last one


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="cups"))
    X = FAR_X
    A = dict(
        hook=[("0", *NEAR), ("1", (GX - 0.10, 1.200, 1.440), (GX - 0.026, GY, 1.352), 47)],
        allup=[("0", (-0.10, -1.52, 1.62), (-0.42, 1.8, 1.50), 25), ("1", (-0.18, -1.12, 1.62), (-0.44, 1.8, 1.50), 25)],
        mill=[("0", (-14.6, -6.6, 0.05), (-1.5, 1.2, 1.7), 29), ("1", (-13.2, -6.2, 1.15), (-1.3, 1.2, 2.0), 30)],
        rules=[("0", (0.62, -1.28, 1.52), (-0.88, 0.42, 1.36), 30), ("1", (0.50, -1.12, 1.54), (-0.88, 0.42, 1.40), 31)],
        rule1=[("0", (-0.02, -0.62, 1.74), (-0.47, 0.80, 1.66), 38), ("1", (-0.06, -0.48, 1.75), (-0.46, 0.80, 1.68), 40)],
        rule2=[("0", (1.02, -0.90, 1.18), (1.70, 0.95, 0.86), 29), ("1", (1.36, -0.16, 0.74), (1.66, 0.95, 0.52), 34)],
        nice=[("0", (0.20, -1.30, 1.50), (-0.62, 0.42, 1.40), 32), ("1", (0.10, -1.05, 1.52), (-0.60, 0.42, 1.40), 34)],
        ribbon=[("0", (-0.16, -0.86, 1.50), (-0.24, 0.00, 1.17), 36), ("1", (-0.16, -0.84, 1.50), (-0.23, -0.04, 1.15), 37)],
        drip=[("0", (0.62, -1.82, 0.86), (0.02, -0.40, 0.72), 29), ("1", (0.52, -1.36, 0.72), (0.02, 0.50, 0.62), 33)],
        dry=[("0", (-3.05, -7.5, 1.05), (-0.75, -3.4, 0.62), 28), ("1", (-2.55, -6.9, 1.30), (-0.45, -3.2, 0.66), 28)],
        tap=[("0", (HX + 0.16, 1.02, 1.445), (HX + 0.012, 1.76, 1.352), 44), ("1", (HX + 0.10, 1.16, 1.418), (HX + 0.008, 1.75, 1.350), 47)],
        ear=[("0", (-1.42, 1.18, 1.46), (-0.50, 1.60, 1.372), 40), ("1", (-1.30, 1.22, 1.44), (-0.50, 1.62, 1.366), 42)],
        inside=[("0", (HX + 0.07, 1.36, 1.392), (HX, EDGE, 1.346), 54), ("1", (HX + 0.04, 1.43, 1.378), (HX, EDGE, 1.345), 58)],
        turn=[("0", (HX + 0.10, 1.03, 1.560), (HX + 0.018, 1.70, 1.352), 35), ("bubble-0.35", (HX + 0.09, 1.05, 1.545), (HX + 0.012, 1.70, 1.372), 35), ("1", (HX + 0.09, 1.02, 1.53), (HX - 0.01, 1.70, 1.455), 34)],
        out=[("0", (0.46, 0.92, 1.56), (-0.9, 1.10, 1.52), 30), ("1", (-0.30, 0.80, 1.53), (-2.1, 0.92, 1.50), 30)],
        pond=[("0", (-3.3, 0.55, 1.55), (-9.0, 1.4, 1.02), 30), ("1", (-13.6, 2.6, 1.10), (-22.0, 4.3, 1.02), 30)],
        hale=[("0", (X + 1.2, -14.4, 1.55), (X + 0.9, -9.0, 1.45), 30), ("1", (X + 0.34, -6.3, 1.52), (X + 0.16, 0.0, 1.55), 30)],
        son=[("0", (X + 60.16, -1.10, 1.66), (X + 60.06, 0.0, 1.54), 34), ("1", (X + 60.04, -0.74, 1.62), (X + 60.00, 0.0, 1.555), 38)],
        home=[("0", (X + 0.62, -2.05, 1.46), (X + 0.44, 2.0, 1.36), 26), ("1", (X + 0.58, -1.75, 1.46), (X + 0.50, 2.0, 1.36), 26)],
        who=[("0", (-0.80, 0.98, 1.46), (-0.80, 1.8, 1.44), 40), ("1", (-0.42, -0.55, 1.58), (-0.46, 1.8, 1.50), 27)],
        shelf=[("0", (-0.46, 1.10, 1.45), (-0.30, 1.8, 1.37), 36), ("1", (0.62, 1.10, 1.45), (0.80, 1.8, 1.355), 38)],
        newcup=[("0", (0.70, 1.10, 1.46), (GX + 0.004, GY, 1.352), 40), ("rightup-0.10", (0.78, 1.22, 1.475), (GX + 0.010, GY, 1.350), 42), ("green3-0.05", (0.90, 1.36, 1.640), (GX + 0.018, GY - 0.01, 1.350), 40), ("1", (0.94, 1.32, 1.52), (GX + 0.026, GY, 1.348), 44)],
        behind=[("0", (0.66, 0.44, 1.66), (0.52, -0.52, 1.765), 38), ("1", (0.65, 0.36, 1.68), (0.52, -0.52, 1.785), 41)],
        other=[("0", (0.60, 0.02, 1.60), (0.48, -0.95, 1.66), 32), ("other-0.42", (0.60, 0.02, 1.60), (0.49, -0.95, 1.64), 32), ("other+0.34", (0.64, 0.00, 1.52), (1.60, 1.2, 1.50), 30), ("other+0.95", (0.72, 0.02, 1.48), (1.58, 1.35, 1.52), 36), ("1", (1.06, 0.02, 1.02), (1.68, 0.95, 0.52), 33)],
        lit=[("0", (1.42, 0.10, 0.80), (1.69, 1.00, 0.44), 33), ("1", (1.36, 0.02, 0.82), (1.69, 1.00, 0.46), 32)],
        dry2=[("0", (0.92, -0.98, 0.98), (0.30, 0.42, 0.84), 36), ("1", (0.86, -0.80, 0.90), (0.32, 0.42, 0.80), 38)],
        small1=[("0", (-0.10, -1.55, 1.42), (0.22, 0.50, 1.22), 27), ("1", (0.02, -1.05, 0.98), (0.21, 0.50, 0.40), 29)],
        small2=[("0", (0.42, -0.98, 0.46), (0.21, 0.50, 0.26), 33), ("smaller2+0.45", (0.40, -0.80, 0.36), (0.21, 0.50, 0.14), 34), ("smaller2+1.35", (0.275, 0.05, 0.110), (0.210, 0.50, 0.042), 40), ("1", (0.262, 0.13, 0.092), (0.212, 0.50, 0.038), 44)],
        spider=[("0", (0.20, 0.50, 0.050), (0.20, 0.47, 1.0), 19), ("1", (0.20, 0.50, 0.042), (0.20, 0.475, 1.0), 19)],
        under=[("0", (0.20, -0.10, 0.42), (0.225, 0.50, 0.035), 36), ("1", (0.20, -0.06, 0.38), (0.215, 0.50, 0.035), 38)],
        night=[("0", (-1.46, 1.00, 1.555), (-1.52, 1.75, 1.375), 31), ("1", (-0.86, 1.00, 1.555), (-0.84, 1.75, 1.385), 31)],
        lights=[("0", (-3.3, -3.6, 1.75), (-26.0, 3.5, 1.75), 25), ("1", (-3.7, -3.9, 2.35), (-26.0, 4.5, 2.25), 25)],
        every=[("0", (-1.30, 0.12, 1.60), (-1.10, 1.8, 1.50), 27), ("1", (-0.05, 0.20, 1.58), (0.02, 1.8, 1.47), 28)],
        one=[("0", (0.52, 0.86, 1.52), (GX - 0.060, GY, 1.365), 40), ("k2-0.30", (GX - 0.17, 1.065, 1.462), (GX - 0.042, GY, 1.358), 45), ("1", *NEAR)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else t1 - float(k[2:]) if k.startswith("1-") else t0 + float(k[2:]) if k.startswith("0+") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import mlyn as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 900
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(
        kit=lambda: M.Kitchen(m), cups=lambda: M.Cups(m), him=lambda: M.Miller(m), me=lambda: M.me_(m), right=lambda: M.myarm(m, "mr_", 1), left=lambda: M.myarm(m, "ml_l", -1), rib=lambda: M.Ribbons(m), bow=lambda: M.Bow(m),
        soul=lambda: M.Soul(m), many=lambda: M.Lights(m, 170), pond=lambda: M.Pond(m, random.Random(3)), mill=lambda: M.Mill(m), home=lambda: M.Home(m, random.Random(3)), son=lambda: M.Son(m), card=lambda: M.card(m),
        damp=lambda: M.Damp(m), trail=lambda: M.Damp(m, "ml_trail", 40, 60, 0.004), seep=lambda: M.Damp(m, "ml_seep", 1, 8, 0.0004), match=lambda: M.match(m), dust=lambda: M.duster(m), steam=lambda: M.E.Puffs("ml_steam", 12, True),
        spark=lambda: M.HU.halo("ml_spark", (1.0, 0.62, 0.24)), fire=lambda: M.BY.stovefire(m, sc))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(6)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.says = {k: BI.words("cups", ids) for k, ids in (("mill", ("m1", "m2")),)}
    st.bulb = M.BZ.lamp("ml_bulb", "POINT", (1.0, 0.68, 0.34), 0.0, 0.05)
    st.bulb.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    calm()
    return sc


def need_(st, k):
    if k not in st.got:
        st.got[k] = st.make[k]()
    return st.got[k]


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    from mathutils import Matrix
    li.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def turning(t, a, long=1.15):
    """A cup is taken, turned over and put back. Returns (how far turned, how far it is off the shelf, the grip 0..1, the hand's way in or out 0..1)."""
    k = (t - a) / long
    return ease(k, 0.22, 0.66), ease(k, 0.10, 0.30) * (1 - ease(k, 0.62, 0.86)), ease(k, -0.06, 0.08) * (1 - ease(k, 0.88, 1.02)), ease(k, -0.30, -0.04) * (1 - ease(k, 0.96, 1.26))


def animate(st, f):
    import birch as BI
    import numpy as np
    import mlyn as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    c3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: c3 @ V3((x, y, z))    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731
    off_ = lambda q: q.set(False)    # noqa: E731
    none = lambda q: q.set()    # noqa: E731
    away = dict(kit=off_, cups=off_, him=lambda q: q.hide(), me=lambda q: q.hide() if hasattr(q, "hide") else q.stand(5, 900, 0), right=lambda q: q.place(), left=lambda q: q.place(), rib=none, bow=none, soul=none, many=none, pond=off_, mill=off_,
                home=off_, son=off_, card=lambda q: setattr(q, "matrix_world", M.FAR), damp=none, trail=none, seep=none, match=lambda q: setattr(q, "matrix_world", M.FAR), dust=lambda q: setattr(q, "matrix_world", M.FAR), steam=lambda q: q.hide(),
                spark=lambda q: q((0, 0, -300), tuple(cam), 0.1, 0.0), fire=lambda q: q(None, t, tuple(cam)))
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            away[k](st.got[k])
            calm()
        return st.got[k]

    for a in st.area:
        a.data.energy, a.visible_glossy = 0, False
    st.bulb.data.energy = 0
    st.m["ml_litk"].inputs["Emission Strength"].default_value = 0.0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    mix = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k    # noqa: E731
    P = lambda x, y, z: V3((x, y, z))    # noqa: E731
    GOLD, ICE, WARM, POND = (1.0, 0.74, 0.44), (0.52, 0.76, 1.0), (1.0, 0.88, 0.70), (0.86, 1.0, 0.88)
    jaw = lambda: BI.talk(st.says["mill"], t)    # noqa: E731

    # sky low, sky high, sun, its colour, its direction, exposure, ambient, haze
    SKY = dict(day=((0.62, 0.70, 0.66), (0.20, 0.38, 0.56), 4.2, (1.0, 0.94, 0.82), (0.55, 0.48, -0.62), -0.50, 0.95, (0.56, 0.64, 0.60)),
               eve=((0.86, 0.44, 0.24), (0.16, 0.20, 0.36), 2.2, (1.0, 0.62, 0.34), (0.86, 0.10, -0.24), 0.02, 0.95, (0.52, 0.32, 0.26)),
               night=((0.050, 0.105, 0.150), (0.008, 0.020, 0.052), 1.3, (0.52, 0.74, 1.0), (0.50, 0.42, -0.76), 0.46, 1.5, (0.030, 0.062, 0.088)),
               dawn=((0.90, 0.62, 0.42), (0.34, 0.46, 0.60), 3.0, (1.0, 0.80, 0.56), (0.80, 0.20, -0.32), 0.30, 1.0, (0.62, 0.48, 0.40)))

    def out(a, ex=0.0, sun=1.0):
        q = SKY[a]
        st.sky(q[0], q[1], 1.0), BI.mist(q[7])
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = q[2] * sun, q[3], 0.02
        st.sun.matrix_world = V3(q[4]).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        st.sc.view_settings.exposure, st.amb.default_value = q[5] + ex, q[6]
        need("pond").m["pw_"].default_value = 0.35 * t

    # the light in the kitchen: through the window (power, colour), from behind me (power, colour), exposure, the water on the ceiling
    ROOM = dict(day=(230, (0.90, 1.0, 0.90), 54, (1.0, 0.92, 0.80), -0.42, 0.62), eve=(120, (1.0, 0.62, 0.32), 17, (0.66, 0.80, 1.0), -0.22, 0.36),
                late=(30, (0.36, 0.70, 1.0), 3.4, (0.46, 0.70, 1.0), 0.22, 0.05), dawn=(190, (1.0, 0.80, 0.54), 38, (1.0, 0.90, 0.78), -0.06, 0.46))

    def room(a, down=True, new=None, big=1.0, web=True, opened=0.0, ex=0.0, view=True, front=True, cups=True):
        """The kitchen. down: how the cups stand; new: the green one."""
        q = ROOM[a]
        out(dict(late="night").get(a, a))
        st.sun.data.energy = 0.0
        st.sc.view_settings.exposure = q[4] + ex
        k = need("kit")
        k.set(True, web, opened), k.water(t, q[5])
        if view:
            need("pond").set(True)
            st.m["ml_litk"].inputs["Emission Strength"].default_value = dict(day=0.0, eve=0.7, late=1.0, dawn=0.0)[a]
        F(0, (-2.85, 0.70, 1.78), (-0.2, 0.95, 1.05), 1.25, q[0] * big, q[1])
        st.area[0].visible_glossy = st.area[2].visible_glossy = w not in ("drip", "rules", "allup", "small1")    # porcelain shines
        if front:
            F(1, (-0.35, -1.75, 2.30), (-0.30, 1.6, 1.10), 1.5, q[2] * big, q[3])
        c = need("cups")
        c.set(cups, down, new)
        return k, c

    def upright(c, keys):
        for q in keys:
            c.c[q].put(M.cup_at(*q), False)

    def carry(c_, base, a, s, long=1.15, arm="right", sh=None, y=-0.165):
        """My glove turns a cup over. base: where it stands; a: when the hand closes."""
        q, lift, grip, way = turning(t, a, long)
        mid = V3(base) + V3((0.0, y * lift, 0.0375 + 0.050 * lift))
        ang = PI * (1 - q)
        c_.place(tr(mid) @ rot(ang, 4, "Y") @ rot(c_.turn * (2 * q - 1), 4, "Z"))
        if way > 0.002 or lift > 0:
            h = need(arm)
            gap = 0.056 + 0.030 * (1 - grip)
            R = rot(ang, 3, "Y")
            back = V3((0.10 * (1 if q > 0.5 else -1) * (1 - way) * 0.4, -0.34 * (1 - way), -0.16 * (1 - way)))
            o_ = mid + back
            h.h.set(tuple(x * (0.35 + 0.65 * grip) for x in (0.62, 0.66, 0.70, 0.74)), 0.20 + 0.35 * grip)
            h.place(G(o_ + R @ V3((gap, -0.082, -0.002)), R @ V3((-0.10, 0.99, 0.06)).normalized(), R @ V3((-0.99, -0.10, 0.0)).normalized()), sh or L(0.35, -0.60, -0.06), Dv(0.75, -0.65, 0.1), 0.42)
        return q

    def glowing(c, k, some=1.0, but=(), bright=1.0):
        """Everybody in the cups wakes up."""
        r = random.Random(11)
        for (j, i), c_ in c.c.items():
            a, b_, d, e = r.random(), r.random(), r.uniform(-0.05, 0.05), r.uniform(-0.06, 0.06)
            if (j, i) in but:
                continue
            q = ease(k * 1.8 - 0.8 * a, 0, 1)
            c_.light((0.95 + 0.55 * b_ + 0.10 * S(2.1 * t + 9 * a)) * q * bright, some * ease(k * 2.0 - 0.6 - 0.8 * b_, 0, 0.5) * (1.0 if a < 0.62 else 0.0), d + 0.012 * S(1.3 * t + 5 * b_), 0.45 + 0.5 * e, True, cam)
    HIS = M.HIS
    hero, wide = V3((GX, GY, GZ + 0.04)), 2.0

    def last(seep=1.0, tap=()):
        """The end and the beginning: all of them stand as cups should, and one does not."""
        k, c = room("dawn", down=False, new="down")
        F(2, (GX - 0.9, 0.75, 1.95), (GX, GY, 1.35), 0.6, 11.0, WARM), F(3, (GX + 0.35, 0.80, 1.60), (GX, GY, 1.34), 0.4, 2.2, POND)
        base = M.cup_at(*M.NEW) + V3((0, 0, 0.0010))
        c.tick(c.new, tap, base, t, True, 0.8)
        need("card").matrix_world = tr((GX - 0.004, GY - 0.022, GZ + 0.0006)) @ rot(0.10, 4, "Z")
        need("bow").set(c.new.o.matrix_world)
        if seep > 0:                                            # it drips, on one side only
            need("seep").set([], [(GX - 0.050 - 0.006 * i, GY - 0.036 - 0.013 * i, r * seep) for i, r in enumerate((0.0085, 0.0100, 0.0078))], lambda x, y: GZ + 0.0006)
        return V3((GX, GY - 0.04, GZ + 0.045))
    KNOCK = lambda *a: [x + d for x in a for d in (0.0, 0.17, 0.34)]    # noqa: E731

    # ------------------------------------------------------------ the green cup; when I started
    if w == "hook":
        hero, wide = last(1.0, KNOCK(0.10, 1.75)), 1.5

    elif w == "allup":
        k, c = room("day")
        F(2, (0.9, -0.5, 2.2), (-0.6, 1.3, 1.3), 0.8, 26, WARM)
        me = need("me")
        q = S(5.2 * u)
        A_ = V3((0.22 + 0.10 * C(5.2 * u), 0.62, 0.72)).normalized()
        D_ = V3((-0.50 + 0.095 * q + 0.03 * u, 1.330, 1.520 + 0.012 * C(10.4 * u)))
        X = M.GO.clench(me.g.hands[0], D_, A_, (-0.2, 0.9, 0.15), 1, 1.10)
        me.stand(-0.72, 0.98, PI - 0.06, nod=-0.10, head=-0.10 - 0.06 * q, hands=(X, None), hint=(0.7, 0.35, -0.6), face=dict(lids=0.95 * (1 - blink()), smile=0.2))
        need("dust").matrix_world = tr(D_) @ A_.to_track_quat("Z", "Y").to_matrix().to_4x4() @ tr((0, 0, 0.115))
        hero, wide = V3((-0.6, 1.5, 1.5)), 5.0

    # ------------------------------------------------------------ the mill, the man, his rules
    elif w == "mill":
        out("day")
        need("pond").set(True), need("mill").set(True, -0.55 * t, 0.55)
        F(2, V3(M.WHEEL) + V3((-4.5, -5.0, 2.0)), M.WHEEL, 2.0, 420, WARM)
        hero, wide = V3((-2.4, 0.7, 1.4)), 9.0

    elif w in ("rules", "rule1", "nice", "ribbon"):
        k, c = room("day")
        him = need("him")
        x, y = dict(rules=(-0.95, 0.42), rule1=(-0.42, 0.80), nice=(-0.62, 0.42), ribbon=(-0.62, 0.42))[w]
        a = math.atan2(cam.x - x, y - cam.y)
        if w in ("nice", "ribbon"):
            a = 0.46
        Mh = tr((x, y, 0)) @ rot(a, 4, "Z")
        face = dict(lids=0.97 * (1 - blink(0.7)), smile=0.42, nod=0.04, yaw=0.02 * S(1.7 * t), tilt=0.03 * S(1.1 * t))
        hands = (None, None)
        if w == "rules":                                        # his hands folded in front of him
            hands = tuple(Mh @ G(p, F_, n) for p, F_, n in (((-0.115, -0.265, 1.105), V3((0.93, -0.25, -0.10)).normalized(), V3((0.18, 0.95, 0.15)).normalized()), ((0.115, -0.300, 1.120), V3((-0.93, -0.22, -0.12)).normalized(), V3((-0.18, 0.95, 0.15)).normalized())))
            face.update(nod=0.05 + 0.06 * ease(t, T("rules") - 0.1, T("rules") + 0.2) * (1 - ease(t, T("rules") + 0.25, T("rules") + 0.6)))
        elif w == "rule1":                                      # a very long finger
            wag = S(9.5 * (t - T("never1"))) * ease(t, T("never1") - 0.05, T("never1") + 0.2) * (1 - ease(t, T("m1") + 1.6, T("m1") + 2.1))
            up = ease(t, t0 - 0.2, t0 + 0.30)
            hands = (Mh @ G((-0.168, -0.370 - 0.02 * up, 1.30 + 0.05 * up), V3((0.10 + 0.20 * wag, -0.10, 0.98)).normalized(), V3((0.25, -0.96, -0.06)).normalized()), None)
            face.update(jaw=jaw(), smile=0.34, tilt=-0.05 - 0.02 * wag, gaze=(0, 0))
        else:
            q = ease(t, T("color") - 0.45, T("color") + 0.10)
            hands = (None, Mh @ G((0.215, -0.400 - 0.07 * q, 1.24 + 0.07 * q), V3((-0.35, -0.86, 0.20)).normalized(), V3((-0.86, 0.40, -0.10)).normalized()))
            face.update(smile=0.55, gaze=(3, -4 * (1 - q)), nod=0.06 - 0.04 * q)
        him.pose(Mh, face, t, hands=hands)
        if w == "rule1":
            him.g.hands[0].set((0.03, 0.98, 1.02, 1.05), 0.72)
        if w == "rules":
            for h in him.g.hands:
                h.set((0.42, 0.46, 0.50, 0.55), 0.30)
        if w in ("nice", "ribbon"):
            h = him.g.hands[1]
            h.set((0.95, 1.0, 1.04, 1.08), 0.75)
            fist = h.root.matrix_world @ V3((0, -0.030, 0.088))
            pull, kp = None, 0.0
            if w == "ribbon":
                kp = ease(t, T("mygreen") - 0.02, T("mygreen") + 0.75)
                p0 = V3(fist) + V3((-0.02, -0.17, -0.10))
                tip = p0.lerp(L(0.045, -0.085, -0.36), kp)
                far = 1 - ease(t, t0 - 0.35, T("mygreen") - 0.02)
                at = tip + Dv(0.10, -0.26, 0.10) * far
                r = need("right")
                F_, n_ = Dv(-0.42, 0.52, -0.74).normalized(), Dv(-0.62, -0.72, -0.18).normalized()
                r.place(M_hold(M, r.h, at, F_, n_, 0.0040), L(0.27, -0.46, -0.08), Dv(0.85, -0.5, 0.1), 0.34)
                pull = tip
            need("rib").set(tuple(fist + V3((0, 0, -0.012))), t, tuple(Mh.to_3x3() @ V3((1, 0, 0))), tuple(pull) if pull else None, 1.0 if w == "ribbon" and t > T("mygreen") - 0.02 else 0.0)
        e_ = him.eye
        F(2, e_ + V3((0.85, -1.05, 0.35)), e_, 0.7, 19 if w != "ribbon" else 10, WARM), F(3, e_ + V3((-0.95, -0.55, 0.15)), e_, 0.6, 9, POND)
        hero, wide = (e_ if w != "ribbon" else V3(fist)), dict(rules=3.0, rule1=1.6, nice=2.2, ribbon=2.4)[w]

    elif w == "rule2":
        room("day")
        F(2, (0.7, -0.9, 1.5), (1.70, 0.95, 0.55), 0.7, 30, WARM), F(3, (2.0, -0.7, 0.9), (1.60, 0.95, 0.5), 0.5, 7, ICE)
        hero, wide = V3((1.62, 0.90, 0.48)), 2.2

    # ------------------------------------------------------------ his coat
    elif w == "drip":
        room("day")
        him = need("him")
        s = 0.30 * (t - t0)
        y = -0.62 + s
        kw = M.BT.stride(s + 0.2, 1.10, 1.0, 0.55)
        falls = [t0 - 1.5 + 0.47 * i for i in range(20)]
        him.pose(tr((0.0, y, 0)) @ rot(PI, 4, "Z"), dict(lids=0.95, smile=0.3), t, 0.55, [t - q for q in falls if 0 <= t - q < 0.47], **kw)
        tip = him.tip
        spots = []
        for i, q in enumerate(falls):
            a = t - q - 0.12 - math.sqrt(max(0.01, tip.z) / 4.9)
            if a > 0:
                g_ = random.Random(i)
                spots.append((tip.x + g_.uniform(-0.016, 0.016), tip.y - 0.30 * (t - q), (0.020 + 0.010 * g_.random()) * ease(a, 0, 0.12)))
        prints = []
        for i in range(-4, 5):                                  # and his shoes are wet as well
            for j, sx in ((0, 1), (1, -1)):
                s_ = 1.0 * (i + 0.30 - 0.5 * j) - 0.2
                if s - s_ > 0.34:
                    prints.append((sx * 0.094, -0.62 + s_ - 0.02, 0.0, sx, 1.0))
        need("damp").set(prints, spots)
        F(2, (0.9, -1.2, 1.5), (0.0, y, 0.7), 0.7, 26, WARM), F(3, (-0.9, -1.1, 0.8), (0.0, y, 0.6), 0.6, 13, POND)
        hero, wide = V3((-0.06, y - 0.12, 0.6)), 3.0

    elif w == "dry":
        out("day", 0.02)
        p, ml = need("pond"), need("mill")
        p.set(True), ml.set(True, -0.55 * t, 1.0)
        spots, prints = [], []
        for i in range(46):
            s = 0.02 + 0.95 * i / 45
            a, b_ = p.way(s), p.way(min(1, s + 0.02))
            d = V3((b_[0] - a[0], b_[1] - a[1], 0))
            d = d.normalized() if d.length > 1e-6 else V3((0, 1, 0))
            g_ = random.Random(i)
            spots.append((a[0] - d.y * 0.20 + g_.uniform(-0.03, 0.03), a[1] + d.x * 0.20 + g_.uniform(-0.03, 0.03), 0.034 + 0.018 * g_.random()))
            if i % 4 == 0 and i < 44:
                sx = 1 if i % 8 else -1
                prints.append((a[0] + d.y * (0.09 * sx + 0.03), a[1] - d.x * (0.09 * sx + 0.03), math.atan2(-d.x, d.y), sx, 1.15))
        need("trail").set(prints, spots, lambda x, y: M.g1(x, y) + 0.024)
        F(2, (-3.5, -8.5, 3.2), (-0.8, -3.5, 0.3), 1.5, 120, WARM)
        hero, wide = V3((-1.4, -4.4, 0.2)), 7.0

    # ------------------------------------------------------------ last Friday
    elif w in ("tap", "ear", "inside"):
        k, c = room("eve", big=0.85 if w == "inside" else 1.0)
        his = c.his
        bursts = (29.55, T("friday") + 0.42, T("tapping") - 0.06, T("tapping") + 0.75)
        y = HY - (HY - EDGE) * sum(ease(t, b_, b_ + 0.45) for b_ in bursts) / len(bursts)
        c.tick(his, KNOCK(*bursts, T("k1") - 0.62), V3((HX, y, GZ)), t, True, 1.1)
        F(2, (HX + 0.75, 0.60, 1.95), (HX, 1.75, 1.35), 0.5, 6.5 if w != "inside" else 2.0, GOLD), F(3, (HX - 0.8, 0.7, 1.35), (HX, 1.75, 1.35), 0.5, 2.6, ICE)
        hero, wide = V3((HX, y - 0.04, GZ + 0.04)), 1.5
        if w == "ear":
            me = need("me")
            q = ease(t, t0 - 0.1, T("ear") + 0.12)
            me.stand(HX - 0.015, 1.405 + 0.060 * q, -PI / 2 + 0.06, -0.045, nod=0.02, head=0.0, tilt=-0.30 * q - 0.04, hands=(None, None), face=dict(lids=0.95 * (1 - blink(2.35)), smile=0.05, gaze=(-6 + 10 * S(1.7 * t), 3)))
            F(4, (-1.5, 0.9, 1.7), (HX, 1.6, 1.38), 0.5, 7.5, GOLD)
            hero, wide = V3((HX - 0.09, 1.60, 1.40)), 1.6
        if w == "inside":
            g_ = ease(t, t0 + 0.05, T("morning1") + 0.10)
            pat = max(0.0, S(PI * min(1, max(0, (t - T("morning1")) / 0.5))))
            his.light(1.30 * g_ + 0.10 * S(3 * t) * g_, ease(t, T("k1") - 0.05, T("k1") + 0.45), 0.012 * S(2.2 * t), 0.47 + 0.03 * pat, True, cam)
            st.bulb.location, st.bulb.data.energy = (HX, EDGE - 0.10, GZ + 0.03), 0.16 * g_
            hero, wide = V3((HX, EDGE - 0.044, GZ + 0.04)), 2.0

    elif w == "turn":
        k, c = room("eve")
        a = T("turned") - 0.02
        q = carry(c.his, (HX, EDGE, GZ), a, 1, 1.35)
        out_ = T("c4") + 0.10
        dim = 1 - 0.62 * ease(t, out_ - 0.2, out_ + 0.8)             # the kitchen holds its breath
        for a_ in st.area[:2]:
            a_.data.energy *= dim
        F(2, (HX + 0.85, 0.55, 2.0), (HX, 1.75, 1.35), 0.5, 7.5 * dim, GOLD), F(3, (HX - 0.8, 0.7, 1.35), (HX, 1.75, 1.35), 0.5, 3.0 * dim, ICE)
        g_ = 1.2 * (1 - ease(t, T("c4") - 0.1, T("c4") + 0.6))
        c.his.light(g_ * (0.5 + 0.5 * ease(t, t0, t0 + 0.2)), 0.0, 0.0, 0.45, q < 0.5, cam)
        if t > out_:
            v = t - out_
            r_ = 0.040 * ease(v, -0.05, 0.75)
            need("soul").set((HX + 0.012 * S(2.6 * v), EDGE - 0.02 * v, GZ + 0.055 + 0.060 * ease(v, 0, 0.8) + 0.050 * v), max(0.004, r_), tuple(cam), t, 1.25 * ease(v, 0, 0.4), 0.10, 0.8 * (1 - ease(v, 0.1, 0.9)))
        hero, wide = V3((HX, EDGE - 0.08, GZ + 0.05)), 2.0

    elif w == "out":
        k, c = room("eve", down=True, ex=0.30)
        c.his.put(V3((HX, EDGE, GZ)), False)
        k.glass.hide_render = True
        s = ease(t, t0 - 0.55, T("window") + 0.10)
        v = V3(path(s, (0.0, (HX, 1.70, 1.47)), (0.35, (-0.86, 1.42, 1.56)), (0.86, (-1.95, 0.99, 1.50)), (1.0, (-2.75, 0.90, 1.52))))
        v.z += 0.018 * S(5 * t)
        need("soul").set(tuple(v), 0.046, tuple(cam), t, 1.0, 1.2, 0.0)
        hero, wide = v, 2.6

    elif w == "pond":
        out("eve", 0.06, 0.6)
        need("pond").set(True)
        st.m["ml_litk"].inputs["Emission Strength"].default_value = 1.4
        v = f["cam"] @ V3((0.10 * S(1.4 * t), 0.02 + 0.05 * S(2.1 * t), -1.75 - 0.25 * u))
        need("soul").set(tuple(v), 0.072, tuple(cam), t, 1.0, 6.0, 0.0)
        hero, wide = v, 5.0

    # ------------------------------------------------------------ Mrs. Hale
    elif w in ("hale", "home"):
        out("night", 0.10)
        h = need("home")
        X = FAR_X
        lamp = V3(h.lamp) + V3((0, -0.16, 0.02))
        st.bulb.location, st.bulb.data.energy = lamp, 46
        need("spark")(tuple(lamp + V3((0, -0.02, 0.0))), tuple(cam), 0.42, 0.42)
        st.m["ml_litk"].inputs["Emission Strength"].default_value = 0.9
        if w == "hale":
            h.set(True, 0.0, 1.0, 0.0)
            v = f["cam"] @ V3((-0.05 + 0.07 * S(1.6 * t), -0.10 + 0.05 * S(2.3 * t), -1.70 - 0.45 * u))
            r_ = 0.070
            F(2, (X + 3.0, -14.0, 5.0), (X, -4.0, 0.0), 3.0, 260, ICE)
        else:
            op = ease(t, T("lighton") - 0.35, T("lighton") + 0.35) * (1 - ease(t, T("lighton") + 0.85, T("lighton") + 1.25))
            h.set(True, 0.62 * op, 1.0, ease(t, T("lighton") + 1.00, T("lighton") + 1.40))
            v = V3(path(t, (t0 - 0.3, (X + 0.36, -0.35, 1.36)), (T("lighton") - 0.05, (X + 0.10, 1.25, 1.42)), (T("lighton") + 0.35, (X + 0.04, 1.42, 1.42)), (T("lighton") + 0.90, (X + 0.06, 3.3, 1.35))))
            v.z += 0.02 * S(3.1 * t)
            r_ = 0.070
            F(2, (X + 2.6, -5.0, 4.0), (X, 1.0, 0.3), 2.0, 70, ICE)
            F(3, (X, 3.2, 2.1), (X, 2.2, 0.9), 0.5, 16 * op, GOLD)
            if t > T("lighton") + 0.88:
                v = None
        need("soul").set(tuple(v) if v else None, r_, tuple(cam), t, 1.0, 5.0, 0.0)
        hero, wide = (v if v and w == "hale" else V3((X + 0.5, 2.0, 1.4))), 5.0

    elif w == "son":
        out("night")
        st.sun.data.energy = 0.0
        q = need("son")
        q.set(True)
        need("home").set(False, 0.0, 1.0, 0.0)
        a = q.AT
        st.sc.view_settings.exposure = 0.34
        st.bulb.location, st.bulb.data.energy = q.lamp, 8.0
        F(2, a + V3((0.5, -1.4, 0.7)), a + V3((0, 0, 0.12)), 0.7, 13, WARM), F(3, a + V3((-0.9, -1.0, -0.2)), a + V3((0.1, 0, 0.05)), 0.6, 3.5, ICE)
        hero, wide = a + V3((-0.02, -0.06, 0.15)), 2.4

    # ------------------------------------------------------------ all of them
    elif w in ("who", "shelf", "newcup", "behind", "other"):
        k, c = room("late", new="up", ex=0.40 if w == "who" else 0.06)
        upright(c, (HIS,))
        glowing(c, ease(t, t0 + 0.05, t0 + 1.25) if w == "who" else 1.0, 1.0, (HIS,), 1.5 if w == "who" else 1.0)
        need("bow").set(c.new.o.matrix_world)
        if w == "who":
            hero, wide = V3((-0.6, 1.75, 1.45)), 4.0
        elif w in ("shelf", "newcup"):
            z = ease(cam.x, 0.0, 0.68)
            F(2, (GX + 0.10, 0.65, 2.05), (GX, GY, 1.36), 0.4, 1.2 + 4.6 * z, POND), F(3, (GX - 0.75, 0.9, 1.55), (GX, GY, 1.35), 0.4, 0.5 + 1.7 * z, GOLD)
            hero, wide = (V3((cam.x + 0.15, 1.75, 1.35)) if w == "shelf" else V3((GX, GY - 0.03, GZ + 0.05))), 2.0
        else:
            him = need("him")
            xh, yh = (0.52, -0.52) if w == "behind" else (0.48, -0.95)
            Mh = tr((xh, yh, 0)) @ rot(math.atan2(cam.x - xh, yh - cam.y), 4, "Z")
            q = ease(t, t0 - 0.05, t0 + 0.32) if w == "behind" else 1.0
            him.pose(Mh, dict(lids=0.98 * (1 - blink(1.2)), smile=0.46 + 0.10 * ease(t, T("m2") + 0.9, T("m2") + 1.4) if w == "behind" else 0.56, jaw=jaw() if w == "behind" else 0.0, nod=0.10, tilt=0.10 * q, gaze=(0, -3)), t,
                     hands=(Mh @ G((-0.10, -0.250, 1.12), V3((0.93, -0.25, -0.10)).normalized(), V3((0.18, 0.95, 0.15)).normalized()), Mh @ G((0.12, -0.285, 1.135), V3((-0.93, -0.22, -0.12)).normalized(), V3((-0.18, 0.95, 0.15)).normalized())))
            for h in him.g.hands:
                h.set((0.42, 0.46, 0.50, 0.55), 0.30)
            e_ = him.eye
            F(2, e_ + V3((-0.75, 0.95, 0.10)), e_, 0.7, 9, GOLD), F(3, e_ + V3((0.9, 0.50, 0.45)), e_, 0.6, 7, ICE)
            hero, wide = e_, 1.8
            if w == "other":
                z = ease(t, T("other") - 0.2, T("other") + 0.4)
                F(4, (1.0, -0.6, 1.9), (1.65, 1.1, 0.9), 0.8, 30 * z, (0.72, 0.86, 1.0))
                hero = e_.lerp(V3((1.60, 0.95, 1.2 - 0.7 * ease(t, T("other") + 0.9, t1))), z)
                wide = 2.2

    # ------------------------------------------------------------ the other rule
    elif w == "lit":
        k, c = room("late", new="up", web=False, opened=1.0, ex=-0.02)
        upright(c, (HIS,))
        a = T("lit") + 0.42                                     # the match is among the wood
        on = ease(t, a - 0.05, a + 1.1)
        if t > a - 0.05:
            need("fire")((M.FIRE.x, M.FIRE.y - 0.02, 0.325 - 0.24 * (1 - ease(t, a - 0.05, a + 0.60))), t, tuple(cam))
        flick = 1 + 0.10 * S(17 * t) + 0.08 * S(29 * t + 1)
        F(2, (1.70, 1.02, 0.44), (1.62, 0.1, 0.55), 0.26, 30 * on * flick, (1.0, 0.52, 0.18)), F(3, (0.95, -0.35, 1.25), (1.70, 0.95, 0.45), 0.6, 11, (0.66, 0.84, 1.0))
        p = V3(path(t, (t0 - 0.35, tuple(L(0.13, -0.24, -0.42))), (a, (1.685, 1.045, 0.405)), (a + 0.18, (1.685, 1.045, 0.405)), (a + 0.85, tuple(L(0.24, -0.46, -0.30)))))
        r = need("right")
        away_ = V3((1.70, 1.10, 0.40)) - cam
        A_ = (away_.normalized() * 0.94 + V3((0, 0, 0.30))).normalized()     # the stick points into the stove
        held = t < a + 0.16
        mt = need("match")
        at = p - A_ * 0.040 if held else p
        r.place(M_hold(M, r.h, p - A_ * 0.042, (A_ * 0.80 + Dv(-0.45, 0.05, 0)).normalized(), Dv(-0.52, -0.80, -0.20).normalized(), 0.0026 if held else 0.016), L(0.24, -0.50, -0.02), Dv(0.8, -0.55, 0.1), 0.36)
        hm = p if held else V3((1.685, 1.045, 0.395))
        mt.matrix_world = tr(hm) @ A_.to_track_quat("Z", "Y").to_matrix().to_4x4()
        need("spark")(tuple(hm + V3((0, -0.004, 0.010)) + Dv(0, 0, 0.012)), tuple(cam), 0.052 * (1 + 0.10 * S(23 * t)), 1.5 * (1 - 0.6 * on))
        st.bulb.location, st.bulb.data.energy = hm + V3((0, -0.04, 0.03)), 0.7 * (1 - on)
        hero, wide = V3((1.68, 1.00, 0.44)), 2.2

    elif w in ("dry2", "small1", "small2", "spider", "under"):
        k, c = room("late", new="up" if w in ("dry2", "small1") else None, web=False, opened=1.0, ex=-0.04)
        upright(c, (HIS,))
        if w not in ("dry2", "small1"):
            c.new.put(None)
        need("fire")((M.FIRE.x, M.FIRE.y - 0.02, 0.325), t, tuple(cam))
        flick = 1 + 0.07 * S(17 * t) + 0.05 * S(29 * t + 1)
        F(2, (1.72, 0.55, 0.62), (0.1, 0.45, 0.75), 0.35, 58 * flick, (1.0, 0.54, 0.20))
        F(5, (-1.2, -1.5, 2.2), (0.1, 0.8, 0.9), 1.4, 9, (0.50, 0.74, 1.0))
        him = need("him")
        x, y = 0.20, 0.50
        s1, s2, s3 = (T("smaller1") + d for d in (-0.05, 0.62, 1.20))
        a1 = T("smaller2") - 0.05
        k_ = 1 - 0.30 * ease(t, s1, s1 + 0.34) - 0.24 * ease(t, s2, s2 + 0.34) - 0.16 * ease(t, s3, s3 + 0.34)
        k_ = k_ - 0.17 * ease(t, a1, a1 + 0.36) - 0.097 * ease(t, a1 + 0.45, a1 + 0.90)
        jolt = max(max(0.0, S(PI * min(1, max(0, (t - q) / 0.4)))) for q in (s1, s2, s3, a1, a1 + 0.45))
        steam = need("steam")
        if w == "dry2":
            stop = T("stopped") + 0.12
            M.dryness(st.m, ease(t, stop, stop + 1.2))
            Mh = tr((x + 0.06, y - 0.10, 0)) @ rot(-PI / 2 - 0.42, 4, "Z")
            drops = [q for q in (t - (t0 - 0.25), t - (t0 + 0.18)) if q >= 0]
            hang = (t - stop + 0.35) if t < stop + 0.5 else None    # the last one does not fall
            him.pose(Mh, dict(lids=0.95, smile=0.1, yaw=0.5 * ease(t, stop - 0.2, stop + 0.5)), t, 0.0, drops)
            if hang is not None and hang > 0:
                him.drip[3].matrix_world = tr(him.tip + V3((0, 0, -0.006))) @ Matrix.Scale(1.1 * ease(hang, 0, 0.3) * (1 - ease(hang, 0.45, 0.8)) + 1e-3, 4)
            for i in range(10):
                q = (0.55 * t + i * 0.37) % 1.0
                b_ = him.tip.lerp(him.g.root.matrix_world @ V3((0.06, 0.15, 0.80)), (i * 0.618) % 1.0)
                steam.set(i, tuple(b_ + V3((0.10 * S(i) * q, -0.05 - 0.05 * q, 0.55 * q))), tuple(cam), 0.10 + 0.16 * q, 0.15 * S(PI * q) * ease(t, stop - 0.05, stop + 0.4), (0.50, 0.36, 0.26), 0.3 * t)
            need("damp").set([], [(him.tip.x, him.tip.y, 0.075), (him.tip.x + 0.05, him.tip.y - 0.06, 0.03), (him.tip.x - 0.06, him.tip.y + 0.03, 0.022)])
            F(3, (0.6, -1.3, 1.4), (0.25, 0.4, 0.8), 0.7, 9, ICE)
            hero, wide = him.tip + V3((0, 0, 0.12)), 2.6
        else:
            M.dryness(st.m, 1.0)
            Mh = tr((x, y, 0)) @ rot(math.atan2(0.03 - x, y + 1.1) if w == "small1" else 0.10, 4, "Z")
            if w == "small1":                                   # he looks at his own hands
                q = 1 - ease(t, s3 + 0.2, s3 + 0.55)
                hands = tuple(Mh @ G((sd * 0.165, -0.330, 1.10 + 0.03 * q), V3((-sd * 0.12, -0.42, 0.90)).normalized(), V3((-sd * 0.10, 0.90, 0.42)).normalized()) for sd in (-1, 1))
                face = dict(lids=1.0, smile=0.10, jaw=0.22 * jolt, nod=0.30 * q - 0.10 * (1 - q), gaze=(0, -10 * q + 8 * (1 - q)), tilt=0.06 * (1 - q))
            else:                                               # and then up, at me
                hands = (None, None)
                face = dict(lids=1.0, smile=0.30, jaw=0.20 * jolt, nod=-0.22, gaze=(0, 12), tilt=0.10 * S(1.4 * t))
            if w in ("small1", "small2"):
                him.pose(Mh, face, t, 0.0, (), 0.0, k_, hands=hands)
                e_ = him.eye
                F(3, e_ + V3((-0.75, -1.05, 0.45)) * max(0.35, k_), e_, 0.6 * max(0.3, k_), 15 * max(0.10, k_ ** 1.7), (0.74, 0.88, 1.0))
                for i in range(12):                             # every time, a puff
                    q0 = max((q for q in (s1, s2, s3, a1, a1 + 0.45) if q <= t), default=None)
                    if q0 is None or t - q0 > 0.9:
                        break
                    q, a_ = (t - q0) / 0.9, 2.4 * i
                    kk = max(0.10, k_)
                    steam.set(i, (x + kk * (0.26 + 0.40 * q) * C(a_), y + kk * (0.18 + 0.24 * q) * S(a_), kk * (0.10 + 1.75 * ((i * 0.618) % 1.0)) + 0.18 * q * kk), tuple(cam), kk * (0.16 + 0.24 * q), 0.30 * (1 - q) ** 1.4 * ease(q, 0, 0.12), (0.50, 0.42, 0.36), 0.4 * t)
                hero, wide = e_, 2.2 if w == "small1" else 3.4
            if w == "small2":
                need("match").matrix_world = tr((x + 0.078, y - 0.020, 0.0016)) @ rot(0.6, 4, "Z") @ rot(PI / 2, 4, "X")
        if w == "spider":                                       # what a spider sees
            me = need("me")
            q = ease(t, t0 - 0.25, T("spider") + 0.30) ** 1.3
            z = 0.88 * (1 - q) + 0.002
            c.new.put((x, y, z), True), need("bow").set(c.new.o.matrix_world)
            F_ = V3((-0.66, 0.62, -0.38)).normalized()
            n_ = (V3((0, 0, -1)) + F_ * F_.z).normalized()
            wr = G(V3((x, y, z + 0.0885)) - F_ * 0.080 - n_ * 0.022, F_, n_)
            me.g.hands[0].set((0.15, 0.16, 0.17, 0.20), 0.45)
            Mi = (rot(PI, 4, "Z") @ rot(0.46 + 0.08 * q, 4, "X")).to_3x3().inverted()     # the elbow stays where the forearm comes from
            sh = V3((x - 0.07, y - 0.76, -0.34 - 0.08 * q)) + Mi.inverted() @ (V3((-0.146, 0.004, me.g.zs - 0.034)) * me.k)
            pole = Mi @ (wr.translation - F_ * 0.24 - (sh + wr.translation) * 0.5).normalized()
            pole = (-pole.x, pole.y, pole.z)
            me.stand(x - 0.07, y - 0.76, PI, -0.34 - 0.08 * q, nod=0.60, lean=0.46 + 0.08 * q, hands=(wr, None), hint=pole, face=dict(lids=1.0, smile=0.62, gaze=(4, -10)))
            F(3, (x - 0.5, y - 0.2, 0.25), (x - 0.2, y - 0.2, 1.1), 0.5, 5.0, WARM), F(4, (x + 0.7, y + 0.5, 1.4), (x - 0.1, y - 0.3, 1.2), 0.6, 9, (0.74, 0.88, 1.0))
            hero, wide = V3((x, y, max(0.16, z))), 4.0
        if w == "under":                                        # and what you do next
            s = ease(t, t0 + 0.20, t0 + 0.98)
            knock = max(0.0, S(PI * min(1, max(0, (t - t1 + 0.34) / 0.16)))) + 0.7 * max(0.0, S(PI * min(1, max(0, (t - t1 + 0.16) / 0.14))))
            lift = 0.0014 * ease(s, 0.25, 0.5)
            c.new.put((x, y, 0.0006 + lift), True, tilt=0.05 * knock), need("bow").set(c.new.o.matrix_world)
            cx = x + 0.235 * (1 - s)
            need("card").matrix_world = tr((cx, y - 0.004, 0.0012)) @ rot(0.06, 4, "Z")
            r, l_ = need("right"), need("left")
            r.place(M_hold(M, r.h, V3((cx + 0.074, y - 0.020, 0.003)), Dv(-0.80, 0.52, -0.28).normalized(), Dv(-0.20, -0.42, -0.88).normalized(), 0.0030), L(0.30, -0.33, -0.02), Dv(0.85, -0.3, 0.3), 0.34)
            l_.h.set((0.20, 0.22, 0.24, 0.28), 0.35)
            l_.place(G((x - 0.034, y - 0.098, 0.112 + 0.004 * knock), V3((0.32, 0.93, -0.12)).normalized(), V3((0.04, -0.13, -0.99)).normalized()), L(-0.30, -0.30, -0.02), Dv(-0.85, -0.3, 0.3), 0.34)
            F(3, (x - 0.5, y - 0.7, 0.9), (x, y, 0.03), 0.4, 5.5, (0.80, 0.90, 1.0))
            hero, wide = V3((x, y - 0.04, 0.05)), 2.4

    # ------------------------------------------------------------ that night
    elif w == "night":
        k, c = room("late", web=False, ex=0.04)
        glowing(c, 1.0, 1.0)
        upright(c, [(j, i) for (j, i) in c.c if j > EYE_ or (j == EYE_ and (i < 2 or i == HIS[1]))])
        for q in c.c.values():
            pass
        P_, R_, K_ = [], [], []
        step, long = 0.46, 0.62
        a0 = t0 + 0.10
        busy = None
        for n, i in enumerate(range(2, 7)):
            a, c_ = a0 + n * step, c.c[EYE_, i]
            base = M.cup_at(EYE_, i)
            if a - 0.10 <= t < a + long * 0.92 and (busy is None):
                busy = n
                carry(c_, base, a, 1, long, y=-0.10)
                c_.light(1.0 * (1 - ease(t, a + 0.3 * long, a + long)), 0.0, 0.0, 0.45, True, cam)
            elif t >= a + long * 0.92:
                c_.put(base, False), c_.light()
        for (j, i) in c.c:                                      # and out they come
            a = a0 + (i - 2) * step + 0.42 if j == EYE_ else t0 - 0.5 - 0.12 * ((i * 7) % 9)
            v = t - a
            if (j < EYE_) or i == HIS[1] and j == EYE_ or v < 0 or v > 3.0:
                continue
            p = M.cup_at(j, i)
            P_.append((p.x - 0.10 * v ** 1.5 + 0.02 * S(3 * v + i), p.y - 0.10 - 0.16 * min(1.0, v) - 0.05 * v, p.z + 0.07 + 0.26 * v)), R_.append(0.030 * ease(v, 0, 0.35)), K_.append(0.95)
        if P_:
            n = 170
            pad = n - len(P_)
            need("many").set(np.array(P_ + [(0, 0, -300)] * pad), np.array(R_ + [0.001] * pad), np.array(K_ + [0.0] * pad), tuple(cam))
        F(2, (cam.x + 0.6, 0.55, 2.0), (cam.x, 1.75, 1.35), 0.5, 7.0, (0.74, 0.88, 1.0)), F(3, (cam.x - 0.5, 0.95, 1.30), (cam.x, 1.75, 1.35), 0.4, 3.0, GOLD)
        hero, wide = V3((cam.x, 1.70, 1.36)), 2.4

    elif w == "lights":
        out("night", 0.14)
        p = need("pond")
        p.set(True), need("mill").set(True, -0.4 * t, 0.4)
        r = np.random.default_rng(82)
        n = 170
        nh = len(p.lamps)
        tgt = r.integers(0, nh, n)
        go = t0 - 5.2 + 6.4 * r.random(n)
        Ts = np.array([tuple(p.lamps[q]) for q in tgt]) + r.normal(0, (0.8, 0.8, 0.5), (n, 3))
        a, b_ = np.array((-2.55, 0.75, 1.50)), Ts
        s = np.clip((t - go) / 5.0, 0, 1)[:, None]
        e = s ** 1.25
        side = r.normal(0, 1, (n, 1))
        Q_ = a + (b_ - a) * e + np.concatenate([0 * side, 3.4 * side * np.sin(PI * e) + 0.25 * np.sin(1.7 * t + 9 * side), (1.1 + 1.5 * r.random((n, 1))) * np.sin(PI * e) + 0.10 * np.sin(2.3 * t + 5 * side)], 1)
        k = np.where((s[:, 0] > 0.004) & (s[:, 0] < 0.985), 1.0, 0.0) * np.clip(s[:, 0] * 14, 0, 1)
        R_ = np.full(n, 0.085)
        for i in range(nh):                                     # one lamp after the other over the doors
            Q_[i], k[i], R_[i] = p.lamps[i], 1.5 * ease(t, t0 + 0.10 + 0.23 * ((i * 3) % nh), t0 + 0.35 + 0.23 * ((i * 3) % nh)), 0.15
        need("many").set(Q_, R_, k, tuple(cam))
        st.m["ml_litk"].inputs["Emission Strength"].default_value = 0.35 + 1.0 * ease(t, t0, t0 + 1.8)
        F(2, (-3.0, 1.2, 1.7), (-9, 1.5, -0.7), 0.8, 120, (1.0, 0.72, 0.42))
        hero, wide = V3((-20.0, 3.0, 1.0)), 14.0

    # ------------------------------------------------------------ now
    elif w == "every":
        k, c = room("dawn", down=False, new=None)
        c.new.put(cup_ := M.cup_at(*M.NEW) + V3((0, 0, 0.0010)), True), need("bow").set(c.new.o.matrix_world)
        need("card").matrix_world = tr((GX - 0.004, GY - 0.022, GZ + 0.0006)) @ rot(0.10, 4, "Z")
        F(2, (cam.x + 0.9, -0.6, 2.2), (cam.x, 1.75, 1.45), 0.8, 20, WARM)
        hero, wide = V3((cam.x, 1.75, 1.45)), 4.0

    elif w == "one":
        a, b_ = T("except") + 0.85, T("k2") + 1.10
        hero, wide = last(1.0, KNOCK(a, T("k2") - 0.55)), 1.5
        c = st.got["cups"]
        g_ = ease(t, T("k2") - 0.15, T("k2") + 0.25) * (1 - ease(t, T("k2") + 1.0, T("k2") + 1.5))
        c.new.light(0.0 * g_, 0.0, 0.0, 0.45, True, cam)

    if w not in ("dry2", "small1", "small2", "spider", "under"):
        M.dryness(st.m, 0.0)
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


EYE_ = 1


def M_hold(M, h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """Something thin between thumb and first finger."""
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = M.B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return M.B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    arm = lambda a: ok(a.objs()) if hasattr(a, "objs") else ok([a.o, a.cb, a.h.ob])    # noqa: E731
    return dict(him=ok(g["him"].objs()), me=ok(g["me"].objs()), right=arm(g["right"]), left=arm(g["left"]), his=[g["cups"].his.o], new=[g["cups"].new.o]), ("ml_soul", "ml_lights", "ml_damp", "ml_trail", "ml_seep", "ml_steam", "ml_spark", "ml_web", "mi_drop", "ml_watr")


PAIRS = (("me", "his"), ("me", "new"), ("right", "his"), ("right", "new"), ("left", "new"), ("him", "right"))
BLACK = []

CAPS = [("b3-0.17", "side+1.2", 560), ("m2-0.30", "e1-0.10", 560), ("stopped+0.95", "e3-0.10", 1640)]

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """The waltz on the cups; bar: 0..11, a second and a quarter each."""
    return ("waltz82", at, to, vol, dict(loop=False, start=0.02 + 1.26 * bar, fade=fade, fadein=fadein, **k))


def rims(at, to, vol, bar=0, fade=0.9, fadein=0.12, **k):
    return ("rims82", at, to, vol, dict(loop=False, start=0.02 + 1.827 * bar, fade=fade, fadein=fadein, **k))


ROOM = lambda a, b, v=0.20, start=0.0, **k: ("mill82in", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MILL = lambda a, b, v=0.34, start=0.0, **k: ("mill82", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
POND = lambda a, b, v=0.20, start=0.0, **k: ("frog_pond", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
LIGHT = lambda a, b, v=0.20, start=0.0, **k: ("float82", a, b, v, dict(LOOP, start=start, **dict(dict(fadein=0.3, fade=0.3), **k)))    # noqa: E731
FIRE = lambda a, b, v=0.24, start=0.0, **k: ("stove_fire", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731

MIX = [
    # don't turn over the green one
    ROOM("0", "a2-0.12", 0.22), one("taps82", "0+0.10", 1.0, 0.62, 0.03), one("taps82b", "0+1.75", 0.75, 0.55, 0.03),
    # when I started
    ROOM("a2-0.12", "b1-0.15", 0.16, 2.6), tune("a2-0.12", "stove1-0.10", 0.30, 0, 0.35), one("face_wipe", "a2+0.10", 1.0, 0.10), one("face_wipe", "allup-0.10", 1.0, 0.10),
    # the mill and its rules
    MILL("b1-0.15", "rules-0.29", 0.34, 1.0), ("mere_day", "b1-0.15", "rules-0.29", 0.14, dict(LOOP, start=1.0)), ROOM("rules-0.29", "stove1-1.31", 0.16, 6.0), ROOM("stove1-1.31", "b2-0.15", 0.26, 9.5),
    # my favourite colour
    ROOM("b2-0.15", "b3-0.17", 0.14, 0.5), tune("b2-0.10", "b3-0.10", 0.27, 4, 0.5), one("satin_slip", "color-0.45", 1.3, 0.22), one("satin_slip", "mygreen-0.05", 1.6, 0.36),
    # always dripping, on one side
    ROOM("b3-0.17", "rained-0.37", 0.22, 3.0), ("wet_steps", "b3-0.17", "rained-0.37", 0.24, dict(LOOP)),
    *[one(f"splat82{'ab'[i % 2]}", f"b3{-0.17 - 1.5 + 0.47 * i + 0.455:+.3f}", 0.5, 0.40, 0.01) for i in range(3, 12)],
    MILL("rained-0.37", "c1-0.20", 0.26, 5.0), ("mere_day", "rained-0.37", "c1-0.20", 0.16, dict(LOOP, start=6.0)),
    # one of the cups was tapping
    ROOM("c1-0.20", "k1-0.25", 0.18, 7.0), one("taps82", "c1-0.10", 1.0, 0.55, 0.03), one("taps82b", "friday+0.42", 1.0, 0.58, 0.03), one("taps82", "tapping-0.06", 0.80, 0.62, 0.03), one("taps82b", "tapping+0.75", 1.0, 0.60, 0.03),
    one("wool_coat", "c2+0.10", 1.6, 0.12), ROOM("k1-0.25", "c3-0.24", 0.10, 8.0, lp=300), one("taps82", "k1-0.62", 1.0, 0.50, 0.03), LIGHT("k1-0.20", "c3-0.10", 0.13, 1.0, lp=2400),
    # I turned it over
    ROOM("c3-0.24", "across-0.10", 0.14, 9.0), one("lift82", "turned+0.10", 0.6, 0.44), one("set82a", "turned+1.13", 0.8, 0.52, 0.03), one("free82", "c4+0.10", 3.3, 0.40, 0.05),
    # across the pond, home
    LIGHT("bubble+0.70", "c5-0.18", 0.17, 2.0), rims("window-0.05", "d1-0.05", 0.30, 0), POND("across-0.10", "c5-0.18", 0.20, 1.0), ("clock_room", "c5-0.18", "still-0.23", 0.14, dict(LOOP)),
    POND("still-0.23", "d1-0.20", 0.16, 6.0), LIGHT("still-0.23", "lighton+0.90", 0.16, 4.0), one("home_door", "lighton-0.38", 1.6, 0.34), one("latch_shut", "lighton+1.18", 0.9, 0.24),
    # that's who is in the cups; and there is a new one
    one("wake82", "d1-0.20", 3.6, 0.44, fade=0.5), ROOM("d1-0.20", "e1-0.20", 0.18, 1.0), one("set82b", "newone-0.08", 0.8, 0.40, 0.03), one("satin_slip", "green3-0.05", 1.2, 0.20),
    one("wool_coat", "m2-0.34", 1.0, 0.18),
    # the other rule
    ROOM("e1-0.20", "e2-0.15", 0.16, 6.0), one("match82", "lit-0.68", 1.25, 0.46, 0.02), one("whoomp82", "lit+0.37", 2.4, 0.48, 0.03), FIRE("lit+0.40", "e2-0.15", 0.26, fadein=0.4), FIRE("e2-0.15", "f1-0.15", 0.20, 3.0),
    one("splat82a", "e2-0.15", 0.5, 0.40, 0.01), one("splat82b", "e2+0.49", 0.5, 0.42, 0.01), one("steam82", "stopped+0.08", 1.8, 0.28),
    # and smaller, and smaller
    tune("smaller1-0.46", "thatnight+1.72", 0.27, 4, 0.5),
    one("shrink82a", "smaller1-0.05", 0.8, 0.46, 0.03), one("shrink82b", "smaller1+0.62", 0.8, 0.44, 0.03), one("shrink82c", "smaller1+1.20", 0.8, 0.42, 0.03), one("shrink82d", "smaller2-0.05", 0.8, 0.40, 0.03), one("shrink82e", "smaller2+0.40", 0.8, 0.38, 0.03),
    # as you do with a spider
    one("dome82", "spider+0.30", 1.95, 0.38, 1.46, fade=0.1), one("card82", "f1-1.25", 1.0, 0.44, 0.02), one("taps82c", "f1-0.49", 0.36, 0.40, 0.03),
    # all the others
    ROOM("f1-0.15", "others+0.32", 0.12, 3.0), LIGHT("f1-0.15", "others+0.40", 0.14, 5.0),
    *[one(f"set82{'abcde'[i]}", f"f1{-0.15 + 0.10 + 0.46 * i + 0.53:+.3f}", 0.7, 0.44, 0.03) for i in range(5)],
    POND("others+0.32", "f2-0.19", 0.20, 3.0), rims("others+0.32", "f2-0.10", 0.30, 8, 0.6), one("homes82", "others+0.32", 2.4, 0.36), LIGHT("others+0.32", "f2-0.19", 0.16, 1.0),
    # except one
    ROOM("f2-0.19", "end", 0.20, 4.0), tune("f2-0.17", "except-0.15", 0.29, 8, 0.7), one("taps82", "except+0.85", 0.62, 0.60, 0.03), one("taps82b", "k2-0.55", 0.62, 0.58, 0.03),
]
SOUND = dict(drone=[("0", 0.10), ("a2", 0.0), ("stove1-1.3", 0.06), ("stove1", 0.34), ("b2", 0.0), ("b3-0.1", 0.12), ("side", 0.30), ("rained", 0.0), ("tapping", 0.16), ("k1", 0.34), ("c3+0.4", 0.05), ("bubble", 0.0),
                    ("d2", 0.04), ("newone", 0.26), ("m2", 0.44), ("e1", 0.34), ("lit", 0.06), ("e2+0.5", 0.0), ("except", 0.10), ("k2", 0.32), ("end", 0.12)],
             booms=[("stove1-0.35", 0.26), ("k1-0.22", 0.18), ("newone-0.15", 0.26), ("m2-0.33", 0.36), ("except-0.18", 0.24)], heart=[("ear+0.2", "k1"), ("m2-0.3", "other")], sting=[])
EP = dict(
    slug="cups", look="mlyn", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="Don't turn over the green cup.", pre=0.45, post=0.40, marks={"dont": "Don't", "greencup": "green"}),
        dict(id="a2", text="When I started this job, they were all upside down.", post=0.60, marks={"started": "started", "allup": "all"}),
        dict(id="b1", text="I clean for the man at the old mill. ... He only has two rules.", post=0.40, marks={"clean": "clean", "mill": "mill", "rules": "rules"}),
        dict(id="m1", voice="mill", text="Never turn over a cup. ... And never light the stove.", post=0.55, marks={"never1": "Never", "stove1": "stove"}),
        dict(id="b2", text="He's nice. ... He even asked me my favorite color. ... Green.", post=0.55, marks={"nice": "nice", "color": "color", "mygreen": "Green"}),
        dict(id="b3", text="But his coat is always dripping. ... Just the one side. ... And it hasn't rained in weeks.", post=0.65, marks={"drips": "dripping", "side": "side", "rained": "rained"}),
        dict(id="c1", text="Last Friday, one of the cups was tapping.", post=0.75, marks={"friday": "Friday", "tapping": "tapping"}),
        dict(id="c2", text="So I put my ear on it.", post=0.65, marks={"ear": "ear"}),
        dict(id="k1", voice="cupboy", text="Is it morning yet?", post=1.00, marks={"morning1": "morning"}),
        dict(id="c3", text="I turned it over.", post=0.55, marks={"turned": "turned"}),
        dict(id="c4", text="Out came a bubble. ... It went out the window, across the pond, ... and straight to Mrs. Hale's house.", post=0.55, marks={"bubble": "bubble", "window": "window", "across": "across", "straight": "straight", "hale": "Hale's"}),
        dict(id="c5", text="Her son went swimming in nineteen eighty-one. ... She still leaves the light on.", post=1.00, marks={"son": "son", "still": "still", "lighton": "light"}),
        dict(id="d1", gain=1.55, text="That's who's in the cups.", post=0.70, marks={"who": "who's"}),
        dict(id="d2", text="And at the end of the shelf, there was a new one. ... Right side up. ... Green.", post=0.60, marks={"endshelf": "end", "newone": "new", "rightup": "Right", "green3": "Green"}),
        dict(id="m2", voice="mill", text="Do you like it?", post=0.80, marks={"like": "like"}),
        dict(id="e1", text="And then I remembered the other rule. ... So I lit the stove.", post=0.70, marks={"other": "other", "lit": "lit"}),
        dict(id="e2", text="His coat stopped dripping. ... And he got smaller. ... And smaller.", post=0.55, marks={"stopped": "stopped", "smaller1": "smaller", "smaller2": "smaller@2"}),
        dict(id="e3", text="So I did what you do with a spider.", post=0.95, marks={"spider": "spider"}),
        dict(id="f1", text="That night, I turned over all the others.", post=1.70, marks={"thatnight": "night", "others": "others"}),
        dict(id="f2", text="Now every cup in that kitchen is right side up. ... Except one.", post=0.85, marks={"every": "every", "except": "Except"}),
        dict(id="k2", voice="cupboy2", text="Is it morning yet?", post=0.10, marks={"morning2": "morning"}),
        dict(id="tip", hold=1.2),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

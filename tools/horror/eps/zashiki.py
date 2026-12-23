"""Nightmare Minutes EP23, told: One Child Too Many (zashiki-warashi, Iwate, Japan). No blood, nobody is hurt on screen.
Folklore: an old house in the north of Japan may keep a child of its own. While it stays and is happy the family is lucky;
when it is seen walking out of the door, the house declines (https://en.wikipedia.org/wiki/Zashiki-warashi).
The motif of a group of playing children who count themselves and are one too many, all faces known, is part of the lore.
The cousins, the photograph and the last line are ours. We never leave the eyes of the one who tells it: until the last picture there are never more than five children to be seen."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

_V = HERE.parents[1] / "assets/horror/zashiki_vo.json"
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


HY, FL, YN_ = 60.0, 0.52, -2.25
# (from, until, name of the shot, light)
SHOTS = (("0", "a2-0.35", "hook", "in"), ("a2-0.35", "cousins-0.45", "snow", "dusk"), ("cousins-0.45", "tag-0.75", "hearth", "in"), ("tag-0.75", "a3-0.30", "tag", "moon"), ("a3-0.30", "n1-0.30", "tray", "in"),
         ("n1-0.30", "g2-0.45", "count", "in"), ("g2-0.45", "a4-0.45", "six", "in"), ("a4-0.45", "but-0.20", "row", "in"), ("but-0.20", "g3-0.35", "shadows", "in"), ("g3-0.35", "k1-0.20", "which", "in"),
         ("k1-0.20", "a5-0.45", "notme", "in"), ("a5-0.45", "old-0.30", "smile", "in"), ("old-0.30", "stays-0.55", "ball", "moon"), ("stays-0.55", "a6-0.35", "lucky", "store"), ("a6-0.35", "g4-0.45", "walks", "night"),
         ("g4-0.45", "a7-0.25", "hush", "in"), ("a7-0.25", "a8-0.40", "cakes", "in"), ("a8-0.40", "a9-0.40", "line", "day"), ("a9-0.40", "names-0.75", "photo", "lamp"), ("names-0.75", "b1-0.55", "back", "lamp"),
         ("b1-0.55", "b2-0.45", "gap", "lamp"), ("b2-0.45", "b3-0.60", "years", "years"), ("b3-0.60", "end+9", "door", "now"))
# low sky, high sky, strength, mist, moon light, its colour, exposure
LIGHT = {"in": ((0.050, 0.065, 0.095), (0.030, 0.036, 0.050), 0.6, (0.050, 0.060, 0.085), 0.0, (0.62, 0.76, 1.0), 0.35), "moon": ((0.080, 0.120, 0.200), (0.030, 0.050, 0.090), 0.8, (0.055, 0.080, 0.130), 0.0, (0.62, 0.76, 1.0), 0.45),
         "store": ((0.050, 0.055, 0.075), (0.020, 0.024, 0.036), 0.4, (0.040, 0.040, 0.050), 0.0, (0.62, 0.76, 1.0), 0.35), "lamp": ((0.040, 0.044, 0.055), (0.016, 0.018, 0.024), 0.4, (0.030, 0.030, 0.036), 0.0, (0.62, 0.76, 1.0), 0.35),
         "dusk": ((0.215, 0.265, 0.370), (0.055, 0.085, 0.165), 1.0, (0.180, 0.225, 0.325), 0.35, (0.70, 0.82, 1.0), 0.35), "night": ((0.075, 0.110, 0.185), (0.016, 0.028, 0.062), 1.0, (0.060, 0.090, 0.155), 0.55, (0.62, 0.76, 1.0), 0.55),
         "day": ((0.620, 0.690, 0.780), (0.260, 0.400, 0.640), 1.0, (0.560, 0.640, 0.740), 2.6, (1.0, 0.92, 0.80), -0.25), "now": ((0.085, 0.120, 0.190), (0.018, 0.030, 0.064), 1.0, (0.066, 0.096, 0.158), 0.45, (0.62, 0.76, 1.0), 0.55)}
LIGHT["years"] = LIGHT["day"]
WARM, COLD, FIRE = (1.0, 0.78, 0.54), (0.60, 0.78, 1.0), (1.0, 0.52, 0.20)
# where they stand when they are counted (x, y): the tallest is first, we are the sixth, at the near end
ROW = ((1.20, -1.02), (0.68, -1.00), (0.20, -1.05), (-0.25, -1.00), (-0.67, -1.03))
ME = (-0.95, -1.00)
# in the snow, in front of the door: a place is left between the third and the fourth
LINE = ((-1.20, HY - 2.60), (-0.74, HY - 2.58), (-0.33, HY - 2.66), (0.36, HY - 2.64), (0.79, HY - 2.56))


def shot(T, t):
    return next(((n, T(a), T(b), k) for a, b, n, k in SHOTS if T(a) <= t < T(b)))


def build(st):
    import bpy
    import birch as BI
    import iwate as J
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
    m = st.m = J.mats()
    st.room, st.house, st.yard = J.Room(m, sc, random.Random(3)), J.House(m, sc, random.Random(4)), J.Yard(m, random.Random(6))
    st.kids, st.me = J.cousins(m), J.sixth(m)
    st.gr = J.Granny(m, sc)
    st.gp, st.box = J.grandpa(m), J.Camera_(m)
    st.lamp = J.U.Light(sc)
    st.tray, st.ball, st.photo = J.Tray(m), J.temari(m), J.Photo(m)
    st.bales = J.bales(m, (-30.0, 0.0))
    J.V.box("s_floor", (-29.0, 0, -0.04), (8, 7, 0.08), m["smokex"], 0.0), J.V.box("s_wall", (-31.4, 0, 1.5), (0.06, 7, 3.2), m["clay"], 0.0), J.V.box("s_ceil", (-29.0, 0, 2.95), (8, 7, 0.08), m["dark"], 0.0)
    J.V.box("s_beam", (-31.30, 0, 2.05), (0.14, 7, 0.14), m["smokey"], 0.005)
    for k in range(6):
        J.V.box("s_post", (-31.33, -2.2 + 0.88 * k, 1.5), (0.12, 0.12, 3.2), m["smoke"], 0.005)
    st.mine = [J.E.myhand(f"mine{k}", m, m["kid"], m["nail"], m["red"], s, size=0.70) for k, s in enumerate((-1, 1))]
    st.halo = [J.HU.halo("z_lh", (1.0, 0.66, 0.32)), J.HU.halo("z_lh2", (0.80, 0.92, 1.0))]
    fl, _ = J.V.emit("z_flake", (0.84, 0.90, 1.0), 0.50)
    st.flakek = _
    st.flakes = J.E.Specks("z_flakes", 1300, fl, 0.0075, 5, 0.9)
    st.flakes.o.visible_shadow = False
    st.area = [_lamp(sc, f"fill{k}", "AREA") for k in range(4)]
    st.pt = [_lamp(sc, f"point{k}", "POINT") for k in range(2)]
    st.shades = [o for o in J.fam(st.me.root) + [x for a in st.me.arms for q in a for x in J.fam(q)] + [x for h in st.me.hands for x in J.fam(h.root)] if o.type != "EMPTY"]
    for q in bpy.data.materials:                                # the mist in the materials is not a lamp
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 24
    far = lambda o: (o.matrix_world.translation if o.type != "MESH" or o.parent else (o.matrix_world @ V3_(o.bound_box[0]) + o.matrix_world @ V3_(o.bound_box[6])) / 2)    # noqa: E731
    from mathutils import Vector as V3_
    bpy.context.view_layer.update()
    st.inn = [o for o in bpy.data.objects if o.name.startswith(("j_", "s_"))]                          # the room and the store
    st.out = [o for o in bpy.data.objects if o.name.startswith(("yd_", "jizo", "n_")) or (o.name.startswith("h_") and far(o).y > 40)]      # the house and the yard
    st.said, st.not_ = BI.words("zashiki", ("g1", "g2", "g3", "g4")), BI.words("zashiki", ("k1",))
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
    import iwate as J
    import numpy as np
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    w, t0, t1, lk = shot(T, t)
    cam = f["cam"].translation
    lo, hi, k, mi, se, scol, ex = LIGHT[lk]
    st.sky(lo, hi, k), BI.mist(mi)
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = se, scol, 0.05
    st.sun.matrix_world = V3((0.46, 0.50, -0.55)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    for a in st.area + st.pt:
        a.data.energy = 0
    K, me, gr = st.kids, st.me, st.gr
    ins = lk in ("in", "moon", "store", "lamp")
    for a, on in ((st.inn, ins), (st.out, not ins)):
        for o in a:
            o.hide_render = o.hide_viewport = not on
    for c in (*K, me):
        c.hide(), c.kneel(False), c.boot(False)
    for o in st.shades:
        o.visible_camera = True
    gr.hide(), st.gp.hide(), st.box.set(), st.lamp.set(), st.tray.set(), st.photo.set(), st.yard.set(0)
    st.ball.matrix_world = J.FAR
    for h in st.mine:
        h.root.matrix_world = J.FAR
    for g in st.halo:
        g((0, 0, -400), cam, 1, 0)
    blink = lambda *ks: min([1.0] + [abs(t - T(a)) / 0.09 for a in ks])    # noqa: E731
    br = 0.008 * S(1.5 * t)
    said, no = BI.talk(st.said, t), BI.talk(st.not_, t)
    room, house = dict(fire=1.0, blue=1.0), dict(win=1.0)

    def kid(i, x, y, yaw=0.0, z=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=None, step=None, curl=0.35, sway=(0.0, 0.0), **kw):
        """yaw 0: looks to -Y; PI: to the door."""
        c = me if i == 5 else K[i]
        M = tr((x, y, z)) @ rot(yaw, 4, "Z")
        c.stand(M, nod=nod + br * (1 + 0.2 * i), head=turn, tilt=tilt, hands=(None, None) if hands is None else hands(M, c.k), step=step, curl=curl, sway=sway, stride=kw.get("stride", 0.62))
        c.face(kw.get("yawe", 0), kw.get("pitch", 0), kw.get("lids", 1.0) * blink(*kw.get("blinks", ())), kw.get("mouth", 0.25), kw.get("jaw", 0.0))
        return M

    def kneel(i, x, y, yaw, **kw):
        c = me if i == 5 else K[i]
        c.kneel(True)
        return kid(i, x, y, yaw, z=-0.560 * c.k, **kw)

    def grip2(M, p, d, n, k=1.0):
        R3 = M.to_3x3()
        return J.B.grip(M @ (V3(p) * k), R3 @ V3(d), R3 @ V3(n))

    def granny(x, y, yaw=0.0, z=0.0, hands=(None, None), **kw):
        M = tr((x, y, z)) @ rot(yaw, 4, "Z")
        ph = kw.pop("ph", None)
        feet = ((-0.070, 0, 0), (0.070, 0, 0)) if ph is None else tuple((s * 0.070, -0.10 * S(ph + q), 0.035 * max(0.0, C(ph + q))) for s, q in ((-1, 0.0), (1, PI)))
        gr.pose(M, st=0.0 if ph is None else 0.75 * abs(S(ph)), feet=feet, hands=hands(M) if callable(hands) else hands, nod=kw.pop("nod", 0.0) + br, t=t, **kw)
        return M

    def lamp(p, on=1.0, sw=0.03):
        st.lamp.set(tr(p), on, t, (sw * S(1.7 * t), sw * S(1.3 * t + 1)))
        at = V3(p) - V3((0, 0, 0.16))
        st.halo[0](at + (cam - at).normalized() * 0.13, cam, 0.42, 0.24 * on)

    def carry(z=0.90, y=-0.345):
        """Both hands under the ends of the tray."""
        def h(M):
            st.tray.set(M @ tr((0, y, z + 0.012)))
            return [J.B.grip(M @ V3((s * 0.262, y + 0.035, z - 0.030)), M.to_3x3() @ V3((-s * 0.55, -0.80, 0.05)), M.to_3x3() @ V3((0, 0, 1))) for s in (-1, 1)]
        return h

    def point(M, at, side=1, up=0.0):
        """One finger toward a place."""
        sh = M @ V3((side * 0.146 * gr.K, 0, 1.25 * gr.K))
        d = (V3(at) - sh).normalized()
        g = J.B.grip(sh + d * 0.42 + V3((0, 0, up)), d, M.to_3x3() @ V3((0, 0, -1)))
        gr.g.hands[(side + 1) // 2].set((0.02, 0.92, 0.95, 0.95), 0.8)
        return g

    for h in gr.g.hands:
        h.set((0.24, 0.28, 0.30, 0.34), 0.2)
    TBL = V3((-0.95, -1.62, 0))
    DL = V3((0, 0, 1))
    if w in ("hook", "six"):                                    # she bends down to the last one in the row, the lantern in her left hand
        hk = w == "hook"
        x, y = (0.08, -0.20) if hk else (-0.80, -0.30)
        yaw = math.atan2(cam.x - x, y - cam.y)
        if hk:                                                  # along the row, then at us
            q = lerp(t, (0.0, -0.75), (T("five"), -0.45), (T("five+0.6"), 0.50), (T("grandma+0.2"), 0.62), (T("six0-0.05"), 0.0))
            at = V3((cam.x - 1.1 * q, cam.y + 0.5 * abs(q), cam.z - 0.10 - 0.16 * abs(q)))
            up = ease(t, T("six0-0.45"), T("six0"))
        else:
            q = lerp(t, (t0, 0.55), (T("g2-0.12"), 0.0))
            at, up = V3((cam.x - 0.9 * q, cam.y + 0.35 * q, cam.z - 0.16)), ease(t, T("g2-0.30"), T("g2+0.10"))
        gz = lambda M: [point(M, at, -1, -0.05 * (1 - up)), J.B.grip(M @ V3((0.235, -0.215, 1.045)), M.to_3x3() @ V3((-0.1, -1, 0.05)), M.to_3x3() @ V3((0, 0, -1)))]    # noqa: E731
        lean = 0.10 + 0.06 * up
        M = tr((x, y, 0)) @ rot(yaw, 4, "Z") @ rot(lean, 4, "X")
        gr.pose(M, hands=gz(M), nod=0.10 - 0.03 * up + br, turn=0.55 * q * (1.0 if hk else 0.8), tilt=0.10 * up * (1 if not hk else 0.5), look=(0.16 * q, 0.02 - 0.10 * abs(q)), lids=0.06 - 0.06 * up, smile=0.30 * (1 - up), jaw=said, t=t)
        lamp(M @ V3((0.235, -0.295, 1.012)))
        gr.g.hands[1].set((0.86, 0.90, 0.92, 0.90), 0.7)
        for i, (kx, ky) in enumerate(((0.335, -0.74), (-0.300, -0.80)) if hk else ((-0.42, -0.86),)):
            kid((3, 4)[i] if hk else 4, kx, ky, PI + (0.10 if kx < 0 else -0.05), turn=(-0.30 if hk else 0.75 * ease(t, T("g2+0.2"), T("g2+0.7"))) * (1 if kx < 0 else -1) * (1 if not hk else ease(t, T("six0"), T("six0+0.5")) * -1), nod=-0.12, blinks=("g2+0.9",))
        fill(st, 0, (cam.x + 0.2, cam.y - 0.5, 0.75), (x, y, 1.15), 0.35, 5.5, WARM), fill(st, 1, (2.2, 0.8, 1.9), (0, 0, 1.0), 0.8, 14, COLD)
        room.update(fire=1.0, blue=1.4)
    elif w == "snow":
        house.update(win=1.1)
        fill(st, 0, (-6.0, HY - 13.0, 5.5), (-1.3, HY - 8.6, 0.8), 2.5, 120, COLD)
    elif w == "hearth":
        hx, hy = J.HXY
        P = ((-2.34, 0.98), (-1.70, 1.44), (-1.02, 1.32), (-2.38, 0.22), (-0.60, 0.72))
        up = t >= T("house-0.45")
        for i, (x, y) in enumerate(P):
            yaw = math.atan2(hx - x, y - hy)
            rub = 0.030 * S(7 * t + i * 1.7) * (1 if i in (0, 2) else 0.2)
            kneel(i, x, y, yaw, nod=0.10 - (0.30 if up else 0.0) * (i in (2, 4)), turn=0.35 * S(0.9 * t + i * 2.1), tilt=0.05 * S(1.1 * t + i), mouth=0.45 + 0.2 * S(i), blinks=(f"cousins+{0.3 + 0.35 * i:.2f}",), pitch=8,
                  hands=lambda M, k, rub=rub: [grip2(M, (s * 0.075, -0.385 + rub * s, 1.075 + 0.02 * s), (-s * 0.25, -1, 0.25), (0, -0.35, -1), k) for s in (-1, 1)])
        fill(st, 0, (0.8, -1.9, 2.2), (-1.4, 0.8, 0.8), 0.9, 26 if not up else 40, WARM), fill(st, 1, (2.4, 0.6, 1.4), (-1.0, 0.8, 0.8), 0.8, 26, COLD), fill(st, 3, (hx, hy, 0.36), (hx - 0.1, hy + 0.9, 0.95), 0.4, 6.5, FIRE)
        if up:
            fill(st, 2, (-1.45, 0.4, 1.30), (-1.2, 0.6, 2.8), 0.5, 20, FIRE)
        room.update(fire=1.6, blue=1.8)
    elif w == "tag":
        u = t - t0
        run = lambda a, b, v, s0: a + (b - a) * min(1.0, max(0.0, (u - s0) * v / max(1e-6, abs(b - a))))    # noqa: E731
        x4 = cam.x + lerp(t, (t0, 1.30), (T("tag+0.1"), 0.92), (t1, 0.66))
        wh = lambda ph: (lambda M, k: [grip2(M, (s * 0.255, -0.10 + 0.10 * S(ph) * s, 1.30 + 0.07 * C(ph + s)), (s * 0.55, -0.1, 0.9), (0, -1, 0), k) for s in (-1, 1)])    # noqa: E731
        kid(4, x4, cam.y + 0.04 + 0.05 * S(5 * t), PI / 2 - 0.05, step=1.9 * u, hands=wh(9 * t), turn=lerp(t, (T("tag-0.1"), 0.0), (T("tag+0.35"), -0.95)), mouth=1.0, jaw=0.45, nod=-0.04, tilt=0.06 * S(9 * t))
        kid(2, run(0.2, 2.2, 1.7, 0.0), 0.05, PI / 2, step=1.7 * u, hands=wh(8 * t + 1), mouth=0.9, jaw=0.4, turn=-0.5)
        kid(1, run(2.0, -0.7, 1.5, 0.35), 1.15, -PI / 2, step=1.5 * max(0, u - 0.35), hands=wh(8.6 * t + 2), mouth=0.9, jaw=0.4, turn=0.55)
        kid(0, run(-0.2, 1.9, 1.35, 0.9), 1.72, PI / 2, step=1.35 * max(0, u - 0.9), hands=wh(7.7 * t), mouth=0.8, jaw=0.3, turn=-0.6)
        R3 = f["cam"].to_3x3()
        rc = ease(t, T("tag-0.15"), T("dark-0.05"))
        for k, s in enumerate((-1, 1)):
            p = f["cam"] @ V3((s * (0.150 - 0.035 * rc), -0.165 + 0.025 * rc + 0.022 * S(9 * t + 2 * k), -0.250 - 0.110 * rc - 0.05 * S(9 * t + PI * k) * (1 - rc)))
            st.mine[k].set((0.16, 0.12, 0.14, 0.20), 0.05), st.mine[k].place(J.B.grip(p, R3 @ V3((-s * 0.12, 0.10, -1)), R3 @ V3((-s * 0.18, -1, -0.10))))
        fill(st, 0, (2.55, -0.9, 1.5), (0.0, -0.4, 0.7), 1.2, 60, (0.50, 0.68, 1.0)), fill(st, 1, (2.55, 1.2, 1.5), (-0.5, 1.0, 0.7), 1.2, 44, (0.50, 0.68, 1.0)), fill(st, 2, (cam.x - 0.4, cam.y - 0.7, 1.9), (cam.x + 1.0, cam.y, 0.8), 0.6, 13, COLD)
        room.update(fire=0.9, blue=1.5)
    elif w == "tray":
        s_ = ease(t, t0 + 0.05, t0 + 0.75)
        y = lerp(t, (t0 + 0.35, 2.95), (T("tray+0.45"), 1.30))
        ph = (2.95 - y) / 0.30 * PI
        go = t0 + 0.35 < t < T("tray+0.45")
        q = lerp(t, (T("counted-0.15"), 0.0), (T("counted+0.25"), 0.42), (T("counted+1.25"), -0.50))
        granny(0.0, y, 0.0, hands=carry(), ph=ph if go else None, nod=0.02 + 0.10 * ease(t, T("tray"), T("counted")), turn=q, look=(0.22 * q, -0.10), smile=0.55, lids=0.08)
        for i, (kx, ky) in enumerate(ROW):
            hp = 0.05 * abs(S(7.5 * (t - t0))) * (i in (2, 4)) * (1 - ease(t, T("counted-0.4"), T("counted")))
            kid(i, kx, ky + 0.12, PI, z=hp, turn=0.10 * S(i * 2.0) + 0.10 * S(1.2 * t + i), tilt=0.05 * S(i + t), nod=-0.10)
        fill(st, 0, (-0.5, -0.1, 1.9), (0, 1.4, 1.1), 0.5, 40, WARM), fill(st, 1, (2.4, -0.4, 1.5), (0.0, -0.9, 0.8), 0.8, 34, COLD), fill(st, 2, (-1.4, -1.6, 1.7), (0.0, -0.8, 0.8), 0.5, 9, COLD), fill(st, 3, (-1.4, 0.5, 0.35), (0.0, -0.8, 0.9), 0.4, 10, FIRE)
        room.update(door=s_, hall=1.3 * s_, fire=1.1, blue=1.8)
    elif w == "count":
        n = sum(t >= T(a) - 0.16 for a in ("n2", "n3", "n4", "n5"))
        a = T(f"n{n + 1}") - 0.16
        u = t - a
        act = dict(turn=0.0)
        if n == 0:
            act = dict(nod=-0.06 - 0.05 * ease(u, 0.0, 0.3), mouth=0.55)
        elif n == 1:
            act = dict(tilt=0.16 * ease(u, 0.05, 0.4), mouth=0.7, nod=-0.05)
        elif n == 2:
            act = dict(mouth=0.9, jaw=0.35 * ease(u, 0.1, 0.35), nod=-0.08, tilt=-0.10 * ease(u, 0.1, 0.4))
        elif n == 3:
            act = dict(mouth=0.8, nod=-0.08, hands=lambda M, k: [grip2(M, (-0.215, -0.17, 1.375), (0.25 * S(13 * u), -0.05, 1), (0, -1, 0), k), None], curl=0.08)
        else:
            act = dict(mouth=0.35, nod=-0.16, pitch=6, tilt=0.06, hands=lambda M, k: [grip2(M, (s * 0.035, -0.215, 1.02), (-s * 0.55, -0.15, 0.75), (-s * 0.5, 0.6, 0.0), k) for s in (-1, 1)])
        for i, (kx, ky) in enumerate(ROW):
            kid(i, kx, ky, PI, **(act if i == n else dict(turn=0.22 * (1 if i < n else -1), nod=-0.03)))
        x, y = ROW[n]
        c = V3((x, y + 0.10, 0.70 + 0.62 * K[n].k))
        fill(st, 0, (x - 0.42, y + 0.95, c.z + 0.42), c, 0.28, 7.5, WARM), fill(st, 1, (2.3, y + 0.5, 1.6), c, 0.8, 15, COLD), fill(st, 2, (x + 0.1, YN_ + 0.35, 1.9), c, 0.4, 4, FIRE)
        room.update(fire=1.0, blue=1.6)
    elif w == "row":                                            # we look along the row; one after another they turn to us
        for i in range(5):
            kx = -0.44 + 0.42 * (4 - i) + 0.05 * (i == 0)
            ky = -0.98 - 0.10 * (4 - i)
            to = math.atan2(kx - cam.x, cam.y - ky)
            a = t0 + 0.35 + 0.42 * (4 - i)
            q = ease(t, a, a + 0.40)
            kid(i, kx, ky, PI, turn=0.86 * to * q, nod=-0.03 + 0.05 * q * (i in (0, 1)), tilt=0.07 * q * (-1) ** i, mouth=0.25 + 0.45 * q, yawe=14 * q, blinks=(f"stranger+{0.55 + 0.42 * (4 - i):.2f}",))
        fill(st, 0, (-0.30, 0.45, 1.75), (0.3, -1.1, 0.95), 0.4, 20, WARM), fill(st, 1, (2.45, -0.2, 1.4), (0.3, -1.1, 0.9), 0.8, 20, COLD)
        room.update(fire=1.0, blue=1.6)
    elif w == "shadows":                                        # five of them, and six shadows
        X = (-0.94, -0.55, -0.12, 0.77, 1.26)
        a = T("many-0.05")
        q = ease(t, a, a + 0.35)
        for i in range(5):
            kid(i, X[4 - i], 0.86 + 0.03 * S(i * 2), PI, nod=-0.05, turn=0.05 * S(i * 1.7) + (0.35 if X[4 - i] < 0.16 else -0.35) * -1 * ease(t, T("one-0.1"), T("one+0.4")) * 0.8, tilt=0.02 * S(1.1 * t + i))
        kid(5, 0.32, 0.86, PI, nod=-0.05, tilt=0.10 * q, turn=0.0, curl=0.05 if q > 0 else 0.3, hands=lambda M, k: [grip2(M, (-0.075 - 0.215 * q, -0.02 - 0.05 * q, 0.80 + 0.64 * q), (0.42 * q * S(9 * (t - a)) - 0.10, 0, -1 + 2 * q) if abs(q - 0.5) > 0.01 else (-0.6, 0, 0.02), (0, -1, 0), k), None])
        for o in st.shades:
            o.visible_camera = False
        st.pt[0].data.energy, st.pt[0].data.color, st.pt[0].data.shadow_soft_size = 120 * (1 + 0.04 * S(17 * t)), (1.0, 0.70, 0.38), 0.035
        st.pt[0].matrix_world = tr((0.25, -1.16, 0.17))
        fill(st, 1, (2.2, -0.2, 1.9), (0, 0.9, 0.8), 0.8, 5, COLD)
        room.update(fire=0.35, blue=0.9)
    elif w in ("which", "smile", "hush"):
        x, y = -0.45, -0.22
        yaw = math.atan2(cam.x - x, y - cam.y)
        sm = {"which": 0.0, "smile": 0.95 * ease(t, t0 + 0.15, T("smiled+0.5")), "hush": 0.55}[w]
        ln = {"which": 0.16 + 0.05 * ease(t, t0, t1), "smile": 0.10, "hush": 0.17}[w]
        M = tr((x, y, 0)) @ rot(yaw, 4, "Z") @ rot(ln, 4, "X")
        R3 = M.to_3x3()
        hl = J.B.grip(M @ V3((0.245, -0.215, 1.045)), R3 @ V3((-0.1, -1, 0.05)), R3 @ V3((0, 0, -1)))
        hr = None
        if w == "hush":
            q = ease(t, T("never-0.25"), T("never+0.20"))
            hr = J.B.grip(M @ V3((-0.055 + 0.040 * q, -0.190 - 0.040 * q, 0.92 + 0.225 * q)), R3 @ V3((0.10, 0.10, 1)), R3 @ V3((0.55, 0.85, 0)))
            gr.g.hands[0].set((0.03, 0.94, 0.96, 0.96), 0.75)
        lk_ = lerp(t, (t0, 0.0), (T("smiled+0.6"), 0.0), (T("smiled+1.3"), 1.0)) if w == "smile" else 0.0
        q3 = 0.40 * S(1.9 * (t - T("which"))) * (1 - ease(t, T("extra-0.3"), T("extra+0.1"))) if w == "which" else 0.0
        gr.pose(M, hands=[hr, hl], nod=0.10 + br - 0.34 * lk_, turn=q3 + 0.30 * lk_, tilt=(0.13 * ease(t, T("extra"), T("extra+0.5")) if w == "which" else 0.0) + 0.04 * S(0.8 * t), look=(0.30 * q3 + 0.10 * lk_, 0.02 + 0.10 * lk_), lids=0.0 if w == "which" else 0.10, smile=sm, jaw=said * (0.8 if w == "hush" else 1.0), t=t)
        gr.g.hands[1].set((0.86, 0.90, 0.92, 0.90), 0.7)
        lamp(M @ V3((0.245, -0.295, 1.012)), 1.0 if w != "which" else 0.85)
        fill(st, 0, (cam.x - 0.1, cam.y + 0.05, 0.55), (x, y, 1.2), 0.3, 2.6 if w == "which" else 3.6, FIRE if w == "which" else WARM), fill(st, 1, (2.2, 0.8, 1.9), (x, y, 1.2), 0.8, 18, COLD)
        room.update(fire=0.8, blue=1.4)
    elif w == "notme":
        a = T("k1+0.95")
        q = ease(t, a, a + 0.25)
        X = ((0.52, -1.34), (0.05, -1.36), (-0.44, -1.32), (0.29, -0.90), (-0.17, -0.88))
        for i in range(5):
            sh = S(11.5 * (t - t0) + 1.3 * i) * (1 - q) * (0.24 if i != 3 else 0.10)
            lift = 1 - ease(t, a - 0.1, a + 0.3)
            pal = (lambda M, k: [grip2(M, (s * 0.265, -0.165, 1.02), (s * 0.75, -0.55, 0.25), (0, -0.25, 1), k) for s in (-1, 1)]) if i in (0, 2) else (lambda M, k: [None, grip2(M, (0.085, -0.225, 1.02), (0.12 * S(12 * t), -0.10, 1), (0, -1, 0), k)] if i == 1 else [grip2(M, (0.0, -0.20, 1.045), (0.35, -0.35, 0.8), (0.3, 0.8, 0.2), k), None]) if i in (1, 3) else None
            kid(i, *X[i], PI, turn=sh, nod=-0.05 * q, tilt=0.05 * S(i * 2), hands=pal if lift > 0.02 else None, curl=0.12, mouth=0.15 if i != 3 else 0.3, jaw=(no if i == 3 else 0.0), yawe=-30 * sh)
        fill(st, 0, (-0.7, 0.5, 1.9), (0, -1.0, 0.9), 0.4, 20, WARM), fill(st, 1, (2.45, -0.1, 1.4), (0.0, -1.0, 0.9), 0.8, 18, COLD)
        room.update(fire=1.0, blue=1.6)
    elif w == "ball":
        u = ease(t, t0 + 0.10, T("keeps+0.75"))
        u = 1 - (1 - min(1.0, max(0.0, (t - t0 - 0.05) / (T("keeps+0.70") - t0 - 0.05)))) ** 1.7
        y = 2.95 + (-0.30 - 2.95) * u
        x = 0.24 - 0.22 * u + 0.05 * S(5 * u)
        q = ease(t, T("keeps+0.20"), T("keeps+0.72"))
        lift = 0.10 * ease(t, T("keeps+0.9"), T("keeps+1.6"))
        st.ball.matrix_world = tr((x, y, 0.066 + lift)) @ rot((2.95 - y) / 0.063, 4, "X") @ rot(0.5, 4, "Y")
        for k, s in enumerate((-1, 1)):
            p = V3((0.02 + s * (0.150 - 0.036 * q), -0.62 + 0.20 * q, 0.075 + 0.025 * (1 - q) + lift))
            st.mine[k].set((0.30, 0.30, 0.32, 0.36), 0.30), st.mine[k].place(J.B.grip(p, V3((-s * 0.10, 1, -0.10)), V3((-s, -0.05, -0.25))))
        fill(st, 0, (2.55, 0.2, 1.5), (0.0, 0.4, 0.1), 1.2, 78, (0.50, 0.68, 1.0)), fill(st, 1, (-1.3, -0.4, 0.7), (0.0, -0.2, 0.1), 0.4, 13, FIRE)
        room.update(door=0.62, hall=0.0, fire=0.9, blue=1.7)
    elif w == "lucky":
        st.ball.matrix_world = tr((-29.86, 0.0, 1.500)) @ rot(0.4, 4, "X")
        up = lambda s0: 0.5 + 0.5 * S(7.2 * (t - t0) + s0)    # noqa: E731
        ban = lambda q: (lambda M, k: [grip2(M, (s * 0.250, -0.05, 1.42 + 0.16 * q), (s * 0.18, -0.05, 1), (0, -1, 0), k) for s in (-1, 1)])    # noqa: E731
        kid(2, -28.90, -0.62, PI / 2 + 0.16, z=0.05 * up(0), hands=ban(up(0)), mouth=1.0, jaw=0.45, curl=0.1), kid(3, -28.86, 0.60, PI / 2 - 0.16, z=0.05 * up(1.4), hands=ban(up(1.4)), mouth=1.0, jaw=0.45, curl=0.1)
        fill(st, 0, (-27.2, -1.6, 2.4), (-29.6, 0, 0.9), 0.5, 120, (1.0, 0.72, 0.36)), fill(st, 1, (-28.6, 1.7, 1.6), (-30.0, 0, 0.8), 0.6, 14, (0.62, 0.72, 1.0)), fill(st, 2, (-31.0, 0.0, 2.5), (-30.0, 0, 1.4), 0.5, 16, (1.0, 0.66, 0.28))
    elif w == "walks":
        n = max(0.0, (t - t0 - 0.10) / 0.235)
        st.yard.set(n)
        d = T("dies")
        house.update(door=1.0, win=1.1 * (1 - ease(t, d - 0.12, d - 0.04)), win2=1.1 * (1 - ease(t, d + 0.18, d + 0.26)), glow=1.0 * (1 - ease(t, d - 0.12, d + 0.26)), sag=0.0 if t < d + 0.30 else min(1.0, ((t - d - 0.30) / 1.1) ** 2.2))
        on = 1 - ease(t, d - 0.12, d + 0.22)
        st.pt[0].data.energy, st.pt[0].data.color, st.pt[0].data.shadow_soft_size = 26 * on, (1.0, 0.62, 0.28), 0.10
        st.pt[0].matrix_world = tr((0.30, HY + 0.80, FL + 1.35))
        fill(st, 0, (-3.0, HY - 8.5, 4.0), (0, HY - 4.0, 0.1), 1.5, 60, COLD)
    elif w == "cakes":
        st.gr.hide()
        q = ease(t, T("cut-0.10"), T("cut+0.22"))
        op = ease(t, T("cut+0.20"), T("cut+0.60"))
        tk = ease(t, T("six1-0.30"), T("six1+0.10"))
        out = ease(t, T("six1+0.10"), T("six1+0.70"))
        ang = {0: 32, 1: 330, 3: 210, 4: 150, 2: 88}
        st.tray.set(board=tr((0, 0, 0)), open_=op + 1.2 * out, knife=None)
        kz = 0.085 - 0.058 * q + 0.42 * ease(t, T("cut+0.25"), T("cut+0.62"))
        kn = tr((0.02 + 0.30 * ease(t, T("cut+0.25"), T("cut+0.62")), 0.0, kz)) @ rot(PI / 2 * 0.0, 4, "Z")
        st.tray.set(board=tr((0, 0, 0)), open_=op + 1.0 * out, knife=kn if t < T("cut+0.62") else None)
        for i, an in ang.items():
            a = math.radians(an)
            x, y = 0.72 * C(a), 0.70 * S(a)
            yaw = math.atan2(-x, y)
            e, wa = st.tray.cut[(int(an) // 60) % 6]
            r = 0.200 - 0.050 * tk + 0.050 * out
            p = V3((C(wa) * r, S(wa) * r, 0.105 - 0.030 * tk + 0.03 * out))
            s = 0 if i % 2 else 1
            kneel(i, x, y, yaw, nod=0.42 - 0.20 * out, turn=0.10 * S(i + 2 * t), mouth=0.75, hands=lambda M, k, p=p, s=s, wa=wa, tk=tk: [(J.B.grip(p + V3((C(wa), S(wa), 0.25)) * 0.075, V3((-C(wa), -S(wa), -0.30)), V3((0, 0, -1))) if q_ == s and tk > 0.0 else grip2(M, ((-1, 1)[q_] * 0.090, -0.30, 0.86), (-(-1, 1)[q_] * 0.35, -1, -0.15), (0, 0, -1), k)) for q_ in (0, 1)], curl=0.22)
        p = V3((0.0, -0.215 + 0.055 * tk - 0.05 * out, 0.095 - 0.022 * tk + 0.03 * out))
        st.mine[1].set((0.22, 0.24, 0.26, 0.32), 0.2), st.mine[1].place(J.B.grip(p + V3((0.02, -0.070, 0.02)) - V3((0, 0.16 * (1 - tk), 0)), V3((-0.08, 1, -0.22)), V3((0, 0, -1))))
        fill(st, 0, (-0.7, 0.2, 1.7), (0, 0, 0.1), 0.35, 13, WARM), fill(st, 1, (1.6, -0.6, 1.7), (0, 0, 0.2), 0.8, 12, COLD)
        room.update(fire=0.9, blue=1.4)
    elif w in ("line", "years"):
        gd = lambda x, y: float(J.ground(x, y))    # noqa: E731
        if w == "line":
            by = HY - 6.10
            st.box.set(tr((0.02, by, gd(0.02, by) - 0.02)))
            fl = max(0.0, 1 - abs(t - T("picture-0.02") - 0.05) / 0.05) if t < T("picture+0.03") else math.exp(-(t - T("picture+0.03")) / 0.16)
            gy = by - 0.66
            M = tr((0.02, gy, gd(0.02, gy))) @ rot(PI, 4, "Z")
            pn = V3((0.72, by - 0.42, gd(0, by) + 1.72))
            st.box.set(tr((0.02, by, gd(0.02, by) - 0.02)), pan=tr(pn), flash=0.5 + 0.9 * fl if fl > 0.03 else 0.0)
            st.m["flashk"].inputs["Emission Strength"].default_value = 60 * fl
            st.gp.pose(M, lean=0.62, drop=0.12, feet=((-0.09, 0.10, 0, 0), (0.09, -0.10, 0, 0)), hands=(J.U.fist(pn - V3((0, 0, 0.05)), (0, 0, 1), (-0.5, 1, 0), 1), None))
            st.gp.hands[0].set((0.95, 0.95, 0.95, 0.95), 0.6)
            st.pt[0].data.energy, st.pt[0].data.color, st.pt[0].data.shadow_soft_size = 900 * fl, (1.0, 0.97, 0.90), 0.10
            st.pt[0].matrix_world = tr(pn + V3((0, 0.12, 0.35)))
            st.sc.view_settings.exposure = ex + 3.2 * fl
        g = [T("grew-0.10") + 0.27 * i for i in (2, 0, 4, 1, 3)] if w == "years" else [99] * 5
        for i, (x, y) in enumerate(LINE):
            j = (0, 2, 4, 3, 1)[i]                              # who stands where: the small ones next to the gap
            if t >= g[i]:
                continue
            K[j].boot(True)
            hh = None
            if i in (2, 3):                                     # each holds a hand that is not there
                s = 1 if i == 2 else -1
                hh = lambda M, k, s=s: [grip2(M, (s * 0.335, -0.03, 0.905), (s * 0.55, -0.10, -0.75), (0, 1, 0), k) if q_ == s else None for q_ in (-1, 1)]    # noqa: E731
            kid(j, x, y, 0.05 * S(i * 2.0), z=gd(x, y) - 0.030, hands=hh, curl=0.50 if hh else 0.35, nod=-0.02, tilt=0.04 * S(i * 3.1), mouth=0.35 if i != 1 else 0.1, step=None)
        if w == "years":                                        # ninety winters: day, night, day, night
            u = t - t0
            ph = 1.15 * max(0.0, u - 0.45)
            late = ease(t, T("standing-0.55"), T("standing+0.10"))
            d = max(0.0, 0.5 + 0.5 * C(2 * PI * ph)) ** 0.8 if ph > 0 else 1.0
            d = d * (1 - late)
            a, b = LIGHT["now"], LIGHT["day"]
            mixf = lambda p, q: tuple(x + (y - x) * d for x, y in zip(p, q))    # noqa: E731
            st.sky(mixf(a[0], b[0]), mixf(a[1], b[1]), 1.0), BI.mist(mixf(a[3], b[3]))
            st.sun.data.energy, st.sun.data.color = 0.45 + 2.15 * d, mixf(a[5], b[5])
            an = 2 * PI * ph
            st.sun.matrix_world = V3((0.46 - 0.50 * S(an), 0.50, -0.55)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            st.sc.view_settings.exposure = a[6] + (b[6] - a[6]) * d
            house.update(win=0.9 * (1 - d), now=t >= T("grew+0.75"), lamp=(1 - d) * (t >= T("grew+0.75")))
        else:
            house.update(win=0.10)
    elif w in ("photo", "back", "gap"):
        cm = f["cam"]
        R3 = cm.to_3x3()
        dz = -0.300
        turn = PI * ease(t, t0 - 0.02, t0 + 0.55) if w == "back" else 0.0
        off = V3((0, -0.004, 0)) if w != "gap" else V3((-0.013, 0.010, 0)) * ease(t, t0, t0 + 1.6)
        near = 0.0 if w != "gap" else 0.150 * ease(t, t0 + 0.05, t0 + 2.0)
        st.photo.set(cm @ tr(V3((0, 0, dz + near)) + off) @ rot(-0.10 + 0.02 * S(1.1 * t), 4, "X") @ rot(0.03 * S(0.9 * t), 4, "Z") @ rot(turn, 4, "Y"))
        for k, s in enumerate((-1, 1)):
            aw = 0.06 * S(min(1.0, turn / PI) * PI) if turn else 0.0
            p = cm @ (V3((s * (0.112 + aw), -0.086 - 0.5 * aw, dz - 0.030 - 0.016 * min(1.0, turn) + near)) + off)
            st.mine[k].set((0.16, 0.18, 0.22, 0.28), 0.0), st.mine[k].place(J.B.grip(p, R3 @ V3((-s * 0.52, 0.85, 0.02)), R3 @ V3((0, 0.02, 1))))
        c = cm @ V3((0, 0, dz))
        fill(st, 0, tuple(cm @ V3((-0.34, 0.26, 0.02))), tuple(c), 0.10, 2.2, (1.0, 0.80, 0.54)), fill(st, 1, tuple(cm @ V3((0.42, 0.10, -0.02))), tuple(c), 0.20, 0.9, (0.62, 0.78, 1.0)), fill(st, 2, (2.2, 0.8, 1.9), (0, 0, 0.6), 0.8, 14, COLD)
        room.update(fire=0.45, blue=1.6)
    elif w == "door":
        sl = ease(t, T("end-1.05"), T("end-0.45"))
        house.update(now=True, lamp=1.0, door=0.92 * (1 - sl), win=0.55 * (1 - ease(t, T("end-0.30"), T("end-0.18"))), glow=0.35)
        hq = ease(t, T("left+0.95"), T("left+1.45"))
        c = kid(5, 0.24, HY + 0.36, math.atan2(cam.x - 0.24, HY + 0.36 - cam.y) * 0.9, z=FL + 0.005, nod=0.02 + 0.05 * hq, tilt=0.16 * ease(t, T("left+0.3"), T("left+0.9")), mouth=0.15 + 0.55 * ease(t, T("left+0.3"), T("left+0.9")), curl=0.35,
                hands=(lambda M, k: [grip2(M, (-0.040 * hq - 0.075 * (1 - hq), -0.205 * hq - 0.10 * (1 - hq), 1.265 * hq + 0.98 * (1 - hq)), (0.10, 0.16, 1), (0.6, 0.8, 0), k), None]) if hq > 0 else None, blinks=("left+0.7",))
        if hq > 0:
            me.hands[0].set((0.04, 0.95, 0.96, 0.96), 0.8)
        fill(st, 0, (-0.15, HY - 1.55, FL + 0.95), (0.24, HY + 0.36, FL + 0.90), 0.35, 16, WARM), fill(st, 1, (1.5, HY - 1.6, FL + 1.9), (0.24, HY + 0.36, FL + 0.8), 0.5, 26, COLD)
    # falling snow
    if lk in ("dusk", "night", "now", "day", "years"):
        r = st.flakes.r
        far = 3.4
        c = cam + f["cam"].to_3x3() @ V3((0, 0, -far))
        b = np.array((3.6, 3.6, 2.8))
        hv = {"dusk": 1.0, "night": 0.55, "now": 0.40, "day": 0.12, "years": 0.35}[lk]
        tt = t * (3.0 if lk == "years" else 1.0)
        q = np.stack([r[:, 0] + 0.045 * tt, r[:, 1] + 0.012 * tt, r[:, 2] - 0.130 * tt], 1) + 0.012 * np.sin(tt * 0.9 + r[:, 3:4] * 20)
        P = ((q - np.array(tuple(c)) / (2 * b)) % 1.0 - 0.5) * 2 * b + np.array(tuple(c))
        dc = np.linalg.norm(P - np.array(tuple(cam)), axis=1)
        gone = (r[:, 3] > hv) | (P[:, 1] > HY - 0.95) | (dc < 0.55)
        P[gone] = (0, -400, 0)
        st.flakes.set(P, t * 0.4)
    else:
        st.flakes.set()
    st.room.set(t, **room)
    if not ins:
        st.house.set(**house)
    else:
        st.house.glow.data.energy = st.house.street.data.energy = 0


def focus(st, f):
    from mathutils import Vector as V3
    T, t = st.T, f["t"]
    w = shot(T, t)[0]
    P = FOCUS.get(w)
    P = P(T, t) if callable(P) else P
    if P is None:
        return 3.0
    if isinstance(P, str):                                      # the photograph moves with the eyes
        return 0.300 if P == "p" else 0.300 - 0.150 * ease(t, T("b1-0.55") + 0.05, T("b1-0.55") + 2.0)
    return max(0.12, (f["cam"].inverted() @ V3(P)).z * -1)


FOCUS = dict(hook=(0.10, -0.25, 1.22), snow=(0.0, HY, 1.8), hearth=(-1.4, 0.9, 0.55), tray=(0.0, 1.35, 1.1), six=(-0.78, -0.27, 1.22), row=(0.1, -1.1, 0.95), shadows=(0.1, 1.4, 1.0), which=(-0.45, -0.38, 1.20), smile=(-0.45, -0.38, 1.20), hush=(-0.45, -0.40, 1.20),
             notme=(0.0, -1.0, 0.9), lucky=(-29.6, 0.0, 0.8), walks=(0.0, HY - 3.5, 0.3), cakes=(0.0, 0.0, 0.2), line=(0.0, HY - 4.6, 1.2), years=(0.0, HY - 1.6, 1.2), door=(0.24, HY + 0.25, 1.5),
             tag=lambda T, t: (99, 0, 0) if False else None, ball=lambda T, t: (0.02, 2.9 - 3.2 * min(1.0, max(0.0, (t - T("old-0.25")) / 2.2)) ** 0.7, 0.07),
             count=lambda T, t: (lambda n: (ROW[n][0], ROW[n][1] + 0.10, 0.9))(sum(t >= T(a) - 0.16 for a in ("n2", "n3", "n4", "n5"))),
             photo=lambda T, t: "p", back=lambda T, t: "p", gap=lambda T, t: "g")


def movers(st):
    import iwate as J
    mesh = lambda *r: [o for q in r for o in J.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    out = {}
    for i, c in enumerate((*st.kids, st.me)):
        n = f"k{i}"
        out[n] = [o for o in mesh(c.root)]
        out[n + "R"], out[n + "L"] = [c.hands[0].ob], [c.hands[1].ob]
    out.update(gran=mesh(st.gr.g.root), granR=[st.gr.g.hands[0].ob], granL=[st.gr.g.hands[1].ob], lamp=mesh(st.lamp.c.o), tray=mesh(st.tray.root), board=mesh(st.tray.board), ball=mesh(st.ball), photo=mesh(st.photo.root),
               mineR=mesh(st.mine[0].root), mineL=mesh(st.mine[1].root), door=mesh(*st.house.door), box=mesh(st.box.root), gp=mesh(st.gp.root), slide=mesh(*st.room.slide))
    return out, ("z_flakes", "z_lh", "w_", "h_kohl", "ch_wire")


CAMERA = [
    ("0.0", *look((0.02, -1.42, 1.04), (0.09, -0.22, 1.19), 36)), ("six0-0.30", *look((0.02, -1.39, 1.05), (0.09, -0.22, 1.20), 38)), ("a2-0.35", *look((0.02, -1.33, 1.06), (0.09, -0.22, 1.22), 41)),
    *ride("a2-0.35", "cousins-0.45", (-3.0, HY - 13.4, 1.55), (-2.2, HY - 11.6, 1.50), (0.1, HY, 2.15), (0.2, HY, 2.05), 27),
    ("cousins-0.45", *look((-0.42, -0.98, 0.98), (-1.50, 0.86, 0.52), 25, "cut")), ("house-0.45", *look((-0.60, -0.62, 0.90), (-1.50, 0.90, 0.52), 27)),
    ("house-0.45", *look((0.55, -1.75, 0.26), (-1.05, 0.80, 1.25), 19, "cut")), ("tag-0.75", *look((0.30, -1.60, 0.30), (-1.10, 0.80, 1.36), 19)),
    ("tag-0.75", *look((-2.30, -1.10, 1.02), (0.0, -0.55, 0.80), 21, "cut")), ("tag+0.30", *look((-0.90, -1.12, 1.00), (1.2, -0.75, 0.80), 21)), ("a3-0.30", *look((0.62, -1.10, 0.98), (2.6, -0.95, 0.80), 22)),
    ("a3-0.30", *look((0.02, -2.10, 1.46), (0.0, 1.6, 0.98), 27, "cut")), ("n1-0.30", *look((0.02, -1.95, 1.42), (0.0, 1.35, 1.06), 32)),
] + [k for n, (x, y) in enumerate(ROW) for k in (
    (("n1-0.30", "n2-0.16", "n3-0.16", "n4-0.16", "n5-0.16")[n], *look((x * 0.80 - 0.10, y + 0.98, (1.22, 1.14, 1.08, 1.03, 0.98)[n]), (x, y + 0.05, (1.13, 1.04, 0.97, 0.91, 0.80)[n]), 33, "cut")),
    (("n2-0.16", "n3-0.16", "n4-0.16", "n5-0.16", "g2-0.45")[n], *look((x * 0.80 - 0.09, y + 0.92, (1.22, 1.14, 1.08, 1.03, 0.98)[n]), (x, y + 0.05, (1.13, 1.04, 0.97, 0.91, 0.80)[n]), 34)))] + [
    ("g2-0.45", *look((-0.96, -1.32, 1.03), (-0.80, -0.32, 1.16), 36, "cut")), ("a4-0.45", *look((-0.95, -1.24, 1.04), (-0.80, -0.32, 1.18), 40)),
    ("a4-0.45", *look((-1.02, -0.14, 1.06), (0.12, -1.30, 0.90), 27, "cut")), ("but-0.20", *look((-0.96, -0.20, 1.05), (0.16, -1.30, 0.91), 29)),
    ("but-0.20", *look((0.25, -1.95, 1.30), (0.17, 2.25, 1.10), 21.5, "cut")), ("g3-0.35", *look((0.27, -1.70, 1.30), (0.25, 2.25, 1.16), 23)),
    ("g3-0.35", *look((-0.58, -1.14, 0.96), (-0.45, -0.24, 1.17), 33, "cut")), ("k1-0.20", *look((-0.56, -1.05, 0.98), (-0.45, -0.24, 1.20), 38)),
    ("k1-0.20", *look((0.06, 0.92, 1.12), (0.03, -1.1, 0.80), 26, "cut")), ("a5-0.45", *look((0.05, 0.74, 1.10), (0.03, -1.1, 0.83), 28)),
    ("a5-0.45", *look((-0.60, -1.14, 1.04), (-0.45, -0.24, 1.19), 36, "cut")), ("old-0.30", *look((-0.60, -1.12, 1.03), (-0.45, -0.24, 1.21), 37)),
    ("old-0.30", *look((0.02, -1.12, 0.52), (0.04, 1.2, 0.18), 24, "cut")), ("stays-0.55", *look((0.02, -1.02, 0.48), (0.03, 0.4, 0.12), 26)),
    ("stays-0.55", *look((-26.85, -0.40, 0.98), (-30.0, 0.02, 0.98), 25, "cut")), ("a6-0.35", *look((-27.05, 0.30, 1.00), (-30.0, 0.0, 0.98), 26)),
    ("a6-0.35", *look((0.42, HY - 7.6, 0.98), (0.02, HY - 0.5, 1.62), 24, "cut")), ("dies-0.15", *look((0.38, HY - 7.2, 0.92), (0.02, HY - 0.5, 1.72), 25)), ("g4-0.45", *look((0.30, HY - 7.6, 0.98), (0.10, HY - 0.5, 2.05), 22)),
    ("g4-0.45", *look((-0.60, -1.16, 1.03), (-0.45, -0.24, 1.20), 35, "cut")), ("a7-0.25", *look((-0.60, -1.09, 1.04), (-0.45, -0.24, 1.21), 37)),
    ("a7-0.25", *look((0.0, -0.44, 1.50), (0.0, 0.02, 0.05), 25, "cut")), ("a8-0.40", *look((0.0, -0.36, 1.26), (0.0, 0.02, 0.05), 25)),
    ("a8-0.40", *look((0.02, HY - 1.05, 1.92), (0.02, HY - 6.1, 1.05), 24, "cut")), ("picture-0.10", *look((0.02, HY - 1.45, 1.72), (0.02, HY - 6.1, 1.14), 27)), ("a9-0.40", *look((0.02, HY - 1.50, 1.70), (0.02, HY - 6.1, 1.14), 28)),
    ("a9-0.40", *look((0.10, -0.40, 0.95), (0.02, 0.35, 0.40), 32, "cut")), ("names-0.75", *look((0.08, -0.38, 0.94), (0.02, 0.35, 0.40), 36)),
    ("names-0.75", *look((0.08, -0.38, 0.94), (0.02, 0.35, 0.40), 34, "cut")), ("b1-0.55", *look((0.08, -0.38, 0.94), (0.02, 0.35, 0.40), 36)),
    ("b1-0.55", *look((0.08, -0.38, 0.94), (0.02, 0.35, 0.40), 36, "cut")), ("b2-0.45", *look((0.07, -0.37, 0.935), (0.02, 0.35, 0.40), 37)),
    ("b2-0.45", *look((0.02, HY - 6.05, 1.36), (-0.04, HY, 1.42), 23, "cut")), ("ninety", *look((0.02, HY - 6.4, 1.40), (0.0, HY, 1.50), 23.5)), ("b3-0.60", *look((-0.40, HY - 11.6, 1.75), (0.15, HY, 2.15), 25)),
    ("b3-0.60", *look((0.55, HY - 4.6, 1.42), (0.22, HY, 1.44), 28, "cut")), ("left+0.35", *look((0.42, HY - 2.9, 1.48), (0.23, HY + 0.3, 1.52), 42)), ("end-1.10", *look((0.36, HY - 2.15, 1.52), (0.24, HY + 0.3, 1.55), 52)), ("end", *look((0.35, HY - 2.10, 1.52), (0.24, HY + 0.3, 1.55), 52)),
]


EP = dict(
    slug="zashiki", look="hearth", choices=[], build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=CAMERA,
    spoken={"Iwate": "Ee-wah-teh"},
    pairs=[("k0", "k1"), ("k1", "k2"), ("k2", "k3"), ("k3", "k4"), ("k0", "k2"), ("k0", "k3"), ("k0", "k4"), ("k1", "k3"), ("k1", "k4"), ("k2", "k4"), ("gran", "k0"), ("gran", "k1"), ("gran", "k3"), ("gran", "k4"), ("gran", "tray"), ("gran", "lamp"), ("granR", "gran"), ("granL", "gran"),
           ("granR", "lamp"), ("mineR", "k4"), ("mineL", "k4"), ("mineR", "board"), ("mineL", "board"), ("board", "k0"), ("board", "k1"), ("board", "k2"), ("board", "k3"), ("board", "k4"), ("mineR", "photo"), ("mineL", "photo"), ("mineR", "ball"), ("mineL", "ball"), ("gp", "box"), ("door", "k5"),
           ("k0R", "k0"), ("k0L", "k0"), ("k1R", "k1"), ("k1L", "k1"), ("k2R", "k2"), ("k2L", "k2"), ("k3R", "k3"), ("k3L", "k3"), ("k4R", "k4"), ("k4L", "k4"), ("k5R", "k5")],
    mix=[
        ("hearth", 0, "a2-0.35", 0.42, dict(fade=0.05, fadein=0.03)), ("curtain_wind", 0, "a2-0.35", 0.22, dict(fade=0.05, fadein=0.05, lp=900)), ("koto_one", "six0-0.05", "a2+0.6", 0.85, dict(loop=False, fade=0.8, fadein=0.005)), ("wool_coat", "six0-0.55", "six0+0.4", 0.30, dict(loop=False, fade=0.3, lp=2400)),
        ("arctic_wind", "a2-0.35", "cousins-0.45", 0.40, dict(fade=0.05, fadein=0.05)), ("snow_night", "a2-0.35", "cousins-0.45", 0.55, dict(fade=0.05, fadein=0.03)),
        ("stove_fire", "cousins-0.45", "tag-0.75", 0.60, dict(fade=0.05, fadein=0.03)), ("beam_crack", "house+0.15", "house+1.5", 0.30, dict(loop=False, fade=0.4, fadein=0.01, lp=2600)), ("curtain_wind", "house-0.45", "tag-0.75", 0.25, dict(fade=0.05, fadein=0.05, lp=800)),
        ("child_run", "tag-0.75", "a3-0.45", 0.95, dict(fade=0.12, fadein=0.02)), ("bare_steps", "tag-0.60", "a3-0.45", 0.50, dict(fade=0.12, fadein=0.03, rate=1.35)), ("breath_in", "dark-0.10", "dark+0.7", 0.30, dict(loop=False, fade=0.2, rate=1.2)),
        ("slide_door", "a3-0.28", "a3+1.1", 0.90, dict(loop=False, fade=0.1, fadein=0.005)), ("hearth", "a3-0.30", "g2-0.45", 0.40, dict(fade=0.05, fadein=0.03, start=2.0)), ("bare_steps", "a3+0.05", "tray+0.45", 0.38, dict(loop=False, fade=0.1, fadein=0.03, rate=0.82)), ("bare_steps", "tray+0.55", "counted", 0.30, dict(loop=False, fade=0.2, rate=1.5, start=0.5)),
        ("hearth", "g2-0.45", "but-0.20", 0.26, dict(fade=0.05, fadein=0.03)), ("koto_six", "g2+0.02", "a4+0.9", 0.95, dict(loop=False, fade=0.9, fadein=0.005)),
        ("curtain_wind", "stranger-0.2", "but-0.20", 0.22, dict(fade=0.05, fadein=0.3, lp=800)), ("koto_one", "many-0.10", "g3-0.10", 0.95, dict(loop=False, fade=0.5, fadein=0.005, rate=0.944)), ("curtain_wind", "but-0.20", "g3-0.35", 0.34, dict(fade=0.05, fadein=0.05, lp=700)),
        ("hearth", "g3-0.35", "k1-0.20", 0.16, dict(fade=0.05, fadein=0.05)), ("hearth", "k1-0.20", "old-0.30", 0.36, dict(fade=0.05, fadein=0.03)), ("wool_coat", "k1-0.15", "k1+0.8", 0.38, dict(loop=False, fade=0.2, rate=1.25, lp=3000)),
        ("koto_song", "smiled-0.20", "a6-0.45", 0.40, dict(loop=False, fade=0.7, fadein=0.01)), ("thread_ball", "old-0.25", "stays-0.55", 0.62, dict(loop=False, fade=0.1, fadein=0.02)), ("beam_crack", "old-0.10", "old+1.2", 0.22, dict(loop=False, fade=0.4, lp=2000)),
        ("hearth", "stays-0.55", "a6-0.35", 0.42, dict(fade=0.05, fadein=0.03)), ("child_run", "lucky-0.30", "a6-0.40", 0.30, dict(loop=False, fade=0.1, fadein=0.1)),
        ("snow_night", "a6-0.35", "g4-0.45", 0.50, dict(fade=0.05, fadein=0.03, start=1.0)), ("arctic_wind", "a6-0.35", "g4-0.45", 0.24, dict(fade=0.05, fadein=0.4)), ("snow_steps", "walks-0.40", "dies-0.20", 0.85, dict(fade=0.05, fadein=0.03, rate=1.1)),
        ("lights_out", "dies-0.12", "dies+0.5", 0.70, dict(loop=False, fade=0.1, fadein=0.005)), ("roof_fall", "dies+0.28", "g4-0.40", 0.75, dict(loop=False, fade=0.25, fadein=0.02)), ("beam_crack", "dies+0.20", "g4-0.40", 0.60, dict(loop=False, fade=0.2, fadein=0.01)),
        ("hearth", "g4-0.45", "a8-0.40", 0.36, dict(fade=0.05, fadein=0.03, start=1.0)), ("blade_wall", "cut-0.08", "cut+0.35", 0.28, dict(loop=False, fade=0.1, fadein=0.005, lp=2600)), ("cup_down", "cut+0.16", "cut+0.7", 0.40, dict(loop=False, fade=0.2, fadein=0.005)), ("wool_coat", "six1-0.30", "six1+0.7", 0.25, dict(loop=False, fade=0.3, lp=2600)),
        ("larch_day", "a8-0.40", "a9-0.40", 0.35, dict(fade=0.05, fadein=0.03)), ("arctic_wind", "a8-0.40", "a9-0.40", 0.16, dict(fade=0.05, fadein=0.03)), ("snow_steps", "a8-0.30", "lined+0.2", 0.35, dict(loop=False, fade=0.4)), ("poof", "picture-0.04", "picture+1.0", 1.00, dict(loop=False, fade=0.4, fadein=0.002)),
        ("curtain_wind", "a9-0.40", "b2-0.45", 0.20, dict(fade=0.05, fadein=0.05, lp=700)), ("paper_flutter", "names-0.75", "names+0.1", 0.55, dict(loop=False, fade=0.2, fadein=0.02)), ("koto_six", "b1-0.02", "b2-0.20", 0.70, dict(loop=False, fade=0.9, fadein=0.005, rate=0.944)),
        ("arctic_wind", "b2-0.45", "b3-0.60", 0.40, dict(fade=0.05, fadein=0.1, rate=1.15)), ("koto_song", "ninety-0.30", "b3-0.30", 0.46, dict(loop=False, fade=0.6, fadein=0.02, start=2.05)), ("snow_night", "standing", "b3-0.60", 0.35, dict(fade=0.05, fadein=0.3)),
        ("snow_night", "b3-0.60", "end", 0.50, dict(fade=0.4, fadein=0.05, start=2.0)), ("koto_one", "left+0.35", "end-0.55", 0.60, dict(loop=False, fade=0.6, fadein=0.005)), ("slide_door", "end-1.15", "end", 1.15, dict(loop=False, fade=0.1, fadein=0.005)), ("lamp_out", "end-0.32", "end", 0.45, dict(loop=False, fade=0.1, fadein=0.01))],
    sound=dict(drone=[(0, 0.6), ("six0-0.3", 0.8), ("six0", 1.5), ("a2", 0.6), ("tag-0.7", 0.8), ("dark", 1.0), ("a3", 0.4), ("n1", 0.5), ("g2-0.4", 0.7), ("g2", 1.3), ("stranger", 0.9), ("but", 1.1), ("many", 1.6), ("g3", 1.3), ("extra", 1.6), ("k1", 0.4), ("smiled", 0.2), ("lucky", 0.15), ("a6", 0.6), ("walks", 1.0), ("dies", 1.8), ("g4", 0.9),
                      ("never+0.8", 0.4), ("a7", 0.2), ("a8", 0.15), ("a9", 0.4), ("names", 0.6), ("b1", 1.4), ("b2-0.4", 0.7), ("grew", 0.8), ("standing", 0.6), ("b3", 1.1), ("left+0.5", 1.6), ("end-0.5", 0.3), ("end", 0.2)],
               booms=[("six0-0.03", 0.46), ("g2-0.02", 0.40), ("many-0.08", 0.56), ("dies-0.10", 0.60), ("b1-0.04", 0.46), ("end-0.50", 0.40)], heart=[("but-0.1", "k1-0.3")]),
    say=[
        dict(id="a1", text="There were five of us that winter. Grandmother counted six.", post=0.55, marks={"five": "five", "grandma": "Grandmother", "six0": "six"}),
        dict(id="a2", text="It was the year the snow buried the road. All of us cousins, stuck in the old house in Iwate, playing tag in the dark.", post=0.45, marks={"snow": "snow", "road": "road", "cousins": "cousins", "house": "house", "tag": "tag", "dark": "dark"}),
        dict(id="a3", text="She came in with a tray of rice cakes, and she counted heads.", post=0.35, marks={"tray": "tray", "counted": "counted"}),
        dict(id="g1", text="One... two... three... four... five...", voice="tutu", post=0.95, marks={"n1": "One", "n2": "Two", "n3": "Three", "n4": "Four", "n5": "Five"}),
        dict(id="g2", text="Six?", voice="tutu", post=0.9),
        dict(id="a4", text="Nobody was a stranger. She knew every single face. But there was one too many.", post=0.5, marks={"stranger": "stranger", "face": "face", "but": "But", "one": "one", "many": "many"}),
        dict(id="g3", text="Which one of you... is the extra one?", voice="tutu", post=0.35, marks={"which": "Which", "extra": "extra"}),
        dict(id="k1", text="Not me.", voice="kid", post=0.9),
        dict(id="a5", text="Then she smiled. An old house, she said, sometimes keeps a child of its own. While it stays, the family is lucky.", post=0.45, marks={"smiled": "smiled", "old": "old", "keeps": "keeps", "stays": "stays", "lucky": "lucky"}),
        dict(id="a6", text="And if it ever walks out the door... the house dies.", post=0.7, marks={"walks": "walks", "door": "door", "dies": "dies"}),
        dict(id="g4", text="So never ask it again.", voice="tutu", post=0.35, marks={"never": "never"}),
        dict(id="a7", text="And she cut the cakes in six.", post=0.6, marks={"cut": "cut", "six1": "six"}),
        dict(id="a8", text="In the morning, Grandfather lined us up in the snow, and took a picture.", post=0.9, marks={"morning": "morning", "lined": "lined", "picture": "picture"}),
        dict(id="a9", text="I still look at it. Five cousins. Five names on the back.", post=0.9, marks={"still": "still", "five2": "Five", "names": "names"}),
        dict(id="b1", text="I'm not in it.", post=1.5, marks={"not": "not"}),
        dict(id="b2", text="That was ninety winters ago. They all grew old. But the house is still standing.", post=0.8, marks={"ninety": "ninety", "grew": "grew", "standing": "standing"}),
        dict(id="b3", text="I never left.", post=3.4, marks={"left": "left"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

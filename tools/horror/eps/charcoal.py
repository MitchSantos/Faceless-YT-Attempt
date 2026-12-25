"""Nightmare Minutes EP54: She Drew a Ship on Her Cell Wall. A told story, no gore; nobody is hurt.
Folklore (docs/horror/SLATE.md, story 54): La Mulata de Cordoba, Veracruz, the fort of San Juan de Ulua. The healer whom the town calls a witch, the charcoal, the ship on the wall, the question
to the jailer and his answer ("that it sails") are all in the legend. What happened to the jailer afterwards is ours.
Black is whatever is drawn. Blue is the sea, and her."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

XW, YB, FX, DX = 1.75, 2.0, 500.0, 60.0                                   # as in ulua.py
SU, SV, SK = 0.05, 0.62, 1.22                                   # the ship on the wall: its middle, its water line, half its length
HY, HZ = -0.475, 1.48                                           # the hole in the door
LOCK = (XW + 0.156, -0.865, 1.13)


def look(p, q, ln, *cut, roll=0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -100 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def path(t, *keys):
    """keys: (time, value or tuple), eased between."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = ease(t, a, b)
            return tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return keys[-1][1]


def glide(t, keys, w=0.42):
    """The same without a stop at every key."""
    import numpy as np
    a, v = [k[0] for k in keys], np.array([k[1] for k in keys], float)
    s = np.linspace(-w, w, 15)
    q = 1 - np.abs(s / w)
    return tuple(float((np.interp(t + s, a, v[:, i]) * q).sum() / q.sum()) for i in range(v.shape[1]))


SHOTS = (("0", "a2-0.12", "hook"), ("a2-0.12", "b1-0.20", "ask"), ("b1-0.20", "b2-0.15", "queue"), ("b2-0.15", "b3-0.20", "point"), ("b3-0.20", "door-0.15", "fort"), ("door-0.15", "b4-0.15", "key"),
         ("b4-0.15", "c1-0.15", "give"), ("c1-0.15", "second-0.45", "hull"), ("second-0.45", "c2-0.15", "rig"), ("c2-0.15", "c3-0.20", "wet"), ("c3-0.20", "v1-0.20", "lift"), ("v1-0.20", "d2-0.20", "need"),
         ("d2-0.20", "d3-0.15", "ropes"), ("d3-0.15", "e1-0.15", "say"), ("e1-0.15", "e1_e+0.10", "board"), ("e1_e+0.10", "e2-0.10", "deck"), ("e2-0.10", "e5-0.10", "sail"), ("e5-0.10", "f1-0.25", "sea"),
         ("f1-0.25", "f2-0.20", "locked"), ("f2-0.20", "g1-0.20", "shut"), ("g1-0.20", "g2-0.20", "palm"), ("g2-0.20", "g3-0.15", "mine"), ("g3-0.15", "g4-0.15", "year"), ("g4-0.15", "end", "last"))
AFTER = ("shut", "palm", "mine", "year", "last")
WALL = ("hook", "ask", "hull", "rig", "wet", "lift", "need", "ropes", "say", "board", "deck", "sail") + ("mine", "year", "last")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def course(T, t):
    """The way of the ship: (u, v, half its length)."""
    return glide(t, ((T("e2") + 0.10, (SU, SV, SK)), (T("e2_e"), (-0.62, 0.74, 1.05)), (T("e3") + 0.35, (-1.45, 0.92, 0.84)), (T("e4") - 0.05, (-2.05, 1.12, 0.64)), (T("out") + 0.42, (-2.80, 1.37, 0.40)), (T("out") + 1.35, (-3.75, 1.41, 0.34)),
                     (T("out") + 1.9, (-4.4, 1.41, 0.34))))


def build(st):
    import bpy
    import birch as BI
    import nstage
    import ulua as M
    sf = nstage.load_sf()
    rng = random.Random(4)
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 1200
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as I see it (and as the water shows it), and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.cell, st.dw, st.folk, st.out, st.lt = M.Cell(m), M.Doorway(m, rng), M.Folk(m), M.Outside(m), M.Light(m)
    st.dw.root.matrix_world = M.tr((DX, 0, 0))
    st.her = M.Healer(m)
    st.dr, st.d2 = M.Drawing("dr", m), M.Drawing("ds", m, 3, 26, 16.0)
    st.tally = M.tally(m, "tl", 365, 1.02, 2.40, 9, 2, 0.0050, 0.052)     # one stroke for every day of a year
    st.stick, st.key = M.stick(m), M.key(m)
    st.hl, st.hr = M.myhand("myl", m, -1), M.myhand("myr", m, 1)
    st.hs = M.myhand("mys", dict(m, k_meskin=m["sooty"]), -1)
    st.dust = M.E.Puffs("cd", 12, True)
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.words = BI.words(EP["slug"], ("v1", "v2"))
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 48
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def hold(h, at, F, n, gap, k=1.0, rest=(0.62, 0.74, 0.84)):
    """The hand that has something between thumb and finger at this point."""
    import gloam as Z
    from mathutils import Vector as V3
    Z.pinch(h, at, F, n, gap, rest)
    key = (h.name if hasattr(h, "name") else id(h), round(gap, 4))
    R = Z.B.grip(V3((0, 0, 0)), V3(F), V3(n))
    return Z.B.grip(V3(at) - R.to_3x3() @ Z._PIN[key][3] * k, V3(F), V3(n))


def animate(st, f):
    import bpy
    import birch as BI
    import ulua as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    M4 = f["cam"]
    CM, cam = M4.to_3x3(), tuple(M4.translation)
    L = lambda x, y, z: M4 @ V3((x, y, z))                      # a point before my eyes: right, up, back  # noqa: E731
    Dv = lambda x, y, z: CM @ V3((x, y, z))                     # noqa: E731
    at = lambda x, y, a=0.0, z=0.0: tr((x, y, z)) @ rot(a, 4, "Z")    # noqa: E731
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    jaw = BI.talk(st.words, t)
    warm, amber, pale, moon = (1.0, 0.76, 0.50), (1.0, 0.60, 0.28), (1.0, 0.90, 0.74), (0.42, 0.62, 1.0)
    # ------------------------------------------------ light
    sea = ((0.075, 0.125, 0.235), (0.012, 0.022, 0.060))
    if w == "queue":                                            # a golden morning
        st.sky((0.95, 0.72, 0.46), (0.36, 0.46, 0.60), 1.0), BI.mist((0.60, 0.50, 0.40))
        d, en, hue, exp, amb = (0.50, 0.55, -0.55), 4.0, (1.0, 0.80, 0.52), 0.22, 1.0
    elif w == "point":                                          # and a grey one
        st.sky((0.36, 0.38, 0.40), (0.20, 0.22, 0.25), 1.0), BI.mist((0.30, 0.30, 0.30))
        d, en, hue, exp, amb = (-0.35, 0.55, -0.75), 0.7, (0.86, 0.90, 1.0), 0.32, 1.15
    elif w == "fort":
        st.sky(*sea, 1.0), BI.mist((0.050, 0.085, 0.160))
        d, en, hue, exp, amb = (-0.50, 0.55, -0.50), 1.0, (0.55, 0.70, 1.0), 0.95, 1.7
    else:
        st.sky(*sea, 1.0), BI.mist((0.050, 0.085, 0.160))
        d, en, hue, exp, amb = (0.90, -0.09, -0.25), 0.42 if w == "sea" else 0.9, (0.55, 0.70, 1.0), 1.0, 1.0
        if w in AFTER:
            exp = 1.05
    st.amb.default_value = amb
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle = en, hue, 0.02
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = exp
    for k in range(4):
        fill(st, k, (0, 0, -300), (0, 0, -301), 1.0, 0.0, (1, 1, 1))

    def lit(p, off, size, e_, col, k=0):
        fill(st, k, tuple(V3(p) + V3(off)), p, size, e_, col)

    def night(k=1.0, room=16, x=0.0):                           # the moon through the window; the lantern off the walls
        fill(st, 0, (-3.6, 0.25 + x, 3.7), (0.75, 1.0 + x, 0.4), 0.45, 95 * k, moon), fill(st, 1, (0.4, -1.3, 2.3), (0, 2, 1.2), 1.2, 2.1 * room, (1.0, 0.82, 0.60))
    # ------------------------------------------------ everything away, then what this shot needs
    st.her.hide(), st.lt.set(), st.dr.set(), st.d2.set(), st.hl.place(), st.hr.place(), st.hs.place(), st.dust.hide()
    st.stick.matrix_world = st.key.matrix_world = M.FAR
    if w not in ("queue", "point"):
        st.folk.hide()
    st.tally.location = (0, 0, 0) if w in AFTER else (0, 0, -300)
    st.out.set(t, w == "fort"), st.out.moon.set(cam, None)
    st.out.stars.location = cam if w in ("fort", "sea", "sail") else (0, 0, -900)
    if w != "fort":
        st.out.boat.root.matrix_world = M.FAR
    st.cell.set(t, 0.0, 0.0, 0.0)
    up = V3((0, 0, 1))

    def lantern(p, h=None, e=9.0, halo=0.30, sw=0.0):
        """In my hand: p is the bottom of it."""
        X = tr(p) @ tr((0, 0, 0.33)) @ rot(sw, 4, "Y") @ tr((0, 0, -0.33))
        st.lt.set(X, 1.0, t, e, cam, halo)
        if h:
            g = X @ V3((0, 0, 0.326))
            h.set((1.02, 1.05, 1.08, 1.12), 0.85)
            h.place(G(g + Dv(-0.004, 0.066, 0.062), Dv(0.04, -0.62, -0.78), Dv(0.0, -0.78, 0.62)))

    def draws(P, gap=0.015):
        """She stands before the wall and draws at the point P of it, with the hand that took the charcoal."""
        q = V3((P[0], YB - 0.012, P[1]))
        pin = q + V3((-0.018, -0.046, -0.020))
        Hm = hold(st.her.arms[1].h, pin, (0.22, 0.80, 0.55), (0.84, -0.42, 0.28), gap)
        st.stick.matrix_world = tr(q + (pin - q) * 0.86) @ (q - pin).to_track_quat("Z", "Y").to_matrix().to_4x4()
        return Hm
    # ------------------------------------------------ her door
    if w in ("queue", "point"):
        k = float(w == "point")
        st.folk.pose(k, t, (DX, -0.55, 1.50), ease(t, T("witch") - 0.05, T("witch") + 0.95), DX)
        fill(st, 0, (DX, 0.70, 1.80), (DX, 2.6, 1.25), 0.6, 13 if not k else 8, (1.0, 0.86, 0.68) if not k else (0.90, 0.95, 1.0))
    # ------------------------------------------------ the boat, and the fort
    if w == "fort":
        y = cam[1] + 2.35
        st.out.boat.root.matrix_world = tr((FX + 0.02, y, 0.02 + 0.015 * S(1.9 * t))) @ rot(PI + 0.02 * S(1.1 * t), 4, "Z") @ rot(0.012 * S(1.5 * t), 4, "X")
        st.her.pose(tr((FX + 0.02, y + 0.80, -0.62 + 0.015 * S(1.9 * t))) @ rot(PI, 4, "Z"), False, yaw=0.10 * S(0.6 * t), nod=-0.10, lids=0.86)
        st.out.moon.set(cam, (-0.16, 1, 0.30), 0.030, 0.34)
        lit((FX, y + 0.9, 1.0), (-1.4, -1.2, 1.6), 0.8, 22, moon, 0)
    if w == "key":
        q = ease(t, t0 + 0.05, T("key") - 0.10)
        tn = ease(t, T("key") + 0.05, T("key") + 0.42)
        ring = V3(LOCK) + V3((0.070 + 0.115 * (1 - q), 0.02 * (1 - q), -0.03 * (1 - q)))
        X = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))).to_4x4() @ rot(PI / 2, 4, "Z")      # the shaft into the lock, the bit down
        X = tr(ring) @ rot(1.45 * tn, 4, "X") @ X
        st.key.matrix_world = X
        g = ring + V3((0.018, 0, 0))
        hh = tr(ring) @ rot(0.75 * tn, 4, "X") @ tr(-ring) @ hold(st.hr, g, (-0.88, 0.40, 0.24), (-0.30, -0.10, -0.95), 0.009)
        st.hr.place(hh)
        st.cell.set(t, 0.0, 0.0, 16.0)
        lantern(L(-0.21, -0.40, -0.62), st.hl, 7.0, 0.26, 0.03 * S(2.3 * t))
        lit(LOCK, (0.7, 0.6, 0.5), 0.5, 4.6, warm, 2)
    # ------------------------------------------------ the charcoal through the hole in the door
    if w == "give":
        st.cell.set(t, 0.0, 0.0, 9.0)
        a, b = T("coal") - 0.55, T("coal") + 0.42
        g = ease(t, a, T("coal") + 0.05)                        # my hand comes up with it
        tk = ease(t, b, b + 0.55)                               # she takes it
        sm = ease(t, b + 0.1, b + 0.9)
        mid = V3((XW + 0.075, HY + 0.118, HZ - 0.065))          # between the bars
        p = V3((XW + 0.34, HY + 0.28, HZ - 0.34)).lerp(mid, g).lerp(V3((XW - 0.13, HY + 0.09, HZ - 0.30)), tk)
        ax = V3((-0.90, -0.20, 0.38)).normalized()
        st.stick.matrix_world = tr(p) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
        if t < b + 0.7:
            bk = ease(t, b + 0.05, b + 0.6)
            q = (p if t < b else mid) - ax * 0.026
            q = q.lerp(V3((XW + 0.42, HY + 0.30, HZ - 0.42)), bk)
            st.hr.place(hold(st.hr, q, (-0.86, -0.18, 0.46), (0.10, -0.96, -0.20), 0.015))
        rc = ease(t, a + 0.25, T("coal") + 0.22)
        HM = at(XW - 0.33, HY - 0.015, PI / 2)
        q = V3((XW - 0.14, HY + 0.09, HZ - 0.36)).lerp(mid + ax * 0.028, rc) if t < b else p + ax * 0.028
        hh = hold(st.her.arms[1].h, q, (0.86, 0.10, 0.48), (0.12, 0.95, -0.20), 0.015)
        st.her.pose(HM, False, hands=(None, hh), nod=0.10 * g * (1 - tk) - 0.02, yaw=0.05, lids=(0.86 - 0.25 * g * (1 - tk)) * blink, smile=0.12 + 0.34 * sm, gaze=(0, -8 * g * (1 - tk)))
        lit(tuple(st.her.eye), (0.62, -0.42, 0.12), 0.25, 6.5, warm, 2), lit((XW - 0.3, HY, 1.45), (-0.9, 0.9, 0.7), 0.6, 9, moon, 0)
        fill(st, 3, (XW + 0.85, HY + 0.55, 1.9), (XW + 0.1, HY, HZ), 0.4, 5.0, warm)
    # ------------------------------------------------ the wall
    if w in WALL or w in ("sea", "locked"):
        wet = path(t, (T("c2") - 0.1, 0.10), (T("wet") + 0.9, 0.62)) if w == "wet" else {"lift": 0.66, "need": 0.70, "ropes": 0.72, "say": 0.74, "board": 0.78, "deck": 0.8, "sail": 0.8, "sea": 0.8, "locked": 0.40}.get(w, 0.0)
        st.cell.set(t, 0.0, wet, 14.0 if w == "locked" else 0.0)
    sw = lambda **k: st.dr.set(M.on_wall, SU, SV, SK, t=t, **k)  # noqa: E731
    lamp = tr((-1.05, 0.62, 0))
    if w == "hook":
        night()
        st.lt.set(lamp, 1.0, t, 30, cam, 0.30)
        P = (0.70 + 0.030 * S(5.2 * t), 1.70 + 0.045 * S(3.1 * t))
        sw(prog=0.97, full=0.0, alive=0.45, sea=0.75)
        st.her.pose(at(0.80, 1.60, PI), False, lean=0.03, hands=(None, draws(P)), yaw=0.10, nod=-0.22, lids=0.9)
    if w == "ask":
        night()
        st.lt.set(lamp, 1.0, t, 30, cam, 0.30)
        q = ease(t, t0 + 0.10, t0 + 0.62)
        sw(prog=1.0, full=0.0, alive=0.45, sea=0.75)
        st.her.pose(at(0.42, 1.38, 0.90 - 0.75 * q), False, hands=(None, None), yaw=-0.15 * (1 - q) - 0.54 * q, nod=0.02, tilt=-0.05 * q, lids=0.88 * blink, smile=0.14 + 0.16 * ease(t, T("miss"), T("miss") + 0.5))
        lit(tuple(st.her.eye), (-0.45, -0.85, 0.10), 0.4, 5.5, warm, 2)
    if w == "hull":                                             # the first night: her hand, and the hull behind it
        night(0.8)
        st.lt.set(tr((-1.20, 0.85, 0)), 1.0, t, 26, cam, 0.30)
        way = lambda s: path(s, (t0 - 0.35, 0.005), (t0 + 1.35, 0.095), (t1 + 0.35, 0.36))    # noqa: E731
        tips = [st.dr.tip(way(t + 0.04 * j), SU, SV, SK) for j in range(-9, 10)]
        sw(prog=way(t), sea=0.0)
        x = min(1.24, max(-0.45, float(sum(p[0] for p in tips)) / 19 + 0.30))
        near = tips[9] if t < t0 + 1.0 else sum(tips[6:13]) / 7
        P = (min(x - 0.06, max(x - 0.48, float(near[0]))), min(1.30, max(0.78, float(near[1]))))
        st.her.pose(at(x, 1.46, PI + 0.12), False, lean=0.10, hands=(None, draws(P)), nod=0.24, yaw=-0.25, lids=0.7)
    if w == "rig":                                              # the second night
        night(1.15, 14, 0.25)
        st.lt.set(tr((0.95, 0.45, 0)), 1.0, t, 30, cam, 0.30)
        sw(prog=path(t, (t0 - 0.05, 0.38), (t1 - 0.25, 1.0)), sea=0.55 * ease(t, t1 - 1.2, t1))
    if w == "wet":
        night(1.2, 12)
        st.lt.set(tr((-0.62, 1.10, 0)), 1.0, t, 22, cam, 0.34)
        sw(prog=1.0, alive=0.7, sea=1.0, full=0.05)
        st.her.pose(at(0.72, 1.34, PI - 0.5), False, lids=0.86)
    if w == "lift":
        k = ease(t, T("lift") - 0.10, T("full") - 0.15)
        fu = path(t, (T("full") - 0.30, 0.0), (T("full") + 0.12, 1.12), (T("full") + 0.50, 0.93), (T("full") + 0.9, 1.0))
        night(0.5, 9)
        sw(prog=1.0, full=fu, alive=0.5 + 0.5 * k, sea=1.0, rock=0.012 * S(1.5 * t) * k)
        lantern(L(-0.225, -0.46 + 0.16 * k, -0.95), st.hl, 15.0, 0.22, 0.05 * S(2.1 * t))
    if w in ("need", "say"):
        night(0.7, 14)
        st.lt.set(tr((-1.05, 0.45, 0)), 1.0, t, 26, cam, 0.30)
        sw(prog=1.0, full=1.0, alive=1.0, sea=1.0, rock=0.012 * S(1.5 * t))
        if w == "need":
            st.her.pose(at(0.30, 1.32, 0.08), False, yaw=-0.46, nod=0.0, lids=0.88 * blink, smile=0.16, jaw=0.45 * jaw)
        else:
            k = ease(t, T("sail") - 0.02, T("sail") + 0.35)     # those are the words
            th = ease(t, T("v2_e") + 0.02, T("v2_e") + 0.45)
            st.her.pose(at(0.30, 1.32, 0.08), False, yaw=-0.46, nod=0.10 * th - 0.03 * k, lids=(0.80 + 0.20 * k - 0.30 * th) * blink, smile=0.10 + 0.36 * k, jaw=0.45 * jaw)
        lit(tuple(st.her.eye), (-0.45, -0.85, 0.10), 0.4, 6.0, warm, 2)
    if w == "ropes":
        night(0.4, 5)
        sw(prog=1.0, full=1.0, alive=1.0, sea=1.0, rock=0.012 * S(1.5 * t))
        lantern(L(-0.165, -0.375, -0.60), st.hl, 8.5, 0.20, 0.05 * S(2.1 * t))
    if w in ("board", "deck"):
        night(0.7, 14)
        st.lt.set(tr((-1.05, 0.45, 0)), 1.0, t, 26, cam, 0.30)
        a = T("step") - 0.05
        k = min(1.25, max(0.0, (t - a) / 1.0))
        dn = ease(t, a + 0.72, a + 1.20)
        sw(prog=1.0, full=1.0, alive=1.0, sea=1.0, rock=0.012 * S(1.5 * t), her=dn if w == "board" else 1.0, wave=(0.0 if w == "board" else 0.55 + 0.45 * S(6.5 * t)))
        if w == "board":
            y = 1.36 + 1.05 * k ** 1.15
            if y < 2.40:
                P = V3((0.93, YB - 0.02, 1.36))
                q = ease(t, a - 0.35, a + 0.10)
                hh = G(V3((1.03, 1.52, 1.02)).lerp(P + V3((0.03, -0.165, -0.02)), q) + V3((0, max(0.0, y - 1.62), 0)), V3((-0.08, 0.96, 0.26)), V3((-0.12, 0.24, -0.96)))
                st.her.arms[0].h.set((0.06, 0.05, 0.06, 0.10), 0.05)
                st.her.pose(at(0.90, y, PI, 0.012 * abs(S(PI * k * 1.4))), False, lean=0.03, hands=(hh, None), nod=-0.05, lids=0.86)
            for j in range(12):                                 # where she goes through, there is dust
                s = (t - a - 0.18 - 0.05 * j) / 0.95
                z = 0.20 + 1.30 * ((j * 0.37) % 1.0)
                r = 0.05 + 0.20 * max(0.0, s)
                on = 0.0 < s < 1.0
                st.dust.set(j, tuple(V3((0.90 + 0.30 * S(j * 2.4) * (0.5 + 0.6 * max(0, s)), YB - 0.05 - 0.22 * max(0.0, s), z + 0.10 * s)) if on else (0, 0, -300)), cam, r, (0.42 * S(PI * min(1, max(0, s)) ** 0.6) if on else 0.0), (0.020, 0.018, 0.018), 0.3 * j)
    if w == "sail":
        night(0.9, 15)
        st.lt.set(tr((0.35, 0.10, 0)), 1.0, t, 30, cam, 0.0)
        x, z, k = course(T, t)
        st.dr.set(M.on_wall, x, z, k, 1.0, 1.0, t, 1.0, 1.0 - 0.4 * ease(t, T("e4"), T("out")), 1.0, 0.55 + 0.45 * S(6.5 * t), clip=-2.885, rock=0.03 * S(1.7 * t), seaw=0.80)
        st.out.moon.set(cam, (-1, 0.10, 0.115), 0.036, 0.34)
    if w == "sea":
        night(0.3, 7)
        st.lt.set(tr((0.6, 0.0, 0)), 1.0, t, 16, cam, 0.0)
        go = u / (t1 - t0)
        X = Matrix(((0, -1, 0, -27.0 - 9.0 * go), (1, 0, 0, 2.7 + 1.0 * go), (0, 0, 1, -4.6), (0, 0, 0, 1)))
        st.d2.set(M.flat_at(X), 0.0, 0.05, 4.6, 1.0, 1.0, t, 1.0, 0.0, 1.0, 0.55 + 0.45 * S(6.5 * t), rock=0.025 * S(1.3 * t), bold=1.75)
        st.out.moon.set(cam, (-1, 0.10, 0.115), 0.036, 0.34)
    # ------------------------------------------------ her cell is my cell
    if w == "locked":
        night(0.6, 12)
        k = ease(t, T("mykey") - 0.45, T("mykey") + 0.15)
        p = L(0.020, -0.245 + 0.130 * k - 0.34 * (1 - k), -0.420)
        st.key.matrix_world = tr(p) @ (Dv(-0.30, 0.94, 0.10)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        st.hr.place(hold(st.hr, p + Dv(0.004, -0.018, 0.0), Dv(-0.52, 0.62, -0.58), Dv(-0.62, -0.18, 0.76), 0.009))
        lit(tuple(p), tuple(Dv(-0.35, 0.30, 0.25)), 0.3, 2.0, warm, 2)
        fill(st, 3, (0.2, 0.9, 1.9), (XW, -0.45, 1.1), 0.6, 9, warm)
    if w == "shut":
        off = 1 - ease(t, T("f2_e") + 0.10, T("f2_e") + 0.55)   # somebody carries the light away
        st.cell.set(t, 0.0, 0.0, 30.0 * off)
        night(0.55, 2.5 + 5.0 * off)
    if w == "palm":
        night(0.7, 6)
        c = L(0.004, -0.060, -0.340)
        F, N = Dv(0.28, 0.30, -0.90), Dv(-0.04, 0.95, 0.30)
        st.hs.set((0.26, 0.30, 0.34, 0.40), 0.18)
        st.hs.place(G(c - F.normalized() * 0.085 - N.normalized() * 0.020, F, N))
        st.stick.matrix_world = tr(c + N.normalized() * 0.0095) @ (Dv(0.90, 0.12, 0.25)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        lit(tuple(c), tuple(Dv(-0.25, 0.42, 0.16)), 0.25, 3.4, warm, 2)
    if w in ("mine", "year", "last"):
        night(1.0, 17)
        st.lt.set(tr((-1.05, 0.62, 0)), 1.0, t, 22, cam, 0.30)
        k = ease(t, T("g5_e") + 0.18, T("g5_e") + 0.50) if w == "last" else 0.0     # did you think it?
        sw(prog=1.0, full=0.22 * k, alive=0.6 * k, sea=0.55 + 0.4 * k)
    bpy.context.view_layer.update()
    d = st.cam_o.data.dof
    d.focus_distance = focus(st, f)
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * {"queue": 2.5, "point": 2.5, "lift": 2.0, "ropes": 2.0, "locked": 1.6, "wet": 1.6, "give": 1.5}.get(w, 1.0)


FOCUS = dict(hook=(0.6, 1.8, 1.5), queue=(DX, 2.6, 1.4), point=(DX, 2.55, 1.4), key=(LOCK[0] + 0.02, LOCK[1], LOCK[2]), hull=(0.2, 1.9, 0.9), rig=(0, 2, 1.4), wet=(0.4, 1.6, 0.1), lift=(0, 1.9, 1.3), ropes=(0, 2, 1.3), board=(0.9, 1.8, 1.2),
             deck=(0.9, 2, 1.25), mine=(0, 2, 1.3), year=(1.1, 2, 1.9), last=(0, 2, 1.3), shut=(XW, HY, 1.3))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    t, T = f["t"], st.T
    d = lambda P: max(0.12, -(f["cam"].inverted() @ V3(P)).z)   # noqa: E731
    if w in ("ask", "need", "say", "give"):
        return d(st.her.eye)
    if w == "fort":
        return 9.0
    if w == "sail":
        x, z, k = course(T, t)
        return d((x, YB, z + 0.4)) if x > -XW else d((-XW, YB + x + XW, z + 0.3))
    if w == "sea":
        q = ease(t, t0 + 0.4, t0 + 1.1)
        return 2.0 * (1 - q) + 24 * q
    if w == "locked":
        q = ease(t, T("mykey") - 0.45, T("mykey") - 0.05)
        return d((XW, HY, 1.3)) * (1 - q) + 0.42 * q
    if w == "palm":
        return 0.330
    return d(FOCUS[w])


def movers(st):
    import ulua as M
    mesh = lambda *r: [o for q in r for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(her=st.her.objs(), cell=mesh(st.cell.root), lt=mesh(st.lt.root), mine=mesh(st.hl.root, st.hr.root, st.hs.root), stick=[st.stick], key=mesh(st.key), boat=mesh(st.out.boat.root),
                folk=[o for g in st.folk.all for o in g.parts()], dw=mesh(st.dw.root)), ("cl_", "u_", "hl", "dr", "ds", "tl", "cd", "lt_", "k_", "sea_", "q_")


ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.06, fadein=0.03)
EP = dict(
    slug="charcoal", look="ulua", build=build, animate=animate, focus=focus, movers=movers, live=True, bed_vol=0.92,
    pairs=[("her", "cell"), ("her", "lt"), ("her", "mine"), ("her", "stick"), ("her", "boat"), ("mine", "cell"), ("mine", "lt"), ("mine", "stick"), ("mine", "key"), ("key", "cell"), ("stick", "cell"), ("folk", "dw")],
    choices=[], black_from=None, cap_y=[],
    say=[
        dict(id="a1", text="My prisoner drew a ship on her wall.", pre=0.45, post=0.40), dict(id="a2", text="Then she asked me what it was missing.", post=0.75, marks={"miss": "missing"}),
        dict(id="b1", text="When people in town got sick, they went to her. And she made them well.", post=0.35, marks={"well": "well"}),
        dict(id="b2", text="Then somebody said witch. And all of them pointed.", post=0.60, marks={"witch": "witch"}),
        dict(id="b3", text="So they sent her to me. A fort in the sea. One door. One key.", post=0.45, marks={"door": "door", "key": "key"}),
        dict(id="b4", text="She didn't ask for food. She asked for a piece of charcoal.", post=0.45, marks={"coal": "charcoal"}), dict(id="b5", text="I thought, where's the harm?", post=0.60),
        dict(id="c1", text="The first night, she drew the hull. The second night, the sails.", post=0.65, marks={"second": "second"}),
        dict(id="c2", text="The third night, the floor was wet.", post=0.75, marks={"wet": "wet"}),
        dict(id="c3", text="I lifted my lantern. The sails were full.", post=0.95, marks={"lift": "lifted", "full": "full"}),
        dict(id="v1", text="Jailer. What does my ship still need?", voice="healer", post=0.55),
        dict(id="d2", text="I checked every rope. It was perfect.", gain=1.25, post=0.45), dict(id="d3", text="Nothing, I said. It only has to sail.", gain=1.12, post=0.60, marks={"sail": "sail"}),
        dict(id="v2", text="Thank you.", voice="healer", post=0.80),
        dict(id="e1", text="And she stepped on board.", gain=1.4, post=1.55, marks={"step": "stepped"}),
        dict(id="e2", text="The ship sailed across the wall.", post=0.30), dict(id="e3", text="Around the corner.", post=0.35), dict(id="e4", text="And out of the window.", post=0.85, marks={"out": "out"}),
        dict(id="e5", text="I ran to look.", gain=1.25, post=2.30),
        dict(id="f1", text="The door was still locked. The key was still in my hand.", gain=1.2, post=0.50, marks={"mykey": "key"}), dict(id="f2", text="So they gave me her cell.", gain=1.6, post=1.00),
        dict(id="g1", text="She left me the charcoal.", gain=1.3, post=0.60), dict(id="g2", text="My ship is finished now. Every rope. But it won't move.", gain=1.25, post=0.55, marks={"wont": "won't"}),
        dict(id="g3", text="It took me a year to understand. I can't say it myself.", gain=1.2, post=0.60), dict(id="g4", text="So look at it.", post=0.55), dict(id="g5", text="What is it missing?", gain=1.15, post=0.10),
        dict(id="k1", hold=0.85),
    ],
    spoken={},
    camera=[
        ("0", *look((-0.22, -1.05, 1.50), (0.02, 2.0, 1.38), 21, "cut")), ("a2-0.12", *look((-0.18, -0.90, 1.50), (0.04, 2.0, 1.40), 22)),
        ("a2-0.12", *look((-0.12, 0.10, 1.50), (0.30, 1.6, 1.44), 30, "cut")), ("b1-0.20", *look((-0.10, 0.20, 1.50), (0.32, 1.6, 1.45), 32)),
        ("b1-0.20", *look((DX, -0.58, 1.50), (DX + 0.02, 2.6, 1.36), 29, "cut")), ("b2-0.15", *look((DX, -0.52, 1.50), (DX + 0.02, 2.6, 1.37), 30)),
        ("b2-0.15", *look((DX, -0.52, 1.50), (DX + 0.02, 2.6, 1.37), 30, "cut")), ("b3-0.20", *look((DX, -0.36, 1.50), (DX + 0.02, 2.6, 1.38), 31)),
        ("b3-0.20", *look((FX - 0.55, -26.0, 1.45), (FX - 0.5, 78, 9.5), 30, "cut")), ("door-0.15", *look((FX - 0.55, -23.6, 1.45), (FX - 0.5, 78, 9.0), 31)),
        ("door-0.15", *look((XW + 0.86, -0.50, 1.46), (XW + 0.12, -0.800, 1.16), 30, "cut")), ("b4-0.15", *look((XW + 0.82, -0.52, 1.44), (XW + 0.12, -0.810, 1.15), 32)),
        ("b4-0.15", *look((XW + 0.90, HY + 0.05, 1.54), (XW - 0.2, HY + 0.01, 1.465), 34, "cut")), ("c1-0.15", *look((XW + 0.80, HY + 0.04, 1.53), (XW - 0.2, HY + 0.01, 1.460), 36)),
        ("c1-0.15", *look((-0.45, -0.15, 1.32), (0.02, 2.0, 0.96), 22, "cut")), ("c1+1.30", *look((-0.15, -0.15, 1.31), (0.52, 2.0, 0.96), 22)), ("second-0.45", *look((-0.10, -0.15, 1.30), (0.40, 2.0, 0.96), 22)),
        ("second-0.45", *look((0.55, -0.95, 1.30), (0.0, 2.0, 1.52), 22, "cut")), ("c2-0.15", *look((0.35, -0.85, 1.34), (0.0, 2.0, 1.52), 22)),
        ("c2-0.15", *look((-0.10, -0.55, 0.46), (0.12, 2.0, 0.42), 25, "cut")), ("c3-0.20", *look((-0.08, -0.35, 0.44), (0.14, 2.0, 0.44), 25)),
        ("c3-0.20", *look((0.10, -0.55, 1.42), (0.02, 2.0, 0.78), 24, "cut")), ("full-0.20", *look((0.10, -0.65, 1.46), (0.02, 2.0, 1.52), 22)), ("v1-0.20", *look((0.08, -0.62, 1.47), (0.0, 2.0, 1.55), 22)),
        ("v1-0.20", *look((-0.16, 0.30, 1.50), (0.27, 1.5, 1.44), 34, "cut")), ("d2-0.20", *look((-0.14, 0.38, 1.50), (0.27, 1.5, 1.45), 35)),
        ("d2-0.20", *look((0.72, 1.02, 1.36), (0.62, 2.0, 1.42), 25, "cut")), ("d3-0.15", *look((-0.55, 1.02, 1.62), (-0.62, 2.0, 1.66), 25)),
        ("d3-0.15", *look((-0.16, 0.36, 1.50), (0.27, 1.5, 1.45), 35, "cut")), ("e1-0.15", *look((-0.13, 0.52, 1.50), (0.27, 1.5, 1.455), 37)),
        ("e1-0.15", *look((0.10, -0.62, 1.42), (0.62, 2.0, 1.22), 24, "cut")), ("e1_e+0.10", *look((0.14, -0.50, 1.42), (0.66, 2.0, 1.22), 25)),
        ("e1_e+0.10", *look((0.62, 1.05, 1.36), (0.84, 2.0, 1.36), 32, "cut")), ("e2-0.10", *look((0.64, 1.12, 1.36), (0.85, 2.0, 1.36), 34)),
        ("e2-0.10", *look((0.85, -0.95, 1.50), (0.10, 2.0, 1.42), 21, "cut")), ("e2_e+0.05", *look((0.85, -0.90, 1.50), (-0.75, 2.0, 1.45), 21)), ("e4-0.05", *look((0.75, -0.55, 1.52), (-1.75, 1.35, 1.55), 22)),
        ("out+0.42", *look((0.62, -0.30, 1.54), (-1.75, 0.85, 1.66), 24)), ("e5-0.10", *look((0.55, -0.20, 1.55), (-1.75, 0.55, 1.68), 25)),
        ("e5-0.10", *look((0.10, 0.25, 1.62), (-1.95, 0.48, 1.70), 24, "cut")), ("e5_e+0.10", *look((-1.66, 0.475, 1.90), (-10, 1.10, 1.25), 24)), ("f1-0.25", *look((-1.72, 0.478, 1.91), (-10, 1.18, 1.35), 26)),
        ("f1-0.25", *look((-0.30, -0.10, 1.52), (XW, -0.42, 1.22), 27, "cut")), ("f2-0.20", *look((-0.20, -0.12, 1.52), (XW, -0.42, 1.24), 28)),
        ("f2-0.20", *look((-0.55, -0.35, 1.02), (XW, -0.45, 1.30), 26, "cut")), ("g1-0.20", *look((-0.72, -0.34, 0.98), (XW, -0.45, 1.28), 26)),
        ("g1-0.20", *look((0.35, 0.10, 1.30), (0.42, 0.66, 0.72), 34, "cut")), ("g2-0.20", *look((0.35, 0.10, 1.30), (0.42, 0.66, 0.74), 36)),
        ("g2-0.20", *look((-0.02, -1.15, 1.46), (0.02, 2.0, 1.42), 21, "cut")), ("g3-0.15", *look((-0.02, -1.00, 1.46), (0.02, 2.0, 1.42), 22)),
        ("g3-0.15", *look((0.98, 0.80, 1.78), (1.30, 2.0, 2.06), 29, "cut")), ("g4-0.15", *look((0.84, 0.74, 1.74), (1.20, 2.0, 2.02), 28)),
        ("g4-0.15", *look((-0.06, -0.85, 1.48), (0.0, 2.0, 1.42), 22, "cut")), ("end", *look((-0.04, -0.45, 1.48), (0.0, 2.0, 1.44), 24)),
    ],
    mix=[
        ("cell_night", "0", "b1-0.20", 0.34, AIR), ("coal_draw", "0", "2.35", 0.40, dict(loop=False, fade=0.35, fadein=0.002)),
        ("fort_sea", "b1-0.20", "b2-0.15", 0.05, AIR), ("church_bell", "b1+0.1", "b1+6.0", 0.16, ONE), ("mere_day", "b1-0.20", "b2-0.15", 0.26, AIR),
        ("smoke_night", "b2-0.15", "b3-0.20", 0.22, AIR), ("cloth_tilt", "witch-0.30", "witch+2.6", 0.30, ONE),
        ("fort_sea", "b3-0.20", "door-0.15", 0.36, AIR), ("oar_row", "b3-0.10", "door-0.15", 0.22, dict(loop=False, fade=0.1, fadein=0.05)),
        ("cell_night", "door-0.15", "c1-0.15", 0.26, AIR), ("key_lock", "key-0.10", "key+1.60", 0.50, ONE), ("keys_small", "door-0.10", "door+1.0", 0.22, ONE),
        ("sari_move", "coal-0.45", "coal+1.6", 0.24, ONE),
        ("cell_night", "c1-0.15", "c3-0.20", 0.32, AIR), ("coal_long", "c1-0.05", "second-0.45", 0.46, ONE), ("coal_draw", "second-0.45", "c2-0.10", 0.44, dict(loop=False, fade=0.3, fadein=0.002)),
        ("water_glide", "wet-0.75", "wet+2.0", 0.26, dict(loop=False, fade=0.5, fadein=0.3)), ("slow_drips", "c2-0.15", "c3-0.20", 0.28, AIR),
        ("sails_full", "full-1.22", "full+2.15", 0.72, ONE),
        ("ship_room", "c3-0.20", "f1-3.2", 0.20, dict(fade=0.4, fadein=1.2)), ("cell_night", "c3-0.20", "e5-0.10", 0.20, AIR),
        ("step_in", "step-0.05", "step+1.90", 0.60, ONE), ("ship_room", "e2-0.60", "out+0.4", 0.26, dict(fade=0.9, fadein=0.5)), ("sail_out", "out-0.10", "out+3.4", 0.46, ONE),
        ("fort_sea", "e5+0.40", "f1-0.25", 0.40, dict(fade=0.25, fadein=0.7)), ("porch_steps", "e5-0.05", "e5+0.95", 0.40, dict(loop=False, fade=0.15, fadein=0.01)),
        ("cell_night", "f1-0.25", "end", 0.32, AIR), ("keys_small", "mykey-0.25", "mykey+0.9", 0.34, ONE),
        ("iron_bolt", "f2_e-0.10", "f2_e+1.0", 0.55, ONE), ("coal_draw", "g2-0.20", "g2+2.4", 0.30, dict(loop=False, fade=0.4, fadein=0.002)),
        ("coal_ticks", "g3-0.10", "g3+2.9", 0.34, ONE), ("sails_full", "g5_e-0.70", "end", 0.30, dict(loop=False, fade=0.03, fadein=0.25, start=0.38)),
    ],
    sound=dict(drone=[("0", 0.30), ("b1-0.2", 0.06), ("b2-0.1", 0.34), ("b3", 0.20), ("c2", 0.32), ("full-0.2", 0.46), ("v1", 0.22), ("e1", 0.10), ("e5", 0.10), ("f1", 0.34), ("g1", 0.24), ("g4", 0.36), ("end", 0.30)],
               booms=[("witch", 0.40), ("full", 0.42), ("f2_e", 0.40)], heart=[], sting=[]),
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

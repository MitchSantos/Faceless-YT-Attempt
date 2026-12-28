"""Nightmare Minutes EP98, told: the last bus is empty, and every night the driver says it is full. Everybody who ever fell asleep on it is still sitting there. No gore, nobody dies, nobody is hurt.
Rule for the pictures: red is the bell button and its light, and nothing else. Amber is warm and sleepy, blue is cold and awake."""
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
    return (p, y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


SHOTS = (("0", "every1-0.25", "hook"), ("every1-0.25", "a2-0.20", "stop"), ("a2-0.20", "b1-0.25", "full"), ("b1-0.25", "foggy-0.75", "looked"), ("foggy-0.75", "round1-0.55", "foggy"), ("round1-0.55", "b2-0.25", "spot"),
         ("b2-0.25", "b3-0.22", "squash"), ("b3-0.22", "snoring-0.10", "ear"), ("snoring-0.10", "b4-0.25", "snore"), ("b4-0.25", "forhim-1.45", "sign"), ("forhim-1.45", "c1-0.25", "him"), ("c1-0.25", "popped-0.95", "snowed"),
         ("popped-0.95", "k1-0.15", "pop"), ("k1-0.15", "cloud-0.55", "excuse"), ("cloud-0.55", "k2-0.25", "cloud"), ("k2-0.25", "d1-0.25", "more"), ("d1-0.25", "awake1-0.95", "getin"), ("awake1-0.95", "d2-0.20", "awake"),
         ("d2-0.20", "soft-0.80", "warm"), ("soft-0.80", "slow-1.70", "soft"), ("slow-1.70", "d3-0.20", "slow"), ("d3-0.20", "snow2-0.60", "pinch"), ("snow2-0.60", "held-0.30", "neck"), ("held-0.30", "d4-0.25", "held"),
         ("d4-0.25", "d5-0.15", "lean"), ("d5-0.15", "e1-0.25", "hands"), ("e1-0.25", "button+0.42", "push"), ("button+0.42", "e2-0.25", "ding"), ("e2-0.25", "p1-0.15", "woke"), ("p1-0.15", "p2-0.12", "mystop"),
         ("p2-0.12", "f1-0.25", "sand"), ("f1-0.25", "snow3-1.35", "off"), ("snow3-1.35", "p3-0.20", "see"), ("p3-0.20", "k3-0.25", "year"), ("k3-0.25", "nobody2-0.35", "forty"), ("nobody2-0.35", "g1-0.25", "never"),
         ("g1-0.25", "always-0.75", "empty"), ("always-0.75", "g2-0.20", "room"), ("g2-0.20", "only2-0.55", "night"), ("only2-0.55", "end", "close"))


def shot(T, t):
    for a, b, w in SHOTS:
        if t < T(b) - 1e-6:
            return w, T(a), T(b)
    return SHOTS[-1][2], T(SHOTS[-1][0]), T(SHOTS[-1][1])


FL = 0.62
ROW = lambda i: -3.42 + 0.76 * i    # noqa: E731
HOOK = ((0.17, ROW(3) - 0.50, FL + 1.33), (-1.02, ROW(3) - 0.03, FL + 0.93), 21)
AISLE = ((0.02, -3.92, FL + 1.60), (0.0, 1.5, FL + 0.92), 19)


def _camera():
    from dstage import Clock
    T = Clock(dict(slug="noroom"))
    y3 = ROW(3)
    A = dict(
        hook=[("0", *HOOK), ("0.12", *HOOK), ("0.42", (0.03, ROW(3) - 0.95, FL + 1.42), (-0.60, ROW(3) + 0.9, FL + 0.95), 20), ("0.80", (0.01, -3.55, FL + 1.55), (-0.04, 1.5, FL + 0.90), 20), ("1", *AISLE)],
        stop=[("0", (-4.55, -9.7, 1.25), (-0.95, -4.35, 1.62), 25), ("1", (-4.25, -9.2, 1.28), (-0.95, -4.40, 1.62), 26)],
        full=[("0", (-0.86, -5.52, 1.66), (0.50, -5.02, 1.80), 27), ("1", (-0.76, -5.49, 1.67), (0.50, -5.02, 1.82), 29)],
        looked=[("0", (0.12, -2.75, FL + 1.24), (-0.42, -4.60, FL + 1.10), 33), ("1", (0.08, -2.95, FL + 1.26), (-0.44, -4.60, FL + 1.15), 35)],
        foggy=[("0", (-0.02, -3.30, FL + 1.38), (-1.22, -1.75, FL + 1.14), 23), ("1", (-0.02, -1.55, FL + 1.38), (-1.22, 0.00, FL + 1.14), 23)],
        spot=[("0", (-0.34, ROW(5) - 0.66, FL + 1.38), (-1.22, ROW(5) - 0.10, FL + 1.17), 30), ("lean1-0.10", (-0.58, ROW(5) - 0.46, FL + 1.33), (-1.22, ROW(5) - 0.12, FL + 1.22), 32), ("1", (-0.62, ROW(5) - 0.42, FL + 1.32), (-1.22, ROW(5) - 0.12, FL + 1.22), 33)],
        squash=[("0", (-0.24, ROW(4) - 0.50, FL + 1.24), (0.70, ROW(4) + 0.04, FL + 0.50), 23), ("1", (-0.14, ROW(4) - 0.46, FL + 1.12), (0.70, ROW(4) + 0.04, FL + 0.48), 24)],
        ear=[("0", (0.02, -3.62, FL + 1.30), (-0.40, -4.62, FL + 1.23), 34), ("1", (0.00, -3.70, FL + 1.30), (-0.40, -4.62, FL + 1.24), 36)],
        snore=[("0", (0.02, 5.10, FL + 1.66), (0.0, -2.0, FL + 1.02), 22), ("1", (0.02, 4.45, FL + 1.62), (0.0, -2.5, FL + 1.02), 23)],
        sign=[("0", (0.12, -2.55, FL + 1.52), (0.16, -4.55, FL + 1.62), 28), ("1", (0.12, -2.95, FL + 1.60), (0.14, -4.55, FL + 1.72), 32)],
        him=[("0", (0.02, -5.92, FL + 1.34), (0.66, -4.90, FL + 1.36), 27), ("1", (0.05, -5.86, FL + 1.36), (0.66, -4.90, FL + 1.37), 29)],
        snowed=[("0", (-3.55, -14.6, 1.42), (-0.75, -4.0, 1.85), 27), ("1", (-3.45, -13.4, 1.42), (-0.85, -4.0, 1.80), 28)],
        pop=[("0", (0.18, y3 - 0.47, FL + 1.18), (-0.80, y3 + 0.03, FL + 0.53), 22), ("1", (0.10, y3 - 0.46, FL + 1.12), (-0.84, y3 + 0.03, FL + 0.53), 23)],
        excuse=[("0", (-4.55, -6.76, 1.62), (-1.62, -5.66, 1.10), 24), ("1", (-4.45, -6.74, 1.62), (-1.72, -5.72, 1.08), 25)],
        cloud=[("0", (-3.55, -8.00, 1.60), (-2.25, 0.5, 1.00), 22), ("1", (-3.45, -7.15, 1.62), (-2.60, 1.5, 1.08), 25)],
        more=[("0", (-0.82, -5.52, 1.68), (0.50, -5.02, 1.82), 28), ("1", (-0.72, -5.48, 1.70), (0.50, -5.02, 1.84), 30)],
        getin=[("0", (0.42, y3 - 0.52, FL + 1.36), (-0.86, y3 + 0.0, FL + 0.82), 21), ("1", (0.36, y3 - 0.51, FL + 1.34), (-0.87, y3 + 0.0, FL + 0.84), 22)],
        awake=[("0", (-0.62, y3 - 1.34, FL + 1.64), (-0.94, y3 + 0.04, FL + 1.09), 31), ("1", (-0.68, y3 - 1.22, FL + 1.64), (-0.95, y3 + 0.04, FL + 1.10), 35)],
        warm=[("0", (-0.18, y3 - 0.40, FL + 0.40), (-1.04, y3 - 0.32, FL + 0.15), 26), ("1", (-0.24, y3 - 0.38, FL + 0.38), (-1.04, y3 - 0.31, FL + 0.15), 28)],
        soft=[("0", (0.40, y3 - 0.52, FL + 1.10), (-0.90, y3 - 0.02, FL + 0.76), 22), ("1", (0.32, y3 - 0.51, FL + 1.07), (-0.90, y3 - 0.02, FL + 0.77), 23)],
        slow=[("0", (0.14, -3.05, FL + 1.52), (-0.50, 0.4, FL + 1.00), 25), ("1", (0.10, -2.78, FL + 1.50), (-0.58, 0.2, FL + 1.03), 28)],
        pinch=[("0", (0.34, y3 - 0.30, FL + 1.32), (-0.88, y3 - 0.12, FL + 0.93), 26), ("1", (0.26, y3 - 0.29, FL + 1.31), (-0.88, y3 - 0.12, FL + 0.95), 28)],
        neck=[("0", (-0.50, y3 - 1.24, FL + 1.64), (-0.96, y3 + 0.03, FL + 1.10), 35), ("1", (-0.54, y3 - 1.16, FL + 1.63), (-0.96, y3 + 0.03, FL + 1.11), 37)],
        held=[("0", (-0.84, y3 - 1.22, FL + 1.58), (-0.96, y3 + 0.03, FL + 1.15), 50), ("1", (-0.88, y3 - 1.10, FL + 1.55), (-0.96, y3 + 0.03, FL + 1.15), 55)],
        lean=[("0", (-2.75, y3 - 0.95, 1.90), (-1.24, y3 - 0.12, 1.83), 34), ("1", (-2.30, y3 - 0.62, 1.88), (-1.24, y3 - 0.12, 1.85), 40)],
        hands=[("0", (-0.965, y3 - 0.10, FL + 1.22), (-0.97, y3 - 0.44, FL + 0.55), 21), ("1", (-0.965, y3 - 0.11, FL + 1.22), (-0.97, y3 - 0.46, FL + 0.60), 22)],
        push=[("0", (-0.66, y3 - 0.10, FL + 1.52), (-1.15, y3 - 0.50, FL + 1.35), 30), ("1", (-0.74, y3 - 0.17, FL + 1.50), (-1.17, y3 - 0.51, FL + 1.36), 34)],
        ding=[("0", (0.12, -2.75, FL + 1.62), (0.16, -4.55, FL + 1.80), 29), ("1", (0.12, -2.95, FL + 1.64), (0.16, -4.55, FL + 1.80), 31)],
        woke=[("0", (0.02, -3.92, FL + 1.52), (0.0, 1.5, FL + 0.66), 20), ("1", (0.02, -3.60, FL + 1.50), (0.0, 1.8, FL + 0.66), 20)],
        mystop=[("0", (0.16, ROW(8) - 0.50, FL + 1.40), (1.22, ROW(8) - 0.12, FL + 1.17), 23), ("1", (0.24, ROW(8) - 0.48, FL + 1.38), (1.22, ROW(8) - 0.12, FL + 1.18), 25)],
        sand=[("0", (-0.10, ROW(5) - 0.48, FL + 1.10), (0.52, ROW(5) + 0.02, FL + 0.53), 26), ("1", (0.00, ROW(5) - 0.42, FL + 1.02), (0.52, ROW(5) + 0.02, FL + 0.53), 29)],
        off=[("0", (-5.05, -5.95, 1.42), (-1.75, -5.02, 1.14), 25), ("1", (-5.20, -6.75, 1.62), (-1.95, -5.55, 1.08), 23)],
        see=[("0", (-3.3, -17.0, 2.55), (-0.9, -4.5, 1.30), 25), ("1", (-3.3, -19.4, 4.20), (-0.6, -5.5, 1.20), 25)],
        year=[("0", (-3.75, -10.75, 1.62), (-2.42, -8.70, 1.70), 34), ("1", (-3.66, -10.60, 1.62), (-2.42, -8.70, 1.72), 36)],
        forty=[("0", (-0.72, -5.62, 1.68), (0.52, -5.02, 1.83), 28), ("1", (-0.60, -5.58, 1.70), (0.52, -5.02, 1.85), 31)],
        never=[("0", (-0.86, y3 - 0.22, FL + 1.46), (-1.18, y3 - 0.51, FL + 1.38), 34), ("1", (-0.98, y3 - 0.33, FL + 1.43), (-1.18, y3 - 0.51, FL + 1.385), 42)],
        empty=[("0", (0.02, -3.92, FL + 1.55), (0.0, 1.5, FL + 0.95), 20), ("1", (0.02, -3.60, FL + 1.55), (0.0, 1.5, FL + 0.97), 21)],
        room=[("0", (0.0, ROW(4) - 1.55, FL + 1.93), (0.0, ROW(4) + 0.25, FL + 0.90), 21), ("1", (0.0, ROW(4) - 1.45, FL + 1.93), (0.0, ROW(4) + 0.25, FL + 0.90), 22)],
        night=[("0", (0.34, y3 - 0.53, FL + 1.34), (-0.94, y3 - 0.02, FL + 0.96), 22), ("1", (0.22, y3 - 0.51, FL + 1.33), (-1.00, y3 - 0.03, FL + 0.94), 21)],
        close=[("0", (0.22, y3 - 0.51, FL + 1.33), (-1.00, y3 - 0.03, FL + 0.94), 21), ("0.8", *HOOK), ("1", *HOOK)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        n0 = len(out)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") or k.startswith("0.") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 and w != "close" else ()))))
        for i in range(n0 + 1, len(out)):                       # inside a shot the camera turns the short way round
            k, p, y, *z = out[i]
            y0 = out[i - 1][2]
            while y - y0 > 180:
                y -= 360
            while y - y0 < -180:
                y += 360
            out[i] = (k, p, y, *z)
    return out


def build(st):
    import bpy
    import numpy as np
    import omnibus as M
    import birch as BI
    import nstage
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 4200
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as it is seen, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}

    def myself():
        p = M.me_(m)
        p.all = M.ghosted(p.objs())
        return p

    def lunch():
        e = M.H.empty("om_lbx")
        M.BZ.boxes("om_lb", [(M.tr((0, 0, 0.003)), (0.200, 0.140, 0.006)), (M.tr((-0.098, 0, 0.034)), (0.005, 0.140, 0.066)), (M.tr((0.098, 0, 0.034)), (0.005, 0.140, 0.066)), (M.tr((0, -0.068, 0.034)), (0.200, 0.005, 0.066)), (M.tr((0, 0.068, 0.034)), (0.200, 0.005, 0.066))], m["om_tin"], e)
        li = M.H.empty("om_lbl", e)
        li.location = (0, 0.070, 0.068)
        M.bx("om_lbt", (0, -0.070, 0.008), (0.206, 0.146, 0.016), m["om_tin"], li, 0.006), M.bx("om_lbh", (0, -0.070, 0.026), (0.060, 0.014, 0.020), m["om_leath"], li, 0.005)
        q = np.random.default_rng(3)                            # paper and what is left
        M.K.sheet("om_lbp", lambda u, v: (-0.088 + 0.176 * u, -0.058 + 0.116 * v, 0.012 + 0.010 * np.abs(np.sin(9 * u + 5 * v)) + 0.008 * np.sin(17 * v + 3 * u) ** 2), 26, 20, m["om_ivory"], e, 0.0)
        for i in range(17):
            M.SA.BY_ball("om_lbc", float(q.uniform(0.0022, 0.0052)), m["om_strap"] if i % 3 else m["om_camel"], e, 8, 6).location = (float(q.uniform(-0.07, 0.07)), float(q.uniform(-0.045, 0.045)), 0.030)
        return e, li

    def phone():
        import belfry as BE
        p = M.BA.man(m, "omp", 1.05, (0.470, 0.280, 0.200), "om_camel", "om_choc", "bz_hair2", "deacon", (((0.046, -0.056, -0.040), (0.0060, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.040), (-0.0060, -0.0030, 0.0010), 0.032)), 51)
        M.BA.nohat(p), M.TG.manhair(p, m, "bz_hair2", 9, 1)
        e = p.tel = M.H.empty("om_tel")                         # as big as a brick
        M.bx("om_te", (0, 0, 0), (0.062, 0.050, 0.240), m["om_ivory"], e, 0.010), M.bx("om_te2", (0, -0.027, 0.075), (0.048, 0.006, 0.050), m["om_dash"], e, 0.004), M.bx("om_te3", (0, -0.027, -0.085), (0.048, 0.006, 0.030), m["om_dash"], e, 0.004)
        for i in range(12):
            M.bx("om_tek", (-0.016 + 0.016 * (i % 3), -0.0275, 0.030 - 0.020 * (i // 3)), (0.011, 0.007, 0.012), m["om_dash"], e, 0.002)
        M.lathe("om_tea", [(0.0001, 0.330), (0.006, 0.326), (0.008, 0.20), (0.010, 0.118), (0.0001, 0.118)], m["om_rub"], e, (0.020, 0.008, 0), 16, False)
        p.telo = [o for o in M.fam(e) if o.type != "EMPTY"]
        p.all = BE.objs_(p)
        return p
    st.make = dict(
        bus=lambda: M.Bus(m), street=lambda: M.Street(m), me=myself, drv=lambda: M.drv_(m), phone=phone, folk=lambda: M.Folk(m, 26), lunch=lunch,
        arm=lambda: M.sleeve(m, "om_arm", 1), arl=lambda: M.sleeve(m, "om_arl", -1), snow=lambda: __import__("rime").Snowing(m), puffs=lambda: M.E.Puffs("om_puf", 12, True), dust=lambda: M.BA.Flocks("om_du", 500, m["om_dust2"], 0.0022, 8),
        ball=lambda: M.CN.heap("om_sbl", m["om_snow"], None, (0, 0, -0.006), (0.030, 0.027, 0.030), 3.0))
    m["om_dust2"] = M.D.mat("om_dust2", (0.560, 0.480, 0.360), 1.0)
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    st.pas = M.BZ.lamp("om_pas", "AREA", (0.70, 0.83, 1.0), 0.0, 0.5)
    for q in (*st.area, st.pas):
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = {k: BI.words("noroom", (k,)) for k in ("a2", "k2", "k3", "p3")}
    q = np.random.default_rng(98)
    st.rng, st.du = q.random((400, 6)), q.normal(size=(500, 3))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 40
    calm()
    return sc


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


COLD, WARM, PALE = (0.62, 0.78, 1.0), (1.0, 0.68, 0.38), (0.92, 0.92, 1.0)
SPEED = 6.5                                                     # metres a second on the road
STEP = 0.62


def leaving(i, rnd):
    """The way of the i-th person who gets off: points (x, y) from the door out into the street, and the pace."""
    k = i % 5
    a = rnd[i]
    if k == 0:                                                  # down the pavement toward us
        P = [(-2.35 - 0.7 * a[0], -5.4), (-2.6 - 1.0 * a[0], -9.0), (-2.7 - 1.2 * a[1], -16.0), (-2.9 - 0.8 * a[1], -30.0)]
    elif k == 1:                                                # up the pavement
        P = [(-2.5 - 0.5 * a[0], -4.6), (-2.9 - 0.8 * a[0], -1.5), (-2.8 - 1.1 * a[1], 8.0), (-2.8, 24.0)]
    elif k == 2:                                                # across, in front of the bus
        P = [(-2.20, -5.9 - 0.5 * a[0]), (-1.5, -8.0 - 1.4 * a[0]), (1.5, -10.0 - 3.0 * a[1]), (6.9, -11.0 - 4.0 * a[1]), (7.6, -25.0)]
    elif k == 3:                                                # down the middle of the road, arms swinging: there are no cars
        P = [(-2.20, -6.3), (-1.3, -9.2 - a[0]), (0.6 + 1.6 * a[0], -14.0), (1.0 + 2.0 * a[1], -30.0)]
    else:
        P = [(-2.6 - 0.4 * a[0], -5.6), (-3.3, -8.6), (-3.9 + 0.3 * a[1], -11.5 - 2 * a[0]), (-3.7, -24.0)]
    return [(-0.55, -4.95), (-1.05, -4.95), (-1.70, -4.98 + 0.06 * a[2])] + P, 1.12 + 0.28 * a[3]


def animate(st, f):
    import bpy
    import birch as BI
    import numpy as np
    import omnibus as M
    from mathutils import Matrix, Vector as V3
    PI, S, C = math.pi, math.sin, math.cos
    tr, rot = Matrix.Translation, Matrix.Rotation
    T, t = st.T, f["t"]
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = V3(f["cam"].translation)
    sc, m, B = st.sc, st.m, M.B

    def need(k):
        if k not in st.got:
            st.got[k] = st.make[k]()
            calm()
        return st.got[k]
    F = lambda k, p, q, size, e, col=(1, 1, 1): fill(st, k, p, q, size, e, col)    # noqa: E731
    gone = lambda p: p.pose(M.FAR, dict(lids=1, smile=0, jaw=0, gaze=(0, 0)))    # noqa: E731

    def nophone(q):
        gone(q)
        q.tel.matrix_world = M.FAR

    def nome(q):
        q.hide()
        M.muffs(q, 0.0)
        M.fade(q.all, 0.0)
        q.snowh.hide_render = q.snowh.hide_viewport = False

    def noarm(q):
        q.place()
        M.fade(q.gh, 0.0)
        q.h.set((0.35, 0.40, 0.46, 0.52), 0.25)
    away = dict(bus=lambda q: None, street=lambda q: q.prints.set(), me=nome, drv=gone, phone=nophone, folk=lambda q: q.set(), lunch=lambda q: setattr(q[0], "matrix_world", M.FAR), arm=noarm, arl=noarm, snow=lambda q: q.set(),
                puffs=lambda q: q.hide(), dust=lambda q: q.set(), ball=lambda q: setattr(q, "matrix_world", M.FAR))
    b, s_ = need("bus"), need("street")
    rung, over = t > T("button+0.05"), t > T("bell+0.3")
    b.bell(0.0, 1.0 if rung else 0.0, 1.0 if rung and not over else 0.0)      # the red button: every picture says for itself how it looks
    for k, q in st.got.items():
        away[k](q)
    for q in (*st.area, st.pas):
        q.data.energy = 0.0
    st.sun.data.energy = 0.0
    m["_heat"].default_value, m["_glass"].default_value = 0.8, 0.04
    blink = lambda s=0.0, per=3.3: max(0.0, 1 - abs(((t + s) % per) - 1.6) / 0.085)    # noqa: E731
    lips = lambda k: BI.talk(st.says[k], t)    # noqa: E731
    mix = lambda a, c, k: tuple(x + (y - x) * k for x, y in zip(a, c))    # noqa: E731
    snow = t > T("c1-0.25")

    # ---- the light
    def night(x=0.45, amb=0.55):
        st.sky((0.060, 0.092, 0.180) if snow else (0.045, 0.070, 0.140), (0.010, 0.018, 0.050), 1.0), BI.mist((0.045, 0.070, 0.135))
        st.amb.default_value, sc.view_settings.exposure = amb, x

    def riding(on=1.0, seed=0.0, fogl=1.5, x=0.55, amb=0.60, k=1.0, **kw):
        """Inside, on the road (on 1) or standing (0)."""
        night(x, amb)
        d = SPEED * (t + seed) * on
        b.set(True, 0.0, t, 0.12 + 0.88 * on, k)
        s_.set(snow, 1.0, -14.0 + SPEED * u * on, True, 0.0, only=())
        m["_drive"].default_value, m["_fogl"].default_value = -d % 90.0, fogl * (0.35 + 0.65 * on)
        m["_fogin"].default_value, m["_fogout"].default_value = 0.30, 0.62
        if on:                                                  # a street lamp goes by every nine metres
            q = (d % 9.0) - 4.5
            st.pas.data.energy, st.pas.data.color = 150.0 * C(PI * q / 9.0) ** 2, COLD
            p = V3((-3.1, -1.1 + 1.35 * q, 3.7))
            st.pas.matrix_world = tr(p) @ (V3((-0.4, -1.1 + 0.4 * q, 1.5)) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        b.breath(t, **kw)

    def outside(x=0.50, amb=0.55, door=1.0, y=0.0, head=0.25, lamps=1.0, only=(0, 1, 2), k=1.0, **kw):
        night(x, amb)
        b.set(True, door, t, 0.10, k, y, head=head)
        s_.set(snow, lamps, 0.0, True, y, only=only)
        m["_drive"].default_value, m["_fogl"].default_value = 2.0, 0.5
        m["_fogin"].default_value, m["_fogout"].default_value = 0.30, 0.62
        b.breath(t, **kw)

    def flakes(k=1.0, near=1.0):
        need("snow").set(f["cam"], t, k, near=near)

    # ---- the seats: K for all, breathing
    def heavy(k=1.0, amp=0.07, mine=None, skip=()):
        L = [k - amp * (0.5 + 0.5 * S(2 * PI * t / 3.1 + 0.55 * (i // 4) + 1.3 * (i % 4 > 1) + 0.7 * (i % 2))) for i in range(52)]
        for i in skip:
            L[i] = 0.0
        if mine is not None:
            L[12] = mine
        b.seats.set(L)

    def spring(a, k0=1.0):
        """A cushion lets go at the second a."""
        if t < a:
            return k0
        q = t - a
        return -0.45 * math.exp(-4.2 * q) * C(2 * PI * 3.1 * q) if q > 0.05 else k0 * (1 - q / 0.05) - 0.45 * q / 0.05

    # ---- people
    def hand(Mk, p, F_, n):
        R = Mk.to_3x3().normalized()
        return B.grip(Mk @ V3(p), (R @ V3(F_)).normalized(), (R @ V3(n)).normalized())

    def kid(x, y, a, z=None, hands=None, signs=("rest", "rest"), lean=0.0, sit=False, **kw):
        p = need("me")
        z = (M.gz(x, y) - 0.03 if snow else M.WALK * (x < M.KERB)) if z is None else z
        Mk = tr((x, y, z + (p.off if sit else 0.0))) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
        for h, q in zip(p.g.hands, signs):
            h.sign(q)
        H_ = tuple(None if q is None else q if isinstance(q, Matrix) else hand(Mk, *q) for q in (hands or (None, None)))
        kw.setdefault("face", {})
        fc = dict(lids=1 - blink(0.4), smile=0.15, jaw=0.0, gaze=(0, 0))
        fc.update(kw.pop("face"))
        (p.sit if sit else p.stand)(x, y, a, z=z, hands=H_, face=fc, lean=lean, **kw)
        return p, Mk
    LAP = [((-0.105, -0.255, 0.792), (0.30, -0.95, -0.10), (0.05, -0.08, -1.0)), ((0.105, -0.255, 0.792), (-0.30, -0.95, -0.10), (-0.05, -0.08, -1.0))]

    def seated(sink=0.0, dx=0.0, hands=None, signs=("open", "open"), i=3, j=0, **kw):
        """Me on a seat of the bus."""
        c = M.seat(i, j)
        return kid(c.x + dx, c.y + 0.055, 0.0, FL + 0.46 - 0.365 - sink, hands or LAP, signs, sit=True, **kw)

    def driver(yaw=0.0, right=None, left=None, face=None, twist=0.0, lean=0.05, tilt=0.0, sh=None):
        q = need("drv")
        X = tr((M.DRV.x, M.DRV.y + 0.06, FL + 0.015))
        h = []
        for i, (a, wr) in enumerate(((PI - 0.55, right), (0.55, left))):
            if wr is None:
                p, d = M.rim(a)
                h.append(M.clench(q.g.hands[i], p, d, V3((0.0, -0.75, 0.66)), -1 if i == 0 else 1, 1.04))
            else:
                h.append(hand(X, *wr[0]))
                q.g.hands[i].set(*wr[1])
        fc = dict(lids=0.74 * (1 - blink(0.9)), smile=0.12, jaw=0.0, gaze=(0, 0), yaw=yaw)
        fc.update(face or {})
        q.pose(X, fc, True, drop=0.262, feet=((-0.12, -0.42, -0.02, 0), (0.12, -0.42, -0.02, 0)), knees=(0.10, 0.10), hands=tuple(h), twist=0.40 * yaw + twist, lean=lean, hint=(0.85, 0.30, -0.65), tilt=tilt)
        return q, X

    def cloud(L, col=(0.50, 0.60, 0.80)):
        """Breath in the cold: L of (place, radius, how thick)."""
        q = need("puffs")
        for i, (p, r, a) in enumerate(L[:12]):
            q.set(i, p, cam, r, a, col, 7.3 * i + 0.4 * t)

    def breathe(at, d, per=2.3, off=0.0, k=1.0, g=1.0):
        """Little clouds out of a mouth at `at` toward d."""
        L = []
        for n in range(2):
            q = ((t + off) / per + 0.5 * n) % 1.0
            if q < 0.62:
                e = q / 0.62
                L.append((V3(at) + V3(d) * (0.06 + 0.26 * e ** 0.7) + V3((0, 0, 0.05 * e)), g * (0.035 + 0.085 * e), 0.20 * k * S(PI * e) ** 0.8))
        return L

    def dust(c, a, n=260, r=0.16, up=0.35, life=1.1):
        """Out of a cushion."""
        q = t - a
        if not 0 < q < life:
            return
        v = st.du[:, :3]
        P = np.empty((500, 3))
        P[:, 0], P[:, 1] = c.x + v[:, 0] * r * (0.45 + 0.75 * q), c.y + v[:, 1] * r * (0.45 + 0.75 * q)
        P[:, 2] = c.z + np.abs(v[:, 2]) * up * (1 - np.exp(-4.5 * q)) * 0.55 - 0.16 * q * q
        P[n:] = (0, 0, -500)
        P[np.arange(500) > n * (1 - (q / life) ** 2)] = (0, 0, -500)
        need("dust").set(P)
    print_ = lambda x, y, a, s, k=1.0: (tr((x + s * 0.085 * C(a), y + s * 0.085 * S(a), M.gz(x, y) + 0.006 + M.GTnoise(x, y))) @ rot(a + PI, 4, "Z"), k)    # noqa: E731

    def walkers(L, far=0.0, lvl=True):
        """L: (number, who, second of the first step). Everybody is seen from the shoes up as soon as they are out in the snow; prints behind them."""
        out, pr, br = [], [], []
        for i, who, a in L:
            P, v = leaving(i, st.rng)
            s = (t - a) * v
            if s <= 0:
                continue
            c = _way(i, P)
            if s >= c[-1][0]:
                continue
            j = max(1, next(k for k, q in enumerate(c) if q[0] >= s))
            (sa, xa, ya), (sb, xb, yb) = c[j - 1], c[j]
            k = (s - sa) / max(1e-6, sb - sa)
            x, y = xa + (xb - xa) * k, ya + (yb - ya) * k
            (_, xc, yc), (_, xd, yd) = c[max(0, j - 4)], c[min(len(c) - 1, j + 4)]
            an = math.atan2(xd - xc, -(yd - yc))
            z = float(np.interp(-x, (0.60, 0.74, 0.80, 1.02, 1.30, 1.62, 1.95), (FL, FL, 0.40, 0.33, 0.16, M.gz(-1.62, y), M.gz(-1.95, y)))) if s < 1.6 else M.gz(x, y)
            up = z - 0.10 + 2.6 * ease(s, 0.95, 2.25) if lvl else 99.0
            out.append((who, s / (M.Folk.STRIDE * (0.66 if who == 6 else 1.0)), tr((x, y, z - 0.012)) @ rot(an, 4, "Z"), up if s < 2.4 else 99.0, 0.0))
            n = int(s / STEP)
            for k in range(2, n + 1):
                q = next(e for e in c if e[0] >= k * STEP - 0.02)
                e = next((e for e in c if e[0] >= q[0] + 0.2), c[-1])
                if abs(q[1]) > 1.45:
                    pr.append(print_(q[1], q[2], math.atan2(e[1] - q[1], -(e[2] - q[2])), 1 if k % 2 else -1, 0.62 if who == 6 else 0.95))
        need("folk").set(out)
        s_.prints.set(pr[-300:])
        return out

    hero, wide = (0.0, 0.0, 1.5), 1.0
    lunchm = None

    # ================================================================ the empty bus
    if w == "hook":
        riding(1.0, 3.0, puls=0.0)
        heavy()
        hero, wide = V3((-1.0, ROW(3), FL + 1.0)).lerp(V3((0, 0.2, FL + 0.9)), ease(u, 0.3, 2.0)), 0.7
    elif w == "stop":
        outside(only=(0, 2))
        heavy()
        lk = ease(t, T("full1") - 0.55, T("full1") - 0.05)
        p, Mk = kid(-2.02, -5.02, 1.45, nod=-0.20, head=-0.08, tilt=0.10 * lk, face=dict(smile=0.1))
        driver(-0.90, face=dict(nod=0.06))
        cloud(breathe(p.h.head.matrix_world.translation + V3((0.10, 0, -0.05)), (0.9, 0.1, 0.1)))
        F(0, (-4.4, -7.6, 3.2), (-2.0, -5.0, 1.0), 1.2, 42, COLD)
        hero, wide = (-1.9, -5.0, 1.3), 0.5
    elif w in ("full", "more", "forty"):
        outside(0.52, 0.55, only=(0, 2))
        heavy(mine=0.0 if w != "full" else None, skip=() if w != "forty" else range(52))
        j = 0.62 * lips(dict(full="a2", more="k2", forty="k3")[w])
        kw, fc, yaw = {}, dict(jaw=j, nod=0.05, gaze=(-4, -6)), -0.92
        if w == "full":                                         # the flat of the hand: sorry
            k = ease(t, T("sorry") - 0.10, T("sorry") + 0.28) * (1 - 0.55 * ease(t, T("room1") + 0.42, T("room1") + 0.95))
            kw["right"] = ((V3((-0.240, -0.330, 0.72)).lerp(V3((-0.330, -0.315, 0.955)), k), V3((-0.10, -0.92, 0.30)).lerp(V3((-0.16, -0.14, 0.97)), k), V3((0.1, 0.1, -1.0)).lerp(V3((-0.93, -0.30, -0.10)), k)), ((0.14, 0.12, 0.14, 0.20), 0.20))
            fc.update(smile=-0.05)
            yaw += 0.10 * S(2 * PI * 1.35 * (t - T("room1"))) * ease(t, T("room1") - 0.12, T("room1") + 0.05) * (1 - ease(t, T("room1") + 0.75, T("room1") + 1.1))
        elif w == "more":                                       # the thumb over the shoulder
            k = ease(t, T("room2") - 0.05, T("room2") + 0.35)
            q = 0.035 * S(2 * PI * 2.2 * (t - T("more"))) * ease(t, T("more") - 0.1, T("more")) * (1 - ease(t, T("more") + 0.5, T("more") + 0.8))
            kw["right"] = ((V3((-0.240, -0.330, 0.72)).lerp(V3((-0.300, -0.235 + q, 1.010)), k), V3((-0.05, -0.90, 0.35)).lerp(V3((0.66, -0.52, 0.35)), k), V3((0.1, 0.1, -1.0)).lerp(V3((-0.64, -0.66, 0.20)), k)), ((1.30 * k + 0.1, 1.36 * k + 0.1, 1.40 * k + 0.1, 1.44 * k + 0.1), 0.25 * (1 - k)))
            fc.update(smile=0.42)
            fc["nod"] = 0.05 + 0.10 * ease(t, T("more") + 0.30, T("more") + 0.55) * (1 - ease(t, T("more") + 0.6, T("more") + 0.9))
        else:
            fc.update(smile=0.40 + 0.15 * ease(u, 0.8, 1.6), nod=0.02)
            fc["lids"] = 0.80 * (1 - blink(0.5, 2.1))
        driver(yaw, face=fc, **kw)
        F(0, (-0.75, -5.75, 2.02), (0.5, -5.0, 1.95), 0.5, 13, WARM)
        F(1, (-2.2, -5.6, 2.1), (0.5, -5.0, 1.9), 0.8, 20, COLD)
        hero, wide = (0.42, -5.02, 2.02), 0.8
    elif w == "looked":
        riding(0.0, puls=0.3)
        heavy()
        k = ease(u, 0.15, 0.85)
        p, Mk = kid(-0.62 + 0.10 * k, -4.72, PI - 0.05, FL, hands=[((-0.190, -0.200, 1.02), (0.20, -0.55, 0.80), (0.95, -0.1, -0.2)), None], tilt=-0.16 * k, head=0.10 - 0.16 * k, nod=0.02, lean=0.05 * k, face=dict(lids=1.08 - blink(0.9), smile=0.0, gaze=(4, 0)))
        driver(0.25)
        F(0, (0.35, -3.4, FL + 1.85), (-0.5, -4.7, FL + 1.2), 0.5, 20, WARM)
        hero, wide = (-0.52, -4.65, FL + 1.28), 0.8
    elif w == "foggy":
        riding(0.0, puls=0.55, fogl=2.4)
        heavy()
        hero, wide = (-1.2, cam.y + 1.6, FL + 1.2), 0.5
    elif w == "spot":
        c = ease(t, T("lean1") - 0.02, T("lean1") + 0.35) * (1 - ease(t, T("lean1") + 0.75, T("lean1") + 1.35))
        riding(0.0, puls=0.0, fogl=2.4)
        heavy()
        b.fog[5]["puls"], b.fog[5]["spot"] = 1.15 * c, 0.125    # something breathes on the glass
        b.fog[5].update_tag()
        hero, wide = (-1.24, ROW(5) - 0.13, FL + 1.24), 0.8
    elif w == "squash":
        riding(0.0)
        heavy(1.0, 0.16)
        F(0, (-0.5, ROW(4) - 0.4, FL + 1.9), (0.8, ROW(4), FL + 0.5), 0.4, 9, WARM)
        hero, wide = (0.62, ROW(4), FL + 0.45), 0.9
    elif w == "ear":
        riding(0.0, puls=0.5)
        heavy()
        k = ease(t, T("whole") - 0.05, T("whole") + 0.45)
        g = V3((0.128, -0.020, 1.408)).lerp(V3((0.165, -0.030, 1.445)), k)                                      # her left muff
        p, Mk = kid(-0.40, -4.66, PI + 0.05, FL, hands=[None, (g + V3((0.050, -0.030, -0.118)), (-0.20, 0.10, 0.96), (-0.97, 0.05, -0.2))], signs=("rest", "hang"), hint=(0.85, 0.25, -0.5), head=0.18 * k, tilt=0.10 * k, face=dict(lids=1.0 + 0.16 * k - blink(1.1), smile=-0.05, gaze=(5 * k, 0)))
        M.muffs(p, k, 1)
        driver(0.1)
        F(0, (0.6, -3.5, FL + 1.9), (-0.4, -4.6, FL + 1.25), 0.5, 12, WARM)
        hero, wide = (-0.40, -4.55, FL + 1.28), 0.9
    elif w == "snore":
        riding(0.0, puls=1.25, fogl=2.0)
        heavy(1.0, 0.30)
        p, Mk = kid(-0.05, -4.30, PI, FL, hands=[None, ((0.215, -0.050, 1.325), (-0.20, 0.10, 0.96), (-0.97, 0.05, -0.2))], signs=("rest", "hang"), hint=(0.85, 0.25, -0.5), face=dict(lids=1.2 - blink(0.1), jaw=0.25))
        M.muffs(p, 1.0, 1)
        driver(0.0)
        hero, wide = (0.0, 1.0, FL + 1.0), 0.5
    elif w in ("sign", "ding"):
        r = w == "ding"
        riding(1.0 if r else 0.0, 1.0)
        heavy()
        k = ease(u, 0.05, 0.22) if r else 0.0
        driver(0.0, lean=0.05 - 0.10 * k, face=dict(nod=0.18 * (1 - k) - 0.10 * k))
        if r:
            b.bell(0.0, 1.0, 1.0)
        F(0, (0.2, -3.3, FL + 2.0), (0.14, -4.6, FL + 1.85), 0.5, 5.0 if r else 9.0, WARM)
        hero, wide = (0.14, -4.55, FL + 1.86), 0.7
    elif w == "him":
        riding(0.0)
        heavy()
        k = ease(u, 0.35, 0.95) * (1 - ease(u, 1.75, 2.35))      # a yawn as big as the bus
        G_ = ((V3((-0.240, -0.330, 0.72)).lerp(V3((-0.085, -0.300, 1.055)), k), V3((-0.05, -0.90, 0.35)).lerp(V3((0.55, -0.05, 0.80)), k), V3((0.1, 0.1, -1.0)).lerp(V3((0.40, 0.90, -0.10)), k)), ((0.20, 0.22, 0.26, 0.30), 0.25))
        q = ease(u, 0.0, 0.35) * (1 - ease(u, 2.4, 2.9))
        driver(-0.34, right=G_ if q > 0.02 else None, face=dict(jaw=1.55 * k, lids=0.62 * (1 - k) + 0.05, nod=-0.10 * k, smile=0.0), lean=0.05 - 0.10 * k)
        F(0, (-0.35, -5.75, FL + 1.95), (0.62, -4.95, FL + 1.4), 0.5, 11, WARM), F(1, (1.0, -6.05, FL + 1.6), (0.62, -4.95, FL + 1.4), 0.5, 4.5, COLD)
        hero, wide = (0.60, -5.05, FL + 1.40), 0.9
    # ================================================================ snow
    elif w == "snowed":
        k = min(1.0, u / max(0.1, t1 - t0 - 0.25))
        y = 7.4 * (1 - k) ** 1.7
        outside(0.50, 0.55, 0.0, y, 1.0 - 0.7 * k, only=(0, 2, 3))
        heavy()
        kid(-2.45, -6.05, 2.75, nod=0.02, head=0.30, face=dict(lids=1 - blink(0.4), smile=0.2))
        need("me")
        driver(0.0)
        flakes(1.0, 1.2)
        cloud(breathe((-2.36, -5.92, 1.38), (0.3, 0.9, 0.1), k=1.2))
        F(0, (-4.6, -9.6, 4.0), (-2.4, -6.0, 1.0), 1.4, 46, COLD)
        hero, wide = (-2.0, -5.6, 1.3), 0.4
    elif w == "pop":
        riding(0.0)
        a = T("popped") + 0.02
        heavy(mine=spring(a))
        dust(M.seat(3, 0), a)
        F(0, (-0.2, ROW(3) - 0.9, FL + 1.95), (-0.95, ROW(3), FL + 0.55), 0.4, 10, WARM)
        hero, wide = (-0.95, ROW(3), FL + 0.50), 1.0
    elif w == "excuse":
        outside(0.52, 0.55, 1.0, only=(0, 2))
        heavy(mine=0.0)
        k = ease(t, T("k1") + 0.05, T("k1") + 0.55)
        a = a_out = T("k1") + 0.10
        # somebody comes down the steps: a breath, then two prints
        wx = float(np.interp(t, (a, a + 0.9, a + 1.6, a + 2.6), (-0.70, -1.15, -1.72, -2.35)))
        wz = float(np.interp(-wx, (0.70, 1.15, 1.72), (FL, 0.33, M.gz(-1.8, -5)))) + 1.48
        L = breathe((wx - 0.08, -4.95, wz), (-0.8, 0.1, 0.02), 1.35, 1.35 - (a % 1.35), 3.6, 2.0) if t > a else []
        p, Mk = kid(-1.86 - 0.10 * k, -6.02 - 0.34 * k, PI - 0.30 - 0.15 * k, nod=-0.10, head=-0.25 + 0.55 * ease(t, a_out, a_out + 1.2), lean=-0.06 * k, face=dict(lids=1.0 + 0.2 * k - blink(1.2), jaw=0.30 * k, smile=0.0))
        cloud(L)
        pr = [print_(-1.80, -5.02, -1.45, -1)] if t > a + 1.62 else []
        s_.prints.set(pr + ([print_(-2.32, -4.86, -1.70, 1)] if t > a + 2.12 else []))
        flakes(0.8, 1.5)
        F(0, (-4.3, -8.0, 3.2), (-2.1, -5.2, 1.2), 1.2, 40, COLD)
        hero, wide = (-2.2, -5.3, 1.3), 0.6
    elif w == "cloud":
        outside(0.52, 0.55, 1.0, only=(0, 1, 2))
        heavy(mine=0.0)
        # up the pavement: prints that come by themselves, a cloud over them; under the far lamp somebody in a plum coat
        a, v = t0 - 0.9, 1.75
        way = [(-1.80, -5.02), (-2.35, -4.80), (-2.90, -4.20), (-3.05, -3.40), (-3.02, 2.0), (-2.90, 12.0)]
        c = _line(way)
        s = (t - a) * v + 0.3
        pr = []
        for k in range(0, int(s / STEP) + 1):
            q = next(e for e in c if e[0] >= k * STEP)
            e = next((e for e in c if e[0] >= q[0] + 0.2), c[-1])
            pr.append(print_(q[1], q[2], math.atan2(e[1] - q[1], -(e[2] - q[2])), 1 if k % 2 else -1))
        s_.prints.set(pr)
        q = next(e for e in c if e[0] >= s)
        k = ease(q[2], 1.9, 4.2)                                # out of the light of the bus into the light of the lamp
        cloud([(p_, r_, a_ * (1 - 0.6 * k)) for p_, r_, a_ in breathe((q[1], q[2] + 0.10, M.gz(q[1], q[2]) + 1.50), (0, 0.8, 0.05), 1.25, 0.0, 3.8, 2.2)])
        need("folk").set([(3, s / M.Folk.STRIDE, tr((q[1], q[2], M.gz(q[1], q[2]) - 0.01)) @ rot(PI, 4, "Z"), M.gz(q[1], q[2]) - 0.1 + 2.3 * k, 0.0)] if k > 0.01 else [])
        kid(-2.12, -6.02, PI - 0.45 - 0.10 * ease(u, 0.2, 1.2), nod=0.02, head=0.30, face=dict(lids=1.1, jaw=0.2))
        flakes(0.8, 1.6)
        F(0, (-3.9, -7.6, 3.4), (-2.6, -3.0, 0.5), 1.4, 36, COLD)
        hero, wide = (-2.8, -1.6, 0.8), 0.5
    # ================================================================ four minutes
    elif w == "getin":
        riding(1.0, 0.0, puls=0.5)
        k = t - t0
        z = 0.055 * math.exp(-3.4 * k) * abs(C(2 * PI * 1.25 * k)) if k < 1.6 else 0.0
        heavy(mine=0.45 - 4.0 * z)
        seated(0.012 - z, signs=("rest", "rest"), nod=0.05, head=-0.15, face=dict(smile=0.35, gaze=(-3, 0)))
        F(0, (0.35, ROW(3) - 0.8, FL + 1.95), (-0.95, ROW(3), FL + 0.9), 0.5, 13, WARM)
        hero, wide = (-0.90, ROW(3) - 0.05, FL + 1.05), 0.9
    elif w == "awake":
        riding(1.0, 1.0, puls=0.8)
        heavy(mine=0.45)
        seated(0.012, head=0.12 * S(2.6 * t), face=dict(lids=1.30, smile=-0.05, gaze=(7 * S(2.6 * t), 0)))
        F(0, (-0.45, ROW(3) - 1.0, FL + 1.95), (-0.95, ROW(3), FL + 1.15), 0.4, 9, WARM)
        hero, wide = (-0.95, ROW(3) - 0.05, FL + 1.17), 0.9
    elif w == "warm":
        riding(1.0, 2.0)
        heavy(mine=0.45)
        seated(0.012)
        m["_heat"].default_value = 1.7 + 0.25 * S(2.1 * t)
        F(0, (-1.02, ROW(3) - 0.20, FL + 0.30), (-0.95, ROW(3) - 0.32, FL + 0.10), 0.3, 2.6, (1.0, 0.42, 0.12)), F(1, (-0.1, ROW(3) - 0.6, FL + 0.9), (-0.95, ROW(3) - 0.3, FL + 0.15), 0.4, 3.0, WARM)
        hero, wide = (-0.95, ROW(3) - 0.33, FL + 0.16), 1.0
    elif w == "soft":
        riding(1.0, 0.5, puls=0.5)
        k = ease(u, 0.1, 1.5)
        heavy(mine=0.45 + 0.45 * k)
        seated(0.012 + 0.030 * k, signs=("rest", "rest"), nod=0.05 + 0.08 * k, tilt=0.05 * k, face=dict(lids=1.0 - 0.38 * k - blink(1.0), smile=0.30 + 0.2 * k))
        F(0, (0.35, ROW(3) - 0.9, FL + 1.95), (-0.95, ROW(3), FL + 0.8), 0.5, 13, WARM)
        hero, wide = (-0.90, ROW(3) - 0.05, FL + 1.0), 0.8
    elif w == "slow":
        riding(1.0, 1.5, puls=1.25)
        heavy(1.0, 0.30, 0.9)
        k = (u / 1.55) % 1.0                                    # nodding off, and up again
        n = ease(k, 0.0, 0.80) * (1 - ease(k, 0.84, 0.95))
        seated(0.040, signs=("rest", "rest"), nod=0.08 + 0.42 * n, face=dict(lids=max(0.0, 0.72 - 0.78 * n), smile=0.15))
        F(0, (0.2, ROW(3) - 1.3, FL + 1.95), (-0.95, ROW(3), FL + 1.0), 0.5, 9, WARM)
        hero, wide = (-0.90, ROW(3) - 0.05, FL + 1.1), 0.6
    elif w == "pinch":
        riding(1.0, 0.2, puls=0.5)
        heavy(mine=0.85)
        k = ease(t, T("pinched") - 0.20, T("pinched") + 0.08)
        o = ease(t, T("pinched") + 0.05, T("pinched") + 0.20) * (1 - 0.6 * ease(t, T("pinched") + 0.7, T("pinched") + 1.1))
        # my left hand takes hold of my right sleeve
        H_ = [((-0.120, -0.320, 1.030), (0.70, -0.68, 0.20), (0.10, 0.10, -0.98)), (V3((0.14, -0.330, 0.98)).lerp(V3((-0.045, -0.315, 1.118)), k), (-0.96, 0.16, -0.12), (0.08, 0.30, -0.95))]
        seated(0.034, 0.0, H_, ("rest", "hang"), hint=(0.75, 0.25, -0.6), nod=0.12 - 0.10 * o, head=-0.10, lean=-0.03 * o, face=dict(lids=0.55 + 0.75 * o, jaw=0.70 * o, smile=-0.25 * o))
        F(0, (0.35, ROW(3) - 0.9, FL + 1.95), (-0.95, ROW(3), FL + 0.9), 0.5, 13, WARM)
        hero, wide = (-0.92, ROW(3) - 0.12, FL + 1.05), 0.9
    elif w == "neck":
        riding(1.0, 0.7, puls=0.5)
        heavy(mine=0.85)
        a = T("snow2")
        k, o = ease(t, a - 0.45, a + 0.05), ease(t, a + 0.10, a + 0.28)
        # out of the hood, over the shoulder, into the collar
        q = V3((-0.150, 0.060, 1.330)).lerp(V3((-0.085, -0.135, 1.292)), k) + V3((-0.06, -0.03, 0.05)) * S(PI * k)
        sh = 0.018 * S(2 * PI * 9 * t) * o * math.exp(-2.2 * max(0, t - a - 0.2))
        p, Mk = seated(0.034, 0.0, [(q + V3((-0.095, -0.040, 0.020)), (0.86, 0.10, -0.30), (0.10, 0.62, -0.60)), LAP[1]], ("hang", "rest"), hint=(0.90, 0.25, 0.10), head=-0.12 * (1 - o) + sh, nod=0.10 - 0.18 * o, tilt=0.08 * (1 - o), lean=0.03 * o, face=dict(lids=0.70 + 0.65 * o, jaw=0.15 + 0.95 * o, smile=-0.45 * o))
        p.snowh.hide_render = p.snowh.hide_viewport = False
        if t < a + 0.16:
            need("ball").matrix_world = tr(Mk @ q)
        F(0, (0.0, ROW(3) - 1.0, FL + 1.95), (-0.95, ROW(3), FL + 1.1), 0.5, 11, WARM), F(1, (-0.95, ROW(3) - 0.75, FL + 1.5), (-0.95, ROW(3), FL + 1.15), 0.4, 3.0, COLD)
        hero, wide = (-0.95, ROW(3) - 0.08, FL + 1.14), 0.9
    elif w == "held":
        riding(1.0, 0.0, puls=0.5)
        heavy(mine=0.85)
        k = ease(t, T("held") - 0.05, T("held") + 0.45)
        j = 0.004 * S(2 * PI * 7 * t)
        H_ = []
        for s in (-1, 1):                                       # a finger under each brow
            tip = V3((s * 0.046, -0.112, 1.462 + j * s)).lerp(V3((s * 0.046, -0.116, 1.440)), 1 - k)
            F_, n = V3((-s * 0.30, 0.16, 0.94)).normalized(), V3((-s * 0.55, 0.80, -0.30)).normalized()
            H_.append((tip - F_ * 0.182, F_, n))
        roll = 9 * S(2.4 * (t - T("held")))
        seated(0.034, 0.0, H_, ("point", "point"), hint=(0.75, 0.30, -0.55), nod=-0.03, face=dict(lids=0.45 + 1.0 * k, jaw=0.12, smile=-0.15, gaze=(roll * ease(t, T("held") + 0.6, T("held") + 1.0), 4 * ease(t, T("held") + 1.4, T("held") + 2.0))))
        F(0, (-0.40, ROW(3) - 1.0, FL + 1.95), (-0.95, ROW(3), FL + 1.15), 0.4, 9, WARM), F(1, (-0.95, ROW(3) - 0.8, FL + 1.2), (-0.95, ROW(3), FL + 1.15), 0.4, 2.6, PALE)
        hero, wide = (-0.95, ROW(3) - 0.09, FL + 1.17), 1.0
    elif w == "lean":
        k = ease(t, T("leaned") - 0.25, T("leaned") + 0.50)
        z = ease(t, T("just1") + 0.35, T("second1") + 0.55)
        riding(1.0, 2.2, puls=0.6, mine=(0.128, 1.0, 0.45 * z * max(0, 0.5 + 0.5 * S(2 * PI * t / 2.6))))
        heavy(mine=0.92)
        seated(0.040, -0.075 * k, None, ("rest", "rest"), tilt=0.34 * k, head=-0.42, nod=0.06 + 0.05 * z, face=dict(lids=max(0.0, 0.62 * (1 - z) - blink(0.2)), smile=0.12))
        F(0, (-0.55, ROW(3) - 0.75, FL + 1.75), (-1.0, ROW(3) - 0.05, FL + 1.2), 0.3, 6.0, WARM), F(1, (-2.6, ROW(3) - 1.3, 2.7), (-1.15, ROW(3) - 0.1, 1.8), 0.5, 10, COLD)
        sc.view_settings.exposure = 0.55 - 3.2 * ease(t, t1 - 0.42, t1 - 0.02) ** 1.5                       # my eyes close
        hero, wide = (-1.18, ROW(3) - 0.10, FL + 1.20), 0.8
    elif w in ("hands", "push"):
        riding(1.0, 0.4, puls=0.7, mine=(0.128, 1.0, 0.0))
        heavy(mine=0.95)
        ar, al = need("arm"), need("arl")
        c = M.seat(3, 0)
        E_ = V3((c.x, c.y + 0.10, FL + 1.10))
        if w == "hands":
            p, Mk = seated(0.040, 0.0, [((-0.5, 0.3, 0.2), (0, 0, 1), (1, 0, 0)), ((0.5, 0.3, 0.2), (0, 0, 1), (1, 0, 0))])
            for o in [q for q in p.all if q.name.startswith(("om_hood", "om_sl", "om_cu", "om_bt", "om_cord"))] + [o for o in M.fam(p.h.root) if o.type != "EMPTY"] + [o for h in p.g.hands for o in M.fam(h.root) if o.type != "EMPTY"]:
                o["gone"] = 1.0
                o.update_tag()
            p.snowh.hide_render = p.snowh.hide_viewport = True
            k = ease(t, T("down1") - 0.15, T("hands") - 0.55)
            q = ease(t, T("hands") - 1.05, T("hands") - 0.35)
            sc.view_settings.exposure = 0.55 - 2.6 * (1 - ease(u, 0.0, 0.35))
            wv = 0.10 * S(2 * PI * 1.1 * (t - T("hands"))) * ease(t, T("hands") + 0.1, T("hands") + 0.4)
            for A_, s in ((ar, 1), (al, -1)):                   # up from the lap; and there is nothing at the end of the sleeves
                W_ = V3((c.x - s * (0.125 - 0.030 * k), c.y - 0.300 - 0.045 * k, FL + 0.600 + 0.105 * k))
                F_, n = V3((s * (0.22 - 0.10 * k) + wv, -0.90, 0.20 + 0.45 * k)).normalized(), V3((s * 0.30, 0.35, 0.85)).normalized()
                A_.h.set((0.25, 0.28, 0.32, 0.38), 0.25)
                A_.place(B.grip(W_, F_, n), E_ + V3((-s * 0.150, 0.02, -0.16)), V3((-s * 0.70, 0.30, -0.60)), 0.25)
                M.fade(A_.gh, q)
            F(0, (c.x + 0.7, c.y - 0.5, FL + 1.9), (c.x, c.y - 0.35, FL + 0.6), 0.5, 24, WARM), F(1, (c.x - 0.15, c.y - 0.75, FL + 1.5), (c.x, c.y - 0.35, FL + 0.6), 0.4, 8, COLD)
            hero, wide = (c.x, c.y - 0.36, FL + 0.70), 0.7
        else:
            a = T("button") + 0.05
            k = ease(t, t0 + 0.05, a - 0.10)
            pr = ease(t, a, a + 0.07) * (1 - ease(t, a + 0.34, a + 0.44))
            tip = M.BTN + V3((0.022 + 0.130 * (1 - k) + 0.004 * (1 - pr) * (k > 0.99) - 0.0075 * pr, 0.16 * (1 - k), 0.022 - 0.16 * (1 - k)))
            F_, n = V3((-0.90, -0.30, 0.16)).normalized(), V3((-0.18, -0.10, -0.97)).normalized()
            n = (n - F_ * n.dot(F_)).normalized()
            W_ = tip - F_ * 0.176 - F_.cross(n) * 0.0285
            ar.h.set((0.03, 1.15, 1.25, 1.30), 0.75)
            ar.place(B.grip(W_, F_, n), E_ + V3((0.10, 0.02, -0.08)), V3((0.55, 0.10, -0.80)), 0.27)
            M.fade(ar.gh, 1.0)                                  # an empty sleeve; only the dust knows where the finger is
            on = 1.0 if t > a + 0.05 else 0.0
            b.bell(pr, on, on * (1.0 - 0.35 * ease(t, a + 0.05, a + 0.5)))
            F(0, (-0.35, ROW(3) - 0.9, FL + 1.9), (-1.15, ROW(3) - 0.5, FL + 1.35), 0.4, 6.5, WARM)
            hero, wide = tuple(M.BTN), 0.9
    # ================================================================ fifty-one people
    elif w == "woke":
        riding(0.0, puls=0.0, fogl=1.6)
        L = []
        for i in range(52):
            a = T("fifty") - 0.05 + 0.115 * (i // 4) + 0.045 * ((i * 7) % 4)
            L.append(spring(a) if i != 12 else 0.9)
        b.seats.set(L)
        b.set(True, 0.0, t, 0.5, 1.0)
        b.bell(0.0, 1.0, 1.0)
        hero, wide = (0.0, 0.0, FL + 0.7), 0.4
    elif w == "mystop":
        riding(0.0, fogl=1.8)
        b.seats.set(0.0)
        b.bell(0.0, 1.0, 1.0)
        k = ease(t, T("p1") - 0.05, T("p1") + 0.75)
        o = b.fog[M.ROWS + 8]
        o["spot"], o["fog"] = 0.128 + 0.30 * k, 1.0             # a sleeve that nobody wears wipes the glass
        o.update_tag()
        hero, wide = (1.22, ROW(8) - 0.12, FL + 1.2), 0.8
    elif w == "sand":
        riding(0.0, fogl=1.8)
        L = [0.0] * 52
        b.seats.set(L)
        b.bell(0.0, 1.0, 1.0)
        e, li = need("lunch")
        c = M.seat(5, 2)
        k = ease(t, T("who") + 0.02, T("who") + 0.16)
        e.matrix_world = tr((c.x - 0.01, c.y - 0.01, c.z + 0.020 + 0.012 * S(PI * ease(t, T("who"), T("who") + 0.25)))) @ rot(0.25, 4, "Z")
        li.rotation_euler = (-1.95 * k - 0.10 * S(22 * (t - T("who"))) * math.exp(-5 * max(0, t - T("who") - 0.16)) * (t > T("who") + 0.16), 0, 0)
        F(0, (0.0, ROW(5) - 0.5, FL + 1.9), (0.52, ROW(5), FL + 0.5), 0.4, 12, WARM)
        hero, wide = (c.x, c.y, c.z + 0.05), 1.0
    elif w in ("off", "see"):
        outside(0.54 if w == "off" else 0.58, 0.60, 1.0, fog=1.0 - 0.75 * (w == "see"), only=(0, 1, 2) if w == "off" else (0, 2, 3))
        b.seats.set(0.0)
        if w == "off":
            L = [(i, q, T("gotoff") - 1.10 + 0.62 * i) for i, q in enumerate((0, 2, 6, 4, 7, 5, 3))]
        else:
            L = [(i, q, t0 - 11.0 + 0.56 * i) for i, q in enumerate((0, 2, 6, 4, 7, 5, 3, 1, 4, 0, 5, 2, 7, 3, 6, 4, 2, 0, 5, 7, 3, 4, 2, 6))]
        walkers(L)
        if w == "see":
            kid(-2.95, -5.25, -2.6 + PI, nod=-0.05, head=-0.25, face=dict(lids=1.1, smile=0.6, jaw=0.2))
        driver(-0.7, face=dict(smile=0.4))
        flakes(0.9 if w == "off" else 1.0, 1.7)
        F(1, (-4.6, -8.0, 2.0) if w == "off" else (-1.0, -14.0, 3.0), (-2.2, -5.4, 1.2) if w == "off" else (-1.0, -9.0, 0.6), 1.0, 30 if w == "off" else 0, WARM)
        F(0, (-4.8, -8.4, 3.6) if w == "off" else (-4.4, -16.5, 6.0), (-2.0, -5.0, 0.9) if w == "off" else (-1.0, -9.0, 0.6), 1.6, 60 if w == "off" else 230, COLD)
        hero, wide = ((-2.0, -4.95, 1.0), 0.6) if w == "off" else ((-1.6, -7.5, 1.2), 0.3)
    elif w == "year":
        outside(0.54, 0.60, 1.0, fog=0.25, only=(0, 2, 3))
        b.seats.set(0.0)
        walkers([(i, q, t0 - 16.0 + 0.62 * i) for i, q in enumerate((0, 2, 6, 4, 7, 5, 3, 4, 0, 5, 2))])
        q = need("phone")
        X = tr((-2.42, -8.62, M.gz(-2.42, -8.62) - 0.02)) @ rot(-0.32, 4, "Z")
        k = ease(t, T("p3") - 0.10, T("p3") + 0.35)
        ph = X @ V3((-0.205, -0.330, 1.16))                      # he holds it a little away and looks at it, then at us
        G_ = hand(X, (-0.255, -0.255, 1.075), (0.16, -0.38, 0.91), (0.86, -0.30, -0.28))
        q.g.hands[0].set((0.72, 0.78, 0.84, 0.90), 0.45)
        q.pose(X, dict(lids=1.05 - blink(0.3), jaw=0.62 * lips("p3"), smile=-0.05, yaw=-0.30 + 0.42 * k, nod=0.16 * (1 - k) - 0.03, gaze=(0, 0)), None, hands=(G_, None), hint=(0.75, 0.30, -0.6), tilt=0.08 * k)
        q.tel.matrix_world = G_ @ tr((0.004, -0.050, 0.075)) @ rot(PI / 2, 4, "Y") @ rot(PI / 2, 4, "Z")
        del ph
        flakes(1.0, 1.0)
        cloud(breathe((-2.50, -8.92, 1.80), (-0.3, -0.8, 0.0), 1.9, 0.0, 1.0))
        F(0, (-4.3, -10.2, 2.9), (-2.42, -8.7, 1.6), 0.9, 30, COLD), F(1, (-1.3, -10.2, 2.0), (-2.42, -8.7, 1.6), 0.8, 9, WARM)
        hero, wide = (-2.44, -8.74, 1.72), 0.8
    elif w == "never":
        riding(0.0, fogl=1.6, fog=0.5)
        b.seats.set(0.0)
        g = 1 - ease(t, T("bell") - 0.1, T("bell") + 0.3)
        b.bell(0.0, 1.0, 0.35 + 0.65 * (1 - g))
        F(0, (-0.35, ROW(3) - 0.9, FL + 1.9), (-1.15, ROW(3) - 0.5, FL + 1.35), 0.4, 6.5, WARM)
        hero, wide = tuple(M.BTN), 1.0
    # ================================================================ and now it really is empty
    elif w in ("empty", "room"):
        riding(1.0, 0.0, fog=0.0, spot=0.0, fogl=0.6)
        L = [0.0] * 52
        b.bell(0.0, 1.0, 0.0)
        if w == "empty":
            k = min(u / 2.6, 1.0)
            a = 2 * PI * 1.0 * ease(u, 0.9, 2.6) + PI
            kid(0.0, 0.55 - 0.9 * k, a, FL, hands=[((-0.445, -0.02, 1.27 + 0.03 * S(6 * t)), (-0.97, -0.05, 0.12), (0.05, -0.20, -0.97)), ((0.445, -0.02, 1.27 - 0.03 * S(6 * t)), (0.97, -0.05, 0.12), (-0.05, -0.20, -0.97))], signs=("open", "open"),
                step=0.9 * k + 0.2, nod=-0.10, face=dict(smile=0.8, jaw=0.35, lids=0.9))
        else:                                                   # this one, and this one, and this one
            i = min(3, int((t - t0) / ((t1 - t0) / 4)))
            r_, c = ((4, 1), (4, 2), (5, 1), (4, 3))[i]
            q = (t - t0) - i * (t1 - t0) / 4
            z = 0.075 * math.exp(-5.5 * q) * abs(C(2 * PI * 1.9 * q))
            L[r_ * 4 + c] = 0.45 - 3.5 * z
            seated(0.012 - z, 0.0, [((-0.29, -0.16, 1.30), (-0.35, -0.10, 0.93), (0.2, -0.95, 0.1)), ((0.29, -0.16, 1.30), (0.35, -0.10, 0.93), (-0.2, -0.95, 0.1))] if i == 3 else None, ("open", "open"), r_, c, nod=-0.05, face=dict(smile=0.75, jaw=0.30, lids=0.95))
        b.seats.set(L)
        driver(0.0)
        F(0, (0.0, -2.6 if w == "empty" else ROW(4) - 1.3, FL + 2.05), (0.0, 0.2, FL + 0.9), 0.6, 14, WARM)
        hero, wide = ((0, 0.2, FL + 1.0) if w == "empty" else tuple(M.seat(r_, c) + V3((0, -0.05, 0.6)))), 0.5
    elif w in ("night", "close"):
        a, e = T("g2-0.20"), T("end")
        k = ease(t, a + 0.3, e - 1.2)                           # it comes back, very slowly, from the edges
        n = ease(t, T("only2") - 0.35, T("only2") + 0.45)
        g = ease(t, T("eyes2") - 0.30, e - 0.12)
        riding(1.0, 3.0 - (e - 0.0), fog=k, puls=0.0, mine=(0.02 + 0.095 * 1.0 * n * (1 + 0.16 * S(2.3 * 3 + 1.0)) if n > 0 else 0.0, k, 0.0), spot=0.115 * ease(t, a + 1.0, e - 0.8))
        heavy(1.0 * ease(t, a + 1.4, e - 0.3), 0.07 * ease(t, a + 1.4, e - 0.3), mine=0.45 + 0.50 * ease(t, a + 1.0, e - 0.4))
        z = ease(t, T("close") - 0.15, T("eyes2") + 0.05)
        dr = ease(t, a + 0.6, T("only2") + 0.2)
        if g < 0.995:
            p, Mk = seated(0.012 + 0.030 * dr, -0.075 * n, None, ("rest", "rest"), tilt=0.34 * n, head=0.12 * (1 - n), nod=0.04 + 0.05 * z, face=dict(lids=max(0.0, (0.95 - 0.35 * dr) * (1 - z) - blink(0.6)), smile=0.45 - 0.25 * z))
            M.fade(p.all, g)
        F(0, (0.35, ROW(3) - 0.9, FL + 1.95), (-0.95, ROW(3), FL + 0.8), 0.5, 11 * (1 - g), WARM)
        hero, wide = V3((-0.95, ROW(3) - 0.05, FL + 1.10)).lerp(V3((-1.0, ROW(3), FL + 1.0)), g), 0.7
    del lunchm
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * 1.5 / wide
    d.focus_distance = focus(st, f)
    if s_.sn and s_.sn[1]:                                      # where the camera rides along outside, the street lamps stand
        for o in s_.far:
            if o.name.startswith("sl_post"):
                o.hide_render = o.hide_viewport = w == "lean"


_WAYS = {}


def _line(P, n=400):
    """(metres, x, y) along a smooth line through P."""
    import salar as SA
    q = SA.catmull([(x, y, 0.0) for x, y in P], n)
    out, s = [], 0.0
    for i, p in enumerate(q):
        if i:
            s += math.hypot(p[0] - q[i - 1][0], p[1] - q[i - 1][1])
        out.append((s, float(p[0]), float(p[1])))
    return out


def _way(i, P):
    if i not in _WAYS:
        _WAYS[i] = _line(P)
    return _WAYS[i]


def movers(st):
    import bpy
    import omnibus as M
    for k in list(st.make):
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    g = st.got
    fam = lambda q: [o for o in M.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    import belfry as BE
    return dict(me=[o for o in g["me"].all if o.type in ("MESH", "CURVE")], drv=[o for o in BE.objs_(g["drv"]) if o.type in ("MESH", "CURVE")], phone=[o for o in g["phone"].all if o.type in ("MESH", "CURVE")], tel=g["phone"].telo, folk=g["folk"].objs(),
                lunch=fam(g["lunch"][0]), ball=[g["ball"]], arm=fam(g["arm"].h.root) + [g["arm"].o], arl=fam(g["arl"].h.root) + [g["arl"].o]), ("fill", "om_flk", "ri_flk", "om_puf", "om_du", "af_tracks", "om_fogp", "om_glp", "om_gls", "om_rcap", "om_snowf")

CAPS = []
RIDE = [("0", "every1-0.25", 0.0), ("cloud-0.55", "k2-0.25", 0.15), ("close-0.60", "end", 0.0)]
BLACK = []
PAIRS = (("me", "drv"), ("phone", "me"), ("folk", "me"), ("lunch", "me"), ("ball", "me"), ("lunch", "drv"))

ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
import dstage as _DS    # noqa: E402
_CK = _DS.Clock(dict(slug="noroom"))
_T = lambda s: _CK(s)    # noqa: E731


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def sec(name, t, long, vol, hit=0.0, **k):
    """The same, at a second of the film."""
    return (name, f"{t - hit:.3f}", f"{t - hit + long:.3f}", vol, dict(ONE, **k))


def tune(at, to, vol, bar=0, fade=0.6, fadein=0.01, **k):
    """The lullaby; bar 0..7, 2.16 s each."""
    return ("tune98", at, to, vol, dict(loop=False, start=0.02 + 2.16 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.8, fadein=0.05, **k):
    """The same, half asleep; bar 0..3, 4.32 s each."""
    return ("low98", at, to, vol, dict(loop=False, start=0.02 + 4.32 * bar, fade=fade, fadein=fadein, **k))


def _beat(at, off):
    s = (_T(at) + off) % 12.4
    return round(s - 3.1 if s > 11.9 else s, 4)


def SNORE(at, to, vol, **k):
    """In time with the breath on the windows."""
    return ("snor98", at, to, vol, dict(dict(LOOP, fade=0.12, fadein=0.12, start=_beat(at, 1.26)), **k))


def BREATH(at, to, vol, **k):
    return ("breath98", at, to, vol, dict(dict(LOOP, fade=0.25, fadein=0.25, start=_beat(at, 1.55)), **k))


ROAD = lambda a, b, v=0.20, start=0.0, **k: ("ride98", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
IDLE = lambda a, b, v=0.18, start=0.0, **k: ("idle98", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
KERBS = lambda a, b, v=0.18, start=0.0, **k: ("out98", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
MANY = lambda a, b, v=0.30, start=0.0, **k: ("many98", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
HUSH = lambda a, b, v=0.14, start=0.0, **k: ("snow_hush", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
_r0, _r1 = _T("always-0.75"), _T("g2-0.20")
_hop = [_r0 + i * (_r1 - _r0) / 4 for i in range(4)]
MIX = [
    # the last bus is empty
    ROAD("0", "every1-0.25", 0.22), tune("0", "a2-0.10", 0.24, 0, 0.5),
    KERBS("every1-0.25", "a2-0.20", 0.24), one("feel98", "full1-0.55", 0.9, 0.24, 0.05),
    # no room
    IDLE("a2-0.20", "b1-0.25", 0.16), one("wool_coat", "sorry-0.14", 0.8, 0.30, fade=0.3),
    # so I looked
    IDLE("b1-0.25", "b2-0.25", 0.18, 3.0), one("feel98", "b1+0.02", 0.9, 0.44, 0.05), one("feel98", "looked+0.45", 0.9, 0.34, 0.05, rate=1.1), low("b1-0.10", "b2-0.15", 0.20, 0), one("spot98", "round1+0.05", 1.5, 0.38, 0.04, fade=0.5), one("spot98", "right1-0.05", 1.5, 0.30, 0.04, fade=0.5, rate=0.89),
    one("fog98", "lean1+0.02", 1.4, 0.72, 0.05, fade=0.4),
    # squashed
    IDLE("b2-0.25", "snoring-0.10", 0.16, 6.0), one("sink98", "squash-0.05", 1.4, 0.46, 0.04, fade=0.4), BREATH("lean1+0.60", "b3-0.22", 0.24, fadein=1.0),
    # the whole empty bus was snoring
    SNORE("b3-0.22", "whole+0.18", 0.30, lp=420), one("muff98", "whole+0.18", 0.9, 0.60, 0.30), SNORE("whole+0.18", "b4-0.25", 0.74, fadein=0.05), IDLE("snoring-0.10", "b4-0.25", 0.08, 1.0),
    # please do not fall asleep
    IDLE("b4-0.25", "c1-0.25", 0.13, 2.0), SNORE("b4-0.25", "c1-0.25", 0.26, lp=1500), one("yawn98", "forhim-1.32", 2.7, 0.50, 0.05, fade=0.5),
    # then, one night, it snowed
    HUSH("c1-0.25", "popped-0.95", 0.30, 1.0), one("brake98", "c1+2.36", 4.1, 0.62, 3.05, fade=0.5), low("c1-0.25", "popped-0.40", 0.20, 1),
    IDLE("popped-0.95", "k1-0.15", 0.14, 4.0), SNORE("popped-0.95", "k1-0.15", 0.24, lp=1300), one("poing98", "popped+0.02", 1.45, 0.98, 0.03, fade=0.4),
    # excuse me
    KERBS("k1-0.15", "k2-0.25", 0.18, 2.0), one("door98", "k1-0.75", 1.8, 0.52, 0.05, fade=0.4), one("steps_shingle", "k1+0.05", 0.9, 0.0), one("fog98", "k1+1.10", 1.2, 0.34, 0.05, fade=0.4),
    ("steps98", "k1+1.72", "cloud-0.55", 0.46, dict(LOOP, start=0.0)), ("steps98", "cloud-0.55", "home1+0.70", 0.44, dict(LOOP, start=0.008, fade=1.3)), HUSH("k1-0.15", "k2-0.25", 0.16, 4.0), one("fog98", "cloud+0.05", 1.2, 0.26, 0.05, fade=0.4, rate=1.1), low("c2-0.10", "k2-0.30", 0.20, 2),
    # room for one more
    IDLE("k2-0.25", "d1-0.25", 0.16, 7.0), one("doorc98", "d1-0.72", 1.6, 0.50, 0.03, fade=0.4),
    # four minutes
    ROAD("d1-0.25", "d5-0.15", 0.20, 2.0), one("sink98", "d1-0.18", 1.4, 0.56, 0.04, fade=0.4), low("d1+0.60", "d2+0.60", 0.19, 0), BREATH("awake1-0.90", "d2-0.20", 0.18),
    ("heat98", "d2-0.20", "soft-0.80", 0.42, dict(LOOP, start=0.0, fadein=0.25, fade=0.2)), one("sink98", "soft-0.70", 1.4, 0.44, 0.04, fade=0.4, rate=0.86), tune("d2+0.20", "d3-0.20", 0.17, 2, 0.10, 0.5, lp=2200), BREATH("d2+1.20", "slow-1.70", 0.26, fadein=0.9), SNORE("slow-1.70", "d3-0.20", 0.48),
    one("pinch98", "pinched+0.05", 0.85, 0.66, 0.05), BREATH("d3-0.20", "d4-0.25", 0.20), one("shiver98", "snow2+0.10", 1.6, 0.66, 0.05, fade=0.4), one("lids98", "held+0.02", 1.15, 0.56, 0.05, fade=0.3), low("d3+0.40", "d4+0.10", 0.17, 1),
    # just for a second
    one("pane98", "leaned+0.42", 1.1, 0.60, 0.03, fade=0.4), tune("d4-0.10", "d5+0.30", 0.18, 4, 0.8, 0.4, lp=1500), BREATH("d4-0.25", "d5+0.60", 0.36, fadein=0.8, fade=0.8),
    # I couldn't see my hands
    ROAD("d5-0.15", "button+0.10", 0.15, 5.0), low("d5-0.10", "e1+0.20", 0.23, 3, 0.4), one("gone98", "hands-1.75", 3.1, 0.62, 0.10, fade=0.8), one("pat98", "hands+0.12", 1.5, 0.52, 0.05, fade=0.3), SNORE("d5+0.30", "button+0.10", 0.22, lp=1200, fade=0.02),
    one("wool_coat", "e1-0.10", 0.7, 0.34, fade=0.3), one("ding98", "button+0.05", 3.3, 0.96, 0.05, fade=0.9), one("lamp98", "button+0.44", 0.8, 0.50, 0.03),
    # and fifty-one people woke up
    IDLE("button+0.42", "f1-0.25", 0.14, 1.0), one("poings98", "fifty-0.05", 2.9, 0.98, 0.02, fade=0.5), MANY("woke-0.30", "f1-0.25", 0.26, 1.0, fadein=0.5, lp=1700), one("wipe98", "p1-0.05", 1.15, 0.56, 0.05, fade=0.3), one("tin98", "who+0.06", 1.5, 0.70, 0.18, fade=0.3), one("sink98", "p2-0.05", 0.9, 0.24, rate=1.2),
    # one by one by one
    KERBS("f1-0.25", "k3-0.25", 0.13, 5.0), MANY("f1-0.25", "k3-0.25", 0.44, 3.0), tune("f1-0.20", "k3-0.10", 0.25, 0, 0.6), HUSH("f1-0.25", "k3-0.25", 0.12, 2.0), one("tel98", "p3-0.42", 2.4, 0.40, 0.05, fade=0.3),
    # forty years
    IDLE("k3-0.25", "g1-0.25", 0.13, 8.0), low("k3+0.10", "g1-0.10", 0.15, 0), one("ding98", "bell+0.02", 2.6, 0.20, 0.13, fade=1.2, lp=2400),
    # always room for me
    ROAD("g1-0.25", "end", 0.20, 1.0), one("turn98", "really-0.10", 1.8, 0.46, 0.05, fade=0.4), tune("g1-0.15", "only2-0.40", 0.24, 0, 1.6), *[sec("hop98", t, 0.85, 0.66, 0.02, rate=r) for t, r in zip(_hop, (0.94, 1.0, 1.09, 1.22))],
    # I'm only going to close my eyes for a
    ("heat98", "g2-0.10", "end", 0.18, dict(LOOP, start=1.0, fadein=0.8)), one("pane98", "only2+0.18", 1.1, 0.46, 0.03, fade=0.4), one("creep98", "end-6.25", 6.95, 0.44, 0.0, fade=0.02), one("sink98", "eyes2-0.10", 1.1, 0.30, 0.04, fade=0.3, rate=0.8),
]
MIX = [q for q in MIX if q[3] > 0]
SOUND = dict(drone=[("0", 0.0), ("b1-0.20", 0.05), ("lean1", 0.08), ("b3", 0.03), ("c1", 0.05), ("k1", 0.07), ("k2", 0.0), ("awake1", 0.05), ("d4", 0.08), ("down1", 0.10), ("button", 0.0), ("eyes2-0.80", 0.06), ("end", 0.0)],
             booms=[("hands-0.45", 0.26)], heart=[("hands-0.30", "button-0.10")], sting=[])
EP = dict(
    slug="noroom", look="nachtbus", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    gap=0.66,
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="The last bus is empty. ... And every night, the driver says it's full.", pre=0.40, post=0.40, marks={"empty1": "empty", "every1": "every", "full1": "full"}),
        dict(id="a2", voice="drv98", text="Sorry, kid. No room.", post=0.55, marks={"sorry": "Sorry", "room1": "room"}),
        dict(id="b1", text="So I looked. ... All the windows were foggy. ... And every one had a round, clear spot. Right where you'd lean your head.", post=0.50,
             marks={"looked": "looked", "foggy": "foggy", "round1": "round", "right1": "Right", "lean1": "lean"}),
        dict(id="b2", text="The seats were squashed flat.", post=0.45, marks={"squash": "squashed"}),
        dict(id="b3", text="And the whole empty bus was snoring.", post=1.20, marks={"whole": "whole", "snoring": "snoring"}),
        dict(id="b4", text="There's a sign over the driver. Please do not fall asleep. ... I thought that was for him.", post=0.60, marks={"sign": "sign", "please": "Please", "asleep1": "asleep", "forhim": "him"}),
        dict(id="c1", text="Then, one night, it snowed. ... And one of the seats popped up.", post=0.35, marks={"snowed": "snowed", "popped": "popped"}),
        dict(id="k1", voice="nob98", text="Excuse me.", post=0.25, marks={"excuse": "Excuse"}),
        dict(id="c2", text="Said nobody. ... And a little cloud of breath walked past me, and went home.", post=0.45, marks={"nobody1": "nobody", "cloud": "cloud", "past1": "past", "home1": "home"}),
        dict(id="k2", voice="drv98", text="Room for one more.", post=0.70, marks={"room2": "Room", "more": "more"}),
        dict(id="d1", text="My stop is four minutes away. ... I only had to stay awake for four minutes.", post=0.50, marks={"four1": "four", "awake1": "awake"}),
        dict(id="d2", text="But it was so warm. ... And the seat was so soft. ... And everybody was breathing so slow.", post=0.55, marks={"warm": "warm", "soft": "soft", "slow": "slow"}),
        dict(id="d3", text="I pinched my arm. ... I put snow down my neck. ... I held my eyes open with my fingers.", post=0.65, marks={"pinched": "pinched", "snow2": "snow", "held": "held"}),
        dict(id="d4", text="Then I leaned my head on the window. ... Just for a second.", post=1.10, marks={"leaned": "leaned", "just1": "Just", "second1": "second"}),
        dict(id="d5", text="And when I looked down, ... I couldn't see my hands.", post=0.80, marks={"down1": "down", "hands": "hands"}),
        dict(id="e1", text="So I pushed the button.", post=1.30, marks={"pushed": "pushed", "button": "button"}),
        dict(id="e2", text="And fifty-one people woke up.", post=0.50, marks={"fifty": "fifty-one", "woke": "woke"}),
        dict(id="p1", voice="slp98", text="Is this my stop?", post=0.20, marks={"mystop": "stop"}),
        dict(id="p2", voice="slp98b", text="Who ate my sandwich?", post=0.45, marks={"who": "Who", "sandwich": "sandwich"}),
        dict(id="f1", text="They got off, one by one by one. ... And out in the snow, I could see them again.", post=0.35, marks={"gotoff": "got", "snow3": "snow", "see": "see"}),
        dict(id="p3", voice="slp98c", text="What year is it?", post=0.60, marks={"year": "year"}),
        dict(id="k3", voice="drv98", text="Forty years. ... And nobody ever stayed awake long enough to ring the bell.", post=0.70, marks={"forty": "Forty", "nobody2": "nobody", "bell": "bell"}),
        dict(id="g1", text="So now, the last bus really is empty. ... And there's always room for me.", post=0.45, marks={"now": "now", "really": "really", "always": "always"}),
        dict(id="g2", text="I take it every night. It's warm. It's quiet. And I'm only going to close my eyes for a", post=0.02, marks={"take": "take", "warm2": "warm", "quiet": "quiet", "only2": "only", "close": "close", "eyes2": "eyes"}),
        dict(id="tip", hold=0.10),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

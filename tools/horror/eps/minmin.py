"""Nightmare Minutes EP50: There's a Light Behind Us. There's No Car Under It. A told story, no gore.
Folklore (docs/horror/SLATE.md, story 50): the Min Min light of the outback round Boulia in Queensland, which keeps its distance and follows travellers, and of which
people there say that you must never chase it. That it can be the headlights of a car far beyond the horizon was shown in 2003. The clock, the dog, the jacket and who
sits in the other car are ours. The clue is in every picture from inside the car: the clock on the dashboard always says 6:52."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

SHIFT, D1 = 40.0, 112.0                                         # the lane off the road and the clearing where the other car stands (outback.Land)
BACK = (1.2, -95.0, 3.3)                                        # where the light is when it is behind us
AHEAD = (-0.75, 95.0, 3.3)
DENT, DN = (-1.271, 0.688, 0.835), (-0.4536, 0.8912, 0.0)       # the dent on my door when it stands open at 1.10, and the way it looks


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


SHOTS = (("0", "a2-0.12", "hook"), ("a2-0.12", "b1-0.15", "under"), ("b1-0.15", "b2-0.15", "wide"), ("b2-0.15", "b2b-0.15", "cab"), ("b2b-0.15", "b3-0.15", "stop"), ("b3-0.15", "s1-0.12", "pump"), ("s1-0.12", "d1-0.15", "man"),
         ("d1-0.15", "b4-0.15", "dad"), ("b4-0.15", "e1-0.15", "prof"), ("e1-0.15", "e1b-0.15", "gone"), ("e1b-0.15", "there-0.30", "laugh"), ("there-0.30", "d2-0.15", "front"), ("d2-0.15", "e2-0.15", "dad2"), ("e2-0.15", "f1-0.15", "turn"),
         ("f1-0.15", "f1b+0.45", "chase"), ("f1b+0.45", "f2-0.12", "close"), ("f2-0.12", "nobody-0.15", "found"), ("nobody-0.15", "f3-0.12", "inside"), ("f3-0.12", "same2-0.12", "dent"), ("same2-0.12", "f4-0.12", "dog"),
         ("f4-0.12", "g1-0.15", "jacket"), ("g1-0.15", "d3-0.15", "prints"), ("d3-0.15", "h1-0.15", "dad3"), ("h1-0.15", "h1b-0.15", "mirror"), ("h1b-0.15", "h2-0.15", "slam"), ("h2-0.15", "h3-0.15", "both"),
         ("h3-0.15", "h3b-0.15", "ask"), ("h3b-0.15", "h4-0.15", "us"), ("h4-0.15", "clock-0.10", "eyes"), ("clock-0.10", "h5-0.12", "clock"), ("h5-0.12", "end+9", "last"))
START = dict(hook=8, under=62, wide=30, cab=5, stop=0, dad=25, gone=70, laugh=88, front=12, dad2=20, chase=8, mirror=95, slam=130, both=40, ask=60, us=6, eyes=15, clock=30, last=0)      # metres
SPEED = dict(chase=12.0, both=12.0, mirror=14.0)
FOUND = ("found", "inside", "dent", "dog", "jacket", "prints", "dad3")
CAB = ("hook", "under", "cab", "dad", "gone", "laugh", "front", "dad2", "chase", "close", "mirror", "slam", "ask", "us", "eyes", "clock", "last")


def shot(T, t):
    return next(((n, T(a), T(b)) for a, b, n in SHOTS if T(a) <= t < T(b)), (SHOTS[-1][2], T(SHOTS[-1][0]), T("end")))


def rolled(t, t0, v, ts=None, td=None, back=0.0):
    """Metres driven since t0 at v; stops for good at ts + 0.9 and starts again at td."""
    if ts is None or t < ts:
        return v * (t - t0)
    a = v * (ts - t0) + v * 0.45 * (1 - (1 - min(1.0, (t - ts) / 0.9)) ** 2)
    if td is not None and t > td:
        s = t - td
        a += 0.5 * v / 1.2 * s * s if s < 1.2 else 0.6 * v + v * (s - 1.2)
    return a


def build(st):
    import bpy
    import birch as BI
    import nstage
    import outback as O
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.03, 1300
    st.cam_o.data.dof.use_dof = True
    st.sky = BI.sky(sc)
    m = st.m = O.mats()
    st.ute, st.land, st.orb = O.Ute(m, sc), O.Land(m, sc), O.Orb(m, sc)
    st.dad, st.man, st.me = O.dad(m), O.stockman(m), O.Me(m)
    st.ute.set()
    st.copy = O.Copy(st.ute)
    st.stop, st.patch, st.scope, st.stars = O.Stop(m), O.Patch(m), O.Scope(m), O.stars()
    st.hand = {k: O.myhand("me_" + k, m, s) for k, s in (("l", -1), ("r", 1))}
    st.dust = O.E.Puffs("o_dust", 14, True)
    st.beam = O.E.Puffs("o_bdust", 8, True)
    st.flare = [O.HU.halo(f"o_flare{k}", (1.0, 0.88, 0.62)) for k in (0, 1)]
    st.redh = [O.HU.halo(f"o_redh{k}", (1.0, 0.07, 0.03)) for k in (0, 1)]
    st.reds = [O.ell(f"o_reds{k}", (0, 0, -300), (1, 1, 1), m["taill"], None, 18) for k in (0, 1)]
    for o in st.reds:
        o.visible_shadow = o.visible_diffuse = False
    st.halos = [o for o in bpy.data.objects if o.name.startswith(("o_tight", "o_wide", "o_veil"))]
    w = sc.world.node_tree
    bg = next(n for n in w.nodes if n.type == "BACKGROUND")
    ray, mr = w.nodes.new("ShaderNodeLightPath"), w.nodes.new("ShaderNodeMapRange")
    mx = w.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"                                    # what a mirror shows is as dark as the sky itself
    w.links.new(ray.outputs["Is Camera Ray"], mx.inputs[0]), w.links.new(ray.outputs["Is Glossy Ray"], mx.inputs[1]), w.links.new(mx.outputs[0], mr.inputs["Value"])
    w.links.new(mr.outputs["Result"], bg.inputs["Strength"])
    mr.inputs["To Max"].default_value = 1.0
    st.amb = mr.inputs["To Min"]
    st.saysd, st.sayss = BI.words(EP["slug"], ("d1", "d2", "d3")), BI.words(EP["slug"], ("s1",))
    st.area = [O.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(4)]
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transparent_max_bounces = 32
    return sc


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def animate(st, f):
    import birch as BI
    import outback as O
    from mathutils import Matrix, Vector as V3
    T, t, m = st.T, f["t"], st.m
    tr, rot, S, C, PI = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi
    grip = O.B.grip
    w, t0, t1 = shot(T, t)
    s = t - t0
    F = lambda k, p, q, a, e, c: fill(st, k, p, q, a, e, c)      # noqa: E731
    cam = f["cam"]
    eye = cam.translation.copy()
    L = lambda x, y, z: cam @ V3((x, y, z))                      # noqa: E731
    Dv = lambda x, y, z: cam.to_3x3() @ V3((x, y, z))            # noqa: E731
    ute, land, orb, dad, man, me = st.ute, st.land, st.orb, st.dad, st.man, st.me
    for k in range(4):
        F(k, (0, 0, 80), (0, 0, 0), 1, 0, (1, 1, 1))
    for q in (dad, man, me):
        q.hide()
    for h in st.hand.values():
        h.place()
    st.stop.place(), st.patch.place(), st.scope.place(), orb.off(), st.dust.hide(), st.beam.hide()
    for p in (*st.flare, *st.redh):
        p((0, 0, -300), eye, 1, 0)
    for o in st.reds:
        o.matrix_world = O.FAR
    glossy = w in ("mirror", "slam")
    st.copy.place()
    dof = st.cam_o.data.dof
    if not hasattr(st, "stop0"):
        st.stop0 = dof.aperture_fstop
    dof.aperture_fstop = st.stop0 * (7.0 if glossy else 1.0)
    for o in (*st.halos, st.stars):
        o.visible_glossy = glossy
    TEAL, WARM, DIAL = (0.55, 0.80, 1.0), (1.0, 0.84, 0.60), (0.80, 1.0, 0.66)
    blink = 1 - max(0.0, 1 - abs((t % 3.7) - 1.9) / 0.09)
    # ---- the light of the hour
    if w in ("pump", "man"):
        st.sky((0.86, 0.42, 0.18), (0.16, 0.20, 0.30), 1.0), BI.mist((0.50, 0.27, 0.16))
        e, col, ang, d, ex, amb = 5.0, (1.0, 0.58, 0.28), 0.03, (-0.40, -0.84, -0.17) if w == "pump" else (0.86, 0.30, -0.16), 0.45, 1.9
    else:
        st.sky((0.062, 0.105, 0.122), (0.007, 0.018, 0.034), 1.0), BI.mist((0.040, 0.066, 0.078))
        e, col, ang, d, ex, amb = 1.7, (0.62, 0.80, 1.0), 0.02, (-0.45, 0.35, -0.62), 0.72, 2.2
        if w in FOUND:
            e, ex = 1.1, 0.62
        if w in ("wide", "turn"):
            ex = 0.85
    st.sun.data.energy, st.sun.data.color, st.sun.data.angle, st.amb.default_value = e, col, ang, amb
    st.sun.matrix_world = V3(d).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    st.sc.view_settings.exposure = ex
    st.stars.hide_render = w in ("pump", "man")
    st.stars.matrix_world = rot(0.10 * s if w == "chase" else 0.0, 4, V3((0.2, 1.0, 0.45)).normalized()) if w == "chase" else Matrix()
    # ---- how far we have come, how the road shakes us
    v = SPEED.get(w, 13.0)
    ts, td = (T("stop"), T("drive")) if w == "stop" else (T("stop2"), T("drive2")) if w == "both" else (None, None)
    run = START.get(w, 0) + rolled(t, t0, v, ts, td)
    going = 1.0
    if ts is not None:
        going = 1 - ease(t, ts, ts + 0.8) + ease(t, td, td + 0.7)
    rough = (1.0 if w not in ("chase", "close") else 2.6) * going
    if w in FOUND or w in ("pump", "man", "prof"):
        rough = 0.0
    bump = rough * (0.0028 * S(t * 23.0) + 0.0030 * S(t * 14.3 + 1) + 0.0024 * S(t * 37.0 + 2))
    U = tr((0.0016 * rough * S(t * 17.0), 0, bump)) @ rot(rough * 0.0022 * S(t * 11.0 + 0.6), 4, "Y") @ rot(rough * 0.0018 * S(t * 9.1), 4, "X")
    nod = (0.10 * rough ** 0.5 * S(t * 11.5) + 0.05 * rough * S(t * 18.3 + 1), 0.10 * rough ** 0.5 * S(t * 4.1), 0.05 * rough * S(t * 6.3))
    lamp, brake, doors, jacket, dash, gain, steer = 1.0, 0.0, (0.0, 0.0), False, 1.0, 1.0, 0.02 * S(t * 2.3) + 0.012 * S(t * 5.1)
    lay = dict(d=run)
    BK = V3(BACK) + V3((0.9 * S(t * 0.9) + 0.5 * S(t * 2.1), 0, 0.22 * S(t * 1.7) + 0.10 * S(t * 4.3)))
    AH = V3(AHEAD) + V3((0.8 * S(t * 0.8 + 1), 0, 0.22 * S(t * 1.7) + 0.10 * S(t * 4.3)))
    jd = BI.talk(st.saysd, t)

    def drives(turn=0.0, nd=0.0, tilt=0.0, face=None, **k):
        O.at_wheel(dad, U, t, nod=0.02 + nd + 0.012 * S(t * 2.0), turn=turn + 0.02 * S(t * 0.9), tilt=tilt, steer=steer, sway=0.004 * S(t * 3.1), **k)
        yaw, pitch, lids = face or (0, 0, 0.92)
        dad.look(yaw, pitch, lids * blink)

    def talks(g, j, smile=0.0):
        for q in g.mouth:
            q.value = j if q.name == "open" else 0.0

    def trail(red=0.5, n=14, dens=0.30, z0=0.35, M=None):
        """The dust we pull behind us, red where the tail lights reach."""
        G = M if M is not None else Matrix()
        for k in range(n):
            a = (t * 0.55 + k / n) % 1.0
            side = S(k * 2.4 + math.floor(t * 0.55 + k / n) * 1.7)
            at = G @ V3((side * (0.5 + 1.5 * a), -3.1 - 15.0 * a, z0 + 1.15 * a + 0.25 * S(k * 1.3)))
            near = max(0.0, 1 - a * 4.0) * red
            c = (0.075 + 0.42 * near, 0.062 + 0.035 * near, 0.058 + 0.020 * near)
            fade = min(1.0, max(0.0, ((at - eye).length - 1.6) / 2.5))
            st.dust.set(k, at, eye, 0.55 + 2.7 * a, dens * min(1, a * 9) * (1 - a) * fade * min(1.0, 0.1 + going), c, 0.4 * t)
    talks(dad, jd)
    if w in ("hook", "under", "gone", "last"):                  # out of the back window
        if w != "gone":
            orb.set(BK, eye, 1.0, 3.7 if w != "under" else 2.6)
        trail(0.8, dens=0.26 if w != "under" else 0.10)
        F(0, (0.15, -0.12, 1.66), (0, -0.52, 1.2), 0.30, 0.55, WARM), F(1, (0.0, -0.75, 1.72), (0, -1.8, 0.9), 0.5, 5.0, TEAL)
        if w in ("hook", "last"):
            h = st.hand["l"]                                    # my arm on the back of the seat
            h.set((0.10, 0.07, 0.09, 0.13), 0.20)
            h.place(U @ grip(V3((-0.012, -0.452, 1.330)), V3((0.12, -0.16, 0.98)), V3((0.0, -0.99, -0.16))))
            F(2, (-0.10, -0.05, 1.60), (-0.01, -0.45, 1.38), 0.18, 1.5, WARM)
    elif w == "wide":
        drives(), me.sit(U)
        trail(1.0, dens=0.34)
        orb.set((-7.0, -150, 3.4), eye, 0.0)
    elif w == "cab":
        q = ease(t, t0 + 0.5, t0 + 0.9) - ease(t, t1 - 0.9, t1 - 0.5)
        drives(turn=0.12 * q, face=(-22 * q, 10 * q, 0.92))
        orb.set(V3((0.6, -95, 3.5)) + BK - V3(BACK), eye, 1.0, 3.4)
        trail(0.8, dens=0.18)
        F(0, (0.10, 0.80, 1.55), (0.30, -0.1, 1.45), 0.35, 5.5, WARM), F(1, (0.9, 0.75, 1.65), (0.35, -0.1, 1.45), 0.5, 7.0, TEAL), F(2, (-0.3, -0.05, 1.68), (-0.1, -0.5, 1.1), 0.3, 1.0, TEAL)
    elif w == "stop":
        brake = ease(t, ts - 0.05, ts + 0.08) - ease(t, td - 0.1, td)
        U = U @ rot(-0.030 * ease(t, ts, ts + 0.35) + 0.034 * ease(t, ts + 0.85, ts + 1.10) - 0.004 * ease(t, ts + 1.1, ts + 1.4), 4, "X")
        drives(), me.sit(U)
        g2 = 1 - ease(t, ts + 0.45, ts + 1.0) + ease(t, td + 0.30, td + 0.9)       # it stops a moment after us
        orb.set((-1.4 + 1.3 * S(t * 1.1) * g2, -70, 6.4 + 0.55 * g2 * S(t * 3.1)), eye, 1.0, 3.0)
        trail(0.6, dens=0.26)
        gain = 0.22
        F(0, (-2.4, 5.0, 3.2), (0, 0.8, 1.2), 1.4, 150, TEAL), F(1, (0.0, 0.60, 1.36), (0.1, -0.1, 1.5), 0.3, 3.2, WARM)
    elif w in ("pump", "man"):
        lamp, dash = 0.0, 0.7
        lay = dict(d=0.0)
        st.stop.place(tr((-2.75, 0.75, 0)))
        me.sit(U, turn=0.75) if w == "pump" else None
        O.at_wheel(dad, U, t, nod=0.05, turn=0.3)
        ms = BI.talk(st.sayss, t)
        k = ease(t, T("s1") + 1.25, T("s1") + 1.65) - ease(t, T("s1_e") + 0.1, T("s1_e") + 0.6)      # the finger, on "never"
        G = tr((-1.47, 0.02, 0)) @ rot(PI / 2 + 0.10, 4, "Z")
        hr = grip(V3((-1.02, 0.20, 1.150)).lerp(V3((-1.10, 0.215, 1.300)), k), V3((0.35, -0.90, 0.15)).lerp(V3((0.10, -0.12, 1.0)), k), V3((0.1, 0.1, -1)).lerp(V3((0.95, -0.25, 0.10)), k))
        hl = grip(V3((-0.975, -0.18, 1.155)), V3((0.40, 0.90, 0.05)), V3((0.05, 0.0, -1)))
        man.pose(G, lean=0.215, nod=-0.10 + 0.05 * ms + 0.02 * S(t * 1.4), turn=0.04 * S(t * 0.9), tilt=0.05, hands=(hl, hr))
        man.look(0, -4, 0.80 * blink), talks(man, ms)
        man.hands[0].set((0.55, 0.60, 0.65, 0.70), 0.45)
        man.hands[1].set((0.55 - 0.50 * k, 0.60 + 0.38 * k, 0.65 + 0.38 * k, 0.70 + 0.36 * k), 0.45 + 0.3 * k)
        if w == "man":
            F(0, (-0.55, 0.42, 1.30), (-1.35, 0.03, 1.50), 0.30, 5.0, (1.0, 0.86, 0.70)), F(1, (-0.45, -0.45, 1.55), (-1.35, 0.03, 1.55), 0.30, 3.2, (0.75, 0.86, 1.0))
            F(2, (-0.30, 0.10, 1.66), (-0.8, 0.3, 1.0), 0.3, 1.4, WARM)
        else:
            F(0, (-4.8, 5.6, 2.6), (-1.0, 0.3, 1.2), 1.6, 130, (1.0, 0.80, 0.62))
    elif w == "dad":
        q = ease(t, t0 + 0.7, t0 + 1.1) - ease(t, t0 + 2.3, t0 + 2.7)
        z = ease(t, T("d1_e") - 1.3, T("d1_e") - 0.9)
        drives(turn=0.10 + 0.34 * q + 0.10 * z, nd=-0.02, face=(-10 * q - 8 * z, 2, 0.88))
        orb.set(BK, eye, 1.0, 2.7)
        F(0, (-0.05, 0.62, 1.34), (0.33, -0.05, 1.55), 0.30, 3.6, WARM), F(1, (1.15, 0.55, 1.60), (0.36, -0.05, 1.5), 0.4, 6.5, TEAL), F(2, (-0.35, -0.38, 1.62), (0.3, -0.15, 1.6), 0.25, 1.6, (1.0, 0.86, 0.62))
    elif w == "prof":
        lay = dict(d=0.0)
        k = ease(t, T("test") - 0.55, T("test") + 1.10)
        far = 84.0 + 34.0 * k
        U = tr((0.62, far, -3.4 * ease(k, 0.10, 0.75))) @ rot(PI, 4, "Z")
        gain = 0.35 * (1 - k)
        rise = ease(t, T("test") + 0.10, T("test") + 2.1)
        orb.set((0.62, 84, 0.93 + 2.35 * rise + 0.12 * S(t * 2.3) * rise), eye, 0.45 + 0.55 * rise, 0.85 + 0.85 * rise, 1.15 * (1 - ease(t, T("test") + 0.5, T("test") + 1.8)))
        st.scope.place(tr((-0.33, 5.0, 0.0)) @ rot(-0.10, 4, "Z"))
        F(0, (-2.0, 3.2, 2.4), (-0.3, 5.0, 1.1), 0.6, 85, (0.80, 0.90, 1.0))
    elif w in ("laugh", "dad2", "ask", "eyes"):
        if w == "laugh":
            q = ease(t, t0 + 0.15, t0 + 0.45)
            ha = q * max(0.0, S((t - t0) * 21.0)) * (1 - 0.6 * ease(t, t0 + 0.9, t1))
            drives(turn=0.30, nd=-0.10 * q + 0.03 * ha, face=(-14, 3, 0.55))
            talks(dad, 0.42 * q + 0.20 * ha)
        elif w == "dad2":
            orb.set(AH, eye, 1.0, 2.7)
            drives(turn=0.0, nd=-0.03, face=(0, 0, 1.3))
        elif w == "ask":
            q = ease(t, T("h3") + 1.0, T("h3") + 1.5)
            drives(turn=0.20 * (1 - q) + 0.10 * q, face=(-6 - 14 * q, -9 * q, 0.95))
        else:
            q = ease(t, T("h4") + 1.05, T("h4") + 1.55)
            drives(turn=0.22 * q, nd=0.15 * q, face=(-16 * q, 16 * q, 0.92))
        front = 9.0 if w == "dad2" else 2.0
        F(0, (0.10, 0.70, 1.40), (0.36, -0.05, 1.56), 0.26, 3.2 if w != "ask" else 2.2, WARM), F(1, (1.15, 0.55, 1.60), (0.36, -0.05, 1.5), 0.4, 6.0, TEAL), F(2, (0.0, 2.4, 1.75), (0.36, -0.05, 1.55), 0.35, front * 2.2, (1.0, 0.88, 0.66))
        F(3, (-0.35, -0.38, 1.62), (0.3, -0.15, 1.6), 0.25, 1.1, (1.0, 0.86, 0.62))
    elif w in ("front", "us", "chase", "close"):                # over the dashboard
        if w in ("chase", "close"):
            lay = dict(d=run if w == "chase" else 78.0 + 26.0 * ease(t, t0 - 0.5, t1 - 0.25), shift=SHIFT, road=False)
        steer += 0.10 * S(t * 3.3) * (w == "chase")
        drives()
        at, sp, sz, kk = AH, 0.0, 2.7, 1.0
        if w == "front":
            kk = ease(t, T("there") - 0.18, T("there") + 0.12)
        if w == "close":
            q = ease(t, t0 - 0.35, t1 - 0.12) ** 1.6
            at = AH.lerp(V3((0.0, 7.4, 1.08)), q)
            sp, sz, kk = 1.15 * ease(q, 0.35, 0.80), 2.7 + (0.62 - 2.7) * q, 1.0 + 0.9 * q
            brake = ease(t, t1 - 0.45, t1 - 0.3)
            U = U @ rot(-0.030 * brake, 4, "X")
            nod = (nod[0] + 0.42 * brake * abs(S((t - t1) * 14)), nod[1], nod[2])
        r = 0.0
        if w == "us":
            r = ease(t, T("h3b") + 0.95, T("h3b") + 1.45)
            at, sz, kk = V3((-0.10 + 0.10 * S(t * 0.8), 40.0, 2.35 - 1.45 * r + 0.06 * S(t * 3.3) * (1 - r))), 1.15 - 0.55 * r, 1 - r
            if r > 0.02:                                        # it was never a light: it is a car, and we are behind it
                CP = tr((-0.10, 42.6, 0.002 * S(t * 19))) @ rot(0.0025 * S(t * 7.0), 4, "Y")
                st.copy.place(CP)
                for i, x in enumerate((-0.80, 0.80)):
                    p = CP @ V3((x, -2.62, 0.80))
                    st.redh[i](p, eye, 1.35, 0.75 * r)
                    st.reds[i].matrix_world = tr(p) @ Matrix.Diagonal((0.13, 0.03, 0.055, 1))
                F(3, CP @ V3((0, -7.0, 3.0)), CP @ V3((0, -1, 1.0)), 1.2, 170 * r, TEAL)
        orb.set(at, eye, kk, sz, sp, ground=1.0 if w != "close" else 0.35, glow=1.0)
        F(0, (-0.30, 0.25, 1.67), (-0.05, 0.72, 1.12), 0.25, 0.95, WARM), F(1, (0.0, 1.45, 2.1), (0, 0.6, 1.1), 0.7, 6.0, TEAL), F(2, (0.0, -0.35, 1.62), (0.35, 0.4, 1.05), 0.3, 1.3, TEAL)
    elif w == "turn":
        lay = dict(d=26.0)
        n, x, y, a, dt_ = 40, 0.0, -9.5, 0.0, max(0.0, s) / 40
        for i in range(n):
            q = i * dt_
            a = 0.86 * ease(q, 0.55, 1.75)
            x, y = x - S(a) * 9.5 * dt_, y + C(a) * 9.5 * dt_
        berm = 0.10 * math.exp(-((x + 3.3) / 0.6) ** 2) + 0.03 * S(y * 2.1) * ease(-x, 2.5, 3.5)
        U = tr((x, y, berm)) @ rot(a, 4, "Z") @ rot(0.05 * math.exp(-((x + 3.6) / 0.9) ** 2) * (1 if x > -3.6 else -1), 4, "X")
        steer = -0.9 * ease(s, 0.4, 0.8) + 0.9 * ease(s, 1.4, 1.9)
        drives(), me.sit(U)
        orb.set((-46, 78, 4.2), eye, 1.0, 3.3)
        trail(0.9, dens=0.30, M=U)
        brake = ease(s, 0.1, 0.25) - ease(s, 0.9, 1.1)
    elif w in FOUND:
        lay = dict(d=D1, shift=SHIFT, road=False)
        doors = (1.10, 1.10)
        lamp, gain, jacket, steer = 0.85, 0.16, True, 0.35
        slow = math.exp(-max(0.0, t - T("f2")) * 0.02)
        nod = (0.17 * slow * S(t * 7.2), 0.10 * S(t * 3.1), 0.03 * S(t * 4.0))
        for i, p in enumerate(ute.lamps()):
            if w in ("found",):
                st.flare[i](p + V3((0, 0.12, 0)), eye, 0.92, 0.55), None
        if w in ("found", "dent", "inside"):                    # dust still hangs in the light: they only just stopped
            for k in range(8):
                a = (t * 0.10 + k / 8) % 1.0
                at = V3((0.95 * S(k * 2.4), 2.7 + 2.6 * a, 0.70 + 0.35 * a + 0.10 * S(k * 1.9 + t * 0.4)))
                near = min(1.0, max(0.0, ((at - eye).length - 1.4) / 2.0))
                st.beam.set(k, at, eye, 1.05 + 0.60 * a, 0.085 * S(PI * a) * near, (0.52, 0.42, 0.28), 0.3 * t)
        if w == "found":
            F(0, (1.4, 12.5, 2.2), (0, 0.6, 1.0), 1.2, 420, (1.0, 0.88, 0.68)), F(1, (0.0, 0.30, 1.66), (0, -0.2, 0.9), 0.4, 5.0, WARM), F(2, (-4.0, -2.0, 3.0), (0, 0, 1.2), 1.2, 160, TEAL)
        elif w == "inside":
            F(0, (0.15, 0.35, 1.68), (0, -0.15, 0.8), 0.4, 6.5, WARM), F(1, (3.4, 2.6, 2.4), (0.6, 0.2, 1.0), 0.9, 90, (1.0, 0.86, 0.66)), F(2, (-2.6, -0.5, 2.0), (-0.5, 0, 1.0), 0.8, 40, TEAL)
        elif w == "dent":
            n_, P0 = V3(DN), V3(DENT)
            q = ease(t, t0 - 0.2, t0 + 0.75)
            h = st.hand["r"]
            h.set((0.10, 0.08, 0.10, 0.14), 0.18)
            side = V3((0.8912, 0.4536, 0))
            h.place(grip(P0 + n_ * (0.045 + 0.16 * (1 - q)) + side * 0.030 + V3((0, 0, -0.150 - 0.16 * (1 - q))), V3((0, 0, 1)) - n_ * 0.10 - side * 0.22, -n_ + V3((0, 0, -0.08))))
            F(0, (-2.62, 0.42, 1.36), DENT, 0.10, 34, (1.0, 0.88, 0.68)), F(1, (-0.75, 2.6, 1.9), DENT, 0.6, 16, TEAL)
        elif w == "dog":
            F(0, (-0.75, -0.10, 1.62), (-0.10, 0.72, 1.18), 0.22, 2.6, (1.0, 0.88, 0.68)), F(1, (0.4, 1.7, 1.9), (-0.1, 0.72, 1.18), 0.5, 7.0, TEAL)
        elif w == "jacket":
            q = ease(t, T("f5") + 0.15, T("f5") + 0.95)
            h = st.hand["l"]
            h.set((0.25, 0.30, 0.36, 0.42), 0.30)
            h.place(grip(L(-0.045 + 0.10 * (1 - q), -0.095 - 0.42 * (1 - q), -0.47), Dv(-0.62, 0.72, -0.18), Dv(-0.12, -0.12, -1.0)) @ rot(0.03 * S(t * 2.2), 4, "Z"))
            F(0, (-1.55, 1.30, 2.05), (-0.45, -0.05, 0.9), 0.4, 26, (1.0, 0.88, 0.68)), F(1, (0.2, 0.3, 1.68), (-0.4, -0.2, 0.9), 0.3, 3.0, WARM), F(2, (-2.6, -0.4, 1.8), (-0.5, 0, 0.9), 0.5, 18, TEAL)
        elif w == "prints":
            st.patch.place(tr((-1.62, -0.55, -0.005)) @ rot(2.56, 4, "Z"))
            F(0, (-1.02, -3.6, 0.62), (-3.0, -2.6, 0.0), 0.10, 95, (1.0, 0.88, 0.66)), F(1, (-1.4, 1.6, 2.4), (-2.6, -2.0, 0), 0.8, 26, TEAL), F(2, (-1.05, -1.2, 0.60), (-2.6, -1.4, 0.0), 0.08, 16, (1.0, 0.86, 0.62))
        elif w == "dad3":
            q = ease(t, t0 + 0.10, t0 + 0.45)
            P = V3((0.78, 4.10, 0))
            a = math.atan2(eye.x - P.x, -(eye.y - P.y))
            dad.pose(tr(P) @ rot(a + 0.55 * (1 - q), 4, "Z"), lean=0.02, nod=0.02 + 0.05 * jd, turn=-0.22 * (1 - q), tilt=0.02, hands=(None, None))
            dad.look(0, 2, 1.0 * blink)
            F(0, (-0.7, 3.0, 1.15), P + V3((0, 0, 1.62)), 0.35, 42, (1.0, 0.88, 0.66)), F(1, (2.6, 5.4, 2.2), P + V3((0, 0, 1.6)), 0.6, 34, TEAL), F(2, (1.9, 2.4, 1.9), P + V3((0, 0, 1.6)), 0.4, 26, TEAL)
    elif w in ("mirror", "slam"):
        vc = ute.aim(U.inverted() @ eye, (-1.9, -60.0, 1.75))
        if w == "mirror":
            far, sp, kk, z = 26.0 + 9.0 * s, 1.15, 1.0, 0.95
        else:
            a1, a2, go_ = T("slam1"), T("slam1") + 0.34, T("move")
            far = 60.0 + 7.0 * ease(t, t0, go_ - 0.2)
            q = ease(t, go_ - 0.10, go_ + 1.6)
            kk = 1.0 - 0.75 * max(0.0, 1 - abs(t - a1 - 0.06) / 0.07) - 0.75 * max(0.0, 1 - abs(t - a2 - 0.06) / 0.07)
            sp, z = 1.15 * (1 - q), 0.95 + 1.35 * q + 0.16 * q * S(t * 3.1)
            far -= 12.0 * q
        orb.set((-2.2 + 0.5 * S(t * 1.2) * (w == "slam"), -far, z), vc, kk, 1.0 if w == "mirror" else 1.0 + 0.7 * (1 - sp / 1.15), sp)
        F(0, (-0.55, 0.30, 1.62), (-1.05, 0.72, 1.2), 0.25, 0.9, WARM), F(1, (-2.2, -0.4, 2.0), (-1.05, 0.6, 1.2), 0.5, 12, TEAL)
    elif w == "both":
        brake = ease(t, ts - 0.05, ts + 0.08) - ease(t, td - 0.1, td)
        U = tr((0, 0, bump))
        g2 = 1 - ease(t, ts + 0.35, ts + 0.9) + ease(t, td + 0.30, td + 0.9)
        drives(), me.sit(U)
        orb.set((-0.10 + 0.22 * g2 * S(t * 1.5), -20.0, 3.05 + 0.13 * g2 * S(t * 3.3)), eye, 0.85, 0.50, ground=0.45)
        trail(1.0, dens=0.34)
        F(0, (-1.8, -6.5, 2.6), (0, -1.5, 1.0), 0.8, 70, WARM)
    elif w == "clock":
        q = 0.0
        F(0, (-0.45, 0.10, 1.60), (-0.05, 0.73, 1.17), 0.25, 1.5, WARM), F(1, (0.3, 1.5, 1.9), (-0.1, 0.72, 1.18), 0.5, 6.0, TEAL), F(2, (0.0, 2.6, 1.6), (0, 0.7, 1.2), 0.4, 6.0, (1.0, 0.88, 0.66))
        _ = q
    land.set(**lay)
    ute.set(U, doors, lamp, brake, dash, steer, run, nod, jacket, gain)
    st.cam_o.data.dof.focus_distance = focus(st, f)


FOCUS = dict(hook=(1.2, -95, 3.3), under=(1.2, -95, 3.3), wide=(0, 0, 1.0), cab=(0.35, -0.05, 1.55), stop=(0, 1.0, 1.2), pump=(-1.2, 0.2, 1.4), man=(-1.33, 0.02, 1.55), dad=(0.33, 0.0, 1.58), prof=(0.6, 84, 1.2), gone=(0, -40, 1.3), laugh=(0.33, 0, 1.58), front=(-0.1, 8.0, 1.2),
             dad2=(0.33, 0.0, 1.58), turn=(-1.0, 1.5, 1.0), chase=(-0.1, 6.0, 1.2), close=(-0.1, 6.0, 1.2), found=(0, 1.8, 1.0), inside=(0.1, 0.1, 1.0), dent=DENT, dog=(-0.14, 0.73, 1.2), jacket=(-0.40, -0.05, 0.85), prints=(-2.4, -1.8, 0), dad3=(0.72, 4.18, 1.68),
             mirror=(-1.6, -8.0, 1.5), slam=(-1.6, -14.0, 1.5), both=(0, -2.6, 1.0), ask=(0.33, 0.0, 1.58), us=(-0.1, 8.0, 1.2), eyes=(0.33, 0.0, 1.58), clock=(-0.04, 0.72, 1.17), last=(1.2, -95, 3.3))


def focus(st, f):
    from mathutils import Vector as V3
    w, t0, t1 = shot(st.T, f["t"])
    p = FOCUS[w]
    if w in ("mirror", "slam"):
        return 3.2
    if w == "jacket" and f["t"] > st.T("f5") + 0.6:              # from the seat to my own arm
        return 0.90 - 0.36 * ease(f["t"], st.T("f5") + 0.6, st.T("f5") + 1.1)
    return max(0.12, -(f["cam"].inverted() @ V3(p)).z)


def movers(st):
    import outback as O
    mesh = lambda *r: [o for q in r for o in O.fam(q) if o.type in ("MESH", "CURVE")]    # noqa: E731
    return dict(ute=mesh(st.ute.root), dad=st.dad.parts(), man=st.man.parts(), mine=mesh(*[h.root for h in st.hand.values()]), stop=mesh(st.stop.root)), ("o_way", "o_plain", "o_disc", "o_spx", "o_stones", "o_patch", "o_rim", "o_glass", "o_windgl", "o_reargl", "mee", "o_scrub")


ONE, AIR = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.06, fadein=0.03)
E0 = (-0.42, -0.10, 1.475)
EP = dict(
    slug="minmin", look="minmin", build=build, animate=animate, focus=focus, movers=movers, live=True, bed_vol=0.92,
    cap_y=[("there-0.30", "d2-0.15", 1170), ("f1-0.15", "f2-0.12", 1170), ("h3b-0.15", "h4-0.15", 1170)], pairs=[("dad", "ute"), ("man", "ute"), ("mine", "ute"), ("man", "stop"), ("dad", "man")],
    choices=[], black_from=None,
    say=[
        dict(id="a1", text="That light has been behind us since sunset.", pre=0.35, post=0.20), dict(id="a2", text="And there's no car under it.", post=0.65),
        dict(id="b1", text="Outback Queensland. Just me, my dad, and an empty road.", post=0.30),
        dict(id="b2", text="People out here call it the Min Min light.", post=0.35),
        dict(id="b2b", text="We stop, it stops. We drive, it drives.", post=0.60, marks={"stop": "stop", "drive": "drive"}),
        dict(id="b3", text="The old man at the gas pump told us the one rule.", post=0.35),
        dict(id="s1", text="Let it follow you, mate. Just never follow it.", voice="stocky", post=0.70),
        dict(id="d1", text="It's only headlights. Some car, miles away. The night air bends the light.", voice="ozdad", post=0.35),
        dict(id="b4", text="And he's right. A professor tested it, with a car six miles away.", post=0.75, marks={"test": "tested"}),
        dict(id="e1", text="Then, in the middle of the night, it was gone.", post=0.35),
        dict(id="e1b", text="Dad laughed. And there it was. In front of us.", post=0.75, marks={"there": "there"}),
        dict(id="d2", text="Somebody's broken down out there.", voice="ozdad", post=0.40),
        dict(id="e2", text="He turned off the road.", post=0.95),
        dict(id="f1", text="We drove and drove. It never got any closer.", post=0.35), dict(id="f1b", text="Then, all at once, it did.", post=0.95),
        dict(id="f2", text="A car. Lights on. Doors open. Nobody inside.", post=0.45, marks={"nobody": "Nobody"}),
        dict(id="f3", text="Same dent as ours. Same little dog. Still nodding.", post=0.55, marks={"same2": "Same@2"}),
        dict(id="f4", text="And on the seat, my jacket.", post=0.40, gain=1.4), dict(id="f5", text="I was wearing my jacket.", post=0.75),
        dict(id="g1", text="Two sets of footprints led off into the dark. One big. One small.", post=0.65),
        dict(id="d3", text="Get in the car. Now.", voice="ozdad", post=0.45),
        dict(id="h1", text="We drove away. I watched the mirror.", post=0.45), dict(id="h1b", text="Two doors slammed. And the light started to move.", post=0.85, marks={"slam1": "slammed", "move": "started"}),
        dict(id="h2", text="We stop, it stops. We drive, it drives.", post=0.55, marks={"stop2": "stop", "drive2": "drive"}),
        dict(id="h3", text="I said, Dad, what if that's us back there?", post=0.30), dict(id="h3b", text="What if we're the light?", post=0.95),
        dict(id="h4", text="He didn't answer. He just looked at the clock.", post=0.25, marks={"clock": "clock"}), dict(id="h4b", text="6:52.", post=0.60),
        dict(id="h5", text="It's been 6:52 since sunset.", post=0.65),
    ],
    spoken={"6:52": "six fifty-two"},
    camera=[
        ("0", *look((-0.20, 0.06, 1.505), (0.10, -6, 1.40), 27, "cut")), ("a2-0.12", *look((-0.13, -0.04, 1.490), (0.22, -6, 1.43), 30)),
        ("a2-0.12", *look((0.02, -0.38, 1.46), (1.2, -95, 2.6), 62, "cut")), ("b1-0.15", *look((0.03, -0.39, 1.46), (1.2, -95, 2.7), 82)),
        ("b1-0.15", *look((4.4, -13.5, 5.6), (-0.6, 9, 0.6), 30, "cut")), ("b2-0.15", *look((3.4, -18.5, 9.0), (-0.4, 9, 0.8), 30)),
        ("b2-0.15", *look((-0.13, 0.56, 1.455), (0.300, -0.50, 1.445), 20.5, "cut")), ("b2b-0.15", *look((-0.12, 0.555, 1.455), (0.300, -0.50, 1.450), 21.0)),
        ("b2b-0.15", *look((-0.7, 9.4, 1.95), (0.0, -3.0, 1.66), 36, "cut")), ("b3-0.15", *look((-0.5, 9.0, 1.88), (0.0, -3.0, 1.70), 37)),
        ("b3-0.15", *look((-4.4, 6.0, 1.45), (-1.30, 0.1, 1.15), 34, "cut")), ("s1-0.12", *look((-4.2, 5.5, 1.45), (-1.42, 0.1, 1.20), 35)),
        ("s1-0.12", *look((-0.36, 0.06, 1.500), (-1.36, 0.045, 1.500), 33, "cut")), ("d1-0.15", *look((-0.40, 0.055, 1.500), (-1.36, 0.040, 1.515), 36)),
        ("d1-0.15", *look((-0.47, 0.34, 1.480), (0.34, -0.06, 1.545), 34, "cut")), ("b4-0.15", *look((-0.42, 0.32, 1.485), (0.34, -0.06, 1.550), 37)),
        ("b4-0.15", *look((0.0, 0.0, 1.42), (0.22, 84, 2.1), 92, "cut")), ("e1-0.15", *look((0.0, 0.0, 1.42), (0.30, 84, 2.9), 98)),
        ("e1-0.15", *look((-0.16, 0.02, 1.500), (0.05, -6, 1.42), 28, "cut")), ("e1b-0.15", *look((-0.10, -0.10, 1.490), (0.12, -6, 1.44), 32)),
        ("e1b-0.15", *look((-0.40, 0.38, 1.480), (0.34, -0.05, 1.560), 37, "cut")), ("there-0.30", *look((-0.39, 0.38, 1.480), (0.34, -0.05, 1.560), 38)),
        ("there-0.30", *look((-0.30, -0.22, 1.500), (0.40, 6.0, 1.86), 26, "cut")), ("d2-0.15", *look((-0.27, -0.12, 1.495), (0.40, 6.0, 1.90), 27.5)),
        ("d2-0.15", *look((0.02, 0.505, 1.500), (0.34, -0.10, 1.575), 38, "cut")), ("e2-0.15", *look((0.04, 0.495, 1.500), (0.34, -0.10, 1.580), 40)),
        ("e2-0.15", *look((3.0, -15.5, 4.3), (-4.0, 8.0, 0.8), 29, "cut")), ("f1-0.15", *look((2.2, -14.5, 5.0), (-9.0, 8.0, 1.2), 29)),
        ("f1-0.15", *look((-0.34, -0.24, 1.505), (0.38, 6.0, 1.84), 25.5, "cut")), ("f1b+0.45", *look((-0.30, -0.14, 1.495), (0.38, 6.0, 1.88), 27)),
        ("f1b+0.45", *look((-0.28, -0.10, 1.490), (0.30, 6.0, 1.80), 27.5, "cut")), ("f2-0.12", *look((-0.22, 0.04, 1.490), (0.08, 6.0, 1.52), 30)),
        ("f2-0.12", *look((0.10, 9.6, 1.52), (0.0, 0.6, 1.08), 37, "cut")), ("nobody-0.15", *look((0.04, 7.7, 1.50), (0.0, 0.6, 1.06), 38)),
        ("nobody-0.15", *look((2.55, 1.35, 1.62), (0.02, -0.02, 1.08), 33, "cut")), ("f3-0.12", *look((2.20, 1.15, 1.58), (0.0, 0.0, 1.08), 34)),
        ("f3-0.12", *look((-1.74, 1.82, 1.12), DENT, 41, "cut")), ("same2-0.12", *look((-1.70, 1.72, 1.09), DENT, 43)),
        ("same2-0.12", *look((-0.70, 0.30, 1.40), (-0.075, 0.735, 1.185), 40, "cut")), ("f4-0.12", *look((-0.62, 0.36, 1.37), (-0.075, 0.735, 1.185), 43)),
        ("f4-0.12", *look((-1.30, 0.34, 1.62), (-0.42, -0.08, 0.88), 32, "cut")), ("f5", *look((-1.22, 0.31, 1.57), (-0.42, -0.08, 0.89), 33)), ("g1-0.15", *look((-1.23, 0.31, 1.58), (-0.42, -0.08, 0.89), 33)),
        ("g1-0.15", *look((-1.42, 0.02, 1.52), (-2.05, -1.35, 0.0), 30, "cut")), ("g1+1.2", *look((-1.46, -0.08, 1.52), (-2.5, -2.0, 0.0), 30)), ("d3-0.15", *look((-1.62, -0.55, 1.46), (-4.2, -4.8, 0.05), 31)),
        ("d3-0.15", *look((-0.22, 5.55, 1.50), (0.76, 4.12, 1.66), 42, "cut")), ("h1-0.15", *look((-0.16, 5.45, 1.50), (0.76, 4.12, 1.67), 44)),
        ("h1-0.15", *look((-0.40, -0.06, 1.475), (-1.040, 0.71, 1.245), 58, "cut")), ("h1b-0.15", *look((-0.42, -0.04, 1.470), (-1.055, 0.70, 1.235), 72)),
        ("h1b-0.15", *look((-0.44, 0.00, 1.460), (-1.070, 0.70, 1.232), 96, "cut")), ("h2-0.15", *look((-0.45, 0.01, 1.458), (-1.072, 0.70, 1.232), 112)),
        ("h2-0.15", *look((0.9, -31.0, 3.0), (-0.25, 0.0, 1.7), 60, "cut")), ("h3-0.15", *look((0.8, -30.2, 2.9), (-0.25, 0.0, 1.7), 62)),
        ("h3-0.15", *look((-0.47, 0.32, 1.480), (0.34, -0.06, 1.545), 36, "cut")), ("h3b-0.15", *look((-0.43, 0.30, 1.485), (0.34, -0.06, 1.550), 39)),
        ("h3b-0.15", *look((-0.30, -0.20, 1.500), (0.36, 6.0, 1.80), 27, "cut")), ("h3b+0.80", *look((-0.28, -0.14, 1.498), (0.30, 6.0, 1.78), 28)), ("h4-0.15", *look((-0.20, 0.16, 1.490), (-0.10, 6.0, 1.52), 46)),
        ("h4-0.15", *look((0.04, 0.495, 1.490), (0.34, -0.10, 1.570), 40, "cut")), ("clock-0.10", *look((0.05, 0.490, 1.490), (0.34, -0.10, 1.565), 42)),
        ("clock-0.10", *look((-0.12, 0.22, 1.290), (0.012, 0.735, 1.186), 40, "cut")), ("h5-0.12", *look((-0.09, 0.28, 1.275), (0.030, 0.735, 1.182), 45)),
        ("h5-0.12", *look((-0.08, -0.16, 1.480), (0.24, -6, 1.45), 33, "cut")), ("end", *look((-0.20, 0.06, 1.505), (0.10, -6, 1.40), 27)),
    ],
    mix=[
        *[("ute_drive", a, b, v, AIR) for a, b, v in (("0", "b1-0.15", 0.24), ("b2-0.15", "b2b-0.15", 0.24), ("d1-0.15", "b4-0.15", 0.20), ("e1-0.15", "e2-0.15", 0.22), ("h1-0.15", "h1b-0.15", 0.26), ("h1b-0.15", "h2-0.15", 0.17),
                                                          ("h3-0.15", "clock-0.10", 0.20), ("clock-0.10", "h5-0.12", 0.12), ("h5-0.12", "end", 0.24))],
        ("ute_drive", "b1-0.15", "b2-0.15", 0.26, dict(fade=0.06, fadein=0.03, lp=1500)), ("night_plains", "b1-0.15", "b2-0.15", 0.16, AIR),
        ("ute_drive", "b2b-0.15", "stop+0.10", 0.30, dict(fade=0.35, fadein=0.03)), ("ute_brake", "stop-0.02", "stop+1.9", 0.42, ONE), ("ute_idle", "stop+0.30", "drive+0.25", 0.22, dict(fade=0.25, fadein=0.25)), ("far_brake", "stop+0.72", "b3-0.15", 0.50, ONE),
        ("floor_it", "drive-0.02", "b3-0.15", 0.26, dict(loop=False, fade=0.25, fadein=0.04)), ("night_plains", "b2b-0.15", "b3-0.15", 0.18, AIR),
        ("noon_field", "b3-0.15", "d1-0.15", 0.20, AIR), ("pump_bell", "b3+0.10", "b3+2.2", 0.36, ONE), ("pump_bell", "b3+1.55", "s1+0.55", 0.24, ONE), ("tin_tick", "b3-0.15", "d1-0.15", 0.10, AIR), ("trunk_creak", "s1-0.10", "s1+2.2", 0.16, ONE),
        ("night_plains", "b4-0.15", "e1-0.15", 0.26, AIR), ("far_ute", "b4-0.15", "test+0.6", 0.24, dict(fade=1.2, fadein=0.05)),
        ("lamp_off", "e1-0.14", "e1+0.8", 0.30, ONE), ("lamp_on", "there-0.06", "there+0.88", 0.55, ONE),
        ("ute_rough", "e2-0.15", "f2-0.75", 0.34, dict(fade=0.25, fadein=0.10)), ("cloth_tilt", "e2+0.15", "e2+2.0", 0.22, ONE), ("dog_nod", "f1-0.15", "f1b+0.40", 0.12, AIR),
        ("light_rush", "f2-2.22", "f2+0.12", 0.50, ONE), ("ute_brake", "f2-0.75", "f2+1.0", 0.27, ONE),
        ("night_plains", "f2-0.12", "h1-0.15", 0.24, AIR), ("tin_tick", "f2+0.35", "h1-0.15", 0.30, AIR), ("ute_idle", "f2-0.12", "h1-0.15", 0.10, dict(fade=0.05, fadein=0.03, lp=700)),
        ("hand_glass", "f3+0.55", "f3+1.4", 0.42, ONE), ("dog_nod", "same2-0.12", "f4-0.12", 0.52, AIR), ("curtain_wind", "f4-0.10", "g1-0.15", 0.12, AIR), ("wool_coat", "f5+0.05", "g1", 0.30, ONE),
        ("ute_door", "h1-0.62", "h1+0.75", 0.42, ONE), ("floor_it", "h1-0.10", "h1+2.4", 0.30, dict(loop=False, fade=0.6, fadein=0.05)),
        ("far_doors", "slam1", "h2-0.10", 0.66, dict(loop=False, fade=0.5, fadein=0.002)), ("far_ute", "move-0.1", "h2-0.15", 0.36, dict(fade=0.1, fadein=0.6)),
        ("ute_drive", "h2-0.15", "stop2+0.10", 0.28, dict(fade=0.30, fadein=0.03, lp=1700)), ("ute_brake", "stop2-0.02", "drive2+0.1", 0.36, ONE), ("far_brake", "stop2+0.62", "h3-0.15", 0.44, ONE), ("ute_drive", "drive2", "h3-0.15", 0.26, dict(fade=0.06, fadein=0.35, lp=1700)),
        ("far_ute", "h3b-0.15", "h4-0.15", 0.30, AIR), ("lamp_buzz", "clock-0.10", "h5-0.12", 0.26, AIR), ("lamp_buzz", "h5-0.12", "end", 0.08, AIR),
    ],
    sound=dict(drone=[("0", 0.34), ("a2", 0.44), ("b1", 0.22), ("b2", 0.28), ("stop", 0.40), ("drive", 0.34), ("b3", 0.10), ("s1", 0.16), ("d1", 0.22), ("b4", 0.18), ("test+1", 0.30), ("e1", 0.40), ("there-0.1", 0.10), ("there+0.1", 0.46), ("e2", 0.36), ("f1", 0.40), ("f1b", 0.52),
                      ("f2", 0.30), ("nobody", 0.38), ("same2", 0.42), ("f4", 0.34), ("f5", 0.54), ("g1", 0.38), ("d3", 0.48), ("h1", 0.34), ("slam1", 0.46), ("move", 0.52), ("h2", 0.38), ("h3", 0.34), ("h3b", 0.46), ("h3b_e+0.2", 0.60), ("h4", 0.34), ("clock", 0.40), ("h5", 0.40), ("end", 0.34)],
               booms=[("a2-0.10", 0.26), ("there", 0.36), ("f2-0.12", 0.28), ("f5+0.10", 0.28), ("slam1", 0.24), ("h3b+1.00", 0.42), ("clock", 0.26)], heart=[("f3", "g1"), ("h1b", "h2-0.2")], sting=[]),
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

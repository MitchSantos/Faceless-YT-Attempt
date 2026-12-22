"""Nightmare Minutes EP02: The Wolf That Walks You Home. A decision story: freeze, two options, five seconds, the wrong
choice, a tape rewind to the very same frame, and why.

Folklore: the okuri-okami / okuri-inu, the "sending-off wolf" of Japanese mountain roads. It attacks a traveller who falls;
one who falls should say "dokkoisho" and pretend to be resting; at home it is thanked with salt or a straw sandal
(regional accounts, e.g. the Nichibunken yokai database). The second set of tracks is our own ending. No gore."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import math  # noqa: E402
import random  # noqa: E402

HOUSE, GATE = 78.0, 73.0
FLOOR = 0.165


def build(st):
    import bpy
    from mathutils import Vector
    import detail as D
    import nstage
    import village as V
    import wolf as WF
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5))
    keep = ("moon", "cam", "torch")
    for o in list(bpy.data.objects):                       # only the ground, the fog box, the moon and the camera are reused
        mt = o.data.materials[0].name if o.type == "MESH" and o.data.materials else ""
        if not (o.name in keep or mt.startswith("fog") or (mt.startswith("ground") and o.dimensions.x > 40)):
            bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        if o.type == "MESH":
            if o.data.materials[0].name.startswith("fog"):
                o.location, o.scale = (0, 42, 6), (24, 62, 6.5)
                st.fog = o.data.materials[0].node_tree.nodes["Principled Volume"].inputs
            else:
                o.location, o.scale = (0, 42, -0.03), (1, 1.6, 1)
    bpy.data.objects["torch"].data.energy = 0
    st.bg = sc.world.node_tree.nodes["Background"].inputs
    st.cam_o = sc.camera
    st.cam_o.data.dof.aperture_fstop = 3.2
    st.jizo = [V.jizo(-1.24, 45.2 + 0.62 * k, math.radians(62 + 9 * k), random.Random(50 + k), s=(1.0, 1.12, 0.92)[k]) for k in range(3)]
    st.glow, st.paper = V.farmhouse(HOUSE, random.Random(3))
    V.gate(GATE, random.Random(6))
    # the yard: packed dirt at night, wet and marked in the morning
    yd = D.mat("yard", (0.100, 0.075, 0.052), 0.95, (0.052, 0.040, 0.029), 2.4, 0.5)
    import numpy as np
    st.yard = V.grid("yard", 60, 60, lambda u, v: (-6.5 + 13.4 * u, GATE + 0.9 + 6.6 * v, FLOOR - 0.012 + 0.010 * V.nz(u * 13, v * 6, 1.5)), yd)
    wl, tl = [], []
    for k in range(9):                                      # a wolf's straight line of paws, up to where it sat down
        wl.append((0.74 + 0.045 * (-1) ** k, GATE + 0.55 + 0.36 * k, 2 * (-1) ** k, 0))
    wl += [(0.68, GATE + 3.62, 4, 0), (0.83, GATE + 3.66, -5, 0)]
    for k in range(6):                                      # long bare feet, right beside it, all the way to the step
        sd = 1 if k % 2 else -1
        tl.append((0.02 + 0.105 * sd, GATE + 0.75 + 0.66 * k, 4 * sd, sd))
    st.mud = V.tracks(-1.5, 2.1, GATE + 0.15, HOUSE - 1.42, wl, tl)
    st.sandal = V.sandal(0.17, HOUSE - 1.10, 0.302, 0.35)
    st.salt = V.salt(0.52, HOUSE - 1.12, 0.302, random.Random(2))
    st.hand = handprint(0.44, HOUSE + 0.004, 1.72)
    st.tall = V.tall_one(sc)
    st.ch = V.Chochin(sc)
    st.wolf = WF.Wolf(sc)
    r = random.Random(21)
    V.road(-18, GATE + 1.2)
    keepers = [(-1.24, 45.2 + 0.62 * k, 0.75) for k in range(3)] + [(-2.0, 56.6, 0.85), (-2.15, 5.8, 0.85), (1.75, 66.2, 0.95)]
    V.grove(r, -18, GATE - 0.8, keep=keepers, count=1050)
    D.forest(random.Random(9), bpy.data.materials["bark"], y0=-18, y1=100, xmin=5.5, count=80,
             keep=[(x, y) for x in range(-8, 9, 1) for y in range(int(GATE) - 1, 90, 1)])
    ug = random.Random(31)
    D.undergrowth(ug, -18, int(GATE), slabs=False, density=0.55)
    st.moon = bpy.data.objects["moon"]
    st.moon2 = st.moon.copy()
    st.moon2.data = st.moon.data.copy()
    sc.collection.objects.link(st.moon2)
    st.moon.location, st.moon2.location = (4, 140, 45), (5, -90, 40)
    for o, q in ((st.moon, (0, 60, 0)), (st.moon2, (0, 20, 0))):
        o.rotation_euler = (Vector(q) - o.location).to_track_quat("-Z", "Y").to_euler()
        o.data.color = (0.52, 0.74, 0.88)
    sn = bpy.data.lights.new("dawn", "SUN")
    sn.color, sn.angle = (1.0, 0.72, 0.52), 0.12
    st.sun = bpy.data.objects.new("dawn", sn)
    sc.collection.objects.link(st.sun)
    st.sun.rotation_euler = Vector((0.62, 0.30, -0.62)).to_track_quat("-Z", "Y").to_euler()
    sc.cycles.volume_step_rate, sc.cycles.volume_max_steps = 4.0, 64
    sc.view_settings.exposure = 1.0
    return sc


def handprint(x, y, z):
    """One muddy hand on the paper door: far too large, fingers far too long."""
    import bmesh
    import detail as D
    from mathutils import Vector, noise
    m = D.mat("handmud", (0.075, 0.050, 0.034), 0.9, (0.045, 0.030, 0.021), 9, 0.4)
    bm = bmesh.new()

    def blot(pts, r):
        c = [bm.verts.new((x + px + 0.006 * noise.noise((px * 40, pz * 40, i)), y - 0.0012 * (1 + r), z + pz + 0.006 * noise.noise((pz * 40, px * 40, i))))
             for i, (px, pz) in enumerate(pts)]
        bm.faces.new(c)
    blot([(0.062 * math.cos(t) * (1 + 0.12 * math.sin(3 * t)), 0.075 * math.sin(t)) for t in [2 * math.pi * i / 40 for i in range(40)]], 0)
    for k, (a, L, bx, bz) in enumerate(((-24, 0.235, -0.046, 0.068), (-8, 0.275, -0.018, 0.082), (6, 0.270, 0.014, 0.082), (21, 0.225, 0.043, 0.066),
                                        (62, 0.150, 0.062, 0.000))):
        d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a))))
        n = Vector((d.y, -d.x))
        side = [(u, 0.0115 * (1 - 0.35 * u) * (1 + 0.35 * math.sin(math.pi * 2.2 * u) ** 2)) for u in [i / 14 for i in range(15)]]
        pts = [(bx + d.x * L * u + n.x * w, bz + d.y * L * u + n.y * w) for u, w in side]
        pts += [(bx + d.x * L * u - n.x * w, bz + d.y * L * u - n.y * w) for u, w in reversed(side)]
        blot(pts, 1 + k)
    for px, L in ((-0.02, 0.10), (0.018, 0.17), (0.035, 0.07)):       # and where the mud ran
        blot([(px - 0.003, -0.05), (px + 0.004, -0.05), (px + 0.003, -0.07 - L), (px - 0.001, -0.075 - L)], 7)
    return D.obj("handprint", bm, m, shade=False)


def animate(st, f):
    from mathutils import Euler, Matrix, Vector
    T, t, tau, C = st.T, f["t"], f["tau"], f["cam"]
    dawn = t >= T("d6-0.12")
    yaw = math.radians(f["yaw"])
    back = max(0.0, min(1.0, (0.35 - math.cos(yaw)) / 0.7))
    st.moon.data.energy, st.moon2.data.energy = (0, 0) if dawn else (1.5 * (1 - back), 1.7 * back)
    st.sun.data.energy = 4.2 if dawn else 0
    st.bg["Color"].default_value = (0.62, 0.60, 0.66, 1) if dawn else (0.010, 0.019, 0.024, 1)
    st.bg["Strength"].default_value = 1.5 if dawn else 0.6
    st.fog["Density"].default_value = 0.012 if dawn else 0.017
    st.fog["Color"].default_value = (0.86, 0.80, 0.76, 1) if dawn else (0.46, 0.63, 0.70, 1)
    r = random.Random(int(tau * 9))
    st.glow.data.energy = 0 if dawn else 26 * (0.93 + 0.1 * r.random())
    st.paper.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0 if dawn else 1.15 * (0.95 + 0.08 * r.random())
    st.mud.hide_render, st.yard.hide_render, st.hand.hide_render = not dawn, dawn, not dawn
    for o in st.sandal.children:
        o.hide_render = dawn
    # the lantern: in the hand, dropped, set down, or left by the door
    fl = 0.90 + 0.13 * r.random()
    step, sp = 2 * math.pi * f["step"], f["sp"]
    run = max(0.0, min(1.0, (sp - 1.8) / 1.5))
    swing = Euler((0.05 * math.sin(tau * 1.9) + (0.07 * min(1, sp) + 0.45 * run) * math.sin(step / 2 + 0.4), 0.05 * math.sin(tau * 1.3 + 1)
                   + (0.05 * min(1, sp) + 0.30 * run) * math.sin(step / 2), 0))
    hold = lambda dx=0.0, dz=0.0: C.to_translation() + Matrix.Rotation(-yaw, 3, "Z") @ Vector((0.25 + dx, 1.0, -0.30 + dz))    # noqa: E731
    up = Euler((0, 0, 0))
    down = Euler((math.radians(97), 0, math.radians(38)))

    def carried():
        a = hold()
        st.ch.set(a, swing, fl, Matrix.Translation(a) @ Matrix.Rotation(-yaw, 4, "Z"))
    if T("a2-0.18") <= t < T("q1-0.2"):                      # seen from outside: the traveller, and the light, are further on
        w = f["wolf"]
        st.ch.l.data.color = (1.0, 0.52, 0.20)
        if t < T("a2+6.1"):                                  # moonlight through the stems, from our side of the road
            st.ch.set(Vector((-1.15, w[1] + 1.15, 2.35)), up, 2.1)
            st.ch.l.data.color = (0.50, 0.74, 0.90)
        else:
            st.ch.set(Vector((0.75, w[1] + 2.9, 1.25)), swing, fl * 1.5)
        for o in st.ch.parts:
            o.hide_render = True
        st.tall.location, st.tall.rotation_euler = (-2.15, 5.8, 0.1), (0, 0, math.radians(180))
        return
    st.ch.l.data.color = (1.0, 0.52, 0.20)
    for o in st.ch.parts:
        o.hide_render = dawn
    if dawn:
        st.ch.set((0, -90, 0), up, 0)
    elif T("run+2.05") <= t < T("rw1"):                      # it flies out of your hand and rolls
        u = min(1, (t - T("run+2.05")) / 0.42)
        a = Vector((0.62 + 0.05 * u, f["pos"][1] * 0 + 48.9 + 0.35 * u, 1.2 - (1.2 - FLOOR - 0.116) * u ** 1.6))
        st.ch.set(a, Euler((down.x * u, 0, down.z * u + 1.2 * u)), fl * (0.75 if u < 1 else 0.55) * max(0.0, 1 - max(0, t - T("run+2.9")) / 0.35))
    elif T("trip+0.25") <= t < T("d2+0.35") or T("w2") <= t < T("rw2"):
        u = min(1, (t - T("trip+0.25")) / 0.40)
        a = Vector((0.66, 47.18 - 0.15 * u, 1.25 - (1.25 - FLOOR - 0.116) * u ** 1.6))
        st.ch.set(a, Euler((down.x * u, 0, down.z * u)), fl * (1.0 - 0.25 * u) * (0.0 if T("lunge+0.75") <= t < T("rw2") else 1.0))
    elif T("d2+0.35") <= t < T("d4-0.2"):                    # picked up and stood beside you
        u = min(1, (t - T("d2+0.35")) / 0.9)
        u = u * u * (3 - 2 * u)
        a = Vector((0.66 + 0.02 * u, 47.03 + 0.10 * u, FLOOR + 0.116 + (0.296 - 0.116) * u + 0.10 * math.sin(math.pi * u)))
        st.ch.set(a, Euler((down.x * (1 - u), 0, down.z * (1 - u))), fl * (0.75 + 0.25 * u))
    elif t >= T("d5-0.25"):
        st.ch.set((0.98, HOUSE - 0.36, 0.43 + 0.296), up, fl)
    else:
        carried()
    # what is behind the wolf
    if t < T("a2-0.18"):
        st.tall.location = (-2.15, 5.8, 0.1)
    elif T("d4-0.2") <= t < T("d4+1.6"):
        st.tall.location = (-2.0, 56.6, 0.1)
    elif T("d5-0.25") <= t < T("d6-0.12"):
        st.tall.location = (1.75, 66.2, 0.1)
    else:
        st.tall.location = (0, -200, 0)
    st.tall.rotation_euler = (0.03 * math.sin(tau * 0.6), 0.02 * math.sin(tau * 0.45), math.radians(180))


EP = dict(
    slug="wolf", look="amber", build=build, animate=animate, floor=FLOOR, black_from="end-0.7",
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="RUN", b="KEEP WALKING", wrong="a", rewind="rw1", again="rw1_e+1.5"),
             dict(id="c2", title="YOU FELL. NOW WHAT?", a="GET UP FAST", b="SIT DOWN AND REST", wrong="a", rewind="rw2", again="rw2_e+1.5")],
    black=[("run+3.42", "rw1"), ("lunge+1.05", "rw2")],
    mute=[("run+3.45", "rw1"), ("lunge+1.2", "rw2")],
    mix=[
        ("night_bamboo", 0, "d6-0.12", 0.55, dict(fade=0.2, lp=3600)),
        ("walk_leaves", 0, "a2-0.18", 0.15, dict(fade=0.1)), ("paws", 0.2, "a2-0.18", 0.40, dict(fade=0.1, pan=0.35)),
        ("paws", "a2-0.1", "a2+6.1", 0.75, dict(fade=0.15)), ("wolf_growl", "a2+6.2", "q1+2.6", 0.40, dict(fade=0.6, fadein=0.8)),
        ("paws", "q1-0.2", "c1", 0.55, dict(fade=0.05)), ("walk_leaves", "q1-0.2", "c1", 0.11, dict(fade=0.05)),
        ("run_leaves", "w1+0.35", "run+2.1", 1.0, dict(fade=0.05, fadein=0.05)), ("body_fall", "run+1.98", "run+3.4", 1.0, dict(loop=False, fadein=0.01)),
        ("paws", "run+2.3", "run+3.3", 0.8, dict(rate=2.3, fadein=0.1)), ("wolf_lunge", "run+2.72", "run+3.45", 1.0, dict(loop=False, fadein=0.03, fade=0.02)),
        ("walk_leaves", "rw1_e+2.4", "trip", 0.17, dict(fade=0.05)), ("paws", "rw1_e+2.0", "trip", 0.26, dict(fade=0.1, pan=0.4)),
        ("body_fall", "trip-0.02", "trip+1.6", 1.0, dict(loop=False, fadein=0.01)), ("paws", "trip+0.5", "c2-0.3", 0.7, dict(rate=1.5)),
        ("wolf_growl", "q2+0.9", "c2", 0.45, dict(fade=0.05, fadein=0.5)), ("wolf_growl", "w2", "lunge+0.5", 0.6, dict(fade=0.1, start=1.0)),
        ("wolf_lunge", "lunge+0.22", "lunge+1.2", 1.0, dict(loop=False, fadein=0.02, fade=0.02)),
        ("wolf_growl", "rw2_e+0.2", "sit", 0.40, dict(fade=1.2)), ("wolf_calm", "d3-0.4", "d4-0.2", 0.22, dict(fade=0.3)),
        ("walk_leaves", "d4-0.2", "d5-0.25", 0.15, dict(fade=0.1)), ("paws", "d4-0.2", "d5-0.25", 0.34, dict(fade=0.1, pan=0.4)),
        ("wolf_calm", "d5+0.4", "d6-0.2", 0.14, dict(fade=0.4)), ("dawn", "d6-0.2", "d8_e-0.3", 0.55, dict(fade=1.2, fadein=0.3))],
    sound=dict(drone=[(0, 0.8), ("a2", 0.5), ("q1", 0.9), ("c1_e", 1.0), ("rw1_e+1.5", 0.55), ("trip", 1.0), ("c2_e", 1.1), ("sit", 0.6), ("d3", 0.25),
                      ("d4", 0.2), ("d5", 0.25), ("d6-0.2", 0.12), ("d7", 0.45), ("d8", 0.8), ("end", 1.3)],
               booms=[("0", 0.30), ("trip+0.3", 0.30), ("d8_e-0.15", 0.55)], heart=[("d8", "end-0.8")], sting=[("d8_e+0.75", 0.15)]),
    camera=[
        # the hook: you look back while you walk
        (0, (0.05, 16.0, 1.74), 180, -5, 0, 26), ("a2-0.18", (0.12, 19.6, 1.74), 181, -6, 0, 29),
        # it comes past, close to the ground; then its face
        ("a2-0.18", (-0.60, 26.2, 0.70), 169, 1, 0, 27, "cut"), ("a2+1.4", (-0.60, 26.2, 0.70), 162, 0, 0, 27), ("a2+2.6", (-0.60, 26.2, 0.70), 150, 0, 0, 27),
        ("a2+3.6", (-0.60, 26.2, 0.72), 122, -1, 0, 27), ("a2+4.35", (-0.60, 26.2, 0.73), 88, -1, 0, 27), ("a2+5.2", (-0.60, 26.2, 0.74), 48, 0, 0, 27),
        ("a2+6.1", (-0.60, 26.2, 0.74), 28, 1, 0, 27),
        ("a2+6.1", (0.30, 36.0, 0.98), 180, -2, 0, 80, "cut"), ("q1-0.2", (0.30, 36.0, 0.98), 180, -2, 0, 92),
        # closer
        ("q1-0.2", (0.10, 36.4, 1.74), 179, -11, 0, 26, "cut"), ("c1", (0.10, 38.6, 1.74), 181, -13, 0, 28),
        # wrong: you run, and running, you fall
        ("w1+0.12", (0.10, 38.8, 1.72), 181, -12, 0, 28), ("w1+0.85", (0.15, 40.0, 1.72), 8, -3, 0, 25), ("run+1.0", (0.18, 44.6, 1.70), 0, -4, 0, 24),
        ("run+1.95", (0.20, 48.6, 1.66), -3, -8, 4, 24), ("run+2.28", (0.20, 49.5, 0.62), 4, -38, 24, 24), ("run+2.5", (0.20, 49.75, 0.44), 30, -20, 30, 24),
        ("run+2.95", (0.20, 49.8, 0.46), 172, 3, 14, 24), ("rw1", (0.20, 49.85, 0.47), 180, 6, 10, 25),
        # right: you turn round and walk
        ("rw1_e+1.5", "@c1"), ("rw1_e+2.4", (0.12, 39.2, 1.74), 184, -10, 0, 28), ("rw1_e+4.0", (0.20, 40.5, 1.74), 352, -5, 0, 26),
        ("b1_e", (0.18, 41.8, 1.74), 360, -5, 0, 26), ("b2+1.5", (0.18, 43.5, 1.74), 331, -15, 0, 28), ("b2_e+0.3", (0.20, 44.7, 1.74), 316, -18, 0, 28),
        ("b3+1.2", (0.18, 45.9, 1.74), 360, -6, 0, 26), ("trip-0.05", (0.20, 46.7, 1.72), 358, -8, 0, 26),
        ("trip+0.36", (0.18, 47.35, 0.66), 364, -44, -20, 26), ("trip+0.62", (0.16, 47.6, 0.50), 392, -24, -22, 26),
        ("trip+1.4", (0.14, 47.75, 0.62), 535, 0, -7, 26), ("c2", (0.14, 47.85, 0.64), 541, 2, -5, 27),
        # wrong: up you jump
        ("w2+0.35", (0.14, 47.85, 0.66), 541, 1, -4, 27), ("w2_e+0.05", (0.12, 48.05, 1.58), 540, -13, 0, 26), ("lunge+0.75", (0.12, 48.25, 1.62), 540, -9, 2, 25),
        ("rw2", (0.12, 48.4, 1.5), 540, -2, 6, 25),
        # right: you sit, and it sits
        ("rw2_e+1.5", "@c2"), ("d2+0.3", (0.14, 47.9, 0.68), 541, 0, -3, 27), ("sit+0.7", (0.12, 48.05, 1.02), 540, -6, 0, 28),
        ("dok", (0.12, 48.08, 1.00), 540, -7, 0, 30), ("d3", (0.12, 48.02, 1.01), 540, -6, 0, 34), ("d4-0.2", (0.12, 47.9, 1.02), 541, -5, 0, 40),
        # home
        ("d4-0.2", (0.10, 64.4, 1.74), 181, -8, 0, 26, "cut"), ("d4+1.6", (0.12, 65.9, 1.74), 179, -7, 0, 27),
        ("d4+1.6", (0.15, 67.2, 1.74), 0, 2, 0, 25, "cut"), ("d5-0.25", (0.18, 68.6, 1.74), 0, 3, 0, 26),
        ("d5-0.25", (0.36, HOUSE - 0.30, 1.10), 178, -19, 0, 26, "cut"), ("d5+3.0", (0.34, HOUSE - 0.32, 1.09), 179, -20, 0, 27),
        ("d6-0.12", (0.32, HOUSE - 0.34, 1.08), 180, -21, 0, 28),
        # morning
        ("d6-0.12", (0.32, HOUSE - 0.34, 1.08), 180, -24, 0, 28, "cut"), ("d6+2.0", (0.30, HOUSE - 0.42, 1.06), 180, -34, 0, 31), ("two-0.2", (0.30, HOUSE - 0.44, 1.08), 180, -33, 0, 31), ("d7-0.15", (0.34, HOUSE - 0.62, 1.40), 180, -26, 0, 28),
        ("d7-0.15", (0.80, GATE + 1.15, 1.06), 0, -52, 0, 30, "cut"), ("d8-0.35", (0.78, GATE + 1.75, 1.04), 0, -52, 0, 30),
        ("d8+0.75", (0.10, GATE + 1.95, 1.22), 0, -50, 0, 28), ("d8_e-0.35", (0.10, HOUSE - 2.75, 1.40), 2, -32, 0, 27),
        ("d8_e+0.75", (0.32, HOUSE - 2.15, 1.60), 3, 5, 0, 32), ("end", (0.38, HOUSE - 1.95, 1.66), 2, 6, 0, 37)],
    wolf=[
        (0, 0.15, 8.2, 180, "walk", dict(low=0.45)), ("a2-0.18", 0.20, 14.6, 180, "walk", dict(low=0.55)),
        ("a2-0.18", 0.42, 21.4, 180, "walk", dict(low=0.35), "cut"), ("a2+6.1", 0.44, 28.2, 180, "walk", dict(low=0.45, yaw=0)),
        ("a2+6.1", 0.22, 29.6, 180, "walk", dict(low=0.75), "cut"), ("q1-0.2", 0.26, 32.2, 180, "walk", dict(low=0.8)),
        ("q1-0.2", 0.16, 31.4, 180, "walk", dict(low=0.6), "cut"), ("c1", 0.14, 35.6, 180, "walk", dict(low=0.75)),
        ("w1+0.5", 0.14, 36.0, 180, "walk", dict(low=0.7)), ("run+0.2", 0.15, 38.6, 180, "run", dict(low=0.5)), ("run+2.2", 0.18, 45.2, 180, "run", dict(low=0.5)),
        ("run+2.9", 0.20, 47.2, 180, "run", dict(low=0.45, jaw=0.2)), ("rw1", 0.20, 49.0, 180, "run", dict(low=0.2, jaw=0.5, z=0.16, pitch=0.16)),
        ("rw1_e+1.5", "@c1"), ("rw1_e+3.0", 0.14, 36.4, 180, "walk", dict(low=0.6)), ("trip", 0.14, 41.5, 180, "walk", dict(low=0.5)),
        ("trip+0.6", 0.14, 42.3, 180, "trot", dict(low=0.55)), ("c2-0.5", 0.12, 45.05, 180, "trot", dict(low=0.75)), ("c2", 0.12, 45.3, 180, "walk", dict(low=0.8)),
        ("w2+0.4", 0.12, 45.4, 180, "walk", dict(low=0.85)), ("w2_e", 0.12, 45.42, 180, "stand", dict(low=0.9)),
        ("lunge+0.35", 0.12, 45.9, 180, "run", dict(low=0.5, jaw=0.25)), ("lunge+0.95", 0.12, 47.5, 180, "run", dict(low=0.0, jaw=0.6, z=0.50, pitch=0.42)),
        ("rw2", 0.12, 47.6, 180, "run", dict(low=0.0, jaw=0.6, z=0.50, pitch=0.42)),
        ("rw2_e+1.5", "@c2"), ("d1_e+0.2", 0.12, 45.55, 180, "walk", dict(low=0.75)), ("sit+0.3", 0.10, 45.80, 203, "walk", dict(low=0.6, yaw=-20)),
        ("sigh", 0.10, 45.82, 204, "stand", dict(low=0.35, yaw=-22)), ("dok+1.1", 0.10, 45.82, 204, "stand", dict(low=0.12, yaw=-14)),
        ("d3-0.6", 0.10, 45.82, 204, "stand", dict(low=0.10, yaw=-22)), ("d3+0.75", 0.10, 45.82, 204, "stand", dict(sit=1.0, nod=-13, yaw=-22)),
        ("d3+2.2", 0.10, 45.82, 204, "stand", dict(sit=1.0, yaw=-24, nod=-16)), ("d4-0.2", 0.10, 45.82, 204, "stand", dict(sit=1.0, yaw=-14, nod=-10)),
        ("d4-0.2", 0.30, 61.1, 180, "walk", dict(low=0.12, eyes=0.6), "cut"), ("d4+1.6", 0.30, 62.9, 180, "walk", dict(low=0.10, eyes=0.6)),
        ("d4+1.6", 0.30, 64.0, 180, "walk", dict(low=0.10), "cut"), ("d5-0.25", 0.30, 65.4, 180, "walk", dict(low=0.10)),
        ("d5-0.25", 0.76, GATE + 1.75, 160, "stand", dict(sit=1.0, eyes=0.7, yaw=14, nod=-8), "cut"), ("d5+2.2", 0.76, GATE + 1.75, 160, "stand", dict(sit=1.0, nod=-14, yaw=18, eyes=0.7)),
        ("d6-0.12", 0.76, GATE + 1.75, 160, "stand", dict(sit=1.0, nod=-9, yaw=6, eyes=0.7)),
        ("d6-0.12", 0, -200, 180, "stand", dict(s=0.0), "cut")],
    spoken={"dokkoisho": "doh-koi-sho"},
    say=[
        dict(id="a1", text="Something is following you home. One wrong move... and it eats you.", pre=0.3, post=0.35),
        dict(id="a2", text="In old Japan, they called it the sending-off wolf. It walks behind travelers on the mountain roads at "
                           "night, waiting for one mistake.", post=0.4),
        dict(id="q1", text="It's getting closer. What do you do?", post=0.1),
        dict(id="c1", hold=5.0),
        dict(id="w1", text="Most people run.", post=0.0),
        dict(id="run", hold=3.8),
        dict(id="rw1", hold=1.9),
        dict(id="b1", text="Never run. People who run, fall. And the moment you fall... you belong to the wolf.", pre=0.2, post=0.35),
        dict(id="b2", text="So you walk. Slowly. Like you're not afraid.", post=0.7),
        dict(id="b3", text="But the road is old, and it's dark...", post=0.0),
        dict(id="trip", hold=1.5),
        dict(id="q2", text="You're down. It's coming. What now?", post=0.1),
        dict(id="c2", hold=5.0),
        dict(id="w2", text="You jump back up.", post=0.0),
        dict(id="lunge", hold=1.9),
        dict(id="rw2", hold=1.6),
        dict(id="d1", text="Wrong. Now it knows you fell.", pre=0.15, post=0.3),
        dict(id="d2", text="So pretend you meant to. Sit down. Sigh. And say, dokkoisho. Time for a rest.", post=0.6,
             marks={"sit": "sit", "sigh": "sigh", "dok": "dokkoisho"}),
        dict(id="d3", text="And the wolf sits down too. It will wait for as long as you need.", post=0.5),
        dict(id="d4", text="Then it walks you all the way home.", post=0.7),
        dict(id="d5", text="At your door, say thank you. And leave it one sandal, and a little salt.", post=0.6),
        dict(id="d6", text="In the morning, the sandal is gone. And there are two sets of tracks.", post=0.35, marks={"two": "two"}),
        dict(id="d7", text="One is the wolf's.", post=0.8),
        dict(id="d8", text="The other one... was following you both.", post=2.6),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

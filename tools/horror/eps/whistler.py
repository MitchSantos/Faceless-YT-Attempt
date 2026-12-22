"""Nightmare Minutes EP04: The Whistler. Decision video.
Folklore: El Silbon, plains of Venezuela and Colombia. The whistle is backwards: loud and close means he is far, faint means he is
next to you; a dog's bark keeps him away. The silent ending is ours. No gore; the bones are only a sack and a rattle."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))
import math  # noqa: E402
import random  # noqa: E402

HY = 64.0                                  # the front wall of the ranch house
F = 0.42                                   # its porch floor
IX, IY, IZ = 230.0, 0.0, 0.0               # the room inside
RD = 0.165


def build(st):
    import bpy
    from mathutils import Vector
    import nstage
    import plains as P
    import silbon
    import wolf as WF
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5))
    for o in list(bpy.data.objects):
        mt = o.data.materials[0].name if o.type == "MESH" and o.data.materials else ""
        if not (o.name in ("moon", "cam") or mt.startswith("fog") or (mt.startswith("ground") and o.dimensions.x > 40)):
            bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        if o.type == "MESH":
            if o.data.materials[0].name.startswith("fog"):
                o.location, o.scale = (0, 30, 4.5), (60, 95, 5)
                st.fog = o.data.materials[0].node_tree.nodes["Principled Volume"].inputs
            else:
                o.location, o.scale = (0, 30, -0.06), (6, 6, 0.6)
    st.bg = sc.world.node_tree.nodes["Background"].inputs
    st.cam_o, st.moon = sc.camera, bpy.data.objects["moon"]
    st.moon.rotation_euler = Vector((-0.45, 0.30, -0.80)).to_track_quat("-Z", "Y").to_euler()
    st.sil = silbon.Silbon(sc)
    st.wolf = WF.Wolf(sc, fur=42000, coat=((0.10, 0.062, 0.032), (0.23, 0.145, 0.075), (0.40, 0.30, 0.19)), hair=0.36)
    st.ranch = P.ranch(HY, random.Random(4), sc)
    st.room = P.room(IX, IY, IZ, random.Random(7), sc)
    e = bpy.data.objects.new("grip", None)
    sc.collection.objects.link(e)
    st.grip = e
    P.fist(e)
    st.held = P.machete(e)
    st.storm = P.Storm(sc, random.Random(2))
    r = random.Random(14)
    spots = [(5.4, 25.5, 4.3), (-7.5, 19, 7.5), (11.4, 41.6, 3.7), (12.3, 44.5, 4.0), (6.9, 45.5, 3.9), (-11, 34, 8.2), (15, 24, 7.0), (-16, 50, 7.8), (18, 58, 8.5), (-9, 60, 6.4), (2.75, 19.2, 6.8),
             (-6.2, 3.0, 7.2), (8.5, 6.0, 6.0), (-12, -14, 7.7), (7.0, -12, 6.6), (22, 40, 8.0), (-22, 22, 8.4), (13.5, 71, 7.4), (-13, 72, 7.9), (12.6, 33.5, 5.0)]
    P.palmset(random.Random(9), spots)
    P.track(-26, HY - 3.3)
    keep = [(-4.6, 5.0, HY - 4.6, HY + 6), (8.2, 10.6, 38.2, 41.4), (-0.7, 1.1, HY - 6, HY)]
    P.tallgrass(random.Random(21), -26, HY - 2, keep=keep, n=16000)
    P.tallgrass(random.Random(22), -40, 110, xmin=6, xmax=60, keep=keep, n=9000, name="fargrass", h=(0.9, 1.4))
    st.posts = P.wirefence(random.Random(31), -2.05, -24, HY - 5)
    st.fly = P.Fireflies(sc, random.Random(41))
    sc.cycles.volume_step_rate, sc.cycles.volume_max_steps = 4.0, 64
    sc.view_settings.exposure = 1.0
    st.cam_o.data.dof.aperture_fstop = 3.2
    st.sc = sc
    return sc


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# lightning: (moment, strength, which bank of cloud: 0 ahead, 1 ahead left, 2 ahead right, 3 behind, 4 behind right, 5 behind left)
STRIKES = [
    ("0.12", 1.0, 0), ("1.75", 0.40, 2), ("3.3", 0.95, 0), ("5.0", 0.35, 1), ("7.4", 0.5, 2), ("9.6", 0.35, 0), ("turn+0.95", 1.0, 3), ("turn+1.75", 0.5, 5),
    ("a3+0.25", 0.9, 0), ("a3+1.7", 1.0, 2), ("taller+0.15", 1.0, 0), ("taller+1.3", 0.8, 2), ("hat+0.25", 1.0, 0), ("sack+0.7", 0.9, 1), ("a4+0.9", 0.35, 1), ("wh2+1.2", 0.22, 2),
    ("w1+0.7", 0.30, 1), ("got1+0.95", 1.0, 0), ("got1+1.75", 0.9, 2), ("got1+2.45", 1.0, 3),
    ("b1+2.6", 0.45, 1), ("b1+4.6", 0.30, 2), ("next+0.20", 1.0, 0), ("b2+0.3", 0.5, 1), ("b2+2.2", 0.55, 0), ("wh3+0.5", 0.3, 1),
    ("got2+1.15", 0.25, 3), ("got2+1.75", 1.0, 3), ("got2+2.35", 1.0, 4),
    ("bark+0.75", 1.0, 3), ("d3+0.9", 1.0, 3), ("step+0.10", 1.0, 3), ("step+1.15", 0.55, 5),
    ("d4+0.6", 0.35, 0), ("lie+0.9", 0.45, 2), ("lie+2.6", 0.35, 0), ("stops+0.9", 0.40, 2), ("d5_e+0.55", 0.35, 0), ("d6+0.5", 0.30, 2), ("rule+0.95", 1.0, 2), ("rule+2.05", 1.0, 2), ("rule+2.75", 1.0, 2)]


def whistler_at(T, t):
    """Where he stands: x, y, heading, bend, (head down, head turn), stride, reach, or None. He only ever changes place in the dark."""
    if t < 0.75:
        return 4.0, 24.6, 8, 0.05, (0.15, 0), 0.0, 0
    if T("a3-0.3") <= t < T("taller-0.2"):
        return 9.4 + 0.42 * (t - T("a3")), 40.0, 80, 0.10, (0.10, 0), 0.75, 0
    if T("taller-0.2") <= t < T("a4-0.2"):
        return 9.4, 40.0, 20 if t < T("hat-0.05") else 200, 0.12, (0.22, 0), 0.25, 0
    if T("a4-0.2") <= t < T("got1+0.55") or T("rw1_e+1.5") <= t < T("next+1.15"):
        return 1.46, 17.05, -12, 0.0, (0.35, 0), 0.0, 0
    if T("got1+0.55") <= t < T("got1+1.55"):
        return 0.95, 17.0, -14, 0.95, (0.55, 0), 0.15, 0.25
    if T("got1+1.55") <= t < T("rw1"):
        return 0.60, 16.35, -8, 1.12, (0.02, 0), 0.1, 0.9
    if T("got2+0.6") <= t < T("got2+2.15"):
        return 0.05, 58.6, 180, 1.25, (-0.45, 0), 0.10, 0.2
    if T("got2+2.15") <= t < T("rw2"):
        return -0.10, 59.2, 180, 1.45, (-0.85, 0), 0.10, 1.0
    if T("bark-0.3") <= t < T("d3+2.2"):
        return 0.55, 52.4, 180, 0.12, (0.18, 0), 0.0, 0
    if T("d3+2.2") <= t < T("step+0.75"):
        return 0.75, 49.6, 180, 0.0, (0.05, 0), 0.65, 0
    if T("step+0.75") <= t < T("d4-0.3"):
        return 1.2, 41.0, 180, 0.0, (0.0, 0), 0.0, 0
    if T("d5_e+1.4") <= t < T("rule+1.6"):
        return IX - 1.62, IY + 1.47, 27, 1.78, (-1.00, 0), 0.0, -1.3
    if t >= T("rule+1.6"):
        return IX - 1.30, IY + 0.75, 32, 1.86, (-1.12, 0), 0.0, -1.3
    return None


def animate(st, f):
    from mathutils import Euler, Matrix, Vector
    import plains as P
    T, t, tau, C = st.T, f["t"], f["tau"], f["cam"]
    if not hasattr(st, "strikes"):
        st.strikes = [(T(a), s, b) for a, s, b in STRIKES]
    inside = t >= T("d4-0.3")
    fl = P.pulses(t, st.strikes)
    st.storm.flash(fl)
    top = max(fl.values(), default=0.0)
    st.bg["Color"].default_value = (0.036 + 0.022 * top, 0.030 + 0.016 * top, 0.078 + 0.050 * top, 1)
    st.bg["Strength"].default_value = 1.0
    st.fog["Density"].default_value = 0.0075
    st.fog["Color"].default_value = (0.62, 0.58, 0.80, 1)
    st.moon.data.energy, st.moon.data.color = (0.0 if inside else 1.5), (0.62, 0.74, 1.0)
    st.room["light"].energy = (230 + 760 * top) if inside else 0
    r = random.Random(int(tau * 10))
    st.ranch["light"].energy = 270 * (0.93 + 0.12 * r.random())
    st.ranch["lamp"].rotation_euler = (0.035 * math.sin(tau * 1.1), 0.05 * math.sin(tau * 0.9 + 1), 0)
    w = whistler_at(T, t)
    if w is None:
        st.sil.pose(0, -400, 0)
    else:
        x, y, hd, bend, head, stride, reach = w
        st.sil.pose(x, y, hd, bend=bend, head=head, stride=stride, reach=reach, z=IZ if x > 100 else 0.05 if y > 55 else 0.10, sway=0.02 * math.sin(tau * 0.7))
    back = abs(((f["yaw"] + 180) % 360) - 180) > 90
    st.fly.set(tau, f["pos"][1], on=0.0 if inside or top > 0.5 else 1.0, back=back)
    # the machete: on its nails, or in your hand
    held = T("w2+0.75") <= t < T("rw2")
    st.ranch["machete"].location = (0, -300, 0) if held else st.ranch["wall"]
    if held:
        u = ease(t, T("w2+0.75"), T("got2+0.55"))
        a = Vector(st.ranch["wall"])
        ax = Vector((-0.20 + 0.05 * math.sin(tau * 2.1), 0.95, -0.22)).normalized()          # in the camera's own axes: blade up, forearm back toward you
        az = -(Vector((0.30, -0.15, 1.0)) - ax * ax.dot(Vector((0.30, -0.15, 1.0)))).normalized()
        ay = az.cross(ax)
        M = C @ Matrix.Translation((0.17, -0.24, -0.62)) @ Matrix((ax, ay, az)).transposed().to_4x4()
        p, q = a.lerp(M.to_translation(), u) + Vector((0, -0.22 * math.sin(math.pi * min(1, u * 1.6)) if u < 0.625 else 0, 0)), Euler((0.0, 0.0, 0.0)).to_quaternion().slerp(M.to_quaternion(), ease(t, T("w2+1.15"), T("got2+0.6")))
        st.grip.matrix_world = Matrix.Translation(p) @ q.to_matrix().to_4x4()
    else:
        st.grip.matrix_world = Matrix.Translation((0, -300, 0))
    # the bar across the door
    st.room["bar"].location.z = IZ + 1.42 - 0.33 * ease(t, T("d4+0.15"), T("d4+0.62")) ** 2


def focus(st, f):
    T, t = st.T, f["t"]
    if T("a3-0.3") <= t < T("taller-0.2"):
        return 8.5
    if T("taller-0.2") <= t < T("a4-0.2"):
        return 3.0
    if T("w1+0.4") <= t < T("rw1"):
        return 2.4
    if T("next-0.5") <= t < T("b2-0.2"):
        return 2.2
    if T("reach+3.4") <= t < T("d1_e"):
        return 2.1
    if T("bark-0.3") <= t < T("d4-0.3"):
        return 8.0
    if t >= T("lie-0.15"):
        return 3.6
    return 6.0


def beast(st, f, q):
    """The dog barks: jaw, head and chest jerk together, three or four times a second, in bursts."""
    T, t = st.T, f["t"]
    if T("bark-0.05") <= t < T("d3+2.6") and (t - T("bark")) % 2.3 < 1.75:
        u = ((t - T("bark")) * 3.1) % 1.0
        k = math.exp(-u * 5.5) * min(1, u * 14)
        q = dict(q, jaw=0.34 * k, nod=q["nod"] + 13 * k, pitch=0.07 * k, z=q["z"] + 0.025 * k)
    return q


def movers(st):
    import bpy
    fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
    return {"silbon": st.sil.parts(), "machete": [o for o in fam(st.grip) if o.type != "EMPTY"]}, \
        ("s_", "fist", "sleeve", "m_", "wolf", "ground", "road", "puddles", "tallgrass", "fargrass", "cloud", "firefly", "fog", "r_fringe", "i_straw", "fwire", "palm_fan", "lamp_glass", "i_floor", "i_blanket", "Plane", "Cube")


EP = dict(
    slug="whistler", look="storm", build=build, animate=animate, beast=beast, focus=focus, movers=movers, floor=F, black_from="end-1.0",
    choices=[dict(id="c1", title="WHAT DO YOU DO?", a="STOP AND REST", b="KEEP MOVING", wrong="a", rewind="rw1", again="rw1_e+1.5"),
             dict(id="c2", title="QUICK!", a="GRAB THE MACHETE", b="WAKE THE DOG", wrong="a", rewind="rw2", again="rw2_e+1.5")],
    black=[("got1+2.95", "rw1"), ("got2+2.75", "rw2")], mute=[("got1+3.0", "rw1"), ("got2+2.8", "rw2")],
    mix=[
        ("night_plains", 0, "d4-0.3", 0.50, dict(fade=0.2, fadein=0.05)), ("night_plains", "d4-0.3", "stops+0.25", 0.20, dict(fade=0.5, lp=1400)),
        ("thunder_far", 0.05, 7.5, 0.55, dict(loop=False)), ("thunder_far", "a3", "a4", 0.55, dict(loop=False)), ("thunder_far", "b2", "b3", 0.35, dict(loop=False)), ("thunder_far", "got1+0.9", "rw1", 0.75, dict(loop=False)),
        ("grass_walk", 0, "turn-0.1", 0.42, dict(fade=0.1)), ("grass_walk", "a4-0.2", "c1", 0.36, dict(fade=0.1)), ("grass_walk", "w1", "w1+0.9", 0.36, dict(fade=0.3)),
        # loud and close: he is far.   faint: he is next to you
        ("whistle_near", "some+0.75", "a2+1.2", 0.95, dict(loop=False, fadein=0.01)), ("whistle_near", "a2_e+0.05", "a3+3.0", 0.55, dict(loop=False, fadein=0.01, pan=0.7)),
        ("whistle_far", "wh2+0.05", "c1", 0.34, dict(loop=False, fadein=0.05)), ("whistle_far", "c1+0.7", "c1_e", 0.20, dict(loop=False, fadein=0.05, pan=0.7)),
        ("bones_rattle", "sack-0.1", "a4", 0.45, dict(fade=0.3)), ("bones_rattle", "got1+0.45", "got1+3.0", 1.0, dict(fade=0.02)),
        ("whistle_near", "b1+2.2", "far1+0.6", 0.30, dict(loop=False, fadein=0.05)), ("whistle_far", "far1+1.4", "next+1.8", 0.30, dict(loop=False, fadein=0.05, pan=0.75)), ("bones_rattle", "next+0.10", "next+1.4", 0.55, dict(fade=0.3, pan=0.8)),
        ("grass_walk", "rw1_e+1.5", "next-0.4", 0.30, dict(fade=0.3)), ("grass_run", "b2-0.2", "wh3+0.35", 0.40, dict(fade=0.15)),
        ("whistle_far", "wh3-0.35", "b3+2.6", 0.15, dict(loop=False, fadein=0.05)), ("porch_steps", "wh3+0.35", "machete", 0.55, dict(loop=False, fadein=0.05)), ("dog_sleep", "dog-0.5", "w2", 0.55, dict(fade=0.2)),
        ("blade_wall", "w2+0.72", "w2+2.3", 0.85, dict(loop=False, fadein=0.01)), ("bones_rattle", "got2+0.55", "got2+2.8", 0.9, dict(fade=0.02)), ("whistle_far", "got2-0.1", "got2+2.8", 0.10, dict(loop=False, fadein=0.3)),
        ("porch_steps", "rw2_e+1.6", "d1+2.4", 0.28, dict(loop=False)), ("dog_bark", "bark-0.05", "d2+0.1", 1.0, dict(fade=0.25, fadein=0.01)), ("dog_bark", "d2+0.1", "d3+2.6", 0.36, dict(fade=0.6, start=1.6)),
        ("bones_rattle", "step", "step+1.8", 0.26, dict(fade=0.6)),
        ("door_bar", "d4-0.25", "d4+2.2", 0.9, dict(loop=False, fadein=0.02)), ("whistle_far", "d4+1.3", "stops", 0.10, dict(loop=False, fadein=0.3)), ("dog_sleep", "lie+0.7", "stops+0.1", 0.45, dict(fade=0.3))],
    sound=dict(drone=[(0, 0.6), ("a2", 0.45), ("a3", 0.7), ("a4", 0.8), ("c1_e", 1.0), ("rw1_e+1.5", 0.5), ("next", 0.9), ("b2", 0.6), ("q2", 0.9), ("c2_e", 1.0), ("rw2_e+1.5", 0.5), ("bark", 0.25), ("d3", 0.55), ("d4", 0.35),
                      ("stops", 0.12), ("d6", 0.12), ("rule+0.6", 0.35), ("end", 1.3)],
               booms=[("0", 0.30), ("taller+0.1", 0.25), ("got1+1.55", 0.55), ("next+0.18", 0.45), ("got2+2.15", 0.55), ("rule+2.0", 0.60)], heart=[("got1", "got1+2.9"), ("d6", "end-0.9")], sting=[("rule+2.05", 0.16)]),
    camera=[
        (0, (0.20, 0.0, 1.78), 4, 1, 0, 27), ("wh1", (0.22, 4.4, 1.78), 1, 0, 0, 27), ("turn-0.05", (0.20, 8.3, 1.78), 0, -1, 0, 27),
        ("turn+0.75", (0.20, 8.7, 1.76), 176, -2, 0, 26), ("a3-0.3", (0.22, 8.6, 1.76), 183, -1, 0, 27),
        # him
        ("a3-0.3", (3.4, 32.6, 1.25), 39, 8, 0, 30, "cut"), ("taller-0.2", (3.7, 32.9, 1.25), 40, 8.5, 0, 31),
        ("taller-0.2", (9.05, 37.6, 0.75), 8, 8, 0, 24, "cut"), ("hat-0.05", (9.05, 37.7, 0.80), 8, 47, 0, 25),
        ("hat-0.05", (9.15, 37.55, 3.05), 6, 12, 0, 46, "cut"), ("a4-0.2", (9.25, 37.75, 3.00), 5, 6, 0, 48),
        # the whistle fades
        ("a4-0.2", (0.18, 9.4, 1.78), 1, -1, 0, 26, "cut"), ("wh2_e", (0.20, 12.4, 1.78), 3, -1, 0, 26), ("c1", (0.20, 14.0, 1.77), 5, 0, 0, 26),
        # wrong: you stop
        ("w1+0.5", (0.20, 14.3, 1.72), 3, -4, 0, 26), ("w1+1.5", (0.20, 14.55, 1.30), 2, -38, 2, 26), ("got1+0.5", (0.20, 14.55, 1.28), 4, -34, 2, 26),
        ("got1+1.15", (0.20, 14.45, 1.38), 20, 34, 0, 24), ("got1+2.2", (0.18, 14.30, 1.36), 14, 44, -2, 23), ("rw1", (0.16, 14.2, 1.30), 10, 52, -3, 23),
        # right: you walk on, past him
        ("rw1_e+1.5", "@c1"), ("b1+3.4", (0.18, 14.9, 1.77), 2, -1, 0, 26), ("next-0.55", (0.10, 15.75, 1.77), 6, -2, 0, 26), ("next+0.15", (0.02, 16.05, 1.76), 47, -7, 0, 25),
        ("next+0.95", (-0.02, 16.4, 1.76), 58, -4, 0, 25), ("b2-0.2", (0.05, 17.4, 1.76), 20, -2, 0, 26),
        ("b2-0.2", (0.20, 42.5, 1.74), 0, 0, 0, 25, "cut"), ("reach+0.6", (0.20, 48.5, 1.74), 0, 2, 0, 25), ("b2_e", (0.16, 57.3, 1.76), 0, 1, 0, 25),
        ("wh3+0.7", (0.12, 59.6, 1.80), 0, -4, 0, 25), ("wh3+1.55", (0.05, 61.0, F + 1.62), -4, -2, 0, 25), ("machete-0.1", (-0.25, 61.75, F + 1.62), -13, 1, 0, 25),
        ("machete+0.75", (-0.30, 61.85, F + 1.62), -13, 0, 0, 25), ("dog+0.1", (-0.32, 61.82, F + 1.61), 6, -42, 0, 24), ("dog+1.1", (-0.33, 61.78, F + 1.61), 6, -40, 0, 24),
        ("c2", (-0.36, 61.66, F + 1.62), -3, -20, 0, 23),
        # wrong: the machete
        ("w2+0.75", (-0.50, 62.75, F + 1.62), -14, 2, 0, 25), ("got2+0.35", (-0.42, 62.75, F + 1.62), -6, 0, 0, 25), ("got2+1.35", (-0.15, 62.55, F + 1.62), 172, 4, 0, 24),
        ("got2+2.1", (-0.12, 62.75, F + 1.60), 180, 9, 0, 24), ("rw2", (-0.10, 63.0, F + 1.55), 180, 14, 0, 23),
        # right: the dog
        ("rw2_e+1.5", "@c2"), ("d1+3.0", (-0.30, 62.05, F + 1.10), 7, -34, 0, 26), ("bark-0.3", (-0.30, 62.0, F + 1.05), 8, -26, 0, 27),
        ("bark-0.3", (0.42, 63.30, F + 0.98), 189, -3, 0, 25, "cut"), ("d3", (0.40, 63.20, F + 1.10), 185, 0, 0, 27), ("d4-0.3", (0.36, 62.95, F + 1.25), 181, 3, 0, 33),
        # inside
        ("d4-0.3", (IX + 0.34, IY + 0.95, IZ + 1.52), 7, -10, 0, 27, "cut"), ("lie-0.15", (IX + 0.36, IY + 0.80, IZ + 1.50), 7, -11, 0, 27),
        ("lie-0.15", (IX + 0.0, IY - 1.55, IZ + 1.36), 0, -5, 0, 25, "cut"), ("d5_e+0.5", (IX + 0.0, IY - 1.52, IZ + 1.35), 0, -3, 0, 25),
        ("d6+0.6", (IX + 0.0, IY - 1.52, IZ + 1.35), 2, 0, 0, 25), ("rule+0.8", (IX + 0.0, IY - 1.52, IZ + 1.34), -8, 13, 0, 24), ("rule+2.0", (IX + 0.0, IY - 1.53, IZ + 1.33), -13, 24, 0, 23),
        ("end", (IX + 0.0, IY - 1.55, IZ + 1.31), -15, 31, 0, 23)],
    wolf=[
        (0, -0.02, 63.22, 66, "stand", dict(lie=1.0, eyes=0.0, s=0.62)), ("d1+2.6", -0.02, 63.22, 66, "stand", dict(lie=1.0, eyes=0.0, s=0.62)),
        ("d1+3.5", -0.02, 63.22, 62, "stand", dict(lie=0.93, eyes=0.5, s=0.62, nod=26, yaw=-18)), ("bark-0.45", -0.02, 63.18, 50, "stand", dict(lie=0.10, eyes=0.5, s=0.62, nod=10, yaw=-20)),
        ("bark-0.3", 0.02, 61.95, 4, "stand", dict(eyes=0.4, s=0.62, nod=4), "cut"), ("d4-0.3", 0.02, 61.80, 2, "stand", dict(eyes=0.4, s=0.62, nod=2)),
        ("d4-0.3", IX + 0.55, IY + 1.70, 200, "stand", dict(eyes=0.3, s=0.62, z=-F, nod=-4), "cut"), ("lie-0.15", IX + 0.55, IY + 1.70, 200, "stand", dict(eyes=0.3, s=0.62, z=-F)),
        ("lie-0.15", IX + 0.42, IY + 1.72, 262, "stand", dict(lie=0.95, eyes=0.3, s=0.62, z=-F, nod=8), "cut"), ("lie+1.8", IX + 0.42, IY + 1.72, 262, "stand", dict(lie=1.0, eyes=0.0, s=0.62, z=-F)),
        ("end", IX + 0.42, IY + 1.72, 262, "stand", dict(lie=1.0, eyes=0.0, s=0.62, z=-F))],
    spoken={"Silbón": "Seelbone"},
    say=[
        dict(id="a1", text="You're crossing the plains of Venezuela, at night. And somebody starts whistling.", pre=0.5, post=0.15, marks={"some": "somebody"}),
        dict(id="wh1", hold=2.6),
        dict(id="a2", text="It's loud. So loud, he could be right behind you. You turn around... and nobody's there.", post=0.5, marks={"turn": "turn", "nobody": "nobody's"}),
        dict(id="a3", text="They call him El Silbón. The Whistler. Taller than the trees. With a wide hat, and a sack of bones on his back.", post=0.6,
             marks={"taller": "taller", "hat": "hat", "sack": "sack"}),
        dict(id="a4", text="Then the whistle fades.", post=0.1),
        dict(id="wh2", hold=2.6),
        dict(id="q1", text="You can barely hear it now. What do you do?", post=0.1),
        dict(id="c1", hold=5.0),
        dict(id="w1", text="You stop to catch your breath.", post=0.2),
        dict(id="got1", hold=4.0),
        dict(id="rw1", hold=1.9),
        dict(id="b1", text="With the Whistler, it's all backwards. When he sounds close, he's far. And when he sounds far... he's right next to you.", pre=0.2, post=0.5,
             marks={"far1": "far", "next": "next"}),
        dict(id="b2", text="So you keep moving, until you reach a ranch house. And the whistle is just a breath now.", post=0.1, marks={"reach": "reach"}),
        dict(id="wh3", hold=1.9),
        dict(id="b3", text="On the porch, there's a machete. And a dog, asleep.", post=0.35, marks={"machete": "machete", "dog": "dog"}),
        dict(id="q2", text="Quick.", post=0.1),
        dict(id="c2", hold=5.0),
        dict(id="w2", text="You grab the machete.", post=0.1),
        dict(id="got2", hold=3.4),
        dict(id="rw2", hold=1.6),
        dict(id="d1", text="A blade can't touch him. But there's one thing the Whistler can't stand.", pre=0.2, post=0.3),
        dict(id="bark", hold=1.7),
        dict(id="d2", text="A barking dog.", post=0.8),
        dict(id="d3", text="And out in the dark, something very tall... takes a step back.", post=0.9, marks={"step": "step"}),
        dict(id="d4", text="You lock the door. You lie down. The dog goes quiet.", post=0.7, marks={"lie": "lie"}),
        dict(id="d5", text="And the whistling stops. You can't hear it at all.", post=2.0, marks={"stops": "stops"}),
        dict(id="d6", text="It takes you a moment... to remember the rule.", post=4.2, marks={"rule": "rule"}),
    ],
)

if __name__ == "__main__":
    import dstage
    dstage.main(EP)

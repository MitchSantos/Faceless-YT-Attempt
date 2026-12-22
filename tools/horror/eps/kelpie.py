"""Nightmare Minutes EP03, style frames only (no episode yet): The Tracks Into the Loch.
    python tools/horror/eps/kelpie.py OUT --still 1,2,3,4,5,6
1 the horse, 2 the tracks, 3 one print, 4 the cottage, 5 the window from inside, 6 the horse close"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))

ROOM = (34.0, -21.0)


def build():
    import bpy
    import detail as D
    import horse
    import loch as Lo
    import nstage
    import village as V
    sf = nstage.load_sf()
    sc = sf.build("dusk", random.Random(5))
    for o in list(bpy.data.objects):
        mt = o.data.materials[0].name if o.type == "MESH" and o.data.materials else ""
        if not (o.name in ("moon", "cam") or mt.startswith("fog")):
            bpy.data.objects.remove(o)
    S = dict(sc=sc, cam=sc.camera, moon=bpy.data.objects["moon"], bg=sc.world.node_tree.nodes["Background"].inputs)
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.location, o.scale = (0, 85, 19), (235, 150, 20)
            S["fog"] = o.data.materials[0].node_tree.nodes["Principled Volume"].inputs
    S["horse"] = horse.Horse(sc)
    r = random.Random(12)
    pr = []
    for k in range(21):                                        # she walked in a straight line: toes to the water
        s = 1 if k % 2 else -1
        pr.append((0.05 + 0.115 * s + r.gauss(0, 0.012), -8.1 + 0.425 * k + r.gauss(0, 0.02), r.gauss(0, 4), 0))
    Lo.beach(random.Random(3), pr)
    Lo.water()
    Lo.hills(random.Random(8))
    Lo.reeds(random.Random(6), [(-3.3, 0.55, 90, 0.5), (-4.6, 0.9, 130, 0.7), (4.4, 0.4, 100, 0.55), (6.2, 0.8, 150, 0.8), (-7.5, 0.7, 160, 0.9), (9.5, 0.9, 150, 0.9), (2.6, 1.7, 40, 0.35)])
    Lo.cottage(2.2, -19.5, math.pi - 0.16, random.Random(15))
    # grass on the land side
    g = D.mat("lgrass", (0.075, 0.072, 0.034), 0.9, (0.110, 0.092, 0.050), 3)
    T = [D.tuft(r, g, 40, h, l) for h, l in ((0.26, 0.7), (0.38, 0.6), (0.18, 0.9))]
    for k, t in enumerate(T):
        sp = []
        for _ in range(2600):
            x, y = r.uniform(-24, 24), -10.0 - abs(r.gauss(0, 9)) - 0.6 * math.sin(r.random() * 0.1 + k)
            if abs(x - 2.2) < 4.9 and -22.5 < y < -16.8:
                continue
            sp.append((x, y, float(Lo.shore(x, y)) - 0.01, r.uniform(0.7, 1.5), r.uniform(0, 6.3), 0))
        D.merged("lgrass", t, sp)
    # the room behind the window
    x, y = ROOM
    z = float(Lo.shore(x, y)) + 1.42
    S["z"] = z
    S["candle"] = Lo.inside(x, y, z, random.Random(17))
    dk = D.mat("room", (0.035, 0.028, 0.022), 1.0)
    for c, s in (((x, y - 3.4, z), (7, 0.1, 5)), ((x - 3.4, y - 1.7, z), (0.1, 3.6, 5)), ((x + 3.4, y - 1.7, z), (0.1, 3.6, 5)), ((x, y - 1.7, z + 2.0), (7, 3.6, 0.1)), ((x, y - 1.7, z - 1.45), (7, 3.6, 0.1))):
        V.box("room", c, s, dk)
    # water still falling from the mane
    m = bpy.data.materials["drops"]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object
    dm = o.data
    dm.materials.append(m)
    bpy.data.objects.remove(o)
    S["drops"] = bpy.data.objects.new("falling", None)
    sc.collection.objects.link(S["drops"])
    for k in range(34):
        u = r.random()
        q = D.put(dm, r.uniform(-0.16, 0.16), -0.38 - 0.55 * u, 0.15 + r.random() ** 0.7 * (0.75 + 0.35 * u), (0.0034, 0.0034, r.uniform(0.005, 0.016)), 0)
        q.parent = S["drops"]
    sc.view_settings.exposure = 0.0
    sc.cycles.volume_step_rate, sc.cycles.volume_max_steps = 6.0, 64
    S["cam"].data.dof.use_dof = True
    S["cam"].data.dof.aperture_fstop = 4.0
    return sc, S


def pose(sc, S, i):
    from mathutils import Euler, Vector
    import loch as Lo
    k = i + 1
    G = lambda x, y: float(Lo.shore(x, y))    # noqa: E731
    H, x, y, z = S["horse"], ROOM[0], ROOM[1], S["z"]
    hz = z - 1.42
    # horse: (x, y, heading, neck, nod, yaw); camera: (x, y, height over ground, yaw, pitch, lens, focus)
    horse, cam, look = {
        1: ((0.30, 0.75, 78, 6, 6, -62), (-0.30, -5.9, 1.35, 5.5, -1.0, 40), "day"),
        2: ((0, -300, 0, 0, 0, 0), (0.45, -8.3, 1.62, -4.5, -23, 25), "day"),
        3: ((0, -300, 0, 0, 0, 0), (0.42, -4.05, 0.62, -14, -52, 32), "day"),
        4: ((0, -300, 0, 0, 0, 0), (-4.3, -9.0, 1.50, 147, 5, 30), "late"),
        5: ((x + 0.13, y + 2.42, 0, 10, 0, 0), None, "late"),
        6: ((0.30, 0.75, 78, 6, 6, -50), (0.15, -2.6, 1.55, 27, 1.5, 58), "day")}[k]
    S["bg"]["Color"].default_value = (0.225, 0.315, 0.395, 1) if look == "day" else (0.105, 0.155, 0.215, 1)
    S["bg"]["Strength"].default_value = 2.5 if look == "day" else 2.0 if k != 5 else 3.0
    S["fog"]["Density"].default_value = 0.0125 if look == "day" else 0.075 if k == 5 else 0.018
    S["fog"]["Color"].default_value = (0.80, 0.82, 0.84, 1)
    S["fog"]["Anisotropy"].default_value = 0.72
    S["moon"].data.color = (1.0, 0.63, 0.38)
    S["moon"].data.energy = 3.4 if look == "day" else 1.3 if k != 5 else 0.3
    S["moon"].rotation_euler = Vector((0.10, -0.95, -0.33)).to_track_quat("-Z", "Y").to_euler()
    S["moon"].data.angle = 0.85
    hx, hy = horse[:2]
    gz = hz - 0.06 if k == 5 else max(-0.10, G(hx, hy)) if hy > -200 else 0
    H.pose(hx, hy, horse[2], neck=horse[3], nod=horse[4], yaw=horse[5], z=gz)
    S["drops"].location, S["drops"].rotation_euler = (hx, hy, gz), (0, 0, math.radians(horse[2]))
    C = S["cam"]
    if k == 5:
        C.location, yaw, pitch, lens, foc = (x + 0.02, y - 1.30, z + 0.02), 0.0, -1.0, 38, 1.76
    else:
        C.location, yaw, pitch, lens = (cam[0], cam[1], G(cam[0], cam[1]) + cam[2]), cam[3], cam[4], cam[5]
        foc = {1: 6.7, 2: 5.0, 3: 0.85, 4: 11.5, 6: 3.0}[k]
    C.rotation_euler = Euler((math.radians(90 + pitch), 0, math.radians(-yaw)), "XYZ")
    if k == 6:
        d = H.head + Vector((-0.04, 0, -0.10)) - C.location
        C.rotation_euler, foc = d.to_track_quat("-Z", "Y").to_euler(), d.length - 0.08
    C.data.lens, C.data.dof.focus_distance = lens, foc
    return {"pts": {}}


if __name__ == "__main__":
    import kit
    kit.run(build, pose, 6, default_samples=24)

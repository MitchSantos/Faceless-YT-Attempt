"""CuboLab: "Quão pequeno é um vírus?" (a zoom-in ladder of clay models on the desk).

The camera never moves: the world grows around a point on the floor (a "powers of ten" push-in), so each
object swells, slides out to the left and the next, smaller one grows into its place at its true relative size.
Typical round sizes: grain of sand 0.5 mm, human hair 0.07 mm thick, human cell 0.02 mm, bacterium 0.002 mm,
virus 0.0001 mm (100 nm). Zoom at each stop: 1, 7, 25, 250, 5,000. If the virus were 1.7 m tall, the grain of
sand would be 0.5 / 0.0001 x 1.7 m = 8,500 m tall (Everest: 8,849 m). In the hook and in the last shot the
person and the virus are drawn enlarged against the mountain (the overlay says so).
    python tools/explainer/virus.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

END = 46.0
N = int(END * FPS)
H, XC, G = 4.2, 2.7, 0.03              # hero size in units, the x everything shrinks towards, floor height
CZ = 3.4                               # camera target height
MM = dict(grain=0.5, hair=0.07, cell=0.02, bact=0.002, virus=0.0001)
ZS = (1.0, 7.0, 25.0, 250.0, 5000.0)   # zoom at each stop
T_BACK, T_REAL = 1.7, 3.4              # hook: the giant virus, then back to real size
T_YOU, T_PULL, T_GROW, T_TALL, T_EV, T_CARD = 30.3, 32.8, 33.4, 36.4, 37.0, 41.0
# (time, zoom the counter shows, zoom the picture uses): the picture keeps creeping in during the stops
KEYS = [(0.0, 1, 1), (T_REAL, 1, 1), (5.6, 1, 1.07), (8.2, 7, 7), (10.6, 7, 7.5), (13.0, 25, 25), (15.6, 25, 26.8),
        (18.6, 250, 250), (21.4, 250, 268), (25.4, 5000, 5000), (30.0, 5000, 5300), (END + 2, 5000, 5300)]
HOOK = dict(pair=2.9, vx=-0.9, yx=1.75, y=-1.0)        # the virus and the person in the hook
LAST = dict(pair=2.0, vx=-1.75, yx=0.25, y=-1.0)        # ... and in the last shot
MOUNT = dict(h=6.4, x=-1.9, y=3.2)                    # the grain of sand as a mountain
EV_H, EV_X, EV_Y = 6.66, 2.35, 4.6                      # the clay Everest: 8,849 / 8,500 x the grain


def _raw(t):
    for (t0, c0, v0), (t1, c1, v1) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            if c1 != c0:
                k = kit.smooth(k)
            return (math.log10(c0) + (math.log10(c1) - math.log10(c0)) * k,
                    math.log10(v0) + (math.log10(v1) - math.log10(v0)) * k)
    return math.log10(KEYS[-1][1]), math.log10(KEYS[-1][2])


def _tracks():
    raw = [_raw(max(i, 0) / FPS) for i in range(-4, N + 5)]
    C, V = [], []
    for i in range(N):
        w = raw[i:i + 9]                                # 9 frames centred on i
        C.append(sum(a for a, _ in w) / len(w))
        V.append(sum(b for _, b in w) / len(w))
    return C, V


LC, LV = _tracks()                     # log10 of the zoom: counter, picture


def _grain(m):
    """A lumpy, slightly angular clay grain: 0.8 wide, 0.75 deep, 1 tall x H, base at the origin."""
    kit.bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0)
    o = kit.bpy.context.object
    o.name = "grain"
    for v in o.data.vertices:
        n = v.co.normalized()
        r = 1 + 0.30 * noise.noise(n * 1.25 + Vector((3.1, 7.7, 1.3))) + 0.10 * noise.noise(n * 2.9 + Vector((9.2, 0.4, 5.5)))
        v.co = n * r
    zs = [v.co.z for v in o.data.vertices]
    xs = [v.co.x for v in o.data.vertices]
    z0, z1 = min(zs) + 0.10, max(zs)                    # a small flat where it rests on the floor
    k = H / (z1 - z0)
    kx = 0.8 * H / (max(xs) - min(xs))
    xm = (max(xs) + min(xs)) / 2
    for v in o.data.vertices:
        v.co = ((v.co.x - xm) * kx, v.co.y * kx * 0.95, (max(v.co.z, z0) - z0) * k)
    for p in o.data.polygons:
        p.use_smooth = True
    nt = m.node_tree                                    # darker specks, like the minerals in sand
    mix = next(n for n in nt.nodes if n.type == "MIX")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 13.0
    nz.inputs["Detail"].default_value = 2
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.60, 0.42, 0.19, 1)
    ramp.color_ramp.elements[1].position = 0.40
    ramp.color_ramp.elements[1].color = (0.78, 0.58, 0.28, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    o.data.materials.append(m)
    return o


def _hair(M):
    """A strand lying along x, cut end at the origin, thickness H; shingled like the scales of a real hair."""
    a, b = mat("hairA", (0.125, 0.07, 0.04)), mat("hairB", (0.095, 0.052, 0.03))
    r, seg, ps = H / 2, 0.95, []
    for k in range(34):
        kit.bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r * (0.945 + 0.012 * math.sin(k * 2.3)), radius2=r, depth=seg + 0.3,
                                            location=(-0.5 - seg * (k + 0.5), 0, r), rotation=(0, math.pi / 2, 0))
        o = kit.bpy.context.object
        o.name = "hairSeg"
        for p in o.data.polygons:
            p.use_smooth = True
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.07, 3, "ANGLE", math.radians(50)
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        o.data.materials.append(a if k % 3 else b)
        ps.append(o)
    tip = kit.ball("hairTip", (-0.62, 0, r), 1.0, mat("hairCut", (0.22, 0.13, 0.075)), 40)
    tip.scale = (0.62, r * 0.945, r * 0.945)
    ps.append(tip)
    return kit.group("hairG", ps)


def _cell(M, rng):
    """A soft blob, H wide and 0.8 H tall, with a nucleus and a few bumps showing on the front."""
    body = mat("cell", (0.80, 0.50, 0.46))
    nuc = mat("nucleus", (0.50, 0.28, 0.42))
    bump = mat("cellBump", (0.88, 0.62, 0.52))
    ax, ay, az = H / 2, H * 0.44, H * 0.40
    b = kit.ball("cell", (0, 0, az), 1.0, body, 56)
    b.scale = (ax, ay, az)
    ps = [b]

    def on(u, w, depth):
        """A point on the front of the blob: u across (-1..1), w up (-1..1), pushed in by depth."""
        y = -math.sqrt(max(0.0, 1 - u * u - w * w))
        return (ax * u * (1 - depth), ay * y * (1 - depth), az + az * w * (1 - depth))
    n = kit.ball("nucleus", on(-0.22, 0.12, 0.22), 1.0, nuc, 40)
    n.scale = (0.98, 0.9, 0.86)
    ps.append(n)
    for (u, w, r) in ((0.48, 0.38, 0.30), (0.58, -0.22, 0.36), (0.20, -0.52, 0.27), (-0.66, -0.34, 0.31),
                      (-0.60, 0.50, 0.24), (0.12, 0.66, 0.22), (0.78, 0.12, 0.20)):
        o = kit.ball("cellBump", on(u, w, 0.05), r, bump, 20)
        o.scale = (1.25, 0.75, 0.85)
        o.rotation_euler.y = rng.uniform(-0.8, 0.8)
        ps.append(o)
    return kit.group("cellG", ps)


def _bact(M):
    """A capsule lying along x, H long and 0.42 H thick, right end at the origin, with three tails."""
    body = mat("bact", (0.36, 0.46, 0.16))
    dark = mat("bactD", (0.23, 0.30, 0.10))
    r = H * 0.21
    ps = [kit.cyl("bact", (-H / 2, 0, r), r, H - 2 * r, body, 40, rot=(0, math.pi / 2, 0), smooth_shade=False),
          kit.ball("bactL", (-H + r, 0, r), r, body, 40), kit.ball("bactR", (-r, 0, r), r, body, 40)]
    for p in ps[0].data.polygons:
        p.use_smooth = True
    for k in range(9):                                   # short pili on top
        a = -0.9 + 0.225 * k
        x = -H + r + (H - 2 * r) * (k + 0.5) / 9
        y, z = -r * math.sin(0.5 + 0.35 * math.sin(k * 2.4)), r * math.cos(0.5 + 0.35 * math.sin(k * 2.4))
        o = kit.cyl("pilus", (x, y * 1.05, r + z * 1.05), 0.07, 0.34, dark, 10, rot=(math.atan2(-y, z) + 0.0, 0.25 * a, 0))
        ps.append(o)
    for j, (dz, ph) in enumerate(((0.35, 0.0), (0.0, 1.9), (-0.35, 3.6))):   # tails
        pts = [(-H + 0.1 - 0.42 * k, 0.0, r + dz * r + (0.26 * math.sin(k * 0.95 + ph)) * min(1.0, k / 2.0)) for k in range(9)]
        for (x0, _, z0), (x1, _, z1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, z1 - z0)
            ps.append(kit.cyl("tail", ((x0 + x1) / 2, 0.12 * (j - 1), (z0 + z1) / 2), 0.075, L + 0.12, dark, 10,
                              rot=(0, math.pi / 2 - math.atan2(z1 - z0, x1 - x0), 0)))
    return kit.group("bactG", ps)


def _virus(M):
    """A ball with studs, H across, origin at its centre. Generic: not any particular virus."""
    core = mat("virus", (0.03, 0.50, 0.48), emit=(0.03, 0.50, 0.48), strength=0.10)
    stem = mat("virusStem", (0.02, 0.36, 0.36))
    tipm = mat("virusTip", (0.10, 0.80, 0.74), emit=(0.05, 0.75, 0.70), strength=0.55)
    r, ps = H * 0.365, []
    ps.append(kit.ball("virus", (0, 0, 0), r, core, 56))
    n = 34
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        a = k * math.pi * (3 - math.sqrt(5))
        d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        rot = d.to_track_quat("Z", "Y").to_euler()
        ps.append(kit.cyl("stud", d * (r + 0.16), 0.115, 0.42, stem, 12, rot=rot))
        ps.append(kit.ball("studTip", d * (H / 2 - 0.21), 0.21, tipm, 14))
    return kit.group("virusG", ps)


def _everest(M, rng):
    rock = [mat("rock0", (0.36, 0.30, 0.27)), mat("rock1", (0.44, 0.37, 0.32)), mat("rock2", (0.50, 0.44, 0.40))]
    ps = []

    def peak(name, x, y, r, h, m, z0=0.0, turn=0.0):
        kit.bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=r, radius2=0.0, depth=h, location=(x, y, z0 + h / 2),
                                            rotation=(0, 0, turn))
        o = kit.bpy.context.object
        o.name = name
        o.scale = (1, 0.6, 1)
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = 0.14, 3
        for p in o.data.polygons:
            p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        o.data.materials.append(m)
        ps.append(o)
    peak("everest", 0.0, 0.0, 2.5, EV_H, rock[1], turn=0.3)
    peak("snow", 0.0, 0.0, 2.5 * 0.33, EV_H * 0.32, M["white"], z0=EV_H * 0.70, turn=0.3)
    peak("ridgeL", -1.3, -0.3, 1.5, EV_H * 0.56, rock[0], turn=1.1)
    peak("snowL", -1.3, -0.3, 1.5 * 0.22, EV_H * 0.56 * 0.21, M["white"], z0=EV_H * 0.56 * 0.81, turn=1.1)
    peak("ridgeR", 1.35, -0.4, 1.4, EV_H * 0.46, rock[2], turn=2.0)
    return kit.group("everestG", ps, (EV_X, EV_Y, G))


def build():
    rng = random.Random(23)
    sc, M = kit.start("B")
    # the model's base (deeper than kit.slab: the big things stand behind the small ones) and a far wall
    box("base", (0, 2.6, -0.36), (8.9, 9.9, 0.5), M["baseA"], 0.08)
    box("rim", (0, 2.6, -0.07), (8.72, 9.72, 0.12), M["baseB"], 0.04)
    box("top", (0, 2.6, 0.0), (8.6, 9.6, 0.06), M["floor"][0], 0.02)
    box("backwall", (0, 8.4, 9), (70, 0.4, 30), mat("backwall", (0.20, 0.27, 0.35)), 0.0)
    O = dict(M=M)
    O["grain"] = _grain(mat("sand", (0.78, 0.58, 0.28)))
    O["hair"] = _hair(M)
    O["cell"] = _cell(M, rng)
    O["bact"] = _bact(M)
    O["virus"] = _virus(M)
    O["everest"] = _everest(M, rng)
    O["you"] = kit.person(M, rng, you=True)
    key = M["_key"]
    key.location = (-9, -13, 16)
    key.data.energy, key.data.size = 3400, 8.0
    key.rotation_euler = (Vector((0, 1.0, 3.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 520, (1.0, 0.9, 0.8), 6.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5, -12, 2.5)
    o.rotation_euler = (Vector((0, 0, 2.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, O


def vis(hu):
    """Things melt away when tiny and are parked once far too big (by then they are off frame)."""
    return kit.ramp(hu, 0.03, 0.10) if hu < 42 else 0.0


def size(name, z):
    """Drawn size (units) of a ladder object at zoom z."""
    return MM[name] / MM["grain"] * H * z


def pose(sc, O, i):
    t, z = i / FPS, 10 ** LV[i]
    M = O["M"]
    k_h = kit.ramp(t, T_BACK, T_REAL - 0.1)            # 0 hook, 1 real size
    k_f = kit.ramp(t, T_PULL, T_PULL + 2.2)            # 0 ladder, 1 the last shot
    hook = t < T_REAL
    late = kit.ramp(t, 2.6, T_REAL)                    # the small things arrive once the hook is over
    pts = {}
    # grain of sand: mountain in the hook, hero at zoom 1, mountain again at the end
    hu = size("grain", z)
    gx, gy = XC - 0.857 * hu, 0.56 * hu
    grain = O["grain"]
    if hook:
        s = math.exp(kit.lerp(math.log(MOUNT["h"]), math.log(hu), k_h))
        gx, gy = kit.lerp(MOUNT["x"], gx, k_h), kit.lerp(MOUNT["y"], gy, k_h)
    elif t < T_GROW:
        s = hu * (1.0 if hu < 42 else 0.0)
    else:
        s = MOUNT["h"] * kit.ramp(t, T_GROW, T_TALL)
        gx, gy = MOUNT["x"], MOUNT["y"]
    grain.location, grain.scale = (gx, gy, G), (s / H,) * 3
    pts["grain"] = (gx, gy, G + s)
    grain_m = 8500.0 * s / MOUNT["h"]
    # hair
    hu = size("hair", z)
    s = hu / H * vis(hu) * late
    O["hair"].location, O["hair"].scale = (XC - 0.46 * hu, 0.0, G), (s, s, s)
    pts["hair"] = (max(XC - 0.46 * hu - 1.6 * hu, -2.2), 0.0, G + hu)
    # cell: breathes a little
    hu = size("cell", z)
    s = hu / H * vis(hu) * late
    w = 0.018 * math.sin(t * 2.3)
    O["cell"].location, O["cell"].scale = (XC - 0.88 * hu, 0.0, G), (s * (1 + w), s, s * (1 - w))
    pts["cell"] = (XC - 0.88 * hu, 0.0, G + 0.8 * hu)
    # bacterium: rocks a little
    hu = size("bact", z)
    s = hu / H * vis(hu) * late
    O["bact"].location, O["bact"].scale = (XC - 0.30 * hu, 0.0, G), (s, s, s)
    O["bact"].rotation_euler = (0.05 * math.sin(t * 1.7), 0, 0.03 * math.sin(t * 1.3))
    pts["bact"] = (XC - 0.80 * hu, 0.0, G + 0.42 * hu)
    # virus: the subject. Hook pose -> (gone) -> ladder -> last shot
    hu = size("virus", z)
    vx, vy, vs = XC - 0.88 * hu, 0.0, hu * vis(hu)
    if hook:
        vs = HOOK["pair"] * (1 - kit.ramp(t, T_BACK, T_BACK + 1.1))
        vx, vy = HOOK["vx"], HOOK["y"]
    elif k_f > 0:
        vs = kit.lerp(vs, LAST["pair"], k_f)
        vx, vy = kit.lerp(vx, LAST["vx"], k_f), kit.lerp(vy, LAST["y"], k_f)
    bob = 0.04 * vs * math.sin(t * 2.4)
    v = O["virus"]
    v.location, v.scale = (vx, vy, G + vs / 2 + bob + 0.02 * vs), (vs / H,) * 3
    v.rotation_euler = (0.25 * math.sin(t * 0.6), 0.2 * math.cos(t * 0.5), 0.45 * t)
    pts["virus"] = (vx, vy, G + vs + bob)
    pts["virusc"] = (vx, vy, G + vs / 2 + bob)
    # the person
    you = O["you"]
    body = 1.115 * you["size"]
    if hook:
        hs = HOOK["pair"] * (1 - kit.ramp(t, T_BACK + 0.1, T_BACK + 1.2))
        yx, yy = HOOK["yx"], HOOK["y"]
        hop = 0.22 * hs * math.sin(math.pi * kit.ramp(t, 0.5, 1.0))
        kit.pose_person(you, (yx, yy, G + hop), (-0.85, -0.55), False, t, hs / body,
                        arms_up=0.45 < t < 1.25, tilt=(-0.12 * kit.ramp(t, 0.0, 0.5), 0.0))
    else:
        big = size("virus", z)
        hs = kit.lerp(big, LAST["pair"], k_f) * kit.pop(t, T_YOU, 0.4)
        yx, yy = kit.lerp(XC + 0.1, LAST["yx"], k_f), kit.lerp(0.0, LAST["y"], k_f)
        dt = t - T_TALL
        hop = 0.25 * hs * abs(math.sin(dt * 5.2)) * kit.ramp(dt, 0.0, 0.2) * (1 - kit.ramp(dt, 1.1, 1.6)) if dt > 0 else 0.0
        look = kit.ramp(t, T_GROW + 0.5, T_GROW + 1.4) * (1 - kit.ramp(t, T_TALL - 0.5, T_TALL + 0.1))   # glances back at it
        kit.pose_person(you, (yx, yy, G + hop), (-0.85 - 0.1 * look, -0.55 + 1.1 * look), False, t, hs / body,
                        arms_up=dt > 0 and dt < 1.6, tilt=(-0.10 * look, 0.0))
    pts["you"] = (yx, yy, G + hs * 1.52)
    pts["youc"] = (yx, yy, G + hs * 0.5)
    # Everest rises beside the grain
    e = kit.ramp(t, T_EV, T_EV + 1.3)
    e = e + 0.04 * math.sin(math.pi * kit.ramp(t, T_EV + 0.9, T_EV + 1.7))
    O["everest"].scale = (1, 1, e) if e > 0.002 else (0, 0, 0)
    pts["everest"] = (EV_X, EV_Y, G + EV_H * e)
    kit.aim(M, (0, 0, CZ), az=-90, el=6, dist=40.0, lens=96.0, focus=(0, 0.3, CZ))
    return {"pts": pts, "zoom": round(10 ** LC[i], 3), "gm": round(grain_m, 1), "kh": round(k_h, 4),
            "ev": round(min(e, 1.0), 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

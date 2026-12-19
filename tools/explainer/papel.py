"""CuboLab: "Quantas dobras pro papel chegar na Lua?" (a paper stack that doubles, on a zooming-out clay model).

Thickness after n folds = 0.1 mm x 2^n. The camera never moves: the world shrinks around the foot of the stack
(a "powers of ten" pull-back), so each landmark slides in from the right at its true size relative to the stack.
10 folds 10.2 cm, 14 folds 1.64 m, 20 folds 105 m, 23 folds 839 m, 27 folds 13.4 km, 30 folds 107 km,
42 folds 439,805 km (the Moon is about 384,400 km away). Earth and Moon balls are enlarged in the last shot.
    python tools/explainer/papel.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 45.5
N = int(END * FPS)
XC, G = -1.5, 0.03                    # the stack's x, the model's floor height
GAP = 0.45                            # clear strip between the stack and the nearest landmark
T_FOLD, T_ZOOM, T_42, T_CARD = 3.0, 5.2, 36.5, 40.5
MOON_KM, EARTH_KM, SPACE_KM = 384400.0, 6371.0, 100.0
V0 = 1.7 / 3.0                        # metres per unit in the hook: the person is 3 units tall


def thick(f):
    """Paper thickness in metres after f folds."""
    return 1e-4 * 2.0 ** f


def _lv(f, hc):
    return math.log10(thick(f) / hc)


# (time, folds, log10 of metres per unit). On the landmark folds the stack stands hc units tall and the view
# keeps drifting out a little, so nothing ever freezes.
KEYS = [(0.0, 0, math.log10(V0)), (T_FOLD, 0, math.log10(V0)), (3.8, 1, math.log10(V0)), (4.5, 2, math.log10(V0)),
        (T_ZOOM, 3, math.log10(V0)),
        (7.6, 10, _lv(10, 5.2)), (9.4, 10, _lv(10, 4.9)),
        (11.2, 14, _lv(14, 4.6)), (12.6, 14, _lv(14, 4.4)),
        (15.2, 20, _lv(20, 5.6)), (17.3, 20, _lv(20, 5.3)),
        (19.0, 23, _lv(23, 5.6)), (20.8, 23, _lv(23, 5.3)),
        (23.0, 27, _lv(27, 5.6)), (25.6, 27, _lv(27, 5.3)),
        (27.4, 30, _lv(30, 5.6)), (29.4, 30, _lv(30, 5.3)),
        (31.6, 36, _lv(36, 5.3)),
        (33.4, 39, _lv(42, 6.9)), (34.0, 39, _lv(42, 6.9)),      # the view now holds the whole way to the Moon
        (34.7, 40, _lv(42, 6.9)), (35.6, 41, _lv(42, 6.9)), (T_42, 42, _lv(42, 6.9)), (END + 2, 42, _lv(42, 6.9))]


def _raw(t):
    for (t0, f0, a), (t1, f1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return f0 + (f1 - f0) * k, a + (b - a) * k
    return KEYS[-1][1], KEYS[-1][2]


def _tracks():
    raw = [_raw(i / FPS) for i in range(-8, N + 8)]
    F, LV = [], []
    for i in range(N):
        w = raw[i + 2:i + 15]                      # 13 frames centred on i
        F.append(sum(a for a, _ in w) / len(w))
        LV.append(sum(b for _, b in w) / len(w))
    return F, LV


F, LV = _tracks()


def quad(name, m, bevel=0.05):
    """A box whose corners are set every frame (set_box), so its rounded edges keep their size."""
    v = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = kit.bpy.data.meshes.new(name)
    me.from_pydata(v, [], faces)
    me.update()
    o = kit.bpy.data.objects.new(name, me)
    kit.bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = bevel, 4
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    me.materials.append(m)
    return o


def set_box(o, x0, x1, y0, y1, z0, z1):
    k = 0
    for x in (x0, x1):
        for y in (y0, y1):
            for z in (z0, z1):
                o.data.vertices[k].co = (x, y, z)
                k += 1
    o.data.update()


def paper_mat():
    """Teal clay with fine layer lines, like the edge of a stack of paper."""
    m = mat("paper", (0.03, 0.60, 0.57), emit=(0.03, 0.60, 0.57), strength=0.14)
    nt = m.node_tree
    mix = next(n for n in nt.nodes if n.type == "MIX")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 5.0
    wave.inputs["Distortion"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.015, 0.36, 0.37, 1)
    ramp.color_ramp.elements[1].color = (0.03, 0.66, 0.62, 1)
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    b = nt.nodes["Principled BSDF"]
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    return m


def earth_mat():
    m = mat("earth", (0.16, 0.40, 0.62))
    nt = m.node_tree
    mix = next(n for n in nt.nodes if n.type == "MIX")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.7
    nz.inputs["Detail"].default_value = 3
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.15, 0.38, 0.60, 1)
    ramp.color_ramp.elements[1].position = 0.56
    ramp.color_ramp.elements[1].color = (0.30, 0.52, 0.27, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    return m


def build():
    rng = random.Random(11)
    sc, M = kit.start("B")
    kit.slab(M, 8.6, 3.4, top=M["floor"][0])
    O = dict(M=M, marks=[])
    # backdrop: dark "space" wall with clay stars, and in front of it a sky plate that ends where space begins
    box("space", (0, 4.5, 9), (60, 0.4, 26), mat("space", (0.045, 0.06, 0.12)), 0.0)
    star = mat("star", (0.93, 0.88, 0.74))
    for _ in range(38):
        s = rng.uniform(0.05, 0.10)
        o = box("star", (rng.uniform(-5.5, 5.5), 4.22, rng.uniform(0.6, 13.5)), (s, 0.04, s), star, 0.0)
        o.rotation_euler.y = math.pi / 4
    O["sky"] = quad("sky", mat("sky", (0.30, 0.45, 0.52)), 0.12)
    # the stack of paper (the subject) and the flap that folds over in the first three folds
    paper = paper_mat()
    O["col"], O["flap"] = quad("col", paper, 0.035), quad("flap", paper, 0.02)
    O["tip"] = box("tip", (0, 0, 0), (0.56, 0.61, 0.07), M["accent_glow"], 0.03)
    # the Moon on its stand
    moon = mat("moon", (0.74, 0.72, 0.68))
    crater = mat("crater", (0.52, 0.50, 0.48))
    parts = [kit.ball("moon", (0, 0, 0), 1.0, moon, 40)]
    for (a, b, r) in ((-0.5, 0.35, 0.26), (0.45, -0.2, 0.2), (0.15, 0.55, 0.15), (-0.2, -0.5, 0.17), (0.6, 0.45, 0.12)):
        y = -math.sqrt(max(0.0, 1 - a * a - b * b))
        n = kit.Vector((a, y, b))
        parts.append(kit.cyl("crater", n * 0.985, r, 0.05, crater, 20, rot=n.to_track_quat("Z", "Y").to_euler()))
    O["moon"] = kit.group("moonG", parts)
    O["rod"] = quad("wire", M["dark"], 0.012)
    O["earth"] = kit.ball("earth", (0, 0, 0), 1.0, earth_mat(), 64)
    # landmarks: each is built in its own units with its base at the origin and scaled per frame.
    # (root, real height in metres, height in its own units, c): it stands GAP + c x its height to the right.
    # 1. a mug, 9.5 cm
    cup = [kit.cyl("mug", (0, 0, 0.475), 0.33, 0.95, M["white"], 40),
           kit.cyl("mugBand", (0, 0, 0.50), 0.336, 0.22, M["red"], 40),
           kit.cyl("coffee", (0, 0, 0.935), 0.28, 0.04, mat("coffee", (0.20, 0.11, 0.06), 0.4), 32),
           box("hT", (0.44, 0, 0.68), (0.26, 0.11, 0.10), M["white"], 0.04),
           box("hB", (0.44, 0, 0.30), (0.26, 0.11, 0.10), M["white"], 0.04),
           box("hS", (0.55, 0, 0.49), (0.10, 0.11, 0.48), M["white"], 0.04)]
    O["marks"].append(dict(root=kit.group("mugG", cup), real=0.095, native=0.95, c=0.53, name="mug"))
    # 2. a 30-storey building, 100 m (1 unit = 10 m)
    win = mat("win", (0.16, 0.22, 0.30), 0.5)
    b = [box("bld", (0, 0, 5.0), (2.6, 2.2, 10.0), M["wall"], 0.10),
         box("bldTop", (0, 0, 10.0), (2.75, 2.35, 0.16), M["trim"], 0.05),
         box("bldDoor", (0, -1.11, 0.16), (0.5, 0.05, 0.3), M["dark"], 0.02),
         box("low", (2.75, 0.1, 1.7), (2.0, 1.9, 3.4), M["shelf"], 0.10),
         box("lowTop", (2.75, 0.1, 3.42), (2.12, 2.02, 0.12), M["trim"], 0.04)]
    for k in range(30):
        b.append(box("floor", (0, -1.10, 0.36 + k * 0.322), (2.2, 0.05, 0.15), win, 0.02))
    for k in range(8):
        b.append(box("lowWin", (2.75, -0.86, 0.5 + k * 0.38), (1.6, 0.05, 0.16), win, 0.02))
    O["marks"].append(dict(root=kit.group("bldG", b), real=100.0, native=10.0, c=0.42, name="bld"))
    # 3. the tallest building in the world, 828 m (1 unit = 100 m), a generic stepped spire
    steel = mat("steel", (0.52, 0.60, 0.66))
    tw = []
    for (w, z0, z1) in ((1.10, 0.0, 2.4), (0.86, 2.3, 4.4), (0.62, 4.3, 6.0), (0.40, 5.9, 7.2), (0.13, 7.1, 8.28)):
        tw.append(box("tier", (0, 0, (z0 + z1) / 2), (w, w, z1 - z0), steel, 0.05))
        if w > 0.3:
            for k in range(4):
                z = z0 + 0.25 + (z1 - z0 - 0.4) * k / 4
                tw.append(box("tierWin", (0, -w / 2 - 0.005, z + 0.1), (w * 0.78, 0.03, 0.12), win, 0.01))
    O["marks"].append(dict(root=kit.group("towerG", tw), real=828.0, native=8.28, c=0.35, name="tower"))
    # 4. Mount Everest, 8.85 km (1 unit = 1 km), with an airliner cruising at 11 km (drawn much too big)
    rock = [mat("rock0", (0.42, 0.30, 0.22)), mat("rock1", (0.50, 0.38, 0.29)), mat("rock2", (0.58, 0.50, 0.44))]
    mt = []

    def peak(name, x, r, h, m, z0=0.0, turn=0.0):
        kit.bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=r, radius2=0.0, depth=h, location=(x, 0, z0 + h / 2),
                                            rotation=(0, 0, turn))
        o = kit.bpy.context.object
        o.name = name
        o.scale = (1, 0.42, 1)
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = 0.16, 3
        for p in o.data.polygons:
            p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        o.data.materials.append(m)
        mt.append(o)
    peak("everest", 0.0, 5.2, 8.85, rock[1], turn=0.3)
    peak("snow", 0.0, 5.2 * 0.31, 8.85 * 0.30, M["white"], z0=8.85 * 0.715, turn=0.3)
    peak("ridgeL", -3.1, 3.2, 5.6, rock[0], turn=1.1)
    peak("snowL", -3.1, 3.2 * 0.2, 5.6 * 0.19, M["white"], z0=5.6 * 0.83, turn=1.1)
    peak("ridgeR", 3.3, 2.6, 4.4, rock[2], turn=2.0)
    mt[0].location.y = 0.3
    mt[1].location.y = 0.3
    for (x, z, s) in ((-4.9, 6.6, 1.0), (4.6, 6.0, 0.8)):
        mt.append(box("cloud", (x, 0.9, z), (2.6 * s, 0.8, 0.8 * s), M["white"], 0.38))
        mt.append(box("cloud", (x + 0.7 * s, 0.9, z + 0.45 * s), (1.5 * s, 0.8, 0.7 * s), M["white"], 0.33))
    O["marks"].append(dict(root=kit.group("everestG", mt), real=8848.0, native=8.85, c=0.90, name="everest"))
    pl = [box("fus", (0, 0, 0), (1.7, 0.30, 0.30), M["white"], 0.14),
          box("wing", (-0.05, 0, -0.03), (0.42, 1.9, 0.07), M["trim"], 0.03),
          box("tailW", (-0.74, 0, 0.05), (0.26, 0.74, 0.06), M["trim"], 0.025),
          box("fin", (-0.74, 0, 0.26), (0.28, 0.06, 0.36), M["red"], 0.025),
          box("cock", (0.70, -0.11, 0.07), (0.2, 0.1, 0.1), win, 0.02)]
    O["plane"] = kit.group("planeG", pl)
    O["plane"].parent = O["marks"][-1]["root"]
    O["you"] = kit.person(M, rng, you=True)
    key = M["_key"]
    key.location = (-8, -11, 15)
    key.data.energy, key.data.size = 2600, 7.0
    key.rotation_euler = (kit.Vector((0, 0, 4.2)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 420, (1.0, 0.9, 0.8), 5.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (4.5, -11, 2.5)
    o.rotation_euler = (kit.Vector((0, 0, 3.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, O


def vis(hu):
    """Landmarks melt away when tiny and are parked while far too big (by then they are far off frame)."""
    return kit.ramp(hu, 0.12, 0.30) if hu < 45 else 0.0


def pose(sc, O, i):
    t, f, V = i / FPS, F[i], 10 ** LV[i]              # V: metres per unit
    M = O["M"]
    km = V / 1000.0
    # the Earth: flat ground until the view is thousands of km wide, then a dome that rises into a ball
    zb = 1.0 * kit.ramp(f, 36.3, 37.8)
    re = math.hypot(EARTH_KM / km, 0.5)              # drawn radius: true, but never under 0.5
    earth = O["earth"]
    if f > 36.3:
        earth.location, earth.scale = (XC, 0, G + zb - re), (re, re, re)
    else:
        earth.location, earth.scale = (XC, 0, -5), (0, 0, 0)
    earth.rotation_euler = (0.4, 0.3, 1.2)
    base = G + zb
    # the stack
    fold = min(f, 3.0)
    th = 0.05 + 0.03 * fold
    hd = max(thick(f) / V, th)
    col, flap = O["col"], O["flap"]
    k = int(fold) if fold < 3 else 3
    a = math.pi * kit.smooth(fold - k)
    flap.rotation_euler, flap.scale = (0, 0, 0), (1, 1, 1)
    col.location, col.rotation_euler = (0, 0, 0), (0, 0, 0)
    if t < T_FOLD:                                    # the sheet hovers upright, then lies down
        d = kit.ramp(t, 1.7, 2.8)
        set_box(col, -1.0, 1.0, -0.55, 0.55, 0, th)
        col.location = (XC + 0.25, -0.275, kit.lerp(2.75 + 0.10 * math.sin(t * 3.0), G, d))
        col.rotation_euler = (math.pi / 2 * (1 - d), 0, 0.22 * (1 - d) * math.sin(t * 1.9 + 0.6))
        flap.location, flap.scale = (0, 0, -5), (0, 0, 0)
    elif k == 0:
        set_box(col, XC - 0.75, XC + 0.25, -0.825, 0.275, G, G + th)
        set_box(flap, 0, 1.0, -0.825, 0.275, -th, 0)
        flap.location, flap.rotation_euler = (XC + 0.25, 0, G + th), (0, -a, 0)
    elif k == 1:
        set_box(col, XC - 0.75, XC + 0.25, -0.275, 0.275, G, G + th)
        set_box(flap, XC - 0.75, XC + 0.25, -0.55, 0, -th, 0)
        flap.location, flap.rotation_euler = (0, -0.275, G + th), (-a, 0, 0)
    elif k == 2:
        set_box(col, XC - 0.25, XC + 0.25, -0.275, 0.275, G, G + th)
        set_box(flap, -0.5, 0, -0.275, 0.275, -th, 0)
        flap.location, flap.rotation_euler = (XC - 0.25, 0, G + th), (0, a, 0)
    else:
        set_box(col, XC - 0.25, XC + 0.25, -0.275, 0.275, base - 0.02, base + hd)
        flap.location, flap.scale = (0, 0, -5), (0, 0, 0)
    top = base + hd
    tip = O["tip"]
    tip.location = (XC, 0, top + 0.02)
    s = kit.ramp(t, T_ZOOM, T_ZOOM + 0.6)
    tip.scale = (s, s, s * (1 + 0.25 * math.sin(t * 6.0)))
    # the sky plate: its top edge is where space begins (100 km)
    sky_top = min(SPACE_KM / km, 30.0) - 0.5 * kit.ramp(f, 34.0, 36.0)
    set_box(O["sky"], -30, 30, 3.85, 4.05, -0.6, max(sky_top, -0.55))
    # landmarks
    pts = {}
    for m in O["marks"]:
        hu = m["real"] / V
        s = hu / m["native"] * vis(hu)
        x = XC + 0.25 + GAP + m["c"] * hu
        m["root"].location, m["root"].scale = (x, 0.0, G), (s, s, s)
        pts[m["name"]] = (x, 0, G + hu)
    ev = O["marks"][-1]
    px = -5.6 + 1.5 * (t - 22.4)
    O["plane"].location = (px, 0.0, 11.0)
    O["plane"].scale = (1.6, 1.6, 1.6) if 21.0 < t < 28.5 else (0, 0, 0)
    es = ev["root"].scale[0]
    pts["plane"] = (ev["root"].location[0] + px * es, 0, G + 11.0 * es)
    # the subject: looks at the sheet, measures up against the stack at fold 14, cheers at the end
    you = O["you"]
    if t < 31.0:
        hu = 1.7 / V
        x = XC + 0.25 + GAP + 0.62 * hu
        hop = 0.25 * math.sin(math.pi * kit.ramp(t, 2.35, 2.95)) if t < T_FOLD else 0.0
        look = 0.16 * kit.ramp(t, 0.9, 1.5) * (1 - kit.ramp(t, 2.0, 2.4))       # leans back to look at the Moon
        kit.pose_person(you, (x, 0.0, G + hop * hu / 3.0), (-1.0, -0.75), False, t, hu / (1.115 * you["size"]) * vis(hu),
                        arms_up=(11.2 < t < 13.0), tilt=(-look, 0.0))
        ar = 1 - kit.ramp(hu, 5.5, 7.5)                 # the arrow would be huge in the close-up
        you["parts"]["arrow"].scale = (ar, ar, ar)
        pts["you"] = (x, 0, G + hu * 1.66)
        pts["head"] = (x, 0, G + hu)
    else:
        s = kit.pop(t, 34.0, 0.4) * 1.25
        you["parts"]["arrow"].scale = (1, 1, 1)
        x = 1.9
        hop = 0.3 * abs(math.sin((t - T_42) * 5.2)) * kit.ramp(t, T_42, T_42 + 0.2) * (1 - kit.ramp(t, T_42 + 2.4, T_42 + 3.0))
        kit.pose_person(you, (x, -0.2, G + hop), (-0.8, -0.6), False, t, s, arms_up=t > T_42, tilt=(-0.12, 0.0))
        pts["you"] = (x, -0.2, G + hop + 2.45)
        pts["head"] = (x, -0.2, G + 1.6)
    # the Moon: a goal hanging over the hook, then the real distance in the last shot
    k = V0 / V
    w = kit.ramp(t, 10.0, 12.0)
    mx = kit.lerp(XC + 0.9 * min(k, 3.0), XC + 0.9, w)
    mz = min(7.4 * k, 16.0) if t < 11.0 else min(base + MOON_KM / km, 16.0)
    mr = kit.lerp(0.55 * min(k, 2.5), 0.38, w)
    O["moon"].location, O["moon"].scale = (mx, 0.6, mz), (mr, mr, mr)
    O["moon"].rotation_euler = (0, 0, 0.25 * math.sin(t * 0.7))
    set_box(O["rod"], mx - 0.022, mx + 0.022, 0.578, 0.622, mz, 40.0)
    kit.aim(M, (0, 0, 4.2), az=-90, el=6, dist=40.0, lens=96.0, focus=(0, 0, 4.2))
    pts["sheet"] = (XC + 0.25, -0.275, col.location.z + 0.6) if t < T_FOLD else (XC, 0, G)
    pts.update(top=(XC, 0, top), base=(XC, 0, base), moon=(mx, 0.6, mz + mr), moonc=(mx, 0.6, mz),
               space=(2.6, 3.85, sky_top), earth=(XC, 0, G + zb - re))
    return {"pts": pts, "f": round(f, 4), "n": int(f + 0.03), "v": V}


if __name__ == "__main__":
    kit.run(build, pose, N)

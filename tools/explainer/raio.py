"""CuboLab: "Qual a chance de um raio te acertar?" (five little clay sets under a stormy clay sky on the desk).

Facts shown (all "cerca de"): about 44 lightning flashes a second worldwide (NASA); a flash heats the air to about
30,000 °C, about 5 times the surface of the Sun (about 6,000 °C) (US National Weather Service); the US estimate
(NWS) of the odds of being struck: about 1 in 1.2 million in a year, about 1 in 15,300 over an 80-year life;
lightning does strike the same place twice: tall towers are hit many times a year; about 9 in 10 people struck
survive (NWS: about 90%); when thunder roars, go indoors.
The sets sit side by side on the desk and the camera cuts between them: the field (hook and the ending, VOCÊ with
an umbrella and a house), a clay globe with flashes popping, a giant thermometer next to a clay Sun, a stadium of
15,300 clay people (the lifetime odds; VOCÊ in teal in the middle) and a little town with a tall tower.
The 15,300 are 29 single figures around VOCÊ plus 509 instanced blocks of 30 (1 + 29 + 509 x 30 = 15,300).
Lightning is a bright emissive zig-zag shown for 5 frames; never more than 2.5 strikes a second.
    python tools/explainer/raio.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from mathutils import Matrix  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 45.5
N = int(END * FPS)

# ---- timing (keep in step with raio_overlay.py) ----
T_GLOBE, T_HEAT, T_ODDS, T_TOWER, T_HOME, T_CARD = 3.4, 9.4, 15.2, 27.6, 34.4, 40.5
T_RISE0, T_SUN, T_RISE1, T_POP = 9.75, 10.6, 11.3, 12.9         # the thermometer
T_FILL0, T_FILL1, T_HIT = 19.3, 24.4, 25.4                      # the crowd fills, then one of them is struck
T_ZOOM0, T_ZOOM1 = 19.5, 24.9
T_FOLD, T_DOOR, T_WALK0, T_WALK1, T_SHUT = 37.0, 37.3, 37.45, 39.15, 39.3
RATE = 44.0                                                    # flashes a second, worldwide
BOLT_ON = 0.2                                                  # a strike is visible for 5 frames

# ---- where the sets are on the desk (x of each set's centre) ----
XF, XG, XT, XC, XW = -120.0, -80.0, -40.0, 35.0, 110.0

# ---- the stadium of 15,300 ----
COLS, ROWS, SP = 102, 150, 0.62
BC, BR = 6, 5                                                  # a block is 6 x 5 people
NBX, NBY = COLS // BC, ROWS // BR                              # 17 x 30 blocks
YOU_C, YOU_R = 51, 75
YOU_B = (YOU_C // BC, YOU_R // BR)
HIT_C, HIT_R = 14, 128                                         # the one who is struck
EL_C = 30.0
H_WIDE = 104.0


def cell_xy(c, r):
    return XC + (c - (COLS - 1) / 2) * SP, (r - (ROWS - 1) / 2) * SP


YOU_XY = cell_xy(YOU_C, YOU_R)
HIT_XY = cell_xy(HIT_C, HIT_R)


def crowd_h(t):
    """Height of the frame (world units) on the crowd: from VOCÊ and a few neighbours to the whole stadium."""
    k = kit.ramp(t, T_ZOOM0, T_ZOOM1)
    return 5.2 * (H_WIDE / 5.2) ** k


def _crowd_plan():
    rng = random.Random(15300)
    # the 59 around VOCÊ, nearest first, one by one
    bx, by = YOU_B
    mine = [(c, r) for c in range(bx * BC, bx * BC + BC) for r in range(by * BR, by * BR + BR) if (c, r) != (YOU_C, YOU_R)]
    mine.sort(key=lambda p: (math.hypot((p[0] - YOU_C) * 1.0, (p[1] - YOU_R) * 0.8), p))
    single = []
    for j, (c, r) in enumerate(mine):
        x, y = cell_xy(c, r)
        single.append(dict(x=x + rng.uniform(-0.05, 0.05), y=y + rng.uniform(-0.05, 0.05), face=rng.uniform(-0.3, 0.3),
                           size=rng.uniform(0.94, 1.04), var=rng.randrange(8),
                           t=T_FILL0 + 1.0 * (j / (len(mine) - 1)) ** 0.85))
    # the blocks pop in as the camera pulls back past them (a little inside the frame, so the pops are seen)
    blocks = []
    sin_el = math.sin(math.radians(EL_C))
    for gx in range(NBX):
        for gy in range(NBY):
            if (gx, gy) == YOU_B:
                continue
            cx = XC + ((gx + 0.5) * BC - COLS / 2) * SP
            cy = ((gy + 0.5) * BR - ROWS / 2) * SP
            rho = math.hypot((cx - YOU_XY[0]) * 32 / 9, (cy - YOU_XY[1]) * sin_el / 0.3)
            blocks.append(dict(x=cx, y=cy, rho=rho, var=rng.randrange(4)))
    blocks.sort(key=lambda b: (b["rho"], b["x"], b["y"]))
    t_min = T_FILL0 + 1.1
    for j, b in enumerate(blocks):
        t = None
        for i in range(int(T_ZOOM0 * FPS), int(T_FILL1 * FPS) + 1):
            if crowd_h(i / FPS) * 0.85 >= b["rho"]:
                t = i / FPS
                break
        late = T_FILL1 - 0.9 + 0.9 * j / len(blocks)
        jit = rng.uniform(0.0, 0.3) if t is not None else 0.0          # ragged, organic edges
        b["t"] = max(t_min + 0.002 * j, min(t + jit if t is not None else late, late))
    blocks.sort(key=lambda b: b["t"])
    return single, blocks


SINGLE, BLOCKS = _crowd_plan()


def crowd_count(t):
    if t < T_FILL0:
        return 1
    n = 1 + sum(1 for s in SINGLE if s["t"] <= t) + BC * BR * sum(1 for b in BLOCKS if b["t"] <= t)
    return n


# ---- strikes: (time, bolt, strike point, z rotation) ----
TREE = (XF + 2.35, 1.3, 2.45)
SCORCH = (XF + 1.65, 0.1, 0.06)
TOWER_TIP = (XW + 0.9, 1.4, 6.85)
THERMO_TOP = (XT, 0.3, 7.95)
STRIKES = [
    (-0.06, "f1", SCORCH, 0.0), (1.75, "f2", (XF - 0.55, 2.05, 0.06), 0.4),
    (T_HEAT + 0.12, "th", THERMO_TOP, 0.0),
    (T_HIT, "cr", (HIT_XY[0], HIT_XY[1], 1.05), 0.0),
    (T_HOME + 0.22, "f1", (XF + 0.9, 2.5, 0.06), 2.6), (36.75, "f2", (XF - 0.2, 2.6, 0.06), 3.0),
]
TOWER_T = [28.25, 29.45, 30.35, 31.05, 31.65, 32.2, 32.7, 33.15, 33.6, 34.0]
STRIKES += [(t0, f"t{k % 3}", TOWER_TIP, 0.0) for k, t0 in enumerate(TOWER_T)]
STRIKES.sort()
SET_OF = {"f1": "field", "f2": "field", "th": "thermo", "cr": "crowd", "t0": "tower", "t1": "tower", "t2": "tower"}

# ---- the globe's little flashes ----
G_C, G_R = V((XG, 0.2, 3.15)), 1.85
N_SLOT, SPARK_LIFE = 18, 0.3


def _sparks():
    rng = random.Random(44)
    out = []
    n = int((T_HEAT - T_GLOBE + 0.5) * RATE)
    for k in range(n):
        while True:
            d = V((rng.uniform(-1, 1), rng.uniform(-1, 0), rng.uniform(-0.9, 0.9)))
            if 0.3 < d.length <= 1.0 and d.normalized().y < -0.35:
                break
        d.normalize()
        out.append((T_GLOBE + (k + rng.uniform(-0.35, 0.35)) / RATE, G_C + d * (G_R + 0.04), rng.uniform(0, math.pi)))
    return out


SPARKS = _sparks()


def world_count(t):
    return int(RATE * max(t, 0.0))


# ------------------------------------------------------------------------------------------------- building
def _bake(a):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear()
    old, a.data = a.data, me
    bpy.data.meshes.remove(old)
    a.hide_render = True
    a.location = (0, 0, -40)
    return me


def _join(parts, bevel=0.03):
    """Join boxes into one mesh with its origin at (0, 0, 0) and the bevel baked in (so it can be instanced)."""
    a = parts[0]
    with bpy.context.temp_override(active_object=a, selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    a.data.transform(Matrix.Translation(a.location))
    a.location = (0, 0, 0)
    for poly in a.data.polygons:
        poly.use_smooth = True
    m = a.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = bevel, 2, "ANGLE", math.radians(50)
    a.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return _bake(a)


def figure(body, skin, hair, pants, eye):
    parts = [
        box("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), body, 0),
        box("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0),
        box("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0),
        box("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("eyeR", (0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("armL", (-0.235, 0, 0.47), (0.10, 0.14, 0.34), body, 0),
        box("armR", (0.235, 0, 0.47), (0.10, 0.14, 0.34), body, 0),
    ]
    return _join(parts)


def inst(name, me, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def block_mesh(figs, rng):
    """30 figures (6 x 5) joined into one mesh centred on the block."""
    objs = []
    for c in range(BC):
        for r in range(BR):
            o = inst("bf", figs[rng.randrange(len(figs))])
            o.location = ((c - (BC - 1) / 2) * SP + rng.uniform(-0.05, 0.05), (r - (BR - 1) / 2) * SP + rng.uniform(-0.05, 0.05), 0)
            o.rotation_euler.z = rng.uniform(-0.3, 0.3)
            s = rng.uniform(0.94, 1.04)
            o.scale = (s, s, s)
            objs.append(o)
    a = objs[0]
    a.data = a.data.copy()
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=a, selected_editable_objects=objs, selected_objects=objs):
        bpy.ops.object.join()
    a.data.transform(a.matrix_basis)
    a.matrix_basis = Matrix.Identity(4)
    me = a.data
    a.hide_render = True
    a.location = (0, 0, -40)
    return me


def area(sc, name, pos, tgt, energy, size, col=(1.0, 0.9, 0.8)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.size = energy, col, size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (V(tgt) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def base(M, cx, cy, W, D, top):
    box("base", (cx, cy, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (cx, cy, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    box("top", (cx, cy, 0.0), (W, D, 0.06), top, 0.02)


def sky(M, x0, rng, clouds):
    """The stormy backdrop behind a set: a slate wall with clay clouds hung on thin rods."""
    box("sky", (x0, 10.5, 10), (30, 0.4, 24), M["sky"], 0.0)
    for (cx, cy, cz, s) in clouds:
        cloud(M, (x0 + cx, cy, cz), s, rng)


def cloud(M, c, s, rng):
    cx, cy, cz = c
    for k in range(7):
        a = (k - 3) / 3.0
        r = s * (0.55 + 0.35 * (1 - abs(a)) + rng.uniform(-0.06, 0.06))
        b = kit.ball("cloud", (cx + a * s * 1.25, cy + rng.uniform(-0.2, 0.2), cz + 0.25 * s * (1 - abs(a)) + rng.uniform(-0.1, 0.1)),
                     r, M["cloud"] if k % 2 else M["cloud2"], 24)
        b.scale = (1.0, 0.8, 0.62)
    kit.ball("cloudBase", (cx, cy - 0.1, cz - 0.22 * s), s * 0.9, M["cloud3"], 24).scale = (1.9, 0.8, 0.35)
    for sx in (-0.6, 0.6):
        box("rod", (cx + sx * s, cy + 0.2, cz + 7), (0.035, 0.035, 14), M["dark"], 0.01)


def make_bolt(name, length, seed, M, width=0.11):
    """A zig-zag lightning bolt from (0, 0, length) down to (0, 0, 0), with two little branches."""
    rng = random.Random(seed)
    n = 7
    pts = [V((0, 0, length))]
    for k in range(1, n):
        z = length * (1 - k / n) + rng.uniform(-0.04, 0.04) * length
        side = 1 if k % 2 else -1
        pts.append(V((side * rng.uniform(0.05, 0.13) * length, rng.uniform(-0.03, 0.03) * length, z)))
    pts.append(V((0, 0, 0)))
    objs = []

    def seg(a, b, w):
        d = b - a
        o = box(name, tuple((a + b) / 2), (w, w, d.length + w * 0.9), M["bolt"], w * 0.4)
        o.rotation_euler = (0, 0, 0)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        objs.append(o)
    for a, b in zip(pts, pts[1:]):
        seg(a, b, width)
    for k in (2, 4):
        a = pts[k]
        side = -1 if pts[k].x > 0 else 1
        b = a + V((side * 0.16 * length, 0, -0.12 * length))
        c = b + V((side * 0.04 * length, 0, -0.10 * length))
        seg(a, b, width * 0.6)
        seg(b, c, width * 0.45)
    e = kit.group(name, objs)
    e.scale = (0, 0, 0)
    return e


def house(M, x, y, w, d, h, wall, roof, door=True):
    box("house", (x, y, 0.03 + h / 2), (w, d, h), wall, 0.06)
    for s in (-1, 1):                                  # a gable roof from two slanted slabs
        r = box("roof", (x, y + s * d * 0.26, 0.03 + h + d * 0.2), (w + 0.18, d * 0.62, 0.14), roof, 0.05)
        r.rotation_euler.x = -s * 0.62
    box("gable", (x, y, 0.03 + h + 0.02), (w - 0.06, d * 0.5, 0.28), wall, 0.04)


def build():
    rng = random.Random(7)
    sc, M = kit.start("B")
    M["_key"].data.energy = 0
    M["sky"] = mat("sky", (0.085, 0.10, 0.15))
    M["cloud"] = mat("cloud", (0.36, 0.38, 0.44))
    M["cloud2"] = mat("cloud2", (0.30, 0.32, 0.38))
    M["cloud3"] = mat("cloud3", (0.22, 0.24, 0.29))
    M["bolt"] = mat("bolt", (1, 1, 1), 0.5, emit=(0.80, 0.88, 1.0), strength=14, clay=0)
    M["grass"] = mat("grass", (0.36, 0.50, 0.27))
    M["grass2"] = mat("grass2", (0.30, 0.44, 0.22))
    M["gold"] = mat("gold", (0.88, 0.60, 0.12))
    M["gold_glow"] = mat("goldGlow", (1.0, 0.75, 0.25), emit=(1.0, 0.72, 0.25), strength=3.0, clay=0)
    M["smoke"] = mat("smoke", (0.26, 0.26, 0.28))
    O = dict(M=M, bolts={}, lights={})

    # ================= the field: hook and ending =================
    base(M, XF, 0, 10.4, 6.2, M["grass"])
    sky(M, XF, rng, [(-4.0, 6.5, 9.0, 1.6), (1.5, 7.5, 10.0, 2.0), (6.0, 6.8, 8.6, 1.4), (-0.4, 3.2, 9.4, 1.3)])
    for k in range(30):
        gx, gy = rng.uniform(-4.9, 4.9), rng.uniform(-2.9, 2.6)
        if -4.4 < gx < -1.2 and -0.4 < gy < 2.3:
            continue
        box("tuft", (XF + gx, gy, 0.08), (rng.uniform(0.12, 0.22), rng.uniform(0.1, 0.18), rng.uniform(0.08, 0.16)),
            M["grass2"], 0.03, rot=rng.uniform(0, 1))
    for k in range(14):                                # fence along the back
        box("post", (XF - 5.0 + k * 0.77, 2.85, 0.4), (0.1, 0.1, 0.76), M["shelf"], 0.03)
    for z in (0.34, 0.62):
        box("rail", (XF, 2.85, z), (10.2, 0.06, 0.08), M["shelf"], 0.02)
    # the tree that gets struck
    tx, ty = TREE[0], TREE[1]
    box("trunk", (tx, ty, 0.75), (0.26, 0.26, 1.45), M["shelf"], 0.06)
    for dz, s in ((1.55, 1.25), (2.05, 0.95), (2.45, 0.55)):
        box("leaf", (tx, ty, dz), (s, s, 0.55), M["leaf"], 0.12, rot=rng.uniform(0, 1))
    # the house VOCÊ runs into at the end
    hx, hy = XF - 2.8, 1.15
    house(M, hx, hy, 2.4, 2.0, 1.75, M["white"], M["red"])
    box("doorway", (hx, hy - 1.01, 0.03 + 0.68), (0.66, 0.04, 1.36), mat("doorway", (0.05, 0.035, 0.03), 0.9, clay=0), 0.02)
    box("doorTrim", (hx, hy - 1.02, 1.43), (0.82, 0.06, 0.1), M["trim"], 0.02)
    door_p = box("door", (0.33, 0, 0.68), (0.64, 0.06, 1.34), M["shelf"], 0.03)
    knob = kit.ball("knob", (0.56, -0.05, 0.68), 0.04, M["gold"], 12)
    O["door"] = kit.group("doorHinge", [door_p, knob], (hx - 0.33, hy - 1.04, 0.03))
    win_m = kit.color_mat("window", emission=2.2, clay=False)
    O["window"] = box("window", (hx + 0.78, hy - 1.01, 1.05), (0.5, 0.04, 0.5), win_m, 0.02)
    box("winFrame", (hx + 0.78, hy - 1.0, 1.05), (0.62, 0.03, 0.62), M["trim"], 0.02)
    for k, (sx, sy) in enumerate(((-2.8, -0.35), (-2.6, -0.95), (-2.0, -1.5), (-1.2, -1.85))):
        box("stone", (XF + sx, sy, 0.05), (0.42, 0.34, 0.06), M["floor"][k % 2], 0.03, rot=rng.uniform(-0.4, 0.4))
    # VOCÊ and the umbrella
    you = kit.person(M, rng, you=True, marker=False)
    canopy_m = mat("umbrella", (0.78, 0.30, 0.22))
    pole = box("pole", (0.30, -0.05, 1.02), (0.04, 0.04, 1.0), M["dark"], 0.015)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.74, depth=0.30, location=(0, 0, 0))
    can = bpy.context.object
    can.data.materials.append(canopy_m)
    for p in can.data.polygons:
        p.use_smooth = True
    bv = can.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.03, 2
    tip = kit.ball("tip", (0, 0, 0.17), 0.04, M["dark"], 12)
    tip.parent = can
    O["canopy"] = can
    can.parent = you["root"]
    pole.parent = you["root"]
    you["parts"]["pole"] = pole
    O["you"] = you
    # rain
    rain_m = mat("rain", (0.66, 0.74, 0.86), 0.4, clay=0)
    rr = random.Random(11)
    O["rain"] = []
    for k in range(64):
        d = box("drop", (0, 0, 0), (0.024, 0.024, 0.34), rain_m, 0.01)
        d.rotation_euler.y = 0.12
        O["rain"].append((d, rr.uniform(-5.0, 5.0), rr.uniform(-2.9, 2.6), rr.uniform(0, 9.5)))
    O["bolts"]["f1"] = make_bolt("f1", 9.5, 3, M, width=0.17)
    O["bolts"]["f2"] = make_bolt("f2", 9.0, 8, M, width=0.15)
    sc_ = kit.cyl("scorch", (SCORCH[0], SCORCH[1], 0.045), 0.3, 0.02, mat("scorch", (0.10, 0.08, 0.06), 0.95), 24)
    sc_.scale = (1.0, 0.8, 1.0)
    O["puff"] = [kit.ball("puff", (0, 0, -30), 0.22, M["smoke"], 20) for _ in range(5)]
    area(sc, "keyF", (XF - 8, -11, 13), (XF, 0, 1.0), 850, 7.0)
    area(sc, "fillF", (XF + 8, -12, 4), (XF, 0, 1.0), 150, 6.0, (0.75, 0.82, 1.0))
    O["lights"]["field"] = area(sc, "flashF", (XF + 1, -5, 9), (XF, 1, 0.5), 0, 6.0, (0.82, 0.88, 1.0))

    # ================= the globe =================
    base(M, XG, 0, 6.4, 4.6, M["floor"][1])
    sky(M, XG, rng, [(-4.2, 6.5, 8.6, 1.5), (4.0, 7.2, 9.4, 1.8)])
    kit.cyl("foot", (XG, G_C.y, 0.17), 0.95, 0.24, M["shelf"], 48)
    kit.cyl("stem", (XG, G_C.y, 0.75), 0.09, 1.0, M["gold"], 16)
    kit.cyl("cradle", (XG, G_C.y + 0.05, G_C.z), G_R + 0.16, 0.1, M["gold"], 64, (math.pi / 2, 0, 0))   # reads as a ring
    globe_parts = [kit.ball("ocean", (0, 0, 0), G_R, mat("ocean", (0.22, 0.42, 0.60)), 64)]
    land = [mat("land", (0.44, 0.58, 0.30)), mat("land2", (0.62, 0.54, 0.34)), M["white"]]
    gr = random.Random(21)
    for k in range(13):
        if k < 2:
            d = V((0, 0, 1 if k == 0 else -1))
            m, s = land[2], 0.75
        else:
            d = V((gr.uniform(-1, 1), gr.uniform(-1, 1), gr.uniform(-0.75, 0.75))).normalized()
            m, s = land[k % 2], gr.uniform(0.45, 0.8)
        b = kit.ball("land", tuple(d * (G_R - 0.12)), s, m, 32)
        b.scale = (1.0, gr.uniform(0.6, 1.0), 0.32)
        b.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        globe_parts.append(b)
    O["globe"] = kit.group("globe", globe_parts, tuple(G_C))
    O["globe"].rotation_mode = "ZYX"
    spark_m = mat("spark", (1, 1, 1), 0.5, emit=(1.0, 0.92, 0.62), strength=10, clay=0)
    O["sparks"] = []
    for k in range(N_SLOT):
        objs = []
        for j in range(3):
            o = box("ray", (0, 0, 0), (0.42 - 0.1 * (j == 1), 0.04, 0.05), spark_m, 0.015)
            o.rotation_euler.y = j * math.pi / 3
            objs.append(o)
        objs.append(kit.ball("core", (0, 0, 0), 0.07, spark_m, 12))
        e = kit.group("spark", objs)
        e.scale = (0, 0, 0)
        O["sparks"].append(e)
    area(sc, "keyG", (XG - 8, -11, 13), (XG, 0, 2.5), 900, 7.0)
    area(sc, "fillG", (XG + 8, -12, 4), (XG, 0, 2.5), 170, 6.0, (0.75, 0.82, 1.0))

    # ================= the thermometer =================
    base(M, XT, 0, 6.4, 4.4, M["floor"][0])
    sky(M, XT, rng, [(-4.0, 6.5, 10.5, 1.6), (3.2, 7.0, 11.5, 1.9)])
    box("board", (XT, 0.62, 4.15), (1.55, 0.3, 8.2), M["shelf"], 0.1)
    box("tube", (XT, 0.33, 4.2), (0.5, 0.3, 7.1), M["white"], 0.2)
    kit.ball("bulb", (XT, 0.22, 0.88), 0.46, M["red"], 40)
    col = box("column", (0, 0, 0), (0.2, 0.06, 1.0), M["red"], 0.03)
    O["column"] = col
    z0, zt = 1.15, 7.35
    for k in range(7):
        z = z0 + (zt - z0) * k / 6
        box("tick", (XT + 0.34, 0.2, z), (0.2 if k % 2 == 0 else 0.13, 0.05, 0.05), M["dark"], 0.01)
    zs = z0 + (zt - z0) * 6000 / 30000
    box("sunMark", (XT - 0.52, 0.2, zs), (0.55, 0.06, 0.09), M["gold"], 0.02)
    sun_m = mat("sun", (1.0, 0.62, 0.15), emit=(1.0, 0.55, 0.12), strength=0.35)
    kit.ball("sun", (XT - 1.75, 0.25, zs), 0.6, sun_m, 48)
    for k in range(10):
        a = k * 2 * math.pi / 10
        r = box("sunRay", (XT - 1.75 + 0.86 * math.cos(a), 0.25, zs + 0.86 * math.sin(a)), (0.2, 0.12, 0.09), sun_m, 0.03)
        r.rotation_euler.y = -a
    box("sunRod", (XT - 1.75, 0.35, zs / 2), (0.06, 0.06, zs), M["dark"], 0.02)
    box("sunFoot", (XT - 1.75, 0.35, 0.08), (0.4, 0.4, 0.1), M["dark"], 0.03)
    cap = box("cap", (0, 0, 0), (0.56, 0.36, 0.24), M["trim"], 0.06)
    O["cap"] = cap
    O["sci"] = kit.person(M, rng, shirt=M["shirt"][2])
    O["bolts"]["th"] = make_bolt("th", 9.0, 5, M)
    area(sc, "keyT", (XT - 8, -12, 15), (XT, 0, 3.5), 1000, 8.0)
    area(sc, "fillT", (XT + 8, -13, 5), (XT, 0, 3.5), 180, 7.0, (0.75, 0.82, 1.0))
    O["lights"]["thermo"] = area(sc, "flashT", (XT + 1, -5, 11), (XT, 0.5, 6), 0, 6.0, (0.82, 0.88, 1.0))

    # ================= the stadium =================
    PW, PD = COLS * SP + 1.6, ROWS * SP + 1.6
    box("pbase", (XC, 0, -0.36), (PW + 9.3, PD + 9.3, 0.5), M["baseA"], 0.1)
    pitch = [mat("pitch", (0.38, 0.52, 0.29)), mat("pitch2", (0.33, 0.47, 0.25))]
    ns = 12
    for k in range(ns):
        box("stripe", (XC, -PD / 2 + PD * (k + 0.5) / ns, 0.0), (PW, PD / ns, 0.06), pitch[k % 2], 0.0)
    seat = [mat("seat", (0.74, 0.36, 0.24)), mat("seat2", (0.86, 0.80, 0.68))]
    for tier in range(3):                              # stepped stands all round
        o, h = 1.2 + tier * 1.3, 0.35 + tier * 0.45
        for sx in (-1, 1):
            box("stand", (XC + sx * (PW / 2 + o), 0, h / 2), (1.3, PD + 2 * o + 1.3, h), seat[tier % 2], 0.06)
            box("stand", (XC, sx * (PD / 2 + o), h / 2), (PW + 2 * o - 1.3, 1.3, h), seat[tier % 2], 0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = XC + sx * (PW / 2 + 4.6), sy * (PD / 2 + 4.6)
            box("mast", (px, py, 6.5), (0.5, 0.5, 13), M["trim"], 0.1)
            box("lamps", (px, py, 13.3), (2.6, 0.6, 1.4), M["glow"], 0.15).rotation_euler.z = math.atan2(-py, XC - px) + math.pi / 2
    skin_i = [0, 1, 2, 3, 4, 0, 4, 1]
    hair_i = [0, 2, 1, 4, 2, 3, 1, 4]
    figs = [figure(M["shirt"][k % 7], M["skin"][skin_i[k]], M["hair"][hair_i[k]], M["pants"][k % 3], M["eye"]) for k in range(8)]
    br = random.Random(60)
    bmeshes = [block_mesh(figs, br) for _ in range(4)]
    O["single"] = [inst("p", figs[s["var"]]) for s in SINGLE]
    O["blocks"] = [inst("blk", bmeshes[b["var"]]) for b in BLOCKS]
    O["cyou"] = kit.person(M, rng, you=True)
    O["ring"] = kit.cyl("ring", (0, 0, 0), 1.0, 0.04, M["accent_glow"], 48)
    O["podium"] = kit.cyl("podium", (YOU_XY[0], YOU_XY[1], 0.2), 0.34, 0.34, M["accent_glow"], 40)
    O["hitring"] = kit.cyl("hitring", (0, 0, 0), 1.0, 0.04, M["gold_glow"], 48)
    O["bolts"]["cr"] = make_bolt("cr", 22.0, 9, M, width=0.32)
    area(sc, "keyC", (XC - 60, -80, 110), (XC, 0, 0), 170000, 45.0)
    area(sc, "fillC", (XC + 70, -90, 40), (XC, 0, 0), 20000, 40.0, (0.75, 0.82, 1.0))
    O["lights"]["crowd"] = area(sc, "flashC", (HIT_XY[0], HIT_XY[1] - 6, 14), (HIT_XY[0], HIT_XY[1], 0), 0, 6.0, (0.82, 0.88, 1.0))

    # ================= the town and the tower =================
    base(M, XW, 0, 9.4, 6.0, M["floor"][1])
    sky(M, XW, rng, [(-3.8, 6.5, 9.6, 1.5), (4.4, 6.8, 10.2, 1.6)])
    cloud(M, (TOWER_TIP[0] - 0.2, TOWER_TIP[1] + 1.6, 10.6), 1.7, rng)
    walls = [M["white"], mat("wallB", (0.86, 0.70, 0.50)), mat("wallC", (0.62, 0.70, 0.72)), mat("wallD", (0.85, 0.55, 0.42))]
    roofs = [M["red"], mat("roofB", (0.40, 0.26, 0.20)), mat("roofC", (0.30, 0.38, 0.48))]
    for k, (hx, hy, w, d, h) in enumerate(((-3.3, 0.6, 1.6, 1.3, 1.1), (-1.6, -1.0, 1.3, 1.1, 0.9), (3.0, 0.3, 1.7, 1.3, 1.3),
                                           (2.5, -1.7, 1.2, 1.0, 0.8), (-3.5, -1.9, 1.1, 0.9, 0.75), (-1.4, 1.9, 1.3, 1.0, 1.0))):
        house(M, XW + hx, hy, w, d, h, walls[k % 4], roofs[k % 3])
        box("win", (XW + hx + w * 0.22, hy - d / 2 - 0.01, 0.03 + h * 0.6), (0.24, 0.03, 0.24), M["dark"], 0.01)
    tx, ty = TOWER_TIP[0], TOWER_TIP[1]
    z = 0.03
    for k, (w, h) in enumerate(((1.25, 1.3), (1.0, 1.25), (0.8, 1.15), (0.62, 1.0), (0.48, 0.8))):
        box("tier", (tx, ty, z + h / 2), (w, w, h), M["trim"] if k % 2 == 0 else mat(f"tw{k}", (0.70, 0.64, 0.56)), 0.05)
        for j in range(2):
            box("twin", (tx - w * 0.2 + j * w * 0.4, ty - w / 2 - 0.01, z + h * 0.55), (w * 0.18, 0.03, h * 0.35), M["dark"], 0.01)
        z += h
        box("collar", (tx, ty, z), (w + 0.1, w + 0.1, 0.1), M["red"], 0.03)
    box("mastTop", (tx, ty, z + 0.65), (0.07, 0.07, 1.3), M["dark"], 0.02)
    O["tiplight"] = kit.ball("tipLight", (tx, ty, TOWER_TIP[2]), 0.12, M["red_glow"], 16)
    O["watch"] = [kit.person(M, rng, shirt=M["shirt"][k * 3]) for k in range(2)]
    for k in range(3):
        O["bolts"][f"t{k}"] = make_bolt(f"t{k}", 3.35, 30 + k, M, width=0.12)
    area(sc, "keyW", (XW - 8, -12, 14), (XW, 0, 2.5), 950, 8.0)
    area(sc, "fillW", (XW + 8, -13, 5), (XW, 0, 2.5), 170, 7.0, (0.75, 0.82, 1.0))
    O["lights"]["tower"] = area(sc, "flashW", (XW + 1, -6, 10), (tx, ty, 4), 0, 6.0, (0.82, 0.88, 1.0))
    return sc, O


# ---------------------------------------------------------------------------------------------- posing
def _step(r, t, amp):
    """Walk hop and steps with a smooth amount (kit.pose_person only switches them on or off)."""
    if amp <= 0:
        return
    cyc = math.sin(t * 2 * math.pi * 2.6 + r["jitter"] * 20)
    r["root"].location.z += 0.06 * abs(cyc) * amp * r["root"].scale[0]
    r["parts"]["legL"].location.z = 0.15 + 0.06 * amp * max(0.0, cyc)
    r["parts"]["legR"].location.z = 0.15 + 0.06 * amp * max(0.0, -cyc)


def flash_env(t, where):
    e = 0.0
    for t0, b, _, _ in STRIKES:
        if SET_OF[b] == where and 0 <= t - t0 < 0.5:
            e += math.exp(-(t - t0) / 0.09)
    return e


def since(t, b=None, where=None):
    """Seconds since the last strike (of that bolt / in that set), or a big number."""
    best = 99.0
    for t0, bb, _, _ in STRIKES:
        if (b is None or bb == b) and (where is None or SET_OF[bb] == where) and t >= t0:
            best = min(best, t - t0)
    return best


# the walk home: from VOCÊ's spot to the door, then in
HOME = [(XF + 0.4, -1.0), (XF - 2.8, -1.0), (XF - 2.8, 0.75)]


def walk_home(u):
    legs = [math.dist(a, b) for a, b in zip(HOME, HOME[1:])]
    d = u * sum(legs)
    r = 0.4
    if abs(d - legs[0]) < r:                           # round the corner
        k = (d - (legs[0] - r)) / (2 * r)
        p0 = (HOME[1][0] + r, HOME[1][1])
        p2 = (HOME[1][0], HOME[1][1] + r)
        x = (1 - k) ** 2 * p0[0] + 2 * k * (1 - k) * HOME[1][0] + k * k * p2[0]
        y = (1 - k) ** 2 * p0[1] + 2 * k * (1 - k) * HOME[1][1] + k * k * p2[1]
        return x, y, math.atan2(k, -(1 - k))
    if d < legs[0]:
        return HOME[0][0] - d, HOME[0][1], math.pi
    e = d - legs[0]
    return HOME[1][0], HOME[1][1] + e, math.pi / 2


def which(t):
    if t < T_GLOBE:
        return "field"
    if t < T_HEAT:
        return "globe"
    if t < T_ODDS:
        return "thermo"
    if t < T_TOWER:
        return "crowd"
    if t < T_HOME:
        return "tower"
    return "home"


def cam(M, tgt, height, el, dist, focus=None, fstop=None):
    kit.aim(M, tgt, az=-90, el=el, dist=dist, lens=36.0 * dist / height, focus=focus)
    if fstop is not None:
        M["_cam"].data.dof.aperture_fstop = fstop


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    here = which(t)
    pts = {}

    # ---- lightning ----
    for name, e in O["bolts"].items():
        e.scale = (0, 0, 0)
    for t0, b, loc, rz in STRIKES:
        if 0 <= t - t0 < BOLT_ON:
            e = O["bolts"][b]
            e.location = loc
            e.rotation_euler = (0, 0, rz)
            e.scale = (1, 1, 1)
    for where, L in O["lights"].items():
        L.data.energy = {"field": 3500, "thermo": 4000, "crowd": 20000, "tower": 3200}[where] * flash_env(t, where)

    # ---- smoke puffs (the tree, the thermometer cap) ----
    pf = None
    for t0, loc in ((T_POP, (XT, 0.3, 7.85)),):
        if 0 <= t - t0 < 1.4:
            pf = (t - t0, loc)
    for k, b in enumerate(O["puff"]):
        if pf is None:
            b.scale = (0, 0, 0)
            continue
        dt, (px, py, pz) = pf
        a = k * 2 * math.pi / 5
        sp = 0.25 + 0.5 * kit.ease(dt / 0.6)
        b.location = (px + sp * math.cos(a) * 0.9, py - 0.1, pz + 0.15 + 0.55 * dt + sp * math.sin(a) * 0.5)
        s = kit.pop(dt, 0.0, 0.25) * (1 - kit.ramp(dt, 0.7, 1.35)) * (1 + 0.4 * dt)
        b.scale = (s, s, s)

    # ---- rain on the field ----
    for d, rx, ry, ph in O["rain"]:
        z = 9.0 - ((t * 9.0 + ph) % 9.5)
        d.location = (XF + rx + 0.12 * (z - 4), ry, z)
        d.scale = (1, 1, 1) if z > 0.1 else (0, 0, 0)

    # ---- the field: VOCÊ under the umbrella; at the end the walk home ----
    you = O["you"]
    hop = 0.0
    for t0 in (-0.06, 1.75, T_HOME + 0.22, 36.75):
        dt = t - t0
        if 0 <= dt < 0.6:
            hop = max(hop, 0.22 * math.sin(math.pi * dt / 0.45) if dt < 0.45 else 0.0)
    squint = since(t, where="field") < 0.7
    x, y, ang, amp, s = XF + 0.4, -1.0, -math.pi / 2 + 0.35, 0.0, 1.0
    if t < T_HOME:
        ang = -math.pi / 2 + 0.25 + 0.45 * kit.ramp(t, 0.15, 0.5) * (1 - kit.ramp(t, 2.3, 2.9))
    else:
        u = kit.ramp(t, T_WALK0, T_WALK1)
        if t >= T_WALK0:
            x, y, ang = walk_home(u)
            amp = kit.ramp(t, T_WALK0, T_WALK0 + 0.2) * (1 - kit.ramp(t, T_WALK1 - 0.15, T_WALK1))
            ang = kit.lerp(-math.pi / 2, ang, kit.ramp(t, T_WALK0 - 0.2, T_WALK0 + 0.15))
        else:
            ang = -math.pi / 2 + 0.3 * math.sin(min(t - T_HOME, 2.0) * 1.2)
        if y > HOME[1][1] + 1.35:
            s = 0.0
    kit.pose_person(you, (x, y, 0.03 + hop), (math.cos(ang), math.sin(ang)), False, t, s, squint=squint)
    _step(you, t, amp)
    you["parts"]["armR"].location = (0.25, -0.03, 0.6)
    fold = kit.ramp(t, T_FOLD, T_FOLD + 0.35)
    f = 1 - 0.85 * fold
    O["canopy"].location = (0.30, -0.05, 1.62 - 0.12 * fold)
    O["canopy"].scale = (f, f, 1 + 1.3 * fold)
    pts["you"] = (x, y, 1.6 + hop)
    pts["you_feet"] = (x, y, 0.0)
    # door and window
    door = kit.ramp(t, T_DOOR, T_DOOR + 0.4) * (1 - kit.ramp(t, T_SHUT, T_SHUT + 0.35))
    O["door"].rotation_euler.z = -1.75 * door
    lit = kit.ramp(t, T_SHUT + 0.25, T_SHUT + 0.7)
    O["window"].color = (kit.lerp(0.10, 1.0, lit), kit.lerp(0.09, 0.70, lit), kit.lerp(0.08, 0.32, lit), 1)
    pts["house"] = (XF - 2.8, 0.1, 2.75)

    # ---- the globe and its flashes ----
    O["globe"].rotation_euler = (0, 0.41, 0.35 + 0.22 * t)
    for k, e in enumerate(O["sparks"]):
        e.scale = (0, 0, 0)
    n_live = 0
    for k, (t0, p, rot) in enumerate(SPARKS):
        dt = t - t0
        if 0 <= dt < SPARK_LIFE:
            e = O["sparks"][k % N_SLOT]
            sz = kit.pop(dt, 0.0, 0.08) * (1 - kit.ramp(dt, 0.14, SPARK_LIFE))
            e.location = p
            e.rotation_euler = (0, rot, 0)
            e.scale = (sz, sz, sz)
            n_live += 1
    pts["globe"] = (G_C.x, G_C.y, G_C.z + G_R + 0.2)

    # ---- the thermometer ----
    k = 0.2 * kit.ramp(t, T_RISE0, T_SUN) + 0.8 * (max(0.0, min(1.0, (t - T_RISE1) / (T_POP - T_RISE1))) ** 1.7)
    if t < T_RISE0:
        k = 0.0
    z0, zt = 1.15, 7.35
    h = max(0.001, (zt - z0) * k + 0.02)
    O["column"].location = (XT, 0.15, z0 + h / 2 - 0.02)
    O["column"].scale = (1, 1, h)
    cap = O["cap"]
    dt = t - T_POP
    if dt < 0:
        cap.location, cap.rotation_euler = (XT, 0.33, 7.86), (0, 0, 0)
    else:
        tl = 1.62
        u = min(dt, tl)
        zc = 7.86 + 4.6 * u - 4.9 * u * u
        cap.location = (XT + 1.25 * u, 0.33 - 0.5 * u, max(zc, 0.15))
        cap.rotation_euler = (0, 2.6 * u, 0) if dt < tl else (0, 2.6 * tl, 0)
        if dt >= tl:
            cap.location = (XT + 1.25 * tl, 0.33 - 0.5 * tl, 0.15)
            cap.rotation_euler = (0, math.pi / 2, 0)
    sci = O["sci"]
    look_up = kit.ramp(t, T_RISE0, T_RISE0 + 0.5)
    sang = -math.pi / 2 + 0.75 * look_up
    sci_hop = 0.2 * math.sin(math.pi * min(max((t - T_POP) / 0.4, 0), 1))
    kit.pose_person(sci, (XT + 1.45, -1.55, 0.03 + sci_hop), (math.cos(sang), math.sin(sang)), False, t, 1.0,
                    squint=t > T_POP and t < T_POP + 1.2, tilt=(-0.18 * look_up, 0), arms_up=T_POP < t < T_POP + 1.0)
    temp = 30000 * k
    pts["sunmark"] = (XT - 1.75, 0.25, z0 + (zt - z0) * 0.2 + 0.75)
    pts["top"] = (XT, 0.3, 8.1)
    pts["col"] = (XT + 0.4, 0.15, z0 + h)

    # ---- the stadium ----
    for s_, o in zip(SINGLE, O["single"]):
        sz = kit.pop(t, s_["t"], 0.3) * s_["size"]
        if t < T_ODDS - 1:
            sz = 0.0
        o.location = (s_["x"], s_["y"], 0.06)
        o.rotation_euler = (0, 0, s_["face"] + 0.06 * math.sin(t * 1.3 + s_["x"] * 5))
        o.scale = (sz, sz, sz)
    for b, o in zip(BLOCKS, O["blocks"]):
        sz = kit.pop(t, b["t"], 0.3)
        o.location = (b["x"], b["y"], 0.06)
        o.scale = (sz, sz, sz)
    Hc = crowd_h(t)
    cy = O["cyou"]
    cang = -math.pi / 2 + 0.25 * math.sin(t * 0.9)
    look = kit.ramp(t, T_HIT + 0.2, T_HIT + 0.8)
    kit.pose_person(cy, (YOU_XY[0], YOU_XY[1], 0.37), (math.cos(cang), math.sin(cang)), False, t, 1.0,
                    squint=T_HIT <= t < T_HIT + 0.5)
    arrow = cy["parts"]["arrow"]
    sa = max(1.0, Hc / 6.5)
    arrow.scale = (sa, sa, sa)
    arrow.location.z = 1.45 + 0.2 * sa + 0.05 * sa * math.sin(t * 5.0)
    rr = 0.02 * Hc * kit.ramp(Hc, 12.0, 30.0)
    O["ring"].location = (YOU_XY[0], YOU_XY[1], 0.05)
    O["ring"].scale = (rr, rr, 1) if rr > 0.01 else (0, 0, 0)
    hr = (0.5 + 0.014 * Hc) * kit.pop(t, T_HIT + 0.05, 0.3)
    O["hitring"].location = (HIT_XY[0], HIT_XY[1], 0.05)
    O["hitring"].scale = (hr, hr, 1) if hr > 0 else (0, 0, 0)
    pts["cyou"] = (YOU_XY[0], YOU_XY[1], 1.8 + 0.2 * sa + 0.32 * sa)
    pts["hit"] = (HIT_XY[0], HIT_XY[1], 1.2)

    # ---- the tower ----
    hits = sum(1 for t0 in TOWER_T if t >= t0)
    gl = 1.0 + 2.5 * math.exp(-since(t, where="tower") / 0.15) if hits else 1.0
    O["tiplight"].scale = (gl, gl, gl)
    for k, w in enumerate(O["watch"]):
        wx, wy = (XW - 2.3, -2.25) if k == 0 else (XW + 1.9, -2.45)
        wang = math.atan2(TOWER_TIP[1] - wy, TOWER_TIP[0] - wx) * 0.35 - math.pi / 2 * 0.65
        flinch = since(t, where="tower") < 0.4
        kit.pose_person(w, (wx, wy, 0.03), (math.cos(wang), math.sin(wang)), False, t, 1.0,
                        squint=flinch, tilt=(-0.2, 0), arms_up=flinch and k == 1)
    pts["tower"] = (TOWER_TIP[0], TOWER_TIP[1], TOWER_TIP[2] + 0.4)

    # ---- camera ----
    if here == "field":
        k = kit.ramp(t, 0.0, T_GLOBE)
        tgt = V((XF + 0.85, -0.3, 1.55))
        cam(M, tgt, 6.6 - 0.5 * k, 11.0, 34.0, focus=(XF + 0.4, -1.0, 0.9), fstop=0.9)
    elif here == "globe":
        k = kit.ramp(t, T_GLOBE, T_HEAT)
        cam(M, V((XG, 0, 3.05)), 9.6 - 1.0 * k, 9.0, 40.0, focus=tuple(G_C - V((0, G_R, 0))), fstop=1.2)
    elif here == "thermo":
        k = kit.ramp(t, T_HEAT, T_ODDS)
        cam(M, V((XT - 0.1, 0, 4.25)), 15.0 - 0.6 * k, 9.0, 44.0, focus=(XT, 0.2, 4.0), fstop=1.4)
    elif here == "crowd":
        d = 30.0 * (195.0 / 30.0) ** kit.ramp(t, T_ZOOM0, T_ZOOM1)
        cam(M, V((YOU_XY[0], YOU_XY[1], kit.lerp(1.35, 0.6, kit.ramp(t, T_ZOOM0, T_ZOOM1)))), Hc, EL_C, d,
            focus=(YOU_XY[0], YOU_XY[1], 0.6), fstop=0.9)
    elif here == "tower":
        k = kit.ramp(t, T_TOWER, T_HOME)
        cam(M, V((XW + 0.5, 0, 4.6)), 15.0 - 1.4 * k, 7.0, 46.0, focus=(TOWER_TIP[0], TOWER_TIP[1], 4.0), fstop=1.4)
    else:
        k = kit.ramp(t, T_HOME + 2.6, T_WALK1)
        tgt = V((XF - 0.9, -0.2, 1.45)).lerp(V((XF - 1.9, 0.2, 1.5)), k)
        cam(M, tgt, 7.4, 12.0, 34.0, focus=(kit.lerp(XF + 0.4, XF - 2.8, k), -0.6, 0.9), fstop=0.9)

    return {"pts": pts, "scene": here, "n": crowd_count(t), "temp": int(round(temp / 100.0)) * 100,
            "hits": hits, "world": world_count(t), "sparks": n_live}


if __name__ == "__main__":
    kit.run(build, pose, N)

"""CuboLab: "E se a Lua sumisse?" (a little clay beach town at night, a cutaway sea with a tide gauge, a clay Earth).

Beats: the hook (the Moon shrinks with a pop and is gone), 1: much darker nights (the moonlight drains, only
stars, a street lamp and flashlights; someone walks into a palm tree), 2: tides about 3 times smaller (rewind
with the Moon: a big swing on the gauge; without it only the Sun's pull is left, a bit under half of the Moon's,
so the swing drops to about a third), 3: the Earth's axis (a clay globe on a rod spinning on its tilted axis: with
its Moon the tilt barely moves; without it, over millions of years, it swings much more), and the good news (it
only drifts away about 4 cm a year): the Moon pops back.
The tide level, the light and the globe's tilt are pure functions of time.
    python tools/explainer/lua.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

V = kit.Vector
bpy = kit.bpy
END = 45.5
N = int(END * FPS)

# ---- timing (keep in step with lua_overlay.py) ----
T_GONE = 1.15                              # the Moon is gone (pop)
T_DARK0, T_DARK1 = 1.2, 3.6                # the moonlight drains
T_TORCH, T_TORCH2 = 4.7, 5.3               # flashlights click on
T_WALK, T_BUMP = 4.2, 6.5                  # someone walks into the palm tree
T_REW, T_BIG = 9.6, 10.4                   # rewind: the Moon is back (tide beat), big tides
T_OFF = 15.4                               # the Moon is gone again
T_SMALL0, T_SMALL1 = 15.6, 17.2            # the swing shrinks to about a third
T_AX = 23.6                                # the globe beat
T_COUNT_A = (25.4, 29.2)                   # with the Moon: 0 -> 10 million years
T_MOFF = 29.6                              # the globe's Moon goes
T_COUNT_B = (30.4, 36.2)                   # without it: 0 -> 10 million years
T_BACK = 36.6                              # back to the beach
T_MOON = 37.9                              # the Moon pops back
T_CHEER0, T_CHEER1 = 38.6, 40.2
T_CARD = 40.5

# ---- layout (x across the screen, the camera looks along +y, z up) ----
G0 = 1.0                                   # land top
XL = -0.6                                  # the land ends here; the sand ramp runs down to x = XR
XR = 1.0
FLOOR = 0.1                                # the sea floor
MEAN, A_BIG, A_SMALL, PERIOD = 0.55, 0.30, 0.10, 4.0
MOON_C, MOON_R = V((2.0, 1.0, 4.8)), 0.72
YOU = (-1.25, -1.45)
WALKER_Y, PALM = -1.0, (-2.15, -0.9)
PIER_Y, PIER_X1 = -1.0, 2.35
GAUGE = (2.75, -1.72)
ROCK = (0.62, -1.82)
BOAT = (1.85, 0.35)
GX, GY, GZ, GR = 8.2, 0.0, 2.55, 1.15     # the globe (to the right of the model, on the desk)
ORBIT = 1.95
DESK = -0.62


def ramp_z(x):
    return G0 - (G0 - FLOOR) * min(max((x - XL) / (XR - XL), 0.0), 1.0)


def moon_scale(t):
    if t < T_GONE:                         # shrinking with a wobble, then the pop
        k = kit.smooth(t / 0.95)
        s = 1.0 - 0.62 * k + 0.05 * math.sin(t * 31)
        if t > 0.95:
            s = (0.38 + 0.14 * math.sin((t - 0.95) / 0.2 * math.pi)) * (1 - kit.smooth((t - 1.02) / 0.13))
        return max(s, 0.0)
    if t < T_REW:
        return 0.0
    if t < T_OFF:
        return kit.pop(t, T_REW, 0.4)
    if t < T_MOON:
        return 0.0
    return kit.pop(t, T_MOON, 0.45)


def moonlight(t):
    """1 = full moonlight on the model, 0 = only stars, the street lamp and flashlights."""
    if t < T_REW:
        return 1 - kit.ramp(t, T_DARK0, T_DARK1)
    if t < T_OFF:
        return kit.ramp(t, T_REW, T_REW + 0.7)
    if t < T_MOON:
        return 1 - kit.ramp(t, T_OFF + 0.1, T_OFF + 1.4)
    return kit.ramp(t, T_MOON, T_MOON + 0.9)


def tide_amp(t):
    if t < T_REW:
        return A_SMALL
    if t < T_SMALL0:
        return kit.lerp(A_SMALL, A_BIG, kit.ramp(t, T_REW, T_BIG))
    if t < T_MOON:
        return kit.lerp(A_BIG, A_SMALL, kit.ramp(t, T_SMALL0, T_SMALL1))
    return kit.lerp(A_SMALL, A_BIG, kit.ramp(t, T_MOON, T_MOON + 1.5))


def tide_phase(t):
    """Water phase: starts falling into the first big low tide just after the rewind."""
    return 2 * math.pi * (t - T_BIG) / PERIOD + 0.15


def level(t):
    return MEAN + tide_amp(t) * math.sin(tide_phase(t))


def myears(t):
    """(phase, millions of years) shown on the globe counter."""
    if t < T_MOFF:
        return "A", 10.0 * kit.smooth((t - T_COUNT_A[0]) / (T_COUNT_A[1] - T_COUNT_A[0]))
    return "B", 10.0 * kit.smooth((t - T_COUNT_B[0]) / (T_COUNT_B[1] - T_COUNT_B[0]))


def tilt_deg(t):
    """The globe's tilt (degrees, toward +x). With its Moon: a tiny wobble. Without: big slow swings."""
    calm = 23.4 + 1.2 * math.sin(2 * math.pi * (t - T_AX) / 2.6)
    k = kit.ramp(t, T_MOFF + 0.4, T_MOFF + 1.6)
    u = t - T_MOFF
    wild = 33.0 + 30.0 * math.sin(2 * math.pi * u / 3.4 - 0.6) + 4.0 * math.sin(2 * math.pi * u / 1.7 + 0.4)
    return kit.lerp(calm, wild, k)


def _wedge(name, m):
    """The sand ramp: a prism from the land (x = XL, z = G0) down to the sea floor (x = XR)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    y0, y1 = -2.14, 2.14
    pts = [(XL - 0.05, G0), (XR, FLOOR), (XL - 0.05, FLOOR)]
    vs = [[bm.verts.new((x, y, z)) for (x, z) in pts] for y in (y0, y1)]
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[1])
    for k in range(3):
        a, b = k, (k + 1) % 3
        bm.faces.new((vs[0][a], vs[0][b], vs[1][b], vs[1][a]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.04, 3
    me.materials.append(m)
    return o


def _light(sc, name, kind, en, col, loc, tgt, size=1.0, spot=None):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = en, col
    if kind == "AREA":
        d.size = size
    elif kind == "SPOT":
        d.spot_size, d.spot_blend = math.radians(spot or 40), 0.5
        d.shadow_soft_size = 0.05
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    if tgt is not None:
        o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def _torch(M, r, sc, name):
    """A flashlight in the right hand: the torch, its lens and a spot light, all on the arm."""
    arm = r["parts"]["armR"]
    body = kit.cyl(name + "Torch", (0, 0, 0), 0.05, 0.2, M["dark"], 12)
    lens = kit.cyl(name + "Lens", (0, 0, 0), 0.045, 0.02, M["glow"], 12, smooth_shade=False)
    body.parent = arm
    body.location = (0, -0.02, -0.2)
    lens.parent = arm
    lens.location = (0, -0.02, -0.31)
    d = bpy.data.lights.new(name + "Spot", "SPOT")
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 0, (1.0, 0.86, 0.62), math.radians(34), 0.45, 0.03
    lo = bpy.data.objects.new(name + "Spot", d)
    sc.collection.objects.link(lo)
    lo.parent = arm
    lo.location = (0, -0.02, -0.33)
    lo.rotation_euler = (0, 0, 0)           # a spot shines along its -Z: down the arm, away from the shoulder
    return dict(body=body, lens=lens, spot=lo)


def build():
    rng = random.Random(27)
    sc, M = kit.start("B")
    sand = mat("sand", (0.80, 0.67, 0.46))
    wet = mat("wetSand", (0.58, 0.47, 0.33))
    water_m = mat("sea", (0.13, 0.33, 0.52), 0.45)
    plank = mat("plank", (0.50, 0.33, 0.20))
    rock_m = mat("rock", (0.40, 0.38, 0.36))
    night_m = mat("nightWall", (0.06, 0.08, 0.17), 0.9, clay=0)
    star_m = mat("star", (1.0, 0.95, 0.82), emit=(1.0, 0.93, 0.78), strength=6.0, clay=0)
    moon_m = mat("moon", (0.93, 0.90, 0.80), emit=(0.95, 0.92, 0.80), strength=0.9)
    crater_m = mat("crater", (0.70, 0.68, 0.62), emit=(0.70, 0.68, 0.62), strength=0.5)
    window_m = mat("window", (1.0, 0.72, 0.36), emit=(1.0, 0.70, 0.32), strength=3.0, clay=0)

    # the model's base, the far night wall and its stars
    box("base", (0, 0, -0.33), (7.7, 4.7, 0.56), M["baseA"], 0.08)
    box("rim", (0, 0, -0.05), (7.52, 4.52, 0.1), M["baseB"], 0.04)
    box("backwall", (0, 5.4, 12), (90, 0.4, 44), night_m, 0.0)
    for k in range(95):
        x, z = rng.uniform(-9.5, 13.5), rng.uniform(1.2, 10.5)
        kit.ball("star", (x, 5.15, z), rng.uniform(0.035, 0.075), star_m, 8)
    # land, ramp, sea floor, rims
    box("land", ((-3.7 + XL) / 2, 0, G0 / 2), (3.7 + XL, 4.4, G0), sand, 0.06)
    _wedge("ramp", sand)
    box("seaFloor", ((XL + 3.7) / 2, 0, FLOOR / 2), (3.7 - XL, 4.4, FLOOR), wet, 0.02)
    box("rimR", (3.73, 0, G0 / 2 + 0.05), (0.16, 4.4, G0 + 0.1), M["baseB"], 0.05)
    box("rimB", ((XL + 3.8) / 2, 2.25, G0 / 2 + 0.05), (4.5, 0.14, G0 + 0.1), M["baseB"], 0.05)
    water = box("water", (0, 0, 0), (1, 1, 1), water_m, 0.0)
    foam = box("foam", (0, 0, 0), (0.12, 4.36, 0.035), M["white"], 0.015)
    # the tide pool rock with a starfish (only out of the water at the big low tide)
    rx, ry = ROCK
    box("rock", (rx, ry, ramp_z(rx) + 0.03), (0.42, 0.34, 0.16), rock_m, 0.07, rot=0.3)
    star_parts = []
    star_col = mat("starfish", (0.92, 0.42, 0.20))
    for k in range(5):
        a = k * 2 * math.pi / 5
        star_parts.append(box("arm", (0.06 * math.cos(a), 0.06 * math.sin(a), 0), (0.13, 0.045, 0.035), star_col,
                              0.015, rot=a))
    kit.group("starfish", star_parts, (rx, ry, ramp_z(rx) + 0.125))
    # the pier and the tide gauge
    box("pierDeck", ((XL - 0.2 + PIER_X1) / 2, PIER_Y, G0 - 0.04), (PIER_X1 - XL + 0.2, 0.55, 0.09), plank, 0.03)
    for x in (0.35, 1.15, 1.95):
        for dy in (-0.22, 0.22):
            box("pierPost", (x, PIER_Y + dy, (G0 + FLOOR) / 2), (0.09, 0.09, G0 - FLOOR), plank, 0.03)
    gx, gy = GAUGE
    stripe = [M["white"], M["red"]]
    for k in range(7):
        box("gauge", (gx, gy, FLOOR + 0.1 + 0.2 * k), (0.2, 0.12, 0.2), stripe[k % 2], 0.025)
    kit.ball("gaugeCap", (gx, gy, FLOOR + 1.45), 0.1, M["trim"], 16)
    marks = [box("mark", (gx + 0.2, gy - 0.02, MEAN + s * A_BIG), (0.3, 0.16, 0.06), M["accent"], 0.025) for s in (1, -1)]
    # the boat
    boat_m = mat("boat", (0.85, 0.60, 0.16))
    bparts = [box("hull", (0, 0, 0.06), (0.9, 0.38, 0.2), boat_m, 0.08),
              box("hullTop", (0, 0, 0.17), (0.78, 0.30, 0.04), plank, 0.015),
              box("mast", (0.0, 0, 0.6), (0.05, 0.05, 0.85), M["trim"], 0.015),
              box("sail", (0.17, 0, 0.62), (0.3, 0.03, 0.6), M["white"], 0.02)]
    boat = kit.group("boat", bparts)
    # the town: two houses with lit windows, a street lamp, a palm tree, an umbrella
    for (hx, hy, w, h, roof) in ((-3.0, 1.35, 1.0, 0.9, M["red"]), (-1.75, 1.6, 0.85, 1.15, M["shirt"][2])):
        box("house", (hx, hy, G0 + h / 2), (w, 0.8, h), M["white"], 0.06)
        box("roof", (hx, hy, G0 + h + 0.14), (w + 0.16, 0.96, 0.28), roof, 0.08)
        box("houseWin", (hx - w * 0.2, hy - 0.41, G0 + h * 0.55), (0.26, 0.03, 0.26), window_m, 0.02)
        box("houseDoor", (hx + w * 0.22, hy - 0.41, G0 + 0.28), (0.22, 0.03, 0.5), M["shelf"], 0.02)
    lx, ly = -3.1, -0.25
    kit.cyl("lampPole", (lx, ly, G0 + 0.9), 0.05, 1.8, M["dark"], 12)
    kit.ball("lampBulb", (lx, ly, G0 + 1.86), 0.13, M["glow"], 16)
    kit.cyl("lampHat", (lx, ly, G0 + 2.0), 0.18, 0.08, M["dark"], 16)
    px, py = PALM
    trunk = [box("trunk", (0, 0, 0.18 + 0.3 * k), (0.2 - 0.02 * k, 0.2 - 0.02 * k, 0.32), M["shelf"], 0.05, rot=0.25 * k)
             for k in range(5)]
    fronds = []
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        f = box("frond", (0.38 * math.cos(a), 0.38 * math.sin(a), 1.55), (0.75, 0.2, 0.06), M["leaf"], 0.03, rot=a)
        f.rotation_euler.y = -0.35
        fronds.append(f)
    palm = kit.group("palm", trunk + fronds, (px, py, G0))
    ux, uy = -0.45, 0.55
    kit.cyl("umbPole", (ux, uy, G0 + 0.55), 0.03, 1.1, M["trim"], 8)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.6, depth=0.28, location=(ux, uy, G0 + 1.15))
    umb = bpy.context.object
    umb.data.materials.append(M["shirt"][0])
    for p in umb.data.polygons:
        p.use_smooth = True
    box("towel", (-0.95, 0.2, G0 + 0.01), (0.5, 0.9, 0.02), M["shirt"][3], 0.01)
    # the Moon
    mparts = [kit.ball("moonBall", (0, 0, 0), MOON_R, moon_m, 48)]
    for (a, b, r) in ((-0.35, 0.3, 0.17), (0.25, 0.1, 0.12), (0.05, -0.35, 0.2), (0.4, -0.25, 0.09), (-0.2, -0.1, 0.08)):
        p = V((a, -1.0, b)).normalized() * (MOON_R - 0.03)
        c = kit.ball("crater", tuple(p), r, crater_m, 16)
        c.scale = (1, 1, 1)
        c.rotation_euler = p.to_track_quat("Z", "Y").to_euler()
        c.scale = (1.0, 1.0, 0.25)
        mparts.append(c)
    moon = kit.group("moon", mparts, tuple(MOON_C))
    # the people
    you = kit.person(M, rng, you=True)
    walker = kit.person(M, rng, shirt=M["shirt"][0])
    fisher = kit.person(M, rng, shirt=M["shirt"][4])
    sitter = kit.person(M, rng, shirt=M["shirt"][6])
    torches = {"you": _torch(M, you, sc, "you"), "fisher": _torch(M, fisher, sc, "fisher")}
    # ---- the globe, on a rod from a little night board, to the right of the model
    board_m = mat("board", (0.09, 0.11, 0.22), 0.9)
    box("board", (GX, 2.55, (DESK + 5.6) / 2), (5.6, 0.3, 5.6 - DESK), board_m, 0.1)
    for k in range(26):
        kit.ball("bstar", (GX + rng.uniform(-2.6, 2.6), 2.38, rng.uniform(0.0, 5.3)), rng.uniform(0.03, 0.06), star_m, 8)
    for k in range(9):                                    # "straight up", a dashed guide behind the globe
        z = GZ - 2.2 + 0.5 * k
        if abs(z - GZ) > GR - 0.05:
            box("guide", (GX, 2.38, z), (0.05, 0.03, 0.26), M["trim"], 0.01)
    kit.cyl("rod", (GX, (GY + 2.4) / 2, GZ), 0.06, 2.4 - GY, M["dark"], 12, (math.pi / 2, 0, 0))
    sea2 = mat("sea2", (0.17, 0.40, 0.58))
    land = [mat("land0", (0.36, 0.56, 0.28)), mat("land1", (0.50, 0.58, 0.28)), mat("land2", (0.78, 0.66, 0.40))]
    gball = kit.ball("globe", (0, 0, 0), GR, sea2, 64)
    gbits = []
    for ci, (lon, lat, n) in enumerate([(0.0, 0.1, 4), (1.3, 0.5, 4), (2.3, -0.3, 3), (3.4, 0.35, 5), (4.4, -0.45, 3),
                                        (5.3, 0.45, 3)]):
        for k in range(n):
            lo = lon + (rng.uniform(-0.3, 0.3) if k else 0.0)
            la = lat + (rng.uniform(-0.3, 0.3) if k else 0.0)
            p = V((math.sin(lo) * math.cos(la), -math.cos(lo) * math.cos(la), math.sin(la))) * (GR - 0.06)
            o = kit.ball("land", tuple(p), 1.0, land[(ci + (k == 2)) % 3], 20)
            o.scale = (rng.uniform(0.22, 0.32), rng.uniform(0.2, 0.3), 0.14)
            o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
            gbits.append(o)
    for sz in (1, -1):
        o = kit.ball("ice", (0, 0, sz * (GR - 0.08)), 1.0, M["white"], 24)
        o.scale = (0.45, 0.45, 0.17)
        gbits.append(o)
    for o in gbits:
        o.parent = gball
    axis = kit.cyl("axis", (0, 0, 0), 0.045, 2 * GR + 0.9, M["trim"], 12)
    tips = [kit.ball("axisTip", (0, 0, s * (GR + 0.45)), 0.08, M["accent_glow"], 12) for s in (1, -1)]
    tilt = kit.group("tilt", [gball, axis] + tips, (GX, GY, GZ))
    gmoon = kit.ball("gmoon", (0, 0, 0), 0.3, moon_m, 32)
    # ---- light
    key = M["_key"]
    key.location = (-8, -11, 14)
    key.data.size = 7.0
    key.rotation_euler = (V((0, 0, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    L = {"moon": _light(sc, "moonlight", "AREA", 0, (0.55, 0.68, 1.0), (-1, -4, 15), (0.5, 0.0, 1.0), size=6.0),
         "lamp": _light(sc, "lamp", "POINT", 60, (1.0, 0.70, 0.38), (lx, ly - 0.05, G0 + 1.7), None, size=0.15),
         "globe": _light(sc, "globeLight", "SPOT", 0, (1.0, 0.88, 0.72), (GX - 3.5, -6.5, 8.5), (GX, GY, GZ),
                         spot=34)}
    L["globe"].data.spot_blend, L["globe"].data.shadow_soft_size = 0.6, 1.2
    return sc, dict(M=M, moon=moon, moon_m=moon_m, star_m=star_m, water=water, foam=foam, marks=marks, boat=boat,
                    palm=palm, you=you, walker=walker, fisher=fisher, sitter=sitter, torches=torches, tilt=tilt,
                    gball=gball, gmoon=gmoon, lights=L)


def _pose(r, loc, heading, t, moving=False, arms_up=False, squint=False, s=1.0, tilt=(0, 0)):
    kit.pose_person(r, loc, heading, moving, t, s, squint=squint, arms_up=arms_up, tilt=tilt)
    for a in ("armL", "armR"):
        r["parts"][a].rotation_euler = (0, 0, 0)


def _arm(r, side, d_world, k=1.0):
    """Swing an arm (from hanging, k = 0) to point along d_world (k = 1). Call after _pose."""
    root = r["root"]
    inv = root.rotation_euler.to_matrix().inverted()
    d = (inv @ V(d_world)).normalized()
    d = V((0, 0, -1)).lerp(d, k).normalized()
    sx = -1 if side == "L" else 1
    a = r["parts"]["arm" + side]
    a.location = V((sx * 0.235, 0, 0.64)) + d * 0.17
    a.rotation_euler = V((0, 0, -1)).rotation_difference(d).to_euler()


def pose(sc, O, i):
    t = i / FPS
    M, L = O["M"], O["lights"]
    # ---- the Moon and the light
    ms = moon_scale(t)
    sq = 0.06 * math.sin(t * 23) * (1.0 if t < T_GONE else 0.0)
    O["moon"].scale = (ms * (1 + sq), ms * (1 + sq), ms * (1 - sq))
    O["moon"].rotation_euler.z = 0.15 * math.sin(t * 0.7)
    ml = moonlight(t)
    dark = 1 - ml
    L["moon"].data.energy = 1700 * ml
    M["_key"].data.energy = kit.lerp(450, 400, dark)
    O["star_m"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0 + 6.0 * dark
    gl = kit.ramp(t, T_AX - 0.4, T_AX + 1.0) * (1 - kit.ramp(t, T_BACK, T_BACK + 1.0))
    L["globe"].data.energy = 2600 * gl
    # ---- the sea
    lv = level(t)
    O["water"].location = ((XL + 3.65) / 2, 0, (FLOOR + lv) / 2)
    O["water"].scale = (3.65 - XL, 4.4, lv - FLOOR)
    shore = XL + (G0 - lv) / (G0 - FLOOR) * (XR - XL)
    O["foam"].location = (shore + 0.04, 0, lv + 0.004)
    bx, by = BOAT
    O["boat"].location = (bx, by, lv - 0.05 + 0.02 * math.sin(t * 2.3))
    O["boat"].rotation_euler = (0.05 * math.sin(t * 1.7), 0.04 * math.sin(t * 2.1 + 1), 0.3)
    kmark = kit.ramp(t, T_BIG + 0.6, T_BIG + 1.2) * (1 - kit.ramp(t, T_AX + 1, T_AX + 1.3))
    for mk in O["marks"]:
        mk.scale = (kmark, kmark, kmark)
    # ---- people
    hx, hy = YOU
    you = O["you"]
    cheer = kit.ramp(t, T_CHEER0, T_CHEER0 + 0.25) * (1 - kit.ramp(t, T_CHEER1 - 0.3, T_CHEER1))
    hop = 0.15 * abs(math.sin((t - T_CHEER0) * 6.5)) * cheer
    head = (0.35, -1.0) if t < 2.4 or t > T_BACK else (math.sin(t * 0.6) * 0.6, -1.0)
    _pose(you, (hx, hy, G0 + 0.03 + hop), head, t, arms_up=cheer > 0.3, squint=T_GONE < t < 2.0)
    shoulder = V((hx + 0.25, hy, G0 + 0.75))
    if t < 2.6:                                           # pointing at the Moon, then the arm drops
        dm = MOON_C - shoulder
        _arm(you, "R", (dm.x, 0.4 * dm.y, 1.4 * dm.z), 1 - kit.ramp(t, 2.0, 2.6))
    elif cheer <= 0.3:
        sweep = math.sin((t - T_TORCH) * 0.9) * 0.6
        k = kit.ramp(t, T_TORCH - 0.5, T_TORCH) * (1 - kit.ramp(t, 8.8, 9.3))
        _arm(you, "R", (0.4 + sweep, 0.9, -0.55), k)
    tk = O["torches"]["you"]
    on_you = 1.0 if T_TORCH <= t < 9.3 else 0.0
    vis_you = 1.0 if T_TORCH - 0.5 <= t else 0.0
    tk["spot"].data.energy = 45 * on_you
    for o in (tk["body"], tk["lens"]):
        o.scale = (vis_you,) * 3
    # the walker: walks into the palm tree, bounces back, dazed
    wx0, wx_hit = -3.45, PALM[0] - 0.3
    if t < T_WALK:
        wx, moving, tilt_b = wx0, False, 0.0
    elif t < T_BUMP:
        wx, moving, tilt_b = kit.lerp(wx0, wx_hit, (t - T_WALK) / (T_BUMP - T_WALK)), True, 0.0
    else:
        u = t - T_BUMP
        wx = wx_hit - 0.28 * kit.ease(u / 0.35)
        moving, tilt_b = False, 0.35 * math.exp(-u * 2.2) * math.cos(u * 9)
    _pose(O["walker"], (wx, WALKER_Y, G0 + 0.03), (1.0, -0.15), t, moving=moving, squint=t > T_BUMP,
          tilt=(0, -tilt_b))
    shake = 0.06 * math.exp(-max(0.0, t - T_BUMP) * 2.5) * math.sin((t - T_BUMP) * 18) if t > T_BUMP else 0.0
    O["palm"].rotation_euler = (shake, 0, 0)
    # the fisher on the pier
    fx = 0.95
    fhead = (0.6, -1.0) if t < T_TORCH2 or t > 9.3 else (0.3 * math.sin(t * 0.5) + 0.2, -1.0)
    _pose(O["fisher"], (fx, PIER_Y, G0 + 0.01 + hop * 0.8), fhead, t, arms_up=cheer > 0.3)
    tf = O["torches"]["fisher"]
    on_f = 1.0 if T_TORCH2 <= t < 9.3 else 0.0
    vis_f = 1.0 if T_TORCH2 - 0.5 <= t else 0.0
    if cheer <= 0.3:
        _arm(O["fisher"], "R", (0.6, -0.4, -0.75), kit.ramp(t, T_TORCH2 - 0.5, T_TORCH2) * (1 - kit.ramp(t, 8.8, 9.3)))
    tf["spot"].data.energy = 40 * on_f
    for o in (tf["body"], tf["lens"]):
        o.scale = (vis_f,) * 3
    _pose(O["sitter"], (-2.45, 0.55, G0 + 0.03 + hop * 0.7), (0.4, -1.0), t, arms_up=cheer > 0.3)
    # ---- the globe
    th = math.radians(tilt_deg(t))
    O["tilt"].rotation_euler = (0, th, 0)
    O["gball"].rotation_euler.z = 2 * math.pi * t / 2.6
    a = 2 * math.pi * (t - T_AX) / 5.0 - 1.2
    gm = kit.pop(t, T_AX - 1.0, 0.3) * (1 - kit.ramp(t, T_MOFF, T_MOFF + 0.25))
    O["gmoon"].location = (GX + ORBIT * math.cos(a), GY + ORBIT * math.sin(a), GZ + 0.5 * math.sin(a))
    O["gmoon"].scale = (gm,) * 3
    # ---- camera: hook (the Moon and you), the beach, the tide gauge, the globe, back to the beach
    k1 = kit.ramp(t, 2.9, 4.3)
    k2 = kit.ramp(t, 8.4, 9.7)
    k3 = kit.ramp(t, T_AX - 0.1, T_AX + 1.5)
    k4 = kit.ramp(t, T_BACK, T_BACK + 1.3)
    tgt, lens, el = V((0.3, 0.0, 2.6)), 122.0, 16.0
    tgt, lens, el = tgt.lerp(V((-1.55, -0.9, 1.75)), k1), kit.lerp(lens, 150.0, k1), kit.lerp(el, 22.0, k1)
    tgt, lens, el = tgt.lerp(V((1.75, -1.45, 0.65)), k2), kit.lerp(lens, 190.0, k2), kit.lerp(el, 14.0, k2)
    tgt, lens, el = tgt.lerp(V((GX, GY, GZ + 0.1)), k3), kit.lerp(lens, 125.0, k3), kit.lerp(el, 12.0, k3)
    tgt, lens, el = tgt.lerp(V((0.3, 0.0, 2.6)), k4), kit.lerp(lens, 122.0, k4), kit.lerp(el, 18.0, k4)
    focus = tgt.copy()
    if k1 > 0.5 and k2 < 0.5:
        focus = V((hx, hy, G0 + 1.0))
    kit.aim(M, tgt, az=-90, el=el, dist=40.0, lens=lens, focus=focus)
    ph, my = myears(t)
    tip = V((GX + (GR + 0.5) * math.sin(th), GY, GZ + (GR + 0.5) * math.cos(th)))
    return {"pts": {"you": (hx, hy, G0 + 1.95 + hop), "moon": tuple(MOON_C + V((-MOON_R - 0.55, 0, 0))),
                    "walker": (wx, WALKER_Y, G0 + 1.7), "gauge": (GAUGE[0], GAUGE[1], lv),
                    "gaugeTop": (GAUGE[0], GAUGE[1], FLOOR + 1.6), "star": (ROCK[0], ROCK[1], 0.5),
                    "gmoon": tuple(O["gmoon"].location + V((0, 0, 0.45))), "tip": tuple(tip),
                    "globe": (GX, GY, GZ + GR + 0.9)},
            "ml": round(ml, 3), "level": round(lv, 3), "amp": round(tide_amp(t) / A_BIG, 3),
            "phase": ph, "my": round(my, 3), "tilt": round(tilt_deg(t), 2), "moon_s": round(ms, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

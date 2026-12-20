"""CuboLab: "Como a internet atravessa o oceano?" (a clay cutaway of an ocean between two coasts on the desk).

VOCÊ, on the left coast, sends a message to a friend on the right coast. The chat bubble flies out over the sea and
stops: how does it get there? A satellite rises and is crossed out (about 99% of the internet traffic between
continents goes through cables on the sea floor, not satellites). The bubble goes into the cable station on the
coast and the camera dives to the sea floor, where a dark cable lies on the bottom and lights up. Two magnified
pieces pop up on the ledge in front: in the deep sea the cable is about as thick as a garden hose, and inside are
glass fibres. The message runs along the cable as pulses of light and pops out of the friend's phone. Then the
camera pulls back: a clay globe rises and gets wrapped in teal rings, one ring per lap of the Earth (about 40 mil
km): all the sea cables together are more than 1,4 milhão de km, about 35 laps. The counter (km of cable) is
always laps x 40.075 km, and the rings drawn on the globe match it. Sizes are not to scale (the overlay says so;
the two pieces are labelled as magnified).
    python tools/explainer/cabos.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
import bmesh  # noqa: E402  (needs bpy first)

V = kit.Vector
bpy = kit.bpy
END = 46.0
N = int(END * FPS)

# ---- timing (keep in step with cabos_overlay.py) ----
T_Q = 3.3                    # the bubble stops over the sea: the question
T_SAT = 5.6                  # the satellite rises
T_X = 7.6                    # ... and is crossed out
T_IN = 9.9                   # the bubble goes into the cable station
T_DV0, T_DV1 = 10.0, 12.4    # camera dives to the sea floor
T_GLOW = 11.6                # the cable lights up
T_SL0, T_SL1 = 14.4, 19.0    # magnified pieces (cable, hose) on the ledge
T_FIB = 17.8                 # the glass fibres light up
T_OC0, T_OC1 = 19.0, 20.6    # camera eases back to the whole ocean
T_P0, T_P1 = 20.0, 24.4      # the message runs along the cable as light
T_FR0, T_FR1 = 24.0, 25.8    # camera to the friend
T_ARR = 24.9                 # the bubble pops out of the friend's phone
T_WD0, T_WD1 = 27.0, 29.2    # camera back to the wide view
T_GL = 28.6                  # the globe rises
T_R0, T_R1 = 29.6, 36.0      # rings 11..35 wind on
T_END0, T_END1 = 38.0, 40.8  # last move: frame the coasts and the globe above the recap card
T_CARD = 41.0
LAPS, LAP_KM, LAPS_PRE = 35, 40075.0, 10

# ---- layout (x across the screen, y away from the camera, z up) ----
SURF = 4.30                  # sea surface
LAND = 4.55                  # top of the two coasts
YF = -0.80                   # the cut face (front) of the ocean and the rock
YB = 1.20                    # back of the model
COAST = 1.70                 # |x| of the coast line
XL = 3.10                    # |x| of the model's ends
YOU_P = (-2.32, -0.40, LAND + 0.06)
FRIEND_P = (2.32, -0.40, LAND + 0.06)
STATION = (2.00, 0.22)       # |x|, y of the two cable stations (behind the people)
SAT = V((0.72, 1.45, 5.62))
GLOBE = V((0.0, 1.45, 5.55))
GLOBE_R = 0.60
BUB_Y = -0.55
SLICE_Z, SLICE_R, SLICE_L = 0.29, 0.26, 0.72
SLICE_X = (-1.12, 0.16)      # cable, hose
SLICE_ROT = 0.62             # the pieces are turned so we see their length and their cut end


def floor_z(x):
    """Top of the rock (sea floor and coasts) at x."""
    a = abs(x)
    knots = [(0.0, 1.16), (0.70, 1.22), (1.10, 3.72), (1.45, 4.05), (COAST, LAND), (XL + 1, LAND)]
    for (x0, z0), (x1, z1) in zip(knots, knots[1:]):
        if a <= x1:
            z = z0 + (z1 - z0) * kit.smooth((a - x0) / (x1 - x0))
            break
    if a < 0.8:                                   # a gently rolling abyssal floor
        z += 0.05 * math.sin(x * 5.3 + 0.6) * (1 - a / 0.8)
    return z


def laps(t):
    """Laps of the Earth counted so far (km = laps x 40.075)."""
    if t < T_WD0:
        return LAPS_PRE * max(0.0, t + 1.0) / (T_WD0 + 1.0)
    if t < T_R0:
        return float(LAPS_PRE)
    return LAPS_PRE + (LAPS - LAPS_PRE) * kit.smooth((t - T_R0) / (T_R1 - T_R0))


def ring_fill(j, t):
    """0..1: how much of ring j (0-based) is drawn."""
    if j < LAPS_PRE:                               # the laps counted before the globe came: drawn as it rises
        return kit.ramp(t, T_GL + 0.35 + 0.07 * j, T_GL + 0.85 + 0.07 * j)
    return min(max(laps(t) - j, 0.0), 1.0)


# ---- geometry helpers ----
def strip(name, xs, lo, hi, y0, y1, m, bevel=0.0):
    """A slab extruded along y whose profile in x-z runs from lo(x) to hi(x)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = []
    for x in xs:
        a, b = lo(x), hi(x)
        vs.append([bm.verts.new((x, y, z)) for y, z in ((y0, a), (y0, b), (y1, b), (y1, a))])
    for p, q in zip(vs, vs[1:]):
        for k in range(4):
            bm.faces.new((p[k], q[k], q[(k + 1) % 4], p[(k + 1) % 4]))
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method, bv.angle_limit = bevel, 3, "ANGLE", math.radians(35)
    me.materials.append(m)
    return o


def frange(a, b, n):
    return [a + (b - a) * k / n for k in range(n + 1)]


def tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = r, 3, 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1.0)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    return o


def cable_path():
    """The cable: out of the left station, over the grass to the cut face, down the slope, over the floor, up again."""
    sx, sy = STATION
    out = []
    land = [V((-sx + 0.02, sy - 0.24, LAND + 0.075)), V((-sx + 0.02, -0.15, LAND + 0.075)),
            V((-COAST - 0.16, -0.62, LAND + 0.075))]
    for a, b in zip(land, land[1:]):
        for k in range(12):
            out.append(a.lerp(b, k / 12))
    x0 = -COAST - 0.16
    for x in frange(x0, -x0, 260):
        a = abs(x)
        w = kit.smooth((COAST + 0.16 - a) / 0.22)              # 0 on the grass, 1 against the cut face
        out.append(V((x, kit.lerp(-0.62, YF - 0.03, w), floor_z(x) + 0.062 + 0.013 * (1 - w))))
    right = [V((-p.x, p.y, p.z)) for p in reversed(out[:36])]
    return out + right[1:]


PATH = cable_path()
_ACC = [0.0]
for _p, _q in zip(PATH, PATH[1:]):
    _ACC.append(_ACC[-1] + (_q - _p).length)
PATH_LEN = _ACC[-1]


def along(u):
    """Point at fraction u (0..1) of the cable's length."""
    s = min(max(u, 0.0), 1.0) * PATH_LEN
    lo, hi = 0, len(_ACC) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _ACC[mid] <= s:
            lo = mid
        else:
            hi = mid
    k = (s - _ACC[lo]) / max(_ACC[hi] - _ACC[lo], 1e-9)
    return PATH[lo].lerp(PATH[hi], k)


def glide(x, e=0.12):
    """0..1 at constant speed with short eased ends."""
    x = min(max(x, 0.0), 1.0)
    v = 1.0 / (1.0 - e)
    if x < e:
        return v * x * x / (2 * e)
    if x > 1 - e:
        return 1.0 - v * (1 - x) ** 2 / (2 * e)
    return v * (x - e / 2)


# the message bubble: (time, x, z); it eases between keys
BKEYS = [(-1.0, -2.10, 5.55), (T_Q - 0.4, -0.45, 5.42), (T_SAT + 0.1, -0.45, 5.42), (T_X - 0.15, -0.12, 5.66),
         (T_X + 1.1, -0.85, 5.30), (T_IN - 0.05, -STATION[0], 5.30)]


def bubble_at(t):
    if t <= BKEYS[0][0]:
        return BKEYS[0][1], BKEYS[0][2]
    for (t0, x0, z0), (t1, x1, z1) in zip(BKEYS, BKEYS[1:]):
        if t <= t1:
            k = kit.smooth((t - t0) / (t1 - t0))
            if t0 < 0:                                  # first leg: already in flight at frame 1
                k = glide((t - t0) / (t1 - t0), 0.35)
            return kit.lerp(x0, x1, k), kit.lerp(z0, z1, k)
    return BKEYS[-1][1], BKEYS[-1][2]


def make_phone(M, scr):
    ph = box("phone", (0, 0, 0), (0.13, 0.03, 0.22), M["dark"], 0.02)
    s = box("screen", (0, -0.017, 0.0), (0.105, 0.006, 0.185), scr, 0.0)
    return kit.group("phoneG", [ph, s])


def make_bubble(M, m):
    bp = [box("bubble", (0, 0, 0), (0.56, 0.10, 0.32), m, 0.09),
          box("bubbleT", (-0.15, 0, -0.18), (0.12, 0.09, 0.12), m, 0.03)]
    bp[-1].rotation_euler.y = 0.75
    for k in range(3):
        bp.append(kit.ball("dot", ((k - 1) * 0.14, -0.06, 0.0), 0.042, M["dark"], 16))
    return kit.group("bubbleG", bp)


def make_station(M, x):
    y = STATION[1]
    P = [box("station", (x, y, LAND + 0.25), (0.44, 0.46, 0.50), M["white"], 0.06),
         box("stRoof", (x, y, LAND + 0.53), (0.50, 0.52, 0.07), M["trim"], 0.03),
         box("stStripe", (x, y - 0.235, LAND + 0.36), (0.38, 0.02, 0.07), M["accent"], 0.01),
         box("stDoor", (x, y - 0.235, LAND + 0.15), (0.13, 0.02, 0.22), M["dark"], 0.02)]
    return kit.group("stationG", P)


def make_satellite(M):
    gold = mat("foil", (0.80, 0.60, 0.22))
    grey = mat("satgrey", (0.80, 0.78, 0.74))
    panel = mat("panel", (0.20, 0.24, 0.36))
    P = [box("sbody", (0, 0, 0), (0.42, 0.36, 0.42), gold, 0.06),
         kit.cyl("sdish", (0, -0.24, -0.02), 0.20, 0.05, grey, 32, rot=(math.pi / 2, 0, 0)),
         kit.cyl("sfeed", (0, -0.30, -0.02), 0.025, 0.10, M["dark"], 10, rot=(math.pi / 2, 0, 0))]
    for sx in (-1, 1):
        P.append(box("sarm", (sx * 0.30, 0, 0), (0.20, 0.04, 0.04), grey, 0.01))
        P.append(box("spanel", (sx * 0.64, 0, 0), (0.50, 0.04, 0.28), panel, 0.015))
        for k in range(3):
            P.append(box("sline", (sx * (0.47 + 0.17 * k), -0.025, 0), (0.02, 0.01, 0.26), grey, 0.0))
    return kit.group("satG", P, SAT)


def _on_globe(lon, lat, r):
    return V((math.sin(lon) * math.cos(lat) * r, -math.cos(lon) * math.cos(lat) * r, math.sin(lat) * r))


def make_globe(M, rng):
    sea = mat("gsea", (0.17, 0.40, 0.58))
    land = [mat("gland0", (0.36, 0.56, 0.28)), mat("gland1", (0.50, 0.58, 0.28))]
    P = [kit.ball("globe", (0, 0, 0), GLOBE_R, sea, 48)]
    for k, (lon, lat) in enumerate(((-0.5, 0.35), (0.35, -0.25), (0.8, 0.5), (-1.0, -0.4), (0.1, 0.85), (-0.2, -0.8),
                                    (2.4, 0.3), (3.0, -0.3))):
        p = _on_globe(lon, lat, GLOBE_R * 0.93)
        o = kit.ball("gland", p, 1.0, land[k % 2], 16)
        o.scale = (rng.uniform(0.18, 0.25), rng.uniform(0.16, 0.22), 0.08)
        o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
        P.append(o)
    rings = []
    ga = math.pi * (3 - math.sqrt(5))
    for j in range(LAPS):
        cu = bpy.data.curves.new("ring", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = 0.013, 2, 3
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        n = 64
        sp.points.add(n)
        for k in range(n + 1):
            a = 2 * math.pi * k / n
            sp.points[k].co = (math.cos(a) * (GLOBE_R + 0.03), math.sin(a) * (GLOBE_R + 0.03), 0.0, 1.0)
        cu.materials.append(M["accent_glow"])
        o = bpy.data.objects.new("ring", cu)
        bpy.context.collection.objects.link(o)
        z = 1 - (j + 0.5) / LAPS                    # great circles whose axes spread over a half-sphere
        r = math.sqrt(1 - z * z)
        nrm = V((r * math.cos(j * ga), r * math.sin(j * ga), z))
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = nrm.to_track_quat("Z", "X")
        rings.append(o)
    g = kit.group("globeG", P + rings, GLOBE)
    return g, rings


def make_fish(name, body, belly, M, L):
    """A small clay fish facing -x: a round body, a pale belly, a diamond tail, a fin and an eye."""
    h, w = L * 0.50, L * 0.26
    o = kit.ball(name, (0, 0, 0), 1.0, body, 24)
    o.scale = (L * 0.40, w / 2, h / 2)
    bl = kit.ball(name + "Belly", (-L * 0.03, -0.006, -h * 0.14), 1.0, belly, 20)
    bl.scale = (L * 0.30, w / 2, h * 0.30)
    tail = box(name + "Tail", (L * 0.45, 0, 0), (L * 0.26, w * 0.4, L * 0.26), body, 0.03)
    tail.rotation_euler.y = math.pi / 4
    fin = box(name + "Fin", (L * 0.04, 0, h * 0.46), (L * 0.22, w * 0.3, h * 0.24), body, 0.02)
    eye = kit.ball(name + "Eye", (-L * 0.24, -w * 0.42, h * 0.10), 0.032 * L / 0.46, M["eye"], 12)
    return kit.group(name, [o, bl, tail, fin, eye])


def build():
    rng = random.Random(46)
    sc, M = kit.start("B")
    kit.slab(M, 2 * XL + 0.1, 3.4, top=M["floor"][0])
    box("backwall", (0, 4.4, 9), (70, 0.4, 30), mat("backwall", (0.50, 0.58, 0.62)), 0.0)
    O = dict(M=M)

    # ---- the cutaway: rock (coasts and sea floor), sand on the floor, water in three bands ----
    xs = frange(-XL, XL, 248)
    rock = mat("rock", (0.44, 0.27, 0.19))
    rock2 = mat("rock2", (0.34, 0.21, 0.16))
    strip("rock", xs, lambda x: 0.03, floor_z, YF, YB, rock, 0.05)
    strip("rockLow", xs, lambda x: 0.03, lambda x: min(0.62, floor_z(x) - 0.3), YF - 0.012, YB - 0.05, rock2, 0.03)
    rock3 = mat("rock3", (0.50, 0.33, 0.23))
    strip("strata", xs, lambda x: floor_z(x) - 0.62, lambda x: floor_z(x) - 0.42, YF - 0.008, YB - 0.05, rock3)
    wx = [x for x in frange(-COAST + 0.02, COAST - 0.02, 200) if floor_z(x) < SURF - 0.01]
    sand = mat("sand", (0.70, 0.58, 0.42))
    strip("sand", wx, lambda x: floor_z(x) - 0.09, lambda x: floor_z(x) + 0.012, YF - 0.012, YB - 0.05, sand)
    bands = [(3.45, SURF, (0.27, 0.52, 0.74)), (2.30, 3.45, (0.15, 0.35, 0.62)), (0.0, 2.30, (0.07, 0.19, 0.44))]
    for k, (z0, z1, col) in enumerate(bands):
        bx = [x for x in wx if floor_z(x) < z1 - 0.01]
        strip(f"water{k}", bx, lambda x, z0=z0: max(floor_z(x), z0), lambda x, z1=z1: z1, YF, YB - 0.05,
              mat(f"water{k}", col))
    foam = mat("foam", (0.80, 0.90, 0.94))
    fx = [x for x in wx if floor_z(x) < SURF - 0.03]
    box("foam", (0, YF + 0.03, SURF + 0.015), (fx[-1] - fx[0] + 0.10, 0.10, 0.05), foam, 0.02)
    for k in range(4):                                 # little clay waves on the surface
        box("wave", (-1.0 + 0.7 * k, 0.05 + 0.35 * (k % 3), SURF + 0.02), (0.30, 0.07, 0.04), foam, 0.02)
    # life on the floor: rocks and weed against the cut face, two fish in the water
    stone = mat("stone", (0.40, 0.36, 0.32))
    weed = mat("weed", (0.30, 0.44, 0.26))
    for x in (-0.62, -0.18, 0.38, 0.66):
        o = kit.ball("stone", (x, YF + 0.02, floor_z(x) + 0.02), 1.0, stone, 16)
        o.scale = (0.10 + 0.03 * (x > 0), 0.08, 0.06)
    for x, h in ((-0.48, 0.34), (-0.40, 0.24), (0.12, 0.30), (0.52, 0.38), (0.58, 0.26)):
        box("weed", (x, YF + 0.03, floor_z(x) + h / 2), (0.045, 0.04, h), weed, 0.02)
    O["fish"] = [make_fish("fishA", mat("fishA", (0.88, 0.52, 0.20)), M["white"], M, 0.46),
                 make_fish("fishB", mat("fishB", (0.62, 0.66, 0.70)), M["white"], M, 0.40)]
    grass = mat("grass", (0.42, 0.54, 0.31))
    for s in (-1, 1):
        box("grass", (s * (COAST + XL) / 2 + s * 0.02, (YF + YB) / 2, LAND + 0.015), (XL - COAST - 0.02, YB - YF, 0.05),
            grass, 0.02)
    # ---- the two cities ----
    cols = [mat("bld0", (0.86, 0.78, 0.64)), mat("bld1", (0.74, 0.56, 0.42)), mat("bld2", (0.62, 0.66, 0.70)),
            mat("bld3", (0.80, 0.66, 0.46))]
    win = mat("win", (0.28, 0.24, 0.22))
    for s in (-1, 1):
        for k, (dx, dy, w, h) in enumerate(((0.70, 0.80, 0.46, 1.10), (1.12, 0.62, 0.42, 1.55), (0.40, 0.92, 0.36, 0.72),
                                            (1.40, 0.95, 0.40, 0.85))):
            x = s * (COAST + dx)
            box("bld", (x, dy, LAND + h / 2), (w, 0.40, h), cols[(k + (s > 0)) % 4], 0.05)
            for r in range(int((h - 0.15) / 0.26)):
                for c in (-1, 1):
                    box("win", (x + c * w * 0.22, dy - 0.205, LAND + 0.24 + r * 0.26), (0.08, 0.02, 0.11), win, 0.01)
        kit.cyl("trunk", (s * 2.85, -0.30, LAND + 0.18), 0.05, 0.36, M["shelf"], 12)
        kit.ball("crown", (s * 2.85, -0.30, LAND + 0.50), 0.22, M["leaf"], 24)
    O["stations"] = [make_station(M, -STATION[0]), make_station(M, STATION[0])]

    # ---- the cable (its glow is set per frame through the object colour) ----
    O["cable"] = tube("cable", PATH, 0.045, kit.color_mat("cableM", emission=0.30))
    pulse_m = mat("pulse", (0.85, 1.0, 0.98), emit=(0.75, 1.0, 0.96), strength=6.0, clay=0)
    O["pulses"] = [[kit.ball("pulse", (0, 0, 0), 1.0, pulse_m, 16) for _ in range(3)] for _ in range(6)]

    # ---- the people ----
    scr = mat("screen", (0.70, 0.90, 1.0), emit=(0.62, 0.88, 1.0), strength=2.5, clay=0)
    O["you"] = kit.person(M, rng, you=True)
    O["friend"] = kit.person(M, rng, shirt=M["shirt"][0])
    O["friend"]["parts"]["hair"].data.materials[0] = M["hair"][1]
    O["friend"]["parts"]["head"].data.materials[0] = M["skin"][2]
    for r in (O["you"], O["friend"]):
        ph = make_phone(M, scr)
        ph.parent = r["root"]
        ph.location = (0.20, -0.33, 0.60)
        ph.rotation_euler = (0.25, 0, 0)
        r["phone"] = ph
    bub_m = mat("bubbleM", (0.96, 0.96, 0.94), emit=(0.95, 0.97, 1.0), strength=0.35)
    O["bubble"] = make_bubble(M, bub_m)
    O["bubble2"] = make_bubble(M, bub_m)

    # ---- the satellite and the globe (each on a post behind the model) ----
    O["sat"] = make_satellite(M)
    O["satpost"] = kit.cyl("satPost", (SAT.x, SAT.y, (SAT.z - 0.25) / 2), 0.045, SAT.z - 0.25, M["trim"], 12)
    O["globe"], O["rings"] = make_globe(M, rng)
    gp = GLOBE.z - GLOBE_R + 0.05
    O["globepost"] = kit.group("gpost", [kit.cyl("gPost", (0, 0, gp / 2), 0.05, gp, M["trim"], 12),
                                         kit.cyl("gCup", (0, 0, gp - 0.02), 0.20, 0.08, M["baseB"], 24)],
                               (GLOBE.x, GLOBE.y, 0.0))

    # ---- magnified pieces on the ledge in front: the sea cable and a garden hose ----
    jacket = M["accent"]
    steel = mat("steel", (0.55, 0.56, 0.58))
    core = mat("core", (0.90, 0.86, 0.76))
    O["fib_m"] = kit.color_mat("fibreM", emission=3.0, clay=False)
    rot = (math.pi / 2, 0, 0)
    L, R = SLICE_L, SLICE_R
    C = [kit.cyl("cJacket", (0, 0, 0), R, L, jacket, 48, rot=rot),
         kit.cyl("cSteel", (0, -0.012, 0), R * 0.74, L, steel, 40, rot=rot),
         kit.cyl("cCore", (0, -0.024, 0), R * 0.48, L, core, 32, rot=rot)]
    fibres = []
    for k in range(7):
        a = 2 * math.pi * k / 6 + 0.3
        p = (0, -L / 2 - 0.035, 0) if k == 6 else (math.cos(a) * 0.065, -L / 2 - 0.035, math.sin(a) * 0.065)
        fibres.append(kit.ball("fibre", p, 0.022, O["fib_m"], 16))
    O["fibres"] = fibres
    O["slice_c"] = kit.group("sliceC", C + fibres, (SLICE_X[0], -1.30, SLICE_Z))
    hose = mat("hose", (0.30, 0.56, 0.26))
    H = [kit.cyl("hOuter", (0, 0, 0), R, L, hose, 48, rot=rot),
         kit.cyl("hHole", (0, -0.004, 0), R * 0.70, L, mat("hole", (0.05, 0.06, 0.05)), 40, rot=rot)]
    O["slice_h"] = kit.group("sliceH", H, (SLICE_X[1], -1.30, SLICE_Z))

    key = M["_key"]
    key.location = (-8, -12, 15)
    key.data.energy, key.data.size = 2800, 7.0
    key.rotation_euler = (V((0, 0, 2.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 600, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (4.0, -12, 2.0)
    o.rotation_euler = (V((0, 0, 2.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, O


# ---- camera: (target, frame height); one move at a time, chained ----
WIDE = (V((0.0, 0.0, 3.35)), 10.4)
SHOTS = [((T_DV0, T_DV1), (V((-0.48, 0.0, 1.05)), 4.6)),
         ((T_OC0, T_OC1), (V((0.0, 0.0, 2.75)), 7.4)),
         ((T_FR0, T_FR1), (V((2.10, 0.0, 4.95)), 5.6)),
         ((T_WD0, T_WD1), WIDE),
         ((T_END0, T_END1), (V((0.0, 0.0, 3.90)), 9.6))]


def camera(t):
    k = kit.ramp(t, 0.0, T_SAT + 0.6)                       # a slow drift out during the hook
    tgt, hf = V((0.0, 0.0, 3.55)).lerp(WIDE[0], k), kit.lerp(10.0, WIDE[1], k)
    for (t0, t1), (tg, h) in SHOTS:
        k = kit.ramp(t, t0, t1)
        tgt, hf = tgt.lerp(tg, k), math.exp(kit.lerp(math.log(hf), math.log(h), k))
    return tgt, hf


SHOULDER = V((0.235, 0, 0.64))


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    # people: both hold a phone; the friend cheers when the message arrives
    for r, p, hd in ((O["you"], YOU_P, (0.30, -1.0)), (O["friend"], FRIEND_P, (-0.30, -1.0))):
        cheer = r is O["friend"] and T_ARR + 0.3 < t < T_ARR + 2.0
        kit.pose_person(r, p, hd, False, t, 1.0, arms_up=cheer and math.sin((t - T_ARR) * 9.0) > -0.3)
        arm = r["parts"]["armR"]
        if cheer:
            arm.rotation_euler = (0, 0, 0)
            r["phone"].location = (arm.location.x + 0.03, -0.10, arm.location.z + 0.20)
            r["phone"].rotation_euler = (0, 0, 0)
        else:
            a = 0.95
            arm.location = SHOULDER + V((0, -math.sin(a), -math.cos(a))) * 0.17
            arm.rotation_euler = (-a, 0, 0)
            r["phone"].location = (0.20, -0.33, 0.60)
            r["phone"].rotation_euler = (0.25, 0, 0)
    # the message bubble
    bx, bz = bubble_at(t)
    b = O["bubble"]
    s = kit.pop(t, -2.0, 0.3) * (1 - kit.ramp(t, T_IN - 0.45, T_IN))
    dq = max(0.0, t - T_Q + 0.4)
    s *= 1 + (0.10 * math.exp(-6 * dq) * math.sin(dq * 14) if t > T_Q - 0.4 else 0.0)
    bob = 0.05 * math.sin(t * 3.2) * kit.ramp(t, T_Q - 0.6, T_Q) * (1 - kit.ramp(t, T_X + 0.4, T_X + 1.0))
    b.location = (bx, BUB_Y, bz + bob)
    b.rotation_euler = (0, 0.06 * math.sin(t * 2.3), 0)
    b.scale = (s, s, s) if s > 0.002 else (0, 0, 0)
    b2 = O["bubble2"]
    s2 = kit.pop(t, T_ARR, 0.35)
    rise = kit.ease((t - T_ARR) / 0.6)
    b2.location = (FRIEND_P[0] - 0.55, BUB_Y, LAND + 1.05 + 0.35 * rise + 0.04 * math.sin(t * 3.0))
    b2.scale = (s2, s2, s2) if s2 > 0.002 else (0, 0, 0)
    # the stations bounce when the message goes in / comes out
    for st, tf in zip(O["stations"], (T_IN, T_P1)):
        d = max(0.0, t - tf)
        k = 1 + (0.10 * math.exp(-5 * d) * math.sin(d * 16) if t > tf else 0.0)
        st.scale = (k, k, k)
    # the satellite: rises, is crossed out, tips over and goes
    ss = kit.pop(t, T_SAT, 0.4) * (1 - kit.ramp(t, T_X + 0.5, T_X + 1.3))
    O["sat"].scale = (ss,) * 3 if ss > 0.002 else (0, 0, 0)
    O["sat"].rotation_euler = (0.06 * math.sin(t * 1.4), -0.9 * kit.ramp(t, T_X + 0.3, T_X + 1.3) + 0.05 * math.sin(t * 1.1), 0)
    ps = kit.ramp(t, T_SAT - 0.1, T_SAT + 0.3) * (1 - kit.ramp(t, T_X + 0.6, T_X + 1.3))
    O["satpost"].scale = (1, 1, ps) if ps > 0.002 else (0, 0, 0)
    O["satpost"].location.z = (SAT.z - 0.25) / 2 * ps
    # the cable: dark, then it lights up teal
    g = kit.ramp(t, T_GLOW, T_GLOW + 0.6)
    g = g * (1 + 0.35 * math.exp(-3 * max(0.0, t - T_GLOW - 0.6)))
    c = V((0.045, 0.05, 0.055)).lerp(V((0.05, 0.62, 0.58)), min(g, 1.35))
    O["cable"].color = (c.x, c.y, c.z, 1.0)
    # pulses of light: the message (T_P0..T_P1), then a steady stream
    for k, trail in enumerate(O["pulses"]):
        for j, ball in enumerate(trail):
            if t < T_P1 + 1.0:
                u = glide((t - T_P0 - 0.16 * k - 0.035 * j) / (T_P1 - T_P0))
                on, env = 0.0 < u < 1.0, 1.0
            else:
                ph = (t - T_P1 - 1.0) * 0.20 - k / 6.0 - 0.006 * j
                on = ph >= 0
                u = ph % 1.0
                env = math.sin(math.pi * u) ** 0.5
            r = (0.075 - 0.018 * j) * (1.0 if k == 0 else 0.8) * env
            if not on or r <= 0.005:
                ball.scale = (0, 0, 0)
                continue
            p = along(u)
            ball.location = (p.x, p.y - 0.03, p.z)
            ball.scale = (r, r, r)
    # two fish cruise across the deep water (they fade in and out at the ends of their run)
    for k, f in enumerate(O["fish"]):
        u = (t * (0.045 + 0.015 * k) + 0.5 * k) % 1.0
        x = kit.lerp(-0.62, 0.62, u) * (1 if k == 0 else -1)
        z = (1.72 if k == 0 else 2.18) + 0.05 * math.sin(t * 1.3 + k)
        sc_ = min(1.0, u / 0.08, (1 - u) / 0.08)
        f.location = (x, YF - 0.07, z)
        f.scale = (-sc_ if k == 0 else sc_, sc_, sc_) if sc_ > 0.01 else (0, 0, 0)
        f.rotation_euler.y = 0.05 * math.sin(t * 2.0 + k)
    # magnified pieces
    for gname, d in (("slice_c", 0.0), ("slice_h", 0.25)):
        k = kit.pop(t, T_SL0 + d, 0.4) * (1 - kit.ramp(t, T_SL1 - 0.4, T_SL1 + 0.1))
        O[gname].scale = (k, k, k) if k > 0.002 else (0, 0, 0)
        O[gname].rotation_euler = (0, 0, SLICE_ROT + 0.08 * math.sin(t * 0.9 + d * 4))
    fb = kit.ramp(t, T_FIB, T_FIB + 0.5)
    fc = V((0.30, 0.34, 0.34)).lerp(V((0.70, 1.0, 0.96)) * 1.4, fb)
    fc = fc * (1 + 0.15 * fb * math.sin(t * 7.0))
    for f in O["fibres"]:
        f.color = (fc.x, fc.y, fc.z, 1.0)
    # the globe: rises on its post, turns, rings wind on one per lap
    gs = kit.pop(t, T_GL, 0.45)
    O["globe"].scale = (gs, gs, gs) if gs > 0.002 else (0, 0, 0)
    O["globe"].rotation_euler.z = 0.18 * (t - T_GL)
    pp = kit.ramp(t, T_GL - 0.2, T_GL + 0.2)
    O["globepost"].scale = (1, 1, pp) if pp > 0.002 else (0, 0, 0)
    for j, ring in enumerate(O["rings"]):
        f = ring_fill(j, t)
        if f <= 0.002:
            ring.scale = (0, 0, 0)
            continue
        ring.scale = (1, 1, 1)
        ring.data.bevel_factor_end = f
    tgt, hf = camera(t)
    dist = 40.0
    kit.aim(M, tgt, az=-90, el=12, dist=dist, lens=36.0 * dist / hf, focus=(tgt.x, YF, tgt.z))
    lead = along(glide((t - T_P0) / (T_P1 - T_P0)))
    sx, sy = STATION
    pts = {"you": (YOU_P[0], YF, LAND - 0.12), "friend": (FRIEND_P[0], YF, LAND - 0.12),
           "bubble": (bx, BUB_Y, bz + 0.26), "sat": (SAT.x, SAT.y, SAT.z), "satTop": (SAT.x, SAT.y, SAT.z + 0.45),
           "cable": (-0.30, YF, floor_z(-0.30) + 0.10), "lead": (lead.x, lead.y, lead.z + 0.12),
           "sliceC": (SLICE_X[0], -1.30, SLICE_Z + SLICE_R + 0.05), "sliceH": (SLICE_X[1], -1.30, SLICE_Z + SLICE_R + 0.05),
           "globe": (GLOBE.x, GLOBE.y, GLOBE.z + GLOBE_R + 0.10), "station": (-sx, sy, LAND + 0.62),
           "stationR": (sx, sy, LAND + 0.62), "bubble2": (FRIEND_P[0] - 0.55, BUB_Y, LAND + 1.70),
           "ledge": (0.0, -1.30, -0.05)}
    return {"pts": pts, "laps": round(laps(t), 4), "hf": round(hf, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

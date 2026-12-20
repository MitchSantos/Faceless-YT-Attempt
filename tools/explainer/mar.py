"""CuboLab: "Por que o mar é salgado?" (one clay landscape on the desk: a mountain, a river, the sea, a beach).

Facts shown: rain is slightly acidic and slowly dissolves minerals from rocks; rivers carry them to the sea; the sun
evaporates the water but the salt stays, and over millions of years it built up. Seawater has about 35 g of salt
per litre (about 3,5%), about 2 tablespoons. River water also carries salts, just far too little to taste.
The thread: VOCÊ tastes the sea, pours 1 litre of it into a tray in the sun, and goes to see where the salt comes
from (rain on the mountain, white specks of mineral carried by the river into the sea, only water rising from the
sea). When the tray has dried, the salt left in it is what the litre held: about 35 g, about 2 tablespoons.
The sea is a matte blue slab cut at the front plane: the specks that reach the sea settle on that plane, so the
salt that stays is visible. Everything is a pure function of the frame index.
    python tools/explainer/mar.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 45.0
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- timing (keep in step with mar_overlay.py) ----
T_POUR0, T_POUR1 = 3.4, 5.4               # VOCÊ pours the litre into the tray
T_DRY0, T_DRY1 = 5.8, 34.4                # the tray dries: 1.000 ml -> 0
T_UP0, T_UP1 = 6.0, 8.4                   # VOCÊ walks to the mountain, the camera rises with them
T_RAIN0, T_RAIN1 = 8.0, 14.2              # first rain
T_DN0, T_DN1 = 14.6, 18.8                 # down the river (VOCÊ walks back home beside it)
T_SEA0, T_SEA1 = 19.2, 21.0               # camera to the sea and the sun
T_EV0, T_EV1 = 21.0, 31.6                 # evaporation from the sea
T_WIDE0, T_WIDE1 = 26.6, 28.4             # wide: the cycle again and again
T_RAIN2, T_RAIN3 = 27.0, 31.0             # second rain (many specks)
T_TR0, T_TR1 = 31.4, 33.0                 # camera to the tray
T_SP = 36.6                               # the two spoons pop in
T_ANS, T_CARD = 38.4, 40.0

# ---- layout ----
LAND = 0.48                               # walking surface
SEA = 0.33                                # sea surface
X0, X1, Y0, Y1 = -1.9, 1.9, -1.9, 2.9     # the model
SEA_X0, SEA_Y1 = 0.15, 0.6                # the sea: x in [SEA_X0, X1], y in [Y0, SEA_Y1]
MC, MR, MH = (-0.55, 2.05), 1.45, 2.45    # the mountain (cone): centre, radius, height
SRC = (-0.35, 0.50)                       # the river's source at the foot of the mountain
RIVER = [SRC, (-0.58, 0.20), (-0.42, -0.12), (-0.10, -0.28), (0.12, -0.31)]
CLOUD = (-0.55, 2.0, 3.40)
SUN = (1.30, 1.30, 2.95)
HOME = (-0.30, -1.05)                     # VOCÊ's spot on the beach
WAY = (-1.30, -0.62)
T_HOME0, T_HOME1 = 15.6, 19.4             # VOCÊ walks back home
TRAY_SPOT = (-0.62, -1.02)                 # where VOCÊ pours and looks at the tray
FOOT = (-1.20, 0.30)                      # VOCÊ's spot by the mountain
TABLE = (-1.05, -1.45)
TRAY = (-1.18, -1.42)
TRAY_FLOOR = LAND + 0.47
SALT = (0.96, 0.95, 0.90)


def smoothstep(x):
    return kit.smooth(x)


def cone_z(x, y):
    """Height of the mountain surface (0 outside the cone)."""
    r = math.hypot(x - MC[0], y - MC[1])
    return LAND + MH * max(0.0, 1 - r / MR)


def polyline(pts, u):
    """Point at fraction u of the arc length of a polyline of 3-d points."""
    seg = [(a - b).length for a, b in zip(pts[1:], pts)]
    tot = sum(seg)
    s = min(max(u, 0.0), 1.0) * tot
    for a, b, L in zip(pts, pts[1:], seg):
        if s <= L or L == 0:
            return a.lerp(b, s / L if L else 0.0)
        s -= L
    return pts[-1].copy()


# ---- the tray: litres left (eased at both ends) ----
def water_ml(t):
    if t < T_POUR0 + 0.4:
        return 0.0
    if t < T_POUR1:
        return 1000.0 * kit.ramp(t, T_POUR0 + 0.4, T_POUR1)
    x = min(max((t - T_DRY0) / (T_DRY1 - T_DRY0), 0.0), 1.0)
    return 1000.0 * (1 - (0.15 * x * x + 0.85 * smoothstep(x)))


CRYST_ML = 97.0                            # below this the salt comes out as crystals (35 g / about 360 g per litre)


def salt_g(t):
    if t < T_POUR1:
        return 0.0
    return 35.0 * min(max(1 - water_ml(t) / CRYST_ML, 0.0), 1.0)


T_CRYST = next(i / FPS for i in range(N) if i / FPS > T_POUR1 and water_ml(i / FPS) < CRYST_ML)


def _river_path():
    """The river's centre line, rounded (Catmull-Rom), ending in a short drop to the sea."""
    pts = [V((x, y, 0)) for x, y in RIVER]
    pts = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for a, b, c, d in zip(pts, pts[1:], pts[2:], pts[3:]):
        for k in range(8):
            u = k / 8
            out.append(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    out.append(pts[-2])
    out = [V((p.x, p.y, LAND + 0.012)) for p in out]
    out.append(V((SEA_X0 + 0.10, RIVER[-1][1] - 0.01, SEA + 0.006)))
    return out


RIVER_PATH = _river_path()


# ---- the specks of mineral: mountain slope -> foot -> river -> sea surface -> a spot on the sea's cut plane ----
def _specks():
    rng = random.Random(52)
    out = []
    slots = []
    for j in range(66):                    # spots on the sea's front plane, spread out
        for _ in range(200):
            x, z = rng.uniform(SEA_X0 + 0.14, X1 - 0.12), rng.uniform(0.08, SEA - 0.06)
            if all(math.hypot(x - a, (z - b) * 1.6) > 0.10 for a, b in slots):
                break
        slots.append((x, z))
    n1, n2 = 10, 56
    for k in range(n1 + n2):
        w1 = k < n1
        a = math.radians(rng.uniform(-55, 55))
        r = rng.uniform(0.30, 0.78) * MR
        px, py = MC[0] + r * math.sin(a), MC[1] - r * math.cos(a)
        P = V((px, py, cone_z(px, py) + 0.04))
        F = V((MC[0] + MR * 0.98 * math.sin(a), MC[1] - MR * 0.98 * math.cos(a), LAND + 0.05))
        q = (k % 5) - 2
        S = V((SRC[0] + 0.05 * q, SRC[1] + 0.03 * ((k * 3) % 4), LAND + 0.05))
        if w1:
            ts = 9.0 + 3.4 * k / (n1 - 1) + rng.uniform(-0.1, 0.1)
            d_slope = 1.6
            t_riv = T_DN0 + 0.15 + 0.34 * k
            d_riv, d_surf, d_sink = 3.0, 1.1, 0.8
        else:
            j = k - n1
            ts = T_RAIN2 + 0.4 + 3.2 * j / (n2 - 1) + rng.uniform(-0.05, 0.05)
            d_slope = 0.8
            t_riv = ts + d_slope
            d_riv, d_surf, d_sink = 1.3, 0.55, 0.45
        sx, sz = slots[k]
        riv = [S] + [V((p.x, p.y, p.z + 0.04)) for p in RIVER_PATH[1:]]
        fz = SEA + 0.025
        out.append(dict(P=P, F=F, S=S, riv=riv, A=V((sx, Y0 + 0.06, fz)), B=V((sx, Y0 - 0.012, sz)),
                        ts=ts, d_slope=d_slope, t_riv=t_riv, d_riv=d_riv, d_surf=d_surf, d_sink=d_sink, w1=w1))
    return out


SPECKS = _specks()


def speck_state(s, t):
    """(position, scale) of a speck at time t."""
    if t < s["ts"]:
        return None, 0.0
    sc = kit.pop(t, s["ts"], 0.3)
    t1 = s["ts"] + s["d_slope"]
    if t < t1:
        return polyline([s["P"], s["F"], s["S"]], smoothstep((t - s["ts"]) / s["d_slope"])), sc
    if t < s["t_riv"]:
        return s["S"].copy(), sc
    t2 = s["t_riv"] + s["d_riv"]
    if t < t2:
        u = (t - s["t_riv"]) / s["d_riv"]
        u = 0.5 * u + 0.5 * smoothstep(u)
        return polyline(s["riv"], u), sc
    mouth = s["riv"][-1]
    t3 = t2 + s["d_surf"]
    if t < t3:
        return polyline([mouth, V((mouth.x + 0.12, mouth.y - 0.1, SEA + 0.025)), s["A"]], smoothstep((t - t2) / s["d_surf"])), sc
    t4 = t3 + s["d_sink"]
    k = smoothstep((t - t3) / s["d_sink"])
    return s["A"].lerp(s["B"], k), 1.0


def speck_arrived(t):
    """How many specks have settled in the sea."""
    return sum(1 for s in SPECKS if t >= s["t_riv"] + s["d_riv"] + s["d_surf"] + s["d_sink"])


# ---- rain: drops falling from the cloud onto the front of the mountain ----
NDROP = 34


def rain_level(t):
    return (kit.ramp(t, T_RAIN0, T_RAIN0 + 0.6) * (1 - kit.ramp(t, T_RAIN1 - 0.6, T_RAIN1))
            + kit.ramp(t, T_RAIN2, T_RAIN2 + 0.5) * (1 - kit.ramp(t, T_RAIN3 - 0.5, T_RAIN3)))


def drop_state(k, t):
    per = 0.62
    ph = (k * 0.618034) % 1.0
    c = math.floor(t / per + ph)
    u = t / per + ph - c
    r = random.Random(k * 7919 + c * 104729)
    on = r.random()
    a = math.radians(r.uniform(-75, 75))
    rr = r.uniform(0.15, 0.95) * MR
    x, y = MC[0] + rr * math.sin(a), MC[1] - rr * math.cos(a)
    zg = cone_z(x, y)
    z0 = CLOUD[2] - 0.25
    # level checked at the start of this drop's cycle so a drop never pops out mid-fall
    lv = rain_level((c - ph) * per)
    if on > lv:
        return None
    z = kit.lerp(z0, zg, u)
    return V((x, y, z))


# ---- the spit-out sea water in the hook: little drops flying from VOCÊ's mouth ----
SPIT = 7
_sr = random.Random(3)
SPIT_V = [(_sr.uniform(-0.55, 0.55), _sr.uniform(-1.1, -0.6), _sr.uniform(0.5, 1.2), _sr.uniform(-0.45, 0.05))
          for _ in range(SPIT)]


# ---- steam: wavy columns of little clay beads rising from the sea (and a few small puffs from the tray) ----
NCOL, NBEAD, NTW = 6, 7, 4
STEAM_XY = [(0.45, -1.35), (1.05, -0.95), (1.62, -1.45), (0.70, -0.20), (1.40, -0.05), (1.10, -1.70)]


def wisp_level(t):
    return kit.ramp(t, T_EV0, T_EV0 + 0.8) * (1 - kit.ramp(t, T_EV1 - 0.8, T_EV1))


def bead_state(c, b, t):
    lv = wisp_level(t)
    if lv < 0.02:
        return None, 0.0
    ph = c * 0.37
    v = (t * 0.42 + b / NBEAD + ph) % 1.0
    x0, y0 = STEAM_XY[c]
    p = V((x0 - 0.18 * v + 0.07 * math.sin(2 * math.pi * 1.4 * v + 3 * ph), y0, SEA + 0.10 + 1.7 * v))
    return p, 0.042 * math.sin(math.pi * v) ** 0.6 * lv


def tray_wisp(k, t):
    per = 2.0
    ph = k / NTW
    u = (t / per + ph) % 1.0
    lv = kit.ramp(t, T_DRY0, T_DRY0 + 1.0) * (1 - kit.ramp(t, T_UP0 + 0.4, T_UP0 + 1.2)) \
        + kit.ramp(t, T_TR0 - 0.4, T_TR0 + 0.4) * (1 - kit.ramp(t, T_DRY1 - 1.6, T_DRY1 - 0.4))
    dx = (-0.12, 0.05, -0.04, 0.12)[k]
    p = V((TRAY[0] + dx, TRAY[1] + 0.02 * k, TRAY_FLOOR + 0.06 + 0.55 * u))
    return p, 0.05 * math.sin(math.pi * u) ** 0.7 * lv


# ---------------- helpers ----------------
def blob(name, loc, radii, m, seg=24):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def cone(name, loc, r1, r2, h, m, verts=40):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = min(0.06, r1 * 0.3, h * 0.3), 3, "ANGLE"
    o.data.materials.append(m)
    return o


def span_box(name, x0, x1, y0, y1, z0, z1, m, bevel=None):
    return box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, bevel)


def ribbon(name, path, w, m):
    """A flat strip along a path of 3-d points (top face only, it lies on the ground)."""
    me = bpy.data.meshes.new(name)
    verts, faces = [], []
    for k, p in enumerate(path):
        a = path[max(k - 1, 0)]
        b = path[min(k + 1, len(path) - 1)]
        d = V((b.x - a.x, b.y - a.y, 0)).normalized()
        n = V((-d.y, d.x, 0)) * (w / 2)
        verts += [tuple(p + n), tuple(p - n)]
        if k:
            j = 2 * k
            faces.append((j - 2, j - 1, j + 1, j))
    me.from_pydata(verts, [], faces)
    me.update()
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def tree(M, x, y, s=1.0):
    trunk = mat("trunk", (0.40, 0.27, 0.17)) if "trunk" not in bpy.data.materials else bpy.data.materials["trunk"]
    kit.cyl("trunk", (x, y, LAND + 0.12 * s), 0.05 * s, 0.24 * s, trunk, 12)
    blob("crown", (x, y, LAND + 0.42 * s), (0.22 * s, 0.22 * s, 0.26 * s), M["leaf"], 20)
    blob("crown", (x + 0.06 * s, y - 0.03, LAND + 0.62 * s), (0.15 * s, 0.15 * s, 0.17 * s), M["leaf"], 16)


# ---------------- build ----------------
def build():
    rng = random.Random(52)
    sc, M = kit.start("B")
    W, D, cy = X1 - X0, Y1 - Y0, (Y0 + Y1) / 2
    box("base", (0, cy, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, cy, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    box("backwall", (0, 7.5, 9), (70, 0.4, 26), mat("backwall", (0.40, 0.31, 0.27)), 0.0)

    earth = mat("earth", (0.50, 0.35, 0.23))
    grass = mat("grass", (0.47, 0.55, 0.33))
    sand = mat("sand", (0.86, 0.74, 0.52))
    water = mat("water", (0.15, 0.40, 0.60))
    river_m = mat("river", (0.24, 0.52, 0.70))
    foam = mat("foam", (0.62, 0.80, 0.88))
    rock = mat("rock", (0.45, 0.38, 0.32))
    rock2 = mat("rock2", (0.38, 0.32, 0.27))
    snow = mat("snow", (0.93, 0.93, 0.91))
    span_box("land", X0, SEA_X0, Y0, Y1, -0.01, LAND - 0.03, earth, 0.03)
    span_box("land", SEA_X0, X1, SEA_Y1, Y1, -0.01, LAND - 0.03, earth, 0.03)
    span_box("sand", X0 + 0.01, SEA_X0 - 0.01, Y0 + 0.01, -0.55, LAND - 0.05, LAND, sand, 0.02)
    span_box("grass", X0 + 0.01, SEA_X0 - 0.01, -0.57, Y1 - 0.01, LAND - 0.05, LAND, grass, 0.02)
    span_box("grass", SEA_X0 + 0.01, X1 - 0.01, SEA_Y1 + 0.01, Y1 - 0.01, LAND - 0.05, LAND, grass, 0.02)
    span_box("seabed", SEA_X0, X1, Y0, SEA_Y1, -0.01, 0.05, sand, 0.02)
    span_box("sea", SEA_X0 + 0.005, X1 - 0.005, Y0 + 0.005, SEA_Y1 - 0.005, 0.04, SEA, water, 0.02)
    O = {"M": M}
    O["waves"] = [box("wave", (0, 0, 0), (0.34, 0.05, 0.025), foam, 0.012) for _ in range(6)]
    # the river: strips with round joints
    ribbon("river", RIVER_PATH, 0.20, river_m)
    blob("pool", (SRC[0], SRC[1] + 0.03, LAND + 0.005), (0.22, 0.16, 0.016), river_m, 24)
    # the mountain and a shoulder, a few rocks
    cone("mount", (MC[0], MC[1], LAND + MH / 2 - 0.02), MR, 0.10, MH, rock)
    cone("snowcap", (MC[0], MC[1], LAND + MH * 0.86), MR * 0.205, 0.08, MH * 0.30, snow)
    cone("mount2", (0.55, 2.35, LAND + 0.75), 0.95, 0.12, 1.55, rock2)
    for x, y, s in ((-1.45, 1.35, 0.16), (0.25, 1.05, 0.12), (-1.0, 0.75, 0.10), (0.75, 1.30, 0.14)):
        blob("boulder", (x, y, LAND + s * 0.5), (s * 1.3, s, s), rock2, 16)
    for x, y, s in ((-1.62, -0.25, 0.9), (-1.55, 0.95, 1.0), (1.55, 0.95, 0.85), (1.1, 2.35, 0.8), (-1.65, 2.5, 0.9),
                    (0.15, 2.65, 0.7)):
        tree(M, x, y, s)
    # cloud and sun
    cl = mat("cloud", (0.86, 0.87, 0.88))
    O["cloud"] = kit.group("cloud", [blob("cl", (dx, dy, dz), (r, r * 0.8, r * 0.75), cl, 24) for dx, dy, dz, r in
                                     ((0, 0, 0, 0.42), (-0.42, 0.05, -0.06, 0.34), (0.42, 0.0, -0.05, 0.36), (-0.2, -0.05, 0.18, 0.30),
                                      (0.22, 0.02, 0.16, 0.32), (-0.75, 0.05, -0.12, 0.24), (0.72, 0.05, -0.12, 0.25))], CLOUD)
    sun_m = mat("sun", (0.98, 0.72, 0.26), emit=(1.0, 0.62, 0.18), strength=0.6)
    ray_m = mat("ray", (0.96, 0.66, 0.24))
    parts = [kit.cyl("sunDisc", (0, 0, 0), 0.34, 0.12, sun_m, 40, (math.pi / 2, 0, 0))]
    for k in range(10):
        a = 2 * math.pi * k / 10
        r = box("ray", (0.50 * math.cos(a), 0.02, 0.50 * math.sin(a)), (0.16, 0.06, 0.06), ray_m, 0.025)
        r.rotation_euler = (0, -a, 0)
        parts.append(r)
    O["sun"] = kit.group("sun", parts, SUN)
    box("sunPole", (SUN[0], SUN[1] + 0.12, (LAND + SUN[2]) / 2 - 0.15), (0.05, 0.05, SUN[2] - LAND - 0.3), M["shelf"], 0.02)

    # the table, the tray, the water in it and the salt crystals
    wood = M["shelf"]
    tx, ty = TABLE
    box("tableTop", (tx, ty, LAND + 0.40), (0.92, 0.52, 0.05), wood, 0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("tableLeg", (tx + sx * 0.39, ty + sy * 0.19, LAND + 0.19), (0.05, 0.05, 0.38), wood, 0.015)
    trm = mat("tray", (0.70, 0.42, 0.30))
    box("trayBase", (TRAY[0], TRAY[1], LAND + 0.445), (0.48, 0.34, 0.04), trm, 0.015)
    for dx, dy, w, d in ((0, -0.16, 0.48, 0.03), (0, 0.16, 0.48, 0.03), (-0.225, 0, 0.03, 0.34), (0.225, 0, 0.03, 0.34)):
        box("trayRim", (TRAY[0] + dx, TRAY[1] + dy, TRAY_FLOOR + 0.03), (w, d, 0.07), trm, 0.012)
    O["trayWater"] = box("trayWater", (TRAY[0], TRAY[1], TRAY_FLOOR), (0.42, 0.29, 1.0), water, 0.0)
    salt_m = mat("salt", SALT)
    r2 = random.Random(5)
    O["cryst"] = []
    for k in range(26):
        x = TRAY[0] + r2.uniform(-0.17, 0.17)
        y = TRAY[1] + r2.uniform(-0.11, 0.11)
        s = r2.uniform(0.035, 0.06)
        o = box("cryst", (x, y, TRAY_FLOOR + s * 0.35), (s, s, s * 0.7), salt_m, 0.008)
        o.rotation_euler.z = r2.uniform(0, 1.5)
        O["cryst"].append((o, r2.uniform(0, 1)))
    # two tablespoons heaped with salt (pop in at the answer)
    spoon_m = mat("spoon", (0.74, 0.72, 0.68), 0.6)
    O["spoons"] = []
    for k, x in enumerate((-0.84, -0.67)):
        bowl = blob("spoonBowl", (0, 0, 0.0), (0.075, 0.10, 0.026), spoon_m, 20)
        hand = box("spoonHandle", (0, 0.19, 0.014), (0.035, 0.20, 0.018), spoon_m, 0.006)
        heap = blob("spoonSalt", (0, 0, 0.026), (0.064, 0.085, 0.045), salt_m, 20)
        g = kit.group("spoon", [bowl, hand, heap], (x, ty - 0.05, LAND + 0.445))
        g.rotation_euler.z = 0.10 * (1 - 2 * k)
        O["spoons"].append(g)

    # the specks, the rain drops, the steam
    O["specks"] = [kit.ball("speck", (0, 0, 0), 0.05, salt_m, 12) for _ in SPECKS]
    drop_m = mat("drop", (0.45, 0.68, 0.86))
    O["drops"] = [blob("drop", (0, 0, 0), (0.028, 0.028, 0.075), drop_m, 10) for _ in range(NDROP)]
    steam = mat("steam", (0.86, 0.90, 0.92))
    O["wisps"] = [[blob("bead", (0, 0, 0), (1, 1, 1), steam, 12) for _ in range(NBEAD)] for _ in range(NCOL)]
    O["twisps"] = [blob("twisp", (0, 0, 0), (1, 1, 1), steam, 12) for _ in range(NTW)]

    # VOCÊ: a jug in the right hand, a tongue for the taste, little "eca" puffs
    you = kit.person(M, rng, you=True)
    jug_m = mat("jug", (0.80, 0.76, 0.66))
    jb = kit.cyl("jug", (0, 0, 0), 0.085, 0.24, jug_m, 24)
    jw = kit.cyl("jugWater", (0, 0, 0.118), 0.068, 0.01, water, 20)
    jh = box("jugHandle", (0.10, 0, 0.0), (0.03, 0.04, 0.16), jug_m, 0.01)
    jug = kit.group("jugG", [jb, jw, jh])
    jug.parent = you["parts"]["armR"]
    jug.location = (0.02, -0.10, -0.20)
    you["jug"] = jug
    you["jugWater"] = jw
    tongue = box("tongue", (0, -0.222, 0.725), (0.085, 0.03, 0.075), mat("tongue", (0.86, 0.40, 0.44)), 0.014)
    tongue.parent = you["root"]
    tongue.rotation_euler.x = -0.35
    gape = box("gape", (0, -0.203, 0.758), (0.14, 0.02, 0.05), M["eye"], 0.008)
    gape.parent = you["root"]
    you["tongue"] = (tongue, gape)
    mouth = box("mouth", (0, -0.205, 0.765), (0.13, 0.02, 0.035), M["eye"], 0.008)
    mouth.parent = you["root"]
    you["mouth"] = mouth
    O["you"] = you
    O["puffs"] = [blob("spit", (0, 0, 0), (1, 1, 1), drop_m, 12) for _ in range(SPIT)]
    O["stream"] = kit.cyl("stream", (0, 0, 0), 0.025, 1.0, water, 12, smooth_shade=False)

    key = M["_key"]
    key.location = (-9, -13, 16)
    key.data.energy, key.data.size = 3300, 8.0
    key.rotation_euler = (V((0.0, 0.5, 1.0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 800, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (6.0, -12, 2.0)
    o.rotation_euler = (V((0.0, 0.5, 1.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, O


# ---------------- VOCÊ's path ----------------
def you_pos(t):
    """(x, y, heading, moving) for VOCÊ."""
    hx, hy = HOME
    if t < T_UP0:
        k = kit.ramp(t, T_POUR0 - 0.4, T_POUR0 + 0.2)
        x, y = kit.lerp(hx, TRAY_SPOT[0], k), kit.lerp(hy, TRAY_SPOT[1], k)
        ang = kit.lerp(-90.0, -150.0, k)
        ang = kit.lerp(ang, -110.0, kit.ramp(t, T_POUR1 + 0.1, T_POUR1 + 0.5))
        return x, y, ang, False
    if t < T_HOME0:
        k = kit.ramp(t, T_UP0, T_UP1 - 0.3)
        sx, sy = TRAY_SPOT
        x, y = kit.lerp(sx, FOOT[0], k), kit.lerp(sy, FOOT[1], k)
        mv = T_UP0 < t < T_UP1 - 0.3
        # walking: face the way; at the mountain: face the camera, a little towards the slope
        walk = math.degrees(math.atan2(FOOT[1] - sy, FOOT[0] - sx))
        ang = walk if mv else kit.lerp(walk, -60.0, kit.ramp(t, T_UP1 - 0.4, T_UP1 + 0.3))
        if not mv and t > T_UP1:
            ang = -60.0
        return x, y, ang, mv
    # home along the left edge, away from the river (so VOCÊ never hides it)
    path = [V((FOOT[0], FOOT[1], 0)), V((WAY[0], WAY[1], 0)), V((hx, hy, 0))]
    k = kit.ramp(t, T_HOME0, T_HOME1)
    q = polyline(path, k)
    x, y = q.x, q.y
    mv = T_HOME0 < t < T_HOME1
    q2 = polyline(path, min(k + 0.04, 1.0))
    walk = math.degrees(math.atan2(q2.y - q.y, q2.x - q.x)) if (q2 - q).length > 1e-4 else -90.0
    if mv:
        return x, y, walk, mv
    ang = kit.lerp(-60.0 if t < T_HOME0 else walk, -90.0, kit.ramp(t, T_HOME1 - 0.1, T_HOME1 + 0.5))
    ang = kit.lerp(ang, -45.0, kit.ramp(t, T_EV0, T_EV0 + 0.8) * (1 - kit.ramp(t, T_TR0 - 0.6, T_TR0)))
    # over to the tray to look, then to the camera for the answer
    k = kit.ramp(t, T_TR0 - 0.2, T_TR0 + 1.0)
    if k > 0:
        x, y = kit.lerp(hx, TRAY_SPOT[0], k), kit.lerp(hy, TRAY_SPOT[1], k)
        mv = T_TR0 - 0.2 < t < T_TR0 + 1.0
        ang = kit.lerp(ang, 180.0 if ang > 0 else -180.0, kit.ramp(t, T_TR0 - 0.6, T_TR0))
        ang = kit.lerp(ang, -140.0, kit.ramp(t, T_TR0 + 0.8, T_TR0 + 1.4))
        ang = kit.lerp(ang, -95.0, kit.ramp(t, T_ANS - 0.4, T_ANS + 0.2))
    return x, y, ang, mv


def _headings():
    """VOCÊ's heading per frame: the raw headings unwrapped and smoothed, so every turn is eased."""
    raw = [you_pos(i / FPS)[2] for i in range(N)]
    un = [raw[0]]
    for a in raw[1:]:
        d = (a - un[-1] + 180.0) % 360.0 - 180.0
        un.append(un[-1] + d)
    out = []
    for i in range(N):
        w = [un[min(max(j, 0), N - 1)] for j in range(i - 7, i + 8)]
        out.append(sum(w) / len(w))
    return out


HEAD = _headings()


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    P = you["parts"]

    # ---- VOCÊ ----
    x, y, _, mv = you_pos(t)
    ang = HEAD[min(i, N - 1)]
    hop = 0.0
    for t0, hh in ((T_ANS, 0.14), (T_ANS + 0.5, 0.10)):
        if t0 <= t <= t0 + 0.45:
            hop += hh * math.sin(math.pi * (t - t0) / 0.45)
    yuck = 1 - kit.ramp(t, 2.6, 3.2)                       # the taste face
    shudder = 6.0 * math.sin(t * 34) * yuck * (1 - kit.ramp(t, 1.4, 2.6))
    h = math.radians(ang + shudder)
    kit.pose_person(you, (x, y, LAND + hop), heading=(math.cos(h), math.sin(h)), moving=mv, t=t,
                    squint=yuck > 0.5)
    for o in you["tongue"]:
        o.scale = (yuck, yuck, yuck) if yuck > 0.02 else (0, 0, 0)
    smile = kit.ramp(t, T_CRYST + 1.2, T_CRYST + 1.6)
    you["mouth"].scale = (smile, smile, smile) if smile > 0.02 else (0, 0, 0)
    # right arm: jug held a little forward; raised to pour
    pour = kit.ramp(t, T_POUR0 + 0.1, T_POUR0 + 0.6) * (1 - kit.ramp(t, T_POUR1 - 0.2, T_POUR1 + 0.3))
    taste = yuck * 0.55
    th = -0.35 - 0.95 * pour - taste
    sh = V((0.235, 0, 0.64))
    P["armR"].rotation_euler = (th, 0, 0)
    P["armR"].location = sh + V((0, 0.17 * math.sin(th), -0.17 * math.cos(th)))
    swing = 0.35 * math.sin(t * 2 * math.pi * 2.6 + you["jitter"] * 20) if mv else 0.0
    P["armL"].rotation_euler = (swing, 0, 0)
    tilt = 1.35 * pour
    you["jug"].rotation_euler = (-th - tilt, 0, 0)
    ml = water_ml(t)
    jug_full = 1.0 if t < T_POUR0 + 0.4 else (1 - min(ml / 1000.0, 1.0))
    you["jugWater"].scale = (1, 1, 1) if jug_full > 0.05 else (0, 0, 0)
    close = (1 - kit.ramp(t, T_UP0, T_UP1)) + kit.ramp(t, T_TR0, T_TR1)
    a_s = kit.lerp(0.75, 0.5, min(close, 1.0))
    P["arrow"].scale = (a_s, a_s, a_s)

    # the spat-out drops (in the hook only)
    bpy.context.view_layer.update()
    mouth_w = you["root"].matrix_world @ V((0, -0.26, 0.74))
    for k, pf in enumerate(O["puffs"]):
        vx, vy, vz, t0 = SPIT_V[k]
        u = t - t0
        if k >= 4:
            u = t - (t0 + 0.75)
        if 0 <= u < 0.75 and t < 2.0:
            p = mouth_w + V((vx * u, vy * u, vz * u - 2.6 * u * u))
            s = 0.05 * (1 - kit.ramp(u, 0.55, 0.75))
            pf.location, pf.scale = p, (s, s, s * 1.2)
        else:
            pf.scale = (0, 0, 0)

    # the pour stream: jug lip -> tray water
    st = O["stream"]
    flow = kit.ramp(t, T_POUR0 + 0.45, T_POUR0 + 0.6) * (1 - kit.ramp(t, T_POUR1 - 0.35, T_POUR1 - 0.2))
    if flow > 0.02:
        lip = you["jug"].matrix_world @ V((0, -0.08, 0.13))
        tgt = V((TRAY[0] + 0.08, TRAY[1] + 0.02, TRAY_FLOOR + 0.03))
        dv = tgt - lip
        st.location = (lip + tgt) / 2
        st.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
        st.scale = (flow, flow, dv.length)
    else:
        st.scale = (0, 0, 0)

    # ---- the tray ----
    lvl = ml / 1000.0
    tw = O["trayWater"]
    hgt = 0.055 * lvl
    if hgt < 0.002:
        tw.scale = (0, 0, 0)
    else:
        tw.scale = (1, 1, hgt)
        tw.location = (TRAY[0], TRAY[1], TRAY_FLOOR + hgt / 2 - 0.004)
    sg = salt_g(t) / 35.0
    for o, r in O["cryst"]:
        k = kit.ramp(sg, r * 0.7, r * 0.7 + 0.3)
        o.scale = (k, k, k) if k > 0.01 else (0, 0, 0)
    for k, g in enumerate(O["spoons"]):
        s = kit.pop(t, T_SP + 0.3 * k, 0.35)
        g.scale = (s, s, s) if s > 0.01 else (0, 0, 0)
    for k, o in enumerate(O["twisps"]):
        p, s = tray_wisp(k, t)
        if s < 0.004:
            o.scale = (0, 0, 0)
        else:
            o.location, o.scale = p, (s, s, s * 0.85)

    # ---- the sea, the rain, the specks, the steam ----
    for k, w in enumerate(O["waves"]):
        wx = SEA_X0 + 0.35 + (k % 3) * 0.55 + 0.06 * math.sin(t * 0.9 + k)
        wy = Y0 + 0.45 + (k // 3) * 1.0 + 0.15 * (k % 2)
        w.location = (wx, wy, SEA + 0.008 + 0.008 * math.sin(t * 2.2 + k * 1.7))
    for k, o in enumerate(O["drops"]):
        p = drop_state(k, t)
        if p is None:
            o.scale = (0, 0, 0)
        else:
            o.location, o.scale = p, (0.028, 0.028, 0.075)
    for s, o in zip(SPECKS, O["specks"]):
        p, k = speck_state(s, t)
        if p is None or k < 0.01:
            o.scale = (0, 0, 0)
        else:
            o.location, o.scale = p, (k, k, k)
    for c, col in enumerate(O["wisps"]):
        for b, o in enumerate(col):
            p, s = bead_state(c, b, t)
            if p is None or s < 0.004:
                o.scale = (0, 0, 0)
            else:
                o.location, o.scale = p, (s, s, s)
    # the cloud drifts a little; the sun turns slowly and glows a bit more while it dries the sea
    O["cloud"].location = (CLOUD[0] + 0.06 * math.sin(t * 0.5), CLOUD[1], CLOUD[2] + 0.03 * math.sin(t * 0.8))
    O["sun"].rotation_euler = (0, 0.15 * t, 0)

    # ---- camera: hook close on VOCÊ, up to the mountain, down the river, the sea, wide, the tray, the end ----
    tg, fh, el, az = V((-0.02, -0.98, LAND + 0.92)), 2.8, 13.0, -125.0
    fh -= 0.12 * kit.ramp(t, 0, T_POUR0)
    k = kit.ramp(t, T_POUR0 - 0.3, T_POUR0 + 0.7)
    tg, fh, az = tg.lerp(V((-0.78, -1.22, LAND + 0.70)), k), kit.lerp(fh, 3.1, k), kit.lerp(az, -100.0, k)
    k = kit.ramp(t, T_UP0, T_UP1)
    tg, fh, el, az = tg.lerp(V((-0.55, 1.05, 1.85)), k), kit.lerp(fh, 6.2, k), kit.lerp(el, 24.0, k), kit.lerp(az, -90.0, k)
    k = kit.ramp(t, T_DN0, T_DN1)
    tg, fh, el = tg.lerp(V((-0.30, -0.35, 0.95)), k), kit.lerp(fh, 4.3, k), kit.lerp(el, 40.0, k)
    k = kit.ramp(t, T_SEA0, T_SEA1)
    tg, fh, el = tg.lerp(V((0.48, -0.30, 1.42)), k), kit.lerp(fh, 5.3, k), kit.lerp(el, 26.0, k)
    k = kit.ramp(t, T_WIDE0, T_WIDE1)
    tg, fh, el = tg.lerp(V((0.0, 0.55, 1.60)), k), kit.lerp(fh, 6.9, k), kit.lerp(el, 28.0, k)
    k = kit.ramp(t, T_TR0, T_TR1)
    tg, fh, el, az = tg.lerp(V((-0.88, -1.30, LAND + 0.52)), k), kit.lerp(fh, 2.9, k), kit.lerp(el, 27.0, k), kit.lerp(az, -100.0, k)
    k = kit.ramp(t, T_SP - 0.8, T_SP + 0.6)
    tg, fh = tg.lerp(V((-0.82, -1.28, LAND + 0.56)), k), kit.lerp(fh, 3.1, k)
    k = kit.ramp(t, T_CARD - 0.4, T_CARD + 1.4)
    tg, fh = tg.lerp(V((-0.62, -1.25, LAND + 0.30)), k), kit.lerp(fh, 3.7, k)
    # focus: VOCÊ / the mountain / the sea / the tray
    f_you = V((x, y, LAND + 0.8))
    f_m = V((MC[0], MC[1] - 0.9, 1.6))
    f_sea = V((0.8, -0.6, 0.6))
    f_wide = V((0.0, 0.0, 1.0))
    f_tray = V((TRAY[0] + 0.25, TRAY[1] + 0.05, TRAY_FLOOR + 0.1))
    foc = f_you.lerp(f_m, kit.ramp(t, T_UP0, T_UP1))
    foc = foc.lerp(f_sea, kit.ramp(t, T_DN0, T_DN1))
    foc = foc.lerp(f_wide, kit.ramp(t, T_WIDE0, T_WIDE1))
    foc = foc.lerp(f_tray, kit.ramp(t, T_TR0, T_TR1))
    wide = kit.ramp(t, T_UP0, T_UP1) * (1 - kit.ramp(t, T_TR0, T_TR1))
    kit.aim(M, tg, az=az, el=el, dist=40.0, lens=36.0 * 40.0 / fh, focus=foc)
    M["_cam"].data.dof.aperture_fstop = kit.lerp(1.8, 3.2, wide)

    bpy.context.view_layer.update()
    rw = you["root"].matrix_world
    sp_on = [s for s in SPECKS if s["w1"]]
    sp0 = speck_state(sp_on[3], t)[0] if t > sp_on[3]["ts"] else None
    sp_r = speck_state(sp_on[6], t)[0] if t > sp_on[6]["t_riv"] else None
    return {"pts": {"you": tuple(rw @ V((0, 0, 1.25))), "jug": tuple(you["jug"].matrix_world @ V((0, 0, 0.18))),
                    "tray": (TRAY[0], TRAY[1], TRAY_FLOOR + 0.12), "cloud": (CLOUD[0] + 0.9, CLOUD[1] - 0.3, CLOUD[2] - 0.15),
                    "slope": tuple(sp0) if sp0 else (MC[0], MC[1] - 0.9, 1.4),
                    "river": tuple(sp_r) if sp_r else RIVER[2] + (LAND,),
                    "riverMid": (RIVER[2][0], RIVER[2][1], LAND + 0.05),
                    "seaFront": (1.25, -1.4, SEA), "steam": (0.95, -0.95, SEA + 1.05), "sun": SUN,
                    "spoons": (-0.75, TABLE[1] - 0.05, LAND + 0.55)},
            "ml": round(ml, 2), "g": round(salt_g(t), 3), "arrived": speck_arrived(t)}


if __name__ == "__main__":
    kit.run(build, pose, N)

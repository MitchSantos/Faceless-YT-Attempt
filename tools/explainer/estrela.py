"""CuboLab: "De carro até a estrela mais perto?" (a three-lane clay race board on the desk: Earth on the left,
the nearest star on the right).

Facts shown: the nearest star after the Sun, Proxima Centauri, is 4.2 light-years away, about 40 trillion km.
By car at 100 km/h without ever stopping: about 45 million years (40e12 / 100 / 8,766 h per year = 45.6 million).
Light takes 4.2 years. The fastest probe heading out of the Solar System (about 61,000 km/h, not named) would
take about 75 thousand years (40e12 / 61,000 / 8,766 = 74,800). Scale: the dinosaurs died out about 66 million
years ago. Distances and sizes are not to scale; time runs faster and faster (the overlay says so).
On each lane the racer's position is honest: the fraction of its own trip done (the car's first 100 years are
0.0002 % of the way, so it does not visibly move; the light and the probe each get their own clock).
    python tools/explainer/estrela.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.0
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- timing (keep in step with estrela_overlay.py) ----
T_PUSH0, T_PUSH1 = 7.4, 9.0          # push in on the car
T_GO, T_C1 = 8.0, 13.4               # the car sets off; 100 years later it has not moved
T_WHITE = 12.9                       # VOCÊ's hair goes white
T_OUT0, T_OUT1 = 14.4, 16.0          # pull back to the whole board
T_L0, T_L1 = 16.8, 19.6              # the light's run: 4.2 years
T_P0, T_P1 = 21.6, 27.6              # the probe's run: 75,000 years
T_TR0, T_TR1 = 28.9, 30.5            # the camera picks up the car
T_C2, T_C3 = 30.2, 39.4              # the car's run, time faster and faster: 100 years -> 45 million
T_END0, T_END1 = 39.5, 40.9          # last move: frame the car and the star above the recap card
T_CARD = 41.0
CAR_Y1, LIGHT_Y, PROBE_Y, CAR_Y = 100.0, 4.2, 75000.0, 45.0e6

# ---- layout (x across the screen, y away from the camera, z up) ----
XS, XF = -1.2, 2.0                   # start and finish lines (every lane)
CAR_S = 1.1                          # the car (and VOCÊ in it) is built at 1.0 and shown 10% bigger
CAR_LEN = 1.30 * CAR_S
CAR_LANE_Y = -1.30
PROBE_LANE = (-0.10, 1.15)           # (y, shelf top z)
LIGHT_LANE = (0.85, 2.20)
EARTH = (XS - 0.65, 1.22, 2.20 + 0.62)
STAR = (XF + 0.42, 1.22, 3.30)
STAR_S = 1.2
SHOULDER = V((0.235, 0.0, 0.64))


def glide(x, e=0.08):
    """0..1 at constant speed with short eased ends."""
    x = min(max(x, 0.0), 1.0)
    v = 1.0 / (1.0 - e)
    if x < e:
        return v * x * x / (2 * e)
    if x > 1 - e:
        return 1.0 - v * (1 - x) ** 2 / (2 * e)
    return v * (x - e / 2)


def car_years(t):
    """The car's clock (years on the road)."""
    if t < T_GO:
        return 0.0
    if t < T_C2:
        return CAR_Y1 * min(1.0, (t - T_GO) / (T_C1 - T_GO)) ** 3
    u = min(1.0, (t - T_C2) / (T_C3 - T_C2))
    # faster and faster at first (100 years -> millions), then a steady, honest crawl to the star
    return CAR_Y1 + (CAR_Y - CAR_Y1) * glide(u, 0.16)


def car_front(t):
    return XS + (XF - XS) * car_years(t) / CAR_Y


def light_u(t):
    return glide((t - T_L0) / (T_L1 - T_L0))


def probe_u(t):
    return glide((t - T_P0) / (T_P1 - T_P0), 0.10)


def wheel_turn(t):
    """Wheel angle: the engine is running from the start, the wheels turn from T_GO (smooth start)."""
    if t < T_GO:
        return 0.0
    a = 0.6
    s = t - T_GO
    d = s * s / (2 * a) if s < a else s - a / 2
    return -9.0 * d


def _star(m, r_out=0.62, r_in=0.27, th=0.22):
    vs, fs = [], []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        vs.append((r * math.cos(a), 0.0, r * math.sin(a)))
    vs += [(0, -th, 0), (0, th, 0)]
    for k in range(10):
        fs.append((k, (k + 1) % 10, 10))
        fs.append(((k + 1) % 10, k, 11))
    me = bpy.data.meshes.new("star")
    me.from_pydata(vs, [], fs)
    me.update()
    o = bpy.data.objects.new("star", me)
    bpy.context.collection.objects.link(o)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.03, 3
    me.materials.append(m)
    return o


def _on_globe(lon, lat, r):
    return V((math.sin(lon) * math.cos(lat) * r, -math.cos(lon) * math.cos(lat) * r, math.sin(lat) * r))


def make_car(M, rng):
    """An open clay roadster, front at +x, origin on the ground at its centre. VOCÊ sits in it."""
    body, cream, dark = M["accent"], M["white"], M["dark"]
    L = CAR_LEN
    P = [box("chassis", (0, 0, 0.25), (L, 0.74, 0.26), body, 0.09),
         box("hood", (0.40, 0, 0.42), (0.46, 0.70, 0.14), body, 0.06),
         box("deck", (-0.50, 0, 0.42), (0.30, 0.70, 0.14), body, 0.06),
         box("bumperF", (L / 2 + 0.02, 0, 0.20), (0.06, 0.70, 0.10), cream, 0.03),
         box("bumperR", (-L / 2 - 0.02, 0, 0.20), (0.06, 0.70, 0.10), cream, 0.03),
         box("dash", (0.14, 0, 0.50), (0.10, 0.64, 0.10), dark, 0.03),
         box("seatB", (-0.33, 0, 0.52), (0.08, 0.56, 0.30), cream, 0.03),
         kit.cyl("steer", (0.07, 0.02, 0.62), 0.085, 0.025, dark, 20, rot=(0, math.pi / 2 - 0.6, 0))]
    for sy in (-1, 1):
        P.append(box("door", (-0.08, sy * 0.335, 0.42), (0.56, 0.07, 0.14), body, 0.03))
        P.append(box("headL", (L / 2 + 0.005, sy * 0.22, 0.31), (0.03, 0.12, 0.08), M["glow"], 0.012))
        P.append(box("tailL", (-L / 2 - 0.005, sy * 0.24, 0.32), (0.03, 0.10, 0.06), M["red"], 0.01))
    P.append(kit.cyl("pipe", (-L / 2 - 0.06, 0.20, 0.13), 0.04, 0.14, dark, 12, rot=(0, math.pi / 2, 0)))
    wheels = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts = [kit.cyl("tyre", (0, 0, 0), 0.165, 0.12, dark, 32, rot=(math.pi / 2, 0, 0)),
                     kit.cyl("hub", (0, 0.065 * sy, 0), 0.075, 0.02, cream, 20, rot=(math.pi / 2, 0, 0)),
                     box("spoke", (0, 0.07 * sy, 0.0), (0.24, 0.02, 0.04), cream, 0.01)]
            wheels.append(kit.group("wheel", parts, (sx * 0.44, sy * 0.36, 0.165)))
    you = kit.person(M, rng, you=True)
    you["size"] = 1.0
    white = box("hairW", (0, 0.02, 1.06), (0.47, 0.44, 0.115), M["white"], 0.04)
    white.parent = you["root"]
    you["white"] = white
    puff_m = mat("puff", (0.86, 0.83, 0.78))
    puffs = [kit.ball("puff", (0, 0, 0), 1.0, puff_m, 16) for _ in range(4)]
    root = kit.group("car", P + wheels + [you["root"]] + puffs)
    return dict(root=root, wheels=wheels, you=you, puffs=puffs)


def make_probe(M):
    """A small clay space probe: a body, a big dish facing home (-x), a boom and two panels."""
    grey = mat("probe", (0.80, 0.78, 0.74))
    gold = mat("foil", (0.80, 0.60, 0.22))
    P = [box("pbody", (0, 0, 0), (0.26, 0.24, 0.22), gold, 0.04),
         kit.cyl("dish", (-0.18, 0, 0.0), 0.24, 0.06, grey, 32, rot=(0, math.pi / 2, 0)),
         kit.cyl("feed", (-0.25, 0, 0.0), 0.025, 0.10, M["dark"], 10, rot=(0, math.pi / 2, 0)),
         box("boom", (0.30, 0, 0.0), (0.40, 0.03, 0.03), grey, 0.01),
         kit.ball("tip", (0.50, 0, 0.0), 0.04, M["dark"], 12)]
    for sy in (-1, 1):
        P.append(box("panel", (0.02, sy * 0.25, 0.0), (0.16, 0.26, 0.02), mat("panel", (0.20, 0.24, 0.36)), 0.008))
    return kit.group("probe", P)


def build():
    rng = random.Random(40)
    sc, M = kit.start("B")
    kit.slab(M, 7.4, 4.2, top=M["floor"][0])
    box("backwall", (0, 4.4, 9), (70, 0.4, 30), mat("backwall", (0.13, 0.16, 0.25)), 0.0)
    dot_m = mat("skydot", (0.85, 0.80, 0.66))
    for k in range(34):
        r = rng.uniform(0.03, 0.07)
        kit.ball("skydot", (rng.uniform(-6, 6), 4.18, rng.uniform(3.2, 9.0)), r, dot_m, 10)
    O = dict(M=M)

    # ---- the board: the car's road on the slab, two shelves behind it for the probe and the light ----
    road = mat("road", (0.25, 0.23, 0.23))
    lane = mat("lane", (0.30, 0.36, 0.47))
    x0, x1 = -3.55, 3.45
    box("road", ((x0 + x1) / 2, CAR_LANE_Y, 0.045), (x1 - x0, 1.05, 0.04), road, 0.015)
    for k in range(9):
        box("dash", (x0 + 0.45 + k * 0.80, CAR_LANE_Y, 0.068), (0.38, 0.05, 0.01), M["white"], 0.004)
    shelf1, shelf2 = mat("shelf1", (0.58, 0.40, 0.28)), mat("shelf2", (0.66, 0.50, 0.36))
    box("shelf1", ((x0 + x1) / 2, -0.05, PROBE_LANE[1] / 2), (x1 - x0, 1.0, PROBE_LANE[1]), shelf1, 0.05)
    box("shelf2", ((x0 + x1) / 2, 0.95, LIGHT_LANE[1] / 2), (x1 - x0, 1.0, LIGHT_LANE[1]), shelf2, 0.05)
    for (yy, zz) in ((-0.55, PROBE_LANE[1]), (0.45, LIGHT_LANE[1])):       # a cream lip on each step
        box("lip", ((x0 + x1) / 2, yy - 0.01, zz - 0.05), (x1 - x0 + 0.04, 0.08, 0.12), M["trim"], 0.03)
    for (ly, lz) in (PROBE_LANE, LIGHT_LANE):
        box("lane", ((x0 + x1) / 2, ly, lz + 0.02), (x1 - x0 - 0.1, 0.46, 0.04), lane, 0.015)
    # start and finish lines on every lane
    for (ly, lz, w) in ((CAR_LANE_Y, 0.07, 1.0), (PROBE_LANE[0], PROBE_LANE[1] + 0.045, 0.44),
                        (LIGHT_LANE[0], LIGHT_LANE[1] + 0.045, 0.44)):
        box("startL", (XS, ly, lz), (0.06, w, 0.012), M["white"], 0.004)
        n = int(round(w / 0.11))
        for i in range(n):
            for j in range(2):
                box("chk", (XF + 0.055 + j * 0.11, ly - w / 2 + (i + 0.5) * w / n, lz),
                    (0.11, w / n, 0.012), M["white"] if (i + j) % 2 else M["dark"], 0.0)

    # ---- the Earth (start) and the star (finish), on the top shelf ----
    sea = mat("sea", (0.17, 0.40, 0.58))
    land = [mat("land0", (0.36, 0.56, 0.28)), mat("land1", (0.50, 0.58, 0.28))]
    ep = [kit.ball("earth", (0, 0, 0), 0.50, sea, 48)]
    for k, (lon, lat) in enumerate(((-0.4, 0.35), (0.3, -0.2), (0.7, 0.45), (-0.9, -0.35), (0.1, 0.8), (-0.2, -0.75))):
        p = _on_globe(lon, lat, 0.46)
        o = kit.ball("land", p, 1.0, land[k % 2], 16)
        o.scale = (rng.uniform(0.15, 0.22), rng.uniform(0.14, 0.2), 0.07)
        o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
        ep.append(o)
    O["earth"] = kit.group("earthG", ep, EARTH)
    kit.cyl("earthCup", (EARTH[0], EARTH[1], LIGHT_LANE[1] + 0.08), 0.32, 0.12, M["baseB"], 32)
    kit.cyl("earthPost", (EARTH[0], EARTH[1], LIGHT_LANE[1] + 0.03), 0.10, 0.10, M["baseA"], 16)
    star_m = mat("starclay", (0.95, 0.66, 0.14), emit=(1.0, 0.62, 0.12), strength=0.45)
    O["star"] = kit.group("starG", [_star(star_m)], STAR)
    post_h = STAR[2] - 0.45 * STAR_S - LIGHT_LANE[1]
    kit.cyl("starPost", (STAR[0], STAR[1] + 0.05, LIGHT_LANE[1] + post_h / 2), 0.06, post_h, M["trim"], 12)
    kit.cyl("starFoot", (STAR[0], STAR[1] + 0.05, LIGHT_LANE[1] + 0.07), 0.26, 0.10, M["baseB"], 24)
    d = bpy.data.lights.new("starLight", "POINT")
    d.energy, d.color, d.shadow_soft_size = 60, (1.0, 0.72, 0.35), 0.4
    o = bpy.data.objects.new("starLight", d)
    sc.collection.objects.link(o)
    o.location = (STAR[0], STAR[1] - 0.9, STAR[2])

    # ---- the racers ----
    O["car"] = make_car(M, rng)
    O["probe"] = make_probe(M)
    bead_m = mat("bead", (1.0, 0.90, 0.62), emit=(1.0, 0.86, 0.55), strength=2.2, clay=0)
    tail_m = mat("tail", (1.0, 0.85, 0.55), emit=(1.0, 0.80, 0.45), strength=1.2, clay=0)
    O["bead"] = kit.ball("bead", (0, 0, 0), 0.16, bead_m, 24)
    O["tail"] = [kit.ball("tail", (0, 0, 0), 0.15, tail_m, 12) for _ in range(16)]

    key = M["_key"]
    key.location = (-8, -11, 15)
    key.data.energy, key.data.size = 2600, 7.0
    key.rotation_euler = (V((0, 0, 1.8)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 520, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (3.5, -11, 1.5)
    o.rotation_euler = (V((0, 0, 1.4)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, O


def camera(t, car_cx):
    wide_t, wide_l = V((-0.15, 0.0, 1.85)), 128.0
    hook_l = kit.lerp(122.0, wide_l, kit.ramp(t, 0.0, T_PUSH0))       # a slow drift in during the hook
    close_t, close_l = V((-1.75, -1.3, 1.10)), 235.0
    k_in = kit.ramp(t, T_PUSH0, T_PUSH1) * (1 - kit.ramp(t, T_OUT0, T_OUT1))
    k_tr = kit.ramp(t, T_TR0, T_TR1)
    track_t, track_l = V((car_cx + 0.45, 0.0, 1.45)), 146.0
    tgt, lens = wide_t, hook_l if t < T_PUSH0 else wide_l
    tgt, lens = tgt.lerp(close_t, k_in), kit.lerp(lens, close_l, k_in)
    tgt, lens = tgt.lerp(track_t, k_tr), kit.lerp(lens, track_l, k_tr)
    k_end = kit.ramp(t, T_END0, T_END1)
    tgt, lens = tgt.lerp(track_t + V((0.05, 0.0, -0.55)), k_end), kit.lerp(lens, 140.0, k_end)
    return tgt, lens


def pose(sc, O, i):
    t = i / FPS
    M, car = O["M"], O["car"]
    front = car_front(t)
    cx = front - CAR_LEN / 2
    run = t >= T_GO
    rum = 0.010 * math.sin(t * 13.0) + 0.006 * math.sin(t * 21.0 + 1.0)
    car["root"].location = (cx, CAR_LANE_Y, 0.065 + rum)
    car["root"].rotation_euler = (0.0, 0.012 * math.sin(t * 9.0), 0.0)
    car["root"].scale = (CAR_S,) * 3
    for w in car["wheels"]:
        w.rotation_euler = (0.0, wheel_turn(t), 0.0)
    for k, p in enumerate(car["puffs"]):
        ph = (t * (1.7 if run else 1.1) + k / 4) % 1.0
        s = 0.11 * math.sin(math.pi * ph) * (0.6 + 0.4 * ph)
        p.location = (-CAR_LEN / 2 - 0.12 - 0.45 * ph, 0.20 - 0.10 * ph, 0.14 + 0.22 * ph)
        p.scale = (s, s, s)

    # VOCÊ: points at the star in the hook, watches the light and the probe go, cheers on arrival
    you = car["you"]
    look = 0.0
    look = kit.lerp(look, 1.0, kit.ramp(t, T_L0 - 0.6, T_L0))
    look = kit.lerp(look, 0.0, kit.ramp(t, T_P1 + 0.4, T_P1 + 1.2))
    a = math.radians(-62 + 38 * look)
    heading = (math.cos(a), math.sin(a))
    cheer = T_C3 + 0.1 < t
    hop = 0.0
    if cheer:
        hop = 0.10 * abs(math.sin((t - T_C3 - 0.1) * 2 * math.pi * 1.1)) * (1 - kit.ramp(t, T_C3 + 2.0, T_C3 + 2.6))
    sad = T_C1 - 0.2 < t < T_OUT1
    kit.pose_person(you, (-0.10, 0.0, 0.10 + hop), heading, False, t, 1.0, squint=sad, arms_up=cheer)
    point = 1 - kit.ramp(t, T_PUSH0 - 0.4, T_PUSH0 + 0.3)
    for arm in ("armL", "armR"):
        you["parts"][arm].rotation_euler = (0, 0, 0)
    if point > 0 and not cheer:
        ang = kit.lerp(math.pi, math.radians(62), point) + 0.06 * math.sin(t * 3.0) * point
        dvec = V((math.sin(ang), 0.0, math.cos(ang)))
        arm = you["parts"]["armR"]
        arm.location = SHOULDER + dvec * 0.17
        arm.rotation_euler = (0, ang, 0)
    wh = 1.0 if t >= T_WHITE else 0.0
    you["white"].scale = (wh, wh, wh) if wh else (0, 0, 0)
    you["parts"]["hair"].scale = (0, 0, 0) if wh else (1, 1, 1)

    # the light: pops out of the Earth's side, runs, then waits at the finish glowing
    bead = O["bead"]
    ly, lz = LIGHT_LANE[0], LIGHT_LANE[1] + 0.20
    u = light_u(t)
    bs = kit.pop(t, T_L0 - 0.7, 0.35)
    bs *= 1.0 + 0.08 * math.sin(t * 6.0) * (1 if (t < T_L0 or t > T_L1) else 0)
    bx = XS + (XF - XS) * u
    bead.location, bead.scale = (bx, ly, lz), (bs, bs, bs)
    h = 0.5 / FPS
    sp = (light_u(t + h) - light_u(t - h)) * (XF - XS) / (2 * h)
    tl = min(1.5, 0.75 * sp)
    for j, b in enumerate(O["tail"]):
        f = (j + 1) / len(O["tail"])
        if tl < 0.04 or bs <= 0.01:
            b.scale = (0, 0, 0)
            continue
        r = bs * (1 - f) ** 0.8 * 0.95
        b.location, b.scale = (bx - tl * f, ly, lz), (r, r, r)

    # the probe: drops onto its lane, cruises, then waits at the finish
    pr = O["probe"]
    pu = probe_u(t)
    ps = kit.pop(t, T_P0 - 1.0, 0.35)
    px = XS + 0.45 + (XF + 0.35 - XS - 0.45) * pu
    pz = PROBE_LANE[1] + 0.50 + 0.05 * math.sin(t * 2.4)
    pr.location, pr.scale = (px, PROBE_LANE[0], pz), (1.7 * ps,) * 3
    pr.rotation_euler = (0.08 * math.sin(t * 1.7), 0.0, 0.10 * math.sin(t * 0.9))

    O["star"].rotation_euler = (0, 0.04 * math.sin(t * 1.3), 0.0)
    O["star"].scale = [STAR_S * (1.0 + 0.02 * math.sin(t * 3.1))] * 3
    O["earth"].rotation_euler.z = 0.12 * t

    tgt, lens = camera(t, cx)
    kit.aim(M, tgt, az=-90, el=22, dist=40.0, lens=lens, focus=(tgt.x, CAR_LANE_Y + 0.4, tgt.z))
    pts = {"you": (cx - 0.11, CAR_LANE_Y, 0.07 + (1.92 + hop) * CAR_S), "car": (cx + 0.38, CAR_LANE_Y, 1.05),
           "carside": (cx - CAR_LEN / 2 - 0.1, CAR_LANE_Y, 0.4), "carlow": (cx, CAR_LANE_Y - 0.5, 0.0),
           "bead": (bx, ly, lz + 0.25), "probe": (px, PROBE_LANE[0], pz + 0.55),
           "star": (STAR[0], STAR[1], STAR[2] + 0.62 * STAR_S + 0.12), "starside": (STAR[0] + 0.7, STAR[1], STAR[2]),
           "earth": (EARTH[0], EARTH[1], EARTH[2] + 0.62),
           "lfin": (XF - 0.4, ly, lz + 0.3), "pfin": (XF - 0.7, PROBE_LANE[0], pz + 0.55)}
    return {"pts": pts, "cy": round(car_years(t), 3), "lu": round(u, 5), "pu": round(pu, 5),
            "front": round((front - XS) / (XF - XS), 6)}


if __name__ == "__main__":
    kit.run(build, pose, N)

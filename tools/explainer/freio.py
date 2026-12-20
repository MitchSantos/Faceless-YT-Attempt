"""CuboLab: "Olhar o celular a 100 km/h?" (a clay car on a long clay road next to a clay football field).

One model on the desk, at 1 unit = 5 m: a two-lane road 170 m long, a full-size football field (105 x 68 m) laid
along it, a zebra crossing at 120 m. The car (VOCÊ at the wheel) is at the same scale (4,9 m long).
  1. Run 1, slow motion: 100 km/h = 27,8 m/s; the driver looks down at the phone for 5 s; a red stripe paints the
     road behind the car while the eyes are down: 5 x 27,8 = 139 m, more than the whole field (105 m) beside it.
  2. At 50 km/h it would still be 5 x 13,9 = 70 m (a gold stripe in the other lane, half as long).
  3. Run 2, eyes on the road: a clay ball rolls onto the crossing ahead; the driver sees it, brakes and stops well
     before it (reaction 0,75 s + about 8 m/s^2 braking: it stops about 79 m along, the ball is at 120 m).
  4. The red 139 m stripe comes back: it would have run past the ball.
    python tools/explainer/freio.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 46.0
N = int(END * FPS)

# ---- timing (keep in step with freio_overlay.py) ----
T_BLIND = 15.5                     # run 1: eyes down from t = 0 to here (5 s of story, in slow motion)
T_WIDE0, T_WIDE1 = 15.6, 17.8      # camera pulls out to the whole model
T_GOLD0, T_GOLD1 = 19.8, 22.6      # the 50 km/h stripe grows
T_REW0, T_REW1 = 23.8, 25.2        # rewind to the start
T_GO = 25.4                        # run 2 (eyes on the road) starts
T_BALL0, T_BALL1 = 27.2, 29.4      # the ball rolls onto the crossing and stops there
T_BRAKE, T_STOP = 28.45, 34.2      # brakes ... stopped
T_BALL2, T_BALL3 = 35.4, 37.0      # the ball rolls off the road again
T_CLOSE0, T_CLOSE1 = 35.6, 37.4    # camera in on the driver
T_ANS, T_ANS1 = 38.4, 40.4         # camera out again, the red stripe comes back
T_CARD = 41.0

# ---- facts ----
MPS100 = 100 / 3.6                 # 27,78 m/s
MPS50 = 50 / 3.6                   # 13,89 m/s
BLIND = 5 * MPS100                 # 138,9 m
BLIND50 = 5 * MPS50                # 69,4 m
FIELD_L, FIELD_W = 105.0, 68.0
RATE1 = 5.0 / T_BLIND              # slow motion of run 1 (story seconds per screen second)
RATE2 = 0.6                        # slow motion of run 2
V1 = MPS100 * RATE1                # screen metres per second
V2 = MPS100 * RATE2
DECEL = 8.0 * RATE2 * RATE2        # 8 m/s^2 of braking, in screen time

# ---- layout (1 unit = 5 m; the car drives toward -y, towards the camera) ----
SC = 0.2
Y0 = 14.8                          # road position of d = 0 m
FX = -1.6                          # field centre x
RX = 6.8                           # road centre x
LANE1, LANE2 = 6.45, 7.15          # right lane (the car), left lane (the 50 km/h stripe)
D_CROSS = 120.0                    # zebra crossing / ball
D_REST = -12.0                     # where run 2 starts from rest
ROAD_Z = 0.075                     # road top
SLAB_W, SLAB_D = 18.0, 34.6
BALL_R = 0.11                      # a big clay ball (about 1 m)
DRIVER_S = 0.36                    # scale of the clay person at the wheel


def yd(d):
    return Y0 - SC * d


# --------------------------------------------------------------------------------------------- the car's path
def _path():
    """d (metres along the road) for every frame, by integrating a smooth speed profile; deterministic."""
    sub = 20
    dt = 1.0 / (FPS * sub)
    out, d2, v = [], D_REST, 0.0
    for i in range(N * sub + 1):
        t = i * dt
        if i % sub == 0:
            if t < T_BLIND:
                d = V1 * t
            elif t < T_BLIND + 1.4:
                u = t - T_BLIND
                d = BLIND + V1 * (u - u * u / 2.8)
            else:
                d = BLIND + V1 * 0.7
            if t >= T_REW0:
                d = kit.lerp(d, D_REST, kit.ramp(t, T_REW0, T_REW1))
            if t >= T_GO:
                d = d2
            out.append(d)
        if t >= T_GO:                                  # run 2: speed up, cruise, brake to a stop
            if t < T_BRAKE:
                v = V2 * kit.smooth((t - T_GO) / 1.0)
            else:
                v = max(0.0, V2 - DECEL * (t - T_BRAKE))
            d2 += v * dt
    return out


D = _path()
D_STOP = D[-1]


def speed2(t):
    """Run 2 speed in real km/h (story time)."""
    if t < T_GO:
        return 0.0
    if t < T_BRAKE:
        return 100.0 * kit.smooth((t - T_GO) / 1.0)
    return max(0.0, 100.0 * (1 - DECEL * (t - T_BRAKE) / V2))


def ball_x(t):
    if t < T_BALL0:
        return 2.7
    if t < T_BALL2:
        return 2.7 + (LANE1 - 2.7) * kit.ease((t - T_BALL0) / (T_BALL1 - T_BALL0))
    return LANE1 + (8.0 - LANE1) * kit.smooth((t - T_BALL2) / (T_BALL3 - T_BALL2))


def ground_z(x):
    """Top of whatever the ball rolls on: grass, the kerb, the road, the kerb, the pavement."""
    z = kit.lerp(0.03, ROAD_Z, kit.ramp(x, RX - 0.95, RX - 0.75))
    z = kit.lerp(z, 0.08, kit.ramp(x, RX + 0.75, RX + 0.95))
    for kx in (RX - 0.84, RX + 0.84):
        z += 0.03 * max(0.0, 1 - abs(x - kx) / 0.12)
    return z


# --------------------------------------------------------------------------------------------- build
def make_car(M, rng):
    body = M["accent"]
    cream = M["white"]
    dark = M["dark"]
    P = []
    P.append(box("chassis", (0, 0, 0.125), (0.46, 0.98, 0.13), body, 0.05))
    P.append(box("hood", (0, -0.33, 0.215), (0.46, 0.32, 0.07), body, 0.035))
    P.append(box("trunk", (0, 0.38, 0.215), (0.46, 0.22, 0.07), body, 0.035))
    for sx in (-1, 1):
        P.append(box("door", (sx * 0.205, 0.04, 0.215), (0.05, 0.46, 0.07), body, 0.02))
        P.append(box("seat", (sx * 0.10, 0.10, 0.205), (0.15, 0.14, 0.05), cream, 0.02))
        P.append(box("seatB", (sx * 0.10, 0.185, 0.27), (0.15, 0.035, 0.15), cream, 0.015))
    P.append(box("dash", (0, -0.17, 0.265), (0.42, 0.08, 0.08), body, 0.03))
    P.append(kit.cyl("wheelS", (0.10, -0.095, 0.315), 0.048, 0.014, dark, 24, rot=(math.pi / 2 - 0.5, 0, 0)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(kit.cyl("wheel", (sx * 0.215, sy * 0.30, 0.085), 0.085, 0.075, dark, 24, rot=(0, math.pi / 2, 0)))
            P.append(kit.cyl("hub", (sx * 0.255, sy * 0.30, 0.085), 0.035, 0.012, cream, 16, rot=(0, math.pi / 2, 0)))
        P.append(box("head", (sx * 0.14, -0.49, 0.165), (0.09, 0.02, 0.045), M["glow"], 0.008))
    brakes = [box("brake", (sx * 0.15, 0.49, 0.17), (0.09, 0.025, 0.045), M["red_glow"], 0.008) for sx in (-1, 1)]
    # the phone (screen glows) and the person at the wheel
    phone = box("phone", (0, 0, 0), (0.062, 0.105, 0.014), dark, 0.005)
    screen = box("screen", (0, 0, 0.0075), (0.052, 0.090, 0.003), mat("screen", (0.7, 0.9, 1.0), emit=(0.65, 0.88, 1.0),
                                                                    strength=3.0, clay=0), 0.0)
    screen.parent = phone
    you = kit.person(M, rng, you=True, marker=False)
    parts = you["parts"]
    head = parts["head"]
    for k in ("eyeL", "eyeR", "hair"):           # the eyes and hair follow the head when it tilts
        parts[k].parent = head
        parts[k].matrix_parent_inverse = head.matrix_basis.inverted()
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.10, depth=0.16, location=(0, 0, 0),
                                    rotation=(math.pi, 0, math.pi / 4))
    arrow = bpy.context.object
    arrow.data.materials.append(M["accent_glow"])
    # a chat bubble over the phone: "new message"
    bub_m = mat("bubble", (0.95, 0.97, 0.98), emit=(0.85, 0.95, 1.0), strength=0.6, clay=0)
    bp = [box("bubble", (0, 0, 0), (0.15, 0.03, 0.085), bub_m, 0.03),
          box("bubbleT", (-0.045, 0, -0.048), (0.035, 0.028, 0.035), bub_m, 0.01, rot=0.0)]
    bp[-1].rotation_euler.y = 0.7
    for k in range(3):
        bp.append(kit.ball("dot", ((k - 1) * 0.035, -0.017, 0.0), 0.011, dark, 16))
    bubble = kit.group("bubbleG", bp)
    root = kit.group("car", P + brakes + [phone, you["root"], arrow, bubble])
    return dict(root=root, brakes=brakes, phone=phone, screen=screen, you=you, arrow=arrow, bubble=bubble)


def tree(M, rng, x, y, s):
    box("trunk", (x, y, 0.22 * s), (0.12 * s, 0.12 * s, 0.40 * s), M["shelf"], 0.03)
    for dz, w in ((0.52, 0.56), (0.76, 0.40), (0.95, 0.24)):
        box("leaf", (x, y, dz * s), (w * s, w * s, 0.26 * s), M["leaf"], 0.08, rot=rng.uniform(0, 1))


def field(M):
    """A football field to scale: 105 x 68 m, from d = 0 to d = 105, beside the road."""
    g1, g2 = mat("pitchA", (0.33, 0.55, 0.27)), mat("pitchB", (0.29, 0.50, 0.24))
    line = mat("line", (0.95, 0.93, 0.86))
    L, Wd = FIELD_L * SC, FIELD_W * SC
    y_top, y_bot = yd(0), yd(FIELD_L)
    cy = (y_top + y_bot) / 2
    n = 12
    for k in range(n):
        box("stripe", (FX, y_top - L / n * (k + 0.5), 0.05), (Wd + 0.5, L / n + 0.002, 0.04), g1 if k % 2 else g2, 0.0)
    lw, lz, lh = 0.07, 0.074, 0.012
    for sx in (-1, 1):
        box("touch", (FX + sx * Wd / 2, cy, lz), (lw, L + lw, lh), line, 0.0)
    for yy in (y_top, y_bot, cy):
        box("goalL", (FX, yy, lz), (Wd, lw, lh), line, 0.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=9.15 * SC, minor_radius=lw / 2, major_segments=64, minor_segments=6,
                                     location=(FX, cy, lz))
    c = bpy.context.object
    c.scale.z = 0.25
    c.data.materials.append(line)
    kit.cyl("spot", (FX, cy, lz), 0.07, lh, line, 16, smooth_shade=False)
    for end, sgn in ((y_top, -1), (y_bot, 1)):
        for w, dpt in ((40.3, 16.5), (18.3, 5.5)):
            w, dpt = w * SC, dpt * SC
            box("boxS", (FX, end + sgn * dpt, lz), (w + lw, lw, lh), line, 0.0)
            for sx in (-1, 1):
                box("boxL", (FX + sx * w / 2, end + sgn * dpt / 2, lz), (lw, dpt, lh), line, 0.0)
        kit.cyl("pspot", (FX, end + sgn * 11 * SC, lz), 0.06, lh, line, 16, smooth_shade=False)
        gw, gh, gd = 7.32 * SC, 2.44 * SC, 0.36
        for sx in (-1, 1):
            box("post", (FX + sx * gw / 2, end, 0.07 + gh / 2), (0.06, 0.06, gh), line, 0.02)
            box("postB", (FX + sx * gw / 2, end - sgn * gd, 0.07 + gh * 0.35), (0.04, 0.04, gh * 0.7), line, 0.015)
        box("bar", (FX, end, 0.07 + gh), (gw + 0.06, 0.06, 0.06), line, 0.02)
        box("barB", (FX, end - sgn * gd, 0.07 + gh * 0.7), (gw, 0.04, 0.04), line, 0.015)
        for sx in (-1, 1):
            box("flag", (FX + sx * Wd / 2, end, 0.25), (0.03, 0.03, 0.36), line, 0.01)
            box("flagC", (FX + sx * Wd / 2 + 0.06, end, 0.38), (0.11, 0.02, 0.08), M["red"], 0.01)


def build():
    rng = random.Random(33)
    sc, M = kit.start("B")
    grass = mat("grass", (0.42, 0.52, 0.30))
    kit.slab(M, SLAB_W, SLAB_D, top=grass)
    box("backwall", (0, 27, 9), (90, 0.4, 26), mat("backwall", (0.25, 0.37, 0.38)), 0.0)
    field(M)
    road = mat("road", (0.20, 0.18, 0.18), 0.9)
    line = mat("roadline", (0.93, 0.90, 0.80))
    box("road", (RX, 0, 0.05), (1.6, SLAB_D, 0.05), road, 0.0)
    for sx in (-1, 1):
        box("edge", (RX + sx * 0.72, 0, ROAD_Z + 0.002), (0.05, SLAB_D, 0.008), line, 0.0)
        box("kerb", (RX + sx * 0.84, 0, 0.07), (0.1, SLAB_D, 0.06), M["trim"], 0.025)
    y = SLAB_D / 2 - 0.4
    while y > -SLAB_D / 2 + 0.3:                       # centre dashes: 3 m dash, 5 m gap
        box("dash", (RX, y, ROAD_Z + 0.002), (0.045, 0.6, 0.008), line, 0.0)
        y -= 1.6
    yc = yd(D_CROSS)
    for k in range(6):                                 # the zebra crossing
        box("zebra", (RX - 0.6 + k * 0.24, yc, ROAD_Z + 0.004), (0.13, 0.62, 0.01), line, 0.0)
    box("walk", (RX + 1.35, 0, 0.06), (0.8, SLAB_D, 0.04), mat("walk", (0.80, 0.74, 0.62)), 0.02)
    for k in range(10):            # trees on the far side of the road: none by the stop, low bushes in the first shot
        x, y, s = 8.45 + rng.uniform(-0.12, 0.12), 15.6 - k * 3.45 + rng.uniform(-0.3, 0.3), rng.uniform(0.85, 1.05)
        if k == 5:
            continue
        tree(M, rng, x, y, 0.42 if k in (1, 2, 3) else s)
    for (x, y, c) in ((-7.6, -12.8, M["white"]), (-5.4, -14.6, M["shirt"][2]), (-3.1, -12.4, M["white"])):
        box("house", (x, y, 0.42), (1.3, 1.1, 0.8), c, 0.06)
        box("roof", (x, y, 0.92), (1.45, 1.25, 0.26), M["red"] if c == M["white"] else M["baseA"], 0.08)
        box("door", (x, y - 0.56, 0.24), (0.26, 0.04, 0.42), M["shelf"], 0.02)
    posts = []
    for k in range(5):                                 # marker posts, one per second of run 1
        posts.append(box("mpost", (RX + 1.0, yd((k + 1) * MPS100), 0.22), (0.07, 0.07, 0.34), M["white"], 0.02))
        posts[-1].scale = (0, 0, 0)
    red = mat("trailR", (0.86, 0.16, 0.10), emit=(0.9, 0.12, 0.06), strength=0.35)
    gold = mat("trailG", (0.92, 0.66, 0.16), emit=(0.9, 0.6, 0.1), strength=0.3)
    trailR = box("trailR", (0, 0, 0), (0.22, 1.0, 0.012), red, 0.0)
    trailG = box("trailG", (0, 0, 0), (0.22, 1.0, 0.012), gold, 0.0)
    for o in (trailR, trailG):
        o.scale = (0, 0, 0)
    bm = mat("ball", (0.95, 0.68, 0.14))
    bparts = [kit.ball("ball", (0, 0, 0), BALL_R, bm, 32)]
    bpy.ops.mesh.primitive_torus_add(major_radius=BALL_R - 0.001, minor_radius=0.015, major_segments=40, minor_segments=8,
                                     location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
    bparts.append(bpy.context.object)
    bparts[-1].data.materials.append(M["white"])
    ball = kit.group("ballG", bparts)
    car = make_car(M, rng)
    key = M["_key"]
    key.location = (-22, -20, 34)
    key.data.energy, key.data.size = 16000, 14.0
    key.rotation_euler = (V((1.5, 0, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 2600, (1.0, 0.9, 0.8), 10.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (14, -30, 8)
    o.rotation_euler = (V((3, 0, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, car=car, posts=posts, trailR=trailR, trailG=trailG, ball=ball)


# --------------------------------------------------------------------------------------------- pose
def stripe(o, x, d0, d1, w=1.0):
    L = d1 - d0
    if L <= 0.01 or w <= 0.001:
        o.scale = (0, 0, 0)
        return
    o.location = (x, yd(d0) - SC * L / 2, ROAD_Z + 0.008)
    o.scale = (w, SC * L, 1)


def blind_m(t):
    """Metres driven with the eyes off the road (run 1 only)."""
    return min(BLIND, V1 * max(t, 0.0)) if t < T_REW0 else 0.0


def pose_driver(car, t):
    you, parts = car["you"], car["you"]["parts"]
    kit.pose_person(you, (0.10, 0.08, 0.10), (0, -1), False, t, DRIVER_S / you["size"])
    down = 0.45 * (1 - kit.ramp(t, T_BLIND, T_BLIND + 0.4))           # looking down at the phone
    a = down
    parts["head"].rotation_euler = (a, 0, 0.5 * down)                 # ... and turned a little toward it
    parts["head"].location = (0, -0.19 * math.sin(a), 0.67 + 0.19 * math.cos(a))
    kw = kit.ramp(t, T_REW0 + 0.1, T_REW0 + 1.2)                       # hands: phone -> wheel
    for nm, sx in (("armL", -1), ("armR", 1)):
        arm = -1.45 if sx < 0 else kit.lerp(-1.55, -1.45, kw)
        ax = 0.15 if sx < 0 else kit.lerp(0.24, 0.15, kw)
        dy, dz = math.sin(arm), -math.cos(arm)
        parts[nm].rotation_euler = (arm, 0, 0)
        parts[nm].location = (sx * ax, 0.17 * dy, 0.64 + 0.17 * dz)
    # phone: held up in the left hand (screen lit) -> face down on the passenger seat (dark)
    p0, p1 = V((0.185, -0.06, 0.335)), V((-0.10, 0.09, 0.24))
    k = kit.ramp(t, T_REW0 + 0.1, T_REW0 + 1.2)
    car["phone"].location = p0.lerp(p1, k)
    n = (V((-0.53, 0.75, 0.47)) * 0.4 + V((0.72, -0.65, 0.26))).normalized()   # between the face and the camera
    e0 = n.to_track_quat("Z", "Y").to_euler()
    car["phone"].rotation_euler = (kit.lerp(e0.x, 0.0, k), kit.lerp(e0.y, 0.0, k), kit.lerp(e0.z, 0.5, k))
    sb = 1 - kit.ramp(t, T_BLIND, T_BLIND + 0.3)
    car["bubble"].location = (0.40, -0.22, 0.45 + 0.012 * math.sin(t * 4.0))
    car["bubble"].rotation_euler = (0, 0, math.radians(48))
    car["bubble"].scale = (sb, sb, sb)
    car["screen"].scale = (1, 1, 1) if k < 0.5 else (0, 0, 0)


def camera(t, cx, cy):
    """(target, az, el, frame height) for this moment, chained blends of the shots."""
    def close(x, y):
        return (V((x + 0.08, y - 0.04, ROAD_Z + 0.32)), -42.0, 15.0, 1.35)

    def med(x, y):
        return (V((x - 0.3, y + 1.4, ROAD_Z + 0.2)), -97.0, 40.0, 6.5)
    wide = (V((1.8, -0.9, 0.0)), -90.0, 36.0, 33.0)

    def mix(a, b, k):
        kt = 1 - (1 - k) ** 2 if b[3] < a[3] else k * k      # the aim leads a zoom in and lags a zoom out
        return (a[0].lerp(b[0], kt), kit.lerp(a[1], b[1], k), kit.lerp(a[2], b[2], k),
                math.exp(kit.lerp(math.log(a[3]), math.log(b[3]), k)))
    yb = yd(D_CROSS)
    pair = (V((6.0, (cy + yb) / 2, 0.1)), -95.0, 40.0, max(9.0, (cy - yb) * 0.643 / 0.44 + 2.0))
    st = close(cx, cy)
    st = mix(st, med(cx, cy), kit.ramp(t, 3.6, 6.6))
    st = mix(st, wide, kit.ramp(t, T_WIDE0, T_WIDE1) * (1 - kit.ramp(t, T_REW0 + 0.1, T_REW1 + 0.7)))
    st = mix(st, pair, kit.ramp(t, T_GO + 0.4, T_GO + 2.0))
    st = mix(st, close(cx, cy), kit.ramp(t, T_CLOSE0, T_CLOSE1) * (1 - kit.ramp(t, T_ANS, T_ANS1)))
    st = mix(st, wide, kit.ramp(t, T_ANS, T_ANS1))
    return st


def pose(sc, O, i):
    t = i / FPS
    M, car = O["M"], O["car"]
    d = D[i]
    cx, cy = LANE1, yd(d)
    car["root"].location = (cx, cy, ROAD_Z)
    braking = (T_BLIND <= t < T_BLIND + 1.5) or (T_BRAKE <= t < T_STOP + 0.5)
    for b in car["brakes"]:
        b.scale = (1.3, 1, 1.3) if braking else (0.5, 0.8, 0.5)
    pose_driver(car, t)
    # camera
    tgt, az, el, hf = camera(t, cx, cy)
    dist = 60.0
    kit.aim(M, tgt, az=az, el=el, dist=dist, lens=36.0 * dist / hf)
    M["_cam"].data.dof.aperture_fstop = max(0.5, 3.4 / hf)
    if hf > 12:                                      # the whole model: focus on its middle, not the car
        M["_cam"].data.dof.focus_distance = (V((1.8, -0.9, 0.0)) - M["_cam"].location).length
    # the arrow over the car grows in the wide shots so the car stays easy to find
    ks = min(4.0, max(0.55, hf / 6.0)) * kit.smooth((hf - 1.5) / 1.5)       # no arrow in the close-ups
    car["arrow"].location = (0.0, 0.0, 0.58 + 0.10 * ks + 0.03 * math.sin(t * 5.0))
    car["arrow"].scale = (ks, ks, ks)
    # marker posts: pop up as the car passes them in run 1, go at the rewind
    for k, o in enumerate(O["posts"]):
        tp = (k + 1) * MPS100 / V1
        s = kit.pop(t, tp, 0.35) * (1 - kit.ramp(t, T_REW0, T_REW0 + 0.4))
        o.scale = (s, s, s)
    # stripes
    shrink = 1 - kit.ramp(t, T_REW0, T_REW0 + 0.5)
    if t < T_ANS:
        stripe(O["trailR"], LANE1, 0.0, min(BLIND, max(d, 0.0)) if t < T_REW0 else BLIND, shrink)
    else:
        stripe(O["trailR"], LANE1, 0.0, BLIND * kit.ease((t - T_ANS - 0.4) / 1.6), 1.0)
    g = BLIND50 * kit.ramp(t, T_GOLD0, T_GOLD1)
    stripe(O["trailG"], LANE2, 0.0, g, shrink)
    # the ball
    bx = ball_x(t)
    yc = yd(D_CROSS)
    sb = kit.pop(t, T_BALL0 - 0.35, 0.35) if t < T_ANS else 1 - kit.ramp(t, T_ANS, T_ANS + 0.5)
    O["ball"].location = (bx, yc, ground_z(bx) + BALL_R)
    O["ball"].rotation_euler = (0, (bx - 2.7) / BALL_R, 0)
    O["ball"].scale = (sb, sb, sb)
    hz = ROAD_Z + 0.62
    pts = {"you": (cx + 0.1, cy, hz), "youSide": (cx + 0.06, cy - 0.02, ROAD_Z + 0.64), "car": (cx, cy, ROAD_Z + 0.3),
           "fieldC": (FX, (yd(0) + yd(FIELD_L)) / 2, 0.1), "fieldEnd": (FX + 5.9, yd(FIELD_L), 0.1),
           "fieldTop": (FX + 5.9, yd(0), 0.1),
           "redEnd": (LANE1 + 0.35, yd(BLIND), ROAD_Z), "goldEnd": (LANE2 + 0.3, yd(BLIND50), ROAD_Z),
           "ball": (bx, yc, ROAD_Z + 0.35), "phone": (cx + 0.2, cy - 0.06, ROAD_Z + 0.36)}
    for k in range(5):
        pts[f"post{k + 1}"] = (RX + 1.0, yd((k + 1) * MPS100), 0.55)
    s1 = min(5.0, max(0.0, t) * RATE1)
    return {"pts": pts, "blind": round(blind_m(t), 2), "s1": round(s1, 3), "gold": round(g, 2),
            "kmh": round(speed2(t), 1), "d": round(d, 2), "hf": round(hf, 3)}


print(f"[freio] run 2 stops at {D_STOP:.1f} m (ball at {D_CROSS:.0f} m); run 1 speed {V1:.2f} m/s on screen")

if __name__ == "__main__":
    kit.run(build, pose, N)

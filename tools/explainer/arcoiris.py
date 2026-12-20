"""CuboLab: "Por que o arco-íris é curvo?" (a clay meadow on a hollow earth box, a Sun on an arm, a rainbow of
solid matte clay bands).

Facts shown: each raindrop bends and reflects sunlight back toward you at about 42 degrees from the point directly
opposite the Sun (the head of your shadow). All the drops at that angle form a circle around that point; the ground
hides the lower part, so from the ground we see an arc. From a plane you can see the whole circle. Each person sees
their own rainbow, from their own drops. The Sun must be behind you.
The geometry is built exactly: the sunlight is one directional lamp along the axis A (27 degrees down), so VOCÊ's
real shadow points along A; VOCÊ's ring sits 3 units down that axis with an outer radius of 3 x tan 42° (2,70), so
every point of its red edge is 42° from the axis seen from VOCÊ's eye. The plane's and the friend's rings are built
the same way from their own eyes. The bands (red outside, violet inside) are widened for the model.
    python tools/explainer/arcoiris.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
END = 45.0
N = int(END * FPS)

# ---- timing (keep in step with arcoiris_overlay.py) ----
T_L0, T_L1 = 0.0, 3.0                         # hook: the look line rises from the axis to the arc (0 -> 42°)
T_SUN0, T_SUN1 = 4.6, 6.0                     # camera up: the Sun behind VOCÊ, the shadow
T_DOWN0, T_DOWN1 = 7.6, 8.8                   # the look line drops back onto the axis (the shadow's head)
T_DROP0, T_DROP1 = 11.0, 12.4                 # push in on one drop
T_RAYIN, T_RAYOUT = 12.8, 14.6                # sunlight into the drop; colour back to VOCÊ's eye
T_SIDE0, T_SIDE1 = 18.2, 19.8                 # camera to the side: the cone
T_SW0, T_SW1 = 19.6, 28.6                     # the line sweeps once around the axis
T_CUT0, T_CUT1 = 24.2, 25.4                   # camera to the front, low, for the cut
T_FALL0, T_FALL1 = 25.4, 26.3                 # the front of the earth box falls open
T_UP0, T_UP1 = 29.6, 30.5                     # and closes again
T_PL0, T_PL1 = 30.2, 31.6                     # camera back and up for the plane
T_PR0, T_PR1 = 32.0, 33.8                     # the plane's ring grows (sweep)
T_PX0, T_PX1 = 35.4, 36.2                     # the plane's ring goes away
T_FR0, T_FR1 = 36.2, 37.6                     # the friend and the friend's ring
T_CHEER, T_CARD = 38.4, 40.0

# ---- the geometry ----
EL, AZ = math.radians(27.0), math.radians(35.0)
A = V((math.cos(EL) * math.sin(AZ), math.cos(EL) * math.cos(AZ), -math.sin(EL)))   # sunlight direction
UP = V((math.sin(EL) * math.sin(AZ), math.sin(EL) * math.cos(AZ), math.cos(EL)))    # ring plane: up
SIDE = V((math.cos(AZ), -math.sin(AZ), 0.0))                                         # ring plane: right
TAN42 = math.tan(math.radians(42.0))
YOU = (-1.5, -1.6)
YOU_S = 1.4
EYE_H = 0.87


def eye_of(x, y, s, z0=0.03):
    return V((x, y, z0 + EYE_H * s))


EYE = eye_of(*YOU, YOU_S)
D_YOU = 3.0
C_YOU = EYE + A * D_YOU
SHADOW = EYE + A * (EYE.z / math.sin(EL))      # where the axis meets the ground: the head of VOCÊ's shadow
FRIEND = (-0.25, -2.15)
FR_S = 1.25
EYE_FR = eye_of(*FRIEND, FR_S)
C_FR = EYE_FR + A * D_YOU
D_PL = 1.5
PL_Y, PL_Z = -2.0, 4.75
PL_X1, PL_V = -2.3, 0.22                     # where the plane is at T_PR0; then it cruises slowly
SUN_L = 2.35
SUN = EYE - A * SUN_L
SUN_R = 0.36
PHI_DROP = 32.0                               # where on VOCÊ's ring the drop sits (0 = top, + = right)
PHI_SW0 = -88.0                               # the sweep starts at the left foot of the arc

# ---- the earth box ----
BW, BY0, BY1, BZ = 9.4, -3.3, 3.1, -2.75     # width, front y, back y, bottom z
WALL = 0.3
LID = 0.14
DESK = BZ - 0.2

BANDS = [(0.78, 0.07, 0.04), (0.94, 0.32, 0.03), (0.95, 0.72, 0.05), (0.14, 0.52, 0.12), (0.04, 0.24, 0.72),
         (0.12, 0.09, 0.46), (0.38, 0.09, 0.46)]


def ring_pt(c, r, phi_deg, d=1.0):
    p = math.radians(phi_deg)
    return c + (SIDE * math.sin(p) + UP * math.cos(p)) * r * d


def angle_from_axis(eye, p):
    v = (p - eye).normalized()
    return math.degrees(math.acos(max(-1.0, min(1.0, v.dot(A)))))


# ---- rain: deterministic drops ----
def _rain():
    rng = random.Random(54)
    out = []
    while len(out) < 120:
        x, y = rng.uniform(-4.2, 4.3), rng.uniform(-0.2, 2.9)
        if math.hypot(x - YOU[0], y - YOU[1]) < 0.9:
            continue
        out.append((x, y, rng.uniform(0, 1), rng.uniform(0.85, 1.15)))
    return out


RAIN = _rain()
RAIN_TOP, RAIN_V = 3.9, 0.9


def _ring(name, mats, r_out, r_in, thick, pieces=48):
    """A ring of 7 clay bands, cut into pieces (each piece one mesh, one material per band), centred on its root.
    Returns (root, [(piece, mid angle in degrees)])."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    out = []
    nb = len(mats)
    sub = 4
    for k in range(pieces):
        a0, a1 = 360.0 * k / pieces - 180.0, 360.0 * (k + 1) / pieces - 180.0
        mid = ring_pt(V((0, 0, 0)), (r_out + r_in) / 2, (a0 + a1) / 2)
        vs, fs, mi = [], [], []
        for b in range(nb):
            ro = r_out - (r_out - r_in) * b / nb
            ri = r_out - (r_out - r_in) * (b + 1) / nb + 0.004
            base = len(vs)
            for j in range(sub + 1):
                ph = a0 + (a1 - a0) * j / sub
                for rr in (ro, ri):
                    for dz in (-thick / 2, thick / 2):
                        vs.append(tuple(ring_pt(V((0, 0, 0)), rr, ph) + A * dz - mid))
            for j in range(sub):
                q = base + 4 * j
                n = q + 4
                # outer, inner, front, back faces of this sub-step
                for f in ((q, n, n + 1, q + 1), (q + 2, q + 3, n + 3, n + 2), (q, q + 2, n + 2, n),
                          (q + 1, n + 1, n + 3, q + 3)):
                    fs.append(f)
                    mi.append(b)
            q, n = base, base + 4 * sub
            fs += [(q, q + 1, q + 3, q + 2), (n, n + 2, n + 3, n + 1)]
            mi += [b, b]
        me = bpy.data.meshes.new(name + "P")
        me.from_pydata(vs, [], fs)
        me.update()
        for m in mats:
            me.materials.append(m)
        for p, m_i in zip(me.polygons, mi):
            p.material_index = m_i
            p.use_smooth = True
        o = bpy.data.objects.new(name + "P", me)
        bpy.context.collection.objects.link(o)
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.012, 2, "ANGLE", math.radians(40)
        o.location = mid
        o.parent = root
        out.append((o, (a0 + a1) / 2))
    return root, out


def rod(name, m, r=0.024):
    return kit.cyl(name, (0, 0, 0), r, 1.0, m, 10)


def place_rod(o, a, b, s=1.0):
    v = b - a
    if v.length < 1e-4 or s <= 0.001:
        o.scale = (0, 0, 0)
        return
    o.location = a + v * 0.5
    o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    o.scale = (s, s, v.length)


def _sun(name, r, m_body, m_ray):
    parts = [kit.ball(name, (0, 0, 0), r, m_body, 40)]
    for k in range(10):
        a = k * math.pi / 5
        o = box("ray", (math.sin(a) * (r + 0.13), 0, math.cos(a) * (r + 0.13)), (0.15, 0.15, 0.2), m_ray, 0.06)
        o.rotation_euler = (0, a, 0)
        parts.append(o)
    return kit.group(name + "G", parts)


def _plane(M):
    body = mat("planeBody", (0.92, 0.88, 0.80))
    red = M["red"]
    parts = [kit.cyl("fus", (0, 0, 0), 0.17, 1.3, body, 20, (0, math.pi / 2, 0))]
    parts.append(kit.ball("nose", (0.66, 0, 0), 0.17, body, 20))
    parts[-1].scale = (1.3, 1, 1)
    parts.append(box("wing", (0.05, 0, -0.02), (0.34, 1.7, 0.06), red, 0.025))
    parts.append(box("tailw", (-0.58, 0, 0.02), (0.18, 0.62, 0.05), red, 0.02))
    parts.append(box("fin", (-0.6, 0, 0.2), (0.2, 0.05, 0.34), red, 0.02))
    win = mat("planeWin", (0.20, 0.30, 0.42))
    for k in range(4):
        parts.append(box("win", (0.36 - 0.2 * k, -0.165, 0.05), (0.09, 0.02, 0.08), win, 0.015))
    return kit.group("plane", parts)


def build():
    rng = random.Random(54)
    sc, M = kit.start("B")
    O = dict(M=M)
    desk = next(o for o in sc.objects if o.type == "MESH")
    desk.location.z = DESK
    box("backwall", (0, 9.0, 8), (90, 0.4, 36), mat("backwall", (0.21, 0.22, 0.26)), 0.0)

    # ---- the earth box: grass lid, strata walls, a hollow inside (rain-grey) ----
    grass = mat("grass", (0.40, 0.55, 0.28))
    grass2 = mat("grassEdge", (0.33, 0.47, 0.23))
    strata = [mat("soil", (0.42, 0.27, 0.16)), mat("clayLayer", (0.60, 0.42, 0.24)), mat("rock", (0.46, 0.40, 0.36))]
    inside = mat("inside", (0.36, 0.38, 0.44))
    D = BY1 - BY0
    box("lid", (0, (BY0 + BY1) / 2, -LID / 2), (BW, D, LID), grass, 0.04)
    box("lidEdge", (0, (BY0 + BY1) / 2, -LID - 0.04), (BW - 0.02, D - 0.02, 0.08), grass2, 0.02)
    hz = [(-LID - 0.08, -0.85), (-0.85, -1.85), (-1.85, BZ)]

    def strata_wall(cx, cy, sx, sy, parent=None):
        objs = []
        for (z1, z0), m in zip(hz, strata):
            objs.append(box("wall", (cx, cy, (z0 + z1) / 2), (sx, sy, z1 - z0 - 0.01), m, 0.035))
        return objs
    strata_wall(0, BY1 - WALL / 2, BW, WALL)
    strata_wall(-BW / 2 + WALL / 2, (BY0 + BY1) / 2, WALL, D - 0.02)
    strata_wall(BW / 2 - WALL / 2, (BY0 + BY1) / 2, WALL, D - 0.02)
    box("insideBack", (0, BY1 - WALL - 0.03, (BZ - LID) / 2), (BW - 2 * WALL - 0.02, 0.06, -BZ - LID - 0.1), inside, 0.0)
    box("insideFloor", (0, (BY0 + BY1) / 2, BZ + 0.04), (BW - 2 * WALL - 0.02, D - 0.1, 0.08), inside, 0.0)
    box("insideL", (-BW / 2 + WALL + 0.03, (BY0 + BY1) / 2, (BZ - LID) / 2), (0.06, D - 0.2, -BZ - LID - 0.1), inside, 0.0)
    box("insideR", (BW / 2 - WALL - 0.03, (BY0 + BY1) / 2, (BZ - LID) / 2), (0.06, D - 0.2, -BZ - LID - 0.1), inside, 0.0)
    box("insideTop", (0, (BY0 + BY1) / 2, -LID - 0.11), (BW - 0.7, D - 0.3, 0.04), inside, 0.0)
    front = strata_wall(0, BY0 + WALL / 2, BW, WALL)
    for o in front:
        o.location = (o.location.x, o.location.y - BY0, o.location.z - BZ)
    O["front"] = kit.group("frontPanel", front, (0, BY0, BZ))
    box("plate", (0, (BY0 + BY1) / 2, BZ - 0.1), (BW + 0.3, D + 0.3, 0.2), M["baseA"], 0.06)

    # meadow details: tufts, a few stones, a little path
    for k in range(26):
        x, y = rng.uniform(-4.4, 4.4), rng.uniform(-3.1, 2.9)
        if math.hypot(x - YOU[0], y - YOU[1]) < 0.8 or math.hypot(x - FRIEND[0], y - FRIEND[1]) < 0.7:
            continue
        o = kit.ball("tuft", (x, y, 0.02), 1.0, M["leaf"], 12)
        o.scale = (rng.uniform(0.10, 0.18), rng.uniform(0.10, 0.16), rng.uniform(0.06, 0.1))
    stone = mat("stone", (0.70, 0.64, 0.56))
    for k in range(6):
        o = kit.ball("stone", (rng.uniform(-4.2, 4.2), rng.uniform(-3.0, 2.8), 0.02), 1.0, stone, 12)
        o.scale = (rng.uniform(0.1, 0.16), rng.uniform(0.08, 0.13), 0.07)
    for (x, y, s) in ((-3.7, 2.4, 0.9), (3.8, 2.3, 1.0), (-4.0, 0.6, 0.7)):
        box("trunk", (x, y, 0.3 * s), (0.16 * s, 0.16 * s, 0.6 * s), M["shelf"], 0.04)
        for dz, w in ((0.75, 0.62), (1.05, 0.46), (1.28, 0.28)):
            box("leafT", (x, y, dz * s), (w * s, w * s, 0.32 * s), M["leaf"], 0.09, rot=rng.uniform(0, 1))

    # ---- a rain cloud at the back ----
    cloud = mat("cloud", (0.62, 0.63, 0.66))
    cloud2 = mat("cloud2", (0.52, 0.53, 0.57))
    for k in range(13):
        x = -4.6 + 9.4 * k / 12 + rng.uniform(-0.2, 0.2)
        o = kit.ball("cloud", (x, 2.8 + rng.uniform(-0.2, 0.2), 4.35 + rng.uniform(-0.15, 0.35)), 1.0,
                     cloud if k % 2 else cloud2, 28)
        r = rng.uniform(0.55, 0.85)
        o.scale = (r, r * 0.8, r * 0.75)
        o.visible_shadow = False
    drop_m = mat("drop", (0.62, 0.76, 0.90))
    O["rain"] = []
    for (x, y, ph, s) in RAIN:
        o = kit.ball("rain", (x, y, 2.0), 0.04, drop_m, 10)
        o.visible_shadow = False
        O["rain"].append(o)

    # ---- the rainbows ----
    bmats = [mat(f"band{k}", c, emit=c, strength=0.08) for k, c in enumerate(BANDS)]
    R_OUT = D_YOU * TAN42
    O["ring_you"] = _ring("ringYou", bmats, R_OUT, R_OUT - 0.5, 0.16)
    O["ring_you"][0].location = C_YOU
    O["ring_fr"] = _ring("ringFr", bmats, R_OUT, R_OUT - 0.5, 0.16)
    O["ring_fr"][0].location = C_FR
    O["ring_pl"] = _ring("ringPl", bmats, D_PL * TAN42, D_PL * TAN42 - 0.36, 0.13, 36)
    O["R_OUT"] = R_OUT

    # ---- the Sun on its arm (front left, behind VOCÊ) ----
    sun_m = mat("sun", (0.98, 0.72, 0.18), emit=(1.0, 0.62, 0.12), strength=0.9, clay=0.2)
    ray_m = mat("sunray", (0.95, 0.55, 0.10), emit=(1.0, 0.5, 0.08), strength=0.35)
    O["sun"] = _sun("sun", SUN_R, sun_m, ray_m)
    O["sun"].location = SUN
    post = V((SUN.x, BY0 + 0.45, 0.0))
    kit.cyl("sunPost", (post.x, post.y, 0.06), 0.15, 0.12, M["baseB"], 20)
    v = SUN - post
    a_ = kit.cyl("sunArm", tuple(post + v * 0.5), 0.045, v.length, M["trim"], 12)
    a_.rotation_euler = v.to_track_quat("Z", "Y").to_euler()

    # ---- lines: the axis, the look line, the cone's spokes, rays in and out of the drop ----
    cream = mat("lineCream", (0.96, 0.92, 0.82), emit=(0.96, 0.92, 0.82), strength=0.25)
    gold = mat("lineGold", (1.0, 0.78, 0.30), emit=(1.0, 0.70, 0.25), strength=0.6, clay=0)
    O["axis"] = rod("axis", cream, 0.022)
    O["look"] = rod("look", gold, 0.04)
    O["spokes"] = [rod("spoke", gold, 0.026) for _ in range(16)]
    O["rin"] = rod("rayIn", gold, 0.045)
    O["rout"] = [rod("rayOut", m, 0.04) for m in (bmats[0], bmats[6])]
    O["pspokes"] = [rod("pspoke", gold, 0.018) for _ in range(12)]
    mark = mat("shadowMark", (0.96, 0.92, 0.82))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.025, location=(SHADOW.x, SHADOW.y, 0.02))
    O["smark"] = bpy.context.object
    O["smark"].data.materials.append(mark)
    O["cmark"] = kit.ball("centre", tuple(C_YOU), 0.09, cream, 20)
    O["drop"] = kit.ball("bigDrop", (0, 0, 0), 0.24, mat("bigDrop", (0.66, 0.80, 0.92), emit=(0.7, 0.85, 1.0),
                                                             strength=0.15), 32)

    # ---- people ----
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    bpy.ops.mesh.primitive_torus_add(major_radius=0.40, minor_radius=0.04, location=(0, 0, 0.02))
    ring = bpy.context.object
    ring.data.materials.append(M["accent_glow"])
    ring.parent = you["root"]
    O["you"] = you
    fr = kit.person(M, rng, shirt=M["shirt"][0])
    fr["size"] = FR_S
    O["fr"] = fr
    O["plane"] = _plane(M)
    O["plane"].scale = (1.3, 1.3, 1.3)
    for o in list(O["plane"].children) + [q for q, _ in O["ring_pl"][1]] + O["pspokes"]:
        o.visible_shadow = False             # the plane flies between the Sun and VOCÊ's ring: no smudges on it

    # ---- light: the Sun is one directional lamp along A; a soft fill from the front right ----
    key = M["_key"]
    key.data.energy, key.data.size = 260, 8.0
    key.location = (7, -12, 6)
    key.rotation_euler = (V((0, 0, 0.8)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("sunLamp", "SUN")
    d.energy, d.color, d.angle = 3.4, (1.0, 0.88, 0.70), math.radians(3.0)
    o = bpy.data.objects.new("sunLamp", d)
    sc.collection.objects.link(o)
    o.rotation_euler = A.to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("inside", "POINT")
    d.energy, d.color, d.shadow_soft_size = 0.0, (1.0, 0.9, 0.8), 1.5
    O["inlight"] = bpy.data.objects.new("inside", d)
    sc.collection.objects.link(O["inlight"])
    O["inlight"].location = (0.0, -1.8, -1.2)
    return sc, O


# ---------------------------------------------------------------------------------------------- posing
def cam(M, tgt, height, el, az, focus=None, dist=46.0):
    kit.aim(M, tgt, az=az, el=el, dist=dist, lens=36.0 * dist / height, focus=focus)
    M["_cam"].data.dof.aperture_fstop = 2.2


# shots: (target, frame height, elevation, azimuth)
WIDE = (V((0.12, 0.2, 1.0)), 10.6, 13.0, -96.0)
SUNV = (V((-1.25, -1.2, 0.85)), 8.0, 40.0, -100.0)
DROPV = (V((-0.45, -0.6, 1.45)), 7.8, 14.0, -96.0)
SIDEV = (V((-0.45, -0.2, 1.0)), 10.0, 22.0, -66.0)
CUTV = (V((0.25, 0.2, -0.35)), 9.8, 9.0, -94.0)
HIGH = (V((-0.2, 0.0, 2.3)), 10.8, 13.0, -96.0)
END_V = (V((0.9, 0.0, 1.05)), 11.2, 14.0, -96.0)


def shot(t):
    def mix(s0, s1, k):
        return (s0[0].lerp(s1[0], k), kit.lerp(s0[1], s1[1], k), kit.lerp(s0[2], s1[2], k), kit.lerp(s0[3], s1[3], k))
    s = mix(WIDE, SUNV, kit.ramp(t, T_SUN0, T_SUN1))
    s = mix(s, DROPV, kit.ramp(t, T_DROP0, T_DROP1))
    s = mix(s, SIDEV, kit.ramp(t, T_SIDE0, T_SIDE1))
    s = mix(s, CUTV, kit.ramp(t, T_CUT0, T_CUT1))
    s = mix(s, HIGH, kit.ramp(t, T_PL0, T_PL1))
    s = mix(s, END_V, kit.ramp(t, T_FR0, T_FR1))
    return s


def look_dir(theta, phi):
    """Unit vector from an eye: theta degrees off the axis A, towards ring angle phi."""
    q = (SIDE * math.sin(math.radians(phi)) + UP * math.cos(math.radians(phi)))
    th = math.radians(theta)
    return (A * math.cos(th) + q * math.sin(th)).normalized()


def to_ring_plane(eye, d, dist=D_YOU):
    """The point where a ray from the eye meets the ring's plane (dist along A)."""
    return eye + d * (dist / max(1e-4, d.dot(A)))


def plane_pos(t):
    x = kit.lerp(-8.0, PL_X1 - PL_V * 0.9, kit.ease((t - T_PL0) / (T_PR0 - T_PL0))) + PL_V * max(0.0, t - T_PR0 + 0.9)
    x += 1.6 * max(0.0, t - T_PX0) ** 2                  # and speeds away
    return V((x, PL_Y, PL_Z + 0.06 * math.sin(t * 1.6)))


def sweep(t):
    return 360.0 * kit.ramp(t, T_SW0, T_SW1) if t < T_SW1 + 0.01 else 360.0


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    pts = {}

    # ---- rain ----
    for o, (x, y, ph, s) in zip(O["rain"], RAIN):
        h = RAIN_TOP - 0.05
        z = RAIN_TOP - ((t * RAIN_V * s + ph * h) % h)
        k = min(1.0, (RAIN_TOP - z) / 0.25, z / 0.2)
        o.location = (x, y, z)
        o.scale = (k, k, k * 2.2)

    # ---- VOCÊ's ring: always there ----
    root, pieces = O["ring_you"]
    root.location = C_YOU

    # ---- the look line (hook and the drop beat) and the axis ----
    th = 42.0 * kit.ramp(t, T_L0, T_L1)
    th = kit.lerp(th, 0.0, kit.ramp(t, T_DOWN0, T_DOWN1))
    th = kit.lerp(th, 42.0, kit.ramp(t, T_RAYOUT + 0.3, T_RAYOUT + 2.0))
    look_s = 1.0 - kit.ramp(t, T_SIDE0 - 0.6, T_SIDE0)
    look_s *= 1.0 - kit.ramp(t, T_DROP0, T_DROP0 + 0.3) * (1.0 - kit.ramp(t, T_RAYOUT + 0.2, T_RAYOUT + 0.5))
    d = look_dir(th, PHI_DROP)
    end = to_ring_plane(EYE, d)
    place_rod(O["look"], EYE, end, look_s)
    ax_s = kit.ramp(t, T_DOWN0 - 0.4, T_DOWN0) * (1 - kit.ramp(t, T_PL0, T_PL0 + 0.5))
    place_rod(O["axis"], EYE, C_YOU, ax_s)
    ms = kit.pop(t, T_DOWN1 - 0.2, 0.35) * (1 - kit.ramp(t, T_PL0, T_PL0 + 0.5))
    O["smark"].scale = (ms, ms, ms)
    cs = kit.pop(t, T_FALL1, 0.35) * (1 - kit.ramp(t, T_UP0 - 0.3, T_UP0))
    O["cmark"].scale = (cs, cs, cs)
    pts["lookend"] = tuple(end)
    pts["eye"] = tuple(EYE)
    pts["shadow"] = (SHADOW.x, SHADOW.y, 0.08)
    pts["centre"] = tuple(C_YOU)
    R_OUT = O["R_OUT"]
    pts["arc"] = tuple(ring_pt(C_YOU, R_OUT + 0.25, 25.0))
    pts["arctop"] = tuple(ring_pt(C_YOU, R_OUT + 0.15, 0.0))
    pts["angle"] = tuple(EYE + look_dir(th * 0.5, PHI_DROP) * 1.1)

    # ---- the drop, and its rays ----
    pd = ring_pt(C_YOU, R_OUT - 0.035, PHI_DROP) - A * 0.16
    ds = kit.pop(t, T_DROP1 - 0.3, 0.4) * (1 - kit.ramp(t, T_SIDE0 - 0.4, T_SIDE0))
    O["drop"].location = pd
    w = 1 + 0.06 * math.sin(t * 3.0)
    O["drop"].scale = (ds * w, ds * w, ds * w * 1.05)
    rin = kit.ramp(t, T_RAYIN, T_RAYIN + 1.0) * (1 - kit.ramp(t, T_SIDE0 - 0.4, T_SIDE0))
    a0 = SUN + (pd - SUN).normalized() * (SUN_R + 0.1)
    place_rod(O["rin"], a0, a0.lerp(pd, rin), 1.0 if rin > 0.01 else 0.0)
    rout = kit.ramp(t, T_RAYOUT, T_RAYOUT + 1.0) * (1 - kit.ramp(t, T_SIDE0 - 0.4, T_SIDE0))
    for k, o in enumerate(O["rout"]):
        off = SIDE * (0.03 if k else -0.03)
        place_rod(o, pd + off, (pd + off).lerp(EYE, rout), 1.0 if rout > 0.01 else 0.0)
    pts["drop"] = tuple(pd)

    # ---- the sweep: one line around the axis, leaving spokes behind ----
    sw = sweep(t)
    on = kit.ramp(t, T_SW0 - 0.3, T_SW0) * (1 - kit.ramp(t, T_PL0, T_PL0 + 0.5))
    phi = PHI_SW0 + sw
    for k, o in enumerate(O["spokes"]):
        pk = PHI_SW0 + 360.0 * k / 16
        if sw >= 360.0 * k / 16 and on > 0:
            p = ring_pt(C_YOU, R_OUT - 0.035, pk)
            place_rod(o, EYE, p, on)
        else:
            o.scale = (0, 0, 0)
    # the moving line itself uses the "look" rod once the look beat is over
    if T_SW0 - 0.3 <= t < T_PL0 + 0.5:
        p = ring_pt(C_YOU, R_OUT - 0.035, phi)
        place_rod(O["look"], EYE, p, on * 1.3)
        pts["sweep"] = tuple(p)
    else:
        pts["sweep"] = tuple(ring_pt(C_YOU, R_OUT - 0.035, phi))

    # ---- the earth box opens ----
    fall = kit.ramp(t, T_FALL0, T_FALL1) * (1 - kit.ramp(t, T_UP0, T_UP1))
    k = fall
    if T_FALL0 < t < T_FALL1 + 0.3:                     # a little bounce as it lands
        k = fall + 0.03 * math.sin(math.pi * min(1.0, (t - T_FALL1) / 0.3)) * (t > T_FALL1)
    O["front"].rotation_euler.x = math.radians(90.0) * min(1.0, k)
    O["inlight"].data.energy = 60.0 * fall
    pts["below"] = tuple(ring_pt(C_YOU, R_OUT + 0.1, 180.0))
    pts["ground"] = (2.6, -2.2, 0.0)

    # ---- the plane and its ring ----
    pp = plane_pos(t)
    pv = kit.ramp(t, T_PL0, T_PL0 + 0.01)
    O["plane"].location = pp if t >= T_PL0 else V((-30, 0, 0))
    O["plane"].rotation_euler = (0.04 * math.sin(t * 1.3), 0, 0)
    O["plane"].scale = (1.3, 1.3, 1.3) if t < T_PX1 + 2.4 else (0, 0, 0)
    eye_pl = pp + V((0.52, -0.16, 0.065))
    proot, ppieces = O["ring_pl"]
    proot.location = eye_pl + A * D_PL
    pr = kit.ramp(t, T_PR0, T_PR1)
    out_ = kit.ramp(t, T_PX0, T_PX1)
    for o, ph in ppieces:
        u = ((ph - PHI_SW0) % 360.0) / 360.0
        s = kit.smooth((pr - u) / 0.06 + 1) if pr > 0 else 0.0
        s *= 1 - kit.smooth((out_ - (1 - u)) / 0.06 + 1) if out_ > 0 else 1
        o.scale = (s, s, s)
    pon = kit.ramp(t, T_PR0 - 0.4, T_PR0) * (1 - kit.ramp(t, T_PX0 - 0.6, T_PX0))
    for k, o in enumerate(O["pspokes"]):
        pk = PHI_SW0 + 360.0 * k / 12
        if pr * 360.0 >= 360.0 * k / 12 and pon > 0:
            place_rod(o, eye_pl, ring_pt(proot.location, D_PL * TAN42 - 0.03, pk), pon)
        else:
            o.scale = (0, 0, 0)
    pts["plane"] = tuple(pp + V((0, 0, 0.45)))
    pts["pring"] = tuple(ring_pt(proot.location, D_PL * TAN42 + 0.2, 30.0))
    pts["pbottom"] = tuple(ring_pt(proot.location, D_PL * TAN42 + 0.15, 180.0))

    # ---- the friend and the friend's ring ----
    froot, fpieces = O["ring_fr"]
    fr_s = kit.pop(t, T_FR0, 0.35)
    fr_r = kit.ramp(t, T_FR0 + 0.3, T_FR1)
    for o, ph in fpieces:
        u = ((ph - PHI_SW0) % 360.0) / 360.0
        s = kit.smooth((fr_r - u) / 0.06 + 1) if fr_r > 0 else 0.0
        o.scale = (s, s, s)
    fh = A.to_2d().normalized()
    fang = math.atan2(fh.y, fh.x) - 0.9
    kit.pose_person(O["fr"], (FRIEND[0], FRIEND[1], 0.03), (math.cos(fang), math.sin(fang)), False, t, fr_s)
    pts["friend"] = (FRIEND[0], FRIEND[1], 0.03 + 1.85 * FR_S)
    pts["fring"] = tuple(ring_pt(C_FR, R_OUT + 0.2, 38.0))
    pts["yring"] = tuple(ring_pt(C_YOU, R_OUT + 0.2, -12.0))

    # ---- VOCÊ ----
    you = O["you"]
    toward = math.atan2(A.y, A.x)                        # facing the rainbow
    front = -math.pi / 2 + 0.55                          # three-quarter to the camera
    ang = kit.lerp(front, toward - 0.7, kit.ramp(t, T_L0, T_L1 - 0.8))
    ang = kit.lerp(ang, front + 0.3, kit.ramp(t, T_SUN0, T_SUN1) * (1 - kit.ramp(t, T_DOWN1, T_DOWN1 + 0.8)))
    ang = kit.lerp(ang, toward - 0.55, kit.ramp(t, T_SIDE0, T_SIDE1))
    ang = kit.lerp(ang, front, kit.ramp(t, T_CHEER - 0.6, T_CHEER))
    cheer = kit.ramp(t, T_CHEER, T_CHEER + 0.3) * (1 - kit.ramp(t, T_CARD - 0.4, T_CARD))
    hop = 0.10 * abs(math.sin((t - T_CHEER) * 6.5)) * cheer
    hop += 0.08 * math.sin(math.pi * min(1.0, max(0.0, (t - T_L1) / 0.3))) * (t > T_L1) * (t < T_L1 + 0.3)
    kit.pose_person(you, (YOU[0], YOU[1], 0.03 + hop), (math.cos(ang), math.sin(ang)), False, t, 1.0,
                    arms_up=cheer > 0.5)
    you["parts"]["arrow"].scale = (1 - kit.ramp(t, T_CARD - 0.4, T_CARD),) * 3
    pts["you"] = (YOU[0], YOU[1], 0.03 + hop + 1.95 * YOU_S)
    pts["sun"] = tuple(SUN + V((0, 0, SUN_R + 0.4)))

    # ---- camera ----
    tgt, h, el, az = shot(t)
    cam(M, tgt, h, el, az, focus=(tgt.x, tgt.y, tgt.z))

    # numbers for the overlay
    ang_read = th
    if T_SW0 - 0.3 <= t:
        ang_read = 42.0
    return {"pts": pts, "ang": round(ang_read, 2), "sweep": round(sw, 2), "pring": round(pr * 360.0, 2),
            "fall": round(fall, 3), "real": round(angle_from_axis(EYE, ring_pt(C_YOU, R_OUT, 0.0)), 2)}


if __name__ == "__main__":
    kit.run(build, pose, N)

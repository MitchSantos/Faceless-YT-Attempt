"""CuboLab: "Por que a Lua mostra sempre o mesmo lado?" (a clay orrery on the desk: a clay Earth with VOCÊ standing
on its north pole, a clay Moon on a turning arm with a teal smiley painted on its near face, a clay Sun on a post).

Facts shown: the Moon spins once each time it goes around Earth (about 27 days), so it always shows us the same
face: rotação sincronizada (tidal locking). The "dark side" is not dark: it gets sunlight like the rest (all of it
when the Moon is between Earth and the Sun, at new moon); we just never see it from Earth. Over time we see about
59% of the surface because of a small wobble.
The spin is really synced in the model: the Moon's world spin equals its orbit angle (one full turn per orbit, the
smiley always points at Earth's centre), except in the "what if it did not spin" beat, where the spin is frozen and
then catches up. The sunlight is one directional lamp in the orbit plane (from the clay Sun, along +x), so the
lit halves are geometrically right: the near face is lit at full moon (Moon at +x) and the far side at new moon
(Moon at -x, between Earth and the Sun). Earth and Moon do not shadow each other (no eclipses every month).
The near half of the Moon is cream and the far half ("as costas") a cooler grey, so the halves read at a glance.
Everything is a pure function of the frame index (the orbit angle is precomputed at import).
    python tools/explainer/lado.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- timing (keep in step with lado_overlay.py) ----
T_WIDE0, T_WIDE1 = 2.6, 4.4               # hook -> the whole orbit
T_ORB1 = 13.0                             # one orbit done: about 27 days
T_EV0, T_EV1 = 13.2, 14.8                 # camera to VOCÊ's view of the Moon
T_LIB0, T_LIB1 = 15.0, 20.2               # the small wobble
T_W2_0, T_W2_1 = 20.4, 21.9               # back to the wide view
T_NEW = 24.2                              # the Moon is between Earth and the Sun (new moon)
T_DK0, T_DK1 = 23.6, 25.4                 # camera to the Sun's side: the far side in sunlight
T_TOP0, T_TOP1 = 28.6, 30.2               # camera up for the "what if it did not spin" beat
T_F0, T_F1 = 30.6, 33.8                   # frozen spin, half an orbit
T_C0, T_C1 = 35.0, 36.0                   # the spin catches up
T_SYNC = 39.4                             # one full orbit and one full spin since T_F0
T_CARD = 40.5

# ---- layout ----
ZE, RE = 2.1, 1.05                        # Earth centre height and radius
RM = 0.62                                 # Moon radius
RO = 2.65                                 # orbit radius (not to scale)
ZA = 0.45                                 # arm height
SUN = V((-6.2, 0.0, ZE))                  # the clay Sun (sunlight runs along +x)
RS = 0.72
BASE_R = 3.7
YOU_S = 1.15
POLE = ZE + RE - 0.035

# ---- the orbit angle (degrees), smoothed piecewise-linear keys ----
KEYS = [(0.0, 35.0), (2.6, 42.0), (T_ORB1, 395.0), (20.6, 400.0), (T_NEW, 540.0), (28.4, 540.2), (T_F0, 544.0), (T_F1, 724.0),
        (T_C1, 727.0), (T_SYNC, 904.0), (END + 1.0, 925.0)]


def _raw(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _thetas():
    w = 10
    raw = [_raw((j - w) / FPS) for j in range(N + 2 * w + 2)]
    return [sum(raw[i:i + 2 * w + 1]) / (2 * w + 1) for i in range(N + 1)]


THETA = _thetas()
TH_F0 = THETA[int(round(T_F0 * FPS))]


def theta(i):
    return THETA[min(max(i, 0), N)]


def spin(i):
    """The Moon's spin in the world (degrees). Synced: equal to the orbit angle."""
    t, th = i / FPS, theta(i)
    if t < T_F0:
        return th
    if t < T_C0:
        return TH_F0
    return kit.lerp(TH_F0, th, kit.ramp(t, T_C0, T_C1))


def libration(t):
    """The small wobble (degrees, longitude and latitude), only in its beat."""
    env = kit.ramp(t, T_LIB0, T_LIB0 + 0.7) * (1 - kit.ramp(t, T_LIB1 - 0.6, T_LIB1))
    u = t - T_LIB0
    return 11.0 * env * math.sin(2 * math.pi * u / 2.6), 8.0 * env * math.sin(2 * math.pi * u / 3.3 + 0.8)


def _curve(name, pts, depth, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = depth, 4, True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    return o


def _on_moon(u, w, lift=0.012):
    """A point on the Moon's near face (local -x), u across (+y), w up (+z)."""
    return tuple(V((-RM, u, w)).normalized() * (RM + lift))


def _light(sc, name, kind, en, col, loc, tgt, size=1.0):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = en, col
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def _exclude(light, objs, kind):
    c = bpy.data.collections.new(light.name + "_" + kind)
    for o in objs:
        c.objects.link(o)
    for it in c.collection_objects:
        it.light_linking.link_state = "EXCLUDE"
    if kind == "blocker":
        light.light_linking.blocker_collection = c
    else:
        light.light_linking.receiver_collection = c


def build():
    rng = random.Random(60)
    sc, M = kit.start("B")
    night_m = mat("nightWall", (0.06, 0.08, 0.17), 0.9, clay=0)
    star_m = mat("star", (1.0, 0.95, 0.82), emit=(1.0, 0.93, 0.78), strength=3.0, clay=0)
    moon_m = mat("moon", (0.93, 0.90, 0.80))
    back_m = mat("moonBack", (0.62, 0.63, 0.66))
    crater_m = mat("crater", (0.70, 0.68, 0.62))
    crater2_m = mat("crater2", (0.50, 0.51, 0.54))
    sea_m = mat("sea", (0.17, 0.40, 0.58))
    land = [mat("land0", (0.36, 0.56, 0.28)), mat("land1", (0.50, 0.58, 0.28)), mat("land2", (0.78, 0.66, 0.40))]
    sun_m = mat("sun", (0.95, 0.42, 0.07), emit=(1.0, 0.42, 0.05), strength=0.55)
    ray_m = mat("sunRay", (0.95, 0.55, 0.10), emit=(1.0, 0.50, 0.06), strength=0.35)

    # the far wall (space) and its stars
    box("backwall", (0, 7.5, 10), (90, 0.4, 40), night_m, 0.0)
    for k in range(150):
        kit.ball("star", (rng.uniform(-16, 16), 7.25, rng.uniform(0.5, 13.0)), rng.uniform(0.02, 0.045), star_m, 8)
    # the orrery's round base, the orbit groove and 27 day dots
    kit.cyl("base", (0, 0, -0.62 + 0.27), BASE_R, 0.54, M["baseA"], 96)
    kit.cyl("plate", (0, 0, -0.06), BASE_R - 0.15, 0.12, M["baseB"], 96)
    bpy.ops.mesh.primitive_torus_add(major_radius=RO, minor_radius=0.035, major_segments=128, minor_segments=8,
                                     location=(0, 0, 0.0))
    groove = bpy.context.object
    groove.data.materials.append(M["shelf"])
    for p in groove.data.polygons:
        p.use_smooth = True
    for k in range(27):
        a = math.radians(35.0 + k * 360.0 / 27)
        d = kit.ball("dayDot", (RO * math.cos(a) * 1.07, RO * math.sin(a) * 1.07, 0.0), 0.075, M["trim"], 12)
        d.scale = (1, 1, 0.55)
    # the central post and the Earth
    kit.cyl("post", (0, 0, (ZE - RE + 0.15) / 2), 0.17, ZE - RE + 0.15, M["dark"], 24)
    earth = [kit.ball("earth", (0, 0, 0), RE, sea_m, 64)]
    for ci, (lon, lat, n) in enumerate([(0.3, 0.15, 4), (1.4, 0.5, 4), (2.4, -0.3, 3), (3.4, 0.35, 5),
                                        (4.4, -0.45, 3), (5.3, 0.4, 3)]):
        for k in range(n):
            lo = lon + (rng.uniform(-0.3, 0.3) if k else 0.0)
            la = lat + (rng.uniform(-0.3, 0.3) if k else 0.0)
            p = V((math.sin(lo) * math.cos(la), -math.cos(lo) * math.cos(la), math.sin(la))) * (RE - 0.06)
            o = kit.ball("land", tuple(p), 1.0, land[(ci + (k == 2)) % 3], 20)
            o.scale = (rng.uniform(0.22, 0.32), rng.uniform(0.2, 0.3), 0.14)
            o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
            earth.append(o)
    for sz in (1, -1):
        o = kit.ball("ice", (0, 0, sz * (RE - 0.09)), 1.0, M["white"], 24)
        o.scale = (0.46, 0.46, 0.17)
        earth.append(o)
    kit.group("earthG", earth, (0, 0, ZE))
    # the arm and the Moon
    arm_parts = [kit.cyl("hub", (0, 0, ZA), 0.34, 0.2, M["shelf"], 32),
                 box("arm", (RO / 2 + 0.1, 0, ZA), (RO - 0.2, 0.17, 0.15), M["shelf"], 0.05),
                 kit.cyl("mpost", (RO, 0, (ZA + ZE - RM + 0.06) / 2), 0.07, ZE - RM + 0.06 - ZA, M["dark"], 16),
                 kit.cyl("mcup", (RO, 0, ZE - RM + 0.02), 0.16, 0.08, M["shelf"], 24)]
    ball = kit.ball("moonBall", (0, 0, 0), RM, moon_m, 64)
    ball.data.materials.append(back_m)
    for p in ball.data.polygons:
        p.material_index = 1 if p.center.x > 0 else 0
    moon = [ball]
    for (u, w, r, far) in ((0.30, 0.38, 0.11, 0), (-0.36, 0.30, 0.09, 0), (0.40, -0.36, 0.08, 0),
                           (-0.42, -0.30, 0.10, 0), (0.05, 0.50, 0.07, 0),
                           (0.0, 0.1, 0.20, 1), (0.40, 0.35, 0.12, 1), (-0.35, -0.25, 0.15, 1),
                           (0.30, -0.40, 0.09, 1), (-0.45, 0.30, 0.10, 1), (0.1, -0.5, 0.08, 1)):
        p = V((RM * (1 if far else -1), u, w)).normalized() * (RM - 0.02)
        c = kit.ball("crater", tuple(p), r, crater2_m if far else crater_m, 16)
        c.rotation_euler = p.to_track_quat("Z", "Y").to_euler()
        c.scale = (1.0, 1.0, 0.28)
        moon.append(c)
    bpy.ops.mesh.primitive_torus_add(major_radius=RM + 0.004, minor_radius=0.018, major_segments=96,
                                     minor_segments=6, location=(0, 0, 0), rotation=(0, math.pi / 2, 0))
    seam = bpy.context.object
    seam.data.materials.append(M["dark"])
    moon.append(seam)
    # the bold smiley on the near face
    smile = [_on_moon(0.33 * math.cos(math.radians(a)), 0.03 + 0.33 * math.sin(math.radians(a)))
             for a in range(200, 341, 20)]
    moon.append(_curve("smile", smile, 0.06, M["accent"]))
    for su in (-1, 1):
        moon.append(_curve("eye", [_on_moon(su * 0.17, 0.13), _on_moon(su * 0.17, 0.21), _on_moon(su * 0.17, 0.29)],
                           0.065, M["accent"]))
    pivot = kit.group("moonPivot", moon, (RO, 0, ZE))
    arm = kit.group("armRoot", arm_parts + [pivot])
    # the clay Sun on its post
    sun = [kit.ball("sunBall", (0, 0, 0), RS, sun_m, 48)]
    for k in range(10):
        a = k * 2 * math.pi / 10
        r = box("ray", (0, 0, 0), (0.12, 0.12, 0.34), ray_m, 0.05)
        r.location = (0, math.cos(a) * (RS + 0.28), math.sin(a) * (RS + 0.28))
        r.rotation_euler = (a - math.pi / 2, 0, 0)
        sun.append(r)
    sun_g = kit.group("sun", sun, tuple(SUN))
    kit.cyl("sunPost", (SUN.x, SUN.y, (-0.62 + SUN.z - RS) / 2), 0.08, SUN.z - RS + 0.62, M["dark"], 16)
    kit.cyl("sunFoot", (SUN.x, SUN.y, -0.56), 0.45, 0.12, M["baseA"], 32)
    # VOCÊ on the north pole
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    # ---- light: sunlight along +x in the orbit plane; the desk lamp is a soft fill that skips the Moon
    sunl = _light(sc, "sunlight", "SUN", 5.0, (1.0, 0.92, 0.80), tuple(SUN), tuple(SUN + V((1, 0, 0))))
    sunl.data.angle = math.radians(4.0)
    key = M["_key"]
    key.location = (-5, -10, 12)
    key.data.energy, key.data.size = 520, 8.0
    key.rotation_euler = (V((0, 0, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    moon_objs = [o for o in moon] + [ball]
    _exclude(sunl, list(dict.fromkeys(earth + moon_objs + sun)), "blocker")
    _exclude(key, list(dict.fromkeys(moon_objs)), "receiver")
    return sc, dict(M=M, arm=arm, pivot=pivot, you=you, sun=sun_g)


def cam(M, tgt, height, el, az, focus=None, dist=46.0):
    kit.aim(M, tgt, az=az, el=el, dist=dist, lens=36.0 * dist / height, focus=focus)
    M["_cam"].data.dof.aperture_fstop = 2.4


# shots: (target, frame height, elevation, azimuth)
HOOK = (V((0.8, -0.1, 3.05)), 7.2, 18.0, -100.0)
WIDE = (V((-0.1, 0.0, 0.9)), 11.6, 38.0, -100.0)
EARTHV = (V((1.2, 0.8, 3.1)), 6.0, 32.0, -117.0)
DARK = (V((-2.35, 0.0, 2.75)), 7.3, 14.0, -160.0)
TOP = (V((0.0, 0.0, 1.5)), 11.9, 62.0, -58.0)


def shot(t):
    def mix(s0, s1, k):
        return (s0[0].lerp(s1[0], k), kit.lerp(s0[1], s1[1], k), kit.lerp(s0[2], s1[2], k), kit.lerp(s0[3], s1[3], k))
    s = mix(HOOK, WIDE, kit.ramp(t, T_WIDE0, T_WIDE1))
    s = mix(s, EARTHV, kit.ramp(t, T_EV0, T_EV1))
    s = mix(s, WIDE, kit.ramp(t, T_W2_0, T_W2_1))
    s = mix(s, DARK, kit.ramp(t, T_DK0, T_DK1))
    s = mix(s, TOP, kit.ramp(t, T_TOP0, T_TOP1))
    return s


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    th, sp = theta(i), spin(i)
    lon, lat = libration(t)
    O["arm"].rotation_euler = (0, 0, math.radians(th))
    O["pivot"].rotation_euler = (0, math.radians(lat), math.radians(sp - th + lon))
    O["sun"].rotation_euler = (math.radians(6.0 * t), 0, 0)
    a = math.radians(th)
    mc = V((RO * math.cos(a), RO * math.sin(a), ZE))
    # VOCÊ watches the Moon, turned partly toward the camera so the face reads
    tgt, h, el, az = shot(t)
    to_moon = V((mc.x, mc.y, 0)).normalized()
    to_cam = V((math.cos(math.radians(az)), math.sin(math.radians(az)), 0))
    wcam = 0.9 if t < T_EV0 or t > T_W2_0 else 0.25
    hd = (to_moon + to_cam * wcam).normalized()
    shock = kit.ramp(t, T_F1 - 0.2, T_F1 + 0.1) * (1 - kit.ramp(t, T_C0 - 0.2, T_C0 + 0.2))
    cheer = kit.ramp(t, T_SYNC - 0.6, T_SYNC - 0.3) * (1 - kit.ramp(t, T_CARD + 0.8, T_CARD + 1.1))
    hop = 0.10 * abs(math.sin((t - T_SYNC) * 6.5)) * cheer
    kit.pose_person(O["you"], (0, 0, POLE + hop), (hd.x, hd.y), False, t, 1.0, squint=shock > 0.5,
                    arms_up=shock > 0.5 or cheer > 0.5)
    cam(M, tgt, h, el, az, focus=(tgt.x, tgt.y, tgt.z))
    # numbers for the overlay
    far = V((math.cos(a), math.sin(a), 0))
    lit_far = math.degrees(math.acos(max(-1.0, min(1.0, far.dot(V((-1, 0, 0)))))))
    lit_far = 100.0 * (1 - lit_far / 180.0)
    days = 27.0 * (th - THETA[0]) / 360.0
    orb = th - TH_F0
    spn = sp - TH_F0
    s_a = math.radians(sp + lon)
    near_pt = mc + V((-math.cos(s_a), -math.sin(s_a), 0)) * (RM + 0.25)
    far_pt = mc + V((math.cos(s_a), math.sin(s_a), 0)) * (RM * 0.5) + V((0, 0, RM + 0.3))
    pts = {"you": (0, 0, POLE + hop + 1.95 * YOU_S), "moon": tuple(mc + V((0, 0, RM + 0.35))),
           "near": tuple(near_pt), "far": tuple(far_pt), "sun": tuple(SUN + V((0, 0, RS + 0.55))),
           "earth": (0, 0, ZE - RE - 0.25), "moonc": tuple(mc),
           "head": (0, 0, POLE + hop + 0.95 * YOU_S)}
    return {"pts": pts, "days": round(days, 3), "lit": round(lit_far, 2), "orb": round(orb, 2), "spin": round(spn, 2),
            "theta": round(th, 3), "spin_w": round(sp, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

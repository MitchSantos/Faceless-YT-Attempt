"""CuboLab: "E se a Terra parasse de girar?" (clay globe on a stand, with a street diorama in front of it).

The diorama is "a city on the equator" (the teal pin on the globe). The ground there moves east at about
1,670 km/h. Beats: hook (the stop, in slow motion), rewind, the spin and its numbers, the sudden stop (everything
loose keeps going east, the house stays), the poles (speed about 0), rewind, the gentle version (a planet that
stays stopped: one day-night cycle per year, shown with a clay sun on an orrery arm and a night cap on the globe),
and the good news (it only slows down, about 2 ms per century, because of the Moon).
    python tools/explainer/girar.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
END = 46.0
N = int(END * FPS)
T_REW0, T_SPIN, T_STOP, T_REW1, T_BACK = 2.6, 3.8, 14.6, 22.9, 24.1
T_Y0, T_ORB0, T_ORB1, T_GOOD, T_GO, T_MOON, T_CARD = 24.3, 25.3, 33.3, 33.6, 33.6, 35.8, 41.0
R, GY, GZ = 1.7, 1.3, 4.45                 # globe radius, its y, its centre height
G0 = 0.33                                 # the diorama's ground level
ARM_Z, SUN_R, MOON_R = 2.58, 3.0, 2.6
REVS = 3
G_SPIN = 0.5 + (T_STOP - T_SPIN - 1.0)    # see _g()
OMEGA = 2 * math.pi * REVS / G_SPIN       # rad/s: the globe lands on a whole turn at T_STOP
SMAX = 5.5
# the loose people: (x, y, speed, tumble rate, bounce, bounce period, delay)
YOU = (0.6, -1.5, 1.40, 4.3, 0.75, 0.95, 0.0)
OTHERS = [(-0.35, -1.35, 1.55, 5.0, 0.55, 0.80, 0.30), (1.5, -1.55, 1.25, 3.8, 0.60, 0.90, 0.05),
          (2.4, -1.05, 1.15, 4.6, 0.50, 0.75, 0.0)]
CAR = (-1.05, -2.3, 1.70, 2.7, 0.55, 1.0, 0.10)
BALL = (1.05, -2.0, 2.1)
POND = (-2.4, -1.2)
HOUSE, TREE = (-0.75, -0.85), (1.85, -0.8)


def _g(u):
    """Integral of a 1-second ease-in: the spin starts gently, then runs at constant speed."""
    if u <= 0:
        return 0.0
    return u ** 3 - u ** 4 / 2 if u < 1 else 0.5 + (u - 1)


def theta(t):
    """Globe angle (radians, eastward). It is exactly a whole turn whenever the globe is stopped."""
    if t < T_REW0:
        return 0.0
    if t < T_SPIN:
        return -2 * math.pi * kit.smooth((t - T_REW0) / (T_SPIN - T_REW0))
    if t < T_STOP:
        return OMEGA * _g(t - T_SPIN)
    if t < T_GO:
        return 0.0
    return OMEGA * _g(t - T_GO)


def ground_kmh(t):
    if T_SPIN <= t < T_STOP:
        return 1670.0 * kit.smooth(t - T_SPIN)
    if t >= T_GO:
        return 1670.0 * kit.smooth(t - T_GO)
    return 0.0


def fling(t):
    """Seconds of 'everything keeps going east' to show at time t (0 = everybody at home)."""
    if t < T_REW0:
        return 0.55 + 0.13 * t                       # the hook: already flying, in slow motion
    if t < T_SPIN:
        return (0.55 + 0.13 * T_REW0) * (1 - kit.smooth((t - T_REW0) / (T_SPIN - T_REW0)))
    if t < T_STOP:
        return 0.0
    if t < T_REW1:
        return min(t - T_STOP, SMAX)
    if t < T_BACK:
        return SMAX * (1 - kit.smooth((t - T_REW1) / (T_BACK - T_REW1)))
    return 0.0


def year(t):
    """Fraction of the year gone in the 'stays stopped' beat (0..1)."""
    return kit.smooth((t - T_ORB0) / (T_ORB1 - T_ORB0))


def sun_angle(t):
    """Where the clay sun is around the globe: starts on the left, passes in front, right, then behind."""
    return math.pi + 2 * math.pi * year(t)


def daylight(t):
    """1 = the city (front of the globe) is in sunlight, 0 = night."""
    k = kit.ramp(t, T_ORB0, T_ORB0 + 0.8) * (1 - kit.ramp(t, T_ORB1 - 0.1, T_ORB1 + 0.8))
    d = kit.smooth((-math.sin(sun_angle(t)) + 0.22) / 0.44)
    return kit.lerp(1.0, d, k)


def ground(x):
    """Ground height under x: the diorama, then down to the desk past its right edge."""
    return G0 - 0.95 * kit.smooth((x - 3.2) / 1.3)


def _hemisphere(name, r, m):
    """Half a sphere shell (the +x half): the night side."""
    import bmesh
    me = kit.bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -1e-4], context="VERTS")
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    o = kit.bpy.data.objects.new(name, me)
    kit.bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def _on_globe(lon, lat, r):
    """Local position on the globe (lon 0 = facing the camera when the globe angle is 0)."""
    return V((math.sin(lon) * math.cos(lat) * r, -math.cos(lon) * math.cos(lat) * r, math.sin(lat) * r))


def build():
    rng = random.Random(11)
    sc, M = kit.start("B")
    kit.slab(M, 7.4, 5.9, top=M["floor"][0])
    box("backwall", (0, 5.2, 12), (90, 0.4, 44), mat("backwall", (0.30, 0.25, 0.24)), 0.0)
    # ---- the globe on its stand
    sea = mat("sea", (0.17, 0.40, 0.58))
    land = [mat("land0", (0.36, 0.56, 0.28)), mat("land1", (0.50, 0.58, 0.28)), mat("land2", (0.78, 0.66, 0.40))]
    kit.cyl("foot", (0, GY, 0.13), 1.05, 0.2, M["baseA"], 48)
    kit.cyl("column", (0, GY, 1.4), 0.26, 2.4, M["baseA"], 24)
    kit.cyl("cup", (0, GY, GZ - R + 0.02), 0.62, 0.2, M["baseB"], 32)
    globe = kit.ball("globe", (0, GY, GZ), R, sea, 64)
    bits = []
    conts = [(0.0, 0.05, 5), (1.25, 0.55, 5), (2.2, -0.25, 4), (3.3, 0.35, 6), (4.3, -0.45, 4), (5.2, 0.5, 4),
             (5.55, -0.1, 3)]
    for ci, (lon, lat, n) in enumerate(conts):
        for k in range(n):
            lo = lon + (rng.uniform(-0.30, 0.30) if k else 0.0)
            la = lat + (rng.uniform(-0.30, 0.30) if k else 0.0)
            p = _on_globe(lo, la, R - 0.07)
            a, b = rng.uniform(0.27, 0.43), rng.uniform(0.25, 0.40)
            o = kit.ball("land", p, 1.0, land[(ci + (k == 2)) % 3], 20)
            o.scale = (a, b, 0.17)
            o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
            o.rotation_euler.rotate_axis("Z", rng.uniform(0, 3))
            bits.append(o)
    for sz in (1, -1):                                         # ice at the poles
        o = kit.ball("ice", (0, 0, sz * (R - 0.10)), 1.0, M["white"], 24)
        o.scale = (0.55, 0.55, 0.2)
        bits.append(o)
    pin = kit.ball("pin", _on_globe(0, 0, R + 0.26), 0.15, M["accent_glow"], 16)
    stem = kit.cyl("pinStem", _on_globe(0, 0, R + 0.10), 0.04, 0.3, M["accent"], 8, (math.pi / 2, 0, 0))
    for o in bits + [pin, stem]:
        o.parent = globe
    polar = kit.person(M, rng, shirt=M["shirt"][5])
    polar["size"] = 0.55
    box("flagPole", (0.34, GY + 0.1, GZ + R + 0.42), (0.04, 0.04, 0.7), M["trim"], 0.015)
    box("flag", (0.50, GY + 0.1, GZ + R + 0.66), (0.3, 0.03, 0.2), M["red"], 0.02)
    night = _hemisphere("night", R + 0.13, mat("night", (0.035, 0.05, 0.13), 0.9))
    night.location = (0, GY, GZ)
    # ---- the orrery arms: a clay sun and a clay moon
    arms = {}
    for name, rad, br, m, top in (("sun", SUN_R, 0.42, M["glow"], GZ), ("moon", MOON_R, 0.27, M["white"], GZ + 0.5)):
        parts = [kit.cyl(name + "Collar", (0, 0, 0), 0.37, 0.13, M["trim"], 24),
                 box(name + "Rod", (rad / 2, 0, 0), (rad, 0.07, 0.07), M["trim"], 0.025),
                 box(name + "Up", (rad, 0, (top - ARM_Z) / 2), (0.07, 0.07, top - ARM_Z), M["trim"], 0.025),
                 kit.ball(name, (rad, 0, top - ARM_Z), br, m, 32)]
        arms[name] = kit.group(name + "Arm", parts, (0, GY, ARM_Z + (0.0 if name == "sun" else -0.15)))
    # ---- the diorama: a street in a city on the equator
    grass = mat("grass", (0.42, 0.58, 0.30))
    box("dioBase", (0, -1.55, 0.18), (6.4, 2.5, 0.3), grass, 0.06)
    box("road", (0, -2.3, 0.335), (6.4, 0.85, 0.03), mat("road", (0.27, 0.24, 0.23)), 0.012)
    for k in range(6):
        box("dash", (-2.7 + k * 1.08, -2.3, 0.352), (0.42, 0.07, 0.012), M["trim"], 0.004)
    box("walk", (0.9, -1.48, 0.335), (4.6, 0.62, 0.03), M["floor"][1], 0.012)
    hx, hy = HOUSE
    hparts = [box("house", (0, 0, 0.55), (1.25, 0.9, 1.1), M["white"], 0.06),
              box("roof", (0, 0, 1.24), (1.45, 1.1, 0.34), M["red"], 0.10),
              box("door", (-0.28, -0.46, 0.33), (0.3, 0.04, 0.62), M["shelf"], 0.02),
              box("win", (0.28, -0.46, 0.62), (0.36, 0.04, 0.36), M["glow"], 0.02)]
    house = kit.group("house", hparts, (hx, hy, G0))
    tx, ty = TREE
    tparts = [box("trunk", (0, 0, 0.4), (0.2, 0.2, 0.8), M["shelf"], 0.05)]
    for dz, s in ((0.95, 0.9), (1.32, 0.68), (1.62, 0.42)):
        tparts.append(box("leaf", (0, 0, dz), (s, s, 0.36), M["leaf"], 0.11, rot=rng.uniform(0, 1)))
    tree = kit.group("tree", tparts, (tx, ty, G0))
    leaves = [box("looseLeaf", (0, 0, 0), (0.2, 0.2, 0.09), M["leaf"], 0.03) for _ in range(5)]
    px, py = POND
    box("pondBed", (px, py, 0.335), (1.24, 1.24, 0.03), mat("sand", (0.74, 0.62, 0.42)), 0.012)
    water_m = mat("water", (0.16, 0.46, 0.68), 0.5)
    water = box("water", (px, py, 0.36), (1.1, 1.1, 0.05), water_m, 0.02)
    wave = kit.group("wave", [box("waveBody", (0, 0, 0), (0.95, 0.75, 0.5), water_m, 0.2),
                              box("foam", (0.2, 0, 0.26), (0.5, 0.6, 0.14), M["white"], 0.06)])
    drops = [kit.ball("drop", (0, 0, 0), 0.09 + 0.012 * (k % 4), water_m, 12) for k in range(7)]
    car_m = mat("car", (0.85, 0.60, 0.16))
    cparts = [box("carBody", (0, 0, 0), (1.1, 0.56, 0.28), car_m, 0.08),
              box("carTop", (-0.06, 0, 0.25), (0.56, 0.5, 0.24), car_m, 0.08),
              box("carWin", (-0.06, -0.255, 0.26), (0.42, 0.02, 0.14), M["dark"], 0.01),
              box("carLamp", (0.555, -0.14, 0.02), (0.02, 0.12, 0.09), M["glow"], 0.008)]
    for sx in (-0.33, 0.33):
        for sy in (-0.27, 0.27):
            cparts.append(kit.cyl("wheel", (sx, sy, -0.14), 0.14, 0.1, M["dark"], 16, (math.pi / 2, 0, 0)))
    car = kit.group("car", cparts)
    ball = kit.ball("toyBall", (0, 0, 0), 0.13, M["red"], 16)
    you = kit.person(M, rng, you=True)
    you["size"] = 1.15
    others = [kit.person(M, rng, shirt=M["shirt"][k]) for k in (3, 2, 6)]
    # ---- light
    key = M["_key"]
    key.location = (-8, -12, 15)
    key.data.size = 7.0
    key.rotation_euler = (V((0, 0, 3.0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    lights = {}
    for name, en, col, loc, tgt in (("fill", 500, (1.0, 0.9, 0.8), (3, -11, 2.5), (0, -1.5, 0.8)),
                                    ("moonlight", 0, (0.45, 0.6, 1.0), (7, -10, 12), (0, 0, 3.0))):
        d = kit.bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, col, 5.0
        o = kit.bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
        lights[name] = o
    return sc, dict(M=M, globe=globe, night=night, arms=arms, polar=polar, house=house, tree=tree, leaves=leaves,
                    water=water, wave=wave, drops=drops, car=car, ball=ball, you=you, others=others, lights=lights)


def _tumble(r, spec, s, t, you=False, asleep=False, cheer=0.0):
    """Pose one diorama person: at home (s = 0) or thrown east (s > 0)."""
    x0, y, vel, w, bounce, period, delay = spec
    u = s - delay
    if u <= 0:
        sway = 0.25 * math.sin(t * 0.9 + x0 * 3)
        hop = 0.16 * abs(math.sin(t * 6.5)) * cheer
        kit.pose_person(r, (x0, y, G0 + hop), (sway, -1.0), False, t, 1.0, squint=asleep, arms_up=cheer > 0.3)
        return (x0, y, G0 + hop)
    kit.pose_person(r, (x0, y, G0), (0.0, -1.0), False, t, 1.0, squint=not you, arms_up=True)
    k = r["size"]
    h = 0.52 * k
    x = x0 + vel * u
    th = w * (u - 0.1 * (1 - math.exp(-u / 0.1)))
    cz = ground(x) + h + min(1.0, u / 0.15) * (0.10 + bounce * abs(math.sin(math.pi * u / period)))
    root = r["root"]
    root.location = (x - h * math.sin(th), y - 0.08 * u, cz - h * math.cos(th))
    root.rotation_euler = (0.0, th, 0.0)
    return (x, y, cz - h)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    s = fling(t)
    th = theta(t)
    jolt = 0.0
    for t0 in (0.0, T_STOP):
        if 0 <= t - t0 < 0.8 and t0 > 0:
            jolt = math.sin((t - t0) * 55) * math.exp(-(t - t0) * 7)
    # globe, pole dweller, night cap, arms
    O["globe"].rotation_euler.z = th
    O["globe"].location.x = 0.05 * jolt
    polar_cheer = 0.10 * abs(math.sin(t * 6.0)) * kit.ramp(t, 20.9, 21.2) * (1 - kit.ramp(t, 21.9, 22.2))
    kit.pose_person(O["polar"], (0, GY, GZ + R + 0.07 + polar_cheer), (math.sin(th), -math.cos(th)), False, t, 1.0,
                    arms_up=polar_cheer > 0.02)
    k_night = kit.ramp(t, T_Y0, T_Y0 + 0.6) * (1 - kit.ramp(t, T_GOOD, T_GOOD + 0.6))
    a = sun_angle(t)
    O["night"].scale = (kit.lerp(0.92, 1.0, k_night),) * 3
    O["night"].rotation_euler.z = a + math.pi
    sun, moon = O["arms"]["sun"], O["arms"]["moon"]
    ks = kit.pop(t, T_Y0, 0.4) * (1 - kit.ramp(t, T_GOOD, T_GOOD + 0.4))
    sun.scale = (ks, ks, ks)
    sun.rotation_euler.z = a
    km = kit.pop(t, T_MOON, 0.4)
    am = math.radians(-58 + 6.0 * (t - T_MOON))
    moon.scale = (km, km, km)
    moon.rotation_euler.z = am
    # light: the lamp is the daylight of the city
    day = daylight(t)
    M["_key"].data.energy = 3000 * (0.07 + 0.93 * day)
    O["lights"]["fill"].data.energy = 500 * (0.15 + 0.85 * day)
    O["lights"]["moonlight"].data.energy = 1500 * (1 - day)
    # the house stays (it is anchored), the tree bends and loses leaves
    hx, hy = HOUSE
    O["house"].location = (hx + 0.035 * jolt, hy, G0)
    if s <= 0:
        bend = 0.0
    elif s < 0.25:
        bend = 0.5 * math.sin(s / 0.25 * math.pi / 2)
    else:
        bend = 0.5 * math.exp(-1.3 * (s - 0.25)) * math.cos(5.5 * (s - 0.25))
    O["tree"].rotation_euler.y = bend
    tx, ty = TREE
    for k, lf in enumerate(O["leaves"]):
        u = s - 0.08 * k
        if u <= 0:
            lf.scale = (0, 0, 0)
            continue
        x = tx + 0.2 + (1.5 + 0.22 * k) * u
        lf.location = (x, ty - 0.25 - 0.12 * k, max(ground(x) + 0.08, G0 + 1.5 - 0.3 * k + 0.5 * u - 0.9 * u * u)
                       + 0.1 * math.sin(u * 7 + k))
        lf.rotation_euler = (u * 5 + k, u * 4, k)
        lf.scale = (min(1.0, u / 0.15),) * 3
    # people
    cheer = kit.ramp(t, 39.3, 39.6) * (1 - kit.ramp(t, 40.6, 41.0))
    asleep = day < 0.4
    you_pos = _tumble(O["you"], YOU, s, t, you=True, cheer=cheer)
    for r, spec in zip(O["others"], OTHERS):
        _tumble(r, spec, s, t, asleep=asleep)
    # car
    x0, y, vel, w, bounce, period, delay = CAR
    u = max(0.0, s - delay)
    x = x0 + vel * u
    O["car"].location = (x, y - 0.05 * u, ground(x) + 0.30 + min(1.0, u / 0.15) * bounce * abs(math.sin(math.pi * u / period)))
    O["car"].rotation_euler = (0.0, w * max(0.0, u - 0.12) ** 1.15, 0.0)
    car_pos = tuple(O["car"].location)
    # ball
    bx, by, bv = BALL
    x = bx + bv * s
    O["ball"].location = (x, by, ground(x) + 0.15 + 0.4 * abs(math.sin(math.pi * s / 0.5)) * math.exp(-0.5 * s) * min(1.0, s * 8))
    O["ball"].rotation_euler.y = x * 6
    # the pond empties into a wave
    px, py = POND
    kw = 1 - min(1.0, s / 0.3)
    O["water"].scale = (max(kw, 0.001),) * 3
    O["water"].location = (px + 0.5 * (1 - kw), py, 0.36 - 0.2 * (1 - kw))
    grow = min(1.0, s / 0.3)
    x = px + 0.25 + 1.5 * s
    O["wave"].location = (x, py - 0.42 * kit.smooth(s / 0.6), ground(x) + 0.22 * grow + 0.06 * math.sin(s * 9))
    O["wave"].rotation_euler.y = 0.25 * grow + 0.1 * math.sin(s * 7)
    O["wave"].scale = (grow, grow, grow * (1 + 0.12 * math.sin(s * 9)))
    for k, dr in enumerate(O["drops"]):
        u = s - 0.03 * k
        if u <= 0:
            dr.scale = (0, 0, 0)
            continue
        x = px + 0.4 + (1.25 + 0.22 * k) * u
        dr.location = (x, py - 0.75 * kit.smooth(u / 0.6) + 0.13 * (k - 3), ground(x) + 0.12 + (0.45 + 0.09 * k) * abs(math.sin(math.pi * (u + 0.1 * k) / 0.7)))
        dr.scale = (min(1.0, u / 0.2),) * 3
    # camera: close on the street for the hook, wide for the spin, a bit closer for the stop, up to the pole
    k_hook = 1 - kit.ramp(t, 2.9, 4.3)
    k_mid = kit.ramp(t, 13.2, 14.3) * (1 - kit.ramp(t, 19.6, 20.7))
    k_pole = kit.ramp(t, 19.6, 20.7) * (1 - kit.ramp(t, 22.0, 22.9))
    tgt, lens, fy = V((0, 0, 3.2)), 106.0, -0.3
    tgt, lens, fy = tgt.lerp(V((0.55, -1.5, 1.45)), k_hook), kit.lerp(lens, 165.0, k_hook), kit.lerp(fy, -1.5, k_hook)
    tgt, lens, fy = tgt.lerp(V((0.45, -0.6, 2.55)), k_mid), kit.lerp(lens, 135.0, k_mid), kit.lerp(fy, -1.2, k_mid)
    tgt, lens, fy = tgt.lerp(V((0, GY, GZ + R + 0.15)), k_pole), kit.lerp(lens, 215.0, k_pole), kit.lerp(fy, GY, k_pole)
    kit.aim(M, tgt, az=-90, el=20, dist=40.0, lens=lens, focus=(tgt.x, fy, tgt.z))
    c, sn = math.cos(th), math.sin(th)
    yr = year(t)
    return {"pts": {"you": (you_pos[0], you_pos[1], you_pos[2] + (2.25 if s <= 0 else 1.5)),
                    "car": (car_pos[0], car_pos[1], car_pos[2] + 0.75),
                    "house": (hx, hy - 0.5, G0 + 1.75), "pin": (sn * (R + 0.3), GY - c * (R + 0.3), GZ),
                    "pole": (0, GY, GZ + R + 0.95),
                    "sun": (SUN_R * math.cos(a), GY + SUN_R * math.sin(a), GZ + 0.7),
                    "moon": (MOON_R * math.cos(am), GY + MOON_R * math.sin(am), GZ + 0.35 + 0.5),
                    "night": (-(R + 0.1) * math.cos(a) * 0.6, GY - 0.6 * (R + 0.1) * math.sin(a) - 1.2, GZ + 0.9)},
            "fling": round(s, 3), "ground": round(ground_kmh(t), 1), "front": round(c, 3),
            "lat": round(90 * k_pole, 2), "year": round(yr, 4), "day": round(day, 3),
            "km": round(1670 / 3600 * _g(t - T_SPIN), 2) if t < T_STOP else 0.0,
            "sun_front": round(-math.sin(a), 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

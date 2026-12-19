"""CuboLab: "Quão longe fica o espaço?" (a tall clay column of sky standing on the desk, with a vertical road).

The subject drives a small car straight up the road at 100 km/h. The column is drawn on a stretched scale for the
climb (the first 11 km hold most landmarks); the altitude counter always shows the true altitude of the car and
the trip timer is that altitude at 100 km/h. Space begins at 100 km (the Kármán line, 1 hour) and the space
station orbits at about 400 km (4 hours). At the top the column morphs to the true linear scale: everything with
weather and planes is a thin slice at the bottom. Then the catch: the station stays up because it goes sideways
at about 28,000 km/h; the car, standing still, falls back.
    python tools/explainer/espaco.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
AMAX, ATOP = 400.0, 450.0              # the station's altitude (km) / the top edge of the model
HT = 16.0                              # model height of 400 km
ZG = 0.7                               # ground level
XW = 0.75                              # the road's driving face (it faces -x)
PY = -1.15                             # the car's y
# stretched scale for the climb: (true altitude in km, model units above the ground)
KNOTS = [(0, 0.0), (0.828, 3.0), (8.849, 5.6), (11, 6.8), (35, 9.4), (100, 12.2), (AMAX, HT), (ATOP, 18.0)]
T_TOP, T_PULL, T_MORPH, T_CATCH, T_FALL, T_CARD = 27.6, 31.2, 33.1, 36.4, 38.6, 41.0
# (time, model units above the ground) for the car: slow at landmarks, steady in between
KEYS = [(0, 1.9), (2.6, 2.9), (4.2, 3.2), (6.6, 5.5), (8.2, 5.75), (9.6, 6.7), (11.2, 6.95), (14.2, 9.3),
        (15.9, 9.55), (19.3, 12.2), (22.4, 12.26), (T_TOP, HT), (END + 2, HT)]
GFALL = 4.0                            # model units / s^2 for the fall at the end
SLAND = 1.05                           # where the falling car stops (above the ground, true scale)


def s_of(d):
    """Stretched-scale position of a true altitude."""
    for (d0, a), (d1, b) in zip(KNOTS, KNOTS[1:]):
        if d <= d1:
            return a + (b - a) * (d - d0) / (d1 - d0)
    return KNOTS[-1][1]


def d_of(s):
    """True altitude of a stretched-scale position."""
    for (d0, a), (d1, b) in zip(KNOTS, KNOTS[1:]):
        if s <= b:
            return d0 + (d1 - d0) * (s - a) / (b - a)
    return ATOP


def zmap(d, m):
    """World z of a true altitude; m = 0 stretched scale, m = 1 true linear scale."""
    return ZG + kit.lerp(s_of(d), d / AMAX * HT, m)


def _raw(t):
    (t0, a), (t1, b) = KEYS[0], KEYS[1]
    if t <= t0:
        return a + (b - a) * (t - t0) / (t1 - t0)       # already driving before the first frame
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _path():
    out = []
    for i in range(N):
        w = [_raw(j / FPS) for j in range(i - 7, i + 8)]
        out.append(min(sum(w) / len(w), HT))
    return out


SI = _path()                           # the car's position (stretched units above the ground) for every frame


def state(i):
    """(t, altitude in km, speed of the car along the road in model units / s, falling?)."""
    t = i / FPS
    if t < T_FALL:
        j = min(i + 1, N - 1)
        return t, d_of(SI[i]), (SI[j] - SI[max(j - 1, 0)]) * FPS, False
    dt = t - T_FALL
    tl = math.sqrt(2 * (HT - SLAND) / GFALL)              # when it reaches the bottom (under the recap card)
    if dt < tl:
        s = HT - 0.5 * GFALL * dt * dt
    else:
        s = SLAND + 0.45 * math.exp(-4.0 * (dt - tl)) * abs(math.sin(7.0 * (dt - tl)))
    return t, s / HT * AMAX, 0.0, True


def _cloud(M, rng, w):
    ps = [box("cloud", (0, 0, 0), (w, 0.26, 0.26), M["white"], 0.12),
          box("cloud", (-0.16 * w, 0.01, 0.15), (w * 0.45, 0.24, 0.24), M["white"], 0.11),
          box("cloud", (0.14 * w, -0.01, 0.11), (w * 0.38, 0.22, 0.20), M["white"], 0.09)]
    return kit.group("cloud", ps)


def _car(M):
    """An open clay car, nose towards +x, wheels on z = 0 (the root is turned so that it drives up the wall)."""
    body, dark = M["shirt"][0], M["dark"]
    ps = [box("carBody", (0, 0, 0.33), (1.78, 0.80, 0.30), body, 0.10),
          box("carNose", (0.50, 0, 0.50), (0.70, 0.70, 0.12), body, 0.05),
          box("carTail", (-0.72, 0, 0.50), (0.30, 0.70, 0.14), body, 0.05),
          box("carSeat", (-0.47, 0, 0.72), (0.13, 0.62, 0.46), M["shelf"], 0.05),
          box("carGlass", (0.20, 0, 0.67), (0.05, 0.66, 0.26), mat("carGlass", (0.72, 0.84, 0.90), 0.45, clay=0), 0.02),
          box("carStripe", (0, -0.403, 0.37), (1.30, 0.02, 0.07), M["white"], 0.008),
          box("carBumpF", (0.90, 0, 0.27), (0.08, 0.84, 0.13), M["trim"], 0.03),
          box("carBumpB", (-0.90, 0, 0.27), (0.08, 0.84, 0.13), M["trim"], 0.03),
          box("carLampL", (0.895, -0.25, 0.40), (0.05, 0.17, 0.10), M["glow"], 0.02),
          box("carLampR", (0.895, 0.25, 0.40), (0.05, 0.17, 0.10), M["glow"], 0.02),
          box("carStopL", (-0.895, -0.25, 0.40), (0.05, 0.15, 0.08), M["red"], 0.02),
          box("carStopR", (-0.895, 0.25, 0.40), (0.05, 0.15, 0.08), M["red"], 0.02)]
    wheels = []
    for x in (-0.56, 0.56):
        for y in (-0.41, 0.41):
            sy = -1 if y < 0 else 1
            tyre = kit.cyl("tyre", (0, 0, 0), 0.22, 0.17, dark, rot=(math.pi / 2, 0, 0))
            hub = box("hub", (0, sy * 0.09, 0), (0.24, 0.02, 0.07), M["trim"], 0.008)
            hub2 = box("hub2", (0, sy * 0.09, 0), (0.07, 0.02, 0.24), M["trim"], 0.008)
            w = kit.group("wheel", [tyre, hub, hub2], (x, y, 0.22))
            wheels.append(w)
            ps.append(w)
    return kit.group("car", ps), wheels


def _station(M):
    """A blocky space station: a truss with modules in the middle and four pairs of solar panels."""
    panel, gold = mat("panel", (0.10, 0.16, 0.36)), mat("panelEdge", (0.80, 0.60, 0.22))
    ps = [box("stTruss", (0, 0, 0), (2.5, 0.09, 0.09), M["trim"], 0.02),
          box("stCore", (0, 0, -0.02), (0.34, 0.34, 0.95), M["white"], 0.08),
          box("stNode", (0, 0, 0.30), (0.78, 0.26, 0.24), M["white"], 0.07),
          box("stLab", (0, 0, -0.34), (0.60, 0.24, 0.22), M["trim"], 0.06)]
    for sx in (-1, 1):
        for k in (0, 1):
            x = sx * (0.72 + 0.44 * k)
            ps.append(box("stPanel", (x, 0, 0), (0.34, 0.04, 1.30), panel, 0.015))
            ps.append(box("stEdge", (x, -0.005, 0), (0.05, 0.05, 1.30), gold, 0.01))
    return kit.group("station", ps)


def build():
    rng = random.Random(23)
    sc, M = kit.start("B")
    kit.slab(M, 8.6, 4.4, top=M["floor"][0])
    box("backwall", (0, 4.6, 14), (90, 0.4, 48), mat("backwall", (0.66, 0.50, 0.36)), 0.0)
    ZT = ZG + 18.0                      # top edge of the sky panel
    stretch, anchor, props = [], [], []  # (obj, alt bottom, alt top, lap) / (obj, altitude, dz) / hidden in the morph
    # the frame that holds the sky, the ground ledge at its foot
    box("frame", (0, 0.62, (ZT + 0.12 + 0.03) / 2), (6.2, 0.26, ZT + 0.12 - 0.03), M["baseA"], 0.05)
    for sx in (-1, 1):
        box("post", (sx * 2.87, 0.30, (ZT + 0.12 + 0.03) / 2), (0.46, 0.60, ZT + 0.12 - 0.03), M["baseA"], 0.05)
    grass = mat("grass", (0.40, 0.50, 0.28))
    box("ground", (0, -0.70, (ZG + 0.03) / 2), (6.2, 2.9, ZG - 0.03), grass, 0.08)
    # sky: bands of clay from pale blue to almost black, each one a little proud of the one below
    cols = [(0.56, 0.77, 0.88), (0.40, 0.66, 0.86), (0.29, 0.54, 0.82), (0.17, 0.36, 0.68), (0.095, 0.21, 0.46),
            (0.052, 0.105, 0.27), (0.030, 0.055, 0.15), (0.016, 0.022, 0.055)]
    bounds = [0, 0.828, 8.849, 11, 20, 35, 60, 100, ATOP]
    for k, col in enumerate(cols):
        fy = -0.03 * k
        o = box("sky", (0, (0.5 + fy) / 2, 0), (5.28, 0.5 - fy, 1.0), mat(f"sky{k}", col), 0.035)
        stretch.append((o, bounds[k], bounds[k + 1], 0.02))
    # stars: specks on the face of the dark sky
    star = mat("star", (1.0, 0.95, 0.82), emit=(1.0, 0.93, 0.75), strength=0.5)
    for k in range(96):
        s = 8.7 + (17.85 - 8.7) * (k + rng.random()) / 96
        x = rng.uniform(-2.45, 2.45)
        if s < 10.5 and rng.random() < 0.55:
            continue                                    # only a few before it is really dark
        r = rng.uniform(0.045, 0.085)
        o = box("star", (x, -0.235, 0), (r, 0.03, r), star, 0.01)
        o.rotation_euler.y = math.pi / 4
        anchor.append((o, d_of(s), 0.0))
    # the line where space begins: a dashed strip across the panel
    for k in range(11):
        x = -2.4 + 0.48 * k
        anchor.append((box("karman", (x, -0.245, 0), (0.30, 0.05, 0.075), M["trim"], 0.015), 100.0, 0.0))
    # the road: a vertical wall of asphalt with a dashed line on the edge that faces us; it ends at 400 km
    ZR = ZG + HT + 1.02
    asphalt = mat("asphalt", (0.15, 0.14, 0.14))
    box("road", (XW + 0.19, -1.0, ZR / 2), (0.38, 2.0, ZR), asphalt, 0.03)
    box("kerb", (XW + 0.40, -1.0, ZR / 2), (0.07, 2.04, ZR), M["trim"], 0.02)
    nd = int((ZR - ZG - 0.3) / 0.72)
    for k in range(nd):
        box("dash", (XW + 0.19, -2.002, ZG + 0.42 + 0.72 * k), (0.085, 0.03, 0.36), M["white"], 0.012)
    for k in range(5):                                   # the end of the road: a striped barrier
        box("barrier", (XW - 0.09 - 0.19 * k, PY, ZR + 0.05), (0.19, 1.2, 0.17), M["red"] if k % 2 == 0 else M["white"], 0.03)
    # ground: small houses and trees
    for x, w, h, c in ((-2.3, 0.46, 0.34, 5), (-0.45, 0.40, 0.28, 6), (0.2, 0.44, 0.32, 5), (2.3, 0.34, 0.24, 6)):
        ps = [box("house", (0, 0, h / 2), (w, 0.40, h), M["shirt"][c], 0.04),
              box("roof", (0, 0, h + 0.06), (w + 0.08, 0.46, 0.13), M["wall"], 0.04)]
        props.append((kit.group("house", ps, (x, -1.5, ZG)), 1.0))
    for x, y in ((-2.5, -1.95), (-1.0, -1.9), (1.6, -1.95), (-0.05, -1.95), (2.55, -1.5), (-1.75, -1.7)):
        ps = [box("trunk", (0, 0, 0.09), (0.07, 0.07, 0.18), M["shelf"], 0.02),
              box("crown", (0, 0, 0.30), (0.26, 0.26, 0.28), M["leaf"], 0.09)]
        props.append((kit.group("tree", ps, (x, y, ZG)), 1.0))
    # 828 m: the tallest building (a plain stepped tower with a spire)
    tw = mat("tower", (0.47, 0.50, 0.56))
    tg = mat("towerWin", (0.26, 0.36, 0.47))
    ps, z0 = [], 0.0
    for k, (w, h) in enumerate(((0.62, 1.00), (0.48, 0.80), (0.34, 0.62), (0.20, 0.36))):
        ps.append(box("tower", (0, 0, z0 + h / 2), (w, w * 0.8, h + 0.03), tw, 0.04))
        for j in range(int(h / 0.2)):
            ps.append(box("towerWin", (0, -w * 0.4 - 0.004, z0 + 0.14 + 0.2 * j), (w * 0.72, 0.02, 0.07), tg, 0.006))
        z0 += h
    ps.append(box("spire", (0, 0, z0 + 0.11), (0.05, 0.05, 0.22), M["trim"], 0.015))
    tower = kit.group("tower", ps, (1.95, -0.58, ZG))
    props.append((tower, 1.0))
    # 8,849 m: Everest, a stepped clay mountain (it squashes with the scale in the morph)
    ev = []
    mA, mB = mat("mountA", (0.44, 0.36, 0.29)), mat("mountB", (0.36, 0.30, 0.25))
    nt, HE = 12, 5.6
    th = HE / nt
    for k in range(nt):
        u = k / (nt - 1)
        w = 0.24 + 1.36 * (1 - u) ** 1.3
        col = M["white"] if k >= nt - 3 else (mA if k % 2 == 0 else mB)
        ev.append(box("everest", (0.05 * math.sin(k * 2.1), 0.012 * k, th * (k + 0.5)), (w, 0.5 - 0.02 * k, th + 0.04),
                      col, 0.09))
    everest = kit.group("everest", ev, (-1.85, -0.56, ZG))
    # clouds: low ones under the car in the first frame, more up to about 9 km
    clouds = []
    for x, s, w in ((-0.55, 1.0, 1.0), (1.95, 1.45, 0.8), (-0.05, 0.55, 0.8), (0.0, 3.75, 0.9), (2.0, 3.9, 0.8),
                    (-0.35, 4.95, 0.9), (1.9, 5.3, 1.0), (-2.2, 6.1, 0.6), (1.85, 2.5, 0.7)):
        c = _cloud(M, rng, w)
        clouds.append((c, x, s, rng.uniform(0, 6.28)))
    # 11 km: an airliner
    pw = M["white"]
    pp = [box("plBody", (0, 0, 0), (1.25, 0.27, 0.27), pw, 0.11),
          box("plNose", (-0.66, 0, -0.02), (0.20, 0.22, 0.21), pw, 0.09),
          box("plWing", (0.05, -0.02, -0.05), (0.36, 1.25, 0.06), M["trim"], 0.025),
          box("plTail", (0.56, 0, 0.21), (0.22, 0.05, 0.32), M["shirt"][3], 0.03),
          box("plStab", (0.56, 0, 0.04), (0.20, 0.56, 0.05), M["trim"], 0.02),
          box("plStripe", (-0.02, -0.137, 0.0), (1.0, 0.02, 0.05), M["shirt"][3], 0.006),
          box("plEngine", (0.0, -0.36, -0.13), (0.24, 0.12, 0.12), M["dark"], 0.04)]
    for j in range(6):
        pp.append(box("plWin", (-0.42 + 0.14 * j, -0.138, 0.06), (0.06, 0.02, 0.05), M["eye"], 0.006))
    pp[3].rotation_euler.y = -0.35
    plane = kit.group("plane", pp)
    # 35 km: a weather balloon with its instrument box
    bp = [kit.ball("balloon", (0, 0, 0.62), 0.46, M["white"], 32),
          box("balNeck", (0, 0, 0.16), (0.10, 0.10, 0.10), M["white"], 0.03),
          box("balLine", (0, 0, -0.18), (0.025, 0.025, 0.62), M["trim"], 0.0),
          box("balBox", (0, 0, -0.55), (0.20, 0.18, 0.18), M["shirt"][3], 0.04),
          box("balTag", (0, -0.095, -0.55), (0.10, 0.02, 0.08), M["white"], 0.006)]
    bp[0].scale = (1.0, 1.0, 1.12)
    balloon = kit.group("balloon", bp)
    # 400 km: the space station
    station = _station(M)
    # the subject in the car, and the exhaust puffs
    car, wheels = _car(M)
    car.rotation_euler = (0, -math.pi / 2, 0)             # nose up, wheels on the wall
    you = kit.person(M, rng, you=True, marker=False)
    you["size"] = 1.15
    you["root"].parent = car
    puffs = [kit.ball("puff", (0, 0, 0), 0.11, M["white"], 16) for _ in range(5)]
    key = M["_key"]
    key.location = (-10, -17, ZT + 4)
    key.data.energy, key.data.size = 3400, 9.0
    key.rotation_euler = (kit.Vector((0, 0, ZT * 0.55)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 900, (1.0, 0.9, 0.8), 6.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5, -16, 3.0)
    o.rotation_euler = (kit.Vector((0, 0, 4.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, car=car, wheels=wheels, stretch=stretch, anchor=anchor, props=props,
                    everest=everest, HE=HE, clouds=clouds, plane=plane, balloon=balloon, station=station, puffs=puffs)


def pose(sc, O, i):
    t, alt, vel, falling = state(i)
    M, you = O["M"], O["you"]
    m = kit.ramp(t, T_MORPH, T_MORPH + 1.6)                # 0 stretched scale, 1 true scale
    hide = 1 - kit.ramp(t, T_MORPH - 0.1, T_MORPH + 0.5)   # the small props leave before the scale changes
    kw = kit.ramp(t, T_PULL, T_PULL + 1.8)                 # 0 riding with the car, 1 the whole column
    for o, d0, d1, lap in O["stretch"]:
        z0, z1 = zmap(d0, m), zmap(d1, m)
        o.location.z = (z0 + z1) / 2
        o.scale.z = (z1 - z0) + lap
    for o, d, dz in O["anchor"]:
        o.location.z = zmap(d, m) + dz
    for o, k in O["props"]:
        o.scale = (hide * k, hide * k, hide * k)
    O["everest"].scale.z = (zmap(8.849, m) - ZG) / O["HE"]
    for c, x, s, ph in O["clouds"]:
        c.location = (x + 0.10 * math.sin(t * 0.5 + ph), -0.36, ZG + s + 0.03 * math.sin(t * 0.9 + ph))
        c.scale = (hide, hide, hide)
    # the car and the subject
    zc = zmap(alt, m)
    S = 1.25 + 0.35 * kw                                    # a bigger marker when the whole column is in view
    car = O["car"]
    drive = 1 - kit.ramp(t, T_TOP - 0.5, T_TOP + 0.1)      # 1 while climbing
    shake = 0.012 * math.sin(t * 31.0) * drive
    uhoh = kit.ramp(t, T_FALL - 0.9, T_FALL) * (0.0 if falling else 1.0)
    car.location = (XW + shake, PY, zc + 0.03 * math.sin(t * 26.0) * uhoh)
    car.rotation_euler = (0, -math.pi / 2 + 0.02 * math.sin(t * 9.0) * drive, 0)
    car.scale = (S, S, S)
    ang = (SI[min(i, N - 1)] if not falling else -(HT - alt / AMAX * HT)) / 0.22
    for w in O["wheels"]:
        w.rotation_euler.y = ang
    cheer = (19.9 < t < 21.6 or T_TOP + 0.2 < t < T_TOP + 1.8) and math.sin(t * 9.0) > -0.2
    kit.pose_person(you, (-0.12, 0.0, 0.20), (0.0, -1.0), False, t, 1.0, squint=falling or uhoh > 0.5,
                    arms_up=falling or cheer, tilt=(0.0, 0.06 * math.sin(t * 3.1) * drive))
    for j, b in enumerate(O["puffs"]):
        ph = (t * 1.25 + j * 0.2) % 1.0
        r = min(ph / 0.15, 1.0) * (1 - ph) * (0.8 + 0.15 * (j % 3)) * drive
        b.location = (XW - 0.36 - 0.07 * math.sin(j * 2.3 + ph * 3), PY - 0.05 + 0.08 * math.sin(j * 1.7),
                      zc - 1.0 * S - ph * 1.25)
        b.scale = (r, r, r)
    # landmarks
    pl = O["plane"]
    px = kit.lerp(-1.95, -1.75, kit.ramp(t, 6.0, 14.5))
    pl.location = (px, -0.58, zmap(11, m) + 0.04 * math.sin(t * 2.0))
    pl.rotation_euler = (0.05 * math.sin(t * 1.3), 0.03 * math.sin(t * 1.7), 0)
    pl.scale = (0.85 * hide, 0.85 * hide, 0.85 * hide)
    bz = zmap(35, m) - 0.62 + 0.06 * math.sin(t * 1.4)
    O["balloon"].location = (1.95 + 0.05 * math.sin(t * 0.8), -0.62, bz)
    O["balloon"].rotation_euler.y = 0.05 * math.sin(t * 1.1)
    O["balloon"].scale = (hide, hide, hide)
    # the station circles the top of the column: sideways, all the time
    a = 2 * math.pi * (t - T_TOP) / 3.6 - 1.25
    st = O["station"]
    stz = zmap(AMAX, m) + kit.lerp(2.05, 1.95, kw)
    stp = (3.5 * math.sin(a), -0.35 - 1.9 * math.cos(a), stz + 0.05 * math.sin(t * 2.0))
    st.location = stp
    st.rotation_euler = (0.12, 0.10 * math.sin(a), 0.35 * math.sin(a))
    k = kit.lerp(0.80, 1.35, kw)
    st.scale = (k, k, k)
    front = min(max((math.cos(a) + 0.30) / 0.25, 0.0), 1.0)
    # camera: rides up with the car, then one pull-out to the whole column
    tgt = kit.Vector((0.0, 0, zc + 0.35)).lerp(kit.Vector((0, 0, 9.6)), kw)
    lens = 1.0 / kit.lerp(1.0 / 120.0, 1.0 / 42.5, kw)      # blend the field of view, not the focal length
    kit.aim(M, tgt, az=-90, el=5, dist=40.0, lens=lens, focus=(tgt.x, PY, tgt.z))
    hx = XW - 1.25 * S
    s_now = (zc - ZG) if m > 0 else s_of(alt)
    return {"pts": {"you": (hx, PY, zc - 0.12 * S + 0.42 * S), "head": (hx, PY, zc - 0.12 * S),
                    "car": (XW - 0.4 * S, PY, zc),
                    "bld": (1.95, -0.58, ZG + 3.0), "ev": (-1.85, -0.56, zmap(8.849, m)),
                    "plane": (px, -0.58, zmap(11, m) + 0.28), "bal": (1.95, -0.62, zmap(35, m) + 0.62),
                    "kar": (1.95, -0.25, zmap(100, m)), "st": (stp[0], stp[1], stz + 0.95 * k),
                    "r0": (3.1, 0.3, ZG), "r11": (3.1, 0.3, zmap(11, m)), "r100": (3.1, 0.3, zmap(100, m)),
                    "r400": (3.1, 0.3, zmap(AMAX, m))},
            "alt": round(alt, 3), "morph": round(m, 4), "s": round(s_now, 4), "front": round(front, 3),
            "wide": round(kw, 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

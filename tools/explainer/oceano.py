"""CuboLab: "Quão fundo é o oceano?" (a tall clay cross-section of the sea standing on the desk).

The subject sinks from the surface to the Challenger Deep (10,935 m). The column is drawn on a stretched scale
for the descent (the first 1,000 m hold most landmarks); the depth counter always shows the true depth of the
subject's feet. At the bottom the column morphs to the true linear scale and Mount Everest (8,849 m) rises from
the trench floor: its peak stays about 2 km under the surface.
    python tools/explainer/oceano.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
DMAX, EVEREST = 10935.0, 8849.0
HT = 15.0                              # height of the water column in the model
ZB = 0.7                               # trench floor
ZS = ZB + HT                           # sea surface
PY = -1.15                             # the subject's y (in front of the slab)
# stretched scale for the descent: (true depth in m, model units below the surface)
KNOTS = [(0, 0.0), (40, 2.6), (332, 4.4), (1000, 6.0), (2992, 8.0), (3800, 9.4), (DMAX, HT)]
T_LAMP, T_LAND, T_PULL, T_MORPH, T_EV, T_CARD = 12.6, 31.2, 32.6, 34.7, 36.5, 41.0
# (time, model units below the surface) for the subject's feet: slow at landmarks, steady in between
KEYS = [(0, 1.5), (2.7, 2.5), (4.3, 2.72), (6.7, 4.3), (8.5, 4.52), (11.0, 5.9), (13.1, 6.12), (16.1, 7.9),
        (18.1, 8.12), (19.2, 9.1), (20.8, 9.3), (22.7, 9.5), (30.2, 14.55), (T_LAND, HT), (END + 2, HT)]


def s_of(d):
    """Stretched-scale position of a true depth."""
    for (d0, a), (d1, b) in zip(KNOTS, KNOTS[1:]):
        if d <= d1:
            return a + (b - a) * (d - d0) / (d1 - d0)
    return HT


def d_of(s):
    """True depth of a stretched-scale position."""
    for (d0, a), (d1, b) in zip(KNOTS, KNOTS[1:]):
        if s <= b:
            return d0 + (d1 - d0) * (s - a) / (b - a)
    return DMAX


def zmap(d, m):
    """World z of a true depth; m = 0 stretched scale, m = 1 true linear scale."""
    return ZS - kit.lerp(s_of(d), d / DMAX * HT, m)


def _raw(t):
    (t0, a), (t1, b) = KEYS[0], KEYS[1]
    if t <= t0:
        return a + (b - a) * (t - t0) / (t1 - t0)       # already sinking before the first frame
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _path():
    out = []
    for i in range(N):
        w = [_raw((j) / FPS) for j in range(i - 7, i + 8)]
        out.append(min(sum(w) / len(w), HT))
    return out


SI = _path()                           # feet position (stretched units below the surface) for every frame
HE = EVEREST / DMAX * HT               # Everest's height on the true scale


def _gear(M, r, lamp=False):
    """Mask and flippers for a clay person (and a head lamp for the subject)."""
    root, parts = r["root"], r["parts"]
    glass = mat("glass", (0.72, 0.84, 0.90), 0.45, clay=0)
    add = [box("maskF", (0, -0.207, 0.87), (0.42, 0.03, 0.21), M["dark"], 0.012),
           box("maskG", (0, -0.218, 0.87), (0.36, 0.03, 0.155), glass, 0.01),
           box("strap", (0, 0.0, 0.87), (0.455, 0.415, 0.06), M["dark"], 0.01),
           box("finL", (-0.095, -0.07, 0.025), (0.17, 0.34, 0.05), M["dark"], 0.02),
           box("finR", (0.095, -0.07, 0.025), (0.17, 0.34, 0.05), M["dark"], 0.02),
           box("tank", (0, 0.16, 0.50), (0.17, 0.13, 0.34), M["trim"], 0.05)]
    for e in ("eyeL", "eyeR"):
        parts[e].location.y = -0.238
    if lamp:
        r["lamp"] = box("lamp", (0, -0.20, 1.045), (0.15, 0.08, 0.10), M["glow"], 0.02)
        add.append(r["lamp"])
        d = kit.bpy.data.lights.new("lampL", "POINT")
        d.color, d.shadow_soft_size, d.energy = (1.0, 0.82, 0.55), 0.35, 0.0
        o = kit.bpy.data.objects.new("lampL", d)
        kit.bpy.context.scene.collection.objects.link(o)
        o.location = (0, 0.42, 0.70)          # between the subject and the slab: a halo on the clay behind
        r["light"] = d
        add.append(o)
    for o in add:
        o.parent = root


def _fish(name, body, belly, M, L=1.7, teeth=False, beak=False):
    """A blocky clay fish facing -x, origin at its centre."""
    h, w = L * 0.30, L * 0.24
    ps = [box(name, (0, 0, 0), (L * 0.72, w, h), body, 0.10),
          box(name + "Belly", (-0.02 * L, -0.012, -h * 0.30), (L * 0.60, w, h * 0.38), belly, 0.07),
          box(name + "Tail", (L * 0.43, 0, 0), (L * 0.20, w * 0.5, h * 0.52), body, 0.06),
          box(name + "Fluke", (L * 0.56, 0, 0), (L * 0.10, w * 0.4, h * 1.15), body, 0.04),
          box(name + "Fin", (0.12 * L, 0, h * 0.60), (L * 0.14, w * 0.3, h * 0.34), body, 0.04),
          box(name + "Flip", (-0.12 * L, -w * 0.5, -h * 0.34), (L * 0.16, 0.05, h * 0.30), body, 0.02),
          box(name + "Eye", (-L * 0.24, -w * 0.5 - 0.004, h * 0.16), (0.07, 0.02, 0.09), M["eye"], 0.01)]
    if teeth:                                   # a shark: pointed snout, big dorsal fin, a mouth full of teeth
        ps.append(box(name + "Snout", (-L * 0.41, 0, 0.03), (L * 0.16, w * 0.8, h * 0.60), body, 0.08))
        ps.append(box(name + "Mouth", (-L * 0.33, -w * 0.5 - 0.004, -h * 0.17), (L * 0.24, 0.02, 0.13), M["eye"], 0.008))
        for j in range(4):
            ps.append(box(name + "Tooth", (-L * (0.42 - 0.06 * j), -w * 0.5 - 0.012, -h * 0.13), (0.055, 0.02, 0.06),
                          M["white"], 0.006))
        fin = box(name + "Dorsal", (0.04 * L, 0, h * 0.52), (L * 0.22, w * 0.3, L * 0.22), body, 0.03)
        fin.rotation_euler.y = math.pi / 4
        ps.append(fin)
    if beak:
        ps.append(box(name + "Beak", (-L * 0.43, 0, -h * 0.10), (L * 0.20, w * 0.5, h * 0.34), body, 0.06))
    return kit.group(name, ps)


def build():
    rng = random.Random(11)
    sc, M = kit.start("B")
    kit.slab(M, 8.6, 4.4, top=M["floor"][0])
    box("backwall", (0, 4.6, 14), (90, 0.4, 44), mat("backwall", (0.66, 0.50, 0.36)), 0.0)
    stretch, anchor = [], []            # (obj, depth top, depth bottom) / (obj, depth, dz, hides in the morph)
    # the frame that holds the water, the sand ledge at its foot, a ruler with a tick every 1,000 m
    box("frame", (0, 0.62, (ZS + 0.12 + 0.03) / 2), (6.2, 0.26, ZS + 0.12 - 0.03), M["baseA"], 0.05)
    for sx in (-1, 1):
        box("post", (sx * 2.87, 0.30, (ZS + 0.12 + 0.03) / 2), (0.46, 0.60, ZS + 0.12 - 0.03), M["baseA"], 0.05)
    box("ruler", (-2.87, -0.02, ZB + HT / 2), (0.30, 0.06, HT - 0.1), M["trim"], 0.02)
    for k in range(11):
        anchor.append((box("tick", (-2.83, -0.05, 0), (0.22 if k % 5 == 0 else 0.14, 0.05, 0.05), M["dark"], 0.01),
                       k * 1000.0, -0.025 if k == 0 else 0.0, False))
    sand = mat("sand", (0.56, 0.46, 0.33))
    box("seabed", (0, -0.55, (ZB + 0.03) / 2), (6.2, 2.6, ZB - 0.03), sand, 0.08)
    # water: bands of blue clay, darker with depth, each one a little proud of the one above
    blues = [(0.40, 0.66, 0.84), (0.25, 0.50, 0.76), (0.15, 0.34, 0.62), (0.060, 0.125, 0.32),
             (0.048, 0.098, 0.26), (0.040, 0.078, 0.21), (0.034, 0.062, 0.17)]
    bounds = [0, 40, 332, 1000, 2992, 3800, 6500, DMAX]
    for k, col in enumerate(blues):
        fy = -0.03 * k
        o = box("water", (0, (0.5 + fy) / 2, 0), (5.28, 0.5 - fy, 1.0), mat(f"water{k}", col), 0.035)
        stretch.append((o, bounds[k], bounds[k + 1], 0.02))
    foam = mat("foam", (0.80, 0.90, 0.94))
    box("foam", (0, 0.24, ZS + 0.02), (5.28, 0.52, 0.07), foam, 0.03)
    # marine snow: specks on the face of the deep water (they make the ride readable in the empty stretch)
    speck = mat("speck", (0.30, 0.40, 0.58))
    for k in range(64):
        s = 6.3 + (HT - 6.5) * (k + rng.random()) / 64
        o = box("speck", (rng.uniform(-2.4, 2.4), -0.215, 0), (0.05, 0.03, rng.uniform(0.05, 0.12)), speck, 0.012)
        anchor.append((o, d_of(s), 0.0, False))
    # the abyssal plain (where the wreck lies) and the trench walls
    rockA, rockB = mat("rockA", (0.30, 0.235, 0.20)), mat("rockB", (0.25, 0.195, 0.175))
    segs = [(3800, 6200, -1.50, 0.95), (6200, 8600, -1.15, 0.90), (8600, DMAX, -0.85, 0.85)]
    for k, (d0, d1, xl, xr) in enumerate(segs):
        for x0, x1 in ((-2.64, xl), (xr, 2.64)):
            o = box("rock", ((x0 + x1) / 2, 0.08 - 0.02 * k, 0), (x1 - x0, 0.84 + 0.04 * k, 1.0),
                    rockA if k % 2 == 0 else rockB, 0.06)
            stretch.append((o, d0, d1, 0.03))
    for x0, x1 in ((-2.64, -1.42), (0.87, 2.64)):
        anchor.append((box("plain", ((x0 + x1) / 2, -0.30, 0), (x1 - x0, 1.0, 0.16), sand, 0.06), 3800.0, -0.07, False))
    # surface: a small boat
    boat = kit.group("boat", [box("hull", (0, 0, 0.13), (1.05, 0.40, 0.26), M["red"], 0.09),
                              box("cabin", (0.16, 0, 0.40), (0.42, 0.30, 0.30), M["white"], 0.05),
                              box("mast", (-0.22, 0, 0.55), (0.05, 0.05, 0.62), M["trim"], 0.02),
                              box("flag", (-0.10, 0, 0.76), (0.22, 0.03, 0.15), M["shirt"][0], 0.015)],
                     (1.45, 0.05, ZS + 0.02))
    # hook: a shark right next to the subject
    shark = _fish("shark", mat("shark", (0.30, 0.36, 0.44)), M["white"], M, 1.75, teeth=True)
    # 40 m: a recreational diver. 332 m: the record diver, with a flag
    diver = kit.person(M, rng, shirt=M["shirt"][0])
    _gear(M, diver)
    rec = kit.person(M, rng, shirt=M["shirt"][3])
    _gear(M, rec)
    gold = mat("gold", (0.92, 0.66, 0.16))
    recflag = kit.group("recflag", [box("rfPost", (0, 0, 0.55), (0.05, 0.05, 1.1), M["trim"], 0.02),
                                    box("rfPlate", (0.19, 0, 0.92), (0.34, 0.04, 0.24), gold, 0.02)])
    # 2,992 m: a beaked whale. 3,800 m: the wreck, broken in two on the plain
    whale = _fish("whale", mat("whale", (0.36, 0.38, 0.44)), mat("whaleB", (0.62, 0.62, 0.62)), M, 1.85, beak=True)
    whale.scale.x = -1                         # mirrored: faces +x, towards the subject
    hull, rust = mat("wreckH", (0.23, 0.19, 0.18)), mat("wreckR", (0.52, 0.27, 0.14))
    wp = [box("bow", (-0.36, 0, 0.19), (0.74, 0.30, 0.30), hull, 0.06),
          box("bowDeck", (-0.34, 0, 0.36), (0.60, 0.24, 0.07), rust, 0.02),
          box("stern", (0.44, 0, 0.14), (0.58, 0.30, 0.26), hull, 0.06),
          box("sternDeck", (0.44, 0, 0.29), (0.46, 0.24, 0.07), rust, 0.02)]
    wp[0].rotation_euler.y = wp[1].rotation_euler.y = 0.10
    wp[2].rotation_euler.y = wp[3].rotation_euler.y = -0.20
    for x, z, ry in ((-0.52, 0.50, 0.10), (-0.28, 0.48, 0.10), (0.34, 0.42, -0.20), (0.54, 0.37, -0.20)):
        f = box("funnel", (x, 0, z), (0.10, 0.10, 0.20), rust, 0.03)
        f.rotation_euler.y = ry
        wp.append(f)
    wreck = kit.group("wreck", wp, (1.76, -0.55, 0))
    anchor.append((wreck, 3800.0, 0.0, False))
    # Everest: a stepped clay mountain standing on the trench floor (only shown on the true scale)
    ev = []
    mA, mB = mat("mountA", (0.40, 0.33, 0.27)), mat("mountB", (0.33, 0.27, 0.23))
    nt = 12
    th = HE / nt
    for k in range(nt):
        u = k / (nt - 1)
        w = 0.34 + 4.3 * (1 - u) ** 1.35
        col = M["white"] if k >= nt - 2 else (mA if k % 2 == 0 else mB)
        ev.append(box("everest", (0.07 * math.sin(k * 2.1), 0.015 * k, th * (k + 0.5)), (w, 0.5 - 0.02 * k, th + 0.04),
                      col, 0.10))
    everest = kit.group("everest", ev, (0.0, -0.62, ZB))
    # the subject and their bubbles
    you = kit.person(M, rng, you=True)
    you["size"] = 1.15
    _gear(M, you, lamp=True)
    bubbles = [kit.ball("bubble", (0, 0, 0), 0.06, foam, 16) for _ in range(6)]
    key = M["_key"]
    key.location = (-10, -17, ZS + 6)
    key.data.energy, key.data.size = 3000, 9.0
    key.rotation_euler = (kit.Vector((0, 0, ZS * 0.55)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 800, (1.0, 0.9, 0.8), 6.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5, -16, 3.0)
    o.rotation_euler = (kit.Vector((0, 0, 4.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, stretch=stretch, anchor=anchor, shark=shark, diver=diver, rec=rec,
                    recflag=recflag, whale=whale, everest=everest, bubbles=bubbles, boat=boat)


def state(i):
    t = i / FPS
    s = SI[i]
    return t, s, d_of(s)


def pose(sc, O, i):
    t, s, depth = state(i)
    M, you = O["M"], O["you"]
    m = kit.ramp(t, T_MORPH, T_MORPH + 1.6)                # 0 stretched scale, 1 true scale
    hide = 1 - kit.ramp(t, T_MORPH - 0.1, T_MORPH + 0.5)   # the small props leave before the scale changes
    for o, d0, d1, lap in O["stretch"]:
        z0, z1 = zmap(d0, m), zmap(d1, m)
        o.location.z = (z0 + z1) / 2
        o.scale.z = (z0 - z1) + lap
    for o, d, dz, _ in O["anchor"]:
        o.location.z = zmap(d, m) + dz
    # the subject
    landed = t >= T_LAND
    dt = t - T_LAND
    feet = ZS - s + (0.10 * math.exp(-4.0 * dt) * abs(math.sin(8.0 * dt)) if landed else 0.0)
    sink = 1 - kit.ramp(t, T_LAND - 0.5, T_LAND + 0.1)
    tilt = (0.0, 0.09 * math.sin(t * 2.6) * sink)
    kit.pose_person(you, (0.0, PY, feet), (0.0, -1.0), False, t, 1.0, arms_up=not landed, tilt=tilt)
    k = kit.pop(t, T_LAMP, 0.35)
    you["lamp"].scale = (k, k, k)
    you["light"].energy = 52.0 * kit.ramp(t, T_LAMP, T_LAMP + 0.5)
    for j, b in enumerate(O["bubbles"]):
        ph = (t * 0.75 + j * 0.37) % 1.0
        r = min(ph / 0.12, 1.0) * (1 - ph) * (0.7 + 0.12 * (j % 3)) * sink
        sx = -1 if j % 2 else 1
        b.location = (sx * (0.36 + 0.05 * j) + 0.06 * math.sin(t * 5 + j), PY - 0.05, feet + 1.25 + ph * 1.7)
        b.scale = (r, r, r)
    # landmarks
    sh = O["shark"]
    sh.location = (kit.lerp(2.0, -1.55, kit.ramp(t, -2.2, 5.0)), -0.62, zmap(d_of(1.05), m) + 0.05 * math.sin(t * 2.2))
    sh.rotation_euler = (0, 0.05 * math.sin(t * 3.1), 0)
    sh.scale = (hide, hide, hide)
    kit.pose_person(O["diver"], (-1.72, -0.62, zmap(40, m) - 0.25 + 0.06 * math.sin(t * 2.0)), (0.35, -1.0), False, t,
                    0.82 * hide, arms_up=math.sin(t * 5.0) > 0 and 2.6 < t < 5.2, tilt=(0.0, 0.12))
    zr = zmap(332, m) - 0.25 + 0.05 * math.sin(t * 1.7 + 1.0)
    kit.pose_person(O["rec"], (1.62, -0.62, zr), (-0.35, -1.0), False, t, 0.82 * hide, tilt=(0.0, -0.10))
    O["recflag"].location = (2.02, -0.60, zr + 0.05)
    O["recflag"].scale = (hide, hide, hide)
    O["whale"].location = (-1.62, -0.66, zmap(2992, m) + 0.35 + 0.07 * math.sin(t * 1.5))
    O["whale"].rotation_euler.y = 0.04 * math.sin(t * 1.9)
    e = kit.ramp(t, T_EV, T_EV + 1.3)
    e = e + 0.04 * math.sin(math.pi * kit.ramp(t, T_EV + 0.9, T_EV + 1.7))     # settles with a small overshoot
    O["everest"].scale = (1, 1, e) if e > 0.002 else (0, 0, 0)
    # camera: rides down with the subject, then one pull-out to the whole column
    kw = kit.ramp(t, T_PULL, T_PULL + 2.0)
    tgt = kit.Vector((0, 0, feet + 0.25)).lerp(kit.Vector((0, 0, 8.55)), kw)
    lens = 1.0 / kit.lerp(1.0 / 128.0, 1.0 / 50.5, kw)        # blend the field of view, not the focal length
    kit.aim(M, tgt, az=-90, el=5, dist=40.0, lens=lens, focus=(0, PY, tgt.z))
    peak = ZB + HE
    return {"pts": {"you": (0, PY, feet + 1.95), "body": (0, PY, feet + 0.64), "feet": (0, PY, feet),
                    "diver": (-1.72, -0.62, zmap(40, m) + 0.85), "rec": (1.75, -0.62, zmap(332, m) + 0.95),
                    "dark": (1.55, -0.3, zmap(1000, m)), "whale": (-1.62, -0.66, zmap(2992, m) + 0.95),
                    "wreck": (1.76, -0.55, zmap(3800, m) + 0.85), "boat": (1.45, 0.05, ZS + 1.0),
                    "surf": (2.05, -0.3, ZS), "peak": (2.05, -0.3, peak), "top": (0.02, -0.62, peak),
                    "ev": (0.0, -0.62, ZB + HE * 0.42), "floor": (0, PY, ZB)},
            "depth": round(depth, 1), "morph": round(m, 4), "ev": round(min(e, 1.0), 4), "s": round(s, 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

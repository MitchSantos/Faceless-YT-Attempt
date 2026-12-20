"""CuboLab: "Quantas células você faz por segundo?" (a clay bone with a cutaway window spits out little red discs
onto a clay blood vessel that runs past VOCÊ, a rack of "your cells" and a pair of clay lungs).

Facts shown (all "cerca de"): you make about 2 million red blood cells (hemácias) every second, in the bone marrow;
each one lives about 120 days; the body has about 25 trillion of them, most of all your cells; they carry oxygen.
The counter is honest arithmetic on the real clock of the video: new red cells = 2 million x seconds since 0:00.
The stream of discs is a symbol (5 a second), not to scale. The rack of 12 tokens (10 red discs, 2 other cells)
shows the share of red cells among your cells (25 of about 30 trillion, about 83 %; 10 of 12 is 83 %).
The hero disc's age tag is a time-lapse (0 to 120 days in a few seconds) and says so with its own label.
Everything is a pure function of the frame index (the disc paths are planned once at import, deterministically).
    python tools/explainer/hemacias.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 45.5
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- facts ----
PER_SEC = 2_000_000
LIFE_DAYS = 120

# ---- timing (keep in step with hemacias_overlay.py) ----
T_FILL0, T_FILL_DT = 17.0, 0.14           # the rack fills: 12 tokens, one every 0.14 s
T_AGE0, T_AGE1 = 21.6, 24.0               # the hero disc ages 0 -> 120 days (time-lapse)
T_DIE, T_NEW = 24.1, 24.5                 # it puffs away; a new one pops into its slot
T_ANS, T_CARD = 37.4, 40.5

# ---- layout (x across the screen, z up, the camera looks along +y) ----
BONE_X, BONE_Y = -1.45, 0.75
SHAFT = (0.92, 0.86, 2.6)                 # the bone's shaft (a rounded clay block), z from 0.55 to 3.15
SHAFT_Z = 1.85
FACE_Y = BONE_Y - SHAFT[1] / 2 - 0.035    # front of the marrow window
PANEL_Z, PANEL_H, PANEL_W = 1.72, 1.9, 0.62
YT = -0.62                                # the vessel (trough) centre line
FLOOR_TOP = 0.21                          # top of the vessel's floor
R = 0.157                                 # disc radius
ZD = FLOOR_TOP + R                        # disc centre when it rolls
YOU_X, YOU_Y, YOU_S = 0.05, 0.22, 1.3
RACK_X, RACK_Y = 1.95, 0.85
RACK_P = 0.62
SHELF_Z = (0.12, 0.82, 1.52)              # top of each shelf
TOK_S = 1.55                              # rack tokens are the disc mesh at this scale
LUNG_X, LUNG_Y = 4.6, 0.8
X_HIDE = 6.0                              # discs vanish into the arch here

# the disc stream
DT, BUD, FLY = 0.2, 0.45, 0.75
XLD, VROLL = -0.55, 1.75
K0, K1 = -32, int(END / DT) + 4
N_DISC, N_BEAD = 30, 8

# camera views (centre x, centre z, frame height in units at the target)
HOOK = (-0.8, 1.9, 6.2)
WIDE = (0.4, 1.55, 9.6)
MARROW = (-1.45, 1.75, 3.4)
LUNG = (3.7, 1.5, 6.6)
RACK = (1.5, 1.45, 7.0)
HERO = (1.55, 1.55, 6.4)
CLOSE = (-0.65, 1.9, 7.4)
CARDV = (-0.65, 1.2, 8.0)
CAM = [(2.4, 4.3, WIDE), (8.4, 9.9, MARROW), (11.9, 13.9, LUNG), (15.4, 17.0, RACK), (20.8, 22.0, HERO),
       (26.2, 28.0, WIDE), (29.6, 34.6, CLOSE), (39.8, 41.0, CARDV)]


def _plan():
    """Per disc k: launch time, launch point, vessel y offset, start speed, and when it passes the lungs."""
    out = {}
    for k in range(K0, K1):
        rng = random.Random(1000 + k)
        x0 = BONE_X + rng.uniform(-0.19, 0.19)
        z0 = rng.uniform(1.0, 2.35)
        yj = 0.07 if k % 2 else -0.07
        v0 = (XLD - x0) / FLY
        e = dict(tk=k * DT, x0=x0, z0=z0, yj=yj, v0=v0, wob=rng.uniform(0, 6.28))
        lo, hi = 0.0, 20.0                      # time after landing when it reaches the lungs
        for _ in range(50):
            mid = (lo + hi) / 2
            if roll_x(e, mid) < LUNG_X:
                lo = mid
            else:
                hi = mid
        e["tg"] = e["tk"] + FLY + lo
        out[k] = e
    return out


def roll_x(e, tau):
    """x along the vessel tau seconds after landing (starts at the flight's speed, settles at VROLL)."""
    return XLD + e["v0"] * tau + (VROLL - e["v0"]) * (tau - (1 - math.exp(-tau * 6)) / 6)


PLAN = _plan()


def disc_state(k, t):
    """(x, y, z, spin, scale) of disc k at time t, or None when it is not on screen."""
    e = PLAN[k]
    tk = e["tk"]
    if t < tk - BUD:
        return None
    if t < tk:                                   # budding on the marrow, growing
        u = (t - tk + BUD) / BUD
        s = kit.ease(u)
        w = 0.05 * math.sin(t * 19 + e["wob"]) * s
        return e["x0"], FACE_Y - 0.01 - 0.07 * s, e["z0"], w, 0.25 + 0.75 * s
    if t < tk + FLY:                             # the hop out of the bone, into the vessel
        u = (t - tk) / FLY
        x = kit.lerp(e["x0"], XLD, u)
        y = kit.lerp(FACE_Y - 0.08, YT + e["yj"], u)
        z = kit.lerp(e["z0"], ZD, u * u) + 0.7 * 4 * u * (1 - u)
        return x, y, z, -2.4 * u, 1.0
    tau = t - tk - FLY
    x = roll_x(e, tau)
    if x > X_HIDE:
        return None
    z = ZD + 0.11 * math.exp(-tau * 7) * abs(math.sin(tau * 13))
    return x, YT + e["yj"], z, -2.4 - (x - XLD) / R, 1.0


def bead_state(k, t):
    """The oxygen bead that drops from the lungs onto disc k: (x, y, z, scale) or None."""
    e = PLAN[k]
    tg = e["tg"]
    if t < tg - 0.5:
        return None
    if t < tg:
        u = (t - tg + 0.5) / 0.5
        y = kit.lerp(LUNG_Y - 0.2, YT + e["yj"], u)
        z = kit.lerp(1.32, ZD + R + 0.07, u * u)
        return LUNG_X, y, z, kit.ease(u / 0.3)
    d = disc_state(k, t)
    if d is None:
        return None
    return d[0], d[1], d[2] + R + 0.07, 1.0


# ---- helpers ----
def blob(name, loc, radii, m, seg=24):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def disc_mesh(m):
    """A red blood cell: a fat ring with a thinner middle (the dimple), axis along y, radius R."""
    bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.052, major_segments=36, minor_segments=12,
                                     location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
    a = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=0.108, depth=0.05, location=(0, 0, 0),
                                        rotation=(math.pi / 2, 0, 0))
    b = bpy.context.object
    for o in (a, b):
        for p in o.data.polygons:
            p.use_smooth = True
    bpy.ops.object.select_all(action="DESELECT")
    a.select_set(True)
    b.select_set(True)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    a.name = "discSrc"
    a.data.materials.append(m)
    return a


def eyes_on(M, root, z, gap, size, y):
    out = []
    for sx in (-1, 1):
        e = box("eye", (sx * gap, y, z), size, M["eye"], 0.008)
        e.parent = root
        out.append(e)
    return out


def build():
    rng = random.Random(50)
    sc, M = kit.start("B")
    rbc = mat("rbc", (0.72, 0.07, 0.05))
    bone_m = mat("bone", (0.93, 0.87, 0.74))
    rim_m = mat("boneRim", (0.97, 0.93, 0.84))
    marrow = mat("marrow", (0.50, 0.15, 0.14))
    sponge = mat("sponge", (0.68, 0.32, 0.29))
    vessel = mat("vessel", (0.76, 0.48, 0.44))
    vessel_in = mat("vesselIn", (0.56, 0.30, 0.28))
    lung_m = mat("lung", (0.88, 0.58, 0.56))
    o2_m = mat("o2", (0.40, 0.66, 0.90), emit=(0.40, 0.66, 0.90), strength=0.25)

    # the model's base and the far wall
    box("base", (2.0, 0.25, -0.36), (9.7, 3.1, 0.5), M["baseA"], 0.08)
    box("rim", (2.0, 0.25, -0.07), (9.52, 2.92, 0.12), M["baseB"], 0.04)
    box("top", (2.0, 0.25, 0.0), (9.4, 2.8, 0.06), M["floor"][0], 0.02)
    box("backwall", (0, 4.2, 10), (70, 0.4, 30), mat("backwall", (0.30, 0.40, 0.40)), 0.0)

    # the bone: a rounded shaft, two knobs at each end, a cutaway window into the red marrow
    box("shaft", (BONE_X, BONE_Y, SHAFT_Z), SHAFT, bone_m, 0.16)
    for z in (0.45, 3.24):
        for sx in (-1, 1):
            blob("knob", (BONE_X + sx * 0.26, BONE_Y, z), (0.42, 0.40, 0.40), bone_m, 32)
    box("panel", (BONE_X, FACE_Y + 0.02, PANEL_Z), (PANEL_W, 0.07, PANEL_H), marrow, 0.025)
    for sz in (-1, 1):
        box("winBar", (BONE_X, FACE_Y + 0.01, PANEL_Z + sz * (PANEL_H / 2 + 0.03)), (PANEL_W + 0.16, 0.10, 0.08), rim_m, 0.03)
    for sx in (-1, 1):
        box("winBar", (BONE_X + sx * (PANEL_W / 2 + 0.04), FACE_Y + 0.01, PANEL_Z), (0.08, 0.10, PANEL_H + 0.14), rim_m, 0.03)
    srng = random.Random(7)
    for _ in range(26):                          # the spongy inside
        x = BONE_X + srng.uniform(-0.25, 0.25)
        z = PANEL_Z + srng.uniform(-0.86, 0.86)
        r = srng.uniform(0.03, 0.06)
        blob("sponge", (x, FACE_Y - 0.005, z), (r, r * 0.5, r), sponge, 12)

    # the vessel: an open clay channel along the front, into an arch at the far end
    x0v, x1v = -2.45, 6.65
    box("vFloor", ((x0v + x1v) / 2, YT, 0.12), (x1v - x0v, 0.66, 0.18), vessel, 0.05)
    box("vIn", ((x0v + x1v) / 2, YT, FLOOR_TOP - 0.004), (x1v - x0v - 0.1, 0.5, 0.02), vessel_in, 0.008)
    box("vBack", ((x0v + x1v) / 2, YT + 0.30, 0.33), (x1v - x0v, 0.07, 0.24), vessel, 0.03)
    box("vFront", ((x0v + x1v) / 2, YT - 0.30, 0.27), (x1v - x0v, 0.07, 0.12), vessel, 0.03)
    for sx in (-1, 1):
        box("archLeg", (6.25 + sx * 0.32, YT, 0.45), (0.16, 0.8, 0.7), M["baseB"], 0.05)
    box("archTop", (6.25, YT, 0.86), (0.84, 0.8, 0.18), M["baseB"], 0.06)
    box("archDark", (6.3, YT + 0.1, 0.5), (0.5, 0.5, 0.56), M["dark"], 0.02)

    # the lungs on a little stand
    box("lungFoot", (LUNG_X, LUNG_Y + 0.15, 0.08), (0.6, 0.45, 0.1), M["baseB"], 0.04)
    kit.cyl("lungPost", (LUNG_X, LUNG_Y + 0.25, 0.7), 0.06, 1.2, M["dark"], 16)
    lobes = [blob("lobe", (LUNG_X + sx * 0.31, LUNG_Y, 1.78), (0.29, 0.22, 0.46), lung_m, 32) for sx in (-1, 1)]
    lungs = kit.group("lungs", lobes, (0, 0, 0))
    kit.cyl("trachea", (LUNG_X, LUNG_Y, 2.42), 0.075, 0.42, M["trim"], 20)
    for sx in (-1, 1):
        kit.cyl("bronchus", (LUNG_X + sx * 0.13, LUNG_Y, 2.18), 0.05, 0.3, M["trim"], 16, (0, sx * 0.9, 0))

    # the rack of "your cells": three shelves, 4 slots each, a pale back
    box("rackBack", (RACK_X, RACK_Y + 0.27, 1.2), (2.7, 0.06, 2.3), mat("rackBack", (0.80, 0.70, 0.55)), 0.03)
    for sx in (-1, 1):
        box("rackSide", (RACK_X + sx * 1.36, RACK_Y, 1.2), (0.1, 0.6, 2.36), M["shelf"], 0.03)
    for z in SHELF_Z:
        box("shelf", (RACK_X, RACK_Y, z - 0.04), (2.72, 0.6, 0.08), M["shelf"], 0.02)
    box("rackTop", (RACK_X, RACK_Y, 2.3), (2.82, 0.62, 0.1), M["shelf"], 0.03)

    src = disc_mesh(rbc)
    dm = src.data
    discs = []
    for _ in range(N_DISC):
        o = bpy.data.objects.new("disc", dm)
        bpy.context.collection.objects.link(o)
        o.scale = (0, 0, 0)
        discs.append(o)
    src.scale = (0, 0, 0)
    bead_src = kit.ball("beadSrc", (0, 0, 0), 0.075, o2_m, 16)
    beads = [bead_src] + [bpy.data.objects.new("bead", bead_src.data) for _ in range(N_BEAD - 1)]
    for o in beads[1:]:
        bpy.context.collection.objects.link(o)
    for o in beads:
        o.scale = (0, 0, 0)

    # the rack tokens: 10 red discs (with faces) and 2 other cells
    tokens = []
    order = [(0, c) for c in range(4)] + [(1, c) for c in range(4)] + [(2, 0), (2, 1)] + [(2, 2), (2, 3)]
    others = [mat("cellA", (0.62, 0.68, 0.48)), mat("cellB", (0.82, 0.66, 0.42))]
    nuc = mat("nucleus", (0.36, 0.30, 0.42))
    hero_m = kit.color_mat("heroDisc")
    for j, (row, c) in enumerate(order):
        loc = (RACK_X + (c - 1.5) * RACK_P, RACK_Y - 0.05, SHELF_Z[row] + 0.25)
        e = kit.group("token", [], loc)
        if j < 10:
            d = bpy.data.objects.new("tokDisc", dm)
            bpy.context.collection.objects.link(d)
            d.parent = e
            d.scale = (TOK_S, TOK_S, TOK_S)
            d.rotation_euler = (0, 0.3 * j, 0)
            eyes_on(M, e, 0.045, 0.055, (0.045, 0.02, 0.075), -0.045)
        else:
            body = blob("cell", (0, 0, -0.01), (0.25, 0.17, 0.23), others[j - 10], 28)
            body.parent = e
            n = blob("nucleus", (0.05, -0.11, -0.07), (0.07, 0.05, 0.06), nuc, 16)
            n.parent = e
            eyes_on(M, e, 0.06, 0.07, (0.05, 0.02, 0.08), -0.165)
        tokens.append(e)
    hero_slot = 9                                  # top row, second from the left
    hero_disc = next(o for o in tokens[hero_slot].children if o.name.startswith("tokDisc"))
    hero_disc.data = dm.copy()
    hero_disc.data.materials[0] = hero_m
    hero_disc.color = (0.72, 0.07, 0.05, 1)
    new_hero = kit.group("newHero", [], tokens[hero_slot].location)
    d = bpy.data.objects.new("tokDisc", dm)
    bpy.context.collection.objects.link(d)
    d.parent = new_hero
    d.scale = (TOK_S, TOK_S, TOK_S)
    eyes_on(M, new_hero, 0.045, 0.055, (0.045, 0.02, 0.075), -0.045)
    hero_eyes = [o for o in tokens[hero_slot].children if o.name.startswith("eye")]

    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S

    key = M["_key"]
    key.location = (-8, -13, 16)
    key.data.energy, key.data.size = 3300, 8.0
    key.rotation_euler = (V((1.0, 0, 1.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    dl = bpy.data.lights.new("fill", "AREA")
    dl.energy, dl.color, dl.size = 800, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", dl)
    sc.collection.objects.link(o)
    o.location = (7.0, -12, 2.0)
    o.rotation_euler = (V((1.5, 0, 1.2)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, discs=discs, beads=beads, lungs=lungs, tokens=tokens, hero=hero_disc,
                    hero_eyes=hero_eyes, new_hero=new_hero, hero_slot=hero_slot)


def age(t):
    """The hero disc's age in days (time-lapse) and how worn out it looks (0..1)."""
    k = min(max((t - T_AGE0) / (T_AGE1 - T_AGE0), 0.0), 1.0)
    return LIFE_DAYS * k, k


def cam_view(t):
    cur = HOOK
    for t0, t1, v in CAM:
        k = kit.ramp(t, t0, t1)
        if k > 0:
            cur = tuple(kit.lerp(a, b, k) for a, b in zip(cur, v))
    return cur


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]

    # the stream of discs and oxygen beads
    for o in O["discs"]:
        o.scale = (0, 0, 0)
    for o in O["beads"]:
        o.scale = (0, 0, 0)
    k_lo = max(K0, int(math.floor((t - 8.0) / DT)))
    k_hi = min(K1 - 1, int(math.ceil((t + BUD) / DT)))
    for k in range(k_lo, k_hi + 1):
        s = disc_state(k, t)
        if s is not None:
            o = O["discs"][k % N_DISC]
            x, y, z, spin, sc_ = s
            o.location = (x, y, z)
            o.rotation_euler = (0, spin, 0)
            o.scale = (sc_, sc_, sc_)
        b = bead_state(k, t)
        if b is not None:
            o = O["beads"][k % N_BEAD]
            o.location = b[:3]
            o.scale = (b[3],) * 3

    # the lungs breathe slowly
    br = 1 + 0.035 * math.sin(2 * math.pi * t / 3.2)
    O["lungs"].scale = (br, br, br)
    O["lungs"].location = (LUNG_X * (1 - br), LUNG_Y * (1 - br), 1.78 * (1 - br))

    # the rack fills; the hero ages, puffs away, and a new one takes its slot
    days, worn = age(t)
    for j, e in enumerate(O["tokens"]):
        s = kit.pop(t, T_FILL0 + j * T_FILL_DT, 0.3)
        if j == O["hero_slot"]:
            s *= 1 - kit.smooth((t - T_DIE) / 0.25) if t >= T_DIE else 1.0
            s *= 1 + 0.25 * math.sin(math.pi * min(max((t - T_DIE) / 0.25, 0), 1))
        loc0 = e.location
        e.scale = (s, s, s) if s > 0.01 else (0, 0, 0)
        if j == O["hero_slot"]:
            e.scale = (s * (1 - 0.10 * worn), s, s * (1 - 0.16 * worn)) if s > 0.01 else (0, 0, 0)
            e.rotation_euler = (0, 0.10 * worn * math.sin(t * 3.0), 0)
            loc0.z = SHELF_Z[2] + 0.25 - 0.039 * worn
        else:
            e.rotation_euler = (0, 0.06 * math.sin(t * 2.0 + j), 0) if s > 0.99 else (0, 0, 0)
    c0, c1 = (0.72, 0.07, 0.05), (0.64, 0.52, 0.46)
    O["hero"].color = (*(kit.lerp(a, b, worn) for a, b in zip(c0, c1)), 1)
    for e in O["hero_eyes"]:
        e.scale.z = 1 - 0.6 * worn
    ns = kit.pop(t, T_NEW, 0.35)
    O["new_hero"].scale = (ns, ns, ns) if ns > 0.01 else (0, 0, 0)

    # VOCÊ: startled by the bone in the hook, then watches; looks at the rack; cheers at the answer
    look_rack = kit.ramp(t, 15.6, 16.6) * (1 - kit.ramp(t, 26.2, 27.2))
    look_bone = 1 - kit.ramp(t, 2.6, 3.4)
    ang = math.radians(-90 - 32 * look_bone + 50 * look_rack)
    hop = 0.0
    for t0, hh in ((0.0, 0.0), (T_ANS, 0.16), (T_ANS + 0.55, 0.16), (T_ANS + 1.1, 0.12)):
        if t0 <= t <= t0 + 0.5 and hh:
            hop += hh * math.sin(math.pi * (t - t0) / 0.5)
    if t < 2.4:                                    # the startle: a little jump back
        hop += 0.12 * max(0.0, math.sin(math.pi * min(t / 0.6, 1.0))) * (1 if t < 0.6 else 0)
    cheer = (t < 2.5) or (T_ANS <= t < T_ANS + 1.7)
    kit.pose_person(you, (YOU_X, YOU_Y, 0.03 + hop), (math.cos(ang), math.sin(ang)), False, t, 1.0, arms_up=cheer)
    ar = you["parts"]["arrow"]
    ar.scale = (0.72, 0.72, 0.72)
    ar.location.z = 1.5 + 0.04 * math.sin(t * 5.0)

    # camera: a chain of eased moves between the views
    cx, cz, fh = cam_view(t)
    kit.aim(M, (cx, 0.0, cz), az=-90, el=12, dist=40.0, lens=36.0 * 40.0 / fh, focus=(cx, 0.1, cz))
    M["_cam"].data.dof.aperture_fstop = 1.2

    tok = O["tokens"]
    return {"pts": {"you": (YOU_X, YOU_Y, 0.03 + hop + 1.78 * YOU_S), "bone": (BONE_X, BONE_Y, 3.72),
                    "boneSide": (BONE_X - 0.78, BONE_Y - 0.4, 2.55),
                    "marrow": (BONE_X, FACE_Y, PANEL_Z - PANEL_H / 2 - 0.12), "lung": (LUNG_X, LUNG_Y, 2.72),
                    "o2": (LUNG_X + 0.85, YT, 0.85), "vessel": (0.9, YT - 0.3, 0.1),
                    "rackL": tuple(V(tok[8].location) + V((RACK_P / 2, 0, 0.42))),
                    "rackR": tuple(V(tok[10].location) + V((RACK_P / 2, 0, 0.42))),
                    "hero": tuple(V(tok[O["hero_slot"]].location) + V((0, 0, 0.45)))},
            "days": round(days, 2), "dead": bool(t >= T_DIE), "new": bool(t >= T_NEW)}


if __name__ == "__main__":
    kit.run(build, pose, N)

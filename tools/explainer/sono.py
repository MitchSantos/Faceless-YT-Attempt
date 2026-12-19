"""CuboLab: "24 horas sem dormir: o que acontece?" (clay bedroom with a desk, a wall clock and a window).

Facts shown: after about 17 hours awake, performance on attention and reaction tests is like a blood alcohol
level of 0.05%; after about 24 hours it is like 0.10% (Dawson & Reid 1997; Williamson & Feyer 2000). After a
night without sleep the brain takes microsleeps: blackouts of a few seconds that you do not notice. Coffee
masks the tiredness, only sleep fixes it.
The subject woke up at 07:00, so the clock and the window show 07:00 + hours awake.
    python tools/explainer/sono.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
from mathutils import Euler  # noqa: E402

END = 46.0
N = int(END * FPS)
V = kit.Vector

# ---- timing (keep in step with sono_overlay.py) ----
T_REW0, T_REW1 = 2.4, 4.0               # the hook (hour 24) rewinds to hour 0
T_GO, T_H17 = 7.5, 13.5                 # the day runs: 0 -> 17 hours awake
T_GO2, T_H24 = 19.5, 24.0               # the small hours: 17 -> 24
T_MS0, T_MS1 = 30.7, 33.9               # the microsleep
T_SLEEP0, T_SLEEP1, T_CARD = 38.4, 39.5, 41.0
PRESS = [(6.1, 0.22), (15.3, 0.9), (25.4, 1.6), (30.9, 3.4)]   # (the button lights up, seconds until the slap)
WAKE = 7.0                              # o'clock
# (time, hours awake); after 24 the clock only creeps
KEYS = [(0, 24.0), (T_REW0, 24.0), (T_REW1, 0.0), (T_GO, 0.0), (T_H17, 17.0), (T_GO2, 17.6), (T_H24, 24.0),
        (END + 1, 24.0 + 0.03 * (END + 1 - T_H24))]
MUG_H = [8.0, 14.0, 20.0, 23.0]          # a new coffee at these hours

# ---- layout ----
YOU = (0.0, 0.50, 0.35)                 # the subject's root (seated)
SIZE = 1.5
DESK_Z, DESK_Y0, DESK_Y1 = 0.90, -0.95, 0.05
WALL_Y = 1.775                          # front face of the back wall
WX, WZ, WH = -0.80, 2.50, 0.50          # window centre and half size
CX, CZ = 0.66, 2.50                     # clock centre
BTN = (0.60, -0.20)
LAMP = (1.02, -0.16)
MUGS = [(-1.02, -0.22), (-0.70, -0.56), (-0.62, -0.10), (-1.05, -0.68)]
NECK = V((0, 0, 0.68))
ARM_REST = (0.235, -0.30, 0.437)
LEG_REST = (0.085, -0.13, 0.215)


def _h_raw(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _hours():
    raw = [_h_raw(i / FPS) for i in range(N + 24)]
    out = []
    for i in range(N):
        w = [raw[min(max(j, 0), len(raw) - 1)] for j in range(i - 5, i + 6)]
        out.append(sum(w) / len(w))
    return out


HRS = _hours()


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def daylight(tod):
    """(day 0..1, twilight 0..1) for a time of day in hours; sunrise around 7, sunset around 18."""
    x = tod % 24.0
    d = kit.ramp(x, 6.0, 9.0) if x < 12 else 1 - kit.ramp(x, 17.0, 19.5)
    tw = math.exp(-((x - 7.0) / 1.1) ** 2) + math.exp(-((x - 18.3) / 1.1) ** 2)
    return d, min(tw, 1.0)


def droop(t):
    """The nod: the head sinks slowly, then jerks back up. One cycle every 2 s."""
    u = ((t + 0.55) % 2.0) / 2.0
    if u < 0.62:
        return kit.smooth(u / 0.62)
    if u < 0.76:
        return 1 - kit.smooth((u - 0.62) / 0.14)
    return 0.0


def press_state(t):
    """(lit, reach 0..1, pushed 0..1) for the reaction button."""
    lit, reach, pushed = False, 0.0, 0.0
    for k, (t_on, delay) in enumerate(PRESS):
        tp = t_on + delay
        m = 0.30 if k == 3 else min(0.55, 0.10 + 0.3 * delay)
        lit = lit or t_on <= t < tp
        reach = max(reach, kit.ramp(t, tp - m, tp) * (1 - kit.ramp(t, tp + 0.25, tp + 0.7)))
        pushed = max(pushed, kit.ramp(t, tp - 0.04, tp) * (1 - kit.ramp(t, tp + 0.25, tp + 0.5)))
    return lit, reach, pushed


def body(t, h):
    """How tired the subject looks: lean, head pitch and roll, eyelids (1 = open), eye bags."""
    S = kit.ramp(h, 9.0, 23.0)
    A = kit.ramp(h, 15.0, 21.0)                              # how deep the nods are
    ms = kit.ramp(t, T_MS0, T_MS0 + 0.8) * (1 - kit.smooth((t - T_MS1) / 0.30))
    sl = kit.ramp(t, T_SLEEP0, T_SLEEP1)
    startle = kit.ramp(t, T_MS1, T_MS1 + 0.28) * (1 - kit.ramp(t, T_MS1 + 0.9, T_MS1 + 2.0))
    hook = 1 - kit.ramp(t, 2.0, 2.6)
    calm = (1 - kit.ramp(t, T_MS0 - 0.3, T_MS0 + 0.3) * (1 - kit.ramp(t, T_MS1 + 1.2, T_MS1 + 2.4))) * (1 - sl)
    d = droop(t) * A * calm
    lean = 0.04 + 0.20 * S + 0.10 * d + 0.06 * hook * d
    pitch = 0.08 * S + (0.50 + 0.30 * hook) * d
    roll = 0.16 * S * math.sin(0.9 * t + 0.4)
    lid = (1 - 0.55 * S) * (1 - 0.85 * d)
    blink = (t + 0.9) % 3.1
    if blink < 0.16:
        lid *= 1 - 0.9 * math.sin(math.pi * blink / 0.16)
    lean, pitch, lid = kit.lerp(lean, 0.34, ms), kit.lerp(pitch, 0.62, ms), kit.lerp(lid, 0.07, ms)
    lean, pitch, lid = lean - 0.10 * startle, pitch - 0.12 * startle, kit.lerp(lid, 1.0, startle)
    lean, pitch, lid = kit.lerp(lean, 0.60, sl), kit.lerp(pitch, 0.40, sl), kit.lerp(lid, 0.06, sl)
    roll = kit.lerp(kit.lerp(roll, 0.10, ms), 0.16, sl)
    lean += 0.012 * math.sin(t * 1.6) * max(ms, sl)          # breathing
    return dict(lean=lean, pitch=pitch, roll=roll, lid=lid, bags=kit.ramp(h, 11.0, 21.0), ms=ms, sl=sl,
                startle=startle, S=S)


def build():
    rng = random.Random(11)
    bpy = kit.bpy
    sc, M = kit.start("B")
    kit.slab(M, 5.4, 4.0, tiles=(6, 5))
    box("backdrop", (0, 4.6, 9), (60, 0.4, 26), mat("backdrop", (0.25, 0.37, 0.38)), 0.0)
    wall = mat("roomwall", (0.60, 0.33, 0.26))
    wood_m, wood2 = M["shelf"], mat("wood2", (0.42, 0.26, 0.16))
    box("wall", (0, 1.9, 2.3), (5.2, 0.25, 4.6), wall, 0.05)
    box("skirting", (0, WALL_Y - 0.03, 0.14), (5.1, 0.08, 0.22), M["trim"], 0.03)
    rug = mat("rug", (0.36, 0.44, 0.50))
    box("rug", (0, -0.25, 0.045), (3.9, 2.5, 0.05), rug, 0.02)

    # ---- window: sky pane, sun and moon, hills, frame ----
    sky_m = kit.color_mat("sky", emission=0.42, clay=False)
    sky = box("sky", (WX, WALL_Y - 0.015, WZ), (2 * WH, 0.03, 2 * WH), sky_m, 0.0)
    rot = (math.pi / 2, 0, 0)
    sun = kit.cyl("sun", (0, 0, 0), 0.13, 0.03, mat("sun", (1.0, 0.72, 0.25), emit=(1.0, 0.55, 0.12), strength=1.5, clay=0),
                  32, rot)
    moon = kit.cyl("moon", (0, 0, 0), 0.11, 0.03, mat("moon", (0.95, 0.93, 0.85), emit=(0.9, 0.92, 1.0), strength=0.8, clay=0),
                   32, rot)
    star_m = mat("star", (1, 1, 1), emit=(1.0, 0.97, 0.85), strength=2.5, clay=0)
    stars = [box("star", (WX + dx, WALL_Y - 0.04, WZ + dz), (0.035, 0.02, 0.035), star_m, 0.0)
             for dx, dz in ((-0.33, 0.31), (-0.08, 0.18), (0.25, 0.35), (0.36, 0.08), (-0.25, 0.02), (0.10, 0.39))]
    hill = mat("hill", (0.20, 0.30, 0.22))
    for k, (dx, w, top) in enumerate(((-0.30, 0.50, -0.20), (0.08, 0.50, -0.10), (0.35, 0.38, -0.24))):
        box("hill", (WX + dx, WALL_Y - 0.085 - 0.004 * k, WZ - WH + (top + WH) / 2), (w, 0.05, top + WH), hill, 0.06)
    fy = WALL_Y - 0.12
    for sx in (-1, 1):
        box("frameV", (WX + sx * WH, fy, WZ), (0.13, 0.14, 2 * WH + 0.13), M["trim"], 0.035)
        box("frameH", (WX, fy + 0.012, WZ + sx * WH), (2 * WH - 0.06, 0.12, 0.13), M["trim"], 0.035)
    box("mullV", (WX, fy, WZ), (0.06, 0.10, 2 * WH), M["trim"], 0.02)
    box("mullH", (WX, fy + 0.012, WZ), (2 * WH, 0.08, 0.06), M["trim"], 0.02)
    box("sill", (WX, fy - 0.06, WZ - WH - 0.10), (2 * WH + 0.36, 0.26, 0.09), M["trim"], 0.03)

    # ---- wall clock (one bold hour hand: the day runs too fast for a minute hand) ----
    kit.cyl("clockRim", (CX, WALL_Y - 0.03, CZ), 0.47, 0.10, wood2, 48, rot)
    kit.cyl("clockFace", (CX, WALL_Y - 0.07, CZ), 0.40, 0.08, M["white"], 48, rot)
    for k in range(12):
        a = k * math.pi / 6
        big = k % 3 == 0
        tk = box("tick", (CX + 0.32 * math.sin(a), WALL_Y - 0.115, CZ + 0.32 * math.cos(a)),
                 (0.045 if big else 0.028, 0.02, 0.10 if big else 0.06), M["dark"], 0.008)
        tk.rotation_euler = (0, a, 0)
    hand = box("hand", (0, 0, 0.10), (0.07, 0.035, 0.27), M["red"], 0.02)
    pivot = kit.group("handPivot", [hand], (CX, WALL_Y - 0.14, CZ))
    kit.cyl("clockCap", (CX, WALL_Y - 0.15, CZ), 0.05, 0.05, M["dark"], 20, rot)

    # ---- bed under the window (nobody in it) ----
    box("bedFrame", (-1.55, 1.12, 0.36), (1.9, 1.1, 0.60), wood2, 0.06)
    box("mattress", (-1.55, 1.10, 0.76), (1.8, 1.02, 0.26), M["white"], 0.09)
    box("blanket", (-1.20, 1.07, 0.80), (1.14, 1.08, 0.26), mat("blanket", (0.36, 0.44, 0.58)), 0.09)
    box("pillow", (-2.12, 1.10, 0.96), (0.50, 0.74, 0.18), mat("pillow", (0.90, 0.84, 0.72)), 0.08)
    box("headboard", (-2.50, 1.12, 0.80), (0.14, 1.14, 1.50), wood2, 0.05)

    # ---- desk and chair ----
    yc, dd = (DESK_Y0 + DESK_Y1) / 2, DESK_Y1 - DESK_Y0
    box("deskTop", (0, yc, DESK_Z - 0.05), (3.0, dd, 0.10), wood_m, 0.035)
    box("deskFront", (0, DESK_Y0 + 0.12, 0.47), (2.7, 0.08, 0.72), wood2, 0.03)
    for sx in (-1, 1):
        box("deskSide", (sx * 1.38, yc, 0.43), (0.10, dd - 0.10, 0.80), wood2, 0.03)
    box("drawer", (0.85, DESK_Y0 + 0.07, 0.62), (0.70, 0.05, 0.22), wood_m, 0.02)
    box("knob", (0.85, DESK_Y0 + 0.03, 0.62), (0.10, 0.05, 0.06), M["trim"], 0.02)
    box("seat", (0, YOU[1] + 0.03, 0.50), (0.74, 0.70, 0.10), wood2, 0.04)
    box("chairBack", (0, YOU[1] + 0.36, 0.95), (0.74, 0.09, 0.95), wood2, 0.04)
    box("chairPost", (0, YOU[1] + 0.03, 0.24), (0.16, 0.16, 0.44), M["dark"], 0.03)
    box("paper", (-0.02, -0.52, DESK_Z + 0.008), (0.52, 0.40, 0.016), M["white"], 0.004, rot=0.08)
    box("pencil", (0.24, -0.72, DESK_Z + 0.02), (0.30, 0.035, 0.035), mat("pencil", (0.85, 0.62, 0.18)), 0.012, rot=0.5)

    # ---- the reaction button ----
    kit.cyl("btnBase", (BTN[0], BTN[1], DESK_Z + 0.04), 0.19, 0.08, M["dark"], 28)
    btn = kit.cyl("btn", (BTN[0], BTN[1], DESK_Z + 0.12), 0.14, 0.10, kit.color_mat("btn", emission=2.6, clay=False), 28)

    # ---- desk lamp ----
    shade_m = mat("shade", (0.80, 0.58, 0.20))
    kit.cyl("lampBase", (LAMP[0], LAMP[1], DESK_Z + 0.03), 0.15, 0.06, M["dark"], 24)
    box("lampStem", (LAMP[0], LAMP[1], DESK_Z + 0.36), (0.05, 0.05, 0.62), M["dark"], 0.02)
    arm = box("lampArm", (LAMP[0] - 0.13, LAMP[1] - 0.04, DESK_Z + 0.66), (0.32, 0.05, 0.05), M["dark"], 0.02)
    arm.rotation_euler = (0, 0.0, 0.3)
    hx, hy, hz = LAMP[0] - 0.33, LAMP[1] - 0.10, DESK_Z + 0.63
    shade = box("lampShade", (hx, hy, hz), (0.30, 0.28, 0.17), shade_m, 0.06)
    shade.rotation_euler = (0, -0.30, 0.3)
    bulb = box("lampBulb", (hx - 0.025, hy - 0.01, hz - 0.08), (0.20, 0.17, 0.05), kit.color_mat("bulb", emission=4.0, clay=False), 0.02)
    bulb.rotation_euler = (0, -0.30, 0.3)
    ld = bpy.data.lights.new("lamp", "POINT")
    ld.color, ld.shadow_soft_size = (1.0, 0.70, 0.36), 0.18
    lamp = bpy.data.objects.new("lamp", ld)
    sc.collection.objects.link(lamp)
    lamp.location = (hx - 0.16, hy - 0.16, hz - 0.30)

    # ---- coffee mugs ----
    coffee = mat("coffee", (0.14, 0.08, 0.05), 0.5)
    mugs = []
    for k, (mx, my) in enumerate(MUGS):
        cup_m = M["white"] if k % 2 == 0 else mat(f"cup{k}", (0.72, 0.40, 0.30))
        parts = [kit.cyl("mug", (0, 0, 0.10), 0.10, 0.20, cup_m, 24),
                 kit.cyl("coffee", (0, 0, 0.196), 0.078, 0.012, coffee, 24, smooth_shade=False),
                 box("handle", (0.125, 0, 0.10), (0.07, 0.045, 0.12), cup_m, 0.02)]
        g = kit.group("mug", parts, (mx, my, DESK_Z))
        g.rotation_euler.z = rng.uniform(-0.9, 0.9)
        mugs.append(g)

    # ---- the subject ----
    you = kit.person(M, rng, you=True, marker=False)
    you["size"] = SIZE
    P = you["parts"]
    bag_m = mat("bags", (0.42, 0.25, 0.30))
    for nm, sx in (("bagL", -1), ("bagR", 1)):
        P[nm] = box(nm, (sx * 0.10, -0.203, 0.787), (0.09, 0.014, 0.035), bag_m, 0.006)
        P[nm].parent = you["root"]
    you["rest"] = {nm: P[nm].location.copy() for nm in ("head", "hair", "eyeL", "eyeR", "bagL", "bagR")}

    # ---- light: the key plays the window light, a weak fill, the desk lamp ----
    key = M["_key"]
    key.location = (-7, -8, 10)
    key.data.size = 6.0
    key.rotation_euler = (V((0, 0, 1.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 260, (1.0, 0.9, 0.8), 5.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    fill.location = (4, -10, 3)
    fill.rotation_euler = (V((0, 0, 1.5)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, sky=sky, sun=sun, moon=moon, stars=stars, pivot=pivot, btn=btn, bulb=bulb,
                    lamp=lamp, mugs=mugs, key=key, fill=fill)


def orb(o, s):
    """Put the sun or the moon on its arc across the window (s: 0 rising .. 1 setting)."""
    if 0.0 <= s <= 1.0:
        o.location = (WX - 0.31 * math.cos(math.pi * s), WALL_Y - 0.055, WZ - 0.35 + 0.61 * math.sin(math.pi * s))
        o.scale = (1, 1, 1)
    else:
        o.scale = (0, 0, 0)


def pose(sc, O, i):
    t = i / FPS
    h = HRS[i]
    M, you = O["M"], O["you"]
    P, rest = you["parts"], you["rest"]
    tod = WAKE + h
    day, tw = daylight(tod)

    # ---- window, clock, light ----
    col = mix(mix((0.03, 0.05, 0.15), (0.28, 0.54, 0.90), day), (1.0, 0.48, 0.20), 0.8 * tw * (0.35 + 0.65 * min(1, day * 3 + 0.25)))
    O["sky"].color = (*col, 1)
    x = tod % 24.0
    orb(O["sun"], (x - 6.0) / 12.0)
    orb(O["moon"], ((x - 18.0) % 24.0) / 12.0)
    night = 1 - kit.ramp(day, 0.02, 0.22)
    for k, s in enumerate(O["stars"]):
        tws = night * (0.8 + 0.2 * math.sin(t * 3.0 + k * 1.7))
        s.scale = (tws, 1, tws)
    O["pivot"].rotation_euler = (0, 2 * math.pi * tod / 12.0, 0)
    key = O["key"]
    key.data.energy = 1080 * (0.28 + 0.72 * day)
    key.data.color = mix(mix((0.45, 0.60, 1.0), (1.0, 0.88, 0.72), day), (1.0, 0.56, 0.30), 0.6 * tw)
    O["fill"].data.energy = 260 * (0.30 + 0.70 * day)
    O["fill"].data.color = mix((0.55, 0.68, 1.0), (1.0, 0.9, 0.8), day)
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*mix((0.08, 0.12, 0.26), (0.30, 0.24, 0.20), day), 1)
    bg.inputs["Strength"].default_value = kit.lerp(0.22, 0.27, day)
    lamp_k = kit.ramp(h, 10.3, 11.3)
    O["lamp"].data.energy = 95 * lamp_k
    O["bulb"].color = (*mix((0.10, 0.07, 0.04), (1.0, 0.74, 0.36), lamp_k), 1)

    # ---- coffee mugs pop in as the hours pass; they hop when the caption points at them ----
    n_mugs = 0
    for k, g in enumerate(O["mugs"]):
        s = kit.pop(h, MUG_H[k], 0.9)
        n_mugs += h >= MUG_H[k]
        hop = 0.07 * abs(math.sin((t - 38.2) * 9.0 - k * 0.7)) * kit.ramp(t, 38.2, 38.4) * (1 - kit.ramp(t, 39.4, 40.0))
        g.scale = (s, s, s)
        g.location.z = DESK_Z + hop

    # ---- the button ----
    lit, reach, pushed = press_state(t)
    pulse = 0.85 + 0.15 * math.sin(t * 14.0)
    O["btn"].color = (1.0 * pulse, 0.62 * pulse, 0.10 * pulse, 1) if lit else (0.07, 0.035, 0.02, 1)
    O["btn"].location.z = DESK_Z + 0.12 - 0.05 * pushed

    # ---- the subject ----
    b = body(t, h)
    a = b["lean"]
    kit.pose_person(you, YOU, (0.0, -1.0), False, t, 1.0, tilt=(a, 0.0))
    ca, sa = math.cos(a), math.sin(a)

    def fixed(p, rx):
        """Local transform that keeps a limb where it is in the room while the body leans by a."""
        return (p[0], p[1] * ca + p[2] * sa, -p[1] * sa + p[2] * ca), (rx - a, 0.0, 0.0)
    for nm, sx in (("legL", -1), ("legR", 1)):
        P[nm].location, P[nm].rotation_euler = fixed((sx * LEG_REST[0], LEG_REST[1], LEG_REST[2]), math.pi / 2)
    sl = b["sl"]
    lx, ly, lz = kit.lerp(ARM_REST[0], 0.15, sl), kit.lerp(ARM_REST[1], -0.40, sl), ARM_REST[2] + 0.10 * b["startle"]
    P["armL"].location, P["armL"].rotation_euler = fixed((-lx, ly, lz), math.pi / 2)
    rx_ = kit.lerp(kit.lerp(ARM_REST[0], 0.15, sl), 0.40, reach)
    ry_ = kit.lerp(kit.lerp(ARM_REST[1], -0.40, sl), -0.335, reach)
    rz_ = kit.lerp(ARM_REST[2], 0.565 - 0.033 * pushed, reach) + 0.22 * math.sin(math.pi * reach) * (1 - pushed)
    P["armR"].location, P["armR"].rotation_euler = fixed((rx_, ry_, rz_), math.pi / 2 - 0.25 * math.sin(math.pi * reach))
    R = Euler((b["pitch"], b["roll"], 0.0), "XYZ").to_matrix()
    for nm in ("head", "hair", "eyeL", "eyeR", "bagL", "bagR"):
        P[nm].location = NECK + R @ (rest[nm] - NECK)
        P[nm].rotation_euler = (b["pitch"], b["roll"], 0.0)
    for nm in ("eyeL", "eyeR"):
        P[nm].scale = (1, 1, max(b["lid"], 0.06))
    for nm in ("bagL", "bagR"):
        P[nm].scale = (b["bags"],) * 3

    # ---- camera: close for the hook, the room for the long day, close again for the blackout ----
    k_close = max(1 - kit.ramp(t, T_REW0, T_REW1), kit.ramp(t, 28.6, 30.4))
    tgt = V((0.0, 0.3, 1.90)).lerp(V((0.0, 0.3, 1.80)), k_close)
    kit.aim(M, tgt, az=-96, el=13, dist=40.0, lens=kit.lerp(288.0, 327.0, k_close), focus=(0, 0.45, 1.6))

    you["root"].update_tag()
    kit.bpy.context.view_layer.update()
    mw = you["root"].matrix_world
    head = mw @ P["hair"].location
    ms_s = min(max(t - PRESS[3][0], 0.0), T_MS1 - PRESS[3][0]) if b["ms"] > 0.5 or t >= T_MS1 else 0.0
    return {"pts": {"head": tuple(head + V((0, 0, 0.12))), "face": tuple(mw @ P["head"].location),
                    "btn": (BTN[0], BTN[1], DESK_Z + 0.2), "clock": (CX, WALL_Y - 0.2, CZ),
                    "window": (WX, WALL_Y - 0.2, WZ), "mugs": (-0.85, -0.4, DESK_Z + 0.25)},
            "h": round(h, 4), "tod": round(tod % 24.0, 4), "lit": int(lit), "mugs": int(n_mugs),
            "ms": round(ms_s, 3), "sleepy": round(b["S"], 3), "droop": round(droop(t) * kit.ramp(h, 15.0, 21.0), 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

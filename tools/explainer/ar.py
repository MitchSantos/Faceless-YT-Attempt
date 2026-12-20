"""CuboLab: "Quanto pesa o ar do seu quarto?" (a clay bedroom cutaway sitting on a giant bathroom scale).

Facts shown: air at sea level weighs about 1.2 kg per cubic metre. A 4 x 4 m room with a 2.5 m ceiling holds
40 m3 of air: about 48 kg, roughly the weight of a person. The air above each square metre of ground weighs about
10 tonnes (that is the atmospheric pressure); we don't feel it because the air pushes from every side and our
bodies push back. In the model 1 m = 0.8 units (C), so the room is 3.2 x 3.2 x 2.0 units.
    python tools/explainer/ar.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N] [--labels-only]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.0
N = int(END * FPS)
V = kit.Vector

# ---- timing (keep in step with ar_overlay.py) ----
T_EMPTY = 3.4                            # the furniture puffs away
T_MEAS = 4.6                             # the room is measured
T_C1 = 7.9                               # the first cube of air lands
T_FULL = 17.2                            # the room is full: 48 kg
T_CMP0, T_CMP1 = 18.0, 19.6              # push in to the two scales
T_UP0, T_UP1 = 21.6, 25.6                # crane up the column of air above VOCÊ
T_COL0, T_COL1 = 22.6, 28.4              # the column grows
T_DN0, T_DN1 = 30.2, 31.8                # back down, close on VOCÊ
T_PRESS = 32.0                           # the column presses down
T_LIFT = 33.9                            # the column goes away
T_IN, T_OUT, T_OK, T_CARD = 34.8, 37.0, 39.0, 41.0

# ---- layout ----
C = 0.8                                  # one metre in model units
RW, RH = 4 * C, 2.5 * C                  # room width/depth and height
ZF = 0.86                                # room floor top (on the giant scale)
PX, PY = 1.85, -3.05                     # VOCÊ's own bathroom scale (1 m x 1 m)
PT = 0.19                                # its top
DIAL = V((-0.95, -1.99, 0.40))           # the giant scale's dial (front face)
COL_Z0 = PT + 1.62                       # the column of air starts just above VOCÊ's head
NCOL = 22
ANG = (0, 55, 95, 128, 232, 265, 305)    # directions of the pushes (degrees, 0 = from above, clockwise on screen)
CAM = {"hook": (V((0.2, -0.8, 1.55)), 9.3), "cmp": (V((0.45, -1.7, 1.05)), 6.9),
       "up": (V((PX, PY, 2.3)), 8.0), "you": (V((PX, PY, 1.02)), 4.9)}
EL = 21.0


def _cells():
    """The 40 m3 as 48 blocks: two layers of 16 whole cubes, then 16 half cubes (the last 0.5 m).
    Filled layer by layer, back row first, so the front stays open as long as possible."""
    out = []
    for layer in range(3):
        h = C if layer < 2 else C / 2
        z = ZF + layer * C + h / 2
        for j in (3, 2, 1, 0):
            for i in range(4):
                out.append(dict(p=V((-RW / 2 + C * (i + 0.5), -RW / 2 + C * (j + 0.5), z)), h=h,
                                kg=1.2 if layer < 2 else 0.6, tint=(i + j + layer) % 2))
    return out


CELLS = _cells()


def _land_times():
    tl = [T_C1, 9.15, 10.0]
    n = len(CELLS) - 3
    for k in range(n):
        u = (k + 1) / n
        tl.append(10.65 + 6.25 * (1 - (1 - u) ** 1.45))
    return tl


TL = _land_times()
T_HALF = TL[32]                          # the first half cube


def _col_times():
    return [T_COL0 + 4.6 * (1 - (1 - (k / (NCOL - 1))) ** 1.6) for k in range(NCOL)]


TCOL = _col_times()


def _arrow(name, m, length=0.46, r=0.13):
    """An arrow along +z with its tip at the origin."""
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=r, depth=0.2, location=(0, 0, -0.1), rotation=(0, 0, math.pi / 4))
    head = bpy.context.object
    head.data.materials.append(m)
    shaft = box(name + "Shaft", (0, 0, -0.2 - (length - 0.2) / 2), (r * 0.55, r * 0.45, length - 0.2), m, 0.02)
    return kit.group(name, [head, shaft])


def build():
    rng = random.Random(39)
    sc, M = kit.start("B")
    kit.slab(M, 8.6, 7.2, top=mat("deskMat", (0.62, 0.55, 0.46)))
    box("backwall", (0, 5.2, 12), (90, 0.4, 40), mat("backwall", (0.30, 0.38, 0.40)), 0.0)

    # the giant bathroom scale under the room
    shell, rubber, ring = mat("scaleShell", (0.90, 0.86, 0.78)), mat("rubber", (0.26, 0.25, 0.26)), mat("ring", (0.70, 0.62, 0.48))
    box("scaleBody", (-0.05, 0.08, 0.42), (4.0, 3.94, 0.74), shell, 0.16)
    box("scaleMat", (-0.05, 0.08, 0.80), (3.72, 3.66, 0.06), mat("scaleTop", (0.56, 0.52, 0.47)), 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("scaleFoot", (-0.05 + sx * 1.7, 0.08 + sy * 1.65, 0.04), (0.4, 0.4, 0.08), rubber, 0.03)
    rot = (math.pi / 2, 0, 0)
    kit.cyl("dialRing", (DIAL.x, DIAL.y + 0.03, DIAL.z), 0.35, 0.06, ring, 48, rot)
    kit.cyl("dialFace", (DIAL.x, DIAL.y - 0.005, DIAL.z), 0.30, 0.05, M["white"], 48, rot)
    for k in range(9):                                          # tick marks
        a = math.radians(-135 + 270 * k / 8)
        tk = box("tick", (DIAL.x + 0.235 * math.sin(a), DIAL.y - 0.035, DIAL.z + 0.235 * math.cos(a)), (0.026, 0.02, 0.07),
                 M["dark"], 0.005)
        tk.rotation_euler = (0, a, 0)
    needle = kit.group("needle", [box("needleBar", (0, 0, 0.10), (0.036, 0.02, 0.23), M["red"], 0.008),
                                  kit.cyl("needleHub", (0, 0, 0), 0.035, 0.03, M["dark"], 16, rot)],
                       (DIAL.x, DIAL.y - 0.05, DIAL.z))

    # the bedroom: floor boards, two walls, window, poster
    for j in range(8):
        box("board", (0, -RW / 2 + RW / 8 * (j + 0.5), ZF - 0.03), (RW + 0.02, RW / 8 - 0.025, 0.06),
            M["floor"][j % 2], 0.015)
    wallm, trim = mat("roomWall", (0.82, 0.64, 0.46)), M["trim"]
    box("wallB", (-0.06, RW / 2 + 0.09, ZF + RH / 2 - 0.03), (RW + 0.3, 0.18, RH + 0.06), wallm, 0.04)
    box("wallL", (-RW / 2 - 0.09, 0, ZF + RH / 2 - 0.03), (0.18, RW, RH + 0.06), wallm, 0.04)
    box("trimB", (-0.06, RW / 2 + 0.09, ZF + RH + 0.03), (RW + 0.34, 0.24, 0.08), trim, 0.03)
    box("trimL", (-RW / 2 - 0.09, -0.02, ZF + RH + 0.03), (0.24, RW + 0.04, 0.08), trim, 0.03)
    box("winFrame", (0.55, RW / 2 - 0.0, ZF + 1.25), (1.0, 0.06, 0.78), trim, 0.03)
    box("winPane", (0.55, RW / 2 - 0.035, ZF + 1.25), (0.84, 0.03, 0.62), mat("sky", (0.52, 0.70, 0.84)), 0.01)
    box("winBar", (0.55, RW / 2 - 0.06, ZF + 1.25), (0.04, 0.03, 0.64), trim, 0.01)
    box("poster", (-RW / 2 + 0.005, -0.55, ZF + 1.3), (0.03, 0.55, 0.7), M["shirt"][1], 0.01)
    box("posterSun", (-RW / 2 + 0.02, -0.55, ZF + 1.38), (0.03, 0.2, 0.2), M["shirt"][0], 0.05)

    # furniture (puffs away before the room is filled)
    furn = []
    bed = [box("bedFrame", (0.85, 0.55, ZF + 0.14), (1.25, 1.95, 0.26), M["shelf"], 0.05),
           box("mattress", (0.85, 0.55, ZF + 0.33), (1.15, 1.85, 0.16), M["white"], 0.06),
           box("blanket", (0.85, 0.30, ZF + 0.43), (1.2, 1.3, 0.07), M["shirt"][3], 0.03),
           box("pillow", (0.85, 1.30, ZF + 0.46), (0.75, 0.32, 0.14), M["white"], 0.06),
           box("headboard", (0.85, RW / 2 - 0.04, ZF + 0.42), (1.3, 0.08, 0.82), M["shelf"], 0.03)]
    furn.append(kit.group("bed", bed, (0, 0, 0)))
    desk = [box("deskTop", (-1.2, 0.55, ZF + 0.56), (0.7, 1.2, 0.07), M["baseA"], 0.02),
            box("deskLeg", (-0.92, 0.0, ZF + 0.26), (0.07, 0.07, 0.52), M["baseA"], 0.01),
            box("deskLeg", (-0.92, 1.1, ZF + 0.26), (0.07, 0.07, 0.52), M["baseA"], 0.01),
            box("deskSide", (-1.5, 0.55, ZF + 0.26), (0.06, 1.15, 0.52), M["baseA"], 0.01),
            box("book", (-1.3, 0.9, ZF + 0.64), (0.24, 0.32, 0.09), M["shirt"][2], 0.015),
            box("lampBase", (-1.3, 0.25, ZF + 0.62), (0.14, 0.14, 0.05), M["dark"], 0.02),
            box("lampPole", (-1.3, 0.25, ZF + 0.78), (0.04, 0.04, 0.3), M["dark"], 0.01),
            box("lampShade", (-1.25, 0.25, ZF + 0.95), (0.22, 0.22, 0.16), M["shirt"][0], 0.05)]
    furn.append(kit.group("desk", desk, (0, 0, 0)))
    chair = [box("seat", (-0.72, 0.4, ZF + 0.32), (0.4, 0.4, 0.06), M["shirt"][2], 0.02),
             box("back", (-0.54, 0.4, ZF + 0.55), (0.05, 0.4, 0.44), M["shirt"][2], 0.02),
             box("cLeg", (-0.72, 0.4, ZF + 0.15), (0.06, 0.06, 0.3), M["dark"], 0.01)]
    furn.append(kit.group("chair", chair, (0, 0, 0)))
    furn.append(kit.group("rug", [box("rugB", (-0.25, -0.75, ZF + 0.01), (1.4, 0.95, 0.03), M["shirt"][0], 0.012)]))
    furn.append(kit.group("toy", [box("ball", (0.15, -1.2, ZF + 0.12), (0.2, 0.2, 0.2), M["shirt"][6], 0.09)]))
    for g in furn:                       # each piece scales about its own floor centre
        c = sum((o.location for o in g.children), V()) / len(g.children)
        g.location = (c.x, c.y, ZF)
        for o in g.children:
            o.location = o.location - V((c.x, c.y, ZF))

    # the air: 48 blocks, two pale blue tints
    air = [mat("airA", (0.70, 0.84, 0.93)), mat("airB", (0.58, 0.76, 0.89))]
    cubes = [box("air", (0, 0, 0), (C - 0.06, C - 0.06, c["h"] - 0.06), air[c["tint"]], 0.09) for c in CELLS]
    col = [box("colAir", (0, 0, 0), (C - 0.08, C - 0.08, C - 0.08), air[k % 2], 0.09) for k in range(NCOL)]

    # VOCÊ's bathroom scale: 1 m x 1 m (its edges light up when it is "1 m²")
    box("pBody", (PX, PY, 0.03 + 0.08), (C, C, 0.16), shell, 0.06)
    box("pMat", (PX, PY + 0.06, PT + 0.005), (C - 0.14, C - 0.3, 0.02), rubber, 0.008)
    kit.cyl("pDial", (PX, PY - 0.30, PT + 0.005), 0.085, 0.02, M["white"], 32)
    pneedle = box("pNeedle", (0, 0, 0), (0.018, 0.11, 0.012), M["red"], 0.004)
    edges = [box("edge", (dx, dy, PT + 0.02), (sx, sy, 0.035), M["accent_glow"], 0.012)
             for dx, dy, sx, sy in ((0, -C / 2, C + 0.04, 0.04), (0, C / 2, C + 0.04, 0.04),
                                    (-C / 2, 0, 0.04, C + 0.04), (C / 2, 0, 0.04, C + 0.04))]
    edge_g = kit.group("edges", edges, (PX, PY, 0))

    # the pushes: warm arrows from every side, teal ones from the body
    warm = mat("push", (0.88, 0.52, 0.26))
    pin = [_arrow("pin", warm) for _ in ANG]
    pout = [_arrow("pout", M["accent"], 0.36, 0.11) for _ in ANG]

    you = kit.person(M, rng, you=True)
    you["size"] = 1.12
    head = you["parts"]["head"]
    for n in ("hair", "eyeL", "eyeR"):          # so that the head can tip back to look up
        c = you["parts"][n]
        c.parent = head
        c.location = c.location - head.location

    key = M["_key"]
    key.location = (-8, -11, 15)
    key.data.energy, key.data.size = 2700, 7.0
    key.rotation_euler = (V((0, 0, 1.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 600, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5, -11, 2.0)
    o.rotation_euler = (V((0.5, 0, 1.2)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, needle=needle, pneedle=pneedle, furn=furn, cubes=cubes, col=col, edges=edge_g,
                    pin=pin, pout=pout)


def track(keys, t):
    """Smooth interpolation through (time, value) keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return kit.lerp(a, b, kit.ramp(t, t0, t1))
    return keys[-1][1]


def room_kg(t):
    """Weight on the giant scale, eased into each landing (so the needle and counter move smoothly)."""
    return sum(c["kg"] * kit.ramp(t, tl, tl + 0.25) for c, tl in zip(CELLS, TL))


def col_kg(t):
    """Weight of the column of air above 1 m², up to about 10 tonnes."""
    return 10000.0 * kit.smooth(min(max((t - T_COL0) / (T_COL1 + 0.4 - T_COL0), 0.0), 1.0)) ** 1.15


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    # furniture puffs away, one piece after another
    for k, g in enumerate(O["furn"]):
        t0 = T_EMPTY + 0.12 * k
        u = (t - t0) / 0.35
        s = 1.0 if u <= 0 else (0.0 if u >= 1 else (1 + 0.25 * math.sin(u * math.pi)) * (1 - u) ** 0.6)
        g.scale = (s, s, s)
    # the cubes of air drop in and squash a little on landing
    for c, tl, o in zip(CELLS, TL, O["cubes"]):
        tau = t - tl
        if tau < -0.5:
            o.scale = (0, 0, 0)
            continue
        if tau < 0:
            u = 1 + tau / 0.5                                    # 0..1 while falling
            z = c["p"].z + 1.8 * (1 - u * u)
            s = kit.smooth(u / 0.35)
            o.location = (c["p"].x, c["p"].y, z)
            o.scale = (s, s, s)
        else:
            sq = 1 - 0.14 * math.exp(-11 * tau) * math.cos(22 * tau)
            o.location = (c["p"].x, c["p"].y, c["p"].z - c["h"] / 2 * (1 - sq))
            o.scale = (1 + (1 - sq) * 0.45, 1 + (1 - sq) * 0.45, sq)
    kg = room_kg(t)
    wob = 0.05 * math.sin(t * 2.3) * (1 - kit.ramp(t, 0, 1.2)) if t < 1.2 else 0.0
    O["needle"].rotation_euler = (0, math.radians(-135 + 270 * kg / 60.0) + wob, 0)
    # VOCÊ's scale: the needle bounces in at the start (VOCÊ just stepped on), then reads about the same as the room
    pa = math.radians(-135 + 270 * 52 / 60.0) * (1 - math.exp(-3.5 * t) * math.cos(9 * t))
    O["pneedle"].location = (PX + 0.04 * math.sin(pa), PY - 0.30 + 0.04 * math.cos(pa), PT + 0.02)
    O["pneedle"].rotation_euler = (0, 0, -pa)
    ek = kit.pop(t, T_COL0 - 0.6, 0.35) * (1 - kit.ramp(t, T_CARD - 0.4, T_CARD))
    O["edges"].scale = (ek, ek, 1.0 if ek > 0 else 0.0)
    # the column of air above VOCÊ's 1 m²: stacks upward, presses down, then lifts away
    press = 0.48 * kit.ramp(t, T_PRESS, T_PRESS + 0.35) * (1 - kit.ramp(t, T_LIFT - 0.3, T_LIFT + 0.2))
    lift = 14.0 * kit.ramp(t, T_LIFT, T_LIFT + 1.1) ** 2
    for k, (tc, o) in enumerate(zip(TCOL, O["col"])):
        tau = t - tc
        if tau < -0.35 or t > T_LIFT + 1.2:
            o.scale = (0, 0, 0)
            continue
        z = COL_Z0 + C / 2 + C * k - press + lift
        if tau < 0:
            u = 1 + tau / 0.35
            z += 1.4 * (1 - u * u)
            s = kit.smooth(u / 0.4)
        else:
            s = 1.0
        o.location = (PX, PY, z)
        o.scale = (s, s, s)
    # pushes: warm arrows close in from every side, teal ones push back from the body
    ctr = V((PX, PY - 0.05, PT + 0.62))
    for k, (a_in, a_out) in enumerate(zip(O["pin"], O["pout"])):
        ang = math.radians(ANG[k])
        dvec = V((math.sin(ang), 0, math.cos(ang)))              # from the centre out toward the arrow
        s_in = kit.pop(t, T_IN + 0.12 * k, 0.35) * (1 - kit.ramp(t, T_CARD - 0.3, T_CARD + 0.2))
        s_out = kit.pop(t, T_OUT + 0.1 * k, 0.35) * (1 - kit.ramp(t, T_CARD - 0.3, T_CARD + 0.2))
        push = 0.06 * math.sin((t - T_IN) * 5.0) if t > T_IN else 0.0
        up = max(math.cos(ang), 0.0) ** 2
        meet = 0.62 + 0.42 * up - 0.12 * (1 - kit.ramp(t, T_OUT, T_OUT + 0.6))  # pushed back out by VOCÊ
        a_in.location = ctr + dvec * (meet + push * (1 - kit.ramp(t, T_OK, T_OK + 0.6)))
        a_in.rotation_euler = (0, ang + math.pi, 0)              # +z points back toward the centre
        a_in.scale = (s_in, s_in, s_in)
        a_out.location = ctr + dvec * (0.62 + 0.42 * up - 0.02)
        a_out.rotation_euler = (0, ang, 0)
        a_out.scale = (s_out, s_out, s_out)
    # VOCÊ
    yaw = track([(0, -0.55), (T_EMPTY - 0.4, -0.55), (T_EMPTY + 0.2, -0.85), (16.8, -0.85), (17.6, -0.25),
                 (21.4, -0.25), (22.2, 0.0), (T_CARD, 0.0)], t)
    look = track([(0, 0.0), (T_UP0, 0.0), (T_UP0 + 0.9, -0.55), (T_DN0 + 0.4, -0.55), (T_DN0 + 1.0, -0.2),
                  (T_LIFT + 1.2, -0.2), (T_IN + 0.4, 0.0)], t)
    joy = kit.ramp(t, T_OK, T_OK + 0.2) * (1 - kit.ramp(t, T_OK + 1.4, T_OK + 1.6))
    hop = 0.16 * abs(math.sin((t - T_OK) * 2 * math.pi * 1.3)) * joy
    kit.pose_person(you, (PX, PY, PT + hop), (math.sin(yaw), -math.cos(yaw)), False, t, 1.0,
                    squint=T_PRESS < t < T_OUT, arms_up=T_OK + 0.1 < t < T_OK + 1.5)
    k = you["size"]
    sq = 1 - 0.12 * kit.ramp(t, T_PRESS, T_PRESS + 0.35) * (1 - kit.ramp(t, T_OUT, T_OUT + 0.5))
    you["root"].scale = (k * (1 + (1 - sq) * 0.4), k * (1 + (1 - sq) * 0.4), k * sq)
    you["parts"]["head"].rotation_euler.x = look
    ka = 1 - kit.ramp(t, T_UP0, T_UP0 + 0.4) + kit.pop(t, T_CARD + 0.2, 0.35)
    you["parts"]["arrow"].scale = (ka, ka, ka)
    # camera: one move at a time, the targets chained
    k_cmp = kit.ramp(t, T_CMP0, T_CMP1)
    k_up = kit.ramp(t, T_UP0, T_UP1)
    k_you = kit.ramp(t, T_DN0, T_DN1)
    drift = 0.25 * kit.ramp(t, 0.0, T_CMP0)                     # a slow push in while the room fills
    tgt, h = CAM["hook"][0], math.log(CAM["hook"][1] - drift)
    for name, kk in (("cmp", k_cmp), ("up", k_up), ("you", k_you)):
        tgt, h = tgt.lerp(CAM[name][0], kk), kit.lerp(h, math.log(CAM[name][1]), kk)
    fy = kit.lerp(-0.9, PY, k_cmp)
    kit.aim(M, tgt, az=-90, el=EL, dist=40.0, lens=40.0 * 36.0 / math.exp(h), focus=(tgt.x, fy, tgt.z))
    # numbers and points for the overlay
    n = sum(1 for tl in TL if t >= tl + 0.25)
    top = COL_Z0 + C * sum(1 for tc in TCOL if t >= tc) + lift
    return {"pts": {"you": (PX, PY, PT + 1.98 * sq + hop), "head": (PX, PY, PT + 1.30 * sq + hop), "dial": tuple(DIAL + V((0, 0, 0.45))),
                    "c1": (CELLS[0]["p"].x, CELLS[0]["p"].y, ZF + C + 0.05),
                    "fl": (-RW / 2, -RW / 2, ZF), "fr": (RW / 2, -RW / 2, ZF), "bl": (-RW / 2, RW / 2, ZF),
                    "br": (RW / 2 + 0.09, RW / 2, ZF), "brt": (RW / 2 + 0.09, RW / 2, ZF + RH), "room": (0.0, 0.0, ZF + RH + 0.15),
                    "plate": (PX, PY - C / 2, PT), "plateR": (PX + C / 2 + 0.05, PY, PT),
                    "colmid": (PX + C / 2, PY, COL_Z0 + 2.4 + lift), "coltop": (PX, PY, top + 0.1)},
            "kg": round(kg, 3), "n": n, "col": round(col_kg(t), 1)}


if __name__ == "__main__":
    kit.run(build, pose, N)

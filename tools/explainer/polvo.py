"""CuboLab: "Por que o polvo tem 3 corações?" (a chunky clay octopus in a cutaway tank on the desk).

Facts shown: an octopus has 3 hearts. 2 of them (one by each gill) pump blood through the gills, where it picks up
oxygen; 1 (the main heart) pumps it on to the rest of the body. Its blood is blue: it carries oxygen with copper
(hemocyanin) instead of iron. The main heart stops beating while it swims, which tires it, so it prefers to crawl.
It has 8 arms, and about 2/3 of its neurons are in the arms.
The hearts sit in a round "x-ray" window on the mantle. Blood beads are pale before the gills and glowing blue after
them (hemocyanin is blue when it carries oxygen). The beat rate is only for the animation, no real rate is claimed.
Everything is a pure function of the frame index.
    python tools/explainer/polvo.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- timing (keep in step with polvo_overlay.py) ----
T_LIT = (0.0, 0.75, 1.5)                  # main heart, left gill heart, right gill heart light up (the hook count)
T_IN0, T_IN1 = 2.9, 4.9                   # push in to the window
T_GILL0, T_GILL1 = 6.0, 12.3              # the 2 gill hearts are the focus
T_MAIN0, T_MAIN1 = 12.4, 16.7             # the main heart is the focus
T_OUT0, T_OUT1 = 16.8, 18.8               # pull back to the whole tank (VOCÊ appears)
T_RED, T_TEAL, T_DROPS_OFF = 19.2, 20.6, 23.0
T_SW0, T_SW1 = 23.0, 24.6                 # camera to the swim shot
T_JET, T_TOP = 24.0, 25.7                 # it jets up
T_STOP, T_GO = 25.9, 30.9                 # the main heart pauses
T_SINK0, T_LAND = 29.0, 30.5
T_BACK0, T_BACK1 = 30.3, 32.1             # camera back to the tank
T_CRAWL0, T_CRAWL1 = 31.0, 40.2
T_NEU = 32.6                              # neuron dots light up along the arms
T_ANS, T_CARD = 37.0, 40.5
P = 1.1                                   # seconds per beat (animation only)

# ---- layout ----
SAND = 0.35
SO = 0.9                                  # the octopus's overall scale
ROOT_Z = SAND + 0.20 * SO
OY = 0.10
OX0, OX1 = 0.55, -0.05
TX0, TX1, TY0, TY1, TH = -1.51, 2.31, -1.35, 1.45, 4.25     # tank inside
YOU_P = (-2.3, -0.95)
WIN_Z, WIN_R, WIN_Y = 1.5, 0.56, -0.865   # the x-ray window on the mantle (local to the octopus root)
ACC = (0.05, 0.72, 0.68)
# window contents (u across, v up, relative to the window centre)
H_MAIN, H_GL, H_GR = (0.0, -0.02), (-0.30, -0.24), (0.30, -0.24)
GILL_L, GILL_R = (-0.33, 0.24), (0.33, 0.24)
PATHS = {   # name: (points, beads, driver, oxygenated)
    "inL": ([(-0.17, -0.53), (-0.27, -0.38), (-0.30, -0.24), (-0.34, -0.06), (-0.35, 0.14)], 5, "gill", False),
    "inR": ([(0.17, -0.53), (0.27, -0.38), (0.30, -0.24), (0.34, -0.06), (0.35, 0.14)], 5, "gill", False),
    "oxL": ([(-0.26, 0.33), (-0.14, 0.31), (-0.05, 0.15)], 4, "gill", True),
    "oxR": ([(0.26, 0.33), (0.14, 0.31), (0.05, 0.15)], 4, "gill", True),
    "out": ([(0.0, -0.16), (0.0, -0.53)], 4, "main", True),
}
NA, NB, ARM_L = 8, 13, 1.15
ARM_A = [math.radians(-90 + d) for d in (-35, 35, -78, 78, -118, 118, -150, 150)]
BLINKS = (5.4, 9.9, 14.7, 21.4, 33.4, 36.3, 42.0)


# ---- the timeline ----
def overlap(t, a, b):
    return min(max(t - a, 0.0), b - a)


def main_phase(t):
    return t - T_LIT[0] - overlap(t, T_STOP, T_GO)


def beat_pulse(ph):
    """Squeeze of a heart (0..1) at running phase ph (a beat every P seconds)."""
    if ph < 0:
        return 0.0
    tau = ph % P
    return math.exp(-((tau - 0.09) / 0.07) ** 2) - 0.25 * math.exp(-((tau - 0.26) / 0.08) ** 2)


def main_beats(t):
    ph = main_phase(t)
    return 0 if ph < 0.09 else int((ph - 0.09) / P) + 1


def paused(t):
    return kit.ramp(t, T_STOP, T_STOP + 0.35) * (1 - kit.ramp(t, T_GO - 0.1, T_GO + 0.3))


def slots(ph):
    """Eased bead advance: a push on each beat, a slow drift in between."""
    if ph < 0:
        return 0.0
    n, tau = divmod(ph, P)
    return 0.3 * ph / P + 0.7 * (n + kit.ease(tau / 0.45))


def swim(t):
    return kit.ramp(t, 23.8, 24.4) * (1 - kit.ramp(t, T_SINK0 + 0.4, T_LAND))


def rise(t):
    up = 1.15 * kit.ramp(t, T_JET, T_TOP) * (1 - kit.ramp(t, T_SINK0, T_LAND))
    hov = 0.05 * math.sin((t - T_TOP) * 2.4) * kit.ramp(t, T_TOP - 0.3, T_TOP + 0.4) * (1 - kit.ramp(t, T_SINK0 - 0.3, T_SINK0))
    return up + hov


def jet(t):
    """Mantle squeeze of each jet."""
    c = 0.0
    for t0 in (24.0, 24.6, 25.2, 26.6, 28.0):
        c += math.exp(-((t - t0 - 0.12) / 0.12) ** 2)
    return c * swim(t)


def crawl(t):
    return kit.ramp(t, T_CRAWL0 - 0.2, T_CRAWL0 + 0.5) * (1 - kit.ramp(t, T_CRAWL1 - 0.6, T_CRAWL1))


def ox(t):
    return kit.lerp(OX0, OX1, kit.ramp(t, T_CRAWL0, T_CRAWL1)) + 0.12 * math.sin((t - T_JET) * 1.3) * swim(t)


def tired(t):
    return kit.ramp(t, 26.4, 27.0) * (1 - kit.ramp(t, 30.8, 31.4))


def blink(t):
    return max([math.exp(-((t - b) / 0.07) ** 2) for b in BLINKS] + [0.0])


# ---- helpers ----
def heart_mesh(name, m, seg=40):
    """A plump heart (Taubin's surface), tip at the origin, about 2.3 wide and 2.2 tall, thin along y."""
    o = kit.ball(name, (0, 0, 0), 1.0, m, seg)

    def f(p):
        a = p.x * p.x + 2.25 * p.y * p.y + p.z * p.z - 1
        return a ** 3 - p.x * p.x * p.z ** 3 - 0.1125 * p.y * p.y * p.z ** 3
    for v in o.data.vertices:
        d = v.co.normalized()
        lo, hi = 0.02, 2.5
        for _ in range(36):
            mid = (lo + hi) / 2
            if f(d * mid) < 0:
                lo = mid
            else:
                hi = mid
        v.co = d * lo + V((0, 0, 1.0))
    o.data.update()
    return o


def drop_mesh(name, m):
    """A clay drop: a ball pulled up into a point. Bottom at z = 0, about 2 wide and 2.6 tall."""
    o = kit.ball(name, (0, 0, 0), 1.0, m, 40)
    for v in o.data.vertices:
        if v.co.z > 0:
            k = v.co.z
            v.co.x *= (1 - k) ** 0.75
            v.co.y *= (1 - k) ** 0.75
            v.co.z = k * 1.6
        v.co.z += 1.0
    o.data.update()
    return o


def torus(name, loc, R, r, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=12,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def seg_cyl(name, a, b, r, m):
    a, b = V(a), V(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def blob(name, loc, radii, m, seg=32):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def ell_front(c, r, x, z):
    """y of the front (-y) surface of an ellipsoid (centre c, radii r) at (x, z)."""
    q = 1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2
    return c[1] - r[1] * math.sqrt(max(q, 0.0))


def W(uv, dy=0.0):
    """Window coordinates -> octopus local coordinates."""
    return (uv[0], WIN_Y + dy, WIN_Z + uv[1])


def polyline(pts):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    return seg, sum(seg)


def along(pts, u):
    seg, tot = polyline(pts)
    d = u * tot
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if d <= s:
            k = d / s
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d -= s
    return pts[-1]


MANTLE_C, MANTLE_R = (0.0, 0.10, 1.45), (0.92, 0.82, 1.0)
HEAD_C, HEAD_R = (0.0, 0.0, 0.62), (0.74, 0.66, 0.56)


def build():
    rng = random.Random(38)
    sc, M = kit.start("B")
    kit.slab(M, 7.2, 3.6, top=M["floor"][0])
    box("backwall", (0, 4.4, 9), (60, 0.4, 24), mat("backwall", (0.36, 0.29, 0.25)), 0.0)

    # the tank: an open-front cutaway, sea-blue back, sand, rocks, weed
    deep = mat("deep", (0.13, 0.29, 0.40))
    shallow = mat("shallow", (0.27, 0.48, 0.56))
    sand = mat("sand", (0.86, 0.75, 0.55))
    rock = mat("rock", (0.46, 0.42, 0.38))
    rock2 = mat("rock2", (0.36, 0.33, 0.31))
    weed = mat("weed", (0.30, 0.50, 0.30))
    frame = M["trim"]
    cx_t = (TX0 + TX1) / 2
    wt = 0.18
    box("tankBack", (cx_t, TY1 + 0.10, TH / 2), (TX1 - TX0 + 0.02, 0.2, TH), deep, 0.03)
    box("tankWater", (cx_t, TY1 - 0.005, 3.72), (TX1 - TX0 - 0.02, 0.02, 0.42), shallow, 0.008)
    for k in range(9):                                        # a wavy water line, painted on
        x = TX0 + 0.21 + k * (TX1 - TX0 - 0.42) / 8
        blob("wave", (x, TY1 - 0.01, 3.93), (0.24, 0.02, 0.07), shallow, 16)
    for x in (TX0 - wt / 2, TX1 + wt / 2):
        box("tankSide", (x, (TY0 + TY1 + 0.2) / 2, TH / 2 + 0.015), (wt, TY1 - TY0 + 0.2, TH + 0.03), frame, 0.05)
    box("tankTop", (cx_t, TY0 - 0.02, TH - 0.06), (TX1 - TX0 + 2 * wt, 0.18, 0.18), frame, 0.05)
    box("tankTopB", (cx_t, TY1 + 0.10, TH - 0.06), (TX1 - TX0 + 2 * wt, 0.24, 0.18), frame, 0.05)
    box("tankLip", (cx_t, TY0 - 0.02, 0.20), (TX1 - TX0 + 2 * wt, 0.18, 0.36), frame, 0.05)
    box("sand", (cx_t, (TY0 + TY1) / 2, (SAND + 0.03) / 2), (TX1 - TX0, TY1 - TY0, SAND - 0.03), sand, 0.04)
    for x, y, r, s in ((-1.05, 1.05, (0.42, 0.32, 0.36), rock), (-0.62, 1.2, (0.26, 0.2, 0.22), rock2),
                       (1.85, 1.0, (0.40, 0.34, 0.48), rock), (2.05, 0.45, (0.22, 0.2, 0.17), rock2),
                       (-1.25, -0.95, (0.2, 0.17, 0.13), rock2)):
        blob("rock", (x, y, SAND + r[2] * 0.55), r, s)
    shell = mat("shell", (0.90, 0.72, 0.62))
    blob("shell", (1.7, -0.95, SAND + 0.04), (0.11, 0.09, 0.06), shell, 16)
    blob("shell", (-0.75, -1.05, SAND + 0.03), (0.08, 0.07, 0.05), M["white"], 16)
    weeds = []
    for x, y, n, ph in ((-1.25, 1.2, 7, 0.0), (-0.85, 1.25, 5, 1.7), (1.62, 1.22, 8, 0.9), (2.12, 1.1, 6, 2.4)):
        strand = []
        for j in range(n):
            o = blob("weed", (0, 0, 0), (0.07, 0.05, 0.16), weed, 16)
            strand.append(o)
        weeds.append((x, y, ph, strand))
    bub_m = mat("bubble", (0.80, 0.90, 0.94), clay=0)
    bubbles = [blob("bubble", (0, 0, 0), (1, 1, 1), bub_m, 16) for _ in range(14)]

    # the octopus (local coords; the root sits on the arm-base ring)
    body = mat("octo", (0.80, 0.42, 0.33))
    body2 = mat("octo2", (0.68, 0.33, 0.27))
    cheek = mat("cheek", (0.92, 0.52, 0.48))
    plum = mat("inside", (0.17, 0.09, 0.11), 0.9)
    vessel_m = mat("vessel", (0.34, 0.18, 0.21))
    gill_m = mat("gill", (0.93, 0.68, 0.66))
    pale_m = mat("pale", (0.70, 0.72, 0.80))
    heart_m = kit.color_mat("hearts", emission=1.6)
    parts = []
    mantle = blob("mantle", MANTLE_C, MANTLE_R, body, 48)
    head = blob("head", HEAD_C, HEAD_R, body, 40)
    skirt = blob("skirt", (0, 0.0, 0.12), (0.58, 0.55, 0.28), body, 32)
    parts += [head, skirt]
    spots = []
    for x, z, s in ((-0.7, 1.75, 0.13), (0.74, 1.3, 0.11), (0.55, 2.15, 0.09), (-0.82, 1.15, 0.08), (0.2, 2.38, 0.1)):
        yy = ell_front(MANTLE_C, MANTLE_R, x, z) + 0.035
        spots.append(blob("spot", (x - MANTLE_C[0], yy - MANTLE_C[1], z - MANTLE_C[2]), (s, s * 0.5, s), body2, 16))
    eyes = []
    for sx in (-1, 1):
        ex, ez = sx * 0.30, 0.70
        ey = ell_front(HEAD_C, HEAD_R, ex, ez)
        e_parts = [blob("eyeW", (0, 0.03, 0), (0.17, 0.09, 0.19), M["white"], 24),
                   blob("pupil", (sx * 0.02, -0.04, -0.01), (0.105, 0.05, 0.125), M["eye"], 20),
                   blob("glint", (sx * 0.02 - 0.035, -0.085, 0.045), (0.032, 0.02, 0.032), M["white"], 12)]
        eyes.append(kit.group("eye", e_parts, (ex, ey, ez)))
        parts.append(eyes[-1])
        parts.append(blob("cheek", (sx * 0.50, ell_front(HEAD_C, HEAD_R, sx * 0.5, 0.5) + 0.03, 0.5), (0.11, 0.04, 0.07),
                          cheek, 16))
    smile = torus("smile", (0, ell_front(HEAD_C, HEAD_R, 0, 0.47) - 0.005, 0.50), 0.075, 0.018, M["eye"], (math.pi / 2, 0, 0))
    parts.append(smile)
    # the window
    win = kit.cyl("window", (0, WIN_Y + 0.215, WIN_Z), WIN_R, 0.40, plum, 64, (math.pi / 2, 0, 0))
    rim = torus("rim", (0, WIN_Y + 0.0, WIN_Z), WIN_R + 0.01, 0.05, frame)
    parts += [win, rim]
    hearts = []
    for (u, v), s in ((H_MAIN, 0.14), (H_GL, 0.088), (H_GR, 0.088)):
        h = heart_mesh("heart", heart_m)
        h.location = W((u, v - 1.0 * s), -0.03)
        h.scale = (s, s, s)
        hearts.append((h, s, (u, v)))
        parts.append(h)
    for (gu, gv), sx in ((GILL_L, -1), (GILL_R, 1)):
        for j in range(5):
            a = math.radians(-60 + 30 * j) * sx
            lu, lv = gu + 0.07 * math.sin(a), gv + 0.07 * math.cos(a)
            o = blob("gill", W((lu, lv), -0.025), (0.036, 0.03, 0.085), gill_m, 16)
            o.rotation_euler = (0, a, 0)
            parts.append(o)
    for name, (pts, nb, drv, oxy) in PATHS.items():
        for a, b in zip(pts, pts[1:]):
            parts.append(seg_cyl("vessel", W(a, -0.005), W(b, -0.005), 0.026, vessel_m))
    beads = {}
    for name, (pts, nb, drv, oxy) in PATHS.items():
        m = M["accent_glow"] if oxy else pale_m
        beads[name] = [blob("bead", (0, 0, 0), (1, 1, 1), m, 16) for _ in range(nb)]
        parts += beads[name]
    arms = []
    for k in range(NA):
        balls = [blob("arm", (0, 0, 0), (1, 1, 1), body, 20) for _ in range(NB)]
        arms.append(balls)
        parts += balls
    neu = [blob("neuron", (0, 0, 0), (1, 1, 1), M["accent_glow"], 12) for _ in range(NA * 3)]
    parts += neu
    mantle_g = kit.group("mantleG", [mantle] + spots, (0, 0, 0))
    parts.append(mantle_g)
    root = kit.group("octo", parts, (OX0, OY, ROOT_Z))
    # mantle squeeze pivots around its own centre: move the mesh so the group's origin is the mantle centre
    mantle.location = (0, 0, 0)
    mantle_g.location = MANTLE_C

    # the drops (VOCÊ's blood with iron, the octopus's with copper) on little stands
    stand_m = M["trim"]
    teal_drop_m = mat("tealDrop", ACC, emit=ACC, strength=0.5)
    drops = []
    for x, m in ((-1.85, M["red"]), (-0.95, teal_drop_m)):
        st = box("stand", (0, 0, 0.08), (0.52, 0.34, 0.16), stand_m, 0.05)
        dr = drop_mesh("drop", m)
        dr.location = (0, 0, 0.16)
        dr.scale = (0.23, 0.23, 0.23)
        drops.append(kit.group("dropG", [st, dr], (x, -1.6, 0.03)))

    you = kit.person(M, rng, you=True)
    you["size"] = 1.3

    key = M["_key"]
    key.location = (-9, -13, 16)
    key.data.energy, key.data.size = 3300, 8.0
    key.rotation_euler = (V((0.3, 0, 2.0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 750, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5.0, -12, 1.5)
    o.rotation_euler = (V((0.5, 0, 1.2)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, root=root, mantle_g=mantle_g, eyes=eyes, hearts=hearts, beads=beads, arms=arms,
                    neu=neu, weeds=weeds, bubbles=bubbles, drops=drops)


def arm_points(k, t, floor_local):
    """Ball centres and radii for arm k in octopus local coordinates."""
    a = ARM_A[k]
    w_s, w_c = swim(t), crawl(t)
    ph = 2 * math.pi * (t / 1.0) + k * math.pi / 2 + (k % 2) * math.pi / 4
    lift = max(0.0, math.sin(ph)) ** 2 * w_c
    a += 0.16 * math.sin(ph) * w_c
    d = V((math.cos(a), math.sin(a), 0.0))
    up = V((0, 0, 1))
    p = V((0.38 * d.x, 0.34 * d.y, 0.0))
    ds = ARM_L / (NB - 1)
    out = []
    for j in range(NB):
        s = j / (NB - 1)
        r = 0.19 * (1 - s) + 0.055 * s
        out.append((p.copy(), r))
        rest = -0.62 + 1.05 * s + 2.5 * max(0.0, (s - 0.55) / 0.45) ** 2 + 0.12 * math.sin(1.4 * t + k * 1.3) * s
        rest += 0.55 * lift * (1 - s * 0.5)
        sw = -1.08 - 0.2 * s + 1.9 * max(0.0, (s - 0.6) / 0.4) ** 2 + 0.35 * s * math.sin(2 * math.pi * 1.1 * t - 4.0 * s + k)
        th = kit.lerp(rest, sw, w_s)
        step = d * math.cos(th) + up * math.sin(th)
        p = p + step * ds
        nxt_r = 0.19 * (1 - (j + 1) / (NB - 1)) + 0.055 * (j + 1) / (NB - 1)
        if p.z < floor_local + nxt_r * 0.92:
            p.z = floor_local + nxt_r * 0.92
    return out


def heart_colour(t, idx):
    lit = 1.0 if idx == 0 else kit.ramp(t, T_LIT[idx] - 0.05, T_LIT[idx] + 0.15)
    focus_g = kit.ramp(t, T_GILL0, T_GILL0 + 0.4) * (1 - kit.ramp(t, T_GILL1 - 0.1, T_GILL1 + 0.3))
    focus_m = kit.ramp(t, T_MAIN0, T_MAIN0 + 0.4) * (1 - kit.ramp(t, T_MAIN1 - 0.1, T_MAIN1 + 0.3))
    if idx == 0:
        c = beat_pulse(main_phase(t))
        dim = 1 - 0.75 * focus_g
        pz = paused(t)
    else:
        c = beat_pulse(t + 0.18) if t >= T_LIT[idx] else 0.0          # the gill hearts beat just before the main one
        dim = 1 - 0.75 * focus_m
        pz = 0.0
    b = 0.10 + lit * (0.48 + 0.5 * max(c, 0.0)) * dim
    col = tuple(x * b * 0.85 for x in ACC)
    grey = (0.16, 0.17, 0.18)
    col = tuple(kit.lerp(x, g, pz) for x, g in zip(col, grey))
    return col, c * lit * (1 - pz)


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    w_s, w_c = swim(t), crawl(t)

    # the octopus body
    bob = 0.035 * abs(math.sin(2 * math.pi * t / 1.0)) * w_c + 0.012 * math.sin(t * 1.7)
    rz = ROOT_Z + rise(t) + bob
    x = ox(t)
    root = O["root"]
    root.location = (x, OY, rz)
    root.scale = (SO, SO, SO)
    root.rotation_euler = (0.10 * w_s, 0.06 * math.sin((t - T_JET) * 1.3) * w_s, 0.0)
    j = jet(t)
    breathe = 0.02 * math.sin(t * 2.2)
    O["mantle_g"].scale = (1 - 0.10 * j + breathe, 1 - 0.10 * j + breathe, 1 + 0.10 * j - breathe * 0.5)
    sq = max(blink(t), 0.55 * tired(t))
    for e in O["eyes"]:
        e.scale = (1, 1, 1 - 0.8 * sq)

    # hearts and blood
    info = []
    for idx, (h, s, uv) in enumerate(O["hearts"]):
        col, c = heart_colour(t, idx)
        h.color = (*col, 1)
        lit = 1.0 if idx == 0 else kit.ramp(t, T_LIT[idx] - 0.05, T_LIT[idx] + 0.12)
        k = s * (1 + 0.16 * max(c, -0.3))
        if T_LIT[idx] <= t < T_LIT[idx] + 0.35:
            k *= 0.85 + 0.15 * kit.pop(t, T_LIT[idx], 0.35) + 0.12 * math.sin(math.pi * (t - T_LIT[idx]) / 0.35)
        h.scale = (k, k * 0.95, k)
        h.location = W((uv[0], uv[1] - 1.0 * k), -0.03)
        info.append(lit)
    gill_slots = slots(t + 0.18 - T_LIT[1])
    main_slots = slots(main_phase(t))
    for name, (pts, nb, drv, oxy) in PATHS.items():
        on = kit.ramp(t, T_LIT[1 if name.endswith("L") else 2], T_LIT[1 if name.endswith("L") else 2] + 0.3) \
            if drv == "gill" else 1.0
        sl = gill_slots if drv == "gill" else main_slots
        for n, b in enumerate(O["beads"][name]):
            u = ((sl + n) / nb) % 1.0
            fade = min(1.0, u / 0.12, (1 - u) / 0.12)
            r = 0.034 * fade * on
            if r < 0.004:
                b.scale = (0, 0, 0)
                continue
            q = along(pts, u)
            b.location = W(q, -0.05)
            b.scale = (r, r * 0.7, r)

    # arms and neurons
    floor_local = (SAND - rz) / SO
    neu_k = 0
    for k, balls in enumerate(O["arms"]):
        ptsr = arm_points(k, t, floor_local)
        for (p, r), o in zip(ptsr, balls):
            o.location = p
            o.scale = (r, r, r * 0.92)
        for jn, jb in enumerate((3, 6, 9)):
            o = O["neu"][neu_k]
            t0 = T_NEU + 0.09 * (k * 3 + jn)
            s = 0.05 * kit.pop(t, t0, 0.3) * (0.85 + 0.15 * math.sin(t * 6 + neu_k))
            p, r = ptsr[jb]
            if s <= 0.002:
                o.scale = (0, 0, 0)
            else:
                o.location = (p.x, p.y - r * 0.75, p.z + r * 0.55)
                o.scale = (s, s, s)
            neu_k += 1

    # the tank: weed sways, bubbles rise
    for (wx, wy, ph, strand) in O["weeds"]:
        px, pz = wx, SAND + 0.1
        for jj, o in enumerate(strand):
            ang = 0.18 * math.sin(t * 1.3 + ph + jj * 0.5) * (jj + 1) / len(strand)
            o.location = (px, wy, pz)
            o.rotation_euler = (0, ang, 0)
            px += 0.24 * math.sin(ang)
            pz += 0.24 * math.cos(ang)
    for n, b in enumerate(O["bubbles"]):
        if n < 8:
            per = 4.5 + 0.4 * (n % 3)
            a = ((t + n * 0.61) / per) % 1.0
            bx = (-1.2, -0.9, 1.7, 2.0, -1.0, 1.85, 2.1, -0.7)[n] + 0.06 * math.sin(t * 3 + n)
            by = 1.05
            bz = SAND + 0.5 + 3.0 * a
            r = 0.05 * min(1.0, a / 0.1, (1 - a) / 0.08) * (0.8 + 0.2 * (n % 2))
        else:
            m = n - 8
            a = ((t + m * 0.1) / 0.6) % 1.0
            bx = x + (m - 2.5) * 0.09 + 0.25 * a * (m - 2.5) / 2.5
            by = OY - 0.4
            bz = rz - 0.1 - 0.9 * a
            r = 0.06 * (1 - a) * w_s * min(1.0, a / 0.1)
        if r < 0.004:
            b.scale = (0, 0, 0)
        else:
            b.location = (bx, by, bz)
            b.scale = (r, r, r)

    # the drops
    for g, t0 in zip(O["drops"], (T_RED, T_TEAL)):
        s = kit.pop(t, t0, 0.35) * (1 - kit.ramp(t, T_DROPS_OFF, T_DROPS_OFF + 0.35))
        g.scale = (s, s, s) if s > 0.01 else (0, 0, 0)

    # VOCÊ: watches the octopus, looks at the drops, hops at the answer
    hop = 0.0
    for t0, hh in ((T_ANS, 0.16), (T_ANS + 0.55, 0.12)):
        if t0 <= t <= t0 + 0.5:
            hop += hh * math.sin(math.pi * (t - t0) / 0.5)
    look_drop = kit.ramp(t, T_RED - 0.2, T_RED + 0.3) * (1 - kit.ramp(t, T_DROPS_OFF - 0.3, T_DROPS_OFF + 0.2))
    tx = kit.lerp(x, -1.55, look_drop)
    ty = kit.lerp(OY, -1.6, look_drop)
    hd = V((tx - YOU_P[0], ty - YOU_P[1], 0)).normalized()
    hd = hd.lerp(V((0, -1, 0)), 0.35)
    kit.pose_person(you, (YOU_P[0], YOU_P[1], 0.03 + hop), (hd.x, hd.y), False, t, 1.0,
                    arms_up=(T_ANS <= t < T_ANS + 1.3), tilt=(0.12 * look_drop, 0))
    you["parts"]["arrow"].scale = (0.8, 0.8, 0.8)

    # camera: medium on the octopus, push in to the window, wide for the drops, follow the swim, wide, card
    focus_oct = V((x, OY - 0.8 * SO, rz + WIN_Z * SO))
    tg, fh = V((0.5, 0.0, 1.65)), 5.0
    fh -= 0.15 * kit.ramp(t, 0, T_IN0)
    k = kit.ramp(t, T_IN0, T_IN1)
    tg, fh = tg.lerp(V((OX0, 0.0, ROOT_Z + WIN_Z * SO - 0.02)), k), kit.lerp(fh, 3.35 * SO, k)
    fh -= 0.12 * kit.ramp(t, T_IN1, T_OUT0)
    k = kit.ramp(t, T_OUT0, T_OUT1)
    tg, fh = tg.lerp(V((-0.45, 0.0, 1.9)), k), kit.lerp(fh, 9.6, k)
    k = kit.ramp(t, T_SW0, T_SW1) * (1 - kit.ramp(t, T_BACK0, T_BACK1))
    tg, fh = tg.lerp(V((x, 0.0, rz + 0.6)), k), kit.lerp(fh, 6.0, k)
    k = kit.ramp(t, T_CARD - 0.9, T_CARD + 0.9)
    tg, fh = tg.lerp(V((-0.45, 0.0, 1.0)), k), kit.lerp(fh, 10.0, k)
    wide = kit.ramp(t, T_OUT0, T_OUT1) * (1 - kit.ramp(t, T_SW0, T_SW1)) + kit.ramp(t, T_BACK0, T_BACK1)
    focus = focus_oct.lerp(V((-0.9, -0.6, 1.2)), min(1.0, wide))
    kit.aim(M, tg, az=-90, el=10, dist=40.0, lens=36.0 * 40.0 / fh, focus=focus)
    M["_cam"].data.dof.aperture_fstop = 1.4

    bpy.context.view_layer.update()
    mw = root.matrix_world

    def wp(local):
        return tuple(mw @ V(local))
    h_top = [wp(W((uv[0], uv[1] + s * 1.15))) for (_, s, uv) in O["hearts"]]
    tip = arm_points(2, t, floor_local)[8][0]
    return {"pts": {"you": (YOU_P[0], YOU_P[1], 0.03 + hop + 1.62 * 1.3 / 1.12), "main": h_top[0], "gl": h_top[1], "gr": h_top[2],
                    "gillL": wp(W((GILL_L[0] - 0.05, GILL_L[1] + 0.13))), "gillR": wp(W((GILL_R[0] + 0.05, GILL_R[1] + 0.13))),
                    "octo": wp((0, 0, 2.55)), "arm": wp(tuple(tip)), "red": (-1.85, -1.6, 0.95), "teal": (-0.95, -1.6, 0.95),
                    "win": wp(W((0, -WIN_R - 0.05)))},
            "beats": main_beats(t), "lit": sum(1 for v in info if v > 0.5), "paused": round(paused(t), 3),
            "swim": round(w_s, 3), "c0": round(heart_colour(t, 0)[1], 3), "c1": round(heart_colour(t, 1)[1], 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

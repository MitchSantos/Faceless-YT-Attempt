"""CuboLab: "Quão rápida é a luz?" (a race against a stopwatch, on three clay models that shrink in turn).

The camera never moves: each stage "pulls back" by shrinking the Earth model towards the lower left while the
next target comes into frame. The glowing teal bead is a pulse of light leaving the subject's flashlight.
Facts shown: light travels at about 300,000 km/s (299,792). The Earth's circumference is about 40,000 km, so
light would go around it about 7.5 times in one second (it does not really bend around the Earth: the caption
says "if"). A jet at 900 km/h covers 250 m in that second and needs about 45 hours for one lap. The Moon is
about 384,400 km away: about 1.3 s (1.28). The Sun is about 150 million km away: 8 min 20 s, so we see the Sun
as it was 8 minutes ago. The nearest star after the Sun is about 4.2 light-years away.
Sizes and distances are not to scale between the stages (the overlay says so).
    python tools/explainer/luz.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 47.0
N = int(END * FPS)
V = kit.Vector

# ---- timing (keep in step with luz_overlay.py) ----
T_DOCK, T_GO, T_ONE = 3.3, 4.6, 14.6          # hook ends docked; the slow-motion second: 7.5 laps
P1A, P1B = 16.3, 18.3                         # first pull back (Earth + Moon)
T_GO2, T_MOON = 19.0, 22.8
P2A, P2B = 24.5, 26.5                         # second pull back (the Sun)
T_GO3, T_SUN = 27.3, 32.2
T_RET0, T_RET1 = 33.7, 35.5                   # the Sun's own light comes back to the subject
T_STAR, T_SG, T_SE = 37.2, 38.3, 40.4         # the star drops in; its light leaves, arrives
T_CARD = 42.0
LAPS, HOOK0, HOOKL = 7.5, 0.30, 3.0           # laps in one second; the hook runs from lap 0.30 to lap 3

# ---- layout ----
R0 = 2.3                                      # the globe at stage 1
E_POS = ((0.0, 4.0), (-2.55, 2.7), (-2.8, 2.2))        # globe centre (x, z) at stages 1, 2, 3
E_G = (1.0, 0.42, 0.30)                                 # globe scale
YOU_S = (1.43, 1.15, 1.10)                               # the subject's scale (kept readable: not to scale)
MOON_R = 0.42
MOON_POS = ((6.6, 10.8), (1.9, 7.4), (-2.8 + 1.12, 2.2 + 0.6))
MOON_S = (1.0, 1.0, 0.33)
SUN_R, SUN_Y, SUN_Z = 1.7, 0.9, 5.9
SUN_X = (10.9, 10.9, 1.6)
STAR = (-2.55, 0.5, 8.2)
WATCH = (3.05, -1.1, 0.88)                    # stopwatch centre
ORB_Y = -0.75                                 # the lap runs in a plane in front of the globe
SH = (-0.235, 0.0, 0.60)                      # the subject's shoulder (local)
PLANE_A = math.radians(38)


def glide(x, e=0.06):
    """0..1 at constant speed with short eased ends."""
    x = min(max(x, 0.0), 1.0)
    v = 1.0 / (1.0 - e)
    if x < e:
        return v * x * x / (2 * e)
    if x > 1 - e:
        return 1.0 - v * (1 - x) ** 2 / (2 * e)
    return v * (x - e / 2)


def hook_laps(t):
    return HOOK0 + (HOOKL - HOOK0) * (1 - (1 - min(max(t / T_DOCK, 0.0), 1.0)) ** 1.6)


def chain(vals, k1, k2):
    return kit.lerp(kit.lerp(vals[0], vals[1], k1), vals[2], k2)


def _aim(P, k, tgt):
    """Elevation of the flashlight arm so it points from the shoulder at tgt (x, z)."""
    return math.atan2(tgt[1] - (P.z + 0.60 * k), tgt[0] - P.x)


def layout(t):
    k1, k2 = kit.ramp(t, P1A, P1B), kit.ramp(t, P2A, P2B)
    g, k = chain(E_G, k1, k2), chain(YOU_S, k1, k2)
    E = V((chain([p[0] for p in E_POS], k1, k2), 0.0, chain([p[1] for p in E_POS], k1, k2)))
    P = E + V((0, 0, R0 * g))                                   # the subject's feet
    moon = V((chain([p[0] for p in MOON_POS], k1, k2), 0.0, chain([p[1] for p in MOON_POS], k1, k2)))
    ms = chain(MOON_S, k1, k2)
    sun = V((chain(SUN_X, k1, k2), SUN_Y, SUN_Z))
    # the arm: level, then up at the Moon, then up at the Sun, then down once the answer is in
    e2 = _aim(P, k, (MOON_POS[1][0], MOON_POS[1][1]))
    e3 = _aim(P, k, (SUN_X[2], SUN_Z))
    e = kit.lerp(kit.lerp(0.0, e2, kit.ramp(t, P1A + 0.5, P1B)), e3, kit.ramp(t, P2A + 0.3, P2B))
    e = kit.lerp(e, -math.pi / 2, kit.ramp(t, T_RET1 + 0.3, T_RET1 + 1.0))
    turn = kit.ramp(t, T_STAR - 0.3, T_STAR + 0.5)              # turns round to look up at the star
    a = math.radians(-112) * turn
    head = (math.cos(a), math.sin(a))
    tip = P + V((0.66 * k * math.cos(e), -0.235 * k, k * (0.60 + 0.66 * math.sin(e))))
    face = P + V((0.26 * k * head[0], 0.26 * k * head[1], 0.90 * k))
    return dict(k1=k1, k2=k2, g=g, k=k, E=E, P=P, moon=moon, ms=ms, sun=sun, e=e, head=head, tip=tip, face=face)


def pulse_u(t):
    """(segment, progress, size) of the light pulse."""
    if t < T_DOCK:
        return "hook", hook_laps(t), 1.0
    if t < T_GO:
        return "dock", 0.0, 1.0
    if t < P1A:
        return "orb", LAPS * glide((t - T_GO) / (T_ONE - T_GO), 0.04), 1 - kit.ramp(t, P1A - 0.4, P1A - 0.05)
    if t < T_GO2:
        return "dock", 0.0, kit.ramp(t, P1B - 0.3, P1B + 0.1)
    if t < P2A:
        return "moon", glide((t - T_GO2) / (T_MOON - T_GO2)), 1 - kit.ramp(t, P2A - 0.4, P2A - 0.05)
    if t < T_GO3:
        return "dock", 0.0, kit.ramp(t, P2B - 0.3, P2B + 0.1)
    if t < T_RET0:
        return "sun", glide((t - T_GO3) / (T_SUN - T_GO3)), 1.0
    if t < T_SG:
        return "ret", glide((t - T_RET0) / (T_RET1 - T_RET0)), 1 - kit.ramp(t, T_RET1 - 0.05, T_RET1 + 0.2)
    return "star", glide((t - T_SG) / (T_SE - T_SG)), kit.ramp(t, T_SG, T_SG + 0.3) * (1 - kit.ramp(t, T_SE - 0.05, T_SE + 0.2))


def _hit(centre, r, frm):
    return centre + (frm - centre).normalized() * r


def pulse_pos(seg, u, L):
    """Where the pulse is, and how much path one unit of u is (for the trail). None = not out yet."""
    tip = L["tip"]
    if seg == "dock":
        return tip, 1.0
    if seg in ("hook", "orb"):
        ro = (R0 + 0.60 * YOU_S[0]) * L["g"]
        a = 2 * math.pi * u
        p = L["E"] + V((ro * math.sin(a), ORB_Y, ro * math.cos(a)))
        w = (1 - kit.ramp(u, HOOKL - 0.12, HOOKL)) if seg == "hook" else kit.ramp(u, 0.0, 0.10)
        if seg == "orb" and u < 0:
            return None, 1.0
        return tip.lerp(p, w), 2 * math.pi * ro
    if seg == "moon":
        a, b = tip, _hit(L["moon"], MOON_R * L["ms"] + 0.16, tip)
    elif seg == "sun":
        a, b = tip, _hit(L["sun"], SUN_R + 0.16, tip)
    elif seg == "ret":
        a, b = _hit(L["sun"], SUN_R + 0.16, tip), L["face"] + V((0.16, -0.1, 0.0))
    else:
        a, b = V(STAR) + V((0, -0.3, -0.55)), L["face"] + V((0.0, -0.2, 0.0))
    if u < 0:
        return None, 1.0
    return a.lerp(b, u), (b - a).length


def pulse(t):
    seg, u, s = pulse_u(t)
    L = layout(t)
    p, per = pulse_pos(seg, u, L)
    return seg, u, s, L, p, per


def watch_angle(t):
    """The stopwatch hand: one turn per second (per minute on the way to the Sun)."""
    if t < T_DOCK:
        return 2 * math.pi * 3 * (hook_laps(t) - HOOK0) / (HOOKL - HOOK0)
    if t < T_GO2:
        return 2 * math.pi * glide((t - T_GO) / (T_ONE - T_GO), 0.04) if t >= T_GO else 0.0
    if t < T_GO3:
        return 2 * math.pi * (1.28 * glide((t - T_GO2) / (T_MOON - T_GO2)) - 0.28 * kit.ramp(t, P2A, P2B))
    return 2 * math.pi * (500.0 / 60.0) * glide((t - T_GO3) / (T_SUN - T_GO3))


def running(t):
    return t < T_DOCK - 0.3 or T_GO <= t < T_ONE or T_GO2 <= t < T_MOON or T_GO3 <= t < T_SUN


def _on_globe(lon, lat, r):
    return V((math.sin(lon) * math.cos(lat) * r, -math.cos(lon) * math.cos(lat) * r, math.sin(lat) * r))


def _star(m):
    """A puffy five-point clay star facing the camera, about 0.9 across, origin at its centre."""
    bpy = kit.bpy
    vs, fs = [], []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        r = 0.62 if k % 2 == 0 else 0.27
        vs.append((r * math.cos(a), 0.0, r * math.sin(a)))
    vs += [(0, -0.22, 0), (0, 0.22, 0)]
    for k in range(10):
        fs.append((k, (k + 1) % 10, 10))
        fs.append(((k + 1) % 10, k, 11))
    me = bpy.data.meshes.new("star")
    me.from_pydata(vs, [], fs)
    me.update()
    o = bpy.data.objects.new("star", me)
    bpy.context.collection.objects.link(o)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.03, 3
    me.materials.append(m)
    return o


def build():
    rng = random.Random(8)
    bpy = kit.bpy
    sc, M = kit.start("B")
    kit.slab(M, 8.6, 3.4, top=M["floor"][0])
    box("backwall", (0, 4.2, 9), (70, 0.4, 30), mat("backwall", (0.20, 0.27, 0.35)), 0.0)
    O = dict(M=M)

    # ---- the globe (a group at its centre, so it can shrink) and its stand ----
    sea = mat("sea", (0.17, 0.40, 0.58))
    land = [mat("land0", (0.36, 0.56, 0.28)), mat("land1", (0.50, 0.58, 0.28)), mat("land2", (0.78, 0.66, 0.40))]
    parts = [kit.ball("globe", (0, 0, 0), R0, sea, 72)]
    conts = [(-0.55, 0.30, 6), (-0.35, -0.42, 5), (0.55, 0.42, 6), (0.62, -0.18, 4), (1.25, -0.55, 3), (-1.25, 0.05, 3),
             (2.4, 0.3, 5), (3.6, -0.2, 5)]
    for ci, (lon, lat, n) in enumerate(conts):
        for k in range(n):
            lo = lon + (rng.uniform(-0.26, 0.26) if k else 0.0)
            la = lat + (rng.uniform(-0.26, 0.26) if k else 0.0)
            p = _on_globe(lo, la, R0 - 0.09)
            o = kit.ball("land", p, 1.0, land[(ci + (k == 2)) % 3], 20)
            o.scale = (rng.uniform(0.36, 0.56), rng.uniform(0.33, 0.52), 0.21)
            o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
            o.rotation_euler.rotate_axis("Z", rng.uniform(0, 3))
            parts.append(o)
    ice = kit.ball("ice", (0, 0, -(R0 - 0.12)), 1.0, M["white"], 24)
    ice.scale = (0.8, 0.8, 0.24)
    parts.append(ice)
    # the airliner, parked just above the ground a little way round from the subject
    pl = [box("fuselage", (0, 0, 0), (1.05, 0.21, 0.21), M["white"], 0.08),
          box("nose", (0.49, 0, 0.0), (0.14, 0.17, 0.17), M["dark"], 0.05),
          box("wings", (0.02, 0, -0.02), (0.27, 1.1, 0.05), M["trim"], 0.02),
          box("tailplane", (-0.44, 0, 0.02), (0.15, 0.44, 0.045), M["trim"], 0.015),
          box("fin", (-0.44, 0, 0.16), (0.19, 0.05, 0.24), M["red"], 0.015)]
    plane = kit.group("plane", pl, (math.sin(PLANE_A) * (R0 + 0.30), -0.45, math.cos(PLANE_A) * (R0 + 0.30)))
    plane.rotation_euler = (0.0, PLANE_A, 0.0)
    parts.append(plane)
    O["globe"] = kit.group("globeG", parts)
    O["column"] = kit.cyl("column", (0, 0, 0), 0.26, 1.0, M["baseA"], 24)
    O["foot"] = kit.cyl("foot", (0, 0, 0.13), 1.0, 0.2, M["baseA"], 40)
    O["cup"] = kit.cyl("cup", (0, 0, 0), 0.62, 0.2, M["baseB"], 32)

    # ---- the Moon on its rod ----
    moon_m = mat("moon", (0.74, 0.72, 0.68))
    crater = mat("crater", (0.55, 0.53, 0.50))
    mp = [kit.ball("moon", (0, 0, 0), MOON_R, moon_m, 40)]
    for (lon, lat, r) in ((-0.5, 0.3, 0.13), (0.45, -0.25, 0.10), (0.2, 0.55, 0.07), (-0.2, -0.5, 0.08)):
        p = _on_globe(lon, lat, MOON_R - 0.02)
        o = kit.ball("crater", p, 1.0, crater, 14)
        o.scale = (r, r, 0.035)
        o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
        mp.append(o)
    O["moon"] = kit.group("moonG", mp)
    O["moonRod"] = kit.cyl("moonRod", (0, 0, 0), 0.045, 1.0, M["trim"], 12)
    O["moonFoot"] = kit.cyl("moonFoot", (0, 0, 0.09), 0.34, 0.12, M["baseB"], 24)

    # ---- the Sun on its column (slides in from the right) ----
    sun_m = mat("sun", (0.92, 0.50, 0.07), emit=(1.0, 0.45, 0.05), strength=0.06)
    ray_m = mat("ray", (0.86, 0.36, 0.06), emit=(1.0, 0.40, 0.05), strength=0.04)
    rays = [kit.ball("sun", (0, 0, 0), SUN_R, sun_m, 64)]
    for k in range(12):
        a = k * math.pi / 6
        o = box("ray", (math.sin(a) * (SUN_R + 0.34), 0, math.cos(a) * (SUN_R + 0.34)), (0.34, 0.34, 0.46), ray_m, 0.12)
        o.rotation_euler = (0, a, 0)
        rays.append(o)
    O["sun"] = kit.group("sunG", rays, (SUN_X[0], SUN_Y, SUN_Z))
    O["sunStand"] = kit.group("sunStand", [
        kit.cyl("sunColumn", (0, 0, (SUN_Z - SUN_R) / 2), 0.30, SUN_Z - SUN_R + 0.3, M["baseA"], 24),
        kit.cyl("sunFoot", (0, 0, 0.13), 0.72, 0.2, M["baseA"], 40),
        kit.cyl("sunCup", (0, 0, SUN_Z - SUN_R + 0.05), 0.7, 0.2, M["baseB"], 32)], (SUN_X[0], SUN_Y, 0))

    # ---- the nearest star: hangs on a thread and drops in from above ----
    star_m = mat("starclay", (0.92, 0.62, 0.10), emit=(1.0, 0.6, 0.1), strength=0.10)
    O["star"] = kit.group("starG", [_star(star_m), kit.cyl("thread", (0, 0.02, 5.4), 0.022, 10.0, M["trim"], 8)],
                          (STAR[0], STAR[1], STAR[2] + 9))

    # ---- the stopwatch ----
    wx, wy, wz = WATCH
    rot = (math.pi / 2, 0, 0)
    kit.cyl("watchRim", (wx, wy + 0.06, wz), 0.70, 0.22, M["red"], 48, rot)
    kit.cyl("watchFace", (wx, wy - 0.03, wz), 0.59, 0.10, M["white"], 48, rot)
    for k in range(12):
        a = k * math.pi / 6
        big = k % 3 == 0
        tk = box("tick", (wx + 0.47 * math.sin(a), wy - 0.085, wz + 0.47 * math.cos(a)),
                 (0.06 if big else 0.035, 0.02, 0.15 if big else 0.08), M["dark"], 0.008)
        tk.rotation_euler = (0, a, 0)
    hand = box("hand", (0, 0, 0.19), (0.085, 0.04, 0.50), M["red"], 0.02)
    O["hand"] = kit.group("handPivot", [hand], (wx, wy - 0.12, wz))
    kit.cyl("watchCap", (wx, wy - 0.13, wz), 0.07, 0.06, M["dark"], 20, rot)
    kit.cyl("watchStem", (wx, wy + 0.06, wz + 0.77), 0.10, 0.18, M["baseB"], 16)
    O["btnOff"] = kit.cyl("btnOff", (wx, wy + 0.06, wz + 0.91), 0.17, 0.12, M["red"], 20)
    O["btnOn"] = kit.cyl("btnOn", (wx, wy + 0.06, wz + 0.91), 0.17, 0.12, M["red_glow"], 20)
    for sx in (-1, 1):
        box("watchFoot", (wx + sx * 0.38, wy + 0.06, 0.10), (0.26, 0.36, 0.16), M["baseB"], 0.05)

    # ---- the subject and the flashlight ----
    you = kit.person(M, rng, you=True)
    you["size"] = 1.0
    torch = kit.group("torch", [kit.cyl("torchBody", (0, 0, 0), 0.062, 0.30, M["dark"], 16),
                                kit.cyl("torchHead", (0, 0, 0.19), 0.105, 0.13, M["trim"], 20),
                                kit.cyl("torchLens", (0, 0, 0.258), 0.082, 0.02, M["accent_glow"], 20)])
    torch.parent = you["root"]
    O["you"], O["torch"] = you, torch

    # ---- the pulse of light: a glowing bead, a tapering tail and a little light of its own ----
    bead_m = mat("bead", (0.0, 0.30, 0.28), emit=(0.0, 0.70, 0.62), strength=0.85, clay=0)
    O["bead"] = kit.ball("pulse", (0, 0, 0), 0.20, bead_m, 24)
    tail_m = mat("tail", (0.0, 0.26, 0.25), emit=(0.0, 0.62, 0.56), strength=0.55, clay=0)
    O["tail"] = [kit.ball("tail", (0, 0, 0), 0.19, tail_m, 12) for _ in range(34)]
    d = bpy.data.lights.new("pulseLight", "POINT")
    d.color, d.shadow_soft_size = (0.25, 1.0, 0.92), 0.35
    O["plight"] = bpy.data.objects.new("pulseLight", d)
    sc.collection.objects.link(O["plight"])

    key = M["_key"]
    key.location = (-8, -11, 15)
    key.data.energy, key.data.size = 2800, 7.0
    key.rotation_euler = (V((0, 0, 4.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 520, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (3.5, -11, 1.5)
    o.rotation_euler = (V((0, 0, 2.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, O


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    seg, u, ps, L, pp, per = pulse(t)
    E, g, k, P = L["E"], L["g"], L["k"], L["P"]

    # globe and stand
    O["globe"].location, O["globe"].scale = E, (g, g, g)
    bottom = E.z - R0 * g
    cs = 0.45 + 0.55 * g
    O["column"].location, O["column"].scale = (E.x, 0, bottom / 2), (cs, cs, bottom)
    O["foot"].location.x = E.x
    O["foot"].scale = (0.5 + 0.5 * g, 0.5 + 0.5 * g, 1)
    O["cup"].location, O["cup"].scale = (E.x, 0, bottom + 0.02), (g ** 0.7, g ** 0.7, 1)

    # moon, sun, star
    m, ms = L["moon"], L["ms"]
    O["moon"].location, O["moon"].scale = m, (ms, ms, ms)
    O["moon"].rotation_euler.z = 0.25 * math.sin(t * 0.4)
    rod = m.z - MOON_R * ms * 0.8
    O["moonRod"].location, O["moonRod"].scale = (m.x, 0.0, rod / 2), (1, 1, rod)
    O["moonFoot"].location.x = m.x
    s = L["sun"]
    O["sun"].location = s
    O["sun"].rotation_euler.y = 0.10 * t
    w = 1 + 0.012 * math.sin(t * 2.2)
    O["sun"].scale = (w, w, w)
    O["sunStand"].location.x = s.x
    drop = kit.ramp(t, T_STAR, T_STAR + 0.9)
    sz = STAR[2] + 9 * (1 - drop) + 0.22 * math.sin(math.pi * kit.ramp(t, T_STAR + 0.7, T_STAR + 1.5)) * (1 - kit.ramp(t, T_STAR + 0.7, T_STAR + 1.5))
    O["star"].location = (STAR[0], STAR[1], sz)
    O["star"].rotation_euler = (0, 0.02 * math.sin(t * 1.3 + 0.6), 0.5 * math.sin(t * 0.9))

    # stopwatch
    O["hand"].rotation_euler.y = watch_angle(t)
    run = running(t)
    O["btnOn"].scale = (1, 1, 1) if run else (0, 0, 0)
    O["btnOff"].scale = (0, 0, 0) if run else (1, 1, 1)

    # the subject: flinches as the pulse whips past, cheers on each arrival, squints at the sunlight
    hop = 0.0
    if seg in ("hook", "orb") and 0.5 < u < LAPS - 0.2:
        fr = u % 1.0
        hop = 0.13 * k * math.exp(-((fr if fr < 0.5 else fr - 1.0) - 0.03) ** 2 / 0.05 ** 2)
    cheer = any(a + 0.15 < t < a + 1.35 for a in (T_ONE, T_MOON, T_SUN))
    if cheer:
        a = next(a for a in (T_ONE, T_MOON, T_SUN) if a + 0.15 < t < a + 1.35)
        hop += 0.12 * k * abs(math.sin((t - a - 0.15) * 2 * math.pi * 1.25)) * kit.ramp(t, a + 0.15, a + 0.3) * (1 - kit.ramp(t, a + 1.1, a + 1.35))
    squint = T_RET1 - 0.1 < t < T_RET1 + 1.1 or T_SE - 0.1 < t < T_SE + 0.9
    you = O["you"]
    kit.pose_person(you, (P.x, P.y, P.z + hop - 0.02 * k), L["head"], False, t, k, squint=squint, arms_up=cheer)
    e = L["e"]
    d = V((0, -math.cos(e), math.sin(e)))
    sh = V(SH)
    arm = you["parts"]["armL"]
    arm.location = sh + d * 0.14
    arm.rotation_euler.x = -(math.pi / 2 + e)
    O["torch"].location = sh + d * 0.40
    O["torch"].rotation_euler = (math.pi / 2 - e, 0, 0)

    # the pulse and its tail
    h = 0.5 / FPS
    pa, pb = pulse(t - h)[4], pulse(t + h)[4]
    speed = (pb - pa).length / (2 * h) if (pa is not None and pb is not None and ps > 0.02) else 0.0
    tl = min(0.20 * speed + 0.9 * min(1.0, speed / 0.6), 4.0)
    if seg == "dock":
        ps *= 0.86 + 0.10 * math.sin(t * 7.0)
    bead = O["bead"]
    bead.location, bead.scale = pp, (ps, ps, ps)
    nb = len(O["tail"])
    for j, b in enumerate(O["tail"]):
        f = (j + 1) / nb
        q, _ = pulse_pos(seg, u - tl * f / per, L)
        if q is None or tl < 0.05 or ps <= 0.02:
            b.scale = (0, 0, 0)
            continue
        r = ps * (1 - f) ** 0.75 * 0.95
        b.location, b.scale = q, (r, r, r)
    O["plight"].location = pp + V((0, -1.1, 0.1))          # held off towards the camera so nothing nearby burns out
    O["plight"].data.energy = 170 * ps * min(1.0, max(0.12, ((pp - L["face"]).length - 0.4) / 2.2))

    kit.aim(M, (0, 0, 5.0), az=-90, el=6, dist=40.0, lens=96.0, focus=(0, -0.3, 5.0))
    pts = {"you": (P.x, P.y, P.z + hop + 1.86 * k), "side": (P.x - 0.85 * k, P.y, P.z + 0.92 * k), "globe": tuple(E), "earth": (E.x, 0, E.z - R0 * g - 0.1),
           "plane": tuple(E + V((math.sin(PLANE_A), 0, math.cos(PLANE_A))) * (R0 + 0.55) * g),
           "moon": (m.x, 0, m.z + MOON_R * ms), "sun": (s.x, s.y, s.z + SUN_R + 0.5), "sunc": tuple(s),
           "star": (STAR[0], STAR[1], sz + 0.5), "watch": (WATCH[0], WATCH[1], WATCH[2] + 1.0), "pulse": tuple(pp)}
    laps = u if seg == "orb" else 0.0
    return {"pts": pts, "seg": seg, "u": round(u, 5), "laps": round(laps, 4), "ps": round(ps, 3),
            "k1": round(L["k1"], 4), "k2": round(L["k2"], 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

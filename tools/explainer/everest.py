"""CuboLab: "Por que falta ar no topo do Everest?" (a clay mountain on a turntable, a spiral trail around it).

VOCÊ climbs a spiral ledge from sea level to the summit (8.849 m). The mountain sits on a turntable that turns as
VOCÊ walks, so VOCÊ always stays on the side facing us (no ramp ever passes in front of them) and the camera only
has to rise. The air is a field of small clay balls in front of the mountain: cream balls are air, 21 of every 100
are red (oxygen). Their density falls with height as the air pressure does (about exp(-h / 8 km), which gives about
1/3 at the summit), and the red share stays 21% all the way up: there is just less air. The HUD gauge
"AR POR RESPIRAÇÃO" follows the same curve (100% -> 33%). A red dashed ring marks 8.000 m ("zona da morte").
At the top a plane crosses above (planes fly at about 10-12 km; the cabin is pressurized as if at about 2.400 m).
End: VOCÊ at the summit with an oxygen bottle and mask. Vertical scale is linear: 12 model units = 8.849 m.
    python tools/explainer/everest.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- timing (keep in step with everest_overlay.py) ----
T_TOP = 26.0                        # reaches the summit
T_UP0, T_UP1 = 29.6, 31.4           # camera tilts up to the sky above the summit
T_PL0, T_PL1 = 30.6, 36.0           # the plane crosses
T_DN0, T_DN1 = 35.6, 37.4           # camera back down and closer
T_BOT = 38.6                        # oxygen bottle
T_CARD = 41.0

# ---- facts and scale ----
ALT_TOP = 8849.0
H = 12.0                            # model height of 8.849 m
Z0 = 0.15                           # walking surface at sea level (the turntable's top)
ZS = Z0 + H                         # walking surface at the summit
SCALE_H = 8000.0                    # air pressure ~ exp(-h / 8 km): 33% at 8.849 m
OUT = 0.40                          # VOCÊ walks this far outside the mountain's surface


def z_of(alt):
    return Z0 + alt / ALT_TOP * H


def alt_of(z):
    return max(0.0, (z - Z0) / H * ALT_TOP)


def air(alt):
    """Share of sea-level air in each breath."""
    return math.exp(-alt / SCALE_H)


def rad(z):
    """Radius of the mountain at height z."""
    u = min(max((z - Z0) / H, 0.0), 1.0)
    return 0.80 + 2.75 * (1 - u) ** 1.2


# ---- the trail: a spiral ledge, (angle, z) sampled finely; flat for the first stretch (the shore) ----
def _spiral():
    pts, a, z, s, flat = [(0.0, Z0, 0.0)], 0.0, Z0, 0.0, 0.5
    da = 0.004
    while z < ZS:
        r = rad(z) + OUT
        ds = r * da
        u = (z - Z0) / H
        slope = 0.0 if s < flat else 0.30 + 0.32 * u
        a += da
        s += ds
        z = min(ZS, z + slope * ds)
        pts.append((a, z, s))
    return pts


SPIRAL = _spiral()
A_END, S_END = SPIRAL[-1][0], SPIRAL[-1][2]
S_IN = 0.75                         # the last steps: in from the ledge onto the summit
LEN = S_END + S_IN


def at_arc(s):
    """(angle on the mountain, radius from its axis, z) at arc length s."""
    if s >= S_END:
        k = min((s - S_END) / S_IN, 1.0)
        return A_END, rad(ZS) + OUT - (rad(ZS) + OUT - 0.42) * k, ZS
    s = max(s, 0.0)
    lo, hi = 0, len(SPIRAL) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if SPIRAL[m][2] <= s:
            lo = m
        else:
            hi = m
    (a0, z0, s0), (a1, z1, s1) = SPIRAL[lo], SPIRAL[hi]
    f = (s - s0) / (s1 - s0) if s1 > s0 else 0.0
    z = z0 + (z1 - z0) * f
    return a0 + (a1 - a0) * f, rad(z) + OUT, z


def arc_at_z(z):
    for a, zz, s in SPIRAL:
        if zz >= z:
            return s
    return S_END


# (time, arc length): steady, slower above 7 km, a last few steps onto the summit
KEYS = [(-1.0, -1.3), (0.0, 0.0), (6.5, arc_at_z(z_of(2000))), (11.0, arc_at_z(z_of(4000))),
        (15.4, arc_at_z(z_of(6000))), (18.6, arc_at_z(z_of(7200))), (21.2, arc_at_z(z_of(8000))),
        (25.0, S_END), (T_TOP, LEN), (END + 2, LEN)]


def _raw(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _precompute():
    pad = 12
    raw = [_raw((i - pad) / FPS) for i in range(N + 2 * pad)]
    sm = []
    for i in range(pad, N + pad):
        w = raw[i - 6:i + 7]
        sm.append(sum(w) / len(w))
    return sm


ARC = _precompute()


def state(i):
    """(t, angle, radius, z, walking speed)."""
    t = i / FPS
    s = ARC[i]
    a, r, z = at_arc(max(s, 0.0))
    sp = (ARC[min(i + 1, N - 1)] - ARC[max(i - 1, 0)]) * FPS / 2
    return t, a, r, z, sp


# ---- the air: a field of balls in front of the mountain, denser low down ----
def _air():
    rng = random.Random(37)
    out = []
    zmax = 18.5
    k = 1.0 / (SCALE_H / ALT_TOP * H)          # density ~ exp(-k (z - Z0)) in model units
    a, b = math.exp(-k * 0.25), math.exp(-k * (zmax - Z0))
    n = 260
    for j in range(n):
        u = (j + rng.random()) / n
        z = Z0 - math.log(a - u * (a - b)) / k   # inverse of the truncated exponential
        x = rng.uniform(-5.2, 5.2)
        y = -(rad(z) + OUT + 0.62 + 0.75 * rng.random())
        out.append([x, y, z, rng.uniform(0, 6.28), rng.uniform(0, 6.28), False])
    out.sort(key=lambda p: p[2])
    for j, p in enumerate(out):                 # exactly 21 of every 100, spread evenly through the heights
        p[5] = math.floor((j + 1) * 0.21) > math.floor(j * 0.21)
    return out


AIR = _air()


def _pick(red, x, z):
    return min((j for j, p in enumerate(AIR) if p[5] == red),
               key=lambda j: (AIR[j][0] - x) ** 2 + (AIR[j][2] - z) ** 2)


TAG_AIR = _pick(False, -0.95, Z0 + 2.9)
TAG_O2 = _pick(True, 0.85, Z0 + 2.0)


def air_pos(j, t, yz):
    """Ball j at time t, nudged aside around the climber (at x = 0, feet at yz) so the air parts around them."""
    x, y, z, p1, p2, _ = AIR[j]
    x += 0.10 * math.sin(t * 0.55 + p1)
    z += 0.08 * math.sin(t * 0.73 + p2)
    dx, dz = x, z - (yz + 0.7)
    d = math.hypot(dx, dz * 0.8) + 1e-6
    push = max(0.0, 0.9 - d) / 0.9
    if push > 0:
        x += dx / d * 0.55 * push * push
        z += dz / d * 0.45 * push * push
    return x, y, z


def _cloud(M, w):
    ps = [box("cloud", (0, 0, 0), (w, 0.30, 0.28), M["white"], 0.13),
          box("cloud", (-0.17 * w, 0.01, 0.16), (w * 0.46, 0.26, 0.26), M["white"], 0.12),
          box("cloud", (0.15 * w, -0.01, 0.12), (w * 0.40, 0.24, 0.22), M["white"], 0.10)]
    return kit.group("cloud", ps)


def _plane(M):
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
    return kit.group("plane", pp)


def build():
    rng = random.Random(8849)
    sc, M = kit.start("B")
    kit.slab(M, 9.4, 8.8, top=M["floor"][0])
    box("backwall", (0, 8.0, 14), (90, 0.4, 48), mat("backwall", (0.42, 0.60, 0.78)), 0.0)
    sea = mat("sea", (0.16, 0.42, 0.60))
    sand = mat("sand", (0.86, 0.74, 0.50))
    rockA, rockB = mat("rockA", (0.44, 0.39, 0.35)), mat("rockB", (0.34, 0.31, 0.29))
    rockC = mat("rockC", (0.52, 0.46, 0.40))
    snow = mat("snow", (0.93, 0.93, 0.92))
    trail = mat("trail", (0.80, 0.68, 0.50))
    # the sea all around the turntable (fixed), the turntable is a sandy island
    box("sea", (0, 0, 0.055), (9.3, 8.7, 0.05), sea, 0.03)
    tt = []
    tt.append(kit.cyl("island", (0, 0, (Z0 + 0.03) / 2), rad(Z0) + 0.95, Z0 - 0.03, sand, 72))
    # the mountain: stacked rough rings (rock below, snow above about 6.000 m) with crags stuck on
    nt = 22
    th = (ZS - Z0) / nt
    for k in range(nt):
        z0 = Z0 + th * k
        alt = alt_of(z0)
        hi = alt > 6000
        col = snow if hi else (rockA if k % 2 == 0 else rockB)
        r = rad(z0 + th) + 0.04
        ox, oy = 0.10 * math.sin(k * 2.3), 0.10 * math.cos(k * 1.7)
        o = kit.cyl("tier", (ox, oy, z0 + th / 2), r - 0.10, th + 0.06 + 0.05 * math.sin(k * 3.1), col, 9)
        o.rotation_euler.z = k * 0.9
        o.scale = (1.0 + 0.05 * math.sin(k * 1.3), 1.0 + 0.05 * math.cos(k * 1.9), 1.0)
        tt.append(o)
        nc = 6 if r > 1.6 else 4
        for c in range(nc):
            ang = 2 * math.pi * (c + rng.random() * 0.7) / nc + k
            s = rng.uniform(0.30, 0.55) * min(1.0, r / 1.6 + 0.35)
            hz = th * rng.uniform(0.9, 2.0)
            hz = min(hz, max(0.12, ZS - 0.08 - z0))       # nothing pokes above the summit
            cc = snow if hi else (rockC if (k + c) % 3 == 0 else (rockA if c % 2 else rockB))
            o = box("crag", ((r - 0.22) * math.cos(ang), (r - 0.22) * math.sin(ang), min(z0 + hz / 2 + th * rng.uniform(-0.2, 0.3), ZS - 0.08 - hz / 2)),
                    (s * 1.4, s * 0.8, hz), cc, 0.09, rot=ang + math.pi / 2 + rng.uniform(-0.3, 0.3))
            tt.append(o)
        if 5000 < alt <= 6000:                      # snow patches on the last rocky rings
            for c in range(3):
                ang = 2 * math.pi * c / 3 + k * 0.7
                tt.append(box("snowcap", ((r - 0.3) * math.cos(ang), (r - 0.3) * math.sin(ang), z0 + th + 0.02),
                              (0.55, 0.45, 0.07), snow, 0.03, rot=ang))
    # the spiral ledge, in short tilted pieces: sand on top, a lip of rock below
    step = 0.12                                     # radians per piece
    a = 0.0
    while a < A_END - 1e-6:
        a1 = min(a + step, A_END)
        p0 = min(SPIRAL, key=lambda p: abs(p[0] - a))
        p1 = min(SPIRAL, key=lambda p: abs(p[0] - a1))
        z0, z1 = p0[1], p1[1]
        if z1 > Z0 + 0.02:
            am, zm = (a + a1) / 2, (z0 + z1) / 2
            r = rad(zm) + OUT
            ch = r * (a1 - a)
            tilt = math.atan2(z1 - z0, ch)
            for name, dz, size, m in (("ledge", -0.13, (ch + 0.05, 0.95, 0.26), trail),
                                      ("lip", -0.38, (ch + 0.03, 0.80, 0.30), rockB)):
                o = box(name, ((r - 0.12) * math.cos(am), (r - 0.12) * math.sin(am), zm + dz), size, m, 0.05)
                o.rotation_euler = (0.0, -tilt, am + math.pi / 2)
                tt.append(o)
        a = a1
    # snow on the summit: a flat cap where VOCÊ stands and two lumps behind VOCÊ's final spot
    side, back = A_END + math.pi / 2, A_END + math.pi
    for dx, dy, w, h in ((0.0, 0.0, 1.05, 0.10), (-0.20, 0.55, 0.62, 0.62), (0.30, 0.45, 0.45, 0.42)):
        bx = dx * math.cos(side) + dy * math.cos(back)
        by = dx * math.sin(side) + dy * math.sin(back)
        tt.append(box("peak", (bx, by, ZS - 0.05 + h / 2), (w, w * 0.9, h), snow, 0.12, rot=A_END + 0.4))
    # the flag on the summit, a little behind where VOCÊ stops
    fa = A_END + 0.9
    fx, fy = 0.55 * math.cos(fa), 0.55 * math.sin(fa)
    tt.append(box("pole", (fx, fy, ZS + 0.45), (0.05, 0.05, 0.9), M["trim"], 0.015))
    flag = box("flag", (fx + 0.22, fy, ZS + 0.76), (0.42, 0.04, 0.26), M["red"], 0.03)
    tt.append(flag)
    # 8.000 m: a red dashed ring on the mountain
    zz = z_of(8000)
    rz = rad(zz) + 0.10
    nd = 14
    for k in range(nd):
        ang = 2 * math.pi * k / nd
        tt.append(box("zone", (rz * math.cos(ang), rz * math.sin(ang), zz + 0.02), (2 * math.pi * rz / nd * 0.55, 0.07, 0.09),
                      M["red"], 0.02, rot=ang + math.pi / 2))
    turn = kit.group("turntable", tt)
    # clouds float beside the mountain (fixed)
    clouds = [(_cloud(M, w), x, y, z, rng.uniform(0, 6.28))
              for x, y, z, w in ((-3.6, 0.5, 4.4, 1.2), (3.4, 0.2, 5.6, 1.0), (-2.6, 1.0, 7.6, 0.9), (2.7, 0.8, 9.2, 0.9))]
    # the air
    cream = mat("airball", (0.90, 0.86, 0.78))
    o2 = mat("o2ball", (0.86, 0.20, 0.14))
    balls = [kit.ball("air", (p[0], p[1], p[2]), 0.085 if p[5] else 0.075, o2 if p[5] else cream, 12) for p in AIR]
    plane = _plane(M)
    # the subject, with the oxygen bottle and mask (hidden until the end)
    you = kit.person(M, rng, you=True)
    you["size"] = 1.22
    gold = mat("bottle", (0.86, 0.60, 0.16))
    bot = [kit.cyl("bottle", (0.40, -0.04, 0.40), 0.13, 0.50, gold, 24),
           kit.cyl("bottleCap", (0.40, -0.04, 0.69), 0.065, 0.09, M["trim"], 16),
           box("tube", (0.30, -0.15, 0.73), (0.22, 0.04, 0.04), M["dark"], 0.01),
           box("mask", (0, -0.225, 0.74), (0.24, 0.07, 0.14), gold, 0.035),
           box("maskTip", (0.0, -0.268, 0.735), (0.10, 0.05, 0.08), M["dark"], 0.015)]
    for b in bot:
        b.parent = you["root"]
    key = M["_key"]
    key.location = (-10, -17, 20)
    key.data.energy, key.data.size = 3400, 9.0
    key.rotation_euler = (V((0, 0, 6.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    for name, en, loc, aimz in (("fill", 900, (6, -16, 5.0), 6.0), ("front", 1200, (1.0, -24, 7.0), 8.0)):
        d = kit.bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, (1.0, 0.92, 0.84), 8.0
        o = kit.bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V((0, 0, aimz)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, bot=bot, balls=balls, clouds=clouds, plane=plane, turn=turn)


def camera(t, z, y):
    """(target, frame height): rise with the climber, then tilt up to the plane, then closer for the bottle."""
    hf0 = 7.4
    tgt, hf = V((0.0, y, z + 1.35)), hf0
    yt = -(rad(ZS) + OUT)
    k = kit.ramp(t, T_UP0, T_UP1)
    tgt, hf = tgt.lerp(V((0.0, yt, ZS + 2.05)), k), math.exp(kit.lerp(math.log(hf), math.log(7.8), k))
    k = kit.ramp(t, T_DN0, T_DN1)
    tgt, hf = tgt.lerp(V((0.25, yt, ZS + 0.95)), k), math.exp(kit.lerp(math.log(hf), math.log(5.0), k))
    return tgt, hf


def pose(sc, O, i):
    t, a, r, z, sp = state(i)
    M, you = O["M"], O["you"]
    # the turntable turns so that VOCÊ's spot on the trail is always at the front (angle -90 degrees)
    O["turn"].rotation_euler.z = -math.pi / 2 - a
    y = -r
    alt = alt_of(z)
    moving = sp > 0.12
    thin = kit.ramp(alt, 7600, 8400)
    k_in = kit.ramp(t, 24.75, 25.2)                 # turns to step in onto the summit
    k_out = kit.ramp(t, T_TOP - 0.05, T_TOP + 0.45)  # then turns to face us
    heading = (kit.lerp(kit.lerp(1.0, 0.2, k_in), 0.25, k_out), kit.lerp(kit.lerp(-0.65, 1.0, k_in), -1.0, k_out))
    cheer = T_TOP + 0.4 < t < T_TOP + 2.0
    squint = (thin > 0.5 and t < T_TOP) or (T_TOP + 2.4 < t < T_BOT)
    bob = 0.03 * math.sin(t * 7.0) * thin if t < T_BOT else 0.0        # heavy breathing
    kit.pose_person(you, (0.0, y, z + bob), heading, moving, t * (1 - 0.35 * thin), 1.0,
                    squint=squint, arms_up=cheer and math.sin(t * 9.0) > -0.3,
                    tilt=(0.10 * thin * (1 - k_in), 0.0))
    for b in O["bot"]:
        s = kit.pop(t, T_BOT, 0.35)
        b.scale = (s, s, s)
    for j, b in enumerate(O["balls"]):
        b.location = air_pos(j, t, z)
    for c, cx0, cy0, cz0, ph in O["clouds"]:
        c.location = (cx0 + 0.15 * math.sin(t * 0.4 + ph), cy0, cz0 + 0.04 * math.sin(t + ph))
    # the plane: crosses right to left above the summit, at about 11 km on the same scale
    kp = (t - T_PL0) / (T_PL1 - T_PL0)
    plx = kit.lerp(3.6, -3.6, kp)
    plz = z_of(11000) + 0.05 * math.sin(t * 2.0)
    ply = -(rad(ZS) + OUT) - 0.6
    pl = O["plane"]
    pl.location = (plx, ply, plz)
    pl.rotation_euler = (0.04 * math.sin(t * 1.3), 0.0, 0.0)
    s = 0.95 if 0.0 <= kp <= 1.0 else 0.0
    pl.scale = (s, s, s)
    tgt, hf = camera(t, z, y)
    dist = 44.0
    kit.aim(M, tgt, az=-90, el=9, dist=dist, lens=36.0 * dist / hf, focus=(0.0, y, z + 0.6))
    M["_cam"].data.dof.aperture_fstop = 0.9
    k = you["size"]
    pa, po = air_pos(TAG_AIR, t, z), air_pos(TAG_O2, t, z)
    zz = z_of(8000)
    return {"pts": {"you": (0.0, y, z + 1.95 * k), "body": (0.0, y, z + 0.6 * k),
                    "air": (pa[0], pa[1], pa[2] + 0.09), "o2": (po[0], po[1], po[2] + 0.1),
                    "zone": (rad(zz) * 0.9, -rad(zz) * 0.45, zz),
                    "plane": (plx, ply, plz + 0.3), "bottle": (0.40 * k, y - 0.04, z + 0.45 * k)},
            "alt": round(alt, 1), "air": round(air(alt), 4), "hf": round(hf, 3)}


if __name__ == "__main__":
    print(f"[everest] spiral: {A_END / (2 * math.pi):.2f} turns, length {LEN:.1f}; air balls {len(AIR)}")
    kit.run(build, pose, N)

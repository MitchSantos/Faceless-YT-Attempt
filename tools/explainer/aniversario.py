"""CuboLab: "23 pessoas: dois aniversários iguais?" (the birthday paradox, as a clay party on the desk).

Facts shown: with n people and 365 equally likely birthdays (29 Feb ignored), the chance that at least two
share a date is P(n) = 1 - (365/365 x 364/365 x ... x (365-n+1)/365): 11.7% for 10, 41.1% for 20, 50.7% for
23, 70.6% for 30, 97.0% for 50, 99.9% for 70. Among n people there are n(n-1)/2 pairs: 253 for 23. The trap:
people compare only with their own date (22 comparisons, 1 - (364/365)^22 = 5.9%), but any pair counts.
The guests' dates come from a seeded RNG; the seed is chosen so that exactly one pair among the first 23
shares a date: the 22nd and the 23rd guest. VOCÊ is the first guest in, and nobody has VOCÊ's date.
    python tools/explainer/aniversario.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.0
N = int(END * FPS)
V = kit.Vector

# ---- timing (keep in step with aniversario_overlay.py) ----
T_CUT = 3.4                              # the hook (the party at 23) cuts back to the empty room
T_FIRST, T_22, T_23 = 4.2, 14.2, 15.6    # sign-up times of guest 1 (VOCÊ), guest 22 and guest 23
T_REV = T_23 + 0.55                      # the two equal signs light up
T_TRAP, T_PAIRS, T_MORE, T_ANS, T_CARD = 20.4, 25.0, 30.8, 37.0, 41.0
T_NONE = T_TRAP + 3.4                    # none of VOCÊ's 22 strings found a match: they dim
MORE = [(23, 30, 31.3, 31.9), (30, 50, 33.0, 34.1), (50, 70, 35.0, 36.0)]   # (from, to, first pop, last pop)

# ---- the guests' birthdays ----
SEED, FIRST, TOTAL = 2073, 23, 70
MONTHS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def chance(n):
    """Chance that at least two of n people share a birthday (365 equally likely dates)."""
    q = 1.0
    for k in range(n):
        q *= (365 - k) / 365
    return 1 - q


def date_str(day):
    """Day of a 365-day year (0-based) as DD/MM."""
    for m, n in enumerate(MONTHS):
        if day < n:
            return f"{day + 1:02d}/{m + 1:02d}"
        day -= n
    raise ValueError(day)


_r = random.Random(SEED)
DAYS = [_r.randrange(365) for _ in range(TOTAL)]
YOU = 0                                            # VOCÊ is the first guest in
PA, PB = FIRST - 2, FIRST - 1                      # the two with the same date: the 22nd and the 23rd guest
_c = Counter(DAYS[:FIRST])
assert sorted(_c.values())[-2:] == [1, 2] and DAYS[PA] == DAYS[PB] and _c[DAYS[YOU]] == 1, "pick another seed"
N_PAIRS = FIRST * (FIRST - 1) // 2                 # 253
P_MINE = 1 - (364 / 365) ** (FIRST - 1)            # someone shares YOUR date: 5.9%

# ---- layout ----
DX, DY = 1.25, 1.2                       # the guests stand on a lattice (main cells plus the cells in between)
AY = -3.1                                # the aisle the first 23 walk in along
X_IN = -9.0                              # they come up the walkway from off screen
SPEED, T_STOP, R_TURN = 3.0, 0.3, 0.35
WALL_Y, WALL_H = 4.3, 1.7
AZ, EL = -84.0, 48.0
SIGN_Z = 1.30                            # sign centre above the feet (times the person's size)


def _spots():
    rng = random.Random(5)
    first = [(0, -2)]                                            # VOCÊ: front row, on the left
    first += [(c, 2) for c in (4, 3, 1, 0)]                      # then the back row first, the front row last
    for j in (1, 0, -1):
        first += [(c, j) for c in (4, 3, 2, 1, 0)]
    first += [(c, -2) for c in (4, 3, 2)]                        # ...and the 22nd and 23rd side by side
    assert len(first) == FIRST
    rest = [(c, j) for j in range(-4, 3) for c in range(5) if (c, j) not in first]
    pts = [((c - 2) * DX, j * DY) for c, j in first]
    late = [((c - 2) * DX, j * DY) for c, j in rest]
    late += [((c - 2.5) * DX, (j + 0.5) * DY) for j in range(-4, 2) for c in range(6)]
    late.sort(key=lambda p: (round(math.hypot(p[0], (p[1] + 0.8) * 0.8), 3), p))
    pts += late[:TOTAL - FIRST]
    out = []
    for k, (x, y) in enumerate(pts):
        j = 0.0 if k in (YOU, PA, PB) else 0.09
        out.append((x + rng.uniform(-j, j), y + rng.uniform(-j, j)))
    return out


SPOTS = _spots()


def _arrivals():
    a = [T_FIRST + (T_22 - T_FIRST) * (k / (FIRST - 2)) ** 0.78 for k in range(FIRST - 1)] + [T_23]
    for n0, n1, t0, t1 in MORE:
        a += [t0 + (t1 - t0) * (k - n0) / (n1 - n0 - 1) for k in range(n0, n1)]
    return a


ARRIVE = _arrivals()                     # when each guest is in place and the sign goes up


def _pairs():
    """All 253 pairs among the first 23: VOCÊ's 22 first (nearest first), then everybody else's."""
    def dist(k):
        return math.dist(SPOTS[k], SPOTS[YOU])
    mine = [(YOU, k) for k in sorted((k for k in range(FIRST) if k != YOU), key=dist)]
    others = [(a, b) for a in range(FIRST) for b in range(a + 1, FIRST) if YOU not in (a, b)]
    return mine + others


PAIRS = _pairs()
N_MINE = FIRST - 1
T_MINE0, T_MINE1 = T_TRAP + 0.4, T_TRAP + 1.9          # VOCÊ's 22 strings go out one by one
T_ALL0, T_ALL1, POW = T_PAIRS + 0.4, T_PAIRS + 4.2, 1.9  # the other 231 race in, faster and faster


def strip_start(m):
    if m < N_MINE:
        return T_MINE0 + (T_MINE1 - T_MINE0) * m / (N_MINE - 1)
    return T_ALL0 + (T_ALL1 - T_ALL0) * ((m - N_MINE + 1) / (N_PAIRS - N_MINE)) ** (1 / POW)


STRIP_T = [strip_start(m) for m in range(N_PAIRS)]


def tri(name, loc, w, h, m, th=0.035):
    """A little clay pennant hanging from loc."""
    bpy = kit.bpy
    vs = [(-w / 2, -th / 2, 0), (w / 2, -th / 2, 0), (0, -th / 2, -h), (-w / 2, th / 2, 0), (w / 2, th / 2, 0), (0, th / 2, -h)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    me.materials.append(m)
    return o


def build():
    rng = random.Random(23)
    bpy = kit.bpy
    sc, M = kit.start("B")
    box("backdrop", (0, 9.5, 9), (70, 0.4, 30), mat("backdrop", (0.25, 0.37, 0.38)), 0.0)

    # ---- the base: the party room and the walkway the guests arrive on ----
    X0, X1, Y0, Y1 = -3.95, 3.95, -5.5, WALL_Y + 0.2
    W, D, xc, yc = X1 - X0, Y1 - Y0, 0.0, (Y0 + Y1) / 2
    box("base", (xc, yc, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (xc, yc, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    nx, ny = 6, 8
    tw, td = W / nx, D / ny
    for i in range(nx):
        for j in range(ny):
            box("tile", (X0 + tw * (i + 0.5), Y0 + td * (j + 0.5), 0.0), (tw - 0.035, td - 0.035, 0.06),
                M["floor"][(i + j) % 2], 0.02)
    box("walkBase", (-10.0, AY, -0.38), (12.6, 2.0, 0.46), M["baseA"], 0.08)
    box("walkRim", (-10.0, AY, -0.10), (12.5, 1.86, 0.10), M["baseB"], 0.04)
    box("walkTop", (-10.0, AY, -0.03), (12.3, 1.5, 0.06), M["floor"][1], 0.02)
    box("doormat", (X0 + 0.55, AY, 0.04), (0.8, 1.3, 0.03), M["wall"], 0.012)

    # ---- back wall, bunting, balloons ----
    box("wall", (0, WALL_Y, WALL_H / 2), (W, 0.25, WALL_H), M["wall"], 0.05)
    box("wallTrim", (0, WALL_Y, WALL_H + 0.05), (W + 0.1, 0.33, 0.12), M["trim"], 0.04)
    fy = WALL_Y - 0.16
    party = [mat(f"party{i}", c) for i, c in enumerate([(0.85, 0.62, 0.18), (0.90, 0.84, 0.72), (0.36, 0.48, 0.66),
                                                         (0.86, 0.50, 0.40), (0.48, 0.60, 0.42), (0.50, 0.32, 0.48)])]
    k = 0
    for s in (-1, 1):                                   # two swags of pennants
        pts = []
        for i in range(9):
            u = i / 8
            pts.append((s * (0.2 + 3.35 * u), WALL_H - 0.16 - 0.26 * (1 - (2 * u - 1) ** 2)))
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            seg = box("string", ((xa + xb) / 2, fy, (za + zb) / 2), (math.hypot(xb - xa, zb - za) + 0.02, 0.03, 0.03),
                      M["trim"], 0.01)
            seg.rotation_euler.y = -math.atan2(zb - za, xb - xa)
            tri("flag", ((xa + xb) / 2, fy - 0.02, (za + zb) / 2 - 0.01), 0.30, 0.36, party[k % len(party)])
            k += 1
    balloons = []
    for bx, by, hz, ci in ((-3.3, 3.55, 1.55, 0), (-2.75, 3.75, 1.25, 3), (3.3, 3.55, 1.50, 2), (2.75, 3.75, 1.20, 4),
                           (3.45, 2.9, 1.15, 5)):
        b = kit.ball("balloon", (0, 0, hz), 0.34, party[ci], 32)
        b.scale = (1, 1, 1.15)
        knot = box("knot", (0, 0, hz - 0.41), (0.08, 0.08, 0.07), party[ci], 0.02)
        cord = box("cord", (0, 0, (hz - 0.42) / 2), (0.022, 0.022, hz - 0.42), M["trim"], 0.008)
        box("weight", (bx, by, 0.10), (0.22, 0.22, 0.14), M["shelf"], 0.04)
        balloons.append(kit.group("balloon", [b, knot, cord], (bx, by, 0.12)))

    # ---- the cake table ----
    ty = 3.55
    box("table", (0, ty, 0.36), (2.5, 0.8, 0.66), M["shelf"], 0.05)
    box("cloth", (0, ty, 0.72), (2.64, 0.94, 0.10), M["white"], 0.04)
    kit.cyl("plate", (0, ty, 0.79), 0.56, 0.05, M["trim"], 40)
    kit.cyl("cake1", (0, ty, 0.97), 0.46, 0.32, party[3], 40)
    kit.cyl("icing1", (0, ty, 1.15), 0.47, 0.07, M["white"], 40)
    kit.cyl("cake2", (0, ty, 1.31), 0.30, 0.26, party[3], 40)
    kit.cyl("icing2", (0, ty, 1.46), 0.31, 0.07, M["white"], 40)
    flames = []
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3
        cx, cy = 0.17 * math.cos(a), ty + 0.17 * math.sin(a)
        box("candle", (cx, cy, 1.60), (0.045, 0.045, 0.22), party[(i * 2) % 3], 0.012)
        flames.append(box("flame", (cx, cy, 1.755), (0.06, 0.06, 0.09), M["glow"], 0.025))
    for sx in (-1, 1):
        kit.cyl("dish", (sx * 0.92, ty - 0.05, 0.79), 0.24, 0.04, M["trim"], 24)
        for i in range(4):
            a = i * math.pi / 2 + sx
            kit.ball("sweet", (sx * 0.92 + 0.11 * math.cos(a), ty - 0.05 + 0.11 * math.sin(a), 0.86), 0.065,
                     party[(i + (sx > 0)) % 6], 16)
    for gx, gy, s, ci, r in ((-2.35, 3.6, 0.50, 2, 0.2), (-1.85, 3.7, 0.36, 0, -0.3), (2.2, 3.65, 0.44, 5, 0.25)):
        box("gift", (gx, gy, 0.03 + s / 2), (s, s, s), party[ci], 0.05, rot=r)
        box("ribbon", (gx, gy, 0.03 + s / 2), (s * 0.2, s + 0.02, s + 0.02), M["white"], 0.02, rot=r)
        box("ribbon", (gx, gy, 0.03 + s / 2), (s + 0.02, s * 0.2, s + 0.02), M["white"], 0.02, rot=r)

    # ---- guests and their date signs ----
    ink = M["eye"]
    glow_ink = mat("glowInk", (1, 1, 1), emit=(1.0, 0.98, 0.92), strength=0.9, clay=0)
    glow_plate = mat("glowPlate", (0.03, 0.50, 0.47), emit=(0.05, 0.72, 0.68), strength=0.55, clay=0)
    rx, rz = -math.radians(EL) * 0.45, math.radians(AZ + 90)

    def sign(body, plate_m, text_m):
        p = box("sign", (0, 0, 0), (0.78, 0.06, 0.34), plate_m, 0.03)
        tx = kit.text(body, (0, -0.036, -0.008), 0.235, text_m, extrude=0.006)
        tx.parent = p
        p.rotation_euler = (rx, 0, rz)
        return p
    guests, signs = [], []
    for k in range(TOTAL):
        guests.append(kit.person(M, rng, you=(k == YOU), marker=False))
        signs.append(sign(date_str(DAYS[k]), M["white"], ink))
    for k, skin in ((PA, 0), (PB, 4)):                  # light faces, so the two read against their dark eyes
        guests[k]["parts"]["head"].data.materials[0] = M["skin"][skin]
    glows = {k: sign(date_str(DAYS[k]), glow_plate, glow_ink) for k in (PA, PB)}

    # ---- the strings between every pair ----
    strip_m = kit.color_mat("strip", emission=0.75, clay=False)
    zr = random.Random(9)
    strips = []
    for m, (a, b) in enumerate(PAIRS):
        s = box("strip", (0, 0, 0), (1.0, 0.042, 0.02), strip_m, 0.0)
        (xa, ya), (xb, yb) = SPOTS[a], SPOTS[b]
        s.rotation_euler.z = math.atan2(yb - ya, xb - xa)
        s["z"] = 0.042 + zr.uniform(0, 0.006)
        s.scale = (0, 0, 0)
        strips.append(s)

    # ---- light ----
    key = M["_key"]
    key.location = (-8, -11, 13)
    key.data.energy, key.data.size = 2100, 7.0
    key.rotation_euler = (V((0, -0.3, 0.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 520, (1.0, 0.9, 0.8), 6.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    fill.location = (7, -12, 6)
    fill.rotation_euler = (V((0, 0, 0.6)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, guests=guests, signs=signs, glows=glows, strips=strips, balloons=balloons, flames=flames)


GAIT = [(-3.05, v) for v in (3.0, 3.0, 3.0, 3.2, 2.8, 3.0, 3.0, 3.0, 3.7, 3.7, 3.0, 3.0, 3.0, 3.4, 3.4, 3.0, 3.0, 3.0, 3.0, 3.7, 3.0, 3.0, 3.0)]
GAIT[5] = GAIT[20] = (-3.66, 3.0)       # each guest: which side of the walkway, how fast (solved so that nobody walks through anybody)


def walk(k, tau):
    """Where guest k is, tau seconds before reaching the spot: along the aisle, up the free lane to the left
    of the column, then a side step onto the spot. Returns (x, y, heading angle) or None while off screen."""
    sx, sy = SPOTS[k]
    lx = sx - DX / 2
    ly, v = GAIT[k]
    pts = [(X_IN, ly), (lx, ly), (lx, sy), (sx, sy)]
    legs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    rem = v * (tau - T_STOP / 2) if tau >= T_STOP else v * tau * tau / (2 * T_STOP)
    d = sum(legs) - rem
    if d < 0:
        return None
    r = min(R_TURN, min(legs) * 0.45)
    c = 0.0
    for n, leg in enumerate(legs):
        (xa, ya), (xb, yb) = pts[n], pts[n + 1]
        ux, uy = (xb - xa) / leg, (yb - ya) / leg
        if n < len(legs) - 1 and abs(d - (c + leg)) < r:          # round the corner
            (xc, yc) = pts[n + 2]
            l2 = legs[n + 1]
            vx, vy = (xc - xb) / l2, (yc - yb) / l2
            u = (d - (c + leg - r)) / (2 * r)
            p0, p2 = (xb - ux * r, yb - uy * r), (xb + vx * r, yb + vy * r)
            x = (1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * xb + u * u * p2[0]
            y = (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * yb + u * u * p2[1]
            return x, y, math.atan2((1 - u) * uy + u * vy, (1 - u) * ux + u * vx)
        if d <= c + leg or n == len(legs) - 1:
            e = min(d - c, leg)
            return xa + ux * e, ya + uy * e, math.atan2(uy, ux)
        c += leg
    return None


def lerp_angle(a, b, k):
    return a + (b - a) * k


def count_at(t):
    if t < T_CUT or t >= T_ANS:
        return FIRST
    return sum(1 for a in ARRIVE if a <= t)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    hook = t < T_CUT
    front = -math.pi / 2                                # facing the camera
    pair_mid = ((SPOTS[PA][0] + SPOTS[PB][0]) / 2, (SPOTS[PA][1] + SPOTS[PB][1]) / 2)

    # how the pair and the room react
    if hook:
        shock, look, cheer = 1.0, 1.0, 0.0
        jump_t = t + 0.35
    else:
        shock = kit.ramp(t, T_REV, T_REV + 0.2) * (1 - kit.ramp(t, T_REV + 2.9, T_REV + 3.4))
        look = kit.ramp(t, T_REV, T_REV + 0.35) * (1 - kit.ramp(t, T_TRAP - 0.9, T_TRAP - 0.2))
        cheer = kit.ramp(t, T_ANS + 0.5, T_ANS + 0.9)
        look = max(look, kit.ramp(t, T_ANS + 0.3, T_ANS + 0.8))
        jump_t = t - T_REV
    lit = hook or t >= T_REV

    you_pt = None
    for k, g in enumerate(O["guests"]):
        sx, sy = SPOTS[k]
        size = g["size"]
        x, y, z, ang, moving, s, sign_s, wide, far_arm = sx, sy, 0.03, front, False, 1.0, 1.0, False, None
        ta = ARRIVE[k]
        if hook:
            s = 1.0 if k < FIRST else 0.0
        else:
            if k >= FIRST:                               # latecomers pop in on the spot
                out = 1 - kit.ramp(t, T_ANS - 0.3 + 0.008 * (k - FIRST), T_ANS + 0.1 + 0.008 * (k - FIRST))
                s = kit.pop(t, ta - 0.22, 0.3) * out     # ...and leave again for the answer: back to the 23
                sign_s = kit.pop(t, ta, 0.25)
            elif t < ta:
                w = walk(k, ta - t)
                if w is None:
                    s = 0.0
                else:
                    x, y, ang = w
                    moving = True
                sign_s = 0.0
            else:                                        # in place: turn round to the room, sign up
                ang = lerp_angle(0.0, front, kit.ramp(t, ta - 0.05, ta + 0.35))   # quarter turn to the room
                sign_s = kit.pop(t, ta + 0.12, 0.3)
        if s > 0 and not moving and k < FIRST:
            if k in (PA, PB):
                other = SPOTS[PB if k == PA else PA]
                side = 1.0 if other[0] > sx else -1.0
                ang += side * 0.95 * look                # turn to each other, faces still to the camera
                hop = abs(math.sin(math.pi * jump_t / 0.42)) * (1.0 if hook else math.exp(-max(jump_t, 0) * 0.9))
                z += 0.20 * shock * hop * (0.8 + 0.2 * (k == PB))
                z += 0.10 * cheer * abs(math.sin((t - T_ANS) * 6.5 + (k == PB) * 0.9))
                far_arm = ("armL" if side < 0 else "armR", max(shock, cheer))
                wide = shock > 0.5
            elif look > 0:                               # the others look over at the two
                da = math.atan2(pair_mid[1] - sy, pair_mid[0] - sx) - front
                da = (da + math.pi) % (2 * math.pi) - math.pi
                ang += 0.55 * max(-1.3, min(1.3, da)) * look * (1.0 if hook else kit.ramp(t, T_REV + 0.2 + 0.02 * k, T_REV + 0.7 + 0.02 * k) if t < T_TRAP else 1.0)
        if s > 0 and not moving:                         # nobody stands frozen
            ang += 0.05 * math.sin(t * 1.3 + k * 2.1)
        kit.pose_person(g, (x, y, z), (math.cos(ang), math.sin(ang)), moving, t, s)
        if far_arm:                                      # the arm away from the camera flies up (the face stays clear)
            arm = g["parts"][far_arm[0]]
            arm.location = (arm.location.x * (1 + 0.15 * far_arm[1]), 0, 0.47 + 0.31 * far_arm[1])
        if wide:
            for e in ("eyeL", "eyeR"):
                g["parts"][e].scale.z = 1.35
        top = V((x, y, z + SIGN_Z * size))
        show = sign_s * min(1.0, s) if s > 0 else 0.0
        glow = O["glows"].get(k)
        g_s = 0.0
        if glow is not None and lit:
            g_s = 1.0 if hook else kit.pop(t, T_REV, 0.3)
            g_s *= 1.0 + 0.05 * math.sin(t * 7.0 + k)
        plain = show * (0.0 if g_s >= 1.0 else 1.0)
        O["signs"][k].location = top
        O["signs"][k].scale = (plain,) * 3
        if glow is not None:
            glow.location = top + V((0, -0.02, 0))
            glow.scale = (g_s * 1.08,) * 3
        if k == YOU:
            you_pt = (x, y, z)

    # ---- the strings ----
    n_cmp = n_pairs = 0
    gone = 1 - kit.ramp(t, T_MORE, T_MORE + 0.55)
    to_teal = kit.ramp(t, T_PAIRS, T_PAIRS + 0.5)
    dim = kit.ramp(t, T_NONE, T_NONE + 0.4)
    hit = kit.ramp(t, T_ALL1 + 0.3, T_ALL1 + 0.7) * (0.75 + 0.25 * math.sin((t - T_ALL1) * 8.0))
    for m, s in enumerate(O["strips"]):
        t0 = STRIP_T[m]
        if hook or t < t0 or gone <= 0:
            s.scale = (0, 0, 0)
            continue
        if m < N_MINE:
            n_cmp += 1
        n_pairs += 1
        a, b = PAIRS[m]
        (xa, ya), (xb, yb) = SPOTS[a], SPOTS[b]
        g = kit.ease((t - t0) / (0.34 if m < N_MINE else 0.26))
        length = math.hypot(xb - xa, yb - ya) * g
        s.location = (xa + (xb - xa) * g / 2, ya + (yb - ya) * g / 2, s["z"])
        star = hit if (a, b) == (PA, PB) else 0.0
        s.scale = (length, gone * (1 + 1.6 * star), gone * (1 + star))
        if m < N_MINE:
            c = tuple(kit.lerp(p * (1 - 0.6 * dim), q, to_teal) for p, q in zip((1.0, 0.60, 0.12), (0.03, 0.50, 0.47)))
        else:
            c = (0.03, 0.50, 0.47)
        if star:
            c = tuple(kit.lerp(p, 1.0, 0.7 * star) for p in c)
        s.color = (*c, 1)

    # ---- small life: balloons sway, candles flicker ----
    for k, b in enumerate(O["balloons"]):
        b.rotation_euler = (0.05 * math.sin(t * 0.9 + k * 1.7), 0.07 * math.sin(t * 0.7 + k * 2.3), 0)
    for k, f in enumerate(O["flames"]):
        w = 1 + 0.18 * math.sin(t * 9.0 + k * 1.9)
        f.scale = (1, 1, w)

    # ---- camera: close on the two for the hook, the room while it fills, in for the reveal, wide for 70 ----
    pair = V((pair_mid[0], pair_mid[1], 0.95))
    if hook:
        tgt, lens, el = pair + V((0, 0, 0.2)), 225.0 + 8.0 * kit.ramp(t, 0.0, T_CUT), 33.0
    else:
        k_rev = kit.ramp(t, T_REV - 0.1, T_REV + 1.4) * (1 - kit.ramp(t, T_TRAP - 1.5, T_TRAP - 0.1))
        k_more = kit.ramp(t, T_MORE - 0.2, T_MORE + 2.6)
        k_ans = kit.ramp(t, T_ANS - 0.2, T_ANS + 1.9)
        tgt, lens = V((-0.25, 0.8, 0.6)), 90.0
        tgt, lens = tgt.lerp(pair, k_rev), kit.lerp(lens, 190.0, k_rev)
        tgt, lens = tgt.lerp(V((0, -0.5, 0.6)), k_more), kit.lerp(lens, 78.0, k_more)
        tgt, lens = tgt.lerp(pair, k_ans), kit.lerp(lens, 165.0, k_ans)
        el = kit.lerp(EL, 36.0, max(k_rev, k_ans))
    close = max(0.0, min(1.0, (lens - 90.0) / 100.0))
    kit.aim(M, tgt, az=AZ, el=el, dist=31.0, lens=lens,
            focus=tgt.lerp(V((pair_mid[0], pair_mid[1], 0.8)), close))
    M["_cam"].data.dof.aperture_fstop = kit.lerp(1.6, 0.5, close)

    n = count_at(t)
    ysz = O["guests"][YOU]["size"]
    return {"pts": {"you": (you_pt[0], you_pt[1], you_pt[2] + (SIGN_Z + 0.22) * ysz),
                    "you_feet": (you_pt[0], you_pt[1], you_pt[2]),
                    "mid": (pair_mid[0], pair_mid[1], 1.75), "cake": (0, 3.55, 1.8)},
            "n": n, "p": round(100 * chance(n), 4), "cmp": n_cmp, "pairs": n_pairs,
            "walking": int((not hook) and t < ARRIVE[YOU] and walk(YOU, ARRIVE[YOU] - t) is not None)}


if __name__ == "__main__":
    kit.run(build, pose, N)

"""CuboLab: "Já existiu um baralho igual ao seu?" (a clay dealer and 52 giant cards on the desk).

Facts shown: a 52-card deck can be put in order in 52! ways = 52 x 51 x 50 x ... x 1, about 8 x 10^67 (an 8 followed
by 67 zeros). Seconds since the Big Bang: about 4 x 10^17. Even if every person who ever lived had shuffled a deck
every second since the start of the universe, they would not get close to that many orders, so a well-shuffled deck
is almost certainly in an order no one has ever held. About 7 riffle shuffles mix a deck well.
Plain cards: ranks A-K and the four suits drawn as clay shapes (no brand, no casino).
Everything is a pure function of the frame: the deck orders, the 7 riffles (seeded Gilbert-Shannon-Reeds model)
and all timings are planned once at import.
    python tools/explainer/cartas.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
V = kit.Vector
bpy = kit.bpy

# ---- timing (keep in step with cartas_overlay.py) ----
T_GATH = 2.55                                   # the hook's card spring lands; the packet goes down on the table
SLOW = (4.4, 5.3, 6.2, 7.1)                     # the first four cards are dealt one by one
T_FAST0, T_FAST1 = 8.0, 17.2                    # ...then the other 48, faster and faster
T_CMP, T_SEC = 20.6, 22.4                       # seconds since the Big Bang
T_COL0, T_COL1 = 33.5, 34.9                     # the cards go back to the deck
T_CROWD, T_CROWD1, T_NEAR = 24.8, 27.0, 31.6    # everybody who ever lived joins in
T_BACK = 33.7                                   # back to the table
T_SHUF, RD = 35.5, 0.46                         # 7 riffles, RD seconds each
T_D2 = 39.0                                     # the new order is dealt out
T_ANS, T_CARD = 39.0, 41.0

# ---- layout (x across the screen, y away from the camera, z up) ----
CW, CH, CT = 0.62, 0.88, 0.010                  # card width, length, thickness
STEP = 0.0135                                   # card spacing in a stack
YOU_Y, YS = 3.85, 1.9                           # VOCÊ stands behind the dealing table
TY, TZ = 2.95, 0.62                             # dealing table centre (y) and top (z)
DECK = V((0.0, TY, TZ))
COLS, SX, SY = 8, 0.74, 1.0                     # the 52 slots: 6 rows of 8 and a row of 4
GY0 = 1.75
MAT_Z = 0.07
CARD_Z = MAT_Z + 0.006
HAND_Z, HAND_X, HAND_Y = 1.18, 0.66, YOU_Y - 0.50
SPRING_PEAK, SPRING_OUT = 3.5, 1.6
PILE_X = 0.40

RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SUITS = ("spade", "heart", "diamond", "club")
CARDS = [(r, s) for s in SUITS for r in RANKS]  # card id c -> (rank, suit)


def slot_xy(k):
    r, c = divmod(k, COLS)
    n = COLS if r < 6 else 4
    return ((c - (n - 1) / 2) * SX, GY0 - r * SY)


SLOT_JIT = [random.Random(100 + k).uniform(-0.05, 0.05) for k in range(52)]
STACK_JIT = [random.Random(300 + k).uniform(-0.035, 0.035) for k in range(52)]

# ---- the deck orders ----
STACK0 = list(range(52))
random.Random(36).shuffle(STACK0)               # bottom -> top; the hook's spring order
IDX0 = {c: s for s, c in enumerate(STACK0)}


def deal1_time(k):
    """(start, duration) of the k-th card dealt in the first deal."""
    if k < 4:
        return SLOW[k], 0.55
    u = (k - 4) / 47
    return T_FAST0 + (T_FAST1 - T_FAST0) * u ** 0.72, kit.lerp(0.45, 0.30, u)


DEAL1 = [deal1_time(k) for k in range(52)]
SLOT1 = {STACK0[51 - k]: k for k in range(52)}  # the top card goes to slot 0
T_FULL = max(s + d for s, d in DEAL1)
STACK1 = [STACK0[51 - j] for j in range(52)]    # picked up slot by slot: slot 0 goes to the bottom


def col_time(j):
    return T_COL0 + (T_COL1 - T_COL0 - 0.4) * j / 51, 0.4


def riffle(order, rng):
    """One Gilbert-Shannon-Reeds riffle. Returns (new order, cut, {card: (half, pile index, new index)})."""
    cut = sum(rng.random() < 0.5 for _ in range(52))
    L, R = order[:cut], order[cut:]
    i = j = 0
    out, info = [], {}
    while i < len(L) or j < len(R):
        a, b = len(L) - i, len(R) - j
        if rng.random() < a / (a + b):
            info[L[i]] = (-1, i, len(out))
            out.append(L[i])
            i += 1
        else:
            info[R[j]] = (1, j, len(out))
            out.append(R[j])
            j += 1
    return out, cut, info


ORDERS, RIFFLES = [STACK1], []
_rr = random.Random(7)
for _ in range(7):
    o, cut, info = riffle(ORDERS[-1], _rr)
    ORDERS.append(o)
    RIFFLES.append((cut, info))
STACK2 = ORDERS[-1]
SLOT2 = {STACK2[51 - k]: k for k in range(52)}
RT = [T_SHUF + r * RD for r in range(7)]


def drop_start(r, j):
    return RT[r] + RD * (0.30 + 0.52 * j / 51)


DROP_D = 0.07
# per riffle and half: the drop times of that half's cards, in pile order (bottom first)
HALF_DROPS = []
for _r, (_cut, _info) in enumerate(RIFFLES):
    hd = {-1: [], 1: []}
    for c, (h, pi, j) in sorted(_info.items(), key=lambda kv: kv[1][1]):
        hd[h].append(drop_start(_r, j))
    HALF_DROPS.append(hd)


def deal2_time(k):
    return T_D2 + k * 0.028, 0.32


# ---- the crowd (everybody who ever lived, in clay) ----
def _crowd():
    rng = random.Random(77)
    pts = [(sx * 4.2, y) for sx in (-1, 1) for y in (2.9, 1.6, 0.3, -1.0, -2.3, -3.6, -4.9, -6.2)]
    pts += [(x, -5.7) for x in (-2.6, -1.3, 0.0, 1.3, 2.6)]
    pts += [(x, -7.0) for x in (-1.95, -0.65, 0.65, 1.95)]
    return [(x + rng.uniform(-0.22, 0.22), y + rng.uniform(-0.2, 0.2)) for x, y in pts]


CROWD = _crowd()
CROWD_S = 1.5


# ---- geometry helpers ----
def poly_mesh(name, pts, th):
    """A flat extruded polygon (pts in the XY plane, any winding), th thick, bottom at z=0."""
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]
    n = len(pts)
    vs = [(x, y, 0.0) for x, y in pts] + [(x, y, th) for x, y in pts]
    faces = [tuple(range(n, 2 * n)), tuple(reversed(range(n)))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], faces)
    me.update()
    return me


def heart_pts(s, flip=False, dy=0.0):
    out = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        out.append((x * s / 32, (-y if flip else y) * s / 32 + dy))
    return out


def circle_pts(cx, cy, r, n=28):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def suit_meshes():
    """Shared meshes per suit: a list of meshes that together make the pip (about 0.3 across)."""
    th = 0.003
    stem = [(-0.075, -0.15), (0.075, -0.15), (0.0, -0.02)]
    return {
        "heart": [poly_mesh("heart", [(x, y + 0.01) for x, y in heart_pts(0.30)], th)],
        "diamond": [poly_mesh("diamond", [(0, 0.16), (0.115, 0), (0, -0.16), (-0.115, 0)], th)],
        "spade": [poly_mesh("spade", heart_pts(0.28, flip=True, dy=0.035), th), poly_mesh("spadeStem", stem, th)],
        "club": [poly_mesh("clubA", circle_pts(0, 0.075, 0.068), th), poly_mesh("clubB", circle_pts(-0.075, -0.03, 0.068), th),
                 poly_mesh("clubC", circle_pts(0.075, -0.03, 0.068), th), poly_mesh("clubD", circle_pts(0, 0.0, 0.04, 16), th),
                 poly_mesh("clubStem", stem, th)],
    }


def make_card(M, rank, suit, meshes, small=False):
    """A card lying face up at the origin: cream clay body, teal back plate, the pip and two ranks."""
    s = 0.55 if small else 1.0
    body = box("card", (0, 0, 0), (CW * s, CH * s, CT), M["white"], 0.0045)
    back = box("back", (0, 0, -0.0062), (CW * s - 0.04 * s, CH * s - 0.04 * s, 0.003), M["accent"], 0.0)
    back.parent = body
    if small:
        return body
    ink = M["cardRed"] if suit in ("heart", "diamond") else M["eye"]
    for me in meshes[suit]:
        o = bpy.data.objects.new("pip", me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(ink) if not o.data.materials else None
        o.parent = body
        o.location = (0, -0.01, 0.0048)
        o.scale = (1.05, 1.05, 1)
    for x, y, r in ((-0.205, 0.32, 0.0), (0.205, -0.32, math.pi)):
        tx = kit.text(rank, (x, y, 0.0048), 0.17 if rank != "10" else 0.15, ink, rot=(0, 0, r), extrude=0.0015)
        tx.parent = body
    return body


def build():
    rng = random.Random(36)
    sc, M = kit.start("B")
    M["cardRed"] = mat("cardRed", (0.72, 0.14, 0.10))
    box("backdrop", (0, 14.0, 9), (80, 0.4, 32), mat("backdrop", (0.25, 0.37, 0.38)), 0.0)

    # ---- the base, the play mat and the dealing table ----
    X0, X1, Y0, Y1 = -6.2, 6.2, -9.6, 6.8
    W, D, yc = X1 - X0, Y1 - Y0, (Y0 + Y1) / 2
    box("base", (0, yc, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, yc, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    nx, ny = 6, 8
    tw, td = W / nx, D / ny
    for i in range(nx):
        for j in range(ny):
            box("tile", (X0 + tw * (i + 0.5), Y0 + td * (j + 0.5), 0.0), (tw - 0.035, td - 0.035, 0.06),
                M["floor"][(i + j) % 2], 0.02)
    gy_mid = GY0 - 3.0
    box("matRim", (0, gy_mid, 0.045), (6.9, 7.9, 0.03), M["trim"], 0.015)
    box("mat", (0, gy_mid, 0.05), (6.6, 7.6, 0.04), mat("playmat", (0.52, 0.27, 0.20)), 0.015)
    box("table", (0, TY, TZ / 2 - 0.05), (2.0, 1.05, TZ - 0.1), M["shelf"], 0.06)
    box("tableTop", (0, TY, TZ - 0.05), (2.2, 1.2, 0.10), mat("tabletop", (0.66, 0.46, 0.30)), 0.04)

    # ---- the 52 cards ----
    meshes = suit_meshes()
    cards = [make_card(M, r, s, meshes) for r, s in CARDS]
    # the glowing frame that marks the new order at the end
    frame = []
    for sx, sy, ln, vert in ((0, 1, 6.2, False), (0, -1, 6.2, False), (-1, 0, 7.2, True), (1, 0, 7.2, True)):
        b = box("glowFrame", (sx * 3.1, gy_mid + sy * 3.6, MAT_Z + 0.02),
                (0.09, ln, 0.04) if vert else (ln, 0.09, 0.04), M["accent_glow"], 0.02)
        b.scale = (0, 0, 0)
        frame.append(b)

    # ---- VOCÊ ----
    you = kit.person(M, rng, you=True)
    you["size"] = YS

    # ---- the crowd, each with a little card spring ----
    crowd = []
    for k, (x, y) in enumerate(CROWD):
        p = kit.person(M, rng, marker=False)
        p["size"] = CROWD_S * p["size"]
        p["spring"] = [make_card(M, "", "", meshes, small=True) for _ in range(5)]
        p["phase"] = random.Random(500 + k).uniform(0, 1)
        crowd.append(p)

    # ---- light ----
    key = M["_key"]
    key.location = (-8, -11, 14)
    key.data.energy, key.data.size = 2400, 8.0
    key.rotation_euler = (V((0, -0.5, 0.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 600, (1.0, 0.9, 0.8), 6.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    fill.location = (7, -12, 6)
    fill.rotation_euler = (V((0, 0, 0.6)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("faceLamp", "AREA")                    # so VOCÊ's face reads in the close shots
    d.energy, d.color, d.size = 90, (1.0, 0.88, 0.72), 2.0
    o = bpy.data.objects.new("faceLamp", d)
    sc.collection.objects.link(o)
    o.location = (0.8, YOU_Y - 3.0, 2.6)
    o.rotation_euler = (V((0, YOU_Y, 1.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, cards=cards, frame=frame, you=you, crowd=crowd)


# ---- where things are ----
def stack_pose(s, c):
    return V((DECK.x, DECK.y, TZ + 0.006 + s * STEP)), (math.pi, 0.0, STACK_JIT[c])


def slot_pose(k):
    x, y = slot_xy(k)
    return V((x, y, CARD_Z)), (0.0, 0.0, SLOT_JIT[k])


def flight(p0, r0, p1, r1, u, h):
    e = kit.smooth(u)
    p = p0.lerp(p1, e)
    p.z += h * 4 * u * (1 - u)
    return p, tuple(kit.lerp(a, b, e) for a, b in zip(r0, r1))


def spring_xz(u):
    """The hook's card spring: an arc from the left hand to the right hand. Returns (x, z, card tilt)."""
    def at(v):
        a = math.pi * v
        return -(HAND_X + SPRING_OUT * math.sin(a)) * math.cos(a), HAND_Z + (SPRING_PEAK - HAND_Z) * math.sin(a)
    x, z = at(u)
    (xa, za), (xb, zb) = at(u - 0.002), at(u + 0.002)
    return x, z, math.atan2(-(zb - za), xb - xa)       # the card's long side across the path: a fan


def hook_pose(c, t):
    """The spring: STACK0 order, card q leaves the left hand at T_Q and lands in the right hand 0.6 s later."""
    q = IDX0[c]
    fd = 0.6
    tq = -0.75 + q * (T_GATH - fd + 0.75) / 51
    a0, a1 = spring_xz(0.0)[2], spring_xz(1.0)[2]
    if t < tq:                                   # still in the left packet (front card leaves first)
        return V((-HAND_X, HAND_Y + 0.25 - 0.012 * (52 - q), HAND_Z)), (math.pi / 2, a0, 0.0)
    if t < tq + fd:
        x, z, a = spring_xz((t - tq) / fd)
        return V((x, HAND_Y - 0.08 * math.sin(math.pi * (t - tq) / fd), z)), (math.pi / 2, a, 0.0)
    return V((HAND_X, HAND_Y + 0.25 - 0.012 * q, HAND_Z)), (math.pi / 2, a1, 0.0)


def card_pose(c, t):
    """Position and rotation of card c at time t."""
    if t < T_GATH + 0.7:
        p0, r0 = hook_pose(c, min(t, T_GATH))
        if t <= T_GATH:
            return p0, r0
        q = IDX0[c]
        u = kit.ramp(t, T_GATH + 0.004 * q, T_GATH + 0.5 + 0.004 * q)
        p1, r1 = stack_pose(q, c)
        return flight(p0, r0, p1, r1, u, 0.25)
    if t < T_COL0:                               # the first deal
        k = SLOT1[c]
        t0, d = DEAL1[k]
        if t < t0:
            return stack_pose(IDX0[c], c)
        u = min(1.0, (t - t0) / d)
        p0, r0 = stack_pose(IDX0[c], c)
        p1, r1 = slot_pose(k)
        return flight(p0, r0, p1, (r1[0] + 2 * math.pi, r1[1], r1[2]), u, 0.9 + 0.12 * (GY0 - p1.y))
    if t < RT[0]:                                # picked up again
        j = SLOT1[c]
        t0, d = col_time(j)
        p0, r0 = slot_pose(j)
        if t < t0:
            return p0, r0
        u = min(1.0, (t - t0) / d)
        p1, r1 = stack_pose(j, c)
        return flight(p0, r0, p1, r1, u, 0.7)
    if t < T_D2:                                 # the 7 riffles
        r = max(k for k in range(7) if t >= RT[k])
        cut, info = RIFFLES[r]
        h, pi, j = info[c]
        i = ORDERS[r].index(c)
        tr = t - RT[r]
        p_old, rot = stack_pose(i, c)
        ds = drop_start(r, j)
        dropped = sum(1 for x in HALF_DROPS[r][h] if x + DROP_D <= t)
        pile = V((DECK.x + h * PILE_X, DECK.y, TZ + 0.006 + (pi - min(dropped, pi)) * STEP))
        bend = (math.pi, -h * 0.13, STACK_JIT[c])
        if tr < RD * 0.25:
            u = kit.smooth(tr / (RD * 0.25))
            return p_old.lerp(pile, u) + V((0, 0, 0.05 * math.sin(math.pi * u))), tuple(
                kit.lerp(a, b, u) for a, b in zip(rot, bend))
        if t < ds:
            return pile, bend
        p_new, r_new = stack_pose(j, c)
        u = min(1.0, (t - ds) / DROP_D)
        return pile.lerp(p_new, kit.smooth(u)), tuple(kit.lerp(a, b, kit.smooth(u)) for a, b in zip(bend, r_new))
    k = SLOT2[c]                                 # the new order, dealt out
    t0, d = deal2_time(k)
    p0, r0 = stack_pose(51 - k, c)
    if t < t0:
        return p0, r0
    u = min(1.0, (t - t0) / d)
    p1, r1 = slot_pose(k)
    return flight(p0, r0, p1, (r1[0] + 2 * math.pi, r1[1], r1[2]), u, 0.8)


def arms(r, kL, kR, out=0.0):
    for a, sx, k in (("armL", -1, kL), ("armR", 1, kR)):
        r["parts"][a].location = (sx * (kit.lerp(0.235, 0.27, k) + 0.08 * out), 0, kit.lerp(0.47, 0.78, k))


def hide(o):
    o.scale = (0, 0, 0)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    for c, o in enumerate(O["cards"]):
        p, r = card_pose(c, t)
        o.location, o.rotation_euler = p, r

    # ---- VOCÊ ----
    you = O["you"]
    head = V((0.0, -1.0, 0))
    kL = kR = 0.0
    out = 0.0
    z = 0.03
    tilt = (0.0, 0.0)
    if t < T_GATH + 0.4:                         # the spring: both arms out and up
        kL = kR = 0.55 * (1 - kit.ramp(t, T_GATH, T_GATH + 0.4))
        out = 1.0 - kit.ramp(t, T_GATH, T_GATH + 0.4)
    elif t < T_COL0:                             # dealing: the right arm throws, the head follows the card
        cur = max([k for k in range(52) if DEAL1[k][0] <= t] or [-1])
        if cur >= 0 and t < T_FULL + 0.3:
            x, y = slot_xy(cur)
            look = kit.ramp(t, DEAL1[cur][0], DEAL1[cur][0] + 0.25)
            dv = V((x, y - YOU_Y, 0)).normalized()
            head = V((0, -1, 0)).lerp(dv, 0.6 * look)
            kR = 0.25 + 0.35 * math.sin(math.pi * min(1.0, (t - DEAL1[cur][0]) / 0.4)) if cur < 4 else 0.45 + 0.1 * math.sin(t * 14)
        kR *= 1 - kit.ramp(t, T_FULL, T_FULL + 0.5)
        kR = max(kR, 0.0)
    elif t < T_BACK:                             # watching the crowd
        kL = kR = 0.6 * kit.ramp(t, T_COL0, T_COL0 + 0.3) * (1 - kit.ramp(t, T_COL1, T_COL1 + 0.3))
        head = V((math.sin(t * 0.9) * 0.5, -1, 0))
    elif t < T_D2 + 1.6:                         # riffling
        kL = kR = 0.3 * kit.ramp(t, T_SHUF - 0.6, T_SHUF - 0.2) * (1 - kit.ramp(t, T_D2 - 0.2, T_D2 + 0.2))
        tilt = (0.10 * kit.ramp(t, T_SHUF - 0.6, T_SHUF - 0.2) * (1 - kit.ramp(t, T_D2, T_D2 + 0.4)), 0.0)
        if t >= T_D2:
            kR = max(kR, 0.45 + 0.1 * math.sin(t * 14)) * (1 - kit.ramp(t, T_D2 + 1.3, T_D2 + 1.6))
    if t >= T_D2 + 1.6:                          # cheer
        e = t - (T_D2 + 1.6)
        kL = kR = kit.ramp(t, T_D2 + 1.6, T_D2 + 1.9)
        z += 0.22 * abs(math.sin(e * 6.0)) * (1 - kit.ramp(t, T_D2 + 3.2, T_D2 + 4.0))
    kit.pose_person(you, (0.0, YOU_Y, z), (head.x, head.y), False, t, 1.0, tilt=tilt)
    arms(you, kL, kR, out)
    a = you["parts"]["arrow"]                    # the marker waits until the spring is down
    m = kit.ramp(t, T_GATH + 0.3, T_GATH + 0.8)
    a.scale = (m, m, m)

    # ---- the crowd: in for the "everybody" beat, out again before the camera comes back ----
    for k, p in enumerate(O["crowd"]):
        x, y = CROWD[k]
        s = kit.pop(t, T_CROWD + 0.07 * k, 0.35) * (1 - kit.ramp(t, T_BACK - 0.2 + 0.01 * k, T_BACK + 0.25 + 0.01 * k))
        if s <= 0.001:
            hide(p["root"])
            for o in p["spring"]:
                hide(o)
            continue
        hd = (-x * 0.12, -1.0)
        kit.pose_person(p, (x, y, 0.03 + 0.03 * abs(math.sin(t * 3.0 + k))), hd, False, t, s)
        arms(p, 0.55, 0.55, 1.0)
        sz = p["size"] * s
        ang = math.atan2(hd[1], hd[0]) + math.pi / 2
        ca, sa = math.cos(ang), math.sin(ang)
        for m, o in enumerate(p["spring"]):
            u = (t * 1.6 + p["phase"] + m / 5) % 1.0
            lx = kit.lerp(-0.40, 0.40, u)
            lz = 0.95 + 4 * 0.85 * u * (1 - u)
            ly = -0.30
            tz = 4 * 0.85 * (1 - 2 * u)
            a = math.atan2(-tz, 0.8)
            ks = kit.smooth(u / 0.14) * kit.smooth((1 - u) / 0.14) * s
            o.location = (x + sz * (lx * ca - ly * sa), y + sz * (lx * sa + ly * ca), sz * lz)
            o.rotation_euler = (math.pi / 2, a, ang)
            o.scale = (ks, ks, ks)

    # ---- the glowing frame round the new order ----
    g = kit.pop(t, T_D2 + 1.5, 0.4) * (1 + 0.04 * math.sin(t * 6.0))
    for b in O["frame"]:
        b.scale = (g, g, g)

    # ---- camera: one move at a time, chained ----
    hook = (V((0.0, YOU_Y - 0.4, 2.0)), 14.0, 7.2)
    grid = (V((0.0, -0.1, 0.4)), 52.0, 15.5)
    wide = (V((0.0, -1.1, 0.3)), 54.0, 18.5)
    push = (V((0.0, -0.6, 0.4)), 53.0, 16.8)                     # a slow push while the crowd shuffles
    near = (V((0.0, TY - 0.1, 1.55)), 30.0, 6.4)
    tgt, el, fh = hook
    for (pt, pe, pf), k in ((grid, kit.ramp(t, 2.9, 4.3)), (wide, kit.ramp(t, T_CROWD - 0.2, T_CROWD + 2.4)),
                            (push, kit.ramp(t, T_CROWD + 2.4, T_BACK)),
                            (near, kit.ramp(t, T_BACK, T_BACK + 1.8)), (grid, kit.ramp(t, T_D2 - 0.2, T_D2 + 1.4))):
        tgt, el, fh = tgt.lerp(pt, k), kit.lerp(el, pe, k), kit.lerp(fh, pf, k)
    kit.aim(M, tgt, az=-90, el=el, dist=40.0, lens=36.0 * 40.0 / fh, focus=tgt)
    M["_cam"].data.dof.aperture_fstop = kit.lerp(1.2, 2.6, min(1.0, max(0.0, (fh - 6.0) / 7.0)))

    n1 = sum(1 for s, d in DEAL1 if t >= s + d) if t < T_COL0 else 52
    rif = sum(1 for r in range(7) if t >= RT[r] + RD * 0.85) if t >= T_SHUF else 0
    yl = you["root"].location
    pts = {"you": (yl.x, yl.y, yl.z + 3.25), "deck": (DECK.x, DECK.y - 0.6, TZ),
           "deckTop": (DECK.x, DECK.y, TZ + 1.0)}
    for k in range(4):
        x, y = slot_xy(k)
        pts[f"slot{k}"] = (x, y, CARD_Z)
    return {"pts": pts, "n": n1, "riffles": rif}


print(f"[cartas] first deal lands at {T_FULL:.2f} s; riffle cuts: {[c for c, _ in RIFFLES]}")

if __name__ == "__main__":
    kit.run(build, pose, N)

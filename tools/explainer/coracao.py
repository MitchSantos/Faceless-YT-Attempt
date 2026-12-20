"""CuboLab: "Quanto sangue seu coração bombeia?" (a clay heart pump filling bigger and bigger containers).

Facts shown (a resting adult, all "cerca de"): about 70 beats a minute and about 70 mL a beat, so about 5 litres
a minute, which is about all the blood in an adult body (it goes round once a minute). In a day: about 100,000
beats and about 7,000 litres. In an 80-year life: about 3 billion beats and about 200 million litres, enough to
fill about 80 Olympic pools (2.5 million litres each). The counters follow one chain all the way:
beats = 70 a minute, litres = beats x 0.07. The containers are cutaway toys, not to scale with each other.
The whole timeline is a pure function of the frame: BEATS(t) gives the beat count, the belt, the fills and the
falling beads are all derived from it (the beads are planned once at import, deterministically).
    python tools/explainer/coracao.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
RATE = 70 / 60.0                          # beats a second
ML = 0.07                                 # litres a beat
B_MIN, B_HOUR, B_DAY = 70, 4200, 100800
B_LIFE = B_DAY * 365.25 * 80              # 2,945,376,000 beats (206 million litres, about 82 pools)
N_POOL = 80

# ---- timing (keep in step with coracao_overlay.py) ----
T_CUT = 2.4                               # the hook (a day's truck) cuts to the start of the count
PHASE0 = 2.24                             # beat 1 is at PHASE0 + 1 / RATE = 3.10 s
ACC = [(8.5, 11.9, B_MIN), (18.0, 21.0, B_HOUR), (25.5, 28.7, B_DAY), (33.4, 36.9, B_LIFE)]   # time-lapses
SW_AFTER = (16.0, 23.4, 31.1)             # the belt brings the next container after the first beat past these
SW_DUR = (1.15, 1.3, 1.5)
T_CARD = 40.6
FAST0, FAST1 = 3.0, 6.0                   # beats a second: where single beats blur into a stream

# ---- layout (x across the screen, z up, the camera looks along +y) ----
SPX, BY, SPZ = 1.3, -0.5, 2.5             # the spout; BY is the cut plane of the containers
BELT = 0.27                               # top of the belt
PZ = 2.75                                 # top of the platform
HX, HY, HS = 0.0, 0.85, 0.72              # the heart (its tip sits at HBASE)
HBASE = PZ + 0.22
PIPE_Z = HBASE + 1.52 * HS
YOU_X, YOU_Y, YOU_S = -1.55, 0.75, 1.15
CUP_P, N_CUP = 0.85, 6
# belt stations (distance along the belt from the first cup), half-width of the opening, inside bottom, inside height
S_CUP = [k * CUP_P for k in range(N_CUP)]
S_BUCK = S_CUP[-1] + 1.15
S_TUB = S_BUCK + 0.6 + 0.2 + 1.25
S_TRUCK = S_TUB + 1.25 + 0.15 + 1.1 + 1.4
S_POOL = S_TRUCK + 1.4 + 0.1 + 2.4
POOL_STOP = S_POOL + (SPX - 0.42)         # the pool board stops in the middle of the frame, not under the spout
CUP = dict(w=0.62, d=0.36, h=0.58, wall=0.07, z0=0.05)
BUCK = dict(w=1.05, d=0.55, h=1.05, wall=0.08, z0=0.0)
TUB = dict(w=2.5, d=0.75, h=1.1, wall=0.11, z0=0.15)
TANK = dict(w=2.8, d=0.8, h=1.5, wall=0.10, z0=0.58)
for _v in (CUP, BUCK, TUB, TANK):
    _v["zin"] = BELT + _v["z0"] + _v["wall"]
    _v["hin"] = _v["h"] - _v["wall"]
    _v["half"] = _v["w"] / 2 - _v["wall"] - 0.03
TROUGH_TOP, TROUGH_HALF = 2.28, 2.3
BOARD_L, TILT = 2.0, math.radians(20)
P_COLS, P_ROWS, P_DX, P_DZ, P_W, P_H = 10, 8, 0.465, 0.245, 0.34, 0.15


def _sstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def beats(t):
    """Beats since the start of the count: real time (70 a minute) between the time-lapses."""
    b, tp = 0.0, PHASE0
    for t0, t1, target in ACC:
        if t <= t0:
            return b + (t - tp) * RATE
        b0 = b + (t0 - tp) * RATE
        if t < t1:
            return b0 + RATE * (t - t0) + (target - b0 - RATE * (t1 - t0)) * _sstep((t - t0) / (t1 - t0))
        b, tp = float(target), t1
    return b + (t - tp) * RATE


def hook_beats(t):
    """The hook: the last minutes of a day, racing."""
    return B_DAY - 2400 * (1 - t / 2.0)


def slope(t):
    return (beats(t + 0.01) - beats(t - 0.01)) / 0.02


def fast(t):
    """0 = single beats, 1 = time-lapse."""
    return 1.0 if t < T_CUT else kit.ramp(slope(t), FAST0, FAST1)


def _beat_times():
    out, t, dt, last = [0.0], T_CUT, 1 / 960.0, int(beats(T_CUT))
    while t < END + 2:
        b = int(beats(t))
        if b > last:
            if b == last + 1 and slope(t) < FAST1:
                out.append(t)
            last = b
        t += dt
    return out


TB = _beat_times()                        # TB[k] = time of beat k while beats are single (k from 1)


def _moves():
    """(start, duration, from, to) for every move of the belt."""
    mv, x = [], 0.0
    for k in range(1, N_CUP + 1):
        to = S_CUP[k] if k < N_CUP else S_BUCK
        mv.append((TB[k] + 0.50, 0.42, x, to))
        x = to
    for after, dur, to in zip(SW_AFTER, SW_DUR, (S_TUB, S_TRUCK, POOL_STOP)):
        t0 = next(tb for tb in TB[1:] if tb >= after) + 0.50
        mv.append((t0, dur, x, to))
        x = to
    return mv


MOVES = _moves()


def belt_x(t):
    x = 0.0
    for t0, dur, a, b in MOVES:
        if t < t0:
            return x
        u = min((t - t0) / dur, 1.0)
        x = a + (b - a) * kit.smooth(u ** 0.75)
    return x


def clamp(x):
    return min(max(x, 0.0), 1.0)


def cup_fill(k, t):
    return 0.92 * kit.ramp(t, TB[k + 1] + 0.42, TB[k + 1] + 0.62)


def fills(t):
    """Fill fraction of the bucket, the tub and the truck, and the number of pools filled."""
    if t < T_CUT:
        return 0.0, 0.0, 0.9 - 0.09 * clamp(1 - t / 2.0), 0.0
    b = beats(t)
    return (0.9 * clamp((b - 6) / (B_MIN - 6)), 0.9 * clamp((b - B_MIN) / (B_HOUR - B_MIN)),
            0.9 * clamp((b - B_HOUR) / (B_DAY - B_HOUR)), N_POOL * clamp((b - B_DAY) / (B_LIFE - B_DAY)))


def surf(t):
    """Height of whatever is under the spout (the fill of an open container, or the belt), and its name."""
    fb, ft, fk, _ = fills(t)
    if t < T_CUT:
        return TANK["zin"] + TANK["hin"] * fk, "truck"
    x = belt_x(t)
    for k in range(N_CUP):
        if abs(S_CUP[k] - x) < CUP["half"]:
            return CUP["zin"] + CUP["hin"] * cup_fill(k, t), "cup"
    for s, v, f, nm in ((S_BUCK, BUCK, fb, "bucket"), (S_TUB, TUB, ft, "tub"), (S_TRUCK, TANK, fk, "truck")):
        if abs(s - x) < v["half"]:
            return v["zin"] + v["hin"] * f, nm
    if abs(S_POOL - x) < TROUGH_HALF:
        return TROUGH_TOP, "pool"
    return BELT, None


def bead_z(tau):
    return SPZ - 0.05 - (3.5 * tau + 6.0 * tau * tau)


def _events():
    """Every clay bead: (leaves the spout, lands after, x offset, radius, hook?). Three per single beat, a
    stream during the time-lapses."""
    rng = random.Random(5)
    ev = []
    t = -0.8
    while t < T_CUT - 0.02:
        ev.append([t, 0.0, rng.uniform(-0.05, 0.05), rng.uniform(0.07, 0.10), True])
        t += 0.022 + 0.016 * rng.random()
    for tb in TB[1:]:
        for j, r in enumerate((0.10, 0.085, 0.072)):
            ev.append([tb + 0.09 + 0.025 * j, 0.0, (j - 1) * 0.035, r, False])
    t = T_CUT
    while t < END:
        if slope(t) >= FAST1 * 0.8:
            ev.append([t, 0.0, rng.uniform(-0.05, 0.05), rng.uniform(0.07, 0.10), False])
            t += 0.022 + 0.016 * rng.random()
        else:
            t += 0.02
    ev.sort(key=lambda e: e[0])
    for e in ev:
        tau = 0.0
        while tau < 1.0 and bead_z(tau) > surf(e[0] + tau)[0]:
            tau += 1 / 240.0
        e[1] = tau
    return ev


EVENTS = _events()
N_BEAD = 28


# ---- helpers ----
def heart_mesh(name, m, seg=56):
    """A plump heart (Taubin's surface), tip at the origin, about 2.3 wide and 2.2 tall."""
    o = kit.ball(name, (0, 0, 0), 1.0, m, seg)

    def f(p):
        a = p.x * p.x + 2.25 * p.y * p.y + p.z * p.z - 1
        return a ** 3 - p.x * p.x * p.z ** 3 - 0.1125 * p.y * p.y * p.z ** 3
    for v in o.data.vertices:
        d = v.co.normalized()
        lo, hi = 0.02, 2.5
        for _ in range(40):
            mid = (lo + hi) / 2
            if f(d * mid) < 0:
                lo = mid
            else:
                hi = mid
        v.co = d * lo + V((0, 0, 1.0))
    o.data.update()
    return o


def heart_front(x, z):
    """y of the heart's front surface at (x, z) (z measured from the tip)."""
    lo, hi = 0.0, 1.5
    for _ in range(40):
        y = (lo + hi) / 2
        a = x * x + 2.25 * y * y + (z - 1) ** 2 - 1
        if a ** 3 - x * x * (z - 1) ** 3 - 0.1125 * y * y * (z - 1) ** 3 < 0:
            lo = y
        else:
            hi = y
    return -lo


def vessel(v, m, fill_m):
    """A cutaway container: bottom, two sides and a back; the cut plane is y = 0. Returns (parts, fill)."""
    w, d, h, wall, z0 = v["w"], v["d"], v["h"], v["wall"], v["z0"]
    parts = [box("vBottom", (0, d / 2, z0 + wall / 2), (w, d, wall), m, 0.03),
             box("vBack", (0, d - wall / 2, z0 + h / 2), (w, wall, h), m, 0.03)]
    for sx in (-1, 1):
        parts.append(box("vSide", (sx * (w / 2 - wall / 2), d / 2, z0 + h / 2), (wall, d, h), m, 0.03))
    fill = box("vFill", (0, 0, 0), (w - 2 * wall - 0.012, d - wall - 0.012, v["hin"]), fill_m, 0.02)
    parts.append(fill)
    return parts, fill


def set_level(fill, v, k):
    if k <= 0.004:
        fill.scale = (0, 0, 0)
        return
    fill.location = (0, (v["d"] - v["wall"]) / 2, v["z0"] + v["wall"] + v["hin"] * k / 2)
    fill.scale = (1, 1, k)


def torus(name, loc, R, r, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=12,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def build():
    rng = random.Random(12)
    sc, M = kit.start("B")
    red = M["red"]
    heart_m = mat("heart", (0.82, 0.13, 0.10), emit=(0.82, 0.10, 0.07), strength=0.12)
    steel = mat("steel", (0.60, 0.62, 0.60))
    blue = mat("bucket", (0.36, 0.48, 0.66))
    mustard = mat("mustard", (0.85, 0.62, 0.18))
    pale = mat("poolFloor", (0.30, 0.62, 0.74))
    deck = mat("poolDeck", (0.80, 0.70, 0.54))

    # the model's base, the far wall, the belt
    box("base", (0.4, 0.6, -0.36), (16.3, 5.3, 0.5), M["baseA"], 0.08)
    box("rim", (0.4, 0.6, -0.07), (16.12, 5.12, 0.12), M["baseB"], 0.04)
    box("top", (0.4, 0.6, 0.0), (16.0, 5.0, 0.06), M["floor"][0], 0.02)
    box("backwall", (0, 6.2, 10), (70, 0.4, 30), mat("backwall", (0.25, 0.37, 0.38)), 0.0)
    box("belt", (0.4, BY + 0.3, 0.14), (22, 1.7, 0.22), M["dark"], 0.04)
    for sy in (-0.89, 0.89):
        box("beltRail", (0.4, BY + 0.3 + sy, 0.16), (22, 0.10, 0.30), M["trim"], 0.03)
    slats = [box("slat", (0, BY + 0.3, BELT - 0.012), (0.07, 1.62, 0.03), M["shelf"], 0.01) for _ in range(26)]

    # the tower: platform, legs, the heart on its cradle, the pipe and the spout
    px0, px1 = -2.75, 2.0
    box("plat", ((px0 + px1) / 2, 1.15, PZ - 0.15), (px1 - px0, 1.8, 0.3), M["baseB"], 0.06)
    for x in (px0 + 0.3, px1 - 0.3):
        for y in (0.55, 1.75):
            box("tleg", (x, y, (PZ - 0.3) / 2), (0.32, 0.32, PZ - 0.3), M["baseA"], 0.06)
        box("tbar", (x, 1.15, 1.5), (0.18, 1.0, 0.18), M["shelf"], 0.04)
    box("tbarB", ((px0 + px1) / 2, 1.75, 1.5), (px1 - px0 - 0.6, 0.18, 0.18), M["shelf"], 0.04)
    box("cradle", (HX, HY, PZ + 0.16), (0.9, 0.8, 0.32), M["trim"], 0.07)
    box("cradleTop", (HX, HY, PZ + 0.34), (0.62, 0.62, 0.10), M["shelf"], 0.04)
    hm = heart_mesh("heart", heart_m)
    eyes = []
    for sx in (-1, 1):
        ex, ez = sx * 0.30, 1.22
        eyes.append(box("heartEye", (ex, heart_front(ex, ez) + 0.012, ez), (0.15, 0.06, 0.25), M["eye"], 0.02))
    heart = kit.group("heartRoot", [hm] + eyes, (HX, HY, HBASE))
    pipe_r = 0.15
    kit.cyl("pipeX", ((HX + 0.5 + SPX) / 2, HY, PIPE_Z), pipe_r, SPX - HX - 0.5, steel, 28, (0, math.pi / 2, 0))
    kit.cyl("pipeY", (SPX, (HY + BY) / 2, PIPE_Z), pipe_r, HY - BY, steel, 28, (math.pi / 2, 0, 0))
    kit.cyl("pipeZ", (SPX, BY, (PIPE_Z + SPZ + 0.1) / 2), pipe_r, PIPE_Z - SPZ - 0.1, steel, 28)
    for y in (HY, BY):
        kit.ball("elbow", (SPX, y, PIPE_Z), 0.20, steel, 24)
    kit.cyl("collar", (HX + 0.72, HY, PIPE_Z), 0.21, 0.14, M["dark"], 28, (0, math.pi / 2, 0))
    nozzle = kit.cyl("nozzle", (SPX, BY, SPZ + 0.11), 0.21, 0.22, M["dark"], 28)
    kit.cyl("pipeRing", (SPX, BY, PZ + 0.55), 0.19, 0.10, M["dark"], 28)

    # the containers (each built around its own origin: the middle of its opening, on the belt, at the cut plane)
    cups = []
    for k in range(N_CUP):
        parts, fill = vessel(CUP, M["white"], red)
        parts.append(box("saucer", (0, CUP["d"] / 2, 0.025), (0.78, 0.50, 0.05), M["white"], 0.02))
        parts.append(torus("cupHandle", (CUP["w"] / 2 + 0.05, CUP["d"] / 2, 0.36), 0.14, 0.042, M["white"]))
        cups.append((kit.group("cup", parts), fill))
    parts, bfill = vessel(BUCK, blue, red)
    parts.append(torus("bucketHandle", (0, BUCK["d"] - 0.04, BUCK["h"] - 0.02), 0.50, 0.032, M["dark"]))
    for sx in (-1, 1):
        parts.append(box("bucketLip", (sx * (BUCK["w"] / 2 - 0.02), BUCK["d"] / 2, BUCK["h"]), (0.16, BUCK["d"] + 0.04, 0.08),
                         blue, 0.03))
    bucket = kit.group("bucket", parts)
    parts, tfill = vessel(TUB, M["white"], red)
    for sx in (-1, 1):
        parts.append(box("tubLip", (sx * (TUB["w"] / 2 - 0.03), TUB["d"] / 2, TUB["z0"] + TUB["h"]), (0.26, TUB["d"] + 0.06, 0.10),
                         M["white"], 0.04))
        for y in (0.12, TUB["d"] - 0.12):
            parts.append(box("tubFoot", (sx * (TUB["w"] / 2 - 0.3), y, 0.09), (0.20, 0.18, 0.18), mustard, 0.05))
    tub = kit.group("tub", parts)
    parts, kfill = vessel(TANK, M["white"], red)
    yc = TANK["d"] / 2
    parts.append(box("chassis", (-0.55, yc, 0.50), (3.9, 0.7, 0.16), M["dark"], 0.04))
    parts.append(box("cab", (-1.97, yc, 1.10), (1.0, 0.84, 1.08), mustard, 0.10))
    parts.append(box("cabWindow", (-2.06, -0.02, 1.32), (0.52, 0.05, 0.40), M["dark"], 0.03))
    parts.append(box("windshield", (-2.47, yc, 1.32), (0.05, 0.62, 0.40), M["dark"], 0.03))
    parts.append(box("bumper", (-2.50, yc, 0.56), (0.12, 0.88, 0.16), M["trim"], 0.04))
    parts.append(box("tankBand", (0, TANK["d"] - 0.02, TANK["z0"] + 0.75), (2.84, 0.06, 0.16), mustard, 0.02))
    for wx in (-1.95, 0.35, 1.0):
        parts.append(kit.cyl("wheel", (wx, 0.08, 0.27), 0.27, 0.22, M["dark"], 28, (math.pi / 2, 0, 0)))
        parts.append(kit.cyl("hub", (wx, -0.04, 0.27), 0.11, 0.04, M["trim"], 20, (math.pi / 2, 0, 0)))
    truck = kit.group("truck", parts)

    # the board of 80 Olympic pools: leans back, a trough along its top catches the beads
    parts = [box("board", (0, 0.09, BOARD_L / 2 + 0.03), (4.8, 0.16, BOARD_L + 0.06), deck, 0.04)]
    pfills = []
    for r in range(P_ROWS):
        for c in range(P_COLS):
            x, z = (c - (P_COLS - 1) / 2) * P_DX, 0.14 + r * P_DZ
            parts.append(box("poolRim", (x, -0.01, z), (P_W + 0.07, 0.06, P_H + 0.055), M["white"], 0.02))
            parts.append(box("poolFloor", (x, -0.042, z), (P_W, 0.02, P_H), pale, 0.006))
            f = box("poolFill", (x, -0.05, z), (P_W, 0.03, P_H), red, 0.008)
            pfills.append((f, x))
            for dz in (-0.026, 0.026):                    # lane ropes
                parts.append(box("poolLane", (x, -0.068, z + dz), (P_W - 0.02, 0.012, 0.011), M["white"], 0.0))
            parts.append(f)
    board = kit.group("poolBoard", parts)
    board.rotation_euler = (-TILT, 0, 0)
    tparts = [box("trough", (0, 0, TROUGH_TOP - BELT - 0.09), (4.8, 0.62, 0.18), M["trim"], 0.05),
              box("troughIn", (0, 0, TROUGH_TOP - BELT - 0.005), (4.6, 0.44, 0.03), red, 0.01)]
    for sx in (-1, 1):
        tparts.append(box("boardPost", (sx * 2.1, 0.45, (TROUGH_TOP - BELT - 0.15) / 2), (0.16, 0.16, TROUGH_TOP - BELT - 0.15),
                          M["baseA"], 0.04))
    trough = kit.group("trough", tparts)

    bead_me = kit.ball("beadSrc", (0, 0, 0), 1.0, red, 16)
    me = bead_me.data
    bpy.data.objects.remove(bead_me)
    beads = []
    for _ in range(N_BEAD):
        o = bpy.data.objects.new("bead", me)
        bpy.context.collection.objects.link(o)
        o.scale = (0, 0, 0)
        beads.append(o)

    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    hand = box("hand", (-0.05, -0.19, 0.52), (0.11, 0.10, 0.12), M["skin"][1], 0.03)      # the hand on the chest
    hand.parent = you["root"]
    you["parts"]["hand"] = hand

    key = M["_key"]
    key.location = (-9, -13, 16)
    key.data.energy, key.data.size = 3300, 8.0
    key.rotation_euler = (V((0.3, 0, 2.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 750, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5.0, -12, 1.5)
    o.rotation_euler = (V((0.5, 0, 1.2)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, heart=heart, eyes=eyes, nozzle=nozzle, slats=slats, cups=cups, bucket=bucket, bfill=bfill,
                    tub=tub, tfill=tfill, truck=truck, kfill=kfill, board=board, trough=trough, pfills=pfills, beads=beads)


def _g(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def squeeze(t):
    """How squeezed the heart is (0..1), and the puff of the nozzle."""
    w = fast(t)
    if t < T_CUT:
        c_real = n_real = 0.0
    else:
        sl = max(slope(t), RATE)
        tau = (beats(t) % 1.0) / sl
        per = 1.0 / sl
        k = RATE / sl                                         # the squeeze gets shorter as the beats speed up
        c_real = sum(_g(x, 0.07 * k, 0.045 * k) - 0.3 * _g(x, 0.21 * k, 0.07 * k) for x in (tau, tau - per))
        n_real = sum(_g(x, 0.13 * k, 0.05 * k) for x in (tau, tau - per))
    c_fast = 0.45 + 0.25 * math.sin(2 * math.pi * 4.3 * t)
    n_fast = 0.4 + 0.2 * math.sin(2 * math.pi * 4.3 * t - 1.0)
    return kit.lerp(c_real, c_fast, w), kit.lerp(n_real, n_fast, w)


def place(g, x, z=BELT):
    """Put a container on the belt (hidden when far outside the frame)."""
    if abs(x - 0.4) > 5.6:
        g.scale = (0, 0, 0)
    else:
        g.scale = (1, 1, 1)
        g.location = (x, BY, z)


FAR = 99.0


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    hook = t < T_CUT
    b = hook_beats(t) if hook else beats(t)
    w = fast(t)
    c, nz = squeeze(t)

    # the heart and the spout
    O["heart"].scale = (HS * (1 - 0.14 * c), HS * (1 + 0.12 * c), HS * (1 - 0.08 * c))
    for e in O["eyes"]:
        e.scale.z = 1 - 0.55 * clamp(c)
    O["nozzle"].scale = (1 + 0.22 * nz, 1 + 0.22 * nz, 1)

    # the belt and what rides on it
    X = belt_x(t) if not hook else 0.0
    L = 26 * 0.85
    for j, s in enumerate(O["slats"]):
        s.location.x = ((j * 0.85 - X + 3.0) % L) - L / 2 + 0.4
    fb, ft, fk, pf = fills(t)
    for k, (g, f) in enumerate(O["cups"]):
        place(g, FAR if hook else SPX + S_CUP[k] - X)
        set_level(f, CUP, cup_fill(k, t))
    xb, xt = SPX + S_BUCK - X, SPX + S_TUB - X
    xk, xp = (SPX if hook else SPX + S_TRUCK - X), SPX + S_POOL - X
    place(O["bucket"], FAR if hook else xb)
    place(O["tub"], FAR if hook else xt)
    place(O["truck"], xk)
    set_level(O["bfill"], BUCK, fb)
    set_level(O["tfill"], TUB, ft)
    set_level(O["kfill"], TANK, fk)
    place(O["trough"], FAR if hook else xp)
    place(O["board"], FAR if hook else xp)
    if not hook and abs(xp - 0.4) <= 5.6:
        O["board"].location = (xp, BY - 0.62, BELT)
    for j, (f, x) in enumerate(O["pfills"]):
        k = kit.smooth(pf - j)
        f.scale = (k, 1, 1) if k > 0.01 else (0, 0, 0)
        f.location.x = x - P_W / 2 * (1 - k)

    # the beads in the air
    for o in O["beads"]:
        o.scale = (0, 0, 0)
    for n, (t0, land, dx, r, hk) in enumerate(EVENTS):
        tau = t - t0
        if tau < 0:
            break
        if tau >= land or hk != hook:
            continue
        o = O["beads"][n % N_BEAD]
        o.location = (SPX + dx, BY - 0.06, bead_z(tau))
        s = r * min(1.0, 0.4 + tau / 0.05)
        o.scale = (s, s, s * (1 + 0.5 * min(tau, 0.3)))

    # the subject: a hand on the chest, a small bob on every beat, a hop when a number lands
    hop = 0.0
    for t0, hh in ((ACC[0][1], 0.14), (ACC[1][1], 0.14), (ACC[2][1], 0.16), (ACC[3][1], 0.2), (ACC[3][1] + 0.55, 0.2),
                   (ACC[3][1] + 1.1, 0.2)):
        if t0 <= t <= t0 + 0.5:
            hop += hh * math.sin(math.pi * (t - t0) / 0.5)
    cheer = ACC[3][1] <= t < ACC[3][1] + 1.65
    look = sum(kit.ramp(t, t0, t0 + 0.35) * (1 - kit.ramp(t, t0 + dur + 0.3, t0 + dur + 0.8)) for t0, dur, _, _ in MOVES[N_CUP:])
    ang = math.radians(-74 + 14 * look)
    kit.pose_person(you, (YOU_X, YOU_Y, PZ + 0.03 + hop + 0.014 * c), (math.cos(ang), math.sin(ang)), False, t, 1.0,
                    arms_up=cheer, tilt=(0.10 * look, 0.0))
    arm = you["parts"]["armR"]
    hand = you["parts"]["hand"]
    if cheer:
        arm.rotation_euler = (0, 0, 0)
        hand.scale = (0, 0, 0)
    else:
        arm.location = (0.10, -0.165 - 0.02 * c, 0.50)
        arm.rotation_euler = (0, math.radians(68), 0)
        hand.location = (-0.07, -0.185 - 0.02 * c, 0.555)
        hand.scale = (1, 1, 1)
    ar = you["parts"]["arrow"]
    ar.scale = (0.8, 0.8, 0.8)
    ar.location.z = 1.56 + 0.04 * math.sin(t * 5.0)

    # camera: almost still (a slow push in, then back out as the containers grow, then room for the recap card)
    cx, cz, fh = 0.42, 2.62, 9.6
    k = kit.ramp(t, T_CUT, T_CUT + 0.01) * (1 - kit.ramp(t, MOVES[N_CUP][0] - 0.4, MOVES[N_CUP][0] + 1.8))
    cx, cz, fh = kit.lerp(cx, 0.5, k), kit.lerp(cz, 2.6, k), kit.lerp(fh, 9.15, k)
    if hook:
        fh -= 0.12 * t / T_CUT
    k = kit.ramp(t, T_CARD - 1.0, T_CARD + 0.9)
    cz, fh = kit.lerp(cz, 2.2, k), kit.lerp(fh, 10.4, k)
    lens = 36.0 * 40.0 / fh
    kit.aim(M, (cx, 0.0, cz), az=-90, el=8, dist=40.0, lens=lens, focus=(cx, -0.2, cz))
    M["_cam"].data.dof.aperture_fstop = 1.0

    sname = surf(t)[1]
    return {"pts": {"you": (YOU_X, YOU_Y, PZ + hop + 1.74 * YOU_S), "heart": (HX, HY, HBASE + 2.25 * HS),
                    "side": (SPX + 1.05, BY, 3.75), "spout": (SPX, BY, SPZ),
                    "cup": (SPX, BY - 0.85, 0.12), "bucket": (xb, BY - 0.85, 0.12), "tub": (xt, BY - 0.85, 0.12),
                    "truck": (xk - 0.55, BY - 0.85, 0.12), "pool": (xp, BY - 0.85, 0.12)},
            "beats": int(b + 1e-6), "fast": round(w, 3), "pools": round(pf, 3), "hook": bool(hook), "under": sname or "",
            "bx": round(X, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

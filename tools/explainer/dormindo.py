"""CuboLab: "80 anos de vida: pra onde vai o tempo?" (a clay life track of 80 blocks on the desk).

One block = 1 year. The track snakes down the board (8 blocks per row, 10 rows). Each activity claims its share
of the track: the blocks flip over and take its colour, and a small clay model pops up over the chunk. Blocks
that hold the end of one activity and the start of the next are split to scale, so every chunk has its true
length. Pure arithmetic on a stated example routine (not statistics): years = hours per year x years / 8.760.
    dormindo  8 h x 365 dias x 80 anos              = 26,7 anos
    trabalho  8 h x 5 dias x 48 semanas x 40 anos   = 76.800 h = 8,8 anos
    celular   3 h x 365 dias x 70 anos (10 aos 80)  = 76.650 h = 8,75 anos
    comendo   1,5 h x 365 dias x 80 anos            = 5,0 anos
    banho     0,75 h x 365 dias x 80 anos           = 2,5 anos
    escola    5 h x 200 dias x 14 anos              = 14.000 h = 1,6 ano
    trânsito  1 h x 5 dias x 48 semanas x 50 anos   = 12.000 h = 1,4 ano
    soma 54,7 anos; sobram 25,3 anos livres.
    python tools/explainer/dormindo.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 45.6
N = int(END * FPS)
LIFE = 80

# ---- the example routine (keep in step with dormindo_overlay.py): name, hours per year, years, clay colour ----
ACTS = [
    ("sono", 8 * 365, 80, (0.26, 0.33, 0.58)),
    ("trabalho", 8 * 5 * 48, 40, (0.74, 0.34, 0.22)),
    ("celular", 3 * 365, 70, (0.52, 0.30, 0.50)),
    ("comer", 1.5 * 365, 80, (0.46, 0.60, 0.38)),
    ("banho", 0.75 * 365, 80, (0.56, 0.68, 0.74)),
    ("escola", 5 * 200, 14, (0.86, 0.64, 0.20)),
    ("transito", 1 * 5 * 48, 50, (0.36, 0.31, 0.30)),
]
YRS = [h * y / 8760.0 for _, h, y, _ in ACTS]
CUM = [0.0]
for _v in YRS:
    CUM.append(CUM[-1] + _v)
TOTAL = CUM[-1]
FREE = LIFE - TOTAL
NA = len(ACTS)
CREAM = (0.90, 0.84, 0.72)

# ---- timing (keep in step with dormindo_overlay.py) ----
T_REW, T_START = 2.4, 4.4
# per activity: VOCÊ hops to where it will end (j0..j1), then the wave of flips runs (w0..w1)
TIM = [(5.4, 6.4, 6.5, 10.2), (11.6, 12.5, 12.6, 15.0), (16.2, 17.1, 17.2, 19.6), (20.9, 21.7, 21.8, 23.4),
       (24.4, 25.1, 25.2, 26.3), (27.3, 28.0, 28.1, 29.1), (30.2, 30.9, 31.0, 32.0)]
T_ANS, T_THIRD, T_TIE, T_CARD = 33.6, 35.9, 38.0, 40.6
SPREAD = 2.6                              # how many blocks are mid-flip at once

# ---- layout ----
NC, NR = 8, 10
PX, PY, BW, BD, BH = 0.95, 1.05, 0.86, 0.86, 0.28
BZ = 0.03 + BH / 2
TOP = 0.03 + BH
YOU_S = 1.5
HOME = 67                                 # the free block where VOCÊ stands in the hook and at the end


def cell(k):
    """Track index -> (x, y, direction of travel along x)."""
    r, c = divmod(int(k), NC)
    col = c if r % 2 == 0 else NC - 1 - c
    return (col - (NC - 1) / 2) * PX, ((NR - 1) / 2 - r) * PY, 1 if r % 2 == 0 else -1


def along(p):
    """A point at track position p (in years, fractional)."""
    k = min(int(p), LIFE - 1)
    x, y, d = cell(k)
    return x + d * (p - k - 0.5) * PX, y


def act_of(p):
    for j in range(NA):
        if p < CUM[j + 1]:
            return j
    return -1


def _pieces():
    """Every block, cut where an activity ends inside it: (block, p0, p1, activity or -1)."""
    out = []
    for k in range(LIFE):
        cuts = [k] + [c for c in CUM[1:] if k < c < k + 1] + [k + 1]
        for a, b in zip(cuts, cuts[1:]):
            out.append((k, a, b, act_of((a + b) / 2), len(cuts) > 2))
    return out


PIECES = _pieces()
SPLIT = sorted({p[0] for p in PIECES if p[4]})


def _centroid(j):
    n = 60
    pts = [along(CUM[j] + (CUM[j + 1] - CUM[j]) * (s + 0.5) / n) for s in range(n)]
    return sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n


ICON_AT = [_centroid(j) for j in range(NA)]
ICON_S = [1.0, 0.95, 1.0, 0.85, 0.82, 0.78, 0.66]
ICON_D = [(0, 0), (0, 0), (0, 0), (-0.1, 0.1), (0, 0.05), (0, 0.05), (-0.22, 0.05)]
ICON_H = [1.0, 1.25, 1.6, 0.8, 1.6, 1.35, 0.75]       # rough heights (for labels)
STAND = [int(math.ceil(c)) for c in CUM[1:]]          # the first whole free block after each activity


def wave_k(t, j):
    w0, w1 = TIM[j][2], TIM[j][3]
    k = min(max((t - w0) / (w1 - w0), 0.0), 1.0)
    return 0.45 * k + 0.55 * kit.smooth(k)


def rewind_head(t):
    return (TOTAL + SPREAD) * (1 - kit.ramp(t, T_REW + 0.1, T_START - 0.2))


def flip(t, p0, j):
    """0 = cream side up, 1 = turned over (coloured)."""
    if j < 0:
        return 0.0
    if t < T_START:
        h = rewind_head(t)
    else:
        h = CUM[j] + (CUM[j + 1] + SPREAD - CUM[j]) * wave_k(t, j)
    return kit.smooth((h - p0) / SPREAD)


def counted(t):
    if t < T_START:
        return min(TOTAL, max(0.0, rewind_head(t) - SPREAD * 0.5))
    return sum(YRS[j] * wave_k(t, j) for j in range(NA))


# VOCÊ is a pawn: one hop per activity. (t0, t1, from block, to block, arc height)
JUMPS = [(T_REW + 0.15, T_START - 0.1, HOME, 0, 1.7)]
_at = 0
for _j in range(NA):
    JUMPS.append((TIM[_j][0], TIM[_j][1], _at, STAND[_j], 1.5 if _j < 3 else 1.0))
    _at = STAND[_j]
JUMPS.append((T_ANS + 0.3, T_ANS + 1.3, _at, HOME, 1.6))


def you_state(t):
    """(x, y, height above the block, airborne 0..1, squash 0..1)."""
    x, y = cell(HOME)[:2]
    z = air = sq = 0.0
    for t0, t1, a, b, h in JUMPS:
        if t < t0 - 0.3:
            break
        xa, ya = cell(a)[:2]
        xb, yb = cell(b)[:2]
        kl = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
        k = 0.65 * kl + 0.35 * kit.smooth(kl)
        x, y = kit.lerp(xa, xb, k), kit.lerp(ya, yb, k)
        z = h * 4 * kl * (1 - kl)
        air = kit.ramp(kl, 0.0, 0.12) * (1 - kit.ramp(kl, 0.88, 1.0))
        sq = (kit.ramp(t, t0 - 0.26, t0 - 0.06) * (1 - kit.ramp(t, t0 - 0.06, t0 + 0.08))
              + kit.ramp(t, t1 - 0.03, t1 + 0.05) * (1 - kit.ramp(t, t1 + 0.05, t1 + 0.32)))
    return x, y, z, air, sq


# --------------------------------------------------------------------------------------------- props
def _bed(M, c):
    w2 = mat("bedWood", (0.42, 0.26, 0.16))
    return [box("bedFrame", (0, 0, 0.13), (2.1, 1.25, 0.22), w2, 0.05),
            box("mattress", (0.02, 0, 0.32), (1.98, 1.15, 0.22), M["white"], 0.08),
            box("blanket", (0.40, 0, 0.37), (1.24, 1.20, 0.24), mat("blanket", c), 0.09),
            box("fold", (-0.20, 0, 0.42), (0.20, 1.20, 0.18), M["trim"], 0.07),
            box("pillow", (-0.66, 0, 0.49), (0.44, 0.80, 0.16), mat("pillow", (0.95, 0.90, 0.80)), 0.07),
            box("headboard", (-1.06, 0, 0.50), (0.14, 1.27, 0.90), w2, 0.05)]


def _work(M, c):
    cm = mat("workC", c)
    parts = [box("deskTop", (0, 0.1, 0.66), (1.6, 0.80, 0.10), M["shelf"], 0.035)]
    for sx in (-1, 1):
        parts.append(box("deskSide", (sx * 0.70, 0.1, 0.31), (0.10, 0.70, 0.62), M["shelf"], 0.03))
    parts += [box("papers", (-0.42, 0.12, 0.78), (0.42, 0.52, 0.14), M["white"], 0.02, rot=0.06),
              box("sheet", (-0.40, 0.10, 0.86), (0.42, 0.52, 0.02), M["white"], 0.005, rot=-0.12),
              box("folder", (0.14, 0.02, 0.74), (0.40, 0.50, 0.06), cm, 0.02, rot=0.1),
              box("tray", (0.56, 0.20, 0.76), (0.30, 0.42, 0.10), M["dark"], 0.02),
              kit.cyl("cup", (0.52, -0.16, 0.80), 0.085, 0.18, M["trim"], 20),
              box("pencilA", (0.50, -0.16, 0.93), (0.03, 0.03, 0.16), mat("pencilA", (0.86, 0.64, 0.20)), 0.008),
              box("pencilB", (0.55, -0.14, 0.92), (0.03, 0.03, 0.14), M["red"], 0.008),
              box("seat", (0, -0.62, 0.40), (0.52, 0.46, 0.09), cm, 0.035),
              box("chairBack", (0, -0.83, 0.66), (0.52, 0.08, 0.50), cm, 0.035),
              box("chairPost", (0, -0.62, 0.19), (0.12, 0.12, 0.36), M["dark"], 0.03)]
    return parts


def _phone(M, c):
    scr = mat("screen", c, emit=c, strength=0.55)
    bub = mat("bubble", (0.93, 0.88, 0.78), emit=(0.93, 0.88, 0.78), strength=0.35)
    parts = [box("phoneBody", (0, 0, 0.84), (0.86, 0.15, 1.56), M["dark"], 0.07),
             box("phoneScreen", (0, -0.07, 0.84), (0.72, 0.03, 1.38), scr, 0.012)]
    for k, (dx, w, z) in enumerate(((-0.10, 0.40, 1.28), (0.10, 0.40, 1.02), (-0.14, 0.32, 0.76), (0.06, 0.48, 0.50))):
        parts.append(box("bubble", (dx, -0.088, z), (w, 0.02, 0.16), bub, 0.008))
    parts.append(box("phoneFoot", (0, 0.20, 0.20), (0.50, 0.40, 0.34), M["shelf"], 0.05))
    return parts


def _plate(M, c):
    steel = mat("steel", (0.62, 0.62, 0.64), 0.45, clay=0)
    parts = [box("cloth", (0, 0, 0.50), (1.5, 1.2, 0.10), mat("cloth", c), 0.04),
             kit.cyl("tableLeg", (0, 0, 0.24), 0.14, 0.44, M["shelf"], 20),
             kit.cyl("plate", (-0.14, 0, 0.585), 0.44, 0.07, M["white"], 40),
             kit.cyl("plateIn", (-0.14, 0, 0.615), 0.30, 0.03, mat("plateIn", (0.86, 0.82, 0.74)), 40),
             kit.ball("foodA", (-0.24, 0.06, 0.68), 0.13, mat("foodA", (0.74, 0.34, 0.22)), 20),
             kit.ball("foodB", (-0.02, 0.10, 0.67), 0.11, mat("foodB", (0.86, 0.64, 0.20)), 20),
             box("foodC", (-0.12, -0.14, 0.66), (0.24, 0.14, 0.08), M["leaf"], 0.03, rot=0.3),
             box("forkHandle", (0.52, -0.18, 0.57), (0.07, 0.46, 0.04), steel, 0.012),
             box("forkHead", (0.52, 0.10, 0.57), (0.19, 0.12, 0.04), steel, 0.012)]
    for dx in (-0.07, 0.0, 0.07):
        parts.append(box("tine", (0.52 + dx, 0.26, 0.57), (0.035, 0.24, 0.035), steel, 0.008))
    return parts


def _shower(M, c):
    tile = mat("showerTile", (0.84, 0.86, 0.84))
    parts = [box("tray", (0, 0, 0.07), (1.0, 1.0, 0.14), M["white"], 0.04),
             box("wallBack", (0, 0.46, 0.80), (1.0, 0.08, 1.46), tile, 0.03),
             box("wallSide", (-0.46, 0, 0.80), (0.08, 1.0, 1.46), tile, 0.03),
             box("curtain", (0.06, -0.44, 0.74), (0.86, 0.07, 1.18), mat("curtain", c), 0.03),
             box("rail", (0, -0.44, 1.40), (1.0, 0.05, 0.05), M["dark"], 0.015),
             box("pipe", (0.10, 0.38, 1.66), (0.06, 0.06, 0.34), M["dark"], 0.015),
             box("arm", (0.10, 0.22, 1.80), (0.06, 0.36, 0.06), M["dark"], 0.015),
             kit.cyl("showerHead", (0.10, 0.06, 1.74), 0.15, 0.07, M["dark"], 20)]
    for k in range(3):
        parts.append(box("stripe", (-0.20 + 0.27 * k, -0.48, 0.74), (0.07, 0.02, 1.10), M["white"], 0.008))
    for dx, dy, r in ((0.30, 0.10, 0.11), (0.14, -0.12, 0.09), (0.34, -0.14, 0.07)):
        parts.append(kit.ball("foam", (dx, dy, 1.50 + r), r, M["white"], 16))
    return parts


def _school(M, c):
    cm = mat("schoolC", c)
    board = mat("blackboard", (0.15, 0.28, 0.23))
    parts = [box("boardFrame", (0, 0.36, 0.98), (1.40, 0.08, 0.86), M["shelf"], 0.03),
             box("board", (0, 0.32, 0.98), (1.24, 0.05, 0.70), board, 0.015),
             box("chalkTray", (0, 0.29, 0.58), (1.2, 0.10, 0.05), M["shelf"], 0.015)]
    for sx in (-1, 1):
        parts.append(box("boardLeg", (sx * 0.56, 0.36, 0.28), (0.08, 0.08, 0.56), M["shelf"], 0.02))
    for k, (dx, w, z) in enumerate(((-0.20, 0.56, 1.16), (-0.08, 0.80, 0.98), (-0.26, 0.44, 0.80))):
        parts.append(box("chalk", (dx, 0.288, z), (w, 0.02, 0.05), M["white"], 0.006))
    parts += [box("deskTop", (0, -0.30, 0.46), (0.80, 0.50, 0.08), cm, 0.03),
              box("deskLegL", (-0.32, -0.30, 0.21), (0.07, 0.40, 0.42), M["dark"], 0.02),
              box("deskLegR", (0.32, -0.30, 0.21), (0.07, 0.40, 0.42), M["dark"], 0.02),
              box("book", (-0.10, -0.30, 0.53), (0.34, 0.26, 0.07), M["red"], 0.02, rot=0.2),
              box("book2", (0.20, -0.26, 0.52), (0.22, 0.30, 0.05), M["white"], 0.015, rot=-0.15)]
    return parts


def _bus(M, c):
    parts = [box("busBody", (0, 0, 0.50), (1.7, 0.74, 0.66), mat("busC", (0.60, 0.50, 0.42)), 0.09),
             box("busSkirt", (0, 0, 0.30), (1.72, 0.76, 0.22), mat("busSkirt", c), 0.06),
             box("busRoof", (0, 0, 0.86), (1.5, 0.62, 0.08), M["trim"], 0.03),
             box("windscreen", (0.86, 0, 0.60), (0.03, 0.56, 0.28), M["dark"], 0.01)]
    for k in range(4):
        parts.append(box("busWin", (-0.58 + 0.36 * k, -0.375, 0.60), (0.26, 0.03, 0.26), M["dark"], 0.01))
    for sx in (-0.52, 0.52):
        for sy in (-0.36, 0.36):
            parts.append(kit.cyl("wheel", (sx, sy, 0.17), 0.17, 0.12, M["dark"], 24, (math.pi / 2, 0, 0)))
    return parts


PROPS = [_bed, _work, _phone, _plate, _shower, _school, _bus]


# --------------------------------------------------------------------------------------------- building
def build():
    rng = random.Random(80)
    sc, M = kit.start("B")
    Wd, Dp = NC * PX + 0.55, NR * PY + 0.45
    slate = mat("slate", (0.22, 0.26, 0.27))
    kit.slab(M, Wd, Dp, top=slate)
    # the turns of the track: a low bridge where each row hands over to the next
    lane = mat("lane", (0.34, 0.37, 0.37))
    for r in range(NR - 1):
        x, y, _ = cell(r * NC + NC - 1)
        box("turn", (x, y - PY / 2, 0.075), (BW * 0.62, PY - BD + 0.10, 0.07), lane, 0.02)
    cm = kit.color_mat("clayblock")
    blocks = []
    for k, p0, p1, j, split in PIECES:
        x, y, d = cell(k)
        o = box("block", (x + d * ((p0 + p1) / 2 - k - 0.5) * BW, y, BZ), ((p1 - p0) * BW, BD, BH), cm, 0.05)
        o.color = (*CREAM, 1)
        blocks.append(o)
    whole = []
    for k in SPLIT:
        x, y, _ = cell(k)
        o = box("whole", (x, y, BZ), (BW, BD, BH), cm, 0.05)
        o.color = (*CREAM, 1)
        whole.append(o)
    icons = []
    for j, fn in enumerate(PROPS):
        g = kit.group("icon", fn(M, ACTS[j][3]), (ICON_AT[j][0] + ICON_D[j][0], ICON_AT[j][1] + ICON_D[j][1], TOP))
        icons.append(g)
    icons[2].rotation_euler = (-0.30, 0, -0.12)          # the phone leans back on its foot
    icons[6].rotation_euler = (0, 0, 0.10)
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    key = M["_key"]
    key.location = (-8, -12, 15)
    key.data.energy, key.data.size = 2000, 8.0
    key.rotation_euler = (V((0, -0.5, 0.3)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 420, (1.0, 0.9, 0.8), 8.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (9, -12, 8)
    o.rotation_euler = (V((0.5, -1, 0.3)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, blocks=blocks, whole=whole, icons=icons, you=you)


# ---------------------------------------------------------------------------------------------- posing
def _hops(t, t0, n=2, period=0.42):
    k = (t - t0) / period
    return abs(math.sin(math.pi * k)) * (1 - 0.35 * int(k)) if 0 < k < n else 0.0


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    started = {}
    for o, (k, p0, p1, j, split) in zip(O["blocks"], PIECES):
        e = flip(t, p0, j)
        if e > 0:
            started[k] = True
        x, y, d = cell(k)
        z = BZ + 0.34 * math.sin(math.pi * e)
        if j < 0 and t > T_ANS:                          # the free years ripple once: "this is what is left"
            z += 0.16 * math.sin(math.pi * min(max((t - T_ANS - 1.2 - (p0 - TOTAL) * 0.045) / 0.5, 0.0), 1.0))
        o.location.z = z
        o.rotation_euler = (math.pi * e, 0, 0)
        c = kit.smooth((e - 0.36) / 0.28)
        col = ACTS[j][3] if j >= 0 else CREAM
        o.color = (*(kit.lerp(a, b, c) for a, b in zip(CREAM, col)), 1)
        o.scale = (1, 1, 1)
    for o, k in zip(O["whole"], SPLIT):                  # an untouched block is one piece; it parts when claimed
        vis = k not in started
        o.scale = (1, 1, 1) if vis else (0, 0, 0)
        if vis:
            for b, pc in zip(O["blocks"], PIECES):
                if pc[0] == k:
                    b.scale = (0, 0, 0)
    # the little models over each chunk
    tops = {}
    for j, g in enumerate(O["icons"]):
        if t < T_START:
            s = kit.ramp(rewind_head(t) - SPREAD * 0.5, (CUM[j] + CUM[j + 1]) / 2 - 2.0, (CUM[j] + CUM[j + 1]) / 2)
        else:
            s = kit.pop(t, TIM[j][3] - 0.25, 0.4)
        hop = 0.0
        if j == 0:
            hop = 0.30 * _hops(t, T_THIRD)
        elif j in (1, 2):
            hop = 0.30 * _hops(t, T_TIE + 0.12 * (j - 1))
        s *= ICON_S[j]
        g.scale = (s, s, s)
        g.location.z = TOP - 0.01 + hop
        tops[j] = (g.location.x, g.location.y, TOP + ICON_H[j] * ICON_S[j] + hop)
    # VOCÊ
    x, y, z, air, sq = you_state(t)
    ang = -90.0
    if t < T_REW:                                        # looks back at everything that is already taken
        ang = -90.0 - 150.0 * kit.ramp(t, 0.55, 1.05) * (1 - kit.ramp(t, 1.6, 2.15))
    a = math.radians(ang)
    cheer = t > T_ANS + 1.5 and _hops(t, T_ANS + 1.5, 2, 0.5) > 0
    zz = TOP + z + (0.16 * _hops(t, T_ANS + 1.5, 2, 0.5) if t > T_ANS else 0.0)
    kit.pose_person(O["you"], (x, y, zz), (math.cos(a), math.sin(a)), False, t, 1.0, arms_up=air > 0.5 or cheer,
                    tilt=(0.10 * air, 0.0))
    r = O["you"]["root"]
    r.scale = (YOU_S * (1 + 0.10 * sq), YOU_S * (1 + 0.10 * sq), YOU_S * (1 - 0.20 * sq))
    # camera: wide for the hook, in on the start, then a slow drift down the board, wide again for the answer
    tgt, wd, el, az = V((0, -0.55, 0.4)), 9.7, 48.0, -90.0
    for k, (g, w, e, z) in ((kit.ramp(t, T_REW + 0.1, T_START + 0.2), (V((-0.7, 3.0, 0.5)), 7.2, 45.0, -90.0)),
                            (kit.ramp(t, 6.3, 10.6), (V((0, -0.45, 0.4)), 9.2, 48.0, -92.5)),
                            (kit.ramp(t, 11.0, T_ANS - 0.8), (V((0, -0.5, 0.4)), 9.35, 48.0, -87.5)),
                            (kit.ramp(t, T_ANS - 0.6, T_ANS + 1.6), (V((0, -0.55, 0.4)), 9.7, 48.0, -90.0))):
        tgt, wd, el, az = tgt.lerp(g, k), wd * (w / wd) ** k, kit.lerp(el, e, k), kit.lerp(az, z, k)
    dist = 30.0
    kit.aim(M, tgt, az=az, el=el, dist=dist, lens=36.0 * dist / (wd * 16 / 9), focus=(tgt.x, tgt.y - 0.6, 0.5))
    M["_cam"].data.dof.aperture_fstop = 1.6
    cur = -1
    for j in range(NA):
        if t >= TIM[j][0]:
            cur = j
    fx, fy = _centroid_free
    pts = {"you": (x, y, zz + 1.2 * YOU_S + 0.55), "free": (fx, fy, TOP), "b0": (*cell(0)[:2], TOP),
           "back": (0, cell(0)[1] + BD / 2, TOP), "front": (0, cell(LIFE - 1)[1] - BD / 2, 0.0)}
    for j in range(NA):
        pts[f"i{j}"] = tops[j]
    return {"pts": pts, "counted": round(counted(t), 3), "cur": cur,
            "curv": round(YRS[cur] * wave_k(t, cur), 3) if cur >= 0 else 0.0}


_n = 60
_fp = [along(TOTAL + FREE * (s + 0.5) / _n) for s in range(_n)]
_centroid_free = (sum(p[0] for p in _fp) / _n, sum(p[1] for p in _fp) / _n)


if __name__ == "__main__":
    kit.run(build, pose, N)

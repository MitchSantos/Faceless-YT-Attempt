"""CuboLab: "Por que o gelo flutua?" (four clay cutaway models side by side on the desk).

Facts shown: water expands about 9% when it freezes, so ice is less dense than water (about 0.92 against 1.0);
that is why ice floats and why about 90% of an iceberg is under the water ("a ponta do iceberg"). Lakes freeze
from the top down; the ice on top keeps the water below liquid, so fish survive the winter.
No glass or transparency: every container is a matte clay cutaway, water is a matte blue slab cut at the front
plane and ice a pale matte block flush with that plane, so the part under the water stays visible.
Sets along x: the cup (pebble sinks, ice cube pops up and floats), the molecule tray (water molecules jumble, then
lock into open hexagonal rings and the column grows 9%), the iceberg (VOCÊ in a boat, the camera pulls back to
show the 90% under water), the frozen lake (ice grows from the top down, fish keep swimming under it).
Everything is a pure function of the frame index.
    python tools/explainer/gelo.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 45.0
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- timing (keep in step with gelo_overlay.py) ----
T_PAN1, T_PAN1B = 7.4, 9.0            # cup -> molecule tray
T_FRZ0, T_FRZ1 = 12.4, 15.6           # the molecules lock into ice
T_PAN2, T_PAN2B = 20.0, 21.6          # tray -> iceberg tip
T_REV0, T_REV1 = 23.0, 26.0           # pull back: the iceberg under the water
T_PAN3, T_PAN3B = 29.8, 31.4          # iceberg -> lake
T_ICE0, T_ICE1 = 32.0, 35.0           # the lake freezes from the top down
T_WALK0, T_WALK1 = 35.2, 36.8         # VOCÊ steps onto the ice
T_FISH0, T_FISH1 = 36.4, 38.8         # camera in to the fish
T_CARD = 40.0

# ---- layout ----
XT, XI, XL = 5.2, 11.6, 18.6         # tray, iceberg, lake (the cup is at x = 0)
TOP = 0.03                            # top of every slab
# cup (outer box, front open at y = CY0)
CX, CW, CD, CH, CT = 0.5, 2.0, 1.8, 2.9, 0.13
CY0 = -CD / 2
C_IN_X0, C_IN_X1 = CX - CW / 2 + CT, CX + CW / 2 - CT
C_FLOOR = TOP + 0.16
WLC = C_FLOOR + 1.85                  # water level in the cup
CS = 0.80                             # ice cube size
CUBE_X = 0.86
SUB = 0.90                            # fraction under water at rest
CUBE_EQ = WLC - SUB * CS + CS / 2     # cube centre at rest
PEB = 0.42
PEB_X = 0.02
YOU_C = (-1.05, -0.55)
# molecule tray
D_NN = 0.30                           # O-O distance in the ice rings
A_LAT = D_NN * math.sqrt(3)
COLS, ROWS = 4, 7
MOL_Y = 0.12
COL_Z0 = TOP + 0.22                   # bottom of the molecule column
EXP = 1.09                            # ice takes 9% more room
# iceberg
WLI = 3.6
SEA_X0, SEA_X1, SEA_Y0, SEA_Y1 = -2.8, 2.8, -1.0, 1.3
BOAT_X = -1.85
# lake
WLL, LAKE_FLOOR = 2.4, 0.5
LK_X0, LK_X1, LK_Y0, LK_Y1 = -1.65, 1.65, -1.2, 0.95
BANK_TOP = 2.62
ICE_MAX = 0.55
YOU_L0, YOU_L1 = (-1.88, -0.55), (-0.95, -0.55)


# ---------------- helpers ----------------

def cone(name, loc, r1, r2, h, m, verts=24):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = min(0.04, r1 * 0.3, h * 0.3), 3, "ANGLE"
    o.data.materials.append(m)
    return o


def blob(name, loc, radii, m, seg=24):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def stick(name, a, b, r, m):
    a, b = V(a), V(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def slab_at(M, x, W, D, top, y=0.0):
    box("base", (x, y, TOP - 0.39), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (x, y, TOP - 0.10), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    box("top", (x, y, TOP - 0.03), (W, D, 0.06), top, 0.02)


def span_box(name, x0, x1, y0, y1, z0, z1, m, bevel=None):
    return box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, bevel)


# ---------------- the molecules: ice rings and a jumbled liquid with the same molecules ----------------

def _honeycomb():
    """Open hexagonal rings (ice), as (x, z) offsets from the column's bottom-left, plus sublattice and neighbours."""
    h = A_LAT * math.sqrt(3) / 2
    pts, sub = [], []
    for j in range(ROWS):
        for i in range(COLS):
            x = i * A_LAT + (j % 2) * A_LAT / 2
            pts.append((x, j * h))
            sub.append(0)
            pts.append((x + A_LAT / 2, j * h + A_LAT / (2 * math.sqrt(3))))
            sub.append(1)
    x0 = min(p[0] for p in pts)
    pts = [(x - x0, z) for x, z in pts]
    nb = [[k for k in range(len(pts)) if k != j and abs(math.dist(pts[j], pts[k]) - D_NN) < 0.02]
          for j in range(len(pts))]
    return pts, sub, nb


ICE_PTS, ICE_SUB, ICE_NB = _honeycomb()
NMOL = len(ICE_PTS)
COL_W = max(p[0] for p in ICE_PTS)
ICE_TOP = max(p[1] for p in ICE_PTS)
H1 = ICE_TOP + 0.36                   # ice column height (molecules + a margin)
H0 = H1 / EXP                         # the same molecules as liquid


def _liquid():
    """A deterministic jumble: start from the rings squeezed into the shorter column, shake and relax."""
    rng = random.Random(35)
    sq = (H0 - 0.36) / ICE_TOP
    pts = [[x + rng.uniform(-0.12, 0.12), z * sq + rng.uniform(-0.12, 0.12)] for x, z in ICE_PTS]
    for _ in range(60):
        for a in range(NMOL):
            for b in range(a + 1, NMOL):
                dx, dz = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                d = math.hypot(dx, dz)
                if 1e-6 < d < 0.27:
                    push = (0.27 - d) / 2
                    pts[a][0] -= dx / d * push
                    pts[a][1] -= dz / d * push
                    pts[b][0] += dx / d * push
                    pts[b][1] += dz / d * push
        for p in pts:
            p[0] = min(max(p[0], 0.02), COL_W - 0.02)
            p[1] = min(max(p[1], 0.0), H0 - 0.36)
    return [tuple(p) for p in pts]


LIQ_PTS = _liquid()


def _ice_angles():
    """Each molecule's axis points between two of its three ring neighbours (its two hydrogens)."""
    rng = random.Random(9)
    base = ([90, 210, 330], [270, 30, 150])
    return [math.radians(rng.choice(base[s])) for s in ICE_SUB]


ICE_ANG = _ice_angles()
_mr = random.Random(77)
MOL_PH = [(_mr.uniform(0, 6.28), _mr.uniform(0, 6.28), _mr.uniform(0, 6.28), _mr.uniform(-1.6, 1.6),
           _mr.uniform(0, 0.75)) for _ in range(NMOL)]
BONDS = sorted({(min(a, b), max(a, b)) for a in range(NMOL) for b in ICE_NB[a]})


def freeze_k(j, t):
    return kit.ramp(t, T_FRZ0 + MOL_PH[j][4] * 2.0, T_FRZ0 + MOL_PH[j][4] * 2.0 + 1.6)


def mol_state(j, t):
    """(x, z, angle) of molecule j in the tray at time t (x, z offsets from the column's bottom-left)."""
    p1, p2, p3, spin, _ = MOL_PH[j]
    k = freeze_k(j, t)
    jig = 1 - k
    lx = LIQ_PTS[j][0] + 0.035 * math.sin(t * 3.1 + p1) * jig
    lz = LIQ_PTS[j][1] + 0.035 * math.sin(t * 2.7 + p2) * jig
    la = p3 + spin * t
    ia = ICE_ANG[j]
    da = (ia - la + math.pi) % (2 * math.pi) - math.pi
    ix, iz = ICE_PTS[j]
    return kit.lerp(lx, ix, k), kit.lerp(lz, iz, k), la + da * k


def column_k(t):
    return sum(freeze_k(j, t) for j in range(NMOL)) / NMOL


# ---------------- the iceberg: clay blocks flush with the cut plane ----------------
# (x centre, width, z bottom, z top, depth in y)
BERG = [(0.10, 1.50, 0.40, 0.95, 1.6), (0.00, 2.50, 0.90, 1.50, 1.9), (-0.10, 3.20, 1.45, 2.10, 2.1),
        (0.05, 3.50, 2.05, 2.70, 2.2), (0.00, 3.10, 2.65, 3.20, 2.0), (-0.08, 2.30, 3.15, WLI + 0.05, 1.7),
        (-0.05, 1.60, WLI - 0.05, WLI + 0.34, 1.4), (0.12, 0.95, WLI + 0.30, WLI + 0.72, 1.0),
        (0.22, 0.42, WLI + 0.66, WLI + 0.98, 0.6)]


def berg_split():
    above = below = 0.0
    for _, w, z0, z1, _ in BERG:
        above += w * max(0.0, z1 - max(z0, WLI))
        below += w * max(0.0, min(z1, WLI) - z0)
    return above / (above + below)


# ---------------- the fish ----------------
FISH = [  # (centre x, centre z, amplitude, speed, phase, size)
    (0.25, 1.30, 0.95, 0.42, 0.0, 1.0),         # the hero: slows down for the close-up (see HERO_U)
    (-0.55, 0.92, 0.70, 0.55, 2.6, 0.78),
    (0.75, 1.62, 0.55, 0.50, 4.4, 0.70),
]


def _hero_u():
    """The hero's swim phase per frame: its speed eases down for the close-up, so it stays side-on and in frame
    (no turn between 37 s and the end; phase 0 = mid-swim, heading +x, at 41.5 s)."""
    sp = [kit.lerp(FISH[0][3], 0.11, kit.ramp(i / FPS, T_FISH0, T_FISH1)) for i in range(N + 1)]
    u, out = 0.0, []
    for i in range(N + 1):
        out.append(u)
        u += sp[i] / FPS
    ref = out[int(41.5 * FPS)]
    return [x - ref for x in out]


HERO_U = _hero_u()


def fish_phase(f, t):
    if f == 0:
        return HERO_U[min(max(int(round(t * FPS)), 0), N)]
    return FISH[f][3] * t + FISH[f][4]


def fish_state(f, t):
    cx, cz, amp, sp, ph, s = FISH[f]
    if f == 0:
        amp *= 1 - 0.45 * kit.ramp(t, T_FISH0, T_FISH1)
    u = fish_phase(f, t)
    x = cx + amp * math.sin(u)
    vx = amp * sp * math.cos(u)
    z = cz + 0.07 * math.sin(1.7 * t + ph)
    return x, z, vx, s


def build():
    rng = random.Random(35)
    sc, M = kit.start("B")
    box("backdrop", (14, 9.0, 9), (110, 0.4, 30), mat("backdrop", (0.42, 0.33, 0.28)), 0.0)
    water = mat("water", (0.15, 0.40, 0.60))
    deep = mat("deep", (0.10, 0.29, 0.47))
    ice = mat("ice", (0.86, 0.93, 0.95))
    ice_dim = mat("iceDim", (0.70, 0.84, 0.90))
    stone = mat("stone", (0.42, 0.40, 0.38))
    cupm = mat("cup", (0.72, 0.44, 0.30))
    cut = mat("cupCut", (0.86, 0.66, 0.48))
    O = dict(M=M)

    # ======== set 1: the cup ========
    slab_at(M, 0.15, 4.0, 3.0, M["floor"][1])
    x0, x1 = CX - CW / 2, CX + CW / 2
    span_box("cupL", x0, x0 + CT, CY0, CD / 2, TOP, TOP + CH, cupm, 0.05)
    span_box("cupR", x1 - CT, x1, CY0, CD / 2, TOP, TOP + CH, cupm, 0.05)
    span_box("cupB", x0, x1, CD / 2 - CT, CD / 2, TOP, TOP + CH - 0.006, cupm, 0.05)
    span_box("cupF", x0, x1, CY0, CD / 2, TOP, C_FLOOR, cupm, 0.05)
    for xx in (x0 + CT / 2, x1 - CT / 2):                              # cream cut edges
        span_box("cupCut", xx - CT / 2 + 0.01, xx + CT / 2 - 0.01, CY0 - 0.012, CY0 + 0.02, C_FLOOR - 0.005,
                 TOP + CH - 0.02, cut, 0.02)
    span_box("cupCutF", x0 + 0.01, x1 - 0.01, CY0 - 0.012, CY0 + 0.02, TOP + 0.02, C_FLOOR - 0.01, cut, 0.02)
    span_box("cupWater", C_IN_X0 - 0.01, C_IN_X1 + 0.01, CY0 + 0.012, CD / 2 - CT + 0.01, C_FLOOR - 0.01, WLC,
             water, 0.02)
    O["cube"] = box("cube", (CUBE_X, CY0 + CS / 2 - 0.03, CUBE_EQ), (CS, CS, CS), ice, 0.09)
    O["pebble"] = box("pebble", (PEB_X, CY0 + PEB / 2 - 0.03, 1.0), (PEB, PEB * 0.9, PEB * 0.85), stone, 0.12)
    O["drops"] = [kit.ball("drop", (0, 0, 0), 0.05, water, 16) for _ in range(6)]
    O["you"] = kit.person(M, rng, you=True)

    # ======== set 2: the molecule tray ========
    tw = COL_W + 0.9
    slab_at(M, XT, tw + 0.6, 1.8, M["floor"][0])
    board = mat("board", (0.88, 0.80, 0.66))
    span_box("board", XT - tw / 2, XT + tw / 2, 0.40, 0.58, TOP, TOP + H1 + 0.75, board, 0.06)
    for sx in (-1, 1):
        span_box("trayWall", XT + sx * tw / 2 - 0.09, XT + sx * tw / 2 + 0.09, -0.35, 0.58, TOP, TOP + H1 + 0.79,
                 M["shelf"], 0.05)
    col_m = kit.color_mat("column")
    O["column"] = box("column", (XT, 0.32, 0.5), (COL_W + 0.5, 0.12, 1.0), col_m, 0.0)
    span_box("mark0", XT - tw / 2 + 0.05, XT + tw / 2 - 0.05, 0.25, 0.30, COL_Z0 - 0.1 + H0 - 0.02,
             COL_Z0 - 0.1 + H0 + 0.02, M["dark"], 0.01)
    O["mark1"] = box("mark1", (XT, 0.24, 1.0), (tw - 0.1, 0.05, 0.05), M["accent_glow"], 0.01)
    om = mat("oxy", (0.74, 0.25, 0.19))
    hm = mat("hyd", (0.94, 0.92, 0.88))
    mols = []
    for j in range(NMOL):
        parts = [kit.ball("O", (0, 0, 0), 0.105, om, 20)]
        for s in (-1, 1):
            a = math.radians(52.25) * s
            parts.append(kit.ball("H", (0.118 * math.cos(a), 0, -0.118 * math.sin(a)), 0.066, hm, 16))
        mols.append(kit.group("mol", parts))
    O["mols"] = mols
    bondm = mat("bond", (0.86, 0.93, 0.95))
    xo = XT - COL_W / 2
    bonds = []
    for a, b in BONDS:
        pa, pb = ICE_PTS[a], ICE_PTS[b]
        o = stick("bond", (xo + pa[0], MOL_Y + 0.04, COL_Z0 + pa[1]), (xo + pb[0], MOL_Y + 0.04, COL_Z0 + pb[1]),
                  0.022, bondm)
        o["s"] = list(o.scale)
        bonds.append(o)
    O["bonds"] = bonds

    # ======== set 3: the iceberg ========
    slab_at(M, XI, SEA_X1 - SEA_X0 + 0.4, SEA_Y1 - SEA_Y0 + 0.2, M["floor"][1], y=(SEA_Y0 + SEA_Y1) / 2)
    tank = M["baseB"]
    span_box("tankL", XI + SEA_X0 - 0.16, XI + SEA_X0, SEA_Y0, SEA_Y1, TOP, WLI + 0.2, tank, 0.05)
    span_box("tankR", XI + SEA_X1, XI + SEA_X1 + 0.16, SEA_Y0, SEA_Y1, TOP, WLI + 0.2, tank, 0.05)
    span_box("tankB", XI + SEA_X0 - 0.16, XI + SEA_X1 + 0.16, SEA_Y1, SEA_Y1 + 0.16, TOP, WLI + 0.194, tank, 0.05)
    span_box("sea", XI + SEA_X0, XI + SEA_X1, SEA_Y0 + 0.01, SEA_Y1 + 0.01, TOP + 1.7, WLI, water, 0.02)
    span_box("seaDeep", XI + SEA_X0, XI + SEA_X1, SEA_Y0 + 0.01, SEA_Y1 + 0.01, TOP, TOP + 1.72, deep, 0.02)
    brng = random.Random(5)
    for k, (bx, w, z0, z1, dy) in enumerate(BERG):
        m = ice if z1 > WLI + 0.01 else ice_dim
        yf = SEA_Y0 - 0.02 - 0.006 * (k % 2)                           # no two fronts in one plane
        span_box("berg", XI + bx - w / 2, XI + bx + w / 2, yf, yf + dy, z0, z1, m, 0.10)
        if z1 > WLI + 0.01 and k < len(BERG) - 1:                       # snow lumps on the tip
            blob("snow", (XI + bx + brng.uniform(-0.2, 0.2), SEA_Y0 + dy * 0.45, z1 - 0.02),
                 (w * 0.32, dy * 0.3, 0.07), ice, 20)
    boat = [box("hull", (0, 0, 0.06), (1.0, 0.56, 0.24), mat("hull", (0.70, 0.30, 0.20)), 0.09),
            box("hullTop", (0, 0, 0.19), (1.06, 0.62, 0.06), M["baseB"], 0.03)]
    O["boat"] = kit.group("boat", boat)
    O["you2"] = kit.person(M, rng, you=True, marker=False)
    O["you2"]["size"] = 0.9

    # ======== set 4: the lake ========
    slab_at(M, XL, 5.2, LK_Y1 - LK_Y0 + 0.2, M["floor"][1], y=(LK_Y0 + LK_Y1) / 2)
    earth = mat("earth", (0.48, 0.32, 0.20))
    earth2 = mat("earth2", (0.40, 0.26, 0.16))
    snow = mat("snowM", (0.94, 0.94, 0.92))
    span_box("bankL", XL - 2.5, XL + LK_X0, LK_Y0, LK_Y1 + 0.25, TOP, BANK_TOP, earth, 0.06)
    span_box("bankR", XL + LK_X1, XL + 2.5, LK_Y0, LK_Y1 + 0.25, TOP, BANK_TOP, earth, 0.06)
    span_box("lakeBack", XL + LK_X0 - 0.05, XL + LK_X1 + 0.05, LK_Y1, LK_Y1 + 0.25, TOP, BANK_TOP, earth, 0.06)
    span_box("lakeBed", XL + LK_X0 - 0.05, XL + LK_X1 + 0.05, LK_Y0 - 0.004, LK_Y1, TOP, LAKE_FLOOR, earth2, 0.05)
    span_box("stepL", XL + LK_X0 - 0.05, XL + LK_X0 + 0.42, LK_Y0 - 0.009, LK_Y1, TOP, 1.05, earth, 0.06)
    span_box("stepR", XL + LK_X1 - 0.38, XL + LK_X1 + 0.05, LK_Y0 - 0.009, LK_Y1, TOP, 0.85, earth, 0.06)
    span_box("lake", XL + LK_X0, XL + LK_X1, LK_Y0 + 0.012, LK_Y1 + 0.01, LAKE_FLOOR - 0.02, WLL, water, 0.02)
    for xa, xb in ((XL - 2.5, XL + LK_X0), (XL + LK_X1, XL + 2.5)):
        span_box("snow", xa + 0.03, xb - 0.03, LK_Y0 + 0.03, LK_Y1 + 0.22, BANK_TOP - 0.02, BANK_TOP + 0.08, snow,
                 0.05)
    leaf = mat("pine", (0.20, 0.38, 0.26))
    trunk = M["shelf"]
    for tx, ty, s in ((-2.05, 0.55, 1.0), (2.1, 0.3, 0.85), (1.95, 0.9, 1.15)):
        cone("trunk", (XL + tx, ty, BANK_TOP + 0.12 * s), 0.07 * s, 0.07 * s, 0.24 * s, trunk, 10)
        for k, (zz, r) in enumerate(((0.38, 0.36), (0.66, 0.28), (0.90, 0.19))):
            cone("pine", (XL + tx, ty, BANK_TOP + zz * s), r * s, 0.03, 0.42 * s, leaf, 12)
            cone("pineSnow", (XL + tx, ty, BANK_TOP + zz * s + 0.15 * s), r * s * 0.48, 0.02, 0.14 * s, snow, 12)
    weed = mat("weed", (0.30, 0.46, 0.28))
    for wx, h in ((-1.05, 0.55), (-0.85, 0.38), (1.0, 0.48), (0.25, 0.32)):
        box("weed", (XL + wx, LK_Y0 - 0.04, LAKE_FLOOR + h / 2), (0.09, 0.08, h), weed, 0.04)
    for rx, r in ((-0.35, 0.16), (0.55, 0.12)):
        blob("rock", (XL + rx, LK_Y0 - 0.05, LAKE_FLOOR + 0.04), (r * 1.4, 0.09, r), stone, 20)
    O["lakeIce"] = box("lakeIce", (XL, (LK_Y0 + LK_Y1) / 2 - 0.006, WLL), (LK_X1 - LK_X0 + 0.04,
                                                                        LK_Y1 - LK_Y0 + 0.02, 1.0), ice, 0.0)
    fishm = mat("fish", (0.86, 0.48, 0.20))
    fin = mat("fin", (0.74, 0.36, 0.15))
    fishes = []
    for f, (_, _, _, _, _, s) in enumerate(FISH):
        parts = [blob("fBody", (0, 0, 0), (0.30, 0.12, 0.17), fishm),
                 blob("fFin", (0.02, 0, 0.15), (0.10, 0.03, 0.06), fin, 16),
                 blob("fEyeW", (0.19, -0.095, 0.04), (0.045, 0.025, 0.045), M["white"], 16),
                 blob("fEye", (0.205, -0.112, 0.04), (0.024, 0.014, 0.026), M["eye"], 12)]
        tail = kit.group("fTail", [blob("fTailA", (-0.11, 0, 0.06), (0.11, 0.025, 0.07), fin, 16),
                                   blob("fTailB", (-0.11, 0, -0.06), (0.11, 0.025, 0.07), fin, 16)],
                         (-0.27, 0, 0))
        root = kit.group("fish", parts + [tail])
        root.scale = (s, s, s)
        fishes.append(dict(root=root, tail=tail))
    O["fish"] = fishes
    O["you3"] = kit.person(M, rng, you=True, marker=False)

    # ---- light (follows the camera, see pose) ----
    key = M["_key"]
    key.data.energy, key.data.size = 2300, 7.5
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 620, (1.0, 0.92, 0.84), 6.0
    fl = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fl)
    O["fill"] = fl
    return sc, O


# ---------------- per-frame state (pure functions of t) ----------------

def cube_z(t):
    """Cube centre: it starts pushed under the water, pops up, overshoots and bobs to rest."""
    b, w = 1.25, 2 * math.pi * 0.80
    return CUBE_EQ - 0.78 * math.exp(-b * t) * math.cos(w * t - 1.15) + 0.008 * math.sin(t * 2.2)


def submerged(t):
    bottom = cube_z(t) - CS / 2
    return min(max((WLC - bottom) / CS, 0.0), 1.0)


def pebble_z(t):
    z0, z1 = 1.62, C_FLOOR + PEB * 0.85 / 2
    return kit.lerp(z0, z1, kit.ease(t / 1.25))


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]

    # ---- cup ----
    cz = cube_z(t)
    O["cube"].location = (CUBE_X, CY0 + CS / 2 - 0.03, cz)
    O["cube"].rotation_euler = (0, 0.03 * math.exp(-t) * math.sin(t * 4.0), 0)
    O["pebble"].location = (PEB_X, CY0 + PEB / 2 - 0.03, pebble_z(t))
    O["pebble"].rotation_euler = (0, 0.25 * (1 - kit.ease(t / 1.25)), 0.2)
    # the cube breaks the surface at the top of its first jump: a few drops fly
    tb = 0.42
    for k, o in enumerate(O["drops"]):
        u = t - tb - 0.03 * k
        if 0 < u < 0.62:
            a = -1.0 + 2.0 * k / 5
            vx, vz = 0.55 * a, 2.1 - 0.25 * abs(a)
            o.location = (CUBE_X + 0.25 * a + vx * u, CY0 + 0.25 + 0.08 * k, WLC + vz * u - 5.5 * u * u)
            s = 1.0 if o.location.z > WLC - 0.02 else 0.0
            o.scale = (s, s, s)
        else:
            o.scale = (0, 0, 0)
    surprised = kit.ramp(t, 0.5, 0.8) * (1 - kit.ramp(t, 3.6, 4.0))
    kit.pose_person(O["you"], (YOU_C[0], YOU_C[1], TOP), (0.85, -0.5), False, t, 1.0, arms_up=surprised > 0.5)

    # ---- molecule tray ----
    xo = XT - COL_W / 2
    for j, g in enumerate(O["mols"]):
        x, z, a = mol_state(j, t)
        g.location = (xo + x, MOL_Y, COL_Z0 + z)
        g.rotation_euler = (0, -a, 0)
    ck = column_k(t)
    hcol = kit.lerp(H0, H1, ck)
    col = O["column"]
    col.scale = (1, 1, hcol)
    col.location = (XT, 0.32, COL_Z0 - 0.1 + hcol / 2)
    c_liq, c_ice = V((0.15, 0.40, 0.60)), V((0.80, 0.90, 0.94))
    c = c_liq.lerp(c_ice, ck)
    col.color = (c.x, c.y, c.z, 1)
    O["mark1"].location = (XT, 0.24, COL_Z0 - 0.1 + hcol)
    for k, (a, b) in enumerate(BONDS):
        kb = min(freeze_k(a, t), freeze_k(b, t))
        s = kit.ramp(kb, 0.85, 1.0)
        o = O["bonds"][k]
        o.scale = (s * o["s"][0], s * o["s"][1], o["s"][2]) if s > 0 else (0, 0, 0)

    # ---- iceberg ----
    bob = 0.025 * math.sin(t * 1.9)
    O["boat"].location = (XI + BOAT_X, -0.45, WLI - 0.12 + bob)
    O["boat"].rotation_euler = (0.04 * math.sin(t * 1.5), 0.03 * math.sin(t * 1.9 + 1), 0)
    look_up = kit.ramp(t, T_PAN2B, T_PAN2B + 0.8) * (1 - kit.ramp(t, T_REV0 + 1.0, T_REV0 + 1.6))
    wow = kit.ramp(t, T_REV1 - 0.4, T_REV1) * (1 - kit.ramp(t, T_REV1 + 2.4, T_REV1 + 2.8))
    kit.pose_person(O["you2"], (XI + BOAT_X - 0.05, -0.45, WLI + 0.1 + bob), (0.9, -0.45), False, t, 1.0,
                    arms_up=wow > 0.5, tilt=(-0.12 * look_up, 0))

    # ---- lake ----
    th = ICE_MAX * kit.ease((t - T_ICE0) / (T_ICE1 - T_ICE0)) if t > T_ICE0 else 0.0
    li = O["lakeIce"]
    if th > 0.004:
        li.scale = (1, 1, th + 0.04)
        li.location.z = WLL + 0.04 - (th + 0.04) / 2
    else:
        li.scale = (0, 0, 0)
    for f, fd in enumerate(O["fish"]):
        x, z, vx, s = fish_state(f, t)
        u = fish_phase(f, t)
        sgn = max(-1.0, min(1.0, math.cos(u) / 0.3))                  # turns quickly at the ends of its swim
        fd["root"].location = (XL + x, LK_Y0 - 0.16 * s - 0.04 - 0.17 * (f == 1), z)   # fish 1 passes in front
        fd["root"].rotation_euler = (0, 0, -math.pi / 2 + math.pi / 2 * sgn)
        fd["tail"].rotation_euler = (0, 0, 0.35 * math.sin(t * 7.0 + f * 2.0))
    wk = kit.ramp(t, T_WALK0, T_WALK1)
    yx = kit.lerp(YOU_L0[0], YOU_L1[0], wk)
    ground = BANK_TOP + 0.08 if yx < LK_X0 - 0.05 else WLL + 0.04
    if LK_X0 - 0.3 < yx < LK_X0 + 0.15:                              # a little step down onto the ice
        u = (yx - (LK_X0 - 0.3)) / 0.45
        ground = kit.lerp(BANK_TOP + 0.08, WLL + 0.04, kit.smooth(u)) + 0.12 * math.sin(math.pi * u)
    walking = T_WALK0 < t < T_WALK1
    head = (1.0, -0.25) if walking else (0.45, -0.9)
    kit.pose_person(O["you3"], (XL + yx, YOU_L1[1], ground), head, walking, t, 1.0)

    # ---- camera: chained moves, one at a time ----
    P_CUP = (V((0.12, -0.9, 1.50)), 5.6, 11.0)
    P_TRAY = (V((XT, 0.1, COL_Z0 + H1 / 2 + 0.35)), 6.6, 5.0)
    P_TIP = (V((XI - 0.85, -0.6, WLI + 0.5)), 5.2, 9.0)
    P_BERG = (V((XI - 0.3, -1.0, 2.75)), 7.9, 6.0)
    P_LAKE = (V((XL - 0.45, -1.2, 2.3)), 6.6, 9.0)
    fx, fz, _, _ = fish_state(0, T_FISH1)
    P_FISH = (V((XL + fx * 0.6, -1.3, fz - 0.05)), 3.1, 6.0)
    tg, fh, el = P_CUP
    fh *= 1 - 0.06 * kit.ramp(t, 0.0, T_PAN1)                          # a slow creep in the hook
    for (pt, f, e), (a, b) in ((P_TRAY, (T_PAN1, T_PAN1B)), (P_TIP, (T_PAN2, T_PAN2B)),
                               (P_BERG, (T_REV0, T_REV1)), (P_LAKE, (T_PAN3, T_PAN3B)),
                               (P_FISH, (T_FISH0, T_FISH1))):
        k = kit.ramp(t, a, b)
        tg, fh, el = tg.lerp(pt, k), kit.lerp(fh, f, k), kit.lerp(el, e, k)
    fh *= 1 + 0.03 * kit.ramp(t, T_FISH1, END)
    dist = 40.0
    kit.aim(M, tg, az=-90, el=el, dist=dist, lens=36.0 * dist / fh, focus=tg)
    M["_cam"].data.dof.aperture_fstop = 2.4 if fh > 5 else 1.6
    key = M["_key"]
    key.location = tg + V((-8.5, -11.0, 13.0))
    key.rotation_euler = (tg + V((0, 0.3, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    fl = O["fill"]
    fl.location = tg + V((7.0, -12.0, 5.0))
    fl.rotation_euler = (tg - fl.location).to_track_quat("-Z", "Y").to_euler()

    # ---- labels ----
    f0 = fish_state(0, t)
    return {"pts": {"you": (YOU_C[0], YOU_C[1], TOP + 1.95),
                    "cube": (CUBE_X, CY0, cz + CS / 2 + 0.25), "pebble": (PEB_X, CY0, pebble_z(t) + 0.45),
                    "water": (C_IN_X0 + 0.45, CY0, C_FLOOR + 0.9),
                    "liq": (XT, 0.1, COL_Z0 + H0 * 0.5), "mark0": (XT - COL_W / 2 - 0.05, 0.25, COL_Z0 - 0.1 + H0),
                    "mark1": (XT, 0.24, COL_Z0 - 0.1 + hcol + 0.22),
                    "tip": (XI + 0.2, SEA_Y0, WLI + 1.15), "under": (XI - 0.05, SEA_Y0, 1.9),
                    "you2": (XI + BOAT_X, -0.45, WLI + 1.4),
                    "lakeIce": (XL + 0.35, LK_Y0, WLL + 0.05 - th / 2), "lakeWater": (XL + 0.0, LK_Y0, 1.75),
                    "fish": (XL + f0[0], LK_Y0 - 0.2, f0[1] - 0.27),
                    "you3": (XL + yx, YOU_L1[1], ground + 1.45)},
            "sub": round(submerged(t), 4), "col": round(ck, 4), "ice": round(th / ICE_MAX, 4),
            "berg_above": round(berg_split(), 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

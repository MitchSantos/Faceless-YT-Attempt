"""CuboLab: "Quanto DNA cabe numa célula?" (a clay cell sits on a 2 m pillar; its nucleus is a ball of teal yarn and
the DNA unspools down the front of the pillar, beside VOCÊ, until it touches the desk; then a tennis ball swallows the
thread from a big spool).

Facts shown (all "cerca de"): each cell holds about 2 m of DNA, packed into a nucleus about 6 micrômetros
(0,006 mm) wide; if the nucleus were a tennis ball, that would be like packing about 20 km of thread into it; you
have trillions of cells.
Scale: the cell, the yarn and the thread's thickness are enlarged (the overlay says so). The thread's LENGTH is drawn
to the same scale as VOCÊ (1,7 m tall): the pillar is exactly 2 m, and the counter is the length of thread hanging
below the pillar top, so it reads 2 m when the tip touches the desk. The tennis ball and spool are a symbol.
Everything is a pure function of the frame index (paths and the drop curve are precomputed at import).
    python tools/explainer/dna.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- facts / scale ----
DNA_M = 2.0
YOU_S = 1.3
YOU_H = 1.115 * YOU_S                    # VOCÊ's height in units = 1,7 m
U = YOU_H / 1.7                          # units per metre
G = 0.03                                 # floor top
HC = G + DNA_M * U                       # pillar top: exactly 2 m above the desk

# ---- timing (keep in step with dna_overlay.py) ----
T_TB = 27.0                              # the tennis ball pops in
T_TH0, T_TH1 = 28.6, 29.4                # the thread grows from the spool to the ball
T_SL0, T_SL1 = 29.4, 34.4                # the slurp: 0 -> 20 km
T_WALK0, T_WALK1 = 25.4, 27.4            # VOCÊ walks to the ball
T_ANS, T_CELLS, T_CARD = 35.6, 37.8, 40.0
# hanging length in metres (keys, eased between, then a 9-frame average)
DROP = [(0.0, 0.36), (2.4, 0.46), (8.6, 0.56), (10.8, 0.63), (13.6, 1.0), (16.6, 1.45), (19.6, 1.85), (21.5, 2.0)]

# ---- layout (x across, y into the screen, z up) ----
XC, YC, PW = -0.6, 0.4, 0.74             # pillar centre and width
CELL_C, CELL_R = (XC, YC + 0.05, HC + 0.62), (0.84, 0.72, 0.66)
YR = 0.30                                # yarn ball (nucleus) radius
YARN_C = (XC, YC - 0.55, HC + YR)
EX = (XC, YC - 0.55, HC)                 # where the DNA leaves the nucleus
HR, PITCH, RUNG_DS = 0.062, 0.48, 0.045  # helix radius, one turn, rung spacing
LTOT = HC - G
YOU0 = (XC + 1.0, YC - 0.25)
TB_R, TB = 0.40, (2.25, -0.25)           # the tennis ball
SP = (3.05, 1.75)                        # the spool
SP_H, SP_R0, SP_R1 = 0.62, 0.40, 0.15
YOU1 = (TB[0] - 0.95, TB[1] + 0.05)

# camera views: (centre x, centre y, centre z, frame height, elevation)
HOOK = (XC + 0.42, YC, 1.98, 4.3, 9.0)
WIDE = (XC + 0.55, YC, 1.6, 5.9, 11.0)
NUC = (XC + 0.1, YC - 0.5, 2.05, 3.1, 10.0)
DROPV = (XC + 0.5, YC, 1.55, 6.2, 11.0)
TEN = (2.3, 0.5, 0.72, 5.4, 24.0)
WIDE2 = (0.95, 0.4, 1.4, 9.4, 16.0)
CARDV = (0.95, 0.4, 0.85, 9.8, 16.0)
CAM = [(2.6, 4.2, WIDE), (6.0, 7.4, NUC), (10.0, 11.4, DROPV), (25.4, 27.2, TEN), (35.0, 36.6, WIDE2),
       (39.4, 40.6, CARDV)]


def _drop_raw(t):
    if t <= DROP[0][0]:
        return DROP[0][1]
    for (t0, a), (t1, b) in zip(DROP, DROP[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return a + (b - a) * k
    return DROP[-1][1]


def _drop_track():
    raw = [_drop_raw(i / FPS) for i in range(-6, N + 7)]
    out = []
    for i in range(N):
        w = raw[i:i + 13]
        out.append(sum(w) / len(w))
    out = [min(v, DNA_M) for v in out]
    return out


DROP_M = _drop_track()


def _catmull(P, n_per=24):
    out = []
    P = [V(p) for p in P]
    P = [P[0]] + P + [P[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n_per):
            u = k / n_per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    out.append(P[-2])
    return out


def _resample(pts, step):
    """Even spacing along a polyline; returns (points, total length)."""
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + (b - a).length)
    L = d[-1]
    n = max(2, int(L / step) + 1)
    out, j = [], 0
    for k in range(n):
        s = L * k / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        u = (s - d[j]) / max(d[j + 1] - d[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], u))
    return out, L


SLURP_ZT = G + 0.035
SLURP, SLURP_L = _resample(_catmull([
    (SP[0], SP[1] - 0.05, 0.36), (SP[0] - 0.12, SP[1] - 0.62, 0.12), (SP[0] - 0.35, SP[1] - 0.95, SLURP_ZT),
    (SP[0] + 0.25, SP[1] - 1.45, SLURP_ZT), (SP[0] - 0.05, SP[1] - 1.95, SLURP_ZT), (TB[0] + 0.62, TB[1] + 0.42, SLURP_ZT),
    (TB[0] + 0.30, TB[1] + 0.18, 0.22), (TB[0], TB[1], G + TB_R)]), 0.02)


def slurp_at(s):
    s = min(max(s, 0.0), SLURP_L)
    k = s / SLURP_L * (len(SLURP) - 1)
    j = min(int(k), len(SLURP) - 2)
    return SLURP[j].lerp(SLURP[j + 1], k - j)


# ---- helpers ----
def tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, 3
    cu.use_fill_caps = True
    cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = "SPLINE"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (c[0], c[1], c[2], 1.0)
    sp.use_smooth = True
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    cu.materials.append(m)
    return o


def blob(name, loc, radii, m, seg=32):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def torus(name, loc, R, r, m, rot):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=10,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def build():
    rng = random.Random(55)
    sc, M = kit.start("B")
    dna_m = mat("dna", (0.05, 0.72, 0.68), emit=(0.05, 0.72, 0.68), strength=0.9)
    yarn_m = mat("yarn", (0.04, 0.60, 0.57), emit=(0.05, 0.72, 0.68), strength=0.35)
    nuc_m = mat("nucleus", (0.40, 0.28, 0.48))
    cell_m = mat("cell", (0.90, 0.66, 0.60))
    cyto_m = mat("cyto", (0.74, 0.46, 0.44))
    bump_m = mat("organelle", (0.80, 0.52, 0.40))
    pillar_m = mat("pillar", (0.86, 0.78, 0.62))
    tick_m = mat("tick", (0.36, 0.24, 0.16))
    rung_ms = [mat("rungA", (0.93, 0.86, 0.70)), mat("rungB", (0.88, 0.62, 0.22)), mat("rungC", (0.84, 0.44, 0.36)),
               mat("rungD", (0.56, 0.68, 0.44))]
    tennis_m = mat("tennis", (0.74, 0.76, 0.30))
    seam_m = mat("seam", (0.95, 0.93, 0.86))
    spool_m = mat("spool", (0.62, 0.42, 0.26))

    # base and far wall
    box("base", (1.2, 0.6, -0.36), (6.9, 4.8, 0.5), M["baseA"], 0.08)
    box("rim", (1.2, 0.6, -0.07), (6.72, 4.62, 0.12), M["baseB"], 0.04)
    box("top", (1.2, 0.6, 0.0), (6.6, 4.5, 0.06), M["floor"][0], 0.02)
    box("backwall", (0, 7.0, 10), (80, 0.4, 30), mat("backwall", (0.30, 0.40, 0.40)), 0.0)

    # the 2 m pillar with a ruler down its front-left edge (a tick every 0,5 m)
    box("pillar", (XC, YC, (G + HC) / 2), (PW, PW, HC - G), pillar_m, 0.05)
    box("cap", (XC, YC, HC - 0.03), (PW + 0.08, PW + 0.08, 0.08), M["baseB"], 0.03)
    box("foot", (XC, YC, G + 0.05), (PW + 0.1, PW + 0.1, 0.1), M["baseB"], 0.03)
    for k in range(1, 4):
        z = G + k * 0.5 * U
        big = k == 2
        box("tick", (XC - PW / 2 + (0.11 if big else 0.08), YC - PW / 2 - 0.01, z), (0.22 if big else 0.14, 0.03, 0.035),
            tick_m, 0.01)

    # the cell (enlarged): a soft pink blob sitting on the pillar, a darker rim around the nucleus, a few bumps
    blob("cell", CELL_C, CELL_R, cell_m, 56)
    rim = torus("cytoRim", (XC, YARN_C[1] + 0.13, YARN_C[2] + 0.02), YR + 0.03, 0.055, cyto_m, (math.pi / 2 + 0.25, 0, 0))
    rim.scale = (1, 1, 1)
    for (u, w, r) in ((0.55, 0.35, 0.10), (-0.6, 0.2, 0.12), (0.35, 0.72, 0.09), (-0.3, 0.75, 0.08), (0.75, -0.1, 0.09)):
        y = -math.sqrt(max(0.0, 1 - u * u - w * w))
        o = kit.ball("organelle", (CELL_C[0] + CELL_R[0] * u * 0.97, CELL_C[1] + CELL_R[1] * y * 0.97,
                                   CELL_C[2] + CELL_R[2] * w * 0.97), r, bump_m, 20)
        o.scale = (1.3, 0.7, 0.9)

    # the nucleus: a purple core wrapped in teal yarn (it rolls as the thread is pulled)
    parts = [kit.ball("nucCore", (0, 0, 0), YR * 0.9, nuc_m, 40)]
    yr = random.Random(9)
    for k in range(15):
        rot = (yr.uniform(0, math.pi), yr.uniform(0, math.pi), yr.uniform(0, math.pi))
        parts.append(torus("yarn", (0, 0, 0), YR * yr.uniform(0.86, 0.95), 0.028, yarn_m, rot))
    yarn = kit.group("yarnG", parts, YARN_C)

    # the DNA: two strands (a double helix) hanging from the nucleus, with base-pair rungs
    n = int(LTOT / 0.012) + 1
    strands = []
    for ph in (0.0, math.pi):
        pts = []
        for k in range(n):
            s = LTOT * k / (n - 1)
            a = 2 * math.pi * s / PITCH + ph
            pts.append((HR * math.cos(a), HR * math.sin(a), -s))
        strands.append(tube("strand", pts, 0.019, dna_m))
    rungs = []
    for j in range(int(LTOT / RUNG_DS)):
        s = (j + 0.6) * RUNG_DS
        a = 2 * math.pi * s / PITCH
        o = kit.cyl("rung", (0, 0, -s), 0.012, 2 * HR, rung_ms[j % 4], 10, rot=(0, math.pi / 2, a), smooth_shade=False)
        rungs.append((s, o))
    tip = kit.ball("tip", (0, 0, 0), 0.075, dna_m, 24)
    helix = kit.group("helix", strands + [o for _, o in rungs] + [tip], EX)

    # the tennis ball (enlarged) with its seam
    tball = kit.ball("tennis", (0, 0, 0), TB_R, tennis_m, 48)
    seam = []
    for k in range(121):
        u = 2 * math.pi * k / 120
        v = V((math.cos(u) + 0.38 * math.cos(3 * u), math.sin(u) - 0.38 * math.sin(3 * u), 0.95 * math.sin(2 * u)))
        v = v.normalized() * (TB_R + 0.004)
        seam.append(tuple(v))
    s_o = tube("seam", seam, 0.022, seam_m)
    tennis = kit.group("tennisG", [tball, s_o], (TB[0], TB[1], G + TB_R))
    tennis.scale = (0, 0, 0)

    # the spool of "20 km" of thread, and the thread it feeds into the ball
    kit.cyl("spoolFoot", (SP[0], SP[1], G + 0.04), SP_R0 + 0.06, 0.08, spool_m, 40)
    kit.cyl("spoolCore", (SP[0], SP[1], G + 0.4), 0.11, SP_H + 0.1, spool_m, 24)
    kit.cyl("spoolTop", (SP[0], SP[1], G + 0.08 + SP_H + 0.04), SP_R0 + 0.06, 0.08, spool_m, 40)
    wound = [kit.cyl("wound", (0, 0, 0), 1.0, SP_H, yarn_m, 40, smooth_shade=False)]
    for p in wound[0].data.polygons:
        p.use_smooth = True
    for k in range(8):
        a = 2 * math.pi * k / 8
        o = box("ridge", (math.cos(a), math.sin(a), 0), (0.05, 0.05, SP_H * 0.92), mat("ridge", (0.03, 0.42, 0.40)), 0.02)
        o.scale = (1, 1, 1)
        wound.append(o)
    wound_g = kit.group("woundG", wound, (SP[0], SP[1], G + 0.08 + SP_H / 2))
    feed = tube("feed", [tuple(p) for p in SLURP], 0.032, dna_m)
    beads = [kit.ball("bead", (0, 0, 0), 0.046, M["white"], 16) for _ in range(14)]

    # trillions of cells (a symbolic sprinkle at the end)
    crng = random.Random(77)
    cells = []
    for j in range(30):
        x = -1.5 + 5.0 * (j + crng.uniform(0.1, 0.9)) / 30
        y = crng.uniform(-1.45, -0.95)
        if abs(x - TB[0]) < 0.5:
            y -= 0.15
        r = crng.uniform(0.08, 0.12)
        c = blob("tinyCell", (0, 0, 0), (r, r * 0.9, r * 0.8), cell_m, 20)
        nn = kit.ball("tinyNuc", (0.0, -r * 0.55, r * 0.15), r * 0.42, nuc_m, 14)
        g = kit.group("tiny", [c, nn], (x, y, G + r * 0.75))
        g.rotation_euler.z = crng.uniform(-0.5, 0.5)
        g.scale = (0, 0, 0)
        cells.append(g)

    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S

    key = M["_key"]
    key.location = (-8, -12, 15)
    key.data.energy, key.data.size = 3000, 8.0
    key.rotation_euler = (V((0.5, 0.4, 1.2)) - key.location).to_track_quat("-Z", "Y").to_euler()
    dl = bpy.data.lights.new("fill", "AREA")
    dl.energy, dl.color, dl.size = 700, (1.0, 0.9, 0.8), 6.0
    o = bpy.data.objects.new("fill", dl)
    sc.collection.objects.link(o)
    o.location = (7.0, -11, 3.0)
    o.rotation_euler = (V((1.0, 0.4, 1.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, yarn=yarn, helix=helix, strands=strands, rungs=rungs, tip=tip, tennis=tennis,
                    wound=wound_g, feed=feed, beads=beads, cells=cells)


def cam_view(t):
    cur = HOOK
    for t0, t1, v in CAM:
        k = kit.ramp(t, t0, t1)
        if k > 0:
            cur = tuple(kit.lerp(a, b, k) for a, b in zip(cur, v))
    return cur


def slurp_frac(t):
    return kit.ramp(t, T_SL0, T_SL1)


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]

    # the hanging DNA
    Lm = DROP_M[i]
    L = Lm * U
    f = min(L / LTOT, 1.0)
    for o in O["strands"]:
        o.data.bevel_factor_end = f
    for s, o in O["rungs"]:
        k = kit.smooth((L - s - 0.01) / 0.03)
        o.scale = (k, k, k) if k > 0.01 else (0, 0, 0)
    O["tip"].location = (0, 0, -L)
    O["helix"].rotation_euler = (0, 0, 1.1 * t + 2.2 * L)
    O["yarn"].rotation_euler = (-L / YR * 0.6, 0.15 * math.sin(t * 0.9), 0.0)
    w = 1 + 0.012 * math.sin(t * 2.2)
    O["yarn"].scale = (w, w, w)

    # the tennis ball, the spool and the thread between them
    tb = kit.pop(t, T_TB, 0.4)
    sf = slurp_frac(t)
    wob = 0.06 * math.sin(t * 9.0) * kit.ramp(t, T_SL0, T_SL0 + 0.3) * (1 - kit.ramp(t, T_SL1 - 0.3, T_SL1))
    O["tennis"].scale = (tb * (1 + wob), tb * (1 + wob), tb * (1 - wob)) if tb > 0.01 else (0, 0, 0)
    O["tennis"].location.z = G + TB_R * max(tb, 0.01) * (1 - wob)
    O["tennis"].rotation_euler = (0.3, 0.2, 0.6 + 1.5 * sf)
    rw = kit.lerp(SP_R0, SP_R1, sf)
    O["wound"].scale = (rw, rw, 1.0)
    for o in O["wound"].children:
        if o.name.startswith("ridge"):
            o.scale = (1.0 / rw, 1.0 / rw, 1.0)
    pulled = sf * SLURP_L * 1.6
    O["wound"].rotation_euler.z = -pulled / 0.28
    g = kit.ramp(t, T_TH0, T_TH1)
    O["feed"].data.bevel_factor_end = g
    O["feed"].hide_render = g < 0.01
    nb = len(O["beads"])
    for j, o in enumerate(O["beads"]):
        if g < 0.999:
            o.scale = (0, 0, 0)
            continue
        s = (j / nb * SLURP_L + pulled) % SLURP_L
        k = kit.smooth(s / 0.25) * kit.smooth((SLURP_L - s) / 0.35)
        o.location = tuple(slurp_at(s))
        o.scale = (k, k, k) if k > 0.01 else (0, 0, 0)

    # trillions of cells, popping in a wave
    for j, o in enumerate(O["cells"]):
        k = kit.pop(t, T_CELLS + j * 0.045, 0.3)
        o.scale = (k, k, k) if k > 0.01 else (0, 0, 0)

    # VOCÊ: startled, looks up at the thread, walks to the ball, cheers at the answer
    wk = kit.ramp(t, T_WALK0, T_WALK1)
    yx, yy = kit.lerp(YOU0[0], YOU1[0], wk), kit.lerp(YOU0[1], YOU1[1], wk)
    walking = T_WALK0 + 0.1 < t < T_WALK1 - 0.1
    if walking:
        hd = (YOU1[0] - YOU0[0], YOU1[1] - YOU0[1])
    elif t < T_WALK0:
        a = math.radians(-90 - 40)                      # three-quarter turn towards the pillar
        hd = (math.cos(a), math.sin(a))
    elif t < T_ANS - 0.6:
        a = math.radians(-90 + 45)                      # towards the tennis ball
        hd = (math.cos(a), math.sin(a))
    else:
        hd = (0.0, -1.0)
    hop = 0.0
    if t < 0.6:
        hop += 0.12 * math.sin(math.pi * t / 0.6)
    for t0, hh in ((21.6, 0.14), (22.15, 0.10), (T_ANS, 0.16), (T_ANS + 0.55, 0.14), (T_ANS + 1.1, 0.1)):
        if t0 <= t <= t0 + 0.5:
            hop += hh * math.sin(math.pi * (t - t0) / 0.5)
    look_up = 0.0 if walking else (1 - kit.ramp(t, 23.8, 24.6)) * (1 - kit.ramp(t, 4.0, 5.0) * (1 - kit.ramp(t, 10.6, 11.4)))
    arms = t < 1.6 or 21.6 <= t < 22.9 or T_ANS <= t < T_ANS + 1.7
    kit.pose_person(you, (yx, yy, G + hop), hd, walking, t, 1.0, arms_up=arms, tilt=(-0.16 * look_up, 0.0))
    ar = you["parts"]["arrow"]
    ar.scale = (0.72, 0.72, 0.72)
    ar.location.z = 1.5 + 0.04 * math.sin(t * 5.0)

    # camera: a chain of eased moves
    cx, cy, cz, fh, el = cam_view(t)
    kit.aim(M, (cx, cy, cz), az=-90, el=el, dist=40.0, lens=36.0 * 40.0 / fh, focus=(cx, cy - 0.3, cz))
    M["_cam"].data.dof.aperture_fstop = 1.4

    tipz = HC - L
    return {"pts": {"you": (yx, yy, G + hop + 1.78 * YOU_S), "tip": (EX[0] + 0.12, EX[1], tipz),
                    "tipL": (EX[0] - 0.12, EX[1], tipz),
                    "yarn": (YARN_C[0], YARN_C[1], YARN_C[2] + YR + 0.05), "yarnR": (YARN_C[0] + 0.55, YARN_C[1], YARN_C[2]),
                    "dna": (EX[0] + 0.1, EX[1], HC - min(L, 0.6) * 0.5),
                    "cell": (CELL_C[0], CELL_C[1], CELL_C[2] + CELL_R[2] + 0.05),
                    "m1": (XC - PW / 2 - 0.05, YC - PW / 2, G + U), "m2": (XC - PW / 2 - 0.05, YC - PW / 2, HC),
                    "m0": (XC - PW / 2 - 0.05, YC - PW / 2, G),
                    "ball": (TB[0], TB[1] - TB_R, G), "spool": (SP[0], SP[1], G + SP_H + 0.3),
                    "feed": tuple(slurp_at(SLURP_L * 0.55))},
            "m": round(Lm, 4), "km": round(20.0 * sf, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

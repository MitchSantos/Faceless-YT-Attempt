"""CuboLab: "Arroz no tabuleiro: quanto dá?" (the old rice-and-chessboard puzzle on a giant clay board).

Facts shown: 1 grain of rice on square 1, doubling on each of the 64 squares, so square n holds 2^(n-1) grains:
square 10: 512, square 20: 524,288, square 32 (half the board): about 2.1 billion, square 64 alone: about 9.2
quintillion. The whole board: 2^64 - 1 = 18,446,744,073,709,551,615 grains (about 18 quintillion); at about 25 mg
a grain that is about 460 billion tonnes, more than 500 years of the whole world's rice harvest.
The piles are a toy picture, not to scale with each other: squares 1-8 are counted grains (oversized), then
mounds, a sack for square 20, a truck-sized heap for square 32, and from square 33 on the piles outgrow the
model and spill onto the desk (their drawn size grows ever more slowly, the counter keeps the real number).
The hook is a flash-forward to the full board; it cuts back to the single grain. Everything is a pure function
of the frame index; grain layouts are planned at import from seeded RNGs.
    python tools/explainer/xadrez.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
bpy = kit.bpy

# ---- timing (keep in step with xadrez_overlay.py) ----
T_CUT = 3.0                               # the hook (the full board) cuts back to square 1
T_ANS, T_CARD = 37.2, 42.0
ROWS = [(2, 8, 4.0, 1.0), (9, 16, 11.4, 0.5), (17, 20, 15.6, 0.57), (21, 32, 19.6, 0.42), (33, 64, 27.4, 0.225)]


def _fills():
    f = {1: 0.0}
    for n0, n1, t0, dt in ROWS:
        for n in range(n0, n1 + 1):
            f[n] = t0 + (n - n0) * dt
    return f


FILL = _fills()                           # the time square n gets its rice
T_TRUCK0, T_TRUCK1 = 22.6, 24.0           # the truck drives in before square 32

# ---- layout ----
Q = 1.0                                   # square size; VOCÊ is about one square tall
BOARD_Z = 0.06                            # top of the squares
YF = -4.62                                # the lane in front of the board where VOCÊ walks
BX0, BX1, BY0, BY1 = -4.7, 4.7, -6.3, 4.7  # the model's base
TRUCK_Y, TRUCK_X = -5.35, 2.35
AZ = -90.0


def sq_xy(n):
    """Centre of square n (1..64): row by row from the near left corner, left to right."""
    r, c = divmod(n - 1, 8)
    return (-3.5 + c) * Q, (-3.5 + r) * Q


def pile_shape(n):
    """(height, x radius, y radius, y shift) of the drawn heap on square n (n >= 9, not 20)."""
    if n <= 19:
        h = 0.2 * 2.25 ** ((n - 9) / 10)
        r = h * (1.9 - 0.07 * (n - 9))
        return h, r, r, 0.0
    if n <= 32:
        h = 0.55 * (2.4 / 0.55) ** ((n - 21) / 11)
        r = 1.15 * h
        return h, r, r, max(0.0, r - 0.5)             # it grows backwards, so the front rows stay visible
    x = 2.4 * 2 ** ((n - 32) / 5.3)
    h = x if x < 6 else 6 + 14 * (1 - math.exp(-(x - 6) / 14))
    rx, ry = 0.9 * h, 1.1 * h
    return h, rx, ry, max(0.0, ry - 1.2)


# ---- the counted grains of squares 1..8 (planned once, deterministically) ----
GL = 0.13                                 # drawn grain length (oversized)


def _grains():
    rng = random.Random(64)
    out = []                              # (square, x, y, z, rot_z, tilt, delay)
    for n in range(1, 9):
        c = 2 ** (n - 1)
        cx, cy = sq_xy(n)
        if n == 1:
            out.append((1, cx, cy, BOARD_Z + 0.023, 0.5, 0.0, 0.0))
            continue
        if c <= 32:
            R = 0.07 + 0.066 * math.sqrt(c)
            pts = []
            tries = 0
            while len(pts) < c:
                tries += 1
                a, rr = rng.uniform(0, 2 * math.pi), R * math.sqrt(rng.random())
                p = (cx + rr * math.cos(a), cy + rr * math.sin(a))
                if tries < 4000 and any(math.dist(p, q) < 0.1 for q in pts):
                    continue
                pts.append(p)
            for k, (x, y) in enumerate(pts):
                out.append((n, x, y, BOARD_Z + 0.023, rng.uniform(0, math.pi), rng.uniform(-0.15, 0.15),
                            0.45 * k / c))
        else:                             # a little heap of grains
            R, H = (0.30, 0.13) if n == 7 else (0.38, 0.18)
            for k in range(c):
                a, rr = rng.uniform(0, 2 * math.pi), R * math.sqrt(rng.random())
                top = H * (1 - rr / R)
                z = BOARD_Z + 0.023 + top * math.sqrt(rng.random())
                out.append((n, cx + rr * math.cos(a), cy + rr * math.sin(a), z, rng.uniform(0, math.pi),
                            rng.uniform(-0.5, 0.5), 0.6 * (z - BOARD_Z) / (H + 0.02) + 0.1 * rng.random()))
    return out


GRAINS = _grains()
PILES = [n for n in range(9, 65) if n != 20]

# ---- VOCÊ's walk (raw keys, then smoothed like buraco.py's fall) ----
# Along row 1 VOCÊ walks on row 2 (still empty), just behind the square being filled, so the grains in front
# stay in view; then steps down to the front lane and walks back to the left for the rest of the video.
X_HOOK = -2.2
Y2 = -2.5
WALK = [(T_CUT, -3.05, Y2), (3.6, -3.05, Y2), (10.2, 3.45, Y2), (10.6, 4.15, -3.0), (11.3, 4.15, YF),
        (11.7, 4.15, YF), (15.7, X_HOOK, YF), (END + 1, X_HOOK, YF)]


def _raw(t):
    for (t0, a, c), (t1, b, e) in zip(WALK, WALK[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return a + (b - a) * u, c + (e - c) * u
    return WALK[-1][1:]


def _path():
    i0 = int(math.ceil(T_CUT * FPS))
    raw = [_raw(max(i / FPS, T_CUT)) for i in range(N + 40)]
    for _ in range(2):
        raw = [tuple(sum(raw[min(max(j, i0), len(raw) - 1)][a] for j in range(i - 8, i + 9)) / 17 for a in (0, 1))
               for i in range(len(raw))]
    return raw


PATH = _path()


def you_xy(i):
    return (X_HOOK, YF) if i / FPS < T_CUT else PATH[i]


def rice_mat():
    m = mat("rice", (0.93, 0.90, 0.82))
    nt = m.node_tree
    new, link = nt.nodes.new, nt.links.new
    geo = new("ShaderNodeNewGeometry")
    noise = next(n for n in nt.nodes if n.type == "TEX_NOISE")
    link(geo.outputs["Position"], noise.inputs["Vector"])      # the clay does not slide when a pile grows
    vor = new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 26.0
    link(geo.outputs["Position"], vor.inputs["Vector"])
    bump = new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.02
    link(vor.outputs["Distance"], bump.inputs["Height"])
    old = next(n for n in nt.nodes if n.type == "BUMP" and n != bump)
    link(old.outputs["Normal"], bump.inputs["Normal"])
    link(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def mound_mesh():
    """Unit heap: radius 1 and height 1 at the board, a soft peak, and a skirt that keeps going down (hidden in
    the base, or reaching the desk when a heap spills over the edge)."""
    segs, rhos = 48, [0.0, 0.03, 0.08, 0.15, 0.24, 0.34, 0.45, 0.56, 0.66, 0.75, 0.83, 0.9, 0.96, 1.0, 1.05,
                      1.15, 1.3, 1.5, 1.75]

    def f(r):
        return 1 - r ** 1.35 if r <= 1 else -1.35 * (r - 1)
    vs = [(0.0, 0.0, 1.0)]
    for r in rhos[1:]:
        for s in range(segs):
            a = 2 * math.pi * s / segs
            vs.append((r * math.cos(a), r * math.sin(a), f(r)))
    faces = [(0, 1 + (s + 1) % segs, 1 + s) for s in range(segs)]
    for k in range(len(rhos) - 2):
        a0, b0 = 1 + k * segs, 1 + (k + 1) * segs
        for s in range(segs):
            s1 = (s + 1) % segs
            faces.append((a0 + s, a0 + s1, b0 + s1, b0 + s))
    me = bpy.data.meshes.new("mound")
    me.from_pydata(vs, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    return me


def obj(name, me, m=None):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if m is not None and not me.materials:
        me.materials.append(m)
    return o


def build():
    rng = random.Random(31)
    sc, M = kit.start("B")
    sc.camera.data.clip_end = 2000
    box("backdrop", (0, 95, 30), (600, 0.4, 140), mat("backdrop", (0.25, 0.37, 0.38)), 0.0)

    # ---- the base and the board ----
    W, D, yc = BX1 - BX0, BY1 - BY0, (BY0 + BY1) / 2
    box("base", (0, yc, -0.33), (W + 0.3, D + 0.3, 0.56), M["baseA"], 0.08)
    box("rim", (0, yc, -0.03), (W + 0.12, D + 0.12, 0.10), M["baseB"], 0.04)
    box("lane", (0, (BY0 + -4.25) / 2, 0.035), (W - 0.1, -4.25 - BY0 - 0.1, 0.05), M["floor"][1], 0.02)
    box("frame", (0, 0, 0.02), (8 * Q + 0.5, 8 * Q + 0.5, 0.08), mat("frame", (0.30, 0.19, 0.12)), 0.06)
    light, dark = mat("sqLight", (0.80, 0.66, 0.48)), mat("sqDark", (0.36, 0.24, 0.17))
    for n in range(1, 65):
        x, y = sq_xy(n)
        r, c = divmod(n - 1, 8)
        box("sq", (x, y, BOARD_Z - 0.03), (Q - 0.04, Q - 0.04, 0.07), dark if (r + c) % 2 == 0 else light, 0.02)
    # a few big clay chess pieces resting off the board, for scale and charm
    for px, py, h, mm in ((-4.25, 4.25, 1.0, light), (4.3, -4.0, 0.8, dark)):
        kit.cyl("pBase", (px, py, 0.12), 0.24, 0.16, mm, 32)
        kit.cyl("pBody", (px, py, 0.12 + h * 0.4), 0.12, h * 0.7, mm, 24)
        kit.ball("pHead", (px, py, 0.12 + h * 0.8), 0.16, mm, 24)

    rice = rice_mat()
    # ---- the grains of squares 1..8 ----
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=7, radius=1.0)
    gm = bpy.context.object.data
    for p in gm.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(bpy.context.object)
    gm.materials.append(rice)
    grains = [obj("grain", gm) for _ in GRAINS]

    # ---- the heaps ----
    mm_ = mound_mesh()
    mm_.materials.append(rice)
    piles = {n: obj("pile", mm_) for n in PILES}
    stream = kit.cyl("stream", (0, 0, 0), 1.0, 1.0, rice, 16)
    stream.modifiers.clear()

    # ---- square 20: a sack ----
    burlap = mat("burlap", (0.62, 0.48, 0.30))
    sx, sy = sq_xy(20)
    sack = [box("sackBody", (0, 0, 0.27), (0.46, 0.36, 0.52), burlap, 0.15),
            kit.cyl("sackNeck", (0, 0, 0.58), 0.09, 0.12, burlap, 16),
            kit.cyl("sackTie", (0, 0, 0.56), 0.105, 0.04, M["trim"], 16),
            box("sackTop", (0, 0, 0.66), (0.20, 0.14, 0.08), burlap, 0.035)]
    t = kit.text("ARROZ", (0, -0.185, 0.27), 0.11, M["dark"], extrude=0.008)
    sack.append(t)
    sack = kit.group("sack", sack, (sx, sy, BOARD_Z))

    # ---- the truck that comes to compare with square 32 ----
    blue, dk = mat("truck", (0.36, 0.48, 0.66)), M["dark"]
    win = mat("win", (0.62, 0.74, 0.80))
    parts = [box("chassis", (0, 0, 0.30), (2.7, 1.0, 0.16), dk, 0.04),
             box("cab", (-0.95, 0, 0.78), (0.8, 1.0, 0.86), blue, 0.12),
             box("winF", (-1.36, 0, 0.92), (0.04, 0.78, 0.34), win, 0.02),
             box("winS", (-0.95, -0.505, 0.92), (0.5, 0.03, 0.30), win, 0.02),
             box("bedFloor", (0.45, 0, 0.44), (1.85, 1.04, 0.12), blue, 0.04),
             box("bedL", (0.45, -0.49, 0.72), (1.85, 0.07, 0.48), blue, 0.03),
             box("bedR", (0.45, 0.49, 0.72), (1.85, 0.07, 0.48), blue, 0.03),
             box("bedB", (1.35, 0, 0.72), (0.07, 1.04, 0.48), blue, 0.03),
             box("bedF", (-0.45, 0, 0.72), (0.07, 1.04, 0.48), blue, 0.03),
             box("lamp", (-1.36, -0.34, 0.50), (0.05, 0.16, 0.10), M["white"], 0.02)]
    for wx in (-0.9, 0.75):
        for wy in (-0.5, 0.5):
            parts.append(kit.cyl("wheel", (wx, wy, 0.22), 0.22, 0.16, M["eye"], 24, rot=(math.pi / 2, 0, 0)))
            parts.append(kit.cyl("hub", (wx, wy * 1.09, 0.22), 0.09, 0.03, M["trim"], 16, rot=(math.pi / 2, 0, 0)))
    truck = kit.group("truck", parts, (30, TRUCK_Y, 0.06))

    you = kit.person(M, rng, you=True)

    # ---- light ----
    key = M["_key"]
    key.data.energy, key.data.size = 2100, 7.0
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 520, (1.0, 0.9, 0.8), 6.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    fill.location = (8, -13, 6)
    fill.rotation_euler = (V((0, 0, 0.6)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, grains=grains, piles=piles, stream=stream, sack=sack, truck=truck, you=you, key=key,
                    fill=fill)


def filled(t):
    """How many squares have their rice (the board is full in the hook)."""
    if t < T_CUT:
        return 64
    return max(n for n, f in FILL.items() if f <= t)


def grow_k(n, t):
    """0..1: how far the heap on square n has grown."""
    if t < T_CUT:
        return 1.0
    d = 0.42 if n <= 32 else 0.34
    return kit.ease((t - FILL[n]) / d)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    hook = t < T_CUT

    # ---- grains: they drop in ----
    for g, (n, x, y, z, rz, tl, dl) in zip(O["grains"], GRAINS):
        if hook:
            k = 1.0
        else:
            u = (t - FILL[n] - dl) / 0.28
            k = 0.0 if u < 0 else min(u, 1.0)
        if k <= 0:
            g.scale = (0, 0, 0)
            continue
        drop = 0.9 * (1 - k * k) if k < 1 else 0.0
        bounce = 0.02 * math.sin(min(1.0, (t - FILL[n] - dl - 0.28) / 0.15) * math.pi) if (not hook and k >= 1) else 0.0
        g.location = (x, y, z + drop + max(0.0, bounce))
        g.rotation_euler = (tl, 0.0, rz + 2.0 * (1 - k))
        g.scale = (GL / 2, 0.025, 0.025)

    # ---- heaps ----
    cur_pt = None
    pour = None
    for n, p in O["piles"].items():
        k = grow_k(n, t)
        if k <= 0:
            p.scale = (0, 0, 0)
            continue
        h, rx, ry, sh = pile_shape(n)
        x, y = sq_xy(n)
        kk = 0.35 + 0.65 * k
        p.location = (x, y + sh * kk, BOARD_Z - 0.005)
        p.scale = (rx * kk, ry * kk, max(h * k, 0.002))
        if 0 < k < 1 and n <= 32 and not hook:
            pour = (x, y + sh * kk * 0.4, BOARD_Z + h * k, 0.025 + 0.035 * h)
    st = O["stream"]
    if pour:
        x, y, ztop, r = pour
        top = ztop + 6.0
        st.location = (x, y, (ztop + top) / 2)
        st.scale = (r, r, top - ztop)
    else:
        st.scale = (0, 0, 0)

    # ---- the sack (square 20) ----
    sk = 1.0 if hook else kit.pop(t, FILL[20], 0.32)
    sx, sy = sq_xy(20)
    O["sack"].location = (sx, sy, BOARD_Z + 0.6 * (1 - min(1.0, max(0.0, (t - FILL[20]) / 0.2))) * (not hook))
    O["sack"].scale = (sk,) * 3

    # ---- the truck drives in and parks in front of the board ----
    if hook:
        tx = TRUCK_X
    else:
        tx = kit.lerp(13.0, TRUCK_X, kit.ease((t - T_TRUCK0) / (T_TRUCK1 - T_TRUCK0)))
    tr = O["truck"]
    tr.location = (tx, TRUCK_Y, 0.06 + 0.012 * abs(math.sin(t * 14)) * (T_TRUCK0 < t < T_TRUCK1))
    tr.scale = (1, 1, 1) if tx < 12 else (0, 0, 0)

    # ---- VOCÊ ----
    n_now = filled(t)
    xv, yv = you_xy(i)
    xa, ya = you_xy(min(i + 1, N - 1))
    xb, yb = you_xy(max(i - 1, 0))
    vx, vy = (xa - xb) * FPS / 2, (ya - yb) * FPS / 2
    moving = (not hook) and math.hypot(vx, vy) > 0.12
    if moving:
        heading = (vx, vy - 0.3 * math.hypot(vx, vy))
    else:
        cx, cy = sq_xy(max(1, min(n_now, 32)) if not hook else 1)
        look = math.atan2(cy - yv, cx - xv)
        a = -math.pi / 2 + 0.35 * max(-1.0, min(1.0, (look + math.pi / 2)))      # face the camera, peek at the pile
        if hook or t >= 27.0:
            a = -math.pi / 2 + 0.15 * math.sin(t * 1.1)
        heading = (math.cos(a), math.sin(a))
    shock = 0.0 if hook else max(kit.ramp(t, FILL[20], FILL[20] + 0.25) * (1 - kit.ramp(t, FILL[20] + 1.6, FILL[20] + 2.0)),
                                 kit.ramp(t, FILL[32], FILL[32] + 0.25) * (1 - kit.ramp(t, FILL[32] + 2.2, FILL[32] + 2.6)),
                                 kit.ramp(t, 29.0, 29.4) * (1 - kit.ramp(t, 35.0, 35.4)),
                                 kit.ramp(t, T_ANS + 1.4, T_ANS + 1.7))
    hop = 0.12 * abs(math.sin((t - FILL[32]) * 7.0)) * kit.ramp(t, FILL[32], FILL[32] + 0.1) * (1 - kit.ramp(t, FILL[32] + 0.8, FILL[32] + 1.0))
    kit.pose_person(O["you"], (xv, yv, (0.065 if yv > -4.0 else 0.06) + hop), heading, moving, t, 1.0, arms_up=shock > 0.5,
                    tilt=(-0.10 if (hook or t > T_ANS) else 0.0, 0.0))
    if shock > 0.5 or hook:
        for e in ("eyeL", "eyeR"):
            O["you"]["parts"][e].scale.z = 1.3

    # ---- camera: hook low behind VOCÊ, along row 1 with VOCÊ, back for the heaps, wide for the overflow,
    #      then back down to VOCÊ under the wall of rice ----
    end_tgt, end_lens, end_el = V((X_HOOK - 0.3, -4.2, 0.95)), 140.0, 15.0
    if hook:
        tgt, lens, el, dist = end_tgt, end_lens - 4.0 * kit.ramp(t, 0, T_CUT), end_el, 31.0
    else:
        k_mid = kit.ramp(t, 10.6, 12.8)
        k_r4 = kit.ramp(t, 18.8, 21.2)
        k_wide = kit.ramp(t, 26.6, 31.0)
        k_end = kit.ramp(t, 34.8, 37.3)
        tgt, lens, el, dist = V((min(xv - 0.3, 2.6), -3.0, 0.7)), 165.0, 34.0, 31.0
        tgt, lens, el = tgt.lerp(V((0.0, -1.7, 0.5)), k_mid), kit.lerp(lens, 84.0, k_mid), kit.lerp(el, 40.0, k_mid)
        tgt, lens, el = tgt.lerp(V((0.7, -1.4, 0.9)), k_r4), kit.lerp(lens, 68.0, k_r4), kit.lerp(el, 34.0, k_r4)
        tgt, lens, el = tgt.lerp(V((0.0, 0.5, 3.6)), k_wide), kit.lerp(lens, 54.0, k_wide), kit.lerp(el, 22.0, k_wide)
        dist = kit.lerp(dist, 44.0, k_wide)
        tgt, lens, el = tgt.lerp(end_tgt, k_end), kit.lerp(lens, end_lens, k_end), kit.lerp(el, end_el, k_end)
        dist = kit.lerp(dist, 31.0, k_end)
    you_feet = V((xv, yv, 0.6))
    close = max(0.0, min(1.0, (lens - 70.0) / 60.0))
    kit.aim(M, tgt, az=AZ, el=el, dist=dist, lens=lens, focus=tgt.lerp(you_feet, 0.5 * close))
    M["_cam"].data.dof.aperture_fstop = kit.lerp(2.4, 0.9, close)

    # the lamp moves up and back as the heaps outgrow the model
    kw = 0.0 if hook else kit.ramp(t, 26.6, 31.0) * (1 - kit.ramp(t, 34.8, 37.3))
    key = O["key"]
    key.location = V((-8, -11, 13)).lerp(V((-30, -42, 46)), kw)
    key.data.energy = kit.lerp(2100, 16000, kw)
    key.data.size = kit.lerp(7.0, 22.0, kw)
    key.rotation_euler = (V((0, 0.5 + 4 * kw, 0.5 + 4 * kw)) - key.location).to_track_quat("-Z", "Y").to_euler()

    cur = max(1, n_now)
    cx, cy = sq_xy(cur)
    if cur == 1:
        top = BOARD_Z + 0.05
    elif cur <= 8:
        top = BOARD_Z + (0.08 if cur < 7 else 0.17)
    elif cur == 20:
        top = BOARD_Z + 0.72
    else:
        h, rx, ry, sh = pile_shape(cur)
        top = BOARD_Z + h * grow_k(cur, t)
        cy += sh
    cur_pt = (cx, cy, top)
    s32 = pile_shape(32)
    return {"pts": {"you": (xv, yv, 0.06 + 1.12 * 1.88), "you_feet": (xv, yv, 0.06),
                    "cur": cur_pt, "sq1": (*sq_xy(1), BOARD_Z + 0.05),
                    "sack": (sx, sy, BOARD_Z + 0.75), "truck": (tx - 0.4, TRUCK_Y, 1.35),
                    "p32": (3.5, -0.5 + s32[3], BOARD_Z + s32[0])},
            "sq": n_now, "walking": int(moving)}


if __name__ == "__main__":
    kit.run(build, pose, N)

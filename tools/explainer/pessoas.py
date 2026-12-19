"""CuboLab: "Quantas pessoas já viveram?" (a clay timeline road and a board of clay people on the desk).

One figure = 1 bilhão de pessoas. A marker travels a road that is to scale from year 1 to 2022 (the milestones
of the last two centuries end up bunched at the right end, which is the point). The coloured figures are the
people alive at that moment; the pale figures on the board behind are everyone who lived before.
Numbers (estimates): about 117 bilhões of people have ever been born (Population Reference Bureau), about
8 bilhões are alive, so 109 pale figures stand behind 8 coloured ones. World population: about 300 milhões
in year 1, 1 bilhão in 1804, 2 in 1927, 3 in 1960, 4 in 1974, 5 in 1987, 6 in 1999, 7 in 2011, 8 in 2022.
The running "já nasceram" count follows the PRB table (about 55 bilhões by year 1).
    python tools/explainer/pessoas.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from mathutils import Matrix  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 45.5
N = int(END * FPS)

# ---- timing (keep in step with pessoas_overlay.py) ----
T_REW, T_START = 2.6, 4.4               # the hook tableau, then everything rewinds to the beginning
T_Y1, T_GO = 11.0, 12.6                 # year 1 (hold)
T_1804, T_GO2 = 18.5, 21.2              # the first bilhão (hold)
T_1927, T_1974, T_2022 = 23.0, 26.0, 30.7
T_LINE, T_WIDE = 33.2, 35.8             # the living line up in front; the camera pulls back
T_CARD = 40.5

# ---- layout ----
X1, X2 = -4.2, 4.2                      # the road: year 1 .. year 2022, to scale
XPRE = -5.0                             # the lead-in before year 1 (not to scale)
RY = -5.72                              # road centre line (y)
LANE = -5.0                             # where the living stand, right behind the road
ROWY = -4.75                            # the final line-up
FLOOR = 0.03
NC, NR, PX, PY, FY0 = 10, 11, 0.90, 0.88, -3.4     # the board of the past: columns, rows, pitch, first row
PS, LS = 0.98, 1.10                     # figure scales: pale, living
CX = 2.9                                # centre of the living group while it grows
YEARS = 2021.0


def xof(year):
    return X1 + (year - 1) / YEARS * (X2 - X1)


X1804 = xof(1804)
BORN = [(1, 55.0), (1200, 82.1), (1650, 94.5), (1750, 97.6), (1850, 101.6), (1900, 104.5), (1950, 107.9),
        (2000, 114.0), (2010, 115.3), (2022, 117.0)]
ALIVE = [(1, 0.30), (1200, 0.45), (1650, 0.50), (1750, 0.795), (1804, 1.0), (1927, 2.0), (1960, 3.0), (1974, 4.0),
         (1987, 5.0), (1999, 6.0), (2011, 7.0), (2022, 8.0)]


def _tab(tab, y):
    if y <= tab[0][0]:
        return tab[0][1]
    for (y0, a), (y1, b) in zip(tab, tab[1:]):
        if y <= y1:
            return a + (b - a) * (y - y0) / (y1 - y0)
    return tab[-1][1]


def _pm(year):
    return 2.0 + (year - 1804) / 218.0


# (time, p): p is the history clock. 0..1 before year 1, 1..2 year 1 to 1804, 2..3 1804 to 2022.
KEYS = [(0, 3.0), (T_REW, 3.0), (T_START, 0.0), (T_Y1, 1.0), (T_GO, 1.0), (T_1804, 2.0), (T_GO2, 2.0),
        (T_1927, _pm(1927)), (23.8, _pm(1927)), (24.9, _pm(1960)), (T_1974, _pm(1974)), (27.0, _pm(1974)),
        (27.9, _pm(1987)), (28.8, _pm(1999)), (29.7, _pm(2011)), (T_2022, 3.0), (END + 1, 3.0)]


def _p_raw(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def world(p):
    """History clock -> (marker x, year (0 before year 1), born, alive), in bilhões."""
    p = min(max(p, 0.0), 3.0)
    if p < 1.0:
        return XPRE + (X1 - XPRE) * p, 0.0, 55.0 * p ** 1.3, 0.30 * p ** 2.5
    x = X1 + (p - 1) * (X1804 - X1) if p < 2 else X1804 + (p - 2) * (X2 - X1804)
    year = 1 + (x - X1) / (X2 - X1) * YEARS
    return x, year, _tab(BORN, year), _tab(ALIVE, year)


def _clock():
    P = []
    for i in range(N):
        w = [_p_raw(max(j, 0) / FPS) for j in range(i - 5, i + 6)]
        P.append(sum(w) / len(w))
    return P


P = _clock()
W = [world(p) for p in P]
I_REW, I_START = int(T_REW * FPS), int(T_START * FPS)
NPALE = [int(math.floor(w[2] - w[3] + 0.5 + 1e-9)) for w in W]          # pale figures on the board, per frame


def _first(i0, cond):
    for i in range(i0, N):
        if cond(i):
            return i / FPS
    return 1e9


# pale figure k: vanishes at PV[k] during the rewind, pops in at PA[k] in the real run
PV = [_first(I_REW, lambda i, k=k: NPALE[i] <= k) for k in range(109)]
PA = [_first(I_START, lambda i, k=k: NPALE[i] >= k + 1) for k in range(109)]
# living figure j (0..6 the others, 7 = VOCÊ)
LV = [_first(I_REW, lambda i, j=j: W[i][3] < j + 0.99) for j in range(8)]
LA = [_first(I_START, lambda i, j=j: W[i][3] >= j + 0.99) for j in range(8)]


def _board():
    """Deterministic board: column by column from the left, each column from the front."""
    rng = random.Random(117)
    out = []
    for c in range(NC):
        for r in range(NR):
            out.append(dict(tx=(c - (NC - 1) / 2) * PX, ty=FY0 + r * PY, dx=rng.uniform(-0.06, 0.06),
                            dy=rng.uniform(-0.06, 0.06), size=PS * rng.uniform(0.93, 1.05), face=rng.uniform(-0.22, 0.22),
                            ph=rng.uniform(0, 6.28), var=rng.randrange(3), c=c, r=r))
    return out


SLOTS = _board()                        # 110 tiles; the last one (back right corner) stays empty: 109 pale figures
# the living: where each one stands while the group grows (around CX), and in the final line-up
_B, _F = -4.35, LANE
CLUMP = [(CX - 0.95, _F), (CX, _B), (CX - 0.95, _B), (CX + 0.95, _F), (CX + 0.95, _B), (CX - 1.9, _B), (CX + 1.9, _B),
         (CX, _F)]
_slot = {j: k for k, j in enumerate(sorted(range(8), key=lambda j: (CLUMP[j][0] + (0.01 if j == 7 else 0.0),
                                                                    -CLUMP[j][1])))}
LINE = [((_slot[j] - 3.5) * 0.94, ROWY) for j in range(8)]
WALK_END = CLUMP[0][0]


def small(alive):
    """Size of the first living figure while it stands for less than 1 bilhão."""
    a = min(1.0, alive)
    return kit.ramp(a, 0.0, 0.004) * kit.lerp(0.45, 1.0, a ** 0.6)


def walker_x(xm):
    """The first living figure walks with the marker, then eases to a stop at its place."""
    d = WALK_END - xm
    if d > 0.6:
        return xm
    if d > -0.6:
        return WALK_END - (d + 0.6) ** 2 / 2.4
    return WALK_END


# --------------------------------------------------------------------------------------------- building
def _join(parts, bevel=0.03):
    """Join boxes into one mesh with its origin at (0, 0, 0) and the bevel baked in (so it can be instanced)."""
    a = parts[0]
    with bpy.context.temp_override(active_object=a, selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    a.data.transform(Matrix.Translation(a.location))
    a.location = (0, 0, 0)
    for poly in a.data.polygons:
        poly.use_smooth = True
    m = a.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = bevel, 2, "ANGLE", math.radians(50)
    a.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return _bake(a)


def _bake(a):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear()
    old, a.data = a.data, me
    bpy.data.meshes.remove(old)
    a.hide_render = True
    a.location = (0, 0, -20)
    return me


def figure(body, skin, hair, pants, eye):
    parts = [
        box("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), body, 0),
        box("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0),
        box("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0),
        box("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("eyeR", (0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("armL", (-0.235, 0, 0.47), (0.10, 0.14, 0.34), body, 0),
        box("armR", (0.235, 0, 0.47), (0.10, 0.14, 0.34), body, 0),
    ]
    return _join(parts)


def inst(name, me, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def build():
    rng = random.Random(22)
    sc, M = kit.start("B")
    # the base: a light front strip (road and the living) and the darker board of the past behind it
    y0, y1, ym = -6.5, 5.95, -3.9
    Wd = 11.9
    box("base", (0, (y0 + y1) / 2, -0.36), (Wd + 0.3, y1 - y0 + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, (y0 + y1) / 2, -0.07), (Wd + 0.12, y1 - y0 + 0.12, 0.12), M["baseB"], 0.04)
    box("front", (0, (y0 + ym) / 2, 0.0), (Wd, ym - y0, 0.06), M["floor"][0], 0.02)
    slate = mat("slate", (0.20, 0.27, 0.30))
    box("board", (0, (ym + y1) / 2, 0.0), (Wd, y1 - ym, 0.06), slate, 0.02)
    tA, tB = mat("tileA", (0.27, 0.35, 0.38)), mat("tileB", (0.23, 0.31, 0.34))
    tmesh = [_bake(box("tile", (0, 0, 0), (PX - 0.05, PY - 0.05, 0.07), m, 0.025)) for m in (tA, tB)]
    for s in SLOTS:
        inst("tile", tmesh[(s["c"] + s["r"]) % 2], (s["tx"], s["ty"], 0.03))
    # the road: to scale from year 1 to 2022, a tick every 100 years, and a broken lead-in for "before"
    road = mat("road", (0.40, 0.25, 0.17))
    box("road", ((X1 + X2) / 2, RY, 0.045), (X2 - X1 + 0.16, 0.46, 0.07), road, 0.025)
    for yr in range(100, 2001, 100):
        big = yr % 1000 == 0
        box("tick", (xof(yr), RY + (0.0 if big else 0.08), 0.06), (0.05 if big else 0.03, 0.46 if big else 0.22, 0.06),
            M["trim"], 0.008)
    for k, (dx, w) in enumerate(((0.34, 0.30), (0.66, 0.20), (0.90, 0.12), (1.07, 0.07))):
        box("lead", (X1 - 0.08 - dx, RY, 0.045), (w, 0.46 - 0.07 * k, 0.07), road, 0.025)
    gold = mat("gold", (0.88, 0.60, 0.12))
    for yr, h, plate in ((1, 0.62, M["white"]), (1804, 0.62, M["white"]), (2022, 0.62, gold)):
        x = xof(yr)
        box("post", (x, RY - 0.36, 0.03 + h / 2), (0.07, 0.07, h), M["shelf"], 0.02)
        box("plate", (x, RY - 0.38, 0.03 + h + 0.08), (0.34, 0.07, 0.24), plate, 0.03)
    for yr in (1927, 1960, 1974, 1987, 1999, 2011):
        box("peg", (xof(yr), RY - 0.30, 0.13), (0.045, 0.06, 0.2), M["shelf"], 0.012)
    # the marker: a clay pin that rides the road
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.21, depth=0.36, location=(0, 0, 0.46),
                                    rotation=(math.pi, 0, math.pi / 4))
    cone = bpy.context.object
    cone.data.materials.append(gold)
    bv = cone.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.02, 3
    marker = kit.group("marker", [cone, box("puck", (0, 0, 0.09), (0.12, 0.40, 0.06), gold, 0.02)], (X2, RY, 0.03))
    # everyone who lived before: pale clay figures (three slightly different clays), instanced
    pale = []
    for k, (c, h, e) in enumerate((((0.70, 0.68, 0.63), (0.56, 0.54, 0.51), (0.34, 0.32, 0.30)),
                                   ((0.73, 0.69, 0.62), (0.59, 0.55, 0.50), (0.36, 0.33, 0.30)),
                                   ((0.66, 0.67, 0.65), (0.53, 0.54, 0.53), (0.32, 0.32, 0.31)))):
        body, hair, eye = mat(f"pale{k}", c), mat(f"paleHair{k}", h), mat(f"paleEye{k}", e, 0.5, clay=0)
        pale.append(figure(body, body, hair, body, eye))
    crowd = [inst("pale", pale[s["var"]]) for s in SLOTS[:109]]
    # the living: seven coloured figures and VOCÊ
    skins = [0, 2, 4, 1, 3, 0, 2]
    living = []
    for j in range(7):
        r = kit.person(M, rng, shirt=M["shirt"][(j * 3) % 7])
        for part in ("head",):
            r["parts"][part].data.materials[0] = M["skin"][skins[j]]
        r["size"] = 0.96 + 0.04 * ((j * 5) % 3)
        living.append(r)
    you = kit.person(M, rng, you=True)
    living.append(you)
    key = M["_key"]
    key.location = (-8, -12, 15)
    key.data.energy, key.data.size = 1900, 8.0
    key.rotation_euler = (V((0, -1.0, 0.3)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 380, (1.0, 0.9, 0.8), 8.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (9, -11, 7)
    o.rotation_euler = (V((1, -2, 0.3)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, crowd=crowd, living=living, marker=marker)


# ---------------------------------------------------------------------------------------------- posing
def _step(r, t, amp):
    """Walk hop and steps with a smooth amount (kit.pose_person only switches them on or off)."""
    if amp <= 0:
        return
    cyc = math.sin(t * 2 * math.pi * 2.6 + r["jitter"] * 20)
    r["root"].location.z += 0.06 * abs(cyc) * amp * r["root"].scale[0]
    r["parts"]["legL"].location.z = 0.15 + 0.06 * amp * max(0.0, cyc)
    r["parts"]["legR"].location.z = 0.15 + 0.06 * amp * max(0.0, -cyc)


def pose(sc, O, i):
    t = i / FPS
    xm, year, born, alive = W[i]
    M = O["M"]
    hook = t < T_START
    # the board of the past
    for k, (s, o) in enumerate(zip(SLOTS, O["crowd"])):
        sz = (1 - kit.ramp(t, PV[k], PV[k] + 0.2)) if hook else kit.pop(t, PA[k], 0.32)
        if sz <= 0:
            o.scale = (0, 0, 0)
            continue
        sz *= s["size"]
        o.location = (s["tx"] + s["dx"], s["ty"] + s["dy"], 0.065 + 0.008 * math.sin(t * 2.0 + s["ph"]))
        o.rotation_euler = (0, 0, s["face"] + 0.10 * math.sin(t * 0.8 + s["ph"]))
        o.scale = (sz, sz, sz)
    # the marker on the road
    mk = O["marker"]
    mk.location = (xm, RY, 0.03 + 0.02 * math.sin(t * 4.0))
    # the living
    vx = (W[min(i + 1, N - 1)][0] - W[max(i - 1, 0)][0]) * FPS / 2
    pts_l = []
    for j, r in enumerate(O["living"]):
        is_you = j == 7
        ang, amp, arms = -90.0, 0.0, False
        if hook:
            x, y = LINE[j]
            s = 1 - kit.ramp(t, LV[j], LV[j] + 0.2)
            if j == 0:                                   # the last one left shrinks away with the rewind
                s = small(alive) * kit.ramp(P[i], 0.3, 1.0)
        else:
            x, y = CLUMP[j]
            if j == 0:
                x = walker_x(xm - 0.5)
                s = small(alive)
                amp = kit.ramp(abs(vx), 0.25, 0.7) * kit.ramp(WALK_END - xm + 0.5, -0.5, 0.3)
                ang = kit.lerp(-90.0, -8.0, amp)
            else:
                s = kit.pop(t, LA[j], 0.36)
            t0 = T_LINE + 0.07 * (7 - _slot[j])
            kl = kit.ramp(t, t0, t0 + 2.1)
            if kl > 0:
                lx, ly = LINE[j]
                x, y = kit.lerp(x, lx, kl), kit.lerp(y, ly, kl)
                amp = kit.ramp(kl, 0.0, 0.12) * (1 - kit.ramp(kl, 0.86, 1.0))
                ang = kit.lerp(-90.0, -172.0, amp)
            if is_you:
                arms = LA[7] + 0.15 < t < LA[7] + 1.7 or T_WIDE + 0.9 < t < T_CARD
            hop = 0.0
            if LA[j] < t < LA[j] + 0.5 and j > 0:
                hop = 0.12 * math.sin(math.pi * (t - LA[j]) / 0.5)
            if is_you and T_WIDE + 0.9 < t < T_CARD:
                hop = 0.07 * abs(math.sin((t - T_WIDE - 0.9) * 5.5))
        if hook:
            hop = 0.0
            if is_you:                                   # glances back at everyone behind
                ang = -90.0 - 168.0 * kit.ramp(t, 0.45, 1.0) * (1 - kit.ramp(t, 1.75, 2.3))
        a = math.radians(ang)
        z = FLOOR + 0.03 + hop + 0.006 * math.sin(t * 2.3 + j)
        kit.pose_person(r, (x, y, z), (math.cos(a), math.sin(a)), False, t, LS * s, arms_up=arms)
        _step(r, t, amp)
        pts_l.append((x, y, s))
    yx, yy, ys = pts_l[7]
    # camera: one move at a time, each blended from the previous shot
    tgt, wd, el = V((0, -2.4, 0.4)), 9.2, 36.0                         # the hook: the living and the army behind
    for k, (g, w, e) in ((kit.ramp(t, T_REW, T_START), (V((-3.2, -2.7, 0.3)), 5.6, 30.0)),      # the beginning
                         (kit.ramp(t, 5.6, 10.8), (V((-2.55, -2.2, 0.3)), 7.0, 30.0)),          # the board fills
                         (kit.ramp(t, T_GO, T_1804 - 0.2), (V((1.9, -2.2, 0.3)), 7.0, 30.0)),  # along the road
                         (kit.ramp(t, T_1804 + 0.3, T_1804 + 2.3), (V((3.0, -2.3, 0.4)), 6.1, 25.0)),   # the last 200 years
                         (kit.ramp(t, T_LINE, T_WIDE), (V((0, -2.4, 0.4)), 9.2, 36.0))):          # the whole model again
        tgt, wd, el = tgt.lerp(g, k), wd * (w / wd) ** k, kit.lerp(el, e, k)
    dist = 16.0
    kit.aim(M, tgt, az=-90, el=el, dist=dist, lens=36.0 * dist / (wd * 16 / 9), focus=(tgt.x, LANE + 1.2, 0.5))
    M["_cam"].data.dof.aperture_fstop = 0.9
    wx = pts_l[0][0]
    return {"pts": {"you": (yx, yy, 1.2 * ys + 0.62), "marker": (xm, RY, 0.72), "walker": (wx, pts_l[0][1], 1.15 * pts_l[0][2] + 0.1),
                    "s1": (X1, RY - 0.38, 0.0), "s1804": (X1804, RY - 0.38, 0.0), "s2022": (X2, RY - 0.38, 0.0),
                    "field": (0, FY0 + 6 * PY, 0.9), "field2": (-1.8, FY0 + 2 * PY, 0.9), "road": (0, RY, 0.1), "mk": (xm, RY - 0.38, 0.0)},
            "p": round(P[i], 4), "year": round(year, 2), "born": round(born, 3), "alive": round(alive, 4),
            "npale": NPALE[i], "nliv": sum(1 for j in range(8) if alive >= j + 0.99)}


if __name__ == "__main__":
    kit.run(build, pose, N)

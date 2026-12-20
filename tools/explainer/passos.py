"""CuboLab: "Quantos passos você dá na vida?" (VOCÊ walks on top of a small clay globe on the desk).

Assumption, shown on screen the whole time: 7.500 passos por dia, each step about 70 cm, every day for 80 years.
    1 dia   = 7.500 x 0,70 m          = 5,25 km
    80 anos = 5,25 km x 365 x 80      = 153.300 km (cerca de 153 mil km)
    voltas  = 153.300 / 40.075 km     = 3,83 (cerca de 3,8: quase 4)
    passos  = 7.500 x 365 x 80        = 219.000.000 (cerca de 220 milhões)
Turntable trick (like everest.py): VOCÊ stays on top of the globe and the globe turns under VOCÊ's feet, so VOCÊ
stays big and in front. The globe turns by exactly the distance walked on its own scale (one turn = 40.075 km),
and a glowing trail is left on the globe where VOCÊ walked. The turning axis nods slowly up and down, so each lap
lands on a different line and the laps show as separate loops. The years run from 0 to 80 in about 34 s (the
overlay's counters are years x 365 days); VOCÊ's hair turns grey on the way.
    python tools/explainer/passos.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

import style_frames as sf  # noqa: E402
from mathutils import Quaternion as Q  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 45.5
N = int(END * FPS)

# ---- facts (keep in step with passos_overlay.py) ----
STEPS_DAY, STEP_M, YEARS, LAP_KM = 7500, 0.70, 80, 40075.0
KM_DAY = STEPS_DAY * STEP_M / 1000.0          # 5,25 km

# ---- timing (keep in step with passos_overlay.py) ----
T_GO = 0.3                  # the years start running
T_FAST = 10.0               # from here the years run faster
T_STOP = 33.6               # 80 years reached (the smoothing finishes about 0.5 s later)
T_OUT0, T_OUT1 = 3.4, 6.2   # camera: from the close-up out to the whole globe
T_IN0, T_IN1 = 22.0, 24.6   # in to VOCÊ (the hair is going grey)
T_BK0, T_BK1 = 28.6, 31.4   # back out to the whole globe and its loops
T_UP0, T_UP1 = 40.2, 42.0   # lift the model above the recap card (after the last caption)
T_YAY = 37.6                # "QUASE 4 VOLTAS!": VOCÊ cheers
T_CARD = 40.4

# ---- layout ----
R = 2.0                     # globe radius
ZC = 2.80                   # globe centre height (sits in the cup of its stand)
GC = V((0.0, 0.0, ZC))
TOP = ZC + R                # VOCÊ's feet
YOU_S = 1.2
WALK = V((-0.40, -1.0, 0.0)).normalized()     # VOCÊ walks towards us, a little to our left
AX0 = V((WALK.y, -WALK.x, 0.0))               # horizontal axis that makes the top move against the walk


def _on_globe(lon, lat, r):
    return V((math.sin(lon) * math.cos(lat) * r, -math.cos(lon) * math.cos(lat) * r, math.sin(lat) * r))


START = _on_globe(math.radians(-52), math.radians(-14), 1.0)


def _years_raw(t):
    keys = [(-2.0, 0.0), (T_GO, 0.0), (T_FAST, 13.0), (T_STOP, float(YEARS)), (END + 2, float(YEARS))]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return keys[-1][1]


def _precompute():
    """Years per frame (moving average of the piecewise-linear keys, so the speed changes are eased), the
    globe's orientation per frame (integrated, so the surface under VOCÊ moves exactly by the distance walked)
    and the trail point under VOCÊ's feet per frame, in the globe's own coordinates."""
    pad = 12
    raw = [_years_raw((i - pad) / FPS) for i in range(N + 2 * pad)]
    yrs = [sum(raw[i - pad:i + pad + 1]) / (2 * pad + 1) for i in range(pad, N + pad)]
    yrs = [min(max(y, 0.0), float(YEARS)) for y in yrs]
    q = START.normalized().rotation_difference(V((0, 0, 1)))       # VOCÊ starts in South America
    quats, trail = [], []
    top = V((0.0, 0.0, R + 0.035))
    for i in range(N):
        laps = yrs[i] * 365 * KM_DAY / LAP_KM
        if i > 0:
            dl = (yrs[i] - yrs[i - 1]) * 365 * KM_DAY / LAP_KM      # laps walked this frame
            e = 0.42 * math.sin(laps * 1.75 + 0.5)                    # the axis nods: each lap on its own line
            ax = (AX0 * math.cos(e) + V((0, 0, 1)) * math.sin(e)).normalized()
            ang = dl * 2 * math.pi / max(math.cos(e), 0.3)
            q = Q(ax, ang) @ q
        quats.append(q.copy())
        trail.append(q.inverted() @ top)
    return yrs, quats, trail


YRS, QUATS, TRAIL = _precompute()
I_GO = max(0, next(i for i, y in enumerate(YRS) if y > 1e-6) - 1)


def numbers(i):
    y = YRS[i]
    days = int(math.floor(y * 365 + 1e-6))
    return y, days, days * STEPS_DAY, days * KM_DAY, days * KM_DAY / LAP_KM


# rough continents as clusters of flattened clay blobs: (lon, lat, size) in degrees; a colour per continent
LAND = [
    # the Americas
    (-100, 50, 22), (-112, 38, 16), (-85, 40, 15), (-95, 22, 10), (-80, 12, 7), (-70, -5, 16), (-58, -18, 15),
    (-66, -35, 10), (-70, -48, 6), (-45, 68, 12),
    # Europe and Africa
    (12, 50, 11), (30, 56, 12), (18, 10, 18), (25, -8, 15), (26, -24, 11), (2, 18, 12), (46, -20, 5),
    # Asia and Oceania
    (70, 55, 20), (100, 58, 20), (95, 32, 18), (75, 20, 10), (115, 30, 14), (105, 12, 8), (138, 38, 5),
    (135, -25, 13), (172, -42, 4),
]


def make_globe(M):
    sea = mat("gsea", (0.16, 0.40, 0.58))
    land = [mat("gland0", (0.38, 0.56, 0.28)), mat("gland1", (0.52, 0.56, 0.30)), mat("gland2", (0.62, 0.52, 0.32))]
    ice = mat("gice", (0.92, 0.93, 0.92))
    P = [kit.ball("globe", (0, 0, 0), R, sea, 64)]
    for k, (lon, lat, s) in enumerate(LAND):
        lo, la = math.radians(lon), math.radians(lat)
        p = _on_globe(lo, la, R * 0.975)
        o = kit.ball("gland", p, 1.0, land[0 if k < 10 else (2 if k < 17 else 1)], 16)
        w = R * math.radians(s) * 1.05
        o.scale = (w, w * 0.85, 0.075)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = p.normalized().to_track_quat("Z", "Y") @ Q((0, 0, 1), k * 0.9)
        P.append(o)
    for sgn in (1, -1):                                 # polar caps
        o = kit.ball("gice", (0, 0, sgn * R * 0.975), 1.0, ice, 24)
        o.scale = (0.40, 0.37, 0.06)
        P.append(o)
    # the trail: one poly curve through the point under VOCÊ's feet at every frame; revealed per frame
    cu = bpy.data.curves.new("trail", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = 0.034, 2, 1
    cu.use_fill_caps = True
    cu.bevel_factor_mapping_end = "SEGMENTS"
    sp = cu.splines.new("POLY")
    pts = TRAIL[I_GO:]
    sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        sp.points[k].co = (p.x, p.y, p.z, 1.0)
    trail_m = kit.color_mat("trailM", emission=1.4, clay=False)
    cu.materials.append(trail_m)
    tr = bpy.data.objects.new("trail", cu)
    bpy.context.collection.objects.link(tr)
    P.append(tr)
    g = kit.group("globeG", P, GC)
    g.rotation_mode = "QUATERNION"
    return g, tr


def _cloud(M, w):
    ps = [box("cloud", (0, 0, 0), (w, 0.30, 0.28), M["white"], 0.13),
          box("cloud", (-0.17 * w, 0.01, 0.16), (w * 0.46, 0.26, 0.26), M["white"], 0.12),
          box("cloud", (0.15 * w, -0.01, 0.12), (w * 0.40, 0.24, 0.22), M["white"], 0.10)]
    return kit.group("cloud", ps)


def build():
    rng = random.Random(7500)
    sc, M = kit.start("B")
    kit.slab(M, 5.6, 4.6, top=M["floor"][0])
    box("backwall", (0, 7.0, 10), (90, 0.4, 40), mat("backwall", (0.40, 0.56, 0.72)), 0.0)
    for x, z, w in ((-4.6, 7.4, 1.6), (4.4, 5.6, 1.3), (-3.8, 3.6, 1.0), (3.6, 8.6, 1.1)):
        c = _cloud(M, w)
        c.location = (x, 5.8, z)
        c.scale = (1.6, 1.6, 1.6)
    # the stand: a round foot, a post and a cup the globe sits in
    wood = M["shelf"]
    kit.cyl("standFoot", (0, 0, 0.13), 1.15, 0.20, wood, 48)
    kit.cyl("standRim", (0, 0, 0.26), 0.85, 0.08, M["trim"], 48)
    kit.cyl("standPost", (0, 0, 0.55), 0.16, 0.55, wood, 24)
    kit.cyl("standCup", (0, 0, 0.92), 0.78, 0.22, M["trim"], 48)
    globe, trail = make_globe(M)
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    hair_m = kit.color_mat("youHair")
    you["parts"]["hair"].data.materials[0] = hair_m
    key = M["_key"]
    key.location = (-9, -13, 16)
    key.data.energy, key.data.size = 2600, 8.0
    key.rotation_euler = (V((0, 0, 3.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    for name, en, loc, aimz in (("fill", 700, (6, -14, 4.0), 3.5), ("front", 650, (0.5, -20, 6.0), 4.5)):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, (1.0, 0.92, 0.84), 7.0
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V((0, 0, aimz)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, globe=globe, trail=trail)


# ---- camera: (target, frame height); one move at a time, chained ----
CLOSE = (V((0.0, 0.0, TOP + 0.35)), 6.2)
WIDE = (V((0.0, 0.0, 3.85)), 11.4)
MED = (V((0.0, 0.0, TOP + 0.20)), 6.6)
LIFT = (V((0.0, 0.0, 2.70)), 12.4)
SHOTS = [((T_OUT0, T_OUT1), WIDE), ((T_IN0, T_IN1), MED), ((T_BK0, T_BK1), WIDE), ((T_UP0, T_UP1), LIFT)]


def camera(t):
    k = kit.ramp(t, -1.0, T_OUT0)                    # a slow drift in during the hook
    tgt, hf = CLOSE[0] + V((0, 0, 0.15 * (1 - k))), kit.lerp(6.6, CLOSE[1], k)
    for (t0, t1), (tg, h) in SHOTS:
        k = kit.ramp(t, t0, t1)
        tgt, hf = tgt.lerp(tg, k), math.exp(kit.lerp(math.log(hf), math.log(h), k))
    return tgt, hf


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    y, days, steps, km, laps = numbers(i)
    q = QUATS[i]
    O["globe"].rotation_quaternion = q
    # the trail: shown up to this frame; it flashes brighter when a lap is completed
    n = len(TRAIL) - I_GO - 1
    f = (i - I_GO) / n if n > 0 else 0.0
    tr = O["trail"]
    if i <= I_GO + 1:
        tr.scale = (0, 0, 0)
    else:
        tr.scale = (1, 1, 1)
        tr.data.bevel_factor_end = min(max(f, 0.0), 1.0)
    flash = 0.0
    for il in list(LAP_I.values()) + [int(T_YAY * FPS)]:
        if il is not None and i >= il:
            flash = max(flash, math.exp(-(i - il) / 10.0))
    c = V((0.05, 0.72, 0.68)).lerp(V((0.55, 1.0, 0.95)), flash)
    tr.color = (c.x, c.y, c.z, 1.0)
    # VOCÊ: walks on the spot on top; walking speed follows the globe's turning speed
    sp = (YRS[min(i + 1, N - 1)] - YRS[max(i - 1, 0)]) * FPS / 2          # years per second
    moving = sp > 0.08
    phase = PHASE[i]
    k_face = kit.ramp(t, T_STOP + 0.3, T_STOP + 1.0)
    hd = V((WALK.x, WALK.y, 0)).lerp(V((0.0, -1.0, 0)), k_face)
    cheer = any(il is not None and il / FPS + 0.1 < t < il / FPS + 1.0 for il in LAP_I.values()) or \
        (T_YAY + 0.1 < t < T_YAY + 2.0)
    kit.pose_person(you, (0.0, 0.0, TOP + 0.01), (hd.x, hd.y), moving, phase, 1.0,
                    arms_up=cheer and math.sin(t * 9.0) > -0.3)
    g = kit.ramp(y, 42.0, 74.0)
    hc = V(sf.HAIR[0]).lerp(V((0.80, 0.79, 0.76)), g)
    you["parts"]["hair"].color = (hc.x, hc.y, hc.z, 1.0)
    tgt, hf = camera(t)
    dist = 44.0
    kit.aim(M, tgt, az=-90, el=11, dist=dist, lens=36.0 * dist / hf, focus=(0.0, 0.0, TOP + 0.6))
    M["_cam"].data.dof.aperture_fstop = 1.0
    ks = you["size"]
    tp = GC + q @ (TRAIL[J_TAG] * 1.02) if i > J_TAG else V((0.0, 0.0, -40.0))     # a trail point, for its tag
    pts = {"you": (0.0, 0.0, TOP + 1.95 * ks), "youSide": (0.95, 0.0, TOP + 1.30 * ks),
           "head": (0.0, 0.0, TOP + 1.25 * ks), "globeL": (-R * 0.80, -0.6, ZC + 0.9),
           "trail": tuple(tp)}
    return {"pts": pts, "years": round(y, 4), "days": days, "steps": steps, "km": round(km, 2),
            "laps": round(laps, 4), "hf": round(hf, 3)}


def _laps_index():
    out = {}
    for lap in (1, 2, 3):
        out[lap] = next((j for j in range(N) if numbers(j)[4] >= lap), None)
    return out


def _phase():
    """Walk-cycle time: runs with the distance walked (faster turning = faster steps)."""
    ph, acc = [], 0.0
    for i in range(N):
        sp = (YRS[min(i + 1, N - 1)] - YRS[max(i - 1, 0)]) * FPS / 2
        acc += (0.55 + 0.20 * sp) / FPS if sp > 0.08 else 0.0
        ph.append(acc)
    return ph


LAP_I = _laps_index()
J_TAG = next(j for j in range(N) if numbers(j)[4] >= 0.11)     # laid down here, at the front at about lap 0,9
PHASE = _phase()


if __name__ == "__main__":
    print(f"[passos] N={N}; laps at frames {LAP_I}; end: {numbers(N - 1)}")
    kit.run(build, pose, N)

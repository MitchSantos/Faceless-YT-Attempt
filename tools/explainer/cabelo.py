"""CuboLab: "E se você nunca cortasse o cabelo?" (VOCÊ stands in a pool of their own clay hair on the desk).

Facts shown (all "cerca de"): hair grows about 1 cm per month (about 12 cm per year). At that rate, 80 years would
be about 9,6 m: the "dream" run, always labelled as "if it never stopped". But each hair only grows for about 2 to 7
years and then falls out, so for most people hair stops at about 1 m (some people much more). Losing about 50 to 100
hairs a day is normal.
The hair is 19 wavy clay locks. Each lock is a fixed path (crown -> down beside the body -> a spiral on the floor
around VOCÊ's feet) and is revealed up to the current length, so the tips really travel 9,6 m on VOCÊ's scale
(VOCÊ = 1,7 m). The dream: frame 1 shows the 9,6 m pool, it rewinds to 0, then 0 -> 80 years. The real version:
rewind, regrow to about 1 m with one lock lit; that lock falls to the floor and a new one starts in its place.
Everything is a pure function of the frame index.
    python tools/explainer/cabelo.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- facts / scale ----
CM_MONTH = 1.0
M_YEAR = 0.12                             # 12 cm per year
YEARS = 80                                # -> 9,6 m
REAL_M = 1.0                              # where it stops for most people
YOU_S = 1.4
LOC = 1.115 / 1.7                         # VOCÊ's local units per metre (VOCÊ = 1,7 m)
Z0 = 0.03                                 # floor top

# ---- timing (keep in step with cabelo_overlay.py) ----
T_RW0, T_RW1 = 2.4, 3.5                   # hook rewind: 9,6 m -> 0
T_GO = 3.7                                # the years start
YEAR_KEYS = [(T_GO, 0.0), (7.0, 1.0), (9.6, 4.0), (12.6, 13.0), (16.6, 36.0), (20.2, 62.0), (23.0, 80.0)]
T_RR0, T_RR1 = 26.1, 27.3                 # real rewind: 9,6 m -> 0
T_RG0, T_RG1 = 27.5, 30.4                 # real regrow: 0 -> 1 m (one lock lit)
T_FALL0, T_FALL1 = 30.9, 31.8             # the lit lock falls
T_NEW0, T_NEW1 = 32.3, 35.0               # a new lock grows in its place
T_DROP = (36.9, 37.5, 38.1)               # a few loose hairs fall
T_CARD = 40.5

# ---- layout (local units of kit.person; world = local * YOU_S + floor) ----
R0, PITCH = 0.42, 0.20                    # spiral on the floor: start radius, radius gain per radian
LOCK_ANG = [-40, -28, -16, -4, 8, 19, 30, 52, 71, 90, 109, 128, 150, 162, 174, 186, 198, 210, 220]
HL = 0                                    # the lit lock (front right, screen right)
HAIR_COLS = [(0.13, 0.075, 0.045), (0.19, 0.11, 0.06), (0.10, 0.06, 0.04)]
HL_COL = (0.05, 0.72, 0.68)


def W(p):
    return V((p[0] * YOU_S, p[1] * YOU_S, p[2] * YOU_S + Z0))


# ---- paths ----
def _catmull(P, n_per=8):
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
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + (b - a).length)
    L = d[-1]
    n = max(2, int(L / step) + 1)
    out, ss, j = [], [], 0
    for k in range(n):
        s = L * k / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        u = (s - d[j]) / max(d[j + 1] - d[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], u))
        ss.append(s)
    return out, ss, L


def _exit(c, s, hx, hy):
    return min(hx / max(abs(c), 1e-6), hy / max(abs(s), 1e-6))


def lock_path(phi_deg, rad, rng):
    """Local-unit points of one lock (root in the hair cap -> floor spiral), evenly spaced, with a clay wave."""
    phi = math.radians(phi_deg)
    c, s = math.cos(phi), math.sin(phi)
    rc = _exit(c, s, 0.235, 0.225) * 0.95 + rad + 0.012                 # clear of the head and the cap
    torso = _exit(c, s, 0.18, 0.11)
    arm = 0.0
    if 0.185 / max(abs(c), 1e-6) <= 0.07 / max(abs(s), 1e-6):
        arm = min(0.285 / max(abs(c), 1e-6), 0.07 / max(abs(s), 1e-6))
    rh = max(rc, max(torso, arm) + rad + 0.016) + rng.uniform(0.0, 0.015)

    def at(r, z, a=phi):
        return (r * math.cos(a), r * math.sin(a), z)
    ctrl = [at(rc - 0.06, 1.085), at(rc, 1.05), at(rh, 0.90), at(rh + 0.005, 0.66), at(rh + 0.02, 0.40),
            at(rh + 0.05, 0.18), at(R0 - 0.015, rad + 0.03)]
    # the floor spiral, counter-clockwise, starting where the lock lands
    th = 0.12
    while th < 6.6:
        r = R0 + PITCH * th
        ctrl.append(at(r, rad, phi + th))
        th += 0.07 / r
    pts, ss, L = _resample(_catmull(ctrl, 6), 0.008)
    ph, lam = rng.uniform(0, 6.28), rng.uniform(0.20, 0.26)
    out = []
    for p, sv in zip(pts, ss):
        a = math.atan2(p.y, p.x)
        e_phi = V((-math.sin(a), math.cos(a), 0.0))
        e_r = V((math.cos(a), math.sin(a), 0.0))
        k_root = min(1.0, max(0.0, (sv - 0.04) / 0.10))
        floor = 1.0 - min(1.0, max(0.0, (p.z - rad) / 0.12))
        amp = (0.012 * (1 - floor) + 0.007 * floor) * k_root
        w = math.sin(2 * math.pi * sv / lam + ph)
        dirn = e_phi.lerp(e_r, floor)
        out.append(p + dirn * (amp * w))
    _, _, L = _resample(out, 0.008)
    return out, L


def tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, 2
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


def _build_locks():
    rng = random.Random(58)
    locks = []
    for j, a in enumerate(LOCK_ANG):
        rad = rng.uniform(0.0145, 0.0185)
        a2 = a + rng.uniform(-2.5, 2.5) if j != HL else a
        pts, L = lock_path(a2, rad, rng)
        locks.append(dict(pts=pts, L=L, rad=rad, mul=rng.uniform(0.94, 1.06), col=j % 3, ang=a2))
    return locks


LOCKS = _build_locks()


# ---- the length over time ----
def _years_raw(t):
    if t <= YEAR_KEYS[0][0]:
        return 0.0
    for (t0, a), (t1, b) in zip(YEAR_KEYS, YEAR_KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return float(YEARS)


def _years():
    pad = 10
    raw = [_years_raw((i - pad) / FPS) for i in range(N + 2 * pad)]
    return [min(max(sum(raw[i - pad:i + pad + 1]) / (2 * pad + 1), 0.0), float(YEARS)) for i in range(pad, N + pad)]


YRS = _years()
FULL_M = M_YEAR * YEARS


def length_m(i):
    """Hair length in metres shown at frame i, and the phase name."""
    t = i / FPS
    if t < T_RW0:
        return FULL_M, "hook"
    if t < T_GO:
        return FULL_M * (1 - kit.ramp(t, T_RW0, T_RW1)), "rewind"
    if t < T_RR0:
        return M_YEAR * YRS[i], "dream"
    if t < T_RG0:
        return FULL_M * (1 - kit.ramp(t, T_RR0, T_RR1)), "rewind2"
    return REAL_M * kit.ease((t - T_RG0) / (T_RG1 - T_RG0)), "real"


def _first(cond):
    return next((j for j in range(N) if cond(j)), None)


HANG_L = min(lk["L"] for lk in LOCKS)            # not used for the reveal; the floor touch is found below


def _touch_m():
    """Length (m) at which the side locks first touch the floor."""
    lk = LOCKS[3]
    s = 0.0
    for a, b in zip(lk["pts"], lk["pts"][1:]):
        s += (b - a).length
        if b.z <= lk["rad"] + 0.005:
            return s / LOC / lk["mul"]
    return 1.6


TOUCH_M = _touch_m()
I_FLOOR = _first(lambda j: j / FPS > T_GO and length_m(j)[0] >= TOUCH_M)
I_40 = _first(lambda j: j / FPS > T_GO and YRS[j] >= 40.0)
I_80 = _first(lambda j: j / FPS > T_GO and YRS[j] >= 79.99)


# ---- the fallen lock and the loose hairs ----
FIO_N = 70


def _fio_shape():
    """The lit lock's first 1 m, as it hangs (local units)."""
    lk = LOCKS[HL]
    Lr = REAL_M * LOC * lk["mul"]
    pts, ss, _ = _resample(lk["pts"], 0.004)
    A = []
    for k in range(FIO_N):
        s = Lr * k / (FIO_N - 1)
        j = min(int(s / 0.004), len(pts) - 2)
        A.append(pts[j].lerp(pts[j + 1], (s - ss[j]) / 0.004))
    return A


FIO_A = _fio_shape()
FIO_D = max(p.z for p in FIO_A) - LOCKS[HL]["rad"]
FIO_DIR = V((-0.80, -0.60, 0.0)).normalized()
FIO_PERP = V((0.60, -0.80, 0.0)).normalized()


def fio_points(k):
    """The fallen lock: it slips straight down (k: 0 hanging .. 1 all on the floor) and every bit that reaches the
    floor is laid out towards the front, so it ends as a wavy line on the floor beside VOCÊ's right foot."""
    rad = LOCKS[HL]["rad"]
    d = FIO_D * k * k
    out = []
    for p in FIO_A:
        a = math.atan2(p.y, p.x)
        push = V((math.cos(a), math.sin(a), 0.0)) * (0.07 * kit.smooth(k * 4))
        z = p.z - d
        if z >= rad:
            out.append(V((p.x, p.y, z)) + push)
        else:
            e = rad - z
            q = V((p.x, p.y, rad)) + push + FIO_DIR * e + FIO_PERP * (0.035 * math.sin(e * 14.0))
            out.append(V((q.x, q.y, rad)))
    return out


FIO_B = fio_points(1.0)


def lit_mat(name):
    """Clay material whose colour is the object's .color and whose glow is the object's .color alpha."""
    m = kit.color_mat(name, emission=1.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = next(n for n in nt.nodes if n.type == "OBJECT_INFO")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.8
    nt.links.new(oi.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    return m


# loose hairs: (start local point, landing local point, spin)
LOOSE = [((0.33, -0.10, 0.78), (0.52, -0.62, 0.012), 1.0), ((-0.34, -0.05, 0.70), (-0.48, -0.70, 0.012), -1.0),
         ((0.30, 0.05, 0.55), (0.20, -0.86, 0.012), 1.0)]


def build():
    rng = random.Random(5800)
    sc, M = kit.start("B")
    kit.slab(M, 6.4, 5.6, top=M["floor"][0])
    box("backwall", (0, 6.5, 10), (90, 0.4, 40), mat("backwall", (0.40, 0.48, 0.44)), 0.0)
    # VOCÊ
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    hm = [mat(f"lockM{k}", c) for k, c in enumerate(HAIR_COLS)]
    you["parts"]["hair"].data.materials[0] = hm[0]
    hl_m = lit_mat("lockHL")
    locks = []
    for j, lk in enumerate(LOCKS):
        o = tube(f"lock{j}", [W(p) for p in lk["pts"]], lk["rad"] * YOU_S, hl_m if j == HL else hm[lk["col"]])
        locks.append(o)
    fio = tube("fio", [W(p) for p in FIO_A], LOCKS[HL]["rad"] * YOU_S, hl_m)
    loose = []
    for k in range(len(LOOSE)):
        pts = [V((0.010 * math.sin(u * 0.9), 0.0, (u - 5) * 0.022 * YOU_S)) for u in range(11)]
        loose.append(tube(f"loose{k}", pts, 0.013 * YOU_S, hm[k % 3]))
    key = M["_key"]
    key.location = (-8, -12, 15)
    key.data.energy, key.data.size = 2500, 8.0
    key.rotation_euler = (V((0, 0, 0.8)) - key.location).to_track_quat("-Z", "Y").to_euler()
    for name, en, loc, aimz in (("fill", 650, (6, -13, 3.5), 0.8), ("front", 600, (0.5, -18, 5.0), 1.0)):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, (1.0, 0.92, 0.84), 7.0
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V((0, 0, aimz)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, locks=locks, fio=fio, loose=loose, hl_m=hl_m)


# ---- camera: (target, frame height, elevation); one move at a time, chained ----
WIDE = (V((0.0, -0.10, 0.66)), 6.0, 26.0)
HEAD = (V((0.0, 0.0, 1.22)), 2.7, 12.0)
BODY = (V((0.0, -0.1, 0.86)), 3.9, 15.0)
WIDE2 = (V((0.0, -0.15, 0.64)), 6.1, 27.0)
REAL = (V((0.05, -0.30, 0.78)), 3.9, 17.0)
REAL2 = (V((0.05, -0.25, 0.80)), 3.4, 16.0)
CARDV = (V((0.05, -0.30, -0.22)), 6.0, 19.0)
SHOTS = [((2.7, 4.3), HEAD), ((8.6, 11.2), BODY), ((12.6, 15.8), WIDE2), ((26.2, 28.0), REAL), ((32.0, 39.6), REAL2), ((39.8, 41.4), CARDV)]


def camera(t):
    k = kit.ramp(t, -1.0, 2.7)                   # a slow drift in during the hook
    tgt, hf, el = WIDE[0], kit.lerp(6.5, WIDE[1], k), WIDE[2]
    for (t0, t1), (tg, h, e) in SHOTS:
        k = kit.ramp(t, t0, t1)
        tgt, hf, el = tgt.lerp(tg, k), math.exp(kit.lerp(math.log(hf), math.log(h), k)), kit.lerp(el, e, k)
    return tgt, hf, el


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    Lm, phase = length_m(i)
    kit.pose_person(you, (0.0, 0.0, Z0), (0.0, -1.0), False, t, 1.0, squint=(T_FALL1 < t < T_FALL1 + 0.5))
    ka = 1 - kit.ramp(t, T_RW0, T_RW0 + 0.5)              # the marker arrow only in the hook (it would hit the title)
    you["parts"]["arrow"].scale = (ka, ka, ka)
    # the lit lock: teal from the real regrow until the new one has grown; dark hair otherwise
    lit = kit.ramp(t, T_RG0 - 0.4, T_RG0 + 0.4) * (1 - kit.ramp(t, T_NEW1 + 0.4, T_NEW1 + 1.4))
    c = V(HAIR_COLS[1]).lerp(V(HL_COL), lit)
    for j, (o, lk) in enumerate(zip(O["locks"], LOCKS)):
        vis = Lm * LOC * lk["mul"]
        if j == HL and phase == "real" and t >= T_FALL0:
            vis = 0.0
            if t >= T_NEW0:
                vis = 0.22 * kit.ease((t - T_NEW0) / (T_NEW1 - T_NEW0)) * lk["mul"]
        if vis < 0.004:
            o.scale = (0, 0, 0)
        else:
            o.scale = (1, 1, 1)
            o.data.bevel_factor_end = min(1.0, vis / lk["L"])
    for o in (O["locks"][HL], O["fio"]):
        o.color = (c.x, c.y, c.z, lit)
    # the fallen lock
    fio = O["fio"]
    if t < T_FALL0:
        fio.scale = (0, 0, 0)
    else:
        fio.scale = (1, 1, 1)
        k = min(max((t - T_FALL0) / (T_FALL1 - T_FALL0), 0.0), 1.0)
        for p, q in zip(fio.data.splines[0].points, fio_points(k)):
            w = W(q)
            p.co = (w.x, w.y, w.z, 1.0)
    # loose hairs
    for o, (a, b, spin), t0 in zip(O["loose"], LOOSE, T_DROP):
        if t < t0:
            o.scale = (0, 0, 0)
            continue
        o.scale = (1, 1, 1)
        k = min((t - t0) / 0.75, 1.0)
        f = k * k
        p = V(a).lerp(V(b), f)
        p.z = kit.lerp(a[2], b[2], f) + 0.0
        o.location = W(p)
        o.rotation_euler = (math.pi / 2 * kit.smooth(k), 0.0, spin * (0.6 + 1.2 * k))
    tgt, hf, el = camera(t)
    dist = 44.0
    kit.aim(M, tgt, az=-90, el=el, dist=dist, lens=36.0 * dist / hf, focus=(0.0, -0.1, 0.95))
    M["_cam"].data.dof.aperture_fstop = 2.0
    hl = LOCKS[HL]
    vis = Lm * LOC * hl["mul"]
    j = min(int(vis / hl["L"] * (len(hl["pts"]) - 1)), len(hl["pts"]) - 1)
    pts = {"you": tuple(W((0, 0, 1.75))), "head": tuple(W((0, 0, 0.86))), "side": tuple(W((0.42, 0, 0.55))),
           "hl": tuple(W(hl["pts"][j])), "fio": tuple(W(FIO_B[2 * FIO_N // 3])),
           "puddle": tuple(W((R0 + PITCH * 3.5, 0, 0)) + V((0, -1.2, 0))), "feet": tuple(W((0, -0.3, 0.0)))}
    return {"pts": pts, "len": round(Lm, 4), "years": round(YRS[i], 4), "phase": phase, "hf": round(hf, 3)}


if __name__ == "__main__":
    print(f"[cabelo] N={N}; floor at {I_FLOOR} ({TOUCH_M:.2f} m); 40 y at {I_40}; 80 y at {I_80}; "
          f"lock lengths {min(l['L'] for l in LOCKS):.2f}..{max(l['L'] for l in LOCKS):.2f} local, "
          f"need {FULL_M * LOC * 1.06:.2f}")
    kit.run(build, pose, N)

"""CuboLab: "Por que o céu é azul?" (a clay landscape under a tiled clay sky dome, a Sun on an arm).

Sunlight is drawn as beads in six colours (sunlight looks white but is a mix of all colours). The air is a field
of pale clay specks (molecules: mostly nitrogen and oxygen). Blue beads hit specks and bounce off in every
direction (Rayleigh scattering: blue is scattered about 5 times more than red), so the dome fills with blue and
blue reaches VOCÊ from every side. Violet scatters even more, but sunlight has less of it and our eyes are less
sensitive to it (fewer violet beads are sent out). At sunset the Sun arm swings down to the horizon: the light
crosses much more air (about 38 times the air of a Sun straight overhead, the Kasten-Young air mass at the
horizon), so blue, then green, are scattered out along the way and only orange and red reach VOCÊ; the dome
turns orange. On a small Moon model next to it there is no air: nothing scatters and the sky stays black.
Sizes are not to scale (the overlay says so).
    python tools/explainer/ceu.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

V = kit.Vector
END = 45.0
N = int(END * FPS)

# ---- timing (keep in step with ceu_overlay.py) ----
T_CLEAR, T_NOON = 3.0, 4.2                    # the hook's split sky clears; the Sun arm is up at noon
T_BEAM, T_AIR, T_SCAT = 4.4, 8.2, 9.0         # beads start; the air specks pop in; beads start scattering
T_PUSH0, T_PUSH1, T_OUT0, T_OUT1 = 15.8, 17.0, 19.6, 20.8   # push in on VOCÊ (blue from every side) and back
T_BEAM_END = 22.6
T_SW0, T_SW1 = 23.2, 25.4                     # the Sun arm swings down to the horizon
T_SUNSET, T_SUNSET_END = 25.6, 32.6
T_MOON0, T_MOON1, T_MB0, T_MB1 = 33.2, 34.3, 34.4, 36.4      # pan to the Moon model; its beam
T_BACK0, T_BACK1 = 36.2, 37.1                 # back to the sky model (now split again: the answer)
T_CHEER, T_CARD = 38.4, 40.0

# ---- layout ----
DY = -0.2                                     # the dome's centre (on the ground) and its radii
RX, RYD, RZ = 3.3, 2.4, 4.0
YOU = (-1.4, -1.0)
YOU_S = 1.6
PIV = V((-0.4, 0.5, 0.0))                     # the Sun arm's pivot
ARM = 3.1
SUN_R = 0.40
A_MID, A_NOON, A_SET = 40.0, -10.0, 82.0      # arm angle from vertical (degrees, + = to the right)
AIR_TOP = 2.2
SPEED = 2.8
RATE = 11.0                                   # beads per second
MX = -7.7                                     # the Moon model's centre (x)
MOON_SUN = V((MX + 0.75, 0.15, 1.38))

NEUTRAL = (0.78, 0.71, 0.58)
BLUE = (0.10, 0.34, 0.80)
SUN_LOW, SUN_HIGH = (1.0, 0.46, 0.04), (0.86, 0.17, 0.10)
C = {"R": (0.95, 0.05, 0.03), "O": (1.0, 0.30, 0.02), "Y": (1.0, 0.78, 0.04), "G": (0.10, 0.80, 0.12),
     "B": (0.03, 0.22, 1.0), "V": (0.45, 0.05, 1.0)}
P_NOON = {"R": 0.16, "O": 0.22, "Y": 0.3, "G": 0.45, "B": 0.8, "V": 0.85}      # blue / red = 5
P_SET = {"R": 0.08, "O": 0.18, "Y": 0.5, "G": 0.85, "B": 1.0, "V": 1.0}
X_SET = {"V": (1.25, 2.2), "B": (1.15, 2.2), "G": (0.25, 1.4), "Y": (-0.5, 0.7), "O": (-0.7, 0.3), "R": (-0.7, 0.3)}


def arm_angle(t):
    a = kit.lerp(A_MID, A_NOON, kit.ramp(t, T_CLEAR, T_NOON))
    a = kit.lerp(a, A_SET, kit.ramp(t, T_SW0, T_SW1))
    return kit.lerp(a, A_MID, kit.ramp(t, T_MB0, T_MB0 + 1.2))


def sun_pos(a_deg):
    a = math.radians(a_deg)
    return PIV + V((ARM * math.sin(a), 0.0, ARM * math.cos(a) + 0.18))


def ell(u, f, s=1.0):
    """A point on the dome (u: 0 = right .. pi = left, f: 0 = ground .. pi/2 = top)."""
    return V((s * RX * math.cos(u) * math.cos(f), DY + s * RYD * math.sin(u) * math.cos(f), s * RZ * math.sin(f)))


def ray_exit(p, d):
    """Distance along d from p (inside) to the dome's ellipsoid (scaled 0.97)."""
    s = 0.97
    a = (d.x / (RX * s)) ** 2 + (d.y / (RYD * s)) ** 2 + (d.z / (RZ * s)) ** 2
    q = V((p.x, p.y - DY, p.z))
    b = 2 * (q.x * d.x / (RX * s) ** 2 + q.y * d.y / (RYD * s) ** 2 + q.z * d.z / (RZ * s) ** 2)
    c = (q.x / (RX * s)) ** 2 + (q.y / (RYD * s)) ** 2 + (q.z / (RZ * s)) ** 2 - 1
    disc = b * b - 4 * a * c
    if disc < 0:
        return 99.0
    return (-b + math.sqrt(disc)) / (2 * a)


# ---- the air: deterministic specks ----
def _specks():
    rng = random.Random(31)
    out = []
    sun_n, sun_s = sun_pos(A_NOON), sun_pos(A_SET)

    def ok(p):
        q = ((p.x / (RX * 0.9)) ** 2 + ((p.y - DY) / (RYD * 0.9)) ** 2 + (p.z / (RZ * 0.9)) ** 2)
        if p.y > DY and q > 1:
            return False
        if abs(p.x) > 2.95 or p.y < -1.9:
            return False
        if math.hypot(p.x - YOU[0], p.y - YOU[1]) < 0.75 and p.z < 2.0:
            return False
        if (p - sun_s).length < 0.75 or (p - sun_n).length < 0.6:
            return False
        if abs(p.x - PIV.x) < 0.12 and abs(p.y - PIV.y) < 0.25:
            return False
        return all((p - o).length > 0.26 for o in out)
    tries = 0
    while len(out) < 34 and tries < 5000:          # the sunset corridor, so the beads there have specks to hit
        tries += 1
        p = V((rng.uniform(-0.7, 2.2), rng.uniform(-1.25, 0.6), rng.uniform(0.55, 1.85)))
        if ok(p):
            out.append(p)
    while len(out) < 120 and tries < 40000:
        tries += 1
        p = V((rng.uniform(-3.0, 3.0), rng.uniform(-1.8, 1.9), rng.uniform(0.35, AIR_TOP)))
        if ok(p):
            out.append(p)
    return out


SPECKS = _specks()


def _travel(p, d, maxd=3.0):
    """Where a scattered bead stops: the dome, the ground or, flying out of the model, a fade."""
    dist = ray_exit(p, d)
    end = p + d * dist
    fade = False
    if end.y < DY + 0.05 or dist > maxd:            # through the open front: just fade away
        dist, fade = min(dist, maxd), True
    if d.z < -0.05:
        g = (p.z - 0.07) / -d.z
        if g < dist:
            dist, fade = g, False
    return p + d * dist, fade


def _rand_dir(rng, up=True):
    while True:
        v = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if 0.2 < v.length <= 1:
            v.normalize()
            if up and v.z < -0.25:
                v.z = -v.z
            return v


def _ev(t0, pts, col, kind, fade=False, hit=None):
    times = [t0]
    for a, b in zip(pts, pts[1:]):
        times.append(times[-1] + (b - a).length / SPEED)
    return dict(t0=t0, t1=times[-1], pts=pts, times=times, col=col, kind=kind, fade=fade, hit=hit)


def _events():
    rng = random.Random(77)
    ev = []
    acc = {k: 0.0 for k in C}
    acc["R"] = 0.5
    eye_noon = V((YOU[0], YOU[1] - 0.34, 1.48))
    eye_set = V((YOU[0] + 0.36, YOU[1] - 0.05, 1.40))

    def colours(n):
        seq, cyc = [], 0
        while len(seq) < n:
            seq += ["R", "O", "Y", "G", "B"] + (["V"] if cyc % 2 else [])
            cyc += 1
        return seq[:n]

    def scatter(col, p):
        acc[col] += p
        if acc[col] >= 1.0:
            acc[col] -= 1.0
            return True
        return False

    # noon (and the plain sunlight before the air arrives)
    S = sun_pos(A_NOON)
    n = int((T_BEAM_END - T_BEAM) * RATE)
    high = [k for k, p in enumerate(SPECKS) if p.z < AIR_TOP + 0.05 and
            math.degrees(math.acos(max(-1.0, min(1.0, (S.z - p.z) / (S - p).length)))) < 52]
    eyes = [k for k, p in enumerate(SPECKS) if 0.9 < (p - eye_noon).length < 2.3 and p.z > 0.9]
    eyes.sort(key=lambda k: math.atan2(SPECKS[k].y - eye_noon.y, SPECKS[k].x - eye_noon.x))
    eye_i = 0
    for j, col in enumerate(colours(n)):
        t0 = T_BEAM + j / RATE
        if t0 >= T_SCAT and scatter(col, P_NOON[col]):
            if col == "B" and 16.3 < t0 < 18.8 and eyes:
                k = eyes[(eye_i * 7) % len(eyes)]
                eye_i += 1
                q = SPECKS[k]
                d = (S - q).normalized()
                ev.append(_ev(t0, [S - d * SUN_R * 1.05, q, eye_noon], col, "eye", hit=k))
                continue
            k = high[rng.randrange(len(high))]
            q = SPECKS[k]
            d = (q - S).normalized()
            end, fade = _travel(q, _rand_dir(rng))
            ev.append(_ev(t0, [S + d * SUN_R * 1.05, q, end], col, "scat", fade, hit=k))
        else:
            while True:
                g = V((-0.4 + rng.uniform(-1.8, 1.8), 0.1 + rng.uniform(-1.4, 1.1), 0.07))
                if math.hypot(g.x - YOU[0], g.y - YOU[1]) > 0.55 and (g.x / 3.0) ** 2 + ((g.y - DY) / 2.2) ** 2 < 1:
                    break
            d = (g - S).normalized()
            ev.append(_ev(t0, [S + d * SUN_R * 1.05, g], col, "pass"))
    # sunset
    S = sun_pos(A_SET)
    n = int((T_SUNSET_END - T_SUNSET) * RATE)
    for k in acc:
        acc[k] = 0.0
    for j, col in enumerate(colours(n)):
        t0 = T_SUNSET + j / RATE
        if scatter(col, P_SET[col]):
            lo, hi = X_SET[col]
            cand = [k for k, p in enumerate(SPECKS) if lo <= p.x <= hi and 0.5 < p.z < 1.9 and -1.3 < p.y < 0.7]
            k = cand[rng.randrange(len(cand))]
            q = SPECKS[k]
            d = (q - S).normalized()
            end, fade = _travel(q, _rand_dir(rng))
            ev.append(_ev(t0, [S + d * SUN_R * 1.05, q, end], col, "scat", fade, hit=k))
        else:
            if rng.random() < 0.65:
                g = eye_set + V((rng.uniform(-0.05, 0.05), rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14)))
            else:
                g = V((YOU[0] + rng.uniform(0.45, 1.1), YOU[1] + rng.uniform(-0.5, 0.6), 0.07))
            d = (g - S).normalized()
            ev.append(_ev(t0, [S + d * SUN_R * 1.05, g], col, "pass"))
    # the Moon: nothing to bounce off
    n = int((T_MB1 - T_MB0) * 6)
    for j, col in enumerate(colours(n)):
        t0 = T_MB0 + j / 6.0
        g = V((MX + rng.uniform(-1.5, 1.0), rng.uniform(-1.0, 0.6), 0.12))
        d = (g - MOON_SUN).normalized()
        ev.append(_ev(t0, [MOON_SUN + d * 0.27, g], col, "moon"))
    return ev


EVENTS = _events()
POOL = 72


def _slots():
    free = [-1.0] * POOL
    for e in sorted(EVENTS, key=lambda e: e["t0"]):
        s = next(k for k in range(POOL) if free[k] < e["t0"] - 0.05)
        e["slot"] = s
        free[s] = e["t1"] + 0.35
    return


_slots()
HITS = {}
for _e in EVENTS:
    if _e["hit"] is not None:
        HITS.setdefault(_e["hit"], []).append(_e["times"][1])


def ev_pos(e, t):
    """Position and size of a bead (None if not out)."""
    if t < e["t0"] or t > e["t1"] + (0.3 if e["fade"] else 0.12):
        return None, 0.0
    ts = e["times"]
    if t >= e["t1"]:
        p = e["pts"][-1]
        s = 1 - (t - e["t1"]) / (0.3 if e["fade"] else 0.12)
        return p, max(0.0, s)
    for k in range(len(ts) - 1):
        if t <= ts[k + 1]:
            p = e["pts"][k].lerp(e["pts"][k + 1], (t - ts[k]) / max(1e-6, ts[k + 1] - ts[k]))
            break
    s = min(1.0, (t - e["t0"]) / 0.12)
    if e["fade"]:
        s *= min(1.0, (e["t1"] - t) / 0.45 + 0.15)
    return p, s


def scatter_counts(t):
    """How many blue and red beads have bounced off the air at noon, by time t."""
    b = r = 0
    for e in EVENTS:
        if e["kind"] in ("scat", "eye") and e["t0"] < T_SW0 and e["times"][1] <= t:
            b += e["col"] == "B"
            r += e["col"] == "R"
    return b, r


# ---- the sky's colour, tile by tile ----
def _mixc(a, b, k):
    return tuple(kit.lerp(x, y, k) for x, y in zip(a, b))


def sunset_col(tile):
    return _mixc(SUN_LOW, SUN_HIGH, kit.smooth(tile["f"] / 1.35 + 0.25 * (tile["u"] / math.pi)))


def sky_col(t, tile):
    left = tile["x"] < 0
    split = BLUE if left else sunset_col(tile)
    c = split
    c = _mixc(c, NEUTRAL, kit.ramp(t, T_CLEAR + tile["wipe"], T_CLEAR + tile["wipe"] + 0.35))
    c = _mixc(c, BLUE, kit.ramp(t, tile["fill"], tile["fill"] + 0.8))
    c = _mixc(c, sunset_col(tile), kit.ramp(t, tile["dusk"], tile["dusk"] + 0.9))
    return _mixc(c, split, kit.ramp(t, T_MOON1 + 0.3 + tile["wipe"], T_MOON1 + 0.65 + tile["wipe"]))


def _tile_mesh(name, u0, u1, f0, f1, m, sub=4, s=1.0, thick=0.08):
    bpy = kit.bpy
    vs, fs = [], []
    for a in range(sub + 1):
        for b in range(sub + 1):
            vs.append(tuple(ell(kit.lerp(u0, u1, a / sub), kit.lerp(f0, f1, b / sub), s)))
    for a in range(sub):
        for b in range(sub):
            i = a * (sub + 1) + b
            fs.append((i, i + 1, i + sub + 2, i + sub + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    so = o.modifiers.new("solid", "SOLIDIFY")
    so.thickness, so.offset = thick, 0.0
    me.materials.append(m)
    return o


def _arch(name, pts, r, m):
    """A clay tube along a polyline (the dome's front rim)."""
    bpy = kit.bpy
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        sp.points[k].co = (*p, 1)
    cu.bevel_depth, cu.bevel_resolution = r, 3
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def _head(r, a):
    """Tip the head back by a radians (positive = looking up), about the neck."""
    pz = 0.68
    c, s = math.cos(a), math.sin(a)
    for n, (x, y, z) in r["head0"].items():
        o = r["parts"][n]
        o.location = (x, c * y + s * (z - pz), pz - s * y + c * (z - pz))
        o.rotation_euler.x = -a


def _sun(name, r, m_body, m_ray):
    parts = [kit.ball(name, (0, 0, 0), r, m_body, 40)]
    for k in range(10):
        a = k * math.pi / 5
        o = box("ray", (math.sin(a) * (r + 0.13), 0, math.cos(a) * (r + 0.13)), (0.15, 0.15, 0.2), m_ray, 0.06)
        o.rotation_euler = (0, a, 0)
        parts.append(o)
    return kit.group(name + "G", parts)


def build():
    rng = random.Random(12)
    bpy = kit.bpy
    sc, M = kit.start("B")
    grass = mat("grass", (0.38, 0.54, 0.28))
    kit.slab(M, 7.0, 4.9, top=grass)
    box("backwall", (0, 7.0, 9), (90, 0.4, 34), mat("backwall", (0.27, 0.23, 0.24)), 0.0)
    O = dict(M=M)

    # ---- the sky: a tiled clay half-dome over a darker backing shell, with a cream rim ----
    sky_m = kit.color_mat("sky", emission=0.10)
    grout = mat("grout", (0.20, 0.17, 0.16))
    _tile_mesh("backing", 0.0, math.pi, 0.0, math.pi / 2, grout, sub=24, s=1.03, thick=0.05)
    tiles = []
    bands = [(0, 18, 12), (18, 36, 12), (36, 54, 10), (54, 70, 7), (70, 90, 3)]
    for bi, (fa, fb, ncol) in enumerate(bands):
        f0, f1 = math.radians(fa), math.radians(fb)
        fm = (f0 + f1) / 2
        gf = 0.035 / RZ
        for ci in range(ncol):
            u0, u1 = math.pi * ci / ncol, math.pi * (ci + 1) / ncol
            gu = 0.035 / (RX * max(0.25, math.cos(fm)))
            o = _tile_mesh("tile", u0 + gu, u1 - gu, f0 + (gf if fa else 0.0), f1 - (gf if fb < 90 else 0.0),
                           sky_m, sub=4)
            um = (u0 + u1) / 2
            c = ell(um, fm)
            tiles.append(dict(o=o, u=um, f=fm, x=c.x, c=c,
                              wipe=0.04 * (len(tiles) % 11) + 0.25 * (1 - fm / 1.5),
                              fill=kit.lerp(10.0, 18.5, 0.5 * (1 - fm / 1.57) + 0.5 * rng.random()),
                              dusk=kit.lerp(26.4, 32.0, 0.55 * (um / math.pi) + 0.25 * (fm / 1.57) + 0.2 * rng.random())))
    O["tiles"] = tiles
    rim_m = M["trim"]
    _arch("rim", [(RX * math.cos(math.pi * k / 48), DY, RZ * math.sin(math.pi * k / 48)) for k in range(49)],
          0.085, rim_m)

    # ---- the land: hills along the back, trees, a path ----
    hill_m = [mat("hill0", (0.30, 0.46, 0.24)), mat("hill1", (0.44, 0.52, 0.27))]
    for k in range(9):
        u = 0.25 + k * (math.pi - 0.5) / 8
        p = ell(u, 0.0, 0.86)
        o = kit.ball("hill", (p.x, p.y, -0.15), 1.0, hill_m[k % 2], 24)
        o.scale = (rng.uniform(0.75, 1.05), 0.55, rng.uniform(0.45, 0.7))
    trunk = M["shelf"]
    for (x, y, s) in ((-2.45, 0.8, 1.0), (2.05, 1.45, 0.85), (-2.85, -0.9, 0.8), (0.9, 1.45, 0.75)):
        box("trunk", (x, y, 0.3 * s), (0.16 * s, 0.16 * s, 0.6 * s), trunk, 0.04)
        for dz, w in ((0.75, 0.62), (1.05, 0.46), (1.28, 0.28)):
            box("leaf", (x, y, dz * s), (w * s, w * s, 0.32 * s), M["leaf"], 0.09, rot=rng.uniform(0, 1))
    path = mat("path", (0.80, 0.70, 0.52))
    for k in range(6):
        box("stone", (YOU[0] + 0.15 * k - 0.1, YOU[1] - 0.55 - 0.3 * k, 0.06), (0.32, 0.22, 0.05), path, 0.03,
            rot=0.3 * k)

    # ---- the Sun on its arm ----
    sun_m = mat("sun", (0.98, 0.72, 0.18), emit=(1.0, 0.62, 0.12), strength=0.9, clay=0.2)
    ray_m = mat("ray", (0.95, 0.55, 0.10), emit=(1.0, 0.5, 0.08), strength=0.35)
    O["sun"] = _sun("sun", SUN_R, sun_m, ray_m)
    O["arm"] = kit.cyl("arm", (0, 0, 0), 0.045, 1.0, M["trim"], 12)
    kit.cyl("pivotPost", (PIV.x, PIV.y + 0.06, 0.09), 0.16, 0.18, M["baseB"], 20)
    kit.cyl("pivotHub", (PIV.x, PIV.y, 0.18), 0.09, 0.16, M["dark"], 16, (math.pi / 2, 0, 0))
    d = bpy.data.lights.new("sunLight", "POINT")
    d.color, d.shadow_soft_size, d.energy = (1.0, 0.85, 0.6), 0.4, 35
    O["slight"] = bpy.data.objects.new("sunLight", d)
    sc.collection.objects.link(O["slight"])

    # ---- the air ----
    speck_m = mat("speck", (0.93, 0.91, 0.86))
    O["specks"] = [kit.ball("speck", tuple(p), 0.055, speck_m, 12) for p in SPECKS]

    # ---- the beads of light (a pool, each with a little tail) ----
    bead_m = kit.color_mat("bead", emission=0.45, clay=False)
    O["beads"] = [[kit.ball("bead", (0, 0, 0), r, bead_m, 14 if j == 0 else 8)
                   for j, r in enumerate((0.10, 0.075, 0.055))] for _ in range(POOL)]

    # ---- VOCÊ ----
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    you["head0"] = {n: tuple(you["parts"][n].location) for n in ("head", "hair", "eyeL", "eyeR")}
    bpy.ops.mesh.primitive_torus_add(major_radius=0.40, minor_radius=0.04, location=(0, 0, 0.02))
    ring = bpy.context.object
    ring.data.materials.append(M["accent_glow"])
    ring.parent = you["root"]
    O["you"] = you

    # ---- the Moon model, on the desk to the left ----
    grey = mat("moonGround", (0.56, 0.55, 0.53))
    box("moonBase", (MX, 0, -0.36), (4.7, 3.5, 0.5), M["baseA"], 0.08)
    box("moonRim", (MX, 0, -0.07), (4.52, 3.32, 0.12), M["baseB"], 0.04)
    box("moonTop", (MX, 0, 0.0), (4.4, 3.2, 0.06), grey, 0.02)
    crater = mat("crater", (0.42, 0.41, 0.40))
    for (x, y, r) in ((-1.2, -0.7, 0.34), (0.9, -0.9, 0.26), (-0.2, 0.3, 0.42), (1.4, 0.6, 0.22), (-1.6, 0.7, 0.2)):
        o = kit.ball("crater", (MX + x, y, 0.035), 1.0, crater, 24)
        o.scale = (r, r * 0.9, 0.035)
        kit.cyl("craterRim", (MX + x, y, 0.04), r + 0.06, 0.06, grey, 24)
    for k in range(6):
        o = kit.ball("rock", (MX + rng.uniform(-1.8, 1.8), rng.uniform(-1.3, 0.3), 0.06), 1.0, crater, 12)
        o.scale = (rng.uniform(0.06, 0.12), rng.uniform(0.06, 0.1), rng.uniform(0.05, 0.08))
    black = mat("blackSky", (0.018, 0.018, 0.024), clay=0.2)
    MR = (2.05, 1.45, 1.95)
    vs = []

    def mell(u, f, s=1.0):
        return (MX + s * MR[0] * math.cos(u) * math.cos(f), -0.15 + s * MR[1] * math.sin(u) * math.cos(f),
                s * MR[2] * math.sin(f))
    sub = 20
    fs = []
    for a in range(sub + 1):
        for b in range(sub + 1):
            vs.append(mell(math.pi * a / sub, math.pi / 2 * b / sub))
    for a in range(sub):
        for b in range(sub):
            i = a * (sub + 1) + b
            fs.append((i, i + 1, i + sub + 2, i + sub + 1))
    me = bpy.data.meshes.new("moonSky")
    me.from_pydata(vs, [], fs)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("moonSky", me)
    sc.collection.objects.link(o)
    o.modifiers.new("solid", "SOLIDIFY").thickness = 0.06
    me.materials.append(black)
    _arch("moonRim", [(MX + MR[0] * math.cos(math.pi * k / 32), -0.15, MR[2] * math.sin(math.pi * k / 32))
                      for k in range(33)], 0.06, rim_m)
    msun = _sun("moonSun", 0.24, sun_m, ray_m)
    msun.location = MOON_SUN
    a = MOON_SUN - V((MX + 0.2, 0.15, 0.0))
    arm2 = kit.cyl("moonArm", tuple(V((MX + 0.2, 0.15, 0.0)) + a / 2), 0.035, a.length, M["trim"], 12)
    arm2.rotation_euler = a.to_track_quat("Z", "Y").to_euler()
    kit.cyl("moonPost", (MX + 0.2, 0.2, 0.08), 0.12, 0.14, M["baseB"], 16)

    # ---- light ----
    key = M["_key"]
    key.location = (-8, -12, 14)
    key.data.energy, key.data.size = 2400, 7.0
    key.rotation_euler = (V((0, 0, 1.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 520, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (4, -11, 2.5)
    o.rotation_euler = (V((0, 0, 1.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, O


def _blend(a, b, k):
    return a[0].lerp(b[0], k), kit.lerp(a[1], b[1], k)


def air_mass(elev_deg):
    """Kasten-Young air mass: how much air the light crosses, relative to a Sun straight overhead."""
    z = 90.0 - elev_deg
    return 1.0 / (math.cos(math.radians(z)) + 0.50572 * (96.07995 - z) ** -1.6364)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    # sky
    for tile in O["tiles"]:
        tile["o"].color = (*sky_col(t, tile), 1)
    # Sun
    a = arm_angle(t)
    S = sun_pos(a)
    O["sun"].location = S
    O["sun"].rotation_euler.y = 0.15 * t
    w = 1 + 0.02 * math.sin(t * 2.4)
    O["sun"].scale = (w, w, w)
    hub = PIV + V((0, 0, 0.18))
    v = S - hub
    O["arm"].scale = (1, 1, v.length - SUN_R)
    O["arm"].location = hub + v.normalized() * (v.length - SUN_R) * 0.5
    O["arm"].rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    O["slight"].location = S + V((0, -0.9, 0))
    # air specks
    for k, (o, p) in enumerate(zip(O["specks"], SPECKS)):
        s = kit.pop(t, T_AIR + 0.011 * k, 0.3)
        for th in HITS.get(k, ()):
            if th <= t < th + 0.4:
                s *= 1 + 0.7 * math.sin(math.pi * (t - th) / 0.4)
        o.scale = (s, s, s)
        o.location = (p.x + 0.025 * math.sin(t * 1.7 + k), p.y, p.z + 0.025 * math.sin(t * 1.3 + 2.1 * k))
    # beads
    used = set()
    for e in EVENTS:
        if e["t0"] - 0.01 <= t <= e["t1"] + 0.32:
            p, s = ev_pos(e, t)
            if p is None:
                continue
            used.add(e["slot"])
            for j, b in enumerate(O["beads"][e["slot"]]):
                q, sq = ev_pos(e, t - 0.035 * j) if j else (p, s)
                if q is None or sq <= 0:
                    b.scale = (0, 0, 0)
                    continue
                b.location, b.scale = q, (sq, sq, sq)
                b.color = (*C[e["col"]], 1)
    for k, slot in enumerate(O["beads"]):
        if k not in used:
            for b in slot:
                b.scale = (0, 0, 0)
    # VOCÊ
    you = O["you"]
    look = 0.0
    if t < T_CLEAR:
        g = kit.ramp(t, 0.3, 1.0) - 2 * kit.ramp(t, 1.4, 2.1) + kit.ramp(t, 2.4, 2.9)
        look = 0.55 * g
        tilt = 0.42
    else:
        tilt = 0.32
    turn = kit.ramp(t, T_SW0 + 0.2, T_SW1) * (1 - kit.ramp(t, T_MOON1, T_BACK0))
    tilt = kit.lerp(tilt, 0.05, turn)
    tilt = kit.lerp(tilt, 0.0, kit.ramp(t, T_BACK0, T_BACK1))
    ang = -math.pi / 2 + look + 0.25 * kit.ramp(t, T_CLEAR, T_NOON) * (1 - turn)
    ang = kit.lerp(ang, -0.35, turn)
    ang = kit.lerp(ang, -math.pi / 2, kit.ramp(t, T_BACK0, T_BACK1)) if t > T_MOON1 else ang
    hop = 0.0
    for e in EVENTS:
        if e["kind"] == "eye" and e["t1"] <= t < e["t1"] + 0.3:
            hop = max(hop, 0.07 * math.sin(math.pi * (t - e["t1"]) / 0.3))
    cheer = kit.ramp(t, T_CHEER, T_CHEER + 0.3) * (1 - kit.ramp(t, T_CARD - 0.4, T_CARD))
    hop += 0.11 * abs(math.sin((t - T_CHEER) * 6.5)) * cheer
    squint = T_SUNSET + 1.6 < t < T_SUNSET_END + 0.6
    kit.pose_person(you, (YOU[0], YOU[1], 0.03 + hop), (math.cos(ang), math.sin(ang)), False, t, 1.0,
                    squint=squint, arms_up=cheer > 0.5)
    _head(you, tilt)
    you["parts"]["arrow"].scale = (1 - kit.ramp(t, T_CARD - 0.4, T_CARD),) * 3

    # camera: wide; in on VOCÊ and out; over to the Moon and back
    wide = (V((0.0, 0.0, 1.95)), 100.0)
    close = (V((YOU[0] + 0.3, YOU[1], 1.65)), 165.0)
    moon = (V((MX - 0.1, 0.0, 0.95)), 150.0)
    cam = _blend(wide, close, kit.ramp(t, T_PUSH0, T_PUSH1))
    cam = _blend(cam, wide, kit.ramp(t, T_OUT0, T_OUT1))
    cam = _blend(cam, moon, kit.ramp(t, T_MOON0, T_MOON1))
    cam = _blend(cam, wide, kit.ramp(t, T_BACK0, T_BACK1))
    tgt, lens = cam
    kit.aim(M, tgt, az=-90, el=11, dist=40.0, lens=lens, focus=(tgt.x, YOU[1] + 0.4, tgt.z))
    M["_cam"].data.dof.aperture_fstop = 1.6 * (lens / 100.0)

    # numbers for the overlay
    sw = kit.ramp(t, T_SW0, T_SW1)
    elev = 80.0 * (1 - sw)
    b, r = scatter_counts(t)
    ncol = 0
    for col in ("R", "O", "Y", "G", "B", "V"):
        first = min(e["t0"] for e in EVENTS if e["col"] == col)
        ncol += t >= first + 0.2
    hk = 0.86 * YOU_S + hop
    pts = {"you": (YOU[0], YOU[1], 0.03 + hop + 1.92 * YOU_S), "sun": tuple(S + V((0, 0, SUN_R + 0.35))),
           "sunc": tuple(S), "skyL": tuple(ell(2.9, 0.62)), "skyR": tuple(ell(0.24, 0.62)),
           "skytop": tuple(ell(1.57, 1.15)), "speck": tuple(SPECKS[min(range(len(SPECKS)),
                                                                     key=lambda k: (SPECKS[k] - V((1.6, -0.6, 1.6))).length)]),
           "eye": (YOU[0], YOU[1] - 0.3, 0.03 + hk), "moon": (MX - 1.2, -0.3, 0.3), "moonsky": (MX - 0.6, 0.3, 1.6),
           "msun": tuple(MOON_SUN + V((0, 0, 0.45)))}
    return {"pts": pts, "blue": b, "red": r, "elev": round(elev, 2), "am": round(air_mass(max(elev, 0.0)), 3),
            "ncol": ncol, "sw": round(sw, 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

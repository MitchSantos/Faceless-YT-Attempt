"""CuboLab: "Por que o avião não cai?" (a clay airliner over a scrolling clay landscape, and a clay wind tunnel).

Two models on the desk. The AIRLINER (roof cut away over the cabin, cube passengers inside) hangs over a strip of
fields that scrolls under it (the speed). The WIND TUNNEL is a big slice of wing on a rod with rows of clay air
beads flowing past it.
  1. The myth ("equal transit time": the air over the top must meet the air underneath at the back edge) is raced
     with two coloured beads. As in real wind tunnels, the top bead gets to the back edge EARLIER, not together.
  2. The real answer: the wing is tilted (angle of attack) and curved, so it turns a lot of air DOWN (downwash);
     by action and reaction the air pushes the wing UP. Lower pressure on top, higher below: same force, two ways
     of describing it.
  3. Slower (speed 100% -> 80%) means less air pushed down: lift goes with speed squared, 0,8^2 x 70 t = 45 t < 70 t,
     so the plane sinks; flaps out (more curve) push enough air down at the low speed again (back to 70 t).
  4. All engines off at 10 km: an airliner glides more than 100 km (roughly 15 m forward for each 1 m down).
     The model glides at that same 15:1 ratio (sink speed = ground speed / 15).
    python tools/explainer/aviao.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import bisect
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
import bmesh  # noqa: E402  (after bpy)

bpy = kit.bpy
V = kit.Vector
END = 46.0
N = int(END * FPS)

# ---- timing (keep in step with aviao_overlay.py) ----
T_CUT1 = 3.4                                   # cut: airliner -> wind tunnel
T_RACE0, RACE_SLOW = 5.4, 0.80                 # the myth race starts; race beads move at this share of the flow
T_TILT0, T_TILT1 = 13.6, 15.4                  # the wing tilts (angle of attack)
T_DOWN, T_UP, T_PRESS = 17.2, 19.0, 22.4       # the big "air goes down" arrow, the lift arrow, the pressure signs
T_CUT2 = 26.4                                  # cut: wind tunnel -> airliner
T_SLOW0, T_SLOW1 = 28.0, 29.0                  # it slows down (100% -> 80%) ...
T_SINK0 = 28.6                                 # ... and starts to sink
T_FLAP0, T_FLAP1 = 30.4, 31.4                  # flaps out
T_OFF = 34.2                                   # all engines off
T_GLIDE0, T_ANS, T_CARD = 34.6, 39.6, 41.0

# ---- wind tunnel layout ----
WX, WZ = 0.3, 2.4                              # wing pivot
CH = 3.6                                       # chord
HC = CH / 2
SPAN = 1.7
PY = -1.0                                      # the plane the air beads move in (just in front of the wing's end)
AX0, AX1 = -4.7, 4.7                           # air beads enter / leave
ROWS = [-2.05, -1.62, -1.2, -0.8, -0.42, 0.42, 0.8, 1.2, 1.62, 2.05]
TOP_ROW, BOT_ROW = 5, 4                        # the rows the race beads ride on
PER_ROW = 24
V_AIR = 1.5
START_X = -2.8
AOA0, AOA1 = 1.5, 9.0                          # degrees, before / after the tilt

# ---- airliner layout (plane-local: nose to -x, up +z, left wing to -y) ----
PX, PZ = 60.0, 5.4                             # where the plane hangs
R = 1.35                                       # fuselage radius
CAB0, CAB1 = -4.7, -0.6                        # the cut-away cabin
ROW_X = [-4.05, -3.15, -2.25, -1.35]
SEAT_Y = [-0.92, -0.42, 0.42, 0.92]
YOU_SEAT = (3, 0)                              # last row, left window
FLOOR = -0.62
SEAT_TOP = -0.20
GROUND_L, TILE = 36.0, 2.0
SPEED_FAST = 5.0
CAM_AZ, CAM_EL, CAM_W = -150.0, 20.0, 10.5            # the airliner shot: azimuth, elevation, frame width


# --------------------------------------------------------------------------------------------- airfoil
def naca(xc, m=0.06, p=0.4, th=0.17):
    """(camber, half thickness) at xc in 0..1, in chord units."""
    yt = 5 * th * (0.2969 * math.sqrt(max(xc, 0.0)) - 0.1260 * xc - 0.3516 * xc ** 2 + 0.2843 * xc ** 3
                   - 0.1036 * xc ** 4)
    yc = m / p ** 2 * (2 * p * xc - xc * xc) if xc < p else m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * xc - xc * xc)
    return yc, yt


NP = 36
_XS = [0.5 - 0.5 * math.cos(math.pi * k / NP) for k in range(NP + 1)]      # cosine spacing, 0..1
PROFILE_U = [((xc - 0.5) * CH, (naca(xc)[0] + naca(xc)[1]) * CH) for xc in _XS]
PROFILE_L = [((xc - 0.5) * CH, (naca(xc)[0] - naca(xc)[1]) * CH) for xc in _XS]


def aoa_at(t):
    return AOA0 + (AOA1 - AOA0) * kit.ramp(t, T_TILT0, T_TILT1)


def lift_k(t):
    """0..1: how hard the wing is turning the air (drives the downwash bend)."""
    return 0.28 + 0.72 * kit.ramp(t, T_TILT0, T_TILT1 + 0.4)


def _rot(x, z, a):
    """Rotate a profile point by the angle of attack (leading edge up)."""
    c, s = math.cos(a), math.sin(a)
    return x * c + z * s, -x * s + z * c


def surf(a):
    """World (x, z) polylines of the upper and lower surface for angle a (radians)."""
    up = [_rot(x, z, a) for x, z in PROFILE_U]
    lo = [_rot(x, z, a) for x, z in PROFILE_L]
    return up, lo


def interp(poly, x):
    if x <= poly[0][0]:
        return poly[0][1]
    for (x0, z0), (x1, z1) in zip(poly, poly[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0 + 1e-9)
    return poly[-1][1]


def speed_factor(dx, h):
    """Air is faster over the top of the wing and slower underneath."""
    w = max(0.0, 1 - (dx / (HC + 0.9)) ** 2) ** 2
    if h > 0:
        return 1 + 0.80 * w * math.exp(-(h - 0.42) / 0.9)
    return 1 - 0.36 * w * math.exp(-(-h - 0.42) / 0.9)


def _tables():
    """Per row: (times, xs) of a bead's travel from AX0 to AX1 (deterministic, at import)."""
    out = []
    for h in ROWS:
        ts, xs, x, tt, dt = [0.0], [AX0], AX0, 0.0, 1 / 480
        while x < AX1:
            x += V_AIR * speed_factor(x - WX, h) * dt
            tt += dt
            ts.append(tt)
            xs.append(x)
        out.append((ts, xs))
    return out


TABLES = _tables()


def x_of(row, tau):
    ts, xs = TABLES[row]
    tau = min(max(tau, 0.0), ts[-1])
    j = min(bisect.bisect_left(ts, tau), len(ts) - 1)
    if j == 0:
        return xs[0]
    k = (tau - ts[j - 1]) / (ts[j] - ts[j - 1])
    return xs[j - 1] + (xs[j] - xs[j - 1]) * k


def tau_of(row, x):
    ts, xs = TABLES[row]
    j = min(bisect.bisect_left(xs, x), len(xs) - 1)
    return ts[j]


def air_z(x, h, a, k, up, lo):
    """Height of an air bead at x on the row that started at height h (relative to the wing)."""
    dx = x - WX
    lw = math.sin(a) * HC + 0.10                            # how far the leading edge sits above the pivot
    if dx < -HC:
        S = lw * 0.6 * math.exp((dx + HC) / 0.9)           # a little upwash ahead of the wing
    elif dx <= HC:
        u = (dx + HC) / CH
        S = kit.lerp(lw * 0.6, -math.sin(a) * HC - 0.55 * k, kit.smooth(u) * 0.6 + 0.4 * u)
    else:
        S = -math.sin(a) * HC - 0.55 * k - 2.1 * k * (1 - math.exp(-(dx - HC) / 1.6))
    z = h + S * math.exp(-abs(h) / 3.2)
    if abs(dx) < HC + 0.25:                                 # hug the surface without touching it
        if h > 0:
            zs = interp(up, dx) + 0.16
            z = max(z, zs + (h - 0.42) * 0.85) if h < 1.0 else max(z, zs + 0.3)
        else:
            zs = interp(lo, dx) - 0.16
            z = min(z, zs + (h + 0.42) * 0.85) if h > -1.0 else min(z, zs - 0.3)
    return WZ + z


RACE_TE = {}


def race_x(row, t):
    t0 = tau_of(row, START_X)
    return x_of(row, t0 + max(0.0, t - T_RACE0) * RACE_SLOW)


def _race_times():
    """Video time when each race bead reaches the back edge of the wing."""
    a = math.radians(AOA0)
    te = WX + _rot(HC, 0.0, a)[0]
    for row in (TOP_ROW, BOT_ROW):
        ta = tau_of(row, START_X)
        tb = tau_of(row, te)
        RACE_TE[row] = T_RACE0 + (tb - ta) / RACE_SLOW
    return te


TE_X = _race_times()


# --------------------------------------------------------------------------------------------- airliner timing
def _speed(t):
    """Ground speed of the scrolling landscape (model units / s)."""
    s = SPEED_FAST
    s = kit.lerp(s, 0.8 * SPEED_FAST, kit.ramp(t, T_SLOW0, T_SLOW1))
    s = kit.lerp(s, 0.66 * SPEED_FAST, kit.ramp(t, T_OFF, T_GLIDE0 + 1.0))
    return s


def _integrals():
    dt = 1 / 240
    n = int((END + 1) / dt) + 2
    scroll, sink = [0.0], [0.0]
    for j in range(1, n):
        t = j * dt
        v = _speed(t)
        scroll.append(scroll[-1] + v * dt)
        sink.append(sink[-1] + sink_rate(t, v) * dt)
    return dt, scroll, sink


def lift_frac(t):
    """Lift / weight on the airliner (the overlay shows 70 t x this). Speed 0,8 -> 0,64; flaps restore it."""
    sp = 1 - 0.2 * kit.ramp(t, T_SLOW0, T_SLOW1)
    f = sp * sp
    f = kit.lerp(f, 1.0, kit.ramp(t, T_FLAP0, T_FLAP1 + 0.3))
    return f


def sink_rate(t, v):
    if t < T_OFF:
        lack = 1 - lift_frac(t)                  # 0 .. 0,36
        rate = 1.6 * lack * kit.ramp(t, T_SINK0, T_SINK0 + 0.6)
        return rate * (1 - kit.ramp(t, T_FLAP1, T_FLAP1 + 0.5))
    return v / 15.0 * kit.ramp(t, T_GLIDE0, T_GLIDE0 + 0.8)


_DT, _SCROLL, _SINK = _integrals()


def _sample(arr, t):
    f = max(t, 0.0) / _DT
    j = min(int(f), len(arr) - 2)
    return arr[j] + (arr[j + 1] - arr[j]) * (f - j)


def scroll_at(t):
    return _sample(_SCROLL, t)


def plane_z(t):
    return PZ - _sample(_SINK, t)


def glide_km(t):
    """Distance glided for the counter: 0 at the start of the glide, 100 (km) when the answer lands."""
    if t < T_GLIDE0:
        return 0.0
    return 100.0 * min(1.0, (scroll_at(t) - scroll_at(T_GLIDE0)) / (scroll_at(T_ANS) - scroll_at(T_GLIDE0)))


def pitch_at(t):
    p = 0.0
    p = kit.lerp(p, 7.0, kit.ramp(t, T_SINK0, T_SINK0 + 1.4))          # nose up, sinking anyway
    p = kit.lerp(p, 2.5, kit.ramp(t, T_FLAP0 + 0.3, T_FLAP1 + 0.8))
    p = kit.lerp(p, -1.5, kit.ramp(t, T_GLIDE0, T_GLIDE0 + 1.2))
    return math.radians(p)


def flap_at(t):
    return kit.ramp(t, T_FLAP0, T_FLAP1) * (1 - kit.ramp(t, T_OFF - 1.0, T_OFF))


# --------------------------------------------------------------------------------------------- meshes
def mesh(name, verts, faces, m, bevel=0.0, seg=3):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    if bevel > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, seg, "ANGLE", math.radians(35)
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    me.materials.append(m)
    return o


def hexa(name, quadA, quadB, m, bevel=0.05):
    """A six-sided block from two matching quads (e.g. a wing's root and tip sections)."""
    v = list(quadA) + list(quadB)
    f = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    return mesh(name, v, f, m, bevel)


def section(x, y, z, chord, th):
    """Quad (LE top, TE top, TE bottom, LE bottom) of a flat wing section with its leading edge at (x, y, z)."""
    return [(x, y, z + th / 2), (x + chord, y, z + th * 0.25), (x + chord, y, z - th * 0.25), (x, y, z - th / 2)]


def tube(name, x0, x1, r_out, r_in, phi, m, n=40):
    """A trough: the bottom part of a tube (angles -phi..phi from straight down), open on top."""
    arc = [-phi + 2 * phi * k / n for k in range(n + 1)]
    v = []
    for x in (x0, x1):
        for r in (r_out, r_in):
            v += [(x, r * math.sin(a), -r * math.cos(a)) for a in arc]
    m1 = n + 1

    def ix(xi, ri, k):
        return (xi * 2 + ri) * m1 + k

    f = []
    for k in range(n):
        f.append((ix(0, 0, k), ix(0, 0, k + 1), ix(1, 0, k + 1), ix(1, 0, k)))      # outside
        f.append((ix(0, 1, k), ix(1, 1, k), ix(1, 1, k + 1), ix(0, 1, k + 1)))      # inside
        f.append((ix(0, 0, k), ix(0, 1, k), ix(0, 1, k + 1), ix(0, 0, k + 1)))      # front end
        f.append((ix(1, 0, k), ix(1, 0, k + 1), ix(1, 1, k + 1), ix(1, 1, k)))      # back end
    for k in (0, n):
        f.append((ix(0, 0, k), ix(1, 0, k), ix(1, 1, k), ix(0, 1, k)))              # the cut rims
    return mesh(name, v, f, m, 0.035)


def airfoil(name, m):
    loop = list(reversed(PROFILE_U)) + PROFILE_L[1:-1]
    v = [(x, y, z) for y in (-SPAN / 2, SPAN / 2) for x, z in loop]
    n = len(loop)
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh(name, v, f, m, 0.07, 4)


def arrow(name, length, r, m, head=2.2):
    """An arrow along +z from the origin: shaft and a cone head (head length = head x r)."""
    hl = head * r
    shaft = kit.cyl(name + "Shaft", (0, 0, (length - hl) / 2), r * 0.55, length - hl, m, 24)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r * 1.35, depth=hl, location=(0, 0, length - hl / 2))
    tip = bpy.context.object
    for p in tip.data.polygons:
        p.use_smooth = True
    b = tip.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = 0.04, 3, "ANGLE", math.radians(50)
    tip.data.materials.append(m)
    return kit.group(name, [shaft, tip])


def area(sc, name, energy, loc, tgt, size, col=(1.0, 0.86, 0.7)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.color, d.size = energy, col, size
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# --------------------------------------------------------------------------------------------- the airliner
def wing_le(y):
    """Leading-edge x, height and chord of the main wing at span |y| (plane-local)."""
    k = (abs(y) - (R - 0.2)) / (8.0 - (R - 0.2))
    return kit.lerp(-0.4, 3.1, k), kit.lerp(-0.80, -0.20, k), kit.lerp(3.4, 1.2, k), kit.lerp(0.34, 0.14, k)


def build_plane(M, rng):
    body = mat("body", (0.90, 0.86, 0.78))
    stripe = mat("stripe", (0.66, 0.30, 0.20))
    tailc = mat("tailBlue", (0.30, 0.40, 0.55))
    win = mat("window", (0.10, 0.11, 0.14), 0.4, clay=0.1)
    wing = M["accent"]
    inner = mat("cabinIn", (0.84, 0.78, 0.66))
    carpet = mat("carpet", (0.36, 0.38, 0.46))
    seat_m = [mat("seatA", (0.30, 0.36, 0.52)), mat("seatB", (0.26, 0.31, 0.46))]
    parts = []
    rot_x = (0, math.pi / 2, 0)
    # fuselage: front, the cut-away cabin trough, rear, nose and tail cone
    parts.append(kit.cyl("fuseFront", ((-7.4 + CAB0) / 2, 0, 0), R, CAB0 + 7.4, body, 48, rot_x))
    parts.append(tube("cabin", CAB0, CAB1, R, R - 0.12, math.radians(78), body))
    parts.append(kit.cyl("fuseRear", ((CAB1 + 6.2) / 2, 0, 0), R, 6.2 - CAB1, body, 48, rot_x))
    nose = kit.ball("nose", (-7.4, 0, -0.08), 1.0, body, 48)
    nose.scale = (2.0, R * 0.995, R * 0.94)
    parts.append(nose)
    tail = kit.ball("tailCone", (6.2, 0, 0.18), 1.0, body, 48)
    tail.scale = (2.9, R * 0.97, R * 0.84)
    parts.append(tail)
    # the cockpit windows and the passenger windows (both sides), the stripe
    for sy in (-1, 1):
        for k in range(4):
            parts.append(box("cockpit", (-8.35 + 0.34 * k, sy * (0.62 + 0.06 * k), 0.42), (0.26, 0.5, 0.2), win, 0.05,
                             rot=sy * (0.9 - 0.1 * k)))
        xs = [CAB0 - 2.3 + 0.5 * k for k in range(5)] + [CAB1 + 0.55 + 0.5 * k for k in range(11)]
        for x in xs:
            parts.append(box("window", (x, sy * (R - 0.02), 0.22), (0.20, 0.08, 0.28), win, 0.035))
        parts.append(box("stripe", (-1.0, sy * (R - 0.03), -0.22), (12.4, 0.07, 0.14), stripe, 0.03))
        parts.append(box("door", (-6.0, sy * (R - 0.02), -0.05), (0.62, 0.06, 1.1), mat("doorLine", (0.80, 0.75, 0.66)), 0.05))
    # the cabin inside: floor, seats
    parts.append(box("floor", ((CAB0 + CAB1) / 2, 0, FLOOR), (CAB1 - CAB0 - 0.05, 2.3, 0.08), carpet, 0.02))
    for x in ROW_X:
        for k, y in enumerate(SEAT_Y):
            sm = seat_m[(k + int(x)) % 2]
            parts.append(box("seat", (x, y, (FLOOR + SEAT_TOP) / 2), (0.50, 0.46, SEAT_TOP - FLOOR), sm, 0.06))
            parts.append(box("seatBack", (x + 0.30, y, SEAT_TOP + 0.30), (0.13, 0.46, 0.78), sm, 0.05))
    # the wings (the subject: teal), engines, the tail
    for sy in (-1, 1):
        x0, z0, c0, th0 = wing_le(R - 0.2)
        x1, z1, c1, th1 = wing_le(8.0)
        parts.append(hexa("wing", section(x0, sy * (R - 0.2), z0, c0, th0), section(x1, sy * 8.0, z1, c1, th1), wing, 0.06))
        parts.append(box("tipFin", (x1 + c1 * 0.6, sy * 8.0, z1 + 0.36), (0.9, 0.08, 0.7), wing, 0.035))
        ex, ez, ec, _ = wing_le(3.1)
        parts.append(kit.cyl("engine", (ex - 0.55, sy * 3.1, ez - 0.62), 0.48, 2.1, body, 40, rot_x))
        parts.append(kit.cyl("intake", (ex - 1.62, sy * 3.1, ez - 0.62), 0.38, 0.06, M["dark"], 32, rot_x))
        parts.append(kit.cyl("exhaust", (ex + 0.58, sy * 3.1, ez - 0.62), 0.28, 0.3, M["dark"], 24, rot_x))
        parts.append(box("pylon", (ex + 0.1, sy * 3.1, ez - 0.22), (1.4, 0.14, 0.4), body, 0.05))
        # the stabiliser
        parts.append(hexa("stab", section(5.6, sy * 0.4, 0.45, 2.0, 0.2), section(7.4, sy * 3.4, 0.75, 0.9, 0.1), tailc, 0.04))
    fin = hexa("fin", [(5.2, -0.13, 0.8), (8.0, -0.06, 0.9), (8.0, 0.06, 0.9), (5.2, 0.13, 0.8)],
               [(7.4, -0.08, 3.9), (8.5, -0.04, 3.9), (8.5, 0.04, 3.9), (7.4, 0.08, 3.9)], tailc, 0.04)
    parts.append(fin)
    plane = kit.group("plane", parts, (PX, 0, PZ))
    # flaps: slide out backward and tilt down from under the inner wing
    flaps = []
    for sy in (-1, 1):
        ya, yb = R + 0.1, 4.6
        xa, za, ca, _ = wing_le(ya)
        xb, zb, cb, _ = wing_le(yb)
        ha, hb = V((xa + ca - 0.35, sy * ya, za - 0.12)), V((xb + cb - 0.35, sy * yb, zb - 0.12))
        mid = (ha + hb) / 2
        q = [(p.x - mid.x, p.y - mid.y, p.z - mid.z) for p in (ha, hb)]
        fl = hexa("flap", [(q[0][0], q[0][1], q[0][2] + 0.05), (q[0][0] + 0.75, q[0][1], q[0][2]),
                           (q[0][0] + 0.75, q[0][1], q[0][2] - 0.04), (q[0][0], q[0][1], q[0][2] - 0.07)],
                  [(q[1][0], q[1][1], q[1][2] + 0.05), (q[1][0] + 0.6, q[1][1], q[1][2]),
                   (q[1][0] + 0.6, q[1][1], q[1][2] - 0.04), (q[1][0], q[1][1], q[1][2] - 0.07)],
                  mat("flapC", (0.02, 0.34, 0.33)), 0.025)
        fl.parent = plane
        fl.location = mid
        fl.rotation_mode = "AXIS_ANGLE"
        ax = (hb - ha).normalized()
        flaps.append(dict(o=fl, mid=mid, ax=ax, sy=sy))
    # thrust streaks behind the engines
    streak_m = mat("streak", (0.95, 0.92, 0.86))
    streaks = []
    for sy in (-1, 1):
        ex, ez, _, _ = wing_le(3.1)
        for k in range(5):
            o = box("streak", (0, 0, 0), (0.55, 0.09, 0.09), streak_m, 0.04)
            o.parent = plane
            streaks.append(dict(o=o, x0=ex + 0.9, y=sy * 3.1, z=ez - 0.62 + 0.12 * ((k % 3) - 1), ph=k / 5))
    # passengers
    pax = []
    for ri, x in enumerate(ROW_X):
        for si, y in enumerate(SEAT_Y):
            you = (ri, si) == YOU_SEAT
            p = kit.person(M, rng, you=you, marker=False)
            p["size"] = 0.80 if not you else 0.88
            p["root"].parent = plane
            p["seat"] = (x, y)
            p["you"] = you
            p["ph"] = rng.uniform(0, 6.28)
            pax.append(p)
    return plane, flaps, streaks, pax


def build_ground(M, rng):
    """The landscape strip under the airliner: field tiles, trees and houses that scroll."""
    fields = [mat(f"field{k}", c) for k, c in enumerate([(0.42, 0.56, 0.30), (0.56, 0.60, 0.32), (0.72, 0.60, 0.34),
                                                         (0.36, 0.48, 0.28), (0.62, 0.48, 0.30)])]
    road = mat("road", (0.30, 0.28, 0.27))
    roof = mat("roof", (0.70, 0.32, 0.22))
    items = []
    ny = 6
    ncol = int(GROUND_L / TILE)
    for i in range(ncol):
        for j in range(ny):
            y = -5.5 + j * TILE
            if j == 2:
                o = box("road", (0, 0, 0), (TILE + 0.01, 0.5, 0.05), road, 0.01)
                items.append(dict(o=o, x0=i * TILE, y=y - 0.72, z=0.03, sx=1.0))
            o = box("field", (0, 0, 0), (TILE - 0.08, 1.38 if j == 2 else TILE - 0.08, 0.08),
                    fields[rng.randrange(5)], 0.03)
            items.append(dict(o=o, x0=i * TILE, y=y + (0.27 if j == 2 else 0.0), z=0.04, sx=1.0))
    for k in range(26):
        x0, y = rng.uniform(0, GROUND_L), rng.choice([-5.0, -4.2, -1.5, -0.6, 1.3, 2.3, 3.5])
        s = rng.uniform(0.7, 1.1)
        tr = kit.group("tree", [box("trunk", (0, 0, 0.2 * s), (0.14 * s, 0.14 * s, 0.4 * s), M["shelf"], 0.03),
                                kit.ball("crown", (0, 0, 0.62 * s), 0.32 * s, M["leaf"], 16)])
        items.append(dict(o=tr, x0=x0, y=y, z=0.08, sx=1.0))
    for k in range(7):
        x0, y = rng.uniform(0, GROUND_L), rng.choice([-3.4, 0.7, 2.9])
        h = kit.group("house", [box("house", (0, 0, 0.25), (0.7, 0.55, 0.5), M["white"], 0.04),
                                box("roof", (0, 0, 0.58), (0.8, 0.65, 0.2), roof, 0.06)])
        items.append(dict(o=h, x0=x0, y=y, z=0.08, sx=1.0))
    return items


# --------------------------------------------------------------------------------------------- build
def build():
    rng = random.Random(28)
    sc, M = kit.start("B")
    O = dict(M=M)
    # ---- the wind tunnel ----
    kit.slab(M, 9.6, 3.4, top=M["floor"][1])
    box("tunnelWall", (0, 1.9, 3.6), (10.2, 0.3, 8.6), mat("tunnelWall", (0.30, 0.38, 0.44)), 0.08)
    box("tunnelRoof", (0, 0.4, 7.9), (10.2, 3.2, 0.3), M["baseB"], 0.08)
    for sx in (-1, 1):
        box("tunnelPost", (sx * 5.0, 0.4, 3.9), (0.3, 3.2, 7.8), M["baseB"], 0.08)
    box("rod", (WX, 0.0, (WZ - 0.2) / 2), (0.14, 0.14, WZ - 0.2), M["dark"], 0.04)
    kit.cyl("rodFoot", (WX, 0.0, 0.08), 0.42, 0.12, M["dark"], 32)
    O["wing"] = airfoil("tunnelWing", M["accent"])
    O["wing"].location = (WX, 0, WZ)
    air_m = mat("air", (0.88, 0.91, 0.92))
    O["air"] = [[kit.ball("air", (0, 0, 0), 0.075, air_m, 12) for _ in range(PER_ROW)] for _ in ROWS]
    O["race"] = [kit.ball("raceTop", (0, 0, 0), 0.17, M["red"], 32),
                 kit.ball("raceBot", (0, 0, 0), 0.17, mat("gold", (0.92, 0.66, 0.16)), 32)]
    line_m = M["white"]
    O["lines"] = []
    for x in (START_X, TE_X):
        O["lines"].append([box("dash", (x, PY + 0.05, WZ - 1.6 + 0.4 * k), (0.07, 0.05, 0.22), line_m, 0.02)
                           for k in range(9)])
    O["up"] = arrow("liftArrow", 2.0, 0.16, M["accent_glow"])
    O["down"] = arrow("airArrow", 2.0, 0.26, mat("airArrowM", (0.42, 0.60, 0.86)))
    lowp, highp = mat("lowP", (0.20, 0.42, 0.86)), mat("highP", (0.88, 0.30, 0.18))
    O["minus"] = [box("minus", (0, 0, 0), (0.6, 0.12, 0.17), lowp, 0.05) for _ in range(3)]
    O["plus"] = [kit.group("plus", [box("plusH", (0, 0, 0), (0.5, 0.1, 0.15), highp, 0.05),
                                    box("plusV", (0, 0, 0), (0.15, 0.1, 0.5), highp, 0.05)]) for _ in range(3)]
    key = M["_key"]
    key.location = (-7, -12, 12)
    key.data.energy, key.data.size = 1600, 7.0
    key.rotation_euler = (V((0.5, 0, 2.4)) - key.location).to_track_quat("-Z", "Y").to_euler()
    area(sc, "fillT", 380, (8, -10, 5), (0, 0, 2.4), 6.0, (1.0, 0.9, 0.8))

    # ---- the airliner set ----
    box("setBase", (PX, -0.5, -0.36), (GROUND_L + 0.3, 12.6, 0.5), M["baseA"], 0.08)
    box("setRim", (PX, -0.5, -0.07), (GROUND_L + 0.12, 12.42, 0.12), M["baseB"], 0.04)
    box("setTop", (PX, -0.5, -0.01), (GROUND_L, 12.3, 0.04), mat("soil", (0.40, 0.34, 0.24)), 0.01)
    box("sky", (PX, 7.0, 7), (70, 0.4, 30), mat("skyWall", (0.46, 0.58, 0.66)), 0.0)
    cloud_m = mat("cloud", (0.94, 0.92, 0.88))
    O["clouds"] = []
    for k in range(7):
        parts = []
        for j in range(4):
            parts.append(kit.ball("puff", (j * 0.55 - 0.8, 0, 0.12 * (j % 2)), 0.42 + 0.12 * (j % 3 == 1), cloud_m, 20))
        g = kit.group("cloud", parts)
        s = rng.uniform(0.9, 1.6)
        O["clouds"].append(dict(o=g, x0=k * GROUND_L / 7 + rng.uniform(-1, 1), y=rng.uniform(4.6, 6.2),
                                z=rng.uniform(6.0, 13.0), s=s))
    O["ground"] = build_ground(M, rng)
    O["plane"], O["flaps"], O["streaks"], O["pax"] = build_plane(M, rng)
    O["pup"] = arrow("planeLift", 3.4, 0.30, M["accent_glow"])
    O["pdown"] = arrow("planeWeight", 2.8, 0.30, mat("weightM", (0.62, 0.22, 0.14)))
    O["pdown"].rotation_euler = (math.pi, 0, 0)
    O["puffs"] = [kit.ball("smoke", (0, 0, 0), 0.25, mat("smoke", (0.55, 0.53, 0.50)), 16) for _ in range(6)]
    area(sc, "keyP", 5200, (PX - 14, -20, 22), (PX, 0, 4), 12.0)
    area(sc, "fillP", 900, (PX + 16, -16, 6), (PX, 0, 4), 10.0, (1.0, 0.9, 0.8))
    return sc, O


# --------------------------------------------------------------------------------------------- pose
def _hide(o):
    o.scale = (0, 0, 0)


def pose_tunnel(O, t):
    a = math.radians(aoa_at(t))
    k = lift_k(t)
    up, lo = surf(a)
    O["wing"].rotation_euler = (0, a, 0)
    for r, (h, beads) in enumerate(zip(ROWS, O["air"])):
        tt = TABLES[r][0][-1]
        for j, b in enumerate(beads):
            tau = (t + tt * j / PER_ROW + 0.37 * r) % tt
            x = x_of(r, tau)
            s = kit.smooth((x - AX0) / 0.5) * kit.smooth((AX1 - x) / 0.5)
            if T_RACE0 - 0.5 < t < 13.0 and r in (TOP_ROW, BOT_ROW):
                s *= 1 - 0.55 * kit.ramp(t, T_RACE0 - 0.5, T_RACE0)          # quieter rows while the race runs
            b.location = (x, PY, air_z(x, h, a, k, up, lo))
            b.scale = (s, s, s)
    # the myth race
    race_on = kit.ramp(t, T_RACE0 - 0.6, T_RACE0 - 0.2) * (1 - kit.ramp(t, 12.6, 13.2))
    rp = {}
    for b, row in zip(O["race"], (TOP_ROW, BOT_ROW)):
        x = race_x(row, t)
        z = air_z(x, ROWS[row], a, k, up, lo)
        s = race_on * kit.smooth((AX1 - 0.2 - x) / 0.4)
        b.location, b.scale = (x, PY - 0.08, z), (s, s, s)
        rp[row] = (x, PY - 0.08, z)
    ls = kit.ramp(t, T_RACE0 - 1.2, T_RACE0 - 0.6) * (1 - kit.ramp(t, 12.6, 13.2))
    for line in O["lines"]:
        for d in line:
            d.scale = (ls, ls, ls)
    # arrows: air thrown down behind the wing, the wing pushed up
    te = (WX + _rot(HC, 0, a)[0], WZ + _rot(HC, 0, a)[1])
    ds = kit.pop(t, T_DOWN, 0.4)
    dn = O["down"]
    ang = math.radians(140)                                  # pointing down and back
    dn.location = (te[0] + 0.35, PY - 0.25, te[1] - 0.1)
    dn.rotation_euler = (0, ang, 0)
    dn.scale = (ds, ds, ds * (0.9 + 0.1 * math.sin(t * 4)))
    us = kit.pop(t, T_UP, 0.45)
    cp = (WX - 0.55, WZ + interp(up, -0.85) + 0.25)
    O["up"].location = (cp[0], PY - 0.3, cp[1])
    O["up"].scale = (us, us, us * (1 + 0.05 * math.sin(t * 5)))
    # pressure: minus over the top, plus underneath
    for j, o in enumerate(O["minus"]):
        s = kit.pop(t, T_PRESS + 0.15 * j, 0.35)
        dx = -1.25 + 1.05 * j
        o.location = (WX + dx + (0.0 if j != 1 else 0.35), PY - 0.2, WZ + interp(up, dx) + 0.62 + 0.06 * math.sin(t * 3 + j))
        o.scale = (s, s, s)
    for j, o in enumerate(O["plus"]):
        s = kit.pop(t, T_PRESS + 0.8 + 0.15 * j, 0.35)
        dx = -1.0 + 1.0 * j
        o.location = (WX + dx, PY - 0.2, WZ + interp(lo, dx) - 0.62 + 0.06 * math.sin(t * 3 + j))
        o.scale = (s, s, s)
    return rp, te, cp


def pose_plane(O, t):
    pl = O["plane"]
    z = plane_z(t)
    pitch = pitch_at(t)
    # a little life: bob and roll
    bob = 0.06 * math.sin(t * 1.3)
    roll = 0.02 * math.sin(t * 0.9 + 1)
    pl.location = (PX, 0, z + bob)
    pl.rotation_euler = (roll, pitch, 0)
    fk = flap_at(t)
    for f in O["flaps"]:
        o = f["o"]
        o.location = f["mid"] + V((0.75 * fk, 0, -0.12 * fk))
        ang = math.radians(28) * fk * (-1 if f["sy"] < 0 else 1)
        o.rotation_axis_angle = (ang, *f["ax"])
    on = 1 - kit.ramp(t, T_OFF, T_OFF + 0.3)
    for s in O["streaks"]:
        u = (t * 2.2 + s["ph"]) % 1.0
        o = s["o"]
        o.location = (s["x0"] + 3.2 * u, s["y"], s["z"])
        k = on * math.sin(math.pi * u)
        o.scale = (k, k, k)
    # the landscape and the clouds scroll back (the plane flies toward -x)
    sc_ = scroll_at(t)
    for g in O["ground"]:
        x = (g["x0"] + sc_) % GROUND_L - GROUND_L / 2
        k = kit.smooth((GROUND_L / 2 - abs(x)) / 1.2)
        g["o"].location = (PX + x, g["y"], g["z"])
        g["o"].scale = (k, k, k)
    for c in O["clouds"]:
        x = (c["x0"] + sc_ * 0.35) % GROUND_L - GROUND_L / 2
        k = kit.smooth((GROUND_L / 2 - abs(x)) / 2.5) * c["s"]
        c["o"].location = (PX + x * 1.4, c["y"], c["z"])
        c["o"].scale = (k, k * 0.8, k * 0.7)
    # passengers: the hook (VOCÊ looks out at the wing), arms up while the plane sinks
    worry = kit.ramp(t, T_SINK0 + 0.5, T_SINK0 + 0.9) * (1 - kit.ramp(t, T_FLAP1 + 0.3, T_FLAP1 + 0.8))
    for p in O["pax"]:
        x, y = p["seat"]
        if p["you"]:
            look = 1 - kit.ramp(t, 2.0, 2.6)
            hd = (kit.lerp(-0.62, 0.55, look), kit.lerp(-0.79, -1.0, look))
            kit.pose_person(p, (x - 0.02, y, SEAT_TOP - 0.29), hd, False, t, 1.0, squint=worry > 0.5)
        else:
            sway = 0.25 * math.sin(t * 0.8 + p["ph"])
            kit.pose_person(p, (x - 0.02, y, SEAT_TOP - 0.29), (-1.0, sway), False, t, 1.0,
                            arms_up=worry > 0.5 and (p["ph"] > 2.2))
    # lift and weight arrows on the plane (always vertical)
    lf = lift_frac(t)
    vis = kit.ramp(t, T_CUT2 + 0.8, T_CUT2 + 1.2)
    wc = V((PX + 1.0, -4.2, z + bob - 0.55))
    O["pup"].location = wc + V((0, 0, 0.35))
    s = vis * (0.35 + 0.65 * lf) if t < T_CARD + 5 else 0
    O["pup"].scale = (vis, vis, s)
    O["pdown"].location = V(plane_pt(t, (-2.2, 0, -R - 0.3), z + bob, pitch))
    ws = kit.ramp(t, 1.4, 2.2) if t < T_CUT1 else vis * (1 - kit.ramp(t, T_FLAP1 + 0.2, T_FLAP1 + 0.6))
    O["pdown"].scale = (ws, ws, ws)
    # a puff of smoke when the engines stop
    ex, ez, _, _ = wing_le(3.1)
    for j, o in enumerate(O["puffs"]):
        k = (t - T_OFF - 0.08 * j) / 1.2
        if 0 < k < 1:
            s = math.sin(math.pi * k) * (0.7 + 0.1 * j)
            o.location = (PX + ex + 0.9 + 1.4 * k + 0.2 * j, -3.1 + 0.15 * (j % 2), z + ez - 0.62 + 0.5 * k + 0.1 * j)
            o.scale = (s, s, s)
        else:
            _hide(o)
    return z + bob, pitch


def plane_pt(t, local, z, pitch):
    c, s = math.cos(pitch), math.sin(pitch)
    x, y, zz = local
    return (PX + x * c + zz * s, y, z - x * s + zz * c)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    rp, te, cp = pose_tunnel(O, t)
    z, pitch = pose_plane(O, t)
    tunnel = T_CUT1 <= t < T_CUT2
    if tunnel:
        # the race close-up, then wider for the stream bending down
        tgt, wd, el = V((WX + 0.2, 0, WZ + 0.1)), 7.6, 7.0
        k = kit.ramp(t, T_TILT0 - 0.4, T_TILT0 + 1.6)
        tgt, wd = tgt.lerp(V((0.0, 0, WZ - 0.25)), k), wd * (8.8 / wd) ** k
        k = kit.ramp(t, T_PRESS - 0.6, T_PRESS + 0.6)
        tgt, wd = tgt.lerp(V((WX + 0.1, 0, WZ)), k), wd * (7.4 / wd) ** k
        dist = 40.0
        kit.aim(M, tgt, az=-90, el=el, dist=dist, lens=36.0 * dist / (wd * 16 / 9),
                focus=(tgt.x, PY, tgt.z))
        M["_cam"].data.dof.aperture_fstop = 2.8
    else:
        if t < T_CUT1:
            # the hook: over the cabin, VOCÊ at the window with the wing; a slow pull back
            k = kit.ramp(t, 0.9, 3.3)
            a = V(plane_pt(t, (-1.6, -1.2, 0.0), z, pitch))
            b = V(plane_pt(t, (-0.6, -2.2, -0.3), z, pitch))
            tgt = a.lerp(b, k)
            wd = 4.8 * (9.0 / 4.8) ** k
            az, el = kit.lerp(-136.0, -132.0, k), kit.lerp(36.0, 30.0, k)
            foc = plane_pt(t, (-1.35, -0.92, 0.3), z, pitch)
        else:
            k = kit.ramp(t, T_ANS - 0.4, T_ANS + 1.0)
            tgt = V((PX - 1.4, -1.4, kit.lerp(PZ, z, 0.3) - 0.6))
            tgt = tgt.lerp(V((PX + 1.2, -2.6, z - 0.3)), k)
            wd = CAM_W * (9.5 / CAM_W) ** k
            az, el = CAM_AZ, kit.lerp(CAM_EL, CAM_EL + 3, k)
            foc = (PX + 0.5, -2.5, z)
        dist = 60.0
        kit.aim(M, tgt, az=az, el=el, dist=dist, lens=36.0 * dist / (wd * 16 / 9), focus=foc)
        M["_cam"].data.dof.aperture_fstop = 2.0 if t < T_CUT1 else 4.0
    ex, ez, _, _ = wing_le(3.1)
    you = O["pax"][YOU_SEAT[0] * 4 + YOU_SEAT[1]]
    pts = {
        "raceTop": rp[TOP_ROW], "raceBot": rp[BOT_ROW], "te": (te[0], PY, WZ + 1.75), "start": (START_X, PY, WZ + 1.75),
        "upTip": (cp[0], PY - 0.3, cp[1] + 2.1), "downTip": (te[0] + 0.35 + 2.0 * math.sin(math.radians(140)), PY - 0.3, te[1] - 0.1 + 2.0 * math.cos(math.radians(140))),
        "minus": (WX - 0.2, PY - 0.2, WZ + 1.45), "plus": (WX, PY - 0.2, WZ - 1.45),
        "wingT": (WX, PY, WZ - 0.2),
        "you": plane_pt(t, (you["seat"][0], you["seat"][1], 1.0), z, pitch),
        "pwing": (PX + 1.0, -4.2, z + 3.3), "pweight": plane_pt(t, (-2.2, 0, -R - 1.7), z, pitch),
        "engine": plane_pt(t, (ex - 0.6, -3.1, ez - 1.35), z, pitch),
        "flap": plane_pt(t, (3.4, -3.0, -1.0), z, pitch),
        "plane": plane_pt(t, (0, 0, 2.6), z, pitch),
    }
    race_clock = {}
    for row, name in ((TOP_ROW, "top"), (BOT_ROW, "bot")):
        race_clock[name] = round(max(0.0, min(t, RACE_TE[row]) - T_RACE0) * 1.0, 3)
    return {"pts": pts, "lift": round(lift_frac(t), 4), "km": round(glide_km(t), 2), "aoa": round(aoa_at(t), 2),
            "clock_top": race_clock["top"], "clock_bot": race_clock["bot"], "tunnel": tunnel}


print(f"[aviao] race: top bead at the back edge at {RACE_TE[TOP_ROW]:.2f} s, bottom at {RACE_TE[BOT_ROW]:.2f} s; "
      f"glide: sink {(_sample(_SINK, T_ANS) - _sample(_SINK, T_GLIDE0)):.2f} over "
      f"{(scroll_at(T_ANS) - scroll_at(T_GLIDE0)):.2f} of scroll")

if __name__ == "__main__":
    kit.run(build, pose, N)

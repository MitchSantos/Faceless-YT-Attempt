"""CuboLab: "Por que o trânsito para do nada?" (clay ring road on the desk).

Twenty cars on a ring road follow the Intelligent Driver Model. Driven "jumpy" (hard braking, slow to speed
up again) one 1-second brake tap grows into a stop-and-go wave that travels backwards. Driven smoothly, the
same tap dies out within a few cars. Same road, same cars, same speed, same spacing in both runs.
    python tools/explainer/transito.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.0
N = int(END * FPS)
NC, LEN, CAR = 20, 230.0, 6.5          # cars, ring length (m), car length incl. minimum room (m)
RR = 2.8                               # ring radius on the model
SDT = 1 / 48
TAP = (9.0, 1.0, 3.0)                  # the tap: at 9 s, for 1 s, braking at 3 m/s2
K = 2.0                                # the model plays at twice real speed
T_REW, T_FLOW, T_BACK, T_FIX, T_CARD = 4.0, 6.6, 32.6, 34.0, 41.0
T_TAP, T_TAP2 = T_FLOW + TAP[0] / K, T_FIX + (TAP[0] - 6.0) / K


def simulate(t_end, T, a, b, v0=14.0, s0=2.0):
    gap = LEN / NC - CAR
    lo, hi = 0.0, v0
    for _ in range(60):
        v = (lo + hi) / 2
        if (s0 + v * T) / math.sqrt(max(1e-9, 1 - (v / v0) ** 4)) < gap:
            lo = v
        else:
            hi = v
    x, v = [i * LEN / NC for i in range(NC)], [lo] * NC
    out, t = [(list(x), list(v), [0.0] * NC)], 0.0
    while t < t_end:
        acc = []
        for i in range(NC):
            j = (i + 1) % NC
            s = (x[j] - x[i]) % LEN - CAR
            dv = v[i] - v[j]
            ss = s0 + max(0.0, v[i] * T + v[i] * dv / (2 * math.sqrt(a * b)))
            ai = max(a * (1 - (v[i] / v0) ** 4 - (ss / max(s, 0.05)) ** 2), -8.0)
            if i == 0 and TAP[0] <= t < TAP[0] + TAP[1]:
                ai = min(ai, -TAP[2])
            acc.append(ai)
        for i in range(NC):
            v[i] = max(0.0, v[i] + acc[i] * SDT)
            x[i] += v[i] * SDT
        t += SDT
        out.append((list(x), list(v), acc))
    return out


JUMPY = simulate(56.0, T=0.5, a=0.4, b=3.0)
CALM = simulate(40.0, T=0.5, a=2.0, b=1.0)


def _pick_you():
    """Someone who is standing still in the jam at 44-52 s, and joined it as late as possible."""
    best, when = 1, -1.0
    for c in range(1, NC):
        if max(JUMPY[int(ts / SDT)][1][c] for ts in (44, 45, 46, 47)) > 0.3:
            continue
        first = next(k for k in range(len(JUMPY)) if JUMPY[k][1][c] < 0.3) * SDT
        if first > when:
            best, when = c, first
    return best


YOU = _pick_you()


def clock(t):
    """Display time -> (which run, simulation time)."""
    if t < T_REW:                      # cold open: already stuck
        return JUMPY, 44.0 + t * K
    if t < T_FLOW:                     # rewind to the beginning
        return JUMPY, kit.lerp(44.0 + T_REW * K, 0.0, kit.smooth((t - T_REW) / (T_FLOW - T_REW)))
    if t < T_BACK:
        return JUMPY, (t - T_FLOW) * K
    if t < T_FIX:                      # rewind again
        return JUMPY, kit.lerp((T_BACK - T_FLOW) * K, 6.0, kit.smooth((t - T_BACK) / (T_FIX - T_BACK)))
    return CALM, 6.0 + (t - T_FIX) * K


def sample(run, ts):
    f = min(max(ts / SDT, 0.0), len(run) - 1.001)
    k, u = int(f), f - int(f)
    (x0, v0, a0), (x1, v1, _) = run[k], run[k + 1]
    return [x0[c] + (x1[c] - x0[c]) * u for c in range(NC)], [v0[c] + (v1[c] - v0[c]) * u for c in range(NC)], a0


def make_car(M, body, you=False):
    parts = [
        box("body", (0, 0, 0.13), (0.50, 0.30, 0.15), body, 0.05),
        box("cabin", (-0.03, 0, 0.25), (0.26, 0.25, 0.12), M["white"], 0.045),
        box("glassF", (0.105, 0, 0.25), (0.02, 0.2, 0.07), M["dark"], 0.008),
    ]
    for sx in (-0.15, 0.15):
        for sy in (-0.15, 0.15):
            parts.append(box("wheel", (sx, sy, 0.06), (0.13, 0.06, 0.12), M["dark"], 0.03))
    for sy in (-0.09, 0.09):
        parts.append(box("head", (0.25, sy, 0.14), (0.02, 0.07, 0.05), M["glow"], 0.008))
    brakes = [box("brake", (-0.255, sy, 0.15), (0.03, 0.09, 0.07), M["red_glow"], 0.01) for sy in (-0.09, 0.09)]
    arrow = None
    if you:
        kit.bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.17, depth=0.28, location=(0, 0, 0.72),
                                            rotation=(math.pi, 0, math.pi / 4))
        arrow = kit.bpy.context.object
        arrow.data.materials.append(M["accent_glow"])
        parts.append(arrow)
    root = kit.group("car", parts + brakes)
    return dict(root=root, brakes=brakes, arrow=arrow)


def build():
    rng = random.Random(9)
    sc, M = kit.start("B")
    grass = mat("grass", (0.40, 0.55, 0.30))
    kit.slab(M, 7.6, 7.6, top=grass)
    road = mat("road", (0.20, 0.18, 0.18), 0.9)
    kit.cyl("road", (0, 0, 0.035), RR + 0.47, 0.05, road, 96)
    kit.cyl("island", (0, 0, 0.05), RR - 0.47, 0.08, grass, 96)
    for k in range(40):                                  # centre dashes are not needed on one lane: kerb stones
        a = k / 40 * 2 * math.pi
        for r in (RR - 0.47, RR + 0.47):
            box("kerb", (r * math.cos(a), r * math.sin(a), 0.07), (0.07, 0.22, 0.05),
                M["trim"] if k % 2 else M["red"], 0.02, rot=a)
    # the island: a pond and trees
    kit.cyl("pond", (0.3, -0.2, 0.10), 0.85, 0.04, mat("pond", (0.22, 0.50, 0.62), 0.4), 48)
    for (x, y, s) in ((-1.1, 0.9, 1.0), (-1.35, -0.6, 0.8), (1.25, 1.05, 0.9), (0.1, 1.5, 0.7), (1.45, -0.9, 0.75)):
        box("trunk", (x, y, 0.22), (0.12 * s, 0.12 * s, 0.34 * s), M["shelf"], 0.03)
        for dz, w in ((0.46, 0.5), (0.68, 0.36), (0.85, 0.22)):
            box("leaf", (x, y, dz * s + 0.02), (w * s, w * s, 0.24 * s), M["leaf"], 0.08, rot=rng.uniform(0, 1))
    # corners: little houses
    for (x, y, c) in ((-3.2, 3.2, M["white"]), (3.2, 3.2, M["shirt"][0]), (-3.2, -3.2, M["shirt"][2]), (3.2, -3.2, M["white"])):
        box("house", (x, y, 0.30), (0.75, 0.75, 0.5), c, 0.05)
        box("roof", (x, y, 0.64), (0.9, 0.9, 0.2), M["red"] if c == M["white"] else M["baseA"], 0.07)
    cols = [M["shirt"][i] for i in (0, 2, 3, 4, 5, 6)]
    cars = []
    for c in range(NC):
        body = M["accent"] if c == YOU else (mat("tapper", (0.95, 0.66, 0.12)) if c == 0 else cols[rng.randrange(len(cols))])
        cars.append(make_car(M, body, you=(c == YOU)))
    return sc, dict(M=M, cars=cars)


def car_xy(x):
    a = x / LEN * 2 * math.pi
    return RR * math.cos(a), RR * math.sin(a), a


def pose(sc, O, i):
    t = i / FPS
    run, ts = clock(t)
    xs, vs, acc = sample(run, ts)
    M = O["M"]
    pts = {}
    stopped = []
    for c, car in enumerate(O["cars"]):
        x, y, a = car_xy(xs[c])
        car["root"].location = (x, y, 0.06)
        car["root"].rotation_euler.z = a + math.pi / 2
        braking = vs[c] < 0.35 or acc[c] < -0.45
        for b in car["brakes"]:
            b.scale = (1, 1, 1) if braking else (0.5, 0.8, 0.5)
        if car["arrow"]:
            car["arrow"].location.z = 0.72 + 0.04 * math.sin(t * 5.0)
        if vs[c] < 0.5:
            stopped.append(a)
        if c == YOU:
            pts["you"] = (x, y, 0.95)
            you_xy = (x, y)
        if c == 0:
            pts["tapper"] = (x, y, 0.75)
            tap_xy = (x, y)
    if stopped:
        mx, my = sum(math.cos(a) for a in stopped), sum(math.sin(a) for a in stopped)
        a = math.atan2(my, mx)
        pts["wave"] = ((RR + 1.0) * math.cos(a), (RR + 1.0) * math.sin(a), 0.3)
    # camera: close on you (stuck), wide, a look at the driver who taps, wide for the wave, you again, wide
    wide = (kit.Vector((0, -0.15, 0.1)), 77.0)
    k_you = max(1 - kit.ramp(t, 3.4, 5.4), kit.ramp(t, 26.3, 28.3) * (1 - kit.ramp(t, 31.2, 33.0)))
    k_tap = kit.ramp(t, T_TAP - 1.4, T_TAP - 0.2) * (1 - kit.ramp(t, T_TAP + 2.2, T_TAP + 4.0))
    tgt, lens = wide
    tgt, lens = tgt.lerp(kit.Vector((you_xy[0] * 0.86, you_xy[1] * 0.86, 0.2)), k_you), kit.lerp(lens, 118.0, k_you)
    tgt, lens = tgt.lerp(kit.Vector((tap_xy[0], tap_xy[1], 0.2)), k_tap), kit.lerp(lens, 125.0, k_tap)
    kit.aim(M, tgt, az=-90, el=61, dist=31.0, lens=lens)
    phase = "jam" if t < T_REW else "rewind" if t < T_FLOW else "run1" if t < T_BACK else "rewind" if t < T_FIX else "run2"
    return {"pts": pts, "kmh": round(sum(vs) / NC * 3.6, 1), "stopped": len(stopped), "phase": phase,
            "you_kmh": round(vs[YOU] * 3.6, 1)}


if __name__ == "__main__":
    kit.run(build, pose, N)

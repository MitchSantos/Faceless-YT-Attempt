"""CuboLab: "E se você pulasse num buraco que atravessa a Terra?" (clay cutaway planet on the desk).

Physics shown (uniform-density Earth, no air): the fall is half a swing of a pendulum-like motion,
position = R cos(pi * tau); one crossing takes 42.2 min, top speed at the centre is about 28,400 km/h.
    python tools/explainer/buraco.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
R, CZ, PY = 3.2, 4.9, -0.62           # planet radius, centre height, the faller's y (in front of the shaft)
T_JUMP, T_ARRIVE, T_BACK, T_HOME, T_CARD = 3.2, 24.0, 26.6, 33.4, 40.5
# (time, tau): tau counts crossings. Slow motion around the centre, a pause on the far side, then the way back
# and a faster and faster yo-yo.
KEYS = [(0, 0), (T_JUMP, 0), (13.2, 0.43), (17.2, 0.57), (T_ARRIVE, 1.0), (T_BACK, 1.0), (T_HOME, 2.0),
        (37.2, 4.0), (T_CARD, 6.0), (END + 1, 9.0)]


def _tau_raw(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _taus():
    raw = [_tau_raw(i / FPS) for i in range(N + 24)]
    out = []
    for i in range(N):
        w = [raw[min(max(j, 0), len(raw) - 1)] for j in range(i - 6, i + 7)]
        out.append(sum(w) / len(w))
    return out


TAU = _taus()


def build():
    rng = random.Random(4)
    sc, M = kit.start("B")
    kit.slab(M, 8.6, 3.4, top=M["floor"][0])
    wall = mat("backwall", (0.25, 0.37, 0.38))
    box("backwall", (0, 4.2, 9), (60, 0.4, 24), wall, 0.0)
    rot = (math.pi / 2, 0, 0)
    crust = mat("crust", (0.40, 0.26, 0.17))
    mantle = mat("mantle", (0.78, 0.33, 0.14))
    mantle2 = mat("mantle2", (0.86, 0.44, 0.13))
    outer = mat("outer", (0.95, 0.62, 0.14), emit=(1.0, 0.5, 0.1), strength=0.25)
    inner = mat("inner", (1.0, 0.86, 0.5), emit=(1.0, 0.8, 0.4), strength=1.6, clay=0)
    kit.cyl("crust", (0, 0.0, CZ), R, 0.60, crust, 96, rot)
    kit.cyl("mantle", (0, -0.05, CZ), R - 0.16, 0.60, mantle, 96, rot)
    kit.cyl("mantle2", (0, -0.10, CZ), R * 0.80, 0.60, mantle2, 96, rot)
    kit.cyl("outer", (0, -0.15, CZ), R * 0.546, 0.60, outer, 96, rot)
    kit.cyl("inner", (0, -0.20, CZ), R * 0.19, 0.60, inner, 64, rot)
    shaft = mat("shaft", (0.07, 0.05, 0.05), 0.9)
    box("shaft", (0, -0.49, CZ), (0.74, 0.06, 2 * R + 0.3), shaft, 0.02)
    for sx in (-1, 1):
        box("shaftEdge", (sx * 0.40, -0.50, CZ), (0.07, 0.08, 2 * R + 0.3), M["trim"], 0.02)
    # the cradle that holds the planet
    for sx in (-1, 1):
        box("leg", (sx * 2.45, 0.0, 1.42), (0.55, 1.0, 2.9), M["baseA"], 0.08)
        box("foot", (sx * 2.45, 0.0, 0.12), (0.95, 1.4, 0.22), M["baseB"], 0.06)
    # this side: a patch of home on top
    grass = mat("grass", (0.36, 0.56, 0.28))
    top = CZ + R
    for sx in (-1, 1):
        box("grass", (sx * 1.25, -0.35, top), (1.7, 1.2, 0.2), grass, 0.06)
    box("house", (-1.45, -0.1, top + 0.45), (0.8, 0.7, 0.7), M["white"], 0.05)
    box("roof", (-1.45, -0.1, top + 0.92), (0.95, 0.85, 0.26), M["red"], 0.08)
    box("door", (-1.45, -0.46, top + 0.30), (0.2, 0.04, 0.4), M["shelf"], 0.02)
    box("trunk", (1.95, 0.0, top + 0.35), (0.16, 0.16, 0.5), M["shelf"], 0.04)
    for dz, s in ((0.72, 0.62), (1.0, 0.46), (1.22, 0.28)):
        box("leaf", (1.95, 0.0, top + dz), (s, s, 0.3), M["leaf"], 0.09, rot=rng.uniform(0, 1))
    box("signPost", (-0.72, -0.2, top + 0.32), (0.06, 0.06, 0.45), M["trim"], 0.02)
    box("signPlate", (-0.72, -0.21, top + 0.62), (0.5, 0.06, 0.3), M["red"], 0.03)
    # the far side: sea, upside down
    sea = mat("sea", (0.16, 0.42, 0.60))
    bot = CZ - R
    for sx in (-1, 1):
        box("sea", (sx * 1.25, -0.35, bot), (1.7, 1.2, 0.2), sea, 0.06)
    box("hull", (1.4, -0.45, bot - 0.22), (0.7, 0.34, 0.2), M["red"], 0.07)
    box("mast", (1.4, -0.45, bot - 0.55), (0.05, 0.05, 0.5), M["trim"], 0.02)
    box("sail", (1.53, -0.45, bot - 0.58), (0.24, 0.04, 0.32), M["white"], 0.02)
    box("isle", (-1.5, -0.2, bot - 0.16), (0.7, 0.6, 0.14), mat("sand", (0.86, 0.74, 0.50)), 0.05)
    box("palmT", (-1.5, -0.2, bot - 0.45), (0.1, 0.1, 0.5), M["shelf"], 0.03)
    box("palmL", (-1.5, -0.2, bot - 0.74), (0.5, 0.5, 0.14), M["leaf"], 0.06)
    you = kit.person(M, rng, you=True)
    you["size"] = 0.92
    wind = [box("wind", (0, 0, 0), (0.035, 0.035, 1.0), M["white"], 0.012) for _ in range(3)]
    key = M["_key"]
    key.location = (-8, -11, 15)
    key.data.energy, key.data.size = 2600, 7.0
    key.rotation_euler = (kit.Vector((0, 0, CZ)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 500, (1.0, 0.9, 0.8), 4.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (2.5, -10, 1.2)
    o.rotation_euler = (kit.Vector((0, 0, CZ - R - 0.4)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, wind=wind)


def state(i):
    t = i / FPS
    tau = TAU[i]
    c = CZ + (R + 0.6) * math.cos(math.pi * tau)          # body centre
    v = (TAU[min(i + 1, N - 1)] - TAU[max(i - 1, 0)]) * FPS / 2 * math.sin(math.pi * tau)   # screen speed, +down
    return t, tau, c, v


def pose(sc, O, i):
    t, tau, c, v = state(i)
    M, you = O["M"], O["you"]
    x, z, heading, moving, arms = 0.0, c - 0.5, (0.0, -1.0), False, True
    tilt = (0.0, 0.0)
    if t < T_JUMP:                       # walks to the edge, looks down, hops in
        arms = False
        k = kit.ramp(t, 2.3, T_JUMP)
        x = 0.85 * (1 - k)
        z = CZ + R + 0.1 + 0.45 * math.sin(math.pi * k) * (1 - 0.3 * k)
        if t < 1.0:
            x = 0.85 + 0.55 * (1 - kit.ramp(t, 0.0, 1.0))
            moving, heading = True, (-1.0, -0.4)
        elif t < 2.3:
            heading = (-0.75, -0.65)
            tilt = (0.22 * kit.ramp(t, 1.1, 1.5), 0.0)   # leans over to look
    else:
        wob = math.sin(t * 7.0) * 0.10 * min(1.0, abs(v) * 2)
        tilt = (0.0, wob)
        if T_ARRIVE - 0.3 < t < T_BACK + 0.2:
            z += 0.05 * math.sin((t - T_ARRIVE) * 6.0)
    kit.pose_person(you, (x, PY, z), heading, moving, t, 1.0, arms_up=arms, tilt=tilt)
    # wind lines trail behind the fall
    sp = abs(math.sin(math.pi * tau)) if t >= T_JUMP else 0.0
    for k, w in enumerate(O["wind"]):
        L = 0.15 + 1.1 * sp
        off = (L / 2 + 0.75) * (1 if v > 0 else -1)
        w.location = ((k - 1) * 0.27, PY - 0.05, c + off + 0.12 * math.sin(t * 9 + k * 2))
        w.scale = (1, 1, L) if sp > 0.08 else (0, 0, 0)
    # camera: close for the jump, rides along through the layers, wide for the far side and the yo-yo
    wide = (kit.Vector((0, 0, CZ + 0.1)), 96.0)
    k_close = 1 - kit.ramp(t, 6.0, 7.0)                                   # the jump
    k_ride = kit.ramp(t, 3.5, 5.6) * (1 - kit.ramp(t, 19.0, 21.5))        # riding along
    k_far = kit.ramp(t, 22.6, 24.0) * (1 - kit.ramp(t, T_BACK + 0.6, T_BACK + 2.4))
    tgt, lens = wide
    tgt, lens = tgt.lerp(kit.Vector((0.3, 0, CZ + R + 0.1)), k_close), kit.lerp(lens, 205.0, k_close)
    tgt, lens = tgt.lerp(kit.Vector((0, 0, c)), k_ride), kit.lerp(lens, 185.0, k_ride)
    tgt, lens = tgt.lerp(kit.Vector((0, 0, CZ - R - 0.5)), k_far), kit.lerp(lens, 215.0, k_far)
    kit.aim(M, tgt, az=-90, el=5, dist=40.0, lens=lens, focus=(0, PY, tgt.z))
    Rk = 6371.0
    return {"pts": {"you": (x, PY, z + 1.75), "body": (x, PY, z + 0.5), "top": (0, PY, CZ + R + 0.1),
                    "centre": (0, PY, CZ), "bottom": (0, PY, CZ - R - 0.1),
                    "crust": (-R * 0.60, -0.3, CZ + R * 0.86), "mantle": (-R * 0.80, -0.3, CZ + R * 0.25),
                    "outer": (-R * 0.42, -0.3, CZ - R * 0.02), "sign": (-0.72, -0.21, CZ + R + 0.62)},
            "tau": round(tau, 5), "depth": round(Rk * (1 - math.cos(math.pi * tau)), 1),
            "speed": round(28440 * abs(math.sin(math.pi * tau)), 0), "minutes": round(42.2 * tau, 2),
            "r": round(abs(math.cos(math.pi * tau)), 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

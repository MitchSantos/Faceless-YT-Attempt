"""CuboLab: "O que fazer num elevador em queda?" (clay cutaway tower on the desk).

Three tries with a rewind between them: jump at the last moment (does almost nothing: about 87 km/h after a
10-floor drop, minus the ~10 km/h of a jump), lie flat (the least bad), and what really happens: several
cables, and a safety brake that grips the rails as soon as the cabin goes too fast.
    python tools/explainer/elevador.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 44.5
N = int(END * FPS)
FLOOR, NF = 0.95, 10
TOP, BOT, PAUSE_Z, HOLD_Z = 0.1 + 9 * FLOOR, 0.1, 7.55, 7.35
T_SNAP, T_PAUSE, T_FALL1, T_HIT1, T_REW1, T_LIE, T_FALL2, T_HIT2, T_REW2, T_REAL = 0.5, 2.4, 5.6, 9.6, 12.0, 13.2, 15.4, 18.2, 21.0, 22.2
T_LAST, T_GRIP, T_SAFE, T_CARD = 27.4, 28.5, 33.0, 38.8
CAB_Y = -0.15


def cabin_z(t):
    if t < 1.0:
        return TOP
    if t < T_PAUSE:
        return kit.lerp(TOP, PAUSE_Z + 0.12, ((t - 1.0) / (T_PAUSE - 1.0)) ** 2)
    if t < T_FALL1:                                   # frozen in mid-air (drifting a little)
        return PAUSE_Z + 0.12 * (1 - kit.ramp(t, T_PAUSE, T_FALL1))
    if t < T_HIT1:
        return kit.lerp(PAUSE_Z, BOT, ((t - T_FALL1) / (T_HIT1 - T_FALL1)) ** 2)
    if t < T_REW1:
        return BOT
    if t < T_LIE:
        return kit.lerp(BOT, PAUSE_Z, kit.smooth((t - T_REW1) / (T_LIE - T_REW1)))
    if t < T_FALL2:
        return PAUSE_Z
    if t < T_HIT2:
        return kit.lerp(PAUSE_Z, BOT, ((t - T_FALL2) / (T_HIT2 - T_FALL2)) ** 2)
    if t < T_REW2:
        return BOT
    if t < T_REAL:
        return kit.lerp(BOT, TOP, kit.smooth((t - T_REW2) / (T_REAL - T_REW2)))
    if t < T_LAST:
        return TOP
    if t < T_GRIP:                                    # all cables gone: it starts to fall...
        return TOP - 0.75 * ((t - T_LAST) / (T_GRIP - T_LAST)) ** 2
    k = kit.ease((t - T_GRIP) / 0.8)                  # ...and the brake stops it
    return TOP - 0.75 - (TOP - 0.75 - HOLD_Z) * k


def speed_kmh(t):
    """Speed shown on the counter (free fall from 10 floors, about 30 m, ends at 87 km/h)."""
    for t0, t1 in ((T_FALL1, T_HIT1), (T_FALL2, T_HIT2)):
        if t0 <= t < t1:
            return 87.0 * (t - t0) / (t1 - t0)
    if T_LAST <= t < T_GRIP:
        return 9.0 * (t - T_LAST) / (T_GRIP - T_LAST)
    if T_GRIP <= t < T_GRIP + 0.8:
        return 9.0 * (1 - kit.ease((t - T_GRIP) / 0.8))
    return 0.0


def build():
    rng = random.Random(3)
    sc, M = kit.start("B")
    kit.slab(M, 7.0, 3.4, top=M["floor"][0])
    box("backwall", (0, 4.2, 9), (60, 0.4, 26), mat("backwall", (0.25, 0.37, 0.38)), 0.0)
    H = NF * FLOOR + 0.9
    wall, inner = M["wall"], mat("shaftwall", (0.30, 0.22, 0.19), 0.9)
    box("towerBack", (0, 0.55, H / 2), (4.9, 0.3, H), wall, 0.05)
    box("shaftBack", (0, 0.42, H / 2), (1.7, 0.1, H - 0.1), inner, 0.02)
    for sx in (-1, 1):
        box("shaftSide", (sx * 0.92, 0.0, H / 2), (0.14, 1.0, H), M["trim"], 0.04)
        box("towerSide", (sx * 2.38, 0.0, H / 2), (0.14, 1.0, H), wall, 0.04)
        box("rail", (sx * 0.74, 0.33, H / 2), (0.07, 0.09, H - 0.5), M["dark"], 0.02)
    box("towerTop", (0, 0.05, H + 0.1), (5.1, 1.3, 0.24), M["trim"], 0.06)
    for k in range(NF):
        z = 0.1 + k * FLOOR
        for sx in (-1, 1):
            box("floor", (sx * 1.65, 0.0, z - 0.03), (1.34, 1.0, 0.09), M["trim"], 0.03)
            lit = rng.random() < 0.6
            box("window", (sx * 1.65, 0.38, z + 0.47), (0.55, 0.05, 0.42), M["glow"] if lit else M["dark"], 0.03)
            if rng.random() < 0.5:
                box("pot", (sx * (1.25 + rng.uniform(0, 0.8)), -0.2, z + 0.12), (0.16, 0.16, 0.18), M["shelf"], 0.04)
        kit.text(str(k + 1), (-0.92, -0.52, z + 0.5), 0.22, M["dark"], extrude=0.01)
    # the machine room and the speed governor
    box("machine", (0, 0.1, H - 0.28), (1.2, 0.7, 0.36), M["dark"], 0.06)
    gov_m = kit.color_mat("governor", emission=1.5, clay=False)
    gov = kit.cyl("governor", (0.55, -0.42, H - 0.28), 0.17, 0.08, gov_m, 24, (math.pi / 2, 0, 0))
    box("govMark", (0.0, 0.0, 0.0), (0.05, 0.03, 0.3), M["trim"], 0.01).parent = gov
    gov.children[0].location = (0, 0.05, 0)
    gov.children[0].rotation_euler = (math.pi / 2, 0, 0)
    # pit buffers
    for sx in (-0.35, 0.35):
        kit.cyl("buffer", (sx, CAB_Y, 0.0), 0.11, 0.16, M["red"], 16)
    # the cabin (open at the front)
    cab_m = mat("cabin", (0.90, 0.84, 0.72))
    parts = [
        box("cabFloor", (0, 0, 0.04), (1.3, 0.95, 0.08), M["shelf"], 0.03),
        box("cabRoof", (0, 0, 0.98), (1.3, 0.95, 0.08), M["shelf"], 0.03),
        box("cabBack", (0, 0.44, 0.51), (1.3, 0.07, 0.9), cab_m, 0.03),
        box("cabL", (-0.615, 0, 0.51), (0.07, 0.95, 0.9), cab_m, 0.03),
        box("cabR", (0.615, 0, 0.51), (0.07, 0.95, 0.9), cab_m, 0.03),
        box("cabLamp", (0, 0.1, 0.92), (0.5, 0.3, 0.04), M["glow"], 0.015),
    ]
    grips = [box("grip", (sx * 0.70, 0.3, 0.12), (0.16, 0.14, 0.2), M["red_glow"], 0.03) for sx in (-1, 1)]
    cab = kit.group("cabin", parts + grips)
    cables = [box("cable", (0, 0, 0), (0.035, 0.035, 1.0), M["dark"], 0.012) for _ in range(5)]
    sparks = [box("spark", (0, 0, 0), (0.07, 0.07, 0.07), M["glow"], 0.02) for _ in range(10)]
    dust = [box("dust", (0, 0, 0), (0.3, 0.3, 0.26), M["white"], 0.1) for _ in range(8)]
    you = kit.person(M, rng, you=True, marker=False)
    you["size"] = 0.74
    key = M["_key"]
    key.location = (-8, -12, 16)
    key.data.energy, key.data.size = 3000, 7.0
    key.rotation_euler = (kit.Vector((0, 0, 5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 500, (1.0, 0.9, 0.8), 4.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (3, -10, 2)
    o.rotation_euler = (kit.Vector((0, 0, 1.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, cab=cab, grips=grips, cables=cables, sparks=sparks, dust=dust, you=you, gov=gov, H=H)


def cable_state(k, t):
    """0 = gone, 1 = whole. First run: all five go at once. Real run: four go one by one, then the last."""
    if t < T_REW2 + 0.6:
        return 0.0 if (k == 1 or t >= T_SNAP + 0.07 * k) else 1.0
    if k < 4:
        return 0.0 if t >= 23.4 + k * 0.6 else 1.0
    return 0.0 if t >= T_LAST else 1.0


def pose(sc, O, i):
    t = i / FPS
    M, H = O["M"], O["H"]
    zc = cabin_z(t)
    hit = next((h for h in (T_HIT1, T_HIT2) if 0 <= t - h < 0.5), None)
    squash = 1 - 0.16 * math.sin(math.pi * (t - hit) / 0.5) if hit else 1.0
    shake = 0.035 * math.sin(t * 60) if (t < T_SNAP + 0.5 or (T_GRIP <= t < T_GRIP + 0.5)) else 0.0
    O["cab"].location = (shake, CAB_Y, zc)
    O["cab"].scale = (1, 1, squash)
    gripping = t >= T_GRIP
    for g, sx in zip(O["grips"], (-1, 1)):
        g.scale = (1, 1, 1) if gripping else (0, 0, 0)
    for k, c in enumerate(O["cables"]):
        s = cable_state(k, t)
        x = (k - 2) * 0.16
        top = H - 0.45
        if s > 0:
            L = max(top - (zc + 1.0), 0.05)
            c.location, c.scale, c.rotation_euler.y = (x + shake, CAB_Y, zc + 1.0 + L / 2), (1, 1, L), 0.0
        else:                                         # the broken end hangs from the top, swinging
            c.location, c.scale = (x, CAB_Y, top - 0.3), (1, 1, 0.6)
            c.rotation_euler.y = 0.5 * math.sin(t * 4 + k) * math.exp(-0.0 * t)
    # sparks at the brake, dust at the bottom
    for k, s in enumerate(O["sparks"]):
        u = (t - T_GRIP) * 1.6 - k * 0.05
        if 0 < u < 1 and u % 0.5 < 0.5:
            sx = -1 if k % 2 else 1
            s.location = (sx * (0.78 + 0.5 * u * (0.5 + (k * 37 % 10) / 10)), 0.2 - 0.3 * u, zc + 0.15 + 0.9 * u * ((k * 53 % 10) / 10) - 0.8 * u * u)
            s.scale = (1 - u,) * 3
        else:
            s.scale = (0, 0, 0)
    for k, dd in enumerate(O["dust"]):
        u = (t - hit) / 0.9 if hit is not None else ((t - T_HIT1) / 0.9 if 0 <= t - T_HIT1 < 0.9 else (t - T_HIT2) / 0.9 if 0 <= t - T_HIT2 < 0.9 else -1)
        if 0 < u < 1:
            sx = -1 if k % 2 else 1
            dd.location = (sx * (0.35 + 0.55 * u + 0.1 * (k // 2)), CAB_Y - 0.45 - 0.05 * k, 0.15 + 0.5 * u * (1 + k % 3) * 0.5)
            dd.scale = (math.sin(math.pi * u) * (0.7 + 0.1 * (k % 3)),) * 3
        else:
            dd.scale = (0, 0, 0)
    # the passenger
    you = O["you"]
    x, z, tilt, arms, squint, head = 0.0, zc + 0.08, (0.0, 0.0), False, False, (0.0, -1.0)
    falling = (1.0 <= t < T_PAUSE) or (T_FALL1 <= t < T_HIT1) or (T_LAST <= t < T_GRIP)
    if falling:
        arms, z = True, z + 0.07
    if T_PAUSE <= t < T_FALL1:
        arms, z = True, z + 0.07 + 0.03 * math.sin(t * 3)
    if T_HIT1 - 0.42 <= t < T_HIT1:                    # the jump at the last moment
        z += 0.3 * math.sin(math.pi * (t - (T_HIT1 - 0.42)) / 0.42 * 0.5)
    if T_HIT1 <= t < T_REW1 or T_HIT2 <= t < T_REW2:
        squint = True
        tilt = (0.0, 0.12 * math.sin(t * 6))
    lie = kit.ramp(t, T_LIE + 0.3, T_LIE + 1.1) * (1 - kit.ramp(t, T_REW2, T_REW2 + 0.8))
    if lie > 0:
        tilt = (0.0, math.pi / 2 * lie)
        z += 0.14 * lie
        x = -0.36 * lie
    if T_SAFE - 1.5 < t:                               # relief
        hop = max(0.0, math.sin((t - T_SAFE + 1.5) * 7.0)) * 0.12 * (1 - kit.ramp(t, T_SAFE + 1.0, T_SAFE + 2.0))
        z, arms = z + hop, hop > 0.01
    kit.pose_person(you, (x, CAB_Y - 0.12, z), head, False, t, 1.0, squint=squint, arms_up=arms, tilt=tilt)
    # governor: spins with the cabin's speed, glows red when it trips
    g = O["gov"]
    g.rotation_euler.y = -zc * 6.0
    trip = T_GRIP - 0.25 <= t < T_GRIP + 2.5
    g.color = (1.0, 0.05, 0.02, 1) if trip else (0.03, 0.025, 0.02, 1)
    # camera: with the cabin most of the time, wide for the falls and the ending
    wide = (kit.Vector((0, 0, 5.1)), 112.0)
    k_wide = max(kit.ramp(t, T_FALL1 - 0.2, T_FALL1 + 0.9) * (1 - kit.ramp(t, T_HIT1 - 0.9, T_HIT1 + 0.1)),
                 kit.ramp(t, T_FALL2 - 0.3, T_FALL2 + 0.6) * (1 - kit.ramp(t, T_HIT2 - 0.8, T_HIT2 + 0.1)),
                 kit.ramp(t, T_SAFE + 0.5, T_SAFE + 3.0))
    k_top = kit.ramp(t, 23.0, 24.0) * (1 - kit.ramp(t, 26.6, 27.6))       # look up at the cables
    tgt, lens = kit.Vector((0, 0, zc + 0.6)), 330.0
    tgt, lens = tgt.lerp(kit.Vector((0, 0, zc + 1.25)), k_top), kit.lerp(lens, 235.0, k_top)
    tgt, lens = tgt.lerp(wide[0], k_wide), kit.lerp(lens, wide[1], k_wide)
    kit.aim(M, tgt, az=-90, el=4, dist=40.0, lens=lens, focus=(0, CAB_Y, tgt.z))
    return {"pts": {"you": (0, CAB_Y, zc + 1.2), "cab": (0, CAB_Y, zc + 0.5), "gov": (0.55, -0.42, H - 0.28),
                    "cables": (0, CAB_Y, zc + 1.7), "grip": (0.9, 0.3, zc + 0.12)},
            "kmh": round(speed_kmh(t), 1), "floor": max(1, min(NF, int(round((zc - 0.1) / FLOOR)) + 1)),
            "cables": sum(1 for k in range(5) if cable_state(k, t) > 0)}


if __name__ == "__main__":
    kit.run(build, pose, N)

"""CuboLab: "Como um surto zumbi se espalha?" (clay town square on the desk, then a clay mosaic map).

Rule shown: every infected person infects one more each day, so the count doubles daily: 1, 2, 4, 8...
256 clay people (plus VOCÊ) stand in the square; the spread order is computed once at import (nearest to
patient zero first), so the green patch grows outward. Day 8 = 256 = the whole square. The count then keeps
doubling on a mosaic map whose green share is count / 213 million: day 20 = 1.048.576 (hardly a tile),
day 28 = 268.435.456 (more than everyone). Then the same outbreak again with a quarantine pen on day 3: 8.
    python tools/explainer/zumbi.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
END = 46.0
N = int(END * FPS)
T_REW, T_ZERO, T_MAP, T_BACK, T_RUN2, T_WALL, T_CARD = 2.6, 4.4, 17.0, 30.8, 32.6, 36.15, 41.0
POP = 213e6                            # people on the map (Brazil, about 213 million)
NG, SP, CY = 16, 0.5, -1.25            # crowd grid, spacing, centre of the square (y)
PS = 0.47                              # crowd figure scale (kit people are about 1 unit tall)
XB = 13.0                              # the map board sits to the right of the square
W, D = 9.4, 11.6
# (time, s): s is the outbreak clock in days. Day d's new cases turn while s runs from d to about d+0.55.
KEYS = [(0, 8.9), (T_REW, 8.9), (T_ZERO, 0.0), (6.0, 1.0), (7.5, 2.0), (9.0, 3.0), (10.4, 4.0), (11.7, 5.0),
        (12.9, 6.0), (14.0, 7.0), (15.0, 8.0), (17.2, 9.0), (18.2, 10.0), (18.7, 10.45), (20.0, 11.0), (22.7, 20.0), (23.2, 20.45), (24.6, 21.0),
        (28.1, 28.0), (28.7, 28.45), (T_BACK, 28.95), (31.7, 9.0), (T_RUN2, 0.0), (33.5, 1.0), (34.4, 2.0), (35.3, 3.0),
        (36.6, 4.0), (37.5, 5.0), (38.4, 6.0), (39.3, 7.0), (40.2, 8.0), (END + 1, 8.95)]


def _s_raw(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0)
    return KEYS[-1][1]


def _clock():
    out = []
    for i in range(N):
        w = [_s_raw(max(j, 0) / FPS) for j in range(i - 4, i + 5)]
        out.append(sum(w) / len(w))
    return out


SV = _clock()


def _crowd():
    """Deterministic crowd: positions, sizes, and the order in which people turn."""
    rng = random.Random(28)
    ppl = []
    for a in range(NG):
        for b in range(NG):
            x = (a - (NG - 1) / 2) * SP + rng.uniform(-0.09, 0.09)
            y = CY + (b - (NG - 1) / 2) * SP + rng.uniform(-0.09, 0.09)
            ppl.append(dict(x=x, y=y, size=PS * rng.uniform(0.92, 1.06), face=rng.uniform(-math.pi, math.pi),
                            ph=rng.uniform(0, 6.28), var=rng.randrange(12), zvar=rng.randrange(3)))
    zx, zy = -1.75, CY - 1.25                       # patient zero: front left of the square
    ppl.sort(key=lambda p: (p["x"] - zx) ** 2 + (p["y"] - zy) ** 2)
    for k, p in enumerate(ppl):
        if k == 0:
            p["ts"] = -9.0
        else:
            d = int(math.log2(k)) + 1
            p["ts"] = d + 0.03 + 0.5 * (k - 2 ** (d - 1)) / 2 ** (d - 1)
    cx = sum(p["x"] for p in ppl[:8]) / 8
    cy = sum(p["y"] for p in ppl[:8]) / 8
    return ppl, (cx, cy)


PPL, PEN = _crowd()
PEN_IN, PEN_WALL, PEN_OUT, PEN_FAR = 0.60, 0.95, 1.32, 3.3


def cheb(x, y):
    return max(abs(x - PEN[0]), abs(y - PEN[1]))


PEN_MAX = max(cheb(p["x"], p["y"]) for p in PPL[:8])


def place(k, p, kq):
    """Where person k stands. kq (0..1) = how far the quarantine has rearranged the square."""
    x, y = p["x"], p["y"]
    if kq > 0:
        c = cheb(x, y)
        if k < 8:
            f = min(1.0, PEN_IN / PEN_MAX)
        elif c < PEN_FAR:
            f = (PEN_OUT + c * (PEN_FAR - PEN_OUT) / PEN_FAR) / max(c, 1e-6)
        else:
            f = 1.0
        f = kit.lerp(1.0, f, kq)
        x, y = PEN[0] + (x - PEN[0]) * f, PEN[1] + (y - PEN[1]) * f
    dx, dy = x, y - CY                              # keep a clear ring around VOCÊ
    r = math.hypot(dx, dy)
    if r < 0.78:
        g = 0.78 / max(r, 1e-6)
        x, y = dx * g, CY + dy * g
    return x, y


def count(s, quarantine):
    """Infected count on the outbreak clock s (exact powers of two once a day's wave is done)."""
    if s < 9.0 or quarantine:
        return float(sum(1 for k, p in enumerate(PPL) if s >= p["ts"] + 0.05 and not (quarantine and k >= 8)))
    d = min(int(s), 28)
    g = kit.smooth((s - d) / 0.4) if s < 29 else 1.0
    return 2.0 ** (d - 1 + g)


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
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear()
    old, a.data = a.data, me
    bpy.data.meshes.remove(old)
    a.hide_render = True
    return me


def figure(shirt, skin, hair, pants, eye, zombie=False):
    parts = [
        box("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), shirt, 0),
        box("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0),
        box("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0),
        box("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("eyeR", (0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
    ]
    for sx in (-1, 1):
        if zombie:                                  # arms straight out in front
            parts.append(box("arm", (sx * 0.235, -0.16, 0.60), (0.10, 0.40, 0.12), shirt, 0))
            parts.append(box("hand", (sx * 0.235, -0.40, 0.60), (0.11, 0.10, 0.13), skin, 0))
        else:
            parts.append(box("arm", (sx * 0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0))
    return _join(parts)


def inst(name, me):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def base(x, top):
    box("base", (x, 0, -0.36), (W + 0.3, D + 0.3, 0.5), top["a"], 0.08)
    box("rim", (x, 0, -0.07), (W + 0.12, D + 0.12, 0.12), top["b"], 0.04)
    box("top", (x, 0, 0.0), (W, D, 0.06), top["t"], 0.02)


def land(x, y):
    """A stylised blob, not a real outline."""
    for (cx, cy, rx, ry) in ((-0.35, 1.15, 3.55, 2.85), (0.85, -1.5, 2.35, 2.8), (0.7, -3.5, 1.25, 1.25)):
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
            return True
    return False


TS = 0.42
TILES = sorted(((i * TS, j * TS - 0.4) for i in range(-10, 11) for j in range(-12, 13) if land(i * TS, j * TS - 0.4)),
               key=lambda p: (p[0] - 1.9) ** 2 + (p[1] + 1.6) ** 2)
SAND, GREEN = (0.84, 0.70, 0.46), (0.36, 0.60, 0.18)


def build():
    rng = random.Random(8)
    sc, M = kit.start("B")
    kit.slab(M, W, D, tiles=(6, 7))
    # the far side of the square: a row of houses, trees and lamp posts
    cols = [M["white"], M["wall"], M["shirt"][0], M["white"], M["shirt"][2]]
    x = -W / 2 + 0.25
    for k, (w, h) in enumerate(((1.7, 1.5), (1.5, 2.1), (2.0, 1.3), (1.6, 1.9), (1.9, 1.45))):
        cx = x + w / 2
        box("house", (cx, 4.72, 0.03 + h / 2), (w - 0.12, 1.7, h), cols[k], 0.07)
        box("roof", (cx, 4.72, h + 0.12), (w, 1.85, 0.2), M["red"] if k % 2 == 0 else M["baseA"], 0.07)
        box("door", (cx + 0.3, 3.86, 0.3), (0.3, 0.05, 0.55), M["shelf"], 0.02)
        for wx in (-0.42, 0.0):
            for wz in ((0.95,) if h < 1.7 else (0.95, 1.55)):
                box("win", (cx + wx - 0.05, 3.86, wz), (0.26, 0.04, 0.3), M["dark"], 0.02)
        x += w
    for (tx, ty, s) in ((-4.25, 3.35, 0.9), (4.3, 3.3, 1.0), (-4.3, -5.3, 0.75), (4.3, -5.35, 0.8)):
        box("trunk", (tx, ty, 0.2), (0.12 * s, 0.12 * s, 0.34 * s), M["shelf"], 0.03)
        for dz, w in ((0.46, 0.5), (0.68, 0.36), (0.85, 0.22)):
            box("leaf", (tx, ty, dz * s + 0.02), (w * s, w * s, 0.24 * s), M["leaf"], 0.08, rot=rng.uniform(0, 1))
    # crowd: instanced meshes, one healthy and one zombie figure per person, plus a red flash ring
    zskin = [mat(f"zskin{i}", c) for i, c in enumerate(((0.44, 0.72, 0.17), (0.38, 0.68, 0.19), (0.52, 0.74, 0.20)))]
    zshirt = [mat(f"zshirt{i}", c) for i, c in enumerate(((0.30, 0.42, 0.20), (0.36, 0.44, 0.24), (0.27, 0.38, 0.22)))]
    zhair, zpants = mat("zhair", (0.27, 0.47, 0.12)), mat("zpants", (0.22, 0.27, 0.18))
    healthy = [figure(M["shirt"][rng.randrange(7)], M["skin"][rng.randrange(5)], M["hair"][rng.randrange(5)],
                      M["pants"][rng.randrange(3)], M["eye"]) for _ in range(12)]
    zombie = [figure(zshirt[i], zskin[i], zhair, zpants, M["red_glow"], zombie=True) for i in range(3)]
    ring_t = kit.cyl("ring", (0, 0, -5), 0.5, 0.03, M["red_glow"], 20, smooth_shade=False)
    ring_t.hide_render = True
    crowd = [dict(h=inst("h", healthy[p["var"]]), z=inst("z", zombie[p["zvar"]]), ring=inst("r", ring_t.data))
             for p in PPL]
    you = kit.person(M, rng, you=True)
    you["size"] = 0.68
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.16, depth=0.26, rotation=(math.pi, 0, math.pi / 4))
    zmark = bpy.context.object
    zmark.data.materials.append(M["red_glow"])
    # the quarantine pen: striped clay barrier, four sides
    pen = []
    for side in range(4):
        for k in range(4):
            u = (k - 1.5) * (2 * PEN_WALL / 4)
            loc = (u, -PEN_WALL, 0.2) if side == 0 else (u, PEN_WALL, 0.2) if side == 1 else \
                (-PEN_WALL, u, 0.2) if side == 2 else (PEN_WALL, u, 0.2)
            size = (2 * PEN_WALL / 4 + (0.12 if k in (0, 3) else 0.0), 0.13, 0.4)
            b = box("pen", loc, size if side < 2 else (size[1], size[0], size[2]),
                    M["red"] if (k + side) % 2 else M["white"], 0.04)
            pen.append(b)
    pen = kit.group("pen", pen, (PEN[0], PEN[1], 0.03))
    # the map board: sea, and a mosaic of land tiles that can turn green one by one
    sea = mat("sea", (0.26, 0.42, 0.50))
    base(XB, dict(a=M["baseA"], b=M["baseB"], t=sea))
    tmat = kit.color_mat("tile")
    t0 = box("tile", (0, 0, -5), (TS - 0.045, TS - 0.045, 0.16), tmat, 0.05)
    dg = bpy.context.evaluated_depsgraph_get()
    tme = bpy.data.meshes.new_from_object(t0.evaluated_get(dg))
    t0.hide_render = True
    tiles = []
    for (tx, ty) in TILES:
        o = inst("tile", tme)
        o.location = (XB + tx, ty, 0.08)
        o.color = (*SAND, 1)
        tiles.append(o)
    origin = kit.cyl("origin", (XB + TILES[0][0], TILES[0][1], 0.2), 0.11, 0.1, M["red_glow"], 16, smooth_shade=False)
    key2 = bpy.data.lights.new("key2", "AREA")
    k1 = M["_key"]
    key2.energy, key2.color, key2.size = k1.data.energy, k1.data.color, k1.data.size
    o = bpy.data.objects.new("key2", key2)
    sc.collection.objects.link(o)
    o.location = (k1.location.x + XB, k1.location.y, k1.location.z)
    o.rotation_euler = k1.rotation_euler
    return sc, dict(M=M, crowd=crowd, you=you, zmark=zmark, pen=pen, tiles=tiles, origin=origin)


# ---------------------------------------------------------------------------------------------- posing
def pose(sc, O, i):
    t = i / FPS
    s = SV[i]
    M = O["M"]
    run2 = t >= T_RUN2
    kq = kit.ramp(t, 35.45, 36.3) if run2 else 0.0
    cheer = kit.ramp(t, 37.6, 38.4) if run2 else 0.0
    hz = math.pi / 2
    for k, (p, o) in enumerate(zip(PPL, O["crowd"])):
        x, y = place(k, p, kq)
        ts = p["ts"] if not (run2 and k >= 8) else 1e9
        turn = min(max((s - ts) / 0.07, 0.0), 1.0)
        h, z, ring = o["h"], o["z"], o["ring"]
        if turn < 1:
            hop = 0.05 * cheer * abs(math.sin(t * 6.5 + p["ph"]))
            bob = 0.008 * math.sin(t * 2.2 + p["ph"])
            sq = 1 - turn
            h.location = (x, y, 0.03 + hop + bob)
            h.rotation_euler = (0, 0, p["face"] + 0.18 * math.sin(t * 0.9 + p["ph"]))
            h.scale = (p["size"] * sq, p["size"] * sq, p["size"] * sq)
        else:
            h.scale = (0, 0, 0)
        if turn > 0:
            a = math.atan2(CY - y, -x)                     # every zombie faces VOCÊ
            lunge = 0.03 * math.sin(t * 2.6 + p["ph"])
            zs = p["size"] * kit.pop(s, ts, 0.16)
            z.location = (x + lunge * math.cos(a), y + lunge * math.sin(a), 0.03)
            z.rotation_euler = (0.10 + 0.05 * math.sin(t * 2.6 + p["ph"]), 0.13 * math.sin(t * 1.9 + p["ph"]), a + hz)
            z.scale = (zs, zs, zs)
            u = (s - ts) / 0.3
            rs = math.sin(math.pi * u) * 0.36 if 0 < u < 1 else 0.0
            ring.location = (x, y, 0.045)
            ring.scale = (rs, rs, 1 if rs else 0)
        else:
            z.scale = (0, 0, 0)
            ring.scale = (0, 0, 0)
    # VOCÊ: looks around nervously while surrounded, cheers when the pen holds
    you = O["you"]
    scared = max(1 - kit.ramp(t, T_REW, T_REW + 0.8), kit.ramp(t, 14.6, 15.4) * (1 - kit.ramp(t, T_BACK + 0.6, T_BACK + 1.2)))
    look = math.radians(-90 + 55 * math.sin(t * 2.4) * scared)
    kit.pose_person(you, (0, CY, 0.03 + 0.06 * cheer * abs(math.sin(t * 6.5))), (math.cos(look), math.sin(look)),
                    False, t, 1.0, squint=scared > 0.5, arms_up=scared > 0.5 or cheer > 0.5)
    zx, zy = place(0, PPL[0], kq)
    zm = O["zmark"]
    kz = kit.ramp(t, T_ZERO - 0.5, T_ZERO) * (1 - kit.ramp(t, 8.4, 9.0)) + kit.ramp(t, T_RUN2 - 0.3, T_RUN2 + 0.2) * (1 - kit.ramp(t, 35.2, 35.7))
    zm.location = (zx, zy, 0.74 + 0.03 * math.sin(t * 5.0))
    zm.scale = (kz, kz, kz)
    # the pen drops in on day 3 of the second run, with a small bounce
    pen = O["pen"]
    if run2 and t >= T_WALL:
        u = (t - T_WALL) / 0.42
        zdrop = 4.2 * (1 - u * u) if u < 1 else 0.14 * abs(math.sin((u - 1) * 5.2)) * math.exp(-(u - 1) * 3.0)
        pen.location = (PEN[0], PEN[1], 0.03 + zdrop)
        pen.scale = (1, 1, 1)
    else:
        pen.scale = (0, 0, 0)
    # the map: green share = infected / everyone
    cnt = count(s, run2)
    f = min(1.0, cnt / POP) * len(TILES) if not run2 else 0.0
    for k, o in enumerate(O["tiles"]):
        g = kit.smooth(f - k)
        o.color = (kit.lerp(SAND[0], GREEN[0], g), kit.lerp(SAND[1], GREEN[1], g), kit.lerp(SAND[2], GREEN[2], g), 1)
        o.location.z = 0.08 + 0.05 * g
    ko = 1 - kit.smooth(f / 2.0)
    O["origin"].scale = (ko, ko, ko)
    # camera: close on VOCÊ, wide, close on patient zero, slow pull-out, VOCÊ again, slide to the map, back, the pen, wide
    wide = (kit.Vector((0, -0.25, 0.1)), 64.0)
    k_you = 1 - kit.ramp(t, T_REW, T_REW + 1.7)
    k_zero = kit.ramp(t, 4.5, 5.8) * (1 - kit.ramp(t, 8.3, 14.6))   # one slow pull-out as it grows
    k_last = kit.ramp(t, 15.3, 16.8) * (1 - kit.ramp(t, 19.0, 19.5))      # day 8: back in on VOCÊ, surrounded
    k_map = kit.ramp(t, T_MAP, T_MAP + 1.6) * (1 - kit.ramp(t, T_BACK, T_BACK + 1.6))
    k_pen = kit.ramp(t, 32.9, 34.5) * (1 - kit.ramp(t, 38.0, 39.8))
    tgt, lens = wide
    tgt, lens = tgt.lerp(kit.Vector((0, CY + 0.1, 0.3)), k_you), kit.lerp(lens, 165.0, k_you)
    tgt, lens = tgt.lerp(kit.Vector((PEN[0] + 0.1, PEN[1] + 0.1, 0.2)), k_zero), kit.lerp(lens, 205.0, k_zero)
    tgt, lens = tgt.lerp(kit.Vector((0, CY + 0.1, 0.3)), k_last), kit.lerp(lens, 120.0, k_last)
    tgt, lens = tgt.lerp(kit.Vector((XB, -0.25, 0.1)), k_map), kit.lerp(lens, 64.0, k_map)
    tgt, lens = tgt.lerp(kit.Vector((PEN[0] + 0.55, PEN[1] + 0.45, 0.2)), k_pen), kit.lerp(lens, 150.0, k_pen)
    kit.aim(M, tgt, az=-90, el=56, dist=31.0, lens=lens)
    phase = "hook" if t < T_REW else "rewind" if t < T_ZERO else "run1" if t < T_BACK else "rewind" if t < T_RUN2 else "run2"
    return {"pts": {"you": (0, CY, 1.05), "zero": (zx, zy, 0.85), "pen": (PEN[0], PEN[1] + PEN_WALL, 0.5),
                    "map": (XB - 0.35, 4.6, 0.2), "origin": (XB + TILES[0][0], TILES[0][1], 0.3)},
            "s": round(s, 4), "day": max(0, min(28, int(s + 1e-6))), "inf": int(round(cnt)), "phase": phase,
            "green": round(min(1.0, cnt / POP), 4) if not run2 else 0.0}


if __name__ == "__main__":
    kit.run(build, pose, N)

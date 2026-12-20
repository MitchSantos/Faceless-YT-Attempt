"""CuboLab: "3 portas, 1 prêmio: você troca?" (clay game-show stage on the desk).

Three doors, one prize, two goats. You pick a door; the host, who knows where the prize is, always opens another
door with a goat and always offers the switch. Staying wins 1/3 of the time, switching wins 2/3.
The 1,000 games tallied on screen are simulated here at import with a seeded RNG (see GAMES / PREFIX).
    python tools/explainer/portas.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.5
N = int(END * FPS)
# beats (keep in step with portas_overlay.py)
T_REW, T_PICK, T_HOST, T_OPEN, T_ASK, T_SIM, T_WHY, T_PAIR, T_TAKE, T_FOLD, T_ANS, T_WIN, T_CARD = (
    2.6, 5.0, 6.6, 8.3, 10.6, 14.0, 25.5, 28.0, 31.0, 33.4, 36.5, 38.0, 41.5)
DX, DW, DH = 2.2, 1.5, 3.0            # door spacing, width, height
PZ = 0.5                              # platform height (the doors stand on it)
WY = 1.4                              # front face of the door wall
DOOR_X = (-DX, 0.0, DX)
OPEN = math.radians(104)
YOU_Y, HOST = -2.0, (3.3, -2.0)
N_GAMES = 1000


def simulate(n=N_GAMES, seed=2026):
    """n games under the standard rules. Returns [(prize, pick, opened)] with doors 0..2."""
    rng = random.Random(seed)
    games = []
    for _ in range(n):
        p, c = rng.randrange(3), rng.randrange(3)
        h = rng.choice([d for d in range(3) if d != c and d != p])   # never your door, never the prize
        games.append((p, c, h))
    return games


GAMES = simulate()
PREFIX = [(0, 0)]                     # (stay wins, switch wins) after k games
for _p, _c, _h in GAMES:
    s, w = PREFIX[-1]
    PREFIX.append((s + (_p == _c), w + (_p != _c)))
MAIN = (1, 0, 2)                      # the game played in full: prize behind door 2, you pick 1, host opens 3
# the replayed games: (start, length), faster and faster
SLOTS = []
_t = T_SIM + 0.6
for _d in (2.4, 1.9, 1.5, 1.3, 1.2, 1.1):
    SLOTS.append((_t, _d))
    _t += _d
T_SIM_END = _t                        # 24.0
T_RACE0, T_RACE1 = SLOTS[2][0], T_SIM_END - 0.6


def slot_at(t):
    for j, (s, d) in enumerate(SLOTS):
        if s <= t < s + d:
            return j, (t - s) / d
    return None, 0.0


def game_at(t):
    """(prize, pick, opened) for whatever game is on the stage at time t."""
    if SLOTS[0][0] <= t < T_SIM_END:
        return GAMES[max(k for k, (s, _) in enumerate(SLOTS) if t >= s)]
    return MAIN


def count_at(t):
    """How many of the 1,000 games are on the tally at time t."""
    done = sum(1 for s, d in SLOTS if t >= s + 0.6 * d)
    if t < T_SIM:
        return 0
    race = 0.0
    if t > T_RACE0:
        race = N_GAMES * min(1.0, (t - T_RACE0) / (T_RACE1 - T_RACE0)) ** 2.4
    return int(min(N_GAMES, max(done, race)))


def door_events():
    """(door, t_open, dur_open, t_close, dur_close)"""
    ev = [(2, -2.0, 0.6, T_REW, 0.7), (2, T_OPEN, 0.7, T_SIM, 0.5)]
    for j, (s, d) in enumerate(SLOTS):
        p, c, h = GAMES[j]
        for k in range(3):
            ev.append((k, s + (0.20 if k == h else 0.42) * d, 0.18 * d, s + 0.76 * d, 0.19 * d))
    ev += [(2, T_TAKE + 0.4, 0.6, 99, 1), (1, T_WIN, 0.6, 99, 1), (0, T_WIN + 1.3, 0.6, 99, 1)]
    return ev


EVENTS = door_events()


def door_open(k, t):
    return max(kit.ramp(t, a, a + da) * (1 - kit.ramp(t, b, b + db)) for d, a, da, b, db in EVENTS if d == k)


def keyed(t, v0, keys):
    """Value that eases to each (t0, t1, v) in turn."""
    v = v0
    for t0, t1, v1 in keys:
        v = kit.lerp(v, v1, kit.ramp(t, t0, t1))
    return v


MARK_KEYS = [(s, s + 0.2 * d, DOOR_X[GAMES[j][1]]) for j, (s, d) in enumerate(SLOTS)] + [
    (T_SIM_END + 0.2, T_SIM_END + 1.1, DOOR_X[0]), (T_ANS + 0.2, T_ANS + 1.3, DOOR_X[1])]
YOU_KEYS = [(4.0, T_PICK, DOOR_X[0]), (T_SIM, T_SIM + 0.8, 0.0), (T_SIM_END + 0.2, T_SIM_END + 1.2, DOOR_X[0]),
            (T_ANS + 0.2, T_ANS + 1.4, DOOR_X[1])]


def goat(M, fur):
    horn, eye = M["shelf"], M["eye"]
    parts = [box("gBody", (0, 0, 0.62), (0.90, 0.42, 0.44), fur, 0.12)]
    for sx in (-0.32, 0.32):
        for sy in (-0.12, 0.12):
            parts.append(box("gLeg", (sx, sy, 0.21), (0.12, 0.12, 0.42), fur, 0.04))
            parts.append(box("gHoof", (sx, sy, 0.04), (0.13, 0.13, 0.08), M["dark"], 0.03))
    parts += [box("gNeck", (0.40, 0, 0.88), (0.24, 0.26, 0.34), fur, 0.07),
              box("gHead", (0.50, 0, 1.12), (0.40, 0.36, 0.32), fur, 0.09),
              box("gSnout", (0.72, 0, 1.05), (0.22, 0.26, 0.20), M["trim"], 0.06),
              box("gBeard", (0.70, 0, 0.88), (0.10, 0.10, 0.20), M["dark"], 0.04),
              box("gTail", (-0.47, 0, 0.80), (0.10, 0.10, 0.16), fur, 0.04)]
    for sy in (-1, 1):
        parts.append(box("gHorn", (0.40, sy * 0.11, 1.36), (0.09, 0.09, 0.26), horn, 0.035))
        parts.append(box("gEar", (0.36, sy * 0.22, 1.16), (0.10, 0.14, 0.09), M["trim"], 0.03))
        parts.append(box("gEye", (0.56, sy * 0.183, 1.15), (0.07, 0.02, 0.10), eye, 0.01))
    g = kit.group("goat", parts)
    g.scale = (1.25, 1.25, 1.25)
    return g


def gift(M):
    gold = mat("gold", (0.90, 0.56, 0.10), emit=(1.0, 0.55, 0.10), strength=0.22)
    ribbon = M["white"]
    parts = [box("pedestal", (0, 0, 0.40), (0.80, 0.80, 0.80), M["trim"], 0.06),
             box("pedTop", (0, 0, 0.84), (0.95, 0.95, 0.10), M["baseB"], 0.04),
             box("gift", (0, 0, 1.34), (0.84, 0.84, 0.84), gold, 0.07),
             box("lid", (0, 0, 1.80), (0.94, 0.94, 0.20), gold, 0.06),
             box("ribV", (0, 0, 1.40), (0.20, 0.96, 1.02), ribbon, 0.03),
             box("ribH", (0, 0, 1.40), (0.96, 0.20, 1.02), ribbon, 0.03),
             box("bowL", (-0.17, 0, 2.02), (0.30, 0.22, 0.20), ribbon, 0.08),
             box("bowR", (0.17, 0, 2.02), (0.30, 0.22, 0.20), ribbon, 0.08)]
    return kit.group("prize", parts)


def build():
    rng = random.Random(11)
    sc, M = kit.start("B")
    kit.slab(M, 7.8, 5.8, tiles=(8, 6))
    box("backwall", (0, 6.0, 9), (60, 0.4, 26), mat("backwall", (0.25, 0.37, 0.38)), 0.0)
    wall, trim, dark = mat("stagewall", (0.56, 0.25, 0.19)), M["trim"], mat("alcove", (0.20, 0.13, 0.12), 0.9)
    box("platform", (0, 1.55, PZ / 2), (7.2, 2.6, PZ), M["baseB"], 0.06)
    box("step", (0, 0.05, PZ / 4), (7.2, 0.5, PZ / 2), M["baseB"], 0.05)
    edges = [-3.3, -DX - DW / 2, -DX + DW / 2, -DW / 2, DW / 2, DX - DW / 2, DX + DW / 2, 3.3]
    for a, b in zip(edges[0::2], edges[1::2]):
        box("pillar", ((a + b) / 2, 2.0, PZ + DH / 2), (b - a, 1.2, DH), wall, 0.05)
    box("header", (0, 2.0, PZ + DH + 0.42), (6.6, 1.2, 0.84), wall, 0.06)
    box("cornice", (0, 1.95, PZ + DH + 0.9), (6.9, 1.4, 0.14), trim, 0.05)
    box("alcoveBack", (0, 2.62, PZ + DH / 2), (6.6, 0.1, DH), dark, 0.0)
    for k, x in enumerate(DOOR_X):
        for sx in (-1, 1):
            box("jamb", (x + sx * (DW / 2 + 0.05), WY - 0.03, PZ + DH / 2), (0.10, 0.10, DH + 0.1), trim, 0.03)
        box("lintel", (x, WY - 0.03, PZ + DH + 0.05), (DW + 0.2, 0.10, 0.10), trim, 0.03)
        box("plaque", (x, WY - 0.03, PZ + DH + 0.46), (0.62, 0.08, 0.50), trim, 0.05)
        kit.text(str(k + 1), (x, WY - 0.085, PZ + DH + 0.46), 0.44, M["dark"], extrude=0.012)
        d = kit.bpy.data.lights.new("alcoveLamp", "AREA")           # so the goat / prize reads when the door opens
        d.energy, d.color, d.size = 40, (1.0, 0.85, 0.65), 0.9
        o = kit.bpy.data.objects.new("alcoveLamp", d)
        sc.collection.objects.link(o)
        o.location = (x, 1.75, PZ + DH - 0.06)
    for i in range(9):                                              # marquee bulbs between the plaques
        x = -3.0 + i * 0.75
        if min(abs(x - dx) for dx in DOOR_X) > 0.5:
            kit.ball("bulb", (x, WY - 0.04, PZ + DH + 0.46), 0.09, M["glow"], 16)
    # doors: hinged on their left edge, swinging out toward the camera
    door_m, inset = mat("door", (0.33, 0.20, 0.13)), mat("doorInset", (0.40, 0.25, 0.16))
    doors = []
    for k, x in enumerate(DOOR_X):
        parts = [box("door", (DW / 2, 0, DH / 2), (DW - 0.03, 0.12, DH - 0.03), door_m, 0.04),
                 box("inset", (DW / 2, -0.05, DH * 0.5), (DW - 0.34, 0.06, DH - 0.4), inset, 0.03),
                 box("knob", (DW - 0.17, -0.11, DH * 0.42), (0.11, 0.10, 0.11), M["glow"], 0.04),
                 kit.text(str(k + 1), (DW / 2, -0.09, DH * 0.62), 1.15, trim, extrude=0.02)]
        doors.append(kit.group("doorHinge", parts, (x - DW / 2, WY - 0.02, PZ)))
    prize = gift(M)
    goats = [goat(M, M["white"]), goat(M, mat("fur2", (0.74, 0.66, 0.56)))]
    # the pick marker: a teal arrow over the door and a teal strip at its foot
    kit.bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.36, depth=0.56, rotation=(math.pi, 0, math.pi / 4))
    arrow = kit.bpy.context.object
    arrow.data.materials.append(M["accent_glow"])
    strip = box("pickStrip", (0, 0, 0), (DW + 0.1, 0.22, 0.09), M["accent_glow"], 0.03)
    # the "these two together" bracket
    bar = box("bracketBar", (0, 0, 0), (1.0, 0.14, 0.14), M["white"], 0.04)
    ticks = [box("bracketTick", (0, 0, 0), (0.14, 0.14, 0.42), M["white"], 0.04) for _ in range(2)]
    you = kit.person(M, rng, you=True, marker=False)
    you["size"] = 1.6
    host = kit.person(M, rng, shirt=M["shirt"][0])
    host["size"] = 1.5
    tie = box("bowtie", (0, -0.12, 0.63), (0.17, 0.04, 0.07), M["red"], 0.015)
    tie.parent = host["root"]
    key = M["_key"]
    key.location = (-8, -12, 14)
    key.data.energy, key.data.size = 1700, 7.0
    key.rotation_euler = (kit.Vector((0, 0, 1.8)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 380, (1.0, 0.9, 0.8), 5.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (5, -11, 3)
    o.rotation_euler = (kit.Vector((0, 0, 1.8)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, doors=doors, prize=prize, goats=goats, arrow=arrow, strip=strip, bar=bar, ticks=ticks,
                    you=you, host=host)


def arms(r, kL, kR):
    """Eased arm raise (0 down, 1 up) per arm; overrides pose_person's snap."""
    for a, sx, k in (("armL", -1, kL), ("armR", 1, kR)):
        r["parts"][a].location = (sx * kit.lerp(0.235, 0.27, k), 0, kit.lerp(0.47, 0.78, k))


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    p, c, h = game_at(t)
    j, u = slot_at(t)
    ang = [door_open(k, t) for k in range(3)]
    for k, d in enumerate(O["doors"]):
        d.rotation_euler.z = -OPEN * ang[k]
    # what is behind the doors
    O["prize"].location = (DOOR_X[p], 2.0, PZ)
    for g, k in zip(O["goats"], [k for k in range(3) if k != p]):
        g.location = (DOOR_X[k] - 0.26, 2.08, PZ)
        g.rotation_euler.z = -0.45
    # the pick marker
    mx = keyed(t, DOOR_X[0], MARK_KEYS)
    ms = 1.0
    drop = 0.0
    if T_REW <= t < T_PICK:
        ms, drop = 1 - kit.ramp(t, T_REW, T_REW + 0.5), 0.0
    if T_PICK <= t < T_PICK + 1.0:
        k = (t - T_PICK) / 0.45
        ms = kit.pop(t, T_PICK, 0.35)
        drop = 2.2 * (1 - kit.ease(k)) + (0.22 * math.sin(math.pi * min(1.0, max(0.0, (k - 1) / 0.8))) if k > 1 else 0.0)
    az = PZ + DH + 1.42 + 0.06 * math.sin(t * 3.2) + drop
    O["arrow"].location, O["arrow"].scale = (mx, WY - 0.2, az), (ms, ms, ms)
    O["strip"].location, O["strip"].scale = (mx, WY - 0.33, PZ + 0.03), (ms, ms, ms)
    # the bracket over "the other two doors", folding onto door 2 once the goat is out
    bs = kit.pop(t, T_PAIR, 0.4) * (1 - kit.ramp(t, T_ANS - 0.2, T_ANS + 0.4))
    fold = kit.ramp(t, T_FOLD, T_FOLD + 1.3)
    x0, x1 = -DW / 2, kit.lerp(DX + DW / 2, DW / 2, fold)
    bz = PZ + DH + 1.55
    O["bar"].location, O["bar"].scale = ((x0 + x1) / 2, WY - 0.2, bz), ((x1 - x0) * bs, bs, bs)
    for tk, x in zip(O["ticks"], (x0 + 0.07, x1 - 0.07)):
        tk.location, tk.scale = (kit.lerp((x0 + x1) / 2, x, bs), WY - 0.2, bz - 0.2), (bs, bs, bs)
    # VOCÊ
    you = O["you"]
    yx = keyed(t, -1.1, YOU_KEYS)
    vx = (keyed(t + 0.02, -1.1, YOU_KEYS) - keyed(t - 0.02, -1.1, YOU_KEYS)) / 0.04
    moving = abs(vx) > 0.15
    hx, tilt, z, up = 0.0, (0.0, 0.0), 0.03, 0.0
    if t < 4.0:                                        # torn between the two closed doors
        w = math.sin(t * 2.5 + 0.9) * (1 - kit.ramp(t, T_REW, 3.6))
        hx, tilt, yx = 0.85 * w, (0.0, 0.07 * w), yx + 0.10 * w
    elif moving:
        hx = 1.6 * max(-1.0, min(1.0, vx / 1.2))
    elif T_ASK <= t < T_SIM:                           # stay on 1 or go to 2?
        w = 0.5 - 0.5 * math.cos((t - T_ASK) * 2.4)
        hx, tilt = 0.9 * w, (0.0, 0.06 * w)
    elif T_OPEN + 0.5 <= t < T_ASK:
        hx = 1.1 * kit.ramp(t, T_OPEN + 0.5, T_OPEN + 0.9)   # looks at the goat
    elif T_SIM <= t < T_SIM_END:
        hx = max(-1.0, min(1.0, (mx - yx) / 2.2))
    elif T_TAKE + 0.6 <= t < T_ANS:
        hx = 0.9 * kit.ramp(t, T_TAKE + 0.6, T_TAKE + 1.1)
    if t >= T_WIN + 0.5:                               # the prize
        e = (t - T_WIN - 0.5)
        hop = abs(math.sin(e * 6.5)) * 0.32 * (1 - kit.ramp(t, T_WIN + 2.2, T_WIN + 3.2))
        z, up = z + hop, kit.ramp(t, T_WIN + 0.5, T_WIN + 0.75)
    kit.pose_person(you, (yx, YOU_Y, z), (hx, -0.9), moving, t, 1.0, tilt=tilt)
    arms(you, up, up)
    # the host: points when he opens a door
    host = O["host"]
    point = max(kit.ramp(t, T_OPEN - 0.5, T_OPEN) * (1 - kit.ramp(t, T_OPEN + 1.6, T_OPEN + 2.2)),
                kit.ramp(t, T_TAKE, T_TAKE + 0.4) * (1 - kit.ramp(t, T_TAKE + 1.8, T_TAKE + 2.4)),
                (kit.ramp(u, 0.08, 0.22) * (1 - kit.ramp(u, 0.5, 0.7))) if j is not None else 0.0,
                0.0 if t >= 0.9 else 1 - kit.ramp(t, 0.3, 0.9))
    step = kit.ramp(t, T_HOST - 0.4, T_HOST + 0.4) * (1 - kit.ramp(t, T_ASK + 0.2, T_ASK + 1.0))
    bob = 0.03 * abs(math.sin(t * 2.0 + 1.0))
    kit.pose_person(host, (HOST[0] - 0.25 * step, HOST[1] + 0.25 * step, 0.03 + bob), (-0.55, -0.85), False, t, 1.0)
    arms(host, 0.0, point)
    # camera: the whole stage; a push toward the goat door, and one onto the winning door at the end
    k_goat = kit.ramp(t, T_OPEN - 0.9, T_OPEN + 0.5) * (1 - kit.ramp(t, T_SIM - 1.6, T_SIM - 0.2))
    k_win = kit.ramp(t, T_WIN - 0.6, T_WIN + 1.0)
    tgt, lens = kit.Vector((0, 0, 2.0)), 97.0
    tgt, lens = tgt.lerp(kit.Vector((0.15, 0, 1.95)), k_goat), kit.lerp(lens, 103.0, k_goat)
    tgt, lens = tgt.lerp(kit.Vector((0.2, 0, 2.12)), k_win), kit.lerp(lens, 110.0, k_win)
    kit.aim(M, tgt, az=-90, el=20, dist=40.0, lens=lens, focus=(tgt.x, 0.6, tgt.z))
    n = count_at(t)
    res = None
    if j is not None and 0.6 <= u < 0.8:
        res = "T" if GAMES[j][0] != GAMES[j][1] else "F"
    pts = {"you": (yx, YOU_Y, 1.9), "host": (HOST[0], HOST[1], 1.78), "mark": (mx, WY - 0.2, az + 0.45),
           "bracket": ((x0 + x1) / 2, WY - 0.2, bz + 0.35), "stage": (0, WY, PZ + DH + 1.2)}
    for k, x in enumerate(DOOR_X):
        pts[f"top{k}"] = (x, WY - 0.2, PZ + DH + 1.95)
        pts[f"in{k}"] = (x, 2.0, PZ + DH - 0.25)
        pts[f"low{k}"] = (x, WY, PZ + DH * 0.30)
    return {"pts": pts, "prize": p, "pick": c, "open": [round(a, 3) for a in ang], "n": n,
            "stay": PREFIX[n][0], "sw": PREFIX[n][1], "res": res, "slot": j}


print(f"[portas] {N_GAMES} simulated games: FICAR ganha {PREFIX[-1][0]}, TROCAR ganha {PREFIX[-1][1]}")

if __name__ == "__main__":
    kit.run(build, pose, N)

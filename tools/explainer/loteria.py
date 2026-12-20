"""CuboLab: "Qual a chance de ganhar na loteria?" (a clay ball drum, a rack and a line of tickets on the desk).

Facts shown: a lottery where you pick 6 numbers out of 60 has 60 x 59 x 58 x 57 x 56 x 55 / 720 = 50.063.860
possible games (720 = 6 x 5 x 4 x 3 x 2 x 1, the orders in which the same 6 balls can come out), so one ticket has
a 1 in 50.063.860 chance of getting all 6. One ticket a week: on average 50.063.860 weeks, about 960 thousand years.
No brand, no logo: a plain cage drum with 60 cream balls.
Everything is a pure function of the frame: ball layout, drum angle and all timings are planned at import.
    python tools/explainer/loteria.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
V = kit.Vector
bpy = kit.bpy

# ---- timing (keep in step with loteria_overlay.py) ----
T_D = (3.2, 5.0, 6.8, 8.6, 10.4, 12.2)     # each drawn ball leaves the drum
FLY = 0.8                                  # ...and lands in the rack FLY s later
T_SORT, T_SORT1 = 14.8, 16.2               # the six balls put themselves in order
T_YOURS = 20.0                             # VOCÊ shows the ticket
T_LINE, T_LINE1 = 21.8, 28.4               # one ticket for every game, in a line off the desk
T_WEEK, T_WEEK1 = 29.0, 34.0               # one ticket a week: the years go by
T_ANS, T_ALG, T_YOU = 36.4, 38.0, 39.6
T_CARD = 41.0

# ---- layout (x across the screen, y away from the camera, z up) ----
C = V((-1.3, 1.0, 3.05))                  # drum centre
R = 1.35                                   # cage radius
BR = 0.14                                  # ball radius in the drum
RACK_X0, RACK_DX, RACK_Y, RACK_Z = 0.98, 0.47, 0.15, 1.95   # rack slots; RACK_Z = ball centre
RB = 0.19                                  # ball radius on the rack
YOU = V((0.1, -1.45, 0.03))
STRANGER = V((-2.35, -1.3, 0.03))
LINE_Y, LINE_Z = -3.2, -0.62
NB = 170                                   # ticket bundles in the line
STACK = V((0.95, -1.6, 0.0))
NS = 26                                    # tickets on the weekly pile
DRAWN = (41, 7, 56, 22, 13, 38)            # the six numbers, in the order they come out
SORTED = sorted(DRAWN)


# ---- the 60 balls: lanes across x, rings around the drum axis (x); no two can touch ----
def _layout():
    rng = random.Random(60)
    slots = []
    for k in range(8):
        x = -0.945 + 0.27 * k
        for s, (r, mult) in enumerate(((0.20, 1.0), (0.50, -1.35), (0.80, 1.7))):
            if math.hypot(x, r) > 1.0:
                continue
            n = int(2 * math.pi * r / 0.30)
            ph0 = rng.uniform(0, 2 * math.pi)
            for j in range(n):
                slots.append((x, r, mult * (1 + 0.15 * (k % 3)), ph0 + 2 * math.pi * j / n))
    rng.shuffle(slots)
    return slots[:60]


BALLS = _layout()
DRAW_IDX = (3, 17, 29, 41, 50, 8)          # which of the 60 balls are drawn
assert len(BALLS) == 60


def spin_speed(t):
    """Drum speed (rad/s)."""
    v = 1.9
    v = kit.lerp(v, 0.5, kit.ramp(t, 13.4, 14.6))
    v = kit.lerp(v, 5.5, kit.ramp(t, T_WEEK, T_WEEK + 1.2))
    v = kit.lerp(v, 1.2, kit.ramp(t, T_WEEK1, T_WEEK1 + 1.5))
    return v


def _angles():
    out, a = [], 0.0
    for i in range(N + 2):
        out.append(a)
        a += spin_speed(i / FPS) / FPS
    return out


ANG = _angles()


def line_point(s):
    """Point along the ticket line (s in world units from its start) and its heading angle."""
    return -1.6 + s, LINE_Y, 0.0


BUNDLE_DS = 0.52


def bundle_time(k):
    return T_LINE + 0.4 + (T_LINE1 - T_LINE - 0.9) * (k / (NB - 1)) ** 0.55


def stack_time(k):
    return T_WEEK + 1.0 + (T_WEEK1 - T_WEEK - 1.2) * (k / (NS - 1)) ** 0.7


def build():
    rng = random.Random(48)
    sc, M = kit.start("B")
    kit.slab(M, 7.4, 5.0, tiles=(8, 5))
    box("backwall", (0, 6.5, 25), (400, 0.4, 60), mat("backwall", (0.25, 0.37, 0.38)), 0.0)
    metal = mat("cage", (0.86, 0.80, 0.68), 0.55)
    # drum: a cage of rings that turns on a horizontal axle
    rings = []
    for k in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.035, major_segments=64, minor_segments=8,
                                         location=(0, 0, 0), rotation=(k * math.pi / 4, 0, 0))
        o = bpy.context.object
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(metal)
        rings.append(o)
    for sx in (-1, 1):
        rr = math.sqrt(R * R - 0.62 ** 2)
        bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.035, major_segments=48, minor_segments=8,
                                         location=(sx * 0.62, 0, 0), rotation=(0, math.pi / 2, 0))
        o = bpy.context.object
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(metal)
        rings.append(o)
    cage = kit.group("cage", rings, tuple(C))
    kit.cyl("axle", (C.x, C.y, C.z), 0.07, 2 * R + 0.9, M["dark"], 16, (0, math.pi / 2, 0))
    for sx in (-1, 1):
        x = C.x + sx * (R + 0.42)
        box("post", (x, C.y, C.z / 2), (0.24, 0.34, C.z), M["shelf"], 0.06)
        box("foot", (x, C.y, 0.08), (0.62, 1.1, 0.16), M["baseB"], 0.05)
        kit.cyl("hub", (x - sx * 0.14, C.y, C.z), 0.16, 0.12, M["trim"], 24, (0, math.pi / 2, 0))
    kit.cyl("crankArm", (C.x + R + 0.62, C.y - 0.0, C.z - 0.22), 0.045, 0.5, M["dark"], 12)
    kit.cyl("crankKnob", (C.x + R + 0.62, C.y - 0.0, C.z - 0.5), 0.07, 0.16, M["red"], 16)
    # balls
    bm = [mat("ballA", (0.95, 0.91, 0.82)), mat("ballB", (0.93, 0.86, 0.70)), mat("ballC", (0.90, 0.80, 0.62))]
    balls = [kit.ball("ball", (0, 0, 0), BR, bm[k % 3] if k not in DRAW_IDX else bm[0], 24) for k in range(60)]
    # the rack on a little table
    cx, top = RACK_X0 + 2.5 * RACK_DX, RACK_Z - RB - 0.10
    box("rackTable", (cx, RACK_Y, top - 0.05), (6 * RACK_DX + 0.5, 0.95, 0.10), M["wall"], 0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("rackLeg", (cx + sx * (3 * RACK_DX + 0.05), RACK_Y + sy * 0.32, (top - 0.1) / 2), (0.12, 0.12, top - 0.1),
                M["shelf"], 0.03)
    box("rack", (cx, RACK_Y, top + 0.06), (6 * RACK_DX + 0.3, 0.55, 0.12), M["trim"], 0.04)
    box("rackLip", (cx, RACK_Y - 0.27, top + 0.15), (6 * RACK_DX + 0.3, 0.06, 0.10), M["shelf"], 0.02)
    for k in range(7):
        box("divider", (RACK_X0 + (k - 0.5) * RACK_DX, RACK_Y, top + 0.17), (0.04, 0.5, 0.12), M["shelf"], 0.015)
    # people
    you = kit.person(M, rng, you=True)
    you["size"] = 1.3
    hair = kit.color_mat("hairAge")
    you["parts"]["hair"].data.materials[0] = hair
    arm = you["parts"]["armR"]
    tk = box("ticket", (0, 0, 0), (0.28, 0.035, 0.36), M["white"], 0.02)
    tk.parent, tk.location, tk.rotation_euler = arm, (0.02, -0.12, -0.16), (0.15, 0, 0)
    for r_ in range(3):
        for c_ in range(2):
            g = box("grid", (0, 0, 0), (0.08, 0.02, 0.05), M["accent_glow"], 0.01)
            g.parent, g.location = tk, (-0.06 + 0.12 * c_, -0.02, 0.10 - 0.09 * r_)
    mouth = []
    for name, loc, size in (("mouth", (0, -0.205, 0.765), (0.12, 0.02, 0.028)),
                            ("mouthL", (-0.07, -0.205, 0.78), (0.03, 0.02, 0.05)),
                            ("mouthR", (0.07, -0.205, 0.78), (0.03, 0.02, 0.05))):
        m_ = box(name, (0, 0, 0), size, M["eye"], 0.008)
        m_.parent, m_.location = you["root"], loc
        mouth.append(m_)
    other = kit.person(M, rng, shirt=M["shirt"][3])
    other["size"] = 1.22
    other["parts"]["hair"].data.materials[0] = M["hair"][1]
    tk2 = box("ticket2", (0, 0, 0), (0.24, 0.03, 0.32), M["white"], 0.02)
    tk2.parent, tk2.location, tk2.rotation_euler = other["parts"]["armL"], (-0.02, -0.12, -0.16), (0.15, 0, 0)
    gold = mat("confettiGold", (0.90, 0.62, 0.16))
    conf = []
    for k in range(26):
        m_ = (gold, M["red"], M["white"])[k % 3]
        conf.append((box("confetti", (0, 0, 0), (0.09, 0.09, 0.025), m_, 0.01),
                     rng.uniform(-0.9, 0.9), rng.uniform(-0.5, 0.4), rng.uniform(1.7, 2.6), rng.uniform(0, 6.28),
                     rng.uniform(0.0, 0.5)))
    # the line of ticket bundles
    paper = [mat("paperA", (0.93, 0.90, 0.83)), mat("paperB", (0.88, 0.84, 0.75))]
    band = mat("band", (0.62, 0.30, 0.22))
    bundles = []
    for k in range(NB):
        b = box("bundle", (0, 0, 0), (0.44, 0.40, 0.50), paper[k % 2], 0.03)
        bb = box("bandB", (0, 0, 0), (0.46, 0.42, 0.08), band, 0.01)
        bb.parent = b
        bundles.append(b)
    # the weekly pile
    stack = [box("pileTicket", (0, 0, 0), (0.40, 0.30, 0.05), paper[k % 2], 0.015) for k in range(NS)]
    key = M["_key"]
    key.location = (-8, -12, 14)
    key.data.energy, key.data.size = 1700, 7.0
    key.rotation_euler = (V((0, 0, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 380, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (6, -11, 3)
    o.rotation_euler = (V((1, 0, 1.5)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, cage=cage, balls=balls, you=you, other=other, mouth=mouth, conf=conf, bundles=bundles,
                    stack=stack)


def rot_x(v, a):
    c, s = math.cos(a), math.sin(a)
    return V((v.x, v.y * c - v.z * s, v.y * s + v.z * c))


def tumble(k, i):
    x, r, mult, ph = BALLS[k]
    a = ph + mult * ANG[i]
    q = R / 1.15
    return C + V((x * q, r * q * math.cos(a), r * q * math.sin(a)))


def rack_pos(slot):
    return V((RACK_X0 + slot * RACK_DX, RACK_Y, RACK_Z))


def drawn_pos(j, t, i):
    """Position and radius of the j-th drawn ball at time t."""
    k = DRAW_IDX[j]
    td = T_D[j]
    exitp = C + V((0, 0, R + 0.18))
    if t < td:
        u = kit.ramp(t, td - 0.55, td)
        return tumble(k, i).lerp(exitp, u), BR
    land0 = rack_pos(j)
    if t < td + FLY:
        u = (t - td) / FLY
        e = kit.smooth(u)
        p = exitp.lerp(land0, e)
        p.z += 1.15 * math.sin(math.pi * e)
        return p, kit.lerp(BR, RB, kit.ease(u * 1.5))
    # landed; a little settle bounce
    p = V(land0)
    p.z += 0.10 * max(0.0, math.sin((t - td - FLY) * 14)) * max(0.0, 1 - (t - td - FLY) / 0.4)
    # sorting: each ball moves to its rank; those moving right go up and over, the others pass in front
    dst = SORTED.index(DRAWN[j])
    if dst != j and t >= T_SORT:
        u = kit.ramp(t, T_SORT, T_SORT1)
        tgt = rack_pos(dst)
        p = land0.lerp(tgt, u)
        lift = math.sin(math.pi * u)
        if dst > j:
            p.z += 0.62 * lift
        else:
            p.y -= 0.48 * lift
            p.z += 0.18 * lift
    return p, RB


def arms(r, kL, kR):
    for a, sx, k in (("armL", -1, kL), ("armR", 1, kR)):
        r["parts"][a].location = (sx * kit.lerp(0.235, 0.27, k), 0, kit.lerp(0.47, 0.70, k))


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    O["cage"].rotation_euler = (ANG[i], 0, 0)
    pts = {}
    for k, b in enumerate(O["balls"]):
        if k in DRAW_IDX:
            j = DRAW_IDX.index(k)
            p, r = drawn_pos(j, t, i)
            pts[f"b{j}"] = (p.x, p.y, p.z + r + 0.02)
        else:
            p, r = tumble(k, i), BR
        b.location = p
        s = r / BR
        b.scale = (s, s, s)
    # VOCÊ: watches the drum, then the rack, shows the ticket, waits, grows old, smiles
    you = O["you"]
    look = (-0.55, -0.85)
    for td in T_D:
        if td - 0.4 <= t < td + FLY + 0.5:
            u = kit.ramp(t, td - 0.4, td + FLY)
            look = (kit.lerp(-0.55, 0.55, u), -0.85)
    if T_D[-1] + FLY + 0.5 <= t < T_YOURS:
        look = (0.5, -0.85)
    elif T_YOURS <= t:
        look = (0.05, -1.0)
    tilt = (0.0, 0.0)
    z = YOU.z
    if t < T_D[0] - 0.4:                                    # hopeful bounce in the hook
        z += 0.05 * abs(math.sin(t * 5.0))
    if T_WEEK + 1.0 <= t < T_WEEK1 + 0.5:                   # tapping, swaying while waiting
        tilt = (0.0, 0.05 * math.sin((t - T_WEEK) * 2.6))
    kit.pose_person(you, tuple(YOU), look, False, t, 1.0, tilt=tilt)
    you["root"].location.z = z
    show = max(kit.ramp(t, T_YOURS - 0.3, T_YOURS + 0.3) * (1 - kit.ramp(t, T_LINE + 1.2, T_LINE + 1.8)),
               kit.ramp(t, T_YOU - 0.2, T_YOU + 0.3), 0.35)
    arms(you, 0.0, show)
    age = kit.ramp(t, T_WEEK + 1.0, T_WEEK1)
    you["parts"]["hair"].color = (kit.lerp(0.08, 0.70, age), kit.lerp(0.06, 0.70, age), kit.lerp(0.05, 0.72, age), 1)
    smile = kit.ramp(t, T_YOU, T_YOU + 0.4)
    m0, mL, mR = O["mouth"]
    m0.scale = (1.0 + 0.2 * smile, 1, 1)
    mL.location.z = mR.location.z = kit.lerp(0.765, 0.79, smile)
    mL.location.x, mR.location.x = -kit.lerp(0.06, 0.085, smile), kit.lerp(0.06, 0.085, smile)
    mL.scale = mR.scale = (smile, 1, smile)
    # the other player: waits too; at the end the confetti is theirs
    other = O["other"]
    win = t - T_ALG
    hop = abs(math.sin(win * 6.5)) * 0.28 * (1 - kit.ramp(t, T_ALG + 1.6, T_ALG + 2.6)) if win > 0 else 0.0
    kit.pose_person(other, (STRANGER.x, STRANGER.y, STRANGER.z + hop), (0.45, -0.9), False, t, 1.0)
    up = kit.ramp(t, T_ALG, T_ALG + 0.25)
    arms(other, max(0.35, up), up)
    for b, dx, dy, vz, rot, dl in O["conf"]:
        e = t - T_ALG - 0.1 - dl * 0.3
        if e <= 0 or t >= T_CARD + 1.0:
            b.scale = (0, 0, 0)
            continue
        zz = 1.6 + vz * e - 1.9 * e * e
        zz = max(zz, 0.04)
        b.location = (STRANGER.x + dx * min(1.0, e * 1.5), STRANGER.y + dy * min(1.0, e * 1.5), zz)
        b.rotation_euler = (rot + e * 4, rot * 0.7 + e * 3, rot)
        b.scale = (1, 1, 1)
    # the line of bundles
    for k, b in enumerate(O["bundles"]):
        s = kit.pop(t, bundle_time(k), 0.3) * (1 - kit.ramp(t, T_WEEK + 0.02 * (NB - k) ** 0.5, T_WEEK + 0.4 + 0.02 * (NB - k) ** 0.5))
        x, y, h = line_point(k * BUNDLE_DS)
        b.location = (x, y, LINE_Z + 0.25)
        b.rotation_euler = (0, 0, h + 0.06 * math.sin(k * 1.7))
        b.scale = (s, s, s)
    pts["line0"] = (line_point(0)[0], LINE_Y, LINE_Z + 0.4)
    # the weekly pile
    for k, p in enumerate(O["stack"]):
        s = kit.pop(t, stack_time(k), 0.25)
        p.location = (STACK.x + 0.02 * math.sin(k * 2.3), STACK.y + 0.015 * math.cos(k * 1.9), 0.035 + k * 0.052)
        p.rotation_euler.z = 0.12 * math.sin(k * 1.3)
        p.scale = (s, s, s)
    pts["stack"] = (STACK.x, STACK.y, 0.05 + NS * 0.052 + 0.1)
    # camera: the stage; pull back along the line of tickets; close on VOCÊ for the years; back to the stage
    k_back = kit.ramp(t, T_LINE, T_LINE + 2.0) * (1 - kit.ramp(t, T_WEEK - 0.4, T_WEEK + 1.2))
    k_you = kit.ramp(t, T_WEEK - 0.4, T_WEEK + 1.2)
    k_end = kit.ramp(t, T_ANS - 0.6, T_ANS + 0.8)
    k_in = 1 - kit.ramp(t, 0.5, 3.0)
    tgt, lens, el, az = V((0.15, 0, 2.3)), 106.0, 26.0, -90.0
    tgt, lens = tgt.lerp(V((-0.55, 0, 2.55)), k_in), kit.lerp(lens, 140.0, k_in)
    tgt, lens, el, az = (tgt.lerp(V((4.0, -3.0, 0.3)), k_back), kit.lerp(lens, 30.0, k_back), kit.lerp(el, 19.0, k_back),
                         kit.lerp(az, -160.0, k_back))
    tgt, lens, el = tgt.lerp(V((0.3, -1.2, 1.85)), k_you), kit.lerp(lens, 128.0, k_you), kit.lerp(el, 17.0, k_you)
    tgt, lens, el = tgt.lerp(V((-1.05, -1.3, 2.0)), k_end), kit.lerp(lens, 132.0, k_end), kit.lerp(el, 14.0, k_end)
    focus = (tgt.x, kit.lerp(kit.lerp(kit.lerp(-1.0, -3.2, k_back), -1.45, k_you), -1.4, k_end), tgt.z)
    kit.aim(M, tgt, az=az, el=el, dist=kit.lerp(40.0, 16.0, k_back), lens=lens, focus=focus)
    pts["you"] = (YOU.x, YOU.y, 1.3 * 1.75 + 0.1)
    pts["ticket"] = (YOU.x + 0.35, YOU.y - 0.2, 1.3 * (0.30 + kit.lerp(0.47, 0.70, show)))
    pts["other"] = (STRANGER.x, STRANGER.y, 1.22 * 1.15 + 0.1 + hop)
    pts["drum"] = (C.x, C.y, C.z + R + 0.3)
    return {"pts": pts, "ang": round(ANG[i], 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

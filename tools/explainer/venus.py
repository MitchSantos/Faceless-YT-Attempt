"""CuboLab: "O dia em Vênus é maior que o ano?" (a clay orrery with two dials, then a little Venus horizon set).

Facts shown: Venus spins very slowly and backwards (the other way from the Earth): one turn on itself takes about
243 Earth days, one trip around the Sun about 225 Earth days, so its "day" (one turn) is longer than its year.
Because it spins backwards, the Sun rises in the west there. Its surface is about 465 °C, hotter than Mercury
(which is closer to the Sun).
The orrery is honest about direction and rate: Venus goes around the Sun counter-clockwise seen from above and
turns on itself clockwise (relative to the stars, the turn the "DIA" dial counts), Mercury goes around in about
88 days. Sizes and distances are not to scale.
    python tools/explainer/venus.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
bpy = kit.bpy
END = 45.5
N = int(END * FPS)
FONT = str(Path(__file__).resolve().parents[2] / "assets/fonts/Inter-Black.otf")

# ---- facts ----
D_SPIN, D_YEAR, D_MERC, HOT = 243.0, 225.0, 88.0, 465

# ---- timing (keep in step with venus_overlay.py) ----
T_R0, T_SLOW, T_YR, T_GO2, T_DAY = 0.6, 18.6, 22.0, 24.0, 27.0
T_CUT1, T_SUN0, T_SUN1, T_HOT0, T_HOT1 = 29.0, 29.4, 32.2, 32.2, 33.4
T_CUT2, T_CARD = 37.0, 40.5

# ---- layout: the orrery (x across, y away from the camera, z up) ----
OX, OY, OZ = 0.0, 1.6, 3.2                 # the Sun's centre
R_SUN, R_V, R_M = 0.75, 0.50, 0.21
A_V, A_M = 2.5, 1.45                        # arm lengths
TH_V0, TH_M0 = math.radians(-140), math.radians(-25)
DIAL_Z, DIAL_R, DIAL_TILT = 1.35, 0.62, math.radians(20)
DIAL_D, DIAL_A = (-1.95, -1.75), (1.95, -1.75)
YOU = (0.0, -2.05)
YOU_S = 1.3
# ---- the Venus horizon set, far to the right on the desk ----
HX = 24.0
YOU2 = (HX - 0.4, -0.45)
SIGN_E, SIGN_W = (HX - 1.38, 0.45), (HX + 1.38, 0.45)
THERMO = (HX + 0.55, -0.8)
SUN_Y = 1.75


def _speed_table():
    """Earth days gone, sampled at 240 Hz: a smooth run to 225 days, a stop, then on to 243."""
    dt, ts, ds = 1 / 240, [], []
    va = [kit.ramp(t, T_R0, T_R0 + 1.4) * (1 - kit.ramp(t, T_SLOW, T_YR)) for t in
          (k * dt for k in range(int(END * 240) + 2))]
    vb = [kit.ramp(t, T_GO2, T_GO2 + 0.8) * (1 - kit.ramp(t, T_DAY - 1.6, T_DAY)) for t in
          (k * dt for k in range(int(END * 240) + 2))]
    sa, sb = sum(va) * dt, sum(vb) * dt
    d = 0.0
    for k in range(len(va)):
        ts.append(k * dt)
        ds.append(d)
        d += (va[k] * D_YEAR / sa + vb[k] * (D_SPIN - D_YEAR) / sb) * dt
    return ds


DAYS = _speed_table()


def days(t):
    x = max(t, 0.0) * 240
    k = min(int(x), len(DAYS) - 2)
    d = kit.lerp(DAYS[k], DAYS[k + 1], x - k)
    if t >= T_YR and t < T_GO2:
        return D_YEAR
    if t >= T_DAY:
        return D_SPIN
    return min(d, D_YEAR) if t < T_YR else min(max(d, D_YEAR), D_SPIN)


# ---- camera: (centre x, centre z, frame height, focus y) ----
O_HOOK = (0.0, 1.95, 9.6, -1.7)
O_WIDE = (0.0, 2.2, 11.2, -0.6)
O_DIAL = (0.0, 1.75, 9.6, -1.4)
O_CARD = (0.0, 0.25, 12.4, -0.6)
H_SHOT = (HX + 0.0, 1.2, 7.2, -0.3)
H_PUSH = (HX + 0.0, 1.1, 6.7, -0.5)
DIST = 40.0


def cam_at(t):
    if T_CUT1 <= t < T_CUT2:                                   # the horizon set
        k = kit.ramp(t, T_HOT0 - 0.4, T_HOT0 + 1.6)
        a = [kit.lerp(p, q, k) for p, q in zip(H_SHOT, H_PUSH)]
        a[2] = math.exp(kit.lerp(math.log(H_SHOT[2]), math.log(H_PUSH[2]), k))
        return a, 12.0
    if t >= T_CUT2:
        k = kit.ramp(t, T_CARD - 1.0, T_CARD + 0.6)
        a = [kit.lerp(p, q, k) for p, q in zip(O_WIDE, O_CARD)]
        return a, 18.0
    # the orrery: hook (close) -> wide -> on the dials -> (cut)
    k1 = kit.ramp(t, 1.4, 4.2)
    k2 = kit.ramp(t, T_SLOW + 0.6, T_YR + 0.4)
    a = list(O_HOOK)
    for tgt, k in ((O_WIDE, k1), (O_DIAL, k2)):
        fh = math.exp(kit.lerp(math.log(a[2]), math.log(tgt[2]), k))
        a = [kit.lerp(p, q, k) for p, q in zip(a, tgt)]
        a[2] = fh
    return a, 18.0


# ---- helpers ----
_font = {}


def label3d(body, loc, size, m, parent=None):
    if "f" not in _font:
        _font["f"] = bpy.data.fonts.load(FONT)
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, 0.015, "CENTER", "CENTER"
    cu.font = _font["f"]
    cu.bevel_depth, cu.bevel_resolution = 0.004, 1
    o = bpy.data.objects.new("txt", cu)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    o.data.materials.append(m)
    if parent is not None:
        o.parent = parent
    return o


def banded_mat(name, c0, c1, scale=2.2, distort=1.6):
    """Clay with soft wobbly bands (Venus's clouds)."""
    m = mat(name, c1)
    nt = m.node_tree
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = distort
    wv.inputs["Detail"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*c0, 1)
    cr.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    mix = next(n for n in nt.nodes if n.type == "MIX")
    nt.links.new(cr.outputs["Color"], mix.inputs[6])
    return m


K_FAN = 72


def fan(name, m, parent, r, y):
    """A pie-slice fill on a dial face (triangle fan, vertices set every frame)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, y, 0)] + [(0, y, r)] * (K_FAN + 1), [], [(0, k, k + 1) for k in range(1, K_FAN + 1)])
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    o.parent = parent
    o["r"], o["y"] = r, y
    return o


def set_fan(o, f):
    if f < 0.002:
        o.scale = (0, 0, 0)
        return
    o.scale = (1, 1, 1)
    r, y = o["r"], o["y"]
    vs = o.data.vertices
    a1 = 2 * math.pi * min(f, 1.0)
    for k in range(K_FAN + 1):
        a = a1 * k / K_FAN
        vs[k + 1].co = (r * math.sin(a), y, r * math.cos(a))
    o.data.update()


def dial(M, name, xy, fill_m, word):
    x, y = xy
    g = kit.group(name, [], (x, y, DIAL_Z))
    rot = (math.pi / 2, 0, 0)
    parts = [kit.cyl(name + "Back", (0, 0.05, 0), DIAL_R + 0.09, 0.16, M["baseA"], 48, rot),
             kit.cyl(name + "Face", (0, -0.04, 0), DIAL_R, 0.06, M["white"], 48, rot)]
    for q in range(12):
        a = 2 * math.pi * q / 12
        t = box(name + "Tick", (math.sin(a) * (DIAL_R - 0.09), -0.085, math.cos(a) * (DIAL_R - 0.09)),
                (0.035, 0.02, 0.10 if q % 3 else 0.15), M["dark"], 0.008)
        t.rotation_euler.y = a
        parts.append(t)
    hand = box(name + "Hand", (0, 0, 0), (0.07, 0.03, DIAL_R - 0.06), M["dark"], 0.015)
    for v in hand.data.vertices:
        v.co.z += (DIAL_R - 0.06) / 2 - 0.04
    hand.location = (0, -0.115, 0)
    knob = kit.cyl(name + "Knob", (0, -0.12, 0), 0.075, 0.05, M["dark"], 20, rot)
    plate = box(name + "Plate", (0, -0.01, -DIAL_R - 0.30), (0.92, 0.12, 0.34), M["baseB"], 0.04)
    for o in parts + [hand, knob, plate]:
        o.parent = g
    label3d(word, (0, -0.075, -DIAL_R - 0.31), 0.25, M["dark"], g)
    fl = fan(name + "Fill", fill_m, g, DIAL_R - 0.035, -0.075)
    g.rotation_euler.x = -DIAL_TILT
    box(name + "Post", (x, y + 0.12, DIAL_Z / 2 - 0.1), (0.16, 0.16, DIAL_Z - 0.2), M["shelf"], 0.04)
    kit.cyl(name + "Foot", (x, y + 0.12, 0.06), 0.3, 0.08, M["baseA"], 24)
    return dict(g=g, hand=hand, fill=fl)


def astronaut(M, r):
    """White helmet cap, ear pieces and a backpack on a kit person."""
    w = M["white"]
    root = r["root"]
    extra = [box("helm", (0, 0.02, 1.12), (0.50, 0.47, 0.12), w, 0.05),
             box("pack", (0, 0.17, 0.50), (0.30, 0.12, 0.34), w, 0.04),
             box("collar", (0, 0, 0.685), (0.40, 0.26, 0.05), w, 0.02)]
    for sx in (-1, 1):
        extra.append(kit.cyl("ear", (sx * 0.235, 0, 0.88), 0.085, 0.06, w, 16, (0, math.pi / 2, 0)))
    for o in extra:
        o.parent = root
    r["parts"]["hair"].scale = (0.96, 0.96, 0.5)


def build():
    rng = random.Random(44)
    sc, M = kit.start("B")
    box("backwall", (0, 7.5, 12), (110, 0.4, 40), mat("backwall", (0.22, 0.30, 0.36)), 0.0)
    # ---- the orrery's base
    bx, by, bw, bd = 0.0, 0.55, 9.0, 6.8
    box("base", (bx, by, -0.36), (bw + 0.3, bd + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (bx, by, -0.07), (bw + 0.12, bd + 0.12, 0.12), M["baseB"], 0.04)
    box("top", (bx, by, 0.0), (bw, bd, 0.06), mat("topNight", (0.13, 0.17, 0.30)), 0.02)
    for rad, mm in ((A_V, M["trim"]), (A_M, M["trim"])):           # orbit lines on the base
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.035, major_segments=128, minor_segments=8,
                                         location=(OX, OY, 0.035))
        o = bpy.context.object
        o.scale.z = 0.5
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(mm)
    gold = mat("gold", (0.90, 0.60, 0.16))
    sx0, sy0 = OX + A_V * math.cos(TH_V0), OY + A_V * math.sin(TH_V0)   # start line of the year
    kit.cyl("startPole", (sx0, sy0, 0.38), 0.03, 0.7, M["trim"], 10)
    box("startFlag", (sx0 + 0.15, sy0, 0.62), (0.28, 0.03, 0.2), gold, 0.02)
    # the Sun on its column
    shell = mat("sunShell", (0.95, 0.42, 0.06), emit=(1.0, 0.38, 0.04), strength=0.35)
    kit.cyl("foot", (OX, OY, 0.12), 0.75, 0.18, M["baseA"], 40)
    kit.cyl("column", (OX, OY, (OZ - R_SUN) / 2 + 0.1), 0.14, OZ - R_SUN, M["trim"], 20)
    kit.ball("sun", (OX, OY, OZ), R_SUN, shell, 48)
    for q in range(12):
        a = 2 * math.pi * (q + 0.5) / 12
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.17, radius2=0.04, depth=0.30,
                                        location=(OX + (R_SUN + 0.13) * math.cos(a), OY + 0.25,
                                                  OZ + (R_SUN + 0.13) * math.sin(a)), rotation=(0, math.pi / 2 - a, 0))
        o = bpy.context.object
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(shell)
    # the arms (they turn around the column)
    arms = {}
    for name, rad, z, h in (("v", A_V, 2.22, OZ - R_V + 0.02 - 2.22), ("m", A_M, 1.95, OZ - R_M + 0.02 - 1.95)):
        parts = [kit.cyl(name + "Collar", (0, 0, 0), 0.24, 0.12, M["baseB"], 24),
                 box(name + "Rod", (rad / 2, 0, 0), (rad, 0.07, 0.07), M["baseB"], 0.025),
                 box(name + "Up", (rad, 0, h / 2), (0.07, 0.07, h), M["baseB"], 0.025)]
        arms[name] = kit.group(name + "Arm", parts, (OX, OY, z))
    venus = kit.ball("venus", (0, 0, 0), R_V, banded_mat("venusClay", (0.86, 0.70, 0.40), (0.95, 0.84, 0.56), 1.4, 3.0), 48)
    flag = [kit.cyl("vStem", (0, -R_V - 0.13, 0), 0.025, 0.30, M["trim"], 8, (math.pi / 2, 0, 0)),
            box("vFlag", (0.11, -R_V - 0.25, 0.11), (0.2, 0.03, 0.16), M["accent_glow"], 0.015),
            kit.ball("vPin", (0, -R_V - 0.01, 0), 0.07, M["accent"], 12)]
    for o in flag:
        o.parent = venus
    merc = kit.ball("mercury", (0, 0, 0), R_M, mat("mercClay", (0.56, 0.53, 0.50)), 32)
    # the two dials
    dD = dial(M, "dialD", DIAL_D, M["accent"], "DIA")
    dA = dial(M, "dialA", DIAL_A, gold, "ANO")
    # the subject
    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S
    astronaut(M, you)

    # ---- the Venus horizon set
    ground = mat("vGround", (0.70, 0.44, 0.22))
    box("hBase", (HX, 0.0, -0.36), (6.2, 4.1, 0.5), M["baseA"], 0.08)
    box("hRim", (HX, 0.0, -0.07), (6.02, 3.92, 0.12), M["baseB"], 0.04)
    box("hTop", (HX, 0.0, 0.0), (5.9, 3.8, 0.06), ground, 0.02)
    box("hSky", (HX, 2.15, 3.4), (6.2, 0.22, 7.0), mat("vSky", (0.78, 0.44, 0.20)), 0.08)
    hill = mat("vHill", (0.58, 0.34, 0.17))
    for x, sxy, sz in ((-1.9, (1.5, 0.30), 0.75), (0.2, (1.7, 0.28), 0.5), (2.1, (1.3, 0.32), 0.95)):
        o = kit.ball("hill", (HX + x, 1.0, 0.0), 1.0, hill, 32)
        o.scale = (sxy[0], sxy[1], sz)
    rock = mat("vRock", (0.42, 0.26, 0.15))
    for k in range(7):
        x, y = rng.uniform(-2.6, 2.6), rng.uniform(-1.6, 0.6)
        if abs(x - (YOU2[0] - HX)) < 0.6 and abs(y - YOU2[1]) < 0.6:
            continue
        o = box("rock", (HX + x, y, 0.08), (rng.uniform(0.18, 0.36), rng.uniform(0.16, 0.3), rng.uniform(0.1, 0.22)),
                rock, 0.05, rot=rng.uniform(0, 3))
    hs = [kit.ball("hSun", (0, 0, 0), 0.36, shell, 40)]                 # the same clay Sun, seen from Venus
    for q in range(10):
        a = 2 * math.pi * (q + 0.5) / 10
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.09, radius2=0.025, depth=0.16,
                                        location=(0.43 * math.cos(a), 0.12, 0.43 * math.sin(a)), rotation=(0, math.pi / 2 - a, 0))
        o = bpy.context.object
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.append(shell)
        hs.append(o)
    hsun = kit.group("hSunG", hs)
    for (sx, sy), word in ((SIGN_E, "LESTE"), (SIGN_W, "OESTE")):
        box("signPost", (sx, sy + 0.05, 0.42), (0.12, 0.12, 0.84), M["shelf"], 0.03)
        box("signPlate", (sx, sy, 0.86), (1.08, 0.12, 0.38), M["trim"], 0.05)
        label3d(word, (sx, sy - 0.065, 0.86), 0.23, M["dark"])
    tx, ty = THERMO
    th = [box("thBoard", (0, 0.02, 1.0), (0.40, 0.10, 1.85), M["white"], 0.05),
          box("thSlot", (0, -0.035, 1.05), (0.13, 0.02, 1.55), M["dark"], 0.02),
          kit.ball("thBulb", (0, -0.06, 0.24), 0.16, M["red"], 24),
          box("thFoot", (0, 0.02, 0.05), (0.6, 0.4, 0.1), M["baseB"], 0.03)]
    for q in range(7):
        th.append(box("thTick", (0.13, -0.04, 0.45 + 0.22 * q), (0.07, 0.02, 0.025), M["dark"], 0.008))
    thfill = box("thFill", (0, 0, 0), (0.10, 0.04, 1.0), M["red"], 0.02)
    for v in thfill.data.vertices:
        v.co.z += 0.5
    thfill.location = (0, -0.05, 0.28)
    thermo = kit.group("thermo", th + [thfill], (tx, ty, 0.0))
    you2 = kit.person(M, rng, you=True)
    you2["size"] = YOU_S
    astronaut(M, you2)

    # ---- light
    key = M["_key"]
    key.location = (-9, -13, 17)
    key.data.energy, key.data.size = 3000, 8.0
    key.rotation_euler = (V((0, 0, 1.8)) - key.location).to_track_quat("-Z", "Y").to_euler()
    lights = {}
    for name, en, col, loc, tgt, size in (("fill", 600, (0.9, 0.9, 1.0), (5.0, -12, 3.0), (0, 0, 1.6), 5.0),
                                          ("hKey", 2400, (1.0, 0.84, 0.66), (HX - 8, -12, 14), (HX, 0, 0.8), 7.0),
                                          ("hFill", 350, (1.0, 0.9, 0.8), (HX + 5, -11, 2.5), (HX, 0, 1.0), 5.0)):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, col, size
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
        lights[name] = o
    return sc, dict(M=M, arms=arms, venus=venus, merc=merc, dD=dD, dA=dA, you=you, you2=you2, hsun=hsun,
                    thfill=thfill, thermo=thermo, lights=lights)


def angles(t):
    d = days(t)
    th_v = TH_V0 + 2 * math.pi * d / D_YEAR
    th_m = TH_M0 + 2 * math.pi * d / D_MERC
    spin = -2 * math.pi * d / D_SPIN                      # backwards: clockwise seen from above
    return d, th_v, th_m, spin


def sun_path(t):
    """The little sun on the horizon set: up from behind the west hill."""
    k = kit.ramp(t, T_SUN0, T_SUN1)
    return V((HX + kit.lerp(1.4, 1.2, k), SUN_Y, kit.lerp(-0.2, 2.15, k)))


def temp(t):
    return HOT * kit.ramp(t, T_HOT0, T_HOT1)


def _hops(t, keys):
    h = 0.0
    for t0, hh in keys:
        if t0 <= t <= t0 + 0.5:
            h += hh * math.sin(math.pi * (t - t0) / 0.5)
    return h


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    d, th_v, th_m, spin = angles(t)
    fy, fd = min(d / D_YEAR, 1.0), min(d / D_SPIN, 1.0)

    # orrery
    O["arms"]["v"].rotation_euler.z = th_v
    O["arms"]["m"].rotation_euler.z = th_m
    O["venus"].location = (OX + A_V * math.cos(th_v), OY + A_V * math.sin(th_v), OZ)
    O["venus"].rotation_euler.z = spin
    O["merc"].location = (OX + A_M * math.cos(th_m), OY + A_M * math.sin(th_m), OZ)
    O["merc"].rotation_euler.z = th_m * 0.3
    for key, f, t_done in (("dD", fd, T_DAY), ("dA", fy, T_YR)):
        dl = O[key]
        set_fan(dl["fill"], f)
        dl["hand"].rotation_euler.y = 2 * math.pi * f
        bump = 0.0
        if t_done <= t < t_done + 0.5:
            bump = 0.12 * math.sin(math.pi * (t - t_done) / 0.5)
        dl["g"].scale = (1 + bump,) * 3

    # the subject at the orrery
    hop = _hops(t, ((T_YR, 0.16), (T_DAY, 0.2), (T_DAY + 0.55, 0.16), (T_CUT2 + 0.6, 0.12)))
    vx, vy = O["venus"].location.x - YOU[0], O["venus"].location.y - YOU[1]
    head = V((0.35 * vx / (abs(vx) + 1.5), -1.0, 0))       # follows Venus a little
    k_a = kit.ramp(t, T_SLOW, T_SLOW + 0.4) * (1 - kit.ramp(t, T_YR + 0.6, T_YR + 1.0))
    k_d = kit.ramp(t, T_YR + 0.6, T_YR + 1.0) * (1 - kit.ramp(t, T_DAY + 0.8, T_DAY + 1.2))
    head = head.lerp(V((0.6, -1.0, 0)), k_a).lerp(V((-0.6, -1.0, 0)), k_d)   # the year dial, then the day dial
    arms_up = t < 1.3 or T_DAY <= t < T_DAY + 1.4 or t >= T_CUT2 + 0.4
    kit.pose_person(O["you"], (YOU[0], YOU[1], 0.03 + hop), (head.x, head.y), False, t, 1.0, arms_up=arms_up,
                    tilt=(-0.12 * (1 - kit.ramp(t, 1.0, 1.6)), 0.0))
    O["you"]["parts"]["arrow"].scale = (0.75,) * 3

    # the horizon set
    sp = sun_path(t)
    O["hsun"].location = sp
    th = temp(t)
    O["thfill"].scale = (1, 1, max(1.45 * th / HOT, 0.04))
    k = kit.pop(t, T_HOT0 - 0.45, 0.4)
    O["thermo"].scale = (k, k, k)
    hot = t >= T_HOT0 + 0.8
    hop2 = _hops(t, ((T_HOT0 + 1.0, 0.14), (T_HOT0 + 1.55, 0.14), (T_HOT0 + 2.1, 0.14), (T_HOT0 + 2.65, 0.14),
                     (T_HOT0 + 3.2, 0.12)))
    to_sun = kit.ramp(t, T_SUN0 + 0.8, T_SUN0 + 1.4) * (1 - kit.ramp(t, T_HOT0 - 0.2, T_HOT0 + 0.3))
    to_th = kit.ramp(t, T_HOT0 - 0.2, T_HOT0 + 0.3)
    hd = V((0.0, -1.0, 0)).lerp(V((0.9, -0.6, 0)), to_sun).lerp(V((0.8, -1.0, 0)), to_th)
    kit.pose_person(O["you2"], (YOU2[0], YOU2[1], 0.03 + hop2), (hd.x, hd.y), False, t, 1.0, squint=hot,
                    arms_up=T_SUN0 + 1.5 < t < T_SUN0 + 2.6 or hot, tilt=(-0.15 * to_sun, 0.0))
    O["you2"]["parts"]["arrow"].scale = (0.75,) * 3

    # camera
    (cx, cz, fh, fyc), el = cam_at(t)
    lens = 36.0 * DIST / fh
    kit.aim(M, (cx, 0.0, cz), az=-90, el=el, dist=DIST, lens=lens, focus=(cx, fyc, cz))
    M["_cam"].data.dof.aperture_fstop = max(0.4, 0.4 * (lens / 100.0) ** 2)

    vl = O["venus"].location
    ml = O["merc"].location
    dz = DIAL_Z + DIAL_R + 0.25
    return {"pts": {"you": (YOU[0], YOU[1], 0.03 + hop + 1.75 * YOU_S), "you2": (YOU2[0], YOU2[1], 0.03 + hop2 + 1.75 * YOU_S),
                    "venus": (vl.x, vl.y, vl.z + R_V + 0.15), "merc": (ml.x, ml.y, ml.z + R_M + 0.1),
                    "sun": (OX, OY, OZ + R_SUN + 0.35), "dialD": (DIAL_D[0], DIAL_D[1], dz),
                    "dialA": (DIAL_A[0], DIAL_A[1], dz), "hsun": (sp.x, sp.y, sp.z + 0.5),
                    "thermo": (THERMO[0], THERMO[1], 0.25 + 1.45 * th / HOT + 0.35),
                    "west": (SIGN_W[0], SIGN_W[1], 1.6), "east": (SIGN_E[0], SIGN_E[1], 1.6)},
            "days": round(d, 3), "fy": round(fy, 4), "fd": round(fd, 4), "temp": round(th, 2), "fh": round(fh, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

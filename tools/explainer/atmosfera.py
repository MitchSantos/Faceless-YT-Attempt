"""CuboLab: "Quão fino é o ar que cobre a Terra?" (a clay Earth next to an apple, then a stretched slice of sky).

Facts shown: the Earth is about 12.742 km across; space is usually said to begin at 100 km; about 3/4 of all the air
is in the first ~11 km; if the Earth were an apple 8 cm wide, those 11 km would be about 0,07 mm (11 / 12.742 x 80 mm),
less than a tenth of a millimetre: thinner than the apple's peel.
Two sets on one desk:
  A (x = 0): the clay Earth on a stand with a pale-blue rim of air (drawn far too thick at first), and an apple
     with a curl of peel. Hook: VOCÊ in a little rocket on top of the Earth. Later the rim shrinks to the true
     scale (a hairline) and the Earth shrinks to the apple's size.
  B (x = HX): a slice of the Earth's curved surface with a stretched column of sky. The air is a field of clay
     balls whose density follows the air (3/4 of them under 11 km, the rest thinning out up to 100 km). VOCÊ's
     rocket rises from the ground to 100 km past clouds, Everest and a plane.
    python tools/explainer/atmosfera.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
END = 46.0
N = int(END * FPS)

# ---- timing (keep in step with atmosfera_overlay.py) ----
T_PUSH0, T_PUSH1 = 3.6, 5.5         # hook: push in on the rocket on top of the Earth
T_CUT1 = 5.6                        # cut to the sky column
T_LAUNCH = 6.2
T_TOP = 23.6                        # reaches 100 km
T_PULL0, T_PULL1 = 24.4, 26.6       # pull back to the whole column
T_CUT2 = 28.0                       # cut back to the Earth and the apple
T_RIM0, T_RIM1 = 28.5, 30.0         # the rim of air shrinks to the true scale
T_SH0, T_SH1 = 31.4, 34.4           # the Earth shrinks to the apple's size (camera closes in at the same time)
T_CARD = 41.0

# ---- facts ----
D_EARTH = 12742.0                   # km
TROPO = 11.0                        # km: about 3/4 of the air is below this
SPACE = 100.0                       # km
HS = TROPO / math.log(4.0)          # scale height that puts 3/4 of the air under 11 km


def below(h):
    """Share of all the air below altitude h (km), in the model."""
    return 1 - math.exp(-h / HS)


# ---- set A layout ----
EX0, EX1 = -1.15, 0.0               # the Earth's x before / after it shrinks
R0, R1 = 1.6, 0.8                   # its radius before / after (R1 = the apple's)
STAND = 0.35
AX, AR = 1.75, 0.8                  # the apple
YOU2 = (0.88, -1.32)                # VOCÊ on the desk (second half)
RIM_FAT = 0.40                      # the rim of air as drawn at first (far too thick)
EL_A = 8.0

# ---- set B layout ----
HX = 40.0
ZG = 0.6                            # ground level at the middle of the slice
RC = 12.0                           # radius of the curved ground
RX = 0.8                            # the rocket's x (relative to HX)
RY = -0.25
KNOTS = [(0, 0.0), (2, 1.4), (8.849, 3.9), (TROPO, 4.8), (30, 6.8), (SPACE, 10.0), (200, 13.0)]
# (time, stretched units above the ground) for the rocket
KEYS = [(0.0, 0.0), (T_LAUNCH, 0.0), (8.0, 1.0), (9.6, 1.6), (11.2, 3.75), (12.6, 3.98), (14.0, 4.72),
        (16.8, 4.92), (19.0, 6.3), (21.4, 8.3), (T_TOP - 0.2, 10.0), (END + 2, 10.0)]
S_ROCK = 1.15


def s_of(d):
    for (d0, a), (d1, b) in zip(KNOTS, KNOTS[1:]):
        if d <= d1:
            return a + (b - a) * (d - d0) / (d1 - d0)
    return KNOTS[-1][1]


def d_of(s):
    for (d0, a), (d1, b) in zip(KNOTS, KNOTS[1:]):
        if s <= b:
            return d0 + (d1 - d0) * (s - a) / (b - a)
    return KNOTS[-1][0]


def ground_z(x):
    """Height of the curved ground at x (relative to HX)."""
    return ZG - RC + math.sqrt(max(RC * RC - x * x, 0.0))


def _raw(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            if t0 == T_LAUNCH:
                k = k * k                                  # lift-off: speeds up from rest
            return a + (b - a) * k
    return KEYS[-1][1]


def _path():
    out = []
    for i in range(N):
        w = [_raw(j / FPS) for j in range(i - 7, i + 8)]
        out.append(sum(w) / len(w))
    return out


SI = _path()


# ---- the air in set B ----
def _air():
    rng = random.Random(4911)
    n, out = 240, []
    top = 1 - math.exp(-SPACE / HS)
    for j in range(n):
        u = (j + rng.random()) / n
        h = -HS * math.log(1 - u * top)
        out.append((rng.uniform(-6.2, 6.2), rng.uniform(0.5, 1.35), h, rng.uniform(0, 6.28), rng.uniform(0, 6.28)))
    return out


AIR = _air()
N_LOW = sum(1 for p in AIR if p[2] < TROPO)


# ---- helpers ----
def earth_mat():
    """Clay ocean with soft clay continents (noise, cut hard)."""
    m = mat("earth", (0.16, 0.38, 0.62))
    nt = m.node_tree
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.3
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.45
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].color = (0.16, 0.38, 0.62, 1)
    cr.color_ramp.elements[1].position = 0.56
    cr.color_ramp.elements[1].color = (0.40, 0.52, 0.28, 1)
    e = cr.color_ramp.elements.new(0.66)
    e.color = (0.62, 0.52, 0.34, 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    mix = next(n for n in nt.nodes if n.type == "MIX")
    nt.links.new(cr.outputs["Color"], mix.inputs[6])
    return m


K_RING = 128


def ring(name, m):
    """A flat ring (annulus) in the local XZ plane, facing -Y; radii set every frame with set_ring."""
    vs = [(0, 0, 0)] * (2 * K_RING)
    fs = [(k, (k + 1) % K_RING, K_RING + (k + 1) % K_RING, K_RING + k) for k in range(K_RING)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def set_ring(o, r0, r1):
    vs = o.data.vertices
    for k in range(K_RING):
        a = 2 * math.pi * k / K_RING
        c, s = math.cos(a), math.sin(a)
        vs[k].co = (r0 * c, 0, r0 * s)
        vs[K_RING + k].co = (r1 * c, 0, r1 * s)
    o.data.update()


def _cloud(M, w):
    ps = [box("cloud", (0, 0, 0), (w, 0.30, 0.28), M["white"], 0.13),
          box("cloud", (-0.17 * w, 0.01, 0.16), (w * 0.46, 0.26, 0.26), M["white"], 0.12),
          box("cloud", (0.15 * w, -0.01, 0.12), (w * 0.40, 0.24, 0.22), M["white"], 0.10)]
    return kit.group("cloud", ps)


def _plane(M):
    pw = M["white"]
    pp = [box("plBody", (0, 0, 0), (1.25, 0.27, 0.27), pw, 0.11),
          box("plNose", (-0.66, 0, -0.02), (0.20, 0.22, 0.21), pw, 0.09),
          box("plWing", (0.05, -0.02, -0.05), (0.36, 1.25, 0.06), M["trim"], 0.025),
          box("plTail", (0.56, 0, 0.21), (0.22, 0.05, 0.32), M["shirt"][3], 0.03),
          box("plStab", (0.56, 0, 0.04), (0.20, 0.56, 0.05), M["trim"], 0.02),
          box("plStripe", (-0.02, -0.137, 0.0), (1.0, 0.02, 0.05), M["shirt"][3], 0.006),
          box("plEngine", (0.0, -0.36, -0.13), (0.24, 0.12, 0.12), M["dark"], 0.04)]
    for j in range(6):
        pp.append(box("plWin", (-0.42 + 0.14 * j, -0.138, 0.06), (0.06, 0.02, 0.05), M["eye"], 0.006))
    pp[3].rotation_euler.y = -0.35
    return kit.group("plane", pp)


def _rocket(M, rng):
    """An open-top clay rocket, base at z = 0, with VOCÊ standing inside (head and shoulders out of the top)."""
    cream, red = M["white"], mat("rocketRed", (0.74, 0.22, 0.16))
    ps = [kit.cyl("rkBody", (0, 0, 0.56), 0.34, 1.0, cream, 32),
          kit.cyl("rkBand", (0, 0, 0.80), 0.352, 0.13, red, 32),
          kit.cyl("rkRim", (0, 0, 1.07), 0.37, 0.09, M["trim"], 32),
          kit.cyl("rkNozzle", (0, 0, 0.0), 0.21, 0.16, M["dark"], 24),
          kit.cyl("rkPort", (0, -0.335, 0.47), 0.085, 0.04, M["dark"], 16, rot=(math.pi / 2, 0, 0))]
    for k in range(3):
        a = -math.pi / 2 + 2 * math.pi * k / 3 + math.pi / 3
        f = box("rkFin", (0.40 * math.cos(a), 0.40 * math.sin(a), 0.24), (0.30, 0.07, 0.44), red, 0.03, rot=a)
        ps.append(f)
    root = kit.group("rocket", ps)
    you = kit.person(M, rng, you=True)
    you["size"] = 1.0
    you["root"].parent = root
    return root, you


def build():
    rng = random.Random(12742)
    sc, M = kit.start("B")
    # ---------------- set A: the Earth and the apple ----------------
    kit.slab(M, 7.4, 4.2, top=M["floor"][0])
    box("backwall", (0, 4.4, 14), (130, 0.4, 48), mat("backwall", (0.60, 0.43, 0.31)), 0.0)
    stand = kit.group("stand", [kit.cyl("standCup", (0, 0, 0.03 + (STAND - 0.06) / 2), 0.55, STAND - 0.06, M["baseA"], 40),
                                kit.cyl("standRim", (0, 0, STAND - 0.04), 0.47, 0.08, M["trim"], 40)])
    earth = kit.ball("earth", (0, 0, 0), 1.0, earth_mat(), 64)
    airglow = mat("airglow", (0.32, 0.62, 0.95), emit=(0.30, 0.62, 1.0), strength=0.9, clay=0)
    rim = ring("rim", airglow)
    rim.rotation_euler = (math.radians(-EL_A), 0, 0)
    # the apple: a slightly squashed red ball, a stem, a leaf, and a curl of its peel on the desk
    ared, flesh = mat("apple", (0.66, 0.13, 0.10)), mat("flesh", (0.94, 0.86, 0.62))
    az = 0.03 + AR * 0.9
    apple = kit.ball("apple", (AX, 0, az), AR, ared, 64)
    apple.scale = (1.0, 1.0, 0.9)
    box("stem", (AX + 0.02, 0, az + AR * 0.9 + 0.10), (0.06, 0.06, 0.26), M["shelf"], 0.02).rotation_euler.y = 0.2
    lf = box("leaf", (AX + 0.20, 0, az + AR * 0.9 + 0.17), (0.30, 0.13, 0.03), M["leaf"], 0.012)
    lf.rotation_euler = (0, -0.5, 0.3)
    peel = []
    for k in range(16):
        a = 2.4 + k * 0.42
        r = 0.42 - 0.012 * k
        cx, cy = AX + 0.40 + r * math.cos(a), -1.30 + r * math.sin(a) * 0.8
        for name, dr, m in (("peelOut", 0.0, ared), ("peelIn", -0.026, flesh)):
            o = box(name, (cx + dr * math.cos(a), cy + dr * math.sin(a), 0.03 + 0.10 + 0.012 * math.sin(k)),
                    (0.17, 0.028, 0.20), m, 0.012, rot=a + math.pi / 2)
            peel.append(o)
    # ---------------- set B: the slice of sky ----------------
    grass = mat("grass", (0.42, 0.52, 0.30))
    hill = kit.cyl("hill", (HX, -0.25, ZG - RC), RC, 3.9, grass, 160, rot=(math.pi / 2, 0, 0))
    sea = mat("sea", (0.18, 0.42, 0.62))
    for x0, w in ((-4.6, 2.2), (3.2, 2.0)):
        for j in range(6):
            x = x0 + w * (j + 0.5) / 6
            box("sea", (HX + x, -1.2, ground_z(x) + 0.005), (w / 6 + 0.03, 1.6, 0.05), sea, 0.02).rotation_euler.y = math.asin(x / RC)
    box("pad", (HX + RX, RY, ground_z(RX) + 0.04), (1.1, 1.1, 0.10), M["trim"], 0.03)
    for x, y in ((-3.3, -1.5), (-2.9, -1.1), (2.0, -1.4), (2.5, -1.0), (-0.3, -1.6)):
        gz = ground_z(x)
        kit.group("tree", [box("trunk", (0, 0, 0.09), (0.07, 0.07, 0.18), M["shelf"], 0.02),
                           box("crown", (0, 0, 0.30), (0.26, 0.26, 0.28), M["leaf"], 0.09)], (HX + x, y, gz - 0.01))
    # sky panel: bands from pale blue to almost black, in the stretched scale
    cols = [(0.56, 0.77, 0.88), (0.42, 0.67, 0.86), (0.30, 0.55, 0.82), (0.18, 0.37, 0.68), (0.10, 0.22, 0.46),
            (0.055, 0.11, 0.27), (0.030, 0.055, 0.15), (0.016, 0.022, 0.055)]
    bounds = [0, 2, 8.849, TROPO, 20, 30, 55, SPACE]
    zb = [ZG + s_of(b) for b in bounds] + [24.0]
    zb[0] = -0.6
    for k, col in enumerate(cols):
        z0, z1 = zb[k], zb[k + 1] if k < len(cols) - 1 else 24.0
        box("sky", (HX, 1.75 - 0.02 * k, (z0 + z1) / 2), (15.0, 0.3, z1 - z0 + 0.02), mat(f"sky{k}", col), 0.03)
    star = mat("star", (1.0, 0.95, 0.82), emit=(1.0, 0.93, 0.75), strength=0.5)
    for k in range(70):
        z = rng.uniform(ZG + s_of(32), 21.0)
        r = rng.uniform(0.045, 0.085)
        o = box("star", (HX + rng.uniform(-6.8, 6.8), 1.58, z), (r, 0.03, r), star, 0.01)
        o.rotation_euler.y = math.pi / 4
    for name, h, m in (("line11", TROPO, M["white"]), ("line100", SPACE, M["trim"])):
        for k in range(15):
            box(name, (HX - 6.3 + 0.9 * k, 1.52, ZG + s_of(h)), (0.55, 0.05, 0.08), m, 0.015)
    # Everest: a stepped clay mountain (stretched with the scale)
    mA, mB = mat("mountA", (0.44, 0.36, 0.29)), mat("mountB", (0.36, 0.30, 0.25))
    HE, nt = s_of(8.849), 11
    th = HE / nt
    for k in range(nt):
        u = k / (nt - 1)
        w = 0.22 + 2.1 * (1 - u) ** 1.3
        col = M["white"] if k >= nt - 3 else (mA if k % 2 == 0 else mB)
        box("everest", (HX - 1.35 + 0.05 * math.sin(k * 2.1), 0.05 + 0.012 * k, ZG - 0.05 + th * (k + 0.5)),
            (w, 0.6 - 0.025 * k, th + 0.05), col, 0.09)
    clouds = [(_cloud(M, w), x, y, s) for x, y, s, w in
              ((-2.5, 0.1, 0.75, 1.1), (2.4, 0.05, 1.05, 1.0), (-0.35, 0.15, 1.6, 0.8), (3.6, 0.2, 2.1, 0.9),
               (-4.4, 0.1, 1.9, 1.0), (1.9, 0.25, 2.7, 0.7))]
    plane = _plane(M)
    cream = mat("airball", (0.92, 0.88, 0.80))
    balls = [kit.ball("air", (HX + p[0], p[1], ZG + s_of(p[2])), 0.075, cream, 12) for p in AIR]
    # ---------------- the subject ----------------
    rocket, you1 = _rocket(M, rng)
    puffs = [kit.ball("puff", (0, 0, 0), 0.13, M["white"], 16) for _ in range(9)]
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.17, radius2=0.0, depth=0.5, location=(0, 0, -0.30),
                                    rotation=(math.pi, 0, 0))
    flame = bpy.context.object
    flame.data.materials.append(M["glow"])
    flame.parent = rocket
    you2 = kit.person(M, rng, you=True)
    you2["size"] = 1.15
    # ---------------- light ----------------
    key = M["_key"]
    key.location = (-7, -9, 11)
    key.data.energy, key.data.size = 1500, 6.0
    key.rotation_euler = (V((0, 0, 1.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    for name, en, loc, tgt in (("fillA", 350, (6, -10, 4.0), (0, 0, 1.5)),
                               ("keyB", 3200, (HX - 10, -17, 16), (HX, 0, 6.0)),
                               ("fillB", 1000, (HX + 7, -16, 5.0), (HX, 0, 5.0))):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = en, (1.0, 0.9, 0.8), 8.0 if "B" in name else 5.0
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (V(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, flame=flame, stand=stand, earth=earth, rim=rim, rocket=rocket, you1=you1, you2=you2, puffs=puffs,
                    clouds=clouds, plane=plane, balls=balls)


# ---- state of set A ----
def earth_state(t):
    """(x, radius, rim thickness) of the Earth on the desk."""
    k = kit.ramp(t, T_SH0, T_SH1)
    r = kit.lerp(R0, R1, k)
    x = kit.lerp(EX0, EX1, k)
    true = r * TROPO / (D_EARTH / 2)
    thin = max(true, 0.012 * r / R0 + 0.004)
    if t < T_CUT2:
        th = RIM_FAT
    else:
        kr = kit.ramp(t, T_RIM0, T_RIM1)
        th = math.exp(kit.lerp(math.log(RIM_FAT), math.log(thin), kr))
    return x, r, th, k


def shrink_k(t):
    return kit.ramp(t, T_SH0, T_SH1)


# ---- cameras: (x, z, frame height, focus point) ----
def cam_a(t):
    hook = (EX0 + 0.35, 3.25, 8.6)
    push = (EX0, STAND + 2 * R0 + 0.95, 5.2)
    wide = (-0.1, 2.3, 9.6)
    close = (0.88, 1.15, 6.2)
    if t < T_CUT1:
        k = kit.ramp(t, T_PUSH0, T_PUSH1)
        a, b = hook, push
    else:
        k = kit.ramp(t, T_SH0 + 0.2, T_SH1 + 0.2)
        a, b = wide, close
    hf = math.exp(kit.lerp(math.log(a[2]), math.log(b[2]), k))
    return kit.lerp(a[0], b[0], k), kit.lerp(a[1], b[1], k), hf


def cam_b(t, zr):
    x, z, hf = HX + 0.2, zr + 1.25, 7.4
    k = kit.ramp(t, T_PULL0, T_PULL1)
    return kit.lerp(x, HX + 0.0, k), kit.lerp(z, 6.7, k), math.exp(kit.lerp(math.log(hf), math.log(21.4), k)), k


def hide(o):
    o.scale = (0, 0, 0)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    setB = T_CUT1 <= t < T_CUT2
    ex, er, th, ksh = earth_state(t)
    ez = STAND + er
    O["stand"].location = (ex, 0, 0)
    O["earth"].location = (ex, 0, ez)
    O["earth"].scale = (er, er, er)
    O["earth"].rotation_euler = (0.35, 0.0, 0.9 + 0.12 * t)
    rim = O["rim"]
    set_ring(rim, er * 1.004, er * 1.004 + th)
    rim.location = (ex, 0.30 * er / R0, ez)
    rocket, you1 = O["rocket"], O["you1"]
    pts = {}
    s_now, alt = 0.0, 0.0
    wide = 0.0
    if not setB and t < T_CUT1:                  # the hook: the rocket on top of the Earth
        rs = 0.92
        rocket.location = (ex, -0.12, ez + er - 0.02)
        rocket.scale = (rs, rs, rs)
        rocket.rotation_euler = (0, 0, 0.0)
        rumble = 0.012 * math.sin(t * 37.0)
        rocket.location.x += rumble
        kit.pose_person(you1, (0, 0, 0.62), (0.0, -1.0), False, t, 1.0,
                        arms_up=math.sin(t * 2.2) > 0.55, squint=False)
        base = V(rocket.location)
        pts["you"] = (base.x + 0.95, base.y, base.z + rs * (0.62 + 0.95))
        pts["rocket"] = (base.x + 0.45, base.y, base.z + 0.6)
        cx, cz, hf = cam_a(t)
        focus = (ex, -0.2, ez + er + 0.9)
        el = EL_A
        puff_at, puff_s = base, rs * 0.75
    elif setB:
        s_now = SI[i]
        alt = d_of(s_now)
        gz = ground_z(RX)
        zr = gz + 0.09 + s_now
        lift = kit.ramp(t, T_LAUNCH - 0.3, T_LAUNCH + 0.4)
        rumble = 0.015 * math.sin(t * 41.0) * (1 - kit.ramp(t, T_TOP - 0.6, T_TOP + 0.4))
        rocket.location = (HX + RX + rumble, RY, zr)
        rocket.scale = (S_ROCK, S_ROCK, S_ROCK)
        rocket.rotation_euler = (0, 0.03 * math.sin(t * 1.7) * lift, 0)
        cheer = (T_TOP + 0.2 < t < T_TOP + 2.0 or 12.0 < t < 13.0) and math.sin(t * 9.0) > -0.3
        kit.pose_person(you1, (0, 0, 0.62), (-0.25, -1.0), False, t, 1.0, arms_up=cheer,
                        squint=T_LAUNCH - 0.2 < t < T_LAUNCH + 1.2)
        cx, cz, hf, wide = cam_b(t, zr)
        focus = (HX + RX, RY, zr + 1.2)
        el = 5.0
        puff_at, puff_s = V(rocket.location), S_ROCK * (0.5 + 0.5 * lift)
        pts["you"] = (HX + RX, RY, zr + S_ROCK * (0.62 + 1.95))
        pts["rocket"] = (HX + RX, RY, zr + 0.6 * S_ROCK)
    else:                                        # back on the desk
        hide(rocket)
        puff_at, puff_s = None, 0.0
        cx, cz, hf = cam_a(t)
        focus = (kit.lerp(EX0 + 1.2, YOU2[0] - 0.3, ksh), -0.9, 1.0)
        el = EL_A
    # puffs under the rocket, the flame while it climbs
    flying = kit.ramp(t, T_LAUNCH - 0.1, T_LAUNCH + 0.5) * (1 - kit.ramp(t, T_TOP - 0.5, T_TOP + 0.3)) if setB else 0.0
    fl = flying * (1.0 + 0.12 * math.sin(t * 47.0))
    O["flame"].scale = (fl, fl, fl * (1.0 + 0.2 * math.sin(t * 31.0)))
    for j, b in enumerate(O["puffs"]):
        if puff_at is None:
            hide(b)
            continue
        n = len(O["puffs"])
        ph = (t * 1.1 + j / n) % 1.0
        fly = flying if setB else 0.0
        r = min(ph / 0.12, 1.0) * (1 - ph) * (1.0 + 0.25 * (j % 3)) * puff_s * (1.0 + 1.2 * fly)
        spread = (0.25 + 0.6 * ph) * (1 - 0.6 * fly)
        b.location = (puff_at.x + spread * math.cos(j * 2.1) * puff_s, puff_at.y - 0.05 + 0.25 * math.sin(j * 1.3) * puff_s,
                      puff_at.z - (0.15 + 0.55 * ph + 2.4 * ph * fly) * puff_s * (1.0 if setB else 0.35))
        b.scale = (r, r, r)
    # VOCÊ on the desk (second half only)
    you2 = O["you2"]
    if t >= T_CUT2:
        look = kit.ramp(t, T_RIM0 - 0.2, T_RIM0 + 0.5) * (1 - kit.ramp(t, 38.6, 39.2))
        hd = (kit.lerp(0.0, -0.85, look), kit.lerp(-1.0, -0.5, look))
        cheer = 39.2 < t < 40.6 and math.sin(t * 8.0) > -0.2
        kit.pose_person(you2, (YOU2[0], YOU2[1], 0.03), hd, False, t, 1.0,
                        squint=T_RIM1 - 0.4 < t < T_SH0 or 36.8 < t < 38.6, arms_up=cheer)
        k2 = you2["size"]
        pts["you"] = (YOU2[0], YOU2[1], 0.03 + 1.95 * k2)
    else:
        hide(you2["root"])
    # set B props
    for c, x, y, s in O["clouds"]:
        c.location = (HX + x + 0.12 * math.sin(t * 0.4 + x), y, ZG + s + 0.03 * math.sin(t * 0.9 + x))
    pl = O["plane"]
    plx = HX - 1.15 + 0.35 * math.sin(t * 0.25)
    plz = ZG + s_of(TROPO) + 0.03 * math.sin(t * 2.0)
    pl.location = (plx, 0.15, plz)
    pl.rotation_euler = (0.04 * math.sin(t * 1.3), 0.0, 0.0)
    pl.scale = (0.8, 0.8, 0.8)
    for b, p in zip(O["balls"], AIR):
        b.location = (HX + p[0] + 0.08 * math.sin(t * 0.55 + p[3]), p[1], ZG + s_of(p[2]) + 0.06 * math.sin(t * 0.7 + p[4]))
    kit.aim(M, (cx, 0.0, cz), az=-90, el=el, dist=44.0, lens=36.0 * 44.0 / hf, focus=focus)
    M["_cam"].data.dof.aperture_fstop = 1.2 if setB else 0.9
    pts.update({"rimtag": (ex - (er + th / 2) * 0.72, 0.0, ez + (er + th / 2) * 0.70), "eL": (ex - er, 0.0, ez), "eR": (ex + er, 0.0, ez), "earth": (ex, -er, ez), "earthtop": (ex, 0.0, ez + er + th + 0.02),
                "apple": (AX, -AR, 0.03 + AR * 1.7), "peel": (AX + 0.40, -1.30, 0.32),
                "everest": (HX - 1.35, 0.0, ZG + s_of(8.849) + 0.1), "plane": (plx, 0.15, plz + 0.3),
                "cloud": (HX - 2.5, 0.1, ZG + 0.75 + 0.3),
                "r11": (HX + 4.6, 1.5, ZG + s_of(TROPO)), "r100": (HX + 4.6, 1.5, ZG + s_of(SPACE)),
                "rim": (ex + (er + th) * 0.70, 0.0, ez + (er + th) * 0.71)})
    return {"pts": pts, "alt": round(alt, 3), "below": round(below(alt), 4) if setB else 0.0,
            "shrink": round(ksh, 4), "wide": round(wide, 4), "hf": round(hf, 3), "th": round(th, 4)}


if __name__ == "__main__":
    print(f"[atmosfera] air balls {len(AIR)}, under 11 km {N_LOW}, N={N}")
    kit.run(build, pose, N)

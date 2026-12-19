"""CuboLab: "Quantas Terras cabem no Sol?" (a hollow clay Sun, cut open, filled with clay Earths on the desk).

Facts shown: the Sun is about 1.39 million km wide, about 109 times the Earth (12,742 km), so by volume about
1.3 million Earths fit inside it. Jupiter, the biggest planet, holds about 1,300 Earths, and about 1,000 Jupiters
fit in the Sun. The Sun has about 99.86% of the mass of the Solar System, and it is a medium-sized star.
Everything round is to scale with the Sun (the Earth really is the speck in the first shot): an Earth is 1/109
of the Sun's width, a "1,000 Earths" ball is 10 Earths wide and Jupiter is 11.2 Earths wide. The subject and the
furniture are not to scale. The Sun is a cutaway: we see one slice of the balls, the counter follows the volume
of a sphere filled up to the level on screen.
    python tools/explainer/sol.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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
V = kit.Vector
bpy = kit.bpy

# ---- facts ----
N_WIDE, N_FIT, KM_EARTH = 109, 1300000, 12742

# ---- layout (x across the screen, z up, the camera looks along +y) ----
SX, CZ, R = 0.9, 4.9, 3.2                 # the Sun's centre and radius
RI = R - 0.25                             # inside radius of the shell
RF = RI - 0.02                            # the fill
R_E = R / N_WIDE                          # an Earth, to scale
R_K = 10 * R_E                            # a ball that holds 1,000 Earths
R_J = 11.2 * R_E                          # Jupiter
Y_B = -0.10                               # the slice of balls we see
PLAT = CZ - 0.06                          # top of the platform (and of the ruler)
YOU_X, YOU_Y, YOU_S = -3.85, -0.5, 1.35
JUP = (-2.92, -0.45)
SLOPE = math.radians(28)
B = V((SX - 1.9, Y_B, CZ + 1.9))          # where a ball leaves the chute (centre of a big ball)
DIR = V((math.cos(SLOPE), 0, -math.sin(SLOPE)))
NRM = V((math.sin(SLOPE), 0, math.cos(SLOPE)))
CH_L = 3.3
A = B - DIR * CH_L                        # inside the hopper
ROW_Y = -0.23
ROW_X0 = SX - R

# ---- timing (keep in step with sol_overlay.py) ----
T_TOSS, T_ROW0, T_ROW1 = 2.3, 3.0, 7.8
T_RUL0, T_RUL1 = 9.2, 10.5
T_ONE0, T_BIG, T_GO, T_LVL, T_JUP, T_FULL, T_CARD = 11.3, 15.5, 16.5, 17.0, 19.2, 34.5, 40.5
N_ONE, ONE_ROLL, ONE_FALL = 24, 0.8, 0.75
ROLL, GAP = 0.85, 0.16
S_PAUSE = 0.30                            # where the first big ball waits on the chute


def level(t):
    """Fill level, relative to the Sun's centre (-RF empty, +RF full)."""
    x = min(max((t - T_LVL) / (T_FULL - T_LVL), 0.0), 1.0)
    return -RF + 2 * RF * x


def filled(t):
    """Fraction of a sphere's volume below the level."""
    x = (level(t) + RF) / (2 * RF)
    return x * x * (3 - 2 * x)


def _area(lv):
    """Fraction of the slice (a disc) below the level."""
    th = math.acos(min(max(-lv / RF, -1.0), 1.0))
    return (th - math.sin(th) * math.cos(th)) / math.pi


def _pack(rng, off):
    """A slice of balls: a hexagonal packing, slightly shaken."""
    d, lim, out = 2 * R_K * 1.012, RI - R_K - 0.01, []
    rows = int(lim / (d * 0.866)) + 2
    for j in range(-rows, rows + 1):
        z = j * d * 0.866 + off[1]
        for i in range(-12, 13):
            x = i * d + (d / 2 if j % 2 else 0.0) + off[0]
            x2, z2 = x + rng.uniform(-0.012, 0.012), z + rng.uniform(-0.012, 0.012)
            if math.hypot(x2, z2) <= lim:
                out.append((x2, z2))
    return out


def _plan():
    rng = random.Random(11)
    front = sorted(_pack(rng, (0.0, -0.045)), key=lambda p: p[1] + 0.02 * p[0])
    back = _pack(rng, (R_K, 0.12))
    ts = [T_LVL + k / 240.0 for k in range(int((T_FULL - T_LVL) * 240) + 1)]
    area = [_area(level(t)) for t in ts]          # ball j lands when the slice is filled up to its share
    balls, k, last = [], 0, T_GO
    for j, (x, z) in enumerate(front):
        while k < len(area) - 1 and area[k] < (j + 0.5) / len(front):
            k += 1
        fall = 0.34 + 0.22 * math.sqrt(max(B.z - CZ - z, 0.0))
        dep = T_GO if j == 0 else max(ts[k] - fall - ROLL, last + GAP)
        last = dep
        r = random.Random(j * 7919 + 5)
        balls.append(dict(x=SX + x, z=CZ + z, dep=dep, fall=fall, land=dep + (0.7 if j == 0 else ROLL) + fall,
                          rot=(r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28)),
                          bump=0.5 * kit.ramp(CZ + z, B.z - 1.1, B.z - 0.2)))
    rr = random.Random(23)
    ones = []
    for q in range(N_ONE):
        x = rr.uniform(-0.42, 0.42)
        ones.append(dict(dep=T_ONE0 + 3.2 * (q / (N_ONE - 1)) ** 0.7, x=SX + x,
                         z=CZ - math.sqrt(RI * RI - x * x) + R_E + 0.015 * rr.random()))
    return balls, back, ones


BALLS, BACK, ONES = _plan()

# ---- camera: two framings (centre x, centre z, frame height) ----
CLOSE, WIDE = (-1.95, CZ + 1.6, 9.3), (-0.55, CZ, 19.2)
DIST, EL = 40.0, 5.0


def cam_at(t):
    k = (1 - kit.ramp(t, 3.4, 7.4)) + kit.ramp(t, 10.3, 12.2) * (1 - kit.ramp(t, 22.6, 25.0))
    x, z, fh = (kit.lerp(w, c, k) for w, c in zip(WIDE, CLOSE))
    fh = math.exp(kit.lerp(math.log(WIDE[2]), math.log(CLOSE[2]), k))
    z -= 1.6 * kit.ramp(t, 39.4, 41.2)                 # the model moves up, out of the way of the recap card
    return x, z, fh


# ---- helpers ----
def hemi(name, rad, m, nt=20, ns=72):
    """The back half (y >= 0) of a sphere."""
    v, f = [(0.0, rad, 0.0)], []
    for i in range(1, nt + 1):
        th = i / nt * math.pi / 2
        for j in range(ns):
            ph = 2 * math.pi * j / ns
            v.append((rad * math.sin(th) * math.cos(ph), rad * math.cos(th), rad * math.sin(th) * math.sin(ph)))
    for j in range(ns):
        f.append((0, 1 + j, 1 + (j + 1) % ns))
    for i in range(nt - 1):
        a, b = 1 + i * ns, 1 + (i + 1) * ns
        for j in range(ns):
            f.append((a + j, b + j, b + (j + 1) % ns, a + (j + 1) % ns))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def sphere_mesh(name, seg, m):
    o = kit.ball(name, (0, 0, 0), 1.0, m, seg)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def inst(name, me, s=0.0):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.scale = (s, s, s)
    return o


def tilted(o):
    o.rotation_euler.y = SLOPE
    return o


K_ARC = 40


def fill_mesh(m):
    """Front face and top face of the fill; the vertices are set every frame by set_fill."""
    me = bpy.data.meshes.new("fill")
    me.from_pydata([(0, 0, 0)] * (2 * K_ARC), [], [tuple(range(K_ARC)), tuple(range(K_ARC, 2 * K_ARC))])
    me.update()
    o = bpy.data.objects.new("fill", me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def set_fill(o, zl, y0=0.16):
    zl = min(zl, RF - 0.001)
    if zl <= -RF + 0.02:
        o.scale = (0, 0, 0)
        return
    o.scale = (1, 1, 1)
    al = math.acos(-zl / RF)
    rho = math.sqrt(max(RF * RF - zl * zl, 1e-6))
    vs = o.data.vertices
    for k in range(K_ARC):
        a = -al + 2 * al * k / (K_ARC - 1)
        vs[k].co = (SX + RF * math.sin(a), y0, CZ - RF * math.cos(a))
        ph = math.pi * k / (K_ARC - 1)
        vs[K_ARC + k].co = (SX + rho * math.cos(ph), y0 + max(rho * math.sin(ph) - y0, 0.0), CZ + zl)
    o.data.update()


def earth_mat(name, glow=0.05):
    """Blue clay with green patches."""
    m = mat(name, (0.06, 0.26, 0.60), emit=(0.06, 0.26, 0.60), strength=glow)
    nt = m.node_tree
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 1.5
    n2.inputs["Detail"].default_value = 2.5
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.50, (0.06, 0.26, 0.60, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.56, (0.20, 0.50, 0.20, 1)
    nt.links.new(n2.outputs["Fac"], cr.inputs["Fac"])
    mix = next(n for n in nt.nodes if n.type == "MIX")
    nt.links.new(cr.outputs["Color"], mix.inputs[6])
    nt.links.new(cr.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    return m


def core_mat():
    """The inside of the Sun: orange clay at the rim, hotter and brighter towards the back of the bowl."""
    m = mat("sunCore", (1.0, 0.45, 0.08), emit=(1.0, 0.40, 0.05), strength=0.5)
    nt = m.node_tree
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    dv = nt.nodes.new("ShaderNodeMath")
    dv.operation = "DIVIDE"
    nt.links.new(sp.outputs["Y"], dv.inputs[0])
    dv.inputs[1].default_value = RI
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.15, (0.80, 0.20, 0.03, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 1.0, (1.0, 0.62, 0.12, 1)
    nt.links.new(dv.outputs[0], cr.inputs["Fac"])
    mix = next(n for n in nt.nodes if n.type == "MIX")
    nt.links.new(cr.outputs["Color"], mix.inputs[6])
    nt.links.new(cr.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    return m


def jupiter_mat():
    """Tan clay with wobbly bands."""
    m = mat("jupiter", (0.80, 0.62, 0.44))
    nt = m.node_tree
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 1.7
    wv.inputs["Distortion"].default_value = 1.2
    wv.inputs["Detail"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.55, 0.32, 0.20, 1)
    cr.color_ramp.elements[1].color = (0.92, 0.80, 0.62, 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    mix = next(n for n in nt.nodes if n.type == "MIX")
    nt.links.new(cr.outputs["Color"], mix.inputs[6])
    return m


def build():
    rng = random.Random(9)
    sc, M = kit.start("B")
    # the model's base and the far wall
    bx, by, bw, bd = -0.5, 1.05, 11.6, 5.9
    box("base", (bx, by, -0.36), (bw + 0.3, bd + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (bx, by, -0.07), (bw + 0.12, bd + 0.12, 0.12), M["baseB"], 0.04)
    box("top", (bx, by, 0.0), (bw, bd, 0.06), M["floor"][0], 0.02)
    box("backwall", (0, 6.2, 10), (70, 0.4, 30), mat("backwall", (0.25, 0.37, 0.38)), 0.0)

    # the Sun: a hollow clay ball cut in half, glowing inside
    shell = mat("sunShell", (0.92, 0.42, 0.08), emit=(1.0, 0.36, 0.04), strength=0.22)
    core = core_mat()
    for o in (hemi("sunOut", R, shell), hemi("sunIn", RI, core)):
        o.location = (SX, 0, CZ)
    bpy.ops.mesh.primitive_torus_add(major_radius=(R + RI) / 2, minor_radius=0.125, major_segments=128,
                                     minor_segments=14, location=(SX, 0, CZ), rotation=(math.pi / 2, 0, 0))
    lip = bpy.context.object
    lip.name = "sunLip"
    for p in lip.data.polygons:
        p.use_smooth = True
    lip.data.materials.append(shell)
    for q in range(14):                                   # clay rays
        a = 2 * math.pi * (q + 0.5) / 14
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.30, radius2=0.07, depth=0.56,
                                        location=(SX + (R + 0.34) * math.cos(a), 0.45, CZ + (R + 0.34) * math.sin(a)),
                                        rotation=(0, math.pi / 2 - a, 0))
        o = bpy.context.object
        o.name = "ray"
        for p in o.data.polygons:
            p.use_smooth = True
        o.modifiers.new("bevel", "BEVEL").width = 0.04
        o.data.materials.append(shell)
    for sx in (-1, 1):                                    # the cradle
        box("leg", (SX + sx * 2.0, 1.3, 1.2), (0.55, 1.1, 2.4), M["baseA"], 0.08)
        box("foot", (SX + sx * 2.0, 1.3, 0.14), (0.95, 1.7, 0.24), M["baseB"], 0.06)
    box("bar", (SX, 1.3, 0.75), (4.0, 0.4, 0.3), M["baseA"], 0.06)

    # the tower on the left: platform, ladder, hopper and chute
    px0, px1 = -5.3, -2.5
    box("plat", ((px0 + px1) / 2, -0.1, PLAT - 0.15), (px1 - px0, 2.2, 0.3), M["baseB"], 0.06)
    for x in (px0 + 0.3, px1 - 0.3):
        for y in (-0.9, 0.7):
            box("tleg", (x, y, (PLAT - 0.3) / 2), (0.34, 0.34, PLAT - 0.3), M["baseA"], 0.06)
        box("tbar", (x, -0.1, 2.3), (0.2, 1.6, 0.2), M["shelf"], 0.04)
    box("tbarF", ((px0 + px1) / 2, -0.9, 2.3), (px1 - px0 - 0.6, 0.2, 0.2), M["shelf"], 0.04)
    for x in (-4.85, -4.35):
        box("rail", (x, -1.27, (PLAT - 0.1) / 2), (0.09, 0.09, PLAT - 0.1), M["trim"], 0.03)
    for q in range(9):
        box("rung", (-4.6, -1.27, 0.45 + q * 0.5), (0.5, 0.08, 0.08), M["trim"], 0.03)
    hop = (A.x - 0.25, Y_B, A.z + 0.22)
    box("hopper", hop, (1.1, 0.95, 1.05), M["wall"], 0.09)
    box("hopperTop", (hop[0], hop[1], hop[2] + 0.56), (1.24, 1.08, 0.16), M["trim"], 0.05)
    box("hopperPost", (hop[0] - 0.2, 0.25, (PLAT + hop[2] - 0.5) / 2), (0.34, 0.34, hop[2] - 0.5 - PLAT), M["baseA"], 0.06)
    wheel = kit.group("wheel", [kit.cyl("wheelDisc", (0, 0, 0), 0.30, 0.09, M["trim"], 28, (math.pi / 2, 0, 0)),
                                box("wheelKnob", (0.19, -0.09, 0), (0.12, 0.14, 0.12), M["shelf"], 0.03),
                                box("wheelHub", (0, -0.06, 0), (0.10, 0.06, 0.10), M["shelf"], 0.02)],
                      (hop[0] - 0.05, hop[1] - 0.5, hop[2] - 0.05))
    mid = A.lerp(B, 0.5) + DIR * 0.12
    tilted(box("chute", mid - NRM * (R_K + 0.05), (CH_L + 0.5, 0.86, 0.10), M["shelf"], 0.03))
    back = mid - NRM * (R_K - 0.08)
    tilted(box("chuteBack", (back.x, Y_B + 0.40, back.z), (CH_L + 0.5, 0.07, 0.34), M["shelf"], 0.03))
    front = mid - NRM * (R_K - 0.02)
    tilted(box("chuteFront", (front.x, Y_B - 0.40, front.z), (CH_L + 0.5, 0.07, 0.16), M["shelf"], 0.03))
    cp = A.lerp(B, 0.58) - NRM * (R_K + 0.1)
    box("chutePost", (cp.x, 0.42, (PLAT + cp.z) / 2), (0.2, 0.2, cp.z - PLAT), M["baseA"], 0.05)

    # the ruler that carries the row of 109 Earths
    ruler = box("ruler", (0, 0, 0), (2 * R + 0.5, 0.26, 0.04), M["dark"], 0.015)

    earth, earth_hi = earth_mat("earth"), earth_mat("earthHi", 0.8)
    me_big, me_small = sphere_mesh("earthBig", 32, earth), sphere_mesh("earthSmall", 12, earth_hi)
    row = [inst("rowEarth", me_small) for _ in range(N_WIDE)]
    ones = [inst("oneEarth", me_small) for _ in ONES]
    held = inst("heldEarth", me_small)
    balls = [inst("ball", me_big) for _ in BALLS]
    backs = [inst("ballBack", me_big) for _ in BACK]
    for o, (x, z) in zip(backs, BACK):
        r = random.Random(int(x * 977 + z * 131) + 3)
        o.location = (SX + x, Y_B + 0.30, CZ + z)
        o.rotation_euler = (r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28))
    fill = fill_mesh(mat("fillClay", (0.06, 0.20, 0.36)))

    jup = kit.group("jupiter", [kit.ball("jupBall", (0, 0, 0.3 + R_J), R_J, jupiter_mat(), 40),
                                kit.cyl("jupStand", (0, 0, 0.15), 0.2, 0.3, M["shelf"], 24)],
                    (JUP[0], JUP[1], PLAT))
    jup.scale = (0, 0, 0)

    you = kit.person(M, rng, you=True)
    you["size"] = YOU_S

    key = M["_key"]
    key.location = (-9, -13, 17)
    key.data.energy, key.data.size = 3400, 8.0
    key.rotation_euler = (V((-0.5, 0, CZ)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 650, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (4.0, -12, 2.0)
    o.rotation_euler = (V((-1.0, 0, CZ - 1.0)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, row=row, ones=ones, held=held, balls=balls, backs=backs, fill=fill, jup=jup,
                    ruler=ruler, wheel=wheel)


def hand(t):
    """Where the Earth in the subject's raised hand is (before it is tossed onto the ruler)."""
    return V((YOU_X + 0.27 * YOU_S, YOU_Y - 0.02, PLAT + 0.03 + 0.96 * YOU_S + R_E + _bob(t)))


def _bob(t):
    return 0.035 * (0.5 + 0.5 * math.sin(t * 4.2)) * (1 - kit.ramp(t, 2.0, 2.4))


def _chute(s, r):
    """Centre of a ball of radius r that has rolled the fraction s of the chute."""
    return A + DIR * (CH_L * s) - NRM * (R_K - r)


def _ball(b, j, t):
    """Location, rotation and scale of big ball j at time t."""
    if j == 0:                                           # the first one stops to be introduced
        if t < T_BIG:
            return None
        if t < T_GO:
            s = S_PAUSE * kit.ramp(t, T_BIG, T_BIG + 0.55)
        else:
            s = S_PAUSE + (1 - S_PAUSE) * min((t - T_GO) / 0.7, 1.0) ** 2
        tf = T_GO + 0.7
    else:
        if t < b["dep"]:
            return None
        s = min((t - b["dep"]) / ROLL, 1.0)
        tf = b["dep"] + ROLL
    rest = V((b["x"], Y_B, b["z"]))
    if t < tf:
        loc = _chute(s, R_K)
    else:
        u = min((t - tf) / b["fall"], 1.0)
        loc = V((kit.lerp(B.x, rest.x, u), Y_B, B.z + (rest.z - B.z) * u * u + b["bump"] * 4 * u * (1 - u)))
    spin = max(b["land"] - t, 0.0) * (4.0 if j else 3.0)
    return loc, (b["rot"][0], b["rot"][1] + spin, b["rot"][2]), R_K


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    lv = level(t)

    # 1. the Earth in the hand, then the row of 109 across the Sun
    n_row = N_WIDE * kit.ramp(t, T_ROW0, T_ROW1)
    k_out = kit.ramp(t, T_RUL0, T_RUL1)
    slide = 10.5 * k_out * k_out
    gone = t >= T_RUL1
    O["ruler"].location = (SX - 0.2 + slide, ROW_Y, PLAT - 0.02)
    O["ruler"].scale = (0, 0, 0) if gone else (1, 1, 1)
    first = V((ROW_X0 + R_E, ROW_Y, PLAT + R_E))
    h = O["held"]
    if t < T_ROW0:
        k = kit.ramp(t, T_TOSS, T_ROW0)
        h.location = hand(t).lerp(first, k) + V((0, 0, 0.5 * math.sin(math.pi * k)))
        h.scale = (R_E,) * 3
    else:
        h.scale = (0, 0, 0)
    for q, o in enumerate(O["row"]):
        s = 0.0 if (gone or t < T_ROW0) else R_E * min(max((n_row - q) / 1.5 + (1.0 if q == 0 else 0.0), 0.0), 1.0)
        o.location = (ROW_X0 + R_E * (2 * q + 1) + slide, ROW_Y, PLAT + R_E)
        o.scale = (s, s, s)

    # 2. single Earths, one at a time
    n_one = 0
    for o, e in zip(O["ones"], ONES):
        u = t - e["dep"]
        if u < 0 or t > 19.5:
            o.scale = (0, 0, 0)
            continue
        if u < ONE_ROLL:
            loc = _chute(u / ONE_ROLL, R_E)
        else:
            n_one += 1
            w = min((u - ONE_ROLL) / ONE_FALL, 1.0)
            loc = V((kit.lerp(B.x, e["x"], w), Y_B, kit.lerp(B.z - R_K + R_E, e["z"], w * w)))
        o.location = loc
        o.scale = (R_E,) * 3

    # 3. the "1,000 Earths" balls, the back layer and the fill behind them
    landed = 0
    for j, (o, b) in enumerate(zip(O["balls"], BALLS)):
        p = _ball(b, j, t)
        if p is None:
            o.scale = (0, 0, 0)
            continue
        o.location, o.rotation_euler, o.scale = p[0], p[1], (p[2],) * 3
        landed += t >= b["land"]
    for o, (x, z) in zip(O["backs"], BACK):
        k = kit.ramp(lv - z, -0.1, 0.25)                 # comes up from under the surface
        s = R_K * (0.6 + 0.4 * k) if k > 0 else 0.0
        o.location.z = CZ + z - 0.3 * (1 - k)
        o.scale = (s, s, s)
    set_fill(O["fill"], lv - 0.3 * (1 - kit.ramp(t, T_FULL - 2.5, T_FULL)))
    turn = 0.0
    for t0, t1, w in ((T_ONE0 - 0.3, T_BIG, 4.0), (T_GO - 0.3, T_FULL - 0.5, 6.0)):      # the wheel on the hopper
        turn += w * max(min(t, t1) - t0, 0.0)
    O["wheel"].rotation_euler.y = turn

    k = kit.pop(t, T_JUP, 0.45)
    O["jup"].scale = (k, k, k)

    # the subject
    hop = 0.0
    for t0, hh in ((T_ROW1 + 0.1, 0.16), (T_BIG + 0.5, 0.14), (T_JUP + 0.1, 0.12), (T_FULL, 0.2), (T_FULL + 0.6, 0.2),
                   (T_FULL + 1.2, 0.2)):
        if t0 <= t <= t0 + 0.5:
            hop += hh * math.sin(math.pi * (t - t0) / 0.5)
    arms = t < T_TOSS + 0.25 or T_BIG + 0.5 < t < T_BIG + 1.3 or T_FULL < t < T_FULL + 2.2
    to_sun = kit.ramp(t, 2.6, 3.4)
    to_jup = kit.ramp(t, T_JUP, T_JUP + 0.4) * (1 - kit.ramp(t, 22.2, 22.9))
    ang = math.radians(-78 + 40 * to_sun + 22 * to_jup)
    up = kit.ramp(t, 11.0, 11.8) * (1 - kit.ramp(t, T_JUP - 0.3, T_JUP + 0.3)) + kit.ramp(t, 25.0, 27.0) * 0.6
    bored = 13.6 < t < T_BIG
    kit.pose_person(you, (YOU_X, YOU_Y, PLAT + 0.03 + hop + (_bob(t) if t < T_TOSS else 0.0)),
                    (math.cos(ang), math.sin(ang)), False, t, 1.0, squint=bored, arms_up=arms, tilt=(-0.16 * up, 0.0))
    ar = you["parts"]["arrow"]
    ar.scale = (0.8, 0.8, 0.8)
    ar.location.z = 1.56 + 0.04 * math.sin(t * 5.0)

    cx, cz, fh = cam_at(t)
    lens = 36.0 * DIST / fh
    kit.aim(M, (cx, 0.0, cz), az=-90, el=EL, dist=DIST, lens=lens, focus=(cx, Y_B, cz))
    M["_cam"].data.dof.aperture_fstop = max(0.4, 0.4 * (lens / 100.0) ** 2)

    b0 = _ball(BALLS[0], 0, t)
    return {"pts": {"you": (YOU_X, YOU_Y, PLAT + hop + 1.78 * YOU_S), "earth": tuple(h.location) if t < T_ROW0 else tuple(first),
                    "rowhead": (ROW_X0 + 2 * R_E * max(n_row, 1.0) + slide, ROW_Y, PLAT + 2 * R_E),
                    "rowmid": (SX + slide, ROW_Y, PLAT + 2 * R_E),
                    "big": tuple(b0[0] + V((0, 0, R_K))) if b0 else tuple(_chute(S_PAUSE, R_K)),
                    "one": tuple(_chute(min(max((t - T_ONE0) / ONE_ROLL, 0.0), 1.0), R_E)),
                    "jup": (JUP[0], JUP[1], PLAT + 0.3 + 2 * R_J), "exit": (B.x, Y_B, B.z - R_K + R_E), "sun": (SX, 0.0, CZ + R + 0.6),
                    "suncentre": (SX, Y_B, CZ), "level": (SX, Y_B, CZ + lv)},
            "row": round(n_row, 3), "ones": n_one, "frac": round(filled(t), 6), "landed": int(landed), "fh": round(fh, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

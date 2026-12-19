"""CuboLab: "Quanto ouro existe no mundo?" (all the gold ever mined, stacked into one clay cube on the desk).

Facts shown: about 216,000 tonnes of gold have been mined in all of history (World Gold Council estimate).
Gold is 19.3 times denser than water, so a cube of M tonnes has a side of (M / 19.3)^(1/3) metres:
1 t is a 37 cm cube, 1,000 t is 3.7 m, 72,000 t (about one third, everything up to 1950) is 15.5 m and
216,000 t is 22.4 m: the height of a 7-storey building. That is 11,200 m3, or 4 to 5 Olympic pools (2,500 m3).
A standard gold bar weighs about 12.4 kg (25 x 7 x 3.7 cm).
Everything is to scale (the subject is 1.70 m), except the flying pieces, which are drawn bigger in wide shots.
    python tools/explainer/ouro.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- facts ----
DENS = 19.3                              # tonnes per m3
M_ALL, M_1950, M_BAR = 216000.0, 72000.0, 0.01244
U = 1.25 / 1.70                          # units per metre: the subject is 1.25 units tall


def side_m(mass):
    return (mass / DENS) ** (1 / 3)


S_FULL = U * side_m(M_ALL)               # 16.45 units
P_SEAM = S_FULL / 12.0                   # the big cube reads as 12 x 12 x 12 blocks

# ---- timing (keep in step with ouro_overlay.py) ----
T_REW0, T_REW1 = 1.8, 3.7                # the "rewind" from the full cube to one bar
T_BLD = 23.3                             # the building pops in
T_FULL, T_IN0, T_IN1, T_CARD = 31.0, 38.4, 40.3, 40.5
# (time, tonnes): eased between keys, in log space
KEYS = [(0.0, M_ALL), (T_REW0, M_ALL), (T_REW1, M_BAR), (5.2, M_BAR), (8.0, 1.0), (9.8, 1.0), (14.0, 1000.0),
        (15.8, 1000.0), (22.4, M_1950), (25.0, M_1950), (T_FULL, M_ALL), (END + 2, M_ALL)]
GROW = [(5.2, 8.0), (9.8, 14.0), (15.8, 22.4), (25.0, T_FULL)]     # when pieces fly in

# ---- layout ----
FLOOR = 0.03
YOU = (-0.66, -0.35)
BAR = (0.115, 0.05)
BLD_X, BLD_Y, BLD_W, BLD_D, BLD_H = -4.6, 2.6, 4.6, 4.0, U * 22.0
CAP0 = 3.5                               # the close shots frame this much of the cube at most
AZ, EL, DIST = -100.0, 12.0, 60.0
NP = 30                                  # flying pieces


def _mass(t):
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return math.exp(kit.lerp(math.log(a), math.log(b), kit.ramp(t, t0, t1)))
    return KEYS[-1][1]


def _smin(a, b, k=6.0):
    return -math.log(math.exp(-k * a) + math.exp(-k * b)) / k


def _tracks():
    mass = [_mass(i / FPS) for i in range(N)]
    s = [U * side_m(m) for m in mass]
    cam = []
    for i in range(N):
        t = i / FPS
        w = [math.log(s[max(j, 0)]) for j in range(i - 23, i + 1)]       # the camera follows about 0.5 s late
        wide = kit.ramp(t, 20.6, 23.8) * (1 - kit.ramp(t, T_IN0, T_IN1))
        sc = math.exp(_smin(sum(w) / len(w), kit.lerp(math.log(CAP0), math.log(40.0), wide)))
        xl = -1.20 - 6.55 * kit.ramp(sc, 5.0, 10.5)                       # room for the building on the left
        xr = 0.25 + math.hypot(0.985 * sc, 0.12)
        fw = (xr - xl) * 1.06
        fh = fw / 0.5625
        cam.append(((xl + xr) / 2, 0.25 * fh, fh, xr))
    return mass, s, cam


MASS, S, CAM = _tracks()


def _at(arr, t):
    return arr[min(max(int(round(t * FPS)), 0), N - 1)]


def quad(name, m, bevel=0.05):
    """A box whose corners are set every frame (set_box), so its rounded edges keep their size."""
    v = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = kit.bpy.data.meshes.new(name)
    me.from_pydata(v, [], faces)
    me.update()
    o = kit.bpy.data.objects.new(name, me)
    kit.bpy.context.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = bevel, 4
    o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    me.materials.append(m)
    return o


def set_box(o, x0, x1, y0, y1, z0, z1):
    k = 0
    for x in (x0, x1):
        for y in (y0, y1):
            for z in (z0, z1):
                o.data.vertices[k].co = (x, y, z)
                k += 1
    o.data.update()


GOLD = (0.90, 0.50, 0.035)


def gold_mat(name, blocks=False):
    """Gold clay: still bumpy and hand-made, a little glossier than the rest. blocks=True adds world-space
    seams and a slight tint per block, so the growing cube reads as stacked blocks (and visibly gains rows)."""
    m = mat(name, GOLD, 0.38, emit=GOLD, strength=0.05)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = 0.45
    if not blocks:
        return m
    new, link = nt.nodes.new, nt.links.new

    def mth(op, a, b_=None):
        n = new("ShaderNodeMath")
        n.operation = op
        for k, v in enumerate((a, b_)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                link(v, n.inputs[k])
        return n.outputs[0]

    geo = new("ShaderNodeNewGeometry")
    noise = next(n for n in nt.nodes if n.type == "TEX_NOISE")
    link(geo.outputs["Position"], noise.inputs["Vector"])            # the clay does not slide as the cube grows
    sp, sn = new("ShaderNodeSeparateXYZ"), new("ShaderNodeSeparateXYZ")
    link(geo.outputs["Position"], sp.inputs[0])
    link(geo.outputs["True Normal"], sn.inputs[0])
    line = None
    for ax, off in (("X", 0.0), ("Y", 0.0), ("Z", FLOOR)):
        p = mth("SUBTRACT", sp.outputs[ax], off)
        d = mth("MULTIPLY", mth("ABSOLUTE", mth("SUBTRACT", mth("FRACT", mth("ADD", mth("DIVIDE", p, P_SEAM), 0.5)), 0.5)), P_SEAM)
        on = mth("MULTIPLY", mth("LESS_THAN", d, 0.03), mth("GREATER_THAN", p, 0.5 * P_SEAM))
        on = mth("MULTIPLY", on, mth("LESS_THAN", mth("ABSOLUTE", sn.outputs[ax]), 0.5))
        line = on if line is None else mth("MAXIMUM", line, on)
    # which block: sample a little inside the surface
    ins = new("ShaderNodeVectorMath")
    ins.operation = "SCALE"
    link(geo.outputs["True Normal"], ins.inputs[0])
    ins.inputs[3].default_value = -0.04
    inside = new("ShaderNodeVectorMath")
    link(geo.outputs["Position"], inside.inputs[0])
    link(ins.outputs[0], inside.inputs[1])
    cell = new("ShaderNodeVectorMath")
    cell.operation = "SCALE"
    link(inside.outputs[0], cell.inputs[0])
    cell.inputs[3].default_value = 1.0 / P_SEAM
    fl = new("ShaderNodeVectorMath")
    fl.operation = "FLOOR"
    link(cell.outputs[0], fl.inputs[0])
    wn = new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    link(fl.outputs[0], wn.inputs["Vector"])
    shade = mth("MULTIPLY", mth("ADD", mth("MULTIPLY", wn.outputs["Value"], 0.20), 0.88),
                mth("SUBTRACT", 1.0, mth("MULTIPLY", line, 0.38)))
    sc = new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs[0].default_value = GOLD
    link(shade, sc.inputs[3])
    mixc = next(n for n in nt.nodes if n.type == "MIX")
    link(sc.outputs[0], mixc.inputs[6])
    link(sc.outputs[0], b.inputs["Emission Color"])
    return m


def build():
    rng = random.Random(7)
    sc, M = kit.start("B")
    bpy = kit.bpy
    # the model's base: a big checker floor (the cube ends up 16 units wide)
    SX, SY, W, D, nx, ny = 5.0, 8.25, 30.0, 22.5, 20, 15
    box("base", (SX, SY, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (SX, SY, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    tw, td = W / nx, D / ny
    for i in range(nx):
        for j in range(ny):
            box("tile", (SX - W / 2 + tw * (i + 0.5), SY - D / 2 + td * (j + 0.5), 0.0), (tw - 0.035, td - 0.035, 0.06),
                M["floor"][(i + j) % 2], 0.02)
    box("backwall", (SX, 26.0, 26.0), (260, 0.4, 60), mat("backwall", (0.25, 0.37, 0.38)), 0.0)

    gold, goldb = gold_mat("gold"), gold_mat("goldBlocks", blocks=True)
    cube = quad("cube", goldb, 0.05)
    bar = box("bar", (BAR[0], BAR[1], FLOOR + 0.0136), (0.184, 0.0515, 0.0272), gold, 0.006)
    pieces = []
    for j in range(NP):
        k = j % 3
        if k == 0:
            o = box("pBar", (0, 0, 0), (1.0, 0.30, 0.16), gold, 0.035)
        elif k == 1:
            o = kit.cyl("pCoin", (0, 0, 0), 0.21, 0.06, gold, 24)
        else:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.055, major_segments=28, minor_segments=10)
            o = bpy.context.object
            o.name = "pRing"
            for p in o.data.polygons:
                p.use_smooth = True
            o.data.materials.append(gold)
        o.scale = (0, 0, 0)
        pieces.append(o)

    # a plain 7-storey building, 22 m tall
    win = mat("win", (0.15, 0.21, 0.29), 0.5)
    fh = BLD_H / 7.0
    b = [box("bld", (0, 0, BLD_H / 2), (BLD_W, BLD_D, BLD_H), M["white"], 0.10),
         box("bldRoof", (0, 0, BLD_H), (BLD_W + 0.3, BLD_D + 0.3, 0.26), M["wall"], 0.08),
         box("bldBase", (0, 0, 0.18), (BLD_W + 0.16, BLD_D + 0.16, 0.36), M["wall"], 0.06),
         box("bldDoor", (0, -BLD_D / 2 - 0.01, 0.62), (0.75, 0.08, 1.24), M["shelf"], 0.03)]
    for k in range(7):
        z = k * fh
        if k:
            b.append(box("bldBand", (0, -BLD_D / 2 - 0.005, z), (BLD_W + 0.06, 0.07, 0.13), M["wall"], 0.03))
            b.append(box("bldBandL", (-BLD_W / 2 - 0.005, 0, z), (0.07, BLD_D + 0.06, 0.13), M["wall"], 0.03))
        for c in (-1, 0, 1):
            if k == 0 and c == 0:
                continue
            b.append(box("bldWin", (c * 1.45, -BLD_D / 2 - 0.01, z + fh * 0.56), (0.82, 0.06, 1.05), win, 0.03))
    bld = kit.group("building", b, (BLD_X, BLD_Y, FLOOR))

    you = kit.person(M, rng, you=True)

    key = M["_key"]
    key.location = (-26, -36, 46)
    key.data.energy, key.data.size = 42000, 22.0
    key.rotation_euler = (V((4, 4, 4)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 4200, (1.0, 0.9, 0.8), 16.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (30, -40, 9)
    o.rotation_euler = (V((5, 0, 5)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, cube=cube, bar=bar, pieces=pieces, bld=bld)


def _piece(j, t):
    """Location, rotation and scale of flying piece j at time t (pure function of t)."""
    r0 = random.Random(j * 1009 + 3)
    P, ph = r0.uniform(1.15, 1.65), r0.random()
    if t < 4.5:                                   # the rewind: pieces fly back out of the cube
        x = -1.4 * t / P + ph
        c, u = math.floor(x), x - math.floor(x)
        t_land = t - (1 - u) * P / 1.4
        if t_land < T_REW0 + 0.05 or t + u * P / 1.4 > T_REW1 + 0.5:
            return None
    else:
        x = t / P + ph
        c, u = math.floor(x), x - math.floor(x)
        t_land = t + (1 - u) * P
        t0 = t - u * P
        if not any(a <= t0 and t_land <= b + 0.2 for a, b in GROW):
            return None
    r = random.Random(j * 7919 + int(c) * 104729 + 11)
    rx, ry, rz, sg, dx = r.uniform(0.12, 0.88), r.uniform(0.1, 0.6), r.uniform(0.12, 0.9), r.choice((-1, 1)), r.uniform(0.6, 1.0)
    s = _at(S, t_land)
    _, _, fh, xr = _at(CAM, t_land)
    fw = fh * 0.5625
    size = max(0.184, 0.034 * fh)
    if fh < 5.0:
        sg = 1                                    # in the close-up, never across the subject
    if s < 0.40 * fh and j % 2 == 0:              # lands on top while the top is in frame
        land = V((rx * min(s, xr), ry * s, FLOOR + s))
        start = land + V((sg * dx * 0.50 * fw, -0.10 * fh, 0.11 * fh))
    else:                                         # sticks to the front face
        land = V((rx * min(s, xr - 0.3), 0.0, FLOOR + size * 0.3 + rz * min(s, 0.42 * fh)))
        start = land + V((sg * dx * 0.55 * fw, -0.30 * fh, 0.08 * fh))
    e = u ** 1.6
    loc = start.lerp(land, e)
    loc.z += 0.05 * fh * math.sin(math.pi * u)
    k = size * kit.ramp(u, 0.0, 0.14) * (1 - kit.ramp(u, 0.88, 1.0))
    a = r.uniform(0, 6.28)
    rot = (a + 5.0 * u * sg, 0.6 * a + 3.4 * u, 1.7 * a + 2.0 * u)
    return loc, rot, k


def pose(sc, O, i):
    t = i / FPS
    M, you = O["M"], O["you"]
    mass, s = MASS[i], S[i]
    tx, tz, fh, xr = CAM[i]

    # the cube, and the first bar it swallows
    cube, bar = O["cube"], O["bar"]
    if s > 0.075:
        set_box(cube, 0.0, s, 0.0, s, FLOOR - 0.01, FLOOR + s)
        cube.modifiers["bevel"].width = min(max(0.035 * s, 0.008), 0.30)
        cube.scale = (1, 1, 1)
    else:
        cube.scale = (0, 0, 0)
    k = 1 - kit.ramp(s, 0.10, 0.19)
    bar.scale = (k, k, k)

    for j, o in enumerate(O["pieces"]):
        p = _piece(j, t)
        if p is None:
            o.scale = (0, 0, 0)
            continue
        o.location, o.rotation_euler, o.scale = p[0], p[1], (p[2],) * 3

    k = kit.pop(t, T_BLD, 0.5)
    O["bld"].scale = (k, k, k)

    # the subject: stares up at the wall, jumps at the rewind, looks down at the bar, then up and up
    up = (1 - kit.ramp(t, T_REW0, 3.0)) + kit.ramp(s, 0.9, 4.5) * kit.ramp(t, 5.0, 6.0)
    down = kit.ramp(t, 3.6, 4.1) * (1 - kit.ramp(t, 8.6, 9.6))
    hop = 0.0
    for t0, h in ((T_REW0 + 0.1, 0.22), (8.0, 0.16), (14.0, 0.16), (T_BLD + 0.15, 0.14), (T_FULL, 0.2), (T_FULL + 0.6, 0.2),
                  (T_FULL + 1.2, 0.2)):
        if t0 <= t <= t0 + 0.5:
            hop += h * math.sin(math.pi * (t - t0) / 0.5)
    arms = T_REW0 + 0.1 < t < 3.5 or 8.0 < t < 8.9 or T_FULL < t < T_FULL + 2.2
    ang = math.radians(-56 - 22 * kit.ramp(t, T_BLD, T_BLD + 0.4) * (1 - kit.ramp(t, T_BLD + 1.6, T_BLD + 2.2)))
    kit.pose_person(you, (YOU[0], YOU[1], FLOOR + hop), (math.cos(ang), math.sin(ang)), False, t, 1.0,
                    arms_up=arms, tilt=(-0.20 * up + 0.20 * down, 0.0))
    a = kit.ramp(fh, 3.9, 5.6) * max(1.0, fh / 11.0)      # no arrow in the close-up, a bigger one in the wide shots
    ar = you["parts"]["arrow"]
    ar.scale = (a, a, a)
    ar.location.z = 1.65 + 0.21 * (a - 1) + 0.05 * math.sin(t * 5.0)
    you_top = FLOOR + hop + 1.12 * ((1.65 + 0.21 * (a - 1) + 0.17 * a) if a > 0.3 else 1.16)

    lens = 36.0 * DIST / fh
    kit.aim(M, (tx, 0.0, tz), az=AZ, el=EL, dist=DIST, lens=lens, focus=(YOU[0], YOU[1], 0.7))
    M["_cam"].data.dof.aperture_fstop = max(0.4, 0.4 * (lens / 130.0) ** 2)

    sv = max(s, 0.05)
    return {"pts": {"you": (YOU[0], YOU[1], you_top), "bar": (BAR[0], BAR[1], FLOOR + 0.03),
                    "cube": (min(sv / 2, xr - 1.2) if sv > 2 else sv / 2, 0.0, FLOOR + sv),
                    "bld": (BLD_X, BLD_Y - BLD_D / 2, FLOOR + BLD_H + 0.2)},
            "mass": round(mass, 5), "side": round(side_m(mass), 4), "fh": round(fh, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

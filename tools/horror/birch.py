"""The birch woods of old Russia: the house on chicken legs, the fence of skulls, three riders, Baba Yaga and her room, and your own house.
Everything stands with heading 0 looking toward -Y, like all the figures here. The skull and her head come from sculpt.py."""
import json
import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import detail as D
import hag as H
import hollow as HO
import horse as HS
import hunan as HU
import village as V

ART = Path(__file__).resolve().parents[2] / "assets/horror"
HUT = (0.0, 9.0)                          # her house
RF = 6.3                                  # the fence round it
HOME = (120.0, 7.0)                       # your house, in another part of the woods
X = 300.0                                 # her room
RY = -9.0                                 # the riders' road
FAR = Matrix.Translation((0, -500, -50))
tr, rot = Matrix.Translation, Matrix.Rotation
C, S = math.cos, math.sin


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- air
AIR = []                                  # every colour the mist mixes into, so a shot can change them all
LAST = []                                 # the colour it has now


def air(m, k=0.050, most=1.0):
    """The material fades into the colour of the mist with distance."""
    HU.haze(m, (0.01, 0.02, 0.02), k, most)
    q = [n for n in m.node_tree.nodes if n.type == "EMISSION"][-1].inputs["Color"]
    if LAST:                                                    # built in the middle of a film: the mist is already there
        q.default_value = (*LAST[-1], 1)
    AIR.append(q)
    return m


def mist(col):
    LAST[:] = [tuple(col)]
    for q in AIR:
        q.default_value = (*col, 1)


def sky(sc):
    """A plain gradient, low colour to high colour. Returns set(low, high, strength)."""
    nt = sc.world.node_tree
    bg = nt.nodes["Background"]
    tc, sx, rp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], rp.inputs[0]), nt.links.new(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[1].position = 0.02, 0.62

    def put(lo, hi, k=1.0):
        e[0].color, e[1].color = (*lo, 1), (*hi, 1)
        bg.inputs["Strength"].default_value = k
    return put


# ---------------------------------------------------------------- materials
def _metal(m, k=0.85):
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = k
    return m


def bark():
    """White birch bark: thin dark lines round the trunk, black scars, a dark cracked foot."""
    m = D.mat("birchbark", (0.66, 0.635, 0.575), 0.75, (0.52, 0.485, 0.42), 3.0, 0.15)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new(k)), nt.links.new
    tc, src = next(n for n in nt.nodes if n.type == "TEX_COORD"), b.inputs["Base Color"].links[0].from_socket

    def marks(scale, sz, lo, hi):
        mp, no, mr = N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange")
        mp.inputs["Scale"].default_value = scale
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = sz, 3
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
        ln(tc.outputs["Object"], mp.inputs["Vector"]), ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], mr.inputs["Value"])
        return mr.outputs["Result"]
    a, c = marks((1.0, 1.0, 14.0), 3.2, 0.60, 0.68), marks((1.2, 1.2, 2.6), 2.1, 0.61, 0.66)
    sx, foot = N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange")
    ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["Z"], foot.inputs["Value"])
    foot.inputs["From Min"].default_value, foot.inputs["From Max"].default_value, foot.inputs["To Min"].default_value, foot.inputs["To Max"].default_value = 0.0, 1.1, 0.85, 0.0
    mx, m2 = N("ShaderNodeMath"), N("ShaderNodeMath")
    mx.operation = m2.operation = "MAXIMUM"
    ln(a, mx.inputs[0]), ln(c, mx.inputs[1]), ln(mx.outputs[0], m2.inputs[0]), ln(foot.outputs["Result"], m2.inputs[1])
    mi = N("ShaderNodeMix")
    mi.data_type = "RGBA"
    ln(m2.outputs[0], mi.inputs["Factor"]), ln(src, mi.inputs["A"]), ln(mi.outputs["Result"], b.inputs["Base Color"])
    mi.inputs["B"].default_value = (0.030, 0.026, 0.022, 1)
    return air(m)


def mats():
    m = HO.mats()                                               # logs, ends, clay, planks, floor, iron
    for k in ("log", "end", "clay", "wood", "iron"):
        m["r_" + k] = m[k]                                      # her room has no mist in it
        m[k] = air(m[k].copy(), 0.030)
    m.update(
        bark=bark(), twig=air(D.mat("y_twig", (0.050, 0.038, 0.032), 0.9, (0.028, 0.022, 0.018), 20)),
        leaf=air(_leafy(D.mat("y_leaf", (0.52, 0.30, 0.045), 0.6, (0.40, 0.185, 0.028), 3.0))),
        litter=air(D.mat("y_litter", (0.36, 0.195, 0.040), 0.8, (0.150, 0.075, 0.026), 2.2)),
        ground=air(D.mat("y_ground", (0.062, 0.050, 0.034), 0.97, (0.030, 0.030, 0.018), 1.7, 0.8)),
        path=air(D.mat("y_path", (0.105, 0.078, 0.054), 0.95, (0.060, 0.045, 0.032), 3.0, 0.7)),
        grass=air(_leafy(D.mat("y_grass", (0.165, 0.150, 0.060), 0.85, (0.085, 0.092, 0.036), 1.2))),
        fern=air(_leafy(D.mat("y_fern", (0.130, 0.085, 0.030), 0.8, (0.060, 0.060, 0.026), 2.0))),
        shingle=air(D.mat("y_shingle", (0.105, 0.086, 0.066), 0.93, (0.046, 0.056, 0.026), 2.4, 0.9), 0.030),
        thatch=air(D.mat("y_thatch", (0.270, 0.200, 0.100), 0.95, (0.150, 0.105, 0.052), 9, 0.8), 0.030),
        paint=air(D.mat("y_paint", (0.330, 0.050, 0.030), 0.65, (0.175, 0.045, 0.028), 9, 0.5), 0.030),
        paintb=air(D.mat("y_paintb", (0.080, 0.165, 0.190), 0.65, (0.050, 0.085, 0.092), 9, 0.5), 0.030),
        gilt=air(D.mat("y_gilt", (0.520, 0.340, 0.095), 0.55, (0.250, 0.150, 0.050), 11, 0.4), 0.030),
        shank=air(_scales(D.mat("y_shank", (0.500, 0.300, 0.075), 0.46, (0.270, 0.150, 0.045), 7, 0.0, (0.0, 0.5, (0.085, 0.060, 0.035)))), 0.030),
        claw=air(D.mat("y_claw", (0.052, 0.043, 0.036), 0.26, (0.110, 0.088, 0.062), 12), 0.030),
        plume=air(_leafy(D.mat("y_plume", (0.225, 0.090, 0.034), 0.72, (0.075, 0.034, 0.020), 5)), 0.030),
        bone=air(D.mat("y_bone", (0.560, 0.490, 0.360), 0.62, (0.330, 0.265, 0.165), 19, 0.25), 0.030),
        dark=D.mat("y_dark", (0.004, 0.0035, 0.003), 1.0))
    return m


def _leafy(m, k=0.35):
    m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.0
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Subsurface Weight"].default_value = 0.0
    return m


def _scales(m):
    """Horny plates on the shanks."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    vo, mp, bp, tc = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeBump"), next(n for n in nt.nodes if n.type == "TEX_COORD")
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 26
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.5)
    ra = nt.nodes.new("ShaderNodeMapRange")
    ra.inputs["From Max"].default_value = 0.10
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]), nt.links.new(mp.outputs[0], vo.inputs["Vector"]), nt.links.new(vo.outputs["Distance"], ra.inputs["Value"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.85, 0.010
    nt.links.new(ra.outputs["Result"], bp.inputs["Height"]), nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.5
    return m


# ---------------------------------------------------------------- many boxes as one mesh
def slabs(name, items, m, parent=None, rough=0.004, seed=0):
    """items: (matrix, (sx, sy, sz)). Boards that are never quite straight."""
    r = random.Random(seed)
    vs, fs = [], []
    for M, s in items:
        b = len(vs)
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    vs.append(tuple(M @ Vector((i * s[0] / 2 + r.uniform(-rough, rough), j * s[1] / 2 + r.uniform(-rough, rough), k * s[2] / 2 + r.uniform(-rough, rough)))))
        fs += [tuple(b + q for q in f) for f in ((0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = parent
    bpy.context.scene.collection.objects.link(o)
    q = o.modifiers.new("b", "BEVEL")
    q.width, q.segments = 0.006, 2
    return o


# ---------------------------------------------------------------- the land
def height(x, y):
    """Flat round the houses and on the roads, soft bumps elsewhere."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = V.nz(np.atleast_1d(x), np.atleast_1d(y), 0.23) * 0.45 + V.nz(np.atleast_1d(x), np.atleast_1d(y), 0.9, 4) * 0.10
    a = np.clip((np.hypot(x - HUT[0], y - HUT[1]) - 6.5) / 4, 0, 1)
    b = np.clip((np.hypot(x - HOME[0], y - HOME[1]) - 6.5) / 4, 0, 1)
    c = np.clip((np.abs(x - road(y)) - 0.9) / 1.6, 0, 1)
    d = np.clip((np.abs(y - RY) - 1.2) / 1.6, 0, 1)
    e = np.clip((np.abs(x - HOME[0] - 0.3 * np.sin(y * 0.4)) - 0.9) / 1.6, 0, 1)
    k = np.minimum.reduce([np.atleast_1d(q) for q in (a, b, c, d, e)])
    return n * k + 0.05 * k


def road(y):
    """The foot path from the south to her gate."""
    return 0.55 * np.sin(np.asarray(y, float) * 0.21 - 0.55) * np.clip(-(np.asarray(y, float) - 2.0) / 5, 0, 1)


def birch_mesh(rng, m, leaves=420):
    bm = bmesh.new()
    h, r0 = rng.uniform(9, 14), rng.uniform(0.085, 0.165)
    ox = rng.uniform(0, 99)
    ax = lambda z: Vector((0.30 * (noise.noise((z * 0.25, ox, 0)) - noise.noise((0, ox, 0))), 0.30 * (noise.noise((z * 0.25, ox, 7)) - noise.noise((0, ox, 7))), z))    # noqa: E731
    rad = lambda z: r0 * (1 - 0.86 * max(0, z) / h) * (1 + 0.55 * math.exp(-max(z, 0) * 7))    # noqa: E731
    prev, n = None, 14
    for z in [-0.3, 0, 0.06, 0.14, 0.3, 0.6, 1.0, 1.5, 2.1, 2.8, 3.6, 4.5, 5.5, 6.6, 7.8, h]:
        if z > h:
            continue
        c = ax(z)
        row = [bm.verts.new(c + Vector((C(a), S(a), 0)) * rad(z) * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, z + ox)))) for a in [2 * math.pi * i / n for i in range(n)]]
        if prev:
            for i in range(n):
                bm.faces.new((prev[i], prev[(i + 1) % n], row[(i + 1) % n], row[i]))
        prev = row
    tips = []

    def limb(p, d, L, r, depth):
        seg, rows, q = 6, [], p.copy()
        for k in range(seg + 1):
            u = k / seg
            x = d.cross(Vector((0.3, 0.2, 1))).normalized()
            y = d.cross(x).normalized()
            rr = r * (1 - 0.85 * u)
            rows.append([bm.verts.new(q + x * C(t) * rr + y * S(t) * rr) for t in [2 * math.pi * i / 4 for i in range(4)]])
            if depth and k in (2, 3, 4, 5):
                s = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(-0.35, 0.4))).normalized()
                limb(q, (d * 0.6 + s * 0.8).normalized(), L * rng.uniform(0.35, 0.6), rr * 0.6, depth - 1)
            if depth == 0 or u > 0.5:
                tips.append(q.copy())
            d = (d + Vector((rng.gauss(0, 0.13), rng.gauss(0, 0.13), rng.gauss(-0.13, 0.08)))).normalized()     # the ends hang
            q = q + d * L / seg
        for a, b in zip(rows, rows[1:]):
            for i in range(4):
                bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])).material_index = 1
    for _ in range(rng.randint(9, 13)):
        z, a = h * rng.uniform(0.26, 0.93), rng.uniform(0, 6.283)
        limb(ax(z), Vector((C(a), S(a), rng.uniform(0.25, 0.9))).normalized(), rng.uniform(0.9, 2.1) * (1.15 - 0.5 * z / h), rad(z) * 0.30, 1)
    for _ in range(leaves):
        p = rng.choice(tips) + Vector((rng.gauss(0, 0.07), rng.gauss(0, 0.07), rng.gauss(-0.05, 0.07)))
        a, s = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(-0.6, 0.6))).normalized(), rng.uniform(0.026, 0.044)
        b = a.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
        bm.faces.new([bm.verts.new(p + a * s * i + b * s * 0.62 * j) for i, j in ((0, 0), (0.55, 0.9), (1.7, 0), (0.55, -0.9))]).material_index = 2
    me = bpy.data.meshes.new("birch")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    for q in (m["bark"], m["twig"], m["leaf"]):
        me.materials.append(q)
    return me


def land(rng, m):
    def f(u, v):                                                # the woods round her house: fine near the middle
        x, y = -38 + 76 * u, -36 + 84 * v
        return x, y, height(x, y)
    V.grid("y_ground", 260, 280, f, m["ground"])
    V.grid("y_ground2", 130, 130, lambda u, v: (HOME[0] - 24 + 48 * u, -20 + 52 * v, height(HOME[0] - 24 + 48 * u, -20 + 52 * v)), m["ground"])

    def strip(name, y0, y1, cx, half):
        def g(u, v):
            y = y0 + (y1 - y0) * v
            e = half * (1 + 0.20 * V.nz(y, y * 0 + np.sign(u - 0.5) * 9, 0.7))
            k = np.abs(u * 2 - 1)
            x = cx(y) + (u * 2 - 1) * e
            return x, y, 0.018 + 0.014 * V.nz(x, y, 2.2) - 0.05 * np.clip((k - 0.72) / 0.28, 0, 1) ** 2
        V.grid(name, 22, int((y1 - y0) / 0.14), g, m["path"])
    strip("y_path", -34, 3.4, road, 0.62)
    strip("y_path2", -18, HOME[1] - 1.4, lambda y: HOME[0] + 0.3 * np.sin(y * 0.4), 0.60)
    # trees
    kinds = [birch_mesh(rng, m) for _ in range(8)]
    spots = []

    def free(x, y):
        if math.hypot(x - HUT[0], y - HUT[1]) < 8.4 or math.hypot(x - HOME[0], y - HOME[1]) < 6.6:
            return False
        if x < 60 and (abs(x - float(road(y))) < 1.45 and y < 4 or abs(y - RY) < 1.5):
            return False
        if x > 60 and abs(x - HOME[0]) < 1.5 and y < HOME[1]:
            return False
        if -7.6 < y < -2.0 and abs(x) < 3.0:                    # room for a camera by the riders' road
            return False
        return True
    for x0, x1, y0, y1, n in ((-32, 32, -34, 44, 560), (HOME[0] - 21, HOME[0] + 21, -16, 28, 230)):
        k = 0
        for _ in range(n * 6):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if not free(x, y) or any((x - a) ** 2 + (y - b) ** 2 < 0.75 ** 2 for a, b in spots[-400:]):
                continue
            spots.append((x, y))
            q = (rng.choice(kinds), x, y, float(height(x, y)[0]) - 0.04, rng.uniform(0.75, 1.15), rng.uniform(0, 6.283), rng.gauss(0, 0.035))
            if not (-28 < y < -3 and abs(x + 0.6) < 1.5):       # the lane of the black rider
                D.put(*q)
            k += 1
            if k >= n:
                break
    # grass, brown ferns, and leaves that have come down
    near = lambda n, w=1.0: [(q[0], q[1]) for q in (_near(rng, w) for _ in range(n)) if q]    # noqa: E731
    z = lambda P: height(np.array([p[0] for p in P]), np.array([p[1] for p in P]))    # noqa: E731
    for k in range(3):
        me = D.tuft(rng, m["grass"], 26, rng.uniform(0.24, 0.42), 0.55)
        P = near(2300)
        D.merged("y_grass", me, [(x, y, q - 0.01, rng.uniform(0.6, 1.4), rng.uniform(0, 6.3), 0) for (x, y), q in zip(P, z(P))])
    for k in range(2):
        me = D.fern(rng, m["fern"])
        P = near(420, 1.6)
        D.merged("y_fern", me, [(x, y, q - 0.02, rng.uniform(0.6, 1.15), rng.uniform(0, 6.3), 0) for (x, y), q in zip(P, z(P))])
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in ((0, 0, 0.002), (0.020, 0.013, 0.006), (0.052, 0, 0.003), (0.020, -0.013, 0.007))])
    lf = bpy.data.meshes.new("lf")
    bm.to_mesh(lf)
    bm.free()
    lf.materials.append(m["litter"])
    P = [q for q in (_near(rng, 0.0, True) for _ in range(30000)) if q]
    D.merged("y_litter", lf, [(x, y, q + 0.022 + 0.010 * rng.random(), rng.uniform(0.7, 1.35), rng.uniform(0, 6.3), rng.gauss(0, 0.35)) for (x, y), q in zip(P, z(P))])


def _near(rng, keep, litter=False):
    """A place on the forest floor, more often near where the camera goes. keep: metres off the paths."""
    q = rng.random()
    if q < 0.42:
        x, y = rng.gauss(0, 5.0), rng.uniform(-14, 17)
    elif q < 0.62:
        x, y = rng.gauss(0, 3.0), rng.uniform(-24, 4)
    elif q < 0.85:
        x, y = HOME[0] + rng.gauss(0, 4.5), rng.uniform(-11, 13)
    else:
        x, y = rng.uniform(-24, 24), rng.uniform(-28, 32)
    d = min(abs(x - float(road(y))) if y < 3.4 and x < 60 else 9, abs(x - HOME[0]) if x > 60 and y < HOME[1] else 9, abs(y - RY) * 0.7 if x < 60 else 9)
    if litter:
        return None if d < 0.4 and rng.random() < 0.6 else (x, y)
    r = min(math.hypot(x - HUT[0], y - HUT[1]) / 5.6, math.hypot(x - HOME[0], y - HOME[1]) / 3.4)
    if d < 0.62 * max(keep, 0.8) + 0.15 or r < 1 and rng.random() < 0.90 or r < 0.55:
        return None
    return x, y


# ---------------------------------------------------------------- the house
W2, D2, WH, RISE = 1.25, 1.20, 1.55, 1.40                      # half width, half depth, wall, roof
PITCH, RL = 0.155, 0.086
HIP, L1, L2, ANK = 0.52, 0.95, 1.22, 0.115                     # half the distance between the legs, thigh, shank, ankle height


def _logs(name, m, par, seed, door=None, wins=()):
    """Four walls of round logs that cross at the corners. door: (half width, height). wins: (x, z0, z1, half width)."""
    r = random.Random(seed)
    for i in range(10):
        z = PITCH * (i + 0.5)
        for s in (-1, 1):
            cut = [(-W2 - 0.20, W2 + 0.20)]
            if s < 0:                                          # the front has holes
                holes = ([(-door[0], door[0])] if door and z < door[1] else []) + [(w[0] - w[3], w[0] + w[3]) for w in wins if w[1] < z < w[2]]
                for a, b in sorted(holes):
                    p = cut.pop()
                    cut += [(p[0], a), (b, p[1])]
            for a, b in cut:
                HO.log(name, (a + r.uniform(-0.03, 0.03) * (a < -W2), s * D2, z), (b + r.uniform(-0.03, 0.03) * (b > W2), s * D2, z), RL * r.uniform(0.95, 1.05), m["log"], seed + i * 7 + s + a, None, m["end"], par)
            zz = z + PITCH / 2
            if zz < WH - 0.02:
                HO.log(name, (s * W2, -D2 - 0.20 + r.uniform(-0.03, 0.03), zz), (s * W2, D2 + 0.20 + r.uniform(-0.03, 0.03), zz), RL * r.uniform(0.95, 1.05), m["log"], seed + 90 + i * 5 + s, None, m["end"], par)


def _roof(name, m, par, seed, kind="shingle"):
    r = random.Random(seed)
    ov, L = 0.34, 2 * D2 + 0.66                                # how far the eaves come down, how long the ridge is
    a = math.atan2(RISE, W2)
    items = []
    if kind == "shingle":
        n = 11
        run = (W2 + ov) / C(a)
        for s in (-1, 1):
            for j in range(n):
                y = -L / 2
                while y < L / 2:
                    w = r.uniform(0.085, 0.15)
                    if r.random() > 0.02:
                        u = run * (j + 0.62) / n
                        p = Vector((s * (0.02 + u * C(a)), y + w / 2, WH + RISE - u * S(a) + 0.05 + r.uniform(0, 0.012)))
                        items.append((tr(p) @ rot(s * (a - 0.09 + r.uniform(-0.03, 0.03)), 4, "Y") @ rot(r.uniform(-0.05, 0.05), 4, "Z"), (run / n * 1.75, w - 0.006, 0.020)))
                    y += w
        slabs(name + "_roof", items, m["shingle"], par, 0.004, seed)
    else:                                                       # thatch, thick and rounded
        rows = []
        for j in range(40):
            y = -L / 2 + L * j / 39
            row = []
            for i in range(61):
                u = -1 + 2 * i / 60
                x = u * (W2 + ov)
                z = WH + RISE * (1 - abs(x) / W2) + 0.14 - 0.10 * math.exp(-(x / 0.12) ** 2) + 0.018 * noise.noise((x * 7, y * 7, seed)) + 0.010 * math.sin(abs(x) * 42 + 2 * noise.noise((y * 3, x, 1)))
                row.append((x, y, z))
            rows.append(row)
        o = D.loft(name + "_roof", rows, m["thatch"], par, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.16
    # gables of upright boards, front and back
    items = []
    for s in (-1, 1):
        x = -W2 + 0.06
        while x < W2:
            w = r.uniform(0.11, 0.16)
            h = max(0.05, RISE * (1 - abs(x) / W2) + 0.02)
            items.append((tr((x, s * (D2 - 0.02), WH + h / 2 - 0.03)), (w - 0.006, 0.035, h)))
            x += w
    slabs(name + "_gable", items, m["wood"], par, 0.003, seed + 1)
    # barge boards along the edges, crossed over the ridge
    items = []
    for s in (-1, 1):
        for q in (-1, 1):
            u = (W2 + ov) / C(a) + 0.16
            c = Vector((s * (u / 2 - 0.16) * C(a), q * (L / 2 + 0.02), WH + RISE - (u / 2 - 0.16) * S(a) + 0.055))
            items.append((tr(c) @ rot(s * a, 4, "Y"), (u, 0.035, 0.15)))
    slabs(name + "_barge", items, m["paint"] if kind == "shingle" else m["wood"], par, 0.003, seed + 2)
    HO.log(name + "_ridge", (0, -L / 2 - 0.12, WH + RISE + 0.115), (0, L / 2 + 0.06, WH + RISE + 0.115), 0.060, m["log"], seed + 5, None, m["end"], par)


def _window(name, m, par, x, z, w, h, pane, seed, frame="paint"):
    """A little window with a carved frame and two shutters folded back."""
    y = -D2 - 0.095
    V.box(name + "_pane", (x, y + 0.075, z), (2 * w, 0.012, 2 * h), pane, 0.0).parent = par
    it = [(tr((x, y + 0.045, z)), (0.022, 0.03, 2 * h)), (tr((x, y + 0.045, z + 0.2 * h)), (2 * w, 0.03, 0.022))]
    slabs(name + "_bars", it, m["wood"], par, 0.001, seed)
    it = [(tr((x + s * (w + 0.030), y + 0.02, z)), (0.060, 0.07, 2 * h + 0.06)) for s in (-1, 1)]
    it += [(tr((x, y + 0.02, z - h - 0.045)), (2 * w + 0.20, 0.09, 0.070)), (tr((x, y + 0.02, z + h + 0.040)), (2 * w + 0.20, 0.08, 0.075))]
    it += [(tr((x + s * (w * 0.5 + 0.02), y + 0.01, z + h + 0.120)) @ rot(s * 0.42, 4, "Y"), (w + 0.14, 0.055, 0.062)) for s in (-1, 1)]
    slabs(name + "_frame", it, m[frame], par, 0.002, seed + 1)
    it = [(tr((x + s * (w + 0.155), y + 0.005, z)) @ rot(s * 0.10, 4, "Z") @ rot(0.03 * s, 4, "Y"), (0.175, 0.024, 2 * h + 0.03)) for s in (-1, 1)]
    slabs(name + "_shut", it, m["paintb"], par, 0.002, seed + 2)
    bm = bmesh.new()                                            # small gilt diamonds on the shutters
    for s in (-1, 1):
        for q in (-0.5, 0.0, 0.5):
            c = Vector((x + s * (w + 0.155), y - 0.012, z + q * 1.35 * h))
            vs = [bm.verts.new(c + Vector((a * 0.040, -0.002 - 0.004 * s * a, b * 0.055))) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))]
            bm.faces.new(vs)
    D.obj(name + "_gilt", bm, m["gilt"], par, shade=False)


class House:
    """Four log walls on two chicken legs. pose() wants where the body is and where the feet are."""

    def __init__(self, name, m, sc, seed=3, roof="shingle", legs=True):
        self.n, self.m = name, m
        self.root = H.empty(name)                               # the floor of the house, turned like the house
        b = self.body = H.empty(name + "_body", self.root)
        self.pm, self.pane = V.emit(name + "_glow", (1.0, 0.47, 0.13), 0.0)
        self.pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.010, 0.009, 1)
        self.pm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25
        DW, DH = 0.36, 1.13
        wins = [(-0.83, 0.62, 1.08, 0.155), (0.83, 0.62, 1.08, 0.155)]
        _logs(name + "_wall", m, b, seed, (DW, DH), wins)
        _roof(name, m, b, seed, roof)
        for k, w in enumerate(wins):
            _window(f"{name}_w{k}", m, b, w[0], 0.85, 0.15, 0.20, self.pm, seed + k, "paint" if roof == "shingle" else "paintb")
        slabs(name + "_floor", [(tr((0, -D2 + 0.12 + 0.24 * k, 0.0)), (2 * W2 + 0.1, 0.232, 0.055)) for k in range(11)], m["wood"], b, 0.004, seed + 7)
        for x in (-0.80, -0.27, 0.27, 0.80):                    # beams under the floor
            HO.log(name + "_beam", (x, -D2 - 0.22, -0.105), (x, D2 + 0.22, -0.105), 0.080, m["log"], seed + 30 + x, None, m["end"], b)
        slabs(name + "_in", [(tr((0, 0.0, WH - 0.04)), (2 * W2 - 0.1, 2 * D2 - 0.1, 0.03))], m["dark"], b)        # a dark ceiling
        it = [(tr((s * (DW + 0.045), -D2 - 0.03, DH / 2)), (0.10, 0.20, DH + 0.04)) for s in (-1, 1)] + [(tr((0, -D2 - 0.03, DH + 0.055)), (2 * DW + 0.24, 0.22, 0.11)), (tr((0, -D2 - 0.06, 0.03)), (2 * DW + 0.16, 0.30, 0.05))]
        slabs(name + "_jamb", it, m["paint"] if roof == "shingle" else m["wood"], b, 0.003, seed + 8)
        g = self.door = H.empty(name + "_hinge", b, (-DW, -D2 - 0.015, 0.0))
        slabs(name + "_door", [(tr((0.075 + 0.142 * k, 0, 0.055 + (DH - 0.09) / 2)), (0.138, 0.045, DH - 0.085)) for k in range(5)] + [(tr((0.36, -0.032, z)), (0.66, 0.026, 0.09)) for z in (0.26, 0.88)], m["wood"], g, 0.002, seed + 9)
        D.tube(name + "_ring", [Vector((0.60 + 0.045 * C(a), -0.058, 0.60 + 0.045 * S(a))) for a in [2 * math.pi * i / 12 for i in range(13)]], 0.007, m["iron"], g)
        rows = []                                               # a crooked chimney
        for j in range(12):
            z = j / 11
            c = Vector((0.62 + 0.10 * math.sin(z * 2.6), 0.42 - 0.05 * z, WH + 0.35 + 1.55 * z))
            w = 0.155 + (0.045 if j in (10, 11) else 0) + 0.012 * noise.noise((z * 6, seed, 0))
            rows.append([(c.x + w * np.sign(C(a)) * abs(C(a)) ** 0.45, c.y + w * np.sign(S(a)) * abs(S(a)) ** 0.45, c.z) for a in [2 * math.pi * i / 32 for i in range(32)]])
        D.loft(name + "_chim", rows, m["clay"], b)
        self.top = Vector((0.67, 0.37, WH + 1.96))
        li = bpy.data.lights.new(name + "_in", "POINT")
        li.color, li.shadow_soft_size, li.energy = (1.0, 0.50, 0.17), 0.10, 0
        self.lamp = bpy.data.objects.new(name + "_lamp", li)
        self.lamp.parent, self.lamp.location = b, (0.10, 0.35, 0.95)
        sc.collection.objects.link(self.lamp)
        self.legs = [Leg(name, s, m, seed + (s > 0)) for s in (-1, 1)] if legs else []
        self.fk = [None, None]

    def pose(self, x=0, y=-500, heading=0.0, z=2.0, lean=(0.0, 0.0), feet=None, door=0.0, glow=0.0, lamp=0.0):
        """z: height of the floor. feet: two of (x, y, z, heading, curl) in the world."""
        M = tr((x, y, z)) @ rot(math.radians(heading), 4, "Z") @ rot(lean[0], 4, "X") @ rot(lean[1], 4, "Y")
        self.root.matrix_world = M
        self.door.rotation_euler = (0, 0, -math.radians(112) * door)
        self.pane.inputs["Emission Strength"].default_value = glow
        self.lamp.data.energy = lamp
        for k, l in enumerate(self.legs):
            if feet is None:
                l.pose(None)
                continue
            s = (-1, 1)[k]
            l.pose(M @ Vector((s * HIP, 0.10, -0.13)), feet[k], M.to_3x3())


class Leg:
    """Feathered thigh, scaly shank that bends the other way, three toes in front and one behind, long claws."""

    def __init__(self, n, s, m, seed):
        self.s = s
        r = random.Random(seed)
        self.th, self.sh, self.ft = H.empty(n + "_thigh"), H.empty(n + "_shank"), H.empty(n + "_foot")
        prof = [(0.12, 0.10, 0.11), (0.0, 0.20, 0.235), (-0.16, 0.225, 0.275), (-0.36, 0.190, 0.235), (-0.58, 0.128, 0.155), (-0.78, 0.082, 0.098), (-0.92, 0.062, 0.070), (-1.00, 0.030, 0.034)]
        prof = prof[::-1]
        rad = lambda z: tuple(np.interp(z, [p[0] for p in prof], [p[k] for p in prof]) for k in (1, 2))    # noqa: E731
        rows = [[(C(a) * rad(z)[0] * 0.92, S(a) * rad(z)[1] * 0.92, z) for a in [2 * math.pi * i / 40 for i in range(40)]] for z in np.linspace(-1.0, 0.12, 30)]
        D.loft(n + "_thighm", rows, m["plume"], self.th)
        bm = bmesh.new()                                        # overlapping feathers, rows from the bottom up
        for j in range(26):
            z = -0.93 + 1.02 * j / 25
            k = int(13 + 22 * rad(z)[0] / 0.225)
            for i in range(k):
                a = 2 * math.pi * (i + 0.5 * (j % 2) + r.uniform(-0.2, 0.2)) / k
                rx, ry = rad(z)
                p = Vector((C(a) * rx, S(a) * ry, z))
                nn = Vector((C(a) / rx, S(a) / ry, 0)).normalized()
                sd = Vector((-nn.y, nn.x, 0))
                L, w = r.uniform(0.120, 0.170) * (0.62 + 1.7 * rx), r.uniform(0.026, 0.036) * (0.62 + 1.7 * rx)
                tw = r.uniform(-0.35, 0.35)
                prev = None
                for q in range(6):
                    u = q / 5
                    c = p + Vector((0, 0, -L * u)) + nn * (0.004 + 0.034 * u ** 0.8 - 0.020 * u * u) + sd * tw * 0.05 * u * u
                    ww = w * (0.45 + 1.1 * u) * math.sqrt(max(0.0, 1 - u ** 3.2))
                    row = [bm.verts.new(c - sd * ww - nn * 0.006), bm.verts.new(c + nn * 0.004), bm.verts.new(c + sd * ww - nn * 0.006)]
                    if prev:
                        bm.faces.new((prev[0], prev[1], row[1], row[0])), bm.faces.new((prev[1], prev[2], row[2], row[1]))
                    prev = row
        D.obj(n + "_plumes", bm, m["plume"], self.th)
        rows = []                                               # the shank: rings of horn down the front
        for j in range(150):
            k = j / 149
            z = 0.045 - (L2 + 0.055) * k
            q = 0.054 + 0.022 * math.exp(-((k - 0.02) / 0.05) ** 2) + 0.020 * math.exp(-((1 - k) / 0.06) ** 2)
            ring = 0.0042 * abs(math.sin(k * math.pi * 21)) ** 0.5
            rows.append([(C(a) * (q + ring * max(0, -S(a))), S(a) * (q * 1.18 + ring * max(0, -S(a))), z) for a in [2 * math.pi * i / 32 for i in range(32)]])
        D.loft(n + "_shankm", rows, m["shank"], self.sh)
        self.toes = []
        for ang, L, r0 in ((-38, 0.50, 0.046), (0, 0.60, 0.050), (38, 0.48, 0.045), (180, 0.27, 0.040)):
            a = H.empty(n + "_toe", self.ft)
            a.rotation_euler = (0, 0, math.radians(ang))
            c = H.empty(n + "_toeb", a)
            mid = 0.50 * L
            c.location = (0, -mid, 0.0)
            for par, y0, y1 in ((a, 0.0, mid), (c, 0.0, L - mid)):
                rows = []
                for j in range(44):
                    k = j / 43
                    y = y0 + (y1 - y0) * k
                    g = (y + (mid if par is c else 0)) / L
                    q = r0 * (1.05 - 0.42 * g) * (1 + 0.13 * math.sin(g * math.pi * 5.6 + 0.6) ** 2) * (1 if 0 < j < 43 else 0.6)
                    lift = 0.0042 * abs(math.sin(g * L / 0.034 * math.pi)) ** 0.5
                    rows.append([(C(t) * q, -y, S(t) * q * 0.86 + lift * max(0, S(t))) for t in [2 * math.pi * i / 26 for i in range(26)]])
                D.loft(n + "_toem", rows, m["shank"], par)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=14, radius=r0 * 0.93, location=(0, 0, 0))
            o = bpy.context.object
            o.name, o.parent = n + "_toek", c
            o.data.materials.append(m["shank"])
            o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
            e, rows = L - mid, []                               # the claw: long, bent, pointed
            for j in range(16):
                k = j / 15
                cy, cz, q = e - 0.030 + 0.165 * math.sin(k * 1.25), 0.024 * math.sin(k * 2.4) - 0.075 * k * k, 0.0245 * (1 - k ** 1.4) + 0.0012
                rows.append([(C(t) * q * 0.8, -cy, cz + S(t) * q) for t in [2 * math.pi * i / 16 for i in range(16)]])
            D.loft(n + "_claw", rows, m["claw"], c)
            self.toes.append((a, c, math.radians(ang)))

    def pose(self, hip, foot=None, R=None):
        if hip is None:
            for o in (self.th, self.sh, self.ft):
                o.matrix_world = FAR
            return
        x, y, z, h, curl = foot
        F = tr((x, y, z)) @ rot(math.radians(h), 4, "Z")
        an = F @ Vector((0, 0.02, ANK))
        back = (rot(math.radians(h), 3, "Z") @ Vector((0, 1, -1))).normalized()
        v = an - hip
        d = min(v.length, L1 + L2 - 0.01)
        v = v.normalized()
        an = hip + v * d
        a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
        k = math.sqrt(max(1e-6, L1 * L1 - a * a))
        w = back - v * back.dot(v)
        hock = hip + v * a + w.normalized() * k
        self.hock = hock
        fr = lambda o, e: tr(o) @ _along(e - o, F.to_3x3() @ Vector((0, -1, 0)))    # noqa: E731
        self.th.matrix_world, self.sh.matrix_world = fr(hip, hock), fr(hock, an)
        self.ft.matrix_world = tr(an) @ rot(math.radians(h), 4, "Z") @ rot(-0.42 * curl, 4, "X")
        for a_, c_, g in self.toes:                             # standing, the toes lie on the ground; lifted, they close
            dn = math.atan2(ANK - 0.042, 0.20)
            s = 1.0
            a_.matrix_basis = rot(g, 4, "Z") @ rot(dn * (1 - curl) + (0.75 if g < 3 else 0.55) * curl, 4, "X")
            c_.matrix_basis = tr((0, -(0.25 if abs(g) < 0.1 else 0.24), 0)) if False else tr(c_.location) @ rot(-dn * (1 - curl) + 0.75 * curl * s, 4, "X")


def _along(d, front):
    z = -d.normalized()
    y = -(front - z * front.dot(z))
    y = y.normalized() if y.length > 1e-4 else Vector((0, 1, 0))
    return Matrix((y.cross(z), y, z)).transposed().to_4x4()


def gait(P, u, lift=0.38, spread=HIP, swing=0.42):
    """P(u) -> (x, y, heading): where the house is after u steps. Two feet that stand still while they carry it."""
    out = []
    for k in (0, 1):
        q = u + 0.5 * k
        n = math.floor(q)
        w = min(1.0, max(0.0, (q - n - (1 - swing)) / swing))
        x, y, h = P(n + ease(w) - 0.5 * k + 0.5 * swing + 0.04)
        a = math.radians(h)
        s = (-1, 1)[k] * spread
        up = math.sin(math.pi * w)
        out.append((x + s * C(a), y + s * S(a), lift * up, h, min(1.0, 1.25 * up)))
    return out


# ---------------------------------------------------------------- skulls and the fence
def load(name):
    q = np.load(ART / f"{name}.npz")
    v = q["v"].astype(float) / 1e5
    me = bpy.data.meshes.new("y_" + name)
    me.from_pydata(v.tolist(), [], q["f"].tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return q, v, me


class Skulls:
    """One skull, many places. Each has its own light behind the eyes (the alpha of the object's colour)."""

    def __init__(self, m, n):
        _, _, me = load("skull")
        me.materials.append(m["bone"])
        em = bpy.data.materials.new("y_ember")
        em.use_nodes = True
        nt = em.node_tree
        b, oi, mu = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeMath")
        b.inputs["Base Color"].default_value, b.inputs["Emission Color"].default_value = (0.01, 0.006, 0.004, 1), (1.0, 0.36, 0.07, 1)
        mu.operation, mu.inputs[1].default_value = "MULTIPLY", 9.0
        nt.links.new(oi.outputs["Alpha"], mu.inputs[0]), nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
        bm = bmesh.new()
        for s in (-1, 1):
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.0125, matrix=tr((s * 0.029, -0.038, 0.006)))
        for s in (-1, 1):
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.0062, matrix=tr((s * 0.006, -0.046, -0.024)))
        ey = bpy.data.meshes.new("y_eyes")
        bm.to_mesh(ey)
        bm.free()
        ey.materials.append(em)
        self.s = []
        for k in range(n):
            o, e = bpy.data.objects.new("y_skull", me), bpy.data.objects.new("y_ember", ey)
            e.parent = o
            for q in (o, e):
                bpy.context.scene.collection.objects.link(q)
            o.matrix_world = FAR
            self.s.append((o, e))

    def place(self, k, M=None, glow=0.0):
        o, e = self.s[k]
        o.matrix_world = FAR if M is None else M
        e.color = (1, 1, 1, glow)


def fence(m, rng):
    """Posts and woven branches in a ring, a gap in front. Returns the tops of the posts (point, heading), the empty one last."""
    tops, n = [], 30
    gap = 1.05
    ang = []
    a0 = math.asin(gap / RF)
    for k in range(n):
        a = -math.pi / 2 + a0 + (2 * math.pi - 2 * a0) * k / (n - 1)
        ang.append(a)
    ang = ang[::-1]                                             # from the left of the gate all the way round to the right
    P = [Vector((HUT[0] + RF * C(a), HUT[1] + RF * S(a), 0)) for a in ang]
    for k, p in enumerate(P):
        h = 1.52 + rng.uniform(-0.08, 0.10) + (0.14 if k in (0, n - 1) else 0)
        q = p + Vector((rng.gauss(0, 0.03), rng.gauss(0, 0.03), h))
        r = 0.058 + 0.012 * (k in (0, n - 1))
        HO.log("y_post", p - Vector((0, 0, 0.2)), q, r, m["log"], 300 + k * 3, None, m["end"])
        tops.append((q, math.degrees(math.atan2(C(ang[k]), -S(ang[k])))))
    r = random.Random(3)
    bm = bmesh.new()
    for a, b in zip(P, P[1:]):                                  # rods woven in and out of thin stakes
        d = (b - a)
        L = d.length
        t, nn = d.normalized(), Vector((-d.y, d.x, 0)).normalized()
        for i in range(17):
            z = 0.10 + 0.062 * i + r.uniform(-0.012, 0.012)
            ph, rr = (i % 2) * math.pi, r.uniform(0.011, 0.018)
            prev = None
            for j in range(25):
                u = j / 24
                c = a + t * (L * u) + nn * (0.030 * math.sin(u * math.pi * 5 + ph)) + Vector((0, 0, z + 0.018 * noise.noise((u * 3 + i, a.x, a.y))))
                row = [bm.verts.new(c + nn * C(q) * rr + Vector((0, 0, S(q) * rr))) for q in (0, 1.26, 2.51, 3.77, 5.03)]
                if prev:
                    for q in range(5):
                        bm.faces.new((prev[q], prev[(q + 1) % 5], row[(q + 1) % 5], row[q]))
                prev = row
        for j in range(5):
            c = a + t * (L * (j + 0.5) / 5)
            x, y, h = c.x, c.y, 1.22 + r.uniform(-0.05, 0.12)
            vs = [[bm.verts.new((x + C(q) * 0.015, y + S(q) * 0.015, z)) for q in (0, 1.26, 2.51, 3.77, 5.03)] for z in (-0.1, h)]
            for q in range(5):
                bm.faces.new((vs[0][q], vs[0][(q + 1) % 5], vs[1][(q + 1) % 5], vs[1][q]))
    D.obj("y_wattle", bm, m["twig"], None)
    return tops


# ---------------------------------------------------------------- the riders
class Rider:
    """One horse that can walk or canter, and one rider in a long hooded cloak. dress(col) makes them white, red or black."""

    def __init__(self, sc):
        self.h = HS.Horse(sc, backward=False, seed=8)
        R = self.h.rest
        x, y, z = R[:, 0], R[:, 1], R[:, 2]
        self.base = R.copy()
        self.leg = []
        for fx, fy in HS.HOOF:                                  # weights: which points swing with this leg
            front = fx > 0
            side = np.clip((np.sign(fy) * y + 0.015) / 0.05, 0, 1)
            wx = np.clip(1 - np.abs(x - (0.39 if front else -0.50)) / 0.34, 0, 1) ** 0.5 * (x > 0 if front else x < -0.12)
            if not front:
                wx = wx * (self.h.bn * 0 + 1) * ~((x < -0.70) & (z > 0.62) & (np.abs(y) < 0.10))
            up = np.clip((1.04 - z) / 0.30, 0, 1)
            up = up * up * (3 - 2 * up)
            kz = 0.475 if front else 0.525
            lo = np.clip((kz + 0.045 - z) / 0.09, 0, 1)
            pz = np.clip((0.175 - z) / 0.07, 0, 1)
            self.leg.append((np.array((0.37 if front else -0.46, 0, 1.02)), np.array((0.398 if front else -0.625, 0, kz)), np.array((0.39 if front else -0.572, 0, 0.14)), up * side * (wx > 0) * np.minimum(1, wx * 1.6), lo, pz, front))
        self.hoof = [o for o in self.h.root.children if o.name.startswith("horse_hoof")]
        self.mm = {k: bpy.data.materials[k].node_tree.nodes["Principled BSDF"].inputs["Base Color"] for k in ("horse_coat", "horse_hair", "hoof")}
        for k in self.mm:
            for q in list(self.mm[k].links):
                bpy.data.materials[k].node_tree.links.remove(q)
            air(bpy.data.materials[k])
        self.cl = D.mat("y_cloak", (1, 1, 1), 0.93, (1, 1, 1), 24, 0.45)
        nt = self.cl.node_tree
        rp = next(n for n in nt.nodes if n.type == "VALTORGB")
        self.ce = rp.color_ramp.elements
        self.cl.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.25
        air(self.cl)
        self.tack = air(D.mat("y_tack", (0.075, 0.042, 0.026), 0.6, (0.040, 0.024, 0.016), 18, 0.3))
        self.gold = air(_metal(D.mat("y_tackg", (0.80, 0.54, 0.18), 0.32, (0.55, 0.34, 0.10), 20)))
        r = self.root = H.empty("rider")
        # the cloak: from the shoulders over the saddle, then back over the horse
        n, rows = 120, []
        prof = [(-0.42, 0.34, 0.30, 0.10), (-0.22, 0.345, 0.32, 0.09), (0.02, 0.33, 0.30, 0.06), (0.20, 0.285, 0.235, 0.03), (0.42, 0.225, 0.160, 0.0), (0.58, 0.212, 0.140, -0.01), (0.66, 0.165, 0.115, -0.015), (0.72, 0.090, 0.085, -0.02)]
        for j in range(56):
            z_ = -0.42 + 1.14 * j / 55
            w, d, yc = (np.interp(z_, [p[0] for p in prof], [p[k] for p in prof]) for k in (1, 2, 3))
            row = []
            for i in range(n):
                a = 2 * math.pi * i / n
                f = 0.030 * (1 - j / 55) ** 0.7 + 0.004
                f *= math.sin(a * 11 + 1.8 * noise.noise((a, z_ * 1.3, 3))) + 0.8 * noise.noise((C(a) * 3, S(a) * 3, z_ * 0.9))
                bk = max(0.0, S(a)) * max(0.0, (0.15 - z_) / 0.57) ** 1.3 * 0.42
                row.append((C(a) * (w + f), yc + S(a) * (d + f) + bk, z_ + 0.10 * bk))
            rows.append(row)
        self.cape = D.loft("y_capem", rows, self.cl, r, cap=False)
        self.cape.modifiers.new("t", "SOLIDIFY").thickness = 0.010
        self.cr = np.array(rows).reshape(-1, 3)
        h = self.head = H.empty("y_rhead", r, (0, -0.02, 0.70))
        rows = []                                               # a deep pointed hood with nothing to see inside
        for j in range(34):
            u = j / 33
            q = max(0.004, math.sqrt(max(0.0, 1 - u ** 2.5)))
            row = []
            for i in range(72):
                a = 2 * math.pi * i / 72
                up = max(0.0, S(a))
                row.append((C(a) * 0.128 * q * (1 - 0.14 * up ** 3), -0.112 - 0.050 * up ** 1.5 * (1 - u) + 0.275 * u, 0.140 - 0.045 * u + S(a) * (0.172 + 0.030 * up ** 4) * q))
            rows.append(row)
        D.loft("y_hoodm", rows, self.cl, h, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.009
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0, matrix=tr((0, -0.004, 0.128)) @ Matrix.Diagonal((0.110, 0.092, 0.140, 1)))
        D.obj("y_voidm", bm, D.mat("y_void", (0.003, 0.003, 0.003), 1.0), h)
        glove = self.tack
        for s in (-1, 1):                                       # sleeves to the reins, boots down the sides
            f = D.bez([Vector((s * 0.185, -0.02, 0.56)), Vector((s * 0.262, -0.10, 0.34)), Vector((s * 0.165, -0.30, 0.235)), Vector((s * 0.075, -0.420, 0.235))], 24)
            rr = []
            for i, c in enumerate(f):
                t = (f[min(24, i + 1)] - f[max(0, i - 1)]).normalized()
                a_ = t.cross(Vector((0.2, 0, 1))).normalized()
                b_ = t.cross(a_)
                q = (0.074 - 0.012 * i / 24) * min(1, 0.45 + i / 4) * (1 + 0.04 * math.sin(i * 1.7))
                rr.append([c + a_ * C(k) * q + b_ * S(k) * q for k in [2 * math.pi * j / 26 for j in range(26)]])
            D.loft("y_sleevem", rr, self.cl, r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0, matrix=tr((s * 0.062, -0.450, 0.232)) @ rot(0.3, 4, "X") @ Matrix.Diagonal((0.030, 0.052, 0.040, 1)))
            D.obj("y_glovem", bm, glove, r)
            D.tube("y_legm", [Vector((s * 0.20, -0.05, 0.02)), Vector((s * 0.325, -0.18, -0.16)), Vector((s * 0.345, -0.12, -0.44)), Vector((s * 0.340, -0.06, -0.66))], 0.075, self.cl, r)
            D.tube("y_bootm", [Vector((s * 0.342, -0.10, -0.50)), Vector((s * 0.340, -0.06, -0.72)), Vector((s * 0.340, -0.085, -0.785)), Vector((s * 0.345, -0.21, -0.80))], 0.052, self.tack, r)
        self.reins = []
        for s in (-1, 1):
            cu = bpy.data.curves.new("y_rein", "CURVE")
            cu.dimensions, cu.bevel_depth = "3D", 0.0075
            q = cu.splines.new("POLY")
            q.points.add(14)
            cu.materials.append(self.tack)
            o = bpy.data.objects.new("y_rein", cu)
            sc.collection.objects.link(o)
            self.reins.append((s, q))
        self.band = []
        for k in range(3):                                      # bridle: over the nose, over the brow, down the cheek
            cu = bpy.data.curves.new("y_bridle", "CURVE")
            cu.dimensions, cu.bevel_depth = "3D", 0.0085
            q = cu.splines.new("POLY")
            q.points.add(27)
            q.use_cyclic_u = True
            cu.materials.append(self.tack if k else self.gold)
            o = bpy.data.objects.new("y_bridle", cu)
            sc.collection.objects.link(o)
            self.band.append(q)

    def dress(self, coat, cloak):
        self.mm["horse_coat"].default_value = (*coat, 1)
        self.mm["horse_hair"].default_value = (*[0.75 * q for q in coat], 1)
        self.mm["hoof"].default_value = (*[0.45 * q + 0.02 for q in coat], 1)
        self.ce[1].color, self.ce[0].color = (*cloak, 1), (*[0.55 * q for q in cloak], 1)

    def pose(self, x=0, y=-500, heading=0.0, step=0.0, t=0.0, canter=0.0, nod=0.0, look=0.0, z=0.0, s=1.08, wind=0.0):
        """step: metres gone. A walk moves the legs one after the other; a canter in one roll."""
        P = self.base.copy()
        st = 1.75 * (1 - canter) + 3.1 * canter
        ph = 2 * math.pi * step / st
        amp = 0.36 * (1 - canter) + 0.52 * canter
        pit = canter * 0.055 * math.sin(ph + 0.6)
        hv = []
        for (hip, kn, pa, w, lo, pz, front), off, ofc in zip(self.leg, (0.25, 0.75, 0.0, 0.5), (0.62, 0.45, 0.12, 0.0)):
            a = ph + 2 * math.pi * (off * (1 - canter) + ofc * canter)
            up = amp * math.sin(a)                              # + is forward
            fold = (0.95 if front else 0.75) * (0.7 + 0.6 * canter) * max(0.0, math.cos(a)) ** 1.5
            bend = -fold if front else fold * 0.8               # knees fold back, hocks fold too, the other way at the top
            if not front:
                up += 0.18 * max(0.0, math.cos(a))
                bend = -fold * 0.75
            ry = lambda g: np.array(((C(g), 0, S(g)), (0, 1, 0), (-S(g), 0, C(g))))    # noqa: E731  (+ brings the front down)
            A, K, F_ = ry(-up), ry(-bend), ry(-bend * 0.55)
            W = w[:, None]
            q = P
            q3 = (q - pa) @ F_.T + pa
            q = q + (q3 - q) * (pz[:, None] * W)
            q2 = (q - kn) @ K.T + kn
            q = q + (q2 - q) * (lo[:, None] * W)
            q1 = (q - hip) @ A.T + hip
            P = P + (q1 - P) * W if False else self.base * 0 + P + (q1 - P) * W
            hv.append((hip, kn, pa, A, K, F_))
        self.h.rest = P
        bob = 0.016 * abs(math.sin(ph)) * (1 - canter) + canter * 0.075 * math.sin(ph + 1.9)
        self.h.pose(x, y, heading, neck=2 + 3.0 * math.sin(2 * ph) * (1 - canter) - 5 * canter * math.sin(ph + 0.9), nod=5 + nod, yaw=look, t=t + step * 1.2, z=z + bob, s=s)
        self.h.rest = self.base
        for o, (fx, fy), (hip, kn, pa, A, K, F_) in zip(self.hoof, HS.HOOF, hv):
            M = np.eye(4)                                       # the same three turns for the hoof
            for piv, R_ in ((pa, F_), (kn, K), (hip, A)):
                T_ = np.eye(4)
                T_[:3, :3], T_[:3, 3] = R_, piv - R_ @ piv
                M = T_ @ M
            Q = np.array(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1.0)))       # (forward, side, up) to (x, -y, z)
            o.matrix_basis = Matrix((Q @ M @ np.linalg.inv(Q)).tolist())
        M = tr((x, y, z + bob)) @ rot(math.radians(heading), 4, "Z") @ Matrix.Scale(s, 4)
        self.root.matrix_world = M @ tr((0, -0.05, 1.475 + 0.012 * math.sin(2 * ph))) @ rot(-0.05 + pit, 4, "X")
        self.head.rotation_euler = (0.10 + 0.03 * math.sin(2 * ph), 0, math.radians(look))
        v = self.cr.copy()                                      # the cloak blows back
        k = np.clip((0.35 - v[:, 2]) / 0.77, 0, 1) ** 1.4 * np.clip(v[:, 1] / 0.25 + 0.35, 0, 1)
        fl = np.sin(v[:, 0] * 9 + v[:, 2] * 7 - t * 9) * 0.5 + np.sin(v[:, 0] * 15 - t * 13 + v[:, 2] * 11) * 0.3
        v[:, 1] += k * (0.75 * wind + 0.09 * wind * fl)
        v[:, 2] += k * (0.42 * wind + 0.10 * wind * fl)
        v[:, 0] += k * 0.10 * wind * np.sin(v[:, 2] * 10 - t * 8)
        self.cape.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.cape.data.update()
        hd = self.h
        p1 = np.array(HS.R["neck"][1])
        # reins and bridle follow the head: rebuild its turn from two marks
        ry = lambda a_: Matrix.Rotation(a_, 4, "X")    # noqa: E731
        N = tr((0, 0, 0))
        nk, nd = 2 + 3.0 * math.sin(2 * ph) * (1 - canter) - 5 * canter * math.sin(ph + 0.9), 5 + nod
        tt = t + step * 1.2
        p0 = np.array(HS.R["neck"][0])
        q_ = lambda p: Vector((p[1], -p[0], p[2]))    # noqa: E731
        A_ = rot(math.radians(look * 0.55), 4, "Z") @ rot(math.radians(nk + 0.6 * math.sin(tt * 1.1)), 4, "X")
        B_ = rot(math.radians(look * 0.45), 4, "Z") @ rot(math.radians(nd + 0.5 * math.sin(tt * 0.9 + 1)), 4, "X")
        HM = M @ tr(q_(p0)) @ A_ @ tr(q_(p1) - q_(p0)) @ B_ @ tr(-q_(p1))
        self.hm = HM
        for s_, q in self.reins:
            a0 = HM @ q_((1.300, s_ * 0.066, 1.395))
            a1 = self.root.matrix_world @ Vector((s_ * 0.062, -0.470, 0.215))
            for i, p in enumerate(q.points):
                u = i / 14
                c = a0.lerp(a1, u) + Vector((0, 0, -0.10 * math.sin(math.pi * u)))
                sd = M.to_3x3() @ Vector((s_, 0, 0))
                p.co = (*(c + sd * 0.07 * math.sin(math.pi * u) ** 0.7), 1)
        for q, (ca, cb, wa, up_) in zip(self.band, (((1.250, 0, 1.462), (0.70, 0, 0.72), 0.069, 0.100), ((1.030, 0, 1.690), (0.52, 0, 0.86), 0.090, 0.128), ((1.150, 0, 1.560), (-0.72, 0, 0.70), 0.079, 0.118))):
            for i, p in enumerate(q.points):
                a = 2 * math.pi * i / 28
                c = np.array(ca) + np.array((0, 1, 0)) * C(a) * wa + np.array(cb) / np.linalg.norm(cb) * S(a) * up_
                p.co = (*(HM @ q_(c)), 1) if y > -400 else (0, -500, 0, 1)


# ---------------------------------------------------------------- Baba Yaga
class Yaga:
    """She sits: a big old shape in a shawl and a red scarf, long hands, a face that can talk, smile and close its eyes."""

    def __init__(self, sc, RM):
        import iceland as I
        self.q, self.v, me = load("crone")
        sk = D.mat("y_skin", (0.390, 0.265, 0.185), 0.50, (0.300, 0.185, 0.125), 55, 0.16)
        nt = sk.node_tree
        b = nt.nodes["Principled BSDF"]
        at, sp, m1, m2 = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
        at.layer_name, m1.data_type, m2.data_type = "map", "RGBA", "RGBA"
        src = b.inputs["Base Color"].links[0].from_socket
        nt.links.new(at.outputs["Color"], sp.inputs[0]), nt.links.new(sp.outputs["Green"], m1.inputs["Factor"]), nt.links.new(sp.outputs["Red"], m2.inputs["Factor"])
        nt.links.new(src, m1.inputs["A"]), nt.links.new(m1.outputs["Result"], m2.inputs["A"]), nt.links.new(m2.outputs["Result"], b.inputs["Base Color"])
        m1.inputs["B"].default_value, m2.inputs["B"].default_value = (0.330, 0.105, 0.070, 1), (0.045, 0.018, 0.012, 1)
        b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Radius"].default_value = 0.12, (0.006, 0.002, 0.001)
        me.materials.append(sk)
        c = self.q["c"].astype(float)
        cl = me.color_attributes.new("map", "FLOAT_COLOR", "POINT")
        cl.data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).ravel())
        shawl = D.mat("y_shawl", (0.070, 0.066, 0.058), 0.98, (0.036, 0.036, 0.034), 40, 0.8)
        dress = D.mat("y_dress", (0.150, 0.034, 0.028), 0.95, (0.080, 0.020, 0.018), 30, 0.5)
        scarf = _pattern(D.mat("y_scarf", (0.270, 0.024, 0.020), 0.92, (0.190, 0.016, 0.015), 9, 0.3))
        hair = D.mat("y_hair", (0.400, 0.400, 0.400), 0.5, (0.230, 0.230, 0.235), 60)
        nail = D.mat("y_nail", (0.225, 0.190, 0.120), 0.35, (0.130, 0.105, 0.065), 30)
        iron = _metal(D.mat("y_tooth", (0.300, 0.285, 0.265), 0.36, (0.150, 0.115, 0.090), 90, 0.3), 0.75)
        r = self.root = H.empty("yaga")                         # origin: the bench under her, she looks to -Y
        rows, n = [], 130
        prof = [(-0.10, 0.46, 0.36, 0.02, 0.022), (0.12, 0.450, 0.340, 0.02, 0.018), (0.34, 0.415, 0.300, 0.02, 0.012), (0.54, 0.375, 0.255, 0.03, 0.009), (0.68, 0.300, 0.215, 0.030, 0.006), (0.775, 0.195, 0.165, 0.010, 0.004), (0.835, 0.105, 0.105, -0.010, 0.002)]
        for j in range(60):
            z = -0.10 + 0.935 * j / 59
            w, d, yc, fo = D.interp(prof, z)
            hump = 0.075 * math.exp(-((z - 0.66) / 0.13) ** 2)
            row = []
            for i in range(n):
                a = 2 * math.pi * i / n
                f = fo * (math.sin(a * 13 + 2 * noise.noise((a, z * 1.4, 5))) + noise.noise((C(a) * 3, S(a) * 3, z * 1.2)))
                row.append((C(a) * (w + f), yc + S(a) * (d + f) + hump * max(0, S(a)), z))
            rows.append(row)
        D.loft("y_dressm", rows, dress, r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        rows = []                                               # the shawl, crossed over her chest, a fringe at the hem
        for j in range(40):
            k = j / 39
            row = []
            for i in range(n + 1):
                a = -math.pi / 2 + 0.10 + (2 * math.pi - 0.20) * i / n
                fr = max(0.0, -S(a))
                z = (0.36 - 0.16 * fr + 0.05 * math.sin(a * 3)) * (1 - k) + 0.845 * k
                w, d, yc, _ = D.interp(prof, z)
                f = 0.020 + 0.012 * noise.noise((C(a) * 2.6, S(a) * 2.6, z * 2)) + 0.007 * math.sin(a * 17 + 3 * noise.noise((a, z * 3, 9))) * (1 - k)
                hump = 0.075 * math.exp(-((z - 0.66) / 0.13) ** 2)
                row.append((C(a) * (w + f), yc + S(a) * (d + f) + hump * max(0, S(a)), z))
            rows.append(row)
        D.loft("y_shawlm", rows, shawl, r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.010
        cu = bpy.data.curves.new("y_fringe", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", 0.0028
        rr = random.Random(5)
        for i in range(0, n + 1, 1):
            q = Vector(rows[0][i])
            o_ = Vector((q.x, q.y - 0.02, 0)).normalized()
            s = cu.splines.new("POLY")
            s.points.add(3)
            for k in range(4):
                s.points[k].co = (*(q + o_ * 0.008 + Vector((rr.gauss(0, 0.003) * k, rr.gauss(0, 0.003) * k, -0.026 * k))), 1)
        cu.materials.append(shawl)
        o = bpy.data.objects.new("y_fringe", cu)
        sc.collection.objects.link(o)
        o.parent = r
        # head
        self.nk = Vector((0, -0.085, 0.845))
        h = self.head = H.empty("y_head", r, self.nk)
        self.hc = hc = Vector((0, -0.045, 0.165))
        self.f = bpy.data.objects.new("y_face", me)
        self.f.parent, self.f.location, self.f.scale = h, hc, (1.12,) * 3
        sc.collection.objects.link(self.f)
        self.me = me
        g = H.empty("y_headg", h, hc)
        g.scale = (1.12,) * 3
        wh = D.mat("y_eyew", (0.520, 0.470, 0.380), 0.10, (0.430, 0.360, 0.270), 60)
        ir, _ = V.emit("y_iris", (0.95, 0.52, 0.10), 0.06)
        ir.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.21, 0.035, 1)
        ir.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.08
        bk = D.mat("y_pupil", (0.002, 0.002, 0.002), 0.06)
        self.eyes = []
        for s in (-1, 1):
            e = H.empty("y_eye", g, (s * 0.0300, -0.0735, 0.0070))
            for nm, y_, rad, q in (("y_eyeb", 0, (0.0134,) * 3, wh), ("y_irisb", -0.0100, (0.0066, 0.0044, 0.0066), ir), ("y_pupilb", -0.0122, (0.0027, 0.0030, 0.0027), bk)):
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=26, v_segments=16, radius=1.0, matrix=tr((0, y_, 0)) @ Matrix.Diagonal((*rad, 1)))
                D.obj(nm, bm, q, e)
            self.eyes.append(e)
        self.teeth = H.empty("y_teeth", g)
        for i in range(6):
            a = (i - 2.5) / 2.5
            if i == 4:
                continue
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0, matrix=tr((0.0160 * S(a * 1.1), -0.0850 + 0.012 * (1 - C(a * 1.1)), -0.0660)) @ Matrix.Diagonal((0.0030, 0.0028, 0.0062, 1)))
            D.obj("y_toothm", bm, iron, self.teeth)
        # the scarf: soft cloth over the skull, folds that run back to the knot under her chin
        rows = []
        for i in range(60):
            p = math.radians(2 + 150 * i / 59)
            k = min(1, max(0, (p - 0.72) / 0.60))
            am = math.pi - (math.pi - math.radians(122)) * k * k * (3 - 2 * k)
            row = []
            for j in range(110):
                u = -1 + 2 * j / 109
                a = u * am
                r_ = math.sin(min(p, 2.2)) + max(0, p - 2.2) * 0.50
                fo = 0.0045 * math.sin(abs(a) * 7 + p * 5.5) * math.sin(min(1.0, p) * 1.6) + 0.006 * noise.noise((math.sin(a) * 3, math.cos(a) * 3, p * 3 + 4))
                fo += 0.0035 * math.sin(p * 19 + 5 * abs(u)) * max(0.0, abs(u) - 0.55) / 0.45
                x, y, z = math.sin(a) * (r_ * 0.108 + fo), math.cos(a) * (r_ * 0.131 + fo) + 0.012, math.cos(p) * (0.146 + fo * 0.6)
                if p > 2.0:
                    z -= (p - 2.0) * 0.11
                front = max(0, abs(u) - 0.80) / 0.20
                y -= 0.028 * k * front ** 1.5
                if abs(u) > 0.975:
                    x, y = x * 0.955, y + 0.004                 # the hem turns under
                row.append(hc + Vector((0, 0.014, 0.004)) + Vector((x, y, z)) * 1.17)
            rows.append(row)
        D.loft("y_scarfm", rows, scarf, h, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0040
        k0 = hc + Vector((0, -0.094, -0.196))
        for s_, ln_, w_ in ((-1, 0.115, 0.020), (1, 0.145, 0.023)):   # a small flat knot with two loose ends
            rows = []
            for i in range(26):
                u = i / 25
                c = k0 + Vector((s_ * (0.012 + 0.034 * u + 0.010 * math.sin(u * 3)), -0.010 - 0.020 * math.sin(u * 2.6), -ln_ * u))
                ww = w_ * (0.35 + 0.95 * u ** 0.6)
                rows.append([c + Vector((q * ww, 0.0055 * math.sin(q * 7 + s_), -0.012 * q * s_ * u)) for q in [-1 + 2 * j / 12 for j in range(13)]])
            D.loft("y_tail", rows, scarf, h, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0040
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0, matrix=tr(k0) @ Matrix.Diagonal((0.024, 0.017, 0.018, 1)))
        for v in bm.verts:
            v.co += (v.co - k0) * 0.16 * math.sin(v.co.x * 420 + v.co.z * 260)
        D.obj("y_knot", bm, scarf, h)
        cu = bpy.data.curves.new("y_hairm", "CURVE")            # wisps that got out from under it
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0007, 0
        for _ in range(150):
            s, u = rr.choice((-1, 1)), rr.random()
            p0 = hc + Vector((s * (0.030 + 0.056 * u), -0.084 + 0.050 * u, 0.098 - 0.050 * u))
            q = [p0, p0 + Vector((s * 0.012, -0.014, -0.020)), hc + Vector((s * (0.083 + 0.012 * rr.random()), -0.074 + 0.018 * rr.random(), 0.005 - 0.03 * u)), hc + Vector((s * (0.080 + 0.026 * rr.random()), -0.076 + 0.03 * rr.random(), -0.05 - 0.12 * rr.random()))]
            f = D.bez(q, 10)
            sp_ = cu.splines.new("POLY")
            sp_.points.add(10)
            for i, c_ in enumerate(f):
                sp_.points[i].co = (*c_, 1)
        cu.materials.append(hair)
        o = bpy.data.objects.new("y_hairm", cu)
        o.parent = h
        sc.collection.objects.link(o)
        self.skin, self.dress, self.nail = sk2(sk), dress, nail
        self.arms = [LongArm(s, dict(skin=self.skin, cloth=dress, hair=hair)) for s in (-1, 1)]

    def face(self, jaw=0.0, smile=0.0, lids=0.0, look=(0.0, 0.0)):
        """jaw 0..1, smile 0..1, lids 0 open .. 1 shut, look: eyes (side, up) in radians."""
        P, q = self.v.copy(), self.q
        a = np.radians(15) * jaw * q["j"].astype(float)
        y, z = P[:, 1].copy(), P[:, 2] + 0.02
        P[:, 1], P[:, 2] = y * np.cos(a) - z * np.sin(a), -0.02 + y * np.sin(a) + z * np.cos(a)
        P += smile * q["sm"].astype(float)
        l = q["l"].astype(float) * (lids * np.radians(38) + 0.0)
        y, z = P[:, 1] + 0.0735, P[:, 2] - 0.007
        P[:, 1], P[:, 2] = -0.0735 + y * np.cos(l) - z * np.sin(l), 0.007 + y * np.sin(l) + z * np.cos(l)
        self.me.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.me.update()
        for e in self.eyes:
            e.rotation_euler = (look[1], 0, look[0])

    def pose(self, x=0, y=-500, z=0, heading=0.0, lean=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), palms=(None, None), fingers=(None, None), s=1.22, off=()):
        M = tr((x, y, z)) @ rot(math.radians(heading), 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(s, 4)
        self.root.matrix_world = M
        self.head.rotation_euler = (nod, tilt, turn)
        R = M.to_3x3().normalized()
        for i, a in enumerate(self.arms):
            s_ = (-1, 1)[i]
            sh = M @ Vector((s_ * 0.265, -0.045, 0.665))
            w = Vector(hands[i]) if hands[i] is not None else sh + R @ Vector((s_ * 0.05, -0.12, -0.54))
            if i in off:                                        # this arm is played by another hand
                a.reach(Vector((0, -500, -80)), Vector((0, -500, -80.5)), Vector((0, 1, 0)))
                continue
            a.reach(sh, w, R @ Vector((s_ * 0.9, 0.35, -0.45)), palm=Vector(palms[i]) if palms[i] is not None else Vector((0, 0, -1)), fingers=Vector(fingers[i]) if fingers[i] is not None else None)


class LongArm(H.Arm):
    """The Boo Hag's arm, a size bigger."""
    K = 1.38

    def reach(self, sh, wr, hint, palm=Vector((0, -1, 0)), fingers=None):
        A = H.A * self.K
        v = wr - sh
        L = min(v.length, 2 * A - 0.004)
        v = v.normalized()
        wr = sh + v * L
        k = math.sqrt(max(1e-6, A * A - L * L / 4))
        hp = hint - v * hint.dot(v)
        el = sh + v * L / 2 + hp.normalized() * k
        s = Matrix.Scale(self.K, 4)
        self.u.matrix_world = self._frame(sh, el - sh, hp) @ s
        self.f.matrix_world = self._frame(el, wr - el, hp) @ s
        self.h.matrix_world = self._frame(wr, fingers or (wr - el), palm) @ s
        self.wrist = wr


def sk2(m):
    q = m.copy()                                                # the hands: the same skin without the face's map
    nt = q.node_tree
    b = nt.nodes["Principled BSDF"]
    rp = next(n for n in nt.nodes if n.type == "VALTORGB")
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    return q


def _pattern(m):
    """Small roses on the scarf: gold and black dots in the red."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    for sc_, r0, r1, col in ((34, 0.27, 0.31, (0.022, 0.030, 0.022, 1)), (34, 0.19, 0.22, (0.520, 0.330, 0.105, 1)), (34, 0.09, 0.12, (0.240, 0.020, 0.018, 1))):
        vo, mr, mx = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
        vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = sc_, 0.35
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = r0, r1, 1.0, 0.0
        mx.data_type = "RGBA"
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]), nt.links.new(vo.outputs["Distance"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
        nt.links.new(src, mx.inputs["A"])
        mx.inputs["B"].default_value = col
        src = mx.outputs["Result"]
    nt.links.new(src, b.inputs["Base Color"])
    return m


def fading(m, z0, z1):
    """Skin that thins out to nothing down the arm (object space, z0 gone, z1 solid)."""
    q = m.copy()
    nt = q.node_tree
    b = nt.nodes["Principled BSDF"]
    tc, sx, mr, no, ad = next(n for n in nt.nodes if n.type == "TEX_COORD"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMath")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = z0, z1
    no.inputs["Scale"].default_value = 30
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.05
    nt.links.new(tc.outputs["Object"], sx.inputs[0]), nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    nt.links.new(no.outputs["Fac"], ad.inputs[0]), nt.links.new(sx.outputs["Z"], ad.inputs[2]), nt.links.new(ad.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
    return q


# ---------------------------------------------------------------- her room
TZ, TY0, TY1 = 0.80, -0.62, 0.42                               # the table: top, near edge, far edge
QX, QY = -0.44, -0.12                                          # the quern on it


def inside(rng, sc, m):
    """She sits at the far side of the table, the stove fills the wall behind her, one small window on the right."""
    L_, F_, W_, E_ = m["r_log"], m["floor"], m["r_wood"], m["r_end"]
    HO.logwall("yr_far", (X - 2.1, 2.55), (X + 2.1, 2.55), 16, L_, m["r_clay"], seed=1)
    HO.logwall("yr_left", (X - 2.1, -2.6), (X - 2.1, 2.6), 16, L_, m["r_clay"], seed=40)
    HO.logwall("yr_right", (X + 2.1, -2.6), (X + 2.1, 2.6), 16, L_, m["r_clay"], [(3.35, 4.15, 1.02, 1.72)], seed=80)
    HO.logwall("yr_near", (X - 2.1, -2.6), (X + 2.1, -2.6), 16, L_, m["r_clay"], seed=120)
    slabs("yr_floor", [(tr((X - 2.1 + 0.21 * k, 0, -0.03)), (0.204, 5.4, 0.06)) for k in range(21)], F_, None, 0.003, 4)
    slabs("yr_ceil", [(tr((X, -2.5 + 0.32 * k, 2.52)), (4.4, 0.31, 0.05)) for k in range(17)], W_, None, 0.003, 5)
    for y in (-1.3, 0.55, 2.0):
        HO.log("yr_beam", (X - 2.2, y, 2.39), (X + 2.2, y, 2.39), 0.095, L_, 200 + y)
    # the stove: whitewashed clay, a black mouth with fire in it, a shelf to sleep on
    wsh = D.mat("yr_wash", (0.430, 0.385, 0.320), 0.95, (0.270, 0.230, 0.180), 6, 0.6)
    soot = D.mat("yr_soot", (0.012, 0.010, 0.009), 1.0)

    def block(name, x0, x1, y0, y1, z0, z1, q=0.05):
        o = V.box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), wsh, q)
        o.modifiers["b"].segments = 5
        return o
    sx0, sx1, sy = X - 1.95, X + 0.35, 1.42
    mx, mw, mz0, mz1 = X - 0.98, 0.36, 0.92, 1.42              # the mouth
    block("yr_stove", sx0, sx1, sy, 2.45, 0.0, mz0), block("yr_stove", sx0, mx - mw, sy, 2.45, mz0 - 0.03, 1.80), block("yr_stove", mx + mw, sx1, sy, 2.45, mz0 - 0.03, 1.80)
    block("yr_stove", sx0, sx1, sy - 0.02, 2.45, mz1 + 0.06, 1.82), block("yr_stove", sx0 + 0.5, sx1 - 0.75, sy + 0.18, 2.45, 1.78, 2.5), block("yr_stove", sx0 - 0.02, sx1 + 0.03, sy - 0.10, sy + 0.2, mz0 - 0.09, mz0 - 0.005, 0.03)
    slabs("yr_soot", [(tr((mx, 2.40, 1.2)), (2 * mw + 0.1, 0.04, 0.7)), (tr((mx, 1.95, mz1 + 0.055)), (2 * mw + 0.02, 0.95, 0.02)), (tr((mx - mw + 0.004, 1.95, 1.2)), (0.01, 0.94, 0.62)), (tr((mx + mw - 0.004, 1.95, 1.2)), (0.01, 0.94, 0.62))], soot)
    bm = bmesh.new()                                            # an arch over the mouth
    for j in range(2):
        for i in range(25):
            a = math.pi * i / 24
            bm.verts.new((mx + mw * C(a), sy - 0.012 + 0.10 * j, mz1 - 0.14 + 0.20 * S(a)))
            bm.verts.new((mx + (mw + 0.09) * C(a), sy - 0.012 + 0.10 * j, mz1 - 0.14 + 0.32 * S(a)))
    bm.verts.ensure_lookup_table()
    for i in range(24):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3
        bm.faces.new([bm.verts[q] for q in (a, b, d, c)]), bm.faces.new([bm.verts[q] for q in (a, c, 50 + c, 50 + a)])
    D.obj("yr_arch", bm, wsh, None)
    fire = []
    lm = D.mat("yr_char", (0.022, 0.018, 0.015), 0.95, (0.10, 0.045, 0.02), 12, 0.8)
    for k in range(4):
        HO.log("yr_fuel", (mx - 0.24 + 0.05 * k, 1.72 + 0.10 * k, 0.965 + 0.02 * (k % 2)), (mx + 0.22 - 0.04 * k, 1.84 + 0.05 * k, 0.99 + 0.05 * (k % 2)), 0.036, lm, 400 + k)
    for k in range(9):                                          # flames: thin tongues that lick
        q, bb = V.emit(f"yr_flame{k}", (1.0, 0.34, 0.05), 5.0)
        rows = []
        for j in range(12):
            u = j / 11
            w = 0.042 * math.sin(math.pi * min(1, 0.18 + 0.82 * u)) * (1 - 0.35 * u) + 0.0008
            rows.append([(C(a) * w + 0.018 * math.sin(u * 4 + k) * u, S(a) * w * 0.5, 0.26 * u) for a in [2 * math.pi * i / 10 for i in range(10)]])
        o = D.loft("yr_flame", rows, q, None)
        o.location = (mx - 0.20 + 0.05 * k, 1.80 + 0.05 * math.sin(k * 2.2), 0.985)
        o.visible_shadow = False
        fire.append((o, bb.inputs["Emission Strength"]))
    # the table and what stands on it
    slabs("yr_table", [(tr((X, TY0 + 0.13 + 0.26 * k, TZ - 0.03)), (2.15, 0.252, 0.06)) for k in range(4)], W_, None, 0.003, 9)
    for sx in (-1, 1):
        for y in (TY0 + 0.12, TY1 - 0.12):
            V.box("yr_tleg", (X + sx * 0.92, y, TZ / 2 - 0.03), (0.09, 0.09, TZ - 0.06), W_, 0.01)
    HO.log("yr_bench", (X - 0.75, 0.80, 0.42), (X + 0.75, 0.80, 0.42), 0.10, L_, 410)
    st = D.mat("yr_stone", (0.250, 0.235, 0.210), 0.92, (0.150, 0.140, 0.125), 18, 0.9)
    ring = lambda cx, cy, p, n=56: [[(cx + C(t) * r_ * (1 + 0.012 * noise.noise((C(t) * 3, S(t) * 3, zz * 9))), cy + S(t) * r_ * (1 + 0.012 * noise.noise((C(t) * 3 + 5, S(t) * 3, zz * 9))), zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r_ in p]    # noqa: E731
    D.loft("yr_mill", ring(X + QX, QY, [(TZ, 0.10), (TZ + 0.001, 0.205), (TZ + 0.075, 0.212), (TZ + 0.082, 0.200), (TZ + 0.083, 0.02)]), st, None)
    mill = H.empty("yr_runner", None, (X + QX, QY, TZ + 0.086))
    D.loft("yr_runnerm", ring(0, 0, [(0.0, 0.03), (0.001, 0.170), (0.008, 0.182), (0.078, 0.178), (0.094, 0.160), (0.090, 0.060), (0.072, 0.040), (0.040, 0.034), (0.030, 0.004)]), st, mill)
    D.tube("yr_crank", [Vector((0.135, 0, 0.080)), Vector((0.137, 0, 0.17)), Vector((0.135, 0, 0.245))], 0.0135, W_, mill)
    fl = D.mat("yr_flour", (0.560, 0.510, 0.420), 1.0, (0.430, 0.380, 0.300), 60, 0.6)
    rows = []                                                   # flour in a ring round the stones
    for j in range(9):
        k = j / 8
        rows.append([(X + QX + C(t) * (0.204 + 0.075 * k * (1 + 0.45 * noise.noise((C(t) * 2, S(t) * 2, 3)) + 0.40 * noise.noise((C(t) * 9, S(t) * 9, 3)))), QY + S(t) * (0.204 + 0.075 * k * (1 + 0.45 * noise.noise((C(t) * 2, S(t) * 2, 3)) + 0.40 * noise.noise((C(t) * 9, S(t) * 9, 3)))), TZ - 0.001 + 0.030 * (1 - k) ** 1.8 * (1 + 0.7 * noise.noise((C(t) * 6, S(t) * 6, k * 4))) + 0.0035 * (1 - k) * noise.noise((C(t) * 16, S(t) * 16, k * 9))) for t in [2 * math.pi * i / 90 for i in range(90)]])
    D.loft("yr_flourm", rows, fl, None, cap=False)
    wood2 = D.mat("yr_bowl", (0.215, 0.120, 0.058), 0.5, (0.120, 0.062, 0.032), 9, 0.3)
    corn = D.mat("yr_corn", (0.480, 0.320, 0.110), 0.6, (0.330, 0.200, 0.065), 120, 0.9)
    bx, by = X + QX + 0.385, QY + 0.06
    D.loft("yr_bowlm", ring(bx, by, [(TZ, 0.055), (TZ + 0.02, 0.075), (TZ + 0.075, 0.118), (TZ + 0.082, 0.114), (TZ + 0.050, 0.095), (TZ + 0.045, 0.010)]), wood2, None)
    D.loft("yr_cornm", ring(bx, by, [(TZ + 0.040, 0.092), (TZ + 0.060, 0.080), (TZ + 0.074, 0.045), (TZ + 0.078, 0.004)]), corn, None)
    cx, cy = X + 0.62, -0.18                                    # a candle in a clay dish
    D.loft("yr_dish", ring(cx, cy, [(TZ, 0.050), (TZ + 0.008, 0.072), (TZ + 0.022, 0.078), (TZ + 0.020, 0.070), (TZ + 0.012, 0.020)]), wood2, None)
    wax = D.mat("yr_wax", (0.620, 0.520, 0.330), 0.4, (0.520, 0.410, 0.240), 14)
    D.loft("yr_candle", ring(cx, cy, [(TZ + 0.010, 0.028), (TZ + 0.030, 0.023), (TZ + 0.155, 0.020), (TZ + 0.160, 0.012), (TZ + 0.157, 0.002)]), wax, None)
    q, bb = V.emit("yr_cflame", (1.0, 0.62, 0.22), 9.0)
    o = D.loft("yr_cflame", [[(C(a) * w, S(a) * w, z) for a in [2 * math.pi * i / 14 for i in range(14)]] for z, w in ((0, 0.001), (0.006, 0.0055), (0.016, 0.0075), (0.030, 0.0050), (0.046, 0.0006))], q, None)
    o.location, o.visible_shadow = (cx, cy, TZ + 0.163), False
    # herbs under the beams, pots on a shelf
    hb = [D.mat(f"yr_herb{k}", c, 0.95, tuple(0.55 * q_ for q_ in c), 30) for k, c in enumerate(((0.115, 0.120, 0.055), (0.190, 0.130, 0.065), (0.150, 0.075, 0.085)))]
    for k in range(11):
        me = D.tuft(rng, hb[k % 3], 34, rng.uniform(0.24, 0.38), 0.45)
        o = D.put(me, X - 1.5 + 0.30 * k + rng.gauss(0, 0.05), 0.55 + rng.choice((-0.11, 0.11)), 2.33, 1.0, rng.uniform(0, 6))
        o.rotation_euler = (math.pi + rng.gauss(0, 0.08), rng.gauss(0, 0.08), rng.uniform(0, 6))
    slabs("yr_shelf", [(tr((X + 1.22, 2.32, 1.42)), (1.45, 0.26, 0.04)), (tr((X + 1.22, 2.32, 1.90)), (1.45, 0.26, 0.04))], W_, None, 0.003, 12)
    clay = D.mat("yr_pot", (0.200, 0.095, 0.052), 0.55, (0.095, 0.046, 0.030), 8, 0.4)
    for k in range(9):
        z, s = (1.44, 1.92)[k % 2], rng.uniform(0.75, 1.15)
        D.loft("yr_potm", ring(X + 0.62 + 0.145 * k, 2.32, [(z, 0.042 * s), (z + 0.05 * s, 0.070 * s), (z + 0.10 * s, 0.064 * s), (z + 0.145 * s, 0.040 * s), (z + 0.165 * s, 0.046 * s), (z + 0.160 * s, 0.036 * s), (z + 0.10 * s, 0.004)], 30), (clay, wood2, st)[k % 3], None)
    # the window: a frame with small panes, the woods outside are only light
    wn, wb = V.emit("yr_night", (0.16, 0.34, 0.36), 0.35)
    slabs("yr_winp", [(tr((X + 2.17, 1.15, 1.37)), (0.01, 0.78, 0.68))], wn)
    slabs("yr_winf", [(tr((X + 2.07, 1.15 + dy, 1.37)), (0.09, 0.05, 0.74)) for dy in (-0.41, 0.41, 0.0)] + [(tr((X + 2.07, 1.15, z)), (0.09, 0.86, 0.05)) for z in (1.02, 1.37, 1.72)], W_, None, 0.002, 14)

    def light(name, kind, col, at, size, aim=None):
        li = bpy.data.lights.new(name, kind)
        li.color, li.energy = col, 0
        if kind == "POINT":
            li.shadow_soft_size = size
        else:
            li.size = size
        o = bpy.data.objects.new(name, li)
        o.location = at
        if aim:
            o.rotation_euler = Vector(aim).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        sc.collection.objects.link(o)
        return o
    return dict(fire=fire, mill=mill, candle=(o, bb.inputs["Emission Strength"]), night=wb.inputs["Emission Strength"], nightc=wb.inputs["Emission Color"],
                stove=light("yr_fire", "POINT", (1.0, 0.40, 0.11), (mx, 1.30, 1.18), 0.16), cl=light("yr_candl", "POINT", (1.0, 0.60, 0.25), (cx, cy, TZ + 0.21), 0.030),
                key=light("yr_key", "AREA", (1.0, 0.56, 0.24), (X - 0.95, -0.95, 1.55), 0.5, (0.85, 1.35, -0.10)), cool=light("yr_cool", "AREA", (0.40, 0.72, 0.78), (X + 1.9, 1.1, 1.5), 0.6, (-1.3, -0.7, -0.05)))


def words(slug, ids):
    """When she speaks: the words of these takes, for the mouth."""
    d = json.loads((ART / f"{slug}_vo.json").read_text())
    return [(w["s"], w["e"], len(w["w"])) for w in d["words"] if w["id"] in ids]


def talk(W, t):
    """How far the jaw is down at time t."""
    for s, e, n in W:
        if s - 0.03 <= t <= e + 0.03:
            k = max(1, round((e - s) / 0.19))
            u = (t - s) / max(0.05, e - s)
            return 0.55 * max(0.0, math.sin(math.pi * min(1, max(0, (t - s + 0.03) / (e - s + 0.06))))) ** 0.5 * (0.45 + 0.55 * abs(math.sin(math.pi * k * u)))
    return 0.0

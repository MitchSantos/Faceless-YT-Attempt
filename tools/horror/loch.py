"""A Scottish loch in grey fog at last light: a stony shore, still water, reeds, a drystone cottage with one lit window, hoofprints
that lead into the water, and the same window seen from inside."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

import detail as D
import village as V


def shore(x, y):
    """Height of the beach: water level is 0, the shore line near y = 0, land rises toward -Y."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    e = y + 0.55 * np.sin(x * 0.23 + 1) + 0.25 * np.sin(x * 0.71)
    h = np.where(e < 0, -e * 0.062 + 0.0035 * np.clip(-e - 6, 0, None) ** 1.6, -e * 0.09)
    return h + 0.012 * np.sin(x * 1.9 + y * 1.1) * np.sin(y * 1.7 - x * 0.6)


def setup(sf_scene):
    pass


def water():
    """Almost still: long slow ripples in the shading only, dark under the fog, wet edge on the stones."""
    m = bpy.data.materials.new("lochwater")
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.006, 0.018, 0.022, 1), 0.13
    b.inputs["Specular IOR Level"].default_value = 0.6
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 1.5, 1)
    n1, n2, ad = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMath")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 1.6, 3
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 7.0, 2
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.22
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.30, 0.06
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], n1.inputs["Vector"]), nt.links.new(mp.outputs["Vector"], n2.inputs["Vector"])
    nt.links.new(n2.outputs["Fac"], ad.inputs[0]), nt.links.new(n1.outputs["Fac"], ad.inputs[2])
    nt.links.new(ad.outputs[0], bp.inputs["Height"]), nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 95, 0))
    o = bpy.context.object
    o.name, o.scale = "water", (260, 200, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    return o


def beach(rng, prints):
    """Sand and stones. prints: list of (x, y, heading deg, back foot?) hoofprints, toe toward the heading."""
    wet = D.mat("sand", (0.150, 0.112, 0.074), 0.62, (0.078, 0.058, 0.040), 2.0, 0.35)
    q = wet.node_tree.nodes["Principled BSDF"]
    q.inputs["Specular IOR Level"].default_value = 0.35
    turf = D.mat("turf", (0.050, 0.055, 0.026), 0.95, (0.085, 0.070, 0.040), 1.3, 0.7)
    V.grid("beach", 260, 200, lambda u, v: ((x := -26 + 52 * u), (y := -15 + 21 * v), shore(x, y) + 0.006 * V.nz(x, y, 1.9) - 0.03 * ((np.abs(x) < 1.75) & (y > -8.2) & (y < 0.75))), wet)
    V.grid("land", 130, 90, lambda u, v: ((x := -60 + 120 * u), (y := -60 + 47.5 * v), shore(x, y) + 0.10 * V.nz(x, y, 0.35) + 0.30 * V.nz(x, y, 0.09, 4) + 0.02), turf)
    # the strip with the tracks, fine enough for every edge
    x0, x1, y0, y1, h = -1.85, 1.85, -8.4, 0.9, 0.0085
    nx, ny = int((x1 - x0) / h), int((y1 - y0) / h)
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
    r = np.random.default_rng(4)
    Z = np.zeros_like(X)
    for f, a in ((2.2, 0.007), (6, 0.0035), (15, 0.0016)):
        for _ in range(6):
            k, p = r.normal(size=2) * f * 1.5, r.uniform(0, 6.3)
            Z += a / 2.4 * np.sin(X * k[0] + Y * k[1] + p)
    for px, py, hd, _ in prints:                              # a horseshoe-shaped wall, open at the heel, a wedge in the middle
        a = math.radians(hd)
        fx, fy = math.sin(a), math.cos(a)                    # toe direction
        i0, i1 = max(0, int((py - 0.22 - y0) / h)), min(ny, int((py + 0.22 - y0) / h))
        j0, j1 = max(0, int((px - 0.22 - x0) / h)), min(nx, int((px + 0.22 - x0) / h))
        if i1 <= i0 or j1 <= j0:
            continue
        dx, dy = X[i0:i1, j0:j1] - px, Y[i0:i1, j0:j1] - py
        u, v = dx * fx + dy * fy, dx * fy - dy * fx
        rad, ang = np.hypot(u / 0.075, v / 0.066), np.arctan2(v, u)
        gone = 1 / (1 + np.exp((np.abs(ang) - 2.12) * 9))        # the wall of the hoof: a U, open at the heel, deepest at the toe
        shoe = np.exp(-(np.abs(rad - 0.90) / 0.105) ** 3) * gone * (0.75 + 0.45 * np.clip(u / 0.07, -0.4, 1))
        w = 0.030 * np.clip((0.030 - u) / 0.085, 0, 1)                # the frog: a V that points at the toe
        frog = (np.exp(-((np.abs(v) - w) / 0.0055) ** 2) + 0.45 * np.exp(-(v / 0.005) ** 2)) * (u < 0.030) * (u > -0.062)
        sole = 1 / (1 + np.exp((rad - 0.98) * 14))
        rim = np.exp(-((rad - 1.17) / 0.12) ** 2) * (0.10 + 0.90 * gone)
        Z[i0:i1, j0:j1] += -0.0035 * sole * gone - 0.022 * shoe - 0.0085 * frog * sole + 0.0042 * rim
    e = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
    Z = shore(X, Y) + Z + 0.004 - 0.05 * np.clip(1 - e / 0.22, 0, 1) ** 2
    i = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("trackbed")
    me.from_pydata(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).tolist(), [], q.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    bed = D.mat("wetsand", (0.140, 0.102, 0.066), 0.34, (0.074, 0.054, 0.037), 3.0, 0.22)
    bed.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.5
    me.materials.append(bed)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("trackbed", me))
    # stones: thousands of pebbles, fewer cobbles, some boulders; kept off the tracks
    cols = [D.mat(f"peb{k}", c, 0.55, tuple(v * 0.55 for v in c), 9, 0.4) for k, c in
            enumerate(((0.15, 0.145, 0.14), (0.085, 0.088, 0.092), (0.17, 0.140, 0.110), (0.060, 0.058, 0.060)))]
    M = [D.rock_mesh(rng, cols[k % 4], f) for k, f in enumerate((0.55, 0.45, 0.62, 0.50, 0.40, 0.58, 0.52, 0.48))]
    lots = [[] for _ in M]
    for _ in range(15000):
        x, y = rng.gauss(0, 7.5), rng.uniform(-10.5, 1.3)
        band = noise.noise((x * 0.22, y * 0.75, 3)) + 0.25 * math.sin(y * 1.1)
        off = abs(x - 0.05 * y) < 0.85 and y > -8.4
        if off and rng.random() < 0.985 or band < -0.02 and rng.random() < 0.80:
            continue
        sz = min(0.16, 0.010 + rng.expovariate(1 / 0.022)) * (0.35 if off else 1)
        lots[rng.randrange(8)].append((x, y, float(shore(x, y)) + sz * 0.16, sz, rng.uniform(0, 6.3), rng.uniform(-0.3, 0.3)))
    for me, sp in zip(M, lots):
        D.merged("pebbles", me, sp)
    big = [D.rock_mesh(random.Random(70 + k), cols[k % 2], 0.62) for k in range(4)]
    for x, y, sz in ((-3.4, 0.7, 0.55), (-4.6, 1.9, 0.75), (4.9, 1.2, 0.62), (6.6, -0.4, 0.9), (-7.4, -1.8, 0.8), (3.3, 2.6, 0.40), (-2.6, 2.4, 0.30), (8.8, 2.2, 0.85)):
        D.put(rng.choice(big), x, y, float(shore(x, y)) + sz * 0.10, sz, rng.uniform(0, 6))
    # weed the water left behind, driftwood
    weed = D.mat("weed", (0.020, 0.022, 0.010), 0.35, (0.035, 0.026, 0.012), 8)
    bm = bmesh.new()
    for _ in range(420):
        x = rng.gauss(0, 7)
        if abs(x) < 0.9:
            continue
        y = -0.55 * math.sin(x * 0.23 + 1) - 0.25 * math.sin(x * 0.71) - rng.uniform(0.05, 0.55)
        a, L = rng.uniform(0, 6.3), rng.uniform(0.06, 0.24)
        prev = None
        for k in range(6):
            u = k / 5
            px, py = x + math.cos(a + u * 1.2) * L * u, y + math.sin(a + u * 1.2) * L * u
            w = 0.010 * (1 - 0.7 * u)
            c = Vector((px, py, float(shore(px, py)) + 0.012))
            cur = (bm.verts.new(c + Vector((-w * math.sin(a), w * math.cos(a), 0))), bm.verts.new(c - Vector((-w * math.sin(a), w * math.cos(a), 0))))
            if prev:
                bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            prev = cur
    D.obj("weed", bm, weed)
    wood = D.mat("drift", (0.20, 0.18, 0.155), 0.9, (0.11, 0.098, 0.085), 14, 0.9)
    D.tube("drift", [Vector((2.3, -1.3, 0.16)), Vector((3.0, -1.05, 0.13)), Vector((3.9, -1.25, 0.24)), Vector((4.5, -1.1, 0.45))], 0.055, wood, None)
    D.tube("drift", [Vector((3.4, -1.1, 0.17)), Vector((3.7, -0.8, 0.42)), Vector((3.85, -0.75, 0.62))], 0.026, wood, None)


def reeds(rng, spots):
    m = D.mat("reed", (0.200, 0.155, 0.070), 0.8, (0.095, 0.088, 0.040), 3)
    head = D.mat("reedhead", (0.055, 0.036, 0.022), 0.95, (0.030, 0.020, 0.014), 30, 0.5)
    bm = bmesh.new()
    for cx, cy, n, sp in spots:
        for _ in range(n):
            x, y = cx + rng.gauss(0, sp), cy + rng.gauss(0, sp * 0.55)
            z0, h = min(0.0, float(shore(x, y))), rng.uniform(0.9, 1.9)
            a, lean = rng.uniform(0, 6.3), rng.uniform(0.02, 0.22) * h
            prev, w0 = None, rng.uniform(0.003, 0.006)
            b = rng.uniform(0, 3.14)
            for k in range(7):
                u = k / 6
                c = Vector((x + math.cos(a) * lean * u ** 2.2, y + math.sin(a) * lean * u ** 2.2, z0 + h * u - 0.12 * lean * u ** 3))
                w = Vector((math.cos(b), math.sin(b), 0)) * w0 * (1 - 0.8 * u)
                cur = (bm.verts.new(c - w), bm.verts.new(c + w))
                if prev:
                    bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
                prev = cur
            if rng.random() < 0.12:
                t = D.loft("reedhead", [[(c.x + math.cos(q) * r, c.y + math.sin(q) * r, c.z + z) for q in [2 * math.pi * i / 8 for i in range(8)]]
                                        for z, r in ((-0.10, 0.003), (-0.09, 0.010), (0.0, 0.011), (0.02, 0.003))], head, None)
                t.name = "reedhead"
    D.obj("reeds", bm, m, shade=False)


def hills(rng):
    m = D.mat("hill", (0.060, 0.052, 0.050), 1.0, (0.034, 0.045, 0.034), 0.05)
    for k, (y, h, sx, ph) in enumerate(((150, 30, 0.021, 0.3), (190, 52, 0.013, 2.0), (120, 9, 0.045, 4.1))):
        def f(u, v, y=y, h=h, sx=sx, ph=ph):
            x = -230 + 460 * u
            r = 0.45 + 0.30 * np.sin(x * sx + ph) + 0.18 * np.sin(x * sx * 2.7 + ph * 2) + 0.07 * V.nz(x, x * 0, 0.09, k)
            return x, y + 30 * v, h * np.clip(r, 0, None) * np.sin(np.clip(v, 0, 1) * math.pi / 2) - 0.5
        V.grid("hill", 220, 12, f, m)


def cottage(x, y, rot, rng, lit=True):
    """Low, thick, rounded at the corners: drystone walls laid stone by stone, thatch tied down with ropes and weights."""
    st = [D.mat(f"cst{k}", c, 0.95, tuple(q * 0.5 for q in c), 6, 0.8) for k, c in enumerate(((0.17, 0.165, 0.155), (0.12, 0.12, 0.118), (0.15, 0.135, 0.115)))]
    tha = D.mat("cthatch", (0.135, 0.112, 0.074), 1.0, (0.058, 0.052, 0.036), 18, 1.0)
    rop = D.mat("crope", (0.13, 0.105, 0.065), 0.95, (0.07, 0.056, 0.036), 30, 0.7)
    tim = D.mat("ctimber", (0.060, 0.046, 0.034), 0.9, (0.030, 0.023, 0.018), 7, 0.7)
    win, b = V.emit("cwindow", (1.0, 0.56, 0.22), 3.2 if lit else 0.0)
    e = bpy.data.objects.new("cottage", None)
    z0 = float(shore(x, y)) - 0.05
    e.location, e.rotation_euler = (x, y, z0), (0, 0, rot)
    bpy.context.scene.collection.objects.link(e)
    W, L, H, R = 2.1, 4.3, 1.85, 0.7                          # half depth, half length, wall height, corner radius
    core = []
    for z in (0, H):
        row = []
        for i in range(80):
            row.append(_rrect(i / 80, L - 0.10, W - 0.10, R))
        core.append([(a, c, z) for a, c, _, _ in row])
    D.loft("cwall_core", core, D.mat("mortar", (0.030, 0.028, 0.026), 1.0), e)
    rocks = [D.rock_mesh(random.Random(90 + k), st[k % 3], 0.80) for k in range(9)]
    per = 2 * (2 * (L - R) + 2 * (W - R)) + 2 * math.pi * R
    per = 2 * (L - R) * 2 + 2 * (W - R) * 2 + 2 * math.pi * R
    z, course = 0.10, 0
    lots = [[] for _ in rocks]
    while z < H + 0.02:                                      # courses, each stone a little different
        hh, u = rng.uniform(0.080, 0.150), rng.random() * 0.05
        while u < 1:
            wd = rng.choice((0.10, 0.13, 0.16, 0.20, 0.27)) * rng.uniform(0.85, 1.2)
            a, c, nx, ny = _rrect(u + wd / per / 2, L, W, R)
            front = ny < -0.9
            if not (front and (abs(a - 0.05) < 0.52 and z < 1.62 or abs(a - 1.75) < 0.42 + wd * 0.5 and 0.70 < z < 1.46)):
                k = rng.randrange(9)
                lots[k].append((a + nx * rng.uniform(-0.03, 0.03), c + ny * rng.uniform(-0.03, 0.03), z + rng.uniform(-0.035, 0.035),
                                (wd * 0.50, 0.16, hh * rng.uniform(0.72, 0.98)), math.atan2(ny, nx) - math.pi / 2 + rng.uniform(-0.08, 0.08), rng.uniform(-0.12, 0.12)))
            u += wd / per
        z += hh * 1.55
        course += 1
    for me, sp in zip(rocks, lots):
        for a, c, zz, s, r, t in sp:
            o = D.put(me, a, c, zz, s, r, t)
            o.name, o.parent = "cstone", e
    # door and window, set deep
    for bx in (V.box("cdoor", (0.05, -W + 0.12, 0.82), (0.92, 0.06, 1.58), tim), V.box("clintel", (0.05, -W - 0.06, 1.68), (1.30, 0.34, 0.13), tim)):
        bx.parent = e
    for k in range(5):
        V.box("cplank", (0.05 - 0.37 + k * 0.185, -W + 0.085, 0.82), (0.012, 0.02, 1.56), D.mat("cgap", (0.008, 0.007, 0.006), 1.0), 0.002).parent = e
    pane = V.box("cpane", (1.75, -W + 0.14, 1.07), (0.60, 0.01, 0.50), win, 0.001)
    pane.parent = e
    for s, c in (((0.03, 0.04, 0.52), (1.75, -W + 0.12, 1.07)), ((0.62, 0.04, 0.03), (1.75, -W + 0.12, 1.07)), ((0.66, 0.05, 0.04), (1.75, -W + 0.12, 1.33)), ((0.66, 0.05, 0.04), (1.75, -W + 0.12, 0.81)),
                 ((0.04, 0.05, 0.54), (1.44, -W + 0.12, 1.07)), ((0.04, 0.05, 0.54), (2.06, -W + 0.12, 1.07))):
        V.box("cframe", c, s, tim, 0.004).parent = e
    V.box("csill", (1.75, -W - 0.06, 0.755), (0.86, 0.34, 0.07), st[1], 0.02).parent = e
    # thatch: thick at the eaves, a soft ridge, ropes over it with stones hanging on the ends
    rows = []
    for zz, k in ((H - 0.10, 1.03), (H + 0.10, 1.12), (H + 0.22, 1.10), (H + 0.75, 0.80), (H + 1.25, 0.48), (H + 1.55, 0.22), (H + 1.65, 0.06)):
        row = []
        for i in range(150):
            a, c, nx, ny = _rrect(i / 150, L, W, R)
            f = 0.045 * noise.noise((i * 0.6, zz * 3, 2)) + 0.05 * noise.noise((a * 1.2, c * 1.2, zz))
            row.append((math.copysign(min(abs(a), L) * (0.42 + 0.58 * k ** 0.55) if k < 1 else abs(a) + (k - 1) * W, a) + nx * f, c * k + ny * f, zz + f))
        rows.append(row)
    D.loft("croof", rows, tha, e)
    bm = bmesh.new()
    for _ in range(7000):
        a, c, nx, ny = _rrect(rng.random(), L, W, R)
        p = Vector((a + nx * (0.12 * W + rng.uniform(-0.06, 0.03)), c * 1.10 + ny * rng.uniform(-0.05, 0.03), H + rng.uniform(-0.06, 0.06)))
        d = Vector((nx * 0.25 + rng.gauss(0, 0.12), ny * 0.25 + rng.gauss(0, 0.12), -1)).normalized() * rng.uniform(0.08, 0.24)
        s = Vector((-ny, nx, 0)) * 0.005
        bm.faces.new([bm.verts.new(p - s), bm.verts.new(p + s), bm.verts.new(p + d)])
    D.obj("cfringe", bm, tha, e, shade=False)
    for k in range(8):
        a = -L + 1.55 + k * (2 * L - 3.1) / 7
        pts = []
        for i in range(25):
            u = -1 + 2 * i / 24
            zz = H + 1.72 - 1.56 * abs(u) ** 1.35
            pts.append(Vector((a + 0.03 * math.sin(i), u * (W * 1.15), zz)))
        D.tube("crope", pts, 0.013, rop, e)
        for s in (-1, 1):
            D.tube("crope", [Vector((a, s * W * 1.15, H + 0.16)), Vector((a, s * W * 1.17, H - 0.10)), Vector((a, s * W * 1.17, H - 0.30))], 0.011, rop, e)
            o = D.put(rng.choice(rocks), a, s * W * 1.17, H - 0.38, (0.10, 0.085, 0.10), rng.uniform(0, 6))
            o.name, o.parent = "cweight", e
    ld = bpy.data.lights.new("cglow", "AREA")
    ld.shape, ld.size, ld.size_y, ld.energy, ld.color = "RECTANGLE", 0.55, 0.45, 60 if lit else 0, (1.0, 0.56, 0.24)
    lo = bpy.data.objects.new("cglow", ld)
    lo.location, lo.rotation_euler, lo.parent = (1.75, -W - 0.02, 1.07), (math.radians(-80), 0, 0), e
    bpy.context.scene.collection.objects.link(lo)
    return e


def _rrect(u, L, W, R):
    """Point and outward normal at fraction u round a rounded rectangle, starting at the front (-Y) side."""
    a, b, q = 2 * (L - R), 2 * (W - R), math.pi / 2 * R
    d = (u % 1) * (2 * a + 2 * b + 4 * q)
    for seg, ln in (("f", a), ("c0", q), ("r", b), ("c1", q), ("b", a), ("c2", q), ("l", b), ("c3", q)):
        if d <= ln:
            t = d / ln
            if seg == "f":
                return -(L - R) + a * t, -W, 0, -1
            if seg == "r":
                return L, -(W - R) + b * t, 1, 0
            if seg == "b":
                return (L - R) - a * t, W, 0, 1
            if seg == "l":
                return -L, (W - R) - b * t, -1, 0
            k = int(seg[1])
            cx, cy = ((L - R), -(W - R)) if k == 0 else ((L - R), (W - R)) if k == 1 else (-(L - R), (W - R)) if k == 2 else (-(L - R), -(W - R))
            an = -math.pi / 2 + (k + t) * math.pi / 2
            return cx + R * math.cos(an), cy + R * math.sin(an), math.cos(an), math.sin(an)
        d -= ln
    return -(L - R), -W, 0, -1


def inside(x, y, z, rng):
    """The window from inside: a deep stone opening, four old panes running with water, a candle on the sill. The room is behind
    the camera (-Y side); outside is +Y. Built far from the shore."""
    st = [D.mat(f"ist{k}", c, 0.95, tuple(q * 0.55 for q in c), 6, 0.9) for k, c in enumerate(((0.20, 0.185, 0.165), (0.14, 0.135, 0.125), (0.17, 0.150, 0.125)))]
    tim = D.mat("itimber", (0.085, 0.060, 0.040), 0.8, (0.042, 0.030, 0.021), 9, 0.7)
    rocks = [D.rock_mesh(random.Random(190 + k), st[k % 3], 0.85) for k in range(9)]
    w, h, dp = 0.44, 0.50, 0.55                                # half width, half height, wall thickness
    V.box("iwall", (x - 2.0 - w, y + 0.36, z), (4.0, 0.5, 5), D.mat("imortar", (0.045, 0.040, 0.035), 1.0))
    V.box("iwall", (x + 2.0 + w, y + 0.36, z), (4.0, 0.5, 5), bpy.data.materials["imortar"])
    V.box("iwall", (x, y + 0.36, z + 1.5 + h), (2 * w + 0.02, 0.5, 3.0), bpy.data.materials["imortar"])
    V.box("iwall", (x, y + 0.36, z - 1.5 - h), (2 * w + 0.02, 0.5, 3.0), bpy.data.materials["imortar"])
    zz = z - 1.9
    while zz < z + 1.9:
        hh, xx = rng.uniform(0.085, 0.13), x - 2.0 + rng.uniform(0, 0.1)
        while xx < x + 2.0:
            wd = rng.uniform(0.14, 0.32)
            if not (abs(xx + wd / 2 - x) < w + wd * 0.42 and abs(zz - z) < h + 0.05):
                o = D.put(rng.choice(rocks), xx + wd / 2, y + 0.10, zz, (wd * 0.58, 0.12, hh * 0.92), rng.uniform(-0.04, 0.04))
                o.name = "istone"
            xx += wd
        zz += hh * 1.55
    for s in (-1, 1):                                          # the sides of the opening
        zz = z - h
        while zz < z + h:
            hh = rng.uniform(0.07, 0.11)
            for yy in (y + 0.16, y + 0.36):
                D.put(rng.choice(rocks), x + s * (w + 0.075), yy + rng.uniform(-0.02, 0.02), zz + hh, (0.11, 0.13, hh), rng.uniform(-0.1, 0.1)).name = "istone"
            zz += hh * 1.7
    V.box("isill", (x, y + 0.22, z - h - 0.03), (2 * w + 0.24, 0.62, 0.07), tim, 0.015)
    V.box("ilintel", (x, y + 0.20, z + h + 0.05), (2 * w + 0.36, 0.60, 0.12), tim, 0.02)
    gy = y + 0.46
    for c, s in (((x, gy, z), (0.034, 0.05, 2 * h)), ((x, gy, z), (2 * w, 0.05, 0.034)), ((x - w + 0.02, gy, z), (0.045, 0.06, 2 * h)), ((x + w - 0.02, gy, z), (0.045, 0.06, 2 * h)),
                 ((x, gy, z + h - 0.02), (2 * w, 0.06, 0.045)), ((x, gy, z - h + 0.02), (2 * w, 0.06, 0.045))):
        V.box("iframe", c, s, tim, 0.006)
    # glass: thin, old and wavy, wet on the far side
    g = bpy.data.materials.new("oldglass")
    g.use_nodes = True
    nt, b = g.node_tree, g.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.86, 0.92, 0.90, 1), 0.06
    b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = 1.0, 1.12
    tc, nz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 5.0, 2
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.20, 0.02
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]), nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]), nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    V.grid("glass", 2, 2, lambda u, v: (x - w + 2 * w * u, gy * 0 + np.full_like(u, gy + 0.012), z - h + 2 * h * v), g)
    # drops and the runs they leave
    dm = bpy.data.materials.new("drops")
    dm.use_nodes = True
    b = dm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.95, 0.97, 0.97, 1), 0.02
    b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = 1.0, 1.33
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object
    sm = o.data
    sm.materials.append(dm)
    bpy.data.objects.remove(o)
    drops = []
    for _ in range(620):
        px, pz, r = x + rng.uniform(-w, w), z + rng.uniform(-h, h), 0.0012 + rng.expovariate(1 / 0.0018)
        drops.append((px, gy + 0.013, pz, min(r, 0.0075), 0, 0))
    for _ in range(26):                                        # runs
        px, pz, L = x + rng.uniform(-w, w), z + rng.uniform(-0.1, h), rng.uniform(0.08, 0.5)
        for k in range(int(L / 0.006)):
            drops.append((px + 0.003 * math.sin(k * 0.13 + px * 50), gy + 0.013, pz - k * 0.006, 0.0024 + 0.0006 * math.sin(k * 0.9) + (0.0030 if k == int(L / 0.006) - 1 else 0), 0, 0))
    for q in sm.polygons:
        q.use_smooth = True
    d = D.merged("waterdrops", sm, drops)
    d.data.polygons.foreach_set("use_smooth", np.ones(len(d.data.polygons), bool))
    # the candle, in a chipped saucer
    wx = D.mat("wax", (0.62, 0.55, 0.40), 0.5, (0.50, 0.43, 0.30), 20)
    wx.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.5
    ring = lambda p: [[(x - 0.235 + math.cos(t) * r, y + 0.15 + math.sin(t) * r, zz) for t in [2 * math.pi * i / 40 for i in range(40)]] for zz, r in p]    # noqa: E731
    zs = z - h + 0.006
    D.loft("saucer", ring([(zs, 0.030), (zs + 0.004, 0.040), (zs + 0.016, 0.062), (zs + 0.019, 0.063), (zs + 0.009, 0.040), (zs + 0.008, 0.002)]), D.mat("clayware", (0.20, 0.17, 0.13), 0.45, (0.13, 0.11, 0.09), 10), None)
    D.loft("candle_wax", ring([(zs + 0.008, 0.027), (zs + 0.012, 0.022), (zs + 0.03, 0.0195), (zs + 0.115, 0.0185), (zs + 0.121, 0.0165), (zs + 0.117, 0.012), (zs + 0.116, 0.001)]), wx, None)
    for a, L in ((0.4, 0.05), (2.3, 0.075), (4.4, 0.035)):
        cx, cy = x - 0.235 + 0.0185 * math.cos(a), y + 0.15 + 0.0185 * math.sin(a)
        D.tube("drip", [Vector((cx, cy, zs + 0.119)), Vector((cx + 0.002 * math.cos(a), cy + 0.002 * math.sin(a), zs + 0.119 - L * 0.6)), Vector((cx, cy, zs + 0.119 - L))], 0.0036, wx, None)
    D.tube("wick", [Vector((x - 0.235, y + 0.15, zs + 0.115)), Vector((x - 0.234, y + 0.15, zs + 0.128))], 0.0013, D.mat("wick", (0.01, 0.01, 0.01), 1), None)
    fm, _ = V.emit("candleflame", (1.0, 0.55, 0.17), 22)
    D.loft("flame_c", ring([(zs + 0.124, 0.0016), (zs + 0.131, 0.0060), (zs + 0.140, 0.0068), (zs + 0.153, 0.0042), (zs + 0.170, 0.0006)]), fm, None)
    ld = bpy.data.lights.new("candle", "POINT")
    ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.55, 0.22), 0.010, 3.2
    lo = bpy.data.objects.new("candle", ld)
    lo.location = (x - 0.235, y + 0.15, zs + 0.147)
    bpy.context.scene.collection.objects.link(lo)
    return lo


# ---------------------------------------------------------------- the ripple, the breath, the fireside, the bolt
def ripple(x, y, mat):
    """Three rings spreading on still water. Scale x and y to spread them; z is their height."""
    e = bpy.data.objects.new("ripple", None)
    e.location = (x, y, 0.001)
    bpy.context.scene.collection.objects.link(e)
    for r0, w, h in ((1.0, 0.13, 1.0), (0.74, 0.11, 0.75), (0.52, 0.09, 0.45)):
        rows = [[(math.cos(t) * (r0 + w * (k / 8 - 0.5)), math.sin(t) * (r0 + w * (k / 8 - 0.5)), h * math.sin(math.pi * k / 8) ** 2) for t in
                 [2 * math.pi * i / 160 for i in range(160)]] for k in range(9)]
        D.loft("ripple_ring", rows, mat, e, cap=False)
    return e


def breath(x, y, z, r=0.150):
    """Fog on the window pane; returns the value that turns it up (0..1)."""
    m = bpy.data.materials.new("breath")
    m.use_nodes = True
    nt = m.node_tree
    b, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.30, 0.38, 0.46, 1), 1.0
    tr, mx = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.42, 0.58, 0.78, 1), 0.085   # evening light held in the fog
    tc, ln, nz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeTexNoise")
    ln.operation = "LENGTH"
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 5.0, 2
    mr, mu, ad = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = r, r * 0.15, 0, 1
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.045
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", 0.0
    ab, sb = nt.nodes.new("ShaderNodeVectorMath"), nt.nodes.new("ShaderNodeVectorMath")        # one cloud for each nostril
    ab.operation, sb.operation = "ABSOLUTE", "SUBTRACT"
    sg, mz = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], ab.inputs[0]), nt.links.new(tc.outputs["Object"], sg.inputs[0])
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(ab.outputs[0], sx.inputs[0])
    nt.links.new(sx.outputs["X"], mz.inputs["X"]), nt.links.new(sg.outputs["Z"], mz.inputs["Z"])
    nt.links.new(mz.outputs[0], sb.inputs[0])
    sb.inputs[1].default_value = (0.074, 0, 0.012)
    nt.links.new(sb.outputs[0], ln.inputs[0]), nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ad.inputs[0]), nt.links.new(ln.outputs["Value"], ad.inputs[2])
    nt.links.new(ad.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], mu.inputs[0])
    nt.links.new(mu.outputs[0], mx.inputs[0]), nt.links.new(tr.outputs[0], mx.inputs[1]), nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    o = V.grid("breath", 2, 2, lambda u, v: ((u - 0.5) * 3.6 * r, u * 0, (v - 0.5) * 2.6 * r), m)
    o.location, o.visible_shadow = (x, y, z), False
    return mu.inputs[1]


def stonewall(x, y, z0, half, height, rng, rocks, hole=None, name="hstone"):
    """A flat wall of laid stones facing -Y. hole: (half width, height) of an opening at the bottom."""
    zz = z0 + 0.05
    while zz < z0 + height:
        hh, xx = rng.uniform(0.085, 0.15), x - half + rng.uniform(0, 0.1)
        while xx < x + half:
            wd = rng.choice((0.13, 0.17, 0.22, 0.30)) * rng.uniform(0.9, 1.15)
            if not (hole and abs(xx + wd / 2 - x) < hole[0] + wd * 0.45 and zz < z0 + hole[1] + 0.06):
                o = D.put(rng.choice(rocks), xx + wd / 2, y + 0.05 + rng.uniform(-0.025, 0.025), zz, (wd * 0.53, 0.13, hh * 0.90), rng.uniform(-0.05, 0.05), 0)
                o.name = name
            xx += wd
        zz += hh * 1.55


def fireside(x, y, z0, rng):
    """The grandfather's chair before a peat fire. Fire wall at y, he sits 1.35 in front of it with his back to us."""
    st = [D.mat(f"hst{k}", c, 0.95, tuple(q * 0.5 for q in c), 6, 0.9) for k, c in enumerate(((0.19, 0.175, 0.155), (0.13, 0.125, 0.115), (0.16, 0.14, 0.115)))]
    tim = D.mat("htimber", (0.090, 0.062, 0.040), 0.75, (0.045, 0.031, 0.021), 9, 0.6)
    iron = D.mat("hiron", (0.020, 0.019, 0.018), 0.55, (0.035, 0.028, 0.022), 16, 0.5)
    rocks = [D.rock_mesh(random.Random(290 + k), st[k % 3], 0.85) for k in range(9)]
    V.box("hwall", (x - 1.75, y + 0.35, z0 + 1.4), (2.4, 0.5, 2.8), D.mat("hmortar", (0.035, 0.031, 0.027), 1.0))
    V.box("hwall", (x + 1.75, y + 0.35, z0 + 1.4), (2.4, 0.5, 2.8), bpy.data.materials["hmortar"])
    V.box("hwall", (x, y + 0.35, z0 + 1.95), (1.2, 0.5, 1.8), bpy.data.materials["hmortar"])
    V.box("hback", (x, y + 0.72, z0 + 0.6), (1.4, 0.08, 1.3), D.mat("soot", (0.010, 0.009, 0.008), 1.0))
    stonewall(x, y, z0, 2.7, 2.75, rng, rocks, hole=(0.55, 0.95))
    V.box("hlintel", (x, y - 0.03, z0 + 1.06), (1.46, 0.34, 0.20), st[1], 0.03)
    V.box("hshelf", (x, y - 0.12, z0 + 1.42), (1.80, 0.30, 0.055), tim, 0.01)
    for sx in (-0.72, 0.72):
        V.box("hbracket", (x + sx, y - 0.07, z0 + 1.34), (0.07, 0.20, 0.12), tim, 0.01)
    fl = [D.rock_mesh(random.Random(390 + k), st[1], 0.10) for k in range(5)]
    for i in range(7):                                         # flagstones
        for j in range(9):
            D.put(rng.choice(fl), x - 2.1 + i * 0.70 + rng.uniform(-0.05, 0.05), y - 4.0 + j * 0.52, z0 - 0.015, (0.36, 0.27, 0.35), rng.uniform(-0.08, 0.08)).name = "hflag"
    # things on the shelf: a clock, tin mugs, a lamp gone cold, a jug
    ring = lambda cx, cy, p, n=36: [[(cx + math.cos(t) * r, cy + math.sin(t) * r, zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r in p]    # noqa: E731
    s = z0 + 1.4475
    tin = D.mat("tin", (0.22, 0.215, 0.20), 0.38, (0.12, 0.115, 0.105), 12, 0.25)
    tin.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    V.box("clock", (x + 0.02, y - 0.12, s + 0.125), (0.19, 0.11, 0.25), tim, 0.012)
    V.box("clock", (x + 0.02, y - 0.12, s + 0.262), (0.23, 0.13, 0.03), tim, 0.008)
    D.tube("clock_ring", [Vector((x + 0.02 + 0.066 * math.cos(t), y - 0.180, s + 0.155 + 0.066 * math.sin(t))) for t in [2 * math.pi * i / 16 for i in range(17)]], 0.006, tin, None)
    fc = D.mat("clockface", (0.50, 0.45, 0.35), 0.6, (0.40, 0.35, 0.26), 9)
    V.box("clock_face", (x + 0.02, y - 0.1765, s + 0.155), (0.112, 0.003, 0.112), fc, 0.001)
    for a, L in ((2.3, 0.032), (0.9, 0.047)):
        D.tube("clock_hand", [Vector((x + 0.02, y - 0.181, s + 0.155)), Vector((x + 0.02 + L * math.cos(a), y - 0.181, s + 0.155 + L * math.sin(a)))], 0.0022, iron, None)
    for cx in (-0.62, -0.47):
        D.loft("mug", ring(x + cx, y - 0.12, [(s, 0.036), (s + 0.004, 0.039), (s + 0.088, 0.040), (s + 0.090, 0.037), (s + 0.010, 0.036), (s + 0.009, 0.001)]), tin, None)
        D.tube("mug_h", [Vector((x + cx + 0.039, y - 0.12, s + 0.070)), Vector((x + cx + 0.068, y - 0.12, s + 0.048)), Vector((x + cx + 0.039, y - 0.12, s + 0.022))], 0.0038, tin, None)
    D.loft("jug", ring(x + 0.55, y - 0.12, [(s, 0.050), (s + 0.03, 0.066), (s + 0.09, 0.070), (s + 0.15, 0.048), (s + 0.19, 0.040), (s + 0.205, 0.046), (s + 0.200, 0.040), (s + 0.12, 0.040), (s + 0.05, 0.002)]),
           D.mat("jugclay", (0.17, 0.105, 0.065), 0.35, (0.10, 0.06, 0.04), 8), None)
    # a kettle on its chain over the fire
    kx, ky = x - 0.10, y + 0.24
    D.loft("kettle", ring(kx, ky, [(z0 + 0.50, 0.085), (z0 + 0.52, 0.115), (z0 + 0.58, 0.132), (z0 + 0.65, 0.115), (z0 + 0.69, 0.062), (z0 + 0.70, 0.060), (z0 + 0.71, 0.018), (z0 + 0.73, 0.014), (z0 + 0.735, 0.002)]), iron, None)
    D.tube("kettle_h", [Vector((kx - 0.10, ky, z0 + 0.66)), Vector((kx - 0.07, ky, z0 + 0.81)), Vector((kx, ky, z0 + 0.86)), Vector((kx + 0.07, ky, z0 + 0.81)), Vector((kx + 0.10, ky, z0 + 0.66))], 0.0065, iron, None)
    D.tube("kettle_s", [Vector((kx + 0.10, ky - 0.02, z0 + 0.57)), Vector((kx + 0.17, ky - 0.03, z0 + 0.61)), Vector((kx + 0.20, ky - 0.03, z0 + 0.68))], 0.014, iron, None)
    for k in range(7):
        a = Vector((kx, ky, z0 + 0.875 + 0.036 * k))
        q = Vector((0.010, 0, 0)) if k % 2 else Vector((0, 0.010, 0))
        D.tube("chain", [a - q, a + Vector((0, 0, 0.022)), a + q, a + Vector((0, 0, -0.022)), a - q], 0.0032, iron, None)
    # peat bricks and flames
    pe = D.mat("peat", (0.030, 0.020, 0.013), 1.0, (0.014, 0.010, 0.008), 14, 0.9)
    em, _ = V.emit("ember", (1.0, 0.13, 0.015), 1.6)
    for k in range(9):
        V.box("peat", (x + rng.uniform(-0.24, 0.24), y + 0.26 + rng.uniform(-0.10, 0.10), z0 + 0.06 + 0.055 * (k // 4)), (0.22, 0.085, 0.07), pe, 0.018, (rng.uniform(-0.1, 0.1), rng.uniform(-0.15, 0.15), rng.uniform(-1.2, 1.2)))
    for k in range(40):
        D.put(rocks[k % 9], x + rng.gauss(0, 0.13), y + 0.25 + rng.gauss(0, 0.07), z0 + rng.uniform(0.03, 0.15), rng.uniform(0.007, 0.015), rng.uniform(0, 6)).data = _tint(rocks[k % 9], em)
    fm, _ = V.emit("peatflame", (1.0, 0.30, 0.04), 3.0)
    flames = []
    for k in range(9):
        cx, cy, h = rng.gauss(0, 0.13), 0.25 + rng.gauss(0, 0.04), rng.uniform(0.13, 0.30)
        e = bpy.data.objects.new("flamet", None)
        e.location = (x + cx, y + cy, z0 + 0.13)
        bpy.context.scene.collection.objects.link(e)
        ph = rng.uniform(0, 6)
        rows = []
        for i in range(12):
            u = i / 11
            r = 0.030 * math.sin(math.pi * min(1, u * 0.80 + 0.16)) ** 1.2 * (1 - u) ** 0.35 + 0.0004
            ox = 0.022 * math.sin(ph + u * 5) * u
            rows.append([(ox + math.cos(t) * r, 0.4 * ox + math.sin(t) * r * 0.55, h * u) for t in [2 * math.pi * j / 14 for j in range(14)]])
        D.loft("flamet", rows, fm, e)
        flames.append((e, ph))
    ld = bpy.data.lights.new("fire", "POINT")
    ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.43, 0.13), 0.10, 34
    fire = bpy.data.objects.new("fire", ld)
    fire.location = (x, y + 0.12, z0 + 0.34)
    bpy.context.scene.collection.objects.link(fire)
    ld = bpy.data.lights.new("fireroom", "POINT")              # the same fire as the room receives it
    ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.46, 0.16), 0.22, 30
    froom = bpy.data.objects.new("fireroom", ld)
    froom.location = (x + 0.22, y - 0.42, z0 + 0.62)
    bpy.context.scene.collection.objects.link(froom)
    ld = bpy.data.lights.new("firecool", "AREA")               # a little evening from a window behind us
    ld.color, ld.size, ld.energy = (0.45, 0.62, 0.85), 1.0, 9
    cool = bpy.data.objects.new("firecool", ld)
    cool.location, cool.rotation_euler = (x - 2.3, y - 3.4, z0 + 2.0), (Vector((1.6, 1.7, -0.8))).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cool)
    # chair
    cx, cy = x - 0.16, y - 1.35
    for sx in (-1, 1):
        D.tube("chair_post", [Vector((cx + sx * 0.235, cy - 0.20, z0)), Vector((cx + sx * 0.235, cy - 0.215, z0 + 0.5)), Vector((cx + sx * 0.225, cy - 0.27, z0 + 0.98))], 0.019, tim, None)
        D.tube("chair_leg", [Vector((cx + sx * 0.235, cy + 0.22, z0)), Vector((cx + sx * 0.235, cy + 0.22, z0 + 0.66))], 0.018, tim, None)
        D.tube("chair_arm", [Vector((cx + sx * 0.235, cy - 0.22, z0 + 0.665)), Vector((cx + sx * 0.255, cy + 0.0, z0 + 0.675)), Vector((cx + sx * 0.245, cy + 0.25, z0 + 0.665))], 0.019, tim, None)
    for zz in (0.62, 0.76, 0.90):
        V.box("chair_slat", (cx, cy - 0.215 - 0.055 * (zz - 0.5) / 0.48, z0 + zz), (0.43, 0.016, 0.062), tim, 0.006, (-0.11, 0, 0))
    V.box("chair_seat", (cx, cy, z0 + 0.43), (0.50, 0.46, 0.035), tim, 0.012)
    # the old man: wool, a flat cap, white hair and beard; mostly an outline against the fire
    wool = D.mat("wool", (0.070, 0.062, 0.055), 1.0, (0.034, 0.031, 0.029), 55, 1.0)
    n = 90
    rows = []
    for i in range(46):
        zz = 0.45 + 0.655 * i / 45
        w, d, yc = D.interp([(0.45, 0.200, 0.150, 0.02), (0.62, 0.195, 0.150, 0.01), (0.82, 0.208, 0.140, 0.0), (0.94, 0.215, 0.125, 0.005), (1.01, 0.170, 0.105, 0.015),
                             (1.06, 0.095, 0.080, 0.02), (1.11, 0.068, 0.070, 0.03)], zz)
        rows.append([(cx + math.cos(t) * w * (1 + 0.018 * noise.noise((math.cos(t) * 3, zz * 9, 1))), cy - 0.04 + yc + math.sin(t) * d * (1 + 0.025 * noise.noise((math.sin(t) * 3, zz * 8, 2))),
                      z0 + zz) for t in [2 * math.pi * k / n for k in range(n)]])
    D.loft("gf_body", rows, wool, None)
    for sx in (-1, 1):
        D.tube("gf_arm", [Vector((cx + sx * 0.165, cy - 0.03, z0 + 0.985)), Vector((cx + sx * 0.235, cy - 0.01, z0 + 0.885)), Vector((cx + sx * 0.300, cy + 0.02, z0 + 0.755)), Vector((cx + sx * 0.250, cy + 0.22, z0 + 0.735))], 0.050, wool, None)
    head = bpy.data.objects.new("gf_head", None)
    head.location = (cx, cy - 0.01, z0 + 1.225)
    bpy.context.scene.collection.objects.link(head)
    skin = D.mat("gf_skin", (0.36, 0.235, 0.165), 0.65, (0.25, 0.155, 0.110), 22, 0.45)
    f = D.face_mesh(Vector((0, 0, 0)), skin, head)
    f.name, f.scale, f.rotation_euler = "gf_face", (0.082, 0.102, 0.120), (0.10, 0, 0)
    D.tube("gf_neck", [Vector((0, 0.025, -0.16)), Vector((0, 0.012, -0.05))], 0.056, skin, head)
    for sx in (-1, 1):
        D.tube("gf_ear", [Vector((sx * 0.083, 0.012, 0.030)), Vector((sx * 0.098, 0.022, 0.020)), Vector((sx * 0.096, 0.018, -0.012)), Vector((sx * 0.082, 0.004, -0.030))], 0.0075, skin, head)
    D.tube("gf_nose", [Vector((0, -0.100, 0.022)), Vector((0, -0.124, -0.012)), Vector((0, -0.112, -0.024))], 0.0125, skin, head)
    tweed = D.mat("tweed", (0.085, 0.074, 0.056), 1.0, (0.038, 0.035, 0.030), 70, 1.0)
    crown = []
    for zz, a, b, oy in ((0.045, 0.098, 0.116, 0.008), (0.066, 0.108, 0.128, 0.004), (0.092, 0.110, 0.130, 0.0), (0.112, 0.094, 0.110, -0.006), (0.123, 0.055, 0.065, -0.012), (0.126, 0.004, 0.005, -0.014)):
        crown.append([(math.cos(t) * a, oy + math.sin(t) * b, zz + 0.012 * (math.sin(t) > 0) * math.sin(t)) for t in [2 * math.pi * i / 60 for i in range(60)]])
    D.loft("gf_cap", crown, tweed, head)
    D.loft("gf_visor", [[(math.cos(t) * a, -0.070 + math.sin(t) * b, zz - 0.16 * max(0, -math.sin(t)) * b) for t in [2 * math.pi * i / 40 for i in range(40)]] for zz, a, b in
                        ((0.052, 0.078, 0.092), (0.058, 0.079, 0.094), (0.063, 0.070, 0.082))], tweed, head)
    white = D.mat("gf_hair", (0.46, 0.44, 0.41), 0.6, (0.30, 0.285, 0.265), 40)
    cu = bpy.data.curves.new("gf_hair", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0011, 0
    for _ in range(2100):
        if rng.random() < 0.50:                                # the back and sides, under the cap
            a = rng.uniform(-0.35, math.pi + 0.35)
            p, d, L = Vector((math.cos(a) * 0.086, 0.012 + math.sin(a) * 0.104, rng.uniform(-0.035, 0.050))), Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, -0.9)), rng.uniform(0.022, 0.050)
        else:                                                  # beard
            a = rng.uniform(math.pi, 2 * math.pi)
            u = rng.random()
            p, d, L = Vector((math.cos(a) * (0.074 - 0.022 * u), 0.004 + math.sin(a) * (0.100 - 0.010 * u), -0.035 - 0.072 * u)), Vector((math.cos(a) * 0.40, math.sin(a) * 0.55 - 0.1, -0.8)), rng.uniform(0.030, 0.075)
            if abs(p.x) < 0.028 and p.z > -0.062:
                continue
        d = (d.normalized() + Vector((rng.gauss(0, 0.22), rng.gauss(0, 0.22), rng.gauss(0, 0.15)))).normalized()
        sp = cu.splines.new("POLY")
        sp.points.add(3)
        for i in range(4):
            q = p + d * L * i / 3 + Vector((0, 0, -0.012)) * (i / 3) ** 2
            sp.points[i].co, sp.points[i].radius = (*q, 1), 1 - 0.7 * i / 3
    cu.materials.append(white)
    h = bpy.data.objects.new("gf_hair", cu)
    bpy.context.scene.collection.objects.link(h)
    h.parent = head
    return dict(fire=fire, room=froom, cool=cool, flames=flames, head=head)


_T = {}


def _tint(me, mat):
    if me.name not in _T:
        c = me.copy()
        c.materials.clear()
        c.materials.append(mat)
        _T[me.name] = c
    return _T[me.name]


def bolted_door(x, y, z0, rng):
    """The inside of the cottage door, an iron bolt, and the old man's hand that shoves it home. Returns the sliding part."""
    tim = D.mat("dtimber", (0.115, 0.080, 0.052), 0.8, (0.055, 0.038, 0.025), 7, 0.9)
    iron = D.mat("diron", (0.045, 0.040, 0.036), 0.50, (0.090, 0.050, 0.028), 13, 0.7)
    iron.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.55
    st = [D.mat(f"dst{k}", c, 0.95, tuple(q * 0.5 for q in c), 6, 0.9) for k, c in enumerate(((0.19, 0.175, 0.155), (0.13, 0.125, 0.115), (0.16, 0.14, 0.115)))]
    for k in range(6):                                         # planks with real gaps
        V.box("dplank", (x - 0.905 + 0.182 * k, y + 0.03 + rng.uniform(-0.003, 0.003), z0 + 1.0), (0.174, 0.045, 2.0), tim, 0.006)
    V.box("dback", (x - 0.45, y + 0.075, z0 + 1.0), (1.2, 0.02, 2.0), D.mat("dgap", (0.004, 0.004, 0.005), 1.0))
    for zz in (0.62, 1.52):
        V.box("dledge", (x - 0.45, y - 0.012, z0 + zz), (1.06, 0.035, 0.15), tim, 0.008)
        for k in range(6):
            for dz in (-0.045, 0.045):
                D.put(_dome(iron), x - 0.905 + 0.182 * k, y - 0.031, z0 + zz + dz, (0.010, 0.006, 0.010), 0).name = "dnail"
    V.box("djamb", (x + 0.165, y + 0.02, z0 + 1.0), (0.13, 0.12, 2.1), tim, 0.012)
    rocks = [D.rock_mesh(random.Random(490 + k), st[k % 3], 0.85) for k in range(9)]
    V.box("dwall", (x + 0.95, y + 0.15, z0 + 1.1), (1.42, 0.2, 2.4), D.mat("dmortar", (0.035, 0.031, 0.027), 1.0))
    stonewall(x + 0.98, y + 0.02, z0, 0.74, 2.2, rng, rocks, name="dstone")
    bz = z0 + 1.13
    V.box("dplate", (x - 0.20, y - 0.004, bz), (0.40, 0.010, 0.105), iron, 0.004)
    for cx in (-0.34, -0.06):                                  # straps the bolt runs through
        D.tube("dstrap", [Vector((x + cx, y - 0.008, bz - 0.042)), Vector((x + cx, y - 0.034, bz - 0.030)), Vector((x + cx, y - 0.047, bz)), Vector((x + cx, y - 0.034, bz + 0.030)),
                          Vector((x + cx, y - 0.008, bz + 0.042))], 0.0075, iron, None)
        for dz in (-0.043, 0.043):
            D.put(_dome(iron), x + cx, y - 0.010, bz + dz, (0.009, 0.006, 0.009), 0).name = "dnail"
    D.tube("dkeeper", [Vector((x + 0.150, y - 0.040, bz - 0.044)), Vector((x + 0.150, y - 0.066, bz - 0.030)), Vector((x + 0.150, y - 0.076, bz)), Vector((x + 0.150, y - 0.066, bz + 0.030)),
                       Vector((x + 0.150, y - 0.040, bz + 0.044))], 0.0085, iron, None)
    V.box("dkplate", (x + 0.150, y - 0.042, bz), (0.075, 0.006, 0.115), iron, 0.003)
    e = bpy.data.objects.new("bolt", None)
    e.location = (x, y, bz)
    bpy.context.scene.collection.objects.link(e)
    D.tube("bolt_bar", [Vector((-0.42, -0.026, 0)), Vector((-0.10, -0.026, 0)), Vector((0.05, -0.028, 0))], 0.0125, iron, e)
    D.tube("bolt_knob", [Vector((-0.20, -0.026, 0)), Vector((-0.20, -0.062, 0.004)), Vector((-0.20, -0.085, 0.006))], 0.0085, iron, e)
    # the hand: closed round the knob, thumb along the bar; sleeve running down out of frame
    bpy.ops.object.select_all(action="DESELECT")
    obs = []

    def cap(a, b, r0, r1, n=8, sq=(1, 1, 1)):
        a, b = Vector(a), Vector(b)
        for i in range(n):
            u = i / (n - 1)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=a + (b - a) * u)
            o = bpy.context.object
            o.scale = [(r0 + (r1 - r0) * u) * q for q in sq]
            obs.append(o)
    k0 = Vector((-0.20, -0.105, 0.0))
    cap(k0 + Vector((-0.052, 0.002, -0.050)), k0 + Vector((-0.024, -0.010, 0.012)), 0.031, 0.030, 7, (1.0, 0.72, 1.1))     # back of the hand
    cap(k0 + Vector((-0.078, 0.004, -0.100)), k0 + Vector((-0.052, 0.002, -0.050)), 0.026, 0.030, 5)                    # wrist
    for j in range(4):                                         # fingers folded over the knob
        z = 0.030 - 0.0205 * j
        a = k0 + Vector((-0.012 - 0.006 * j, -0.018, z + 0.004))
        b = a + Vector((0.036, -0.004, 0.004))
        c = b + Vector((0.010, 0.026, -0.003))
        d = c + Vector((-0.020, 0.012, -0.002))
        r = (0.0112, 0.0116, 0.0112, 0.0098)[j]
        cap(a, b, r * 1.08, r, 5), cap(b, c, r, r * 0.94, 4), cap(c, d, r * 0.94, r * 0.80, 4)
    cap(k0 + Vector((-0.040, 0.020, -0.012)), k0 + Vector((-0.012, 0.048, 0.022)), 0.0145, 0.0125, 5), cap(k0 + Vector((-0.012, 0.048, 0.022)), k0 + Vector((0.018, 0.060, 0.030)), 0.0125, 0.0095, 4)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    h = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    h.name, h.parent = "gf_hand", e
    m = h.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.0026
    m = h.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = 0.65, 9
    h.data.materials.clear()
    h.data.materials.append(D.mat("gf_handskin", (0.37, 0.235, 0.165), 0.55, (0.28, 0.170, 0.120), 45, 0.10))
    bpy.context.view_layer.update()
    me = h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().copy()
    h.modifiers.clear()
    h.data = me
    h.data.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    wool = bpy.data.materials.get("wool") or D.mat("wool", (0.070, 0.062, 0.055), 1.0, (0.034, 0.031, 0.029), 55, 1.0)
    pts = [Vector((-0.272, -0.100, -0.088)), Vector((-0.330, -0.130, -0.200)), Vector((-0.420, -0.200, -0.420)), Vector((-0.520, -0.300, -0.700))]
    rows, f = [], D.bez(pts, 40)
    for i, p in enumerate(f):
        t = (f[min(i + 1, 40)] - f[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 1, 0.2))).normalized()
        b = t.cross(a)
        u = i / 40
        r = 0.039 + 0.020 * min(1, u * 3) + 0.0035 * math.sin(i * 1.15) * (u < 0.75) + (0.004 if i < 3 else 0)
        rows.append([p + a * math.cos(q) * r * (1 + 0.03 * math.sin(3 * q + i)) + b * math.sin(q) * r for q in [2 * math.pi * k / 40 for k in range(40)]])
    D.loft("gf_sleeve", rows, wool, e)
    ld = bpy.data.lights.new("doorfire", "POINT")
    ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.50, 0.20), 0.16, 26
    lo = bpy.data.objects.new("doorfire", ld)
    lo.location = (x + 0.55, y - 1.30, z0 + 1.62)
    bpy.context.scene.collection.objects.link(lo)
    return dict(bolt=e, light=lo, x=x)


def _dome(mat):
    if "dome" not in _T:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=1)
        o = bpy.context.object
        _T["dome"] = o.data
        o.data.materials.append(mat)
        bpy.data.objects.remove(o)
    return _T["dome"]

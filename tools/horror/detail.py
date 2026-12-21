"""Detail for the night-path world: the woman in white, undergrowth, paving stones, rope and paper streamers."""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise


def mat(name, col, rough=0.9, col2=None, scale=8.0, bump=0.0, zfade=None):
    """Two-tone noise material; zfade=(z0, z1, dark colour) dirties the lower part (object space)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = scale, 8
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.35, 0.65
    rp.color_ramp.elements[0].color = (*(col2 or col), 1)
    rp.color_ramp.elements[1].color = (*col, 1)
    nt.links.new(no.outputs["Fac"], rp.inputs["Fac"])
    out = rp.outputs["Color"]
    if zfade:
        sx = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sx.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = zfade[0], zfade[1]
        nt.links.new(sx.outputs["Z"], mr.inputs["Value"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
        mx.inputs["A"].default_value = (*zfade[2], 1)
        nt.links.new(out, mx.inputs["B"])
        out = mx.outputs["Result"]
    nt.links.new(out, b.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(no.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def obj(name, bm, m, parent=None, shade=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = shade
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def loft(name, rings, m, parent, cap=True):
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if cap:
        bm.faces.new(vs[-1])
        bm.faces.new(vs[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, m, parent)


def interp(tab, z):
    for a, b in zip(tab, tab[1:]):
        if a[0] <= z <= b[0]:
            k = (z - a[0]) / (b[0] - a[0])
            k = k * k * (3 - 2 * k)
            return [x + (y - x) * k for x, y in zip(a[1:], b[1:])]
    return list(tab[-1][1:])


def woman(parent, seed=3):
    """The woman in white: an old burial kimono with real folds, waist-long hair over a bowed face. Faces -Y."""
    rng = random.Random(seed)
    cloth = mat("w_cloth", (0.50, 0.49, 0.45), 0.95, (0.34, 0.33, 0.30), 6, 0.35, (0.0, 0.75, (0.07, 0.06, 0.045)))
    sash = mat("w_sash", (0.20, 0.19, 0.17), 0.95, (0.12, 0.115, 0.10), 10, 0.3)
    skin = mat("w_skin", (0.36, 0.35, 0.33), 0.7, (0.24, 0.24, 0.24), 14, 0.2)
    hair = mat("w_hair", (0.006, 0.006, 0.007), 0.45)
    # body: (z, half width, half depth, y centre, fold depth)
    prof = [(0.0, 0.31, 0.25, 0.02, 0.040), (0.35, 0.235, 0.19, 0.01, 0.030), (0.80, 0.185, 0.145, 0.0, 0.014),
            (0.98, 0.165, 0.125, 0.0, 0.004), (1.20, 0.185, 0.125, 0.0, 0.006), (1.36, 0.195, 0.105, -0.005, 0.004),
            (1.44, 0.125, 0.085, -0.015, 0.0), (1.50, 0.055, 0.055, -0.03, 0.0)]
    n, rings = 120, []
    for j in range(71):
        z = 1.50 * j / 70
        w, dp, yc, fo = interp(prof, z)
        r = []
        for i in range(n):
            a = 2 * math.pi * i / n
            f = fo * (math.sin(a * 11 + 1.5 * noise.noise((a * 0.9, z * 1.2, 1))) +
                      0.8 * noise.noise((math.cos(a) * 3, math.sin(a) * 3, z * 0.8)))
            zz = z + (0.05 * noise.noise((math.cos(a) * 6, math.sin(a) * 6, 5.0)) if j == 0 else 0)
            r.append((math.cos(a) * (w + f), yc + math.sin(a) * (dp + f), zz))
        rings.append(r)
    loft("w_robe", rings, cloth, parent)
    loft("w_sash", [[(math.cos(2 * math.pi * i / 60) * (0.174 + 0.004 * math.sin(k * 2)),
                      math.sin(2 * math.pi * i / 60) * (0.134 + 0.004 * math.sin(k * 2)), 0.93 + 0.018 * k)
                     for i in range(60)] for k in range(7)], sash, parent, cap=False)
    # crossed collar
    for s in (-1, 1):
        pts = [Vector((s * 0.075, -0.075, 1.47)), Vector((s * 0.035, -0.118, 1.33)), Vector((-s * 0.045, -0.134, 1.08))]
        tube("w_collar", pts, 0.017, cloth, parent, flat=1.0)
    # arms: hanging, wide sleeves, thin hands
    for s in (-1, 1):
        rs = []
        for j in range(26):
            k = j / 25
            c = Vector((s * (0.165 + 0.10 * k ** 0.8), -0.01 - 0.05 * k, 1.385 - 0.60 * k))
            rx, ry = 0.055 + 0.028 * k, 0.062 + 0.095 * k ** 1.5
            r = []
            for i in range(40):
                a = 2 * math.pi * i / 40
                f = 0.007 * k * math.sin(a * 6 + 4 * k)
                drop = -0.16 * k ** 2 * max(0, math.sin(a))      # the sleeve bag hangs at the back
                r.append((c.x + math.cos(a) * (rx + f), c.y + math.sin(a) * (ry + f), c.z + drop))
            rs.append(r)
        loft("w_sleeve", rs, cloth, parent)
        wrist = Vector((s * 0.265, -0.085, 0.80))
        tube("w_wrist", [wrist, wrist + Vector((0, -0.006, -0.08))], 0.021, skin, parent)
        tube("w_palm", [wrist + Vector((0, -0.006, -0.07)), wrist + Vector((-s * 0.004, -0.012, -0.145))], 0.026, skin, parent)
        for q in range(4):
            b = wrist + Vector((0.0, -0.034 + 0.016 * q, -0.135))
            L = 0.088 + 0.012 * (q in (1, 2))
            tube("w_finger", [b, b + Vector((-s * 0.008, -0.004, -L * 0.5)), b + Vector((-s * 0.02, 0.0, -L))], 0.0068, skin,
                 parent)
    # head, bowed forward
    hc = Vector((0, -0.075, 1.615))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=hc)
    h = bpy.context.object
    h.scale, h.rotation_euler, h.parent = (0.078, 0.092, 0.112), (0.45, 0, 0), parent
    h.data.materials.append(skin)
    tube("w_neck", [Vector((0, -0.02, 1.47)), hc], 0.042, skin, parent)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=hc + Vector((0, 0.012, 0.022)))
    sc = bpy.context.object
    sc.scale, sc.rotation_euler, sc.parent = (0.090, 0.100, 0.118), (0.45, 0, 0), parent
    sc.data.materials.append(hair)
    # hair: hundreds of strands from the parting, over the face and down to the waist
    cu = bpy.data.curves.new("w_hair", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0034, 1
    top = hc + Vector((0, -0.025, 0.118))
    for _ in range(950):
        a = rng.uniform(0, 2 * math.pi)
        dx, dy = math.cos(a), math.sin(a)
        if dy < -0.93 and rng.random() < 0.8:         # the curtain parts a little: a sliver of face
            continue
        L = rng.uniform(0.62, 0.92) if dy < 0.2 else rng.uniform(0.75, 1.0)
        rr = rng.uniform(0.94, 1.12)
        ex, ey = 0.100 * dx * rr, 0.112 * dy * rr
        pts = [top + Vector((dx * 0.012, dy * 0.02, 0)), top + Vector((ex * 0.72, ey * 0.72, -0.022)),
               Vector((hc.x + ex, hc.y + ey, hc.z + 0.03))]
        sway, tw = rng.uniform(-0.025, 0.025), rng.uniform(0, 6)
        for k in (0.2, 0.45, 0.7, 1.0):
            z = hc.z + 0.03 - L * k
            front = -0.165 if dy < 0 else 0.13
            y = hc.y + ey + (front - (hc.y + ey)) * (0.75 * min(1, k * 1.4)) * abs(dy)
            x = hc.x + ex * (1.15 - 0.25 * k) + sway * k + 0.007 * math.sin(tw + 7 * k)
            pts.append(Vector((x, y, z)))
        sp = cu.splines.new("POLY")
        fine = bez(pts, 16)
        sp.points.add(len(fine) - 1)
        for i, p in enumerate(fine):
            sp.points[i].co = (*p, 1)
            sp.points[i].radius = 1.0 - 0.8 * (i / len(fine)) ** 3
    cu.materials.append(hair)
    o = bpy.data.objects.new("w_hair", cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent


def bez(pts, n):
    """Catmull-Rom through the points."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out, seg = [], len(pts) - 1
    for i in range(n + 1):
        u = i / n * seg
        k = min(int(u), seg - 1)
        t = u - k
        a, b, c, d = P[k:k + 4]
        out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def tube(name, pts, r, m, parent, flat=0.0):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 4, True
    sp = cu.splines.new("POLY")
    f = bez(pts, 10)
    sp.points.add(len(f) - 1)
    for i, p in enumerate(f):
        sp.points[i].co = (*p, 1)
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


# ---------------------------------------------------------------- undergrowth and the path
def tuft(rng, m, blades, h, lean):
    bm = bmesh.new()
    for _ in range(blades):
        a, L = rng.uniform(0, 6.283), h * rng.uniform(0.5, 1.1)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0)) * rng.uniform(0.004, 0.008)
        b0 = d * rng.uniform(0, 0.06)
        prev = None
        for k in range(5):
            u = k / 4
            c = b0 + d * lean * L * u * u + Vector((0, 0, L * (u - 0.35 * u * u * lean)))
            w = s * (1 - u * 0.95)
            cur = (bm.verts.new(c - w), bm.verts.new(c + w))
            if prev:
                bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
            prev = cur
    me = bpy.data.meshes.new("tuft")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def fern(rng, m):
    bm = bmesh.new()
    for f in range(9):
        a = f * 0.7 + rng.uniform(-0.2, 0.2)
        d, L = Vector((math.cos(a), math.sin(a), 0)), rng.uniform(0.4, 0.7)
        sd = Vector((-d.y, d.x, 0))
        for k in range(1, 20):
            u = k / 20
            c = d * L * u + Vector((0, 0, L * (1.1 * u - 1.0 * u * u)))
            wl = 0.13 * math.sin(math.pi * min(1, u * 0.9 + 0.12)) * L * 1.6
            for s in (-1, 1):
                tip = c + sd * s * wl + d * 0.03 + Vector((0, 0, -0.02))
                bm.faces.new([bm.verts.new(c - d * 0.011), bm.verts.new(c + d * 0.011), bm.verts.new(tip)])
    me = bpy.data.meshes.new("fern")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def rock_mesh(rng, m, flat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    o = Vector((rng.uniform(0, 99), rng.uniform(0, 99), 0))
    for v in bm.verts:
        p = v.co.copy()
        v.co *= 1 + 0.45 * noise.noise(p * 0.9 + o) + 0.12 * noise.noise(p * 3 + o)
        v.co.z *= flat
        if flat < 0.3:
            v.co.z = min(v.co.z, flat * 0.55 + 0.012 * noise.noise(p * 5 + o))
    me = bpy.data.meshes.new("rock")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return me


def put(me, x, y, z, s, rot, tilt=0.0):
    o = bpy.data.objects.new(me.name, me)
    o.location, o.scale, o.rotation_euler = (x, y, z), ((s,) * 3 if isinstance(s, (int, float)) else s), (tilt, 0, rot)
    bpy.context.scene.collection.objects.link(o)
    return o


def undergrowth(rng, y0=-7, y1=40):
    grass = mat("grass", (0.050, 0.060, 0.026), 0.9, (0.085, 0.072, 0.035), 3)
    fernm = mat("fernm", (0.028, 0.050, 0.020), 0.85, (0.050, 0.058, 0.022), 4)
    leafm = mat("leafm", (0.13, 0.060, 0.022), 0.9, (0.055, 0.032, 0.015), 5)
    slabm = mat("slab", (0.105, 0.105, 0.098), 0.85, (0.045, 0.055, 0.036), 5, 0.8)
    rockm = mat("rockm", (0.095, 0.095, 0.088), 0.9, (0.035, 0.048, 0.026), 3, 0.8)
    T = [tuft(rng, grass, 46, h, l) for h, l in ((0.30, 0.5), (0.45, 0.6), (0.22, 0.8), (0.6, 0.45))]
    Fn = [fern(rng, fernm) for _ in range(4)]
    R = [rock_mesh(rng, rockm, 0.65) for _ in range(5)]
    S = [rock_mesh(rng, slabm, 0.14) for _ in range(7)]
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in ((-1, 0, 0), (-0.2, -0.45, 0.12), (1, 0, 0.05), (-0.2, 0.45, 0.14))])
    lf = bpy.data.meshes.new("leaf")
    bm.to_mesh(lf)
    bm.free()
    lf.materials.append(leafm)
    n = y1 - y0
    for _ in range(int(n * 34)):                          # thick at the path edges, thinner into the trees
        s = rng.choice((-1, 1))
        x = 0.2 + s * (0.80 + abs(rng.gauss(0, 0.9)))
        put(rng.choice(T), x, rng.uniform(y0, y1), 0.10, rng.uniform(0.7, 1.3), rng.uniform(0, 6.3))
    for _ in range(int(n * 5)):
        s = rng.choice((-1, 1))
        put(rng.choice(Fn), 0.2 + s * rng.uniform(1.5, 5.0), rng.uniform(y0, y1), 0.12, rng.uniform(0.8, 1.5), rng.uniform(0, 6.3))
    for _ in range(int(n * 2)):
        s = rng.choice((-1, 1))
        put(rng.choice(R), 0.2 + s * rng.uniform(1.0, 4.0), rng.uniform(y0, y1), 0.10, rng.uniform(0.07, 0.30), rng.uniform(0, 6.3))
    y = y0
    while y < y1:                                         # old paving stones, uneven, some missing
        if rng.random() < 0.90:
            two = rng.random() < 0.55
            for x in ((-0.13, 0.52) if two else (0.2,)):
                put(rng.choice(S), x + rng.uniform(-0.06, 0.06), y + rng.uniform(-0.06, 0.06), 0.15,
                    (rng.uniform(0.25, 0.31) if two else rng.uniform(0.40, 0.52), rng.uniform(0.24, 0.30), 0.32),
                    rng.uniform(-0.25, 0.25), rng.uniform(-0.03, 0.03))
        y += rng.uniform(0.60, 0.74)
    for _ in range(int(n * 45)):
        put(lf, rng.gauss(0.2, 1.1), rng.uniform(y0, y1), rng.uniform(0.175, 0.20), rng.uniform(0.025, 0.055), rng.uniform(0, 6.3),
            rng.uniform(-0.4, 0.4))


def rope(x0, x1, y, z, sag=0.22):
    """A thick straw rope with zigzag paper streamers, hung across a gate."""
    rm = mat("rope", (0.23, 0.18, 0.10), 0.95, (0.12, 0.09, 0.05), 30, 0.8)
    pm = mat("paper", (0.50, 0.49, 0.45), 0.9, (0.36, 0.35, 0.31), 5)
    f = lambda u: Vector((x0 + (x1 - x0) * u, y, z - sag * 4 * u * (1 - u)))    # noqa: E731
    for ph in (0, math.pi):
        pts = [f(i / 80) + Vector((0, math.cos(i * 0.9 + ph) * 0.028, math.sin(i * 0.9 + ph) * 0.028)) for i in range(81)]
        cu = bpy.data.curves.new("rope", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", 0.034
        sp = cu.splines.new("POLY")
        sp.points.add(80)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
        cu.materials.append(rm)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("rope", cu))
    for u in (0.2, 0.4, 0.6, 0.8):
        c = f(u) + Vector((0, -0.05, -0.03))
        bm = bmesh.new()
        for k in range(4):
            dx, zz = 0.045 * (k % 2), -0.11 * k
            bm.faces.new([bm.verts.new(c + Vector(v)) for v in ((dx - 0.045, 0.012 * k, zz), (dx + 0.045, 0.012 * k, zz),
                                                                (dx + 0.045, 0.012 * k - 0.01, zz - 0.12), (dx - 0.045, 0.012 * k - 0.01, zz - 0.12))])
        obj("paper", bm, pm, shade=False)

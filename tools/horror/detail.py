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


def loft(name, rings, m, parent, cap=True, closed=True):
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n if closed else n - 1):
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
    hair = mat("w_hair", (0.006, 0.006, 0.007), 0.62)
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
            if j < 6:                                     # a sloping, rounded shoulder
                q = math.sin(math.pi / 2 * (j + 0.15) / 6)
                rx, ry, c = rx * q, ry * q, c + Vector((-s * 0.035 * (1 - q), 0, 0.022 * (1 - q)))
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
    face_mesh(hc, skin, parent)
    tube("w_neck", [Vector((0, -0.02, 1.47)), hc], 0.042, skin, parent)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=hc + Vector((0, 0.012, 0.022)))
    sc = bpy.context.object
    sc.scale, sc.rotation_euler, sc.parent = (0.090, 0.100, 0.118), (0.45, 0, 0), parent
    sc.data.materials.append(mat("w_scalp", (0.004, 0.004, 0.005), 1.0))
    # hair: hundreds of strands from the parting, over the face and down to the waist
    cu = bpy.data.curves.new("w_hair", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0034, 1
    top = hc + Vector((0, -0.025, 0.118))
    for _ in range(950):
        a = rng.uniform(0, 2 * math.pi)
        dx, dy = math.cos(a), math.sin(a)
        if dy < 0 and abs(dx - 0.05) < 0.40 and rng.random() < 0.93:   # the curtain parts over the bowed face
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


def face_mesh(hc, skin, parent):
    """A drawn, bowed face: brow, hollow eyes kept shut, nose, thin mouth, narrow chin. Meant for half shadow."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=72, radius=1)
    g = lambda x, z, cx, cz, sx, sz: math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)    # noqa: E731
    lay = bm.loops.layers.color.new("dark")
    dark = {}
    for v in bm.verts:
        x, y, z = v.co
        k = 1 - 0.30 * max(0, -z) ** 1.5                               # narrow jaw
        d, sh = 0.0, 0.0
        if y < 0:
            d += -0.20 * (g(x, z, 0.36, 0.10, 0.22, 0.15) + g(x, z, -0.36, 0.10, 0.22, 0.15))      # sockets
            d += 0.07 * (g(x, z, 0.36, 0.05, 0.13, 0.06) + g(x, z, -0.36, 0.05, 0.13, 0.06))        # lids
            d += 0.06 * (g(x, z, 0.36, 0.30, 0.26, 0.07) + g(x, z, -0.36, 0.30, 0.26, 0.07))        # brow
            d += 0.20 * g(x, z, 0, -0.18, 0.085, 0.10) + 0.10 * g(x, z, 0, 0.02, 0.07, 0.20)          # nose
            d += -0.07 * (g(x, z, 0.52, -0.32, 0.16, 0.22) + g(x, z, -0.52, -0.32, 0.16, 0.22))    # hollow cheeks
            d += 0.05 * g(x, z, 0, -0.44, 0.19, 0.035) + 0.05 * g(x, z, 0, -0.55, 0.16, 0.035) - 0.06 * g(x, z, 0, -0.495, 0.21, 0.014)
            d += 0.06 * g(x, z, 0, -0.80, 0.22, 0.12)
            sh = 0.85 * (g(x, z, 0.36, 0.06, 0.24, 0.17) + g(x, z, -0.36, 0.06, 0.24, 0.17)) + 0.8 * g(x, z, 0, -0.495, 0.21, 0.025) \
                + 0.4 * (g(x, z, 0.5, -0.35, 0.2, 0.3) + g(x, z, -0.5, -0.35, 0.2, 0.3))
        dark[v] = min(1.0, sh)
        v.co = Vector((x * k * (1 + d * 0.3), y * k - d if y < 0 else y, z))
    for f in bm.faces:
        for lp in f.loops:
            c = 1 - dark[lp.vert]
            lp[lay] = (c, c, c, 1)
    m = skin.copy()
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "dark"
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    nt.links.new(src, mx.inputs["A"])
    nt.links.new(vc.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    o = obj("w_face", bm, m, parent)
    o.location, o.scale, o.rotation_euler = hc, (0.078, 0.094, 0.108), (0.38, 0, 0)
    return o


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


def merged(name, me, spots):
    """Thousands of copies of a small mesh as one object. spots: (x, y, z, size, turn, tilt)."""
    import numpy as np
    n = len(me.vertices)
    v = np.empty(n * 3)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    a = np.array(spots, float)
    c, s, ct, st = np.cos(a[:, 4]), np.sin(a[:, 4]), np.cos(a[:, 5]), np.sin(a[:, 5])
    y, z = v[None, :, 1] * ct[:, None] - v[None, :, 2] * st[:, None], v[None, :, 1] * st[:, None] + v[None, :, 2] * ct[:, None]
    x = np.repeat(v[None, :, 0], len(a), 0)
    k = a[:, 3:4]
    out = np.stack([(x * c[:, None] - y * s[:, None]) * k + a[:, 0:1], (x * s[:, None] + y * c[:, None]) * k + a[:, 1:2], z * k + a[:, 2:3]], -1)
    f = [tuple(p.vertices) for p in me.polygons]
    big = bpy.data.meshes.new(name)
    big.from_pydata(out.reshape(-1, 3).tolist(), [], [tuple(i + n * j for i in q) for j in range(len(a)) for q in f])
    for m in me.materials:
        big.materials.append(m)
    o = bpy.data.objects.new(name, big)
    bpy.context.scene.collection.objects.link(o)
    return o


def undergrowth(rng, y0=-7, y1=40, slabs=True, density=1.0):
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
    n = (y1 - y0) * density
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
    while slabs and y < y1:                               # old paving stones, uneven, some missing
        if rng.random() < 0.90:
            two = rng.random() < 0.55
            for x in ((-0.13, 0.52) if two else (0.2,)):
                put(rng.choice(S), x + rng.uniform(-0.06, 0.06), y + rng.uniform(-0.06, 0.06), 0.15,
                    (rng.uniform(0.25, 0.31) if two else rng.uniform(0.40, 0.52), rng.uniform(0.24, 0.30), 0.32),
                    rng.uniform(-0.25, 0.25), rng.uniform(-0.03, 0.03))
        y += rng.uniform(0.60, 0.74)
    for _ in range(int(n * 45) if slabs else 0):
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


# ---------------------------------------------------------------- trees and lanterns
def tree_mesh(rng, m, moss):
    """An old cedar: flared roots, a trunk that is never quite straight or round, crooked branches with twigs."""
    bm = bmesh.new()
    h, r0 = rng.uniform(11, 16), rng.uniform(0.22, 0.40)
    o = Vector((rng.uniform(0, 99), rng.uniform(0, 99), 0))
    lobes, ph = rng.randint(4, 6), rng.uniform(0, 6)
    axis = lambda z: Vector((0.35 * noise.noise((z * 0.22, o.x, 0)), 0.35 * noise.noise((z * 0.22, o.y, 7)), z))   # noqa: E731
    base = axis(0)

    def rad(z):
        return r0 * (1 - 0.72 * z / h)
    n, prev = 28, None
    zs = [-0.3, 0, 0.08, 0.18, 0.32, 0.5, 0.75, 1.0, 1.35, 1.7, 2.1, 2.6, 3.2, 3.9, 4.7, 5.6, 6.7, 8, 9.5, h]
    for z in zs:
        c, row = axis(z) - Vector((base.x, base.y, 0)), []
        fl = math.exp(-max(z, 0) * 2.6)
        for i in range(n):
            a = 2 * math.pi * i / n
            r = rad(max(z, 0)) * (1 + fl * (0.35 + 0.75 * max(0, math.cos(a * lobes + ph)) ** 2)
                                  + 0.10 * noise.noise((math.cos(a) * 2 + o.x, math.sin(a) * 2, z * 0.5)))
            row.append(bm.verts.new(c + Vector((math.cos(a) * r, math.sin(a) * r, 0))))
        if prev:
            for i in range(n):
                f = bm.faces.new((prev[i], prev[(i + 1) % n], row[(i + 1) % n], row[i]))
                f.material_index = 1 if z < 0.6 and rng.random() < 0.55 else 0
        prev = row

    def limb(p, d, L, r, depth):
        seg, rows, q = 7, [], p.copy()
        for k in range(seg + 1):
            u = k / seg
            x = d.cross(Vector((0.3, 0.2, 1))).normalized()
            y = d.cross(x).normalized()
            rr = r * (1 - 0.88 * u)
            rows.append([bm.verts.new(q + x * math.cos(t) * rr + y * math.sin(t) * rr) for t in
                         [2 * math.pi * i / 6 for i in range(6)]])
            if depth and k in (3, 4, 5, 6):
                s = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(-0.1, 0.5))).normalized()
                limb(q, (d + s * 0.9).normalized(), L * rng.uniform(0.25, 0.45), rr * 0.65, depth - 1)
            d = (d + Vector((rng.gauss(0, 0.16), rng.gauss(0, 0.16), rng.gauss(-0.03, 0.12)))).normalized()
            q = q + d * L / seg
        for a, b in zip(rows, rows[1:]):
            for i in range(6):
                bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]))
    for _ in range(rng.randint(7, 11)):
        z, a = rng.uniform(2.4, h * 0.85), rng.uniform(0, 6.283)
        c = axis(z) - Vector((base.x, base.y, 0))
        limb(c, Vector((math.cos(a), math.sin(a), rng.uniform(-0.35, 0.45))).normalized(), rng.uniform(1.0, 2.6),
             rad(z) * rng.uniform(0.16, 0.28), 2)
    me = bpy.data.meshes.new("tree")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    me.materials.append(moss)
    return me


def forest(rng, bark, y0=-12, y1=52, keep=None, xmin=2.0, count=170):
    moss = mat("treemoss", (0.030, 0.034, 0.016), 0.95, (0.022, 0.018, 0.013), 16, 1.0)
    V = [tree_mesh(rng, bark, moss) for _ in range(9)]
    spots = []
    for _ in range(900):
        x = 0.2 + rng.choice((-1, 1)) * (xmin + 13 * rng.random() ** 1.3)
        y = rng.uniform(y0, y1)
        if any((x - a) ** 2 + (y - b) ** 2 < 1.15 ** 2 for a, b in spots) or (keep and any(
                (x - a) ** 2 + (y - b) ** 2 < 1.3 ** 2 for a, b in keep)):
            continue
        spots.append((x, y))
        s = rng.uniform(0.75, 1.25)
        put(rng.choice(V), x, y, 0.08, s, rng.uniform(0, 6.283))
        if len(spots) >= count:
            break


def lantern(x, y, stone, dark, glow, rng):
    """A carved six-sided stone lantern: footing, shaft with rings, platform, fire box with paper windows, upturned
    roof, jewel. Returns the objects that must not block the flame's light."""
    turn = rng.uniform(-0.06, 0.06)
    e = bpy.data.objects.new("lantern", None)
    e.location, e.rotation_euler = (x, y, 0), (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), turn)
    bpy.context.scene.collection.objects.link(e)

    def hexa(rows, name, m, n=6, lift=0.0, sub=8):
        """rows: (z, radius). Six-sided rings with softened corners; lift raises the corners (roof)."""
        rings = []
        for z, r, *k in rows:
            up, ring = (k[0] if k else 0.0), []
            for i in range(n * sub):
                a = 2 * math.pi * i / (n * sub) + math.pi / 6
                u = (i % sub) / sub                      # position along one side
                ang = (u - 0.5) * 2 * math.pi / n
                flat = math.cos(math.pi / n) / math.cos(ang)
                corner = abs(u - 0.5) * 2
                rr = r * min(flat, 0.985)
                p = Vector((math.cos(a) * rr, math.sin(a) * rr, z + up * corner ** 3))
                p += Vector((1, 1, 0.6)) * 0.004 * noise.noise(p * 14 + Vector((x, y, 0)))
                ring.append(p)
            rings.append(ring)
        o = loft(name, rings, m, e)
        for f in o.data.polygons:
            f.use_smooth = False
        return o
    hexa([(-0.1, 0.42), (0.10, 0.42), (0.13, 0.39), (0.20, 0.37), (0.24, 0.30), (0.28, 0.22)], "l_base", stone)
    pro = [(0.26, 0.155), (0.31, 0.165), (0.34, 0.15), (0.36, 0.125), (0.60, 0.118), (0.62, 0.135), (0.66, 0.14), (0.68, 0.135),
           (0.70, 0.118), (0.93, 0.122), (0.95, 0.15), (0.99, 0.165)]
    loft("l_shaft", [[(math.cos(t) * r, math.sin(t) * r, z) for t in [2 * math.pi * i / 32 for i in range(32)]]
                     for z, r in pro], stone, e)
    hexa([(0.97, 0.18), (1.03, 0.30), (1.07, 0.335), (1.14, 0.335), (1.155, 0.30)], "l_plate", stone)
    open_ = [hexa([(1.15, 0.225), (1.19, 0.225)], "l_sill", stone), hexa([(1.47, 0.225), (1.52, 0.24)], "l_head", stone)]
    for i in range(6):                                                     # corner posts and glowing paper
        a = 2 * math.pi * i / 6 + math.pi / 6
        bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * 0.205, math.sin(a) * 0.205, 1.33))
        p = bpy.context.object
        p.scale, p.rotation_euler, p.parent = (0.045, 0.055, 0.30), (0, 0, a), e
        p.data.materials.append(stone)
        b = a + math.pi / 6
        bpy.ops.mesh.primitive_plane_add(size=1, location=(math.cos(b) * 0.165, math.sin(b) * 0.165, 1.33), rotation=(math.pi / 2, 0, b + math.pi / 2))
        w = bpy.context.object
        w.scale, w.parent = (0.19, 0.29, 1), e
        w.data.materials.append(glow)
        open_ += [p, w]
        for q in (-0.033, 0.033):                                          # thin wooden lattice over the paper
            c = Vector((math.cos(b), math.sin(b), 0)) * 0.176 + Vector((-math.sin(b), math.cos(b), 0)) * q
            open_.append(tube("l_lat", [c + Vector((0, 0, 1.18)), c + Vector((0, 0, 1.33)), c + Vector((0, 0, 1.48))], 0.0045, dark, e))
        c0, s0 = Vector((math.cos(b), math.sin(b), 0)) * 0.176 + Vector((0, 0, 1.33)), Vector((-math.sin(b), math.cos(b), 0)) * 0.10
        open_.append(tube("l_lat", [c0 - s0, c0, c0 + s0], 0.0045, dark, e))
    hexa([(1.50, 0.25), (1.52, 0.46, 0.05), (1.545, 0.50, 0.075), (1.585, 0.495, 0.075), (1.62, 0.38, 0.03), (1.67, 0.26, 0.01),
          (1.73, 0.16), (1.79, 0.095)], "l_roof", stone)
    jw = [(1.78, 0.085), (1.80, 0.10), (1.82, 0.07), (1.845, 0.082), (1.875, 0.088), (1.91, 0.066), (1.94, 0.028), (1.955, 0.004)]
    loft("l_jewel", [[(math.cos(t) * r, math.sin(t) * r, z) for t in [2 * math.pi * i / 24 for i in range(24)]]
                     for z, r in jw], stone, e)
    return open_

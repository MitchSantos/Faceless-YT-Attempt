"""High noon in the wheat: a ripe field, a dry path, one tree, a village church with an empty belfry, a farmhouse and its kitchen,
the Woman at Noon and the grandmother."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import detail as D
import plains as P
import village as V


def scatter(name, me, spots):
    """Real instances: one small face per spot carries a copy of the mesh. spots: x, y, z, scale, turn."""
    vs, fs = [], []
    for i, (x, y, z, s, a) in enumerate(spots):
        c, n = math.cos(a) * s / 2, math.sin(a) * s / 2
        vs += [(x - c + n, y - n - c, z), (x + c + n, y + n - c, z), (x + c - n, y + n + c, z), (x - c - n, y - n + c, z)]
        fs.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
    m = bpy.data.meshes.new(name)
    m.from_pydata(vs, [], fs)
    p = bpy.data.objects.new(name, m)
    p.instance_type, p.use_instance_faces_scale, p.instance_faces_scale = "FACES", True, 1.0
    p.show_instancer_for_render = False
    bpy.context.scene.collection.objects.link(p)
    o = bpy.data.objects.new(name + "_one", me)
    o.parent = p
    bpy.context.scene.collection.objects.link(o)
    return p


def clump(rng, mats, stalks=16, spread=0.13, h=(0.92, 1.16)):
    """A handful of ripe wheat: stalks that bow under the ear, long awns, dry leaves."""
    bm = bmesh.new()
    for _ in range(stalks):
        a, r = rng.uniform(0, 6.283), spread * math.sqrt(rng.random())
        o, H = Vector((math.cos(a) * r, math.sin(a) * r, 0)), rng.uniform(*h)
        b, bow = rng.gauss(0.6, 0.9), rng.uniform(0.05, 0.22)
        d = Vector((math.cos(b), math.sin(b), 0))
        ax = lambda u: o + Vector((0, 0, H * u)) + d * bow * u ** 2.6    # noqa: E731
        w = Vector((-d.y, d.x, 0)) * 0.0019
        prev = None
        for k in range(6):
            p = ax(k / 5 * 0.93)
            row = [bm.verts.new(p + w), bm.verts.new(p - w)]
            if prev:
                bm.faces.new((prev[0], prev[1], row[1], row[0]))
            prev = row
        t = (ax(1.0) - ax(0.93)).normalized()
        n = t.cross(d).normalized() if t.cross(d).length > 1e-3 else Vector((1, 0, 0))
        q = t.cross(n)
        L, rows = rng.uniform(0.075, 0.105), []
        droop = d * rng.uniform(0.01, 0.05) + Vector((0, 0, -rng.uniform(0, 0.02)))
        ex = lambda u: ax(0.93) + t * L * u + droop * u * u    # noqa: E731
        for i in range(7):                                     # the ear: plump grains in rows
            u = i / 6
            rr = 0.0082 * math.sin(math.pi * min(1, 0.12 + u * 0.86)) ** 0.6 * (1.12 if i % 2 else 0.90)
            rows.append([bm.verts.new(ex(u) + n * math.cos(g) * rr + q * math.sin(g) * rr * 0.8) for g in [2 * math.pi * j / 6 + (i % 2) * 0.5 for j in range(6)]])
        for A, B in zip(rows, rows[1:]):
            for j in range(6):
                bm.faces.new((A[j], A[(j + 1) % 6], B[(j + 1) % 6], B[j])).material_index = 1
        for _ in range(9):
            u, g = rng.uniform(0.15, 1), rng.uniform(0, 6.283)
            s = n * math.cos(g) + q * math.sin(g)
            p = ex(u) + s * 0.006
            e = p + (t + s * 0.35).normalized() * rng.uniform(0.05, 0.10)
            f = bm.faces.new([bm.verts.new(x) for x in (p - q * 0.0007, p + q * 0.0007, e)])
            f.material_index = 1
        if rng.random() < 0.75:                                # a dry leaf
            p, g, l = ax(rng.uniform(0.25, 0.7)), rng.uniform(0, 6.283), rng.uniform(0.12, 0.26)
            s = Vector((math.cos(g), math.sin(g), 0))
            c = Vector((-s.y, s.x, 0)) * 0.0045
            m1, m2 = p + s * l * 0.5 + Vector((0, 0, l * 0.25)), p + s * l + Vector((0, 0, -l * 0.35))
            v = [bm.verts.new(x) for x in (p - c, p + c, m1 + c, m1 - c, m2)]
            bm.faces.new(v[:4])
            bm.faces.new((v[3], v[2], v[4]))
    me = bpy.data.meshes.new("wheat")
    bm.to_mesh(me)
    bm.free()
    for x in mats:
        me.materials.append(x)
    return me


def _translucent(m, k=0.35):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.0
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def field(rng, keep, y0=-26, y1=118):
    """keep(x, y) -> True where nothing grows."""
    ms = [_translucent(D.mat("stalk", (0.66, 0.46, 0.17), 0.55, (0.48, 0.33, 0.12), 3)), _translucent(D.mat("ear", (0.74, 0.49, 0.17), 0.6, (0.52, 0.31, 0.09), 60))]
    for k in range(5):
        near, far = [], []
        me = clump(rng, ms)
        for _ in range(4200):
            x, y = 0.2 + rng.choice((-1, 1)) * (0.42 + 6.2 * rng.random() ** 1.5), rng.uniform(y0, 34)
            if not keep(x, y):
                near.append((x, y, 0, rng.uniform(0.88, 1.10) * (0.90 if abs(x - 0.2) < 0.55 else 1), rng.uniform(0, 6.283)))
        big = clump(rng, ms, 22, 0.30)
        for _ in range(5200):
            y = rng.uniform(y0, y1)
            x = rng.uniform(-30, 30) if y > 34 else 0.2 + rng.choice((-1, 1)) * rng.uniform(5.5, 28)
            if not keep(x, y) and not (y > 34 and abs(x - 0.2) < 0.5):
                far.append((x, y, 0, rng.uniform(0.9, 1.12), rng.uniform(0, 6.283)))
        scatter("wheat", me, near), scatter("wheatfar", big, far)
    # the carpet of ears further out
    top = D.mat("carpet", (0.62, 0.42, 0.15), 0.9, (0.36, 0.225, 0.07), 1.3, 1.0)
    def f(u, v):
        x, y = -190 + 380 * u, 22 + 260 * v ** 1.6
        z = 0.90 + 0.045 * V.nz(x, y, 1.7) + 0.05 * V.nz(x, y, 0.12, 4) - 0.9 * (np.abs(x - 0.2) < 0.7) * (y < 90)
        return x, y, z
    V.grid("carpet", 420, 520, f, top)
    for sx in (-1, 1):
        def g(u, v, sx=sx):
            x, y = 0.2 + sx * (24 + 170 * u ** 1.3), -30 + 60 * v
            return x, y, 0.90 + 0.05 * V.nz(x, y, 1.7) + 0.05 * V.nz(x, y, 0.12, 4)
        o = V.grid("carpet", 160, 160, g, top)
        if sx < 0:
            o.data.flip_normals()
    # far trees along the edge of the fields
    hed = D.mat("hedge", (0.105, 0.135, 0.075), 1.0, (0.070, 0.095, 0.050), 0.5, 0.0)
    for k in range(120):
        a = rng.uniform(-1.25, 1.25)
        r = rng.uniform(190, 235)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1, location=(math.sin(a) * r, math.cos(a) * r, rng.uniform(0, 1.5)))
        o = bpy.context.object
        s = rng.uniform(2.5, 6)
        o.scale, o.name = (s * 1.6, s * 1.3, s), "hedge"
        for v in o.data.vertices:
            q = v.co + Vector((k * 3.1, 0, 0))
            v.co *= 1 + 0.30 * noise.noise(q * 2.2) + 0.16 * noise.noise(q * 6) + 0.10 * noise.noise(q * 14)
        o.data.shade_smooth()
        o.data.materials.append(hed)


def path(y0, y1):
    m = D.mat("dust", (0.52, 0.41, 0.28), 1.0, (0.40, 0.30, 0.20), 4, 0.7)

    def f(u, v):
        y = y0 + (y1 - y0) * v
        q = u * 2 - 1
        k = np.abs(q)
        x = 0.2 + q * (0.66 + 0.09 * V.nz(y, y * 0 + np.sign(q) * 5, 0.9) * k + 0.035 * V.nz(y, y * 0 + np.sign(q) * 9, 4.0) * k)
        rut = 0.03 * np.clip((y - y0 - 0.9) / 1.6, 0, 1)      # trodden flat at the doorstep
        return x, y, 0.004 + 0.012 * V.nz(x, y, 2.4) + 0.006 * V.nz(x, y, 9, 3) - rut * np.exp(-((k - 0.45) / 0.22) ** 2) + 0.018 * np.exp(-((k - 0.80) / 0.13) ** 2) - 0.075 * np.clip((k - 0.80) / 0.20, 0, 1) ** 1.6
    V.grid("road", 60, int((y1 - y0) / 0.06), f, m)
    g = D.mat("soil", (0.36, 0.27, 0.17), 1.0, (0.27, 0.19, 0.12), 5, 0.6)
    def soil(u, v):                                            # sinks a little under the path, or it shows through the ruts
        x, y = -45 + 90 * u, -46 + 100 * v
        return x, y, -0.012 + 0.012 * V.nz(x, y, 1.1) - 0.055 * np.exp(-((x - 0.2) / 0.50) ** 2) * (y > y0 - 0.5)
    V.grid("ground2", 440, 260, soil, g)
    # dry clods and cracks' worth of small stones
    r = random.Random(4)
    rk = [D.rock_mesh(random.Random(60 + k), m, 0.7) for k in range(4)]
    for k in range(4):
        D.merged("clods", rk[k], [(0.2 + r.gauss(0, 0.30), r.uniform(y0, 30), 0.0, r.uniform(0.006, 0.022), r.uniform(0, 6), 0) for _ in range(420)])


LOBES = [(0, 0, 5.3, 1.45), (1.35, 0.3, 4.6, 1.15), (-1.45, -0.2, 4.5, 1.20), (0.3, 1.4, 4.4, 1.2), (-0.2, -1.4, 4.2, 1.1), (0.5, -0.2, 6.2, 0.95), (-0.9, 0.7, 5.6, 0.95), (2.1, -0.5, 3.7, 0.75), (-2.2, 0.4, 3.6, 0.80), (0.9, -1.7, 3.6, 0.7)]


def tree(x, y, rng, s=0.52):
    """One old lime tree with a full crown. Returns its objects (they lose their shadow when she comes)."""
    bark = D.mat("lbark", (0.20, 0.155, 0.115), 0.95, (0.12, 0.09, 0.066), 9, 1.0)
    o = [D.put(D.tree_mesh(random.Random(8), bark, bark), x, y, 0, s, 1.1)]
    lf = D.mat("lleaf", (0.115, 0.215, 0.045), 0.45, (0.19, 0.27, 0.06), 3)
    for k in range(3):
        bm = bmesh.new()
        for _ in range(85):
            c = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.8))) * 0.17
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(-0.4, 0.6))).normalized()
            n = d.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
            L = rng.uniform(0.05, 0.085)
            bm.faces.new([bm.verts.new(p) for p in (c, c + d * L * 0.4 + n * L * 0.36, c + d * L, c + d * L * 0.4 - n * L * 0.36)])
        me = bpy.data.meshes.new("lleaves")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(lf)
        sp = []
        while len(sp) < 760:
            lx, ly, lz, lr = rng.choice(LOBES)
            v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * rng.uniform(0.55, 1.0) ** 0.5
            sp.append((x + lx + v.x * lr, y + ly + v.y * lr, lz + v.z * lr * 0.80, rng.uniform(0.8, 1.45), rng.uniform(0, 6.283)))
        p = scatter("lleaf", me, sp)
        o += [p, p.children[0]]
    return o


def church(x, y):
    """A small white wooden village church; the belfry is open on four sides and there is no bell in it."""
    wd = D.mat("cwood", (0.66, 0.63, 0.57), 0.85, (0.50, 0.47, 0.42), 1.1, 0.4)
    rf = D.mat("croof", (0.20, 0.165, 0.14), 0.9, (0.13, 0.105, 0.09), 2.2, 0.7)
    dk = D.mat("cdark", (0.05, 0.043, 0.038), 1.0)
    ob = D.mat("coldbeam", (0.17, 0.135, 0.105), 0.95, (0.10, 0.08, 0.062), 6, 0.8)
    ir = D.mat("ciron", (0.10, 0.055, 0.036), 0.8, (0.055, 0.034, 0.026), 14, 0.6)
    V.box("c_nave", (x, y + 8.5, 2.6), (6.4, 11, 5.2), wd)
    bm = bmesh.new()
    v = [bm.verts.new((x + a, y + b, c)) for a, b, c in ((-3.7, 2.7, 5.0), (3.7, 2.7, 5.0), (0, 2.7, 9.0), (-3.7, 14.3, 5.0), (3.7, 14.3, 5.0), (0, 14.3, 9.0))]
    for q in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)):
        bm.faces.new([v[i] for i in q])
    D.obj("c_roof", bm, rf, shade=False)
    h, t, B = 1.65, 0.24, 9.2                                 # half width, wall, belfry floor
    V.box("c_tower", (x, y + 1.6, B / 2), (2 * h, 2 * h, B), wd)
    V.box("c_door", (x, y + 1.6 - h - 0.02, 1.15), (1.15, 0.06, 2.3), dk)
    V.box("c_win", (x, y + 1.6 - h - 0.02, 5.4), (0.55, 0.06, 1.1), dk)
    V.box("c_floor", (x, y + 1.6, B + 0.05), (2 * h + 0.3, 2 * h + 0.3, 0.16), ob)
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.box("c_post", (x + sx * (h - t / 2), y + 1.6 + sy * (h - t / 2), B + 1.15), (t, t, 2.2), wd)
    for sx, sy in ((0, -1), (0, 1), (-1, 0), (1, 0)):          # rails and lintels
        for zz, hh in ((B + 0.62, 0.10), (B + 0.34, 0.07), (B + 2.12, 0.30)):
            V.box("c_rail", (x + sx * (h - t / 2), y + 1.6 + sy * (h - t / 2), zz), ((2 * h - 2 * t) if sx == 0 else 0.10, (2 * h - 2 * t) if sy == 0 else 0.10, hh), wd)
        for s in (-1, 1):                                      # braces make the arch
            a = Vector((x + sx * (h - t / 2) + (s * (h - t) if sx == 0 else 0), y + 1.6 + sy * (h - t / 2) + (s * (h - t) if sy == 0 else 0), B + 1.42))
            b = Vector((x + sx * (h - t / 2) + (s * (h - t - 0.62) if sx == 0 else 0), y + 1.6 + sy * (h - t / 2) + (s * (h - t - 0.62) if sy == 0 else 0), B + 2.02))
            D.tube("c_brace", [a, (a + b) / 2 + Vector((0, 0, 0.09)), b], 0.055, wd, None)
    bm = bmesh.new()
    n = 8
    prof = [(B + 2.27, 2.55), (B + 2.36, 2.50), (B + 3.0, 1.62), (B + 3.8, 1.02), (B + 4.8, 0.52), (B + 6.0, 0.16), (B + 6.7, 0.02)]
    rows = [[bm.verts.new((x + math.cos(2 * math.pi * k / n + math.pi / 8) * r, y + 1.6 + math.sin(2 * math.pi * k / n + math.pi / 8) * r, z)) for k in range(n)] for z, r in prof]
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rows[0][::-1])
    D.obj("c_spire", bm, rf, shade=False)
    D.tube("c_rod", [Vector((x, y + 1.6, B + 6.6)), Vector((x, y + 1.6, B + 7.1)), Vector((x, y + 1.6, B + 7.6))], 0.035, ir, None)
    V.box("c_bar", (x, y + 1.6, B + 7.25), (0.50, 0.05, 0.05), ir)
    # inside the belfry: the beam that carried it, two rusted straps, a cut rope, a brighter patch on the floor
    V.box("c_beam", (x, y + 1.6, B + 1.86), (2 * h - 0.1, 0.24, 0.26), ob, 0.02)
    for s in (-1, 1):
        D.tube("c_strap", [Vector((x + s * 0.20, y + 1.45, B + 1.98)), Vector((x + s * 0.20, y + 1.45, B + 1.66)), Vector((x + s * 0.17, y + 1.52, B + 1.50)), Vector((x + s * 0.12, y + 1.56, B + 1.44))], 0.020, ir, None)
    rp = D.mat("crope", (0.42, 0.34, 0.22), 1.0, (0.28, 0.22, 0.14), 30, 0.8)
    D.tube("c_rope", [Vector((x + 0.62, y + 1.44, B + 1.80)), Vector((x + 0.63, y + 1.42, B + 1.45)), Vector((x + 0.60, y + 1.40, B + 1.12))], 0.017, rp, None)
    for k in range(9):
        a = 2 * math.pi * k / 9
        D.tube("c_fray", [Vector((x + 0.60, y + 1.40, B + 1.14)), Vector((x + 0.60 + 0.02 * math.cos(a), y + 1.40 + 0.02 * math.sin(a), B + 1.08)), Vector((x + 0.60 + 0.045 * math.cos(a), y + 1.40 + 0.045 * math.sin(a), B + 1.01))], 0.0032, rp, None)
    return B


def linen(name, col, col2, bump=0.25):
    return D.mat(name, col, 0.95, col2, 42, bump)


def _hood(parent, hc, m, brim=0.045, s=1.0, tails=True, seed=1):
    """A kerchief tied under the chin; open to the front (-Y)."""
    rows = []
    for i in range(46):
        p = math.radians(3 + 148 * i / 45)
        k = min(1, max(0, (p - 0.80) / 0.55))
        am = math.pi - (math.pi - math.radians(119)) * k * k * (3 - 2 * k)
        row = []
        for j in range(72):
            u = -1 + 2 * j / 71
            a = u * am
            f = 1 + 0.030 * noise.noise((math.sin(a) * 2.5 + seed, math.cos(a) * 2.5, p * 3)) + 0.010 * math.sin(a * 9 + p * 4)
            r = math.sin(min(p, 2.2)) + max(0, p - 2.2) * 0.55
            x, y, z = math.sin(a) * r * 0.112 * f, math.cos(a) * r * 0.132 * f + 0.012, math.cos(p) * 0.152
            if p > 2.0:
                z -= (p - 2.0) * 0.10
            front = max(0, abs(u) - 0.80) / 0.20
            y -= brim * k * front ** 1.5
            if abs(u) > 0.97:
                x *= 0.965                                     # the hem turns in
            row.append(hc + Vector((x, y, z)) * s)
        rows.append(row)
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for j in range(71):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    o = D.obj("n_hood", bm, m, parent)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0035
    if tails:
        k = hc + Vector((0, -0.088, -0.168)) * s
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=k)
        q = bpy.context.object
        q.scale, q.parent, q.name = (0.026 * s, 0.018 * s, 0.020 * s), parent, "n_knot"
        q.data.materials.append(m)
        for sx in (-1, 1):
            D.tube("n_tail", [k, k + Vector((sx * 0.030, -0.018, -0.055)) * s, k + Vector((sx * 0.046, -0.006, -0.150)) * s], 0.017 * s, m, parent, flat=1.0)
    return o


def _face(parent, hc, skin):
    """A still, sun-bleached face with shut eyes. Key 'smile' lifts the corners of the mouth, a little further than they should go."""
    def shape(sm):
        g = lambda x, z, cx, cz, sx, sz: math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)    # noqa: E731
        mz = lambda x: -0.500 + sm * (0.98 * min(abs(x), 0.56) ** 3.3 + 0.03 * x - 0.010)    # noqa: E731
        wd = 0.19 + 0.31 * sm

        def f(x, y, z):
            k = 1 - 0.27 * max(0, -z) ** 1.6
            d = dk = 0.0
            if y < 0:
                m0 = mz(x)
                line = math.exp(-(x / wd) ** 4)
                d += -0.17 * (g(x, z, 0.36, 0.10, 0.22, 0.14) + g(x, z, -0.36, 0.10, 0.22, 0.14)) + 0.095 * (g(x, z, 0.36, 0.055, 0.14, 0.075) + g(x, z, -0.36, 0.055, 0.14, 0.075))
                d += 0.05 * (g(x, z, 0.36, 0.30, 0.27, 0.06) + g(x, z, -0.36, 0.30, 0.27, 0.06)) + 0.21 * g(x, z, 0, -0.19, 0.082, 0.095) + 0.11 * g(x, z, 0, 0.02, 0.065, 0.21)
                d += (-0.05 + 0.13 * sm) * (g(x, z, 0.56, -0.24, 0.15, 0.13) + g(x, z, -0.56, -0.24, 0.15, 0.13)) - 0.055 * sm * (g(x, z, 0.50, -0.42, 0.05, 0.12) + g(x, z, -0.50, -0.42, 0.05, 0.12))
                d += line * (0.050 * math.exp(-((z - m0 - 0.050) / 0.034) ** 2) + 0.056 * math.exp(-((z - m0 + 0.055) / 0.040) ** 2) - 0.065 * math.exp(-((z - m0) / 0.014) ** 2))
                d += 0.06 * g(x, z, 0, -0.80, 0.22, 0.12)
                ex = lambda s_: math.exp(-((x - s_ * 0.36) / 0.155) ** 4) * math.exp(-((z - 0.020 + 0.9 * (x - s_ * 0.36) ** 2) / 0.016) ** 2)    # noqa: E731
                dk = min(1, 0.92 * line * math.exp(-((z - m0) / 0.020) ** 2) + 0.80 * (ex(1) + ex(-1)) + 0.30 * (g(x, z, 0.36, 0.10, 0.24, 0.16) + g(x, z, -0.36, 0.10, 0.24, 0.16)))
            return (x * k * (1 + d * 0.3), y * k - d if y < 0 else y, z), dk
        return f
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=120, radius=1)
    A, B = shape(0.0), shape(1.0)
    base = [tuple(v.co) for v in bm.verts]
    lay = [bm.loops.layers.color.new(n) for n in ("dark0", "dark1")]
    a, b = [A(*p) for p in base], [B(*p) for p in base]
    bm.verts.index_update()
    for v in bm.verts:
        v.co = a[v.index][0]
    for f in bm.faces:
        for lp in f.loops:
            for L, q in zip(lay, (a, b)):
                c = 1 - q[lp.vert.index][1]
                lp[L] = (c, c, c, 1)
    m = skin.copy()
    nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = bs.inputs["Base Color"].links[0].from_socket
    vc = []
    for n in ("dark0", "dark1"):
        q = nt.nodes.new("ShaderNodeVertexColor")
        q.layer_name = n
        vc.append(q)
    def mix(kind, fac):
        q = nt.nodes.new("ShaderNodeMix")
        q.data_type, q.blend_type = "RGBA", kind
        q.inputs["Factor"].default_value = fac
        return q
    s, mu = mix("MIX", 0.0), mix("MULTIPLY", 1.0)
    nt.links.new(vc[0].outputs["Color"], s.inputs["A"]), nt.links.new(vc[1].outputs["Color"], s.inputs["B"])
    nt.links.new(src, mu.inputs["A"]), nt.links.new(s.outputs["Result"], mu.inputs["B"]), nt.links.new(mu.outputs["Result"], bs.inputs["Base Color"])
    o = D.obj("n_face", bm, m, parent)
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="smile")
    for i, q in enumerate(b):
        k.data[i].co = q[0]
    o.location, o.scale, o.rotation_euler = hc, (0.080, 0.097, 0.122), (0.06, 0, 0)
    return k, s.inputs["Factor"]


def sickle(parent):
    ir = D.mat("n_blade", (0.42, 0.41, 0.40), 0.30, (0.24, 0.20, 0.17), 22, 0.2)
    ir.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.92
    wd = D.mat("n_grip", (0.24, 0.15, 0.085), 0.7, (0.15, 0.09, 0.05), 14, 0.4)
    D.tube("n_handle", [Vector((-0.070, 0, 0)), Vector((0.0, 0, 0.003)), Vector((0.080, 0, 0))], 0.0165, wd, parent)
    bm, c, n, prev = bmesh.new(), Vector((0.155, 0, 0.165)), 54, None
    for i in range(n + 1):
        u = i / n
        a = math.radians(-118 + 262 * u)
        R = 0.182 + 0.030 * math.sin(math.pi * u)
        w = 0.004 + 0.034 * math.sin(math.pi * min(1, 0.10 + u * 0.90)) ** 0.8
        d = Vector((math.cos(a), 0, math.sin(a)))
        row = [bm.verts.new(c + d * R + Vector((0, s * 0.0016, 0))) for s in (-1, 1)] + [bm.verts.new(c + d * (R - w))]
        if prev:
            for j in range(3):
                bm.faces.new((prev[j], prev[(j + 1) % 3], row[(j + 1) % 3], row[j]))
        prev = row
    D.obj("n_sickle", bm, ir, parent, shade=False)
    D.tube("n_tang", [Vector((0.075, 0, 0)), Vector((0.082, 0, 0.002)), Vector((0.094, 0, -0.004))], 0.008, ir, parent)


class Lady:
    """About 2.15 m of white linen. pose(x, y, heading, nod, turn, smile, step, arm)"""

    def __init__(self, sc):
        E = lambda n, loc, par: self._empty(sc, n, loc, par)    # noqa: E731
        cl = linen("n_linen", (0.80, 0.77, 0.70), (0.68, 0.64, 0.56))
        kc = linen("n_kerchief", (0.84, 0.81, 0.75), (0.72, 0.68, 0.60))
        red = D.mat("n_red", (0.40, 0.045, 0.035), 0.95, (0.26, 0.03, 0.025), 60, 0.4)
        skin = D.mat("n_skin", (0.50, 0.40, 0.33), 0.6, (0.42, 0.32, 0.26), 40, 0.06)
        self.root = E("lady", (0, 0, 0), None)
        n, rings = 150, []
        prof = [(0.05, 0.350, 0.300, 0.03, 0.048), (0.50, 0.285, 0.240, 0.02, 0.036), (1.00, 0.205, 0.165, 0.01, 0.018), (1.19, 0.150, 0.118, 0.0, 0.004), (1.40, 0.180, 0.125, 0.0, 0.006),
                (1.56, 0.200, 0.112, 0.0, 0.004), (1.66, 0.150, 0.090, -0.005, 0.0), (1.72, 0.070, 0.066, -0.012, 0.0), (1.80, 0.050, 0.052, -0.02, 0.0)]
        for j in range(96):
            z = 0.05 + 1.75 * j / 95
            w, dp, yc, fo = D.interp(prof, z)
            r = []
            for i in range(n):
                a = 2 * math.pi * i / n
                f = fo * (math.sin(a * 13 + 1.6 * noise.noise((a * 0.9, z * 1.1, 1))) + 0.8 * noise.noise((math.cos(a) * 3, math.sin(a) * 3, z * 0.8)))
                r.append((math.cos(a) * (w + f), yc + math.sin(a) * (dp + f), z + (0.02 * noise.noise((math.cos(a) * 5, math.sin(a) * 5, 3)) if j == 0 else 0)))
            rings.append(r)
        D.loft("n_dress", rings, cl, self.root, cap=False)
        me = bpy.data.objects["n_dress"].data
        me.materials.append(red)
        for p in me.polygons:                                  # embroidery: two thin bands above the hem
            z = p.center.z
            if 0.135 < z < 0.165 or 0.195 < z < 0.205:
                p.material_index = 1
        D.loft("n_belt", [[(math.cos(2 * math.pi * i / 70) * (0.158 + 0.004 * math.sin(k * 1.6)), math.sin(2 * math.pi * i / 70) * (0.126 + 0.004 * math.sin(k * 1.6)), 1.165 + 0.010 * k) for i in range(70)] for k in range(6)], red, self.root, cap=False)
        for s, L in ((0.012, 0.34), (0.045, 0.28)):
            D.tube("n_beltend", [Vector((s, -0.135, 1.18)), Vector((s + 0.01, -0.175, 1.18 - L * 0.5)), Vector((s + 0.012, -0.205, 1.18 - L))], 0.010, red, self.root, flat=1.0)
        self.arms = []
        for s in (-1, 1):
            a = E("n_arm", (s * 0.190, 0.0, 1.585), self.root)
            rs = []
            for j in range(34):
                k = j / 33
                c = Vector((s * (0.02 + 0.045 * k), -0.01 - 0.025 * k, 0.02 - 0.60 * k))
                rr = 0.060 - 0.016 * k + 0.034 * max(0, k - 0.35)
                if j < 7:
                    rr *= math.sin(math.pi / 2 * (j + 0.4) / 7) ** 0.7
                rr *= 1 - 0.36 * max(0, (k - 0.90) / 0.10) ** 1.5
                pl = 0.045 + 0.05 * max(0, k - 0.6) + 0.05 * max(0, 0.25 - k)
                rs.append([(c.x + math.cos(q) * rr * (1 + pl * math.sin(11 * q + 1.2 * math.sin(k * 5)) + 0.05 * math.sin(2 * q + k * 5)), c.y + math.sin(q) * rr * (1 + pl * math.sin(11 * q + 1.2 * math.sin(k * 5)) + 0.05 * math.sin(2 * q + k * 5)), c.z) for q in [2 * math.pi * i / 110 for i in range(110)]])
            D.loft("n_sleeve", rs, cl, a)
            c = Vector((s * 0.065, -0.035, -0.565))
            D.loft("n_cuff", [[(c.x + math.cos(q) * 0.0415, c.y + math.sin(q) * 0.0415, c.z - 0.012 * k) for q in [2 * math.pi * i / 40 for i in range(40)]] for k in range(4)], red, a, cap=False)
            if s < 0:                                          # her right hand: the sickle
                h = E("n_hand", (c.x - 0.034, c.y - 0.010, c.z - 0.150), a)
                h.matrix_basis = Matrix.Translation(h.location) @ Matrix(((0, -1, 0), (-1, 0, 0), (0, 0, -1))).to_4x4()
                P.fist(h, (0.50, 0.40, 0.33))
                for o in list(h.children):
                    if o.name.startswith("sleeve"):
                        bpy.data.objects.remove(o)
                    else:
                        o.name = "n_fist"
                        bm = bmesh.new()                       # hand only: her arm is inside the sleeve
                        bm.from_mesh(o.data)
                        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.105], context="VERTS")
                        bm.to_mesh(o.data)
                        bm.free()
                D.tube("n_wrist", [c + Vector((0.004, 0.0, 0.030)), c + Vector((0.006, -0.004, -0.020)), c + Vector((0.013, -0.006, -0.066))], 0.0235, skin, a)
                sickle(h)
            else:
                w = c + Vector((0, 0, -0.01))
                D.tube("n_wrist", [w, w + Vector((0, -0.004, -0.05)), w + Vector((0, -0.010, -0.09))], 0.019, skin, a)
                D.tube("n_palm", [w + Vector((0, -0.008, -0.075)), w + Vector((0, -0.014, -0.115)), w + Vector((-0.004, -0.018, -0.160))], 0.026, skin, a)
                for q in range(4):
                    b, L = w + Vector((-0.002, -0.046 + 0.0175 * q, -0.155)), 0.092 + 0.013 * (q in (1, 2))
                    D.tube("n_finger", [b, b + Vector((0.0, -0.006, -L * 0.5)), b + Vector((-0.012, 0.0, -L))], 0.0072, skin, a)
                D.tube("n_thumb", [w + Vector((-0.004, -0.030, -0.085)), w + Vector((-0.012, -0.056, -0.125)), w + Vector((-0.016, -0.060, -0.165))], 0.0085, skin, a)
            self.arms.append(a)
        self.head = E("n_head", (0, -0.018, 1.80), self.root)
        hc = Vector((0, -0.030, 0.135))
        D.tube("n_neck", [Vector((0, 0.0, -0.10)), Vector((0, -0.006, 0.0)), Vector((0, -0.016, 0.075))], 0.046, skin, self.head)
        self.key, self.fac = _face(self.head, hc, skin)
        _hood(self.head, hc + Vector((0, 0.012, 0.012)), kc)
        rows = []
        for i in range(26):
            u = i / 25
            row = []
            for j in range(70):
                a = (-1 + 2 * j / 69) * 1.62
                f = 1 + (0.016 + 0.020 * u) * math.sin(a * 10 + 0.8 * math.sin(u * 3)) + 0.02 * noise.noise((a * 2, u * 2, 7))
                p = 0.46 + 0.80 * min(1, u * 1.35)
                x_, y_ = math.sin(a) * math.sin(p) * 0.099 * f, -math.cos(a) * math.sin(p) * (0.121 + 0.010 * u) * f
                z_ = math.cos(p) * 0.150 - 0.094 * max(0, u - 0.45) / 0.55 + 0.004 * math.sin(a * 7)
                row.append(hc + Vector((0, 0.010, 0.010)) + Vector((x_, y_ - 0.012 * u, z_)))
            rows.append(row)
        D.loft("n_veil", rows, kc, self.head, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.feet = []
        for s in (-1, 1):
            f = E("n_foot", (s * 0.085, 0, 0), self.root)
            P_ = [Vector((0, 0.06, 0.036)), Vector((0, -0.04, 0.045)), Vector((s * 0.006, -0.12, 0.026)), Vector((s * 0.010, -0.170, 0.016))]
            D.tube("n_footm", P_, 0.030, skin, f)
            D.tube("n_heel", [Vector((0, 0.075, 0.03)), Vector((0, 0.06, 0.12)), Vector((0, 0.05, 0.24))], 0.030, skin, f)
            for k in range(5):
                x = s * 0.010 + (k - 2) * 0.0135
                D.tube("n_toe", [Vector((x, -0.150, 0.016)), Vector((x * 1.1, -0.185, 0.014)), Vector((x * 1.15, -0.210 + 0.005 * abs(k - 2 + s), 0.010))], 0.0072, skin, f)
            self.feet.append(f)

    _empty = staticmethod(lambda sc, name, loc, parent: __import__("silbon").Silbon._empty(sc, name, loc, parent))

    def parts(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for o in fam(self.root) if o.type != "EMPTY"]

    def pose(self, x, y, heading, nod=0.0, turn=0.0, smile=0.0, step=None, arm=0.0, z=0.0, lean=0.0, t=0.0):
        """step: metres walked (feet and bob), None = standing."""
        ph = (step or 0) / 0.62 * math.pi
        bob = 0.012 * abs(math.sin(ph)) if step is not None else 0.0
        self.root.matrix_world = Matrix.Translation((x, y, z + bob)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(lean, 4, "X")
        self.head.rotation_euler = (nod, 0, turn)
        self.key.value = self.fac.default_value = smile
        for f, s in zip(self.feet, (0, math.pi)):
            q = math.sin(ph + s) if step is not None else 0
            f.location = (f.location.x, -0.16 * q, 0.05 * max(0, math.cos(ph + s)) if step is not None else 0)
        sw = 0.10 * math.sin(ph) if step is not None else 0.012 * math.sin(t * 0.8)
        self.arms[0].rotation_euler = (-arm + sw, 0.05, 0)
        self.arms[1].rotation_euler = (-sw, -0.05, 0)


def house(y, rng, sc):
    """A small white farmhouse with blue frames, its door open toward the field (+Y). The kitchen behind it is real."""
    wh = D.mat("h_white", (0.74, 0.70, 0.62), 0.95, (0.60, 0.55, 0.46), 1.6, 0.4, (0.0, 0.9, (0.36, 0.28, 0.19)))
    inn = D.mat("h_inner", (0.40, 0.37, 0.32), 0.95, (0.30, 0.27, 0.225), 1.5, 0.35)
    blu = D.mat("h_blue", (0.075, 0.155, 0.27), 0.7, (0.14, 0.17, 0.21), 7, 0.5)
    wd = D.mat("h_wood", (0.175, 0.115, 0.070), 0.75, (0.10, 0.066, 0.041), 7, 0.6)
    rf = D.mat("h_roof", (0.225, 0.175, 0.125), 1.0, (0.14, 0.108, 0.078), 9, 1.0)
    x0, w, dp, h, dx, dw, dh = 0.2, 5.2, 5.0, 2.55, 0.10, 0.52, 2.02     # centre, size, door offset, half width, height
    a, b = x0 - w / 2, x0 + dx - dw
    V.box("h_front", ((a + b) / 2, y - 0.12, h / 2), (b - a, 0.24, h), wh, 0.02)
    c, d = x0 + dx + dw, x0 + w / 2
    V.box("h_front", ((c + d) / 2, y - 0.12, h / 2), (d - c, 0.24, h), wh, 0.02)
    V.box("h_front", (x0 + dx, y - 0.12, (dh + h) / 2), (2 * dw, 0.24, h - dh), wh, 0.0)
    for s in (-1, 1):
        V.box("h_side", (x0 + s * (w / 2 - 0.10), y - dp / 2 - 0.2, h / 2), (0.2, dp, h), wh)
        V.box("h_sideI", (x0 + s * (w / 2 - 0.215), y - dp / 2 - 0.2, h / 2), (0.03, dp - 0.1, h), inn)
        V.box("h_frame", (x0 + dx + s * (dw + 0.05), y + 0.01, dh / 2), (0.11, 0.30, dh), blu, 0.01)
    for q, e in ((((a + b) / 2, y - 0.255, h / 2), (b - a, 0.03, h)), (((c + d) / 2, y - 0.255, h / 2), (d - c, 0.03, h)), ((x0 + dx, y - 0.255, (dh + h) / 2 + 0.05), (2 * dw - 0.002, 0.03, h - dh))):
        V.box("h_frontI", q, e, inn)
    V.box("h_frame", (x0 + dx, y + 0.01, dh + 0.055), (2 * dw + 0.22, 0.30, 0.11), blu, 0.01)
    V.box("h_sill", (x0 + dx, y - 0.10, 0.03), (2 * dw, 0.46, 0.07), wd, 0.01)
    V.box("h_back", (x0, y - dp - 0.15, h / 2), (w, 0.2, h), inn)
    fl = D.mat("h_floor", (0.23, 0.155, 0.095), 0.65, (0.145, 0.098, 0.060), 6, 0.5)
    for k in range(22):
        V.box("h_board", (x0 - w / 2 + 0.12 + k * 0.236, y - dp / 2 - 0.2, 0.005 + rng.uniform(-0.002, 0.002)), (0.228, dp, 0.05), fl, 0.004)
    V.box("h_ceil", (x0, y - dp / 2, h + 0.04), (w, dp + 0.4, 0.08), wd)
    for k in range(6):
        V.box("h_beam", (x0, y - 0.6 - 0.8 * k, h - 0.06), (w - 0.3, 0.13, 0.15), wd, 0.01)
    bm = bmesh.new()                                          # the roof, thick old thatch
    v = [bm.verts.new((x0 + p, y + q, r)) for p, q, r in ((-w / 2 - 0.5, 0.65, 2.30), (w / 2 + 0.5, 0.65, 2.30), (-w / 2 - 0.5, -dp / 2, 4.9), (w / 2 + 0.5, -dp / 2, 4.9), (-w / 2 - 0.5, -dp - 0.8, 2.30), (w / 2 + 0.5, -dp - 0.8, 2.30),
                                                          (-w / 2 - 0.5, 0.65, 2.52), (w / 2 + 0.5, 0.65, 2.52), (-w / 2 - 0.5, -dp / 2, 5.2), (w / 2 + 0.5, -dp / 2, 5.2), (-w / 2 - 0.5, -dp - 0.8, 2.52), (w / 2 + 0.5, -dp - 0.8, 2.52))]
    for q in ((6, 7, 9, 8), (8, 9, 11, 10), (0, 1, 7, 6), (0, 2, 3, 1), (2, 4, 5, 3), (4, 10, 11, 5), (0, 6, 8, 2), (2, 8, 10, 4), (1, 3, 9, 7), (3, 5, 11, 9)):
        bm.faces.new([v[i] for i in q])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    D.obj("h_thatch", bm, rf, shade=False)
    bm = bmesh.new()
    for _ in range(3600):
        p = Vector((x0 + rng.uniform(-1, 1) * (w / 2 + 0.5), y + 0.64 + rng.uniform(-0.03, 0.03), rng.uniform(2.30, 2.50)))
        e = Vector((rng.gauss(0, 0.2), rng.gauss(0.5, 0.25), -1)).normalized() * rng.uniform(0.06, 0.18)
        s = Vector((0.005, 0, 0))
        bm.faces.new([bm.verts.new(q) for q in (p - s, p + s, p + e)])
    D.obj("h_fringe", bm, rf, shade=False)
    # window with shutters, seen from outside
    V.box("h_win", (x0 - 1.60, y + 0.005, 1.45), (0.80, 0.02, 0.80), D.mat("h_pane", (0.030, 0.036, 0.042), 0.12))
    for p, q in (((-0.44, 0), (0.08, 0.08, 0.96)), ((0.44, 0), (0.08, 0.08, 0.96)), ((0, 0.44), (0.96, 0.08, 0.08)), ((0, -0.44), (1.0, 0.12, 0.08)), ((0, 0), (0.035, 0.04, 0.80)), ((0, 0.05), (0.80, 0.04, 0.035))):
        V.box("h_wframe", (x0 - 1.60 + p[0], y + 0.03, 1.45 + p[1]), q, blu, 0.006)
    for s in (-1, 1):
        V.box("h_shutter", (x0 - 1.60 + s * 0.70, y + 0.035, 1.45), (0.42, 0.035, 0.90), blu, 0.006)
    # the open door, swung inward against the wall
    V.box("h_doorleaf", (x0 + dx + dw - 0.03, y - 0.27 - 0.49, dh / 2 + 0.03), (0.05, 0.96, dh - 0.06), blu, 0.008)
    # the kitchen
    cw = D.mat("h_cloth", (0.60, 0.57, 0.50), 0.95, (0.50, 0.47, 0.41), 40, 0.3)
    tx, ty, tz = x0 - 0.92, y - 2.55, 0.76
    V.box("k_table", (tx, ty, tz), (1.05, 1.35, 0.045), wd, 0.008)
    V.box("k_cloth", (tx, ty, tz + 0.026), (0.90, 1.18, 0.008), cw, 0.003)
    for sx in (-0.46, 0.46):
        for sy in (-0.60, 0.60):
            V.box("k_leg", (tx + sx, ty + sy, tz / 2), (0.065, 0.065, tz - 0.03), wd, 0.006)
    clay = D.mat("k_clay", (0.30, 0.165, 0.095), 0.5, (0.21, 0.115, 0.068), 7, 0.25)
    ring = lambda cx, cy, p, n=40: [[(cx + math.cos(t) * r, cy + math.sin(t) * r, zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r in p]    # noqa: E731
    s = tz + 0.031
    D.loft("k_jug", ring(tx - 0.22, ty + 0.36, [(s, 0.055), (s + 0.04, 0.080), (s + 0.12, 0.084), (s + 0.19, 0.055), (s + 0.235, 0.048), (s + 0.25, 0.056), (s + 0.245, 0.046), (s + 0.15, 0.05), (s + 0.05, 0.002)]), clay, None)
    bread = D.mat("k_bread", (0.40, 0.225, 0.095), 0.9, (0.25, 0.13, 0.055), 14, 0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(tx + 0.20, ty + 0.30, s + 0.045))
    q = bpy.context.object
    q.name, q.scale = "k_loaf", (0.135, 0.115, 0.066)
    q.data.materials.append(bread)
    # wall clock: 12:20
    kx, ky, kz = x0 + dx + dw + 0.62, y - 0.275, 1.72
    V.box("k_clock", (kx, ky - 0.055, kz - 0.12), (0.30, 0.11, 0.62), wd, 0.012)
    V.box("k_clocktop", (kx, ky - 0.06, kz + 0.215), (0.36, 0.14, 0.05), wd, 0.012)
    V.box("k_clockbase", (kx, ky - 0.06, kz - 0.45), (0.34, 0.13, 0.04), wd, 0.012)
    V.box("k_clockwell", (kx, ky - 0.1115, kz - 0.29), (0.21, 0.003, 0.25), D.mat("dark", (0.012, 0.010, 0.009), 1.0))
    fc = D.mat("k_face", (0.66, 0.62, 0.52), 0.5, (0.56, 0.51, 0.41), 7)
    ink = D.mat("k_ink", (0.018, 0.016, 0.015), 0.6)
    brs = D.mat("k_brass", (0.45, 0.30, 0.11), 0.35, (0.30, 0.19, 0.07), 9, 0.2)
    brs.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    fy = ky - 0.112
    D.loft("k_dial", [[(kx + math.cos(t) * r, fy - e, kz + 0.02 + math.sin(t) * r) for t in [2 * math.pi * i / 72 for i in range(72)]] for r, e in ((0.128, 0.0), (0.128, 0.006), (0.001, 0.006))], fc, None)
    D.loft("k_bezel", [[(kx + math.cos(t) * r, fy - e, kz + 0.02 + math.sin(t) * r) for t in [2 * math.pi * i / 120 for i in range(120)]] for r, e in ((0.137, 0.0), (0.137, 0.007), (0.133, 0.0105), (0.128, 0.0085), (0.125, 0.006))], brs, None, cap=False)
    for k, t in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        cu = bpy.data.curves.new("k_num", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.offset = t, 0.034, "CENTER", "CENTER", 0.0004, 0.0006
        cu.materials.append(ink)
        o = bpy.data.objects.new("k_num", cu)
        g = math.radians(90 - 30 * k)
        o.location, o.rotation_euler = (kx + 0.101 * math.cos(g), fy - 0.0068, kz + 0.02 + 0.101 * math.sin(g)), (math.pi / 2, 0, 0)
        sc.collection.objects.link(o)
    for k in range(60):
        g = math.radians(6 * k)
        p = Vector((math.cos(g), 0, math.sin(g)))
        D.tube("k_min", [Vector((kx, fy - 0.0066, kz + 0.02)) + p * r for r in ((0.1185, 0.1205, 0.1230) if k % 5 else (0.1165, 0.120, 0.1235))], 0.0006 if k % 5 else 0.0013, ink, None)
    for g, L, wd_, e in ((90 - 10, 0.060, 0.0046, 0.0088), (90 - 120, 0.094, 0.0032, 0.0112)):      # twenty past twelve
        d = Vector((math.cos(math.radians(g)), 0, math.sin(math.radians(g))))
        n = Vector((-d.z, 0, d.x))
        o = Vector((kx, fy - e, kz + 0.02))
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(q) for q in (o - d * 0.016 - n * wd_ * 0.5, o - d * 0.016 + n * wd_ * 0.5, o + d * L * 0.72 + n * wd_, o + d * L, o + d * L * 0.72 - n * wd_)])
        D.obj("k_hand", bm, ink, shade=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0012
    D.tube("k_pin", [Vector((kx, fy - 0.005, kz + 0.02)), Vector((kx, fy - 0.014, kz + 0.02))], 0.0055, brs, None)
    pen = bpy.data.objects.new("k_pendulum", None)
    pen.location = (kx, fy - 0.004, kz - 0.17)
    sc.collection.objects.link(pen)
    D.tube("k_rod", [Vector((0, 0, 0)), Vector((0, 0, -0.09)), Vector((0, 0, -0.18))], 0.0018, brs, pen)
    D.loft("k_bob", [[(math.cos(t) * r, -e, -0.195 + math.sin(t) * r) for t in [2 * math.pi * i / 40 for i in range(40)]] for r, e in ((0.030, 0.0), (0.030, 0.004), (0.001, 0.006))], brs, pen)
    # shelf with plates, herbs on a beam, a chair for the boy
    V.box("k_shelf", (x0 - 1.72, y - 0.36, 1.62), (1.15, 0.18, 0.03), wd, 0.006)
    en = D.mat("k_enamel", (0.56, 0.56, 0.52), 0.3, (0.46, 0.45, 0.41), 5)
    for k in range(4):
        cx = x0 - 2.12 + 0.27 * k
        D.loft("k_plate", [[(cx + math.cos(t) * r, y - 0.315 - e, 1.635 + 0.105 + math.sin(t) * r) for t in [2 * math.pi * i / 48 for i in range(48)]] for r, e in ((0.105, 0.0), (0.105, 0.006), (0.075, 0.0015), (0.001, 0.0015))], en, None)
    hb = D.mat("k_herb", (0.17, 0.165, 0.085), 1.0, (0.22, 0.15, 0.10), 20, 0.8)
    for k in range(6):
        cx, cy = x0 - 1.9 + 0.62 * k + rng.uniform(-0.1, 0.1), y - 1.40
        bm = bmesh.new()
        for _ in range(150):
            p = Vector((cx, cy, h - 0.17))
            e = p + Vector((rng.gauss(0, 0.045), rng.gauss(0, 0.045), -rng.uniform(0.12, 0.33)))
            s = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized() * 0.004
            bm.faces.new([bm.verts.new(q) for q in (p - s * 0.4, p + s * 0.4, e + s, e - s)])
        D.obj("k_herbs", bm, hb, shade=False)
    gm = _grandmother(tx + 0.02, ty - 0.95, wd, sc)
    ld = bpy.data.lights.new("kitchen", "AREA")                # the light the door throws, as the room gives it back
    ld.color, ld.size, ld.energy = (1.0, 0.88, 0.70), 1.6, 0
    lo = bpy.data.objects.new("kitchen", ld)
    lo.location, lo.rotation_euler = (x0 + 1.2, y - dp + 0.2, 1.9), Vector((-0.45, 1, -0.28)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo)
    return dict(gm=gm, pendulum=pen, light=ld, clock=(kx, fy, kz + 0.02), door=(x0 + dx, y), table=(tx, ty, tz + 0.03), dial=fc)


def _grandmother(x, y, wood, sc):
    """She sits at the table with her back to us, facing the door (+Y). Returns the arm that holds the cup."""
    wl = D.mat("g_shawl", (0.105, 0.080, 0.075), 1.0, (0.060, 0.045, 0.045), 55, 1.0)
    sk = D.mat("g_skirt", (0.060, 0.070, 0.095), 1.0, (0.036, 0.042, 0.058), 12, 0.6)
    ks = D.mat("g_kerchief", (0.27, 0.060, 0.050), 0.95, (0.20, 0.045, 0.042), 34, 0.3)
    skin = D.mat("g_skin", (0.40, 0.27, 0.19), 0.7, (0.31, 0.20, 0.14), 60, 0.5)
    root = bpy.data.objects.new("grandma", None)
    root.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi, 4, "Z")         # local -Y is her front
    sc.collection.objects.link(root)
    for sx in (-1, 1):
        for sy, wx in ((-0.10, 0.13), (0.19, 0.20)):
            D.tube("g_chair", [Vector((sx * wx, sy, 0)), Vector((sx * wx, sy, 0.22)), Vector((sx * wx, sy, 0.42))], 0.016, wood, root)
        D.tube("g_chair", [Vector((sx * 0.20, 0.19, 0.43)), Vector((sx * 0.20, 0.215, 0.68)), Vector((sx * 0.195, 0.255, 0.94))], 0.018, wood, root)
    o = V.box("g_seat", (0, 0.055, 0.435), (0.37, 0.30, 0.028), wood, 0.01)
    o.parent = root
    for zz in (0.62, 0.76, 0.89):
        o = V.box("g_slat", (0, 0.205 + 0.05 * (zz - 0.5) / 0.44 + 0.008, zz), (0.40, 0.016, 0.055), wood, 0.005, (-0.10, 0, 0))
        o.parent = root
    n, rows = 96, []
    prof = [(0.03, 0.27, 0.25, -0.22, 0.024), (0.30, 0.25, 0.25, -0.17, 0.018), (0.46, 0.235, 0.235, -0.06, 0.012), (0.56, 0.205, 0.155, 0.005, 0.006), (0.72, 0.195, 0.140, -0.005, 0.006), (0.94, 0.215, 0.135, -0.030, 0.006),
            (1.06, 0.205, 0.120, -0.055, 0.004), (1.14, 0.140, 0.095, -0.080, 0.002), (1.18, 0.080, 0.075, -0.095, 0.0)]
    for j in range(66):
        z = 0.03 + 1.15 * j / 65
        w, d, yc, fo = D.interp(prof, z)
        rows.append([(math.cos(a) * (w + fo * math.sin(a * 11 + z * 3)), yc + math.sin(a) * (d + fo * math.sin(a * 11 + z * 3)), z) for a in [2 * math.pi * i / n for i in range(n)]])
    D.loft("g_body", rows, sk, root)
    rows = []                                                 # shawl over the shoulders, a point down the back
    for j in range(34):
        u = j / 33
        row = []
        for i in range(n):
            a = 2 * math.pi * i / n
            back = max(0, math.sin(a))
            z = 1.185 - u * (0.24 + 0.24 * back ** 2)
            w, d, yc, fo = D.interp(prof, max(0.5, z))
            q = 0.016 + 0.020 * u + 0.006 * math.sin(a * 14 + u * 5)
            row.append((math.cos(a) * (w + q + 0.018 * u), yc + math.sin(a) * (d + q), z))
        rows.append(row)
    D.loft("g_shawl", rows, wl, root, cap=False)
    r = random.Random(3)
    bm = bmesh.new()
    for i in range(n * 3):
        p = Vector(rows[-1][i // 3])
        e = p + Vector((r.gauss(0, 0.006), r.gauss(0, 0.006), -r.uniform(0.035, 0.065)))
        s = Vector((0.0016, 0, 0))
        bm.faces.new([bm.verts.new(q) for q in (p - s, p + s, e)])
    D.obj("g_fringe", bm, wl, root, shade=False)
    hd = bpy.data.objects.new("g_head", None)
    hd.location, hd.parent = (0, -0.115, 1.19), root
    sc.collection.objects.link(hd)
    D.tube("g_neck", [Vector((0, 0.03, -0.06)), Vector((0, 0.0, 0.0)), Vector((0, -0.02, 0.06))], 0.048, skin, hd)
    _face(hd, Vector((0, -0.020, 0.125)), skin)
    _hood(hd, Vector((0, -0.010, 0.135)), ks, brim=0.0, s=0.94, seed=4)
    arms = []
    for s in (-1, 1):
        sh = bpy.data.objects.new("g_arm", None)
        sh.location, sh.parent = (s * 0.185, -0.055, 1.055), root
        sc.collection.objects.link(sh)
        el = bpy.data.objects.new("g_fore", None)
        el.location, el.parent = (s * 0.050, -0.085, -0.255), sh
        sc.collection.objects.link(el)
        seg = lambda nm, a, b, ra, rb, m, par, k=18: D.loft(nm, [[tuple(Vector(a).lerp(Vector(b), j / k) + Vector((math.cos(t) * q, 0.4 * math.sin(t) * q, math.sin(t) * q * 0.9))) for t in [2 * math.pi * i / 30 for i in range(30)]]    # noqa: E731
                                                                 for j in range(k + 1) for q in [(ra + (rb - ra) * j / k) * (1 + 0.05 * math.sin(j * 1.9))]], m, par)
        D.loft("g_upper", [[tuple(Vector((0, 0.01, 0.03)).lerp(Vector((s * 0.050, -0.085, -0.265)), j / 18) + Vector((math.cos(t) * q, math.sin(t) * q, 0))) for t in [2 * math.pi * i / 30 for i in range(30)]] for j in range(19) for q in [(0.064 - 0.010 * j / 18) * min(1, (j + 0.6) / 3)]], wl, sh)
        seg("g_lower", (0, 0.025, 0), (-s * 0.075, -0.235, 0.0), 0.052, 0.036, wl, el)
        D.tube("g_wrist", [Vector((-s * 0.072, -0.22, 0)), Vector((-s * 0.082, -0.250, 0.002)), Vector((-s * 0.090, -0.275, 0.004))], 0.022, skin, el)
        c = Vector((-s * 0.100, -0.315, 0.006))
        D.tube("g_palm", [Vector((-s * 0.088, -0.268, 0.004)), c, c + Vector((-s * 0.004, -0.030, 0.0))], 0.027, skin, el)
        if s > 0:                                              # the free hand lies on the cloth
            for q in range(4):
                b = c + Vector((-0.030 + 0.0165 * q, -0.030, -0.004))
                D.tube("g_finger", [b, b + Vector((0, -0.034, 0.003)), b + Vector((0, -0.066 - 0.008 * (q in (1, 2)), -0.012))], 0.0082, skin, el)
            D.tube("g_thumb", [c + Vector((-0.022, 0.018, -0.004)), c + Vector((-0.046, -0.010, -0.006)), c + Vector((-0.050, -0.036, -0.012))], 0.0092, skin, el)
        arms.append((sh, el))
    # the cup in her right hand (local +X is her left; the hand on the door side of the table)
    sh, el = arms[0]
    en = D.mat("g_cup", (0.62, 0.60, 0.54), 0.28, (0.52, 0.50, 0.44), 6)
    c = Vector((0.100, -0.375, 0.004))
    cup = bpy.data.objects.new("g_cuproot", None)
    cup.location, cup.parent = c, el
    sc.collection.objects.link(cup)
    pr = [(-0.045, 0.024), (-0.040, 0.030), (0.010, 0.038), (0.042, 0.041), (0.043, 0.0385), (0.012, 0.035), (-0.030, 0.026), (-0.031, 0.001)]
    D.loft("g_cup", [[(math.cos(t) * r_, math.sin(t) * r_, zz) for t in [2 * math.pi * i / 44 for i in range(44)]] for zz, r_ in pr], en, cup)
    for k, z in enumerate((0.026, 0.008, -0.010, -0.026)):     # fingers round it
        q = [Vector((-0.012 - 0.004 * k, 0.044, z)), Vector((-0.046, 0.024, z)), Vector((-0.047, -0.010, z)), Vector((-0.030, -0.036, z)), Vector((-0.006, -0.045, z))]
        D.tube("g_finger", q, 0.0082, skin, cup)
    D.tube("g_thumb", [Vector((0.014, 0.044, 0.012)), Vector((0.040, 0.026, 0.020)), Vector((0.045, -0.004, 0.022))], 0.0088, skin, cup)
    return dict(root=root, head=hd, arm=arms[0], other=arms[1], cup=cup)

"""An old mountain road at night: bamboo, a dirt road, roadside jizo statues, a paper lantern, a thatched farmhouse,
its gate, a straw sandal and salt, and the morning mud with two sets of tracks. Everything is modelled here."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

import detail as D

ROAD = 0.165      # height of the road surface


def emit(name, col, s):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[c * 0.6 for c in col], 1)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), s
    b.inputs["Roughness"].default_value = 0.9
    return m, b


def grid(name, nx, ny, f, m):
    """A grid mesh from f(u, v) -> (x, y, z), u and v in 0..1 (numpy arrays)."""
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    x, y, z = f(u.ravel(), v.ravel())
    i = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.stack([x, y, z], 1).tolist(), [], q.tolist())
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def nz(x, y, f, s=0.0):
    return np.array([noise.noise((a * f + s, b * f, s)) for a, b in zip(x, y)])


def road(y0, y1, half=0.95):
    m = D.mat("dirt", (0.115, 0.085, 0.058), 0.95, (0.055, 0.042, 0.030), 2.2, 0.55)

    def f(u, v):
        y = y0 + (y1 - y0) * v
        e = half * (1 + 0.16 * nz(y, y * 0 + np.sign(u - 0.5) * 9, 0.7))
        x = 0.2 + (u * 2 - 1) * e
        k = np.abs(u * 2 - 1)
        z = ROAD + 0.016 * nz(x, y, 1.7) + 0.008 * nz(x, y, 6, 3) - 0.10 * np.clip((k - 0.80) / 0.20, 0, 1) ** 2
        z -= 0.018 * np.exp(-((k - 0.42) / 0.13) ** 2)          # two worn ruts
        return x, y, z
    return grid("road", 40, int((y1 - y0) / 0.12), f, m)


def bamboo_mesh(rng, green, ring, leaf):
    """One stem: leaning, ringed every hand and a half, thin branches with drooping leaves in the upper part."""
    bm = bmesh.new()
    h, r0 = rng.uniform(8.5, 12), rng.uniform(0.036, 0.060)
    a, lean = rng.uniform(0, 6.283), rng.uniform(0.3, 1.5)
    ax = lambda z: Vector((math.cos(a) * lean * (z / h) ** 2.3, math.sin(a) * lean * (z / h) ** 2.3, z))    # noqa: E731
    n, prev, step = 10, None, 0.30
    z, nodes, rows = -0.15, [], []
    while z < h:
        for dz, k, mi in ((0.0, 1.0, 0), (step - 0.028, 1.0, 0), (step - 0.018, 1.14, 1), (step - 0.006, 1.02, 1)):
            q = z + dz
            r = r0 * (1 - 0.80 * max(0, q) / h) * k
            rows.append((ax(max(q, 0)) if q > 0 else Vector((0, 0, q)), r, mi))
        z += step
        nodes.append(z)
        step = min(0.46, step * 1.02)
    for c, r, mi in rows:
        cur = [bm.verts.new(c + Vector((math.cos(t) * r, math.sin(t) * r, 0))) for t in [2 * math.pi * i / n for i in range(n)]]
        if prev:
            for i in range(n):
                f = bm.faces.new((prev[i], prev[(i + 1) % n], cur[(i + 1) % n], cur[i]))
                f.material_index, f.smooth = mi, True
        prev = cur
    for z in nodes:
        if z < h * rng.uniform(0.22, 0.42) or z > h * 0.985:
            continue
        for _ in range(2):
            t = rng.uniform(0, 6.283)
            d = Vector((math.cos(t), math.sin(t), rng.uniform(0.25, 0.8))).normalized()
            L, p = rng.uniform(0.5, 1.15), ax(z)
            s = d.cross(Vector((0, 0, 1))).normalized() * 0.004
            tip = p + d * L + Vector((0, 0, -0.22 * L))
            f = bm.faces.new([bm.verts.new(p - s), bm.verts.new(p + s), bm.verts.new(tip)])
            f.material_index = 0
            for _ in range(rng.randint(8, 13)):
                u = rng.uniform(0.3, 1.0)
                q = p + d * L * u + Vector((0, 0, -0.22 * L * u * u))
                w = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.uniform(-1.5, -0.1))).normalized()
                l, wd = rng.uniform(0.11, 0.21), rng.uniform(0.009, 0.014)
                sd = w.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized() * wd
                f = bm.faces.new([bm.verts.new(v) for v in (q, q + w * l * 0.35 + sd, q + w * l, q + w * l * 0.35 - sd)])
                f.material_index = 2
    me = bpy.data.meshes.new("bamboo")
    bm.to_mesh(me)
    bm.free()
    for m in (green, ring, leaf):
        me.materials.append(m)
    return me


def grove(rng, y0, y1, keep=(), xmin=1.22, count=520, clear=()):
    """Bamboo on both sides. keep: (x, y, radius) spots left free. clear: (x0, x1, y0, y1) boxes left free."""
    g = D.mat("culm", (0.085, 0.120, 0.040), 0.42, (0.125, 0.120, 0.050), 1.2, 0.05)
    k = D.mat("culm_ring", (0.27, 0.27, 0.20), 0.8, (0.10, 0.10, 0.07), 9)
    lf = D.mat("bleaf", (0.060, 0.105, 0.028), 0.6, (0.130, 0.130, 0.040), 2)
    V = [bamboo_mesh(rng, g, k, lf) for _ in range(9)]
    spots = []
    for _ in range(count * 6):
        x, y = 0.2 + rng.choice((-1, 1)) * (xmin + 7.5 * rng.random() ** 1.7), rng.uniform(y0, y1)
        if any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b, r in keep) or any(a < x < b and c < y < d for a, b, c, d in clear) or \
                any((x - a) ** 2 + (y - b) ** 2 < 0.27 ** 2 for a, b in spots):
            continue
        spots.append((x, y))
        D.put(rng.choice(V), x, y, 0.05, rng.uniform(0.85, 1.12), rng.uniform(0, 6.283))
        if len(spots) >= count:
            break
    # fallen bamboo leaves: everywhere, thickest at the road's edge
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in ((-1, 0, 0), (-0.25, -0.10, 0.05), (1, 0, 0.02), (-0.25, 0.10, 0.06))])
    me = bpy.data.meshes.new("litter")
    bm.to_mesh(me)
    bm.free()
    me2 = me.copy()
    me.materials.append(D.mat("litter1", (0.21, 0.150, 0.065), 0.9, (0.10, 0.075, 0.035), 3))
    me2.materials.append(D.mat("litter2", (0.13, 0.120, 0.050), 0.9, (0.07, 0.055, 0.028), 3))
    lit = ([], [])
    for _ in range(int((y1 - y0) * 120)):
        x = 0.2 + rng.choice((-1, 1)) * abs(rng.gauss(0.75, 0.55))
        on = abs(x - 0.2) < 0.75
        if on and rng.random() < 0.45:
            continue
        lit[rng.random() < 0.5].append((x, rng.uniform(y0, y1), ROAD + 0.010 + rng.uniform(0, 0.008) if on else rng.uniform(0.14, 0.20),
              rng.uniform(0.05, 0.10), rng.uniform(0, 6.3), rng.uniform(-0.25, 0.25)))
    D.merged("litter1", me, lit[0])
    D.merged("litter2", me2, lit[1])


def jizo(x, y, rot, rng, s=1.0):
    """A small roadside guardian statue: worn stone, folded hands, a red cloth bib and knitted cap."""
    st = D.mat("jizo_stone", (0.19, 0.19, 0.175), 0.95, (0.070, 0.085, 0.050), 9, 0.9)
    red = D.mat("jizo_red", (0.30, 0.030, 0.022), 0.95, (0.17, 0.020, 0.016), 14, 0.4)
    e = bpy.data.objects.new("jizo", None)
    e.location, e.rotation_euler, e.scale = (x, y, 0.10), (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rot), (s, s, s)
    bpy.context.scene.collection.objects.link(e)
    ring = lambda prof, n=36, sx=1.0, sy=0.8: [[(math.cos(t) * r * sx, math.sin(t) * r * sy, z) for t in     # noqa: E731
                                               [2 * math.pi * i / n for i in range(n)]] for z, r in prof]
    b = D.loft("jizo_base", [[(0.21 * a, 0.18 * c, z) for a, c in ((-1, -1), (0, -1.04), (1, -1), (1.04, 0), (1, 1), (0, 1.04), (-1, 1), (-1.04, 0))]
                             for z in (0.0, 0.10, 0.12)], st, e)
    b.data.polygons.foreach_set("use_smooth", [False] * len(b.data.polygons))
    D.loft("jizo_body", ring([(0.11, 0.155), (0.20, 0.165), (0.34, 0.155), (0.45, 0.135), (0.51, 0.10), (0.545, 0.055)]), st, e)
    for sx in (-1, 1):
        D.tube("jizo_arm", [Vector((sx * 0.135, 0.0, 0.46)), Vector((sx * 0.15, -0.075, 0.36)), Vector((sx * 0.03, -0.145, 0.345))], 0.036, st, e)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=(0, -0.01, 0.635))
    h = bpy.context.object
    h.name, h.scale, h.parent = "jizo_head", (0.098, 0.100, 0.112), e
    h.data.materials.append(st)
    for q in h.data.polygons:
        q.use_smooth = True
    for sx in (-1, 1):                                                     # closed eyes, and a small calm mouth
        D.tube("jizo_eye", [Vector((sx * 0.052, -0.096, 0.640)), Vector((sx * 0.036, -0.107, 0.632)), Vector((sx * 0.018, -0.110, 0.638))], 0.0035, st, e)
    D.tube("jizo_nose", [Vector((0, -0.108, 0.640)), Vector((0, -0.118, 0.612))], 0.008, st, e)
    D.tube("jizo_mouth", [Vector((-0.018, -0.103, 0.588)), Vector((0, -0.106, 0.584)), Vector((0.018, -0.103, 0.588))], 0.0035, st, e)
    bib = []
    for j in range(12):
        u = j / 11
        row = []
        for i in range(30):
            a = -math.pi / 2 + (i / 29 - 0.5) * 2 * (0.95 + 0.25 * u)
            r = 0.092 + 0.092 * u ** 0.8 + 0.006 * math.sin(i * 1.1) * u
            drop = 0.17 * u * (1 - 0.35 * abs(i / 29 - 0.5) * 2)
            row.append((math.cos(a) * r, math.sin(a) * r * 0.86 - 0.008, 0.535 - drop))
        bib.append(row)
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in bib]
    for a, c in zip(vs, vs[1:]):
        for i in range(29):
            bm.faces.new((a[i], a[i + 1], c[i + 1], c[i]))
    o = D.obj("jizo_bib", bm, red, e)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.008
    D.loft("jizo_cap", ring([(0.655, 0.112), (0.668, 0.119), (0.685, 0.112), (0.72, 0.096), (0.748, 0.062), (0.762, 0.012)], sy=1.0), red, e)
    return e


class Chochin:
    """The paper lantern you carry: ribbed paper, black rims, hanging from a bamboo stick, a flame inside."""

    def __init__(self, sc):
        self.m, self.b = emit("chochin", (1.0, 0.50, 0.16), 3.0)
        nt = self.m.node_tree                                 # ribs and a warm heart: the paper is not evenly bright
        N = lambda k, op=None: (lambda q: (setattr(q, "operation", op) if op else None, q)[1])(nt.nodes.new(k))    # noqa: E731
        tc, sx, mu, sn, mr, gx, gm, self.k = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath", "MULTIPLY"), N("ShaderNodeMath", "SINE"), \
            N("ShaderNodeMapRange"), N("ShaderNodeMath", "MULTIPLY_ADD"), N("ShaderNodeMath", "MULTIPLY"), N("ShaderNodeMath", "MULTIPLY")
        nt.links.new(tc.outputs["Object"], sx.inputs["Vector"])
        nt.links.new(sx.outputs["Z"], mu.inputs[0])
        mu.inputs[1].default_value = 2 * math.pi / 0.0155
        nt.links.new(mu.outputs[0], sn.inputs[0])
        nt.links.new(sn.outputs[0], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = -1, 0.42, 1.0
        ab = N("ShaderNodeMath", "ABSOLUTE")                  # dimmer towards the top and the bottom rim
        ad = N("ShaderNodeMath", "ADD")
        ad.inputs[1].default_value = 0.17
        nt.links.new(sx.outputs["Z"], ad.inputs[0])
        nt.links.new(ad.outputs[0], ab.inputs[0])
        nt.links.new(ab.outputs[0], gx.inputs[0])
        gx.inputs[1].default_value, gx.inputs[2].default_value = -6.0, 1.05
        nt.links.new(mr.outputs["Result"], gm.inputs[0])
        nt.links.new(gx.outputs[0], gm.inputs[1])
        nt.links.new(gm.outputs[0], self.k.inputs[0])
        nt.links.new(self.k.outputs[0], self.b.inputs["Emission Strength"])
        self.b.inputs["Emission Color"].default_value = (1.0, 0.40, 0.10, 1)
        self.b.inputs["Base Color"].default_value = (0.30, 0.20, 0.11, 1)
        rim = D.mat("ch_rim", (0.012, 0.010, 0.009), 0.5)
        self.o = bpy.data.objects.new("chochin", None)
        sc.collection.objects.link(self.o)
        prof = []
        for i in range(61):
            u = i / 60
            prof.append((-0.27 + 0.22 * u, 0.052 + 0.060 * math.sin(math.pi * u) ** 0.7 + 0.0028 * math.sin(u * 60 * 1.05)))
        ring = lambda p: [[(math.cos(t) * r, math.sin(t) * r, z) for t in [2 * math.pi * i / 40 for i in range(40)]] for z, r in p]    # noqa: E731
        self.parts = [D.loft("ch_paper", ring(prof), self.m, self.o, cap=False),
                      D.loft("ch_top", ring([(-0.058, 0.056), (-0.040, 0.058), (-0.030, 0.050), (-0.029, 0.030)]), rim, self.o),
                      D.loft("ch_bot", ring([(-0.292, 0.034), (-0.290, 0.050), (-0.280, 0.058), (-0.264, 0.056)]), rim, self.o),
                      D.tube("ch_wire", [Vector((-0.05, 0, -0.03)), Vector((-0.02, 0, 0.0)), Vector((0, 0, 0.018)), Vector((0.02, 0, 0.0)), Vector((0.05, 0, -0.03))],
                             0.0022, rim, self.o)]
        self.stick = D.tube("ch_stick", [Vector((0, 0, 0)), Vector((0.10, -0.40, -0.045)), Vector((0.26, -0.85, -0.16))], 0.0085,
                            D.mat("ch_stick", (0.20, 0.15, 0.07), 0.6, (0.10, 0.07, 0.03), 12), None)
        ld = bpy.data.lights.new("flame", "POINT")
        ld.color, ld.shadow_soft_size = (1.0, 0.52, 0.20), 0.07
        self.l = bpy.data.objects.new("flame", ld)
        sc.collection.objects.link(self.l)
        for p in self.parts + [self.stick]:
            p.visible_shadow = False
        self.power = 26.0

    def set(self, loc, rot, on, stick=None):
        """loc: where it hangs from (or rests); rot: euler; on: 0..1; stick: matrix of the stick, or None when dropped."""
        self.o.location, self.o.rotation_euler = loc, rot
        self.l.location = self.o.matrix_basis @ Vector((0, 0, -0.16))
        self.l.data.energy = self.power * on
        self.k.inputs[1].default_value = 1.15 * on + 0.001
        self.stick.hide_render = stick is None
        if stick is not None:
            self.stick.matrix_world = stick


def box(name, c, s, m, bevel=0.012, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)                             # built directly: operators crawl once a scene holds hundreds of things
    me.from_pydata([(i * s[0] / 2, j * s[1] / 2, k * s[2] / 2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [],
                   [(0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5)])
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = c, rot
    bpy.context.scene.collection.objects.link(o)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = min(bevel, min(s) * 0.3), 2
    o.data.materials.append(m)
    return o


def farmhouse(y, rng):
    """Front wall at y, facing the road (-Y): dark timbers, clay plaster, glowing paper windows, a deep thatched roof."""
    tim = D.mat("timber", (0.050, 0.034, 0.022), 0.85, (0.022, 0.016, 0.011), 5, 0.6)
    pla = D.mat("plaster", (0.26, 0.22, 0.165), 0.95, (0.17, 0.14, 0.10), 2.5, 0.35)
    pap, _ = emit("shoji", (1.0, 0.60, 0.26), 1.3)
    tha = D.mat("thatch", (0.17, 0.135, 0.080), 1.0, (0.060, 0.050, 0.032), 22, 1.0)
    sto = D.mat("stepstone", (0.17, 0.17, 0.16), 0.9, (0.085, 0.09, 0.075), 6, 0.8)
    x0, w, h = 0.2, 7.6, 2.35
    box("house_wall", (x0, y + 0.08, h / 2 + 0.35), (w, 0.10, h), pla)
    box("house_body", (x0, y + 2.6, h / 2 + 0.35), (w, 4.9, h), pla)
    for i in range(8):
        box("house_post", (x0 - w / 2 + i * w / 7, y - 0.005, h / 2 + 0.3), (0.13, 0.13, h + 0.1), tim)
    for z in (0.42, 2.28, 2.62):
        box("house_beam", (x0, y - 0.02, z), (w + 0.1, 0.12, 0.12), tim)
    for i in (1, 2, 4, 5):                                                   # paper windows between the posts
        cx = x0 - w / 2 + (i + 0.5) * w / 7
        box("house_paper", (cx, y + 0.028, 1.34), (0.94, 0.012, 1.76), pap, 0.002)
        for k in range(5):
            box("house_lat", (cx - 0.47 + k * 0.235, y + 0.012, 1.34), (0.020, 0.024, 1.78), tim, 0.003)
        for k in range(8):
            box("house_lat", (cx, y + 0.012, 0.50 + k * 0.243), (0.96, 0.024, 0.018), tim, 0.003)
    box("house_door", (x0, y + 0.02, 1.34), (0.96, 0.02, 1.78), pap, 0.002)
    for k in range(3):
        box("house_lat", (x0 - 0.46 + k * 0.46, y + 0.002, 1.34), (0.035, 0.03, 1.80), tim, 0.004)
    for z in (0.46, 0.72, 2.22):
        box("house_lat", (x0, y + 0.002, z), (0.96, 0.03, 0.035), tim, 0.004)
    box("house_lat", (x0, y + 0.006, 0.59), (0.94, 0.02, 0.24), tim, 0.004)
    box("house_deck", (x0, y - 0.42, 0.40), (w * 0.98, 0.72, 0.055), tim)       # the wooden veranda
    for i in range(6):
        box("house_leg", (x0 - w / 2 + 0.3 + i * (w - 0.6) / 5, y - 0.70, 0.27), (0.09, 0.09, 0.24), tim)
    step = D.put(D.rock_mesh(random.Random(8), sto, 0.16), x0, y - 1.12, 0.19, (0.62, 0.30, 0.75), 0.05)
    step.name = "stepstone"
    # thatch: a thick hipped roof, a ragged fringe at the eaves, a tied ridge
    prof = [(2.28, 1.08, 1.05), (2.50, 1.20, 1.25), (2.62, 1.18, 1.22), (3.6, 0.86, 0.86), (4.6, 0.52, 0.44), (5.25, 0.36, 0.10), (5.4, 0.30, 0.03)]
    rows = []
    for z, kx, ky in prof:
        row = []
        for i in range(160):
            t = i / 160 * 4
            side, u = int(t), t - int(t)
            c = [(-1 + 2 * u, -1), (1, -1 + 2 * u), (1 - 2 * u, 1), (-1, 1 - 2 * u)][side]
            jag = 0.05 * noise.noise((i * 0.7, z * 3, 1))
            row.append((x0 + c[0] * (w / 2 * kx + jag), y + 2.6 + c[1] * (2.75 * ky + jag), z + 0.05 * noise.noise((i * 0.5, z, 4))))
        rows.append(row)
    D.loft("house_roof", rows, tha, None)
    bm = bmesh.new()
    for _ in range(5200):
        x = x0 + rng.uniform(-1, 1) * w / 2 * 1.19
        yy = y + 2.6 - 2.75 * 1.24 + rng.uniform(-0.05, 0.22)
        L = rng.uniform(0.10, 0.30)
        d = Vector((rng.gauss(0, 0.10), rng.gauss(-0.15, 0.10), -1)).normalized()
        a, s = Vector((x, yy, 2.50 + rng.uniform(-0.04, 0.05))), Vector((0.006, 0, 0))
        bm.faces.new([bm.verts.new(a - s), bm.verts.new(a + s), bm.verts.new(a + d * L)])
    D.obj("house_fringe", bm, tha, shade=False)
    lt = bpy.data.lights.new("house_glow", "AREA")
    lt.shape, lt.size, lt.size_y, lt.energy, lt.color = "RECTANGLE", 5.5, 1.2, 28, (1.0, 0.58, 0.26)
    lo = bpy.data.objects.new("house_glow", lt)
    lo.location, lo.rotation_euler = (x0, y - 0.10, 1.25), (math.radians(-78), 0, 0)
    bpy.context.scene.collection.objects.link(lo)
    return lo, bpy.data.materials["shoji"]


def gate(y, rng, wide=1.35, reach=5.5):
    """Bamboo fence with a gap for the road and two gate posts with a small roof beam."""
    bam = D.mat("fence_b", (0.19, 0.165, 0.080), 0.6, (0.11, 0.095, 0.050), 5, 0.15)
    tie = D.mat("fence_t", (0.025, 0.020, 0.014), 0.95)
    tim = D.mat("gate_t", (0.050, 0.036, 0.024), 0.85, (0.024, 0.018, 0.012), 6, 0.6)
    V = []
    for _ in range(4):
        h = rng.uniform(1.15, 1.32)
        V.append(D.loft("fence_pale", [[(math.cos(t) * r, math.sin(t) * r, z) for t in [2 * math.pi * i / 10 for i in range(10)]] for z, r in
                                       ((0, 0.021), (0.38, 0.021), (0.39, 0.024), (0.40, 0.021), (0.80, 0.020), (0.81, 0.023), (0.82, 0.020), (h, 0.019))], bam, None).data)
    for o in [o for o in bpy.data.objects if o.name.startswith("fence_pale") and o.data in V]:
        bpy.data.objects.remove(o)
    for s in (-1, 1):
        x = 0.2 + s * (wide + 0.16)
        while abs(x - 0.2) < reach:
            D.put(rng.choice(V), x, y + rng.uniform(-0.01, 0.01), 0.08, 1.0, rng.uniform(0, 6), rng.uniform(-0.02, 0.02))
            x += s * rng.uniform(0.050, 0.062)
        for z in (0.48, 1.02):
            for dy in (-0.035, 0.035):
                D.tube("fence_rail", [Vector((0.2 + s * wide, y + dy, z)), Vector((0.2 + s * reach, y + dy, z + rng.uniform(-0.02, 0.02)))], 0.018, bam, None)
        for k in range(9):
            for z in (0.48, 1.02):
                box("fence_tie", (0.2 + s * (wide + 0.3 + k * 0.5), y, z), (0.022, 0.11, 0.05), tie, 0.006)
        D.tube("gate_post", [Vector((0.2 + s * wide, y, -0.1)), Vector((0.2 + s * wide + 0.02, y, 1.2)), Vector((0.2 + s * wide, y, 2.35))], 0.075, tim, None)
    D.tube("gate_beam", [Vector((0.2 - wide - 0.4, y, 2.28)), Vector((0.2, y, 2.33)), Vector((0.2 + wide + 0.4, y, 2.28))], 0.065, tim, None)


def sandal(x, y, z, rot):
    """A straw sandal (waraji): coiled sole and tied straps."""
    st = D.mat("straw", (0.36, 0.27, 0.13), 0.95, (0.21, 0.155, 0.075), 40, 0.9)
    e = bpy.data.objects.new("sandal", None)
    e.location, e.rotation_euler = (x, y, z), (0, 0, rot)
    bpy.context.scene.collection.objects.link(e)
    for k in range(15):                                                      # woven rows across the foot
        u = k / 14
        w = 0.043 + 0.012 * math.sin(math.pi * u) + 0.006 * u
        yy = -0.125 + 0.25 * u
        D.tube("sandal_row", [Vector((-w, yy, 0.010)), Vector((-w * 0.4, yy + 0.003, 0.014)), Vector((w * 0.4, yy - 0.003, 0.010)), Vector((w, yy, 0.013))], 0.0098, st, e)
    for s in (-1, 1):
        D.tube("sandal_edge", [Vector((0, 0.135, 0.014)), Vector((s * 0.050, 0.06, 0.016)), Vector((s * 0.052, -0.06, 0.016)), Vector((s * 0.030, -0.132, 0.014))], 0.0075, st, e)
        D.tube("sandal_strap", [Vector((0, 0.085, 0.018)), Vector((s * 0.022, 0.05, 0.052)), Vector((s * 0.052, -0.02, 0.046)), Vector((s * 0.050, -0.055, 0.018))], 0.0052, st, e)
    return e


def salt(x, y, z, rng):
    wh = D.mat("salt", (0.80, 0.80, 0.78), 0.9, (0.62, 0.62, 0.60), 60, 0.9)
    rows = []
    for zz, r in ((0, 0.056), (0.008, 0.050), (0.022, 0.034), (0.036, 0.018), (0.043, 0.004)):
        rows.append([(x + math.cos(t) * r * (1 + 0.10 * noise.noise((math.cos(t) * 3, math.sin(t) * 3, zz * 30))),
                      y + math.sin(t) * r * (1 + 0.10 * noise.noise((math.cos(t) * 3, math.sin(t) * 3, zz * 30 + 5))), z + zz)
                     for t in [2 * math.pi * i / 40 for i in range(40)]])
    o = D.loft("salt", rows, wh, None)
    lf = D.mat("saltleaf", (0.09, 0.15, 0.05), 0.5, (0.06, 0.10, 0.03), 5)
    bm = bmesh.new()
    n = 24
    c = [bm.verts.new((x + 0.13 * math.cos(2 * math.pi * i / n) * (1 - 0.35 * abs(math.sin(2 * math.pi * i / n))), y + 0.075 * math.sin(2 * math.pi * i / n), z - 0.001)) for i in range(n)]
    bm.faces.new(c)
    return [o, D.obj("saltleaf", bm, lf)]


def tall_one(sc):
    """What follows both of them: far too tall, far too thin, arms to its knees. Only ever a shape in the fog."""
    m = D.mat("tall", (0.010, 0.010, 0.011), 1.0)
    e = bpy.data.objects.new("tall_one", None)
    sc.collection.objects.link(e)
    n = 22
    ring = lambda c, a, b: [(c[0] + math.cos(t) * a, c[1] + math.sin(t) * b, c[2]) for t in [2 * math.pi * i / n for i in range(n)]]    # noqa: E731
    D.loft("tall_body", [ring((0, 0, z), a, b) for z, a, b in ((1.45, 0.09, 0.07), (1.60, 0.13, 0.08), (1.95, 0.10, 0.075), (2.35, 0.155, 0.09),
                                                              (2.52, 0.17, 0.075), (2.60, 0.07, 0.05), (2.74, 0.035, 0.035))], m, e)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0.02, -0.05, 2.86))
    h = bpy.context.object
    h.name, h.scale, h.rotation_euler, h.parent = "tall_head", (0.078, 0.095, 0.145), (0.25, 0.30, 0), e
    h.data.materials.append(m)
    for s in (-1, 1):
        D.tube("tall_leg", [Vector((s * 0.06, 0, 1.55)), Vector((s * 0.085, -0.04, 0.80)), Vector((s * 0.07, 0.02, 0.05))], 0.036, m, e)
        D.tube("tall_arm", [Vector((s * 0.16, 0, 2.48)), Vector((s * 0.245, 0.02, 1.75)), Vector((s * 0.215, -0.05, 0.98)), Vector((s * 0.205, -0.06, 0.72))], 0.024, m, e)
        for k in range(4):
            a = Vector((s * (0.205 + 0.014 * (k - 1.5)), -0.06, 0.74))
            D.tube("tall_fin", [a, a + Vector((s * 0.010 * (k - 1.5), -0.015, -0.12)), a + Vector((s * 0.016 * (k - 1.5), 0.0, -0.25))], 0.0065, m, e)
    return e


# ---------------------------------------------------------------- the morning mud
def tracks(x0, x1, y0, y1, wolf_line, tall_line):
    """The yard at dawn as wet mud, with prints pressed into it. Lines are lists of (x, y, heading deg, left/right)."""
    m = D.mat("mud_wet", (0.110, 0.080, 0.055), 0.42, (0.055, 0.040, 0.029), 3.0, 0.35)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.5
    nx, ny = int((x1 - x0) / 0.0075), int((y1 - y0) / 0.0075)
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
    r = np.random.default_rng(2)
    Z = np.zeros_like(X)
    for f, a in ((1.3, 0.016), (3.1, 0.007), (8, 0.0030), (19, 0.0014)):
        for _ in range(5):
            k, p = r.normal(size=2) * f * 1.6, r.uniform(0, 6.3)
            Z += a / 2.2 * np.sin(X * k[0] + Y * k[1] + p)

    def press(cx, cy, ax, ay, depth, rot, u, v, rim=0.35):
        """An oval dent at (u forward, v right) of a print, with a raised rim of squeezed mud."""
        c, s = math.cos(rot), math.sin(rot)
        px, py = cx + s * u + c * v, cy + c * u - s * v
        i0, i1 = max(0, int((py - 0.35 - y0) / 0.0075)), min(ny, int((py + 0.35 - y0) / 0.0075))
        j0, j1 = max(0, int((px - 0.35 - x0) / 0.0075)), min(nx, int((px + 0.35 - x0) / 0.0075))
        if i1 <= i0 or j1 <= j0:
            return
        dx, dy = X[i0:i1, j0:j1] - px, Y[i0:i1, j0:j1] - py
        q = np.sqrt(((dx * s + dy * c) / ax) ** 2 + ((dx * c - dy * s) / ay) ** 2)
        Z[i0:i1, j0:j1] += -depth / (1 + np.exp((q - 1) * 9)) + depth * rim * np.exp(-((q - 1.28) / 0.20) ** 2)
    for cx, cy, hd, _ in wolf_line:                      # a paw: pad, four toes, claws
        a = math.radians(hd)
        press(cx, cy, 0.030, 0.036, 0.016, a, -0.022, 0)
        for u, v in ((0.030, -0.036), (0.052, -0.014), (0.052, 0.014), (0.030, 0.036)):
            press(cx, cy, 0.019, 0.013, 0.015, a, u, v, 0.25)
            press(cx, cy, 0.007, 0.004, 0.010, a, u + 0.030, v * 1.12, 0.0)
    for cx, cy, hd, s in tall_line:                      # a bare foot, nearly half a metre long, with toes like fingers
        a = math.radians(hd)
        press(cx, cy, 0.066, 0.047, 0.026, a, -0.160, 0, 0.16)
        press(cx, cy, 0.150, 0.038, 0.020, a, -0.03, s * 0.012, 0.10)
        press(cx, cy, 0.066, 0.060, 0.026, a, 0.100, 0, 0.16)
        for k in range(5):
            v = s * (-0.052 + 0.026 * k)
            L = 0.050 - 0.004 * abs(k - 1)
            press(cx, cy, L, 0.0105, 0.030, a, 0.215 - 0.012 * k, v, 0.2)
            press(cx, cy, 0.014, 0.011, 0.034, a, 0.215 - 0.012 * k + L * 0.85, v * 1.05, 0.1)
    edge = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
    Z = ROAD + 0.028 + Z - 0.09 * np.clip(1 - edge / 0.25, 0, 1) ** 2
    i = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("mud")
    me.from_pydata(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).tolist(), [], q.tolist())
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new("mud", me)
    bpy.context.scene.collection.objects.link(o)
    return o

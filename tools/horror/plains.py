"""The llanos on a storm night: a muddy track through tall wet grass, moriche palms, a crooked fence, cloud banks that light up from
inside, fireflies, a ranch house with one lamp, and the room where you lie down."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

import detail as D
import village as V

ROAD = V.ROAD


class Storm:
    """Banks of cloud round the horizon. flash(bank, v) lights one of them from inside and throws its light over the land."""

    def __init__(self, sc, rng):
        self.v, self.l = [], []
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
        o = bpy.context.object
        base = np.array([tuple(x.co) for x in o.data.vertices])
        faces = [tuple(p.vertices) for p in o.data.polygons]
        bpy.data.objects.remove(o)
        puffs = []
        for k in range(5):
            r = np.random.default_rng(40 + k)
            p = base.copy()
            d = sum(a * np.abs(np.sin((p * f) @ r.normal(size=3) * 1.0 + r.uniform(0, 6))) for f, a in ((2.0, 0.13), (3.1, 0.11), (4.7, 0.10), (7.5, 0.080), (12, 0.055), (19, 0.035)) for _ in range(2))
            puffs.append(p * (0.72 + d)[:, None])
        for b, (az, dist, w, h) in enumerate(((8, 175, 95, 62), (-38, 190, 80, 48), (52, 185, 85, 55), (180, 190, 110, 58), (128, 180, 70, 45), (-120, 185, 75, 50))):
            r = np.random.default_rng(70 + b)
            a = math.radians(az)
            c = np.array((math.sin(a) * dist, 40 + math.cos(a) * dist, 0.0))
            sd = np.array((math.cos(a), -math.sin(a), 0.0))
            vs, fs = [], []
            for k in range(95):
                u = r.uniform(-1, 1)
                top = h * (1 - abs(u) ** 1.7) * r.uniform(0.35, 1.0)
                s = r.uniform(4.0, 13) * (1.2 - 0.55 * top / h)
                q = puffs[k % 5] * np.array((s * 1.2, s * 1.2, s * 0.85)) + c + sd * u * w + np.array((0, 0, 8 + top)) + np.array((math.sin(a), math.cos(a), 0)) * r.uniform(-14, 14)
                q[:, 2] = np.maximum(q[:, 2], 6 + 1.5 * np.sin(q[:, 0] * 0.09))                       # flat bases
                fs += [tuple(i + len(vs) * len(base) for i in f) for f in faces]
                vs.append(q)
            me = bpy.data.meshes.new("cloud")
            me.from_pydata(np.concatenate(vs).tolist(), [], fs)
            me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
            m = bpy.data.materials.new(f"cloud{b}")
            m.use_nodes = True
            nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
            bs.inputs["Base Color"].default_value, bs.inputs["Roughness"].default_value = (0.10, 0.085, 0.15, 1), 1.0
            bs.inputs["Specular IOR Level"].default_value = 0.0
            N = lambda k, op=None: self._n(nt, k, op)    # noqa: E731
            geo, sub, ln, mr, nz, mu, mv, dt, ad = N("ShaderNodeNewGeometry"), N("ShaderNodeVectorMath", "SUBTRACT"), N("ShaderNodeVectorMath", "LENGTH"), N("ShaderNodeMapRange"), \
                N("ShaderNodeTexNoise"), N("ShaderNodeMath", "MULTIPLY"), N("ShaderNodeMath", "MULTIPLY"), N("ShaderNodeVectorMath", "DOT_PRODUCT"), N("ShaderNodeMath", "MULTIPLY_ADD")
            heart = c + sd * r.uniform(-0.35, 0.35) * w + np.array((0, 0, h * 0.42))
            nt.links.new(geo.outputs["Position"], sub.inputs[0])
            sub.inputs[1].default_value = tuple(heart)
            nt.links.new(sub.outputs[0], ln.inputs[0]), nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
            mr.interpolation_type = "SMOOTHERSTEP"
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = w * 0.70, 3, 0.012, 1.0
            nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.045, 6
            nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
            nt.links.new(geo.outputs["Normal"], dt.inputs[0])
            dt.inputs[1].default_value = (-math.sin(a) * 0.30, -math.cos(a) * 0.30, 0.55)
            nt.links.new(dt.outputs["Value"], ad.inputs[0])
            ad.inputs[1].default_value, ad.inputs[2].default_value = 0.75, 0.42                       # tops and near sides catch more
            nt.links.new(mr.outputs["Result"], mu.inputs[0]), nt.links.new(ad.outputs[0], mu.inputs[1])
            m2 = N("ShaderNodeMath", "MULTIPLY")
            nt.links.new(mu.outputs[0], m2.inputs[0]), nt.links.new(nz.outputs["Fac"], m2.inputs[1])
            nt.links.new(m2.outputs[0], mv.inputs[0])
            mv.inputs[1].default_value = 0.0
            nt.links.new(mv.outputs[0], bs.inputs["Emission Strength"])
            bs.inputs["Emission Color"].default_value = ((0.56, 0.38, 1.0, 1), (0.42, 0.46, 1.0, 1), (0.85, 0.42, 0.80, 1))[b % 3]
            lw, am = N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange")                       # edges thin out into the sky
            lw.inputs["Blend"].default_value = 0.35
            am.interpolation_type = "SMOOTHSTEP"
            am.inputs["From Min"].default_value, am.inputs["From Max"].default_value, am.inputs["To Min"].default_value, am.inputs["To Max"].default_value = 0.25, 0.90, 1.0, 0.0
            nt.links.new(lw.outputs["Facing"], am.inputs["Value"]), nt.links.new(am.outputs["Result"], bs.inputs["Alpha"])
            me.materials.append(m)
            o = bpy.data.objects.new("cloud", me)
            sc.collection.objects.link(o)
            ld = bpy.data.lights.new("flash", "SUN")
            ld.color, ld.angle, ld.energy = (0.70, 0.66, 1.0), 0.35, 0.0
            lo = bpy.data.objects.new("flash", ld)
            lo.rotation_euler = (Vector((0, 40, 0)) - Vector(tuple(c + np.array((0, 0, h * 0.55))))).to_track_quat("-Z", "Y").to_euler()
            lo.visible_glossy = False
            sc.collection.objects.link(lo)
            self.v.append(mv.inputs[1]), self.l.append(ld)

    @staticmethod
    def _n(nt, k, op):
        q = nt.nodes.new(k)
        if op:
            q.operation = op
        return q

    def flash(self, levels):
        """levels: {bank: 0..1}"""
        for b in range(len(self.v)):
            v = levels.get(b, 0.0)
            self.v[b].default_value = 0.10 + 4.4 * v
            self.l[b].energy = 4.6 * v


def pulses(t, strikes):
    """Heat lightning: each strike (time, strength, bank) flutters three or four times and dies."""
    out = {}
    for k, (t0, s, b) in enumerate(strikes):
        d = t - t0
        if -0.01 <= d < 1.0:
            r = random.Random(k * 13 + 5)
            v, at = 0.0, 0.0
            for j in range(4):
                if d >= at:
                    v = max(v, (1.0 if j == 1 else r.uniform(0.45, 0.8)) * math.exp(-(d - at) / (0.055 if j < 3 else 0.17)))
                at += r.uniform(0.06, 0.13)
            out[b] = max(out.get(b, 0.0), s * v)
    return out


def track(y0, y1, half=0.80):
    m = D.mat("mudroad", (0.105, 0.066, 0.042), 0.55, (0.055, 0.035, 0.024), 2.0, 0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.45

    def f(u, v):
        y = y0 + (y1 - y0) * v
        e = half * (1 + 0.20 * V.nz(y, y * 0 + np.sign(u - 0.5) * 9, 0.6))
        x = 0.2 + (u * 2 - 1) * e
        k = np.abs(u * 2 - 1)
        z = ROAD + 0.020 * V.nz(x, y, 1.3) + 0.010 * V.nz(x, y, 5, 3) - 0.10 * np.clip((k - 0.82) / 0.18, 0, 1) ** 2
        return x, y, z - 0.040 * np.exp(-((k - 0.50) / 0.17) ** 2) * (1 + 0.8 * V.nz(y, y * 0 + np.sign(u - 0.5) * 3, 0.45, 8))
    V.grid("road", 44, int((y1 - y0) / 0.10), f, m)
    w = bpy.data.materials.new("puddle")
    w.use_nodes = True
    b = w.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = (0.020, 0.014, 0.012, 1), 0.03, 0.6
    V.grid("puddles", 2, 2, lambda u, v: (0.2 + (u - 0.5) * half * 1.75, y0 + (y1 - y0) * v, u * 0 + ROAD - 0.036), w)


def tallgrass(rng, y0, y1, xmin=0.85, xmax=30, keep=(), n=15000, name="tallgrass", h=(0.75, 1.25)):
    """Waist-high grass, wet, bending; clumps as merged objects."""
    ms = [D.mat("tg1", (0.055, 0.105, 0.030), 0.40, (0.105, 0.130, 0.042), 2), D.mat("tg2", (0.115, 0.125, 0.045), 0.5, (0.060, 0.085, 0.030), 2)]
    for k in range(6):
        t = D.tuft(rng, ms[k % 2], 30, rng.uniform(*h), rng.uniform(0.35, 0.85))
        sp = []
        while len(sp) < n // 6:
            y = rng.uniform(y0, y1)
            x = 0.2 + rng.choice((-1, 1)) * (xmin + (xmax - xmin) * rng.random() ** 2.1)
            if any(a < x < b and c < y < d for a, b, c, d in keep):
                continue
            sp.append((x, y, 0.06, rng.uniform(0.75, 1.25) * (0.70 if abs(x - 0.2) < 1.3 else 1), rng.uniform(0, 6.3), 0))
        D.merged(name, t, sp)


def palm(x, y, h, rng, mats):
    """Moriche: a tall ringed trunk, a skirt of dead leaves, a crown of split fans."""
    tr, gr, dr = mats
    e = bpy.data.objects.new("palm", None)
    e.location = (x, y, 0)
    bpy.context.scene.collection.objects.link(e)
    a, lean = rng.uniform(0, 6.3), rng.uniform(0.1, 0.7)
    ax = lambda z: Vector((math.cos(a) * lean * (z / h) ** 2, math.sin(a) * lean * (z / h) ** 2, z))    # noqa: E731
    rows = []
    for i in range(150):
        z = -0.1 + (h + 0.1) * i / 149
        r = 0.150 - 0.035 * z / h + 0.08 * math.exp(-max(0, z) * 2.2) + 0.008 * (i % 3 == 0)
        c = ax(max(z, 0))
        rows.append([(c.x + math.cos(q) * r, c.y + math.sin(q) * r, z) for q in [2 * math.pi * k / 18 for k in range(18)]])
    D.loft("palm_trunk", rows, tr, e)
    for dead in (0, 1):
        bm = bmesh.new()
        for _ in range(22 if not dead else 16):
            q, up = rng.uniform(0, 6.283), (rng.uniform(-0.25, 1.35) if not dead else rng.uniform(-1.45, -0.85))
            d = Vector((math.cos(q) * math.cos(up), math.sin(q) * math.cos(up), math.sin(up)))
            c = ax(h) + Vector((0, 0, 0.1 - 0.25 * dead))
            L = rng.uniform(1.0, 1.6) * (0.62 if dead else 1)
            tip = c + d * L + Vector((0, 0, -0.16 * L))
            s = d.cross(Vector((0, 0, 1))).normalized()
            w = s * 0.018
            bm.faces.new([bm.verts.new(v) for v in (c - w, c + w, tip + w * 0.6, tip - w * 0.6)])
            nrm = s.cross(d).normalized()
            fan, m = rng.uniform(0.75, 1.10) * (0.8 if dead else 1), 34
            for k in range(m):
                b = (k / (m - 1) - 0.5) * 2 * 1.95
                v = (d * math.cos(b) + s * math.sin(b)).normalized()
                p1 = tip + v * fan * 0.42 + nrm * 0.03 * (-1) ** k
                p2 = tip + v * fan * rng.uniform(0.85, 1.05) + Vector((0, 0, -rng.uniform(0.10, 0.42) * fan * (1 + dead)))
                g = v.cross(nrm).normalized() * 0.026
                bm.faces.new([bm.verts.new(x_) for x_ in (tip, p1 - g, p2, p1 + g)])
        D.obj("palm_fan", bm, dr if dead else gr, e, shade=False)
    return e


def palmset(rng, spots):
    m = (D.mat("ptrunk", (0.115, 0.100, 0.085), 0.9, (0.055, 0.048, 0.042), 5, 0.6), D.mat("pfan", (0.050, 0.090, 0.030), 0.45, (0.085, 0.115, 0.038), 2),
         D.mat("pdead", (0.150, 0.110, 0.060), 0.9, (0.085, 0.060, 0.034), 3))
    return [palm(x, y, h, rng, m) for x, y, h in spots]


def wirefence(rng, x, y0, y1, gap=()):
    m = D.mat("fpost", (0.125, 0.108, 0.090), 0.95, (0.060, 0.052, 0.044), 7, 0.8)
    wr = D.mat("fwire", (0.085, 0.060, 0.045), 0.6, (0.045, 0.034, 0.028), 40)
    pts, y = [], y0
    while y < y1:
        xx, h, lean = x + rng.uniform(-0.08, 0.08), rng.uniform(1.15, 1.45), (rng.uniform(-0.10, 0.10), rng.uniform(-0.12, 0.12))
        D.tube("fpost", [Vector((xx, y, -0.1)), Vector((xx + lean[0] * 0.5 + rng.uniform(-0.02, 0.02), y + lean[1] * 0.5, h * 0.55)), Vector((xx + lean[0], y + lean[1], h))], rng.uniform(0.045, 0.062), m, None)
        pts.append((xx, y, h, lean))
        y += rng.uniform(2.2, 2.9)
    for k, u in enumerate((0.34, 0.58, 0.84)):
        line = []
        for a, b in zip(pts, pts[1:]):
            p, q = (Vector((c[0] + c[3][0] * u + 0.05, c[1] + c[3][1] * u, c[2] * u)) for c in (a, b))
            for j in range(4):
                v = j / 4
                line.append(p.lerp(q, v) + Vector((0, 0, -0.05 * math.sin(math.pi * v))))
        cu = bpy.data.curves.new("fwire", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0035, 1
        sp = cu.splines.new("POLY")
        sp.points.add(len(line) - 1)
        for i, p in enumerate(line):
            sp.points[i].co = (*p, 1)
        cu.materials.append(wr)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("fwire", cu))
    return pts


class Fireflies:
    def __init__(self, sc, rng, n=70):
        self.m = []
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.0085)
        o = bpy.context.object
        me = o.data
        bpy.data.objects.remove(o)
        self.o = []
        for k in range(6):
            m, b = V.emit(f"fly{k}", (0.70, 1.0, 0.25), 0.0)
            self.m.append(b)
        for i in range(n):
            q = me.copy()
            q.materials.append(bpy.data.materials[f"fly{i % 6}"])
            o = bpy.data.objects.new("firefly", q)
            sc.collection.objects.link(o)
            self.o.append((o, rng.choice((-1, 1)) * rng.uniform(1.2, 7), rng.uniform(1, 16), rng.uniform(0.5, 2.0), rng.uniform(0, 6)))

    def set(self, t, y, on=1.0, back=False):
        for k, b in enumerate(self.m):
            b.inputs["Emission Strength"].default_value = on * 38 * max(0, math.sin(t * (1.1 + 0.13 * k) + k * 1.9)) ** 6
        for o, a, b, c, p in self.o:
            o.location = (0.2 + a + 0.35 * math.sin(t * 0.5 + p), y + (-b if back else b) + 0.35 * math.sin(t * 0.37 + 2 * p), c + 0.22 * math.sin(t * 0.8 + 3 * p))


def hurricane(x, y, z, sc):
    """A hanging storm lamp: tin base and cap, wire cage, glass chimney, a flame."""
    tin = D.mat("lamptin", (0.13, 0.055, 0.035), 0.45, (0.075, 0.035, 0.026), 14, 0.3)
    e = bpy.data.objects.new("lamp", None)
    e.location = (x, y, z)
    sc.collection.objects.link(e)
    ring = lambda p, n=32: [[(math.cos(t) * r, math.sin(t) * r, zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r in p]    # noqa: E731
    D.loft("lamp_base", ring([(-0.40, 0.060), (-0.395, 0.070), (-0.345, 0.070), (-0.325, 0.045), (-0.30, 0.030), (-0.29, 0.032)]), tin, e)
    D.loft("lamp_cap", ring([(-0.125, 0.034), (-0.115, 0.055), (-0.095, 0.050), (-0.070, 0.030), (-0.045, 0.032), (-0.035, 0.012)]), tin, e)
    for s in (-1, 1):
        D.tube("lamp_arm", [Vector((s * 0.062, 0, -0.37)), Vector((s * 0.092, 0, -0.30)), Vector((s * 0.090, 0, -0.14)), Vector((s * 0.045, 0, -0.085))], 0.0065, tin, e)
    D.tube("lamp_bail", [Vector((-0.075, 0, -0.115)), Vector((-0.045, 0, -0.020)), Vector((0, 0, 0.0)), Vector((0.045, 0, -0.020)), Vector((0.075, 0, -0.115))], 0.0026, tin, e)
    g = bpy.data.materials.new("lampglass")
    g.use_nodes = True
    b = g.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (1.0, 0.93, 0.80, 1), 0.08
    b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = 1.0, 1.08
    o = D.loft("lamp_glass", ring([(-0.29, 0.032), (-0.255, 0.054), (-0.215, 0.060), (-0.165, 0.046), (-0.125, 0.034)]), g, e, cap=False)
    o.visible_shadow = False
    fm, fb = V.emit("lampflame", (1.0, 0.55, 0.16), 16)
    f = D.loft("lamp_flame", ring([(-0.285, 0.004), (-0.268, 0.0125), (-0.250, 0.0135), (-0.225, 0.007), (-0.200, 0.001)], 16), fm, e)
    f.visible_shadow = False
    ld = bpy.data.lights.new("lampl", "POINT")
    ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.60, 0.24), 0.035, 30
    lo = bpy.data.objects.new("lampl", ld)
    lo.location, lo.parent = (0, 0, -0.235), e
    sc.collection.objects.link(lo)
    return e, ld


def machete(parent=None):
    """Handle at the origin, blade along +X."""
    st = D.mat("blade", (0.33, 0.33, 0.34), 0.32, (0.17, 0.15, 0.14), 18, 0.25)
    st.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    wd = D.mat("bladewood", (0.105, 0.060, 0.032), 0.6, (0.055, 0.032, 0.018), 12, 0.3)
    e = bpy.data.objects.new("machete", None)
    e.parent = parent
    bpy.context.scene.collection.objects.link(e)
    bm = bmesh.new()
    top, bot = [(0.06, 0.018), (0.20, 0.022), (0.40, 0.027), (0.56, 0.030), (0.645, 0.020), (0.675, -0.004)], [(0.06, -0.016), (0.20, -0.022), (0.40, -0.034), (0.54, -0.046), (0.62, -0.042), (0.665, -0.022)]
    for s in (-1, 1):
        a = [bm.verts.new((x, s * 0.0016, z)) for x, z in top]
        b = [bm.verts.new((x, s * 0.0002, z)) for x, z in bot]
        for i in range(5):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]) if s < 0 else (b[i], b[i + 1], a[i + 1], a[i]))
    D.obj("m_blade", bm, st, e, shade=False)
    D.tube("m_grip", [Vector((-0.075, 0, -0.012)), Vector((-0.045, 0, 0.0)), Vector((0.0, 0, 0.003)), Vector((0.065, 0, 0.0))], 0.0165, wd, e)
    for x in (-0.03, 0.02):
        D.tube("m_rivet", [Vector((x, -0.018, 0.001)), Vector((x, 0.018, 0.001))], 0.0045, st, e)
    return e


def ranch(y, rng, sc):
    """House front at y facing the road (-Y): whitewashed mud wall, a porch of worn boards under palm thatch."""
    adobe = D.mat("adobe", (0.40, 0.36, 0.30), 0.95, (0.24, 0.20, 0.155), 1.6, 0.5, (0.0, 1.0, (0.12, 0.085, 0.060)))
    tim = D.mat("rtimber", (0.095, 0.068, 0.046), 0.9, (0.046, 0.034, 0.025), 6, 0.8)
    brd = D.mat("rboard", (0.145, 0.108, 0.076), 0.85, (0.075, 0.056, 0.041), 7, 0.8)
    dor = D.mat("rdoor", (0.050, 0.095, 0.090), 0.8, (0.085, 0.066, 0.048), 6, 0.7)                  # old green paint
    tha = D.mat("rthatch", (0.150, 0.118, 0.066), 1.0, (0.062, 0.050, 0.031), 16, 1.0)
    F, x0, w, dp = 0.42, 0.2, 8.2, 2.7
    V.box("r_wall", (x0, y + 0.12, F + 1.75), (w, 0.24, 3.5), adobe, 0.03)
    V.box("r_body", (x0, y + 2.6, F + 1.40), (w, 4.8, 2.8), adobe)
    n = int(w / 0.185)
    for k in range(n):                                       # boards run toward the door, each a little different
        xx = x0 - w / 2 + (k + 0.5) * w / n
        V.box("r_board", (xx, y - dp / 2 + rng.uniform(-0.03, 0.03), F - 0.02 + rng.uniform(-0.004, 0.004)), (w / n - 0.010, dp, 0.04), brd, 0.005, (0, rng.uniform(-0.006, 0.006), 0))
    V.box("r_joist", (x0, y - dp + 0.12, F - 0.10), (w, 0.10, 0.12), tim)
    V.box("r_under", (x0, y - dp / 2 + 0.2, F / 2 - 0.06), (w - 0.3, dp - 0.5, F - 0.12), D.mat("dark", (0.006, 0.005, 0.005), 1.0))
    for k in range(3):
        V.box("r_step", (x0, y - dp - 0.14 - 0.26 * k, F - 0.10 - 0.115 * k), (1.5, 0.28, 0.07), brd, 0.01)
    for xx in (-3.9, -1.35, 1.35, 3.9):
        D.tube("r_post", [Vector((x0 + xx, y - dp + 0.12, 0)), Vector((x0 + xx + rng.uniform(-0.03, 0.03), y - dp + 0.12, 1.5)), Vector((x0 + xx, y - dp + 0.12, F + 2.92))], 0.075, tim, None)
    D.tube("r_beam", [Vector((x0 - w / 2 - 0.2, y - dp + 0.12, F + 2.96)), Vector((x0, y - dp + 0.12, F + 2.93)), Vector((x0 + w / 2 + 0.2, y - dp + 0.12, F + 2.96))], 0.075, tim, None)
    for k in range(12):                                      # rafters
        xx = x0 - w / 2 + 0.3 + k * (w - 0.6) / 11
        D.tube("r_raft", [Vector((xx, y - dp - 0.35, F + 2.98)), Vector((xx, y - dp / 2, F + 3.22)), Vector((xx, y + 0.2, F + 3.50))], 0.038, tim, None)
    # thatch: one slope down over the porch
    rows = []
    for v, z in ((-0.55, 3.04), (-0.55, 3.20), (0.2, 3.40), (1.2, 3.72), (2.6, 4.45), (4.0, 5.2), (5.2, 5.75)):
        row = []
        for i in range(90):
            xx = x0 - w / 2 - 0.45 + (w + 0.9) * i / 89
            row.append((xx, y - dp + v + 0.05 * noise.noise((xx * 3, v, 0)), F + z + 0.05 * noise.noise((xx * 2, v * 3, 4))))
        rows.append(row)
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(89):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = D.obj("r_roof", bm, tha)
    s = o.modifiers.new("t", "SOLIDIFY")
    s.thickness, s.offset = 0.10, -1
    bm = bmesh.new()
    for _ in range(5200):
        xx = x0 + rng.uniform(-1, 1) * (w / 2 + 0.45)
        p = Vector((xx, y - dp - 0.55 + rng.uniform(-0.05, 0.10), F + 3.06 + rng.uniform(-0.06, 0.10)))
        d = Vector((rng.gauss(0, 0.14), rng.gauss(-0.12, 0.14), -1)).normalized() * rng.uniform(0.10, 0.30)
        q = Vector((0.007, 0, 0))
        bm.faces.new([bm.verts.new(v) for v in (p - q, p + q, p + d)])
    D.obj("r_fringe", bm, tha, shade=False)
    # door, barred window
    dx = x0 + 0.05
    for k in range(5):
        V.box("r_doorp", (dx - 0.36 + 0.18 * k, y - 0.012 + rng.uniform(-0.003, 0.003), F + 1.02), (0.172, 0.05, 2.02), dor, 0.006)
    for zz in (0.45, 1.60):
        V.box("r_doorl", (dx, y - 0.045, F + zz), (0.86, 0.03, 0.12), dor, 0.006)
    for a, b, c in ((dx - 0.51, F + 1.06, (0.11, 0.12, 2.14)), (dx + 0.51, F + 1.06, (0.11, 0.12, 2.14)), (dx, F + 2.12, (1.16, 0.13, 0.12))):
        V.box("r_frame", (a, y - 0.03, b), c, tim, 0.01)
    V.box("r_window", (x0 - 2.55, y - 0.005, F + 1.45), (0.95, 0.03, 0.85), D.mat("dark", (0.006, 0.005, 0.005), 1.0))
    for a, b, c in ((-0.52, 0, (0.09, 0.12, 1.02)), (0.52, 0, (0.09, 0.12, 1.02)), (0, 0.47, (1.12, 0.12, 0.09)), (0, -0.47, (1.12, 0.14, 0.09))):
        V.box("r_wframe", (x0 - 2.55 + a, y - 0.03, F + 1.45 + b), c, tim, 0.008)
    for k in range(5):
        D.tube("r_bar", [Vector((x0 - 2.55 - 0.36 + 0.18 * k, y - 0.055, F + 1.0)), Vector((x0 - 2.55 - 0.36 + 0.18 * k, y - 0.055, F + 1.9))], 0.017, tim, None)
    # things that live on a porch: a water jar, a bench, a rope, a chair with a hide seat
    clay = D.mat("tinaja", (0.27, 0.125, 0.065), 0.75, (0.16, 0.075, 0.042), 6, 0.3)
    ring = lambda cx, cy, p, n=44: [[(cx + math.cos(t) * r, cy + math.sin(t) * r, zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r in p]    # noqa: E731
    D.loft("r_jar", ring(x0 + 2.75, y - 0.55, [(F, 0.12), (F + 0.05, 0.17), (F + 0.22, 0.265), (F + 0.40, 0.275), (F + 0.56, 0.19), (F + 0.62, 0.135), (F + 0.67, 0.15), (F + 0.665, 0.125), (F + 0.55, 0.12), (F + 0.45, 0.01)]), clay, None)
    V.box("r_bench", (x0 - 2.6, y - 0.42, F + 0.44), (1.7, 0.34, 0.05), brd, 0.01)
    for sx in (-0.72, 0.72):
        V.box("r_benchl", (x0 - 2.6 + sx, y - 0.42, F + 0.21), (0.06, 0.28, 0.42), brd, 0.01)
    rp = D.mat("rrope", (0.27, 0.215, 0.13), 0.95, (0.16, 0.125, 0.075), 30, 0.7)
    for k in range(5):
        D.tube("r_coil", [Vector((x0 + 1.52 + (0.15 + 0.008 * k) * math.cos(q), y - 0.035 - 0.012 * k, F + 1.52 + (0.19 + 0.006 * k) * math.sin(q))) for q in [2 * math.pi * i / 18 for i in range(19)]], 0.0105, rp, None)
    nail = D.mat("rnail", (0.05, 0.045, 0.042), 0.6)
    for a, b in ((1.52, 1.72), (-0.86, 1.60), (-1.24, 1.60)):
        D.tube("r_nail", [Vector((x0 + a, y + 0.02, F + b)), Vector((x0 + a, y - 0.075, F + b + 0.012))], 0.0055, nail, None)
    lamp, ld = hurricane(x0 + 0.95, y - 1.30, F + 2.45, sc)
    D.tube("r_hook", [Vector((x0 + 0.95, y - 1.30, F + 2.45)), Vector((x0 + 0.95, y - 1.30, F + 3.20))], 0.004, nail, None)
    m = machete()
    m.location, m.rotation_euler = (x0 - 1.28, y - 0.055, F + 1.625), (0, 0, 0)
    return dict(floor=F, lamp=lamp, light=ld, machete=m, wall=(x0 - 1.28, y - 0.055, F + 1.625))


def room(x, y, z, rng, sc):
    """Inside, seen from a hammock: the barred door ahead (+Y), a small barred window on the right with the storm in it, roof poles."""
    ad = D.mat("iadobe", (0.30, 0.27, 0.225), 0.95, (0.19, 0.160, 0.125), 1.4, 0.45, (0.0, 0.9, (0.10, 0.075, 0.055)))
    tim, dor = bpy.data.materials["rtimber"], bpy.data.materials["rdoor"]
    fl = D.mat("ifloor", (0.105, 0.072, 0.050), 0.8, (0.060, 0.042, 0.031), 2.2, 0.4)
    V.box("i_floor", (x, y, z - 0.05), (5.2, 5.4, 0.1), fl)
    V.box("i_wallL", (x - 2.3, y, z + 1.6), (0.24, 5.4, 3.4), ad)
    for c, s in (((x + 2.3, y - 1.75, z + 1.6), (0.24, 1.9, 3.4)), ((x + 2.3, y + 1.95, z + 1.6), (0.24, 1.5, 3.4)), ((x + 2.3, y + 0.2, z + 0.55), (0.24, 2.0, 1.1)), ((x + 2.3, y + 0.2, z + 2.75), (0.24, 2.0, 1.1))):
        V.box("i_wallR", c, s, ad, 0.004)
    V.box("i_back", (x, y - 2.7, z + 1.6), (4.8, 0.2, 3.4), ad)
    for c, s in (((x - 1.45, y + 2.6, z + 1.6), (1.9, 0.24, 3.4)), ((x + 1.45, y + 2.6, z + 1.6), (1.9, 0.24, 3.4)), ((x, y + 2.6, z + 2.75), (1.1, 0.24, 1.2))):
        V.box("i_front", c, s, ad, 0.004)
    for k in range(5):
        V.box("i_doorp", (x - 0.36 + 0.18 * k, y + 2.56 + rng.uniform(-0.003, 0.003), z + 1.05), (0.172, 0.05, 2.08), dor, 0.006)
    for zz in (0.42, 1.62):
        V.box("i_doorl", (x, y + 2.52, z + zz), (0.88, 0.035, 0.12), dor, 0.006)
    for sx in (-0.62, 0.62):
        V.box("i_brk", (x + sx, y + 2.44, z + 1.05), (0.09, 0.10, 0.16), tim, 0.01)
    bar = V.box("i_bar", (x, y + 2.42, z + 1.09), (1.62, 0.07, 0.095), tim, 0.015)
    for k in range(4):                                       # window bars
        D.tube("i_wbar", [Vector((x + 2.30, y - 0.62 + 0.55 * k, z + 1.05)), Vector((x + 2.30, y - 0.62 + 0.55 * k, z + 2.25))], 0.020, tim, None)
    for k in range(9):                                       # poles and thatch overhead
        D.tube("i_pole", [Vector((x - 2.5, y - 2.5 + 0.62 * k, z + 2.98)), Vector((x, y - 2.5 + 0.62 * k + 0.02, z + 3.02)), Vector((x + 2.5, y - 2.5 + 0.62 * k, z + 2.98))], 0.042, tim, None)
    th = bpy.data.materials["rthatch"]
    V.box("i_roof", (x, y, z + 3.22), (5.2, 5.6, 0.10), th)
    bm = bmesh.new()
    for _ in range(6500):
        p = Vector((x + rng.uniform(-2.3, 2.3), y + rng.uniform(-2.6, 2.6), z + 3.18))
        d = Vector((rng.gauss(0, 0.9), rng.gauss(0, 0.5), -abs(rng.gauss(0, 0.35)))).normalized() * rng.uniform(0.06, 0.26)
        q = Vector((-d.y, d.x, 0)).normalized() * 0.004
        bm.faces.new([bm.verts.new(v) for v in (p - q, p + q, p + d)])
    D.obj("i_straw", bm, th, shade=False)
    # the hammock you lie in: its edges rise on both sides, tassels
    cl = D.mat("hammock", (0.36, 0.30, 0.21), 0.95, (0.25, 0.19, 0.125), 45, 0.8)
    red = D.mat("hammockr", (0.24, 0.050, 0.036), 0.95, (0.15, 0.034, 0.026), 45, 0.8)

    def cloth(u, v):
        s = (u - 0.5) * 2
        yy = y - 1.9 + 2.55 * v
        sag = 0.62 + 0.95 * (2 * v - 1) ** 2 * 0.55
        wd = 0.50 * (1 - 0.72 * np.abs(2 * v - 1) ** 2.6)
        return x + s * wd, yy, z + sag + 0.36 * np.abs(s) ** 2.4 * (1 - 0.4 * np.abs(2 * v - 1)) + 0.012 * np.sin(s * 22) * np.abs(2 * v - 1)
    o = V.grid("hammock", 90, 120, cloth, cl)
    o.data.materials.append(red)
    for p in o.data.polygons:                                # woven stripes along its length
        c = p.center.x - x
        if 0.045 < (abs(c) * 4.2) % 0.5 < 0.14:
            p.material_index = 1
    # your legs under a wool blanket, feet at the far end
    wool = D.mat("i_wool", (0.105, 0.120, 0.165), 1.0, (0.060, 0.070, 0.100), 60, 1.0)
    cream = D.mat("i_cream", (0.34, 0.31, 0.25), 1.0, (0.24, 0.21, 0.165), 60, 1.0)

    def blanket(u, v):
        q = (u - 0.5) * 2
        yy = y - 1.35 + 1.62 * v
        w = 2 * ((yy - (y - 1.9)) / 2.55) - 1
        xx = x + q * 0.30
        z0 = z + 0.62 + 0.5225 * w ** 2 + 0.36 * (np.abs(q) * 0.30 / 0.50) ** 2.4
        leg = np.exp(-((np.abs(q) - 0.36) / 0.27) ** 2) * (0.150 - 0.055 * v)
        foot = np.exp(-((np.abs(q) - 0.40) / 0.19) ** 2) * 0.165 * np.exp(-((v - 0.90) / 0.055) ** 2) * (1 + 0.18 * np.sign(q))
        knee = 0.030 * np.exp(-((v - 0.42) / 0.16) ** 2) * np.exp(-((np.abs(q) - 0.36) / 0.30) ** 2)
        fold = 0.010 * np.sin(yy * 21 + q * 5) * np.exp(-(q / 0.5) ** 2) + 0.012 * V.nz(xx, yy, 7)
        return xx, yy, z0 + 0.018 + leg + foot + knee + fold * (1 - np.abs(q) ** 4)
    b = V.grid("i_blanket", 110, 200, blanket, wool)
    b.data.materials.append(cream)
    for p in b.data.polygons:
        if 0.62 < (p.center.y - y + 1.35) / 1.62 < 0.66 or 0.70 < (p.center.y - y + 1.35) / 1.62 < 0.72:
            p.material_index = 1
    for s in (-1, 1):
        D.tube("i_rope", [Vector((x + 0.0, y + 0.62, z + 1.17)), Vector((x + s * 0.02, y + 1.6, z + 1.9)), Vector((x, y + 2.42, z + 2.55))], 0.010, bpy.data.materials["rrope"], None)
    ld = bpy.data.lights.new("roomfill", "AREA")
    ld.color, ld.size, ld.energy = (0.42, 0.42, 0.80), 1.4, 0
    lo = bpy.data.objects.new("roomfill", ld)
    lo.location, lo.rotation_euler = (x + 2.9, y + 0.2, z + 2.1), Vector((-1, 0.05, -0.28)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo)
    return dict(bar=bar, light=ld)


def fist(parent, skin_col=(0.30, 0.185, 0.125)):
    """A right hand closed round a grip that runs along X through the origin; forearm and rolled sleeve going down and back (-Z, -Y)."""
    bpy.ops.object.select_all(action="DESELECT")
    obs = []

    def cap(a, b, r0, r1, n=6):
        a, b = Vector(a), Vector(b)
        for i in range(n):
            u = i / (n - 1)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r0 + (r1 - r0) * u, location=a + (b - a) * u)
            obs.append(bpy.context.object)
    arc = lambda x, a, r: Vector((x, r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))    # noqa: E731
    for j in range(4):
        x, r = -0.030 + 0.021 * j, (0.0098, 0.0108, 0.0112, 0.0108)[j]
        p = [arc(x, a, 0.0275) for a in (205, 150, 85, 25, -30)]
        for k in range(4):
            cap(p[k], p[k + 1], r * (1 - 0.05 * k), r * (0.95 - 0.05 * k), 4)
    cap((-0.032, -0.036, -0.030), (0.034, -0.038, -0.022), 0.0215, 0.0225, 7)
    cap((-0.026, -0.032, -0.062), (0.026, -0.030, -0.060), 0.023, 0.022, 6)
    cap((0.020, -0.020, -0.050), (0.044, 0.004, -0.026), 0.0165, 0.0135, 5), cap((0.044, 0.004, -0.026), (0.052, 0.024, 0.004), 0.0130, 0.0100, 4)
    cap((0.0, -0.036, -0.075), (-0.012, -0.066, -0.170), 0.027, 0.026, 7), cap((-0.012, -0.066, -0.170), (-0.03, -0.12, -0.33), 0.026, 0.040, 9)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    h = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m = h.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.0026
    m = h.modifiers.new("s", "SMOOTH")
    m.factor, m.iterations = 0.6, 5
    h.data.materials.clear()
    h.data.materials.append(D.mat("fistskin", skin_col, 0.5, tuple(c * 0.68 for c in skin_col), 45, 0.08))
    bpy.context.view_layer.update()
    me = h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().copy()
    h.modifiers.clear()
    h.data = me
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    h.name, h.parent = "fist", parent
    cl = D.mat("sleeve", (0.10, 0.115, 0.13), 0.95, (0.055, 0.065, 0.075), 26, 0.6)
    rows, f = [], D.bez([Vector((-0.018, -0.088, -0.235)), Vector((-0.032, -0.125, -0.34)), Vector((-0.06, -0.21, -0.56)), Vector((-0.09, -0.30, -0.80))], 36)
    for i, p in enumerate(f):
        t = (f[min(i + 1, 36)] - f[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((1, 0, 0.1))).normalized()
        b = t.cross(a)
        r = 0.050 + 0.018 * i / 36 + 0.004 * math.sin(i * 1.3) + (0.006 if i < 5 else 0)
        rows.append([p + a * math.cos(q) * r + b * math.sin(q) * r * (1 + 0.05 * math.sin(3 * q + i * 0.7)) for q in [2 * math.pi * k / 36 for k in range(36)]])
    D.loft("sleeve", rows, cl, parent)
    return h

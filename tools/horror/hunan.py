"""The bell on the mountain: a cliff road among stone pillars, the priest who leads the dead home, seven stiff walkers in tall hats
with a paper charm over each face, and two rooms of an old inn. Everything is modelled here; no gore, no film costume."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import detail as D
import hag as H
import village as V
import wheat as W

GAP = 0.62                    # from one walker to the next: exactly one hop
ROAD = 0.165
BEND, RAD = 10.0, 7.0         # the road runs straight up +Y to BEND, then turns right round the rock
HEAD = Vector((0, -0.012, 1.600))      # centre of a walker's skull


_P = np.random.default_rng(41).permutation(256)
_P = np.concatenate([_P, _P, _P])
_GR = np.array([(1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0), (1, 0, 1), (-1, 0, 1), (1, 0, -1), (-1, 0, -1), (0, 1, 1), (0, -1, 1), (0, 1, -1), (0, -1, -1)], float)


def nz(x, y, f, s=0.0):
    """Gradient noise over whole arrays at once (about -1..1), many times faster than point by point."""
    q = np.stack(np.broadcast_arrays(np.asarray(x, float) * f + s, np.asarray(y, float) * f + 31.7, np.asarray(float(s) * 0.731 + 0.37)), 0)
    i = np.floor(q).astype(int)
    d = q - i
    i &= 255
    w = d * d * d * (d * (d * 6 - 15) + 10)
    out = 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                g = _GR[_P[_P[_P[i[0] + a] + i[1] + b] + i[2] + c] % 12]
                k = g[..., 0] * (d[0] - a) + g[..., 1] * (d[1] - b) + g[..., 2] * (d[2] - c)
                out = out + k * (w[0] if a else 1 - w[0]) * (w[1] if b else 1 - w[1]) * (w[2] if c else 1 - w[2])
    return out


_FIST = {}


def fist(parent, col, sleeve=False):
    """A closed hand on a grip (plains.fist), modelled once while the scene is still empty and then reused."""
    if "hand" not in _FIST:
        import plains
        n0 = set(bpy.data.objects)
        h = plains.fist(None)
        sl = next(o for o in set(bpy.data.objects) - n0 if o is not h)
        _FIST.update(hand=h.data, sleeve=sl.data)
        for o in (h, sl):
            bpy.data.objects.remove(o)
    if parent is None:
        return None
    me = _FIST["hand"].copy()
    me.materials.clear()
    me.materials.append(D.mat("fistskin", col, 0.5, tuple(c * 0.68 for c in col), 45, 0.08))
    for n, d in (("fist", me),) + ((("sleeve", _FIST["sleeve"]),) if sleeve else ()):
        o = bpy.data.objects.new(n, d)
        o.parent = parent
        bpy.context.scene.collection.objects.link(o)
    if sleeve:                                                 # the rest of the arm, back past the camera
        D.tube("sleeve", [Vector((-0.080, -0.270, -0.72)), Vector((-0.118, -0.385, -1.03)), Vector((-0.215, -0.690, -1.80))], 0.067, _FIST["sleeve"].materials[0], parent)
    return next(o for o in parent.children if o.name.startswith("fist"))


# ---------------------------------------------------------------- the road
def path(s):
    """Centre line: (x, y), angle a of the tangent (0 = +Y, turning towards +X)."""
    if s <= BEND:
        return 0.2, s, 0.0
    a = min((s - BEND) / RAD, 1.45)
    e = max(0.0, s - BEND - 1.45 * RAD)
    return 0.2 + RAD * (1 - math.cos(a)) + e * math.sin(a), BEND + RAD * math.sin(a) + e * math.cos(a), a


def on_road(s, off=0.0):
    """World point beside the centre line (off to the right) and the heading of someone who walks down towards us."""
    x, y, a = path(s)
    return x + math.cos(a) * off, y - math.sin(a) * off, -math.degrees(a)


def _paths(s):
    p = np.array([path(q) for q in s])
    return p[:, 0], p[:, 1], p[:, 2]


def haze(m, col, k, most=1.0):
    """Air between the camera and a far thing: the material fades into the colour of the mist."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    cd, mu, ex, sb, mn, mx, em = (nt.nodes.new(q) for q in ("ShaderNodeCameraData", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMixShader", "ShaderNodeEmission"))
    mu.operation, ex.operation, sb.operation, mn.operation = "MULTIPLY", "EXPONENT", "SUBTRACT", "MULTIPLY"
    mu.inputs[1].default_value, sb.inputs[0].default_value, mn.inputs[1].default_value = -k, 1.0, most
    nt.links.new(cd.outputs["View Distance"], mu.inputs[0]), nt.links.new(mu.outputs[0], ex.inputs[0]), nt.links.new(ex.outputs[0], sb.inputs[1]), nt.links.new(sb.outputs[0], mn.inputs[0])
    nt.links.new(mn.outputs[0], mx.inputs["Fac"]), nt.links.new(src, mx.inputs[1]), nt.links.new(em.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs["Surface"])
    em.inputs["Color"].default_value = (*col, 1)
    return m


def cliff(s, z):
    """How far the rock face stands from the centre line (to the right)."""
    b = 1.34 + 0.34 * nz(s, z, 0.42, 3) + 0.17 * nz(s, z * 1.3, 1.15, 7)
    b += 0.10 * (np.abs(nz(s, z * 1.6, 2.6, 11)) ** 0.7 - 0.35) + 0.035 * nz(s, z * 1.5, 7.5, 5) + 0.012 * nz(s, z, 21, 2)
    b += 0.030 * np.abs(np.sin(z * 4.6 + 1.7 * nz(s, z, 0.8, 9)))
    return np.maximum(b + 0.055 * np.maximum(0, z - 1.6) ** 1.25 - 0.26 * np.exp(-np.maximum(z - 0.12, 0) / 0.22), 1.02)


def land(rng, sc, mist):
    st = D.mat("rockface", (0.175, 0.160, 0.150), 0.72, (0.070, 0.066, 0.064), 2.6, 1.0)
    haze(st, mist, 0.030, 0.9)
    for s0, s1, z0, z1, n, m in ((-9, 0.3, 0, 10, 220, 200), (0.3, 4.2, 0, 3.4, 300, 260), (0.3, 4.2, 3.4, 10, 110, 130), (4.2, 26, 0, 10, 420, 200)):
        def f(u, v, s0=s0, s1=s1, z0=z0, z1=z1):
            s, z = s0 + (s1 - s0) * u, z0 + (z1 - z0) * v
            x, y, a = _paths(s)
            o = cliff(s, z)
            return x + np.cos(a) * o, y - np.sin(a) * o, z
        V.grid("rockface", n, m, f, st)
    dirt = D.mat("cliffroad", (0.135, 0.108, 0.082), 0.92, (0.060, 0.048, 0.038), 2.4, 0.6)

    def g(u, v):
        s = -9 + 34 * v
        o = -0.98 + 2.75 * u
        x, y, a = _paths(s)
        z = ROAD + 0.020 * nz(s, o, 1.6) + 0.009 * nz(s, o, 6.5, 3) - 0.35 * np.clip((-0.70 - o) / 0.28, 0, 1) ** 1.5
        return x + np.cos(a) * o, y - np.sin(a) * o, z
    V.grid("cliffroad", 70, 460, g, dirt)

    def h(u, v):                                               # the drop on the left
        s = -9 + 34 * v
        o = -0.90 - 15 * u ** 1.4
        x, y, a = _paths(s)
        return x + np.cos(a) * o, y - np.sin(a) * o, -0.10 - 0.80 * (-0.90 - o) + 0.35 * nz(x, y, 0.8)
    V.grid("slope", 50, 130, h, D.mat("slopem", (0.060, 0.062, 0.040), 0.95, (0.036, 0.034, 0.026), 2, 1.0))
    rk = D.mat("looser", (0.20, 0.185, 0.170), 0.8, (0.085, 0.080, 0.074), 3.0, 0.9)
    big, flat = [D.rock_mesh(rng, rk, 0.62) for _ in range(4)], [D.rock_mesh(rng, rk, 0.26) for _ in range(4)]
    for k in range(64):                                        # an edge of rough stones along the drop, slabs in the road
        s = -8 + 0.52 * k + rng.uniform(-0.1, 0.1)
        x, y, _ = on_road(s, -0.86 + rng.uniform(-0.05, 0.05))
        D.put(rng.choice(big), x, y, 0.13, rng.uniform(0.13, 0.24), rng.uniform(0, 6.3))
    for k in range(70):
        x, y, _ = on_road(rng.uniform(-8, 24), rng.uniform(-0.55, 0.85))
        D.put(rng.choice(flat), x, y, ROAD - 0.052, rng.uniform(0.14, 0.25), rng.uniform(0, 6.3))
    for k in range(150):
        x, y, _ = on_road(rng.uniform(-8, 24), rng.choice((rng.uniform(-0.95, -0.72), rng.uniform(0.42, 1.0))))
        D.put(rng.choice(big), x, y, ROAD, rng.uniform(0.015, 0.045), rng.uniform(0, 6.3))
    gm = W._translucent(D.mat("cliffgrass", (0.100, 0.115, 0.050), 0.7, (0.150, 0.130, 0.065), 3))
    fm = W._translucent(D.mat("clifffern", (0.050, 0.085, 0.032), 0.6, (0.085, 0.100, 0.040), 4))
    tf, fn = [D.tuft(rng, gm, 40, 0.34, 0.6) for _ in range(3)], [D.fern(rng, fm) for _ in range(4)]
    sp = [[], [], []]
    for _ in range(900):
        s, o = rng.uniform(-8, 24), rng.choice((-0.82, -0.95, -1.3, 1.12)) + rng.gauss(0, 0.10)
        x, y, _ = on_road(s, o)
        sp[rng.randrange(3)].append((x, y, 0.13 if o > -1.0 else -0.02 - 0.80 * (-0.9 - o), rng.uniform(0.5, 1.1), rng.uniform(0, 6.3)))
    for t, q in zip(tf, sp):
        W.scatter("cliffgrass", t, q)
    fp = [[], [], [], []]
    for _ in range(230):
        s, o = rng.uniform(-8, 24), -0.95 - 2.6 * rng.random() ** 1.6
        x, y, _ = on_road(s, o)
        fp[rng.randrange(4)].append((x, y, -0.16 - 0.80 * (-0.9 - o), rng.uniform(0.7, 1.4), rng.uniform(0, 6.3)))
    for t, q in zip(fn, fp):
        W.scatter("clifffern", t, q)
    cu = haze(D.mat("culm", (0.095, 0.110, 0.045), 0.42, (0.125, 0.110, 0.050), 1.2, 0.05), mist, 0.028, 0.92)
    rn = haze(D.mat("culm_ring", (0.24, 0.23, 0.18), 0.8, (0.10, 0.10, 0.07), 9), mist, 0.028, 0.92)
    lf = haze(D.mat("bleaf", (0.055, 0.085, 0.028), 0.6, (0.110, 0.100, 0.036), 2), mist, 0.028, 0.92)
    bam = [V.bamboo_mesh(rng, cu, rn, lf) for _ in range(6)]
    pts = [[] for _ in bam]
    n = 0
    while n < 150:
        s, o = rng.uniform(-9, 25), -1.55 - 7.5 * rng.random() ** 1.3
        if 1.5 < s < 9.5 and o > -3.4:                         # a gap where the gorge opens
            continue
        x, y, _ = on_road(s, o)
        pts[rng.randrange(6)].append((x, y, -0.25 - 0.80 * (-0.9 - o), rng.uniform(0.7, 1.05), rng.uniform(0, 6.3)))
        n += 1
    for t, q in zip(bam, pts):
        W.scatter("gorgebamboo", t, q)
    pillars(rng, mist)


def pillars(rng, mist):
    """Stone pillars standing in the gorge, trees on their heads, fading into the mist."""
    m = haze(D.mat("karst", (0.110, 0.100, 0.096), 0.9, (0.055, 0.052, 0.052), 0.35, 1.0), mist, 0.0165)
    lm = haze(D.mat("karsttree", (0.030, 0.042, 0.022), 0.8, (0.045, 0.052, 0.028), 1.0), mist, 0.0165)
    import marsh
    leaf = marsh.leaf_mesh(rng, lm)
    tr = []
    for x, y, r, top in ((-17, 27, 4.2, 15), (-9, 46, 5.0, 26), (-27, 44, 5.5, 30), (-35, 22, 5.0, 20), (4, 62, 7.0, 33), (-18, 72, 7.0, 44), (-46, 62, 8.0, 40), (20, 80, 9.0, 52), (-32, 98, 9.0, 60), (-60, 95, 10, 52),
                         (-25, 8, 3.8, 9), (0, 110, 10, 66), (44, 70, 9.0, 48), (-52, 34, 6.0, 25), (-20, -14, 4.4, 14), (-38, -8, 5.5, 22)):
        q = rng.uniform(0, 99)

        def f(u, v, x=x, y=y, r=r, top=top, q=q):
            t, z = u * 2 * np.pi, -45 + (top + 45) * v
            c, s = np.cos(t), np.sin(t)
            e = 1 + 0.30 * nz(c * 1.5 + q, s * 1.5 + z * 0.03, 1.0, q) + 0.17 * nz(c * 4 + q, s * 4 + z * 0.06, 1.0, 3) + 0.10 * nz(c * 3 + q, z * 0.28, 1.0, s.mean()) + 0.05 * np.abs(np.sin(z * 0.9 + 2 * c))
            e = e * (1 - 0.45 * np.clip((z - top + 5) / 5, 0, 1) ** 3) * (v < 0.999)
            return x + c * r * e, y + s * r * e, z
        V.grid("karst", 90, 110, f, m)
        for _ in range(46):
            a, d = rng.uniform(0, 6.283), r * 0.62 * math.sqrt(rng.random())
            tr.append((x + math.cos(a) * d, y + math.sin(a) * d, top - 0.9 + rng.uniform(-0.4, 1.3) + 0.8 * (1 - d / r), rng.uniform(3.5, 7.5), rng.uniform(0, 6.3)))
        for _ in range(26):
            a, z = rng.uniform(0, 6.283), rng.uniform(-6, top - 3)
            tr.append((x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02, z, rng.uniform(2.5, 5.0), rng.uniform(0, 6.3)))
    W.scatter("karsttree", leaf, tr)
    for o in bpy.data.objects:                                 # far things and stems do not stand in the moon's way
        if o.name.startswith(("karst", "gorgebamboo")):
            o.visible_shadow = False


def halo(name, col):
    """The glow round a light in mist: a soft disc that always faces the camera. Returns put(place, camera, radius, strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    N = lambda k: n.nodes.new(k)    # noqa: E731
    co, ln, mp, pw, mu, ad, tr, em, ou = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeMapRange"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeAddShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    ln.operation, pw.operation, pw.inputs[1].default_value, mu.operation = "LENGTH", "POWER", 2.6, "MULTIPLY"
    mp.inputs["From Min"].default_value, mp.inputs["From Max"].default_value, mp.inputs["To Min"].default_value, mp.inputs["To Max"].default_value = 0.0, 1.0, 1.0, 0.0
    n.links.new(co.outputs["Object"], ln.inputs[0]), n.links.new(ln.outputs["Value"], mp.inputs["Value"]), n.links.new(mp.outputs["Result"], pw.inputs[0]), n.links.new(pw.outputs[0], mu.inputs[0])
    n.links.new(mu.outputs[0], em.inputs["Strength"]), n.links.new(tr.outputs[0], ad.inputs[0]), n.links.new(em.outputs[0], ad.inputs[1]), n.links.new(ad.outputs[0], ou.inputs["Surface"])
    em.inputs["Color"].default_value = (*col, 1)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1, fill_type="NGON")
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False

    def put(at, cam, r, k):
        o.hide_render = o.hide_viewport = k < 0.002
        o.matrix_world = Matrix.Translation(at) @ (Vector(cam) - Vector(at)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(r, 4)
        mu.inputs[1].default_value = k
    return put


def fog(mist, density=0.020):
    m = bpy.data.materials.new("fogvol")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    v, o = nt.nodes.new("ShaderNodeVolumePrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = density, 0.35
    v.inputs["Color"].default_value = (*mist, 1)
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    b = V.box("fogbox", (-3, 9, 4), (24, 44, 13), m, 0.0)
    b.modifiers.clear()
    b.data.materials.clear()
    b.data.materials.append(m)
    return b, v


# ---------------------------------------------------------------- the dead
def charm(torn=False):
    """A strip of yellow paper with a red painted charm (strokes only, no real writing), hanging from its top edge along -Z."""
    w, L, nx, ny = 0.116, 0.265, 78, 190
    lines = []
    seg = lambda p: lines.extend(zip(p, p[1:]))    # noqa: E731
    c = lambda cx, cy, r, a0, a1, n=22, k=1.0: [(cx + r * k * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]    # noqa: E731
    for q in (-0.024, 0.0, 0.024):                             # three points, a roof, a long stem that coils, two side strokes
        seg(c(q, -0.026 + 0.004 * (q == 0), 0.0042, 0, 6.29, 10))
    seg([(0.0, -0.040), (-0.012, -0.056), (-0.038, -0.070)]), seg([(0.0, -0.040), (0.014, -0.057), (0.038, -0.068)])
    seg([(0.001, -0.050), (0.003, -0.100), (-0.001, -0.150), (0.002, -0.186)])
    seg([(-0.024, -0.088), (0.022, -0.084)]), seg([(-0.020, -0.106), (0.026, -0.101)]), seg([(-0.030, -0.124), (0.020, -0.120), (0.030, -0.128)])
    seg([(-0.032, -0.142), (-0.030, -0.168), (-0.038, -0.198), (-0.030, -0.214)]), seg([(0.030, -0.140), (0.033, -0.170), (0.038, -0.200), (0.028, -0.212)])
    seg([(0.021 * (1 - q / 46) * math.cos(1.57 + q * 0.42), -0.208 + 0.021 * (1 - q / 46) * math.sin(1.57 + q * 0.42)) for q in range(40)])
    A = np.array([a for a, _ in lines])
    B = np.array([b for _, b in lines])
    rg = random.Random(7)
    vs, col = [], []
    cut = lambda x: max(-L, -0.118 - 1.10 * (x + 0.05) + 0.008 * math.sin(x * 210) + 0.004 * math.sin(x * 530 + 1) + 0.002 * math.sin(x * 1300)) if torn else -L    # noqa: E731
    for j in range(ny):
        for i in range(nx):
            x = (i / (nx - 1) - 0.5) * w
            z = cut(x) * j / (ny - 1)
            P = np.array([x, z])
            d = B - A
            u = np.clip(((P - A) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
            r = np.sqrt((((A + d * u[:, None]) - P) ** 2).sum(1)).min()
            col.append(min(1, max(0, (0.0034 - r) / 0.0012)))
            vs.append((x, -0.006 * math.sin(3.1 * -z / L) + 0.0015 * math.sin(x * 90) + 6.5 * x * x, z))
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new("j_charm" + ("_torn" if torn else ""))
    me.from_pydata(vs, [], fs)
    ca = me.color_attributes.new("ink", "FLOAT_COLOR", "POINT")
    for k, q in enumerate(col):
        ca.data[k].color = (q, q, q, 1)
    for p in me.polygons:
        p.use_smooth = True
    m = D.mat("j_paper" + str(torn), (0.46, 0.325, 0.105), 0.9, (0.33, 0.225, 0.070), 22, 0.10)
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    vc, mx = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
    vc.layer_name, mx.data_type = "ink", "RGBA"
    nt.links.new(vc.outputs["Color"], mx.inputs["Factor"]), nt.links.new(src, mx.inputs["A"]), nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    mx.inputs["B"].default_value = (0.36, 0.014, 0.010, 1)
    me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
    o.shape_key_add(name="Basis")
    a, q = o.shape_key_add(name="lift"), o.shape_key_add(name="wave")
    for i, (x, y, z) in enumerate(vs):
        u = -z / L
        a.data[i].co = (x, y - 0.105 * u ** 1.5, z + 0.040 * u ** 2)
        q.data[i].co = (x + 0.004 * u, y - 0.020 * math.sin(4.2 * u) * u, z + 0.004 * u)
    return o


def mats():
    m = H.mats()
    sk = D.mat("j_skin", (0.330, 0.325, 0.290), 0.62, (0.225, 0.225, 0.205), 24, 0.45)
    cl = D.mat("j_cloth", (0.060, 0.066, 0.092), 0.95, (0.034, 0.038, 0.056), 11, 0.7, (0.0, 0.45, (0.050, 0.042, 0.034)))
    sl = D.mat("j_sleevem", (0.060, 0.066, 0.092), 0.95, (0.034, 0.038, 0.056), 11, 0.7)
    ey = m["eye"]
    b = ey.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.30, 0.30, 0.27, 1)
    b.inputs["Emission Color"].default_value = (0.80, 0.86, 0.74, 1)
    b.inputs["Emission Strength"].default_value = 0.35
    return dict(m, skin=sk, cloth=cl, sleeve=sl, felt=D.mat("j_felt", (0.020, 0.019, 0.021), 0.9, (0.034, 0.031, 0.032), 60, 0.5), rope=D.mat("j_rope", (0.34, 0.29, 0.21), 0.95, (0.20, 0.17, 0.12), 40, 0.8),
                shoe=D.mat("j_shoe", (0.018, 0.018, 0.021), 0.9, (0.030, 0.029, 0.031), 30, 0.4), sole=D.mat("j_sole", (0.33, 0.30, 0.25), 0.95, (0.17, 0.15, 0.12), 18, 0.4), trim=D.mat("j_trim", (0.115, 0.100, 0.085), 0.9))


def ring(r, z, n=48, sx=1.0, sy=1.0, cx=0.0, cy=0.0):
    return [(cx + math.cos(t) * r * sx, cy + math.sin(t) * r * sy, z) for t in [2 * math.pi * i / n for i in range(n)]]


def hat(parent, m):
    """A tall black felt hat with a turned-up brim, a little out of true."""
    o = D.loft("j_hat", [ring(r, z, 56, 1.0, 1.14, 0, 0.010 + 0.05 * max(0, z - 0.05)) for z, r in
                         ((0.020, 0.0885), (0.026, 0.098), (0.036, 0.1005), (0.062, 0.1000), (0.12, 0.0975), (0.19, 0.0950), (0.255, 0.0925), (0.285, 0.0880), (0.300, 0.0740), (0.306, 0.0400), (0.307, 0.004))], m["felt"], parent, cap=False)
    b = D.loft("j_brim", [ring(r, z, 56, 1.0, 1.14, 0, 0.010) for z, r in ((0.024, 0.099), (0.021, 0.114), (0.030, 0.124), (0.052, 0.126), (0.066, 0.1215), (0.064, 0.1185), (0.046, 0.1190), (0.034, 0.112), (0.034, 0.100))], m["felt"], parent, cap=False)
    return [o, b]


def gown(m, parent):
    """A stiff burial gown to the ankles, crossed at the front, a hemp rope round the middle."""
    H.robe("j_gown", m["cloth"], parent, [(0, 0.008, 0.185), (0, 0.004, 0.55), (0, 0.002, 1.00), (0, 0.006, 1.31), (0, 0.004, 1.475)], [(0.232, 0.190), (0.205, 0.165), (0.180, 0.132), (0.196, 0.118), (0.058, 0.060)], 5, rag=0.0, folds=0.045)
    P = [Vector((0.030, -0.074, 1.462)), Vector((-0.030, -0.100, 1.385)), Vector((-0.100, -0.121, 1.270)), Vector((-0.158, -0.093, 1.130))]
    D.tube("j_seam", P, 0.0070, m["trim"], parent)
    for q in (0.10, 0.52, 0.93):
        p = D.bez(P, 40)[int(q * 40)]
        for s in (-1, 1):
            D.tube("j_knot", [p, p + Vector((s * 0.020, -0.007, 0.006)), p + Vector((s * 0.036, -0.001 + 0.010 * abs(p.x) / 0.16 * (s < 0), 0.0))], 0.0042, m["trim"], parent)
    rr = [[(math.cos(a) * (0.193 + 0.009 * math.cos(b) + 0.004 * math.sin(a * 24 + b)) * 1.0, 0.003 + math.sin(a) * (0.146 + 0.009 * math.cos(b) + 0.004 * math.sin(a * 24 + b)), 0.985 + 0.010 * math.sin(b) + 0.006 * math.sin(a * 2)) for a in [2 * math.pi * i / 150 for i in range(150)]]
          for b in [2 * math.pi * j / 10 for j in range(11)]]
    D.loft("j_belt", rr, m["rope"], parent, cap=False)
    D.tube("j_ropeend", [Vector((0.050, -0.150, 0.985)), Vector((0.055, -0.170, 0.90)), Vector((0.050, -0.176, 0.76))], 0.0085, m["rope"], parent)
    D.tube("j_ropeend", [Vector((0.050, -0.150, 0.985)), Vector((0.075, -0.166, 0.92)), Vector((0.080, -0.172, 0.83))], 0.0085, m["rope"], parent)
    for s in (-1, 1):
        for nm, mt, z0, z1, g in (("j_shoe", "shoe", 0.018, 0.085, 1.0), ("j_sole", "sole", 0.0, 0.020, 1.05)):
            rows = []
            for k in range(8):
                u = k / 7
                z = z0 + (z1 - z0) * u
                sh = (1 - 0.55 * max(0, u - 0.25) ** 1.4) if nm == "j_shoe" else 1.0
                rows.append([(s * 0.078 + math.cos(t) * 0.043 * g * (0.62 + 0.38 * sh), -0.045 + 0.07 * (1 - sh) + math.sin(t) * 0.128 * g * sh, z) for t in [2 * math.pi * i / 36 for i in range(36)]])
            D.loft(nm, rows, m[mt], parent)
        D.tube("j_ankle", [Vector((s * 0.076, 0.020, 0.05)), Vector((s * 0.076, 0.022, 0.13)), Vector((s * 0.074, 0.022, 0.26))], 0.036, m["trim"], parent)


class Walker:
    """root (feet, facing -Y) > gown, arms; head pivot at the neck > skull, hat; paper pivot on the hat's rim."""

    def __init__(self, sc, m, torn=False, live=False):
        self.live = live
        self.root = H.empty("jw")
        self.body = [None]
        n0 = set(bpy.data.objects)
        gown(m, self.root)
        self.neck = H.empty("jw_neck", self.root, (0, 0.004, 1.470))
        h = H.empty("jw_head", self.neck, HEAD - Vector((0, 0.004, 1.470)))
        h.scale = (1.0, 1.0, 1.0)
        H.face(h, m)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.03)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.50 or (v.co.y < 0.02 and v.co.z < 0.45)], context="VERTS")
        for v in bm.verts:
            v.co = Vector((v.co.x * H.HR.x, v.co.y * H.HR.y, v.co.z * H.HR.z))
        D.obj("j_hair", bm, m["felt"], h)
        self.hatp = H.empty("jw_hat", h, (0, 0.004, 0.030))
        self.hatp.rotation_euler.x = -0.05
        hat(self.hatp, m)
        D.tube("j_neck", [Vector((0, 0.006, -0.070)), Vector((0, 0.008, 0.02)), Vector((0, 0.014, 0.075))], 0.040, m["skin"], self.neck)
        self.paper = H.empty("jw_paper", h, (0, -0.1405, 0.052))
        c = charm(torn)
        c.parent = self.paper
        self.keys = c.data.shape_keys.key_blocks
        self.parts = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.arms = [H.Arm(-1, m), H.Arm(1, m)]
        fam = lambda o: [o] + [x for q in o.children for x in fam(q)]    # noqa: E731
        for i, a in enumerate(self.arms):                      # long stiff sleeves instead of the hag's rags
            for o in [o for o in fam(a.u) if o.name.startswith("g_sleeve")]:
                bpy.data.objects.remove(o)
            rows = []
            for j in range(26):
                k = j / 25
                r = (0.050 + 0.030 * k) * (1 if j > 1 else (0.55, 0.9)[j])
                rows.append([(math.cos(t) * r * 0.86, math.sin(t) * r * (1 + 0.05 * math.sin(3 * t + k * 5)), 0.035 - 0.605 * k + 0.010 * math.sin(2 * t) * (j == 25)) for t in [2 * math.pi * q / 40 for q in range(40)]])
            s = D.loft("j_sleeve", rows, m["sleeve"], a.u, cap=False)
            s.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        self.shoulder = [Vector((s * 0.176, 0.004, 1.345)) for s in (-1, 1)]
        self.pose_arms(Matrix(), 0.0)

    def pose_arms(self, M, fwd):
        """fwd 0: hanging; 1: straight out in front. The arms never bend."""
        R = M.to_3x3()
        for i, a in enumerate(self.arms):
            s = (-1, 1)[i]
            f = fwd[i] if isinstance(fwd, (tuple, list)) else fwd
            t = math.radians(4 + 84 * f)
            d = Vector((s * (0.105 - 0.09 * f), -math.sin(t), -math.cos(t))).normalized()
            sh = M @ self.shoulder[i]
            a.reach(sh, sh + (R @ d) * (2 * H.A - 0.003), R @ Vector((s * 0.2, 0.3, -0.9 if f > 0.5 else 0.1)), palm=R @ (Vector((-s, 0, 0)).lerp(Vector((0, 0.2, -1)), f)))

    def all(self):
        fam = lambda o: [o] + [x for q in o.children for x in fam(q)]    # noqa: E731
        return [o for r in [self.root] + [e for a in self.arms for e in (a.u, a.f, a.h)] for o in fam(r) if o.type != "EMPTY"]

    def pose(self, M, turn=0.0, nod=0.0, arms=0.0, lift=0.0, wave=0.0, swing=0.0, yaw=0.0):
        self.root.matrix_world = M
        self.neck.rotation_euler = (nod, 0, turn)
        self.paper.rotation_euler = (swing, 0, yaw)
        self.keys["lift"].value, self.keys["wave"].value = lift, wave
        self.pose_arms(M, arms)


class Copy:
    """A linked copy of a posed walker: same meshes, its own place, head and paper."""

    def __init__(self, w, tint):
        bpy.context.view_layer.update()
        self.root, self.neck, self.paper = H.empty("jc"), None, None
        self.neck = H.empty("jc_neck", self.root, w.neck.location)
        h0 = w.neck.children[0] if w.neck.children[0].name.startswith("jw_head") else next(c for c in w.neck.children if c.name.startswith("jw_head"))
        head = H.empty("jc_head", self.neck, h0.location)
        self.paper = H.empty("jc_paper", head, w.paper.location)
        fam = lambda o: [o] + [x for q in o.children for x in fam(q)]    # noqa: E731
        inpaper, inneck = set(fam(w.paper)), set(fam(w.neck))
        self.parts = []
        for o in w.all():
            c = o.copy()
            c.animation_data_clear()
            bpy.context.scene.collection.objects.link(c)
            p, ref = (self.paper, w.paper) if o in inpaper else (self.neck, w.neck) if o in inneck else (self.root, w.root)
            c.parent = p
            c.matrix_parent_inverse = Matrix()
            c.matrix_basis = ref.matrix_world.inverted() @ o.matrix_world
            c.name = o.name.split(".")[0]
            self.parts.append(c)
        self.root.scale = (tint, tint, tint)
        self.s = tint

    def pose(self, M, turn=0.0, nod=0.0, swing=0.0, yaw=0.0):
        self.root.matrix_world = M @ Matrix.Scale(self.s, 4)
        self.neck.rotation_euler = (nod, 0, turn)
        self.paper.rotation_euler = (swing, 0, yaw)


# ---------------------------------------------------------------- the priest
class Priest:
    """An old man in a grey robe and a wide bamboo hat, a red lantern on a pole in one hand, a bronze bell in the other."""

    def __init__(self, sc, m):
        sk = D.mat("p_skin", (0.300, 0.185, 0.115), 0.6, (0.220, 0.130, 0.080), 26, 0.4)
        rb = D.mat("p_robe", (0.215, 0.195, 0.165), 0.95, (0.135, 0.120, 0.100), 10, 0.7, (0.0, 0.4, (0.070, 0.056, 0.042)))
        mm = dict(m, skin=sk, cloth=rb)
        r = self.root = H.empty("pr")
        H.robe("p_robeo", rb, r, [(0, 0.02, 0.20), (0, 0.02, 0.60), (0, 0.02, 0.98), (0, 0.0, 1.27), (0, -0.03, 1.425)], [(0.245, 0.215), (0.205, 0.175), (0.170, 0.130), (0.190, 0.115), (0.060, 0.060)], 9, rag=0.02, folds=0.07)
        D.loft("p_sash", [[(math.cos(a) * (0.180 + d), 0.02 + math.sin(a) * (0.141 + d), 0.955 + z) for a in [2 * math.pi * i / 90 for i in range(90)]] for z, d in ((-0.035, 0.0), (-0.030, 0.010), (0.0, 0.013), (0.030, 0.010), (0.036, 0.0))], D.mat("p_sashm", (0.30, 0.05, 0.03), 0.95, (0.19, 0.032, 0.02), 14, 0.5), r, cap=False)
        self.feet = []
        for s in (-1, 1):
            f = H.empty("pr_foot", r, (s * 0.085, 0, 0))
            D.tube("p_leg", [Vector((0, 0.03, 0.05)), Vector((0, 0.02, 0.22)), Vector((0, 0.02, 0.46))], 0.050, D.mat("p_legm", (0.115, 0.10, 0.085), 0.95, (0.07, 0.06, 0.05), 12, 0.5), f)
            D.loft("p_shoe", [[(math.cos(t) * 0.045 * g, -0.045 + math.sin(t) * 0.125 * g, z) for t in [2 * math.pi * i / 30 for i in range(30)]] for z, g in ((0.0, 0.97), (0.012, 1.02), (0.045, 0.94), (0.075, 0.70), (0.088, 0.40))], m["shoe"], f)
            self.feet.append(f)
        self.neck = H.empty("pr_neck", r, (0, -0.030, 1.415))
        h = H.empty("pr_head", self.neck, (0, -0.030, 0.128))
        H.face(h, mm)
        D.tube("p_neck", [Vector((0, 0.01, -0.06)), Vector((0, 0.0, 0.03)), Vector((0, -0.01, 0.075))], 0.042, sk, self.neck)
        wv = D.mat("p_straw", (0.37, 0.265, 0.115), 0.8, (0.22, 0.150, 0.062), 34, 0.8)
        n = 96
        rows = []
        for k in range(17):                                    # ribs and weave of the hat
            u = k / 16
            rows.append([(math.cos(a) * (0.012 + 0.318 * u), math.sin(a) * (0.012 + 0.318 * u), 0.235 - 0.185 * u ** 0.86 + 0.0022 * math.sin(k * 3.14) + 0.0030 * (i % 4 == 0)) for i, a in enumerate([2 * math.pi * i / n for i in range(n)])])
        o = D.loft("p_hat", rows, wv, h, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        o.rotation_euler.x = 0.10
        for z, q in ((0.050, 0.330), (0.128, 0.200)):
            D.tube("p_hatring", [Vector((math.cos(a) * q, math.sin(a) * q, z + 0.004 - 0.1 * math.sin(a) * q * -1)) for a in [2 * math.pi * i / 36 for i in range(37)]], 0.0040, wv, h)
        gb = D.mat("p_beard", (0.42, 0.40, 0.37), 0.9, (0.30, 0.285, 0.26), 40, 0.6)
        for k in range(11):
            q = (k - 5) / 5
            D.tube("p_beardo", [Vector((0.026 * q, -0.090 + 0.012 * q * q, -0.088 + 0.016 * q * q)), Vector((0.022 * q, -0.104 + 0.010 * q * q, -0.135)), Vector((0.010 * q + 0.004 * (k % 3), -0.100, -0.205 + 0.045 * abs(q)))], 0.0052 - 0.0016 * abs(q), gb, h)
        for s in (-1, 1):
            D.tube("p_beardo", [Vector((s * 0.006, -0.108, -0.040)), Vector((s * 0.026, -0.103, -0.050)), Vector((s * 0.034, -0.092, -0.088))], 0.0036, gb, h)
        sm = D.mat("p_sleevem", (0.215, 0.195, 0.165), 0.95, (0.135, 0.120, 0.100), 10, 0.7)
        self.arms = [H.Arm(-1, mm), H.Arm(1, mm)]
        fam = lambda o: [o] + [x for q in o.children for x in fam(q)]    # noqa: E731
        self.fists = []
        for a in self.arms:
            for o in [o for o in fam(a.u) + fam(a.h) if o.type != "EMPTY" and (o.name.startswith("g_sleeve") or o in fam(a.h))]:
                bpy.data.objects.remove(o)
            for par, r0, r1, z1 in ((a.u, 0.060, 0.066, -H.A - 0.030), (a.f, 0.066, 0.094, -H.A + 0.035)):
                rows = []
                for j in range(20):
                    k = j / 19
                    r = (r0 + (r1 - r0) * k) * ((0.5, 0.85)[j] if par is a.u and j < 2 else 1)
                    rows.append([(math.cos(t) * r, math.sin(t) * r * (1 + 0.05 * math.sin(3 * t + k * 5)), 0.035 + (z1 - 0.035) * k) for t in [2 * math.pi * q / 36 for q in range(36)]])
                D.loft("p_sleeve", rows, sm, par, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
            g = H.empty("p_fist")
            f = fist(g, (0.300, 0.185, 0.115))
            bm = bmesh.new()
            bm.from_mesh(f.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.115], context="VERTS")
            bm.to_mesh(f.data)
            bm.free()
            f.name = "p_fisto"
            self.fists.append(g)
        self.sh = [Vector((s * 0.165, -0.010, 1.300)) for s in (-1, 1)]
        br = D.mat("p_bronze", (0.36, 0.215, 0.075), 0.32, (0.15, 0.135, 0.075), 16, 0.3)
        br.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
        self.bell = H.empty("pr_bell")
        D.loft("p_bell", [ring(q, z, 40) for z, q in ((0.0, 0.004), (-0.004, 0.022), (-0.016, 0.033), (-0.050, 0.040), (-0.082, 0.050), (-0.092, 0.057), (-0.094, 0.053), (-0.080, 0.045), (-0.05, 0.036), (-0.018, 0.028))], br, self.bell, cap=False)
        D.tube("p_bellh", [Vector((0, 0, -0.004)), Vector((0, 0, 0.05)), Vector((0, 0, 0.115))], 0.0105, D.mat("p_bellw", (0.11, 0.055, 0.03), 0.5), self.bell)
        D.tube("p_clap", [Vector((0, 0, -0.02)), Vector((0.004, 0, -0.06)), Vector((0.010, 0, -0.088))], 0.0065, br, self.bell)
        self.pole = H.empty("pr_pole")
        D.tube("p_pole", [Vector((0, 0.55, -0.16)), Vector((0, 0, 0)), Vector((0, -0.62, 0.13))], 0.0115, D.mat("p_polem", (0.20, 0.145, 0.065), 0.6, (0.11, 0.075, 0.035), 12), self.pole)

    def all(self):
        fam = lambda o: [o] + [x for q in o.children for x in fam(q)]    # noqa: E731
        return [o for r in [self.root, self.bell, self.pole] + self.fists + [e for a in self.arms for e in (a.u, a.f, a.h)] for o in fam(r) if o.type != "EMPTY"]

    def pose(self, M, step=0.0, ring_=0.0, turn=0.0, nod=0.0):
        """step: metres walked; ring_: swing of the bell. Returns where the lantern hangs."""
        self.root.matrix_world = M
        self.neck.rotation_euler = (0.10 + nod, 0, turn)
        ph = step / 0.42 * math.pi
        for f, q in zip(self.feet, (0, math.pi)):
            f.location.y, f.location.z = -0.115 * math.sin(ph + q), 0.045 * max(0, math.cos(ph + q))
        R = M.to_3x3()
        hl = M @ Vector((-0.235, -0.330, 1.120))               # left hand on the pole, right hand up with the bell
        hr = M @ Vector((0.270, -0.340, 1.200 + 0.012 * ring_))
        for a, q, sh, g, X_, hint in ((self.arms[0], hl, self.sh[0], self.fists[0], Vector((0, -1, 0.2)), Vector((-0.5, 0.2, -0.8))), (self.arms[1], hr, self.sh[1], self.fists[1], Vector((0, -0.25, 1)), Vector((0.6, 0.2, -0.7)))):
            sw = M @ sh
            wr = q + (sw + R @ Vector((0, 0.05, -0.26)) - q).normalized() * 0.105    # the wrist sits behind the grip
            a.reach(sw, wr, R @ hint)
            ax = (R @ X_).normalized()                          # the fist closes round this axis, its wrist towards the arm
            z = (q - wr) - ax * (q - wr).dot(ax)
            z.normalize()
            y = z.cross(ax)
            g.matrix_world = Matrix.Translation(q) @ Matrix((ax, y, z)).transposed().to_4x4()
        self.pole.matrix_world = Matrix.Translation(hl) @ R.to_4x4()
        self.bell.matrix_world = Matrix.Translation(hr) @ R.to_4x4() @ Matrix.Rotation(-0.25 + 0.5 * ring_, 4, "X") @ Matrix.Translation((0, 0, -0.062))
        return self.pole.matrix_world @ Vector((0, -0.612, 0.118))


# ---------------------------------------------------------------- the inn
def lattice(cx, cy, cz, w, h, wd, paper, axis="x", n=5, k=7):
    """A paper window: wooden lattice in front of glowing paper. axis: the wall runs along x or y."""
    def b(u, z, su, sz, d, t=0.03):
        c, s = ((cx + u, cy + d, cz + z), (su, t, sz)) if axis == "x" else ((cx + d, cy + u, cz + z), (t, su, sz))
        V.box("i_lat", c, s, wd, 0.003)
    c, s = ((cx, cy, cz), (w, 0.006, h)) if axis == "x" else ((cx, cy, cz), (0.006, w, h))
    V.box("i_winpaper", c, s, paper, 0.0)
    d = -0.022 if axis == "x" else 0.022
    for i in range(1, n):
        b(-w / 2 + w * i / n, 0, 0.016, h, d, 0.018)
    for i in range(1, k):
        b(0, -h / 2 + h * i / k, w, 0.016, d, 0.018)
    for q in (-1, 1):
        b(q * w / 2, 0, 0.06, h + 0.06, d, 0.06), b(0, q * h / 2, w + 0.06, 0.06, d, 0.06)


def rooms(X, X2, rng, sc):
    """Your room at X (4 x 4.8 m: bed against the near wall, candle on its right, door far right, a dark corner far left) and the
    room next door at X2, where the dead stand in a row."""
    wd = D.mat("i_beam", (0.105, 0.062, 0.036), 0.6, (0.055, 0.033, 0.021), 5, 0.6)
    pl = D.mat("i_plaster", (0.330, 0.275, 0.205), 0.95, (0.205, 0.165, 0.120), 1.7, 0.5)
    fl = D.mat("i_floorm", (0.135, 0.083, 0.050), 0.45, (0.075, 0.046, 0.030), 4, 0.5)
    sh = D.mat("i_shell", (0.02, 0.018, 0.016), 1.0)
    pp, self_pp = V.emit("i_paperm", (0.42, 0.30, 0.22), 0.10)
    x0, x1, y0, y1, HH = -2.0, 2.0, -2.3, 2.5, 2.55
    dx, dw, dh = 0.90, 0.46, 2.20
    for A, near in ((X, y0), (X2, -2.9)):
        for k in range(23):
            V.box("i_floorb", (A + x0 + 0.087 + 0.174 * k, (near + y1) / 2, -0.03 + rng.uniform(-0.0015, 0.0015)), (0.170, y1 - near, 0.06), fl, 0.003)
        for s, x in ((-1, x0), (1, x1)):                       # side walls: plaster between posts, boards below
            V.box("i_side", (A + x + s * 0.04, (near + y1) / 2, HH / 2), (0.06, y1 - near, HH), pl, 0.0)
            for q in range(4):
                V.box("i_post", (A + x - s * 0.01, near + 0.08 + (y1 - near - 0.16) * q / 3, HH / 2), (0.13, 0.13, HH), wd, 0.008)
            V.box("i_rail", (A + x - s * 0.005, (near + y1) / 2, 0.92), (0.07, y1 - near, 0.09), wd, 0.006)
            for q in range(28):
                V.box("i_wains", (A + x + s * 0.004, near + 0.09 + 0.17 * q, 0.45), (0.022, 0.165, 0.86), wd, 0.004) if near + 0.09 + 0.17 * q < y1 else None
        V.box("i_near", (A, near - 0.04, HH / 2), (4.2, 0.06, HH), pl, 0.0)
        for q in range(7):
            V.box("i_joist", (A, near + 0.35 + 0.72 * q, HH - 0.06), (4.1, 0.10, 0.14), wd, 0.008)
        V.box("i_ceil", (A, (near + y1) / 2, HH + 0.03), (4.2, y1 - near, 0.05), fl, 0.0)
        for c, s in (((A + x0 - 0.13, 0, HH / 2), (0.06, 6.4, HH + 0.5)), ((A + x1 + 0.13, 0, HH / 2), (0.06, 6.4, HH + 0.5)), ((A, near - 0.12, HH / 2), (4.5, 0.06, HH + 0.5)), ((A, 0, HH + 0.12), (4.5, 6.4, 0.06)), ((A, 0, -0.10), (4.5, 6.4, 0.06))):
            V.box("i_shell", c, s, sh, 0.0)
    # your far wall, with the door
    for a, b, za, zb in ((x0, dx - dw, 0, HH), (dx + dw, x1, 0, HH), (dx - dw, dx + dw, dh, HH)):
        V.box("i_far", (X + (a + b) / 2, y1 + 0.04, (za + zb) / 2), (b - a, 0.07, zb - za), pl, 0.0)
    for x in (x0 + 0.06, -0.55, dx - dw - 0.06, dx + dw + 0.06, x1 - 0.06):
        V.box("i_post", (X + x, y1 - 0.005, HH / 2), (0.12, 0.12, HH), wd, 0.008)
    V.box("i_lintel", (X + dx, y1 - 0.005, dh + 0.06), (2 * dw + 0.12, 0.12, 0.12), wd, 0.008)
    for a, b in ((x0 + 0.12, -0.61), (-0.49, dx - dw - 0.12)):
        V.box("i_rail", (X + (a + b) / 2, y1 - 0.005, 0.92), (b - a, 0.07, 0.09), wd, 0.006)
        n = int((b - a) / 0.17)
        for q in range(n):
            V.box("i_wains", (X + a + (b - a) * (q + 0.5) / n, y1 + 0.004, 0.45), ((b - a) / n - 0.005, 0.022, 0.86), wd, 0.004)
    door = H.empty("i_doorp", None, (X + dx + dw, y1 + 0.045, 0))
    for k in range(5):
        o = V.box("i_door", (-0.091 - 0.1825 * k, 0, dh / 2), (0.178, 0.045, dh - 0.02), wd, 0.005)
        o.parent = door
    for zz in (0.55, 1.55):
        o = V.box("i_doorb", (-dw, -0.034, zz), (2 * dw - 0.06, 0.026, 0.11), wd, 0.005)
        o.parent = door
    for s in (-1, 1):                                          # slots for the board, either side of the door
        for q in (-1, 1):
            V.box("i_slot", (X + dx + s * (dw + 0.075), y1 - 0.115 + q * 0.038, 0.27), (0.060, 0.022, 0.54), wd, 0.004)
        V.box("i_slot", (X + dx + s * (dw + 0.113), y1 - 0.115, 0.27), (0.022, 0.098, 0.54), wd, 0.004)
    bw_ = D.mat("i_boardm", (0.205, 0.135, 0.078), 0.75, (0.100, 0.064, 0.038), 3.4, 0.8)
    board = H.empty("i_boardp", None, (X + dx, y1 - 0.115, 0))
    o = V.box("i_board", (0, 0, 0.215), (2 * dw + 0.19, 0.042, 0.43), bw_, 0.008)
    o.parent = board
    # the corridor outside
    V.box("i_corr", (X + dx, y1 + 1.6, HH / 2), (4.4, 0.06, HH), pl, 0.0), V.box("i_corrf", (X + dx, y1 + 0.85, -0.03), (4.4, 1.5, 0.06), fl, 0.0), V.box("i_shell", (X + dx, y1 + 0.85, HH + 0.05), (4.4, 1.7, 0.06), sh, 0.0)
    for s in (-1, 1):
        V.box("i_shell", (X + dx + s * 2.2, y1 + 0.85, HH / 2), (0.06, 1.7, HH + 0.2), sh, 0.0)
    lattice(X + x0 + 0.030, -0.55, 1.62, 1.05, 0.95, wd, pp, "y")
    # next door: the wall they stand against
    V.box("i_far", (X2, y1 + 0.04, HH / 2), (4.2, 0.07, HH), pl, 0.0), V.box("i_shell", (X2, y1 + 0.12, HH / 2), (4.5, 0.06, HH + 0.5), sh, 0.0)
    for q in range(5):
        V.box("i_post", (X2 + x0 + 0.06 + 0.97 * q, y1 - 0.005, HH / 2), (0.12, 0.12, HH), wd, 0.008)
    V.box("i_rail", (X2, y1 - 0.005, 0.92), (4.0, 0.07, 0.09), wd, 0.006)
    # the bed: a low platform with a carved head rail, a wadded quilt
    bx, top = 0.70, 0.46
    B0, B1 = y0 + 0.08, y0 + 2.08
    V.box("i_bedtop", (X, (B0 + B1) / 2, top - 0.05), (2 * bx, B1 - B0, 0.07), wd, 0.01), V.box("i_bedapron", (X, B1 - 0.03, top - 0.17), (2 * bx - 0.06, 0.04, 0.16), wd, 0.006)
    for s in (-1, 1):
        V.box("i_bedapron", (X + s * (bx - 0.03), (B0 + B1) / 2, top - 0.17), (0.04, B1 - B0 - 0.06, 0.16), wd, 0.006)
        for y in (B0 + 0.05, B1 - 0.05):
            V.box("i_bedleg", (X + s * (bx - 0.05), y, (top - 0.08) / 2), (0.09, 0.09, top - 0.08), wd, 0.01)
    V.box("i_matt", (X, (B0 + B1) / 2, top + 0.035), (2 * bx - 0.05, B1 - B0 - 0.05, 0.10), D.mat("i_mattm", (0.40, 0.35, 0.27), 0.95, (0.28, 0.24, 0.18), 20, 0.3), 0.03)
    mt = top + 0.085
    qa = D.mat("i_quiltm", (0.048, 0.072, 0.150), 0.97, (0.030, 0.045, 0.098), 26, 0.6)
    qb = D.mat("i_quiltw", (0.44, 0.42, 0.37), 0.97, (0.33, 0.31, 0.27), 26, 0.5)

    def quilt(u, v):
        q, yy = (u - 0.5) * 2, B1 + 0.05 - 1.62 * (1 - v)
        side = np.clip((np.abs(q) - 0.76) / 0.24, 0, 1)
        end = np.clip((v - 0.955) / 0.045, 0, 1)
        xx = np.sign(q) * np.minimum(np.abs(q) / 0.76, 1) * (bx + 0.020) + np.sign(q) * 0.018 * np.sin(side * 2.4)
        a = np.abs(xx) / bx
        leg = 0.115 * np.exp(-(np.maximum(0, np.abs(a - 0.20) - 0.06) / 0.18) ** 2) * (1 - 0.30 * v) + 0.075 * np.exp(-((a - 0.24) / 0.15) ** 2) * np.exp(-((v - 0.84) / 0.07) ** 2)
        wr = 0.009 * np.sin(yy * 19 + 5 * q) * np.cos(yy * 6) + 0.012 * nz(xx, yy, 4)
        z = mt + 0.040 - 0.26 * side ** 1.1 - 0.030 * np.clip((np.abs(q) - 0.60) / 0.16, 0, 1) ** 2 * (side <= 0) - 0.16 * end ** 1.4
        return X + xx, yy, z + (leg + wr) * (side <= 0.02) * (1 - end) + 0.006 * (np.abs(np.sin(q * 11)) * np.abs(np.sin(yy * 14))) ** 0.4
    qn, qm_ = 299, 339
    o = V.grid("i_quilt", qn, qm_, quilt, qa)
    o.data.materials.append(qb)
    for p in o.data.polygons:                                  # small white resist-dyed flowers on indigo, a white band at the top
        i, j = p.index % (qn - 1), p.index // (qn - 1)
        c_, d_ = i // 30, j // 30
        cx_, cy_ = i % 30 - 14.5, j % 30 - 14.5
        r, t = math.hypot(cx_, cy_), math.atan2(cy_, cx_) + 0.6 * (c_ + d_)
        pet = 3.6 + 6.8 * abs(math.cos(2.5 * t)) ** 0.8
        p.material_index = 1 if j < 16 or r < 2.2 or 3.6 < r < pet or (abs(cx_) > 13.4 and abs(cy_) > 13.4) else 0
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.016
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(X, B0 + 0.20, mt + 0.055))
    q = bpy.context.object
    q.name, q.scale = "i_pillow", (0.30, 0.13, 0.075)
    q.data.materials.append(D.mat("i_pillowm", (0.42, 0.38, 0.31), 0.95, (0.32, 0.28, 0.22), 30, 0.3))
    # the candle on its stool
    nx, ny = X + 1.12, -1.12
    V.box("i_stool", (nx, ny, 0.60), (0.40, 0.36, 0.045), wd, 0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.box("i_stooll", (nx + sx * 0.155, ny + sy * 0.135, 0.29), (0.042, 0.042, 0.58), wd, 0.005)
        V.box("i_stoolr", (nx + sx * 0.155, ny, 0.20), (0.030, 0.26, 0.030), wd, 0.004)
    ir = D.mat("i_iron", (0.050, 0.046, 0.044), 0.5, (0.085, 0.060, 0.045), 14, 0.5)
    rg = lambda pr: [ring(r, z, 36, 1, 1, nx, ny) for z, r in pr]    # noqa: E731
    D.loft("i_candlest", rg([(0.6225, 0.062), (0.632, 0.066), (0.640, 0.060), (0.643, 0.020), (0.700, 0.013), (0.720, 0.016), (0.728, 0.040), (0.736, 0.042), (0.733, 0.030), (0.731, 0.004)]), ir, None)
    wax = D.mat("i_wax", (0.50, 0.050, 0.030), 0.45, (0.42, 0.040, 0.026), 8, 0.1)
    wax.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
    D.loft("i_candle", rg([(0.734, 0.0175), (0.80, 0.0170), (0.862, 0.0165), (0.868, 0.0140), (0.864, 0.004)]), wax, None)
    for a, l_ in ((0.4, 0.05), (2.2, 0.085), (4.1, 0.035)):
        D.tube("i_drip", [Vector((nx + math.cos(a) * 0.0165, ny + math.sin(a) * 0.0165, 0.864)), Vector((nx + math.cos(a) * 0.0185, ny + math.sin(a) * 0.0185, 0.864 - l_ / 2)), Vector((nx + math.cos(a) * 0.0180, ny + math.sin(a) * 0.0180, 0.864 - l_))], 0.0038, wax, None)
    D.tube("i_wick", [Vector((nx, ny, 0.862)), Vector((nx + 0.001, ny, 0.870)), Vector((nx + 0.003, ny, 0.877))], 0.0013, sh, None)
    fm, fb = V.emit("i_flame", (1.0, 0.55, 0.18), 24)
    prof = [(0.0, 0.0012), (0.006, 0.0062), (0.013, 0.0080), (0.022, 0.0068), (0.032, 0.0040), (0.042, 0.0016), (0.048, 0.0003)]
    fo = H.empty("i_flamep", None, (nx + 0.002, ny, 0.872))
    fl_ = D.loft("i_flameo", [ring(r, z, 24) for z, r in prof], fm, fo)
    fl_.visible_shadow = False

    def lamp(name, kind, loc, col, **kw):
        li = bpy.data.lights.new(name, kind)
        li.color, li.energy = col, 0
        for k, v in kw.items():
            setattr(li, k, v)
        o = bpy.data.objects.new(name, li)
        o.location = loc
        o.visible_camera = False
        sc.collection.objects.link(o)
        return li, o
    ca, cao = lamp("candle", "POINT", (nx, ny, 0.935), (1.0, 0.58, 0.26), shadow_soft_size=0.022)
    wi, wio = lamp("winlight", "AREA", (X + x0 + 0.14, -0.55, 1.62), (0.95, 0.66, 0.50), size=0.95)
    wio.rotation_euler = Vector((1, 0.10, -0.25)).to_track_quat("-Z", "Y").to_euler()
    co, coo = lamp("corrlight", "AREA", (X + dx + 0.4, y1 + 1.35, 1.5), (1.0, 0.16, 0.05), size=0.5)
    coo.rotation_euler = Vector((-0.2, -1, -0.15)).to_track_quat("-Z", "Y").to_euler()
    fi, fio = lamp("roomfill", "AREA", (X, -0.2, HH - 0.16), (0.9, 0.7, 0.6), size=2.4)
    f2, f2o = lamp("nextfill", "AREA", (X2, -1.2, HH - 0.16), (0.9, 0.5, 0.4), size=2.4)
    return dict(door=door, board=board, candle=ca, flame=fo, flamem=fb, win=wi, corr=co, fill=fi, fillo=fio, fill2=f2, paper=self_pp, doorx=X + dx, wally=y1, bed=(B0, B1, bx, mt), at=(nx, ny))

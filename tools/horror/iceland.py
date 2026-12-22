"""A crossroads in the snow in old Iceland on New Year's Eve: a sky with a false light on one side and a real morning on the other, a little
church, the hidden people with their lanterns and gifts, your father (or not), your own breath in the cold, and the farmhouse door."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import arctic as A
import detail as D
import hag as H
import hollow as HO
import village as V
import wheat as W
import wolf as WF

FAR = Matrix.Translation((0, -400, 0))
CH = (20.0, 40.0)                          # the church
RD = 1.7                                   # the crossing road runs along y = RD
XH = 300.0                                 # the farmhouse stands far away from the rest
bz = lambda v: float(np.atleast_1d(v)[0])    # noqa: E731


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- the sky
def sky(sc):
    """Night, a gold glow low on the left (their lanterns), a rose morning behind the church. Returns the three strengths."""
    nt = sc.world.node_tree
    nt.nodes.clear()
    N, ln = (lambda k: nt.nodes.new(k)), nt.links.new
    tc, sx, rp, bg, out = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeOutputWorld")
    ln(tc.outputs["Generated"], sx.inputs[0]), ln(sx.outputs["Z"], rp.inputs[0]), ln(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.062, 0.080, 0.170, 1)
    e[1].position, e[1].color = 1.0, (0.007, 0.010, 0.034, 1)
    rp.color_ramp.elements.new(0.24).color = (0.026, 0.036, 0.098, 1)
    last, val = bg, [bg.inputs["Strength"]]
    for d, stops, width, tall in (((-0.86, 0.51, 0.0), ((0.0, (1.0, 0.50, 0.12)), (1.0, (1.0, 0.70, 0.30))), 0.30, 0.42), ((CH[0], CH[1], 0.0), ((0.0, (0.55, 0.25, 0.50)), (0.55, (1.0, 0.42, 0.34)), (1.0, (1.0, 0.70, 0.40))), -0.35, 0.62)):
        dv = Vector(d).normalized()
        dt, m1, m2, mu, cr, b2, ad = N("ShaderNodeVectorMath"), N("ShaderNodeMapRange"), N("ShaderNodeMapRange"), N("ShaderNodeMath"), N("ShaderNodeValToRGB"), N("ShaderNodeBackground"), N("ShaderNodeAddShader")
        dt.operation, dt.inputs[1].default_value, mu.operation = "DOT_PRODUCT", dv, "MULTIPLY"
        pw = N("ShaderNodeMath")
        pw.operation, pw.inputs[1].default_value = "POWER", 2.5
        m1.interpolation_type = m2.interpolation_type = "SMOOTHSTEP"
        m1.inputs["From Min"].default_value, m1.inputs["From Max"].default_value = width, 1.0
        m2.inputs["From Min"].default_value, m2.inputs["From Max"].default_value, m2.inputs["To Min"].default_value, m2.inputs["To Max"].default_value = -0.02, tall, 1.0, 0.0
        ln(tc.outputs["Generated"], dt.inputs[0]), ln(dt.outputs["Value"], m1.inputs["Value"]), ln(sx.outputs["Z"], m2.inputs["Value"])
        ln(m1.outputs["Result"], mu.inputs[0]), ln(m2.outputs["Result"], pw.inputs[0]), ln(pw.outputs[0], mu.inputs[1])
        el = cr.color_ramp.elements
        el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
        el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, c in stops[1:-1]:
            cr.color_ramp.elements.new(p).color = (*c, 1)
        st = N("ShaderNodeMath")
        st.operation, st.inputs[1].default_value = "MULTIPLY", 0.0
        ln(mu.outputs[0], cr.inputs[0]), ln(cr.outputs[0], b2.inputs["Color"]), ln(mu.outputs[0], st.inputs[0]), ln(st.outputs[0], b2.inputs["Strength"])
        ln(last.outputs[0], ad.inputs[0]), ln(b2.outputs[0], ad.inputs[1])
        last = ad
        val.append(st.inputs[1])
    ln(last.outputs[0], out.inputs["Surface"])
    return val


# ---------------------------------------------------------------- the land
def ridge(x, y):
    """The hill on the left that the light comes over."""
    k = np.clip((-x - 13) / 17, 0, 1)
    return 6.4 * k * k * (3 - 2 * k) * np.exp(-((y - 34) / 26) ** 2)


def height(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    z = 0.17 * V.nz(x, y, 0.12) + 0.05 * V.nz(x, y, 0.7, 3) + 0.10
    r = np.minimum(np.abs(x - rx(y)), np.abs(y - RD - 0.4 * np.sin(x * 0.11)))
    k = np.clip((r - 1.0) / 0.9, 0, 1)
    k = k * k * (3 - 2 * k)
    return z * k + ridge(x, y) - 0.032 * packed(x, y)[1]


def rx(y):
    """How the road ahead wanders."""
    return 0.9 * np.sin(np.maximum(0, y - 4) * 0.075)


def packed(x, y):
    """How trodden the snow is, 0..1, and how deep the ruts are."""
    q1 = np.abs(x - rx(y) + 0.10 * V.nz(y, y * 0 + 3, 0.6))
    q2 = np.abs(y - RD - 0.4 * np.sin(x * 0.11) + 0.10 * V.nz(x, x * 0 + 7, 0.6))
    k = lambda q: np.clip((1.12 - q) / 0.26, 0, 1)    # noqa: E731
    rut = lambda q: np.exp(-((q - 0.52) / 0.12) ** 2)    # noqa: E731
    return np.maximum(k(q1), k(q2)), np.maximum(rut(q1) * k(q1), rut(q2) * k(q2))


def land(rng, sc):
    sn = D.mat("i_snow", (0.62, 0.66, 0.75), 0.72, (0.52, 0.56, 0.66), 2.4, 0.5)
    sn.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.35
    rd = sn.copy()                                             # the same snow, darker where feet and sledges have packed it
    rd.name = "i_road"
    nt = rd.node_tree
    bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src, mx, at = bs.links[0].from_socket, nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeVertexColor")
    mx.data_type, at.layer_name = "RGBA", "pack"
    mx.inputs["B"].default_value = (0.285, 0.30, 0.375, 1)
    nt.links.new(at.outputs["Color"], mx.inputs["Factor"]), nt.links.new(src, mx.inputs["A"]), nt.links.new(mx.outputs["Result"], bs)

    def axis(c, lo, hi, fine, half):                           # close together near the roads, wider further out
        a = [c]
        while a[-1] < hi:
            a.append(a[-1] + fine * (1 + 0.16 * max(0, (a[-1] - c - half) / 0.5)))
        b = [c]
        while b[-1] > lo:
            b.append(b[-1] - fine * (1 + 0.16 * max(0, (c - b[-1] - half) / 0.5)))
        return np.array(b[:0:-1] + a)
    X, Y = axis(0.0, -52, 52, 0.045, 2.6), axis(RD, -22, 70, 0.045, 2.4)
    xx, yy = np.meshgrid(X, Y)
    pk, ru = packed(xx.ravel(), yy.ravel())
    zz = height(xx.ravel(), yy.ravel()) + 0.016 * pk * V.nz(xx.ravel(), yy.ravel(), 3.2, 2)
    g = V.grid("i_snowg", len(X), len(Y), lambda u, v: (xx.ravel(), yy.ravel(), zz), rd)
    c = np.clip(pk * 0.62 + ru * 0.42, 0, 1) * (0.88 + 0.12 * V.nz(xx.ravel(), yy.ravel(), 2.1, 5))
    col = g.data.color_attributes.new("pack", "FLOAT_COLOR", "POINT")
    col.data.foreach_set("color", np.stack([c, c, c, np.ones_like(c)], 1).ravel())
    fr = lambda u, v: (-420 + 840 * u, -420 + 840 * v, -0.7 + 0.5 * V.nz(-420 + 840 * u, -420 + 840 * v, 0.02) - 7.0 * ((np.abs(-420 + 840 * u) < 50) & (-420 + 840 * v > -20) & (-420 + 840 * v < 68)))    # noqa: E731
    V.grid("i_snowfar", 121, 121, fr, sn)
    # mountains: snow, with dark rock where it is too steep to lie
    mt = D.mat("i_mount", (0.42, 0.47, 0.60), 0.95, (0.055, 0.060, 0.085), 0.030, 0.0)
    for k, (r0, hh, w0, ph) in enumerate(((250, 62, 90, 0.4), (185, 27, 60, 3.3))):
        def f(u, v, r0=r0, hh=hh, w0=w0, ph=ph, k=k):
            a = math.radians(-125) + math.radians(250) * u
            r = r0 + w0 * (v - 0.5)
            x, y = r * np.sin(a), r * np.cos(a)
            c = 1 - np.abs(2 * v - 1) ** 1.3
            n = 0.52 + 0.36 * np.sin(a * 5 + ph) * np.sin(a * 2.3 + ph) + 0.9 * V.nz(x, y, 0.016, k) + 0.42 * V.nz(x, y, 0.05, k + 3) * c
            return x, y, -1.5 + hh * np.clip(n, 0.05, None) * c + 2.2 * V.nz(x, y, 0.16, k + 6) * c
        V.grid("i_mountg", 420, 36, f, mt)
    # cairns by the road
    wd = D.mat("i_wood", (0.150, 0.120, 0.095), 0.9, (0.080, 0.064, 0.052), 7, 0.7)
    st = [D.mat(f"i_st{k}", c, 0.95, tuple(q * 0.5 for q in c), 6, 0.9) for k, c in enumerate(((0.075, 0.072, 0.075), (0.055, 0.054, 0.060)))]
    rocks = [D.rock_mesh(random.Random(790 + k), st[k % 2], 0.8) for k in range(6)]
    for x, y in ((-3.10, RD + 1.7), (-8.5, 19.0), (6.5, 24.0)):
        z = bz(height(x, y))
        for j in range(26):
            u = j / 26
            a, r = rng.uniform(0, 6.283), 0.34 * (1 - u) * math.sqrt(rng.random())
            D.put(rng.choice(rocks), x + r * math.cos(a), y + r * math.sin(a), z + 0.05 + 0.72 * u, rng.uniform(0.10, 0.17) * (1 - 0.35 * u), a, rng.uniform(-0.2, 0.2)).name = "i_cairn"
    return sn, wd, rocks


def church(sn, rng):
    x, y = CH
    z = bz(height(x, y)) - 0.05
    wd = D.mat("ch_wood", (0.30, 0.29, 0.30), 0.85, (0.21, 0.20, 0.215), 2.0, 0.4)
    rf = D.mat("ch_roof", (0.165, 0.040, 0.034), 0.85, (0.105, 0.028, 0.026), 3.0, 0.5)
    dk = D.mat("ch_dark", (0.012, 0.012, 0.016), 0.4)
    for k in range(9):
        V.box("ch_wall", (x, y + 3.6, z + 0.16 + 0.32 * k), (4.4, 7.4, 0.31), wd, 0.02)
    bm = bmesh.new()
    v = [bm.verts.new((x + a, y + b, z + c)) for a, b, c in ((-2.55, -0.35, 2.75), (2.55, -0.35, 2.75), (0, -0.35, 5.5), (-2.55, 7.6, 2.75), (2.55, 7.6, 2.75), (0, 7.6, 5.5))]
    for q in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)):
        bm.faces.new([v[i] for i in q])
    D.obj("ch_roof", bm, rf, shade=False)
    for s in (-1, 1):                                          # snow on the roof
        V.grid("ch_snow", 20, 30, lambda u, vv, s=s: (x + s * (0.02 + 2.50 * u), y - 0.38 + 8.0 * vv, z + 5.56 - 2.72 * u + 0.10 * np.clip(np.minimum(u, 1 - u) * 9, 0, 1)), sn)
    V.box("ch_tower", (x, y + 0.75, z + 5.5), (1.25, 1.25, 2.3), wd, 0.02)
    bm = bmesh.new()
    v = [bm.verts.new((x + a, y + 0.75 + b, z + c)) for a, b, c in ((-0.80, -0.80, 6.6), (0.80, -0.80, 6.6), (0.80, 0.80, 6.6), (-0.80, 0.80, 6.6), (0, 0, 9.0))]
    for q in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 3, 2, 1)):
        bm.faces.new([v[i] for i in q])
    D.obj("ch_spire", bm, rf, shade=False)
    V.box("ch_cross", (x, y + 0.75, z + 9.45), (0.10, 0.10, 1.15), dk, 0.01)
    V.box("ch_cross", (x, y + 0.75, z + 9.62), (0.58, 0.10, 0.10), dk, 0.01)
    V.box("ch_door", (x, y - 0.13, z + 1.05), (0.95, 0.06, 2.1), rf, 0.01)
    for s in (-1, 1):
        for b in (1.6, 3.9, 6.1):
            V.box("ch_win", (x + s * 2.21, y + b, z + 1.75), (0.05, 0.62, 0.95), dk, 0.01)
    V.box("ch_win", (x, y + 0.10, z + 5.6), (0.42, 0.06, 0.62), dk, 0.01)
    for k in range(13):                                        # a low yard with wooden crosses
        a = rng.uniform(0, 6.283)
        gx, gy = x - 4.6 - rng.uniform(0, 4.5), y + rng.uniform(-3, 7)
        gz = bz(height(gx, gy))
        t = rng.uniform(-0.14, 0.14)
        V.box("ch_grave", (gx, gy, gz + 0.45), (0.07, 0.06, 1.0), dk, 0.008, (0, t, 0.1))
        V.box("ch_grave", (gx + 0.72 * t * 0.3, gy, gz + 0.68), (0.46, 0.06, 0.07), dk, 0.008, (0, t, 0.1))


# ---------------------------------------------------------------- lanterns, gifts
def lantern(parent, m, s=1.0):
    """Hangs from its ring at the origin. A tin frame with horn panes, a candle inside."""
    e = H.empty("ln_root", parent)
    e.scale = (s,) * 3
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.box("ln_post", (sx * 0.052, sy * 0.052, -0.200), (0.010, 0.010, 0.170), m["tin"], 0.002).parent = e
    for z, w, h in ((-0.288, 0.126, 0.016), (-0.112, 0.126, 0.012)):
        V.box("ln_plate", (0, 0, z), (w, w, h), m["tin"], 0.003).parent = e
    D.loft("ln_cap", [[(math.cos(a) * r, math.sin(a) * r, z) for a in [2 * math.pi * i / 24 for i in range(24)]] for z, r in ((-0.108, 0.060), (-0.080, 0.030), (-0.066, 0.028), (-0.060, 0.012))], m["tin"], e)
    D.tube("ln_ring", [Vector((-0.030, 0, -0.064)), Vector((-0.026, 0, -0.020)), Vector((0, 0, 0.0)), Vector((0.026, 0, -0.020)), Vector((0.030, 0, -0.064))], 0.0030, m["tin"], e)
    o = V.box("ln_pane", (0, 0, -0.200), (0.092, 0.092, 0.158), m["pane"], 0.0)
    o.parent, o.visible_shadow = e, False
    return e


def cup(m, parent, coins=True):
    e = H.empty("cup", parent)
    ring = lambda p, n=48: [[(math.cos(t) * r, math.sin(t) * r, z) for t in [2 * math.pi * i / n for i in range(n)]] for z, r in p]    # noqa: E731
    D.loft("cup_b", ring([(0, 0.046), (0.006, 0.048), (0.014, 0.022), (0.030, 0.011), (0.052, 0.016), (0.060, 0.011), (0.078, 0.022), (0.100, 0.046), (0.150, 0.056), (0.168, 0.058), (0.169, 0.054), (0.150, 0.051), (0.120, 0.044), (0.110, 0.002)]), m["gold"], e)
    for k in range(8):
        a = 2 * math.pi * k / 8
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.0062, location=(math.cos(a) * 0.0545, math.sin(a) * 0.0545, 0.132))
        o = bpy.context.object
        o.name, o.parent = "cup_gem", e
        o.data.materials.append(m["gem"])
    if coins:
        r = random.Random(3)
        for k in range(26):
            a, q = r.uniform(0, 6.283), 0.036 * math.sqrt(r.random())
            coin(m, e, (q * math.cos(a), q * math.sin(a), 0.150 + 0.020 * r.random() * (1 - q / 0.05)), (r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 0))
    return e


_COIN = []


def coin(m, parent, at, rot):
    if not _COIN or _COIN[0].name not in bpy.data.meshes:
        _COIN.clear()
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=26, radius1=0.0135, radius2=0.0135, depth=0.0024)
        me = bpy.data.meshes.new("coin")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m["gold"])
        _COIN.append(me)
    o = bpy.data.objects.new("coin", _COIN[0])
    o.location, o.rotation_euler, o.parent = at, rot, parent
    bpy.context.scene.collection.objects.link(o)
    return o


def horse(m, parent):
    """The toy: one piece of birch cut by hand, a red saddle, one ear gone. 13 cm long, nose toward +X, feet at z = 0."""
    e = H.empty("toy", parent)
    P = []

    def run(a, b, r0, r1, n=7, sq=(1, 1, 1)):
        for i in range(n):
            u = i / (n - 1)
            c, r = Vector(a).lerp(Vector(b), u), r0 + (r1 - r0) * u
            P.append(Matrix.Translation(c) @ Matrix.Diagonal((r * sq[0], r * sq[1], r * sq[2], 1)))
    run((-0.036, 0, 0.066), (0.034, 0, 0.066), 0.0185, 0.0180, 8, (1, 0.80, 1))
    run((0.034, 0, 0.072), (0.056, 0, 0.108), 0.0165, 0.0105, 7, (1, 0.72, 1))
    run((0.054, 0, 0.110), (0.082, 0, 0.098), 0.0110, 0.0070, 6, (1, 0.78, 1))
    run((0.052, 0.004, 0.118), (0.050, 0.005, 0.130), 0.0040, 0.0018, 4)
    for x in (-0.038, 0.034):
        for s in (-1, 1):
            run((x, s * 0.009, 0.056), (x + 0.004 * (x > 0) - 0.003, s * 0.011, 0.005), 0.0092, 0.0056, 8)
    run((-0.052, 0, 0.074), (-0.064, 0, 0.040), 0.0055, 0.0032, 6)
    o = WF.balls_mesh("toy_b", P, 2)
    q = o.modifiers.new("r", "REMESH")
    q.mode, q.voxel_size = "VOXEL", 0.0014
    q = o.modifiers.new("s", "SMOOTH")
    q.factor, q.iterations = 0.6, 4
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    me.materials.clear()
    me.materials.append(m["birch"])
    me.materials.append(m["paint"])
    for p in me.polygons:
        p.use_smooth = True
        c = p.center
        if (abs(c.x + 0.002) < 0.0165 and c.z > 0.062) or (abs(c.x + 0.002) < 0.004 and c.z > 0.045):
            p.material_index = 1
    o.parent = e
    for s in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.0018, location=(0.064, s * 0.0078, 0.110))
        q = bpy.context.object
        q.name, q.parent = "toy_eye", e
        q.data.materials.append(m["black"])
    return e


def cloth(name, m, at, rot, size=(0.34, 0.24), layers=4):
    """A folded length of silk lying in the snow."""
    e = H.empty(name)
    e.location, e.rotation_euler = at, (0, 0, rot)
    for k in range(layers):
        def f(u, v, k=k):
            x, y = (u - 0.5) * size[0] * (1 - 0.02 * k), (v - 0.5) * size[1]
            ed = np.clip((0.5 - np.abs(u - 0.5)) * 14, 0, 1) ** 0.5 * np.clip((0.5 - np.abs(v - 0.5)) * 12, 0, 1) ** 0.5
            return x + 0.010 * math.sin(k * 2.1), y + 0.008 * math.cos(k * 1.7), 0.004 + 0.021 * k + 0.020 * ed + 0.006 * V.nz(u * 3, v * 3, 1.3, k)
        o = V.grid(name + "_l", 40, 30, f, m)
        o.parent = e
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
    return e


# ---------------------------------------------------------------- the hidden people
def mats():
    g = D.mat("i_gold", (0.92, 0.60, 0.20), 0.24, (0.70, 0.42, 0.12), 20, 0.05)
    g.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    sv = D.mat("i_silver", (0.62, 0.62, 0.66), 0.36, (0.36, 0.36, 0.42), 90, 0.5)
    sv.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    tn = D.mat("i_tin", (0.12, 0.10, 0.085), 0.45, (0.06, 0.05, 0.045), 14, 0.3)
    tn.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.6
    pane, pb = V.emit("i_pane", (1.0, 0.42, 0.10), 5.0)
    pb.inputs["Base Color"].default_value = (0, 0, 0, 1)
    gem = D.mat("i_gem", (0.35, 0.01, 0.02), 0.08)
    silk = lambda n, c: _sheen(D.mat(n, c, 0.38, tuple(q * 0.55 for q in c), 5, 0.15))    # noqa: E731
    return dict(gold=g, silver=sv, tin=tn, pane=pane, pane_b=pb, gem=gem, birch=D.mat("i_birch", (0.50, 0.36, 0.21), 0.55, (0.34, 0.225, 0.125), 40, 0.25), paint=D.mat("i_paint", (0.42, 0.045, 0.030), 0.5, (0.27, 0.030, 0.022), 60, 0.3),
                black=D.mat("i_black", (0.005, 0.005, 0.005), 0.15), silk1=silk("i_silkr", (0.34, 0.020, 0.040)), silk2=silk("i_silkb", (0.030, 0.080, 0.300)), silk3=silk("i_silkg", (0.40, 0.26, 0.06)),
                skin=D.mat("e_skinm", (0.56, 0.50, 0.50), 0.42, (0.48, 0.42, 0.43), 30, 0.03), hair=D.mat("e_hairm", (0.62, 0.55, 0.42), 0.4, (0.46, 0.38, 0.27), 40))


def _sheen(m):
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Sheen Weight"].default_value, b["Specular IOR Level"].default_value = 0.6, 0.5
    return m


def open_hand(parent, m, s, name="e_hand"):
    """Palm up, fingers toward -Y, a little curled; the wrist at the origin. Long fingers."""
    e = H.empty(name + "r", parent)
    rows = []
    for j in range(14):
        k = j / 13
        rows.append([(math.cos(a) * (0.0185 + 0.019 * math.sin(math.pi * min(1, k * 0.72 + 0.12))), -0.092 * k, math.sin(a) * (0.0125 - 0.002 * k) - 0.004 * math.sin(math.pi * k)) for a in [2 * math.pi * i / 28 for i in range(28)]])
    D.loft(name, rows, m["skin"], e)
    for q in range(4):
        x = -0.027 + 0.018 * q
        L = (0.084, 0.098, 0.094, 0.074)[q if s > 0 else 3 - q]
        sp = (q - 1.5) * 0.007
        D.tube(name + "f", [Vector((x, -0.078, -0.002)), Vector((x + sp, -0.080 - L * 0.42, -0.006)), Vector((x + sp * 1.7, -0.080 - L * 0.80, 0.004)), Vector((x + sp * 2.0, -0.080 - L * 1.05, 0.022))], 0.0070, m["skin"], e)
    t = -s
    D.tube(name + "f", [Vector((t * 0.024, -0.018, 0.0)), Vector((t * 0.050, -0.048, 0.010)), Vector((t * 0.052, -0.080, 0.026))], 0.0080, m["skin"], e)
    return e


def fist(parent, m, col=(0.56, 0.50, 0.50)):
    """A closed hand, cut off a little above the wrist (the arm is in the sleeve)."""
    import hunan
    o = hunan.fist(parent, col)
    return o


class Elf:
    """Tall, straight, beautiful, and very still. kind "offer" holds an open hand out, "lamp" carries a lantern, "plain" keeps the cloak shut."""

    def __init__(self, sc, m, col, seed, kind="lamp"):
        self.m, self.kind, self.seed = m, kind, seed
        r = self.root = H.empty("e_root")
        wool = D.mat(f"e_cloak{seed}", col, 0.92, tuple(q * 0.55 for q in col), 28, 0.35)
        lin = D.mat(f"e_dress{seed}", tuple(0.45 * q + 0.010 for q in col), 0.9, tuple(0.25 * q + 0.004 for q in col), 20, 0.4)
        prof = [(0.02, 0.37, 0.33, 0.05, 0.042), (0.45, 0.305, 0.265, 0.035, 0.030), (0.95, 0.250, 0.205, 0.02, 0.018), (1.24, 0.232, 0.165, 0.01, 0.009), (1.38, 0.205, 0.140, 0.0, 0.005), (1.47, 0.130, 0.105, 0.0, 0.002), (1.53, 0.085, 0.085, 0.0, 0.0)]
        n, rows = 170, []
        for j in range(84):
            z = 0.02 + 1.51 * j / 83
            w, dp, yc, fo = D.interp(prof, z)
            g = (0.34 if kind == "offer" else 0.16) * (1 - z / 1.56) ** 0.8 + 0.035
            row = []
            for i in range(n):
                a = -math.pi / 2 + g + (2 * math.pi - 2 * g) * i / (n - 1)
                f = fo * (math.sin(a * 12 + 1.5 * noise.noise((a * 0.9, z * 1.1, seed))) + 0.8 * noise.noise((math.cos(a) * 3, math.sin(a) * 3, z * 0.8 + seed)))
                row.append((math.cos(a) * (w + f), yc + math.sin(a) * (dp + f), z))
            rows.append(row)
        o = D.loft("e_cloak", rows, wool, r, cap=False, closed=False)
        o.data.materials.append(m["silver"])
        for p in o.data.polygons:                              # silver braid down both edges and round the hem
            i, j = p.index % (n - 1), p.index // (n - 1)
            if i < 3 or i > n - 5 or j in (2, 3):
                p.material_index = 1
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        D.loft("e_dress", [[(math.cos(a) * w * 0.80, yc + math.sin(a) * dp * 0.80, z) for a in [2 * math.pi * i / 60 for i in range(60)]] for z, w, dp, yc in [(z, *D.interp(prof, z)[:3]) for z in np.linspace(0.02, 1.48, 24)]], lin, r)
        for k in range(5):                                     # clasps
            z = 1.34 - 0.075 * k
            w, dp, yc, _ = D.interp(prof, z)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=1, location=(0, yc - dp * 1.0 - 0.004, z))
            q = bpy.context.object
            q.name, q.scale, q.parent = "e_clasp", (0.016, 0.006, 0.010), r
            q.data.materials.append(m["silver"])
        h = self.head = H.empty("e_head", r, (0, -0.010, 1.50))
        hc = Vector((0, -0.030, 0.150))
        D.tube("e_neck", [Vector((0, 0.01, -0.08)), Vector((0, 0.0, 0.02)), Vector((0, -0.015, 0.09))], 0.043, m["skin"], h)
        self.key, self.fac = W._face(h, hc, m["skin"])
        for q in h.children:
            if q.name.startswith("n_"):
                q.name = "e_" + q.name[2:]
        rr = random.Random(seed)
        cu = bpy.data.curves.new("e_hair", "CURVE")            # straight pale hair down both sides of the face
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0012, 0
        for _ in range(900):
            s, u = rr.choice((-1, 1)), rr.random()
            p0 = hc + Vector((s * (0.018 + 0.060 * u), -0.050 + 0.030 * u, 0.112 - 0.050 * u))
            q = [p0, hc + Vector((s * (0.076 + 0.010 * rr.random()), -0.052 + 0.030 * u, 0.030)), hc + Vector((s * (0.078 + 0.016 * rr.random()), -0.066 + 0.030 * u, -0.110)), Vector((s * (0.050 + 0.085 * rr.random()), -0.128 + 0.035 * rr.random(), -0.140 - 0.17 * rr.random()))]
            sp = cu.splines.new("POLY")
            f = D.bez(q, 12)
            sp.points.add(12)
            for i, c in enumerate(f):
                sp.points[i].co = (*c, 1)
        cu.materials.append(m["hair"])
        o = bpy.data.objects.new("e_hair", cu)
        bpy.context.scene.collection.objects.link(o)
        o.parent = h
        rows = []                                              # the hood: deep, with a point over the brow
        for j in range(34):
            u = j / 33
            q = max(0.004, math.sqrt(max(0.0, 1 - u ** 2.5)))
            row = []
            for i in range(80):
                a = 2 * math.pi * i / 80
                up = max(0.0, math.sin(a))
                row.append((math.cos(a) * 0.122 * q * (1 + 0.02 * math.sin(5 * a + u * 4 + seed)) * (1 - 0.12 * up ** 3), hc.y - 0.078 - 0.050 * up ** 1.5 * (1 - u) + 0.250 * u, hc.z - 0.006 - 0.030 * u + math.sin(a) * (0.168 + 0.018 * up ** 4) * q * (1.0 if math.sin(a) > 0 else 1.06)))
            rows.append(row)
        for j, row in enumerate(rows[:18]):                    # below the jaw the edge falls back and down onto the shoulders
            for i, q in enumerate(row):
                a = 2 * math.pi * i / 80
                dn = max(0.0, -math.sin(a) - 0.30) / 0.70
                e_ = dn ** 1.3 * (1 - j / 18)
                row[i] = (q[0] * (1 + 0.30 * e_ * abs(math.cos(a)) + 0.10 * e_), q[1] + 0.150 * e_, q[2] - 0.055 * e_)
        o = D.loft("e_hood", rows, wool, h, cap=False)
        o.data.materials.append(m["silver"])
        for p in o.data.polygons:
            i, j = p.index % 80, p.index // 80
            if j in (0, 1) and math.sin(2 * math.pi * (i + 0.5) / 80) > -0.62:
                p.material_index = 1
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.008
        self.things = {}
        if kind == "offer":
            self._sleeve(wool, 1, [(0.180, 0.0, 1.345), (0.245, -0.105, 1.140), (0.165, -0.330, 1.085), (0.120, -0.440, 1.105)])
            D.tube("e_wrist", [self.wrist[20], self.wrist[26], self.wrist[30], Vector((0.110, -0.462, 1.105))], 0.0215, m["skin"], r)
            self.hand = open_hand(r, m, 1)
            self.hand.location, self.hand.rotation_euler = (0.108, -0.445, 1.105), (-0.05, 0, 0.12)
        elif kind == "lamp":
            self._sleeve(wool, 1, [(0.180, 0.0, 1.345), (0.265, -0.060, 1.125), (0.285, -0.230, 1.060), (0.290, -0.330, 1.085)])
            f = self.hand = H.empty("e_fistr", r, (0.292, -0.395, 1.105))
            f.rotation_euler = (math.radians(65), 0, 0)
            fist(f, m).name = "e_fist"
            self.lamp = lantern(r, m)
            self.lamp.location = (0.292, -0.398, 1.105)

    def _sleeve(self, wool, s, pts):
        f = D.bez([Vector((s * p[0], p[1], p[2])) for p in pts], 30)
        rows = []
        for i, c in enumerate(f):
            k = i / 30
            t = (f[min(30, i + 1)] - f[max(0, i - 1)]).normalized()
            a = t.cross(Vector((0.2, 0, 1))).normalized()
            b = t.cross(a)
            rr = (0.066 - 0.014 * math.sin(math.pi * min(1, k * 1.3)) + 0.016 * max(0, k - 0.55) / 0.45) * (min(1, 0.35 + i / 5))
            fo = lambda q: 1 + 0.035 * (1 - 0.8 * max(0, k - 0.5) / 0.5) * math.sin(9 * q + 4 * k + 1.5 * math.sin(2 * q))    # noqa: E731
            rows.append([c + a * math.cos(q) * rr * fo(q) + b * math.sin(q) * rr * 1.12 * fo(q) for q in [2 * math.pi * i_ / 72 for i_ in range(72)]])
        self.wrist = f
        o = D.loft("e_sleeve", rows, wool, self.root, cap=False)
        o.data.materials.append(self.m["silver"])
        for p in o.data.polygons:
            if p.index // 72 >= 28:
                p.material_index = 1
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.006

    def parts(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for o in fam(self.root) if o.type != "EMPTY"]

    def copy(self):
        """Another one with the same cloth and face: shares every mesh."""
        c = object.__new__(Elf)
        c.kind, c.m, c.things = self.kind, self.m, {}
        mp = {}

        def dup(o, par):
            q = o.copy()
            bpy.context.scene.collection.objects.link(q)
            q.parent = par
            mp[o] = q
            for k in o.children:
                dup(k, q)
            return q
        c.root = dup(self.root, None)
        c.head, c.key, c.fac = mp[self.head], None, None
        c.hand, c.lamp = mp.get(getattr(self, "hand", None)), mp.get(getattr(self, "lamp", None))
        return c

    def pose(self, x=0, y=-400, heading=0.0, z=0.0, lean=0.0, nod=0.0, turn=0.0, tilt=0.0, smile=None, s=1.07, step=None, swing=0.0):
        """heading 0 looks toward -Y. step: metres walked."""
        bob = 0.010 * abs(math.sin(step * math.pi / 0.66)) if step is not None else 0.0
        sway = 0.018 * math.sin(step * math.pi / 0.66) if step is not None else 0.0
        self.root.matrix_world = Matrix.Translation((x, y, z + bob)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(lean, 4, "X") @ Matrix.Rotation(sway, 4, "Y") @ Matrix.Scale(s, 4)
        self.head.rotation_euler = (nod, tilt, turn)
        if smile is not None and self.key is not None:
            self.key.value = self.fac.default_value = smile
        if getattr(self, "lamp", None):
            self.lamp.rotation_euler = (swing - lean, 0.5 * swing, 0)


class Crowd:
    """The far ones: a cloak, a hood and a light each, sharing two meshes."""

    def __init__(self, m, n):
        dk = [D.mat(f"fk_cloth{k}", c, 0.95, tuple(q * 0.5 for q in c), 6, 0.4) for k, c in enumerate(((0.060, 0.080, 0.190), (0.165, 0.042, 0.062), (0.115, 0.110, 0.125)))]
        self.me = []
        for k in range(3):
            rows = []
            for z, w, d, yc in ((0.0, 0.34, 0.31, 0.04), (0.5, 0.29, 0.25, 0.03), (1.0, 0.245, 0.20, 0.02), (1.34, 0.215, 0.150, 0.0), (1.47, 0.115, 0.105, 0.0), (1.53, 0.120, 0.130, -0.01), (1.66, 0.130, 0.150, -0.02), (1.77, 0.095, 0.115, -0.01), (1.84, 0.010, 0.015, -0.01)):
                rows.append([(math.cos(a) * w * (1 + 0.055 * (z < 1.3) * math.sin(9 * a + k + z)), yc + math.sin(a) * d * (1 + 0.055 * (z < 1.3) * math.sin(9 * a + k + z)), z) for a in [2 * math.pi * i / 72 for i in range(72)]])
            o = D.loft("fk_body", rows, dk[k], None)
            self.me.append(o.data)
            bpy.data.objects.remove(o)
        load = D.mat("fk_wood", (0.13, 0.085, 0.050), 0.8, (0.07, 0.045, 0.028), 9, 0.5)
        self.f = []
        for i in range(n):
            e = H.empty("fk_root")
            o = bpy.data.objects.new("fk_body", self.me[i % 3])
            bpy.context.scene.collection.objects.link(o)
            o.parent = e
            p = V.box("fk_lamp", (0.33, -0.34, 0.90), (0.105, 0.105, 0.165), m["pane"], 0.0)
            p.parent, p.visible_shadow = e, False
            for zz in (-0.09, 0.09):
                V.box("fk_lampc", (0.33, -0.34, 0.90 + zz), (0.13, 0.13, 0.018), m["tin"], 0.0).parent = e
            D.tube("fk_arm", [Vector((0.17, -0.02, 1.32)), Vector((0.27, -0.14, 1.12)), Vector((0.33, -0.33, 1.03))], 0.052, dk[i % 3], e)
            if i % 5 == 1:                                     # they are moving house: a chest, a chair, a rolled bed
                V.box("fk_load", (0, 0.27, 1.12), (0.52, 0.26, 0.32), load, 0.01).parent = e
                V.box("fk_load", (0, 0.27, 1.30), (0.55, 0.29, 0.05), load, 0.01).parent = e
            elif i % 5 == 3:
                V.box("fk_load", (0, 0.24, 1.22), (0.40, 0.38, 0.035), load, 0.006, (1.45, 0, 0)).parent = e
                for sx in (-1, 1):
                    for z in (0.92, 1.42):
                        V.box("fk_load", (sx * 0.18, 0.40, z + 0.02), (0.035, 0.40, 0.035), load, 0.005).parent = e
            self.f.append(e)

    def pose(self, i, x=0, y=-400, heading=0.0, z=0.0, step=0.0, s=1.05, lean=0.0):
        q = step * math.pi / 0.66 + i * 1.7
        self.f[i].matrix_world = Matrix.Translation((x, y, z + 0.012 * abs(math.sin(q)))) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(0.022 * math.sin(q), 4, "Y") @ Matrix.Rotation(lean, 4, "X") @ Matrix.Scale(s, 4)

    def hide(self):
        for e in self.f:
            e.matrix_world = FAR


# ---------------------------------------------------------------- your father
class Dad(A.Father):
    """A farmer in a wool coat and a knitted collar and cap. pose() comes from arctic.Father (body "stand")."""
    SH, EL = (0.192, 0.0, 1.318), (0.30, 0.55, -0.80)

    def __init__(self, sc, m):
        rng = random.Random(33)
        nr = np.random.default_rng(12)
        coat = D.mat("d_coat", (0.066, 0.058, 0.052), 0.97, (0.036, 0.032, 0.030), 34, 0.6)
        knit = D.mat("d_knit", (0.40, 0.37, 0.32), 0.98, (0.27, 0.245, 0.21), 70, 0.8)
        kdk = D.mat("d_knitd", (0.075, 0.060, 0.050), 0.98, (0.045, 0.036, 0.030), 70, 0.8)
        dk = D.mat("d_pants", (0.045, 0.045, 0.050), 0.95, (0.028, 0.028, 0.032), 20, 0.6)
        bt = D.mat("d_boot", (0.060, 0.042, 0.030), 0.6, (0.035, 0.025, 0.019), 18, 0.5)
        skin = D.mat("d_skin", (0.46, 0.315, 0.250), 0.50, (0.38, 0.245, 0.190), 40, 0.18)
        hair = D.mat("d_hair", (0.150, 0.095, 0.055), 0.6, (0.085, 0.055, 0.034), 60)
        self.body, self.heads = {}, {}
        r = self.body["stand"] = H.empty("dad")
        H.robe("d_coatm", coat, r, [(0, 0.0, 0.56), (0, 0.0, 0.84), (0, 0.01, 1.10), (0, 0.0, 1.34), (0, -0.015, 1.47)], [(0.250, 0.190), (0.225, 0.165), (0.215, 0.150), (0.222, 0.132), (0.090, 0.082)], 17, folds=0.012, rag=0.0)
        V.box("d_placket", (0, -0.1705, 0.98), (0.050, 0.006, 0.80), coat, 0.005, (-0.03, 0, 0)).parent = r
        for k in range(5):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0135, depth=0.006, location=(0.0, -0.1865 + 0.004 * k, 0.76 + 0.125 * k), rotation=(math.pi / 2, 0, 0))
            o = bpy.context.object
            o.name, o.parent = "d_button", r
            o.data.materials.append(m["tin"])
        ring = lambda z, a, b, oy, f=0.0, n=90: [(math.cos(t) * (a + f * math.sin(22 * t)), oy + math.sin(t) * (b + f * math.sin(22 * t)), z) for t in [2 * math.pi * i / n for i in range(n)]]    # noqa: E731
        o = D.loft("d_collar", [ring(1.405, 0.140, 0.112, -0.012, 0.001), ring(1.435, 0.118, 0.100, -0.014, 0.0015), ring(1.460, 0.088, 0.084, -0.016, 0.0015), ring(1.500, 0.074, 0.074, -0.018, 0.0015), ring(1.545, 0.070, 0.070, -0.020, 0.0015), ring(1.550, 0.062, 0.062, -0.020, 0.001)], knit, r, cap=False)
        o.data.materials.append(kdk)
        for p in o.data.polygons:                              # a band of dark stitches round the yoke
            i, j = p.index % 90, p.index // 90
            if (j == 1 and i % 6 < 3) or j == 3:
                p.material_index = 1
        for s in (-1, 1):
            D.tube("d_leg", [Vector((s * 0.098, 0.01, 0.70)), Vector((s * 0.102, 0.0, 0.40)), Vector((s * 0.106, 0.01, 0.12))], 0.074, dk, r)
            D.tube("d_boots", [Vector((s * 0.106, 0.02, 0.38)), Vector((s * 0.106, 0.02, 0.14)), Vector((s * 0.108, 0.02, 0.055))], 0.064, bt, r)
            D.tube("d_boots", [Vector((s * 0.108, 0.05, 0.048)), Vector((s * 0.110, -0.06, 0.050)), Vector((s * 0.113, -0.16, 0.043))], 0.047, bt, r)
        h = self.heads["stand"] = H.empty("d_head", r, (0, -0.02, 1.50))
        hc = Vector((0, -0.030, 0.140))
        D.tube("d_neck", [Vector((0, 0.01, -0.06)), Vector((0, 0.0, 0.02)), Vector((0, -0.015, 0.08))], 0.050, skin, h)
        self.key, self.fac = W._face(h, hc, skin)
        for o in h.children:
            if o.name.startswith("n_"):
                o.name = "d_" + o.name[2:]
        self.lids = []
        eyeball(h, hc, skin, m, self.lids)
        # a chin beard, bare round the mouth, the old way; brows; hair at the temples
        B = [dict(c=hc + Vector((0, -0.046, -0.119)), r=(0.034, 0.032, 0.017), L=0.020, lie=(0, -0.25, -1)), *[dict(c=hc + Vector((s * 0.037, -0.040, -0.108)), r=(0.020, 0.026, 0.016), L=0.019, lie=(s * 0.2, -0.1, -1)) for s in (-1, 1)],
             *[dict(c=hc + Vector((s * 0.0625, -0.006, -0.066)), r=(0.0115, 0.030, 0.052), L=0.016, lie=(s * 0.25, 0, -1)) for s in (-1, 1)],
             *[dict(c=hc + Vector((s * 0.029, -0.0870, 0.0350)), r=(0.0185, 0.0050, 0.0042), L=0.009, lie=(s, 0, 0.15)) for s in (-1, 1)], *[dict(c=hc + Vector((s * 0.0775, -0.010, 0.030)), r=(0.007, 0.034, 0.028), L=0.018, lie=(s * 0.1, 0.4, -1)) for s in (-1, 1)]]
        HO.fuzz("d_beard", [dict(b, c=tuple(b["c"])) for b in B], 9000, nr, hair, h, w=0.0007)
        cap = []                                               # a knitted cap, turned up
        for z, a, b, oy in ((0.046, 0.088, 0.106, 0.004), (0.050, 0.093, 0.111, 0.004), (0.088, 0.094, 0.112, 0.003), (0.092, 0.089, 0.107, 0.003), (0.110, 0.086, 0.102, 0.002), (0.135, 0.072, 0.086, 0.004), (0.152, 0.048, 0.058, 0.006), (0.160, 0.004, 0.005, 0.008)):
            cap.append([(hc.x + math.cos(t) * a * (1 + 0.012 * math.sin(40 * t)), hc.y + oy + math.sin(t) * b * (1 + 0.012 * math.sin(40 * t)), hc.z + z + 0.012 * math.sin(t)) for t in [2 * math.pi * i / 160 for i in range(160)]])
        o = D.loft("d_cap", cap, kdk, h)
        for s in (-1, 1):
            D.tube("d_ear", [hc + Vector((s * 0.080, 0.012, 0.030)), hc + Vector((s * 0.094, 0.022, 0.020)), hc + Vector((s * 0.092, 0.018, -0.012)), hc + Vector((s * 0.079, 0.004, -0.030))], 0.0075, skin, h)
        self.arms, self.mitts = [], []
        fm = A.furmat("d_mfur", (0.40, 0.37, 0.32), (0.27, 0.245, 0.21))
        for s in (-1, 1):
            u, f = H.empty("d_upper"), H.empty("d_fore")
            for par, r0, r1 in ((u, 0.066, 0.056), (f, 0.058, 0.050)):
                rs = []
                for j in range(20):
                    k = j / 19
                    q = (r0 + (r1 - r0) * k) * (1 + 0.03 * math.sin(k * 17)) * (min(1, 0.45 + j / 4) if par is u else 1)
                    rs.append([(math.cos(a) * q, math.sin(a) * q, 0.02 - (H.A + 0.03) * k) for a in [2 * math.pi * i / 36 for i in range(36)]])
                D.loft("d_sleeve", rs, coat, par)
            self.arms.append((u, f)), self.mitts.append(A.mitten("d_mitt", knit, fm, None, rng, s=-s, size=1.12))

    def face(self, smile=0.1, lids=1.0):
        self.key.value = self.fac.default_value = smile
        for e in self.lids:
            e.rotation_euler.x = math.radians(-62) * (1 - lids)


def eyeball(h, hc, skin, m, lids):
    """Open eyes set into the sockets of wheat._face."""
    wh = D.mat("d_eyew", (0.40, 0.385, 0.365), 0.12, (0.34, 0.31, 0.29), 40)
    ir = D.mat("d_iris", (0.075, 0.120, 0.150), 0.10, (0.035, 0.060, 0.080), 300)
    ld = skin.copy()
    for s in (-1, 1):
        e = H.empty("d_eye", h, hc + Vector((s * 0.0290, -0.0705, 0.0095)))
        for nm, at, r, q in (("d_eyeb", (0, 0, 0), (0.0135,) * 3, wh), ("d_irisb", (0, -0.0107, 0), (0.0072, 0.0040, 0.0072), ir), ("d_pupilb", (0, -0.0128, 0), (0.0035, 0.0030, 0.0035), m["black"])):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=26, ring_count=16, radius=1, location=at)
            o = bpy.context.object
            o.name, o.scale, o.parent = nm, r, e
            o.data.materials.append(q)
            o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        for up in (1, -1):
            g = H.empty("d_lid", e)
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=0.0163)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z * up < (0.0036 if up > 0 else 0.0064) and v.co.y < 0.004) or v.co.y > 0.006], context="VERTS")
            D.obj("d_lidm", bm, ld, g)
            if up > 0:
                lids.append(g)


# ---------------------------------------------------------------- breath
class Breath:
    """Your own breath smoking in front of the camera, once every P seconds."""
    P = 3.1

    def __init__(self, n=5):
        self.puffs = [_puff(f"breath{k}", k) for k in range(n)]

    def set(self, cam, t, k=1.0, warm=0.0, low=0.0):
        """cam: camera matrix. t: story time. k: how visible. low 1: it stays at the bottom edge, close to you, off whoever you look at."""
        u0 = (t / self.P + 0.61) % 1.0                        # mid-breath in both frozen pictures
        for i, (o, st, col, off) in enumerate(self.puffs):
            u = u0 - 0.050 * i                                 # one breath is a short string of puffs
            if u < 0.02 or u > 0.88 or k <= 0:
                o.location = (0, -400, 0)
                o.hide_render = True
                continue
            o.hide_render = False
            q = (u - 0.02) / 0.86
            p = Vector((0.020 * math.sin(i * 2.3) + 0.06 * q * math.sin(i * 1.3 + 0.6), -0.150 + 0.135 * q + 0.012 * i, -0.34 - 0.36 * q ** 0.7 - 0.02 * i))
            p += Vector((0.085 * q, -0.046 - 0.100 * q, 0.10 * q)) * low
            r = (1 - 0.30 * low) * (0.045 + 0.150 * q ** 0.6 + 0.010 * i)
            o.matrix_world = cam @ Matrix.Translation(p) @ Matrix.Rotation(i * 1.1 + q * 0.5, 4, "Z") @ Matrix.Scale(r, 4)
            st.default_value = 0.30 * k * min(1, q / 0.10) * (1 - q) ** 1.3 * (1 - 0.12 * i)
            col.default_value = (0.62 + 0.38 * warm, 0.70 + 0.02 * warm, 0.92 - 0.24 * warm, 1)
            off.default_value[2] = i * 3.7 + 0.8 * q + math.floor(t / self.P + 0.61) * 1.9


def _puff(name, seed):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    N, ln = (lambda k: n.nodes.new(k)), n.links.new
    co, le, mp, no, mr, mu, mv, ad, tr, em, ou, va = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeMapRange"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeAddShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial"), N("ShaderNodeVectorMath")
    le.operation, mu.operation, mv.operation, va.operation = "LENGTH", "MULTIPLY", "MULTIPLY", "ADD"
    mp.interpolation_type = mr.interpolation_type = "SMOOTHSTEP"
    mp.inputs["From Min"].default_value, mp.inputs["From Max"].default_value = 1.0, 0.05
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.9, 4
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.34, 0.74
    ln(co.outputs["Object"], le.inputs[0]), ln(le.outputs["Value"], mp.inputs["Value"]), ln(co.outputs["Object"], va.inputs[0]), ln(va.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], mr.inputs["Value"])
    ln(mp.outputs["Result"], mu.inputs[0]), ln(mr.outputs["Result"], mu.inputs[1]), ln(mu.outputs[0], mv.inputs[0]), ln(mv.outputs[0], em.inputs["Strength"])
    ln(tr.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1)
    o = D.obj(name, bm, m)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return o, mv.inputs[1], em.inputs["Color"], va.inputs[1]


# ---------------------------------------------------------------- home
def farm(sn, rocks, rng, sc):
    """A turf farmhouse: two wooden gables, walls of stone and grass, deep snow on the roof. The front is at y = 0 and faces -Y."""
    X = XH
    wd = D.mat("fh_wood", (0.115, 0.088, 0.068), 0.9, (0.062, 0.048, 0.038), 5, 0.7)
    rd = D.mat("fh_red", (0.215, 0.052, 0.040), 0.8, (0.135, 0.036, 0.030), 5, 0.5)
    wt = D.mat("fh_trim", (0.42, 0.40, 0.38), 0.85, (0.30, 0.285, 0.27), 6, 0.4)
    tf = D.mat("fh_turf", (0.085, 0.070, 0.036), 1.0, (0.040, 0.034, 0.022), 9, 1.0)
    warm = D.mat("fh_in", (0.24, 0.155, 0.090), 0.9, (0.15, 0.095, 0.055), 5, 0.4)
    V.grid("i_snowhome", 160, 160, lambda u, v: (X - 14 + 28 * u, -20 + 34 * v, 0.10 * V.nz(X - 14 + 28 * u, -20 + 34 * v, 0.35) * np.clip((np.abs(-14 + 28 * u) - 0.8) / 1.0, 0, 1) + 0.03 * V.nz(X - 14 + 28 * u, -20 + 34 * v, 1.6, 4) + 0.02), sn)
    V.grid("i_snowhomef", 60, 60, lambda u, v: (X - 110 + 220 * u, -110 + 220 * v, -0.5 + 0 * u - 3.0 * ((np.abs(-110 + 220 * u) < 13) & (-110 + 220 * v > -19) & (-110 + 220 * v < 13))), sn)
    dw, dh = 0.46, 1.92
    for gx, w, peak, door in ((0.0, 3.0, 3.75, True), (3.5, 2.7, 3.45, False)):
        n = int(w / 0.15)
        for k in range(n):                                     # upright boards up to the slope of the roof
            x = -w / 2 + (k + 0.5) * w / n
            top = peak - 1.42 * abs(x) / (w / 2)
            z0 = dh + 0.02 if door and abs(x) < dw else 0.0
            V.box("fh_board", (X + gx + x, 0, (z0 + top) / 2), (w / n - 0.007, 0.045, top - z0), wd, 0.005)
        L = math.hypot(w / 2 + 0.16, 1.42 * (w / 2 + 0.16) / (w / 2))
        a = math.atan2(1.42, w / 2)
        for s in (-1, 1):
            V.box("fh_barge", (X + gx + s * (w / 4 + 0.07), -0.05, peak - 0.70), (L, 0.05, 0.17), wt, 0.008, (0, s * a, 0))

            def f(u, v, s=s, gx=gx, w=w, peak=peak):
                x = u * (w / 2 + 0.24)
                e = np.clip(np.minimum(np.minimum(v, 1 - v) * 26, (1 - u) * 12), 0, 1) ** 0.5
                return X + gx + s * x, -0.20 + 7 * v, peak - 1.42 * x / (w / 2) + 0.05 + (0.19 + 0.05 * V.nz(x, 7 * v, 1.3, gx + s)) * e
            V.grid("fh_snow", 40, 70, f, sn)
    # the thick turf and stone walls between and beside the gables
    for gx, w in ((-2.25, 1.35), (1.78, 0.62), (5.6, 1.4)):
        def g(u, v, gx=gx, w=w):
            z = 2.15 * v
            return X + gx + (u - 0.5) * w * (1.15 - 0.15 * v), -0.10 + 0.10 * v + 0.05 * V.nz(u * w * 3 + gx, z * 3, 1.2) - 0.05 * (1 - (2 * u - 1) ** 2), z
        V.grid("fh_turfw", 40, 60, g, tf)
        V.box("fh_core", (X + gx, 3.2, 1.05), (w * 0.96, 6.4, 2.1), tf, 0.05)
        for k in range(int(26 * w)):
            D.put(rng.choice(rocks), X + gx + rng.uniform(-0.5, 0.5) * w, -0.13, rng.uniform(0.05, 0.80), (rng.uniform(0.10, 0.17), 0.08, rng.uniform(0.07, 0.11)), 0).name = "fh_stone"
        V.grid("fh_snow", 30, 40, lambda u, v, gx=gx, w=w: (X + gx + (u - 0.5) * (w + 0.12), -0.16 + 6.6 * v, 2.12 + 0.17 * np.clip(np.minimum(np.minimum(u, 1 - u) * 10, np.minimum(v, 1 - v) * 30), 0, 1) ** 0.5 + 0.03 * V.nz(u * 3, v * 9, 1.0, gx)), sn)
    for s in (-1, 1):
        V.box("fh_jamb", (X + s * (dw + 0.05), -0.03, dh / 2), (0.10, 0.13, dh), wt, 0.008)
    V.box("fh_jamb", (X, -0.03, dh + 0.05), (2 * dw + 0.20, 0.13, 0.11), wt, 0.008)
    V.box("fh_step", (X, -0.36, 0.045), (1.30, 0.55, 0.11), wd, 0.015)
    # a small window in the gable, lit
    gl = V.emit("fh_glow", (1.0, 0.52, 0.18), 2.4)[0]
    V.box("fh_pane", (X, -0.020, 2.62), (0.46, 0.02, 0.44), gl)
    for q, e in (((0, 0), (0.028, 0.04, 0.46)), ((0, 0), (0.48, 0.04, 0.028)), ((-0.26, 0), (0.06, 0.06, 0.56)), ((0.26, 0), (0.06, 0.06, 0.56)), ((0, 0.25), (0.58, 0.06, 0.06)), ((0, -0.25), (0.60, 0.08, 0.06))):
        V.box("fh_win", (X + q[0], -0.045, 2.62 + q[1]), e, wt, 0.005)
    # inside: a short plank passage
    V.box("fh_floor", (X, 1.6, -0.02), (1.3, 3.2, 0.06), warm, 0.0)
    for s in (-1, 1):
        for k in range(9):
            V.box("fh_wall", (X + s * 0.62, 1.62, 0.12 + 0.245 * k), (0.04, 3.2, 0.238), warm, 0.005)
    V.box("fh_wall", (X, 1.6, 2.24), (1.3, 3.2, 0.05), warm, 0.0), V.box("fh_wall", (X, 3.2, 1.1), (1.3, 0.05, 2.3), warm, 0.0)
    hinge = H.empty("fh_hinge", None, (X - dw, 0.0, 0.0))
    for k in range(5):
        V.box("fh_door", (dw * 0.2 + dw * 0.4 * k, 0, dh / 2 + 0.008), (dw * 0.4 - 0.006, 0.045, dh - 0.02), rd, 0.006).parent = hinge
    for z in (0.40, 1.50):
        V.box("fh_door", (dw, -0.032, z), (2 * dw - 0.08, 0.026, 0.12), rd, 0.006).parent = hinge
    V.box("fh_latch", (2 * dw - 0.09, -0.055, 1.00), (0.035, 0.05, 0.16), sn if False else D.mat("fh_iron", (0.05, 0.048, 0.045), 0.5, (0.09, 0.055, 0.04), 14, 0.4), 0.005).parent = hinge
    li = bpy.data.lights.new("fh_light", "POINT")
    li.color, li.shadow_soft_size, li.energy = (1.0, 0.54, 0.20), 0.10, 0
    o = bpy.data.objects.new("fh_light", li)
    o.location = (X + 0.30, 2.3, 1.75)
    sc.collection.objects.link(o)
    return hinge, li

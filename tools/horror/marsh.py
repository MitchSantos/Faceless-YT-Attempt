"""The Lowcountry marsh house: a raised cabin with haint-blue doors and windows, a bottle tree, live oaks hung with moss, and
the bedroom where the straws are counted. The hag is only grey cloth, long hair and long hands."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import detail as D
import loch as L
import village as V
import wheat as W

BLUE, BLUE2 = (0.085, 0.235, 0.275), (0.150, 0.300, 0.320)
ink = None


def glare(name, size=0.0125, halo=0.20):
    """The moon or the sun as you look at it: a disc and the glow round it. Returns set(cam position, direction, on, warm)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=400 * size)
    disc = bpy.context.object
    disc.name = name
    disc.data.materials.append(m)
    h = bpy.data.materials.new(name + "_halo")
    h.use_nodes = True
    n = h.node_tree
    n.nodes.clear()
    N = lambda k: n.nodes.new(k)    # noqa: E731
    co, ln, mp, pw, mx, tr, em, ou = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeMapRange"), N("ShaderNodeMath"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    ln.operation, pw.operation, pw.inputs[1].default_value = "LENGTH", "POWER", 3.4
    mp.inputs["From Min"].default_value, mp.inputs["From Max"].default_value, mp.inputs["To Min"].default_value, mp.inputs["To Max"].default_value = 0.0, 1.0, 1.0, 0.0
    n.links.new(co.outputs["Object"], ln.inputs[0]), n.links.new(ln.outputs["Value"], mp.inputs["Value"]), n.links.new(mp.outputs["Result"], pw.inputs[0])
    n.links.new(pw.outputs[0], mx.inputs["Fac"]), n.links.new(tr.outputs[0], mx.inputs[1]), n.links.new(em.outputs[0], mx.inputs[2]), n.links.new(mx.outputs[0], ou.inputs["Surface"])
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type="NGON")
    ring = bpy.context.object
    ring.name, ring.scale = name + "_ring", (380 * halo,) * 3
    ring.data.materials.append(h)
    for o in (disc, ring):
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False

    def put(cam, d, on=1.0, warm=0.0):
        d = d.normalized()
        disc.location, ring.location = cam + d * 400, cam + d * 380
        ring.rotation_euler = (-d).to_track_quat("Z", "Y").to_euler()
        c = tuple(p + (q - p) * warm for p, q in zip((0.80, 0.92, 1.0), (1.0, 0.72, 0.40))) + (1,)
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, (1.5 + 8 * warm) * on
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = c, (0.42 + 1.0 * warm) * on
        disc.hide_render = ring.hide_render = on < 0.02
    return put


# ---------------------------------------------------------------- the land
def moss_mesh(rng, m, n=260, drop=1.1):
    """One beard of Spanish moss: thin strands, longer in the middle."""
    bm = bmesh.new()
    for _ in range(n):
        x, y = rng.gauss(0, 0.10), rng.gauss(0, 0.10)
        ln = drop * math.exp(-(x * x + y * y) / 0.018) * rng.uniform(0.35, 1.0) + 0.10
        p, s = Vector((x, y, 0.05)), Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized() * 0.0045
        prev = None
        for k in range(6):
            u = k / 5
            q = p + Vector((0.035 * noise.noise((x * 9, y * 9, u * 3)), 0.035 * noise.noise((x * 9, y * 9, u * 3 + 9)), -ln * u))
            row = (bm.verts.new(q - s * (1 - u * 0.7)), bm.verts.new(q + s * (1 - u * 0.7)))
            if prev:
                bm.faces.new((prev[0], prev[1], row[1], row[0]))
            prev = row
    me = bpy.data.meshes.new("smoss")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def oak(x, y, z, rng, mats, moss, s=1.0, side=None):
    """A live oak: a short thick trunk and long low crooked limbs, moss hanging from every one."""
    bark, leaf = mats
    top = Vector((x, y, z))
    D.tube("oak", [top + Vector((0, 0, -0.3)), top + Vector((0.05, 0, 1.0)) * s, top + Vector((-0.05, 0.05, 2.1)) * s], 0.40 * s, bark, None)
    for k in range(6):                                         # roots
        a = k * 1.05 + rng.uniform(-0.2, 0.2)
        D.tube("oak", [top + Vector((0, 0, 0.7)) * s, top + Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.22)) * s, top + Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, -0.12)) * s], 0.15 * s, bark, None)
    hang, lv = [], []
    for k in range(9):
        a = (k * 0.70 + rng.uniform(-0.2, 0.2)) if side is None else side + rng.uniform(-1.1, 1.1)
        d, L_ = Vector((math.cos(a), math.sin(a), 0)), rng.uniform(3.2, 5.6)
        n = Vector((-d.y, d.x, 0))
        P = [top + Vector((0, 0, rng.uniform(1.5, 2.1))) * s]
        for j in range(1, 5):
            u = j / 4
            P.append(P[0] + (d * L_ * u + n * rng.uniform(-0.6, 0.6) * u + Vector((0, 0, 1.9 * math.sin(u * 2.0) + rng.uniform(-0.25, 0.25)))) * s)
        for r0, i in ((0.19, 0), (0.115, 1), (0.065, 2)):
            D.tube("oak", P[i:i + 3], r0 * s, bark, None)
        for _ in range(4):                                     # side branches
            u = rng.uniform(0.35, 1)
            b = D.bez(P, 20)[int(u * 20)]
            e = b + (d * rng.uniform(0.3, 1.2) + n * rng.uniform(-1.3, 1.3) + Vector((0, 0, rng.uniform(0.0, 1.0)))) * s
            D.tube("oak", [b, (b + e) / 2 + Vector((0, 0, 0.12)), e], 0.034 * s, bark, None)
            for _ in range(16):
                q = b.lerp(e, rng.random()) + Vector((rng.gauss(0, 0.40), rng.gauss(0, 0.40), rng.gauss(0.15, 0.24))) * s
                lv.append((q.x, q.y, q.z, s * rng.uniform(0.8, 1.5), rng.uniform(0, 6.28)))
            for _ in range(3):
                q = b.lerp(e, rng.random())
                hang.append((q.x, q.y, q.z, s * rng.uniform(0.7, 1.7), rng.uniform(0, 6.28)))
        for _ in range(7):
            q = D.bez(P, 20)[rng.randint(5, 20)]
            hang.append((q.x, q.y, q.z - 0.05, s * rng.uniform(0.7, 1.9), rng.uniform(0, 6.28)))
    W.scatter("moss", moss[rng.randrange(len(moss))], hang)
    W.scatter("oakleaf", leaf, lv)


def leaf_mesh(rng, m):
    bm = bmesh.new()
    for _ in range(90):
        c = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.7))) * 0.15
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.1, 0.6))).normalized()
        n = d.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
        ln = rng.uniform(0.045, 0.075)
        bm.faces.new([bm.verts.new(p) for p in (c, c + d * ln * 0.5 + n * ln * 0.22, c + d * ln, c + d * ln * 0.5 - n * ln * 0.22)])
    me = bpy.data.meshes.new("oakleaves")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return me


def land(rng, sc):
    """Black still water with islands of marsh grass; the walkway runs up the middle to the house at y = 26."""
    w = L.water()
    w.location.z = -0.55
    gr = [W._translucent(D.mat("spartina", (0.16, 0.185, 0.085), 0.7, (0.25, 0.22, 0.11), 3)), W._translucent(D.mat("spartina2", (0.235, 0.205, 0.105), 0.7, (0.13, 0.16, 0.07), 3))]
    mud = D.mat("mud", (0.055, 0.046, 0.036), 0.55, (0.034, 0.030, 0.026), 5, 0.8)
    isl = [(-4.2, 6, 2.6, 5.5), (4.4, 9, 2.7, 6.5), (-5.0, 19, 3.1, 5.5), (5.6, 22, 3.6, 6.0), (0, 31, 17, 8.5), (-14, 13, 6, 9), (15, 15, 7, 11), (-22, 36, 13, 9), (24, 40, 12, 8), (-8, 58, 24, 9), (22, 66, 26, 9)]
    for i, (x, y, a, b) in enumerate(isl):
        def f(u, v, x=x, y=y, a=a, b=b):
            r, t = np.sqrt(u) * 1.0, v * 2 * np.pi
            e = 1 + 0.14 * np.sin(3 * t + i) + 0.08 * np.sin(7 * t + 2 * i)
            return x + np.cos(t) * r * a * e, y + np.sin(t) * r * b * e, -0.62 + 0.30 * (1 - r ** 4) + 0.03 * V.nz(np.cos(t) * r * a, np.sin(t) * r * b, 1.1, i)
        V.grid("mudbank", 24, 64, f, mud)
    for k in range(6):
        t = D.tuft(rng, gr[k % 2], 46, (1.05, 1.30, 0.85, 1.15, 1.4, 0.95)[k], 0.45)
        sp = []
        while len(sp) < 1500:
            i = rng.choices(range(len(isl)), [min(a * b, 90) for _, _, a, b in isl])[0]
            x, y, a, b = isl[i]
            r, h = math.sqrt(rng.random()) * 0.98, rng.uniform(0, 6.283)
            px, py = x + math.cos(h) * r * a, y + math.sin(h) * r * b
            if abs(px) < 0.95 and py < 27 or (abs(px) < 4.3 and 24.2 < py < 33.5) or math.hypot(px + 2.3, py - 8.5) < 0.6:
                continue
            sp.append((px, py, -0.42, rng.uniform(0.75, 1.25), rng.uniform(0, 6.283)))
        W.scatter("marshgrass", t, sp)
    bark = D.mat("oakbark", (0.080, 0.070, 0.062), 0.95, (0.045, 0.040, 0.037), 6, 1.0)
    mm = W._translucent(D.mat("mossm", (0.215, 0.235, 0.200), 0.95, (0.150, 0.170, 0.150), 9))
    lf = W._translucent(D.mat("oakleafm", (0.045, 0.075, 0.032), 0.5, (0.070, 0.095, 0.040), 5))
    moss = [moss_mesh(rng, mm, drop=q) for q in (0.9, 1.3)]
    leaf = leaf_mesh(rng, lf)
    for x, y, s, side in ((-6.3, 14.5, 1.05, 0.1), (7.2, 27.5, 1.25, math.pi), (-7.5, 31, 1.3, 0.2), (-17, 40, 1.6, None), (17, 43, 1.5, None), (3, 60, 1.7, None), (-32, 58, 1.8, None), (36, 56, 1.8, None)):
        oak(x, y, -0.35, rng, (bark, leaf), moss, s, side)
    wd = D.mat("walkw", (0.150, 0.135, 0.118), 0.85, (0.085, 0.077, 0.068), 5, 0.7)
    for k in range(118):                                       # the walkway
        y = -4 + k * 0.243
        V.box("walk", (rng.uniform(-0.015, 0.015), y, 0.0 + rng.uniform(-0.006, 0.006)), (1.24, 0.215, 0.042), wd, 0.006, (0, rng.uniform(-0.012, 0.012), rng.uniform(-0.015, 0.015)))
    for s in (-1, 1):
        V.box("walkb", (s * 0.46, 10.3, -0.075), (0.09, 28.8, 0.10), wd, 0.006)
        for k in range(10):
            D.tube("walkp", [Vector((s * 0.60, -3.2 + 3.0 * k, -0.9)), Vector((s * 0.60 + rng.uniform(-0.02, 0.02), -3.2 + 3.0 * k, 0.2)), Vector((s * 0.60 + rng.uniform(-0.04, 0.04), -3.2 + 3.0 * k, rng.uniform(0.45, 0.8)))], 0.055, wd, None)
    return dict(bark=bark, moss=moss, leaf=leaf, grass=gr, wood=wd)


def bottle_tree(x, y, z, rng, bark, sc):
    """A bare crepe myrtle with cobalt bottles on its branch ends: they catch what comes in the night."""
    gl = bpy.data.materials.new("cobalt")
    gl.use_nodes = True
    b = gl.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.015, 0.060, 0.42, 1), 0.08
    b.inputs["Transmission Weight"].default_value, b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = 0.45, (0.02, 0.10, 0.75, 1), 0.16
    o = Vector((x, y, z))
    D.tube("btree", [o + Vector((0, 0, -0.2)), o + Vector((0.03, 0, 0.7)), o + Vector((-0.03, 0.02, 1.35))], 0.055, bark, None)
    for k in range(15):
        a, h = k * 2.4, 0.55 + 0.065 * k
        d = Vector((math.cos(a), math.sin(a), 0))
        p, e = o + Vector((0, 0, h)), o + Vector((0, 0, h)) + d * rng.uniform(0.42, 0.62) * (1.25 - 0.045 * k) + Vector((0, 0, rng.uniform(0.32, 0.50)))
        D.tube("btree", [p, (p + e) / 2 + d * 0.06 - Vector((0, 0, 0.03)), e], 0.013, bark, None)
        ax = ((e - p).normalized() + Vector((0, 0, 0.7))).normalized()
        u = ax.cross(Vector((1, 0, 0.1))).normalized()
        v = ax.cross(u)
        c = e - ax * 0.05
        D.loft("bottle", [[tuple(c + ax * zz + u * math.cos(t) * r + v * math.sin(t) * r) for t in [2 * math.pi * i / 20 for i in range(20)]] for zz, r in ((0, 0.013), (0.075, 0.014), (0.10, 0.022), (0.135, 0.035), (0.27, 0.036), (0.285, 0.030), (0.288, 0.002))], gl, None)


def house(y, rng, sc):
    """The cabin from outside: grey boards on brick piers, tin roof, blue door, blue shutters, one lamp."""
    wd = D.mat("m_board", (0.205, 0.200, 0.190), 0.9, (0.125, 0.122, 0.118), 3.2, 0.6)
    bl = D.mat("m_blue", BLUE, 0.7, BLUE2, 6, 0.4)
    tin = D.mat("m_tin", (0.155, 0.135, 0.120), 0.45, (0.20, 0.105, 0.060), 2.4, 0.5)
    tin.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.55
    br = D.mat("m_brick", (0.18, 0.085, 0.060), 0.95, (0.11, 0.055, 0.042), 7, 0.8)
    w, dp, z0, h = 5.6, 5.2, 0.62, 2.75
    for sx in (-1, 0, 1):
        for yy in (-1.7, 0.2, 2.6, 5.0):
            V.box("m_pier", (sx * 2.55, y + yy, 0.0), (0.42, 0.42, 1.2), br)
    V.box("m_deck", (0, y - 0.95, z0 - 0.04), (w + 0.3, 1.95, 0.08), wd)
    for k in range(18):
        zz = z0 + 0.075 + k * 0.155
        for a, b in (((-w / 2, -0.50), (0.50, w / 2)) if zz < z0 + 2.12 else ((-w / 2, w / 2),)):
            for (p, q) in ([(a, -2.02), (-1.18, b)] if a < -1 and z0 + 0.85 < zz < z0 + 2.0 and b < 0 else [(a, 1.18), (2.02, b)] if b > 1 and a > 0 and z0 + 0.85 < zz < z0 + 2.0 else [(a, b)]):
                V.box("m_lap", ((p + q) / 2, y + 0.012 * (k % 1), zz), (q - p, 0.05, 0.165), wd, 0.006, (0.10, 0, 0))
    for s in (-1, 1):
        V.box("m_side", (s * w / 2, y + dp / 2, z0 + h / 2), (0.08, dp, h), wd)
    V.box("m_back", (0, y + dp, z0 + h / 2), (w, 0.08, h), wd)
    V.box("m_wall", (0, y + 0.30, z0 + h / 2), (w, 0.02, h), D.mat("m_dark", (0.02, 0.018, 0.016), 1.0))
    glow = V.emit("m_glow", (1.0, 0.52, 0.18), 2.6)[0]
    for s in (-1, 1):                                          # two windows, shut, blue
        cx = s * 1.60
        V.box("m_pane", (cx, y + 0.04, z0 + 1.43), (0.84, 0.01, 1.14), glow if s > 0 else D.mat("m_dpane", (0.012, 0.016, 0.02), 0.08))
        for q, e in (((-0.44, 0), (0.09, 0.09, 1.30)), ((0.44, 0), (0.09, 0.09, 1.30)), ((0, 0.62), (0.96, 0.09, 0.10)), ((0, -0.62), (1.04, 0.13, 0.09)), ((0, 0.0), (0.84, 0.06, 0.06)), ((0, 0), (0.035, 0.05, 1.2))):
            V.box("m_wframe", (cx + q[0], y - 0.03, z0 + 1.43 + q[1]), e, bl, 0.006)
        for t in (-1, 1):
            V.box("m_shut", (cx + t * 0.72, y - 0.045, z0 + 1.43), (0.44, 0.035, 1.28), bl, 0.006)
            for j in range(9):
                V.box("m_louv", (cx + t * 0.72, y - 0.070, z0 + 0.92 + j * 0.128), (0.34, 0.018, 0.085), bl, 0.003, (0.5, 0, 0))
    for k in range(5):                                         # the blue door
        V.box("m_door", (-0.36 + 0.18 * k, y - 0.01, z0 + 1.03), (0.174, 0.045, 2.02), bl, 0.006)
    for zz in (0.45, 1.65):
        V.box("m_doorb", (0, y - 0.045, z0 + zz), (0.86, 0.03, 0.13), bl, 0.006)
    for s in (-1, 1):
        V.box("m_dframe", (s * 0.52, y - 0.03, z0 + 1.06), (0.10, 0.11, 2.14), bl, 0.006)
    V.box("m_dframe", (0, y - 0.03, z0 + 2.12), (1.16, 0.11, 0.11), bl, 0.006)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.026, location=(0.31, y - 0.075, z0 + 1.0))
    bpy.context.object.data.materials.append(tin)
    for x in (-2.75, -0.95, 0.95, 2.75):                       # porch posts and rail
        V.box("m_post", (x, y - 1.82, z0 + 1.15), (0.10, 0.10, 2.3), wd, 0.008)
    for s in (-1, 1):
        V.box("m_rail", (s * 1.85, y - 1.82, z0 + 0.82), (1.80, 0.07, 0.06), wd, 0.006)
        for k in range(11):
            V.box("m_bal", (s * 1.85 - 0.80 + 0.16 * k, y - 1.82, z0 + 0.42), (0.035, 0.035, 0.80), wd, 0.004)
    V.box("m_pceil", (0, y - 0.95, z0 + 2.36), (w + 0.2, 1.9, 0.04), bl)
    for k in range(3):
        V.box("m_step", (0, y - 2.05 - 0.28 * k, z0 - 0.16 - 0.19 * k), (1.30, 0.30, 0.05), wd, 0.006)
    for s in (0, 1):                                           # tin roof: porch slope and house slope
        def f(u, v, s=s):
            x = -w / 2 - 0.35 + (w + 0.7) * u
            r = 0.016 * np.abs(np.sin(x * 26)) ** 0.5
            return (x, y - 2.2 + 2.3 * v, z0 + 2.40 + 0.62 * v + r) if s == 0 else (x, y - 0.1 + 2.9 * v, z0 + 2.98 + 1.55 * v + r)
        V.grid("m_roof", 520, 14, f, tin)
    V.box("m_gable", (0, y + 0.05, z0 + 2.72), (w, 0.06, 0.6), wd)
    li = bpy.data.lights.new("porchlamp", "POINT")
    li.color, li.energy, li.shadow_soft_size = (1.0, 0.56, 0.24), 0, 0.06
    o = bpy.data.objects.new("porchlamp", li)
    o.location = (0.78, y - 0.35, z0 + 1.95)
    sc.collection.objects.link(o)
    D.loft("m_lamp", [[(0.78 + math.cos(t) * r, y - 0.16 + math.sin(t) * r, z0 + zz) for t in [2 * math.pi * i / 24 for i in range(24)]] for zz, r in ((1.82, 0.03), (1.84, 0.055), (1.97, 0.06), (2.02, 0.035), (2.05, 0.02))], V.emit("m_lampg", (1.0, 0.58, 0.24), 9)[0], None)
    return dict(light=li, floor=z0)


# ---------------------------------------------------------------- the bedroom
def room(X, rng, sc, mats):
    """4.2 x 5 m. The bed's head is against the near wall (-Y); window far left, door far right."""
    pw = D.mat("i_wall", (0.330, 0.345, 0.325), 0.9, (0.235, 0.250, 0.240), 2.2, 0.4)
    bl = D.mat("i_blue", BLUE, 0.65, BLUE2, 7, 0.45)
    fl = D.mat("i_floor", (0.185, 0.115, 0.070), 0.45, (0.110, 0.070, 0.045), 4, 0.5)
    wd = D.mat("i_wood", (0.150, 0.090, 0.052), 0.55, (0.090, 0.055, 0.034), 6, 0.4)
    ir = D.mat("i_iron", (0.060, 0.060, 0.062), 0.45, (0.10, 0.075, 0.060), 14, 0.4)
    ir.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.7
    x0, x1, y0, y1, H = -2.1, 2.1, -2.5, 2.5, 2.72
    wx, wz0, wz1, ww = -0.85, 0.86, 2.04, 0.45                # window: centre, sill, top, half width
    dx, dw, dh = 1.18, 0.45, 2.05                             # door
    for k in range(int((x1 - x0) / 0.15)):
        V.box("i_floorb", (X + x0 + 0.075 + 0.15 * k, 0, -0.03 + rng.uniform(-0.0015, 0.0015)), (0.146, 5.0, 0.06), fl, 0.003)
    n = 15
    bh = H / n
    for k in range(n):
        a, b = k * bh, (k + 1) * bh
        zz = (a + b) / 2
        cuts = []
        if zz > wz0 - 0.02 and zz < wz1 + 0.02:
            cuts.append((wx - ww, wx + ww))
        if zz < dh:
            cuts.append((dx - dw, dx + dw))
        p = x0
        for c in sorted(cuts) + [(x1, x1)]:
            if c[0] - p > 0.01:
                V.box("i_far", (X + (p + c[0]) / 2, y1 + 0.03, zz), (c[0] - p, 0.06, bh - 0.004), pw, 0.004)
            p = c[1]
        V.box("i_near", (X, y0 - 0.03, zz), (4.2, 0.06, bh - 0.004), pw, 0.004)
        for s, x in ((-1, x0), (1, x1)):
            V.box("i_side", (X + x + s * 0.03, 0, zz), (0.06, 5.0, bh - 0.004), pw, 0.004)
    for k in range(14):
        V.box("i_ceil", (X + x0 + 0.15 + 0.30 * k, 0, H + 0.02), (0.294, 5.0, 0.04), bl, 0.004)
    sh = D.mat("i_shell", (0.05, 0.048, 0.044), 1.0)           # a tight outer skin: no light through the seams
    for c, s in (((X + x0 - 0.10, 0, H / 2), (0.08, 5.5, H + 0.4)), ((X + x1 + 0.10, 0, H / 2), (0.08, 5.5, H + 0.4)), ((X, y0 - 0.10, H / 2), (4.5, 0.08, H + 0.4)), ((X, 0, H + 0.09), (4.5, 5.5, 0.08)), ((X, 0, -0.11), (4.5, 5.5, 0.08)),
                 ((X + (x0 - 0.1 + wx - ww) / 2, y1 + 0.085, H / 2), (wx - ww - x0 + 0.1, 0.03, H + 0.4)), ((X + (wx + ww + x1 + 0.1) / 2, y1 + 0.085, H / 2), (x1 + 0.1 - wx - ww, 0.03, H + 0.4)),
                 ((X + wx, y1 + 0.085, wz0 / 2 - 0.12), (2 * ww + 0.02, 0.03, wz0 + 0.2)), ((X + wx, y1 + 0.085, (wz1 + H + 0.2) / 2), (2 * ww + 0.02, 0.03, H + 0.2 - wz1))):
        V.box("i_shell", c, s, sh, 0.0)
    # the window: frame, both sashes pushed up, shutters folded back outside
    for s in (-1, 1):
        V.box("i_wframe", (X + wx + s * (ww + 0.045), y1 - 0.012, (wz0 + wz1) / 2), (0.11, 0.045, wz1 - wz0 + 0.02), bl, 0.006)
        V.box("i_wjamb", (X + wx + s * (ww - 0.008), y1 + 0.045, (wz0 + wz1) / 2), (0.018, 0.13, wz1 - wz0), bl, 0.003)
        V.box("i_shut", (X + wx + s * (ww + 0.24), y1 + 0.10, (wz0 + wz1) / 2), (0.44, 0.035, wz1 - wz0), bl, 0.006)
    V.box("i_wframe", (X + wx, y1 - 0.012, wz1 + 0.05), (2 * ww + 0.22, 0.05, 0.12), bl, 0.006)
    V.box("i_sill", (X + wx, y1 - 0.02, wz0 - 0.02), (2 * ww + 0.26, 0.17, 0.04), bl, 0.008)
    sm = (wz0 + wz1) / 2 + 0.06
    for q, e in (((0, sm), (2 * ww, 0.035, 0.05)), ((0, wz1 - 0.03), (2 * ww, 0.035, 0.05)), ((0, (sm + wz1) / 2), (0.028, 0.03, wz1 - sm)), ((-ww + 0.03, (sm + wz1) / 2), (0.045, 0.035, wz1 - sm)), ((ww - 0.03, (sm + wz1) / 2), (0.045, 0.035, wz1 - sm))):
        V.box("i_sash", (X + wx + q[0], y1 + 0.045, q[1]), e, bl, 0.004)
    # the door, blue, shut, with a plain iron latch
    for k in range(5):
        V.box("i_door", (X + dx - dw + 0.09 + 0.18 * k, y1 + 0.03, dh / 2), (0.175, 0.045, dh - 0.01), bl, 0.005)
    for zz in (0.42, 1.62):
        V.box("i_doorb", (X + dx, y1 - 0.004, zz), (2 * dw - 0.06, 0.028, 0.12), bl, 0.005)
    for s in (-1, 1):
        V.box("i_dframe", (X + dx + s * (dw + 0.05), y1 - 0.012, dh / 2 + 0.02), (0.11, 0.05, dh + 0.04), bl, 0.006)
    V.box("i_dframe", (X + dx, y1 - 0.012, dh + 0.06), (2 * dw + 0.21, 0.05, 0.12), bl, 0.006)
    V.box("i_latch", (X + dx - dw + 0.10, y1 - 0.022, 1.02), (0.035, 0.03, 0.17), ir, 0.004)
    D.tube("i_latch", [Vector((X + dx - dw + 0.10, y1 - 0.03, 0.97)), Vector((X + dx - dw + 0.10, y1 - 0.075, 1.0)), Vector((X + dx - dw + 0.10, y1 - 0.03, 1.07))], 0.007, ir, None)
    # curtains
    cu = W._translucent(D.mat("i_curtain", (0.55, 0.55, 0.50), 0.95, (0.42, 0.43, 0.40), 26, 0.2))
    cu.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.0
    cur = []
    for s in (-1, 1):
        def sheet(blow, ph, s=s):
            P = []
            for j in range(46):
                v = j / 45
                for i in range(40):
                    u = i / 39
                    x = wx + s * (ww + 0.13 - 0.44 * u * (1 - 0.35 * v))
                    y = y1 - 0.095 - 0.022 * math.sin(u * 22 + 0.7 * v) - blow * (v ** 1.7) * (0.35 + 0.65 * u) * (1 + 0.35 * math.sin(3 * v + ph + 2 * u))
                    z = wz1 + 0.14 - 1.42 * v + 0.30 * blow * v ** 2 * (0.4 + 0.6 * u)
                    P.append((X + x + 0.10 * s * blow * v * math.sin(ph + 2.2 * v), y, z))
            return P
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in sheet(0.05, 0)]
        for j in range(45):
            for i in range(39):
                bm.faces.new([vs[a] for a in (j * 40 + i, j * 40 + i + 1, j * 40 + i + 41, j * 40 + i + 40)])
        o = D.obj("i_curt", bm, cu)
        o.shape_key_add(name="Basis")
        for nm, b, ph in (("a", 0.42, 0.4), ("b", 0.30, 2.6)):
            k = o.shape_key_add(name=nm)
            for i, p in enumerate(sheet(b, ph)):
                k.data[i].co = p
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
        cur.append(o.data.shape_keys.key_blocks)
    D.tube("i_rod", [Vector((X + wx - 0.70, y1 - 0.095, wz1 + 0.155)), Vector((X + wx, y1 - 0.095, wz1 + 0.157)), Vector((X + wx + 0.70, y1 - 0.095, wz1 + 0.155))], 0.010, ir, None)
    # the iron bed
    B0, B1, bw, top = -2.40, -0.32, 0.66, 0.54
    for yy, hh in ((B0, 1.12), (B1, 0.80)):
        for s in (-1, 1):
            D.tube("i_bedpost", [Vector((X + s * bw, yy, 0)), Vector((X + s * bw, yy, hh / 2)), Vector((X + s * bw, yy, hh))], 0.019, ir, None)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.030, location=(X + s * bw, yy, hh + 0.02))
            bpy.context.object.data.materials.append(ir)
            bpy.context.object.name = "i_knob"
        D.tube("i_bedrail", [Vector((X - bw, yy, hh - 0.04)), Vector((X, yy, hh + 0.06)), Vector((X + bw, yy, hh - 0.04))], 0.014, ir, None)
        D.tube("i_bedrail", [Vector((X - bw, yy, 0.36)), Vector((X, yy, 0.36)), Vector((X + bw, yy, 0.36))], 0.013, ir, None)
        for k in range(7):
            q = -bw + 2 * bw * (k + 1) / 8
            D.tube("i_bedbar", [Vector((X + q, yy, 0.36)), Vector((X + q, yy, 0.5)), Vector((X + q, yy, hh - 0.04 + 0.10 * (1 - (q / bw) ** 2)))], 0.0075, ir, None)
    for s in (-1, 1):
        V.box("i_bedside", (X + s * bw, (B0 + B1) / 2, 0.36), (0.022, B1 - B0, 0.05), ir, 0.004)
    for k in range(9):
        V.box("i_slat", (X, B0 + 0.2 + 0.22 * k, 0.365), (2 * bw, 0.08, 0.018), wd, 0.003)
    tick = D.mat("i_tick", (0.42, 0.41, 0.37), 0.95, (0.30, 0.31, 0.31), 30, 0.3)
    V.box("i_matt", (X, (B0 + B1) / 2, 0.45), (2 * bw - 0.05, B1 - B0 - 0.06, 0.155), tick, 0.05)
    # a strip quilt over your legs
    cols = [(0.040, 0.075, 0.130), (0.42, 0.40, 0.35), (0.230, 0.050, 0.042), (0.105, 0.195, 0.215), (0.30, 0.205, 0.085), (0.060, 0.058, 0.070)]
    qm = [D.mat(f"i_quilt{k}", c, 0.98, tuple(q * 0.72 for q in c), 34, 0.6) for k, c in enumerate(cols)]

    def quilt(u, v):
        q = (u - 0.5) * 2
        yy = B1 + 0.03 - 1.42 * (1 - v)
        side = np.clip((np.abs(q) - 0.74) / 0.26, 0, 1)
        xx = np.sign(q) * np.minimum(np.abs(q) / 0.74, 1) * (bw + 0.012) + np.sign(q) * 0.030 * np.sin(side * 2.2) + 0.010 * np.sin(yy * 17) * side * np.sign(q)
        z = top + 0.028 - 0.36 * side ** 1.15 - 0.030 * np.clip((np.abs(q) - 0.60) / 0.14, 0, 1) ** 2 * (side <= 0)
        a = np.abs(xx) / bw
        leg = 0.095 * np.exp(-(np.maximum(0, np.abs(a - 0.20) - 0.05) / 0.17) ** 2) * (1 - 0.35 * v)
        foot = 0.080 * np.exp(-((a - 0.24) / 0.15) ** 2) * np.exp(-((v - 0.86) / 0.060) ** 2)
        wr = 0.007 * np.sin(yy * 23 + 6 * q) * np.cos(yy * 7) + 0.010 * V.nz(xx, yy, 5)
        puff = 0.0045 * (np.abs(np.sin(q * 25)) * np.abs(np.sin(yy * 25))) ** 0.4
        return X + xx, yy, z + (leg + foot + wr) * (side <= 0.02) + puff
    o = V.grid("i_quilt", 170, 190, quilt, qm[0])
    for m in qm[1:]:
        o.data.materials.append(m)
    r2 = random.Random(5)
    plan = {}
    for p in o.data.polygons:
        i, j = p.index % 169, p.index // 169
        c = i // 17
        key = (c, (j + 7 * c) // (11 + 4 * (c % 3)))
        if key not in plan:
            plan[key] = r2.choices(range(6), (4, 3, 3, 3, 2, 1))[0] if c % 2 else (0 if key[1] % 2 else 3)
        p.material_index = plan[key]
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    pl = D.mat("i_pillow", (0.52, 0.51, 0.47), 0.95, (0.42, 0.42, 0.40), 30, 0.3)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(X, B0 + 0.24, top + 0.06))
    q = bpy.context.object
    q.name, q.scale = "i_pillow", (0.34, 0.20, 0.085)
    q.data.materials.append(pl)
    # nightstand, oil lamp
    nx, ny = X + 1.02, -1.95
    V.box("i_stand", (nx, ny, 0.58), (0.42, 0.40, 0.03), wd, 0.006)
    V.box("i_standb", (nx, ny, 0.48), (0.36, 0.34, 0.14), wd, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            V.box("i_standl", (nx + sx * 0.17, ny + sy * 0.16, 0.28), (0.035, 0.035, 0.57), wd, 0.004)
    gl = bpy.data.materials.new("i_glass")
    gl.use_nodes = True
    b = gl.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value, b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value = 1.0, 0.03, 1.12
    ring = lambda prof: [[(nx - 0.05 + math.cos(t) * r, ny + math.sin(t) * r, zz) for t in [2 * math.pi * i / 40 for i in range(40)]] for zz, r in prof]    # noqa: E731
    bs = D.mat("i_lampb", (0.30, 0.20, 0.08), 0.35, (0.20, 0.13, 0.05), 8, 0.1)
    bs.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
    D.loft("i_lampbase", ring([(0.596, 0.062), (0.606, 0.062), (0.625, 0.024), (0.66, 0.020), (0.68, 0.052), (0.72, 0.060), (0.755, 0.044), (0.775, 0.022), (0.795, 0.026), (0.80, 0.004)]), bs, None)
    ch = D.loft("i_chimney", ring([(0.795, 0.024), (0.82, 0.034), (0.86, 0.041), (0.91, 0.032), (0.98, 0.022), (1.02, 0.021)]), gl, None, cap=False)
    if ch:
        ch.visible_shadow = False
    fm = V.emit("i_flame", (1.0, 0.55, 0.18), 26)[0]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=1, location=(nx - 0.05, ny, 0.845))
    flame = bpy.context.object
    flame.name, flame.scale = "i_flameo", (0.0085, 0.0085, 0.024)
    flame.data.materials.append(fm)
    flame.visible_shadow = False
    li = bpy.data.lights.new("bedlamp", "POINT")
    li.color, li.energy, li.shadow_soft_size = (1.0, 0.58, 0.26), 0, 0.05
    lo = bpy.data.objects.new("bedlamp", li)
    lo.location = (nx - 0.05, ny + 0.02, 0.90)
    sc.collection.objects.link(lo)
    fi = bpy.data.lights.new("nightfill", "AREA")
    fi.color, fi.size, fi.energy = (0.36, 0.56, 0.80), 2.2, 0
    fo = bpy.data.objects.new("nightfill", fi)
    fo.location, fo.rotation_euler = (X + 1.0, -1.2, H - 0.1), (0.25, 0.25, 0)
    sc.collection.objects.link(fo)
    si = bpy.data.lights.new("skyglow", "AREA")                # what the open window lets in
    si.shape, si.size, si.size_y, si.energy = "RECTANGLE", 0.8, 1.1, 0
    so = bpy.data.objects.new("skyglow", si)
    so.location, so.rotation_euler = (X + wx, y1 - 0.02, (wz0 + wz1) / 2), Vector((0.25, -1, -0.22)).to_track_quat("-Z", "Y").to_euler()
    so.visible_camera = False
    sc.collection.objects.link(so)
    # outside the window
    gr = mats["grass"]
    t = D.tuft(rng, gr[0], 46, 1.1, 0.45)
    sp = [(X + wx + rng.uniform(-14, 14), y1 + 2.4 + 40 * rng.random() ** 1.6, -0.95, rng.uniform(0.7, 1.15), rng.uniform(0, 6.28)) for _ in range(3200)]
    W.scatter("marshgrass", t, sp)
    V.grid("mudbank", 8, 8, lambda u, v: (X - 50 + 100 * u, y1 + 0.4 + 90 * v, -0.95 + 0 * u), D.mat("mud2", (0.05, 0.045, 0.036), 0.6))
    for px, py, s in ((-10.2, 14, 1.1), (6.8, 20, 1.4), (-17, 27, 1.5), (3.5, 48, 1.5)):
        oak(X + px, y1 + py, -0.95, rng, (mats["bark"], mats["leaf"]), mats["moss"], s)
    return dict(curtains=cur, lamp=li, flame=flame, fill=fi, sky=si, window=(X + wx, y1, (wz0 + wz1) / 2), sill=wz0, door=(X + dx, y1), quilt=quilt, bed=(B0, B1, bw, top), iron=ir, wood=wd)


def note(x, y, z, rot, paper=(0.60, 0.54, 0.42)):
    """The note on the bed, in a hurried hand."""
    global ink
    e = bpy.data.objects.new("note", None)
    e.location, e.rotation_euler = (x, y, z), rot
    bpy.context.scene.collection.objects.link(e)
    pm = D.mat("n_paper", paper, 0.95, tuple(c * 0.82 for c in paper), 9, 0.15)
    zf = lambda u, v: 0.006 * np.sin(u * 3.0) + 0.008 * (u - 0.5) ** 2 * 4 + 0.003 * np.abs(v - 0.5)    # noqa: E731
    o = V.grid("n_sheet", 40, 50, lambda u, v: ((u - 0.5) * 0.200, (v - 0.5) * 0.262, zf(u, v)), pm)
    o.parent = e
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0006
    ink = D.mat("n_ink", (0.012, 0.016, 0.030), 0.7)
    f = bpy.data.fonts.load(str(__import__("pathlib").Path(__file__).resolve().parents[2] / "assets/fonts/Lora-MediumItalic.ttf"))
    r = random.Random(6)
    for ln, (tx, yy) in enumerate((("The blue keeps", 0.090), ("her out.", 0.048), ("Never leave a", -0.006), ("window open.", -0.048))):
        x_ = -0.082
        for ch in tx:
            if ch == " ":
                x_ += 0.0095
                continue
            c = bpy.data.curves.new("n_let", "FONT")
            c.body, c.font, c.size, c.shear, c.offset, c.extrude = ch, f, 0.0255 * r.uniform(0.94, 1.07), 0.22, 0.00012, 0.0
            c.materials.append(ink)
            q = bpy.data.objects.new("n_let", c)
            u = (x_ + 0.10) / 0.20
            q.location = (x_, yy + r.uniform(-0.0012, 0.0012) + 0.004 * u, float(zf(u, yy / 0.262 + 0.5)) + 0.0012)
            q.rotation_euler = (0, 0, r.uniform(-0.05, 0.06))
            q.parent = e
            bpy.context.scene.collection.objects.link(q)
            bpy.context.view_layer.update()
            x_ += q.dimensions.x + 0.0016
    return e


# ---------------------------------------------------------------- the broom
LEN = 0.36


def straw_mesh(rng, m, L_=LEN, r=0.0021, bow=0.012):
    """One dry straw along +X with a node and a slight bend."""
    rows, bend = [], rng.uniform(-bow, bow)
    for j in range(13):
        u = j / 12
        rr = r * (1 - 0.25 * u) * (1.35 if j == 5 else 1)
        rows.append([(L_ * u, bend * math.sin(math.pi * u) + math.cos(t) * rr, 0.004 * math.sin(math.pi * u) * rng.uniform(0, 1) + math.sin(t) * rr) for t in [2 * math.pi * i / 6 for i in range(6)]])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in q] for q in rows]
    for a, b in zip(vs, vs[1:]):
        for i in range(6):
            bm.faces.new((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]))
    bm.faces.new(vs[0][::-1]), bm.faces.new(vs[-1])
    me = bpy.data.meshes.new("straw")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return me


def strawmats():
    return [D.mat(f"straw{k}", c, 0.6, tuple(q * 0.7 for q in c), 20) for k, c in enumerate(((0.52, 0.37, 0.155), (0.44, 0.29, 0.11), (0.60, 0.45, 0.21)))]


def broom(name, rng, mats, full=True):
    """Handle along -X, head at the origin, straws to +X; it lies flat. Returns the empty."""
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    wd = D.mat("b_handle", (0.235, 0.150, 0.080), 0.6, (0.155, 0.098, 0.055), 10, 0.3)
    red = D.mat("b_twine", (0.32, 0.055, 0.040), 0.9, (0.20, 0.035, 0.028), 60, 0.6)
    D.tube("b_stick", [Vector((-1.12, 0, 0.0)), Vector((-0.55, 0.006, 0.002)), Vector((0.06, 0, 0))], 0.0135, wd, e)
    for a, r in (((-0.045, 0.024), (-0.020, 0.029), (0.010, 0.034), (0.075, 0.037)) if full else ((-0.045, 0.0168), (-0.020, 0.0172), (0.010, 0.0176), (0.050, 0.0180))):
        D.loft("b_bind", [[(a + zz, math.cos(t) * q, math.sin(t) * q * 0.72) for t in [2 * math.pi * i / 30 for i in range(30)]] for zz, q in ((-0.007, r * 0.86), (-0.004, r), (0.0, r * 1.05), (0.004, r), (0.007, r * 0.86))], red, e, cap=False)
    if full:
        ls = [rng.uniform(0.30, 0.42) for i in range(40)]
        ms = [straw_mesh(rng, mats[i % 3], q) for i, q in enumerate(ls)]
        for i in range(330):
            a, k = rng.uniform(0, 6.283), math.sqrt(rng.random())
            sp = 0.034 * k
            o = bpy.data.objects.new("b_straw", ms[i % 40])
            o.parent = e
            o.location = (-0.05 + rng.uniform(-0.02, 0.02), math.cos(a) * sp, math.sin(a) * sp * 0.72)
            z0 = o.location.z
            sl = max(math.sin(a) * k * 0.10 - 0.02, (-0.0245 + 0.008 - z0) / ls[i % 40] if z0 < 0 else (-0.0245 - z0) / ls[i % 40])      # pressed flat underneath: it lies on a floor
            sl, roll = max(sl, (-0.0165 - z0) / ls[i % 40]), rng.uniform(0, 6.28)
            o.rotation_euler = (roll, -sl, math.cos(a) * k * 0.34 + rng.uniform(-0.02, 0.02))
            bpy.context.scene.collection.objects.link(o)
    else:                                                      # only the cut core is left
        for i in range(16):
            o = bpy.data.objects.new("b_stub", straw_mesh(rng, mats[i % 3], rng.uniform(0.03, 0.09), 0.0019))
            o.parent = e
            a, k = rng.uniform(0, 6.283), math.sqrt(rng.random())
            o.location, o.rotation_euler = (0.055, math.cos(a) * 0.017 * k, math.sin(a) * 0.012 * k), (0, 0, rng.uniform(-0.1, 0.1))
            bpy.context.scene.collection.objects.link(o)
    return e

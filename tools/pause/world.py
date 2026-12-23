"""Building blocks of the pause game: glossy toy-like slabs in the sky, doors, a screen, your two arms, and Blip.

Everything is our own: no studs, no grass cubes, no borrowed characters. One unit is a metre, you run towards +Y.
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector as V3

ROOT = Path(__file__).resolve().parents[2]
FONT = str(ROOT / "assets/fonts/Inter-Black.otf")
tr = Matrix.Translation
rot = Matrix.Rotation
_mesh = {}
AIR = {}


def srgb(h):
    """'#ff8800' -> linear rgb."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def air_group():
    """Shared by all materials: far things melt into the colour of the sky behind them."""
    g = bpy.data.node_groups.new("air", "ShaderNodeTree")
    g.interface.new_socket("in", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("out", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, l = g.nodes, g.links
    a, z = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    cam, mr, mix, em = n.new("ShaderNodeCameraData"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeEmission")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = 18, 150, 0.9
    l.new(cam.outputs["View Distance"], mr.inputs["Value"]), l.new(mr.outputs[0], mix.inputs[0])
    l.new(a.outputs[0], mix.inputs[1]), l.new(em.outputs[0], mix.inputs[2]), l.new(mix.outputs[0], z.inputs[0])
    AIR.update(group=g, col=em.inputs["Color"], near=mr.inputs["From Min"], far=mr.inputs["From Max"])
    return g


def mat(name, col, rough=0.35, coat=0.5, metal=0.0, emit=0.0, obj=False, alpha=1.0):
    """obj=True: the object's own colour is used, and its alpha is how strongly it glows."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b, out = n["Principled BSDF"], n["Material Output"]
    c = srgb(col) if isinstance(col, str) else col
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = coat, 0.12
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*c, 1), emit
    b.inputs["Alpha"].default_value = alpha
    if obj:
        o = n.new("ShaderNodeObjectInfo")
        l.new(o.outputs["Color"], b.inputs["Base Color"]), l.new(o.outputs["Color"], b.inputs["Emission Color"]), l.new(o.outputs["Alpha"], b.inputs["Emission Strength"])
    g = n.new("ShaderNodeGroup")
    g.node_tree = AIR["group"]
    l.new(b.outputs[0], g.inputs[0]), l.new(g.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def slab(w, d, h, r=0.06, seg=3):
    """A box with round edges, its top at z = 0."""
    k = ("slab", round(w, 3), round(d, 3), round(h, 3), r, seg)
    if k not in _mesh:
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1)
        bmesh.ops.scale(b, vec=(w, d, h), verts=b.verts)
        bmesh.ops.bevel(b, geom=b.edges[:], offset=min(r, 0.45 * min(w, d, h)), segments=seg, profile=0.6, affect="EDGES")
        bmesh.ops.translate(b, vec=(0, 0, -h / 2), verts=b.verts)
        me = bpy.data.meshes.new("slab")
        b.to_mesh(me), b.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        _mesh[k] = me
    return _mesh[k]


def poly(name, pts, depth, r=0.02):
    """A flat shape in the XZ plane, pushed out towards -Y, with a soft edge."""
    b = bmesh.new()
    f = b.faces.new([b.verts.new((x, 0, z)) for x, z in pts])
    e = bmesh.ops.extrude_face_region(b, geom=[f])
    bmesh.ops.translate(b, vec=(0, -depth, 0), verts=[v for v in e["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    front = [q for q in b.edges if all(abs(v.co.y + depth) < 1e-6 for v in q.verts)]
    bmesh.ops.bevel(b, geom=front, offset=r, segments=2, affect="EDGES")
    me = bpy.data.meshes.new(name)
    b.to_mesh(me), b.free()
    return me


def shape(kind, s=0.4):
    c = lambda n, a0=0.0, q=1.0: [(q * s * math.cos(a0 + 2 * math.pi * k / n), q * s * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]    # noqa: E731
    if kind == "circle":
        return c(40)
    if kind == "triangle":
        return [(x, z - 0.10 * s) for x, z in c(3, math.pi / 2, 1.16)]
    if kind == "square":
        return c(4, math.pi / 4, 1.22)
    if kind == "star":
        return [((1.12 if k % 2 == 0 else 0.50) * s * math.cos(math.pi / 2 + math.pi * k / 5), (1.12 if k % 2 == 0 else 0.50) * s * math.sin(math.pi / 2 + math.pi * k / 5)) for k in range(10)]
    if kind == "bolt":
        return [(x * s, z * s) for x, z in ((0.28, 1.12), (-0.66, -0.12), (-0.08, -0.12), (-0.30, -1.12), (0.68, 0.24), (0.08, 0.24))]
    if kind == "moon":                                          # a crescent: outer arc, then back along the inner one
        a = [(math.cos(q), math.sin(q)) for q in [math.radians(48 + 264 * k / 22) for k in range(23)]]
        b = [(0.42 + 0.80 * math.cos(q), 0.80 * math.sin(q)) for q in [math.radians(281 - 202 * k / 18) for k in range(19)]]
        return [(1.08 * s * (x + 0.10), 1.08 * s * z) for x, z in a + b]
    if kind == "cross":
        a = 0.24 * s
        p = [(a, s), (a, a), (s, a), (s, -a), (a, -a), (a, -s), (-a, -s), (-a, -a), (-s, -a), (-s, a), (-a, a), (-a, s)]
        q = math.pi / 4
        return [(x * math.cos(q) - z * math.sin(q), x * math.sin(q) + z * math.cos(q)) for x, z in p][::-1]
    raise KeyError(kind)


class Kit:
    """Creates objects and keeps them in named rooms, so that only the room you are in is drawn."""

    def __init__(self, sc):
        self.sc, self.rooms, self.cur = sc, {}, None

    def add(self, me, m, parent=None, at=(0, 0, 0), name=None, color=None):
        o = bpy.data.objects.new(name or me.name, me)
        if m is not None:
            if me.materials and me.materials[0] is not m or not me.materials:
                if me.users > 1 and me.materials:
                    o.data = me = me.copy()
                    me.materials.clear()
                me.materials.append(m)
        o.parent, o.location = parent, at
        if color:
            o.color = color
        self.sc.collection.objects.link(o)
        self.rooms.setdefault(self.cur, []).append(o)
        return o

    def empty(self, at=(0, 0, 0), parent=None, name="grp"):
        o = bpy.data.objects.new(name, None)
        o.location, o.parent = at, parent
        self.sc.collection.objects.link(o)
        return o

    def text(self, body, size, m, at, parent=None, depth=0.02, rx=math.pi / 2):
        cu = bpy.data.curves.new("txt", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, depth, "CENTER", "CENTER"
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
        o = bpy.data.objects.new("txt", cu)
        cu.materials.append(m)
        o.parent, o.location, o.rotation_euler = parent, at, (rx, 0, 0)
        self.sc.collection.objects.link(o)
        self.rooms.setdefault(self.cur, []).append(o)
        return o

    def show(self, name):
        for k, v in self.rooms.items():
            for o in v:
                h = not (k == name or k is None)
                if o.hide_render != h:
                    o.hide_render = h


def step(K, w, d, h, body, cap, at, parent=None, r=0.07):
    """A platform: dark body, lighter cap that stands out over it."""
    g = K.empty(at, parent)
    K.add(slab(w - 0.16, d - 0.16, h, 0.10), body, g, (0, 0, -0.17))
    K.add(slab(w, d, 0.24, r), cap, g)
    return g


def cloud(K, rng, m, at, s=1.0, n=9):
    g = K.empty(at)
    for _ in range(n):
        a = s * rng.uniform(0.7, 2.1)
        o = K.add(slab(1, 1, 1, 0.13, 2), m, g, (s * rng.gauss(0, 2.3), s * rng.gauss(0, 1.3), s * rng.uniform(-0.4, 0.9)))
        o.scale = (a * rng.uniform(0.9, 1.7), a, a * rng.uniform(0.6, 0.95))
    return g


class Door:
    """Frame, leaf on a hinge, and whatever stands behind it. .open(0..1). The leaf is hinged on the left and opens away from you."""

    def __init__(self, K, at, frame, leaf, dark, w=1.5, h=2.6, parent=None, z=1):
        self.g = g = K.empty(at, parent)
        g.scale.z = z
        t = 0.20
        K.add(slab(t, 0.46, h + t, 0.05), frame, g, (-w / 2 - t / 2, 0, h + t)), K.add(slab(t, 0.46, h + t, 0.05), frame, g, (w / 2 + t / 2, 0, h + t))
        K.add(slab(w + 2 * t + 0.10, 0.52, t, 0.05), frame, g, (0, 0, h + t))
        self.back = K.add(slab(w, 0.05, h, 0.01, 1), dark, g, (0, 0.62, h))
        for s in (-1, 1):
            K.add(slab(0.05, 0.62, h, 0.01, 1), dark, g, (s * w / 2, 0.32, h))
        K.add(slab(w, 0.62, 0.05, 0.01, 1), dark, g, (0, 0.32, h))
        self.hinge = K.empty((-w / 2 + 0.02, -0.02, 0), g)
        self.leaf = K.add(slab(w - 0.05, 0.13, h - 0.05, 0.045), leaf, self.hinge, (w / 2 - 0.02, 0, h - 0.02))
        for zz, hh in ((h - 0.24, 1.36), (h - 1.80, 0.56)):
            K.add(slab(w - 0.42, 0.05, hh, 0.02), leaf, self.hinge, (w / 2 - 0.02, -0.066, zz))
        K.add(slab(0.15, 0.17, 0.15, 0.06), frame, self.hinge, (w - 0.24, -0.15, 1.18))
        self.w, self.h = w, h

    def open(self, k):
        self.hinge.rotation_euler = (0, 0, 1.95 * k)


class Arm:
    """One of your arms: sleeve, cuff, a block hand with one block of fingers and a thumb. +Y is where the fingers point, -Z the palm."""

    def __init__(self, K, side, sleeve, cuff, glove):
        self.g = g = K.empty(name="arm")
        self.side = side
        K.add(slab(0.135, 0.52, 0.125, 0.05), sleeve, g, (0, -0.36, 0.0625))
        K.add(slab(0.150, 0.065, 0.140, 0.028), cuff, g, (0, -0.105, 0.070))
        K.add(slab(0.118, 0.150, 0.070, 0.028), glove, g, (0, 0.000, 0.035))
        self.f = K.empty((0, 0.066, 0), g)
        self.f2 = K.empty((0, 0.062, 0), self.f)                # second joint
        for k in range(3):                                      # three broad fingers
            K.add(slab(0.0375, 0.082, 0.056, 0.018), glove, self.f, ((k - 1) * 0.0395, 0.030, 0.028))
            K.add(slab(0.0365, 0.070, 0.053, 0.020), glove, self.f2, ((k - 1) * 0.0395, 0.026, 0.0265))
        self.th = K.empty((-side * 0.060, -0.020, 0), g)
        K.add(slab(0.040, 0.100, 0.046, 0.018), glove, self.th, (0, 0.040, 0.023))

    def place(self, M, curl=0.3, thumb=0.6):
        self.g.matrix_world = M
        self.f.rotation_euler = (-curl * 1.45, 0, 0)
        self.f2.rotation_euler = (-curl * 1.60, 0, 0)
        self.th.rotation_euler = (-0.2, 0, self.side * thumb)


class Blip:
    """The one who is always there: a small matt black cube with two white eyes and a yellow cube on its head."""

    def __init__(self, K, m, up=1):
        self.g = K.empty(name="blip")
        self.b = K.empty((0, 0, 0), self.g)
        K.add(slab(0.44, 0.44, 0.42, 0.085, 4), m["ink"], self.b, (0, 0, 0.42))
        self.e = [K.add(slab(0.085, 0.03, 0.150, 0.03), m["eye"], self.b, (s * 0.092, -0.222, 0.325)) for s in (-1, 1)]
        K.add(slab(0.115, 0.115, 0.115, 0.03), m["gold"], self.b, (0.0, 0, 0.555))
        self.up = up

    def pose(self, at, yaw=0.0, s=1.0, blink=0.0, squash=0.0, look=(0, 0), roll=0.0):
        self.g.matrix_world = tr(at) @ rot(yaw, 4, "Z") @ rot(roll, 4, "Y") @ Matrix.Diagonal((s, s, s * self.up, 1))
        self.b.scale = (1 + 0.35 * squash, 1 + 0.35 * squash, 1 - 0.6 * squash)
        for k, e in enumerate(self.e):
            e.scale = (1, 1, max(0.08, 1 - blink))
            e.location = ((-1, 1)[k] * 0.092 + 0.035 * look[0], -0.222, 0.325 - 0.075 * blink + 0.03 * look[1])


def sky(sc):
    """Two-colour sky with a brighter band at the horizon and a big soft sun. .set(top, mid, low, strength)"""
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    tc, sp, rp, bg = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB"), n["Background"]
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1, 1
    l.new(tc.outputs["Generated"], sp.inputs[0]), l.new(sp.outputs["Z"], mr.inputs["Value"]), l.new(mr.outputs[0], rp.inputs[0]), l.new(rp.outputs[0], bg.inputs["Color"])
    e = rp.color_ramp.elements
    e[0].position, e[1].position = 0.30, 0.50
    for p in (0.62, 0.86):
        e.new(p)

    def put(low, hor, mid, top, k):
        for q, c in zip(e, (low, hor, mid, top)):
            q.color = (*srgb(c), 1)
        bg.inputs["Strength"].default_value = k
        AIR["col"].default_value = (*srgb(hor), 1)
    return put

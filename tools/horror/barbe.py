"""A big quiet house that belongs to a man with a blue-black beard. The hall with six tall doors and one small one, the room behind the
small one, a room for clocks, a swimming pool in the cellar, a sink; his keys; him; and everybody who has looked after the house before.
The only red thing in the film is one drop."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import breizh as BZ
import car as K
import den as DN
import detail as D
import eire as E
import hag as H
import rider as R
import station as Q
import timber as TI
import village as V

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
W, HT, Y0, YE, YR, HR = 1.15, 2.90, -3.20, 5.40, 7.70, 2.20     # hall: half width, height, front door, small door; the room behind: its far wall, its height
KH = Vector((0.225, YE, 0.70))                                  # the keyhole
CX, PX, SX = 40.0, 80.0, 120.0                                  # clocks, pool, sink
SIDE, SCO = (-0.55, 1.25, 3.05), (0.35, 2.15, 3.95)             # doors and lamps along the hall
HZ = 1.80                                                       # the hooks
NAMES = ("ANA", "PAUL", "RUTH", "IVO", "MEG", "JOE", "SAM")
HOOK = [Vector((-0.81 + 0.27 * i, YR - 0.075, HZ)) for i in range(7)]


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


def show(obs, on):
    for o in obs:
        o.hide_render = o.hide_viewport = not on


bx = Q.bx


def lathe(name, prof, m, par=None, at=(0, 0, 0), n=40, cap=True):
    """prof: (radius, z)."""
    return D.loft(name, [[(at[0] + C(a) * r, at[1] + S(a) * r, at[2] + z) for a in [2 * PI * i / n for i in range(n)]] for r, z in prof], m, par, cap=cap)


def flat(name, outer, inner, depth, m, par=None, y=0.0, bevel=0.0):
    """An upright plate cut out of a drawing (x, z), with holes. Its middle is at y."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", depth / 2 - bevel, bevel, 2
    for pts in (outer, *inner):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (x, z) in zip(sp.points, pts):
            p.co = (x, z, 0, 1)
        sp.use_cyclic_u = True
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler, o.parent = (0, y, 0), (PI / 2, 0, 0), par
    bpy.context.scene.collection.objects.link(o)
    return o


def arch(w, h, z0=0.0, n=24):
    """The outline of an arched door: half width, height."""
    r = w * 0.62
    return [(-w, z0), (w, z0)] + [(C(a) * w, h - r + S(a) * r) for a in [PI * i / n for i in range(n + 1)]]


def keyhole(cx, cz, k=1.0, n=22):
    r, w0, w1, h = 0.0085 * k, 0.0036 * k, 0.0068 * k, 0.030 * k
    a0 = math.asin(w0 / r)
    return [(cx + S(PI - a0 - (2 * PI - 2 * a0) * i / n) * r, cz + C(PI - a0 - (2 * PI - 2 * a0) * i / n) * r) for i in range(n + 1)] + [(cx - w1, cz - h), (cx + w1, cz - h)]


# ---------------------------------------------------------------- materials
def _translucent(name, col):
    """Frosted glass at night: whoever stands behind it is a shadow."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mx, a, b, no, bp, tc = (nt.nodes.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTranslucent", "BsdfGlossy", "TexNoise", "Bump", "TexCoord"))
    a.inputs[0].default_value, b.inputs[0].default_value = (*col, 1), (0.5, 0.55, 0.6, 1)
    b.inputs["Roughness"].default_value, mx.inputs[0].default_value = 0.25, 0.10
    no.inputs["Scale"].default_value, bp.inputs["Strength"].default_value = 60, 0.35
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], bp.inputs["Height"]), nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.links.new(a.outputs[0], mx.inputs[1]), nt.links.new(b.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs[0])
    return m


def damask(name, a, b, gold, size=0.17, up="Z"):
    """Heavy old wallpaper: long pointed medallions with a thin gold line round them, two tones apart."""
    m = D.mat(name, a, 0.75)
    nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N = lambda k, op=None: (lambda q: (setattr(q, "operation", op) if op else None, q)[1])(nt.nodes.new(k))    # noqa: E731
    tc, sx = next(n for n in nt.nodes if n.type == "TEX_COORD"), N("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sx.inputs[0])
    if up == "Z":
        ad = N("ShaderNodeMath", "ADD")
        nt.links.new(sx.outputs["X"], ad.inputs[0]), nt.links.new(sx.outputs["Y"], ad.inputs[1])
        us, vs = ad.outputs[0], sx.outputs["Z"]
    else:
        us, vs = sx.outputs["X"], sx.outputs["Y"]

    def cosine(src, k):
        mu, co = N("ShaderNodeMath", "MULTIPLY"), N("ShaderNodeMath", "COSINE")
        mu.inputs[1].default_value = k
        nt.links.new(src, mu.inputs[0]), nt.links.new(mu.outputs[0], co.inputs[0])
        return co.outputs[0]

    def times(p, q, k=1.0):
        x, y = N("ShaderNodeMath", "MULTIPLY"), N("ShaderNodeMath", "MULTIPLY")
        nt.links.new(p, x.inputs[0]), nt.links.new(q, x.inputs[1]), nt.links.new(x.outputs[0], y.inputs[0])
        y.inputs[1].default_value = k
        return y.outputs[0]
    k = PI / size
    p, q = times(cosine(us, k), cosine(vs, k * 0.56)), times(cosine(us, 3 * k), cosine(vs, k * 0.56 * 3), 0.16)
    su, ab, rp = N("ShaderNodeMath", "ADD"), N("ShaderNodeMath", "ABSOLUTE"), N("ShaderNodeValToRGB")
    nt.links.new(p, su.inputs[0]), nt.links.new(q, su.inputs[1]), nt.links.new(su.outputs[0], ab.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (*a, 1), 1.0, (*gold, 1)
    for pos, c in ((0.26, a), (0.28, b), (0.44, b), (0.455, gold), (0.49, gold), (0.505, a), (0.76, a), (0.78, b), (0.93, b), (0.945, gold)):
        e.new(pos).color = (*c, 1)
    nt.links.new(ab.outputs[0], rp.inputs[0]), nt.links.new(rp.outputs[0], bs.inputs["Base Color"])
    return m


def _marble(name, a, b, scale=2.2):
    m = Q.gloss(D.mat(name, a, 0.12, b, scale), 0.12, 0.5)
    for n in m.node_tree.nodes:
        if n.type == "TEX_NOISE":
            n.inputs["Distortion"].default_value, n.inputs["Detail"].default_value = 2.4, 9
    return m


def mats():
    m = TI.mats()
    g, wood, me = Q.gloss, E._straw, BI._metal
    m.update(
        paper=damask("a_paper", (0.030, 0.088, 0.112), (0.050, 0.134, 0.160), (0.300, 0.215, 0.085)), papery=damask("a_papery", (0.030, 0.088, 0.112), (0.050, 0.134, 0.160), (0.300, 0.215, 0.085), up="Y"), panel=g(D.mat("a_panel", (0.022, 0.046, 0.074), 0.35, (0.016, 0.035, 0.058), 3, 0.05), 0.33, 0.4), ceil=D.mat("a_ceil", (0.34, 0.33, 0.30), 0.95, (0.28, 0.27, 0.245), 6, 0.1),
        floor=g(wood("a_floor", (0.120, 0.062, 0.030), (0.055, 0.028, 0.014), (26.0, 1.4, 26.0)), 0.20, 0.5), gap=D.mat("a_gap", (0.010, 0.006, 0.004), 0.9), door=g(wood("a_door", (0.150, 0.074, 0.034), (0.075, 0.036, 0.017), (30.0, 30.0, 1.6)), 0.26, 0.45),
        brass=me(D.mat("a_brass", (0.62, 0.42, 0.15), 0.26, (0.46, 0.29, 0.095), 14, 0.05), 0.95) or None, runner=D.mat("a_runner", (0.022, 0.032, 0.075), 1.0, (0.014, 0.021, 0.052), 90, 0.5), stripe=D.mat("a_stripe", (0.42, 0.29, 0.095), 1.0, (0.33, 0.22, 0.07), 90, 0.5),
        blue=g(D.mat("a_blue", (0.038, 0.092, 0.265), 0.36, (0.026, 0.064, 0.195), 9, 0.06), 0.36, 0.45), iron=D.mat("a_iron", (0.060, 0.058, 0.060), 0.42, (0.026, 0.025, 0.028), 30, 0.35), plaster=D.mat("a_plaster", (0.215, 0.195, 0.165), 0.98, (0.105, 0.094, 0.080), 1.6, 0.5),
        board=wood("a_board", (0.170, 0.098, 0.050), (0.085, 0.046, 0.022), (1.6, 30.0, 30.0)), cardb=D.mat("a_card", (0.62, 0.56, 0.42), 0.9, (0.53, 0.47, 0.34), 40, 0.1), inkb=D.mat("a_ink", (0.012, 0.012, 0.020), 0.8),
        velvet=D.mat("a_velvet", (0.105, 0.100, 0.108), 0.92, (0.072, 0.068, 0.076), 90, 0.25), bbeard=g(D.mat("a_beard", (0.017, 0.044, 0.125), 0.40, (0.007, 0.017, 0.055), 60), 0.40, 0.6), hairh=g(D.mat("a_hairh", (0.050, 0.042, 0.042), 0.42, (0.020, 0.016, 0.018), 60), 0.42, 0.55), trous=D.mat("a_trous", (0.030, 0.030, 0.034), 0.95, (0.020, 0.020, 0.023), 130, 0.3),
        drop=g(D.mat("a_drop", (0.62, 0.006, 0.010), 0.16, (0.48, 0.003, 0.006), 40), 0.15, 0.6), me=D.mat("a_me", (0.62, 0.43, 0.34), 0.5, (0.54, 0.35, 0.27), 60, 0.2), men=g(D.mat("a_men", (0.62, 0.45, 0.38), 0.3), 0.3), jumper=D.mat("a_jumper", (0.36, 0.34, 0.29), 1.0, (0.27, 0.25, 0.21), 130, 0.9),
        marble=_marble("a_marble", (0.60, 0.59, 0.56), (0.23, 0.24, 0.26)), basin=g(D.mat("a_basin", (0.74, 0.73, 0.70), 0.10), 0.08, 0.6), sponge=D.mat("a_sponge", (0.62, 0.50, 0.22), 1.0, (0.50, 0.39, 0.15), 260, 0.45), suds=g(D.mat("a_suds", (0.86, 0.88, 0.88), 0.25), 0.2, 0.7),
        tile=Q.tiles("a_tile", (0.10, 0.235, 0.255), (0.075, 0.190, 0.215), 0.12, 0.16), tilew=Q.tiles("a_tilew", (0.40, 0.42, 0.40), (0.34, 0.365, 0.355), 0.16, 0.18), rubber=g(D.mat("a_rubber", (0.70, 0.70, 0.66), 0.3), 0.3, 0.5), rubber2=g(D.mat("a_rubber2", (0.040, 0.110, 0.300), 0.3), 0.3, 0.5),
        dial=g(D.mat("a_dial", (0.70, 0.66, 0.55), 0.3, (0.60, 0.55, 0.44), 6), 0.28, 0.4), ink=D.mat("a_ink2", (0.012, 0.010, 0.010), 0.6), oak=g(wood("a_oak", (0.130, 0.066, 0.032), (0.066, 0.032, 0.016), (30.0, 30.0, 1.6)), 0.28, 0.4), oakd=g(wood("a_oakd", (0.075, 0.036, 0.018), (0.036, 0.018, 0.010), (1.6, 30.0, 30.0)), 0.25, 0.4),
        plate=D.mat("a_plate", (0.30, 0.26, 0.20), 0.4), black=D.mat("a_black", (0.003, 0.003, 0.004), 1.0), frost=_translucent("a_frost", (0.72, 0.80, 0.90)),
        rain=g(D.mat("a_rain", (0.60, 0.42, 0.060), 0.45, (0.50, 0.34, 0.045), 6, 0.1), 0.42, 0.45), blondh=D.mat("a_blond", (0.300, 0.170, 0.070), 0.45, (0.190, 0.100, 0.038), 90), darkh=D.mat("a_darkh", (0.035, 0.022, 0.016), 0.45, (0.018, 0.012, 0.009), 90), greyh=D.mat("a_greyh", (0.40, 0.39, 0.37), 0.5, (0.26, 0.25, 0.24), 90),
        d1=D.mat("a_d1", (0.110, 0.130, 0.110), 0.95, (0.080, 0.096, 0.080), 40, 0.3), d2=D.mat("a_d2", (0.150, 0.135, 0.165), 0.95, (0.112, 0.100, 0.125), 40, 0.3), d3=D.mat("a_d3", (0.190, 0.165, 0.120), 0.95, (0.145, 0.125, 0.090), 40, 0.3), d4=D.mat("a_d4", (0.090, 0.120, 0.160), 0.95, (0.066, 0.090, 0.122), 40, 0.3))
    m["brass"] = bpy.data.materials["a_brass"]
    m["keym"] = [q for k, (a, b, r) in enumerate((((0.70, 0.50, 0.21), (0.46, 0.30, 0.12), 0.32), ((0.50, 0.49, 0.47), (0.30, 0.29, 0.28), 0.36), ((0.56, 0.32, 0.17), (0.34, 0.18, 0.09), 0.38))) for q in [D.mat(f"a_key{k}", a, r, b, 40, 0.15)] if me(q, 0.55) or True]
    m["smallm"] = D.mat("a_small", (0.62, 0.66, 0.74), 0.28, (0.44, 0.48, 0.56), 60, 0.10)
    me(m["smallm"], 0.45)
    m["globe"], m["globek"] = V.emit("a_globe", (1.0, 0.66, 0.32), 5.0)
    m["slit"], m["slitk"] = V.emit("a_slit", (1.0, 0.62, 0.26), 6.0)
    m["bulb"], m["bulbk"] = V.emit("a_bulb", (1.0, 0.70, 0.36), 14.0)
    m["poolm"], m["poolk"] = V.emit("a_pool", (0.05, 0.50, 0.56), 0.42)
    return m


# ---------------------------------------------------------------- the keys: the middle of the bow is at the origin, the shank runs down -Z, flat in x-z
def _ringpts(r, rz, n=30, cx=0.0, cz=0.0):
    return [(cx + C(2 * PI * i / n) * r, cz + S(2 * PI * i / n) * rz) for i in range(n)]


def key_mesh(kind, m):
    """One old key as a single mesh. kinds 0 to 4 are big, 9 is the small one."""
    obs = []

    def torus(r, rz, q, cx=0.0, cz=0.0, sq=0.75):
        rows = []
        for i in range(49):
            a = 2 * PI * i / 48
            rows.append([(cx + C(a) * (r + C(b) * q), S(b) * q * sq, cz + S(a) * (rz + C(b) * q)) for b in [2 * PI * j / 12 for j in range(12)]])
        obs.append(D.loft("a_kpart", rows, m, None, cap=False))
    if kind == 9:
        L, q, top = 0.036, 0.0025, -0.0125
        o = flat("a_kpart", _ringpts(0.0125, 0.0140, 48), [_ringpts(0.0032, 0.0032, 20, 0, 0.0085)], 0.0036, m, None, 0.0, 0.0008)
        obs.append(o)
        bits = [(0.0062, -0.0330, 0.0085, 0.0040), (0.0048, -0.0275, 0.0060, 0.0026)]
    else:
        L, q = (0.078, 0.070, 0.086, 0.066, 0.074)[kind], 0.0036
        if kind == 0:
            torus(0.0125, 0.0110, 0.0030)
            top = -0.012
        elif kind == 1:                                         # a clover
            for cx, cz in ((-0.0105, 0.0), (0.0105, 0.0), (0.0, 0.0130)):
                torus(0.0072, 0.0072, 0.0024, cx, cz)
            top = -0.004
        elif kind == 2:
            torus(0.0145, 0.0095, 0.0028), torus(0.0045, 0.0045, 0.0018, 0, -0.0145)
            top = -0.016
        elif kind == 3:                                         # a heart upside down
            torus(0.0080, 0.0100, 0.0026, -0.0085, 0.0), torus(0.0080, 0.0100, 0.0026, 0.0085, 0.0)
            top = -0.006
        else:
            torus(0.0110, 0.0135, 0.0032)
            top = -0.014
        bits = [(0.0100, -L + 0.010, 0.0140, 0.0075), (0.0085, -L + 0.0215, 0.0110, 0.0050)]
    obs.append(lathe("a_kpart", [(0.0005, -L - 0.001), (q * 0.8, -L), (q, -L + 0.002), (q, top - 0.010), (q * 1.55, top - 0.009), (q * 1.6, top - 0.006), (q * 1.05, top - 0.005), (q * 1.05, top + 0.001), (0.0005, top + 0.002)], m, None, (0, 0, 0), 16))
    for x, z, w, h in bits:
        obs.append(V.box("a_kpart", (x * 0.62, 0, z), (w, q * 0.95, h), m, 0.0006))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in obs:
        me = o.evaluated_get(dg).to_mesh()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        o.evaluated_get(dg).to_mesh_clear()
    me = bpy.data.meshes.new(f"a_keymesh{kind}")
    bm.to_mesh(me)
    bm.free()
    me.materials.clear(), me.materials.append(m)
    me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), int))
    for o in obs:
        bpy.data.objects.remove(o)
    return me


class Keys:
    """All the key meshes, once."""

    def __init__(self, m):
        self.m = m
        self.big = [key_mesh(k, m["keym"][k % 3]) for k in range(5)] + [key_mesh(k, m["keym"][(k + 1) % 3]) for k in range(5)]
        self.small = key_mesh(9, m["smallm"])
        rows = []
        for i in range(73):
            a = 2 * PI * i / 72
            rows.append([(C(a) * (0.042 + C(b) * 0.0024), S(b) * 0.0024, S(a) * (0.042 + C(b) * 0.0024)) for b in [2 * PI * j / 10 for j in range(10)]])
        o = D.loft("a_ringo", rows, m["iron"], None, cap=False)
        self.ring = o.data
        bpy.data.objects.remove(o)

    def one(self, me, par, name="a_key"):
        o = bpy.data.objects.new(name, me)
        o.parent = par
        bpy.context.scene.collection.objects.link(o)
        return o


def spot(m, par, side, name="a_spot"):
    """One drop, dried on the flat of the bow. side -1 looks to -Y."""
    r = random.Random(5 + side)
    pts = [(C(2 * PI * i / 40) * 0.0050 * (1 + 0.10 * noise.noise((C(2 * PI * i / 40) * 2, S(2 * PI * i / 40) * 2, side * 3))), S(2 * PI * i / 40) * 0.0046 * (1 + 0.10 * noise.noise((C(2 * PI * i / 40) * 2 + 7, S(2 * PI * i / 40) * 2, side * 3))) - 0.0042) for i in range(40)]
    y = side * 0.00165
    rows = [[(x * q, y + side * dy, (z + 0.0042) * q - 0.0042) for x, z in pts] for q, dy in ((1.0, 0.0), (0.97, 0.00045), (0.80, 0.00085), (0.45, 0.00105), (0.02, 0.00110))]
    del r
    return D.loft(name, rows, m["drop"], par)


class Small:
    """The small key, with or without its spot."""

    def __init__(self, m, ks, name="sk"):
        self.root = H.empty(name)
        self.o = ks.one(ks.small, self.root, "a_skey")
        self.f, self.b = spot(m, self.root, -1), spot(m, self.root, 1)

    def set(self, M=None, front=False, back=False):
        self.root.matrix_world = FAR if M is None else M
        show([self.o], M is not None), show([self.f], bool(front) and M is not None), show([self.b], bool(back) and M is not None)


class Bunch:
    """A ring in the x-z plane with n big keys that fan out from it. set(matrix of the ring's middle, spread in degrees for all of them)."""

    def __init__(self, m, ks, name, n=22, seed=1, small=True):
        self.root, self.n = H.empty(name), n
        r = random.Random(seed)
        self.ro = ks.one(ks.ring, self.root, "a_ring")
        self.k = [ks.one(ks.big[(i * 3 + r.randrange(2)) % 10], self.root) for i in range(n)]
        self.j = [(r.uniform(-1, 1), r.uniform(-1, 1), r.choice((0, PI))) for _ in range(n)]
        self.s = Small(m, ks, name + "_s") if small else None
        self.obs = [self.ro, *self.k]

    def at(self, a, y=0.0, k=0.0, r=0.042):
        """The matrix of a key that hangs at angle a (0 is down) on the ring."""
        return tr((S(a) * r, y, -C(a) * r)) @ rot(-a, 4, "Y") @ tr((0, 0, -0.0085)) @ rot(k, 4, "Y")

    def set(self, M=None, spread=70.0, small=None, front=False, back=False, sway=0.0):
        """small: its angle in degrees, None when it is not on the ring."""
        show(self.obs, M is not None)
        if self.s:
            self.s.set()
        if M is None:
            self.root.matrix_world = FAR
            return
        self.root.matrix_world = M
        n = self.n
        for i, o in enumerate(self.k):
            a = math.radians(spread) * ((i + 0.5) / n - 0.5) + 0.02 * self.j[i][0] + sway * (1 + 0.3 * self.j[i][1])
            ly = ((i * 5) % 6 - 2.5) * 0.0068 * min(1.0, 90 / max(spread, 1)) if spread < 200 else ((i % 3) - 1) * 0.0072
            o.matrix_local = self.at(a, ly, 0.05 * self.j[i][1]) @ rot(self.j[i][2], 4, "Z")
        if small is not None and self.s:
            self.s.set(M @ self.at(math.radians(small) + sway * 1.5, -0.0215, 0.0, 0.0425), front, back)


# ---------------------------------------------------------------- the hall
class Hall:
    def __init__(self, m, rng, sc):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("hall")
        Q.plane("a_floorp", -W, W, Y0, YE, 0, m["floor"], par=r), Q.plane("a_ceilp", -W, W, Y0, YE, HT, m["ceil"], par=r, up=-1)
        for k in range(12):
            bx("a_gapb", (-W + 0.192 * (k + 0.5), (Y0 + YE) / 2, 0.0005), (0.0035, YE - Y0, 0.001), m["gap"], r, 0.0002)
        bx("a_runnerb", (0, 0.95, 0.005), (1.04, 7.7, 0.010), m["runner"], r, 0.003)
        for s in (-1, 1):
            bx("a_stripeb", (s * 0.455, 0.95, 0.0052), (0.026, 7.5, 0.0112), m["stripe"], r, 0.002), bx("a_stripeb", (s * 0.415, 0.95, 0.0052), (0.008, 7.5, 0.0112), m["stripe"], r, 0.002)
        for s in (-1, 1):
            DN.paint_wall("a_wall", s * W, s * W, *((YE, Y0) if s < 0 else (Y0, YE)), 0, HT, m["paper"], r)
            wall = lambda y, z, ly, lz, t, mt, b=0.006, s=s: bx("a_trim", (s * (W - t / 2), y, z), (t, ly, lz), mt, r, b)    # noqa: E731
            ed = [Y0] + [q for y in SIDE for q in (y - 0.56, y + 0.56)] + [YE]
            for a, b in zip(ed[::2], ed[1::2]):                 # the panels between the doors
                wall((a + b) / 2, 0.475, b - a, 0.95, 0.022, m["panel"], 0.002), wall((a + b) / 2, 0.965, b - a, 0.045, 0.045, m["panel"], 0.010), wall((a + b) / 2, 0.075, b - a, 0.15, 0.036, m["panel"], 0.008)
                nn = max(1, round((b - a) / 0.5))
                for k in range(nn):
                    yc, ww = a + (b - a) * (k + 0.5) / nn, (b - a) / nn - 0.11
                    for z, hh, y2, w2 in ((0.83, 0.022, yc, ww), (0.25, 0.022, yc, ww), (0.54, 0.602, yc - ww / 2, 0.022), (0.54, 0.602, yc + ww / 2, 0.022)):
                        wall(y2, z, w2, hh, 0.036, m["panel"], 0.007)
            wall((Y0 + YE) / 2, HT - 0.06, YE - Y0, 0.12, 0.07, m["ceil"], 0.02)
            for y in SIDE:                                      # the tall doors
                for d, w_ in ((-0.50, 0.12), (0.50, 0.12)):
                    wall(y + d, 1.10, w_, 2.20, 0.050, m["panel"], 0.010)
                wall(y, 2.26, 1.20, 0.13, 0.062, m["panel"], 0.012)
                wall(y, 1.09, 0.88, 2.18, 0.016, m["door"], 0.002)
                for z, hh in ((0.52, 0.72), (1.56, 0.98)):
                    for q in (-0.205, 0.205):
                        wall(y + q, z, 0.31, hh, 0.030, m["door"], 0.012), wall(y + q, z, 0.225, hh - 0.09, 0.037, m["door"], 0.010)
                wall(y + s * 0.37, 1.02, 0.050, 0.200, 0.024, m["brass"], 0.004)
                o = lathe("a_knob", [(0.010, 0.0), (0.010, 0.030), (0.027, 0.036), (0.031, 0.050), (0.024, 0.063), (0.001, 0.068)], m["brass"], r, n=28)
                o.matrix_local = tr((s * (W - 0.024), y + s * 0.37, 1.055)) @ rot(-s * PI / 2, 4, "Y")
                wall(y + s * 0.37, 0.965, 0.010, 0.026, 0.0255, m["black"], 0.001)
            for y in SCO:                                       # brass arms with a glass ball
                D.tube("a_arm", D.bez([Vector((s * (W - 0.01), y, 1.74)), Vector((s * (W - 0.13), y, 1.66)), Vector((s * (W - 0.16), y, 1.78)), Vector((s * (W - 0.15), y, 1.86))], 18), 0.008, m["brass"], r)
                o = lathe("a_rose", [(0.045, 0.0), (0.045, 0.012), (0.020, 0.022), (0.001, 0.024)], m["brass"], r, n=28)
                o.matrix_local = tr((s * W, y, 1.74)) @ rot(-s * PI / 2, 4, "Y")
                lathe("a_cup", [(0.012, 0.0), (0.038, 0.010), (0.042, 0.018), (0.030, 0.020)], m["brass"], r, (s * (W - 0.15), y, 1.855), 28)
                lathe("a_globeo", [(0.030, 0.0), (0.056, 0.020), (0.070, 0.058), (0.060, 0.098), (0.034, 0.122), (0.002, 0.130)], m["globe"], r, (s * (W - 0.15), y, 1.872), 32).visible_shadow = False
        # the far wall with the small door in it
        self.far = [flat("a_end", [(-W, -0.4), (W, -0.4), (W, HT), (-W, HT)], [arch(0.345, 1.375)], 0.10, m["papery"], r, YE + 0.051)]
        flat("a_case", [(-0.44, -0.3), (0.44, -0.3)] + arch(0.44, 1.475)[2:], [arch(0.345, 1.375)], 0.05, m["panel"], r, YE - 0.022, 0.006)
        for s in (-1, 1):
            bx("a_trim", (s * 0.795, YE - 0.011, 0.475), (0.71, 0.022, 0.95), m["panel"], r, 0.002), bx("a_trim", (s * 0.795, YE - 0.022, 0.965), (0.71, 0.045, 0.045), m["panel"], r, 0.010), bx("a_trim", (s * 0.795, YE - 0.018, 0.075), (0.71, 0.036, 0.15), m["panel"], r, 0.008)
            for z, hh, x, w2 in ((0.83, 0.022, 0.795, 0.55), (0.25, 0.022, 0.795, 0.55), (0.54, 0.602, 0.52, 0.022), (0.54, 0.602, 1.07, 0.022)):
                bx("a_trim", (s * x, YE - 0.018, z), (w2, 0.036, hh), m["panel"], r, 0.007)
        self._small(m, r)
        # the front door: two leaves with frosted glass
        bx("a_front", (0, Y0 - 0.05, HT - 0.30), (2 * W, 0.10, 0.60), m["paper"], r, 0.0)
        for s in (-1, 1):
            bx("a_front", (s * 0.925, Y0 - 0.05, 1.15), (0.45, 0.10, 2.30), m["paper"], r, 0.0), bx("a_fcase", (s * 0.735, Y0 - 0.02, 1.15), (0.09, 0.12, 2.30), m["panel"], r, 0.010)
            for x, z, w_, h_ in ((s * 0.655, 1.13, 0.09, 2.26), (s * 0.055, 1.13, 0.09, 2.26), (s * 0.355, 2.20, 0.60, 0.12), (s * 0.355, 0.34, 0.60, 0.68), (s * 0.355, 1.42, 0.56, 0.035)):
                bx("a_leaf", (x, Y0 - 0.02, z), (w_, 0.045, h_), m["door"], r, 0.008)
            bx("a_leafp", (s * 0.355, Y0 + 0.006, 0.36), (0.40, 0.020, 0.44), m["door"], r, 0.012)
            Q.plane("a_pane", s * 0.355 - 0.27, s * 0.355 + 0.27, 0.66, 2.16, 0, m["frost"], par=r).matrix_local = tr((0, Y0 - 0.02, 0)) @ rot(PI / 2, 4, "X")
            lathe("a_knob", [(0.010, 0.0), (0.010, 0.030), (0.027, 0.036), (0.031, 0.050), (0.024, 0.063), (0.001, 0.068)], m["brass"], r, n=28).matrix_local = tr((s * 0.055, Y0 + 0.002, 1.05)) @ rot(-PI / 2, 4, "X")
        bx("a_fcase", (0, Y0 - 0.02, 2.31), (1.56, 0.12, 0.10), m["panel"], r, 0.010)
        self.lights = [BZ.lamp(f"hl{k}", "POINT", (1.0, 0.68, 0.38), 0.0, 0.24) for k in range(3)]
        for q, y in zip(self.lights, SCO):
            q.location = (0, y, 1.98)
        self.car = BZ.lamp("carl", "POINT", (0.80, 0.90, 1.0), 0.0, 0.06)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        self.leafobs = [o for o in fam(self.leaf) if o.type != "EMPTY"]
        # what an eye sees that is pressed against the keyhole from the other side
        self.mask = flat("a_mask", [(-3, -3), (3, -3), (3, 3), (-3, 3)], [keyhole(0, 0, 1.0)], 0.004, m["black"], None)
        show([self.mask], False)

    def _small(self, m, r):
        d = self.leaf = H.empty("a_leafs", r, (-0.335, YE + 0.012, 0))
        out = arch(0.333, 1.363, 0.022)
        hole = keyhole(KH.x, KH.z)
        o = flat("a_sdoor", [(x + 0.335, z) for x, z in out], [[(x + 0.335, z) for x, z in hole]], 0.040, m["blue"], d, 0.0, 0.003)
        o.name = "a_sdoor"
        for k in range(4):                                      # boards
            x = 0.335 + (-0.2 + 0.1333 * k)
            top = 1.363 - 0.333 * 0.62 + math.sqrt(max(0, 1 - ((x - 0.335) / 0.333) ** 2)) * 0.333 * 0.62
            bx("a_sgap", (x, -0.0205, (0.03 + top) / 2 - 0.004), (0.0045, 0.0022, top - 0.05), m["gap"], d, 0.0)
        for z in (0.30, 1.02):                                  # iron straps with nails
            bx("a_strap", (0.285, -0.0235, z), (0.54, 0.007, 0.046), m["iron"], d, 0.003)
            for x in (0.05, 0.19, 0.33, 0.47):
                lathe("a_nail", [(0.0105, 0), (0.009, 0.005), (0.001, 0.008)], m["iron"], d, n=14).matrix_local = tr((x, -0.027, z)) @ rot(PI / 2, 4, "X")
        px, pz = KH.x + 0.335, KH.z
        flat("a_scut", [(px + C(2 * PI * i / 40) * 0.030, pz - 0.012 + S(2 * PI * i / 40) * 0.052) for i in range(40)], [keyhole(px, pz)], 0.006, m["brass"], d, -0.0235, 0.001)
        for a in (0, 1):
            lathe("a_nail", [(0.0036, 0), (0.003, 0.0015), (0.0005, 0.002)], m["iron"], d, n=12).matrix_local = tr((px, -0.0265, pz - 0.012 + (0.043, -0.043)[a])) @ rot(PI / 2, 4, "X")
        rows = []
        for i in range(37):
            a = 2 * PI * i / 36
            rows.append([(px + C(a) * (0.030 + C(b) * 0.0045), -0.036 + S(b) * 0.0045 - 0.006 * S(a), pz + 0.130 + S(a) * (0.030 + C(b) * 0.0045)) for b in [2 * PI * j / 10 for j in range(10)]])
        D.loft("a_pull", rows, m["iron"], d, cap=False), bx("a_pullb", (px, -0.028, pz + 0.160), (0.018, 0.014, 0.018), m["iron"], d, 0.003)
        for z in (0.30, 1.02):
            lathe("a_hinge", [(0.011, -0.05), (0.011, 0.05)], m["iron"], r, (-0.352, YE - 0.022, z), 14)
        # the light under it, and the two feet that stand in the light
        self.slit = bx("a_slitb", (0, YE + 0.034, 0.012), (0.655, 0.002, 0.022), m["slit"], r, 0.0)
        self.ft = [bx("a_ftb", (0, YE + 0.028, 0.012), (0.082, 0.004, 0.024), m["black"], r, 0.0) for _ in range(2)]
        self.spill = BZ.lamp("spill", "AREA", (1.0, 0.62, 0.28), 0.0, 0.30)
        self.spill.data.shape, self.spill.data.size, self.spill.data.size_y = "RECTANGLE", 0.62, 0.02
        self.spill.matrix_world = tr((0, YE - 0.075, 0.03)) @ Vector((0, -1, -0.10)).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def set(self, on=True, lamps=1.0, open_=0.0, slit=1.0, feet=None, shake=0.0, car=None, mask=None):
        """feet: x of whoever stands behind the small door, None nobody. open_: degrees, inwards. car: (x, z, energy) of the light in front of the house."""
        show(self.obs, on)
        self.leaf.matrix_local = tr((-0.335, YE + 0.012 + 0.0030 * shake, 0)) @ rot(math.radians(open_), 4, "Z")
        show([self.slit], on and open_ < 1 and slit > 0.01)
        self.spill.data.energy = 5.0 * slit if on and open_ < 1 else 0.0
        for k, o in enumerate(self.ft):
            show([o], on and feet is not None and open_ < 1)
            o.location.x = (feet or 0) + (-0.075, 0.075)[k]
        for q in self.lights:
            q.data.energy = 58.0 * lamps if on else 0.0
        self.car.data.energy = car[2] if car and on else 0.0
        if car:
            self.car.location = (car[0], Y0 - 5.0, car[1])
        show([self.mask], mask is not None)
        if mask is not None:
            self.mask.location = mask
            show(self.leafobs, False)


# ---------------------------------------------------------------- the room behind the small door
class Seven:
    def __init__(self, m, rng, ks):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("seven")
        a, b = YE + 0.102, YR
        nz = lambda x, y, f, s: 0.020 * np.vectorize(lambda p, q: noise.noise((p * f, q * f, s)))(x, y)    # noqa: E731
        V.grid("a_splaster", 60, 60, lambda u, v: (-1.02 + 2.04 * u, b + nz(u * 2, v * 2, 3.0, 1.0), HR * v), m["plaster"]).parent = r
        for s in (-1, 1):
            V.grid("a_splaster", 60, 60, lambda u, v, s=s: (s * 1.02 + nz(u * 2, v * 2, 3.0, 4.0 + s), (a + (b - a) * u) if s < 0 else (b - (b - a) * u), HR * v), m["plaster"]).parent = r
        Q.plane("a_sfloor", -1.02, 1.02, YE - 0.02, b, -0.002, m["floor"], par=r), Q.plane("a_sceil", -1.02, 1.02, a, b, HR, m["plaster"], par=r, up=-1)
        flat("a_sback", [(-1.02, -0.3), (1.02, -0.3), (1.02, HR), (-1.02, HR)], [arch(0.345, 1.375)], 0.004, m["plaster"], r, a + 0.002)
        bx("a_boardb", (0, b - 0.030, HZ + 0.045), (1.92, 0.030, 0.20), m["board"], r, 0.006)
        self.bun = []
        for i, (h, nm) in enumerate(zip(HOOK, NAMES)):
            D.tube("a_hook", D.bez([h + Vector((0, 0.045, 0.012)), h + Vector((0, 0.002, 0.012)), h + Vector((0, -0.016, -0.012)), h + Vector((0, -0.030, 0.012))], 16), 0.0042, m["iron"], r)
            bx("a_tag", (h.x, b - 0.0465, HZ + 0.088), (0.132, 0.003, 0.050), m["cardb"], r, 0.002)
            K.text("a_name", nm, 0.034, m["inkb"], (h.x, b - 0.0485, HZ + 0.086), (PI / 2, 0, 0), r, 0.0002)
            q = Bunch(m, ks, f"bun{i}", 8, 11 + i)
            self.bun.append(q)
        D.tube("a_cord", [Vector((0.12, YR - 1.05, HR)), Vector((0.12, YR - 1.05, HR - 0.18))], 0.003, m["inkb"], r)
        lathe("a_sock", [(0.012, 0.0), (0.016, -0.010), (0.016, -0.045), (0.012, -0.048)], m["brass"], r, (0.12, YR - 1.05, HR - 0.18), 20)
        lathe("a_bulbo", [(0.013, -0.046), (0.020, -0.062), (0.029, -0.086), (0.026, -0.110), (0.012, -0.124), (0.001, -0.127)], m["bulb"], r, (0.12, YR - 1.05, HR - 0.18), 24).visible_shadow = False
        self.l = BZ.lamp("bulbl", "POINT", (1.0, 0.70, 0.40), 0.0, 0.03)
        self.l.location = (0.12, YR - 1.05, HR - 0.30)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY") and not o.name.startswith(("a_key", "a_skey", "a_ring", "a_spot"))]

    def set(self, on=True, light=1.0, seventh=False, sway=0.0, t=0.0):
        show(self.obs, on)
        self.l.data.energy = 40.0 * light if on else 0.0
        for i, (q, h) in enumerate(zip(self.bun, HOOK)):
            go = on and (i < 6 or seventh)
            q.set(tr(h + Vector((0, -0.020, -0.040))) @ rot(sway * S(2.6 * t + i * 1.3) * (1 + 0.4 * S(i)), 4, "Y") if go else None, 46, -34 if i % 2 else 36, True, False)


# ---------------------------------------------------------------- the first week
class Clocks:
    """Every clock says nine."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("clocks", None, (CX, 0, 0))
        Q.plane("a_floorp", -2.2, 2.2, -2.5, 1.6, 0, m["floor"], par=r), Q.plane("a_ceilp", -2.2, 2.2, -2.5, 1.6, 3.3, m["ceil"], par=r, up=-1)
        DN.paint_wall("a_wall", -2.2, 2.2, 1.6, 1.6, 0, 3.3, m["paper"], r), DN.paint_wall("a_wall", -2.2, -2.2, -2.5, 1.6, 0, 3.3, m["paper"], r), DN.paint_wall("a_wall", 2.2, 2.2, 1.6, -2.5, 0, 3.3, m["paper"], r)
        bx("a_trim", (0, 1.58, 0.08), (4.4, 0.04, 0.16), m["panel"], r, 0.008)
        self.tall = []
        for x, s in ((-0.86, 1.02), (0.02, 1.12), (0.90, 0.96)):
            e = H.empty("a_tc", r, (x, 1.42, 0))
            e.scale = (s, s, s)
            self.tall.append(BZ.Clock(m, e))
        self.small = []
        taken = [(-0.86, 1.1, 0.34, 1.35), (0.02, 1.2, 0.36, 1.5), (0.90, 1.0, 0.33, 1.3)]
        for _ in range(900):
            q, x, z = rng.choice((0.075, 0.09, 0.11, 0.14)), rng.uniform(-1.9, 1.9), rng.uniform(1.0, 3.05)
            if any(abs(x - a) < h + q + 0.02 and z < 2.42 + q for a, _, h, _ in taken[:3]) or any((x - a) ** 2 + (z - b) ** 2 < (q + c_ + 0.045) ** 2 for a, b, c_, *w_ in taken[3:]):
                continue
            taken.append((x, z, q))
            self.small.append(self._round(m, r, x, z, q, rng))
        self.l = BZ.lamp("clockl", "POINT", (1.0, 0.72, 0.42), 0.0, 0.20)
        self.l.location = (CX, -0.5, 2.7)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def _round(self, m, r, x, z, q, rng):
        e = H.empty("a_wc", r, (x, 1.60, z))
        ring = lambda w, y, n=56: [(C(2 * PI * i / n) * w, y, S(2 * PI * i / n) * w) for i in range(n)]    # noqa: E731
        mt = m[rng.choice(("oak", "brass", "oakd", "brass"))]
        D.loft("a_wr", [ring(q, 0), ring(q * 1.03, -0.03), ring(q, -0.050), ring(q * 0.90, -0.052), ring(q * 0.87, -0.034)], mt, e, cap=False), D.loft("a_wd", [ring(q * 0.88, -0.030), ring(q * 0.88, -0.032), ring(0.002, -0.032)], m["dial"], e)
        for k in range(12):
            a = 2 * PI * k / 12
            bx("a_wt", (S(a) * q * 0.74, -0.0330, C(a) * q * 0.74), (q * (0.035 if k % 3 else 0.06), 0.001, q * 0.15), m["ink"], e, 0.0, (0, a, 0))
        for a, ln, w_ in ((2 * PI * 0.75, 0.46, 0.050), (0.0, 0.68, 0.034)):
            bx("a_wh", (S(a) * q * ln * 0.5, -0.0350, C(a) * q * ln * 0.5), (q * w_, 0.0015, q * ln), m["ink"], e, 0.0, (0, a, 0))
        lathe("a_wp", [(q * 0.05, 0), (q * 0.05, 0.004), (0.0005, 0.005)], m["brass"], e, n=14).matrix_local = tr((0, -0.0340, 0)) @ rot(PI / 2, 4, "X")
        return e

    def set(self, on=True, t=0.0):
        show(self.obs, on)
        self.l.data.energy = 170.0 if on else 0.0
        for k, q in enumerate(self.tall):
            q.set(540, t + 0.33 * k)


class Pool:
    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("pool", None, (PX, 0, 0))
        # a barrel vault on round pillars, the water in the middle
        V.grid("a_vault", 80, 60, lambda u, v: (-2.7 * np.cos(PI * u), -3.0 + 11.0 * v, 1.30 + 1.55 * np.sin(PI * u)), m["tilew"]).parent = r
        for s in (-1, 1):
            DN.paint_wall("a_pw", s * 2.7, s * 2.7, *((8, -3) if s < 0 else (-3, 8)), 0, 1.31, m["tilew"], r)
            bx("a_edge", (s * 2.05, 2.5, 0.03), (1.30, 11.0, 0.30), m["tile"], r, 0.02), bx("a_lip", (s * 1.42, 2.5, 0.19), (0.12, 11.0, 0.045), m["marble"], r, 0.015)
            for k in range(5):
                y = -0.4 + 1.75 * k
                lathe("a_pillar", [(0.17, 0.18), (0.17, 0.26), (0.125, 0.30), (0.115, 1.45), (0.150, 1.50), (0.175, 1.60), (0.175, 1.72)], m["marble"], r, (s * 1.78, y, 0), 32)
        DN.paint_wall("a_pw", -2.7, 2.7, 8.0, 8.0, 0, 2.9, m["tilew"], r)
        for k in range(4):                                      # steps down into the water at the far end
            bx("a_edge", (0, 7.6 - 0.32 * k, 0.05 - 0.10 * k), (2.75, 0.36, 0.30), m["tile"], r, 0.01)
        bs = m["poolm"].node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value, bs.inputs["Roughness"].default_value = (0.010, 0.090, 0.105, 1), 0.04
        nt = m["poolm"].node_tree                               # light that crawls on the bottom
        tc, vo, no, mx, rp = (nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "TexVoronoi", "TexNoise", "MixRGB", "ValToRGB"))
        self.vor = vo.inputs["W"] if "W" in vo.inputs else None
        vo.voronoi_dimensions, vo.feature = "4D", "DISTANCE_TO_EDGE"
        self.vor = vo.inputs["W"]
        vo.inputs["Scale"].default_value, no.inputs["Scale"].default_value, mx.inputs[0].default_value = 3.4, 2.4, 0.30
        e = rp.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.26, 0.78, 0.78, 1), 0.20, (0.016, 0.220, 0.270, 1)
        e.new(0.05).color = (0.075, 0.46, 0.50, 1)
        nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(tc.outputs["Object"], mx.inputs[1]), nt.links.new(no.outputs["Color"], mx.inputs[2]), nt.links.new(mx.outputs[0], vo.inputs["Vector"])
        nt.links.new(vo.outputs["Distance"], rp.inputs[0]), nt.links.new(rp.outputs[0], bs.inputs["Emission Color"])
        self.water = V.grid("a_water", 60, 160, lambda u, v: (-1.42 + 2.84 * u, -3.0 + 11.0 * v, 0.045 + 0.006 * np.sin(u * 17 + 3 * np.sin(v * 9)) * np.sin(v * 41)), m["poolm"])
        self.water.parent = r
        self.float_ = H.empty("a_float", r)
        for k in range(8):
            rows = []
            for i in range(10):
                a = 2 * PI * (k + i / 9) / 8
                rows.append([(C(a) * (0.30 + C(b) * 0.095), S(a) * (0.30 + C(b) * 0.095), S(b) * 0.085) for b in [2 * PI * j / 20 for j in range(20)]])
            D.loft("a_swim", rows, m["rubber" if k % 2 else "rubber2"], self.float_, cap=False)
        self.up = [BZ.lamp(f"pooll{k}", "AREA", (0.30, 0.95, 1.0), 0.0, 2.2) for k in range(3)]
        for k, q in enumerate(self.up):
            q.matrix_world = tr((PX, -0.5 + 2.9 * k, 0.12)) @ rot(PI, 4, "X")
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, on=True, t=0.0):
        show(self.obs, on)
        self.vor.default_value = 0.35 * t
        for q in self.up:
            q.data.energy = 34.0 if on else 0.0
        self.float_.matrix_local = tr((0.42 + 0.05 * S(0.5 * t), 2.3 - 0.06 * t % 1, 0.085 + 0.006 * S(1.7 * t))) @ rot(0.12 * t, 4, "Z") @ rot(0.03 * S(1.3 * t), 4, "X")


class Sink:
    """A white basin in a marble top, seen from above."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("sink", None, (SX, 0, 0))
        o = flat("a_top", [(-1.1, -0.42), (1.1, -0.42), (1.1, 0.42), (-1.1, 0.42)], [[(C(2 * PI * i / 72) * 0.245, S(2 * PI * i / 72) * 0.185) for i in range(72)]], 0.036, m["marble"], r, 0.0, 0.004)
        o.location, o.rotation_euler = (0, 0, 0.90), (0, 0, 0)
        ring = lambda q, z: [(C(2 * PI * i / 72) * 0.252 * q, S(2 * PI * i / 72) * 0.192 * q, 0.90 + z) for i in range(72)]    # noqa: E731
        D.loft("a_bowl", [ring(1.02, -0.019), ring(0.985, -0.030), ring(0.95, -0.060), ring(0.86, -0.105), ring(0.68, -0.138), ring(0.40, -0.150), ring(0.10, -0.153), ring(0.004, -0.153)], m["basin"], r, cap=False)
        lathe("a_drain", [(0.030, 0.0), (0.030, 0.004), (0.022, 0.005), (0.020, 0.001), (0.001, 0.001)], m["brass"], r, (0, 0, 0.900 - 0.152), 32)
        D.tube("a_tap", D.bez([Vector((0, 0.260, 0.915)), Vector((0, 0.275, 1.20)), Vector((0, 0.10, 1.26)), Vector((0, 0.075, 1.085))], 26), 0.0130, m["brass"], r)
        lathe("a_tapb", [(0.030, 0.0), (0.028, 0.010), (0.017, 0.020), (0.015, 0.045)], m["brass"], r, (0, 0.260, 0.917), 32)
        for s in (-1, 1):
            lathe("a_tapb", [(0.026, 0.0), (0.024, 0.010), (0.013, 0.018), (0.012, 0.050), (0.020, 0.054), (0.020, 0.066), (0.002, 0.070)], m["brass"], r, (s * 0.125, 0.262, 0.917), 28)
            for a in (0, PI / 2):
                bx("a_tapc", (s * 0.125, 0.262, 0.976), (0.082, 0.013, 0.012), m["brass"], r, 0.005, (0, 0, a + 0.3))
        st = D.mat("a_stream", (0.62, 0.72, 0.76), 0.05)
        q = st.node_tree.nodes["Principled BSDF"].inputs
        q["Transmission Weight"].default_value, q["IOR"].default_value = 0.65, 1.33
        self.stream = D.loft("a_streamo", [[(C(a) * w * (1 + 0.08 * S(3 * a + 40 * z)), 0.075 + S(a) * w * (1 + 0.08 * S(3 * a + 40 * z)), z) for a in [2 * PI * i / 16 for i in range(16)]] for z, w in zip(np.linspace(1.083, 0.755, 30), np.linspace(0.0085, 0.0055, 30))], st, r)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        bo = bpy.context.object
        bo.data.materials.append(m["suds"]), bo.data.polygons.foreach_set("use_smooth", [True] * len(bo.data.polygons))
        sp = []
        for _ in range(620):
            a, k = rng.uniform(0, 2 * PI), rng.random() ** 0.5
            cx, cy, q = rng.choice(((-0.09, -0.06, 0.055), (0.10, -0.075, 0.050), (0.02, -0.11, 0.045), (-0.13, 0.03, 0.035), (0.14, 0.035, 0.035)))
            x, y = cx + q * k * C(a), cy + q * k * S(a) * 0.8
            z = 0.90 - 0.153 + 0.115 * min(1, (x / 0.24) ** 2 + (y / 0.185) ** 2) ** 1.6
            sp.append((x, y, z + 0.010 * (1 - k * k) * rng.random(), rng.uniform(0.0025, 0.0085) * (1.2 - 0.5 * k), 0, 0))
        o = D.merged("a_foam", bo.data, sp)
        o.parent = r
        bpy.data.objects.remove(bo)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        # the sponge
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=22, use_grid_fill=True)
        for v in bm.verts:
            p = v.co.copy()
            q = max(abs(p.x), abs(p.y), abs(p.z)) * 2
            v.co = Vector((p.x * 0.085, p.y * 0.058, p.z * 0.030)) * (0.965 + 0.02 * noise.noise(p * 5)) - v.normal * 0.0030 * max(0, noise.noise(p * 22)) * q
        self.sp = D.obj("a_spongeo", bm, m["sponge"])

    def set(self, on=True, t=0.0, water=True, sponge=None):
        show(self.obs, on), show([self.stream], on and water), show([self.sp], sponge is not None)
        self.stream.scale = (1 + 0.05 * S(31 * t), 1.0, 1.0)
        if sponge is not None:
            self.sp.matrix_world = sponge

    @staticmethod
    def at(x, y, z):
        return Vector((SX + x, y, z))


class Table:
    """A dark table top for his keys."""
    X, Z = 160.0, 0.76

    def __init__(self, m):
        self.o = bx("a_table", (self.X, 0, self.Z - 0.02), (1.6, 1.2, 0.04), m["oakd"], None, 0.006)

    def set(self, on=True):
        show([self.o], on)


# ---------------------------------------------------------------- the message
class Phone:
    LINES = (("Welcome, Sam.", 0), ("Did you open it?", 0), ("No", 1), ("Did you open it?", 0), ("No", 1), ("Did you open it?", 0), ("No", 1), ("Did you open it?", 0))

    def __init__(self, m):
        p = self.root = H.empty("a_phone")
        body, glass = D.mat("a_pbody", (0.030, 0.032, 0.040), 0.25), D.mat("a_pglass", (0.004, 0.004, 0.006), 0.05)
        bx("a_ph", (0, 0, 0.0040), (0.0735, 0.150, 0.0080), body, p, 0.0038), bx("a_ph", (0, 0, 0.0082), (0.0705, 0.147, 0.0006), glass, p, 0.0)
        scr, _ = V.emit("a_scr", (0.040, 0.055, 0.085), 1.0)
        txt, _ = V.emit("a_txt", (0.93, 0.96, 1.0), 1.4)
        dim, _ = V.emit("a_dimt", (0.42, 0.52, 0.66), 1.0)
        his, _ = V.emit("a_his", (0.115, 0.160, 0.240), 1.0)
        mine, _ = V.emit("a_mine", (0.050, 0.230, 0.560), 1.0)
        bx("a_ph", (0, 0, 0.0086), (0.0675, 0.143, 0.0002), scr, p, 0.0)
        z = 0.0089
        self.top = [K.text("a_pt", "Mr. B.", 0.0072, txt, (0, 0.0600, z), (0, 0, 0), p, 0.0001), K.text("a_pt", "9:00 PM", 0.0044, dim, (0, 0.0525, z), (0, 0, 0), p, 0.0001), bx("a_ph", (0, 0.0475, z), (0.0660, 0.0003, 0.0001), dim, p, 0.0)]
        self.b = []
        for k, (s, me_) in enumerate(self.LINES):
            e = H.empty("a_pb", p)
            w_ = 0.0142 if me_ else 0.0500 if len(s) > 14 else 0.0440
            x = (0.0315 - w_ / 2) * (1 if me_ else -1)
            pts, r_ = [], 0.0040
            for cx, cy, a0 in ((w_ / 2 - r_, 0.0050 - r_, 0), (-w_ / 2 + r_, 0.0050 - r_, PI / 2), (-w_ / 2 + r_, -0.0050 + r_, PI), (w_ / 2 - r_, -0.0050 + r_, 1.5 * PI)):
                pts += [(x + cx + C(a0 + PI / 2 * i / 6) * r_, cy + S(a0 + PI / 2 * i / 6) * r_) for i in range(7)]
            o = flat("a_pbub", pts, [], 0.0002, mine if me_ else his, e)
            o.rotation_euler, o.location = (0, 0, 0), (0, 0, z)
            K.text("a_pt", s, 0.0062, txt, (x, 0.0002, z + 0.0003), (0, 0, 0), e, 0.0001)
            self.b.append(e)
        self.obs = [o for o in fam(p) if o.type != "EMPTY"]

    def set(self, M=None, n=8.0):
        """n: how many messages have come in; the last one slides up."""
        show(self.obs, M is not None)
        if M is None:
            return
        self.root.matrix_world = M
        k = int(math.ceil(n))
        u = 1 - (k - n)
        for i, e in enumerate(self.b):
            on = i < k
            y = -0.0560 + 0.0135 * (k - 1 - i) - 0.0135 * (1 - u)
            e.location = (0, y, 0)
            show([o for o in fam(e) if o.type != "EMPTY"], on and y < 0.0420 and y > -0.0640)


# ---------------------------------------------------------------- people
class Host(TI.Logger):
    """Faces -Y. A long velvet coat, a white collar, hair combed back, and the beard."""

    def __init__(self, m):
        super().__init__(m, "host", 1.14, "velvet", "trous", "cap", "velvet", "bbeard", 0.95, 7, 12000)
        for o in list(bpy.data.objects):
            if o.name.startswith(("l_cap", "l_visor")) and o.parent == self.head:
                bpy.data.objects.remove(o)
        for o in fam(self.root):
            if o.name.startswith(("l_collar", "l_button")):
                o.data.materials[0] = m["linen" if "coll" in o.name else "brass"]
        o = [q for q in self.head.children if q.name.startswith("l_beard") and not q.name.startswith("l_beardb")][0]
        o.data.materials.append(m["hairh"])                     # only the beard is blue, not the brows and the temples
        for p in o.data.polygons:
            v = p.center - self.hc
            if v.z > 0.015 or (abs(v.x) > 0.066 and v.y > -0.045 and v.z > -0.075):
                p.material_index = len(o.data.materials) - 1
        TI._loft("l_skirt", TI.fine([(0.470, 0.222, 0.176, 0.004), (0.60, 0.206, 0.162, 0.004), (0.74, 0.190, 0.146, 0.004), (0.84, 0.184, 0.138, 0.003), (0.90, 0.183, 0.137, 0.001)]), m["velvet"], self.root, 90, 0.86, 0.030, 9, cap=False, op=5).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        hc, rng = self.hc, np.random.default_rng(3)
        c, q = Vector((0, 0.008, 0.022)) + hc, (0.0850, 0.1050, 0.1120)

        def pt(la, th, k=1.0):
            return (c.x + q[0] * k * S(la), c.y - q[1] * k * C(la) * C(th), c.z + q[2] * k * C(la) * S(th))
        line = lambda la: 0.70 + 0.16 * abs(S(la * 1.9)) ** 1.5 - 0.10 * max(0, abs(la) - 0.95)    # noqa: E731  where the hair begins: a widow's peak, higher at the temples
        rows = [[pt(la, line(la) + (3.45 - line(la)) * u, 0.955 + 0.050 * min(1, u * 7) + 0.010 * noise.noise((la * 11, u * 4, 0))) for la in np.linspace(-1.40, 1.40, 70)] for u in np.linspace(0, 1, 46) ** 1.3]
        D.loft("l_scalp", rows, m["hairh"], self.head, cap=False, closed=False)
        n, k = 9500, 11
        la, a0, ln = rng.uniform(-1.38, 1.38, n), rng.uniform(0.0, 1.0, n), rng.uniform(0.7, 1.5, n)
        P = np.zeros((n, k, 3))
        for i in range(n):
            t0 = line(la[i]) - 0.02 + 0.05 * rng.random() + 2.1 * a0[i] ** 1.9
            f = 0.985 + 0.030 * rng.random()
            for j in range(k):
                u = j / (k - 1)
                P[i, j] = pt(la[i] * (1 + 0.05 * u), min(3.75, t0 + ln[i] * u), f + 0.085 * S(PI * min(1, u * 0.9 + 0.05)) * (1 - 0.6 * a0[i]) * C(la[i] * 0.8) + 0.004 * S(la[i] * 40 + 3 * u))
        E.ribbons("l_hairt", P, 0.00125 * (1 - 0.6 * np.linspace(0, 1, k)), m["hairh"], self.head)


class Others:
    """Everybody who has looked after this house before. They have been in there a while."""
    #        x, y, turn towards the middle, scale
    SPOT = ((-0.27, YR - 0.40, 0.08, 0.96), (0.27, YR - 0.42, -0.08, 0.93), (-0.70, YR - 0.50, 0.30, 0.96), (-0.40, YR - 0.94, 0.20, 0.90), (0.72, YR - 0.50, -0.30, 0.95), (0.41, YR - 0.92, -0.22, 0.92))

    def __init__(self, m):
        g = lambda n, d, k, h, st, old, sd: R.Girl(dict(m, dress=m[d], knit=m[k], hair=m[h]), n, False, old, st, sd)    # noqa: E731
        a = TI.Logger(m, "oa", 0.98, "wool3", "pants", "cap", "felt2", "greyh", 0.55, 21, 4200)
        b = TI.Logger(m, "ob", 1.00, "wool6", "pants2", "toque", "knitg", "darkh", 0.0, 22, 2600)
        self.p = [g("oc", "d1", "d3", "darkh", dict(long=4200), False, 23), a, b, g("od", "d2", "d1", "greyh", dict(bun=4200), True, 24), g("oe", "d4", "d2", "blondh", dict(waves=3600), False, 25), g("of", "d3", "d4", "darkh", dict(bun=4200), False, 26)]
        for q, st in zip(self.p, ("long", None, None, "bun", "waves", "bun")):
            if st:
                q.wear(st, True)

    def hide(self):
        for q in self.p:
            q.hide()

    def pose(self, t, u, lids=1.0):
        """u: 0 they look at the floor, 1 they all look at you."""
        for k, (q, (x, y, a, s)) in enumerate(zip(self.p, self.SPOT)):
            v = min(1.0, max(0.0, u * 1.5 - 0.09 * k))
            v = v * v * (3 - 2 * v)
            M = tr((x, y, 0)) @ rot(a, 4, "Z")
            if not isinstance(q, TI.Logger):
                M = M @ Matrix.Scale(s, 4)
            q.pose(M, nod=0.42 * (1 - v) + 0.02 * S(0.9 * t + k), turn=(0.35 - 0.7 * (k % 2)) * (1 - v), tilt=0.03 * S(0.7 * t + 2 * k))
            q.look(0, -14 * (1 - v), 0.35 + 0.55 * v * lids, 0.0)

    def parts(self):
        return [o for q in self.p for o in q.parts()]


def newcomer(m):
    """Somebody young in a yellow raincoat who is glad to have the job."""
    g = R.Girl(dict(m, dress=m["rain"], knit=m["rain"], hair=m["blondh"]), "nw", False, False, dict(waves=4200), 31)
    g.wear("waves", True)
    return g

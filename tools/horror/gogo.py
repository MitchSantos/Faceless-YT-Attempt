"""A bed that stands on bricks. The city room with grandmother's iron bed in it, her round house on the hill, the four stacks, the old
woman, and the one who lives under the bed: dried river clay, long hands, two wet eyes and no other
face. He is mostly hidden. Only the bricks are red."""
import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import breizh as BZ
import detail as D
import eire as E
import hag as H
import rider as R
import village as V

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
BH = 0.085                                                      # height of a brick
HX, BYH, RH = 60.0, -0.62, 2.15                                 # the round house: where, where the bed's foot end is, its radius
LEGS = ((-0.46, 0.02), (0.46, 0.02), (-0.46, 1.90), (0.46, 1.90))
TOP = 0.50                                                      # top of the mattress above the feet of the bed
PHOTO = Path(__file__).resolve().parents[2] / "assets/horror/gogo_photo.jpg"


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


def show(obs, on):
    for o in obs:
        o.hide_render = o.hide_viewport = not on


# ---------------------------------------------------------------- materials
def _brick(name, wet=False):
    """Fired red clay: darker flashes, dust in the pores, every brick a little different."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    tc, ob, no, n2, rp, mx, mr, hs, bp = N("TexCoord"), N("ObjectInfo"), N("TexNoise"), N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("MapRange"), N("HueSaturation"), N("Bump")
    for q in (no, n2):
        q.noise_dimensions = "4D"
        ln(tc.outputs["Object"], q.inputs["Vector"]), ln(ob.outputs["Random"], q.inputs["W"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 9.0, 7
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 75.0, 5
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.32, (0.110, 0.018, 0.013, 1) if not wet else (0.060, 0.012, 0.009, 1)
    e[1].position, e[1].color = 0.62, (0.400, 0.058, 0.032, 1) if not wet else (0.230, 0.034, 0.019, 1)
    ln(no.outputs["Fac"], rp.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.60, 0.72
    mr.inputs["To Max"].default_value = 0.42 if not wet else 0.0
    ln(n2.outputs["Fac"], mr.inputs["Value"]), ln(mr.outputs[0], mx.inputs["Fac"])
    ln(rp.outputs[0], mx.inputs["Color1"])
    mx.inputs["Color2"].default_value = (0.500, 0.270, 0.190, 1)
    v = N("MapRange")
    v.inputs["To Min"].default_value, v.inputs["To Max"].default_value = 0.72, 1.15
    ln(ob.outputs["Random"], v.inputs["Value"]), ln(v.outputs[0], hs.inputs["Value"])
    ln(mx.outputs[0], hs.inputs["Color"]), ln(hs.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = (0.24, 0.7) if wet else (0.92, 0.15)
    ln(n2.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.65, 0.004
    ln(bp.outputs[0], p.inputs["Normal"])
    return m


def _shwe(name, base, dot, scale=62.0):
    """Printed cotton with small white dots in rows, the kind that is sold by the metre."""
    m = D.mat(name, base, 0.85, tuple(q * 0.80 for q in base), 7, 0.0)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    vo, mr, mx = N("TexVoronoi"), N("MapRange"), N("MixRGB")
    vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = scale, 0.12
    ln(tc.outputs["Object"], vo.inputs["Vector"]), ln(vo.outputs["Distance"], mr.inputs["Value"])
    for k, v in (("From Min", 0.20), ("From Max", 0.27), ("To Min", 1.0), ("To Max", 0.0)):
        mr.inputs[k].default_value = v
    ln(mr.outputs[0], mx.inputs["Fac"]), ln(src, mx.inputs["Color1"])
    mx.inputs["Color2"].default_value = (*dot, 1)
    ln(mx.outputs[0], p.inputs["Base Color"])
    return m


def _patch(name, cols):
    m = BZ.quilt()
    m.name = name
    for n in m.node_tree.nodes:
        if n.type == "VALTORGB":
            for e, c in zip(n.color_ramp.elements, cols):
                e.color = (*c, 1)
        elif n.type == "MIX_RGB":
            n.inputs["Fac"].default_value = 0.35
    return m


def _clay():
    """Pale river clay that has dried and cracked, still wet in the cracks."""
    m = D.mat("k_clay", (0.430, 0.415, 0.375), 0.46, (0.285, 0.275, 0.250), 5, 0.30)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    old = p.inputs["Normal"].links[0].from_socket
    vo, mr, bp, mx = N("TexVoronoi"), N("MapRange"), N("Bump"), N("MixRGB")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 27.0
    mr.inputs["From Max"].default_value = 0.034
    ln(tc.outputs["Object"], vo.inputs["Vector"]), ln(vo.outputs["Distance"], mr.inputs["Value"]), ln(mr.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.004
    ln(old, bp.inputs["Normal"]), ln(bp.outputs[0], p.inputs["Normal"])
    src = p.inputs["Base Color"].links[0].from_socket
    mx.blend_type, mx.inputs["Fac"].default_value = "MULTIPLY", 0.80
    ln(src, mx.inputs["Color1"]), ln(mr.outputs[0], mx.inputs["Color2"]), ln(mx.outputs[0], p.inputs["Base Color"])
    p.inputs["Specular IOR Level"].default_value = 0.65
    return m


def mats():
    m = R.mats({})
    met = BI._metal
    brown, brown2 = (0.150, 0.072, 0.040), (0.105, 0.048, 0.027)
    m.update(
        brick=_brick("k_brick"), brickw=_brick("k_brickw", True), clay=_clay(), claynail=D.mat("k_claynail", (0.120, 0.116, 0.105), 0.25, (0.080, 0.077, 0.070), 40),
        mudm=D.mat("k_mudm", (0.150, 0.125, 0.100), 0.16, (0.085, 0.070, 0.056), 60, 0.4), eyeb=D.mat("k_eyeb", (0.006, 0.007, 0.007), 0.04),
        iron=D.mat("k_iron", (0.560, 0.590, 0.520), 0.40, (0.480, 0.520, 0.455), 14, 0.10), brass=met(D.mat("k_brass", (0.560, 0.400, 0.160), 0.30, (0.420, 0.290, 0.110), 40), 0.9),
        tick=D.mat("k_tick", (0.560, 0.540, 0.480), 0.95, (0.480, 0.465, 0.415), 30, 0.2), sheet=D.mat("k_sheet", (0.640, 0.640, 0.620), 0.95, (0.560, 0.560, 0.545), 6, 0.1),
        quilt=_patch("k_quilt", ((0.060, 0.090, 0.230), (0.560, 0.520, 0.420), (0.420, 0.290, 0.070), (0.040, 0.135, 0.150), (0.105, 0.150, 0.300))),
        wall=D.mat("k_wall", (0.470, 0.500, 0.480), 0.85, (0.415, 0.445, 0.430), 1.6, 0.05), ceil=D.mat("k_ceil", (0.600, 0.600, 0.580), 0.95, (0.545, 0.545, 0.525), 2.2, 0.05), skirt=D.mat("k_skirt", (0.600, 0.595, 0.560), 0.45),
        floor=D.mat("k_floor", (0.210, 0.150, 0.100), 0.42, (0.140, 0.097, 0.064), 5, 0.25), wood=D.mat("k_wood", (0.255, 0.165, 0.092), 0.50, (0.170, 0.105, 0.058), 8, 0.30), woodd=D.mat("k_woodd", (0.100, 0.066, 0.042), 0.55, (0.060, 0.040, 0.027), 9, 0.4),
        door=D.mat("k_door", (0.330, 0.375, 0.365), 0.42, (0.285, 0.325, 0.318), 3, 0.05), chrome=met(D.mat("k_chrome", (0.70, 0.71, 0.70), 0.24, (0.60, 0.61, 0.60), 60), 0.95), curt=D.mat("k_curt", (0.360, 0.420, 0.430), 0.95, (0.310, 0.365, 0.375), 90, 0.2),
        shade=D.mat("k_shade", (0.105, 0.225, 0.215), 0.32, (0.085, 0.190, 0.182), 20), white=D.mat("k_white", (0.700, 0.700, 0.680), 0.5), black=D.mat("k_black", (0.010, 0.010, 0.011), 0.45), dark=D.mat("k_dark", (0.004, 0.004, 0.004), 1.0),
        lime=D.mat("k_lime", (0.560, 0.510, 0.410), 0.95, (0.440, 0.390, 0.305), 2.4, 0.45), band=D.mat("k_band", (0.085, 0.150, 0.185), 0.90, (0.055, 0.105, 0.135), 3.0, 0.45), ochre=D.mat("k_ochre", (0.480, 0.300, 0.085), 0.92, (0.370, 0.220, 0.060), 8, 0.4),
        thatch=E._straw("k_thatch", (0.250, 0.180, 0.090), (0.105, 0.072, 0.036)), pole=D.mat("k_pole", (0.120, 0.082, 0.052), 0.85, (0.060, 0.041, 0.027), 9, 0.7), earth=D.mat("k_earth", (0.165, 0.118, 0.082), 0.80, (0.105, 0.074, 0.052), 2.6, 0.30),
        earthp=D.mat("k_earthp", (0.290, 0.225, 0.165), 0.92, (0.225, 0.172, 0.126), 7, 0.4), enamel=D.mat("k_enamel", (0.62, 0.63, 0.60), 0.20, (0.55, 0.56, 0.53), 20), rim=D.mat("k_rim", (0.040, 0.075, 0.270), 0.25),
        dress=_shwe("k_dress", (0.030, 0.050, 0.170), (0.60, 0.62, 0.62)), doek=_shwe("k_doek", (0.360, 0.215, 0.040), (0.66, 0.60, 0.44), 74.0), shawl=D.mat("k_shawl", (0.250, 0.235, 0.205), 0.98, (0.170, 0.158, 0.136), 130, 0.8),
        crop=D.mat("k_crop", (0.012, 0.010, 0.009), 0.9, (0.022, 0.018, 0.015), 160, 1.0), me=D.mat("k_me", brown, 0.42, brown2, 26, 0.10), men=D.mat("k_men", (0.350, 0.205, 0.140), 0.32, (0.300, 0.170, 0.115), 30), pj=D.mat("k_pj", (0.230, 0.245, 0.260), 0.95, (0.185, 0.198, 0.212), 110, 0.3),
        cut=D.mat("k_cut", (0.012, 0.008, 0.007), 0.5), hair=D.mat("k_hair", (0.30, 0.29, 0.28), 0.6), shoe=D.mat("k_shoe", (0.03, 0.03, 0.03), 0.5), old=D.mat("k_old", (0.170, 0.084, 0.048), 0.46, (0.112, 0.053, 0.031), 24, 0.16), nail=D.mat("k_nail", (0.340, 0.200, 0.140), 0.35), knit=None)
    m["skin"], m["knit"], m["linen"] = m["old"], m["shawl"], m["dress"]
    m["grass"] = BI.air(D.mat("k_grass", (0.150, 0.155, 0.062), 1.0, (0.088, 0.096, 0.042), 0.55, 0.0), 0.010, 0.97)
    m["track"] = BI.air(D.mat("k_track", (0.300, 0.215, 0.140), 1.0, (0.220, 0.155, 0.100), 1.4, 0.2), 0.010, 0.97)
    m["hill"] = BI.air(D.mat("k_hill", (0.075, 0.095, 0.075), 1.0, (0.050, 0.066, 0.056), 0.05, 0.0), 0.0060, 0.90)
    m["houses"] = BI.air(D.mat("k_houses", (0.050, 0.058, 0.070), 0.95, (0.034, 0.040, 0.050), 2, 0.1), 0.010, 0.92)
    for k, c, e in (("cwin", (1.0, 0.80, 0.50), 1.4), ("redl", (1.0, 0.70, 0.40), 0.8), ("bulb", (1.0, 0.86, 0.62), 6.0), ("lshade", (1.0, 0.72, 0.40), 1.6), ("glint", (0.86, 0.95, 1.0), 3.0)):
        m[k], m[k + "k"] = V.emit("k_" + k, c, e)
    return m


# ---------------------------------------------------------------- bricks
def rounded(name, dims, r, m, cuts=(16, 9, 7), rough=0.0014, seed=0, par=None):
    """A box with worn edges, subdivided, a little uneven. Origin in the middle of its underside."""
    h = np.array(dims) / 2
    vs, fs, ix = [], [], {}

    def vert(i, j, k):
        q = (i, j, k)
        if q not in ix:
            p = np.array([-1 + 2 * a / n for a, n in zip(q, cuts)]) * h
            c = np.clip(p, -(h - r), h - r)
            d = p - c
            n = np.linalg.norm(d)
            p = c + d / n * r if n > 1e-9 else p
            w = noise.noise(Vector(p * 26) + Vector((seed * 3.1, 0, 0))) * 1.6 + noise.noise(Vector(p * 70) + Vector((0, seed, 0)))
            p = p * (1 + 0 * w) + (d / n if n > 1e-9 else np.zeros(3)) * rough * w
            ix[q] = len(vs)
            vs.append((p[0], p[1], p[2] + h[2]))
        return ix[q]
    nx, ny, nz = cuts
    for k in (0, nz):
        for i in range(nx):
            for j in range(ny):
                fs.append((vert(i, j, k), vert(i + 1, j, k), vert(i + 1, j + 1, k), vert(i, j + 1, k)))
    for j in (0, ny):
        for i in range(nx):
            for k in range(nz):
                fs.append((vert(i, j, k), vert(i + 1, j, k), vert(i + 1, j, k + 1), vert(i, j, k + 1)))
    for i in (0, nx):
        for j in range(ny):
            for k in range(nz):
                fs.append((vert(i, j, k), vert(i, j + 1, k), vert(i, j + 1, k + 1), vert(i, j, k + 1)))
    bm = bmesh.new()
    q = [bm.verts.new(p) for p in vs]
    for f in fs:
        bm.faces.new([q[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return D.obj(name, bm, m, par)


def brick(m, name="k_brick1", seed=0, wet=False):
    return rounded(name, (0.225, 0.108, BH - 0.001), 0.0045, m["brickw" if wet else "brick"], seed=seed)


def fingers(m, par):
    """Where somebody held it: four long wet marks over the edge, and a thumb."""
    out = []
    for k in range(4):
        x, L = -0.099 + 0.0225 * k, (0.050, 0.064, 0.060, 0.044)[k]
        rows = []
        for j in range(16):
            u = j / 15
            w = 0.0074 * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 6)) * (1 - 0.18 * u)
            z = BH - 0.002 - L * u
            rows.append([(x + w * q + 0.0014 * noise.noise((k * 3.0, u * 4, q)), -0.0546 - 0.0016 * (1 - q * q) * (1 if 0 < j < 15 else 0), z) for q in (-1, -0.6, -0.2, 0.2, 0.6, 1)])
        out.append(D.loft("k_mark", rows, m["mudm"], par, cap=False, closed=False))
        out.append(D.tube("k_markd", [Vector((x + 0.002, -0.0550, z)), Vector((x + 0.002, -0.0552, z - 0.010 - 0.006 * (k % 2)))], 0.0016, m["mudm"], par))
    return out


class Stacks:
    """Four stacks of up to eight. set(M, n): M is the matrix of the bed's own ground; n bricks under every leg."""

    def __init__(self, m, name, seed=1, most=8, wet=None):
        rng = random.Random(seed)
        self.b = []
        kinds = []
        for k in range(4):
            o = brick(m, f"{name}_k{k}", seed * 10 + k)
            kinds.append(o.data)
            bpy.data.objects.remove(o)
        self.marks = []
        for q, (x, y) in enumerate(LEGS):
            col = []
            for k in range(most):
                if k != wet:
                    o = bpy.data.objects.new(f"{name}_b", kinds[(k + q) % 4])
                    bpy.context.scene.collection.objects.link(o)
                loc = tr((x + rng.uniform(-0.006, 0.006), y + rng.uniform(-0.005, 0.005), BH * k)) @ rot(rng.uniform(-0.075, 0.075) + (PI if rng.random() < 0.5 else 0), 4, "Z")
                if k == wet:                                    # the one that came out of somebody's hand
                    o = brick(m, f"{name}_wet", seed * 10 + 7 + q, True)
                    loc = tr((x, y, BH * k)) @ rot(rng.uniform(-0.05, 0.05), 4, "Z")
                    self.marks += [(q, z) for z in fingers(m, o)]
                col.append((o, loc))
            self.b.append(col)
        self.all = [o for c in self.b for o, _ in c] + [z for _, z in self.marks]

    def set(self, M=None, n=4, only=None):
        for q, col in enumerate(self.b):
            for k, (o, loc) in enumerate(col):
                on = M is not None and k < n and (only is None or q in only)
                o.hide_render = o.hide_viewport = not on
                for z in o.children:
                    z.hide_render = z.hide_viewport = not on
                o.matrix_world = (M @ loc) if on else FAR


# ---------------------------------------------------------------- the bed
class Bed:
    """An iron bed, mint enamel and brass balls. Foot end at y = 0 (looks to -Y), head at 1.92. set(M, quilt)."""

    def __init__(self, m, name="bed"):
        r = self.root = H.empty("k_" + name)
        irn, br = m["iron"], m["brass"]
        thick, thin, balls = [], [], []
        for y, h, arch in ((0.02, 0.80, 0.10), (1.90, 1.12, 0.14)):
            for x in (-0.46, 0.46):
                thick.append([(x, y, 0.03), (x, y, 0.40), (x, y, h)])
                balls.append((x, y, h + 0.028, 0.026))
                D.loft("k_cup", [[(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / 28 for i in range(28)]] for z, q in ((0.0, 0.026), (0.006, 0.030), (0.030, 0.026), (0.045, 0.019))], irn, r)
            top = [(-0.46 + 0.92 * i / 24, y, h - 0.02 + arch * S(PI * i / 24) ** 0.8) for i in range(25)]
            thick += [top, [(-0.46, y, 0.36), (0.46, y, 0.36)]]
            thin.append([(-0.46, y, 0.56), (0.46, y, 0.56)])
            for k in range(1, 7):
                x = -0.46 + 0.92 * k / 7
                z = h - 0.02 + arch * S(PI * k / 7) ** 0.8
                thin.append([(x, y, 0.36), (x, y, z)])
                balls.append((x, y, 0.56, 0.0125))
            for s in (-1, 1):                                   # two curls in the middle
                c = Vector((s * 0.062, y - 0.004, h - 0.13))
                thin.append([tuple(c + Vector((s * C(a) * q, 0, S(a) * q))) for a, q in [(-0.4 + 7.2 * i / 34, 0.050 - 0.034 * i / 34) for i in range(35)]])
        E.tubes("k_frame", thick, 0.0165, irn, r, 14), E.tubes("k_rods", thin, 0.0072, irn, r, 10)
        for x in (-0.46, 0.46):
            V.box("k_rail", (x, 0.96, 0.325), (0.030, 1.86, 0.050), irn, 0.004).parent = r
        for k in range(9):
            V.box("k_slat", (0, 0.14 + 0.205 * k, 0.318), (0.90, 0.055, 0.012), irn, 0.003).parent = r
        for x, y, z, q in balls:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=q, location=(x, y, z))
            o = bpy.context.object
            o.name, o.parent = "k_ball", r
            o.data.materials.append(br if q > 0.02 else irn)
            o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        rounded("k_matt", (0.89, 1.82, 0.165), 0.045, m["tick"], (18, 30, 6), 0.003, 2, r).location = (0, 0.965, 0.330)
        self.hard = [o for o in fam(r) if o.type != "EMPTY"]
        self.pil = D.loft("k_pillow", self._pillow(), m["sheet"], r)
        self.pil.matrix_local = tr((0, 1.62, TOP + 0.052)) @ rot(0.10, 4, "X")
        self.q = {k: self._quilt(m, r, k) for k in ("made", "in", "open")}

    @staticmethod
    def _pillow():
        rows = []
        for j in range(30):
            v = -1 + 2 * j / 29
            e = (1 - abs(v) ** 3.2) ** 0.5 if abs(v) < 1 else 0.0
            row = []
            for i in range(60):
                a = 2 * PI * i / 60
                ca, sa = (math.copysign(abs(q) ** 0.75, q) for q in (C(a), S(a)))
                row.append((v * 0.33, ca * 0.20 * (0.90 + 0.10 * e), sa * 0.068 * max(0.04, e) * (1 + 0.14 * noise.noise((v * 3, ca * 2, sa * 2)))))
            rows.append(row)
        return rows

    def _quilt(self, m, r, kind):
        """made: flat and hanging over the sides; in: somebody lies under it; open: thrown back."""
        W_, y0, y1 = 1.44, 0.075, dict(made=1.36, open=0.86)[kind] if kind != "in" else 1.30

        def f(u, v):
            s = (u - 0.5) * W_
            y = y0 + (y1 - y0) * v
            a, sg = np.abs(s), np.sign(s)
            q = np.clip(a - 0.430, 0, None)                     # what hangs over the edge
            rr = 0.035
            th = np.clip(q / rr, 0, PI / 2)
            x = sg * (np.minimum(a, 0.430) + rr * np.sin(th) + 0.012 * np.clip((q - rr * PI / 2) / 0.2, 0, 1) + 0.010 * np.sin(y * 19 + 2 * sg) * np.clip(q / 0.15, 0, 1))
            z = TOP + 0.012 - rr * (1 - np.cos(th)) - np.clip(q - rr * PI / 2, 0, None)
            fl = np.clip(1 - q / 0.02, 0, 1)
            z = z + fl * (0.006 * np.sin(y * 9 + s * 4) + 0.008 * V.nz(s * 3, y * 3, 1.3))
            if kind == "in":
                body = 0.165 * np.exp(-np.abs(s / 0.265) ** 3.0) * (0.78 + 0.22 * np.clip((y - 0.75) / 0.35, 0, 1)) * (1 - 0.86 * np.clip((y - 1.17) / 0.13, 0, 1) ** 1.6)
                legs = 0.150 * np.exp(-((np.abs(s) - 0.095) / 0.080) ** 2)
                w = np.clip((y - 0.62) / 0.30, 0, 1)
                toes = 0.050 * np.exp(-np.abs((np.abs(s) - 0.112) / 0.085) ** 3.0) * np.exp(-np.abs((y - 0.31) / 0.10) ** 3.0)
                z = z + fl * ((legs * (1 - w) + body * w) * np.clip((y - 0.20) / 0.10, 0, 1) + toes + 0.007 * np.sin(s * 24 + 5 * y))
            if kind == "open":                                  # the upper part folded back in a heap
                k = np.clip((v - 0.70) / 0.30, 0, 1)
                z = z + fl * 0.085 * np.sin(PI * np.clip(k, 0, 1)) ** 0.7 + 0.03 * k * np.abs(V.nz(s * 2, y * 5, 2.0))
                y = y - 0.10 * k
            return x, y, z
        nx, ny = 130, 150
        o = V.grid("k_quilt", nx, ny, f, m["quilt"])
        o.parent = r
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.014
        at = o.data.attributes.new("sq", "FLOAT_VECTOR", "POINT")
        u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
        at.data.foreach_set("vector", np.stack([u.ravel() * W_ / 0.135, v.ravel() * (y1 - y0) / 0.135, 0 * u.ravel()], 1).astype(np.float32).ravel())
        return o

    def set(self, M=None, quilt="made", pillow=True):
        self.root.matrix_world = FAR if M is None else M
        show(self.hard, M is not None)
        show([self.pil], M is not None and pillow)
        for k, o in self.q.items():
            show([o], M is not None and k == quilt)

    def objs(self):
        return self.hard + [self.pil, *self.q.values()]


# ---------------------------------------------------------------- the room in the city
X0, X1, Y0, Y1, ZC = -1.60, 1.70, -2.70, 2.02, 2.50


class Room:
    def __init__(self, m, rng, sc):
        self.m = m
        g = self.g = []
        bx = lambda n, c, s, mt, b=0.006, r=(0, 0, 0): g.append(V.box(n, c, s, mt, b, r)) or g[-1]    # noqa: E731
        wx0, wx1, wz0, wz1 = 0.66, 1.46, 0.92, 2.06              # the window, in the wall behind the bed
        self.win = (wx0, wx1, wz0, wz1)
        yb = Y1 + 0.06
        for a, b, c, d in ((X0 - 0.1, wx0, 0, ZC), (wx1, X1 + 0.1, 0, ZC), (wx0, wx1, 0, wz0), (wx0, wx1, wz1, ZC)):
            bx("k_wallb", ((a + b) / 2, yb, (c + d) / 2), (b - a, 0.12, d - c), m["wall"], 0)
        bx("k_walll", (X0 - 0.05, (Y0 + Y1) / 2, ZC / 2), (0.10, Y1 - Y0 + 0.2, ZC), m["wall"], 0), bx("k_wallr", (X1 + 0.05, (Y0 + Y1) / 2, ZC / 2), (0.10, Y1 - Y0 + 0.2, ZC), m["wall"], 0)
        bx("k_wallf", ((X0 + X1) / 2, Y0 - 0.05, ZC / 2), (X1 - X0 + 0.2, 0.10, ZC), m["wall"], 0), bx("k_ceil", ((X0 + X1) / 2, (Y0 + Y1) / 2, ZC + 0.05), (X1 - X0 + 0.3, Y1 - Y0 + 0.3, 0.10), m["ceil"], 0)
        n = int((X1 - X0) / 0.118)
        for k in range(n + 1):                                   # boards, in lengths
            y, j = Y0 - rng.uniform(0, 0.9), 0
            while y < Y1:
                L = rng.uniform(0.9, 1.7)
                bx("k_board", (X0 + 0.059 + 0.118 * k, y + L / 2, -0.015 + rng.uniform(-0.0008, 0.0008)), (0.1165, L - 0.0015, 0.03), m["floor"], 0.0015)
                y += L
        for a, b, c, d in ((X0 + 0.008, 0, 0.016, Y1 - Y0), (X1 - 0.008, 0, 0.016, Y1 - Y0)):
            bx("k_skirt", (a, (Y0 + Y1) / 2, 0.05), (c, d, 0.10), m["skirt"], 0.004)
        for y in (Y1 - 0.008, Y0 + 0.008):
            bx("k_skirt", ((X0 + X1) / 2, y, 0.05), (X1 - X0, 0.016, 0.10), m["skirt"], 0.004)
        # window frame, sill, curtains on a rod
        cx, cz = (wx0 + wx1) / 2, (wz0 + wz1) / 2
        for x in (wx0 + 0.022, cx, wx1 - 0.022):
            bx("k_wfr", (x, yb - 0.01, cz), (0.044, 0.05, wz1 - wz0), m["skirt"], 0.006)
        for z in (wz0 + 0.022, wz1 - 0.022):
            bx("k_wfr", (cx, yb - 0.01, z), (wx1 - wx0, 0.05, 0.044), m["skirt"], 0.006)
        bx("k_sill", (cx, Y1 - 0.03, wz0 - 0.012), (wx1 - wx0 + 0.10, 0.16, 0.024), m["skirt"], 0.006)
        g.append(D.tube("k_rod", [Vector((wx0 - 0.20, Y1 - 0.07, wz1 + 0.10)), Vector((wx1 + 0.20, Y1 - 0.07, wz1 + 0.10))], 0.010, m["chrome"], None))
        for a, b, sd in ((wx0 - 0.17, wx0 + 0.10, 1.0), (wx1 - 0.07, wx1 + 0.17, 2.0)):
            o = V.grid("k_curt", 90, 60, lambda u, v, a=a, b=b, sd=sd: (a + (b - a) * u + 0.010 * np.sin(v * 5 + sd), Y1 - 0.070 + (0.026 + 0.010 * v) * np.sin(u * 34 + sd) + 0.008 * np.sin(u * 11 + v * 4), wz1 + 0.095 - 1.36 * v), m["curt"])
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
            g.append(o)
        # the night table with a lamp, a photograph, a clock
        self.nx, self.ny, self.nz = nx, ny, nz = -0.90, 1.70, 0.53
        bx("k_nt", (nx, ny, nz - 0.012), (0.46, 0.40, 0.024), m["wood"], 0.005), bx("k_nt", (nx, ny, nz - 0.105), (0.42, 0.36, 0.16), m["wood"], 0.005)
        bx("k_ntd", (nx, ny - 0.183, nz - 0.105), (0.36, 0.014, 0.12), m["wood"], 0.004), bx("k_nts", (nx, ny, 0.13), (0.42, 0.36, 0.018), m["wood"], 0.004)
        for sx in (-0.195, 0.195):
            for sy in (-0.165, 0.165):
                bx("k_ntl", (nx + sx, ny + sy, (nz - 0.03) / 2), (0.030, 0.030, nz - 0.03), m["wood"], 0.004)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.013, location=(nx, ny - 0.200, nz - 0.105))
        o = bpy.context.object
        o.name = "k_knob"
        o.data.materials.append(m["chrome"]), g.append(o)
        lx, ly = nx - 0.10, ny + 0.09
        ring = lambda p, x=0.0, y=0.0, k=40: [[(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / k for i in range(k)]] for z, q in p]    # noqa: E731
        g.append(D.loft("k_lampb", ring(((nz, 0.055), (nz + 0.010, 0.058), (nz + 0.030, 0.040), (nz + 0.075, 0.050), (nz + 0.120, 0.030), (nz + 0.150, 0.010), (nz + 0.200, 0.008)), lx, ly), m["shade"], None))
        self.sh = D.loft("k_lshade", ring(((nz + 0.170, 0.098), (nz + 0.320, 0.062)), lx, ly, 60), m["lshade"], None, cap=False)
        self.sh.modifiers.new("t", "SOLIDIFY").thickness = 0.002
        g.append(self.sh)
        self.lamp = BZ.lamp("k_lampl", "POINT", (1.0, 0.66, 0.34), 0.0, 0.04)
        self.lamp.location = (lx, ly, nz + 0.245)
        # the photograph
        p = self.photo = H.empty("k_photo")
        for c, s in (((0, 0, 0.004), (0.130, 0.012, 0.010)), ((0, 0, 0.166), (0.130, 0.012, 0.010)), ((-0.060, 0, 0.085), (0.010, 0.012, 0.170)), ((0.060, 0, 0.085), (0.010, 0.012, 0.170))):
            V.box("k_phf", c, s, m["woodd"], 0.002).parent = p
        V.box("k_phb", (0, 0.004, 0.085), (0.118, 0.004, 0.160), m["woodd"], 0).parent = p
        im = bpy.data.materials.new("k_phm")
        im.use_nodes = True
        b = im.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value, b.inputs["Base Color"].default_value = 0.35, (0.30, 0.28, 0.24, 1)
        if PHOTO.exists():
            tx = im.node_tree.nodes.new("ShaderNodeTexImage")
            tx.image = bpy.data.images.load(str(PHOTO))
            im.node_tree.links.new(tx.outputs[0], b.inputs["Base Color"])
        me = bpy.data.meshes.new("k_phi")
        me.from_pydata([(-0.056, 0, 0.008), (0.056, 0, 0.008), (0.056, 0, 0.162), (-0.056, 0, 0.162)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="uv")
        for q, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            q.uv = c
        me.materials.append(im)
        o = bpy.data.objects.new("k_phi", me)
        o.parent = p
        sc.collection.objects.link(o)
        self.p0 = tr((nx + 0.115, ny + 0.075, nz)) @ rot(0.34, 4, "Z") @ rot(-0.16, 4, "X")
        p.matrix_world = self.p0
        g += [q for q in fam(p) if q.type != "EMPTY"]
        # the clock: round, two hands, faces -Y
        c = self.clock = H.empty("k_clock")
        rr = lambda y, q, k=56: [(C(2 * PI * i / k) * q, y, S(2 * PI * i / k) * q) for i in range(k)]    # noqa: E731
        D.loft("k_ckb", [rr(0.030, 0.034), rr(0.026, 0.044), rr(-0.018, 0.048), rr(-0.024, 0.046), rr(-0.024, 0.042)], m["shade"], c, cap=False), D.loft("k_ckf", [rr(-0.018, 0.043), rr(-0.018, 0.001)], m["white"], c, cap=False)
        D.loft("k_ckbk", [rr(0.030, 0.034), rr(0.031, 0.001)], m["shade"], c, cap=False)
        for k in range(12):
            a = 2 * PI * k / 12
            o = V.box("k_ckt", (0, 0, 0), (0.0030 if k % 3 == 0 else 0.0016, 0.0008, 0.0072), m["black"], 0)
            o.parent, o.matrix_local = c, rot(a, 4, "Y") @ tr((0, -0.0185, 0.0365))
        self.hh, self.mh = H.empty("k_hh", c, (0, -0.0195, 0)), H.empty("k_mh", c, (0, -0.0205, 0))
        V.box("k_h", (0, 0, 0.0095), (0.0036, 0.0008, 0.026), m["black"], 0).parent = self.hh
        V.box("k_h", (0, 0, 0.0145), (0.0024, 0.0008, 0.038), m["black"], 0).parent = self.mh
        for s in (-1, 1):
            D.tube("k_ckl", [Vector((s * 0.022, 0.004, -0.036)), Vector((s * 0.032, 0.002, -0.058))], 0.004, m["chrome"], c)
        c.matrix_world = tr((nx + 0.06, ny - 0.105, nz + 0.061)) @ rot(0.72, 4, "Z") @ rot(-0.22, 4, "X")
        g += [q for q in fam(c) if q.type != "EMPTY"]
        # a lamp that hangs over the bed
        p = self.pend = H.empty("k_pend", None, (0.0, 0.66, ZC))
        D.tube("k_cord", [Vector((0, 0, 0)), Vector((0, 0, -0.24))], 0.0035, m["black"], p)
        D.loft("k_pshade", ring(((-0.23, 0.016), (-0.25, 0.030), (-0.29, 0.060), (-0.36, 0.150), (-0.372, 0.156), (-0.360, 0.146), (-0.292, 0.056), (-0.26, 0.020)), 0, 0, 72), m["shade"], p, cap=False)
        D.loft("k_pbulb", ring(((-0.27, 0.012), (-0.30, 0.018), (-0.33, 0.030), (-0.352, 0.026), (-0.366, 0.004))), m["white"], p)
        g += [q for q in fam(p) if q.type != "EMPTY"]
        # the door with a chain on it, in the left wall
        dy, dw, dh = -0.95, 0.84, 2.02
        self.dy = dy
        for y in (dy - dw / 2 - 0.035, dy + dw / 2 + 0.035):
            bx("k_dfr", (X0 + 0.012, y, dh / 2 + 0.03), (0.050, 0.070, dh + 0.06), m["skirt"], 0.006)
        bx("k_dfr", (X0 + 0.012, dy, dh + 0.035), (0.050, dw + 0.14, 0.070), m["skirt"], 0.006), bx("k_door", (X0 + 0.004, dy, dh / 2), (0.040, dw, dh), m["door"], 0.004)
        for z, h in ((0.52, 0.70), (1.46, 0.86)):
            for y in (dy - 0.19, dy + 0.19):
                bx("k_dpan", (X0 + 0.022, y, z), (0.014, 0.27, h), m["door"], 0.006)
        hy = dy + 0.355
        bx("k_dpl", (X0 + 0.030, hy, 1.02), (0.010, 0.045, 0.20), m["chrome"], 0.003), bx("k_bolt", (X0 + 0.038, hy, 1.27), (0.026, 0.075, 0.075), m["chrome"], 0.012), bx("k_boltk", (X0 + 0.058, hy, 1.27), (0.016, 0.040, 0.013), m["chrome"], 0.004)
        g.append(D.tube("k_dh", [Vector((X0 + 0.034, hy, 1.045)), Vector((X0 + 0.080, hy, 1.045)), Vector((X0 + 0.084, hy - 0.03, 1.045)), Vector((X0 + 0.084, hy - 0.125, 1.045))], 0.0095, m["chrome"], None))
        a, b = Vector((X0 + 0.042, hy - 0.05, 1.47)), Vector((X0 + 0.048, dy + dw / 2 + 0.040, 1.49))
        bx("k_chp", (X0 + 0.030, hy - 0.06, 1.47), (0.012, 0.120, 0.032), m["chrome"], 0.003), bx("k_chp", (X0 + 0.042, dy + dw / 2 + 0.040, 1.49), (0.012, 0.040, 0.050), m["chrome"], 0.003)
        links, k = [], 15
        for i in range(k):
            u, w = (i + 0.0) / (k - 1), 0.075
            p0 = a.lerp(b, u) + Vector((0.010, 0, -w * 4 * u * (1 - u)))
            d = ((b - a) + Vector((0, 0, -w * 4 * (1 - 2 * u)))).normalized()
            sd = Vector((1, 0, 0)) if i % 2 else d.cross(Vector((1, 0, 0))).normalized()
            links.append([tuple(p0 + d * (0.0098 * C(t)) + sd * (0.0052 * S(t))) for t in [2 * PI * j / 16 for j in range(17)]])
        g.append(E.tubes("k_chain", links, 0.0015, m["chrome"], None, 6))
        # a wardrobe against the wall that looks at the bed, a chair, a mug
        bx("k_ward", (0.86, Y0 + 0.26, 0.98), (0.96, 0.50, 1.96), m["wood"], 0.008)
        for s in (-1, 1):
            bx("k_wardd", (0.86 + s * 0.235, Y0 + 0.516, 1.00), (0.455, 0.018, 1.82), m["wood"], 0.006), bx("k_wardh", (0.86 + s * 0.035, Y0 + 0.535, 1.02), (0.012, 0.016, 0.12), m["chrome"], 0.003)
        c = self.chair = H.empty("k_chair")
        it = [((0, 0, 0.445), (0.40, 0.40, 0.030)), ((0, 0.185, 0.80), (0.36, 0.018, 0.10)), ((0, 0.188, 0.64), (0.36, 0.014, 0.045))]
        it += [((sx * 0.175, -0.175, 0.215), (0.034, 0.034, 0.43)) for sx in (-1, 1)] + [((sx * 0.175, 0.185, 0.44), (0.034, 0.030, 0.88)) for sx in (-1, 1)]
        it += [((sx * 0.175, 0, 0.20), (0.020, 0.34, 0.026)) for sx in (-1, 1)] + [((0, -0.175, 0.16), (0.34, 0.020, 0.026))]
        for p_, s_ in it:
            V.box("k_ch", p_, s_, m["woodd"], 0.006).parent = c
        self.ch = [q for q in fam(c) if q.type != "EMPTY"]
        self.all = [o for o in g]

    def set(self, on=True, minutes=430, chair=None, swing=0.0, lamp=0.0, swing2=0.0):
        """chair: a matrix, or None: there is none yet."""
        show(self.all, on)
        self.hh.rotation_euler.y, self.mh.rotation_euler.y = 2 * PI * minutes / 720, 2 * PI * minutes / 60
        self.pend.rotation_euler = (swing, swing2, 0)
        show(self.ch, on and chair is not None)
        self.chair.matrix_world = chair if chair is not None else FAR
        self.lamp.data.energy = 9.0 * lamp if on else 0.0
        self.m["lshadek"].inputs["Emission Strength"].default_value = 0.02 + 1.7 * lamp


# ---------------------------------------------------------------- her house on the hill
def ground(x, y):
    """Outside the door the hill falls away."""
    d = np.maximum(0.0, -np.asarray(y, float) - 3.0)
    return -0.075 * d - 0.00030 * d ** 2


class Hut:
    """A round house, white above and blue below, thatch over poles. The door looks to -Y."""

    def __init__(self, m, rng, sc):
        g = self.g = []
        a0 = math.asin(0.45 / RH)
        self.door = 1.86
        an = lambda u: -PI / 2 + a0 + (2 * PI - 2 * a0) * u    # noqa: E731
        band = lambda a: 0.70 + 0.012 * np.sin(a * 5) + 0.010 * np.sin(a * 13 + 1)    # noqa: E731

        def wall(z0, z1, k=0.0):
            def f(u, v):
                a = an(u)
                lo, hi = (z0(a) if callable(z0) else z0), (z1(a) if callable(z1) else z1)
                z = lo + (hi - lo) * v
                r = RH - k + 0.014 * V.nz(a * 2.2, z * 1.5, 1.4) + 0.004 * V.nz(a * 9, z * 5, 1.7)
                return HX + np.cos(a) * r, np.sin(a) * r, z
            return f
        g += [V.grid("k_hwu", 260, 60, wall(band, 1.96), m["lime"]), V.grid("k_hwl", 260, 40, wall(-0.02, band), m["band"])]
        g.append(V.grid("k_hwo", 260, 5, wall(lambda a: band(a) - 0.016, lambda a: band(a) + 0.018, 0.004), m["ochre"]))
        g.append(V.grid("k_hout", 160, 6, lambda u, v: (HX + np.cos(an(u)) * (RH + 0.16), np.sin(an(u)) * (RH + 0.16), -0.1 + 2.1 * v), m["lime"]))      # its outer skin keeps the light out
        g.append(V.grid("k_hlin", 24, 6, lambda u, v: (HX + np.sin((u - 0.5) * 2 * a0 * 1.02) * RH, -np.cos((u - 0.5) * 2 * a0 * 1.02) * RH, self.door + (1.98 - self.door) * v), m["lime"]))
        for s in (-1, 1):
            g.append(V.box("k_hjamb", (HX + s * 0.445, -RH - 0.055, 0.92), (0.055, 0.24, 1.90), m["pole"], 0.010))
        g.append(V.box("k_hjamb", (HX, -RH - 0.055, self.door + 0.02), (0.95, 0.24, 0.06), m["pole"], 0.010)), g.append(V.box("k_hsill", (HX, -RH - 0.06, -0.01), (0.90, 0.26, 0.05), m["pole"], 0.008))
        # roof: poles that meet at the top, laths, straw
        za, zr = 3.55, 1.86
        cone = lambda a, u, lift=0.0: (HX + np.cos(a) * 2.62 * (1 - u), np.sin(a) * 2.62 * (1 - u), 1.52 + (za - 1.52) * u + lift)    # noqa: E731
        o = V.grid("k_thatch", 200, 60, lambda u, v: cone(2 * PI * u, v * 0.999, 0.055 + 0.018 * np.sin(u * 2 * PI * 90) * (1 - v)), m["thatch"])
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.16
        g.append(o)
        poles = [[tuple(float(q) for q in cone(2 * PI * k / 22 + rng.uniform(-0.03, 0.03), u)) for u in (0.02, 0.35, 0.7, 0.985)] for k in range(22)]
        g.append(E.tubes("k_poles", poles, 0.026, m["pole"], None, 10))
        g.append(E.tubes("k_laths", [[tuple(float(q) for q in cone(2 * PI * i / 60, u, 0.028)) for i in range(61)] for u in (0.24, 0.36, 0.48, 0.60, 0.72, 0.84)], 0.010, m["pole"], None, 6))
        g.append(V.grid("k_hfl", 90, 60, lambda u, v: (HX + np.cos(2 * PI * u) * (RH + 0.05) * v, np.sin(2 * PI * u) * (RH + 0.05) * v, 0.004 * V.nz(np.cos(2 * PI * u) * v * 3, np.sin(2 * PI * u) * v * 3, 1.2)), m["earth"]))
        # where the bed stood the floor is paler
        self.pale = V.grid("k_pale", 40, 60, lambda u, v: (HX - 0.44 + 0.88 * u + 0.018 * V.nz(u * 0 + 1, v * 9, 1.0) * (np.abs(u - 0.5) > 0.4), BYH + 0.02 + 1.86 * v + 0.018 * V.nz(u * 7, v * 0 + 2, 1.0) * (np.abs(v - 0.5) > 0.4), 0.006 + 0 * u), m["earthp"])
        g.append(self.pale)
        # a chest with a basin on it, a pot, a rolled mat, a stool with the candle
        k = self.kist = H.empty("k_kist", None, (HX - 1.42, 0.92, 0))
        k.rotation_euler.z = 0.96
        for c, s in (((0, 0, 0.24), (0.86, 0.42, 0.40)), ((0, 0, 0.455), (0.90, 0.46, 0.035)), ((0, -0.215, 0.24), (0.10, 0.012, 0.09))):
            V.box("k_ki", c, s, m["woodd"] if s[0] > 0.2 else m["brass"], 0.008).parent = k
        ring = lambda p, x=0.0, y=0.0, n=52: [[(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / n for i in range(n)]] for z, q in p]    # noqa: E731
        D.loft("k_basin", ring(((0.474, 0.110), (0.480, 0.118), (0.545, 0.175), (0.552, 0.190), (0.548, 0.172), (0.486, 0.112), (0.484, 0.002)), 0.12), m["enamel"], k)
        D.tube("k_basinr", [Vector((0.12 + C(a) * 0.189, S(a) * 0.189, 0.552)) for a in [2 * PI * i / 48 for i in range(49)]], 0.004, m["rim"], k)
        q = D.loft("k_mug", ring(((0.474, 0.034), (0.476, 0.040), (0.555, 0.041), (0.556, 0.037), (0.480, 0.034)), -0.24, -0.02), m["enamel"], k)
        q = H.empty("k_mat", None, (HX + 1.78, 0.70, 0))
        q.rotation_euler = (0.10, -0.13, 0)
        D.loft("k_matr", [[(C(a) * 0.075 * (1 + 0.12 * S(a * 3 + z * 2)), S(a) * 0.075, z) for a in [2 * PI * i / 30 for i in range(30)]] for z in (0.0, 0.3, 0.6, 0.9, 1.2)], m["thatch"], q)
        p = H.empty("k_pot", None, (HX - 1.50, -0.55, 0))
        D.loft("k_potb", ring(((0.050, 0.03), (0.055, 0.080), (0.110, 0.150), (0.190, 0.165), (0.260, 0.130), (0.275, 0.118), (0.292, 0.136), (0.286, 0.112), (0.20, 0.14), (0.10, 0.10))), m["black"], p, cap=False)
        for a in (0.4, 2.5, 4.6):
            D.tube("k_potl", [Vector((C(a) * 0.10, S(a) * 0.10, 0.10)), Vector((C(a) * 0.125, S(a) * 0.125, 0.0))], 0.014, m["black"], p)
        s = self.stool = H.empty("k_stool", None, (HX - 1.02, -0.46, 0))
        D.loft("k_stt", ring(((0.395, 0.150), (0.400, 0.158), (0.425, 0.158), (0.430, 0.150))), m["wood"], s)
        for a in (0.3, 2.4, 4.5):
            D.tube("k_stl", [Vector((C(a) * 0.10, S(a) * 0.10, 0.40)), Vector((C(a) * 0.150, S(a) * 0.150, 0.0))], 0.017, m["wood"], s)
        for e in (k, q, p, s):
            g += [o for o in fam(e) if o.type != "EMPTY"]
        self.cx, self.cy, self.cz = HX - 1.02, -0.46, 0.430
        w = dict(m, oak=m["enamel"])
        out, self.flame, self.cand = E.candle(self.cx, self.cy, self.cz, w)
        self.candle = [*out, self.flame]
        self.f0 = self.flame.location.copy()
        # her headscarf on a nail beside the door
        h = self.scarf = H.empty("k_scarf", None, (HX - 0.80, -1.965, 1.52))
        h.rotation_euler.z = PI + 0.39
        D.tube("k_nailw", [Vector((0, 0.05, 0.0)), Vector((0, -0.03, 0.012))], 0.004, m["black"], h)
        o = V.grid("k_scarfc", 60, 70, lambda u, v: ((u - 0.5) * (0.03 + 0.20 * v ** 0.7), -0.018 - 0.026 * np.sin(u * 19) * np.minimum(1, v * 2.5) - 0.012 * v, 0.008 - 0.46 * v - 0.05 * np.abs(u - 0.5) * v), m["doek"])
        o.parent = h
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
        self.sc_ = [q for q in fam(h) if q.type != "EMPTY"]
        # the hill in front of the door, the track down, the far side of the valley
        o = self.out = []
        gx = lambda y: 0.45 * np.sin(y * 0.055) + 0.020 * np.maximum(0, -y - 12) ** 1.35    # noqa: E731
        self.way = gx
        o.append(V.grid("k_grass", 120, 150, lambda u, v: (lambda x, y: (HX + x, y, ground(x, y) + 0.05 * V.nz(x, y, 0.45) - 0.006 - 0.10 * np.exp(-((np.abs(x - gx(y)) - 0.80) / 0.22) ** 2) * (y < -4)))((u - 0.5) * (9 + 110 * v ** 1.3), -2.36 - 95 * v ** 1.6), m["grass"]))
        for sd in (-1, 1):
            o.append(V.grid("k_rut", 9, 160, lambda u, v, sd=sd: (lambda y: (HX + gx(y) + sd * 0.80 + (u - 0.5) * 0.52 + 0.06 * V.nz(y, u * 3, 0.8), y, ground(0, y) - 0.020 + 0.02 * np.abs(u - 0.5)))(-2.40 - 88 * v ** 1.5), m["track"]))
        tuf = [D.tuft(random.Random(k), m["grass"], 34, 0.26 + 0.06 * k, 0.5) for k in range(3)]
        for k, me in enumerate(tuf):
            pass
        self.tuf = tuf
        for k in range(230):
            y = -2.9 - 34 * rng.random() ** 1.7
            x = rng.uniform(-1, 1) * (2.5 + 0.55 * -y)
            if abs(abs(x - float(gx(y))) - 0.80) < 0.42 or (abs(x) < 0.5 and y > -4):
                continue
            q = bpy.data.objects.new("k_tuft", tuf[k % 3] if isinstance(tuf[k % 3], bpy.types.Mesh) else tuf[k % 3].data)
            q.location, q.rotation_euler.z, q.scale = (HX + x, y, float(ground(x, y)) - 0.02), rng.uniform(0, 6), (1, 1, rng.uniform(0.7, 1.4))
            sc.collection.objects.link(q)
            o.append(q)
        for j, (yy, base, amp, f) in enumerate(((-150, -26, 9, 0.021), (-260, -26, 21, 0.013), (-420, -20, 36, 0.008))):
            o.append(V.grid("k_hill", 220, 8, lambda u, v, yy=yy, base=base, amp=amp, f=f, j=j: (lambda x: (HX + x, yy - 20 * v, (base + amp * (0.55 + V.nz(x, x * 0 + j * 7.3, f) + 0.30 * V.nz(x, x * 0 + j * 3.1, f * 3.4))) * v - 60 * (1 - v)))((u - 0.5) * -yy * 2.4), m["hill"]))
        for q in tuf:
            if not isinstance(q, bpy.types.Mesh):
                show([q], False)

    def set(self, on=True, t=0.0, candle=1.0, out=False, scarf=False, pale=False):
        show(self.g, on), show(self.out, on and out), show(self.sc_, on and scarf)
        if not pale:
            show([self.pale], False)
        k = candle * (1 + 0.10 * S(t * 11.3) + 0.07 * S(t * 23.7 + 1) + 0.05 * S(t * 5.1))
        show(self.candle, on and candle > 0.02)
        self.cand.data.energy = 30.0 * k if on else 0.0
        self.flame.location = self.f0 + Vector((0.0, 0.0, 0.0))
        return k


# ---------------------------------------------------------------- a shadow that nobody throws
def _figure(path, arm):
    """Small, bent, a big round head, arms down to the ground. Drawn large and blurred, so it lies on the wall like a shadow."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("L", (900, 900), 0)
    d = ImageDraw.Draw(im)

    def limb(ps, w0, w1):
        n = 60
        ps = [Vector((x, y, 0)) for x, y in ps]
        q = D.bez(ps, n)
        for i, p in enumerate(q):
            r = (w0 + (w1 - w0) * i / n) / 2
            d.ellipse((p.x - r, p.y - r, p.x + r, p.y + r), fill=255)
    if not arm:
        limb(((455, 300), (400, 430), (445, 610)), 120, 150)     # a bent back
        limb(((450, 250), (455, 300), (440, 340)), 80, 90)
        hd = Image.new("L", (900, 900), 0)                       # a head like a river stone, bent forward
        ImageDraw.Draw(hd).ellipse((318, 78, 628, 290), fill=255)
        im.paste(255, (0, 0), hd.rotate(-17, center=(470, 185)))
        d = ImageDraw.Draw(im)
        for x in (390, 500):                                     # thin bent legs, long feet
            limb(((x + 10, 620), (x + 75, 720), (x - 5, 850)), 74, 40), limb(((x - 10, 868), (x + 60, 862), (x + 130, 874)), 38, 20)
        limb(((400, 380), (235, 520), (262, 770)), 58, 26)
        hx, hy, up = 262, 770, 1
    else:
        limb(((500, 390), (660, 480), (705, 250)), 56, 26)
        hx, hy, up = 705, 250, -1
    for k in range(4):                                           # long fingers
        limb(((hx, hy), (hx - 24 + 18 * k, hy + up * 55), (hx - 50 + 32 * k, hy + up * 104)), 20, 8)
    im = im.filter(ImageFilter.GaussianBlur(7))
    im.save(path)


class Shadow:
    """Lies on the round wall: figure and one arm that lifts."""

    def __init__(self, m, sc, tmp):
        self.o = []
        for k in (0, 1):
            p = f"{tmp}/k_shadow{k}.png"
            _figure(p, k)
            q = bpy.data.materials.new(f"k_shadow{k}")
            q.use_nodes = True
            nt = q.node_tree
            for n in list(nt.nodes):
                nt.nodes.remove(n)
            N = lambda s: nt.nodes.new("ShaderNode" + s)    # noqa: E731
            tx, tp, em, mx, out, mu = N("TexImage"), N("BsdfTransparent"), N("Emission"), N("MixShader"), N("OutputMaterial"), N("Math")
            tx.image = bpy.data.images.load(p)
            tx.image.colorspace_settings.name = "Non-Color"
            tx.extension = "CLIP"
            em.inputs[0].default_value, em.inputs[1].default_value = (0.012, 0.009, 0.010, 1), 0.35
            mu.operation = "MULTIPLY"
            nt.links.new(tx.outputs[0], mu.inputs[0]), nt.links.new(mu.outputs[0], mx.inputs[0]), nt.links.new(tp.outputs[0], mx.inputs[1]), nt.links.new(em.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs[0])
            me = bpy.data.meshes.new("k_shadowm")
            n = 24
            me.from_pydata([(0, 0, 0)] * (n * n), [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)])
            uv = me.uv_layers.new(name="uv")
            for lp, d_ in zip(me.loops, uv.data):
                d_.uv = ((lp.vertex_index % n) / (n - 1), (lp.vertex_index // n) / (n - 1))
            me.materials.append(q)
            ob = bpy.data.objects.new(f"k_shadow{k}", me)
            ob.visible_shadow = ob.visible_diffuse = False
            sc.collection.objects.link(ob)
            self.o.append((ob, me, mu, n))

    def set(self, a=0.0, z=0.0, h=0.95, k=0.0, lift=0.0, lean=0.0):
        """a: angle on the wall, z: ground, h: height of the figure, k: how dark, lift: the arm 0..1."""
        for j, (ob, me, mu, n) in enumerate(self.o):
            on = k > 0.01 and (j == 0 or lift > 0.01)
            show([ob], on)
            if not on:
                continue
            mu.inputs[1].default_value = float(k * (1 if j == 0 else lift))
            v = np.linspace(0, 1, n)
            U, W_ = np.meshgrid(v, v)
            U, W_ = U.ravel(), W_.ravel()
            s = h / 0.95                                        # the picture is a little higher than the figure
            aa = a - (U - 0.5) * s / RH - lean * W_ * 0.1
            r = RH - 0.022 - 0.006 * j + 0 * U
            P = np.stack([HX + np.cos(aa) * r, np.sin(aa) * r, z - 0.03 + s * W_], 1)
            me.vertices.foreach_set("co", P.astype(np.float32).ravel())
            me.update()


# ---------------------------------------------------------------- Gogo
class Gogo:
    """An old woman in blue printed cotton, a yellow headscarf, a grey cardigan. She sits."""

    def __init__(self, m):
        g = self.g = R.Girl(dict(m), "go", True, True, {}, 4)
        g.wear("", True)
        hc = g.hc

        def wrap(u, v):                                          # the scarf: a cap that comes down behind, folds running to the knot
            a = 2 * PI * u - PI / 2
            fr = 0.5 - 0.5 * np.sin(a)                           # 1 in front, 0 behind
            lo = 1.02 * (1 - fr) + 0.36 * fr                     # radians above/below the middle
            ph = PI / 2 - (PI / 2 + (lo * 0 + np.where(fr > 0, -0.36 * fr + 0.62 * (1 - fr), 0.62))) * v
            f = 1 + 0.018 * np.sin(ph * 26 + 3 * np.cos(a)) * np.clip(v * 3, 0, 1) + 0.022 * V.nz(np.cos(a) * 1.5, np.sin(a) * 1.5 + ph, 1.0)
            return hc.x + 0.0915 * np.cos(ph) * np.cos(a) * f, hc.y + 0.004 + 0.1100 * np.cos(ph) * np.sin(a) * f, hc.z + 0.004 + 0.134 * np.sin(ph) * f
        o = V.grid("go_doek", 110, 60, wrap, m["doek"])
        o.parent = g.head
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        rm = []
        for i in range(61):                                      # its rolled edge
            a = 2 * PI * i / 60 - PI / 2
            fr = 0.5 - 0.5 * S(a)
            ph = -(-0.36 * fr + 0.62 * (1 - fr))
            rm.append(Vector((hc.x + 0.0925 * C(ph) * C(a), hc.y + 0.004 + 0.1112 * C(ph) * S(a), hc.z + 0.004 + 0.134 * S(ph))))
        E.tubes("go_doekr", [[tuple(p) for p in rm]], 0.0075, m["doek"], g.head, 10)
        for s in (-1, 1):                                        # the knot over the forehead
            rows = []
            for j in range(14):
                u = j / 13
                c = hc + Vector((s * (0.004 + 0.052 * u), -0.094 - 0.012 * S(PI * u), 0.098 + 0.030 * u - 0.020 * u * u))
                w, h = 0.010 + 0.022 * u ** 0.8 * (1 - 0.35 * u ** 4), 0.010 + 0.006 * u
                rows.append([tuple(c + Vector((0.25 * s * S(a) * w, C(a) * h, S(a) * w))) for a in [2 * PI * i / 22 for i in range(22)]])
            D.loft("go_knot", rows, m["doek"], g.head)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=14, radius=0.017, location=hc + Vector((0, -0.098, 0.098)))
        q = bpy.context.object
        q.name, q.parent = "go_knotb", g.head
        q.data.materials.append(m["doek"])
        self.feet = [H.empty("go_ft") for _ in (0, 1)]
        for e, s_ in zip(self.feet, (-1, 1)):
            B.foot(e, s_, m["old"], m["nail"])
        self.jaw = None
        self.hide()

    def hide(self):
        self.g.hide()
        for e in self.feet:
            e.matrix_world = FAR
        show(self.parts(), False)

    def parts(self):
        return self.g.parts() + [o for e in self.feet for o in fam(e) if o.type != "EMPTY"]

    def pose(self, M, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), look=(0, 0), lids=0.75, smile=0.25, hint=(0.55, 0.45, -0.60), swing=0.0):
        show(self.parts(), True)
        self.g.wear("", True)
        self.g.pose(M, nod=nod, turn=turn, tilt=tilt, hands=hands, hint=hint)
        self.g.look(look[0], look[1], lids, smile)
        for e, s in zip(self.feet, (-1, 1)):
            e.matrix_world = M @ tr((s * 0.085, -0.500 + 0.02 * s, -0.590)) @ rot(0.16 + swing * s, 4, "X")


# ---------------------------------------------------------------- the one under the bed
class Toko:
    """In the frame of the bed: foot end y = 0, floor z = 0. He fills what is there: back against the slats, legs out in front."""

    def __init__(self, m, name="tk"):
        r = self.root = H.empty(name + "_root")
        self.leg = [H.empty(f"{name}_leg", r) for _ in (0, 1)]
        self.toes = []
        self.fold = H.empty(name + "_fold", r)
        self.head = H.empty(name + "_head", r, (0.02, 0.40, 0.62))
        cl = m["clay"]
        ball = lambda c, q, k=1.0, n=26: [[tuple(Vector(c) + Vector((q[0] * S(p) * C(a), q[1] * S(p) * S(a), q[2] * C(p)))) for a in [2 * PI * i / n for i in range(n)]] for p in [PI * (j + 0.02) / 18.04 for j in range(19)]]    # noqa: E731

        def limb(ps, rad, flat=1.0, n=22, k=30):
            ps = D.bez([Vector(p) for p in ps], k)
            out = []
            for i, p in enumerate(ps):
                d = (ps[min(k, i + 1)] - ps[max(0, i - 1)]).normalized()
                x = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.85 else Vector((0, 1, 0))).normalized()
                y = x.cross(d)
                q = float(np.interp(i / k, np.linspace(0, 1, len(rad)), rad)) * (1 if 0 < i < k else 0.5)
                out.append([tuple(p + x * C(a) * q + y * S(a) * q * flat) for a in [2 * PI * j / n for j in range(n)]])
            return out

        def skin(nm, parts, par, vox=0.011, it=5):
            bm = bmesh.new()
            for rows in parts:
                vs = [[bm.verts.new(p) for p in q] for q in rows]
                n = len(rows[0])
                fs = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(vs, vs[1:]) for i in range(n)] + [bm.faces.new(vs[-1]), bm.faces.new(vs[0][::-1])]
                bmesh.ops.recalc_face_normals(bm, faces=fs)
            o = D.obj(nm, bm, cl, par)
            q = o.modifiers.new("r", "REMESH")
            q.mode, q.voxel_size, q.use_smooth_shade = "VOXEL", vox, True
            q = o.modifiers.new("s", "SMOOTH")
            q.factor, q.iterations = 0.5, it
            return o
        ribs = []
        for k in range(6):                                       # the bones of the back show
            y = 1.28 - 0.115 * k
            z = 0.56 + 0.085 * k - 0.0125 * k * k
            ribs.append(ball((0, y, z + 0.115), (0.026, 0.034, 0.024), n=14))
        body = [limb(((0, 1.50, 0.16), (0, 1.34, 0.36), (0, 1.02, 0.62), (0, 0.74, 0.725), (0, 0.55, 0.68)), (0.150, 0.185, 0.200, 0.190, 0.110), 0.86, 34), limb(((-0.27, 0.70, 0.68), (0, 0.76, 0.735), (0.27, 0.70, 0.68)), (0.075, 0.120, 0.075)),
                limb(((0, 0.62, 0.70), (0.01, 0.52, 0.67), (0.02, 0.41, 0.61)), (0.088, 0.066, 0.070)), *ribs]
        for s in (-1, 1):                                        # shoulder, elbow, wrist
            body += [limb(((s * 0.255, 0.70, 0.675), (s * 0.365, 0.50, 0.50), (s * 0.405, 0.33, 0.400)), (0.066, 0.050, 0.042)), limb(((s * 0.405, 0.33, 0.400), (s * 0.31, 0.16, 0.330), (s * 0.190, 0.030, 0.290)), (0.043, 0.038, 0.026)), ball((s * 0.410, 0.325, 0.398), (0.043, 0.043, 0.043), n=16)]
        self.body = skin(name + "_body", body, r)
        hd = [ball((0, 0.010, 0.0), (0.172, 0.158, 0.112)), ball((0, -0.045, -0.022), (0.150, 0.125, 0.078)), ball((0, 0.05, -0.060), (0.085, 0.090, 0.070))]
        for s in (-1, 1):                                        # a river stone; the eyes sit on it like those of a mudskipper
            hd += [ball((s * 0.104, -0.074, 0.058), (0.050, 0.050, 0.046))]
        self.hd = skin(name + "_hd", hd, self.head, 0.0075, 6)
        self.eyes = []
        for s in (-1, 1):
            e = H.empty(name + "_eye", self.head, (s * 0.108, -0.092, 0.066))
            e.rotation_euler.z = s * 0.30
            for nm, q, at, mt in (("eyeb", 0.0365, (0, 0, 0), "eyeb"), ("gl", 0.0050, (-0.0115, -0.0335, 0.0130), "glint"), ("gl", 0.0021, (0.0100, -0.0350, -0.0090), "glint")):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=q, location=at)
                o = bpy.context.object
                o.name, o.parent = f"{name}_{nm}", e
                o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
                o.data.materials.append(m[mt])
            self.eyes.append(e)
        for e, s in zip(self.leg, (-1, 1)):                      # thigh, knee, a very long shin, the foot on its heel
            skin(name + "_shin", [limb(((s * 0.11, 1.42, 0.17), (s * 0.20, 1.05, 0.30), (s * 0.235, 0.74, 0.355)), (0.090, 0.075, 0.056)), limb(((s * 0.235, 0.74, 0.355), (s * 0.225, 0.30, 0.240), (s * 0.205, -0.24, 0.104)), (0.056, 0.050, 0.036)), ball((s * 0.236, 0.735, 0.362), (0.058, 0.060, 0.056), n=16)], e)
            f = H.empty(name + "_foot", e)
            B.foot(f, s, cl, m["claynail"], 0.022)
            f.matrix_local = tr((s * 0.205, -0.300, 0.103)) @ rot(s * 0.24, 4, "Y") @ rot(-PI / 2 - 0.10, 4, "X") @ Matrix.Scale(1.52, 4)
            t_ = H.empty(name + "_toes", f)
            for c in [c for c in f.children if c != t_]:
                c.parent = t_
            self.toes.append(t_)
        for s in (-1, 1):                                        # the same legs, drawn up
            skin(name + "_shinf", [limb(((s * 0.12, 1.30, 0.16), (s * 0.22, 0.86, 0.50), (s * 0.215, 0.44, 0.640)), (0.085, 0.072, 0.054)), limb(((s * 0.215, 0.44, 0.640), (s * 0.225, 0.36, 0.35), (s * 0.170, 0.300, 0.09)), (0.054, 0.048, 0.036)), ball((s * 0.216, 0.435, 0.645), (0.056, 0.056, 0.056), n=16)], self.fold)
            f = H.empty(name + "_footf", self.fold)
            B.foot(f, s, cl, m["claynail"], 0.022)
            f.matrix_local = tr((s * 0.170, 0.255, 0.0)) @ rot(s * 0.14, 4, "Z") @ Matrix.Scale(1.52, 4)
        self.hand = [B.Hand(name + "_h", cl, m["claynail"], s=-s, size=1.38, long=1.42, thin=0.86, knob=0.26, arm=0.10) for s in (-1, 1)]
        self.brick = brick(m, name + "_brick", 77, True)
        self.legs_ = [o for e in self.leg for o in fam(e) if o.type != "EMPTY"]
        self.fold_ = [o for o in fam(self.fold) if o.type != "EMPTY"]
        self.rest = [self.body] + [o for o in fam(self.head) if o.type != "EMPTY"]
        self.hide()

    def hide(self):
        self.root.matrix_world = FAR
        show(self.legs_ + self.fold_ + self.rest + [self.brick], False)
        for h in self.hand:
            h.place()

    def pose(self, M, legs=None, folded=False, head=(0, 0, 0), open_=1.0, hold=True, body=True, curl=0.55, big=1.0):
        """legs: (left, right) how far each is out, 0..1, or None. head: nod, tilt, turn. open_: the eyes."""
        self.root.matrix_world = M
        show(self.rest, body), show(self.legs_, legs is not None), show(self.fold_, folded), show([self.brick], hold)
        if legs is not None:
            for e, u in zip(self.leg, legs):
                e.location = (0, 0.50 * (1 - u), 0)
        self.head.rotation_euler, self.head.scale = head, (big, big, big)
        for e in self.eyes:
            e.scale = (1, 1, max(0.03, open_))
        if not body:
            for h in self.hand:
                h.place()
            return
        bpy.context.view_layer.update()
        for h, s in zip(self.hand, (-1, 1)):
            G = B.grip((s * 0.196, 0.036, 0.296), (-s * 0.34, -0.93, 0.06), (-s * 0.93, 0.34, 0.0)) if hold else B.grip((s * 0.185, 0.030, 0.290), (-s * 0.50, 0.55, -0.62), (-s * 0.62, 0.62, 0.10))
            h.set((curl, curl + 0.05, curl + 0.08, curl + 0.06), 0.30)
            h.place(M @ G)
        if hold:
            self.brick.matrix_world = M @ tr((0, -0.075, 0.300)) @ rot(0.05, 4, "Z") @ rot(-0.10, 4, "X")

    def parts(self):
        return self.rest + self.legs_ + self.fold_


class Reach:
    """Only a hand and a long forearm, for the times when that is all you see. size: 1.38 now, 0.62 then."""

    def __init__(self, m, name, s, size):
        self.h = B.Hand(name, m["clay"], m["claynail"], s=s, size=size, long=1.45, thin=0.84, knob=0.28, arm=0.40)
        co = np.zeros(len(self.h.me.vertices) * 3)
        self.h.me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        z0 = co[:, 2].min()
        q = co[co[:, 2] < z0 + 0.02]
        r0, c = float((q[:, 0].max() - q[:, 0].min()) / 2), q.mean(0)
        ps = D.bez([Vector(p) for p in ((c[0], c[1], z0 + 0.10), (c[0], c[1], z0 - 0.02), (c[0] - 0.03, c[1] - 0.03, z0 - 0.15), (c[0] - 0.34, c[1] - 0.16, z0 - 0.17), (c[0] - 1.95, c[1] - 0.62, z0 - 0.05))], 40)
        rows = []
        for i, p in enumerate(ps):                               # elbow and upper arm, for when the forearm alone would end in the air
            d = (ps[min(40, i + 1)] - ps[max(0, i - 1)]).normalized()
            x = d.cross(Vector((0, 1, 0))).normalized()
            w = r0 * (1.03 + 0.34 * math.exp(-((i - 13) / 4.5) ** 2) + 0.004 * i)
            rows.append([tuple(p + x * C(a) * w + d.cross(x) * S(a) * w) for a in [2 * PI * j / 28 for j in range(28)]])
        self.up = D.loft(name + "_up", rows, m["clay"], self.h.root)

    def set(self, M=None, curl=0.3, thumb=0.2, spread=0.0, up=False):
        show([self.up], up and M is not None)
        c = curl if isinstance(curl, (tuple, list)) else (curl, curl + 0.03, curl + 0.05, curl + 0.02)
        self.h.set(tuple(min(1.0, max(0.0, q)) for q in c), thumb)
        self.h.place(M)


class Shins:
    """Your own feet beside the bed, in pyjama trousers. set([matrix of each ankle on the floor])."""

    def __init__(self, m):
        self.e = [H.empty("k_me_ft") for _ in (0, 1)]
        for e, s in zip(self.e, (-1, 1)):
            B.foot(e, s, m["me"], m["men"])
            rows = []
            for j in range(34):
                u = j / 33
                z, r = 0.085 + 0.62 * u, 0.062 + 0.026 * u
                rows.append([(C(a) * r * (1 + 0.035 * noise.noise((C(a) * 2, S(a) * 2, z * 14 + s))) + 0.004 * S(z * 40 + a), 0.022 + 0.02 * u + S(a) * r * 1.08, z + (0.006 * S(a * 3) if j == 0 else 0)) for a in [2 * PI * i / 54 for i in range(54)]])
            D.loft("k_me_leg", rows, m["pj"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003

    def set(self, Ms=None, *a):
        for k, e in enumerate(self.e):
            e.matrix_world = FAR if Ms is None else Ms[k]
            show([o for o in fam(e) if o.type != "EMPTY"], Ms is not None)


def sleeper(m):
    """The back of a head on the pillow, short hair, a shoulder in a grey shirt. In the frame of the bed."""
    e = H.empty("k_slp")
    c = Vector((0.03, 1.56, TOP + 0.170))
    M = tr(c) @ rot(1.15, 4, "Z") @ rot(0.25, 4, "X")
    out = []
    for nm, q, off, mt, lo in (("k_slph", (0.082, 0.100, 0.118), (0, 0, 0), "me", 0.0), ("k_slpc", (0.087, 0.105, 0.112), (0, 0.010, 0.012), "crop", 0.35)):
        rows = []
        for j in range(40):
            p = PI * (j + 0.02) / 39.04
            rows.append([tuple(M @ (Vector(off) + Vector((q[0] * S(p) * C(a), q[1] * S(p) * S(a), q[2] * C(p))) * (1 + (0.012 * noise.noise((C(a) * S(p) * 14, S(a) * S(p) * 14, C(p) * 14)) if lo else 0)))) for a in [2 * PI * i / 56 for i in range(56)]])
        out.append(D.loft(nm, rows, m[mt], e))
    for s in (-1, 1):
        out.append(D.loft("k_slpe", [[tuple(M @ Vector((s * (0.080 + 0.016 * k), 0.004 + 0.018 * C(a) * q, -0.010 + 0.030 * S(a) * q))) for a in [2 * PI * i / 20 for i in range(20)]] for k, q in ((0, 0.6), (0.5, 1.0), (1, 0.9), (1.05, 0.2))], m["me"], e))
    out.append(D.tube("k_slpn", [M @ Vector((0, 0.02, -0.06)), Vector((0.02, 1.42, TOP + 0.13)), Vector((0.0, 1.30, TOP + 0.09))], 0.052, m["me"], e))
    rows = []
    for j in range(24):
        u = -1 + 2 * j / 23
        q = max(0.02, 1 - abs(u) ** 3) ** 0.5
        rows.append([(u * 0.215, 1.285 + 0.12 * C(a) * q, TOP + 0.075 + 0.085 * S(a) * q * (1 + 0.08 * noise.noise((u * 5, C(a) * 2, S(a) * 2)))) for a in [2 * PI * i / 40 for i in range(40)]])
    out.append(D.loft("k_slps", rows, m["pj"], e))
    for o in out:
        o.parent = None
    return out


def blankside(m):
    """The rim of the mattress and the blanket right under your eyes when you look over the edge."""
    me = bpy.data.meshes.new("k_none")
    o = bpy.data.objects.new("k_none", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def city(m, rng):
    import lift as L
    c = L.City(m, rng, -27.0, 24.0)
    return c

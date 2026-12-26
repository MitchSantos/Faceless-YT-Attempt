"""EP71: an old town of tall mud houses, white window frames, turquoise doors, and a neighbour of whom there is only half.

A half figure is a whole one, sawn through its middle: closed parts get a cut face with layers of sand in it, single hairs simply end there.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import banya as BN
import basso as BS
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import detail as D
import eire as E
import gott as GT
import hag as H
import hameln as HA
import mere as ME
import punso as PU
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
LW = 1.15                                                       # half the width of the lane
YD = 9.0                                                        # his door, at the end of it
YC, YE = 0.0, 1.9                                               # the side alley on the right: from, to
BX_, MX_, HX_ = 60.0, 100.0, 140.0                              # the oven, the mirrors, our house


# ---------------------------------------------------------------- mud, whitewash, wood, sand
def _nodes(m):
    nt = m.node_tree
    return nt, (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new, nt.nodes["Principled BSDF"]


def mud(name, a, b, white=None, foot=0.55, wcol=(0.70, 0.675, 0.615), straw=1.0):
    """Mud plaster smoothed by hand: clouds of two colours, cracks, chaff, long finger marks; white above the height `white`, with runs. Object z is the height."""
    m = D.mat(name, a, 0.96, b, 1.5, 0.30)
    nt, N, ln, p = _nodes(m)
    src = p.inputs["Base Color"].links[0].from_socket
    tc, sx, mp, n1, n2, vo = (N(q) for q in ("TexCoord", "SeparateXYZ", "Mapping", "TexNoise", "TexNoise", "TexVoronoi"))
    ln(tc.outputs["Object"], sx.inputs[0]), ln(tc.outputs["Object"], mp.inputs[0])

    def M(op, *v, clamp=False):
        q = N("Math")
        q.operation, q.use_clamp = op, clamp
        for i, w in enumerate(v):
            if isinstance(w, (int, float)):
                q.inputs[i].default_value = w
            else:
                ln(w, q.inputs[i])
        return q.outputs[0]
    mp.inputs["Scale"].default_value = (5.0, 5.0, 13.0)          # strokes of a hand, nearly level
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Distortion"].default_value = 1.0, 5, 1.4
    ln(mp.outputs[0], n1.inputs["Vector"])
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 95, 4
    ln(tc.outputs["Object"], n2.inputs["Vector"])
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 2.6
    wv = N("VectorMath")
    wv.operation = "ADD"
    nv = N("TexNoise")
    nv.inputs["Scale"].default_value = 3.1
    ln(tc.outputs["Object"], nv.inputs["Vector"])
    sc_ = N("VectorMath")
    sc_.operation = "SCALE"
    sc_.inputs["Scale"].default_value = 0.35
    ln(nv.outputs["Color"], sc_.inputs[0]), ln(tc.outputs["Object"], wv.inputs[0]), ln(sc_.outputs[0], wv.inputs[1]), ln(wv.outputs[0], vo.inputs["Vector"])
    crack = M("SUBTRACT", 1.0, M("MULTIPLY", vo.outputs["Distance"], 55.0, clamp=True))
    mask = M("MULTIPLY", crack, M("MULTIPLY", M("SUBTRACT", n1.outputs["Fac"], 0.42), 5.0, clamp=True))
    dk = N("MixRGB")
    dk.blend_type = "MULTIPLY"
    dk.inputs["Color2"].default_value = (0.50, 0.44, 0.40, 1)
    ln(M("MULTIPLY", mask, 0.75), dk.inputs["Fac"]), ln(src, dk.inputs["Color1"])
    ch = N("MixRGB")                                            # chaff in it
    ch.inputs["Color2"].default_value = (min(1, a[0] * 1.55), min(1, a[1] * 1.6), min(1, a[2] * 1.6), 1)
    ln(M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", n2.outputs["Fac"], 0.62), 9.0, clamp=True), 0.55 * straw), ch.inputs["Fac"]), ln(dk.outputs[0], ch.inputs["Color1"])
    last = ch.outputs[0]
    lo = N("MixRGB")                                            # the splashes of the rain, down where the feet are
    lo.blend_type = "MULTIPLY"
    lo.inputs["Color2"].default_value = (0.72, 0.66, 0.60, 1)
    ln(M("MULTIPLY", M("SUBTRACT", M("ADD", foot, M("MULTIPLY", M("SUBTRACT", n1.outputs["Fac"], 0.5), 0.7)), sx.outputs["Z"]), 3.0, clamp=True), lo.inputs["Fac"]), ln(last, lo.inputs["Color1"])
    last = lo.outputs[0]
    if white is not None:
        run, mr = N("TexNoise"), N("Mapping")                   # whitewash that ran down
        mr.inputs["Scale"].default_value = (9.0, 9.0, 0.55)
        ln(tc.outputs["Object"], mr.inputs[0]), ln(mr.outputs[0], run.inputs["Vector"])
        run.inputs["Scale"].default_value, run.inputs["Detail"].default_value = 1.0, 4
        w = N("MixRGB")
        w.inputs["Color2"].default_value = (*wcol, 1)
        h = M("ADD", sx.outputs["Z"], M("MULTIPLY", M("SUBTRACT", run.outputs["Fac"], 0.42), 1.5))
        ln(M("MULTIPLY", M("SUBTRACT", h, white), 14.0, clamp=True), w.inputs["Fac"]), ln(last, w.inputs["Color1"])
        last = w.outputs[0]
    ln(last, p.inputs["Base Color"])
    bm = N("Bump")
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = 0.42, 0.013
    ln(M("SUBTRACT", M("ADD", M("MULTIPLY", n1.outputs["Fac"], 0.9), M("MULTIPLY", n2.outputs["Fac"], 0.10)), M("MULTIPLY", mask, 0.30)), bm.inputs["Height"])
    ln(bm.outputs[0], p.inputs["Normal"])
    p.inputs["Specular IOR Level"].default_value = 0.10
    return m


def paintwood(name, a, b, bare=(0.230, 0.140, 0.080), along="z", wear=0.50):
    """Painted boards; the paint is gone where hands and sun get at it."""
    m = U._wood(name + "_w", bare, tuple(0.55 * q for q in bare), along, 1.0, 0.5)
    m.name = name
    nt, N, ln, p = _nodes(m)
    src = p.inputs["Base Color"]
    tc, n1, n2, mp, mx, mr, c2 = (N(q) for q in ("TexCoord", "TexNoise", "TexNoise", "Mapping", "MixRGB", "MapRange", "MixRGB"))
    ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], mp.inputs[0])
    s = [26.0, 26.0, 26.0]
    s["xyz".index(along)] = 1.6
    mp.inputs["Scale"].default_value = s
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value = 3.2, 8, 0.72
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 1.0, 5
    ln(mp.outputs[0], n2.inputs["Vector"])
    ad = N("Math")
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.55
    ln(n2.outputs["Fac"], ad.inputs[0]), ln(n1.outputs["Fac"], ad.inputs[2])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.38 + wear * 0.60, 0.42 + wear * 0.60 + 0.03
    ln(ad.outputs[0], mr.inputs["Value"])
    c2.inputs["Color1"].default_value, c2.inputs["Color2"].default_value = (*a, 1), (*b, 1)
    ln(n2.outputs["Fac"], c2.inputs["Fac"])
    ln(mr.outputs[0], mx.inputs["Fac"]), ln(c2.outputs[0], mx.inputs["Color1"])
    if src.is_linked:
        ln(src.links[0].from_socket, mx.inputs["Color2"])
    else:
        mx.inputs["Color2"].default_value = (*bare, 1)
    ln(mx.outputs[0], src)
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.62, 0.30
    return m


SANDS = ((0.62, 0.42, 0.22), (0.50, 0.27, 0.13), (0.70, 0.55, 0.36), (0.40, 0.17, 0.09), (0.74, 0.62, 0.44), (0.56, 0.33, 0.16), (0.30, 0.13, 0.08), (0.66, 0.47, 0.27))


def strata(name="wd_sand"):
    """What is inside him: sand, in layers, like a cut through a hill. Reads object z (metres)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, N, ln, p = _nodes(m)
    tc, sx, n1, n2, n3, ad, ml, fr, rp, mx, bm, a2 = (N(q) for q in ("TexCoord", "SeparateXYZ", "TexNoise", "TexNoise", "TexNoise", "Math", "Math", "Math", "ValToRGB", "MixRGB", "Bump", "Math"))
    ge = N("NewGeometry")
    vt = N("VectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "POINT", "WORLD", "OBJECT"
    ln(ge.outputs["Position"], vt.inputs[0])
    ln(tc.outputs["Object"], sx.inputs[0]), ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"]), ln(tc.outputs["Object"], n3.inputs["Vector"])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 5.5, 3
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 900, 2
    n3.inputs["Scale"].default_value, n3.inputs["Detail"].default_value = 60, 4
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.085
    ln(n1.outputs["Fac"], ad.inputs[0]), ln(sx.outputs["Z"], ad.inputs[2])
    ml.operation, ml.inputs[1].default_value = "MULTIPLY", 3.9     # one round of the colours in 26 cm
    ln(ad.outputs[0], ml.inputs[0])
    fr.operation = "FRACT"
    ln(ml.outputs[0], fr.inputs[0]), ln(fr.outputs[0], rp.inputs[0])
    rp.color_ramp.interpolation = "LINEAR"
    e = rp.color_ramp.elements
    at = (0.0, 0.15, 0.26, 0.40, 0.50, 0.66, 0.74, 0.90)
    e[0].position, e[0].color = 0.0, (*SANDS[0], 1)
    e[1].position, e[1].color = 1.0, (*SANDS[0], 1)
    for x, c, c0 in zip(at[1:], SANDS[1:], SANDS):
        for x_, c_ in ((x - 0.012, c0), (x + 0.012, c)):
            q = e.new(x_)
            q.color = (*c_, 1)
    q = e.new(0.985)
    q.color = (*SANDS[-1], 1)
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.55
    gr = N("MapRange")
    gr.inputs["From Min"].default_value, gr.inputs["From Max"].default_value, gr.inputs["To Min"].default_value, gr.inputs["To Max"].default_value = 0.30, 0.70, 0.35, 1.45
    gr.clamp = False
    ln(n2.outputs["Fac"], gr.inputs["Value"]), ln(rp.outputs[0], mx.inputs[1]), ln(gr.outputs[0], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    a2.operation, a2.inputs[1].default_value = "MULTIPLY_ADD", 0.35
    ln(n2.outputs["Fac"], a2.inputs[0]), ln(n3.outputs["Fac"], a2.inputs[2]), ln(a2.outputs[0], bm.inputs["Height"])
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = 0.8, 0.004
    ln(bm.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 1.0, 0.05
    return m


_HALF = {}


def halfmat(m):
    """The same material, but nothing of it left where object x > 0. For hairs, lashes, brows."""
    if m.name in _HALF:
        return _HALF[m.name]
    q = m.copy()
    q.name = m.name + "_half"
    nt = q.node_tree
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    ou = next(o for o in nt.nodes if o.type == "OUTPUT_MATERIAL")
    was = ou.inputs["Surface"].links[0].from_socket
    tc, sx, gt, tp, mx = N("TexCoord"), N("SeparateXYZ"), N("Math"), N("BsdfTransparent"), N("MixShader")
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.0
    ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["X"], gt.inputs[0]), ln(gt.outputs[0], mx.inputs[0]), ln(was, mx.inputs[1]), ln(tp.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    _HALF[m.name] = q
    return q


def sawn(me, sand, x=0.0, M=None, fill=True):
    """Mesh me without what lies at x > 0 (in the frame M maps the mesh to), with a face of sand where it was cut."""
    bm = bmesh.new()
    bm.from_mesh(me)
    if M is not None:
        bm.transform(M)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(x, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    ed = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid]
    if ed and fill:
        n = len(me.materials)
        deg = {}                                                # an open shell (a neck): close the line of the cut
        for e in ed:
            for v in e.verts:
                deg[v] = deg.get(v, 0) + 1
        odd = [v for v, k in deg.items() if k % 2]
        while len(odd) > 1:
            a = odd.pop()
            b = min(odd, key=lambda q: (q.co - a.co).length)
            odd.remove(b)
            if not bm.edges.get((a, b)):
                ed.append(bm.edges.new((a, b)))
        f = bmesh.ops.triangle_fill(bm, edges=ed, use_beauty=True, use_dissolve=False, normal=(1, 0, 0))
        for g in f["geom"]:
            if isinstance(g, bmesh.types.BMFace):
                g.material_index, g.smooth = n, False
                if g.normal.x < 0:
                    g.normal_flip()
    if M is not None:
        bm.transform(M.inverted())
    out = bpy.data.meshes.new(me.name + "_sawn")
    bm.to_mesh(out)
    bm.free()
    for q in me.materials:
        out.materials.append(q)
    out.materials.append(sand)
    return out


class Halved:
    """Takes a finished figure (Homem or Mor: .g Gent, .h RU.Head) and leaves its right half (own x < 0). Call .head() after every pose."""

    def __init__(self, p, sand, keep=()):
        self.p, g, h = p, p.g, p.h
        bpy.context.view_layer.update()
        R = g.root.matrix_world.inverted()
        gone = {o.name for e in list(g.arms[1]) + list(g.leg[1]) + [g.hands[1].root] for o in fam(e) if o.type != "EMPTY"}
        for q in gone:
            o = bpy.data.objects[q]
            if any(o is getattr(g.hands[1], a, None) for a in ("ob", "nob", "o", "no")):
                o.scale = (1e-5,) * 3                           # the hand writes its own mesh; it just must not be seen
            else:
                bpy.data.objects.remove(o)
        here = {o.name for e in list(g.arms[0]) + list(g.leg[0]) for o in fam(e)}
        z = g.zs                                                # sand up to the chin, where the collar stands open
        rows = [[(C(a) * q, 0.012 + S(a) * q * 1.02, h_) for a in [2 * PI * i / 36 for i in range(36)]] for q, h_ in ((0.076, z - 0.050), (0.078, z - 0.02), (0.074, z + 0.030), (0.058, z + 0.050), (0.050, z + 0.085))]
        D.loft("wd_plug", rows, sand, g.root)
        L = [o for o in fam(g.root) if o.type in ("MESH", "CURVE") and o.name not in here]
        big = lambda o: -(o.dimensions.y * o.dimensions.z)    # noqa: E731
        for i, o in enumerate(sorted(L, key=big)):
            deep = 0.0007 * i + (0.0016 if i else 0.0)                                   # the bigger ones lie on top: no two faces of sand in the same plane
            if o.type == "CURVE":
                o.data = o.data.copy()
                for i in range(len(o.data.materials)):
                    o.data.materials[i] = halfmat(o.data.materials[i])
                continue
            M = R @ o.matrix_world
            co = [(M @ v.co).x for v in o.data.vertices]
            if not co or min(co) > -1e-4:
                bpy.data.objects.remove(o)
            elif max(co) > 1e-4:
                o.data = sawn(o.data, sand, -min(deep, 0.006), M)
        for o in fam(h.root):
            if o.type not in ("MESH", "CURVE") or o is h.o:
                continue
            x = h.head.matrix_world.inverted() @ o.matrix_world @ V3((0, 0, 0))
            if x.x > 0.01:
                bpy.data.objects.remove(o) if "_eye" in o.name or "_lsh" in o.name else None
                continue
            if x.x < -0.01:
                continue
            if o.type == "MESH":
                o.data = sawn(o.data, sand, 0.0, None, False)
            else:
                for i in range(len(o.data.materials)):
                    o.data.materials[i] = halfmat(o.data.materials[i])
        self.sand = sand
        self.o = bpy.data.objects.new(h.name + "_half", bpy.data.meshes.new("wd_hh"))
        self.o.parent = h.o.parent
        self.o.matrix_parent_inverse, self.o.matrix_basis = h.o.matrix_parent_inverse, h.o.matrix_basis
        bpy.context.scene.collection.objects.link(self.o)
        h.o.hide_render = h.o.hide_viewport = True
        self.key = None

    def head(self):
        h = self.p.h
        v = np.empty(len(h.me.vertices) * 3, np.float32)
        h.me.vertices.foreach_get("co", v)
        k = hash(v.tobytes())
        if k == self.key:
            return
        self.key = k
        # the plane of the cut stays in the middle of the body; the head hardly turns
        was, self.o.data = self.o.data, sawn(h.me, self.sand, -0.0008)
        bpy.data.meshes.remove(was)


# ---------------------------------------------------------------- colours of the town
def mats():
    m = dict(PU.mats())
    b = BN.all_mats() if False else {}
    m.update(b)
    n = D.mat
    skin = lambda k, c: n(k, c, 0.5, tuple(0.82 * q for q in c), 26, 0.06)    # noqa: E731
    g = GT.land_mats(GT.mats())
    m.update({k: q for k, q in g.items() if k not in m})
    m.update(
        wmud=[mud("wd_mud0", (0.430, 0.285, 0.170), (0.345, 0.222, 0.130)), mud("wd_mud1", (0.470, 0.325, 0.205), (0.385, 0.255, 0.155)), mud("wd_mud2", (0.395, 0.250, 0.145), (0.310, 0.190, 0.108))],
        gyps=mud("wd_gyps", (0.700, 0.675, 0.615), (0.600, 0.570, 0.505), foot=-9, straw=0.15), dirt_=mud("wd_floor", (0.395, 0.275, 0.175), (0.310, 0.210, 0.130), foot=-9, straw=0.6),
        turq=paintwood("wd_turq", (0.030, 0.250, 0.245), (0.045, 0.330, 0.310), wear=0.62), turqx=paintwood("wd_turqx", (0.030, 0.250, 0.245), (0.045, 0.330, 0.310), along="x", wear=0.62), brow_=U._wood("wd_brow", (0.190, 0.105, 0.055), (0.100, 0.052, 0.027), "z", 1.0, 0.5),
        browx=U._wood("wd_browx", (0.190, 0.105, 0.055), (0.100, 0.052, 0.027), "x", 1.0, 0.5), stud=BI._metal(n("wd_stud", (0.300, 0.240, 0.150), 0.42, (0.170, 0.130, 0.080), 60, 0.3), 0.9),
        sand_=strata(), grit=n("wd_grit", (0.360, 0.215, 0.105), 1.0, (0.250, 0.135, 0.062), 300, 0.2),
        nbsk=skin("wd_nbsk", (0.440, 0.262, 0.165)), nnail_=n("wd_nail", (0.560, 0.370, 0.290), 0.35), mesk=skin("wd_mesk", (0.470, 0.290, 0.185)), momsk=skin("wd_momsk", (0.500, 0.315, 0.210)), basksk=skin("wd_baker", (0.390, 0.225, 0.140)),
        hblk=n("wd_hblk", (0.022, 0.015, 0.012), 0.8, (0.012, 0.009, 0.007), 90), hgry=n("wd_hgry", (0.250, 0.240, 0.225), 0.7, (0.150, 0.143, 0.133), 420),
        strp=VD.stripes("wd_strp", ((0.430, 0.420, 0.390), (0.430, 0.420, 0.390), (0.430, 0.420, 0.390), (0.085, 0.135, 0.240)), 0.046, "X", 0.10), vestm=n("wd_vest", (0.150, 0.085, 0.045), 1.0, (0.105, 0.058, 0.030), 260, 0.4),
        trs_=n("wd_trs", (0.170, 0.150, 0.125), 0.95, (0.130, 0.113, 0.094), 260, 0.3), sandal=n("wd_sandal", (0.130, 0.070, 0.036), 0.6, (0.080, 0.042, 0.022), 40, 0.2),
        mesl=n("wd_mesl", (0.560, 0.330, 0.085), 0.95, (0.470, 0.270, 0.065), 420, 0.25), flour=n("wd_flour", (0.720, 0.690, 0.630), 1.0, (0.560, 0.520, 0.460), 60, 0.3), apr_=n("wd_apr", (0.600, 0.580, 0.530), 0.95, (0.520, 0.500, 0.455), 260, 0.3),
        bshirt=n("wd_bsh", (0.070, 0.150, 0.240), 0.95, (0.050, 0.110, 0.180), 260, 0.3), dress=BT.chita("wd_dress", "red", 1.3), iris_=n("wd_iris", (0.090, 0.045, 0.022), 0.3, (0.050, 0.024, 0.012), 200),
        watch=BI._metal(n("wd_watch", (0.700, 0.690, 0.660), 0.25, (0.500, 0.490, 0.470), 60, 0.1), 1.0), dial=n("wd_dial", (0.700, 0.690, 0.650), 0.4), patch=n("wd_patch", (0.480, 0.110, 0.050), 1.0, (0.360, 0.080, 0.036), 300, 0.4),
        trunk_=n("wd_trunk", (0.200, 0.140, 0.090), 1.0, (0.115, 0.078, 0.048), 30, 0.8), frond_=n("wd_frond", (0.090, 0.165, 0.055), 0.6, (0.050, 0.100, 0.034), 20, 0.1),
        nap=n("wd_nap", (0.600, 0.570, 0.500), 0.95, (0.520, 0.490, 0.425), 330, 0.3), black_=n("wd_black", (0.003, 0.003, 0.0035), 1.0),
    )
    return m


# ---------------------------------------------------------------- people
class NbHead(BT.Cabeca):
    """Thick black hair with a parting exactly in the middle."""

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.1, 0))
        import ruban as RU
        c = V3(tuple(RU.SKULL))
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        line = lambda a: np.interp(abs(a), (0, 0.50, 0.85, 1.10, 1.34, 1.52, 1.68, 1.90, 2.2, 3.15), (0.66, 0.62, 0.46, 0.14, 0.00, 0.26, 0.16, -0.22, -0.52, -0.66))    # noqa: E731
        L, Wd = [], []
        for i in range(9800):
            s = 1 if i % 2 else -1                              # both sides alike
            if s < 0:
                a = abs(r.uniform(0.0, PI))
                e = line(a) + (1.52 - line(a)) * r.random() ** 1.05
                keep = (a, e, r.uniform(0.75, 1.15), r.normal(size=2))
            a, e, lk, jit = keep
            p = V3(self.on(d3(s * a, e), 0.0010))
            top = ease(e, 0.35, 0.95)
            ln = (0.012 + 0.036 * top) * lk
            pts, x = [], p.copy()
            for j in range(8):
                u = j / 7
                gg, n_, _, _ = self.tree.find_nearest(x)
                if n_.dot(gg - c) < 0:
                    n_ = -n_
                y = gg + n_ * (0.0012 + (0.0040 + 0.0120 * top) * S(PI * min(1, 0.12 + 0.78 * u)))
                pts.append(tuple(y))
                go = V3((s * (0.75 * top + 0.12), 0.42 - 0.75 * max(0, C(a)) * top * 0.7, -0.62)) + V3((0.10 * jit[0] * s, 0.10 * jit[1], 0))
                go = (go - n_ * go.dot(n_)).normalized()
                x = y + go * (ln / 7)
            L.append(pts), Wd.append(0.0008 + 0.0002 * lk)
        self.hair = [RU.strands(self.name + "_hair", np.array(L), Wd, m, self.head, 0.45)]
        rows = [[tuple(self.on(d3(-PI + 2 * PI * i / 96, b), 0.0018 if j else 0.0)) for j, b in enumerate(np.linspace(line(-PI + 2 * PI * i / 96) + 0.03, PI / 2, 40))] for i in range(97)]
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))


def homem(m, name, k, skin, shirt, trous, hair, head=None, sculpt="deacon", warp=(), seed=31):
    """BT.Homem in this town's clothes: no hat, sandals."""
    was = BT.Cabeca
    BT.Cabeca = head or GT.GO.NaHead
    try:
        p = BT.Homem(dict(m, leath=m["sandal"], menail=m["nnail_"], bhair=m[hair], iris=m["iris_"], ivory=m["ivory"], straw_=m["vestm"]), name, k, skin, shirt, trous, hair, sculpt, warp, seed=seed)
    finally:
        BT.Cabeca = was
    for o in list(p.hat.children_recursive):
        bpy.data.objects.remove(o)
    p.tt = [o for o in fam(p.h.root) if "_teeth" in o.name]
    return p


def wrist(m, h, par=None):
    """A wristwatch on hand h (B.Hand): strap, case, white dial with two hands."""
    e = H.empty("wd_wat", h.root)
    D.loft("wd_wst", [[(C(a) * (0.0315 + q), S(a) * (0.0235 + q), z) for a in [2 * PI * i / 40 for i in range(40)]] for q, z in ((0.0, -0.030), (0.0022, -0.0285), (0.0022, -0.0115), (0.0, -0.010))], m["sandal"], e, cap=False)
    d = H.empty("wd_wdi", e, (0, 0.0270, -0.020))
    lathe("wd_wca", [(0.0, -0.001), (0.0150, -0.001), (0.0165, 0.001), (0.0165, 0.0052), (0.0145, 0.0062), (0.0140, 0.0050)], m["watch"], d, (0, 0, 0), n=36, cap=False).matrix_local = rot(-PI / 2, 4, "X")
    lathe("wd_wdl", [(0.0, 0.0046), (0.0142, 0.0046)], m["dial"], d, (0, 0, 0), n=30, cap=False).matrix_local = rot(-PI / 2, 4, "X")
    for a, L in ((0.9, 0.0105), (2.6, 0.0072)):
        bx("wd_whn", (0, 0, 0), (0.0012, 0.0006, L), m["black_"], d, 0.0).matrix_local = rot(a, 4, "Y") @ tr((0, 0.0052, L / 2))
    return e


class Nachbar:
    """The neighbour. half=False: all of him (never shown). pose(M, face, **pose words of Gent)."""

    def __init__(self, m, half=True):
        p = self.p = homem(m, "nb", 1.05, (0.440, 0.262, 0.165), "strp", "trs_", "hblk", NbHead, "deacon", (((0.055, -0.045, -0.055), (0.004, -0.001, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, 0.004, 0.002), 0.018), ((0.050, -0.055, -0.045), (0.002, -0.002, 0.0), 0.026)), 33)
        g = p.g
        for o in list(fam(g.root)):
            if o.name.startswith(("l_button",)):
                bpy.data.objects.remove(o)
        plain = D.mat("wd_plain", (0.430, 0.420, 0.390), 0.95, (0.385, 0.375, 0.345), 260, 0.3)
        for o in fam(g.root):                                   # the stripes would lie across the round of the shoulder
            if "_sh" in o.name and o.type == "MESH":
                o.data.materials.clear(), o.data.materials.append(plain)
        self.w = [wrist(m, g.hands[0])]
        self.half = Halved(p, m["sand_"]) if half else None
        self.g, self.h = p.g, p.h
        self.eye = V3((0, 0, 1.6))
        self.hide()

    def objs(self):
        return [o for o in [*self.p.objs(), *(o for h in self.g.hands for o in fam(h.root) if o.type != "EMPTY")] if o is not self.h.o]

    def hide(self):
        self.p.hide()

    def pose(self, M, face=None, **kw):
        kw.setdefault("feet", ((-0.088, 0.0, 0, 0), (0.095, -0.02, 0, 0)))
        self.p.pose(M, face, None, **kw)
        for o in self.p.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.16
        if self.half:
            self.half.head()
        self.T = self.g.T
        self.eye = self.p.eye


class Mutter(VD.Mor):
    """Mom at home: black hair, a red cotton dress. Only half of her, too."""

    def __init__(self, m, half=True):
        was, VD.HeadM = VD.HeadM, BK.HeadA
        try:
            super().__init__(dict(m, boyskin=m["momsk"], nnail=m["nnail_"], sweat=m["dress"], jeans=m["dress"], hairm=m["hblk"], sock=m["sandal"], work=m["sandal"], steel=m["watch"], iris=m["iris_"]), 1.0)
        finally:
            VD.HeadM = was
        g = self.g
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]
        rows = []
        for z in np.linspace(0.10, 0.965, 40):                  # the skirt of the dress
            w, d = np.interp(z, (0.10, 0.5, 0.86, 0.965), (0.275, 0.240, 0.200, 0.176)), np.interp(z, (0.10, 0.5, 0.86, 0.965), (0.250, 0.210, 0.158, 0.138))
            q = 0.016 * (1 - z / 1.05)
            rows.append([(C(a) * (w + q * S(13 * a + 1.5 * S(2 * a))), 0.004 + S(a) * (d + q * S(13 * a + 1.5 * S(2 * a))), z) for a in [2 * PI * i / 130 for i in range(130)]])
        D.loft("mom_skirt", rows, m["dress"], g.root)
        self.half = None
        if half:
            self.half = Halved(self, m["sand_"])
        self.hide()

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.16
        if self.half:
            self.half.head()


# ---------------------------------------------------------------- houses of mud
def surround(name, w, h, m, par, at, seed=1, wide=0.13, arch=0.0):
    """The hand-smoothed white border round a window or door. at: (x, z) of the middle of the hole; the wall is the plane y = 0."""
    n = 26
    P = []
    ed = [(-w / 2 + w * i / n, -h / 2) for i in range(n)] + [(w / 2, -h / 2 + h * i / n) for i in range(n)] + [(w / 2 - w * i / n, h / 2) for i in range(n)] + [(-w / 2, h / 2 - h * i / n) for i in range(n)]
    rows = []
    for k, (out, y) in enumerate(((-0.004, 0.10), (-0.004, -0.010), (0.012, -0.026), (0.5, -0.028), (0.90, -0.020), (1.0, 0.016))):
        row = []
        for x, z in ed:
            q = wide * (out if k > 2 else 0) + (out if k <= 2 else 0)
            f = 1 + 0.22 * noise.noise((x * 5 + seed, z * 5, 0)) + 0.10 * noise.noise((x * 17 + seed, z * 17, 3)) if k > 2 else 1
            ex = (abs(x) >= w / 2 - 1e-6) * math.copysign(1, x) + 0.0
            ez = (abs(z) >= h / 2 - 1e-6) * math.copysign(1, z) + 0.0
            up = arch * max(0, 1 - (x / (w / 2 + 0.02)) ** 2) * (ez > 0) * (k > 2)
            row.append((at[0] + x + ex * q * f, y + 0.005 * noise.noise((x * 9, z * 9, seed + k)), at[1] + z + ez * q * f + up))
        rows.append(row)
    return D.loft(name, rows, m, par, cap=False)


def lattice(name, w, h, m, par, at, gap=0.052, bar=0.013, y=0.0, th=0.012, rim=0.030):
    """A pierced wooden panel: two layers of slanting laths in a rim. at: the middle (x, z)."""
    L = []
    d = math.sqrt(2)
    for s in (-1, 1):
        k = -int((w + h) / 2 / (gap * d)) - 1
        while k * gap * d < (w + h) / 2 + gap:
            c = k * gap * d                                     # x + s z = c, clipped to the panel
            a = [(x, s * (c - x)) for x in (-w / 2, w / 2) if abs(c - x) <= h / 2] + [(c - s * z, z) for z in (-h / 2, h / 2) if abs(c - s * z) < w / 2]
            if len(a) >= 2:
                p, q = V3((a[0][0], 0, a[0][1])), V3((a[1][0], 0, a[1][1]))
                if (q - p).length > 0.012:
                    L.append((tr((at[0], y + s * th * 0.45, at[1])) @ tr((p + q) / 2) @ rot(-math.atan2(q.z - p.z, q.x - p.x), 4, "Y"), ((q - p).length, th * 0.9, bar)))
            k += 1
    for z in (-1, 1):
        L.append((tr((at[0], y, at[1] + z * (h / 2 - rim / 2))), (w, th * 2.7, rim)))
    for x in (-1, 1):
        L.append((tr((at[0] + x * (w / 2 - rim / 2), y, at[1])), (rim, th * 2.4, h - 2 * rim)))
    return BZ.boxes(name, L, m, par)


def leaf(m, par, w, h, side=1, key="turq", lat=(1.22, 1.86), name="wd_leaf"):
    """One wing of a carved door. Its hinge is the empty that comes back; the wing reaches from it to -side * x. lat: where it is pierced."""
    e = H.empty(name + "_h", par)
    c = -side * w / 2
    a, b = lat if lat else (h, h)
    st = 0.075
    L = [(tr((c + s * (w / 2 - st / 2), 0, h / 2)), (st, 0.050, h)) for s in (-1, 1)]
    zs = [0.0, 0.72, a, b, h] if lat else [0.0, 0.72, 1.35, h]
    X = [(tr((c, -0.001, z + (0.045 if i == 0 else -0.045 if i == len(zs) - 1 else 0))), (w - 2 * st, 0.048, 0.090)) for i, z in enumerate(zs)]
    BZ.boxes(name, L, m[key], e), BZ.boxes(name + "x", X, m[key + "x"] if key + "x" in m else m[key], e)
    for z0, z1 in zip(zs, zs[1:]):
        if lat and z0 == a:
            lattice(name + "_lat", w - 2 * st + 0.02, z1 - z0 - 0.07, m[key], e, (c, (z0 + z1) / 2))
            continue
        zc, hh = (z0 + z1) / 2, z1 - z0 - 0.08
        bx(name + "_pan", (c, 0.008, zc), (w - 2 * st + 0.01, 0.018, hh), m[key], e, 0.0)
        q = min(w - 2 * st, hh)                                 # a carved rosette
        for k in range(8):
            t = k * PI / 4
            r = 0.30 * q
            D.loft(name + "_ros", [[(c + C(t) * r * u + S(t) * v * C(o), -0.002 - 0.010 * S(PI * u) * max(0, S(o)) - 0.001, zc + S(t) * r * u - C(t) * v * C(o)) for o in [2 * PI * i / 10 for i in range(10)]] for u, v in ((0.10, 0.004), (0.35, 0.085 * q), (0.65, 0.080 * q), (0.98, 0.004))], m[key], e)
        lathe(name + "_bos", [(0.0, 0.014), (0.012, 0.012), (0.018, 0.004), (0.020, 0.0)], m["stud"], e, (0, 0, 0), n=16).matrix_local = tr((c, -0.006, zc)) @ rot(PI / 2, 4, "X")
    for i, z in enumerate(zs):
        for k in range(5):
            x = c + (k - 2) * (w - 0.11) / 4
            lathe(name + "_std", [(0.0, 0.0085), (0.0075, 0.0068), (0.0115, 0.0018), (0.012, 0.0)], m["stud"], e, (0, 0, 0), n=12).matrix_local = tr((x, -0.026, z + (0.045 if i == 0 else -0.045 if i == len(zs) - 1 else 0))) @ rot(PI / 2, 4, "X")
    k = H.empty(name + "_ring", e, (c - side * (w / 2 - 0.105), -0.034, 1.02))
    B.torus(name + "_rg", 0.044, 0.0055, 0.0, m["stud"], k).matrix_local = tr((0, -0.004, -0.044)) @ rot(PI / 2, 4, "X")
    lathe(name + "_rp", [(0.0, 0.016), (0.010, 0.014), (0.022, 0.003), (0.024, 0.0)], m["stud"], k, (0, 0, 0), n=18).matrix_local = tr((0, 0.010, 0)) @ rot(PI / 2, 4, "X")
    return e


class House:
    """One face of a tall mud house in the plane y = 0 of matrix M, seen from -Y: x 0..L, height h. wins: per floor; doors: (x, w, h, key, open angle or None)."""
    FL = 2.75

    def __init__(self, m, par, M, L, h, seed, doors=(), kind=0, wins=True, holes=(), white=0.85, step=0.20, first=1, n=None, deep=3.0):
        rng = random.Random(seed)
        e = self.e = H.empty("wd_house", par)
        e.matrix_local = M
        self.doors = []
        hs, W_ = [(x - w / 2, x + w / 2, 0.0, dh) for x, w, dh, *_ in doors] + list(holes), []
        n = n or max(1, int(L / 1.75))
        fl = 0
        if wins:
            for f in range(first, int((h - 0.9) / self.FL) + 1):
                for k in range(n):
                    c = (k + 0.5) * L / n + rng.uniform(-0.06, 0.06)
                    w, hh = (0.46, 0.92) if f > 1 else (0.40, 0.62)
                    z = f * self.FL + (0.55 if f > 1 else 0.30) + hh / 2
                    if z + hh / 2 + 0.3 < h - 0.35 and not any(a - 0.35 < c < b + 0.35 and z - hh / 2 < d + 0.3 for a, b, _, d in hs):
                        W_.append((c, z, w, hh, f))
        hs += [(c - w / 2, c + w / 2, z - hh / 2, z + hh / 2) for c, z, w, hh, _ in W_]
        kk = f"wd_h{kind}_{h:.1f}_{white:.2f}"
        if kk not in m:
            a, b = (((0.430, 0.285, 0.170), (0.345, 0.222, 0.130)), ((0.470, 0.325, 0.205), (0.385, 0.255, 0.155)), ((0.395, 0.250, 0.145), (0.310, 0.190, 0.108)))[kind % 3]
            m[kk] = mud(f"wd_hm{kind}_{h:.1f}_{white:.2f}", a, b, h - white if white else None)
        E.wall("wd_wall", 0, L, h, hs, m[kk], e, 0.030, seed * 1.7, step, 0.24)
        bx("wd_top", (L / 2, 0.16, h - 0.01), (L, 0.30, 0.06), m["gyps"], e, 0.02)
        for x in (0.09, L - 0.09):                              # the walls round the corner, so that no light falls between two houses
            bx("wd_ret", (x, 0.05 + deep / 2, h / 2), (0.08, deep, h), m[kk], e, 0.0)
        for c, z, w, hh, f in W_:
            surround("wd_sur", w, hh, m["gyps"], e, (c, z), rng.uniform(0, 90), 0.115, 0.06)
            bx("wd_dk", (c, 0.26, z), (w + 0.1, 0.02, hh + 0.1), m["black_"], e, 0.0)
            k = rng.random()
            if k < 0.55 or f == 1:
                lattice("wd_lt", w, hh, m["brow_"], e, (c, z), 0.060, 0.016, 0.09)
                bx("wd_mid", (c, 0.075, z), (0.030, 0.030, hh), m["brow_"], e, 0.002)
            else:                                               # shutters, one of them open
                for s in (-1, 1):
                    q = H.empty("wd_shh", e, (c + s * w / 2, 0.055, z))
                    q.rotation_euler = (0, 0, -s * rng.choice((0.0, 0.0, 1.9, 2.3)))
                    bx("wd_sht", (-s * w / 4, 0, 0), (w / 2 - 0.006, 0.026, hh - 0.01), m["turq" if seed % 3 else "brow_"], q, 0.003)
                    for zz in (-0.3, 0.3):
                        bx("wd_shb", (-s * w / 4, -0.018, zz * hh), (w / 2 - 0.05, 0.012, 0.05), m["turqx" if seed % 3 else "browx"], q, 0.002)
        for x, w, dh, key, ang in doors:
            surround("wd_sur", w, dh, m["gyps"], e, (x, dh / 2), rng.uniform(0, 90), 0.150, 0.10)
            bx("wd_lin", (x, 0.10, dh - 0.035), (w, 0.16, 0.07), m["browx"], e, 0.004)
            bx("wd_sil", (x, 0.10, 0.03), (w, 0.26, 0.06), m["browx"], e, 0.006)
            two = []
            for s in (-1, 1):
                q = leaf(m, e, w / 2 - 0.004, dh - 0.135, s, key, None if ang is None else (1.22, 1.80))
                q.location = (x + s * (w / 2 - 0.001), 0.095, 0.062)
                two.append(q)
            if ang is not None and key == "turq" and kind == 1 and first == 1 and wins and seed == 2:    # a dark room behind the door that stands ajar
                for c_, s_ in (((x, 1.9, 1.4), (3.0, 0.05, 3.0)), ((x - 1.4, 1.1, 1.4), (0.05, 1.6, 3.0)), ((x + 1.4, 1.1, 1.4), (0.05, 1.6, 3.0)), ((x, 1.1, 2.7), (3.0, 1.6, 0.05)), ((x, 1.1, 0.0), (3.0, 1.6, 0.05))):
                    bx("wd_dkr", c_, s_, m["black_"], e, 0.0)
            if ang is None:
                bx("wd_dk", (x, 0.23, dh / 2), (w + 0.1, 0.02, dh + 0.1), m["black_"], e, 0.0)
            self.doors.append(two)
        for x in np.arange(0.5, L - 0.3, 2.1):                  # spouts of the roof
            if rng.random() < 0.5 and h > 4:
                D.loft("wd_spo", [[(x + C(a) * 0.045, y, h - 1.12 + S(a) * 0.045 - 0.10 * (0.2 - y)) for a in [2 * PI * i / 10 for i in range(10)]] for y in (0.2, -0.42)], m["brow_"], e)


def corner(m, par, x, y, h, kind=0, white=0.85, r=0.09):
    """A soft vertical edge where two faces meet."""
    rows = [[(x + C(a) * r * (1 + 0.10 * noise.noise((C(a), S(a), z * 1.3))), y + S(a) * r * (1 + 0.10 * noise.noise((C(a) + 4, S(a), z * 1.3))), z) for a in [2 * PI * i / 18 for i in range(18)]] for z in np.linspace(0, h, int(h / 0.18))]
    return D.loft("wd_edge", rows, m[f"wd_h{kind}_{h:.1f}_{white:.2f}"], par)


def on_left(y):
    """Frame of a face on the left of the lane that starts at y and runs to larger y."""
    return tr((-LW, y, 0)) @ rot(PI / 2, 4, "Z")


def on_right(y):
    """Frame of a face on the right that starts at y and runs to smaller y."""
    return tr((LW, y, 0)) @ rot(-PI / 2, 4, "Z")


def lz(x, y):
    """Height of the trodden ground."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    k = np.clip((x - 0.25) / 0.6, 0, 1) * np.clip(np.minimum(y - YC + 0.12, YE + 0.12 - y) / 0.22, 0, 1)      # no rim of earth where the alley opens
    return 0.030 * np.minimum(1.6, (np.abs(x) / LW) ** 2) * (1 - k) + 0.016 * V.nz(np.asarray(x) * 1.1, np.asarray(y) * 1.1, 1.0) - 0.012


def cloth(name, m, par, x0, x1, y, z, L, seed=1):
    """A piece of cloth over a line from x0 to x1."""
    def f(u, v):
        return x0 + (x1 - x0) * u, y + 0.05 * np.sin(9 * u + seed) * v + 0.02 * np.sin(23 * u + seed) * v, z - 0.06 * np.sin(PI * u) - L * v
    o = V.grid(name, 40, 24, f, m)
    o.parent = par
    return o


def jar(m, par, at, k=1.0, key="potc"):
    return lathe("wd_jar", [(q * k, z * k) for q, z in ((0.0, 0.0), (0.085, 0.0), (0.165, 0.10), (0.215, 0.24), (0.215, 0.36), (0.160, 0.49), (0.085, 0.555), (0.080, 0.60), (0.100, 0.635), (0.096, 0.640), (0.072, 0.60), (0.060, 0.50), (0.0, 0.48))], m[key], par, at, n=44)


class Lane:
    """The lane, looking along +Y to his door. set(on, door): door = how far the left wing stands open (0..1)."""

    def __init__(self, m):
        r = self.root = H.empty("wd_lane")
        rng = random.Random(7)
        self.H = []
        add = lambda *a, **k: self.H.append(House(m, r, *a, **k)) or self.H[-1]    # noqa: E731
        add(on_left(-13.0), 5.6, 9.6, 1, [(3.9, 1.0, 1.95, "brow_", None)], 0)
        self.ajar = add(on_left(-7.4), 5.0, 8.4, 2, [(3.2, 1.0, 1.98, "turq", 0.0)], 1)
        add(on_left(-2.4), 4.6, 10.2, 3, [(1.4, 0.96, 1.92, "brow_", None)], 2)
        self.low = add(on_left(2.2), 4.0, 4.55, 4, (), 1, white=0.75)
        add(on_left(6.2), 3.4, 9.0, 5, (), 0)
        add(on_right(-7.6), 5.6, 8.8, 6, [(2.0, 1.0, 1.95, "turq", None)], 2)
        add(on_right(YC), 7.6, 9.4, 7, [(5.4, 0.96, 1.92, "brow_", None)], 0, n=4)
        add(on_right(YE + 7.4), 7.4, 10.4, 8, [(4.4, 1.0, 1.95, "turq", None)], 1)
        # the alley at the side
        add(tr((LW + 6.0, YC, 0)) @ rot(PI, 4, "Z"), 6.0, 9.4, 9, (), 0)
        add(tr((LW, YE, 0)), 6.0, 10.4, 10, (), 1)
        add(tr((LW + 6.0, YE + 0.3, 0)) @ rot(-PI / 2, 4, "Z"), 2.6, 7.2, 11, (), 2, n=1)
        corner(m, r, LW + 0.075, YC - 0.075, 9.4, 0), corner(m, r, LW + 0.075, YE + 0.075, 10.4, 1)
        # his house, across the end
        self.his = add(tr((-LW - 0.2, YD, 0)), 2 * LW + 0.4, 7.6, 12, [(LW + 0.2, 1.14, 2.12, "turq", 0.0)], 1, n=2, first=1)
        V.grid("wd_ground", 34, 260, lambda u, v: (-1.35 + 2.7 * u, -13.5 + (YD + 0.3 + 13.5) * v, lz(-1.35 + 2.7 * u, -13.5 + (YD + 0.3 + 13.5) * v)), m["dirt_"]).parent = r
        V.grid("wd_ground2", 60, 24, lambda u, v: (LW - 0.1 + 6.2 * u, YC - 0.1 + (YE - YC + 0.2) * v, lz(LW - 0.1 + 6.2 * u, YC - 0.1 + (YE - YC + 0.2) * v) - 0.002), m["dirt_"]).parent = r
        me = [D.rock_mesh(rng, m["wmud"][k % 3], 0.75) for k in range(3)]
        for k in range(3):                                      # small stones along the walls
            P = []
            for _ in range(90):
                y = rng.uniform(-9, YD - 0.2)
                x = rng.choice((-1, 1)) * (LW - 0.02 - abs(rng.gauss(0, 0.16)))
                if x > 0.9 and YC - 0.1 < y < YE + 0.1:
                    x -= 1.7
                P.append((x, y, float(lz(np.array([x]), np.array([y]))[0]) + 0.004, rng.uniform(0.008, 0.030), rng.uniform(0, 6), rng.uniform(-0.4, 0.4)))
            D.merged("wd_stones", me[k], P).parent = r
        # his courtyard behind the door
        c = self.court = H.empty("wd_court", r)
        bx("wd_cfl", (0, YD + 2.4, -0.03), (4.6, 4.4, 0.08), m["dirt_"], c, 0.0)
        E.wall("wd_cwall", -2.2, 2.2, 3.4, [], m["gyps"], c, 0.03, 3.3, 0.25).location = (0, YD + 3.6, 0)
        for s in (-1, 1):
            bx("wd_cs", (s * 1.7, YD + 1.95, 1.6), (0.2, 3.3, 3.3), m["wmud"][1], c, 0.02)
        jar(m, c, (-0.30, YD + 3.0, 0.01), 1.0)
        # things people leave outside
        jar(m, r, (-LW + 0.26, -0.55, 0.0), 0.95), jar(m, r, (-LW + 0.22, -0.02, 0.0), 0.72)
        self.jar = jar(m, r, (LW - 0.30, YC - 9.3, 0.0), 1.05)
        bx("wd_step", (-LW + 0.18, 7.6, 0.10), (0.34, 1.1, 0.24), m["wmud"][0], r, 0.03)
        self.lines = []
        for y, z, (a, b_), k in ((-1.6, 5.3, (-0.7, 0.2), "red"), (-1.6, 5.3, (0.28, 0.85), "gyps"), (4.3, 6.5, (-0.8, 0.3), "mesl"), (4.3, 6.5, (0.4, 0.9), "bshirt"), (7.0, 5.2, (-0.6, 0.5), "apr_")):
            mt = m["dress"] if k == "red" else m["nap"] if k == "gyps" else m[k]
            self.lines.append(cloth("wd_cl", mt, r, a, b_, y, z, 0.95 if b_ - a > 0.7 else 0.6, y))
        for y, z in ((-1.6, 5.3), (4.3, 6.5), (7.0, 5.2)):
            D.tube("wd_line", [V3((x, y, z + 0.02 - 0.05 * (1 - (x / LW) ** 2))) for x in np.linspace(-LW - 0.02, LW + 0.02, 16)], 0.004, m["brow_"], r)
        for y0, x0, z0, h_, s in ((14.5, -1.6, 0.0, 10.5, 1), (17.0, 1.9, 0.0, 9.0, 2)):    # palms beyond the houses
            o = bpy.data.objects.new("wd_palm", B.palm_mesh(random.Random(s), (m["trunk_"], m["frond_"]), h_, 0.12))
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location = r, (x0, y0, z0)
        self.set()

    def set(self, on=False, door=0.92, gap=0.25):
        self.root.location.z = 0 if on else -500
        a = self.his.doors[0]
        a[0].rotation_euler = (0, 0, 1.62 * door)               # the left wing swings inwards
        a[1].rotation_euler = (0, 0, 0)
        b = self.ajar.doors[0]
        b[1].rotation_euler = (0, 0, -1.4 * gap)


class Oven:
    """The baker's shop: an arch, a counter with bread, the clay oven behind him."""

    def __init__(self, m):
        r = self.root = H.empty("wd_oven")
        x0 = -2.0
        h = House(m, r, tr((x0, 0, 0)), 4.0, 5.2, 21, (), 1, wins=True, holes=[(0.95, 3.05, 0.0, 2.35)], n=2)
        surround("wd_sur", 2.1, 2.35, m["gyps"], h.e, (2.0, 1.175), 4, 0.16, 0.12)
        bx("wd_ofl", (0, 1.1, -0.02), (4.6, 5.0, 0.06), m["dirt_"], r, 0.0)
        bx("wd_ob", (0, 2.35, 1.3), (3.0, 0.1, 2.8), m["wmud"][2], r, 0.0)
        for s in (-1, 1):
            bx("wd_os", (s * 1.35, 1.3, 1.3), (0.1, 2.2, 2.8), m["wmud"][2], r, 0.0)
        bx("wd_oc", (0, 1.3, 2.62), (3.0, 2.3, 0.1), m["wmud"][2], r, 0.0)
        # the oven: a clay dome with a round mouth
        e = H.empty("wd_dome", r, (0.62, 1.95, 0.0))
        rows = []
        for q, z in ((0.60, 0.0), (0.62, 0.35), (0.60, 0.75), (0.52, 1.10), (0.38, 1.38), (0.20, 1.55), (0.02, 1.60)):
            rows.append([(C(a) * q * (1 + 0.03 * noise.noise((C(a) * 2, S(a) * 2, z * 3))), S(a) * q * 0.7, z) for a in [2 * PI * i / 48 for i in range(48)]])
        D.loft("wd_dm", rows, m["wmud"][0], e)
        self.glow, self.gs = V.emit("wd_glow", (1.0, 0.36, 0.07), 6.0)
        K = [(C(a) * 0.20, S(a) * 0.20) for a in [2 * PI * i / 40 for i in range(40)]]
        D.loft("wd_mouth", [[(x * q, y, 0.80 + z * q) for x, z in K] for q, y in ((1.40, -0.36), (1.38, -0.47), (1.20, -0.50), (1.00, -0.47), (0.98, -0.30))], m["wmud"][1], e, cap=False)
        D.loft("wd_fire", [[(x * q, -0.425, 0.80 + z * q) for x, z in K] for q in (1.0, 0.02)], self.glow, e)
        # counter and bread
        bx("wd_cnt", (0, 0.42, 0.43), (2.2, 0.46, 0.86), m["wmud"][1], r, 0.03), bx("wd_cnb", (0, 0.40, 0.885), (2.16, 0.56, 0.045), m["browx"], r, 0.008)
        rng = random.Random(4)
        for x, n in ((-0.62, 7), (-0.18, 0), (0.70, 9), (0.32, 3)):
            for k in range(n):
                fladen(m, r, tr((x + rng.uniform(-0.012, 0.012), 0.40 + rng.uniform(-0.012, 0.012), 0.913 + 0.024 * k)) @ rot(rng.uniform(0, 6), 4, "Z"), k + int(x * 9))
        self.li = BZ.lamp("wd_oli", "POINT", (1.0, 0.50, 0.18), 0.0, 0.12)
        self.set()

    def set(self, on=False, t=0.0):
        self.root.location = (BX_, 0, 0 if on else -500)
        f = 1 + 0.10 * S(13.1 * t) * S(7.3 * t + 1) + 0.06 * S(29 * t)
        self.gs.inputs["Emission Strength"].default_value = 5.0 * f
        self.li.location = (BX_ + 0.62, 1.30, 0.85)
        self.li.data.energy = 34 * f if on else 0


_FLAD = []


def fladen(m, par, M, seed=0, k=1.0):
    """A round flat loaf with dimples and dark blisters."""
    if not _FLAD:
        mt = D.mat("wd_flad", (0.560, 0.360, 0.170), 0.9, (0.250, 0.110, 0.040), 11, 0.4)
        for s in range(4):
            rows = []
            for q, z in ((0.004, 0.0), (0.06, 0.0), (0.12, 0.001), (0.140, 0.006), (0.146, 0.013), (0.140, 0.021), (0.12, 0.024), (0.08, 0.022), (0.04, 0.022), (0.004, 0.023)):
                rows.append([(C(a) * q * (1 + 0.045 * noise.noise((C(a) * 1.5 + s * 5, S(a) * 1.5, 0))), S(a) * q * (1 + 0.045 * noise.noise((C(a) * 1.5 + s * 5, S(a) * 1.5, 0))), z + (0.006 * noise.noise((C(a) * q * 28 + s, S(a) * q * 28, 1)) - 0.004 * max(0, S(C(a) * q * 95) * S(S(a) * q * 95)) if z > 0.018 else 0)) for a in [2 * PI * i / 56 for i in range(56)]])
            o = D.loft("wd_fl", rows, mt, None)
            _FLAD.append(o.data)
            bpy.data.objects.remove(o)
    o = bpy.data.objects.new("wd_bread", _FLAD[seed % 4])
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.matrix_local = par, M @ Matrix.Scale(k, 4)
    return o


# ---------------------------------------------------------------- the man who sells mirrors
def glass_mat(m):
    if "mirr" not in m:
        k = D.mat("wd_mirr", (0.86, 0.88, 0.87), 0.0)
        p = k.node_tree.nodes["Principled BSDF"]
        for q in list(p.inputs["Base Color"].links) + list(p.inputs["Normal"].links) + list(p.inputs["Roughness"].links):
            k.node_tree.links.remove(q)
        p.inputs["Base Color"].default_value, p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = (0.80, 0.83, 0.82, 1), 1.0, 0.0
        m["mirr"] = k
    return m["mirr"]


def mirror(name, m, par, w, h, kind="box", key="turq", rim=0.055):
    """A mirror in the plane y = 0 of the empty that comes back, looking to -Y, its lower edge at z 0."""
    e = H.empty(name, par)
    n = 72
    if kind == "box":
        O = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
        for x in (-1, 1):
            bx(name + "_f", (x * (w / 2 + rim / 2), 0.0, h / 2), (rim, 0.050, h + 2 * rim), m[key], e, 0.006)
            for k in range(int(h / 0.12)):
                lathe(name + "_s", [(0.0, 0.008), (0.007, 0.006), (0.0105, 0.0)], m["stud"], e, (0, 0, 0), n=10).matrix_local = tr((x * (w / 2 + rim / 2), -0.025, 0.06 + 0.12 * k)) @ rot(PI / 2, 4, "X")
        for z in (-rim / 2, h + rim / 2):
            bx(name + "_f", (0, 0.0, z), (w + 0.002, 0.044, rim), m[key + "x" if key + "x" in m else key], e, 0.006)
    else:
        f = (lambda a: (w / 2 * C(a), h / 2 + h / 2 * S(a))) if kind == "round" else (lambda a: (w / 2 * C(a), h * 0.62 + (h * 0.38 * S(a) if S(a) > 0 else h * 0.62 * math.copysign(min(1, abs(S(a)) * 6), S(a)))))
        O = [f(2 * PI * i / n) for i in range(n)]
        c = (0, h / 2)
        rows = []
        for q, y in ((-0.2, 0.012), (0.0, -0.016), (0.35, -0.030), (0.8, -0.024), (1.0, 0.014)):
            rows.append([(x + (x - c[0]) / max(1e-6, math.hypot(x - c[0], z - c[1])) * q * rim, y, z + (z - c[1]) / max(1e-6, math.hypot(x - c[0], z - c[1])) * q * rim) for x, z in O])
        D.loft(name + "_f", rows, m[key], e, cap=False)
    E.solid(name + "_g", [(x, 0.0, z) for x, z in O], [tuple(range(len(O)))], glass_mat(m), e, False)
    E.solid(name + "_b", [(x, 0.020, z) for x, z in O], [tuple(range(len(O)))[::-1]], m["browx"], e, False)
    return e


class Shop:
    """His shop front, at MX_: mirrors of every kind against the wall, the big one across the lane. The big glass stands in the plane x = 0 and looks to -X."""
    Y0, Y1, HT = -1.12, 0.52, 1.92

    def __init__(self, m):
        r = self.root = H.empty("wd_shop")
        h = House(m, r, tr((-3.6, 1.35, 0)), 7.2, 8.6, 31, [(1.55, 1.0, 1.98, "turq", None)], 1, n=4)
        self.house = h
        House(m, r, tr((-3.6, -6.0, 0)) @ rot(PI / 2, 4, "Z"), 7.4, 9.4, 32, (), 0, n=4)
        House(m, r, tr((3.4, 1.35, 0)) @ rot(-PI / 2, 4, "Z"), 7.4, 9.4, 33, [(5.0, 1.0, 1.95, "brow_", None)], 2, n=4)
        g = lambda u, v: (-3.8 + 7.4 * u, -7.0 + 8.5 * v, 0.014 * V.nz((-3.8 + 7.4 * u) * 1.1, (-7.0 + 8.5 * v) * 1.1, 2.0) - 0.004)    # noqa: E731
        V.grid("wd_shg", 80, 90, g, m["dirt_"]).parent = r
        # the big one
        b = self.big = mirror("wd_big", m, r, self.Y1 - self.Y0, self.HT, "box", "brow_", 0.060)
        b.matrix_local = tr((0.0, (self.Y0 + self.Y1) / 2, 0.075)) @ rot(-PI / 2, 4, "Z")
        for y in (self.Y0 + 0.12, self.Y1 - 0.12):
            bx("wd_bft", (0.06, y, 0.012), (0.42, 0.06, 0.045), m["browx"], r, 0.006)
        # the others: against the wall and on it
        for w, h_, kind, key, x, y, z, tilt, turn in (
                (0.62, 1.30, "arch", "turq", -0.75, 1.10, 0.06, 0.14, 0.05), (0.52, 0.52, "round", "brow_", -0.78, 1.33, 1.60, 0.0, 0.0), (0.44, 0.92, "box", "gyps", -0.22, 1.18, 0.05, 0.11, -0.10), (0.40, 0.60, "arch", "brow_", -0.16, 1.33, 1.42, 0.0, 0.0),
                (0.70, 1.50, "box", "turq", 0.62, 1.08, 0.05, 0.13, -0.04), (0.44, 0.44, "round", "turq", 0.55, 1.33, 1.92, 0.0, 0.0), (0.46, 0.70, "arch", "gyps", 1.25, 1.33, 1.30, 0.0, 0.0), (0.55, 0.95, "arch", "brow_", 1.35, 1.14, 0.05, 0.12, 0.1),
                (0.36, 0.36, "round", "gyps", -3.05, 1.33, 1.75, 0.0, 0.0), (0.50, 1.10, "box", "brow_", -3.10, 1.12, 0.05, 0.12, 0.08), (0.60, 0.60, "round", "brow_", 2.05, 1.33, 1.55, 0.0, 0.0), (0.42, 0.80, "box", "turq", 2.15, 1.16, 0.05, 0.12, -0.12)):
            mirror("wd_mi", m, r, w, h_, kind, key, 0.045).matrix_local = tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(-tilt, 4, "X")
        for x, L, k in ((-2.95, 1.0, "red"), (2.1, 1.2, "mesl")):
            pass
        self.set()

    def set(self, on=False):
        self.root.location = (MX_, 0, 0 if on else -500)


# ---------------------------------------------------------------- home
class Home:
    """Up the stairs (at HX_ + 20) and the white room with the door to the kitchen (at HX_). The door stands in the plane y = 0; the kitchen is behind it."""

    def __init__(self, m):
        r = self.root = H.empty("wd_home")
        L, hh = 4.4, 2.95
        self.d = House(m, r, tr((-L / 2, 0, 0)), L, hh, 41, [(L / 2, 1.14, 2.12, "turq", 0.0)], 1, wins=False, white=9.0, step=0.12, deep=0.2)
        for x, y0, y1 in ((-L / 2, -4.6, 0.0), (L / 2, -4.6, 0.0)):
            E.wall("wd_rw", 0, y1 - y0, hh, [(1.3, 1.9, 1.05, 2.05)] if x < 0 else [], m["gyps"], r, 0.026, x, 0.12, 0.26).matrix_local = tr((x, y0, 0)) @ rot(PI / 2, 4, "Z") if x < 0 else tr((x, y1, 0)) @ rot(-PI / 2, 4, "Z")
        surround("wd_sur", 0.6, 1.0, m["gyps"], H.empty("wd_rs", r, (0, 0, 0)), (0, 0), 3, 0.06).parent.matrix_local = tr((-L / 2, -3.0, 1.55)) @ rot(PI / 2, 4, "Z")
        lattice("wd_rl", 0.6, 1.0, m["brow_"], bpy.data.objects["wd_rs"], (0, 0), 0.075, 0.018, 0.12)
        bx("wd_rf", (0, -2.2, -0.03), (4.6, 5.2, 0.08), m["dirt_"], r, 0.0)
        for k in range(9):                                      # beams of palm wood
            D.loft("wd_beam", [[(x, -0.35 - 0.52 * k + C(a) * 0.062, hh - 0.04 + S(a) * 0.062) for a in [2 * PI * i / 16 for i in range(16)]] for x in (-2.3, 2.3)], m["browx"], r)
        bx("wd_rc", (0, -2.2, hh + 0.05), (4.6, 5.2, 0.05), m["wmud"][2], r, 0.0)
        rug = V.grid("wd_rug", 50, 60, lambda u, v: (-0.80 + 1.6 * u, -2.75 + 2.05 * v, 0.016 + 0.004 * np.sin(17 * u + 5 * v)), VD.stripes("wd_rugm", ((0.330, 0.050, 0.035), (0.330, 0.050, 0.035), (0.420, 0.250, 0.070), (0.050, 0.110, 0.160), (0.420, 0.250, 0.070)), 0.34, "Y", 0.9))
        rug.parent = r
        for s, c in ((-1, "mesl"), (1, "bshirt")):              # cushions along the walls
            for k in range(3):
                BZ_ = VD.Pute("wd_cu", (s * 1.88, -0.62 - 0.72 * k, 0.17), (0.52, 0.62, 0.20), m[c if k % 2 else "dress"], r, 5 * k + s)
        # the kitchen behind the door: white, bright, and nobody in it
        c = self.kitchen = H.empty("wd_kit", r)
        E.wall("wd_kw", 0, 5.0, 2.95, [], m["gyps"], c, 0.03, 9.1, 0.2).location = (-2.5, 2.5, 0)
        for s in (-1, 1):
            bx("wd_ks", (s * 2.1, 1.5, 1.45), (0.1, 2.6, 2.95), m["gyps"], c, 0.0)
        bx("wd_kf", (0, 1.5, -0.03), (4.4, 2.6, 0.08), m["dirt_"], c, 0.0), bx("wd_kc", (0, 1.5, 2.98), (4.4, 2.6, 0.06), m["gyps"], c, 0.0)
        t = H.empty("wd_kt", c, (-0.75, 1.9, 0.0))
        bx("wd_ktb", (0, 0, 0.72), (1.2, 0.6, 0.05), m["browx"], t, 0.01)
        for x in (-0.52, 0.52):
            for y in (-0.22, 0.22):
                bx("wd_ktl", (x, y, 0.35), (0.06, 0.06, 0.70), m["brow_"], t, 0.004)
        jar(m, t, (0.36, 0.05, 0.745), 0.55), lathe("wd_pot", [(0.0, 0.0), (0.12, 0.0), (0.165, 0.06), (0.17, 0.13), (0.15, 0.175), (0.156, 0.185), (0.142, 0.180), (0.150, 0.12), (0.0, 0.05)], m["stud"], t, (-0.18, 0.0, 0.745), n=40)
        self.steam = E.Puffs("wd_steam", 10, 0.5)
        # the stairs
        s = self.stairs = H.empty("wd_stairs")
        n, rise, run_ = 13, 0.19, 0.27
        for k in range(n):
            bx("wd_st", (0, k * run_ + 0.5 * run_ + 1.0, (k + 1) * rise / 2), (1.30, run_ + 0.02, (k + 1) * rise), m["dirt_"], s, 0.022)
        for q in (-1, 1):
            E.wall("wd_sw", 0, 7.0, 6.2, [(3.2, 3.55, 2.5, 3.4)] if q < 0 else [], m["wmud"][0], s, 0.034, 5 + q, 0.16, 0.26).matrix_local = tr((-0.62, -0.6, 0)) @ rot(PI / 2, 4, "Z") if q < 0 else tr((0.62, 6.4, 0)) @ rot(-PI / 2, 4, "Z")
        bx("wd_sl", (0, 1.0 + n * run_ + 0.75, n * rise - 0.04), (1.3, 1.5, 0.08), m["dirt_"], s, 0.0), bx("wd_sf", (0, 0.1, -0.03), (1.4, 2.4, 0.06), m["dirt_"], s, 0.0)
        self.top = House(m, s, tr((-0.85, 1.0 + n * run_ + 1.4, n * rise)), 1.7, 3.6, 43, [(0.85, 0.96, 1.96, "brow_", 0.0)], 1, wins=False, white=9.0, deep=0.2)
        self.n, self.rise, self.run = n, rise, run_
        self.set()

    def step(self, y):
        """Height of the stairs under y."""
        return self.rise * min(self.n, max(0.0, (y - 1.0) / self.run + 0.5))

    def set(self, room=False, stairs=False, door=0.92, t=0.0, cam=None):
        self.root.location = (HX_, 0, 0 if room else -500)
        self.stairs.location = (HX_ + 20, 0, 0 if stairs else -500)
        a = self.d.doors[0]
        a[0].rotation_euler = (0, 0, 1.62 * door)
        for s, q in zip((1, -1), self.top.doors[0]):
            q.rotation_euler = (0, 0, s * 1.75)
        if not room or cam is None:
            return self.steam.hide()
        P, R_, A_ = [], [], []
        for k in range(10):
            u = (0.22 * t + k / 10) % 1
            P.append((HX_ - 0.93 + 0.05 * S(5 * u + k), 1.9, 0.95 + 0.75 * u)), R_.append(0.07 + 0.16 * u), A_.append(0.10 * S(PI * u))
        self.steam.set(0, P, cam, R_, A_, (0.8, 0.8, 0.8), 0.0) if False else self.steam.hide()


# ---------------------------------------------------------------- everybody else
def flour(m, h, at=0.05):
    """Hands white with flour."""
    for o in (h.ob,):
        o.data.materials[0] = m["flour"]


def baker(m):
    p = homem(m, "bk", 1.03, (0.390, 0.225, 0.140), "bshirt", "trs_", "hgry", None, "gramps", seed=8)
    g = p.g
    rows = []                                                   # an apron
    for z in np.linspace(0.42, 1.18, 26):
        w = np.interp(z, (0.42, 0.95, 1.0, 1.18), (0.225, 0.205, 0.150, 0.105))
        rows.append([(w * q, -0.158 - 0.012 * math.cos(q * 1.2) + 0.075 * abs(q) ** 2.4 + 0.004 * S(9 * q + 5 * z), z) for q in np.linspace(-1, 1, 30)])
    D.loft("bk_apr", rows, m["apr_"], g.root, cap=False, closed=False)
    for h in g.hands:
        flour(m, h)
    return p


def alter(m, name, shirt, seed, k=0.99, sculpt="gramps", hair="hgry", head=None, warp=()):
    """Another man of the town."""
    return homem(m, name, k, (0.420, 0.250, 0.158), shirt, "trs_", hair, head, sculpt, warp, seed=seed)


def kinder(m):
    """The two on the roof."""
    q = dict(m, olivek=m["mesk"], nails=m["nnail_"], leather=m["sandal"], trous=m["trs_"], biris=m["iris_"], dk=m["hblk"])
    return [BS.child(q, "ka", 0.74, "mesl", "dk", "boy"), BS.child(q, "kb", 0.70, "dress", "dk", "girl")]


def myarm(m, name, s, key="mesl"):
    """My arm: a mustard sleeve with a blue band."""
    if "band71" not in m:
        m["band71"] = D.mat("wd_band", (0.060, 0.110, 0.190), 0.95, (0.045, 0.085, 0.150), 420, 0.25)
    return Sleeve(name, dict(m, boyskin=m["mesk"], nnail=m["nnail_"], pyj=m[key], pyja=m[key], band_=m["band71"]), s)


class Bundle:
    """The bread, warm, in a cloth. set(M): M = middle of its underside, -Y toward me."""

    def __init__(self, m):
        e = self.root = H.empty("wd_bun")
        for k in range(6):
            fladen(m, e, tr((0.012 * S(k * 2.1), 0.012 * C(k * 1.7), 0.010 + 0.0195 * k)) @ rot(k * 1.3, 4, "Z"), k)

        def f(u, v):
            x, y = 0.235 * (2 * u - 1), 0.235 * (2 * v - 1)
            q = np.sqrt(x * x + y * y)
            a = np.arctan2(y, x)
            up = np.clip((q - 0.150) / 0.12, 0, 1.4)
            k = np.where(q > 0.150, (0.150 + 0.018 * up + 0.010 * np.sin(7 * a) * up) / np.maximum(q, 1e-6), 1.0)
            return x * k, y * k, 0.004 + 0.090 * up + 0.012 * np.sin(5 * a + 1) * up
        V.grid("wd_bcl", 90, 90, f, VD.stripes("wd_bclm", ((0.560, 0.530, 0.460), (0.560, 0.530, 0.460), (0.560, 0.530, 0.460), (0.330, 0.050, 0.035)), 0.055, "X", 0.12)).parent = e
        self.set()

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else tr((0, 0, -300))


class Trickle:
    """Sand that runs out of him: grains in the air and a small cone on the ground."""

    def __init__(self, m, n=260):
        self.n = n
        self.s = E.Specks("wd_grains", n, m["grit"], 0.0032, 5, 0.8)
        rows = [[(C(a) * r * (1 + 0.34 * noise.noise((C(a) * 1.7, S(a) * 1.7, r * 0.8))), S(a) * r * 1.25 * (1 + 0.34 * noise.noise((C(a) * 1.7, S(a) * 1.7, r * 0.8 + 3))), z + 0.05 * r * noise.noise((C(a) * 5 * r, S(a) * 5 * r, 7.0))) for a in [2 * PI * i / 56 for i in range(56)]]
                for r, z in ((2.5, -1.40), (1.75, -0.16), (1.40, 0.02), (1.10, 0.14), (0.84, 0.29), (0.60, 0.46), (0.38, 0.63), (0.20, 0.76), (0.08, 0.82), (0.01, 0.83))]
        self.o = D.loft("wd_heap", rows, m["grit"], None)
        rng = np.random.default_rng(3)
        self.r = rng.random((n, 5))
        self.set()

    def set(self, at=None, t=0.0, r=0.05, top=1.2, k=1.0):
        self.o.location = at if at is not None else (0, 0, -300)
        self.o.scale = (max(1e-4, r),) * 2 + (max(1e-4, r * 0.8),)
        if at is None:
            return self.s.set(None)
        q = self.r
        u = (q[:, 0] + t * 1.25) % 1.0
        z0 = 0.35 + (top - 0.35) * q[:, 1]
        P = np.stack([at[0] + 0.004 + 0.018 * q[:, 2] * u, at[1] + (q[:, 3] - 0.5) * 0.17, np.maximum(at[2] + 0.004, at[2] + z0 - 4.9 * u * u * 0.52)], 1)
        P[q[:, 4] > k] = (0, 0, -300)
        self.s.set(P, 0.0)


def step_print(m, spots):
    """Prints of one sandal, always the same foot. spots: (x, y, turn)."""
    vs, fs = [], []
    for x, y, tn in spots:
        M = tr((x, y, 0)) @ rot(tn, 4, "Z")
        for cx, cy, a, b in ((0.0, 0.055, 0.031, 0.042), (0.004, -0.060, 0.041, 0.066)):
            i = len(vs)
            vs += [tuple(M @ V3((cx + a * C(2 * PI * k / 24), cy + b * S(2 * PI * k / 24), 0))) for k in range(24)]
            fs.append(tuple(range(i, i + 24)))
    vs = [(x, y, float(lz(np.array([x]), np.array([y]))[0]) + 0.0035) for x, y, _ in vs]
    return E.solid("wd_print", vs, fs, D.mat("wd_printm", (0.215, 0.140, 0.082), 1.0, (0.170, 0.108, 0.062), 60, 0.4), None, False)


class Sleeve(BN.Aermel):
    """The same arm with cloth that wrinkles: creases round the elbow, soft rings along the rest."""

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.27):
        super().place(M, sh, hint, L)
        if M is None:
            return
        n, k = self.N_, self.K_ + 1
        v = np.empty(n * k * 3, np.float32)
        self.o.data.vertices.foreach_get("co", v)
        v = v.reshape(n, k, 3)
        c = v[:, :-1].mean(1)[:, None]
        u = np.linspace(0, 1, n)[:, None]
        a = (2 * PI * np.arange(k) / self.K_)[None]
        e = np.exp(-((u - 0.52) / 0.17) ** 2)
        w = 1 + (0.030 + 0.075 * e) * np.sin(2 * PI * (6.5 * u + 0.22 * np.sin(a + 0.6) + 0.10 * np.sin(2 * a))) * np.clip((0.93 - u) / 0.08, 0, 1) + 0.030 * np.sin(3 * a + 11 * u) + 0.10 * np.clip((0.90 - u) / 0.12, 0, 1) * np.clip((u - 0.62) / 0.15, 0, 1)
        v = c + (v - c) * np.clip(w, 0.80, 1.25)[..., None]
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()

"""EP82: an old mill on a green pond, and the kitchen of the man who lives there. Every cup in it stands upside down.
The kitchen: the shelves are on the back wall (y = Y1), the window over the pond in the wall at x = X0, the stove at x > 1.3; we come in from -Y.
The mill's shell and the pond share its coordinates; Mrs. Hale's house stands far away at x = HX."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import banya as BY
import barbe as A
import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import fuente as FU
import gogae as GO
import gott as GT
import hag as H
import hameln as HA
import hunan as HU
import khlong as KH
import loch as LO
import mere as ME
import murmur as MU
import ruban as RU
import school as SL
import soot as SO
import station as Q
import strand as ST
import timber as TI
import umi as U
import vanity as VA
import varde as VD
import village as V
import wheat as W

S, C, PI = math.sin, math.cos, math.pi
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease

X0, X1, Y0, Y1, ZC = -2.10, 2.20, -2.00, 1.90, 2.50             # the kitchen
SHELF = (0.985, 1.305, 1.625, 1.945)                            # tops of the four shelves
CX0, STEP, N = -1.86, 0.172, 17                                 # cups on a shelf
CY = Y1 - 0.105
EYE = 1                                                         # the shelf at the height of my eyes
HIS, NEW = (EYE, 8), (EYE, 16)                                  # the boy's cup; the empty place at the end of the shelf
CH = 0.0745                                                     # how tall a cup is
WIN = (0.10, 1.30, 0.92, 2.02)                                  # the window: y from, to; z from, to
SX, SY = (1.34, 2.14), (0.92, 1.88)                             # the stove
FIRE = V3((1.70, 1.14, 0.40))
DOOR = (0.10, 1.02)                                             # the door in the wall behind us, x from, to
PZ = -0.72                                                      # the water
PC, PA, PB = (-17.0, 3.0), 13.9, 13.0                           # the pond
HX = 2000.0
WHEEL = V3((-2.92, 4.35, 0.62))


def cup_at(j, i):
    return V3((CX0 + STEP * i, CY + 0.006 * S(i * 2.1 + j), SHELF[j]))


def nodes(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


def porcelain():
    """Painted cups. Every cup is an object with its own numbers: cell (which design), glow (light inside), palm, pu, pv (a small hand on the inside)."""
    m = D.mat("ml_cup", (0.8, 0.8, 0.8), 0.18)
    nt, p, N_, ln = nodes(m)
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.16, 0.62

    def at(name):
        a = N_("Attribute")
        a.attribute_type, a.attribute_name = "OBJECT", name
        return a.outputs["Fac"]

    def ma(op, a, b=None, c=None):
        q = N_("Math")
        q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    uv, sp = N_("UVMap"), N_("SeparateXYZ")
    ln(uv.outputs[0], sp.inputs[0])
    u, v, cell = sp.outputs[0], sp.outputs[1], at("cell")
    co, row = ma("MODULO", ma("ADD", cell, 0.01), 8.0), ma("FLOOR", ma("DIVIDE", ma("ADD", cell, 0.01), 8.0))
    co = ma("FLOOR", co)
    uu = ma("MULTIPLY_ADD", ma("FRACT", ma("MULTIPLY", u, 2.0)), 0.990, 0.005)
    cb = N_("CombineXYZ")
    ln(ma("DIVIDE", ma("ADD", co, uu), 8.0), cb.inputs[0]), ln(ma("DIVIDE", ma("ADD", ma("SUBTRACT", 5.0, row), v), 6.0), cb.inputs[1])
    im = N_("TexImage")
    im.image = bpy.data.images.load(str(BS.HOR / "ml_cups.jpg"), check_existing=True)
    ln(cb.outputs[0], im.inputs[0]), ln(im.outputs[0], p.inputs["Base Color"])
    # the light inside, and what stands in it
    pb, pi_ = N_("CombineXYZ"), N_("TexImage")
    pi_.image, pi_.extension = bpy.data.images.load(str(BS.HOR / "ml_palm.png"), check_existing=True), "CLIP"
    pi_.image.colorspace_settings.name = "Non-Color"
    du = ma("SUBTRACT", ma("FRACT", ma("ADD", ma("SUBTRACT", u, at("pu")), 1.5)), 0.5)
    ln(ma("ADD", ma("MULTIPLY", du, 6.2), 0.5), pb.inputs[0]), ln(ma("ADD", ma("MULTIPLY", ma("MULTIPLY", ma("SUBTRACT", v, at("pv")), at("pf")), 1.62), 0.5), pb.inputs[1])
    ln(pb.outputs[0], pi_.inputs[0])
    hand = ma("SUBTRACT", 1.0, ma("MULTIPLY", ma("MULTIPLY", pi_.outputs[0], at("palm")), 0.93))
    mid = ma("SUBTRACT", 1.0, ma("MULTIPLY", ma("ABSOLUTE", ma("SUBTRACT", v, 0.45)), 1.05))
    ln(ma("MULTIPLY", ma("MULTIPLY", at("glow"), hand), mid), p.inputs["Emission Strength"])
    mx = N_("MixRGB")
    mx.blend_type, mx.inputs[0].default_value, mx.inputs[2].default_value = "MULTIPLY", 1.0, (1.0, 0.74, 0.40, 1)
    ln(im.outputs[0], mx.inputs[1]), ln(mx.outputs[0], p.inputs["Emission Color"])
    return m


def cup_mesh(m):
    """One cup, 9 cm across, handle to +X. u runs once around, v from the foot to the rim."""
    P = [(0.0002, 0.0035, 0), (0.0215, 0.0035, 0), (0.0235, 0.0, 0), (0.0262, 0.0, 0), (0.0272, 0.0035, 0), (0.0268, 0.0075, 1), (0.0318, 0.0120, 1), (0.0372, 0.0205, 1), (0.0412, 0.0320, 1), (0.0434, 0.0450, 1), (0.0446, 0.0580, 1),
         (0.0453, 0.0690, 1), (0.0457, 0.0738, 1), (0.0452, 0.0750, 1), (0.0444, 0.0742, 2), (0.0434, 0.0580, 2), (0.0420, 0.0440, 2), (0.0396, 0.0320, 2), (0.0356, 0.0215, 2), (0.0296, 0.0135, 2), (0.0180, 0.0095, 2), (0.0002, 0.0088, 2)]
    k, v, uv, F, mi, fu = 56, [], [], [], [], []
    for r, z, w in P:
        for i in range(k + 1):
            a = 2 * PI * i / k - PI / 2
            v.append((r * C(a), r * S(a), z)), uv.append((i / k, min(0.965, max(0.01, (z - 0.0050) / 0.0700)) if w else 0.02))
    for j in range(len(P) - 1):
        for i in range(k):
            q = j * (k + 1) + i
            F.append((q, q + 1, q + k + 2, q + k + 1)), mi.append(1 if P[j][2] == 2 or P[j + 1][2] == 2 else 0)
    # the handle
    c = D.bez([V3((0.0425, 0, 0.0600)), V3((0.0600, 0, 0.0640)), V3((0.0705, 0, 0.0520)), V3((0.0675, 0, 0.0340)), V3((0.0540, 0, 0.0240)), V3((0.0385, 0, 0.0235))], 22)
    b, n = len(v), 10
    for j, p in enumerate(c):
        t = (c[min(j + 1, len(c) - 1)] - c[max(j - 1, 0)]).normalized()
        s_ = V3((0, 1, 0)).cross(t)
        for i in range(n):
            a = 2 * PI * i / n
            v.append(tuple(p + V3((0, 1, 0)) * 0.0052 * C(a) + s_ * 0.0031 * S(a))), uv.append((0.25, 0.965))
    for j in range(len(c) - 1):
        for i in range(n):
            F.append((b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i)), mi.append(0)
    me = bpy.data.meshes.new("ml_cup")
    me.from_pydata(v, [], F)
    lay = me.uv_layers.new(name="UVMap")
    for lp in me.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    me.materials.append(m["ml_cup"]), me.materials.append(m["ml_in"])
    me.polygons.foreach_set("material_index", mi), me.polygons.foreach_set("use_smooth", [True] * len(F))
    return me


class Cup:
    """One cup. put(where its base is on the board, upside down 0..1 turned, handle direction)."""

    def __init__(self, me, name, cell):
        self.o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.o)
        for q, v in (("cell", float(cell)), ("glow", 0.0), ("palm", 0.0), ("pu", 0.0), ("pv", 0.45), ("pf", 1.0)):
            self.o[q] = v
        self.turn = 0.0

    def light(self, glow=0.0, palm=0.0, off=0.0, pv=0.45, down=True, cam=None):
        """off: how far (turns) the little hand is from the side that looks at the camera."""
        p = self.o.matrix_world.translation
        th = -PI / 2 if cam is None else math.atan2(cam[1] - p.y, cam[0] - p.x)
        pu = ((3 * PI / 2 - th + self.turn) if down else (th - self.turn + PI / 2)) / (2 * PI) + off
        for q, v in (("glow", glow), ("palm", palm), ("pu", pu % 1.0), ("pv", pv), ("pf", -1.0 if down else 1.0)):
            self.o[q] = float(v)
        self.o.update_tag()

    def put(self, p=None, down=False, a=None, tilt=0.0, lift=0.0):
        """tilt: rocks round the edge of its rim (radians)."""
        self.o.hide_render = self.o.hide_viewport = p is None
        if p is None:
            return
        a = self.turn if a is None else a
        M = tr(V3(p) + V3((0, 0, lift)))
        if tilt:
            M = M @ tr((0.044, 0, 0)) @ rot(tilt, 4, "Y") @ tr((-0.044, 0, 0))
        self.o.matrix_world = M @ (tr((0, 0, 0.0750)) @ rot(PI, 4, "Y") if down else Matrix.Identity(4)) @ rot(a if not down else -a, 4, "Z")

    def place(self, M):
        """M: the middle of the cup, its own axes."""
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is not None:
            self.o.matrix_world = M @ tr((0, 0, -CH / 2))


# ---------------------------------------------------------------- materials
def checks_(name, a, b_, size):
    """Old kitchen tiles, two colours, thin joints."""
    m = D.mat(name, a, 0.42, tuple(0.86 * q for q in a), 9, 0.05)
    nt, p, N_, ln = nodes(m)
    old = p.inputs["Base Color"].links[0].from_socket
    tc, mp, ck, mx, fr, sb, ab, mn, sp, lt, m2 = N_("TexCoord"), N_("Mapping"), N_("TexChecker"), N_("MixRGB"), N_("VectorMath"), N_("VectorMath"), N_("VectorMath"), N_("Math"), N_("SeparateXYZ"), N_("MapRange"), N_("MixRGB")
    mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (1 / size, 1 / size, 1.0), (0.013, 0.021, 0.5)
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], ck.inputs["Vector"])
    ck.inputs["Scale"].default_value = 1.0
    ln(ck.outputs["Fac"], mx.inputs[0]), ln(old, mx.inputs[1])
    mx.inputs[2].default_value = (*b_, 1)
    fr.operation, sb.operation, sb.inputs[1].default_value, ab.operation, mn.operation = "FRACTION", "SUBTRACT", (0.5, 0.5, 0.5), "ABSOLUTE", "MAXIMUM"
    ln(mp.outputs[0], fr.inputs[0]), ln(fr.outputs[0], sb.inputs[0]), ln(sb.outputs[0], ab.inputs[0]), ln(ab.outputs[0], sp.inputs[0]), ln(sp.outputs[0], mn.inputs[0]), ln(sp.outputs[1], mn.inputs[1])
    lt.inputs["From Min"].default_value, lt.inputs["From Max"].default_value = 0.488, 0.494
    ln(mn.outputs[0], lt.inputs["Value"]), ln(lt.outputs[0], m2.inputs[0]), ln(mx.outputs[0], m2.inputs[1])
    m2.inputs[2].default_value = (0.095, 0.080, 0.066, 1)
    ln(m2.outputs[0], p.inputs["Base Color"])
    return m


def dancing(name, col):
    """A white ceiling on which the light from the water plays. Returns (material, W, strength)."""
    m = D.mat(name, col, 0.95, tuple(0.93 * q for q in col), 3, 0.05)
    nt, p, N_, ln = nodes(m)
    tc, mp, ns, ad, vo, mr, pw, mu = N_("TexCoord"), N_("Mapping"), N_("TexNoise"), N_("MixRGB"), N_("TexVoronoi"), N_("MapRange"), N_("Math"), N_("Math")
    mp.inputs["Scale"].default_value = (2.1, 3.4, 1.0)
    ns.noise_dimensions = vo.voronoi_dimensions = "4D"
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.2, 2
    ad.blend_type, ad.inputs[0].default_value = "ADD", 0.55
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 1.45
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], ns.inputs["Vector"]), ln(mp.outputs[0], ad.inputs[1]), ln(ns.outputs["Color"], ad.inputs[2]), ln(ad.outputs[0], vo.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 0.26, 1.0, 0.0
    ln(vo.outputs["Distance"], mr.inputs["Value"])
    pw.operation, pw.inputs[1].default_value, mu.operation, mu.inputs[1].default_value = "POWER", 2.4, "MULTIPLY", 0.0
    pw.inputs[1].default_value = 2.6
    ln(mr.outputs[0], pw.inputs[0]), ln(pw.outputs[0], mu.inputs[0])
    # brightest by the window
    sp, fa, m3 = N_("SeparateXYZ"), N_("MapRange"), N_("Math")
    ln(tc.outputs["Object"], sp.inputs[0]), ln(sp.outputs[0], fa.inputs["Value"])
    fa.inputs["From Min"].default_value, fa.inputs["From Max"].default_value, fa.inputs["To Min"].default_value, fa.inputs["To Max"].default_value = X0, 1.3, 1.0, 0.10
    m3.operation = "MULTIPLY"
    ln(mu.outputs[0], m3.inputs[0]), ln(fa.outputs[0], m3.inputs[1]), ln(m3.outputs[0], p.inputs["Emission Strength"])
    p.inputs["Emission Color"].default_value = (0.86, 1.0, 0.80, 1)
    drv = N_("Value")
    ln(drv.outputs[0], ns.inputs["W"]), ln(drv.outputs[0], vo.inputs["W"])
    return m, drv.outputs[0], mu.inputs[1]


def soulmat(name):
    """A soap bubble with a light in it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    lw, rp, em, tp, gl, a1, mx, ou, cr = N_("LayerWeight"), N_("ValToRGB"), N_("Emission"), N_("BsdfTransparent"), N_("BsdfGlossy"), N_("AddShader"), N_("MixShader"), N_("OutputMaterial"), N_("ValToRGB")
    lw.inputs["Blend"].default_value = 0.30
    for q, items in ((rp, ((0.0, (0.10, 0.10, 0.10, 1)), (0.45, (0.10, 0.10, 0.10, 1)), (0.80, (0.42, 0.42, 0.42, 1)), (1.0, (0.95, 0.95, 0.95, 1)))),
                     (cr, ((0.0, (1.0, 0.86, 0.56, 1)), (0.50, (1.0, 0.80, 0.52, 1)), (0.68, (0.55, 0.95, 0.90, 1)), (0.82, (0.95, 0.62, 0.95, 1)), (1.0, (1.0, 0.95, 0.70, 1))))):
        e = q.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = items[0][0], items[0][1], items[-1][0], items[-1][1]
        for p_, c_ in items[1:-1]:
            e.new(p_).color = c_
    ln(lw.outputs["Facing"], rp.inputs[0]), ln(lw.outputs["Facing"], cr.inputs[0]), ln(cr.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.15
    gl.inputs["Roughness"].default_value, gl.inputs["Color"].default_value = 0.02, (0.30, 0.30, 0.30, 1)
    ln(em.outputs[0], a1.inputs[0]), ln(gl.outputs[0], a1.inputs[1])
    ln(rp.outputs[0], mx.inputs[0]), ln(tp.outputs[0], mx.inputs[1]), ln(a1.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs[0])
    return m, em.inputs["Strength"]


def lights_mat(name):
    """Many bubbles far away: discs with a bright rim, a soft middle and a glow. uv 0..1; the point attribute k is the strength."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    uv, sb, le, r1, em, tp, ad, ou, at, mu, cr = N_("UVMap"), N_("VectorMath"), N_("VectorMath"), N_("ValToRGB"), N_("Emission"), N_("BsdfTransparent"), N_("AddShader"), N_("OutputMaterial"), N_("Attribute"), N_("Math"), N_("ValToRGB")
    sb.operation, sb.inputs[1].default_value, le.operation = "SUBTRACT", (0.5, 0.5, 0.0), "LENGTH"
    ln(uv.outputs[0], sb.inputs[0]), ln(sb.outputs[0], le.inputs[0]), ln(le.outputs["Value"], r1.inputs[0]), ln(le.outputs["Value"], cr.inputs[0])
    v = lambda q: (q, q, q, 1)    # noqa: E731
    for q, items in ((r1, ((0.0, v(0.60)), (0.10, v(0.42)), (0.150, v(0.62)), (0.176, v(1.0)), (0.192, v(0.36)), (0.28, v(0.12)), (0.40, v(0.03)), (0.5, v(0.0)))),
                     (cr, ((0.0, (1.0, 0.82, 0.48, 1)), (0.14, (1.0, 0.78, 0.46, 1)), (0.172, (0.80, 0.95, 0.80, 1)), (0.20, (1.0, 0.72, 0.40, 1)), (0.5, (1.0, 0.58, 0.24, 1))))):
        e = q.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = items[0][0], items[0][1], items[-1][0], items[-1][1]
        for p_, c_ in items[1:-1]:
            e.new(p_).color = c_
    at.attribute_name, mu.operation = "k", "MULTIPLY"
    ln(r1.outputs[0], mu.inputs[0]), ln(at.outputs["Fac"], mu.inputs[1]), ln(mu.outputs[0], em.inputs["Strength"]), ln(cr.outputs[0], em.inputs["Color"])
    ln(em.outputs[0], ad.inputs[0]), ln(tp.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs[0])
    return m


def mats():
    m = MU.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["ml_cup"] = porcelain()
    m["ml_in"] = g(n("ml_in", (0.760, 0.735, 0.660), 0.22, (0.730, 0.700, 0.620), 6, 0.0), 0.20, 0.55)
    m["ml_wall"] = n("ml_wall", (0.560, 0.610, 0.640), 0.92, (0.480, 0.535, 0.570), 2.6, 0.10)
    m["ml_ceil"], m["w_"], m["w_k"] = dancing("ml_ceil", (0.660, 0.665, 0.620))
    m["ml_beam"] = U._wood("ml_beam", (0.180, 0.105, 0.058), (0.105, 0.060, 0.034), "y", 7.0, 0.3)
    m["ml_board"] = U._wood("ml_board", (0.125, 0.235, 0.330), (0.090, 0.180, 0.262), "x", 8.0, 0.14)
    m["ml_front"] = n("ml_front", (0.115, 0.220, 0.315), 0.55, (0.088, 0.178, 0.262), 7, 0.10)
    m["ml_top"] = U._wood("ml_top", (0.440, 0.290, 0.160), (0.310, 0.195, 0.105), "x", 7.0, 0.12)
    m["ml_floor"] = checks_("ml_floor", (0.330, 0.115, 0.062), (0.560, 0.480, 0.350), 0.30)
    m["ml_tile"] = Q.tiles("ml_tile", (0.640, 0.590, 0.470), (0.200, 0.160, 0.120), 0.155, 0.22)
    m["ml_tiler"] = g(n("ml_tiler", (0.290, 0.060, 0.034), 0.25, (0.230, 0.044, 0.026), 10, 0.03), 0.22, 0.55)
    m["ml_iron"] = g(met(n("ml_iron", (0.060, 0.062, 0.066), 0.45, (0.040, 0.040, 0.044), 26, 0.3), 0.6), 0.45, 0.5)
    m["ml_brass"] = BS._lit(g(met(n("ml_brass", (0.640, 0.420, 0.130), 0.30, (0.540, 0.340, 0.100), 60), 0.9), 0.28, 0.6), (0.60, 0.40, 0.13), 0.05)
    m["ml_soot"] = n("ml_soot", (0.012, 0.011, 0.011), 1.0)
    m["ml_white"] = n("ml_white", (0.640, 0.640, 0.600), 0.5, (0.560, 0.560, 0.520), 8, 0.06)
    m["ml_curt"] = n("ml_curt", (0.560, 0.120, 0.080), 0.95, (0.490, 0.100, 0.066), 320, 0.2)
    m["ml_pane"], m["ml_shine"] = Q.pane("ml_pane", 0.05)
    m["ml_web"] = n("ml_web", (0.460, 0.460, 0.450), 1.0)
    m["ml_wet"] = ME._wet("ml_wet", (0.020, 0.030, 0.024), 0.42)
    m["ml_drop"] = g(n("ml_drop", (0.300, 0.420, 0.400), 0.05), 0.04, 1.0)
    # him
    m["ml_coat"] = n("ml_coat", (0.040, 0.105, 0.066), 0.80, (0.030, 0.082, 0.052), 300, 0.14)
    m["ml_coatw"] = g(n("ml_coatw", (0.008, 0.026, 0.017), 0.24, (0.005, 0.019, 0.012), 60, 0.10), 0.20, 0.80)
    m["ml_vest"] = VD.stripes("ml_vest", [(0.420, 0.415, 0.360), (0.330, 0.340, 0.305)], 0.016, "X", 0.05)
    m["ml_trous"] = VD.stripes("ml_trous", [(0.200, 0.195, 0.175), (0.110, 0.110, 0.102)], 0.020, "X", 0.05)
    m["ml_linen"] = n("ml_linen", (0.560, 0.545, 0.470), 0.9, (0.480, 0.465, 0.395), 260, 0.15)
    m["ml_tie"] = n("ml_tie", (0.035, 0.040, 0.044), 0.6, (0.026, 0.030, 0.034), 200, 0.1)
    m["ml_shoe"] = g(n("ml_shoe", (0.016, 0.018, 0.017), 0.2), 0.20, 0.7)
    m["ml_hair"] = g(n("ml_hair", (0.020, 0.017, 0.013), 0.3, (0.036, 0.031, 0.022), 260, 0.05), 0.26, 0.7)
    m["ml_iris"] = n("ml_iris", (0.220, 0.420, 0.340), 0.2, (0.110, 0.260, 0.210), 150)
    m["ml_his"] = RU.skin("ml_his", (0.470, 0.395, 0.310), (0.400, 0.340, 0.265), (0.450, 0.265, 0.215), (0.220, 0.190, 0.150), 0.03)
    m["ml_hnail"] = n("ml_hnail", (0.420, 0.390, 0.320), 0.25)
    # me
    m["ml_rub"] = g(n("ml_rub", (0.840, 0.560, 0.040), 0.40, (0.790, 0.510, 0.034), 24, 0.03), 0.36, 0.45)
    m["ml_rubd"] = g(n("ml_rubd", (0.740, 0.460, 0.030), 0.45), 0.42, 0.4)
    m["ml_tee"] = VD.stripes("ml_tee", [(0.560, 0.545, 0.500), (0.560, 0.545, 0.500), (0.070, 0.095, 0.190)], 0.066, "Z", 0.05)
    m["ml_teep"] = n("ml_teep", (0.560, 0.545, 0.500), 0.92, (0.480, 0.466, 0.425), 280, 0.15)
    m["ml_apron"] = n("ml_apron", (0.190, 0.205, 0.225), 0.92, (0.150, 0.162, 0.180), 260, 0.2)
    m["ml_jean"] = n("ml_jean", (0.070, 0.100, 0.150), 0.95, (0.050, 0.074, 0.115), 240, 0.3)
    m["ml_skin"] = RU.skin("ml_skin", (0.420, 0.255, 0.170), (0.360, 0.208, 0.136), (0.440, 0.190, 0.135), (0.200, 0.110, 0.075), 0.03)
    m["ml_arm"] = RU.skin("ml_arm", (0.420, 0.255, 0.170), (0.365, 0.212, 0.140), (0.440, 0.195, 0.140), (0.200, 0.112, 0.078), 0.04)
    m["ml_nail"] = n("ml_nail", (0.550, 0.370, 0.290), 0.35)
    m["ml_mhair"] = n("ml_mhair", (0.110, 0.050, 0.022), 0.55, (0.160, 0.078, 0.034), 220, 0.05)
    m["ml_miris"] = n("ml_miris", (0.080, 0.130, 0.170), 0.2, (0.045, 0.080, 0.110), 160)
    m["ml_bhair"] = n("ml_bhair", (0.420, 0.250, 0.090), 0.6, (0.500, 0.320, 0.130), 220, 0.05)
    # ribbons
    for k, c_ in (("r", (0.560, 0.030, 0.036)), ("b", (0.040, 0.110, 0.440)), ("y", (0.720, 0.430, 0.040)), ("p", (0.640, 0.200, 0.270)), ("w", (0.640, 0.620, 0.560)), ("g", (0.010, 0.300, 0.090))):
        m["ml_r" + k] = g(n("ml_r" + k, c_, 0.35, tuple(0.82 * q for q in c_), 140, 0.03), 0.34, 0.6)
    # outside
    m["ml_turf"] = n("ml_turf", (0.110, 0.200, 0.042), 0.95, (0.200, 0.215, 0.070), 1.1, 0.5)
    m["ml_blade"] = n("ml_blade", (0.130, 0.240, 0.045), 0.7, (0.270, 0.280, 0.090), 0.5)
    m["ml_dry"] = n("ml_dry", (0.430, 0.330, 0.200), 0.98, (0.330, 0.245, 0.145), 2.2, 0.5)
    m["crownb"] = n("ml_crown", (0.050, 0.120, 0.028), 0.9, (0.105, 0.185, 0.045), 2.2, 0.9)
    m["ml_reed"] = n("ml_reed", (0.150, 0.250, 0.055), 0.7, (0.280, 0.280, 0.100), 2)
    m["ml_rhead"] = n("ml_rhead", (0.110, 0.056, 0.028), 0.95, (0.070, 0.036, 0.020), 60, 0.5)
    m["ml_pad"] = g(n("ml_pad", (0.060, 0.170, 0.050), 0.35, (0.100, 0.220, 0.070), 6), 0.32, 0.5)
    m["ml_lily"] = n("ml_lily", (0.700, 0.560, 0.560), 0.6, (0.620, 0.340, 0.380), 14)
    m["ml_stone"] = n("ml_stone", (0.300, 0.290, 0.255), 0.95, (0.200, 0.205, 0.180), 3.0, 0.6)
    m["ml_plast"] = n("ml_plast", (0.620, 0.590, 0.490), 0.95, (0.520, 0.490, 0.395), 1.6, 0.25)
    m["ml_plank"] = U._wood("ml_plank", (0.190, 0.120, 0.074), (0.110, 0.070, 0.045), "z", 6.0, 0.4)
    m["ml_wheel"] = U._wood("ml_wheel", (0.150, 0.100, 0.062), (0.080, 0.062, 0.042), "y", 7.0, 0.4)
    m["ml_roof"] = n("ml_roof", (0.300, 0.105, 0.058), 0.9, (0.210, 0.078, 0.046), 5, 0.4)
    m["ml_water"], m["pw_"], m["pw_k"] = KH.water("ml_water", 0.030)
    m["ml_water"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.045, 0.018, 1)
    m["ml_lit"], m["ml_litk"] = V.emit("ml_lit", (1.0, 0.62, 0.26), 0.0)
    m["ml_litw"], m["ml_litwk"] = V.emit("ml_litw", (1.0, 0.66, 0.30), 0.0)
    m["ml_soul"], m["ml_soulk"] = soulmat("ml_soul")
    m["ml_many"] = lights_mat("ml_many")
    m["ml_petal"] = n("ml_petal", (0.740, 0.420, 0.030), 0.8, (0.660, 0.320, 0.020), 60, 0.1)
    m["ml_seed"] = n("ml_seed", (0.060, 0.034, 0.018), 0.95, (0.100, 0.060, 0.030), 160, 0.6)
    m["ml_dried"] = n("ml_dried", (0.270, 0.215, 0.090), 0.95, (0.180, 0.135, 0.060), 8, 0.3)
    return m


# ---------------------------------------------------------------- the kitchen
class Kitchen:
    """set(on), pane light by water(t, k); door of the stove by stove(open 0..1, webs)."""

    def __init__(self, m):
        r, self.m = H.empty("ml_kitchen"), m
        # floor, walls, ceiling, beams
        bx("ml_flo", ((X0 + X1) / 2, (Y0 + Y1) / 2, -0.05), (X1 - X0 + 0.8, Y1 - Y0 + 0.8, 0.10), m["ml_floor"], r, 0.0)
        E.wall("ml_wb", X0 - 0.2, X1 + 0.2, ZC + 0.1, [], m["ml_wall"], r, 0.010, 3).location = (0, Y1, 0)
        o = E.wall("ml_wl", -Y1 - 0.2, -Y0 + 0.2, ZC + 0.1, [(-WIN[1], -WIN[0], WIN[2], WIN[3])], m["ml_wall"], r, 0.010, 5, 0.075, 0.30)
        o.matrix_local = tr((X0, 0, 0)) @ rot(PI / 2, 4, "Z") @ Matrix.Scale(-1, 4, (1, 0, 0)) if False else tr((X0, 0, 0)) @ rot(PI / 2, 4, "Z") @ rot(0, 4, "Z")
        # seen from the room (+X) the wall must face +X: plane y=0 facing -Y, turned by +90 degrees faces +X, its x runs along +Y
        me = o.data
        me.transform(Matrix.Scale(-1, 4, (1, 0, 0))), me.flip_normals()
        bx("ml_wr", (X1 + 0.05, 0, ZC / 2), (0.10, Y1 - Y0 + 0.6, ZC + 0.2), m["ml_wall"], r, 0.0)
        for x0, x1, z0, z1 in ((X0 - 0.2, DOOR[0], 0, ZC + 0.1), (DOOR[1], X1 + 0.2, 0, ZC + 0.1), (DOOR[0], DOOR[1], 2.05, ZC + 0.1)):
            bx("ml_wf", ((x0 + x1) / 2, Y0 - 0.05, (z0 + z1) / 2), (x1 - x0, 0.10, z1 - z0), m["ml_wall"], r, 0.0)
        bx("ml_cei", ((X0 + X1) / 2, (Y0 + Y1) / 2, ZC + 0.05), (X1 - X0 + 0.6, Y1 - Y0 + 0.6, 0.10), m["ml_ceil"], r, 0.0)
        for x in (-1.45, -0.10, 1.25):
            bx("ml_bea", (x, (Y0 + Y1) / 2, ZC - 0.065), (0.13, Y1 - Y0 + 0.2, 0.13), m["ml_beam"], r, 0.012)
        for a, b_, c_ in (((X0 + 0.008, 0, 0.055), (0.016, Y1 - Y0, 0.11), 0), ((X1 - 0.008, -0.6, 0.055), (0.016, 2.8, 0.11), 0)):
            bx("ml_ski", a, b_, m["ml_front"], r, 0.002)
        # the door behind us, shut
        for i in range(6):
            w = (DOOR[1] - DOOR[0]) / 6
            bx("ml_kdr", (DOOR[0] + w * (i + 0.5), Y0 - 0.060, 1.02), (w - 0.005, 0.040, 2.04), m["ml_front"], r, 0.004)
        for z in (0.42, 1.55):
            bx("ml_kdb", ((DOOR[0] + DOOR[1]) / 2, Y0 - 0.028, z), (DOOR[1] - DOOR[0] - 0.06, 0.026, 0.11), m["ml_front"], r, 0.004)
        for x, w in ((DOOR[0] - 0.045, 0.09), (DOOR[1] + 0.045, 0.09)):
            bx("ml_kdj", (x, Y0 + 0.010, 1.055), (w, 0.050, 2.11), m["ml_white"], r, 0.004)
        bx("ml_kdj", ((DOOR[0] + DOOR[1]) / 2, Y0 + 0.013, 2.095), (DOOR[1] - DOOR[0] + 0.18, 0.056, 0.09), m["ml_white"], r, 0.004)
        lathe("ml_kdk", [(0, 0.05), (0.022, 0.044), (0.026, 0.028), (0.010, 0.012), (0.012, 0.0)], m["ml_brass"], r, (0, 0, 0), 20).matrix_local = tr((DOOR[0] + 0.09, Y0 - 0.035, 1.02)) @ rot(-PI / 2, 4, "X")
        # the window: frame, bars, sill, two short curtains
        y0, y1, z0, z1 = WIN
        for y, w in ((y0 + 0.03, 0.06), ((y0 + y1) / 2, 0.045), (y1 - 0.03, 0.06)):
            bx("ml_fr", (X0 - 0.16, y, (z0 + z1) / 2), (0.055, w, z1 - z0), m["ml_white"], r, 0.004)
        for z, w in ((z0 + 0.03, 0.06), (z0 + 0.68, 0.040), (z1 - 0.03, 0.06)):
            bx("ml_fr", (X0 - 0.16, (y0 + y1) / 2, z), (0.048, y1 - y0, w), m["ml_white"], r, 0.004)
        bx("ml_sil", (X0 - 0.03, (y0 + y1) / 2, z0 - 0.018), (0.34, y1 - y0 + 0.16, 0.036), m["ml_top"], r, 0.006)
        self.glass = E.solid("ml_gl", [(X0 - 0.165, y0, z0), (X0 - 0.165, y1, z0), (X0 - 0.165, y1, z1), (X0 - 0.165, y0, z1)], [(0, 1, 2, 3)], m["ml_pane"], r, False)
        self.glass.visible_shadow = False
        D.tube("ml_rod", [V3((X0 + 0.05, y0 - 0.14, z1 + 0.08)), V3((X0 + 0.05, y1 + 0.14, z1 + 0.08))], 0.009, m["ml_brass"], r)
        for s_, a, b_ in ((0, y0 - 0.12, y0 + 0.16), (1, y1 - 0.16, y1 + 0.12)):
            o = V.grid("ml_cur", 60, 12, lambda u, v, a=a, b_=b_: (X0 + 0.055 + 0.020 * np.sin(u * 34) * (0.4 + 0.6 * (1 - v)), a + (b_ - a) * u, z0 - 0.10 + (z1 + 0.09 - z0 + 0.10) * v), m["ml_curt"])
            o.parent = r
        # the shelves and what holds them; the dresser below
        for j, z in enumerate(SHELF):
            bx("ml_she", ((-1.99 + 1.02) / 2, Y1 - 0.105, z - 0.012), (3.01, 0.20, 0.024), m["ml_board"], r, 0.003)
            bx("ml_lip", ((-1.99 + 1.02) / 2, Y1 - 0.202, z + 0.004), (3.01, 0.010, 0.022), m["ml_board"], r, 0.002) if False else None
        for x in (-1.985, -0.99, 0.02, 1.015):
            bx("ml_upr", (x, Y1 - 0.105, 1.57), (0.022, 0.205, 1.30), m["ml_front"], r, 0.003) if x in (-1.985, 1.015) else None
            bx("ml_brk", (x, Y1 - 0.020, 1.50), (0.030, 0.026, 1.12), m["ml_front"], r, 0.002) if x not in (-1.985, 1.015) else None
        bx("ml_cor", ((-1.99 + 1.02) / 2, Y1 - 0.105, 2.235), (3.09, 0.235, 0.050), m["ml_front"], r, 0.010)
        bx("ml_dre", ((-1.99 + 1.02) / 2, Y1 - 0.25, 0.42), (2.98, 0.48, 0.80), m["ml_front"], r, 0.004)
        bx("ml_dtp", ((-1.99 + 1.02) / 2, Y1 - 0.265, 0.840), (3.04, 0.55, 0.038), m["ml_top"], r, 0.006)
        for i in range(6):
            x = -1.99 + 3.01 * (i + 0.5) / 6
            bx("ml_drw", (x, Y1 - 0.492, 0.725), (0.460, 0.016, 0.135), m["ml_board"], r, 0.004), bx("ml_dor", (x, Y1 - 0.492, 0.360), (0.460, 0.016, 0.545), m["ml_board"], r, 0.004)
            for z in (0.725, 0.57):
                lathe("ml_kno", [(0, 0.026), (0.010, 0.024), (0.014, 0.016), (0.008, 0.006), (0.010, 0.0)], m["ml_white"], r, (0, 0, 0), 18).matrix_local = tr((x + (0.0 if z > 0.6 else 0.17 * (1 if i % 2 else -1)), Y1 - 0.500, z)) @ rot(PI / 2, 4, "X")
        # the stove: tiles to the ceiling, cold
        s_ = self.st = H.empty("ml_stove", r)
        xm, xw = (SX[0] + SX[1]) / 2, SX[1] - SX[0]
        ym, yw = (SY[0] + SY[1]) / 2, SY[1] - SY[0]
        t = 0.05                                                # the box is hollow behind its door
        dx0, dx1, dz0, dz1 = FIRE.x - 0.165, FIRE.x + 0.165, 0.30, 0.62
        for c_, sz in ((((SX[0] + dx0) / 2, SY[0] + t / 2, 0.45), (dx0 - SX[0], t, 0.90)), (((dx1 + SX[1]) / 2, SY[0] + t / 2, 0.45), (SX[1] - dx1, t, 0.90)), ((FIRE.x, SY[0] + t / 2, dz0 / 2), (dx1 - dx0, t, dz0)),
                       ((FIRE.x, SY[0] + t / 2, (dz1 + 0.90) / 2), (dx1 - dx0, t, 0.90 - dz1)), ((SX[0] + t / 2, ym + t / 2, 0.45), (t, yw - t, 0.90)), ((SX[1] - t / 2, ym + t / 2, 0.45), (t, yw - t, 0.90))):
            bx("ml_stb", c_, sz, m["ml_tile"], s_, 0.004)
        bx("ml_stp", (xm, ym, 0.918), (xw + 0.05, yw + 0.05, 0.036), m["ml_iron"], s_, 0.006)
        bx("ml_stf", (xm, ym, 0.055), (xw + 0.03, yw + 0.03, 0.11), m["ml_tiler"], s_, 0.006)
        bx("ml_twr", (xm, SY[1] - 0.17, (0.936 + ZC) / 2), (xw, 0.36, ZC - 0.936), m["ml_tile"], s_, 0.006)
        bx("ml_tws", (xm, SY[1] - 0.17, 1.52), (xw + 0.05, 0.42, 0.040), m["ml_tiler"], s_, 0.010)
        for q in range(2):                                      # the inside
            bx("ml_inn", (FIRE.x, SY[0] + 0.05 + 0.32 + 0.001, 0.46), (0.60, 0.012, 0.56), m["ml_soot"], s_, 0.0) if q == 0 else bx("ml_inn", (FIRE.x, SY[0] + 0.21, 0.225), (0.60, 0.32, 0.10), m["ml_soot"], s_, 0.0)
        for sx in (-1, 1):
            bx("ml_inn", (FIRE.x + sx * 0.235, SY[0] + 0.21, 0.46), (0.012, 0.32, 0.56), m["ml_soot"], s_, 0.0)
        bx("ml_inn", (FIRE.x, SY[0] + 0.21, 0.70), (0.50, 0.32, 0.012), m["ml_soot"], s_, 0.0)
        for i, (x, y, a) in enumerate(((-0.10, 0.02, 0.3), (0.02, -0.02, -0.25), (0.11, 0.05, 0.12), (-0.02, 0.05, 1.3), (0.05, 0.0, -1.1))):
            o = D.tube("ml_log", [V3((-0.13, 0, 0)), V3((0, 0.004, 0.003)), V3((0.13, 0, 0))], 0.020 + 0.004 * (i % 2), m["ml_beam"], s_)
            o.matrix_local = tr((FIRE.x + x * 0.6, FIRE.y + y - 0.02, 0.300 + 0.034 * (i // 2))) @ rot(a, 4, "Z")
        for z0_, z1_, x0_, x1_ in ((dz0 - 0.03, dz0, dx0 - 0.03, dx1 + 0.03), (dz1, dz1 + 0.03, dx0 - 0.03, dx1 + 0.03), (dz0, dz1, dx0 - 0.03, dx0), (dz0, dz1, dx1, dx1 + 0.03)):
            bx("ml_dfr", ((x0_ + x1_) / 2, SY[0] - 0.008, (z0_ + z1_) / 2), (x1_ - x0_, 0.026, z1_ - z0_), m["ml_iron"], s_, 0.003)
        h = self.hinge = H.empty("ml_hinge", s_, (dx1 + 0.004, SY[0] - 0.026, (dz0 + dz1) / 2))
        bx("ml_sdr", (-(dx1 - dx0) / 2 - 0.004, 0, 0), (dx1 - dx0 + 0.030, 0.016, dz1 - dz0 + 0.030), m["ml_iron"], h, 0.004)
        bx("ml_sdp", (-(dx1 - dx0) / 2 - 0.004, -0.010, 0), (dx1 - dx0 - 0.060, 0.010, dz1 - dz0 - 0.070), m["ml_iron"], h, 0.006)
        for i in range(5):
            bx("ml_sdv", (-(dx1 - dx0) / 2 - 0.004 + 0.036 * (i - 2), -0.016, -0.085), (0.012, 0.006, 0.050), m["ml_soot"], h, 0.002)
        D.tube("ml_sdh", [V3((-(dx1 - dx0) + 0.012, -0.012, 0.030)), V3((-(dx1 - dx0) + 0.008, -0.050, 0.030)), V3((-(dx1 - dx0) + 0.008, -0.050, -0.040))], 0.007, m["ml_brass"], h)
        for z in (-0.10, 0.10):
            lathe("ml_hng", [(0.0, 0.0), (0.009, 0.0), (0.009, 0.05), (0.0, 0.05)], m["ml_iron"], h, (0.0, 0, z - 0.025), 14)
        for q in ((1.56, 1.10), (1.92, 1.10)):
            lathe("ml_hob", [(0.0, 0.004), (0.095, 0.004), (0.100, 0.0), (0.100, -0.004)], m["ml_iron"], s_, (q[0], q[1] + 0.06, 0.938), 48)
        # cobwebs on the door: nobody has opened it for a very long time
        L, g_ = [], np.random.default_rng(4)
        hd = np.array((dx0 + 0.008, SY[0] - 0.072, 0.47))
        ends = [np.array(q) for q in ((dx0 - 0.028, SY[0] - 0.024, 0.655), (dx0 - 0.030, SY[0] - 0.024, 0.545), (dx0 - 0.030, SY[0] - 0.024, 0.42), (dx0 - 0.028, SY[0] - 0.024, 0.33), (dx0 + 0.07, SY[0] - 0.040, 0.36), (dx0 + 0.10, SY[0] - 0.040, 0.50), (dx0 + 0.08, SY[0] - 0.040, 0.61))]
        ln_ = lambda a, b_, sag: a + (b_ - a) * np.linspace(0, 1, 9)[:, None] - np.array((0, 0, 1)) * sag * np.sin(np.linspace(0, PI, 9))[:, None]    # noqa: E731
        for e in ends:
            L.append(ln_(hd, e, 0.004))
        for f in (0.28, 0.45, 0.62, 0.80, 0.95):
            for a, b_ in zip(ends, ends[1:] + ends[:1]):
                L.append(ln_(hd + (a - hd) * f, hd + (b_ - hd) * f * (1 + 0.05 * g_.normal()), 0.006))
        self.web = E.tubes("ml_web", np.array(L), 0.00055, m["ml_web"], s_, 4)
        # matches on the ledge
        q = self.box = H.empty("ml_mbx", s_)
        bx("ml_mb", (0, 0, 0.011), (0.056, 0.038, 0.020), m["ml_ry"], q, 0.001), bx("ml_mbs", (0, -0.0195, 0.011), (0.054, 0.0012, 0.014), m["ml_seed"], q, 0.0), bx("ml_mbl", (0, 0, 0.0216), (0.040, 0.026, 0.0008), m["ml_rr"], q, 0.0)
        q.matrix_local = tr((1.52, SY[1] - 0.340, 1.540)) @ rot(0.3, 4, "Z")
        # a table at the window, ribbons on spools, a jar of reeds
        tx, ty = -1.42, -0.62
        bx("ml_tbt", (tx, ty, 0.745), (1.06, 0.74, 0.034), m["ml_top"], r, 0.006)
        for a in (-1, 1):
            for b_ in (-1, 1):
                bx("ml_tbl", (tx + a * 0.46, ty + b_ * 0.31, 0.365), (0.055, 0.055, 0.73), m["ml_front"], r, 0.006)
            bx("ml_tba", (tx, ty + a * 0.33, 0.680), (0.90, 0.022, 0.085), m["ml_front"], r, 0.003)
        for i, k in enumerate("rbypw"):
            q = H.empty("ml_spo", r, (tx - 0.36 + 0.105 * i, ty + 0.20 - 0.03 * (i % 2), 0.763))
            lathe("ml_spr", [(0.0, 0.0), (0.040, 0.0), (0.040, 0.030), (0.0, 0.030)], m["ml_r" + k], q, (0, 0, 0.004), 40)
            lathe("ml_spw", [(0.0, 0.0), (0.043, 0.0), (0.043, 0.004), (0.0, 0.004)], m["ml_top"], q, (0, 0, 0), 40), lathe("ml_spw", [(0.0, 0.0), (0.043, 0.0), (0.043, 0.004), (0.006, 0.0045), (0.006, 0.003), (0.0, 0.003)], m["ml_top"], q, (0, 0, 0.034), 40)
        self.root = r
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.set()

    def set(self, on=True, web=True, opened=0.0):
        show(self.all, on)
        self.web.hide_render = not (on and web)
        self.hinge.rotation_euler = (0, 0, 2.05 * opened)

    def water(self, t, k):
        self.m["w_"].default_value, self.m["w_k"].default_value = 0.42 * t, k


class Cups:
    """All of them. set(on, down, at): down True = every cup but the new one stands on its head."""

    def __init__(self, m):
        me = cup_mesh(m)
        g = random.Random(82)
        order = [q for q in range(47) if q != 5]
        self.c, bag = {}, []
        for j in range(4):
            for i in range(N):
                if (j, i) == NEW:
                    continue
                if not bag:
                    bag = order[:]
                    g.shuffle(bag)
                near = {int(self.c[q].o["cell"]) for q in ((j, i - 1), (j, i - 2), (j - 1, i), (j - 1, i - 1), (j - 1, i + 1)) if q in self.c}
                k = next((q for q in range(len(bag)) if bag[q] not in near), 0)
                c_ = Cup(me, f"ml_cup{j}_{i}", 5 if (j, i) == HIS else bag.pop(k))
                c_.turn = g.uniform(-0.9, 0.7)
                self.c[j, i] = c_
        self.his = self.c[HIS]
        self.his.turn = -0.35
        self.new = Cup(me, "ml_cupg", 47)
        self.new.turn = -0.25
        self.o = [c_.o for c_ in self.c.values()] + [self.new.o]

    def set(self, on=True, down=True, new=None):
        """new: None (not there), "up", "down"."""
        for (j, i), c_ in self.c.items():
            c_.put(cup_at(j, i) if on else None, down), c_.light()
        self.new.put(cup_at(*NEW) + V3((0, 0, 0.0008 if new == "down" else 0)) if on and new else None, new == "down"), self.new.light()

    def tick(self, c_, at, p, t, down=True, k=1.0):
        """A cup that is knocked from the inside, at the seconds in `at`."""
        q = 0.0
        for a in at:
            if 0 <= t - a < 0.42:
                q += 0.050 * k * S((t - a) * 62) * math.exp(-(t - a) * 11)
        c_.put(p, down, tilt=abs(q) * (1 if int((t * 62 / PI)) % 2 else 1), a=c_.turn + 0.35 * q)


def card(m, name="ml_card"):
    """The postcard under the green cup."""
    mt = VD.printed("ml_cardm", "ml_card.jpg")[0]
    o = E.solid(name, [(-0.074, -0.0525, 0), (0.074, -0.0525, 0), (0.074, 0.0525, 0), (-0.074, 0.0525, 0)], [(0, 1, 2, 3)], mt, None, False)
    lay = o.data.uv_layers.new(name="UVMap")
    for lp, q in zip(o.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[lp.index].uv = q
    return o


# ---------------------------------------------------------------- him
def _miller(v):
    """A long mild face with wide cheeks."""
    for a, b_, r in (((0.052, -0.055, -0.050), (-0.004, 0.002, 0.0), 0.026), ((0.0, -0.100, -0.026), (0, 0.004, -0.002), 0.017), ((0.0, -0.080, -0.105), (0, -0.001, -0.004), 0.026)):
        v = SO.bump(v, a, b_, r)
    return v


class Miller:
    """Tall, thin, very polite. A green tailcoat; the left tail is wet and drips. pose(M, face, tail, wet, **pose keywords); M may carry a scale."""
    KK = 1.17

    def __init__(self, m):
        self.m, k = m, self.KK
        b_ = BT.Homem(dict(m, straw_=m["ml_vest"], leath=m["ml_shoe"], ivory=m["ml_brass"], menail=m["ml_hnail"], iris=m["ml_iris"], bhair=m["ml_hair"]), "mi", k, (0.4, 0.4, 0.33), "ml_coat", "ml_trous", "ml_hair", "deacon",
                      (((0.052, -0.055, -0.050), (-0.004, 0.002, 0.0), 0.026), ((0.0, -0.100, -0.026), (0, 0.004, -0.002), 0.017), ((0.0, -0.080, -0.105), (0, -0.001, -0.004), 0.026)), "straw_", 31)
        self.b, self.g, self.h = b_, b_.g, b_.h
        g = self.g
        for o in [q for h in g.hands for q in fam(h.root)] + [q for q in fam(self.h.root) if q.type == "MESH"]:
            if o.type == "MESH":
                for i, q in enumerate(o.data.materials):
                    if q and q.name.startswith("mi_skin"):
                        o.data.materials[i] = m["ml_his"]
        rt, zs = g.root, g.zs
        for o in fam(rt):                                       # a slim man
            if o.name.startswith(("l_coat", "l_seat")):
                for v in o.data.vertices:
                    v.co.x *= 0.92
                    v.co.y *= 0.90
                    v.co.z = min(v.co.z, 1.276)
            if o.name.startswith("mi_sh"):                      # and his shoulders slope
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.160, 0.004, zs - 0.060))
                    v.co = c_ + (v.co - c_) * 0.86
            if o.name.startswith(("l_pocket", "l_button", "l_collar")):
                o.hide_render = True
                o.name = "gone"
        for o in [q for q in fam(rt) if q.name.startswith("gone")]:
            bpy.data.objects.remove(o)
        me = [o for o in fam(rt) if o.name.startswith("l_coat")][0]
        bpy.context.view_layer.update()

        def skin(x, z, off, back=False):
            hit, p, n_, _ = me.ray_cast(V3((x, 3 if back else -3, z)), V3((0, -1 if back else 1, 0)))
            y = p.y if hit else (0.10 if back else -0.10)
            return V3((x, y + (off if back else -off), z))
        # the open front: waistcoat, shirt, lapels, two rows of buttons
        nz_ = 26
        P = []
        for j in range(nz_):
            z = 0.835 + (1.262 - 0.835) * j / (nz_ - 1)
            w = 0.018 + 0.060 * ease(z, 0.86, 1.05) - 0.018 * ease(z, 1.12, 1.26)
            P.append([tuple(skin(w * u, z, 0.0035)) for u in np.linspace(-1, 1, 15)])
        sheet_ = lambda nm, R, mt: E.solid(nm, [q for r_ in R for q in r_], [(j * len(R[0]) + i, j * len(R[0]) + i + 1, (j + 1) * len(R[0]) + i + 1, (j + 1) * len(R[0]) + i) for j in range(len(R) - 1) for i in range(len(R[0]) - 1)], mt, rt)    # noqa: E731
        sheet_("mi_vest", P, m["ml_vest"])
        P = []
        for j in range(12):
            z = 1.120 + (1.268 - 1.120) * j / 11
            w = 0.004 + 0.040 * (j / 11) ** 0.9
            P.append([tuple(skin(w * u, z, 0.0062)) for u in np.linspace(-1, 1, 9)])
        sheet_("mi_shirt", P, m["ml_linen"])
        for s_ in (-1, 1):
            P = []
            for j in range(24):
                z = 0.905 + (1.272 - 0.905) * j / 23
                w = 0.018 + 0.060 * ease(z, 0.86, 1.05) - 0.018 * ease(z, 1.12, 1.26)
                q = 0.006 + 0.046 * ease(z, 0.92, 1.13) * (1 - 0.75 * ease(z, 1.19, 1.27)) * (0.72 if 1.165 < z < 1.180 else 1.0)
                P.append([tuple(skin(s_ * (w - 0.004 + q * u), z, 0.0075 + 0.004 * S(PI * u))) for u in np.linspace(0, 1, 7)][::s_])
            o = sheet_("mi_lapel", P, m["ml_coat"])
            for i in range(3):
                p = skin(s_ * 0.098, 0.905 + 0.075 * i, 0.004)
                lathe("mi_btn", [(0, 0.007), (0.007, 0.006), (0.011, 0.002), (0.011, 0.0)], m["ml_brass"], rt, (0, 0, 0), 20).matrix_local = tr(p) @ rot(PI / 2, 4, "X")
        for i in range(5):
            p = skin(0.0, 0.865 + 0.050 * i, 0.0055)
            lathe("mi_btv", [(0, 0.004), (0.005, 0.003), (0.006, 0.0)], m["ml_brass"], rt, (0, 0, 0), 14).matrix_local = tr(p) @ rot(PI / 2, 4, "X")
        b_.at = b_.at + V3((0, 0, -0.022))
        # collar and a soft bow
        nk = zs + 0.185 - 0.165
        D.loft("mi_col", [[(C(a) * r_, S(a) * (r_ + 0.004) + 0.004, nk + z - 0.010 * max(0, -S(a)) * (z > 0.02)) for a in [2 * PI * i / 60 for i in range(60)]] for z, r_ in ((-0.050, 0.086), (-0.024, 0.076), (0.004, 0.068), (0.026, 0.066), (0.046, 0.067), (0.045, 0.064), (0.0, 0.062))], m["ml_linen"], rt, cap=False)
        for s_ in (-1, 1):
            D.loft("mi_bow", [[(s_ * x, -0.078 - 0.010 * C(a), nk + 0.004 + w * S(a) - 0.12 * x) for a in [2 * PI * i / 16 for i in range(16)]] for x, w in ((0.003, 0.008), (0.016, 0.017), (0.040, 0.024), (0.054, 0.018), (0.058, 0.002))], m["ml_tie"], rt)
        D.loft("mi_bow", [[(x, -0.086 - 0.008 * C(a), nk + 0.004 + w * S(a)) for a in [2 * PI * i / 16 for i in range(16)]] for x, w in ((-0.010, 0.002), (-0.008, 0.011), (0.008, 0.011), (0.010, 0.002))], m["ml_tie"], rt)
        # the skirt of the coat: cut away in front, two tails behind; the left one (his own +X) is wet
        self.tails = []
        nu, nv = 26, 34
        for s_ in (-1, 1):
            F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
            o = E.solid(f"mi_tail{s_}", np.zeros((nu * nv, 3)), F, m["ml_coat"], rt)
            o.data.materials.append(m["ml_coatw"])
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            if s_ > 0:
                o.data.polygons.foreach_set("material_index", [int(j > 9 + 3 * S(i * 1.1) + 2 * S(i * 0.43 + 1)) for j in range(nv - 1) for i in range(nu - 1)])
            self.tails.append((s_, o))
        self.nu, self.nv = nu, nv
        self.drip = [lathe("mi_drop", [(0.0001, -0.0062), (0.0040, -0.0045), (0.0052, 0.0), (0.0036, 0.0052), (0.0001, 0.0125)], m["ml_drop"], None, (0, 0, 0), 16) for _ in range(4)]
        self.tip = self.eye = V3((0, 0, 0))
        self.sway(0.0)
        tops = set()                                            # everything that is posed on its own (arms, legs, hands are not children of the body)
        for o in self.b.objs() + [q for _, q in self.tails] + [g.root, self.h.root] + [q for a in g.arms for q in a] + [q for a in g.leg for q in a] + [h.root for h in g.hands]:
            while o.parent:
                o = o.parent
            tops.add(o.name)
        self.tops = [bpy.data.objects[q] for q in sorted(tops)]
        self.hide()

    def sway(self, t, walk=0.0, k=1.0):
        nu, nv = self.nu, self.nv
        for s_, o in self.tails:
            u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
            a = -PI / 2 + PI * 1.0                              # start at the side seam, end at the middle of the back
            top = s_ * (0.02 + (1 - u) * 1.62)                  # angle from the back (0) to the front of the hip
            rx, ry = 0.182, 0.136
            narrow = 1 - 0.60 * np.clip((v - 0.06) / 0.94, 0, 1) ** 0.62 * u ** 0.0
            ang = s_ * 0.02 + (top - s_ * 0.02) * narrow
            fl = 1 + 0.10 * v + 0.05 * np.sin(PI * v)
            sw = (0.018 * math.sin(2.1 * t + 0.6 * s_) + 0.030 * walk * math.sin(t * 7.6 + s_)) * v ** 1.5
            x = np.sin(ang) * rx * fl + sw
            y = np.cos(ang) * ry * fl + 0.006 * np.sin(ang * 13 + s_) * v + 0.030 * v ** 2 + 0.02 * walk * v ** 2
            z = 0.905 - 0.535 * v * (0.35 + 0.65 * np.clip(u * 1.9, 0, 1) ** 0.8) - 0.012 * (1 - np.abs(2 * u - 1)) * v
            o.data.vertices.foreach_set("co", np.stack([x, y, z], 2).astype(np.float32).ravel()), o.data.update()
            if s_ > 0:
                i = int(np.argmin(z))
                self.low = V3((float(x.ravel()[i]) - 0.004, float(y.ravel()[i]), float(z.ravel()[i])))

    def objs(self):
        return [o for o in self.b.objs() if not o.name.startswith("mi_h")] + [o for _, o in self.tails]

    def hide(self):
        self.b.hide()
        for q in self.drip:
            q.matrix_world = FAR

    def pose(self, M, face=None, t=0.0, walk=0.0, drops=(), floor=0.0, size=1.0, **kw):
        """drops: seconds since each drop let go. size: he shrinks towards the point where he stands."""
        self.sway(t, walk)
        self.b.pose(M, dict(dict(lids=0.95, smile=0.30), **(face or {})), None, **kw)
        self.eye = self.b.eye
        self.tip = self.g.root.matrix_world @ self.low
        k = 1.0
        if size != 1.0:
            p = M.translation
            X = tr(p) @ Matrix.Scale(size, 4) @ tr(-p)
            bpy.context.view_layer.update()
            new = [(o, X @ o.matrix_world) for o in self.tops]
            for o, q in new:
                o.matrix_world = q
            bpy.context.view_layer.update()
            self.eye, self.tip, k = X @ self.eye, X @ self.tip, size
        for q, a in zip(self.drip, list(drops) + [None] * 4):
            z = None if a is None or a < 0 else self.tip.z - 0.006 * k - (4.9 * max(0, a - 0.12) ** 2 if a < 3 else 99)
            if z is None or z < floor:
                q.matrix_world = FAR
            else:
                q.matrix_world = tr((self.tip.x, self.tip.y, z)) @ Matrix.Scale(k * (0.4 + 0.6 * min(1, a / 0.12)), 4)


# ---------------------------------------------------------------- me, and other people
def myarm(m, name, s):
    """My own arm: a rubber glove up to the elbow, a striped sleeve."""
    a = MU.Arm(dict(m, mu_navy=m["ml_teep"], mu_navyr=m["ml_rubd"], mu_mine=m["ml_rub"], mu_nail=m["ml_rub"]), name, s, "me")
    return a


def me_(m, name="ml_me"):
    """Fifteen, a striped T-shirt, an apron, yellow gloves."""
    p = SL.pupil(m, name, 1.10, "ml_skin", "ml_arm", "ml_nail", "ml_mhair", "boy", "ml_tee", "ml_jean", "ml_shoe", curls=True, iris="ml_miris")
    for h in p.g.hands if hasattr(p.g, "hands") else []:
        for o in fam(h.root):
            if o.type == "MESH":
                for i in range(len(o.data.materials)):
                    o.data.materials[i] = m["ml_rub"]
    for e in p.g.arms:                                          # the gloves reach half way up the forearm
        for q in fam(e[1]):
            if q.type == "MESH":
                q.data = q.data.copy()
                for i in range(len(q.data.materials)):
                    q.data.materials[i] = m["ml_rub"]
    return p


def mrs(m):
    """Mrs. Hale: seventy, a cardigan."""
    m2 = dict(m, fu_skin=m["ml_skin"], fu_nail=m["ml_nail"], fu_wool=m["ml_curt"], fu_jeand=m["ml_apron"], fu_hair=m["greyh"] if "greyh" in m else m["ml_white"], fu_iris=m["ml_miris"], fu_bark=m["ml_shoe"])
    return FU.Mama(m2)


class Ribbons:
    """Six ribbons that hang from his hand. set(where, t, pulled): the green one can be drawn out towards a point."""
    ORDER = "rbywpg"

    def __init__(self, m):
        self.nv = 34
        F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(self.nv - 1)]
        self.o = [E.solid("ml_rib" + k, np.zeros((2 * self.nv, 3)), F, m["ml_r" + k], None) for k in self.ORDER]
        self.set()

    def set(self, p=None, t=0.0, side=(1, 0, 0), pull=None, k=0.0, L=0.46):
        for i, o in enumerate(self.o):
            o.hide_render = o.hide_viewport = p is None
            if p is None:
                continue
            u = np.linspace(0, 1, self.nv)[:, None]
            a, s_ = np.array(V3(p)), np.array(V3(side).normalized())
            f = i - 2.5
            c_ = a + s_ * f * (0.010 + 0.034 * u ** 0.8) + np.array((0, 0, -1.0)) * u * L * (1 - 0.05 * (i % 3)) + np.array(V3((0, 0, 1)).cross(V3(s_))) * 0.012 * np.sin(5 * u + i * 1.7 + 1.3 * t) * u
            c_ = c_ + s_ * 0.010 * np.sin(6 * u + 2 * i + 1.1 * t) * u
            if self.ORDER[i] == "g" and pull is not None and k > 0:
                b_ = np.array(V3(pull))
                w = a + s_ * f * 0.010 + (b_ - a - s_ * f * 0.010) * np.minimum(1, u * 1.35) + np.array((0, 0, -1.0)) * (0.07 * np.sin(PI * np.minimum(1, u * 1.35)) + 0.42 * np.maximum(0, u - 0.74) * 2)
                c_ = c_ * (1 - k) + w * k
            tw = 0.5 * np.sin(3.1 * u + i) + 0.35 * np.sin(1.2 * t + i)
            n_ = np.array(V3((0, 0, 1)).cross(V3(s_)))
            d = (s_ * np.cos(tw) + n_ * np.sin(tw)) * 0.0095
            v = np.empty((2 * self.nv, 3))
            v[0::2], v[1::2] = c_ - d, c_ + d
            o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()), o.data.update()


# ---------------------------------------------------------------- what is in the cups
class Soul:
    """A bubble with a light in it. set(place or None, radius, cam, t, k)."""

    def __init__(self, m, name="ml_soul1"):
        self.m = m
        n, k = 48, 28
        v = [(C(2 * PI * i / n) * S(PI * j / (k - 1)), S(2 * PI * i / n) * S(PI * j / (k - 1)), C(PI * j / (k - 1))) for j in range(k) for i in range(n)]
        self.u = np.array(v)
        self.o = E.solid(name, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)], m["ml_soul"], None)
        self.o.visible_shadow = self.o.visible_diffuse = False
        self.halo, self.core = HU.halo(name + "h", (1.0, 0.70, 0.34)), HU.halo(name + "c", (1.0, 0.84, 0.56))
        self.li = BZ.lamp(name + "l", "POINT", (1.0, 0.74, 0.42), 0.0, 0.05)
        self.li.visible_glossy = False
        self.set()

    def set(self, p=None, r=0.05, cam=(0, 0, 0), t=0.0, k=1.0, e=1.0, stretch=0.0):
        self.o.hide_render = self.o.hide_viewport = p is None
        self.li.data.energy = 0.0
        if p is None:
            self.halo((0, 0, -300), cam, 0.1, 0.0), self.core((0, 0, -300), cam, 0.1, 0.0)
            return
        p, cam = V3(p), V3(cam)
        w = 1 + 0.045 * np.sin(5.3 * t + 2.2 * self.u[:, 0] + 1.4 * self.u[:, 2]) + 0.035 * np.sin(7.1 * t + 2.6 * self.u[:, 1] - 1.7 * self.u[:, 2])
        self.o.data.vertices.foreach_set("co", (self.u * w[:, None] * np.array((1 - 0.25 * stretch, 1 - 0.25 * stretch, 1 + 0.5 * stretch))).astype(np.float32).ravel()), self.o.data.update()
        self.o.matrix_world = tr(p) @ Matrix.Scale(r, 4)
        to = (cam - p).normalized()
        self.halo(tuple(p - to * r * 0.9), tuple(cam), r * 4.6, 0.30 * k), self.core(tuple(p + to * r * 0.2), tuple(cam), r * 0.80, 0.55 * k)
        self.li.location, self.li.data.energy = p, 2.6 * e * k


class Lights:
    """Very many of them. set(P (n, 3), r (n), k (n), cam)."""

    def __init__(self, m, n=130):
        self.n = n
        self.o = E.solid("ml_lights", np.zeros((4 * n, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], m["ml_many"], None, False)
        lay = self.o.data.uv_layers.new(name="UVMap")
        for lp in self.o.data.loops:
            lay.data[lp.index].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[lp.vertex_index % 4]
        self.o.data.attributes.new("k", "FLOAT", "POINT")
        self.o.visible_shadow = self.o.visible_diffuse = False
        self.set()

    def set(self, P=None, r=None, k=None, cam=(0, 0, 0)):
        self.o.hide_render = self.o.hide_viewport = P is None
        if P is None:
            return
        P = np.asarray(P, float)
        f = np.array(V3(cam)) - P
        f /= np.linalg.norm(f, axis=1)[:, None]
        a = np.cross(np.array((0, 0, 1.0)), f)
        a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9
        b_ = np.cross(f, a)
        q = (np.asarray(r) * 2.75)[:, None]
        v = np.stack([P - a * q - b_ * q, P + a * q - b_ * q, P + a * q + b_ * q, P - a * q + b_ * q], 1)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.attributes["k"].data.foreach_set("value", np.repeat(np.asarray(k, np.float32), 4)), self.o.data.update()


# ---------------------------------------------------------------- outside
def far_(x, y):
    """Distance from the edge of the pond (negative = water)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    a = np.arctan2((y - PC[1]) / PB, (x - PC[0]) / PA)
    k = 1 + 0.035 * np.sin(3 * a + 0.6) + 0.022 * np.sin(5 * a + 2.0)
    q = np.sqrt(((x - PC[0]) / PA) ** 2 + ((y - PC[1]) / PB) ** 2)
    return (q - k) * 13.4


def gz(x, y):
    d = far_(x, y)
    q = np.clip((d + 1.0) / 1.9, 0, 1)
    q = q * q * (3 - 2 * q)
    x, y = np.asarray(x, float), np.asarray(y, float)
    hill = 1.7 * np.clip((d - 9) / 26, 0, 1) ** 1.4
    near = np.clip(d / 4, 0, 1)
    return -1.35 + 1.35 * q + (0.05 * np.sin(x * 0.7 + 1.3) * np.sin(y * 0.6) + hill) * near * np.clip((np.hypot(x - 0.5, y - 1) - 4.5) / 6, 0, 1)


def g1(x, y):
    return float(gz(np.array([float(x)]), np.array([float(y)]))[0])


def reeds_(rng, m, spots):
    V_, F_, H_, G_ = [], [], [], []
    for cx, cy, n, sp in spots:
        for _ in range(n):
            x, y = cx + rng.gauss(0, sp), cy + rng.gauss(0, sp)
            z0, h = max(g1(x, y), PZ - 0.25), rng.uniform(0.9, 1.9)
            a, lean, b_, w0, base = rng.uniform(0, 6.3), rng.uniform(0.02, 0.24) * h, rng.uniform(0, 3.14), rng.uniform(0.006, 0.012), len(V_)
            for k in range(7):
                u = k / 6
                c_ = V3((x + C(a) * lean * u ** 2.2, y + S(a) * lean * u ** 2.2, z0 + h * u - 0.12 * lean * u ** 3))
                w = V3((C(b_), S(b_), 0)) * w0 * (1 - 0.8 * u)
                V_ += [tuple(c_ - w), tuple(c_ + w)]
                if k:
                    F_.append((base + 2 * k - 2, base + 2 * k - 1, base + 2 * k + 1, base + 2 * k))
            if rng.random() < 0.16:
                b2 = len(H_)
                for z, r in ((-0.13, 0.004), (-0.11, 0.015), (0.03, 0.016), (0.05, 0.004)):
                    H_ += [(c_.x + C(q) * r, c_.y + S(q) * r, c_.z + z) for q in [2 * PI * i / 8 for i in range(8)]]
                G_ += [(b2 + j * 8 + i, b2 + j * 8 + (i + 1) % 8, b2 + (j + 1) * 8 + (i + 1) % 8, b2 + (j + 1) * 8 + i) for j in range(3) for i in range(8)]
    return E.solid("ml_reeds", V_, F_, m["ml_reed"], None, False), E.solid("ml_rheads", H_, G_, m["ml_rhead"], None)


def gable(par, m, x0, x1, y0, y1, z0, rise, over, key="ml_roof", along="y", seed=1):
    """A roof of clay tiles: rows of small slabs on two slopes. The ridge runs along `along`."""
    if along == "x":
        x0, x1, y0, y1 = y0, y1, x0, x1
    w, L = (x1 - x0) / 2 + over, y1 - y0 + 2 * over
    xm, sl = (x0 + x1) / 2, math.hypot(w, rise * w / (w - over))
    ang = math.atan2(rise, w - over)
    rng, items = random.Random(seed), []
    nr, nc = max(4, round(sl / 0.30)), max(4, round(L / 0.24))
    for s_ in (-1, 1):
        for j in range(nr):
            for i in range(nc):
                u = (j + 0.5) / nr
                p = V3((xm + s_ * w * u, y0 - over + L * (i + 0.5 + 0.25 * (j % 2)) / nc, z0 + rise - w * u * math.tan(ang) + 0.03 + 0.010 * (i % 2)))
                if p.y > y1 + over:
                    continue
                items.append((tr(p) @ rot(s_ * (ang + 0.05) + rng.uniform(-0.015, 0.015), 4, "Y") @ rot(rng.uniform(-0.03, 0.03), 4, "Z"), (sl / nr * 1.16, L / nc * 0.95, 0.028)))
    R = rot(PI / 2, 4, "Z") if along == "x" else Matrix.Identity(4)
    F = Matrix.Scale(-1, 4, (0, 1, 0)) if along == "x" else Matrix.Identity(4)
    if along == "x":                                            # (x, y) were swapped: put them back
        T_ = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        items = [(tr(T_ @ q.translation) @ rot(PI / 2, 4, "Z") @ q.to_3x3().to_4x4(), sz) for q, sz in items]
    BZ.boxes("ml_tiles", items, m[key], par)
    ridge = [V3((xm, y0 - over, z0 + rise + 0.05)), V3((xm, (y0 + y1) / 2, z0 + rise + 0.05)), V3((xm, y1 + over, z0 + rise + 0.05))]
    if along == "x":
        ridge = [V3((q.y, q.x, q.z)) for q in ridge]
    D.tube("ml_ridge", ridge, 0.075, m[key], par)
    for y in (y0, y1):                                          # the gable walls
        v = [(x0, y, z0 - 0.02), (x1, y, z0 - 0.02), (xm, y, z0 + rise)]
        if along == "x":
            v = [(b_, a, c_) for a, b_, c_ in v]
        E.solid("ml_gab", v, [(0, 1, 2)], m["ml_plank"], par, False)
    return items


class Mill:
    """Its outside: stone below, plaster above, a tiled roof, the wheel, the window over the water. set(on, turn, light)."""

    def __init__(self, m):
        r, self.m = H.empty("ml_mill"), m
        x0, x1, y0, y1, h = X0 - 0.34, X1 + 0.5, Y0 - 0.34, 6.0, 3.05
        # the pond side with its window (plane x = x0, facing -X); the front with its door (plane y = y0, facing -Y)
        o = E.wall("ml_ow", y0, y1, h, [(WIN[0], WIN[1], WIN[2], WIN[3]), (3.0, 3.7, 1.30, 2.05)], m["ml_plast"], r, 0.020, 7, 0.10, 0.16)
        o.matrix_local = tr((x0, 0, 0)) @ rot(-PI / 2, 4, "Z")
        o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))), o.data.flip_normals()
        E.wall("ml_of", x0, x1, h, [(DOOR[0], DOOR[1], 0.0, 2.05), (-1.55, -0.75, 1.0, 1.95)], m["ml_plast"], r, 0.020, 9, 0.10, 0.16).location = (0, y0, 0)
        bx("ml_obk", ((x0 + x1) / 2, y1 - 0.02, h / 2), (x1 - x0, 0.05, h), m["ml_plast"], r, 0.0), bx("ml_obk", (x1 - 0.02, (y0 + y1) / 2, h / 2), (0.05, y1 - y0, h), m["ml_plast"], r, 0.0)
        rng, items = random.Random(8), []                       # the stone foot stands in the water
        for side in (0, 1):
            for row in range(8 if side == 0 else 3):
                a, e = (y0, y1) if side == 0 else (x0, x1)
                z = 0.42 - 0.19 * row if side == 0 else 0.36 - 0.19 * row
                while a < e:
                    w = rng.uniform(0.26, 0.52)
                    if side == 1 and a + w > DOOR[0] - 0.02 and a < DOOR[1] + 0.02:
                        a = DOOR[1] + 0.03
                        continue
                    c_ = (x0 - 0.02, a + w / 2, z) if side == 0 else (a + w / 2, y0 - 0.02, z)
                    items.append((tr(c_) @ rot(rng.uniform(-0.03, 0.03), 4, "Z"), (0.16 + rng.uniform(0, 0.03), w - 0.016, 0.175) if side == 0 else (w - 0.016, 0.16 + rng.uniform(0, 0.03), 0.175)))
                    a += w
        BI.slabs("ml_foot", items, m["ml_stone"], r, 0.014, 6)
        for y, z0, z1, w in (((WIN[0] + WIN[1]) / 2, WIN[2], WIN[3], WIN[1] - WIN[0]), (3.35, 1.30, 2.05, 0.7)):
            bx("ml_osi", (x0 - 0.05, y, z0 - 0.03), (0.16, w + 0.18, 0.06), m["ml_white"], r, 0.006)
            for s_ in (-1, 1):
                bx("ml_osh", (x0 - 0.035, y + s_ * (w / 2 + 0.20 + w * 0.02), (z0 + z1) / 2), (0.035, w * 0.36, z1 - z0 + 0.02), m["ml_front"], r, 0.004)
        for y in (3.05, 3.35, 3.65):
            bx("ml_ofr", (x0 + 0.10, y, 1.675), (0.04, 0.045, 0.75), m["ml_white"], r, 0.003)
        self.panes = [bx("ml_olt", (x0 + 0.16, 3.35, 1.675), (0.01, 0.7, 0.75), m["ml_lit"], r, 0.0), bx("ml_olt", (-1.15, y0 + 0.16, 1.475), (0.8, 0.01, 0.95), m["ml_lit"], r, 0.0)]
        for x in (-1.53, -1.15, -0.77):
            bx("ml_ofr", (x, y0 + 0.10, 1.475), (0.045, 0.04, 0.95), m["ml_white"], r, 0.003)
        bx("ml_osi", (-1.15, y0 - 0.05, 0.97), (0.98, 0.16, 0.06), m["ml_white"], r, 0.006)
        self.dark = bx("ml_odk", (X0 + 0.60, (WIN[0] + WIN[1]) / 2, 1.5), (0.02, 1.7, 1.6), m["ml_lit"], r, 0.0)      # what one sees through the window over the water from far away
        # the door stands open, a step, two sunflowers
        self.hinge = H.empty("ml_ohg", r, (DOOR[0] + 0.02, y0 + 0.03, 0.02))
        for i in range(6):
            bx("ml_odr", (0.075 + 0.150 * i, 0, 1.0), (0.146, 0.04, 2.0), m["ml_front"], self.hinge, 0.004)
        bx("ml_ost", ((DOOR[0] + DOOR[1]) / 2, y0 - 0.26, 0.05), (1.20, 0.52, 0.10), m["ml_stone"], r, 0.016)
        # upper floor in boards, the roof
        for k, (a, b_) in enumerate(((x0, x1),)):
            n = 30
            for i in range(n):
                bx("ml_upb", (a + (b_ - a) * (i + 0.5) / n, y0 - 0.012, h + 0.42), ((b_ - a) / n - 0.008, 0.030, 0.90), m["ml_plank"], r, 0.002)
        n = 74
        for i in range(n):
            bx("ml_upb", (x0 - 0.012, y0 + (y1 - y0) * (i + 0.5) / n, h + 0.42), (0.030, (y1 - y0) / n - 0.008, 0.90), m["ml_plank"], r, 0.002)
        bx("ml_upc", ((x0 + x1) / 2 + 0.02, (y0 + y1) / 2 + 0.02, h + 0.42), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.88), m["ml_soot"], r, 0.0)
        gable(r, m, x0, x1, y0, y1, h + 0.86, 2.35, 0.42, seed=3)
        bx("ml_chi", (1.7, 1.5, h + 2.7), (0.62, 0.62, 2.3), m["ml_stone"], r, 0.02)
        # the wheel
        w_ = self.wheel = H.empty("ml_whl", r, WHEEL)
        R_, wd = 1.55, 0.62
        for s_ in (-1, 1):
            for q, th in ((R_, 0.10), (R_ - 0.42, 0.07)):
                D.loft("ml_wrg", [[(s_ * wd / 2 + dx, C(a) * rr, S(a) * rr) for a in [2 * PI * i / 72 for i in range(72)]] for dx, rr in ((-0.035, q), (0.035, q), (0.035, q - th), (-0.035, q - th), (-0.035, q))], m["ml_wheel"], w_, cap=False)
            for i in range(4):
                bx("ml_wsp", (s_ * wd / 2, 0, 0), (0.06, 2 * (R_ - 0.05), 0.10), m["ml_wheel"], w_, 0.006).rotation_euler = (PI * i / 4, 0, 0)
        for i in range(20):
            a = 2 * PI * i / 20
            o = bx("ml_wpd", (0, 0, 0), (wd - 0.05, 0.40, 0.030), m["ml_wheel"], w_, 0.004)
            o.matrix_local = tr((0, C(a) * (R_ - 0.20), S(a) * (R_ - 0.20))) @ rot(a + 0.35, 4, "X")
        D.tube("ml_axl", [V3((-0.55, 0, 0)), V3((0.0, 0, 0)), V3((0.60, 0, 0))], 0.10, m["ml_beam"], w_)
        self.root = r
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.set(False)

    def set(self, on=True, turn=0.0, door=0.0, inside=False):
        show(self.all, on)
        self.dark.hide_render = not (on and not inside)
        self.wheel.rotation_euler = (turn, 0, 0)
        self.hinge.rotation_euler = (0, 0, -1.9 * door)


class Pond:
    """Water, banks, reeds, lilies, trees; the path to his door; the lamps of the village on the other side. set(on)."""

    def __init__(self, m, rng):
        r, self.m = H.empty("ml_pond"), m
        n = 230
        v = lambda a: np.sign(a) * np.abs(a) ** 1.5    # noqa: E731
        u = np.linspace(-1, 1, n)
        xs, ys = -12 + 52 * v(u), 1 + 52 * v(u)
        X_, Y_ = np.meshgrid(xs, ys)
        Z_ = gz(X_.ravel(), Y_.ravel()).reshape(n, n)
        inside = (X_ > X0 - 0.30) & (X_ < X1 + 0.3) & (Y_ > Y0 - 0.2) & (Y_ < 5.8)
        Z_ = np.where(inside, -0.5, Z_)
        o = E.solid("ml_land", np.stack([X_, Y_, Z_], 2).reshape(-1, 3), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], m["ml_turf"], r)
        E.solid("ml_watr", [(-46, -34, PZ), (X0 - 0.30, -34, PZ), (X0 - 0.30, 40, PZ), (-46, 40, PZ)], [(0, 1, 2, 3)], m["ml_water"], r, False)
        t = D.tuft(rng, m["ml_blade"], 16, 0.16, 0.5)
        sp = []
        while len(sp) < 9500:
            x, y = rng.gauss(-9, 12), rng.gauss(-2, 13)
            d = float(far_(np.array([x]), np.array([y]))[0])
            if d < -0.35 or (X0 - 0.45 < x < X1 + 0.6 and Y0 - 0.5 < y < 6.2) or self.trod(x, y):
                continue
            sp.append((x, y, g1(x, y) - 0.02, rng.uniform(0.8, 2.3), rng.uniform(0, 6.28)))
        W.scatter("ml_tuft", t, sp).parent = r
        # the path from the water to his door: dust, though the grass is green by the pond
        P = [self.way(s_) for s_ in np.linspace(0, 1, 40)]
        Vv, F_ = [], []
        for i, (x, y) in enumerate(P):
            a, b_ = P[max(0, i - 1)], P[min(39, i + 1)]
            d = V3((b_[0] - a[0], b_[1] - a[1], 0)).normalized()
            for k in range(7):
                w = (k - 3) / 3 * (0.62 + 0.10 * noise.noise((i * 0.4, k * 3.0, 1)))
                q = (x - d.y * w, y + d.x * w)
                Vv.append((q[0], q[1], g1(*q) + 0.022 - 0.012 * abs(k - 3) / 3))
        o = E.solid("ml_path", Vv, [(i * 7 + k, i * 7 + k + 1, (i + 1) * 7 + k + 1, (i + 1) * 7 + k) for i in range(39) for k in range(6)], m["ml_dry"], r)
        # reeds and lilies
        spots = []
        for i in range(64):
            a = 2 * PI * i / 64
            x, y = PC[0] + PA * 0.985 * C(a), PC[1] + PB * 0.985 * S(a)
            if x > -4.6 and -3.2 < y < 7.2 or (abs(x + 5.5) < 1.6 and y < -4.0) or 3.5 < a < 4.05:
                continue
            spots.append((x, y, rng.randint(26, 64), 0.42))
        for o in reeds_(rng, m, spots):
            o.parent = r
        pads, k = [], 0
        while len(pads) < 150:
            x, y = rng.uniform(-24, -3.6), rng.uniform(-6, 12)
            if float(far_(np.array([x]), np.array([y]))[0]) < -1.0 and noise.noise((x * 0.35, y * 0.35, 3)) > 0.05:
                pads.append((x, y, PZ + 0.008, rng.uniform(0.10, 0.22), rng.uniform(0, 6.28)))
        pv = [(0, 0, 0)] + [(C(a) * (1 + 0.03 * S(5 * a)), S(a) * (1 + 0.03 * S(5 * a)), 0.02) for a in np.linspace(0.18, 2 * PI - 0.18, 26)]
        pm = bpy.data.meshes.new("ml_padm")
        pm.from_pydata(pv, [], [(0, i, i + 1) for i in range(1, 26)])
        pm.materials.append(m["ml_pad"])
        W.scatter("ml_pads", pm, pads).parent = r
        lv, lf = [], []
        for ring, (k_, tilt) in enumerate(((8, 0.45), (8, 0.85), (6, 1.2))):
            for i in range(k_):
                a, b_ = 2 * PI * (i + 0.5 * ring) / k_, len(lv)
                for q, w in ((0.0, 0.10), (0.5, 0.26), (1.0, 0.02)):
                    for s_ in (-1, 1):
                        x, y, z = q * C(tilt), s_ * w * 0.8, q * S(tilt)
                        lv.append((C(a) * x - S(a) * y, S(a) * x + C(a) * y, z))
                lf += [(b_, b_ + 1, b_ + 3, b_ + 2), (b_ + 2, b_ + 3, b_ + 5, b_ + 4)]
        lm = bpy.data.meshes.new("ml_lilm")
        lm.from_pydata(lv, [], lf)
        lm.materials.append(m["ml_lily"])
        W.scatter("ml_lil", lm, [(x + 0.1, y, PZ + 0.02, rng.uniform(0.09, 0.13), a) for x, y, z, q, a in pads[::9]]).parent = r
        # trees all round
        tm, sp = ME.tree(m), []
        while len(sp) < 120:
            x, y = rng.uniform(-58, 30), rng.uniform(-46, 48)
            d = float(far_(np.array([x]), np.array([y]))[0])
            if d > 8 and not (-24 < x < 8 and y < -4) and not (x > -4 and -9 < y < 11) and not any(math.hypot(x - q[0], y - q[1]) < 5.4 for q in self.HOMES):
                sp.append((x, y, g1(x, y) - 0.2, rng.uniform(1.4, 3.0), rng.uniform(0, 6.28)))
        W.scatter("ml_trees", tm, sp).parent = r
        # dried sunflowers by the door
        for x, y, h, s_ in ((1.62, -2.72, 1.75, 1), (2.05, -2.95, 1.45, 2), (-0.35, -2.70, 1.60, 3)):
            sunflower(m, r, (x, y, g1(x, y)), h, s_)
        # the village: roofs, windows
        self.lamps = []
        for i, (x, y, a) in enumerate(self.HOMES):
            self.lamps.append(cottage(m, r, (x, y, g1(x, y) - 0.05), a, i))
        self.root = r
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.set(False)

    HOMES = ((-36.5, 14.0, 1.7), (-38.0, 4.5, 1.55), (-35.5, -5.5, 1.25), (-29.5, 21.5, 2.3), (-42.5, 9.5, 1.6), (-41.0, -1.0, 1.4), (-31.0, -13.0, 0.9))

    @staticmethod
    def way(s):
        """From the pond (0) to his door (1)."""
        q = D.bez([V3((-4.05, -5.35, 0)), V3((-3.0, -5.1, 0)), V3((-1.0, -4.6, 0)), V3((0.45, -3.8, 0)), V3((0.56, -2.75, 0))], 40)
        f = float(s) * 40
        i = min(39, int(f))
        p = q[i].lerp(q[i + 1], f - i)
        return p.x, p.y

    def trod(self, x, y):
        if not (-5 < x < 2 and -6.5 < y < -2):
            return False
        return any(math.hypot(x - a, y - b_) < 0.72 for a, b_ in [self.way(s_) for s_ in np.linspace(0, 1, 24)])

    def set(self, on=True):
        show(self.all, on)


def sunflower(m, par, at, h, seed):
    """It hasn't rained in weeks."""
    q = H.empty("ml_sun", par, at)
    q.rotation_euler = (0, 0, seed * 1.3)
    top = V3((0.10, -0.16, h))
    D.tube("ml_sst", D.bez([V3((0, 0, 0)), V3((0.02, 0, h * 0.6)), V3((0.02, -0.02, h * 1.05)), top], 20), 0.013, m["ml_dried"], q)
    e = H.empty("ml_shd", q)
    e.matrix_local = tr(top) @ rot(-0.55, 4, "X")
    lathe("ml_sdk", [(0.0, -0.012), (0.075, -0.010), (0.085, 0.004), (0.070, 0.016), (0.0, 0.020)], m["ml_seed"], e, (0, 0, 0), 32)
    v, f = [], []
    for i in range(22):
        a, l, b_ = 2 * PI * i / 22, 0.085 + 0.02 * S(i * 2.3), len(v)
        for u, w in ((0.0, 0.010), (0.45, 0.020), (1.0, 0.001)):
            for s_ in (-1, 1):
                rr, z = 0.080 + l * u, 0.004 + 0.045 * u ** 2 * (1 + 0.6 * S(i * 1.7))
                v.append((C(a) * rr - S(a) * s_ * w, S(a) * rr + C(a) * s_ * w, z))
        f += [(b_, b_ + 1, b_ + 3, b_ + 2), (b_ + 2, b_ + 3, b_ + 5, b_ + 4)]
    E.solid("ml_spt", v, f, m["ml_petal"], e)
    for i, z in enumerate((0.35, 0.52, 0.70)):
        a = 2.4 * i + seed
        o = V.grid("ml_slf", 8, 6, lambda u, w, a=a, z=z: (C(a) * 0.30 * u - S(a) * 0.09 * np.sin(np.pi * u) * (2 * w - 1), S(a) * 0.30 * u + C(a) * 0.09 * np.sin(np.pi * u) * (2 * w - 1), h * z + 0.05 * u - 0.30 * u ** 2 + 0.03 * np.abs(2 * w - 1)), m["ml_dried"])
        o.parent = q


def cottage(m, par, at, turn, seed, near=False):
    """A small house. Its front faces -Y before it is turned. Returns the place of the lamp over its door (in the parent's axes)."""
    q = H.empty("ml_cot", par)
    q.matrix_local = tr(at) @ rot(turn, 4, "Z")
    wx, wy, h = 2.3, 1.9, 2.55
    E.wall("ml_cow", -wx, wx, h, [(-0.44, 0.44, 0.0, 2.0), (0.95, 1.85, 0.95, 1.85), (-1.85, -0.95, 0.95, 1.85)], m["ml_plast"], q, 0.012, seed + 11, 0.10, 0.10).location = (0, -wy, 0)
    for x in (-wx, wx):
        bx("ml_cos", (x, 0, h / 2), (0.06, 2 * wy, h), m["ml_plast"], q, 0.0)
    bx("ml_cob", (0, wy, h / 2), (2 * wx, 0.06, h), m["ml_plast"], q, 0.0)
    gable(q, m, -wx, wx, -wy, wy, h, 1.55, 0.30, along="x", seed=seed + 5)
    bx("ml_coc", (1.1, 0.5, h + 1.35), (0.40, 0.40, 1.2), m["ml_stone"], q, 0.01)
    bx("ml_cod", (0, -wy + 0.09, 1.0), (0.88, 0.04, 2.0), m["ml_front"], q, 0.004) if not near else None
    for s_ in (-1, 1):
        if not (near and s_ > 0):
            bx("ml_col", (s_ * 1.40, -wy + 0.12, 1.40), (0.90, 0.01, 0.90), m["ml_litw" if near else "ml_lit"], q, 0.0)
        for x in (-0.435, 0, 0.435):
            bx("ml_cof", (s_ * 1.40 + x, -wy + 0.06, 1.40), (0.035, 0.03, 0.90), m["ml_white"], q, 0.002)
        for z in (0.965, 1.40, 1.835):
            bx("ml_cof", (s_ * 1.40, -wy + 0.055, z), (0.90, 0.03, 0.035), m["ml_white"], q, 0.002)
        bx("ml_coi", (s_ * 1.40, -wy - 0.05, 0.92), (1.04, 0.14, 0.05), m["ml_white"], q, 0.004)
    bx("ml_cot_", (0, -wy - 0.25, 0.06), (1.2, 0.50, 0.12), m["ml_stone"], q, 0.012)
    return V3(at) + rot(turn, 3, "Z") @ V3((0.72, -wy - 0.12, 1.98))


class Home:
    """Mrs. Hale's house at the end of the road (x = HX): a lamp over the door, a table for two behind the curtain. set(on), door(k), boy(k)."""

    def __init__(self, m, rng):
        r, self.m = H.empty("ml_home"), m
        E.solid("ml_hgr", [(HX - 40, -45, 0), (HX + 40, -45, 0), (HX + 40, 40, 0), (HX - 40, 40, 0)], [(0, 1, 2, 3)], m["ml_turf"], r, False)
        rows = []
        for y in np.linspace(-44, 1.7, 80):
            x, w = HX + self.bend(y), 1.05 if y < -3 else 1.05 - 0.45 * (y + 3) / 4.7
            rows.append([(x + w * u + 0.05 * noise.noise((y * 0.5, u, 1)), y, 0.016 - 0.010 * abs(u)) for u in np.linspace(-1, 1, 7)])
        E.solid("ml_hrd", [q for a in rows for q in a], [(j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i) for j in range(79) for i in range(6)], m["ml_dry"], r)
        t, sp = D.tuft(rng, m["ml_blade"], 16, 0.15, 0.5), []
        while len(sp) < 7000:
            x, y = rng.gauss(0, 6), rng.uniform(-36, 4.5)
            if abs(x - self.bend(y)) > (1.02 if y < -3 else 0.72) and not (abs(x) < 2.45 and y > 1.6):
                sp.append((HX + x, y, -0.01, rng.uniform(0.7, 2.0), rng.uniform(0, 6.28)))
        W.scatter("ml_htu", t, sp).parent = r
        self.lamp = cottage(m, r, (HX, 3.9, 0), 0.0, 21, near=True)
        W.scatter("ml_htr", ME.tree(m), [(HX + x, y, -0.2, s_, a) for x, y, s_, a in ((-6.5, 1, 1.9, 0), (7, 3, 2.2, 1), (-9, -9, 2.0, 2), (8.5, -8, 2.3, 3), (-5.5, 9, 2.6, 4), (4, 10.5, 2.4, 5), (-10, -20, 2.2, 1), (9.5, -21, 2.0, 2), (0, 12, 2.8, 3), (-13, 5, 2.6, 3), (13, 9, 2.8, 1))]).parent = r
        # fence and gate posts
        for s_ in (-1, 1):
            for i in range(17):
                x = HX + s_ * (1.15 + 0.30 * i)
                bx("ml_pic", (x, -2.35, 0.44), (0.085, 0.022, 0.84), m["ml_white"], r, 0.004)
                lathe("ml_pit", [(0.0, 0.07), (0.043, 0.0)], m["ml_white"], r, (x, -2.35, 0.86), 4, False)
            for z in (0.26, 0.64):
                bx("ml_pir", (HX + s_ * 3.55, -2.33, z), (4.9, 0.026, 0.060), m["ml_white"], r, 0.003)
            bx("ml_gps", (HX + s_ * 0.98, -2.35, 0.55), (0.11, 0.11, 1.10), m["ml_white"], r, 0.008)
        # the lamp over the door
        L = self.lamp
        D.tube("ml_hla", [L + V3((0, 0.13, 0.18)), L + V3((0, 0.02, 0.24)), L + V3((0, 0, 0.13))], 0.010, m["ml_iron"], r)
        lathe("ml_hls", [(0.018, 0.13), (0.085, 0.075), (0.100, 0.060), (0.094, 0.062), (0.016, 0.110)], m["ml_iron"], r, tuple(L), 40, False)
        self.bulb = lathe("ml_hlb", [(0.0, 0.0), (0.030, 0.014), (0.036, 0.040), (0.022, 0.070), (0.012, 0.090)], m["ml_litw"], r, tuple(L), 24)
        self.bulb.visible_shadow = False
        # the hall behind the door; the door itself
        y = 3.9 - 1.9
        for c_, sz, k in (((HX - 0.60, y + 0.95, 1.1), (0.05, 1.75, 2.3), "ml_vest"), ((HX + 0.60, y + 0.95, 1.1), (0.05, 1.75, 2.3), "ml_vest"), ((HX, y + 1.80, 1.1), (1.3, 0.05, 2.3), "ml_vest"), ((HX, y + 0.95, 0.01), (1.3, 1.75, 0.05), "ml_beam"), ((HX, y + 0.95, 2.26), (1.3, 1.75, 0.05), "ml_white")):
            bx("ml_hal", c_, sz, m[k], r, 0.0)
        self.hinge = H.empty("ml_hdr", r, (HX - 0.425, y + 0.07, 0.03))
        bx("ml_hdo", (0.425, 0, 0.985), (0.85, 0.042, 1.96), m["ml_curt"], self.hinge, 0.006)
        for x, z, w, h in ((0.24, 1.42, 0.27, 0.72), (0.61, 1.42, 0.27, 0.72), (0.24, 0.50, 0.27, 0.66), (0.61, 0.50, 0.27, 0.66)):
            bx("ml_hdp", (x, -0.022, z), (w, 0.012, h), m["ml_curt"], self.hinge, 0.006)
        lathe("ml_hdk", [(0, 0.05), (0.022, 0.044), (0.026, 0.028), (0.010, 0.012), (0.012, 0.0)], m["ml_brass"], self.hinge, (0, 0, 0), 20).matrix_local = tr((0.78, -0.022, 0.98)) @ rot(PI / 2, 4, "X")
        # the window: a thin curtain with the shadows of whoever sits at the table
        self.shade, self.mix, self.sh_k = shades("ml_shades")
        o = E.solid("ml_hsh", [(HX + 0.95, y + 0.115, 0.95), (HX + 1.85, y + 0.115, 0.95), (HX + 1.85, y + 0.115, 1.85), (HX + 0.95, y + 0.115, 1.85)], [(0, 1, 2, 3)], self.shade, r, False)
        lay = o.data.uv_layers.new(name="UVMap")
        for lp, q in zip(o.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lay.data[lp.index].uv = q
        self.root = r
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.set(False)

    @staticmethod
    def bend(y):
        return 1.5 * S((y + 2) * 0.12) * min(1.0, max(0.0, (-2 - y) / 14))

    def set(self, on=True, door=0.0, light=1.0, boy=0.0):
        show(self.all, on)
        self.hinge.rotation_euler = (0, 0, 1.75 * door)
        self.mix.default_value, self.sh_k.default_value = boy, 1.15 * light
        self.m["ml_litwk"].inputs["Emission Strength"].default_value = 1.1 * light


def shades(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N_, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    uv, a, b_, mx, em, ou = N_("UVMap"), N_("TexImage"), N_("TexImage"), N_("MixRGB"), N_("Emission"), N_("OutputMaterial")
    for q, f in ((a, "ml_shade1.jpg"), (b_, "ml_shade2.jpg")):
        q.image = bpy.data.images.load(str(BS.HOR / f), check_existing=True)
        ln(uv.outputs[0], q.inputs[0])
    ln(a.outputs[0], mx.inputs[1]), ln(b_.outputs[0], mx.inputs[2]), ln(mx.outputs[0], em.inputs["Color"]), ln(em.outputs[0], ou.inputs[0])
    return m, mx.inputs[0], em.inputs["Strength"]


class Damp:
    """What he leaves behind: prints of wet shoes, drops in a line, a puddle under the left tail. set([(x, y, turn, foot, k)], [(x, y, r)], z)."""

    def __init__(self, m, name="ml_damp", n=40, d=60, z=0.0012):
        self.n, self.d, self.z = n, d, z
        k = 22
        a = np.linspace(0, 2 * PI, k, endpoint=False)
        w = np.where(np.sin(a) > 0, 0.048 - 0.006 * np.cos(2 * a), 0.036)
        self.s1 = np.stack([w * np.cos(a), 0.135 * np.sin(a) + 0.015, 0 * a], 1)[np.sin(a) > -0.35]
        self.k = len(self.s1)
        V_ = np.zeros((n * self.k + d * 16, 3))
        F_ = [tuple(range(i * self.k, (i + 1) * self.k)) for i in range(n)] + [tuple(range(n * self.k + 16 * i, n * self.k + 16 * i + 16)) for i in range(d)]
        self.o = E.solid(name, V_, F_, m["ml_wet"], None, False)
        self.o.visible_shadow = False
        self.set()

    def set(self, steps=None, drops=(), ground=None):
        self.o.hide_render = self.o.hide_viewport = steps is None
        if steps is None:
            return
        g = ground or (lambda x, y: 0.0)
        v = np.full((self.n * self.k + self.d * 16, 3), -300.0)
        for i, (x, y, a, f, k) in enumerate(steps[:self.n]):
            p = self.s1 * max(1e-3, k) * np.array((f, 1, 1))
            v[i * self.k:(i + 1) * self.k] = np.stack([x + p[:, 0] * C(a) - p[:, 1] * S(a), y + p[:, 0] * S(a) + p[:, 1] * C(a), 0 * p[:, 0] + g(x, y) + self.z + 0.00002 * i], 1)
        b_ = self.n * self.k
        for i, (x, y, r) in enumerate(drops[:self.d]):
            q = np.linspace(0, 2 * PI, 16, endpoint=False)
            rr = r * (1 + 0.16 * np.sin(3 * q + i) + 0.10 * np.sin(5 * q + 2 * i))
            v[b_ + 16 * i:b_ + 16 * i + 16] = np.stack([x + rr * np.cos(q), y + rr * np.sin(q), 0 * q + g(x, y) + self.z + 0.0004 + 0.00002 * i], 1)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel()), self.o.data.update()


# ---------------------------------------------------------------- small things
class Bow:
    """The green ribbon, tied round a cup's handle. set(matrix of the cup or None)."""

    def __init__(self, m):
        self.root = H.empty("ml_bow")
        k, c_ = m["ml_rg"], V3((0.0690, 0, 0.0430))
        B.torus("ml_bwk", 0.0062, 0.0034, 0.0, k, self.root, 1.0).matrix_local = tr(c_) @ rot(0.2, 4, "Y")
        for s_ in (-1, 1):
            loop_ = D.bez([V3((0.003, 0, 0)), V3((0.020, s_ * 0.022, 0.014)), V3((0.014, s_ * 0.044, 0.010)), V3((0.008, s_ * 0.030, -0.006)), V3((0.003, 0, 0))], 22)
            tail_ = D.bez([V3((0.003, 0, 0)), V3((0.014, s_ * 0.008, -0.008)), V3((0.012, s_ * 0.016, -0.026)), V3((0.016 - 0.006 * s_, s_ * 0.022, -0.036 - 0.004 * s_))], 14)
            for P in (loop_, tail_):
                v = [tuple(c_ + p + V3((0.0045 * q, 0, 0.0022 * q))) for p in P for q in (-1, 1)]
                o = E.solid("ml_bwl", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], k, self.root)
                o.modifiers.new("t", "SOLIDIFY").thickness = 0.0006
        self.all = [o for o in fam(self.root) if o.type in ("MESH", "CURVE")]
        self.set()

    def set(self, M=None):
        show(self.all, M is not None)
        self.root.matrix_world = FAR if M is None else M


def match(m):
    """A burnt-in match, 5 cm; the head at the origin, the stick along -Z."""
    e = H.empty("ml_mat")
    bx("ml_mts", (0, 0, -0.026), (0.0022, 0.0022, 0.050), m["ml_top"], e, 0.0)
    lathe("ml_mth", [(0.0, 0.0035), (0.0017, 0.002), (0.0020, -0.001), (0.0012, -0.004), (0.0, -0.004)], m["ml_soot"], e, (0, 0, 0), 12)
    return e


def duster(m):
    """A feather duster: the handle along -Z from the origin, the feathers above it."""
    e = H.empty("ml_dus")
    lathe("ml_duh", [(0.0, -0.200), (0.010, -0.196), (0.011, -0.100), (0.008, 0.0), (0.010, 0.030), (0.0, 0.034)], m["ml_top"], e, (0, 0, 0), 20)
    g = np.random.default_rng(6)
    V_, F_ = [], []
    for i in range(420):
        a, b_, z0 = g.uniform(0, 2 * PI), g.uniform(0.25, 1.35), g.uniform(0.012, 0.040)
        L_, w0, base = g.uniform(0.085, 0.140), g.uniform(0.004, 0.008), len(V_)
        for k in range(6):
            u = k / 5
            r_ = L_ * math.sin(b_) * u
            z = z0 + L_ * math.cos(b_) * u - 0.055 * u ** 2.4
            w = w0 * math.sin(PI * min(1, 0.12 + 0.88 * u)) + 0.0006
            for s_ in (-1, 1):
                V_.append((C(a) * r_ - S(a) * s_ * w, S(a) * r_ + C(a) * s_ * w, z))
            if k:
                F_.append((base + 2 * k - 2, base + 2 * k - 1, base + 2 * k + 1, base + 2 * k))
    E.solid("ml_duf", V_, F_, m["ml_rr"], e, True)
    return e


class Son:
    """A shelf in her hall: a photograph, a little lamp, and the towel that still hangs there (x = HX + 60)."""
    AT = V3((HX + 60, 0, 1.40))

    def __init__(self, m):
        r, a = H.empty("ml_son"), self.AT
        paper = VD.stripes("ml_wpap", [(0.420, 0.330, 0.190), (0.360, 0.275, 0.150)], 0.120, "X", 0.05)
        bx("ml_sow", (a.x, 0.05, 1.5), (3.0, 0.10, 3.0), paper, r, 0.0)
        bx("ml_soh", (a.x - 0.13, -0.085, a.z - 0.012), (0.62, 0.17, 0.024), m["ml_top"], r, 0.005)
        for x in (-0.38, 0.12):
            bx("ml_sob", (a.x + x, -0.055, a.z - 0.075), (0.026, 0.11, 0.10), m["ml_top"], r, 0.006)
        q = self.fr = H.empty("ml_sof", r)
        q.matrix_local = tr((a.x - 0.02, -0.070, a.z)) @ rot(-0.17, 4, "X")
        w, h = 0.230, 0.300
        for c_, s_ in (((0, 0, 0.011), (w + 0.044, 0.022, 0.022)), ((0, 0, h + 0.033), (w + 0.044, 0.022, 0.022)), ((-w / 2 - 0.011, 0, h / 2 + 0.022), (0.022, 0.0208, h + 0.0)), ((w / 2 + 0.011, 0, h / 2 + 0.022), (0.022, 0.0208, h + 0.0))):
            bx("ml_sofr", c_, s_, m["ml_brass"], q, 0.003)
        o = E.solid("ml_soph", [(-w / 2, -0.002, 0.022), (w / 2, -0.002, 0.022), (w / 2, -0.002, h + 0.022), (-w / 2, -0.002, h + 0.022)], [(0, 1, 2, 3)], VD.printed("ml_photom", "ml_photo.jpg")[0], q, False)
        lay = o.data.uv_layers.new(name="UVMap")
        for lp, t in zip(o.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            lay.data[lp.index].uv = t
        # the lamp
        L = V3((a.x - 0.30, -0.085, a.z))
        lathe("ml_sol", [(0.0, 0.0), (0.045, 0.0), (0.048, 0.008), (0.018, 0.022), (0.012, 0.060), (0.026, 0.090), (0.030, 0.115), (0.010, 0.150), (0.008, 0.185), (0.0, 0.185)], m["ml_white"], r, tuple(L), 40)
        lathe("ml_sos", [(0.085, 0.165), (0.052, 0.285), (0.050, 0.285), (0.083, 0.165)], m["ml_litw"], r, tuple(L), 48, False)
        self.lamp = L + V3((0.02, -0.03, 0.22))
        # the towel on its hook
        hx = a.x + 0.36
        D.tube("ml_sok", [V3((hx, 0.0, a.z + 0.30)), V3((hx, -0.05, a.z + 0.29)), V3((hx, -0.055, a.z + 0.33))], 0.006, m["ml_brass"], r)
        tw = VD.stripes("ml_towel", [(0.520, 0.075, 0.055), (0.560, 0.520, 0.440), (0.060, 0.190, 0.330), (0.560, 0.520, 0.440)], 0.170, "Z", 0.05)

        def cloth(u, v):
            k = 0.16 + 0.84 * np.clip((1 - v) / 0.30, 0, 1) ** 0.7
            x = hx + (u - 0.5) * 0.30 * k
            y = -0.040 - 0.018 * np.sin(u * 19) * (0.35 + 0.65 * (1 - v)) - 0.012 * (1 - v)
            return x, y, a.z + 0.302 - 0.62 * (1 - v) + 0.02 * np.abs(u - 0.5) * (1 - v)
        o = V.grid("ml_sot", 60, 40, cloth, tw)
        o.parent = r
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        self.all = [q for q in fam(r) if q.type in ("MESH", "CURVE")]
        self.set(False)

    def set(self, on=True):
        show(self.all, on)


def dryness(m, k):
    """0: the left tail is soaked; 1: it is like the other one."""
    a, b_ = m["ml_coatw"], m["ml_coat"]
    if "wet" not in a:
        ra, rb = (next(n for n in q.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements for q in (a, b_))
        a["wet"], a["dry"] = [float(x) for e in ra for x in e.color], [float(x) for e in rb for x in e.color]
    n = len(a["wet"]) // 4
    ra = next(q for q in a.node_tree.nodes if q.type == "VALTORGB").color_ramp.elements
    for i in range(n):
        ra[i].color = [x + (y - x) * k for x, y in zip(a["wet"][4 * i:4 * i + 4], a["dry"][4 * i:4 * i + 4])]
    p = a.node_tree.nodes["Principled BSDF"].inputs
    p["Roughness"].default_value, p["Specular IOR Level"].default_value = 0.20 + 0.60 * k, 0.80 - 0.65 * k

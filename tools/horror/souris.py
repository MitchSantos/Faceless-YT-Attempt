"""EP104: a boy's bedroom, a small door in the skirting board, and what is behind it. The mice are clerks.
x = 0 the bedroom (the bed along Y, its head at +Y, the small door in the wall at +X), x = 400 inside the wall (ten times life size: a tooth is as big as a loaf),
x = 800 the shed wall, x = 1200 breakfast. Metres. Ivory belongs to teeth. Nothing else is white."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BZL
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import marche as MC
import mezzo as MZ
import ruban as RU
import salar as SA
import savon as SV
import skogs as SK
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
FAR = tr((0, 0, -300))
WX, SX, KX = 400.0, 800.0, 1200.0                               # inside the wall, the shed, breakfast
RX0, RX1, RY0, RY1, RH = -1.40, 1.95, -2.30, 2.42, 2.55         # the bedroom
WIN = (-1.12, -0.28, 0.98, 2.02)                                # the window beside the head of the bed: x0, x1, z0, z1
HO = (0.36, 0.066, 0.158)                                       # the small door: its middle (y), half its width, its height
G2 = PI / 2


def nd(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


# ---------------------------------------------------------------- materials
def mats():
    m = TG.moremats(BC.mats())
    n, g, met = D.mat, Q.gloss, BI._metal
    for i, c in enumerate(((0.760, 0.690, 0.540), (0.700, 0.610, 0.440), (0.800, 0.745, 0.620))):
        t = m[f"ra_t{i}"] = g(n(f"ra_t{i}", c, 0.30, tuple(q * 0.90 for q in c), 9 if i else 120, 0.02), 0.26, 0.5)
        p = t.node_tree.nodes["Principled BSDF"]
        p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.35, 0.12
    m["ra_gum"] = g(n("ra_gum", (0.520, 0.150, 0.135), 0.35, (0.430, 0.110, 0.100), 90, 0.05), 0.30, 0.5)
    m["ra_mouth"] = n("ra_mouth", (0.050, 0.010, 0.010), 0.7)
    m["ra_fur"], m["ra_skin"] = GN.furmat("ra_fur", 0.35), g(n("ra_skin", (0.560, 0.260, 0.215), 0.45, (0.480, 0.205, 0.165), 60, 0.06), 0.42, 0.4)
    m["ra_eye"] = g(n("ra_eye", (0.006, 0.005, 0.006), 0.05), 0.04, 0.8)
    for i, c in enumerate(((0.440, 0.235, 0.020), (0.030, 0.130, 0.110), (0.330, 0.070, 0.026), (0.100, 0.030, 0.090))):
        m[f"ra_v{i}"] = n(f"ra_v{i}", c, 0.92, tuple(q * 0.74 for q in c), 60, 0.35)
    m["ra_brass"] = met(n("ra_brass", (0.560, 0.330, 0.085), 0.30, (0.430, 0.240, 0.060), 40, 0.06), 0.92)
    m["ra_gold"] = met(n("ra_gold", (0.800, 0.480, 0.095), 0.24, (0.680, 0.380, 0.065), 160, 0.05), 0.94)
    m["ra_iron"], m["ra_steel"] = met(n("ra_iron", (0.075, 0.070, 0.080), 0.45, (0.055, 0.050, 0.060), 60, 0.1), 0.8), met(n("ra_steel", (0.330, 0.345, 0.370), 0.28, (0.260, 0.275, 0.300), 50, 0.05), 0.9)
    m["ra_visor"] = bpy.data.materials.new("ra_visor")
    m["ra_visor"].use_nodes = True
    p = m["ra_visor"].node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Alpha"].default_value, p.inputs["Roughness"].default_value = (0.010, 0.230, 0.110, 1), 0.62, 0.12
    m["ra_leath"], m["ra_rope"] = n("ra_leath", (0.130, 0.055, 0.024), 0.55, (0.090, 0.036, 0.015), 30, 0.2), n("ra_rope", (0.340, 0.220, 0.105), 0.95, (0.250, 0.155, 0.070), 90, 0.3)
    m["ra_match"], m["ra_head"] = n("ra_match", (0.470, 0.290, 0.140), 0.8, (0.390, 0.230, 0.105), 14, 0.12), n("ra_head", (0.250, 0.090, 0.030), 0.9)
    m["ra_card"] = n("ra_card", (0.300, 0.190, 0.100), 0.92, (0.250, 0.155, 0.080), 7, 0.08)
    m["ra_glow"], q = V.emit("ra_glow", (1.0, 0.56, 0.18), 1.0)
    m["_glow"] = q.inputs["Emission Strength"]
    m["ra_wing"], q = V.emit("ra_wing", (1.0, 0.50, 0.15), 3.0)  # the windows of the palace
    m["_wing"] = q.inputs["Emission Strength"]
    # the room
    m["ra_wall"] = MZ.paperwall("ra_wall", (0.066, 0.017, 0.052), (0.330, 0.170, 0.060), (0.110, 0.040, 0.075))
    m["ra_trim"], m["ra_trimx"] = U_wood("ra_trim", (0.300, 0.150, 0.058), (0.210, 0.098, 0.036), "z"), U_wood("ra_trimx", (0.300, 0.150, 0.058), (0.210, 0.098, 0.036), "x")
    m["ra_trimy"] = U_wood("ra_trimy", (0.300, 0.150, 0.058), (0.210, 0.098, 0.036), "y")
    m["ra_floor"], m["ra_ceil"] = BC.boards("ra_floor", (0.190, 0.088, 0.038), (0.120, 0.052, 0.022)), n("ra_ceil", (0.270, 0.190, 0.200), 0.95, (0.235, 0.165, 0.175), 3, 0.1)
    m["ra_sheet"] = n("ra_sheet", (0.150, 0.270, 0.460), 0.9, (0.130, 0.240, 0.420), 40, 0.12)
    m["ra_quilt"] = BC.patch("ra_quilt", ((0.045, 0.070, 0.190), (0.460, 0.250, 0.040), (0.075, 0.170, 0.330), (0.270, 0.065, 0.040), (0.030, 0.048, 0.110)))
    m["ra_pyj"] = VD.stripes("ra_pyj", ((0.012, 0.250, 0.250), (0.012, 0.250, 0.250), (0.012, 0.250, 0.250), (0.420, 0.270, 0.070)), 0.105, "X", 0.4)
    m["ra_pyjd"], m["ra_btn"] = n("ra_pyjd", (0.420, 0.270, 0.070), 0.88, (0.350, 0.220, 0.056), 60, 0.2), n("ra_btn", (0.400, 0.230, 0.060), 0.4)
    m["ra_rug"], m["ra_curt"] = BC.rings("ra_rug", ((0.020, 0.150, 0.160), (0.420, 0.220, 0.035), (0.060, 0.030, 0.080), (0.260, 0.070, 0.035))), n("ra_curt", (0.400, 0.205, 0.030), 0.95, (0.330, 0.165, 0.024), 90, 0.25)
    m["ra_shade"], q = V.emit("ra_shade", (1.0, 0.62, 0.28), 0.0)
    m["_shade"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.420, 0.220, 0.060, 1)
    m["ra_sky"], q = V.emit("ra_sky", (0.10, 0.16, 0.34), 1.0)
    m["_sky"], m["_skyc"] = q.inputs["Emission Strength"], q.inputs["Emission Color"]
    for k in ("fairy", "bike", "note", "l1", "l2"):
        m["ra_p_" + k] = SV.picture("ra_p_" + k, f"tooth_{k}.jpg", "uv", 1.0, 0.85, False, 0.0)
    m["ra_paper"] = n("ra_paper", (0.480, 0.310, 0.150), 0.9, (0.430, 0.275, 0.130), 12, 0.05)
    # the things with teeth
    m["ra_comb"], m["ra_rake"] = g(n("ra_comb", (0.420, 0.085, 0.022), 0.25, (0.180, 0.030, 0.010), 9, 0.02), 0.20, 0.6), g(n("ra_rake", (0.020, 0.170, 0.090), 0.4, (0.016, 0.130, 0.070), 20, 0.05), 0.34, 0.5)
    m["ra_denim"], m["ra_flan"] = n("ra_denim", (0.330, 0.150, 0.030), 0.95, (0.260, 0.115, 0.022), 220, 0.25), n("ra_flan", (0.090, 0.034, 0.080), 0.95, (0.070, 0.026, 0.064), 60, 0.2)
    m["ra_shed"] = U_wood("ra_shed", (0.170, 0.105, 0.065), (0.110, 0.066, 0.040), "z")
    # inside the wall
    m["ra_lath"], m["ra_plas"] = U_wood("ra_lath", (0.120, 0.070, 0.044), (0.070, 0.040, 0.025), "x", 1.0), n("ra_plas", (0.200, 0.140, 0.120), 0.95, (0.130, 0.088, 0.076), 1.6, 0.6)
    m["ra_stud"] = U_wood("ra_stud", (0.150, 0.080, 0.045), (0.090, 0.046, 0.026), "z", 0.7)
    m["ra_core"], m["ra_dust"] = n("ra_core", (0.330, 0.160, 0.110), 0.95, (0.250, 0.115, 0.078), 5, 0.3), n("ra_dust", (0.230, 0.165, 0.130), 1.0, (0.150, 0.104, 0.080), 2.5, 0.6)
    # breakfast
    m["ra_kwall"], m["ra_ktile"] = n("ra_kwall", (0.430, 0.290, 0.100), 0.9, (0.390, 0.260, 0.090), 3, 0.08), Q.tiles("ra_ktile", (0.030, 0.150, 0.170), (0.380, 0.230, 0.070), 0.18, 0.3)
    m["ra_cloth"] = VD.stripes("ra_cloth", ((0.140, 0.260, 0.430), (0.140, 0.260, 0.430), (0.420, 0.300, 0.130)), 0.16, "X", 0.3)
    m["ra_plate"], m["ra_cake"] = g(n("ra_plate", (0.050, 0.130, 0.290), 0.25, (0.044, 0.115, 0.260), 30, 0.02), 0.18, 0.6), n("ra_cake", (0.500, 0.240, 0.055), 0.8, (0.330, 0.130, 0.026), 12, 0.25)
    m["ra_card1"], m["ra_card2"] = n("ra_card1", (0.050, 0.110, 0.075), 0.95, (0.038, 0.086, 0.058), 90, 0.4), n("ra_card2", (0.120, 0.085, 0.060), 0.9, (0.090, 0.064, 0.045), 60, 0.2)
    m["ra_shirt"] = n("ra_shirt", (0.330, 0.250, 0.160), 0.9, (0.300, 0.225, 0.145), 40, 0.1)
    return m


def U_wood(name, a, b, along, scale=9.0):
    import umi as U
    return U._wood(name, a, b, along, scale, 0.25)


# ---------------------------------------------------------------- many copies, each with its own place
class Swarm:
    """n copies of a small mesh as real instances. set(matrices): the rest is not there."""

    def __init__(self, name, me, n, par=None):
        self.n = n
        q = bpy.data.meshes.new(name)
        q.from_pydata([(0, 0, -900)] * (4 * n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
        self.me, p = q, bpy.data.objects.new(name, q)
        p.instance_type, p.use_instance_faces_scale, p.instance_faces_scale = "FACES", True, 1.0
        p.show_instancer_for_render = False
        p.parent = par
        o = bpy.data.objects.new(name + "_one", me)
        o.parent = p
        for w in (p, o):
            bpy.context.scene.collection.objects.link(w)
        self.o, self.one = p, o

    def set(self, Ms=()):
        P = np.zeros((self.n, 4, 3), np.float32)
        P[:, :, 2] = -900.0
        P[:, 1, 0] = P[:, 2, 0] = P[:, 2, 1] = P[:, 3, 1] = 1e-4
        if len(Ms):
            M = np.asarray([np.array(q) for q in Ms[:self.n]], np.float32)
            X, Y, T = M[:, :3, 0] * 0.5, M[:, :3, 1] * 0.5, M[:, :3, 3]
            # the copy's x runs from the third corner back to the second one, its z is the normal of the face
            P[:len(M)] = np.stack([T - X - Y, T + X - Y, T + X + Y, T - X + Y], 1)
        self.me.vertices.foreach_set("co", P.ravel())
        self.me.update()


def place(p, z, x=None, s=1.0):
    """A matrix at p whose Z looks along z (and X towards x as well as it can)."""
    z = V3(z).normalized()
    x = V3(x) if x is not None else (V3((1, 0, 0)) if abs(z.x) < 0.9 else V3((0, 1, 0)))
    x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    return tr(p) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(s, 4)


def thin(name, me, ratio):
    """The same mesh with fewer points."""
    o = bpy.data.objects.new("tmp", me)
    bpy.context.scene.collection.objects.link(o)
    q = o.modifiers.new("d", "DECIMATE")
    q.ratio = ratio
    bpy.context.view_layer.update()
    r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    r.name = name
    bpy.data.objects.remove(o)
    r.polygons.foreach_set("use_smooth", np.ones(len(r.polygons), bool))
    return r


def tooth(m, kind, mat=0, ratio=1.0):
    """kind i, c, m: front, corner, back; ten times life size, the crown up."""
    _, _, me = BI.load("tooth" + kind)
    if ratio < 1:
        me = thin("ra_tooth" + kind, me, ratio)
    me.materials.clear()
    me.materials.append(m[f"ra_t{mat}"])
    return me


# ---------------------------------------------------------------- my mouth
class Grin:
    """My teeth, one by one, in the frame of a child's head. set(jaw, wob(i, upper) -> (tilt sideways, tilt out)); None hides them all."""
    W = (0.0076, 0.0058, 0.0054, 0.0056)                        # how wide each one is, from the middle

    def __init__(self, m, head, name="gr"):
        self.up, self.lo = H.empty(name + "_u", head), H.empty(name + "_l", head)
        self.t = []
        ms = {k: tooth(m, k, 2, 0.35) for k in "icm"}
        for low in (0, 1):
            x = 0.0
            for i, w in enumerate(self.W):
                k = "i" if i < 2 else ("c" if i == 2 else "m")
                w = w * (0.80 if low and i < 2 else 0.90)
                x += w / 2
                for s in (-1, 1):
                    o = MC.put(f"{name}_t", ms[k], None, self.lo if low else self.up)
                    a = x / 0.0175
                    y = -0.0800 + 0.0120 * a ** 2.2 + 0.0050 * low
                    turn = s * math.atan(0.0120 * 2.2 / 0.0175 * a ** 1.2)
                    z = -0.0452 if low else -0.0388
                    k_ = w / {"i": 0.094, "c": 0.084, "m": 0.112}[k]
                    M = tr((s * x, y, z)) @ rot(turn, 4, "Z") @ (Matrix.Identity(4) if low else rot(PI, 4, "Y")) @ Matrix.Diagonal((k_, k_, k_ * 0.86, 1))
                    self.t.append((o, M, i, low, s))
                x += w / 2
            P = [(q, -0.0785 + 0.0120 * abs(q / 0.0175) ** 2.2 + 0.0050 * low, -0.0475 if low else -0.0365) for q in np.linspace(-0.0190, 0.0190, 15)]
            E.tubes(name + "_gum", [P], 0.0030, m["ra_gum"], self.lo if low else self.up, 10)
        self.all = [o for e in (self.up, self.lo) for o in fam(e) if o.type != "EMPTY"]

    def set(self, jaw=0.0, wob=None, on=True):
        show(self.all, on)
        a = 0.20 * jaw - 0.016
        self.lo.matrix_basis = tr((0, -0.004, -0.020)) @ rot(a, 4, "X") @ tr((0, 0.004, 0.020))
        for o, M, i, low, s in self.t:
            q, w = wob(i, low, s) if wob else (0.0, 0.0)
            o.matrix_basis = M @ tr((0, 0, -0.02)) @ rot(q, 4, "Y") @ rot(w, 4, "X") @ tr((0, 0, 0.02))


# ---------------------------------------------------------------- the mice
BACK, SIDE, PALE = np.array((0.150, 0.092, 0.060)), np.array((0.250, 0.150, 0.092)), np.array((0.520, 0.380, 0.260))


def fleece(name, P, N, T, m, par, ln=0.030, wd=0.0032, lie=(0.0, 0.35, -0.75), seed=1, lift=0.45):
    """Short fur on given points: bent ribbons, painted point by point."""
    r = np.random.default_rng(seed)
    n = len(P)
    L = np.array(lie) + 0.22 * r.normal(size=(n, 3))
    d0 = N * lift + (L - N * (L * N).sum(1)[:, None])
    d0 /= np.linalg.norm(d0, axis=1)[:, None]
    d1 = d0 - N * lift * 0.7
    l_ = ln * r.uniform(0.65, 1.2, n)[:, None]
    A_ = P - N * 0.002
    B_ = A_ + d0 * l_ * 0.5
    C_ = B_ + d1 * l_ * 0.55
    sd = np.cross(N, d0)
    sd /= np.maximum(1e-6, np.linalg.norm(sd, axis=1))[:, None]
    w = wd * r.uniform(0.7, 1.3, n)[:, None]
    X = np.stack([A_ - sd * w, A_ + sd * w, B_ - sd * w * 0.8, B_ + sd * w * 0.8, C_ - sd * w * 0.12, C_ + sd * w * 0.12], 1).reshape(-1, 3)
    i = 6 * np.arange(n)
    F_ = np.concatenate([np.stack([i, i + 1, i + 3, i + 2], 1), np.stack([i + 2, i + 3, i + 5, i + 4], 1)])
    k = r.uniform(0.80, 1.22, n)[:, None]
    col = np.repeat(np.clip(T * k, 0, 1)[:, None], 6, 1) * np.array((0.72, 0.72, 0.98, 0.98, 1.20, 1.20))[None, :, None]
    return MC.put(name, GN.tonemesh(name, X, F_, col.reshape(-1, 3), m), None, par)


def paint(me, T):
    a = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([T, np.ones((len(T), 1))], 1).astype(np.float32).ravel())


def points(me, n, seed):
    """Random points on a mesh: places, normals."""
    r = np.random.default_rng(seed)
    me.calc_loop_triangles()
    v, t = np.zeros(len(me.vertices) * 3), np.zeros(len(me.loop_triangles) * 3, int)
    me.vertices.foreach_get("co", v), me.loop_triangles.foreach_get("vertices", t)
    v, t = v.reshape(-1, 3), t.reshape(-1, 3)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    N = np.cross(b - a, c - a)
    ar = np.linalg.norm(N, axis=1)
    i = r.choice(len(t), n, p=ar / ar.sum())
    u, w = r.random(n), r.random(n)
    f = u + w > 1
    u[f], w[f] = 1 - u[f], 1 - w[f]
    N = N[i] / np.maximum(1e-12, ar[i])[:, None]
    return a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * w[:, None], N


def headtone(P):
    k = np.clip((-P[:, 2] - 0.020 - 0.35 * np.maximum(0, P[:, 1] + 0.05)) / 0.045, 0, 1)
    q = np.clip((P[:, 2] - 0.02) / 0.10, 0, 1)
    T = SIDE + (BACK - SIDE) * q[:, None]
    return T + (PALE - T) * (k * k * (3 - 2 * k))[:, None]


def bodytone(P):
    k = np.clip((0.115 - np.abs(P[:, 0])) / 0.05, 0, 1) * np.clip((-P[:, 1] - 0.02) / 0.06, 0, 1)
    q = np.clip((P[:, 1] + 0.05) / 0.16, 0, 1)
    T = SIDE + (BACK - SIDE) * q[:, None]
    return T + (PALE - T) * (k * k * (3 - 2 * k))[:, None]


TAB = ((0.075, 0.060, 0.070, 0.020), (0.110, 0.140, 0.135, 0.018), (0.190, 0.186, 0.172, 0.010), (0.290, 0.200, 0.182, 0.004), (0.400, 0.190, 0.168, 0.002), (0.510, 0.158, 0.138, 0.004), (0.600, 0.122, 0.106, 0.006), (0.680, 0.090, 0.082, 0.004), (0.740, 0.072, 0.070, -0.004))
PIV = V3((0, -0.010, 0.735))                                    # where the head turns
HEAD = V3((0, -0.028, 0.085))                                   # the middle of the skull, seen from there


def ring_(z, grow=0.0):
    w, d, y = (float(np.interp(z, [q[0] for q in TAB], [q[k] for q in TAB])) for k in (1, 2, 3))
    return w + grow, d + grow, y


class Mouse:
    """A mouse one metre tall that stands on its hind legs (put it into the world ten times smaller). Origin between its feet, it looks towards -Y.
    set(M, hands=((place, fingers, palm, 0 open | 1 closed) or None, own right first), feet=((x, y, z, pitch), ...), nod, yaw, tilt, jaw, lids, lean, sway)"""

    def __init__(self, m, name, vest=0, visor=False, lite=False):
        self.m, self.name = m, name
        n = name
        r = self.root = H.empty(n)
        b = self.b = H.empty(n + "_b", r)
        h = self.h = H.empty(n + "_h", b)
        q_ = 0.22 if lite else 1.0
        fur = m["ra_fur"]

        def grid(nm, z0, z1, nz, grow, a0=0.0, a1=2 * PI, na=56, wave=0.0):
            V_ = []
            for z in np.linspace(z0, z1, nz):
                w, d, y = ring_(z, grow)
                for a in np.linspace(a0, a1, na):
                    V_.append((C(a) * w, y + S(a) * d, z + wave * S(3 * a)))
            F_ = [(j * na + i, j * na + i + 1, (j + 1) * na + i + 1, (j + 1) * na + i) for j in range(nz - 1) for i in range(na - 1)]
            return np.array(V_), F_
        V_, F_ = grid(n + "_bd", 0.075, 0.740, 34 if not lite else 16, 0.0, na=57 if not lite else 25)
        me = GN.tonemesh(n + "_bd", V_, F_, bodytone(V_), fur)
        MC.put(n + "_bd", me, None, b)
        P, N = points(me, 9000 if not lite else 1300, 3)
        N = np.where(((P - np.array((0, 0, 0.35))) * N).sum(1)[:, None] < 0, -N, N)
        fleece(n + "_bf", P, N, bodytone(P), fur, b, 0.034 if not lite else 0.046, 0.0030 if not lite else 0.0075, (0, 0.10, -0.95), 4)
        # the head
        _, v, me = BI.load("maus")
        if lite:
            me = thin(n + "_hd", me, 0.10)
            v = np.array([q.co[:] for q in me.vertices])
        paint(me, headtone(v))
        me.materials.clear(), me.materials.append(fur)
        MC.put(n + "_hd", me, None, h)
        P, N = points(me, 12000 if not lite else 1500, 5)
        N = np.where(((P - np.array((0, -0.03, 0.0))) * N).sum(1)[:, None] < 0, -N, N)
        k = ~((np.abs(np.abs(P[:, 0]) - 0.104) < 0.036) & (np.abs(P[:, 2] - 0.048) < 0.036) & (P[:, 1] < -0.05)) & (P[:, 1] > -0.262)
        P, N = P[k], N[k]
        fleece(n + "_hf", P, N, headtone(P), fur, h, 0.026 if not lite else 0.036, 0.0026 if not lite else 0.0066, (0, 0.95, -0.15), 6, 0.32)
        self.jw = H.empty(n + "_j", h, (0, -0.010, -0.078))
        _, v, me = BI.load("mausjaw")
        if lite:
            me = thin(n + "_jd", me, 0.10)
            v = np.array([q.co[:] for q in me.vertices])
        paint(me, np.tile(PALE, (len(v), 1)))
        me.materials.clear(), me.materials.append(fur)
        MC.put(n + "_jd", me, None, self.jw).location = (0, 0.010, 0.078)
        o = SA.BY_ball(n + "_mo", 1.0, m["ra_mouth"], h, 20, 12)
        o.location, o.scale = (0, -0.130, -0.076), (0.040, 0.088, 0.016)
        for s in (-1, 1):
            bx(n + "_in", (s * 0.0125, -0.234, -0.100), (0.022, 0.010, 0.040), m["ra_t2"], h, 0.004)
        SA.BY_ball(n + "_no", 0.021, m["ra_skin"], h, 20, 14).location = (0, -0.268, -0.018)
        self.lid = []
        for s in (-1, 1):
            e = H.empty(n + "_e", h, (s * 0.101, -0.106, 0.047))
            SA.BY_ball(n + "_ey", 0.0375, m["ra_eye"], e, 32 if not lite else 16, 22 if not lite else 10)
            for p, w in (((-0.012, -0.0345, 0.016), 0.0072), ((0.012, -0.0365, -0.010), 0.0034)):
                SA.BY_ball(n + "_sp", w, m["gn_spark"], e, 10, 8).location = p
            q = H.empty(n + "_lid", e)
            V_ = np.array([(0.0395 * C(a) * C(u), -0.0395 * S(u) * 1.0, 0.0395 * S(a) * C(u)) for u in np.linspace(0, G2 * 0.999, 9) for a in np.linspace(0, PI, 17)])
            F_ = [(j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i) for j in range(8) for i in range(16)]
            MC.put(n + "_ld", GN.tonemesh(n + "_ld", V_, F_, np.tile(SIDE, (len(V_), 1)), fur), None, q)
            self.lid.append(q)
            # an ear: a thin bowl, pink inside
            q = H.empty(n + "_ear", h, (s * 0.112, 0.030, 0.128))
            q.rotation_euler = (0.10, s * 0.46, s * -0.35)
            for g_, key, dy in ((1.0, "ra_fur", 0.010), (0.90, "ra_skin", 0.0)):
                V_ = np.array([(0.098 * g_ * u * C(a), dy + 0.030 * (1 - u * u), 0.082 + 0.108 * g_ * u * S(a)) for u in np.linspace(0.001, 1, 9) for a in np.linspace(0, 2 * PI, 32, endpoint=False)])
                F_ = [(j * 32 + i, j * 32 + (i + 1) % 32, (j + 1) * 32 + (i + 1) % 32, (j + 1) * 32 + i) for j in range(8) for i in range(32)]
                o = MC.put(n + "_er", GN.tonemesh(n + "_er", V_, F_, np.tile(SIDE * 0.9, (len(V_), 1)), m[key]), None, q)
                o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        rg = np.random.default_rng(8)
        W_ = []
        for s in (-1, 1):
            for i in range(7 if not lite else 4):
                u = (i / (6 if not lite else 3) - 0.5) * 2
                W_.append([(s * 0.040, -0.218, -0.050 + 0.010 * u), (s * 0.150, -0.235 + 0.02 * rg.normal(), -0.045 + 0.050 * u), (s * 0.250, -0.190 + 0.03 * rg.normal(), -0.070 + 0.110 * u)])
        E.tubes(n + "_wh", np.array(W_), 0.0014 if not lite else 0.0026, m["ra_paper"], h, 4)
        if visor:                                               # a clerk's green eyeshade
            rows = [[(C(a) * w, y + S(a) * d, z) for a in np.linspace(PI * 1.06, PI * 1.94, 30)] for w, d, y, z in ((0.150, 0.150, 0.020, 0.114), (0.205, 0.262, 0.020, 0.088))]
            o = D.loft(n + "_vi", rows, m["ra_visor"], h, cap=False, closed=False)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
            o.visible_shadow = False
            rows = [[(C(a) * w, 0.022 + S(a) * w * 1.04, z + 0.020 * S(a) * -1) for a in np.linspace(0, 2 * PI, 48, endpoint=False)] for w, z in ((0.156, 0.092), (0.158, 0.118), (0.150, 0.120), (0.150, 0.092))]
            D.loft(n + "_vb", rows, m["ra_leath"], h, cap=False)
        # a waistcoat, open over the belly at the bottom, three buttons
        if vest is not None:
            V_, F_ = grid(n + "_ve", 0.225, 0.668, 26, 0.016, -G2 + 0.13, 1.5 * PI - 0.13, 60)
            for i in range(26):                                 # the fronts are cut away below and form a V above
                u = i / 25
                g_ = 0.10 + 0.42 * max(0, 0.30 - u) + 0.62 * max(0, u - 0.62)
                w, d, y = ring_(V_[i * 60][2], 0.016)
                for j, a in enumerate(np.linspace(-G2 + g_, 1.5 * PI - g_, 60)):
                    V_[i * 60 + j] = (C(a) * w, y + S(a) * d, V_[i * 60 + j][2] - 0.030 * max(0, 0.2 - u) * 5 * (0.5 - 0.5 * C(2 * a)))
            o = MC.put(n + "_ve", GN.tonemesh(n + "_ve", V_, F_, np.tile(SIDE, (len(V_), 1)), m[f"ra_v{vest}"]), None, b)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.014
            for z in (0.345, 0.430, 0.515):
                w, d, y = ring_(z, 0.030)
                o = SA.BY_ball(n + "_bt", 0.015, m["ra_brass"], b, 16, 12)
                o.location, o.scale = (0.030, y - d, z), (1, 0.5, 1)
        # arms, legs, hands, feet
        self.arm, self.leg, self.paw, self.foot = [], [], [], []
        meshes = {}
        for k in ("mpaw0", "mpaw1", "mfoot"):
            _, _, me = BI.load(k)
            me = thin(n + k, me, 0.35 if not lite else 0.05)
            me.materials.clear(), me.materials.append(m["ra_skin"])
            mi = me.copy()
            mi.transform(Matrix.Diagonal((-1, 1, 1, 1))), mi.flip_normals()
            meshes[k] = (me, mi)
        self.pm = meshes

        def limb(nm, r0, r1, ln, par, seed):
            V_ = np.array([(C(a) * (r0 + (r1 - r0) * u), S(a) * (r0 + (r1 - r0) * u), -ln * u) for u in np.linspace(0, 1, 9) for a in np.linspace(0, 2 * PI, 19)])
            F_ = [(j * 19 + i, j * 19 + i + 1, (j + 1) * 19 + i + 1, (j + 1) * 19 + i) for j in range(8) for i in range(18)]
            e = H.empty(nm, par)
            me = GN.tonemesh(nm, V_, F_, np.tile(SIDE, (len(V_), 1)), fur)
            MC.put(nm + "_s", me, None, e)
            for z, q in ((0, r0), (-ln, r1)):
                o = SA.BY_ball(nm + "_k", q, fur, e, 14, 10)
                paint(o.data, np.tile(SIDE, (len(o.data.vertices), 1)))
                o.location.z = z
            P, N = points(me, 900 if not lite else 110, seed)
            N = np.where((P * N * np.array((1, 1, 0))).sum(1)[:, None] < 0, -N, N)
            fleece(nm + "_f", P, N, np.tile(SIDE, (len(P), 1)), fur, e, 0.020 if not lite else 0.030, 0.0026 if not lite else 0.006, (0, 0, -1), seed + 1, 0.35)
            return e
        for i, s in enumerate((-1, 1)):
            self.arm.append((limb(f"{n}_a{i}", 0.042, 0.034, 0.165, b, 11), limb(f"{n}_w{i}", 0.034, 0.023, 0.165, b, 13)))
            self.leg.append((limb(f"{n}_l{i}", 0.082, 0.046, 0.090, r, 15), limb(f"{n}_c{i}", 0.044, 0.026, 0.080, r, 17)))
            self.paw.append(MC.put(f"{n}_p{i}", meshes["mpaw0"][1 if i else 0], None, b))
            self.foot.append(MC.put(f"{n}_f{i}", meshes["mfoot"][i], None, r))
        self.tail = H.empty(n + "_tl", b, (0, 0.165, 0.150))
        P = [V3((0, 0, 0)), V3((0, 0.10, -0.075)), V3((0.02, 0.26, -0.115)), V3((0.10, 0.42, -0.105)), V3((0.05, 0.58, -0.02)), V3((-0.02, 0.62, 0.10)), V3((0.02, 0.58, 0.20))]
        c = D.bez(P, 60)
        rows = []
        for j, q in enumerate(c):
            d = (c[min(j + 1, 60)] - c[max(0, j - 1)]).normalized()
            a_ = d.cross(V3((0, 0, 1))).normalized()
            b_ = a_.cross(d)
            w = 0.022 * (1 - j / 60) ** 0.8 + 0.0045
            rows.append([tuple(q + (a_ * C(a) + b_ * S(a)) * w * (1 + 0.05 * (j % 2))) for a in np.linspace(0, 2 * PI, 12, endpoint=False)])
        D.loft(n + "_ta", rows, m["ra_skin"], self.tail)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.headobs = [o for o in fam(h) if o.type != "EMPTY"]
        self.on = True
        self.set()

    @staticmethod
    def _bone(e, a, b):
        e.matrix_basis = tr(a) @ (V3(b) - V3(a)).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def set(self, M=None, hands=(None, None), feet=((-0.088, 0.0, 0.0, 0.0), (0.088, 0.0, 0.0, 0.0)), nod=0.0, yaw=0.0, tilt=0.0, jaw=0.0, lids=1.0, lean=0.0, sway=0.0, drop=0.0, twist=0.0, pole=(1.0, 0.65, -0.45)):
        if (M is not None) != self.on:
            self.on = M is not None
            show(self.obs, self.on)
        self.root.matrix_basis = FAR if M is None else M
        if M is None:
            return
        self.b.matrix_basis = tr((0, 0, 0.17 - drop)) @ rot(twist, 4, "Z") @ rot(lean, 4, "X") @ tr((0, 0, -0.17))
        self.h.matrix_basis = tr(PIV) @ rot(yaw, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y") @ tr(HEAD)
        self.jw.rotation_euler.x = 0.42 * jaw
        for q in self.lid:
            q.rotation_euler.x = -0.55 + 1.9 * (1 - lids)
        self.tail.rotation_euler = (0.0, 0.0, sway)
        for i, s in enumerate((-1, 1)):
            q = hands[i] or ((s * 0.215, -0.045, 0.355), (s * 0.05, -0.18, -0.98), (-s * 1.0, 0.0, 0.0), 0)
            p, F_, n_, k = q
            a = V3((s * 0.118, -0.018, 0.598))
            el, w = GN.Drop._bend(a, V3(p), 0.165, 0.165, V3((s * pole[0], pole[1], pole[2])))
            self._bone(self.arm[i][0], a, el), self._bone(self.arm[i][1], el, w)
            self.paw[i].data = self.pm["mpaw%d" % k][i]
            self.paw[i].matrix_basis = B.grip(w, V3(F_), V3(n_))
            x, y, z, pt = feet[i]
            hp, an = V3((s * 0.092, 0.012, 0.172 - drop)), V3((x, y, z)) + V3((0, 0.045 * S(pt), 0.048))
            kn, w = GN.Drop._bend(hp, an, 0.090, 0.082, V3((s * 0.35, -1.0, 0.1)))
            self._bone(self.leg[i][0], hp, kn), self._bone(self.leg[i][1], kn, w)
            self.foot[i].matrix_basis = tr((x, y, z)) @ rot(pt, 4, "X")

    def at(self, p):
        """A point of the body's own frame in the world."""
        return self.root.matrix_basis @ self.b.matrix_basis @ V3(p)


def steps(ph, long=0.115, lift=0.045):
    """Both feet of a walking mouse; ph counts steps. One step is 2 x long."""
    F_ = []
    for i, s in enumerate((-1, 1)):
        u = (ph / 2 + 0.5 * i) % 1.0
        y, z, pt = (-long + 2 * long * (u / 0.55), 0.0, 0.0) if u < 0.55 else (long - 2 * long * ((u - 0.55) / 0.45), lift * S(PI * (u - 0.55) / 0.45), 0.55 * S(PI * (u - 0.55) / 0.45))
        F_.append((s * 0.080, y, z, pt))
    return F_


# ---------------------------------------------------------------- what they carry
class Lantern:
    """Hangs from its ring, the ring at the origin. For a mouse of one metre."""

    def __init__(self, m, name="la"):
        e = self.root = H.empty(name)
        self.m = m
        SA.BY_ring(name + "_r", 0.026, 0.0045, m["ra_brass"], e, 24, 8).location.z = -0.020
        lathe(name + "_t", [(0.0001, -0.046), (0.020, -0.050), (0.030, -0.066), (0.062, -0.086), (0.066, -0.094), (0.0001, -0.094)], m["ra_brass"], e, (0, 0, 0), 24)
        lathe(name + "_f", [(0.0001, -0.236), (0.060, -0.236), (0.066, -0.228), (0.060, -0.212), (0.0001, -0.212)], m["ra_brass"], e, (0, 0, 0), 24)
        self.gl = lathe(name + "_g", [(0.040, -0.212), (0.050, -0.180), (0.050, -0.128), (0.040, -0.094)], m["ra_glow"], e, (0, 0, 0), 20, False)
        self.gl.visible_shadow = False
        E.tubes(name + "_b", [[(0.056 * C(a), 0.056 * S(a), -0.094), (0.056 * C(a), 0.056 * S(a), -0.214)] for a in (0.4, 0.4 + G2, 0.4 + PI, 0.4 + 3 * G2)], 0.0040, m["ra_brass"], e, 6)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, p=None, swing=0.0):
        """p: a whole matrix or a place in the world and a size."""
        show(self.obs, p is not None)
        self.root.matrix_basis = FAR if p is None else (p @ rot(swing, 4, "Y"))


def ladder(m, name, ln=1.5, n=7):
    """Two matches and a few splinters. Along +Z from the origin, the rungs along X."""
    e = H.empty(name)
    for s in (-1, 1):
        bx(name + "_r", (s * 0.105, 0, ln / 2), (0.030, 0.030, ln), m["ra_match"], e, 0.004)
        SA.BY_ball(name + "_h", 0.026, m["ra_head"], e, 14, 10).location = (s * 0.105, 0, ln + 0.008)
    for i in range(n):
        bx(name + "_s", (0, -0.004, ln * (i + 0.6) / n), (0.262, 0.016, 0.022), m["ra_match"], e, 0.003)
    return e


KINDS = ("lamp", "rope", "ladder", "pull", "clip", "idle")


class Crowd:
    """Baked clerks. set([(kind, phase 0..3, matrix, yaw, nod)...]); lights: where the lanterns hang. The heads turn on their own."""

    def __init__(self, m, n=26):
        self.m, self.n = m, n
        self.mesh, self.hp, self.lp = {}, {}, {}
        hd = {}
        for j, kind in enumerate(KINDS):
            q = Mouse(m, f"cr{j}", j % 4, kind in ("clip", "rope"), True)
            la = Lantern(m, f"crl{j}") if kind == "lamp" else None
            ex = []
            if kind == "ladder":
                ex.append(ladder(m, "crla", 1.9, 9))
                q2 = Mouse(m, "crb", 1, False, True)
            if kind == "rope":
                e = H.empty("crr")
                for i in range(5):
                    o = SA.BY_ring("crr_", 0.150, 0.013, m["ra_rope"], e, 40, 8)
                    o.matrix_basis = tr((0.008 * i - 0.016, 0.010 * (i % 2), 0.0)) @ rot(0.03 * i, 4, "Z")
                ex.append(e)
            if kind == "clip":
                e = H.empty("crc")
                bx("crc_b", (0, 0, 0), (0.150, 0.012, 0.200), m["ra_card"], e, 0.004), bx("crc_p", (0, -0.009, -0.008), (0.130, 0.006, 0.170), m["ra_paper"], e, 0.0), bx("crc_c", (0, -0.012, 0.090), (0.060, 0.010, 0.024), m["ra_brass"], e, 0.003)
                ex.append(e)
            for ph in range(4):
                F_ = steps(ph / 2) if kind != "idle" else ((-0.088, 0, 0, 0), (0.088, 0, 0, 0))
                w = 0.09 * S(PI * ph / 2)
                hang = lambda s, d=0.0: ((s * 0.205, -0.045 + d, 0.360), (s * 0.05, -0.25 - 2 * d, -0.95), (-s, 0, 0), 0)    # noqa: E731
                kw = dict(feet=F_, drop=0.006 * (ph % 2), sway=0.25 * S(PI * ph / 2))
                if kind == "lamp":
                    p = V3((-0.185, -0.235, 0.690))
                    q.set(Matrix.Identity(4), hands=((p, (0.10, -0.80, 0.60), (0.9, 0.2, 0.3), 1), hang(1, w)), **kw)
                    self.lp[ph] = q.at(p + V3((0.010, -0.045, 0.020)))
                    la.set(tr(self.lp[ph]), 0.10 * S(PI * ph / 2))
                elif kind == "rope":
                    q.set(Matrix.Identity(4), hands=(((-0.105, -0.165, 0.500), (0.80, -0.10, 0.50), (0.1, 1, 0), 1), hang(1, w)), **kw)
                    ex[0].matrix_basis = q.root.matrix_basis @ q.b.matrix_basis @ tr((-0.010, -0.005, 0.470)) @ rot(0.62, 4, "Y") @ rot(G2, 4, "Z") @ Matrix.Diagonal((1, 1.55, 1.75, 1))
                elif kind == "ladder":
                    up = lambda s: ((s * 0.120, -0.045, 0.800), (0, -0.25, 0.97), (0, 0.4, 0.9), 0)    # noqa: E731
                    q.set(Matrix.Identity(4), hands=(((-0.170, -0.120, 0.640), (0.35, -0.35, 0.87), (0.9, 0.1, -0.3), 1), hang(1, w)), **kw)
                    q2.set(tr((0, 1.20, 0)), hands=(((-0.170, -0.120, 0.640), (0.35, -0.35, 0.87), (0.9, 0.1, -0.3), 1), hang(1, -w)), feet=steps(ph / 2 + 1.0), drop=0.006 * ((ph + 1) % 2), sway=-0.2)
                    ex[0].matrix_basis = tr((-0.215, 1.62, 0.655)) @ rot(G2, 4, "X") @ rot(1.25, 4, "Z")
                    del up
                elif kind == "pull":
                    q.set(Matrix.Identity(4), hands=(((-0.060, -0.200, 0.560), (0.75, -0.30, 0.45), (0.1, 1, 0.2), 1), ((0.070, -0.190, 0.500), (-0.75, -0.30, 0.45), (-0.1, 1, 0.2), 1)), lean=0.40, **dict(kw, feet=steps(ph / 2, 0.14)))
                elif kind == "clip":
                    q.set(Matrix.Identity(4), hands=(((-0.080, -0.275, 0.520), (0.30, -0.70, 0.62), (0.5, 0.3, -0.7), 1), ((0.125, -0.225, 0.470), (-0.20, -0.60, 0.70), (-0.9, 0.1, 0.0), 1)), **kw)
                    ex[0].matrix_basis = q.root.matrix_basis @ q.b.matrix_basis @ tr((0.035, -0.275, 0.560)) @ rot(-0.60, 4, "X")
                else:
                    q.set(Matrix.Identity(4), hands=(hang(-1, w * 0.3), hang(1, -w * 0.3)), **kw)
                bpy.context.view_layer.update()
                hs = set(o.name for o in q.headobs)
                obs = [o for o in q.obs if o.name not in hs] + [o for e in ex for o in fam(e)] + (la.obs if la else [])
                if kind == "ladder":
                    obs += q2.obs
                self.mesh[kind, ph] = MC.bake(f"ra_cr_{kind}{ph}", obs)
                self.hp[kind, ph] = (q.root.matrix_basis @ q.b.matrix_basis @ tr(PIV)).copy()
                if ph == 0:
                    was = q.h.matrix_world.copy()
                    me = MC.bake(f"ra_crh_{kind}", q.headobs)
                    me.transform((was @ tr(-HEAD)).inverted())
                    hd[kind] = me
            for e in [q.root] + ex + ([la.root] if la else []) + ([q2.root] if kind == "ladder" else []):
                for nm in [o.name for o in fam(e)]:
                    if nm in bpy.data.objects:
                        bpy.data.objects.remove(bpy.data.objects[nm])
        self.hd = hd
        self.b = [MC.put("ra_crowd", self.mesh["idle", 0], FAR) for _ in range(n)]
        self.h = [MC.put("ra_crowdh", hd["idle"], FAR) for _ in range(n)]
        for q in self.mesh.values():
            q.materials  # noqa: B018  (all of them share the lantern's glow)
        self.set()

    def set(self, L=()):
        self.lamps = []
        for i in range(self.n):
            on = i < len(L)
            show([self.b[i], self.h[i]], on)
            if not on:
                self.b[i].matrix_basis = self.h[i].matrix_basis = FAR
                continue
            kind, ph, M, yaw, nod = L[i]
            ph = int(ph) % 4
            self.b[i].data, self.h[i].data = self.mesh[kind, ph], self.hd[kind]
            self.b[i].matrix_basis = M
            self.h[i].matrix_basis = M @ self.hp[kind, ph] @ rot(yaw, 4, "Z") @ rot(nod, 4, "X")
            if kind == "lamp":
                self.lamps.append(M @ (self.lp[ph] + V3((0, 0, -0.15))))


class Cart:
    """The lid of a shoe box on four cotton reels. Life size; rolls towards -Y. set(M, metres, load 0..1)"""

    big = 1 / 0.62                                              # the cart is used at 0.62, the dentures stay as large as they are

    def __init__(self, m):
        e = self.root = H.empty("ra_cart")
        w, l_, h = 0.105, 0.17, 0.034
        bx("ca_f", (0, 0, 0.044), (2 * w, 2 * l_, 0.003), m["ra_card"], e, 0.0)
        for c, s_ in (((-w, 0, 0.044 + h / 2), (0.003, 2 * l_ + 0.003, h)), ((w, 0, 0.044 + h / 2), (0.003, 2 * l_ + 0.003, h)), ((0, -l_, 0.044 + h / 2), (2 * w, 0.003, h)), ((0, l_, 0.044 + h / 2), (2 * w, 0.003, h))):
            bx("ca_s", c, s_, m["ra_card"], e, 0.0)
        self.wh = []
        for y in (-0.115, 0.115):
            for s in (-1, 1):
                q = H.empty("ca_w", e, (s * 0.090, y, 0.021))
                o = lathe("ca_r", [(0.0001, -0.021), (0.021, -0.021), (0.021, -0.016), (0.010, -0.012), (0.010, 0.012), (0.021, 0.016), (0.021, 0.021), (0.0001, 0.021)], m["ra_match"], q, (0, 0, 0), 28)
                o.rotation_euler.y = G2
                o = lathe("ca_t", [(0.0101, -0.0125), (0.0175, -0.011), (0.0180, 0.011), (0.0101, 0.0125)], m[("ra_v0", "ra_v2", "ra_v1", "ra_v3")[len(self.wh)]], q, (0, 0, 0), 24)
                o.rotation_euler.y = G2
                self.wh.append(q)
        # the load: little sticks, triangles, brass, green
        r = random.Random(3)
        self.piles = []
        for j, (key, sz) in enumerate((("ra_comb", (0.0022, 0.0020, 0.030)), ("ra_steel", (0.011, 0.0012, 0.011)), ("ra_brass", (0.0060, 0.0030, 0.0040)), ("ra_rake", (0.0040, 0.0040, 0.075)))):
            me = bpy.data.meshes.new("ca_one")
            x, y, z = (q / 2 for q in sz)
            if j == 1:
                me.from_pydata([(-x, -y, -z), (x, -y, -z), (0, -y, z), (-x, y, -z), (x, y, -z), (0, y, z)], [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
            else:
                me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
            me.materials.append(m[key])
            n = (110, 90, 170, 26)[j]
            sw = Swarm(f"ca_l{j}", me, n, e)
            L = []
            for i in range(n):
                a, q = r.uniform(0, 2 * PI), math.sqrt(r.random()) * 0.88
                x_, y_ = C(a) * q * w * 0.86, S(a) * q * l_ * 0.86
                z_ = 0.050 + 0.040 * (1 - q * q) * r.random() ** 0.35 + 0.004 * j
                L.append(tr((x_, y_, z_)) @ rot(r.uniform(0, 2 * PI), 4, "Z") @ rot(r.uniform(1.2, 1.9), 4, "X") @ rot(r.uniform(0, 6), 4, "Z"))
            sw.set(L)
            self.piles.append(sw)
        self.den = Denture(m, "ca_d")
        self.den.root.parent = e
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, dist=0.0, clack=0.0):
        show(self.obs, M is not None)
        self.root.matrix_basis = FAR if M is None else M
        for q in self.wh:
            q.rotation_euler.x = dist / 0.021
        self.den.pose(tr((0.0, 0.012, 0.098)) @ rot(-0.10, 4, "X") @ Matrix.Scale(self.big, 4), clack)


class Denture:
    """Grandpa's teeth: pink, and very complete. Life size; looks towards -Y. The lower half lies at the origin."""

    def __init__(self, m, name):
        e = self.root = H.empty(name)
        self.up = H.empty(name + "_u", e)
        ms = {k: tooth(m, k, 2, 0.12) for k in "icm"}
        for low in (0, 1):
            par = e if low else self.up
            sg = 1 if low else -1
            P = [(0.0265 * S(a), 0.012 - 0.036 * C(a), 0) for a in np.linspace(-1.75, 1.75, 40)]
            o = E.tubes(name + "_g", [P], 0.0072, m["ra_gum"], par, 16)
            o.scale.z = 0.95
            for i in range(14):
                a = (i - 6.5) / 6.5 * 1.62
                j = abs(i - 6.5)
                k = "i" if j < 2 else ("c" if j < 3 else "m")
                q = MC.put(name + "_t", ms[k], None, par)
                q.matrix_basis = tr((0.0265 * S(a), 0.012 - 0.036 * C(a) - 0.0015, sg * 0.0038)) @ rot(a, 4, "Z") @ (Matrix.Identity(4) if low else rot(PI, 4, "Y")) @ Matrix.Scale({"i": 0.080, "c": 0.080, "m": 0.074}[k], 4)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]

    def pose(self, M, open_=0.0):
        self.root.matrix_basis = M
        self.up.matrix_basis = tr((0, 0.030, 0.0215)) @ rot(-0.50 * open_, 4, "X") @ tr((0, -0.030, 0))


# ---------------------------------------------------------------- the coins
def coin(m, r=0.0125):
    """Gold, a tooth on each side."""
    e = H.empty("ra_coin")
    lathe("rc_a", [(0.0001, -0.0007), (r * 0.84, -0.0007), (r * 0.87, -0.0011), (r * 0.97, -0.0011), (r, -0.0008), (r, 0.0008), (r * 0.97, 0.0011), (r * 0.87, 0.0011), (r * 0.84, 0.0007), (0.0001, 0.0007)], m["ra_gold"], e, (0, 0, 0), 40)
    t = thin("rc_t", BI.load("toothm")[2], 0.03)
    t.materials.clear(), t.materials.append(m["ra_gold"])
    for s in (-1, 1):
        o = MC.put("rc_t", t, None, e)
        o.matrix_basis = tr((0, -0.0006 * 1, s * 0.0006)) @ Matrix.Diagonal((0.088, 0.088, 0.013, 1)) @ rot(-G2 * s, 4, "X")
        if s < 0:
            o.matrix_basis = tr((0, 0, -0.0006)) @ rot(PI, 4, "Y") @ Matrix.Diagonal((0.088, 0.088, 0.013, 1)) @ rot(-G2, 4, "X")
    obs = [o for o in fam(e) if o.type != "EMPTY"]
    me = MC.bake("ra_coinm", obs)
    for nm in [o.name for o in fam(e)]:
        bpy.data.objects.remove(bpy.data.objects[nm])
    return me


class Hoard:
    """What the mice paid: my bed under gold, and beside it down to the floor. set(on)"""

    @staticmethod
    def z(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        on = BC.cover(np.minimum(x, 0.50), y) + 0.010
        k = np.clip((y - 0.16) / 0.30, 0, 1) * np.clip((1.52 - y) / 0.16, 0, 1) * np.clip((x + 0.50) / 0.22, 0, 1)
        k = k * k * (3 - 2 * k)
        hill = on + k * (0.045 + 0.115 * np.exp(-((x - 0.26) / 0.34) ** 2 - ((y - 0.86) / 0.42) ** 2))
        edge = 0.575 + 0.120 * k
        side = edge * (1 - np.clip((x - 0.50) / (0.56 + 0.10 * np.sin(3.0 * y)), 0, 1) ** 0.80)
        w = np.clip((x - 0.42) / 0.10, 0, 1)
        return np.where(k > 0.02, hill * (1 - w) + side * w * np.clip((y - 0.10) / 0.35, 0, 1) * np.clip((1.62 - y) / 0.25, 0, 1), np.where(x > 0.5, 0.0, on - 0.03))

    def __init__(self, m, me):
        X, Y = np.meshgrid(np.linspace(-0.48, 1.16, 90), np.linspace(0.10, 1.64, 80), indexing="ij")
        self.o = SA.gridfast("ra_hoard", X, Y, self.z(X, Y) - 0.014, m["ra_brass"], {})
        r = random.Random(12)
        L = []
        while len(L) < 3000:
            x, y = r.uniform(-0.46, 1.12), r.uniform(0.14, 1.58)
            h = float(self.z(x, y))
            if h < 0.012 or (x < 0.5 and h - float(BC.cover(x, y)) < 0.016):
                continue
            e = 0.01
            n = V3((-(float(self.z(x + e, y)) - h) / e, -(float(self.z(x, y + e)) - h) / e, 1.0))
            n = V3((max(-2.0, min(2.0, n.x)) + r.gauss(0, 0.16), max(-2.0, min(2.0, n.y)) + r.gauss(0, 0.16), 1.0))
            L.append(place((x, y, h - 0.003 + r.uniform(0, 0.009)), n, (r.gauss(0, 1), r.gauss(0, 1), 0), 1.45))
        self.sw = Swarm("ra_hoards", me, len(L))
        self.L, self.v = L, None
        self.set(True), self.set()

    def set(self, on=False):
        if on != self.v:
            show([self.o], on)
            self.sw.set(self.L if on else ())
            self.v = on


class Loupe:
    """What one sees in the reading glass: a round piece of a letter. set(M (the glass's own frame), key)"""

    def __init__(self, m, r=0.0345):
        self.o = {}
        for k in ("l1", "l2"):
            P, UV = [], []
            for q in np.linspace(0.001, 1, 9):
                P.append([(r * q * C(a), -0.0022 * (1 - q * q), r * q * S(a)) for a in np.linspace(0, 2 * PI, 49)])
                UV.append([(0.5 + 0.525 * q * C(a), 0.5 + 0.525 * q * S(a)) for a in np.linspace(0, 2 * PI, 49)])
            self.o[k] = BL.sheet("ra_lo_" + k, P, UV, m["ra_p_" + k], None)
        self.set()

    def set(self, M=None, key="l1"):
        for k, o in self.o.items():
            show([o], M is not None and k == key)
            o.matrix_basis = FAR if M is None else M


def bike(m, sc):
    """THE COMET, 129 dollars."""
    import heath as HT
    q = HT.mats()
    k = dict(m)
    for nm in ("rubb", "chr_", "alu", "amberb", "flowh", "redr", "sadl", "stemh"):
        k[nm] = q[nm]
    k["whit"] = k["postw"] = m["ra_pyjd"]
    k["ra_comet"] = Q.gloss(D.mat("ra_comet", (0.620, 0.120, 0.012), 0.25), 0.20, 0.6)
    return HT.Bike(k, sc, "ra_bk", "ra_comet", True)


# ---------------------------------------------------------------- things with teeth
class Toothed:
    """A thing and its teeth. set(M, k(i) -> 0 (sits) .. seconds since it came off, or None); they fall to `floor` (own z) and lie there no more."""

    def __init__(self, name, base, bare, teeth, me, m):
        self.root, self.base, self.bare = H.empty(name), base, bare
        for o in base + bare:
            o.parent = self.root
        self.T = teeth                                          # matrices, own frame
        self.sw = Swarm(name + "_s", me, len(teeth), None)
        self.obs = [o for o in fam(self.root) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, k=None, pull=(0, 0, 0)):
        show(self.obs, M is not None)
        self.root.matrix_basis = FAR if M is None else M
        if M is None:
            self.sw.set()
            return
        L = []
        r = random.Random(2)
        for i, T in enumerate(self.T):
            u = k(i) if k else 0.0
            a, b, c = r.uniform(-1, 1), r.uniform(0.3, 1), r.uniform(-1, 1)
            if u is None or u > 0.9:
                continue
            W = M @ T
            if u > 0:
                p = W.translation + V3((0.10 * a * u, 0, 0)) + V3(pull) * (u * b) + V3((0, 0, 0.55 * b * u - 4.9 * u * u))
                W = tr(p) @ rot(9 * a * u, 4, "X") @ rot(12 * c * u, 4, "Y") @ W.to_3x3().to_4x4()
            L.append(W)
        self.sw.set(L)


def comb(m):
    """Lies along X, teeth towards -Z, 17 cm."""
    b = [bx("ra_cb", (0, 0, 0.017), (0.176, 0.0042, 0.024), m["ra_comb"], None, 0.0018)]
    for s in (-1, 1):
        b.append(bx("ra_cb", (s * 0.0850, 0, -0.008), (0.0060, 0.0040, 0.032), m["ra_comb"], None, 0.0016))
    me = bpy.data.meshes.new("ra_cbt")
    P = [(-0.0011, -0.0016, 0), (0.0011, -0.0016, 0), (0.0011, 0.0016, 0), (-0.0011, 0.0016, 0), (-0.0005, -0.0007, -0.031), (0.0005, -0.0007, -0.031), (0.0005, 0.0007, -0.031), (-0.0005, 0.0007, -0.031)]
    me.from_pydata(P, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    me.materials.append(m["ra_comb"])
    return Toothed("ra_comb", b, [], [tr((-0.079 + 0.158 * i / 37, 0, 0.0065)) for i in range(38)], me, m)


def saw(m):
    """A hand saw, hung by its handle: the blade runs along X, the teeth look down (-Z). 62 cm."""
    P = [(-0.30, 0.0), (0.22, 0.0), (0.22, 0.128), (-0.30, 0.052)]
    b = [plate("ra_sw", P, 0.0016, m["ra_steel"])]
    o = plate("ra_swh", [(0.200, -0.010), (0.260, -0.030), (0.330, -0.010), (0.350, 0.050), (0.330, 0.128), (0.262, 0.146), (0.190, 0.120)], 0.024, m["ra_trimx"], [[(0.258, 0.018), (0.292, 0.020), (0.304, 0.056), (0.290, 0.094), (0.252, 0.092)]], 0.004)
    b.append(o)
    for x, z in ((0.225, 0.030), (0.215, 0.090)):
        q = lathe("ra_swn", [(0.0001, 0.015), (0.007, 0.0148), (0.008, 0.013), (0.008, -0.013), (0.0001, -0.013)], m["ra_brass"], None, (0, 0, 0), 20)
        q.data.transform(tr((x, 0, z)) @ rot(G2, 4, "X"))
        b.append(q)
    me = bpy.data.meshes.new("ra_swt")
    w, h, d = 0.0062, 0.0135, 0.0008
    me.from_pydata([(-w, -d, 0.001), (w, -d, 0.001), (w * 0.5, -d, -h), (-w, d, 0.001), (w, d, 0.001), (w * 0.5, d, -h)], [], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
    me.materials.append(m["ra_steel"])
    return Toothed("ra_saw", b, [], [tr((-0.290 + 0.0125 * i, 0, 0)) for i in range(40)], me, m)


def plate(name, P, depth, m, holes=(), bevel=0.0):
    """An upright plate cut from a drawing (x, z), as a mesh."""
    o = A.flat(name, P, [list(h) for h in holes], depth, m, None, 0.0, bevel)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(o.matrix_basis)
    bpy.data.objects.remove(o)
    return MC.put(name, me)


def rake(m):
    """Hangs head up: the bar along X at z 0, the teeth stand out towards -Y and down; the handle goes down."""
    b = [bx("ra_rk", (0, 0, 0), (0.40, 0.022, 0.030), m["ra_rake"], None, 0.006)]
    b.append(E.tubes("ra_rkh", [[(0, 0.004, -1.30), (0, 0.004, -0.10), (0, 0.002, 0.0)]], 0.014, m["ra_trim"], None, 16))
    b.append(E.tubes("ra_rkb", [[(s * 0.150, 0, 0.0), (s * 0.080, 0.004, -0.09), (0, 0.004, -0.17)] for s in (-1, 1)], 0.0055, m["ra_iron"], None, 10))
    me = bpy.data.meshes.new("ra_rkt")
    V_, F_ = [], []
    n = 10
    for j, (y, z, r) in enumerate(((0.0, 0.0, 0.0068), (-0.030, 0.002, 0.0062), (-0.062, -0.006, 0.0052), (-0.088, -0.022, 0.0036), (-0.098, -0.032, 0.0010))):
        V_ += [(r * C(2 * PI * i / n), y, z + r * S(2 * PI * i / n)) for i in range(n)]
    for j in range(4):
        F_ += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    me.from_pydata(V_, [], F_)
    me.polygons.foreach_set("use_smooth", np.ones(len(F_), bool))
    me.materials.append(m["ra_rake"])
    return Toothed("ra_rake", b, [], [tr((-0.185 + 0.37 * i / 11, -0.008, 0.0)) for i in range(12)], me, m)


class Zipper:
    """The front of a jacket, 36 cm of it, in the plane y = 0. set(M, u): u = how far down it has lost its teeth (0..1); what is above falls open."""

    def __init__(self, m):
        e = self.root = H.empty("ra_zip")
        self.m, self.sh = m, []
        for s in (-1, 1):
            nx, nz = 14, 46
            me = bpy.data.meshes.new("ra_zf")
            F_ = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]
            me.from_pydata([(0, 0, 0)] * (nx * nz), [], F_)
            me.polygons.foreach_set("use_smooth", np.ones(len(F_), bool))
            me.materials.append(m["ra_denim"])
            o = MC.put("ra_zf", me, None, e)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            t = bpy.data.meshes.new("ra_zt")
            F_ = [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(nz - 1)]
            t.from_pydata([(0, 0, 0)] * (2 * nz), [], F_)
            t.materials.append(m["ra_flan"])
            q = MC.put("ra_zt", t, None, e)
            q.modifiers.new("t", "SOLIDIFY").thickness = 0.0016
            self.sh.append((s, me, t, nx, nz))
        me = bpy.data.meshes.new("ra_zz")
        x, y, z = 0.0046, 0.0024, 0.0020
        me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        me.materials.append(m["ra_brass"])
        self.sw = Swarm("ra_zs", me, 120)
        g = self.sl = H.empty("ra_zsl", e)
        bx("zs_a", (0, -0.0045, 0), (0.0150, 0.0070, 0.0200), m["ra_brass"], g, 0.003), bx("zs_b", (0, -0.0110, -0.018), (0.0070, 0.0025, 0.0300), m["ra_brass"], g, 0.0012)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def gap(self, z, zs):
        """How far one side stands from the middle at height z when the slider is at zs."""
        q = max(0.0, z - zs)
        return 0.0050 + 0.62 * q ** 1.35

    def set(self, M=None, u=0.0, t=0.0):
        show(self.obs, M is not None)
        self.root.matrix_basis = FAR if M is None else M
        if M is None:
            self.sw.set()
            return
        zs = 0.340 - 0.330 * u
        for s, me, t_, nx, nz in self.sh:
            P, W = [], []
            for z in np.linspace(0, 0.36, nz):
                g = self.gap(z, zs)
                fold = 0.050 * sm(max(0, z - zs) / 0.20)
                for x in np.linspace(0, 1, nx):
                    P.append((s * (g + 0.007 + 0.155 * x), -0.006 - 0.012 * S(3.2 * x + 0.4) - fold * (1 - x) ** 2 * C(1.2 * x), z))
                W += [(s * (g - 0.001), -0.0015 - fold, z), (s * (g + 0.012), -0.0020 - fold * 0.95, z)]
            me.vertices.foreach_set("co", np.array(P, np.float32).ravel()), me.update()
            t_.vertices.foreach_set("co", np.array(W, np.float32).ravel()), t_.update()
        L = []
        for i in range(118):
            z = 0.004 + 0.348 * (i // 2) / 58 + (0.003 if i % 2 else 0)
            if z < zs - 0.008:
                s = -1 if i % 2 else 1
                L.append(M @ tr((s * 0.0030, -0.0030, z)))
        self.sw.set(L)
        self.sl.location = (0, -0.001, zs)


# ---------------------------------------------------------------- papers
class Sheet:
    """A sheet with a picture on it, from its middle: x right, z up, it looks towards -Y. curl: the side edges come forward."""

    def __init__(self, m, name, key, w, h, thick=0.0004):
        self.w, self.h = w, h
        nx, nz = 13, 9
        X, Z = np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, nz)
        self.X, self.Z = X, Z
        self.o = BL.sheet(name, [[(x, 0.0, z) for x in X] for z in Z], [[(u, v) for u in np.linspace(0, 1, nx)] for v in np.linspace(0, 1, nz)], m[key], None)
        q = self.o.modifiers.new("t", "SOLIDIFY")
        q.thickness = thick
        self.last = None
        self.set()

    def set(self, M=None, curl=0.0, roll=0.0):
        """curl: how far the sides bend forward (metres); roll 0..1: from the top it is still rolled up."""
        show([self.o], M is not None)
        self.o.matrix_basis = FAR if M is None else M
        if M is not None and self.last != (curl, roll):
            self.last = (curl, roll)
            P = []
            for z in self.Z:
                for x in self.X:
                    P.append((x, -curl * (2 * x / self.w) ** 2 - roll * self.h * 0.10 * max(0.0, 2 * z / self.h) ** 3, z))
            self.o.data.vertices.foreach_set("co", np.array(P, np.float32).ravel())
            self.o.data.update()


class Lens:
    """A reading glass: the middle of the glass at the origin, it looks along Y, the handle goes down."""

    def __init__(self, m, r=0.036):
        e = self.root = H.empty("ra_lens")
        self.r = r
        SA.BY_ring("ra_lr", r, 0.0034, m["ra_brass"], e, 64, 14)
        E.tubes("ra_lh", [[(0, 0, -r - 0.002), (0, 0, -r - 0.022)]], 0.0034, m["ra_brass"], e, 12)
        lathe("ra_lg", [(0.0001, -r - 0.110), (0.0062, -r - 0.108), (0.0072, -r - 0.090), (0.0055, -r - 0.050), (0.0062, -r - 0.022), (0.0001, -r - 0.020)], m["ra_leath"], e, (0, 0, 0), 24)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None):
        show(self.obs, M is not None)
        self.root.matrix_basis = FAR if M is None else M


class Tape:
    """A tailor's tape between two places, hanging a little: honey with dark marks."""

    def __init__(self, m, n=40):
        self.n = n
        self.m = VD.stripes("ra_tape", ((0.500, 0.300, 0.045), (0.500, 0.300, 0.045), (0.500, 0.300, 0.045), (0.030, 0.020, 0.030)), 1.0, "X", 0.0, 0.0)
        me = bpy.data.meshes.new("ra_tape")
        V_ = [(0, 0, 0)] * (4 * n)
        F_ = [(4 * j + a, 4 * j + b, 4 * j + b + 1, 4 * j + a + 1) for j in range(n - 1) for a, b in ((0, 2),)]
        F_ = []
        for j in range(n - 1):
            F_.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
        me.from_pydata([(0, 0, 0)] * (2 * n), [], F_)
        for k in ("ra_pyjd", "ra_eye"):
            me.materials.append(m[k])
        me.polygons.foreach_set("material_index", np.array([1 if j % 4 == 0 else 0 for j in range(n - 1)], np.int32))
        del V_
        self.me, self.o = me, MC.put("ra_tape", me)
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.0008
        self.set()

    def set(self, P=None, W=(0, 0, 1), w=0.008):
        """P: points (bent once more), W: where its breadth goes."""
        show([self.o], P is not None)
        if P is None:
            return
        c = D.bez([V3(q) for q in P], self.n - 1)
        W = V3(W).normalized() * (w / 2)
        self.me.vertices.foreach_set("co", np.array([q for p in c for q in (p - W, p + W)], np.float32).ravel())
        self.me.update()


# ---------------------------------------------------------------- the bedroom
def _seamless(o):
    """The wallpaper is measured from the room, not from the middle of each piece of wall: no flower is cut at a seam."""
    o.data.transform(o.matrix_basis)
    o.matrix_basis = Matrix.Identity(4)
    return o


class Room:
    """set(on, sky (strength), col, lamp 0..1, door (radians the small door stands open), glow 0..1 behind it)"""

    def __init__(self, m):
        e = self.e = H.empty("ra_room")
        self.m = m
        tk, w = 0.16, m["ra_wall"]
        bx("ra_fl", ((RX0 + RX1) / 2, (RY0 + RY1) / 2, -0.03), (RX1 - RX0 + 0.9, RY1 - RY0 + 0.4, 0.06), m["ra_floor"], e, 0.0)
        bx("ra_ce", ((RX0 + RX1) / 2, (RY0 + RY1) / 2, RH + 0.05), (RX1 - RX0 + 0.4, RY1 - RY0 + 0.4, 0.1), m["ra_ceil"], e, 0.0)
        x0, x1, z0, z1 = WIN
        for a, b, c, d in ((RX0 - tk, x0, 0, RH), (x1, RX1 + tk, 0, RH), (x0, x1, 0, z0), (x0, x1, z1, RH)):
            _seamless(bx("ra_wb", ((a + b) / 2, RY1 + tk / 2, (c + d) / 2), (b - a, tk, d - c), w, e, 0.0))
        bx("ra_wl", (RX0 - tk / 2, (RY0 + RY1) / 2, RH / 2), (tk, RY1 - RY0 + 0.1, RH), w, e, 0.0)
        bx("ra_wf", ((RX0 + RX1) / 2, RY0 - tk / 2, RH / 2), (RX1 - RX0 + 0.3, tk, RH), w, e, 0.0)
        y0, hw, h = HO
        for a, b, c, d in ((RY0 - 0.1, y0 - hw - 0.004, 0, RH), (y0 + hw + 0.004, RY1 + 0.05, 0, RH), (y0 - hw - 0.004, y0 + hw + 0.004, h + 0.004, RH)):
            _seamless(bx("ra_wr", (RX1 + tk / 2, (a + b) / 2, (c + d) / 2), (tk, b - a, d - c), w, e, 0.0))
        # skirting boards: 20 cm, honey-brown; on the right an arch is cut into it
        SKH = 0.200
        bx("ra_sk", ((RX0 + RX1) / 2, RY1 - 0.011, SKH / 2), (RX1 - RX0, 0.022, SKH), m["ra_trimx"], e, 0.004), bx("ra_sk", ((RX0 + RX1) / 2, RY0 + 0.011, SKH / 2), (RX1 - RX0, 0.022, SKH), m["ra_trimx"], e, 0.004)
        bx("ra_sk", (RX0 + 0.011, (RY0 + RY1) / 2, SKH / 2), (0.022, RY1 - RY0, SKH), m["ra_trimy"], e, 0.004)
        for a, b in ((RY0, y0 - 0.30), (y0 + 0.30, RY1)):
            bx("ra_sk", (RX1 - 0.011, (a + b) / 2, SKH / 2), (0.022, b - a, SKH), m["ra_trimy"], e, 0.004)
        arch = [(-hw, 0.0)] + [(-hw * C(a), h - hw + hw * S(a)) for a in np.linspace(0, PI, 21)] + [(hw, 0.0)]
        P = [(-0.30, 0.0), (-hw, 0.0)] + arch[1:-1] + [(hw, 0.0), (0.30, 0.0), (0.30, SKH), (-0.30, SKH)]
        o = plate("ra_ska", P, 0.022, m["ra_trimx"])
        o.parent, o.matrix_basis = e, tr((RX1 - 0.011, y0, 0)) @ rot(G2, 4, "Z")
        # its frame of brass wire, the tunnel, the leaf on its hinge
        E.tubes("ra_haf", [[(RX1 - 0.024, y0 + x, z) for x, z in arch]], 0.0032, m["ra_brass"], e, 10)
        for s in (-1, 1):
            bx("ra_tun", (RX1 + 0.11, y0 + s * (hw + 0.004), h / 2), (0.24, 0.008, h + 0.01), m["ra_stud"], e, 0.0)
        bx("ra_tun", (RX1 + 0.11, y0, h + 0.004), (0.24, 2 * hw + 0.016, 0.008), m["ra_stud"], e, 0.0)
        self.back = bx("ra_bak", (RX1 + 0.232, y0, h / 2), (0.004, 2 * hw + 0.01, h + 0.01), m["ra_glow"], e, 0.0)
        L_ = self.leaf = H.empty("ra_leaf", e, (RX1 - 0.013, y0 - hw + 0.002, 0.002))
        g = 0.003
        P = [(g, 0.0)] + [(hw - (hw - g) * C(a), h - hw + (hw - g) * S(a)) for a in np.linspace(0, PI, 21)] + [(2 * hw - g, 0.0)]
        o = plate("ra_lf", P, 0.006, m["ra_v1"])
        o.parent, o.matrix_basis = L_, rot(G2, 4, "Z")
        for z in (0.030, 0.095):
            bx("ra_lb", (-0.0042, hw, z), (0.0030, 2 * hw - 0.016, 0.012), m["ra_brass"], L_, 0.0008)
        SA.BY_ball("ra_lk", 0.0052, m["ra_brass"], L_, 16, 12).location = (-0.0100, 2 * hw - 0.018, 0.070)
        self.li = BZ.lamp("ra_hol", "SPOT", (1.0, 0.58, 0.24), 0.0, 0.03)
        self.li.data.spot_size, self.li.data.spot_blend = 1.9, 0.5
        self.li.parent, self.li.matrix_local = e, tr((RX1 + 0.17, y0, 0.110)) @ V3((-1.0, 0.0, -0.16)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        # the window
        yc, xc, zc = RY1 + 0.02, (x0 + x1) / 2, (z0 + z1) / 2
        for x in (x0 - 0.035, x1 + 0.035):
            bx("ra_wc", (x, RY1 - 0.006, zc), (0.075, 0.030, z1 - z0 + 0.06), m["ra_trim"], e, 0.004)
        for z in (z0 - 0.030, z1 + 0.030):
            bx("ra_wc", (xc, RY1 - 0.010 - 0.03 * (z < zc), z), (x1 - x0 + 0.20, 0.036 + 0.06 * (z < zc), 0.060), m["ra_trimx"], e, 0.004)
        for x in (x0 + 0.018, xc, x1 - 0.018):
            bx("ra_wm", (x, yc + 0.040, zc), (0.034, 0.030, z1 - z0), m["ra_trim"], e, 0.003)
        for z in (z0 + 0.018, zc, z1 - 0.018):
            bx("ra_wm", (xc, yc + 0.0405, z), (x1 - x0, 0.028, 0.034), m["ra_trimx"], e, 0.003)
        bx("ra_sky", (xc, RY1 + 0.30, zc), (2.2, 0.01, 2.4), m["ra_sky"], e, 0.0).visible_shadow = False
        for a, b in ((x0 - 0.18, x0 + 0.10), (x1 - 0.10, x1 + 0.16)):
            BL.curtain("ra_cu", a, b, RY1 - 0.075, z0 - 0.26, z1 + 0.14, m["ra_curt"], e)
        E.tubes("ra_rod", [[(x0 - 0.24, RY1 - 0.075, z1 + 0.150), (x1 + 0.22, RY1 - 0.075, z1 + 0.150)]], 0.009, m["ra_brass"], e, 12)
        # the night table with a lamp, the comb lies there; the fairy and the bike on the wall
        t = self.tab = (-0.84, 1.98)
        bx("ra_nt", (*t, 0.545), (0.44, 0.40, 0.030), m["ra_trimx"], e, 0.006), bx("ra_nb", (*t, 0.450), (0.38, 0.34, 0.160), m["ra_trimx"], e, 0.004), bx("ra_nd", (t[0], t[1] - 0.174, 0.450), (0.31, 0.012, 0.115), m["ra_trimx"], e, 0.004)
        SA.BY_ball("ra_nk", 0.013, m["ra_brass"], e, 16, 12).location = (t[0], t[1] - 0.190, 0.450)
        for x in (-1, 1):
            for y in (-1, 1):
                bx("ra_nl", (t[0] + x * 0.165, t[1] + y * 0.145, 0.19), (0.036, 0.036, 0.38), m["ra_trim"], e, 0.005)
        lathe("ra_lbs", [(0.0001, 0.560), (0.062, 0.560), (0.066, 0.568), (0.026, 0.590), (0.034, 0.640), (0.040, 0.690), (0.018, 0.740), (0.010, 0.760), (0.010, 0.830), (0.0001, 0.832)], m["ra_brass"], e, (t[0] - 0.09, t[1] + 0.06, 0), 36)
        o = lathe("ra_lsh", [(0.118, 0.780), (0.112, 0.800), (0.066, 0.930), (0.064, 0.938)], m["ra_shade"], e, (t[0] - 0.09, t[1] + 0.06, 0), 40, False)
        o.visible_shadow = False
        self.lt = BZ.lamp("ra_lt", "POINT", (1.0, 0.64, 0.34), 0.0, 0.06)
        self.lt.parent, self.lt.location = e, (t[0] - 0.09, t[1] + 0.06, 0.86)
        self.fairy = Sheet(m, "ra_fairy", "ra_p_fairy", 0.27, 0.33)
        self.fairy.o.parent = e
        self.fairy.set(tr((RX1 - 0.004, 0.36, 0.86)) @ rot(-G2, 4, "Z") @ rot(0.03, 4, "Y"), 0.0)
        self.bike = Sheet(m, "ra_bikep", "ra_p_bike", 0.33, 0.42)
        self.bike.o.parent = e
        self.bike.set(tr((0.62, RY1 - 0.004, 1.52)) @ rot(-0.03, 4, "Y"), 0.0)
        for (x, y, z) in ((RX1 - 0.007, 0.36, 1.012), (0.62, RY1 - 0.007, 1.716)):
            SA.BY_ball("ra_pin", 0.0075, m["ra_brass"], e, 14, 10).location = (x, y, z)
        # a rug, a shelf with books, a ball, a chair with my jacket
        o = Q.plane("ra_rg", 0.62 - 0.62, 0.62 + 0.62, 0.30 - 0.80, 0.30 + 0.80, 0.006, m["ra_rug"], 2, 2, e, True)
        o.location = (0.90 - 0.62, -1.20 - 0.30, 0.0)
        r = random.Random(6)
        bx("ra_shf", (RX1 - 0.13, -1.25, 1.36), (0.25, 1.10, 0.028), m["ra_trimy"], e, 0.004)
        y = -1.74
        while y < -0.95:
            d_, h_ = r.uniform(0.022, 0.050), r.uniform(0.17, 0.26)
            bx("ra_bk", (RX1 - 0.110, y + d_ / 2, 1.375 + h_ / 2), (0.16, d_ - 0.002, h_), m[r.choice(("ra_v0", "ra_v1", "ra_v2", "ra_v3", "ra_pyjd"))], e, 0.002)
            y += d_
        SA.BY_ball("ra_ball", 0.095, m["ra_v2"], e, 40, 28).location = (RX1 - 0.13, -0.84, 1.470)
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE", "FONT")]
        self.v = None
        self.set()

    def set(self, on=False, sky=0.6, col=(0.10, 0.16, 0.34), lamp=0.0, door=0.0, glow=0.0):
        if on != self.v:
            show(self.obs, on)
            self.v = on
        self.lt.data.energy = 15.0 * lamp if on else 0.0
        self.li.data.energy = 9.0 * glow if on else 0.0
        self.m["_shade"].default_value = 0.10 + 1.3 * lamp if on else 0.0
        self.m["_sky"].default_value, self.m["_skyc"].default_value = sky, (*col, 1)
        self.leaf.rotation_euler.z = door


def bed_(m):
    return BC.Bed(dict(m, bi_quilt=m["ra_quilt"], bi_sheet=m["ra_sheet"], bi_enam=m["ra_brass"], mu_sheet=m["ra_sheet"]))


# ---------------------------------------------------------------- inside the wall
def course(L, r_, x, y, z, n, a0, a1, s, out=0.0, lean=0.0, rng=None, off=0.0):
    """One row of teeth round a tower: the crowns look out."""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5 + off) / n
        j = rng.uniform(-0.05, 0.05)
        d = V3((C(a), S(a), S(lean) + 0.04 * j))
        L.append(place((x + C(a) * (r_ + out), y + S(a) * (r_ + out), z), d, V3((-S(a), C(a), j)), s * rng.uniform(0.92, 1.06)))


class Palace:
    """Everything that ever fell out. The camera comes from -Y. set(on, glow)"""
    T = ((0.0, 7.2, 1.45, 7.4, 3.6), (-2.75, 5.9, 0.92, 4.9, 2.4), (2.95, 5.3, 0.98, 3.05, 0.0), (-1.55, 9.4, 0.85, 9.2, 2.6), (2.10, 9.6, 0.90, 8.0, 2.5))   # x, y, radius, height, roof (0: not finished)

    def __init__(self, m):
        e = self.e = H.empty("ra_pal")
        self.m = m
        rng = random.Random(9)
        Lm, Li, Lc, Lm2 = [], [], [], []
        X = lambda *p: V3((WX + p[0], p[1], p[2]))              # noqa: E731
        front = (-PI * 1.12, PI * 0.12)                         # what the camera can see of a tower
        self.win = []
        for ti, (x, y, r, h, roof) in enumerate(self.T):
            lathe("pa_co", [(0.001, -0.05), (r - 0.030, -0.05), (r - 0.030, h - 0.02), (0.001, h - 0.02)], m["ra_core"], e, X(x, y, 0), 64)
            n, step = int((front[1] - front[0]) * r / 0.118), 0.106
            wins = [(-G2 + q, z) for z in np.arange(1.35, h - 0.6, 1.25) for q in ((-0.62, 0.62) if int(z * 2) % 2 else (0.0, -1.15, 1.15))] if ti != 0 else [(-G2 + q, z) for z in np.arange(2.75, h - 0.6, 1.25) for q in (-0.75, 0.0, 0.75)]
            z, k = 0.055, 0
            while z < h - 0.03:
                L = []
                course(L, r - 0.036, WX + x, y, z, n, *front, 1.0, 0.0, 0.0, rng, 0.5 * (k % 2))
                for q in L:
                    p = q.translation - V3((WX + x, y, 0))
                    a = math.atan2(p.y, p.x)
                    if any(abs(a - wa) * r < 0.165 and -0.17 < p.z - wz < 0.36 - 1.1 * max(0, abs(a - wa) * r - 0.06) for wa, wz in wins):
                        continue
                    if ti == 0 and p.z < 1.95 and abs(p.x) < 0.62 - 0.55 * max(0, p.z - 1.45) and p.y < 0:
                        continue
                    if roof == 0 and z > h - 0.60 and rng.random() < (z - h + 0.60) * 1.5:
                        continue                                # nobody has lost these yet
                    (Lm if rng.random() < 0.72 else Lm2).append(q)
                z, k = z + step, k + 1
            for wa, wz in wins:                                 # a window: light behind, front teeth over it, a sill of corner teeth
                o = bx("pa_w", (0, 0, 0), (0.26, 0.010, 0.44), m["ra_wing"], e, 0.0)
                o.matrix_basis = place(X(x + C(wa) * (r - 0.022), y + S(wa) * (r - 0.022), wz + 0.08), (0, 0, 1), (-S(wa), C(wa), 0))
                self.win.append(o)
                t_ = V3((-S(wa), C(wa), 0))
                c = X(x + C(wa) * (r + 0.015), y + S(wa) * (r + 0.015), wz)
                for q in np.linspace(-1, 1, 5):
                    d = V3((0, 0, C(q * 0.85))) + t_ * S(q * 0.85)
                    Li.append(place(c + d * 0.24 + V3((0, 0, 0.03)), d, V3((C(wa), S(wa), 0)), 1.0) @ rot(G2, 4, "Z"))
                for q in (-0.13, 0.0, 0.13):
                    Lc.append(place(c + t_ * q + V3((0, 0, -0.20)), V3((C(wa), S(wa), 0.15)), t_, 0.95))
            if roof:                                            # a cornice of back teeth, then a cone of front teeth like tiles, one long tooth on top
                n = int(2 * PI * (r + 0.09) / 0.125)
                course(Lm2, r + 0.055, WX + x, y, h + 0.03, n, 0, 2 * PI, 1.12, 0, 0.0, rng)
                lathe("pa_cr", [(r + 0.02, h + 0.02), (0.02, h + roof - 0.05), (0.001, h + roof)], m["ra_core"], e, X(x, y, 0), 48, False)
                sl = math.atan2(r + 0.12, roof)
                z, k = 0.05, 0
                while z < roof - 0.10:
                    q_ = (r + 0.12) * (1 - z / roof)
                    n = max(5, int(2 * PI * q_ / 0.100))
                    for i in range(n):
                        a = 2 * PI * (i + 0.5 * (k % 2)) / n
                        if -PI * 0.88 < math.atan2(S(a), C(a)) + 0 or True:
                            o_ = V3((C(a), S(a), 0))
                            down = (o_ * S(sl) + V3((0, 0, -C(sl)))).normalized()
                            nn = (o_ * C(sl) + V3((0, 0, S(sl)))).normalized()
                            if o_.y < 0.35:
                                Li.append(place(X(x, y, h + z) + o_ * q_ + nn * 0.022, (down + nn * 0.16).normalized(), o_.cross(V3((0, 0, 1))), rng.uniform(0.95, 1.08)) @ rot(PI, 4, "Z"))
                    z, k = z + 0.110 * C(sl), k + 1
                Lc.append(place(X(x, y, h + roof + 0.05), (0, 0, 1), None, 3.0))
            else:                                               # the top is a row of empty places
                self.un = (x, y, r, h)
        # two walls with battlements, a gate of back teeth, the steps
        for (xa, ya), (xb, yb) in (((-2.0, 5.55), (-0.85, 5.95)), ((0.85, 5.95), (2.1, 5.25))):
            d = V3((xb - xa, yb - ya, 0))
            ln, d = d.length, d.normalized()
            nn = V3((d.y, -d.x, 0))
            q = bx("pa_wl", (0, 0, 0), (ln, 0.16, 2.1), m["ra_core"], e, 0.0)
            q.matrix_basis = place(X((xa + xb) / 2, (ya + yb) / 2, 1.05) - nn * 0.05, (0, 0, 1), d)
            for k in range(20):
                for i in range(int(ln / 0.118)):
                    Lm.append(place(X(xa, ya, 0.055 + 0.106 * k) + d * (0.118 * (i + 0.25 + 0.5 * (k % 2))), nn, d, rng.uniform(0.94, 1.05)))
            for i in range(int(ln / 0.20)):
                Lc.append(place(X(xa, ya, 2.16) + d * (0.20 * (i + 0.5)) + nn * 0.02, (0, 0, 1), d, 1.7))
        gx, gy = 0.0, 7.2 - 1.45
        bx("pa_g", X(gx, gy + 0.16, 0.98), (1.24, 0.02, 1.95), m["ra_wing"], e, 0.0)
        for i in range(27):
            a = PI * i / 26
            Lm2.append(place(X(gx - 0.66 * C(a), gy - 0.06, 1.28 + 0.72 * S(a)), (-C(a) * 0.25, -1, S(a) * 0.25), (S(a), 0, C(a)), 1.25))
        for i in range(10):
            for s in (-1, 1):
                Lm2.append(place(X(gx + s * 0.66, gy - 0.06, 0.08 + 0.125 * i), (0, -1, 0), (0, 0, 1), 1.25))
        for k in range(4):
            bx("pa_st", X(gx, gy - 0.35 - 0.28 * k, 0.22 - 0.06 * k), (1.7 + 0.35 * k, 0.40, 0.10), m["ra_core"], e, 0.01)
            for i in range(int((1.7 + 0.35 * k) / 0.115)):
                Lm.append(place(X(gx - (0.85 + 0.175 * k) + 0.115 * (i + 0.5), gy - 0.53 - 0.28 * k, 0.225 - 0.06 * k), (0, -0.35, 1), (1, 0, 0), 1.0))
        # a heap that has not been sorted yet
        for i in range(420):
            a, q = rng.uniform(0, 2 * PI), abs(rng.gauss(0, 0.42))
            hgt = 0.62 * math.exp(-(q / 0.50) ** 2)
            L = rng.choice((Lm, Li, Lc, Lm2))
            L.append(place(X(-1.75 + C(a) * q * 1.3, 3.55 + S(a) * q, 0.05 + hgt), (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.4, 0.8)), (rng.gauss(0, 1), rng.gauss(0, 1), 0.1), 1.0))
        for nm, L, k, mt, rt in (("pa_m", Lm, "m", 0, 0.05), ("pa_m2", Lm2, "m", 1, 0.05), ("pa_i", Li, "i", 0, 0.06), ("pa_c", Lc, "c", 2, 0.08)):
            Swarm(nm, tooth(m, k, mt, rt), len(L), e).set(L)
        self.count = len(Lm) + len(Lm2) + len(Li) + len(Lc)
        # the scaffold round the unfinished one: matches, lashed
        x, y, r, h = self.un
        P = []
        for a in np.linspace(-PI, 0, 6):
            P.append((x + (r + 0.42) * C(a), y + (r + 0.42) * S(a)))
        for q in P:
            bx("pa_sc", X(*q, (h + 0.9) / 2), (0.050, 0.050, h + 0.9), m["ra_match"], e, 0.006), SA.BY_ball("pa_sh", 0.044, m["ra_head"], e, 14, 10).__setattr__("location", X(*q, h + 0.92))
        self.dk = []
        for z in (h * 0.42, h * 0.80):
            for a, b in zip(P[:-1], P[1:]):
                d = V3((b[0] - a[0], b[1] - a[1], 0))
                o = bx("pa_sp", (0, 0, 0), (d.length + 0.06, 0.34, 0.030), m["ra_match"], e, 0.004)
                o.matrix_basis = place(X((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z) + V3((x - (a[0] + b[0]) / 2, y - (a[1] + b[1]) / 2, 0)).normalized() * 0.12, (0, 0, 1), d)
                q = bx("pa_sb", (0, 0, 0), (d.length, 0.028, 0.028), m["ra_match"], e, 0.003)
                q.matrix_basis = place(X((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + 0.42), (0, 0, 1), d)
            self.dk.append(z + 0.015)
        for i, (p, z, tl) in enumerate(((X(x - 0.95, y - 1.75, 0), 1.75, 0.30), (X(x + 0.55, y - 1.55, h * 0.42), 1.55, 0.18))):
            q = ladder(m, "pa_ld", z, 8)
            q.parent = e
            q.matrix_basis = tr(p) @ rot(-tl, 4, "X") @ Matrix.Scale(1.0, 4)
        # the wall itself: studs, laths, plaster that came through, a cable, dust
        for s in (-1, 1):
            bx("pa_su", X(s * 5.1, 8.0, 7.0), (1.0, 14.0, 16.0), m["ra_stud"], e, 0.0)
        for k in range(34):
            bx("pa_la", X(0, 11.6, 0.30 + 0.46 * k), (10.4, 0.12, 0.34), m["ra_lath"], e, 0.01)
            P = [(-5 + 0.25 * i, 11.55 - 0.05 * abs(S(i * 1.7 + k)), 0.53 + 0.46 * k + 0.02 * S(i * 2.3 + k)) for i in range(41)]
            E.tubes("pa_pl", [[X(*q) for q in P]], 0.075, m["ra_plas"], e, 8)
        fl = K_ground(m, e)
        for i in range(2):
            c = [X(-4.35 + 0.18 * i, 6.0 + 0.4 * i, 16.0), X(-4.3 + 0.18 * i, 6.0, 9.0), X(-4.1, 5.4 - 0.4 * i, 4.0), X(-4.4 + 0.3 * i, 4.6, 0.6), X(-3.6, 2.4 + 0.5 * i, 0.10), X(-4.2, -1.0, 0.10)]
            E.tubes("pa_cb", [[tuple(q) for q in D.bez(c, 50)]], 0.085, m["ra_v2" if i else "ra_iron"], e, 14)
        del fl
        self.lights = []
        for p, en in ((X(0, 5.0, 1.3), 46.0), (X(-2.6, 4.0, 2.4), 30.0), (X(2.9, 3.3, 1.0), 34.0), (X(0.3, 6.4, 8.6), 46.0), (X(-1.0, 8.0, 5.2), 34.0)):
            q = BZ.lamp("pa_li", "POINT", (1.0, 0.60, 0.26), 0.0, 0.35)
            q.parent, q.location = e, p
            self.lights.append((q, en))
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
        self.v = None
        self.set()

    def set(self, on=False, glow=1.0):
        if on != self.v:
            show(self.obs, on)
            for q in self.obs:                                  # the faces that carry the teeth are never drawn themselves
                if q.instance_type == "FACES":
                    q.show_instancer_for_render = False
            self.v = on
        for q, en in self.lights:
            q.data.energy = en * glow if on else 0.0
        self.m["_wing"].default_value = 2.6 * glow


def K_ground(m, e):
    """Dust, a hundred years of it."""
    X, Y = np.meshgrid(np.linspace(-5, 5, 90), np.linspace(-3, 12, 130), indexing="ij")
    Z = 0.045 * np.sin(1.3 * X + 0.7 * np.sin(Y)) * np.cos(0.9 * Y) + 0.018 * np.sin(5.1 * X + 2 * np.sin(1.7 * Y)) - 0.05
    Z = np.where((np.abs(X) < 1.6) & (Y > 2.0), Z * 0.4 - 0.02, Z)
    o = SA.gridfast("pa_gr", X + WX, Y, Z, m["ra_dust"], {})
    o.parent = e
    return o


def gz(x, y):
    """The dust under a place of the palace (own x)."""
    z = 0.045 * S(1.3 * x + 0.7 * S(y)) * C(0.9 * y) + 0.018 * S(5.1 * x + 2 * S(1.7 * y)) - 0.05
    return z * 0.4 - 0.02 if abs(x) < 1.6 and y > 2.0 else z


# ---------------------------------------------------------------- the shed, breakfast
class Shed:
    """A wall of boards with a saw and a rake on nails. The wall stands at y 0 and looks to -Y."""

    def __init__(self, m):
        e = self.e = H.empty("ra_shedr")
        for i in range(17):
            bx("sh_b", (SX - 1.36 + 0.170 * i, 0.012 + 0.004 * (i % 3), 1.2), (0.164, 0.024, 2.6), m["ra_shed"], e, 0.003)
        for z in (0.62, 1.27, 1.92):
            bx("sh_r", (SX, -0.022, z), (2.9, 0.045, 0.085), m["ra_trimx"], e, 0.004)
        bx("sh_f", (SX, -0.8, -0.02), (3.4, 1.9, 0.04), m["ra_dust"], e, 0.0)
        for x, z in ((0.268, 1.480), (-0.10, 1.480), (-0.09, 1.965), (0.09, 1.965)):
            E.tubes("sh_n", [[(SX + x, 0.0, z), (SX + x, -0.075, z + 0.012)]], 0.0036, m["ra_iron"], e, 8)
        # a tin, a coil of rope on the lower rail
        lathe("sh_t", [(0.0001, 0.665), (0.050, 0.665), (0.050, 0.775), (0.046, 0.775), (0.046, 0.672), (0.0001, 0.672)], m["ra_rake"], e, (SX - 0.42, -0.060, 0), 36)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = None
        self.set()

    def set(self, on=False):
        if on != self.v:
            show(self.obs, on)
            self.v = on


TB = (0.0, 0.0, 0.700)                                          # the breakfast table: its middle, its height


class Kitchen:
    """A table under a window; we sit behind it and look to -Y. Nothing on it has teeth any more."""

    def __init__(self, m):
        e = self.e = H.empty("ra_kit")
        e.location.x = KX
        Q.plane("rk_f", -2.6, 2.6, -2.6, 1.7, 0.0, m["ra_floor"], 2, 2, e)
        for a, b, c, d in ((-2.6, -0.55, 0, 2.6), (0.55, 2.6, 0, 2.6), (-0.55, 0.55, 0, 1.42), (-0.55, 0.55, 2.22, 2.6)):
            bx("rk_w", ((a + b) / 2, 1.76, (c + d) / 2), (b - a, 0.12, d - c), m["ra_kwall"], e, 0.0)
        bx("rk_t", (0, 1.694, 0.62), (5.2, 0.012, 1.24), m["ra_ktile"], e, 0.0), bx("rk_l", (0, 1.688, 1.252), (5.2, 0.030, 0.030), m["ra_trimx"], e, 0.004)
        for s in (-1, 1):
            bx("rk_s", (s * 2.6, -0.4, 1.3), (0.12, 4.4, 2.6), m["ra_kwall"], e, 0.0)
        bx("rk_c", (0, -0.4, 2.65), (5.4, 4.6, 0.1), m["ra_ceil"], e, 0.0)
        bx("rk_y", (0, 2.02, 1.82), (2.4, 0.01, 1.4), m["ra_sky"], e, 0.0).visible_shadow = False
        for x in (-0.53, 0.0, 0.53):
            bx("rk_m", (x, 1.745, 1.82), (0.040, 0.050, 0.82), m["ra_trim"], e, 0.004)
        for z in (1.42, 1.86, 2.22):
            bx("rk_m", (0, 1.745 - 0.02 * (z < 1.5), z), (1.16 + 0.1 * (z < 1.5), 0.052 + 0.05 * (z < 1.5), 0.042), m["ra_trimx"], e, 0.004)
        for a, b in ((-0.86, -0.46), (0.46, 0.86)):
            BL.curtain("rk_cu", a, b, 1.640, 1.36, 2.30, m["ra_curt"], e)
        x, y, h = TB
        bx("rk_tt", (x, y, h - 0.018), (1.50, 0.78, 0.036), m["ra_trimx"], e, 0.008)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("rk_tl", (x + sx * 0.66, y + sy * 0.30, (h - 0.036) / 2), (0.060, 0.060, h - 0.036), m["ra_trim"], e, 0.006)
        cl = bx("rk_cl", (x, y, h + 0.001), (1.54, 0.70, 0.0025), m["ra_cloth"], e, 0.0)
        del cl
        for s in (-1, 1):
            bx("rk_cl", (x + s * 0.7705, y, h - 0.085), (0.0025, 0.70, 0.172), m["ra_cloth"], e, 0.0)
        bx("rk_be", (0, 0.62, 0.350), (1.50, 0.34, 0.034), m["ra_trimx"], e, 0.006)                      # the bench
        for sx in (-0.62, 0.62):
            bx("rk_bl", (sx, 0.62, 0.166), (0.050, 0.28, 0.332), m["ra_trim"], e, 0.005)
        # two plates with a pancake, a fork that has become a stick, a bread knife that has become a ruler, a loaf it could only squash
        z = h + 0.0025
        for px in (-0.34, 0.36):
            lathe("rk_p", [(0.0001, 0.004), (0.070, 0.004), (0.084, 0.010), (0.116, 0.019), (0.119, 0.022), (0.116, 0.024), (0.082, 0.015), (0.070, 0.009), (0.0001, 0.009)], m["ra_plate"], e, (px, -0.105, z), 64)
            lathe("rk_c2", [(0.0001, 0.010), (0.070, 0.010), (0.076, 0.016), (0.072, 0.023), (0.0001, 0.025)], m["ra_cake"], e, (px, -0.105, z), 48)
        self.lo = H.empty("rk_loaf", e, (0.02, -0.185, z))
        o = BZL.loaf(dict(m, bz_loaf1=m["ra_cake"]), 1, self.lo, (0, 0, 0), G2, 0.92)
        P = np.zeros(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        P[:, 2] *= 1 - 0.55 * np.exp(-((P[:, 1] - 0.06) / 0.040) ** 2)                                      # squashed where the knife was
        o.data.vertices.foreach_set("co", P.ravel())
        kn = self.kn = H.empty("rk_kn", e, (0.02, -0.300, z + 0.004))
        o = plate("rk_kb", [(-0.17, -0.013), (0.045, -0.013), (0.045, 0.013), (-0.13, 0.013), (-0.165, 0.004)], 0.0018, m["ra_steel"])
        o.parent, o.matrix_basis = kn, rot(-G2, 4, "X")
        o = plate("rk_kh", [(0.040, -0.012), (0.160, -0.014), (0.165, 0.010), (0.040, 0.012)], 0.016, m["ra_trimx"], (), 0.004)
        o.parent, o.matrix_basis = kn, tr((0, 0, 0.004)) @ rot(-G2, 4, "X")
        # the comb: a stick with two ends
        q = H.empty("rk_cm", e, (-0.62, -0.23, z + 0.003))
        q.rotation_euler = (G2, 0, 0.35)
        bx("rk_cb", (0, 0, 0.017), (0.176, 0.0042, 0.024), m["ra_comb"], q, 0.0018)
        for s in (-1, 1):
            bx("rk_cb", (s * 0.0850, 0, -0.008), (0.0060, 0.0040, 0.032), m["ra_comb"], q, 0.0016)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        # the fork, for a hand: the end at the origin, the handle along +Z
        f = self.fork = H.empty("rk_fk")
        D.loft("rk_fh", [[(w * C(a), d * S(a) + y_, z_) for a in np.linspace(0, 2 * PI, 16, endpoint=False)] for z_, w, d, y_ in ((0.0, 0.0085, 0.0012, 0.0), (0.012, 0.0098, 0.0014, 0.001), (0.026, 0.0070, 0.0016, 0.003), (0.042, 0.0034, 0.0016, 0.004), (0.080, 0.0034, 0.0016, 0.002), (0.130, 0.0060, 0.0014, 0.0), (0.150, 0.0056, 0.0012, 0.0), (0.156, 0.0010, 0.0006, 0.0))], m["ra_steel"], f)
        self.fobs = [o for o in fam(f) if o.type != "EMPTY"]
        # his glass, with nothing in it but water
        g = self.gl = H.empty("rk_gl")
        VI.BS.glass_(m, g, (0, 0, 0), 0.034, 0.105)
        o = lathe("rk_wt", [(0.0001, 0.008), (0.0265, 0.008), (0.0315, 0.070), (0.0001, 0.070)], m["glass_"], g, (0, 0, 0), 36)
        del o
        self.gobs = [o for o in fam(g) if o.type != "EMPTY"]
        self.v = None
        self.set()

    def set(self, on=False, fork=None, glass=None):
        if on != self.v:
            show(self.obs, on)
            self.v = on
        show(self.fobs, on and fork is not None), show(self.gobs, on and glass is not None)
        self.fork.matrix_basis = FAR if fork is None else fork
        self.gl.matrix_basis = FAR if glass is None else glass


# ---------------------------------------------------------------- the people
def me_(m, name="rat", k=0.80):
    """Me: straight brown hair, turquoise pyjamas, and all of my teeth."""
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, "boy", iris, False)
    try:
        p = VI._kid(m, name, k, "bz_sk", "bz_hd", "bz_nl", "bz_iris", "bz_hair", "ra_pyj", "ra_pyjd", "ra_pyj", False)
    finally:
        VI.VA.Head = real
    VI._dress(p, m, "ra_pyj", BC.PYJ, "ra_pyjd", 0.0, 0.0, 1.05)
    lathe(name + "_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["ra_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball(name + "_bt", 0.0085, m["ra_btn"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    import ginkgo as GK
    GK.cuffs(p, m, "ra_pyjd")
    SK.benchlegs(p, m, "ra_pyj")
    HC.kneel(p, m, "ra_pyj", "ra_pyjd")
    p.grin = Grin(m, p.h.head, name + "_g")
    return p


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd"], nnail=m["bz_nl"], pyj=m["ra_pyj"], pyja=m["ra_pyj"], band_=m["ra_pyjd"]), s)


def opa_(m):
    """Grandpa: a moss-green cardigan, white hair, and at the moment no teeth."""
    p = BZL.man(m, "op104", 1.00, (0.480, 0.300, 0.220), "ra_card1", "ra_card2", "bz_grey", "gramps", (((0.0, -0.105, -0.052), (0, 0.0075, 0.0), 0.022), ((0.052, -0.055, -0.045), (-0.004, 0.003, 0.0), 0.026), ((-0.052, -0.055, -0.045), (0.004, 0.003, 0.0), 0.026)), 5)
    BZL.nohat(p)
    TG.manhair(p, m, "bz_grey", 4, 1, 5200, 0.30)
    for nm in [o.name for o in fam(p.h.head) if "_teeth" in o.name]:
        bpy.data.objects.remove(bpy.data.objects[nm])
    return p


def pad(m):
    """A small pillow for a front wheel. Its middle at the origin."""
    o = SA.BY_ball("ra_pad", 1.0, m["ra_sheet"], None, 32, 20)
    V_ = np.zeros(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", V_)
    V_ = V_.reshape(-1, 3)
    V_ = np.sign(V_) * np.abs(V_) ** np.array((0.62, 0.62, 1.0)) * np.array((0.21, 0.15, 0.052))
    V_[:, 2] -= 0.030 * np.exp(-(V_[:, 0] / 0.05) ** 2) * (V_[:, 2] > 0)                                   # the wheel lies in it
    o.data.vertices.foreach_set("co", V_.astype(np.float32).ravel())
    o.data.update()
    return o

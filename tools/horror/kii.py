"""An old hill in Tokyo at night: a moat with a railing and a willow on one side, a long white wall with a roof of tiles on the other, few lamps.
A woman in a wisteria kimono who wipes her face away with her sleeve, an old man with a noodle cart who does it with a towel, a phone, and that towel."""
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
import car as K
import detail as D
import eire as E
import fuyu as F
import hag as H
import hunan as HU
import iwate as J
import machi as MA
import qilou as QL
import rider as R
import station as Q
import timber as TI
import village as V

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
ASSETS = Path(__file__).resolve().parents[2] / "assets"
SOBA = str(ASSETS / "fonts/NotoSansTC-Black-soba.otf")
bx, lathe, show, fam, ease = QL.bx, QL.lathe, QL.show, QL.fam, QL.ease
SLOPE, WATER = 0.070, -4.3
LAMPS = (2.6, 15.5, 29.0)                                       # street lamps, along the hill
LADY = (-2.18, 8.3)                                             # where she stands
CART = (0.55, 41.0)                                             # the noodle cart (front of its counter)
HX = 80.0                                                       # home
SHELF = (HX + 1.02, 1.00, 0.92)                                 # where the phone leans


def up(y):
    return SLOPE * y


def mats():
    m = F.mats()
    m.update(TI.mats())
    g, n = Q.gloss, D.mat
    m.update(
        road=g(n("k_road", (0.040, 0.045, 0.046), 0.24, (0.022, 0.026, 0.027), 26, 0.20), 0.22, 0.6), walk=g(n("k_walk", (0.135, 0.145, 0.138), 0.45, (0.090, 0.100, 0.096), 5, 0.25), 0.40), kerb=n("k_kerb", (0.230, 0.240, 0.225), 0.8, (0.150, 0.160, 0.150), 7, 0.3),
        paint=n("k_paint", (0.55, 0.55, 0.50), 0.6, (0.28, 0.29, 0.27), 30, 0.3), stonep=n("k_stonep", (0.300, 0.300, 0.270), 0.95, (0.180, 0.190, 0.168), 9, 0.5), rail=g(n("k_rail", (0.050, 0.085, 0.072), 0.4, (0.034, 0.060, 0.050), 12, 0.2), 0.38, 0.6),
        plaster=n("k_plaster", (0.640, 0.640, 0.580), 0.95, (0.500, 0.510, 0.455), 1.6, 0.12, (0.0, 0.5, (0.30, 0.31, 0.26))), base=n("k_base", (0.180, 0.185, 0.170), 0.9, (0.095, 0.102, 0.092), 3.2, 0.6), beamk=n("k_beam", (0.050, 0.036, 0.028), 0.8, (0.028, 0.020, 0.016), 14, 0.4),
        tile=g(n("k_tile", (0.085, 0.100, 0.108), 0.35, (0.048, 0.058, 0.064), 6, 0.2), 0.32, 0.6), bank=n("k_bank", (0.050, 0.085, 0.036), 0.98, (0.026, 0.046, 0.020), 1.4, 0.6), blade_=n("k_blade", (0.075, 0.135, 0.048), 0.7, (0.040, 0.080, 0.028), 3, 0.1),
        wleaf=n("k_wleaf", (0.130, 0.205, 0.075), 0.55, (0.075, 0.130, 0.045), 3, 0.1), wbark=n("k_wbark", (0.095, 0.080, 0.062), 0.95, (0.045, 0.038, 0.030), 11, 0.9), leaf=n("k_leaf", (0.030, 0.060, 0.034), 0.7, (0.016, 0.034, 0.020), 3, 0.1), farwall=n("k_far", (0.060, 0.074, 0.068), 0.95, (0.028, 0.036, 0.034), 0.9, 0.5), city=n("k_city", (0.016, 0.022, 0.026), 0.9),
        # she
        wist=J.cloth("k_wist", (0.330, 0.250, 0.470), (0.255, 0.185, 0.385), "dots", (0.780, 0.740, 0.860), 9, 2.1), obiw=n("k_obiw", (0.620, 0.480, 0.240), 0.8, (0.470, 0.345, 0.150), 44, 0.4),
        # the cart and its owner
        wood=E._straw("k_wood", (0.260, 0.140, 0.066), (0.130, 0.064, 0.030), (26.0, 1.6, 26.0)), woodx=E._straw("k_woodx", (0.300, 0.165, 0.080), (0.150, 0.078, 0.036), (1.6, 26.0, 26.0)), woodz=E._straw("k_woodz", (0.215, 0.115, 0.056), (0.110, 0.055, 0.027), (26.0, 26.0, 1.6)),
        noren=n("k_noren", (0.520, 0.045, 0.030), 0.95, (0.400, 0.028, 0.020), 60, 0.3), letter=n("k_letter", (0.86, 0.82, 0.72), 0.95), bowl=g(n("k_bowl", (0.520, 0.500, 0.430), 0.25, (0.420, 0.400, 0.340), 12, 0.1), 0.24), bowlb=g(n("k_bowlb", (0.040, 0.085, 0.190), 0.25), 0.25), steelk=g(n("k_steelk", (0.36, 0.37, 0.36), 0.32, (0.24, 0.25, 0.24), 20, 0.05), 0.30, 0.6),
        happi=n("k_happi", (0.052, 0.078, 0.170), 0.95, (0.036, 0.055, 0.125), 80, 0.35), slackk=n("k_slackk", (0.050, 0.050, 0.055), 0.95, (0.034, 0.034, 0.038), 40, 0.2), greyh=n("k_greyh", (0.360, 0.355, 0.340), 0.6, (0.240, 0.235, 0.225), 90), sobaskin=n("k_sobaskin", (0.600, 0.415, 0.300), 0.50, (0.520, 0.335, 0.235), 46, 0.14),
        # me
        meskin=n("k_me", (0.655, 0.460, 0.350), 0.5, (0.575, 0.380, 0.280), 60, 0.15), blackh=g(n("k_blackh", (0.014, 0.011, 0.010), 0.4), 0.4, 0.6), jacket=n("k_jacket", (0.085, 0.100, 0.115), 0.95, (0.058, 0.070, 0.082), 70, 0.4), menail=g(n("k_nail", (0.66, 0.48, 0.40), 0.3), 0.3),
        # the phone, the towel, home
        slab=g(n("k_slab", (0.012, 0.014, 0.017), 0.22), 0.20, 0.7), hallw=n("k_hallw", (0.420, 0.410, 0.360), 0.92, (0.350, 0.340, 0.295), 1.8, 0.06), hfloor=E._straw("k_hfloor", (0.270, 0.165, 0.090), (0.170, 0.098, 0.050), (24.0, 1.4, 24.0)), hdoor_=g(n("k_hdoor", (0.110, 0.160, 0.155), 0.42, (0.085, 0.128, 0.124), 5, 0.06), 0.40, 0.5), chrome=g(n("k_chrome", (0.42, 0.43, 0.42), 0.25, (0.32, 0.33, 0.32), 30, 0.03), 0.22, 0.8),
        towelc=n("k_towelc", (0.72, 0.71, 0.66), 0.95, (0.56, 0.56, 0.52), 60, 0.4), shelfk=E._straw("k_shelf", (0.360, 0.220, 0.120), (0.230, 0.132, 0.068), (26.0, 1.6, 26.0)))
    m["towelm"], m["towelb"] = waffle("k_towel", (0.80, 0.79, 0.74)), waffle("k_towelb", (0.090, 0.180, 0.400))
    for k, c, s in (("lampk", (0.80, 1.0, 0.86), 6.0), ("redlan", (1.0, 0.060, 0.022), 1.15), ("bulbw", (1.0, 0.72, 0.38), 9.0), ("winw", (1.0, 0.72, 0.40), 0.9), ("wing", (0.62, 0.90, 0.80), 0.7), ("shadew", (1.0, 0.74, 0.44), 1.6)):
        m[k], m[k + "k"] = V.emit("k_" + k, c, s)
    w = m["water"] = D.mat("k_water", (0.006, 0.014, 0.014), 0.10, (0.004, 0.010, 0.010), 0.5, 0.05)
    Q.gloss(w, 0.06, 1.0)
    return m


def waffle(name, col):
    """Cotton with a waffle weave, tied to the cloth (UV)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.95, 0.1
    uv, sp = N("ShaderNodeUVMap"), N("ShaderNodeSeparateXYZ")
    L(uv.outputs[0], sp.inputs[0])
    sn = []
    for ax, f in (("X", 230.0), ("Y", 230.0)):
        q, s = N("ShaderNodeMath"), N("ShaderNodeMath")
        q.operation, q.inputs[1].default_value, s.operation = "MULTIPLY", f, "SINE"
        L(sp.outputs[ax], q.inputs[0]), L(q.outputs[0], s.inputs[0])
        sn.append(s)
    mu, mr, mx, bp = N("ShaderNodeMath"), N("ShaderNodeMapRange"), N("ShaderNodeMix"), N("ShaderNodeBump")
    mu.operation = "MAXIMUM"
    L(sn[0].outputs[0], mu.inputs[0]), L(sn[1].outputs[0], mu.inputs[1]), L(mu.outputs[0], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.6, 1.0
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*[c * 0.74 for c in col], 1), (*col, 1)
    L(mr.outputs[0], mx.inputs["Factor"]), L(mx.outputs["Result"], b.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.0012
    L(mr.outputs[0], bp.inputs["Height"]), L(bp.outputs[0], b.inputs["Normal"])
    return m


# ---------------------------------------------------------------- heads that can be wiped
EYES = ("h_eye", "h_gaze", "h_iris", "h_pupil", "h_lid", "h_kohl", "w_eye", "w_gaze", "w_iris", "w_pupil", "w_lid", "w_kohl")


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Blank:
    """The face of one of our people, and how it goes. set(line): everything above that height (the head is a ball of radius 1) is smooth as an egg. None: a whole face."""

    def __init__(self, g):
        hd = g.head
        fc = self.face = next(o for o in hd.children if o.name.startswith("h_face"))
        me = fc.data
        n = len(me.vertices)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=120, radius=1)
        q = np.array([tuple(v.co) for v in bm.verts])
        bm.free()
        k = 1 - 0.27 * np.maximum(0, -q[:, 2]) ** 1.6
        egg = np.stack([q[:, 0] * k, q[:, 1] * k * np.where(q[:, 1] < 0, 0.985, 1), q[:, 2]], 1)
        co = np.empty(3 * n, np.float32)
        me.shape_keys.key_blocks[0].data.foreach_get("co", co)
        self.base, self.d, self.z = co.reshape(n, 3).copy(), None, egg[:, 2]
        self.d = egg - self.base
        self.k = fc.shape_key_add(name="egg")
        self.k.value = 1.0
        nt = me.materials[0].node_tree                          # the painted shadows go too
        mu = next(x for x in nt.nodes if x.type == "MIX" and x.data_type == "RGBA" and x.blend_type == "MULTIPLY" and x.outputs["Result"].is_linked and any(ln.to_node.type == "BSDF_PRINCIPLED" for ln in x.outputs["Result"].links))
        src = mu.inputs["B"].links[0].from_socket
        tc, sp, mr, mx = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.inputs["B"].default_value = "RGBA", (1, 1, 1, 1)
        nt.links.new(tc.outputs["Object"], sp.inputs[0]), nt.links.new(sp.outputs["Z"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], mx.inputs["Factor"]), nt.links.new(src, mx.inputs["A"]), nt.links.new(mx.outputs["Result"], mu.inputs["B"])
        self.lo, self.hi = mr.inputs["From Min"], mr.inputs["From Max"]
        self.eyes = [o for o in hd.children_recursive if o.name.startswith(EYES) and o.type != "EMPTY"]
        self.brow = [o for o in hd.children_recursive if o.name.startswith(("h_brow", "k_brow"))]
        self.mouth = [o for o in hd.children_recursive if o.name.startswith("h_mouth")]
        self.last = 0
        self.set(None)

    def set(self, line=None):
        ln = 9.0 if line is None else line
        if ln != self.last:
            self.last = ln
            w = smooth((self.z - ln) / 0.12 + 0.5)[:, None]
            self.k.data.foreach_set("co", (self.base + self.d * w).astype(np.float32).ravel())
            self.face.data.shape_keys.update_tag(), self.face.data.update_tag()
            self.lo.default_value, self.hi.default_value = ln - 0.05, ln + 0.05
        show(self.eyes, ln > 0.10), show(self.brow, ln > 0.36), show(self.mouth, ln > -0.44)
        if ln < -0.20:                                          # it does not smile either
            for q in self.face.data.shape_keys.key_blocks[1:]:
                if q.name != "egg":
                    q.value = 0.0


def brows(head, hc, m, seed=3, thick=1.0, n=420):
    """Eyebrows, hair by hair, on the face that is there."""
    bpy.context.view_layer.update()
    fc = next(o for o in head.children if o.name.startswith("h_face"))
    r = np.random.default_rng(seed)
    P = []
    for i in range(n):
        s = -1 if i % 2 else 1
        u = r.random()
        x, z = s * (0.145 + 0.47 * u), 0.275 + 0.085 * math.sin(PI * min(1, u * 0.85 + 0.12)) - 0.050 * u + r.normal() * 0.020 * thick * (1 - 0.55 * u)
        hit, p, nr, _ = fc.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
        if not hit:
            continue
        p, nr = np.array(fc.matrix_local @ p), np.array(nr) / np.linalg.norm(nr)
        d = np.array((s * 1.0, 0.25 * u, 0.42 - 0.75 * u)) + r.normal(size=3) * 0.18
        d /= np.linalg.norm(d)
        t = np.linspace(0, 1, 5)[:, None]
        P.append(p + nr * 0.0008 + d * 0.0125 * t + nr * 0.0022 * np.sin(PI * t * 0.8))
    return E.ribbons("k_brow", np.array(P), 0.00075 * thick * (1 - 0.6 * np.linspace(0, 1, 5)), m, head)


def groom(g, m, hair="blackh", seed=6, L=(0.012, 0.024), n=11000, thick=1.0):
    """One of the men from the woods, washed, combed, without his cap."""
    for o in [q for q in g.head.children_recursive if q.name.startswith(("l_cap", "l_visor", "l_beard", "h_brow"))]:
        bpy.data.objects.remove(o)
    J.crop("k_crop", g.head, g.hc, m[hair], n, L, seed)
    brows(g.head, g.hc, m[hair], seed, thick)
    g.jaw, g.msm, g.mop = Q.speech(g.head, g.hc)
    return g


class Man(TI.Logger):
    def look(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
        super().look(yaw, pitch, lids, mouth)
        if hasattr(self, "jaw"):
            self.jaw.value = self.mop.value = jaw
            self.msm.value = mouth


def soba(m):
    """The old man behind the counter: a blue work coat, a twisted towel round his head."""
    q = dict(m, skinm=m["sobaskin"], old=m["sobaskin"], wool1=m["happi"], pants=m["slackk"], boot=m["dark"], band=m["happi"], nail=m["menail"])
    g = groom(Man(q, "so", 1.00, "wool1", "pants", "cap", "happi", "greyh", 0.0, 37, 9000), q, "greyh", 8, (0.007, 0.013), 9000, 1.5)
    hc = g.hc
    rows = []                                                   # the headband, twisted
    for i in range(97):
        a = 2 * PI * i / 96
        c = hc + Vector((S(a) * 0.0905, -C(a) * 0.1130 + 0.004, 0.066 + 0.012 * C(a)))
        nr = Vector((S(a), -C(a), 0))
        rows.append([c + nr * (C(b) * 0.0125 * (1 + 0.20 * S(2 * b + 12 * a))) + Vector((0, 0, S(b) * 0.0135 * (1 + 0.20 * S(2 * b + 12 * a)))) for b in [2 * PI * j / 14 for j in range(14)]])
    D.loft("k_band", rows, m["towelc"], g.head, cap=False)
    for s in (-1, 1):                                           # its knot, over the ear
        D.loft("k_bandk", [[hc + Vector((0.098 + 0.040 * u, -0.030 + 0.012 * C(a) * w, 0.080 + s * 0.030 * u + 0.012 * S(a) * w)) for a in [2 * PI * j / 12 for j in range(12)]] for u, w in ((0.0, 0.6), (0.3, 1.0), (0.7, 1.1), (1.0, 0.8))], m["towelc"], g.head)
    g.blank = Blank(g)
    return g


def me(m):
    """The one who holds the phone."""
    q = dict(m, skinm=m["meskin"], old=m["meskin"], skin=m["meskin"], wool1=m["jacket"], pants=m["slackk"], boot=m["dark"], band=m["dark"], nail=m["menail"])
    g = groom(Man(q, "me", 1.04, "wool1", "pants", "cap", "jacket", "blackh", 0.0, 41, 9000), q, "blackh", 12, (0.010, 0.019), 15000)
    g.blank = Blank(g)
    return g


class Lady(F.Yuki):
    """A wisteria kimono, her hair up, one sleeve so long that it hides her face. The sleeve hangs from her right forearm."""
    NX, NY = 34, 40

    def __init__(self, m):
        super().__init__(dict(m, flakes=m["wist"], obi=m["obiw"]))
        self.m = dict(m, yskin=m["yskin"])
        self.blank = Blank(self)
        nx, ny = self.NX, self.NY
        me_ = bpy.data.meshes.new("yc_long")
        me_.from_pydata([(0, 0, -j * 0.01) if i % 2 else (0.01 * i, 0, -j * 0.01) for j in range(ny) for i in range(nx)], [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)])
        me_.materials.append(m["wist"])
        me_.polygons.foreach_set("use_smooth", np.ones(len(me_.polygons), bool))
        self.long_ = [bpy.data.objects.new("yc_long", me_), bpy.data.objects.new("yc_long2", me_.copy())]
        for o in self.long_:
            bpy.context.scene.collection.objects.link(o)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004

    def drape(self, i, t=0.0, over=0.11, drop=0.46, front=None):
        """The long part of sleeve i (0 her right): from the forearm straight down. Returns how far down her face lies open (height on the ball of radius 1)."""
        u, f = self.arms[i]
        M = f.matrix_world
        a, b = M @ Vector((0, 0, 0.02)), M @ Vector((0, 0, -self.A - over))
        nx, ny = self.NX, self.NY
        s, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
        ax = (b - a).normalized()
        side = Vector((0, 0, 1)).cross(ax)
        side = side.normalized() if side.length > 1e-3 else Vector((0, 1, 0))
        if front is not None and side.dot(front) < 0:
            side = -side
        P = np.array(a)[None, None] + (np.array(b) - np.array(a))[None, None] * s[..., None]
        P[..., 2] -= drop * v - 0.030 * (1 - v)
        w = 0.046 * np.cos(np.minimum(1, v * 9) * PI / 2) * 0 + 0.040 + (0.012 * np.sin(s * 9.0 + 1.3 * t) + 0.010 * np.sin(s * 17 + 2.0 + v * 2.0)) * np.minimum(1, v * 2.5)
        P += np.array(side)[None, None] * w[..., None]
        o = self.long_[i]
        o.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel())
        o.data.update()
        show([o], True)
        F = (self.head.matrix_world @ tr(self.hc)).inverted()   # its upper edge, seen from the face: the lower of its two ends counts
        pa, pb = F @ a, F @ b
        z = [pa.z + (pb.z - pa.z) * min(1.0, max(0.0, (x - pa.x) / ((pb.x - pa.x) or 1e-6))) for x in (-0.07, 0.07)]
        return min(z) / 0.122

    def wipe(self, q, at, face, t=0.0, blank=True, nod=0.05, turn=0.0, lids=0.8, gaze=4.0, sway=(0.0, 0.0), lean=0.0):
        """q: 0 the sleeve hides the whole face .. 1 it is below the chin, and what it has passed is gone (blank)."""
        self.stand(at, face, lean, nod, turn, sway=sway)
        G = self.M
        R3 = G.to_3x3()
        z = 1.335 + 0.114 + 0.075 - 0.305 * q
        w = G @ Vector((0.045 + 0.012 * S(t * 2.1), -0.205 - 0.020 * S(PI * min(1, max(0, q))), z))
        h = B.grip(w, R3 @ Vector((1.0, -0.06, 0.10 - 0.05 * q)), R3 @ Vector((0.0, 1.0, 0.0)))
        self.stand(at, face, lean, nod, turn, hands=(h, None), hint=(0.95, 0.40, 0.20 - 0.95 * min(1.0, q)), sway=sway)
        self.hands[0].set((0.62, 0.66, 0.70, 0.74), 0.35)
        self.look(0, gaze, lids)
        bpy.context.view_layer.update()
        top = self.drape(0, t, front=R3 @ Vector((0, -1, 0)))
        show([self.long_[1]], False)
        self.blank.set(top - 0.10 if blank else None)
        return top

    def gone(self):
        super().gone()
        show(getattr(self, "long_", []), False)


class Mask:
    """My face, on the towel: the same face, pressed nearly flat, its edge fading into the cloth. root: the cloth lies in its x-z plane, the face looks to -Y."""
    look_ = R.Girl.look

    def __init__(self, m):
        self.root = H.empty("k_mask")
        hd = self.head = H.empty("k_maskh", self.root)
        hc = self.hc = Vector((0, 0, 0))
        q = dict(m, hair=m["blackh"], skin=m["meskin"])
        have = set(bpy.data.objects)
        self.key = self.fac = None
        B.Woman.face(self, q, hc, m["meskin"])
        for o in [o for o in bpy.data.objects if o not in have]:
            if o.name.startswith(("w_bindi", "w_hairc", "w_part", "w_ring", "w_kohl", "w_brow")):
                bpy.data.objects.remove(o)
            elif o.name.startswith("w_"):
                o.name = "h_" + o.name[2:]
        brows(hd, hc, m["blackh"], 12)
        self.jaw, self.msm, self.mop = Q.speech(hd, hc)
        hd.scale = (1.0, 0.36, 1.0)
        fc = next(o for o in hd.children if o.name.startswith("h_face"))
        n = len(fc.data.vertices)
        for k in fc.data.shape_keys.key_blocks:                 # no back of the head
            co = np.empty(3 * n, np.float32)
            k.data.foreach_get("co", co)
            co = co.reshape(n, 3)
            co[:, 1] = np.where(co[:, 1] > 0, co[:, 1] * 0.08, co[:, 1])
            k.data.foreach_set("co", co.ravel())
        nt = fc.data.materials[0].node_tree
        bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
        src = bs.links[0].from_socket
        tc, sp, cb, ln, mr, mx = (nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "CombineXYZ", "VectorMath", "MapRange", "Mix"))
        ln.operation, mx.data_type, mr.interpolation_type = "LENGTH", "RGBA", "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.62, 0.93
        mx.inputs["B"].default_value = (0.70, 0.69, 0.645, 1)
        L = nt.links.new
        L(tc.outputs["Object"], sp.inputs[0]), L(sp.outputs["X"], cb.inputs["X"]), L(sp.outputs["Z"], cb.inputs["Z"]), L(cb.outputs[0], ln.inputs[0]), L(ln.outputs["Value"], mr.inputs["Value"]), L(mr.outputs[0], mx.inputs["Factor"]), L(src, mx.inputs["A"]), L(mx.outputs["Result"], bs)

    def look(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
        self.look_(yaw, pitch, lids, mouth)
        self.jaw.value = self.mop.value = jaw
        self.msm.value = mouth

    def parts(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]


class Towel:
    """A cotton towel, white with two blue stripes. It is a sheet of points: set(points (ny, nx, 3))."""

    def __init__(self, m, name="k_tow", nx=61, ny=85, w=0.30, h=0.42):
        self.nx, self.ny, self.w, self.h = nx, ny, w, h
        me_ = bpy.data.meshes.new(name)
        P = self.flat()
        me_.from_pydata(P.reshape(-1, 3).tolist(), [], [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(ny - 1) for i in range(nx - 1)])
        uv = me_.uv_layers.new(name="uv")
        for k, lp in enumerate(me_.loops):
            j, i = divmod(lp.vertex_index, nx)
            uv.data[k].uv = (i / (nx - 1) * w * 5, j / (ny - 1) * h * 5)
        me_.materials.append(m["towelm"]), me_.materials.append(m["towelb"])
        for p in me_.polygons:
            v = (p.index // (nx - 1)) / (ny - 1)
            p.material_index = int(0.045 < v < 0.075 or 0.090 < v < 0.102 or 0.925 < v < 0.955 or 0.898 < v < 0.910)
        me_.polygons.foreach_set("use_smooth", np.ones(len(me_.polygons), bool))
        o = self.o = bpy.data.objects.new(name, me_)
        bpy.context.scene.collection.objects.link(o)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0032
        o.modifiers["t"].offset = 0.0

    def flat(self):
        x, z = np.meshgrid(np.linspace(-self.w / 2, self.w / 2, self.nx), np.linspace(self.h / 2, -self.h / 2, self.ny))
        return np.stack([x, 0 * x, z], -1)

    def set(self, P=None, M=None):
        show([self.o], P is not None)
        if P is None:
            return
        self.o.matrix_world = M or Matrix()
        self.o.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel())
        self.o.data.update()

    def spread(self, u, t=0.0, face=1.0):
        """Drawn out sideways between two hands: u 0.2 a bunch of folds .. 1 flat, the face in it."""
        P = self.hang(t, 0.020 * u, face * ease(u, 0.55, 1.0))
        k = 1 - u
        x = P[..., 0].copy()
        P[..., 0] = x * u
        P[..., 1] += k * 0.040 * np.sin(x / self.w * 2 * PI * 5.5 + 0.6 * P[..., 2] / self.h)
        return P

    def hang(self, t=0.0, sag=0.020, face=0.0, seed=1.0):
        """Held by its two upper corners. face: 1 leaves room for the face in the middle, a little lower than the middle of the sheet."""
        P = self.flat()
        x, z = P[..., 0], P[..., 2]
        u, v = x / (self.w / 2), (self.h / 2 - z) / self.h
        P[..., 2] = z - sag * (1 - u ** 2) * (1 - 0.6 * v)
        y = 0.010 * np.sin(u * 5.2 + seed + 0.8 * np.sin(1.4 * t)) * (0.25 + v) + 0.006 * np.sin(u * 9 + 2.1 * v + seed) * v
        rr = np.sqrt((x / 0.086) ** 2 + ((P[..., 2]) / 0.126) ** 2)
        near = 1 - smooth((rr - 0.92) / 0.75)
        y = y * (1 - face * near) - face * 0.010 * near + face * 0.018 * (1 - smooth((rr - 0.52) / 0.34))
        P[..., 1] = y
        return P


class Roll:
    """The towel as he hands it over: rolled up, hot. It lies along X."""

    def __init__(self, m, name="k_roll"):
        r = self.root = H.empty(name)
        L = 0.160
        ring = lambda x, q, sq=1.0: [(x + 0.0015 * noise.noise((C(a) * 2, S(a) * 2, x * 60)), C(a) * q * (1 + 0.05 * noise.noise((C(a) * 1.5, S(a) * 1.5, x * 25))), S(a) * q * 0.88 * sq) for a in [2 * PI * i / 40 for i in range(40)]]    # noqa: E731
        D.loft("k_rollb", [ring(-L / 2 + 0.004, 0.004), ring(-L / 2 + 0.002, 0.012), ring(-L / 2, 0.019)] + [ring(-L / 2 + 0.003 + (L - 0.006) * k / 30, 0.0225 + 0.0008 * S(k * 1.9)) for k in range(31)] + [ring(L / 2, 0.019), ring(L / 2 - 0.002, 0.012), ring(L / 2 - 0.004, 0.004)], m["towelc"], r)
        for x, w in ((-0.052, 0.008), (-0.038, 0.004), (0.052, 0.008), (0.038, 0.004)):
            D.loft("k_rollr", [ring(x - w / 2, 0.0236), ring(x + w / 2, 0.0236)], m["towelb"], r, cap=False)
        D.tube("k_rollf", [Vector((x, -0.0215, 0.0085 + 0.001 * S(x * 90))) for x in np.linspace(-L / 2 + 0.004, L / 2 - 0.004, 9)], 0.0024, m["towelc"], r)

    def set(self, M=None):
        self.root.matrix_world = M or FAR


class Phone:
    """72 x 153 mm, its screen looks to -Y. show(name): scan, scan2, no, ok, ok2 or None (dark)."""
    W, H_ = 0.0720, 0.1530

    def __init__(self, m, name="k_ph"):
        r = self.root = H.empty(name)
        W, h = self.W, self.H_
        rr = lambda w, hh, q, y, n=9: [(sx * (w / 2 - q) + q * C(a), y, sz * (hh / 2 - q) + q * S(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)) for a in [a0 + PI / 2 * i / n for i in range(n + 1)]]    # noqa: E731
        D.loft("k_slab", [rr(W - 0.004, h - 0.004, 0.009, -0.0040), rr(W - 0.0008, h - 0.0008, 0.0106, -0.0036), rr(W, h, 0.011, -0.0022), rr(W, h, 0.011, 0.0022), rr(W - 0.0008, h - 0.0008, 0.0106, 0.0036), rr(W - 0.004, h - 0.004, 0.009, 0.0040)], m["slab"], r)
        for x, z in ((-0.020, 0.058), (-0.020, 0.038)):
            D.loft("k_lensr", [[(x + C(a) * q, y, z + S(a) * q) for a in [2 * PI * i / 24 for i in range(24)]] for y, q in ((0.0040, 0.0080), (0.0058, 0.0078), (0.0060, 0.0060), (0.0052, 0.0055))], m["slab"], r)
        self.s, self.k = {}, {}
        pts = rr(W - 0.0044, h - 0.0044, 0.0088, -0.0042)
        for k in ("scan", "scan2", "no", "ok", "ok2"):
            me_ = bpy.data.meshes.new("k_scr")
            me_.from_pydata(pts, [], [tuple(range(len(pts)))])
            uv = me_.uv_layers.new(name="uv")
            for q, lp in zip(uv.data, me_.loops):
                p = pts[lp.vertex_index]
                q.uv = (p[0] / (W - 0.0044) + 0.5, p[2] / (h - 0.0044) + 0.5)
            mt = bpy.data.materials.new("k_scr_" + k)
            mt.use_nodes = True
            nt = mt.node_tree
            b, tx = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexImage")
            tx.image = bpy.data.images.load(str(ASSETS / f"horror/ph_{k}.jpg"), check_existing=True)
            b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.004, 0.005, 0.006, 1), 0.12
            nt.links.new(tx.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 1.0
            me_.materials.append(mt)
            o = bpy.data.objects.new("k_scr", me_)
            o.parent = r
            bpy.context.scene.collection.objects.link(o)
            self.s[k], self.k[k] = o, b.inputs["Emission Strength"]

    def set(self, M=None, on=None, k=1.0):
        self.root.matrix_world = M or FAR
        for n, o in self.s.items():
            show([o], n == on)
            self.k[n].default_value = k


# ---------------------------------------------------------------- the hill
def willow(m, rng, at, h=5.6, n=330, seed=3, low=1.35):
    r = H.empty("k_willow", None, at)
    P = np.random.default_rng(seed)
    D.loft("k_trunk", [[(x + C(a) * q * (1 + 0.16 * noise.noise((C(a) * 1.6, S(a) * 1.6, z))), y + S(a) * q * (1 + 0.16 * noise.noise((C(a) * 1.6 + 4, S(a) * 1.6, z))), z) for a in [2 * PI * i / 30 for i in range(30)]]
                       for z, x, y, q in ((-0.5, 0.0, 0.0, 0.36), (0.0, 0.0, 0.0, 0.27), (0.5, -0.02, 0.0, 0.215), (1.4, -0.12, 0.03, 0.19), (2.4, -0.22, 0.10, 0.165), (3.2, -0.20, 0.16, 0.14), (3.9, -0.10, 0.18, 0.10))], m["wbark"], r)
    ends = []
    for k in range(11):
        a = 2 * PI * k / 11 + rng.uniform(-0.2, 0.2)
        ln = rng.uniform(1.0, 2.1)
        p = [Vector((-0.18, 0.13, 3.0 + 0.08 * k)), Vector((-0.18 + C(a) * ln * 0.35, 0.13 + S(a) * ln * 0.35, 4.3 + rng.uniform(0, 0.5))), Vector((-0.18 + C(a) * ln * 0.8, 0.13 + S(a) * ln * 0.8, h - 0.5 + rng.uniform(-0.3, 0.3))), Vector((-0.18 + C(a) * ln, 0.13 + S(a) * ln, h - 0.8))]
        D.tube("k_limb", p, 0.040, m["wbark"], r)
        q = D.bez(p, 20)
        ends += q[5:]
    vv, ff, lines = [], [], []
    for _ in range(n):
        c = ends[P.integers(len(ends))]
        c = Vector((c.x + P.normal() * 0.18, c.y + P.normal() * 0.18, c.z))
        L = min(c.z - low + P.uniform(-0.3, 0.9), P.uniform(0.9, 4.2))
        dx, dy = (c.x + 0.18) * 0.16, (c.y - 0.13) * 0.16
        pts = [Vector((c.x + dx * math.sqrt(u) + 0.02 * S(u * 6 + c.x * 9), c.y + dy * math.sqrt(u) + 0.02 * S(u * 5 + c.y * 9), c.z + 0.10 * S(PI * min(1, u * 5)) - L * u)) for u in np.linspace(0, 1, 9)]
        lines.append(pts)
        for u in np.arange(0.05, 1.0, 0.045 / max(0.6, L) * 1.6):
            j = min(7, int(u * 8))
            p = pts[j].lerp(pts[j + 1], u * 8 - j)
            a = P.uniform(0, 2 * PI)
            d, w = Vector((C(a) * 0.45, S(a) * 0.45, -1)).normalized(), Vector((-S(a), C(a), 0))
            l_, i = P.uniform(0.075, 0.120), len(vv)
            vv += [p, p + d * l_ * 0.45 + w * 0.0085, p + d * l_, p + d * l_ * 0.45 - w * 0.0085]
            ff.append((i, i + 1, i + 2, i + 3))
    E.solid("k_wleaf", np.array([tuple(p) for p in vv]), ff, m["wleaf"], r, False)
    E.tubes("k_wline", lines, 0.0022, m["wbark"], r)
    return r


class Hill:
    def __init__(self, m, rng):
        have = set(bpy.data.objects)
        Y0, Y1 = -14.0, 62.0
        nz = lambda X, Y: 0.010 * V.nz(X.ravel(), Y.ravel(), 0.6, 3.0).reshape(X.shape) + 0.003 * V.nz(X.ravel(), Y.ravel(), 3.0, 5.0).reshape(X.shape)    # noqa: E731

        def strip(name, x0, x1, nx, ny, mt, dz=0.0, y0=Y0, y1=Y1, rough=1.0):
            def f(u, v):
                X, Y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
                return X, Y, SLOPE * Y + dz + rough * nz(X, Y)
            return V.grid(name, nx, ny, f, mt)
        strip("k_road", -1.72, 2.30, 26, 400, m["road"])
        for k in range(26):                                     # a white line along the edge, worn
            strip("k_line", -1.50, -1.38, 3, 14, m["paint"], 0.004, Y0 + 3 * k, Y0 + 3 * k + 2.7 + rng.uniform(-0.2, 0.2))
        strip("k_walk", -2.86, -1.86, 8, 300, m["walk"], 0.11, rough=0.4)
        for k in range(int((Y1 - Y0) / 1.0)):
            y = Y0 + 0.5 + k
            bx("k_kerb", (-1.79, y, up(y) + 0.045), (0.15, 0.985, 0.17), m["kerb"], None, 0.014, (math.atan(SLOPE), 0, 0))
        # the railing: low stone posts, two rails
        n = int((Y1 - Y0) / 1.9)
        for k in range(n):
            y = Y0 + 1.9 * k
            bx("k_post", (-2.98, y, up(y) + 0.50), (0.20, 0.20, 1.06), m["stonep"], None, 0.022), bx("k_postc", (-2.98, y, up(y) + 1.05), (0.25, 0.25, 0.07), m["stonep"], None, 0.026)
        for z in (0.42, 0.84):
            D.tube("k_rail", [Vector((-2.98, y, up(y) + z)) for y in np.linspace(Y0, Y1, 9)], 0.030, m["rail"], None)
        # the bank down to the moat, the water, the other side
        P = np.random.default_rng(4)

        def bank(u, v):
            Y, a = Y0 - 6 + (Y1 - Y0 + 12) * v, u
            X = -3.12 - 6.2 * a
            top = SLOPE * Y - 0.02
            Z = top + (WATER - 0.5 - top) * (3 * a ** 2 - 2 * a ** 3)
            return X + 0.12 * V.nz(X.ravel(), Y.ravel(), 0.8, 7.0).reshape(X.shape), Y, Z + 0.10 * V.nz(X.ravel(), Y.ravel(), 1.1, 9.0).reshape(X.shape) * np.minimum(1, a * 6)
        g = V.grid("k_bank", 40, 160, bank, m["bank"])
        tf = [D.tuft(random.Random(k), m["blade_"], 12, 0.26, 0.5) for k in range(5)]
        for _ in range(1500):
            y = P.uniform(-6, 48)
            a = P.uniform(0.0, 0.62) ** 1.4
            q = bank(np.array([[a]]), np.array([[(y - Y0 + 6) / (Y1 - Y0 + 12)]]))
            D.put(tf[P.integers(5)], float(q[0][0, 0]), float(q[1][0, 0]), float(q[2][0, 0]) - 0.02, P.uniform(0.6, 1.3), P.uniform(0, 6.28))
        V.grid("k_water", 4, 4, lambda u, v: (-70 + 63.5 * u, -40 + 160 * v, WATER + 0 * u), m["water"])
        V.grid("k_far", 120, 24, lambda u, v: (-42.0 + 1.6 * v + 0.10 * V.nz((u * 900).ravel(), (v * 60).ravel(), 0.14, 3.0).reshape(u.shape), -50 + 190 * u, WATER - 0.4 + 6.4 * (1 - v)), m["farwall"])
        V.grid("k_fart", 60, 6, lambda u, v: (-41.5 - 40 * v, -50 + 190 * u, WATER + 5.9 + 1.0 * v), m["bank"])
        bs = [MA.bush(random.Random(20 + k), dict(m, leaf=m["leaf"]), 2600, 1.0) if False else MA.bush(random.Random(20 + k), m, 2400, (1.0, 1.0, 0.72)) for k in range(4)]
        big = []
        for me_ in bs:                                          # their leaves are small: a crown is many of them
            big.append(me_)
        for k in range(46):                                     # dark pines on the other side
            y = -45 + 4.0 * k + P.uniform(-1.2, 1.2)
            s = P.uniform(2.2, 4.2)
            for q in range(3):
                D.put(big[P.integers(4)], -45 - P.uniform(0, 5), y + P.uniform(-1, 1), WATER + 6.4 + s * 0.5 + q * s * 0.55, s * (1 - 0.22 * q), P.uniform(0, 6.28))
        for k in range(26):                                     # the city, far away, awake
            y, w, h, x = -60 + 9.0 * k + P.uniform(-3, 3), P.uniform(6, 11), P.uniform(12, 34), -110 - P.uniform(0, 40)
            bx("k_city", (x, y, h / 2 - 3), (8, w, h), m["city"], None, 0.0)
            vv, ff, vg, fg = [], [], [], []
            for i in range(int(w / 1.3)):
                for j in range(int(h / 1.9)):
                    if P.random() < 0.24:
                        a, b = (vv, ff) if P.random() < 0.6 else (vg, fg)
                        yy, zz, c = y - w / 2 + 0.8 + 1.3 * i, 1.0 + 1.9 * j, len(a)
                        a += [(x + 4.05, yy, zz), (x + 4.05, yy + 0.8, zz), (x + 4.05, yy + 0.8, zz + 1.0), (x + 4.05, yy, zz + 1.0)]
                        b.append((c, c + 1, c + 2, c + 3))
            for a, b, q in ((vv, ff, "winw"), (vg, fg, "wing")):
                if a:
                    E.solid("k_cityw", np.array(a), b, m[q], None, False)
        # the long wall: a foot of stone, white plaster, a small roof of tiles. It climbs in steps
        L = 6.0
        for k in range(13):
            y0 = Y0 + L * k
            y, z = y0 + L / 2, up(y0 + L / 2)
            z0 = z - 0.30
            bx("k_wbase", (2.72, y, z0 + 0.32), (0.62, L, 1.16), m["base"], None, 0.012)
            bx("k_wall", (2.72, y, z0 + 1.62), (0.44, L - 0.02, 1.60), m["plaster"], None, 0.006)
            for q in (0.0, 2.0, 4.0):
                bx("k_wpost", (2.49, y0 + q + 0.10, z0 + 1.62), (0.05, 0.15, 1.60), m["beamk"], None, 0.006)
            bx("k_wbeam", (2.49, y, z0 + 2.36), (0.07, L, 0.12), m["beamk"], None, 0.006)
            a = math.radians(27)
            for s in (1, -1):
                MA.tiled("k_tiles", L + 0.10, 0.60, m["tile"], None, tr((2.72, y, z0 + 2.74)) @ rot(-s * PI / 2, 4, "Z") @ rot(-a, 4, "X"))
            D.tube("k_ridge", [Vector((2.72, y - L / 2 - 0.05, z0 + 2.80)), Vector((2.72, y, z0 + 2.80)), Vector((2.72, y + L / 2 + 0.05, z0 + 2.80))], 0.075, m["tile"], None)
            for _ in range(3):                                  # the garden behind it
                s = P.uniform(1.3, 2.4)
                yy = y0 + P.uniform(0, L)
                for q in range(2):
                    D.put(big[P.integers(4)], 5.2 + P.uniform(-0.4, 2.2), yy + P.uniform(-0.6, 0.6), up(yy) + 2.5 + q * s * 0.6, s, P.uniform(0, 6.28))
        # lamps
        self.lamp = []
        for y in LAMPS:
            z = up(y) + 0.10
            lathe("k_lp", [(0.115, 0.0), (0.115, 0.10), (0.070, 0.16), (0.052, 0.60), (0.044, 3.10), (0.060, 3.16), (0.034, 3.22), (0.034, 3.34)], m["rail"], None, (-2.66, y, z), 28)
            lathe("k_lg", [(0.050, 3.34), (0.120, 3.42), (0.150, 3.58), (0.120, 3.74), (0.050, 3.80)], m["lampk"], None, (-2.66, y, z), 28)
            lathe("k_lc", [(0.150, 3.79), (0.155, 3.81), (0.090, 3.88), (0.020, 3.93)], m["rail"], None, (-2.66, y, z), 28)
            li = BZ.lamp("k_ll", "POINT", (0.74, 1.0, 0.84), 0.0, 0.14)
            li.location = (-2.48, y - 0.02, z + 3.52)
            self.lamp.append(li)
        willow(m, rng, (-3.95, 10.4, up(10.4) - 0.35))
        willow(m, random.Random(8), (-3.95, 22.5, up(22.5) - 0.35), seed=9, n=260)
        self.obs = [o for o in bpy.data.objects if o not in have]

    def set(self, on, e=(620, 620, 620)):
        show(self.obs, on)
        for li, q in zip(self.lamp, e):
            li.data.energy = q if on else 0.0


# ---------------------------------------------------------------- the noodle cart
class Cart:
    """Its counter is at y 0, the customer in front (-Y), the old man behind it at y 0.62. The counter top is at z 0.98."""

    def __init__(self, m, rng):
        r = self.root = H.empty("k_cart", None, (CART[0], CART[1], up(CART[1])))
        W = 1.90
        b = lambda n, c, s, mt, bv=0.006, rt=(0, 0, 0): bx(n, c, s, m[mt], r, bv, rt)    # noqa: E731
        for k in range(9):                                      # boards of the front
            b("k_cf", (0, 0.02 + 0.002 * (k % 2), 0.30 + 0.072 * k), (W, 0.030, 0.069), "woodx")
        b("k_cb", (0, 0.25, 0.60), (W - 0.04, 0.42, 0.68), "wood"), b("k_cb3", (0.47, 0.50, 0.60), (0.31, 0.17, 0.68), "wood"), b("k_ct", (0, 0.10, 0.965), (W + 0.16, 0.50, 0.040), "woodx", 0.010), b("k_ct2", (0, -0.09, 0.930), (W + 0.10, 0.05, 0.040), "wood")
        for s in (-1, 1):
            for y in (0.0, 0.92):
                b("k_cp", (s * (W / 2 - 0.02), y, 1.32), (0.060, 0.060, 1.50 + 0.9 * (y > 0.5) * 0), "woodz")
            b("k_cs", (s * (W / 2 - 0.02), 0.46, 0.62), (0.030, 0.90, 0.66), "wood")
            b("k_cr", (s * (W / 2 - 0.02), 0.46, 2.02), (0.050, 1.16, 0.070), "wood")
            wy = 0.46                                           # a big wheel on each side
            xw = s * (W / 2 + 0.075)
            D.loft("k_tyre", [[(xw + 0.022 * C(p), wy + (0.335 + 0.022 * S(p)) * C(a), 0.360 + (0.335 + 0.022 * S(p)) * S(a)) for p in [2 * PI * j / 12 for j in range(12)]] for a in [2 * PI * i / 48 for i in range(49)]], m["dark"], r, cap=False)
            for k in range(8):
                a = PI * k / 8
                b("k_spoke", (xw, wy, 0.360), (0.020, 0.64, 0.028), "woodz", 0.004, (a, 0, 0))
            o = b("k_hub", (xw, wy, 0.360), (0.10, 0.10, 0.10), "steelk", 0.02)
        b("k_ck", (0, 0.0, 2.02), (W + 0.10, 0.060, 0.080), "woodx"), b("k_ck2", (0, 0.92, 2.02), (W + 0.10, 0.060, 0.080), "woodx")
        a = math.radians(24)                                    # a roof of boards, with its ridge along x
        for s in (1, -1):
            for k in range(6):
                q = 0.060 + 0.135 * k
                b("k_roof", (0, 0.46 - s * q * C(a), 2.42 - q * S(a) + 0.006 * (k % 2)), (W + 0.50, 0.150, 0.022), "woodx", 0.004, (s * a, 0, 0))
        b("k_ridge", (0, 0.46, 2.440), (W + 0.54, 0.10, 0.045), "wood")
        for s in (-1, 1):
            E.solid("k_gab", np.array([(s * (W / 2), -0.02, 2.06), (s * (W / 2), 0.94, 2.06), (s * (W / 2), 0.46, 2.40)]), [(0, 1, 2)], m["wood"], r, False)
        # the short curtain with its two signs
        self.nor = []
        for k in range(4):
            x0, x1 = -W / 2 + 0.03 + k * (W - 0.06) / 4 + 0.006, -W / 2 + 0.03 + (k + 1) * (W - 0.06) / 4 - 0.006
            o = V.grid("k_noren", 26, 18, lambda u, v, x0=x0, x1=x1, k=k: (x0 + (x1 - x0) * u, -0.045 - 0.012 * np.sin(u * 8 + k * 2) * v - 0.015 * v, 2.005 - 0.40 * v + 0.006 * np.sin(u * 5 + k)), m["noren"])
            o.parent = r
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
            if k in (1, 2):
                K.text("k_let", "そば"[k - 1], 0.30, m["letter"], ((x0 + x1) / 2, -0.088, 1.795), (PI / 2, 0, 0), r, 0.0008, SOBA)
        D.tube("k_norod", [Vector((-W / 2 - 0.05, -0.042, 2.008)), Vector((0, -0.042, 2.008)), Vector((W / 2 + 0.05, -0.042, 2.008))], 0.012, m["bamboo"], r)
        # two red paper lanterns
        self.lan = []
        for s in (-1, 1):
            e = H.empty("k_lan", r, (s * (W / 2 + 0.17), -0.12, 1.98))
            rows = []
            for j in range(61):
                u = j / 60
                q = (0.055 + 0.095 * S(PI * (0.06 + 0.88 * u)) ** 0.55) * (1 + 0.020 * C(2 * PI * u * 15))
                rows.append([(C(p) * q, S(p) * q, -0.10 - 0.42 * u) for p in [2 * PI * i / 40 for i in range(40)]])
            D.loft("k_lanp", rows, m["redlan"], e)
            for z, h in ((-0.085, 0.040), (-0.540, 0.040)):
                lathe("k_lanc", [(0.060, z - h / 2), (0.066, z), (0.060, z + h / 2)], m["dark"], e, n=32)
            D.tube("k_lanh", [Vector((0, 0, -0.07)), Vector((0, 0.002, 0.0)), Vector((0, 0, 0.10))], 0.004, m["dark"], e)
            self.lan.append(e)
        b("k_arm", (0, -0.12, 2.085), (W + 0.50, 0.030, 0.030), "woodz")
        # on the counter: bowls, chopsticks, a bottle; behind it the pot
        def bowl(x, y, z, s=1.0):
            lathe("k_bowl", [(0.034 * s, 0.0), (0.036 * s, 0.010 * s), (0.030 * s, 0.014 * s), (0.056 * s, 0.028 * s), (0.078 * s, 0.056 * s), (0.086 * s, 0.084 * s), (0.083 * s, 0.084 * s), (0.074 * s, 0.056 * s), (0.050 * s, 0.032 * s), (0.004, 0.028 * s)], m["bowl"], r, (x, y, z), 40)
            lathe("k_bowls", [(0.0835 * s, 0.070 * s), (0.0862 * s, 0.078 * s)], m["bowlb"], r, (x, y, z), 40, False)
        for k in range(5):
            bowl(-0.66 + 0.004 * S(k * 4), 0.12, 0.985 + 0.036 * k)
        for k in range(3):
            bowl(-0.45 + 0.004 * S(k * 3), 0.16, 0.985 + 0.036 * k)
        lathe("k_cupc", [(0.030, 0.0), (0.034, 0.10), (0.031, 0.10), (0.028, 0.01)], m["bamboo"], r, (0.66, 0.02, 0.985), 24)
        for k in range(14):
            a_, q = 2 * PI * k / 14, 0.018
            D.tube("k_chop", [Vector((0.66 + C(a_) * q * 0.5, 0.02 + S(a_) * q * 0.5, 0.995)), Vector((0.66 + C(a_) * q, 0.02 + S(a_) * q, 1.08)), Vector((0.66 + C(a_) * q * 1.6, 0.02 + S(a_) * q * 1.6, 1.185 + 0.008 * S(k * 5)))], 0.0032, m["wood"], r)
        lathe("k_btl", [(0.026, 0.0), (0.028, 0.008), (0.028, 0.10), (0.012, 0.135), (0.011, 0.155), (0.014, 0.157), (0.014, 0.172), (0.002, 0.174)], m["cup"], r, (0.76, 0.05, 0.985), 28)
        lathe("k_pot", [(0.150, 0.0), (0.158, 0.02), (0.158, 0.26), (0.168, 0.262), (0.168, 0.274), (0.150, 0.274), (0.148, 0.20), (0.004, 0.20)], m["steelk"], r, (0.46, 0.44, 0.955), 44)
        lathe("k_soup", [(0.146, 0.215), (0.004, 0.216)], m["cup"], r, (0.46, 0.44, 0.955), 44)
        lathe("k_bulbs", [(0.012, 0.10), (0.014, 0.05), (0.075, 0.020), (0.110, -0.010), (0.106, -0.012), (0.070, 0.014), (0.004, 0.040)], m["steelk"], r, (0.05, 0.40, 1.99), 32)
        lathe("k_bulb", [(0.004, 0.028), (0.020, 0.015), (0.032, -0.022), (0.024, -0.052), (0.004, -0.062)], m["bulbw"], r, (0.05, 0.40, 1.985), 24)
        self.m = m
        self.pt = [BZ.lamp("k_cl", "POINT", (1.0, 0.80, 0.56), 0.0, 0.05), BZ.lamp("k_cl", "POINT", (1.0, 0.20, 0.09), 0.0, 0.12), BZ.lamp("k_cl", "POINT", (1.0, 0.20, 0.09), 0.0, 0.12)]
        self.pt[0].location = r.location + Vector((0.05, 0.36, 1.88))
        for p, s in zip(self.pt[1:], (-1, 1)):
            p.location = r.location + Vector((s * (W / 2 + 0.17), -0.42, 1.62))
        self.steam = E.Puffs("k_steam", 7, True)
        bpy.context.view_layer.update()
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def world(self, x, y, z):
        return self.root.location + Vector((x, y, z))

    def set(self, on, k=1.0, t=0.0, cam=None, red=1.0):
        """k: how bright its lamps burn. red: how much of the lanterns' light falls on things."""
        show(self.obs, on)
        for p, e in zip(self.pt, (46 if red > 0.5 else 11, 16 * red, 16 * red)):
            p.data.energy = e * k if on else 0.0
        if on:
            self.m["redlank"].inputs["Emission Strength"].default_value = 0.02 + 1.15 * k
            self.m["bulbwk"].inputs["Emission Strength"].default_value = 0.01 + 9.0 * k
        for i in range(7):
            u = (t * 0.22 + i / 7) % 1.0
            if not on or cam is None or k < 0.2:
                self.steam.set(i, (0, 0, -90), (0, 0, 0), 0.1, 0.0, (1, 1, 1), 0.0)
                continue
            p = self.world(0.46 + 0.05 * S(t + i * 2), 0.44 + 0.03 * C(t * 0.8 + i), 1.20 + 0.72 * u)
            self.steam.set(i, tuple(p), cam, 0.09 + 0.19 * u, 0.34 * S(PI * u) ** 0.8 * k, (0.62, 0.50, 0.36), 0.35 * t + i)


# ---------------------------------------------------------------- home
class Home:
    """A narrow hall. The door is at y 2.20, a shelf on the right wall at x HX+0.90..1.14; the phone leans there."""

    def __init__(self, m):
        have = set(bpy.data.objects)
        X = HX
        b = lambda n, c, s, mt, bv=0.004, rt=(0, 0, 0): bx(n, (X + c[0], c[1], c[2]), s, m[mt], None, bv, rt)    # noqa: E731
        for k in range(14):
            b("k_hf", (-1.05 + 0.165 * k, 0.2, -0.015), (0.163, 5.0, 0.03), "hfloor", 0.003)
        b("k_hw", (-1.19, 0.2, 1.25), (0.06, 5.0, 2.60), "hallw"), b("k_hw", (1.19, 0.2, 1.25), (0.06, 5.0, 2.60), "hallw"), b("k_hc", (0, 0.2, 2.50), (2.5, 5.0, 0.05), "hallw"), b("k_hw", (0, -2.3, 1.25), (2.5, 0.06, 2.6), "hallw")
        b("k_hw", (-0.86, 2.24, 1.25), (0.72, 0.08, 2.60), "hallw"), b("k_hw", (0.86, 2.24, 1.25), (0.72, 0.08, 2.60), "hallw"), b("k_hw", (0, 2.24, 2.28), (1.10, 0.08, 0.50), "hallw")
        b("k_hd", (0, 2.235, 1.01), (0.96, 0.05, 2.02), "hdoor_", 0.006)
        for s in (-1, 1):
            b("k_hj", (s * 0.51, 2.195, 1.03), (0.07, 0.05, 2.08), "chrome", 0.008), b("k_sk", (s * 1.150, 0.0, 0.05), (0.02, 4.4, 0.10), "shelfk")
        b("k_hj", (0, 2.195, 2.06), (1.09, 0.05, 0.07), "chrome", 0.008)
        for z in (0.55, 1.45):                                  # two pressed panels
            b("k_hp", (0, 2.206, z), (0.66, 0.010, 0.64), "hdoor_", 0.004)
        # handle, dead bolt with a thumb turn, a chain
        b("k_plate", (0.385, 2.203, 1.02), (0.060, 0.012, 0.26), "chrome", 0.004)
        D.tube("k_hand", [Vector((X + 0.385, 2.20, 0.985)), Vector((X + 0.385, 2.145, 0.985)), Vector((X + 0.372, 2.140, 0.985)), Vector((X + 0.260, 2.140, 0.985))], 0.0105, m["chrome"], None)
        lathe_ = lambda n, at, prof, mt: D.loft(n, [[(at[0] + C(a) * q, at[1] - d, at[2] + S(a) * q) for a in [2 * PI * i / 36 for i in range(36)]] for q, d in prof], m[mt], None)    # noqa: E731
        lathe_("k_bolt", (X + 0.385, 2.21, 1.235), ((0.036, 0.0), (0.036, 0.010), (0.031, 0.016), (0.004, 0.017)), "chrome")
        e = self.turn = H.empty("k_turn", None, (X + 0.385, 2.190, 1.235))
        bx("k_turnb", (0, -0.014, 0), (0.014, 0.024, 0.052), m["chrome"], e, 0.005)
        b("k_eye", (0, 2.207, 1.50), (0.030, 0.012, 0.030), "chrome", 0.012)
        # the shelf: a shoe cabinet with a lamp, a key bowl
        b("k_cab", (1.02, 0.75, 0.45), (0.28, 1.30, 0.90), "shelfk", 0.006), b("k_cabt", (1.015, 0.75, 0.910), (0.31, 1.36, 0.022), "shelfk", 0.006)
        for k in (0, 1):
            b("k_cabd", (0.874, 0.43 + 0.64 * k, 0.46), (0.012, 0.62, 0.80), "shelfk", 0.005), lathe("k_knob", [(0.004, 0), (0.012, 0.006), (0.012, 0.012), (0.004, 0.016)], m["chrome"], None, (X + 0.858, 0.68 + 0.14 * k, 0.60), 16)
        lp = (X + 1.03, 0.47, 0.921)
        lathe("k_lfoot", [(0.055, 0.0), (0.055, 0.012), (0.012, 0.020), (0.010, 0.17)], m["beamk"], None, lp, 32)
        lathe("k_lshade", [(0.092, 0.150), (0.070, 0.320)], m["shadew"], None, lp, 40, False)
        self.pt = BZ.lamp("k_hl", "POINT", (1.0, 0.72, 0.42), 0.0, 0.06)
        self.pt.location = (lp[0], lp[1], lp[2] + 0.24)
        lathe("k_kb", [(0.034, 0.0), (0.040, 0.008), (0.066, 0.034), (0.063, 0.036), (0.038, 0.012), (0.004, 0.010)], m["bowlb"], None, (X + 1.02, 1.27, 0.921), 32)
        b("k_frame", (1.150, 1.10, 1.52), (0.020, 0.34, 0.44), "beamk", 0.006), b("k_frameb", (1.138, 1.10, 1.52), (0.006, 0.28, 0.38), "farwall", 0.002)
        for k in range(3):                                      # hooks and a coat on the other wall
            b("k_hk", (-1.140, 0.3 + 0.3 * k, 1.66), (0.05, 0.018, 0.030), "chrome", 0.006)
        rows = []
        for j in range(30):
            u = j / 29
            w, d = 0.10 + 0.14 * min(1, u * 5) + 0.05 * u, 0.045 + 0.045 * min(1, u * 5)
            rows.append([(X - 1.10 + d * C(a) * (1 + 0.2 * noise.noise((a * 2, u * 2, 1))), 0.60 + w * S(a) * (1 + 0.08 * noise.noise((a * 3, u * 3, 5))), 1.66 - 0.98 * u) for a in [2 * PI * i / 48 for i in range(48)]])
        D.loft("k_coat", rows, m["leaf"], None)
        self.m = m
        self.obs = [o for o in bpy.data.objects if o not in have and o.type != "EMPTY"]

    def set(self, on, lamp=0.0, turn=0.0):
        show(self.obs, on)
        self.pt.data.energy = 13.0 * lamp if on else 0.0
        self.m["shadewk"].inputs["Emission Strength"].default_value = 0.004 + 1.6 * lamp
        self.turn.rotation_euler.y = turn

"""A white village on a Greek island in the twelve nights of Christmas: the kallikantzaroi, the colander on the blue door, the
grandmother by her fire, the tree that holds up the world. Everything stands with heading 0 looking toward -Y. Faces: sculpt.py."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.geometry import delaunay_2d_cdt

import birch as BI
import detail as D
import eire as EI
import hag as HG
import hollow as HO
import village as V

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = Matrix.Translation((0, -500, -50))
RX, TX = 300.0, 700.0                                            # her room; the tree under the world


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def taper(name, pts, r0, r1, m, par, n=22, sides=14, rings=0.0, sq=1.0):
    """A horn, a claw, a tail: thick at the first point, thin at the last."""
    f = D.bez([Vector(p) for p in pts], n)
    rows = []
    side = None
    for i, p in enumerate(f):
        t = (f[min(i + 1, n)] - f[max(i - 1, 0)]).normalized()
        side = (side - t * side.dot(t)).normalized() if side else t.orthogonal().normalized()
        a, u = t.cross(side), i / n
        r = (r0 + (r1 - r0) * u) * (1 + rings * S(u * 70) * (1 - u))
        rows.append([p + side * C(q) * r * sq + a * S(q) * r for q in [2 * PI * j / sides for j in range(sides)]])
    return D.loft(name, rows, m, par)


def ball(name, at, r, m, par, seg=26):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg * 2 // 3), radius=1.0, matrix=tr(at) @ Matrix.Diagonal((*r, 1)))
    return D.obj(name, bm, m, par)


def mapped(name, col, col2, red, dark, scale=55, bump=0.2, rough=0.5):
    """Skin with the colour map that sculpt.py stores: red parts and dark hollows."""
    sk = D.mat(name, col, rough, col2, scale, bump)
    nt = sk.node_tree
    b = nt.nodes["Principled BSDF"]
    at, sp, m1, m2 = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
    at.layer_name, m1.data_type, m2.data_type = "map", "RGBA", "RGBA"
    src = b.inputs["Base Color"].links[0].from_socket
    nt.links.new(at.outputs["Color"], sp.inputs[0]), nt.links.new(sp.outputs["Green"], m1.inputs["Factor"]), nt.links.new(sp.outputs["Red"], m2.inputs["Factor"])
    nt.links.new(src, m1.inputs["A"]), nt.links.new(m1.outputs["Result"], m2.inputs["A"]), nt.links.new(m2.outputs["Result"], b.inputs["Base Color"])
    m1.inputs["B"].default_value, m2.inputs["B"].default_value = (*red, 1), (*dark, 1)
    return sk


# ---------------------------------------------------------------- the ones who count
def gobmats():
    fur = D.mat("k_fur", (0.105, 0.062, 0.036), 0.55, (0.034, 0.020, 0.014), 26)
    fur.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.45
    skin = mapped("k_skin", (0.190, 0.122, 0.090), (0.105, 0.068, 0.053), (0.150, 0.066, 0.050), (0.016, 0.008, 0.007), 60, 0.30, 0.46)
    q = skin.node_tree.nodes["Principled BSDF"].inputs
    q["Specular IOR Level"].default_value = 0.40
    hand = D.mat("k_hand", (0.170, 0.112, 0.082), 0.46, (0.092, 0.062, 0.050), 60, 0.25)
    hand.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.40
    horn = D.mat("k_horn", (0.180, 0.145, 0.095), 0.38, (0.070, 0.052, 0.036), 46, 0.3)
    hoof = D.mat("k_hoof", (0.040, 0.032, 0.026), 0.30, (0.018, 0.014, 0.012), 40, 0.2)
    tooth = D.mat("k_tooth", (0.420, 0.350, 0.200), 0.30, (0.250, 0.180, 0.090), 90, 0.1)
    eye, eb = V.emit("k_eye", (1.0, 0.47, 0.035), 1.0)
    eb.inputs["Roughness"].default_value = 0.10
    return dict(fur=fur, skin=skin, hand=hand, horn=horn, hoof=hoof, tooth=tooth, eye=eye, eyeb=eb, black=D.mat("k_pupil", (0.003, 0.002, 0.002), 0.10))


class Claw(BI.LongArm):
    """A thin furry arm with a hand too long for it. pointing(True) stretches the first finger and folds the others."""
    K = 0.74

    def __init__(self, s, m, rng):
        super().__init__(s, dict(skin=m["hand"], cloth=m["fur"], hair=m["fur"]))
        for o in [o for o in bpy.data.objects if o.name.startswith("g_sleeve") and o.parent is self.u]:
            bpy.data.objects.remove(o)
        up = (0, 0.25, -0.97)
        HO.fuzz("k_armfur", [dict(c=(0, 0, 0.0), r=(0.040, 0.038, 0.045), L=0.050, up=0.35, lie=up), dict(c=(0, 0, -0.08), r=(0.036, 0.034, 0.075), L=0.050, up=0.30, lie=up),
                             dict(c=(0, 0, -0.19), r=(0.031, 0.029, 0.080), L=0.045, up=0.30, lie=up), dict(c=(0, 0, -0.29), r=(0.030, 0.029, 0.050), L=0.045, up=0.35, lie=up)], 3600, rng, m["fur"], self.u)
        HO.fuzz("k_armfur", [dict(c=(0, 0, 0.0), r=(0.029, 0.028, 0.036), L=0.045, up=0.35, lie=up), dict(c=(0, 0, -0.07), r=(0.0275, 0.0255, 0.070), L=0.045, up=0.25, lie=up),
                             dict(c=(0, 0, -0.17), r=(0.0225, 0.0210, 0.060), L=0.045, up=0.20, lie=up)], 2600, rng, m["fur"], self.f)
        nail = D.mat("k_nail", (0.060, 0.046, 0.034), 0.30, (0.030, 0.022, 0.018), 30)
        for o in self.h.children:
            if o.name.startswith("g_nail"):
                o.data.materials.clear(), o.data.materials.append(nail)
        self.open = list(self.h.children)
        self.pt, self.lead = [], []                             # the counting hand
        x0 = 0.027 * -s
        for q in range(4):
            x = -0.027 + 0.018 * q
            if abs(x - x0) < 1e-6:
                p = [Vector((x, 0.002, -0.078)), Vector((x * 0.95, 0.008, -0.128)), Vector((x * 0.80, 0.004, -0.172)), Vector((x * 0.62, -0.004, -0.212))]
            else:
                p = [Vector((x, 0.002, -0.078)), Vector((x, 0.004, -0.112)), Vector((x, -0.030, -0.124)), Vector((x * 0.96, -0.046, -0.098)), Vector((x * 0.92, -0.034, -0.076))]
            self.pt.append(D.tube("k_finger", p, 0.0068, m["hand"], self.h))
            for kn in p[1:3]:
                self.pt.append(ball("k_knuckle", kn, (0.0086,) * 3, m["hand"], self.h, 14))
            if abs(x - x0) < 1e-6:
                d = (p[3] - p[2]).normalized()
                self.tip = p[3] + d * 0.030 + Vector((0, -0.004, 0))
                self.pt.append(taper("k_nail", [p[3] - d * 0.008, p[3] + d * 0.012, self.tip], 0.0062, 0.0008, nail, self.h, 8, 10))
                self.lead = self.pt[-4:]
        self.fold = []                                          # the first finger folded too: a fist
        p = [Vector((x0, 0.002, -0.078)), Vector((x0, 0.004, -0.112)), Vector((x0, -0.030, -0.124)), Vector((x0 * 0.96, -0.046, -0.098)), Vector((x0 * 0.92, -0.034, -0.076))]
        self.fold.append(D.tube("k_finger", p, 0.0068, m["hand"], self.h))
        for kn in p[1:3]:
            self.fold.append(ball("k_knuckle", kn, (0.0086,) * 3, m["hand"], self.h, 14))
        self.keep = [o for o in self.open if o.name.startswith(("g_palm", "g_thumb"))]
        self.pointing(False)

    def pointing(self, on, fist=False):
        for o in self.pt:
            o.hide_render = o.hide_viewport = not on or (fist and o in self.lead)
        for o in self.fold:
            o.hide_render = o.hide_viewport = not fist
        for o in self.open:
            o.hide_render = o.hide_viewport = on and o not in self.keep and not (o.name.startswith("g_nail") and o.matrix_basis.is_identity is None)

    def hold(self, sh, G, fd, pn, hint):
        """A fist round something that runs through G, across the fingers. fd: the way the fingers point, pn: the way the palm looks."""
        self.pointing(True, True)
        fd = Vector(fd).normalized()
        pn = (Vector(pn) - fd * Vector(pn).dot(fd)).normalized()
        self.reach(Vector(sh), Vector(G) - fd * 0.098 * self.K - pn * 0.024 * self.K, Vector(hint), palm=pn, fingers=fd)

    def touch(self, sh, at, d, hint, palm):
        """The nail of the first finger on a point, the finger lying along d."""
        F = self._frame(Vector((0, 0, 0)), Vector(d), Vector(palm)) @ Matrix.Scale(self.K, 4)
        self.reach(Vector(sh), Vector(at) - (F @ self.tip), Vector(hint), palm=Vector(palm), fingers=Vector(d))


def leg(par, m, s, rng):
    """One crouched goat's leg: thigh, shank bent back, a cloven hoof."""
    P = [Vector((s * 0.085, 0.035, 0.205)), Vector((s * 0.150, -0.110, 0.285)), Vector((s * 0.150, 0.030, 0.115)), Vector((s * 0.146, -0.035, 0.050))]
    b = []
    for (a, c), (r0, r1), k, L in (((P[0], P[1]), (0.082, 0.052), 5, 0.045), ((P[1], P[2]), (0.048, 0.030), 6, 0.050), ((P[2], P[3]), (0.030, 0.025), 4, 0.040)):
        for i in range(k if a is P[0] else k + 1):              # a joint belongs to the bone above it
            u = i / (k - 1) if a is P[0] else (i + 1) / (k + 1)
            q = a.lerp(c, u)
            r = r0 + (r1 - r0) * u
            b.append(dict(c=tuple(q), r=(r * 0.86, r, r), L=L, up=0.35, lie=(s * 0.25, 0.45, -0.85)))
    HO.fuzz("k_legfur", b, 6500, rng, m["fur"], par)
    for k in (-1, 1):                                           # two toes
        rows = []
        for z, y0, y1, w, x in ((0.060, -0.060, -0.012, 0.0125, 0.010), (0.045, -0.070, -0.010, 0.0150, 0.012), (0.020, -0.086, -0.008, 0.0165, 0.0135), (0.0, -0.094, -0.006, 0.0165, 0.0145)):
            rows.append([(s * 0.146 + k * x + C(a) * w, (y0 + y1) / 2 + S(a) * (y1 - y0) / 2, z) for a in [2 * PI * i / 24 for i in range(24)]])
        D.loft("k_hoofm", rows, m["hoof"], par)


class Kalli:
    """Crouches. Origin on the ground under its hips. face(jaw, smile, lids, look) and pose(...)."""

    def __init__(self, sc, m, seed=1, n=1.0):
        rng = np.random.default_rng(seed)
        rr = random.Random(seed)
        self.m, self.s = m, 1.0
        r = self.root = HO.empty("kalli")
        b = self.body = HG.empty("k_body", r)
        for s in (-1, 1):
            leg(r, m, s, rng)
        back = (0, 0.75, -0.65)
        HO.fuzz("k_bodyfur", [dict(c=(0, 0.045, 0.200), r=(0.118, 0.112, 0.095), L=0.055, lie=back), dict(c=(0, 0.015, 0.310), r=(0.108, 0.098, 0.125), L=0.055, lie=back),
                              dict(c=(0, 0.030, 0.400), r=(0.134, 0.122, 0.105), L=0.065, lie=back, up=0.60), dict(c=(-0.105, -0.010, 0.440), r=(0.055, 0.056, 0.056), L=0.050, lie=back), dict(c=(0.105, -0.010, 0.440), r=(0.055, 0.056, 0.056), L=0.050, lie=back),
                              dict(c=(0, -0.058, 0.455), r=(0.074, 0.072, 0.066), L=0.060, lie=(0, 0.5, -0.8), up=0.55)], int(17000 * n), rng, m["fur"], b)
        # head
        self.nk = Vector((0, -0.105, 0.485))
        h = self.head = HG.empty("k_head", b, self.nk)
        self.fs, self.hc = 1.12, Vector((0, -0.045, 0.060))
        g = self.g = HG.empty("k_headg", h, self.hc)
        g.scale = (self.fs,) * 3
        self.q, self.v, self.me = BI.load("goblin")
        self.me.materials.append(m["skin"])
        c = self.q["c"].astype(float)
        self.me.color_attributes.new("map", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).ravel())
        f = bpy.data.objects.new("k_face", self.me)
        f.parent = g
        sc.collection.objects.link(f)
        HO.fuzz("k_headfur", [dict(c=(0, 0.036, 0.040), r=(0.0855, 0.080, 0.0800), L=0.042, lie=(0, 0.95, -0.15), up=0.50), dict(c=(0.066, 0.020, -0.045), r=(0.030, 0.044, 0.048), L=0.050, lie=(0.7, 0.45, -0.6)),
                              dict(c=(-0.066, 0.020, -0.045), r=(0.030, 0.044, 0.048), L=0.050, lie=(-0.7, 0.45, -0.6)), dict(c=(0, 0.045, -0.090), r=(0.062, 0.058, 0.080), L=0.055, lie=(0, 0.3, -0.9))], int(8500 * n), rng, m["fur"], g)
        self.jaw = HG.empty("k_jaw", g, (0, 0, -0.02))
        cu = bpy.data.curves.new("k_goatee", "CURVE")           # the beard, brows and whiskers
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0009, 0
        for i in range(260):
            a = rr.gauss(0, 0.45)
            p0 = Vector((0.010 * a, -0.088 + 0.010 * abs(a) + 0.004 * rr.random(), -0.112 + 0.02 + 0.010 * rr.random()))
            L_ = rr.uniform(0.030, 0.062)
            pts = [p0, p0 + Vector((0.004 * a, -0.010, -L_ * 0.5)), p0 + Vector((0.006 * a + rr.gauss(0, 0.004), -0.004 + rr.gauss(0, 0.005), -L_))]
            sp = cu.splines.new("POLY")
            fz = D.bez(pts, 6)
            sp.points.add(6)
            for k, p in enumerate(fz):
                sp.points[k].co, sp.points[k].radius = (*p, 1), 1.0 - 0.13 * k
        cu.materials.append(m["fur"])
        o = bpy.data.objects.new("k_goatee", cu)
        o.parent = self.jaw
        sc.collection.objects.link(o)
        lip = lambda X: -0.0540 + 9.5 * X * X    # noqa: E731
        for i in range(13):                                     # teeth, needle by needle
            X = (i - 6) / 6 * 0.0390
            y0 = -0.0865 + 9.0 * X * X
            k = rr.uniform(0.75, 1.15) * (1.35 if i in (3, 9) else 1.0)
            taper("k_toothm", [(X, y0, lip(X) + 0.0075), (X, y0 - 0.0010, lip(X) + 0.0015), (X * 0.99, y0 + 0.0006, lip(X) - 0.0058 * k)], 0.0029, 0.0005, m["tooth"], g, 6, 9)
            X2 = X * 0.93 + 0.0028
            y1 = -0.0820 + 9.0 * X2 * X2
            if abs(X2) < 0.0385:
                taper("k_toothm", [(X2, y1, lip(X2) - 0.0120 + 0.02), (X2, y1 - 0.0008, lip(X2) - 0.0050 + 0.02), (X2, y1 + 0.0006, lip(X2) + 0.0030 * k + 0.02)], 0.0027, 0.0005, m["tooth"], self.jaw, 6, 9)
        for s in (-1, 1):                                       # ears that hang out sideways, small horns that curl back
            rows = []
            dr, up_, nm = Vector((s * 0.93, 0.18, 0.16)).normalized(), Vector((-s * 0.14, 0.25, 0.95)).normalized(), Vector((s * 0.15, -0.95, 0.27)).normalized()
            for j in range(22):
                k = j / 21
                w = 0.034 * (S(PI * min(1, 0.16 + 0.84 * k)) ** 0.75) * (1 - 0.25 * k) + 0.0006
                p = Vector((s * 0.070, 0.004, 0.006)) + dr * 0.150 * k + up_ * (0.018 * S(k * 2.4) - 0.030 * k * k)
                rows.append([p + up_ * w * a + nm * (0.55 * w * (a * a - 0.45) + 0.004 * S(a * 6 + k * 9)) for a in [-1 + 2 * i / 14 for i in range(15)]])
            o = D.loft("k_ear", rows, m["hand"], g, cap=False, closed=False)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.0045
            cu = bpy.data.curves.new("k_eartuft", "CURVE")
            cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0008, 0
            for i in range(170):
                k, a = rr.random() ** 0.7, rr.choice((-1, 1)) * rr.uniform(0.55, 1.0)
                if i < 50:
                    k, a = rr.uniform(0.02, 0.35), rr.uniform(-0.6, 0.6)
                p0 = rows[int(k * 21)][7 + int(a * 7)]
                e = (dr * (0.6 + k) + up_ * (0.4 * a) - nm * rr.uniform(-0.3, 0.3) + Vector((rr.gauss(0, 0.2), rr.gauss(0, 0.2), rr.gauss(0, 0.2) - 0.25))).normalized()
                L_ = rr.uniform(0.014, 0.036)
                sp = cu.splines.new("POLY")
                sp.points.add(2)
                for q, (p, rad) in enumerate(((p0, 1), (p0 + e * L_ * 0.5, 0.8), (p0 + e * L_ + Vector((0, 0, -0.15 * L_)), 0.2))):
                    sp.points[q].co, sp.points[q].radius = (*p, 1), rad
            cu.materials.append(m["fur"])
            o = bpy.data.objects.new("k_eartuft", cu)
            o.parent = g
            sc.collection.objects.link(o)
            taper("k_hornm", [(s * 0.036, -0.030, 0.090), (s * 0.050, -0.022, 0.130), (s * 0.066, 0.012, 0.158), (s * 0.078, 0.050, 0.152), (s * 0.082, 0.070, 0.128)], 0.0145, 0.0022, m["horn"], g, 40, 16, 0.10, 0.85)
        self.eyes = []
        for s in (-1, 1):
            e = HG.empty("k_eyeb", g, (s * 0.0370, -0.0700, 0.0100))
            ball("k_eyem", (0, 0, 0), (0.0184,) * 3, m["eye"], e, 30)
            ball("k_slit", (0, -0.0152, 0), (0.0082, 0.0042, 0.0031), m["black"], e, 20)
            self.eyes.append(e)
        # a cow's tail with a tuft
        self.tail = HG.empty("k_tail", b, (0, 0.140, 0.175))
        taper("k_tailm", [(0, -0.02, 0), (0.02, 0.10, -0.045), (0.07, 0.20, -0.02), (0.14, 0.27, 0.075)], 0.0125, 0.0060, m["hand"], self.tail, 26, 12)
        HO.fuzz("k_tailfur", [dict(c=(0.150, 0.280, 0.095), r=(0.014, 0.014, 0.026), L=0.055, lie=(0.5, 0.4, 0.8), up=0.35)], 420, rng, m["fur"], self.tail)
        self.arms = [Claw(s, m, rng) for s in (-1, 1)]
        self.face()

    def meshes(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for r in [self.root, *[e for a in self.arms for e in (a.u, a.f, a.h)]] for o in fam(r) if o.type != "EMPTY"]

    def face(self, jaw=0.0, smile=0.0, lids=0.0, look=(0.0, 0.0)):
        """jaw 0..1, smile 0..1, lids 0 open .. 1 shut, look: eyes (side, up) in radians."""
        P, q = self.v.copy(), self.q
        a = math.radians(24) * jaw
        an = a * q["j"].astype(float)
        y, z = P[:, 1].copy(), P[:, 2] + 0.02
        P[:, 1], P[:, 2] = y * np.cos(an) - z * np.sin(an), -0.02 + y * np.sin(an) + z * np.cos(an)
        P += smile * q["sm"].astype(float)
        l = q["l"].astype(float) * (lids * math.radians(40))
        y, z = P[:, 1] + 0.0700, P[:, 2] - 0.0100
        P[:, 1], P[:, 2] = -0.0700 + y * np.cos(l) - z * np.sin(l), 0.0100 + y * np.sin(l) + z * np.cos(l)
        self.me.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.me.update()
        self.jaw.rotation_euler.x = a
        for e in self.eyes:
            e.rotation_euler = (look[1], 0, look[0])

    def hide(self):
        for e in (self.root, *[e for a in self.arms for e in (a.u, a.f, a.h)]):
            e.matrix_world = FAR

    def pose(self, x=0, y=-500, z=0, heading=0.0, lean=0.0, twist=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), point=None, s=1.1, t=0.0, hold=None):
        """hands: wrists in the world (or None: on its knees). point = (hand, place, direction): the first finger of that hand on a place."""
        M = tr((x, y, z)) @ rot(math.radians(heading), 4, "Z") @ Matrix.Scale(s, 4)
        self.root.matrix_world = M
        br = 0.012 * S(t * 2.6)                                 # it breathes
        L = tr((0, 0.03, 0.20)) @ rot(twist, 4, "Z") @ rot(lean + br, 4, "X") @ tr((0, -0.03, -0.20))
        self.body.matrix_local = L
        self.head.rotation_euler = (nod - lean, tilt, turn)
        self.tail.rotation_euler = (0.10 * S(t * 1.7), 0, 0.35 * S(t * 1.3))
        B = M @ L
        R = B.to_3x3().normalized()
        for i, a in enumerate(self.arms):
            s_ = (-1, 1)[i]
            a.K = 0.74 * s
            sh = B @ Vector((s_ * 0.118, -0.025, 0.440))
            hint = R @ Vector((s_ * 0.75, 0.35, -0.55))
            if hold is not None:
                a.hold(sh, *hold[i], hint)
                continue
            pt = point is not None and point[0] == i
            a.pointing(pt)
            if pt:                                              # the elbow hangs down, away from the wall
                a.touch(sh, point[1], point[2], R @ Vector((s_ * 0.10, 0.25, -1.0)), R @ Vector((s_ * 0.1, 0.2, -1.0)))
                continue
            w = Vector(hands[i]) if hands[i] is not None else M @ Vector((s_ * 0.155, -0.165, 0.330))
            a.reach(sh, w, hint, palm=R @ Vector((0, 0.35, -1.0)) if hands[i] is None else (Vector(w) - sh).cross(R @ Vector((1, 0, 0))), fingers=R @ Vector((s_ * -0.10, -0.45, -0.9)) if hands[i] is None else None)

    def eye(self):
        return (self.g.matrix_world @ Vector((0, -0.09, 0.01)))


# ---------------------------------------------------------------- what hangs on the door
def sieve(name, R_, H_, holes, m, par, hole=0.0062, thick=0.0016, dent=0.0, seed=1, power=2.2):
    """A round bowl seen from outside (its bottom looks to -Y), with real holes. holes: (x, z[, radius]) on the disc."""
    rng = random.Random(seed)
    P, E, F = [], [], []
    ring = lambda cx, cz, r, n, jag=0.0: [Vector((cx + C(a) * r * (1 + jag * rng.uniform(-1, 1)), cz + S(a) * r * (1 + jag * rng.uniform(-1, 1)))) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
    hs = [(*q, hole)[:3] for q in holes]
    b = len(P)
    q = ring(0, 0, R_, 120)
    P += q
    E += [(b + i, b + (i + 1) % 120) for i in range(120)]
    for x, z, r in hs:
        n = 18
        b = len(P)
        P += ring(x, z, r, n, 0.16 if dent else 0.0)
        E += [(b + i, b + (i + 1) % n) for i in range(n)]
        P += ring(x, z, r * 1.45, n)
    k = 0.0062
    n = int(R_ / k) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            p = Vector((i * k + (j % 2) * k / 2, j * k * 0.87))
            if p.length < R_ - 0.004 and all((p.x - x) ** 2 + (p.y - z) ** 2 > (r * 1.75) ** 2 for x, z, r in hs):
                P.append(p)
    v, _, f, *_ = delaunay_2d_cdt(P, E, [], 0, 1e-6)
    keep = []
    for t in f:
        c = sum((v[i] for i in t), Vector((0, 0))) / len(t)
        if c.length < R_ and all((c.x - x) ** 2 + (c.y - z) ** 2 > (r * 0.93) ** 2 for x, z, r in hs):
            keep.append(tuple(t))
    f_ = lambda r: -H_ * (1 - (r / R_) ** power) ** (1 / 1.35)    # noqa: E731
    pts = []
    for p in v:
        y = f_(min(p.length, R_ * 0.9995))
        if dent:
            y += dent * (noise.noise((p.x * 26, p.y * 26, seed)) + 0.5 * noise.noise((p.x * 60, p.y * 60, seed + 3)))
        pts.append((p.x, y, p.y))
    o = EI.solid(name, pts, keep, m, par)
    o.modifiers.new("t", "SOLIDIFY").thickness = thick
    return o, lambda x, z: Vector((x, f_(math.hypot(x, z)) - thick, z))


class Colander:
    """Hers: beaten copper, tinned inside, a flat rim and two ears. Hangs at `root`, its bottom toward -Y."""
    R, H = 0.128, 0.082

    def __init__(self, m, name="colander", hole=0.0062):
        r = self.root = HO.empty(name)
        hs = [(0.0, 0.0)]
        for n, rad, a0 in ((6, 0.026, 0.0), (12, 0.050, 0.26), (18, 0.073, 0.0), (24, 0.094, 0.13)):
            hs += [(C(a0 + 2 * PI * i / n) * rad, S(a0 + 2 * PI * i / n) * rad) for i in range(n)]
        self.o, self.at = sieve(name + "m", self.R, self.H, hs, m["copper"], r, hole)
        self.holes = hs
        D.loft(name + "rim", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 90 for i in range(90)]] for q, y in ((self.R - 0.002, -0.0035), (self.R + 0.014, -0.0045), (self.R + 0.0165, -0.002), (self.R + 0.014, 0.0005), (self.R - 0.002, 0.0005))], m["copper"], r, cap=False)
        for s in (-1, 1):
            x = s * (self.R + 0.010)
            D.tube(name + "ear", [Vector((x, -0.004, 0.034)), Vector((x + s * 0.026, -0.012, 0.028)), Vector((x + s * 0.034, -0.014, 0.0)), Vector((x + s * 0.026, -0.012, -0.028)), Vector((x, -0.004, -0.034))], 0.0048, m["iron"], r)
        D.tube(name + "ring", [Vector((0.0 + 0.013 * C(a), -0.004, self.R + 0.022 + 0.015 * S(a))) for a in [2 * PI * i / 16 for i in range(17)]], 0.0030, m["iron"], r)

    def world(self, k, off=0.0):
        """Where hole k is, a little in front of the metal."""
        x, z = self.holes[k]
        p = self.at(x, z)
        n = Vector((x * 6.0, -1.0, z * 6.0)).normalized()
        return self.root.matrix_world @ (p + n * off)


def spike(name, m, par, L=0.22):
    """A hand-forged nail, four-sided, its point at the origin, along +Y."""
    rows = []
    for y, q in ((0, 0.0003), (0.010, 0.0022), (0.024, 0.0044), (0.042, 0.0060), (0.060, 0.0066), (L, 0.0070)):
        rows.append([(math.copysign(abs(C(a)) ** 0.45, C(a)) * q * 0.86, y, math.copysign(abs(S(a)) ** 0.45, S(a)) * q * 0.86) for a in [2 * PI * i / 24 for i in range(24)]])
    D.loft(name, rows, m["nail"], par)


class Bowl:
    """Theirs: a black iron pan, beaten crooked, with two holes. third(k): the nail comes through, and what it leaves."""
    R, H = 0.135, 0.050
    EYES = ((-0.034, 0.020), (0.034, 0.024))
    NAIL = (0.002, -0.034)

    def __init__(self, m):
        r = self.root = HO.empty("bowl")
        hs = [(*q, 0.0105) for q in self.EYES]
        self.two, self.at = sieve("bowlm", self.R, self.H, hs, m["iron"], r, thick=0.0030, dent=0.0075, seed=4, power=2.6)
        self.three, _ = sieve("bowl3m", self.R, self.H, [*hs, (*self.NAIL, 0.0072)], m["iron"], r, thick=0.0030, dent=0.0075, seed=4, power=2.6)
        n = 110
        rng = random.Random(3)
        jag = [rng.uniform(-1, 1) for _ in range(n)]
        D.loft("bowlrim", [[(C(a) * (q + 0.0035 * jag[i] * (q > self.R)), y + 0.004 * noise.noise((C(a) * 2, S(a) * 2, 1)), S(a) * (q + 0.0035 * jag[i] * (q > self.R))) for i, a in enumerate([2 * PI * i / n for i in range(n)])]
                           for q, y in ((self.R - 0.003, -0.003), (self.R + 0.008, -0.005), (self.R + 0.009, 0.000), (self.R - 0.003, 0.002))], m["iron"], r, cap=False)
        D.tube("bowlwire", [Vector((-0.020, -0.003, self.R - 0.004)), Vector((-0.012, -0.008, self.R + 0.030)), Vector((0.002, -0.006, self.R + 0.046)), Vector((0.014, -0.008, self.R + 0.028)), Vector((0.020, -0.003, self.R - 0.004))], 0.0024, m["iron"], r)
        cu = []                                                 # the petals of metal the nail pushes out
        p0 = self.at(*self.NAIL)
        for i in range(6):
            a = 2 * PI * i / 6 + 0.3
            d, q = Vector((C(a), 0, S(a))), Vector((-S(a), 0, C(a)))
            cu.append([p0 + d * 0.0070 + q * 0.0036, p0 + d * 0.0070 - q * 0.0036, p0 + d * (0.0095 + 0.002 * (i % 2)) + Vector((0, -0.0085, 0))])
        v = [tuple(p) for t in cu for p in t]
        self.burr = EI.solid("bowlburr", v, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(6)], m["iron"], r, False)
        self.burr.modifiers.new("t", "SOLIDIFY").thickness = 0.0009
        self.nail = HG.empty("bownail", r)                      # its point is at the origin, it lies along +Y
        spike("nailm", m, self.nail)
        ball("nailhead", (0, 0.222, 0), (0.0150, 0.0045, 0.0150), m["nail"], self.nail, 16)
        self.third()

    def third(self, out=None, hole=False):
        """out: how far the point stands out of the metal (None: no nail)."""
        for o, h in ((self.two, hole), (self.three, not hole), (self.burr, not hole)):
            o.hide_render = o.hide_viewport = h
        p = self.at(*self.NAIL)
        self.nail.matrix_local = tr((p.x, p.y - out, p.z)) if out is not None else FAR

    def world(self, k, off=0.0):
        x, z = (*self.EYES, self.NAIL)[k]
        return self.root.matrix_world @ (self.at(x, z) + Vector((x * 3.0, -1.0, z * 3.0)).normalized() * off)


def metals():
    cop = BI._metal(D.mat("a_copper", (0.560, 0.245, 0.110), 0.34, (0.300, 0.120, 0.058), 34, 0.35), 0.95)
    iron = BI._metal(D.mat("a_iron", (0.150, 0.146, 0.142), 0.36, (0.055, 0.048, 0.044), 40, 0.7), 0.85)
    nail = BI._metal(D.mat("a_nail", (0.330, 0.315, 0.300), 0.30, (0.170, 0.150, 0.135), 60, 0.3), 0.90)
    return dict(copper=cop, iron=iron, nail=nail)


# ---------------------------------------------------------------- the grandmother
def yiayia(sc):
    """Black scarf, black wool, a face that has seen this before."""
    old = BI.load
    BI.load = lambda n: old("yiayia")
    try:
        y = BI.Yaga(sc, None)
    finally:
        BI.load = old
    blk = D.mat("a_scarf", (0.022, 0.021, 0.024), 0.90, (0.012, 0.012, 0.014), 150, 0.35)
    wool = D.mat("a_shawl", (0.050, 0.046, 0.050), 0.98, (0.024, 0.023, 0.027), 60, 0.9)
    dress = D.mat("a_dress", (0.034, 0.036, 0.046), 0.95, (0.018, 0.019, 0.026), 30, 0.5)
    sk = bpy.data.materials["y_skin"]
    for o in list(bpy.data.objects):
        if o.name.startswith(("y_", "g_")) and o.type in ("MESH", "CURVE") and o.data.materials:
            nm = o.data.materials[0].name
            k = {"y_scarf": blk, "y_shawl": wool, "y_dress": dress}.get(nm.split(".")[0])
            if k:
                o.data.materials[0] = k
    e = bpy.data.materials["y_iris"].node_tree.nodes["Principled BSDF"].inputs
    e["Base Color"].default_value, e["Emission Strength"].default_value = (0.085, 0.045, 0.020, 1), 0.0
    q = bpy.data.materials["y_eyew"].node_tree.nodes
    for n in q:
        if n.type == "VALTORGB":
            n.color_ramp.elements[0].color, n.color_ramp.elements[1].color = (0.50, 0.45, 0.38, 1), (0.60, 0.56, 0.49, 1)
    for o in y.teeth.children:
        o.data.materials[0] = D.mat("a_tooth", (0.50, 0.44, 0.32), 0.3)
    y.skinm = sk
    bpy.data.objects.remove(bpy.data.objects["y_hairm"])         # her hair is all under the scarf
    ball("y_wimple", y.hc + Vector((0, -0.022, -0.185)), (0.078, 0.066, 0.075), blk, y.head, 40)
    rr = random.Random(8)

    def skirt(name, prof, yc):
        rows = []
        for z, w, d in prof:
            row = []
            for i in range(120):
                a = 2 * PI * i / 120
                f = 0.014 * (S(a * 15 + 2 * noise.noise((C(a), S(a), z * 1.5))) + 0.8 * noise.noise((C(a) * 3, S(a) * 3, z * 2))) * min(1, w / 0.3)
                p = 0.80                                        # a little square: knees, not a bell
                row.append(((abs(C(a)) ** p) * (1 if C(a) > 0 else -1) * (w + f), yc + (abs(S(a)) ** p) * (1 if S(a) > 0 else -1) * (d + f), z))
            rows.append(row)
        o = D.loft(name, rows, dress, y.root)
        return o
    y.lap = [skirt("y_lap", [(-0.528, 0.40, 0.40), (-0.40, 0.375, 0.385), (-0.20, 0.365, 0.380), (0.00, 0.360, 0.375), (0.085, 0.340, 0.355), (0.125, 0.29, 0.31), (0.145, 0.20, 0.21), (0.150, 0.02, 0.02)], -0.26)]
    for s_ in (-1, 1):
        y.lap.append(ball("y_shoe", (s_ * 0.13, -0.665, -0.484), (0.060, 0.115, 0.045), blk, y.root, 22))
    y.kneel = [skirt("y_kneel", [(-0.27, 0.52, 0.47), (-0.20, 0.51, 0.45), (-0.05, 0.48, 0.40), (0.10, 0.45, 0.34)], 0.06)]
    y.fist = []
    for a in y.arms:
        o0 = list(a.h.children)
        f = []
        for q in range(4):
            x = -0.027 + 0.018 * q
            p = [Vector((x, 0.002, -0.078)), Vector((x, 0.003, -0.118)), Vector((x, -0.024, -0.137)), Vector((x * 0.96, -0.048, -0.118)), Vector((x * 0.92, -0.046, -0.088))]
            f.append(D.tube("y_fistm", p, 0.0085, y.skin, a.h))
            for kn in p[1:4]:
                f.append(ball("y_fistk", kn, (0.0098,) * 3, y.skin, a.h, 14))
        y.fist.append((f, [o for o in o0 if not o.name.startswith(("g_palm", "g_thumb"))]))

    def grip(i, on):
        f, o0 = y.fist[i]
        for o in f:
            o.hide_render = o.hide_viewport = not on
        for o in o0:
            o.hide_render = o.hide_viewport = on
    y.grip = grip

    def sit(kind):
        for o in y.lap:
            o.hide_render = o.hide_viewport = kind != "sit"
        for o in y.kneel:
            o.hide_render = o.hide_viewport = kind != "kneel"
    y.sit = sit
    grip(0, False), grip(1, False), sit("sit")
    return y


def hammer(m):
    """Handle along +X from the hand (origin), the head across it, its face toward -Z."""
    r = HO.empty("hammer")
    D.loft("hammer_h", [[(x, C(a) * q, S(a) * q * 0.8) for a in [2 * PI * i / 24 for i in range(24)]] for x, q in ((-0.085, 0.002), (-0.084, 0.0125), (-0.05, 0.0155), (0.05, 0.0130), (0.15, 0.0110), (0.235, 0.0125), (0.236, 0.002))], m["oak"], r)
    rows = [[(0.215 + C(a) * q, S(a) * q, z) for a in [PI / 8 + 2 * PI * i / 32 for i in range(32)]] for z, q in ((-0.062, 0.001), (-0.062, 0.0185), (-0.058, 0.0205), (-0.046, 0.0205), (-0.040, 0.0165), (-0.022, 0.0165), (-0.016, 0.0205), (0.020, 0.0200), (0.060, 0.0120), (0.066, 0.001))]
    D.loft("hammer_m", rows, m["nail"], r)
    return r


def loose(m):
    """The nail in her hand: point at the origin, along +Y."""
    r = HO.empty("anail")
    spike("anailm", m, r, 0.31)
    ball("anailh", (0, 0.312, 0), (0.0150, 0.0045, 0.0150), m["nail"], r, 16)
    return r


def prints(m, par, places, s=1.25):
    """Two cloven hooves burned into the white step. Returns the glow of the embers in them (0..1)."""
    sm = bpy.data.materials.new("scorch")
    sm.use_nodes = True
    nt = sm.node_tree
    nt.nodes.clear()
    N, ln = nt.nodes.new, nt.links.new
    co, le, no, ad, rp, tr_, di, mx, ou = (N(q) for q in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    le.operation, ad.operation, ad.inputs[1].default_value, rp.interpolation_type = "LENGTH", "MULTIPLY_ADD", 0.55, "SMOOTHSTEP"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.0, 6
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value, rp.inputs["To Min"].default_value, rp.inputs["To Max"].default_value = 0.55, 1.10, 0.90, 0.0
    di.inputs["Color"].default_value = (0.020, 0.013, 0.010, 1)
    ln(co.outputs["Object"], le.inputs[0]), ln(co.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], ad.inputs[0]), ln(le.outputs["Value"], ad.inputs[2]), ln(ad.outputs[0], rp.inputs["Value"])
    ln(rp.outputs["Result"], mx.inputs[0]), ln(tr_.outputs[0], mx.inputs[1]), ln(di.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    coal = D.mat("a_coal", (0.004, 0.003, 0.003), 1.0, (0.012, 0.009, 0.008), 90)
    em, gl = V.emit("a_glowp", (1.0, 0.24, 0.03), 0.0)
    out = []
    for x, y, h in places:
        e = HG.empty("print", par, (x, y, 0.0090))
        e.rotation_euler.z = math.radians(h)
        e.scale = (s, s, 1)
        bpy.ops.mesh.primitive_circle_add(vertices=40, radius=1.25, fill_type="NGON")
        o = bpy.context.object
        o.name, o.parent, o.scale = "print_scorch", e, (0.058, 0.080, 1)
        o.data.materials.append(sm)
        for k in (-1, 1):
            for mt, g, z in ((em, 1.10, 0.0004), (coal, 1.0, 0.0008)):
                rows = []
                for q in (1.0, 0.5, 0.01):
                    row = []
                    for i in range(40):
                        a = 2 * PI * i / 40
                        w = 0.0165 * g * (1 + 0.05 * noise.noise((i * 0.7, k, 3)))
                        row.append((k * (0.0275 - 0.0060 * max(0, S(a)) ** 1.5) + C(a) * w * q * (1 - 0.45 * max(0, S(a)) ** 3), S(a) * 0.050 * (g * 0.4 + 0.6) * q, z))
                    rows.append(row)
                D.loft("print_m", rows, mt, e, cap=False)
        out.append(e)
    return out, gl


def beam(name="abeam", col=(1.0, 0.60, 0.24)):
    """A shaft of firelight through a small hole. Returns put(from, to, r0, r1, strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = nt.nodes.new, nt.links.new
    co, sx, rp, lw, pw, mu, m2, em, tr_, ad, ou = (N(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
    ln(co.outputs["Object"], sx.inputs[0]), ln(sx.outputs["Z"], rp.inputs["Value"])
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value, rp.inputs["To Min"].default_value, rp.inputs["To Max"].default_value = 0, 1, 1.0, 0.12
    lw.inputs["Blend"].default_value = 0.5                      # soft at its edge, brightest through the middle
    q = N("ShaderNodeMath")
    q.operation, q.inputs[0].default_value = "SUBTRACT", 1.0
    pw.operation, pw.inputs[1].default_value, mu.operation, m2.operation = "POWER", 1.6, "MULTIPLY", "MULTIPLY"
    ln(lw.outputs["Facing"], q.inputs[1]), ln(q.outputs[0], pw.inputs[0]), ln(pw.outputs[0], mu.inputs[0]), ln(rp.outputs["Result"], mu.inputs[1]), ln(mu.outputs[0], m2.inputs[0]), ln(m2.outputs[0], em.inputs["Strength"])
    ln(tr_.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
    em.inputs["Color"].default_value = (*col, 1)
    o = D.loft(name, [[(C(a), S(a), z) for a in [2 * PI * i / 48 for i in range(48)]] for z in np.linspace(0, 1, 12)], m, None, cap=False)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    base = [v.co.copy() for v in o.data.vertices]

    def put(a=None, b=None, r0=0.008, r1=0.09, k=0.0):
        o.hide_render = o.hide_viewport = k < 0.002
        if k < 0.002:
            return
        a, b = Vector(a), Vector(b)
        for v, p in zip(o.data.vertices, base):
            r = r0 + (r1 - r0) * p.z
            v.co = (p.x * r, p.y * r, p.z)
        o.matrix_world = tr(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (b - a).length, 1))
        m2.inputs[1].default_value = k
    return put


# ---------------------------------------------------------------- the island
DW, DH, DY = 0.46, 1.92, 0.10                                    # half the door, its height, how deep it sits in the wall
PEG = 0.96                                                       # the nail everything hangs on
HANG = PEG - 0.150                                               # the middle of what hangs there
LANE = -0.68
FRONT = -1.30                                                    # the edge of the top step
ROOF = 2.95
CHIM = (-1.25, 1.10)                                             # the chimney on the roof
WELL = (-0.95, -3.55)                                            # the old cistern in the lane


def pave():
    """Island paving: grey slabs, the joints painted white."""
    m = D.mat("a_pave", (0.215, 0.215, 0.220), 0.75, (0.120, 0.122, 0.130), 5, 0.25)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    vo, mr, mx, no, ad = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeVectorMath")
    vo.feature, mx.data_type, ad.operation = "DISTANCE_TO_EDGE", "RGBA", "MULTIPLY_ADD"
    vo.inputs["Scale"].default_value, no.inputs["Scale"].default_value = 2.7, 9.0
    ad.inputs[1].default_value = (0.05, 0.05, 0.0)
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Color"], ad.inputs[0]), nt.links.new(tc.outputs["Object"], ad.inputs[2])
    nt.links.new(ad.outputs[0], vo.inputs["Vector"]), nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.045, 0.065, 1.0, 0.0
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"]), nt.links.new(src, mx.inputs["A"])
    mx.inputs["B"].default_value = (0.560, 0.570, 0.580, 1)
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def mats():
    m = metals()
    m["lime"] = D.mat("a_lime", (0.600, 0.605, 0.610), 0.95, (0.470, 0.480, 0.500), 1.9, 0.18)
    m["limei"] = D.mat("a_limei", (0.560, 0.520, 0.450), 0.95, (0.430, 0.390, 0.330), 2.1, 0.20)
    m["blue"] = D.mat("a_blue", (0.028, 0.120, 0.330), 0.50, (0.018, 0.068, 0.195), 9, 0.35)
    m["blue2"] = D.mat("a_blue2", (0.030, 0.095, 0.240), 0.60, (0.016, 0.050, 0.130), 14, 0.4)
    m["pave"] = pave()
    m["oak"] = D.mat("a_wood", (0.120, 0.078, 0.046), 0.70, (0.055, 0.034, 0.021), 9, 0.5)
    m["pot"] = D.mat("a_clay", (0.290, 0.120, 0.062), 0.85, (0.190, 0.075, 0.040), 7, 0.3)
    m["leaf"] = D.mat("a_leaf", (0.040, 0.085, 0.030), 0.55, (0.022, 0.050, 0.020), 20)
    m["dark"] = D.mat("a_dark", (0.006, 0.006, 0.008), 1.0)
    m["soot"] = D.mat("a_soot", (0.012, 0.010, 0.009), 1.0, (0.020, 0.017, 0.014), 8)
    m["dome"] = D.mat("a_dome", (0.030, 0.100, 0.270), 0.45, (0.022, 0.074, 0.200), 3)
    m["warm"], m["warmb"] = V.emit("a_warm", (1.0, 0.52, 0.17), 2.2)
    m["crack"], m["crackb"] = V.emit("a_crack", (1.0, 0.50, 0.16), 2.5)
    m["floor"] = D.mat("a_floor", (0.190, 0.150, 0.110), 0.80, (0.105, 0.080, 0.058), 3, 0.3)
    m["rug"] = D.mat("a_rug", (0.230, 0.040, 0.030), 0.98, (0.130, 0.024, 0.022), 40, 0.6)
    m["cream"] = D.mat("a_cream", (0.480, 0.440, 0.360), 0.95, (0.380, 0.340, 0.270), 30, 0.4)
    return m


def door(m, par, y, side=1, name="door", gap=0.0):
    """Planks, painted blue again every spring. side 1: seen from -Y (outside), -1: seen from the room."""
    n, w = 5, 2 * DW - 0.02
    it = [(tr((-DW + 0.01 + (k + 0.5) * w / n, y + 0.020 * side, DH / 2 + 0.008 + gap / 2)), (w / n - 0.004, 0.040, DH - 0.035 - gap)) for k in range(n)]
    BI.slabs(name + "p", it, m["blue"], par, 0.0025, 6)
    return it


def outside(sc, m, rng):
    """Everything out of doors. Returns the lamps and the parts that move."""
    r = HO.empty("isle")
    out = dict(root=r)
    w = EI.wall("isle_front", -2.9, 2.3, ROOF + 0.35, [(-DW, DW, 0.0, DH), (1.12, 1.62, 1.02, 1.62)], m["lime"], r, 0.020, 2.0, 0.09, DY + 0.05)
    V.box("isle_out", (0, 0, 0), (0.01, 0.01, 0.01), m["dark"]).parent = r
    # the wall goes round the corner, and up into a low parapet
    for nm, x, a in (("isle_side", 2.3, PI / 2), ("isle_side", -2.9, -PI / 2)):
        q = EI.wall(nm, 0, 4.6, ROOF + 0.35, [], m["lime"], r, 0.020, 7.0 + x, 0.12)
        q.matrix_local = tr((x, 0 if x > 0 else 4.6, 0)) @ rot(a, 4, "Z")
    for (x, y), (sx, sy) in (((-0.30, 0.10), (5.24, 0.26)), ((2.20, 2.3), (0.26, 4.6)), ((-2.80, 2.3), (0.26, 4.6)), ((-0.30, 4.5), (5.24, 0.26))):
        o = V.box("isle_parapet", (x, y, ROOF + 0.355), (sx, sy, 0.10), m["lime"], 0.045)
        o.parent = r
        o = V.box("isle_parapet", (x, y + (0.10 if y < 1 else 0), ROOF + 0.17), (sx, sy - 0.06 if sy < 1 else sy, 0.36), m["lime"], 0.02)
        o.parent = r
    K_ = V.grid("isle_roof", 60, 50, lambda u, v: (-2.8 + 5.0 * u, 0.15 + 4.3 * v, ROOF + 0.02 * V.nz(u * 5, v * 4, 1.0)), m["lime"])
    K_.parent = r
    # the frame, the door, the iron
    BI.slabs("isle_frame", [(tr((s * (DW + 0.0), DY + 0.03, DH / 2)), (0.060, 0.07, DH)) for s in (-1, 1)] + [(tr((0, DY + 0.03, DH + 0.012)), (2 * DW + 0.09, 0.07, 0.066))], m["blue2"], r, 0.002, 2)
    door(m, r, DY + 0.005)
    BI.slabs("isle_sill", [(tr((0, 0.10, -0.012)), (2 * DW + 0.06, 0.34, 0.030))], m["pave"], r, 0.002, 2)
    for z in (0.34, 1.58):
        BI.slabs("isle_hinge", [(tr((-DW + 0.20, DY + 0.000, z)), (0.34, 0.008, 0.038))], m["iron"], r, 0.001, 3)
    BI.slabs("isle_plate", [(tr((DW - 0.085, DY + 0.000, 1.02)), (0.050, 0.008, 0.150))], m["iron"], r, 0.001, 4)
    D.tube("isle_ring", [Vector((DW - 0.085 + 0.036 * C(a), DY - 0.016, 0.985 + 0.036 * S(a))) for a in [2 * PI * i / 16 for i in range(17)]], 0.0055, m["iron"], r)
    D.tube("isle_peg", [Vector((0, DY + 0.02, PEG)), Vector((0, DY - 0.030, PEG + 0.004)), Vector((0, DY - 0.036, PEG + 0.016))], 0.0042, m["nail"], r)
    # firelight: under the door and between two planks
    gl = []
    q = V.box("isle_gap", (0, DY + 0.020, 0.013), (2 * DW - 0.04, 0.02, 0.012), m["crack"], 0.0)
    q.parent = r
    gl.append(q)

    def lamp(name, kind, col, at, aim, size=None, sy=None):
        li = bpy.data.lights.new(name, kind)
        li.color, li.energy = col, 0
        if kind == "AREA":
            li.size = size
            if sy:
                li.shape, li.size_y = "RECTANGLE", sy
        o = bpy.data.objects.new(name, li)
        o.visible_camera = o.visible_glossy = False
        o.matrix_world = tr(at) @ (Vector(aim) - Vector(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        sc.collection.objects.link(o)
        return o
    out["under"] = lamp("isle_under", "AREA", (1.0, 0.50, 0.17), (0, DY - 0.006, 0.030), (0, -1.0, -0.06), 2 * DW - 0.06, 0.030)
    # the small window with its shutters
    V.box("isle_winb", (1.37, DY + 0.10, 1.32), (0.56, 0.02, 0.66), m["warm"], 0).parent = r
    BI.slabs("isle_winf", [(tr((x, DY + 0.05, 1.32)), (0.035, 0.05, 0.60)) for x in (1.137, 1.37, 1.603)] + [(tr((1.37, DY + 0.05, z)), (0.50, 0.05, 0.035)) for z in (1.037, 1.32, 1.603)], m["blue2"], r, 0.002, 8)
    for s in (-1, 1):
        x = 1.37 + s * 0.40
        BI.slabs("isle_shutter", [(tr((x, -0.040, 1.32)) @ rot(s * 0.05, 4, "Z"), (0.255, 0.030, 0.62))] + [(tr((x, -0.058, z)) @ rot(s * 0.05, 4, "Z"), (0.215, 0.014, 0.050)) for z in np.linspace(1.08, 1.56, 7)], m["blue"], r, 0.002, 9)
    # landing and steps, their edges limed every Saturday
    top = V.grid("isle_landing", 60, 50, lambda u, v: (-1.02 + 2.04 * u, FRONT + (0.06 - FRONT) * v, 0.004 * V.nz(u * 9, v * 8, 2.0)), m["pave"])
    top.parent = r
    V.box("isle_doorstep", (0, -0.335, -0.012), (1.22, 0.80, 0.040), m["lime"], 0.012).parent = r
    n = 4
    for k in range(n):
        y0, z = FRONT - 0.34 * k, -0.17 * k
        V.box("isle_step", (0, (y0 + (0.10 if k == 0 else y0 + 0.40)) / 2, z - 0.095), (2.10 + 0.24 * k, (0.10 if k == 0 else y0 + 0.40) - y0, 0.18), m["lime"], 0.022).parent = r
        if k:
            o = V.grid("isle_tread", 50, 10, lambda u, v, k=k, y0=y0, z=z: (-(1.02 + 0.12 * k) + (2.04 + 0.24 * k) * u, y0 + 0.055 + 0.275 * v, z - 0.0005 + 0.003 * V.nz(u * 9, v * 2 + k, 2.0)), m["pave"])
            o.parent = r
    V.box("isle_stepedge", (0, FRONT + 0.028, -0.004), (2.06, 0.055, 0.014), m["lime"], 0.006).parent = r
    lane = V.grid("isle_lane", 180, 120, lambda u, v: (-9 + 18 * u, -7.6 + 7.7 * v, LANE + 0.015 * V.nz(u * 14, v * 7, 3.0)), m["pave"])
    lane.parent = r
    V.box("isle_plinth", (-0.3, 0.02, LANE / 2), (5.3, 0.30, -LANE), m["lime"], 0.05).parent = r
    V.box("isle_block", (-0.3, 2.4, LANE / 2), (5.1, 4.4, -LANE), m["lime"], 0.05).parent = r
    # pots and an oil tin with basil
    ring = lambda cx, cy, z, p, nn=40: [[(cx + C(a) * q, cy + S(a) * q, z + zz) for a in [2 * PI * i / nn for i in range(nn)]] for zz, q in p]    # noqa: E731
    out["pots"] = []
    for cx, cy, z, k, lf in ((0.85, -1.08, 0.0, 1.0, 26), (0.56, -1.14, 0.0, 0.72, 20)):
        D.loft("isle_pot", ring(cx, cy, z, [(0, 0.085 * k), (0.01, 0.09 * k), (0.19 * k, 0.125 * k), (0.195 * k, 0.142 * k), (0.235 * k, 0.145 * k), (0.235 * k, 0.122 * k), (0.20 * k, 0.118 * k), (0.199 * k, 0.001)]), m["pot"], r)
        bm = bmesh.new()
        for i in range(int(150 * k * lf / 24)):                 # basil, clipped into a ball
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.25, 1))).normalized()
            p = Vector((cx, cy, z + 0.235 * k + 0.115 * k)) + d * 0.150 * k * rng.uniform(0.75, 1.0)
            e = d.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized() * 0.017
            g = (d + Vector((0, 0, 0.5))).normalized() * 0.030
            v = [bm.verts.new(x) for x in (p - g * 0.2, p + e + g * 0.4, p + g, p - e + g * 0.4)]
            bm.faces.new(v)
        D.obj("isle_basil", bm, m["leaf"], r)
        ball("isle_basilb", (cx, cy, z + 0.35 * k), (0.115 * k, 0.115 * k, 0.110 * k), m["leaf"], r, 18)
    # the cistern in the lane
    wx, wy = WELL
    o = D.loft("isle_well", ring(wx, wy, LANE, [(-0.05, 0.53), (0.20, 0.50), (0.27, 0.495), (0.30, 0.47), (0.30, 0.40), (0.27, 0.375), (-0.05, 0.37), (-0.40, 0.37)], 80), m["lime"], r, cap=False)
    V.box("isle_welld", (wx, wy, LANE - 0.0), (0.70, 0.70, 0.012), m["dark"], 0).parent = r
    lid = out["lid"] = HG.empty("isle_lid", r, (wx + 0.46, wy, LANE + 0.312))     # it turns up on this edge
    BI.slabs("isle_lidp", [(tr((-0.46, -0.36 + 0.144 * k, 0.018)), (2 * math.sqrt(max(0.01, 0.46 ** 2 - (-0.36 + 0.144 * k) ** 2)), 0.138, 0.036)) for k in range(6)] + [(tr((-0.46 + q, 0, 0.044)), (0.075, 0.70, 0.022)) for q in (-0.22, 0.22)], m["oak"], lid, 0.004, 5)
    # chimney
    cx, cy = CHIM
    V.box("isle_chim", (cx, cy, ROOF + 0.42), (0.46, 0.46, 0.90), m["lime"], 0.045).parent = r
    o = D.loft("isle_chimt", ring(cx, cy, ROOF + 0.86, [(-0.02, 0.245), (0.05, 0.255), (0.09, 0.235), (0.10, 0.165), (0.05, 0.140), (-0.02, 0.135)], 60), m["lime"], r, cap=False)
    V.box("isle_chimd", (cx, cy, ROOF + 0.880), (0.30, 0.30, 0.01), m["soot"], 0).parent = r
    out["chimlamp"] = lamp("isle_chim", "POINT", (1.0, 0.42, 0.12), (cx, cy, ROOF + 0.93), (cx, cy, ROOF + 2))
    out["chimlamp"].data.shadow_soft_size = 0.05
    village(m, rng, r)
    return out


def house(m, r, x, y, z, w, d, h, rng, lit=0.35, dome=False, turn=0.0):
    M = tr((x, y, z)) @ rot(turn, 4, "Z")
    o = V.box("vil_house", (0, 0, 0), (w, d, h + 6), m["lime"], 0.07)
    o.matrix_world = M @ tr((0, 0, h / 2 - 3))
    o.parent = r
    o = V.box("vil_edge", (0, 0, 0), (w + 0.10, d + 0.10, 0.16), m["lime"], 0.06)
    o.matrix_world = M @ tr((0, 0, h + 0.03))
    o.parent = r
    for sd in range(4):                                         # small windows and blue doors on every side
        a = sd * PI / 2
        ww, dd = (w, d) if sd % 2 == 0 else (d, w)
        for k in range(max(1, int(ww / 1.7))):
            if rng.random() < 0.72:
                u = -ww / 2 + (k + 0.5) * ww / max(1, int(ww / 1.7)) + rng.uniform(-0.2, 0.2)
                zz = h - rng.uniform(0.9, 1.2)
                on = rng.random() < lit
                q = V.box("vil_win", (0, 0, 0), (0.42, 0.03, 0.55), m["warm"] if on else m["dark"], 0)
                q.matrix_world = M @ rot(a, 4, "Z") @ tr((u, -dd / 2 - 0.006, zz))
                q.parent = r
                q = V.box("vil_winf", (0, 0, 0), (0.035, 0.05, 0.55), m["blue2"], 0)
                q.matrix_world = M @ rot(a, 4, "Z") @ tr((u, -dd / 2 - 0.012, zz))
                q.parent = r
    if dome:
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=60, v_segments=34, radius=1.0, matrix=Matrix.Diagonal((w * 0.40, w * 0.40, w * 0.40, 1)))
        q = D.obj("vil_dome", bm, m["dome"], r)
        q.matrix_world = M @ tr((0, 0, h + 0.35))
        rows = [[(C(a) * w * 0.415, S(a) * w * 0.415, zz) for a in [2 * PI * i / 50 for i in range(50)]] for zz in (h - 0.1, h + 0.42)]
        q = D.loft("vil_drum", rows, m["lime"], r)
        q.matrix_world = M
        for sz, at in (((0.07, 0.07, 0.62), 0.31), ((0.36, 0.07, 0.07), 0.40)):
            q = V.box("vil_cross", (0, 0, 0), sz, m["lime"], 0.01)
            q.matrix_world = M @ tr((0, 0, h + 0.35 + w * 0.40 + at))
            q.parent = r


def village(m, rng, r):
    """The hill falls to the sea in front (-Y) and to the left; the rest of the village climbs behind the house and beside the lane."""
    V.grid("vil_hill", 90, 90, lambda u, v: (-70 + 140 * u, -46 + 110 * v, hill(-70 + 140 * u, -46 + 110 * v) - 0.25), D.mat("a_earth", (0.115, 0.105, 0.088), 1.0, (0.060, 0.058, 0.052), 0.5, 0.4)).parent = r
    sea = D.mat("a_sea", (0.004, 0.012, 0.026), 0.16, (0.003, 0.009, 0.020), 2)
    nt = sea.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.5
    no, bp, tc = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeTexCoord")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 6, 0.55, 0.8
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], bp.inputs["Height"]), nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    V.grid("vil_sea", 2, 2, lambda u, v: (-900 + 1800 * u, -1200 + 1500 * v, 0 * u - 17.0), sea).parent = r
    spots = []

    def free(x, y, w):
        return all(max(abs(x - a), abs(y - b_)) > (w + c) / 2 + 0.45 for a, b_, c in spots) and not (-6.5 < y < 1.0 and -9 < x < 9) and not (-3.6 < x < 3.0 and -1 < y < 5.6)
    fixed = [(-5.4, 2.6, 4.2, 3.4, 2.7, False), (5.2, 3.2, 4.4, 3.8, 3.5, False), (0.6, 8.8, 5.0, 4.0, 3.4, False), (-7.2, 9.8, 5.2, 5.2, 3.2, True), (-3.8, -9.4, 4.4, 3.6, 2.6, False), (2.2, -9.8, 4.2, 3.8, 2.4, False), (7.6, -9.2, 4.6, 3.8, 2.7, False), (-9.2, -9.6, 4.6, 4.0, 2.6, False)]
    for x, y, w, d, h, dm in fixed:
        spots.append((x, y, max(w, d)))
        house(m, r, x, y, hill(x, y), w, d, h, rng, 0.45, dm)
    for _ in range(900):
        if len(spots) > 62:
            break
        x, y = rng.uniform(-40, 40), rng.uniform(-30, 42)
        w = rng.uniform(3.0, 5.6)
        if free(x, y, w):
            spots.append((x, y, w))
            house(m, r, x, y, hill(x, y), w, w * rng.uniform(0.75, 1.0), rng.uniform(2.4, 4.0), rng, 0.30, rng.random() < 0.07, 0.0)


def hill(x, y):
    """The lane is level; behind it the ground climbs, in front it falls away."""
    if isinstance(x, np.ndarray):
        return np.array([hill(a, b) for a, b in zip(x, y)])
    up = 0.34 * max(0.0, y - 4.5) + 0.02 * abs(x)
    dn = 0.42 * max(0.0, -y - 7.2)
    e = 1.4 * noise.noise((x * 0.05, y * 0.05, 3.0)) * min(1, max(0, abs(y) - 7) / 6)
    side = 0.16 * max(0.0, abs(x) - 9.0) * (1 if x > 0 else -1)
    return LANE + max(-20.0, up - dn + e + side)


def stars(sc, n=700, seed=2):
    """Small lights far away, brighter ones rarer."""
    rng = random.Random(seed)
    em, b = V.emit("a_star", (0.80, 0.90, 1.0), 2.0)
    bm = bmesh.new()
    for _ in range(n):
        a, z = rng.uniform(0, 2 * PI), rng.uniform(0.06, 1.0)
        d = Vector((C(a) * math.sqrt(1 - z * z), S(a) * math.sqrt(1 - z * z), z))
        s = 0.35 * (0.6 + 1.6 * rng.random() ** 5)
        u = d.orthogonal().normalized()
        v = d.cross(u)
        c = d * 420
        bm.faces.new([bm.verts.new(c + (u * C(q) + v * S(q)) * s) for q in (0, PI / 2, PI, 3 * PI / 2)])
    o = D.obj("a_stars", bm, em, None)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o, b


# ---------------------------------------------------------------- the tree that holds up the world
def cavern(sc, m, rng):
    r = HO.empty("cave", )
    r.location = (TX, 0, 0)
    bark = D.mat("a_bark", (0.150, 0.098, 0.062), 0.95, (0.040, 0.026, 0.018), 3.0, 0.9)
    wood = D.mat("a_heart", (0.480, 0.260, 0.110), 0.80, (0.330, 0.160, 0.062), 9, 0.4)
    stone = D.mat("a_cave", (0.085, 0.072, 0.064), 0.95, (0.036, 0.031, 0.030), 1.3, 0.9)
    R0 = 1.55

    def rad(a, z):
        fl = 1 + 0.75 * math.exp(-max(0, z) / 0.55) + 0.55 * math.exp((z - 6.6) / 1.1)
        rd = 0.10 * S(a * 7 + 1.5 * noise.noise((C(a), S(a), z * 0.25)) + z * 0.35) + 0.055 * S(a * 17 + 2 * noise.noise((C(a) * 2, S(a) * 2, z * 0.5)) + z * 0.6)
        root = 0.32 * max(0, S(a * 5 + 0.6)) * math.exp(-max(0, z) / 0.35)
        return R0 * (fl + rd + root) + 0.10 * noise.noise((C(a) * 3, S(a) * 3, z * 1.6))
    n = 260
    cut = lambda y: 0.545 + 0.17 * max(0.0, min(1.0, (0.62 - y) / 2.2))    # noqa: E731    the wedge: open in front, almost shut at the back
    rows = []
    for j in range(16):                                         # the stump
        z = -0.15 + (0.505 + 0.15) * j / 15
        rows.append([(C(a) * rad(a, z), S(a) * rad(a, z), z) for a in [2 * PI * i / n for i in range(n)]])
    D.loft("cave_stump", rows, bark, r)
    o = D.loft("cave_cut", [[(C(a) * rad(a, 0.505) * q, S(a) * rad(a, 0.505) * q, 0.506 + 0.004 * noise.noise((C(a) * q * 9, S(a) * q * 60, 1))) for a in [2 * PI * i / n for i in range(n)]] for q in (0.985, 0.6, 0.3, 0.002)], wood, r, cap=False)
    rows = []
    for j in range(110):                                        # the trunk
        u = j / 109
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            q = rad(a, 0.6)
            z0 = cut(S(a) * q)
            z = z0 + (7.4 - z0) * u ** 1.25
            q = rad(a, z)
            row.append((C(a) * q, S(a) * q, z))
        rows.append(row)
    D.loft("cave_trunk", rows, bark, r)
    rows = []
    for q in (0.985, 0.6, 0.3, 0.002):
        rows.append([(C(a) * rad(a, 0.6) * q, S(a) * rad(a, 0.6) * q, cut(S(a) * rad(a, 0.6) * q) - 0.002) for a in [2 * PI * i / n for i in range(n)]])
    D.loft("cave_cut", rows, wood, r, cap=False)
    core = [[(C(a) * 0.95, 0.98 + S(a) * 0.36, z) for a in [2 * PI * i / 60 for i in range(60)]] for z in (0.49, 0.60)]
    D.loft("cave_core", core, wood, r)
    for k in range(11):                                         # boughs that hold the roof
        a = 2 * PI * k / 11 + rng.uniform(-0.2, 0.2)
        L_ = rng.uniform(3.4, 5.4)
        p = [Vector((C(a) * 0.9, S(a) * 0.9, 4.6 + rng.uniform(-0.5, 0.6))), Vector((C(a) * 2.2, S(a) * 2.2, 6.0)), Vector((C(a + 0.15) * L_ * 0.75, S(a + 0.15) * L_ * 0.75, 6.9)), Vector((C(a + 0.2) * L_, S(a + 0.2) * L_, 7.6))]
        taper("cave_bough", p, 0.62, 0.20, bark, r, 40, 26, 0.05)
    f = lambda u, v: (-14 + 28 * u, -10 + 22 * v)    # noqa: E731
    V.grid("cave_roof", 120, 100, lambda u, v: (*f(u, v), 7.35 + 0.8 * V.nz(u * 14, v * 11, 1.0) + 0.3 * V.nz(u * 40, v * 30, 1.0) - 0.030 * ((-14 + 28 * u) ** 2 + (-10 + 22 * v) ** 2) * 0.9), stone).parent = r
    V.grid("cave_floor", 120, 100, lambda u, v: (*f(u, v), -0.03 + 0.10 * V.nz(u * 12, v * 10, 5.0) * np.clip((np.hypot(*f(u, v)) - 3.4) / 2, 0, 1) + 0.03 * V.nz(u * 60, v * 50, 5.0) + 0.012 * np.clip(np.hypot(*f(u, v)) - 5, 0, 9) ** 2), stone).parent = r
    # sawdust in heaps
    dust = D.mat("a_dust", (0.520, 0.310, 0.140), 1.0, (0.380, 0.215, 0.095), 60, 0.5)
    for s in (-1, 1):
        V.grid("cave_heap", 50, 50, lambda u, v, s=s: ((s * 1.25) + (u - 0.5) * 2.2, -1.9 + (v - 0.5) * 1.6, 0.46 * np.exp(-(((u - 0.5) / 0.24) ** 2 + ((v - 0.5) / 0.24) ** 2)) - 0.035 + 0.02 * V.nz(u * 14, v * 14, 2.0 + s)), dust).parent = r
    # the saw
    saw = HG.empty("cave_saw", r, (0, 0.10, 0.532))
    pts, nt_ = [], 150
    for i in range(nt_ + 1):
        x = -2.75 + 5.5 * i / nt_
        pts.append((x, 0.150 + 0.05 * (1 - (x / 2.75) ** 2) + (0.045 if i % 2 else 0.0), 0.0))
    for i in range(nt_, -1, -1):
        x = -2.75 + 5.5 * i / nt_
        pts.append((x, -0.02 - 0.04 * (1 - (x / 2.75) ** 2), 0.0))
    k = 2 * nt_ + 2
    v = [(x, y, z + q) for q in (-0.003, 0.003) for x, y, z in pts]
    fa = []
    for i in range(nt_):
        fa += [(i, i + 1, k - 2 - i, k - 1 - i), (k + i, 2 * k - 1 - i, 2 * k - 2 - i, k + i + 1)]
    fa += [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]
    EI.solid("cave_blade", v, fa, m["nail"], saw, False)
    for s in (-1, 1):
        D.tube("cave_grip", [Vector((s * 2.76, 0.05, -0.16)), Vector((s * 2.76, 0.05, 0.0)), Vector((s * 2.76, 0.05, 0.17))], 0.017, m["oak"], saw)
    return dict(root=r, saw=saw)


# ---------------------------------------------------------------- her room
RW, RD, RH = 2.05, 1.75, 2.45                                    # half the room, height
DX = 0.62                                                        # the door in the far wall (+Y)


class Room:
    """Origin RX. The door in the wall at +Y, the hearth at -X."""

    def __init__(self, sc, m, rng):
        r = self.root = HO.empty("room")
        r.location = (RX, 0, 0)
        w = EI.wall("room_front", -RW, RW, RH, [(DX - DW, DX + DW, 0, DH)], m["limei"], r, 0.018, 3.0, 0.07, 0.30)
        w.matrix_local = tr((0, RD, 0))
        # the wall is as thick as an arm is long: solid behind the plaster
        BI.slabs("room_block", [(tr((x, RD + 0.33, z)), (a, 0.10, b)) for x, z, a, b in ((-RW / 2 + (DX - DW) / 2 - 0.15, RH / 2, RW + DX - DW + 0.3, RH), ((DX + DW + RW) / 2 + 0.15, RH / 2, RW - DX - DW + 0.3, RH), (DX, (DH + RH) / 2 + 0.02, 2 * DW + 0.2, RH - DH))], m["dark"], r, 0.001)
        EI.wall("room_side", -RD - 0.6, RD, RH, [], m["limei"], r, 0.018, 9.0, 0.10).matrix_local = tr((RW, 0, 0)) @ rot(-PI / 2, 4, "Z")
        HX = self.hx = -RW                                      # the hearth wall
        EI.wall("room_left", -RD, RD + 0.6, RH, [(-0.62, 0.50, 0.30, 1.05)], m["limei"], r, 0.018, 5.0, 0.08, 0.42).matrix_local = tr((HX, 0, 0)) @ rot(PI / 2, 4, "Z")
        V.grid("room_floor", 90, 80, lambda u, v: (-RW - 0.2 + (2 * RW + 0.4) * u, -RD - 1.2 + (2 * RD + 1.65) * v, 0.006 * V.nz(u * 9, v * 9, 4.0)), m["floor"]).parent = r
        V.box("room_ceil", (0, -0.2, RH + 0.10), (2 * RW + 0.6, 2 * RD + 1.6, 0.06), m["limei"], 0).parent = r
        for k in range(8):
            y = -RD - 0.4 + k * 0.56
            HO.log("room_beam", (-RW - 0.1, y, RH + 0.01), (RW + 0.1, y, RH + 0.01), 0.055, m["oak"], k, None, m["oak"], r)
        # the hearth: a raised stone, a rounded hood
        V.box("room_hstone", (HX + 0.16, 0.06, 0.15), (0.62, 1.36, 0.30), m["limei"], 0.05).parent = r
        V.box("room_hback", (HX - 0.40, 0.06, 0.70), (0.06, 1.4, 1.0), m["soot"], 0).parent = r
        for y in (-0.55, 0.67):
            V.box("room_hbackb", (HX - 0.20, y, 0.70), (0.42, 0.04, 1.0), m["soot"], 0).parent = r
        rows = []
        for j in range(26):
            u = j / 25
            z = 1.05 + (RH - 1.0) * u
            d, wd = 0.40 - 0.20 * ease(u, 0, 0.75), 0.74 - 0.36 * ease(u, 0, 0.8)
            rows.append([(HX - 0.04 + d * max(0.0, S(PI * i / 40)) ** 0.55 * (1 + 0.012 * noise.noise((i * 0.2, z * 3, 2))), 0.06 - wd * C(PI * i / 40), z) for i in range(41)])
        D.loft("room_hood", rows, m["limei"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = -0.03
        V.box("room_mantel", (HX + 0.20, 0.06, 1.060), (0.52, 1.62, 0.060), m["oak"], 0.012).parent = r
        cream, blue = m["cream"], m["blue2"]
        for k, (y, q) in enumerate(((-0.52, 0.085), (0.02, 0.100), (0.55, 0.080))):   # plates and a jug on the mantel
            e = HG.empty("room_plate", r, (HX + 0.30 - 0.05, y, 1.092 + q))
            e.rotation_euler = (0, PI / 2 - 0.22, 0)
            for a_, b_, mt in ((0.0, 0.62, cream), (0.62, 0.90, blue), (0.90, 1.0, cream)):
                D.loft("room_platem", [[(C(t) * q * p, S(t) * q * p, 0.014 * max(0, (p - 0.6) / 0.4)) for t in [2 * PI * i / 50 for i in range(50)]] for p in np.linspace(max(a_, 0.003), b_, 6)], mt, e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        em, _ = V.emit("room_ember", (1.0, 0.14, 0.015), 1.8)
        logm = D.mat("a_log", (0.036, 0.022, 0.014), 1.0, (0.012, 0.009, 0.007), 12, 0.9)
        for k, (a, b_, q) in enumerate((((-0.20, -0.30, 0.36), (-0.16, 0.40, 0.37), 0.052), ((-0.30, -0.22, 0.37), (-0.26, 0.36, 0.36), 0.045), ((-0.24, -0.16, 0.46), (-0.18, 0.30, 0.42), 0.044))):
            HO.log("room_log", (HX + a[0], a[1], a[2]), (HX + b_[0], b_[1], b_[2]), q, logm, k, None, logm, r)
        me = D.rock_mesh(random.Random(3), em, 0.8)
        for k in range(60):
            o = D.put(me, HX - 0.20 + rng.gauss(0, 0.06), 0.05 + rng.gauss(0, 0.17), 0.31 + rng.uniform(0, 0.05), rng.uniform(0.010, 0.022), rng.uniform(0, 6))
            o.name, o.parent = "room_emb", r
        fm, self.fmb = V.emit("room_flamem", (1.0, 0.33, 0.045), 3.0)
        self.flames = []
        for k in range(13):
            h = rng.uniform(0.16, 0.36)
            e = HG.empty("room_flame", r, (HX - 0.20 + rng.gauss(0, 0.035), 0.05 + rng.gauss(0, 0.13), 0.38))
            ph = rng.uniform(0, 6)
            rows = []
            for i in range(14):
                u = i / 13
                q = 0.034 * S(PI * min(1, u * 0.80 + 0.16)) ** 1.2 * (1 - u) ** 0.35 + 0.0004
                ox = 0.024 * S(ph + u * 5) * u
                rows.append([(ox * 0.4 + C(t) * q * 0.55, ox + S(t) * q, h * u) for t in [2 * PI * j / 14 for j in range(14)]])
            D.loft("room_flamem", rows, fm, e)
            self.flames.append((e, ph))

        def lamp(name, kind, col, at, aim=None, size=0.1, sy=None):
            li = bpy.data.lights.new(name, kind)
            li.color, li.energy = col, 0
            if kind == "AREA":
                li.size = size
                if sy:
                    li.shape, li.size_y = "RECTANGLE", sy
            else:
                li.shadow_soft_size = size
            o = bpy.data.objects.new(name, li)
            o.visible_camera = o.visible_glossy = False
            q = tr(Vector(at) + Vector((RX, 0, 0)))
            o.matrix_world = q @ Vector(aim).to_track_quat("-Z", "Y").to_matrix().to_4x4() if aim else q
            sc.collection.objects.link(o)
            return o
        self.cool = lamp("room_cool", "AREA", (0.50, 0.66, 1.0), (1.3, -1.2, 2.1), (-0.35, 1.0, -0.45), 1.2)
        self.fire = lamp("room_fire", "POINT", (1.0, 0.50, 0.19), (HX + 0.02, 0.05, 0.62), None, 0.10)
        self.froom = lamp("room_glow", "AREA", (1.0, 0.54, 0.24), (HX + 0.46, 0.05, 0.70), (1.0, 0.12, 0.16), 0.55)
        # the door from inside: boards, two rails, a thumb latch
        e = self.d = HG.empty("room_door", r, (DX, RD + 0.20, 0))
        dm = dict(m)
        door(dm, e, 0.0, 1, "room_door", 0.022)
        BI.slabs("room_rail", [(tr((0, -0.012, z)), (2 * DW - 0.08, 0.026, 0.105)) for z in (0.34, 1.58)], m["blue"], e, 0.002, 6)
        BI.slabs("room_frame", [(tr((s * (DW + 0.0), 0.01, DH / 2)), (0.060, 0.08, DH)) for s in (-1, 1)] + [(tr((0, 0.01, DH + 0.012)), (2 * DW + 0.09, 0.08, 0.066))], m["blue2"], e, 0.002, 2)
        lx, lz = -(DW - 0.085), 1.02
        BI.slabs("room_latchp", [(tr((lx, -0.006, lz)), (0.050, 0.010, 0.170))], m["iron"], e, 0.001, 4)
        BI.slabs("room_keep", [(tr((-DW - 0.004, -0.034, lz + 0.006)), (0.034, 0.030, 0.090))], m["iron"], e, 0.001, 5)
        BI.slabs("room_keep", [(tr((-DW + 0.012, -0.052, lz - 0.012)), (0.012, 0.012, 0.050))], m["iron"], e, 0.001, 6)
        b = self.bar = HG.empty("room_bar", e, (lx + 0.155, -0.020, lz + 0.010))    # turns on its far end
        BI.slabs("room_barm", [(tr((-0.150, 0, 0)), (0.330, 0.012, 0.026))], m["iron"], b, 0.0008, 7)
        ball("room_pin", (0, -0.008, 0), (0.011, 0.007, 0.011), m["iron"], b, 14)
        self.tongue = HG.empty("room_tongue", e, (lx, -0.012, lz - 0.028))          # what the thumb outside pushes up
        BI.slabs("room_tonguem", [(tr((0, -0.018, 0)), (0.016, 0.046, 0.008))], m["iron"], self.tongue, 0.0006, 8)
        # moonlight under the door, and who stands in it
        self.gap = lamp("room_gap", "AREA", (0.55, 0.70, 1.0), (DX, RD + 0.80, 0.090), (0, -1.0, -0.075), 2 * DW + 0.4, 0.05)
        self.slit = V.box("room_slit", (DX, RD + 0.262, 0.026), (2 * DW - 0.03, 0.006, 0.056), V.emit("room_slitm", (0.50, 0.66, 1.0), 0.55)[0], 0)
        self.slit.parent = r
        self.feet = []
        for s in range(4):
            o = ball("room_foot", (0, 0, 0), (0.036, 0.055, 0.060), m["dark"], None, 18)
            self.feet.append(o)
        # a rush chair, a rug, a low table with a lamp gone out, a striped blanket at the foot of my bed
        c = self.chair = HO.empty("room_chair")      # its seat is hidden under her skirt
        for sx in (-1, 1):
            D.tube("chair_post", [Vector((sx * 0.27, 0.32, 0)), Vector((sx * 0.27, 0.33, 0.42)), Vector((sx * 0.265, 0.39, 1.00))], 0.018, m["blue"], c)
            D.tube("chair_leg", [Vector((sx * 0.25, -0.15, 0)), Vector((sx * 0.25, -0.15, 0.42))], 0.018, m["blue"], c)
        for z in (0.62, 0.77, 0.92):
            V.box("chair_slat", (0, 0.335 + 0.06 * (z - 0.42) / 0.58, z), (0.52, 0.016, 0.060), m["blue"], 0.005).parent = c
        V.box("chair_seat", (0, 0.07, 0.395), (0.54, 0.46, 0.035), D.mat("a_rush", (0.300, 0.220, 0.105), 0.9, (0.190, 0.135, 0.062), 60, 0.5), 0.012).parent = c
        rug = V.grid("room_rug", 60, 90, lambda u, v: (-0.55 + 1.5 * u, -0.95 + 2.1 * v, 0.010 + 0.004 * V.nz(u * 9, v * 12, 6.0)), m["rug"])
        rug.parent = r
        for k in range(5):
            V.grid("room_rugs", 40, 4, lambda u, v, k=k: (-0.545 + 1.49 * u, -0.85 + 0.45 * k + 0.05 * v, 0.0135 + 0.004 * V.nz(u * 9, (-0.85 + 0.45 * k + 0.05 * v + 0.95) / 2.1 * 12, 6.0)), m["cream"] if k % 2 else m["blue2"]).parent = r
        bl = self.bed = HO.empty("room_bed")
        f = lambda u, v: 0.30 + 0.115 * np.exp(-(((u - 0.36) / 0.085) ** 2 + ((v - 0.72) / 0.12) ** 2)) + 0.125 * np.exp(-(((u - 0.56) / 0.085) ** 2 + ((v - 0.76) / 0.12) ** 2)) + 0.05 * np.exp(-(((u - 0.46) / 0.20) ** 2)) * (v < 0.86) * np.clip((0.86 - v) * 6, 0, 1) + 0.010 * V.nz(u * 9, v * 7, 7.0) - 0.42 * np.clip((v - 0.90) / 0.10, 0, 1) ** 1.6 - 0.30 * np.clip((np.abs(u - 0.5) - 0.44) / 0.06, 0, 1) ** 1.6    # noqa: E731
        V.grid("room_blanket", 120, 120, lambda u, v: (-0.55 + 1.1 * u, -0.9 + 1.0 * v, f(u, v)), m["cream"]).parent = bl
        for k in range(8):
            V.grid("room_blankets", 120, 6, lambda u, v, k=k: (-0.55 + 1.1 * u, -0.9 + 0.10 * k + 0.035 * v + 0.05, f(u, 0.10 * k + 0.035 * v + 0.05) + 0.0035), m["rug"] if k % 2 else m["blue2"]).parent = bl
        # a niche with a small icon lamp by the door
        V.box("room_shelf", (-0.42, RD - 0.075, 1.45), (0.34, 0.15, 0.028), m["oak"], 0.005).parent = r
        self.lampglass, self.lgb = V.emit("room_lampg", (1.0, 0.10, 0.03), 1.4)
        D.loft("room_lamp", [[(-0.42 + C(a) * q, RD - 0.080 + S(a) * q, 1.465 + z) for a in [2 * PI * i / 30 for i in range(30)]] for z, q in ((0, 0.016), (0.004, 0.024), (0.012, 0.012), (0.024, 0.030), (0.060, 0.034), (0.066, 0.030), (0.040, 0.004))], self.lampglass, r)
        self.icon = lamp("room_icon", "POINT", (1.0, 0.16, 0.05), (-0.42, RD - 0.09, 1.56), None, 0.03)
        for k, (x, q, z) in enumerate(((-0.52, 0.045, 1.60), (-0.33, 0.036, 1.58))):
            V.box("room_iconb", (x, RD - 0.028, z), (q * 2, 0.016, q * 2.7), BI._metal(D.mat(f"a_gold{k}", (0.56, 0.34, 0.10), 0.35, (0.30, 0.15, 0.05), 24, 0.3), 0.8), 0.003).parent = r
        # strings of onions and garlic on the wall
        on = D.mat("a_onion", (0.420, 0.190, 0.060), 0.35, (0.300, 0.110, 0.036), 24, 0.1)
        for x, mt in ((-1.10, on), (-1.28, m["cream"])):
            D.tube("room_string", [Vector((x, RD - 0.035, 1.86)), Vector((x, RD - 0.055, 1.30))], 0.006, m["oak"], r)
            for i in range(16):
                a = i * 2.4
                ball("room_onion", (x + 0.036 * C(a), RD - 0.075 - 0.020 * S(a), 1.76 - 0.030 * i), (0.030, 0.030, 0.027), mt, r, 14)

    def set(self, t, k=1.0, latch=0.0, feet=None):
        """k: the fire; latch 0..1; feet: where the one outside stands (across the door, -0.4..0.4) or None."""
        f = 1 + 0.10 * S(t * 11.0) + 0.07 * S(t * 17.3 + 1) + 0.05 * S(t * 29 + 2)
        self.fire.data.energy, self.froom.data.energy = 26 * f * k, 34 * f * k
        for e, ph in self.flames:
            e.scale = (1, 1, k * (0.85 + 0.30 * S(t * 9 + ph) * S(t * 5.3 + 2 * ph) + 0.12 * S(t * 23 + ph)))
        self.icon.data.energy = 0.55 * (1 + 0.06 * S(t * 7))
        self.cool.data.energy = 16
        self.gap.data.energy = 320
        self.bar.rotation_euler.y = 0.150 * latch
        self.tongue.location.z = 1.02 - 0.028 + 0.034 * latch
        self.tongue.rotation_euler.x = 0.25 * latch
        for i, o in enumerate(self.feet):                       # two in the light, two flat ones right behind the crack
            fl = i > 1
            o.matrix_world = tr((RX + DX + feet + (-0.085, 0.085)[i % 2], RD + (0.251 if fl else 0.36 + 0.03 * i), 0.055)) @ Matrix.Diagonal((1.2, 0.09 if fl else 1, 1, 1)) if feet is not None else FAR

    def off(self):
        for o in (self.fire, self.froom, self.icon, self.gap, self.cool):
            o.data.energy = 0

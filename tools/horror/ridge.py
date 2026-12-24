"""A log cabin on a ridge in the Appalachians (Nightmare Minutes EP39): Grandma's rules on the door, a window that is still open, two trees in the
yard, rotten wood that glows, and a dead chestnut that has learned to cry. The room looks out along +Y; the front wall stands at y = FW.
The other place in the woods is at x = GX."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import barbe as A
import belle as P
import birch as BI
import breizh as BZ
import detail as D
import eire as E
import hag as H
import machi as MA
import rider as R
import station as Q
import timber as TI
import village as V
import wheat as W

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
ROOT = Path(__file__).resolve().parents[2]
FW, GX, YZ = 2.2, 60.0, -0.45                                   # front wall, glowing woods, height of the yard
WIN, DOOR = (-1.15, -0.35, 0.95, 1.78), (0.30, 1.14, 2.02)      # x0 x1 z0 z1; x0 x1 z1
YARD = ((-3.35, 9.6), (0.10, 11.2))                             # the two trees that belong here
THIRD = (-1.45, 6.9)
BED, STUMP, CROOK = Vector((GX + 0.05, 6.0, 0.0)), Vector((GX + 1.22, 6.75, 0.0)), Vector((GX + 0.22, 7.75, 0.0))
HOLE = 1.52                                                     # height of the knothole
ease, fam, show, bx, lathe = A.ease, A.fam, A.show, A.bx, A.lathe


def mats():
    m = A.mats()
    g, n, wood = Q.gloss, D.mat, E._straw
    note = P.paper("r_note", "rules", 0.9, (0.6, 0.55, 0.42))
    m.update(
        logx=wood("r_logx", (0.230, 0.140, 0.078), (0.120, 0.068, 0.036), (1.4, 16.0, 16.0)), logy=wood("r_logy", (0.230, 0.140, 0.078), (0.120, 0.068, 0.036), (16.0, 1.4, 16.0)), chink=n("r_chink", (0.300, 0.265, 0.215), 0.95, (0.230, 0.200, 0.160), 14, 0.3),
        plankz=wood("r_plankz", (0.180, 0.104, 0.056), (0.092, 0.050, 0.027), (18.0, 18.0, 1.2)), planky=wood("r_planky", (0.165, 0.098, 0.056), (0.085, 0.048, 0.027), (18.0, 1.2, 18.0)), porch=wood("r_porch", (0.135, 0.105, 0.078), (0.070, 0.053, 0.039), (18.0, 1.2, 18.0)), porchx=wood("r_porchx", (0.135, 0.105, 0.078), (0.070, 0.053, 0.039), (1.2, 18.0, 18.0)),
        note=note, rag=n("r_rag", (0.250, 0.100, 0.075), 1.0, (0.085, 0.090, 0.110), 22, 0.5), ging=TI.plaid("r_ging", (0.50, 0.44, 0.34), (0.28, 0.085, 0.070), 0.055), quilt=TI.plaid("r_quilt", (0.30, 0.105, 0.080), (0.105, 0.130, 0.170), 0.16),
        grass=n("r_grass", (0.030, 0.050, 0.030), 0.9, (0.016, 0.028, 0.018), 7, 0.2), soil=n("r_soil", (0.052, 0.046, 0.032), 1.0, (0.026, 0.026, 0.019), 5, 0.6), leaf=n("r_leaf", (0.030, 0.056, 0.034), 0.8, (0.014, 0.028, 0.019), 6, 0.1), fernm=n("r_fern", (0.042, 0.082, 0.046), 0.75, (0.022, 0.046, 0.028), 9, 0.1), litter=n("r_litter", (0.110, 0.066, 0.034), 0.9, (0.055, 0.034, 0.020), 20, 0.3),
        bark1=TI._bark("r_bark1", (0.150, 0.128, 0.102), (0.070, 0.060, 0.050), 9.0, 0.7), rot_=TI._bark("r_rot", (0.115, 0.082, 0.052), (0.050, 0.036, 0.024), 11.0, 0.6), woodin=n("r_in", (0.250, 0.160, 0.088), 0.9, (0.130, 0.080, 0.045), 26, 0.4),
        gdress=n("r_gdress", (0.130, 0.165, 0.205), 0.92, (0.095, 0.122, 0.155), 60, 0.25), gcardi=n("r_gcardi", (0.470, 0.370, 0.240), 0.95, (0.380, 0.290, 0.180), 90, 0.45), silver=g(n("r_silver", (0.66, 0.68, 0.72), 0.5, (0.42, 0.44, 0.48), 60), 0.45, 0.5), oldsk=n("r_oldsk", (0.640, 0.450, 0.355), 0.55, (0.560, 0.370, 0.285), 50, 0.16),
        meskin=n("r_me", (0.62, 0.43, 0.34), 0.5, (0.54, 0.35, 0.27), 60, 0.2), sweater=n("r_sweat", (0.150, 0.130, 0.090), 0.95, (0.105, 0.090, 0.062), 170, 0.5), babyb=TI.plaid("r_babyb", (0.36, 0.315, 0.235), (0.115, 0.135, 0.165), 0.085), tin=g(n("r_tin", (0.075, 0.070, 0.062), 0.4), 0.35, 0.7), wax=n("r_wax", (0.62, 0.57, 0.46), 0.5),
    )
    m["oak"], m["cut"] = m["plankz"], m["woodin"]
    m["flamek"], m["flameh"] = V.emit("r_flame", (1.0, 0.62, 0.24), 16.0)
    m["fox"], m["foxh"] = V.emit("r_fox", (0.10, 1.0, 0.48), 0.75)
    m["fly"], m["flyh"] = V.emit("r_fly", (0.82, 1.0, 0.30), 9.0)
    for q in ("leaf", "fernm"):
        TI._needles(m[q], 0.0)
    g_ = m["pane"] = bpy.data.materials.new("r_pane")
    g_.use_nodes = True
    nt = g_.node_tree
    nt.nodes.clear()
    t, gl, mx, o = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    t.inputs["Color"].default_value, gl.inputs["Roughness"].default_value, mx.inputs["Fac"].default_value = (0.86, 0.92, 0.94, 1), 0.06, 0.045
    nt.links.new(t.outputs[0], mx.inputs[1]), nt.links.new(gl.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs["Surface"])
    # the bark of the dead one: "deep" is how far a point lies inside the knothole
    b = m["dead"] = TI._bark("r_dead", (0.175, 0.160, 0.140), (0.080, 0.072, 0.064), 8.0, 0.9)
    nt = b.node_tree
    bs = nt.nodes["Principled BSDF"]
    at, mx, mu = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMixRGB"), nt.nodes.new("ShaderNodeMath")
    at.attribute_name = "deep"
    src = bs.inputs["Base Color"].links[0].from_socket
    mx.inputs[2].default_value = (0.012, 0.010, 0.008, 1)
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at.outputs["Color"], sp.inputs[0])
    nt.links.new(sp.outputs[0], mx.inputs[0]), nt.links.new(src, mx.inputs[1]), nt.links.new(mx.outputs[0], bs.inputs["Base Color"])
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = 0.0
    nt.links.new(sp.outputs[1], mu.inputs[0]), nt.links.new(mu.outputs[0], bs.inputs["Emission Strength"])
    bs.inputs["Emission Color"].default_value = (0.16, 1.0, 0.56, 1)
    m["deadglow"] = mu.inputs[1]
    return m


# ---------------------------------------------------------------- trees
def limb(name, pts, r0, r1, m, par, n=9, wob=0.12, seed=1):
    """A branch along pts (Vectors) that gets thinner."""
    k = len(pts) - 1
    rows = []
    for j, p in enumerate(pts):
        d = (pts[min(k, j + 1)] - pts[max(0, j - 1)]).normalized()
        a = d.cross(Vector((0.3, 0.2, 1)) if abs(d.z) < 0.9 else Vector((1, 0.1, 0))).normalized()
        b = d.cross(a)
        r = r0 + (r1 - r0) * (j / k) ** 0.8
        rows.append([p + (a * C(q) + b * S(q)) * r * (1 + wob * noise.noise((q * 1.3, j * 0.6, seed))) for q in [2 * PI * i / n for i in range(n)]])
    return D.loft(name, rows, m, par)


def branch(rng, p, d, L, bend=0.35, droop=0.0, k=9):
    """A crooked line."""
    pts, d = [Vector(p)], Vector(d).normalized()
    for j in range(k):
        d = (d + Vector((rng.gauss(0, bend), rng.gauss(0, bend), rng.gauss(0, bend) - droop)) * (1.4 / k)).normalized()
        pts.append(pts[-1] + d * L / k)
    return pts


def live(rng, m, h, r0, name="r_tree"):
    """A tree with leaves, one mesh: trunk, limbs, clouds of leaves."""
    e = H.empty(name)
    tk = branch(rng, (0, 0, -0.3), (0, 0, 1), h, 0.10, 0, 14)
    limb(name, tk, r0 * 1.25, r0 * 0.30, m["bark1"], e, 14, 0.25, rng.randrange(99))
    tips = [tk[-1]]
    for _ in range(9):
        j = rng.randint(6, 13)
        a = rng.uniform(0, 2 * PI)
        q = branch(rng, tk[j], (C(a), S(a), rng.uniform(0.2, 0.8)), h * rng.uniform(0.20, 0.36), 0.3)
        limb(name, q, r0 * 0.32, r0 * 0.07, m["bark1"], e, 6, 0.1, 3)
        tips += [q[-1], q[6]]
    obs = [o for o in fam(e) if o.type == "MESH"]
    for t in tips:
        s = h * rng.uniform(0.10, 0.17)
        o = MA.bush(rng, m, 520, (s, s, s * 0.7))
        o = o if isinstance(o, bpy.types.Object) else D.put(o, 0, 0, 0, 1.0, 0)
        o.location = t
        obs.append(o)
    bpy.context.view_layer.update()
    return joined(name + "m", obs, e)


def joined(name, obs, *gone):
    """Several objects as one mesh (with their materials); the originals go away."""
    vs, fs, mi, ms = [], [], [], []
    for o in obs:
        k = len(vs)
        vs += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
        t = o.data.materials[0]
        if t not in ms:
            ms.append(t)
        for p in o.data.polygons:
            fs.append(tuple(k + i for i in p.vertices))
            mi.append(ms.index(t))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for t in ms:
        me.materials.append(t)
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    for o in (*obs, *gone):
        bpy.data.objects.remove(o)
    return me


class Dead:
    """A chestnut that died long ago, as tall as the porch roof twice over. The knothole in its front opens and shuts."""
    NT, NZ = 168, 210

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        self.m, r = m, H.empty("r_deadt")
        self.root = r
        rng = random.Random(12)
        nt, nz = self.NT, self.NZ
        # more rows near the knothole
        z = np.linspace(0, 1, nz)
        z = 3.3 * (z + 0.55 * (np.sin(2 * PI * (z - 0.46)) - math.sin(2 * PI * -0.46)) / (2 * PI)) - 0.25
        a = np.linspace(-PI, PI, nt, endpoint=False)
        a = a - 0.42 * np.sin(a)                                # and at the front (angle 0 looks to -Y)
        self.z, self.a = np.repeat(z, nt), np.tile(a, nz)
        x, y = np.sin(self.a), -np.cos(self.a)
        n1 = V.nz(x * 1.0, self.z * 0.45 + y, 1.7, 3.0) + 0.5 * V.nz(x, y + self.z * 0.3, 4.1, 5.0)
        n2 = np.array([noise.noise((p * 5.5, q * 5.5, w * 0.9)) for p, q, w in zip(x, y, self.z)])
        foot = np.exp(-np.clip(self.z + 0.05, 0, 9) / 0.20) * (0.5 + 0.5 * np.cos(self.a * 5 + 0.6))
        self.rad = (0.235 - 0.028 * self.z) * (1 + 0.10 * n1) + 0.017 * n2 + 0.23 * foot
        q = np.clip((self.z - 2.55) / 0.42, 0, 1)
        self.rad = self.rad * (1 - 0.55 * q * q * (3 - 2 * q))      # it runs into the crown's first limb
        self.cx, self.cy = 0.05 * np.sin(self.z * 1.3) + 0.018 * self.z, 0.03 * np.sin(self.z * 0.9 + 1)
        me = bpy.data.meshes.new("r_deadm")
        q = np.arange(nt)
        fs = np.concatenate([np.stack([j * nt + q, j * nt + (q + 1) % nt, (j + 1) * nt + (q + 1) % nt, (j + 1) * nt + q], 1) for j in range(nz - 1)])
        me.from_pydata([(0, 0, 0)] * (nt * nz), [], [tuple(int(i) for i in f) for f in fs])
        me.materials.append(m["dead"])
        me.polygons.foreach_set("use_smooth", [True] * len(fs))
        me.color_attributes.new("deep", "FLOAT_COLOR", "POINT")
        self.o = bpy.data.objects.new("r_deadm", me)
        self.o.parent = r
        bpy.context.scene.collection.objects.link(self.o)
        self.top = H.empty("r_deadtop", r)                      # above the porch roof
        w = Vector((0.05 * S(2.58 * 1.3) + 0.046, 0.03 * S(2.58 * 0.9 + 1), 2.58))
        up = branch(rng, w, (0.03, 0.03, 1), 2.7, 0.14)
        limb("r_deadl", up, 0.146, 0.03, m["dead"], self.top, 14)
        for j, (a_, el, L) in enumerate(((0.4, 0.5, 1.5), (2.6, 0.6, 1.4), (4.4, 0.4, 1.2), (1.4, 0.7, 1.0))):
            limb("r_deadl", branch(rng, up[2 + j], (C(a_), S(a_) * 0.6, el), L, 0.42), 0.055, 0.008, m["dead"], self.top, 7)
        self.arms = H.empty("r_deadarms", r)                    # two long, low limbs that hang down
        for s in (-1, 1):
            p = branch(random.Random(20 + s), (s * 0.15, -0.03, 2.30), (s * 1.0, -0.25, 0.35), 1.35, 0.30, 0.95, 12)
            limb("r_deadl", p, 0.060, 0.016, m["dead"], self.arms, 9)
            for k in range(5):
                a_ = -0.9 + 0.45 * k
                limb("r_deadl", branch(random.Random(40 + k + 9 * s), p[-1] - (p[-1] - p[-2]) * 0.3, (0.55 * S(a_) + 0.1 * s, -0.35 + 0.25 * C(a_ * 2), -1), 0.30 + 0.06 * (k % 2), 0.45, 0.3, 6), 0.011, 0.0025, m["dead"], self.arms, 5)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        self.topo = [o for o in fam(self.top) if o.type != "EMPTY"]
        self.li = BZ.lamp("r_deadli", "POINT", (0.18, 1.0, 0.58), 0.0, 0.04)
        self.face(0.0)

    def face(self, open_=0.0, glow=0.0, wide=0.0):
        """open_: 0 a crack, 1 a round mouth. wide: a little broader (it smiles)."""
        h, w = 0.016 + 0.092 * open_, 0.060 + 0.022 * open_ + 0.050 * wide
        r0 = self.rad
        dx, dz = self.a * 0.205, self.z - HOLE
        dz = dz - wide * 3.6 * dx * dx + 0.030 * wide           # the corners go up
        d = np.sqrt((dx / w) ** 2 + (dz / h) ** 2 + 1e-9)
        out = np.sqrt((dx / (w + 0.055)) ** 2 + (dz / (h + 0.060)) ** 2)
        front = np.abs(self.a) < 1.25
        lip = 0.036 * np.exp(-((out - 0.86) / 0.24) ** 2) * front + 0.010 * np.sin(out * 26) * np.exp(-((out - 1.3) / 0.55) ** 2) * front
        dep = np.clip(1.12 - d, 0, 1) ** 0.55 * 0.165 * front
        # two old scars above it, like shut eyes; they open with it
        eye = 0 * d
        for s in (-1, 1):
            ex, ez = self.a * 0.205 - s * 0.088, self.z - HOLE - 0.235
            q = np.sqrt((ex / 0.044) ** 2 + ((ez + 0.22 * ex * s - 9.0 * ex * ex) / (0.010 + 0.030 * open_)) ** 2)
            lip = lip + 0.016 * np.exp(-((q - 1.35) / 0.42) ** 2) * front
            dep = dep + np.clip(1.05 - q, 0, 1) ** 0.6 * (0.022 + 0.075 * open_) * front
            eye = np.maximum(eye, np.clip(1.0 - q, 0, 1) * front)
        r = np.maximum(0.03, r0 + lip - dep)
        co = np.stack([self.cx + r * np.sin(self.a), self.cy - r * np.cos(self.a), self.z], 1).astype("f")
        self.o.data.vertices.foreach_set("co", co.ravel())
        k = np.clip(np.maximum((1.05 - d) / 0.45, eye * 2.2), 0, 1) * front
        col = np.stack([k, np.clip(0.55 * np.clip((0.70 - d) / 0.7, 0, 1) + 0.9 * np.clip((eye - 0.45) / 0.5, 0, 1), 0, 1) * front, 0 * k, 0 * k + 1], 1).astype("f")
        self.o.data.color_attributes["deep"].data.foreach_set("color", col.ravel())
        self.o.data.update()
        self.m["deadglow"].default_value = glow

    def set(self, M=None, open_=0.0, glow=0.0, wide=0.0, top=True):
        show(self.obs, M is not None)
        self.li.data.energy = 0.0
        if M is None:
            return
        show(self.topo, top)
        self.root.matrix_world = M
        self.face(open_, glow, wide)
        self.li.location = M @ Vector((0.05, -0.36, HOLE - 0.05))
        self.li.data.energy = 0.35 * glow * open_


# ---------------------------------------------------------------- the cabin
def log(name, a, b, r, m, par, seed=1):
    a, b = Vector(a), Vector(b)
    k = max(3, int((b - a).length / 0.35))
    return limb(name, [a + (b - a) * j / k for j in range(k + 1)], r, r * 0.999, m, par, 18, 0.05, seed)


class Cabin:
    """One room. set(sash 0 shut .. 1 open, door degrees, latch turn, night)."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("cabin")
        X0, X1, Y0, HT = -2.15, 2.15, -2.8, 2.40
        wx0, wx1, wz0, wz1 = WIN
        dx0, dx1, dz1 = DOOR
        R_ = 0.115
        for k in range(11):
            z = 0.10 + 0.222 * k
            cuts = []
            if wz0 - 0.10 < z < wz1 + 0.10:
                cuts.append((wx0 - 0.05, wx1 + 0.05))
            if z < dz1 + 0.10:
                cuts.append((dx0 - 0.05, dx1 + 0.05))
            x = X0 - 0.2
            for a, b in cuts + [(X1 + 0.2, None)]:
                log("r_log", (x, FW + 0.10, z), (a, FW + 0.10, z), R_, m["logx"], r, k)
                x = b
            for s, X in ((1, X0), (-1, X1)):
                log("r_log", (X - s * 0.10, Y0, z), (X - s * 0.10, FW + 0.25, z), R_, m["logy"], r, k + 20)
        for a, b, c, d in ((X0, wx0 - 0.04, 0, HT), (wx1 + 0.04, dx0 - 0.04, 0, HT), (dx1 + 0.04, X1, 0, HT), (wx0 - 0.04, wx1 + 0.04, 0, wz0 - 0.03), (wx0 - 0.04, wx1 + 0.04, wz1 + 0.03, HT), (dx0 - 0.04, dx1 + 0.04, dz1 + 0.03, HT)):
            bx("r_chk", ((a + b) / 2, FW + 0.10, (c + d) / 2), (b - a, 0.10, d - c), m["chink"], r, 0)
        for s, X in ((1, X0), (-1, X1)):
            bx("r_chk", (X - s * 0.10, (Y0 + FW) / 2, HT / 2), (0.10, FW - Y0, HT), m["chink"], r, 0)
        for i in range(22):
            x = X0 + (X1 - X0) * (i + 0.5) / 22
            bx("r_flb", (x, (Y0 + FW) / 2 + 0.05, -0.015 - 0.002 * (i % 3)), ((X1 - X0) / 22 - 0.004, FW - Y0 + 0.3, 0.03), m["planky"], r, 0.003), bx("r_clb", (x, (Y0 + FW) / 2, HT + 0.012), ((X1 - X0) / 22 - 0.004, FW - Y0 + 0.3, 0.024), m["planky"], r, 0.003)
        for y in (-1.7, -0.3, 1.1):
            log("r_beam", (X0, y, HT - 0.09), (X1, y, HT - 0.09), 0.085, m["logx"], r, 7)
        # the window
        f = lambda c, s, p=None, k="plankz": bx("r_wf", c, s, m[k], p or r, 0.008)    # noqa: E731
        xc, zc = (wx0 + wx1) / 2, (wz0 + wz1) / 2
        for s in (-1, 1):
            f((xc + s * 0.425, FW + 0.06, zc), (0.070, 0.24, wz1 - wz0 + 0.10))
        f((xc, FW + 0.06, wz1 + 0.035), (0.92, 0.24, 0.070)), f((xc, FW + 0.02, wz0 - 0.030), (1.00, 0.34, 0.050))
        self.sash = H.empty("r_sash", r)
        h = (wz1 - wz0) / 2
        for p, z0, y in ((r, wz0 + h, FW + 0.110), (self.sash, 0.0, FW + 0.070)):
            for s in (-1, 1):
                f((xc + s * 0.370, y, z0 + h / 2), (0.044, 0.032, h), p)
            f((xc, y, z0 + 0.018), (0.72, 0.032, 0.036), p), f((xc, y, z0 + h - 0.018), (0.72, 0.032, 0.036), p), f((xc, y, z0 + h / 2), (0.022, 0.026, h - 0.05), p)
        self.glass = [A.bx("r_glass", (xc, y, z), (0.70, 0.003, h - 0.05), m["pane"], p, 0) for p, y, z in ((r, FW + 0.110, wz0 + 1.5 * h), (self.sash, FW + 0.070, h / 2))]
        for o in self.glass:
            o.visible_shadow = False
        f((xc, FW + 0.045, 0.018), (0.12, 0.020, 0.016), self.sash)
        for s, a, b in ((-1, wx0 - 0.10, wx0 + 0.17), (1, wx1 - 0.17, wx1 + 0.10)):
            P.curtain("r_cur", a, b, FW - 0.085, wz0 - 0.12, wz1 + 0.12, m["ging"], r, wz0 + 0.30, s)
        D.tube("r_rod", [Vector((wx0 - 0.16, FW - 0.085, wz1 + 0.13)), Vector((wx1 + 0.16, FW - 0.085, wz1 + 0.13))], 0.009, m["iron"], r)
        # the door: planks, two iron straps, the lock, the rules
        for s, x in ((-1, dx0 - 0.045), (1, dx1 + 0.045)):
            f((x, FW + 0.06, dz1 / 2), (0.085, 0.26, dz1 + 0.05))
        f(((dx0 + dx1) / 2, FW + 0.06, dz1 + 0.045), (1.02, 0.26, 0.085)), f(((dx0 + dx1) / 2, FW + 0.08, -0.004), (0.86, 0.22, 0.020), None, "porchx")
        d = self.door = H.empty("r_door", r, (dx1, FW + 0.03, 0))
        for i in range(6):
            bx("r_dpl", (-0.07 - 0.14 * i, 0, 0.055 + (dz1 - 0.065) / 2), (0.137, 0.042, dz1 - 0.070), m["plankz"], d, 0.006)
        for z in (0.36, 1.78):
            bx("r_strap", (-0.33, -0.026, z), (0.62, 0.008, 0.045), m["iron"], d, 0.003)
            for k in range(4):
                lathe("r_nail", [(0.009, 0), (0.008, 0.005), (0.001, 0.007)], m["iron"], d, n=12).matrix_local = tr((-0.08 - 0.17 * k, -0.030, z)) @ rot(PI / 2, 4, "X")
        bx("r_lock", (-0.745, -0.034, 1.02), (0.115, 0.030, 0.160), m["iron"], d, 0.006)
        self.turn = H.empty("r_turn", d, (-0.745, -0.050, 1.055))
        lathe("r_tb", [(0.018, 0), (0.017, 0.010), (0.008, 0.014)], m["brass"], self.turn, n=24).matrix_local = rot(PI / 2, 4, "X")
        bx("r_tk", (0, -0.022, 0), (0.014, 0.026, 0.056), m["brass"], self.turn, 0.004)
        lathe("r_kn", [(0.013, 0), (0.013, 0.022), (0.029, 0.030), (0.032, 0.046), (0.022, 0.060), (0.001, 0.064)], m["brass"], d, n=28).matrix_local = tr((-0.745, -0.050, 0.978)) @ rot(PI / 2, 4, "X")
        self.note = P.sheet("r_notep", [[(-0.60 + 0.37 * i / 10, -0.0245 - 0.010 * (abs(i / 10 - 0.5) * 2) ** 3 * (1 - j / 10) - 0.006 * (1 - j / 10) ** 3, 1.205 + 0.46 * j / 10) for i in range(11)] for j in range(11)], [[(i / 10, j / 10) for i in range(11)] for j in range(11)], m["note"], d)
        lathe("r_nail", [(0.010, 0), (0.009, 0.006), (0.001, 0.009)], m["iron"], d, n=14).matrix_local = tr((-0.415, -0.0265, 1.640)) @ rot(PI / 2, 4, "X")
        # table with the lamp, a chair, a rug, a bed in the corner
        bx("r_tab", (-1.62, 1.45, 0.735), (0.72, 0.62, 0.035), m["porchx"], r, 0.008)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("r_tleg", (-1.62 + sx * 0.30, 1.45 + sy * 0.25, 0.36), (0.050, 0.050, 0.72), m["plankz"], r, 0.006)
        lathe("r_oil", [(0.062, 0), (0.066, 0.010), (0.030, 0.026), (0.022, 0.050), (0.052, 0.085), (0.062, 0.115), (0.048, 0.145), (0.026, 0.155), (0.026, 0.170)], m["frost"], r, (-1.50, 1.42, 0.752), 36)
        lathe("r_oilb", [(0.030, 0.168), (0.032, 0.190), (0.020, 0.196)], m["brass"], r, (-1.50, 1.42, 0.752), 28)
        self.fl = lathe("r_ofl", [(0.002, 0.0), (0.011, 0.010), (0.013, 0.022), (0.007, 0.042), (0.001, 0.060)], m["flamek"], r, (-1.50, 1.42, 0.948), 16)
        self.fl.visible_shadow = False
        o = lathe("r_chim", [(0.028, 0.190), (0.040, 0.225), (0.040, 0.250), (0.026, 0.300), (0.022, 0.395)], m["frost"], r, (-1.50, 1.42, 0.752), 30, False)
        o.visible_shadow = False
        lathe("r_mug", [(0.036, 0), (0.040, 0.004), (0.040, 0.085), (0.036, 0.085), (0.035, 0.010), (0.001, 0.008)], m["linen"], r, (-1.78, 1.30, 0.752), 28)
        for k, q in enumerate((0.92, 0.72, 0.52, 0.32, 0.14)):
            D.loft("r_rug", [[(0.35 + C(a) * q, 0.65 + S(a) * q * 0.68, z) for a in [2 * PI * i / 60 for i in range(60)]] for z in (0.001, 0.010 + 0.002 * k)] , m[("rag", "gcardi", "gdress", "rag", "gcardi")[k]], r)
        self.lamp = BZ.lamp("r_lamp", "POINT", (1.0, 0.66, 0.34), 0.0, 0.05)
        self.lamp.location = (-1.50, 1.42, 0.985)
        # the porch
        bx("r_under", (0, 3.30, -0.11), (5.4, 1.95, 0.02), m["black"], r, 0)
        for i in range(24):
            bx("r_pb", (-2.7 + 5.4 * (i + 0.5) / 24, 3.30, -0.030 - 0.003 * (i % 2)), (5.4 / 24 - 0.008, 1.90, 0.035), m["porch"], r, 0.003)
        self.roof = [log("r_post", (x, 4.12, YZ), (x, 4.12, 2.35), 0.070, m["bark1"], r, int(x * 10)) for x in (-2.35, 1.62)]
        self.roof += [log("r_beam2", (-2.8, 4.12, 2.42), (2.8, 4.12, 2.42), 0.085, m["logx"], r, 3), bx("r_proof", (0, 3.35, 2.58), (5.8, 2.1, 0.05), m["porchx"], r, 0)]
        log("r_rail", (-2.35, 4.12, 0.80), (0.05, 4.12, 0.80), 0.040, m["bark1"], r, 3), log("r_post", (0.05, 4.12, YZ), (0.05, 4.12, 0.92), 0.050, m["bark1"], r, 5)
        for k in range(7):
            log("r_bal", (-2.05 + 0.32 * k, 4.12, 0.0), (-2.05 + 0.32 * k, 4.12, 0.80), 0.017, m["bark1"], r, k)
        for k in range(2):
            bx("r_step", (0.82, 4.42 + 0.30 * k, -0.17 - 0.16 * k), (1.35, 0.31, 0.045), m["porchx"], r, 0.006)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, on=True, sash=1.0, door=0.0, turn=0.0, lamp=1.0, t=0.0, shake=0.0):
        show(self.obs, on)
        k = 1 + 0.06 * S(t * 9.3) * S(t * 3.7) + 0.03 * S(t * 17)
        self.lamp.data.energy = 62.0 * lamp * k if on else 0.0
        self.fl.scale, self.fl.hide_render = (1, 1, k * (0.4 + 0.6 * lamp)), not on or lamp < 0.02
        self.sash.location.z = WIN[2] + 0.012 + 0.345 * sash
        self.door.rotation_euler.z = math.radians(door) + shake
        self.turn.rotation_euler.y = turn


# ---------------------------------------------------------------- outside
def yard_z(x, y):
    return YZ + 0.10 * noise.noise((x * 0.22, y * 0.22, 3.0)) * ease(y, 5, 9) + 0.05 * noise.noise((x * 0.9, y * 0.9, 1.0)) + 0.020 * max(0, y - 9)


def wood_z(x, y):
    q = 0.42 * noise.noise((x * 0.16, y * 0.16, 9.0)) + 0.12 * noise.noise((x * 0.6, y * 0.6, 4.0))
    d = min(abs(x - GX - 0.35 * S(y * 0.5)), math.hypot(x - GX, y - 6.8) * 0.8)
    return q * ease(d, 0.6, 2.6) + 0.02 * noise.noise((x * 2.1, y * 2.1, 5.0))


def ground(name, m, x0, x1, y0, y1, f, k=90):
    return V.grid(name, k, k, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, np.array([f(a, b) for a, b in zip((x0 + (x1 - x0) * u), (y0 + (y1 - y0) * v))])), m)


class Outdoors:
    """The yard with its two trees and the edge of the woods; and, sixty metres off, the place where the rotten wood glows."""

    def __init__(self, m, rng):
        self.m = m
        trees = [live(random.Random(30 + k), m, h, r) for k, (h, r) in enumerate(((4.3, 0.125), (5.1, 0.145), (7.4, 0.15)))]
        tufts, ferns = [D.tuft(rng, m["grass"], 26, 0.16, 0.5) for _ in range(3)], [D.fern(rng, m["fernm"]) for _ in range(3)]
        far = [live(random.Random(60 + k), m, h, r) for k, (h, r) in enumerate(((11.0, 0.20), (12.5, 0.23)))]
        lm = bpy.data.meshes.new("r_lit")
        lm.from_pydata([(-0.03, 0, 0), (0, -0.018, 0.006), (0.035, 0, 0.003), (0, 0.018, 0.008)], [], [(0, 1, 2, 3)])
        lm.materials.append(m["litter"])
        # ---- the yard
        n0 = set(bpy.data.objects)
        ground("r_yard", m["grass"], -14, 14, 4.2, 34, yard_z)
        for (x, y), k in zip(YARD, (0, 1)):
            D.put(trees[k], x, y, yard_z(x, y), 1.0, 0.6 + 2 * k)
        sp = [[], [], [], [], []]
        while sum(map(len, sp)) < 80:
            x, y = rng.uniform(-20, 20), 27.0 + 14 * rng.random() ** 1.1
            if all((x - a) ** 2 + ((y - b) * 1.0) ** 2 > 1.1 for q in sp for a, b, *_ in q):
                sp[2 + rng.randrange(3)].append((x, y, yard_z(x, y), rng.uniform(0.85, 1.25), rng.uniform(0, 6.3)))
        for q, me in zip(sp, trees + far):
            W.scatter("r_woods", me, q)
        for k, me in enumerate(tufts):
            W.scatter("r_tufts", me, [(x, y, yard_z(x, y), rng.uniform(0.7, 1.5), rng.uniform(0, 6)) for x, y in [(rng.uniform(-9, 9), 4.9 + 10 * rng.random() ** 1.3) for _ in range(900)]])
        for me in ferns:
            W.scatter("r_ferns", me, [(x, y, yard_z(x, y), rng.uniform(0.8, 1.6), rng.uniform(0, 6)) for x, y in [(rng.uniform(-11, 11), 17.5 + 7 * rng.random()) for _ in range(60)]])
        self.mist1 = TI.Mist(random.Random(3), [(-4, 15.0, 9, 1.0, 0.22), (4, 18.5, 11, 2.4, 0.40), (-5, 22.0, 14, 5.0, 0.62), (4, 25.5, 17, 7.5, 0.66), (0, 32, 26, 10.0, 0.60)])
        self.yard = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        # ---- the glowing place
        n0 = set(bpy.data.objects)
        ground("r_wood", m["soil"], GX - 13, GX + 13, -5, 24, wood_z, 110)
        sp = [[], [], [], [], []]
        spots = [(GX - 1.55, 2.2), (GX + 1.60, 3.4), (GX - 1.9, 5.6), (GX + 2.1, 6.9), (GX - 1.5, 9.6), (GX + 1.7, 10.4), (GX - 0.6, 12.4)]
        for i, (x, y) in enumerate(spots):
            sp[3 + i % 2].append((x, y, wood_z(x, y), 1.0, i * 1.3))
        while sum(map(len, sp)) < 90:
            x, y = GX + rng.uniform(-12, 12), rng.uniform(-3, 23)
            if (abs(x - GX) > 1.9 or y > 13) and math.hypot(x - GX, y - 6.5) > 2.6 and all((x - a) ** 2 + (y - b) ** 2 > 1.3 for q in sp for a, b, *_ in q):
                sp[rng.randrange(5)].append((x, y, wood_z(x, y), rng.uniform(0.9, 1.25), rng.uniform(0, 6.3)))
        for q, me in zip(sp, trees + far):
            W.scatter("r_woods", me, q)
        for me in ferns:
            W.scatter("r_ferns", me, [(x, y, wood_z(x, y), rng.uniform(0.7, 1.5), rng.uniform(0, 6)) for x, y in [(GX + rng.choice((-1, 1)) * rng.uniform(0.75, 7), rng.uniform(-3, 15)) for _ in range(150)] if math.hypot(x - STUMP.x, y - STUMP.y) > 0.8 and math.hypot(x - BED.x, y - BED.y) > 0.95 and math.hypot(x - CROOK.x, y - CROOK.y) > 0.8])
        W.scatter("r_litt", lm, [(x, y, wood_z(x, y) + 0.004, rng.uniform(0.8, 2.0), rng.uniform(0, 6)) for x, y in [(GX + rng.gauss(0, 2.2), rng.uniform(-3, 12)) for _ in range(3800)]])
        # stump and two rotten logs with the mushrooms that shine
        rows = [[(STUMP.x + C(a) * q, STUMP.y + S(a) * q, z + (0.015 * noise.noise((a * 3, 1, 1)) if z > 0.4 else 0)) for a in [2 * PI * i / 60 for i in range(60)] for q in [(R_ * (1 + 0.07 * noise.noise((C(a) * 2, S(a) * 2, z)) + 0.05 * C(a * 6 + 1) * math.exp(-z / 0.15)))]] for z, R_ in ((-0.15, 0.50), (0.02, 0.43), (0.15, 0.365), (0.34, 0.345), (0.52, 0.340), (0.545, 0.330))]
        D.loft("r_stump", rows, m["rot_"], None, cap=False)
        D.loft("r_stumpt", [[(STUMP.x + C(a) * q, STUMP.y + S(a) * q, 0.540 + 0.004 * S(q * 60)) for a in [2 * PI * i / 60 for i in range(60)]] for q in np.linspace(0.332, 0.004, 14)], m["woodin"], None, cap=False)
        ls = [((GX - 1.35, 1.4, 0.10), (GX - 0.62, 4.3, 0.12), 0.15), ((GX + 0.72, 3.7, 0.13), (GX + 2.1, 5.3, 0.18), 0.17), ((GX - 2.4, 7.2, 0.15), (GX - 0.52, 6.85, 0.13), 0.14)]
        for a, b, q in ls:
            log("r_rlog", a, b, q, m["rot_"], None, int(q * 100))
        cap_ = bpy.data.meshes.new("r_fung")                    # a small shelf: a half disc, thin at the edge
        vs, fs = [], []
        for j, (q, z) in enumerate(((0.0, 0.012), (0.5, 0.012), (0.85, 0.006), (1.0, -0.002), (0.7, -0.010), (0.0, -0.014))):
            vs += [(q * 0.030 * C(PI * i / 10), -q * 0.030 * S(PI * i / 10), z) for i in range(11)]
            fs += [((j - 1) * 11 + i, (j - 1) * 11 + i + 1, j * 11 + i + 1, j * 11 + i) for i in range(10) if j]
        cap_.from_pydata(vs, [], fs)
        cap_.materials.append(m["fox"])
        F = []
        for a, b, q in ls:
            a, b = Vector(a), Vector(b)
            d = (b - a).normalized()
            for _ in range(64):
                u, an = rng.random(), rng.uniform(-0.5, 1.5) * (1 if rng.random() < 0.6 else 1)
                side = d.cross(Vector((0, 0, 1)))
                nrm = side * C(an) * (1 if side.y < 0 else -1) + Vector((0, 0, 1)) * S(an)
                p = a + (b - a) * u + nrm * q * 0.97
                F.append((p.x, p.y, p.z, rng.uniform(0.35, 1.15), math.atan2(nrm.x, -nrm.y), 0))
        for _ in range(120):
            an, z = rng.uniform(-2.6, 2.6), 0.04 + 0.44 * rng.random() ** 1.4
            q = 0.352 + 0.06 * math.exp(-z / 0.12)
            F.append((STUMP.x + S(an) * q, STUMP.y - C(an) * q, z, rng.uniform(0.35, 1.2), an, 0))
        D.merged("r_fungi", cap_, F)
        self.mist2 = TI.Mist(random.Random(5), [(GX - 3, 8.6, 6, 1.6, 0.26), (GX + 4, 10.8, 7, 2.4, 0.32), (GX, 14.5, 10, 4.0, 0.42), (GX, 20, 14, 7.0, 0.55)])
        self.wood = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        self.fox = [BZ.lamp(f"r_foxl{k}", "POINT", (0.20, 1.0, 0.62), 0.0, 0.25) for k in range(3)]
        self.fox[0].location, self.fox[1].location, self.fox[2].location = (STUMP.x - 0.55, STUMP.y - 0.60, 0.35), (GX - 0.70, 2.7, 0.45), (GX + 0.85, 4.3, 0.45)

    def set(self, where, t, cam, col=(0.2, 0.3, 0.36), k=1.0, fox=1.0):
        show(self.yard, where == "yard"), show(self.wood, where == "wood")
        for q in (self.mist1, self.mist2):
            show([o for o, *_ in q.c], False)
        q = {"yard": self.mist1, "wood": self.mist2}.get(where)
        if q:
            show([o for o, *_ in q.c], True)
            q.set(t, cam, col, k)
        for li, e in zip(self.fox, (2.2, 1.3, 1.3)):
            li.data.energy = e * fox if where == "wood" else 0.0
        self.m["foxh"].inputs["Emission Strength"].default_value = 0.75 * fox


class Flies:
    """Fireflies: each has its own way and its own beat."""
    N = 60

    def __init__(self, m, seed=4):
        r = np.random.default_rng(seed)
        n = self.N
        self.p = np.stack([r.uniform(-5.5, 4.5, n), 5.4 + 8.5 * r.random(n) ** 1.1, YZ + 0.35 + 2.0 * r.random(n) ** 1.3], 1)
        self.w, self.f, self.T = r.uniform(0.2, 0.7, (n, 3)), r.uniform(0, 6.3, (n, 3)), r.uniform(1.7, 3.6, n)
        self.o0 = r.uniform(0, 3.6, n)
        self.v = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], "f")
        f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        me = bpy.data.meshes.new("r_flies")
        me.from_pydata([(0, 0, 0)] * (6 * n), [], [tuple(6 * i + a for a in q) for i in range(n) for q in f])
        me.materials.append(m["fly"])
        self.o = bpy.data.objects.new("r_flies", me)
        self.o.visible_shadow = False
        bpy.context.scene.collection.objects.link(self.o)

    def set(self, t=None, k=1.0, x0=0.0):
        show([self.o], t is not None and k > 0.01)
        if t is None:
            return
        p = self.p + 0.30 * np.sin(self.w * t + self.f) + np.array([x0, 0, 0])
        b = np.clip(1.6 * np.sin(PI * np.clip(((t + self.o0) % self.T) / 0.9, 0, 1)), 0, 1) * k
        co = p[:, None, :] + self.v[None] * (0.013 * b)[:, None, None]
        self.o.data.vertices.foreach_set("co", co.astype("f").ravel())
        self.o.data.update()


class Cradle:
    """An old cradle on two rockers, with a quilt. rock: angle; u: 0 there seems to be somebody in it, 1 there isn't."""
    NX, NY, RR = 60, 90, 0.55

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("r_cradle")
        fl = lambda n, o, i, d, y, k="porch": A.flat(n, o, i, d, m[k], r, y)    # noqa: E731
        for s in (-1, 1):
            bx("r_crs", (s * 0.2010, 0, 0.325), (0.016, 0.83, 0.325), m["porch"], r, 0.004, (0, s * 0.245, 0))
            D.tube("r_crr", [Vector((s * 0.240, -0.415, 0.485)), Vector((s * 0.240, 0.16, 0.485))], 0.013, m["porch"], r)
        bx("r_crf", (0, 0, 0.176), (0.325, 0.83, 0.016), m["porch"], r, 0.003)
        fl("r_cra", [(-0.178, 0.150), (0.178, 0.150), (0.252, 0.475), (0.130, 0.535), (0.0, 0.552), (-0.130, 0.535), (-0.252, 0.475)], [], 0.020, -0.415)
        heart = [(0.052 * S(q) ** 3, 0.655 + 0.0036 * (13 * C(q) - 5 * C(2 * q) - 2 * C(3 * q) - C(4 * q))) for q in [2 * PI * i / 40 for i in range(40)]]
        fl("r_crb", [(-0.178, 0.150), (0.178, 0.150), (0.250, 0.470), (0.270, 0.640), (0.196, 0.770), (0.100, 0.826), (0.0, 0.842), (-0.100, 0.826), (-0.196, 0.770), (-0.270, 0.640), (-0.250, 0.470)], [heart], 0.020, 0.415)
        for k in range(9):                                      # the hood
            a = PI * (k + 0.5) / 9
            bx("r_crh", (0.262 * C(a), 0.285, 0.620 + 0.205 * S(a)), (0.090, 0.27, 0.012), m["porch"], r, 0.003, (0, PI / 2 - math.atan2(0.205 * S(a) * 1.28, 0.262 * C(a)), 0))
        for s in (-1, 1):
            bx("r_crp", (s * 0.258, 0.285, 0.555), (0.014, 0.27, 0.15), m["porch"], r, 0.003)
        q = self.RR
        arc = [(q * S(a), q - q * C(a)) for a in [-0.56 + 1.12 * i / 24 for i in range(25)]]
        for y in (-0.31, 0.31):
            fl("r_crk", arc + [(0.292, 0.125), (0.200, 0.120), (0.165, 0.168), (-0.165, 0.168), (-0.200, 0.120), (-0.292, 0.125)], [], 0.026, y, "plankz")
        o = V.grid("r_crw", 22, 16, lambda u, v: (0.155 * np.sin((u - 0.5) * PI), 0.290 + 0.105 * np.sin((v - 0.5) * PI), 0.255 + 0.075 * np.clip(np.cos((u - 0.5) * PI) * np.cos((v - 0.5) * PI), 0, 1) ** 0.4), m["linen"])
        o.parent = r
        nx, ny = self.NX, self.NY
        me = bpy.data.meshes.new("r_quilt")
        me.from_pydata([(0, 0, 0)] * (nx * ny), [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)])
        me.materials.append(m["babyb"])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        self.q = bpy.data.objects.new("r_quilt", me)
        self.q.parent = r
        bpy.context.scene.collection.objects.link(self.q)
        x, y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-0.400, 0.215, ny))
        self.x, self.y = x.ravel(), y.ravel()
        self.n = V.nz(self.x * 0.2, self.y, 9.0, 2.0) + 0.5 * V.nz(self.x * 0.2, self.y, 21.0, 4.0)
        self.q.modifiers.new("s", "SOLIDIFY").thickness = 0.008
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, M=None, rock=0.0, u=0.0, breath=0.0):
        show(self.obs, M is not None)
        if M is None:
            return
        self.root.matrix_world = M @ tr((self.RR * rock, 0, self.RR)) @ rot(rock, 4, "Y") @ tr((0, 0, -self.RR))
        e = np.sqrt(np.clip(1.0 - (self.x / 0.80) ** 2, 0, 1)) * np.clip((self.y + 0.33) / 0.12, 0, 1) ** 0.6
        long_ = 0.70 + 0.30 * np.exp(-((self.y - 0.02) / 0.13) ** 2) + 0.35 * np.exp(-((self.y - 0.20) / 0.08) ** 2)
        flat_ = 0.012 * np.exp(-((np.abs(self.x) - 0.5) / 0.2) ** 2)
        hem = 0.012 * np.exp(-((self.y - 0.205) / 0.018) ** 2)
        z = 0.262 + 0.125 * e * long_ * (1 - u) * (1 + breath) + (0.006 + 0.009 * u) * self.n + flat_ * u + hem - 0.020 * u
        z = z + 0.030 * np.abs(self.x) ** 8
        w = 0.160 + 0.245 * (z - 0.176)
        self.q.data.vertices.foreach_set("co", np.stack([self.x * w, self.y, z], 1).astype("f").ravel())
        self.q.data.update()


def grandma(m):
    g = R.Girl(dict(m, old=m["oldsk"], dress=m["gdress"], knit=m["gcardi"], hair=m["silver"]), "gr", False, True, dict(bun=5200), 71)
    g.wear("bun", True)
    return g

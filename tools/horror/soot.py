"""London in February 1838, in brown fog (Nightmare Minutes EP52, Spring-heeled Jack): a pub, garden walls, a gate, a courtroom, a doorstep;
a policeman who is not one, the young woman who brought him a candle, a judge, and a cloak that belongs to somebody.
Everything is soot, brick and candlelight. Blue is his: his fire, and the lining of his cloak."""
import math
import random
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise

import barbe as A
import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import hag as H
import hunan as HU
import machi as MA
import qilou as QL
import rider as R
import ruban as RU
import station as Q
import timber as TI
import umi as U
import village as V

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
V3 = Vector
FAR = tr((0, -400, 0))
GX, LX, CX, IX = 40.0, 80.0, 200.0, 260.0                       # the gate, the lane, the court, the bell; the pub is at 0
ROOT = Path(__file__).resolve().parents[2]
SERIF = str(ROOT / "assets/fonts/Lora-Bold.ttf")
BLUE = (0.10, 0.34, 1.0)
WH = 2.40                                                       # the walls
ease, fam, show, bx, lathe = A.ease, A.fam, A.show, A.bx, A.lathe


def two(name, out, inn, rough=0.9, scale=300, bump=0.25):
    """Cloth with another colour on its back."""
    m = D.mat(name, out, rough, tuple(q * 0.62 for q in out), scale, bump)
    nt = m.node_tree
    b, ge, mx = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMixRGB")
    src = b.inputs["Base Color"].links[0].from_socket
    mx.inputs[2].default_value = (*inn, 1)
    nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]), nt.links.new(src, mx.inputs[1]), nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    return m


def mats():
    m = BL.mats()
    m.update(RU.mats())
    n, g = D.mat, Q.gloss
    blk = lambda nm, a, b, sc=300: n(nm, a, 0.92, b, sc, 0.2)    # noqa: E731
    m.update(
        oil=g(n("s_oil", (0.62, 0.61, 0.56), 0.24, (0.50, 0.49, 0.44), 9, 0.25), 0.22, 0.6), chalk=RU.skin("s_chalk", (0.700, 0.660, 0.620), (0.610, 0.560, 0.520), (0.400, 0.240, 0.230), (0.080, 0.055, 0.055)),
        cloak=two("s_cloak", (0.026, 0.024, 0.026), (0.030, 0.095, 0.360)), lining=n("s_lining", (0.030, 0.095, 0.360), 0.55, (0.020, 0.064, 0.270), 90, 0.2),
        topper=g(blk("s_topper", (0.020, 0.019, 0.021), (0.012, 0.011, 0.013), 600), 0.42, 0.5), ribbonk=g(blk("s_ribk", (0.012, 0.011, 0.012), (0.008, 0.008, 0.008)), 0.30, 0.5), slickk=g(n("s_slick", (0.016, 0.013, 0.013), 0.3, (0.008, 0.007, 0.007), 80), 0.30, 0.5),
        uni=blk("s_uni", (0.030, 0.032, 0.040), (0.018, 0.019, 0.024)), wool=n("s_wool", (0.165, 0.100, 0.056), 0.95, (0.105, 0.062, 0.034), 180, 0.45), moss_=n("s_moss", (0.115, 0.105, 0.055), 0.95, (0.075, 0.068, 0.034), 160, 0.4),
        rust=n("s_rust", (0.215, 0.080, 0.045), 0.95, (0.150, 0.054, 0.030), 160, 0.4), sand_=n("s_sand", (0.310, 0.235, 0.145), 0.95, (0.230, 0.170, 0.100), 160, 0.4), plumv=n("s_plum", (0.140, 0.060, 0.065), 0.95, (0.095, 0.040, 0.044), 160, 0.4),
        gown=n("s_gown", (0.400, 0.255, 0.110), 0.92, (0.310, 0.190, 0.078), 500, 0.15), cap_=n("s_cap", (0.72, 0.69, 0.61), 0.92, (0.64, 0.61, 0.53), 60, 0.3), shawl_=n("s_shawl", (0.300, 0.110, 0.070), 0.97, (0.215, 0.075, 0.046), 260, 0.4), auburn_=n("s_aub", (0.150, 0.056, 0.022), 0.38, (0.080, 0.028, 0.012), 90),
        wig=n("s_wig", (0.66, 0.63, 0.55), 0.85, (0.50, 0.475, 0.41), 160, 0.7), robe=blk("s_robe", (0.024, 0.021, 0.022), (0.014, 0.012, 0.013)), scarlet=n("s_scar", (0.330, 0.030, 0.026), 0.9, (0.250, 0.020, 0.018), 200, 0.2),
        wax_=n("s_wax", (0.66, 0.57, 0.40), 0.45, (0.55, 0.46, 0.31), 20, 0.1), iron_=BI._metal(n("s_iron", (0.060, 0.058, 0.060), 0.55, (0.034, 0.031, 0.030), 40, 0.4), 0.6), brass_=BI._metal(n("s_brass", (0.430, 0.290, 0.110), 0.34, (0.300, 0.195, 0.070), 60, 0.1), 0.9),
        tooth_=n("s_tooth", (0.70, 0.66, 0.54), 0.25, (0.58, 0.53, 0.41), 200),
    )
    brick = BZ.blocks("s_brick", (0.170, 0.078, 0.046), (0.105, 0.050, 0.032), (0.110, 0.092, 0.070), 0.235, 0.080, 0.7, gap=0.010)
    brick2 = BZ.blocks("s_brick2", (0.150, 0.092, 0.058), (0.090, 0.058, 0.040), (0.095, 0.080, 0.062), 0.235, 0.080, 0.7, gap=0.010)
    cob = BZ.cobble("s_cob")
    next(q for q in cob.node_tree.nodes if q.type == "MIX_RGB").inputs["Color2"].default_value = (0.110, 0.092, 0.066, 1)
    fog = lambda q, k=0.045, most=0.97: BI.air(q, k, most)      # noqa: E731
    m.update(
        brick=fog(brick), brick2=fog(brick2), cob=fog(cob), cope=fog(n("s_cope", (0.200, 0.180, 0.145), 0.9, (0.135, 0.120, 0.095), 6, 0.5)), slab=fog(n("s_slab", (0.180, 0.165, 0.135), 0.7, (0.110, 0.100, 0.082), 3, 0.5)),
        earth=fog(n("s_earth", (0.060, 0.046, 0.030), 1.0, (0.030, 0.024, 0.016), 7, 0.8)), roofs=fog(n("s_roofs", (0.052, 0.046, 0.042), 0.85, (0.034, 0.030, 0.028), 3, 0.5)), pot=fog(n("s_pot", (0.165, 0.085, 0.050), 0.9, (0.100, 0.052, 0.032), 6, 0.4)),
        bars=fog(BI._metal(n("s_bars", (0.036, 0.034, 0.034), 0.5, (0.022, 0.020, 0.020), 30, 0.3), 0.4)), leaf=fog(n("s_leaf", (0.062, 0.070, 0.030), 0.8, (0.034, 0.040, 0.018), 9)), twig=fog(n("s_twig", (0.048, 0.038, 0.028), 0.95, (0.028, 0.022, 0.016), 20, 0.5)),
        plank=fog(U._wood("s_plank", (0.150, 0.098, 0.055), (0.076, 0.048, 0.027), "z", 1.0, 0.5)), door_=fog(U._wood("s_door", (0.105, 0.040, 0.026), (0.060, 0.022, 0.015), "z", 1.0, 0.3)), oakx=U._wood("s_oakx", (0.190, 0.105, 0.050), (0.092, 0.048, 0.024), "x", 1.0, 0.4), oakz=U._wood("s_oakz", (0.155, 0.084, 0.041), (0.076, 0.040, 0.020), "z", 1.0, 0.4),
        plast=n("s_plast", (0.330, 0.265, 0.170), 0.95, (0.240, 0.185, 0.112), 2.2, 0.25), dado=U._wood("s_dado", (0.105, 0.056, 0.028), (0.052, 0.027, 0.014), "z", 1.0, 0.35), dadox=U._wood("s_dadox", (0.115, 0.061, 0.030), (0.057, 0.030, 0.015), "x", 1.0, 0.35), pewter_=BI._metal(n("s_pewter", (0.300, 0.285, 0.260), 0.36, (0.200, 0.190, 0.172), 40, 0.2), 0.85),
        foam=n("s_foam", (0.62, 0.56, 0.42), 0.8, (0.54, 0.48, 0.34), 40, 0.4), rope_=n("s_rope", (0.300, 0.220, 0.120), 0.95, (0.200, 0.140, 0.074), 120, 0.4), paste_=n("s_past", (0.340, 0.290, 0.210), 0.9, (0.240, 0.200, 0.140), 12, 0.2))
    for k, c, e in (("gas", (1.0, 0.66, 0.26), 4.5), ("litw", (1.0, 0.58, 0.22), 1.3), ("dayw", (0.80, 0.74, 0.60), 1.6), ("moon", (0.98, 0.84, 0.58), 1.1)):
        m[k], m[k + "k"] = V.emit("s_" + k, c, e)
    m["news"] = BL.paper("s_news", "soot_news", 0.9, (0.55, 0.50, 0.38))
    m["redi"], m["redik"] = V.emit("s_redi", (1.0, 0.030, 0.008), 0.55)
    m["redd"] = g(n("s_redd", (0.260, 0.014, 0.010), 0.10, (0.120, 0.006, 0.004), 900), 0.10, 0.6)
    return m


# ---------------------------------------------------------------- faces
def bump(v, at, d, r):
    """Moves the sculpt near a point (both sides if x is not 0)."""
    for s in ((-1, 1) if at[0] else (1,)):
        w = np.exp(-(((v - np.array((s * at[0], at[1], at[2]))) / r) ** 2).sum(1))
        v += w[:, None] * np.array((s * d[0], d[1], d[2]))
    return v


def jackface(v):
    """The same young man, hungrier: hollow cheeks, a long jaw, brows that hang over the eyes, ears that run to a point."""
    bump(v, (0.058, -0.050, -0.046), (-0.0062, 0.003, 0), 0.024), bump(v, (0.060, -0.055, -0.010), (0.0050, -0.002, 0.001), 0.016), bump(v, (0, -0.082, -0.108), (0, -0.004, 0.0040), 0.024)
    bump(v, (0.022, -0.092, 0.024), (0, -0.0035, -0.0020), 0.013), bump(v, (0.082, 0.006, 0.034), (0.006, 0.006, 0.020), 0.013), bump(v, (0.034, -0.078, -0.086), (0.0062, 0, 0.002), 0.024)
    return v


def warped(fn, cls, *a, **k):
    """A sculpted head whose clay is pushed about before the hair goes on."""
    old = BI.load

    def load(name):
        q, v, me = old(name)
        return q, fn(v.copy()), me
    BI.load = load
    try:
        return cls(*a, **k)
    finally:
        BI.load = old


def neckless(h, z=-0.178):
    """The bust ends where a collar begins."""
    bm = bmesh.new()
    bm.from_mesh(h.me)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.calc_center_median().z < z], context="FACES_ONLY")
    bm.to_mesh(h.me), bm.free()


def topper(name, m, par, at=(0, 0.012, 0.050), k=1.0, h=0.155, tilt=0.10):
    """A tall hat. Policemen wore them too."""
    r = H.empty(name, par)
    r.matrix_local = tr(at) @ rot(tilt, 4, "X") @ Matrix.Scale(k, 4)
    ring = lambda a, b, z, f=0.0: [(C(t) * a, S(t) * b, z + f * C(2 * t)) for t in [2 * PI * i / 72 for i in range(72)]]    # noqa: E731
    D.loft(name + "_o", [ring(0.0850, 0.1040, 0.0), ring(0.0865, 0.1055, 0.006), ring(0.0845, 0.1030, h * 0.35), ring(0.0850, 0.1035, h * 0.70), ring(0.0900, 0.1090, h * 0.97), ring(0.0890, 0.1080, h), ring(0.0820, 0.1000, h + 0.002), ring(0.001, 0.001, h + 0.001)], m["topper"], r)
    D.loft(name + "_b", [ring(0.0840, 0.1030, 0.006), ring(0.1050, 0.1240, 0.004, 0.003), ring(0.1240, 0.1420, 0.006, 0.010), ring(0.1262, 0.1442, 0.003, 0.010), ring(0.1235, 0.1415, 0.000, 0.010), ring(0.1050, 0.1240, -0.001, 0.003), ring(0.0840, 0.1030, 0.0)], m["topper"], r, cap=False)
    D.loft(name + "_r", [ring(0.0885, 0.1075, 0.006), ring(0.0888, 0.1078, 0.010), ring(0.0876, 0.1066, 0.034), ring(0.0862, 0.1050, 0.036)], m["ribbonk"], r, cap=False)
    return r


class Cloak:
    """Wide and black, blue inside, a collar that stands up to the ears. set(M, k, t, open, fly, wind): M is the frame of whoever wears it (floor, facing -Y), k his size."""
    NU, NA = 46, 150

    def __init__(self, m, name="cl"):
        self.root = H.empty(name)
        z = [[(0, 0, 0)] * self.NA for _ in range(self.NU)]
        self.o = D.loft(name + "_c", z, m["cloak"], self.root, cap=False, closed=False)
        self.o.data.flip_normals()
        a = np.linspace(0, 1, self.NA)
        self.q, self.u = np.meshgrid(a, np.linspace(-0.12, 1, self.NU))
        self.clasp = [lathe(name + "_k", [(0.001, 0.006), (0.010, 0.005), (0.014, 0.0), (0.013, -0.003)], m["brass_"], self.root, n=20) for _ in range(2)]
        self.chain = [D.tube(name + "_l", [Vector((C(b) * 0.0060, S(b) * 0.0042, 0)) for b in [2 * PI * i / 10 for i in range(11)]], 0.0013, m["brass_"], self.root) for _ in range(9)]
        self.set()

    def set(self, M=None, k=1.0, t=0.0, op=0.42, fly=0.0, wind=0.0, lift=(0.0, 0.0), z0=1.352, hem=0.20, low=0.0, wall=None):
        """op: half of the opening in front, radians at the hem. fly 0..1: how far the hem stands out behind. lift: how far each side is held up and out, like a wing."""
        if M is None:
            self.root.matrix_world = FAR
            return
        self.root.matrix_world = M @ Matrix.Scale(k, 4)
        u, q = self.u, self.q
        w = np.clip(u, 0, 1)
        o = 0.30 + (op - 0.30) * np.clip(w * 1.5, 0, 1)
        a = -PI / 2 + o + (2 * PI - 2 * o) * q
        ca, sa = np.cos(a), np.sin(a)
        rx = np.interp(u, (-0.12, -0.05, 0.0, 0.05, 0.14, 0.24, 0.5, 1.0), (0.098, 0.088, 0.086, 0.150, 0.228, 0.278, 0.318, 0.375))
        ry = np.interp(u, (-0.12, -0.05, 0.0, 0.05, 0.14, 0.24, 0.5, 1.0), (0.106, 0.092, 0.086, 0.112, 0.150, 0.176, 0.215, 0.300))
        z = np.interp(u, (-0.12, -0.05, 0.0, 0.05, 0.14, 0.24, 1.0), (z0 + 0.105, z0 + 0.045, z0, z0 - 0.018, z0 - 0.065, z0 - 0.155, hem))
        z = z - 0.045 * np.clip(-u / 0.12, 0, 1) * np.clip(-sa, 0, 1)
        fo = np.clip((w - 0.10) / 0.5, 0, 1)
        f = fo * (0.050 * np.sin(11 * a + 1.3 * np.sin(2 * a) + 0.6 * wind * np.sin(2.6 * t)) + 0.028 * np.sin(23 * a + 2 * w + 1.0))
        x, y = ca * rx * (1 + f), sa * ry * (1 + f)
        back = np.clip(sa * 0.5 + 0.5, 0, 1)
        g = fly * w ** 1.25
        fl = np.sin(7.5 * t - 5.0 * w + 2.0 * ca) * 0.055 * (fly + wind) * w
        y = y + g * (0.62 * back + 0.20) + fl * (0.4 + back)
        z = z + g * 0.62 * (0.35 + 0.65 * back) + fl * 0.8
        x = x * (1 + 0.85 * g)
        for s, l in zip((-1, 1), lift):
            if l:
                h = l * np.clip(ca * s, 0, 1) ** 0.8 * w ** 0.9
                x, z = x + s * h * 0.62, z + h * 0.80
        z = np.maximum(z, low)
        if wall:                                                # (x0, x1, top): where he sits on a wall the cloth lies on it, beside it it hangs
            W_ = np.array(self.root.matrix_world)
            P = np.stack([x.ravel(), y.ravel(), z.ravel(), np.ones(x.size)])
            Q_ = W_ @ P
            on = (Q_[0] > wall[0] - 0.05) & (Q_[0] < wall[1] + 0.05)
            Q_[2] = np.where(on, np.maximum(Q_[2], wall[2] + 0.02), Q_[2])
            P = np.linalg.inv(W_) @ Q_
            x, y, z = (P[k].reshape(x.shape) for k in range(3))
        self.o.data.vertices.foreach_set("co", np.stack([x, y, z], 2).astype(np.float32).ravel())
        self.o.data.update()
        i = int(np.argmin(np.abs(self.u[:, 0] - 0.045)))
        p = [Vector((float(x[i, j]), float(y[i, j]) - 0.006, float(z[i, j]))) for j in (2, self.NA - 3)]
        for c, v in zip(self.clasp, p):
            c.matrix_local = tr(v) @ rot(PI / 2, 4, "X")
        for j, c in enumerate(self.chain):
            e = (j + 0.5) / 9
            v = p[0].lerp(p[1], e) + Vector((0, -0.004, -0.030 * S(PI * e)))
            c.matrix_local = tr(v) @ rot(-0.8 * C(PI * e), 4, "Y") @ rot(PI / 2 * (j % 2), 4, "X")


class Jack:
    """Tall and thin, in tight white oilskin, a tall hat. The cloak is a thing of its own. pose(M, …) then face(…)."""
    K = 1.13

    def __init__(self, m):
        self.m, k = m, self.K
        g = self.g = BL.Gent(dict(m, shirtw=m["oil"], brass=m["oil"], boot=m["oil"], sole=m["ribbonk"], band=m["oil"], skinm=m["chalk"]), "jk", k, "oil", "oil", "oil", 0.0, 4, skirt=False)
        for o in [o for o in fam(g.head) if o != g.head] + [o for o in fam(g.root) if o.name.startswith(("l_pocket", "l_button"))]:
            bpy.data.objects.remove(o)
        for o in fam(g.root):                                   # thinner than anybody ought to be
            if o.name.startswith(("l_coat", "l_seat")):
                for v in o.data.vertices:
                    v.co.x *= 0.88
                    v.co.y *= 0.86
        rows = [[(C(a) * w, S(a) * d - 0.001, z) for a in [2 * PI * i / 60 for i in range(60)]] for z, w, d in ((0.872, 0.160, 0.118), (0.874, 0.1655, 0.1225), (0.912, 0.1655, 0.1225), (0.914, 0.160, 0.118))]
        D.loft("jk_belt", rows, m["ribbonk"], g.root, cap=False), bx("jk_buckle", (0, -0.1250, 0.893), (0.052, 0.008, 0.046), m["brass_"], g.root, 0.003)
        for h in g.hands:                                       # long white fingers
            for o in fam(h.root):
                if o.type == "MESH" and "sleeve" not in o.name:
                    for i in range(len(o.data.materials)):
                        o.data.materials[i] = m["chalk"]
        zc = g.zs + 0.185
        self.at = Vector((0, -0.014, zc))
        mm = dict(m, teeth=m["tooth_"])
        self.h = warped(jackface, RU.Head, "jf", "deacon", mm, m["chalk"], None, m["redd"], m["slickk"], 8, False, True)
        neckless(self.h, -0.170)
        self.hat = topper("jh", m, self.h.head, (0, 0.010, 0.046), 1.03, 0.170, 0.10)
        nk = zc - 0.165                                         # a white collar up to the jaw
        D.loft("jk_col", [[(C(a) * r, S(a) * (r + 0.004) + 0.006 + 0.012 * (z > 0.03), nk + z - 0.012 * max(0, -S(a)) * (z > 0.03)) for a in [2 * PI * i / 60 for i in range(60)]] for z, r in ((-0.055, 0.112), (-0.030, 0.092), (-0.004, 0.074), (0.030, 0.066), (0.058, 0.0655), (0.061, 0.063), (0.050, 0.060))], m["oil"], g.root, cap=False)
        self.spark = []
        for e in self.h.eyes:                                   # a coal behind each eye
            q = lathe("jk_spark", [(0.0001, -0.0012), (0.0040, 0.0), (0.0001, 0.0012)], m["redi"], None, n=16)
            q.visible_shadow = q.visible_diffuse = False
            self.spark.append(q)
        self.eye = self.mouth = Vector((0, 0, 0))
        g.pose(Matrix.Identity(4), feet=((-0.095, 0.02, 0, 0), (0.095, -0.03, 0, 0)))
        self.t0 = g.T.inverted()
        self.hide()

    def parts(self):
        return self.g.parts() + [o for o in fam(self.h.root) if o.type != "EMPTY"]

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = FAR
        for q in self.spark:
            q.matrix_world = FAR

    def wear(self):
        """Where a cloak hangs on him now: his chest, as if he stood under it."""
        return self.g.T @ self.t0

    def pose(self, M, face=None, sparks=1.0, **kw):
        """face: keywords of ruban.Head.set."""
        kw.setdefault("feet", ((-0.095, 0.02, 0, 0), (0.095, -0.03, 0, 0)))
        self.g.pose(M, **kw)
        self.M = M
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.92, smile=0.0), **(face or {})))
        bpy.context.view_layer.update()
        self.mouth = self.h.head.matrix_world @ Vector((0, -0.098, -0.070))
        self.eye = self.h.head.matrix_world @ Vector((0, -0.085, 0.007))
        for e, q in zip(self.h.eyes, self.spark):
            q.matrix_world = e.matrix_world @ tr((0, -0.0142, 0)) @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((1.05 * sparks + 1e-4, 1.05 * sparks + 1e-4, 1, 1))


class Jane:
    """Eighteen, a mob cap, a mustard gown, a rust shawl. Not frightened of much."""

    def __init__(self, m):
        def soft(v):
            bump(v, (0.050, -0.058, -0.040), (0.0045, -0.002, 0), 0.024), bump(v, (0, -0.075, -0.100), (0, 0.003, 0.005), 0.026)
            return v
        r = warped(soft, RU.Lady, "ja", dict(m, brown=m["auburn_"], black=m["gown"]), False, "black")
        self.r, self.h, self.g = r, r.h, r.g
        r.rib.none()
        hd = self.h.head
        n = 96                                                  # the cap: a soft bag, a band, a frill
        rows = []
        for z, w, d, y, fr in ((0.046, 0.0885, 0.106, 0.010, 0.0), (0.052, 0.0900, 0.108, 0.010, 0.0), (0.064, 0.0980, 0.117, 0.018, 0.020), (0.082, 0.1020, 0.124, 0.028, 0.022), (0.104, 0.0960, 0.118, 0.036, 0.022), (0.124, 0.0780, 0.096, 0.042, 0.020), (0.136, 0.0480, 0.060, 0.045, 0.014), (0.140, 0.001, 0.001, 0.045, 0)):
            rows.append([(C(a) * w * (1 + fr * S(17 * a + z * 9)), y + S(a) * d * (1 + fr * S(17 * a + z * 9)), z + 0.40 * (0.0 - S(a)) * 0.030 - 0.020 * max(0, S(a))) for a in [2 * PI * i / n for i in range(n)]])
        D.loft("ja_cap", rows, m["cap_"], hd)
        rows = []
        for q in np.linspace(0, 1, 9):
            wv = lambda a: S(27 * a + 1.1 * S(3 * a)) * q      # noqa: B023, E731
            rows.append([(C(a) * (0.0890 + 0.021 * q + 0.0050 * wv(a)), 0.010 + S(a) * (0.1070 + 0.019 * q + 0.0050 * wv(a)), 0.054 - 0.020 * q ** 1.4 + 0.0022 * wv(a + 0.05) + 0.012 * (0.0 - S(a)) - 0.020 * max(0, S(a))) for a in [2 * PI * i / 400 for i in range(400)]])
        D.loft("ja_frill", rows, m["cap_"], hd, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0012
        D.loft("ja_band", [[(C(a) * (0.0905 + q), 0.010 + S(a) * (0.1085 + q), 0.052 + z + 0.012 * (0.0 - S(a)) - 0.020 * max(0, S(a))) for a in [2 * PI * i / 80 for i in range(80)]] for z, q in ((-0.006, 0.0), (-0.004, 0.002), (0.006, 0.002), (0.008, 0.0))], m["shawl_"], hd, cap=False)
        L, rr = [], np.random.default_rng(4)                    # curls over both temples, as they wore them
        for s in (-1, 1):
            for k in range(6):
                a0, r0 = 1.02 + 0.115 * k, 0.0085
                for h_ in range(46):
                    ph, dr = rr.uniform(0, 2 * PI), rr.uniform(0.55, 1.0)
                    pts = []
                    for u in np.linspace(0, 1, 34):
                        zz = 0.046 - (0.080 + 0.012 * S(k * 2.1)) * u
                        b = np.array(self.h.on((s * S(a0), -C(a0), 0.35 - 0.9 * u), 0.0105))
                        q_ = ph + 0.5 + 15.0 * u + k
                        w_ = r0 * dr * (0.35 + 0.65 * S(PI * min(1, 0.12 + u * 0.95)))
                        pts.append((b[0] + s * C(q_) * w_ * 0.8, b[1] + S(q_) * w_, zz))
                    L.append(pts)
        E.tubes("ja_curl", L, 0.00055, m["auburn_"], hd, 4)
        r.body.location = RU.HC + Vector((0, 0.004, -0.030))
        rs = []                                                 # the shawl, crossed in front
        for j in range(36):
            u = j / 35
            row = []
            for i in range(161):
                a = -PI / 2 + 0.03 + (2 * PI - 0.06) * i / 160
                fr = max(0.0, -S(a)) ** 3
                w, d = float(np.interp(u, (0, 0.12, 0.35, 0.7, 1), (0.098, 0.154, 0.200, 0.218, 0.236))), float(np.interp(u, (0, 0.12, 0.35, 0.7, 1), (0.088, 0.128, 0.160, 0.170, 0.182)))
                f = 1 + (0.020 * S(a * 9 + 1.6 * S(a * 2)) + 0.012 * S(a * 21 + 1)) * u ** 0.8
                row.append((C(a) * w * f, S(a) * d * f + 0.004, 1.322 - 0.030 * fr - (0.330 + 0.09 * fr + 0.10 * max(0, S(a)) ** 2) * u - 0.020 * abs(C(a)) * u))
            rs.append(row)
        self.shawl = D.loft("ja_shawl", rs, m["shawl_"], self.g.root, cap=False, closed=False)
        self.shawl.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        self.eye = Vector((0, 0, 0))

    def pose(self, M, hands=(None, None), hint=(0.55, 0.45, -0.60), **k):
        self.r.pose(M, hands, hint, **k)
        self.eye = M @ (RU.HC + Vector((0, -0.08, -0.030)))

    def hide(self):
        self.r.hide()

    def parts(self):
        return self.r.parts()


class Judge:
    """An old head under a wig that has seen fifty winters, small spectacles, a black robe with a scarlet sash. He only exists above his desk."""

    def __init__(self, m):
        self.root = H.empty("ju")
        h = self.h = RU.Head("jf2", "gramps", m, m["skold"], self.root, m["iris"], m["wig"], 9, True, True)
        for o in h.hair:
            bpy.data.objects.remove(o)
        h.hair = []
        hd = h.head
        # the wig: a cap in soft waves, a row of rolls over each ear, two short tails behind
        rows = []
        for i in range(97):
            a = -PI + 2 * PI * i / 96
            lo = float(np.interp(abs(a), (0, 0.55, 0.95, 1.25, 1.5, 3.2), (0.80, 0.72, 0.36, -0.02, -0.40, -0.75)))
            rows.append([tuple(h.on((S(a) * C(b), -C(a) * C(b), S(b)), 0.010 + 0.008 * S(PI * min(1, j / 9)) + 0.0028 * S(b * 26 + 2 * C(2 * a)))) for j, b in enumerate(np.linspace(lo, PI / 2, 44))])
        D.loft("ju_wig", rows, m["wig"], hd, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        for s in (-1, 1):
            for k in range(6):
                z, y = 0.030 - 0.0265 * k, 0.014 + 0.004 * k
                R_ = 0.0150 + 0.0006 * k
                x = 0.099 + 0.003 * S(k * 0.9)
                L = []
                for q in range(4):                              # a roll is a spiral seen from the end
                    L.append([(x * s + s * 0.004 * q, y - 0.036 + 0.072 * v, z + 0) for v in np.linspace(0, 1, 12)])
                D.loft("ju_roll", [[(s * x + C(b) * r_ * 0.8, y + yy, z + S(b) * r_) for b in [2 * PI * i / 22 for i in range(22)]] for yy, r_ in ((-0.040, R_ * 0.30), (-0.042, R_ * 0.75), (-0.036, R_), (0.0, R_ * 1.04), (0.036, R_), (0.041, R_ * 0.7), (0.039, R_ * 0.3))], m["wig"], hd)
        for s in (-1, 1):
            D.tube("ju_glass", [Vector((s * 0.0300 + C(a) * 0.0200, -0.1010, -0.004 + S(a) * 0.0170)) for a in [2 * PI * i / 28 for i in range(29)]], 0.0013, m["brass_"], hd)
            D.tube("ju_glass", [Vector((s * 0.0500, -0.1005, 0.000)), Vector((s * 0.074, -0.060, 0.006)), Vector((s * 0.084, -0.010, 0.010))], 0.0011, m["brass_"], hd)
        D.tube("ju_glass", [Vector((-0.0105, -0.1015, 0.0)), Vector((0, -0.1060, 0.006)), Vector((0.0105, -0.1015, 0.0))], 0.0013, m["brass_"], hd)
        rows = []                                               # the robe
        for z, w, d, yc in ((-0.80, 0.300, 0.190, 0.03), (-0.52, 0.292, 0.180, 0.03), (-0.38, 0.262, 0.150, 0.03), (-0.300, 0.215, 0.115, 0.03), (-0.250, 0.140, 0.090, 0.030), (-0.222, 0.082, 0.074, 0.030), (-0.205, 0.070, 0.066, 0.030)):
            rows.append([(C(a) * w * (1 + 0.020 * S(15 * a + 9 * z)), yc + S(a) * d * (1 + 0.020 * S(15 * a + 9 * z)), z) for a in [2 * PI * i / 110 for i in range(110)]])
        D.loft("ju_robe", rows, m["robe"], self.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        D.loft("ju_sash", [[(x0 + 0.030 * v, 0.03 - math.sqrt(max(0.0, 1 - ((x0 + 0.030 * v) / w) ** 2)) * d - 0.010, z) for v in np.linspace(-1, 1, 9)] for z, x0, w, d in ((-0.262, 0.062, 0.160, 0.096), (-0.30, 0.076, 0.215, 0.115), (-0.38, 0.080, 0.262, 0.150), (-0.52, 0.060, 0.292, 0.180), (-0.80, 0.030, 0.300, 0.190))], m["scarlet"], self.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        for s in (-1, 1):                                       # two white bands at the throat
            D.loft("ju_band", [[(s * (0.013 + 0.009 * u) + 0.013 * v * (0.8 + 0.4 * u), -0.050 - 0.058 * min(1, u * 1.4) - 0.004 * (1 - v * v), -0.215 - 0.125 * u) for v in np.linspace(-1, 1, 7)] for u in np.linspace(0, 1, 9)], m["cap_"], self.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0025
        D.loft("ju_neck", [[(C(a) * r, 0.026 + S(a) * r, z) for a in [2 * PI * i / 50 for i in range(50)]] for z, r in ((-0.235, 0.068), (-0.200, 0.0585), (-0.168, 0.0560), (-0.165, 0.0535))], m["cap_"], self.root, cap=False)
        self.hand = [E.myhand(f"juh{s}", m, m["skold"], m["nail"], m["robe"], s, size=0.94) for s in (-1, 1)]
        self.hide()

    def hide(self):
        self.set(None)

    def set(self, M=None, hands=(None, None), **k):
        self.root.matrix_world = FAR if M is None else M
        for h, q in zip(self.hand, hands):
            h.place(q)
        if M is not None:
            self.h.set(**k)


def people(m):
    """The policeman; three men and the landlord at the bar; me, from behind."""
    base = dict(m, skinm=m["gskin"], shirtw=m["cap_"], brass=m["brass_"], boot=m["shoe"])
    pc = BL.Gent(base, "pc", 1.13, "uni", "uni", "brownh", 0.0, 5)
    topper("pch", m, pc.head, tuple(Vector((0, 0.006, 0.046)) + pc.hc), 1.02, 0.150, 0.04)
    for j in range(5):                                          # a stock at the neck, a second row of buttons
        z = 0.875 + 0.088 * j
        for s in (-1, 1):
            b = lathe("l_btn", [(0.0001, 0.005), (0.007, 0.004), (0.0095, 0.0)], m["brass_"], pc.root, n=16)
            b.matrix_local = tr((s * (0.050 + 0.007 * j), -0.142 + 0.004 * abs(j - 2), z)) @ rot(PI / 2, 4, "X")
    q = dict(base, old=m["oldsk"])
    p1 = BL.Gent(q, "p1", 1.10, "rust", "trous", "silver", 0.85, 21, skirt=False)
    p2 = BL.Gent(base, "p2", 1.06, "moss_", "trous", "brownh", 0.35, 22, skirt=False)
    p3 = TI.Logger(dict(base, wool1=m["sand_"]), "p3", 1.12, "wool1", "pants", "cap", "wool", "brownh", 0.9, 23, 5000)
    lord = BL.Gent(base, "p4", 1.14, "cap_", "trous", "slick", 0.0, 24, skirt=False)
    me = BL.Gent(base, "me", 1.12, "wool", "trous", "brownh", 0.0, 25, skirt=False)
    return pc, (p1, p2, p3, lord), me


def sleeve(name, m, s, key="wool"):
    return E.myhand(name, m, m["meskin"], m["nail"], m[key], s, size=0.97)


# ---------------------------------------------------------------- small things
class Candle:
    """A stub in a brass chamberstick. The origin is under the dish; the ring for the finger is at +X. set(M, on, t)."""

    def __init__(self, m, name="cn", col=(1.0, 0.56, 0.16), hue=(1.0, 0.52, 0.18), light=(1.0, 0.60, 0.28)):
        r = self.root = H.empty(name)
        lathe(name + "_d", [(0.0001, 0.000), (0.052, 0.000), (0.064, 0.012), (0.066, 0.012), (0.054, 0.003), (0.020, 0.004), (0.0165, 0.010), (0.0165, 0.034), (0.0205, 0.036), (0.0200, 0.039), (0.0140, 0.038), (0.0001, 0.036)], m["brass_"], r, n=48)
        D.tube(name + "_r", [Vector((0.080 + C(a) * 0.017, 0, 0.016 + S(a) * 0.017)) for a in [2 * PI * i / 24 for i in range(25)]], 0.0030, m["brass_"], r)
        lathe(name + "_w", [(0.0125, 0.030), (0.0125, 0.105), (0.0118, 0.109), (0.0085, 0.107), (0.0001, 0.106)], m["wax_"], r, n=30)
        D.tube(name + "_dr", [Vector((0.0118, -0.004, 0.108)), Vector((0.0136, -0.005, 0.098)), Vector((0.0138, -0.005, 0.074)), Vector((0.0132, -0.005, 0.070))], 0.0022, m["wax_"], r)
        D.tube(name + "_wk", [Vector((0, 0, 0.105)), Vector((0.0006, 0, 0.113)), Vector((0.0016, 0, 0.119))], 0.0010, m["cut"], r)
        fm, self.fk = V.emit(name + "_f", col, 5.0)
        self.fl = lathe(name + "_fl", [(0.0004, -0.004), (0.0042, 0.003), (0.0060, 0.010), (0.0050, 0.020), (0.0028, 0.031), (0.0010, 0.040), (0.0001, 0.044)], fm, None, n=20)
        self.fl.visible_shadow = self.fl.visible_diffuse = False
        self.halo = HU.halo(name + "_h", hue)
        self.li = BZ.lamp(name + "_l", "POINT", light, 0.0, 0.012)
        self.set()

    def set(self, M=None, on=1.0, t=0.0, cam=(0, 0, 0), e=3.4, lean=(0.0, 0.0), glow=0.30):
        self.root.matrix_world = FAR if M is None else M
        if M is None or on < 0.01:
            self.fl.matrix_world, self.li.data.energy = FAR, 0.0
            self.halo((0, 0, -300), cam, 1, 0)
            self.tip = None if M is None else M @ Vector((0.0016, 0, 0.118))
            return
        p = self.tip = M @ Vector((0.0016, 0, 0.118))
        fk = 1 + 0.06 * S(9.1 * t) + 0.05 * S(14.7 * t + 1)
        self.fl.matrix_world = tr(p) @ rot(lean[0] + 0.05 * S(6.3 * t), 4, "Y") @ rot(-lean[1] + 0.04 * S(5.1 * t + 2), 4, "X") @ Matrix.Diagonal((on ** 0.5, on ** 0.5, on * fk, 1))
        q = p + Vector((0, 0, 0.018))
        self.li.location, self.li.data.energy = q, e * on * fk
        self.halo(tuple(q), cam, 0.16 * (0.6 + 0.4 * on), glow * on * fk)


class Breath:
    """Fire out of his mouth: blue, white where it is born. set(p, d, k, t, cam): from p along d; k 0..1 how far it has got."""
    N = 76

    def __init__(self, sc):
        self.p = E.Puffs("br", self.N, True)
        self.core = [HU.halo(f"br_c{k}", c) for k, c in enumerate(((0.55, 0.78, 1.0), (0.10, 0.30, 1.0), (0.06, 0.20, 0.95)))]
        self.li = [BZ.lamp(f"br_l{k}", "POINT", c, 0.0, 0.05) for k, c in enumerate(((0.34, 0.56, 1.0), BLUE))]
        self.set()

    def set(self, p=None, d=(0, -1, 0), k=0.0, t=0.0, cam=(0, 0, 0), L=0.75, w=0.30, e=1.0, up=0.10, fwd=0.0):
        if p is None or k < 0.01:
            self.p.hide()
            for c in self.core:
                c((0, 0, -300), cam, 1, 0)
            for q in self.li:
                q.data.energy = 0.0
            return
        p, d = Vector(p), Vector(d).normalized()
        sx = d.cross(Vector((0, 0, 1)))
        sx = sx.normalized() if sx.length > 1e-3 else Vector((1, 0, 0))
        uz = sx.cross(d).normalized()
        fw = (Vector(cam) - p).normalized() * fwd                # in front of his face and hat: a card that cuts through them draws an edge
        for i in range(self.N):
            u = (i / self.N + 1.55 * t) % 1.0                   # each tongue is born at the lips and goes out at the end
            v = u * k
            g = i * 2.399963
            q = p + d * (L * v) + (sx * C(g) + uz * S(g)) * (w * v * (0.30 + 0.55 * ((i * 7) % 10) / 10)) + Vector((0, 0, up * v * v)) + fw * (0.35 + 0.65 * min(1.0, 3 * v))
            r = 0.040 + 0.27 * v * (0.7 + 0.6 * ((i * 11) % 10) / 10)
            a = min(1.0, u * 9) * (1 - u) ** 0.9 * k * 0.80 * min(1.0, k / 0.75) ** 1.6     # while they are all still at the lips: thin, or they close to a ball
            hot = max(0.0, 1 - u * 2.6)
            col = tuple(1.35 * (b * hot + c * (1 - hot)) * (1.25 - 0.75 * u) for b, c in zip((0.62, 0.84, 1.0), (0.035, 0.16, 0.95)))
            if (q - Vector(cam)).length < 0.22 or (i * 29) % self.N > self.N * (0.10 + 1.1 * k):     # a stack of cards deeper than the ray limit turns black
                q, a = Vector((0, 0, -300)), 0.0
            self.p.set(i, tuple(q), cam, r, 0.95 * a, col, 1.7 * t + i)
        fl = 1 + 0.10 * S(23 * t) + 0.08 * S(37 * t + 1)
        self.core[0](tuple(p + d * 0.05 * k + fw * 0.35), cam, 0.10 * k * fl, 0.55 * k)
        self.core[1](tuple(p + d * 0.24 * k + fw), cam, 0.34 * k * fl, 0.42 * k)
        self.core[2](tuple(p + d * 0.42 * k + fw * 1.1), cam, 0.95 * k * fl, 0.26 * k)
        self.li[0].location, self.li[0].data.energy = p + d * 0.10, 5.0 * e * k * fl
        self.li[1].location, self.li[1].data.energy = p + d * (0.40 * k * L / 0.75) + Vector((0, 0, 0.05)), 26.0 * e * k * fl


class Irons:
    """Two iron cuffs and three links between them."""

    def __init__(self, m):
        self.c = []
        for k in range(2):
            r = H.empty("ir")
            B.torus("ir_c", 0.0350, 0.0062, 0.0, m["iron_"], r, 0.80)
            bx("ir_l", (0.0, -0.044, 0.0), (0.030, 0.020, 0.018), m["iron_"], r, 0.003), lathe("ir_s", [(0.0001, 0.010), (0.0055, 0.009), (0.0055, -0.009), (0.0001, -0.010)], m["iron_"], r, (0.0, -0.058, 0.0), 14)
            self.c.append(r)
        self.k = [D.tube("ir_k", [Vector((C(a) * 0.0165, S(a) * 0.0100, 0)) for a in [2 * PI * i / 16 for i in range(17)]], 0.0034, m["iron_"], None) for _ in range(5)]
        self.set()

    def set(self, a=None, b=None):
        """a, b: where the two rings are (the arm runs along Z through them)."""
        self.c[0].matrix_world, self.c[1].matrix_world = (FAR, FAR) if a is None else (a, b)
        if a is None:
            for q in self.k:
                q.matrix_world = FAR
            return
        p, r = a @ Vector((0, -0.062, 0)), b @ Vector((0, -0.062, 0))
        sag = 0.5 * math.sqrt(max(0.0, 0.135 ** 2 - (r - p).length ** 2)) * 0.8
        for j, q in enumerate(self.k):
            e = (j + 0.5) / 5
            v = p.lerp(r, e) - Vector((0, 0, sag * 4 * e * (1 - e)))
            d = (r - p).normalized() - Vector((0, 0, sag * 4 * (1 - 2 * e) / max(0.03, (r - p).length)))
            q.matrix_world = tr(v) @ d.to_track_quat("X", "Z").to_matrix().to_4x4() @ rot(PI / 2 * (j % 2), 4, "X")


def cloth(name, m, w, d, h, seed, flap=0.30, soft=5.0):
    """A cloak that is not worn: w x d on the floor, h high in the middle, one corner turned over to the blue. Origin underneath."""
    r = H.empty(name)

    def f(u, v):
        x, y = (u - 0.5) * w, (v - 0.5) * d
        e = np.clip(1 - np.abs(2 * u - 1) ** soft, 0, 1) * np.clip(1 - np.abs(2 * v - 1) ** soft, 0, 1)
        n = V.nz(x * 1.0, y * 1.0, 4.2 / max(w, d), seed) * 0.6 + V.nz(x + 3, y * 0.4, 11.0 / max(w, d), seed + 4) * 0.4
        ridge = (1 - np.abs(2 * V.nz(x * 0.8 + 0.3 * y, y * 0.8, 5.0 / max(w, d), seed + 9) - 1)) ** 3
        k = 1 + 0.10 * (V.nz(np.arctan2(y, x) * 1.0 + 9, 0 * x + 1, 1.6, seed + 2) - 0.5) * np.abs(2 * u - 1)
        return x * k, y * k, 0.004 + h * e ** 0.6 * (0.55 + 0.55 * n + (0.35 if soft > 4 else 0.06) * ridge)
    o = V.grid(name + "_c", 110, 90, f, m["cloak"])
    o.parent = r
    if flap:
        def g(u, v):
            x0, y0 = w * 0.5 * 0.92, -d * 0.5 * 0.92
            x = x0 - flap * w * u * (1 - 0.5 * v) - 0.02 * w * v
            y = y0 + flap * d * 1.25 * v * (1 - 0.35 * u)
            base = f(np.clip(x / w + 0.5, 0, 1), np.clip(y / d + 0.5, 0, 1))[2]
            return x, y, base + 0.006 + 0.10 * h * np.sin(PI * u) * (1 - v) + 0.012 * h * np.sin(9 * u + 5 * v)
        q = V.grid(name + "_f", 30, 30, g, m["lining"])
        q.parent = r
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.004
    return r


class Tug:
    """The front of the cloak I am wearing, and a fist that pulls it: black outside, blue inside, the clasp still on it. set(a, b, side, up): from my chest a to his fist b."""
    NU, NV = 30, 44

    def __init__(self, m):
        self.root = H.empty("tug")
        self.o = D.loft("tug_c", [[(0, 0, 0)] * self.NV for _ in range(self.NU)], m["cloak"], self.root, cap=False, closed=False)
        self.o.data.flip_normals()
        self.c = lathe("tug_k", [(0.001, 0.006), (0.010, 0.005), (0.014, 0.0), (0.013, -0.003)], m["brass_"], self.root, n=24)
        self.set()

    def set(self, a=None, b=None, side=(1, 0, 0), up=(0, 0, 1), w=0.16, slack=0.0):
        if a is None:
            self.root.matrix_world = FAR
            return
        self.root.matrix_world = Matrix.Identity(4)
        a, b, X, Z = Vector(a), Vector(b), Vector(side).normalized(), Vector(up).normalized()
        co = []
        for i in range(self.NU):
            u = i / (self.NU - 1)                               # 0 on my chest, 1 in his hand and a little beyond
            c = a.lerp(b, u) - Z * 0.09 * slack * S(PI * u)
            for j in range(self.NV):
                v = 2 * j / (self.NV - 1) - 1
                hw = w * (1 - u) ** 0.75 + 0.010 + 0.020 * max(0.0, (u - 0.90) / 0.10)
                f = (0.016 + 0.004 * S(3 * u)) * S(9.5 * v + 1.5 * u) * (0.25 + 0.75 * S(PI * min(1, 0.15 + u * 0.9)))
                co.append(tuple(c + X * hw * v + Z * (f - 0.10 * (1 - u) * v * v)))
        self.o.data.vertices.foreach_set("co", np.array(co, np.float32).ravel())
        self.o.data.update()
        self.c.matrix_world = tr(a.lerp(b, 0.80) + Z * 0.012) @ Z.to_track_quat("Z", "Y").to_matrix().to_4x4()


def tag(m, words, w=0.115, h=0.062):
    r = H.empty("tg")
    o = V.grid("tg_p", 12, 8, lambda u, v: ((u - 0.5) * w, (v - 0.5) * h, 0.004 * np.sin(PI * u) + 0.002 * v), m["page"])
    o.parent = r
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0008
    for k, s in enumerate(words):
        K.text("tg_t", s, 0.0225, m["penink"], (0, h * (0.10 - 0.40 * k), 0.0058), (0, 0, 0), r, 0.0002, str(ROOT / "assets/fonts/HomemadeApple.ttf"))
    D.tube("tg_s", [Vector((-w * 0.46, 0, 0.004)), Vector((-w * 0.62, 0.012, 0.010)), Vector((-w * 0.90, 0.010, -0.004)), Vector((-w * 1.1, 0.020, -0.012))], 0.0011, m["rope_"] if "rope_" in m else m["wool"], r)
    return r


# ---------------------------------------------------------------- the town
def houses(par, m, M, spans, seed=1, far=False):
    """A row of narrow brick houses, front in the plane y = 0 of M facing -Y. spans: (x, width, height to the eaves). A few windows are lit."""
    q = random.Random(seed)
    W_, R_, P_, G_, L_, F_ = [], [], [], [], [], []
    for x, w, h in spans:
        W_.append((tr((x + w / 2, 2.5, h / 2)), (w - 0.02, 5.0, h)))
        a = 0.72
        for s in (-1, 1):                                       # the roof runs along the street
            ln = 2.75 / C(a)
            R_.append((tr((x + w / 2, 2.5 + s * 2.62 / 2, h + 1.31 * math.tan(a))) @ rot(-s * a, 4, "X"), (w + 0.10, ln, 0.12)))
        W_.append((tr((x + w - 0.45, 2.5, h + 1.9)), (0.80, 0.62, 3.0)))
        for k in range(q.randint(2, 4)):
            P_.append((x + w - 0.74 + 0.20 * k, 2.5, h + 3.40, 0.40 + 0.16 * q.random()))
        n = max(1, int(w / 1.7))
        for j in range(int(h / 2.7)):
            for i in range(n):
                on = q.random() < 0.28
                c = (x + w * (i + 0.5) / n, -0.005, 1.55 + 2.7 * j)
                (L_ if on else G_).append((tr(c), (0.86, 0.04, 1.40)))
                for dx, dz, sx, sz in ((0, 0, 0.035, 1.40), (0, 0, 0.86, 0.035), (0, 0.72, 0.98, 0.07), (0, -0.72, 1.06, 0.09), (-0.45, 0, 0.06, 1.44), (0.45, 0, 0.06, 1.44)):
                    F_.append((tr((c[0] + dx, -0.035, c[2] + dz)), (sx, 0.06, sz)))
    r = H.empty("t_row", par)
    r.matrix_local = M
    BZ.boxes("t_hw", W_, m["brick2" if seed % 2 else "brick"], r), BZ.boxes("t_hr", R_, m["roofs"], r)
    if G_:
        BZ.boxes("t_hg", G_, m["roofs"], r)
    if L_:
        BZ.boxes("t_hl", L_, m["litw"], r)
    BZ.boxes("t_hf", F_, m["cope"], r)
    for x, y, z, h in P_:
        lathe("t_pot", [(0.075, 0), (0.095, 0.03), (0.080, 0.08), (0.070, h - 0.06), (0.090, h - 0.03), (0.086, h), (0.060, h)], m["pot"], r, (x, y, z), 14, False)
    return r


def dome(par, m, at, k=1.0):
    """The big church, a long way off."""
    r = H.empty("t_dome", par)
    r.matrix_local = tr(at) @ Matrix.Scale(k, 4)
    lathe("t_dm", [(7.0, 0.0), (7.0, 9.0), (7.6, 9.2), (7.6, 10.0), (6.0, 10.2), (6.0, 13.0), (6.5, 13.2), (6.3, 14.6), (5.6, 16.6), (4.3, 18.6), (2.6, 19.9), (1.2, 20.4), (1.2, 22.4), (1.5, 22.6), (1.1, 23.6), (0.35, 24.5), (0.16, 27.5), (0.0, 27.6)], m["roofs"], r, n=40)
    BZ.boxes("t_db", [(tr((0, 0, 4.0)), (34, 9, 8.0)), (tr((-15, -2, 6.5)), (4, 4, 13)), (tr((15, -2, 6.5)), (4, 4, 13))], m["roofs"], r)
    for s in (-1, 1):
        lathe("t_dt", [(2.0, 13.0), (1.9, 14.5), (1.0, 16.0), (0.2, 18.0), (0.0, 18.1)], m["roofs"], r, (15 * s, -2, 0), 16)
    return r


def lamppost(par, m, at, h=2.95, bracket=None):
    """A gas lamp. bracket: which way it stands out from a wall, else it has a post."""
    r = H.empty("t_lamp", par)
    r.matrix_local = tr(at)
    if bracket is None:
        lathe("t_lp", [(0.11, 0), (0.12, 0.10), (0.085, 0.16), (0.075, 0.70), (0.060, 0.78), (0.042, 0.90), (0.034, h - 0.12), (0.055, h - 0.10), (0.050, h)], m["bars"], r, n=20)
        D.tube("t_lb", [Vector((-0.26, 0, h - 0.26)), Vector((0.26, 0, h - 0.26))], 0.012, m["bars"], r)
    else:
        b = Vector(bracket)
        D.tube("t_lb", [-b * 0.62 + Vector((0, 0, h - 0.40)), -b * 0.30 + Vector((0, 0, h - 0.10)), Vector((0, 0, h - 0.02))], 0.016, m["bars"], r), D.tube("t_lb", [-b * 0.62 + Vector((0, 0, h - 0.02)), Vector((0, 0, h - 0.02))], 0.014, m["bars"], r)
    F = []
    for i in range(4):                                          # four panes that lean out, a little roof
        a = PI / 4 + PI / 2 * i
        p, q = Vector((C(a) * 0.105, S(a) * 0.105, h)), Vector((C(a) * 0.175, S(a) * 0.175, h + 0.36))
        D.tube("t_lf", [p, q], 0.0085, m["bars"], r)
        a2 = a + PI / 2
        for z, w in ((h, 0.105), (h + 0.36, 0.175)):
            F.append([(C(a) * w, S(a) * w, z), (C(a2) * w, S(a2) * w, z)])
    E.tubes("t_lf", F, 0.009, m["bars"], r, 6)
    K_ = lambda w, z: [(C(PI / 4 + PI / 2 * i) * w, S(PI / 4 + PI / 2 * i) * w, z) for i in range(4)]    # noqa: E731
    D.loft("t_lr", [K_(0.195, h + 0.355), K_(0.200, h + 0.375), K_(0.085, h + 0.50), K_(0.080, h + 0.56), K_(0.010, h + 0.60)], m["bars"], r)
    fl = lathe("t_fl", [(0.0005, 0.0), (0.024, 0.030), (0.030, 0.065), (0.016, 0.110), (0.0005, 0.150)], m["gas"], r, (0, 0, h + 0.09), 16)
    fl.visible_shadow = fl.visible_diffuse = False
    return Vector(at) + Vector((0, 0, h + 0.17))


class Glow:
    """The round smear of light every lamp has in fog, and the lamp itself. add places; set(cam, k, e)."""

    def __init__(self, places, col=(1.0, 0.60, 0.24)):
        self.p = [Vector(p) for p in places]
        self.h = [(HU.halo(f"gl{k}", col), HU.halo(f"gm{k}", col)) for k in range(len(places))]
        self.li = [BZ.lamp(f"gasl{k}", "POINT", (1.0, 0.66, 0.32), 0.0, 0.05) for k in range(len(places))]

    def set(self, cam, k=0.0, e=0.0, t=0.0, near=60.0):
        for i, (p, hh, li) in enumerate(zip(self.p, self.h, self.li)):
            on = k > 0 and (p - Vector(cam)).length < near
            fk = 1 + 0.05 * S(7.3 * t + 2.1 * i) + 0.03 * S(13.1 * t + i)
            li.location, li.data.energy = p, e * fk if on else 0.0
            if on:
                hh[0](tuple(p), cam, 0.55, 0.62 * k * fk), hh[1](tuple(p + (p - Vector(cam)).normalized() * 0.3), cam, 2.6, 0.20 * k * fk)
            else:
                hh[0]((0, 0, -300), cam, 1, 0), hh[1]((0, 0, -300), cam, 1, 0)


def walls(par, m, items, mt="brick"):
    """Garden walls with a stone top: (x0, x1, y0, y1[, height])."""
    B_, T_ = [], []
    for q in items:
        x0, x1, y0, y1 = q[:4]
        h = q[4] if len(q) > 4 else WH
        B_.append((tr(((x0 + x1) / 2, (y0 + y1) / 2, h / 2)), (x1 - x0, y1 - y0, h)))
        lx = x1 - x0 > y1 - y0
        n = max(1, int(max(x1 - x0, y1 - y0) / 0.72))
        for i in range(n):
            e = (i + 0.5) / n
            L = (x1 - x0 if lx else y1 - y0) / n - 0.008
            T_.append((tr((x0 + (x1 - x0) * e if lx else (x0 + x1) / 2, (y0 + y1) / 2 if lx else y0 + (y1 - y0) * e, h + 0.035)) @ rot(0.010 * S(i * 2.3), 4, "X"), (L if lx else x1 - x0 + 0.09, y1 - y0 + 0.09 if lx else L, 0.075)))
    a = BZ.boxes("w_w", B_, m[mt], par)
    b = BI.slabs("w_t", T_, m["cope"], par, 0.004, 3)
    return a, b


class Gate:
    """Her garden: a path to a gate in a brick wall, the lane behind it. The wall is the plane y = 0..0.26, the house stands at y = -8.4 and looks at us. mine: the same kind of place, a poorer one: a low wooden gate, no lamp."""

    def __init__(self, m, rng):
        r = self.root = H.empty("gate")
        r.matrix_world = tr((GX, 0, 0))
        her, mine = self.her, self.mine = H.empty("gt_her", r), H.empty("gt_mine", r)
        V.grid("gt_soil", 60, 60, lambda u, v: (-7 + 14 * u, -9 + 9.1 * v, 0.030 * V.nz(u * 14, v * 9, 1.4, 3) - 0.030), m["earth"]).parent = r
        V.grid("gt_cob", 8, 8, lambda u, v: (-12 + 24 * u, 0.0 + 6.0 * v, -0.004 + 0 * u), m["cob"]).parent = r
        S_ = []
        for i in range(13):
            S_.append((tr((0.05 * S(i * 2.1), -0.42 - 0.62 * i, 0.012)) @ rot(0.05 * S(i * 1.7), 4, "Z"), (0.92 + 0.10 * S(i * 3.1), 0.575, 0.05)))
        BI.slabs("gt_path", S_, m["slab"], r, 0.006, 5)
        walls(r, m, [(-7, -0.80, 0, 0.26), (0.80, 7, 0, 0.26)]), walls(r, m, [(-12, 12, 5.8, 6.06, 2.6)], "brick2")
        for s in (-1, 1):                                       # piers with a ball on top
            bx("gt_pier", (s * 0.76, 0.13, 1.28), (0.42, 0.42, 2.56), m["brick2"], r, 0.004), bx("gt_cap", (s * 0.76, 0.13, 2.60), (0.52, 0.52, 0.09), m["cope"], r, 0.012)
            lathe("gt_ball", [(0.001, 0.0), (0.10, 0.02), (0.06, 0.06), (0.105, 0.12), (0.125, 0.19), (0.105, 0.26), (0.05, 0.305), (0.001, 0.315)], m["cope"], her, (s * 0.76, 0.13, 2.64), 24)
        # her gate: iron
        g = self.leaf = H.empty("gt_leaf", her, (-0.545, 0.13, 0))
        L, W_ = [], 1.085
        for i in range(10):
            x = 0.02 + (W_ - 0.04) * i / 9
            h = 1.92 + 0.20 * S(PI * i / 9)
            L.append([(x, 0, 0.10), (x, 0, h)])
        E.tubes("gt_bar", L, 0.0105, m["bars"], g, 8)
        for z in (0.16, 0.98, 1.84):
            bx("gt_rail", (W_ / 2, 0, z), (W_, 0.026, 0.040), m["bars"], g, 0.003)
        for p in L:
            lathe("gt_tip", [(0.0105, 0), (0.020, 0.03), (0.0005, 0.11)], m["bars"], g, p[1], 10)
        for x in (0.0, W_):
            D.tube("gt_stile", [Vector((x, 0, 0.06)), Vector((x, 0, 1.90))], 0.017, m["bars"], g)
        # my gate: five boards and a latch
        b = self.board = H.empty("gt_board", mine, (-0.545, 0.13, 0))
        for i in range(8):
            bx("gt_pk", (0.07 + 0.136 * i, 0, 0.60 + 0.02 * S(i * 2.3)), (0.122, 0.024, 1.06), m["plank"], b, 0.004)
        for z in (0.32, 0.92):
            bx("gt_pr", (W_ / 2, -0.026, z), (W_, 0.030, 0.090), m["plank"], b, 0.004)
        # her bell: on a bracket by the pier
        self.arm = H.empty("gt_bell", her, (0.46, -0.11, 2.36))
        D.tube("gt_br", [Vector((0.76, -0.09, 2.44)), Vector((0.60, -0.11, 2.50)), Vector((0.46, -0.11, 2.42))], 0.011, m["bars"], her)
        lathe("gt_bl", [(0.012, 0.0), (0.030, -0.010), (0.040, -0.030), (0.048, -0.075), (0.070, -0.105), (0.066, -0.108), (0.040, -0.075), (0.001, -0.030)], m["brass_"], self.arm, n=28)
        lathe("gt_cl", [(0.0005, -0.095), (0.012, -0.108), (0.0005, -0.122)], m["bars"], self.arm, n=12)
        # what grows there in February: nothing much
        rg = random.Random(5)
        for x, y, q in ((-1.9, -0.7, 1.0), (-3.1, -0.9, 1.2), (5.0, -0.75, 1.1), (6.2, -0.9, 1.2), (-1.7, -3.2, 0.8), (1.8, -4.4, 0.8)):
            o = bpy.data.objects.new("gt_bush", MA.bush(rg, m, 1500, (0.62 * q, 0.50 * q, 0.52 * q)))
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.matrix_local = her, tr((x, y, 0.40 * q))
        self.tree(m, her, (-2.5, -2.3, 0)), self.tree(m, r, (3.4, 7.2, 0), 1.25, 8)
        for x, y, h, w in ((1.35, -0.55, 0.62, 0.27), (1.95, -0.62, 0.50, 0.24)):      # my rain barrels
            lathe("gt_brl", [(0.001, 0.0), (w * 0.84, 0.0), (w, h * 0.5), (w * 0.86, h), (w * 0.78, h), (w * 0.78, h - 0.05), (0.001, h - 0.05)], m["plank"], mine, (x, y, 0), 30)
            for z in (0.16, 0.84):
                lathe("gt_hoop", [(w * (0.90 + 0.04), h * z - 0.02), (w * 0.95, h * z), (w * (0.90 + 0.04), h * z + 0.02)], m["bars"], mine, (x, y, 0), 30, False)
        # her house, for whoever looks back from the gate
        hs = self.house = H.empty("gt_house", her)
        BZ.boxes("gt_front", [(tr((-3.9, -8.7, 3.0)), (6.6, 0.4, 6.0)), (tr((3.9, -8.7, 3.0)), (6.6, 0.4, 6.0)), (tr((0, -8.7, 4.25)), (1.25, 0.4, 3.5))], m["brick2"], hs)
        bx("gt_hall", (0, -8.88, 1.2), (1.25, 0.04, 2.5), m["litw"], hs, 0), bx("gt_step", (0, -8.25, 0.07), (1.7, 0.7, 0.16), m["slab"], hs, 0.01)
        for s in (-1, 1):
            bx("gt_jamb", (s * 0.66, -8.46, 1.25), (0.12, 0.12, 2.5), m["cope"], hs, 0.01)
            for z in (1.75, 4.4):
                bx("gt_win", (s * 2.3, -8.49, z), (1.0, 0.03, 1.5), m["litw" if z < 2 else "roofs"], hs, 0)
                for dx, dz, sx, sz in ((0, 0, 0.04, 1.5), (0, 0, 1.0, 0.04), (0, 0.78, 1.14, 0.08), (0, -0.78, 1.2, 0.1), (-0.52, 0, 0.07, 1.5), (0.52, 0, 0.07, 1.5)):
                    bx("gt_wf", (s * 2.3 + dx, -8.465, z + dz), (sx, 0.05, sz), m["cope"], hs, 0)
        bx("gt_lint", (0, -8.46, 2.55), (1.5, 0.14, 0.14), m["cope"], hs, 0.01)
        houses(r, m, tr((-13, 11, 0)), [(0, 4.6, 6.2), (4.6, 5.0, 7.4), (9.6, 4.4, 6.6), (14.0, 5.2, 7.8), (19.2, 4.6, 6.4)], 3)
        self.lamp = Vector((GX, 0, 0)) + lamppost(her, m, (1.35, 4.9, 0), 3.05)
        self.obs = {k: [o for o in fam(e) if o.type != "EMPTY"] for k, e in (("her", her), ("mine", mine))}

    def tree(self, m, par, at, k=1.0, seed=3):
        """Bare branches."""
        r, L = random.Random(seed), []

        def grow(p, d, ln, rad, n):
            pts = [p]
            for _ in range(5):
                d = (d + Vector((r.gauss(0, 0.16), r.gauss(0, 0.16), r.gauss(0.05, 0.10)))).normalized()
                pts.append(pts[-1] + d * ln / 5)
            L.append((pts, rad))
            if n:
                for _ in range(3 if n > 1 else 4):
                    q = pts[r.randint(2, 5)]
                    grow(q, (d + Vector((r.gauss(0, 0.75), r.gauss(0, 0.75), r.uniform(-0.1, 0.5)))).normalized(), ln * r.uniform(0.55, 0.80), rad * 0.55, n - 1)
        grow(Vector((0, 0, -0.1)), Vector((0.05, 0, 1)), 1.9 * k, 0.085 * k, 4)
        e = H.empty("gt_tree", par, at)
        for lo, hi in ((0.05, 9), (0.02, 0.05), (0.010, 0.02), (0.0, 0.010)):
            q = [p for p, w in L if lo <= w < hi]
            if q:
                E.tubes("gt_tr", [[tuple(v) for v in p] for p in q], max(0.0035, (lo + min(hi, 0.10)) / 2), m["twig"], e, 6)

    def set(self, mine=False, open_=0.0, ring=None):
        show(self.obs["her"], not mine), show(self.obs["mine"], mine)
        self.leaf.rotation_euler.z = -open_                      # it opens into the garden
        self.arm.rotation_euler.y = 0.0 if ring is None else 0.75 * S(13.0 * ring) * math.exp(-0.9 * max(0.0, ring - 1.0)) * min(1, ring * 6)


class Lane:
    """A lane between garden walls, along +Y; more walls to the left (-X), and London behind them."""

    def __init__(self, m, rng):
        r = self.root = H.empty("lane")
        r.matrix_world = tr((LX, 0, 0))
        V.grid("ln_cob", 6, 30, lambda u, v: (-1.75 + 3.5 * u, -6 + 52 * v, 0.030 * (2 * u - 1) ** 2), m["cob"]).parent = r
        V.grid("ln_soil", 40, 60, lambda u, v: (-19 + 32 * u, -6 + 52 * v, 0.05 * V.nz(u * 32, v * 40, 1.1, 5) - 0.055), m["earth"]).parent = r
        walls(r, m, [(1.75, 2.01, -6, 46), (-2.01, -1.75, -6, 46)]), walls(r, m, [(-7.0, -6.75, -6, 46), (-12.0, -11.75, -6, 46)], "brick2")
        P_ = [lamppost(r, m, (-1.33, y, 0), 2.55, (1, 0, 0)) for y in (4.0, 13.0, 22.0, 31.0)]
        self.lamps = [Vector((LX, 0, 0)) + p for p in P_]
        houses(r, m, tr((-23, -8, 0)) @ rot(PI / 2, 4, "Z"), [(0, 5.0, 6.4), (5.0, 4.6, 7.8), (9.6, 5.2, 6.2), (14.8, 4.8, 8.2), (19.6, 5.0, 6.8), (24.6, 5.2, 7.4), (30, 5, 6.4)], 4)
        houses(r, m, tr((9.5, 46, 0)) @ rot(-PI / 2, 4, "Z"), [(0, 5.0, 6.4), (5.0, 4.6, 7.2), (9.6, 5.2, 6.2), (14.8, 4.8, 7.4), (19.6, 5.0, 6.8), (24.6, 5.2, 7.4), (29.8, 5.0, 6.4), (34.8, 5.0, 7.0), (40, 5, 6.2)], 5)
        houses(r, m, tr((-9, 50, 0)), [(0, 4.6, 7.2), (4.6, 5.0, 8.4), (9.6, 4.4, 7.6), (14.0, 5.2, 8.8)], 7)
        self.dome = dome(r, m, (-62, 26, 0), 1.0)
        self.dome2 = dome(r, m, (-10, 100, 0), 1.0)
        for x, y, k, s in ((-4.6, 4.0, 1.1, 5), (-9.6, 12.0, 1.3, 9), (4.2, 9.0, 1.2, 12), (-4.4, 17.0, 1.2, 14)):
            Gate.tree(self, m, r, (x, y, 0), k, s)


class Court:
    """A dark room with a high desk. I stand at the rail (y = -1.75) and look at +Y. The witness is on the left, the policeman on the right."""
    SEAT = Vector((CX, 2.86, 2.27))                             # the judge's head
    BOX = Vector((CX - 1.38, 0.95, 0.26))                       # where she stands

    def __init__(self, m, rng):
        r = self.root = H.empty("court")
        r.matrix_world = tr((CX, 0, 0))
        Q.plane("ct_f", -4, 4, -5, 4, 0, m["oakx"], par=r), Q.plane("ct_c", -4, 4, -5, 4, 4.6, m["plast"], par=r, up=-1)
        bx("ct_b", (0, 4.05, 2.3), (8.2, 0.1, 4.7), m["plast"], r, 0)
        for s in (-1, 1):
            bx("ct_s", (s * 4.05, -0.5, 2.3), (0.1, 9.2, 4.7), m["plast"], r, 0), bx("ct_sd", (s * 3.97, -0.5, 0.95), (0.06, 9.0, 1.9), m["dado"], r, 0), bx("ct_sr", (s * 3.94, -0.5, 1.92), (0.12, 9.0, 0.09), m["dadox"], r, 0.01)
        bx("ct_bd", (0, 3.97, 1.4), (8.0, 0.06, 2.8), m["dado"], r, 0), bx("ct_br", (0, 3.93, 2.83), (8.0, 0.12, 0.10), m["dadox"], r, 0.012)

        def panels(x0, x1, z0, z1, y, n):
            for i in range(n):
                w = (x1 - x0) / n
                c = x0 + w * (i + 0.5)
                bx("ct_p", (c, y, (z0 + z1) / 2), (w - 0.10, 0.030, z1 - z0), m["dado"], r, 0.012), bx("ct_p", (c, y - 0.014, (z0 + z1) / 2), (w - 0.24, 0.030, z1 - z0 - 0.14), m["dado"], r, 0.016)
        panels(-3.9, 3.9, 0.3, 2.6, 3.94, 8)
        # the desk
        bx("ct_d", (0, 2.72, 0.80), (3.3, 1.10, 1.60), m["dado"], r, 0.004), bx("ct_dt", (0, 2.60, 1.640), (3.5, 0.95, 0.055), m["dadox"], r, 0.014), bx("ct_dl", (0, 2.13, 1.700), (3.5, 0.045, 0.10), m["dadox"], r, 0.010)
        panels(-1.62, 1.62, 0.26, 1.46, 2.16, 4)
        bx("ct_dk", (0, 2.14, 0.10), (3.4, 0.06, 0.20), m["dadox"], r, 0.01)
        # behind him: two pillars, a pediment
        for s in (-1, 1):
            lathe("ct_pl", [(0.115, 0), (0.115, 0.12), (0.090, 0.16), (0.082, 1.90), (0.105, 1.95), (0.120, 2.03), (0.120, 2.08)], m["dado"], r, (s * 0.88, 3.72, 1.65), 28)
        bx("ct_pa", (0, 3.86, 2.70), (1.55, 0.06, 2.10), m["scarlet"], r, 0.004), bx("ct_pe", (0, 3.72, 3.80), (2.15, 0.36, 0.14), m["dadox"], r, 0.012)
        D.loft("ct_pt", [[(s_ * w, y, 3.87 + h) for s_, w, h in ((-1, 1.05, 0), (1, 1.05, 0), (0.0001, 1.0, 0.46))] for y in (3.55, 3.90)], m["dado"], r, shade=False) if False else BZ.boxes("ct_pt", [(tr((0, 3.72, 3.95)), (1.9, 0.30, 0.10)), (tr((0, 3.72, 4.05)), (1.3, 0.28, 0.10)), (tr((0, 3.72, 4.15)), (0.7, 0.26, 0.10))], m["dadox"], r)
        # her box
        x, y = -1.38, 0.95
        bx("ct_w", (x, y, 0.13), (1.10, 1.00, 0.26), m["dado"], r, 0.006)
        for a, b_, sx, sy in ((0, -0.50, 1.10, 0.05), (0.55, 0, 0.05, 1.0), (-0.55, 0, 0.05, 1.0)):
            bx("ct_wp", (x + a, y + b_, 0.75), (sx, sy, 0.98), m["dado"], r, 0.004), bx("ct_wr", (x + a, y + b_, 1.265), (sx + 0.08, sy + 0.08, 0.055), m["dadox"], r, 0.014)
        for i in range(3):
            bx("ct_wq", (x - 0.36 + 0.36 * i, y - 0.535, 0.75), (0.28, 0.03, 0.78), m["dado"], r, 0.012)
        # the table where the things lie that were found
        bx("ct_t", (0.18, 0.75, 0.735), (1.30, 0.72, 0.045), m["oakx"], r, 0.010)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("ct_tl", (0.18 + sx * 0.58, 0.75 + sy * 0.29, 0.355), (0.07, 0.07, 0.71), m["oakz"], r, 0.006)
        # my rail
        bx("ct_rail", (0, -1.72, 1.075), (3.4, 0.15, 0.06), m["dadox"], r, 0.016), bx("ct_rp", (0, -1.72, 0.52), (3.3, 0.05, 1.04), m["dado"], r, 0.004)
        # a tall window high in the left wall; a brown morning behind it
        bx("ct_win", (-3.985, 0.9, 3.05), (0.03, 1.5, 2.1), m["dayw"], r, 0)
        for k in range(4):
            bx("ct_wb", (-3.95, 0.9 - 0.75 + 0.5 * k, 3.05), (0.06, 0.05, 2.1), m["dadox"], r, 0)
        for k in range(5):
            bx("ct_wb", (-3.95, 0.9, 2.0 + 0.525 * k), (0.06, 1.55, 0.05), m["dadox"], r, 0)
        # ink, a quill, a pile of papers
        lathe("ct_ink", [(0.001, 0), (0.030, 0), (0.030, 0.030), (0.014, 0.040), (0.016, 0.046), (0.001, 0.044)], m["penink"], r, (0.42, 2.42, 1.668), 20)
        D.tube("ct_q", [Vector((0.42, 2.42, 1.70)), Vector((0.47, 2.46, 1.82)), Vector((0.55, 2.52, 1.93))], 0.004, m["cap_"], r)
        for k in range(5):
            bx("ct_pp", (-0.55 + 0.01 * S(k * 3), 2.45, 1.672 + 0.006 * k), (0.21, 0.29, 0.005), m["page"], r, 0, (0, 0, 0.2 + 0.09 * S(k * 2.2)))
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]


class Pub:
    """Low beams, a bar, barrels, a table with a newspaper on it. I sit at the table (y < 0) and look at +Y."""
    TOP = 0.77

    def __init__(self, m, rng):
        r = self.root = H.empty("pub")
        Q.plane("pb_f", -3.4, 3.4, -2.5, 5.0, 0, m["oakx"], par=r), Q.plane("pb_c", -3.4, 3.4, -2.5, 5.0, 2.62, m["plast"], par=r, up=-1)
        bx("pb_b", (0, 5.05, 1.3), (6.9, 0.1, 2.7), m["plast"], r, 0), bx("pb_bd", (0, 4.98, 0.55), (6.8, 0.05, 1.1), m["dado"], r, 0), bx("pb_br", (0, 4.95, 1.12), (6.8, 0.09, 0.07), m["dadox"], r, 0.01)
        for s in (-1, 1):
            bx("pb_s", (s * 3.45, 1.2, 1.3), (0.1, 7.6, 2.7), m["plast"], r, 0), bx("pb_sd", (s * 3.38, 1.2, 0.55), (0.05, 7.5, 1.1), m["dado"], r, 0)
        for y in (0.4, 1.9, 3.4, 4.8):
            bx("pb_bm", (0, y, 2.52), (6.8, 0.20, 0.22), m["dadox"], r, 0.016)
        # my table
        z = self.TOP
        bx("pb_t", (0, 0.42, z - 0.03), (1.42, 0.92, 0.06), m["oakx"], r, 0.012)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("pb_tl", (sx * 0.60, 0.42 + sy * 0.36, (z - 0.06) / 2), (0.08, 0.08, z - 0.06), m["oakz"], r, 0.006)
        # the bar on the right, the landlord behind it
        bx("pb_bar", (1.75, 3.05, 0.55), (2.6, 0.55, 1.10), m["dado"], r, 0.006), bx("pb_bt", (1.70, 3.02, 1.13), (2.8, 0.70, 0.06), m["dadox"], r, 0.014)
        for i in range(4):
            bx("pb_bp", (0.80 + 0.62 * i, 2.765, 0.56), (0.50, 0.03, 0.80), m["dado"], r, 0.012)
        for i in range(3):                                      # barrels on a rack
            for w0, h0, zz in ((0.27, 0.72, 1.58),):
                e = H.empty("pb_brl", r, (0.75 + 0.72 * i, 4.86, zz))
                e.rotation_euler.x = PI / 2
                lathe("pb_bl", [(0.001, 0.02), (w0 * 0.80, 0.02), (w0 * 0.80, 0.0), (w0 * 0.86, 0.0), (w0, h0 / 2), (w0 * 0.86, h0), (w0 * 0.80, h0), (w0 * 0.80, h0 - 0.03), (0.001, h0 - 0.03)], m["plank"], e, n=36)
                for q in (0.12, 0.30, 0.70, 0.88):
                    ww = w0 * (0.86 + 0.14 * S(PI * q)) + 0.004
                    lathe("pb_hp", [(ww - 0.002, h0 * q - 0.022), (ww + 0.002, h0 * q), (ww - 0.002, h0 * q + 0.022)], m["bars"], e, n=36, cap=False)
                D.tube("pb_tap", [Vector((0, -0.16, h0 - 0.02)), Vector((0, -0.16, h0 + 0.09)), Vector((0, -0.20, h0 + 0.10))], 0.012, m["brass_"], e)
        bx("pb_rk", (1.47, 4.55, 1.26), (2.3, 0.60, 0.07), m["dadox"], r, 0.01), bx("pb_sh", (1.47, 4.86, 2.10), (2.3, 0.22, 0.04), m["dadox"], r, 0.006)
        for i in range(8):
            self.mug(m, r, (0.50 + 0.27 * i, 4.86, 2.12), 0.9, False)
        # a window in the corner, the street lamp outside
        bx("pb_w", (-1.55, 4.965, 1.72), (1.05, 0.04, 1.0), m["litw"], r, 0)
        for k in range(4):
            bx("pb_wb", (-1.55 - 0.525 + 0.35 * k, 4.93, 1.72), (0.035, 0.06, 1.0), m["dadox"], r, 0)
            bx("pb_wb", (-1.55, 4.93, 1.22 + 0.333 * k), (1.10, 0.06, 0.035), m["dadox"], r, 0)
        # a settle against the back wall
        bx("pb_se", (-1.70, 4.45, 0.42), (1.6, 0.48, 0.06), m["oakx"], r, 0.01), bx("pb_sb", (-1.70, 4.72, 0.75), (1.6, 0.05, 0.75), m["oakz"], r, 0.01)
        # the lamp over the table
        e = self.hang = H.empty("pb_lamp", r, (0.10, 1.70, 1.96))
        D.tube("pb_ch", [Vector((0, 0, 0.16)), Vector((0, 0, 0.45))], 0.006, m["bars"], e)
        lathe("pb_ls", [(0.030, 0.170), (0.050, 0.150), (0.150, 0.075), (0.152, 0.068), (0.050, 0.140), (0.030, 0.160)], m["brass_"], e, n=36, cap=False), lathe("pb_lo", [(0.001, -0.060), (0.045, -0.055), (0.060, -0.030), (0.040, -0.005), (0.022, 0.0)], m["brass_"], e, n=28)
        o = lathe("pb_lg", [(0.0005, 0.0), (0.014, 0.020), (0.018, 0.045), (0.010, 0.075), (0.0005, 0.100)], m["gas"], e, n=16)
        o.visible_shadow = o.visible_diffuse = False
        # the paper
        n = 26
        P_, U_ = [], []
        for j in range(n):
            for_ = [((i / (n - 1) - 0.5) * 0.36, (j / (n - 1) - 0.5) * 0.48, 0.0065 + 0.004 * S(i * 0.31 + j * 0.17) + 0.010 * max(0, (i / (n - 1) - 0.82) / 0.18) ** 2) for i in range(n)]
            P_.append(for_), U_.append([(i / (n - 1), j / (n - 1)) for i in range(n)])
        self.news = BL.sheet("pb_news", P_, U_, m["news"], r)
        self.news.matrix_local = tr((0.0, 0.36, z)) @ rot(0.10, 4, "Z")
        self.mugs = [self.mug(m, None, (0, 0, 0), 1.0, True) for _ in range(5)]
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def mug(self, m, par, at, k=1.0, beer=True):
        """A pewter tankard, the handle at +X."""
        r = H.empty("pb_mug", par, at)
        r.scale = (k, k, k)
        lathe("pb_mg", [(0.001, 0.0), (0.047, 0.0), (0.050, 0.006), (0.046, 0.014), (0.043, 0.060), (0.0405, 0.118), (0.0425, 0.124), (0.0395, 0.124), (0.0380, 0.116), (0.0400, 0.020), (0.001, 0.014)], m["pewter_"], r, n=36, cap=False)
        D.tube("pb_mh", [Vector((0.041, 0, 0.100)), Vector((0.066, 0, 0.108)), Vector((0.084, 0, 0.086)), Vector((0.080, 0, 0.050)), Vector((0.060, 0, 0.028)), Vector((0.044, 0, 0.026))], 0.0055, m["pewter_"], r)
        if beer:
            lathe("pb_fo", [(0.0395, 0.108), (0.0385, 0.120), (0.030, 0.129), (0.014, 0.133), (0.001, 0.132)], m["foam"], r, n=30, cap=False)
        return r


class Ring:
    """My bell: a brass bell on a coil of steel, screwed to the kitchen wall; a wire goes out through the plaster."""

    def __init__(self, m):
        r = self.root = H.empty("ring")
        r.matrix_world = tr((IX, 0, 0))
        E.wall("rg_w", -1.6, 1.6, 2.7, [], m["plast"], r)
        bx("rg_d", (0, -0.045, 0.45), (3.2, 0.05, 0.9), m["dado"], r, 0), bx("rg_r", (0, -0.06, 0.93), (3.2, 0.09, 0.07), m["dadox"], r, 0.01), bx("rg_bk", (0.0, -0.045, 1.92), (0.20, 0.035, 0.10), m["oakx"], r, 0.008)
        self.K, self.J = 150, 10
        self.o = D.loft("rg_sp", [[(0, 0, 0)] * self.J for _ in range(self.K)], m["pewter_"], r, cap=False)
        self.b = H.empty("rg_b", r)
        lathe("rg_bl", [(0.010, 0.004), (0.028, -0.008), (0.038, -0.030), (0.045, -0.072), (0.066, -0.100), (0.062, -0.103), (0.036, -0.072), (0.001, -0.028)], m["brass_"], self.b, n=36)
        self.cl = lathe("rg_cl", [(0.0005, -0.090), (0.011, -0.103), (0.0005, -0.116)], m["bars"], self.b, n=14)
        D.tube("rg_wi", [Vector((0.0, -0.075, 1.985)), Vector((-0.40, -0.060, 1.992)), Vector((-1.6, -0.055, 2.02))], 0.0022, m["bars"], r)
        self.set()

    def set(self, s=None):
        """s: seconds since the wire was pulled."""
        a = 0.0 if s is None or s < 0 else math.exp(-0.75 * s) * min(1, s * 10)
        w = 0 if s is None else s
        sw, bo = 0.85 * a * S(17.0 * w), 0.040 * a * S(23.0 * w + 0.5)
        A0, L0 = Vector((0.0, -0.070, 1.960)), 0.0
        top = Vector((0.115 + 0.050 * a * S(13 * w), -0.115, 1.840 + bo))      # where the bell hangs
        ctrl = [A0, A0 + Vector((0.010, -0.030, 0.050)), A0 + Vector((0.080, -0.040, 0.040)), top]
        bz = lambda u: ctrl[0] * (1 - u) ** 3 + ctrl[1] * 3 * u * (1 - u) ** 2 + ctrl[2] * 3 * u * u * (1 - u) + ctrl[3] * u ** 3    # noqa: E731
        rows = []
        for i in range(self.K):                                 # a coil round that curve
            u = i / (self.K - 1)
            p, d = bz(u), (bz(min(1, u + 0.01)) - bz(max(0, u - 0.01))).normalized()
            n = d.cross(Vector((0, -1, 0.2))).normalized()
            b = d.cross(n)
            q = 2 * PI * 13 * u
            c = p + (n * C(q) + b * S(q)) * 0.0105
            o_ = (n * C(q) + b * S(q))
            rows += [tuple(c + (o_ * C(h) + d * S(h)) * 0.0021) for h in [2 * PI * j / self.J for j in range(self.J)]]
        self.o.data.vertices.foreach_set("co", np.array(rows, np.float32).ravel())
        self.o.data.update()
        self.b.matrix_local = tr(top) @ rot(sw, 4, "Y") @ rot(0.4 * sw, 4, "X")
        self.cl.matrix_local = tr((0, 0, -0.03)) @ rot(-1.1 * sw, 4, "Y") @ tr((0, 0, 0.03))


class Moon:
    """Low and yellow in the smoke."""

    def __init__(self, m):
        self.o = K.disc("mo_d", 1.0, m["moon"], None, 0.0, 0.001, 72)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.h = HU.halo("mo_h", (1.0, 0.74, 0.40))

    def set(self, cam, d=None, r=0.09, k=0.26):
        if d is None:
            self.o.matrix_world = FAR
            return self.h((0, 0, -300), cam, 1, 0)
        d = Vector(d).normalized()
        p = Vector(cam) + d * 700
        self.o.matrix_world = tr(p) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(700 * r, 4)
        self.h(tuple(Vector(cam) + d * 690), cam, 690 * r * 4.2, k)

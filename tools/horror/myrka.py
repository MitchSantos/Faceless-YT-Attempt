"""EP43, the deacon of Dark River (Iceland): a drowned young man in a black hat, a grey horse, a farm with a red door, a frozen river between
two valley sides, a small church with a bell over its gate and one open grave. Snow, moonlight, and one red coat."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gloam as Z
import hag as H
import hunan as HU
import iceland as I
import ruban as RU
import timber as TI
import village as V

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -80))
bx, lathe, show, fam, ease = CN.bx, CN.lathe, RU.show, CN.fam, CN.ease
FX, YX = I.XH, 600.0                                            # the farm door is at (FX, 0); the gate of the churchyard at (YX, 0)
RV, BANK, DROP = 62.0, 5.0, 1.75                                # where the river is on the way there, how wide its banks are, how deep it lies
GR = (YX - 0.95, 6.9, 0.44, 1.02)                               # the open grave: middle, half width, half length
HAZE = 0.0085


def mats():
    m = CN.mats()
    m.update({k: v for k, v in RU.faces().items() if k not in m or k in ("eyew", "pupil", "iris", "lash", "teeth", "brown", "white")})
    n, air = D.mat, lambda q: BI.air(q, HAZE)                    # noqa: E731
    m.update(
        cold=RU.skin("y_cold", (0.440, 0.480, 0.530), (0.370, 0.415, 0.475), (0.300, 0.270, 0.350), (0.075, 0.090, 0.140)), warm=RU.skin("y_warm", (0.660, 0.470, 0.375), (0.590, 0.405, 0.320), (0.560, 0.260, 0.215), (0.170, 0.100, 0.080)),
        milk=n("y_milk", (0.270, 0.350, 0.420), 0.12, (0.190, 0.260, 0.330), 300), blue=n("y_blue", (0.120, 0.200, 0.290), 0.12, (0.070, 0.120, 0.190), 400), wet=n("y_wet", (0.022, 0.018, 0.017), 0.24, (0.010, 0.009, 0.009), 60),
        dry=n("y_dry", (0.120, 0.075, 0.042), 0.55, (0.070, 0.042, 0.024), 60), felt=n("y_felt", (0.020, 0.020, 0.024), 0.95, (0.012, 0.012, 0.015), 260, 0.5), rime=n("y_rime", (0.82, 0.88, 0.96), 0.6),
        muff=n("y_muff", (0.088, 0.092, 0.104), 1.0, (0.052, 0.055, 0.064), 150, 1.0), coat=n("y_coat", (0.024, 0.025, 0.031), 0.92, (0.014, 0.015, 0.019), 200, 0.35),
        red=n("y_red", (0.430, 0.022, 0.024), 0.98, (0.300, 0.012, 0.015), 240, 0.45), redin=n("y_redin", (0.190, 0.012, 0.014), 0.95, (0.130, 0.008, 0.010), 120, 0.3), skin=n("y_skin", (0.600, 0.420, 0.340), 0.5, (0.510, 0.335, 0.265), 45, 0.2), nail=n("y_nail", (0.640, 0.430, 0.360), 0.3),
        hglove=n("y_hglove", (0.020, 0.018, 0.020), 0.36, (0.032, 0.036, 0.044), 34, 0.4), pend=n("y_pend", (0.500, 0.340, 0.190), 0.5, (0.390, 0.250, 0.130), 26, 0.25), carve=n("y_carve", (0.075, 0.040, 0.020), 0.9), cord=n("y_cord", (0.110, 0.070, 0.042), 0.8),
        earth=n("y_earth", (0.052, 0.040, 0.032), 1.0, (0.026, 0.020, 0.017), 9, 1.0), black0=n("y_black0", (0.0015, 0.0015, 0.002), 1.0), planks=air(n("y_planks", (0.085, 0.078, 0.078), 0.95, (0.050, 0.046, 0.048), 6, 0.6)), turf=n("y_turf", (0.070, 0.062, 0.044), 1.0, (0.034, 0.031, 0.024), 9, 1.0),
        bell=BI._metal(n("y_bell", (0.300, 0.210, 0.100), 0.38, (0.110, 0.120, 0.090), 14, 0.2), 0.95), rope=n("y_rope", (0.340, 0.270, 0.180), 0.95, (0.230, 0.180, 0.115), 90, 0.8), water=n("y_water", (0.004, 0.007, 0.012), 0.10), floe=n("y_floe", (0.52, 0.62, 0.74), 0.45, (0.38, 0.49, 0.63), 1.6, 0.25))
    m["strap"], m["pewter"] = n("y_strap", (0.060, 0.036, 0.022), 0.6, (0.032, 0.020, 0.013), 60, 0.4), BI._metal(n("y_pewter", (0.22, 0.23, 0.25), 0.45, (0.12, 0.125, 0.14), 40, 0.2), 0.8)
    m["seam"] = n("y_seam", (0.360, 0.320, 0.270), 0.8)
    bone, k = V.emit("y_bone", (0.84, 0.86, 0.84), 0.0)
    b = bone.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value = (0.60, 0.59, 0.55, 1), 0.38
    m["bone_"], m["bonek"] = bone, b["Emission Strength"]
    return m


# ---------------------------------------------------------------- the deacon
class _Few:
    """A random source for the rime on the brows: most hairs have none (they get drawn at the root of the nose, where nobody sees them)."""

    def __init__(self, seed):
        self.r = np.random.default_rng(seed)

    def random(self):
        return self.r.random()

    def normal(self):
        return self.r.normal() * 1.6


class Face(RU.Head):
    """A man of thirty under a hat. dead: wet hair frozen into strings, rime on brows and lashes, and at the back of his head no hair at all."""
    SPOT, SR = np.array((0.0, C(0.20), S(0.20))), 0.43          # which way the white spot looks, its size as an angle

    def __init__(self, name, m, par, dead=True):
        self.dead, self.m_ = dead, m
        super().__init__(name, "deacon", m, m["cold" if dead else "warm"], par, m["milk" if dead else "blue"], m["wet" if dead else "dry"], 5, False, True)

    def _hair(self, r, m, grey):
        self.bun = Vector((0, 0.1, 0))
        sp = self.SPOT
        far = lambda d: math.acos(max(-1, min(1, float(np.dot(d, sp) / np.linalg.norm(d)))))    # noqa: E731
        L, W_, tips = [], [], []
        line = lambda a: np.interp(abs(a), (0, 0.62, 0.92, 1.18, 1.34, 1.62, 1.86, 2.2, 3.15), (0.95, 0.80, 0.42, 0.16, 0.16, 0.34, 0.10, -0.12, -0.16))    # noqa: E731
        clump = r.uniform(-PI, PI, 120)
        lng = r.uniform(0.045, 0.085, 120) if self.dead else r.uniform(0.030, 0.050, 120)
        for i in range(9000):
            q = r.integers(120)
            a = clump[q] + r.normal() * (0.022 if self.dead else 0.05)
            a = (a + PI) % (2 * PI) - PI
            lo = line(a)
            if abs(a) < 0.85:
                continue
            e = lo + (1.25 - lo) * r.random() ** 1.3
            d = np.array((S(a) * C(e), -C(a) * C(e), S(e)))
            if self.dead and far(d) < self.SR * (1.05 + 0.10 * S(a * 31 + 2)):
                continue
            p = Vector(self.on(d, 0.0012))
            ln, pts, ok = lng[q] * r.uniform(0.85, 1.1) * (1.0 if abs(a) > 1.45 else 0.62), [], True
            for j in range(12):
                u = j / 11
                x = p + Vector((0.004 * S(a * 40 + 5 * u) * u, 0.0, -ln * u))
                g, n_, _, _ = self.tree.find_nearest(x)
                if n_.dot(g - Vector((0, 0.022, min(g.z, 0.02)))) < 0:
                    n_ = -n_                                    # the sculpt is not sure which way is out
                k = 0.0012 + (0.0075 if self.dead else 0.0060) * S(PI * min(1, u * 0.8 + 0.12)) * (0.6 + 0.4 * (i % 7) / 7)
                if (x - g).dot(n_) < k:
                    x = g + n_ * k
                if self.dead and far(np.array(x) - RU.SKULL) < self.SR * 0.98:
                    ok = False
                pts.append(tuple(x))
            if ok:
                L.append(pts), W_.append(r.uniform(0.0005, 0.0009))
                if i % 9 == 0 and pts[-1][2] < -0.030:
                    tips.append(pts[-4:])
        self.hair = [RU.strands(self.name + "_hair", np.array(L), W_, m, self.head, 0.5)]
        rows = []
        for i in range(97):                                     # what lies under the strands
            a = -PI + 2 * PI * i / 96
            lo = line(a) + 0.05
            rows.append([tuple(self.on((S(a) * C(b), -C(a) * C(b), S(b)), 0.0022 if j else 0.0)) for j, b in enumerate(np.linspace(lo, PI / 2, 26))])
        cap = D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False)
        self.hair.append(cap)
        if not self.dead:
            return
        bm = bmesh.new()
        bm.from_mesh(cap.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if far(np.array(f.calc_center_median()) - RU.SKULL) < self.SR * 0.90], context="FACES")
        bm.to_mesh(cap.data), bm.free()
        # the white spot
        u = np.cross(sp, (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(sp, u)
        at = lambda q, w, lift: self.on(sp * C(w) + (u * C(q) + v * S(q)) * S(w), lift)    # noqa: E731
        rows = [[tuple(at(q, self.SR * k * (1 + 0.10 * S(3 * q + 1) + 0.05 * S(7 * q)), h)) for q in np.linspace(0, 2 * PI, 73)[:-1]] for k, h in ((1.12, -0.0010), (1.04, 0.0010), (0.95, 0.0022), (0.75, 0.0030), (0.5, 0.0034), (0.25, 0.0036), (0.01, 0.0036))]
        self.bone = D.loft(self.name + "_bone", rows, self.m_["bone_"], self.head, cap=False)
        zz = []
        for i in range(60):                                     # the seam in it
            w = (i / 59 - 0.5) * 1.7 * self.SR
            zz.append(tuple(at(0.35 if w > 0 else 0.35 + PI, abs(w), 0.0038) + np.array((0.0011 * S(i * 1.3), 0, 0.0011 * C(i * 0.9)))))
        E.tubes(self.name + "_seam", [zz], 0.00030, self.m_["seam"], self.head, 5)
        E.tubes(self.name + "_ice", [[tuple(Vector(p) * 1.004) for p in q] for q in tips], 0.0011, self.m_["rime"], self.head, 6)
        # rime: small crystals on everything that sticks out
        R, Q = np.random.default_rng(9), self.v0
        nz = (np.abs(Q[:, 0]) < 0.068) * (Q[:, 1] < -0.030) * (Q[:, 2] > -0.108) * (Q[:, 2] < 0.040)
        w = nz * (0.10 + 1.6 * np.exp(-((Q[:, 2] - 0.024) / 0.007) ** 2) + 0.8 * np.exp(-((Q[:, 2] + 0.095) / 0.012) ** 2) + 0.7 * np.exp(-((np.abs(Q[:, 0]) - 0.052) / 0.010) ** 2) * (np.abs(Q[:, 2] + 0.030) < 0.03))
        k = R.choice(len(Q), 900, p=w / w.sum())
        vs, fs = [], []
        for i in k:
            c, s = Q[i] + (0, -0.0003, 0), R.uniform(0.0003, 0.0009)
            o = R.normal(size=(4, 3))
            o /= np.linalg.norm(o, axis=1)[:, None]
            n0 = len(vs)
            vs += [tuple(c + q * s) for q in o]
            fs += [(n0, n0 + 1, n0 + 2), (n0, n0 + 2, n0 + 3), (n0, n0 + 3, n0 + 1), (n0 + 1, n0 + 3, n0 + 2)]
        E.solid(self.name + "_rime", vs, fs, self.m_["rime"], self.head, False)

    def _brows(self, r, m, grey):
        super()._brows(r, m, grey)
        if self.dead:
            super()._brows(_Few(77), self.m_["rime"], True)

    def teeth(self, m):
        self.man = False
        o = super().teeth(m)
        self.man = True
        return o


class Hat:
    """A black felt hat with a wide brim, snow on it. set(slip): how far it has slid forward over his eyes (0..1)."""

    def __init__(self, name, m, par, snow=True):
        r = self.root = H.empty(name, par)
        ring = lambda a, b, z, f=0.0: [(C(t) * a, S(t) * b, z + f * C(2 * t) - 0.010 * f * 100 * 0) for t in [2 * PI * i / 72 for i in range(72)]]    # noqa: E731
        D.loft(name + "_o", [ring(0.0850, 0.1040, 0.0), ring(0.0870, 0.1060, 0.004), ring(0.0855, 0.1040, 0.036), ring(0.0810, 0.0990, 0.062), ring(0.0700, 0.0860, 0.080), ring(0.0480, 0.0600, 0.090), ring(0.0010, 0.0010, 0.093)], m["felt"], r)
        D.loft(name + "_b", [ring(0.0840, 0.1030, 0.006), ring(0.1050, 0.1240, 0.004, 0.003), ring(0.1400, 0.1590, 0.004, 0.009), ring(0.1720, 0.1880, 0.008, 0.016), ring(0.1745, 0.1905, 0.004, 0.016), ring(0.1700, 0.1860, 0.001, 0.016), ring(0.1400, 0.1590, -0.003, 0.009), ring(0.0840, 0.1030, 0.0)], m["felt"], r)
        D.loft(name + "_r", [ring(0.0885, 0.1075, 0.006), ring(0.0890, 0.1080, 0.012), ring(0.0885, 0.1070, 0.030), ring(0.0868, 0.1052, 0.032)], m["black"], r, cap=False)
        if snow:
            def f(u, v):
                t, k = 2 * PI * u, v
                a, b = 0.0900 + 0.0770 * k, 0.1090 + 0.0740 * k
                h = np.clip(-0.0010 + 0.0095 * (0.25 + 0.95 * V.nz(np.cos(t) * 2 + 3, np.sin(t) * 2 + k, 1.4, 3)), 0, None) * np.clip(np.minimum(k, 1 - k) * 7, 0, 1) ** 0.6
                return np.cos(t) * a, np.sin(t) * b, 0.0035 + (0.006 + 0.012 * k ** 1.5) * np.cos(2 * t) * k * 0.75 + 0.0035 * k + h - 0.0012
            V.grid(name + "_sn", 90, 14, f, m["rime"]).parent = r
            CN.heap(name + "_top", m["rime"], r, (0, 0.006, 0.082), (0.052, 0.066, 0.018), 4.0)
        self.set()

    def set(self, slip=0.0, off=None):
        """off: a matrix, when it is no longer on his head."""
        if off is not None:
            self.root.matrix_world = off
            return
        P = Vector((0, -0.088, 0.052))                          # it turns about his forehead
        self.root.matrix_local = tr(P + Vector((0, -0.022, -0.010)) * slip) @ rot(0.12 + 0.62 * slip, 4, "X") @ tr(Vector((0, 0.106, 0.0)))


class Deacon:
    """The whole man, on foot or in the saddle. pose()/ride() place the body, face() the head, hat() what is on it."""
    K = 1.12

    def __init__(self, m):
        self.m = m
        g = self.g = BL.Gent(dict(m, shirtw=m["coat"], brass=m["pewter"]), "y_man", self.K, "coat", "coat", "coat", 0.0, 4)
        gone = [o for o in fam(g.head) if o != g.head]
        for o in gone:
            bpy.data.objects.remove(o)
        for h in g.hands:                                       # tight black gloves with frost on them
            for o in fam(h.root):
                if o.type == "MESH" and "sleeve" not in o.name:
                    for i in range(len(o.data.materials)):
                        o.data.materials[i] = m["hglove"]
        for o in g.parts():                                     # no bare wrists
            if o.name.startswith("h_arm"):
                o.data.materials[0] = m["coat"]
        self.skirt = [o for o in fam(g.root) if o.name.startswith("l_skirt")]
        k, r = self.K, g.root
        rows = []                                               # the coat of a man in the saddle: it lies over his thighs and the horse
        for j in range(16):
            u = j / 15
            rows.append([(C(t) * (0.196 + 0.150 * u ** 0.8) * (1 + 0.030 * u * S(13 * t)) / k, S(t) * (0.156 + 0.200 * u) / k, (1.560 - u * (0.045 + 0.36 * C(t) ** 2) + 0.012 * u * S(9 * t) - 1.44) / k + TI.HZ) for t in [2 * PI * i / 120 for i in range(120)]])
        self.tail = D.loft("y_tail", rows, m["coat"], r, cap=False)
        self.tail.modifiers.new("t", "SOLIDIFY").thickness = 0.008
        zc = g.zs + 0.185
        self.at = Vector((0, -0.014, zc))
        self.faces = [Face("y_f", m, None, True), Face("y_g", m, None, False)]
        self.hats = [Hat("y_hat", m, self.faces[0].head, True), Hat("y_hal", m, self.faces[1].head, False)]
        for f in self.faces:                                    # the coat begins where the neck ends
            bm = bmesh.new()
            bm.from_mesh(f.me)
            bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.calc_center_median().z < -0.178], context="FACES_ONLY")
            bm.to_mesh(f.me), bm.free()
        nk = self.at.z - 0.165                                  # a woollen scarf, wound twice
        for n, (z0, r0, th, ph) in enumerate(((0.000, 0.088, 0.027, 0.3), (0.036, 0.079, 0.024, 2.1), (-0.030, 0.100, 0.026, 4.0))):
            rows = []
            for i in range(97):
                a = 2 * PI * i / 96
                q = th * (1 + 0.10 * S(3 * a + ph) + 0.06 * S(7 * a + ph * 2))
                c = Vector((C(a) * r0, S(a) * (r0 + 0.006) + 0.004, nk + z0 + 0.012 * S(a + ph) + 0.004 * S(5 * a)))
                rows.append([tuple(c + Vector((C(a), S(a), 0)) * (C(b) * q * 0.72 * (1 + 0.05 * S(b * 9 + a * 14))) + Vector((0, 0, S(b) * q))) for b in [2 * PI * x / 28 for x in range(28)]])
            D.loft("y_muff", rows, m["muff"], r, cap=False)
        rows = [[(-0.060 + q * 0.040 + 0.006 * S(v * 5), 0.118 + 0.020 * S(v * 2.4) + 0.004 * S(q * 6 + v * 7), nk - 0.010 - 0.42 * v) for q in np.linspace(-1, 1, 15)] for v in np.linspace(0, 1, 40)]
        o = D.loft("y_muff", rows, m["muff"], r, cap=False, closed=False)   # one end hangs down his back
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        self.reins = [Z.Sleeve(f"y_rein{k}", m["strap"], ((0, 0.0060), (1, 0.0060)), 30, 8, 0.0) for k in range(2)]
        for f in self.faces:
            f.root.matrix_world = FAR
        self.on = True

    def parts(self):
        return self.g.parts() + [o for f in self.faces for o in fam(f.root)] + [q.o for q in self.reins]

    def hide(self):
        self.g.hide()
        for f in self.faces:
            f.root.matrix_world = FAR
        show([o for f in self.faces for o in fam(f.root)] + [q.o for q in self.reins], False)
        for h in self.hats:
            h.set()

    def _head(self, alive, yaw, nod, tilt, gaze, lids, jaw, smile, slip, hat):
        f = self.faces[int(alive)]
        self.f = f
        show([o for o in fam(self.faces[1 - int(alive)].root)], False), show(fam(f.root), True)
        f.root.matrix_world = self.g.T @ tr(self.at)
        f.set(yaw, nod, tilt, gaze, lids, jaw, smile)
        q = self.hats[int(alive)]
        q.set(slip)
        show(fam(q.root), hat)
        self.eye = f.root.matrix_world @ Vector((0, -0.10, 0.01))

    def stand(self, M, feet=((-0.095, 0.02, 0, 0), (0.095, -0.03, 0, 0)), walk=None, hands=(None, None), hint=(0.75, 0.55, -0.55), lean=0.0, twist=0.0, drop=0.0, alive=False, yaw=0.0, nod=0.0, tilt=0.0, gaze=(0, 0), lids=0.92, jaw=0.0, smile=0.0, slip=0.0, hat=True):
        g = self.g
        show(self.skirt, True), show([self.tail], False), show([q.o for q in self.reins], False)
        if walk is not None:
            g.walk(M, walk, nod=0.0, arms=None if hands == (None, None) else hands)
        else:
            g.pose(M, drop, lean, feet, 0, 0, 0, hands, hint, twist)
        self._head(alive, yaw, nod, tilt, gaze, lids, jaw, smile, slip, hat)

    def ride(self, H_, t, hands=("rein", "rein"), hint=(0.75, 0.45, -0.60), lean=0.0, alive=False, **kw):
        """In the saddle of the horse H_. hands: "rein", None or a world matrix."""
        g, k = self.g, self.K
        show(self.skirt, False), show([self.tail], True)
        M = H_.saddle @ tr((0, 0.0, 1.44 - TI.HZ * k))
        self.M = M
        R = M.to_3x3().normalized()
        feet = tuple((s * 0.296, -0.18, 0.074, -0.10) for s in (-1, 1))
        pose = lambda h: g.pose(M, 0.0, lean, feet, 0, 0, 0, h, hint, 0.0, (0.62, 0.62))    # noqa: E731
        pose((None, None))
        out, G = [], []
        for i, s in enumerate((-1, 1)):
            q = H_.saddle @ Vector((s * 0.075, -0.345, 1.600 + 0.012 * S(2.2 * t + s)))
            G.append(q)
            if hands[i] == "rein":
                g.hands[i].set((1.00, 1.03, 1.06, 1.10), 0.85)
                out.append(g.clasp(g.T, i, q, R @ Vector((0, -0.92, 0.30)), (-s * 0.9, 0.1, -0.3)))
            else:
                out.append(hands[i])
        pose(tuple(out))
        for i, (o, b) in enumerate(zip(self.reins, H_.bits)):
            loose = hands[i] != "rein"
            e = G[i] if not loose else H_.saddle @ Vector(((-1, 1)[i] * 0.09, -0.52, 1.545))
            o.set(b, b.lerp(e, 0.55) + Vector((0, 0, -0.09 - 0.05 * loose)), e)
        show([q.o for q in self.reins], True)
        a = dict(yaw=0.0, nod=0.0, tilt=0.0, gaze=(0, 0), lids=0.92, jaw=0.0, smile=0.0, slip=0.0, hat=True)
        a.update(kw)
        self._head(alive, **a)

    def ear(self, i, k=1.0):
        """The wrist of hand i pressed over that ear (use after a pose)."""
        s = (-1, 1)[i]
        H_ = self.f.head.matrix_world
        R = H_.to_3x3().normalized()
        F, n = R @ Vector((-s * 0.10, 0.25, 0.95)), R @ Vector((-s, 0.05, -0.05))
        q = H_ @ Vector((s * 0.112, 0.000, -0.012)) + R @ Vector((s * 0.35, -0.10, -0.45)) * (1 - k)
        self.g.hands[i].set((0.20, 0.16, 0.18, 0.26), 0.15)
        return B.grip(q - F.normalized() * 0.075, F, n)


class Horse(Z.Steed):
    """Faxi: a small grey horse, rime in his mane."""

    def __init__(self, sc, m):
        super().__init__(sc, m)
        for nm, a, b in (("horse_coat", (0.330, 0.345, 0.375), (0.150, 0.160, 0.185)), ("horse_hair", (0.560, 0.590, 0.640), (0.360, 0.385, 0.430))):
            q = D.mat("y_" + nm, a, 0.72, b, 7 if "coat" in nm else 20, 0.12)
            for i, x in enumerate(self.me.materials):
                if x and x.name.startswith(nm):
                    self.me.materials[i] = q

    def objs(self):
        return Z.fam(self.root) + Z.fam(self.tack)


# ---------------------------------------------------------------- her: hands, a red coat with an empty sleeve, a wooden tag
def myhand(name, m, s, red=True):
    return E.myhand(name, m, m["skin"], m["nail"], m["red" if red else "black"], s, size=0.90)


class Tag:
    """The little wooden tag he carved: GUDRUN. Lies in its own xy plane, reads along +x, face +z."""
    W2, H2 = 0.040, 0.017

    def __init__(self, m):
        r = self.root = H.empty("y_tag")
        ring = lambda k, z: [(math.copysign(abs(C(a)) ** 0.55, C(a)) * self.W2 * k, math.copysign(abs(S(a)) ** 0.70, S(a)) * (self.H2 * k), z) for a in [2 * PI * i / 72 for i in range(72)]]    # noqa: E731
        D.loft("y_tagb", [ring(0.01, -0.0035), ring(0.90, -0.0035), ring(0.98, -0.0022), ring(1.0, 0.0), ring(0.98, 0.0022), ring(0.93, 0.0035), ring(0.01, 0.0035)], m["pend"], r)
        for x, w in ((0.0, "GUDRUN"),):
            K.text("y_tagt", w, 0.0172, m["carve"], (x, -0.0002, 0.00355), (0, 0, 0), r, 0.00012, font=str(CN.ASSETS / "fonts/Lora-Bold.ttf"))
        E.tubes("y_tagl", [[tuple(np.array(p) * (0.90, 0.86, 1) + (0, 0, 0.0001)) for p in ring(1.0, 0.0034)] + [tuple(np.array(ring(1.0, 0.0034)[0]) * (0.90, 0.86, 1))]], 0.0004, m["carve"], r, 5)
        self.cord = Z.Sleeve("y_cord", m["cord"], ((0, 0.0007), (1, 0.0007)), 34, 6, 0.0)

    def set(self, M=None, ends=((-0.16, -0.10, -0.05), (0.16, 0.12, 0.01))):
        self.root.matrix_world = M if M is not None else FAR
        show(fam(self.root) + [self.cord.o], M is not None)
        if M is not None:
            a, b = (M @ Vector(e) for e in ends)
            self.cord.set(a, M @ Vector((-self.W2 * 0.6, self.H2 * 0.95, -0.004)), M @ Vector((-self.W2 * 0.97, 0, 0.0)))
        return M


class Coat:
    """The red coat, or an empty sleeve of it, between two places: a bunch in somebody's fists at A, the rest at B."""
    NU, NV = 44, 60

    def __init__(self, m, name="y_coat"):
        n, k = self.NU, self.NV
        i = np.arange(n * k).reshape(k, n)
        self.o = E.solid(name, np.zeros((n * k, 3)), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["red"])
        md = self.o.modifiers.new("t", "SOLIDIFY")
        md.thickness = 0.007
        self.set()

    def set(self, A=None, B_=None, wa=0.05, wb=0.30, up=(0, 0, 1), sag=0.10, t=0.0, flap=0.0):
        self.o.hide_render = self.o.hide_viewport = A is None
        if A is None:
            return
        A, B_ = np.array(A, float), np.array(B_, float)
        d = B_ - A
        ln = np.linalg.norm(d)
        d /= ln
        sd = np.cross(d, np.array(up, float))
        sd /= np.linalg.norm(sd)
        nn = np.cross(sd, d)
        u, v = np.meshgrid(np.linspace(-1, 1, self.NU), np.linspace(0, 1, self.NV))
        w = wa + (wb - wa) * np.clip(v, 0, 1) ** 0.75
        full = wb * 1.25                                        # the cloth keeps its width: where it is narrow it lies in folds
        fo = np.sqrt(np.clip(full ** 2 - w ** 2, 0, None)) * 0.16 * (0.22 + 0.78 * np.clip(v * 2.2, 0, 1))
        h = fo * (np.sin(u * 8.5 + 1.3 * np.sin(3 * v + 1)) + 0.45 * np.sin(u * 19 + 4 * v)) - sag * np.sin(PI * v) + flap * v * np.sin(9 * t - 7 * v + 2 * u) * 0.25
        x = w * u * (1 + 0.05 * np.sin(v * 13 + u * 3)) + 0.012 * np.sin(v * 9 + 2 * t)
        P = A + d * (v[..., None] * ln) + sd * x[..., None] + nn * h[..., None]
        self.o.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- the way to the church
def height(x, y):
    """The valley: a flat floor with a trail, rising sides, a river that lies DROP lower."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = 0.55 * V.nz(x, y, 0.055, 2) * np.clip((np.abs(x) - 1.2) / 7, 0, 1) + 0.13 * V.nz(x, y, 0.42, 5) * np.clip((np.abs(x) - 0.5) / 1.2, 0.12, 1)
    h = h - 0.07 * np.exp(-((np.abs(x) - 0.17) / 0.12) ** 2) + 0.030 * np.clip(np.abs(x) - 17, 0, None) ** 1.45
    k = lambda a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((y - a) / (b - a), 0, 1))    # noqa: E731
    r = k(RV - BANK, RV + 0.3) * (1 - k(RV + 21.5, RV + 27))
    w = k(RV - 0.3, RV + 0.9) * (1 - k(RV + 21.2, RV + 22.4))    # under the ice it goes further down
    return h * (1 - r) - DROP * r - 1.3 * w


class Land:
    """Everything between the farm and the church, a ring of mountains that goes with the camera, a far church with a light in it."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        sn = m["ground"] = BI.air(D.mat("y_snow", (0.62, 0.68, 0.80), 0.72, (0.50, 0.57, 0.70), 1.6, 0.55), HAZE)

        def axis(lo, hi, f0, half, gr):
            a = [0.0]
            while a[-1] < hi:
                a.append(a[-1] + f0 * (1 + gr * max(0, a[-1] - half)))
            return np.array([-q for q in a[:0:-1] if -q > lo - 5] + a)
        X, Y = axis(-90, 90, 0.07, 1.6, 0.9), np.arange(-26, 150, 0.30)
        xx, yy = np.meshgrid(X, Y)
        V.grid("y_land", len(X), len(Y), lambda u, v: (xx.ravel(), yy.ravel(), height(xx.ravel(), yy.ravel())), sn)
        rocks = [D.rock_mesh(random.Random(40 + k), BI.air(D.mat(f"y_rock{k % 2}", (0.060, 0.062, 0.074), 0.9, (0.030, 0.031, 0.040), 5, 0.8), HAZE), 0.8) for k in range(5)]
        for _ in range(130):
            x, y = rng.choice((-1, 1)) * rng.uniform(2.3, 30) ** 1.0, rng.uniform(-10, RV - 4)
            s = rng.uniform(0.12, 0.75) * (1 if abs(x) > 5 else 0.5)
            z = float(height(np.array([x]), np.array([y]))[0])
            D.put(rng.choice(rocks), x, y, z + 0.10 * s, (s, s * rng.uniform(0.7, 1.2), s * rng.uniform(0.5, 0.9)), rng.uniform(0, 6), rng.uniform(-0.2, 0.2)).name = "y_rocks"
            CN.heap("y_rocksn", m["ground"], None, (x, y, z + 0.42 * s), (0.62 * s, 0.60 * s, 0.22 * s), rng.uniform(0, 9), 14)
        for k in range(5):                                      # cairns that show the way
            y = 6 + 13 * k
            for j in range(16):
                q = j / 16
                a, r_ = rng.uniform(0, 6.3), 0.30 * (1 - q) * math.sqrt(rng.random())
                D.put(rng.choice(rocks), 2.7 + r_ * C(a), y + r_ * S(a), 0.06 + 0.72 * q, rng.uniform(0.10, 0.16) * (1 - 0.35 * q), a, 0.1).name = "y_cairn"
        self.far = H.empty("y_farch", None, (-15.0, 128.0, float(height(np.array([-15.0]), np.array([128.0]))[0])))
        lit = V.emit("y_lit", (1.0, 0.60, 0.22), 3.2)[0]
        dk = BI.air(D.mat("y_farw", (0.030, 0.030, 0.038), 0.9), HAZE)
        bx("y_fch", (0, 0, 1.5), (3.6, 6.2, 3.0), dk, self.far), bx("y_fch", (0, -2.7, 3.6), (1.2, 1.2, 4.0), dk, self.far)
        E.solid("y_fch", [(-2.1, -3.3, 2.9), (0, -3.3, 5.0), (2.1, -3.3, 2.9), (-2.1, 3.3, 2.9), (0, 3.3, 5.0), (2.1, 3.3, 2.9)], [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1), (3, 4, 5)], sn, self.far, False)
        D.loft("y_fch", [[(C(a) * r_, -2.7 + S(a) * r_, z) for a in [PI / 4 + i * PI / 2 for i in range(4)]] for r_, z in ((1.05, 5.55), (0.02, 8.4))], dk, self.far)
        for x in (-1.0, 1.0):
            bx("y_fch", (x, -3.13, 1.5), (0.55, 0.05, 1.1), lit, self.far)
        bx("y_fch", (0, -3.33, 4.6), (0.40, 0.05, 0.7), lit, self.far)
        self.obs = [o for o in bpy.data.objects if o not in n0]
        self.root = H.empty("y_landroot")                       # on horseback it is the land that moves
        for o in self.obs:
            if o.parent is None:
                o.parent = self.root
        n1 = set(bpy.data.objects)
        # the ring of mountains
        self.ring = H.empty("y_ring")
        mt = BI.air(D.mat("y_mount", (0.46, 0.53, 0.68), 0.95, (0.060, 0.068, 0.095), 0.030, 0.0), 0.0022)
        for k, (r0, hh, w0, ph) in enumerate(((260, 74, 96, 1.1), (185, 40, 66, 3.9))):
            def f(u, v, r0=r0, hh=hh, w0=w0, ph=ph, k=k):
                a = 2 * PI * u
                r_ = r0 + w0 * (v - 0.5)
                x, y = r_ * np.sin(a), r_ * np.cos(a)
                c = 1 - np.abs(2 * v - 1) ** 1.3
                gap = 1 - 0.72 * np.exp(-(((a - 0.10 + PI) % (2 * PI) - PI) / 0.30) ** 2)      # the valley goes on ahead
                q = 0.62 + 0.30 * np.sin(a * 5 + ph) * np.sin(a * 2 + ph) + 0.8 * V.nz(x, y, 0.016, k) + 0.42 * V.nz(x, y, 0.05, k + 3) * c
                return x, y, -4.0 + hh * gap * np.clip(q, 0.05, None) * c + 2.4 * V.nz(x, y, 0.16, k + 6) * c
            V.grid("y_mountg", 520, 40, f, mt).parent = self.ring
        V.grid("y_plain", 40, 40, lambda u, v: (-420 + 840 * u, -420 + 840 * v, -3.4 + 0 * u), sn).parent = self.ring
        self.robs = [o for o in bpy.data.objects if o not in n1]

    def set(self, on, cam, y=0.0, z=0.0):
        """y, z: how far we have ridden along the trail, and how high the ground is there."""
        show(self.obs, on)
        self.root.location = (0, -y, -z)
        self.ring.location = (cam[0], cam[1], -z)


class River:
    """The ice: slabs that lie together like a floor (u 0) or drift apart in black water (u 1)."""

    def __init__(self, m, root):
        nx, ny, X0, X1 = 30, 11, -36.0, 36.0
        gx, gy = np.meshgrid(np.linspace(X0, X1, nx + 1), np.linspace(RV - 0.6, RV + 23.5, ny + 1))
        r = np.random.default_rng(8)
        gx[:, 1:-1] += r.uniform(-0.8, 0.8, (ny + 1, nx - 1))
        gy[1:-1] += r.uniform(-0.72, 0.72, (ny - 1, nx + 1))
        self.q, self.c, self.r = [], [], r.uniform(-1, 1, (nx * ny, 6))
        f = []
        for j in range(ny):
            for i in range(nx):
                P = np.array([(gx[a, b], gy[a, b]) for a, b in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))])
                c = P.mean(0)
                e = []
                for a in range(4):                              # five points on every side, a little ragged
                    p, q = P[a] - c, P[(a + 1) % 4] - c
                    for k in range(5):
                        x = p + (q - p) * k / 5
                        e.append(x)
                e = np.array(e)
                self.c.append(c), self.q.append(e)
                n0 = len(self.q[0]) * 2 * (len(self.q) - 1)
                f += [tuple(n0 + a for a in range(20)), tuple(n0 + 20 + a for a in range(20))[::-1]] + [(n0 + a, n0 + 20 + a, n0 + 20 + (a + 1) % 20, n0 + (a + 1) % 20) for a in range(20)]
        self.q, self.c = np.array(self.q), np.array(self.c)
        self.o = E.solid("y_ice", np.zeros((len(self.q) * 40, 3)), f, m["floe"], None, False)
        self.w = V.grid("y_water", 90, 40, lambda u, v: (-60 + 120 * u, RV - 1.5 + 27 * v, -DROP - 0.30 + 0.03 * V.nz(-60 + 120 * u, 27 * v, 0.9)), m["water"])
        self.obs = [self.o, self.w]
        self.o.parent = self.w.parent = root

    def set(self, on, u=0.0, t=0.0, drift=0.0):
        show(self.obs, on)
        if not on:
            return
        r = self.r
        k = u * (0.55 + 0.45 * np.clip(r[:, 0] + 0.6, 0, 1))
        s = (1 - 0.34 * k * (0.6 + 0.4 * r[:, 1]))[:, None, None]
        a = 0.9 * r[:, 2] * k
        R = np.stack([np.stack([np.cos(a), -np.sin(a)], 1), np.stack([np.sin(a), np.cos(a)], 1)], 1)
        P = np.einsum("nij,nkj->nki", R, self.q) * s
        dx = drift * u * (0.8 + 0.3 * r[:, 3])
        c = self.c + np.stack([dx, 0.5 * r[:, 4] * k], 1)
        tx, ty = 0.10 * k * np.sin(1.7 * t + 9 * r[:, 5]), 0.10 * k * np.cos(1.4 * t + 7 * r[:, 1])
        z = -DROP - 0.10 * k[:, None] + P[..., 0] * tx[:, None] + P[..., 1] * ty[:, None]
        top = np.concatenate([P + c[:, None], z[..., None]], -1)
        bot = top - (0, 0, 0.26)
        self.o.data.vertices.foreach_set("co", np.concatenate([top, bot], 1).reshape(-1, 3).astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- the churchyard
class Yard:
    """Gate with a bell at (YX, 0), a path to the church, wooden crosses, a turf wall, one open grave."""

    def __init__(self, sc, m, rng):
        n0 = set(bpy.data.objects)
        gx, gy, a, b = GR
        sn = m["ground"]

        def axis(marks, lo, hi, f0, gr):
            q = sorted(marks)
            out = list(np.linspace(q[0], q[-1], max(2, int((q[-1] - q[0]) / f0))))
            x = q[-1]
            st = f0
            while x < hi:
                st *= gr
                x += st
                out.append(x)
            x, st = q[0], f0
            while x > lo:
                st *= gr
                x -= st
                out.insert(0, x)
            return np.array(sorted(set(np.round(out + [w + d for w in marks[1:-1] for d in (-0.012, 0.012)], 4))))
        X = axis([-3.4, gx - YX - a, gx - YX + a, 3.4], -80, 80, 0.055, 1.07)
        Y = axis([-1.6, gy - b, gy + b, 11.0], -60, 120, 0.055, 1.06)
        xx, yy = np.meshgrid(X, Y)
        x, y = xx.ravel(), yy.ravel()
        inn = (np.abs(x + YX - gx) < a) & (np.abs(y - gy) < b)
        z = 0.05 * V.nz(x, y, 0.9, 4) + 0.20 * V.nz(x, y, 0.16, 7) * np.clip((np.abs(x) - 1.0) / 3, 0, 1) - 0.07 * np.exp(-(x / 0.42) ** 2) - 0.05 * np.exp(-((y - gy + 0.02 * x) / 0.9) ** 2) * np.clip((x + 0.9) / 0.6, 0, 1) * (x < 0.6)
        V.grid("y_yard", len(X), len(Y), lambda u, v: (x + YX, y, np.where(inn, -2.1, z)), sn)
        for sx, sy, w, h in ((-1, 0, 0.02, 2 * b), (1, 0, 0.02, 2 * b), (0, -1, 2 * a, 0.02), (0, 1, 2 * a, 0.02)):    # cut earth
            bx("y_cut", (gx + sx * (a + 0.004), gy + sy * (b + 0.004), -1.055), (w + 0.03, h + 0.03, 2.07), m["earth"])
        bx("y_cutb", (gx, gy, -2.08), (2 * a, 2 * b, 0.02), m["black0"])

        def pile(u, v):                                         # what came out of it
            p, q = 2 * u - 1, 2 * v - 1
            h = 0.62 * np.clip(1 - np.abs(p) ** 2.2, 0, None) * np.clip(1 - np.abs(q) ** 3, 0, None) * (1 + 0.35 * V.nz(p * 2, q * 3, 1.3, 2))
            return gx - a - 0.78 + 0.66 * p, gy + 1.22 * q, h - 0.04 + 0.05 * V.nz(p * 6, q * 9, 1.0, 5) * (h > 0.05)
        V.grid("y_pile", 90, 130, pile, m["earth"])
        cl = [D.rock_mesh(random.Random(70 + k), m["earth"], 0.7) for k in range(4)]
        for _ in range(130):
            p, q = rng.gauss(0, 0.45), rng.gauss(0, 0.5)
            r_ = rng.uniform(0.02, 0.075)
            z_ = 0.60 * max(0, 1 - abs(p) ** 2.2) * max(0, 1 - abs(q) ** 3)
            xx_ = gx - a - 0.78 + 0.66 * p
            if xx_ < gx - a - 0.03:
                D.put(rng.choice(cl), xx_, gy + 1.22 * q, z_ + 0.01, r_, rng.uniform(0, 6), 0.2).name = "y_clod"
        CN.heap("y_pilesn", sn, None, (gx - a - 0.90, gy + 0.2, 0.45), (0.42, 0.80, 0.20), 3.0, 40)
        self.clods = [D.put(rng.choice(cl), gx, gy, -50, rng.uniform(0.04, 0.10), rng.uniform(0, 6), 0.3) for _ in range(70)]
        self.cs = np.random.default_rng(3).random((70, 5))
        self.fill = V.grid("y_fill", 40, 80, lambda u, v: (gx + (2 * u - 1) * (a + 0.02), gy + (2 * v - 1) * (b + 0.02), 0.10 * V.nz(u * 5, v * 9, 1.0, 3) + 0.10 * np.clip(1 - np.abs(2 * u - 1) ** 2, 0, 1) * np.clip(1 - np.abs(2 * v - 1) ** 4, 0, 1)), m["earth"])
        self.fsn = CN.heap("y_fillsn", sn, None, (gx + 0.05, gy + 0.05, 0.10), (0.44, 1.00, 0.10), 6.0, 44)
        # wooden crosses
        wd = m["planks"]

        def cross(x, y, h, t, r0):
            e = H.empty("y_crs", None, (x, y, -0.05))
            e.rotation_euler = (0, t, r0)
            bx("y_cr", (0, 0, h / 2), (0.075, 0.05, h), wd, e), bx("y_cr", (0, 0, h * 0.70), (0.50, 0.05, 0.075), wd, e)
            CN.heap("y_crsn", sn, e, (0, 0, h), (0.045, 0.034, 0.030), rng.uniform(0, 9), 12), CN.heap("y_crsn", sn, e, (0.13, 0, h * 0.70 + 0.036), (0.115, 0.030, 0.026), rng.uniform(0, 9), 12)
            CN.heap("y_crsn", sn, e, (-0.13, 0, h * 0.70 + 0.036), (0.115, 0.030, 0.024), rng.uniform(0, 9), 12)
            return e
        for x, y in ((-3.3, 4.6), (-4.6, 7.4), (-3.4, 10.2), (-5.6, 11.6), (-1.7, 13.2), (1.7, 4.2), (3.1, 6.8), (1.9, 9.3), (4.3, 10.6), (2.5, 13.0), (5.2, 5.0), (-6.4, 5.4)):
            cross(YX + x + rng.uniform(-0.2, 0.2), y, rng.uniform(0.85, 1.15), rng.uniform(-0.13, 0.13), rng.uniform(-0.15, 0.15))
        self.his = cross(gx, gy + b + 0.16, 1.05, 0.04, 0.02)
        # the turf wall
        for sd, p, q in ((0, (-9.5, -0.80), 0.0), (0, (0.80, 9.5), 0.0), (0, (-9.5, 9.5), 27.0), (1, (0.0, 27.0), -9.5), (1, (0.0, 27.0), 9.5)):
            def f(u, v, sd=sd, p=p, q=q):
                l_ = p[0] + (p[1] - p[0]) * u
                t = 2 * v - 1
                w = 0.62 * t * (1.10 - 0.25 * (1 - np.abs(t)))
                h = 0.92 * np.clip(1 - np.abs(t) ** 3.0, 0, 1) ** 0.8 * (1 + 0.12 * V.nz(l_, t, 0.8, q)) * np.clip(np.minimum(u, 1 - u) * (p[1] - p[0]) * 4, 0, 1) ** 0.5 - 0.10
                w = w + 0.05 * V.nz(l_ * 2, t * 2, 1.3, 3)
                return (YX + l_, q + w, h) if sd == 0 else (YX + q + w, l_, h)
            V.grid("y_wall", 150, 30, f, m["turf"])

            def g(u, v, f=f, sd=sd):
                x_, y_, z_ = f(u, 0.5 + (v - 0.5) * 0.56)
                return x_, y_, z_ + 0.10 * np.clip(np.minimum(v, 1 - v) * 6, 0, 1) ** 0.6 - 0.012
            V.grid("y_wallsn", 150, 20, g, sn)
        # the gate, and the bell under its roof
        for s in (-1, 1):
            bx("y_post", (YX + s * 0.86, 0, 1.12), (0.15, 0.15, 2.34), wd), bx("y_post", (YX + s * 0.62, 0, 2.10), (0.56, 0.09, 0.09), wd, None, 0.004, (0, s * -0.75, 0))
        bx("y_post", (YX, 0, 2.30), (2.10, 0.17, 0.15), wd)
        for k in (-1, 1):                                       # a little roof, snow on it
            E.solid("y_roof", [(YX - 1.22, 0, 2.98), (YX + 1.22, 0, 2.98), (YX + 1.22, k * 0.62, 2.55), (YX - 1.22, k * 0.62, 2.55), (YX - 1.22, 0, 2.94), (YX + 1.22, 0, 2.94), (YX + 1.22, k * 0.62, 2.51), (YX - 1.22, k * 0.62, 2.51)],
                    [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], wd, None, False)
            V.grid("y_roofsn", 50, 16, lambda u, v, k=k: (YX - 1.25 + 2.5 * u, k * (0.66 * v), 2.985 - 0.45 * v + 0.13 * np.clip(np.minimum(np.minimum(u, 1 - u) * 14, (1 - v) * 5), 0, 1) ** 0.5 + 0.025 * V.nz(u * 9, v * 4, 1.1, k)), sn)
        for x in (-0.9, 0.9):
            E.solid("y_gable", [(YX + x, -0.50, 2.55), (YX + x, 0.50, 2.55), (YX + x, 0, 2.92), (YX + x + 0.03, -0.50, 2.55), (YX + x + 0.03, 0.50, 2.55), (YX + x + 0.03, 0, 2.92)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], wd, None, False)
        self.bell = H.empty("y_bell", None, (YX + 0.30, 0, 2.22))
        prof = [(0.004, 0.0), (0.030, -0.004), (0.060, -0.016), (0.074, -0.045), (0.080, -0.100), (0.092, -0.160), (0.122, -0.215), (0.140, -0.235), (0.138, -0.246), (0.122, -0.240), (0.084, -0.160), (0.070, -0.050), (0.004, -0.022)]
        lathe("y_bellb", prof, m["bell"], self.bell, n=56), lathe("y_bellb", [(0.012, 0.055), (0.020, 0.045), (0.020, -0.002), (0.012, -0.010)], m["iron"], self.bell, n=20)
        bx("y_bellarm", (0, -0.13, 0.030), (0.022, 0.26, 0.022), m["iron"], self.bell)
        self.clap = H.empty("y_clap", self.bell, (0, 0, -0.03))
        D.tube("y_clapr", [Vector((0, 0, 0)), Vector((0, 0, -0.19))], 0.006, m["iron"], self.clap), BR_ball(m["iron"], self.clap)
        self.rope = Z.Sleeve("y_rope", m["rope"], ((0, 0.0115), (1, 0.0115)), 60, 10, 0.0)
        self.knot = lathe("y_knot", [(0.004, 0.030), (0.020, 0.022), (0.024, 0.0), (0.020, -0.022), (0.013, -0.040), (0.017, -0.075), (0.002, -0.080)], m["rope"], None, n=20)
        # the church itself: dark tonight
        n1 = set(bpy.data.objects)
        I.church(sn, rng)
        e = H.empty("y_church", None, (YX - I.CH[0] + 2.2, 25.5 - I.CH[1], -0.1))
        for o in [o for o in bpy.data.objects if o not in n1 and o != e]:
            if o.name.startswith("ch_grave"):
                bpy.data.objects.remove(o)
            elif o.parent is None:
                o.parent = e
        self.obs = [o for o in bpy.data.objects if o not in n0]
        self.ring(0.0)

    def ring(self, a, hand=None, t=0.0):
        """a: how far the bell has swung (radians). hand: where the rope is held."""
        self.bell.rotation_euler = (a, 0, 0)
        self.clap.rotation_euler = (-1.7 * a, 0, 0)
        top = Vector((YX + 0.30, 0, 2.22)) + Matrix.Rotation(a, 3, "X") @ Vector((0, -0.25, 0.030))
        end = Vector(hand) if hand is not None else Vector((YX + 0.30 + 0.01 * S(1.1 * t), -0.25 + 0.008 * S(1.4 * t), 1.02))
        low = end + (Vector((0, 0, -0.34)) if hand is not None else Vector((0, 0, 0)))
        self.rope.set(top, end if hand is not None else top.lerp(low, 0.5) + Vector((0.004, 0.003, 0)), low)
        self.knot.matrix_world = tr(low)

    def set(self, on, grave=0.0, clods=None):
        """grave: 0 open, 1 filled. clods: seconds since the earth began to fall in."""
        show(self.obs, on)
        gx, gy, a, b = GR
        show([self.fill], on and grave > 0.001), show([self.fsn], on and grave > 0.999)
        self.fill.location.z = -2.0 * (1 - grave)
        show(self.clods, on and clods is not None)
        if on and clods is not None:
            for o, r in zip(self.clods, self.cs):
                q = clods - 1.0 * r[0]
                z = 0.55 - 3.4 * max(0.0, q) ** 2
                e = Vector((gx - a - 0.15 + (a + 0.25 + a * (2 * r[1] - 1) * 0.8) * min(1.0, max(0, q) * 2.6), gy + (2 * r[2] - 1) * b * 0.92, z))
                o.matrix_world = tr(e) @ rot(6 * r[3] + 7 * q, 4, "X") @ rot(5 * r[4], 4, "Z") @ Matrix.Scale(0.04 + 0.07 * r[4], 4) if 0 < q and z > -1.9 else FAR


class Shade:
    """My own shadow on the snow: a skirt, shoulders, a head and two swinging arms that only the moon sees."""
    def __init__(self, m):
        self.root = o = H.empty("y_shade", None, (0, 0, 0))
        self.skirt = lathe("y_shade_s", [(0.46, 0.05), (0.40, 0.45), (0.27, 0.85), (0.145, 1.06), (0.19, 1.24), (0.20, 1.36), (0.07, 1.43), (0.055, 1.47)], m, o, (0, 0, 0), 28, True)
        self.head = lathe("y_shade_h", [(0.03, -0.12), (0.075, -0.08), (0.10, 0.0), (0.09, 0.07), (0.03, 0.115)], m, o, (0, 0, 1.57), 20, True)
        self.arm = []
        for s in (-1, 1):
            e = H.empty("y_shade_e", o, (s * 0.20, 0, 1.36))
            lathe("y_shade_a", [(0.055, 0.0), (0.05, -0.26), (0.045, -0.50), (0.02, -0.56)], m, e, (0, 0, 0), 12, True)
            self.arm.append(e)
        self.obs = [q for q in fam(o) if q.type == "MESH"]
        for q in self.obs:
            q.visible_camera = q.visible_diffuse = q.visible_glossy = False
        show(self.obs, False)

    def set(self, on, x=0.0, y=0.0, yaw=0.0, ph=0.0, run=1.0):
        show(self.obs, bool(on))
        if not on:
            return
        self.root.matrix_world = tr((x, y, 0.03 * abs(S(ph)) * run)) @ rot(yaw, 4, "Z") @ rot(0.10 * run, 4, "X") @ rot(0.05 * S(ph) * run, 4, "Y")
        self.skirt.scale = (1 + 0.10 * S(ph) * run, 1 + 0.16 * C(ph) * run, 1)
        for s, e in zip((-1, 1), self.arm):
            e.rotation_euler = (0.85 * s * S(ph) * run, -s * (0.16 + 0.42 * run), 0)


def BR_ball(m, par):
    return lathe("y_clapb", [(0.001, -0.160), (0.020, -0.170), (0.028, -0.190), (0.020, -0.212), (0.001, -0.220)], m, par, n=20)


def rider(m):
    """Far away on the same horse: somebody small in a red coat behind him. Origin: the saddle's frame."""
    e = H.empty("y_far")
    D.loft("y_farr", [[(C(a) * w, 0.36 + S(a) * d + y, z) for a in [2 * PI * i / 28 for i in range(28)]] for w, d, y, z in ((0.33, 0.26, 0.02, 1.02), (0.30, 0.24, 0.01, 1.25), (0.205, 0.165, 0.0, 1.50), (0.195, 0.140, -0.02, 1.72), (0.215, 0.125, -0.02, 1.88), (0.100, 0.090, -0.02, 1.98))], m["red"], e)
    D.loft("y_farh", [[(C(a) * w, 0.33 + S(a) * w * 1.1, z) for a in [2 * PI * i / 24 for i in range(24)]] for w, z in ((0.075, 1.95), (0.105, 2.04), (0.112, 2.13), (0.085, 2.23), (0.01, 2.27))], m["wet"], e)
    for s in (-1, 1):                                           # her arms round him
        D.tube("y_farr", [Vector((s * 0.20, 0.34, 1.84)), Vector((s * 0.27, 0.12, 1.68)), Vector((s * 0.17, -0.10, 1.62))], 0.052, m["red"], e)
    return e

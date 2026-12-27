"""boskop.py: the world of EP65, the man on my back (after the Huckup of Hildesheim). An old apple tree behind a church, a lane with
timbered houses, one street lamp, Mom's kitchen, and a small old man with a face like an apple that was forgotten in the cellar.
Red belongs to the apples alone.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gogae as GO
import hag as H
import hameln as HA
import khlong as KH
import mere as ME
import rails as RA
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
OX, HX = 90.0, 180.0                                            # the orchard, my house


def mats():
    m = dict(VD.mats())
    keep = {k: m[k] for k in ("iris", "ivory", "steel", "jeans", "sock", "work", "eyew", "teeth", "pupil", "lash") if k in m}
    m.update(BS.mats())
    m.update(keep)
    n = D.mat
    skin = RU.skin("bk_skin", (0.400, 0.232, 0.066), (0.300, 0.132, 0.036), (0.330, 0.050, 0.022), (0.085, 0.038, 0.014), 0.55)
    skin.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.42
    m.update(
        apskin=skin, pip=Q.gloss(n("bk_pip", (0.030, 0.012, 0.006), 0.3, (0.016, 0.007, 0.004), 60, 0.05), 0.16, 0.6), apeye=n("bk_eye", (0.62, 0.52, 0.32), 0.3, (0.52, 0.40, 0.22), 40), stalk=n("bk_stalk", (0.070, 0.042, 0.022), 0.8, (0.040, 0.024, 0.013), 120, 0.5),
        apleaf=n("bk_leaf", (0.110, 0.150, 0.030), 0.55, (0.190, 0.130, 0.026), 34, 0.2), apiris=n("bk_iris", (0.050, 0.020, 0.008), 0.2, (0.030, 0.012, 0.005), 90),
        rag=n("bk_rag", (0.100, 0.066, 0.040), 1.0, (0.066, 0.043, 0.027), 260, 0.55), ragd=n("bk_ragd", (0.052, 0.040, 0.030), 1.0, (0.034, 0.026, 0.020), 260, 0.5), patch=n("bk_patch", (0.115, 0.108, 0.070), 1.0, (0.080, 0.075, 0.048), 330, 0.5), thread=n("bk_thr", (0.42, 0.38, 0.28), 0.9),
        cloth_=n("bk_cloth", (0.210, 0.225, 0.150), 1.0, (0.140, 0.152, 0.098), 300, 0.45), jum=n("bk_jum", (0.150, 0.215, 0.080), 1.0, (0.105, 0.155, 0.056), 330, 0.55), kidskin=n("bk_kid", (0.560, 0.370, 0.270), 0.5, (0.490, 0.300, 0.212), 26, 0.06),
        bars=BI._metal(n("bk_bars", (0.036, 0.034, 0.034), 0.5, (0.022, 0.020, 0.020), 30, 0.3), 0.4), dimw=V.emit("bk_dimw", (1.0, 0.62, 0.28), 0.55)[0], gas=V.emit("bk_gas", (1.0, 0.70, 0.34), 9.0)[0],
        grass_=n("bk_grass", (0.070, 0.094, 0.034), 1.0, (0.042, 0.060, 0.022), 5.0, 0.7), blade_=n("bk_blade", (0.105, 0.135, 0.046), 0.9, (0.066, 0.090, 0.030), 9), bark=n("bk_bark", (0.105, 0.084, 0.064), 1.0, (0.050, 0.040, 0.031), 22, 1.0),
        leafx=n("bk_leafx", (0.150, 0.160, 0.036), 0.8, (0.215, 0.120, 0.024), 1.6), boardd=U._wood("bk_board", (0.120, 0.084, 0.052), (0.062, 0.043, 0.028), "x", 1.6, 0.5), chalk=n("bk_chalk", (0.640, 0.600, 0.500), 0.95, (0.500, 0.460, 0.370), 60),
        stable=U._wood("bk_table", (0.300, 0.180, 0.092), (0.190, 0.108, 0.054), "x", 1.2, 0.25), boardk=U._wood("bk_floor", (0.215, 0.135, 0.076), (0.140, 0.086, 0.048), "y", 1.0, 0.25), doorg=n("bk_door", (0.060, 0.120, 0.098), 0.6, (0.042, 0.088, 0.072), 40, 0.15),
        lime=BS.old_plaster("bk_lime", (0.560, 0.500, 0.380), (0.480, 0.415, 0.300), (0.400, 0.330, 0.230)), render=BS.old_plaster("bk_rend", (0.440, 0.400, 0.315), (0.350, 0.315, 0.245), (0.290, 0.255, 0.195)), wick=n("bk_wick", (0.300, 0.190, 0.090), 0.85, (0.180, 0.110, 0.050), 60, 0.6),
        crust=n("bk_crust", (0.430, 0.225, 0.070), 0.7, (0.300, 0.140, 0.040), 60, 0.5), custard=n("bk_cust", (0.460, 0.270, 0.075), 0.55, (0.370, 0.190, 0.048), 30, 0.2), flesh=Q.gloss(n("bk_flesh", (0.520, 0.330, 0.105), 0.4, (0.430, 0.240, 0.066), 40, 0.1), 0.3, 0.5), sugar=n("bk_sugar", (0.80, 0.78, 0.74), 1.0),
        plate_=Q.gloss(n("bk_plate", (0.70, 0.69, 0.64), 0.3), 0.22, 0.5), knitm=n("bk_knitm", (0.125, 0.215, 0.250), 1.0, (0.088, 0.158, 0.186), 330, 0.55), aprn=n("bk_apron", (0.396, 0.370, 0.310), 0.95, (0.337, 0.310, 0.254), 240, 0.25), hairc=n("bk_hairc", (0.225, 0.110, 0.050), 0.5, (0.140, 0.064, 0.030), 90),
        apred=Q.gloss(n("bk_red", (0.360, 0.014, 0.010), 0.3, (0.215, 0.008, 0.007), 13, 0.02), 0.24, 0.45),
    )
    return m


# ---------------------------------------------------------------- the man on my back
def _shrivel(v):
    """A face that has lain in the cellar all winter: furrows run from the stem down, the crown sinks in."""
    v = np.array(v, float)
    c = np.array((0.0, 0.020, 0.030))
    d = v - c
    r = np.linalg.norm(d, axis=1)
    a, e = np.arctan2(d[:, 0], -d[:, 1]), d[:, 2] / r
    eye = np.exp(-(((np.abs(v[:, 0]) - 0.030) / 0.021) ** 2 + ((v[:, 2] - 0.007) / 0.017) ** 2)) * (v[:, 1] < 0)
    mouth = np.exp(-((v[:, 0] / 0.036) ** 2 + ((v[:, 2] + 0.060) / 0.022) ** 2)) * (v[:, 1] < 0)
    nose = np.exp(-((v[:, 0] / 0.018) ** 2 + ((v[:, 2] + 0.012) / 0.028) ** 2)) * (v[:, 1] < 0)
    calm = np.clip(1 - 1.25 * eye - 1.1 * mouth - 0.9 * nose, 0, 1) * np.clip((v[:, 2] + 0.150) / 0.06, 0, 1)
    f = np.array([noise.noise((3.1 * C(q), 3.1 * S(q), 5.0 + 2.2 * w)) for q, w in zip(a, e)])
    g = np.array([noise.noise((6.5 * C(q), 6.5 * S(q), 1.5 + 3.0 * w)) for q, w in zip(a, e)])
    out = 0.0050 * f + 0.0042 * (np.abs(g) * 2 - 0.45)
    out -= 0.026 * np.exp(-((v[:, 0] / 0.030) ** 2 + ((v[:, 1] - 0.022) / 0.030) ** 2)) * (v[:, 2] > 0.06)      # where the stem sits
    return v + d / r[:, None] * (out * calm)[:, None]


class Apfel(RU.Head):
    """His head: no hair, a stem and one leaf."""

    def _brows(self, r, m, grey):
        self.brow = []

    def _hair(self, r, m, grey):
        self.hair, self.bun = [], V3((0, 0.09, 0.03))


class Griff(GO.Arm):
    """One of his arms: very long fingers, a sleeve of rough brown cloth that ends in threads. place(M, shoulder, hint, L)."""

    def __init__(self, name, m, s):
        self.s = s
        self.h = B.Hand(name, m["apskin"], m["pip"], s=s, arm=0.15, size=0.96, long=1.42, thin=0.80, knob=0.11)
        n, k = self.N_, self.K_
        self.o = E.solid(name + "_sl", np.zeros((n * (k + 1), 3)), [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n - 1) for i in range(k)], m["rag"])
        r, P = np.random.default_rng(7 + s), []
        for _ in range(110):                                    # the hem has come undone
            a, ln = r.uniform(0, 2 * PI), r.uniform(0.006, 0.026)
            u = np.linspace(0, 1, 6)
            P.append(np.stack([C(a) * (0.0395 + 0.003 * u) + r.normal() * 0.004 * u, S(a) * (0.0395 + 0.003 * u) + r.normal() * 0.004 * u, -0.060 + ln * u], 1))
        E.ribbons(name + "_fr", np.array(P), np.linspace(0.0009, 0.0005, 6), m["rag"], self.h.root)
        self.root = self.h.root
        self.place()

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.33, thick=1.0):
        self.h.place(M) if M is not None else self.h.place()
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is None:
            return
        wr, sh = M @ V3((0, 0, -0.050)), V3(sh)
        d = wr - sh
        q = V3(hint) - d * (V3(hint).dot(d) / d.length_squared)
        el = sh + d * 0.5 + q.normalized() * math.sqrt(max(0.0009, L * L - d.length_squared / 4))
        f = D.bez([sh, sh.lerp(el, 0.6), el, el.lerp(wr, 0.5), M @ V3((0, 0, -0.13)), wr], self.N_ - 1)
        a = 2 * PI * np.arange(self.K_ + 1) / self.K_
        side, P = None, []
        for j, p in enumerate(f):
            t = (f[min(j + 1, self.N_ - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3((0, 0, 1)) - t * t.z).normalized()
            b, u = t.cross(side), j / (self.N_ - 1)
            r = np.interp(u, (0, 0.5, 0.80, 1), (0.056, 0.047, 0.044, 0.0405)) * thick
            r = r * (1 + 0.075 * np.sin(u * 37 + 2.4 * np.cos(a + u * 3)) * min(1, (1 - u) * 6) + 0.03 * np.sin(3 * a + 9 * u))
            P.append(np.array(p)[None] + r[:, None] * (np.cos(a)[:, None] * np.array(side)[None] + np.sin(a)[:, None] * np.array(b)[None]))
        self.o.data.vertices.foreach_set("co", np.concatenate(P).astype(np.float32).ravel())
        self.o.data.update()


class Huckup:
    """A small old man. pose(M, face, hands=(matrix|None, matrix|None), hint, **Gent keywords); his hands are world matrices."""
    WIDE = Matrix.Diagonal((1.16, 1.08, 0.95, 1))

    def __init__(self, m, k=0.64):
        self.k = k
        mm = dict(m, skinm=m["apskin"], old=m["apskin"], shirtw=m["ragd"], band=m["ragd"], brass=m["stalk"], nail=m["pip"], boot=m["ragd"], sole=m["ragd"], eyew=m["apeye"], teeth=m["thread"])
        with BT.quick():
            g = self.g = BL.Gent(mm, "hk", k, "rag", "ragd", "hairm", 0.0, seed=5, skirt=False)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)
        for o in list(fam(g.root)):
            if o.name.startswith(("l_collar", "l_button", "l_pocket")):
                bpy.data.objects.remove(o)
        for o in g.parts():                                     # his own arms are far too short for this
            if o.type == "MESH" and not o.name.startswith("l_"):
                o.data = bpy.data.meshes.new("none")
        self.h = SO.warped(_shrivel, Apfel, "hk_h", "gramps", mm, m["apskin"], None, m["apiris"], m["stalk"], 5, True, True)
        SO.neckless(self.h, -0.175)
        self.at = V3((0, -0.016, g.zs + 0.170 / k * 0.80))
        top = V3(self.h.on((0, 0.02, 1.0), -0.004))
        lathe("hk_stem", [(0.0, -0.010), (0.0032, -0.008), (0.0026, 0.010), (0.0024, 0.026), (0.0036, 0.040), (0.0044, 0.046), (0.0, 0.047)], m["stalk"], self.h.head, top, 14)
        P = []
        for j in range(15):                                     # one leaf
            u = j / 14
            w = 0.0125 * S(PI * min(1, u * 1.02)) ** 0.75
            P.append([(0.004 + 0.052 * u, w * q, 0.030 + 0.030 * S(u * 2.2) - 0.020 * u * u + 0.006 * abs(q)) for q in (-1, -0.5, 0, 0.5, 1)])
        lf = D.loft("hk_leaf", P, m["apleaf"], self.h.head, cap=False, closed=False)
        lf.location = top
        lf.rotation_euler = (0, 0, 0.7)
        lf.modifiers.new("t", "SOLIDIFY").thickness = 0.0008
        for s in (-1, 1):                                       # round shoulders where the sleeves begin
            D.loft("hk_sh", [[(s * 0.168 + 0.090 * S(PI * j / 12) * C(a), 0.004 + 0.088 * S(PI * j / 12) * S(a), g.zs - 0.056 - 0.086 * C(PI * j / 12)) for a in [2 * PI * i / 36 for i in range(36)]] for j in range(1, 12)], m["rag"], g.root)
        rows = []
        for j in range(22):                                     # a neckcloth, wound twice
            u = j / 21
            q = 0.118 - 0.028 * u + 0.012 * abs(S(2 * PI * u))
            rows.append([(C(a) * q * 1.06 + 0.004 * S(5 * a + 9 * u), 0.000 + S(a) * q + 0.004 * S(7 * a - 8 * u), g.zs - 0.030 + 0.155 * u + 0.012 * S(a + 0.6) + 0.004 * S(9 * a + 5 * u)) for a in [2 * PI * i / 64 for i in range(64)]])
        D.loft("hk_scarf", rows, m["cloth_"], g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.008
        for x, l, t in ((-0.030, 0.150, 0.16), (0.012, 0.115, -0.22)):
            E_ = [[(x + (0.022 + 0.020 * u) * w + t * 0.12 * u + 0.004 * S(6 * u + w), -0.128 - 0.018 * S(PI * u) + 0.006 * S(4 * w + 3 * u), g.zs + 0.010 - l * u) for w in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 12)]
            D.loft("hk_scarft", E_, m["cloth_"], g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.007
        kn = lathe("hk_knot", [(0.0, -0.026), (0.018, -0.021), (0.028, 0.0), (0.018, 0.021), (0.0, 0.026)], m["cloth_"], g.root, n=20)
        kn.matrix_local = tr((-0.008, -0.134, g.zs + 0.010)) @ rot(PI / 2, 4, "Y")
        self.arm = [Griff("hk_a0", m, 1), Griff("hk_a1", m, -1)]        # [0] his right, [1] his left
        self.eye = V3((0, 0, 1))
        self.hide()

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = FAR
        for a in self.arm:
            a.place()

    def objs(self):
        return [o for o in self.g.parts() if not o.hide_render] + [o for o in fam(self.h.root) if o.type != "EMPTY"] + [o for a in self.arm for o in a.objs()]

    def pose(self, M, face=None, hands=(None, None), hint=((-0.6, 0.3, -0.7), (0.6, 0.3, -0.7)), L=0.33, s=1.0, **kw):
        """s: he grows and shrinks (M without a scale)."""
        g, M = self.g, M @ Matrix.Scale(s, 4)
        g.pose(M, **kw)
        self.h.root.matrix_world = g.T @ tr(self.at) @ self.WIDE
        self.h.set(**dict(dict(nod=0.0, lids=0.92, smile=0.35), **(face or {})))
        bpy.context.view_layer.update()
        for i, a in enumerate(self.arm):
            if hands[i] is None:
                a.place()
            else:
                a.place(hands[i] @ Matrix.Scale(s, 4), g.shoulder(g.T, i), hint[i], L * s, s)
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


# ---------------------------------------------------------------- the people
class HeadA(VD.HeadM):
    """Mom's hair: the bob, fuller, with a long fringe that falls open over the forehead."""

    def _hair(self, r, m, grey):
        super()._hair(r, m, grey)
        for o in self.hair:                                     # more body from the temples down
            for v in o.data.vertices:
                k = float(np.interp(v.co.z, (-0.12, -0.02, 0.06, 0.12), (1.10, 1.15, 1.08, 1.0)))
                v.co.x *= k
        n, st, L, W_ = 3400, 22, [], []
        for i in range(n):
            s, u, h = (-1 if i % 2 else 1), r.random(), r.random()
            f = 0.98 + 0.42 * u + 0.05 * r.normal()             # where it leaves the parting
            a, e = 0.30 + 0.86 * u + 0.05 * r.normal(), 0.36 - 0.52 * u ** 1.3 + 0.03 * r.normal()
            d0, d1 = np.array((s * 0.02, -C(f), S(f))), np.array((s * S(a) * C(e), -C(a) * C(e), S(e)))
            d0 /= np.linalg.norm(d0)
            om = math.acos(float(np.clip(d0 @ d1, -1, 1)))
            P = np.zeros((st, 3))
            for j in range(st):
                w = j / (st - 1)
                d = (d0 * S((1 - w) * om) + d1 * S(w * om)) / S(om)
                P[j] = self.on(d, 0.0030 + 0.0125 * S(PI * min(1.0, w * 0.86 + 0.06)) + 0.0035 * h)
            w = np.linspace(0, 1, st)
            P[:, 0] += s * (0.010 * w ** 2.2) * np.interp(np.abs(P[:, 0]), (0.0, 0.075), (0.4, 1.0))
            P[:, 2] += 0.0016 * np.sin(9 * w + 40 * u)
            L.append(P), W_.append(r.uniform(0.00055, 0.00100))
        self.hair.append(RU.strands(self.name + "_fringe", np.array(L), W_, m, self.head, 0.35))


class Mama(VD.Mor):
    """Mom: chestnut hair to the collar, a petrol blue jumper, an apron with flour on it."""

    def __init__(self, m):
        was, VD.HeadM = VD.HeadM, HeadA
        try:
            super().__init__(dict(m, sweat=m["knitm"], hairm=m["hairc"]), 1.0)
        finally:
            VD.HeadM = was
        g = self.g
        for o in fam(g.root):                                   # the shoulders slope
            if o.name.startswith("mom_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.94 + V3((-s_ * 0.004, 0, -0.006))
        rows = []
        for z in np.linspace(0.50, 1.02, 30):                   # the skirt of the apron
            w, d = np.interp(z, (0.50, 0.80, 1.02), (0.255, 0.232, 0.214)), np.interp(z, (0.50, 0.80, 1.02), (0.205, 0.182, 0.158))
            rows.append([(C(a) * (w + 0.007 * S(13 * a + 3 * z)), 0.002 + S(a) * (d + 0.007 * S(13 * a + 3 * z)), z) for a in np.linspace(-PI / 2 - 1.12, -PI / 2 + 1.12, 70)])
        for z in np.linspace(1.03, 1.215, 12):                  # and its bib
            b = np.interp(z, (1.03, 1.06, 1.215), (1.12, 0.62, 0.50))
            w, d = 0.214, np.interp(z, (1.02, 1.215), (0.158, 0.140))
            rows.append([(C(a) * w, 0.002 + S(a) * d, z) for a in np.linspace(-PI / 2 - b, -PI / 2 + b, 70)])
        self.apron = D.loft("mom_apron", rows, m["aprn"], g.root, cap=False, closed=False)
        self.apron.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        for s in (-1, 1):                                       # the straps go over the shoulders
            GO._strip("mom_strap", [(s * (0.098 - 0.014 * u), -0.136 + 0.105 * u - 0.010 * S(PI * u), 1.205 + 0.098 * S(u * PI / 2)) for u in np.linspace(0, 1, 9)], [(0.013, 0, 0)] * 9, m["aprn"], g.root, 0.003)

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at) @ Matrix.Diagonal((1.09, 1.03, 0.955, 1))     # a rounder face
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


def bub(m, k=0.80):
    """Me as others see me: ten years old, a moss green jumper with a pouch in front. headless(True): what I see when I look down."""
    real = HA.KidHead
    HA.KidHead = lambda nm, mm, par, *_: real(nm, dict(mm, sky=m["kidskin"]), par, "mid", "boy", "biris")
    try:
        p = ME.Sam(dict(m, hood2=m["jum"], bskin=m["kidskin"], sky=m["kidskin"], q_nail=m["nnail"], q_snk=m["leather"], q_sole=m["leather"], q_jean=m["trous"]), "bub", k)
    finally:
        HA.KidHead = real
    for o in fam(p.g.root):
        if o.name.startswith(("h_string", "h_cord", "h_knot")):
            bpy.data.objects.remove(o)

    def headless(on):
        for o in [*fam(p.g.head), *fam(p.neck), *fam(p.h.root), p.hd]:
            if o.type != "EMPTY":
                o.hide_render = on
        for h in p.g.hands:
            for o in fam(h.root):
                if o.type != "EMPTY":
                    o.hide_render = on
        for a in p.g.arms:
            for o in {q for e in a for q in fam(e)}:
                if o.type != "EMPTY":
                    o.hide_render = on
    p.headless = headless
    return p


class Puppet:
    """Our shadow, cut out of card. side=True: he rides to the right (+Y in the lane), seen from the side; else from behind. set(M, s): M stands where I stand."""

    def __init__(self, m, name, side):
        self.root = H.empty(name)
        self.him = H.empty(name + "_him", self.root)
        self.side = side

        def flat(pts, w=None):                                  # a filled outline, or a limb along pts with half widths w
            if w is not None:
                P = [V3((x, 0, z)) for x, z in pts]
                N = len(P)
                l_, r_ = [], []
                for i in range(N):
                    d = (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]).normalized()
                    n = V3((-d.z, 0, d.x)) * float(np.interp(i / (N - 1), np.linspace(0, 1, len(w)), w))
                    l_.append(P[i] + n), r_.append(P[i] - n)
                v, f = l_ + r_, [(i, i + 1, N + i + 1, N + i) for i in range(N - 1)]
            else:
                c = V3((sum(p[0] for p in pts) / len(pts), 0, sum(p[1] for p in pts) / len(pts)))
                v = [c] + [V3((x, 0, z)) for x, z in pts]
                f = [(0, i + 1, (i + 1) % len(pts) + 1) for i in range(len(pts))]
            o = E.solid(name + "_p", [tuple(q) for q in v], f, m["rag"], self.him, False)
            o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
            return o
        bz = lambda *p: [(q.x, q.z) for q in D.bez([V3((x, 0, z)) for x, z in p], 24)]    # noqa: E731
        ring_ = lambda x, z, a, b, k=0.0, n=48: [(x + a * C(2 * PI * i / n) * (1 + k * S(4 * PI * i / n)), z + b * S(2 * PI * i / n)) for i in range(n)]    # noqa: E731
        if side:
            h = (0.02, 1.56)                                    # a hooked nose, a chin that wants to meet it
            prof = [(-0.150, 0.02), (-0.148, 0.08), (-0.120, 0.135), (-0.070, 0.165), (-0.015, 0.160), (0.010, 0.148), (0.050, 0.158), (0.098, 0.128), (0.122, 0.080), (0.128, 0.045), (0.120, 0.028), (0.150, 0.008), (0.205, -0.030), (0.222, -0.058),
                    (0.200, -0.066), (0.150, -0.055), (0.128, -0.060), (0.140, -0.078), (0.120, -0.090), (0.142, -0.104), (0.128, -0.118), (0.150, -0.140), (0.168, -0.165), (0.140, -0.186), (0.090, -0.182), (0.030, -0.158), (-0.030, -0.150), (-0.100, -0.120), (-0.138, -0.060)]
            flat([(h[0] + x, h[1] + z) for x, z in prof])
            flat(ring_(h[0] - 0.045, h[1] - 0.02, 0.034, 0.055))
            flat(bz((0.022, 1.68), (0.030, 1.76), (0.012, 1.82)), (0.007, 0.006, 0.011))
            flat(bz((0.022, 1.74), (0.080, 1.83), (0.160, 1.80), (0.205, 1.74)), (0.001, 0.026, 0.034, 0.026, 0.0))
            flat(bz((-0.06, 1.44), (-0.13, 1.30), (-0.20, 1.05), (-0.13, 0.78)), (0.07, 0.15, 0.17, 0.15, 0.09))
            flat(bz((-0.10, 1.32), (0.06, 1.40), (0.24, 1.36), (0.33, 1.20), (0.36, 1.00)), (0.075, 0.062, 0.052, 0.046, 0.040))
            for i in range(4):                                  # and the fingers
                x = 0.325 + 0.026 * i
                flat(bz((0.355 + 0.006 * (i - 1.5), 1.02), (x, 0.90), (x + 0.020 * (i - 1), 0.80), (x + 0.016 * i - 0.040, 0.68 + 0.018 * abs(i - 1.5))), (0.017, 0.014, 0.012, 0.004))
            flat(bz((-0.14, 0.84), (0.05, 0.90), (0.21, 0.84), (0.20, 0.66), (0.22, 0.56)), (0.09, 0.070, 0.055, 0.045, 0.036))
            flat(bz((0.20, 0.57), (0.26, 0.55), (0.32, 0.56)), (0.030, 0.030, 0.012))
        else:
            q = [(0.150 * C(a) * (1 + 0.07 * C(3 * a)), 1.58 + 0.165 * S(a) - 0.020 * math.exp(-((a - PI / 2) / 0.22) ** 2)) for a in [2 * PI * i / 64 for i in range(64)]]
            flat(q)
            for s in (-1, 1):
                flat(ring_(s * 0.165, 1.575, 0.036, 0.062))
                flat(bz((s * 0.05, 1.34), (s * 0.20, 1.44), (s * 0.34, 1.30), (s * 0.31, 1.10), (s * 0.22, 0.92)), (0.09, 0.085, 0.062, 0.050, 0.042))
                flat(bz((s * 0.14, 0.86), (s * 0.30, 0.86), (s * 0.27, 0.66), (s * 0.24, 0.52)), (0.075, 0.062, 0.046, 0.036))
            flat(bz((0.0, 1.72), (0.010, 1.80), (-0.008, 1.88)), (0.008, 0.007, 0.012))
            flat(bz((0.004, 1.78), (0.070, 1.88), (0.150, 1.86), (0.200, 1.79)), (0.001, 0.028, 0.037, 0.028, 0.0))
            flat(ring_(0, 1.16, 0.185, 0.36))
        self.set()

    def set(self, M=None, s=1.0, nod=0.0):
        if M is None:
            self.root.matrix_world = FAR
            return
        self.root.matrix_world = M @ (rot(PI / 2, 4, "Z") if self.side else Matrix())
        c = V3((-0.05 * (1 - s), 0, 0.96))
        self.him.matrix_world = self.root.matrix_world @ tr(c + V3((0, 0, 0.56 * (1 - s)))) @ rot(nod, 4, "Y") @ Matrix.Scale(s, 4) @ tr((0, 0, -0.96))


def ghostly(obs, on):
    """Things that are there only as a shadow, or things as they are."""
    for o in obs:
        o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = not on


class Arm(VD.Arm):
    """My own arm in the green jumper."""

    def __init__(self, name, m, s):
        super().__init__(name, dict(m, boyskin=m["kidskin"], pyj=m["jum"], pyja=m["jum"]), s)


# ---------------------------------------------------------------- small things
def apple(m, par=None, r=0.036, name="ap", leaf=False):
    """A red apple, its middle at the origin, the stem up."""
    e = H.empty(name + "_e", par)
    P = []
    for j in range(23):
        p = PI * j / 22
        w = r * S(p) * (1 + 0.06 * C(p)) + 0.0004
        z = r * 0.92 * C(p) - r * 0.34 * math.exp(-(S(p) / 0.34) ** 2) * (1 if p < PI / 2 else -0.55)
        P.append((w, z))
    lathe(name + "_b", P[::-1], m["apred"], e, n=32)
    D.tube(name + "_s", [V3((0, 0, r * 0.52)), V3((0.001, 0, r * 0.9)), V3((0.004, 0.001, r * 1.25))], r * 0.040, m["stalk"], e)
    if leaf:
        L = [[(0.003 + 0.034 * u, 0.010 * S(PI * min(1, u * 1.03)) * q, r * 1.05 + 0.012 * S(2.4 * u) + 0.003 * abs(q)) for q in (-1, 0, 1)] for u in np.linspace(0, 1, 11)]
        D.loft(name + "_l", L, m["apleaf"], e, cap=False, closed=False)
    return e


def basket(m, par, at, r=0.17, n=13, seed=3):
    """A willow basket full of the same red apples."""
    e = H.empty("ko_e", par, at)
    P = []
    for j in range(11):
        z, q = 0.006 + 0.0125 * j, r * (0.80 + 0.20 * (j / 10) ** 0.7)
        P.append([tuple((C(a) * (q + 0.0035 * S(12 * a + PI * j)), S(a) * (q + 0.0035 * S(12 * a + PI * j)) * 0.78, z)) for a in [2 * PI * i / 120 for i in range(121)]])
    E.tubes("ko_w", P, 0.0062, m["wick"], e, 6)
    for i in range(24):
        a = 2 * PI * i / 24
        D.tube("ko_r", [V3((C(a) * r * 0.80, S(a) * r * 0.62, 0)), V3((C(a) * r * 0.97, S(a) * r * 0.76, 0.07)), V3((C(a) * r, S(a) * r * 0.78, 0.138))], 0.0034, m["wick"], e)
    D.tube("ko_h", [V3((r * C(a), 0, 0.12 + 0.17 * S(a))) for a in np.linspace(0, PI, 21)], 0.0075, m["wick"], e)
    q = random.Random(seed)
    for i in range(n):
        a, d = 2.4 * i, 0.030 + r * 0.72 * math.sqrt(i / n)
        o = apple(m, e, 0.036, "ka")
        o.location = (C(a) * d, S(a) * d * 0.74, 0.150 - 0.055 * (d / r) ** 2)
        o.rotation_euler = (q.uniform(-0.9, 0.9), q.uniform(-0.9, 0.9), q.uniform(0, 6))
    return e


def kuchen(m, par, at, r=0.135, a0=0.0, a1=2 * PI, name="ku"):
    """Apple cake: a crust, custard, slices with their red skin still on, from angle a0 to a1."""
    e = H.empty(name + "_e", par, at)
    full = a1 - a0 > 6.2
    n = 72 if full else 14
    A_ = np.linspace(a0, a1, n + 1)
    prof = [(0.001, 0.004), (r * 0.94, 0.004), (r * 0.985, 0.014), (r, 0.036), (r * 0.985, 0.044), (r * 0.945, 0.040), (r * 0.93, 0.033), (0.001, 0.033)]
    v = [(C(a) * q * (1 + 0.010 * S(18 * a) * (q > r * 0.9)), S(a) * q * (1 + 0.010 * S(18 * a) * (q > r * 0.9)), z) for a in A_ for q, z in prof]
    k = len(prof)
    f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    if not full:
        f += [tuple(range(k)), tuple(n * k + j for j in range(k))[::-1]]
    E.solid(name + "_c", v, f, m["crust"], e)
    E.solid(name + "_t", [(0, 0, 0.0342)] + [(C(a) * r * 0.932, S(a) * r * 0.932, 0.0342) for a in A_], [(0, i + 1, i + 2) for i in range(n)], m["custard"], e)
    for ring_, num, L in ((0.70, 17, 0.040), (0.34, 9, 0.034)):  # crescents of apple, leaning on each other
        for i in range(num):
            a = a0 + (2 * PI * (i + 0.5) / num if a1 - a0 > 1.5 else 2 * PI / num * (i + 0.5))
            if a > a1 - (0.10 if full else 0.13):
                continue
            c = H.empty(name + "_se", e, (C(a) * r * ring_, S(a) * r * ring_, 0.041))
            c.rotation_euler = (-0.75, 0, a + PI / 2)
            U_ = np.linspace(-1, 1, 11)
            out = [(L * 0.62 * u, -0.012 + 0.017 * u * u, 0.0) for u in U_]
            inn = [(L * 0.60 * u, 0.013 + 0.004 * u * u, 0.0) for u in U_]
            top, bot = 0.0062, -0.0050
            P_ = [[(x, y, z) for x, y, _ in q] for q, z in ((out, bot), (out, top), (inn, top * 0.8), (inn, bot))]
            v = [p for q in P_ for p in q]
            E.solid(name + "_s", v, [(11 + i_, 12 + i_, 23 + i_, 22 + i_) for i_ in range(10)] + [(22 + i_, 23 + i_, 34 + i_, 33 + i_) for i_ in range(10)], m["flesh"], c)
            E.solid(name + "_r", v[:22], [(i_, i_ + 1, i_ + 12, i_ + 11) for i_ in range(10)], m["apred"], c)
    return e


# ---------------------------------------------------------------- behind the church
class Orchard:
    """The old tree with the board on its trunk, a churchyard wall, the church. The tree stands at (0, 3.2). hero: the apple I take."""
    TREE = V3((0.0, 3.2, 0.0))
    AP = V3((0.34, 1.62, 1.62))

    def __init__(self, m, rng, sc):
        n0 = set(bpy.data.objects)
        e = self.root = H.empty("ob_root", None, (OX, 0, 0))
        gz = self.gz = lambda x, y: 0.05 * V.nz(np.asarray(x, float).ravel() * 0.5, np.asarray(y, float).ravel() * 0.5, 2.0).reshape(np.shape(x)) + 0.16 * np.exp(-((np.asarray(x) ** 2 + (np.asarray(y) - 3.2) ** 2) / 1.4))
        V.grid("ob_gr", 90, 110, lambda u, v: (-13 + 26 * u, -5 + 34 * v, gz(-13 + 26 * u, -5 + 34 * v)), m["grass_"]).parent = e
        q = random.Random(4)
        sp = []
        while len(sp) < 5200:
            x, y = q.uniform(-7, 7), q.uniform(-1.5, 11)
            if y < 1.0 and abs(x) < 0.4 or (x * x + (y - 3.2) ** 2 < 0.20):
                continue
            sp.append((x, y, float(gz(np.array([x]), np.array([y]))[0]) - 0.01, q.uniform(0.5, 1.35), q.uniform(0, 6.28)))
        W.scatter("ob_tf", D.tuft(rng, m["blade_"], 9, 0.17, 0.55), sp).parent = e
        self.tree = bpy.data.objects.new("ob_tree", RA.oak(random.Random(12), m, 4.6, 2.7, 6800))
        bpy.context.scene.collection.objects.link(self.tree)
        self.tree.parent, self.tree.location = e, self.TREE
        self.tree.rotation_euler.z = 1.12
        q = random.Random(9)
        one = apple(m, None, 0.040, "oa")
        parts = [(o.data if o.type == "MESH" else bpy.data.meshes.new_from_object(o)) for o in one.children]
        mats_ = [m["apred"], m["stalk"]]
        tm = np.array([tuple(v.co) for v in self.tree.data.vertices][-6800 * 4:][::4]) if False else np.array([tuple(self.tree.data.vertices[i].co) for i in range(len(self.tree.data.vertices) - 6800 * 4, len(self.tree.data.vertices), 40)])
        R = np.array(rot(1.12, 3, "Z"))
        tm = tm @ R.T + np.array(self.TREE)
        low = [p for p in tm if p[2] > 2.05 and p[1] < 3.9 and abs(p[0]) < 2.6]
        q.shuffle(low)
        A_ = [(p[0], p[1], p[2] - 0.10, q.uniform(0.85, 1.15), q.uniform(0, 6), q.uniform(-0.3, 0.3)) for p in low[:34]]
        for me, mt in zip(parts, mats_):
            me.materials.clear(), me.materials.append(mt)
            D.merged("ob_ap", me, A_).parent = e
        for o in [one] + list(one.children):
            bpy.data.objects.remove(o)
        # the branch my apple hangs on
        a = self.AP
        D.tube("ob_br", [V3((0.10, 2.95, 1.95)), V3((0.42, 2.40, 2.06)), V3((0.46, 1.95, 1.93)), V3((0.36, 1.66, 1.80)), V3((0.20, 1.46, 1.74))], 0.017, m["bark"], e)
        for k, (p, d) in enumerate((((0.42, 1.85, 1.90), (0.3, -0.2, 0.2)), ((0.30, 1.60, 1.79), (-0.35, -0.15, 0.10)), ((0.44, 2.10, 1.98), (-0.3, -0.3, 0.2)), ((0.22, 1.48, 1.75), (0.1, -0.35, -0.05)), ((0.38, 1.70, 1.82), (0.32, 0.0, -0.10)))):
            D.tube("ob_tw", [V3(p), V3(p) + V3(d) * 0.55, V3(p) + V3(d)], 0.0045, m["bark"], e)
            for j in range(6):
                c = V3(p) + V3(d) * (0.25 + 0.15 * j)
                L = [[(0.010 + 0.070 * u, 0.023 * S(PI * min(1, u * 1.03)) ** 0.8 * w, 0.010 * S(2.4 * u) + 0.007 * abs(w) - 0.030 * u * u) for w in (-1, -0.5, 0, 0.5, 1)] for u in np.linspace(0, 1, 11)]
                lf = D.loft("ob_lf", L, m["apleaf"], e, cap=False, closed=False)
                lf.location, lf.rotation_euler = c, (q.uniform(-0.6, 0.6), q.uniform(0.0, 0.8), q.uniform(0, 6.28))
        self.hero = apple(m, e, 0.040, "oh", True)
        self.hero.location = a
        for k, (x, y, z) in enumerate(((0.47, 1.98, 1.90), (0.24, 1.50, 1.70), (0.47, 2.02, 1.97))):    # somebody has been here before me
            D.tube("ob_stub", [V3((x, y, z)), V3((x + 0.004, y - 0.004, z - 0.040))], 0.0022, m["stalk"], e)
        # the board
        b = H.empty("ob_sign", e, (0.0, 2.60, 1.02))
        b.rotation_euler = (-0.05, 0.05, 0.06)
        for k, z in enumerate((0.125, 0.0, -0.125)):
            bx("ob_sb", (0.006 * (k - 1), 0, z), (0.60, 0.026, 0.118), m["boardd"], b, 0.004)
        for x in (-0.24, 0.24):
            for z in (0.125, -0.125):
                lathe("ob_nail", [(0.0, 0.0), (0.006, 0.0), (0.005, 0.003), (0.0, 0.004)], m["bars"], b, (x, 0, 0), 12).matrix_local = tr((x, -0.0135, z)) @ rot(PI / 2, 4, "X") @ tr((-x, 0, 0))
        for txt, sz, z in (("BOY!", 0.110, 0.125), ("LEAVE THE", 0.082, 0.0), ("APPLES ALONE", 0.070, -0.125)):
            K.text("ob_txt", txt, sz, m["chalk"], (0, -0.0142, z - sz * 0.35), (PI / 2, 0, 0), b, 0.0008, BL_FONT)
        # the wall and the church
        for x0, x1 in ((-13, -3.6), (-2.2, 13)):
            bx("ob_wall", ((x0 + x1) / 2, 10.5, 0.62), (x1 - x0, 0.42, 1.24), m["wallst"], e, 0.02)
            bx("ob_cap", ((x0 + x1) / 2, 10.5, 1.29), (x1 - x0 + 0.1, 0.56, 0.12), m["sill"], e, 0.03)
        self.church = CN.steeple(dict(m, lamp=m["dimw"], snowt=m["tile"]), e, -7.0, 24.0, 0.0)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.on = True

    def set(self, on, hero=True):
        self.root.location = (OX, 0, 0) if on else (OX, 0, -500)
        for o in fam(self.hero):
            o.hide_render = not hero


BL_FONT = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "assets/fonts/Lora-Bold.ttf")


# ---------------------------------------------------------------- the lane
class Lane:
    """Half-timbered houses left and right, a lamp behind me and one far ahead. I walk towards +Y in the middle."""
    LAMPS = ((-1.95, -3.6, 0), (1.95, 11.5, 0), (-1.95, 25.0, 0))

    def __init__(self, m, rng, sc):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("ln_root")
        V.grid("ln_gr", 60, 300, lambda u, v: (-3.6 + 7.2 * u, -12 + 62 * v, 0.018 * V.nz((-3.6 + 7.2 * u) * 0.7, (-12 + 62 * v) * 0.7, 1.0) - 0.05 * np.exp(-(((-3.6 + 7.2 * u) / 0.30) ** 2))), BZ.cobble("ln_cob")).parent = r
        q = random.Random(8)
        pls, tbs = ("pl0", "pl4", "pl2", "pl1", "pl3"), ("tb0", "tb1", "tb0")
        for s in (-1, 1):
            y, k = -11.0, 0
            gap = [] if s < 0 else gap
            while y < 40:
                wd = q.choice((3.9, 4.4, 4.7))
                M = tr((-2.95, y, 0)) @ rot(PI / 2, 4, "Z") if s < 0 else tr((2.95, y + wd, 0)) @ rot(-PI / 2, 4, "Z")
                HA.gable(r, m, M, wd, 1 + (k + (s > 0)) % 2, pls[(k * 2 + (s > 0)) % 5], tbs[(k + (s > 0)) % 3], 21 + k * 7 + (s > 0) * 3, -9 if s < 0 and 1.0 < y + wd and y < 10.5 else k % 2, ((1, 1),) if (k + (s > 0)) % 4 == 1 else (), 5.0)
                if s < 0:
                    gap.append((tr((-3.06, y + wd + 0.06, 2.9)), (0.14, 0.135, 5.8)))
                y += wd + 0.12
                k += 1
        self.gaps = BZ.boxes("ln_gap", gap, m["tb0"], r)       # no sky between the houses where our shadows walk
        self.lit = [SO.lamppost(r, m, p) for p in self.LAMPS]
        self.church = CN.steeple(dict(m, lamp=m["dimw"], snowt=m["tile"]), r, -3.0, 62.0, -2.0)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]

    def set(self, on):
        self.root.location = (0, 0, 0) if on else (0, 0, -500)


# ---------------------------------------------------------------- my house
class Haus:
    """The front with the open door, and the kitchen right behind it: I look along +Y. Floor at z = FL. Table, basket, cake, stove, lamp."""
    FL, DX, DH = 0.32, 0.52, 2.06
    TAB = V3((0.18, 2.35, 0.32 + 0.74))

    def __init__(self, m, rng, sc):
        n0 = set(bpy.data.objects)
        F, X_, DH = self.FL, self.DX, self.DH
        e = self.root = H.empty("hs_root", None, (HX, 0, 0))
        o = E.wall("hs_front", -4.2, 4.2, 3.2, [(-X_, X_, F, F + DH), (1.35, 2.25, F + 0.95, F + 1.95), (-2.35, -1.45, F + 0.95, F + 1.95)], m["render"], e, 0.012, 3.0, 0.08, 0.22)
        T = [HA.beam((-4.2, F - 0.08), (4.2, F - 0.08), 0.18, 0.12, 0.0), HA.beam((-4.2, 3.10), (4.2, 3.10), 0.20, 0.14, 0.0), HA.beam((-4.2, F + DH + 0.16), (-X_ - 0.1, F + DH + 0.16), 0.14, 0.11, 0.0), HA.beam((X_ + 0.1, F + DH + 0.16), (4.2, F + DH + 0.16), 0.14, 0.11, 0.0)]
        for x in (-X_ - 0.10, X_ + 0.10, 1.27, 2.33, -1.37, -2.43, 3.3, -3.3):
            T.append(HA.beam((x, F), (x, 3.02), 0.17, 0.12, 0.0))
        T.append(HA.beam((-X_ - 0.15, F + DH + 0.09), (X_ + 0.15, F + DH + 0.09), 0.18, 0.13, 0.0))
        for a, b in (((2.4, F + 0.1), (3.2, F + 0.9)), ((-2.5, F + 0.1), (-3.2, F + 0.9)), ((0.72, F + DH + 0.25), (1.2, 3.0)), ((-0.72, F + DH + 0.25), (-1.2, 3.0))):
            T.append(HA.beam(a, b, 0.12, 0.10, 0.0))
        BZ.boxes("hs_tb", T, m["tb0"], e)
        for x0 in (1.35, -2.35):                                # windows with crossbars, the kitchen light behind
            for k in range(1, 3):
                bx("hs_sp", (x0 + 0.30 * k, 0.12, F + 1.45), (0.022, 0.03, 1.0), m["white_"], e, 0)
            bx("hs_sp", (x0 + 0.45, 0.12, F + 1.45), (0.90, 0.03, 0.022), m["white_"], e, 0)
            bx("hs_sill", (x0 + 0.45, -0.07, F + 0.92), (1.06, 0.20, 0.05), m["sill"], e, 0.01)
        for k in range(2):                                      # two steps of stone
            bx("hs_step", (0, -0.24 - 0.30 * k, F - 0.08 - 0.16 * k), (1.36 + 0.24 * k, 0.60 + 0.0 * k, 0.16), m["sill"], e, 0.018)
        V.grid("hs_gr", 50, 60, lambda u, v: (-6 + 12 * u, -9 + 9.0 * v, 0.018 * V.nz((-6 + 12 * u) * 0.7, (-9 + 9 * v) * 0.7, 1.0)), BZ.cobble("hs_cob")).parent = e
        self.vis = H.empty("hs_vis", e)                         # the other side of the street, for when Mom looks out
        for k, (x, pl, tb) in enumerate(((-8.6, "pl2", "tb0"), (-4.1, "pl0", "tb1"), (0.55, "pl4", "tb0"), (5.1, "pl1", "tb1"))):
            HA.gable(self.vis, m, tr((x + 4.4, -7.4, 0)) @ rot(PI, 4, "Z"), 4.4, 1 + k % 2, pl, tb, 40 + 3 * k, k % 2, ((1, 1),) if k == 1 else ((1, 2),) if k == 3 else (), 5.0)
        self.street = V3((HX, 0, 0)) + SO.lamppost(self.vis, m, (-1.55, -6.2, 0))
        bx("hs_eave", (0, -0.35, 3.34), (8.8, 1.0, 0.10), m["tile"], e, 0.01)
        # the door leaf, opened inwards against the left wall
        self.leaf = H.empty("hs_leaf", e, (-X_ + 0.01, 0.20, F))
        for k in range(5):
            bx("hs_lb", (0.10 + 0.205 * k, 0, DH / 2), (0.202, 0.045, DH - 0.03), m["doorg"], self.leaf, 0.004)
        for z in (0.35, 1.05, 1.75):
            bx("hs_lc", (0.51, 0.032, z), (0.98, 0.022, 0.11), m["doorg"], self.leaf, 0.004)
        lathe("hs_kn", [(0.0, 0.0), (0.020, 0.002), (0.016, 0.018), (0.026, 0.032), (0.022, 0.046), (0.0, 0.050)], m["steel"], self.leaf, (0, 0, 0), 20).matrix_local = tr((0.94, -0.022, 1.02)) @ rot(PI / 2, 4, "X")
        # the kitchen
        Y0, Y1, XA, XB = 0.22, 4.55, -2.15, 2.25
        n = int((XB - XA) / 0.145)
        BZ.boxes("hs_fl", [(tr((XA + (i + 0.5) * (XB - XA) / n, (Y0 - 0.2 + Y1) / 2, F - 0.02)), ((XB - XA) / n - 0.004, Y1 - Y0 + 0.2, 0.04)) for i in range(n)], m["boardk"], e)
        bx("hs_flu", (0, 2.4, F - 0.07), (4.6, 4.6, 0.04), m["dark_"], e, 0)
        E.wall("hs_back", XA, XB, 2.5, [], m["lime"], e, 0.012, 5.0, 0.09).location = (0, Y1, F)
        for s, x in ((1, XA), (-1, XB)):
            o = E.wall("hs_side", 0.0, Y1 - Y0 + 0.02, 2.5, [], m["lime"], e, 0.012, 7.0 + s, 0.09)
            o.matrix_local = tr((x, Y0 if s > 0 else Y1, F)) @ rot(PI / 2 if s > 0 else -PI / 2, 4, "Z") @ Matrix.Scale(1, 4)
        bx("hs_ceil", (0, 2.4, F + 2.46), (4.6, 4.7, 0.05), m["lime"], e, 0)
        for y in (0.9, 2.0, 3.1, 4.1):
            bx("hs_beam", (0, y, F + 2.36), (4.5, 0.15, 0.17), m["tb1"], e, 0.012)
        bx("hs_dado", (0, Y1 - 0.02, F + 0.46), (4.4, 0.035, 0.92), m["doorg"], e, 0.004)
        for i in range(17):
            bx("hs_dl", (XA + 0.13 + 0.262 * i, Y1 - 0.040, F + 0.46), (0.012, 0.010, 0.90), m["dark_"], e, 0)
        # a shelf with jars of apple sauce: somebody makes a lot of it
        for z in (1.30, 1.66):
            bx("hs_sh", (-1.05, Y1 - 0.13, F + z), (1.50, 0.22, 0.026), m["stable"], e, 0.004)
            for i in range(9):
                x = -1.70 + 0.162 * i
                lathe("hs_jar", [(0.0, 0.0), (0.048, 0.0), (0.050, 0.010), (0.050, 0.095), (0.040, 0.112), (0.0, 0.113)], m["custard"], e, (x, Y1 - 0.13, F + z + 0.014), 20)
                lathe("hs_lid", [(0.0, 0.0), (0.045, 0.0), (0.045, 0.014), (0.0, 0.015)], m["knitm"] if i % 3 else m["steel"], e, (x, Y1 - 0.13, F + z + 0.126), 20)
        # the stove in the corner
        s_ = H.empty("hs_stove", e, (1.72, 4.05, F))
        bx("hs_st", (0, 0, 0.42), (0.78, 0.62, 0.84), m["bars"], s_, 0.02)
        bx("hs_std", (0, -0.32, 0.50), (0.34, 0.02, 0.24), m["bars"], s_, 0.01)
        self.glow_, self.stE = V.emit("hs_coal", (1.0, 0.30, 0.05), 2.4)
        for i in range(5):
            bx("hs_sts", (0, -0.333, 0.42 + 0.035 * i), (0.24, 0.004, 0.012), self.glow_, s_, 0)
        lathe("hs_pipe", [(0.06, 0.84), (0.06, 2.5)], m["bars"], s_, (0.20, 0.10, 0), 20)
        lathe("hs_kett", [(0.0, 0.0), (0.10, 0.0), (0.115, 0.05), (0.085, 0.13), (0.03, 0.15), (0.0, 0.17)], m["steel"], s_, (-0.18, 0.0, 0.845), 24)
        # the table
        T_ = self.TAB
        for i in range(5):
            bx("hs_tt", (T_.x, T_.y - 0.34 + 0.17 * i, T_.z - 0.018), (1.62, 0.167, 0.036), m["stable"], e, 0.004)
        bx("hs_ta", (T_.x, T_.y, T_.z - 0.085), (1.40, 0.66, 0.09), m["stable"], e, 0.004)
        for x in (-0.68, 0.68):
            for y in (-0.31, 0.31):
                bx("hs_tl", (T_.x + x, T_.y + y, (F + T_.z) / 2 - 0.03), (0.07, 0.07, T_.z - F - 0.05), m["stable"], e, 0.008)
        self.korb = basket(m, e, (T_.x + 0.50, T_.y + 0.10, T_.z), 0.17)
        lathe("hs_cst", [(0.0, 0.0), (0.150, 0.0), (0.156, 0.008), (0.150, 0.010), (0.0, 0.010)], m["plate_"], e, (T_.x - 0.02, T_.y + 0.08, T_.z), 48)
        self.cake = kuchen(m, e, (T_.x - 0.02, T_.y + 0.08, T_.z + 0.008), 0.135)
        self.cut = kuchen(m, e, (T_.x - 0.02, T_.y + 0.08, T_.z + 0.008), 0.135, -PI / 2 + 0.36, 1.5 * PI - 0.36, "kc")
        # my plate, my slice, my fork
        self.mine = H.empty("hs_mine", e)
        c = V3((T_.x - 0.20, T_.y - 0.24, T_.z))
        lathe("hs_mp", [(0.0, 0.006), (0.050, 0.006), (0.062, 0.011), (0.094, 0.020), (0.096, 0.0205), (0.094, 0.017), (0.062, 0.005), (0.046, 0.0), (0.0, 0.0)], m["plate_"], self.mine, c, 48)
        self.slice = kuchen(m, self.mine, c + V3((0.0, 0.062, 0.006)), 0.135, -PI / 2 - 0.34, -PI / 2 + 0.34, "ks")
        self.plate = c
        self.bulb, self.blE = V.emit("hs_bulb", (1.0, 0.74, 0.42), 7.0)
        L_ = self.lamp = H.empty("hs_lamp", e, (T_.x, T_.y + 0.02, F + 1.78))
        lathe("hs_shade", [(0.024, 0.140), (0.036, 0.132), (0.170, 0.012), (0.176, 0.0), (0.172, 0.0), (0.165, 0.012), (0.032, 0.126), (0.024, 0.132)], m["doorg"], L_, n=48, cap=False)
        lathe("hs_blb", [(0.0, 0.0), (0.022, 0.010), (0.031, 0.034), (0.022, 0.060), (0.012, 0.080), (0.0, 0.082)], self.bulb, L_, (0, 0, 0.030), 20)
        D.tube("hs_cord", [V3((0, 0, 0.14)), V3((0, 0, 0.62))], 0.0035, m["dark_"], L_)
        for x in (T_.x - 0.02,):                                # her chair
            BS.chair(m, e, (x, T_.y + 0.86, F), 0.0, 1.0)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.set(False)

    def set(self, on, cake="whole", door=1.0):
        self.korb.location = (0.66, 2.66, self.TAB.z) if cake == "cut" else (self.TAB.x + 0.50, self.TAB.y + 0.10, self.TAB.z)
        self.root.location = (HX, 0, 0) if on else (HX, 0, -500)
        self.leaf.rotation_euler.z = 1.60 * door
        for q, k in ((self.cake, "whole"), (self.cut, "cut"), (self.mine, "cut")):
            for o in fam(q):
                o.hide_render = k != cake

"""El Silbon: a man stretched to the height of the palms. Ragged trousers and shirt, a wide straw hat with a broken brim, a burlap
sack over one shoulder with something hard and jointed inside. The face stays under the hat. Faces -Y.
    s = Silbon(sc); s.pose(x, y, heading, bend=0..1, head=(nod, turn), stride=-1..1, reach=0..1)"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import detail as D

HIP, SHO, NECK = 2.55, 3.95, 4.12


def _limb(name, pts, rad, mat, parent, n=26, wr=0.012, seed=0, rows=46, flat=1.0):
    """Cloth or skin round a line of points: rad(u) with wrinkles that gather at the joints."""
    f, out = D.bez([Vector(p) for p in pts], rows), []
    for i, p in enumerate(f):
        t = (f[min(i + 1, rows)] - f[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 1, 0.13))).normalized()
        b = t.cross(a)
        u = i / rows
        r = rad(u)
        row = []
        for k in range(n):
            q = 2 * math.pi * k / n
            w = wr * (noise.noise((math.cos(q) * 2.2, math.sin(q) * 2.2 + seed, u * 17)) + 0.6 * noise.noise((math.cos(q) * 5, math.sin(q) * 5 + seed, u * 34)))
            row.append(p + a * math.cos(q) * (r + w) + b * math.sin(q) * (r * flat + w))
        out.append(row)
    return D.loft(name, out, mat, parent)


class Silbon:
    def __init__(self, sc, seed=3):
        rng = random.Random(seed)
        shirt = D.mat("s_shirt", (0.23, 0.205, 0.165), 1.0, (0.115, 0.10, 0.082), 7, 0.7, None)
        trous = D.mat("s_trous", (0.080, 0.070, 0.058), 1.0, (0.040, 0.036, 0.032), 9, 0.7, None)
        skin = D.mat("s_skin", (0.150, 0.110, 0.084), 0.75, (0.085, 0.062, 0.050), 16, 0.35)
        straw = D.mat("s_straw", (0.31, 0.235, 0.115), 0.95, (0.165, 0.125, 0.064), 26, 0.8)
        band = D.mat("s_band", (0.035, 0.022, 0.018), 0.9)
        burlap = D.mat("s_burlap", (0.24, 0.185, 0.115), 1.0, (0.135, 0.105, 0.066), 60, 0.9)
        cord = D.mat("s_cord", (0.15, 0.115, 0.07), 1.0, (0.08, 0.06, 0.04), 30, 0.6)
        E = lambda n, loc, par: self._empty(sc, n, loc, par)    # noqa: E731
        self.root = E("silbon", (0, 0, 0), None)
        self.hips = E("s_hips", (0, 0, HIP), self.root)
        self.torso = E("s_torso", (0, 0, 0.02), self.hips)
        self.neck = E("s_neck", (0, -0.02, NECK - HIP - 0.02), self.torso)
        self.legs, self.arms = [], []
        for s in (-1, 1):
            h = E("s_leg", (s * 0.105, 0, 0.0), self.hips)
            ln = HIP
            _limb("s_trouser", [(0, 0, 0.06), (s * 0.02, -0.015, -0.55), (s * 0.03, -0.05, -1.22), (s * 0.035, 0.0, -1.85), (s * 0.03, 0.02, -2.12)],
                  lambda u: 0.118 - 0.045 * min(1, u * 1.6) + 0.018 * math.exp(-((u - 0.55) / 0.07) ** 2) + 0.022 * max(0, u - 0.8) * 5, trous, h, wr=0.022, seed=s * 3)
            hem = []                                       # torn strips below the knee
            import bmesh
            bm = bmesh.new()
            for _ in range(95):
                q, L = rng.uniform(0, 6.283), rng.uniform(0.05, 0.30)
                p = Vector((s * 0.03 + 0.088 * math.cos(q), 0.02 + 0.088 * math.sin(q), -2.08 + rng.uniform(-0.03, 0.05)))
                d = Vector((math.cos(q) * rng.uniform(-0.1, 0.35), math.sin(q) * rng.uniform(-0.1, 0.35), -1)).normalized() * L
                w = Vector((-math.sin(q), math.cos(q), 0)) * rng.uniform(0.008, 0.022)
                bm.faces.new([bm.verts.new(v) for v in (p - w, p + w, p + d * 0.6 + w * 0.7, p + d, p + d * 0.55 - w * 0.6)])
            D.obj("s_rags", bm, trous, h, shade=False)
            _limb("s_shin", [(s * 0.03, 0.02, -2.0), (s * 0.032, 0.018, -2.25), (s * 0.03, 0.03, -ln + 0.09)], lambda u: 0.043 - 0.010 * u + 0.008 * math.exp(-((u - 0.9) / 0.1) ** 2), skin, h, wr=0.004)
            _limb("s_foot", [(s * 0.03, 0.085, -ln + 0.050), (s * 0.03, -0.02, -ln + 0.065), (s * 0.035, -0.17, -ln + 0.034), (s * 0.038, -0.245, -ln + 0.020)],
                  lambda u: 0.040 * (1 - 0.35 * u) * min(1, (1.02 - u) * 7), skin, h, wr=0.004, flat=0.75)
            for k in range(5):
                x = s * 0.036 + (k - 2) * 0.017
                D.tube("s_toe", [Vector((x, -0.225, -ln + 0.022)), Vector((x * 1.03, -0.275, -ln + 0.022)), Vector((x * 1.05, -0.312 + 0.006 * abs(k - 1), -ln + 0.012))], 0.0092, skin, h)
            self.legs.append(h)
        n, rows = 60, []                                    # a shirt with nobody much inside it
        for i in range(60):
            z = -0.16 + 1.62 * i / 59
            w, d, yc = D.interp([(-0.16, 0.225, 0.165, 0.0), (0.10, 0.185, 0.130, 0.0), (0.45, 0.165, 0.112, 0.012), (0.90, 0.200, 0.128, 0.02), (1.22, 0.232, 0.120, 0.01),
                                 (1.36, 0.225, 0.095, 0.0), (1.43, 0.115, 0.075, -0.01), (1.46, 0.065, 0.060, -0.02)], z)
            row = []
            for k in range(n):
                q = 2 * math.pi * k / n
                f = 0.028 * noise.noise((math.cos(q) * 2.4, math.sin(q) * 2.4, z * 4.2)) + 0.012 * noise.noise((math.cos(q) * 7, math.sin(q) * 7, z * 11)) + (0.02 * math.sin(q * 9) if z < 0.0 else 0)
                row.append((math.cos(q) * (w + f), yc + math.sin(q) * (d + f), z + (0.05 * noise.noise((q * 3, 0, 5)) if i == 0 else 0)))
            rows.append(row)
        D.loft("s_body", rows, shirt, self.torso)
        for k in range(5):
            D.tube("s_button", [Vector((0.006 * (-1) ** k, -0.132 - 0.01 * math.sin(k), 0.25 + 0.21 * k)), Vector((0.006, -0.137 - 0.01 * math.sin(k), 0.25 + 0.21 * k))], 0.011, band, self.torso)
        for s in (-1, 1):
            a = E("s_arm", (s * 0.215, 0.0, SHO - HIP - 0.08), self.torso)
            el = E("s_fore", (s * 0.055, 0.03, -0.92), a)
            _limb("s_sleeve", [(-s * 0.05, 0, 0.06), (s * 0.02, 0.0, -0.16), (s * 0.045, 0.02, -0.55), (s * 0.055, 0.03, -0.95)],
                  lambda u: 0.083 - 0.024 * min(1, u * 2.2) + 0.010 * math.exp(-((u - 1) / 0.08) ** 2), shirt, a, wr=0.018, seed=s * 7)
            _limb("s_cuff", [(0, 0, 0.05), (0, -0.02, -0.30), (0, -0.05, -0.56)], lambda u: 0.056 - 0.006 * u + 0.014 * max(0, u - 0.8) * 5, shirt, el, wr=0.016, seed=s * 9)
            _limb("s_wrist", [(0, -0.04, -0.48), (0, -0.07, -0.80), (0, -0.085, -0.98)], lambda u: 0.029 - 0.006 * u, skin, el, wr=0.003)
            hd = E("s_hand", (0, -0.088, -0.98), el)
            _limb("s_palm", [(0, 0, 0.03), (0, -0.008, -0.08), (0, -0.014, -0.155)], lambda u: 0.030 + 0.018 * math.sin(math.pi * min(1, u * 0.9 + 0.1)), skin, hd, wr=0.003, flat=0.48)
            self.fing = getattr(self, "fing", [])
            for k in range(4):
                x = (k - 1.5) * 0.023
                L = (0.27, 0.31, 0.30, 0.24)[k]
                D.tube("s_finger", [Vector((x, -0.012, -0.135)), Vector((x * 1.35, -0.022, -0.135 - L * 0.40)), Vector((x * 1.5, -0.008 + 0.01 * k, -0.135 - L * 0.74)), Vector((x * 1.45, 0.022, -0.135 - L))], 0.0098, skin, hd)
            D.tube("s_thumb", [Vector((-s * 0.036, -0.008, -0.03)), Vector((-s * 0.075, -0.030, -0.105)), Vector((-s * 0.078, -0.035, -0.205))], 0.0112, skin, hd)
            self.arms.append((a, el, hd))
        # head: a face you only guess at, and the hat
        _limb("s_throat", [(0, 0.035, -0.12), (0, 0.01, 0.02), (0, -0.005, 0.12)], lambda u: 0.052 - 0.008 * u, skin, self.neck, wr=0.004)
        f = D.face_mesh(Vector((0, 0, 0)), skin, self.neck)
        f.name, f.scale, f.location, f.rotation_euler = "s_face", (0.088, 0.108, 0.150), (0, -0.018, 0.215), (0.10, 0, 0)
        self.hat = E("s_hat", (0, -0.005, 0.292), self.neck)
        cr = [(0.0, 0.112, 0.128), (0.05, 0.110, 0.126), (0.13, 0.102, 0.118), (0.185, 0.088, 0.104), (0.20, 0.060, 0.074), (0.188, 0.020, 0.028), (0.186, 0.002, 0.002)]
        D.loft("s_crown", [[(math.cos(q) * a * (1 + 0.03 * math.sin(3 * q)), math.sin(q) * b, z + 0.012 * math.cos(2 * q) * (z > 0.1)) for q in [2 * math.pi * k / 64 for k in range(64)]] for z, a, b in cr], straw, self.hat)
        D.loft("s_hatband", [[(math.cos(q) * a, math.sin(q) * b, z) for q in [2 * math.pi * k / 64 for k in range(64)]] for z, a, b in ((0.006, 0.1155, 0.1315), (0.040, 0.1145, 0.1305))], band, self.hat, cap=False)

        def brim(r, q, top):
            u = max(0.0, (r - 0.11) / 0.42)
            z = 0.004 + 0.050 * math.cos(2 * q) * u ** 1.5 - 0.115 * u ** 2.1 + 0.035 * noise.noise((math.cos(q) * 1.8, math.sin(q) * 1.8, 4)) * u + 0.004 * top
            return z
        rows = []
        for i in range(22):
            u = i / 21
            row = []
            for k in range(150):
                q = 2 * math.pi * k / 150
                edge = 0.53 * (1 + 0.05 * noise.noise((math.cos(q) * 2.2, math.sin(q) * 2.2, 7))) - 0.11 * math.exp(-((q - 2.2) / 0.11) ** 2) - 0.07 * math.exp(-((q - 5.3) / 0.08) ** 2)
                r = 0.108 + (edge - 0.108) * u
                row.append((math.cos(q) * r, math.sin(q) * r * 1.04, brim(r, q, 0) + 0.0022 * math.sin(r * 210)))
            rows.append(row)
        o = D.loft("s_brim", rows, straw, self.hat, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        import bmesh
        bm = bmesh.new()
        for _ in range(520):                               # straws coming loose at the edge
            q = rng.uniform(0, 6.283)
            r = 0.515 - 0.10 * math.exp(-((q - 2.2) / 0.12) ** 2) - 0.06 * math.exp(-((q - 5.3) / 0.09) ** 2)
            p = Vector((math.cos(q) * r, math.sin(q) * r * 1.04, brim(r, q, 0)))
            d = Vector((math.cos(q + rng.gauss(0, 0.6)), math.sin(q + rng.gauss(0, 0.6)), rng.uniform(-0.7, 0.05))).normalized() * rng.uniform(0.02, 0.10)
            w = Vector((-math.sin(q), math.cos(q), 0)) * 0.0016
            bm.faces.new([bm.verts.new(v) for v in (p - w, p + w, p + d)])
        D.obj("s_frayed", bm, straw, self.hat, shade=False)
        # the sack: hangs down his back from the right hand; the things in it push the cloth out
        self.sack = E("s_sack", (-0.17, 0.25, 1.20), self.torso)
        bones = [(rng.uniform(-0.16, 0.16), rng.uniform(-0.12, 0.12), rng.uniform(-0.95, -0.35), rng.uniform(0, 3.14), rng.uniform(-0.6, 0.6), rng.uniform(0.16, 0.34)) for _ in range(15)]
        rows = []
        for i in range(70):
            u = i / 69
            z = 0.10 - 1.18 * u
            w = 0.045 + 0.215 * (1 - math.exp(-((u - 0.06) / 0.20) ** 2)) * (1 if u > 0.06 else 0) * math.sqrt(max(0, 1 - max(0, (u - 0.80) / 0.205) ** 2)) + (0.035 * math.exp(-((u) / 0.05) ** 2))
            row = []
            for k in range(84):
                q = 2 * math.pi * k / 84
                p = Vector((math.cos(q) * w, 0.07 * u + math.sin(q) * w * 0.86, z))
                push = 0.0
                for bx, by, bz, yaw, tl, L in bones:
                    ax = Vector((math.cos(yaw) * math.cos(tl), math.sin(yaw) * math.cos(tl), math.sin(tl)))
                    v = p - Vector((bx, by, bz))
                    a = max(-L, min(L, v.dot(ax)))
                    dist = (v - ax * a).length
                    push = max(push, 0.055 * math.exp(-(dist / 0.050) ** 2), 0.075 * math.exp(-((v - ax * math.copysign(L, a)).length / 0.052) ** 2))
                f = push + 0.012 * noise.noise((math.cos(q) * 5, math.sin(q) * 5, z * 9)) + (0.012 * math.sin(q * 11) * math.exp(-((u - 0.05) / 0.09) ** 2))
                row.append(p + Vector((math.cos(q), math.sin(q), 0)) * f)
            rows.append(row)
        D.loft("s_sackcloth", rows, burlap, self.sack)
        for z in (0.030, 0.046):
            D.tube("s_tie", [Vector((math.cos(q) * 0.058, math.sin(q) * 0.052, z + 0.004 * math.sin(3 * q))) for q in [2 * math.pi * k / 14 for k in range(15)]], 0.0085, cord, self.sack)
        self.pose(0, 0, 0)

    @staticmethod
    def _empty(sc, name, loc, parent):
        e = bpy.data.objects.new(name, None)
        e.location, e.parent = loc, parent
        sc.collection.objects.link(e)
        return e

    def parts(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for o in fam(self.root) if o.type != "EMPTY"]

    def pose(self, x, y, heading, bend=0.0, head=(0.0, 0.0), stride=0.0, reach=0.0, z=0.0, s=1.0, sway=0.0):
        """bend: folds forward at the hips (radians). head: (down, sideways). stride: legs apart. reach: the free arm comes forward."""
        self.root.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Scale(max(s, 1e-4), 4)
        self.hips.location = (0, 0.55 * math.sin(bend) * 0.45, HIP - 0.22 * abs(stride) ** 2)
        self.torso.rotation_euler = (bend, 0, sway)
        self.neck.rotation_euler = (head[0], 0, head[1])
        for e, sg in zip(self.legs, (-1, 1)):
            e.rotation_euler = (-0.36 * stride * sg, 0.03 * sg, 0)
            e.location = (sg * 0.105, 0, 0)
        for (a, el, hd), sg in zip(self.arms, (-1, 1)):
            if sg < 0:                                     # this hand holds the neck of the sack, up at the shoulder
                a.rotation_euler, el.rotation_euler, hd.rotation_euler = (-0.27, 0.10, 0.0), (-2.98, 0.0, 0.0), (-1.30, 0, 0)
            else:
                a.rotation_euler = (-bend * 0.92 - 0.72 * reach, -0.06 - 0.10 * reach, 0)
                el.rotation_euler = (-0.12 - 0.12 * reach, 0, 0)
                hd.rotation_euler = (0.10 - 0.55 * reach, 0, 0)
        self.sack.rotation_euler = (0.05 - 0.10 * bend, 0, 0.0)              # it lies along his back when he folds
        bpy.context.view_layer.update()
        self.eye = self.neck.matrix_world @ Vector((0, -0.12, 0.22))

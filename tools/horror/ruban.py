"""EP42, the ribbon: the wife at thirty and at seventy (one skull, one neck), her green ribbon, grey rooms with winter light, a square in the rain."""
import math
import random

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import barbe as BR
import bengal as B
import birch as BI
import breizh as BZ
import detail as D
import hag as H
import rider as R
import eire as E
import village as V

C, S, PI = math.cos, math.sin, math.pi
tr = Matrix.Translation
FAR = tr((0, -500, -80))
fam, bx, lathe, ease = BR.fam, BR.bx, BR.lathe, BR.ease
EYE = Vector((0.0300, -0.0715, 0.0070))
SKULL = np.array((0, 0.020, 0.030))


def show(obs, on):
    for o in obs:
        o.hide_render = o.hide_viewport = not on


def skin(name, a, b, red, dark, bump=0.10):
    m = D.mat(name, a, 0.52, b, 60, bump)
    nt = m.node_tree
    s = nt.nodes["Principled BSDF"]
    at, sp, m1, m2 = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
    at.layer_name, m1.data_type, m2.data_type = "map", "RGBA", "RGBA"
    src = s.inputs["Base Color"].links[0].from_socket
    nt.links.new(at.outputs["Color"], sp.inputs[0]), nt.links.new(sp.outputs["Green"], m1.inputs["Factor"]), nt.links.new(sp.outputs["Red"], m2.inputs["Factor"])
    nt.links.new(src, m1.inputs["A"]), nt.links.new(m1.outputs["Result"], m2.inputs["A"]), nt.links.new(m2.outputs["Result"], s.inputs["Base Color"])
    m1.inputs["B"].default_value, m2.inputs["B"].default_value = (*red, 1), (*dark, 1)
    s.inputs["Subsurface Weight"].default_value, s.inputs["Subsurface Radius"].default_value = 0.10, (0.006, 0.002, 0.001)
    return m


def strands(name, lines, w, m, par, k=0.55):
    """Flat hairs along lines (n, points, 3) that lie on a head: the width runs along the skin."""
    P = np.asarray(lines, float)
    n, st, _ = P.shape
    t = np.gradient(P, axis=1)
    out = P - SKULL
    sd = np.cross(t, out)
    sd /= np.linalg.norm(sd, axis=2)[..., None] + 1e-9
    ww = (np.broadcast_to(np.asarray(w, float).reshape(-1, 1), (n, st)) * (1 - k * np.linspace(0, 1, st) ** 3))[..., None]
    v = np.concatenate([P - sd * ww, P + sd * ww], 1).reshape(-1, 3)
    b = (np.arange(n) * 2 * st)[:, None]
    j = np.arange(st - 1)[None]
    f = np.stack([b + j, b + j + 1, b + st + j + 1, b + st + j], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = par
    bpy.context.scene.collection.objects.link(o)
    return o


class Head:
    """A sculpted head on a neck that belongs to the body: the skull turns, the neck follows a little, the shoulders stay.
    Everything on the skull hangs from .head. Coordinates are those of the sculpt (metres, between the ears, front -Y)."""
    PIV = Vector((0, 0.022, -0.085))
    WAY = ((0.012, 0.61), (0.35, 0.50), (0.70, 0.29), (1.05, 0.08), (1.40, -0.05), (1.75, -0.06), (2.15, 0.04), (2.60, 0.28))    # the lower edge of the parted hair: (angle from the front, height)

    def __init__(self, name, art, m, sk, par, iris, hair, seed=1, grey=False, man=False):
        self.name, self.man = name, man
        self.eye = Vector((0.0300, -0.0735, 0.0070)) if man else EYE
        self.root = H.empty(name + "_neck", par)
        self.head = H.empty(name + "_head", self.root)
        q, v, me = BI.load(art)
        self.v0 = v
        self.j, self.sm, self.l = (q[k].astype(float) for k in ("j", "sm", "l"))
        me.materials.append(sk)
        c = q["c"].astype(float)
        me.color_attributes.new("map", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).ravel())
        self.me, self.o = me, bpy.data.objects.new(name + "_skin", me)
        self.o.parent = self.root
        bpy.context.scene.collection.objects.link(self.o)
        z, y = v[:, 2], v[:, 1]
        sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
        self.weight = lambda y, z: sm((z + 0.235 - 0.35 * (np.asarray(y) - 0.02)) / 0.150)    # noqa: E731
        self.wt = self.weight(y, z)
        self.tree = BVHTree.FromPolygons(v.tolist(), q["f"].tolist())
        self.eyes = []
        for s in (-1, 1):
            e = H.empty(name + "_eye", self.head, (s * self.eye.x, self.eye.y, self.eye.z))
            for nm, y_, rad, mt in (("b", 0, (0.0131, 0.0138, 0.0134), m["eyew"]), ("i", -0.0104, (0.0068, 0.0044, 0.0068), iris), ("p", -0.0127, (0.0030, 0.0024, 0.0030), m["pupil"])):
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=22, radius=1.0, matrix=tr((0, y_, 0)) @ Matrix.Diagonal((*rad, 1)))
                if nm == "b":                                   # the white does not turn, and it ends under the lids
                    lid = bm.copy()
                    bmesh.ops.delete(bm, geom=[v for v in bm.verts if -v.co.y < v.co.length * C(math.radians(56))], context="VERTS")
                    D.obj(name + "_eye" + nm, bm, mt, self.head).location = e.location
                    bmesh.ops.delete(lid, geom=[v for v in lid.verts if -v.co.y > v.co.length * C(math.radians(50))], context="VERTS")
                    for v in lid.verts:
                        v.co *= 1.012
                    D.obj(name + "_eyel", lid, sk, self.head).location = e.location
                else:
                    D.obj(name + "_eye" + nm, bm, mt, e)
            self.eyes.append(e)
        r = np.random.default_rng(seed)
        self._brows(r, hair, grey), self._lash(m), self._hair(r, hair, grey), self.teeth(m)
        self.set()

    def on(self, d, lift=0.0, c=SKULL):
        """The point on the skin in direction d from the middle of the skull."""
        d = Vector(d).normalized()
        p, n, _, _ = self.tree.ray_cast(Vector(c) + d * 0.4, -d)
        return np.array(p if p is not None else Vector(c) + d * 0.09) + np.array(d) * lift

    def _brows(self, r, m, grey):
        L = []
        for s in (-1, 1):
            for _ in range(330):
                u = r.random()
                x = 0.0115 + 0.0345 * u
                z = 0.0250 + 0.0062 * S(min(1, u * 1.25) * 1.75) - 0.0050 * max(0, u - 0.62) / 0.38 + r.normal() * 0.0011 * (1.25 - u)
                p, _, _, _ = self.tree.ray_cast(Vector((s * x, -0.3, z)), Vector((0, 1, 0)))
                if p is None:
                    continue
                ln = 0.0062 * (1.1 - 0.35 * u)
                dx, dz = s * ln * (0.35 + 0.65 * min(1, u * 3)), ln * (0.75 * (1 - min(1, u * 2.2)) - 0.28 * u)
                q = []
                for k in range(5):
                    w = k / 4
                    a, _, _, _ = self.tree.ray_cast(Vector((s * x + dx * w, -0.3, z + dz * w)), Vector((0, 1, 0)))
                    q.append((a.x, a.y - 0.0004 - 0.0007 * S(PI * w), a.z) if a else q[-1])
                L.append(q)
        strands(self.name + "_brow", L, 0.00030 if not grey else 0.00034, m, self.head, 0.8)

    def _lash(self, m):
        """A dark line on the edge of the upper lid; it goes down with the lid."""
        self.lash = []
        for s in (-1, 1):
            e = H.empty(self.name + "_lash", self.head, (s * self.eye.x, self.eye.y, self.eye.z))
            ls = []
            for k in range(46):
                a = -1.0 + 2.0 * k / 45
                az = math.radians(47) * a
                el = math.radians(20.5 * (1 - abs(a) ** 2.4) + 3.0 * a)
                b = Vector((s * S(az) * C(el), -C(az) * C(el), S(el)))
                ln = 0.0030 + 0.0030 * (0.5 + 0.5 * a)
                ls.append([tuple(b * 0.0161 + Vector((s * 0.35 * ln * a * u, -ln * u * 0.9, ln * 0.55 * u * u))) for u in (0, 0.34, 0.67, 1)])
            E.tubes(self.name + "_lsh", ls, 0.00022, m["lash"], e, 5)
            edge = [tuple(Vector((s * S(math.radians(47) * a) * C(q), -C(math.radians(47) * a) * C(q), S(q))) * 0.0160) for a in np.linspace(-1, 1, 30) for q in (math.radians(20.0 * (1 - abs(a) ** 2.4) + 3.0 * a),)]
            E.tubes(self.name + "_lsh", [edge], 0.00042, m["lash"], e, 6)
            self.lash.append(e)

    def _hair(self, r, m, grey):
        """Pinned up: everything runs back and up to a coil at the back of the crown; the nape is bare but for a few short curls."""
        bun = np.array((0, 0.80, 0.60))
        bun /= np.linalg.norm(bun)
        self.bun = Vector(self.on(bun, 0.012))
        if self.man:                                            # what an old man has left, combed back
            bun = np.array((0, 0.93, -0.36))
            self.bun = Vector(self.on(bun, 0.004))
        front = (lambda az: np.interp(abs(az), (0, 0.5, 1.0, 1.35, 1.62, 1.9, 2.4, 3.15), (1.25, 1.10, 0.60, 0.26, 0.02, -0.16, -0.40, -0.46))) if self.man else lambda az: np.interp(abs(az), (0, 0.5, 1.0, 1.35, 1.62, 1.9, 2.4, 3.15), (0.62, 0.60, 0.46, 0.20, -0.02, -0.18, -0.44, -0.52))    # noqa: E731
        n, st = 9000, 22
        L, W_, wing = [], [], []
        locks = r.uniform(-PI, PI, 190)
        for _ in range(n):
            az = locks[r.integers(190)] + r.normal() * 0.030
            az = (az + PI) % (2 * PI) - PI
            lo = front(az)
            if not self.man and abs(az) < 1.62:                 # the front is parted, below
                continue
            el = lo + (1.35 - lo) * (r.random() ** 2.2) * 0.9
            d0 = np.array((S(az) * C(el), -C(az) * C(el), S(el)))
            ph = math.acos(np.clip(d0 @ bun, -1, 1))
            if ph < 0.22:
                continue
            h = r.random()
            pts = []
            for j in range(st):
                u = j / (st - 1) * (1 - 0.10 / ph)
                d = (d0 * S((1 - u) * ph) + bun * S(u * ph)) / S(ph)
                lift = 0.0012 + (0.0065 + 0.0050 * h) * S(PI * min(1, u * 1.15)) ** 0.7 + 0.0016 * S(az * 38) * S(PI * u)
                pts.append((d, lift))
            L.append(pts), W_.append(r.uniform(0.00045, 0.00080))
        if not self.man:                                        # parted in the middle, two smooth wings over the temples and the tops of the ears
            unit = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
            lk = np.sort(r.uniform(0, 1, 30)) ** 0.75
            up = r.uniform(-0.0006, 0.0014, 30) if grey else r.uniform(-0.0012, 0.0026, 30)
            way = np.array([unit(q_, e_) for q_, e_ in self.WAY] + [bun])
            v = np.linspace(0, 1, st)
            q_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
            F_ = soft(np.stack([np.interp(v * 0.93, q_ / q_[-1], way[:, i]) for i in range(3)], 1), 5, 2)
            K_ = unit(0.012, 1.50) * (1 - v * 0.91)[:, None] + bun * (v * 0.91)[:, None]
            for k in range(7600):
                s, h = (1 if k % 2 else -1), r.random()
                j_ = r.integers(30)
                q = float(np.clip(lk[j_] + r.normal() * 0.011 + 0.03 * (r.random() < 0.05) * r.normal(), 0, 1.03))
                wob = 0.010 * r.normal() * np.sin(v * r.uniform(3, 9) + 6 * r.random())
                D_ = (K_ * (1 - q) + F_ * q + np.stack([0 * v, 0 * v, wob], 1)) * (s, 1, 1)
                low = 1 - 0.72 * float(np.clip((q - 0.80) / 0.20, 0, 1))
                D_ /= np.linalg.norm(D_, axis=1)[:, None]
                wing.append(len(L))
                L.append([(d, 0.0010 + ((0.0036 + 0.0050 * h) * low + up[j_]) * S(PI * min(1, (u + 0.03) * 1.1)) ** 0.6) for d, u in zip(D_, v)]), W_.append(r.uniform(0.00045, 0.00080))
            edge = np.array([[math.atan2(d[0], -d[1]), math.asin(d[2] / np.linalg.norm(d))] for d in F_[:17]])
        # rays once per direction on a coarse table: the skull is smooth
        A_, B_ = np.linspace(-PI, PI, 121), np.linspace(-0.95, PI / 2, 61)
        tab = np.array([[np.linalg.norm(self.on((S(a) * C(b), -C(a) * C(b), S(b))) - SKULL) for b in B_] for a in A_])
        full = tab.copy()
        for _ in range(3):                                      # the wings lie over the tops of the ears
            full = np.maximum(full, (np.roll(full, 1, 0) + np.roll(full, -1, 0) + np.roll(full, 2, 0) + np.roll(full, -2, 0)) / 4)
        for i in range(121):                                    # not over the ears: the hair runs past them
            if 1.35 < abs(A_[i]) < 1.95:
                tab[i] = np.minimum(tab[i], np.interp(B_, (-0.95, 0.4), (0.074, 0.090)))
        dd = np.array([[p[0] for p in q] for q in L])
        lf = np.array([[p[1] for p in q] for q in L])
        az, el = np.arctan2(dd[..., 0], -dd[..., 1]), np.arcsin(np.clip(dd[..., 2] / np.linalg.norm(dd, axis=2), -1, 1))
        fa, fb = (az + PI) / (2 * PI) * 120, (np.clip(el, -0.95, PI / 2) + 0.95) / (PI / 2 + 0.95) * 60
        ia, ib = np.clip(fa.astype(int), 0, 119), np.clip(fb.astype(int), 0, 59)
        ta, tb = fa - ia, fb - ib
        pick = lambda T_: T_[ia, ib] * (1 - ta) * (1 - tb) + T_[ia + 1, ib] * ta * (1 - tb) + T_[ia, ib + 1] * (1 - ta) * tb + T_[ia + 1, ib + 1] * ta * tb    # noqa: E731
        rad = pick(tab)
        if wing:
            rad[wing] = pick(full)[wing]
        P = SKULL + dd / np.linalg.norm(dd, axis=2)[..., None] * (rad + lf)[..., None]
        self.hair = [strands(self.name + "_hair", P, W_, m, self.head)]
        # what lies under the strands
        rows = []
        for i in range(97):
            a = -PI + 2 * PI * i / 96
            lo = front(a) + 0.03 if self.man or abs(a) > 1.70 else max(front(a) + 0.03, float(np.interp(abs(a), edge[:, 0], edge[:, 1])) + 0.07)
            row = []
            for j in range(30):
                b = lo + (PI / 2 - lo) * j / 29
                rr = np.interp(b, B_, tab[int(round((a + PI) / (2 * PI) * 120))])
                row.append(tuple(SKULL + np.array((S(a) * C(b), -C(a) * C(b), S(b))) * (rr + 0.0012 + 0.0040 * min(1, j / 6))))
            rows.append(row)
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))
        if self.man:
            return
        # the coil: a thick rope wound twice, pinned
        q = Vector(bun).to_track_quat("Z", "Y").to_matrix().to_4x4()
        F = tr(self.bun) @ q
        L, W_ = [], []
        for _ in range(3600):
            a0, tw = r.uniform(0, 2 * PI), r.uniform(0, 2 * PI)
            ring = r.random() < 0.40
            R0, rt, zz = (0.0165, 0.0135, 0.030) if ring else (0.0330, 0.0165, 0.014)
            pts = []
            for j in range(20):
                a = a0 + 2.1 * j / 19
                b = tw + 1.5 * j / 19 * (1 if ring else -1) + 0.25 * S(a * 3)
                rr = rt * (0.96 + 0.07 * S(b * 9))
                pts.append(tuple(F @ Vector((C(a) * (R0 + rr * C(b)), S(a) * (R0 + rr * C(b)), zz + rr * S(b)))))
            L.append(pts), W_.append(r.uniform(0.0004, 0.0007))
        self.hair.append(strands(self.name + "_coil", L, W_, m, self.head))
        for R0, rt, zz in ((0.0165, 0.0128, 0.030), (0.0330, 0.0156, 0.014)):
            self.hair.append(D.loft(self.name + "_core", [[tuple(F @ Vector((C(a) * (R0 + rt * C(b)), S(a) * (R0 + rt * C(b)), zz + rt * S(b)))) for b in np.linspace(0, 2 * PI, 17)[:-1]] for a in np.linspace(0, 2 * PI, 41)], m, self.head, cap=False))
        # short curls that got away: at the nape and before the ears
        L = []
        for i_ in range(150):
            if i_ >= 90:                                        # from under the wings, over the temples
                a = r.choice((-1, 1)) * r.uniform(0.85, 1.35)
                d = np.array((S(a), -C(a), float(np.interp(abs(a), (0.70, 1.05, 1.40), (0.29, 0.08, -0.05))) + 0.05))
                ln, cu, si = r.uniform(0.012, 0.050), r.uniform(2, 5), math.copysign(1, a)
            elif r.random() < 0.62:
                a = PI + r.uniform(-0.85, 0.85)
                d = np.array((S(a) * C(-0.50), -C(a) * C(-0.50), S(-0.50 + r.uniform(-0.03, 0.05))))
                ln, cu, si = r.uniform(0.014, 0.036), r.uniform(2, 5), r.choice((-1, 1))
            else:
                a = r.choice((-1, 1)) * r.uniform(1.28, 1.46)
                d = np.array((S(a), -C(a), r.uniform(0.02, 0.22)))
                ln, cu, si = r.uniform(0.020, 0.046), r.uniform(2, 4), r.choice((-1, 1))
            p0 = Vector(self.on(d, 0.0010))
            pts = []
            for j in range(14):
                u = j / 13
                p = p0 + Vector((si * 0.0045 * S(cu * u * 1.6) * u ** 0.5, 0.0, -ln * u))
                a_, n_, _, _ = self.tree.find_nearest(p)
                pts.append(tuple(a_ + n_ * (0.0008 + 0.0022 * S(PI * u) + 0.0016 * u) if n_ else p))
            L.append(pts)
        self.wisps = E.tubes(self.name + "_wisp", L, 0.00020, m, self.head, 4)

    def teeth(self, m):
        """The upper row, behind the lip."""
        zt, y0 = (-0.0745, -0.0885) if self.man else (-0.0652, -0.0850)
        X = np.linspace(-0.0225, 0.0225, 91)
        E_ = np.array((0.0, 0.0043, 0.0078, 0.0112, 0.0143, 0.0172, 0.0200, 0.0226))
        gap = np.min(np.abs(np.abs(X)[:, None] - E_[None]), axis=1)
        rows = []
        for u in np.linspace(0, 1, 9):
            yy = y0 + 0.020 * (np.abs(X) / 0.0225) ** 2.2 + 0.0010 * np.exp(-(gap / 0.0004) ** 2) + 0.0012 * u ** 2 + 0.0008 * (1 - u) ** 4
            zz = zt + 0.0125 * u + (0.0007 * np.exp(-(gap / 0.0006) ** 2) + 0.0010 * (np.abs(X) > 0.0078) * (np.abs(X) < 0.0112) * 0) * (1 - u) ** 3 + 0.0016 * (np.abs(X) / 0.0225) ** 2 * (1 - u)
            rows.append([(float(x), float(y), float(z)) for x, y, z in zip(X, yy, zz)])
        return D.loft(self.name + "_teeth", rows, m["teeth"], self.head, cap=False, closed=False)

    def matrix(self, w):
        """How a point of weight w moves with the head: used for the skin, the ribbon and fingers on the neck."""
        q = Matrix.Identity(3).to_quaternion().slerp(self.rot, w)
        return tr(self.PIV) @ q.to_matrix().to_4x4() @ tr(-self.PIV)

    def move(self, v, w):
        """Points of the sculpt with their weights, after the head has turned."""
        ax, an = self.rot.to_axis_angle()
        if abs(an) < 1e-5:
            return v
        k, p = np.array(ax), v - np.array(self.PIV)             # Rodrigues, a different angle for every point
        t = an * w
        c, s_ = np.cos(t)[:, None], np.sin(t)[:, None]
        return p * c + np.cross(k, p) * s_ + k * (p @ k)[:, None] * (1 - c) + np.array(self.PIV)

    def set(self, yaw=0.0, nod=0.0, tilt=0.0, gaze=(0, 0), lids=1.0, jaw=0.0, smile=0.0):
        """yaw + to her left, nod + down (radians); lids 1 open, 0 shut; jaw 0..1."""
        self.rot = (Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(nod, 3, "X") @ Matrix.Rotation(tilt, 3, "Y")).to_quaternion()
        self.head.matrix_local = self.matrix(1.0)
        v = self.v0.copy()
        if smile:
            v += self.sm * smile
        if 1:                                                   # at rest the jaw closes the slit between the lips
            a = (0.20 * jaw - 0.016) * self.j
            y, z = v[:, 1] + 0.004, v[:, 2] + 0.020
            v[:, 1], v[:, 2] = y * np.cos(a) - z * np.sin(a) - 0.004, y * np.sin(a) + z * np.cos(a) - 0.020
        sh = 1 - lids + 0.010 * gaze[1]
        for s in (-1, 1):
            k = np.where((v[:, 0] * s > 0) & (self.l > 0.001))[0]
            a = math.radians(47) * sh * self.l[k]
            y, z = v[k, 1] - self.eye.y, v[k, 2] - self.eye.z
            v[k, 1], v[k, 2] = y * np.cos(a) - z * np.sin(a) + self.eye.y, y * np.sin(a) + z * np.cos(a) + self.eye.z
        for e, l_ in zip(self.eyes, self.lash):
            e.rotation_euler = (math.radians(-gaze[1]), 0, math.radians(gaze[0]))
            l_.rotation_euler.x = math.radians(47) * sh
        v = self.move(v, self.wt)
        self.now = v
        self.me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.me.update()


# ---------------------------------------------------------------- the ribbon
WD = 0.0135


class Strip:
    """A piece of ribbon: set(A, B) gives both edges, n points each."""

    def __init__(self, name, n, m, par=None):
        self.n = n
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, -90)] * (n * 4), [], [(4 * j + i, 4 * j + i + 1, 4 * j + i + 5, 4 * j + i + 4) for j in range(n - 1) for i in range(3)])
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(m)
        self.me, self.o = me, bpy.data.objects.new(name, me)
        self.o.parent = par
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.0005
        bpy.context.scene.collection.objects.link(self.o)

    def set(self, A=None, B=None):
        show([self.o], A is not None)
        if A is None:
            return
        A, B = np.asarray(A, float), np.asarray(B, float)
        if len(A) != self.n:
            u, q = np.linspace(0, 1, self.n), np.linspace(0, 1, len(A))
            A, B = (np.stack([np.interp(u, q, X[:, k]) for k in range(3)], 1) for X in (A, B))
        w = np.array((0, 0.33, 0.67, 1.0))[None, :, None]
        self.me.vertices.foreach_set("co", (A[:, None] * (1 - w) + B[:, None] * w).astype(np.float32).ravel())
        self.me.update()


def rails(P, W, w=WD):
    P, W = np.asarray(P, float), np.asarray(W, float)
    W = np.broadcast_to(W, P.shape)
    W = W / (np.linalg.norm(W, axis=1)[:, None] + 1e-9) * w / 2
    return P - W, P + W


def soft(V_, k=5, times=2):
    """Smooth a row of vectors (the ends stay)."""
    V_ = np.array(V_, float)
    for _ in range(times):
        q = np.pad(V_, ((k // 2, k // 2), (0, 0)), "edge")
        V_[1:-1] = np.stack([np.convolve(q[:, i], np.ones(k) / k, "valid") for i in range(3)], 1)[1:-1]
    return V_


class Ribbon:
    """Tied round the neck of a Head, the bow at the nape. tied(u): 0 a bow, 1 the bow is gone (the end is in somebody's hand at `to`, sculpt coordinates).
    slip(s, to): untied, s metres of it have gone round the neck towards the hand."""
    N = 132

    def __init__(self, h, m, name="u_rib", zb=-0.140, zf=-0.153):
        self.h = h
        th = PI / 2 + np.linspace(0.0, 2 * PI, self.N)          # from the nape round her left side and back
        zz = zb + (zf - zb) * (0.5 - 0.5 * np.sin(th))
        self.A, self.B = (np.array([self._out(a, z + q * WD / 2) for a, z in zip(th, zz)]) for q in (-1, 1))
        self.A, self.B = soft(self.A, 5, 1), soft(self.B, 5, 1)
        self.wa, self.wb = (h.weight(q[:, 1], q[:, 2]) for q in (self.A, self.B))
        mid = (self.A + self.B) / 2
        self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
        self.len = self.s[-1]
        self.nape = mid[0]
        self.ring = Strip(name + "_ring", self.N, m, h.root)
        self.path = Strip(name + "_path", 200, m, h.root)
        self.loops = [Strip(name + "_loop", 40, m, h.root) for _ in range(2)]
        self.tails = [Strip(name + "_tail", 40, m, h.root) for _ in range(2)]
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0)
        for v in bm.verts:
            x, y, z = v.co
            v.co = Vector((math.copysign(abs(x) ** 0.7, x) * 0.0062, y * 0.0050, math.copysign(abs(z) ** 0.6, z) * 0.0072)) * (1 + 0.05 * S(x * 9))
        self.knot = D.obj(name + "_knot", bm, m, h.root)
        self.parts = [q.o for q in (self.ring, self.path, *self.loops, *self.tails)] + [self.knot]
        self.back = lambda x, z: self._behind(x, z)

    def _out(self, a, z, lift=0.0010):
        d = Vector((C(a), S(a), 0))
        c = Vector((0, 0.030, z))
        p, _, _, _ = self.h.tree.ray_cast(c + d * 0.4, -d)
        return tuple(p + d * lift)

    def _behind(self, x, z):
        p, _, _, _ = self.h.tree.ray_cast(Vector((x, 0.4, z)), Vector((0, -1, 0)))
        return p.y if p else 0.05

    def _mv(self, P):
        P = np.asarray(P, float)
        return self.h.move(P, self.h.weight(P[:, 1], P[:, 2]))

    def none(self):
        show(self.parts, False)

    def _tail(self, s, ln, t=0.0):
        z0 = self.nape[2]
        P, W = [], []
        for u in np.linspace(0, 1, 26):
            z = z0 - 0.002 - ln * u
            x = s * (0.004 + 0.016 * u ** 1.4 + 0.002 * S(1.7 * t + 3 * u + s))
            P.append((x, max(self._behind(x, z) + 0.0030, self.nape[1] + 0.004 - 0.002 * u) + 0.004 * S(PI * u), z)), W.append((1.0, 0.10 * s, 0.22 * s))
        return P, W

    def line(self, a, to, n=60, sag=0.02, w0=(0, 0, 1)):
        """From a on the neck to a hand."""
        a, to = np.array(a, float), np.array(to, float)
        u = np.linspace(0, 1, n)[:, None]
        P = a * (1 - u) + to * u - np.array((0, 0, sag)) * (4 * u * (1 - u))
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        w1 = np.cross(d, (0.12, 1.0, 0.0))                       # flat side to whoever stands behind her
        w1 = w1 / (np.linalg.norm(w1, axis=1)[:, None] + 1e-9) * (1 if (w1[0] * w0).sum() > 0 else -1)
        W = np.array(w0, float) * (1 - np.clip(u * 3, 0, 1)) + w1 * np.clip(u * 3, 0, 1)
        W = W - d * (W * d).sum(1)[:, None]
        return P, W

    def tied(self, u=0.0, to=None, t=0.0, size=1.0):
        self.none()
        A, B = self.h.move(self.A, self.wa), self.h.move(self.B, self.wb)
        self.ring.set(A, B)
        n0 = self.nape
        k = max(0.0, 1 - u)
        for s, lp in zip((-1, 1), self.loops):
            kk = k if s == 1 else max(0.0, 1 - max(0, u - 0.25) / 0.75)
            if kk < 0.04:
                lp.set()
                continue
            q = np.linspace(0, 1, 40)
            L = 0.040 * kk * size
            x = s * L * (0.5 - 0.5 * np.cos(2 * PI * q)) ** 0.85
            y = n0[1] + 0.0035 + (0.013 * np.sin(PI * q) + 0.0075 * np.sin(2 * PI * q)) * (0.4 + 0.6 * kk)
            z = n0[2] + 0.001 - 0.013 * (np.abs(x) / 0.040) ** 1.6 + 0.0008 * np.sin(1.3 * t + s)
            ww = WD * (0.50 + 0.50 * np.clip(np.sin(PI * q) * 1.5, 0, 1))
            W = np.stack([0 * q - 0.12 * s, 0 * q - 0.18, 0 * q + 1.0], 1)
            W = W / np.linalg.norm(W, axis=1)[:, None] * ww[:, None] / 2
            P = np.stack([x, y, z], 1)
            lp.set(self._mv(P - W), self._mv(P + W))
        P, W = self._tail(-1, 0.066 * size, t)
        self.tails[0].set(*(self._mv(q) for q in rails(P, W)))
        if to is None:
            P, W = self._tail(1, 0.060 * size, t)
            self.tails[1].set(*(self._mv(q) for q in rails(P, W)))
        else:
            a = self._mv([(n0[0] + 0.003, n0[1] + 0.005, n0[2] - 0.002)])[0]
            P, W = self.line(a, to, 60, 0.018 * k + 0.004)
            self.tails[1].set(*rails(P, W))
        show([self.knot], k > 0.02)
        self.knot.matrix_local = tr(self._mv([(0, n0[1] + 0.0045, n0[2])])[0]) @ Matrix.Diagonal((0.55 + 0.45 * k, 0.75 + 0.25 * k, 0.70 + 0.30 * k, 1))

    def slip(self, s, to, t=0.0, tail=0.066):
        """The ribbon follows its own way round the neck to the hand; what has left the neck is not drawn behind the hand."""
        self.none()
        A, B = self.h.move(self.A, self.wa), self.h.move(self.B, self.wb)
        c = np.array((0, 0.03, 0))
        loose = 0.0015 + 0.004 * min(1, s / 0.05)
        o = (A + B) / 2 - c
        o[:, 2] = 0
        o = o / np.linalg.norm(o, axis=1)[:, None] * loose
        A, B = A + o, B + o
        PH, WH = self._tail(-1, tail, t)
        a, b = rails(PH[::-1], WH[::-1])
        a, b = self._mv(a), self._mv(b)
        PL, WL = self.line((A[-1] + B[-1]) / 2 + np.array((0.0, 0.003, 0)), to, 60, 0.006, tuple(B[-1] - A[-1]))
        l0, l1 = rails(PL, WL)
        EA, EB = np.concatenate([b, A[2:-2], l0]), np.concatenate([a, B[2:-2], l1])
        M = soft((EA + EB) / 2, 5, 1)
        H_ = soft((EB - EA) / 2, 9, 2)
        H_ = H_ / np.linalg.norm(H_, axis=1)[:, None] * WD / 2
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))])
        if s > q[-1] - 0.02:
            return
        u = np.linspace(s, q[-1], 200)
        M, H_ = (np.stack([np.interp(u, q, X[:, k]) for k in range(3)], 1) for X in (M, H_))
        self.path.set(M - H_, M + H_)


def satin(name, col):
    m = D.mat(name, col, 0.34, tuple(0.72 * c for c in col), 700, 0.05)
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Sheen Weight"].default_value, b["Sheen Roughness"].default_value = 0.35, 0.4
    return m


def faces():
    """What the two heads need."""
    m = dict(sky=skin("u_sky", (0.640, 0.455, 0.365), (0.585, 0.400, 0.315), (0.470, 0.165, 0.150), (0.150, 0.060, 0.045)),
             skold=skin("u_sko", (0.600, 0.445, 0.365), (0.525, 0.370, 0.295), (0.440, 0.165, 0.150), (0.140, 0.065, 0.050), 0.16),
             eyew=D.mat("u_eyew", (0.66, 0.63, 0.58), 0.10, (0.60, 0.55, 0.50), 60), pupil=D.mat("u_pupil", (0.002, 0.002, 0.002), 0.06),
             iris=D.mat("u_iris", (0.105, 0.120, 0.090), 0.10, (0.050, 0.062, 0.048), 900), lash=D.mat("u_lash", (0.012, 0.008, 0.007), 0.5),
             teeth=D.mat("u_teeth", (0.560, 0.510, 0.420), 0.30, (0.500, 0.450, 0.360), 200), rib=satin("u_rib", (0.012, 0.150, 0.070)), brown=D.mat("u_brown", (0.090, 0.045, 0.022), 0.36, (0.045, 0.022, 0.011), 90), white=D.mat("u_white", (0.440, 0.435, 0.420), 0.40, (0.370, 0.365, 0.355), 900))
    return m


# ---------------------------------------------------------------- the two of them
HC = Vector((0, -0.030, 1.510))                                 # her head above the floor


def mats():
    m = faces()
    cloth = lambda n, a, b, sc=640, bu=0.12: D.mat(n, a, 0.92, b, sc, bu)    # noqa: E731
    m.update(black=cloth("u_black", (0.020, 0.020, 0.024), (0.012, 0.012, 0.015)), grey=cloth("u_grey", (0.135, 0.140, 0.150), (0.100, 0.104, 0.112)), ivory=cloth("u_ivory", (0.560, 0.530, 0.470), (0.490, 0.460, 0.400)),
             night=cloth("u_night", (0.420, 0.415, 0.400), (0.350, 0.345, 0.330)), knit=D.mat("u_knit", (0.120, 0.112, 0.120), 0.98, (0.088, 0.082, 0.089), 420, 0.35),
             linen=cloth("u_linen", (0.600, 0.585, 0.545), (0.530, 0.515, 0.480), 60, 0.35), coat=cloth("u_coat", (0.045, 0.040, 0.042), (0.028, 0.025, 0.027), 90, 0.3),
             nail=D.mat("u_nail", (0.56, 0.38, 0.32), 0.30, (0.50, 0.33, 0.27), 30), shoe=D.mat("u_shoe", (0.02, 0.016, 0.014), 0.4), cut=D.mat("u_cut", (0.012, 0.010, 0.010), 0.7),
             wall=D.mat("u_wall", (0.480, 0.498, 0.492), 0.94, (0.435, 0.452, 0.448), 3, 0.10), pale=D.mat("u_pale", (0.640, 0.650, 0.632), 0.94, (0.615, 0.625, 0.610), 5, 0.08),
             white=D.mat("u_white", (0.440, 0.435, 0.420), 0.40, (0.370, 0.365, 0.355), 900), paint=D.mat("u_paint", (0.760, 0.760, 0.730), 0.55, (0.700, 0.700, 0.672), 4, 0.08),
             floor=U_wood("u_floor", (0.260, 0.224, 0.186), (0.150, 0.128, 0.106)), mah=U_wood("u_mah", (0.120, 0.050, 0.028), (0.055, 0.022, 0.013)), oak=D.mat("u_brass0", (0.36, 0.25, 0.10), 0.4),
             brass=BI._metal(D.mat("u_brass", (0.420, 0.300, 0.130), 0.34, (0.300, 0.205, 0.085), 90), 0.9), steel=BI._metal(D.mat("u_steel", (0.50, 0.50, 0.51), 0.28, (0.40, 0.40, 0.41), 60), 0.95),
             out=V.emit("u_out", (0.72, 0.80, 0.90), 1.0)[0], stone=D.mat("u_stone", (0.170, 0.175, 0.185), 0.6, (0.110, 0.115, 0.125), 3, 0.5), roof=D.mat("u_roof", (0.060, 0.066, 0.078), 0.6, (0.040, 0.044, 0.054), 4, 0.4),
             sil=D.mat("u_sil", (0.030, 0.032, 0.038), 0.95, (0.020, 0.021, 0.026), 20), pillow=cloth("u_pillow", (0.600, 0.595, 0.580), (0.540, 0.535, 0.520), 40, 0.5), quilt=cloth("u_quilt", (0.200, 0.215, 0.240), (0.150, 0.162, 0.182), 26, 0.8),
             bloom=D.mat("u_bloom", (0.74, 0.70, 0.66), 0.6, (0.66, 0.58, 0.56), 40))
    return m


def U_wood(name, a, b):
    import umi as U
    return U._wood(name, a, b, "x", 1.0, 0.4)


def _loop(e):
    """All points of the open edge that e belongs to."""
    seen, go = {e.verts[0]}, [e.verts[0]]
    while go:
        v = go.pop()
        for k in v.link_edges:
            if k.is_boundary:
                w = k.other_vert(v)
                if w not in seen:
                    seen.add(w), go.append(w)
    return seen


class Lady:
    """The wife. Local origin on the floor, she faces -Y. dressed("black"|"grey"|"ivory"|"night")."""
    TAB = [(0.0, 0.350, 0.335, 0.030, 0.030), (0.35, 0.295, 0.275, 0.022, 0.024), (0.75, 0.214, 0.186, 0.012, 0.014), (1.00, 0.160, 0.130, 0.004, 0.007), (1.095, 0.128, 0.102, 0.000, 0.003), (1.120, 0.126, 0.100, 0.000, 0.0006), (1.135, 0.129, 0.103, -0.002, 0.0006),
           (1.175, 0.140, 0.118, -0.008, 0.001), (1.215, 0.146, 0.114, -0.008, 0.0), (1.26, 0.146, 0.098, -0.002, 0.0), (1.30, 0.125, 0.086, 0.004, 0.0), (1.325, 0.096, 0.078, 0.010, 0.0)]

    def __init__(self, name, m, old=False, dress="black"):
        self.name, self.m, self.old = name, m, old
        sk = m["skold" if old else "sky"]
        tmp = D.mat(name + "_tmp", (0.5, 0.36, 0.28), 0.5, (0.45, 0.32, 0.25), 30)
        mm = dict(m, dress=m[dress], knit=m[dress], skin=tmp, old=tmp, hair=m["brown"], coral=m["cut"], gold=m["brass"], red=m["cut"], zari=m["brass"])
        g = self.g = R.Girl(mm, name, False, old, {}, 5)
        gone = [o for o in fam(g.head) if o is not g.head] + [g.dress, g.collar, *g.cardi] + [o for lg in g.legs for o in fam(lg) if o is not lg]
        for o in {q.name: q for q in gone}.values():
            bpy.data.objects.remove(o)
        g.cardi = []
        for o in fam(g.root):
            for i in range(len(getattr(o.data, "materials", ()))):
                if o.data.materials[i] and o.data.materials[i].name.startswith(tmp.name):
                    o.data.materials[i] = sk
        for o in g.short:                                       # the puffs are closed at the top
            bm = bmesh.new()
            bm.from_mesh(o.data)
            ed_ = [e for e in bm.edges if e.is_boundary]
            top = sorted({tuple(sorted(v.index for v in _loop(e))) for e in ed_}, key=lambda q: -np.mean([(o.matrix_world @ bm.verts[i].co).z for i in q]) if (bm.verts.ensure_lookup_table() or True) else 0)
            if top:
                q = set(top[0])
                bmesh.ops.holes_fill(bm, edges=[e for e in ed_ if e.verts[0].index in q])
            bm.to_mesh(o.data)
            bm.free()
        self.root = g.root
        self.body = H.empty(name + "_hc", g.root, HC)
        self.h = Head(name, "ladyold" if old else "lady", m, sk, self.body, m["iris"], m["white" if old else "brown"], 3, old)
        self.rib = Ribbon(self.h, m["rib"], name + "_rib")
        rows, K = [], 132
        lo = self.h.v0[:, 2].min() + HC.z + 0.004
        for z in np.concatenate([np.linspace(0.0, 1.09, 34), np.linspace(1.105, 1.322, 26)]):
            w, d, yc, fo = D.interp(self.TAB, z)
            row = []
            for i in range(K):
                a = 2 * PI * i / K
                top = max(0.0, (z - 1.24) / 0.082)
                zz = z - top * (0.036 * max(0, S(a)) ** 1.5 + 0.026 * max(0, -S(a)) ** 1.5)      # low at the nape and in front
                f = fo * (S(a * 17 + 2.2 * noise.noise((C(a), S(a), z * 1.3))) + 0.7 * noise.noise((C(a) * 3, S(a) * 3, z * 1.5)))
                x, y = C(a) * (w + f), yc + S(a) * (d + f)
                if zz > lo:
                    o, dr = Vector((0, 0.030, zz - HC.z)), Vector((x, y - HC.y - 0.030, 0)).normalized()
                    p, _, _, _ = self.h.tree.ray_cast(o + dr * 0.4, -dr)
                    if p is not None:
                        r0, r1 = math.hypot(x, y - HC.y - 0.030), (p - o).length + 0.0050 + 0.003 * (1 - top)
                        if r1 > r0:
                            x, y = dr.x * r1, dr.y * r1 + HC.y + 0.030
                row.append((x, y, zz))
            rows.append(row)
        self.skirt = D.loft(name + "_dress", rows, m[dress], g.root, cap=False)
        self.skirt.modifiers.new("t", "SOLIDIFY").thickness = 0.0035
        E.tubes(name + "_hem", [[tuple(Vector(p) + Vector((0, 0, 0.001))) for p in rows[-1] + rows[-1][:1]]], 0.0034, m[dress], g.root, 8)
        band_ = [[(C(a) * w, yc + S(a) * d, z) for a in [2 * PI * i / 100 for i in range(100)]] for z, w, d, yc in ((1.098, 0.1295, 0.1035, 0.0), (1.100, 0.1315, 0.1055, 0.0), (1.124, 0.1310, 0.1050, -0.001), (1.126, 0.1290, 0.1030, -0.001))]
        D.loft(name + "_hemb", band_, m[dress], g.root, cap=False)
        self.cloth = [self.skirt, *g.long, *g.short] + [o for o in fam(g.root) if o.name.startswith(name + "_hem")]
        self.shawl = None
        if False:
            rs = []
            for j in range(40):
                u = j / 39
                row = []
                for i in range(181):
                    a = -PI / 2 + (0.66 - 0.40 * u) + (2 * PI - 2 * (0.66 - 0.40 * u)) * i / 180
                    z = 1.300 - 0.022 * max(0, S(a)) - (0.300 + 0.10 * max(0, S(a)) ** 2) * u
                    w, d, yc, _ = D.interp(self.TAB, z)
                    side = abs(C(a)) ** 2
                    x, y = C(a) * (w + 0.018 + 0.056 * side * min(1, u * 3.5)), yc + S(a) * (d + 0.018 + 0.012 * u)
                    f = 1 + (0.020 * S(a * 9 + 1.6 * S(a * 2)) + 0.010 * S(a * 21 + 1)) * u ** 0.8
                    row.append((x * f, y * f, z))
                rs.append(row)
            self.shawl = D.loft(name + "_shawl", rs, m["knit"], g.root, cap=False, closed=False)
            self.shawl.modifiers.new("t", "SOLIDIFY").thickness = 0.008
            r = random.Random(3)
            fr = []
            for q in rs[-1]:
                for _ in range(2):
                    dx, dy = r.gauss(0, 0.004), r.gauss(0, 0.004)
                    fr.append([(q[0] + dx * v, q[1] + dy * v, q[2] + 0.004 - 0.052 * v) for v in (0, 0.33, 0.67, 1.0)])
            E.tubes(name + "_fringe", fr, 0.0011, m["knit"], g.root, 5)
        self.veil = []
        if not old:                                             # white blossoms round the knot, for one day
            r = random.Random(4)
            for k in range(16):
                a = 2 * PI * k / 16
                q = self.h.bun.normalized().to_track_quat("Z", "Y").to_matrix()
                p = Vector(self.h.bun) + q @ Vector((C(a) * 0.056, S(a) * 0.056, 0.004))
                for i in range(5):
                    b = 2 * PI * i / 5 + r.random()
                    bm = bmesh.new()
                    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0, matrix=tr(p + q @ Vector((C(b) * 0.007, S(b) * 0.007, 0.002))) @ (q.to_4x4() @ Matrix.Rotation(b, 4, "Z") @ Matrix.Rotation(0.5, 4, "Y") @ Matrix.Diagonal((0.0075, 0.0055, 0.0020, 1))))
                    self.veil.append(D.obj(name + "_bloom", bm, m["bloom"], self.h.head))
        self.hide()

    def dressed(self, k, veil=False):
        for o in self.cloth:
            for i in range(len(o.data.materials)):
                o.data.materials[i] = self.m[k]
        show(self.veil, veil)

    def hide(self):
        self.g.hide(), self.rib.none()

    def pose(self, M, hands=(None, None), hint=(0.55, 0.45, -0.60), **k):
        self.g.pose(M, hands=hands, hint=hint)
        self.h.set(**k)
        self.g.head.matrix_local = tr((0, -400, 0))

    def world(self, M, p):
        """A point of the sculpt in the world."""
        return M @ (HC + Vector(p))

    def parts(self):
        return self.g.parts()


class Him:
    """Me, in her mirror: the old face, a dark coat, a high white collar over whatever is under it. Never seen by the camera itself."""

    def __init__(self, m):
        self.root = H.empty("hm")
        self.h = Head("hm", "gramps", m, m["skold"], self.root, m["iris"], m["white"], 9, True, True)
        self.rib = Ribbon(self.h, m["rib"], "hm_rib", -0.146, -0.158)
        rows = []
        for z, w, d, yc in ((-0.62, 0.225, 0.140, 0.03), (-0.45, 0.222, 0.138, 0.03), (-0.34, 0.215, 0.125, 0.03), (-0.285, 0.190, 0.105, 0.03), (-0.250, 0.130, 0.085, 0.030), (-0.225, 0.080, 0.070, 0.028), (-0.205, 0.066, 0.064, 0.026)):
            rows.append([(C(a) * w, yc + S(a) * d, z) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("hm_coat", rows, m["coat"], self.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        for s in (-1, 1):                                       # lapels
            D.loft("hm_lapel", [[(s * (0.018 + 0.052 * u + 0.030 * v), 0.03 - math.sqrt(max(0.0, 1 - ((0.018 + 0.052 * u + 0.030 * v) / (0.080 + 0.145 * min(1, (1 - v) * 2.2))) ** 2)) * (0.074 + 0.066 * min(1, (1 - v) * 2.2)) - 0.010, -0.215 - 0.30 * (1 - v)) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 20)],
                   m["coat"], self.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        self.K, self.J = 100, 16
        self.cme = D.loft("hm_collar", self._collar(0.0), m["linen"], self.root, cap=False, closed=False)
        self.cme.modifiers.new("t", "SOLIDIFY").thickness = 0.0022
        for o in fam(self.root):
            o.visible_camera = o.visible_diffuse = o.visible_shadow = False
        self.set(FAR)

    def _collar(self, c):
        rows = []
        for j in range(self.J):
            v = j / (self.J - 1)
            row = []
            for i in range(self.K):
                a = -PI / 2 + 0.07 + (2 * PI - 0.14) * i / (self.K - 1)
                fr = max(0.0, -S(a)) ** 1.5
                q = c * fr
                z = -0.232 + (0.128 + 0.012 * fr) * v * (1 - 0.66 * q)
                r = 0.0530 + 0.006 * (1 - v) + (0.004 + 0.012 * q) * v
                row.append((C(a) * r * 1.02, 0.026 + S(a) * (r + 0.004 * fr), z))
            rows.append(row)
        return rows

    def set(self, M, c=0.0, **k):
        self.root.matrix_world = M
        self.h.set(**k)
        v = np.array(self._collar(c), np.float32).ravel()
        self.cme.data.vertices.foreach_set("co", v)
        self.cme.data.update()
        self.rib.tied(0.0, size=0.8)


def myhand(name, m, s):
    """His old hand: thin, knuckled, a white cuff, a dark coat."""
    h = B.Hand(name, m["skold"], m["nail"], s=s, arm=0.16, size=1.03, thin=0.90, knob=0.18)
    rows = []
    for j in range(70):
        u = j / 69
        r = 0.0440 + 0.008 * min(1, u * 9) + 0.016 * u
        f = 0.0040 * S(u * 31 + 1.4 * S(u * 9)) * min(1, u * 6)
        rows.append([(C(a) * (r + f * (0.6 + 0.4 * C(a * 2 + u * 7))) * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, u * 11 + s))), S(a) * (r + f) * 0.92 * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, u * 11 + s + 5))), -0.075 - 0.46 * u) for a in [2 * PI * i / 44 for i in range(44)]])
    D.loft(name + "_sleeve", rows, m["coat"], h.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    D.loft(name + "_cuff", [[(C(a) * r, S(a) * r * 0.90, z) for a in [2 * PI * i / 40 for i in range(40)]] for r, z in ((0.0390, -0.090), (0.0400, -0.052), (0.0390, -0.049), (0.0366, -0.052), (0.0355, -0.090))], m["linen"], h.root, cap=False)
    return h


# ---------------------------------------------------------------- things
class Mirror:
    """An oval hand mirror. Origin in the middle of the glass, the glass looks to -Y, the handle hangs down -Z."""

    def __init__(self, m):
        self.root = H.empty("u_mir")
        g = bpy.data.materials.new("u_glass")
        g.use_nodes = True
        b = g.node_tree.nodes["Principled BSDF"].inputs
        b["Base Color"].default_value, b["Metallic"].default_value, b["Roughness"].default_value = (0.90, 0.92, 0.91, 1), 1.0, 0.0
        RX_, RZ = 0.072, 0.094
        bm = bmesh.new()
        vs = [bm.verts.new((C(a) * RX_, -0.0060, S(a) * RZ)) for a in [2 * PI * i / 80 for i in range(80)]]
        bm.faces.new(vs)
        self.glass = D.obj("u_mirg", bm, g, self.root, False)
        if self.glass.data.polygons[0].normal.y > 0:
            self.glass.data.flip_normals()
        D.loft("u_mirf", [[(C(a) * (RX_ + 0.0045 + 0.0085 * C(b)), -0.001 + 0.0075 * S(b), S(a) * (RZ + 0.0045 + 0.0085 * C(b))) for b in [2 * PI * j / 14 for j in range(14)]] for a in [2 * PI * i / 90 for i in range(91)]], m["brass"], self.root, cap=False)
        D.loft("u_mirb", [[(C(a) * RX_ * k, y, S(a) * RZ * k) for a in [2 * PI * i / 60 for i in range(60)]] for k, y in ((1.04, 0.002), (0.9, 0.008), (0.5, 0.011), (0.02, 0.012))], m["mah"], self.root)
        lathe("u_mirh", [(0.004, -0.245), (0.011, -0.240), (0.013, -0.225), (0.0085, -0.205), (0.0100, -0.170), (0.0085, -0.135), (0.013, -0.118), (0.010, -0.106), (0.006, -0.098)], m["brass"], self.root, (0, 0, 0), 24)

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


class Shears:
    """Scissors, points along +Y, the finger rings behind. set(M, open radians)."""

    def __init__(self, m):
        self.root = H.empty("u_sh")
        self.half = []
        for s in (-1, 1):
            e = H.empty("u_shh", self.root)
            D.loft("u_blade", [[(s * (-0.0010 + x), y, s * 0.0009 + z) for x, z in ((0, -0.0008), (w, -0.0008), (w, 0.0008), (0, 0.0008))] for y, w in ((-0.012, 0.0085), (0.0, 0.0090), (0.05, 0.0070), (0.085, 0.0035), (0.095, 0.0006))], m["steel"], e)
            D.tube("u_shank", D.bez([Vector((s * -0.003, -0.008, 0)), Vector((s * -0.006, -0.030, 0)), Vector((s * -0.014, -0.045, 0)), Vector((s * -0.016, -0.058, 0))], 14), 0.0034, m["steel"], e)
            t = B.torus("u_shr", 0.0145, 0.0028, 0, m["steel"], e, 1.25)
            t.location = (s * -0.018, -0.076, 0)
            self.half.append(e)
        lathe("u_piv", [(0.0045, -0.0035), (0.0045, 0.0035), (0.002, 0.0042)], m["steel"], self.root, (0, 0, 0), 16)

    def set(self, M=None, a=0.2):
        self.root.matrix_world = M if M is not None else FAR
        for s, e in zip((-1, 1), self.half):
            e.rotation_euler.z = s * a


class Locks:
    """White hair coming down past my eyes."""

    def __init__(self, m, n=9):
        r = random.Random(6)
        self.o = []
        for k in range(n):
            ls = []
            for _ in range(26):
                x, y, c, l_ = r.gauss(0, 0.0016), r.gauss(0, 0.0010), 0.007 + 0.003 * r.random(), r.uniform(0.022, 0.044)
                ls.append([(x + c * S(2.6 * u + 0.4), y + 0.003 * S(4 * u), l_ * (0.5 - u)) for u in np.linspace(0, 1, 9)])
            self.o.append(E.tubes("u_lock", ls, 0.00022, m["white"], None, 4))
        self.r = [(r.random(), r.uniform(-1, 1), r.uniform(2, 5), r.uniform(-3, 3)) for _ in range(n)]

    def set(self, cam=None, t=0.0, on=True):
        for k, (o, (ph, x, w, s)) in enumerate(zip(self.o, self.r)):
            if cam is None or not on:
                o.matrix_world = FAR
                continue
            u = (t * 0.62 + ph) % 1.0
            o.matrix_world = cam @ tr((0.085 * x + 0.012 * S(5 * t + s), 0.24 - 0.50 * u ** 1.4, -0.29 - 0.03 * S(s))) @ Matrix.Rotation(PI / 2, 4, "X") @ Matrix.Rotation(w * u + s, 4, "Y") @ Matrix.Rotation(0.7 * S(3 * t + s), 4, "Z")


class Flat:
    """Grey rooms. A tall window in the left wall (x -2.2), a white door in the far wall (y 4.6), a chest of drawers, and a pale oval above it."""
    X0, X1, Y1, HT = -2.2, 2.4, 4.6, 3.0
    CH = Vector((1.35, 4.30, 0))                                # the chest

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("flat")
        X0, X1, Y1, HT = self.X0, self.X1, self.Y1, self.HT
        P = lambda n, a, b, c, d, mt: E.solid(n, [a, b, c, d], [(0, 1, 2, 3)], mt, r, False)    # noqa: E731
        P("u_fl", (X0, -2.5, 0), (X1, -2.5, 0), (X1, Y1, 0), (X0, Y1, 0), m["floor"]), P("u_ce", (X0, -2.5, HT), (X0, Y1, HT), (X1, Y1, HT), (X1, -2.5, HT), m["paint"])
        P("u_wa", (X0, Y1, 0), (X1, Y1, 0), (X1, Y1, HT), (X0, Y1, HT), m["wall"]), P("u_wa", (X1, Y1, 0), (X1, -2.5, 0), (X1, -2.5, HT), (X1, Y1, HT), m["wall"]), P("u_wa", (X1, -2.5, 0), (X0, -2.5, 0), (X0, -2.5, HT), (X1, -2.5, HT), m["wall"])
        w0, w1, z0, z1 = 1.75, 2.95, 0.50, 2.62                 # the window
        for a, b, c, d in ((-2.5, w0, 0, HT), (w1, Y1, 0, HT), (w0, w1, 0, z0), (w0, w1, z1, HT)):
            P("u_wa", (X0, a, c), (X0, b, c), (X0, b, d), (X0, a, d), m["wall"])
        for y in (w0 - 0.05, w1 + 0.05):
            bx("u_wf", (X0 + 0.02, y, (z0 + z1) / 2), (0.10, 0.10, z1 - z0 + 0.2), m["paint"], r, 0.012)
        bx("u_wf", (X0 + 0.02, (w0 + w1) / 2, z1 + 0.05), (0.10, w1 - w0 + 0.2, 0.10), m["paint"], r, 0.012), bx("u_wf", (X0 + 0.07, (w0 + w1) / 2, z0 - 0.02), (0.22, w1 - w0 + 0.24, 0.045), m["paint"], r, 0.012)
        for y in (w0 + 0.03, (w0 + w1) / 2, w1 - 0.03):
            bx("u_wm", (X0 - 0.05, y, (z0 + z1) / 2), (0.040, 0.050, z1 - z0), m["paint"], r, 0.006)
        for k in range(5):
            bx("u_wm", (X0 - 0.05, (w0 + w1) / 2, z0 + 0.03 + (z1 - z0 - 0.06) * k / 4), (0.036, w1 - w0, 0.030 if 0 < k < 4 else 0.05), m["paint"], r, 0.006)
        P("u_out", (X0 - 0.9, w0 - 2, -1.0), (X0 - 0.9, w1 + 2, -1.0), (X0 - 0.9, w1 + 2, 4.2), (X0 - 0.9, w0 - 2, 4.2), m["out"])
        # skirting, a rail, panels under it
        for (a, b), ax in (((X0, X1), "x"), ((-2.5, Y1), "y")):
            c, L = (a + b) / 2, b - a
            for z, h, t in ((0.08, 0.16, 0.03), (0.92, 0.05, 0.035), (HT - 0.07, 0.14, 0.09)):
                if ax == "x":
                    bx("u_sk", (c, Y1 - t / 2, z), (L, t, h), m["paint"], r, 0.008)
                else:
                    bx("u_sk", (X1 - t / 2, c, z), (t, L, h), m["paint"], r, 0.008)
                    if z != 0.92:
                        bx("u_sk", (X0 + t / 2, c, z), (t, L, h), m["paint"], r, 0.008)
        dx, dw, dh = -0.78, 0.92, 2.14                          # the door
        bx("u_do", (dx, Y1 - 0.030, dh / 2), (dw, 0.05, dh), m["paint"], r, 0.006)
        for s in (-1, 1):
            bx("u_df", (dx + s * (dw / 2 + 0.06), Y1 - 0.035, dh / 2 + 0.03), (0.12, 0.075, dh + 0.06), m["paint"], r, 0.012)
            for z, h in ((0.52, 0.66), (1.48, 0.98)):
                for q, (cx, cz, sx, sz) in enumerate(((0, h / 2, 0.30, 0.022), (0, -h / 2, 0.30, 0.022), (-0.15, 0, 0.022, h), (0.15, 0, 0.022, h))):
                    bx("u_dp", (dx + s * 0.215 + cx, Y1 - 0.060, z + cz), (sx, 0.016, sz), m["paint"], r, 0.005)
        bx("u_df", (dx, Y1 - 0.035, dh + 0.09), (dw + 0.24, 0.085, 0.13), m["paint"], r, 0.012)
        lathe("u_kn", [(0.010, 0), (0.010, 0.03), (0.026, 0.042), (0.030, 0.055), (0.022, 0.070), (0.002, 0.076)], m["brass"], None, (0, 0, 0), 24)
        k = [o for o in bpy.data.objects if o.name.startswith("u_kn") and o.parent is None][0]
        k.parent, k.location, k.rotation_euler.x = r, (dx + 0.40, Y1 - 0.055, 1.02), PI / 2
        # the chest, a candle on it, and above it a paler oval with its nail
        c = self.CH
        bx("u_cb", (c.x, c.y, 0.47), (1.02, 0.46, 0.74), m["mah"], r, 0.012), bx("u_ct", (c.x, c.y - 0.01, 0.855), (1.08, 0.50, 0.030), m["mah"], r, 0.010)
        for s in (-1, 1):
            for y in (-0.19, 0.19):
                bx("u_cl", (c.x + s * 0.47, c.y + y, 0.05), (0.06, 0.06, 0.10), m["mah"], r, 0.012)
        for z in (0.23, 0.47, 0.71):
            bx("u_cd", (c.x, c.y - 0.235, z), (0.94, 0.018, 0.215), m["mah"], r, 0.008)
            for s in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.016, location=(c.x + s * 0.28, c.y - 0.256, z))
                o = bpy.context.object
                o.name, o.parent = "u_ck", r
                o.data.materials.append(m["brass"]), o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        ov = [(c.x + C(a) * 0.235, Y1 - 0.0015, 1.66 + S(a) * 0.315) for a in [2 * PI * i / 90 for i in range(90)]]
        E.solid("u_oval", ov, [tuple(range(90))], m["pale"], r, False)
        D.tube("u_nail0", [Vector((c.x, Y1, 1.93)), Vector((c.x, Y1 - 0.030, 1.937))], 0.0024, m["steel"], r)
        # a small round table with sewing things, a chair back
        lathe("u_tab", [(0.17, 0), (0.17, 0.015), (0.028, 0.05), (0.020, 0.40), (0.030, 0.60), (0.05, 0.66), (0.30, 0.675), (0.30, 0.700)], m["mah"], r, (-1.74, 2.08, 0), 48)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        self.cand = []
        for k, (x, y, z) in enumerate(((c.x - 0.33, c.y - 0.04, 0.870), (-1.74, 2.08, 0.700))):
            self.cand.append(E.candle(x, y, z, m))
        self.set(False)

    def set(self, on=True, candles=(0.0, 0.0), t=0.0, sky=1.0, col=(0.72, 0.80, 0.90), m=None):
        show(self.obs, on)
        for (o, fl, li), k in zip(self.cand, candles):
            show(o, on), show([fl], on and k > 0)
            li.data.energy = 3.0 * k * (1 + 0.08 * S(11 * t) + 0.05 * S(17 * t + 1)) if on else 0.0
        if m:
            q = m["out"].node_tree.nodes["Principled BSDF"].inputs
            q["Emission Strength"].default_value, q["Emission Color"].default_value = sky, (*col, 1)


SX = 20.0


class Bed:
    """A pillow, a sheet, a quilt drawn up; she lies on her back with her head at y 1.54."""

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        sg = lambda v, p: math.copysign(abs(v) ** p, v)    # noqa: E731
        rows = []
        for j in range(40):
            b = -PI / 2 + PI * j / 39
            rows.append([(SX + 0.36 * sg(C(a), 0.45) * C(b) ** 0.42, 1.60 + 0.25 * sg(S(a), 0.45) * C(b) ** 0.42, 0.045 + (0.085 * S(b) + 0.004 * S(9 * C(a) + 7 * S(a))) * (1 - 0.42 * math.exp(-((C(a) * C(b) ** 0.42 * 0.36) / 0.13) ** 2 - ((S(a) * C(b) ** 0.42 * 0.25 + 0.05) / 0.13) ** 2) * (S(b) > 0))) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("u_pil", rows, m["pillow"], None)
        V.grid("u_shee", 60, 60, lambda u, v: (SX - 1.0 + 2.0 * u, -0.6 + 3.0 * v, -0.045 + 0.006 * np.sin(u * 40 + 6 * np.sin(v * 9))), m["pillow"])
        rows = []
        for j in range(60):
            v = j / 59
            y = 1.235 - 1.7 * v
            rows.append([(SX + 0.95 * (2 * i / 80 - 1), y + 0.012 * S(i * 0.35), 0.075 + (0.330 + 0.03 * S(v * 5)) * math.exp(-(abs(2 * i / 80 - 1) / 0.40) ** 3) * min(1, 0.55 + 6 * v) + 0.012 * noise.noise((i * 0.12, v * 9, 3)) + 0.03 * min(1, v * 14) * (1 - min(1, v * 14)) * 4) for i in range(81)])
        D.loft("u_qui", rows, m["quilt"], None, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.03
        rows = []                                               # the sheet turned down over its edge
        for j in range(14):
            v = j / 13
            y = 1.262 - 0.15 * v
            rows.append([(SX + 0.95 * (2 * i / 80 - 1), y + 0.012 * S(i * 0.35), 0.128 + 0.345 * math.exp(-(abs(2 * i / 80 - 1) / 0.40) ** 3) * (0.60 + 0.35 * v) + 0.026 * S(PI * min(1, v * 1.4)) + 0.006 * noise.noise((i * 0.2, v * 5, 8))) for i in range(81)])
        D.loft("u_turn", rows, m["pillow"], None, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        self.obs = [o for o in bpy.data.objects if o not in n0]
        self.set(False)

    def set(self, on):
        show(self.obs, on)


QX = 60.0


class Square:
    """What I saw from the ground: wet roofs, a ring of hats and bonnets, two tall posts with a beam across, and rain."""

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = random.Random(8)
        for k in range(15):                                     # houses all round, far enough to be only edges
            a = math.radians(-105 + 15 * k)
            R_, w, h = 15 + 2.5 * r.random(), 4.6, r.uniform(7.0, 9.5)
            c = Vector((QX + S(a) * R_, C(a) * R_, 0))
            bx("u_hou", (c.x, c.y, h / 2), (w, 3.0, h), m["stone"], None, 0.02, (0, 0, -a))
            q = tr(c) @ Matrix.Rotation(-a, 4, "Z")
            E.solid("u_hro", [tuple(q @ Vector(p)) for p in ((-w / 2 - .1, -1.7, h), (w / 2 + .1, -1.7, h), (w / 2 + .1, 1.7, h), (-w / 2 - .1, 1.7, h), (-w / 2 + .5, 0, h + 2.3), (w / 2 - .5, 0, h + 2.3))], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], m["roof"], None, False)
            for i in range(2):
                x = r.uniform(-1.6, 1.6)
                p = q @ Vector((x, 0.3, h + 2.2))
                bx("u_chi", tuple(p), (0.5, 0.5, 1.4), m["stone"], None, 0.02, (0, 0, -a))
        for s in (-1, 1):                                       # two posts and a beam: he never says what it is
            bx("u_post", (QX + 1.05 + s * 0.36, 3.7, 2.45), (0.16, 0.16, 4.9), m["sil"], None, 0.01)
        bx("u_post", (QX + 1.05, 3.7, 4.86), (1.06, 0.20, 0.20), m["sil"], None, 0.01)
        self.folk = []
        for k in range(17):
            a = math.radians(-78 + 9.7 * k + r.uniform(-2, 2))
            R_ = r.uniform(2.5, 3.3)
            e = H.empty("u_folk", None, (QX + S(a) * R_, C(a) * R_, r.uniform(-0.10, 0.10)))
            e.rotation_euler.z = -a
            lathe("u_fb", [(0.30, 0.0), (0.26, 0.7), (0.24, 1.10), (0.235, 1.28), (0.17, 1.40), (0.07, 1.46), (0.055, 1.52)], m["sil"], e, (0, 0, 0), 26)
            kind = k % 4
            bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=14, radius=1, location=(0, 0, 1.62))
            o = bpy.context.object
            o.name, o.parent, o.scale = "u_fh", e, (0.082, 0.10, 0.122)
            o.data.materials.append(m["sil"]), o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
            if kind == 0:                                       # a hat with two corners
                D.loft("u_fhat", [[(x, y0 * (1 - (x / 0.21) ** 2) ** 0.5 if abs(x) < 0.21 else 0, 1.665 + z + 0.05 * (x / 0.2) ** 2 * (1 if z < 0.1 else 0)) for x, z in [(0.205 * C(b), 0.115 * max(0, S(b)) ** 0.8 - 0.01 * max(0, -S(b))) for b in [2 * PI * i / 40 for i in range(40)]]] for y0 in (-0.085, -0.05, 0.05, 0.085)], m["sil"], e)
            elif kind == 1:                                     # a round hat
                lathe("u_fhat", [(0.17, 1.675), (0.172, 1.683), (0.10, 1.690), (0.094, 1.80), (0.08, 1.81), (0.002, 1.812)], m["sil"], e, (0, 0, 0), 30)
            elif kind == 2:                                     # a bonnet
                lathe("u_fhat", [(0.10, 1.60), (0.125, 1.64), (0.128, 1.70), (0.105, 1.76), (0.05, 1.79), (0.002, 1.795)], m["sil"], e, (0, 0.02, 0), 30)
            self.folk.append((e, r.random() * 6, e.location.z))
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type != "EMPTY"]
        q = np.random.default_rng(3)
        self.n = 700
        self.p = q.random((self.n, 3)) * (5.0, 5.0, 6.0)
        me = bpy.data.meshes.new("u_rain")
        me.from_pydata([(0, 0, -99)] * (4 * self.n), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(self.n)])
        mt = bpy.data.materials.new("u_rainm")
        mt.use_nodes = True
        nt = mt.node_tree
        nt.nodes.clear()
        em, tp, ad, o = (nt.nodes.new(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (0.80, 0.90, 1.0, 1), 0.12
        nt.links.new(tp.outputs[0], ad.inputs[0]), nt.links.new(em.outputs[0], ad.inputs[1]), nt.links.new(ad.outputs[0], o.inputs["Surface"])
        me.materials.append(mt)
        self.me, self.ro = me, bpy.data.objects.new("u_rain", me)
        self.ro.visible_shadow = self.ro.visible_diffuse = self.ro.visible_glossy = False
        bpy.context.scene.collection.objects.link(self.ro)
        self.set(False)

    def set(self, on, cam=(0, 0, 0), t=0.0, crowd=True, keep=None):
        show(self.obs, on), show([self.ro], on)
        if not on:
            return
        for e, ph, z in self.folk:
            e.location.z = z + 0.012 * S(1.7 * t + ph)
            e.rotation_euler.y = 0.02 * S(1.1 * t + ph)
        c = np.array(cam, float) + (-2.5, -2.5, 0.15)
        v = np.array((0.5, 0.2, -7.5))
        P = (self.p + v * t - c) % (5.0, 5.0, 6.0) + c
        if keep is not None:                                    # somebody leans over me: it is dry under them
            q = np.hypot(P[:, 0] - keep[0], P[:, 1] - keep[1]) < keep[2]
            P[q] = (0, 0, -90)
        d = v / np.linalg.norm(v)
        r = P - np.array(cam)
        l_ = np.linalg.norm(r, axis=1)
        s = np.cross(np.broadcast_to(d, r.shape), r)
        s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9
        w = (0.0008 + 0.0004 * l_)[:, None]
        L = 0.13
        q = np.stack([P - s * w, P + s * w, P + s * w - d * L, P - s * w - d * L], 1)
        self.me.vertices.foreach_set("co", q.astype(np.float32).ravel())
        self.me.update()

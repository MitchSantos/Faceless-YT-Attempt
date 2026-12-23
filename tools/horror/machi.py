"""A hillside street in Japan, 1979, at dusk (Nightmare Minutes EP27, the woman behind the mask): a lane between block walls under a web of wires, lamps
that come on one by one, a round mirror at the corner, children in yellow hats, a kitchen, and a very polite woman in a red coat. The lane runs along y."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import gloam as Z  # noqa: E402
import hag as H  # noqa: E402
import hunan as HU  # noqa: E402
import iwate as IW  # noqa: E402
import rider as R  # noqa: E402
import station as Q  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
fam, bx, plane = Q.fam, Q.bx, Q.plane
FAR = B.FAR
AIR = 0.011


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def air(q, k=AIR, most=0.96):
    return BI.air(q, k, most)


def show(obs, on):
    for o in obs:
        o.hide_render = o.hide_viewport = not on


# ---------------------------------------------------------------- what people are made of
def mats():
    m = Q.mats()
    a = air
    cl = lambda n, c, d, s=140, b=0.35, r=0.95: a(D.mat(n, c, r, d, s, b))    # noqa: E731
    sheen = lambda q, v=0.5: (q.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].__setattr__("default_value", v), q)[1]    # noqa: E731
    m.update(
        pale=a(D.mat("k_pale", (0.660, 0.560, 0.500), 0.42, (0.595, 0.490, 0.435), 34, 0.05)), momskin=a(D.mat("k_momskin", (0.640, 0.505, 0.425), 0.45, (0.575, 0.440, 0.365), 34, 0.05)),
        coat=cl("k_coat", (0.560, 0.016, 0.022), (0.400, 0.010, 0.016)), coatin=cl("k_coatin", (0.150, 0.006, 0.010), (0.100, 0.004, 0.008)),
        black=sheen(a(D.mat("k_black", (0.012, 0.010, 0.013), 0.24, (0.006, 0.005, 0.008), 90, 0.05)), 0.75), gauze=a(D.mat("k_gauze", (0.86, 0.86, 0.84), 0.95, (0.80, 0.80, 0.79), 700, 0.10)),
        seam=a(D.mat("k_seam", (0.70, 0.70, 0.68), 0.95)), cord=a(D.mat("k_cord", (0.90, 0.90, 0.88), 0.9)), gum=D.mat("k_gum", (0.105, 0.010, 0.012), 0.35, (0.050, 0.004, 0.006), 60, 0.2),
        lip=sheen(D.mat("k_lip", (0.420, 0.014, 0.022), 0.25), 0.6), tooth=D.mat("k_tooth", (0.80, 0.77, 0.68), 0.22, (0.68, 0.63, 0.52), 90, 0.05), hole=D.mat("k_hole", (0.006, 0.001, 0.002), 0.8),
        steelb=BI._metal(D.mat("k_steel", (0.62, 0.64, 0.66), 0.16, (0.46, 0.48, 0.50), 30, 0.05), 1.0), enamel=sheen(D.mat("k_enamel", (0.012, 0.012, 0.014), 0.2), 0.6),
        cream=cl("k_cream", (0.62, 0.55, 0.42), (0.52, 0.45, 0.33)), check=IW.cloth("k_check", (0.140, 0.215, 0.255), (0.110, 0.180, 0.220), "check", (0.45, 0.50, 0.48), 26), apron=cl("k_apron", (0.80, 0.74, 0.60), (0.70, 0.63, 0.49), 200),
        hatm=cl("k_hat", (0.95, 0.62, 0.030), (0.86, 0.52, 0.018), 200, 0.4), rand_r=sheen(a(D.mat("k_rand_r", (0.420, 0.018, 0.024), 0.30, (0.350, 0.014, 0.018), 30, 0.10)), 0.55), rand_k=sheen(a(D.mat("k_rand_k", (0.016, 0.015, 0.017), 0.30, (0.010, 0.009, 0.011), 30, 0.10)), 0.55),
        kid=a(D.mat("k_kid", (0.600, 0.445, 0.355), 0.48, (0.540, 0.390, 0.305), 34, 0.05)), kids1=cl("k_kids1", (0.10, 0.20, 0.33), (0.075, 0.155, 0.27)), kids2=cl("k_kids2", (0.52, 0.28, 0.24), (0.43, 0.22, 0.185)),
        kids3=cl("k_kids3", (0.17, 0.27, 0.17), (0.125, 0.21, 0.13)), skirtn=cl("k_skirtn", (0.040, 0.050, 0.095), (0.027, 0.035, 0.07)), sockw=cl("k_sockw", (0.78, 0.77, 0.73), (0.68, 0.67, 0.63)), suit=cl("k_suit", (0.165, 0.150, 0.130), (0.120, 0.108, 0.092)),
        flag=cl("k_flag", (0.95, 0.62, 0.03), (0.86, 0.52, 0.02)), mine=a(D.mat("k_mine", (0.600, 0.435, 0.345), 0.48, (0.525, 0.365, 0.280), 45, 0.12)), minen=a(D.mat("k_minen", (0.68, 0.52, 0.45), 0.35)))
    return m


def _object(name, v, f, m, par, smooth=True):
    return E.solid(name, np.asarray(v, float), f, m, par, smooth)


# ---------------------------------------------------------------- the face, and what is under the mask
class Skin:
    """Points on a face, from the angle round the head (0 = front, + = her left) and the height."""

    def __init__(self, head, hc):
        self.f = next(o for o in head.children if o.name.startswith("h_face"))
        self.hc = hc
        self.M = Matrix.LocRotScale(self.f.location, self.f.rotation_euler, self.f.scale)
        self.I = self.M.inverted()

    def r(self, a, z):
        """How far out the skin is at this angle and height (metres, from the head's axis)."""
        d = Vector((S(a), -C(a), 0))
        o = self.I @ (self.hc + d * 0.4 + Vector((0, 0, z)))
        e = self.I @ (self.hc + Vector((0, 0, z)))
        ok, p, n, _ = self.f.ray_cast(o, (e - o).normalized())
        if not ok:
            return 0.03
        q = (self.M @ p) - self.hc
        return math.hypot(q.x, q.y)

    def at(self, a, z, off=0.0):
        r = self.r(a, z) + off
        return self.hc + Vector((S(a) * r, -C(a) * r, z))


def _blur(g, k):
    for _ in range(k):
        p = np.pad(g, 1, "edge")
        g = (p[1:-1, 1:-1] * 4 + p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 8
    return g


def mask(name, m, head, hc, skin):
    """A gauze mask on two loops. Returns (hinge at her left ear, the loop that comes off)."""
    nu, nv = 44, 30
    amax = math.radians(57)
    top = lambda q: -0.0085 - 0.0150 * abs(q) ** 1.4    # noqa: E731
    bot = lambda q: -0.1190 + 0.0190 * abs(q) ** 2.2    # noqa: E731
    G, ZZ = np.zeros((nv, nu)), np.zeros((nv, nu))
    A_ = np.linspace(-1, 1, nu)
    for i in range(nv):
        for j in range(nu):
            v = i / (nv - 1)
            ZZ[i, j] = top(A_[j]) + (bot(A_[j]) - top(A_[j])) * v
            G[i, j] = skin.r(A_[j] * amax, max(-0.112, ZZ[i, j]))
    q = np.pad(G, 1, "edge")
    G = np.max([q[1 + a:nv + 1 + a, 1 + b:nu + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
    hull = G.copy()                                             # cloth is stretched from the nose to the chin: it does not follow a mouth
    for j in range(nu):
        for i in range(nv):
            for p in range(i):
                for q in range(i + 1, nv):
                    hull[i, j] = max(hull[i, j], G[p, j] + (G[q, j] - G[p, j]) * (i - p) / (q - p))
    soft = np.maximum(_blur(hull, 14), G + 0.0010) + 0.0050
    vv = np.arange(nv)[:, None] / (nv - 1)
    soft = soft + 0.011 * np.clip((vv - 0.45) / 0.55, 0, 1) * np.abs(A_)[None] ** 1.5
    edge = np.minimum(1, np.minimum(np.arange(nv), np.arange(nv)[::-1])[:, None] / 3) * np.minimum(1, np.minimum(np.arange(nu), np.arange(nu)[::-1])[None] / 3)
    soft = soft + 0.0030 * edge
    ear = hc + Vector((0.0765, 0.004, -0.024))
    e = H.empty(name, head, ear)
    P = [[Vector((S(A_[j] * amax) * soft[i, j], -C(A_[j] * amax) * soft[i, j], ZZ[i, j] + 0.0006 * noise.noise((j * 0.5, i * 0.5, 2)))) + hc - ear for j in range(nu)] for i in range(nv)]
    me = _object(name + "_g", [p for r_ in P for p in r_], [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu - 1)], m["gauze"], e)
    me.modifiers.new("t", "SOLIDIFY").thickness = 0.0030
    me.modifiers["t"].offset = 0
    rim = [P[0][j] for j in range(nu)] + [P[i][-1] for i in range(1, nv)] + [P[-1][j] for j in range(nu - 2, -1, -1)] + [P[i][0] for i in range(nv - 2, -1, -1)]
    E.tubes(name + "_hem", [[tuple(p) for p in rim]], 0.0019, m["seam"], e, 7)
    for v in (4, 25):                                           # two lines of stitching
        E.tubes(name + "_st", [[tuple(p * 1.0 + Vector((0, -0.0022, 0))) for p in P[v][2:-2]]], 0.0005, m["seam"], e, 5)
    loops = []
    for s, j in ((1, -1), (-1, 0)):
        c = Vector((s * 0.0800, 0.022, -0.012)) + hc - ear          # behind the ear
        a, b = P[3][j], P[-4][j]
        pts = [a, a.lerp(c, 0.55) + Vector((s * 0.004, 0, 0.010)), c + Vector((s * 0.002, 0, 0.014)), c + Vector((-s * 0.002, 0.008, -0.004)), c + Vector((s * 0.002, 0, -0.022)), b.lerp(c, 0.5) + Vector((s * 0.003, 0, -0.008)), b]
        cu = [tuple(p) for p in D.bez([Vector(p) for p in pts], 40)]
        loops.append(E.tubes(name + "_loop", [cu], 0.0011, m["cord"], e, 7))
    return e, loops


class Grin:
    """From ear to ear. No wound: it is simply her mouth, and there is far too much of it. set(k): 0 a line, 1 wide open."""
    A = math.radians(66)

    def __init__(self, name, m, head, hc, skin):
        self.obs = []
        n = 64
        us = [-1 + 2 * i / n for i in range(n + 1)]
        base = lambda u: -0.0690 + 0.0560 * abs(u) ** 1.75    # noqa: E731
        up = lambda u, k: (0.0010 + 0.0135 * k) * max(0.0, 1 - abs(u) ** 3.0) ** 0.6    # noqa: E731
        dn = lambda u, k: (0.0010 + 0.0350 * k) * max(0.0, 1 - abs(u) ** 2.4) ** 0.7    # noqa: E731
        cache = {}

        def at(u, z, off):
            key = (round(u, 4), round(z, 5))
            if key not in cache:
                cache[key] = skin.r(u * self.A, max(-0.112, z))
            r = cache[key] + off
            return hc + Vector((S(u * self.A) * r, -C(u * self.A) * r, z))

        def both(nm, fn, faces, mt):
            o = _object(name + nm, fn(0.0), faces, mt, head)
            o.shape_key_add(name="Basis")
            q = o.shape_key_add(name="open")
            q.data.foreach_set("co", np.asarray(fn(1.0), np.float32).ravel())
            self.obs.append(o)
            return o
        # the dark inside
        nv = 8
        f = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(n) for j in range(nv - 1)]
        both("_hole", lambda k: [at(u, base(u) + up(u, k) - (up(u, k) + dn(u, k)) * j / (nv - 1), 0.0011) for u in us for j in range(nv)], f, m["hole"])
        # the lips: a soft roll all the way round
        ns = 8

        def lips(k):
            ring = [(u, base(u) + up(u, k), 1) for u in us] + [(u, base(u) - dn(u, k), -1) for u in us[-2:0:-1]]
            P = [np.array(at(u, z, 0.0008)) for u, z, _ in ring]
            out = []
            for i, (u, z, sd) in enumerate(ring):
                t = P[(i + 1) % len(P)] - P[i - 1]
                t /= np.linalg.norm(t) + 1e-9
                o_ = np.array((S(u * self.A), -C(u * self.A), 0))
                s_ = np.cross(t, o_)
                w = 0.0011 + 0.0031 * max(0.0, 1 - abs(u) ** 1.2) + 0.0006
                for q in range(ns):
                    b = 2 * PI * q / ns
                    out.append(P[i] + o_ * S(b) * w * 0.55 + s_ * C(b) * w)
            return out
        L = 2 * len(us) - 2
        both("_lips", lips, [(i * ns + q, i * ns + (q + 1) % ns, ((i + 1) % L) * ns + (q + 1) % ns, ((i + 1) % L) * ns + q) for i in range(L) for q in range(ns)], m["lip"])
        # the teeth: two full rows, and then some
        rng = np.random.default_rng(4)
        for row, num in ((1, 34), (-1, 38)):
            jit = rng.uniform(-1, 1, (num, 3))
            cs = [(-0.95 + 1.90 * (i + 0.5) / num) for i in range(num)]
            hw = 0.95 / num * 0.93

            def teeth(k, row=row, cs=cs, jit=jit, hw=hw):
                out = []
                for c, (j0, j1, j2) in zip(cs, jit):
                    z0 = base(c) + (up(c, k) + 0.0010 if row > 0 else -dn(c, k) - 0.0010)
                    tall = (up(c, k) + dn(c, k)) * (0.50 if row > 0 else 0.36) * (1 + 0.10 * j0) * (0.25 + 0.75 * k) + 0.0006
                    for v, w, o_ in ((0.0, 0.86, 0.0016), (0.35, 1.0, 0.0034), (0.78, 0.97, 0.0036), (0.96, 0.80, 0.0029), (1.0, 0.45, 0.0020)):
                        for q in range(8):
                            b = 2 * PI * q / 8 + PI / 8
                            x, y = math.copysign(abs(C(b)) ** 0.6, C(b)), math.copysign(abs(S(b)) ** 0.6, S(b))
                            out.append(at(c + x * hw * w + 0.0010 * j1, z0 - row * v * tall, 0.0) + Vector((S(c * self.A), -C(c * self.A), 0)) * (o_ + 0.0004 * j2 + 0.0011 * y - 0.0070 * (1 - k)))
                return out
            fs = []
            for i in range(num):
                b0 = i * 40
                fs += [(b0 + v * 8 + q, b0 + v * 8 + (q + 1) % 8, b0 + (v + 1) * 8 + (q + 1) % 8, b0 + (v + 1) * 8 + q) for v in range(4) for q in range(8)]
                fs += [tuple(b0 + 32 + q for q in range(8)), tuple(b0 + q for q in range(8))[::-1]]
            both("_teeth", teeth, fs, m["tooth"])
        self.set(0.0)

    def set(self, k, on=True):
        for o in self.obs:
            o.data.shape_keys.key_blocks["open"].value = k
            o.hide_render = o.hide_viewport = not on


# ---------------------------------------------------------------- the woman in the red coat, and your mother
WAIST = 0.985


class Woman(R.Girl):
    """kind "coat" or "mom". stand(): the hips stay upright, everything above the belt leans."""

    def __init__(self, m, name, kind="coat", seed=3):
        self.kind = kind
        mom = kind == "mom"
        mm = dict(m, skin=m["momskin" if mom else "pale"], hair=m["black"], dress=m["check"] if mom else m["coat"], knit=m["cream"] if mom else m["coat"], linen=m["cream"] if mom else m["coat"], shoe=m["cream"] if mom else m["enamel"],
                  nail=m["minen"] if mom else m["lip"])
        super().__init__(mm, name, False, False, {}, seed)
        self.low = H.empty(name + "_low")
        for lg in self.legs:
            lg.parent = self.low
        gone = list(self.short) + [self.collar]
        if not mom:
            gone += [self.dress, *self.cardi]
            self.cardi = []
        else:
            self.wear("", True)
            self.locks = IW.bob(name + "_bob", self.head, self.hc, m["black"], cut=-0.080, fringe=0.040, seed=5, n=5200, puff=1.04, part=0.92)
        for o in gone:
            bpy.data.objects.remove(o)
        self.short = []
        self.skin = Skin(self.head, self.hc)
        self.grin = Grin(name + "_grin", m, self.head, self.hc, self.skin)
        self.mask, self.loops = mask(name + "_mask", m, self.head, self.hc, self.skin)
        if mom:
            self._apron(m, name)
        else:
            self._coat(m, name)
            self.tress, self.wind = E.tresses(name + "_hair", self.head, self.hc, m["black"], 22000, 4, 0.60, 0.0009, 9)
            self.locks = IW.bob(name + "_bob", self.head, self.hc, m["black"], cut=-0.112, fringe=0.036, seed=8, n=6500, puff=1.05, part=0.98)
        for o in self.head.children_recursive:                   # large eyes
            if o.name.startswith(("w_eye", "h_eye")) and o.type == "EMPTY":
                o.scale = (1.24, 1.06, 1.24)
                o.location += Vector((0, 0.0016, 0.0015))
        self.unmask(0.0), self.grin.set(0.0, False)

    def _coat(self, m, name):
        r, cr = self.root, m["coat"]
        R.sweep(name + "_skirt", [(0, 0, 0.36), (0, 0, 0.56), (0, 0, 0.76), (0, 0, 0.90), (0, 0, WAIST), (0, 0, 1.035)],
                [(0.268, 0.226, 1.5), (0.246, 0.204, 1.4), (0.220, 0.178, 1.1), (0.190, 0.152, 0.8), (0.160, 0.126, 0.4), (0.146, 0.112, 0.3)], cr, self.low, n=170, k=70, folds=0.055, seed=6)
        R.sweep(name + "_top", [(0, 0, 0.930), (0, 0, WAIST), (0, -0.002, 1.05), (0, -0.004, 1.12), (0, -0.002, 1.20), (0, 0.002, 1.262), (0, 0.003, 1.300), (0, 0.003, 1.322)],
                [(0.186, 0.148, 0.7), (0.163, 0.129, 0.4), (0.168, 0.130, 0.3), (0.182, 0.136, 0.3), (0.186, 0.124, 0.25), (0.150, 0.098, 0.2), (0.098, 0.078, 0.1), (0.064, 0.062, 0.1)], cr, r, n=150, k=60, folds=0.045, seed=9)
        # belt, buckle, buttons, the edge where one side lies over the other
        D.loft(name + "_belt", [[(C(t) * (0.1665 + g), 0.0005 + S(t) * (0.1320 + g), z) for t in [2 * PI * i / 80 for i in range(80)]] for z, g in ((0.960, -0.002), (0.962, 0.004), (0.985, 0.006), (1.008, 0.004), (1.010, -0.002))], m["coatin"], r)
        bx(name + "_buckle", (0.012, -0.1385, 0.985), (0.050, 0.010, 0.056), m["gold"], r, 0.006), bx(name + "_buckle", (0.012, -0.1425, 0.985), (0.030, 0.008, 0.034), m["coatin"], r, 0.004)
        D.tube(name + "_beltend", [Vector((0.030, -0.138, 0.985)), Vector((0.070, -0.134, 0.960)), Vector((0.084, -0.136, 0.880)), Vector((0.088, -0.146, 0.800))], 0.014, m["coatin"], r, flat=0.86)
        front = lambda x, z, k=0.0: -math.sqrt(max(0.0, 1 - (x / np.interp(z, (1.02, 1.12, 1.20, 1.262, 1.300), (0.166, 0.182, 0.186, 0.150, 0.098))) ** 2)) * np.interp(z, (1.02, 1.12, 1.20, 1.262, 1.300), (0.130, 0.136, 0.124, 0.098, 0.078)) - 0.003 - k    # noqa: E731
        E.tubes(name + "_edge", [[(0.052 - 0.010 * (z - 1.02) / 0.16, front(0.05, z, 0.002), z) for z in np.linspace(1.012, 1.185, 24)]], 0.0028, m["coatin"], r, 6)
        for s in (-1, 1):
            for z in (1.045, 1.115):
                Q.Home  # noqa: B018
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1, location=(s * 0.040 - 0.002, front(0.04, z, 0.004), z))
                o = bpy.context.object
                o.name, o.scale, o.parent = name + "_btn", (0.0115, 0.0052, 0.0115), r
                o.data.materials.append(m["enamel"])
                bpy.ops.object.shade_smooth()
        for z in (0.66, 0.78, 0.89):
            for s in (-1, 1):
                w, d = np.interp(z, (0.56, 0.76, 0.90, 0.985), (0.246, 0.220, 0.190, 0.160)), np.interp(z, (0.56, 0.76, 0.90, 0.985), (0.204, 0.178, 0.152, 0.126))
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1, location=(s * 0.048, -d * math.sqrt(1 - (0.048 / w) ** 2) - 0.007, z))
                o = bpy.context.object
                o.name, o.scale, o.parent = name + "_btn", (0.0115, 0.0060, 0.0115), self.low
                o.data.materials.append(m["enamel"])
                bpy.ops.object.shade_smooth()
        # lapels, and a collar turned up against the cold
        for s in (-1, 1):
            prof = [(1.300, 0.050, 0.098), (1.272, 0.044, 0.128), (1.246, 0.036, 0.122), (1.238, 0.034, 0.096), (1.200, 0.022, 0.082), (1.160, 0.008, 0.044), (1.142, 0.000, 0.004)]
            rows = []
            for z, x0, x1 in prof:
                rows.append([(s * (x0 + (x1 - x0) * q / 9), front(x0 + (x1 - x0) * q / 9, z, 0.006 + 0.006 * S(PI * q / 9) + 0.004 * q / 9), z + 0.004 * q / 9) for q in range(10)])
            o = D.loft(name + "_lapel", rows, cr, r, cap=False, closed=False)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        zs = self.zs
        rows = [[(C(a) * w * (1 + 0.02 * S(3 * a)), 0.004 + S(a) * d, z - 0.026 * max(0, -S(a)) * lo) for a in [math.radians(-66 + 312 * i / 70) for i in range(71)]]
                for w, d, z, lo in ((0.086, 0.074, zs + 0.012, 1), (0.079, 0.074, zs + 0.044, 0.6), (0.083, 0.080, zs + 0.074, 0.3), (0.092, 0.090, zs + 0.080, 0.3), (0.106, 0.102, zs + 0.058, 0.6), (0.118, 0.106, zs + 0.026, 1.0))]
        o = D.loft(name + "_collar", rows, cr, r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        for u, f in self.arms:                                   # cuffs
            D.loft(name + "_cuff", [[(C(a) * w, S(a) * w, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, w in ((-0.170, 0.036), (-0.172, 0.043), (-0.200, 0.044), (-0.234, 0.043), (-0.238, 0.034))], cr, f)

    def _apron(self, m, name):
        r = self.root
        rows = []
        for z, w, d, op in ((0.50, 0.322, 0.272, 74), (0.62, 0.292, 0.240, 76), (0.80, 0.240, 0.194, 76), (0.93, 0.190, 0.154, 74), (1.000, 0.168, 0.136, 70)):
            rows.append([(C(a) * w * (1 + 0.02 * S(a * 11 + 4 * z)), S(a) * d * (1 + 0.02 * S(a * 11 + 4 * z)) - 0.002, z) for a in [math.radians(-90 - op + 2 * op * i / 60) for i in range(61)]])
        o = D.loft(name + "_apron", rows, m["apron"], self.low, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        rows = []
        for z, w, d, op in ((0.985, 0.172, 0.140, 56), (1.08, 0.176, 0.146, 46), (1.18, 0.192, 0.142, 36)):
            rows.append([(C(a) * w, S(a) * d - 0.002, z) for a in [math.radians(-90 - op + 2 * op * i / 40) for i in range(41)]])
        o = D.loft(name + "_bib", rows, m["apron"], r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        D.loft(name + "_tie", [[(C(t) * (0.176 + g), S(t) * (0.143 + g), z) for t in [2 * PI * i / 70 for i in range(70)]] for z, g in ((0.972, -0.002), (0.974, 0.003), (0.998, 0.004), (1.000, -0.002))], m["apron"], r)
        for s in (-1, 1):
            D.tube(name + "_strap", [Vector((s * 0.105, -0.126, 1.178)), Vector((s * 0.110, -0.098, 1.262)), Vector((s * 0.095, 0.0, 1.318)), Vector((s * 0.080, 0.100, 1.240)), Vector((s * 0.040, 0.142, 1.05)), Vector((s * 0.015, 0.148, 0.985))], 0.011, m["apron"], r, flat=0.8)
            D.tube(name + "_bow", [Vector((0, 0.150, 0.985)), Vector((s * 0.060, 0.176, 1.022)), Vector((s * 0.085, 0.180, 0.975)), Vector((s * 0.040, 0.166, 0.960)), Vector((0, 0.150, 0.980))], 0.009, m["apron"], r, flat=0.75)
            D.tube(name + "_bow", [Vector((0, 0.150, 0.985)), Vector((s * 0.026, 0.176, 0.90)), Vector((s * 0.040, 0.196, 0.78))], 0.010, m["apron"], r, flat=0.8)

    def unmask(self, k, drop=0.0):
        """0 on; 1 pulled down under her chin."""
        self.mask.rotation_euler = (0.20 * k, 0, 0)
        self.mask.location = self.hc + Vector((0.0765, 0.004 - 0.016 * S(PI * min(1, k)) - 0.016 * k, -0.024 - 0.100 * k))

    def stand(self, M, s=1.0, lean=0.0, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None, sway=0.0, twist=0.0):
        """M: where the feet are, no scale. lean: forward from the hips. hands: world matrices."""
        A, self.A = self.A, self.A * s
        X = M @ Matrix.Scale(s, 4)
        self.low.matrix_world = X
        if step is not None:
            ph = step / 0.31 * PI / 2
            X = X @ tr((0.008 * S(ph), 0, 0.010 * abs(C(ph))))
            for lg, q in zip(self.legs, (0, PI)):
                lg.rotation_euler.x = 0.26 * S(ph + q)
        else:
            for lg in self.legs:
                lg.rotation_euler.x = 0
        self.low.matrix_world = X
        T_ = X @ tr((0, 0, WAIST)) @ rot(twist, 4, "Z") @ rot(sway, 4, "Y") @ rot(lean, 4, "X") @ tr((0, 0, -WAIST))
        legs, self.legs = self.legs, []
        self.pose(T_, nod, turn, tilt, hands, hint, None)
        self.legs, self.A = legs, A
        for h in self.hands:
            h.root.matrix_world = h.root.matrix_world @ Matrix.Scale(s, 4)
        for a in self.arms:
            for e in a:
                e.matrix_world = e.matrix_world @ Matrix.Scale(s, 4)
        if self.kind == "coat":
            for q, v in zip(self.wind[2:], (nod + 0.30 * lean, turn, tilt + 0.6 * sway)):
                q.value = v
        self.T_ = T_

    def frame(self, M, s=1.0, lean=0.0, sway=0.0, twist=0.0):
        """Where the upper body will be: for hands that have to touch it."""
        return M @ Matrix.Scale(s, 4) @ tr((0, 0, WAIST)) @ rot(twist, 4, "Z") @ rot(sway, 4, "Y") @ rot(lean, 4, "X") @ tr((0, 0, -WAIST))

    def blow(self, t, k=1.0):
        a = 0.45 + 0.30 * S(t * 0.9) + 0.18 * S(t * 2.3 + 1)
        self.wind[0].value, self.wind[1].value = k * a, k * (0.6 * S(t * 1.7) + 0.4 * S(t * 3.1 + 2))

    def eyes(self):
        """The middle between her eyes, in the world."""
        M = self.T_ @ tr(self.head.location) @ self.head.rotation_euler.to_matrix().to_4x4()
        return M @ (self.hc + Vector((0, -0.085, 0.010)))

    def on_face(self, a, z, off=0.0):
        M = self.T_ @ tr(self.head.location) @ self.head.rotation_euler.to_matrix().to_4x4()
        return M @ self.skin.at(a, z, off)

    def hide(self):
        for e in (self.root, self.low, *[x for a in self.arms for x in a], *[h.root for h in self.hands]):
            e.matrix_world = FAR
        self.T_ = FAR

    def all(self):
        return [o for r in [self.root, self.low, *[x for a in self.arms for x in a], *[h.root for h in self.hands]] for o in fam(r) if o.type != "EMPTY"]


def tip(h, q=0, back=0.004):
    """The end of finger q (0 index .. 3 little) in the hand's own space, for the curls it has now."""
    P = np.empty(3 * len(h.me.vertices), np.float32)
    h.me.vertices.foreach_get("co", P)
    n = h.NS * h.NA
    r = P.reshape(-1, 3)[(q + 1) * n - 3 * h.NA:(q + 1) * n].mean(0)
    return Vector(r.tolist())


def touch(h, at, F, n, q=0, s=1.0):
    """A hand matrix (unscaled) that brings finger q's end to a point. The hand is scaled by s afterwards."""
    M = B.grip((0, 0, 0), F, n)
    return tr(Vector(at) - M.to_3x3() @ (tip(h, q) * s)) @ M


def shears(m, name="shears"):
    """Tailor's shears, 32 cm. The loops are at the origin, the blades run along +Z; open(k)."""
    e = H.empty(name)
    hs = []
    for s in (-1, 1):
        h = H.empty(name + "_h", e, (0, s * 0.0018, 0.105))
        bl = [[(s * x, s * y, z) for x, y, z in r_] for r_ in (
            [(-0.010, 0, 0.000), (0.011, 0, 0.000), (0.011, 0.0032, 0.000), (-0.010, 0.0032, 0.000)],
            [(-0.012, 0, 0.020), (0.010, 0, 0.020), (0.010, 0.0032, 0.020), (-0.012, 0.0030, 0.020)],
            [(-0.013, 0, 0.100), (0.003, 0, 0.100), (0.002, 0.0026, 0.100), (-0.011, 0.0022, 0.100)],
            [(-0.0085, 0, 0.170), (0.0005, 0, 0.170), (0.0002, 0.0018, 0.170), (-0.0072, 0.0014, 0.170)],
            [(-0.0008, 0, 0.215), (0.0004, 0, 0.215), (0.0002, 0.0006, 0.215), (-0.0006, 0.0004, 0.215)])]
        o = D.loft(name + "_bl", bl, m["steelb"], h)
        o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
        D.tube(name + "_arm", [Vector((0, s * 0.0016, 0.004)), Vector((s * 0.010, s * 0.0016, -0.030)), Vector((s * 0.019, s * 0.0016, -0.055))], 0.0062, m["enamel"], h)
        ring = [Vector((s * 0.032 + C(a) * 0.0200, s * 0.0016, -0.088 + S(a) * 0.036)) for a in [2 * PI * i / 24 for i in range(25)]]
        E.tubes(name + "_loop", [[tuple(p) for p in ring]], 0.0052, m["enamel"], h, 10)
        hs.append(h)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0062, depth=0.012, location=(0, 0, 0.105), rotation=(PI / 2, 0, 0))
    o = bpy.context.object
    o.name, o.parent = name + "_screw", e
    o.data.materials.append(m["gold"])

    def set_(M=None, k=0.0):
        e.matrix_world = M if M is not None else FAR
        hs[0].rotation_euler.y, hs[1].rotation_euler.y = 0.22 * k, -0.22 * k
    set_()
    return set_


# ---------------------------------------------------------------- the children
def schoolhat(name, m, par, hc, seed=1):
    """A round hat with a soft brim."""
    hc = Vector(hc)
    pr = [(0.150, 0.004), (0.149, 0.030), (0.142, 0.060), (0.124, 0.086), (0.090, 0.1010), (0.060, 0.1045), (0.050, 0.1080), (0.046, 0.1120), (0.030, 0.142), (0.024, 0.156), (0.022, 0.158)]
    rows = []
    for z, w in pr:
        rows.append([tuple(Vector((C(a) * w * (1 + 0.010 * noise.noise((C(a) * 2, S(a) * 2, z * 20 + seed))), S(a) * w * 1.13 + 0.004, z - 0.006 * max(0, S(a)) * (w > 0.12))) + hc) for a in [2 * PI * i / 72 for i in range(72)]])
    o = D.loft(name + "_hat", rows, m["hatm"], par, cap=False)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    bm.faces.new([bm.verts[i] for i in range(72)])
    bm.to_mesh(o.data)
    bm.free()
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
    o.modifiers["t"].offset = 1
    D.loft(name + "_band", [[tuple(Vector((C(a) * w, S(a) * w * 1.13 + 0.004, z)) + hc) for a in [2 * PI * i / 60 for i in range(60)]] for z, w in ((0.047, 0.1105), (0.048, 0.1150), (0.061, 0.1125), (0.062, 0.1080))], m["skirtn"], par, cap=False)


class Teacher(R.Girl):
    """She walks them home: a brown suit, a white collar, a yellow flag."""

    def __init__(self, m, name="teach", seed=9):
        super().__init__(dict(m, skin=m["momskin"], dress=m["suit"], knit=m["skirtn"], linen=m["sockw"], hair=m["black"], shoe=m["enamel"]), name, False, False, {}, seed)
        for o in self.short:
            bpy.data.objects.remove(o)
        self.short = []
        for o in self.cardi + self.long:
            o.hide_render = False
        self.locks = IW.bob(name + "_bob", self.head, self.hc, m["black"], cut=-0.070, fringe=0.052, seed=seed, n=3600, puff=1.06, part=0.75)
        e = self.flag = H.empty(name + "_flag")
        D.tube(name + "_stick", [Vector((0, 0, -0.10)), Vector((0, 0, 0.2)), Vector((0, 0, 0.62))], 0.007, m["cream"], e)
        self.wave = []
        nx, nz_ = 24, 14
        f = lambda t: [(0.008 + 0.34 * i / (nx - 1), 0.030 * S(i * 0.42 - t) * i / (nx - 1), 0.36 + 0.25 * j / (nz_ - 1) - 0.02 * i / (nx - 1)) for j in range(nz_) for i in range(nx)]    # noqa: E731
        self.f = f
        self.cloth = E.solid(name + "_cloth", np.array(f(0)), [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz_ - 1) for i in range(nx - 1)], m["flag"], e)

    def walk(self, x, y, step, t, s=1.06):
        A, self.A = self.A, self.A * s
        M = tr((x, y, 0)) @ Matrix.Scale(s, 4)
        g = M @ Vector((-0.27, -0.20, 1.16))
        F = Vector((0.30, -0.85, 0.25))
        self.pose(M, 0.04, 0.10 * S(t * 1.3), 0.0, (B.grip(g, F, (0.95, 0.1, 0.1)), None), step=step / s)
        self.hands[0].set([0.85] * 4, 0.5)
        self.A = A
        for h in self.hands:
            h.root.matrix_world = h.root.matrix_world @ Matrix.Scale(s, 4)
        for a in self.arms:
            for e in a:
                e.matrix_world = e.matrix_world @ Matrix.Scale(s, 4)
        self.flag.matrix_world = tr(self.hands[0].root.matrix_world @ Vector((0.0, -0.030, 0.070))) @ rot(-0.10 + 0.04 * S(t * 3), 4, "Y") @ rot(0.12, 4, "X")
        self.cloth.data.vertices.foreach_set("co", np.array(self.f(t * 7), np.float32).ravel())
        self.cloth.data.update()

    def hide(self):
        super().hide()
        self.flag.matrix_world = FAR


class Pupil(Q.Kid):
    """A child on the way home, 1979: yellow hat, leather satchel, a cardigan. hair: "bob" or "crop"; k: size."""

    def __init__(self, m, name, k=0.72, hair="bob", top="kids1", bag="rand_r", seed=1, skirt=True, hat=True):
        mm = dict(m, dress=m["skirtn"], knit=m[top], linen=m["sockw"], hair=m["black"], shoe=m["enamel"])
        R.Girl.__init__(self, dict(mm, skin=m["kid"]), name, False, False, {}, seed, 0.0013)
        self.k, self.big, self.hood = k, 1.20, False
        self.jaw, self.msm, self.mop = Q.speech(self.head, self.hc)
        for o in self.short:
            bpy.data.objects.remove(o)
        self.short = []
        for o in self.cardi + self.long:
            o.hide_render = False
        for o in self.head.children_recursive:
            if o.name.startswith(("w_eye", "h_eye")) and o.type == "EMPTY":
                o.scale = (1.36, 1.06, 1.36)
                o.location += Vector((0, 0.0020, -0.002))
        self.hair = {}
        self.locks = IW.bob(name + "_bowl", self.head, self.hc, m["black"], cut=-0.040, fringe=0.040, seed=seed, n=3600, puff=0.97, part=0.80) if hair == "crop" else IW.bob(name + "_bob", self.head, self.hc, m["black"], cut=-0.088, fringe=0.034, seed=seed, n=3600)
        hc, r = self.hc, self.root
        if hat:
            schoolhat(name, m, self.head, hc, seed)
        if hat:
            for s in (-1, 1):                                    # elastic under the chin
                D.tube(name + "_elastic", [hc + Vector((s * 0.0965, -0.020, 0.046)), hc + Vector((s * 0.0900, -0.030, -0.030)), hc + Vector((s * 0.050, -0.052, -0.104)), hc + Vector((0, -0.062, -0.124))], 0.0011, m["sockw"], self.head)
        # the satchel: a stiff box with a lid that comes round over it
        b = m[bag]
        bx(name + "_rand", (0, 0.200, 1.075), (0.255, 0.130, 0.300), b, r, 0.022)
        rows = []
        for q, (y, z) in enumerate(((0.118, 1.236), (0.150, 1.246), (0.215, 1.242), (0.262, 1.222), (0.276, 1.180), (0.277, 1.05), (0.274, 0.930), (0.262, 0.914))):
            rows.append([(x * (0.137 + 0.002 * S(q)), y, z) for x in np.linspace(-1, 1, 12)])
        o = D.loft(name + "_flap", rows, b, r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        for s in (-1, 1):
            D.tube(name + "_rstrap", [Vector((s * 0.085, 0.130, 1.225)), Vector((s * 0.098, 0.040, 1.328)), Vector((s * 0.108, -0.070, 1.290)), Vector((s * 0.112, -0.138, 1.180)), Vector((s * 0.140, -0.110, 1.040)), Vector((s * 0.160, 0.010, 0.965)), Vector((s * 0.118, 0.150, 0.945))], 0.016, b, r, flat=0.80)
            bx(name + "_rivet", (s * 0.100, 0.282, 1.10), (0.010, 0.006, 0.150), m["gold"], r, 0.002)
        bx(name + "_lock", (0, 0.270, 0.918), (0.036, 0.018, 0.022), m["gold"], r, 0.004)
        for s, lg in zip((-1, 1), self.legs):
            D.loft(name + "_sock", [[(s * 0.075 + C(a) * w, 0.013 + S(a) * w, z - 0.70) for a in [2 * PI * i / 24 for i in range(24)]] for z, w in ((0.050, 0.036), (0.12, 0.036), (0.24, 0.047), (0.345, 0.052), (0.350, 0.053), (0.352, 0.046))], m["sockw"], lg)

    def eyes(self, x, y, turn=0.0, z=0.0):
        return Vector((x, y, z)) + rot(turn, 4, "Z") @ Vector((0, -0.09, 1.47)) * self.k


# ================================================================ the evening
Z.SKIES.update(
    tasogare=(((1.00, 0.36, 0.17), (0.98, 0.23, 0.24), (0.55, 0.13, 0.34), (0.105, 0.075, 0.245)), ((0.92, 0.27, 0.30), (0.74, 0.17, 0.36), (0.34, 0.105, 0.36), (0.075, 0.070, 0.225)), ((1.00, 0.30, 0.20), (0.86, 0.20, 0.30)), 0.90, 0.80, 0.0, 0.0),
    yoi=(((0.62, 0.150, 0.160), (0.42, 0.090, 0.200), (0.150, 0.055, 0.200), (0.022, 0.030, 0.105)), ((0.34, 0.085, 0.180), (0.24, 0.062, 0.190), (0.090, 0.045, 0.170), (0.018, 0.026, 0.095)), ((0.44, 0.095, 0.130), (0.24, 0.060, 0.130)), 0.90, 0.75, 0.35, 0.0))
RW, WX = 1.62, 1.98                                             # half the asphalt; the walls
POLES = (-14.0, -5.2, 3.6, 12.4, 21.2)                           # all on the right-hand side
ENDY = -16.4                                                     # the wall across the end; the side street leaves to the left (-X) between -15.9 and -12.6
SIDE = (-15.9, -12.6)
KX = 80.0                                                        # the kitchen


def up(y):
    """The lane climbs behind the second lamp."""
    u = max(0.0, y - 8.0)
    return 0.105 * (u - 2.0 * (1 - math.exp(-u / 2.0)))


def streetmats():
    a = air
    N = lambda n, *q, **k: a(D.mat(n, *q, **k))    # noqa: E731
    m = {}
    m.update(road=N("y_road", (0.105, 0.098, 0.105), 0.88, (0.066, 0.062, 0.068), 22, 0.35), patch=N("y_patch", (0.062, 0.058, 0.064), 0.9, (0.042, 0.040, 0.045), 60, 0.5), paint=N("y_paint", (0.62, 0.60, 0.55), 0.8, (0.30, 0.285, 0.27), 34, 0.3),
             lid=N("y_lid", (0.330, 0.315, 0.300), 0.95, (0.225, 0.212, 0.205), 9, 0.4), iron=N("y_iron", (0.075, 0.066, 0.062), 0.55, (0.045, 0.036, 0.032), 40, 0.5), pole=N("y_pole", (0.360, 0.345, 0.325), 0.9, (0.275, 0.262, 0.250), 6, 0.25),
             plaster=N("y_plaster", (0.560, 0.500, 0.415), 0.95, (0.455, 0.400, 0.325), 1.6, 0.15), mortar=N("y_mortar", (0.445, 0.455, 0.440), 0.95, (0.350, 0.360, 0.350), 1.4, 0.25), wood=N("y_wood", (0.125, 0.074, 0.046), 0.85, (0.070, 0.041, 0.026), 14, 0.5),
             tin=N("y_tin", (0.220, 0.255, 0.265), 0.55, (0.170, 0.120, 0.095), 2.2, 0.2), tileb=N("y_tileb", (0.150, 0.165, 0.190), 0.42, (0.092, 0.102, 0.122), 5, 0.15), tiler=N("y_tiler", (0.285, 0.110, 0.072), 0.5, (0.185, 0.068, 0.045), 5, 0.15),
             sash=N("y_sash", (0.420, 0.430, 0.430), 0.4), dark=N("y_dark", (0.012, 0.011, 0.014), 0.9), wire=D.mat("y_wire", (0.010, 0.008, 0.012), 0.9), can=N("y_can", (0.300, 0.310, 0.320), 0.5, (0.230, 0.235, 0.240), 5, 0.1),
             white=N("y_white", (0.70, 0.68, 0.63), 0.5), insul=N("y_insul", (0.55, 0.53, 0.50), 0.25), yellow=N("y_yellow", (0.80, 0.50, 0.03), 0.55, (0.62, 0.36, 0.02), 12, 0.1), orange=N("y_orange", (0.90, 0.255, 0.030), 0.4, (0.78, 0.195, 0.022), 14, 0.1),
             red=N("y_red", (0.560, 0.030, 0.024), 0.38, (0.420, 0.020, 0.018), 9, 0.12), pot=N("y_pot", (0.42, 0.185, 0.100), 0.9, (0.31, 0.125, 0.066), 10, 0.2), leaf=N("y_leaf", (0.060, 0.110, 0.042), 0.55, (0.032, 0.064, 0.026), 3, 0.1), bark=N("y_bark", (0.105, 0.075, 0.056), 0.95, (0.062, 0.043, 0.032), 20, 0.5),
             moss=N("y_moss", (0.085, 0.110, 0.045), 1.0), futon=N("y_futon", (0.62, 0.40, 0.36), 0.95, (0.52, 0.31, 0.28), 12), sheet=N("y_sheet", (0.72, 0.68, 0.64), 0.95, (0.60, 0.56, 0.53), 10), vend=N("y_vend", (0.62, 0.62, 0.58), 0.35, (0.54, 0.54, 0.51), 6, 0.05), hill=D.mat("y_hill", (0.02, 0.01, 0.02), 1.0))
    mir = m["mirror"] = D.mat("y_mirror", (0.88, 0.88, 0.90), 0.012)
    BI._metal(mir, 1.0)
    # concrete blocks
    q = m["block"] = N("y_block", (0.345, 0.325, 0.315), 0.95, (0.245, 0.228, 0.225), 3.2, 0.35)
    nt = q.node_tree
    bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src = bs.links[0].from_socket
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sp, ad, cb, br, mx = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeCombineXYZ"), nt.nodes.new("ShaderNodeTexBrick"), nt.nodes.new("ShaderNodeMix")
    L = nt.links.new
    L(tc.outputs["Object"], sp.inputs[0]), L(sp.outputs["X"], ad.inputs[0]), L(sp.outputs["Y"], ad.inputs[1]), L(ad.outputs[0], cb.inputs[0]), L(sp.outputs["Z"], cb.inputs[1]), L(cb.outputs[0], br.inputs["Vector"])
    br.offset = 0.5
    for k, v in (("Scale", 1.0), ("Brick Width", 0.40), ("Row Height", 0.20), ("Mortar Size", 0.0065), ("Mortar Smooth", 0.35)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (1, 1, 1, 1), (0.80, 0.79, 0.80, 1), (0.40, 0.38, 0.40, 1)
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    ia, ib = [i for i in mx.inputs if i.type == "RGBA"]
    L(src, ia), L(br.outputs["Color"], ib), L([o for o in mx.outputs if o.type == "RGBA"][0], bs)
    for n, c, k in (("winw", (1.0, 0.60, 0.24), 2.6), ("winy", (1.0, 0.74, 0.40), 2.2), ("winb", (0.52, 0.72, 1.0), 1.3), ("lamp", (1.0, 0.50, 0.14), 26.0), ("vlit", (0.78, 0.93, 1.0), 4.0), ("canr", (0.95, 0.12, 0.06), 1.0), ("cang", (0.10, 0.60, 0.25), 1.0), ("cany", (1.0, 0.70, 0.10), 1.0), ("canb", (0.12, 0.30, 0.85), 1.0)):
        m[n], m[n + "k"] = V.emit("y_" + n, c, k)
    return m


def tiled(name, w, ln, m, par, M):
    """A slope of roof tiles: w wide (local X), ln long down the slope (local Y, from the ridge), with the ridge at the origin."""
    nx, ny = int(w / 0.27) * 8, int(ln / 0.24) * 5
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(0, ln, ny))
    p = (x / 0.27) % 1.0
    wave = 0.030 * np.cos(2 * PI * p) + 0.010 * np.cos(4 * PI * p)
    q = (y / 0.24) % 1.0
    step = 0.020 * q
    z = wave + step
    v = np.stack([x, y, z], -1).reshape(-1, 3)
    i = np.arange(nx * ny).reshape(ny, nx)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist()
    o = E.solid(name, v, f, m, par)
    o.matrix_local = M
    return o


class House:
    """A two-storey house of the time. Its front looks to +X (side = -1: it stands on the left) or to -X."""

    def __init__(self, m, side, y, w, seed, front=2.75, h1=2.65, h2=2.35, wall="plaster", roof="tileb", lit=("winw", None, "winy", None)):
        rng = random.Random(seed)
        r = self.root = H.empty("y_house", None, (side * front, y, up(y)))
        r.rotation_euler.z = 0 if side < 0 else PI               # local +X looks at the lane
        d = 5.2
        x1 = 0.0
        # ground floor, a skirt of dark boards, the upper floor a little back
        bx("y_h1", (x1 - d / 2, 0, h1 / 2), (d, w, h1), m[wall], r, 0.01)
        bx("y_hb", (x1 - d / 2, 0, 0.42), (d + 0.03, w + 0.03, 0.84), m["wood"], r, 0.006)
        for k in range(int(w / 0.18)):
            bx("y_hbt", (x1 + 0.024, -w / 2 + 0.09 + 0.18 * k, 0.42), (0.020, 0.022, 0.84), m["wood"], r, 0.003)
        bk = 0.75
        bx("y_h2", (x1 - bk - (d - bk) / 2, 0, h1 + h2 / 2), (d - bk, w - 0.3, h2), m[wall], r, 0.01)
        # the small roof between the floors, the great roof on top
        a = math.radians(24)
        tiled("y_t0", w + 0.5, 1.45, m[roof], r, Matrix.Translation((x1 - bk + 0.02, 0, h1 + 0.46)) @ rot(-PI / 2, 4, "Z") @ rot(-a, 4, "X"))
        top = h1 + h2 + 1.18
        for s in (1, -1):
            tiled("y_t1", w + 0.7, 3.05, m[roof], r, Matrix.Translation((x1 - bk - (d - bk) / 2, 0, top)) @ rot(-s * PI / 2, 4, "Z") @ rot(-a, 4, "X"))
        D.tube("y_ridge", [Vector((x1 - bk - (d - bk) / 2, -w / 2 - 0.36, top + 0.05)), Vector((x1 - bk - (d - bk) / 2, 0, top + 0.05)), Vector((x1 - bk - (d - bk) / 2, w / 2 + 0.36, top + 0.05))], 0.10, m[roof], r)
        gx = x1 - bk - (d - bk) / 2
        for s in (-1, 1):                                       # gables
            yy = s * (w - 0.3) / 2
            E.solid("y_gab", np.array([(gx - (d - bk) / 2, yy, h1 + h2), (gx + (d - bk) / 2, yy, h1 + h2), (gx, yy, top - 0.03)]), [(0, 1, 2)], m[wall], r, False)
        bx("y_eave", (x1 + 0.52, 0, h1 - 0.10), (0.06, w + 0.5, 0.08), m["wood"], r, 0.004)
        # windows: two up, two down
        self.win = []
        for k, (yy, zz, ww, hh, xx) in enumerate(((-w * 0.24, 1.50, 1.45, 1.05, x1), (w * 0.27, 1.50, 1.10, 0.80, x1), (-w * 0.22, h1 + 1.36, 1.55, 1.10, x1 - bk), (w * 0.24, h1 + 1.36, 1.30, 1.10, x1 - bk))):
            li = lit[k % len(lit)]
            bx("y_win", (xx + 0.012, yy, zz), (0.03, ww, hh), m[li] if li else m["dark"], r, 0.002)
            for s in (-1, 1):
                bx("y_sashv", (xx + 0.040, yy + s * ww / 2, zz), (0.05, 0.05, hh + 0.06), m["sash"], r, 0.004), bx("y_sashh", (xx + 0.040, yy, zz + s * hh / 2), (0.05, ww + 0.06, 0.05), m["sash"], r, 0.004)
            bx("y_sashv", (xx + 0.036, yy, zz), (0.04, 0.045, hh), m["sash"], r, 0.004)
            if li:                                              # somebody's curtain, somebody's lattice
                if rng.random() < 0.6:
                    for q in range(7):
                        bx("y_lat", (xx + 0.075, yy - ww / 2 + ww * (q + 0.5) / 7, zz), (0.018, 0.022, hh + 0.1), m["wood"], r, 0.002)
                else:
                    bx("y_cur", (xx + 0.031, yy - ww * 0.36, zz), (0.006, ww * 0.26, hh * 0.98), m["futon"], r, 0.001)
        # upstairs: a rail with the washing nobody brought in
        zz = h1 + 0.92
        for s in (0, 1):
            bx("y_rail", (x1 - bk + 0.42, 0, zz - 0.32 * s), (0.030, w * 0.78, 0.030), m["sash"], r, 0.004)
        for k in range(9):
            bx("y_railv", (x1 - bk + 0.42, w * 0.78 * (k / 8 - 0.5), zz - 0.20), (0.022, 0.022, 0.46), m["sash"], r, 0.003)
        if rng.random() < 0.8:
            y0, ww = rng.uniform(-0.8, 0.5), rng.uniform(0.9, 1.3)
            f = lambda u, v, y0=y0, ww=ww: (x1 - bk + 0.42 + 0.045 * np.cos(np.clip(v * 2.2, 0, 1) * PI) + 0.02 * np.sin(u * 7 + v * 2) * v, y0 + (u - 0.5) * ww, zz + 0.03 - np.maximum(0, v - 0.10) * 0.82)    # noqa: E731
            o = V.grid("y_futon", 24, 24, f, m["futon" if rng.random() < 0.5 else "sheet"])
            o.parent = r
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.035


def bush(rng, m, n=900, r=(0.5, 0.5, 0.45)):
    """Leaves in a lump, one mesh."""
    P = np.random.default_rng(rng.randrange(9999))
    d = P.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    lump = np.array([1 + 0.38 * noise.noise(tuple(2.0 * q)) for q in d])
    c = d * (P.uniform(0.55, 1.0, n) ** 0.5 * lump)[:, None] * np.array(r)
    t = P.normal(size=(n, 3)) + d * 0.8
    t /= np.linalg.norm(t, axis=1)[:, None]
    s = np.cross(t, P.normal(size=(n, 3)))
    s /= np.linalg.norm(s, axis=1)[:, None]
    ln, w = P.uniform(0.045, 0.080, n)[:, None], P.uniform(0.016, 0.028, n)[:, None]
    v = np.stack([c - t * ln, c + s * w, c + t * ln, c - s * w], 1).reshape(-1, 3)
    me = bpy.data.meshes.new("y_bushm")
    me.from_pydata(v.tolist(), [], np.arange(4 * n).reshape(n, 4).tolist())
    me.materials.append(m["leaf"])
    return me


class Street:
    def __init__(self, sc, m, seed=11):
        rng = random.Random(seed)
        self.m, before = m, set(bpy.data.objects)
        r = self.root = H.empty("y_street")
        ups = np.vectorize(up)
        nz = lambda X, Y: 0.010 * V.nz(X, Y, 0.7, 3.0) + 0.004 * V.nz(X, Y, 3.0, 5.0)    # noqa: E731

        def ground(u, v):
            X, Y = -RW - 0.02 + (2 * RW + 0.04) * u, ENDY + (46 - ENDY) * v
            return X, Y, ups(Y) + 0.018 * (1 - (X / RW) ** 2) + nz(X, Y)
        self._p(V.grid("y_road", 30, 420, ground, m["road"]))
        self._p(V.grid("y_road2", 200, 40, lambda u, v: (-RW - 26 * u, SIDE[0] - 0.5 + (SIDE[1] - SIDE[0] + 0.9) * v, 0.006 + nz(u * 26, v * 3)), m["road"]))
        self._p(V.grid("y_dirt", 40, 60, lambda u, v: (-40 + 80 * u, -40 + 100 * v, ups(-40 + 100 * v) - 0.035), m["lid"]))
        for x, y, w, h in ((-0.55, 1.1, 0.9, 1.9), (0.62, -8.4, 0.8, 2.6), (0.2, 7.0, 1.3, 1.0)):      # where they dug it up once
            self._p(V.grid("y_patch", 20, 30, lambda u, v, x=x, y=y, w=w, h=h: (x + (u - 0.5) * w, y + (v - 0.5) * h, 0.0215 + 0.018 * (1 - ((x + (u - 0.5) * w) / RW) ** 2) + nz(x + (u - 0.5) * w, y + (v - 0.5) * h) - 0.016), m["patch"]))
        for x in (-1.28, 1.28):                                  # white lines, worn
            for k in range(34):
                y0 = -12.2 + 1.5 * k
                y1 = y0 + 1.5 * rng.uniform(0.90, 1.0)
                if x < 0 and y0 < -12:
                    continue
                self._p(V.grid("y_line", 3, 8, lambda u, v, y0=y0, y1=y1, x=x: (x + (u - 0.5) * 0.10, y0 + (y1 - y0) * v, ups(y0 + (y1 - y0) * v) + 0.018 * (1 - (x / RW) ** 2) + nz(x + (u - 0.5) * 0.10, y0 + (y1 - y0) * v) + 0.0035), m["paint"]))
        for s in (-1, 1):                                        # concrete lids over the gutters
            for k in range(88):
                y = ENDY + 0.25 + 0.62 * k
                if s < 0 and SIDE[0] - 0.1 < y < SIDE[1] + 0.1:
                    continue
                o = bx("y_lid", (s * (RW + 0.17), y, up(y) + 0.004 + rng.uniform(-0.004, 0.004)), (0.33, 0.605, 0.055), m["lid"], r, 0.006, (math.atan(0.105) * (y > 11), rng.uniform(-0.008, 0.008), 0))
                if k % 2:
                    bx("y_slot", (s * (RW + 0.17), y + 0.30, up(y) + 0.033), (0.12, 0.030, 0.004), m["dark"], r, 0.001)
        for x, y in ((0.35, -2.2), (-0.7, 9.6), (0.1, -10.2)):    # manholes
            for rr, dz, q in ((0.33, 0.0285, "lid"), (0.30, 0.032, "iron")):
                bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rr, depth=0.01, location=(x, y, up(y) + dz - 0.004))
                o = bpy.context.object
                o.name, o.parent = "y_hole", r
                o.data.materials.append(m[q])
            for a in range(10):
                bx("y_holer", (x + C(a * 0.628) * 0.20, y + S(a * 0.628) * 0.20, up(y) + 0.0345), (0.10, 0.018, 0.006), m["iron"], r, 0.002, (0, 0, a * 0.628))
        # ---- block walls, in steps up the hill
        self.obs = []
        for s in (-1, 1):
            y = ENDY - 0.2 if s > 0 else SIDE[1]
            k = 0
            while y < 44:
                ln = 4.0 if k % 3 else 3.2
                hgt = (1.62, 1.42, 1.82, 1.62)[(k + (s > 0)) % 4]
                gate_ = (k % 4 == 2)
                y1 = y + ln
                z = up(y) if y1 > 9 else 0.0
                if gate_:                                       # a gate in it: two posts, a low iron door
                    y1 = y + 1.45
                    for q in (y + 0.14, y1 - 0.14):
                        bx("y_post", (s * (WX + 0.10), q, z + 0.95), (0.30, 0.28, 1.90), m["mortar"], r, 0.012), bx("y_postc", (s * (WX + 0.10), q, z + 1.93), (0.37, 0.35, 0.07), m["lid"], r, 0.012)
                    for q in range(9):
                        bx("y_gbar", (s * (WX + 0.12), y + 0.34 + 0.097 * q, z + 0.62), (0.024, 0.022, 1.06), m["iron"], r, 0.003)
                    for q in (0.16, 1.10):
                        bx("y_gbar", (s * (WX + 0.12), y + 0.725, z + q), (0.028, 0.86, 0.030), m["iron"], r, 0.003)
                    bx("y_plate", (s * (WX - 0.052), y1 - 0.14, z + 1.42), (0.012, 0.075, 0.20), m["white"], r, 0.003)
                else:
                    o = bx("y_wall", (s * (WX + 0.06), (y + y1) / 2, z + hgt / 2 - 0.25), (0.12, ln, hgt + 0.5), m["block"], r, 0.004)
                    bx("y_cap", (s * (WX + 0.06), (y + y1) / 2, z + hgt + 0.022), (0.18, ln + 0.01, 0.055), m["lid"], r, 0.012)
                    for q in range(1, int(ln / 0.8)):             # blocks with a pattern of holes
                        c = Vector((s * (WX - 0.002), y + 0.8 * q, z + hgt - 0.31))
                        for a in range(4):
                            bx("y_open", c + Vector((0, 0.075 * C(a * PI / 2 + PI / 4), 0.052 * S(a * PI / 2 + PI / 4))), (0.012, 0.085, 0.050), m["dark"], r, 0.004, (0.5 * (1 if a % 2 else -1), 0, 0))
                y, k = y1, k + 1
        for y, x0, x1 in ((ENDY, -28, 2.2), (SIDE[1] + 0.06, -28, -WX)):       # the end of the lane and the side street
            bx("y_wall", ((x0 + x1) / 2, y - 0.06, 0.60), (x1 - x0, 0.12, 2.1), m["block"], r, 0.004), bx("y_cap", ((x0 + x1) / 2, y - 0.06, 1.672), (x1 - x0, 0.18, 0.055), m["lid"], r, 0.012)
        # ---- houses
        self.houses = []
        kinds = (("plaster", "tileb", ("winw", None, None, "winy")), ("mortar", "tiler", (None, "winy", "winw", None)), ("tin", "tileb", (None, "winb", None, "winw")), ("plaster", "tiler", ("winy", None, "winb", None)))
        for s, y, w, k in ((-1, -8.2, 6.4, 0), (-1, -0.6, 6.0, 1), (-1, 6.6, 6.2, 2), (-1, 14.2, 6.4, 3), (-1, 22.0, 6.2, 0), (-1, 30, 6.4, 1), (1, -12.6, 6.2, 3), (1, -5.0, 6.2, 2), (1, 2.6, 6.4, 0), (1, 10.2, 6.0, 1), (1, 18.0, 6.4, 2), (1, 26, 6.2, 3)):
            wl, rf, li = kinds[k]
            self.houses.append(House(m, s, y, w, 7 * len(self.houses) + 3, 3.05 + 0.35 * (k % 2), wall=wl, roof=rf, lit=li))
        for x, y, w, k in ((0.6, -20.3, 6.4, 1), (-6.6, -20.6, 6.2, 2), (-13.6, -20.4, 6.4, 0)):       # those that look up the lane from its end
            wl, rf, li = kinds[k]
            h = House(m, 1, 0, w, 90 + k, wall=wl, roof=rf, lit=li)
            h.root.location, h.root.rotation_euler = (x, y + 1.6, 0), (0, 0, PI / 2)
            self.houses.append(h)
        for x, y, w, k in ((-6.4, -8.6, 5.6, 3), (-13, -8.4, 6.0, 1)):
            wl, rf, li = kinds[k]
            h = House(m, 1, 0, w, 120 + k, wall=wl, roof=rf, lit=li)
            h.root.location, h.root.rotation_euler = (x, y - 2.4, 0), (0, 0, -PI / 2)
            self.houses.append(h)
        # ---- poles and wires
        self.lamps, tops = [], []
        self.lamp_at = []
        for k, y in enumerate(POLES):
            self._pole(sc, y, k, tops)
        tops.insert(0, [Vector((p.x - 0.4, -26.0, p.z)) for p in tops[0]])
        tops.append([Vector((p.x, 33.0, p.z + 1.3)) for p in tops[-1]])
        P = []
        for a, b in zip(tops, tops[1:]):
            for i, (p, q) in enumerate(zip(a, b)):
                sag = 0.16 + 0.05 * (i % 3)
                P.append([tuple(p.lerp(q, u) - Vector((0, 0, sag * 4 * u * (1 - u)))) for u in np.linspace(0, 1, 15)])
        for k, a in enumerate(tops[1:-1]):                       # to the houses
            for q in range(3):
                p, s = a[(2 * q + 1) % len(a)], (-1, 1)[(q + k) % 2]
                e = Vector((s * 3.6, p.y + (-3.4, 2.8, 1.2)[q], up(p.y) + 4.5))
                P.append([tuple(p.lerp(e, u) - Vector((0, 0, 1.1 * u * (1 - u)))) for u in np.linspace(0, 1, 13)])
        for w0 in range(0, len(P)):
            pass
        self._p(E.tubes("y_wire", [p for i, p in enumerate(P) if i % 3], 0.0085, m["wire"], None, 5)), self._p(E.tubes("y_wire", [p for i, p in enumerate(P) if not i % 3], 0.0150, m["wire"], None, 6))
        self._mirror(m, r)
        self._post(m, r)
        self._vending(sc, m, r)
        # ---- green things over the walls, pots at their feet
        ms = [bush(rng, m, 1500, (0.75, 0.85, 0.50)) for _ in range(3)]
        for k in range(26):
            s = (-1, 1)[k % 2]
            y = -11.5 + 1.9 * k + rng.uniform(-0.6, 0.6)
            o = bpy.data.objects.new("y_bush", ms[k % 3])
            q = rng.uniform(0.7, 1.25)
            o.matrix_world = tr((s * (WX + 0.62), y, up(y) + 1.45 + 0.3 * q)) @ rot(rng.uniform(0, 6.3), 4, "Z") @ Matrix.Diagonal((q * 0.62, q, q, 1))
            o.parent = r
            sc.collection.objects.link(o)
        sm = [bush(rng, m, 260, (0.17, 0.17, 0.19)) for _ in range(2)]
        for x, y, q in ((-1.72, -3.3, 1.0), (-1.70, -2.95, 0.8), (-1.73, -2.60, 1.1), (1.74, 0.2, 0.9), (1.73, 0.55, 1.1), (-1.72, 5.3, 1.0), (-1.74, 5.7, 0.8), (1.75, -8.9, 1.0), (1.74, -9.3, 0.9), (1.75, 8.2, 1.0)):
            D.loft("y_potb", [[(x + C(a) * w * q, y + S(a) * w * q, 0.030 + z * q) for a in [2 * PI * i / 26 for i in range(26)]] for z, w in ((0.0, 0.080), (0.14, 0.108), (0.142, 0.122), (0.180, 0.124), (0.182, 0.108), (0.160, 0.104))], m["pot"], r)
            o = bpy.data.objects.new("y_potl", sm[int(q * 10) % 2])
            o.matrix_world = tr((x, y, 0.36 * q)) @ rot(q * 9, 4, "Z") @ Matrix.Scale(q * 0.95, 4)
            o.parent = r
            sc.collection.objects.link(o)
        # far away: the hill, the town, a pylon
        for y, h, sd in ((70, 15, 1.0), (-95, 11, 5.0)):
            v, f = [], []
            for i in range(120):
                x = -110 + 220 * i / 119
                v += [(x, y, -2), (x, y, h * (0.55 + 0.45 * noise.noise((x * 0.022, sd, 0)) + 0.10 * noise.noise((x * 0.11, sd, 3))))]
            self._p(E.solid("y_hill", np.array(v), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(119)], m["hillm"] if "hillm" in m else m["hill"], None))
        self.all = [o for o in bpy.data.objects if o not in before and o.type in ("MESH", "CURVE", "LIGHT")]
        bpy.context.view_layer.update()

    def _p(self, o):
        o.parent = self.root
        return o

    def _pole(self, sc, y, k, tops):
        m, r = self.m, self.root
        z, x = up(y), 1.50
        D.loft("y_pole", [[(x + C(a) * w, y + S(a) * w, z + h) for a in [2 * PI * i / 28 for i in range(28)]] for h, w in ((-0.2, 0.150), (3.0, 0.132), (7.4, 0.100), (7.42, 0.085))], m["pole"], r)
        for q in range(6):                                       # black and yellow, so that nobody drives into it
            D.loft("y_guard", [[(x + C(a) * 0.154, y + S(a) * 0.154, z + 0.30 + 0.16 * q + h + 0.055 * S(a)) for a in [2 * PI * i / 28 for i in range(29)]] for h in (0.0, 0.16)], m["yellow" if q % 2 else "dark"], r, cap=False)
        for q in range(13):                                      # bolts to climb
            bx("y_bolt", (x + (0.16 if q % 2 else -0.16), y, z + 2.2 + 0.36 * q), (0.16, 0.016, 0.016), m["iron"], r, 0.002)
        top = []
        for h, w in ((7.05, 1.70), (6.45, 1.40)):
            bx("y_arm", (x - 0.10, y + 0.12, z + h), (w, 0.075, 0.085), m["can"], r, 0.006)
            for u in (-0.46, -0.18, 0.18, 0.46):
                p = Vector((x - 0.10 + u * w, y + 0.12, z + h + 0.10))
                D.loft("y_ins", [[(p.x + C(a) * w_, p.y + S(a) * w_, p.z + h_) for a in [2 * PI * i / 14 for i in range(14)]] for h_, w_ in ((-0.055, 0.030), (-0.02, 0.046), (0.0, 0.030), (0.02, 0.044), (0.05, 0.018))], m["insul"], r)
                top.append(p + Vector((0, 0, 0.055)))
        top.append(Vector((x - 0.15, y, z + 5.55)))
        top.append(Vector((x - 0.15, y, z + 5.30)))
        tops.append(top)
        if k in (1, 3):                                          # a transformer
            for dx in (-0.30,):
                D.loft("y_trans", [[(x + dx + C(a) * w, y - 0.02 + S(a) * w, z + h) for a in [2 * PI * i / 32 for i in range(32)]] for h, w in ((5.70, 0.17), (5.72, 0.20), (6.30, 0.20), (6.34, 0.21), (6.38, 0.20), (6.40, 0.10))], m["can"], r)
        # the lamp: a bent pipe, an enamel shade
        lx, lz = x - 0.92, z + 4.05
        D.tube("y_larm", [Vector((x - 0.10, y, z + 3.78)), Vector((x - 0.36, y, z + 4.16)), Vector((x - 0.70, y, z + 4.26)), Vector((lx, y, z + 4.20))], 0.022, m["iron"], r)
        D.loft("y_shade", [[(lx + C(a) * w, y + S(a) * w, lz + h) for a in [2 * PI * i / 40 for i in range(40)]] for h, w in ((-0.010, 0.245), (0.0, 0.250), (0.040, 0.215), (0.095, 0.115), (0.115, 0.060), (0.175, 0.050), (0.180, 0.030))], m["sash"], r)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=0.072, location=(lx, y, lz - 0.015))
        o = bpy.context.object
        mt = self.m["lamp"].copy()
        o.name, o.parent = "y_bulb", r
        o.data.materials.append(mt)
        em = next(n for n in mt.node_tree.nodes if n.type in ("EMISSION", "BSDF_PRINCIPLED"))
        li = bpy.data.lights.new("y_lampl", "SPOT")
        li.spot_size, li.spot_blend, li.shadow_soft_size, li.color = math.radians(140), 0.55, 0.07, (1.0, 0.47, 0.15)
        lo = bpy.data.objects.new("y_lampl", li)
        lo.location, lo.parent = (lx, y, lz - 0.10), r
        lo.visible_glossy = False
        sc.collection.objects.link(lo)
        halo = HU.halo(f"y_lh{k}", (1.0, 0.45, 0.13))
        self.lamps.append((em.inputs["Strength" if em.type == "EMISSION" else "Emission Strength"], li, halo))
        self.lamp_at.append(Vector((lx, y, lz - 0.03)))

    def lights(self, k, cam, e=300.0, glow=0.5):
        """k: how bright each lamp is."""
        for (em, li, halo), q, at in zip(self.lamps, k, self.lamp_at):
            em.default_value, li.energy = 0.10 + 26 * q, e * q
            li.use_shadow = True
            halo(at, cam, 0.85, glow * q)

    MIRROR = Vector((1.36, -14.95, 2.42))

    def _mirror(self, m, r):
        c = self.MIRROR
        D.loft("y_mpost", [[(c.x + 0.10 + C(a) * 0.040, c.y - 0.20 + S(a) * 0.040, h) for a in [2 * PI * i / 20 for i in range(20)]] for h in (0, 3.05)], m["orange"], r)
        e = self.mir = H.empty("y_mir", r, c)
        n = Vector((-0.56, 0.82, -0.12)).normalized()
        e.rotation_mode = "QUATERNION"
        e.rotation_quaternion = n.to_track_quat("Z", "Y")
        R0, dome = 0.385, 0.085
        rows = [[(C(a) * R0 * u, S(a) * R0 * u, dome * (1 - u * u)) for a in [2 * PI * i / 72 for i in range(72)]] for u in np.linspace(1, 0.02, 26)]
        D.loft("y_mglass", rows, m["mirror"], e)
        D.loft("y_mrim", [[(C(a) * w, S(a) * w, z) for a in [2 * PI * i / 72 for i in range(72)]] for w, z in ((0.380, 0.000), (0.392, 0.030), (0.425, 0.022), (0.432, -0.020), (0.30, -0.055))], m["orange"], e)
        rows = [[(C(a) * w, S(a) * w, z) for a in [math.radians(18 + 144 * i / 40) for i in range(41)]] for w, z in ((0.430, -0.020), (0.445, 0.060), (0.450, 0.155))]
        o = D.loft("y_mhood", rows, m["orange"], e, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.008

    def _post(self, m, r):
        """The old round kind of post box."""
        x, y = -0.75, ENDY + 0.42
        D.loft("y_pbox", [[(x + C(a) * w, y + S(a) * w, h) for a in [2 * PI * i / 48 for i in range(48)]] for h, w in ((0.0, 0.225), (0.10, 0.225), (0.11, 0.195), (0.98, 0.195), (0.99, 0.212), (1.02, 0.212), (1.03, 0.198), (1.15, 0.198), (1.16, 0.232), (1.19, 0.236), (1.24, 0.205), (1.295, 0.110), (1.315, 0.030))], m["red"], r)
        bx("y_pslot", (x, y + 0.196, 1.085), (0.17, 0.012, 0.030), m["dark"], r, 0.003), bx("y_plabel", (x, y + 0.193, 0.72), (0.15, 0.010, 0.20), m["white"], r, 0.003)

    def _vending(self, sc, m, r):
        x, y = 0.52, ENDY + 0.42
        bx("y_vbody", (x, y, 0.94), (0.92, 0.66, 1.80), m["vend"], r, 0.03), bx("y_vfoot", (x, y, 0.02), (0.86, 0.60, 0.08), m["dark"], r, 0.006)
        bx("y_vglass", (x, y + 0.330, 1.36), (0.78, 0.008, 0.74), m["vlit"], r, 0.004)
        for i in range(3):
            for j in range(6):
                c = m[("canr", "cany", "cang", "canb", "canr", "cany")[(i * 2 + j) % 6]]
                cx, cz = x - 0.31 + 0.124 * j, 1.58 - 0.235 * i
                D.loft("y_vcan", [[(cx + C(a) * w, y + 0.350 + S(a) * w * 0.6, cz + h) for a in [2 * PI * k / 18 for k in range(18)]] for h, w in ((-0.066, 0.024), (-0.060, 0.032), (0.052, 0.032), (0.062, 0.025))], c, r)
                bx("y_vbtn", (cx, y + 0.342, cz - 0.102), (0.050, 0.014, 0.018), m["white"], r, 0.003)
        bx("y_vlow", (x, y + 0.334, 0.62), (0.80, 0.010, 0.44), m["red"], r, 0.006), bx("y_vtake", (x - 0.12, y + 0.342, 0.34), (0.44, 0.012, 0.14), m["dark"], r, 0.006), bx("y_vcoin", (x + 0.30, y + 0.342, 0.70), (0.08, 0.012, 0.16), m["sash"], r, 0.004)
        li = bpy.data.lights.new("y_vl", "AREA")
        li.shape, li.size, li.size_y, li.color, li.energy = "RECTANGLE", 0.75, 0.7, (0.74, 0.92, 1.0), 16
        o = bpy.data.objects.new("y_vl", li)
        o.matrix_world = tr((x, y + 0.40, 1.36)) @ Vector((0, 1, -0.05)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        o.visible_camera = o.visible_glossy = False
        o.parent = r
        sc.collection.objects.link(o)
        self.vl = li


# ================================================================ home
def homemats(m, sm):
    N = lambda n, *q, **k: D.mat(n, *q, **k)    # noqa: E731
    h = dict(sm)
    h.update(wall=N("o_wall", (0.62, 0.56, 0.44), 0.95, (0.55, 0.49, 0.38), 3, 0.1), tile=N("o_tile", (0.62, 0.66, 0.60), 0.25, (0.55, 0.60, 0.55), 6), floor=N("o_floor", (0.300, 0.165, 0.085), 0.42, (0.215, 0.112, 0.056), 7, 0.1), wood=N("o_wood", (0.270, 0.150, 0.080), 0.5, (0.185, 0.098, 0.052), 11, 0.15),
             steel=BI._metal(N("o_steel", (0.52, 0.53, 0.53), 0.30, (0.42, 0.43, 0.43), 20), 0.9), cab=N("o_cab", (0.36, 0.44, 0.36), 0.5, (0.31, 0.39, 0.31), 6), fridge=N("o_fridge", (0.40, 0.46, 0.33), 0.32, (0.36, 0.42, 0.30), 4), black=N("o_black", (0.016, 0.015, 0.016), 0.4),
             pan=N("o_pan", (0.62, 0.30, 0.09), 0.3, (0.52, 0.24, 0.07), 9), cloth=IW.cloth("o_cloth", (0.70, 0.24, 0.16), (0.60, 0.20, 0.13), "check", (0.78, 0.72, 0.60), 40), bowl=N("o_bowl", (0.72, 0.70, 0.64), 0.25), rice=N("o_rice", (0.86, 0.84, 0.78), 0.8, (0.74, 0.72, 0.66), 160, 0.8),
             noren=N("o_noren", (0.060, 0.085, 0.170), 0.95, (0.042, 0.062, 0.130), 90, 0.4), paper=N("o_paper", (0.78, 0.74, 0.64), 0.8), beige=N("o_beige", (0.46, 0.37, 0.26), 0.95, (0.37, 0.295, 0.20), 120, 0.4), straw=N("o_straw", (0.62, 0.48, 0.26), 0.9, (0.50, 0.37, 0.19), 90, 0.6),
             shoe=N("o_shoe", (0.070, 0.045, 0.036), 0.4), concrete=N("o_conc", (0.30, 0.29, 0.28), 0.9, (0.22, 0.21, 0.205), 9, 0.3), plastic=N("o_plastic", (0.72, 0.28, 0.24), 0.4), chrome=BI._metal(N("o_chrome", (0.72, 0.72, 0.72), 0.12), 1.0), brass=m["gold"])
    h["frost"], h["frostk"] = V.emit("o_frost", (0.80, 0.20, 0.33), 0.42)
    h["dusk"], h["duskk"] = V.emit("o_dusk", (0.20, 0.075, 0.26), 0.55)
    h["shade"], h["shadek"] = V.emit("o_shade", (1.0, 0.62, 0.28), 2.6)
    h["flame"], h["flamek"] = V.emit("o_flame", (0.14, 0.35, 1.0), 7.0)
    return h


def hungcoat(name, mt, m, par, at, red=False, seed=1):
    """A coat on a hook by its loop: the shoulders have slipped together. It hangs against a wall at +X of it."""
    e = H.empty(name, par, at)
    rows = []
    for z, w, d in ((0.0, 0.018, 0.016), (-0.035, 0.050, 0.030), (-0.090, 0.110, 0.050), (-0.180, 0.158, 0.066), (-0.40, 0.170, 0.074), (-0.62, 0.190, 0.080), (-0.86, 0.215, 0.090), (-1.00, 0.228, 0.094), (-1.002, 0.215, 0.080)):
        rows.append([(S(a) * d * (1 + 0.10 * S(5 * a + seed)) - d - 0.012, C(a) * w * (1 + 0.05 * S(9 * a + 2 * z * 6 + seed) + 0.05 * noise.noise((C(a) * 3, S(a) * 3, z * 3 + seed))), z) for a in [2 * PI * i / 110 for i in range(110)]])
    D.loft(name + "_b", rows, mt, e)
    for s in (-1, 1):
        rs = []
        for z, y, w in ((-0.075, 0.095, 0.030), (-0.13, 0.135, 0.050), (-0.30, 0.182, 0.056), (-0.48, 0.196, 0.052), (-0.66, 0.198, 0.048), (-0.665, 0.198, 0.038)):
            rs.append([(-0.070 + S(a) * w * 0.85, s * y + C(a) * w, z) for a in [2 * PI * i / 40 for i in range(40)]])
        D.loft(name + "_s", rs, mt, e)
        rs = [[(-0.076 - 0.020 * q - 0.012, s * (0.006 + (0.050 + 0.030 * q) * u), -0.055 - 0.30 * u * 0.55 * (1 - q) - 0.10 * q) for u in np.linspace(0, 1, 9)] for q in (0, 1)]
    for z in (-0.44, -0.58, -0.72) if red else (-0.30, -0.44, -0.58, -0.72):
        for s in ((-1, 1) if red else (0.3,)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=(-0.168 - 0.018 * (abs(z) - 0.44), s * 0.050, z))
            o = bpy.context.object
            o.name, o.scale, o.parent = name + "_btn", (0.007, 0.012, 0.012), e
            o.data.materials.append(m["enamel"])
    if red:
        E.tubes(name + "_edge", [[(-0.163 - 0.012 * u, 0.055, -0.20 - 0.79 * u) for u in np.linspace(0, 1, 12)]], 0.0035, m["coatin"], e, 6)
        D.tube(name + "_belt", [Vector((-0.160, -0.165, -0.42)), Vector((-0.172, -0.150, -0.62)), Vector((-0.176, -0.160, -0.86)), Vector((-0.176, -0.155, -1.05))], 0.016, m["coatin"], e, flat=0.85)
    D.tube(name + "_loop", [Vector((-0.004, -0.012, -0.004)), Vector((-0.008, 0, 0.022)), Vector((-0.004, 0.012, -0.004))], 0.0018, m["enamel"], e)
    return fam(e)


class Home:
    """The kitchen at KX: you come in at -Y and look to +Y. The stove stands at the back wall. And the front door, seen from inside, at KX + 12."""
    X0, X1, Y0, Y1 = -1.65, 1.65, -3.2, 1.75
    STOVE = (0.62, 1.42)

    def __init__(self, sc, mm, sm, seed=5):
        m = self.m = homemats(mm, sm)
        rng = random.Random(seed)
        before = set(bpy.data.objects)
        r = self.root = H.empty("o_kit", None, (KX, 0, 0))
        x0, x1, y0, y1 = self.X0, self.X1, self.Y0, self.Y1
        plane("o_floor", x0, x1, y0, y1, 0, m["floor"], par=r), plane("o_ceil", x0, x1, y0, y1, 2.42, m["wood"], par=r, up=-1)
        for k in range(12):
            bx("o_fline", (x0 + 0.28 * k + 0.1, (y0 + y1) / 2, 0.001), (0.006, y1 - y0, 0.002), m["black"], r, 0.0005)
        for k in range(1, 9):
            bx("o_cbat", (x0 + 0.37 * k, (y0 + y1) / 2, 2.405), (0.035, y1 - y0, 0.03), m["wood"], r, 0.004)
        for x in (x0, x1):
            bx("o_wall", (x + 0.03 * (1 if x > 0 else -1), (y0 + y1) / 2, 1.21), (0.06, y1 - y0, 2.42), m["wall"], r)
            bx("o_skirt", (x - 0.008 * (1 if x > 0 else -1), (y0 + y1) / 2, 0.05), (0.02, y1 - y0, 0.10), m["wood"], r, 0.003)
            for y in (y0 + 0.9, -0.55, y1 - 0.02):
                bx("o_beam", (x - 0.02 * (1 if x > 0 else -1), y, 1.21), (0.05, 0.095, 2.42), m["wood"], r, 0.004)
        bx("o_wall", (0, y0 - 0.03, 1.21), (x1 - x0, 0.06, 2.42), m["wall"], r)
        # the back wall with its window over the sink
        wx, wz, ww, wh = -0.45, 1.58, 1.30, 0.72
        for c, s in (((0, y1 + 0.03, (wz - wh / 2) / 2), (x1 - x0, 0.06, wz - wh / 2)), ((0, y1 + 0.03, (2.42 + wz + wh / 2) / 2), (x1 - x0, 0.06, 2.42 - wz - wh / 2)), (((x0 + wx - ww / 2) / 2, y1 + 0.03, wz), (wx - ww / 2 - x0, 0.06, wh)), (((x1 + wx + ww / 2) / 2, y1 + 0.03, wz), (x1 - wx - ww / 2, 0.06, wh))):
            bx("o_wall", c, s, m["wall"], r, 0.002)
        bx("o_dusk", (wx, y1 + 0.055, wz), (ww, 0.004, wh), m["dusk"], r, 0.001)
        for u in (-0.5, 0, 0.5):
            bx("o_sash", (wx + u * ww, y1 + 0.01, wz), (0.045, 0.05, wh + 0.05), m["sash"], r, 0.004)
        for u in (-0.5, 0.5):
            bx("o_sash", (wx, y1 + 0.01, wz + u * wh), (ww + 0.05, 0.05, 0.045), m["sash"], r, 0.004)
        for i in range(24):                                      # tiles
            for j in range(3):
                zc = 0.885 + 0.055 + 0.105 * j
                if zc + 0.05 < wz - wh / 2 - 0.02:
                    bx("o_tile", (x0 + 0.075 + 0.1085 * (i + 0.5) * 1.22, y1 - 0.006, zc), (0.128, 0.014, 0.100), m["tile"], r, 0.003)
        for i in range(8):
            for j in range(3, 10):
                bx("o_tile", (x1 - 0.075 - 0.1325 * i, y1 - 0.006, 0.94 + 0.105 * j), (0.128, 0.014, 0.100), m["tile"], r, 0.003) if x1 - 0.075 - 0.1325 * i > wx + ww / 2 + 0.09 else None
        # counter, sink, stove
        cy = y1 - 0.30
        bx("o_cab", (-0.55, cy + 0.02, 0.42), (2.18, 0.54, 0.76), m["cab"], r, 0.006), bx("o_top", (-0.55, cy, 0.835), (2.20, 0.60, 0.045), m["steel"], r, 0.008)
        for k in range(4):
            bx("o_door", (-1.36 + 0.54 * k, cy - 0.258, 0.42), (0.50, 0.018, 0.66), m["cab"], r, 0.008), bx("o_pull", (-1.18 + 0.54 * k, cy - 0.276, 0.64), (0.09, 0.016, 0.014), m["chrome"], r, 0.004)
        bx("o_sink", (wx - 0.10, cy - 0.01, 0.859), (0.62, 0.40, 0.004), m["black"], r, 0.001), bx("o_sinki", (wx - 0.10, cy - 0.01, 0.861), (0.56, 0.35, 0.003), m["steel"], r, 0.001)
        D.tube("o_tap", [Vector((wx - 0.10, y1 - 0.03, 1.02)), Vector((wx - 0.10, y1 - 0.16, 1.05)), Vector((wx - 0.10, y1 - 0.24, 1.05)), Vector((wx - 0.10, y1 - 0.26, 0.99))], 0.011, m["chrome"], r)
        sx, sy = self.STOVE
        bx("o_scab", (1.10, cy + 0.02, 0.36), (1.06, 0.54, 0.68), m["cab"], r, 0.006), bx("o_stop", (1.10, cy, 0.715), (1.08, 0.58, 0.03), m["steel"], r, 0.006)
        bx("o_stove", (sx + 0.22, cy, 0.785), (0.60, 0.42, 0.110), m["bowl"], r, 0.012), bx("o_stoveb", (sx + 0.22, cy, 0.842), (0.58, 0.40, 0.006), m["black"], r, 0.002)
        for k in (0, 1):
            bx("o_kn", (sx + 0.10 + 0.24 * k, cy - 0.218, 0.785), (0.040, 0.030, 0.040), m["black"], r, 0.008)
            c = Vector((sx + 0.06 + 0.32 * k, cy, 0.850))
            for a in range(4):
                bx("o_grate", c + Vector((C(a * PI / 2) * 0.075, S(a * PI / 2) * 0.075, 0.012)), (0.075, 0.010, 0.016), m["black"], r, 0.002, (0, 0, a * PI / 2))
        self.pot = Vector((sx + 0.06, cy, 0.872))
        for a in range(16):
            q = self.pot + Vector((C(a * PI / 8) * 0.060, S(a * PI / 8) * 0.060, -0.012))
            D.loft("o_flame", [[(q.x + C(b) * w, q.y + S(b) * w, q.z + z) for b in [2 * PI * i / 6 for i in range(6)]] for z, w in ((-0.006, 0.004), (0.004, 0.005), (0.014, 0.001))], m["flame"], r)
        lp = lambda n, c, prof, mt: D.loft(n, [[(c[0] + C(a) * w, c[1] + S(a) * w, c[2] + z) for a in [2 * PI * i / 44 for i in range(44)]] for z, w in prof], mt, r)    # noqa: E731
        lp("o_pot", self.pot, ((0, 0.100), (0.008, 0.112), (0.130, 0.115), (0.134, 0.121), (0.138, 0.115), (0.134, 0.108), (0.105, 0.106)), m["pan"])
        lp("o_soup", self.pot, ((0.102, 0.107), (0.105, 0.107)), m["beige"])
        for s in (-1, 1):
            D.tube("o_ear", [self.pot + Vector((s * 0.112, -0.030, 0.110)), self.pot + Vector((s * 0.150, 0, 0.114)), self.pot + Vector((s * 0.112, 0.030, 0.110))], 0.007, m["black"], r)
        k = (sx + 0.38, cy, 0.872)                               # the kettle
        lp("o_kettle", k, ((0, 0.090), (0.010, 0.100), (0.060, 0.100), (0.105, 0.066), (0.112, 0.030), (0.122, 0.012), (0.134, 0.014), (0.142, 0.006)), m["steel"])
        D.tube("o_khandle", [Vector(k) + Vector((-0.075, 0, 0.09)), Vector(k) + Vector((-0.06, 0, 0.19)), Vector(k) + Vector((0.06, 0, 0.19)), Vector(k) + Vector((0.075, 0, 0.09))], 0.008, m["black"], r)
        # above the stove: a shelf, ladles on nails, a fan hood
        bx("o_shelf", (1.10, y1 - 0.11, 1.78), (1.02, 0.20, 0.022), m["wood"], r, 0.003)
        for i in range(8):
            w, hh = rng.uniform(0.032, 0.050), rng.uniform(0.08, 0.17)
            c = (0.68 + 0.118 * i, y1 - 0.11, 1.792)
            lp("o_jar", c, ((0, w), (hh, w), (hh + 0.004, w * 0.86), (hh + 0.030, w * 0.86)), m[("plastic", "bowl", "pan", "cab", "bowl", "beige", "noren", "bowl")[i]])
        for i in range(5):
            x = 0.70 + 0.14 * i
            D.tube("o_ladle", [Vector((x, y1 - 0.030, 1.60)), Vector((x, y1 - 0.035, 1.48)), Vector((x, y1 - 0.040, 1.36))], 0.006, m["wood" if i % 2 else "steel"], r)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1, location=(x, y1 - 0.042, 1.335))
            o = bpy.context.object
            o.name, o.scale, o.parent = "o_ladleb", (0.036, 0.016, 0.036), r
            o.data.materials.append(m["wood" if i % 2 else "steel"])
        # a dish rack, a rice cooker, a board, washing-up
        bx("o_board", (-1.32, cy + 0.02, 0.880), (0.30, 0.22, 0.024), m["wood"], r, 0.005)
        for i in range(6):
            lp("o_dish", (-1.02 - 0.0 + 0.030 * i, cy + 0.10, 0.93), ((0, 0.0),), m["bowl"]) if False else None
        for i in range(5):
            o = lp("o_plate", (0, 0, 0), ((-0.006, 0.050), (0.004, 0.085), (0.006, 0.083), (-0.002, 0.048)), m["bowl"])
            o.matrix_local = tr((0.20 + 0.032 * i, cy + 0.10, 0.95)) @ rot(1.40, 4, "Y")
        # the fridge
        bx("o_fr", (-1.28, 0.86, 0.80), (0.62, 0.62, 1.56), m["fridge"], r, 0.05), bx("o_frl", (-0.966, 0.86, 1.10), (0.012, 0.60, 0.012), m["black"], r, 0.002), bx("o_frh", (-0.950, 0.62, 0.94), (0.030, 0.026, 0.22), m["chrome"], r, 0.008)
        lp("o_cooker", (-1.28, 0.86, 1.585), ((0, 0.135), (0.02, 0.145), (0.15, 0.145), (0.16, 0.150), (0.175, 0.146), (0.21, 0.09), (0.215, 0.03), (0.235, 0.028), (0.24, 0.01)), m["bowl"])
        bx("o_magn", (-0.958, 0.98, 1.36), (0.006, 0.13, 0.17), m["paper"], r, 0.001)
        # calendar and clock on the left wall
        bx("o_cal", (x0 + 0.006, -0.05, 1.50), (0.008, 0.36, 0.50), m["paper"], r, 0.001), bx("o_calp", (x0 + 0.012, -0.05, 1.62), (0.006, 0.32, 0.22), m["noren"], r, 0.001)
        for i in range(5):
            for j in range(7):
                bx("o_cald", (x0 + 0.012, -0.05 + 0.044 * (3 - j), 1.46 - 0.038 * i), (0.004, 0.022, 0.018), m["red" if j == 0 else "black"], r, 0.0005)
        # the table: two places laid
        tx, ty = -0.62, -0.62
        bx("o_table", (tx, ty, 0.675), (0.80, 1.05, 0.030), m["wood"], r, 0.006)
        f = lambda u, v: (tx + (u - 0.5) * 0.98, ty + (v - 0.5) * 1.22, 0.695 - 0.95 * (np.clip(np.abs(u - 0.5) * 0.98 - 0.41, 0, 1) + np.clip(np.abs(v - 0.5) * 1.22 - 0.54, 0, 1)) + 0.0 * u)    # noqa: E731
        V.grid("o_cloth", 60, 70, f, m["cloth"]).parent = r
        for sx_ in (-1, 1):
            for sy_ in (-1, 1):
                bx("o_leg", (tx + sx_ * 0.35, ty + sy_ * 0.47, 0.33), (0.045, 0.045, 0.66), m["wood"], r, 0.004)
        self.places = []
        for s in (-1, 1):
            c = (tx + 0.10, ty + s * 0.30, 0.698)
            lp("o_bowl", c, ((0, 0.026), (0.010, 0.028), (0.030, 0.052), (0.058, 0.062), (0.058, 0.058), (0.040, 0.050)), m["noren" if s < 0 else "plastic"])
            lp("o_rice", c, ((0.044, 0.053), (0.062, 0.046), (0.076, 0.026), (0.080, 0.006)), m["rice"])
            lp("o_plate2", (tx - 0.16, ty + s * 0.30, 0.698), ((0, 0.050), (0.006, 0.055), (0.018, 0.086), (0.019, 0.083), (0.009, 0.050)), m["bowl"])
            D.loft("o_fish", [[(tx - 0.16 + x, ty + s * 0.30 + C(a) * w, 0.714 + 0.012 + S(a) * w * 0.55) for a in [2 * PI * i / 14 for i in range(14)]] for x, w in ((-0.078, 0.004), (-0.055, 0.017), (-0.01, 0.022), (0.03, 0.013), (0.050, 0.006), (0.075, 0.020), (0.076, 0.001))], m["steel"], r)
            for q in (0, 1):
                bx("o_chop", (tx + 0.20, ty + s * 0.30 + 0.012 * q, 0.703), (0.006, 0.20, 0.006), m["red"], r, 0.002, (0, 0, 0.05 + 0.03 * q))
        for s in (-1, 1):                                       # chairs
            c = Vector((tx, ty + s * 0.80, 0))
            bx("o_seat", c + Vector((0, 0, 0.43)), (0.40, 0.38, 0.035), m["plastic"], r, 0.012)
            for a in (-1, 1):
                for b in (-1, 1):
                    bx("o_cleg", c + Vector((a * 0.17, b * 0.16, 0.21)), (0.026, 0.026, 0.42), m["chrome"], r, 0.006)
                bx("o_cback", c + Vector((a * 0.17, s * 0.18, 0.62)), (0.026, 0.026, 0.42), m["chrome"], r, 0.006)
            bx("o_cbackp", c + Vector((0, s * 0.18, 0.74)), (0.38, 0.030, 0.17), m["plastic"], r, 0.014)
        # the lamp over it
        self.lampz = 1.62
        lp("o_shade", (tx, ty, self.lampz), ((0.0, 0.205), (0.004, 0.210), (0.080, 0.170), (0.140, 0.070), (0.150, 0.030)), m["shade"])
        D.tube("o_cord", [Vector((tx, ty, self.lampz + 0.15)), Vector((tx, ty, 2.0)), Vector((tx, ty, 2.42))], 0.004, m["black"], r)
        # the hooks by the door, on the right
        self.hx, self.hy = x1 - 0.012, (-0.95, -1.35, -1.75)
        bx("o_rail", (x1 - 0.012, -1.35, 1.66), (0.024, 1.15, 0.085), m["wood"], r, 0.005)
        for y in self.hy + (-0.66 + 0.09,):
            D.tube("o_hook", [Vector((x1 - 0.024, y, 1.66)), Vector((x1 - 0.060, y, 1.652)), Vector((x1 - 0.078, y, 1.672)), Vector((x1 - 0.080, y, 1.690))], 0.006, m["brass"], r)
        self.mine = hungcoat("o_coat", m["beige"], mm, r, (x1 - 0.040, self.hy[2], 1.655), False, 2)
        self.red = hungcoat("o_red", mm["coat"], mm, r, (x1 - 0.040, self.hy[0], 1.655), True, 4)
        D.tube("o_umb", [Vector((x1 - 0.07, self.hy[1], 1.66)), Vector((x1 - 0.09, self.hy[1], 1.45)), Vector((x1 - 0.09, self.hy[1], 1.02))], 0.022, m["noren"], r)
        # ---- the front door, from the inside
        g = self.gen = H.empty("o_gen", None, (KX + 12, 0, 0))
        bx("o_gfl", (0, -0.4, -0.01), (2.4, 1.6, 0.02), m["concrete"], g, 0.002), bx("o_gstep", (0, -1.7, 0.09), (2.4, 1.2, 0.20), m["floor"], g, 0.01)
        for s in (-1, 1):
            bx("o_gwall", (s * 1.20, -0.8, 1.21), (0.06, 3.0, 2.42), m["wall"], g), bx("o_gwf", (s * 1.03, 0.40, 1.21), (0.34, 0.08, 2.42), m["wall"], g), bx("o_gpost", (s * 0.89, 0.385, 1.10), (0.075, 0.11, 2.20), m["wood"], g, 0.005)
        bx("o_gtop", (0, 0.40, 2.31), (2.4, 0.08, 0.30), m["wall"], g), bx("o_glint", (0, 0.385, 2.15), (1.86, 0.11, 0.08), m["wood"], g, 0.005), bx("o_gsill", (0, 0.385, 0.03), (1.80, 0.11, 0.06), m["wood"], g, 0.005)
        plane("o_gceil", -1.2, 1.2, -2.3, 0.44, 2.42, m["wood"], par=g, up=-1)
        bx("o_out", (0, 2.9, 0.75), (9, 0.12, 1.7), sm["block"], g, 0.004), bx("o_outc", (0, 2.9, 1.62), (9, 0.18, 0.055), sm["lid"], g, 0.01), bx("o_outf", (0, 1.6, -0.04), (9, 2.4, 0.04), sm["lid"], g, 0.004)
        self.doors = []
        for s, yy in ((-1, 0.405), (1, 0.360)):
            d = H.empty("o_gdoor", g, (s * 0.425, yy, 0.06))
            for x in (-0.42, 0.42):
                bx("o_gst", (x, 0, 1.02), (0.060, 0.034, 2.04), m["wood"], d, 0.004)
            for z in (0.05, 0.62, 2.00):
                bx("o_gst", (0, 0, z), (0.80, 0.032, 0.085 if z != 0.62 else 0.055), m["wood"], d, 0.004)
            bx("o_gpan", (0, 0, 0.33), (0.79, 0.014, 0.52), m["wood"], d, 0.003), bx("o_gfr", (0, 0.004, 1.31), (0.79, 0.006, 1.36), m["frost"], d, 0.001)
            for k in range(8):
                bx("o_glat", (-0.42 + 0.84 * (k + 1) / 9, -0.012, 1.31), (0.016, 0.014, 1.36), m["wood"], d, 0.002)
            for z in (0.98, 1.65):
                bx("o_glat", (0, -0.012, z), (0.79, 0.013, 0.016), m["wood"], d, 0.002)
            self.doors.append(d)
        self.lock = H.empty("o_lock", g, (0.045, 0.325, 0.98))    # a screw that holds both doors together
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.021, depth=0.006, location=(0, 0.012, 0), rotation=(PI / 2, 0, 0))
        o = bpy.context.object
        o.name, o.parent = "o_lplate", self.lock
        o.data.materials.append(m["brass"])
        self.key = H.empty("o_key", self.lock)
        D.tube("o_shaft", [Vector((0, 0.03, 0)), Vector((0, 0.0, 0)), Vector((0, -0.024, 0))], 0.0050, m["brass"], self.key)
        bx("o_wing", (0, -0.030, 0), (0.046, 0.007, 0.020), m["brass"], self.key, 0.003)
        for s in (-1, 1):                                       # your mother's sandals and the small shoes beside them
            for k, (x, q) in enumerate(((-0.55, 0.75), (-0.20, 1.05))):
                if k == 0:
                    continue
                D.loft("o_sandal", [[(x + s * 0.052 + C(a) * w * q, 0.0 + y * q, 0.012 + S(a) * 0.012) for a in [2 * PI * i / 18 for i in range(18)]] for y, w in ((-0.115, 0.008), (-0.10, 0.028), (-0.03, 0.034), (0.05, 0.040), (0.10, 0.030), (0.118, 0.006))], m["straw"], g)
                D.tube("o_sstrap", [Vector((x + s * 0.052 - 0.036, 0.03, 0.015)), Vector((x + s * 0.052, 0.045, 0.060)), Vector((x + s * 0.052 + 0.036, 0.03, 0.015))], 0.010, m["red"], g, flat=0.6)
        self.steam = E.Puffs("o_steam", 5, True)
        self.all = [o for o in bpy.data.objects if o not in before and o.type in ("MESH", "CURVE")]
        self.gset = set(fam(g))
        self.lights = []
        for k in range(4):
            li = bpy.data.lights.new(f"o_l{k}", "AREA")
            o = bpy.data.objects.new(f"o_l{k}", li)
            o.visible_camera = o.visible_glossy = False
            sc.collection.objects.link(o)
            self.lights.append(o)

    def at(self, x, y, z):
        return Vector((KX + x, y, z))

    def gat(self, x, y, z):
        return Vector((KX + 12 + x, y, z))

    def light(self, on, dusk=1.0):
        """on: "kitchen", "door" or None."""
        sets = dict(kitchen=((self.at(-0.62, -0.62, 1.60), self.at(-0.62, -0.62, 0.0), 0.30, 15, (1.0, 0.66, 0.34)), (self.at(-0.62, -0.62, 1.86), self.at(0.3, 0.6, 1.9), 0.35, 11, (1.0, 0.62, 0.30)), (self.at(0.80, 0.9, 2.30), self.at(0.70, 1.2, 0.9), 0.35, 10, (0.92, 0.95, 0.88)), (self.at(-0.45, 1.66, 1.6), self.at(-0.2, 0, 1.0), 0.9, 3.5 * dusk, (0.75, 0.28, 0.62))),
                    door=((self.gat(0, 0.27, 1.35), self.gat(0, -1.5, 0.9), 1.1, 9 * dusk, (1.0, 0.30, 0.42)), (self.gat(-0.4, -1.9, 2.1), self.gat(0.0, 0.3, 1.0), 0.4, 9, (1.0, 0.64, 0.32)), None, None))
        for o, q in zip(self.lights, sets.get(on, (None,) * 4)):
            if q is None:
                o.data.energy = 0
                continue
            p, a, s, e, c = q
            o.data.size, o.data.energy, o.data.color = s, e, c
            o.matrix_world = tr(p) @ (a - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()

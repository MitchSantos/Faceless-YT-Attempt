"""EP85: a village of clay that climbs a mountain (every roof is the street of the house above), hills like the ones in old painted books, and one hill that is blue, and listens.
y = 0 is the lowest street, the village climbs towards +Y, the hills stand behind it; the road comes up from -Y. x = 2000 the cliff, 5000 our room. Metres.
IT is never seen: only ears, hands, and from far away a back like a hill. Turquoise belongs to IT and to nothing else."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import canot as CN
import detail as D
import eire as E
import fuente as FU
import gott as GT
import hag as H
import hunan as HU
import khlong as KH
import mirador as MI
import murmur as MU
import ruban as RU
import salar as SA
import school as SL
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wadi as WD
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
CX, IX = 2000.0, 5000.0


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def keys_(ramp, keys):
    e = ramp.color_ramp.elements
    while len(e) > 2:
        e.remove(e[1])
    e[0].position, e[0].color = keys[0][0], (*keys[0][1], 1)
    e[1].position, e[1].color = keys[-1][0], (*keys[-1][1], 1)
    for p, c in keys[1:-1]:
        e.new(p).color = (*c, 1)


def tree_(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


# ---------------------------------------------------------------- materials
def rockmat(name, deep, mid, pale, seam):
    """A rock out of a painted book: every lump pale on top and strong at its foot, a dark line where two lumps meet. Attributes lt (0 foot .. 1 top) and cr (1 in the seam)."""
    m, b, N, ln = tree_(name)
    a1, a2, rp, mx, tc, n1, mm = N("Attribute"), N("Attribute"), N("ValToRGB"), N("MixRGB"), N("TexCoord"), N("TexNoise"), N("MixRGB")
    a1.attribute_name, a2.attribute_name = "lt", "cr"
    keys_(rp, [(0.0, deep), (0.45, mid), (1.0, pale)])
    ln(tc.outputs["Object"], n1.inputs["Vector"])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 0.35, 6
    ad = N("Math")
    ad.operation, ad.inputs[1].default_value, ad.inputs[2].default_value = "MULTIPLY_ADD", 0.34, -0.17
    ln(n1.outputs["Fac"], ad.inputs[0])
    a3 = N("Math")
    a3.operation = "ADD"
    ln(a1.outputs["Fac"], a3.inputs[0]), ln(ad.outputs[0], a3.inputs[1]), ln(a3.outputs[0], rp.inputs[0])
    ln(a2.outputs["Fac"], mx.inputs[0]), ln(rp.outputs[0], mx.inputs[1])
    mx.inputs[2].default_value = (*seam, 1)
    mm.blend_type, mm.inputs[0].default_value = "MULTIPLY", 0.0
    ln(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.95, 0.08
    return m


def hide(name, sc_, lo=(0.012, 0.085, 0.140), hi=(0.026, 0.230, 0.270), ring=(0.520, 0.440, 0.210), dark=True):
    """Its skin: turquoise and lapis in clouds, and the pale rings that all its kind have in the old pictures. Attribute dk: deep inside the ear. sc_: rings per unit."""
    m, b, N, ln = tree_(name)
    tc, n1, r1, vo, r2, r3, mx, bp, n2 = N("TexCoord"), N("TexNoise"), N("ValToRGB"), N("TexVoronoi"), N("ValToRGB"), N("ValToRGB"), N("MixRGB"), N("Bump"), N("TexNoise")
    ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 0.9 * sc_, 6
    keys_(r1, [(0.34, lo), (0.52, tuple(0.5 * (p + q) for p, q in zip(lo, hi))), (0.68, hi)])
    ln(n1.outputs["Fac"], r1.inputs[0])
    dv, sv, av = N("TexNoise"), N("VectorMath"), N("VectorMath")
    ln(tc.outputs["Object"], dv.inputs["Vector"])
    dv.inputs["Scale"].default_value = 2.2 * sc_
    sv.operation, sv.inputs["Scale"].default_value, av.operation = "SCALE", 0.22 / sc_, "ADD"
    ln(dv.outputs["Color"], sv.inputs[0]), ln(tc.outputs["Object"], av.inputs[0]), ln(sv.outputs[0], av.inputs[1]), ln(av.outputs[0], vo.inputs["Vector"])
    vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = sc_, 0.75
    keys_(r2, [(0.17, (0, 0, 0)), (0.205, (1, 1, 1)), (0.265, (1, 1, 1)), (0.30, (0, 0, 0))])
    ln(vo.outputs["Distance"], r2.inputs[0]), ln(r2.outputs[0], mx.inputs[0]), ln(r1.outputs[0], mx.inputs[1])
    mx.inputs[2].default_value = (*ring, 1)
    out = mx.outputs[0]
    if dark:
        at, md = N("Attribute"), N("MixRGB")
        at.attribute_name = "dk"
        ln(at.outputs["Fac"], md.inputs[0]), ln(out, md.inputs[1])
        md.inputs[2].default_value = (0.006, 0.016, 0.045, 1)
        out = md.outputs[0]
    ln(out, b.inputs["Base Color"])
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 14.0 * sc_, 7
    ln(n2.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], b.inputs["Normal"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.05 / sc_
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.62, 0.30
    del r3
    return m


ROCKS = dict(vr_lil=((0.235, 0.130, 0.290), (0.420, 0.270, 0.440), (0.690, 0.560, 0.660), (0.120, 0.060, 0.150)), vr_ros=((0.440, 0.140, 0.125), (0.640, 0.290, 0.230), (0.830, 0.590, 0.480), (0.230, 0.065, 0.060)),
             vr_san=((0.430, 0.240, 0.090), (0.620, 0.420, 0.190), (0.800, 0.660, 0.430), (0.220, 0.115, 0.040)), vr_sag=((0.150, 0.190, 0.080), (0.300, 0.340, 0.170), (0.540, 0.560, 0.370), (0.080, 0.100, 0.040)))


def mats():
    m = FU.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    for k, c in ROCKS.items():
        m[k] = rockmat(k + "m", *c)
    m["vr_it"] = rockmat("vr_itm", (0.010, 0.085, 0.150), (0.030, 0.230, 0.290), (0.180, 0.480, 0.500), (0.006, 0.040, 0.080))
    m["vr_skin"], m["vr_ear"], m["vr_earf"] = hide("vr_skinm", 26.0, dark=False), hide("vr_earm", 9.0), hide("vr_earfm", 5.0)
    m["vr_claw"] = g(n("vr_claw", (0.150, 0.110, 0.070), 0.4, (0.070, 0.050, 0.035), 20, 0.1), 0.35, 0.4)
    m["vr_gold"] = BS._lit(met(n("vr_gold", (1.0, 0.62, 0.16), 0.24, (0.86, 0.46, 0.10), 9, 0.05), 0.92), (1.0, 0.52, 0.10), 0.07)
    m["vr_fur"] = n("vr_fur", (0.020, 0.170, 0.210), 0.9, (0.012, 0.085, 0.130), 5, 0.1)
    m["vr_cloud"], m["cloudk"] = V.emit("vr_cloudm", (1.0, 0.955, 0.86), 0.0)
    m["vr_cline"], m["clinek"] = V.emit("vr_clinem", (0.86, 0.62, 0.46), 0.0)
    m["vr_earth"] = ground()
    m["vr_tuft"], m["vr_tuft2"], m["vr_flo"] = n("vr_tuft", (0.190, 0.230, 0.070), 0.9, (0.120, 0.160, 0.045), 4, 0.1), n("vr_tuft2", (0.440, 0.330, 0.110), 0.9, (0.330, 0.240, 0.075), 4, 0.1), n("vr_flo", (0.700, 0.090, 0.050), 0.8)
    m["vr_cyp"], m["vr_bark"] = n("vr_cyp", (0.040, 0.095, 0.040), 0.9, (0.020, 0.052, 0.024), 5, 0.8), n("vr_bark", (0.200, 0.130, 0.080), 0.95, (0.120, 0.075, 0.045), 9, 0.5)
    return m


def ground(name="vr_earthm"):
    """Trodden earth, pale on the road (attribute rd), dry grass beside it."""
    m, b, N, ln = tree_(name)
    tc, n1, r1, n2, r2, at, mx, bp = N("TexCoord"), N("TexNoise"), N("ValToRGB"), N("TexNoise"), N("ValToRGB"), N("Attribute"), N("MixRGB"), N("Bump")
    for q, s, d in ((n1, 0.35, 9), (n2, 2.6, 8)):
        ln(tc.outputs["Object"], q.inputs["Vector"])
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = s, d
    keys_(r1, [(0.32, (0.250, 0.215, 0.085)), (0.50, (0.400, 0.300, 0.125)), (0.68, (0.520, 0.370, 0.190))])
    keys_(r2, [(0.30, (0.440, 0.295, 0.175)), (0.70, (0.590, 0.430, 0.285))])
    at.attribute_name = "rd"
    ln(n1.outputs["Fac"], r1.inputs[0]), ln(n2.outputs["Fac"], r2.inputs[0]), ln(at.outputs["Fac"], mx.inputs[0]), ln(r1.outputs[0], mx.inputs[1]), ln(r2.outputs[0], mx.inputs[2]), ln(mx.outputs[0], b.inputs["Base Color"])
    ln(n2.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], b.inputs["Normal"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.7, 0.10
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.95, 0.10
    return m


# ---------------------------------------------------------------- hills
def rock(name, R_, h, seed, m, n=46, res=170, lean=(0.0, 0.0), par=None, flat=1.0, base=0.0):
    """One painted rock: a heap of round lumps, each growing out from behind the one below. R_ half its width, h its height; stands on z = 0 round its origin."""
    r = np.random.default_rng(seed)
    x, y = np.meshgrid(np.linspace(-R_ * 1.25, R_ * 1.25, res), np.linspace(-R_ * 1.25, R_ * 1.25, res))
    z1, z2, lt = np.full(x.shape, -1e6), np.full(x.shape, -1e6), np.zeros(x.shape)
    for j in range(n):
        t = (j / (n - 1)) ** 0.85
        a, d = 2.399963 * j + r.uniform(-0.5, 0.5), R_ * (0.80 * (1 - t) ** 0.8) * r.uniform(0.75, 1.10)
        c = (C(a) * d + lean[0] * R_ * t, S(a) * d * flat + lean[1] * R_ * t)
        q = R_ * (0.40 - 0.16 * t) * r.uniform(0.80, 1.20)
        top = h * (0.18 + 0.82 * t) * r.uniform(0.90, 1.05) if j < n - 1 else h
        d2 = ((x - c[0]) ** 2 + (y - c[1]) ** 2) / q ** 2
        w = np.sqrt(np.clip(1 - d2, 0, None))
        zz = np.where(d2 < 1, top - 1.25 * q + 1.25 * q * w ** 0.8, -1e6)
        up = zz > z1
        z2 = np.where(up, z1, np.maximum(z2, zz))
        lt = np.where(up, w ** 0.9, lt)
        z1 = np.where(up, zz, z1)
    cr = np.exp(-np.clip(z1 - z2, 0, None) / (0.012 * h + 0.012 * R_))
    z = np.maximum(z1, -0.25 * h) + base
    o = SA.gridfast(name, x, y, z, m, dict(lt=lt, cr=np.where(z2 > -1e5, cr, 0) * 0.85))
    o.parent = par
    return o


def topz(o, x, y):
    """How high the rock is under (x, y), in its own frame."""
    n = int(math.sqrt(len(o.data.vertices)))
    co = np.empty(n * n * 3)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(n, n, 3)
    i = int(np.clip(round((x - co[0, 0, 0]) / (co[0, 1, 0] - co[0, 0, 0])), 0, n - 1))
    j = int(np.clip(round((y - co[0, 0, 1]) / (co[1, 0, 1] - co[0, 0, 1])), 0, n - 1))
    return float(co[j, i, 2])


def cypress(m, par, at, h, seed):
    """A flame of dark green."""
    r = np.random.default_rng(seed)
    a, u = np.meshgrid(np.linspace(0, 2 * PI, 25), np.linspace(0, 1, 30))
    q = 0.115 * h * np.sin(PI * np.clip(u, 0.0, 1) ** 0.75) ** 0.8 * (1 + 0.16 * np.sin(5 * a + 7 * u + seed) + 0.10 * r.normal(size=a.shape))
    o = SA.gridfast("vr_cypr", q * np.cos(a) + 0.02 * h * u ** 2, q * np.sin(a), h * (0.05 + 0.95 * u), m["vr_cyp"])
    o.parent, o.location = par, at
    D.tube("vr_cypt", [V3(at), V3(at) + V3((0, 0, 0.14 * h))], 0.014 * h, m["vr_bark"], par)
    return o


def cloud(m, name, par, at, s, seed):
    """A curled cloud, the way they were painted: round heads on a long tail, each with a spiral in it. Flat, facing -Y."""
    r = np.random.default_rng(seed)
    vs, fs, L = [], [], []
    heads = [(-1.5, 0.05, 0.42), (-0.95, 0.30, 0.55), (-0.25, 0.42, 0.66), (0.50, 0.24, 0.52), (1.05, 0.02, 0.40), (-0.55, -0.08, 0.50), (0.25, -0.10, 0.48)]
    for x, z, q in heads + [(1.5 + 0.42 * k, -0.10 - 0.03 * k, 0.26 * (1 - k / 7)) for k in range(7)] + [(-1.9 - 0.30 * k, -0.08, 0.22 * (1 - k / 5)) for k in range(5)]:
        q *= r.uniform(0.9, 1.1)
        b = len(vs)
        vs.append((x, 0, z))
        vs += [(x + q * C(a), 0, z + 0.86 * q * S(a)) for a in np.linspace(0, 2 * PI, 33)[:-1]]
        fs += [(b, b + 1 + i, b + 1 + (i + 1) % 32) for i in range(32)]
        if q > 0.34:
            d = r.choice((-1, 1))
            L.append([V3((x + d * q * (0.86 - 0.62 * u) * C(1.0 + 8.2 * u), -0.03, z + 0.86 * q * (0.86 - 0.62 * u) * S(1.0 + 8.2 * u))) for u in np.linspace(0, 1, 40)])
    e = H.empty(name + "_e", par, at)
    o = E.solid(name, vs, fs, m["vr_cloud"], e, False)
    for q in L:
        D.tube(name + "_l", q, 0.014, m["vr_cline"], e)
    e.scale = (s, s, s)
    for q in fam(e):
        q.visible_shadow = q.visible_diffuse = False
    del o
    return e


# ---------------------------------------------------------------- IT
def earform(nr=74, na=190):
    """The surface of one ear, one unit high, opening towards -Y; its face side is +X. Returns the front and back sheets as one closed grid, and how deep inside each point is."""
    deg = np.array((0, 25, 50, 75, 95, 112, 128, 150, 175, 200, 225, 248, 268, 288, 305, 325, 345, 360.0))
    rad = np.array((.185, .215, .300, .420, .500, .520, .465, .400, .365, .345, .345, .375, .425, .440, .375, .265, .200, .185))
    a = np.linspace(0, 2 * PI, na)
    dd = np.degrees(a)
    R_ = np.interp(dd, deg, rad)
    for _ in range(14):
        R_ = (np.roll(R_[:-1], 1) + 2 * R_[:-1] + np.roll(R_[:-1], -1)) / 4
        R_ = np.append(R_, R_[0])
    R_ = R_ + 0.060 * np.exp(-((dd - 110) / 9.0) ** 2)
    p = np.linspace(0.0, 1.0, nr) ** 0.85
    P, A_ = np.meshgrid(p, a, indexing="ij")
    RR = R_[None] * P
    x, z = RR * np.cos(A_), RR * np.sin(A_)
    Dg = np.degrees(A_)
    win = lambda lo, hi, s: sm((Dg - lo) / s) * sm((hi - Dg) / s)    # noqa: E731
    g = lambda q, c, s: np.exp(-((q - c) / s) ** 2)    # noqa: E731
    wh = win(18, 262, 34)
    y = 0.055 * (1 - P ** 2)
    y = y - 0.085 * wh * g(P, 0.925, 0.070) + 0.036 * wh * g(P, 0.775, 0.060)
    wa = win(78, 268, 40)
    y = y - 0.062 * wa * g(P, 0.600 - 0.05 * np.sin(np.radians(Dg - 90)), 0.075)
    y = y - 0.030 * win(60, 130, 25) * g(P, 0.42, 0.06)
    d1 = ((x - 0.020) / 0.150) ** 2 + ((z + 0.055) / 0.180) ** 2
    y = y + 0.150 * np.clip(1 - d1, 0, None) ** 0.7
    d2 = ((x - 0.070) / 0.050) ** 2 + ((z + 0.045) / 0.060) ** 2
    y = y + 0.170 * np.exp(-d2 * 1.3)
    y = y - 0.075 * np.exp(-(((x - 0.150) / 0.036) ** 2 + ((z + 0.050) / 0.062) ** 2))
    y = y - 0.050 * np.exp(-(((x - 0.045) / 0.060) ** 2 + ((z + 0.235) / 0.034) ** 2))
    y = y - 0.045 * np.exp(-(((x - 0.045) / 0.085) ** 2 + ((z + 0.350) / 0.070) ** 2))
    dk = np.clip(1.15 * np.clip(1 - d1, 0, 1) ** 0.8 + 1.2 * np.exp(-d2), 0, 1)
    k = nr // 2
    q = np.linspace(1, 0, k)[1:]
    Q_, A2 = np.meshgrid(q, a, indexing="ij")
    RB = R_[None] * (Q_ * 0.985)
    xb, zb = RB * np.cos(A2), RB * np.sin(A2)
    rim = y[-1][None]
    yb = rim + 0.030 + 0.13 * (1 - Q_ ** 2) ** 0.8
    return np.concatenate([x, xb]), np.concatenate([y, yb]), np.concatenate([z, zb]), np.concatenate([dk, 0 * xb])


class Ear:
    """One ear. set(M, cup, press, ring): M = matrix (one unit = its height; it opens to -Y, its face side is +X, with mirror=True -X); cup folds it round its long axis; press = a local y where a sheet of glass is."""

    def __init__(self, m, name, mirror=False, key="vr_ear", rings=True):
        self.x, self.y, self.z, dk = earform()
        self.s = -1 if mirror else 1
        self.root = H.empty(name + "_e")
        X = self.x * self.s
        o = self.o = SA.gridfast(name, X[:, ::self.s], self.y[:, ::self.s], self.z[:, ::self.s], m[key], dict(dk=dk))
        o.parent = self.root
        r = np.random.default_rng(3)                            # fine hair on the edge, and a tuft in the bowl
        i = r.integers(0, self.x.shape[1], 1500)
        j = 73
        P = np.stack([X[j, i], self.y[j, i], self.z[j, i]], 1)
        d = np.stack([X[j, i], 0 * i - 0.05, self.z[j, i]], 1)
        d /= np.linalg.norm(d, axis=1)[:, None]
        d = d * 0.75 + np.array((0, 0, -0.55)) + 0.35 * r.normal(size=d.shape)
        ln = r.uniform(0.010, 0.030, 1500) * np.where((self.z[j, i] > 0.30) | (self.z[j, i] < -0.2), 1.0, 0.7)
        self.hair = E.ribbons(name + "_hr", P[:, None] + d[:, None] * (ln[:, None] * np.linspace(0, 1, 5))[:, :, None], np.linspace(0.0016, 0.0004, 5), m["vr_fur"], self.root)
        self.rg = H.empty(name + "_rg", self.root, (0.045 * self.s, 0.020, -0.395))
        if rings:
            B.torus(name + "_hoop", 0.085, 0.0095, 0.0, m["vr_gold"], self.rg).matrix_local = tr((0, 0, -0.085)) @ rot(PI / 2, 4, "Y")
            lathe(name + "_drop", MI.round6([(0.0001, -0.012), (0.012, -0.008), (0.018, 0.0), (0.012, 0.012), (0.004, 0.026), (0.0001, 0.028)], 4), m["vr_gold"], self.rg, (0, 0, 0), 20, False).location = (0, 0, -0.192)
            Q.speech and None
        self.obs = [q for q in fam(self.root) if q.type in ("MESH", "CURVE")]
        self.now = None
        self.set()

    def set(self, M=None, cup=0.0, press=None, ring=0.0, spin=0.0):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR
        if M is None:
            return
        st = (round(cup, 4), None if press is None else round(press, 4))
        if st != self.now:
            self.now = st
            x, y, z = self.x, self.y, self.z
            if cup:                                             # the back edge comes forward: a funnel
                a = -1.5 * cup * np.clip((0.12 - x) / 0.42, 0, 1.2) ** 1.4
                x0 = 0.12
                dx = x - x0
                x = np.where(dx < 0, x0 + dx * np.cos(a) - 0 * y, x)
                y = np.where(dx < 0, y + dx * np.sin(-a) * 1.0, y)
            if press is not None:                               # soft against a window: what would stand through the glass lies on it
                over = np.clip(press - y, 0, None)
                y = y + over
                n_ = 1 + 0.55 * over / 0.10 * 0.10
                x, z = x * n_, z * n_
            v = np.stack([(x * self.s)[:, ::self.s], y[:, ::self.s], z[:, ::self.s]], -1).astype(np.float32)
            self.o.data.vertices.foreach_set("co", v.ravel())
            self.o.data.update()
        show([self.hair], press is None)
        self.rg.rotation_euler = (ring, 0, spin)


class Hand_:
    """Its hand: turquoise, ringed, gold on two fingers and round the wrist. place(M) with M = grip in metres, already enlarged."""

    def __init__(self, m, name, s):
        self.s = s
        self.h = B.Hand(name, m["vr_skin"], m["vr_claw"], s, 1.10, 1.22, 0.98, 0.10, 0.0, 0.0027)
        self.root = self.h.root
        tab = [(-0.62, 0.086, 0.082, 0.0), (-0.36, 0.070, 0.066, 0.0), (-0.16, 0.050, 0.045, 0.0), (-0.05, 0.042, 0.034, 0.0), (0.004, 0.042, 0.029, 0.0), (0.030, 0.037, 0.019, 0.0)]
        TI._loft(name + "_fa", TI.fine(tab, 4), m["vr_skin"], self.root, 44, 0.96, 0.02, 3)
        for k, (z, w, t) in enumerate(((-0.060, 0.047, 0.006), (-0.080, 0.050, 0.004), (-0.096, 0.052, 0.006))):
            q = B.torus(name + f"_bg{k}", 1.0, t / w, 0.0, m["vr_gold"], self.root)
            q.matrix_local = tr((0, 0, z)) @ Matrix.Diagonal((w, 0.82 * w, w, 1))
        r = np.random.default_rng(8 + s)
        n = 2600
        z, a = r.uniform(-0.60, -0.12, n), r.uniform(0, 2 * PI, n)
        wx, wy = np.interp(z, [q[0] for q in tab], [q[1] for q in tab]), np.interp(z, [q[0] for q in tab], [q[2] for q in tab])
        P = np.stack([wx * np.cos(a), wy * np.sin(a), z], 1)
        d = np.stack([np.cos(a) * 0.5, np.sin(a) * 0.5, 0 * a + 0.9], 1) + 0.25 * r.normal(size=(n, 3))
        E.ribbons(name + "_fu", P[:, None] + d[:, None] * (r.uniform(0.02, 0.05, n)[:, None] * np.linspace(0, 1, 5))[:, :, None], np.linspace(0.0010, 0.0003, 5), m["vr_fur"], self.root)
        self.obs = [o for o in fam(self.root) if o.type in ("MESH", "CURVE")]
        self.place()

    def set(self, *a):
        self.h.set(*a)

    def place(self, M=None):
        show(self.obs, M is not None)
        self.root.matrix_world = M if M is not None else FAR


def big(at, F, n, k):
    return B.grip(V3(at), V3(F), V3(n)) @ Matrix.Scale(k, 4)


class Hill:
    """The hill that isn't one. It stands on z = 0 of M, 1 unit high and about 1.5 wide. set(M, turn, open): turn 0 = its back to us (-Y), 1 = it has turned round; open: how far the ears stand out."""

    def __init__(self, m, name="vr_hill"):
        self.root = H.empty(name)
        self.rk = rock(name + "_b", 0.74, 1.0, 41, m["vr_it"], 40, 200, (0.05, 0.0), self.root)
        for i, (x, y, h) in enumerate(((0.18, 0.05, 0.13), (0.10, 0.16, 0.10), (-0.34, 0.20, 0.12), (0.40, -0.16, 0.09))):
            cypress(m, self.root, (x, y, topz(self.rk, x, y) - 0.02), h, i)
        self.ears = [Ear(m, name + "_r", False, "vr_earf"), Ear(m, name + "_l", True, "vr_earf")]
        self.obs = [o for o in fam(self.root) if o.type in ("MESH", "CURVE")]
        self.set()

    def objs(self):
        return self.obs + [o for e in self.ears for o in e.obs]

    def set(self, M=None, turn=0.0, open_=0.0, twitch=0.0):
        show(self.obs, M is not None)
        self.root.matrix_world = M @ rot(PI * turn, 4, "Z") if M is not None else FAR
        for e, s in zip(self.ears, (-1, 1)):
            if M is None:
                e.set()
                continue
            # on the side of its head, folded back like a slab of rock; open: turned to the front, which is +Y while turn is 0
            T = M @ rot(PI * turn, 4, "Z") @ tr((s * (0.36 + 0.10 * open_), 0.05, 0.72 + 0.03 * open_)) @ rot(s * (0.95 - 0.95 * open_) + s * 0.3 * twitch, 4, "Z") @ rot(PI, 4, "Z") @ rot(s * (-0.32 - 0.18 * open_), 4, "Y") @ Matrix.Scale(0.62, 4)
            e.set(T, 0.10 + 0.25 * open_, None, 0.0)


class Hills:
    """The country behind the village. set(on, sun): clouds included."""

    def __init__(self, m):
        r = self.root = H.empty("vr_hills")
        rng = random.Random(12)
        for i, (x, y, R_, h, k) in enumerate(((-62, 92, 30, 44, "vr_lil"), (-24, 104, 27, 50, "vr_ros"), (58, 96, 32, 47, "vr_san"), (96, 120, 36, 60, "vr_lil"), (-104, 118, 38, 56, "vr_san"), (22, 142, 34, 66, "vr_lil"), (-58, 160, 44, 80, "vr_sag"),
                                               (66, 176, 46, 84, "vr_ros"), (0, 215, 60, 104, "vr_san"), (-130, 200, 58, 96, "vr_ros"), (136, 208, 60, 100, "vr_sag"), (-34, 66, 15, 24, "vr_san"), (38, 68, 16, 26, "vr_ros"), (-150, 90, 34, 40, "vr_ros"), (150, 100, 36, 44, "vr_san"))):
            o = rock(f"vr_rk{i}", R_, h, 60 + i, m[k], 52, 150, (rng.uniform(-0.2, 0.2), 0.0), r)
            o.location = (x, y, -4.0)
            for j in range(5):
                a, d = rng.uniform(0, 2 * PI), R_ * rng.uniform(0.1, 0.7)
                px, py = d * C(a), -abs(d * S(a))
                cypress(m, r, (x + px, y + py, topz(o, px, py) - 4.6), rng.uniform(4.0, 7.5), 10 * i + j)
        self.cl = [cloud(m, "vr_cl", r, p, s, 5 + i) for i, (p, s) in enumerate((((-120, 330, 150), 26), ((40, 340, 172), 32), ((150, 335, 132), 22), ((-30, 345, 128), 17), ((-210, 340, 180), 24), ((230, 350, 178), 28)))]
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.k, self.lk = m["cloudk"], m["clinek"]
        self.set(False)

    def set(self, on, glow=0.0, t=0.0):
        show(self.all, on)
        self.k.inputs["Emission Strength"].default_value, self.lk.inputs["Emission Strength"].default_value = glow, glow
        for i, e in enumerate(self.cl):
            e.location.x = (-120, 40, 150, -30, -210, 230)[i] + 0.8 * t


def gz(x, y):
    """The ground: the lowest street at 0, below it the slope and the road that comes up."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.clip(-y - 6.0, 0, None)
    n1 = V.nz(x.ravel(), y.ravel(), 0.05, 7.0).reshape(x.shape)
    n2 = V.nz(x.ravel(), y.ravel(), 0.35, 8.0).reshape(x.shape)
    rd = np.exp(-((x - roadx(y)) / 1.5) ** 4)
    side = 0.16 * np.clip(np.abs(x - roadx(y)) - 2.0, 0, 40)
    return -0.17 * d + (0.9 * n1 + 0.10 * n2) * sm(d / 5) * (1 - 0.9 * rd) + side * sm(d / 14) * (1 - rd) * 0.6 - 0.02 * sm(np.clip(y + 6, 0, 1))


def roadx(y):
    return 3.4 * np.sin((np.asarray(y, float) + 6) * 0.060) * sm((-np.asarray(y, float) - 6) / 10)


def gz1(x, y):
    return float(gz(np.array([x]), np.array([y]))[0])


class Slope:
    """Below the village: the road, dry grass, poppies."""

    def __init__(self, m):
        r = self.root = H.empty("vr_slope")
        x, y = np.meshgrid(np.concatenate([np.linspace(-120, -14, 40), np.linspace(-13, 13, 150), np.linspace(14, 120, 40)]), np.concatenate([np.linspace(-150, -60, 60), np.linspace(-59, 0.5, 260)]))
        z = gz(x, y)
        o = SA.gridfast("vr_soil", x, y, z, m["vr_earth"], dict(rd=np.maximum(np.exp(-((x - roadx(y)) / 1.35) ** 4), sm((y + 7.5) / 1.5))))
        o.parent = r
        rng = random.Random(4)
        for k, (key, n, h) in enumerate((("vr_tuft", 1500, 0.36), ("vr_tuft2", 2400, 0.42))):
            me = D.tuft(rng, m[key], 22, h, 0.5)
            sp = []
            while len(sp) < n:
                a, b = rng.uniform(-34, 34), rng.uniform(-62, -7.6)
                if abs(a - float(roadx(b))) > 1.5:
                    sp.append((a, b, gz1(a, b) - 0.02, rng.uniform(0.6, 1.5), rng.uniform(0, 6.28)))
            W.scatter(f"vr_gr{k}", me, sp).parent = r
        for i in range(26):
            a, b = rng.uniform(-30, 30), rng.uniform(-60, -9)
            if abs(a - float(roadx(b))) > 3.0:
                q = rock("vr_bould", rng.uniform(0.5, 1.7), rng.uniform(0.5, 1.5), 200 + i, m[rng.choice(("vr_lil", "vr_ros", "vr_san"))], 16, 50, (0, 0), r)
                q.location = (a, b, gz1(a, b) - 0.15)
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.set(False)

    def set(self, on):
        show(self.all, on)

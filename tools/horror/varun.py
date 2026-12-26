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
    moremats(m), peoplemats(m), kitchenmats(m)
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
        zz = np.where(d2 < 0.90, top - 1.25 * q + 1.25 * q * np.sqrt(np.clip(1 - d2, 0.1, None)), top - 1.25 * q + 1.25 * q * 0.3162 - (2.6 + 0.9 * r.random()) * (np.sqrt(d2) - 0.9487) * q)
        up = zz > z1
        z2 = np.where(up, z1, np.maximum(z2, zz))
        lt = np.where(up, np.where(d2 < 0.9, w ** 0.9, 0.355 * np.exp(-(np.sqrt(d2) - 0.9487) * 2.2)), lt)
        z1 = np.where(up, zz, z1)
    cr = np.exp(-np.clip(z1 - z2, 0, None) / (0.012 * h + 0.012 * R_))
    z = np.maximum(z1, -0.25 * h) + base
    lt, cr = blur(lt, 3), blur(np.where(z2 > -1e5, cr, 0), 2)
    z = blur(z, 1)
    o = SA.gridfast(name, x, y, z, m, dict(lt=lt, cr=cr * 0.75))
    o.parent = par
    return o


def blur(a, n):
    """Neighbours averaged n times."""
    for _ in range(n):
        q = np.pad(a, 1, mode="edge")
        a = (4 * a + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 8
    return a


def rockwall(name, X, Z, seed, m, par, deep=5.0, n=70, size=(3.6, 7.5)):
    """A cliff of painted columns, seen from -Y: round heads, each pale at its top, one in front of the other, the lower the further forward."""
    r = np.random.default_rng(seed)
    C_ = []
    for j in range(n):
        u = r.random()
        cx, top = r.uniform(*X), Z[0] + (Z[1] - Z[0]) * (1.04 - 0.95 * u)
        rx = r.uniform(*size) * 0.5 * (0.75 + 0.5 * u)
        C_.append((cx, top, rx, deep * (0.10 + 0.75 * u) * r.uniform(0.8, 1.2), r.uniform(0, 9)))
    C_ = np.array(C_)
    a = np.radians(np.linspace(-112, 112, 27))
    V_, L_, K_, F_, at = [], [], [], [], 0
    for j, (cx, top, rx, base, ph) in enumerate(C_):
        zb = top - 1.15 * rx
        zz = np.concatenate([np.linspace(Z[0], zb, max(3, int((zb - Z[0]) / 0.8)))[:-1], zb + 1.15 * rx * np.sin(np.linspace(0, PI / 2, 15))]) if zb > Z[0] + 0.5 else zb + 1.15 * rx * np.sin(np.linspace(0, PI / 2, 18))
        rr = np.sqrt(np.clip(1 - np.clip((zz - zb) / (1.15 * rx), 0, 1) ** 2, 0, 1))
        A_, Z_ = np.meshgrid(a, zz)
        w = rr[:, None] * (1 + 0.045 * np.sin(1.3 * Z_ / rx + ph) + 0.030 * np.sin(3 * A_ + ph + 0.8 * Z_ / rx))
        x, y = cx + rx * w * np.sin(A_), base + 0.95 * rx * w * np.cos(A_)
        oth = np.delete(C_, j, 0)
        q = 1 - ((x[..., None] - oth[:, 0]) / oth[:, 2]) ** 2
        ztop = oth[:, 1] - 1.15 * oth[:, 2]
        f = np.sqrt(np.clip(1 - np.clip((Z_[..., None] - ztop) / (1.15 * oth[:, 2]), 0, 1) ** 2, 0, 1))
        d = np.where((q > 0) & (Z_[..., None] < oth[:, 1]), oth[:, 3] + 0.95 * oth[:, 2] * np.sqrt(np.clip(q, 0, None)) * f, -50).max(-1)
        gap = y - d
        if (gap < -0.05).all():
            continue                                            # nobody would ever see this one
        lt = np.clip(1 - (top - Z_) / (2.6 * rx), 0.12, 1) * (0.35 + 0.65 * np.clip(np.cos(A_), 0, 1) ** 2)
        ny, nx = x.shape
        i = np.arange(nx * ny).reshape(ny, nx) + at
        F_.append(np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4))
        V_.append(np.stack([x, -y, Z_], -1).reshape(-1, 3)), L_.append(lt.ravel()), K_.append((0.75 * np.exp(-np.abs(gap) / 0.45)).ravel())
        at += nx * ny
    o = E.solid(name, np.concatenate(V_), np.concatenate(F_).tolist(), m, par, True)
    for k, w in (("lt", L_), ("cr", K_)):
        q = o.data.attributes.new(k, "FLOAT", "POINT")
        q.data.foreach_set("value", np.concatenate(w).astype(np.float32))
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
    yb = rim + 0.030 + 0.20 * (1 - Q_ ** 2) ** 0.8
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
            B.torus(name + "_hoop", 0.105, 0.0120, 0.0, m["vr_gold"], self.rg).matrix_local = tr((0, 0, -0.105)) @ rot(PI / 2, 4, "Y")
            lathe(name + "_drop", MI.round6([(0.0001, -0.012), (0.012, -0.008), (0.018, 0.0), (0.012, 0.012), (0.004, 0.026), (0.0001, 0.028)], 4), m["vr_gold"], self.rg, (0, 0, 0), 20, False).location = (0, 0, -0.236)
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
        for k, (z, w, t) in enumerate(((-0.004, 0.049, 0.0055), (-0.022, 0.050, 0.0040), (-0.040, 0.052, 0.0055))):
            q = B.torus(name + f"_bg{k}", 1.0, t / w, 0.0, m["vr_gold"], self.root)
            q.matrix_local = tr((0, 0, z)) @ Matrix.Diagonal((w, 0.90 * w, w, 1))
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
            T = M @ rot(PI * turn, 4, "Z") @ tr((s * (0.33 + 0.12 * open_), 0.05, 0.66 + 0.10 * open_)) @ rot(s * (1.05 - 1.05 * open_) + s * 0.35 * twitch, 4, "Z") @ rot(PI, 4, "Z") @ rot(s * (-0.62 + 0.14 * open_), 4, "Y") @ Matrix.Scale(0.42 + 0.22 * open_, 4)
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


# ---------------------------------------------------------------- the village
LV, DZ, DY = 6, 2.90, 4.60
HALF = (15.0, 13.2, 11.2, 9.0, 6.8, 4.6)                        # half the width of each row of houses
HOMEX = 1.55                                                    # our door, in the lowest row
STAIR = ((-6.6, 1), (5.0, -1), (-4.4, 1), (3.0, -1), (-1.6, 1))   # where the steps to the next roof start, and which way they go up


def glassmat(name="vr_glassm", cell=0.125):
    """Small panes of red, gold and green glass in lead. Returns (material, strength of the light behind it). Object x and z."""
    m, b, N, ln = tree_(name)
    tc, sc_, fl, fr, wn, rp, sx, ma, mb, mm, mx, le = N("TexCoord"), N("VectorMath"), N("VectorMath"), N("VectorMath"), N("TexWhiteNoise"), N("ValToRGB"), N("SeparateXYZ"), N("Math"), N("Math"), N("Math"), N("MixRGB"), N("Math")
    sc_.operation, sc_.inputs[1].default_value = "MULTIPLY", (1 / cell, 1 / cell, 0.0)
    fl.operation, fr.operation = "FLOOR", "FRACTION"
    ln(tc.outputs["Object"], sc_.inputs[0]), ln(sc_.outputs[0], fl.inputs[0]), ln(sc_.outputs[0], fr.inputs[0]), ln(fl.outputs[0], wn.inputs["Vector"]), ln(wn.outputs["Value"], rp.inputs[0])
    rp.color_ramp.interpolation = "CONSTANT"
    keys_(rp, [(0.0, (0.620, 0.026, 0.020)), (0.30, (0.900, 0.420, 0.040)), (0.58, (0.100, 0.330, 0.060)), (0.74, (0.900, 0.640, 0.260))])
    ln(fr.outputs[0], sx.inputs[0])
    for q, o in ((ma, "X"), (mb, "Y")):                         # 1 in the middle of a pane, 0 on the lead
        q.operation = "PINGPONG"
        q.inputs[1].default_value = 0.5
        ln(sx.outputs[o], q.inputs[0])
    mm.operation, le.operation, le.inputs[1].default_value = "MINIMUM", "GREATER_THAN", 0.085
    ln(ma.outputs[0], mm.inputs[0]), ln(mb.outputs[0], mm.inputs[1]), ln(mm.outputs[0], le.inputs[0])
    ln(le.outputs[0], mx.inputs[0]), ln(rp.outputs[0], mx.inputs[2])
    mx.inputs[1].default_value = (0.004, 0.003, 0.003, 1)
    dk = N("MixRGB")
    dk.blend_type, dk.inputs[0].default_value, dk.inputs[2].default_value = "MULTIPLY", 1.0, (0.28, 0.28, 0.28, 1)
    ln(mx.outputs[0], dk.inputs[1]), ln(dk.outputs[0], b.inputs["Base Color"]), ln(mx.outputs[0], b.inputs["Emission Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value, b.inputs["Emission Strength"].default_value = 0.10, 0.6, 0.0
    return m, b.inputs["Emission Strength"]


def moremats(m):
    n, g, met = D.mat, Q.gloss, BI._metal
    for k, a, b in ((0, (0.560, 0.360, 0.200), (0.455, 0.280, 0.150)), (1, (0.690, 0.560, 0.430), (0.590, 0.465, 0.345)), (2, (0.500, 0.235, 0.150), (0.400, 0.180, 0.112)), (3, (0.700, 0.545, 0.410), (0.600, 0.450, 0.325)), (4, (0.640, 0.380, 0.310), (0.530, 0.300, 0.240))):
        m[f"vr_mud{k}"] = WD.mud(f"vr_mudm{k}", a, b, None)
    m["vr_body"], m["vr_roof"] = n("vr_body", (0.470, 0.300, 0.165), 0.95, (0.380, 0.235, 0.125), 1.4, 0.3), n("vr_roof", (0.610, 0.435, 0.265), 0.95, (0.500, 0.340, 0.195), 1.2, 0.5)
    m["vr_beam"], m["vr_frame"] = U._wood("vr_beamm", (0.235, 0.140, 0.075), (0.150, 0.085, 0.045), "y", 1.6, 0.4), U._wood("vr_framem", (0.290, 0.165, 0.085), (0.190, 0.105, 0.052), "z", 1.6, 0.3)
    for k, a, b in (("vr_dred", (0.440, 0.050, 0.035), (0.330, 0.034, 0.026)), ("vr_dgrn", (0.130, 0.210, 0.075), (0.095, 0.155, 0.055)), ("vr_dsaf", (0.720, 0.380, 0.055), (0.580, 0.290, 0.040)), ("vr_dbrn", (0.250, 0.130, 0.065), (0.180, 0.092, 0.045))):
        m[k] = WD.paintwood(k + "m", a, b)
    m["vr_glass"], m["winK"] = glassmat()
    m["vr_carp"] = VD.stripes("vr_carpm", [(0.420, 0.040, 0.036), (0.640, 0.380, 0.110), (0.420, 0.040, 0.036), (0.110, 0.042, 0.055), (0.720, 0.590, 0.400), (0.110, 0.042, 0.055)], 0.42, "Y", 0.3)
    m["vr_rug"] = VD.stripes("vr_rugm", [(0.480, 0.045, 0.040), (0.700, 0.420, 0.120), (0.480, 0.045, 0.040), (0.120, 0.045, 0.060), (0.780, 0.640, 0.440), (0.120, 0.045, 0.060)], 0.42, "Z", 0.3)
    m["vr_rug2"] = VD.stripes("vr_rug2m", [(0.700, 0.360, 0.070), (0.330, 0.060, 0.070), (0.760, 0.600, 0.400), (0.330, 0.060, 0.070)], 0.34, "Z", 0.3)
    m["vr_pot"], m["vr_leaf"], m["vr_chil"] = n("vr_pot", (0.520, 0.215, 0.110), 0.85, (0.420, 0.165, 0.085), 7, 0.2), n("vr_leaf", (0.110, 0.210, 0.060), 0.7, (0.070, 0.150, 0.040), 9, 0.2), g(n("vr_chil", (0.560, 0.026, 0.014), 0.35), 0.3, 0.45)
    m["vr_lin"], m["vr_lin2"], m["vr_lin3"] = n("vr_lin", (0.780, 0.740, 0.650), 0.95, (0.690, 0.645, 0.550), 260, 0.2), n("vr_lin2", (0.620, 0.150, 0.110), 0.95, (0.520, 0.115, 0.085), 260, 0.2), n("vr_lin3", (0.760, 0.480, 0.130), 0.95, (0.650, 0.390, 0.100), 260, 0.2)
    m["vr_warm"], m["warmK"] = V.emit("vr_warmm", (1.0, 0.62, 0.28), 0.0)
    m["vr_iron"] = n("vr_iron", (0.040, 0.036, 0.034), 0.6)
    return m


class Village:
    """Six rows of clay houses, one above the other. set(on, lit): lit = how bright the windows are."""

    def __init__(self, m):
        r = self.root = H.empty("vr_village")
        rng = random.Random(21)
        beams, frames, bars, self.doors, steps = [], [], [], [], []
        for k in range(LV):
            W_, y0, z0 = HALF[k], k * DY, k * DZ
            top = HALF[k] + 0.25
            bx("vr_body", (0, y0 + 0.34 + (DY + 3.0) / 2, z0 + DZ / 2 - 0.10), (2 * W_ - 0.10, DY + 3.0, DZ - 0.10), m["vr_body"], r, 0.0)
            # the roof, which is a street
            nx = int(2 * top / 0.25)
            x, v = np.meshgrid(np.linspace(-top, top, nx), np.linspace(0, 1, 24))
            y = y0 - 0.36 + 0.10 * V.nz(x.ravel(), 0 * x.ravel() + k * 9.0, 0.7, 3.0).reshape(x.shape) * (1 - v) + (DY + 0.7) * v
            z = z0 + DZ + 0.03 * V.nz(x.ravel(), y.ravel(), 0.5, 5.0).reshape(x.shape) * sm(v * 6)
            f = np.concatenate([np.stack([x[0], y[0] + 0.05, z0 + DZ - 0.17 + 0 * x[0]])[:, None], np.stack([x[0], y[0] - 0.02, z0 + DZ - 0.13 + 0 * x[0]])[:, None], np.stack([x[0], y[0] - 0.03, z0 + DZ - 0.05 + 0 * x[0]])[:, None]], 1)
            o = SA.gridfast("vr_roof", np.concatenate([f[0], x]), np.concatenate([f[1], y]), np.concatenate([f[2], z]), m["vr_roof"])
            o.parent = r
            for s in (-1, 1):
                bx("vr_edge", (s * (top - 0.02), y0 + DY / 2, z0 + DZ - 0.09), (0.06, DY + 0.7, 0.16), m["vr_roof"], r, 0.02)
            a = -W_ + 0.2
            while a < W_:
                q = rng.uniform(0.045, 0.062)
                beams.append((a + rng.uniform(-0.04, 0.04), y0, z0 + DZ - 0.235, q, rng.uniform(0.18, 0.34)))
                a += 0.52
            # houses
            xs = [-W_]
            while xs[-1] < W_ - 5.6:
                xs.append(xs[-1] + rng.uniform(3.4, 4.8))
            xs.append(W_)
            if k == 0:
                xs = [-W_, -10.6, -6.9, -2.6, HOMEX + 2.3, 7.9, 11.6, W_]
            st = STAIR[k] if k < 5 else None
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                w = b - a
                kind = 3 if (k, i) == (0, 3) else rng.choice((0, 1, 2, 3, 4))
                dx = HOMEX - a if (k, i) == (0, 3) else rng.uniform(0.9, w - 0.9)
                holes, wins = [(dx - 0.47, dx + 0.47, 0.0, 2.02)], []
                for c in (0.75, w / 2, w - 0.75):
                    ww = 0.86 if (k, i) == (0, 3) else rng.choice((0.62, 0.74, 0.86))
                    if abs(c - dx) > ww / 2 + 0.47 + 0.30 and (rng.random() < 0.85 or (k, i) == (0, 3)) and all(abs(c - q[0]) > ww + 0.3 for q in wins):
                        wins.append((c, ww, 1.02))
                        holes.append((c - ww / 2, c + ww / 2, 0.92, 1.94))
                e = H.empty("vr_house", r, (a, y0 + rng.uniform(-0.10, 0.10), z0))
                E.wall("vr_wall", 0.0, w + 0.02, DZ - 0.10, holes, m[f"vr_mud{kind}"], e, 0.028, 3.1 * (10 * k + i), 0.17, 0.24)
                for c, ww, hh in wins:
                    q = Q.plane("vr_pane", -ww / 2, ww / 2, -hh / 2, hh / 2, 0.0, m["vr_glass"], 2, 2, e, 1)
                    q.matrix_local = tr((c, 0.17, 1.43)) @ rot(PI / 2, 4, "X")
                    for u in (-1, 1):
                        frames += [(tr((a + c + u * (ww / 2 - 0.03), e.location.y + 0.13, z0 + 1.43)), (0.07, 0.09, hh)), (tr((a + c, e.location.y + 0.13, z0 + 1.43 + u * (hh / 2 - 0.03))), (ww, 0.09, 0.07))]
                    frames.append((tr((a + c, e.location.y + 0.13, z0 + 1.43)), (0.045, 0.075, hh)))
                    frames.append((tr((a + c, e.location.y - 0.03, z0 + 0.90)), (ww + 0.22, 0.20, 0.05)))
                for u in (-1, 1):
                    frames.append((tr((a + dx + u * 0.445, e.location.y + 0.10, z0 + 1.0)), (0.09, 0.14, 2.02)))
                frames.append((tr((a + dx, e.location.y + 0.08, z0 + 2.03)), (1.16, 0.20, 0.10)))
                bx("vr_sill", (dx, -0.05, 0.035), (1.05, 0.42, 0.07), m["vr_roof"], e, 0.015)
                h = H.empty("vr_leaf", e, (dx - 0.40, 0.11, 0.07))
                key = "vr_dred" if (k, i) == (0, 3) else rng.choice(("vr_dred", "vr_dgrn", "vr_dsaf", "vr_dbrn"))
                BZ.boxes("vr_leafb", [(tr((0.40, 0, 0.955)), (0.80, 0.045, 1.91))], m[key], h)
                BZ.boxes("vr_leafp", [(tr((0.40, -0.028, zz)), (0.80, 0.022, 0.10)) for zz in (0.12, 0.95, 1.78)] + [(tr((xx, -0.026, 0.95)), (0.09, 0.018, 1.90)) for xx in (0.05, 0.75)], m[key], h)
                B.torus("vr_knock", 0.045, 0.008, 0.0, m["vr_iron"], h).matrix_local = tr((0.66, -0.045, 1.08)) @ rot(PI / 2, 4, "X")
                bx("vr_dark", (dx, 0.32, 1.0), (1.1, 0.02, 2.1), m["vr_warm"], e, 0.0)
                if (k, i) == (0, 3):
                    self.home, self.doorY = h, e.location.y
                self.doors.append(h)
                self._dress(m, e, rng, w, wins, dx, k, (k, i) == (0, 3))
            if st:                                              # up to the next roof
                sx, d = st
                for j in range(12):
                    steps.append((tr((sx + d * 0.30 * j, y0 - 0.62, z0 + DZ * (j + 1) / 24)), (0.31, 0.95, DZ * (j + 1) / 12)))
        BZ.boxes("vr_steps", steps, m["vr_mud2"], r)
        BZ.boxes("vr_frames", frames, m["vr_frame"], r)
        E.tubes("vr_beams", [[(x, y - 0.30 - l, z), (x, y + 0.30, z)] for x, y, z, q, l in beams], 0.055, m["vr_beam"], r, 9)
        E.tubes("vr_beame", [[(x, y - 0.301 - l, z), (x, y - 0.30 - l, z)] for x, y, z, q, l in beams], 0.055, m["vr_beam"], r, 9)
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.k, self.wk = m["winK"], m["warmK"]
        self.set(False)

    def _dress(self, m, e, rng, w, wins, dx, k, home):
        """Pots, rugs, washing, peppers."""
        for c, ww, hh in wins:
            if rng.random() < 0.55 or home:
                for u in (-0.2, 0.18):
                    self.pot(m, e, (c + u, -0.05, 0.925), 0.55, rng)
        for s in (-1, 1):
            if rng.random() < 0.6 or home:
                self.pot(m, e, (dx + s * 0.78, -0.32, 0.0), rng.uniform(0.9, 1.35), rng)
        if k and rng.random() < 0.6:                            # a rug over the edge of the roof
            c, W_ = rng.uniform(0.9, w - 0.9), rng.uniform(0.8, 1.2)
            y = lambda u, v: np.where(v < 0.25, -0.42 + 0.35 * (0.25 - v) / 0.25, -0.44 - 0.03 * np.sin(7 * u) * v)    # noqa: E731
            o = V.grid("vr_rugo", 14, 20, lambda u, v: (c + W_ * (u - 0.5), y(u, v), DZ + 0.035 - np.clip(v - 0.25, 0, 1) * 1.25), m[rng.choice(("vr_rug", "vr_rug2"))])
            o.parent = e
        if not home and rng.random() < 0.35:                    # peppers drying
            c = dx + rng.choice((-0.68, 0.68))
            L = []
            for j in range(46):
                z, a = 1.95 - 0.018 * j, rng.uniform(0, 6.28)
                L.append([(c + 0.02 * C(a), -0.045 + 0.02 * S(a), z), (c + 0.055 * C(a), -0.055 + 0.04 * S(a) - 0.01, z - 0.045), (c + 0.050 * C(a), -0.055 + 0.04 * S(a) - 0.01, z - 0.10)])
            E.tubes("vr_chilo", L, 0.0085, m["vr_chil"], e, 6)

    @staticmethod
    def pot(m, par, at, k, rng):
        lathe("vr_poto", MI.round6([(0.0001, 0.0), (0.085 * k, 0.0), (0.095 * k, 0.02 * k), (0.125 * k, 0.17 * k), (0.140 * k, 0.185 * k), (0.138 * k, 0.215 * k), (0.115 * k, 0.21 * k), (0.105 * k, 0.17 * k), (0.0001, 0.17 * k)], 3), m["vr_pot"], par, at, 26, False)
        vs, fs = [], []
        for _ in range(60):
            a, q, h = rng.uniform(0, 6.28), rng.uniform(0.02, 0.15) * k, rng.uniform(0.20, 0.42) * k
            c = V3((at[0] + q * C(a), at[1] + q * S(a), at[2] + h))
            t = V3((C(a + 0.6), S(a + 0.6), 0.2)) * 0.038 * k
            u = V3((-S(a), C(a), rng.uniform(-0.4, 0.8))) * 0.030 * k
            b = len(vs)
            vs += [tuple(c - t), tuple(c - u), tuple(c + t), tuple(c + u)]
            fs.append((b, b + 1, b + 2, b + 3))
        E.solid("vr_potl", vs, fs, m["vr_leaf"], par, False)
        me = []
        for _ in range(7):
            a, q, h = rng.uniform(0, 6.28), rng.uniform(0.02, 0.13) * k, rng.uniform(0.34, 0.50) * k
            me.append((at[0] + q * C(a), at[1] + q * S(a), at[2] + h))
        vs, fs = [], []
        for x, y, z in me:
            b, q = len(vs), 0.026 * k
            for i in range(4):
                for j in range(8):
                    e_, a = PI * (i + 0.02) / 3.04, 2 * PI * j / 8
                    vs.append((x + q * S(e_) * C(a), y + q * S(e_) * S(a), z + 0.8 * q * C(e_)))
            fs += [(b + i * 8 + j, b + i * 8 + (j + 1) % 8, b + (i + 1) * 8 + (j + 1) % 8, b + (i + 1) * 8 + j) for i in range(3) for j in range(8)]
        E.solid("vr_potf", vs, fs, m["vr_flo"], par)

    def set(self, on, lit=0.0, door=0.0, warm=None):
        """door: how far ours stands open (radians)."""
        show(self.all, on)
        self.k.default_value = 1.5 * lit
        self.wk.inputs["Emission Strength"].default_value = (0.9 * lit if warm is None else warm)
        self.home.rotation_euler = (0, 0, door)


# ---------------------------------------------------------------- people
def peoplemats(m):
    n, g = D.mat, Q.gloss
    for k, c in (("vr_me", (0.450, 0.262, 0.172)), ("vr_mom", (0.470, 0.280, 0.188))):
        m[k] = n(k, c, 0.48, tuple(0.86 * q for q in c), 26, 0.05)
        m[k + "n"] = g(n(k + "n", tuple(min(1, 1.18 * q) for q in c), 0.35), 0.3, 0.4)
    m["vr_hblk"], m["vr_iris"], m["vr_hgry"] = n("vr_hblk", (0.026, 0.018, 0.016), 0.42, (0.014, 0.010, 0.010), 300, 0.1), None, n("vr_hgry", (0.360, 0.345, 0.330), 0.6, (0.230, 0.220, 0.210), 300, 0.1)
    m["vr_iris"] = m["fu_iris"]
    m["vr_jump"], m["vr_jeans"], m["vr_shoe"] = n("vr_jump", (0.600, 0.085, 0.045), 0.95, (0.470, 0.055, 0.032), 230, 0.45), n("vr_jeans", (0.170, 0.120, 0.090), 0.9, (0.120, 0.085, 0.064), 260, 0.3), g(n("vr_shoe", (0.760, 0.710, 0.620), 0.5), 0.45, 0.3)
    m["vr_pack"], m["vr_pack2"], m["vr_strap"] = n("vr_pack", (0.880, 0.560, 0.040), 0.75, (0.780, 0.470, 0.030), 160, 0.25), n("vr_pack2", (0.640, 0.300, 0.035), 0.8, (0.540, 0.240, 0.028), 160, 0.25), n("vr_strap", (0.090, 0.060, 0.045), 0.9)
    m["vr_must"], m["vr_plum"], m["vr_rasp"] = n("vr_must", (0.740, 0.440, 0.070), 0.95, (0.610, 0.345, 0.050), 230, 0.45), n("vr_plum", (0.150, 0.055, 0.085), 0.9, (0.110, 0.038, 0.062), 240, 0.3), n("vr_rasp", (0.600, 0.060, 0.150), 0.95, (0.480, 0.042, 0.115), 230, 0.4)
    m["vr_olive"], m["vr_oat"], m["vr_rust"], m["vr_choc"] = n("vr_olive", (0.230, 0.230, 0.110), 0.95, (0.170, 0.170, 0.080), 230, 0.4), n("vr_oat", (0.660, 0.560, 0.410), 0.95, (0.560, 0.465, 0.330), 230, 0.4), n("vr_rust", (0.540, 0.190, 0.070), 0.95, (0.430, 0.145, 0.052), 230, 0.4), n("vr_choc", (0.140, 0.085, 0.055), 0.95, (0.100, 0.060, 0.040), 230, 0.3)
    m["vr_cast"], m["vr_ink"] = n("vr_cast", (0.840, 0.820, 0.770), 0.95, (0.760, 0.735, 0.680), 34, 0.5), n("vr_ink", (0.450, 0.040, 0.030), 0.8)
    m["vr_wood"] = U._wood("vr_woodm", (0.440, 0.270, 0.140), (0.330, 0.195, 0.098), "z", 1.5, 0.2)
    return m


class Me:
    """Me: a red jumper, a yellow backpack. stand(...) as mere.Sam; pack=False leaves the pack at home."""

    def __init__(self, m, name="vme", k=0.88):
        self.k = k
        p = self.p = SL.pupil(m, name, k, "vr_me", "vr_me", "vr_men", "vr_hblk", "boy", "vr_jump", "vr_jeans", "vr_shoe", iris="vr_iris")
        sleeves(m, p, name, "vr_jump")
        r, zs = p.g.root, p.g.zs
        f = TI.fine
        self.bag = [TI._loft(name + "_bag", f([(zs - 0.400, 0.070, 0.040, 0.165), (zs - 0.394, 0.112, 0.068, 0.165), (zs - 0.30, 0.124, 0.082, 0.170), (zs - 0.16, 0.122, 0.078, 0.168), (zs - 0.045, 0.108, 0.064, 0.158), (zs + 0.005, 0.078, 0.042, 0.148), (zs + 0.012, 0.040, 0.020, 0.146)]), m["vr_pack"], r, 56, 0.72, 0.03, 3),
                    TI._loft(name + "_pok", f([(zs - 0.375, 0.050, 0.020, 0.238), (zs - 0.370, 0.086, 0.034, 0.238), (zs - 0.29, 0.090, 0.038, 0.242), (zs - 0.215, 0.084, 0.032, 0.238), (zs - 0.208, 0.050, 0.018, 0.236)]), m["vr_pack2"], r, 44, 0.7, 0.02, 4)]
        D.tube(name + "_zip", [V3((-0.084 + 0.168 * u, 0.279 - 0.02 * (2 * u - 1) ** 2, zs - 0.228)) for u in np.linspace(0, 1, 12)], 0.0032, m["vr_strap"], r)
        self.loop0 = V3((0, 0.120, zs + 0.075))                 # the loop it is picked up by
        D.tube(name + "_loop", D.bez([V3((-0.026, 0.112, zs - 0.004)), V3((-0.030, 0.118, zs + 0.060)), V3((0, 0.120, zs + 0.088)), V3((0.030, 0.118, zs + 0.060)), V3((0.026, 0.112, zs - 0.004))], 30), 0.0065, m["vr_strap"], r)
        for s in (-1, 1):
            P = [V3((s * 0.060, 0.112, zs - 0.020)), V3((s * 0.082, 0.075, zs + 0.012)), V3((s * 0.092, 0.010, zs + 0.022)), V3((s * 0.092, -0.052, zs - 0.008)), V3((s * 0.092, -0.094, zs - 0.070)), V3((s * 0.098, -0.112, zs - 0.150)), V3((s * 0.114, -0.100, zs - 0.235)), V3((s * 0.140, -0.050, zs - 0.300)), V3((s * 0.136, 0.040, zs - 0.330)), V3((s * 0.105, 0.110, zs - 0.340))]
            q = [P[0]]
            for a, b in zip(P, P[1:]):
                q += [a.lerp(b, w) for w in (0.25, 0.5, 0.75, 1.0)]
            q = [q[0]] + [(q[i - 1] + 2 * q[i] + q[i + 1]) / 4 for i in range(1, len(q) - 1)] + [q[-1]]
            strap(name + "_strap", q, 0.017, m["vr_strap"], r)
        self.bag = [o for o in fam(r) if o.name.startswith((name + "_bag", name + "_pok", name + "_zip", name + "_loop", name + "_strap"))]
        self.hide()

    @property
    def eye(self):
        return self.p.eye

    def hide(self):
        self.p.hide()

    def objs(self):
        return self.p.objs()

    def stand(self, *a, pack=True, **kw):
        M = self.p.stand(*a, **kw)
        for o in self.bag:
            o.hide_render = o.hide_viewport = not pack
        self.M = M
        return M

    def loop(self):
        """Where the loop is, in the world."""
        return self.M @ self.loop0


def strap(name, P, w, m, par):
    a, b = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        out = V3((p.x * 0.30, p.y, 0.10)).normalized()
        s = t.cross(out).normalized()
        a.append(tuple(p - s * w + out * 0.004)), b.append(tuple(p + s * w + out * 0.004))
    n = len(P)
    o = E.solid(name, a + b, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, par)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    return o


def sleeves(m, p, name, key):
    """Long knitted sleeves for a child: its bare forearms go in, a cuff at the wrist."""
    for i, (u, f) in enumerate(p.g.arms):
        for q in (u, f):
            for o in fam(q):
                if o.name.startswith("h_sleeve_el"):
                    o.data.materials[0], o.scale = m[key], (0.94,) * 3
        A_ = p.g.A
        rows = []
        for u_ in np.linspace(0, 1, 40):
            z = 0.010 - (A_ - 0.016) * u_
            w = 0.0450 - 0.0105 * u_ + 0.0022 * S(26 * u_) * (0.4 + 0.6 * u_) - (0.004 if u_ > 0.90 else 0) + (0.0015 * S(140 * u_) if u_ > 0.90 else 0)
            rows.append([(C(a) * w * 0.96, S(a) * w, z) for a in [2 * PI * j / 40 for j in range(40)]])
        o = D.loft(name + "_slv", rows, m[key], f, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.004


def mina(m, name="vmi"):
    """My little sister."""
    p = SL.pupil(m, name, 0.64, "vr_me", "vr_me", "vr_men", "vr_hblk", "girl", "vr_must", "vr_plum", "vr_shoe", iris="vr_iris")
    sleeves(m, p, name, "vr_must")
    return p


def soft(v):
    """Fuller cheeks, a rounder chin."""
    import soot as SO
    for a, b_, r in (((0.046, -0.050, -0.056), (0.0100, -0.0050, 0.0), 0.034), ((0.040, -0.040, -0.088), (0.0030, -0.0020, 0.006), 0.028), ((0.0, -0.078, -0.098), (0.0, 0.003, 0.007), 0.026)):
        v = SO.bump(v, a, b_, r)
    return v


class Mama(FU.Mama):
    """Mom: black hair tied at the neck, a round face."""

    def __init__(self, m):
        import soot as SO
        was = FU.MomHead
        FU.MomHead = lambda *a, **k: SO.warped(soft, was, *a, **k)
        try:
            super().__init__(m)
        finally:
            FU.MomHead = was


def mom(m, wool="vr_rasp", hair="vr_hblk"):
    return Mama(dict(m, fu_skin=m["vr_mom"], fu_nail=m["vr_momn"], fu_wool=m[wool], fu_jeand=m["vr_choc"], fu_hair=m[hair], fu_bark=m["vr_strap"]))


def man(m, name, shirt, trous, hair, seed, k=1.08, skin=(0.470, 0.290, 0.195), hat=None, sculpt="deacon"):
    return BT.Homem(dict(m, leath=m["vr_strap"], menail=m["vr_momn"], iris=m["vr_iris"], bhair=m[hair]), name, k, skin, shirt, trous, hair, sculpt, (((0.050, -0.055, -0.045), (0.006, -0.002, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, 0.001, 0.002), 0.020)), hat or "vr_olive", seed, 0)


class Uncle:
    """My uncle: a leg in plaster that everyone has written on, two crutches."""

    def __init__(self, m):
        self.b = man(m, "vun", "vr_oat", "vr_olive", "vr_hblk", 17, 1.08)
        th, sh, ft = self.b.g.leg[1]
        c = self.c = H.empty("vun_cast", sh)
        lathe("vun_castl", MI.round6([(0.060, 0.02), (0.084, 0.018), (0.088, 0.0), (0.086, -0.10), (0.082, -0.24), (0.072, -0.36), (0.070, -0.42), (0.050, -0.425)], 4), m["vr_cast"], c, (0, 0.002, 0), 40, False)
        for o in fam(ft):
            if o.name.startswith(("l_foot", "l_sole")):
                o.data = o.data.copy()
                o.data.materials[0] = m["vr_cast"]
        for i, w in enumerate(("WORSE", "BAD LUCK", "UGH")):
            K_ = __import__("car")
            K_.text(f"vun_t{i}", w, 0.042, m["vr_ink"], (0.0, -0.092, -0.07 - 0.085 * i), (PI / 2, 0.12 * (-1) ** i, 0), c, 0.001)
        self.cr = []
        for i in range(2):
            e = H.empty("vun_cr")
            for s in (-1, 1):
                D.tube("vun_ct", D.bez([V3((0, 0, 0.10)), V3((s * 0.004, 0, 0.34)), V3((s * 0.050, 0, 0.62)), V3((s * 0.054, 0, 1.24))], 20), 0.0115, m["vr_wood"], e)
            D.tube("vun_ch", [V3((-0.052, 0, 0.86)), V3((0.052, 0, 0.86))], 0.014, m["vr_strap"], e)
            D.tube("vun_ca", [V3((-0.085, 0, 1.262)), V3((-0.04, 0, 1.245)), V3((0.04, 0, 1.245)), V3((0.085, 0, 1.262))], 0.024, m["vr_strap"], e)
            D.tube("vun_cf", [V3((0, 0, 0.0)), V3((0, 0, 0.12))], 0.0145, m["vr_strap"], e)
            self.cr.append(e)
        self.hide()

    def hide(self):
        self.b.hide()
        for e in self.cr:
            e.matrix_world = FAR

    def objs(self):
        return self.b.objs() + [o for e in self.cr for o in fam(e) if o.type != "EMPTY"]


def bake(name, objs):
    """Everything that is posed right now as one mesh that can stand in many places."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    V_, F_, S_, M_, mats_, base = [], [], [], [], [], 0
    for o in objs:
        if o.type not in ("MESH", "CURVE") or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        n = len(me.vertices)
        if not n or not len(me.polygons):
            bpy.data.meshes.remove(me)
            continue
        co = np.empty(3 * n, np.float32)
        me.vertices.foreach_get("co", co)
        W_ = np.array(o.matrix_world)
        co = co.reshape(-1, 3) @ W_[:3, :3].T + W_[:3, 3]
        li, lt, mi, sh = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), bool)
        me.loops.foreach_get("vertex_index", li), me.polygons.foreach_get("loop_total", lt), me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("use_smooth", sh)
        slot = []
        for q in (me.materials or [None]):
            if q not in mats_:
                mats_.append(q)
            slot.append(mats_.index(q))
        V_.append(co), F_.append((li + base, lt)), S_.append(sh), M_.append(np.array(slot, np.int32)[np.clip(mi, 0, len(slot) - 1)])
        base += n
        bpy.data.meshes.remove(me)
    co, li, lt = np.concatenate(V_), np.concatenate([a for a, _ in F_]), np.concatenate([b for _, b in F_])
    out = bpy.data.meshes.new(name)
    out.vertices.add(len(co)), out.loops.add(len(li)), out.polygons.add(len(lt))
    out.vertices.foreach_set("co", co.astype(np.float32).ravel()), out.loops.foreach_set("vertex_index", li)
    out.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
    for q in mats_:
        out.materials.append(q)
    out.polygons.foreach_set("use_smooth", np.concatenate(S_)), out.polygons.foreach_set("material_index", np.concatenate(M_))
    out.update(calc_edges=True)
    return out


class Crowd:
    """The whole village: six people, each in three attitudes, as often as needed. set([(which, attitude, matrix)]): attitude 0 begging the sky, 1 thumb down and a smile, 2 arms up for joy."""

    def __init__(self, m, n=44):
        A_ = lambda F, n_: (V3(F), V3(n_))    # noqa: E731
        mk = (lambda: man(m, "vca", "vr_rust", "vr_choc", "vr_hblk", 31, 1.06), lambda: mom(m, "vr_must", "vr_hblk"), lambda: man(m, "vcb", "vr_olive", "vr_plum", "vr_hgry", 33, 1.10, (0.520, 0.335, 0.235)), lambda: mom(m, "vr_oat", "vr_hgry"),
              lambda: mina(m, "vcc"), lambda: SL.pupil(m, "vcd", 0.80, "vr_me", "vr_me", "vr_men", "vr_hblk", "boy", "vr_oat", "vr_plum", "vr_shoe", iris="vr_iris"))
        self.me = []
        for i, f in enumerate(mk):
            p, kid, L = f(), i > 3, []
            k = (0.64 if i == 4 else 0.80) if kid else 1.0
            z = 1.0 if not kid else 0.80
            for q in range(3):
                if q == 1:
                    h = [None, B.grip(V3((0.20 * k, -0.42 * k, 1.06 * z * (k if kid else 1.0))), V3((-0.74, -0.34, -0.58)), V3((0.42, -0.90, 0.0)))]
                    face = dict(lids=0.85, smile=0.75)
                else:
                    u = 1.66 if q == 0 else 1.80
                    h = [B.grip(V3((s * (0.20 if q == 0 else 0.34) * k, (-0.26 if q == 0 else -0.06) * k, u * z * (k if kid else 1.0))), V3((s * 0.10, -0.15, 0.98)), V3((-s * 0.35, -0.90, -0.12))) for s in (-1, 1)]
                    face = dict(lids=1.0, smile=-0.1 if q == 0 else 0.8, jaw=0.7 if q == 0 else 0.8)
                nod = -0.34 if q == 0 else (-0.02 if q == 1 else -0.20)
                if kid:
                    p.stand(0, 0, 0, 0, nod=nod, hands=h, hint=(0.75, 0.25, -0.55), face=face)
                    hs = p.g.hands
                elif i in (1, 3):
                    p.pose(Matrix.Identity(4), face, nod=nod, hands=h, hint=(0.75, 0.25, -0.55))
                    hs = p.g.hands
                else:
                    p.pose(Matrix.Identity(4), face, None, nod=nod, hands=h, hint=(0.75, 0.25, -0.55))
                    hs = p.g.hands
                for w, hd in enumerate(hs):
                    hd.set(*(((1.35, 1.40, 1.45, 1.50), 0.0) if q == 1 and w == 1 else ((0.06, 0.04, 0.08, 0.14), 0.10)))
                L.append(bake(f"vr_crowd{i}{q}", p.objs()))
            self.me.append(L)
            objs = p.objs()
            for nm in [o.name for o in objs]:
                if nm in bpy.data.objects:
                    bpy.data.objects.remove(bpy.data.objects[nm])
        self.o = []
        for i in range(n):
            o = bpy.data.objects.new(f"vr_cr{i}", self.me[i % 6][0])
            bpy.context.scene.collection.objects.link(o)
            self.o.append(o)
        self.set()

    def objs(self):
        return self.o

    def set(self, L=()):
        for o, q in zip(self.o, list(L) + [None] * (len(self.o) - len(L))):
            o.hide_render = o.hide_viewport = q is None
            if q is not None:
                o.data, o.matrix_world = self.me[q[0]][q[1]], q[2]
            else:
                o.matrix_world = FAR


# ---------------------------------------------------------------- our kitchen
WINZ, WINW, WINH, WY = 1.62, 1.68, 1.44, 1.50                   # the window: middle, size, the wall it is in
KD = 2.5                                                        # the ceiling


def panemat(name, col):
    """Coloured glass you can look through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tr_, mx, fr = N("BsdfTransparent"), N("MixShader"), N("LayerWeight")
    tr_.inputs[0].default_value = (*[min(1.0, 0.16 + 0.95 * q ** 0.55) for q in col], 1)
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = (*[0.45 * q for q in col], 1), 0.08, 0.6
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), 0.10
    fr.inputs["Blend"].default_value = 0.25
    q = N("MapRange")
    q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = 0.14, 0.75
    ln(fr.outputs["Facing"], q.inputs["Value"]), ln(q.outputs["Result"], mx.inputs[0]), ln(tr_.outputs[0], mx.inputs[1]), ln(b.outputs[0], mx.inputs[2])
    ln(mx.outputs[0], next(o for o in nt.nodes if o.type == "OUTPUT_MATERIAL").inputs["Surface"])
    return m, b.inputs["Emission Strength"]


def kitchenmats(m):
    n, g, met = D.mat, Q.gloss, BI._metal
    m["vr_kwall"], m["vr_kdado"] = n("vr_kwall", (0.720, 0.560, 0.440), 0.92, (0.640, 0.485, 0.375), 1.8, 0.12), n("vr_kdado", (0.440, 0.130, 0.075), 0.85, (0.360, 0.100, 0.058), 2.4, 0.12)
    m["vr_kfloor"] = U._wood("vr_kfloorm", (0.300, 0.170, 0.090), (0.210, 0.115, 0.060), "y", 1.2, 0.2)
    m["panes"], m["paneK"] = [], []
    for i, c in enumerate(((0.930, 0.880, 0.760), (0.900, 0.840, 0.700), (0.900, 0.420, 0.030), (0.700, 0.020, 0.014), (0.070, 0.300, 0.050))):
        a, b = panemat(f"vr_pane{i}", c)
        m["panes"].append(a), m["paneK"].append(b)
    m["vr_ktab"], m["vr_cloth"] = U._wood("vr_ktabm", (0.400, 0.225, 0.115), (0.300, 0.160, 0.080), "x", 1.4, 0.15), n("vr_cloth", (0.780, 0.720, 0.610), 0.95, (0.690, 0.625, 0.520), 260, 0.25)
    m["vr_copp"], m["vr_kett"] = met(n("vr_copp", (0.800, 0.330, 0.130), 0.28, (0.640, 0.240, 0.090), 6, 0.05), 0.92), g(n("vr_kett", (0.520, 0.060, 0.040), 0.25), 0.2, 0.6)
    m["vr_ball"], m["vr_plate"] = g(n("vr_ball", (0.700, 0.030, 0.040), 0.2), 0.16, 0.6), g(n("vr_plate", (0.780, 0.700, 0.560), 0.3), 0.25, 0.5)
    m["vr_icing"], m["vr_seed"], m["vr_sponge"] = n("vr_icing", (0.860, 0.790, 0.680), 0.6, (0.800, 0.725, 0.610), 14, 0.25), g(n("vr_seed", (0.460, 0.010, 0.022), 0.15), 0.12, 0.7), n("vr_sponge", (0.560, 0.330, 0.130), 0.95)
    m["vr_flame"], m["flameK"] = V.emit("vr_flamem", (1.0, 0.56, 0.16), 0.0)
    m["vr_wax"], m["vr_wax2"] = n("vr_wax", (0.780, 0.560, 0.160), 0.5), n("vr_wax2", (0.680, 0.120, 0.090), 0.5)
    m["vr_out"], m["outK"] = V.emit("vr_outm", (0.115, 0.070, 0.140), 0.35)
    m["vr_bulb"], m["bulbK"] = V.emit("vr_bulbm", (1.0, 0.74, 0.42), 0.0)
    m["vr_shade"] = g(n("vr_shade", (0.700, 0.360, 0.060), 0.5), 0.4, 0.4)
    m["vr_foam"] = g(n("vr_foam", (0.560, 0.520, 0.640), 0.2, (0.700, 0.680, 0.780), 5.0, 0.4), 0.15, 0.7)
    m["vr_sheet"] = sheetwater()
    m["vr_drop"] = g(n("vr_drop", (0.700, 0.720, 0.760), 0.1), 0.05, 0.8)
    for k, c, q, me_ in (("rubb", (0.030, 0.028, 0.028), 0.8, 0), ("whit", (0.720, 0.700, 0.660), 0.5, 0), ("chr_", (0.62, 0.61, 0.60), 0.2, 1), ("alu", (0.50, 0.50, 0.50), 0.35, 1), ("redr", (0.450, 0.020, 0.015), 0.2, 0), ("sadl", (0.170, 0.080, 0.040), 0.5, 0), ("amberb", (0.80, 0.36, 0.05), 0.3, 0)):
        if k not in m:
            m[k] = met(n("vr_" + k, c, q), 0.9) if me_ else g(n("vr_" + k, c, q), q, 0.4)
    m["vr_paint"] = g(n("vr_paint", (0.620, 0.045, 0.030), 0.25), 0.18, 0.6)
    return m


class Kitchen:
    """Our room: a wide window of coloured glass, a table, a lamp. y = WY is the window wall; we come in from -Y.
    set(on, t, lamp, lid, tray): lid = how far the ceiling has been lifted; tray: the covered thing is still on the table."""

    def __init__(self, m):
        r = self.root = H.empty("vk_root")
        r.location = (IX, 0, 0)
        Q.plane("vk_floor", -2.3, 2.3, -2.9, WY + 0.1, 0.0, m["vr_kfloor"], 2, 2, r, 1)
        Q.plane("vk_rug", -1.15, 1.15, -1.95, 0.35, 0.012, m["vr_carp"], 2, 2, r, 1)
        x0, x1, z0, z1 = -WINW / 2, WINW / 2, WINZ - WINH / 2, WINZ + WINH / 2
        E.wall("vk_back", -2.3, 2.3, KD, [(x0, x1, z0, z1)], m["vr_kwall"], r, 0.012, 3.0, 0.09, 0.26).matrix_local = tr((0, WY, 0))
        bx("vk_dado", (0, WY - 0.012, 0.36), (4.6, 0.034, 0.72), m["vr_kdado"], r, 0.0), bx("vk_rail", (0, WY - 0.022, 0.735), (4.6, 0.05, 0.035), m["vr_frame"], r, 0.004)
        for s in (-1, 1):
            bx("vk_side", (s * 2.3, -0.65, KD / 2), (0.08, 4.5, KD), m["vr_kwall"], r, 0.0), bx("vk_sdado", (s * 2.255, -0.65, 0.36), (0.03, 4.4, 0.72), m["vr_kdado"], r, 0.0), bx("vk_srail", (s * 2.245, -0.65, 0.735), (0.05, 4.4, 0.035), m["vr_frame"], r, 0.004)
        L = []
        for s in (-1, 1):
            L += [(tr((s * (WINW / 2 - 0.028), WY + 0.09, WINZ)), (0.075, 0.12, WINH)), (tr((0, WY + 0.09, WINZ + s * (WINH / 2 - 0.028))), (WINW, 0.12, 0.075))]
        for s in (-1, 1):
            L.append((tr((s * WINW / 6, WY + 0.09, WINZ)), (0.050, 0.085, WINH)))
        BZ.boxes("vk_wf", L, m["vr_frame"], r)
        bx("vk_sill", (0, WY - 0.075, z0 - 0.022), (WINW + 0.22, 0.30, 0.045), m["vr_frame"], r, 0.006)
        self.gy = WY + 0.095                                    # where the glass is
        nx, nz = 9, 8
        cw, ch = (WINW - 0.12) / nx, (WINH - 0.12) / nz
        Vs, Fs, lead = [[] for _ in range(5)], [[] for _ in range(5)], []
        for i in range(nx):
            for j in range(nz):
                cx, cz = -WINW / 2 + 0.06 + (i + 0.5) * cw, WINZ - WINH / 2 + 0.06 + (j + 0.5) * ch
                if True:
                    rim = i in (0, nx - 1) or j in (0, nz - 1)
                    k = 2 + (i + 2 * j) % 3 if rim else 0
                    b, c4 = len(Vs[k]), [(cx - cw / 2, cz - ch / 2), (cx + cw / 2, cz - ch / 2), (cx + cw / 2, cz + ch / 2), (cx - cw / 2, cz + ch / 2)]
                    Vs[k] += [(x, self.gy, z) for x, z in c4]
                    Fs[k].append((b, b + 1, b + 2, b + 3))
                    if rim:
                        lead += [[(c4[a][0], self.gy - 0.003, c4[a][1]), (c4[(a + 1) % 4][0], self.gy - 0.003, c4[(a + 1) % 4][1])] for a in range(4)]
                    continue
                dia = [(cx - cw / 2, cz), (cx, cz - ch / 2), (cx + cw / 2, cz), (cx, cz + ch / 2)]
                k = 0 if (i + j) % 2 == 0 else 1
                b = len(Vs[k])
                Vs[k] += [(x, self.gy, z) for x, z in dia]
                Fs[k].append((b, b + 1, b + 2, b + 3))
                for a, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                    q = 2 + ((i + (sx > 0)) + 2 * (j + (sz > 0))) % 3
                    b = len(Vs[q])
                    Vs[q] += [(cx + sx * cw / 2, self.gy, cz + sz * ch / 2), (cx + sx * cw / 2, self.gy, cz), (cx, self.gy, cz + sz * ch / 2)]
                    Fs[q].append((b, b + 1, b + 2) if sx * sz > 0 else (b, b + 2, b + 1))
                lead += [[(*dia[a][:1], self.gy - 0.003, dia[a][1]), (dia[(a + 1) % 4][0], self.gy - 0.003, dia[(a + 1) % 4][1])] for a in range(4)]
        for k in range(5):
            E.solid(f"vk_glass{k}", Vs[k], Fs[k], m["panes"][k], r, False)
        E.tubes("vk_lead", lead, 0.0048, m["vr_iron"], r, 6)
        self.night = Q.plane("vk_out", -14, 14, -4, 14, 0.0, m["vr_out"], 1, 1, r, 1)
        self.night.matrix_local = tr((0, 14.0, 0)) @ rot(PI / 2, 4, "X")
        # the table
        T = self.T = H.empty("vk_tab", r, (1.06, 0.78, 0))
        lathe("vk_top", MI.round6([(0.0001, 0.752), (0.500, 0.752), (0.510, 0.742), (0.505, 0.720), (0.0001, 0.720)], 3), m["vr_ktab"], T, (0, 0, 0), 64, False)
        lathe("vk_leg", [(0.050, 0.72), (0.036, 0.45), (0.060, 0.20), (0.22, 0.04), (0.22, 0.0), (0.0001, 0.0)], m["vr_ktab"], T, (0, 0, 0), 32, False)
        self.cover = H.empty("vk_cov", T, (0, 0, 0.756))
        lathe("vk_tray", MI.round6([(0.0001, 0.0), (0.235, 0.0), (0.262, 0.018), (0.266, 0.020), (0.240, 0.006), (0.0001, 0.006)], 3), m["vr_copp"], self.cover, (0, 0, 0), 64, False)
        A_, U_ = np.meshgrid(np.linspace(0, 2 * PI, 145), np.linspace(0, 1, 50))
        q = np.interp(U_, (0, 0.35, 0.52, 0.85, 1.0), (0.0, 0.150, 0.185, 0.205, 0.235)) * (1 + 0.055 * np.sin(9 * A_) * np.clip(U_ - 0.45, 0, 1) * 2)
        z = np.interp(U_, (0, 0.30, 0.42, 0.52, 0.90, 1.0), (0.275, 0.262, 0.235, 0.180, 0.020, 0.012)) + 0.006 * np.sin(7 * A_) * (U_ < 0.5) * U_
        o = SA.gridfast("vk_clo", q * np.cos(A_), q * np.sin(A_), z, m["vr_lin2"])
        o.parent = self.cover
        # a chair with a balloon tied to it
        c = self.ch = H.empty("vk_chair", r, (-1.02, 0.86, 0))
        c.rotation_euler = (0, 0, 0.45)
        L = [(tr((sx * 0.19, sy * 0.19, 0.225)), (0.038, 0.038, 0.45)) for sx in (-1, 1) for sy in (-1, 1)] + [(tr((0, 0, 0.455)), (0.44, 0.44, 0.035))] + [(tr((sx * 0.19, 0.20, 0.70)), (0.036, 0.034, 0.48)) for sx in (-1, 1)] + [(tr((0, 0.20, zz)), (0.38, 0.022, 0.07)) for zz in (0.68, 0.80, 0.92)]
        BZ.boxes("vk_chb", L, m["vr_frame"], c)
        self.bal = H.empty("vk_bal", r)
        prof = [(0.0001, -0.175), (0.010, -0.172), (0.016, -0.160), (0.012, -0.152), (0.040, -0.130), (0.095, -0.070), (0.135, 0.010), (0.140, 0.065), (0.115, 0.125), (0.065, 0.160), (0.0001, 0.172)]
        lathe("vk_balo", MI.round6(prof, 5), m["vr_ball"], self.bal, (0, 0, 0), 48, False)
        self.str = GT.Rope(dict(m, rope=m["vr_strap"])) if False else None
        D.tube("vk_bstr", D.bez([V3((0, 0, -0.17)), V3((0.02, 0.01, -0.40)), V3((-0.015, 0, -0.62)), V3((0, 0, -0.86))], 24), 0.0022, m["vr_cloth"], self.bal)
        # the stove and the kettle
        s_ = self.stove = H.empty("vk_stove", r, (-1.72, 0.98, 0))
        bx("vk_stb", (0, 0, 0.46), (0.74, 0.62, 0.78), m["vr_iron"], s_, 0.02), bx("vk_sttop", (0, 0, 0.865), (0.80, 0.68, 0.035), m["vr_iron"], s_, 0.008), bx("vk_stdoor", (0, -0.318, 0.50), (0.42, 0.02, 0.34), m["vr_iron"], s_, 0.01)
        bx("vk_stgl", (0, -0.331, 0.50), (0.28, 0.004, 0.16), m["vr_warm"], s_, 0.0)
        D.tube("vk_pipe", [V3((0.20, 0.18, 0.88)), V3((0.20, 0.18, KD - 0.02))], 0.062, m["vr_iron"], s_)
        lathe("vk_ket", MI.round6([(0.0001, 0.0), (0.105, 0.0), (0.118, 0.02), (0.108, 0.10), (0.070, 0.150), (0.030, 0.165), (0.012, 0.172), (0.014, 0.190), (0.0001, 0.196)], 4), m["vr_kett"], s_, (-0.13, -0.05, 0.884), 40, False)
        D.tube("vk_keth", D.bez([V3((-0.225, -0.05, 0.99)), V3((-0.215, -0.05, 1.10)), V3((-0.13, -0.05, 1.150)), V3((-0.045, -0.05, 1.10)), V3((-0.035, -0.05, 0.99))], 24), 0.009, m["vr_frame"], s_)
        D.tube("vk_kets", D.bez([V3((-0.03, -0.05, 0.93)), V3((0.02, -0.05, 0.95)), V3((0.05, -0.05, 1.01)), V3((0.065, -0.05, 1.045))], 16), 0.013, m["vr_kett"], s_)
        # a shelf
        bx("vk_shelf", (-1.62, WY - 0.13, 1.72), (1.10, 0.22, 0.035), m["vr_frame"], r, 0.004)
        for k in range(4):
            o = lathe("vk_dish", [(0.0001, 0.0), (0.060, 0.0), (0.108, 0.014), (0.110, 0.018), (0.060, 0.008), (0.0001, 0.007)], m[("vr_plate", "vr_copp")[k % 2]], r, (0, 0, 0), 32, False)
            o.matrix_local = tr((-2.02 + 0.265 * k, WY - 0.085, 1.852)) @ rot(PI / 2 - 0.16, 4, "X")
        # the ceiling: clay on beams; the lamp hangs from it
        L_ = self.lid = H.empty("vk_lid", r)
        bx("vk_ceil", (0, -0.65, KD + 0.09), (4.70, 4.55, 0.16), m["vr_kwall"], L_, 0.0)
        bx("vk_ceil2", (0, -0.65, KD + 0.21), (4.85, 4.70, 0.10), m["vr_roof"], L_, 0.02)
        for k in range(8):
            y = -2.6 + 0.56 * k
            D.tube("vk_beam", [V3((-2.24, y, KD - 0.05)), V3((2.24, y, KD - 0.05))], 0.062, m["vr_beam"], L_)
        h = self.lamp = H.empty("vk_lamp", L_, (0.30, -0.25, KD))
        D.tube("vk_cord", [V3((0, 0, 0)), V3((0, 0, -0.34))], 0.005, m["vr_iron"], h)
        lathe("vk_shade", [(0.040, -0.33), (0.055, -0.36), (0.185, -0.50), (0.192, -0.515), (0.176, -0.500), (0.045, -0.365)], m["vr_shade"], h, (0, 0, 0), 48, False)
        lathe("vk_bulb", [(0.040 * S(a), -0.47 - 0.040 * C(a)) for a in np.linspace(0.01, PI - 0.01, 14)], m["vr_bulb"], h, (0, 0, 0), 20, False)
        self.pt = BZ.lamp("vk_pt", "POINT", (1.0, 0.74, 0.46), 0, 0.10)
        self.m, self.all = m, [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.trayo = [o for o in fam(self.cover) if o.type in ("MESH", "CURVE")]
        self.set(False)

    def set(self, on, t=0.0, lamp=1.0, lid=0.0, tray=True, tilt=0.0, swing=0.0, shake=0.0, side=0.0):
        show(self.all, on)
        if on and not tray:
            show(self.trayo, False)
        self.lid.location = (0.02 * shake + side, 0, lid)
        self.lid.rotation_euler = (0.6 * tilt, tilt, 0)
        self.lamp.rotation_euler = (swing, 0.6 * swing, 0)
        self.m["bulbK"].inputs["Emission Strength"].default_value = 6.0 * lamp
        self.pt.data.energy = 46.0 * lamp if on else 0.0
        self.pt.location = (IX + 0.30 + side, -0.25, KD + lid - 0.56)
        self.bal.location = (-1.06 + 0.02 * S(0.9 * t), 0.98 + 0.02 * S(1.3 * t), 1.76 + 0.012 * S(1.7 * t))
        self.bal.rotation_euler = (0.05 * S(1.1 * t), 0.06 * S(0.8 * t + 1), 0.3 * S(0.4 * t))


def cake(m, n=11):
    """A birthday cake on a copper tray: two layers, pomegranate seeds, eleven candles. Returns (root, set(on, t, cam))."""
    e = H.empty("vc_root")
    lathe("vc_tray", MI.round6([(0.0001, 0.0), (0.200, 0.0), (0.226, 0.016), (0.230, 0.018), (0.204, 0.006), (0.0001, 0.006)], 3), m["vr_copp"], e, (0, 0, 0), 64, False)
    for k, (q, z, h) in enumerate(((0.150, 0.008, 0.085), (0.104, 0.093, 0.070))):
        rows = []
        for r_, zz in MI.round6([(0.0001, 0.0), (q - 0.004, 0.0), (q, 0.008), (q, h - 0.012), (q - 0.010, h), (0.0001, h)], 5):
            rows.append([(C(a) * r_ * (1 + 0.006 * S(17 * a + 40 * zz)), S(a) * r_ * (1 + 0.006 * S(17 * a + 40 * zz)), z + zz + 0.0016 * S(11 * a + 90 * r_)) for a in [2 * PI * i / 96 for i in range(96)]])
        D.loft("vc_lay", rows, m["vr_icing"], e, cap=False)
    rng = random.Random(3)
    P = [((0.150 + 0.002) * C(a), 0.152 * S(a), 0.014 + 0.004 * (i % 2)) for i, a in enumerate(np.linspace(0, 2 * PI, 74)[:-1])] + [(0.106 * C(a), 0.106 * S(a), 0.099) for a in np.linspace(0, 2 * PI, 52)[:-1]] + [(0.127 * C(a), 0.127 * S(a), 0.097) for a in np.linspace(0, 2 * PI, 40)[:-1]]
    P += [(q * C(a), q * S(a), 0.166) for q, a in ((rng.uniform(0.0, 0.040), rng.uniform(0, 6.28)) for _ in range(26))]
    vs, fs = [], []
    for x, y, z in P:
        b, q = len(vs), 0.0062 * rng.uniform(0.85, 1.15)
        for i in range(5):
            for j in range(8):
                e_, a = PI * (i + 0.02) / 4.04, 2 * PI * j / 8
                vs.append((x + q * S(e_) * C(a), y + q * S(e_) * S(a), z + 1.1 * q * C(e_)))
        fs += [(b + i * 8 + j, b + i * 8 + (j + 1) % 8, b + (i + 1) * 8 + (j + 1) % 8, b + (i + 1) * 8 + j) for i in range(4) for j in range(8)]
    E.solid("vc_seeds", vs, fs, m["vr_seed"], e)
    top, fl = [], []
    for i in range(n):
        a = 2 * PI * i / n + 0.3
        x, y = 0.074 * C(a), 0.074 * S(a)
        lathe("vc_can", [(0.0044, 0.155), (0.0044, 0.222), (0.0030, 0.224), (0.0001, 0.224)], m[("vr_wax", "vr_wax2")[i % 2]], e, (x, y, 0), 14, False)
        D.tube("vc_wk", [V3((x, y, 0.223)), V3((x + 0.0005, y, 0.231))], 0.0007, m["vr_iron"], e)
        o = lathe("vc_fl", [(0.0004, -0.003), (0.0036, 0.003), (0.0052, 0.009), (0.0044, 0.018), (0.0024, 0.027), (0.0009, 0.035), (0.0001, 0.038)], m["vr_flame"], e, (0, 0, 0), 14, False)
        o.location = (x, y, 0.231)
        o.visible_shadow = o.visible_diffuse = False
        fl.append(o), top.append((x, y))
    li = BZ.lamp("vc_li", "POINT", (1.0, 0.58, 0.25), 0.0, 0.055)
    obs = [o for o in fam(e) if o.type in ("MESH", "CURVE")]

    def put(M=None, t=0.0, e_=7.0, blow=0.0, lit=1.0):
        show(obs, M is not None)
        e.matrix_world = M if M is not None else FAR
        li.data.energy = 0.0 if M is None else e_ * lit * (0.94 + 0.06 * S(11.0 * t) * S(7.3 * t))
        m["flameK"].inputs["Emission Strength"].default_value = 5.0
        if M is None:
            return
        li.location = M @ V3((0, 0, 0.275))
        for i, o in enumerate(fl):
            q = 1 + 0.16 * S(13 * t + 2.1 * i) * S(5.1 * t + i)
            o.scale = (lit * (1 - 0.3 * blow), lit * (1 - 0.3 * blow), lit * q)
            o.rotation_euler = (0.10 * S(4.3 * t + i) + 0.9 * blow, 0.10 * S(3.7 * t + 2 * i), 0)
    put()
    return e, put, obs


# ---------------------------------------------------------------- the edge
SEA = -30.0


def spike(name, R_, h, seed, m, par, at):
    """A sharp rock."""
    rg = random.Random(seed)
    n, k = 9, 9
    lx, ly = rg.uniform(-0.25, 0.25) * h, rg.uniform(-0.25, 0.25) * h
    rows = []
    for j in range(k):
        u = j / (k - 1)
        q = R_ * (1 - u) ** 0.85 + 0.02 * R_
        rows.append([(C(a) * q * rg.uniform(0.75, 1.2) + lx * u * u, S(a) * q * rg.uniform(0.75, 1.2) + ly * u * u, h * u) for a in [2 * PI * i / n + 0.35 * u for i in range(n)]])
    o = D.loft(name, rows, m, par)
    for f in o.data.polygons:
        f.use_smooth = False
    o.location = at
    return o


class Cliff:
    """Thirty metres up. The wall is behind (y > 7), under us sharp rocks on the left (-X) and a lake on the right."""

    def __init__(self, m):
        n, g = D.mat, Q.gloss
        r = self.root = H.empty("vf_root")
        r.location = (CX, 4.5, 0)
        rng = random.Random(9)
        for i, (x0, x1, k, y, zt) in enumerate(((-62, -27, "vr_san", 11.0, 1.0), (-32, -8, "vr_ros", 9.0, 2.5), (-13, 12, "vr_lil", 7.5, 1.2), (7, 30, "vr_ros", 9.5, 2.0), (25, 62, "vr_san", 11.5, 1.5))):
            rockwall(f"vf_wall{i}", (x0, x1), (SEA - 2, zt), 320 + i, m[k], r, 5.0, int(2.1 * (x1 - x0))).location = (0, y, 0)
        for i, x in enumerate((-44, -30, -19, -9.5, 8.5, 20, 34, 46)):    # the tops behind the edge
            o = rock(f"vf_top{i}", rng.uniform(7, 10), rng.uniform(7, 15), 330 + i, m[("vr_ros", "vr_lil", "vr_san", "vr_ros", "vr_san", "vr_lil", "vr_ros", "vr_sag")[i]], 34, 110, (0, 0), r)
            o.location = (x, 20 + rng.uniform(0, 5), -4.0)
            cypress(m, r, (x + 1.0, 17.5, topz(o, 1.0, -2.0) - 4.6), rng.uniform(4, 6), 90 + i)
        bx("vf_edge", (0, 45, -5.5), (140, 60, 4.0), m["vr_lil"] if False else m["vr_earth"], r, 0.0)
        for i, (x0, x1, k, y, zt) in enumerate(((-60, -20, "vr_ros", 17.0, 4.0), (-24, 6, "vr_san", 15.5, 4.5), (2, 26, "vr_lil", 16.0, 3.5), (22, 60, "vr_sag", 17.5, 4.0))):
            rockwall(f"vf_back{i}", (x0, x1), (-9.0, zt), 370 + i, m[k], r, 3.0, int(1.6 * (x1 - x0))).location = (0, y, 0)
        for i, (x, y, R_, h, k) in enumerate(((-90, 60, 40, 66, "vr_san"), (-40, 74, 34, 72, "vr_ros"), (6, 84, 38, 82, "vr_lil"), (52, 72, 36, 70, "vr_sag"), (98, 62, 40, 64, "vr_ros"))):
            rock(f"vf_far{i}", R_, h, 350 + i, m[k], 46, 110, (0, 0), r).location = (x, y, SEA - 2)
        m["vf_sharp"], m["vf_sharp2"] = n("vf_sharp", (0.330, 0.105, 0.110), 0.95, (0.200, 0.060, 0.075), 0.7, 0.5), n("vf_sharp2", (0.420, 0.200, 0.150), 0.95, (0.260, 0.110, 0.095), 0.7, 0.5)
        x, y = np.meshgrid(np.linspace(-80, 12, 150), np.linspace(-70, 20, 130))
        sh = 1.6 * V.nz(y.ravel(), 0 * y.ravel(), 0.12, 2.0).reshape(x.shape) + 0.5 * V.nz(y.ravel(), x.ravel(), 0.6, 4.0).reshape(x.shape)
        SA.gridfast("vf_shore", x, y, SEA - 2.2 + 2.9 * sm((-x + sh + 1.5) / 5) + 0.9 * V.nz(x.ravel(), y.ravel(), 0.25, 6.0).reshape(x.shape) * sm((-x) / 4), m["vf_sharp"]).parent = r
        self.sp = []
        for i in range(300):
            a, b = -abs(rng.gauss(0, 1)) * 17 - 1.8, rng.uniform(-42, 8) if i > 90 else rng.uniform(-9, 7)
            big_ = rng.random()
            self.sp.append(spike("vf_sp", rng.uniform(0.7, 1.5) * (1 + big_), rng.uniform(2.2, 4.0) * (1 + 1.1 * big_), i, m[("vf_sharp", "vf_sharp2")[i % 2]], r, (a, b, SEA - 0.6)))
        w, self.W, self.rip = KH.water("vf_waterm", 0.10)
        b = w.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.022, 0.012, 0.030, 1)
        self.water = Q.plane("vf_lake", -14, 160, -140, 60, SEA, w, 2, 2, r, 1)
        self.ring = [B.torus(f"vf_ring{i}", 1.0, 0.006, 0.0, m["vr_foam"], None) for i in range(4)]
        g = np.random.default_rng(12)                           # the moon on it, in splinters
        n = self.gn = 1500
        self.gp = np.stack([2.0 + np.abs(9 + 9 * g.normal(size=n)), g.normal(0, 1, n), 0 * g.random(n) + SEA + 0.03], 1)
        self.gp[:, 1] = -4.5 - 1.0 + self.gp[:, 1] * (3.4 + 0.12 * self.gp[:, 0])
        self.gs, self.gf = g.uniform(0.25, 1.05, n), g.random((n, 2))
        gm, _ = V.emit("vf_glitm", (0.86, 0.66, 0.78), 0.62)
        self.gl = E.solid("vf_glit", np.zeros((4 * n, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], gm, r, False)
        self.gl.visible_shadow = self.gl.visible_diffuse = self.gl.visible_glossy = False
        self.all = [o for o in fam(r) if o.type in ("MESH", "CURVE")]
        self.set(False)

    def set(self, on, t=0.0):
        show(self.all, on)
        self.W.default_value = 0.35 * t
        if on:
            k = np.clip(np.sin(t * (1.6 + 2.2 * self.gf[:, 0]) + 6.28 * self.gf[:, 1]) - 0.25, 0, 1)
            a, b = (self.gs * k)[:, None] * np.array((0.62, 0, 0)), (0.3 + self.gs * k)[:, None] * k[:, None] * np.array((0, 0.055, 0))
            P = self.gp + np.stack([0.06 * np.sin(1.3 * t + 6 * self.gf[:, 1]), 0 * k, 0 * k], 1)
            self.gl.data.vertices.foreach_set("co", np.stack([P - a - b, P + a - 0.6 * b, P + a + b, P - a + 0.6 * b], 1).astype(np.float32).ravel())
            self.gl.data.update()
        for o in self.ring:
            o.matrix_world = FAR

    def rings(self, x, y, s):
        """Circles on the water, s seconds after something went in."""
        for i, o in enumerate(self.ring):
            u = s - 0.28 * i
            o.hide_render = u <= 0.02
            if u > 0.02:
                q = 0.3 + 1.5 * u
                o.matrix_world = tr((CX + x, y, SEA + 0.01)) @ Matrix.Diagonal((q, q, max(0.05, 1.3 - 0.35 * u) * 2.0, 1))


def sheetwater():
    """A thin sheet of thrown water: you see through its middle, its edges and its points are white."""
    m = bpy.data.materials.new("vr_sheet")
    m.use_nodes = True
    nt = m.node_tree
    N, K = nt.nodes, nt.links
    N.clear()
    out, mix, tr_, pb = N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeBsdfPrincipled")
    pb.inputs["Base Color"].default_value = (0.80, 0.82, 0.90, 1)
    pb.inputs["Roughness"].default_value = 0.18
    lw = N.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    no = N.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 3.4
    no.inputs["Detail"].default_value = 3.0
    ge = N.new("ShaderNodeTexCoord")
    ad, mr = N.new("ShaderNodeMath"), N.new("ShaderNodeMapRange")
    ad.operation = "ADD"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.55, 1.25
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.16, 0.95
    K.new(ge.outputs["Object"], no.inputs["Vector"])
    K.new(lw.outputs["Facing"], ad.inputs[0])
    K.new(no.outputs[0], ad.inputs[1])
    K.new(ad.outputs[0], mr.inputs[0])
    K.new(mr.outputs[0], mix.inputs[0])
    K.new(tr_.outputs[0], mix.inputs[1])
    K.new(pb.outputs[0], mix.inputs[2])
    K.new(mix.outputs[0], out.inputs[0])
    return m


class Crown:
    """Water thrown up: a crown with drops at its points. set(at, s): s seconds after it was hit."""

    def __init__(self, m, name="vr_crown", n=1500, seed=4, k=1.0):
        g = np.random.default_rng(seed)
        self.k, self.N, self.H = k, 13, 14
        self.th, self.tw = g.uniform(0.45, 1.25, 13), g.uniform(-0.12, 0.12, 13)      # every point its own height and lean
        a, up = 2 * PI * (g.integers(0, self.N, n) + g.normal(0, 0.16, n)) / self.N, (2.6 + 5.6 * g.random(n) ** 1.7) * k
        out = g.uniform(0.7, 1.05, n) * (3.0 * k - up * 0.26)
        self.v, self.d = np.stack([out * np.cos(a), out * np.sin(a), up], 1), g.uniform(0, 0.16, n)
        self.p = np.stack([0.45 * k * np.cos(a), 0.45 * k * np.sin(a), 0 * a], 1)
        bm = [B.torus("vr_crt", 1.0, 0.1, 0.0, m["vr_drop"], None)]
        bpy.data.objects.remove(bm[0])
        # round drops: little eight-sided balls in one mesh
        u, w = np.meshgrid(np.linspace(0, 2 * PI, 7)[:-1], np.linspace(0.02, PI - 0.02, 5))
        self.ball = np.stack([np.sin(w) * np.cos(u), np.sin(w) * np.sin(u), np.cos(w)], -1).reshape(-1, 3) * 1.0
        f = [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j) for i in range(4) for j in range(6)]
        self.sz = g.uniform(0.018, 0.075, n) * k * (0.6 + 0.8 * g.random(n) ** 3)
        nb = len(self.ball)
        self.s = E.solid(name, np.zeros((n * nb, 3)), [tuple(q + nb * i for q in p) for i in range(n) for p in f], m["vr_drop"], None, True)
        self.nb = nb
        A_, U_ = np.meshgrid(np.linspace(0, 2 * PI, 181), np.linspace(0, 1, self.H))
        self.A_, self.U_ = A_, U_
        self.w = SA.gridfast(name + "_w", np.cos(A_), np.sin(A_), U_, m["vr_sheet"])
        self.w.modifiers.new("t", "SOLIDIFY").thickness = 0.03 * k
        self.set()

    def set(self, at=None, s=0.0):
        on = at is not None and 0 <= s <= 2.2
        show([self.s, self.w], on)
        if not on:
            return
        T = np.maximum(0, s - self.d)[:, None]
        P = np.array(at) + self.p + self.v * T + np.array((0, 0, -4.9)) * T * T
        P[(P[:, 2] < at[2] - 0.02) | (T[:, 0] <= 0), 2] = -400
        self.s.data.vertices.foreach_set("co", (P[:, None] + self.ball[None] * self.sz[:, None, None]).reshape(-1, 3).astype(np.float32).ravel())
        self.s.data.update()
        k = self.k
        h = max(0.0, 2.7 * k * math.sin(PI * min(1.0, (s + 0.03) / 0.95)) ** 0.8) if s < 0.92 else 0.0
        self.w.hide_render = self.w.hide_viewport = h <= 0.02
        if h > 0.02:
            j = self.N * self.A_ / (2 * PI)
            e_ = lambda c: np.interp(j, np.arange(self.N + 1), np.append(c, c[0]))    # noqa: E731
            sp = np.abs(np.cos(PI * (j + e_(self.tw))))                    # one point at every whole number
            top = 0.72 * h * (0.34 + 0.66 * sp ** 3.0 * e_(self.th)) * (1 + 0.05 * np.sin(23 * self.A_))
            r_ = (0.42 + 1.9 * s ** 0.7) * k * (1 + 0.55 * self.U_ ** 1.6) + 0.02 * np.sin(5 * self.A_ + 9 * self.U_)
            q = np.stack([at[0] + r_ * np.cos(self.A_), at[1] + r_ * np.sin(self.A_), at[2] - 0.03 + self.U_ * top], -1)
            self.w.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
            self.w.data.update()


class Drizzle:
    """Rain: streaks in a box in front of the eye. set(cam, t, k, box): k how much of it falls (0..1)."""

    def __init__(self, m, n=5200):
        self.n = n
        g = np.random.default_rng(8)
        self.p, self.v = g.random((n, 3)), g.uniform(0.85, 1.15, n)
        self.r = g.random(n)
        q, self.k = V.emit("vr_rainm", (0.90, 0.84, 0.76), 0.55)
        self.o = E.solid("vr_rain", np.zeros((4 * n, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], q, None, False)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.set()

    def set(self, cam=None, t=0.0, k=1.0, box=((-9, 9), (-2, 16), (-1, 11)), since=9.0):
        """since: seconds since the first drop, so that the front of the rain comes down from above."""
        self.o.hide_render = self.o.hide_viewport = cam is None
        if cam is None:
            return
        cam = np.array(cam)
        lo, hi = np.array([b[0] for b in box]), np.array([b[1] for b in box])
        P = self.p * (hi - lo)
        P[:, 2] = (P[:, 2] - 9.0 * self.v * t) % (hi - lo)[2]
        P = P + lo
        d = np.array((0.05, 0.0, -1.0))
        v = P - cam
        dist = np.linalg.norm(v, axis=1)
        sd = np.cross(np.tile(d, (self.n, 1)), v)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        w = np.maximum(0.0011, 0.00055 * dist)[:, None]
        L = 0.26 * self.v[:, None]
        off = (self.r > k) | (dist < 0.7) | (P[:, 2] < hi[2] - 9.0 * since)
        P[off, 2] = -500
        co = np.stack([P + sd * w, P - sd * w, P - sd * w + d * L, P + sd * w + d * L], 1).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.o.data.update()


class Fluff:
    """A dandelion clock. set(M, blow, back): M its stem's foot; blow: seconds since it was blown at (they fly off to `to` and then come all back to `home`)."""

    def __init__(self, m, n=260):
        self.n = n
        g = np.random.default_rng(2)
        d = g.normal(size=(n, 3))
        self.d = d / np.linalg.norm(d, axis=1)[:, None]
        self.r = g.random((n, 4))
        mt = D.mat("vr_fluff", (0.860, 0.830, 0.760), 0.9)
        self.s = [E.Specks("vr_fl", n, mt, 0.0048, 6, 0.75), E.Specks("vr_fl2", n, mt, 0.0048, 16, 0.75)]
        self.st = D.tube("vr_flst", D.bez([V3((0, 0, 0)), V3((0.004, 0.0, 0.05)), V3((0, 0.004, 0.10)), V3((0, 0, 0.145))], 14), 0.0022, m["vr_leaf"], None)
        self.core = lathe("vr_flc", [(0.0001, -0.005), (0.005, -0.003), (0.006, 0.002), (0.0001, 0.006)], m["vr_leaf"], None, (0, 0, 0), 12, False)
        self.set()

    def set(self, M=None, blow=None, to=(0, -1, 0.1), home=None, stay=0.0):
        """home: places on her face and hair (n, 3) where they end up."""
        if M is None:
            for q in self.s:
                q.set(None)
            self.st.matrix_world = self.core.matrix_world = FAR
            return
        self.st.matrix_world = M
        c = M @ V3((0, 0, 0.152))
        self.core.matrix_world = tr(c)
        P = np.array(c) + self.d * 0.030
        if blow is not None and blow > 0:
            u = np.clip(blow - 0.10 * self.r[:, 0], 0, None)
            q = np.array(to) + 0.34 * (self.r[:, 1:4] - 0.5)
            out = P + q * (0.62 * (1 - np.exp(-3.6 * u)))[:, None] + np.stack([0.02 * np.sin(5 * u + 6 * self.r[:, 1]), 0 * u, 0.02 * np.sin(4 * u + 6 * self.r[:, 2])], 1)
            if home is not None:
                b = np.clip((blow - 0.62 - 0.16 * self.r[:, 3]) / 0.34, 0, 1)
                b = b * b * (3 - 2 * b)
                out = out * (1 - b[:, None]) + home * b[:, None]
            P = out
        for q in self.s:
            q.set(P, 0.0)


class Brollies:
    """Umbrellas. set([(matrix of the grip, +Z up the stick, open 0..1)])."""

    def __init__(self, m, n=16):
        me = []
        for c in ("vr_must", "vr_rust", "vr_lin", "vr_rasp"):
            e = H.empty("vb_e")
            q, a = np.meshgrid(np.linspace(0.02, 1, 16), np.linspace(0, 2 * PI, 97))
            rib = 1 - 0.085 * np.abs(np.sin(4 * a)) * q ** 2
            x, y, z = 0.56 * q * rib * np.cos(a), 0.56 * q * rib * np.sin(a), 0.86 - 0.24 * q ** 2 - 0.03 * np.abs(np.sin(4 * a)) * q
            o = SA.gridfast("vb_top", x, y, z, m[c])
            me.append(o.data)
            bpy.data.objects.remove(o), bpy.data.objects.remove(e)
        st = D.tube("vb_st", [V3((0, 0, -0.06)), V3((0, 0, 0.90))], 0.009, m["vr_strap"], None)
        self.c, self.s = [], []
        for i in range(n):
            a, b = bpy.data.objects.new(f"vb_c{i}", me[i % 4]), bpy.data.objects.new(f"vb_s{i}", st.data)
            for o, l_ in ((a, self.c), (b, self.s)):
                bpy.context.scene.collection.objects.link(o), l_.append(o)
        bpy.data.objects.remove(st)
        self.set()

    def objs(self):
        return self.c + self.s

    def set(self, L=()):
        L = list(L)
        for i, (a, b) in enumerate(zip(self.c, self.s)):
            on = i < len(L)
            show([a, b], on)
            M, k = L[i] if on else (FAR, 1.0)
            b.matrix_world = M
            w = 0.10 + 0.90 * k
            a.matrix_world = M @ tr((0, 0, 0.86)) @ Matrix.Diagonal((w, w, 2.4 - 1.4 * k, 1)) @ tr((0, 0, -0.86))


def rail(m):
    """A wooden rail for the bicycle to lean on."""
    e = H.empty("vb_rail")
    BZ.boxes("vb_rl", [(tr((s * 0.95, 0, 0.36)), (0.075, 0.075, 0.76)) for s in (-1, 1)] + [(tr((0, 0, 0.70)), (2.1, 0.05, 0.07))], m["vr_beam"], e)
    return e


def bike(m):
    """The red bicycle I would like to have. Returns (bike, a bow for the handlebar)."""
    import heath as HE
    b = HE.Bike(dict(m, frame=m["vr_paint"]), bpy.context.scene, "vbk", "frame")
    return b


def myarm(m, name, s):
    """My own arm: the red jumper."""
    return WD.Sleeve(name, dict(m, boyskin=m["vr_me"], nnail=m["vr_men"], pyj=m["vr_jump"], pyja=m["vr_jump"], band_=m["vr_rust"]), s)

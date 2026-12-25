"""EP49, Madam Koi Koi: a girls' dormitory in a Nigerian boarding school, the dusty yard in front of it, and a pair of red shoes.
World: the dormitory lies along Y (aisle at x = 0, door at y = DL), bunks on both sides with their feet to the aisle; my bed is the upper one on the left at y = MY.
The yard stands at x = YX (the door of the dormitory at y = 0, the gate at y = GY), the inside of my blanket at x = BLX.
Every person here is a person: brown skin, nothing drawn larger than it is. Of the teacher you see shoes, hands and an outline, never a face."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import breizh as BZ
import detail as D
import eier as X
import eire as E
import hag as H
import hameln as HA
import ruban as RU
import timber as TI
import village as V
import wheat as W
from barbe import fam, show

PI, S, C, V3 = math.pi, math.sin, math.cos, Vector
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -90))
DL, HW, HC = 19.0, 3.05, 3.20                                   # the dormitory: length, half width, height
YK = [1.40 + 1.90 * k for k in range(9)]                        # where the bunks stand
MY, AX, B1, B2 = YK[4], 0.95, 0.52, 1.46                        # my bunk; half the aisle; the tops of the two mattresses
YX, GY, BLX = 60.0, -14.0, 120.0
MOUTH = -0.0470                                                 # height of the mouth on the sculpt
NT = 2.32                                                       # top of the nets


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def bx(name, c, s, m, par=None, bevel=0.004, r=(0, 0, 0)):
    o = V.box(name, c, s, m, bevel, r)
    o.parent = par
    return o


def lathe(name, prof, m, par=None, at=(0, 0, 0), n=40, cap=True):
    return D.loft(name, [[(at[0] + C(a) * q, at[1] + S(a) * q, at[2] + z) for a in [2 * PI * i / n for i in range(n)]] for q, z in prof], m, par, cap=cap)


def _net(name, k):
    """Mosquito net: mostly air."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    t, d, tl, a, mx, o = (nt.nodes.new("ShaderNode" + q) for q in ("BsdfTransparent", "BsdfDiffuse", "BsdfTranslucent", "MixShader", "MixShader", "OutputMaterial"))
    for q in (d, tl):
        q.inputs["Color"].default_value = (0.72, 0.72, 0.66, 1)
    a.inputs["Fac"].default_value, mx.inputs["Fac"].default_value = 0.55, k
    nt.links.new(d.outputs[0], a.inputs[1]), nt.links.new(tl.outputs[0], a.inputs[2]), nt.links.new(t.outputs[0], mx.inputs[1]), nt.links.new(a.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m


def _through(name, col, k=0.6):
    """Cloth with a light behind it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    d, tl, mx, o = (nt.nodes.new("ShaderNode" + q) for q in ("BsdfDiffuse", "BsdfTranslucent", "MixShader", "OutputMaterial"))
    d.inputs["Color"].default_value = tl.inputs["Color"].default_value = (*col, 1)
    mx.inputs["Fac"].default_value = k
    nt.links.new(d.outputs[0], mx.inputs[1]), nt.links.new(tl.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m


def _smear(name, col, a):
    """Dust that somebody has walked in: thin, and never quite even."""
    m = D.mat(name, col, 0.98, tuple(q * 0.8 for q in col), 90)
    nt = m.node_tree
    no, mr, tc = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeTexCoord")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 55, 4
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.35, 0.60, 0.25 * a, a
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    return m


def prints(name, items, m):
    """items: (kind "shoe" or "bare", x, y, turn, side -1/+1, scale). Flat marks a hair above the floor (z of the object)."""
    vs, fs = [], []

    def poly(ps, M):
        b = len(vs)
        vs.extend(tuple(M @ V3((x, y, 0))) for x, y in ps)
        fs.append(tuple(range(b, b + len(ps))))
    ell = lambda cx, cy, a, b, r=0.0, n=20: [(cx + C(q) * a * C(r) - S(q) * b * S(r), cy + C(q) * a * S(r) + S(q) * b * C(r)) for q in [2 * PI * i / n for i in range(n)]]    # noqa: E731
    for kind, x, y, tn, s, k in items:
        M = tr((x, y, 0)) @ rot(tn, 4, "Z") @ Matrix.Scale(k, 4)
        if kind == "shoe":                                      # a pointed sole and one small round dot
            up = [(-0.150, 0.010), (-0.125, 0.030), (-0.095, 0.038), (-0.065, 0.034), (-0.040, 0.022)]
            poly([(w + s * 0.003, y_) for y_, w in up] + [(-w + s * 0.003, y_) for y_, w in up[::-1]], M), poly(ell(0, 0.083, 0.0085, 0.0085), M)
        else:                                                   # heel, outer edge, ball, five toes
            poly(ell(0, 0.040, 0.026, 0.032), M), poly([(s * 0.026, 0.020), (s * 0.034, -0.030), (s * 0.040, -0.080), (s * 0.006, -0.055), (s * 0.004, -0.010), (-s * 0.004, 0.018)][::int(s)], M), poly(ell(s * 0.002, -0.092, 0.040, 0.024, s * 0.18), M)
            for i, (tx, ty, a) in enumerate(((-0.030, -0.140, 0.0125), (-0.009, -0.147, 0.0088), (0.009, -0.143, 0.0082), (0.025, -0.134, 0.0076), (0.038, -0.122, 0.0070))):
                poly(ell(s * tx, ty, a, a * 1.15), M)
    o = E.solid(name, vs, fs, m, None, False)
    o.visible_shadow = False
    return o


def mats():
    m = HA.mats()
    n, met = D.mat, BI._metal
    m.update(
        skin1=RU.skin("o_skin1", (0.200, 0.098, 0.056), (0.160, 0.074, 0.041), (0.250, 0.084, 0.066), (0.050, 0.020, 0.013), 0.05), skin2=n("o_skin2", (0.170, 0.083, 0.048), 0.46, (0.132, 0.062, 0.035), 26, 0.06), skin3=n("o_skin3", (0.120, 0.057, 0.034), 0.44, (0.088, 0.040, 0.024), 26, 0.06),
        nailp=n("o_nailp", (0.400, 0.235, 0.170), 0.30, (0.350, 0.200, 0.140), 40), rednail=n("o_rednail", (0.560, 0.010, 0.010), 0.10), red=n("o_red", (0.600, 0.009, 0.008), 0.08, (0.560, 0.008, 0.007), 6), redin=n("o_redin", (0.280, 0.170, 0.110), 0.7, (0.230, 0.135, 0.085), 40),
        blk=n("o_blk", (0.012, 0.011, 0.010), 0.5), irisb=n("o_iris", (0.040, 0.018, 0.009), 0.10, (0.020, 0.009, 0.005), 900), curl=n("o_curl", (0.014, 0.011, 0.010), 0.75, (0.026, 0.021, 0.018), 260, 0.9), braid=n("o_braid", (0.016, 0.012, 0.011), 0.55, (0.030, 0.024, 0.020), 300, 0.7),
        gown=n("o_gown", (0.560, 0.545, 0.490), 0.95, (0.500, 0.485, 0.430), 40, 0.25), gown2=n("o_gown2", (0.330, 0.390, 0.390), 0.95, (0.280, 0.335, 0.335), 40, 0.25), skirt=n("o_skirt", (0.030, 0.028, 0.032), 0.85, (0.020, 0.018, 0.022), 120, 0.2), blouse=n("o_blouse", (0.420, 0.405, 0.365), 0.9, (0.360, 0.345, 0.310), 60, 0.2),
        floor=n("o_floor", (0.120, 0.124, 0.112), 0.17, (0.082, 0.086, 0.078), 2.2, 0.06), wallu=n("o_wallu", (0.500, 0.470, 0.385), 0.85, (0.420, 0.390, 0.315), 1.4, 0.12), walll=n("o_walll", (0.180, 0.215, 0.195), 0.45, (0.140, 0.170, 0.155), 1.8, 0.12), ceil=n("o_ceil", (0.420, 0.405, 0.350), 0.95, (0.360, 0.345, 0.295), 2, 0.06),
        paint=n("o_paint", (0.300, 0.330, 0.330), 0.42, (0.210, 0.215, 0.205), 16, 0.25), tick=n("o_tick", (0.500, 0.475, 0.400), 0.95, (0.430, 0.405, 0.335), 26, 0.2), pillow=n("o_pillow", (0.560, 0.550, 0.500), 0.95, (0.500, 0.490, 0.440), 12, 0.1),
        bl0=n("o_bl0", (0.220, 0.205, 0.150), 0.98, (0.175, 0.160, 0.115), 60, 0.4), bl1=n("o_bl1", (0.150, 0.180, 0.195), 0.98, (0.115, 0.140, 0.155), 60, 0.4), bl2=n("o_bl2", (0.270, 0.235, 0.180), 0.98, (0.215, 0.185, 0.140), 60, 0.4), bl3=n("o_bl3", (0.130, 0.165, 0.145), 0.98, (0.100, 0.130, 0.112), 60, 0.4),
        frame=n("o_frame", (0.240, 0.200, 0.150), 0.6, (0.170, 0.138, 0.100), 10, 0.3), slat=n("o_slat", (0.300, 0.340, 0.330), 0.15, (0.240, 0.280, 0.270), 8), trunk0=met(n("o_trunk0", (0.150, 0.180, 0.190), 0.40, (0.100, 0.120, 0.130), 8, 0.2), 0.4), trunk1=met(n("o_trunk1", (0.220, 0.200, 0.140), 0.45, (0.150, 0.135, 0.095), 8, 0.2), 0.3),
        brass=met(n("o_brass", (0.480, 0.350, 0.140), 0.35, (0.360, 0.255, 0.100), 40), 0.9), sandal=n("o_sandal", (0.120, 0.070, 0.040), 0.6, (0.080, 0.046, 0.026), 30, 0.2), dial=n("o_dial", (0.620, 0.590, 0.500), 0.5, (0.560, 0.530, 0.440), 6),
        dust=n("o_dust", (0.360, 0.270, 0.180), 0.98, (0.270, 0.198, 0.128), 0.8, 0.35), bark=n("o_bark", (0.110, 0.085, 0.062), 0.95, (0.060, 0.045, 0.033), 9, 0.9), leaf=n("o_leaf", (0.055, 0.080, 0.045), 0.6, (0.030, 0.048, 0.027), 3, 0.2), rust=met(n("o_rust", (0.200, 0.105, 0.060), 0.65, (0.110, 0.060, 0.038), 14, 0.5), 0.4),
        gatem=n("o_gatem", (0.150, 0.170, 0.165), 0.5, (0.100, 0.090, 0.075), 14, 0.3), plaster=n("o_plaster", (0.440, 0.395, 0.300), 0.95, (0.350, 0.310, 0.230), 1.6, 0.3), roofm=n("o_roofm", (0.200, 0.160, 0.125), 0.7, (0.140, 0.105, 0.080), 5, 0.3), torchm=n("o_torch", (0.080, 0.085, 0.090), 0.35, (0.050, 0.054, 0.058), 20))
    m["print"], m["track"] = _smear("o_print", (0.400, 0.350, 0.270), 0.50), _smear("o_track", (0.150, 0.110, 0.072), 0.60)
    m["pencil"] = n("o_pencil", (0.060, 0.052, 0.045), 0.9)
    m["rut"], m["scrub"] = n("o_rut", (0.330, 0.245, 0.160), 0.98, (0.270, 0.198, 0.128), 3, 0.3), n("o_scrub", (0.135, 0.120, 0.066), 0.95, (0.085, 0.078, 0.045), 5)
    m["far0"], m["far1"] = n("o_far0", (0.026, 0.034, 0.034), 1.0, (0.018, 0.024, 0.026), 1), n("o_far1", (0.052, 0.064, 0.074), 1.0, (0.044, 0.055, 0.066), 1)
    m["starm"] = V.emit("o_star", (0.90, 0.94, 1.0), 1.6)[0]
    m["net"], m["netc"] = _net("o_net", 0.20), _net("o_netc", 0.26)
    m["mybl"] = TI.plaid("o_mybl", (0.330, 0.330, 0.300), (0.090, 0.125, 0.150), 0.070)
    for q in m["mybl"].node_tree.nodes:
        if q.type == "BUMP":
            q.inputs["Strength"].default_value = 0.14
    m["under"] = _through("o_under", (0.330, 0.250, 0.170), 0.70)
    m["bulb"], m["bulbh"] = V.emit("o_bulb", (1.0, 0.82, 0.55), 5.0)
    m["lens"], m["lensh"] = V.emit("o_lens", (1.0, 0.90, 0.70), 6.0)
    return m


# ---------------------------------------------------------------- shoes, feet, a walk
def _sweep(ps, rad, flat=1.0, n=22, k=30):
    ps = D.bez([V3(p) for p in ps], k)
    out = []
    for i, p in enumerate(ps):
        d = (ps[min(k, i + 1)] - ps[max(0, i - 1)]).normalized()
        x = V3((1, 0, 0)) - d * d.x
        x.normalize()
        y = x.cross(d)
        q = float(np.interp(i / k, np.linspace(0, 1, len(rad)), rad)) * (1 if 0 < i < k else 0.5)
        out.append([tuple(p + x * C(a) * q + y * S(a) * q * flat) for a in [2 * PI * j / n for j in range(n)]])
    return out


def _ball(c, q, n=26):
    return [[tuple(V3(c) + V3((q[0] * S(p) * C(a), q[1] * S(p) * S(a), q[2] * C(p)))) for a in [2 * PI * i / n for i in range(n)]] for p in [PI * (j + 0.02) / 18.04 for j in range(19)]]


def _flesh(nm, parts, m, par, vox=0.0055, it=6):
    bm = bmesh.new()
    for rows in parts:
        vs = [[bm.verts.new(p) for p in q] for q in rows]
        n = len(rows[0])
        fs = [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(vs, vs[1:]) for i in range(n)] + [bm.faces.new(vs[-1]), bm.faces.new(vs[0][::-1])]
        bmesh.ops.recalc_face_normals(bm, faces=fs)
    o = D.obj(nm, bm, m, par)
    q = o.modifiers.new("r", "REMESH")
    q.mode, q.voxel_size, q.use_smooth_shade = "VOXEL", vox, True
    q = o.modifiers.new("s", "SMOOTH")
    q.factor, q.iterations = 0.5, it
    return o


BED_ = [(-0.158, 0.020), (-0.140, 0.010), (-0.100, 0.008), (-0.072, 0.010), (-0.045, 0.020), (-0.010, 0.050), (0.030, 0.076), (0.062, 0.086), (0.092, 0.089)]      # the line of the sole: y, height


def pump(name, m, s, par=None):
    """A red court shoe with a high heel. It points to -Y; the ball of the foot is at y = -0.075, the tip of the heel at y = 0.080, floor z = 0."""
    e = H.empty(name, par)
    sole = lambda y: float(np.interp(y, [q[0] for q in BED_], [q[1] for q in BED_]))    # noqa: E731
    W_ = [(-0.160, 0.003), (-0.154, 0.013), (-0.140, 0.0235), (-0.115, 0.0350), (-0.085, 0.0405), (-0.060, 0.0400), (-0.020, 0.0315), (0.030, 0.0280), (0.060, 0.0275), (0.080, 0.0225), (0.090, 0.0140), (0.0940, 0.0060), (0.0955, 0.0)]
    H_ = [(-0.160, 0.0040), (-0.150, 0.0105), (-0.130, 0.0165), (-0.100, 0.0225), (-0.070, 0.0260), (-0.020, 0.0270), (0.040, 0.0290), (0.075, 0.0330), (0.0945, 0.0330)]
    F_ = [(-0.160, PI), (-0.088, PI), (-0.080, 2.55), (-0.070, 1.95), (-0.050, 1.62), (0.000, 1.50), (0.050, 1.62), (0.080, 1.95), (0.0945, 2.05)]
    f = lambda tab, y: float(np.interp(y, [q[0] for q in tab], [q[1] for q in tab]))    # noqa: E731
    ys = np.concatenate([np.linspace(-0.160, -0.140, 8), np.linspace(-0.135, -0.092, 12), np.linspace(-0.088, -0.068, 12), np.linspace(-0.062, 0.070, 22), np.linspace(0.075, 0.0955, 12)])
    n, V_, Q_ = 44, [], []
    for y in ys:
        w, h, a1, z0 = f(W_, y), f(H_, y), f(F_, y), sole(y)
        for i in range(n + 1):
            a = -a1 + 2 * a1 * i / n
            q = S(a)
            z = z0 + h - h * C(a)
            x = w * (abs(q) ** 0.80 if abs(a) < PI / 2 else abs(q) ** 0.95) * (1 if q > 0 else -1)
            x += s * 0.006 * ease(-y, 0.03, 0.12) - s * 0.004 * ease(-y, 0.12, 0.16)       # a little inward, as feet are
            V_.append((x, y, z))
    N = n + 1
    Q_ = [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(len(ys) - 1) for i in range(n)]
    V_ = [(x, y, z - 0.0066) for x, y, z in V_]                 # it stands on the floor, not over it
    o = E.solid(name + "_up", V_, Q_, m["red"], e, True)
    q = o.modifiers.new("t", "SOLIDIFY")
    q.thickness, q.offset = 0.0028, 0
    rows = []                                                   # the heel: curved in, and thin
    for u in np.linspace(0, 1, 16):
        z = 0.0885 * (1 - u) + 0.0060 * u
        y = 0.066 + 0.017 * S(PI * 0.5 * u) - 0.006 * S(PI * u)
        a_, b_ = 0.0235 * (1 - u) ** 1.7 + 0.0058, 0.0245 * (1 - u) ** 1.5 + 0.0062
        rows.append([(C(a) * a_, y + S(a) * b_, z + (0.006 * S(a) if u == 0 else 0)) for a in [2 * PI * i / 26 for i in range(26)]])
    D.loft(name + "_hl", rows, m["red"], e)
    y = 0.083
    D.loft(name + "_tip", [[(C(a) * r, y + S(a) * r, z) for a in [2 * PI * i / 20 for i in range(20)]] for z, r in ((0.0, 0.0064), (0.0062, 0.0066))], m["blk"], e)
    ins = [[(f(W_, y) * 0.90 * q + s * 0.006 * ease(-y, 0.03, 0.12), y, sole(y) - 0.0030 + 0.003 * q * q) for q in np.linspace(-1, 1, 9)] for y in np.linspace(-0.120, 0.086, 26)]      # the inner sole
    E.solid(name + "_in", [p for r in ins for p in r], [(j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i) for j in range(25) for i in range(8)], m["redin"], e, True)
    return e


def legin(name, skin, par, slim=1.0, top=0.56):
    """Foot, ankle and shin of somebody who stands in such a shoe."""
    k, h = slim, top / 0.56
    parts = [_sweep(((0, -0.128, 0.020), (0, -0.085, 0.030), (0, -0.030, 0.062), (0, 0.012, 0.104), (0, 0.042, 0.150)), (0.014 * k, 0.0245 * k, 0.0260 * k, 0.0270 * k, 0.0260 * k), 0.78),
             _sweep(((0, 0.066, 0.112), (0, 0.030, 0.092), (0, -0.030, 0.045)), (0.0215 * k, 0.0230 * k, 0.0230 * k), 1.0),
             _sweep(((0, 0.064, 0.108), (0, 0.056, 0.140), (0, 0.047, 0.190)), (0.0235 * k, 0.0200 * k, 0.0205 * k)),
             _sweep(((0, 0.044, 0.140), (0, 0.043, 0.200), (0, 0.050, 0.330 * h), (0, 0.044, 0.450 * h), (0, 0.036, 0.560 * h)), (0.0245 * k, 0.0245 * k, 0.0360 * k * h ** 0.3, 0.0440 * k * h ** 0.5, 0.0430 * k * h ** 0.5)),
             _ball((0.020 * k, 0.046, 0.142), (0.009, 0.011, 0.011), 14), _ball((-0.020 * k, 0.046, 0.146), (0.009, 0.011, 0.011), 14)]
    return _flesh(name, parts, skin, par)


def bareleg(name, s, m, skin, nail, par, top=0.54):
    e = H.empty(name, par)
    B.foot(e, s, skin, nail)
    _flesh(name + "_sh", [_sweep(((0, 0.032, 0.230), (0, 0.036, 0.300 if top > 0.45 else 0.270), (0, 0.040, 0.420 if top > 0.45 else 0.330), (0, 0.030, top)), (0.0262, 0.0310, 0.0420, 0.0420))], skin, e)
    return e


def gait(s, L, N, j):
    """s: steps taken (N in all, the feet are together before and after); foot j 0/1. Returns distance, lift and pitch (heel up is positive)."""
    s = min(max(s, 0.0), N + 1.0)
    n = min(int(s), N)
    q = s - n
    at = lambda i: min(max(i, 0), N) * L                        # noqa: E731
    if (n + 1) % 2 == j:
        a, b = at(n - 1), at(n + 1)
        k = min(1.0, abs(b - a) / L)
        e = ease(q, 0.0, 1.0)
        p = float(np.interp(q, (0, 0.30, 0.78, 1.0), (0.42, 0.34, -0.06, -0.15)))
        return a + (b - a) * e, 0.050 * S(PI * q) * k, p * k * (1 if n < N else 1 - q)
    k0, k1 = min(1.0, abs(at(n) - at(n - 2)) / L), min(1.0, abs(at(n + 2) - at(n)) / L)
    return at(n), 0.0, -0.15 * k0 * (1 - ease(q, 0.0, 0.16)) * (1 if 0 < n <= N else 0) + 0.42 * k1 * ease(q, 0.62, 1.0)


class Walker:
    """Somebody in a long nightgown (kind "girl") or a narrow skirt (kind "madam"), in red shoes or barefoot. Origin on the floor under the first position; walks to -Y."""

    def __init__(self, m, name, kind, gown="gown"):
        m = dict(m, gown=m[gown])
        r = self.root = H.empty(name + "_root")
        self.kind, self.name = kind, name
        g = kind == "girl"
        sk, nl = (m["skin2"], m["nailp"]) if g else (m["skin3"], m["rednail"])
        self.k, self.mid = 0.86 if g else 1.10, V3((0, 0, 0))
        self.shod, self.bare, self.lg = [], [], []
        for j, s in enumerate((-1, 1)):
            e = H.empty(f"{name}_shod{j}")
            lg = legin(f"{name}_leg{j}", sk, e, 0.92 if g else 1.0, 0.40 if g else 0.56)
            if g:                                               # the shoes are a grown woman's: her heels do not fill them
                lg.matrix_local = tr((0, -0.085, 0.020)) @ Matrix.Diagonal((0.86, 0.86, 0.96, 1)) @ tr((0, 0.085, -0.020))
            lg.matrix_local = tr((0, 0, -0.0060)) @ lg.matrix_local
            self.lg.append((lg, lg.matrix_local.copy()))
            pump(f"{name}_pump{j}", m, s, e)
            self.shod.append(e), self.bare.append(bareleg(f"{name}_bare{j}", s, m, sk, nl, None, 0.40 if g else 0.54))
        self.n, self.rz = 52, 34
        self.cl = D.loft(name + "_cloth", [[(0, 0, 0.001 * i + 0.01 * j) for i in range(self.n)] for j in range(self.rz)], m["gown"] if g else m["skirt"], None, cap=False)
        self.cl.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.prof = [(0.235, 0.225, 0.170), (0.42, 0.210, 0.155), (0.60, 0.185, 0.135), (0.90, 0.150, 0.108), (1.02, 0.146, 0.102), (1.16, 0.156, 0.102), (1.26, 0.150, 0.092), (1.31, 0.092, 0.070), (1.335, 0.064, 0.060), (1.348, 0.050, 0.051)] if g else [(0.520, 0.135, 0.105), (0.70, 0.150, 0.112), (0.92, 0.172, 0.128), (1.04, 0.150, 0.108), (1.09, 0.122, 0.092)]
        mm = dict(m, kid=m["gown"] if g else m["blouse"], sky=sk, nail=nl)
        self.arm = [bpy.data.objects.new(f"{name}_a{s}", HA.arm(mm, s, 0.30, f"{name}_a{s}")) for s in (-1, 1)]
        for o in self.arm:
            bpy.context.scene.collection.objects.link(o)
        self.top = []
        self.sh = 1.215 if g else 1.300                         # height of the shoulders
        if g:
            self.neck = H.empty(name + "_n", None)
            self.h = Rows(name + "f", m, self.neck)
            HA.cloth(name + "_col", [(-0.108, 0.082, 0.074, 0, 0), (-0.096, 0.080, 0.072, 0, 0), (-0.078, 0.060, 0.060, 0, 0), (-0.072, 0.050, 0.052, 0, 0)], m["gown"], self.neck, 0.0015, 44, 14)
            for k in range(3):                                  # three small buttons
                lathe(name + "_btn", [(0.0005, -0.002), (0.0070, -0.002), (0.0070, 0.002), (0.0005, 0.003)], m["pillow"], self.neck, (0, 0, 0), 16).matrix_local = tr((0, -0.080 - 0.0105 * k, -0.125 - 0.050 * k)) @ rot(PI / 2 - 0.12, 4, "X")
            self.top = [o for o in fam(self.neck) if o.type != "EMPTY"]
        else:
            u = self.up = H.empty(name + "_up")
            HA.cloth(name + "_bl", [(1.040, 0.140, 0.100, 0, 0), (1.060, 0.128, 0.096, 0, 0), (1.16, 0.142, 0.100, 0, -0.004), (1.26, 0.160, 0.104, 0, -0.006), (1.34, 0.165, 0.092, 0, 0), (1.385, 0.110, 0.074, 0, 0.004), (1.415, 0.058, 0.056, 0, 0.006)], m["blouse"], u)
            D.tube(name + "_nk", [V3((0, 0.010, 1.38)), V3((0, 0.006, 1.43)), V3((0, 0.000, 1.49))], 0.041, sk, u)
            hd = np.array(_ball((0, -0.006, 1.560), (0.074, 0.092, 0.118), 40))
            dn = np.clip((1.560 - hd[..., 2]) / 0.118, 0, 1)    # narrower to the chin
            hd[..., 0] *= 1 - 0.36 * dn ** 1.8
            hd[..., 1] = -0.006 + (hd[..., 1] + 0.006) * (1 - 0.22 * dn ** 1.6) - 0.012 * dn ** 2
            hr = np.array(_ball((0, 0.014, 1.590), (0.081, 0.093, 0.096), 40))
            dn = np.clip((1.590 - hr[..., 2]) / 0.096, 0, 1)
            hr[..., 0] *= 1 - 0.30 * dn ** 2
            D.loft(name + "_hd", [[tuple(p) for p in r_] for r_ in hd], sk, u), D.loft(name + "_hr", [[tuple(p) for p in r_] for r_ in hr], m["curl"], u), D.loft(name + "_bun", _ball((0, 0.040, 1.704), (0.045, 0.045, 0.038), 30), m["curl"], u)
            for s in (-1, 1):
                D.loft(name + "_earl", _ball((s * 0.0745, 0.006, 1.553), (0.007, 0.016, 0.026), 16), sk, u)
            for s in (-1, 1):
                D.loft(name + "_ear", [[(s * 0.081, -0.008 + C(b) * (0.014 + 0.0012 * C(a)), 1.515 + S(b) * (0.014 + 0.0012 * C(a)) + 0.0012 * S(a) * 0) for a in [2 * PI * i / 8 for i in range(8)]] for b in [2 * PI * j / 24 for j in range(25)]], m["brass"], u, cap=False)
            self.top = [o for o in fam(u) if o.type != "EMPTY"]
        self.obs = [[o for o in fam(e) if o.type != "EMPTY"] for e in (*self.shod, *self.bare)]
        self.hide()

    def hide(self):
        for q in self.obs:
            show(q, False)
        show([self.cl, *self.arm, *self.top], False)

    def parts(self):
        return [o for q in self.obs for o in q] + [self.cl, *self.arm, *self.top]

    def pose(self, x, y, turn=0.0, z=0.0, s=0.0, N=0, L=0.42, shoes=True, upper=True, arms=((0.0, 0.0), (0.0, 0.0)), sway=1.0, feet=None, t=0.0, wide=1.0, head=None, legs=True, slip=(0.0, 0.0)):
        """s, N, L: see gait. arms: (forward swing, outward) of the left and right arm. feet: two matrices in place of the walk."""
        k = self.k
        A = tr((x, y, z)) @ rot(turn, 4, "Z")
        Ls = L / k
        F_, G_ = [], []
        for j, sd in enumerate((-1, 1)):
            d, up, p = gait(s, Ls, N, j)
            piv = V3((0, -0.075, 0.008)) if p > 0 else V3((0, 0.080, 0.0))
            M = tr((sd * 0.058 * wide, -d, up)) @ tr(piv) @ rot(p * (1 if shoes else 0.9), 4, "X") @ tr(-piv)
            if feet:
                M = Matrix.Scale(1 / k, 4) @ A.inverted() @ feet[j]
            F_.append(M), G_.append(d)
        yb = -(G_[0] + G_[1]) / 2 if not feet else (F_[0].translation.y + F_[1].translation.y) / 2
        xb = 0.0 if not feet else (F_[0].translation.x + F_[1].translation.x) / 2
        self.mid = A @ V3((xb * k, yb * k, 0))
        K = A @ Matrix.Scale(k, 4)
        for q, on in zip(self.obs, (shoes and legs, shoes and legs, not shoes and legs, not shoes and legs)):
            show(q, on)
        for j, e in enumerate(self.shod if shoes else self.bare):
            e.matrix_world = K @ F_[j]
        for (o, M0), a in zip(self.lg, slip):                    # her heel comes out of the shoe
            o.matrix_local = tr((0, -0.105, 0.012)) @ rot(a, 4, "X") @ tr((0, 0.105, -0.012)) @ M0
        dz = 0.0 if shoes else -0.075
        show([self.cl], True), show([*self.arm, *self.top], upper)
        q_ = [(F @ V3((0, 0.045, 0.20)), F @ V3((0, 0.036, 0.56 if shoes else 0.50))) for F in F_]       # ankle and knee
        zz = np.linspace(self.prof[0][0], self.prof[-1][0], self.rz)
        T_ = np.array(self.prof)
        rows = []
        run = (F_[0].translation.y - F_[1].translation.y)
        for zi in zz:
            w, d_ = (float(np.interp(zi, T_[:, 0], T_[:, c])) for c in (1, 2))
            z_ = zi + dz * min(1, max(0, (zi - 0.45) / 0.5)) + dz * 0.6 * (1 - min(1, max(0, (zi - 0.45) / 0.5)))
            u = min(1.0, max(0.0, (0.98 - zi) / 0.5))           # 1 at the hem, 0 at the waist
            ys = []
            for a, b in q_:
                hp = V3((b.x, yb, 0.94 + dz))
                p = a.lerp(b, min(1, max(0, (z_ - a.z) / max(0.05, b.z - a.z)))) if z_ < b.z else b.lerp(hp, min(1, (z_ - b.z) / max(0.05, hp.z - b.z)))
                ys.append(p.y)
            lo, hi = min(ys) - (0.066 if shoes or self.kind != "girl" else 0.084), max(ys) + 0.074
            c = yb + ((lo + hi) / 2 + 0.004 - yb) * min(1.0, u * 2.5)
            hd = max(d_, (hi - lo) / 2 * min(1.0, u * 2.5))
            for i in range(self.n):
                a = 2 * PI * i / self.n
                fo = (0.013 if self.kind == "girl" else 0.003) * u * S(7 * a + 1.3 * S(2 * a) + 0.8 * run * 6 + 0.6 * S(1.3 * t))
                sq = 1 - 0.22 * u                               # squarer towards the hem: the legs are side by side
                ca, sa = math.copysign(abs(C(a)) ** sq, C(a)), math.copysign(abs(S(a)) ** sq, S(a))
                rows.append((xb + ca * (w + fo) + 0.010 * sway * u * S(1.1 * t), c + sa * (hd + fo), z_ + 0.006 * u * S(3 * a + 1)))
        self.cl.data.vertices.foreach_set("co", np.array(rows, np.float32).ravel())
        self.cl.data.update()
        self.cl.matrix_world = K
        bob = 0.010 * abs(S(PI * s)) if N else 0.0
        sw = S(PI * s) * min(1.0, N) * 0.22 if 0 < s < N + 1 else 0.0
        U = K @ tr((xb, yb, dz - bob))
        for o, sd, (a, b), q in zip(self.arm, (-1, 1), arms, (1, -1)):
            o.matrix_world = U @ tr((sd * (0.150 if self.kind == "girl" else 0.166), 0.0, self.sh)) @ rot(-a + q * sw, 4, "X") @ rot(-sd * (0.02 + b), 4, "Y") @ Matrix.Scale(1.0 if self.kind == "girl" else 1.16, 4)
        if self.kind == "girl":
            self.neck.matrix_world = U @ tr((0, -0.004, 1.420))
            if upper:
                self.h.set(**(head or dict(lids=0.9, smile=0.0)))
        else:
            self.up.matrix_world = U


# ---------------------------------------------------------------- faces
class Rows(X.Kid):
    """A schoolgirl, her hair in neat rows from the forehead to the neck."""
    ART = "baby"

    def _brows(self, r, m, grey):
        RU.Head._brows(self, r, m, grey)
        for e in self.eyes:
            e.scale = (self.big, 1.0, self.big)

    def __init__(self, name, m, par):
        self.aged, self.big, self.m_ = False, 1.10, m
        RU.Head.__init__(self, name, self.ART, m, m["skin1"], par, m["irisb"], m["braid"], 11)
        v = self.v0.copy()
        x, y, z = v.T
        sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))    # noqa: E731
        front = sm((-y - 0.035) / 0.03)
        g = np.exp(-((z + 0.036) / 0.030) ** 2) * sm((np.abs(x) - 0.030) / 0.035)       # less of the baby's cheeks
        nk = sm((-0.085 - z) / 0.05)                            # a longer, thinner neck
        mo = np.exp(-((z - MOUTH) / 0.016) ** 2) * np.exp(-(x / 0.036) ** 4) * front
        v[:, 0] = x * (1 - 0.115 * g) * (1 - 0.20 * nk) * (1 - 0.17 * mo)
        v[:, 1] = y - 0.0035 * mo * np.exp(-(x / 0.020) ** 2) + 0.004 * g * front
        v[:, 2] = z + (z - MOUTH) * 0.42 * np.exp(-((z - MOUTH) / 0.011) ** 2) * np.exp(-(x / 0.030) ** 4) * front
        self.v0 = v
        self.set()

    def _hair(self, r, m, grey):
        self.hair = []
        rows = []
        line = lambda a: float(np.interp(abs(a), (0, 0.7, 0.95, 1.18, 1.42, 1.8, 2.4, 3.15), (0.45, 0.36, 0.17, -0.10, 0.02, -0.14, -0.38, -0.44)))    # noqa: E731
        for i in range(97):
            a = -PI + 2 * PI * i / 96
            rows.append([tuple(self.on((S(a) * C(b), -C(a) * C(b), S(b)), 0.0012 if j else 0.0)) for j, b in enumerate(np.linspace(line(a), PI / 2, 22))])
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))
        for i in range(-5, 6):
            x = 0.175 * i
            P = []
            for f in np.linspace(0.30, PI + 0.62, 70):
                w = math.sqrt(max(0.0, 1 - x * x))
                d = np.array((x, -C(f) * w, S(f) * w))
                a, el = math.atan2(d[0], -d[1]), math.asin(max(-1, min(1, d[2])))
                if el > line(a) + 0.015:
                    P.append(V3(self.on(d, 0.0034)))
            if len(P) < 12:
                continue
            q0 = P[-1]
            tail = [q0 + V3((0.05 * x * u, 0.006 * S(PI * u), -0.050 * u)) for u in np.linspace(0.1, 1, 10)]
            P = P + tail if abs(i) < 5 else P
            n = len(P)
            for s in (0, 1):                                    # two strands, twisted
                Q = []
                for j, p in enumerate(P):
                    t_ = (P[min(n - 1, j + 1)] - P[max(0, j - 1)]).normalized()
                    o = (p - V3(RU.SKULL)).normalized()
                    b = t_.cross(o)
                    g = 2 * PI * (j / 4.6 + s / 2)
                    Q.append(p + (b * C(g) + o * 0.6 * S(g)) * 0.0032)
                self.hair.append(D.tube(self.name + "_row", Q, 0.0036, m, self.head))


class Ify:
    """The girl in the lower bunk: head, shoulders in a blue-grey nightgown, a torch. Origin at the middle of the neck's foot; she looks to -Y."""

    def __init__(self, m):
        r = self.root = H.empty("if_root")
        self.neck = H.empty("if_n", r, (0, 0, 0.150))
        self.h = Rows("iff", m, self.neck)
        HA.cloth("if_b", [(-0.50, 0.165, 0.120, 0, 0.01), (-0.30, 0.158, 0.110, 0, 0.01), (-0.12, 0.165, 0.104, 0, 0.008), (-0.030, 0.158, 0.092, 0, 0.006), (0.020, 0.100, 0.076, 0, 0.006), (0.052, 0.062, 0.062, 0, 0.004), (0.060, 0.056, 0.056, 0, 0.004)], m["gown2"], r)
        self.hand = [B.Hand(f"if_h{s}", m["skin2"], m["nailp"], s=s, size=0.80, thin=1.0, knob=0.03, arm=0.14) for s in (-1, 1)]
        self.sl = [D.loft(f"if_sl{s}", [[(0, 0, 0.001 * i + 0.01 * j) for i in range(24)] for j in range(22)], m["gown2"], None) for s in (-1, 1)]
        t = self.torch = H.empty("if_torch")
        lathe("if_tb", [(0.0005, -0.150), (0.0150, -0.150), (0.0165, -0.148), (0.0165, -0.020), (0.0240, 0.010), (0.0255, 0.040), (0.0235, 0.042), (0.0228, 0.034)], m["torchm"], t, cap=False), lathe("if_tl", [(0.0230, 0.0365), (0.0010, 0.0375)], m["lens"], t)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.tobs = [o for o in fam(t) if o.type != "EMPTY"]
        self.hide()

    def hide(self):
        show(self.obs + self.sl + self.tobs, False)
        for h in self.hand:
            h.place()

    def pose(self, M, hands=(None, None), torch=None, **face):
        """hands: (left in the picture when she faces us, right) matrices or None. torch: matrix, its light goes along +Z."""
        self.hide()
        show(self.obs, True)
        self.root.matrix_world = M
        self.h.set(**face)
        for h, s, o, G in zip(self.hand, (-1, 1), self.sl, hands):
            if G is None:
                continue
            h.place(G)
            show([o], True)
            a, w = M @ V3((s * 0.112, 0.008, -0.052)), G @ V3((0, 0, -0.050))
            b = G @ V3((0, 0, -0.170))
            el = (a + b) / 2 + (M.to_3x3() @ V3((s * 0.050, 0.02, -0.120)))
            P = D.bez([a, a.lerp(el, 0.6), el, el.lerp(b, 0.5), b, w], 21)
            R_ = []
            for i, p in enumerate(P):
                d = (P[min(21, i + 1)] - P[max(0, i - 1)]).normalized()
                x = d.orthogonal().normalized()
                y = d.cross(x)
                q = (0.056 - 0.024 * i / 21) + 0.002 * S(i * 1.7)
                R_ += [tuple(p + x * C(c) * q + y * S(c) * q) for c in [2 * PI * j / 24 for j in range(24)]]
            o.data.vertices.foreach_set("co", np.array(R_, np.float32).ravel())
            o.data.update()
        if torch is not None:
            show(self.tobs, True)
            self.torch.matrix_world = torch


def sleeve(name, m, s, cloth="gown", skin="skin2", nail="nailp"):
    """A hand with the sleeve of a nightgown."""
    return X.myhand(name, dict(m, sky=m[skin], nail=m[nail], linen=m[cloth]), s)


# ---------------------------------------------------------------- the dormitory
def _sleeper(m, seed, who=True):
    """Pillow, blanket and somebody under it. The feet are at x = 0.10, the head at x = 1.75; top of the mattress z = 0."""
    r, e = random.Random(seed), H.empty("d_slp")
    side = r.choice((-1, 1))

    def pil(u, v):
        x, y = (u - 0.5) * 2, (v - 0.5) * 2
        h = np.clip(1 - np.abs(x) ** 4, 0, 1) ** 0.5 * np.clip(1 - np.abs(y) ** 4, 0, 1) ** 0.5
        return 1.72 + 0.155 * x, 0.27 * y, 0.004 + 0.085 * h * (1 - 0.35 * np.exp(-(x ** 2 + (y - 0.1 * side) ** 2) * 5))
    V.grid("d_pil", 20, 28, pil, m["pillow"]).parent = e
    kn, sh = r.uniform(0.9, 1.05), 1.48

    def blk(u, v):
        x, y = 0.02 + 1.44 * u, (v - 0.5) * 2
        if who:                                                 # on her side, knees drawn up a little
            c = side * 0.10 * np.sin(PI * np.clip((x - 0.3) / 1.0, 0, 1))
            h = np.interp(x, (0.0, 0.15, 0.45, 0.80, kn, 1.20, sh), (0.05, 0.12, 0.13, 0.165, 0.215, 0.175, 0.205))
            w = np.interp(x, (0.0, 0.15, 0.80, kn, 1.20, sh), (0.10, 0.13, 0.17, 0.21, 0.17, 0.20))
            z = h * np.exp(-np.abs((y * 0.43 - c) / w) ** 2.6)
        else:
            z = 0 * x + 0.02
        z = z + 0.010 + 0.010 * V.nz(x * 7, y * 4 + seed, 1.0)
        dn = np.clip((np.abs(y) - 0.93) / 0.07, 0, 1)
        return x, y * 0.43, z - 0.12 * dn
    V.grid("d_bl", 60, 44, blk, m[f"bl{seed % 4}"]).parent = e
    if who:
        D.loft("d_shd", _ball((1.44, side * 0.02, 0.095), (0.10, 0.165, 0.085), 26), m["gown2" if seed % 2 else "gown"], e)
        M = tr((1.69, 0.02 * side, 0.155)) @ rot(-PI / 2, 4, "Z") @ rot(side * 1.25, 4, "Y") @ rot(0.15, 4, "X")
        for nm, q, off, mt in (("d_hd", (0.074, 0.092, 0.108), (0, 0, 0), "skin2"), ("d_hr", (0.080, 0.094, 0.104), (0, 0.014, 0.014), "curl")):
            D.loft(nm, [[tuple(M @ (V3(p) + V3(off))) for p in rw] for rw in _ball((0, 0, 0), q, 30)], m[mt], e)
        D.tube("d_nk", [M @ V3((0, 0.01, -0.07)), V3((1.53, 0.01 * side, 0.115))], 0.042, m["skin2"], e)
    return HA.fuse(e, "d_sleeper")


def _bunk(m):
    e, p = H.empty("d_bk"), m["paint"]
    for y in (-0.44, 0.44):
        for x in (0.0, 1.98):
            D.tube("d_po", [V3((x, y, 0.0)), V3((x, y, 1.90))], 0.0190, p, e), D.tube("d_pn", [V3((x, y, 1.88)), V3((x, y, NT + 0.01))], 0.0070, p, e)
        for z in (0.40, 1.34):
            D.tube("d_ra", [V3((0, y, z)), V3((1.98, y, z))], 0.0170, p, e)
        D.tube("d_nr", [V3((0, y, NT)), V3((1.98, y, NT))], 0.0050, p, e)
    for x in (0.0, 1.98):
        for z in (0.40, 0.74, 1.34, 1.68):
            D.tube("d_ra", [V3((x, -0.44, z)), V3((x, 0.44, z))], 0.0150, p, e)
        for y in (-0.22, 0.0, 0.22):
            for z in (0.40, 1.34):
                D.tube("d_ba", [V3((x, y, z)), V3((x, y, z + 0.34))], 0.0075, p, e)
    for z in (0.40, 1.34):
        for k in range(9):
            bx("d_sp", (0.15 + 0.21 * k, 0, z), (0.035, 0.86, 0.006), p, e, 0.0)
        bx("d_mt", (0.99, 0, z + 0.065), (1.92, 0.84, 0.100), m["tick"], e, 0.022)
    for y in (-0.44, -0.10):                                    # the ladder, at the foot, a hand's breadth into the aisle
        D.tube("d_la", [V3((-0.050, y, 0.02)), V3((-0.050, y, 1.56)), V3((0.0, y, 1.62))], 0.0120, p, e)
    for z in (0.30, 0.62, 0.94, 1.26):
        D.tube("d_lr", [V3((-0.050, -0.44, z)), V3((-0.050, -0.10, z))], 0.0110, p, e)
    return HA.fuse(e, "d_bunk")


def _drape(seed):
    r = random.Random(seed)
    a, b, c = r.uniform(0, 6), r.uniform(0, 6), r.uniform(0.8, 1.2)

    def f(u, v):                                                # round the bunk once; v: 0 top .. 1 hem
        per = 2 * (2.02 + 0.92)
        s = u * per
        x = np.where(s < 2.02, s, np.where(s < 2.94, 2.02, np.where(s < 4.96, 2.02 - (s - 2.94), 0.0))) - 0.02
        y = np.where(s < 2.02, -0.46, np.where(s < 2.94, -0.46 + (s - 2.02), np.where(s < 4.96, 0.46, 0.46 - (s - 4.96))))
        nx = np.where((s >= 2.02) & (s < 2.94), 1.0, np.where(s >= 4.96, -1.0, 0.0))
        ny = np.where(s < 2.02, -1.0, np.where((s >= 2.94) & (s < 4.96), 1.0, 0.0))
        w = 0.022 * v ** 0.6 * np.sin(s * 19 * c + a + 1.6 * np.sin(s * 5 + b)) + 0.020 * v * np.sin(s * 6 + b)
        return x + nx * w, y + ny * w, NT - (NT - 0.34 - 0.03 * np.sin(s * 9 + a)) * v
    return f


def _tied(seed):
    r = random.Random(seed)
    a = r.uniform(0, 6)

    def f(u, v):                                                # rolled up and knotted over the bed
        s, q = 2 * PI * u, v
        rad = 0.052 + 0.035 * np.sin(PI * q) ** 0.7 + 0.010 * np.sin(5 * s + 6 * q + a)
        return 0.10 + 1.78 * q, rad * np.cos(s) * 1.1, NT - 0.045 - 0.10 * np.sin(PI * q) + rad * np.sin(s) * 0.8
    return f


class Dorm:
    def __init__(self, m, rng, sc):
        e = self.root = H.empty("d_root")
        self.m = m
        bx("d_floor", (0, DL / 2, -0.05), (2 * HW + 0.4, DL + 0.4, 0.10), m["floor"], e, 0.0)
        for k in range(1, 10):                                  # joints in the cement
            bx("d_jt", (0, k * 1.9 + 0.45, 0.0002), (2 * HW, 0.006, 0.0008), m["blk"], e, 0.0)
        bx("d_ceil", (0, DL / 2, HC + 0.05), (2 * HW + 0.4, DL + 0.4, 0.10), m["ceil"], e, 0.0)
        for k in range(5):
            bx("d_beam", (0, 1.9 + 3.8 * k, HC - 0.11), (2 * HW, 0.22, 0.22), m["ceil"], e, 0.006)
        W0, W1, WH_ = 1.52, 2.62, 0.52
        YW = [YK[0] - 0.95] + [y + 0.95 for y in YK]            # the windows are between the bunks: the moon reaches the aisle
        for s in (-1, 1):
            x = s * (HW + 0.10)
            bx("d_wl", (x, DL / 2, 0.55), (0.20, DL + 0.4, 1.10), m["walll"], e, 0.0), bx("d_wm", (x, DL / 2, 1.31), (0.20, DL + 0.4, 0.42), m["wallu"], e, 0.0), bx("d_wt", (x, DL / 2, (W1 + HC) / 2), (0.20, DL + 0.4, HC - W1), m["wallu"], e, 0.0)
            ed = [-0.2] + [q for y in YW for q in (y - WH_, y + WH_)] + [DL + 0.2]
            for a, b in zip(ed[::2], ed[1::2]):
                bx("d_wp", (x, (a + b) / 2, (W0 + W1) / 2), (0.20, b - a, W1 - W0), m["wallu"], e, 0.0)
            it, fr = [], []
            for y in YW:                                        # louvre windows
                for q in range(9):
                    it.append((tr((x, y, W0 + 0.075 + 0.118 * q)) @ rot(s * 0.18, 4, "Y"), (0.075, 2 * WH_ - 0.09, 0.005)))
                for z in (W0 + 0.02, W1 - 0.02):
                    fr.append((tr((x, y, z)), (0.13, 2 * WH_, 0.04)))
                for y_ in (y - WH_ + 0.022, y, y + WH_ - 0.022):
                    fr.append((tr((x, y_, (W0 + W1) / 2)), (0.13 if y_ != y else 0.05, 0.044 if y_ != y else 0.030, W1 - W0)))
            BI.slabs("d_louv", it, m["slat"], e, 0.0, 1), BI.slabs("d_wfr", fr, m["frame"], e, 0.0, 1)
        # the end with the door
        for x0, x1, z0, z1 in ((-HW, -0.78, 0, HC), (0.78, HW, 0, HC), (-0.78, 0.78, 2.34, HC)):
            for a, b, mt in ((0, 1.10, "walll"), (1.10, HC, "wallu")):
                a, b = max(a, z0), min(b, z1)
                if b > a:
                    bx("d_end", ((x0 + x1) / 2, DL + 0.10, (a + b) / 2), (x1 - x0, 0.20, b - a), m[mt], e, 0.0)
        bx("d_bk0", (0, -0.10, 0.55), (2 * HW, 0.20, 1.10), m["walll"], e, 0.0), bx("d_bk1", (0, -0.10, 2.15), (2 * HW, 0.20, 2.10), m["wallu"], e, 0.0)
        for s in (-1, 1):
            bx("d_dfr", (s * 0.80, DL + 0.06, 1.18), (0.09, 0.30, 2.36), m["frame"], e)
        bx("d_dfr", (0, DL + 0.06, 2.36), (1.68, 0.30, 0.09), m["frame"], e)
        self.leafs = []
        for s in (-1, 1):
            q = H.empty("d_dleaf", e, (s * 0.755, DL + 0.02, 0))
            bx("d_dl", (-s * 0.375, 0, 1.16), (0.745, 0.045, 2.30), m["frame"], q, 0.005)
            for z in (0.62, 1.70):
                bx("d_dp", (-s * 0.375, -0.026, z), (0.52, 0.016, 0.80), m["frame"], q, 0.008)
            self.leafs.append(q)
        bx("d_ver", (0, DL + 1.6, -0.06), (9, 2.8, 0.10), m["floor"], e, 0.0), bx("d_yard", (0, DL + 13, -0.10), (40, 20, 0.10), m["dust"], e, 0.0)
        for x in (-2.6, 2.6):
            bx("d_pil", (x, DL + 2.8, 1.5), (0.26, 0.26, 3.2), m["plaster"], e, 0.01)
        # the clock
        ck = H.empty("d_clock", e, (0, DL - 0.02, 2.80))
        dsc = lambda nm, prof, mt, cap=True: D.loft(nm, [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 64 for i in range(64)]] for q, y in prof], mt, ck, cap=cap)    # noqa: E731
        dsc("d_ckr", [(0.185, 0.02), (0.190, -0.030), (0.178, -0.042), (0.166, -0.034)], m["blk"], False), dsc("d_ckd", [(0.170, -0.020), (0.002, -0.0205)], m["dial"])
        BI.slabs("d_ckt", [(rot(2 * PI * k / 12, 4, "Y") @ tr((0, -0.0225, 0.142)), (0.010 if k % 3 else 0.017, 0.002, 0.030)) for k in range(12)], m["blk"], ck, 0.0, 1)
        self.hands = []
        for ln, w in ((0.085, 0.013), (0.128, 0.009)):
            h = H.empty("d_ckh", ck)
            bx("d_ckhh", (0, -0.026, ln / 2 - 0.012), (w, 0.003, ln), m["blk"], h, 0.0)
            self.hands.append(h)
        # lamps over the aisle
        self.lamps = []
        for y in (4.0, 9.5, 15.0):
            D.tube("d_cord", [V3((0, y, HC)), V3((0, y, 2.78))], 0.004, m["blk"], e)
            lathe("d_shade", [(0.020, 2.80), (0.030, 2.76), (0.150, 2.68), (0.152, 2.675), (0.028, 2.75)], m["slat"], e, (0, y, 0), 40, False)
            lathe("d_blb", [(0.004, 2.632), (0.024, 2.645), (0.032, 2.675), (0.022, 2.715), (0.012, 2.74)], m["bulb"], e, (0, y, 0), 24)
            li = BZ.lamp("d_lamp", "POINT", (1.0, 0.80, 0.54), 0.0, 0.05)
            li.matrix_world = tr((0, y, 2.60))
            self.lamps.append(li)
        # bunks, sleepers, nets
        bk, sl = _bunk(m), [_sleeper(m, k) for k in range(5)]
        emp = _sleeper(m, 6, False)
        dr = [V.grid(f"d_net{k}", 240, 26, _drape(k), m["net"]) for k in range(3)] + [V.grid(f"d_tie{k}", 26, 40, _tied(k), m["pillow"]) for k in range(2)]
        meshes = [o.data for o in dr]
        for o in dr:
            bpy.data.objects.remove(o)

        def put(me, M, nm):
            o = bpy.data.objects.new(nm, me)
            sc.collection.objects.link(o)
            o.parent, o.matrix_world = e, M
            return o
        self.nets, self.who = [], []
        for s in (-1, 1):
            for k, y in enumerate(YK):
                M = tr((s * AX, y, 0)) @ (rot(PI, 4, "Z") if s < 0 else Matrix())
                put(bk, M, "d_bunk")
                mine = s < 0 and k == 4
                for z, lv in ((B1, 0), (B2, 1)):
                    if mine:
                        continue
                    self.who.append(put(sl[(k * 3 + lv * 2 + (s > 0)) % 5], M @ tr((0, 0, z)), "d_sleep"))
                if mine:
                    self.low = put(sl[1], M @ tr((0, 0, B1)), "d_ifysl")       # Ify asleep
                    continue
                j = (k * 2 + (s > 0)) % 5
                tie = j in (1, 3)
                self.nets.append((put(meshes[3 + j // 3] if tie else meshes[j // 2], M, "d_net"), s, y, tie))
                for q in range(rng.choice((1, 2))):             # tin trunks under the bed
                    bx("d_trk", (s * (AX + 0.42 + 0.62 * q), y + 0.10, 0.125), (0.52, 0.36, 0.24), m[f"trunk{(k + q) % 2}"], e, 0.012)
                a = rng.uniform(-0.3, 0.3)
                for d in (-0.05, 0.05):                         # sandals, side by side
                    bx("d_sd", (s * (AX - 0.13), y + 0.30 + d, 0.009), (0.21, 0.078, 0.016), m["sandal"], e, 0.007, (0, 0, a)), D.tube("d_ss", D.bez([V3((s * (AX - 0.16), y + 0.262 + d, 0.012)), V3((s * (AX - 0.155), y + 0.30 + d, 0.062)), V3((s * (AX - 0.16), y + 0.338 + d, 0.012))], 8), 0.007, m["sandal"], e)
        # my bed: its net at the foot end can be touched, and my own blanket
        self.gw, self.gh = 64, 72
        self.my = V.grid("d_mynet", self.gw, self.gh, lambda u, v: (u, v, 0 * u), m["netc"])
        self.myb = V.grid("d_myblk", 70, 60, lambda u, v: (u, v, 0 * u), m["mybl"])
        self.mys = [V.grid("d_myside", 90, 26, (lambda sg: lambda u, v: (-AX - 0.02 - 2.0 * u, MY + sg * (0.47 + 0.020 * v * np.sin(u * 40)), NT - (NT - 0.36) * v))(sg), m["net"]) for sg in (-1, 1)]
        self.mypil = put(emp, tr((-AX, MY, B2)) @ rot(PI, 4, "Z"), "d_myempty")
        self.set()

    def set(self, door=0.0, lamps=0.0, clock=(2, 0), t=0.0, wind=0.0, gust=None, dent=None, net=True, legs=True, low=True, pull=0.0):
        """door 0..1; lamps in watts; gust: a place y where every net swings; dent: (y, z, depth) where somebody touches my net from the aisle; pull: the net drawn aside."""
        for q, s in zip(self.leafs, (-1, 1)):
            q.rotation_euler.z = s * -1.75 * door if s > 0 else 1.75 * door
        for li in self.lamps:
            li.data.energy = lamps
        self.m["bulbh"].inputs["Emission Strength"].default_value = 5.0 if lamps > 0 else 0.02
        h, mi = clock
        self.hands[0].rotation_euler.y, self.hands[1].rotation_euler.y = 2 * PI * (h + mi / 60) / 12, 2 * PI * mi / 60
        for o, s, y, tie in self.nets:
            if tie:
                continue
            a = 0.010 * wind * S(1.1 * t + y)
            if gust is not None:
                a += 0.16 * math.exp(-((y - gust) / 0.9) ** 2)
            o.matrix_world = Matrix.Shear("XY", 4, (-s * a, 0)) if False else self._lean(s, y, -s * a)
        show([self.my, *self.mys], net), show([self.myb, self.mypil], legs), show([self.low], low)
        u, v = np.meshgrid(np.linspace(0, 1, self.gw), np.linspace(0, 1, self.gh))
        u, v = u.ravel(), v.ravel()
        y, z = MY - 0.47 + 0.94 * u, NT - (NT - 0.34) * v
        x = -AX + 0.03 + 0.020 * v ** 0.6 * np.sin(u * 34 + 1.4 * np.sin(u * 9)) + 0.008 * wind * v * np.sin(1.3 * t + 3 * u)
        if dent:
            dy, dz, dd = dent
            x = x - dd * np.exp(-(((y - dy) / 0.085) ** 2 + ((z - dz) / 0.11) ** 2)) - 0.45 * dd * np.exp(-(((y - dy) / 0.22) ** 2 + ((z - dz) / 0.45) ** 2))
        if pull:
            y = MY - 0.47 + (y - MY + 0.47) * (1 - 0.72 * pull * np.clip(v * 2.2, 0, 1))
        self.my.data.vertices.foreach_set("co", np.stack([x, y, z], 1).astype(np.float32).ravel())
        self.my.data.update()

    def _lean(self, s, y, a):
        M = tr((s * AX, y, 0)) @ (rot(PI, 4, "Z") if s < 0 else Matrix())
        sh = Matrix.Identity(4)
        sh[0][2], sh[0][3] = -a * (1 if s > 0 else -1), a * NT * (1 if s > 0 else -1)      # the top stays, the hem swings
        return M @ sh

    def blanket(self, knee=0.0, up=0.0, breath=0.0):
        """My own legs under the blanket, seen from the pillow. knee 0..1 drawn up; up: how far it is pulled to the chin."""
        u, v = np.meshgrid(np.linspace(0, 1, 70), np.linspace(0, 1, 60))
        u, v = u.ravel(), v.ravel()
        d, y = 0.02 + (1.34 + 0.25 * up) * u, (v - 0.5) * 2      # d: from the foot of the bed
        z = 0 * u
        for sg in (-1, 1):
            c = sg * (0.070 + 0.05 * knee) + 0.02 * np.sin(d * 4)
            h = np.interp(d, (0.10, 0.20, 0.30, 0.55, 0.75, 1.10, 1.6), (0.02, 0.125, 0.085, 0.080 + 0.06 * knee, 0.095 + 0.20 * knee, 0.105, 0.150))
            q = h * np.exp(-np.abs((y * 0.43 - c) / 0.115) ** 2.0)
            z = np.log(np.exp(z * 45) + np.exp(q * 45) - 1) / 45 if sg > 0 else q      # one cloth over both
        fold = 0.010 * np.sin(y * 9 + 5 * d + 2 * np.sin(3 * d)) * np.exp(-((d - 0.95) / 0.35) ** 2) + 0.007 * np.sin(d * 24 + 3 * y) * np.exp(-((d - 0.42) / 0.16) ** 2)
        z = z * (1 + 0.03 * breath) + 0.012 + fold + 0.009 * V.nz(d * 5, y * 3, 1.0) - 0.14 * np.clip((np.abs(y) - 0.92) / 0.08, 0, 1)
        self.myb.data.vertices.foreach_set("co", np.stack([-AX - d, MY + y * 0.43, B2 + z], 1).astype(np.float32).ravel())
        self.myb.data.update()


# ---------------------------------------------------------------- outside, and under the blanket
def _mango(m, rng, at, par):
    x, y = at
    D.tube("y_trunk", D.bez([V3((x, y, -0.1)), V3((x + 0.08, y, 1.2)), V3((x - 0.05, y, 2.6)), V3((x + 0.1, y, 3.8))], 24), 0.27, m["bark"], par)
    D.tube("y_limb", D.bez([V3((x, y, 2.5)), V3((x + 0.9, y + 0.3, 2.95)), V3((x + 2.1, y + 0.5, 2.95)), V3((x + 3.2, y + 0.6, 3.2))], 24), 0.085, m["bark"], par)
    V_, F_ = [], []
    r = np.random.default_rng(3)
    for _ in range(26000):                                      # a round dark crown of long leaves
        d = r.normal(size=3)
        d /= np.linalg.norm(d)
        q = 0.62 + 0.40 * r.random() ** 0.4 + 0.12 * noise.noise(V3(d * 3))
        c = np.array((x + 0.5, y + 0.2, 5.1)) + d * np.array((3.5, 3.2, 2.1)) * q
        if c[2] < 3.05 + 0.4 * r.random():
            continue
        a, ln, w = r.uniform(0, 2 * PI), r.uniform(0.13, 0.24), r.uniform(0.022, 0.036)
        f = np.array((C(a), S(a), -r.uniform(0.3, 1.3)))
        f /= np.linalg.norm(f)
        g = np.cross(f, r.normal(size=3))
        g /= np.linalg.norm(g)
        k = len(V_)
        V_ += [tuple(c), tuple(c + f * ln * 0.45 + g * w), tuple(c + f * ln), tuple(c + f * ln * 0.45 - g * w)]
        F_.append((k, k + 1, k + 2, k + 3))
    E.solid("y_leaves", V_, F_, m["leaf"], par, False)


class Yard:
    def __init__(self, m, rng):
        e = self.root = H.empty("y_root", None, (YX, 0, 0))
        g = V.grid("y_ground", 150, 150, lambda u, v: ((u - 0.5) * 60, 8 - 52 * v, 0.030 * V.nz(u * 40, v * 36, 1.0) * np.clip(np.abs((u - 0.5) * 60) * 1.2 - 0.6, 0, 1) - 0.004), m["dust"])
        g.parent = e
        # the long low building
        bx("y_wall", (-7.4, 2.3, 1.7), (13.0, 0.2, 3.4), m["plaster"], e, 0.0), bx("y_wall", (7.4, 2.3, 1.7), (13.0, 0.2, 3.4), m["plaster"], e, 0.0), bx("y_wall", (0, 2.3, 2.9), (1.9, 0.2, 1.2), m["plaster"], e, 0.0)
        bx("y_dk", (0, 3.4, 1.2), (2.2, 0.1, 2.6), m["blk"], e, 0.0)
        for s in (-1, 1):
            bx("y_dl", (s * 1.12, 2.02, 1.17), (0.06, 0.62, 2.30), m["frame"], e, 0.004, (0, 0, s * 0.25))
        bx("y_ver", (0, 1.0, 0.0), (28, 2.6, 0.12), m["floor"], e, 0.01), bx("y_step", (0, -0.45, -0.02), (3.0, 0.40, 0.08), m["floor"], e, 0.01)
        for k in range(10):
            bx("y_pil", (-13.5 + 3.0 * k, -0.10, 1.6), (0.24, 0.24, 3.2), m["plaster"], e, 0.01)
        bx("y_lin", (0, -0.10, 3.28), (28, 0.28, 0.26), m["plaster"], e, 0.01)
        V.grid("y_roof", 200, 6, lambda u, v: ((u - 0.5) * 30, -1.0 + 6.0 * v, 3.38 + 1.25 * v + 0.018 * np.sin(u * 30 * 42)), m["roofm"]).parent = e
        it = []
        for k in range(8):
            x = -12.0 + 3.0 * k + (1.5 if k > 3 else 0)
            it += [(tr((x, 2.17, 1.55 + 0.11 * q)) @ rot(0.6, 4, "X"), (1.0, 0.11, 0.006)) for q in range(9)]
            bx("y_wd", (x, 2.21, 2.0), (1.05, 0.03, 1.06), m["blk"], e, 0.0)
        BI.slabs("y_lou", it, m["slat"], e, 0.0, 1)
        _mango(m, rng, (-4.6, -6.6), e)
        # the bell: an old wheel rim on a chain
        self.rim = H.empty("y_rim", e, (-2.20, -6.12, 2.95))
        D.tube("y_chain", [V3((0, 0, 0.02)), V3((0, 0, -0.62))], 0.010, m["rust"], self.rim)
        rr = lambda q, y_: [(C(a) * q, y_, -0.86 + S(a) * q) for a in [2 * PI * i / 56 for i in range(56)]]    # noqa: E731
        D.loft("y_rimm", [rr(0.215, -0.085), rr(0.235, -0.088), rr(0.240, -0.075), rr(0.200, -0.060), rr(0.185, 0.0), rr(0.200, 0.060), rr(0.240, 0.075), rr(0.235, 0.088), rr(0.215, 0.085), rr(0.178, 0.058), rr(0.165, 0.020), rr(0.060, 0.012), rr(0.055, 0.0), rr(0.060, -0.004), rr(0.165, 0.004), rr(0.178, -0.058), rr(0.215, -0.085)], m["rust"], self.rim, cap=False)
        self.rod = H.empty("y_rod", e)
        D.tube("y_rodm", [V3((0, 0, -0.10)), V3((0, 0, 0.46))], 0.010, m["rust"], self.rod)
        # the gate
        for s in (-1, 1):
            bx("y_gp", (s * 1.75, GY, 1.25), (0.46, 0.46, 2.5), m["plaster"], e, 0.02), bx("y_gc", (s * 1.75, GY, 2.55), (0.58, 0.58, 0.12), m["plaster"], e, 0.02)
            bx("y_gw", (s * 9.2, GY, 0.75), (14.4, 0.24, 1.5), m["plaster"], e, 0.02), bx("y_gwc", (s * 9.2, GY, 1.53), (14.4, 0.32, 0.08), m["plaster"], e, 0.02)
            q = H.empty("y_gl", e, (s * 1.50, GY, 0))
            q.rotation_euler.z = s * 1.95
            it = [(tr((-s * 0.72, 0, z)), (1.44, 0.034, 0.045)) for z in (0.14, 1.15, 2.02)] + [(tr((-s * x, 0, 1.08)), (0.022, 0.022, 1.90)) for x in np.linspace(0.02, 1.42, 11)]
            BI.slabs("y_gb", it, m["gatem"], q, 0.0, 1)
        D.tube("y_arch", D.bez([V3((-1.75, GY, 2.60)), V3((-1.5, GY, 3.35)), V3((0, GY, 3.75)), V3((1.5, GY, 3.35)), V3((1.75, GY, 2.60))], 30), 0.030, m["gatem"], e)
        # the road outside: two ruts, scrub, a line of trees, the sky
        for x, w in ((-0.62, 0.20), (0.62, 0.20)):
            V.grid("y_rut", 6, 90, (lambda x, w: lambda u, v: (x + (u - 0.5) * 2 * w * np.clip(v * 14, 0.02, 1) * (1 + 0.25 * np.sin(v * 90 + 3 * x)) + 0.05 * np.sin(v * 40 + x), GY - 0.5 - 42 * v, 0.006 + 0 * u))(x, w), m["rut"]).parent = e
        tf = D.tuft(rng, m["scrub"], 26, 0.42, 0.9)
        sp = [(rng.choice((-1, 1)) * (1.7 + 9 * rng.random() ** 1.6), GY - 0.8 - 40 * rng.random(), 0.0, rng.uniform(0.6, 1.7), rng.uniform(0, 6.3)) for _ in range(420)]
        W.scatter("y_scrub", tf, sp).parent = e
        for k, (y, h, sd) in enumerate(((-52, 3.4, 1.0), (-70, 5.6, 7.0))):
            def far(u, v, y=y, h=h, sd=sd):
                x = (u - 0.5) * 150
                return x, 0 * u + y, v * (h + 1.9 * V.nz(x * 0.16, 0 * x + sd, 1.0) + 1.1 * V.nz(x * 0.7, 0 * x + sd, 1.0) + 0.5 * V.nz(x * 2.6, 0 * x + sd, 1.0)) - 0.3
            V.grid("y_far", 700, 3, far, m[f"far{k}"]).parent = e
        r = np.random.default_rng(8)
        vs, fs = [], []
        for _ in range(420):                                    # stars
            a, el, q = r.uniform(0, 2 * PI), math.asin(r.uniform(0.06, 0.98)), 0.10 + 0.24 * r.random() ** 4
            n_ = V3((C(a) * C(el), S(a) * C(el), S(el)))
            p, x_ = n_ * 170, V3((-S(a), C(a), 0))
            y_, b = n_.cross(x_), len(vs)
            vs += [tuple(p + x_ * q), tuple(p + y_ * q), tuple(p - x_ * q), tuple(p - y_ * q)]
            fs.append((b, b + 1, b + 2, b + 3))
        self.stars = E.solid("y_stars", vs, fs, m["starm"], e, False)
        self.stars.visible_shadow = self.stars.visible_diffuse = False

    def ring(self, a=0.0, hit=0.0):
        """a: how the rim swings, hit 0..1: the rod against it."""
        self.rim.rotation_euler = (0.0, a, 0.0)
        self.rod.matrix_world = tr((YX - 2.20 + 0.245 + 0.20 * (1 - hit), -6.12, 1.72)) @ rot(-0.95 - 0.30 * (1 - hit), 4, "Y") if hit is not None else FAR


class Under:
    """Under my blanket. I look along +Y; the light of the moon comes through the wool."""

    def __init__(self, m):
        e = self.root = H.empty("u_root", None, (BLX, 0, 0))
        V.grid("u_mt", 50, 50, lambda u, v: ((u - 0.5) * 1.1, -0.6 + 1.7 * v, 0.010 * V.nz(u * 6, v * 9, 1.0)), m["pillow"]).parent = e
        self.o = V.grid("u_bl", 80, 90, lambda u, v: (u, v, 0 * u), m["under"])
        self.o.parent = e
        self.set()

    def set(self, t=0.0, low=0.0):
        u, v = np.meshgrid(np.linspace(-1, 1, 80), np.linspace(0, 1, 90))
        u, v = u.ravel(), v.ravel()
        y = -0.55 + 1.55 * v
        h = np.interp(y, (-0.55, -0.1, 0.25, 0.60, 0.88, 1.0), (0.46, 0.44, 0.40, 0.33, 0.12, 0.01)) - low * 0.05
        z = h * np.clip(1 - np.abs(u) ** 3.2, 0, 1) ** 0.6 + 0.012 * V.nz(u * 5, y * 7, 1.0) + 0.010 * np.sin(u * 9 + 5 * y + 0.3 * np.sin(t)) * (1 - np.abs(u))
        self.o.data.vertices.foreach_set("co", np.stack([u * 0.50, y, np.where(np.abs(u) > 0.985, -0.05, np.where(v > 0.985, -0.05, np.maximum(0.004, z)))], 1).astype(np.float32).ravel())
        self.o.data.update()

"""EP119: a high valley with an echo that comes early. I stand on the shouting stone at the origin and look over the valley (+Y) at the mountain;
to the right (+X) lies the ravine with the old bridge, and beyond it our house. Everything is one landscape. Metres.
Lilac belongs to the echo: to the rings in which it travels, and to nothing else."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import bespoke as BE
import birch as BI
import biscuit as BC
import breizh as BZ
import detail as D
import dresser as DR
import eire as E
import gamp as GM_
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import marche as MC
import salar as SA
import skein as SN
import skogs as SK
import soiree as SO_
import souris as RI
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
FAR = tr((0, 0, -300))
LILAC = (0.500, 0.235, 0.900)
STZ = 0.40                                                      # the top of the shouting stone
BX, BY, BZ_ = 62.0, -6.0, 1.10                                  # the middle of the old bridge, how high its ends lie
BL_ = 7.3                                                       # half its length
HS = V3((104.0, -20.0, 2.30))                                   # our house
DOOR = V3((100.86, -19.10, 2.42))                               # the middle of its threshold
PATH = ((0.0, -1.5), (9.0, -6.5), (22.0, -9.2), (44.0, -6.6), (54.2, -6.0), (69.8, -6.0), (78.0, -8.0), (88.0, -14.0), (98.5, -19.1), (101.0, -19.1))


# ---------------------------------------------------------------- the land
def _vn(x, y, seed):
    """Smooth random hills, 0..1, one per unit."""
    g = np.random.default_rng(seed).random((256, 256))
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b, c, d = g[i % 256, j % 256], g[(i + 1) % 256, j % 256], g[i % 256, (j + 1) % 256], g[(i + 1) % 256, (j + 1) % 256]
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def fbm(x, y, n=5, seed=1, ridge=False):
    s, a, t = 0.0, 1.0, 0.0
    for i in range(n):
        c_, s_ = C(0.6 * i), S(0.6 * i)
        q = _vn((c_ * x + s_ * y) * 2.03 ** i + 17.3 * i, (c_ * y - s_ * x) * 2.03 ** i + 9.1 * i, seed + i)
        s, t, a = s + a * ((1 - np.abs(2 * q - 1)) ** 2 if ridge else q), t + a, a * 0.5
    return s / t


def off_path(x, y):
    r = np.full(np.broadcast(np.asarray(x), np.asarray(y)).shape, 1e9)
    for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
        dx, dy = x1 - x0, y1 - y0
        u = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        r = np.minimum(r, np.hypot(x - x0 - u * dx, y - y0 - u * dy))
    return r


def mid(y):
    """The middle line of the ravine."""
    y = np.asarray(y, float) - BY
    return BX + 1.4 * np.sin(0.10 * y) + 0.6 * np.sin(0.23 * y)


PEAKS = ((8, 452, 235, 165, 130), (-165, 520, 190, 150, 120), (185, 545, 212, 140, 130), (-320, 500, 150, 150, 130), (330, 520, 168, 150, 120), (95, 600, 200, 120, 100))


def hz(x, y, raw=False):
    """The height of the ground."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    z = 0.085 * np.maximum(0, -y) + 0.0016 * np.maximum(0, -y - 25) ** 2 - 72 * sm((y - 9) / 96)
    z = z + (fbm(x / 17, y / 17, 3, 5) - 0.5) * 2.6 + (fbm(x / 2.6, y / 2.6, 2, 9) - 0.5) * 0.20
    z = z + 58 * sm((y - 178) / 110) + 55 * sm((np.abs(x - 30) - 190) / 190) * sm((y + 60) / 160)
    m = np.zeros_like(z)
    for cx, cy, h, wx, wy in PEAKS:
        m = np.maximum(m, np.maximum(0, 1 - np.hypot((x - cx) / wx, (y - cy) / wy)) ** 1.08 * h)
    if np.any(m > 0):
        r = fbm(x / 62, y / 62, 6, 21, True)
        z = z + m * (0.72 + 0.62 * r) + 9 * (fbm(x / 13, y / 13, 3, 33, True) - 0.4) * np.clip(m / 40, 0, 1)
    if raw:
        return z
    for cx, cy, h, r0, r1 in ((0.0, 0.0, 0.0, 2.2, 9.0), (BX, BY, BZ_, 10.5, 19.0), (HS.x, HS.y, HS.z, 6.5, 15.0)):
        k = 1 - sm((np.hypot(x - cx, y - cy) - r0) / (r1 - r0))
        z = z * (1 - k) + h * k
    z = z + 0.030 * np.sin(4.1 * x + 1.3) * np.sin(3.7 * y) - 0.045 * np.exp(-(off_path(x, y) / 0.38) ** 2)
    t = np.abs(x - mid(y)) / 7.0
    z = z - 20.0 * (1 - sm((t - 0.78) / 0.20)) * (1 - sm((y - 50) / 40))
    return z


def h1(x, y):
    return float(hz(np.array([float(x)]), np.array([float(y)]))[0])


CAVE = None                                                     # where the mountain's mouth is; set by Land


# ---------------------------------------------------------------- materials
def _alp(name):
    """Meadow, rock and snow by the vertex attributes sn, rk, pt. Sockets: how summery the grass is, how much winter it is."""
    m, nt, p, tc, ln, N = BA._mat(name)
    n1, n2, n3 = N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
    for q, s, d in ((n1, 0.13, 6), (n2, 1.7, 7), (n3, 15.0, 5)):
        ln(tc.outputs["Object"], q.inputs["Vector"])
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = s, d

    def ramp(src, a, b, lo, hi):
        r = N("ShaderNodeValToRGB")
        e = r.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = lo, (*a, 1), hi, (*b, 1)
        ln(src, r.inputs[0])
        return r.outputs[0]

    def math_(op, a, b, c=None, clamp=False):
        q = N("ShaderNodeMath")
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b, c)):
            if v is not None:
                (setattr(q.inputs[i], "default_value", v) if isinstance(v, (int, float)) else ln(v, q.inputs[i]))
        return q.outputs[0]

    def mix(f, a, b):
        q = N("ShaderNodeMixRGB")
        ln(f, q.inputs[0]) if not isinstance(f, float) else setattr(q.inputs[0], "default_value", f)
        ln(a, q.inputs[1]), ln(b, q.inputs[2])
        return q

    def attr(k):
        q = N("ShaderNodeAttribute")
        q.attribute_name = k
        return q.outputs["Fac"]

    def edge(v, w=0.045):
        q = N("ShaderNodeMapRange")
        q.interpolation_type = "SMOOTHSTEP"
        q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = 0.5 - w, 0.5 + w
        ln(v, q.inputs["Value"])
        return q.outputs[0]
    f1, f2, f3 = (q.outputs[0] for q in (n1, n2, n3))
    both = math_("MULTIPLY_ADD", f2, 0.45, math_("MULTIPLY", f1, 0.60))
    spring, summer = ramp(both, (0.115, 0.165, 0.040), (0.270, 0.300, 0.095), 0.36, 0.70), ramp(both, (0.066, 0.130, 0.030), (0.150, 0.225, 0.052), 0.36, 0.70)
    ss = mix(0.0, spring, summer)
    rough = math_("MULTIPLY_ADD", f2, 0.70, math_("MULTIPLY", f3, 0.35))
    rock = ramp(rough, (0.120, 0.125, 0.135), (0.390, 0.385, 0.375), 0.30, 0.78)
    dirt = ramp(f3, (0.170, 0.125, 0.082), (0.330, 0.255, 0.170), 0.30, 0.70)
    pt = mix(edge(math_("MULTIPLY_ADD", f3, 0.50, math_("SUBTRACT", attr("pt"), 0.25)), 0.12), ss.outputs[0], dirt)
    rk = mix(edge(math_("MULTIPLY_ADD", f2, 0.70, math_("SUBTRACT", attr("rk"), 0.35)), 0.08), pt.outputs[0], rock)
    win = N("ShaderNodeValue")
    win.outputs[0].default_value = 0.0
    white = N("ShaderNodeRGB")
    white.outputs[0].default_value = (0.700, 0.735, 0.790, 1)
    sn = mix(edge(math_("ADD", math_("MULTIPLY_ADD", f2, 0.80, math_("SUBTRACT", attr("sn"), 0.40)), win.outputs[0]), 0.05), rk.outputs[0], white.outputs[0])
    ln(sn.outputs[0], p.inputs["Base Color"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.65, 0.05
    ln(rough, bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.95, 0.10
    BI.air(m, 0.00110, 0.66)
    return m, ss.inputs[0], win.outputs[0]


def _ringmat(name):
    """One soft ring of sound: the attribute u is its cross-section, the object's colour says how much of it there is."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    at, oi, mu, tp, em, mx, out = N("Attribute"), N("ObjectInfo"), N("Math"), N("BsdfTransparent"), N("Emission"), N("MixShader"), N("OutputMaterial")
    at.attribute_name = "u"
    mu.operation, mu.use_clamp = "MULTIPLY", True
    ln(at.outputs["Fac"], mu.inputs[0]), ln(oi.outputs["Alpha"], mu.inputs[1])
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (*LILAC, 1), 1.0
    ln(mu.outputs[0], mx.inputs[0]), ln(tp.outputs[0], mx.inputs[1]), ln(em.outputs[0], mx.inputs[2]), ln(mx.outputs[0], out.inputs["Surface"])
    return m, em.inputs["Strength"]


def mats():
    m = dict(GT.mats())
    m.update(BE.mats())
    n, g = D.mat, Q.gloss
    m["al_land"], m["_summer"], m["_winter"] = _alp("al_land")
    m["al_blade"] = DR.GT._attr("al_blade", 0.80, 0.10, "tone") if hasattr(DR, "GT") else GT._attr("al_blade", 0.80, 0.10, "tone")
    m["al_rock"] = GT.snowy(n("al_rock", (0.400, 0.390, 0.375), 0.95, (0.200, 0.200, 0.205), 1.1, 0.8), 0.40, 0.70)
    m["al_cliff"] = n("al_cliff", (0.370, 0.360, 0.345), 0.95, (0.150, 0.152, 0.160), 0.75, 0.9)
    m["al_stone"] = GT.snowy(n("al_stone", (0.440, 0.430, 0.410), 0.92, (0.270, 0.268, 0.262), 3.2, 0.5), 0.60, 0.90)
    m["al_fir"] = GT.snowy(n("al_fir", (0.046, 0.088, 0.050), 1.0, (0.024, 0.052, 0.034), 5, 0.4), 0.12, 0.60)
    m["al_hole"] = n("al_hole", (0.006, 0.006, 0.008), 1.0)
    for k in ("al_rock", "al_cliff", "al_fir"):
        BI.air(m[k], 0.00110, 0.66)
    BI.air(m["al_hole"], 0.00050, 0.24)
    m["al_foam"] = n("al_foam", (0.560, 0.620, 0.640), 0.5, (0.130, 0.210, 0.220), 0.9, 0.8)
    m["al_white"], m["al_yel"], m["al_stem"] = n("al_white", (0.700, 0.690, 0.650), 0.8), n("al_yel", (0.680, 0.440, 0.050), 0.8), n("al_stem", (0.130, 0.210, 0.060), 0.9)
    # wood
    m["al_plank"] = GT.snowy(U._wood("al_plank", (0.310, 0.290, 0.262), (0.160, 0.145, 0.128), "y", 4.0, 0.7), 0.60, 0.90)
    m["al_plankd"], m["al_raw"] = U._wood("al_plankd", (0.200, 0.180, 0.155), (0.100, 0.088, 0.076), "y", 4.0, 0.7), n("al_raw", (0.560, 0.400, 0.235), 0.9, (0.440, 0.300, 0.165), 60, 0.5)
    m["al_postw"] = GT.snowy(U._wood("al_postw", (0.265, 0.235, 0.205), (0.135, 0.118, 0.102), "z", 4.0, 0.7), 0.60, 0.90)
    m["al_rope"], m["al_string"] = n("al_rope", (0.390, 0.320, 0.225), 0.95, (0.250, 0.200, 0.135), 70, 0.6), n("al_string", (0.360, 0.300, 0.215), 0.95)
    m["al_logx"], m["al_logy"] = U._wood("al_logx", (0.250, 0.140, 0.070), (0.120, 0.064, 0.032), "x", 1.6, 0.5), U._wood("al_logy", (0.250, 0.140, 0.070), (0.120, 0.064, 0.032), "y", 1.6, 0.5)
    m["al_shing"] = GT.snowy(BZ.blocks("al_shing", (0.255, 0.225, 0.195), (0.165, 0.145, 0.125), (0.060, 0.052, 0.046), 0.30, 0.22, 0.8), 0.30, 0.60)
    m["al_lime"] = n("al_lime", (0.620, 0.590, 0.530), 0.95, (0.550, 0.520, 0.462), 3, 0.25)
    m["al_door"], m["al_trim"] = n("al_door", (0.130, 0.235, 0.205), 0.6, (0.100, 0.190, 0.165), 12, 0.15), n("al_trim", (0.640, 0.610, 0.545), 0.7, (0.560, 0.530, 0.470), 20, 0.1)
    m["al_pane"] = g(n("al_pane", (0.040, 0.050, 0.060), 0.1), 0.08, 0.7)
    m["al_lit"], q = V.emit("al_lit", (1.0, 0.66, 0.30), 0.0)
    m["_lit"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.050, 0.055, 0.060, 1)
    # inside
    m["al_wax"], m["al_way"] = U._wood("al_wax", (0.430, 0.275, 0.145), (0.290, 0.170, 0.080), "x", 3.0, 0.35), U._wood("al_way", (0.430, 0.275, 0.145), (0.290, 0.170, 0.080), "y", 3.0, 0.35)
    m["al_floor"], m["al_ceil"] = BC.boards("al_floor", (0.290, 0.190, 0.110), (0.170, 0.102, 0.056)), U._wood("al_ceil", (0.400, 0.255, 0.135), (0.270, 0.158, 0.076), "x", 3.0, 0.3)
    m["al_top"], m["al_leg"] = U._wood("al_top", (0.480, 0.310, 0.165), (0.330, 0.195, 0.092), "x", 4.0, 0.2), U._wood("al_leg", (0.400, 0.250, 0.130), (0.260, 0.150, 0.072), "z", 4.0, 0.2)
    m["al_curt"] = n("al_curt", (0.640, 0.610, 0.540), 0.95, (0.560, 0.530, 0.462), 60, 0.3)
    m["al_bowl"], m["al_milk"] = g(n("al_bowl", (0.130, 0.330, 0.330), 0.3, (0.105, 0.285, 0.285), 20, 0.05), 0.25, 0.5), g(n("al_milk", (0.720, 0.700, 0.650), 0.3), 0.30, 0.5)
    m["al_flake"], m["al_steel"] = n("al_flake", (0.620, 0.400, 0.150), 0.85, (0.480, 0.280, 0.090), 90, 0.4), BI._metal(n("al_steel", (0.500, 0.500, 0.490), 0.25), 0.85)
    m["al_box"], m["al_boxd"] = n("al_box", (0.620, 0.330, 0.120), 0.7, (0.560, 0.290, 0.100), 6, 0.1), n("al_boxd", (0.700, 0.640, 0.500), 0.7)
    m["al_dark"] = n("al_dark", (0.020, 0.016, 0.014), 1.0)
    m["wo_wood"], m["wo_face"], m["wo_ink"] = m["al_leg"], n("wo_facea", (0.700, 0.680, 0.620), 0.6), n("wo_inka", (0.030, 0.028, 0.028), 0.6)
    # the watch
    m["al_dial"] = VD.printed("al_dial", "myecho/dial.png")[0]
    m["al_strap"], m["al_wed"] = n("al_strap", (0.120, 0.250, 0.240), 0.7, (0.090, 0.200, 0.190), 90, 0.3), n("al_wed", (0.560, 0.380, 0.130), 0.8)
    m["al_hand"], m["al_sec"] = n("al_hand", (0.026, 0.026, 0.028), 0.5), n("al_sec", (0.600, 0.060, 0.030), 0.5)
    for i in range(4):
        m[f"al_page{i}"] = VD.printed(f"al_page{i}", f"myecho/page{i}.png")[0]
    # clothes
    m["al_red"], m["al_redd"] = n("al_red", (0.520, 0.082, 0.040), 0.75, (0.440, 0.064, 0.032), 30, 0.25), n("al_redd", (0.300, 0.050, 0.028), 0.8, (0.240, 0.040, 0.022), 40, 0.3)
    m["al_must"], m["al_mustd"] = n("al_must", (0.600, 0.360, 0.060), 0.8, (0.520, 0.300, 0.046), 40, 0.3), n("al_mustd", (0.340, 0.205, 0.040), 0.85, (0.270, 0.160, 0.030), 40, 0.3)
    m["al_cream"], m["al_creamd"] = SN.knit("al_cream", [(0.780, 0.660, 0.440)]), n("al_creamd", (0.600, 0.490, 0.310), 0.95)
    m["al_pyj"], m["al_pyjd"] = n("al_pyj", (0.180, 0.330, 0.310), 0.9, (0.150, 0.290, 0.270), 60, 0.3), n("al_pyjd", (0.120, 0.230, 0.215), 0.9)
    m["al_jean"] = m["bz_jean"]
    m["al_well"] = g(n("al_well", (0.130, 0.105, 0.080), 0.6, (0.085, 0.068, 0.052), 30, 0.3), 0.5, 0.3)
    m["al_tog"] = n("al_tog", (0.300, 0.180, 0.090), 0.6)
    m["al_teal"], m["al_tealw"] = g(n("al_teal", (0.060, 0.360, 0.380), 0.35), 0.35, 0.5), g(n("al_tealw", (0.720, 0.710, 0.680), 0.35), 0.35, 0.5)
    m["al_ring"], m["_ring"] = _ringmat("al_ring")
    return m


# ---------------------------------------------------------------- the valley
def _flower(m, petal, r=0.011, n=7):
    v, f, k = [], [], []
    for i in range(n):
        a = 2 * PI * i / n
        b = len(v)
        v += [(0.2 * r * C(a), 0.2 * r * S(a), 0.0), (r * C(a - 0.32), r * S(a - 0.32), 0.003), (1.25 * r * C(a), 1.25 * r * S(a), 0.002), (r * C(a + 0.32), r * S(a + 0.32), 0.003)]
        f.append((b, b + 1, b + 2, b + 3)), k.append(0)
    b = len(v)
    v += [(0.34 * r * C(2 * PI * i / 8), 0.34 * r * S(2 * PI * i / 8), 0.0042) for i in range(8)]
    f.append(tuple(range(b, b + 8))), k.append(1)
    b = len(v)
    v += [(-0.0012, 0, 0), (0.0012, 0, 0), (0.0012, 0.004, -0.075), (-0.0012, 0.004, -0.075), (0, -0.0012, 0), (0, 0.0012, 0), (0, 0.0052, -0.075), (0, 0.0028, -0.075)]
    f += [(b, b + 1, b + 2, b + 3), (b + 4, b + 5, b + 6, b + 7)]
    k += [2, 2]
    me = bpy.data.meshes.new("al_flw")
    me.from_pydata(v, [], f)
    for q in (petal, "al_yel" if petal != "al_yel" else "al_white", "al_stem"):
        me.materials.append(m[q])
    me.polygons.foreach_set("material_index", k)
    return me


class Land:
    """All of it. set(on, season "spring" | "summer" | "winter", house=True, water)."""

    def __init__(self, m):
        global CAVE
        self.m = m
        n0 = set(bpy.data.objects)
        e = self.e = H.empty("al_landr")
        gx = np.unique(np.concatenate([-np.geomspace(420, 14, 60), np.linspace(-13.5, 13.5, 190), np.linspace(14, 46.5, 80), np.linspace(47, 77, 200), np.linspace(77.6, 94, 44), np.linspace(94.5, 112, 100), np.geomspace(113, 430, 50)]))
        gy = np.unique(np.concatenate([-np.geomspace(140, 31, 40), np.linspace(-30, 14, 320), np.linspace(14.5, 101, 90)]))
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        self._sheet("al_near", X, Y).parent = e
        X, Y = np.meshgrid(np.linspace(-430, 430, 360), np.linspace(98, 640, 300), indexing="ij")
        self._sheet("al_farl", X, Y).parent = e
        # the mouth of the mountain
        ys = np.linspace(250, 460, 2000)
        z = hz(np.full(2000, 9.0), ys)
        i = int(np.argmax(z > 52))
        nrm = V3((0, -1, 0.42)).normalized()
        c = CAVE = V3((9.0, float(ys[i]), 52.0)) + nrm * 6.0
        X_ = RI.place(c, nrm, (1, 0, 0))
        r = random.Random(3)
        hole = [(25.0 * C(a) * (1 + 0.10 * S(3 * a + 1) + 0.05 * S(7 * a)), (19.0 if S(a) > 0 else 13.0) * S(a) * (1 + 0.08 * S(4 * a))) for a in [2 * PI * i / 60 for i in range(60)]]
        o = E.solid("al_cave", [(x, y, 0.0) for x, y in hole] + [(0, 0, -6.0)], [(i, (i + 1) % 60, 60) for i in range(60)], m["al_hole"], e, False)
        o.matrix_local = X_
        sp = []
        for i in range(64):                                     # rocks all round it, heavier above: a brow
            a = 2 * PI * i / 64
            x, y = hole[int(60 * i / 64)]
            p = X_ @ V3((x * r.uniform(1.0, 1.14), y * r.uniform(1.0, 1.14), r.uniform(-1.0, 2.0)))
            sp.append((p.x, p.y, p.z, r.uniform(3.8, 6.0) * (1.5 if S(a) > 0.3 else 1.0), r.uniform(0, 6.3), r.uniform(-0.4, 0.4)))
        D.merged("al_brow", D.rock_mesh(random.Random(6), m["al_rock"], 0.8), sp).parent = e
        # the shouting stone
        rows = []
        for r_, z_ in ((0.02, STZ), (0.60, STZ), (1.02, STZ - 0.004), (1.16, STZ - 0.05), (1.24, STZ - 0.16), (1.28, 0.10), (1.20, -0.16)):
            rows.append([(r_ * C(a) * (1.10 + 0.07 * S(2 * a + 1) + 0.035 * S(5 * a) + 0.015 * S(11 * a)), r_ * S(a) * (0.98 + 0.06 * S(3 * a) + 0.02 * S(9 * a + 2)), z_ - (0.03 * S(4 * a + 9 * z_) if 0 < z_ < STZ - 0.02 else 0)) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("al_shout", rows, m["al_stone"], e, cap=True)
        self._ravine(m, e)
        self._woods(m, e)
        self._grass(m, e)
        self.house = chalet(m, e)
        self.hob = [o for o in fam(self.house) if o.type != "EMPTY"]
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        special = {o.name for L in self.gr.values() for o in L} | {o.name for o in self.hob}
        self.base = [o for o in self.obs if o.name not in special]
        self.v = {}
        self.set(True)

    def _sheet(self, name, X, Y):
        Z = hz(X, Y)
        gx, gy = np.gradient(Z, X[:, 0], axis=0), np.gradient(Z, Y[0], axis=1)
        s = np.hypot(gx, gy)
        n = fbm(X / 30, Y / 30, 4, 71)
        rk = np.clip((s - 0.72) / 0.9, 0, 1) + 0.55 * sm((Z - 55) / 60) + 0.25 * (n - 0.5) * (Y > 120)
        sn = 0.95 * sm((Z - 62 + 34 * (n - 0.5)) / 60) - 0.62 * np.clip((s - 0.95) / 0.8, 0, 1) - 0.1
        sn = np.where(Y < 120, -0.15 - 0.8 * np.clip((s - 0.9) / 0.6, 0, 1), sn)
        for x, y, r in ((-6.5, -9.5, 2.1), (47.0, 2.5, 1.7), (12.5, -15.0, 2.4), (90.0, -29.0, 2.0), (78.5, 1.0, 1.5)):      # the last of the winter
            sn = np.maximum(sn, 0.98 * np.exp(-(np.hypot(X - x, (Y - y) * 1.6) / r) ** 4))
        pt = np.exp(-(off_path(X, Y) / 0.40) ** 4) * (Y < 60)
        pt = np.maximum(pt, 0.8 * np.exp(-(np.hypot(X, Y) / 1.75) ** 8))
        return SA.gridfast(name, X, Y, Z, self.m["al_land"], dict(sn=np.clip(sn, -1, 1).astype(np.float32), rk=np.clip(rk, 0, 1).astype(np.float32), pt=pt.astype(np.float32)))

    def _ravine(self, m, e):
        y_ = np.linspace(-62, 52, 700)
        for s in (-1, 1):
            rows, n = [], 90
            for j in range(n):
                q = (j / (n - 1)) ** 1.15
                x = mid(y_) + s * 7.16
                top = hz(x, y_)
                P = np.stack([x, y_, top + 0.015 - 21.0 * q], 1)
                b = np.clip(q * 12, 0, 1) * (1 - 0.70 * np.exp(-((y_ - BY) / 1.1) ** 2) * np.exp(-(q / 0.10) ** 2))
                d = (1.9 * (fbm(y_ / 5.5, P[:, 2] / 9.0, 4, 61 + s, True) - 0.35) + 0.75 * (fbm(y_ / 1.3 + 0.2 * P[:, 2], P[:, 2] / 3.4, 4, 81 + s, True) - 0.40)) * b + 2.2 * q ** 0.7
                P[:, 0] -= s * d
                rows.append(P)
            v, k = np.concatenate(rows), len(y_)
            i = (np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]).ravel()
            t = np.stack([i, i + 1, i + 1 + k, i + k], 1)
            GT._grid("al_clf", v, t if s > 0 else t[:, ::-1], m["al_cliff"], None, e, True)
        V.grid("al_river", 14, 300, lambda u, w: (mid(-62 + 118 * w) - 5.0 + 10 * u, -62 + 118 * w, hz(np.full(np.shape(w), 0.0), -62 + 118 * w) * 0 - 17.6 - 0.05 * (118 * w) + 0.35 * V.nz((u * 9).ravel(), (w * 90).ravel(), 0.9).reshape(np.shape(u))), m["al_foam"]).parent = e

    def _woods(self, m, e):
        r = random.Random(12)
        sp = []
        t = 0
        while len(sp) < 760 and t < 60000:
            t += 1
            u = r.random()
            x, y = (r.uniform(-150, 230), r.uniform(-135, -34)) if u < 0.42 else (r.uniform(-300, 320), r.uniform(100, 330)) if u < 0.86 else (r.uniform(-90, 170), r.uniform(-34, 20))
            if -34 <= y <= 20 and (abs(x) < 17 or 40 < x < 122 or float(off_path(x, y)) < 7):
                continue
            if -60 < y < 60 and abs(x - float(mid(y))) < 11 or (y > 100 and (abs(x - 9) < 60 and y > 250)):
                continue
            z = h1(x, y)
            if z > 48 or (y > 100 and _vn(np.array([x / 45.0]), np.array([y / 45.0]), 77)[0] < 0.46):
                continue
            sp.append((x, y, z - 0.2, r.uniform(0.65, 1.30), r.uniform(0, 6.3)))
        sp += [(-9.5, -13.0, h1(-9.5, -13.0) - 0.1, 0.85, 0.4), (-13.5, -8.0, h1(-13.5, -8.0) - 0.1, 0.70, 2.0), (-12.0, -17.5, h1(-12, -17.5) - 0.1, 1.0, 4.0), (79.5, 7.5, h1(79.5, 7.5) - 0.1, 0.9, 1.0), (83.5, 4.0, h1(83.5, 4.0) - 0.1, 1.1, 3.0),
               (76.0, -17.0, h1(76, -17) - 0.1, 0.95, 5.0), (80.5, -21.5, h1(80.5, -21.5) - 0.1, 1.15, 2.2), (47.5, 6.5, h1(47.5, 6.5) - 0.1, 0.9, 0.7), (45.0, -17.0, h1(45, -17) - 0.1, 1.05, 3.7), (112.5, -30.0, h1(112.5, -30) - 0.1, 1.2, 1.7), (113.5, -12.0, h1(113.5, -12) - 0.1, 0.9, 2.9)]
        for i in range(3):
            W.scatter("al_firs", GT.fir_mesh(m["al_fir"], 41 + i, 9.0), sp[i::3]).parent = e
        q = np.random.default_rng(5)
        L = []
        for _ in range(420):
            x, y = q.uniform(-24, 118), q.uniform(-34, 12)
            if float(off_path(x, y)) > 1.1 and math.hypot(x, y) > 2.4 and abs(x - float(mid(y))) > 7.4 and math.hypot(x - HS.x, y - HS.y) > 5.4:
                L.append((x, y, h1(x, y) - 0.02, 0.06 + 0.50 * q.random() ** 3.2, q.uniform(0, 6.3), 0.0))
        D.merged("al_rocks", D.rock_mesh(random.Random(16), m["al_rock"], 0.7), L).parent = e

    def _grass(self, m, e):
        r = np.random.default_rng(6)
        self.gr = {}

        def spots(cx, cy, rad, n):
            a, d = r.uniform(0, 2 * PI, n), rad * 1.35 * r.random(n) ** 0.62             # thinner and thinner towards the edge
            P = np.column_stack([cx + d * np.cos(a), cy + d * np.sin(a)])
            ok = (off_path(P[:, 0], P[:, 1]) > 0.42 + 0.22 * r.random(n)) & (np.hypot(P[:, 0], P[:, 1]) > 1.30) & (np.abs(P[:, 0] - mid(P[:, 1])) > 7.20)
            ok &= ~((np.abs(P[:, 0] - HS.x) < 3.1) & (np.abs(P[:, 1] - HS.y) < 3.6))
            for x, y, q in ((-6.5, -9.5, 2.0), (47.0, 2.5, 1.6), (12.5, -15.0, 2.3), (90.0, -29.0, 1.9), (78.5, 1.0, 1.4)):
                ok &= np.hypot(P[:, 0] - x, (P[:, 1] - y) * 1.6) > q
            return P[ok]
        Z = (spots(0, 0, 4.2, 60000), spots(0, -1, 9.5, 90000), spots(53.6, -6, 5.5, 70000), spots(70.4, -6, 5.5, 60000), spots(98.5, -19, 6.5, 80000), spots(26.0, -8.5, 7.0, 80000))
        for k, tones, lo, hi in (("spring", ((0.300, 0.330, 0.100), (0.205, 0.270, 0.066), (0.420, 0.370, 0.180)), 0.030, 0.105), ("summer", ((0.165, 0.260, 0.052), (0.120, 0.215, 0.040), (0.255, 0.300, 0.085)), 0.060, 0.210)):
            L = []
            for j, P in enumerate(Z if k == "spring" else Z[:2]):
                for i, tone in enumerate(tones):
                    o = DR.blades(f"al_gr{k[:2]}", m["al_blade"], P[i::3], r, lo, hi, tone, 1.5, hz)
                    o.parent = e
                    L.append(o)
            for petal, n in (("al_white", 70 if k == "spring" else 420), ("al_yel", 46 if k == "spring" else 260)):
                P = np.concatenate([q[:n] for q in (Z if k == "spring" else Z[:2])])
                o = W.scatter("al_flws", _flower(m, petal), [(x, y, z + (0.062 if k == "spring" else 0.115), r.uniform(0.8, 1.5), r.uniform(0, 6.3)) for (x, y), z in zip(P, hz(P[:, 0], P[:, 1]))])
                o.parent = e
                L += [q for q in fam(o)]
            self.gr[k] = L

    def set(self, on=True, season="spring", house=True):
        want = dict(base=on, spring=on and season == "spring", summer=on and season == "summer", house=on and house)
        for k, L in (("base", self.base), ("spring", self.gr["spring"]), ("summer", self.gr["summer"]), ("house", self.hob)):
            if self.v.get(k) != want[k]:
                show(L, want[k])
                self.v[k] = want[k]
        if self.v.get("s") != season:
            self.v["s"] = season
            self.m["_summer"].default_value = 1.0 if season == "summer" else 0.0
            self.m["_winter"].default_value = 1.05 if season == "winter" else 0.0
            GT.snow(1.0 if season == "winter" else 0.0)


def chalet(m, par):
    """Our house: a stone foot, dark logs, a wide roof with stones on it. The door looks to -X."""
    e = H.empty("al_hsr", par, tuple(HS))
    w, d, h = 3.0, 3.4, 2.75                                    # half of it
    bx("al_h0", (0, 0, 0.02), (2 * w + 0.16, 2 * d + 0.16, 0.86), m["al_rock"], e, 0.03)
    for k in range(9):                                          # logs
        z = 0.56 + 0.26 * k
        for s in (-1, 1):
            q = lathe("al_h1", [(0.0001, -d - 0.22), (0.138, -d - 0.22), (0.138, d + 0.22), (0.0001, d + 0.22)], m["al_logy"], e, (0, 0, 0), 18)
            q.data.transform(rot(G2, 4, "X"))
            q.location = (s * (w - 0.10), 0, z)
            q = lathe("al_h2", [(0.0001, -w - 0.22), (0.138, -w - 0.22), (0.138, w + 0.22), (0.0001, w + 0.22)], m["al_logx"], e, (0, 0, 0), 18)
            q.data.transform(rot(G2, 4, "Y"))
            q.location = (0, s * (d - 0.10), z + 0.13)
    bx("al_h3", (0, 0, 1.65), (2 * w - 0.36, 2 * d - 0.36, 2.4), m["al_dark"], e, 0.0)
    for s in (-1, 1):                                           # gables of upright boards
        P = [(-d, h), (d, h), (0, h + 2.05)]
        D.loft("al_h4", [[(s * (w - 0.10) + x, a, b) for a, b in P] for x in (-0.05, 0.05)], m["al_logy"], e, cap=True)
        L, t = 4.75, math.atan2(2.05, d)
        o = bx("al_h5", (0, 0, 0), (2 * w + 2.0, L, 0.15), m["al_shing"], e, 0.012)
        o.matrix_local = tr((-0.2, s * (L / 2 - 0.02) * C(t), h + 2.20 - (L / 2 - 0.02) * S(t))) @ rot(-s * t, 4, "X")
        for i in range(7):
            u = 0.18 + 0.12 * (i % 3)
            q = SA.BY_ball("al_h6", 0.13, m["al_rock"], e, 16, 10)
            q.scale = (1.3, 1.0, 0.7)
            q.location = (-3.4 + 1.05 * i, s * L * (1 - u) * C(t), h + 2.34 - L * (1 - u) * S(t))
    bx("al_h7", (1.2, 0.9, h + 2.2), (0.62, 0.62, 1.9), m["al_rock"], e, 0.02)
    x = -w - 0.03
    dy = DOOR.y - HS.y
    bx("al_h8", (x - 0.03, dy, 1.17), (0.10, 1.00, 2.10), m["al_trim"], e, 0.01)
    self_d = bx("al_hd", (x - 0.055, dy, 1.13), (0.09, 0.82, 1.96), m["al_door"], e, 0.012)
    self_d.name = "al_hdoor"
    for i in range(4):
        bx("al_h9", (x - 0.104, dy - 0.30 + 0.20 * i, 1.13), (0.012, 0.012, 1.84), m["al_dark"], e, 0.0)
    SA.BY_ball("al_ha", 0.030, m["al_steel"], e, 20, 14).location = (x - 0.135, dy + 0.31, 1.10)
    bx("al_hb", (x - 0.42, dy, 0.02), (0.76, 1.24, 0.24), m["al_rock"], e, 0.03)
    for y, z, a, b in ((dy - 1.75, 1.50, 0.80, 0.86), (dy + 1.62, 1.50, 0.70, 0.86), (0.0, h + 0.72, 0.80, 0.80)):
        o = bx("al_hw", (x - 0.02, y, z), (0.06, a, b), m["al_lit"], e, 0.0)
        bx("al_hx", (x - 0.055, y, z), (0.03, 0.035, b), m["al_trim"], e, 0.0), bx("al_hx", (x - 0.055, y, z), (0.03, a, 0.035), m["al_trim"], e, 0.0)
        for s in (-1, 1):
            bx("al_hs", (x - 0.06, y + s * (a / 2 + 0.24), z), (0.05, 0.42, b + 0.06), m["al_door"], e, 0.008), bx("al_hx", (x - 0.05, y + s * (a / 2 + 0.02), z), (0.05, 0.06, b + 0.08), m["al_trim"], e, 0.004)
        for s in (-1, 1):
            bx("al_hx", (x - 0.05, y, z + s * (b / 2 + 0.02)), (0.07, a + 0.10, 0.06), m["al_trim"], e, 0.004)
    # a bench beside the door
    bx("al_hn", (x - 0.40, dy - 1.75, 0.62), (0.34, 1.30, 0.05), m["al_plank"], e, 0.01)
    for s in (-1, 1):
        bx("al_hn", (x - 0.40, dy - 1.75 + s * 0.5, 0.33), (0.28, 0.06, 0.56), m["al_plankd"], e, 0.008)
    return e


# ---------------------------------------------------------------- the old bridge
class OldBridge:
    """set(t, swing, load=((x, how deep), ...), hole=None | x (from the middle), on). at(x, y) = the place on its boards."""
    N = 66

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("al_brr")
        me = bpy.data.meshes.new("al_pl")
        r = random.Random(5)
        o = bx("al_plt", (0, 0, 0), (0.172, 0.86, 0.034), m["al_plank"], None, 0.006)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.materials.clear(), me.materials.append(m["al_plank"])
        bpy.data.objects.remove(o)
        self.pl = RI.Swarm("al_pls", me, self.N, e)
        self.xs = [-BL_ + 0.10 + (2 * BL_ - 0.20) * i / (self.N - 1) for i in range(self.N)]
        self.jit = [(r.uniform(-0.03, 0.03), r.uniform(-0.05, 0.05), r.uniform(-0.03, 0.03)) for _ in self.xs]
        self.ro = [VI.Tube(f"al_ro{i}", m["al_rope"], 70, 10) for i in range(4)]
        self.st = GM_.Wires("al_strs", 46, 4, 0.0065, m["al_string"], e, 6)
        self.br = []
        for s in (-1, 1):                                       # a board that has given way: two pale ends
            P = [(0.0, 0.0), (0.0, 0.30), (0.03, 0.335), (0.05, 0.31), (0.085, 0.36), (0.11, 0.32), (0.14, 0.345), (0.172, 0.30), (0.172, 0.0)]
            for k in (0, 1):
                q = RI.plate("al_brk", [(x - 0.086, z * (1 - 0.18 * k)) for x, z in P], 0.034, m["al_plank"], (), 0.003)
                q2 = RI.plate("al_brq", [(x - 0.086, z * (1 - 0.18 * k) + 0.004) for x, z in P[1:-1]] + [(0.080, 0.27), (-0.080, 0.27)], 0.030, m["al_raw"], (), 0.0)
                q2.parent = q
                q.parent = e
                self.br.append((q, s, k))
        fx = H.empty("al_brf", e)
        for s in (-1, 1):                                       # posts at both ends
            x = BX + s * (BL_ + 0.28)
            for y in (-0.62, 0.62):
                q = lathe("al_bp", [(0.0001, 1.36), (0.075, 1.34), (0.085, 1.28), (0.092, -0.5), (0.0001, -0.5)], m["al_postw"], fx, (0, 0, 0), 18)
                q.location, q.rotation_euler = (x, BY + y, BZ_), (0.03 * y, s * 0.05, 1.3 * y)
                E.tubes("al_bg", [[(x, BY + y, BZ_ + 1.05), (x + s * 1.5, BY + 1.9 * y, BZ_ - 0.05)]], 0.021, m["al_rope"], fx, 10)
                E.tubes("al_bk", [[(x + 0.095 * C(a), BY + y + 0.095 * S(a), BZ_ + z + 0.004 * a) for a in np.linspace(0, 6 * PI, 60)] for z in (0.02, 1.00)], 0.013, m["al_rope"], fx, 8)
            bx("al_bs", (x + s * 0.02, BY, BZ_ - 0.03), (0.42, 1.10, 0.10), m["al_postw"], fx, 0.012)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"] + [q.o for q in self.ro]
        self.on = None
        self.set(0.0)

    def _z(self, x):
        u = np.clip(np.abs(np.asarray(x, float)) / BL_, 0, 1)
        z = -0.92 * (1 - u ** 2)
        for a, k in self.load:
            z = z - k * np.exp(-((np.asarray(x) - a) / 1.5) ** 2) * (1 - u ** 4)
        return z + self.bounce * np.sin(PI * (1 - u)) * 1.0

    def _a(self, x):
        u = np.clip(np.abs(np.asarray(x, float)) / BL_, 0, 1)
        return self.sway * (1 - u ** 2)

    def at(self, x, y=0.0, lift=0.017):
        """World place on (or above) the boards, x from the middle, y across."""
        a = float(self._a(x))
        q = rot(a, 3, "X") @ V3((0, y, lift))
        return V3((BX + x, BY + 0.55 * S(a) + q.y, BZ_ + 0.02 + float(self._z(x)) + q.z))

    def set(self, t=0.0, swing=0.03, load=(), hole=None, bounce=0.0, on=True):
        if on != self.on:
            self.on = on
            show(self.obs, on)
        self.load, self.sway, self.bounce = load, swing * S(1.55 * t), bounce
        if not on:
            return
        Ms = []
        for x, (a, b, c) in zip(self.xs, self.jit):
            if hole is not None and abs(x - hole) < 0.25:
                continue
            d = 0.05
            sl = math.atan2(float(self._z(x + d) - self._z(x - d)), 2 * d)
            p = self.at(x, 0.0, 0.0)
            Ms.append(tr(p) @ rot(float(self._a(x)) + 0.3 * a, 4, "X") @ rot(-sl + a, 4, "Y") @ rot(b, 4, "Z"))
        self.pl.set(Ms)
        for i, r in enumerate(self.ro):                         # two under the boards, two for the hands
            s, up = (-1, 1)[i % 2], i > 1
            xs = np.linspace(-BL_ - 0.28, BL_ + 0.28, 17)
            P = []
            for x in xs:
                k = min(1.0, max(0.0, (BL_ + 0.28 - abs(x)) / 0.8))
                q = self.at(float(np.clip(x, -BL_, BL_)), s * (0.40 if not up else 0.50 + 0.12 * (1 - k)), -0.030 if not up else 0.80 + 0.22 * (abs(x) / BL_) ** 2)
                P.append(V3((BX + x, q.y, q.z)))
            r.set(P, (0.017, 0.017) if not up else (0.019, 0.019))
        L, ref = [], []
        for i in range(46):
            s = -1 if i % 2 else 1
            x = -BL_ + 0.35 + (2 * BL_ - 0.7) * (i // 2) / 22
            a, b = self.at(x, s * 0.40, -0.03), self.at(x, s * 0.50, 0.80 + 0.22 * (abs(x) / BL_) ** 2)
            L.append([tuple(a.lerp(b, u)) for u in (0, 0.33, 0.67, 1)]), ref.append((1, 0, 0))
        self.st.set(np.array(L), np.array(ref, float))
        for q, s, k in self.br:
            if hole is None:
                q.matrix_world = FAR
                continue
            x = hole + (-0.115 if k else 0.105)
            p = self.at(x, s * 0.40, 0.0)
            q.matrix_world = tr(p) @ rot(G2 * 0 + (PI if s > 0 else 0.0), 4, "Z") @ rot(-(1.12 + 0.12 * k) - G2 + G2 * 0, 4, "X") @ rot(0.0, 4, "Y")


# ---------------------------------------------------------------- the echo
class Rings:
    """n rings of sound. put(i, centre, axis, radius, width, how much, (wobble, how many, phase))."""
    K, J = 180, 9

    def __init__(self, m, n=14, name="al_rg"):
        self.o = []
        a = np.linspace(0, 2 * PI, self.K, endpoint=False)
        u = np.linspace(-1, 1, self.J)
        self.a, self.u = a, u
        i = np.arange(self.K)
        F = [(int(j * self.K + q), int(j * self.K + (q + 1) % self.K), int((j + 1) * self.K + (q + 1) % self.K), int((j + 1) * self.K + q)) for j in range(self.J - 1) for q in i]
        for k in range(n):
            q = E.solid(f"{name}{k}", [(0, 0, 0)] * (self.K * self.J), F, m["al_ring"])
            at = q.data.attributes.new("u", "FLOAT", "POINT")
            at.data.foreach_set("value", np.repeat((1 - u ** 2) ** 1.3, self.K).astype(np.float32))
            q.visible_shadow = False
            q.color = (1, 1, 1, 0)
            q.hide_render = q.hide_viewport = True
            self.o.append(q)

    def hide(self):
        for q in self.o:
            q.hide_render = q.hide_viewport = True

    def put(self, i, at, ax, r, w, k, wave=(0.0, 9, 0.0)):
        q = self.o[i]
        q.hide_render = q.hide_viewport = k < 0.01
        if k < 0.01:
            return
        am, n, ph = wave
        R = r * (1 + am * np.sin(n * self.a + ph) * (0.6 + 0.4 * np.sin(3 * self.a - 0.7 * ph)))
        R = R[None] + w * self.u[:, None]
        v = np.stack([R * np.cos(self.a), R * np.sin(self.a), np.zeros_like(R)], -1)
        q.data.vertices.foreach_set("co", v.astype(np.float32).ravel()), q.data.update()
        q.matrix_world = RI.place(at, ax, (1, 0.02, 0))
        q.color = (1, 1, 1, min(1.0, k))

    def fly(self, t, P, Q_, t0, n=5, every=0.13, speed=0.85, r0=9.0, r1=1.5, k=0.9, past=1.18, first=0, wave=0.05, seed=0.0, w=0.075, fade=0.12):
        """n rings leave P at t0, one after another, and are at Q_ after 'speed' seconds; they get smaller on the way (from r0 to r1)."""
        P, Q_ = V3(P), V3(Q_)
        ax = (P - Q_).normalized()
        for i in range(n):
            u = (t - t0 - every * i) / speed
            if u < 0 or u > past:
                self.put(first + i, P, ax, 1, 0.1, 0.0)
                continue
            r = r1 + (r0 - r1) * max(0.0, 1 - u) ** 1.0
            a = k * min(1.0, u / fade) * min(1.0, (past - u) / 0.10)
            self.put(first + i, P.lerp(Q_, u), ax, r, r * w, a, (wave * (1 + 0.5 * S(2.1 * i + seed)), 7 + (3 * i) % 5, 13 * t + i + seed))


# ---------------------------------------------------------------- we
def kid_(m, name, k, style, hair, coat, dark, skin="2", curls=False, how="jacket"):
    p = SK._kid(m, name, k, skin, hair, style, coat, curls=curls, jean="al_jean" if how != "pyj" else coat)
    for nm in [o.name for o in fam(p.g.root) if o.name.startswith(name + "_boot")]:
        bpy.data.objects.remove(bpy.data.objects[nm])
    if how == "pyj":
        VI._dress(p, m, coat, BC.PYJ, dark, 0.0, 0.0, 1.0)
        MC.boots(p, m, dark, 0.110)
    else:
        VI._dress(p, m, coat, [q for q in VI.PUFF[:-1]] + [(0.735, 0.196, 0.166), (0.668, 0.198, 0.170), (0.655, 0.186, 0.160)], dark, 0.0, 0.0, 1.0)
        TG.hood(p, m, coat, dark)
        for i in range(4):
            SA.BY_ball(name + "_bt", 0.0095, m["al_tog"], p.g.root, 16, 12).location = (0, -(0.151, 0.172, 0.176, 0.172)[i], 1.205 - 0.125 * i)
        MC.boots(p, m, "al_well", 0.215)
    GK.cuffs(p, m, dark)
    SK.benchlegs(p, m, "al_jean" if how != "pyj" else coat)
    return p


def me_(m):
    p = kid_(m, "me119", 0.84, "parted", "bz_hair2", "al_red", "al_redd")
    n = 48                                                      # my scarf: round the neck, or twice round the mouth
    hv = lambda a: (0.104 * C(a), 0.100 * S(a) + 0.004)    # noqa: E731
    p.sc0 = [E.tubes("me119_sc", [[(0.100 * C(a), 0.094 * S(a) + 0.004, 1.292 + 0.014 * S(a - 0.6)) for a in np.linspace(0, 2 * PI, n)], [(0.094 * C(a), 0.088 * S(a) + 0.004, 1.258 + 0.010 * S(a + 0.9)) for a in np.linspace(0, 2 * PI, n)]], 0.029, m["al_cream"], p.g.root, 14),
             D.loft("me119_se", [[(0.046 + 0.036 * C(a) + 0.006 * S(3 * u), -0.140 - 0.058 * min(1, 2.2 * u) + 0.012 * S(a), 1.285 - 0.34 * u) for a in [2 * PI * i / 20 for i in range(20)]] for u in np.linspace(0, 1, 14)], m["al_cream"], p.g.root, cap=True)]
    p.sc1 = []
    hd = p.h.head
    for j, (z, r, dz) in enumerate(((-0.030, 1.00, 0.010), (-0.062, 0.99, -0.012), (-0.094, 0.90, 0.006))):
        P = [(0.0835 * r * C(a), (0.098 if S(a) < 0 else 0.092) * r * S(a) - 0.004 * r, z + dz * C(a + 0.4 * j)) for a in np.linspace(0, 2 * PI, n)]
        q = E.tubes("me119_sm", [P], 0.0185, m["al_cream"], hd, 14)
        p.sc1.append(q)
    q = D.loft("me119_sk", [[(-0.052 - 0.030 * u + 0.030 * C(a), 0.098 + 0.030 * u + 0.012 * S(a), -0.045 - 0.20 * u) for a in [2 * PI * i / 20 for i in range(20)]] for u in np.linspace(0, 1, 12)], m["al_cream"], hd, cap=True)
    p.sc1.append(q)

    def scarf(k):
        """0 none, 1 round the neck, 2 over the mouth."""
        if p.__dict__.get("sck") != k:
            p.sck = k
            show(p.sc0, k == 1), show(p.sc1, k == 2)
    p.scarf = scarf
    p.snow = []
    for x, y, r in ((0.0, 0.006, (0.072, 0.080, 0.028)), (-0.030, -0.010, (0.040, 0.046, 0.022)), (0.034, 0.018, (0.044, 0.046, 0.022))):
        q = SA.BY_ball("me119_sn", 1.0, m["snow_"] if "snow_" in m else m["al_milk"], hd, 30, 18)
        q.scale, q.location = r, (x, y, 0.118)
        p.snow.append(q)
    show(p.snow, False)
    p.scarf(1)
    return p


def sis_(m):
    """My little sister, and the swimming ring she brought to save me."""
    p = kid_(m, "si119", 0.68, "girl", "bz_hair2", "al_must", "al_mustd")
    import gaggle as GG
    GG._over(p, "si119_coat")
    q = H.empty("si119_hat", p.h.head, (0, 0.010, 0.050))
    q.scale = (0.98, 0.98, 0.80)
    GN.beanie(q, m, "al_cream")
    e = p.rg = H.empty("si119_rg", p.g.root, (0, 0.004, 0.905))
    k = 10
    for i in range(k):
        a0, a1 = 2 * PI * i / k, 2 * PI * (i + 1) / k
        rows = [[((0.262 + 0.068 * C(b)) * C(a), (0.236 + 0.068 * C(b)) * S(a), 0.068 * S(b)) for b in [2 * PI * j / 24 for j in range(24)]] for a in np.linspace(a0, a1, 9)]
        D.loft("si119_rr", rows, m["al_teal" if i % 2 else "al_tealw"], e, cap=False)
    p.ring = lambda on: show(fam(e), on)
    return p


def night_(m):
    """Me in pyjamas."""
    return kid_(m, "ni119", 0.84, "parted", "bz_hair2", "al_pyj", "al_pyjd", how="pyj")


def arm_(m, name, s):
    """My arm from my side: the red jacket."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd2"], nnail=m["bz_nl2"], pyj=m["al_red"], pyja=m["al_red"], band_=m["al_redd"]), s)


class Watch:
    """A grown-up's watch on a child's wrist. set(M (the dial looks along +Z, twelve along +Y), minute, second, wedge minutes)."""

    def __init__(self, m):
        e = self.e = H.empty("al_wt")
        r = self.r = 0.0215
        lathe("al_w0", [(0.0001, -0.0045), (r * 1.08, -0.0045), (r * 1.16, -0.001), (r * 1.13, 0.0040), (r * 1.02, 0.0050), (r * 1.00, 0.0030)], m["al_steel"], e, (0, 0, 0), 72)
        n = 64
        P = [[(0, 0, 0.0031)] * n, [(r * C(2 * PI * i / n), r * S(2 * PI * i / n), 0.0031) for i in range(n)]]
        uv = [[(0.5, 0.5)] * n, [(0.5 + 0.5 * C(2 * PI * i / n), 0.5 + 0.5 * S(2 * PI * i / n)) for i in range(n)]]
        P[0] = [(1e-5 * C(2 * PI * i / n), 1e-5 * S(2 * PI * i / n), 0.0031) for i in range(n)]
        P, uv = [q + q[:1] for q in P], [q + q[:1] for q in uv]
        BL.sheet("al_w1", P, uv, m["al_dial"], e)
        self.wed = E.solid("al_w2", [(0, 0, 0.0034)] + [(0, 0, 0.0034)] * 25, [(0, i + 1, i + 2) for i in range(24)], m["al_wed"], e, False)
        self.hd = []
        for w, l_, z, k in ((0.0026, 0.52, 0.0040, "al_hand"), (0.0019, 0.80, 0.0045, "al_hand"), (0.0008, 0.88, 0.0050, "al_sec")):
            q = H.empty("al_wh", e, (0, 0, z))
            bx("al_w3", (0, r * (l_ / 2 - 0.07), 0), (w, r * (l_ + 0.14), 0.0004), m[k], q, 0.0)
            self.hd.append(q)
        lathe("al_w4", [(0.0001, 0.0056), (0.0014, 0.0055), (0.0014, 0.0036)], m["al_steel"], e, (0, 0, 0), 20)
        q = lathe("al_w5", [(0.0001, 0.004), (0.0026, 0.0035), (0.0026, 0.0), (0.0001, 0.0)], m["al_steel"], e, (0, 0, 0), 20)
        q.data.transform(rot(G2, 4, "Y"))
        q.location = (r * 1.15, 0, 0)
        self.strap = None
        self.m = m
        # the strap: round a wrist whose axis runs along X (the forearm lies crosswise to twelve-six)
        n = 40
        rows = []
        for x in (-0.0085, 0.0085):
            rows.append([(x, 0.0300 * S(2 * PI * i / n), -0.0220 + 0.0205 * C(2 * PI * i / n)) for i in range(n)])
        o = D.loft("al_w6", rows, m["al_strap"], e, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0022
        self.e.matrix_world = FAR

    def set(self, M=None, minute=0.0, second=0.0, wedge=0.0, hour=9):
        self.e.matrix_world = M if M is not None else FAR
        if M is None:
            return
        self.hd[0].rotation_euler.z = -2 * PI * ((hour + minute / 60) / 12)
        self.hd[1].rotation_euler.z = -2 * PI * minute / 60
        self.hd[2].rotation_euler.z = -2 * PI * second / 60
        v = [(0, 0, 0.0034)]
        for i in range(25):
            a = 2 * PI * (minute + wedge * i / 24) / 60
            v.append((self.r * 0.97 * S(a), self.r * 0.97 * C(a), 0.0034))
        self.wed.data.vertices.foreach_set("co", np.array(v, np.float32).ravel()), self.wed.data.update()
        self.wed.hide_render = self.wed.hide_viewport = wedge < 0.02


class Page:
    """My notebook. set(M (it looks along -Y, up +Z), how much is written 0..3)."""

    def __init__(self, m):
        e = self.e = H.empty("al_pg")
        w, h = 0.150, 0.205
        for i in range(5):
            bx("al_pq", (0.0008 * (i % 2), 0.0030 + 0.0016 * i, -0.0006 * i), (w, 0.0011, h), m["al_boxd"], e, 0.0)
        bx("al_pc", (0, 0.0125, 0), (w + 0.010, 0.003, h + 0.010), m["al_door"], e, 0.002)
        E.tubes("al_pw", [[(-w / 2 + 0.010 + 0.0135 * i + 0.0045 * C(a), -0.0005 + 0.0105 * S(a) + 0.006, h / 2 - 0.003 + 0.007 * C(a)) for a in np.linspace(0, 2 * PI, 16)] for i in range(11)], 0.0009, m["al_steel"], e, 6)
        self.p = []
        for i in range(4):
            q = BL.sheet("al_ps", [[(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2)], [(-w / 2, 0, h / 2), (w / 2, 0, h / 2)]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], m[f"al_page{i}"], e)
            self.p.append(q)
        self.e.matrix_world = FAR

    def set(self, M=None, n=0):
        self.e.matrix_world = M if M is not None else FAR
        for i, q in enumerate(self.p):
            q.hide_render = q.hide_viewport = i != n


# ---------------------------------------------------------------- inside
class Room:
    """One wooden room of our house with a window at the mountain (+Y) and the front door (-X). set(on, "kitchen" | "night", door, back door, window)."""

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        e = self.e = H.empty("al_rmr", None, tuple(HS + V3((0, 0, 0.12))))
        x0, x1, y0, y1, h = -2.0, 2.0, -1.9, 1.9, 2.30
        self.W = W_ = (-0.55, 0.55, 0.92, 1.92)
        SN.wallx("al_r0", x0, x1, y1, 0, h, m["al_wax"], e, (W_,))
        SN.wallx("al_r1", x0, x1, y0, 0, h, m["al_wax"], e, ((0.55, 1.40, -0.01, 1.96),))
        SN.wally("al_r2", y0, y1, x0, 0, h, m["al_way"], e, ((0.49, 1.31, -0.01, 1.96),))
        SN.wally("al_r3", y0, y1, x1, 0, h, m["al_way"], e)
        SN.flat_("al_r4", x0, x1, y0, y1, 0.0, m["al_floor"], e), SN.flat_("al_r5", x0, x1, y0, y1, h, m["al_ceil"], e)
        for s in (-0.9, 0.0, 0.9):
            bx("al_r6", (0, s * 1.2, h - 0.07), (4.0, 0.15, 0.14), m["al_logx"], e, 0.01)
        for z in np.arange(0.24, 2.3, 0.24):                    # the joints between the boards
            for y, L in ((y1 - 0.003, ((x0, W_[0]), (W_[1], x1)) if W_[2] < z < W_[3] else ((x0, x1),)), (y0 + 0.003, ((x0, 0.55), (1.40, x1)) if z < 1.96 else ((x0, x1),))):
                for a, b in L:
                    bx("al_r7", ((a + b) / 2, y, z), (b - a, 0.008, 0.007), m["al_dark"], e, 0.0)
            for x, L in ((x0 + 0.003, ((y0, 0.49), (1.31, y1)) if z < 1.96 else ((y0, y1),)), (x1 - 0.003, ((y0, y1),))):
                for a, b in L:
                    bx("al_r7", (x, (a + b) / 2, z), (0.008, b - a, 0.007), m["al_dark"], e, 0.0)
        k = 0.07
        for x in (W_[0] - k / 2, W_[1] + k / 2):
            bx("al_r8", (x, y1 - 0.02, (W_[2] + W_[3]) / 2), (k, 0.12, W_[3] - W_[2] + 2 * k), m["al_trim"], e, 0.005)
        for z in (W_[2] - k / 2, W_[3] + k / 2):
            bx("al_r8", (0, y1 - 0.02, z), (W_[1] - W_[0], 0.12, k), m["al_trim"], e, 0.005)
        bx("al_r9", (0, y1 - 0.09, W_[2] - k - 0.012), (1.36, 0.22, 0.032), m["al_trim"], e, 0.006)
        self.wing = []
        for s in (-1, 1):                                       # two casements that open into the room
            q = H.empty("al_wg", e, (s * 0.545, y1 - 0.045, (W_[2] + W_[3]) / 2))
            w = 0.535
            for x in (0.022, w - 0.022):
                bx("al_wf", (-s * x, 0, 0), (0.044, 0.034, 0.98), m["al_trim"], q, 0.004)
            for z in (-0.468, 0.0, 0.468):
                bx("al_wf", (-s * w / 2, 0, z), (w - 0.09, 0.030, 0.044 if z else 0.026), m["al_trim"], q, 0.004)
            self.wing.append((q, s))
        for s in (-1, 1):
            BL.curtain("al_cu", s * 0.62, s * 1.02, y1 - 0.12, 0.62, 2.10, m["al_curt"], e)
        q = lathe("al_cr", [(0.0001, -1.12), (0.013, -1.12), (0.013, 1.12), (0.0001, 1.12)], m["al_leg"], e, (0, 0, 0), 16)
        q.data.transform(rot(G2, 4, "Y"))
        q.location = (0, y1 - 0.13, 2.115)
        self.d0 = H.empty("al_d0", e, (x0 + 0.02, 0.49, 0))     # the front door, hinged on its right
        bx("al_df", (0, 0.41, 0.98), (0.05, 0.81, 1.95), m["al_door"], self.d0, 0.008)
        SA.BY_ball("al_dk", 0.026, m["al_steel"], self.d0, 20, 14).location = (0.055, 0.74, 1.0)
        for a, b in ((0.49 - 0.04, 0.08), (1.31 + 0.04, 0.08)):
            bx("al_dt", (x0 + 0.015, a, 0.99), (0.06, b, 1.98), m["al_trim"], e, 0.004)
        bx("al_dt", (x0 + 0.015, 0.90, 2.0), (0.06, 0.98, 0.08), m["al_trim"], e, 0.004)
        self.d1 = H.empty("al_d1", e, (1.40, y0 + 0.02, 0))     # the back door: behind it is the dark
        bx("al_df", (-0.425, 0, 0.98), (0.84, 0.05, 1.95), m["al_leg"], self.d1, 0.008)
        for z in (0.55, 1.42):
            bx("al_dp", (-0.425, 0.030, z), (0.60, 0.012, 0.66), m["al_top"], self.d1, 0.006)
        SA.BY_ball("al_dk", 0.026, m["al_steel"], self.d1, 20, 14).location = (-0.77, 0.055, 1.0)
        for a in (0.55 - 0.04, 1.40 + 0.04):
            bx("al_dt", (a, y0 + 0.015, 0.99), (0.08, 0.06, 1.98), m["al_trim"], e, 0.004)
        bx("al_dt", (0.975, y0 + 0.015, 2.0), (1.01, 0.06, 0.08), m["al_trim"], e, 0.004)
        for c, s in (((0.975, y0 - 1.3, 1.1), (1.6, 0.03, 2.4)), ((0.10, y0 - 0.7, 1.1), (0.03, 1.3, 2.4)), ((1.85, y0 - 0.7, 1.1), (0.03, 1.3, 2.4)), ((0.975, y0 - 0.7, 2.26), (1.8, 1.3, 0.03)), ((0.975, y0 - 0.7, -0.03), (1.8, 1.36, 0.03))):
            bx("al_dh", c, s, m["al_dark"], e, 0.0)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        n0 = set(bpy.data.objects)
        k_ = self.kit = H.empty("al_kit", e)
        T_ = self.T = V3((0.45, 0.35, 0.705))                   # the middle of the table top
        bx("al_t0", (T_.x, T_.y, T_.z - 0.018), (1.10, 0.72, 0.036), m["al_top"], k_, 0.008)
        for x in (-0.47, 0.47):
            for y in (-0.28, 0.28):
                bx("al_t1", (T_.x + x, T_.y + y, 0.335), (0.06, 0.06, 0.67), m["al_leg"], k_, 0.006)
        bx("al_t2", (T_.x, T_.y, 0.625), (0.98, 0.60, 0.09), m["al_leg"], k_, 0.004)
        import basso as BS_
        BS_.chair(dict(m, chair_=m["al_leg"], seat_=m["al_top"]), k_, (0.45, 0.98, 0), 0.0, 0.92)
        self.B = B_ = T_ + V3((0.0, 0.05, 0))
        lathe("al_b0", [(0.030, 0.0), (0.034, 0.002), (0.036, 0.008), (0.060, 0.022), (0.076, 0.052), (0.079, 0.056), (0.074, 0.054), (0.057, 0.027), (0.030, 0.012), (0.0001, 0.010)], m["al_bowl"], k_, tuple(B_), 56, False)
        lathe("al_b1", [(0.0001, 0.0415), (0.0675, 0.0415)], m["al_milk"], k_, tuple(B_), 48, False)
        r = random.Random(4)
        fl = []
        for _ in range(34):
            a, d = r.uniform(0, 6.3), 0.058 * math.sqrt(r.random())
            fl.append((B_.x + d * C(a), B_.y + d * S(a), B_.z + 0.0435, r.uniform(0.7, 1.2), r.uniform(0, 6.3)))
        q = lathe("al_flk", [(0.0030, -0.0014), (0.0062, 0.0), (0.0062, 0.0014), (0.0030, 0.0022)], m["al_flake"], None, (0, 0, 0), 14, False)
        me = q.data
        bpy.data.objects.remove(q)
        W.scatter("al_fls", me, fl).parent = k_
        bx("al_cb", (T_.x - 0.36, T_.y - 0.02, T_.z + 0.130), (0.165, 0.060, 0.260), m["al_box"], k_, 0.003)
        K_ = lathe("al_cc", [(0.0001, 0.0), (0.056, 0.0), (0.056, 0.002), (0.0001, 0.002)], m["al_boxd"], k_, (0, 0, 0), 40)
        K_.matrix_local = tr((T_.x - 0.36, T_.y - 0.050, T_.z + 0.135)) @ rot(G2, 4, "X")
        lathe("al_mj", [(0.0001, 0.0), (0.042, 0.0), (0.050, 0.020), (0.050, 0.075), (0.034, 0.120), (0.036, 0.150), (0.040, 0.156), (0.034, 0.152), (0.030, 0.120), (0.0001, 0.110)], m["al_milk"], k_, (T_.x + 0.33, T_.y + 0.02, T_.z), 44, False)
        E.tubes("al_mh", [[(T_.x + 0.33 + 0.044, T_.y + 0.02, T_.z + 0.135), (T_.x + 0.33 + 0.085, T_.y + 0.02, T_.z + 0.110), (T_.x + 0.33 + 0.082, T_.y + 0.02, T_.z + 0.060), (T_.x + 0.33 + 0.050, T_.y + 0.02, T_.z + 0.045)]], 0.0055, m["al_milk"], k_, 10)
        bx("al_s0", (-1.20, y0 + 0.13, 1.45), (1.10, 0.22, 0.03), m["al_top"], k_, 0.004)
        for i in range(5):
            q = lathe("al_s1", [(0.0001, 0.0), (0.060, 0.002), (0.105, 0.014), (0.107, 0.017), (0.060, 0.008), (0.0001, 0.006)], m["al_bowl" if i % 2 else "al_milk"], k_, (0, 0, 0), 40, False)
            q.matrix_local = tr((-1.62 + 0.21 * i, y0 + 0.045, 1.575)) @ rot(G2 - 0.16, 4, "X")
        self.kobs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        n0 = set(bpy.data.objects)
        b_ = self.bed = H.empty("al_bed", e)                    # at night: a bed at the wall on the right
        bx("al_q0", (1.42, 0.55, 0.30), (0.96, 1.96, 0.16), m["al_leg"], b_, 0.02), bx("al_q1", (1.42, 0.55, 0.44), (0.90, 1.90, 0.15), m["be_sheet"], b_, 0.05)
        BZ_m = D.mat("al_quilt", (0.360, 0.170, 0.090), 0.95, (0.300, 0.135, 0.070), 14, 0.4)
        P = lambda u, v: (0.94 + 0.98 * u, -0.42 + 1.30 * v, 0.535 + 0.045 * np.sin(5 * u + 2) * np.sin(6 * v + 1) + 0.05 * np.exp(-((v - 0.9) / 0.1) ** 2) - 0.30 * np.clip((0.06 - u) / 0.06, 0, 1) ** 2)    # noqa: E731
        o = V.grid("al_q2", 60, 60, P, BZ_m)
        o.parent = b_
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.03
        q = SA.BY_ball("al_q3", 1.0, m["be_sheet"], b_, 40, 24)
        q.scale, q.location = (0.34, 0.21, 0.075), (1.42, 1.24, 0.575)
        bx("al_q4", (1.42, 1.54, 0.55), (1.00, 0.05, 0.95), m["al_leg"], b_, 0.02), bx("al_q4", (1.42, -0.45, 0.40), (1.00, 0.05, 0.62), m["al_leg"], b_, 0.02)
        self.bobs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        self.dial = SO_.Dial(m, k_, (-1.20, y0 + 0.03, 1.86), 0.125)
        self.kobs += [o for o in fam(k_) if o.type != "EMPTY" and o not in self.kobs]
        self.v = {}
        self.set(False)

    def set(self, on=False, how="kitchen", door=0.0, back=0.0, wings=0.0):
        want = dict(base=on, kit=on and how == "kitchen", bed=on and how == "night")
        for k, L in (("base", self.obs), ("kit", self.kobs), ("bed", self.bobs)):
            if self.v.get(k) != want[k]:
                show(L, want[k])
                self.v[k] = want[k]
        self.d0.rotation_euler.z, self.d1.rotation_euler.z = -1.45 * door, -1.5 * back
        for q, s in self.wing:
            q.rotation_euler.z = s * 1.35 * wings


def spoon_(m):
    """A spoon: the bowl at the origin, the handle along +Z."""
    e = H.empty("al_sp")
    q = SA.BY_ball("al_sp0", 1.0, m["al_steel"], e, 24, 16)
    q.scale, q.location = (0.0125, 0.0045, 0.0185), (0, 0, 0)
    E.tubes("al_sp1", [[(0, 0, 0.015), (0, 0.004, 0.045), (0, 0.004, 0.135)]], 0.0028, m["al_steel"], e, 10)
    e.matrix_world = FAR
    return e

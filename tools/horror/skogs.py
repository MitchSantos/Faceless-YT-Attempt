"""EP91: a small school at the edge of the forest, a teacher with lovely manners, and what is behind her.
x = 0: the classroom (x -3.2..3.2, y 0..7; the blackboard on the wall y = 7, three windows in the wall x = -3.2, the door in the wall x = 3.2, a glass cabinet in the corner beside the board);
x = 1000: inside her: a hollow tree with little chairs (the way in at y = -2.2, we look toward +Y); x = 2000: the forest where my grandma worked. Metres.
Moss green belongs to the forest: her dress, and whatever she has touched."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import car as K
import detail as D
import eire as E
import fuente as FU
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import murmur as MU
import ruban as RU
import salar as SA
import sculpt as SO
import station as Q
import umi as U
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
HX, FX = 1000.0, 2000.0
RY, RH = 7.0, 3.05                                              # how deep the room is, how high
WINS = ((1.10, 2.30), (3.00, 4.20), (4.90, 6.10))               # the windows, along y
CAB = (1.62, 2.62, 6.56)                                        # the cabinet: x0, x1, the plane of its glass
DOOR = (4.55, 5.45, 2.06)                                       # the door in the wall x = 3.2
BOARD = (-1.75, 1.15, 0.98, 2.12)                               # the blackboard
SEATS = dict(ann=(-1.45, 4.10), cal=(1.45, 4.10), ben=(-1.45, 2.65), me=(0.0, 2.65), osk=(1.45, 2.65), eve=(-1.45, 1.20), ida=(1.45, 1.20))
SEAT, TOP = 0.365, 0.655                                        # the bench, the desk


def setmats(m):
    return m


def chalkmat(name, col=(0.80, 0.80, 0.74), rough=True, axis=0):
    """Something written: only what lies left of the pen can be seen. Returns the material and the socket for where the pen is (object coordinates)."""
    m, nt, p, tc, ln, new = BA._mat(name)
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = 0.95
    p.inputs["Emission Color"].default_value = (*col, 1)
    p.inputs["Emission Strength"].default_value = 0.10 if rough else 0.0
    sp = new("ShaderNodeSeparateXYZ")
    ln(tc.outputs["Object"], sp.inputs[0])
    lt = new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    ln(sp.outputs[axis], lt.inputs[0])
    lt.inputs[1].default_value = 99.0
    out = lt.outputs[0]
    if rough:                                                   # chalk leaves gaps
        n = new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 150.0
        ln(tc.outputs["Object"], n.inputs["Vector"])
        r = new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.36, 0.50
        ln(n.outputs["Fac" if "Fac" in n.outputs else 0], r.inputs["Value"])
        q = new("ShaderNodeMath")
        q.operation = "MULTIPLY"
        ln(out, q.inputs[0]), ln(r.outputs[0], q.inputs[1])
        out = q.outputs[0]
    ln(out, p.inputs["Alpha"])
    return m, lt.inputs[1]


def barkmat(name, a, b, c, glow=None):
    """Old wood that has been open to the weather: grooves along z, moss where it is damp (attribute "mos"), dark where it is deep (attribute "dep")."""
    m, nt, p, tc, ln, new = BA._mat(name)
    mp = new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (38, 38, 4.5)
    ln(tc.outputs["Object"], mp.inputs["Vector"])
    n = new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 1.0, 6.0
    ln(mp.outputs[0], n.inputs["Vector"])
    f = n.outputs["Fac" if "Fac" in n.outputs else 0]
    r = new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = 0.34, 0.66
    e[0].color, e[1].color = (*b, 1), (*a, 1)
    ln(f, r.inputs[0])
    col = r.outputs[0]
    for key, tint in (("mos", c), ("dep", tuple(0.10 * q for q in b))):
        at = new("ShaderNodeAttribute")
        at.attribute_name = key
        x = new("ShaderNodeMix")
        x.data_type = "RGBA"
        ln(at.outputs["Fac"], x.inputs[0]), ln(col, x.inputs[6])
        x.inputs[7].default_value = (*tint, 1)
        col = x.outputs[2]
    ln(col, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.92
    bp = new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.012
    ln(f, bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    if glow:                                                    # and light from further in than there is room for
        at = new("ShaderNodeAttribute")
        at.attribute_name = "dep"
        k = new("ShaderNodeMath")
        k.operation = "MULTIPLY"
        ln(at.outputs["Fac"], k.inputs[0])
        k.inputs[1].default_value = 0.0
        p.inputs["Emission Color"].default_value = (*glow, 1)
        ln(k.outputs[0], p.inputs["Emission Strength"])
        return m, k.inputs[1]
    return m


def mats():
    m = BC.mats()
    n, g = D.mat, Q.gloss
    m["hl_wall"], m["hl_wain"] = n("hl_wall", (0.520, 0.500, 0.400), 0.85, (0.470, 0.450, 0.360), 3, 0.05), g(U._wood("hl_wain", (0.215, 0.265, 0.215), (0.175, 0.220, 0.180), "z", 2.2, 0.08), 0.42, 0.4)
    m["hl_ceil"] = U._wood("hl_ceil", (0.500, 0.470, 0.380), (0.430, 0.400, 0.320), "y", 1.6, 0.10)
    m["hl_floor"] = g(BC.boards("hl_floor", (0.300, 0.175, 0.085), (0.205, 0.112, 0.052), 0.16), 0.40, 0.4)
    m["hl_wood"], m["hl_woodx"], m["hl_woodz"] = (g(U._wood("hl_wood" + a, (0.330, 0.180, 0.078), (0.235, 0.118, 0.048), a, 2.6, 0.08), 0.36, 0.45) for a in "yxz")
    m["hl_frame"] = g(U._wood("hl_frame", (0.560, 0.545, 0.480), (0.500, 0.485, 0.425), "z", 2.4, 0.05), 0.4, 0.4)
    m["hl_board"] = n("hl_board", (0.022, 0.044, 0.036), 0.70, (0.034, 0.060, 0.050), 1.6, 0.02)
    m["hl_chalk"], m["hl_chalkk"] = chalkmat("hl_chalk")
    m["hl_stick"] = n("hl_stick", (0.780, 0.780, 0.730), 0.95)
    m["hl_green"], m["hl_greend"] = n("hl_green", (0.088, 0.150, 0.056), 0.95, (0.066, 0.116, 0.042), 260, 0.30), n("hl_greend", (0.056, 0.098, 0.036), 0.95, (0.044, 0.078, 0.028), 260, 0.30)
    m["hl_knit"] = n("hl_knit", (0.100, 0.170, 0.064), 0.98, (0.070, 0.124, 0.046), 150, 0.8)
    m["hl_cream"], m["hl_creamk"] = n("hl_cream", (0.620, 0.580, 0.470), 0.9, (0.560, 0.520, 0.420), 240, 0.2), n("hl_creamk", (0.560, 0.500, 0.370), 0.98, (0.440, 0.390, 0.280), 150, 0.8)
    m["hl_rust"], m["hl_mus"], m["hl_blue"], m["hl_plum"], m["hl_grey"] = (n("hl_" + k, c, 0.98, tuple(0.70 * v for v in c), 150, 0.8) for k, c in (
        ("rust", (0.400, 0.100, 0.044)), ("mus", (0.500, 0.300, 0.060)), ("blue", (0.090, 0.170, 0.290)), ("plum", (0.250, 0.075, 0.120)), ("grey", (0.270, 0.270, 0.260))))
    m["hl_hair"] = n("hl_hair", (0.440, 0.250, 0.085), 0.5, (0.330, 0.175, 0.055), 90, 0.2)
    m["hl_fair"], m["hl_dark"], m["hl_red"] = n("hl_fair", (0.560, 0.390, 0.180), 0.55, (0.450, 0.300, 0.130), 90, 0.2), n("hl_dark", (0.040, 0.024, 0.014), 0.5, (0.028, 0.016, 0.010), 90, 0.2), n("hl_red", (0.340, 0.120, 0.036), 0.55, (0.240, 0.080, 0.024), 90, 0.2)
    m["hl_iris"] = n("hl_iris", (0.105, 0.190, 0.060), 0.3, (0.060, 0.120, 0.036), 60)
    m["hl_brass"] = BI._metal(n("hl_brass", (0.560, 0.380, 0.130), 0.30, (0.440, 0.290, 0.095), 30), 1.0)
    m["hl_iron"] = BI._metal(n("hl_iron", (0.055, 0.055, 0.055), 0.45, (0.040, 0.040, 0.040), 40, 0.05), 0.7)
    m["hl_enam"], m["hl_enamg"] = g(n("hl_enam", (0.600, 0.590, 0.540), 0.3), 0.2, 0.5), g(n("hl_enamg", (0.110, 0.190, 0.140), 0.3), 0.2, 0.5)
    m["hl_paper"], m["hl_ink"] = n("hl_paper", (0.640, 0.600, 0.480), 0.95, (0.600, 0.560, 0.440), 14), n("hl_ink", (0.030, 0.028, 0.040), 0.9)
    m["hl_black"] = n("hl_black", (0.006, 0.006, 0.006), 0.95)
    m["hl_bark"] = barkmat("hl_bark", (0.200, 0.112, 0.056), (0.078, 0.040, 0.020), (0.100, 0.150, 0.034))
    m["hl_cave"], m["hl_cavek"] = barkmat("hl_cave", (0.170, 0.088, 0.042), (0.060, 0.030, 0.014), (0.085, 0.130, 0.030), (1.0, 0.56, 0.20))
    m["hl_root"] = U._wood("hl_root", (0.250, 0.145, 0.070), (0.130, 0.068, 0.032), "z", 9.0, 0.5)
    m["hl_moss"], m["hl_leaf"], m["hl_leafd"] = n("hl_moss", (0.110, 0.180, 0.034), 1.0, (0.060, 0.106, 0.020), 90, 1.0), n("hl_leaf", (0.175, 0.300, 0.050), 0.6, (0.125, 0.225, 0.036), 30, 0.1), n("hl_leafd", (0.080, 0.130, 0.026), 0.7)
    m["hl_mush"], m["hl_mushw"] = n("hl_mush", (0.420, 0.225, 0.095), 0.6, (0.330, 0.165, 0.066), 60, 0.1), n("hl_mushw", (0.600, 0.520, 0.400), 0.8)
    m["hl_soil"] = n("hl_soil", (0.090, 0.058, 0.032), 1.0, (0.048, 0.030, 0.016), 9, 0.9)
    m["hl_fir"], m["hl_firt"] = n("hl_fir", (0.020, 0.046, 0.024), 0.9, (0.012, 0.030, 0.016), 9, 0.2), U._wood("hl_firt", (0.170, 0.105, 0.066), (0.080, 0.048, 0.030), "z", 5.0, 0.6)
    m["hl_owl"], m["hl_owlw"], m["hl_owle"] = n("hl_owl", (0.200, 0.120, 0.062), 1.0, (0.120, 0.068, 0.034), 60, 0.6), n("hl_owlw", (0.460, 0.380, 0.270), 1.0, (0.360, 0.290, 0.200), 60, 0.5), g(n("hl_owle", (0.640, 0.420, 0.050), 0.2), 0.12, 0.6)
    m["hl_glass"], m["hl_glassk"] = Q.pane("hl_glass", 0.03)
    m["hl_pane"], m["hl_panek"] = Q.pane("hl_pane", 0.05)
    m["hl_lens"] = Q.pane("hl_lens", 0.06)[0]
    m["hl_lamp"], q = V.emit("hl_lamp", (1.0, 0.72, 0.42), 0.0)
    m["hl_lampk"] = q.inputs["Emission Strength"]
    m["hl_hole"], q = V.emit("hl_hole", (0.80, 0.92, 0.55), 0.0)
    m["hl_holek"] = q.inputs["Emission Strength"]
    m["hl_yell"], m["hl_yelld"] = g(n("hl_yell", (0.600, 0.360, 0.030), 0.35), 0.3, 0.5), n("hl_yelld", (0.560, 0.380, 0.230), 0.8)
    m["hl_plaid"] = __import__("tackle").plaid("hl_plaid", (0.330, 0.052, 0.036), (0.070, 0.020, 0.018), (0.520, 0.420, 0.280))
    m["hl_wool"] = n("hl_wool", (0.150, 0.130, 0.100), 0.98, (0.110, 0.095, 0.072), 220, 0.4)
    m["hl_axe"] = BI._metal(n("hl_axe", (0.420, 0.420, 0.420), 0.30, (0.300, 0.300, 0.300), 50, 0.05), 0.9)
    return m


# ---------------------------------------------------------------- an opening in somebody's back
class Hollow:
    """Cuts a leaf-shaped opening into the back of a body and puts an old tree in there. f(a, z): the point on the body (a = pi is the middle of the back, unscaled, own frame);
    zc, hh: the middle and half the height; aw: half the width, as an angle; deep: how far in."""

    def __init__(self, name, m, par, f, zc, hh, aw, deep, key="hl_cave", seed=3, lip=0.012, bits=True):
        self.f, self.zc, self.hh, self.aw = f, zc, hh, aw
        r = random.Random(seed)
        nr, nt = 34, 150
        th = np.linspace(0, 2 * PI, nt, endpoint=False)
        V_, dep, mos = [], [], []
        for j in range(nr):
            q = 1 - j / (nr - 1)
            for t in th:
                w = 1 + 0.045 * S(5 * t + seed) + 0.030 * S(11 * t + 2 * seed)
                P = V3(f(*self.at(q * w if q > 0.5 else q, t)))
                s = (1 - q ** 5) ** 0.45                        # steep walls
                c = V3((P.x * (1 + 0.10 * s), P.y - deep * s * (1 - 0.18 * abs(C(t)) * q), P.z + 0.02 * s * S(t)))
                gr = 0.0045 * S(P.x * 260 + 3 * S(P.z * 14)) * min(1, 4 * s) * q
                V_.append(tuple(c + V3((C(t) * gr, 0.5 * gr, 0)))), dep.append(min(1.0, 1.15 * s ** 1.6)), mos.append(max(0.0, 0.9 - 7 * s) * (0.4 + 0.6 * S(3 * t + 1) ** 2))
        F = [(j * nt + i, j * nt + (i + 1) % nt, (j + 1) * nt + (i + 1) % nt, (j + 1) * nt + i) for j in range(nr - 1) for i in range(nt)]
        self.o = E.solid(name + "_cave", np.array(V_), F, m[key], par)
        for k, v in (("dep", dep), ("mos", mos)):
            self.o.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.array(v, np.float32))
        # the lip: bark that has grown round the edge
        rows, mo = [], []
        N = 220
        for i in range(N + 1):
            t = 2 * PI * i / N
            w = 1 + 0.045 * S(5 * t + seed) + 0.030 * S(11 * t + 2 * seed)
            c, o = V3(f(*self.at(w, t))), V3(f(*self.at(w * 1.10, t)))
            u = (o - c).normalized()
            n = V3((c.x, c.y, 0)).normalized()
            n = (n - u * n.dot(u)).normalized()
            R = lip * (1 + 0.35 * S(7 * t + seed) + 0.30 * S(17 * t) + 0.15 * S(41 * t))
            rows.append([tuple(c + u * (R * 1.25 * C(b)) + n * (R * 0.95 * S(b) + 0.002) * (1 + 0.18 * S(3 * b + 23 * t))) for b in [2 * PI * k / 18 for k in range(18)]])
            mo += [max(0.0, 0.9 * S(2 * t + 0.6 + seed) * (S(b) > -0.2)) for b in [2 * PI * k / 18 for k in range(18)]]
        self.lip = D.loft(name + "_lip", rows, m["hl_bark"], par, cap=False)
        a = self.lip.data.attributes.new("mos", "FLOAT", "POINT")
        q = np.zeros(len(self.lip.data.vertices), np.float32)
        q[:min(len(q), len(mo))] = mo[:len(q)]
        a.data.foreach_set("value", q)
        self.bits = []
        if bits:
            for t, k in ((-0.95, 1.0), (-0.70, 0.72), (-1.16, 0.60), (2.55, 0.62), (2.80, 0.46)):     # small mushrooms on the edge
                c = V3(f(*self.at(1.03, t)))
                n = V3((c.x, c.y, 0)).normalized()
                e = H.empty(name + "_mu", par)
                e.matrix_local = tr(c + n * 0.004) @ (n * 0.75 + V3((0, 0, 0.75))).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(k, 4)
                self.bits += [lathe(name + "_mst", [(0.0042, 0.0), (0.0032, 0.010), (0.0036, 0.022)], m["hl_mushw"], e, (0, 0, 0), 14, False),
                              lathe(name + "_mca", [(0.0036, 0.018), (0.0120, 0.0185), (0.0145, 0.0205), (0.0125, 0.0265), (0.0070, 0.0305), (0.0001, 0.0320)], m["hl_mush"], e, (0, 0, 0), 26, False)]
            sp = []
            for _ in range(130):                                # moss
                t = r.gauss(-0.9, 0.45) if r.random() < 0.6 else r.gauss(2.5, 0.35)
                c = V3(f(*self.at(1.02 + 0.10 * r.random(), t)))
                sp.append((c.x, c.y, c.z, r.uniform(0.6, 1.3), r.uniform(0, 6.28), 0.0))
            mo_ = D.tuft(np.random.default_rng(seed), m["hl_moss"], 16, 0.014, 0.9)
            q = D.merged(name + "_moss", mo_, sp)
            q.parent = par
            self.bits.append(q)

    def at(self, q, t):
        """q: 1 on the edge, 0 in the middle; t: round the opening (0 = her left ... pi/2 = up). Returns (a, z)."""
        s = q * S(t)
        w = self.aw * max(0.0, 1 - abs(s) ** 2.2) ** 0.62 if abs(s) < 1 else 0.0
        c_ = max(1e-6, math.sqrt(max(0.0, 1 - s * s)))
        return PI + w * max(-1.12, min(1.12, q * C(t) / c_)), self.zc + self.hh * s

    def inside(self, a, z, k=0.97):
        s = (z - self.zc) / self.hh
        if abs(s) >= 1:
            return False
        return abs((a - PI + PI) % (2 * PI) - PI) < k * self.aw * (1 - abs(s) ** 2.2) ** 0.62


def shell(name, f, zs, m, par, hol=None, n=200, thick=0.006, zlow=None):
    """A piece of clothing: rings of f(a, z), with the opening left out."""
    A_ = 2 * PI * np.arange(n) / n
    v = [tuple(f(a, z)) for z in zs for a in A_]
    F = []
    for j in range(len(zs) - 1):
        zm = 0.5 * (zs[j] + zs[j + 1])
        for i in range(n):
            if hol and hol.inside(A_[i] + PI / n, zm):
                continue
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o = E.solid(name, np.array(v), F, m, par)
    if thick:
        o.modifiers.new("t", "SOLIDIFY").thickness = thick
    return o


# ---------------------------------------------------------------- the teacher
BUST = ((1.306, 0.060, 0.054), (1.290, 0.092, 0.076), (1.262, 0.134, 0.094), (1.215, 0.160, 0.110), (1.150, 0.164, 0.122), (1.080, 0.156, 0.124), (1.010, 0.140, 0.112), (0.965, 0.134, 0.106), (0.910, 0.146, 0.116), (0.860, 0.160, 0.128), (0.800, 0.172, 0.140))
SKIRT = ((0.965, 0.137, 0.109), (0.910, 0.150, 0.120), (0.840, 0.172, 0.142), (0.720, 0.200, 0.172), (0.560, 0.226, 0.202), (0.400, 0.252, 0.230), (0.240, 0.274, 0.254))
HEM = 0.24


def _ell(tab, a, z, fold=0.0):
    t = np.array(tab[::-1])
    w, d = (VI.K_PCHIP(t[:, 0], min(max(z, t[0, 0]), t[-1, 0]), t[:, i]) for i in (1, 2))
    q = 1 + fold * min(1.0, max(0.0, (0.90 - z) / 0.55)) * (0.65 * C(11 * a + 0.7 * S(2 * a)) + 0.35 * C(17 * a + 1.3))
    return V3((w * S(a) * q, 0.004 - d * C(a) * q, z))


class HeadT(FU.MomHead):
    """Long hair the colour of honey, laid round the head in a braid."""

    def _hair(self, r, m, grey):
        super()._hair(r, m, grey)
        nm = self.tail.name
        self.hair = [o for o in self.hair if o is not self.tail]
        bpy.data.objects.remove(bpy.data.objects[nm])
        self.tail = None

    def crown(self, m, key):
        """The braid: three strands over the top of the head from ear to ear, and a knot at the neck."""
        out = []
        n = 260
        for k in range(3):
            P = []
            for i in range(n):
                u = i / (n - 1)
                b = PI * (0.02 + 0.96 * u)                      # over the head, from the right ear to the left
                ph = u * 2 * PI * 8.5 + 2 * PI * k / 3
                fw = 0.40 + 0.085 * S(ph)                       # how far back from the hairline
                d = V3((C(b), -0.30 + 0.85 * fw * 0.9, max(-0.18, S(b) * 1.02 - 0.10))).normalized()
                P.append(V3(self.on(tuple(d), 0.011 + 0.0065 * S(2 * ph))))
            out += self._strand(P, 0.0088, m[key], n, 5 + k)
        c = V3((0, 0.104, -0.062))                              # the knot
        for k in range(3):
            P = []
            for i in range(n):
                u = i / (n - 1)
                R = 0.031 - 0.021 * u
                t, ph = u * 2 * PI * 2.6, u * 2 * PI * 9 + 2 * PI * k / 3
                P.append(c + V3((C(t) * (R + 0.0055 * S(ph)), 0.004 + 0.020 * u + 0.0050 * S(2 * ph), S(t) * (R + 0.0055 * S(ph)))))
            out += self._strand(P, 0.0080, m[key], n, 9 + k)
        self.hair = [*self.hair, *out]
        return out

    def _strand(self, P, r0, mt, n, seed):
        rr = np.random.default_rng(seed)
        P = np.array([tuple(p) for p in P])
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        N = P - P.mean(0)
        N -= (N * T).sum(1)[:, None] * T
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        B_ = np.cross(T, N)
        m_ = 170
        a, w = rr.uniform(0, 2 * PI, m_), np.sqrt(rr.uniform(0.15, 1.0, m_))
        g = np.interp(np.linspace(0, 1, n), (0, 0.03, 0.97, 1), (0.3, 1, 1, 0.3)) * r0
        tw = np.linspace(0, 9.0, n)
        L = P[None] + (np.cos(a[:, None] + tw[None]) * w[:, None] * g[None])[..., None] * N[None] + (np.sin(a[:, None] + tw[None]) * w[:, None] * g[None])[..., None] * B_[None]
        core = D.tube("hl_brcore", [V3(p) for p in P[::4]], r0 * 0.72, mt, self.head)
        return [E.ribbons("hl_braid", L, 0.0010 * np.ones(n), mt, self.head), core]


class Fru:
    """Our teacher. Lovely from the front.
    pose(M, face, drop=..., hands=..., hint=..., nod, turn ...): as every grown-up. sink: how far she goes down on her heels (the dress settles on the floor).
    tail(k, swing, up): k 0 it is not there .. 1 it lies on the floor; up: 0 on the floor, 1 raised beside her like a cat's."""

    def __init__(self, m):
        self.m = m
        f = {k: v for k, v in FU.mats().items() if k.startswith("fu_") or k not in m}
        f.update(m)
        self.sk = f["hl_skin"] = RU.skin("hl_skin", (0.560, 0.390, 0.300), (0.470, 0.215, 0.165), (0.270, 0.150, 0.105), 0.05) if False else m["bz_sk3"]
        real = FU.MomHead
        FU.MomHead = HeadT
        try:
            p = self.p = FU.Mama(dict(f, fu_wool=m["hl_green"], fu_skin=m["bz_sk3"], fu_hand=m["bz_hd3"], fu_nail=m["bz_nl"], fu_hair=m["hl_hair"], fu_iris=m["hl_iris"], fu_jeand=m["hl_black"], fu_bark=m["hl_iron"]))
        finally:
            FU.MomHead = real
        g = self.g = p.g
        gone = [o.name for o in fam(g.root) if o.type != "EMPTY" and not o.name.startswith("mom_sh")]
        self.gone = gone
        for nm in gone:
            if nm in bpy.data.objects:
                bpy.data.objects.remove(bpy.data.objects[nm])
        p.h.crown(m, "hl_hair")
        R = g.root
        fb = lambda a, z: _ell(BUST, a, z)    # noqa: E731
        both = lambda a, z: _ell(BUST, a, z) if z > 0.93 else _ell(SKIRT, a, z).lerp(_ell(BUST, a, z), max(0.0, (z - 0.90) / 0.03) if z > 0.90 else 0.0)    # noqa: E731
        self.hol = Hollow("hl_t", m, R, lambda a, z: both(a, z) * 1.0, 0.985, 0.275, 1.02, 0.185)
        self.bust = shell("hl_bust", fb, np.linspace(1.306, 0.86, 120), m["hl_green"], R, self.hol)
        self.zs = np.linspace(0.965, HEM, 100)
        self.skirt = shell("hl_skirt", lambda a, z: _ell(SKIRT, a, z, 0.055), self.zs, m["hl_green"], R, self.hol)
        v = np.empty(len(self.skirt.data.vertices) * 3, np.float32)
        self.skirt.data.vertices.foreach_get("co", v)
        self.sv = v.reshape(-1, 3).astype(float)
        P = D.bez([_ell(BUST, a, 0.962) * 1.0 for a in np.linspace(0.0, PI - 1.10, 12)], 40)
        for s in (-1, 1):                                       # a belt that ends where she does
            D.tube("hl_belt", [V3((s * q.x * 1.035, q.y * 1.035, q.z)) for q in P], 0.0095, m["hl_greend"], R)
        self._trim(m, R)
        self.t = Tail(m)
        self.hide()

    def _trim(self, m, R):
        f = lambda a, z, k=1.0: V3(_ell(BUST, a, z)) + V3((S(a), -C(a), 0)) * 0.004 * k    # noqa: E731
        for s in (-1, 1):                                       # a white collar with round ends
            def leaf(u, v, s=s):
                a = 0.06 + 2.10 * u
                z0, z1 = 1.318, 1.262 - 0.012 * np.sin(PI * u) + 0.050 * np.clip((u - 0.80) / 0.2, 0, 1) ** 2 + 0.030 * np.clip((0.10 - u) / 0.10, 0, 1) ** 2
                z = z0 + (z1 - z0) * v
                w, d = np.interp(z, [q[0] for q in BUST[::-1]], [q[1] for q in BUST[::-1]]), np.interp(z, [q[0] for q in BUST[::-1]], [q[2] for q in BUST[::-1]])
                o = 0.007 + 0.006 * np.sin(PI * v * 0.8)
                return s * (w + o) * np.sin(a), 0.004 - (d + o) * np.cos(a), z
            K.sheet("hl_collar", leaf, 60, 16, m["hl_cream"], R, 0.003)
        lathe("hl_neckb", [(0.060, 1.300), (0.063, 1.304), (0.063, 1.322), (0.059, 1.326)], m["hl_cream"], R, (0, 0.004, 0), 60, False)
        for i in range(8):                                      # buttons, all in front
            q = SA.BY_ball("hl_but", 0.0078, m["hl_brass"], R, 18, 12)
            q.location, q.scale = f(0.0, 1.235 - 0.036 * i, 1.6), (1, 0.5, 1)
        e = H.empty("hl_cone", R)                               # a brooch: a small fir cone
        e.matrix_local = tr(f(-0.62, 1.205, 2.2)) @ rot(-0.62, 4, "Z") @ rot(0.25, 4, "Y")
        for i in range(26):
            u = i / 25
            a, r = i * 2.4, 0.0092 * S(PI * (0.16 + 0.80 * u)) ** 0.7
            q = SA.BY_ball("hl_sc", 0.0040, m["hl_brass"], e, 10, 7)
            q.location, q.scale = (r * C(a), r * S(a) * 0.6, 0.018 - 0.036 * u), (1, 0.8, 0.7)
        for s in (-1, 1):                                       # cuffs
            fore = self.g.arms[(s + 1) // 2][1]
            lathe("hl_cuff", [(0.0345, -0.222), (0.0385, -0.222), (0.0395, -0.196), (0.0365, -0.190), (0.0335, -0.194)], m["hl_cream"], fore, (0, 0, 0), 36, False)

    @property
    def eye(self):
        return self.p.eye

    def objs(self):
        return self.p.objs() + self.t.o

    def hide(self):
        self.p.hide()
        self.t.set()

    def drape(self, d, k):
        """d: how far she has gone down (her own metres); what has no room left lies on the floor."""
        v = self.sv.copy()
        z, a = v[:, 2], np.arctan2(v[:, 0], -v[:, 1])
        lo = d + 0.014
        ex = np.clip(lo - z, 0, None)
        r = np.hypot(v[:, 0], v[:, 1])
        r2 = r + 0.42 * ex * (1 + 0.16 * np.cos(9 * a + 2)) + 0.020 * np.minimum(1, ex * 8) * np.cos(13 * a + 26 * ex)
        z2 = np.where(ex > 0, lo + 0.022 * np.minimum(1, ex * 7) * (0.5 + 0.5 * np.cos(13 * a + 26 * ex)), z)
        near = np.clip(1 - (z - lo) / 0.20, 0, 1) * min(1.0, d * 5)    # and bellies above it
        r2 = r2 * (1 + 0.10 * near ** 2)
        v[:, 0], v[:, 1], v[:, 2] = v[:, 0] / r * r2, v[:, 1] / r * r2, z2
        self.skirt.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.skirt.data.update()

    def pose(self, M, face=None, sink=0.0, tail=0.0, swing=0.0, up=0.0, glow=0.0, **kw):
        self.p.pose(M, face, drop=sink, **kw)
        self.drape(sink, 1.0)
        self.t.set(self.g.root.matrix_world, tail, swing, up, sink)
        self.m["hl_cavek"].default_value = glow
        return self.p.eye


class Tail:
    """A cow's tail: a rope with a brush at the end. In her own frame."""

    def __init__(self, m):
        self.rope = VI.Tube("hl_tail", m["hl_hair"], 60, 14)
        r = np.random.default_rng(4)
        self.n, self.k = 1100, 12
        self.a, self.w, self.ln = r.uniform(0, 2 * PI, self.n), np.sqrt(r.random(self.n)), r.uniform(0.75, 1.10, self.n)
        self.at0 = r.uniform(0.0, 0.32, self.n)
        self.br = E.ribbons("hl_brush", np.zeros((self.n, self.k, 3)) + np.linspace(0, 0.1, self.k)[None, :, None], 0.0016 * np.interp(np.linspace(0, 1, self.k), (0, 0.8, 1), (1, 1, 0.3)), m["hl_hair"], None)
        self.nv = len(self.br.data.vertices)
        self.o = [self.rope.o, self.br]
        self.set()

    def set(self, M=None, k=0.0, swing=0.0, up=0.0, sink=0.0):
        on = M is not None and k > 0.02
        show(self.o, on)
        if not on:
            return
        a = 0.95 + 0.30 * swing                                 # which way it comes out: 0 = to her left (+X)
        out = lambda r, z, da=0.0: V3((r * S(a + da) * 1.0, 0.02 - r * C(a + da) * 0.62, z + sink))    # noqa: E731
        L = [V3((0.02, 0.10, 0.56 + sink)), out(0.12, 0.36), out(0.27, 0.115), out(0.385, 0.040), out(0.475, 0.055, 0.12), out(0.545, 0.120, 0.20)]
        H_ = [V3((0.02, 0.10, 0.56 + sink)), out(0.12, 0.36), out(0.29, 0.150), out(0.415, 0.230), out(0.470, 0.470, 0.06), out(0.430, 0.690, 0.10)]
        P = [p.lerp(q, up) for p, q in zip(L, H_)]
        c = D.bez(P, 80)
        e = max(6, int(round(80 * (0.18 + 0.82 * k))))
        c = c[:e + 1]
        W = [M @ q for q in c]
        self.rope.set([W[int(i)] for i in np.linspace(0, e, 9)], (0.0150, 0.0135, 0.0120, 0.0108, 0.0098, 0.0092), None, None, 0.02)
        # the brush goes on where the rope ends
        t = (W[-1] - W[-4]).normalized()
        g_ = V3((0, 0, -1))
        side = t.cross(g_)
        side = side.normalized() if side.length > 0.05 else V3((1, 0, 0))
        b = t.cross(side).normalized()
        u = np.linspace(0, 1, self.k)
        ln = 0.215 * self.ln[:, None]
        rad = self.w[:, None] * 0.030 * np.interp(u, (0, 0.12, 0.45, 0.85, 1.0), (0.25, 0.6, 1.0, 0.75, 0.30))[None]
        s_ = (u[None] - self.at0[:, None]) * ln
        X = np.array(W[-1])[None, None] + s_[..., None] * np.array(t) + (rad * np.cos(self.a)[:, None])[..., None] * np.array(side) + (rad * np.sin(self.a)[:, None])[..., None] * np.array(b)
        X[..., 2] -= 0.35 * np.clip(s_, 0, None) ** 2 * (4.0 - 2.4 * up)
        X[..., 2] = np.maximum(X[..., 2], M[2][3] + 0.006 + sink * 0.0)
        me = self.br.data                                       # a ribbon is two rows of points
        co = np.empty(self.nv * 3, np.float32)
        me.vertices.foreach_get("co", co)
        self._write(X)

    def _write(self, X):
        nm = self.br.name
        n, k, _ = X.shape
        T = np.gradient(X, axis=1)
        T /= np.linalg.norm(T, axis=2)[..., None] + 1e-9
        W = np.cross(T, np.array((0.35, -0.90, 0.25)))
        W /= np.linalg.norm(W, axis=2)[..., None] + 1e-9
        w = 0.0016 * np.interp(np.linspace(0, 1, k), (0, 0.8, 1), (1, 1, 0.3))[None, :, None]
        v = np.stack([X - W * w, X + W * w], 2).reshape(-1, 3)
        if len(v) != self.nv:                                   # another layout than expected: build it once, our own way
            F = [((i * k + j) * 2, (i * k + j) * 2 + 1, (i * k + j + 1) * 2 + 1, (i * k + j + 1) * 2) for i in range(n) for j in range(k - 1)]
            mt = self.br.data.materials[0]
            bpy.data.objects.remove(self.br)
            self.br = E.solid(nm, v, F, mt, None)
            self.nv = len(v)
            self.o = [self.rope.o, self.br]
        else:
            self.br.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
            self.br.data.update()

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
import soot as SO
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
SEATS = dict(ann=(-1.45, 4.10), cal=(1.45, 4.10), ida=(-1.45, 2.65), me=(0.0, 2.65), osk=(1.45, 2.65))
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
    for key, tint in (("mos", c), ("dep", tuple(0.38 * q for q in b))):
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
        gv = new("ShaderNodeMapRange")                          # the grooves stay dark
        ln(f, gv.inputs["Value"])
        for key, val in (("From Min", 0.36), ("From Max", 0.66), ("To Min", 0.10), ("To Max", 1.30)):
            gv.inputs[key].default_value = val
        sq = new("ShaderNodeMath")
        sq.operation = "MULTIPLY"
        ln(at.outputs["Fac"], sq.inputs[0]), ln(gv.outputs["Result"], sq.inputs[1])
        ln(sq.outputs[0], k.inputs[0])
        k.inputs[1].default_value = 0.0
        p.inputs["Emission Color"].default_value = (*glow, 1)
        ln(k.outputs[0], p.inputs["Emission Strength"])
        return m, k.inputs[1]
    return m


def mats():
    m = BC.mats()
    n, g = D.mat, Q.gloss
    m["hl_wall"], m["hl_wain"] = n("hl_wall", (0.520, 0.500, 0.400), 0.85, (0.470, 0.450, 0.360), 3, 0.05), g(U._wood("hl_wain", (0.215, 0.265, 0.215), (0.175, 0.220, 0.180), "z", 2.2, 0.08), 0.42, 0.4)
    m["hl_ceil"] = U._wood("hl_ceil", (0.500, 0.470, 0.380), (0.430, 0.400, 0.320), "y", 1.6, 0.03)
    m["hl_floor"] = g(BC.boards("hl_floor", (0.300, 0.175, 0.085), (0.205, 0.112, 0.052), 0.16), 0.40, 0.4)
    m["hl_wood"], m["hl_woodx"], m["hl_woodz"] = (g(U._wood("hl_wood" + a, (0.330, 0.180, 0.078), (0.235, 0.118, 0.048), a, 2.6, 0.08), 0.36, 0.45) for a in "yxz")
    m["hl_frame"] = g(U._wood("hl_frame", (0.560, 0.545, 0.480), (0.500, 0.485, 0.425), "z", 2.4, 0.05), 0.4, 0.4)
    m["hl_board"] = n("hl_board", (0.022, 0.044, 0.036), 0.70, (0.034, 0.060, 0.050), 1.6, 0.02)
    m["hl_chalk"], m["hl_chalkk"] = chalkmat("hl_chalk")
    m["hl_stick"] = n("hl_stick", (0.780, 0.780, 0.730), 0.95)
    m["hl_green"], m["hl_greend"] = n("hl_green", (0.092, 0.128, 0.050), 0.95, (0.066, 0.098, 0.038), 260, 0.30), n("hl_greend", (0.058, 0.084, 0.034), 0.95, (0.046, 0.066, 0.027), 260, 0.30)
    m["hl_knit"] = n("hl_knit", (0.104, 0.146, 0.058), 0.98, (0.072, 0.106, 0.042), 150, 0.8)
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
    return extramats(m)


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
        """Combed back from the forehead and the temples into the knot at the neck."""
        nA, nE = 96, 56                                         # the skin once, as a table
        A_, E_ = np.linspace(-PI, PI, nA), np.linspace(-1.05, 1.5, nE)
        G_ = np.array([[self.on((S(a) * C(e), -C(a) * C(e), S(e))) for e in E_] for a in A_])
        o_ = np.array(RU.SKULL)                                 # below the ears the ray meets the neck and the shoulders: no hair out there
        q_ = np.linalg.norm(G_ - o_, axis=2)
        G_ = o_ + (G_ - o_) * (np.minimum(q_, 0.112) / q_)[..., None]

        def skin(d):
            a, e = np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1))
            x, y = np.clip((a + PI) / (2 * PI) * (nA - 1), 0, nA - 1.001), np.clip((e + 1.05) / 2.55 * (nE - 1), 0, nE - 1.001)
            i, j = x.astype(int), y.astype(int)
            u, v = (x - i)[..., None], (y - j)[..., None]
            return (G_[i, j] * (1 - u) + G_[i + 1, j] * u) * (1 - v) + (G_[i, j + 1] * (1 - u) + G_[i + 1, j + 1] * u) * v
        line = lambda a: np.interp(np.abs(a), (0, 0.45, 0.85, 1.10, 1.28, 1.42, 1.60, 1.85, 2.2, 2.7, PI), (0.66, 0.65, 0.56, 0.36, 0.08, -0.08, 0.02, -0.26, -0.50, -0.62, -0.64))    # noqa: E731  the hairline
        n, st = 9000, 26
        a = np.concatenate([r.uniform(-1.75, 1.75, 6400), r.uniform(-PI, PI, n - 6400)])
        e = line(a) + np.concatenate([np.abs(r.normal(size=6400)) * 0.030, r.random(n - 6400) ** 1.2 * 0.95])
        d0 = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1)
        k_ = np.array((0.0, 0.905, -0.425))
        d1 = np.stack([0.17 * r.normal(size=n), 0.905 + 0 * a, np.maximum(-0.34, -0.30 + 0.12 * r.normal(size=n)) - 0.26 * np.clip((np.abs(a) - 0.9) / 0.5, 0, 1)], 1)
        d1 /= np.linalg.norm(d1, axis=1)[:, None]
        om = np.arccos(np.clip((d0 * d1).sum(1), -0.999, 0.999))[:, None]
        w = np.linspace(0, 1, st)[None]
        D_ = ((np.sin((1 - w) * om) / np.sin(om))[..., None] * d0[:, None] + (np.sin(w * om) / np.sin(om))[..., None] * d1[:, None])
        side = np.clip(1 - np.abs(np.abs(a) - 1.25) / 0.6, 0, 1)[:, None]
        D_[..., 2] += 0.16 * side * np.sin(PI * w) ** 1.2       # over the ears, not through them
        D_ /= np.linalg.norm(D_, axis=2)[..., None]
        h = r.random(n)[:, None]
        back = np.clip(om / 1.6, 0.25, 1)
        lift = 0.0014 + (0.0075 + 0.0060 * h) * np.sin(PI * np.clip(w * 0.93 + 0.05, 0, 1)) ** 0.75 * back + 0.0016 * np.sin(7 * w + 9 * a[:, None]) * np.sin(PI * w)
        P = skin(D_) + D_ * lift[..., None]
        o = E.ribbons(self.name + "_swept", P, 0.0011 * np.interp(np.linspace(0, 1, st), (0, 0.06, 0.9, 1), (0.35, 1, 1, 0.8)), m, self.head)
        cap, F = [], []                                         # and what lies under them
        ca = np.linspace(-PI, PI, 120)
        for i in range(120):
            e0 = float(line(ca[i])) + 0.030
            for j in range(26):
                q = e0 + (PI / 2 - 0.002 - e0) * j / 25
                d = np.array((S(ca[i]) * C(q), -C(ca[i]) * C(q), S(q)))
                cap.append(skin(d[None])[0] + d * (0.0003 + 0.0048 * min(1, j / 5)))
        for i in range(119):
            for j in range(25):
                F.append((i * 26 + j, (i + 1) * 26 + j, (i + 1) * 26 + j + 1, i * 26 + j + 1))
        u = E.solid(self.name + "_hcap", np.array(cap), F, m, self.head)
        L = []                                                  # a few that always get away
        for _ in range(8 if grey else 46):
            s_, t = r.choice((-1, 1)), np.linspace(0, 1, 14)
            q0 = np.array(self.on((s_ * S(1.24 + 0.10 * r.random()), -C(1.24), 0.10 + 0.22 * r.random()), 0.002))
            c = r.uniform(0.7, 1.25)
            L.append(q0 + np.stack([s_ * (0.010 * np.sin(2.2 * t) * c + 0.004 * t), -0.006 * np.sin(PI * t) * c, -0.072 * t * c], 1) + 0.0012 * r.normal(size=3))
        z = E.ribbons(self.name + "_loose", np.array(L), 0.0006 * np.interp(np.linspace(0, 1, 14), (0, 0.8, 1), (1, 1, 0.2)), m, self.head)
        self.hair, self.bun, self.tail = [o, u, z], None, None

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


def _kind(v):
    """Rounder cheeks, a softer chin, a fuller mouth."""
    for s in (-1, 1):
        v = SO.bump(v, (s * 0.044, -0.056, -0.044), (s * 0.0075, -0.0050, 0.0030), 0.030)
        v = SO.bump(v, (s * 0.036, -0.040, -0.090), (-s * 0.0060, -0.0010, 0.0030), 0.028)
    v = SO.bump(v, (0, -0.084, -0.104), (0, 0.0030, 0.0050), 0.024)
    return SO.bump(v, (0, -0.098, -0.056), (0, -0.0022, 0.0), 0.014)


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
        FU.MomHead = lambda *a, **k: SO.warped(_kind, HeadT, *a, **k)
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
                o = 0.0115 + 0.006 * np.sin(PI * v * 0.8)
                q = np.array([tuple(_ell(BUST, float(b), float(c))) for b, c in zip(a.ravel(), z.ravel())]).reshape(a.shape + (3,))
                return s * (q[..., 0] + o * np.sin(a)), q[..., 1] - o * np.cos(a), z
            K.sheet("hl_collar", leaf, 60, 16, m["hl_cream"], R, 0.003)
        lathe("hl_neckb", [(0.062, 1.302), (0.068, 1.305), (0.0665, 1.324), (0.061, 1.328)], m["hl_cream"], R, (0, 0.004, 0), 60, False)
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
        for th, sh, _ in self.g.leg:                            # nobody sees her knees, and they do not come through the dress
            show([o for o in fam(th) if o.type != "EMPTY" and o not in fam(sh)], False)
            show([o for o in fam(sh) if o.type != "EMPTY"], sink < 0.030)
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
        H_ = [V3((0.02, 0.10, 0.56 + sink)), out(0.12, 0.36), out(0.31, 0.150), out(0.450, 0.300), out(0.505, 0.600, 0.04), out(0.455, 0.930, 0.06)]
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


# ---------------------------------------------------------------- the children
JUMP = ((1.300, 0.064, 0.058), (1.286, 0.098, 0.082), (1.256, 0.134, 0.102), (1.205, 0.158, 0.120), (1.120, 0.166, 0.132), (1.000, 0.170, 0.138), (0.880, 0.174, 0.142), (0.780, 0.174, 0.144), (0.735, 0.164, 0.136))


def _kid(m, name, k, skin, hair, style, knit, curls=False, puffs=False, jean="bz_jean"):
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, style, iris, curls or puffs)
    try:
        p = VI._kid(m, name, k, "bz_sk" + skin, "bz_hd" + skin, "bz_nl" + (skin if skin == "2" else ""), "bz_iris", hair, knit, "bz_boot", jean, puffs)
    finally:
        VI.VA.Head = real
    MC.boots(p, m, "bz_boot", 0.160)
    return p


def collar(p, m, key="hl_cream"):
    """The white collar of a shirt over the neck of a jumper."""
    for s in (-1, 1):
        def leaf(u, v, s=s):
            a = 0.10 + 2.55 * u
            z = 1.318 - (0.046 + 0.022 * np.clip((0.35 - u) / 0.35, 0, 1) ** 1.5) * v
            q = np.array([tuple(VI._round(JUMP, float(b), float(c))) for b, c in zip(a.ravel(), z.ravel())]).reshape(a.shape + (3,))
            o = 0.0125 + 0.007 * np.sin(PI * v * 0.8)
            return s * (q[..., 0] + o * np.sin(a)), q[..., 1] - o * np.cos(a), z
        K.sheet(p.nm + "_coll", leaf, 48, 12, m[key], p.g.root, 0.003)
    lathe(p.nm + "_neckb", [(0.060, 1.298), (0.066, 1.302), (0.0645, 1.322), (0.059, 1.325)], m[key], p.g.root, (0, 0.002, 0), 48, False)


def benchlegs(p, m, jean="bz_jean"):
    """Legs that sit: adds p.sit(x, y, turn ...) for a bench of height SEAT; p.stand gives the standing ones back."""
    R, k = p.g.root, p.k
    off = SEAT - 0.632 * k
    up = -off / k
    KN = -0.345
    own = []
    for s in (-1, 1):
        P = [V3((s * 0.078, 0.060, 0.690)), V3((s * 0.084, -0.140, 0.694)), V3((s * 0.088, KN + 0.045, 0.690)), V3((s * 0.088, KN - 0.018, 0.640)), V3((s * 0.086, KN - 0.004, 0.540)), V3((s * 0.084, KN + 0.012, up + 0.075))]
        c = D.bez(P, 60)
        rows = []
        for j, q in enumerate(c):
            d = (c[min(j + 1, 60)] - c[max(j - 1, 0)]).normalized()
            n, u = V3((1, 0, 0)).cross(d).normalized(), j / 60
            r = float(np.interp(u, (0, 0.30, 0.48, 0.58, 0.80, 1), (0.074, 0.068, 0.060, 0.058, 0.054, 0.052)))
            rows.append([tuple(q + V3((1, 0, 0)) * (C(a) * r * (1 + 0.03 * S(3 * a + 20 * u))) + n * (S(a) * r)) for a in [2 * PI * i / 36 for i in range(36)]])
        own.append(D.loft(p.nm + "_lap", rows, m[jean], R))
    own.append(lathe(p.nm + "_seat", [(0.0001, 0.628), (0.100, 0.630), (0.146, 0.655), (0.154, 0.705), (0.146, 0.780), (0.0001, 0.800)], m[jean], R, (0, 0.012, 0), 48, False))
    own[-1].scale = (1.05, 0.90, 1.0)
    trous = [o for lg in p.g.legs for o in fam(lg) if o.type == "MESH" and o.name.startswith("h_jean")]
    rest = [tuple(lg.location) for lg in p.g.legs]
    stand = p.stand

    def sit(x=0, y=0, turn=PI, z=0.0, **kw):
        M = stand(x, y, turn, z=off + z, **kw)
        for lg in p.g.legs:
            lg.rotation_euler, lg.location = (0, 0, 0), (0, KN + 0.012, 0.70 + up - z / k)
        show(own, True), show(trous, False)
        return M

    def up_(*a, **kw):
        for lg, q in zip(p.g.legs, rest):
            lg.location = q
        M = stand(*a, **kw)
        show(own, False), show(trous, True)
        return M
    p.sit, p.stand, p.off = sit, up_, off
    old = p.hide

    def gone():
        old()
        show(own, False)
    p.hide = gone
    return p


def me_(m):
    """Me: Robin, ten, straight fair hair, round glasses, a rust-red jumper."""
    p = _kid(m, "rob", 0.80, "3", "hl_fair", "parted", "hl_rust")
    VI._dress(p, m, "hl_rust", JUMP, "hl_rust", 0.0, 0.0, 0.98)
    collar(p, m)
    GN._glasses(m, p.h.head, "hl_brass")
    for s in (-1, 1):
        q = K.disc("rob_lens", 0.0240, m["hl_lens"], p.h.head, 0, 0.0006, 30)
        q.matrix_local = tr((s * 0.0335, -0.1045, 0.004)) @ rot(s * 0.16, 4, "Z") @ rot(PI / 2, 4, "X")
        q.visible_shadow = False
    return benchlegs(p, m)


def osk_(m):
    """Oskar: ten, dark curls nobody has ever combed, a blue jumper. He has never said thank you in his life."""
    p = _kid(m, "osk", 0.82, "", "hl_dark", "boy", "hl_blue", True)
    VI._dress(p, m, "hl_blue", JUMP, "hl_blue", 0.0, 0.0, 1.0)
    r = np.random.default_rng(5)
    for i in range(16):                                         # freckles
        a, e = r.choice((-1, 1)) * r.uniform(0.10, 0.52), r.uniform(-0.24, -0.02)
        q = SA.BY_ball("osk_fr", r.uniform(0.0010, 0.0017), m["hl_mush"], p.h.head, 8, 6)
        q.location = V3(p.h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0002))
    return benchlegs(p, m)


KIDZ, KIDH, KIDW = 1.000, 0.205, 0.98                           # the opening in a child's back


def neat_(m):
    """Oskar on Monday: combed, parted, a white collar, a jumper the colour of moss."""
    p = _kid(m, "nea", 0.82, "", "hl_dark", "parted", "hl_knit")
    f = lambda a, z: VI._round(JUMP, a, z)    # noqa: E731
    VI._dress(p, m, "hl_knit", JUMP, "hl_knit", 0.0, 0.0, 1.0)
    for o in list(fam(p.g.root)):                               # the jumper again, with a hole in it
        if o.name.startswith("nea_coat"):
            bpy.data.objects.remove(o)
    p.hol = Hollow("hl_n", m, p.g.root, f, KIDZ, KIDH, KIDW, 0.200, key="hl_bark", seed=8, lip=0.0105)
    shell("nea_coat", f, np.linspace(1.300, 0.735, 90), m["hl_knit"], p.g.root, p.hol, 180, 0.008)
    collar(p, m)
    return benchlegs(p, m)


def ann_(m):
    p = _kid(m, "ann", 0.77, "3", "hl_red", "parted", "hl_plum")
    VI._dress(p, m, "hl_plum", JUMP, "hl_plum", 0.0, 0.0, 0.96)
    collar(p, m)
    return benchlegs(p, m)


def cal_(m):
    p = _kid(m, "cal", 0.75, "3", "bz_hair", "boy", "hl_grey")
    VI._dress(p, m, "hl_grey", JUMP, "hl_grey", 0.0, 0.0, 0.98)
    return benchlegs(p, m)


def ida_(m):
    p = _kid(m, "ida", 0.79, "2", "bz_hair2", "boy", "hl_mus", True, True)
    VI._dress(p, m, "hl_mus", JUMP, "hl_mus", 0.0, 0.0, 0.96)
    collar(p, m)
    return benchlegs(p, m)


def sleeve(m, name, s):
    """My arm from my side: rust-red wool."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd3"], nnail=m["bz_nl"], pyj=m["hl_rust"], pyja=m["hl_rust"], band_=m["hl_rust"]), s)


def gran_(m):
    """My grandma: forty years in the forest, short grey hair, a red plaid shirt; her hat is in her hand."""
    p = BA.man(m, "gma", 0.97, (0.440, 0.275, 0.200), "hl_plaid", "hl_wool", "bz_grey", "ladyold", (((0.044, -0.056, -0.044), (0.0060, -0.0040, 0.0020), 0.030), ((-0.044, -0.056, -0.044), (-0.0060, -0.0040, 0.0020), 0.030)), 77)
    BA.nohat(p)
    for o in list(p.h.hair):                                    # her own hair: grey, combed back, one long braid over the shoulder
        bpy.data.objects.remove(o)
    HeadT._hair(p.h, np.random.default_rng(12), m["bz_grey"], 1)
    c = D.bez([V3((0.0, 0.098, -0.050)), V3((0.030, 0.128, -0.100)), V3((0.095, 0.105, -0.165)), V3((0.118, 0.010, -0.180)), V3((0.108, -0.110, -0.225)), V3((0.100, -0.158, -0.330)), V3((0.098, -0.172, -0.470))], 259)
    for k in range(3):
        P = []
        for i, q in enumerate(c):
            t = (c[min(i + 1, 259)] - c[max(i - 1, 0)]).normalized()
            x = t.cross(V3((0.3, -0.9, 0.2))).normalized()
            ph = i / 259 * 2 * PI * 8 + 2 * PI * k / 3
            P.append(q + x * (0.0085 * S(ph)) + t.cross(x) * (0.0055 * S(2 * ph)))
        p.h.hair += HeadT._strand(p.h, P, 0.0086, m["bz_grey"], 260, 3 + k)
    for s in (-1, 1):                                           # braces
        P = [V3((s * 0.082, 0.150, 0.86)), V3((s * 0.092, 0.150, 1.05)), V3((s * 0.106, 0.118, 1.24)), V3((s * 0.112, 0.040, 1.322)), V3((s * 0.112, -0.055, 1.300)), V3((s * 0.106, -0.128, 1.20)), V3((s * 0.100, -0.152, 1.05)), V3((s * 0.098, -0.150, 0.86))]
        __import__("munro").VDstrap("gma_brace", D.bez(P, 44), 0.016, m["hk_dash"] if "hk_dash" in m else m["hl_black"], p.g.root)
    e = p.felt = H.empty("gma_hat")
    GN.felt(e, m, "hl_greend"), GN.band(e, m, "hl_black", 0.0915, 0.006, 0.026)
    old = p.hide

    def gone():
        old()
        e.matrix_world = FAR
    p.hide = gone
    p.hide()
    return p


# ---------------------------------------------------------------- the classroom
def desk(m, par, x, y, name="hl_desk", ink=True):
    """An old school desk, the bench and the table in one piece. The child sits at (x, y) and looks toward +Y."""
    e = H.empty(name, par, (x, y, 0))
    from outback import prism
    for s in (-1, 1):                                           # the two sides
        X = (s * 0.262, s * 0.290)
        prism(name + "_side", [(-0.170, 0.0), (0.660, 0.0), (0.660, 0.045), (0.560, 0.075), (0.560, 0.640), (0.215, 0.592), (0.215, 0.545), (0.400, 0.480), (0.405, 0.140), (0.300, 0.075), (0.110, 0.075), (0.080, 0.300), (0.110, SEAT - 0.022), (-0.150, SEAT - 0.022), (-0.150, 0.075), (-0.170, 0.045)],
              min(X), max(X), m["hl_woodz"], e, 0.006)
        prism(name + "_bp", [(-0.150, SEAT - 0.02), (-0.105, SEAT - 0.02), (-0.128, 0.640), (-0.168, 0.640)], min(X), max(X), m["hl_woodz"], e, 0.006)
    bx(name + "_bench", (0, -0.005, SEAT - 0.012), (0.600, 0.250, 0.024), m["hl_woodx"], e, 0.006)
    q = bx(name + "_rest", (0, -0.140, 0.560), (0.600, 0.022, 0.120), m["hl_woodx"], e, 0.008)
    q.rotation_euler = (-0.10, 0, 0)
    t = H.empty(name + "_top", e, (0, 0.390, TOP - 0.022))
    t.rotation_euler = (0.125, 0, 0)
    bx(name + "_lid", (0, 0, 0), (0.640, 0.420, 0.024), m["hl_woodx"], t, 0.006), bx(name + "_edge", (0, -0.207, 0.014), (0.640, 0.010, 0.014), m["hl_woodx"], t, 0.003)
    bx(name + "_groove", (-0.02, 0.182, 0.0125), (0.300, 0.014, 0.0016), m["hl_black"], t, 0.0)
    bx(name + "_shelf", (0, 0.380, 0.535), (0.525, 0.330, 0.014), m["hl_woodx"], e, 0.003), bx(name + "_front", (0, 0.548, 0.545), (0.525, 0.018, 0.150), m["hl_woodx"], e, 0.003), bx(name + "_bar", (0, 0.480, 0.110), (0.525, 0.040, 0.030), m["hl_woodx"], e, 0.005)
    if ink:
        lathe(name + "_ink", [(0.0001, 0.008), (0.017, 0.008), (0.017, 0.018), (0.024, 0.018), (0.024, 0.0215), (0.020, 0.0230), (0.0150, 0.0230), (0.0140, 0.0120), (0.0001, 0.0110)], m["hl_enam"], t, (0.260, 0.170, 0.0), 30, False)
    return e


def onTop(x, y, u, v, h=0.0):
    """A point on the desk of the child at (x, y): u to the right, v away from the child, from the middle of the lid."""
    a = 0.125
    return V3((x + u, y + 0.390 + v * C(a) - (0.012 + h) * S(a), TOP - 0.022 + v * S(a) + (0.012 + h) * C(a)))


def coat(m, par, y, key, k=1.0, seed=1):
    """A child's coat on a peg in the wall x = 3.2."""
    e = H.empty("hl_coat", par, (3.115, y, 1.30))
    rows = []
    for z, w, d in ((0.0, 0.020, 0.018), (-0.020, 0.070, 0.036), (-0.060, 0.130, 0.050), (-0.160, 0.150, 0.056), (-0.420, 0.170, 0.066), (-0.640, 0.186, 0.074)):
        rows.append([(-d * (C(a) + 0.15) * (1 + 0.16 * abs(z) * S(7 * a + seed)), w * S(a) * (1 + 0.10 * abs(z) * S(5 * a + seed)), z * k) for a in [2 * PI * i / 60 for i in range(60)]])
    D.loft("hl_coatb", rows, m[key], e, cap=False)
    for s in (-1, 1):
        D.loft("hl_coats", [[(-0.012 + r * C(a) * 0.9, s * (0.115 + 0.085 * u) + r * S(a) * 0.8, (-0.050 - 0.420 * u) * k) for a in [2 * PI * i / 24 for i in range(24)]] for u, r in ((0, 0.030), (0.15, 0.045), (0.6, 0.044), (1.0, 0.042))], m[key], e)
    lathe("hl_peg", [(0.012, 0.0), (0.010, 0.050), (0.017, 0.062), (0.016, 0.074), (0.0001, 0.080)], m["hl_woodz"], par, (0, 0, 0), 18, False).matrix_local = tr((3.17, y, 1.335)) @ rot(-PI / 2, 4, "Y") @ rot(-0.25, 4, "Y")
    return e


def cone(m, par, at, k=1.0, turn=0.0, lie=0.0):
    """A fir cone."""
    e = H.empty("hl_fcone", par)
    e.matrix_local = tr(at) @ rot(turn, 4, "Z") @ rot(lie, 4, "X") @ Matrix.Scale(k, 4)
    it = []
    for i in range(90):
        u = i / 89
        a, r = i * 2.39996, 0.024 * S(PI * (0.12 + 0.84 * u)) ** 0.75
        it.append((r * C(a), r * S(a), 0.008 + 0.092 * u, 1.0 - 0.45 * u, a, 0.0))
    me = D.merged("hl_cones", _scale_mesh(m), it)
    me.parent = e
    return e


def _scale_mesh(m):
    n = 9
    v, f = [], []
    for j in range(3):
        for i in range(n):
            a = -1.2 + 2.4 * i / (n - 1)
            r = 0.004 + 0.0055 * j
            v.append((r * C(a), r * S(a), 0.0034 * j - 0.0012 * j * j + 0.0014 * C(a)))
    for j in range(2):
        for i in range(n - 1):
            f.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    me = bpy.data.meshes.new("hl_scale")
    me.from_pydata(v, [], f)
    me.materials.append(m["hl_mush"])
    return me


class Room:
    """The classroom. set(on, lamps); writing(text index, where the chalk is)."""

    def __init__(self, m, sc):
        self.m = m
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("hl_room")
        Q.plane("hl_fl", -3.2, 3.2, 0, RY, 0, m["hl_floor"], par=r), Q.plane("hl_ce", -3.2, 3.2, 0, RY, RH, m["hl_ceil"], par=r, up=-1)
        W, Z = [], []
        T = 0.16
        def seg(y0, y1, z0, z1, wain=True):    # noqa: E306
            W.append((tr((-3.2 - T / 2, (y0 + y1) / 2, (z0 + z1) / 2)), (T, y1 - y0, z1 - z0)))
        ys = [0.0] + [q for w in WINS for q in w] + [RY]
        for a, b in zip(ys[::2], ys[1::2]):                     # between the windows
            seg(a, b, 0.92, 2.42)
        seg(0, RY, 0, 0.92), seg(0, RY, 2.42, RH)
        d0, d1, dz = DOOR
        for y0, y1, z0, z1 in ((0, d0, 0, RH), (d1, RY, 0, RH), (d0, d1, dz, RH)):
            W.append((tr((3.2 + T / 2, (y0 + y1) / 2, (z0 + z1) / 2)), (T, y1 - y0, z1 - z0)))
        W.append((tr((0, -T / 2, RH / 2)), (6.4 + 2 * T, T, RH)))
        BZ.boxes("hl_fwall", [(tr((0, RY + T / 2, RH / 2)), (6.4 + 2 * T, T, RH))], m["hl_wall"], r)
        BZ.boxes("hl_walls", W, m["hl_wall"], r)
        # the wooden lining, up to the window sill
        def lining(name, L, along, at, sgn, holes=()):    # noqa: E306
            x, it, q = 0.0, [], random.Random(int(abs(at) * 10) + len(name))
            while x < L - 0.02:
                w = min(0.125, L - x)
                c = x + w / 2
                if not any(a < c < b for a, b in holes):
                    M = tr((-3.2 + c, at, 0.46)) if along == "x" else tr((at, c, 0.46)) @ rot(PI / 2, 4, "Z")
                    it.append((M @ tr((0, sgn * 0.006 * 0, 0)), (w - 0.004, 0.020 + 0.002 * q.random(), 0.92)))
                x += w
            BZ.boxes(name, it, m["hl_wain"], r)
        lining("hl_wa", 6.4, "x", RY - 0.008, 1), lining("hl_wb", 6.4, "x", 0.008, 1), lining("hl_wc", RY, "y", -3.192, 1), lining("hl_wd", RY, "y", 3.192, 1, ((d0 - 0.06, d1 + 0.06),))
        L = [((0, RY - 0.022, 0.935), (6.4, 0.044, 0.045)), ((0, 0.022, 0.935), (6.4, 0.044, 0.045)), ((3.178, d0 / 2 - 0.04, 0.935), (0.044, d0 - 0.10, 0.045)), ((3.178, (d1 + RY) / 2 + 0.03, 0.935), (0.044, RY - d1 - 0.08, 0.045)),
             ((0, RY - 0.018, 0.06), (6.4, 0.036, 0.12)), ((0, 0.018, 0.06), (6.4, 0.036, 0.12)), ((-3.182, RY / 2, 0.06), (0.036, RY, 0.12)), ((3.182, d0 / 2 - 0.04, 0.06), (0.036, d0 - 0.10, 0.12)), ((3.182, (d1 + RY) / 2 + 0.03, 0.06), (0.036, RY - d1 - 0.08, 0.12))]
        BZ.boxes("hl_frail", [(tr(c), s) for c, s in (L[0], L[4])], m["hl_frame"], r)
        BZ.boxes("hl_rails", [(tr(c), s) for c, s in L[1:4] + L[5:]], m["hl_frame"], r)
        # windows
        F, P_ = [], []
        for y0, y1 in WINS:
            yc, w = (y0 + y1) / 2, y1 - y0
            F += [(tr((-3.19, yc, 0.925)), (0.24, w + 0.14, 0.05)), (tr((-3.21, yc, 2.45)), (0.10, w + 0.14, 0.07))]
            F += [(tr((-3.21, y, 1.68)), (0.10, 0.075, 1.56)) for y in (y0 - 0.005, y1 + 0.005)]
            F += [(tr((-3.25, yc, 1.67)), (0.050, 0.060, 1.50))] + [(tr((-3.25, yc, z)), (0.034, w, 0.034)) for z in (1.42, 1.92)]
            F += [(tr((-3.25, y0 + w * q, 1.67)), (0.030, 0.026, 1.50)) for q in (0.25, 0.75)]
            v = [(-3.268, y0, 0.93), (-3.268, y1, 0.93), (-3.268, y1, 2.43), (-3.268, y0, 2.43)]
            P_.append(E.solid("hl_pane", np.array(v), [(0, 1, 2, 3)], m["hl_pane"], r, False))
        BZ.boxes("hl_winf", F, m["hl_frame"], r)
        for o in P_:
            o.visible_shadow = False
        # the door
        BZ.boxes("hl_doorf", [(tr((3.19, d0 - 0.045, dz / 2)), (0.22, 0.09, dz)), (tr((3.19, d1 + 0.045, dz / 2)), (0.22, 0.09, dz)), (tr((3.19, (d0 + d1) / 2, dz + 0.045)), (0.22, d1 - d0 + 0.18, 0.09))], m["hl_frame"], r)
        e = self.door = H.empty("hl_doorh", r, (3.31, d1, 0))   # it opens outward, the hinge is beside the board
        BZ.boxes("hl_leaf", [(tr((0, -(d1 - d0) / 2, dz / 2)), (0.038, d1 - d0 - 0.008, dz - 0.010))], m["hl_wain"], e)
        BZ.boxes("hl_leafb", [(tr((-0.024, -(d1 - d0) / 2, z)), (0.014, d1 - d0 - 0.20, h)) for z, h in ((0.52, 0.62), (1.42, 0.86))], m["hl_frame"], e)
        q = lathe("hl_knob", [(0.010, 0.0), (0.010, 0.030), (0.024, 0.036), (0.027, 0.048), (0.020, 0.060), (0.0001, 0.064)], m["hl_brass"], e, (0, 0, 0), 24, False)
        q.matrix_local = tr((-0.020, -(d1 - d0) + 0.075, 1.02)) @ rot(-PI / 2, 4, "Y")
        BZ.boxes("hl_dark", [(tr((4.40, 5.0, 1.5)), (0.04, 3.4, 3.2)), (tr((3.85, 3.35, 1.5)), (1.1, 0.04, 3.2)), (tr((3.85, 6.65, 1.5)), (1.1, 0.04, 3.2)), (tr((3.85, 5.0, 3.1)), (1.1, 3.4, 0.04)), (tr((3.85, 5.0, -0.02)), (1.1, 3.4, 0.04))], m["hl_wain"], r)
        n1 = set(bpy.data.objects)
        self._board(m, r), self._cabinet(m, r), self._front(m, r)
        self.front = [o for o in bpy.data.objects if (o not in n1 or o.name.startswith(("hl_fwall", "hl_frail", "hl_wa."))or o.name == "hl_wa") and o.type not in ("LIGHT", "EMPTY")]
        for i, (y, k) in enumerate(((0.55, "hl_plum"), (1.15, "hl_grey"), (1.75, "hl_blue"), (2.35, "hl_mus"), (2.95, "hl_rust"))):
            coat(m, r, y, k, 0.95 + 0.04 * (i % 2), i)
        bx("hl_pegb", (3.186, 1.80, 1.345), (0.028, 3.2, 0.10), m["hl_wood"], r, 0.004)
        self.desks = {k: desk(m, r, *q, name="hl_desk") for k, q in SEATS.items()}
        for x in (-1.15, 1.15):                                 # two enamel lamps
            for y in (2.3, 5.0):
                D.tube("hl_cord", [V3((x, y, RH)), V3((x, y, 2.45))], 0.004, m["hl_black"], r)
                lathe("hl_shade", [(0.020, 2.46), (0.030, 2.44), (0.060, 2.42), (0.160, 2.345), (0.185, 2.320), (0.183, 2.316), (0.155, 2.338), (0.050, 2.408), (0.022, 2.420)], m["hl_enamg"], r, (x, y, 0), 48, False)
                lathe("hl_shin", [(0.182, 2.3165), (0.154, 2.3368), (0.050, 2.4065)], m["hl_enam"], r, (x, y, 0), 48, False)
                lathe("hl_bulb", [(0.0001, 2.330), (0.022, 2.336), (0.030, 2.356), (0.022, 2.385), (0.012, 2.410)], m["hl_lamp"], r, (x, y, 0), 24, False).visible_shadow = False
        self.lamps = []
        for i, (x, y) in enumerate(((-1.15, 2.3), (1.15, 2.3), (-1.15, 5.0), (1.15, 5.0))):
            q = BZ.lamp(f"hl_l{i}", "SPOT", (1.0, 0.76, 0.48), 0.0, 0.10)
            q.location, q.data.spot_size, q.data.spot_blend = (x, y, 2.31), 2.5, 0.6
            self.lamps.append(q)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def _board(self, m, r):
        x0, x1, z0, z1 = BOARD
        xc, zc, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
        bx("hl_bb", (xc, RY - 0.030, zc), (w, 0.028, h), m["hl_board"], r, 0.0)
        BZ.boxes("hl_bf", [(tr((xc, RY - 0.036, z1 + 0.030)), (w + 0.12, 0.050, 0.060)), (tr((xc, RY - 0.060, z0 - 0.028)), (w + 0.12, 0.110, 0.030)), (tr((x0 - 0.030, RY - 0.036, zc)), (0.060, 0.050, h)), (tr((x1 + 0.030, RY - 0.036, zc)), (0.060, 0.050, h))], m["hl_woodx"], r)
        self.words = []
        import car
        F_ = str(car.FONT).rsplit("/", 1)[0] + "/HomemadeApple.ttf"
        import glob
        f = glob.glob(str(car.FONT).rsplit("/", 1)[0] + "/HomemadeApple*")
        self.font = f[0] if f else F_
        o = K.text("hl_good", "Good morning", 0.30, m["hl_chalk"], (-0.42, RY - 0.0455, 1.66), (PI / 2, 0, 0), r, 0.0, self.font)
        self.words.append(o)
        for i, (x, k) in enumerate(((-1.45, 0.050), (-1.36, 0.032), (0.72, 0.045))):     # bits of chalk, a sponge
            q = lathe("hl_bit", [(0.0001, 0.0), (0.0052, 0.0008), (0.0050, k), (0.0001, k + 0.0008)], m["hl_stick"], r, (0, 0, 0), 12, False)
            q.matrix_local = tr((x, RY - 0.085, z0 - 0.0072)) @ rot(0.3 * i, 4, "Z") @ rot(PI / 2, 4, "Y")
        bx("hl_sponge", (0.93, RY - 0.080, z0 + 0.006), (0.130, 0.060, 0.038), m["hl_yelld"], r, 0.010)

    def _cabinet(self, m, r):
        x0, x1, y = CAB
        xc, w = (x0 + x1) / 2, x1 - x0
        H_ = 2.16
        B_ = [(tr((x0 + 0.02, (y + RY) / 2, H_ / 2)), (0.04, RY - y, H_)), (tr((x1 - 0.02, (y + RY) / 2, H_ / 2)), (0.04, RY - y, H_)), (tr((xc, (y + RY) / 2, H_ - 0.02)), (w - 0.082, RY - y, 0.04)), (tr((xc, (y + RY) / 2, 0.14)), (w - 0.082, RY - y - 0.01, 0.28)),
              (tr((xc, RY - 0.030, H_ / 2)), (w - 0.084, 0.02, H_ - 0.05))]
        B_ += [(tr((xc, (y + RY) / 2 + 0.03, z)), (w - 0.084, RY - y - 0.08, 0.020)) for z in (0.72, 1.18, 1.62)]
        BZ.boxes("hl_cab", B_, m["hl_woodz"], r)
        FR = [(tr((x0 + 0.045, y - 0.012, 1.21)), (0.070, 0.026, 1.84)), (tr((x1 - 0.045, y - 0.012, 1.21)), (0.070, 0.026, 1.84)), (tr((xc, y - 0.012, 2.095)), (w - 0.16, 0.0262, 0.070)), (tr((xc, y - 0.012, 0.325)), (w - 0.16, 0.0262, 0.070))]
        BZ.boxes("hl_cabf", FR, m["hl_woodz"], r)
        bx("hl_cabt", (xc, (y + RY) / 2 - 0.01, H_ + 0.022), (w + 0.06, RY - y + 0.04, 0.045), m["hl_woodx"], r, 0.010)
        v = [(x0 + 0.078, y - 0.006, 0.355), (x1 - 0.078, y - 0.006, 0.355), (x1 - 0.078, y - 0.006, 2.062), (x0 + 0.078, y - 0.006, 2.062)]
        self.mirror = E.solid("hl_glassd", np.array(v), [(0, 1, 2, 3)], m["hl_glass"], r, False)
        self.mirror.visible_shadow = False
        q = random.Random(4)
        yb = RY - 0.21
        for i in range(6):                                      # what a forest school keeps
            cone(m, r, (x0 + 0.15 + 0.135 * i, yb + 0.03 * q.uniform(-1, 1), 0.732), q.uniform(0.8, 1.25), q.uniform(0, 6), 0.0)
        for i, (dx, h, k) in enumerate(((0.17, 0.17, "hl_moss"), (0.40, 0.21, "hl_mush"), (0.62, 0.15, "hl_leafd"), (0.82, 0.19, "hl_mushw"))):
            at = (x0 + dx, yb, 1.191)
            lathe("hl_jarf", [(0.0001, 0.004), (0.043, 0.004), (0.044, h * 0.58), (0.0001, h * 0.62)], m[k], r, at, 28, False)
            lathe("hl_jar", [(0.0001, 0.001), (0.047, 0.001), (0.049, 0.010), (0.049, h * 0.86), (0.038, h * 0.95), (0.038, h)], m["hl_lens"], r, at, 32, False).visible_shadow = False
            lathe("hl_jarl", [(0.041, h - 0.006), (0.042, h + 0.016), (0.0001, h + 0.018)], m["hl_brass"], r, at, 28, False)
        for i in range(9):                                      # books
            h = q.uniform(0.20, 0.27)
            bx("hl_book", (x0 + 0.12 + 0.052 * i, yb, 1.632 + h / 2), (0.044, 0.150, h), m[("hl_rust", "hl_greend", "hl_blue", "hl_plum", "hl_grey", "hl_mus")[i % 6]], r, 0.004)
        e = H.empty("hl_nest", r, (x0 + 0.78, yb, 1.632))       # a nest
        L = []
        rr = np.random.default_rng(2)
        for _ in range(420):
            a, R_, z = rr.uniform(0, 2 * PI), 0.066 + 0.016 * rr.normal(), 0.018 + 0.018 * rr.random()
            u = np.linspace(-0.7, 0.7, 7)
            L.append(np.stack([R_ * np.cos(a + u), R_ * np.sin(a + u), z + 0.014 * np.sin(3 * u + a) + 0 * u], 1))
        E.ribbons("hl_nestr", np.array(L), 0.0014 * np.ones(7), m["hl_root"], e)
        lathe("hl_nestb", [(0.0001, 0.006), (0.050, 0.008), (0.072, 0.030)], m["hl_root"], e, (0, 0, 0), 30, False)
        for a in (0.3, 2.4, 4.5):
            o = SA.BY_ball("hl_egg", 0.015, m["hl_enamg"], e, 20, 14)
            o.location, o.scale = (0.022 * C(a), 0.022 * S(a), 0.026), (1, 1, 1.28)

    def _front(self, m, r):
        """Her table in the other corner: a globe, a pile of books, a twig of fir in a glass."""
        x, y = -2.35, 5.72
        BZ.boxes("hl_tt", [(tr((x, y, 0.755)), (1.15, 0.62, 0.032)), (tr((x, y, 0.690)), (1.03, 0.52, 0.10))] + [(tr((x + a, y + b, 0.35)), (0.055, 0.055, 0.70)) for a in (-0.49, 0.49) for b in (-0.23, 0.23)], m["hl_woodx"], r)
        for i, (w, d, h, k) in enumerate(((0.25, 0.18, 0.040, "hl_blue"), (0.23, 0.17, 0.032, "hl_rust"), (0.20, 0.15, 0.036, "hl_mus"))):
            q = bx("hl_bk", (x + 0.32, y - 0.05, 0.771 + sum((0.040, 0.032, 0.036)[:i]) + h / 2), (w, d, h), m[k], r, 0.004)
            q.rotation_euler = (0, 0, 0.18 - 0.25 * i)
        e = H.empty("hl_globe", r, (x - 0.24, y + 0.04, 0.771))
        lathe("hl_gf", [(0.0001, 0.0), (0.085, 0.0), (0.085, 0.010), (0.030, 0.022), (0.012, 0.045), (0.010, 0.085)], m["hl_brass"], e, (0, 0, 0), 40, False)
        g = SA.BY_ball("hl_gb", 0.135, m["hl_sea"] if "hl_sea" in m else m["hl_blue"], e, 48, 32)
        g.location = (0, 0, 0.235)
        rr = np.random.default_rng(9)
        for _ in range(9):                                      # some land, none in particular
            a, b, R_ = rr.uniform(0, 6.28), rr.uniform(-0.8, 1.0), rr.uniform(0.22, 0.5)
            c = V3((C(a) * C(b), S(a) * C(b), S(b)))
            sx = c.cross(V3((0, 0, 1))).normalized()
            sy = c.cross(sx)
            ring = [((c + (sx * C(t) + sy * S(t) * 0.8) * math.tan(R_ * (1 + 0.25 * S(3 * t + a) + 0.15 * S(5 * t)) * u)).normalized() * 0.1362) for u in (0.01, 0.5, 1.0) for t in [2 * PI * i / 30 for i in range(30)]]
            E.solid("hl_land", np.array([tuple(p + V3((0, 0, 0.235))) for p in ring]), [(j * 30 + i, j * 30 + (i + 1) % 30, (j + 1) * 30 + (i + 1) % 30, (j + 1) * 30 + i) for j in range(2) for i in range(30)], m["hl_yelld"], e)
        D.tube("hl_garc", [V3((0.150 * C(a), 0, 0.235 + 0.150 * S(a))) for a in np.linspace(-PI / 2, PI / 2 + 0.2, 26)], 0.004, m["hl_brass"], e)
        lathe("hl_vase", [(0.0001, 0.002), (0.032, 0.002), (0.038, 0.050), (0.030, 0.105), (0.034, 0.120)], m["hl_enamg"], r, (x + 0.02, y + 0.14, 0.771), 30, False)
        f = D.merged("hl_twig", GT.fir_mesh(m["hl_fir"], 5, 9.0), [(0, 0, 0, 0.050, 0.4, 0.16)])
        f.parent, f.location = r, (x + 0.02, y + 0.14, 0.83)

    def set(self, on=True, lamps=0.0, door=0.0, front=True):
        """front: the wall with the blackboard and everything that stands before it."""
        show(self.obs, on)
        if on and not front:
            show(self.front, False)
        for q in self.lamps:
            q.data.energy = 60.0 * lamps if on else 0.0
        self.m["hl_lampk"].default_value = 9.0 * lamps
        self.door.rotation_euler = (0, 0, door)


class Woods:
    """What stands outside our windows: spruce, close together, and mist between them."""

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("hl_out")
        q = random.Random(12)
        sp = []
        while len(sp) < 70:
            x, y = -5.4 - 20 * q.random() ** 1.3, q.uniform(-14, 24)
            if all((x - a) ** 2 + (y - b) ** 2 > 1.7 for a, b, *_ in sp):
                sp.append((x, y, -0.55, q.uniform(9, 15)))
        for k in range(3):
            o = D.merged("hl_firs", GT.fir_mesh(m["hl_firo"], 21 + k, 9.0), [(x, y, z, h / 9.0, q.uniform(0, 6.28), 0.0) for x, y, z, h in sp[k::3]])
            o.parent = r
        for x, y, z, h in sp[:34]:                              # trunks one can see between the branches
            lathe("hl_trk", [(0.17, 0.0), (0.12, 0.6), (0.10, 3.0), (0.07, 7.0)], m["hl_firto"], r, (x, y, z), 12, False)
        g = V.grid("hl_ground", 60, 60, lambda u, v: (-3.5 - 30 * u, -20 + 50 * v, -0.50 + 0.35 * np.sin(5 * u + 7 * v) * u + 0.10 * np.sin(31 * u + 23 * v)), m["hl_lawn"])
        g.parent = r
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, on=True):
        show(self.obs, on)


# ---------------------------------------------------------------- wood that is still alive
class Grow:
    """Something that grows along a line: a root or a twig. set(points, g, r0, leaves): g 0..1 how much of it is there."""

    def __init__(self, m, name, key="hl_root", leaves=0, n=46, k=10, seed=1, size=1.0):
        self.t = VI.Tube(name, m[key], n, k)
        r = random.Random(seed)
        self.lv = []
        for i in range(leaves):
            o = E.solid(name + "_lf", *_leaf(0.034 * size * r.uniform(0.8, 1.2)), m["hl_leaf"], None)
            self.lv.append((o, 0.18 + 0.80 * (i + r.random() * 0.5) / max(1, leaves), r.uniform(0, 6.28)))
        self.o = [self.t.o] + [o for o, *_ in self.lv]
        self.set()

    def set(self, P=None, g=0.0, r0=0.012, tip=0.0022, curl=0.0):
        if P is None or g <= 0.012:
            show(self.o, False)
            return
        c = D.bez([V3(p) for p in P], 120)
        e = max(3, int(round(120 * min(1.0, g))))
        f = g * 120 - int(g * 120)
        Q_ = c[:e + 1]
        if e < 120 and e >= 2:
            Q_ = c[:e] + [c[e - 1].lerp(c[e], f if f > 0.02 else 1.0)]
        k = [Q_[int(round(i))] for i in np.linspace(0, len(Q_) - 1, min(24, len(Q_)))]
        u = np.linspace(0, 1, 8)
        self.t.set(k, [tip + (r0 * (0.35 + 0.65 * min(1, g * 1.4)) - tip) * (1 - q ** 1.4) for q in u], None, None, 0.05, 1.0)
        self.t.o.hide_render = self.t.o.hide_viewport = False
        for o, at, a in self.lv:
            s = float(sm(np.array((g - at) / 0.14)))
            o.hide_render = o.hide_viewport = s < 0.03
            if s >= 0.03:
                i = min(len(c) - 2, int(at * 120))
                p, t = c[i], (c[i + 1] - c[i]).normalized()
                x = t.cross(V3((0.3, 0.2, 0.93))).normalized()
                y = t.cross(x)
                d = (x * C(a) + y * S(a) + t * 0.55).normalized()
                z = d.cross(t).normalized()
                R = Matrix((z, d, z.cross(d))).transposed().to_4x4()
                o.matrix_world = tr(p) @ R @ Matrix.Scale(s, 4)


def _leaf(L):
    """A small leaf along +Y."""
    v, f = [], []
    n, k = 9, 5
    for j in range(n):
        u = j / (n - 1)
        w = 0.30 * L * S(PI * u ** 0.8) ** 0.9 + 0.0004
        for i in range(k):
            x = -1 + 2 * i / (k - 1)
            v.append((x * w, L * u, 0.10 * L * S(PI * u) - 0.10 * L * (1 - abs(x)) * S(PI * u) - 0.10 * L * u * u))
    for j in range(n - 1):
        for i in range(k - 1):
            f.append((j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i))
    return np.array(v), f


class Leaf:
    """One leaf that has come loose. set(M)."""

    def __init__(self, m, L=0.055):
        self.o = E.solid("hl_loose", *_leaf(L), m["hl_leaf"], None)
        self.set()

    def set(self, M=None):
        self.o.matrix_world = M if M is not None else FAR


def coil(P0, wr, ax, r=0.036, turns=1.7, seed=0.0):
    """From a place on the desk up to a wrist and round it. ax: which way the arm runs there."""
    P0, wr, ax = V3(P0), V3(wr), V3(ax).normalized()
    x = ax.cross(V3((0.2, 0.9, 0.1))).normalized()
    y = ax.cross(x)
    d = wr - P0
    out = [P0, P0.lerp(wr, 0.30) + V3((0.040 * S(seed + 1), 0.040 * C(seed), 0)), P0.lerp(wr, 0.62) + V3((0.030 * S(seed + 3), 0.030 * C(2 * seed), 0))]
    for i in range(15):
        a = seed + 2 * PI * turns * i / 14
        out.append(wr + ax * (0.030 - 0.050 * i / 14) * 1.0 + (x * C(a) + y * S(a)) * (r * (1.0 if i else 1.15)))
    return out


class Owl:
    """It lives in there. set(M, blink, yaw): M = where it sits, it looks toward +Y."""

    def __init__(self, m):
        e = self.root = H.empty("hl_owlr")
        b = SA.BY_ball("hl_owlb", 0.034, m["hl_owl"], e, 40, 28)
        b.scale, b.location = (1.0, 0.92, 1.28), (0, 0, 0.036)
        w = SA.BY_ball("hl_owlt", 0.026, m["hl_owlw"], e, 30, 20)
        w.scale, w.location = (0.95, 0.60, 1.25), (0, 0.0165, 0.026)
        h = self.h = H.empty("hl_owlh", e, (0, 0.003, 0.080))
        k = SA.BY_ball("hl_owlk", 0.030, m["hl_owl"], h, 40, 28)
        k.scale = (1.10, 0.95, 0.90)
        self.ey, self.ld = [], []
        for s in (-1, 1):
            d = lathe("hl_owld", [(0.0001, 0.0040), (0.0080, 0.0036), (0.0135, 0.0012), (0.0150, -0.0030)], m["hl_owlw"], h, (0, 0, 0), 30, False)
            d.matrix_local = tr((s * 0.0118, 0.0245, 0.002)) @ rot(-s * 0.28, 4, "Z") @ rot(-PI / 2, 4, "X")
            a = SA.BY_ball("hl_owle", 0.0074, m["hl_owle"], h, 24, 16)
            a.location, a.scale = (s * 0.0122, 0.0262, 0.0026), (1, 0.70, 1)
            q = SA.BY_ball("hl_owlp", 0.0042, m["hl_black"], h, 20, 14)
            q.location, q.scale = (s * 0.0124, 0.0300, 0.0026), (1, 0.45, 1)
            l_ = SA.BY_ball("hl_owll", 0.0082, m["hl_owlw"], h, 24, 16)
            l_.location, l_.scale = (s * 0.0122, 0.0262, 0.0026), (1, 0.78, 1)
            self.ld.append(l_)
            t = lathe("hl_tuft", [(0.0058, 0.0), (0.0040, 0.009), (0.0001, 0.018)], m["hl_owl"], h, (0, 0, 0), 14, False)
            t.matrix_local = tr((s * 0.0195, 0.004, 0.0205)) @ rot(s * 0.45, 4, "Y")
        k = lathe("hl_beak", [(0.0030, 0.0), (0.0024, 0.004), (0.0001, 0.0095)], m["hl_mush"], h, (0, 0, 0), 12, False)
        k.matrix_local = tr((0, 0.0275, -0.0015)) @ rot(-2.5, 4, "X")
        self.o = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, blink=0.0, yaw=0.0):
        self.root.matrix_world = M if M is not None else FAR
        show(self.o, M is not None)
        self.h.rotation_euler = (0, 0, yaw)
        for q in self.ld:
            q.hide_render = q.hide_viewport = M is None or blink < 0.5


# ---------------------------------------------------------------- small things
class Chalk:
    def __init__(self, m):
        self.o = lathe("hl_chst", [(0.0001, -0.030), (0.0054, -0.0292), (0.0058, 0.0), (0.0052, 0.030), (0.0001, 0.0306)], m["hl_stick"], None, (0, 0, 0), 14, False)
        self.set()

    def set(self, M=None):
        self.o.matrix_world = M if M is not None else FAR


class Pencil:
    """Yellow, six sides. Origin at the point, the shaft along +Z. set(M, leaf): leaf 0..1, two small leaves at the other end."""
    L = 0.155

    def __init__(self, m):
        e = self.root = H.empty("hl_pen")
        L, r = self.L, 0.0039
        D.loft("hl_penb", [[(r * C(a), r * S(a), z) for a in [PI * i / 3 for i in range(6)]] for z in (0.018, L)], m["hl_yell"], e, cap=True).data.polygons.foreach_set("use_smooth", [False] * 8)
        lathe("hl_penw", [(0.0009, 0.0035), (r * 0.98, 0.0185)], m["hl_yelld"], e, (0, 0, 0), 18, False), lathe("hl_penl", [(0.0001, 0.0), (0.0010, 0.0038)], m["hl_black"], e, (0, 0, 0), 12, False)
        self.lv = []
        for s, a, k in ((1, 0.55, 1.0), (-1, 0.75, 0.8)):
            o = E.solid("hl_pleaf", *_leaf(0.030), m["hl_leaf"], e)
            self.lv.append((o, tr((0, 0, L - 0.004)) @ rot(s * PI / 2 + 0.3, 4, "Z") @ rot(PI / 2 - a, 4, "X"), k))
        self.o = [q for q in fam(e) if q.type != "EMPTY"]
        self.set()

    def set(self, M=None, leaf=0.0):
        self.root.matrix_world = M if M is not None else FAR
        for o, B_, k in self.lv:
            o.matrix_local = B_ @ Matrix.Scale(max(0.001, leaf * k), 4)
            o.hide_render = o.hide_viewport = M is None or leaf < 0.03


SUMS = ("8 x 7 = 56", "9 x 6 = 54", "7 x 7 = 49")


class Sheet:
    """My arithmetic. set(on, how many sums are written: 0..3)."""

    def __init__(self, m, at, font):
        e = self.root = H.empty("hl_sheet")
        x, y = at
        self.M = tr(onTop(x, y, -0.03, -0.035, 0.0012)) @ rot(0.125, 4, "X") @ rot(0.07, 4, "Z")
        e.matrix_world = self.M
        K.sheet("hl_pap", lambda u, v: ((u - 0.5) * 0.205, (v - 0.5) * 0.265, 0.0010 + 0.004 * np.clip(u - 0.85, 0, 1) ** 2 * 40 * v), 24, 24, m["hl_paper"], e, 0.0004)
        self.k, self.w = [], []
        for i, s in enumerate(SUMS):
            mt, k = chalkmat(f"hl_sum{i}", (0.035, 0.034, 0.045), False)
            o = K.text("hl_sumt", s, 0.066, mt, (0, 0.076 - 0.066 * i, 0.0024), (0, 0, 0), e, 0.0, font)
            bpy.context.view_layer.update()
            self.w.append(o.dimensions.x)
            self.k.append(k)
        self.o = [q for q in fam(e) if q.type != "EMPTY"]

    def tip(self, n):
        """Where the point of the pencil is when n sums are written."""
        i = min(2, int(n))
        u = min(1.0, (n - i) / 0.86)
        w = self.w[i]
        return self.M @ V3((-w / 2 + w * u, 0.076 - 0.066 * i + 0.008 * S(n * 58) * (u < 1), 0.0026 + (0.012 * S(PI * min(1, (n - i - 0.86) / 0.14)) if n - i > 0.86 else 0.0)))

    def set(self, on=True, n=0.0):
        show(self.o, on)
        for i, (k, w) in enumerate(zip(self.k, self.w)):
            u = min(1.0, max(0.0, (n - i) / 0.86))
            k.default_value = -w / 2 + w * u if u < 1 else 9.0


# ---------------------------------------------------------------- inside
IN = V3((HX, 0, 0))
CHAIRS = [(-0.95, 0.62), (-0.32, 0.72), (0.32, 0.72), (0.95, 0.62), (-0.70, -0.30), (0.0, -0.22), (0.70, -0.30)]
EMPTY_ = 5                                                      # which one is empty
GATE = (-2.25, 1.22, 1.16, 0.78)                                # the way in: y, the middle, half its height, half its width


def wall_r(a, z):
    q = 2.30 + 0.09 * np.sin(5 * a + 0.5 * z) + 0.06 * np.sin(11 * a + 1.3) + 0.022 * np.sin(37 * a + 2 * np.sin(2.1 * z)) + 0.012 * np.sin(83 * a + 3 * np.sin(1.7 * z))
    return q * (1.10 - 0.16 * np.clip(z / 5.0, 0, 1) + 0.30 * np.clip(1 - z / 0.55, 0, 1) ** 2 * (0.6 + 0.4 * np.sin(7 * a + 1)))


class Hall:
    """A hollow tree from the inside, bigger than it can be. Everything looks toward +Y, where a small slate stands. set(on, shut): shut 0..1, the way in closes."""

    def __init__(self, m, room):
        self.m = m
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("hl_hall", None, tuple(IN))
        n, z_ = 300, 110
        A_ = np.linspace(-PI, PI, n)
        zs = 5.0 * np.linspace(0, 1, z_) ** 1.15
        v, dep, mos = [], [], []
        yg, zc, hh, hw = GATE
        for z in zs:
            R_ = wall_r(A_, z)
            v += list(zip(R_ * np.sin(A_), -R_ * np.cos(A_), np.full(n, z)))
            dep += [float(np.clip((z - 2.6) / 2.2, 0, 1)) * 0.8] * n
            mos += list(np.clip(0.9 - z / 0.9, 0, 1) * (0.4 + 0.6 * np.sin(6 * A_ + 1) ** 2))
        F = []
        for j in range(z_ - 1):
            for i in range(n - 1):
                a, z = 0.5 * (A_[i] + A_[i + 1]), 0.5 * (zs[j] + zs[j + 1])
                s = (z - zc) / hh
                if abs(s) < 1 and abs(2.3 * a) < hw * 0.97 * (1 - abs(s) ** 2.2) ** 0.62:
                    continue
                F.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
        self.w = E.solid("hl_trunk", np.array(v), F, m["hl_big"], r)
        for k, q in (("dep", dep), ("mos", mos)):
            self.w.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.array(q, np.float32))
        self.rim = E.solid("hl_rim", np.zeros((180 * 20, 3)), [(i * 20 + k, i * 20 + (k + 1) % 20, ((i + 1) % 180) * 20 + (k + 1) % 20, ((i + 1) % 180) * 20 + k) for i in range(180) for k in range(20)], m["hl_big"], r)
        for k, q in (("dep", np.zeros(3600)), ("mos", [max(0.0, 0.9 * S(2 * (2 * PI * i / 180) + 0.6)) for i in range(180) for _ in range(20)])):
            self.rim.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.array(q, np.float32))
        g = V.grid("hl_earth", 90, 90, lambda u, w: ((u - 0.5) * 5.6, (w - 0.5) * 5.6, 0.020 * np.sin(17 * u + 5 * w) * np.sin(13 * w) + 0.012 * np.sin(41 * u) * np.sin(37 * w)), m["hl_soil"])
        g.parent = r
        q = random.Random(6)
        for i in range(13):                                     # roots along the floor
            a = 2 * PI * i / 13 + q.uniform(-0.15, 0.15)
            if abs((a + PI) % (2 * PI) - PI) < 0.35:
                continue
            R0, R1 = 2.5, q.uniform(1.35, 1.75)
            P = [V3((S(a) * R0, -C(a) * R0, 0.42)), V3((S(a) * 2.2, -C(a) * 2.2, 0.16)), V3((S(a + 0.06) * 1.95, -C(a + 0.06) * 1.95, 0.05)), V3((S(a - 0.05) * R1, -C(a - 0.05) * R1, -0.015))]
            c = D.bez(P, 40)
            D.loft("hl_froot", [[tuple(p + V3((C(a) * w * C(b), S(a) * w * C(b), w * S(b)))) for b in [2 * PI * k / 16 for k in range(16)]] for p, w in zip(c, np.interp(np.linspace(0, 1, 41), (0, 0.5, 1), (0.13, 0.075, 0.012)))], m["hl_root"], r)
        self.ch = []
        for i, (x, y) in enumerate(CHAIRS):
            self.ch.append(self._chair(m, r, x, y, 0.10 * x, i == EMPTY_, room.font))
        self._slate(m, r, room.font)
        sp = []
        for _ in range(150):
            a, R_ = q.uniform(-PI, PI), q.uniform(1.75, 2.35)
            if abs(a) > 0.45:
                sp.append((S(a) * R_, -C(a) * R_, 0.0, q.uniform(0.7, 1.6), q.uniform(0, 6.28), 0.0))
        o = D.merged("hl_grass", D.tuft(np.random.default_rng(3), m["hl_moss"], 15, 0.10, 0.6), sp)
        o.parent = r
        for i in range(34):                                     # mushrooms on the walls, like steps
            a, z = q.uniform(-PI, PI), q.uniform(0.35, 2.4)
            if abs(a) < 0.55:
                continue
            R_ = float(wall_r(np.array(a), np.array(z)))
            k = q.uniform(0.5, 1.4)
            e = H.empty("hl_shelfm", r)
            e.matrix_local = tr((S(a) * R_, -C(a) * R_, z)) @ rot(a, 4, "Z")
            D.loft("hl_shelfb", [[(0.085 * k * w * C(b), 0.02 + 0.085 * k * w * (S(b) * 1.0), h * k) for b in [2 * PI * j / 28 for j in range(28)]] for w, h in ((0.75, -0.016), (0.98, -0.006), (1.0, 0.004), (0.86, 0.016), (0.40, 0.026), (0.02, 0.028))], m["hl_mush"], e, cap=True)
        # a knot-hole high up where the day comes in
        lathe("hl_day", [(0.0001, 0.0), (0.34, 0.0), (0.36, 0.02)], m["hl_hole"], r, (0, 0, 0), 40, False).matrix_local = tr((0.35, 1.55, 4.55)) @ rot(2.4, 4, "X")
        Q.plane("hl_lid", -3.2, 3.2, -3.2, 3.2, 5.0, m["hl_black"], par=r, up=-1)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        self.gate(0.0)

    def _chair(self, m, r, x, y, a, mine, font):
        e = H.empty("hl_ch", r)
        e.matrix_local = tr((x, y, 0)) @ rot(a, 4, "Z")
        w = m["hl_woodz"]
        B_ = [(tr((s * 0.135, s2, 0.16 if s2 > 0 else 0.33)), (0.028, 0.028, 0.32 if s2 > 0 else 0.66)) for s in (-1, 1) for s2 in (0.125, -0.140)]
        B_ += [(tr((0, y_, 0.12)), (0.25, 0.016, 0.020)) for y_ in (0.125, -0.140)]
        BZ.boxes("hl_chl", B_, w, e)
        bx("hl_chs", (0, 0, 0.332), (0.310, 0.300, 0.022), m["hl_woodx"], e, 0.008), bx("hl_chb", (0, -0.148, 0.595), (0.300, 0.020, 0.125), m["hl_woodx"], e, 0.010)
        if mine:
            self.name_ = K.text("hl_name", "ROBIN", 0.088, m["hl_stick"], (0, -0.1592, 0.594), (PI / 2, 0, 0), e)
        return e

    def _slate(self, m, r, font):
        y = 1.72
        BZ.boxes("hl_slf", [(tr((s * 0.52, y + 0.02, 0.80)), (0.04, 0.04, 1.60)) for s in (-1, 1)] + [(tr((0, y, z)), (1.06, 0.035, 0.045)) for z in (0.80, 1.52)], m["hl_woodz"], r)
        bx("hl_slb", (0, y, 1.16), (0.98, 0.022, 0.68), m["hl_board"], r, 0.0)
        for s, z in (("Please", 1.33), ("Thank you", 1.03)):
            K.text("hl_slt", s, 0.205, m["hl_chalk2"], (0, y - 0.0125, z), (PI / 2, 0, 0), r, 0.0, font)

    def gate(self, k):
        """k 0 open .. 1 grown shut."""
        yg, zc, hh, hw = GATE
        n, kk = 180, 20
        v = []
        w_ = 1 - 0.97 * k
        for i in range(n):
            t = 2 * PI * i / n
            s = S(t)
            wd = hw * max(0.0, 1 - abs(s) ** 2.2) ** 0.62
            c_ = max(1e-6, abs(C(t)))
            x = wd * (1 if C(t) > 0 else -1) * min(1, 6 * c_)
            z = zc + hh * s
            a = x / 2.3
            R_ = float(wall_r(np.array(a), np.array(max(0, z))))
            c = V3((S(a) * R_, -C(a) * R_, z))
            grow = (1 - w_) * abs(x)
            rr = 0.085 * (1 + 0.30 * S(7 * t) + 0.22 * S(19 * t + 1)) + 0.03
            for j in range(kk):
                b = 2 * PI * j / kk
                inward = max(0.0, C(b))                         # what grows, grows toward the middle
                dx = rr * C(b) * (1 if x < 0 else -1) + (1 if x < 0 else -1) * inward * grow * 1.02
                v.append((c.x + dx, c.y + rr * 0.9 * S(b), c.z + 0.02 * S(9 * t) * inward - 0.0))
        self.rim.data.vertices.foreach_set("co", np.array(v, np.float32).ravel())
        self.rim.data.update()

    def set(self, on=True, shut=0.0, M=None, name=True):
        show(self.obs, on)
        show([self.name_], on and name)
        self.root.matrix_world = M if M is not None else tr(IN)
        if on:
            self.gate(shut)


class Dolls:
    """The six who sit in there: Oskar's Monday jumper and Oskar's Monday back, again and again. Made of what neat_() looks like when it sits. set(on, look): look 0 at the slate .. 1 at the empty chair."""

    def __init__(self, m, neat):
        self.o = []
        neat.sit(0, 0, PI, hands=(None, None), face=dict(lids=0.9, smile=0.2))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        N = neat.h.head.matrix_world.copy()
        self.neck = V3((0, 0, N.translation.z - 0.085))
        head = {o.name for o in fam(neat.h.root)}
        parts = []
        for o in neat.objs():
            if o.hide_render or o.type not in ("MESH", "CURVE"):
                continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.transform(o.matrix_world)
            parts.append((me, o.name in head, "strand" in o.name or "hair" in o.name or "fringe" in o.name or "cap" in o.name))
        hairs = ("hl_dark", "hl_fair", "hl_red", "bz_hair2", "hl_hair", "bz_hair")
        n = 0
        for i, (x, y) in enumerate(CHAIRS):
            if i == EMPTY_:
                continue
            L = []
            for me, hd, hr in parts:
                o = bpy.data.objects.new("hl_doll", me)
                bpy.context.scene.collection.objects.link(o)
                if hr:
                    for s in o.material_slots:
                        s.link = "OBJECT"
                        s.material = m[hairs[n]]
                L.append((o, hd))
            self.o.append((i, V3((x, y, 0)), 0.92 + 0.10 * ((n * 7) % 5) / 5, L))
            n += 1
        neat.hide()

    def objs(self):
        return [o for *_, L in self.o for o, _ in L]

    def set(self, on=True, look=0.0, t=0.0):
        show(self.objs(), on)
        if not on:
            return
        c = V3((*CHAIRS[EMPTY_], 0))
        for i, at, k, L in self.o:
            M = tr(IN + at) @ rot(0.10 * at.x, 4, "Z") @ tr((0, 0.0, 0)) @ Matrix.Scale(k, 4)
            d = c - at
            a = math.atan2(-d.x, d.y)                           # toward the empty chair, as far as a neck goes
            a = max(-1.45, min(1.45, a))
            u = float(sm(np.array(look * 1.25 - 0.05 * (i % 4))))
            H_ = tr(self.neck) @ rot(a * u, 4, "Z") @ tr(-self.neck)
            for o, hd in L:
                o.matrix_world = M @ H_ if hd else M


# ---------------------------------------------------------------- the forest
class Forest:
    """Where my grandma worked. One old spruce that can bow. set(on, bow)."""
    OLD = V3((FX + 0.55, 3.4, 0.0))

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("hl_wood_")
        q = random.Random(31)
        sp = []
        while len(sp) < 64:
            x, y = FX + q.uniform(-13, 13), 4.5 + 24 * q.random() ** 1.1
            if abs(x - FX - 0.3) < 2.2 and y < 10 or any((x - a) ** 2 + (y - b) ** 2 < 2.4 for a, b, *_ in sp):
                continue
            sp.append((x, y, -0.05, q.uniform(9, 16)))
        for s in (-1, 1):
            sp += [(FX + s * 3.4, 2.2, -0.05, 11.0), (FX + s * 4.4, 0.2, -0.05, 12.0)]
        for k in range(3):
            o = D.merged("hl_ffirs", GT.fir_mesh(m["hl_firo"], 41 + k, 9.0), [(x, y, z, h / 9.0, q.uniform(0, 6.28), 0.0) for x, y, z, h in sp[k::3]])
            o.parent = r
        for x, y, z, h in sp:
            lathe("hl_ftrk", [(0.24, 0.0), (0.16, 0.5), (0.13, 3.0), (0.09, 8.0)], m["hl_firto"], r, (x, y, z), 14, False)
        o = self.old = D.merged("hl_oldf", GT.fir_mesh(m["hl_firb"], 47, 9.0), [(0, 0, 0.35, 0.62, 0.9, 0.0)])
        o.parent, o.location = r, self.OLD
        v = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        self.v0 = v.reshape(-1, 3).astype(float)
        self.tk = lathe("hl_oldt", [(0.30, -0.05), (0.21, 0.10), (0.165, 0.40), (0.150, 1.0), (0.120, 2.6), (0.060, 4.6), (0.010, 5.9)], m["hl_firto"], r, (0, 0, 0), 24, False)
        self.tk.location = self.OLD
        w = np.empty(len(self.tk.data.vertices) * 3, np.float32)
        self.tk.data.vertices.foreach_get("co", w)
        self.w0 = w.reshape(-1, 3).astype(float)
        g = V.grid("hl_fground", 150, 150, lambda u, w_: (FX - 15 + 30 * u, -6 + 36 * w_, 0.10 * np.sin(23 * u + 5 * w_) * np.sin(19 * w_) + 0.04 * np.sin(71 * u) * np.sin(67 * w_) - 0.03), m["hl_lawn"])
        g.parent = r
        L = []
        for _ in range(240):
            L.append((FX + q.uniform(-6, 6), -1 + 9 * q.random(), -0.02, q.uniform(0.5, 1.1), q.uniform(0, 6.28), 0.0))
        L = [p for p in L if not (abs(p[0] - FX) < 0.9 and p[1] < 3.0)]
        f = D.merged("hl_fern", D.fern(np.random.default_rng(5), m["hl_leafd"]), L)
        f.parent = r
        for i in range(9):                                      # stones under the moss
            o = D.obj("hl_rock", D.rock_mesh(random.Random(i), m["hl_moss"], 0.6) if False else None, m["hl_moss"], r) if False else SA.BY_ball("hl_rock", 0.3, m["hl_moss"], r, 24, 16)
            o.location, o.scale = (FX + (-1) ** i * (1.4 + 0.5 * i), 1.2 + 0.9 * (i % 5), 0.0), (1.2, 0.9, 0.55)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    @staticmethod
    def _bend(v, k):
        """The top leans toward -Y and down, along an arc."""
        z = np.clip(v[:, 2] - 1.6, 0, None)
        a = k * 1.35 * z / 4.3
        s = np.where(z > 0, z, 1.0)
        R_ = np.where(np.abs(a) > 1e-4, s / np.maximum(a, 1e-4), 0)
        y1, z1 = np.where(a > 1e-4, -R_ * (1 - np.cos(a)), 0), np.where(a > 1e-4, R_ * np.sin(a), z)
        out = v.copy()
        out[:, 1] = v[:, 1] * np.cos(a) + y1
        out[:, 2] = np.where(v[:, 2] > 1.6, 1.6 + z1 + v[:, 1] * np.sin(a), v[:, 2])
        return out

    def set(self, on=True, bow=0.0):
        show(self.obs, on)
        if on:
            for o, b in ((self.old, self.v0), (self.tk, self.w0)):
                o.data.vertices.foreach_set("co", self._bend(b, bow).astype(np.float32).ravel())
                o.data.update()


def extramats(m):
    m["hl_big"], m["hl_bigk"] = barkmat("hl_big", (0.230, 0.128, 0.062), (0.074, 0.038, 0.018), (0.100, 0.155, 0.034), (0.62, 0.72, 0.30))
    m["hl_chalk2"], _ = chalkmat("hl_chalk2")
    A_ = (0.060, 0.94)                                          # how fast the mist takes them
    m["hl_firb"] = BI.air(D.mat("hl_firb", (0.040, 0.080, 0.034), 0.9, (0.020, 0.048, 0.022), 9, 0.2), *A_)
    m["hl_firo"] = BI.air(D.mat("hl_firo", (0.022, 0.046, 0.027), 0.9, (0.013, 0.030, 0.018), 9, 0.2), *A_)
    m["hl_firto"] = BI.air(U._wood("hl_firto", (0.150, 0.095, 0.062), (0.070, 0.044, 0.030), "z", 5.0, 0.6), *A_)
    m["hl_lawn"] = BI.air(D.mat("hl_lawn", (0.052, 0.078, 0.022), 1.0, (0.034, 0.036, 0.016), 5.0, 0.9), *A_)
    m["hl_sea"] = Q.gloss(D.mat("hl_sea", (0.110, 0.200, 0.230), 0.3, (0.090, 0.170, 0.200), 8), 0.3, 0.4)
    return m

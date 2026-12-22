"""A mining valley in South Wales between Christmas and New Year: a row of stone cottages in the snow, a hallway with fairy lights and a red door with
frosted glass, two children, an uncle, and the Mari Lwyd: a horse's skull on a pole under a white sheet. Used by eps/mari.py.
The door stands at y = 0 (the hall is y > 0, the street y < 0, the row runs along X). People and the skull face -Y."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import bengal as B
import birch as BI
import breizh as Z
import den as DN
import detail as D
import eire as E
import hag as H
import hunan as HU
import rider as R
import station as Q
import timber as W
import umi as U
import village as V

HERE = Path(__file__).resolve().parent
C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
bx, gloss, fam, boxes, lamp = Q.bx, Q.gloss, Z.fam, Z.boxes, Z.lamp
XL, XR, YB, WH = -0.95, 0.95, 5.40, 2.62                         # the hall
HW, DH, YD = 0.46, 2.04, -0.10                                   # the door: half width, height, where the leaf stands
YF = -0.36                                                       # the front of the row
SLOT = 0.935                                                     # the letterbox
SISK, SISB, BOYK, BOYB = 0.76, 1.30, 0.80, 1.27
AIR = 0.030


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- materials
def frosted():
    """Hammered glass: things behind it are blurred, less so when they come close."""
    m = bpy.data.materials.new("cy_glass")
    m.use_nodes = True
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    rf, gl, mx, vo, bp, tc = (nt.nodes.new(k) for k in ("ShaderNodeBsdfRefraction", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeTexVoronoi", "ShaderNodeBump", "ShaderNodeTexCoord"))
    rf.inputs["Color"].default_value, rf.inputs["Roughness"].default_value, rf.inputs["IOR"].default_value = (0.80, 0.90, 0.90, 1), 0.30, 1.16
    gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value = (0.8, 0.85, 0.9, 1), 0.22
    vo.feature, vo.inputs["Scale"].default_value = "SMOOTH_F1", 60
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.30, 0.004
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]), nt.links.new(vo.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], rf.inputs["Normal"]), nt.links.new(bp.outputs["Normal"], gl.inputs["Normal"])
    mx.inputs[0].default_value = 0.05
    nt.links.new(rf.outputs[0], mx.inputs[1]), nt.links.new(gl.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def boards(name, a, b):
    """Painted tongue and groove."""
    m = D.mat(name, a, 0.42, b, 5, 0.06)
    nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Specular IOR Level"].default_value = 0.4
    return m


def moonface():
    m, b = V.emit("cy_moon", (1.0, 0.36, 0.055), 0.95)
    nt = m.node_tree
    tc, no, rp, mx = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMix"))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.9, 7
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.40, (0.62, 0.105, 0.008, 1), 0.60, (1.0, 0.27, 0.022, 1)
    nt.nodes.remove(mx)
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], rp.inputs[0]), nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    return m, b


def mats():
    m = {**W.mats(), **DN.mats()}
    out = lambda q, k=AIR, most=0.97: BI.air(q, k, most)    # noqa: E731
    m["stone"] = out(Z.blocks("cy_stone", (0.215, 0.180, 0.140), (0.115, 0.105, 0.098), (0.090, 0.082, 0.074), 0.46, 0.17))
    m["brick"] = out(D.mat("cy_brick", (0.46, 0.330, 0.165), 0.85, (0.330, 0.215, 0.095), 14, 0.6))
    m["slate"] = out(D.mat("cy_slate", (0.050, 0.055, 0.072), 0.55, (0.026, 0.030, 0.042), 6, 0.4))
    m["snow"] = out(D.mat("cy_snow", (0.66, 0.70, 0.76), 0.75, (0.56, 0.61, 0.69), 3.0, 0.45))
    m["print"] = out(D.mat("cy_print", (0.20, 0.25, 0.34), 0.95))
    m["hill"] = D.mat("cy_hill", (0.120, 0.150, 0.200), 1.0, (0.070, 0.090, 0.125), 0.10, 0.0)
    m["iron"] = out(D.mat("cy_iron", (0.016, 0.018, 0.022), 0.55, (0.030, 0.030, 0.034), 30, 0.4))
    m["red"] = gloss(D.mat("cy_red", (0.360, 0.022, 0.016), 0.30, (0.270, 0.014, 0.012), 7, 0.10), 0.30, 0.45)
    m["green"] = gloss(boards("cy_green", (0.045, 0.110, 0.066), (0.032, 0.085, 0.050)), 0.40, 0.4)
    m["cream"] = D.mat("cy_cream", (0.560, 0.450, 0.285), 0.95, (0.480, 0.375, 0.225), 2.2, 0.12)
    m["ceil"] = D.mat("cy_ceil", (0.520, 0.470, 0.380), 0.95, (0.450, 0.400, 0.315), 3, 0.10)
    m["tile"] = Q.tiles("cy_tile", (0.250, 0.060, 0.034), (0.024, 0.022, 0.024), 0.165, 0.22)
    m["glass"] = frosted()
    m["wood"] = m["walnut"]
    m["bone"] = D.mat("cy_bone", (0.560, 0.470, 0.330), 0.52, (0.330, 0.245, 0.150), 13, 0.30)
    m["linen3"] = D.mat("cy_sheet", (0.600, 0.585, 0.545), 0.95, (0.490, 0.470, 0.425), 5.5, 0.35)
    m["rib"] = [gloss(D.mat(f"cy_rib{k}", a, 0.42, tuple(q * 0.7 for q in a), 30, 0.10), 0.42, 0.4) for k, a in enumerate(((0.52, 0.020, 0.016), (0.030, 0.230, 0.075), (0.62, 0.330, 0.030), (0.62, 0.60, 0.54), (0.045, 0.110, 0.360)))]
    m["ear"] = D.mat("cy_ear", (0.030, 0.026, 0.026), 0.80, (0.016, 0.014, 0.014), 30, 0.3)
    m["holly"] = gloss(D.mat("cy_holly", (0.022, 0.105, 0.030), 0.28, (0.014, 0.070, 0.022), 20, 0.15), 0.28, 0.5)
    m["berry"] = gloss(D.mat("cy_berry", (0.560, 0.012, 0.012), 0.20), 0.20, 0.55)
    m["eye"], m["eyek"] = V.emit("cy_eye", (0.10, 1.0, 0.34), 1.2)
    b = m["eye"].node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = (0.010, 0.075, 0.030, 1), 0.08, 0.8
    nt = m["eye"].node_tree                                      # rings, like the bottom of a bottle
    tc, sx, ln_, rp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "ShaderNodeValToRGB"))
    sx.operation, ln_.operation = "MULTIPLY", "LENGTH"
    sx.inputs[1].default_value = (0, 40, 40)
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.30, 1.0, 0.55, 1), 1.0, (0.004, 0.05, 0.015, 1)
    for p_, c_ in ((0.14, (0.20, 1.0, 0.45, 1)), (0.24, (0.010, 0.16, 0.05, 1)), (0.44, (0.05, 0.62, 0.20, 1)), (0.62, (0.08, 0.80, 0.27, 1)), (0.74, (0.010, 0.14, 0.045, 1)), (0.88, (0.04, 0.45, 0.15, 1))):
        e.new(p_).color = c_
    nt.links.new(tc.outputs["Object"], sx.inputs[0]), nt.links.new(sx.outputs[0], ln_.inputs[0]), nt.links.new(ln_.outputs["Value"], rp.inputs[0]), nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    m["bulb"], m["bulbk"] = [], []
    for k, a in enumerate(((1.0, 0.060, 0.030), (0.10, 1.0, 0.20), (1.0, 0.50, 0.07), (0.10, 0.24, 1.0), (1.0, 0.10, 0.46))):
        q, s = V.emit(f"cy_bulb{k}", a, 3.4)
        m["bulb"].append(q), m["bulbk"].append(s)
    m["paperc"] = [D.mat(f"cy_paper{k}", a, 0.8) for k, a in enumerate(((0.46, 0.030, 0.024), (0.045, 0.250, 0.085), (0.60, 0.390, 0.055), (0.075, 0.170, 0.420)))]
    m["crown"] = D.mat("cy_crown", (0.74, 0.520, 0.045), 0.75, (0.62, 0.410, 0.030), 24, 0.35)
    m["ginger"] = gloss(D.mat("cy_ginger", (0.330, 0.092, 0.018), 0.45, (0.235, 0.058, 0.011), 30), 0.45, 0.4)
    m["jumper"] = D.mat("cy_jumper", (0.040, 0.150, 0.075), 0.97, (0.026, 0.110, 0.052), 120, 0.8)
    m["frock"] = D.mat("cy_frock", (0.330, 0.026, 0.028), 0.95, (0.250, 0.018, 0.020), 40, 0.4)
    m["jumperb"] = D.mat("cy_jumperb", (0.300, 0.040, 0.030), 0.97, (0.215, 0.026, 0.020), 120, 0.8)
    m["wina"], m["winak"] = V.emit("cy_win", (1.0, 0.56, 0.22), 1.7)
    out(m["wina"], AIR * 0.6, 0.9)
    m["dots"], m["dotsk"] = V.emit("cy_dots", (1.0, 0.52, 0.18), 1.25)
    m["warm"], m["warmk"] = V.emit("cy_warm", (1.0, 0.56, 0.24), 1.0)
    m["lampg"], m["lampgk"] = V.emit("cy_lampg", (1.0, 0.70, 0.36), 9.0)
    m["moon"], m["moonk"] = moonface()
    m["wicker"] = D.mat("cy_wicker", (0.270, 0.155, 0.065), 0.80, (0.150, 0.080, 0.032), 60, 0.8)
    m["rugd"] = D.mat("cy_rugd", (0.085, 0.115, 0.210), 0.98, (0.055, 0.075, 0.145), 60, 0.6)
    m["coats"] = [D.mat(f"cy_coat{k}", a, 0.95, tuple(q * 0.65 for q in a), 40, 0.5) for k, a in enumerate(((0.050, 0.070, 0.105), (0.190, 0.115, 0.050), (0.085, 0.105, 0.075), (0.230, 0.050, 0.040)))]
    m["telred"] = gloss(D.mat("cy_tel", (0.330, 0.018, 0.014), 0.24, (0.290, 0.014, 0.012), 20), 0.24, 0.5)
    m["flame"], _ = V.emit("cy_flame", (1.0, 0.56, 0.18), 24)
    m["tin"] = m["iron"]
    return m


# ---------------------------------------------------------------- the horse
def _load(n, m, par):
    q = np.load(HERE.parents[1] / f"assets/horror/{n}.npz")
    me = bpy.data.meshes.new("ml_" + n)
    v = q["v"].astype(np.float32) / 1e5
    me.from_pydata(v.tolist(), [], q["f"].tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(m)
    o = bpy.data.objects.new("ml_" + n, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = par
    return o, v, q["f"]


def holly(name, m, par, M, n=3, s=1.0, seed=1):
    """A sprig: leaves with thorns on the edge, and berries."""
    r = random.Random(seed)
    vs, fs = [], []
    for k in range(n):
        a = 2 * PI * k / n + r.uniform(-0.2, 0.2)
        L = M @ rot(a, 4, "Z") @ rot(-0.30, 4, "Y") @ Matrix.Scale(s * r.uniform(0.9, 1.1), 4)
        b, J = len(vs), 24
        for j in range(J + 1):
            u = j / J
            w = 0.018 * S(PI * u) ** 0.6 * (1 + 0.55 * abs(S(3.5 * PI * u)) ** 0.5 - 0.35)
            for q in (-1, -0.5, 0, 0.5, 1):
                vs.append(tuple(L @ Vector((0.008 + 0.070 * u, q * w, 0.006 * S(PI * u) + 0.008 * abs(q) ** 2 * (1 if j % 2 else 0.4)))))
        fs += [(b + j * 5 + i, b + j * 5 + i + 1, b + j * 5 + i + 6, b + j * 5 + i + 5) for j in range(J) for i in range(4)]
    o = E.solid(name + "_leaf", vs, fs, m["holly"], par)
    for k in range(3):
        a = 2 * PI * k / 3 + 0.5
        p = M @ (Vector((C(a) * 0.009, S(a) * 0.009, 0.008)) * s)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.0075 * s, location=p)
        q = bpy.context.object
        q.name, q.parent = name + "_berry", par
        q.data.materials.append(m["berry"]), q.data.polygons.foreach_set("use_smooth", np.ones(len(q.data.polygons), bool))
    return o


class Mari:
    """pose(H, base, heading): H places the skull (origin between the eyes and the nose, muzzle -Y), base is the point on the ground under the bearer."""
    NC, NR, NN = 168, 64, 16

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("ml_root")
        self.sk, v, f = _load("horse", m["bone"], r)
        self.jaw = H.empty("ml_hinge", r, (0, 0.135, -0.045))
        q, _, _ = _load("horsejaw", m["bone"], self.jaw)
        q.location = (0, -0.135, 0.045)
        tree = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(int(i) for i in t) for t in f])
        self.tree = tree
        for s in (-1, 1):                                       # the bottoms of two green bottles
            e = H.empty("ml_eye", r, (s * 0.0660, 0.068, 0.021))
            e.rotation_euler = (0, 0, s * 0.42)
            ring = lambda q, x: [(s * x, C(a) * q, S(a) * q) for a in [2 * PI * i / 40 for i in range(40)]]    # noqa: E731
            D.loft("ml_glass", [ring(q, x) for x, q in ((-0.012, 0.024), (0.010, 0.0275), (0.015, 0.0265), (0.0165, 0.022), (0.0140, 0.018), (0.0125, 0.010), (0.0150, 0.005), (0.0160, 0.001))], m["eye"], e)

        def wrap(y, tilt, a0=-0.62, a1=PI + 0.62, up=0.0025, n=90, c=(0, -0.01)):
            """A line laid over the upper skull in a (tilted) plane."""
            P = []
            for a in np.linspace(a0, a1, n):
                d = Vector((C(a), tilt * S(a), S(a))).normalized()
                o = Vector((c[0], y, c[1]))
                h = tree.ray_cast(o + d * 0.4, -d)
                P.append((h[0] + d * up) if h[0] else o + d * 0.05)
            for _ in range(4):
                P = [P[0]] + [(a + b * 2 + c_) / 4 for a, b, c_ in zip(P, P[1:], P[2:])] + [P[-1]]
            return P

        def band(name, P, w, mt, ax=Vector((0, 1, 0))):
            rows = [[tuple(p + ax * (w * q)) for q in (-0.5, 0, 0.5)] for p in P]
            D.loft(name, rows, mt, r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0022
        n1, n2 = wrap(-0.115, 0.05, -0.30, PI + 0.30), wrap(0.128, 0.30, 0.10, PI - 0.10, 0.003)
        band("ml_band", n1, 0.020, m["rib"][0]), band("ml_band", n2, 0.022, m["rib"][0])
        for s in (-1, 1):                                       # the strap along the cheek
            a, b = (n1[4] if s > 0 else n1[-5]), (n2[2] if s > 0 else n2[-3])
            P = []
            for u in np.linspace(0, 1, 40):
                p = a.lerp(b, u)
                h = tree.ray_cast(Vector((s * 0.4, p.y, p.z)), Vector((-s, 0, 0)))
                x = h[0].x if h[0] and h[0].x * s > 0.02 else p.x
                P.append(Vector((s * max(abs(x), abs(p.x) * 0.9) + s * 0.003, p.y, p.z)))
            for _ in range(10):
                P = [P[0]] + [Vector((max(abs(b_.x), abs((a_.x + b_.x * 2 + c_.x) / 4)) * s, b_.y, b_.z)) for a_, b_, c_ in zip(P, P[1:], P[2:])] + [P[-1]]
            band("ml_band", P, 0.016, m["rib"][0], Vector((0, 0, 1)))
        for i in (10, 26, 45, 63, 79):                          # little bells
            p = n1[i]
            d = Vector((p.x, 0, p.z + 0.01)).normalized()
            Q_ = p + d * 0.013
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.0125, location=Q_)
            o = bpy.context.object
            o.name, o.parent = "ml_bell", r
            o.data.materials.append(m["bell"]), o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        for s in (-1, 1):                                       # ears of black cloth
            rows = []
            for j in range(16):
                u = j / 15
                c = Vector((s * (0.050 + 0.020 * u), 0.205 + 0.018 * u, 0.066 + 0.135 * u))
                w = 0.034 * (1 - u ** 2.2) ** 0.8 * (0.75 + 0.8 * u * (1 - u)) + 0.001
                rows.append([tuple(c + Vector((C(a) * w * 0.95, (S(a) * 0.42 + 0.34 * C(a) ** 2) * w, 0))) for a in [math.radians(200 + 320 * i / 26 * 0.9) for i in range(27)]])
            D.loft("ml_ear", rows, m["ear"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        h = tree.ray_cast(Vector((0, 0.075, 0.4)), Vector((0, 0, -1)))[0]
        holly("ml_holly", m, r, tr(h + Vector((0, 0, 0.004))) @ rot(0.12, 4, "X"), 4, 1.05, 3)
        # ribbons: where they are tied, how long, which colour
        self.tie = [(0.098, 0.150, 0.045, 0.62, 0), (0.104, 0.166, 0.030, 0.78, 1), (0.090, 0.138, 0.055, 0.50, 2), (0.106, 0.180, 0.018, 0.70, 3), (0.100, 0.158, 0.038, 0.40, 4)]
        self.tie = [(s * x, y, z, L * (1 if s > 0 else 0.92), (c + (s > 0) * 2) % 5) for s in (-1, 1) for x, y, z, L, c in self.tie]
        self.rj = 30
        self.ribs = []
        for k in range(5):
            n = sum(1 for q in self.tie if q[4] == k)
            fs = [(q * self.rj * 3 + j * 3 + i, q * self.rj * 3 + j * 3 + i + 1, q * self.rj * 3 + j * 3 + i + 4, q * self.rj * 3 + j * 3 + i + 3) for q in range(n) for j in range(self.rj - 1) for i in range(2)]
            self.ribs.append(E.solid("ml_rib", np.zeros((n * self.rj * 3, 3)) + (0, 0, -400), fs, m["rib"][k]))
        for s in (-1, 1):                                       # a rosette where they start
            for k in range(3):
                D.loft("ml_ros", [[(s * (0.098 + 0.004 * k + (0.006 if q < 0.02 else 0.0) * 1), 0.156 + C(a) * q * (1 + 0.10 * S(9 * a)), 0.040 + S(a) * q * (1 + 0.10 * S(9 * a))) for a in [2 * PI * i / 54 for i in range(54)]] for q in (0.030 - 0.008 * k, 0.004)], m["rib"][(0, 3, 2)[k]], r)
        # the pole and the sheet
        self.pole = D.loft("ml_pole", [[(C(a) * 0.019, S(a) * 0.019, z) for a in [2 * PI * i / 20 for i in range(20)]] for z in (-1.0, 0.0)], m["wicker"], None)
        n, k = self.NR + self.NN, self.NC
        self.sheet = E.solid("ml_sheet", np.zeros((n * k, 3)) + (0, 0, -400), [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)], m["linen3"])
        self.hide()

    def hide(self):
        self.root.matrix_world = FAR
        self.pole.matrix_world = FAR
        self.sheet.matrix_world = FAR
        for o in self.ribs:
            o.matrix_world = FAR

    def pose(self, H_, base=(0, 0, 0), heading=0.0, jaw=0.0, eyes=1.2, t=0.0, drop=1.0, wide=1.0, hem=0.0, wind=(0.0, 0.0), sheet=True, pole=None, flap=1.0, fold=1.0):
        """jaw in degrees. drop: how far the sheet has fallen. wind: how far the hem is blown (x, y). pole: length of a bare pole."""
        self.root.matrix_world = H_
        self.jaw.rotation_euler = (math.radians(jaw), 0, 0)
        self.m["eyek"].inputs["Emission Strength"].default_value = eyes
        T3 = H_.to_3x3()
        # ribbons
        V_ = [[] for _ in range(5)]
        for k, (x, y, z, L, c) in enumerate(self.tie):
            a = H_ @ Vector((x, y, z))
            side = (T3 @ Vector((1 if x > 0 else -1, 0, 0))).normalized()
            back = (T3 @ Vector((0, 1, 0))).normalized()
            ph = 1.7 * k
            for j in range(self.rj):
                u = j / (self.rj - 1)
                p = a + side * (0.016 + 0.050 * min(1, 3 * u) + 0.030 * u * S(2.1 * t * flap + 5 * u + ph)) + back * (0.020 * S(1.7 * t * flap + 4 * u + 2 * ph) * u - 0.02 * u + 0.05 * S(ph) * u) + Vector((wind[0] * 0.8 * u * u, wind[1] * 0.8 * u * u, -L * u))
                w = 0.0085 * (1 if u < 0.96 else 0.75)
                tw = 0.9 * S(6.0 * u + ph + 1.3 * t * flap)
                d = (back * C(tw) + side * S(tw)) * w
                V_[c] += [p - d, p + side * 0.0015, p + d]
        for o, v in zip(self.ribs, V_):
            o.matrix_world = Matrix.Identity(4)
            o.data.vertices.foreach_set("co", np.array(v, np.float32).ravel()), o.data.update()
        if pole:
            self.pole.matrix_world = tr(H_ @ Vector((0, 0.115, -0.045))) @ Matrix.Diagonal((1, 1, pole, 1))
        else:
            self.pole.matrix_world = FAR
        if not sheet:
            self.sheet.matrix_world = FAR
            return
        # the sheet: a ring behind the skull, a neck, then a column to the ground
        self.sheet.matrix_world = Matrix.Identity(4)
        R3 = np.array(T3)
        c0 = np.array(H_ @ Vector((0, 0.232, -0.100)))
        ux0, uy0 = R3 @ np.array((0.126, 0, 0)), R3 @ np.array((0, -0.070, 0.196))
        ch, sh = C(heading), S(heading)
        bx_, by_ = np.array((ch, sh, 0)), np.array((-sh, ch, 0))
        b = np.array(base, float)
        top = b + (0, 0, min(1.52, c0[2] - b[2] - 0.12))
        back = R3 @ np.array((0, 1, -0.10))
        P = [c0, c0 + back * 0.16, top + np.array((0, 0, 0.20)), top]
        a = 2 * PI * np.arange(self.NC) / self.NC
        rows = []
        n = self.NR + self.NN
        for j in range(n):
            u = j / (n - 1) * drop
            un = self.NN / (n - 1)
            if u < un:
                q = u / un
                w = [(1 - q) ** 3, 3 * q * (1 - q) ** 2, 3 * q * q * (1 - q), q ** 3]
                c = sum(p * k for p, k in zip(P, w))
                e = q * q * (3 - 2 * q)
                ux = ux0 * (1 - e) + bx_ * 0.235 * wide * e
                uy = uy0 * (1 - e) + by_ * 0.200 * wide * e
                bulge = 1 + 0.10 * math.sin(PI * q)
                g, h = 0.0, 0.006 + 0.008 * q
            else:
                g = (u - un) / (1 - un)                         # 0 shoulders, 1 hem
                c = top * (1 - g) + (b + (0, 0, hem)) * g + np.array((wind[0], wind[1], 0)) * g * g + bx_ * 0.012 * math.sin(1.1 * t + 2 * g) * g
                rx, ry = np.interp(g, (0, 0.10, 0.35, 0.7, 1.0), (0.235, 0.275, 0.305, 0.355, 0.42)), np.interp(g, (0, 0.10, 0.35, 0.7, 1.0), (0.200, 0.235, 0.275, 0.325, 0.39))
                ux, uy, bulge, h = bx_ * rx * wide, by_ * ry * wide, 1 + 0.45 * (1 - drop) * g, 0.014 + 0.034 * g
            f = h * fold * (np.sin(9 * a + 1.3 + 0.9 * math.sin(2.2 * g + 0.4 * t * flap)) + 0.6 * np.sin(14 * a + 4 * g + 0.5 * t * flap) + 0.45 * np.sin(23 * a + 2 + 3 * g))
            k = bulge + f / max(0.12, float(np.linalg.norm(ux)))
            p = c[None] + (np.cos(a) * k)[:, None] * ux[None] + (np.sin(a) * k)[:, None] * uy[None]
            if g > 0.8:
                p[:, 2] += (g - 0.8) / 0.2 * (0.018 * np.sin(3 * a + 1) + 0.010 * np.sin(8 * a))
            rows.append(p)
        self.sheet.data.vertices.foreach_set("co", np.array(rows, np.float32).ravel()), self.sheet.data.update()

    def stand(self, x, y, heading=0.0, z=0.0, lift=1.93, ahead=0.42, pitch=0.46, turn=0.0, tilt=0.0, bob=0.0, **kw):
        """The usual way it stands: the skull in front of the bearer, a little above him."""
        B0 = tr((x, y, z)) @ rot(heading, 4, "Z")
        H_ = B0 @ tr((0, -ahead, lift + bob)) @ rot(turn, 4, "Z") @ rot(pitch, 4, "X") @ rot(tilt, 4, "Y")
        self.pose(H_, (x, y, z), heading, **kw)
        return H_


# ---------------------------------------------------------------- the hall and the red door
class Hall:
    def __init__(self, m, rng, sc):
        self.m = m
        g = lambda n, f, mt: V.grid(n, 2, 2, f, mt)    # noqa: E731
        g("ha_floor", lambda u, v: (XL + (XR - XL) * u, -0.02 + (YB + 0.02) * v, 0 * u), m["tile"])
        g("ha_ceil", lambda u, v: (XR + (XL - XR) * u, -0.02 + (YB + 0.02) * v, WH + 0 * u), m["ceil"])
        pw = DN.paint_wall
        pw("ha_wall", XL, XL, YB, 0, 0, WH, m["cream"]), pw("ha_wall", XR, XR, 0, YB, 0, WH, m["cream"])
        pw("ha_wall", XL, -HW - 0.02, 0, 0, 0, WH, m["cream"]), pw("ha_wall", HW + 0.02, XR, 0, 0, 0, WH, m["cream"]), pw("ha_wall", -HW - 0.02, HW + 0.02, 0, 0, DH + 0.42, WH, m["cream"])
        pw("ha_wall", XR, 0.42, YB, YB, 0, WH, m["cream"]), pw("ha_wall", -0.42, XL, YB, YB, 0, WH, m["cream"]), pw("ha_wall", 0.42, -0.42, YB, YB, 2.0, WH, m["cream"])
        # tongue and groove up to the rail
        it = []
        for s, x in ((1, XL), (-1, XR)):
            k = 0
            while k * 0.098 < YB:
                it.append((tr((x + s * 0.009, 0.049 + k * 0.098, 0.475)), (0.018, 0.092, 0.95)))
                k += 1
        for a, b in ((XL, -HW - 0.12), (HW + 0.12, XR)):
            k = 0
            while a + k * 0.098 < b - 0.02:
                w = min(0.092, b - a - k * 0.098)
                it.append((tr((a + k * 0.098 + w / 2, 0.009, 0.475)), (w, 0.018, 0.95)))
                k += 1
        BI.slabs("ha_tg", it, m["green"], None, 0.0012, 3)
        for s, x in ((1, XL), (-1, XR)):
            bx("ha_rail", (x + s * 0.020, YB / 2, 0.965), (0.040, YB, 0.045), m["green"], None, 0.010), bx("ha_skirt", (x + s * 0.016, YB / 2, 0.07), (0.032, YB, 0.14), m["green"], None, 0.006)
        for a, b in ((XL, -HW - 0.11), (HW + 0.11, XR)):
            bx("ha_rail", ((a + b) / 2, 0.020, 0.965), (b - a, 0.040, 0.045), m["green"], None, 0.010)
        # the frame of the front door, a light above it
        for s in (-1, 1):
            bx("ha_case", (s * (HW + 0.065), 0.012, (DH + 0.42) / 2), (0.105, 0.045, DH + 0.42), m["green"], None, 0.006), bx("ha_jamb", (s * (HW + 0.022), -0.20, (DH + 0.38) / 2), (0.040, 0.36, DH + 0.38), m["green"], None, 0.004)
        bx("ha_case", (0, 0.012, DH + 0.44), (2 * HW + 0.24, 0.050, 0.10), m["green"], None, 0.006), bx("ha_trans", (0, -0.12, DH + 0.035), (2 * HW + 0.02, 0.10, 0.055), m["green"], None, 0.004), bx("ha_jamb", (0, -0.20, DH + 0.40), (2 * HW + 0.08, 0.36, 0.04), m["green"], None, 0.004)
        bx("ha_sill", (0, -0.20, -0.012), (2 * HW + 0.06, 0.42, 0.03), m["slate"], None, 0.004)
        self.panes = [self._pane((0, -0.11, DH + 0.22), 0.90, 0.30, None)]
        d = self.d = H.empty("ha_door", None, (-HW, YD, 0))
        self._leaf(m, d)
        # the way to the kitchen: a door with warm glass
        for x0, x1, z0, z1 in ((-0.40, -0.30, 0, 1.98), (0.30, 0.40, 0, 1.98), (-0.30, 0.30, 0, 0.95), (-0.30, 0.30, 1.88, 1.98), (-0.02, 0.02, 0.95, 1.88), (-0.30, 0.30, 1.40, 1.44)):
            bx("ha_kd", ((x0 + x1) / 2, YB - 0.01, (z0 + z1) / 2), (x1 - x0, 0.04, z1 - z0), m["green"], None, 0.004)
        bx("ha_kg", (0, YB + 0.01, 1.42), (0.62, 0.01, 0.96), m["warm"], None, 0.001)
        for s in (-1, 1):
            bx("ha_case", (s * 0.46, YB - 0.012, 1.02), (0.10, 0.03, 2.08), m["green"], None, 0.006)
        bx("ha_case", (0, YB - 0.012, 2.06), (1.02, 0.03, 0.10), m["green"], None, 0.006)
        # mat, pictures, hooks with coats, boots
        bx("ha_mat", (0, 0.40, 0.008), (0.72, 0.42, 0.016), m["wicker"], None, 0.004)
        DN.shag("ha_matp", -0.35, 0.35, 0.20, 0.60, m["wicker"], 9000, 0.012, 4, 0.0012).location.z = 0.014
        DN.picture(m, None, (XL + 0.02, 1.15, 1.62), 0.34, 0.26, 0, -PI / 2), DN.picture(m, None, (XL + 0.02, 3.55, 1.66), 0.30, 0.38, 1, -PI / 2), DN.picture(m, None, (XR - 0.02, 3.55, 1.62), 0.36, 0.28, 3, PI / 2)
        bx("ha_hook", (XR - 0.018, 1.95, 1.72), (0.030, 1.30, 0.11), m["wood"], None, 0.006)
        for k, (y, L, w) in enumerate(((1.45, 0.98, 0.17), (1.78, 0.86, 0.15), (2.12, 1.05, 0.18), (2.44, 0.80, 0.14))):
            D.tube("ha_peg", [Vector((XR - 0.03, y, 1.70)), Vector((XR - 0.085, y, 1.695)), Vector((XR - 0.105, y, 1.725))], 0.007, m["brass"], None)
            rows = []
            for j in range(26):
                u = j / 25
                ww, dd = w * (0.22 + 0.78 * min(1, 3.2 * u) ** 0.7 + 0.12 * u), 0.030 + 0.050 * min(1, 3 * u) + 0.012 * u
                rows.append([(XR - 0.095 + min(0.070, C(a) * dd * (1 + 0.10 * S(6 * a + k))), y + S(a) * ww * (1 + 0.05 * S(9 * a + 2 * u + k)), 1.715 - L * u) for a in [2 * PI * i / 60 for i in range(60)]])
            D.loft("ha_coat", rows, m["coats"][k], None)
        for k, (y, x) in enumerate(((1.55, 0.80), (1.70, 0.79), (1.98, 0.81), (2.12, 0.80))):
            D.loft("ha_boot", [[(x - dx + C(a) * w, y + S(a) * w * 0.86, z) for a in [2 * PI * i / 28 for i in range(28)]] for z, w, dx in ((0.0, 0.060, 0.045), (0.05, 0.062, 0.040), (0.09, 0.052, 0.018), (0.14, 0.048, 0.0), (0.30, 0.055, 0.0), (0.302, 0.049, 0.0), (0.16, 0.040, 0.0))], m["rib"][1] if k > 1 else m["iron"], None)
        self._basket(m), self._tree(m), self._trim(m, rng)
        # the little table with the telephone
        self.PHONE = (-0.66, 2.35, 0.80)
        mm = dict(m, gold=m["telred"], walnut=m["wood"])
        self.hang = lambda M=None, t=0.0: DN.Den.hang(self, M, t)
        DN.Den.phone(self, mm)
        ring = lambda q, z: [(C(t) * q, 2.75 + S(t) * q, z) for t in [2 * PI * i / 36 for i in range(36)]]    # noqa: E731
        D.tube("ha_cord", [Vector((0, 2.75, WH)), Vector((0, 2.75, 2.42))], 0.005, m["brass"], None)
        D.loft("ha_globe", [ring(q, z) for z, q in ((2.43, 0.035), (2.41, 0.075), (2.37, 0.100), (2.32, 0.108), (2.27, 0.092), (2.24, 0.055), (2.235, 0.008))], m["globe"], None).visible_shadow = False
        self.lamp = lamp("ha_lamp", "POINT", (1.0, 0.70, 0.40), 22, 0.10)
        self.lamp.location = (0, 2.75, 2.32)
        self.back = lamp("ha_back", "AREA", (1.0, 0.62, 0.32), 9, 0.6)
        self.back.matrix_world = tr((0, YB - 0.10, 1.45)) @ rot(-PI / 2, 4, "X")
        self.fairy = []
        for k, (x, y, z, c) in enumerate(((-0.80, 0.9, 1.95, (1.0, 0.20, 0.10)), (0.80, 0.9, 1.95, (0.20, 1.0, 0.35)), (-0.80, 2.9, 1.95, (1.0, 0.55, 0.15)), (0.80, 3.4, 1.95, (0.30, 0.45, 1.0)), (0.45, 4.5, 1.2, (1.0, 0.45, 0.20)))):
            o = lamp("ha_fairy", "POINT", c, 2.0, 0.12)
            o.location = (x, y, z)
            self.fairy.append(o)

    def _pane(self, c, w, h, par):
        x, y, z = c
        o = E.solid("ha_pane", [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(3, 2, 1, 0)], self.m["glass"], par, False)
        o.visible_shadow = False
        return o

    def _leaf(self, m, d):
        rd = m["red"]
        b = lambda x0, x1, z0, z1, t=0.046, mt=rd, y=0.0, bv=0.003: bx("do_leaf", ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), mt, d, bv)    # noqa: E731
        b(0.004, 0.118, 0.006, DH), b(0.802, 0.916, 0.006, DH), b(0.118, 0.802, 0.006, 0.235), b(0.118, 0.802, 1.90, DH), b(0.428, 0.492, 1.02, 1.90), b(0.428, 0.492, 0.235, 0.85)
        w, h = 0.130, 0.034                                     # the slot of the letterbox
        b(0.118, 0.46 - w, 0.85, 1.02), b(0.46 + w, 0.802, 0.85, 1.02), b(0.46 - w, 0.46 + w, 0.85, SLOT - h), b(0.46 - w, 0.46 + w, SLOT + h, 1.02)
        for x0, x1 in ((0.118, 0.428), (0.492, 0.802)):
            b(x0, x1, 0.235, 0.85, 0.020), b(x0 + 0.05, x1 - 0.05, 0.285, 0.80, 0.034, bv=0.012)
            self.panes.append(self._pane(((x0 + x1) / 2, 0, 1.46), x1 - x0, 0.88, d))
            for y in (-0.018, 0.018):
                for q in ((x0, x0 + 0.014, 1.02, 1.90), (x1 - 0.014, x1, 1.02, 1.90), (x0 + 0.014, x1 - 0.014, 1.02, 1.034), (x0 + 0.014, x1 - 0.014, 1.886, 1.90)):
                    b(*q, 0.010, y=y, bv=0.002)
        for y in (-0.026, 0.026):                               # brass round the slot, on both sides
            for q in ((0.46 - w - 0.022, 0.46 - w, SLOT - h - 0.020, SLOT + h + 0.020), (0.46 + w, 0.46 + w + 0.022, SLOT - h - 0.020, SLOT + h + 0.020), (0.46 - w, 0.46 + w, SLOT + h, SLOT + h + 0.020), (0.46 - w, 0.46 + w, SLOT - h - 0.020, SLOT - h)):
                b(*q, 0.008, m["brass"], y, 0.002)
        self.flaps = []
        for y in (0.032, -0.032):
            e = H.empty("do_flapj", d, (0.46, y, SLOT + h + 0.004))
            bx("do_flap", (0, 0, -h - 0.006), (2 * w + 0.012, 0.004, 2 * h + 0.014), m["brass"], e, 0.0015)
            self.flaps.append(e)
        DN.Hall._ball((0.862, 0.070, 1.06), 0.028, m["brass"], d).name = "do_knob"
        bx("do_lock", (0.862, 0.036, 1.10), (0.062, 0.030, 0.17), m["brass"], d, 0.005)
        self.latch = H.empty("do_latch", d, (0.862, 0.056, 1.155))
        bx("do_latchk", (0, 0.006, 0), (0.012, 0.018, 0.044), m["brass"], self.latch, 0.004)
        for k in range(12):                                     # the chain, hanging loose
            o = DN.Hall._ball((0.876 + 0.004 * S(k * 2.0), 0.030, 1.52 - 0.021 * k), 0.007, m["brass"], d)
            o.name, o.scale = "do_chain", (1, 0.6, 1.5)
        for z in (0.30, 1.05, 1.80):
            bx("do_hinge", (0.006, 0.026, z), (0.022, 0.012, 0.11), m["brass"], d, 0.003)
        bx("do_knocker", (0.46, -0.032, 1.10), (0.05, 0.014, 0.12), m["brass"], d, 0.005)

    def _basket(self, m):
        """The dog's bed by the door: wicker, a cushion with a hollow in it, a ball, the lead on its hook."""
        e = self.bed = H.empty("bk_root", None, (0.60, 0.62, 0))
        for k in range(7):
            q, z = 0.250 + 0.012 * k, 0.020 + 0.026 * k
            rows = []
            for i in range(97):
                a = 2 * PI * i / 96
                low = 1 - (0.62 if k > 2 else 0) * math.exp(-((a - PI) / 0.55) ** 2) * (k - 2) / 4
                c = Vector((C(a) * q, S(a) * q * 0.86, z * low + 0.006 * S(24 * a + PI * k)))
                n = Vector((C(a), S(a), 0))
                rows.append([tuple(c + n * (C(b) * 0.015 + 0.005 * S(24 * a + PI * k)) + Vector((0, 0, S(b) * 0.015))) for b in [2 * PI * j / 8 for j in range(8)]])
            D.loft("bk_ring", rows, m["wicker"], e, cap=False)
        rows = []
        for q, z in ((0.232, 0.03), (0.236, 0.075), (0.215, 0.105), (0.170, 0.098), (0.100, 0.070), (0.040, 0.060), (0.003, 0.058)):
            rows.append([(C(a) * q, S(a) * q * 0.86, z + 0.006 * S(5 * a + q * 20)) for a in [2 * PI * i / 60 for i in range(60)]])
        D.loft("bk_cush", rows, m["rugd"], e)
        DN.Hall._ball((-0.36, 0.20, 0.034), 0.034, m["rib"][0], e).name = "bk_ball"
        P = [Vector((XR - 0.09, 1.10, 1.71)), Vector((XR - 0.05, 1.07, 1.40)), Vector((XR - 0.05, 1.06, 1.05)), Vector((XR - 0.06, 1.11, 0.94)), Vector((XR - 0.05, 1.16, 1.10)), Vector((XR - 0.05, 1.14, 1.45)), Vector((XR - 0.09, 1.11, 1.71))]
        D.tube("bk_lead", D.bez(P, 60), 0.006, m["rib"][0], None, 0.5)
        bx("ha_hook", (XR - 0.018, 1.10, 1.72), (0.030, 0.10, 0.08), m["wood"], None, 0.006), D.tube("ha_peg", [Vector((XR - 0.03, 1.10, 1.71)), Vector((XR - 0.085, 1.10, 1.70)), Vector((XR - 0.105, 1.10, 1.73))], 0.007, m["brass"], None)

    def _tree(self, m):
        """A small fir in the back corner."""
        r = np.random.default_rng(5)
        X, Y, Ht = 0.56, 4.72, 1.75
        D.tube("ct_trunk", [Vector((X, Y, 0.0)), Vector((X, Y, Ht))], 0.018, m["wood"], None)
        P = []
        for k in range(150):                                    # branches, with needles on both sides
            u = r.random() ** 0.8
            z, L, a = 0.32 + (Ht - 0.36) * u, 0.44 * (1 - u) + 0.05, r.uniform(0, 2 * PI)
            d = np.array((C(a), S(a), -0.18))
            o = np.array((X, Y, z))
            n = int(60 * (0.4 + L * 2))
            s = r.uniform(0.12, 1.0, n)[:, None]
            c = o + d * L * s + np.stack([np.zeros(n), np.zeros(n), 0.10 * L * (s[:, 0] ** 2)], 1)
            q = r.normal(size=(n, 3)) * (0.8, 0.8, 0.6) + d * 1.1
            q /= np.linalg.norm(q, axis=1)[:, None]
            ln = r.uniform(0.030, 0.052, n)[:, None]
            P.append(np.stack([c, c + q * ln * 0.5, c + q * ln], 1))
        P = np.concatenate(P)
        lim = XR - 0.03
        P[..., 0] = np.minimum(P[..., 0], lim)
        E.ribbons("ct_needles", P, np.array((0.0030, 0.0028, 0.0010)), m["holly"])
        self.tb = []
        for k in range(46):
            u = r.random() ** 0.8
            a, z = r.uniform(PI * 0.55, PI * 1.95), 0.36 + (Ht - 0.45) * u
            q = 0.40 * (1 - u) + 0.05
            p = (min(XR - 0.05, X + C(a) * q), Y + S(a) * q, z - 0.05)
            if k < 12:
                DN.Hall._ball(p, 0.028, (m["berry"], m["gold"])[k % 2], None).name = "ct_ball"
            else:
                o = DN.Hall._ball(p, 0.011, m["bulb"][k % 5], None)
                o.name, o.visible_diffuse, o.visible_shadow = "ct_bulb", False, False
        D.loft("ct_pot", [[(X + C(a) * q, Y + S(a) * q, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, q in ((0.0, 0.12), (0.24, 0.15), (0.24, 0.135), (0.20, 0.13))], m["red"], None)

    def _trim(self, m, rng):
        """Paper chains under the ceiling, fairy lights along the walls, holly over the door."""
        me = []
        for k in range(4):
            o = D.loft("pc_link", [[(C(a) * 0.046, S(a) * 0.046, z) for a in [2 * PI * i / 28 for i in range(28)]] for z in (-0.011, 0.011)], m["paperc"][k], None, cap=False)
            me.append(o.data), bpy.data.objects.remove(o)
        n = 0
        for x0, x1 in ((-0.80, 0.80), (0.80, -0.80)):
            for i in range(4):
                a, b = Vector((x0 if i % 2 else x1, 0.10 + 1.3 * i, WH - 0.03)), Vector((x1 if i % 2 else x0, 0.10 + 1.3 * (i + 1), WH - 0.03))
                L = (b - a).length + 0.10
                K = int(L / 0.066)
                for j in range(K + 1):
                    u = j / K
                    p = a.lerp(b, u) - Vector((0, 0, 0.17 * 4 * u * (1 - u) + 0.05 + (0.03 if x0 > 0 else 0)))
                    d = (b - a).normalized() - Vector((0, 0, 0.17 * 4 * (1 - 2 * u) / L))
                    M = d.to_track_quat("X", "Z").to_matrix().to_4x4()
                    o = bpy.data.objects.new("pc_link", me[n % 4])
                    bpy.context.scene.collection.objects.link(o)
                    o.matrix_world = tr(p) @ M @ rot(PI / 2 * (j % 2) + 0.2 * S(j * 1.7), 4, "X") @ rot(0.1 * S(j), 4, "Z")
                    n += 1
        wire = []
        n = 0
        for s in (-1, 1):
            for i in range(6):
                a, b = Vector((s * 0.925, 0.08 + 0.88 * i, 2.16)), Vector((s * 0.925, 0.08 + 0.88 * (i + 1), 2.16))
                P = [a.lerp(b, u) - Vector((0, 0, 0.13 * 4 * u * (1 - u))) for u in np.linspace(0, 1, 13)]
                wire.append(P)
                for p in P[1::2]:
                    self._bulb(p + Vector((-s * 0.004, 0, -0.022)), m, n)
                    n += 1
        P = [Vector((x, 0.045, 2.545 - 0.10 * (1 - (x / 0.80) ** 2) * 0 - 0.035 * abs(S(x * 6)))) for x in np.linspace(-0.62, 0.62, 25)]
        wire.append(P)
        for p in P[1::3]:
            self._bulb(p + Vector((0, 0.006, -0.022)), m, n)
            n += 1
        E.tubes("fl_wire", [np.array(p) for p in wire], 0.0022, m["ear"])
        for k in range(9):
            x = -0.52 + 0.13 * k
            holly("ha_holly", m, None, tr((x, 0.050, DH + 0.50 + 0.012 * S(k * 2))) @ rot(-PI / 2 - 0.3, 4, "X") @ rot(k * 1.1, 4, "Z"), 4, 1.15, 20 + k)

    def _bulb(self, p, m, n):
        o = D.loft("fl_bulb", [[(p.x + C(a) * q, p.y + S(a) * q, p.z + z) for a in [2 * PI * i / 14 for i in range(14)]] for z, q in ((0.018, 0.004), (0.010, 0.0085), (-0.002, 0.0100), (-0.014, 0.0070), (-0.022, 0.0010))], m["bulb"][n % 5], None)
        o.visible_diffuse, o.visible_shadow = False, False

    def set(self, t, k=1.0, fairy=1.0, open_=0.0, flap=0.0, flapo=None, latch=0.0, tel=None, shake=0.0):
        """k: ceiling lamp. fairy: the little lights. open_ in degrees. flap: the letterbox, 0..1."""
        m = self.m
        self.d.rotation_euler = (0, 0, math.radians(open_ + shake))
        self.flaps[0].rotation_euler.x = math.radians(78 * flap)
        self.flaps[1].rotation_euler.x = math.radians(78 * (flap if flapo is None else flapo))
        self.latch.rotation_euler.y = PI / 2 * latch
        fl = 1 + 0.02 * S(7 * t) + 0.015 * S(17 * t)
        self.lamp.data.energy, self.back.data.energy = 40 * k * fl, 12 * k
        m["globek"].inputs["Emission Strength"].default_value = 4.0 * k * fl
        m["warmk"].inputs["Emission Strength"].default_value = 1.0 * k
        for i, b in enumerate(m["bulbk"]):
            b.inputs["Emission Strength"].default_value = 3.4 * fairy * (1 + 0.10 * S(1.3 * t + i))
        for i, o in enumerate(self.fairy):
            o.data.energy = 3.6 * fairy
        self.hang(tel, t)


# ---------------------------------------------------------------- the street, the valley
def ground(x):
    """How high the street lies: level at our door, then up the hill to the right."""
    x = np.asarray(x, float)
    q = np.maximum(0, np.abs(x) - 2.0)
    return -0.15 + np.sign(x) * 0.075 * q * np.clip(q / 3, 0, 1)


class Street:
    W_ = 4.70

    def __init__(self, m, rng, sc):
        self.m = m
        f = lambda u, v: (-32 + 64 * u, -7.0 + 6.66 * v, ground(-32 + 64 * u) + 0.026 * V.nz(-32 + 64 * u, 6.66 * v, 0.9) + 0.012 * V.nz(-32 + 64 * u, 6.66 * v, 2.7, 3) + 0.13 * np.clip((0.55 - np.abs(6.66 * v - 6.66)) / 0.55, 0, 1) ** 2 * (np.abs(-32 + 64 * u) > 0.85)    # noqa: E731
                          + 0.16 * np.clip((0.9 - 6.66 * v) / 0.9, 0, 1) ** 2)
        V.grid("sn_ground", 640, 90, f, m["snow"])
        bx("st_step", (0, -0.60, -0.075), (1.25, 0.50, 0.15), m["slate"], None, 0.012)
        V.grid("sn_step", 40, 18, lambda u, v: (-0.60 + 1.2 * u, -0.84 + 0.42 * v, 0.004 + 0.022 * np.clip(np.minimum(np.minimum(u, 1 - u) * 8, v * 5), 0, 1) ** 0.5 + 0.003 * V.nz(u * 9, v * 4, 1.0)), m["snow"])
        self._front(m)
        self.lit = [V.emit(f"st_win{k}", (1.0, 0.56 + 0.05 * k, 0.22 + 0.05 * k), 1.6) for k in range(3)]
        for q, _ in self.lit:
            BI.air(q, AIR * 0.6, 0.9)
        self.dark = D.mat("st_dark", (0.020, 0.026, 0.040), 0.12)
        BI.air(self.dark, AIR, 0.97)
        for k in range(-6, 7):
            if k:
                self._house(m, k, random.Random(40 + k))
        # the wall on the far side, and the hill across the valley
        rocks = [D.rock_mesh(random.Random(70 + k), m["stone"], 0.80) for k in range(4)]
        x = -20.0
        while x < 24:
            z = float(ground(x))
            for h in (0.10, 0.31, 0.52):
                D.put(rng.choice(rocks), x + rng.uniform(-0.04, 0.04), -6.9 + rng.uniform(-0.03, 0.03), z + h, (0.23, 0.22, 0.115), rng.uniform(-0.1, 0.1)).name = "st_rock"
            x += 0.40
        V.grid("sn_wall", 300, 8, lambda u, v: (-20 + 44 * u, -7.14 + 0.48 * v, ground(-20 + 44 * u) + 0.62 + 0.085 * np.sin(PI * v) ** 0.5 + 0.02 * V.nz(u * 60, v, 1.0)), m["snow"])
        hill = lambda x, y: -26 + 62 * np.clip((-y - 45) / 120, 0, 1) ** 0.85 + 7 * np.sin(x * 0.021 + 1.0) * np.clip((-y - 45) / 120, 0, 1) + 3 * V.nz(x, y, 0.03)    # noqa: E731
        V.grid("st_hill", 120, 60, lambda u, v: (-190 + 380 * u, -30 - 190 * v, hill(-190 + 380 * u, -30 - 190 * v)), m["hill"])
        vs, fs = [], []
        r = np.random.default_rng(3)
        for row, y in enumerate((-66, -74, -83, -93, -104)):    # the lights of the other villages: rows of windows along the slope
            x = -120.0 + 9 * row
            while x < 120:
                if r.random() < 0.55:
                    n = r.integers(3, 9)
                    for i in range(n):
                        if r.random() < 0.7:
                            q = x + i * 1.9
                            z = float(hill(np.array([q]), np.array([y]))[0]) + 1.4 + 0.5 * r.random()
                            b, w = len(vs), 0.21
                            vs += [(q - w, y + 1.5, z - w), (q + w, y + 1.5, z - w), (q + w, y + 1.5, z + w), (q - w, y + 1.5, z + w)]
                            fs.append((b, b + 1, b + 2, b + 3))
                    x += n * 1.9
                x += r.uniform(5, 16)
        E.solid("st_dots", vs, fs, m["dots"], None, False)
        self._pit(m)
        # a street lamp
        X, Y = 3.35, -5.2
        z = float(ground(X))
        D.loft("st_post", [[(X + C(a) * q, Y + S(a) * q, z + h) for a in [2 * PI * i / 16 for i in range(16)]] for h, q in ((0, 0.10), (0.5, 0.09), (0.55, 0.055), (2.9, 0.040), (2.95, 0.07), (3.0, 0.05))], m["iron"], None)
        D.loft("st_lgl", [[(X + C(a) * q, Y + S(a) * q, z + h) for a in [PI / 4 + 2 * PI * i / 4 for i in range(4)]] for h, q in ((3.02, 0.10), (3.40, 0.17))], m["lampg"], None).visible_shadow = False
        D.loft("st_lcap", [[(X + C(a) * q, Y + S(a) * q, z + h) for a in [PI / 4 + 2 * PI * i / 4 for i in range(4)]] for h, q in ((3.40, 0.20), (3.55, 0.07), (3.62, 0.01))], m["iron"], None)
        self.at = Vector((X, Y, z + 3.2))
        self.lamp = lamp("st_lamp", "POINT", (1.0, 0.66, 0.34), 130, 0.12)
        self.lamp.location = self.at
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1.0)
        self.moon = bpy.context.object
        self.moon.name, self.moon.visible_shadow, self.moon.visible_diffuse, self.moon.visible_glossy = "st_moon", False, False, False
        self.moon.data.materials.append(m["moon"]), self.moon.data.polygons.foreach_set("use_smooth", np.ones(len(self.moon.data.polygons), bool))
        self._paws(m)

    def _front(self, m):
        """Our own house from outside: stone round the red door and one window."""
        st, w = m["stone"], self.W_
        b = lambda x0, x1, z0, z1: V.box("st_own", ((x0 + x1) / 2, YF + 0.14, (z0 + z1) / 2), (x1 - x0, 0.28, z1 - z0), st, 0)    # noqa: E731
        o = HW + 0.045
        b(-w / 2, -o, -0.5, 5.0), b(o, 0.98, -0.5, 5.0), b(0.98, 1.92, -0.5, 0.90), b(0.98, 1.92, 2.15, 5.0), b(1.92, w / 2, -0.5, 5.0), b(-o, o, DH + 0.42, 5.0)
        it = []
        for s in (-1, 1):
            z, j = -0.1, 0
            while z < DH + 0.40:
                it.append((tr((s * (o + (0.10 if j % 2 else 0.065)), YF + 0.02, z + 0.056)), (0.20 if j % 2 else 0.13, 0.10, 0.105)))
                z, j = z + 0.112, j + 1
        for k in range(11):
            it.append((tr((-0.55 + 0.11 * k, YF + 0.02, DH + 0.53)), (0.103, 0.10, 0.22)))
        for s, x in ((-1, 0.98), (1, 1.92)):
            for j in range(12):
                it.append((tr((x + s * (0.09 if j % 2 else 0.055), YF + 0.02, 0.92 + 0.112 * j)), (0.18 if j % 2 else 0.11, 0.10, 0.105)))
        for k in range(11):
            it.append((tr((0.95 + 0.10 * k, YF + 0.02, 2.25)), (0.094, 0.10, 0.20)))
        BI.slabs("st_brick", it, m["brick"], None, 0.004, 9)
        V.box("st_pane", (1.45, YF + 0.10, 1.52), (0.94, 0.02, 1.26), m["wina"], 0)
        boxes("st_bars", [(tr((x, YF + 0.08, 1.52)), (0.05, 0.05, 1.26)) for x in (1.00, 1.45, 1.90)] + [(tr((1.45, YF + 0.08, z)), (0.94, 0.05, 0.05)) for z in (0.92, 1.52, 2.13)], m["ceil"])
        bx("st_sill", (1.45, YF - 0.05, 0.865), (1.14, 0.22, 0.07), m["slate"], None, 0.01)
        self._cap(m, 0.90, 2.00, YF - 0.15, YF + 0.04, 0.90, 0.05)
        self._roof(m, 0, 0)

    def _cap(self, m, x0, x1, y0, y1, z, h):
        V.grid("sn_cap", 40, 9, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z + h * (np.clip(np.minimum(np.minimum(u, 1 - u) * 10, np.minimum(v, 1 - v) * 3.2), 0, 1) ** 0.5) + 0.008 * V.nz(u * 9, v * 2, 1.0)), m["snow"])

    def _roof(self, m, x, z):
        w, d, up = self.W_, 6.0, 1.9
        self._cap(m, x - w / 2 - 0.02, x + w / 2 + 0.02, YF - 0.28, YF + 0.05, z + 4.93, 0.14)
        V.box("st_gut", (x, YF - 0.12, z + 4.90), (w, 0.30, 0.08), m["slate"], 0.01)
        V.grid("sn_roof", 50, 30, lambda u, v: (x - w / 2 + w * u, YF - 0.22 + (d / 2) * v, z + 5.00 + up * v + 0.05 * V.nz(u * 5 + x, v * 3, 0.9)), m["snow"])
        V.box("st_chim", (x + w / 2, YF + d / 2, z + 5.0 + up + 0.25), (0.75, 0.80, 1.5), m["stone"], 0.02)
        self._cap(m, x + w / 2 - 0.40, x + w / 2 + 0.40, YF + d / 2 - 0.42, YF + d / 2 + 0.42, z + 5.0 + up + 1.0, 0.09)
        for q in (-0.2, 0.2):
            D.loft("st_pot", [[(x + w / 2 + q + C(a) * r_, YF + d / 2 + S(a) * r_, z + 5.0 + up + h) for a in [2 * PI * i / 16 for i in range(16)]] for h, r_ in ((1.0, 0.12), (1.35, 0.10), (1.40, 0.13), (1.42, 0.09))], m["brick"], None)

    def _house(self, m, k, r):
        x, w = self.W_ * k, self.W_
        z = float(ground(x)) + 0.15
        V.box("st_body", (x, YF + 3.0, z + 2.0), (w, 6.0, 6.0), m["stone"], 0)
        gl = lambda p: self.dark if r.random() > p else r.choice(self.lit)[0]    # noqa: E731
        it, bars = [], []
        for cx, cz, ww, hh, mt in ((x + 1.35, z + 1.52, 0.94, 1.26, gl(0.75)), (x - 1.15, z + 3.75, 0.80, 1.10, gl(0.45)), (x + 1.25, z + 3.75, 0.80, 1.10, gl(0.45))):
            V.box("st_pane", (cx, YF - 0.005, cz), (ww, 0.02, hh), mt, 0)
            bars += [(tr((cx + q * ww / 2, YF - 0.02, cz)), (0.05, 0.05, hh)) for q in (-1, 0, 1)] + [(tr((cx, YF - 0.02, cz + q * hh / 2)), (ww, 0.05, 0.05)) for q in (-1, 0, 1)]
            for s in (-1, 1):
                for j in range(int(hh / 0.112) + 1):
                    it.append((tr((cx + s * (ww / 2 + (0.09 if j % 2 else 0.055)), YF, cz - hh / 2 + 0.03 + 0.112 * j)), (0.18 if j % 2 else 0.11, 0.09, 0.105)))
            for j in range(10):
                it.append((tr((cx - ww / 2 - 0.05 + (ww + 0.1) * (j + 0.5) / 10, YF, cz + hh / 2 + 0.11)), ((ww + 0.1) / 10 - 0.007, 0.09, 0.20)))
            bx("st_sill", (cx, YF - 0.05, cz - hh / 2 - 0.03), (ww + 0.2, 0.20, 0.07), m["slate"], None, 0.01)
            self._cap(m, cx - ww / 2 - 0.10, cx + ww / 2 + 0.10, YF - 0.14, YF + 0.02, cz - hh / 2 + 0.005, 0.05)
        BI.slabs("st_brick", it, m["brick"], None, 0.004, 9 + k)
        boxes("st_bars", bars, m["ceil"])
        bx("st_door", (x - 0.35, YF - 0.01, z + 1.0), (0.92, 0.05, 2.04), (m["green"], m["coats"][0], m["coats"][3], m["wood"])[k % 4], None, 0.01)
        for s in (-1, 1):
            bx("st_dj", (x - 0.35 + s * 0.50, YF - 0.02, z + 1.03), (0.09, 0.09, 2.12), m["ceil"], None, 0.006)
        bx("st_dj", (x - 0.35, YF - 0.02, z + 2.08), (1.09, 0.09, 0.09), m["ceil"], None, 0.006)
        bx("st_step", (x - 0.35, YF - 0.22, z - 0.09), (1.15, 0.46, 0.14), m["slate"], None, 0.012)
        self._cap(m, x - 0.90, x + 0.20, YF - 0.44, YF - 0.02, z - 0.02, 0.035)
        self._roof(m, x, z)

    def _pit(self, m):
        """The winding wheel of the colliery on the other side."""
        c = Vector((-15.0, -62.0, -6.0))
        L = []
        for s in (-1, 1):
            for q in (-1, 1):
                L.append([c + Vector((s * 3.0, q * 2.2, 0)), c + Vector((s * 1.1, q * 1.2, 18.0))])
            for j in range(6):
                u, v = j / 6, (j + 1) / 6
                a = lambda e, u_: c + Vector((s * (3.0 - 1.9 * u_), e * (2.2 - 1.0 * u_), 18 * u_))    # noqa: E731
                L += [[a(-1, u), a(1, v)], [a(1, u), a(-1, v)]]
        for j in range(6):
            u, v = j / 6, (j + 1) / 6
            b = lambda e, u_: c + Vector((e * (3.0 - 1.9 * u_), 2.2 - 1.0 * u_, 18 * u_))    # noqa: E731
            L += [[b(-1, u), b(1, v)], [b(1, u), b(-1, v)], [b(-1, v), b(1, v)]]
        L.append([c + Vector((1.1, 1.2, 17.5)), c + Vector((11.0, 1.2, 0))])
        E.tubes("st_pitf", [np.array([tuple(p) for p in q]) for q in L], 0.17, m["iron"])
        o = c + Vector((0, 1.4, 20.0))
        W_ = [[o + Vector((C(a) * 2.7, 0, S(a) * 2.7)) for a in np.linspace(0, 2 * PI, 49)]] + [[o, o + Vector((C(a) * 2.7, 0, S(a) * 2.7))] for a in np.linspace(0, 2 * PI, 9)[:-1]]
        E.tubes("st_pitw", [np.array([tuple(p) for p in q]) for q in W_], 0.13, m["iron"])

    def _paws(self, m):
        """The dog's way out of the door and over the street."""
        self.paws = H.empty("st_paws")
        vs, fs = [], []

        def dent(c, rx, ry, a, z):
            b = len(vs)
            vs.append((c[0], c[1], z + 0.0045))
            for i in range(14):
                q = 2 * PI * i / 14
                d = Vector((C(q) * rx, S(q) * ry)).to_3d()
                d.rotate(rot(a, 3, "Z").to_euler())
                vs.append((c[0] + d.x, c[1] + d.y, z + 0.0035))
            fs.extend([(b, b + 1 + i, b + 1 + (i + 1) % 14) for i in range(14)])
        self.path = lambda u: (0.26 + 0.55 * S(u * 2.2) + 0.9 * u * u, -0.95 - 5.6 * u)
        N = 34
        for k in range(N):
            u = k / (N - 1)
            (x, y), (x1, y1) = self.path(u), self.path(u + 0.01)
            a = math.atan2(y1 - y, x1 - x) - PI / 2
            s = 1 if k % 2 else -1
            p = Vector((x, y, 0)) + rot(a, 3, "Z") @ Vector((s * 0.060, 0.0, 0))
            U, W2 = (p.x + 32) / 64, (p.y + 7.0) / 6.66
            z = float(ground(p.x) + 0.026 * V.nz(np.array([p.x]), np.array([6.66 * W2]), 0.9)[0] + 0.012 * V.nz(np.array([p.x]), np.array([6.66 * W2]), 2.7, 3)[0]) + 0.004
            dent(p, 0.021, 0.018, a, z)
            for i, (dx, dy) in enumerate(((-0.024, 0.018), (-0.009, 0.034), (0.009, 0.034), (0.024, 0.018))):
                q = p + rot(a, 3, "Z") @ Vector((dx, dy, 0))
                dent(q, 0.0075, 0.0110, a - 0.35 * dx / 0.024, z)
        self.pawo = E.solid("sn_paws", vs, fs, m["print"], None)

    def set(self, t, moon=False, paws=False, lamp_=1.0):
        self.lamp.data.energy = 130 * lamp_
        self.m["lampgk"].inputs["Emission Strength"].default_value = 9.0 * lamp_
        self.moon.matrix_world = tr((9.0, -215.0, 78.0)) @ rot(0.7, 4, "Z") @ Matrix.Scale(17.0, 4) if moon else FAR
        self.pawo.matrix_world = Matrix.Identity(4) if paws else FAR


# ---------------------------------------------------------------- the children and the uncle
def children(m):
    base = dict(m, skin=m["kid"], linen=m["pillow"])
    girl = R.Girl(dict(base, hair=m["ginger"], dress=m["frock"], knit=m["jumper"]), "sg", False, False, dict(waves=7600), 3, 0.0013)
    girl.wear("waves", True)
    girl.jaw, girl.msm, girl.mop = Q.speech(girl.head, girl.hc)
    Q.curtain(girl.hair["waves"][0], girl.hc)
    boy = R.Girl(dict(base, knit=m["jumperb"], dress=m["jumperb"], hair=m["hairb"], linen=m["jumperb"]), "sb", False, False, dict(bun=300), 5, 0.0013)
    for o in {o.name: o for o in [boy.dress, boy.collar, *boy.cardi, *boy.short, *boy.hair["bun"]] + [o for lg in boy.legs for o in fam(lg) if o.type != "EMPTY"]}.values():
        bpy.data.objects.remove(o)
    boy.hair, boy.cardi, boy.short = {}, [], []
    boy.jaw, boy.msm, boy.mop = Q.speech(boy.head, boy.hc)
    DN._pyjamas(boy, dict(m, pyj=m["jumperb"]))
    for o in fam(boy.root):
        if o.name.startswith("h_pbut"):
            bpy.data.objects.remove(o)
        elif o.name.startswith("h_ppant"):
            o.data.materials[0] = m["coats"][0]
    girl.k, girl.big, boy.k, boy.big = SISK, SISB, BOYK, BOYB
    for g in (girl, boy):
        for o in g.head.children_recursive:
            if o.name.startswith(("w_eye", "h_eye")) and o.type == "EMPTY":
                o.scale = (1.24, 1.05, 1.24)
                o.location.y += 0.0015
    # a paper crown out of a cracker
    e = girl.crown = H.empty("cr_root", girl.head, girl.hc + Vector((0, 0.012, 0.088)))
    n, rows = 144, []
    for q in (0.0, 0.33, 0.66, 1.0):
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            h = 0.030 + 0.030 * abs(((a * 12 / (2 * PI)) % 1) * 2 - 1)
            w = 1 + 0.010 * S(12 * a) + 0.05 * q
            row.append((C(a) * 0.0955 * w, S(a) * 0.1130 * w, h * q + 0.003 * noise.noise((C(a) * 4, S(a) * 4, q * 2))))
        rows.append(row)
    D.loft("cr_paper", rows, m["crown"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0008
    return girl, boy


def uncle(m):
    u = W.Logger(m, "un", 1.10, "wool1", "pants", "flat", "felt", "brown", 0.55, 4, 3600)
    return u


def hips(g, M):
    """Both hands on the hips."""
    R3, k = M.to_3x3(), g.k
    return [B.grip(M @ (Vector((s * 0.205, 0.000, 0.985)) * k), R3 @ Vector((-s * 0.62, -0.55, -0.50)), R3 @ Vector((-s * 0.75, 0.45, 0.1))) for s in (-1, 1)]


def cheer(g, M, up=1.0):
    R3, k = M.to_3x3(), g.k
    return [B.grip(M @ (Vector((s * (0.30 + 0.05 * up), -0.06, 1.20 + 0.42 * up)) * k), R3 @ Vector((s * 0.25, -0.05, 1.0)), R3 @ Vector((0, -1, 0.1))) for s in (-1, 1)]

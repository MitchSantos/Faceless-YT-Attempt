"""EP103: the hall of an old wooden house, the engraving that hangs in it, and the same lawn outside, for real.
The picture hangs on the wall y = 0 and looks to -Y; the house front is the wall x = -1.55 (door, hall window); outside, the lawn runs to the gate at x = -14. Metres.
Yellow belongs to the pencil and to what is drawn with it. Nothing else is yellow: the lamps are rosy, the apples red, the flowers white."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import aframe as AF
import barbe as A
import bazyl as BZL
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import detail as D
import dogline as DL
import dresser as DR
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import machi as MA
import marche as MC
import rails as RA
import salar as SA
import savon as SV
import school as SC
import skogs as SK
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
RX0, RX1, RY0, RY1, RH = -1.55, 1.50, -3.40, 0.0, 2.50          # the hall
DOOR = (-1.40, -0.50, 2.02)                                     # our front door in the wall x = RX0: y0, y1, height
WIN = (-2.62, -1.80, 0.72, 1.98)                                # the hall window beside it
BATH = (0.30, 1.10, 2.00)                                       # the bathroom door in the wall y = RY0
PW, PH, PZ = 0.60, 0.75, 1.38                                   # the sheet, and the height of its middle
GZ = -0.30                                                      # the lawn lies two steps lower
GATE, TREE = V3((-14.0, 3.1, GZ)), V3((-8.2, -5.0, GZ))
STATES = ("empty", "spot", "knees", "tree", "apple", "door", "open", "smudge", "gate", "morn")


def nd(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


# ---------------------------------------------------------------- materials
def paperwall(name, a, b, c):
    """Wallpaper: bottle green, a small pale sprig every hand's breadth, the seams just visible."""
    m = D.mat(name, a, 0.86, tuple(0.86 * q for q in a), 14, 0.05)
    nt, p, N, L = nd(m)
    tc, sp = N("TexCoord"), N("SeparateXYZ")
    L(tc.outputs["Object"], sp.inputs[0])
    ad = N("Math")
    ad.operation = "ADD"
    L(sp.outputs[0], ad.inputs[0]), L(sp.outputs[1], ad.inputs[1])

    def ma(op, x, y=0.0):
        q = N("Math")
        q.operation = op
        for i, v in enumerate((x, y)):
            if hasattr(v, "links"):
                L(v, q.inputs[i])
            else:
                q.inputs[i].default_value = v
        return q.outputs[0]
    u, v = ma("DIVIDE", ad.outputs[0], 0.155), ma("DIVIDE", sp.outputs[2], 0.155)
    iv = ma("FLOOR", v)
    u2 = ma("ADD", u, ma("MULTIPLY", ma("MODULO", iv, 2.0), 0.5))
    fu, fv = ma("SUBTRACT", ma("FRACT", u2), 0.5), ma("SUBTRACT", ma("FRACT", v), 0.5)
    ang, rad = ma("ARCTAN2", fv, fu), ma("SQRT", ma("ADD", ma("MULTIPLY", fu, fu), ma("MULTIPLY", fv, fv)))
    pet = ma("ADD", 0.085, ma("MULTIPLY", ma("SINE", ma("MULTIPLY", ang, 5.0)), 0.045))
    fl = ma("LESS_THAN", rad, pet)
    st = ma("MULTIPLY", ma("LESS_THAN", ma("ABSOLUTE", ma("ADD", fu, ma("MULTIPLY", fv, 0.35))), 0.012), ma("MULTIPLY", ma("LESS_THAN", fv, 0.0), ma("GREATER_THAN", fv, -0.33)))
    m1, m2 = N("MixRGB"), N("MixRGB")
    src = p.inputs["Base Color"].links[0].from_socket
    L(st, m1.inputs["Fac"]), L(src, m1.inputs["Color1"])
    m1.inputs["Color2"].default_value = (*c, 1)
    L(fl, m2.inputs["Fac"]), L(m1.outputs[0], m2.inputs["Color1"])
    m2.inputs["Color2"].default_value = (*b, 1)
    L(m2.outputs[0], p.inputs["Base Color"])
    return m


def pencilmat(name, col, e=0.0, scale=60.0, thin=0.42):
    """Pencil: the grain of the paper shows through the line."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p, N, L = nd(m)
    tc, n, r = N("TexCoord"), N("TexNoise"), N("ValToRGB")
    L(tc.outputs["Object"], n.inputs["Vector"])
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, 3.0
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = thin - 0.07, thin + 0.03
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.12, 0.12, 0.12, 1), (1, 1, 1, 1)
    L(n.outputs[0], r.inputs[0]), L(r.outputs[0], p.inputs["Alpha"])
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (*col, 1), 0.75
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*col, 1), e
    return m, p.inputs["Emission Strength"]


def mats():
    m = TG.moremats(BC.mats())
    n, g, met = D.mat, Q.gloss, BI._metal
    for q in STATES:
        m["mz_p_" + q] = SV.picture("mz_p_" + q, f"mezzo_{q}.jpg", "uv", 1.0, 0.82, False, 0.0)
    m["mz_hand"], m["mz_handp"] = SV.picture("mz_hand", "mezzo_hand.png", "uv", 1.0, 0.9, True, 0.0), SV.picture("mz_handp", "mezzo_hand.png", "uv", 1.0, 0.9, True, 0.0)
    b = m["mz_handp"].node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    m["mz_handp"].node_tree.links.remove(b.links[0])
    b.default_value = (0.42, 0.43, 0.44, 1)
    m["mz_wall"] = paperwall("mz_wall", (0.020, 0.062, 0.050), (0.300, 0.330, 0.310), (0.060, 0.130, 0.100))
    m["mz_wood"], m["mz_wood2"] = n("mz_wood", (0.480, 0.470, 0.450), 0.55, (0.430, 0.420, 0.400), 9, 0.05), n("mz_wood2", (0.400, 0.390, 0.372), 0.55, (0.350, 0.340, 0.325), 9, 0.05)
    m["mz_floor"], m["mz_ceil"] = BC.boards("mz_floor", (0.150, 0.056, 0.030), (0.090, 0.032, 0.017)), n("mz_ceil", (0.420, 0.415, 0.405), 0.95, (0.380, 0.375, 0.365), 3, 0.1)
    m["mz_door"], m["mz_doorb"] = g(n("mz_door", (0.012, 0.050, 0.078), 0.45, (0.009, 0.040, 0.062), 30, 0.06), 0.36, 0.4), g(n("mz_doorb", (0.360, 0.352, 0.338), 0.5, (0.320, 0.312, 0.300), 12, 0.05), 0.42, 0.4)
    m["mz_wal"], m["mz_waln"] = g(n("mz_wal", (0.058, 0.024, 0.012), 0.5, (0.036, 0.014, 0.007), 28, 0.15), 0.30, 0.5), n("mz_waln", (0.105, 0.046, 0.024), 0.55, (0.070, 0.030, 0.015), 22, 0.12)
    m["mz_back"] = n("mz_back", (0.200, 0.165, 0.140), 0.9, (0.150, 0.122, 0.102), 7, 0.12)
    m["mz_string"], m["mz_mat"] = n("mz_string", (0.300, 0.270, 0.240), 0.9), n("mz_mat", (0.560, 0.555, 0.540), 0.9, (0.520, 0.515, 0.500), 60, 0.04)
    m["mz_brass"] = met(n("mz_brass", (0.400, 0.255, 0.140), 0.32, (0.300, 0.190, 0.100), 60, 0.05), 0.9)
    m["mz_iron"] = met(n("mz_iron", (0.060, 0.060, 0.064), 0.45, (0.045, 0.045, 0.048), 80, 0.1), 0.8)
    m["mz_shade"], q = V.emit("mz_shade", (1.0, 0.60, 0.44), 1.0)
    m["_shade"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.62, 0.42, 0.34, 1)
    m["mz_tile"], m["mz_bath"] = Q.tiles("mz_tile", (0.460, 0.470, 0.470), (0.060, 0.100, 0.120), 0.30, 0.25), n("mz_bath", (0.420, 0.520, 0.520), 0.7, (0.390, 0.485, 0.485), 6, 0.05)
    m["mz_pyj"] = VD.stripes("mz_pyj", ((0.420, 0.050, 0.075), (0.420, 0.050, 0.075), (0.420, 0.050, 0.075), (0.560, 0.350, 0.330)), 0.115, "X", 0.4)
    m["mz_pyjd"], m["mz_btn"] = n("mz_pyjd", (0.150, 0.016, 0.030), 0.85, (0.120, 0.012, 0.024), 60, 0.2), n("mz_btn", (0.520, 0.480, 0.450), 0.4)
    m["mz_rug"], m["mz_rug2"] = BC.rings("mz_rug", ((0.180, 0.030, 0.022), (0.020, 0.034, 0.070), (0.330, 0.250, 0.210), (0.070, 0.016, 0.014))), n("mz_rug2", (0.090, 0.022, 0.020), 0.95)
    m["mz_yel"], m["mz_yelt"] = g(n("mz_yel", (0.820, 0.470, 0.004), 0.35, (0.740, 0.420, 0.003), 40, 0.05), 0.28, 0.5), n("mz_yelt", (0.700, 0.460, 0.150), 0.6)
    m["mz_rub"], m["mz_fer"] = n("mz_rub", (0.520, 0.130, 0.120), 0.85, (0.450, 0.105, 0.098), 90, 0.3), met(n("mz_fer", (0.420, 0.420, 0.430), 0.3), 0.9)
    m["mz_line"], m["_line"] = pencilmat("mz_line", (0.860, 0.500, 0.004), 0.10, 95.0, 0.41)
    m["mz_big"], m["_big"] = pencilmat("mz_big", (0.900, 0.520, 0.003), 0.55, 95.0, 0.40)
    m["mz_cloth"] = n("mz_cloth", (0.050, 0.052, 0.058), 0.95, (0.034, 0.035, 0.040), 40, 0.4)
    m["mz_foam"], m["mz_brush"] = n("mz_foam", (0.780, 0.790, 0.790), 0.5), g(n("mz_brush", (0.030, 0.250, 0.300), 0.3), 0.2, 0.5)
    m["mz_crumb"], m["mz_smug"] = n("mz_crumb", (0.180, 0.110, 0.110), 0.9), n("mz_smug", (0.030, 0.031, 0.034), 0.95)
    m["mz_turf"] = DR.turf("mz_turf")
    m["mz_path"] = n("mz_path", (0.340, 0.320, 0.300), 0.95, (0.220, 0.205, 0.190), 26, 0.6)
    m["mz_road"] = n("mz_road", (0.070, 0.070, 0.074), 0.9, (0.050, 0.050, 0.053), 8, 0.3)
    m["mz_blade"] = n("mz_blade", (0.060, 0.115, 0.024), 0.8, (0.036, 0.080, 0.016), 3, 0.0)
    m["mz_hedge"], m["mz_hedged"] = n("mz_hedge", (0.030, 0.072, 0.024), 0.8, (0.016, 0.042, 0.014), 5, 0.0), n("mz_hedged", (0.008, 0.020, 0.008), 0.95)
    m["mz_white"] = g(n("mz_white", (0.620, 0.620, 0.600), 0.5, (0.540, 0.540, 0.520), 10, 0.08), 0.45, 0.3)
    m["mz_bark"], m["mz_leaf"] = n("mz_bark", (0.075, 0.056, 0.042), 0.95, (0.040, 0.029, 0.021), 12, 0.8), n("mz_leaf", (0.050, 0.110, 0.028), 0.75, (0.026, 0.068, 0.016), 4, 0.0)
    m["mz_apple"] = g(n("mz_apple", (0.420, 0.030, 0.018), 0.35, (0.300, 0.018, 0.012), 14, 0.05), 0.25, 0.5)
    m["mz_far"], m["mz_step"] = n("mz_far", (0.040, 0.070, 0.045), 0.95, (0.026, 0.050, 0.032), 1.4, 0.0), n("mz_step", (0.300, 0.300, 0.295), 0.85, (0.250, 0.250, 0.245), 14, 0.2)
    m["mz_night"], q = V.emit("mz_night", (0.045, 0.070, 0.150), 1.0)
    m["mz_coat"], m["mz_coat2"], m["mz_boot"] = n("mz_coat", (0.045, 0.060, 0.110), 0.8, (0.034, 0.046, 0.086), 30, 0.2), n("mz_coat2", (0.200, 0.060, 0.034), 0.85, (0.150, 0.044, 0.026), 30, 0.2), g(n("mz_boot", (0.120, 0.020, 0.022), 0.4), 0.3, 0.5)
    for k in ("mz_leaf", "mz_blade", "mz_hedge"):
        p = m[k].node_tree.nodes["Principled BSDF"]
        p.inputs["Transmission Weight"].default_value = 0.0
    return m


# ---------------------------------------------------------------- pencil lines
class Lines:
    """The dog, on a unit square in the plane x, z (looking to -Y). draw(u): only the first part of it, 0..1; .tip is where the pencil is. set(matrix)"""

    def __init__(self, m, name, key, pose="stand", r=0.0085, flat=0.35, seed=4):
        st = DL.dog(pose, seed)
        self.tot = sum(len(P) for _, _, P in st)
        vs, fs, ring, s0 = [], [], [], 0
        k, a = 6, 2 * PI * np.arange(6) / 6
        self.P = np.concatenate([P for _, _, P in st])
        rr = random.Random(seed)
        for kind, w, P in st:
            n = len(P)
            d = np.gradient(P, axis=0)
            d /= np.maximum(1e-9, np.linalg.norm(d, axis=1))[:, None]
            nx, nz = -d[:, 1], d[:, 0]
            q = r * w * (0.86 + 0.22 * np.interp(np.arange(n), np.linspace(0, n, 9), [rr.random() for _ in range(9)])) * np.minimum(1, 0.45 + 0.25 * np.minimum(np.arange(n), np.arange(n)[::-1]))
            lay = rr.uniform(-1, 1) * r * 0.25
            v = np.stack([P[:, 0, None] + nx[:, None] * q[:, None] * np.cos(a), lay + q[:, None] * np.sin(a) * flat, P[:, 1, None] + nz[:, None] * q[:, None] * np.cos(a)], 2)
            b = len(vs) * k if False else s0 * k
            for i in range(n - 1):
                for j in range(k):
                    fs.append((b + i * k + j, b + i * k + (j + 1) % k, b + (i + 1) * k + (j + 1) % k, b + (i + 1) * k + j))
            vs.append(v.reshape(-1, 3)), ring.append(np.repeat(np.arange(s0, s0 + n), k))
            s0 += n
        self.v, self.ring = np.concatenate(vs), np.concatenate(ring)
        self.o = E.solid(name, [tuple(q) for q in self.v], fs, m[key], None, True)
        self.u = None
        self.set()

    @property
    def tip(self):
        return self.at(self.u if self.u is not None else 1.0)

    def at(self, u):
        i = min(self.tot - 1, max(0, int(u * self.tot)))
        return V3((self.P[i, 0], 0.0, self.P[i, 1]))

    def draw(self, u):
        n = int(round(max(0.0, min(1.0, u)) * self.tot))
        if n == self.u:
            return
        self.u = n
        v = self.v.copy()
        hid = self.ring >= max(1, n)
        v[hid] = v[np.argmax(self.ring == max(0, n - 1))]
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()

    def set(self, M=None):
        self.o.matrix_world = FAR if M is None else M


class Cloth:
    """A corner of his coat."""

    def __init__(self, m, name, pose="stand"):
        P = DL.cloth(pose)
        c = P.mean(0)
        k = len(P)
        L = []
        for q, y in ((1.0, 0.004), (0.96, -0.005), (0.55, -0.012), (0.12, -0.012)):
            L.append([(c[0] + (p[0] - c[0]) * q, y + 0.004 * S(40 * p[0]), c[1] + (p[1] - c[1]) * q) for p in P])
        self.o = E.solid(name, [p for r in L for p in r], [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(3) for i in range(k)] + [tuple(3 * k + i for i in range(k))], m["mz_cloth"], None, False)
        self.set()

    def set(self, M=None):
        self.o.matrix_world = FAR if M is None else M


# ---------------------------------------------------------------- the picture
def on_paper(u, v, lift=0.0):
    """Paper units (x 0..1, y 0..1.25 down) to the frame's own metres."""
    return V3(((u - 0.5) * PW, -0.0125 - lift, (0.625 - v) * PW))


class Picture:
    """The engraving in its walnut frame. set(M or None for the nail, which state, dog None/"stand"/"run", how much of it is drawn)"""
    PLACE = dict(stand=(0.545, 0.835, 0.205), run=(0.300, 1.010, 0.215))      # where his paws are on the paper, and how big he is

    def __init__(self, m):
        e = self.e = H.empty("mz_pic")
        w, h, f = PW / 2, PH / 2, 0.048
        for (cx, cz, sx, sz) in ((0, h + f / 2, 2 * w + 2 * f, f), (0, -h - f / 2, 2 * w + 2 * f, f), (-w - f / 2, 0, f, 2 * h), (w + f / 2, 0, f, 2 * h)):
            bx("mz_fr", (cx, -0.006, cz), (sx, 0.034, sz), m["mz_wal"], e, 0.007)
        for (cx, cz, sx, sz) in ((0, h - 0.003, 2 * w, 0.010), (0, -h + 0.003, 2 * w, 0.010), (-w + 0.003, 0, 0.010, 2 * h), (w - 0.003, 0, 0.010, 2 * h)):
            bx("mz_fri", (cx, -0.0155, cz), (sx, 0.010, sz), m["mz_brass"], e, 0.002)
        for x in (-w - f, w + f):                               # corners that somebody once glued again
            for z in (-h - f, h + f):
                bx("mz_frc", (x * 0.985, -0.0242, z * 0.985), (0.026, 0.0024, 0.026), m["mz_brass"], e, 0.001)
        self.pic = {}
        for q in STATES:
            o = self.pic[q] = BL.sheet("mz_sheet_" + q, [[(-w, -0.0105, -h), (w, -0.0105, -h)], [(-w, -0.0105, h), (w, -0.0105, h)]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], m["mz_p_" + q], e)
            o.hide_render = True
        bx("mz_bk", (0, 0.0075, 0), (2 * w + 0.03, 0.006, 2 * h + 0.03), m["mz_back"], e, 0.0)
        for x in (-w - 0.018, w + 0.018):
            lathe("mz_eye", [(0.0001, 0.0), (0.006, 0.0), (0.006, 0.004), (0.0001, 0.005)], m["mz_brass"], e, (0, 0, 0), 12).matrix_local = tr((x, 0.0110, 0.20)) @ rot(-PI / 2, 4, "X")
        E.tubes("mz_str", [[V3((-w - 0.018 + (2 * w + 0.036) * i / 24, 0.0150, 0.20 + 0.15 * (1 - abs(i / 12 - 1)) ** 0.9 - 0.004)) for i in range(25)]], 0.0016, m["mz_string"], e, 6)
        bx("mz_lab", (0.05, 0.0112, -0.12), (0.16, 0.0008, 0.075), m["mz_mat"], e, 0.0)
        K_text(m, e)
        self.dog = {q: Lines(m, "mz_dog_" + q, "mz_line", q, 0.0088) for q in ("stand", "run")}
        self.rag = Cloth(m, "mz_rag", "run")
        self.o = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
        self.which = None
        self.set()

    def set(self, M=None, state="empty", dog=None, drawn=1.0):
        M = self.HOME if M is None else M
        self.e.matrix_world = M
        if state != self.which:
            for k, o in self.pic.items():
                o.hide_render = k != state
            self.which = state
        for k, q in self.dog.items():
            q.set(None if k != dog else M @ self.dogM(k))
            q.draw(drawn if k == dog else 1.0)
        self.rag.set(M @ self.dogM("run") @ tr((0, -0.012, 0)) if dog == "run" else None)

    def dogM(self, k):
        u, v, s = self.PLACE[k]
        p = on_paper(u, v, 0.0012)
        return tr(p) @ Matrix.Scale(s * PW, 4) @ tr((-0.75, 0, 0))

    HOME = tr((0, -0.030, PZ))


def K_text(m, e):
    import car as K
    K.text("mz_txt", "OUR HOUSE", 0.017, m["mz_smug"], (0.05, 0.0118, -0.112), (PI / 2, 0, PI), e, 0.0003)
    K.text("mz_txt", "do not hang by the stairs", 0.0088, m["mz_smug"], (0.05, 0.0118, -0.134), (PI / 2, 0, PI), e, 0.0003)


class Pencil:
    """Yellow, six-sided, with a pink rubber. Its point is the origin, it stands along +Z. set(M)"""
    LONG = 0.172

    def __init__(self, m, name="mz_pen"):
        e = self.e = H.empty(name)
        lathe(name + "_l", [(0.0001, 0.0), (0.0007, 0.0020), (0.0012, 0.0058)], m["mz_line"], e, (0, 0, 0), 10)
        lathe(name + "_c", [(0.0011, 0.0050), (0.0037, 0.0200)], m["mz_yelt"], e, (0, 0, 0), 12)
        q = lathe(name + "_b", [(0.0036, 0.0195), (0.0040, 0.0210), (0.0040, 0.1500), (0.0039, 0.1510)], m["mz_yel"], e, (0, 0, 0), 6)
        for f in q.data.polygons:
            f.use_smooth = False
        lathe(name + "_f", [(0.0041, 0.1500), (0.0044, 0.1510), (0.0044, 0.1545), (0.0040, 0.1555), (0.0044, 0.1565), (0.0044, 0.1605), (0.0040, 0.1612)], m["mz_fer"], e, (0, 0, 0), 20)
        lathe(name + "_r", [(0.0040, 0.1605), (0.0041, 0.1680), (0.0034, 0.1712), (0.0001, 0.1722)], m["mz_rub"], e, (0, 0, 0), 20)
        self.o = [o for o in fam(e) if o.type == "MESH"]
        self.set()

    def set(self, M=None):
        self.e.matrix_world = FAR if M is None else M


class Marks:
    """The prints of long fingers, one after the other. set([(matrix, size)...], "ink" or "pale"): each hand lies in the plane of its matrix, fingers to +Y."""

    def __init__(self, m, n=10):
        self.q = {}
        for key, mt in (("ink", m["mz_hand"]), ("pale", m["mz_handp"])):
            L = self.q[key] = []
            for i in range(n):
                s = -1 if i % 2 else 1
                o = BL.sheet(f"mz_mark_{key}{i}", [[(-0.5 * s, -0.625, 0), (0.5 * s, -0.625, 0)], [(-0.5 * s, 0.625, 0), (0.5 * s, 0.625, 0)]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], mt, None)
                o.visible_shadow = False
                L.append(o)
        self.o = self.q["ink"] + self.q["pale"]
        self.set()

    def set(self, L=(), key="ink"):
        for k, q in self.q.items():
            for i, o in enumerate(q):
                o.matrix_world = L[i][0] @ Matrix.Scale(L[i][1], 4) if k == key and i < len(L) else FAR


class Wipe:
    """What the rubber leaves behind, row by row over the place where he kneels. set(matrix of the picture, how far); where(k): the rubber on the paper."""
    U0, U1, V0, V1, NX, NY = 0.322, 0.482, 0.442, 0.628, 14, 8

    def __init__(self, m):
        g = np.random.default_rng(3)
        self.v, uv, fs = [], [], []
        du, dv = (self.U1 - self.U0) / self.NX, (self.V1 - self.V0) / self.NY
        for j in range(self.NY):
            for i in range(self.NX):
                i_ = i if j % 2 == 0 else self.NX - 1 - i
                a, b = self.U0 + i_ * du, self.V0 + j * dv
                c = [(a - g.uniform(0, 0.4) * du, b - g.uniform(0, 0.15) * dv), (a + (1 + g.uniform(0, 0.4)) * du, b - g.uniform(0, 0.15) * dv), (a + (1 + g.uniform(0, 0.4)) * du, b + (1 + g.uniform(0, 0.15)) * dv), (a - g.uniform(0, 0.4) * du, b + (1 + g.uniform(0, 0.15)) * dv)]
                k = len(self.v)
                self.v += [tuple(on_paper(x, y, 0.0006 + 0.000004 * len(fs))) for x, y in c]
                uv += [(x, 1 - y / 1.25) for x, y in c]
                fs.append((k, k + 1, k + 2, k + 3))
        self.v = np.array(self.v)
        me = bpy.data.meshes.new("mz_wipe")
        me.from_pydata([tuple(q) for q in self.v], [], fs)
        L = me.uv_layers.new(name="UVMap")
        for q in me.loops:
            L.data[q.index].uv = uv[q.vertex_index]
        me.materials.append(m["mz_p_smudge"])
        self.o = bpy.data.objects.new("mz_wipe", me)
        bpy.context.scene.collection.objects.link(self.o)
        self.o.visible_shadow = False                           # the strokes lie on top of each other
        self.n = None
        self.set()

    def where(self, k):
        r = min(self.NY - 1e-6, max(0.0, k) * self.NY)
        j, x = int(r), r % 1.0
        x = x if j % 2 == 0 else 1 - x
        return self.U0 + (self.U1 - self.U0) * x, self.V0 + (self.V1 - self.V0) * (j + 0.5) / self.NY

    def set(self, M=None, k=0.0):
        self.o.matrix_world = FAR if M is None else M
        n = int(max(0.0, min(1.0, k)) * self.NX * self.NY)
        if n != self.n:
            self.n = n
            v = self.v.copy()
            v[4 * n:] = v[0]
            self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
            self.o.data.update()


# ---------------------------------------------------------------- the hall
def _pane(name, k=0.5):
    q = Q.pane(name, k)
    return q[0] if isinstance(q, tuple) else q


class Room:
    """set(on, lamp 0..1, door (radians it stands open), bath 0..1, hour)"""

    def __init__(self, m, sc):
        e = self.e = H.empty("mz_room")
        self.m = m
        tk = 0.16
        bx("mz_fl", ((RX0 + RX1) / 2, (RY0 + RY1) / 2 - 0.6, -0.03), (RX1 - RX0 + 0.3, RY1 - RY0 + 1.6, 0.06), m["mz_floor"], e, 0.0)
        bx("mz_ce", ((RX0 + RX1) / 2, (RY0 + RY1) / 2, RH + 0.05), (RX1 - RX0 + 0.4, RY1 - RY0 + 0.4, 0.1), m["mz_ceil"], e, 0.0)
        bx("mz_wa", ((RX0 + RX1) / 2, RY1 + tk / 2, RH / 2), (RX1 - RX0 + 2 * tk, tk, RH), m["mz_wall"], e, 0.0)
        bx("mz_wa", (RX1 + tk / 2, (RY0 + RY1) / 2, RH / 2), (tk, RY1 - RY0 + 0.1, RH), m["mz_wall"], e, 0.0)
        for y0, y1, z0, z1 in ((RY0 - 0.1, WIN[0], 0, RH), (WIN[0], WIN[1], 0, WIN[2]), (WIN[0], WIN[1], WIN[3], RH), (WIN[1], DOOR[0], 0, RH), (DOOR[0], DOOR[1], DOOR[2], RH), (DOOR[1], RY1 + 0.02, 0, RH)):
            bx("mz_wf", (RX0 - tk / 2, (y0 + y1) / 2, (z0 + z1) / 2), (tk, y1 - y0, z1 - z0), m["mz_wall"], e, 0.0)
        x0, x1, h = BATH
        for a, b, c, d in ((RX0 - 0.1, x0, 0, RH), (x1, RX1 + 0.1, 0, RH), (x0, x1, h, RH)):
            bx("mz_wb", ((a + b) / 2, RY0 - tk / 2, (c + d) / 2), (b - a, tk, d - c), m["mz_wall"], e, 0.0)
        # panelled wood up to the hip, a rail, a skirting board
        WZ = 0.86

        def wains(axis, at, a, b, side):
            n = max(1, round((b - a) / 0.42))
            f = lambda u, d, z: (u, at + side * d, z) if axis == "x" else (at + side * d, u, z)    # noqa: E731
            z_ = lambda s, d, z: (s, d, z) if axis == "x" else (d, s, z)    # noqa: E731
            bx("mz_wn", f((a + b) / 2, 0.006, WZ / 2), z_(b - a, 0.012, WZ), m["mz_wood2"], e, 0.0)
            bx("mz_wr", f((a + b) / 2, 0.022, WZ + 0.012), z_(b - a, 0.044, 0.034), m["mz_wood"], e, 0.006), bx("mz_wk", f((a + b) / 2, 0.014, 0.070), z_(b - a, 0.028, 0.140), m["mz_wood"], e, 0.005)
            for i in range(n + 1):
                bx("mz_ws", f(min(b - 0.03, max(a + 0.03, a + (b - a) * i / n)), 0.0135, 0.500), z_(0.060, 0.015, WZ - 0.14), m["mz_wood"], e, 0.003)
            for z in (0.180, WZ - 0.040):
                bx("mz_wt", f((a + b) / 2, 0.0123, z), z_(b - a, 0.013, 0.070), m["mz_wood"], e, 0.003)
        wains("x", RY1, RX0, RX1, -1), wains("y", RX1, RY0, RY1, -1), wains("y", RX0, RY0, WIN[0] - 0.09, 1), wains("y", RX0, WIN[1] + 0.09, DOOR[0] - 0.10, 1), wains("y", RX0, DOOR[1] + 0.10, RY1, 1)
        wains("x", RY0, RX0, BATH[0] - 0.10, 1), wains("x", RY0, BATH[1] + 0.10, RX1, 1)
        bx("mz_wn", (RX0 + 0.006, (WIN[0] + WIN[1]) / 2, 0.30), (0.012, WIN[1] - WIN[0] + 0.18, 0.60), m["mz_wood2"], e, 0.0)
        # the front door: casing, a fanlight, the leaf on its hinges
        y0, y1, h = DOOR
        for y in (y0 - 0.05, y1 + 0.05):
            bx("mz_dc", (RX0 - 0.045, y, h / 2), (0.25, 0.10, h), m["mz_wood"], e, 0.004)
        bx("mz_dc", (RX0 - 0.045, (y0 + y1) / 2, h + 0.055), (0.252, y1 - y0 + 0.24, 0.11), m["mz_wood"], e, 0.004), bx("mz_ds", (RX0 - 0.08, (y0 + y1) / 2, 0.004), (0.20, y1 - y0, 0.016), m["mz_wal"], e, 0.002)
        self.dor = H.empty("mz_dor", e, (RX0 - 0.030, y1 - 0.004, 0.014))        # the leaf runs from its hinge toward -Y; it opens into the hall
        lf = H.empty("mz_dorl", self.dor)
        lf.rotation_euler.z = -PI / 2
        BC.door_(lf, dict(m, bi_brass=m["mz_brass"]), "mz_door", y1 - y0 - 0.008, h - 0.020, "mz_dleaf", 0.044)
        # the window
        y0, y1, z0, z1 = WIN
        for y in (y0 - 0.045, y1 + 0.045):
            bx("mz_wc", (RX0 - 0.045, y, (z0 + z1) / 2), (0.25, 0.09, z1 - z0 + 0.02), m["mz_wood"], e, 0.004)
        bx("mz_wc", (RX0 - 0.045, (y0 + y1) / 2, z1 + 0.05), (0.252, y1 - y0 + 0.22, 0.10), m["mz_wood"], e, 0.004), bx("mz_wsl", (RX0 - 0.030, (y0 + y1) / 2, z0 - 0.018), (0.30, y1 - y0 + 0.24, 0.036), m["mz_wood"], e, 0.006)
        zc, yc = (z0 + z1) / 2, (y0 + y1) / 2
        for y in (y0 + 0.022, y1 - 0.022):
            bx("mz_wsh", (RX0 - 0.080, y, zc), (0.040, 0.044, z1 - z0), m["mz_wood"], e, 0.003)
        for z in (z0 + 0.026, zc, z1 - 0.024):
            bx("mz_wsh", (RX0 - 0.0803, yc, z), (0.041, y1 - y0, 0.048), m["mz_wood"], e, 0.003)
        bx("mz_wsm", (RX0 - 0.0805, yc, zc), (0.030, 0.020, z1 - z0), m["mz_wood"], e, 0.002)
        self.gl = bx("mz_glass", (RX0 - 0.083, yc, zc), (0.004, y1 - y0 - 0.06, z1 - z0 - 0.06), _pane("mz_pane", 0.04), e, 0.0)
        self.gl.visible_shadow = False
        # the bathroom door stands open, there is light in there
        x0, x1, h = BATH
        for x in (x0 - 0.045, x1 + 0.045):
            bx("mz_bc", (x, RY0 - 0.045, h / 2), (0.09, 0.25, h), m["mz_wood"], e, 0.004)
        bx("mz_bc", ((x0 + x1) / 2, RY0 - 0.045, h + 0.05), (x1 - x0 + 0.22, 0.252, 0.10), m["mz_wood"], e, 0.004)
        bx("mz_bf", ((x0 + x1) / 2, RY0 - 1.35, -0.012), (2.2, 2.42, 0.036), m["mz_tile"], e, 0.0), bx("mz_bw", ((x0 + x1) / 2, RY0 - 2.45, RH / 2), (2.4, 0.1, RH), m["mz_bath"], e, 0.0)
        for x in (x0 - 0.75, x1 + 0.75):
            bx("mz_bw", (x, RY0 - 1.35, RH / 2), (0.1, 2.4, RH), m["mz_bath"], e, 0.0)
        bx("mz_bce", ((x0 + x1) / 2, RY0 - 1.35, RH + 0.05), (2.4, 2.5, 0.1), m["mz_ceil"], e, 0.0)
        s = tr(((x0 + x1) / 2, RY0 - 2.12, 0))                  # a basin and a mirror
        lathe("mz_bs", [(0.001, 0.74), (0.15, 0.745), (0.215, 0.80), (0.235, 0.86), (0.225, 0.868), (0.20, 0.82), (0.12, 0.775), (0.001, 0.77)], m["mz_white"], e, s.translation, 40, False)
        lathe("mz_bs2", [(0.085, 0.0), (0.075, 0.05), (0.055, 0.3), (0.060, 0.74)], m["mz_white"], e, s.translation, 28, False)
        bx("mz_mir", ((x0 + x1) / 2, RY0 - 2.392, 1.42), (0.46, 0.012, 0.60), m["mz_mat"], e, 0.004)
        self.lb = BZ.lamp("mz_lb", "AREA", (0.92, 0.97, 1.0), 0.0, 0.7)
        self.lb.parent, self.lb.matrix_local = e, tr(((x0 + x1) / 2, RY0 - 1.1, RH - 0.06))
        # a small table with a lamp, to the right of the picture; the pencil lives there
        t = self.tab = H.empty("mz_tab", e, (0.86, -0.24, 0))
        bx("mz_tt", (0, 0, 0.735), (0.62, 0.36, 0.028), m["mz_wal"], t, 0.006), bx("mz_ta", (0, 0, 0.665), (0.55, 0.30, 0.110), m["mz_waln"], t, 0.004)
        bx("mz_td", (0, -0.1525, 0.665), (0.30, 0.010, 0.080), m["mz_wal"], t, 0.004), SA.BY_ball("mz_tk", 0.012, m["mz_brass"], t, 16, 12).__setattr__("location", (0, -0.168, 0.665))
        for x in (-0.255, 0.255):
            for y in (-0.130, 0.130):
                lathe("mz_tl", [(0.011, 0.0), (0.014, 0.02), (0.011, 0.10), (0.020, 0.34), (0.014, 0.52), (0.022, 0.60), (0.022, 0.72)], m["mz_waln"], t, (x, y, 0), 18)
        lathe("mz_lf", [(0.0001, 0.749), (0.070, 0.750), (0.074, 0.760), (0.030, 0.775), (0.018, 0.80), (0.036, 0.86), (0.040, 0.90), (0.018, 0.95), (0.012, 0.99), (0.012, 1.05), (0.0001, 1.052)], m["mz_brass"], t, (0.15, 0.05, 0), 30)
        o = lathe("mz_ls", [(0.140, 1.010), (0.135, 1.030), (0.098, 1.205), (0.096, 1.215)], m["mz_shade"], t, (0.15, 0.05, 0), 40, False)
        o.visible_shadow = False
        self.lt = BZ.lamp("mz_lt", "POINT", (1.0, 0.66, 0.46), 0.0, 0.07)
        self.lt.parent, self.lt.location = t, (0.15, 0.05, 1.10)
        # the clock, coats on hooks, boots, a stool, a rug
        c = H.empty("mz_clk", e, (0.92, -0.004, 1.86))
        c.rotation_euler.z = PI
        self.go = SC.clockface(dict(m, srail=m["mz_wal"], sface=m["mz_mat"], sink=m["mz_smug"], sred=m["mz_coat2"]), c, (0, 0, 0), 0.135)
        bx("mz_hk", (-1.0, -0.018, 1.60), (0.70, 0.030, 0.090), m["mz_wood"], e, 0.006)
        for i, x in enumerate((-1.24, -1.0, -0.76)):
            E.tubes("mz_ho", [[V3((x, -0.034, 1.60)), V3((x, -0.075, 1.585)), V3((x, -0.098, 1.60)), V3((x, -0.100, 1.625))]], 0.006, m["mz_iron"], e, 8)
            if i < 2:
                k = ("mz_coat", "mz_coat2")[i]
                rows = []
                for z, hw, dp in ((1.585, 0.030, 0.030), (1.565, 0.080, 0.050), (1.50, 0.135, 0.075), (1.30, 0.140, 0.085), (1.02 - 0.12 * i, 0.150, 0.095), (0.80 - 0.10 * i, 0.165, 0.095), (0.785 - 0.10 * i, 0.150, 0.080)):
                    rows.append([(x + hw * C(a) * (1 + 0.05 * S(5 * a + 3 * z)), -0.085 + dp * S(a) * (1 + 0.16 * S(7 * a + i)), z) for a in [2 * PI * j / 48 for j in range(48)]])
                D.loft("mz_ct", [r for r in _smooth(rows, 5)], m[k], e)
        for i, s in enumerate((-1, 1)):
            o = D.loft("mz_bt", _smooth([[(-1.12 + 0.075 * s + w_ * C(a), -0.17 - 0.06 * f_ + l_ * S(a), z) for a in [2 * PI * j / 30 for j in range(30)]] for z, w_, l_, f_ in ((0.004, 0.034, 0.098, 1), (0.030, 0.038, 0.102, 1), (0.070, 0.036, 0.090, 0.8), (0.11, 0.036, 0.050, 0.1), (0.24, 0.043, 0.050, 0.0), (0.245, 0.040, 0.047, 0.0))], 4), m["mz_boot"], e)
            del o
        st_ = self.stool = H.empty("mz_stool", e, (0, -1.02, 0))
        lathe("mz_sts", [(0.0001, 0.352), (0.150, 0.350), (0.165, 0.340), (0.166, 0.322), (0.150, 0.314), (0.0001, 0.312)], m["mz_waln"], st_, (0, 0, 0), 44)
        E.tubes("mz_stl", [[V3((0.10 * C(a), 0.10 * S(a), 0.318)), V3((0.155 * C(a), 0.155 * S(a), 0.0))] for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)], 0.0125, m["mz_wal"], st_, 12)
        o = Q.plane("mz_rg", 0.62 - 0.80, 0.62 + 0.80, 0.30 - 0.55, 0.30 + 0.55, 0.006, m["mz_rug"], 2, 2, e, True)
        o.location = (0.05 - 0.62, -1.35 - 0.30, 0.0)
        self.sto = [o for o in fam(st_) if o.type != "EMPTY"]
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE", "FONT")]
        self.v = None
        self.set()

    def set(self, on=False, lamp=0.0, door=0.0, bath=0.0, hour=20.5, stool=False):
        if on != self.v:
            show(self.obs, on)
            self.v = on
        show(self.sto, on and stool)
        self.lt.data.energy, self.m["_shade"].default_value = (24.0 * lamp, 0.12 + 1.0 * lamp) if on else (0.0, 0.0)
        self.lb.data.energy = 26.0 * bath if on else 0.0
        self.dor.rotation_euler.z = door
        self.go(hour)


def _smooth(rows, k):
    """More rings between a few given ones."""
    P = np.array(rows, float)
    n = len(P)
    out = []
    for i in range(n - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        for t in np.linspace(0, 1, k, endpoint=False):
            out.append(b + (c - b) * t + 0.25 * ((c - a) * t * (1 - t) ** 2 - (d - b) * t * t * (1 - t)))
    out.append(P[-1])
    return [[tuple(p) for p in r] for r in out]


# ---------------------------------------------------------------- the lawn, for real
def pathline(u):
    """The middle of the path: u = 0 at our steps, 1 at the gate."""
    x = -2.25 + (GATE.x + 2.25) * u
    y = -0.95 + (GATE.y + 0.95) * (u * u * (3 - 2 * u))
    return x, y


class Yard:
    """set(on). Built once: grass, path, the apple tree, hedge, gate, the road and the trees behind it."""

    def __init__(self, m):
        e = self.e = H.empty("mz_yard")
        rng = random.Random(3)
        nx, ny = 150, 120
        X, Y = np.meshgrid(np.linspace(-15.2, -1.60, nx), np.linspace(-13, 13, ny), indexing="ij")
        us = np.linspace(0, 1, 90)
        pl = np.array([pathline(u) for u in us])
        dd = np.min(np.hypot(X[..., None] - pl[:, 0], Y[..., None] - pl[:, 1]), 2)
        Z = GZ + 0.05 * np.sin(0.5 * X + 0.4 * Y) * np.clip((dd - 0.6) / 2, 0, 1) + 0.12 * np.exp(-((X - TREE.x) ** 2 + (Y - TREE.y) ** 2) / 1.2) - 0.012 * np.clip((0.62 - dd) / 0.1, 0, 1)
        self.z = lambda x, y: float(Z[int(np.clip((x + 15.2) / 13.6 * (nx - 1), 0, nx - 1)), int(np.clip((y + 13) / 26 * (ny - 1), 0, ny - 1))])
        o = SA.gridfast("mz_lawn", X, Y, Z, m["mz_turf"], dict(pth=np.exp(-((dd - 0.6) / 0.25) ** 2).astype(np.float32) * 0.5))
        o.parent = e
        pth = []
        for u in us:
            x, y = pathline(u)
            x2, y2 = pathline(min(1, u + 0.01) if u < 1 else 1.0)
            d = V3((x2 - x, y2 - y, 0)) if u < 1 else V3((-1, 0, 0))
            d.normalize()
            pth.append([(x + d.y * w_, y - d.x * w_, GZ + 0.006 + 0.012 * (1 - (w_ / 0.56) ** 2)) for w_ in np.linspace(-0.56, 0.56, 9)])
        K_ = E.solid("mz_pth", [p for r in pth for p in r], [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(89) for j in range(8)], m["mz_path"], e, True)
        del K_
        sp = []
        while len(sp) < 5200:
            x = -1.9 - 12.6 * rng.random() ** 1.25
            y = rng.uniform(-9.5, 9.5)
            if min(math.hypot(x - a, y - b) for a, b in pl[::6]) < 0.66 or math.hypot(x - TREE.x, y - TREE.y) < 0.35:
                continue
            sp.append((x, y, self.z(x, y) - 0.012, rng.uniform(0.35, 0.80), rng.uniform(0, 6.28)))
        W.scatter("mz_tf", D.tuft(rng, m["mz_blade"], 9, 0.15, 0.55), sp).parent = e
        for i, (w_, x) in enumerate(((1.30, -1.94), (1.70, -2.16))):     # two steps
            bx("mz_st", (x, -0.95, -0.075 - 0.10 * i - 0.05), (0.42, w_, 0.10 + 0.10 * (1 - i)), m["mz_step"], e, 0.012)
        # the tree: the same round crown as in the picture
        b = MA.bush(random.Random(7), dict(leaf=m["mz_hedge"]), 1500, (0.62, 0.52, 0.62))
        lf = b.copy()
        lf.materials.clear(), lf.materials.append(m["mz_leaf"])
        t = bpy.data.objects.new("mz_tree", RA.oak(random.Random(12), dict(m, bark=m["mz_bark"], leafx=m["mz_leaf"]), 4.2, 2.3, 40))
        bpy.context.scene.collection.objects.link(t)
        t.parent, t.location = e, TREE
        q = random.Random(5)
        cr, core, ap = [], [], []
        for i in range(34):
            a, h = 2 * PI * (i * 0.618 % 1), -1 + 2 * (i + 0.5) / 34
            r_ = math.sqrt(1 - h * h)
            c = (TREE.x + 1.70 * r_ * C(a), TREE.y + 1.70 * r_ * S(a), TREE.z + 3.05 + 1.05 * h)
            k = q.uniform(1.05, 1.40)
            cr.append((*c, k, q.uniform(0, 6.28))), core.append((TREE.x + 1.35 * r_ * C(a), TREE.y + 1.35 * r_ * S(a), TREE.z + 3.05 + 0.80 * h, 1.15, 0, 0))
            if h < 0.5:
                for _ in range(3):
                    u, v = q.uniform(-0.5, 0.5), q.uniform(-0.45, 0.35)
                    ap.append((TREE.x + (1.70 * r_ + 0.60) * C(a + u * 0.6), TREE.y + (1.70 * r_ + 0.60) * S(a + u * 0.6), c[2] + v - 0.10, q.uniform(0.85, 1.2), 0, 0))
        W.scatter("mz_crown", lf, cr).parent = e
        D.merged("mz_core", MA_ball(0.55, m["mz_hedged"]), core).parent = e
        me = MA_ball(0.048, m["mz_apple"])
        D.merged("mz_app", me, ap).parent = e
        D.merged("mz_app2", me, [(TREE.x + rng.uniform(-1.8, 1.8), TREE.y + rng.uniform(-1.8, 1.8), GZ + 0.06, rng.uniform(0.85, 1.1), 0, 0) for _ in range(9)]).parent = e
        # the hedge, the gate
        gy0, gy1 = GATE.y - 0.62, GATE.y + 0.62
        sp = []
        for y0, y1 in ((-13.0, gy0 - 0.15), (gy1 + 0.15, 13.0)):
            bx("mz_hg", (GATE.x, (y0 + y1) / 2, GZ + 0.48), (0.55, y1 - y0, 0.96), m["mz_hedged"], e, 0.10)
            y = y0 + 0.30
            while y < y1 - 0.2:
                sp.append((GATE.x + rng.uniform(-0.05, 0.05), y, GZ + 0.62 + rng.uniform(-0.05, 0.06), rng.uniform(0.92, 1.12), rng.uniform(0, 6.28))), sp.append((GATE.x, y + 0.25, GZ + 0.30, rng.uniform(0.8, 0.95), rng.uniform(0, 6.28)))
                y += 0.52
        W.scatter("mz_hd", b, sp).parent = e
        for y in (gy0, gy1):
            bx("mz_gp", (GATE.x, y, GZ + 0.62), (0.14, 0.14, 1.24), m["mz_white"], e, 0.008), bx("mz_gp", (GATE.x, y, GZ + 1.26), (0.19, 0.19, 0.045), m["mz_white"], e, 0.008)
            o = SA.BY_ball("mz_gb", 0.075, m["mz_white"], e, 24, 18)
            o.location = (GATE.x, y, GZ + 1.35)
        g = H.empty("mz_gate", e, (GATE.x + 0.02, gy1 - 0.08, GZ))      # it stands open, into the garden
        g.rotation_euler.z = 1.15
        for z in (0.26, 0.62, 0.98):
            bx("mz_gr", (0, -0.52, z), (0.030, 1.04, 0.065), m["mz_white"], g, 0.004)
        for i in range(8):
            bx("mz_gk", (0.024, -0.05 - 0.134 * i, 0.60), (0.020, 0.065, 1.08), m["mz_white"], g, 0.004)
        # the road and what is behind it
        bx("mz_rd", (-17.8, 0, GZ - 0.06), (6.2, 60, 0.08), m["mz_road"], e, 0.0), bx("mz_far", (-60, 0, GZ - 0.35), (79, 160, 0.5), m["mz_far"], e, 0.0)
        b2 = b.copy()
        b2.materials.clear(), b2.materials.append(m["mz_far"])
        sp = [(-27 - 9 * rng.random(), -36 + 1.5 * i + rng.uniform(-0.8, 0.8), 1.3 + rng.uniform(0, 1.9), rng.uniform(4.2, 6.6), rng.uniform(0, 6.28)) for i in range(50)]
        D.merged("mz_trc", MA_ball(0.5, m["mz_far"]), [(x, y, z, 0.95 * k, 0, 0) for x, y, z, k, _ in sp]).parent = e
        W.scatter("mz_trs", b2, sp).parent = e
        self.obs = [o for o in fam(e) if o.type in ("MESH", "CURVE")]
        self.v = None
        self.set()

    def set(self, on=False):
        if on != self.v:
            show(self.obs, on)
            self.v = on


def MA_ball(r, m):
    o = SA.BY_ball("mz_ab", r, m, None, 14, 10)
    me = o.data
    bpy.data.objects.remove(o)
    return me


# ---------------------------------------------------------------- people
def me_(m):
    """Me: two puffs of black hair, raspberry pyjamas."""
    p = VI._kid(m, "mzk", 0.80, "bz_sk2", "bz_hd2", "bz_nl2", "bz_iris", "bz_hair2", "mz_pyj", "mz_pyjd", "mz_pyj", True)
    VI._dress(p, m, "mz_pyj", BC.PYJ, "mz_pyjd", 0.0, 0.0, 1.05)
    lathe("mzk_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["mz_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball("mzk_bt", 0.0085, m["mz_btn"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    import ginkgo as GK
    GK.cuffs(p, m, "mz_pyjd")
    SK.benchlegs(p, m, "mz_pyj")
    # toothpaste
    f = p.foam = []
    r = random.Random(2)
    for i in range(26):
        a = -PI * (0.02 + 0.96 * r.random())
        q = 0.7 + 0.5 * r.random()
        o = SA.BY_ball("mzk_foam", 0.0045 + 0.0055 * r.random(), m["mz_foam"], p.h.head, 14, 10)
        x = 0.030 * q * C(a)
        o.location = (x, -0.0905 + 1.6 * x * x + 0.006 * r.random(), -0.058 + 0.018 * q * S(a))
        f.append(o)
    show(f, False)
    # and a pencil behind the ear, since the first picture
    p.pen = Pencil(m, "mzk_pen")
    p.pen.e.parent = p.h.head
    p.pen.e.matrix_parent_inverse = Matrix.Identity(4)
    p.pen.e.matrix_basis = tr((-0.093, -0.062, 0.030)) @ V3((-0.10, 1.0, 0.10)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(1.25, 4)
    return p


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd2"], nnail=m["bz_nl2"], pyj=m["mz_pyj"], pyja=m["mz_pyj"], band_=m["mz_pyjd"]), s)


class Brush:
    def __init__(self, m):
        e = self.e = H.empty("mz_tb")
        bx("mz_tbh", (0, 0, 0.0), (0.0065, 0.0050, 0.165), m["mz_brush"], e, 0.002), bx("mz_tbb", (0, -0.0075, 0.068), (0.0075, 0.0100, 0.026), m["mz_foam"], e, 0.001)
        self.o = [o for o in fam(e) if o.type == "MESH"]
        self.set()

    def set(self, M=None):
        self.e.matrix_world = FAR if M is None else M

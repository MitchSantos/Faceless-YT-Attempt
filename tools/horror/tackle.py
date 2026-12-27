"""EP90: a red station wagon, the lookout over the lake, Walt's boathouse, and a thing that looks like a hook.
x = 0: our driveway (the car at the origin, its nose to +Y, the house at x < -4); x = 1000: the lookout, the lake toward +Y;
x = 2000: the boathouse (inside x -2.6..2.6, y 0..6; the door in the wall y = 6); x = 3000: the road through the trees. Metres.
Red belongs to people. What is out there is only ever dark, wet, and in the way of the light."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import basso as BS
import bazyl as BA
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
import hunan as HU
import marche as MC
import nightcar as N
import ruban as RU
import salar as SA
import station as Q
import umi as U
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
LX, WX, RX = 1000.0, 2000.0, 3000.0
YF, YR, RW, RA, ZC = 1.52, -1.44, 0.335, 0.405, 0.335          # the axles, the wheels, the arches
BEL, ROOF = 0.93, 1.405
D0, D1, DC = 1.00, -0.18, -1.10                                 # front door from D0 to D1, back door from D1 to DC
POST = V3((0.955, 0.020, 0.850))                                # the front end of my door handle: that is where it hangs
SCR = (0.455, 0.540, 0.625, 0.710, 0.795)                       # five scratches


# ---------------------------------------------------------------- materials
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


def _maths(N_, L_):
    def ma(op, a, b=None, clamp=False):
        q = N_("Math")
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                L_(v, q.inputs[i])
        return q.outputs[0]
    return ma


def val(N_, v):
    q = N_("Value")
    q.outputs[0].default_value = v
    return q.outputs[0]


def veil(name, col=(0.30, 0.42, 0.62), drops=1.0, rag=0.42):
    """Glass that is steamed up, with the night behind it. Something in front of it is only the place where the light is not.
    Returns (material, dict of sockets): fog 0..1 how blind the glass is, e how bright the night, y z where it stands, ry rz how big it is."""
    m, nt, p, N_, L_ = _nodes(name)
    ma = _maths(N_, L_)
    k = {q: val(N_, v) for q, v in dict(fog=0.0, e=1.0, y=-90.0, z=1.2, ry=0.6, rz=0.8).items()}
    g, sp, n1, n2 = N_("NewGeometry"), N_("SeparateXYZ"), N_("TexNoise"), N_("TexNoise")
    L_(g.outputs["Position"], sp.inputs[0]), L_(g.outputs["Position"], n1.inputs["Vector"]), L_(g.outputs["Position"], n2.inputs["Vector"])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 7.0, 4.0
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 150.0, 2.0
    a, b = ma("DIVIDE", ma("SUBTRACT", sp.outputs[1], k["y"]), k["ry"]), ma("DIVIDE", ma("SUBTRACT", sp.outputs[2], k["z"]), k["rz"])
    d = ma("SQRT", ma("ADD", ma("MULTIPLY", a, a), ma("MULTIPLY", b, b)))
    d = ma("ADD", d, ma("MULTIPLY", ma("SUBTRACT", n1.outputs["Fac"], 0.5), rag))
    mr = N_("MapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.82, 1.18
    L_(d, mr.inputs["Value"])
    up = ma("ADD", 0.62, ma("MULTIPLY", ma("SUBTRACT", sp.outputs[2], 0.9), 0.75))
    e = ma("MULTIPLY", ma("MULTIPLY", mr.outputs[0], up), k["e"])
    e = ma("MULTIPLY", e, ma("ADD", 0.86, ma("MULTIPLY", n2.outputs["Fac"], 0.28 * drops)))
    em, tp, gl, m1, m2 = N_("Emission"), N_("BsdfTransparent"), N_("BsdfGlossy"), N_("MixShader"), N_("MixShader")
    em.inputs["Color"].default_value = (*col, 1)
    L_(e, em.inputs["Strength"])
    tp.inputs["Color"].default_value, gl.inputs["Roughness"].default_value = (0.90, 0.95, 0.95, 1), 0.02
    m1.inputs["Fac"].default_value = 0.09
    L_(tp.outputs[0], m1.inputs[1]), L_(gl.outputs[0], m1.inputs[2])
    f = ma("MULTIPLY", k["fog"], ma("ADD", 0.90, ma("MULTIPLY", n1.outputs["Fac"], 0.20)), True)
    L_(f, m2.inputs["Fac"]), L_(m1.outputs[0], m2.inputs[1]), L_(em.outputs[0], m2.inputs[2])
    L_(m2.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m, {q: v for q, v in k.items()}


def plaid(name, red, dark, pale, w=0.060):
    """A flannel shirt: broad dark bands both ways, a thin pale line between."""
    m, nt, p, N_, L_ = _nodes(name)
    ma = _maths(N_, L_)
    tc, sp = N_("TexCoord"), N_("SeparateXYZ")
    L_(tc.outputs["Object"], sp.inputs[0])

    def bands(v, at, wd):
        f = ma("FRACT", ma("ADD", ma("DIVIDE", v, w), 50 + at))
        return ma("LESS_THAN", f, wd)
    x = ma("ADD", sp.outputs[0], ma("MULTIPLY", sp.outputs[1], 0.62))
    a, b = bands(x, 0.0, 0.46), bands(sp.outputs[2], 0.0, 0.46)
    k = ma("MULTIPLY", ma("ADD", a, b), 0.5)
    ln = ma("MAXIMUM", bands(x, 0.27, 0.055), bands(sp.outputs[2], 0.27, 0.055))
    c1, c2, n, bp = N_("Mix"), N_("Mix"), N_("TexNoise"), N_("Bump")
    c1.data_type = c2.data_type = "RGBA"
    c1.inputs["A"].default_value = c1.inputs[6].default_value = (*red, 1)
    c1.inputs[7].default_value = (*dark, 1)
    L_(k, c1.inputs[0]), L_(c1.outputs[2], c2.inputs[6]), L_(ma("MULTIPLY", ln, 0.55), c2.inputs[0])
    c2.inputs[7].default_value = (*pale, 1)
    n.inputs["Scale"].default_value = 420.0
    L_(tc.outputs["Object"], n.inputs["Vector"]), L_(n.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.35, 0.002
    L_(c2.outputs[2], p.inputs["Base Color"]), L_(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.95
    return m


def horn(name):
    """What it is made of: black and wet as iron, until there is a lamp behind it. Returns (material, socket 0..1 of the lamp)."""
    m, nt, p, N_, L_ = _nodes(name)
    ma = _maths(N_, L_)
    k = val(N_, 0.0)
    at, n, bp, cr, lw = N_("Attribute"), N_("TexNoise"), N_("Bump"), N_("ValToRGB"), N_("LayerWeight")
    at.attribute_name = "cu"
    tc = N_("TexCoord")
    L_(tc.outputs["Object"], n.inputs["Vector"])
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 26.0, 3.0
    u = ma("ADD", at.outputs["Fac"], ma("MULTIPLY", ma("SUBTRACT", n.outputs["Fac"], 0.5), 0.060))
    ring = ma("ADD", 0.5, ma("MULTIPLY", 0.5, ma("SINE", ma("MULTIPLY", u, 96.0))))                       # it grew, a layer at a time
    L_(ma("ADD", ma("MULTIPLY", ring, 0.6), ma("MULTIPLY", n.outputs["Fac"], 0.5)), bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.20, 0.0012
    L_(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = (0.030, 0.031, 0.034, 1), 0.20, 0.35
    p.inputs["Specular IOR Level"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.7, 0.8, 0.06
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.0, (0.120, 0.022, 0.003, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 1.0, (1.0, 0.62, 0.20, 1)
    q = cr.color_ramp.elements.new(0.52)
    q.color = (0.75, 0.225, 0.030, 1)
    thin = ma("ADD", ma("MULTIPLY", at.outputs["Fac"], 0.52), ma("ADD", ma("MULTIPLY", lw.outputs["Facing"], 0.30), ma("MULTIPLY", ring, 0.20)))
    L_(thin, cr.inputs[0]), L_(cr.outputs[0], p.inputs["Emission Color"]), L_(ma("MULTIPLY", k, 1.25), p.inputs["Emission Strength"])
    return m, k


def mats():
    m = BC.mats()
    n, g, met = D.mat, Q.gloss, BI._metal

    def paint(k, a, b=None):
        q = m[k] = g(n(k, a, 0.22, b or tuple(0.86 * v for v in a), 3), 0.20, 0.5)
        p = q.node_tree.nodes["Principled BSDF"].inputs
        p["Coat Weight"].default_value, p["Coat Roughness"].default_value = 0.8, 0.05
    paint("hk_red", (0.420, 0.022, 0.016)), paint("hk_redm", (0.480, 0.024, 0.018))
    m["hk_wood"] = g(U._wood("hk_wood", (0.270, 0.128, 0.048), (0.150, 0.064, 0.022), "y", 2.6, 0.06), 0.28, 0.5)
    m["hk_maple"] = g(U._wood("hk_maple", (0.520, 0.330, 0.150), (0.400, 0.235, 0.098), "y", 4.0, 0.06), 0.30, 0.5)
    m["hk_chrome"] = met(n("hk_chrome", (0.640, 0.640, 0.630), 0.12, (0.560, 0.560, 0.550), 8), 1.0)
    m["hk_steel"] = met(n("hk_steel", (0.620, 0.630, 0.640), 0.20, (0.520, 0.530, 0.540), 40, 0.04), 1.0)
    m["hk_bare"] = met(n("hk_bare", (0.780, 0.760, 0.720), 0.42, (0.560, 0.540, 0.500), 90, 0.4), 0.55)
    m["hk_vinyl"] = g(n("hk_vinyl", (0.300, 0.130, 0.052), 0.45, (0.250, 0.106, 0.042), 14, 0.08), 0.38, 0.5)
    m["hk_dash"], m["hk_liner"] = g(n("hk_dash", (0.100, 0.040, 0.024), 0.5, (0.075, 0.030, 0.018), 30, 0.1), 0.42, 0.4), n("hk_liner", (0.330, 0.255, 0.165), 0.95, (0.290, 0.222, 0.142), 90, 0.15)
    m["hk_black"], m["hk_rubber"], m["hk_wwall"] = n("hk_black", (0.007, 0.007, 0.008), 0.85), n("hk_rubber", (0.014, 0.014, 0.015), 0.7, (0.022, 0.021, 0.020), 30, 0.2), n("hk_wwall", (0.520, 0.500, 0.450), 0.7)
    m["hk_plate"] = n("hk_plate", (0.560, 0.500, 0.330), 0.5)
    for k, c, e in (("hk_head", (1.0, 0.86, 0.62), 0.0), ("hk_tail", (1.0, 0.030, 0.012), 0.0), ("hk_radio", (1.0, 0.48, 0.10), 0.0), ("hk_win", (1.0, 0.60, 0.26), 1.5), ("hk_porch", (1.0, 0.66, 0.32), 6.0),
                    ("hk_bulb", (1.0, 0.64, 0.30), 14.0), ("hk_torchl", (1.0, 0.84, 0.56), 0.0), ("hk_star", (0.90, 0.95, 1.0), 6.0), ("hk_fly", (0.75, 1.0, 0.22), 0.0)):
        m[k], q = V.emit(k, c, e)
        m[k + "k"] = q.inputs["Emission Strength"]
    for k in ("hk_head", "hk_tail"):                            # lenses, also when they are off
        m[k].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.12
    m["hk_tail"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.300, 0.010, 0.008, 1)
    m["hk_head"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.420, 0.420, 0.400, 1)
    m["hk_pane"], m["hk_panek"] = veil("hk_pane")
    m["hk_wind"] = Q.pane("hk_wind", 0.07)[0]
    m["hk_horn"], m["hk_hornk"] = horn("hk_horn")
    m["hk_horn2"], q = horn("hk_horn2")
    m["hk_plaid"] = plaid("hk_plaid", (0.400, 0.030, 0.022), (0.060, 0.014, 0.014), (0.560, 0.440, 0.260))
    m["hk_cap"], m["hk_capd"] = n("hk_cap", (0.225, 0.190, 0.120), 0.95, (0.185, 0.156, 0.098), 300, 0.25), n("hk_capd", (0.150, 0.125, 0.080), 0.95)
    m["hk_work"] = n("hk_work", (0.115, 0.120, 0.095), 0.95, (0.090, 0.094, 0.074), 260, 0.25)
    m["hk_mug"], m["hk_mugw"], m["hk_coffee"] = g(n("hk_mug", (0.480, 0.024, 0.018), 0.2, (0.430, 0.020, 0.016), 12), 0.16, 0.5), g(n("hk_mugw", (0.600, 0.580, 0.520), 0.25), 0.2, 0.5), g(n("hk_coffee", (0.030, 0.013, 0.006), 0.05), 0.04, 0.5)
    m["hk_socket"], m["hk_band"] = g(n("hk_socket", (0.440, 0.290, 0.190), 0.35, (0.400, 0.262, 0.170), 20, 0.03), 0.3, 0.5), n("hk_band", (0.330, 0.200, 0.080), 0.8)
    m["hk_denim"], m["hk_denimd"] = n("hk_denim", (0.110, 0.190, 0.310), 0.95, (0.080, 0.145, 0.250), 260, 0.3), n("hk_denimd", (0.070, 0.125, 0.215), 0.95, (0.055, 0.100, 0.175), 260, 0.3)
    m["hk_fleece"] = n("hk_fleece", (0.560, 0.500, 0.390), 1.0, (0.440, 0.390, 0.300), 120, 1.0)
    m["hk_tee"] = VD.stripes("hk_tee", ((0.560, 0.330, 0.050), (0.560, 0.330, 0.050), (0.560, 0.330, 0.050), (0.055, 0.075, 0.125)), 0.150, "Z", 0.02, 0.0004, "Object")
    m["hk_teey"] = n("hk_teey", (0.540, 0.315, 0.046), 0.95, (0.470, 0.270, 0.040), 300, 0.25)
    m["hk_hair"] = n("hk_hair", (0.360, 0.155, 0.052), 0.55, (0.250, 0.098, 0.032), 90, 0.2)
    m["hk_robe"], m["hk_robed"] = n("hk_robe", (0.250, 0.375, 0.420), 1.0, (0.200, 0.310, 0.355), 170, 0.9), n("hk_robed", (0.460, 0.500, 0.480), 1.0, (0.380, 0.420, 0.410), 170, 0.9)
    m["hk_curl"] = n("hk_curl", (0.620, 0.260, 0.300), 0.6, (0.520, 0.210, 0.250), 60, 0.3)
    return setmats(m)


# ---------------------------------------------------------------- the thing on the door
def _claw(n=84, L=0.300, r0=0.0265, k0=3.6, k1=27.0):
    """The line through the middle (y, z), which way is out, and how thick: u = 0 is the thick end."""
    u = np.linspace(0, 1, n)
    f = L * (k0 * u + k1 * u ** 3 / 3)
    y, z = np.cumsum(np.cos(f)) * L / (n - 1), np.cumsum(np.sin(f)) * L / (n - 1)
    P = np.stack([y - y[0], z - z[0]], 1)
    O = np.stack([np.sin(f), -np.cos(f)], 1)
    r = r0 * (1 - u ** 1.7) ** 0.85 * (0.92 + 0.10 * np.exp(-(u / 0.10) ** 2)) + 0.0011
    return u, P, O, r


def _hang():
    """Turns it until it hangs still: the place where it touches is straight above its weight."""
    u, P, O, r = _claw()
    w = r ** 2
    a = 0.0
    for _ in range(60):
        R = np.array(((C(a), -S(a)), (S(a), C(a))))
        I = (P - O * r[:, None]) @ R.T
        c = ((P * w[:, None]).sum(0) / w.sum()) @ R.T
        j = int(np.argmax(np.where(u > 0.45, I[:, 1], -9)))
        d = I[j] - c
        a += 0.5 * math.atan2(d[0], d[1])
    return a, I[j], j


CLA, CLP, CLJ = _hang()


def clawmesh(name="hk_claw", key="hk_horn", m=None, hollow=True):
    """It hangs from the origin, flat in the plane x = 0; about 24 cm."""
    u, P, O, r = _claw()
    R = np.array(((C(CLA), -S(CLA)), (S(CLA), C(CLA))))
    P, O = P @ R.T - CLP, O @ R.T
    a = np.linspace(0, 2 * PI, 40, endpoint=False)
    rows, cu = [], []

    def ring(j, q, in_=0.0, wob=0.0):
        T = np.array((O[j][1], -O[j][0]))                       # along it, toward the thick end
        k = 1 + 0.10 * np.maximum(0, np.cos(a)) ** 6            # a keel on the outside
        out = np.cos(a) * r[j] * q * k
        c = P[j] + T * (in_ + 0)
        o = c[None] + O[j][None] * out[:, None] + T[None] * (wob * (np.sin(3 * a + 1) + 0.6 * np.sin(7 * a)))[:, None]
        rows.append(np.stack([np.sin(a) * r[j] * q * 0.74, o[:, 0], o[:, 1]], 1).tolist())
        cu.append(u[j])
    if hollow:
        for j, q in ((16, 0.10), (13, 0.42), (9, 0.60), (5, 0.70), (2, 0.78), (0, 0.84)):
            ring(j, q)
        ring(0, 0.93, 0.003, 0.0022)
    for j in range(len(u)):
        ring(j, 1.0, 0.0, 0.0022 if j == 0 else 0.0)
    o = D.loft(name, rows, m[key], None)
    v = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", v)
    c = np.repeat(np.array(cu), 40)[:len(o.data.vertices)]
    o.data.attributes.new("cu", "FLOAT", "POINT").data.foreach_set("value", c.astype(np.float32))
    return o


class Claw:
    """set(matrix of the point it hangs from, swing in radians, lamp 0..1 behind it). free: matrix of the thing itself."""

    def __init__(self, m):
        self.m, self.o = m, clawmesh(m=m)
        self.set()

    def set(self, M=None, swing=0.0, lamp=0.0, free=None):
        self.o.matrix_world = free if free is not None else FAR if M is None else M @ rot(swing, 4, "X")
        self.m["hk_hornk"].default_value = lamp


# ---------------------------------------------------------------- the car
def sx(z):
    z = np.asarray(z, float)
    return 0.925 - 0.90 * np.maximum(0, z - 0.66) ** 2 - 0.55 * np.maximum(0, 0.46 - z) ** 2


def nip(y):
    """The corners are rounded, seen from above."""
    y = np.asarray(y, float)
    return 0.070 * np.clip((y - 2.22) / 0.24, 0, 1) ** 2.2 + 0.050 * np.clip((-2.36 - y) / 0.22, 0, 1) ** 2.2


def low(y):
    y = np.asarray(y, float)
    b = np.full(y.shape, 0.255)
    for c in (YF, YR):
        q = RA ** 2 - (y - c) ** 2
        b = np.where(q > 0, np.maximum(b, ZC + np.sqrt(np.maximum(q, 0))), b)
    return b


def _sharp(o, a=0.55):
    o.data.set_sharp_from_angle(angle=a)
    return o


def panel(name, s, y0, y1, top, m, par, inner=0.80, off=0.0, n=26, step=0.012):
    """A piece of the side of the car: the skin outside, flat inside, closed."""
    rows = []
    for y in np.linspace(y0, y1, max(6, int(abs(y1 - y0) / step))):
        z = np.linspace(float(low(y)), float(top(y) if callable(top) else top), n)
        x = sx(z) - nip(y) + off + 0.0045 * np.exp(-((z - 0.838) / 0.010) ** 2)
        rows.append([(s * a, y, b) for a, b in zip(x, z)] + [(s * inner, y, z[-1]), (s * inner, y, z[0])])
    return _sharp(D.loft(name, rows, m, par))


def strip(name, s, y0, y1, f0, f1, m, par, off, step=0.012, n=8):
    """Something thin on the skin between the heights f0(y) and f1(y)."""
    Y = np.linspace(y0, y1, max(4, int(abs(y1 - y0) / step)))
    a, b = np.asarray(f0(Y), float) * np.ones(len(Y)), np.asarray(f1(Y), float) * np.ones(len(Y))

    def f(u, v):
        y = y0 + (y1 - y0) * u
        z = np.interp(y if y1 > y0 else -y, Y if y1 > y0 else -Y, a) * (1 - v) + np.interp(y if y1 > y0 else -y, Y if y1 > y0 else -Y, b) * v
        return s * (sx(z) - nip(y) + off), y, z
    return K.sheet(name, f, len(Y), n, m, par)


class Wagon:
    """Our car. body: everything that hangs on the springs."""

    def __init__(self, m, sc):
        self.m = m
        r = self.root = H.empty("hk_car")
        b = self.body = H.empty("hk_body", r)
        red, wd, mp, ch, bk = m["hk_red"], m["hk_wood"], m["hk_maple"], m["hk_chrome"], m["hk_black"]
        T = lambda n, P, q, mt, par=b: D.tube(n, [V3(p) for p in P], q, mt, par)    # noqa: E731
        g = 0.0035
        self.door = []
        ftop = lambda y: float(np.interp(y, (1.0, 1.9, 2.30, 2.47), (BEL, 0.915, 0.892, 0.862)))    # noqa: E731
        for s in (-1, 1):
            hinge = [H.empty("hk_door", b, (s * 0.90, y, 0)) for y in (D0, D1)]
            parts = [("hk_fend", D0 + g, 2.47, ftop, b), ("hk_dorf", D0 - g, D1 + g, BEL, hinge[0]), ("hk_dorr", D1 - g, DC + g, BEL, hinge[1]), ("hk_quar", DC - g, -2.58, BEL, b)]
            for nm, y0, y1, top, par in parts:
                q = par if par is b else H.empty("hk_dg", par, -V3(par.location))
                panel(nm, s, y0, y1, top, red, q)
                lo, hi = (lambda y: np.maximum(low(y) + 0.030, 0.415)), (lambda y: 0 * y + 0.800)
                e0, e1 = (y0, 2.30) if nm == "hk_fend" else (y0, y1)
                strip(nm + "w", s, e0, e1, lo, hi, wd, q, 0.0030)
                strip(nm + "t", s, e0, e1, lambda y: 0 * y + 0.790, lambda y: 0 * y + 0.822, mp, q, 0.0085, 0.02, 4).modifiers.new("t", "SOLIDIFY").thickness = 0.006
                strip(nm + "l", s, e0, e1, lambda y: lo(y) - 0.016, lambda y: lo(y) + 0.016, mp, q, 0.0085, 0.008, 4).modifiers.new("t", "SOLIDIFY").thickness = 0.006
                if s > 0:                                       # five scratches, from the back all the way to the front
                    for i, z0 in enumerate(SCR):
                        w0 = lambda y, z0=z0, i=i: z0 + 0.010 * np.sin(2.1 * y + i) + 0.0035 * np.sin(9 * y + 2 * i)    # noqa: E731
                        a, c = -2.40 + 0.05 * abs(i - 2), 2.22 - 0.07 * abs(i - 2)
                        ys = np.linspace(max(min(y0, y1), a), min(max(y0, y1), c), 400)
                        ok = w0(ys) > low(ys) + 0.016
                        k = 0
                        while k < len(ys):
                            if not ok[k]:
                                k += 1
                                continue
                            j = k
                            while j + 1 < len(ys) and ok[j + 1]:
                                j += 1
                            if ys[j] - ys[k] > 0.03:
                                wd_ = lambda y, a=a, c=c, i=i: (0.0036 + 0.0013 * np.sin(23 * y + i) + 0.0008 * np.sin(61 * y + 3 * i)) * np.clip((y - a) / 0.25, 0.1, 1) * np.clip((c - y) / 0.35, 0.1, 1)    # noqa: E731
                                of = 0.0165 if abs(z0 - 0.795) < 0.03 else 0.0052
                                strip("hk_scrd", s, ys[k], ys[j], lambda y: w0(y) - 2.1 * wd_(y), lambda y: w0(y) + 1.6 * wd_(y), bk, q, of - 0.0008, 0.010, 3)
                                strip("hk_scr", s, ys[k], ys[j], lambda y: w0(y) - wd_(y), lambda y: w0(y) + wd_(y), m["hk_bare"], q, of, 0.010, 3)
                            k = j + 1
            # the inside of the doors, the frames of their windows, their glass
            for i, (ya, yb, h) in enumerate(((D0, D1, hinge[0]), (D1, DC, hinge[1]))):
                q = H.empty("hk_dg", h, -V3(h.location))
                K.sheet("hk_card", lambda u, v, ya=ya, yb=yb: (s * (0.792 - 0.016 * np.exp(-((v - 0.55) / 0.09) ** 2)), ya - 0.012 + (yb - ya + 0.024) * u, 0.33 + 0.59 * v), 16, 20, m["hk_vinyl"], q)
                T("hk_sill", [(s * 0.815, ya - 0.02, BEL + 0.004), (s * 0.815, (ya + yb) / 2, BEL + 0.006), (s * 0.815, yb + 0.02, BEL + 0.004)], 0.016, m["hk_dash"], q)
                fr = [(0.838, ya - (0.055 if i == 0 else 0.03), BEL), (0.722, ya - (0.510 if i == 0 else 0.03), 1.378), (0.714, ya - (0.560 if i == 0 else 0.06), 1.388), (0.714, yb + 0.045, 1.388), (0.722, yb + 0.030, 1.378), (0.838, yb + 0.030, BEL)]
                T("hk_dfr", [(s * x, y, z) for x, y, z in fr], 0.0115, ch, q)
                self._glass("hk_gls", s, fr[0][1], fr[1][1], yb + 0.030, yb + 0.030, q)
                bar = [(sx(0.85) - 0.004, yb + 0.060, 0.850), (sx(0.85) + 0.036, yb + 0.062, 0.850), (sx(0.85) + 0.041, yb + 0.085, 0.850), (sx(0.85) + 0.041, yb + 0.175, 0.850), (sx(0.85) + 0.036, yb + 0.198, 0.850), (sx(0.85) - 0.004, yb + 0.200, 0.850)]
                for a, c in zip(bar, bar[1:]):                  # the handle: a bar on two posts
                    T("hk_hnd", [(s * a[0], a[1], a[2]), (s * c[0], c[1], c[2])], 0.0055, ch, q)
                for a in (bar[0], bar[-1]):
                    ell = SA.BY_ball("hk_hndb", 0.013, ch, q, 20, 14)
                    ell.location, ell.scale = (s * (a[0] + 0.004), a[1], a[2]), (0.35, 1, 1)
                bx("hk_arm", (s * 0.752, (ya + yb) / 2 - 0.06, 0.660), (0.055, 0.34, 0.040), m["hk_dash"], q, 0.012)
                T("hk_crk", [(s * 0.775, ya - 0.42, 0.585), (s * 0.745, ya - 0.42, 0.585), (s * 0.742, ya - 0.50, 0.560), (s * 0.722, ya - 0.50, 0.560)], 0.007, ch, q)
                pin = lathe("hk_pin", [(0.0001, 0.040), (0.006, 0.038), (0.0062, 0.032), (0.0030, 0.026), (0.0030, -0.02)], m["hk_plate"], q, (0, 0, 0), 16)
                pin.location = (s * 0.812, yb + 0.085, BEL + 0.018)
                setattr(self, f"pin{'l' if s < 0 else 'r'}{i}", pin)
            self.door.append(hinge)
            # posts, the drip rail, the last side window
            T("hk_pil", [(s * 0.845, D0 + 0.03, BEL - 0.01), (s * 0.775, 0.74, 1.18), (s * 0.704, 0.445, 1.405)], 0.024, red)
            T("hk_pil", [(s * 0.832, D1, BEL - 0.01), (s * 0.700, D1, 1.40)], 0.020, bk), T("hk_pil", [(s * 0.838, DC, BEL - 0.01), (s * 0.706, DC, 1.40)], 0.024, red)
            for k in np.linspace(0, 1, 5):
                T("hk_pil", [(s * 0.836, -2.47 + 0.10 * k, BEL - 0.01), (s * 0.704, -2.30 + 0.10 * k, 1.405)], 0.026, red)
            T("hk_drip", [(s * 0.726, 0.44, 1.412), (s * 0.733, -0.8, 1.420), (s * 0.726, -2.34, 1.412)], 0.0085, ch)
            self._glass("hk_gls", s, DC - 0.02, DC - 0.02, -2.40, -2.24, b)
            T("hk_belt", [(s * 0.858, 2.34, 0.872), (s * 0.866, 1.6, 0.925), (s * 0.866, D0 + 0.01, 0.934)], 0.006, ch), T("hk_belt", [(s * 0.866, DC - 0.01, 0.934), (s * 0.866, -2.3, 0.934), (s * 0.835, -2.55, 0.934)], 0.006, ch)
            for i, x in enumerate((0.690, 0.520)):              # four square lamps
                bx("hk_hlb", (s * x, 2.478, 0.690), (0.158, 0.030, 0.130), ch, b, 0.006), bx("hk_hl", (s * x, 2.492, 0.690), (0.138, 0.016, 0.110), m["hk_head"], b, 0.008)
            bx("hk_ind", (s * 0.808, 2.462, 0.690), (0.050, 0.030, 0.120), m["hk_tail"], b, 0.006)
            bx("hk_tl", (s * 0.800, -2.592, 0.640), (0.105, 0.026, 0.330), m["hk_tail"], b, 0.010), bx("hk_tlb", (s * 0.800, -2.582, 0.640), (0.125, 0.026, 0.350), ch, b, 0.008)
            e = self.mirl = H.empty("hk_mir", b, (s * 0.945, 0.760, 0.985))
            bx("hk_mirb", (0, 0.018, 0.010), (0.150, 0.040, 0.095), ch, e, 0.014), bx("hk_mirg", (0, -0.0045, 0.010), (0.130, 0.004, 0.076), m["hk_steel"], e, 0.004), T("hk_mirs", [(-s * 0.09, 0.02, -0.055), (-s * 0.03, 0.02, -0.03), (0, 0.02, -0.02)], 0.009, ch, e)
        # ---- nose, bonnet, tail, roof
        rows = []
        for y in np.linspace(D0 + 0.03, 2.475, 40):
            w, z = 0.797 - 0.045 * max(0, (y - 2.2) / 0.27) ** 2, ftop(y) - 0.045 * max(0, (y - 2.36) / 0.11) ** 2
            X = np.linspace(-1, 1, 41)
            rows.append([(w * x, y, z + 0.046 * (1 - abs(x) ** 2.6) + 0.012 * math.exp(-((abs(x) - 0.42) / 0.05) ** 2)) for x in X] + [(w, y, z - 0.10), (-w, y, z - 0.10)])
        _sharp(D.loft("hk_bon", rows, red, b)), bx("hk_cowl", (0, 0.985, 0.915), (1.56, 0.06, 0.05), bk, b, 0.004)
        bx("hk_nose", (0, 2.438, 0.600), (1.70, 0.060, 0.500), red, b, 0.012), bx("hk_gril", (0, 2.474, 0.690), (0.830, 0.020, 0.150), bk, b, 0.004)
        for i in range(17):
            bx("hk_gbar", (-0.40 + 0.05 * i, 2.487, 0.690), (0.010, 0.014, 0.142), ch, b, 0.002)
        for z in (0.618, 0.762):
            bx("hk_gbar", (0, 2.490, z), (0.850, 0.020, 0.012), ch, b, 0.003)
        for y, k in ((2.555, 1), (-2.655, -1)):                 # bumpers
            P = [(-0.955, y - k * 0.34), (-0.955, y - k * 0.10), (-0.90, y - k * 0.015), (-0.5, y + k * 0.010), (0, y + k * 0.014), (0.5, y + k * 0.010), (0.90, y - k * 0.015), (0.955, y - k * 0.10), (0.955, y - k * 0.34)]
            c = D.bez([V3((x, q, 0)) for x, q in P], 60)
            rows = []
            for i, p in enumerate(c):
                t = (c[min(i + 1, 60)] - c[max(i - 1, 0)]).normalized()
                o = V3((t.y, -t.x, 0)) * -k
                rows.append([tuple(p + o * a + V3((0, 0, 0.415 + z))) for a, z in ((-0.045, -0.062), (0.0, -0.068), (0.012, -0.050), (0.010, -0.012), (0.018, 0.0), (0.010, 0.012), (0.012, 0.050), (0.0, 0.068), (-0.045, 0.062))])
            _sharp(D.loft("hk_bump", rows, ch, b), 0.4)
        bx("hk_pl", (0, 2.580, 0.415), (0.300, 0.008, 0.115), m["hk_plate"], b, 0.003), bx("hk_pl", (0, -2.614, 0.560), (0.300, 0.008, 0.115), m["hk_plate"], b, 0.003)
        bx("hk_gate", (0, -2.575, 0.595), (1.660, 0.040, 0.660), red, b, 0.010), bx("hk_gatw", (0, -2.598, 0.640), (1.460, 0.008, 0.330), wd, b, 0.002)
        for z in (0.470, 0.810):
            bx("hk_gatt", (0, -2.603, z), (1.490, 0.012, 0.030), mp, b, 0.003)
        bx("hk_gath", (0, -2.618, 0.750), (0.200, 0.026, 0.026), ch, b, 0.008)
        K.sheet("hk_rgls", lambda u, v: ((u * 2 - 1) * (0.790 - 0.105 * v), -2.560 + 0.215 * v, BEL + 0.455 * v), 24, 14, m["hk_pane"], b).visible_shadow = False
        rows = []
        for y in np.linspace(0.445, -2.385, 46):
            q = 1 - 0.030 * max(0, abs((y + 0.97) / 1.415) - 0.93) / 0.07
            X = np.linspace(-1, 1, 41)
            rows.append([(0.722 * x, y, (1.402 + 0.056 * (1 - abs(x) ** 3.2) * (1 - abs((y + 0.97) / 1.415) ** 8)) * q ** 0.2) for x in X] + [(0.700, y, 1.386), (-0.700, y, 1.386)])
        _sharp(D.loft("hk_roof", rows, red, b), 0.7)
        K.sheet("hk_linr", lambda u, v: ((u * 2 - 1) * 0.700, 0.43 - 2.78 * v, 1.369 + 0.012 * (1 - (u * 2 - 1) ** 4)), 14, 30, m["hk_liner"], b)
        for s in (-1, 1):
            T("hk_rack", [(s * 0.560, -0.15, 1.440), (s * 0.560, -0.22, 1.505), (s * 0.560, -1.2, 1.510), (s * 0.560, -2.18, 1.505), (s * 0.560, -2.25, 1.440)], 0.011, ch)
        for y in (-0.45, -1.2, -1.95):
            T("hk_rack", [(-0.560, y, 1.508), (0, y, 1.512), (0.560, y, 1.508)], 0.009, ch)
        self.wind = K.sheet("hk_wgls", lambda u, v: ((u * 2 - 1) * (0.815 - 0.115 * v), 1.000 - 0.545 * v + 0.045 * (1 - (u * 2 - 1) ** 2), BEL + 0.470 * v), 24, 14, m["hk_wind"], b)
        self.wind.visible_shadow = False
        T("hk_wtop", [(-0.705, 0.445, 1.400), (0, 0.478, 1.418), (0.705, 0.445, 1.400)], 0.027, red)
        # ---- inside
        dm, vi = m["hk_dash"], m["hk_vinyl"]
        for nm, y, s0, w in (("f", 0.0, 0.0, 0.775), ("r", -1.18, 0.0, 0.775)):
            q = np.array([(0.250, 0.36), (0.265, 0.455), (0.225, 0.505), (0.10, 0.515), (-0.10, 0.500), (-0.24, 0.480)])
            rib = lambda x: 0.007 * np.abs(np.sin(np.pi * x / 0.110)) ** 0.5    # noqa: E731
            K.sheet("hk_seat", lambda u, v, y=y: ((u * 2 - 1) * w, y + np.interp(v * 5, range(6), q[:, 0]), np.interp(v * 5, range(6), q[:, 1]) + rib((u * 2 - 1) * w) * (v > 0.35)), 150, 36, vi, b)
            q2 = np.array([(-0.190, 0.46), (-0.215, 0.60), (-0.260, 0.82), (-0.285, 0.930), (-0.310, 0.955), (-0.350, 0.940), (-0.330, 0.80), (-0.300, 0.40)])
            K.sheet("hk_back", lambda u, v, y=y: ((u * 2 - 1) * w, y + np.interp(v * 7, range(8), q2[:, 0]) + rib((u * 2 - 1) * w) * (v < 0.4), np.interp(v * 7, range(8), q2[:, 1])), 150, 48, vi, b)
        bx("hk_floor", (0, -0.1, 0.300), (1.58, 2.3, 0.05), bk, b, 0.004), bx("hk_carg", (0, -2.05, 0.600), (1.58, 1.02, 0.05), m["hk_dash"], b, 0.004), bx("hk_fire", (0, 0.985, 0.62), (1.58, 0.03, 0.60), bk, b, 0.004)
        for s in (-1, 1):
            bx("hk_whb", (s * 0.70, YR, 0.55), (0.18, 0.86, 0.45), dm, b, 0.03)
        K.sheet("hk_dtop", lambda u, v: ((u * 2 - 1) * 0.790, 0.985 - 0.335 * v, 0.930 + 0.010 * np.sin(np.pi * v)), 10, 10, dm, b, 0.02)
        T("hk_dlip", [(-0.79, 0.645, 0.915), (0, 0.640, 0.917), (0.79, 0.645, 0.915)], 0.022, vi)
        bx("hk_dface", (0, 0.735, 0.800), (1.57, 0.150, 0.210), dm, b, 0.014), bx("hk_glov", (0.400, 0.656, 0.800), (0.420, 0.010, 0.120), vi, b, 0.006), bx("hk_glok", (0.400, 0.648, 0.835), (0.04, 0.010, 0.018), ch, b, 0.004)
        bx("hk_rad", (0.0, 0.656, 0.830), (0.230, 0.012, 0.070), ch, b, 0.005), bx("hk_radd", (0.0, 0.648, 0.836), (0.150, 0.006, 0.030), m["hk_radio"], b, 0.002), bx("hk_radn", (0.022, 0.6440, 0.836), (0.0022, 0.002, 0.028), m["hk_redm"], b, 0.0)
        for x in (-0.095, 0.095):
            q = lathe("hk_knob", [(0.0001, 0.020), (0.011, 0.020), (0.0125, 0.017), (0.0125, 0)], bk, b, (0, 0, 0), 20)
            q.matrix_local = tr((x, 0.650, 0.830)) @ rot(PI / 2, 4, "X")
        for x in (-0.46, -0.30):
            q = lathe("hk_dial", [(0.0001, 0.004), (0.052, 0.004), (0.056, 0.008), (0.060, 0.004), (0.060, 0)], m["hk_radio"], b, (0, 0, 0), 32)
            q.matrix_local = tr((x, 0.660, 0.840)) @ rot(PI / 2, 4, "X")
            bx("hk_ndl", (x + 0.012, 0.6535, 0.850), (0.003, 0.002, 0.050), bk, b, 0.0, (0, 0.5, 0))
        w = self.wheel = H.empty("hk_steer", b)
        ax = V3((0, -0.86, 0.50)).normalized()
        self.wm = tr((-0.38, 0.430, 0.900)) @ Matrix((V3((1, 0, 0)), ax.cross(V3((1, 0, 0))), ax)).transposed().to_4x4()
        w.matrix_local = self.wm
        B.torus("hk_rim", 0.190, 0.0115, 0.0, bk, w, 1.0)
        lathe("hk_hub", [(0.0001, -0.010), (0.040, -0.012), (0.050, -0.022), (0.045, -0.060), (0.0001, -0.062)], dm, w, (0, 0, 0), 32)
        for a in (0.05, PI - 0.05):
            T("hk_spk", [(C(a) * 0.04, S(a) * 0.04, -0.030), (C(a) * 0.190, S(a) * 0.190, -0.002)], 0.012, ch, w)
        T("hk_col", [(-0.38, 0.470, 0.875), (-0.38, 0.680, 0.750)], 0.026, dm)
        bx("hk_rmir", (0, 0.500, 1.330), (0.210, 0.022, 0.055), bk, b, 0.010), T("hk_rmis", [(0, 0.500, 1.395), (0, 0.498, 1.345)], 0.006, ch)
        for s in (-1, 1):
            bx("hk_vis", (s * 0.360, 0.355, 1.366), (0.44, 0.15, 0.016), m["hk_liner"], b, 0.007)
        # ---- underneath, wheels
        bx("hk_und", (0, 0, 0.315), (1.30, 4.6, 0.10), bk, b, 0.01)
        for y in (YF, YR):
            bx("hk_arch", (0, y, 0.50), (1.34, 0.90, 0.36), bk, b, 0.02)
        bx("hk_eng", (0, 1.95, 0.60), (1.52, 0.90, 0.36), bk, b, 0.02)
        self.rolls = []
        for s in (-1, 1):
            for y in (YF, YR):
                self.rolls.append(self._wheel(s, y))
        # ---- light
        self.beam = [N.spot(sc, "hk_beam", b, (x, 2.55, 0.69), (x * 1.05, 14, 0.05), 74, (1.0, 0.88, 0.66), 0.06, 0.95) for x in (-0.6, 0.6)]
        self.red_ = BZ.lamp("hk_redl", "POINT", (1.0, 0.05, 0.02), 0, 0.10)
        self.red_.parent, self.red_.matrix_local = b, tr((0, -2.95, 0.62))
        self.dl = BZ.lamp("hk_dl", "AREA", (1.0, 0.52, 0.18), 0, 0.22)
        self.dl.parent, self.dl.matrix_local = b, tr((0.0, 0.610, 0.84)) @ V3((0, -1, 0.45)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.parts = [o for o in fam(r) if o.type not in ("EMPTY", "LIGHT")]
        self.set()

    def _glass(self, nm, s, ya, yat, yb, ybt, par):
        """A side window: from ya to yb at the belt, from yat to ybt under the roof."""
        def f(u, v):
            a, c = ya + (yat - ya) * v, yb + (ybt - yb) * v
            return s * (0.836 - 0.116 * v), a + (c - a) * u, BEL + 0.452 * v
        o = K.sheet(nm, f, 24, 14, self.m["hk_pane"], par)
        o.visible_shadow = False
        return o

    def _wheel(self, s, y):
        m = self.m
        e = H.empty("hk_whl", self.root, (s * 0.800, y, RW))
        w, n = 0.105, 60
        rows = [[(s * x, C(a) * (q - g_ * (i % 3 == 0)), S(a) * (q - g_ * (i % 3 == 0))) for i, a in enumerate([2 * PI * j / n for j in range(n)])] for x, q, g_ in
                ((-w, 0.20, 0), (-w - 0.006, 0.27, 0), (-w, 0.318, 0), (-w + 0.018, 0.333, 0.006), (-0.02, RW, 0.006), (0.02, RW, 0.006), (w - 0.018, 0.333, 0.006), (w, 0.318, 0), (w + 0.006, 0.27, 0), (w, 0.212, 0), (w - 0.02, 0.20, 0))]
        D.loft("hk_tyre", rows, m["hk_rubber"], e)
        cir = lambda q: [(C(a) * q, S(a) * q) for a in [2 * PI * j / 48 for j in range(48)]]    # noqa: E731
        D.loft("hk_ww", [[(s * x, a, b) for a, b in cir(q)] for x, q in ((w + 0.0055, 0.292), (w + 0.0095, 0.286), (w + 0.0095, 0.262), (w + 0.0062, 0.256))], m["hk_wwall"], e, cap=False)
        D.loft("hk_hubc", [[(s * x, a, b) for a, b in cir(q)] for x, q in ((w - 0.012, 0.214), (w + 0.004, 0.210), (w + 0.004, 0.196), (w - 0.014, 0.186), (w - 0.010, 0.120), (w + 0.006, 0.090), (w + 0.018, 0.060), (w + 0.022, 0.0005))], m["hk_chrome"], e, cap=False)
        for k in range(12):
            a = 2 * PI * k / 12
            o = SA.BY_ball("hk_slot", 0.016, m["hk_black"], e, 14, 10)
            o.matrix_local = tr((s * (w - 0.012), C(a) * 0.155, S(a) * 0.155)) @ rot(a, 4, "X") @ Matrix.Diagonal((0.22, 1.35, 0.75, 1))
        return e

    def set(self, M=None, door=(0.0, 0.0, 0.0, 0.0), lamp=0.0, tail=0.0, dash=0.0, steer=0.0, run=0.0, squat=0.0, roll=0.0, heave=0.0, lock=1.0, fog=0.0, night=0.0, at=None, gain=1.0):
        """door: mine, my sister's, the two behind (radians). squat: how deep the tail sits. fog, night: the side windows (see veil); at = (y, z, ry, rz) what stands in front of them."""
        self.root.matrix_world = M if M is not None else FAR
        self.body.matrix_local = tr((0, 0, heave - 0.045 * squat)) @ rot(0.022 * squat, 4, "X") @ rot(roll, 4, "Y")
        (l0, l1), (r0, r1) = self.door
        for h, s, a in ((r0, 1, door[0]), (l0, -1, door[1]), (r1, 1, door[2]), (l1, -1, door[3])):
            h.rotation_euler = (0, 0, s * a)
        self.pinr0.location.z = BEL - 0.020 + 0.038 * (1 - lock)
        self.pinl0.location.z = self.pinl1.location.z = self.pinr1.location.z = BEL + 0.018
        self.wheel.matrix_local = self.wm @ rot(-steer, 4, "Z")
        for i, e in enumerate(self.rolls):
            e.rotation_euler = (-run / RW, 0, 0)
        on = float(M is not None)
        k = self.m
        k["hk_headk"].default_value, k["hk_tailk"].default_value, k["hk_radiok"].default_value = 0.02 + 16 * lamp, 0.03 + 5 * tail, 0.01 + 1.9 * dash
        for q in self.beam:
            q.energy = 900 * lamp * gain * on
        self.red_.data.energy, self.dl.data.energy = 9 * tail * on, 1.1 * dash * on
        p = k["hk_panek"]
        y, z, ry, rz = at or (-9000.0, 1.2, 0.6, 0.8)
        for a, b_ in (("fog", fog), ("e", night), ("y", y), ("z", z), ("ry", ry), ("rz", rz)):
            p[a].default_value = b_

    def at(self, p):
        """A place in the car, in the world."""
        bpy.context.view_layer.update()
        return self.body.matrix_world @ V3(p)

    def post(self, a=0.0):
        """Where it hangs on my door, however far that is open."""
        bpy.context.view_layer.update()
        h = self.door[1][0]
        return h.matrix_world @ tr(POST - V3((0.90, D0, 0)) - V3((0.015, 0, 0)))


# ---------------------------------------------------------------- people
JACK = ((1.300, 0.066, 0.060), (1.285, 0.106, 0.088), (1.255, 0.142, 0.108), (1.200, 0.166, 0.126), (1.110, 0.174, 0.138), (1.000, 0.176, 0.144), (0.900, 0.178, 0.146), (0.820, 0.174, 0.142), (0.790, 0.166, 0.134))


def _kid(m, name, k, style, cloth, curls=True):
    """vitrine's child, with any head of hair."""
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hair, st, iris, cu: real(nm, mm, par, hair, style, iris, curls)
    try:
        return VI._kid(m, name, k, "bz_sk3", "bz_hd3", "bz_nl", "bz_grn", "hk_hair", cloth, "bz_boot", "bz_jean", False)
    finally:
        VI.VA.Head = real


def me_(m, k=0.80):
    """Me: eleven, copper curls, a striped shirt."""
    p = _kid(m, "me90", k, "boy", "hk_tee")
    VI._dress(p, m, "hk_tee", BC.PYJ, "hk_teey", 0.012, 0.0, 0.92)
    g, zs = p.g.root, p.g.zs
    B.torus("me90_neck", 0.071, 0.0075, zs + 0.004, m["hk_teey"], g, 0.92)
    return p


def dee_(m, k=1.02):
    """My sister: seventeen, a jeans jacket with a fleece collar, a horse's tail, not scared of anything."""
    p = _kid(m, "dee90", k, "girl", "hk_denim", False)
    VI._dress(p, m, "hk_denim", JACK, "hk_denimd", 0.0, 0.0, 1.0)
    g, zs = p.g.root, p.g.zs
    co = lathe("dee_coll", [(0.066, -0.030), (0.094, -0.036), (0.116, -0.026), (0.124, -0.006), (0.118, 0.016), (0.104, 0.032), (0.088, 0.036), (0.076, 0.026)], m["hk_fleece"], g, (0, 0.004, zs + 0.006), 60, False)
    co.scale = (1.05, 1.0, 1.0)
    f = lambda a, z, o=1.012: V3(VI._round(JACK, a, z)) * 1.0 + V3((0, 0, 0)) + V3((S(a) * 0.004, -C(a) * 0.004, 0)) * o    # noqa: E731
    D.tube("dee_zip", [f(0.0, z) for z in np.linspace(0.80, 1.245, 14)], 0.0045, m["hk_denimd"], g)
    for z in np.linspace(0.84, 1.20, 6):
        q = SA.BY_ball("dee_but", 0.0082, m["hk_chrome"], g, 16, 10)
        q.location, q.scale = f(0.075, z), (1, 0.45, 1)
    for s in (-1, 1):                                           # pockets
        P = [f(s * a, z, 1.6) for a, z in ((0.30, 1.150), (0.72, 1.150), (0.70, 1.045), (0.51, 1.020), (0.32, 1.045), (0.30, 1.150))]
        for a, b in zip(P, P[1:]):
            D.tube("dee_pock", [a, a.lerp(b, 0.5), b], 0.0032, m["hk_denimd"], g)
    c = VI._round(JACK, 0.55, 1.185)                            # a badge
    q = SA.BY_ball("dee_badge", 0.015, m["hk_mug"], g, 20, 14)
    q.location, q.scale = V3(c) + V3((0.004, -0.006, 0)), (1, 0.35, 1)
    # the tail
    r = np.random.default_rng(8)
    n, u = 1500, np.linspace(0, 1, 20)
    a, w = r.uniform(0, 2 * PI, n), np.sqrt(r.random(n))
    gth = np.interp(u, (0, 0.05, 0.12, 0.45, 0.85, 1), (0.018, 0.013, 0.013, 0.030, 0.022, 0.006))
    top = np.array(p.h.on((0, 0.86, 0.62), 0.006))
    cy = top[1] + np.interp(u, (0, 0.08, 0.30, 0.65, 1), (0.0, 0.030, 0.064, 0.072, 0.050))
    cz = top[2] + np.interp(u, (0, 0.08, 0.30, 0.65, 1), (0.0, 0.016, -0.030, -0.135, -0.235))
    wob = 0.006 * np.sin(u[None] * 7 + a[:, None] * 2) * u[None]
    X = np.cos(a)[:, None] * w[:, None] * gth[None] + wob
    Y = cy[None] + np.sin(a)[:, None] * w[:, None] * gth[None] * 0.8
    Z = cz[None] + 0.01 * r.normal(size=(n, 1)) * u[None]
    p.tail = E.ribbons("dee_tail", np.stack([X, Y, Z], -1), 0.0011 * np.interp(u, (0, 0.8, 1), (1, 1, 0.3)), m["hk_hair"], p.h.head)
    o = B.torus("dee_band", 0.0155, 0.0052, 0.0, m["hk_mug"], p.h.head, 1.0)
    o.matrix_local = tr((0, float(cy[2]), float(cz[2]))) @ rot(-0.9, 4, "X")
    return p


def mom_(m):
    """Mom at two in the morning: a bathrobe, curlers, her own cup."""
    f = {k: v for k, v in FU.mats().items() if k.startswith("fu_") or k not in m}
    f.update(m)
    p = FU.Mama(dict(f, fu_wool=m["hk_robe"], fu_skin=m["bz_sk3"], fu_hand=m["bz_hd3"], fu_nail=m["bz_nl"], fu_hair=m["hk_hair"], fu_iris=m["bz_grn"]))
    g = p.g
    rows = []
    for z in np.linspace(1.02, 0.20, 40):                       # the robe, down to the shins
        w, d = np.interp(z, (0.20, 0.60, 0.90, 1.02), (0.262, 0.232, 0.205, 0.192)), np.interp(z, (0.20, 0.60, 0.90, 1.02), (0.205, 0.178, 0.156, 0.146))
        q = 0.05 * min(1.0, (1.02 - z) / 0.4)
        rows.append([(w * S(a) * (1 + q * C(9 * a + 2 * z)), -d * C(a) * (1 + q * C(9 * a + 2 * z)) + 0.004, z) for a in [2 * PI * i / 90 for i in range(90)]])
    D.loft("mom90_skirt", rows, m["hk_robe"], g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.008
    o = B.torus("mom90_belt", 0.196, 0.018, 1.005, m["hk_robed"], g.root, 0.77)
    for s in (-1, 1):
        D.tube("mom90_lap", D.bez([V3((s * 0.070, 0.02, 1.330)), V3((s * 0.092, -0.085, 1.300)), V3((s * 0.070, -0.152, 1.200)), V3((-0.012 + s * 0.020, -0.164, 1.080)), V3((-0.020, -0.160, 1.010))], 20), 0.017, m["hk_robed"], g.root)
        D.tube("mom90_tie", D.bez([V3((0.02, -0.166, 1.000)), V3((0.03 + s * 0.030, -0.180, 0.93)), V3((0.03 + s * 0.045, -0.178, 0.80))], 12), 0.010, m["hk_robed"], g.root)
    h = p.h                                                     # five curlers
    for i, (a, e, yaw) in enumerate(((0.0, 0.98, 0), (0.95, 0.72, 0.6), (-0.95, 0.72, -0.6), (0.0, 1.50, 0), (1.75, 0.42, 1.3), (-1.75, 0.42, -1.3))):
        d = V3((S(a) * C(e), -C(a) * C(e), S(e)))
        c = V3(h.on(tuple(d), 0.022))
        x = V3((C(a), S(a), 0))
        z = d.cross(x).normalized()
        M = tr(c) @ Matrix((x, d, x.cross(d).normalized())).transposed().to_4x4()
        q = lathe("mom90_cur", [(0.0155, -0.034), (0.0185, -0.034), (0.0185, -0.028), (0.0170, -0.026), (0.0170, 0.026), (0.0185, 0.028), (0.0185, 0.034), (0.0155, 0.034)], m["hk_curl"], h.head, (0, 0, 0), 20, False)
        q.matrix_local = M @ rot(PI / 2, 4, "Y")
    return p


class Stump:
    """Where his right hand was: a socket, a steel hook in two halves, a rubber band that keeps them shut. It lies in the frame of a hand: forward +Z, the palm -Y."""
    IN = V3((0, -0.0290, 0.1140))                               # the middle of the bend: what it holds goes through here

    def __init__(self, m, par):
        e = self.root = H.empty("hk_stump", par)
        lathe("hk_cup", [(0.030, -0.150), (0.0385, -0.150), (0.0385, -0.040), (0.036, -0.012), (0.030, 0.004), (0.0235, 0.010), (0.0001, 0.011)], m["hk_socket"], e, (0, 0, 0), 40, False)
        lathe("hk_wri", [(0.0225, 0.006), (0.0235, 0.012), (0.0235, 0.026), (0.0205, 0.030), (0.0150, 0.032), (0.0135, 0.042), (0.0001, 0.043)], m["hk_steel"], e, (0, 0, 0), 40, False)
        for k, s in enumerate((-1, 1)):                         # the two halves
            P = [V3((0, 0.002, 0.034)), V3((0, 0.004, 0.060)), V3((0, 0.003, 0.085))]
            P += [V3((0, -0.029 + 0.032 * C(a), 0.114 + 0.034 * S(a))) for a in np.linspace(-0.45, PI + 0.55, 18)]
            n = len(P)
            rows = []
            for i, p in enumerate(P):
                t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
                o = V3((0, t.z, -t.y))
                w = float(np.interp(i / (n - 1), (0, 0.15, 0.6, 0.92, 1), (0.0060, 0.0068, 0.0064, 0.0050, 0.0022)))
                x = s * float(np.interp(i / (n - 1), (0, 0.12, 1), (0.0060, 0.0072, 0.0052)))
                rows.append([tuple(p + V3((x + 0.80 * w * C(b_), 0, 0)) + o * (w * S(b_))) for b_ in [2 * PI * j / 20 for j in range(20)]])
            D.loft("hk_tine", rows, m["hk_steel"], e)
        D.tube("hk_lever", D.bez([V3((0.010, 0.004, 0.052)), V3((0.030, 0.006, 0.060)), V3((0.046, 0.006, 0.082))], 10), 0.0040, m["hk_steel"], e)
        for z in (0.050, 0.055):
            B.torus("hk_rub", 0.0125, 0.0026, z, m["hk_band"], e, 0.72)
        self.o = [q for q in fam(e) if q.type != "EMPTY"]


def fullbeard(p, m, key, seed=5, n=5200, low=None):
    """A beard that has never seen a barber, and what grows over the lip. low: no hair starts lower than this on the head's own scale (it would sit on the chest)."""
    r, P, W_ = np.random.default_rng(seed), [], []
    h = p.h
    while len(P) < n:
        a, e = r.uniform(-1.55, 1.55), r.uniform(-1.42, -0.12)
        if e > float(np.interp(abs(a), (0, 0.32, 0.55, 0.9, 1.25, 1.55), (-0.90, -0.80, -0.52, -0.36, -0.16, 0.05))):
            continue
        q = np.array(h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0015))
        if low is not None and q[2] < low:
            continue
        L = r.uniform(0.022, 0.040) * (1.25 - 0.45 * abs(a))
        d0, d1 = np.array((S(a) * 0.55, -C(a) * 0.75, -0.55)), np.array((-S(a) * 0.10, 0.12, -1.0))
        u = np.linspace(0, 1, 9)[:, None]
        c = 0.0022 * np.sin(u * 13 + 6 * r.random()) * np.array((C(a), S(a), 0.3))
        P.append(q + L * (d0 * (u - 0.55 * u ** 2) + d1 * 0.62 * u ** 2) + c), W_.append(r.uniform(0.0005, 0.0009))
    k = 0
    while k < 1300:                                             # the moustache
        s, v = r.choice((-1, 1)), r.random()
        a, e = s * (0.02 + 0.36 * v), -0.555 - 0.05 * v + 0.035 * r.normal()
        q = np.array(h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0015))
        u = np.linspace(0, 1, 9)[:, None]
        L = r.uniform(0.014, 0.024)
        P.append(q + L * (np.array((s * 0.62, -0.42, -0.30)) * u + np.array((s * 0.10, 0.20, -0.42)) * u ** 2)), W_.append(r.uniform(0.0005, 0.0009))
        k += 1
    RU.strands("walt_beard", np.array(P), np.array(W_), m[key], h.head, 0.35)


class Walt:
    """He fixes boats. Sixty, red flannel, braces, a cap that has seen a lot of paint; a steel hook at the end of his right arm, and usually a cup of coffee at the end of that.
    pose(M, face, hook=matrix of the 'wrist', mug=True, **Gent.pose)"""

    def __init__(self, m):
        import munro as MN
        self.m = m
        p = self.p = BA.man(m, "wlt", 1.06, (0.470, 0.290, 0.205), "hk_plaid", "hk_work", "bz_grey", "deacon",
                            (((0.0, -0.105, -0.020), (0, -0.004, 0.0), 0.020), ((0.050, -0.055, -0.045), (0.005, -0.002, 0.0), 0.028), ((0.0, -0.090, -0.030), (0, -0.003, -0.002), 0.014)), 61)
        BA.nohat(p)
        GN.ballcap(p.hat, m, "hk_cap", "hk_capd")
        fullbeard(p, m, "bz_grey")
        g = p.g
        f = lambda x, y, z: V3((x, y, z))    # noqa: E731
        for s in (-1, 1):                                       # braces
            P = [f(s * 0.082, 0.150, 0.86), f(s * 0.092, 0.150, 1.05), f(s * 0.106, 0.118, 1.24), f(s * 0.112, 0.040, 1.322), f(s * 0.112, -0.055, 1.300), f(s * 0.106, -0.128, 1.20), f(s * 0.100, -0.152, 1.05), f(s * 0.098, -0.150, 0.86)]
            c = D.bez(P, 44)
            MN.VDstrap("wlt_brace", c, 0.016, m["hk_dash"], g.root)
        self.k, self.st = p.k, Stump(m, g.hands[0].root)
        self.mug = mug(m)
        self.hide()

    def objs(self):
        bare = [o for q in (self.p.g.hands[0],) for o in (getattr(q, "ob", None), getattr(q, "nob", None)) if o]
        return [o for o in self.p.objs() if o not in bare] + self.st.o + fam(self.mug)

    def hide(self):
        self.p.hide()
        self.mug.matrix_world = FAR
        self._bare()

    def _bare(self):
        q = self.p.g.hands[0]
        for o in fam(q.root):
            if o.name.startswith("hk_"):
                continue
            o.hide_render = o.hide_viewport = True

    @property
    def eye(self):
        return self.p.eye

    def bend(self):
        """The middle of the hook's bend, in the world."""
        bpy.context.view_layer.update()
        return self.st.root.matrix_world @ Stump.IN

    def pose(self, M, face=None, mug=True, tip=0.0, yaw=0.0, **kw):
        """tip: how far the cup leans toward him; yaw: which way the cup stands off the hook."""
        self.p.pose(M, face, **kw)
        self._bare()
        if mug is True:                                         # it hangs by its handle
            c = self.bend()
            a = math.atan2(-M[0][1], M[0][0])
            R = rot(-a + yaw, 4, "Z") @ rot(tip, 4, "X")
            self.mug.matrix_world = tr(c) @ R @ tr((-0.0600, 0, -0.050))
        else:
            self.mug.matrix_world = mug if mug else FAR
        return self.p.eye


def mug(m, nm="hk_mug", key="hk_mug", k=1.0):
    """A cup of red enamel, chipped at the rim; its handle points to +X, the upright part of it 6 cm from the middle and 5 cm up."""
    e = H.empty(nm)
    e.scale = (k,) * 3
    P = [(0.0001, 0.003), (0.034, 0.003), (0.038, 0.007), (0.0395, 0.080), (0.0415, 0.084), (0.0405, 0.0855), (0.0375, 0.081), (0.0358, 0.010), (0.0001, 0.008)]
    lathe(nm + "b", MU_round(P), m[key], e, (0, 0, 0), 56, False)
    B.torus(nm + "r", 0.0408, 0.0016, 0.0846, m["hk_mugw"], e, 1.0)
    lathe(nm + "c", [(0.0001, 0.070), (0.0368, 0.070)], m["hk_coffee"], e, (0, 0, 0), 48, False)
    D.tube(nm + "h", D.bez([V3((0.037, 0, 0.074)), V3((0.052, 0, 0.076)), V3((0.0610, 0, 0.066)), V3((0.0610, 0, 0.050)), V3((0.0610, 0, 0.034)), V3((0.052, 0, 0.022)), V3((0.037, 0, 0.024))], 30), 0.0046, m[key], e)
    return e


def MU_round(P):
    import murmur as MU
    return MU.MI.round6(P, 3)


# ---------------------------------------------------------------- what tries the doors
def wetfur(m):
    """Nearly black, and wet."""
    if "hk_fur" not in m:
        q = m["hk_fur"] = GN.furmat("hk_fur", 0.02)
        p = q.node_tree.nodes["Principled BSDF"].inputs
        p["Roughness"].default_value, p["Specular IOR Level"].default_value = 0.30, 0.55
    return m["hk_fur"]


DUSK, DUSK2 = np.array((0.0150, 0.0165, 0.0200)), np.array((0.0420, 0.0430, 0.0480))


class Paw:
    """A hand as long as my arm. Two of its claws take something the way you take an egg. set(M, pinch): M = the place it takes, +Z up along the hand; pinch 0 open .. 1 closed."""

    def __init__(self, m):
        f = wetfur(m)
        e = self.root = H.empty("hk_paw")
        r = np.random.default_rng(3)

        def tone(P, N_):
            k = np.clip(0.5 + 0.5 * N_[:, 0:1] + 0.25 * r.normal(size=(len(P), 1)), 0, 1)
            return DUSK + (DUSK2 - DUSK) * k * 0.55

        def fur(nm, balls, n, L, lie, seed):
            o = bpy.data.objects.new(nm, GN.pelt(nm, balls, n, f, lambda P, N_: L, lie, tone, seed, 0.42, 0.7, 0.0024, 4))
            bpy.context.scene.collection.objects.link(o)
            o.parent = e
            return o
        dn = lambda P, N_: np.array((0, 0, -1.0)) * np.ones((len(P), 1))    # noqa: E731
        self.palm = fur("hk_palm", [((0, 0.06, 0.66), (0.170, 0.105, 0.170)), ((0, 0.10, 0.92), (0.125, 0.115, 0.240)), ((0, 0.16, 1.30), (0.150, 0.140, 0.340))], 15000, 0.085, dn, 5)
        seg = [((0, 0, 0.5), (0.047, 0.045, 0.545)), ((0, 0.004, 0.96), (0.060, 0.058, 0.16)), ((0, 0.0, 0.06), (0.050, 0.047, 0.10))]
        self.f = []
        for i in range(5):                                      # a finger of length 1 that is stretched to fit, its fur combed to the claw
            o = fur(f"hk_fin{i}", [(c, (a, b, q)) for c, (a, b, q) in seg], 3600, 0.052, dn, 20 + i)
            self.f.append(o)
        self.c = [clawmesh(f"hk_pc{i}", "hk_horn2", m) for i in range(4)]
        self.new = clawmesh("hk_pcn", "hk_horn2", m)            # the one that is growing back
        for o in self.c + [self.new]:
            o.parent = e
        u, P, O, r_ = _claw()
        R = np.array(((C(CLA), -S(CLA)), (S(CLA), C(CLA))))
        self.tip, self.base = (P[-1] @ R.T - CLP), (P[0] @ R.T - CLP)
        self.set()

    def _claw(self, o, tip, base, side, k=1.0):
        """Stands a claw with its point at tip and its thick end toward base; it bulges to `side`."""
        a, b = V3((0, *self.tip)), V3((0, *self.base))
        z0 = (b - a).normalized()
        x0 = V3((1, 0, 0))
        z1 = (V3(base) - V3(tip)).normalized()
        y1 = (V3(side) - z1 * V3(side).dot(z1)).normalized()
        y0 = z0.cross(x0)
        if (V3((0, 0, 0)) - a).dot(y0) < 0:
            y0 = -y0
            x0 = -x0
        A_ = Matrix((x0, y0, z0)).transposed()
        x1 = y1.cross(z1) if x0.dot(y0.cross(z0)) > 0 else -(y1.cross(z1))
        B_ = Matrix((x1, y1, z1)).transposed()
        Rm = B_ @ A_.inverted()
        o.matrix_local = tr(V3(tip) - Rm @ (a * k)) @ Rm.to_4x4() @ Matrix.Scale(k, 4)
        return V3(tip) + z1 * (b - a).length * k

    def _finger(self, o, base, knuckle, fat=1.0):
        d = V3(knuckle) - V3(base)
        o.matrix_local = tr(base) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((fat, fat, d.length, 1))

    def set(self, M=None, pinch=0.0, curl=0.0):
        self.root.matrix_world = M if M is not None else FAR
        g = 0.105 * (1 - pinch) + 0.016
        # the two that take it: thumb from the left, first finger from the right
        for o, c, s, kn in ((self.f[0], self.c[0], -1, (-0.115, 0.020, 0.585)), (self.f[1], self.c[1], 1, (0.105, 0.010, 0.560))):
            tip = V3((s * g, 0, 0.0))
            b = self._claw(c, tip, tip + V3((s * 0.085, 0.030, 0.200)), (s, 0.1, 0))
            self._finger(o, b - V3((0, 0, 0.012)), kn)
        # the others keep out of the way
        for i, (o, x, y, q) in enumerate(((self.f[2], 0.215, 0.085, 0.86), (self.f[3], 0.275, 0.150, 0.80), (self.f[4], -0.235, 0.120, 0.80))):
            b = V3((x * 1.28, y - 0.055, 0.395 + 0.03 * i - 0.03 * curl))
            self._finger(o, b, (x * 0.52, 0.05, 0.660), 0.94)
            if i == 1:                                          # here it is missing; the new one has begun to grow
                self._claw(self.new, b + V3((x * 0.10, -0.045, -0.052)), b, (x, -0.4, 0), 0.34)
            else:
                self._claw(self.c[2 + (i > 0)], b + V3((x * 0.32, -0.075, -0.185)), b, (x, -0.6, 0))

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]


class Hump:
    """The back of it, far off. Only that: a hill of wet fur with the light behind it."""

    def __init__(self, m):
        f = wetfur(m)
        lie = lambda P, N_: np.stack([0.4 * np.sign(P[:, 0]), np.zeros(len(P)), -np.ones(len(P))], 1)    # noqa: E731
        me = GN.pelt("hk_hump", [((0, 0, 1.7), (2.05, 1.5, 2.2)), ((1.35, 0.1, 2.35), (1.35, 1.1, 1.35)), ((-1.75, 0, 1.0), (1.45, 1.2, 1.35)), ((2.45, 0.0, 1.95), (0.72, 0.62, 0.66))], 15000, f, lambda P, N_: 0.62, lie, lambda P, N_: np.ones((len(P), 1)) * DUSK * 0.8, 9, 0.55, 0.6, 0.020, 4)
        self.o = bpy.data.objects.new("hk_hump", me)
        bpy.context.scene.collection.objects.link(self.o)
        self.set()

    def set(self, M=None):
        self.o.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- places
def setmats(m):
    n, g, met = D.mat, Q.gloss, BI._metal
    m["hk_clap"], m["hk_trim"] = n("hk_clap", (0.360, 0.375, 0.300), 0.8, (0.310, 0.325, 0.262), 3, 0.06), n("hk_trim", (0.560, 0.545, 0.480), 0.6, (0.500, 0.486, 0.425), 8, 0.05)
    m["hk_conc"] = n("hk_conc", (0.240, 0.235, 0.215), 0.92, (0.165, 0.162, 0.150), 5, 0.3)
    m["hk_lawn"], m["hk_blade"] = n("hk_lawn", (0.050, 0.095, 0.032), 1.0, (0.032, 0.066, 0.022), 24, 0.8), n("hk_blade", (0.070, 0.140, 0.040), 0.8, (0.110, 0.150, 0.050), 6)
    m["hk_shing"] = n("hk_shing", (0.085, 0.075, 0.068), 0.95, (0.055, 0.050, 0.046), 40, 0.6)
    m["hk_fir"] = BI.air(n("hk_fir", (0.020, 0.040, 0.030), 0.95, (0.012, 0.026, 0.020), 3), 0.0085, 0.93)
    m["hk_trunk"] = BI.air(n("hk_trunk", (0.095, 0.066, 0.048), 0.95, (0.045, 0.032, 0.025), 14, 0.9), 0.0085, 0.93)
    m["hk_grav"] = BI.air(n("hk_grav", (0.205, 0.180, 0.145), 0.98, (0.110, 0.096, 0.078), 55, 0.9), 0.0085, 0.93)
    m["hk_verge"] = BI.air(n("hk_verge", (0.060, 0.070, 0.034), 1.0, (0.036, 0.042, 0.022), 18, 0.9), 0.0085, 0.93)
    m["hk_hill"] = BI.air(n("hk_hill", (0.022, 0.036, 0.034), 1.0), 0.0042, 0.90)
    import khlong as KH
    m["hk_water"], m["hk_waterw"], m["hk_waterr"] = KH.water("hk_water", 0.055)
    m["hk_plank"] = U._wood("hk_plank", (0.165, 0.118, 0.080), (0.082, 0.056, 0.037), "z", 3.0, 0.35)
    m["hk_planky"], m["hk_plankx"] = U._wood("hk_planky", (0.150, 0.104, 0.068), (0.078, 0.052, 0.034), "y", 3.0, 0.35), U._wood("hk_plankx", (0.230, 0.150, 0.088), (0.130, 0.080, 0.046), "x", 4.0, 0.25)
    m["hk_gray"] = BI.air(U._wood("hk_gray", (0.205, 0.230, 0.235), (0.120, 0.132, 0.132), "z", 3.0, 0.35), 0.0085, 0.93)
    m["hk_floorb"] = BC.boards("hk_floorb", (0.190, 0.128, 0.080), (0.110, 0.070, 0.042), 0.16)
    m["hk_jet"] = BI.air(U._wood("hk_jet", (0.205, 0.175, 0.140), (0.115, 0.095, 0.075), "x", 3.0, 0.35), 0.0085, 0.93)
    m["hk_dusk"], m["hk_duskk"] = veil("hk_dusk", (0.36, 0.62, 0.78), 0.0, 0.50)
    m["hk_sign"] = VD.printed("hk_sign", "gaveback_sign.jpg")[0]
    m["hk_hull"], m["hk_hullb"] = g(n("hk_hull", (0.480, 0.470, 0.420), 0.45, (0.400, 0.392, 0.350), 5, 0.1), 0.4, 0.4), g(n("hk_hullb", (0.055, 0.125, 0.165), 0.45, (0.045, 0.105, 0.140), 5, 0.1), 0.4, 0.4)
    m["hk_oran"], m["hk_rope"] = n("hk_oran", (0.560, 0.200, 0.040), 0.7, (0.480, 0.165, 0.032), 12, 0.1), n("hk_rope", (0.330, 0.265, 0.165), 0.95, (0.240, 0.190, 0.115), 120, 0.8)
    m["hk_iron"], m["hk_can"] = met(n("hk_iron", (0.120, 0.125, 0.130), 0.45, (0.080, 0.084, 0.088), 20, 0.2), 0.8), met(n("hk_can", (0.420, 0.420, 0.410), 0.35, (0.320, 0.320, 0.312), 20, 0.1), 0.8)
    m["hk_raw"] = n("hk_raw", (0.480, 0.300, 0.150), 0.9, (0.380, 0.225, 0.105), 80, 0.4)
    m["hk_shade"] = g(n("hk_shade", (0.055, 0.115, 0.090), 0.3), 0.24, 0.5)
    m["hk_curt"] = n("hk_curt", (0.480, 0.330, 0.150), 0.95)
    return m


class Place:
    def _done(self):
        self.all = [o for o in fam(self.root) if o.type not in ("EMPTY", "LIGHT")]
        self.set(False)

    def set(self, on=True):
        show(self.all, on)


def firs(name, m, par, spots, seed=1):
    """(x, y, z, height)."""
    out = []
    for k in range(3):
        L = [q for i, q in enumerate(spots) if i % 3 == k]
        if L:
            r = random.Random(seed + k)
            o = D.merged(name, GT.fir_mesh(m["hk_fir"], seed + k, 9.0), [(x, y, z, h / 9.0, r.uniform(0, 6.28), 0.0) for x, y, z, h in L])
            o.parent = par
            out.append(o)
    return out


def boards(name, m, key, par, x0, x1, z0, z1, y, wd=0.185, gap=0.004, th=0.026, along="x", seed=1, holes=(), top=None):
    """A wall of upright boards from x0 to x1 (along x at depth y, or along y at x = y). holes: (x0, x1, z0, z1)."""
    r, it = random.Random(seed), []
    x = x0
    while x < x1 - 0.01:
        w = min(wd * r.uniform(0.92, 1.06), x1 - x)
        c = x + w / 2
        zt = z1 if top is None else top(c)
        cut = [(z0, zt)]
        for a, b, p, q in holes:
            if a - 0.02 < c < b + 0.02:
                cut = [s for u, v in cut for s in ((u, min(v, p)), (max(u, q), v)) if s[1] - s[0] > 0.03]
        for u, v in cut:
            d = r.uniform(-0.003, 0.003)
            M = tr((c, y + d, (u + v) / 2)) if along == "x" else tr((y + d, c, (u + v) / 2)) @ rot(PI / 2, 4, "Z")
            it.append((M, (w - gap, th, v - u)))
        x += w
    return BZ.boxes(name, it, m[key], par)


class Home(Place):
    """Our driveway at night: the garage in front of the car, the porch on the left."""

    def __init__(self, m):
        e = self.root = H.empty("hk_home")
        self.m = m
        r = random.Random(4)
        for x0, x1, y0, y1 in ((-2.0, 2.5, -14.0, -9.5), (-2.0, 2.5, -9.5, -5.0), (-2.0, 2.5, -5.0, -0.5), (-2.0, 2.5, -0.5, 6.2)):       # slabs
            bx("hk_slab", ((x0 + x1) / 2, (y0 + y1) / 2, -0.04), (x1 - x0 - 0.02, y1 - y0 - 0.02, 0.10), m["hk_conc"], e, 0.006)
        Q.plane("hk_lawn", -26, 26, -40, 30, -0.030, m["hk_lawn"], 2, 2, e)
        me = D.tuft(r, m["hk_blade"], 12, 0.075, 0.5)
        sp = [(r.uniform(2.52, 5.5), r.uniform(-6, 7), -0.03, r.uniform(0.6, 1.3), r.uniform(0, 6.28), 0) for _ in range(2600)] + [(r.uniform(-3.4, -2.03), r.uniform(-6, 7), -0.03, r.uniform(0.6, 1.3), r.uniform(0, 6.28), 0) for _ in range(900)]
        D.merged("hk_grass", me, sp).parent = e
        # the garage
        clap = lambda nm, x0, x1, z0, z1, y, holes=(): self._clap(nm, x0, x1, z0, z1, y, holes)    # noqa: E731
        clap("hk_gar", -2.6, 3.1, 0.0, 3.0, 6.30, ((-1.7, 2.2, -1, 2.35),))
        bx("hk_gdoor", (0.25, 6.36, 1.16), (3.84, 0.05, 2.32), m["hk_trim"], e, 0.0)
        for i in range(4):
            for j in range(4):
                bx("hk_gpan", (-1.20 + 0.965 * i, 6.330, 0.32 + 0.56 * j), (0.84, 0.03, 0.42), m["hk_trim"], e, 0.012)
        for x, z, a, b in ((-1.75, 1.17, 0.10, 2.40), (2.25, 1.17, 0.10, 2.40), (0.25, 2.40, 4.10, 0.12)):
            bx("hk_gtr", (x, 6.27, z), (a, 0.05, b), m["hk_trim"], e, 0.006)
        self._gable(-2.9, 3.4, 6.05, 3.0, 1.5)
        self.lamp(e, (0.25, 6.24, 2.72))
        # the house: a long wall that looks at us from the left, with the porch
        q = H.empty("hk_hw", e)
        q.matrix_local = tr((-5.60, 0, 0)) @ rot(PI / 2, 4, "Z")    # its x runs along +Y, its front looks to +X
        self._clap("hk_wal", -11.0, 6.3, 0.35, 3.3, 0.0, ((1.0, 2.0, 0, 2.55), (-2.6, -1.0, 1.15, 2.45), (-7.2, -5.6, 1.15, 2.45)), q)
        for x in (-1.8, -6.4):
            bx("hk_wing", (x, 0.05, 1.80), (1.56, 0.02, 1.26), m["hk_win"], q, 0.0)
            for s in (-1, 1):
                BL_curtain(m, q, x + s * 0.62, x + s * 0.12, 0.030, 1.18, 2.42)
            for a, b, c, d_ in ((x, 1.12, 1.76, 0.09), (x, 2.48, 1.76, 0.09), (x - 0.82, 1.80, 0.09, 1.40), (x + 0.82, 1.80, 0.09, 1.40), (x, 1.80, 0.045, 1.30), (x, 1.80, 1.60, 0.040)):
                bx("hk_wtr", (a, -0.035, b), (c, 0.05, d_), m["hk_trim"], q, 0.006)
        bx("hk_hdr", (1.5, 0.030, 1.44), (0.94, 0.05, 2.14), m["hk_hullb"], q, 0.006), bx("hk_hdrw", (1.5, 0.0, 1.95), (0.50, 0.012, 0.60), m["hk_win"], q, 0.0)
        for a, b, c, d_ in ((1.0, 1.45, 0.09, 2.2), (2.0, 1.45, 0.09, 2.2), (1.5, 2.56, 1.10, 0.09)):
            bx("hk_wtr", (a, -0.035, b), (c, 0.05, d_), m["hk_trim"], q, 0.006)
        self._lamp2(q, (2.35, -0.07, 2.05))
        bx("hk_por", (1.0, -0.95, 0.30), (5.6, 1.86, 0.10), m["hk_planky"], q, 0.006), bx("hk_porb", (1.0, -1.02, 0.10), (5.5, 1.66, 0.34), m["hk_trim"], q, 0.0)
        for i in range(2):
            bx("hk_stp", (1.5, -2.02 - 0.27 * i, 0.21 - 0.12 * i), (1.5, 0.30, 0.09), m["hk_planky"], q, 0.006)
        for x in (-1.7, 0.45, 2.55, 3.7):
            bx("hk_post", (x, -1.80, 1.60), (0.11, 0.11, 2.52), m["hk_trim"], q, 0.010)
        for a, b in ((-1.7, 0.45), (2.55, 3.7)):
            bx("hk_ral", ((a + b) / 2, -1.80, 1.16), (b - a, 0.06, 0.05), m["hk_trim"], q, 0.008), bx("hk_ral", ((a + b) / 2, -1.80, 0.50), (b - a, 0.05, 0.05), m["hk_trim"], q, 0.008)
            for x in np.arange(a + 0.14, b - 0.05, 0.13):
                bx("hk_bal", (float(x), -1.80, 0.83), (0.030, 0.030, 0.62), m["hk_trim"], q, 0.0)
        o = bx("hk_proof", (1.0, -0.95, 2.98), (6.0, 2.10, 0.09), m["hk_shing"], q, 0.006)
        o.matrix_local = tr((1.0, -0.95, 2.98)) @ rot(0.12, 4, "X") @ tr((-1.0, 0.95, -2.98)) @ o.matrix_local if False else o.matrix_local
        bx("hk_pfas", (1.0, -1.98, 2.90), (6.02, 0.05, 0.16), m["hk_trim"], q, 0.006)
        o = bx("hk_rof", (-2.3, 1.2, 4.0), (18.0, 3.6, 0.10), m["hk_shing"], q, 0.0)
        o.rotation_euler = (0.62, 0, 0)
        # what stands around it
        firs("hk_hfir", m, e, [(-16 + 3.1 * i + r.uniform(-1, 1), 15 + r.uniform(0, 8), 0, r.uniform(9, 15)) for i in range(12)] + [(-20 + r.uniform(-4, 3), -34 + 5 * i, 0, r.uniform(8, 13)) for i in range(9)] + [(11 + r.uniform(0, 6), -24 + 4.5 * i, 0, r.uniform(7, 12)) for i in range(9)] + [(-14 + 4 * i, -36 + r.uniform(-4, 3), 0, r.uniform(8, 13)) for i in range(8)], 3)
        T = lambda n, P, q_, mt: D.tube(n, [V3(p) for p in P], q_, mt, e)    # noqa: E731
        bx("hk_mpost", (3.4, -9.0, 0.55), (0.09, 0.09, 1.1), m["hk_trim"], e, 0.006)
        o = D.loft("hk_mbox", [[(3.4 + 0.095 * x, -9.0 + y, 1.10 + z) for x, z in [(-1, 0), (1, 0), (1, 0.12)] + [(C(a), 0.12 + 0.095 * S(a)) for a in np.linspace(0.15, PI - 0.15, 12)] + [(-1, 0.12)]] for y in (-0.24, 0.24)], m["hk_iron"], e)
        _sharp(o)
        self.fly = [SA.BY_ball("hk_fly", 0.011, m["hk_fly"], None, 10, 8) for _ in range(16)]
        self._done()

    def _clap(self, nm, x0, x1, z0, z1, y, holes=(), par=None):
        """Lapped boards; the front looks to -Y."""
        it = []
        z = z0
        while z < z1:
            cut = [(x0, x1)]
            for a, b, p, q in holes:
                if p < z + 0.07 < q:
                    cut = [s for u, v in cut for s in ((u, min(v, a)), (max(u, b), v)) if s[1] - s[0] > 0.02]
            for u, v in cut:
                it.append((tr(((u + v) / 2, y, z + 0.075)) @ rot(-0.075, 4, "X"), (v - u, 0.018, 0.162)))
            z += 0.140
        BZ.boxes(nm, it, self.m["hk_clap"], par or self.root)
        for u, v, p, q in self._solid(x0, x1, z0, z1, holes):
            bx(nm + "b", ((u + v) / 2, y + 0.06, (p + q) / 2), (v - u, 0.08, q - p), self.m["hk_black"], par or self.root, 0.0)

    def _solid(self, x0, x1, z0, z1, holes):
        X = sorted({x0, x1, *(q for h in holes for q in h[:2])})
        for a, b in zip(X, X[1:]):
            h = [q for q in holes if q[0] <= a and q[1] >= b]
            if not h:
                yield a, b, z0, z1
            else:
                if h[0][2] > z0:
                    yield a, b, z0, h[0][2]
                yield a, b, h[0][3], z1

    def _gable(self, x0, x1, y, z, h):
        m, e = self.m, self.root
        c = (x0 + x1) / 2
        E.solid("hk_gab", [(x0 + 0.3, y + 0.26, z), (x1 - 0.3, y + 0.26, z), (c, y + 0.26, z + h - 0.15)], [(0, 1, 2)], m["hk_clap"], e, False)
        for s, x in ((-1, x0), (1, x1)):
            a = math.atan2(h, c - x if s < 0 else x - c)
            L = math.hypot(h, c - x)
            o = bx("hk_groof", (0, 0, 0), (L + 0.1, 3.4, 0.09), m["hk_shing"], e, 0.0)
            o.matrix_local = tr(((x + c) / 2, y + 1.55, z + h / 2)) @ rot(s * a if s > 0 else -a, 4, "Y")
            o = bx("hk_gfas", (0, 0, 0), (L + 0.1, 0.04, 0.15), m["hk_trim"], e, 0.0)
            o.matrix_local = tr(((x + c) / 2, y - 0.17, z + h / 2 - 0.02)) @ rot(s * a if s > 0 else -a, 4, "Y")

    def lamp(self, par, at):
        """A round shade on a bent arm."""
        m = self.m
        D.tube("hk_larm", D.bez([V3(at), V3(at) + V3((0, -0.16, 0.12)), V3(at) + V3((0, -0.34, 0.08)), V3(at) + V3((0, -0.36, -0.02))], 14), 0.011, m["hk_iron"], par)
        q = lathe("hk_lshade", [(0.020, 0.060), (0.030, 0.055), (0.050, 0.020), (0.150, -0.045), (0.154, -0.050), (0.146, -0.046), (0.046, 0.012)], m["hk_shade"], par, (0, 0, 0), 40, False)
        q.location = V3(at) + V3((0, -0.36, -0.03))
        o = SA.BY_ball("hk_lbulb", 0.036, m["hk_porch"], par, 20, 14)
        o.location = V3(at) + V3((0, -0.36, -0.055))
        o.visible_shadow = False

    def _lamp2(self, par, at):
        """The lantern beside the door."""
        m = self.m
        c = V3(at)
        bx("hk_lnb", tuple(c + V3((0, 0.03, 0.02))), (0.09, 0.03, 0.20), m["hk_iron"], par, 0.004), D.tube("hk_lna", [c + V3((0, 0.02, 0.10)), c + V3((0, -0.06, 0.13)), c + V3((0, -0.11, 0.10))], 0.008, m["hk_iron"], par)
        o = lathe("hk_lng", [(0.0001, -0.10), (0.042, -0.10), (0.050, 0.055), (0.0001, 0.056)], m["hk_porch"], par, (0, 0, 0), 6)
        o.location = c + V3((0, -0.11, 0))
        o.visible_shadow = False
        for z, a, b in ((0.055, 0.066, 0.015), (-0.115, 0.050, 0.044)):
            q = lathe("hk_lnt", [(0.0001, 0.050 if z > 0 else 0.0), (b, 0.030 if z > 0 else 0.0), (a, 0.0 if z > 0 else 0.016), (0.0001, 0.0 if z > 0 else 0.016)], m["hk_iron"], par, (0, 0, 0), 6)
            q.location = c + V3((0, -0.11, z))

    PORCH = V3((-5.60 + 0.16, 2.35, 2.05))                      # where that light is, in the world
    GARAGE = V3((0.25, 5.86, 2.62))

    def flies(self, t, k=1.0):
        """Fireflies over the lawn."""
        self.m["hk_flyk"].default_value = 26.0 * k
        for i, o in enumerate(self.fly):
            r = random.Random(50 + i)
            x, y = r.uniform(-4.4, -2.4) if i % 3 else r.uniform(3.0, 5.0), r.uniform(-7, 5)
            a, b, c = (r.uniform(0.25, 0.7) for _ in range(3))
            on = k > 0 and S(t * r.uniform(1.5, 2.4) + 6 * r.random()) > 0.15
            o.matrix_world = tr((x + 0.5 * S(a * t + i), y + 0.6 * S(b * t + 2 * i), 0.75 + 0.45 * r.random() + 0.2 * S(c * t + 3 * i))) if on else FAR


def BL_curtain(m, par, x0, x1, y, z0, z1):
    """Half a curtain, folded."""
    a, b = min(x0, x1), max(x0, x1)
    K.sheet("hk_cur", lambda u, v: (a + (b - a) * u, y + 0.014 * np.sin(u * 34) * (0.5 + 0.5 * v), z0 + (z1 - z0) * v), 46, 6, m["hk_curt"], par)


class Shore(Place):
    """The lake: water from y0 on, the far side with its forest, hills in the haze. (Put at LX and at WX.)"""

    def __init__(self, m, X, y0=9.0, z=-2.0, seed=1, name="hk_lake"):
        e = self.root = H.empty(name, None, (X, 0, 0))
        r = random.Random(seed)
        Q.plane(name + "w", -420, 420, y0, 460, z, m["hk_water"], 2, 2, e)
        firs(name + "f", m, e, [(-330 + 3.5 * i + r.uniform(-2, 2), 262 + 26 * S(i * 0.05 + seed) + r.uniform(0, 14), z, r.uniform(11, 21)) for i in range(190)], 5 + seed)
        for j, (y, h) in enumerate(((330, 30), (430, 58))):
            xs = np.linspace(-620, 620, 260)
            zz = h * (0.55 + 0.45 * np.sin(xs * 0.0061 + j + seed) * np.sin(xs * 0.0023 + 2 * j) + 0.10 * np.sin(xs * 0.031 + j) + 0.03 * np.sin(xs * 0.13 + 2 * j))
            n = len(xs)
            E.solid(name + "h", [(float(x), y, float(a)) for x, a in zip(xs, zz)] + [(float(x), y, z) for x in xs], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m["hk_hill"], e, False)
        self._done()
        for o in self.all:
            o.visible_shadow = False


class Lookout(Place):
    """Gravel, a log so that nobody drives into the lake, pines. The car stands at x = LX, y = 0."""

    def __init__(self, m):
        e = self.root = H.empty("hk_look", None, (LX, 0, 0))
        r = random.Random(7)

        def zf(x, y):
            x, y = np.asarray(x, float), np.asarray(y, float)
            return 0.012 * np.sin(1.9 * x + 0.7 * y) * np.sin(1.3 * y) - 2.6 * np.clip((y - 6.0) / 6.0, 0, 1) ** 1.5 + 1.6 * np.clip((np.abs(x) - 7) / 9, 0, 1) ** 1.4 * np.clip((12 - y) / 10, 0, 1)
        self.zf = zf
        V_ = SA.gridfast("hk_lgr", *(lambda X, Y: (X, Y, zf(X, Y)))(*np.meshgrid(np.linspace(-34, 34, 150), np.linspace(-44, 16, 150))), m["hk_grav"], {})
        V_.parent = e
        for x in (-3.0, 3.0):
            bx("hk_bpost", (x, 5.0, 0.22), (0.20, 0.20, 0.64), m["hk_trunk"], e, 0.02)
        rows = [[(x, 5.0 + 0.150 * (1 + 0.04 * S(3 * a + x)) * C(a), 0.44 + 0.150 * (1 + 0.04 * S(3 * a + x)) * S(a)) for a in [2 * PI * i / 28 for i in range(28)]] for x in np.linspace(-3.7, 3.7, 30)]
        _sharp(D.loft("hk_log", rows, m["hk_trunk"], e), 0.8)
        side = [(s * r.uniform(6.5, 22), r.uniform(-32, 6), r.uniform(9, 17)) for s in (-1, 1) for _ in range(44)] + [(r.uniform(-24, 24), r.uniform(-44, -26), r.uniform(10, 17)) for _ in range(26)]
        firs("hk_lfir", m, e, [(x, y, float(zf(x, y)) - 0.2, h) for x, y, h in side], 11)
        me = D.tuft(r, m["hk_verge"], 14, 0.30, 0.7)
        D.merged("hk_ltuf", me, [(x, y, float(zf(x, y)) - 0.01, r.uniform(0.5, 1.4), r.uniform(0, 6.28), 0) for x, y in ((r.choice((-1, 1)) * r.uniform(3.6, 12), r.uniform(-14, 7)) for _ in range(900))]).parent = e
        self._done()


class Road(Place):
    """The road through the forest, along +Y."""

    def __init__(self, m):
        e = self.root = H.empty("hk_road", None, (RX, 0, 0))
        r = random.Random(9)
        cx = self.cx = lambda y: 0.0 * np.asarray(y, float)     # noqa: E731

        def zf(x, y):
            x = np.asarray(x, float)
            a = np.abs(x)
            return 0.035 * np.exp(-(a / 0.35) ** 2) - 0.018 * np.exp(-((a - 0.80) / 0.22) ** 2) + 0.55 * np.clip((a - 2.6) / 4.5, 0, 1) ** 1.3 + 0.02 * np.sin(2.3 * x + 0.8 * np.asarray(y, float))
        X, Y = np.meshgrid(np.concatenate([np.linspace(-30, -3, 24), np.linspace(-2.9, 2.9, 59), np.linspace(3, 30, 24)]), np.linspace(-70, 110, 220))
        V_ = SA.gridfast("hk_rgr", X, Y, zf(X, Y), m["hk_grav"], {})
        V_.parent = e
        P = [(s * (4.6 + 14 * r.random() ** 1.6), r.uniform(-66, 108), r.uniform(10, 18)) for s in (-1, 1) for _ in range(150)]
        firs("hk_rfir", m, e, [(x, y, float(zf(x, y)) - 0.2, h) for x, y, h in P], 21)
        me = D.tuft(r, m["hk_verge"], 14, 0.32, 0.7)
        D.merged("hk_rtuf", me, [(x, y, float(zf(x, y)) - 0.01, r.uniform(0.5, 1.5), r.uniform(0, 6.28), 0) for x, y in ((r.choice((-1, 1)) * (2.3 + 3.5 * r.random() ** 1.5), r.uniform(-26, 46)) for _ in range(2400))]).parent = e
        self._done()


DHX, DFX, DZ = -1.05, -2.00, 2.12                               # the boathouse door: hinge, free edge, height
NAIL = V3((-1.70, 0.028, 1.50))                                 # from the door's own frame (x as in the room, y from its middle)
TAB = (-0.75, 1.25, 2.30, 3.08, 0.86)                           # the bench


class Shed(Place):
    """Walt's boathouse, inside and out. parts: inside and outside are shown apart. set(inside, outside, door, swing of the lamp)."""

    def __init__(self, m):
        self.m = m
        e = self.root = H.empty("hk_shed", None, (WX, 0, 0))
        i_, o_ = self.inn, self.out = H.empty("hk_inn", e), H.empty("hk_out", e)
        T = lambda n, P, q, mt, par: D.tube(n, [V3(p) for p in P], q, mt, par)    # noqa: E731
        hole = ((DFX - 0.01, DHX + 0.01, -1, DZ + 0.02), (0.55, 1.75, 1.15, 2.05))
        # ---- inside
        bx("hk_sfl", (0, 3.0, -0.03), (5.3, 6.1, 0.06), m["hk_floorb"], i_, 0.0)
        boards("hk_sl", m, "hk_plank", i_, 0.0, 6.0, 0.0, 3.05, -2.60, 0.185, 0.013, 0.026, "y", 3)          # the wall with the light between the boards
        boards("hk_sr", m, "hk_plank", i_, 0.0, 6.0, 0.0, 3.05, 2.60, 0.185, 0.0005, 0.026, "y", 4), boards("hk_sb", m, "hk_plank", i_, -2.6, 2.6, 0.0, 4.5, 0.0, 0.185, 0.0005, 0.026, "x", 5)
        boards("hk_sf", m, "hk_plank", i_, -2.6, 2.6, 0.0, 4.5, 5.985, 0.185, 0.0005, 0.026, "x", 6, hole)
        for x, z, a, b in ((DFX - 0.075, 1.09, 0.19, 2.20), (DHX + 0.075, 1.09, 0.19, 2.20), ((DFX + DHX) / 2, DZ + 0.078, 1.24, 0.21), (1.15, 1.08, 1.48, 0.15), (1.15, 2.12, 1.48, 0.15), (0.50, 1.60, 0.14, 1.0), (1.80, 1.60, 0.14, 1.0), (1.15, 1.60, 0.035, 0.92), (1.15, 1.60, 1.24, 0.035)):
            bx("hk_ifr", (x, 5.958, z), (a, 0.030, b), m["hk_plankx"], i_, 0.004)
        for y in (0.06, 2.0, 4.0, 5.93):                        # posts and rafters
            for s in (-1, 1):
                bx("hk_spo", (s * 2.53, y, 1.52), (0.10, 0.10, 3.04), m["hk_plank"], i_, 0.006)
                T("hk_raf", [(s * 2.66, y, 2.98), (0, y, 4.36)], 0.060, m["hk_plankx"], i_)
            bx("hk_tie", (0, y, 3.02), (5.2, 0.10, 0.14), m["hk_plankx"], i_, 0.006)
        for z in (0.55, 2.42):                                  # rails along the wall with the gaps
            bx("hk_srl", (-2.565, 3.0, z), (0.035, 5.9, 0.10), m["hk_planky"], i_, 0.004)
        for s in (-1, 1):
            o = bx("hk_sro", (0, 0, 0), (3.10, 6.4, 0.05), m["hk_planky"], i_, 0.0)
            o.matrix_local = tr((s * 1.36, 3.0, 3.76)) @ rot(s * 0.478, 4, "Y")
        self.glow = Q.plane("hk_sglow", -0.1, 6.1, 0.0, 3.05, 0.0, m["hk_dusk"], 2, 2, i_)
        self.glow.matrix_local = tr((-2.72, 0, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        self._bench(i_), self._things(i_)
        # ---- outside
        boards("hk_of", m, "hk_gray", o_, -2.72, 2.72, -0.30, 3.05, 6.045, 0.20, 0.006, 0.022, "x", 8, hole, lambda x: 3.02 + 1.44 * (1 - abs(x) / 2.72))
        for s in (-1, 1):
            boards("hk_os", m, "hk_gray", o_, -0.05, 6.05, -0.30, 3.05, s * 2.72, 0.20, 0.004, 0.022, "y", 9 + s)
            o = bx("hk_oro", (0, 0, 0), (3.34, 6.9, 0.07), m["hk_shing"], o_, 0.0)
            o.matrix_local = tr((s * 1.44, 3.0, 3.86)) @ rot(s * 0.478, 4, "Y")
            bx("hk_ocr", (s * 2.74, 6.06, 1.38), (0.12, 0.05, 3.36), m["hk_trim"], o_, 0.004)
        for x, z, a, b in ((DFX - 0.05, 1.06, 0.10, 2.16), (DHX + 0.05, 1.06, 0.10, 2.16), ((DFX + DHX) / 2, DZ + 0.07, 1.06, 0.12), (1.15, 1.10, 1.36, 0.08), (1.15, 2.10, 1.36, 0.08), (0.52, 1.60, 0.08, 1.0), (1.78, 1.60, 0.08, 1.0), (1.15, 1.60, 0.04, 0.92)):
            bx("hk_ofr", (x, 6.075, z), (a, 0.05, b), m["hk_trim"], o_, 0.004)
        self.win = bx("hk_owin", (1.15, 5.99, 1.60), (1.20, 0.010, 0.90), m["hk_win"], o_, 0.0)
        s_ = VD.leaflet("hk_osign", [V3((1.30, 6.125, 2.52)), V3((-1.30, 6.125, 2.52)), V3((-1.30, 6.125, 3.27)), V3((1.30, 6.125, 3.27))], [(0, 0), (1, 0), (1, 1), (0, 1)], m["hk_sign"], o_)
        bx("hk_osb", (0, 6.10, 2.895), (2.64, 0.035, 0.79), m["hk_trim"], o_, 0.004)
        Home._lamp2(self, o_, (0, 0, 0)) if False else None
        c = V3((-0.72, 6.09, 2.02))
        T("hk_olna", [c, c + V3((0, 0.10, 0.10)), c + V3((0, 0.20, 0.06))], 0.009, m["hk_iron"], o_)
        q = lathe("hk_olng", [(0.0001, -0.12), (0.040, -0.12), (0.058, -0.06), (0.052, 0.0), (0.030, 0.03), (0.0001, 0.03)], m["hk_porch"], o_, (0, 0, 0), 24)
        q.location = c + V3((0, 0.20, 0.0))
        q.visible_shadow = False
        q = lathe("hk_olnt", [(0.0001, 0.060), (0.020, 0.055), (0.085, 0.030), (0.086, 0.026), (0.0001, 0.030)], m["hk_iron"], o_, (0, 0, 0), 24)
        q.location = c + V3((0, 0.20, 0.0))
        # the ground, the jetty

        def zf(x, y):
            x, y = np.asarray(x, float), np.asarray(y, float)
            return -0.02 + 0.012 * np.sin(1.9 * x + 0.7 * y) * np.sin(1.3 * y) - 1.6 * np.clip((y - 6.0) / 5.0, 0, 1) ** 1.2 + 1.4 * np.clip((-6 - x) / 9, 0, 1) ** 1.3 + 1.2 * np.clip((x - 13) / 9, 0, 1) ** 1.3
        self.zf = zf
        X, Y = np.meshgrid(np.linspace(-34, 38, 160), np.linspace(-44, 15, 140))
        g = SA.gridfast("hk_ogr", X, Y, zf(X, Y), m["hk_grav"], {})
        g.parent = o_
        r = random.Random(13)
        BZ.boxes("hk_ojet", [(tr((-1.35, 6.30 + 0.165 * i, -0.02)) @ rot(r.uniform(-.012, .012), 4, "Z"), (1.70, 0.150, 0.040)) for i in range(58)], m["hk_jet"], o_)
        for i in range(6):
            for s in (-1, 1):
                lathe("hk_ojp", [(0.0001, -2.4), (0.075, -2.4), (0.070, 0.42), (0.0001, 0.44)], m["hk_trunk"], o_, (-1.35 + s * 0.90, 7.0 + 1.75 * i, 0), 16)
        trees = [(-s_x, r.uniform(-34, 4), r.uniform(10, 17)) for s_x in (r.uniform(7.5, 26) for _ in range(40))] + [(r.uniform(14, 34), r.uniform(-34, 4), r.uniform(10, 17)) for _ in range(34)] + [(r.uniform(-16, 26), r.uniform(-40, -9), r.uniform(10, 18)) for _ in range(46)]
        firs("hk_ofir", m, o_, [(x, y, float(zf(x, y)) - 0.2, h) for x, y, h in trees], 31)
        me = D.tuft(r, m["hk_verge"], 14, 0.30, 0.7)
        D.merged("hk_otuf", me, [(x, y, float(zf(x, y)) - 0.01, r.uniform(0.5, 1.4), r.uniform(0, 6.28), 0) for x, y in ((r.choice((-1, 1)) * r.uniform(3.0, 14) + (0 if r.random() < .5 else 4), r.uniform(-12, 7)) for _ in range(900)) if not (3.6 < x < 9.6 and y > -8)]).parent = o_
        # ---- the door belongs to both
        h = self.door = H.empty("hk_sdoor", e, (DHX, 6.0, 0))
        q = H.empty("hk_sdg", h, (-DHX, 0, 0))
        w = (DHX - DFX - 0.012) / 5
        for k in range(5):
            bx("hk_sdb", (DFX + 0.006 + w * (k + 0.5), 0, DZ / 2), (w - 0.005, 0.036, DZ - 0.02), m["hk_plank"], q, 0.003)
        for z in (0.35, 1.05, 1.80):
            bx("hk_sdr", ((DFX + DHX) / 2, -0.032, z), (0.90, 0.026, 0.13), m["hk_planky"], q, 0.004)
        for z in (0.35, 1.80):
            bx("hk_sdh", (DHX - 0.20, 0.0215, z), (0.42, 0.006, 0.045), m["hk_iron"], q, 0.002)
        T("hk_sdp", [(DFX + 0.09, -0.045, 0.95), (DFX + 0.09, -0.085, 0.97), (DFX + 0.09, -0.085, 1.10), (DFX + 0.09, -0.045, 1.12)], 0.009, m["hk_iron"], q)
        o = lathe("hk_nail", [(0.0001, 0.075), (0.0085, 0.074), (0.0085, 0.069), (0.0042, 0.067), (0.0042, -0.01)], m["hk_iron"], q, (0, 0, 0), 14)
        o.matrix_local = tr(NAIL - V3((0, 0.012, 0))) @ rot(-PI / 2, 4, "X")
        self.dor = [o for o in fam(h) if o.type != "EMPTY"]
        self.ins, self.outs = [o for o in fam(i_) if o.type not in ("EMPTY", "LIGHT")], [o for o in fam(o_) if o.type not in ("EMPTY", "LIGHT")]
        self.all = self.ins + self.outs + self.dor
        self.set()

    def _bench(self, e):
        m = self.m
        x0, x1, y0, y1, z = TAB
        for i in range(4):
            w = (y1 - y0) / 4
            bx("hk_bt", ((x0 + x1) / 2, y0 + w * (i + 0.5), z - 0.030), (x1 - x0, w - 0.004, 0.060), m["hk_plankx"], e, 0.006)
        for x in (x0 + 0.12, x1 - 0.12):
            for y in (y0 + 0.08, y1 - 0.08):
                bx("hk_bl", (x, y, (z - 0.06) / 2), (0.09, 0.09, z - 0.06), m["hk_plank"], e, 0.006)
        bx("hk_bs", ((x0 + x1) / 2, (y0 + y1) / 2, 0.24), (x1 - x0 - 0.2, y1 - y0 - 0.1, 0.03), m["hk_plankx"], e, 0.004)
        # a vice, a jar with brushes, tins, a rag
        q = H.empty("hk_vice", e, (x1 - 0.24, y0 + 0.20, z))
        lathe("hk_v0", [(0.0001, 0.0), (0.085, 0.0), (0.085, 0.020), (0.050, 0.035), (0.045, 0.080), (0.0001, 0.082)], m["hk_iron"], q, (0, 0, 0), 32)
        bx("hk_v1", (0, 0.03, 0.115), (0.10, 0.16, 0.075), m["hk_iron"], q, 0.012), bx("hk_v1", (0, -0.035, 0.165), (0.130, 0.030, 0.075), m["hk_iron"], q, 0.006), bx("hk_v1", (0, -0.095, 0.150), (0.130, 0.034, 0.105), m["hk_iron"], q, 0.008)
        D.tube("hk_v2", [V3((0, -0.10, 0.115)), V3((0, -0.20, 0.115))], 0.012, m["hk_can"], q), D.tube("hk_v3", [V3((-0.085, -0.19, 0.095)), V3((0.085, -0.19, 0.135))], 0.0065, m["hk_can"], q)
        lathe("hk_jar", [(0.0001, 0.004), (0.040, 0.004), (0.044, 0.010), (0.044, 0.105), (0.041, 0.112), (0.041, 0.016), (0.0001, 0.012)], m["hk_can"], e, (x1 - 0.40, y1 - 0.14, z), 32, False)
        for i in range(5):
            a = 1.2 * i + 0.4
            p, t_ = V3((x1 - 0.40 + 0.012 * C(a), y1 - 0.14 + 0.012 * S(a), z + 0.02)), V3((x1 - 0.40 + 0.055 * C(a), y1 - 0.14 + 0.055 * S(a), z + 0.215 + 0.02 * (i % 3)))
            D.tube("hk_br", [p, t_], 0.0055, m[("hk_raw", "hk_hullb", "hk_oran")[i % 3]], e)
            D.tube("hk_brt", [t_, t_ + (t_ - p).normalized() * 0.045], 0.011, m["hk_rope"], e)
        for i, (x, y, k) in enumerate(((x1 - 0.12, y1 - 0.13, "hk_hullb"), (x1 - 0.25, y1 - 0.11, "hk_oran"))):
            lathe("hk_tin", [(0.0001, 0.0), (0.052, 0.0), (0.052, 0.115), (0.0535, 0.118), (0.050, 0.121), (0.0001, 0.119)], m[k], e, (x, y, z), 32)
        # the lamp over it
        L = self.lampe = H.empty("hk_blamp", e, ((x0 + x1) / 2, (y0 + y1) / 2 - 0.02, 3.02))
        D.tube("hk_bcord", [V3((0, 0, 0)), V3((0, 0, -0.95))], 0.0050, m["hk_black"], L)
        lathe("hk_bshd", [(0.022, -0.900), (0.030, -0.905), (0.045, -0.935), (0.120, -0.975), (0.200, -1.035), (0.205, -1.040), (0.198, -1.034), (0.116, -0.968), (0.040, -0.928)], m["hk_shade"], L, (0, 0, 0), 48, False)
        o = SA.BY_ball("hk_bbulb", 0.040, m["hk_bulb"], L, 24, 16)
        o.location, o.visible_shadow = (0, 0, -1.018), False

    LAMP = V3((0.25, 2.67, 3.02))

    def _things(self, e):
        """A rowing boat upside down, oars, a ring, ropes, an engine, shelves."""
        m = self.m
        q = H.empty("hk_boat", e, (1.78, 3.45, 0.78))
        rows = []
        for y in np.linspace(-1.70, 1.70, 40):
            u = abs(y) / 1.70
            w, h = 0.60 * (1 - u ** 2.6) ** 0.7 * (1.0 if y < 0 else 1.0) + 0.020, 0.44 + 0.10 * u ** 2
            rows.append([(w * math.copysign(abs(C(a)) ** 0.72, C(a)), y, h * S(a) ** 0.80 - 0.10 * u ** 3) for a in np.linspace(0.0, PI, 33)])
        D.loft("hk_hull", rows, m["hk_hull"], q, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.018
        for s in (-1, 1):
            D.tube("hk_gun", [V3((s * (0.615 * (1 - (abs(y) / 1.72) ** 2.6) ** 0.7 + 0.024), y, -0.10 * (abs(y) / 1.7) ** 3 + 0.01)) for y in np.linspace(-1.69, 1.69, 26)], 0.020, m["hk_hullb"], q)
        D.tube("hk_keel", [V3((0, y, 0.452 + 0.02 * (abs(y) / 1.7) ** 2)) for y in np.linspace(-1.6, 1.6, 12)], 0.018, m["hk_hullb"], q)
        for y in (2.55, 4.35):                                  # trestles
            bx("hk_tr", (1.78, y, 0.735), (1.25, 0.08, 0.07), m["hk_plankx"], e, 0.004)
            for s in (-1, 1):
                for d in (-0.20, 0.20):
                    D.tube("hk_trl", [V3((1.78 + s * 0.48, y, 0.71)), V3((1.78 + s * 0.58, y + d, 0.0))], 0.026, m["hk_plank"], e)
        for i, x in enumerate((-1.75, -1.48)):                  # oars on the back wall
            D.tube("hk_oar", [V3((x, 0.075, 0.75)), V3((x, 0.075, 2.55))], 0.020, m["hk_raw"], e)
            o = D.loft("hk_oarb", [[(x + w * C(a), 0.075 + 0.010 * S(a), z) for a in [2 * PI * k / 20 for k in range(20)]] for w, z in ((0.020, 0.82), (0.060, 0.66), (0.072, 0.40), (0.060, 0.22), (0.010, 0.20))], m["hk_hullb"], e)
        for i in range(8):                                      # a ring, orange and white
            a0 = PI * i / 4
            D.loft("hk_ring", [[((0.27 + 0.062 * C(b_)) * C(a) - 0.40, 0.085 + 0.052 * S(b_), (0.27 + 0.062 * C(b_)) * S(a) + 2.05) for b_ in [2 * PI * k / 20 for k in range(20)]] for a in np.linspace(a0, a0 + PI / 4, 8)], m["hk_oran" if i % 2 else "hk_hull"], e, cap=False)
        for x, z, R in ((0.62, 1.95, 0.17), (1.10, 2.02, 0.15)):  # coils of rope
            for k in range(5):
                r = random.Random(k + int(100 * x))
                o = B.torus("hk_coil", R + 0.012 * k, 0.0095, 0.0, m["hk_rope"], e, 1.35 - 0.02 * k)
                o.matrix_local = tr((x + 0.010 * r.random(), 0.058 + 0.013 * k, z - 0.012 * k * r.random())) @ rot(PI / 2, 4, "X") @ rot(0.05 * (r.random() - 0.5), 4, "Z")
        q = H.empty("hk_eng", e, (1.50, 0.50, 0.0))            # an outboard engine on its stand
        bx("hk_es", (0, 0, 0.80), (0.50, 0.05, 0.16), m["hk_plankx"], q, 0.004)
        for s in (-1, 1):
            D.tube("hk_el", [V3((s * 0.20, 0.0, 0.86)), V3((s * 0.24, 0.26, 0.0))], 0.024, m["hk_plank"], q), D.tube("hk_el", [V3((s * 0.20, 0.0, 0.86)), V3((s * 0.24, -0.20, 0.0))], 0.024, m["hk_plank"], q)
        N.pillow("hk_eh", [((0, 0.10, 0.90), 0.120, 0.170, "z"), ((0, 0.10, 0.94), 0.135, 0.190, "z"), ((0, 0.10, 1.16), 0.130, 0.185, "z"), ((0, 0.09, 1.23), 0.095, 0.140, "z")], m["hk_hullb"], q), bx("hk_ew", (0, 0.10, 1.045), (0.274, 0.386, 0.030), m["hk_hull"], q, 0.01)
        D.tube("hk_esh", [V3((0, 0.12, 0.90)), V3((0, 0.12, 0.22))], 0.036, m["hk_iron"], q), D.tube("hk_eg", [V3((0, 0.02, 0.20)), V3((0, 0.28, 0.20))], 0.042, m["hk_iron"], q)
        for k in range(3):
            a = 2 * PI * k / 3
            o = SA.BY_ball("hk_ep", 0.062, m["hk_can"], q, 18, 12)
            o.matrix_local = tr((0.075 * C(a), 0.29, 0.20 + 0.075 * S(a))) @ rot(-a, 4, "Y") @ rot(0.5, 4, "X") @ Matrix.Diagonal((1.0, 0.13, 0.55, 1))
        for j, z in enumerate((1.45, 1.95)):                    # shelves on the right, over the boat
            bx("hk_sh", (2.42, 1.35, z), (0.28, 1.9, 0.03), m["hk_plankx"], e, 0.004)
            r = random.Random(30 + j)
            y = 0.50
            while y < 2.20:
                w = r.uniform(0.035, 0.065)
                lathe("hk_st", [(0.0001, 0), (w, 0), (w, 1.9 * w + 0.03), (w * 0.94, 1.9 * w + 0.036), (0.0001, 1.9 * w + 0.034)], m[r.choice(("hk_can", "hk_hullb", "hk_oran", "hk_hull", "hk_iron", "hk_shade"))], e, (2.42 + r.uniform(-.04, .04), y + w, z + 0.015), 24)
                y += 2 * w + r.uniform(0.02, 0.10)

    def nail(self):
        """Where it hangs on the outside of the door (its flat side along the door)."""
        bpy.context.view_layer.update()
        return self.door.matrix_world @ tr((-DHX, 0, 0)) @ tr(NAIL + V3((0, 0.030, 0.0042))) @ rot(PI / 2, 4, "Z")

    def set(self, inside=False, outside=False, door=0.0, swing=(0.0, 0.0)):
        show(self.ins, inside), show(self.outs, outside), show(self.dor, inside or outside)
        self.door.rotation_euler.z = door
        self.lampe.rotation_euler = (swing[0], swing[1], 0)

    def bulb(self):
        bpy.context.view_layer.update()
        return self.lampe.matrix_world @ V3((0, 0, -1.018))


class Rip:
    """Four claws come through the boards and go along the wall. set(y0, y1): cut open from y0 to y1 (None: nothing yet); t for the splinters."""
    Z = (1.62, 1.50, 1.38, 1.26)

    def __init__(self, m):
        self.m, self.n = m, 220
        n = self.n
        self.o = [E.solid(f"hk_rip{i}", np.zeros((2 * n, 3)), [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)], m[k], None, False) for k in ("hk_raw", "hk_dusk") for i in range(4)]
        self.c = [clawmesh(f"hk_rc{i}", "hk_horn2", m) for i in range(4)]
        r = np.random.default_rng(5)
        k = 150
        self.sp = [E.solid(f"hk_spl{i}", [(-0.5, 0, 0), (0.5, 0.02, 0), (0.42, 0.10, 0.03), (-0.4, 0.07, 0.02)], [(0, 1, 2, 3)], m["hk_raw"], None, False) for i in range(k)]
        self.r = r.random((k, 8))
        self.set()

    def line(self, i, y):
        return self.Z[i] + 0.012 * np.sin(2.3 * y + 1.7 * i) + 0.005 * np.sin(11 * y + i)

    def set(self, y0=None, y1=None, t=0.0, when=None):
        """when(y) -> the second at which the claws passed y: the splinters fly from there."""
        for i, o in enumerate(self.o):
            j = i % 4
            o.hide_render = o.hide_viewport = y0 is None or y1 - y0 < 0.004
            if y0 is None:
                continue
            lag = 0.05 * (0.4, 0.0, 0.25, 0.9)[j]
            y = np.linspace(y0, max(y0 + 0.003, y1 - lag), self.n)
            w = (0.0125 if i < 4 else 0.0062) * (0.8 + 0.35 * np.sin(37 * y + 2 * j) * np.sin(13 * y + j)) * np.clip((y - y0) / 0.10, 0, 1) * np.clip((y1 - lag - y) / 0.03, 0.12, 1)
            z, x = self.line(j, y), -2.5835 if i < 4 else -2.5815
            P = np.concatenate([np.stack([np.full(self.n, WX + x), y, z - w * 0.9], 1), np.stack([np.full(self.n, WX + x), y, z + w * 1.1], 1)])
            o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
            o.data.update()
        for i, c in enumerate(self.c):                          # only the points of them are inside
            if y0 is None or when is None:
                c.matrix_world = FAR
                continue
            y = y1 - 0.05 * (0.4, 0.0, 0.25, 0.9)[i]
            R = Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0)))
            tip = V3((0, *self._tip()))
            M = rot(PI / 2 + 0.25, 4, "Z") @ rot(0.55, 4, "X")
            c.matrix_world = tr(V3((WX - 2.470, y, float(self.line(i, y)))) - (M @ tip)) @ M
        for i, o in enumerate(self.sp):
            q = self.r[i]
            if y0 is None or when is None:
                o.matrix_world = FAR
                continue
            y = y0 + (q[0] * 1.02) * 5.4
            a = t - when(y)
            if a < 0 or a > 1.6 or y > y1:
                o.matrix_world = FAR
                continue
            z0 = float(self.line(int(q[1] * 4), y))
            z = z0 + (0.9 * q[2] - 0.2) * a - 4.6 * a * a
            fl = z < 0.01
            if fl:
                z = 0.012
                a = (0.9 * q[2] - 0.2 + math.sqrt((0.9 * q[2] - 0.2) ** 2 + 18.4 * z0)) / 9.2
            L = 0.025 + 0.055 * q[3]
            o.matrix_world = tr((WX - 2.56 + (0.5 + 1.3 * q[4]) * a, y + (0.3 + 1.5 * q[5]) * a, z)) @ rot(7 * q[6] + 9 * a * (q[7] - 0.4), 4, "Z") @ rot(0 if fl else 11 * a * q[6], 4, "Y") @ Matrix.Scale(L, 4)

    def _tip(self):
        u, P, O, r = _claw()
        R = np.array(((C(CLA), -S(CLA)), (S(CLA), C(CLA))))
        return P[-1] @ R.T - CLP


def torch_(m, par=None):
    """My sister's torch: red, with a bulb that is too strong. It shines along +Z; origin where the glass is."""
    e = H.empty("hk_tor", par)
    lathe("hk_torb", [(0.0001, -0.190), (0.015, -0.190), (0.0165, -0.186), (0.0165, -0.060), (0.0185, -0.050), (0.030, -0.020), (0.032, 0.0), (0.0305, 0.004), (0.028, 0.0), (0.0001, -0.004)], m["hk_mug"], e, (0, 0, 0), 32)
    lathe("hk_torl", [(0.0001, 0.0005), (0.0275, 0.0005)], m["hk_torchl"], e, (0, 0, 0), 32, False)
    bx("hk_tors", (0, -0.018, -0.110), (0.010, 0.006, 0.026), m["hk_chrome"], e, 0.002)
    return e


# ---------------------------------------------------------------- holding it
def _pts():
    u, P, O, r = _claw()
    R = np.array(((C(CLA), -S(CLA)), (S(CLA), C(CLA))))
    Q_ = P @ R.T - CLP
    return V3((0, *Q_[-1])), V3((0, *Q_[0])), V3((0, *Q_[14]))   # point, thick end, where one holds it


def clawM(at, toward, side, by="grip"):
    """Where the claw is when its point, its thick end or its grip is at `at`, the way from the thick end to the point is `toward` and its round back looks to `side`."""
    tip, base, grip = _pts()
    z0 = (tip - base).normalized()
    b = (V3((0, 0, 0)) - (tip + base) * 0.5)
    y0 = (b - z0 * b.dot(z0)).normalized()                      # the round back
    z1 = V3(toward).normalized()
    y1 = (V3(side) - z1 * V3(side).dot(z1)).normalized()
    A_, B_ = Matrix((y0.cross(z0), y0, z0)).transposed(), Matrix((y1.cross(z1), y1, z1)).transposed()
    R = B_ @ A_.inverted()
    return tr(V3(at) - R @ dict(tip=tip, base=base, grip=grip)[by]) @ R.to_4x4()


class Streak:
    """A shooting star. set(head, tail, width) in the sky; None: gone."""

    def __init__(self, m, n=3):
        self.o = [E.solid("hk_streak", [(0, 0, 0)] * 4, [(0, 1, 2, 3)], m["hk_star"], None, False) for _ in range(n)]
        for o in self.o:
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.hide()

    def hide(self):
        for o in self.o:
            o.hide_render = o.hide_viewport = True

    def set(self, i, a, b, w, cam):
        a, b = V3(a), V3(b)
        s = (b - a).cross(V3(cam) - a).normalized() * w
        o = self.o[i]
        o.data.vertices.foreach_set("co", np.array([tuple(q) for q in (a, a + (b - a) * 0.12 + s, b, a + (b - a) * 0.12 - s)], np.float32).ravel())
        o.data.update()
        o.hide_render = o.hide_viewport = False


class Pour:
    """Coffee on its way to the ground."""

    def __init__(self, m):
        self.o = D.tube("hk_pour", [V3((0, 0, 0)), V3((0, 0, -0.33)), V3((0, 0, -0.66)), V3((0, 0, -1))], 0.0050, m["hk_coffee"], None)
        self.set()

    def set(self, a=None, b=None):
        if a is None or V3(a).z - V3(b).z < 0.01:
            self.o.matrix_world = FAR
            return
        a, b = V3(a), V3(b)
        d = b - a
        self.o.matrix_world = tr(a) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))


def crook():
    """A finger that plays a hook."""
    c, t = VI.SHAPES["point"]
    VI.SHAPES["crook"] = (((0.18, 1.25, 1.05, 0.02),) + tuple(c[1:]), t)

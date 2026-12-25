"""Set and figures of Nightmare Minutes EP45: a colonial street in the highlands of Guatemala at night, a church that is being whitewashed, a fork, a grandmother's
lane and her kitchen, and the two Cadejos: dogs with goat hooves, each of them painted over. The street runs along +Y (I come from the church at -Y), the lane
stands at x = GX, the kitchen at x = KX. No real place, church or person is copied."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import barbe as A
import birch as BI
import breizh as BZ
import car as K
import detail as D
import eier as X
import eire as E
import hag as H
import ruban as RU
import umi as U
import village as V
import wolf as WF
from qilou import Fire

S, C, PI = math.sin, math.cos, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
bx, lathe, fam, show, FAR = A.bx, A.lathe, A.fam, A.show, RU.FAR
GX, KX = 100.0, 200.0                                           # grandma's lane, grandma's kitchen
FY, WX = 12.0, 2.6                                              # where the street splits; half its width
DL, DR = Vector((-0.5, 0.8660254, 0)), Vector((0.5, 0.8660254, 0))
PROW = Vector((0.0, 12.5, 0))
BUCKET = Vector((1.15, -9.6, 0.0))
GD = 7.0                                                        # the wall her door is in
STOVE, PLATE, PLATE2 = Vector((0.0, 1.15, 0.80)), Vector((0.80, 0.36, 0.012)), Vector((-0.98, 0.30, 0.012))


# ---------------------------------------------------------------- the dogs
class Dog(WF.Wolf):
    """under: his own coat, over: what is on it. pose(..., wash 0..1, glow, eye): the rain takes it off, from the back down, in streaks."""
    CB = np.array(((0, 1.0, 0), (-1.0, 0, 0), (0, 0, 1.0)))

    def __init__(self, sc, m, name, under, over, seed=4, fur=46000, hair=0.46):
        super().__init__(sc, fur=fur, seed=seed, coat=((0.66,) * 3, (0.88,) * 3, (1.08,) * 3), hair=hair)
        n0 = len(WF._body()[0])
        F = (len(self.rest) - n0) // 5
        r = self.rest
        for L, s in WF.SIDE.items():                            # no paws: the leg runs down into a hoof
            f0 = WF.T[L + "3"][0] - 0.004
            q = (r[:, 2] < 0.10) & (np.abs(r[:, 0] - f0) < 0.11) & (np.abs(r[:, 1] - s) < 0.075)
            k = np.interp(r[q, 2], (0.03, 0.10), (0.62, 1.0))
            r[q, 0], r[q, 1], r[q, 2] = f0 + (r[q, 0] - f0) * k, s + (r[q, 1] - s) * k, np.maximum(r[q, 2], 0.040)
        root = (r[n0:n0 + F] + r[n0 + F:n0 + 2 * F]) / 2
        for a in (0, 2):                                        # finer hairs: this is a short coat seen from near by
            c = (r[n0 + a * F:n0 + (a + 1) * F] + r[n0 + (a + 1) * F:n0 + (a + 2) * F]) / 2
            for b_ in (a, a + 1):
                r[n0 + b_ * F:n0 + (b_ + 1) * F] = c + (r[n0 + b_ * F:n0 + (b_ + 1) * F] - c) * 0.62
        P = np.concatenate([r[:n0]] + [root] * 5)
        nz = np.array([noise.noise((p[0] * 17, p[1] * 17 + 40, p[2] * 2.2)) + 0.5 * noise.noise((p[0] * 41, p[1] * 41, p[2] * 5 + 9)) for p in P])
        thr = 0.86 * (1 - np.clip(P[:, 2] / 1.05, 0, 1)) + 0.10 + 0.26 * nz
        me = self.me
        me.name = name + "_fur"
        me.attributes.new("thr", "FLOAT", "POINT").data.foreach_set("value", thr.astype(np.float32))
        mt = me.materials[0]
        nt, b = mt.node_tree, mt.node_tree.nodes["Principled BSDF"]
        ln, N = nt.links.new, (lambda q: nt.nodes.new("ShaderNode" + q))
        vc = b.inputs["Base Color"].links[0].from_socket
        at, val, a1, mr, mx, mu = N("Attribute"), N("Value"), N("Math"), N("MapRange"), N("MixRGB"), N("MixRGB")
        at.attribute_name, a1.operation, mu.blend_type = "thr", "SUBTRACT", "MULTIPLY"
        mu.inputs["Fac"].default_value = 1.0
        ln(val.outputs[0], a1.inputs[0]), ln(at.outputs["Fac"], a1.inputs[1]), ln(a1.outputs[0], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.05, 0.07
        mx.inputs["Color1"].default_value, mx.inputs["Color2"].default_value = (*over, 1), (*under, 1)
        ln(mr.outputs["Result"], mx.inputs["Fac"]), ln(mx.outputs[0], mu.inputs["Color1"]), ln(vc, mu.inputs["Color2"]), ln(mu.outputs[0], b.inputs["Base Color"])
        self.val, self.fur = val, b
        self.ob.name, self.root.name = name + "_furo", name
        horn = m["horn"]
        self.hoof = {}
        for L in WF.SIDE:
            e = H.empty(name + "_hoof", self.root)
            g = H.empty(name + "_hoofg", e, (WF.T[L + "3"][1], -(WF.T[L + "3"][0] - 0.004), 0.0))
            hoof(g, horn, name)
            self.hoof[L] = e
        self.obs = [o for o in fam(self.root) if o.type != "EMPTY"]
        self.eye_c = self.eye_b.inputs["Emission Color"]
        self.hide()

    def hide(self):
        self.root.matrix_world = FAR
        self.root.scale = (1, 1, 1)
        show(self.obs, False)

    def pose(self, x, y, heading, wash=0.0, wet=0.0, eye=None, **kw):
        show(self.obs, True)
        super().pose(x, y, heading, **kw)
        self.val.outputs[0].default_value = float(-0.4 + 1.7 * wash)
        self.fur.inputs["Roughness"].default_value = 0.68 - 0.30 * wet
        if eye is not None:
            self.eye_c.default_value = (*eye, 1)
        for L, e in self.hoof.items():
            M = self.M[L + "3"]
            Q = np.eye(4)
            Q[:3, :3], Q[:3, 3] = self.CB @ M[:3, :3] @ self.CB.T, self.CB @ M[:3, 3]
            e.matrix_local = Matrix(Q.tolist())


def hoof(par, m, name, k=1.0):
    """Two toes and two small claws behind, the toes towards -Y; 7 cm high."""
    for s in (-1, 1):
        rows = []
        for z, hw, hl, cy, cx in ((0.0, 0.0205, 0.044, -0.020, 0.0225), (0.004, 0.0215, 0.045, -0.020, 0.0225), (0.022, 0.0200, 0.036, -0.012, 0.0210), (0.040, 0.0180, 0.028, -0.004, 0.0180), (0.056, 0.0155, 0.022, 0.002, 0.0140), (0.068, 0.0110, 0.016, 0.004, 0.0100)):
            q = []
            for i in range(26):
                a = 2 * PI * i / 26
                x, y = abs(C(a)) ** 0.75 * (1 if C(a) > 0 else -1) * hw, S(a) * hl
                if y < 0:                                       # pointed in front, and the points lean together
                    x = x * (1 - 0.40 * (y / hl) ** 2) - s * 0.0045 * (y / hl) ** 2
                q.append((k * (s * cx + x), k * (cy + y), k * z))
            rows.append(q)
        D.loft(name + "_toe", rows, m, par)
        D.tube(name + "_claw", [Vector((k * s * 0.012, k * 0.022, k * 0.078)), Vector((k * s * 0.015, k * 0.034, k * 0.066)), Vector((k * s * 0.015, k * 0.037, k * 0.054))], 0.0058 * k, m, par)


# ---------------------------------------------------------------- materials
def stones(name, a, b, joint, sc=7.6):
    """Round river stones; returns (material, the principled node): its roughness is how dry the street is."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.6, 0.5
    tc, vo, vc, rp, no, mx, bp, mp, r2 = N("TexCoord"), N("TexVoronoi"), N("TexVoronoi"), N("ValToRGB"), N("TexNoise"), N("MixRGB"), N("Bump"), N("Mapping"), N("ValToRGB")
    mp.inputs["Scale"].default_value = (1.0, 0.82, 1.0)
    ln(tc.outputs["Object"], mp.inputs["Vector"]), ln(mp.outputs[0], vo.inputs["Vector"]), ln(mp.outputs[0], vc.inputs["Vector"]), ln(tc.outputs["Object"], no.inputs["Vector"])
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = vc.inputs["Scale"].default_value = sc
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.03, 0.11, (0, 0, 0, 1), (1, 1, 1, 1)
    ln(vo.outputs["Distance"], rp.inputs[0])
    sp, m2 = N("SeparateColor"), N("MixRGB")
    ln(vc.outputs["Color"], sp.inputs[0]), ln(sp.outputs[0], m2.inputs["Fac"])
    m2.inputs["Color1"].default_value, m2.inputs["Color2"].default_value = (*a, 1), (*b, 1)
    ln(rp.outputs[0], mx.inputs["Fac"]), ln(m2.outputs[0], mx.inputs["Color2"])
    mx.inputs["Color1"].default_value = (*joint, 1)
    ln(mx.outputs[0], p.inputs["Base Color"])
    e = r2.color_ramp.elements                                  # each stone is a dome, not a pyramid
    e[0].position, e[1].position, e[0].color, e[1].color = 0.0, 0.85, (1, 1, 1, 1), (0, 0, 0, 1)
    r2.color_ramp.interpolation = "EASE"
    ln(vc.outputs["Distance"], r2.inputs[0])
    ju = N("MixRGB")
    ju.blend_type, ju.inputs["Fac"].default_value = "MULTIPLY", 1.0
    ln(r2.outputs[0], ju.inputs["Color1"]), ln(rp.outputs[0], ju.inputs["Color2"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 40, 5
    ad = N("MixRGB")
    ad.inputs["Fac"].default_value = 0.12
    ln(ju.outputs[0], ad.inputs["Color1"]), ln(no.outputs["Fac"], ad.inputs["Color2"]), ln(ad.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.85, 0.045
    ln(bp.outputs[0], p.inputs["Normal"])
    return m, p


def stainmat(name, col, rough=0.3):
    """Something spilt: thick in the middle, broken up at the edge. The attribute "thin" (0..1) says how much; value node: how far it has spread."""
    m = D.mat(name, col, rough, tuple(q * 0.86 for q in col), 30, 0.1)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    at, no, val, ad, su, mr, tc = N("Attribute"), N("TexNoise"), N("Value"), N("Math"), N("Math"), N("MapRange"), N("TexCoord")
    at.attribute_name, no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = "thin", 9.0, 7
    su.operation = "SUBTRACT"
    ln(at.outputs["Fac"], ad.inputs[0]), ln(val.outputs[0], ad.inputs[1]), ln(ad.outputs[0], su.inputs[0]), ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], su.inputs[1])
    ln(su.outputs[0], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.10
    ln(mr.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    return m, val


def stain(name, m, par, z, rx, ry, n=60):
    o = V.grid(name, n, n, lambda u, v: ((2 * u - 1) * rx, (2 * v - 1) * ry, 0 * u + z), m)
    P = np.array([tuple(q.co)[:2] for q in o.data.vertices])
    o.data.attributes.new("thin", "FLOAT", "POINT").data.foreach_set("value", (1 - np.sqrt((P[:, 0] / rx) ** 2 + (P[:, 1] / ry) ** 2)).astype(np.float32))
    o.parent = par
    return o


def mats():
    m = X.mats()
    n, w = D.mat, U._wood
    old = RU.skin("q_skin", (0.480, 0.290, 0.190), (0.410, 0.240, 0.155), (0.400, 0.120, 0.095), (0.130, 0.050, 0.036), 0.16)
    dado = lambda name, c, d: n(name, c, 0.95, tuple(0.84 * q for q in c), 3.0, 0.12, zfade=(0.90, 0.915, d))    # noqa: E731
    m.update(horn=n("q_horn", (0.040, 0.032, 0.028), 0.30, (0.090, 0.070, 0.055), 40, 0.15),
             ochre1=dado("q_ochre1", (0.520, 0.290, 0.075), (0.200, 0.052, 0.034)), terra=dado("q_terra", (0.440, 0.135, 0.060), (0.330, 0.280, 0.200)), teal=dado("q_teal", (0.080, 0.260, 0.270), (0.380, 0.330, 0.240)),
             cream=dado("q_cream", (0.500, 0.420, 0.280), (0.080, 0.150, 0.240)), rose=dado("q_rose", (0.450, 0.200, 0.160), (0.160, 0.052, 0.050)), indigo=dado("q_indigo", (0.095, 0.140, 0.290), (0.420, 0.360, 0.250)),
             limew=n("q_lime", (0.640, 0.630, 0.600), 0.9, (0.560, 0.545, 0.510), 4, 0.15), limeo=n("q_limeo", (0.360, 0.325, 0.265), 0.95, (0.250, 0.215, 0.165), 2.5, 0.25), trim=n("q_trim", (0.480, 0.265, 0.075), 0.9, (0.400, 0.215, 0.060), 5, 0.12),
             rtile=n("q_rtile", (0.300, 0.105, 0.052), 0.85, (0.150, 0.056, 0.034), 7, 0.4), walk=n("q_walk", (0.150, 0.138, 0.122), 0.7, (0.105, 0.096, 0.086), 5, 0.3), wood=w("q_wood", (0.130, 0.062, 0.030), (0.055, 0.026, 0.013), "z", 1.0, 0.5),
             woodx=w("q_woodx", (0.130, 0.062, 0.030), (0.055, 0.026, 0.013), "x", 1.0, 0.5), woody=w("q_woody", (0.130, 0.062, 0.030), (0.055, 0.026, 0.013), "y", 1.0, 0.5), green=w("q_green", (0.050, 0.120, 0.090), (0.026, 0.066, 0.050), "z", 1.0, 0.4),
             forge=n("q_forge", (0.020, 0.020, 0.022), 0.45, (0.034, 0.030, 0.028), 40, 0.2), bucket=BI._metal(n("q_zinc", (0.300, 0.310, 0.320), 0.42, (0.200, 0.205, 0.215), 14, 0.15), 0.7), limewet=n("q_limewet", (0.700, 0.700, 0.680), 0.12, (0.640, 0.640, 0.620), 8),
             leafb=n("q_leaf", (0.030, 0.070, 0.026), 0.7, (0.016, 0.040, 0.016), 9), flower=n("q_flower", (0.420, 0.020, 0.170), 0.7, (0.290, 0.012, 0.110), 30), clay=n("q_clay", (0.290, 0.110, 0.056), 0.75, (0.210, 0.076, 0.040), 9, 0.2),
             enamel=n("q_enamel", (0.660, 0.660, 0.640), 0.18, (0.600, 0.600, 0.580), 8), blue=n("q_blue", (0.020, 0.050, 0.200), 0.2), adobe=n("q_adobe", (0.330, 0.205, 0.120), 0.95, (0.230, 0.135, 0.078), 4, 0.5), beans=n("q_beans", (0.045, 0.014, 0.012), 0.3, (0.075, 0.026, 0.020), 60),
             corn=n("q_corn", (0.520, 0.390, 0.180), 0.8, (0.380, 0.260, 0.110), 18, 0.15), blouse=n("q_blouse", (0.560, 0.530, 0.470), 0.92, (0.480, 0.450, 0.395), 60, 0.3), skirt=n("q_skirt", (0.034, 0.044, 0.105), 0.95, (0.020, 0.026, 0.068), 90, 0.3),
             rebozo=X.RG.TI.plaid("q_rebozo", (0.300, 0.060, 0.075), (0.110, 0.020, 0.040), 0.028), slip=n("q_slip", (0.420, 0.075, 0.080), 0.9, (0.320, 0.052, 0.058), 60, 0.4), gold=BI._metal(n("q_gold", (0.700, 0.460, 0.130), 0.25), 0.9), furb=n("q_furb", (0.012, 0.011, 0.012), 0.8, (0.022, 0.020, 0.022), 60, 0.5),
             skold=old, floor=n("q_floor", (0.270, 0.096, 0.050), 0.55, (0.190, 0.066, 0.036), 5, 0.12), grout=n("q_grout", (0.085, 0.060, 0.045), 0.95), paperr=n("q_pr", (0.480, 0.060, 0.120), 0.9), papery=n("q_py", (0.560, 0.330, 0.040), 0.9), papert=n("q_pt", (0.030, 0.260, 0.270), 0.9), paperv=n("q_pv", (0.180, 0.060, 0.320), 0.9))
    m["white"] = n("q_silver", (0.270, 0.262, 0.255), 0.42, (0.130, 0.125, 0.122), 900)     # her hair
    m["beadb"] = n("q_beadb", (0.010, 0.009, 0.010), 0.12)
    m["beadr"], m["beadg"] = n("q_beadr", (0.330, 0.022, 0.030), 0.22), n("q_beadg", (0.560, 0.360, 0.080), 0.28)
    m["street"], m["streetb"] = stones("q_street", (0.120, 0.112, 0.106), (0.210, 0.192, 0.174), (0.030, 0.026, 0.022))
    m["glow"], m["glowh"] = V.emit("q_glow", (1.0, 0.62, 0.26), 5.0)
    m["pane"], m["paneh"] = V.emit("q_pane", (1.0, 0.60, 0.26), 1.0)
    m["milk"], m["milkv"] = stainmat("q_milk", (0.620, 0.620, 0.600), 0.25)
    m["ink"], m["inkv"] = stainmat("q_ink", (0.010, 0.009, 0.010), 0.15)
    m["spill"], m["spillv"] = stainmat("q_spill", (0.660, 0.655, 0.630), 0.2)
    m["sootp"], m["sootv"] = stainmat("q_sootp", (0.012, 0.010, 0.010), 0.95)
    m["pwhite"], m["pblack"] = n("q_pw", (0.560, 0.555, 0.530), 0.9, (0.420, 0.415, 0.395), 90), n("q_pb", (0.012, 0.010, 0.010), 0.95, (0.030, 0.024, 0.020), 90)
    return m


# ---------------------------------------------------------------- the town
def lantern(par, m, M, name="q_lan"):
    """An iron lantern on a bracket; M: a point on the wall, the wall behind it is +Y. Returns where its flame is (local to par)."""
    r = H.empty(name, par)
    r.matrix_local = M
    D.tube(name + "_arm", [Vector((0, 0.02, 0.10)), Vector((0, -0.16, 0.20)), Vector((0, -0.34, 0.21)), Vector((0, -0.42, 0.16))], 0.011, m["forge"], r)
    D.tube(name + "_scr", [Vector((0, 0.02, -0.16)), Vector((0, -0.10, -0.06)), Vector((0, -0.16, 0.06)), Vector((0, -0.12, 0.17))], 0.007, m["forge"], r)
    bx(name + "_plate", (0, 0.0, 0.0), (0.05, 0.02, 0.40), m["forge"], r, 0.004)
    c = Vector((0, -0.42, 0.0))
    for z, w in ((0.135, 0.075), (0.115, 0.155), (-0.185, 0.105)):
        bx(name + "_cap", (c.x, c.y, z), (w, w, 0.022), m["forge"], r, 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            D.tube(name + "_rib", [c + Vector((sx * 0.068, sy * 0.068, 0.11)), c + Vector((sx * 0.044, sy * 0.044, -0.18))], 0.005, m["forge"], r)
    g = lathe(name + "_glass", ((0.0, -0.10), (0.020, -0.09), (0.030, -0.03), (0.018, 0.04), (0.0, 0.075)), m["glow"], r, tuple(c), 18)
    g.visible_shadow = False
    return M @ c


def house(par, m, M, L, col, seed, door=None, wins=(), h=3.5, lit=(), steps=True, dcol="wood", hip=None):
    """One front in the plane y = 0 of M, seen from -Y, from x = 0 to L. door: its middle; wins: middles."""
    rng = random.Random(seed)
    holes = ([(door - 0.56, door + 0.56, 0.0, 2.35)] if door is not None else []) + [(q - 0.50, q + 0.50, 1.00, 2.40) for q in wins]
    r = H.empty("q_house", par)
    r.matrix_local = M
    E.wall("q_wall", 0, L, h, holes, m[col], r, 0.014, seed, 0.16, 0.24)
    if door is not None:
        for s in (-1, 1):
            c = door + s * 0.28
            bx("q_leaf", (c, 0.200, 1.175), (0.550, 0.050, 2.34), m[dcol], r, 0.006)
            for z0, z1 in ((0.16, 0.78), (0.90, 1.56), (1.68, 2.22)):
                bx("q_panel", (c, 0.168, (z0 + z1) / 2), (0.36, 0.022, z1 - z0), m[dcol], r, 0.012)
        lathe("q_knob", ((0.0, 0.0), (0.020, 0.0), (0.026, 0.02), (0.016, 0.035), (0.0, 0.04)), m["gold"], r, (0, 0, 0), 16).matrix_local = tr((door + 0.07, 0.172, 1.10)) @ rot(PI / 2, 4, "X")
        for s in (-1, 1):
            bx("q_jamb", (door + s * 0.63, -0.012, 1.20), (0.14, 0.05, 2.40), m["trim"], r, 0.01)
        bx("q_jamb", (door, -0.012, 2.46), (1.44, 0.055, 0.17), m["trim"], r, 0.01)
        if steps:
            bx("q_step", (door, -0.20, 0.10), (1.40, 0.42, 0.20), m["walk"], r, 0.02)
    for k, q in enumerate(wins):
        bx("q_shut", (q, 0.215, 1.70), (0.98, 0.03, 1.38), m["pane"] if k in lit else m[dcol], r, 0)
        bx("q_mid", (q, 0.190, 1.70), (0.05, 0.03, 1.38), m["wood"], r, 0.004)
        bx("q_sill", (q, -0.10, 0.955), (1.24, 0.30, 0.09), m["trim"], r, 0.015)
        bx("q_hat", (q, -0.10, 2.475), (1.24, 0.30, 0.09), m["trim"], r, 0.015)
        for i in range(8):                                      # the iron bars stand out from the wall
            D.tube("q_bar", [Vector((q - 0.49 + 0.14 * i, -0.19, 1.00)), Vector((q - 0.49 + 0.14 * i, -0.19, 2.43))], 0.009, m["forge"], r)
        for z in (1.32, 2.08):
            D.tube("q_bar", [Vector((q - 0.50, 0.02, z)), Vector((q - 0.50, -0.19, z)), Vector((q + 0.50, -0.19, z)), Vector((q + 0.50, 0.02, z))], 0.010, m["forge"], r)
    nx, ny = int(L / 0.185) * 8, 21

    def tiles(u, v):
        x = L * u
        row = np.floor(np.clip(v * 5, 0, 4.999))
        fr = v * 5 - row
        wob = 0.018 * np.sin(row * 7.1 + np.floor(x / 0.185) * 3.7 + seed)
        y = -0.58 + 1.75 * v + wob
        if hip is not None:                                     # two fronts meet in a point: neither roof goes past the middle
            y = np.minimum(y, np.maximum(-0.30, (np.abs(x - hip) + 0.30) * 0.52))
        return x, y, h + 0.02 + 0.42 * (y + 0.58) + 0.060 * np.abs(np.sin(PI * x / 0.185)) - 0.030 * fr + 0.016 * V.nz(x * 1.3, y * 1.3 + seed, 1.0)
    V.grid("q_roof", nx, ny, tiles, m["rtile"]).parent = r
    bx("q_sof", (L / 2, 0.24, h + 0.10), (L, 1.65, 0.03), m["woodx"], r, 0).matrix_local = tr((L / 2, 0.24, h + 0.27)) @ rot(math.atan(0.42), 4, "X")
    for i in range(int(L / 0.62)):
        o = bx("q_viga", (0, 0, 0), (0.09, 0.95, 0.10), m["woody"], r, 0.006)
        o.matrix_local = tr((0.32 + 0.62 * i, -0.16, h + 0.10)) @ rot(math.atan(0.42), 4, "X")
    bx("q_walk", (L / 2, -0.36, 0.06), (L, 0.72, 0.14), m["walk"], r, 0.02)
    return r


def blossom(par, m, at, n, r, seed, down=1.0, axis=None):
    """A bougainvillea: it hangs over the wall."""
    rng = random.Random(seed)
    leaf, fl = [], []
    cl = []
    for _ in range(max(6, n // 26)):                            # bunches at the ends of branches that hang
        x = rng.uniform(-1, 1)
        fall = rng.uniform(0, 1) ** 1.6 * (1 - 0.7 * abs(x))
        cl.append(Vector(at) + (axis or Vector((1, 0, 0))) * x * r + (axis or Vector((1, 0, 0))).cross(Vector((0, 0, 1))) * (0.10 + 0.16 * rng.random()) + Vector((0, 0, 0.10 * r * rng.random() - down * r * 0.85 * fall)))
    for k in range(n):
        p = cl[k % len(cl)] + Vector((rng.gauss(0, 0.075), rng.gauss(0, 0.06), rng.gauss(0, 0.070)))
        (fl if rng.random() < 0.68 else leaf).append((*p, rng.uniform(0.55, 1.05), rng.uniform(0, 6.3), rng.uniform(-1.4, 1.4)))
    for nm, lst, mt, w in (("q_fl", fl, m["flower"], 0.034), ("q_lf", leaf, m["leafb"], 0.045)):
        me = bpy.data.meshes.new(nm + "0")
        me.from_pydata([(0, -w, 0), (w * 0.62, 0, 0.012), (0, w, 0), (-w * 0.62, 0, 0.012)], [], [(0, 1, 2, 3)])
        me.materials.append(mt)
        o = D.merged(nm, me, lst)
        o.parent = par


class Town:
    """The street, the church behind, the fork in front."""

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("q_town")
        self.m = m
        q = random.Random(3)
        g = V.grid("q_ground", 120, 160, lambda u, v: (-14 + 28 * u, -19 + 47 * v, -0.030 + 0.020 * V.nz(u * 40, v * 60, 1.0) + 0.05 * np.minimum(1, np.abs(-14 + 28 * u) / 2.6)), m["street"])
        g.parent = r
        rows = [("ochre1", 5.6, 2.9, (1.2, 4.6), (0,)), ("indigo", 4.4, 1.2, (3.1,), ()), ("terra", 6.2, 3.2, (1.3, 5.1), ()), ("cream", 5.0, 3.7, (1.5,), (0,)), ("rose", 5.8, 1.3, (3.4, 4.9), ())]
        y = -15.0
        for k, (c, L, d, w, lit) in enumerate(rows):            # left, going up the street
            house(r, m, tr((-WX, y, 0)) @ rot(PI / 2, 4, "Z"), min(L, FY - y), c, 11 + k, d, w, 3.3 + 0.35 * (k % 2), lit, dcol="green" if k % 2 else "wood")
            y += L
        rows = [("teal", 5.4, 1.4, (3.4,), ()), ("ochre1", 6.0, 3.1, (1.2, 4.9), (1,)), ("rose", 4.6, 3.3, (1.2,), ()), ("limeo", 5.4, 1.3, (3.8,), (0,)), ("terra", 5.6, 2.9, (1.2, 4.6), ())]
        y = FY
        for k, (c, L, d, w, lit) in enumerate(rows):            # right, coming down it
            house(r, m, tr((WX, y, 0)) @ rot(-PI / 2, 4, "Z"), L, c, 31 + k, d, w, 3.6 - 0.35 * (k % 2), lit, dcol="wood" if k % 2 else "green")
            y -= L
        at = lambda p, a: tr(p) @ rot(math.radians(a), 4, "Z")  # noqa: E731
        A0, B0 = Vector((-WX, FY, 0)), Vector((WX, FY, 0))
        house(r, m, at(A0, 120), 6.4, "cream", 51, 4.4, (1.6,), 3.5, (0,)), house(r, m, at(A0 + DL * 6.4, 120), 7.0, "teal", 52, 2.0, (4.6,), 3.3)
        house(r, m, at(PROW + DL * 6.0, -60), 5.7, "terra", 53, 3.9, (1.6,), 3.7, (0,), dcol="green", hip=6.0), house(r, m, at(PROW + DL * 13.0, -60), 7.0, "ochre1", 54, 2.6, (5.2,), 3.4)
        house(r, m, at(B0 + DR * 6.4, -120), 6.4, "indigo", 55, 2.0, (4.9,), 3.5), house(r, m, at(B0 + DR * 13.4, -120), 7.0, "rose", 56, 4.6, (1.7,), 3.4)
        house(r, m, at(PROW + DR * 0.3, 60), 5.7, "terra", 57, 1.9, (4.1,), 3.7, hip=-0.3), house(r, m, at(PROW + DR * 6.0, 60), 7.0, "limeo", 58, 4.6, (1.7,), 3.4)
        end = lambda p, d, a: at(p + d * 14.6 - Vector((C(math.radians(a)), S(math.radians(a)), 0)) * 2.4, a)    # noqa: E731
        house(r, m, end(Vector((-1.3, 12.25, 0)), DL, 30), 4.8, "ochre1", 61, 1.7, (3.5,), 3.5, (0,)), house(r, m, end(Vector((1.3, 12.25, 0)), DR, -30), 4.8, "cream", 62, 3.1, (1.3,), 3.5)
        E.solid("q_prow", [(-0.36, 12.98, 0), (0.0, 12.36, 0), (0.36, 12.98, 0), (0, 13.4, 0), (-0.36, 12.98, 3.80), (0.0, 12.36, 3.80), (0.36, 12.98, 3.80), (0, 13.4, 3.80)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m["trim"], r, False)
        for z, k in ((3.86, 0.62), (3.98, 0.80), (4.10, 0.50), (4.22, 0.24)):
            lathe("q_cap", ((0.0, -0.06), (k, -0.06), (k * 1.04, 0.0), (k, 0.06), (0.0, 0.06)), m["trim"], r, (0, 12.86, z), 28, False)
        self.lan = [lantern(r, m, tr((-WX, -6.4, 2.75)) @ rot(PI / 2, 4, "Z")), lantern(r, m, tr((WX, 1.7, 2.75)) @ rot(-PI / 2, 4, "Z")), lantern(r, m, at(A0 + DL * 3.0 + Vector((0, 0, 2.75)), 120)), lantern(r, m, tr((0, 12.36, 2.75))), lantern(r, m, tr((-1.62, -14.9, 3.1)) @ rot(PI, 4, "Z"))]
        self.lamps = [BZ.lamp(f"q_l{k}", "POINT", (1.0, 0.63, 0.30), 0.0, 0.07, False) for k in range(5)]
        for o, p in zip(self.lamps, self.lan):
            o.location = p.translation if hasattr(p, "translation") else p
        blossom(r, m, (-WX + 0.42, 3.6, 3.30), 2600, 1.30, 4, 1.0, Vector((0, 1, 0))), blossom(r, m, (WX - 0.42, -3.2, 3.30), 2600, 1.2, 5, 1.0, Vector((0, -1, 0))), blossom(r, m, tuple(A0 + DL * 5.2 + Vector((0.42, 0.24, 3.4))), 2400, 1.2, 6, 1.0, DL)
        self._flags(m, r), self._church(m, r), self._paint(m, r)
        for x, y, h_, w in ((120, 300, 120, 190), (-190, 330, 95, 170), (60, -330, 135, 210)):
            rows = [[(C(2 * PI * i / 60) * (w * (1 - u) ** 1.25 + 9 * u) * (1 + 0.04 * S(5 * i + 9 * u)), S(2 * PI * i / 60) * (w * (1 - u) ** 1.25 + 9 * u), -8 + h_ * u) for i in range(60)] for u in np.linspace(0, 1, 16)]
            D.loft("q_volcano", rows, m["sil"], r).location = (x, y, 0)

    def _flags(self, m, r):
        q = random.Random(8)
        self.flags = []
        cs = ("paperr", "papery", "papert", "paperv")
        for k, y in enumerate((-7.6, -3.3, 1.0, 5.4)):
            e = H.empty("q_line", r, (0, y, 0))
            P = [Vector((-2.55 + 5.1 * i / 24, 0.25 * S(PI * i / 24), 3.62 - 0.34 * S(PI * i / 24))) for i in range(25)]
            D.tube("q_string", P, 0.0035, m["forge"], e)
            for i in range(13):
                u = (i + 0.5) / 13
                p = Vector((-2.55 + 5.1 * u, 0.25 * S(PI * u), 3.62 - 0.34 * S(PI * u)))
                w, h_ = 0.31, 0.24
                vs = [(-w / 2, 0, 0), (w / 2, 0, 0)] + [(w / 2 - w * j / 12, 0, -h_ - 0.030 * abs(S(PI * j / 4))) for j in range(13)]
                f = H.empty("q_flag", e, tuple(p))
                o = E.solid("q_paper", vs, [tuple(range(len(vs)))], m[cs[(i + k) % 4]], f, False)
                o.visible_shadow = True
                self.flags.append((f, q.uniform(0, 6), q.uniform(0.7, 1.3)))

    def _church(self, m, r):
        """A small white church front with a bell gable, half of it freshly painted; the ladder still stands there."""
        c = H.empty("q_church", r)
        c.matrix_local = tr((0, -15.2, 0)) @ rot(PI, 4, "Z")
        h = 6.2
        E.wall("q_front", -4.4, 4.4, h, [(-0.95, 0.95, 0, 3.0), (-0.45, 0.45, 4.0, 5.1)], m["limeo"], c, 0.02, 71, 0.2, 0.45)
        E.wall("q_fresh", 0.2, 4.4, 4.6, [(0.2, 0.96, 0, 3.02), (0.2, 0.46, 3.98, 4.6)], m["limew"], c, 0.02, 71, 0.2, 0.0).location = (0, -0.030, 0)
        bx("q_cdoor", (0, 0.40, 1.5), (1.90, 0.06, 3.0), m["wood"], c, 0)
        bx("q_cwin", (0, 0.40, 4.55), (0.90, 0.04, 1.1), m["pane"], c, 0)
        for x in (-3.9, -1.55, 1.55, 3.9):
            lathe("q_col", ((0.24, 0.0), (0.24, 0.35), (0.17, 0.42), (0.165, 3.0), (0.15, 5.3), (0.22, 5.42), (0.24, 5.60), (0.0, 5.60)), m["limew"] if x > 0 else m["limeo"], c, (x, -0.14, 0), 24, False)
        for z, d in ((5.72, 0.62), (5.92, 0.80), (6.10, 0.55)):
            bx("q_corn", (0, -0.05, z), (9.1, d, 0.18), m["trim"], c, 0.03)
        E.wall("q_gable", -1.9, 1.9, 2.8, [(-0.50, 0.50, 0.55, 1.90)], m["limeo"], c, 0.02, 73, 0.12, 0.4, top=lambda x: 2.8 * max(0.30, 1 - (abs(x) / 1.9) ** 2 * 0.72)).location = (0, 0, h)
        self.bell = lathe("q_bell", ((0.0, 0.0), (0.05, 0.0), (0.10, -0.04), (0.15, -0.22), (0.19, -0.42), (0.27, -0.56), (0.25, -0.57), (0.16, -0.40), (0.0, -0.10)), m["gold"], c, (0, 0.18, h + 1.62), 28, False)
        for s in (-1, 1):
            lathe("q_pin", ((0.0, 1.35), (0.05, 1.25), (0.12, 0.95), (0.20, 0.70), (0.12, 0.55), (0.24, 0.40), (0.24, 0.0), (0.0, 0.0)), m["limeo"], c, (s * 3.7, 0, h), 20, False)
        for s in (-1, 1):                                       # the ladder
            D.tube("q_lad", [Vector((2.55 + 0.21 * s, -1.15, 0.0)), Vector((2.55 + 0.19 * s, -0.10, 4.4))], 0.026, m["woodx"], c)
        for k in range(14):
            u = (k + 0.6) / 14.4
            D.tube("q_rung", [Vector((2.34, -1.15 + 1.05 * u, 4.4 * u)), Vector((2.76, -1.15 + 1.05 * u, 4.4 * u))], 0.014, m["woodx"], c)

    def _paint(self, m, r):
        """The bucket he tipped over, and where he went from there."""
        e = H.empty("q_bucket", r)
        e.matrix_local = tr(BUCKET + Vector((0.04, 0.0, 0.150))) @ rot(0.6, 4, "Z") @ rot(math.radians(97), 4, "Y")
        lathe("q_pail", ((0.0, -0.13), (0.105, -0.13), (0.108, -0.125), (0.148, 0.150), (0.153, 0.156), (0.146, 0.156), (0.103, -0.115), (0.0, -0.115)), m["bucket"], e, (0, 0, 0), 40, False)
        lathe("q_pailw", ((0.106, -0.112), (0.128, 0.04), (0.144, 0.152), (0.1435, 0.152), (0.126, 0.04), (0.0, -0.112)), m["limewet"], e, (0, 0, 0), 40, False)
        D.tube("q_bail", [Vector((0.152 * C(PI * k / 16), 0.152 * S(PI * k / 16) * 0.95, 0.145 + 0.02 * S(PI * k / 16))) for k in range(17)], 0.0045, m["forge"], e)
        br = H.empty("q_brush", r)
        br.matrix_local = tr(BUCKET + Vector((-0.42, 0.50, 0.035))) @ rot(1.1, 4, "Z")
        bx("q_brh", (0, 0.13, 0.012), (0.034, 0.22, 0.022), m["woody"], br, 0.008), bx("q_brf", (0, 0.0, 0.010), (0.13, 0.05, 0.034), m["forge"], br, 0.004), bx("q_brb", (0, -0.065, 0.004), (0.125, 0.09, 0.028), m["limewet"], br, 0.010)
        self.pool = stain("q_pool", m["spill"], r, 0.028, 1.0, 0.85, 90)
        self.pool.location = BUCKET + Vector((-0.50, 0.28, 0.0))
        self.wp = []
        p, k = BUCKET + Vector((-0.55, 0.45, 0)), 0
        d = Vector((-0.10, 1.0, 0)).normalized()
        for k in range(46):                                     # white prints, up the middle of the street
            s = 1 if k % 2 else -1
            q = p + d * (0.34 * k) + Vector((s * 0.085 + 0.12 * S(k * 0.3), 0, 0.034))
            o = printm(m["pwhite"], r)
            o.matrix_local = tr(q) @ rot(math.atan2(d.y, d.x) + PI / 2 + PI + 0.1 * s, 4, "Z")
            o.scale = (1, 1, 1)
            self.wp.append(o)

    def set(self, t, light, wet, on=True):
        """light: what the four lanterns give (street, street, left lane, the corner), wet 0..1."""
        self.m["streetb"].inputs["Roughness"].default_value = 0.62 - 0.46 * wet
        for o, e in zip(self.lamps, light):
            o.data.energy = e
        for f, a, k in self.flags:
            f.rotation_euler = (0.22 * S(1.7 * k * t + a) + 0.10 * S(3.9 * t + 2 * a), 0, 0.05 * S(1.1 * t + a))


def printm(m, par):
    """The print of one cloven hoof, toes towards -Y."""
    vs, fs = [], []
    for s in (-1, 1):
        b = len(vs)
        for i in range(22):
            a = 2 * PI * i / 22
            x, y = C(a) * 0.0165, S(a) * 0.041
            x = x * (1 - 0.45 * (y / 0.041) ** 2) - s * 0.004 * (y / 0.041) ** 2 if y < 0 else x
            vs.append((s * 0.0205 + x, y - 0.012, 0.0))
        fs.append(tuple(range(b, b + 22)))
    me = bpy.data.meshes.new("q_print")
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    o = bpy.data.objects.new("q_print", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = par
    return o


class Lane:
    """Grandma's lane: her door is in the wall at the end. door: hinge (+100 degrees = open inwards)."""

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("q_lane", None, (GX, 0, 0))
        V.grid("q_lground", 70, 130, lambda u, v: (-4 + 8 * u, -12 + 19.5 * v, -0.030 + 0.020 * V.nz(u * 14, v * 40, 3.0) + 0.05 * np.minimum(1, np.abs(-4 + 8 * u) / 1.7)), m["street"]).parent = r
        w = 1.75
        house(r, m, tr((-w, 1.4, 0)) @ rot(PI / 2, 4, "Z"), 5.7, "terra", 81, 1.5, (3.9,), 3.5), house(r, m, tr((-w, -5.0, 0)) @ rot(PI / 2, 4, "Z"), 6.4, "indigo", 82, 4.4, (1.7,), 3.3), house(r, m, tr((-w, -12.0, 0)) @ rot(PI / 2, 4, "Z"), 7.0, "ochre1", 83, 2.4, (5.0,), 3.6)
        house(r, m, tr((w, 7.1, 0)) @ rot(-PI / 2, 4, "Z"), 6.0, "ochre1", 84, 4.2, (1.8,), 3.4), house(r, m, tr((w, 1.1, 0)) @ rot(-PI / 2, 4, "Z"), 6.0, "rose", 85, 1.6, (4.3,), 3.6), house(r, m, tr((w, -4.9, 0)) @ rot(-PI / 2, 4, "Z"), 7.0, "cream", 86, 4.8, (1.9,), 3.3)
        house(r, m, tr((2.4, -12.2, 0)) @ rot(PI, 4, "Z"), 4.8, "teal", 88, 1.7, (3.5,), 3.5, (0,))
        e = H.empty("q_her", r)
        e.matrix_local = tr((-1.9, GD, 0))
        E.wall("q_herw", 0, 3.8, 3.3, [(1.32, 2.36, 0, 2.30)], m["teal"], e, 0.014, 87, 0.12, 0.30)
        for s in (0, 1):
            bx("q_jamb", (1.25 if s == 0 else 2.43, -0.012, 1.18), (0.14, 0.05, 2.36), m["trim"], e, 0.01)
        bx("q_jamb", (1.84, -0.012, 2.40), (1.34, 0.055, 0.17), m["trim"], e, 0.01)
        bx("q_step", (1.84, -0.24, 0.09), (1.36, 0.56, 0.18), m["walk"], e, 0.02)
        V.grid("q_roof", 160, 21, lambda u, v: (3.8 * u, -0.5 + 1.6 * v, 3.32 + 0.40 * (1.6 * v) + 0.060 * np.abs(np.sin(PI * 3.8 * u / 0.185)) - 0.030 * (v * 5 % 1.0)), m["rtile"]).parent = e
        self.hinge = H.empty("q_hinge", e, (1.32, 0.26, 0))
        for k in range(5):
            bx("q_plank", (0.104 + 0.208 * k, 0, 1.24), (0.202, 0.045, 2.12), m["green"], self.hinge, 0.006)
        for z in (0.55, 1.90):
            bx("q_strap", (0.52, -0.030, z), (0.98, 0.012, 0.055), m["forge"], self.hinge, 0.004)
        # the hall behind it
        for c, s in (((1.84, 2.2, 1.5), (3.0, 0.05, 3.0)), ((0.55, 1.2, 1.5), (0.05, 2.0, 3.0)), ((3.1, 1.2, 1.5), (0.05, 2.0, 3.0)), ((1.84, 1.2, 2.75), (3.0, 2.2, 0.05))):
            bx("q_hall", c, s, m["cream"], e, 0)
        bx("q_hallf", (1.84, 1.2, 0.155), (3.0, 2.2, 0.05), m["floor"], e, 0)
        lantern(r, m, tr((-1.18, GD, 2.35)), "q_herl")
        self.lamp = BZ.lamp("q_lamp5", "POINT", (1.0, 0.63, 0.30), 0.0, 0.07, False)
        self.lamp.location = (GX - 1.18, GD - 0.42, 2.35)
        self.far = BZ.lamp("q_lamp6", "POINT", (1.0, 0.63, 0.30), 0.0, 0.07, False)
        self.far.location = (GX + 1.33, -3.2, 2.75)
        lantern(r, m, tr((w, -3.2, 2.75)) @ rot(-PI / 2, 4, "Z"), "q_farl")
        pot = lathe("q_pot", ((0.0, 0.0), (0.12, 0.0), (0.19, 0.20), (0.17, 0.33), (0.20, 0.36), (0.16, 0.36), (0.0, 0.30)), m["clay"], r, (1.10, GD - 0.32, 0.0), 30, False)
        blossom(r, m, (1.10, GD - 0.32, 0.62), 420, 0.34, 9, 0.0), blossom(r, m, (0.9, GD + 0.05, 3.35), 1100, 0.95, 10)
        del pot


class Kitchen:
    """Her kitchen: an adobe stove with coals in its mouth, one plate beside it. And one more."""

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("q_kit", None, (KX, 0, 0))
        self.m = m
        q = random.Random(6)
        E.wall("q_kback", -2.0, 2.0, 2.7, [], m["cream"], r, 0.014, 91, 0.12).location = (0, 1.62, 0)
        E.wall("q_kleft", -2.2, 1.7, 2.7, [], m["cream"], r, 0.014, 92, 0.14).matrix_local = tr((-1.95, 0, 0)) @ rot(PI / 2, 4, "Z")
        E.wall("q_kright", -1.7, 2.2, 2.7, [(-0.62, 0.28, 0, 2.02)], m["cream"], r, 0.014, 93, 0.10, 0.16).matrix_local = tr((1.95, 0, 0)) @ rot(-PI / 2, 4, "Z")
        E.wall("q_kfront", -2.0, 2.0, 2.7, [], m["cream"], r, 0.014, 94, 0.16).matrix_local = tr((0, -2.1, 0)) @ rot(PI, 4, "Z")
        BI.slabs("q_kceil", [(tr((-2.0 + 0.2 * k, -0.2, 2.73)), (0.195, 4.0, 0.03)) for k in range(21)], m["woody"], r, 0.002, 4)
        bx("q_kroof", (0, -0.2, 2.80), (4.6, 4.6, 0.04), m["cut"], r, 0)
        for yy in (-1.3, -0.2, 0.9):
            bx("q_kbeam", (0, yy, 2.62), (4.0, 0.13, 0.15), m["woodx"], r, 0.012)
        BI.slabs("q_tiles", [(tr((-1.95 + 0.30 * (i + 0.5), -2.1 + 0.30 * (j + 0.5), -0.012 + 0.002 * q.random())) @ rot(0.006 * q.uniform(-1, 1), 4, "Z"), (0.288, 0.288, 0.024)) for i in range(13) for j in range(13)], m["floor"], r, 0.004, 5)
        bx("q_grout", (0, 0, -0.030), (4.0, 4.4, 0.05), m["grout"], r, 0)
        # the stove
        top, d0, d1 = STOVE.z, 0.72, 1.60
        E.wall("q_poyo", -1.30, 1.10, top - 0.06, [(-0.44, 0.24, 0.10, 0.52)], m["adobe"], r, 0.022, 95, 0.05, 0.62).location = (0, d0, 0)
        for x, a in ((-1.30, PI / 2), (1.10, -PI / 2)):
            E.wall("q_poyo", -0.9, 0.9, top - 0.06, [], m["adobe"], r, 0.02, 96, 0.08).matrix_local = tr((x, d0 + 0.9 * 1, 0)) @ rot(-a, 4, "Z")
        bx("q_ptop", (-0.10, (d0 + d1) / 2 - 0.02, top - 0.035), (2.46, d1 - d0 + 0.08, 0.075), m["adobe"], r, 0.03)
        bx("q_mouth", (-0.10, d0 + 0.64, 0.31), (0.80, 0.03, 0.55), m["soot"], r, 0), V.grid("q_mfloor", 16, 16, lambda u, v: (-0.46 + 0.72 * u, d0 + 0.02 + 0.62 * v, 0.112 + 0.02 * V.nz(u * 8, v * 8, 2.0)), m["ash"])
        bpy.data.objects["q_mfloor"].parent = r
        hot, cold = [], []
        for k in range(150):
            x, y = -0.10 + q.gauss(0, 0.14), d0 + 0.26 + q.gauss(0, 0.12)
            if abs(x + 0.10) < 0.31 and d0 + 0.05 < y < d0 + 0.58:
                (hot if q.random() < 0.6 else cold).append((x, y, 0.128 + 0.05 * math.exp(-((x + 0.1) / 0.13) ** 2), q.uniform(0.010, 0.028), q.uniform(0, 6.3), q.uniform(-1, 1)))
        D.merged("q_hot", D.rock_mesh(rng, m["ember"], 0.8), hot).parent = D.merged("q_cold", D.rock_mesh(rng, m["coal"], 0.8), cold).parent = r
        for x, y, k in ((-0.62, 1.12, 1.0), (0.46, 1.18, 0.86)):
            lathe("q_olla", ((0.0, 0.0), (0.075, 0.0), (0.140, 0.07), (0.155, 0.15), (0.120, 0.235), (0.135, 0.262), (0.125, 0.262), (0.108, 0.235), (0.0, 0.10)), m["clay"], r, (x, y, top + 0.004), 40, False).scale = (k,) * 3
        lathe("q_comal", ((0.0, 0.012), (0.19, 0.022), (0.215, 0.040), (0.220, 0.034), (0.19, 0.0), (0.0, 0.0)), m["forge"], r, (-0.10, 1.10, top + 0.008), 48, False)
        for k, (x, y) in enumerate(((-0.17, 1.06), (-0.02, 1.15))):
            lathe("q_tort", ((0.0, 0.0), (0.066, 0.0), (0.070, 0.004), (0.066, 0.007), (0.0, 0.008)), m["corn"], r, (x, y, top + 0.024 + 0.006 * k), 30)
        for k in range(5):                                      # ladles on the wall
            D.tube("q_ladle", [Vector((-1.35 + 0.16 * k, 1.585, 1.72)), Vector((-1.35 + 0.16 * k, 1.575, 1.42 - 0.03 * (k % 2)))], 0.006, m["woodx"], r)
            lathe("q_lbowl", ((0.0, -0.030), (0.026, -0.022), (0.036, 0.0), (0.033, 0.0), (0.0, -0.022)), m["clay"], r, (-1.35 + 0.16 * k, 1.545, 1.40 - 0.03 * (k % 2)), 18, False)
        for k in range(9):                                      # a string of dry corn
            o = lathe("q_ear", ((0.0, 0.0), (0.018, 0.012), (0.024, 0.06), (0.018, 0.13), (0.0, 0.16)), m["corn"], r, (0, 0, 0), 12)
            o.matrix_local = tr((1.28 + 0.045 * S(9 * k), 1.55, 1.95 - 0.055 * k)) @ rot(2.6 + 0.8 * S(5 * k), 4, "Y")
        bx("q_soots", (-0.1, 1.600, 1.55), (0.1, 0.001, 0.1), m["soot"], r, 0).hide_render = True
        self.sm = stain("q_soot", m["sootp"], r, 0.0035, 0.80, 0.42, 70)
        self.sm.location = (-0.12, 0.42, 0)
        m["sootv"].outputs[0].default_value = 0.06
        self.p1, self.p2 = self._plate(m, r, PLATE, False), self._plate(m, r, PLATE2, True)
        # sooty prints from the stove to the door
        self.bp = []
        P = [Vector((-0.02, 0.60, 0)), Vector((0.30, 0.10, 0)), Vector((0.95, -0.10, 0)), Vector((1.80, 0.16, 0))]
        W = D.bez(P, 40)
        for k in range(15):
            u = (k + 0.5) / 15 * 39
            a, b = W[int(u)], W[int(u) + 1]
            d = (b - a).normalized()
            s = 1 if k % 2 else -1
            o = printm(m["pblack"], r)
            o.matrix_local = tr(a + Vector((-d.y, d.x, 0)) * 0.055 * s + Vector((0, 0, 0.0045))) @ rot(math.atan2(d.y, d.x) + PI / 2, 4, "Z")
            self.bp.append(o)
        # the back door, and what one sees under it
        self.back = H.empty("q_kdoor", r, (1.99, 0, 0))
        for k in range(4):
            bx("q_kplank", (0.02, 0.51 - 0.225 * k, 1.045), (0.04, 0.218, 1.94), m["green"], self.back, 0.006)
        for z in (0.45, 1.62):
            bx("q_kstrap", (-0.008, 0.17, z), (0.014, 0.86, 0.05), m["forge"], self.back, 0.003)
        self.under = V.emit("q_under", (0.42, 0.60, 1.0), 1.4)
        bx("q_gap", (2.20, 0.17, 0.06), (0.01, 1.3, 0.30), self.under[0], r, 0)
        self.shoe = []                                          # four hooves on the other side of the door
        for k in range(4):
            e = H.empty("q_shoe", r, (2.10, -3.0, 0.0))
            hoof(e, m["cut"], "q_shoeh", 1.15)
            D.tube("q_shoel", [Vector((0, 0.01, 0.07)), Vector((0, 0.02, 0.34))], 0.026, m["cut"], e)
            self.shoe.append(e)
        self.fire = BZ.lamp("q_kfire", "AREA", (1.0, 0.50, 0.20), 0.0, 0.4)

    def _plate(self, m, par, at, full):
        e = H.empty("q_plate", par, tuple(at))
        lathe("q_dish", ((0.0, 0.004), (0.080, 0.004), (0.096, 0.012), (0.122, 0.026), (0.125, 0.030), (0.121, 0.031), (0.094, 0.018), (0.080, 0.010), (0.0, 0.010)), m["enamel"], e, (0, 0, 0), 60, False)
        lathe("q_rim", ((0.1235, 0.0275), (0.1262, 0.0300), (0.1235, 0.0325), (0.1205, 0.0318)), m["blue"], e, (0, 0, 0), 60, False)
        if full:
            D.loft("q_bean", [[(-0.030 + (0.052 + 0.006 * S(5 * a)) * k * C(a), 0.012 + (0.040 + 0.005 * S(4 * a + 1)) * k * S(a), z) for a in [2 * PI * i / 40 for i in range(40)]] for k, z in ((1.0, 0.010), (0.92, 0.020), (0.6, 0.026), (0.02, 0.027))], m["beans"], e)
            for k in range(3):
                lathe("q_tort", ((0.0, 0.0), (0.050, 0.0), (0.053, 0.003), (0.050, 0.006), (0.0, 0.006)), m["corn"], e, (0, 0, 0), 30).matrix_local = tr((0.045 - 0.008 * k, -0.018 + 0.010 * k, 0.014 + 0.008 * k)) @ rot(0.16, 4, "Y")
        else:
            for k in range(7):
                o = lathe("q_crumb", ((0.0, 0.0), (0.004, 0.001), (0.003, 0.004), (0.0, 0.005)), m["corn"], e, (0.055 * S(3 * k), 0.05 * C(5 * k), 0.010), 8)
                del o
        return e

    def set(self, t, burn=1.0):
        k = burn * (0.92 + 0.06 * S(6.3 * t) * S(4.1 * t + 1) + 0.03 * S(11 * t))
        self.fire.data.energy = 10 * k
        self.fire.matrix_world = tr((KX - 0.10, 0.70, 0.34)) @ Vector((0.1, -1.0, 0.10)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


# ---------------------------------------------------------------- the grandmother, twice
class Abuela(RU.Lady):
    """A white blouse, a dark skirt with bright bands, a red shawl. hoof=True: look at her feet."""

    def __init__(self, m, name, hoofs):
        super().__init__(name, m, True, "skirt")
        self.rib.none()
        for o in self.g.long + self.g.short:
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m["blouse"]
        band = [X.around(name + "_band", self, m[c], [(z - w, 0.0045, 0.0), (z - w, 0.0060, 0.0), (z + w, 0.0060, 0.0), (z + w, 0.0045, 0.0)], 150, thick=0.001) for z, w, c in ((0.085, 0.020, "paperr"), (0.150, 0.012, "papery"), (0.200, 0.016, "papert"), (0.262, 0.010, "papery"), (0.310, 0.018, "paperr"))]
        ap = X.around(name + "_apron", self, m["apron"], [(z, 0.013, 0.0) for z in np.linspace(0.36, 1.105, 36)], 90, -PI / 2 - 0.92, -PI / 2 + 0.92, False, 0.002)
        X.around(name + "_waist", self, m["apron"], [(1.096, 0.0070, 0.0), (1.099, 0.0090, 0.0), (1.130, 0.0090, 0.0), (1.133, 0.0070, 0.0)], 100, thick=0.001)
        X.around(name + "_blouse", self, m["blouse"], [(z, 0.0040, 0.0) for z in np.linspace(1.128, 1.318, 26)], 150, thick=0.001)
        for o in [self.skirt, ap, *band] + [q for q in self.cloth if q.name.startswith(name + "_hem")]:
            for v in o.data.vertices:                           # the skirt ends above the ankles
                if v.co.z < 1.0:
                    v.co.z = 0.245 + 0.755 * v.co.z
        rs = []
        for j in range(44):
            u = j / 43
            row = []
            for i in range(161):
                q = -1 + 2 * i / 160
                a_ = PI / 2 + q * (PI * 0.93)
                fr = 0.5 + 0.5 * C(a_ + PI / 2)
                z = 1.372 - 0.030 * fr - (0.320 + 0.16 * (1 - fr) - 0.05 * fr) * u
                w, d, yc, _ = D.interp(RU.Lady.TAB, z)
                sd = abs(C(a_)) ** 2
                k = 0.013 + 0.020 * u + 0.009 * S(8 * q * PI + 1.6 * S(5 * u)) * u
                row.append((C(a_) * (w + k + 0.058 * sd * min(1, u * 3.0)), yc + S(a_) * (d + k + 0.005), z))
            rs.append(row)
        self.shawl = D.loft(name + "_shawl", rs, m["rebozo"], self.g.root, cap=False, closed=False)
        self.shawl.modifiers.new("t", "SOLIDIFY").thickness = 0.005
        self.h.root.location.z -= 0.030                         # an old woman carries her head low
        X.collar(self, m["blouse"], name, -0.196, True)
        bd = {"beadr": [], "beadg": []}
        for j, z in enumerate((-0.136, -0.148, -0.160, -0.173, -0.187)):    # strings of beads
            for i in range(54):
                a = 2 * PI * (i + 0.5 * (j % 2)) / 54
                zz = z - 0.010 * max(0, -S(a)) * (1 + 0.35 * j)
                o_, d_ = Vector((0, 0.030, zz)), Vector((C(a), S(a), 0))
                q, _, _, _ = self.h.tree.ray_cast(o_ + d_ * 0.35, -d_)
                r_ = min((q - o_).length if q is not None else 0.06, 0.094) + 0.0062 + 0.0008 * j
                bd["beadg" if (i + j) % 5 == 0 else "beadr"].append((d_.x * r_, 0.030 + d_.y * r_, zz, 0.0041 if (i + j) % 5 else 0.0052, 0, 0))
        for k_, L in bd.items():
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
            me = bpy.data.meshes.new(name + "_bead0")
            bm.to_mesh(me), bm.free(), me.materials.append(m[k_])
            for q in me.polygons:
                q.use_smooth = True
            D.merged(name + "_bead", me, L).parent = self.body
        P = []                                                  # the bright cord braided round her head
        for i in range(120):
            a = 2 * PI * i / 120
            be = math.radians(78 + 24 * (0.5 - 0.5 * C(a)))      # from the top of the brow down to behind the ears
            d_ = Vector((S(a) * S(be) * 0.98, -C(a) * S(be), 0.50 + 0.10 * C(a))).normalized()
            P.append((Vector(self.h.on(d_, 0.017)), d_))
        for k_, c in enumerate(("paperr", "papert", "papery")):
            L = []
            for i in range(481):
                f = (i / 4) % 120
                (p0, d0), (p1, d1) = P[int(f)], P[(int(f) + 1) % 120]
                p, d_ = p0.lerp(p1, f % 1), d0.lerp(d1, f % 1).normalized()
                up = (Vector((0, 0, 1)) - d_ * d_.z).normalized()
                w_ = 2 * PI * (13 * i / 480) + 2 * PI * k_ / 3
                L.append(tuple(p + up * 0.0085 * S(w_) + d_ * 0.0052 * S(2 * w_ + 0.4)))
            E.tubes(name + "_cord", [L], 0.0062, m[c], self.h.head, 10)
        for s in (-1, 1):                                       # little gold rings in her ears
            p = Vector(self.h.on(Vector((s, 0.18, -0.16)).normalized(), 0.0))
            o = B_ring(name + "_ear", 0.0085, 0.0014, m["gold"], self.h.head)
            o.matrix_local = tr(p + Vector((s * 0.004, -0.004, -0.020))) @ rot(PI / 2, 4, "Y")
        self.legs = []
        for s in (-1, 1):
            e = H.empty(name + "_leg", self.g.root, (s * 0.088, -0.115, 0.0))
            if hoofs:
                hoof(e, m["horn"], name + "_h", 1.55)
                D.tube(name + "_shin", [Vector((0, 0.012, 0.10)), Vector((0, 0.034, 0.20)), Vector((0, 0.050, 0.34)), Vector((0, 0.080, 0.52))], 0.030, m["furb"], e)
                r = np.random.default_rng(4 + s)
                L = []
                for _ in range(700):
                    a, z = r.uniform(0, 2 * PI), r.uniform(0.09, 0.40)
                    p = Vector((C(a) * 0.030, 0.012 + 0.018 * min(1, (z - 0.09) * 9) + S(a) * 0.030, z))
                    d_ = Vector((C(a), S(a), -1.6)).normalized()
                    ln = r.uniform(0.02, 0.045)
                    L.append([tuple(p + d_ * ln * u + Vector((0, 0, -0.012 * u * u))) for u in (0, 0.35, 0.7, 1.0)])
                RU.strands(name + "_hairs", L, [0.0011] * len(L), m["furb"], e)
            else:
                D.tube(name + "_shin", [Vector((0, 0.030, 0.075)), Vector((0, 0.034, 0.20)), Vector((0, 0.050, 0.34)), Vector((0, 0.080, 0.52))], 0.029, m["skold"], e)
                rows = []
                for u in np.linspace(0, 1, 22):                 # a felt slipper, its toe towards -Y
                    y = 0.072 - 0.215 * u
                    w = 0.043 * (S(PI * min(1, 0.10 + 0.95 * u) ** 0.8) ** 0.45) + 0.004
                    h_ = 0.080 * (1 - 0.42 * max(0, (u - 0.45) / 0.55) ** 1.4) * (0.55 + 0.45 * S(PI * min(1, 0.12 + 0.9 * u)) ** 0.5)
                    rows.append([(C(a) * w, y, max(0.004, h_ / 2 + S(a) * h_ / 2)) for a in [2 * PI * i / 28 for i in range(28)]])
                D.loft(name + "_slip", rows, m["slip"], e)
                for k in range(9):
                    lathe(name + "_pom", ((0.0, -0.010), (0.009, -0.005), (0.011, 0.0), (0.009, 0.005), (0.0, 0.010)), m["papery"], e, (0.012 * S(2.3 * k) * (k > 0), -0.088 + 0.012 * C(2.3 * k) * (k > 0), 0.072 + 0.004 * (k % 3)), 10)
            self.legs.append(e)

    def step(self, a=0.0, b=0.0):
        """How far each foot is lifted and set forward, metres."""
        for e, s, q in zip(self.legs, (-1, 1), (a, b)):
            e.location = (s * 0.088, -0.115 - 0.9 * q, max(0.0, q) * 0.45)


def B_ring(name, r, t, m, par):
    import bengal as B
    return B.torus(name, r, t, 0, m, par, 1.0)


class Runoff:
    """What the rain takes off a dog: drops from his belly and legs, and a pool that grows on the stones."""

    def __init__(self, m, name, drop, pool, val, seed=3):
        self.sp = E.Specks(name + "_drop", 260, m[drop], 0.0075, seed, 0.35)
        self.root = H.empty(name + "_poolr")
        self.o = stain(name + "_pool", m[pool], self.root, 0.0, 0.95, 0.80, 110)
        self.val = m[val].outputs[0]
        r = np.random.default_rng(seed)
        self.p, self.f = np.stack([r.uniform(-0.17, 0.17, 260), r.uniform(-0.40, 0.46, 260), r.uniform(0.10, 0.58, 260)], 1), r.uniform(0, 1, (260, 2))
        self.set()

    def set(self, at=None, heading=0.0, t=0.0, k=0.0, spread=0.0, z=0.030):
        """at: his feet; k 0..1 how hard it drips; spread 0..1 how big the pool is."""
        self.o.hide_render = self.o.hide_viewport = at is None or spread <= 0.001
        if at is None:
            self.sp.set(None)
            return
        a = math.radians(heading)
        self.root.matrix_world = tr((at[0], at[1], at[2] + z)) @ rot(a, 4, "Z")
        self.val.default_value = float(-0.72 + 0.86 * spread)
        T_ = 0.34 + 0.20 * self.f[:, 1]
        u = ((t + self.f[:, 0]) / T_) % 1.0
        P = self.p.copy()
        P[:, 2] = P[:, 2] * (1 - u * u)
        x, y = P[:, 0] * C(a) - P[:, 1] * S(a), P[:, 0] * S(a) + P[:, 1] * C(a)
        P = np.stack([x + at[0], y + at[1], P[:, 2] + at[2]], 1)
        P[self.f[:, 0] > k] = (0, 0, -90)
        self.sp.set(P, 0.0)


class Rain(K.Rain):
    """The same rain, brighter near the lanterns, nowhere under a roof."""

    def fall(self, cam, fwd, t, k, lamps, amb=0.10, inside=None, dx=0.0):
        """dx: where the street is that it rains in; everything else is given in the world."""
        old, K.LAMPS = K.LAMPS, []
        self.o.location.x = dx
        cam, lamps = (cam[0] - dx, cam[1], cam[2]), [((p[0] - dx, p[1], p[2]), e) for p, e in lamps]
        super().pose(cam, fwd, t, 0.0, 0.0, k, 1.0, inside=False, ground=0.02)
        K.LAMPS = old
        N = self.n + self.sp
        co, lit = np.empty(12 * N, np.float32), np.empty(4 * N, np.float32)
        self.me.vertices.foreach_get("co", co), self.at.data.foreach_get("value", lit)
        P = co.reshape(N, 4, 3).mean(1)
        w = np.full(N, amb)
        for p, e in lamps:
            w += e * np.exp(-((P - np.array(p)) ** 2).sum(1) / 5.0)
        if inside is not None:
            w[inside(P)] = 0
        self.at.data.foreach_set("value", lit * np.repeat(w, 4).astype(np.float32))
        self.me.update()

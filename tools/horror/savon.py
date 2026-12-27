"""EP95: a kitchen full of colour, and a visitor who washes it out. She is made of soap, she comes on a Tuesday night, and what she has washed does what she says.
The kitchen stands at x -2.1..2.1, y -3.0..1.8 (sink, window and back door in the wall y = YB, the hall behind the wall y = YF); outside is y > YB. Metres.
White belongs to her and to whatever she has washed. No horns, no veil, no broom to ride on; nobody is hurt."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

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
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import ruban as RU
import salar as SA
import skogs as SK
import soot as SO
import station as Q
import tangren as TG
import umi as U
import varde as VD
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
X0, X1, YB, YF, CE = -2.10, 2.10, 1.80, -3.00, 2.55
DX0, DX1, DH = 0.72, 1.58, 2.04                                 # the back door
WX0, WX1, WZ0, WZ1 = -1.62, -0.42, 1.16, 2.04                   # the window over the sink
SX, SY, CT = -1.02, 1.47, 0.90                                  # the middle of the basin, the counter top
KEY = V3((DX0 + 0.075, YB - 0.012, 1.02))                       # the key in its lock
BROOM = V3((1.80, 1.52, 0.0))
TB = V3((-0.62, -0.62, 0.74))                                   # the table
CH = ((-1.36, -0.70, PI / 2 + 0.10), (-0.55, -1.38, PI - 0.10), (0.16, -0.52, -PI / 2 + 0.12))    # the chairs: x, y, which way they face
RX0, RX1, RY0, RY1 = 0.30, 1.86, 0.50, 1.24                     # the rug before the door
SOAP = (0.700, 0.705, 0.690)
SPOT = (-0.870, 1.440)                                          # what she has missed: on the pane, outside
DBG = bool(os.environ.get("SVDBG"))
PIC = str(D.__file__).replace("tools/horror/detail.py", "assets/horror/")


# ---------------------------------------------------------------- materials
def _tree(mat):
    nt = mat.node_tree
    return nt, next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")


def _mask(nt, space, axis, sign, soft, wob):
    """1 where sign * coordinate is past the front; returns (socket, the front)."""
    N, L = nt.nodes.new, nt.links.new
    if space == "world":
        co = N("ShaderNodeNewGeometry").outputs["Position"]
    else:
        co = N("ShaderNodeTexCoord").outputs["UV" if space == "uv" else "Object"]
    se, mu, no, wo, ad, su, mr, va = (N(q) for q in ("ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeValue"))
    mu.operation, wo.operation, ad.operation, su.operation = "MULTIPLY", "MULTIPLY_ADD", "ADD", "SUBTRACT"
    L(co, se.inputs[0]), L(se.outputs["XYZ".index(axis)], mu.inputs[0])
    mu.inputs[1].default_value = sign
    L(co, no.inputs["Vector"])
    no.inputs["Scale"].default_value = 14.0 if space != "uv" else 7.0
    L(no.outputs[0], wo.inputs[0])
    wo.inputs[1].default_value, wo.inputs[2].default_value = 2 * wob, -wob
    L(mu.outputs[0], ad.inputs[0]), L(wo.outputs[0], ad.inputs[1]), L(ad.outputs[0], su.inputs[0]), L(va.outputs[0], su.inputs[1]), L(su.outputs[0], mr.inputs["Value"])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -soft, soft
    va.outputs[0].default_value = 99.0
    return mr.outputs["Result"], va.outputs[0]


def _over(nt, p, fac, col, what="Base Color"):
    """Lays a colour over what is there."""
    s = p.inputs[what]
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    a, b, o = mx.inputs[6], mx.inputs[7], mx.outputs[2]
    if s.links:
        nt.links.new(s.links[0].from_socket, a)
    else:
        a.default_value = s.default_value
    b.default_value = (*col, 1)
    nt.links.new(fac, mx.inputs[0]), nt.links.new(o, s)


def wash(mat, space="world", axis="Z", sign=1, soft=0.035, wob=0.05, col=SOAP):
    """Everything past the front has been washed white. Returns the socket of the front."""
    nt, p = _tree(mat)
    f, va = _mask(nt, space, axis, sign, soft, wob)
    _over(nt, p, f, col)
    return va


def stain(mat, col, wob=0.09):
    """A puddle that spreads: returns (middle: a vector socket, radius)."""
    nt, p = _tree(mat)
    N, L = nt.nodes.new, nt.links.new
    ge, ce, di, no, wo, su, mr, va = (N(q) for q in ("ShaderNodeNewGeometry", "ShaderNodeCombineXYZ", "ShaderNodeVectorMath", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeValue"))
    fl = N("ShaderNodeVectorMath")
    fl.operation, di.operation, wo.operation, su.operation = "MULTIPLY", "DISTANCE", "MULTIPLY_ADD", "SUBTRACT"
    fl.inputs[1].default_value = (1, 1, 0)
    L(ge.outputs["Position"], fl.inputs[0]), L(fl.outputs[0], di.inputs[0]), L(ce.outputs[0], di.inputs[1]), L(ge.outputs["Position"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 5.0, 2.0
    L(no.outputs[0], wo.inputs[0])
    wo.inputs[1].default_value, wo.inputs[2].default_value = 2 * wob, -wob
    ad = N("ShaderNodeMath")
    L(di.outputs["Value"], ad.inputs[0]), L(wo.outputs[0], ad.inputs[1]), L(va.outputs[0], su.inputs[0]), L(ad.outputs[0], su.inputs[1]), L(su.outputs[0], mr.inputs["Value"])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.010, 0.012
    va.outputs[0].default_value = -9.0
    _over(nt, p, mr.outputs["Result"], col)
    ro = p.inputs["Roughness"]
    if not ro.links:
        m2 = N("ShaderNodeMapRange")
        L(mr.outputs["Result"], m2.inputs["Value"])
        m2.inputs["To Min"].default_value, m2.inputs["To Max"].default_value = ro.default_value, 0.18
        L(m2.outputs["Result"], ro)
    return ce, va.outputs[0]


def picture(name, file, space="uv", size=1.0, rough=0.5, alpha=False, coat=0.0):
    """A painted surface. space "object": laid over x, y of the thing itself, size metres wide."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = _tree(m)
    tc, im = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(PIC + file, check_existing=True)
    if space == "uv":
        nt.links.new(tc.outputs["UV"], im.inputs[0])
    else:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (1 / size, 1 / size, 1), (0.5, 0.5, 0)
        nt.links.new(tc.outputs["Object"], mp.inputs[0]), nt.links.new(mp.outputs[0], im.inputs[0])
        im.extension = "EXTEND"
    nt.links.new(im.outputs[0], p.inputs["Base Color"])
    if alpha:
        nt.links.new(im.outputs[1], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = rough, coat
    return m


def soapy(name, col, k=0.0):
    """Hard white soap: smooth, a little shine, the edges lit through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = _tree(m)
    N, L = nt.nodes.new, nt.links.new
    lw, mr, no, bu, mx = N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange"), N("ShaderNodeTexNoise"), N("ShaderNodeBump"), N("ShaderNodeMix")
    mx.data_type = "RGBA"
    lw.inputs["Blend"].default_value = 0.42
    L(lw.outputs["Facing"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.25, 0.95
    L(mr.outputs["Result"], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = (*col, 1), (min(1, col[0] * 1.10), min(1, col[1] * 1.10), min(1, col[2] * 1.16), 1)
    L(mx.outputs[2], p.inputs["Base Color"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 26.0, 3.0
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.10, 0.004
    L(no.outputs[0], bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.34, 0.45, 0.16
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*col, 1), k
    return m


def bubblemat(name):
    """A soap bubble: nothing in the middle, a coloured rim."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    lw, cr, no, ad, mr, t, g, e, a1, mx, o = (N(q) for q in ("ShaderNodeLayerWeight", "ShaderNodeValToRGB", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeEmission", "ShaderNodeAddShader", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    tc = N("ShaderNodeTexCoord")
    lw.inputs["Blend"].default_value = 0.5
    L(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value = 30.0
    ad.operation = "MULTIPLY_ADD"
    L(no.outputs[0], ad.inputs[0]), L(lw.outputs["Facing"], ad.inputs[2])
    ad.inputs[1].default_value = 0.35
    cl = cr.color_ramp.elements
    cl[0].position, cl[0].color = 0.35, (0.30, 0.65, 0.95, 1)
    cl[1].position, cl[1].color = 1.05, (0.95, 0.85, 0.40, 1)
    for q, c in ((0.60, (0.85, 0.35, 0.75, 1)), (0.80, (0.35, 0.90, 0.70, 1))):
        cl.new(q).color = c
    L(ad.outputs[0], cr.inputs[0]), L(cr.outputs[0], e.inputs["Color"])
    e.inputs["Strength"].default_value = 0.55
    g.inputs["Roughness"].default_value = 0.02
    L(g.outputs[0], a1.inputs[0]), L(e.outputs[0], a1.inputs[1])
    L(lw.outputs["Facing"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.45, 1.0, 0.05, 0.80
    L(mr.outputs["Result"], mx.inputs[0]), L(t.outputs[0], mx.inputs[1]), L(a1.outputs[0], mx.inputs[2]), L(mx.outputs[0], o.inputs["Surface"])
    return m


def mats():
    m = BC.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["sv_soap"], m["sv_soap2"], m["sv_foam"] = soapy("sv_soap", SOAP), soapy("sv_soap2", (0.560, 0.585, 0.590)), n("sv_foam", (0.780, 0.810, 0.830), 0.35, (0.700, 0.750, 0.790), 60, 0.05)
    m["sv_iris"] = g(n("sv_iris", (0.200, 0.360, 0.480), 0.12, (0.420, 0.330, 0.480), 190), 0.05, 0.6)
    m["sv_pup"] = n("sv_pup", (0.090, 0.110, 0.140), 0.3)
    m["sv_lash"], m["sv_mouth"] = n("sv_lash", (0.450, 0.480, 0.500), 0.6), n("sv_mouth", (0.300, 0.330, 0.360), 0.5)
    m["sv_bub"] = bubblemat("sv_bub")
    # the room
    m["sv_wall"] = n("sv_wall", (0.470, 0.205, 0.060), 0.85, (0.400, 0.170, 0.048), 3.2, 0.10)
    m["sv_pan"] = VD.stripes("sv_pan", ((0.032, 0.140, 0.135), (0.032, 0.140, 0.135), (0.018, 0.090, 0.088)), 0.135, "X", 0.35, 0.0, "Object")
    m["sv_pany"] = VD.stripes("sv_pany", ((0.032, 0.140, 0.135), (0.032, 0.140, 0.135), (0.018, 0.090, 0.088)), 0.135, "Y", 0.35, 0.0, "Object")
    m["sv_rail"] = g(n("sv_rail", (0.045, 0.190, 0.180), 0.45, (0.036, 0.160, 0.150), 9, 0.05), 0.4, 0.4)
    m["sv_ceil"] = n("sv_ceil", (0.450, 0.390, 0.270), 0.95, (0.410, 0.350, 0.240), 3, 0.05)
    m["sv_floor"] = Q.tiles("sv_floor", (0.300, 0.095, 0.038), (0.420, 0.215, 0.085), 0.30, 0.42)
    m["sv_green"] = g(n("sv_green", (0.050, 0.215, 0.085), 0.42, (0.040, 0.180, 0.070), 8, 0.06), 0.36, 0.45)
    m["sv_yel"] = g(n("sv_yel", (0.640, 0.340, 0.040), 0.42, (0.580, 0.300, 0.034), 8, 0.05), 0.38, 0.4)
    m["sv_top"] = U._wood("sv_top", (0.340, 0.170, 0.072), (0.210, 0.098, 0.040), "x", 2.4, 0.12)
    m["sv_cup"], m["sv_blue"] = picture("sv_cup", "washed_cupboard.jpg", rough=0.42), g(n("sv_blue", (0.020, 0.090, 0.330), 0.42, (0.016, 0.075, 0.280), 8, 0.05), 0.38, 0.4)
    m["sv_cal"], m["sv_note"] = picture("sv_cal", "washed_calendar.jpg", rough=0.8), picture("sv_note", "washed_note.jpg", rough=0.85)
    m["sv_enam"] = g(n("sv_enam", (0.180, 0.225, 0.235), 0.25, (0.160, 0.200, 0.210), 12), 0.16, 0.6)
    m["sv_steel"], m["sv_brass"] = met(n("sv_steel", (0.560, 0.590, 0.610), 0.24), 1.0), met(n("sv_brass", (0.700, 0.420, 0.120), 0.26), 1.0)
    m["sv_oil"] = g(n("sv_oil", (0.560, 0.290, 0.030), 0.35, (0.500, 0.250, 0.026), 7, 0.03), 0.26, 0.5)
    m["sv_curt"] = n("sv_curt", (0.600, 0.330, 0.045), 0.95, (0.520, 0.270, 0.034), 300, 0.2)
    m["sv_dark"] = n("sv_dark", (0.010, 0.013, 0.020), 0.9)
    m["sv_glass"], m["sv_glassk"] = Q.pane("sv_glass", 0.10)
    m["sv_water"], m["sv_waterk"] = Q.pane("sv_water", 0.22)
    d = m["sv_drop"] = bpy.data.materials.new("sv_drop")        # a drop: dark below, bright at its edge
    d.use_nodes = True
    p = _tree(d)[1]
    p.inputs["Base Color"].default_value, p.inputs["Alpha"].default_value, p.inputs["Roughness"].default_value = (0.30, 0.42, 0.55, 1), 0.42, 0.04
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.55, 0.75, 1.0, 1), 0.10
    # what she washes
    m["_plate"] = wash(m.setdefault("sv_plate", picture("sv_plate", "washed_plate.jpg", "object", 0.270, 0.16, False, 0.6)), "object", "X", 1, 0.010, 0.012)
    m["_rack"] = wash(m.setdefault("sv_plater", picture("sv_plater", "washed_plate.jpg", "object", 0.270, 0.16, False, 0.6)), "world", "Z")
    m["sv_chair"] = g(n("sv_chair", (0.022, 0.105, 0.340), 0.40, (0.018, 0.085, 0.280), 9, 0.08), 0.36, 0.45)
    m["_chair"] = wash(m["sv_chair"])
    m["sv_seat"] = n("sv_seat", (0.420, 0.045, 0.030), 0.9, (0.340, 0.036, 0.025), 160, 0.3)
    m["_seat"] = wash(m["sv_seat"])
    m["sv_stick"], m["sv_brist"] = g(n("sv_stick", (0.640, 0.200, 0.020), 0.35, (0.560, 0.165, 0.016), 12, 0.05), 0.3, 0.45), n("sv_brist", (0.520, 0.310, 0.090), 0.85, (0.340, 0.180, 0.045), 90, 0.4)
    m["_stick"], m["_brist"] = wash(m["sv_stick"]), wash(m["sv_brist"])
    m["sv_rug"] = picture("sv_rug", "washed_rug.jpg", rough=0.95)
    m["_rug"] = wash(m["sv_rug"], "uv", "X", -1, 0.03, 0.05)
    m["_cc"], m["_cr"] = stain(m["sv_rug"], (0.060, 0.022, 0.010))
    m["sv_decal"] = picture("sv_decal", "washed_flowers.png", rough=0.5, alpha=True)
    m["sv_spg"] = n("sv_spg", (0.800, 0.720, 0.360), 0.95, (0.620, 0.520, 0.220), 150, 0.55)
    # what we have
    j = m["sv_jam"] = g(n("sv_jam", (0.420, 0.012, 0.030), 0.16, (0.250, 0.006, 0.016), 60, 0.35), 0.10, 0.7)
    p = _tree(j)[1]
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.9, 0.05
    m["sv_must"], m["sv_choc"] = g(n("sv_must", (0.720, 0.400, 0.012), 0.25), 0.2, 0.55), g(n("sv_choc", (0.075, 0.026, 0.011), 0.15, (0.052, 0.018, 0.008), 14), 0.12, 0.6)
    m["sv_jar"], q = Q.pane("sv_jar", 0.16)
    m["sv_lid"] = VD.stripes("sv_lid", ((0.480, 0.040, 0.030), (0.640, 0.560, 0.420)), 0.020, "X", 0.05, 0.0, "Object")
    m["sv_mug"] = g(n("sv_mug", (0.070, 0.300, 0.140), 0.3, (0.060, 0.260, 0.120), 9), 0.24, 0.5)
    m["sv_mud"] = n("sv_mud", (0.055, 0.028, 0.014), 0.6, (0.040, 0.020, 0.010), 40, 0.3)
    m["sv_spotm"] = n("sv_spotm", (0.62, 0.45, 0.24), 0.7, (0.48, 0.32, 0.15), 60, 0.3)
    # who we are
    m["sv_knit"], m["sv_knitd"] = VD.stripes("sv_knit", ((0.560, 0.180, 0.022), (0.560, 0.180, 0.022), (0.075, 0.150, 0.105)), 0.120, "Z", 0.5, 0.003, "Object"), n("sv_knitd", (0.075, 0.150, 0.105), 0.95, (0.055, 0.115, 0.080), 260, 0.3)
    m["sv_pyj"], m["sv_pyjd"] = VD.stripes("sv_pyj", ((0.060, 0.170, 0.360), (0.330, 0.470, 0.560)), 0.052, "X", 0.2, 0.002, "Object"), n("sv_pyjd", (0.040, 0.110, 0.260), 0.95, (0.032, 0.090, 0.215), 260, 0.2)
    m["sv_frk"] = n("sv_frk", (0.230, 0.085, 0.034), 0.75)
    m["sv_coat"], m["sv_shirt"] = n("sv_coat", (0.360, 0.120, 0.050), 0.95, (0.290, 0.094, 0.040), 260, 0.25), n("sv_shirt", (0.140, 0.220, 0.110), 0.9, (0.110, 0.180, 0.090), 280, 0.2)
    m["sv_wood"] = U._wood("sv_wood", (0.150, 0.075, 0.035), (0.090, 0.042, 0.018), "z", 2.5, 0.2)
    # outside
    m["sv_out"], m["sv_step"] = n("sv_out", (0.190, 0.200, 0.185), 0.95, (0.150, 0.160, 0.150), 3.0, 0.3), n("sv_step", (0.150, 0.155, 0.150), 0.8, (0.110, 0.115, 0.112), 11, 0.35)
    m["sv_grass"], m["sv_leaf"] = n("sv_grass", (0.026, 0.056, 0.020), 0.95, (0.014, 0.034, 0.012), 4.0, 0.6), n("sv_leaf", (0.028, 0.070, 0.026), 0.8, (0.018, 0.046, 0.018), 9, 0.4)
    m["sv_fence"], m["sv_roof"] = U._wood("sv_fence", (0.085, 0.060, 0.040), (0.050, 0.034, 0.022), "z", 2.0, 0.3), n("sv_roof", (0.040, 0.030, 0.030), 0.9)
    m["sv_shade"], q = K.V.emit("sv_shade", (1.0, 0.62, 0.28), 2.4)
    m["_shade"] = q.inputs["Emission Strength"]
    m["sv_enlamp"] = g(n("sv_enlamp", (0.500, 0.050, 0.030), 0.3), 0.22, 0.5)
    m["sv_far"], q = K.V.emit("sv_far", (1.0, 0.56, 0.20), 0.42)
    return m


# ---------------------------------------------------------------- small things
def splat(name, m, r=0.06, seed=0, tall=0.16, lobes=7, drops=6, par=None):
    """Something that has been thrown: a thick middle, arms, loose drops. Lies in its own x, y plane, thick along +Z."""
    q = np.random.default_rng(seed)
    V_, F = [], []

    def dome(cx, cy, R, h, n, lob):
        ph, am = q.uniform(0, 2 * PI, 4), q.uniform(0.10, 0.34, 4)
        b = len(V_)
        J = 9
        for j in range(J):
            u = j / (J - 1)
            for i in range(n):
                a = 2 * PI * i / n
                k = 1.0
                if lob:
                    k = 0.62 + 0.55 * max(0.0, S(a * lob / 2 + ph[0])) ** 4 * (1 + 0.5 * S(2 * a + ph[1])) + am[2] * 0.4 * S(a + ph[2])
                e = math.sin((1 - u) * PI / 2)                    # 1 at the rim, 0 in the middle
                V_.append((cx + C(a) * R * k * e, cy + S(a) * R * k * e, h * (1 - e ** 2.6) ** 0.6 * (1 + 0.22 * S(3 * a + ph[3]) * e)))
        for j in range(J - 1):
            for i in range(n):
                F.append((b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i))
    dome(0, 0, r, r * tall * 1.6, 84, lobes)
    for _ in range(drops):
        a, d = q.uniform(0, 2 * PI), r * q.uniform(1.15, 1.75)
        dome(C(a) * d, S(a) * d, r * q.uniform(0.06, 0.15), r * q.uniform(0.05, 0.10), 16, 0)
    o = E.solid(name, V_, F, m, par)
    o.matrix_world = FAR
    return o


def onto(p, n, a=0.0, k=1.0):
    """Lies on a surface at p whose outward normal is n, turned by a, size k."""
    z = V3(n).normalized()
    return tr(p) @ z.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(a, 4, "Z") @ Matrix.Scale(max(1e-4, k), 4)


class Bubbles:
    """set([(x, y, z, r)…]): soap bubbles; the rest are away."""

    def __init__(self, m, n=40, name="sv_bubble"):
        self.o = [SA.BY_ball(f"{name}{i}", 1.0, m["sv_bub"], None, 28, 18) for i in range(n)]
        for q in self.o:
            q.visible_shadow = False
        self.set()

    def set(self, L=()):
        for i, q in enumerate(self.o):
            on = i < len(L) and L[i][3] > 1e-4
            q.hide_render = q.hide_viewport = not on
            q.matrix_world = tr(L[i][:3]) @ Matrix.Diagonal((L[i][3], L[i][3], L[i][3] * 0.97, 1)) if on else FAR

    @staticmethod
    def rise(t, at, n, seed=0, every=2.6, high=0.9, wide=0.25, r=(0.006, 0.024)):
        """n bubbles that keep coming from a place."""
        q = np.random.default_rng(seed)
        L = []
        for i in range(n):
            ph, rr, a, w, sp = q.random(), q.uniform(*r), q.uniform(0, 2 * PI), q.uniform(0.2, 1.0), q.uniform(0.8, 1.25)
            u = (t * sp / every + ph) % 1.0
            L.append((at[0] + wide * (w * C(a) * (0.25 + 0.75 * u) + 0.10 * S(2.1 * t + i)), at[1] + wide * (w * S(a) * (0.25 + 0.75 * u) + 0.10 * C(1.7 * t + 2 * i)), at[2] + high * u, rr * min(1.0, u * 9) * (1 if u < 0.97 else 0)))
        return L


def foam(name, m, par, n=260, box=((-0.2, 0.2), (-0.15, 0.15), (0.0, 0.05)), r=(0.008, 0.030), seed=1, big=0.0):
    """A heap of small bubbles in one mesh."""
    q = np.random.default_rng(seed)
    V_, F = [], []
    ico = bpy.data.meshes.new(name + "_t")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    P = np.array([v.co[:] for v in bm.verts])
    T = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    bpy.data.meshes.remove(ico)
    for _ in range(n):
        u, v = q.uniform(-1, 1), q.uniform(-1, 1)
        if u * u + v * v > 1:
            continue
        h = (1 - (u * u + v * v)) ** 0.5 * (1 + 0.5 * noise.noise((2.3 * u, 2.3 * v, seed)))
        c = np.array((box[0][0] + (box[0][1] - box[0][0]) * (u + 1) / 2, box[1][0] + (box[1][1] - box[1][0]) * (v + 1) / 2, box[2][0] + (box[2][1] - box[2][0]) * h * q.uniform(0.55, 1.0)))
        b = len(V_)
        V_ += (c + P * (q.uniform(*r) if q.random() > big else r[1] * q.uniform(1.2, 1.9))).tolist()
        F += [[b + i for i in f] for f in T]
    return E.solid(name, V_, F, m["sv_foam"], par)


class Things:
    """Sponge, plates, jam jar, spoon, fork, mustard, mug, key, bar of soap. Each .put(name, matrix or None)."""

    def __init__(self, m):
        self.o = {}
        e = self._e("sponge")
        sp = K.sheet("sv_spg", lambda u, v: self._pill(u, v, 0.066, 0.045, 0.024, 0.0022), 90, 60, m["sv_spg"], e)
        sp.name = "sv_sponge"
        self.dots = H.empty("sv_dots", e)                       # what has come off somebody's face
        q = np.random.default_rng(4)
        for i in range(17):
            o = lathe("sv_dot", [(0.0001, 0.0010), (0.0018, 0.0008), (0.0026, 0.0)], m["sv_frk"], self.dots, (0, 0, 0), 10, False)
            o.matrix_local = tr((q.uniform(-0.048, 0.048), q.uniform(-0.030, 0.030), 0.0245))
        PL = [(0.0001, 0.0060), (0.060, 0.0060), (0.074, 0.0075), (0.084, 0.0135), (0.098, 0.0180), (0.124, 0.0225), (0.1345, 0.0240), (0.1350, 0.0215), (0.1240, 0.0185), (0.098, 0.0135), (0.086, 0.0085), (0.076, 0.0), (0.066, -0.0015), (0.060, 0.0015), (0.0001, 0.0015)]
        for nm, k in (("plate", "sv_plate"), *((f"p{i}", "sv_plater") for i in range(9))):
            lathe("sv_pl", PL, m[k], self._e(nm), (0, 0, 0), 96, False)
        e = self._e("jar")
        lathe("sv_jarg", [(0.0001, 0.0), (0.036, 0.0), (0.040, 0.005), (0.041, 0.076), (0.034, 0.088), (0.033, 0.098), (0.0355, 0.098)], m["sv_jar"], e, (0, 0, 0), 48, False)
        lathe("sv_jarj", [(0.0001, 0.004), (0.034, 0.004), (0.0375, 0.008), (0.0385, 0.070), (0.030, 0.0745), (0.012, 0.0715), (0.0001, 0.0725)], m["sv_jam"], e, (0, 0, 0), 44, False)
        self.lid = lathe("sv_jarl", [(0.0001, 0.112), (0.036, 0.111), (0.0385, 0.108), (0.0385, 0.096), (0.037, 0.095)], m["sv_lid"], e, (0, 0, 0), 48, False)
        e = self._e("must")
        lathe("sv_mub", [(0.0001, 0.0), (0.026, 0.0), (0.030, 0.005), (0.031, 0.060), (0.0285, 0.090), (0.0300, 0.118), (0.0200, 0.134), (0.0125, 0.138), (0.0120, 0.150), (0.0045, 0.186), (0.0030, 0.187), (0.0001, 0.186)], m["sv_must"], e, (0, 0, 0), 44, False)
        lathe("sv_mut", [(0.0310, 0.040), (0.0322, 0.041), (0.0318, 0.082), (0.0300, 0.083)], m["sv_green"], e, (0, 0, 0), 44, False)
        e = self._e("mug")
        lathe("sv_mug", [(0.0001, 0.0), (0.038, 0.0), (0.042, 0.004), (0.043, 0.090), (0.0415, 0.094), (0.0385, 0.090), (0.037, 0.006), (0.0001, 0.005)], m["sv_mug"], e, (0, 0, 0), 44, False)
        self.choc = lathe("sv_mugc", [(0.0001, 0.080), (0.0382, 0.080)], m["sv_choc"], e, (0, 0, 0), 32, False)
        D.tube("sv_mugh", D.bez([V3((0.040, 0, 0.078)), V3((0.078, 0, 0.086)), V3((0.084, 0, 0.022)), V3((0.040, 0, 0.018))], 20), 0.0058, m["sv_mug"], e)
        for nm in ("spoon", "fork"):                            # the handle runs along +Z, the bowl or the tines are at the top, front -Y
            e = self._e(nm)
            D.tube("sv_" + nm, [V3((0, 0.004 * S(PI * u), 0.150 * u)) for u in np.linspace(0, 1, 16)], 0.0032, m["sv_steel"], e)
            if nm == "spoon":
                o = SA.BY_ball("sv_bowl", 1.0, m["sv_steel"], e, 28, 18)
                o.matrix_local = tr((0, 0.0, 0.171)) @ Matrix.Diagonal((0.0170, 0.0050, 0.0250, 1))
                self.load = SA.BY_ball("sv_load", 1.0, m["sv_jam"], e, 28, 18)
                self.load.matrix_local = tr((0, -0.008, 0.172)) @ Matrix.Diagonal((0.0175, 0.0130, 0.0230, 1))
            else:
                bx("sv_fk", (0, 0.001, 0.157), (0.020, 0.0030, 0.018), m["sv_steel"], e, 0.001)
                for i in range(4):
                    D.tube("sv_tine", [V3((-0.0084 + 0.0056 * i, 0.001 - 0.004 * u * u, 0.164 + 0.036 * u)) for u in np.linspace(0, 1, 6)], 0.0013, m["sv_steel"], e)
                self.tip = SA.BY_ball("sv_tipj", 1.0, m["sv_jam"], e, 20, 14)
                self.tip.matrix_local = tr((0, -0.004, 0.197)) @ Matrix.Diagonal((0.0105, 0.0060, 0.0085, 1))
        e = self._e("bar")                                      # what is left of her
        self.bar = K.sheet("sv_bar", lambda u, v: self._pill(u, v, 0.047, 0.031, 0.0150, 0.0), 90, 60, m["sv_soap"], e)
        K.text("sv_barT", "TUESDAY", 0.0158, m["sv_soap2"], (0, 0, 0.0146), (0, 0, 0), e, 0.0010)
        o = B.torus("sv_barR", 0.0360, 0.0009, 0.0142, m["sv_soap2"], e, 0.64)
        for nm in self.o:
            self.put(nm)

    def _e(self, nm):
        self.o[nm] = H.empty("sv_e_" + nm)
        return self.o[nm]

    @staticmethod
    def _pill(u, v, a, b, h, rough):
        """A rounded block: superellipse all round."""
        t, f = 2 * PI * np.asarray(u, float), PI * (np.asarray(v, float) - 0.5)
        pw = lambda q, e: np.sign(q) * np.abs(q) ** e    # noqa: E731
        x, y, z = a * pw(np.cos(f), 0.42) * pw(np.cos(t), 0.62), b * pw(np.cos(f), 0.42) * pw(np.sin(t), 0.62), h * pw(np.sin(f), 0.42)
        if rough:
            k = rough * (np.sin(61 * x / a * 0.7) * np.sin(47 * y / b * 0.7) + np.sin(93 * z / h * 0.4 + 5 * x / a))
            x, y, z = x + k * 0.5, y + k * 0.5, z + k
        return x, y, z

    def put(self, nm, M=None, dots=False):
        e = self.o[nm]
        show([o for o in fam(e) if o.type != "EMPTY"], M is not None)
        if nm == "sponge" and not dots:
            show(fam(self.dots)[1:], False)
        e.matrix_world = M if M is not None else FAR


class Petals:
    """The flowers, once they are no longer on the plate: set(i, matrix or None); they lie in their own x, y."""
    N = 5

    def __init__(self, m, s=0.105):
        self.o = []
        for i in range(self.N):
            a, b, h = i / 5 + 0.004, (i + 1) / 5 - 0.004, s / 2
            self.o.append(BL.sheet(f"sv_petal{i}", [[(-h, -h, 0), (h, -h, 0)], [(-h, h, 0), (h, h, 0)]], [[(a, 0), (b, 0)], [(a, 1), (b, 1)]], m["sv_decal"], None))
        self.hide()

    def set(self, i, M=None):
        show([self.o[i]], M is not None)
        self.o[i].matrix_world = M if M is not None else FAR

    def hide(self):
        for i in range(self.N):
            self.set(i)


class Drops:
    """Rain on the pane of the back door, in the door's own frame: some stay, some run. set(k 0..1, t)."""

    def __init__(self, m, house, n=150, run=16):
        self.h, self.n, self.r = house, n, run
        q = self.q = np.random.default_rng(31).random((n + run, 4))
        G = house.G
        self.G = G
        V_, F = [], []
        a = [2 * PI * i / 10 for i in range(10)]
        for i in range(n + run):
            b = len(V_)
            V_ += [(0, 0, 0)] * 31
            for j in range(2):
                F += [(b + 10 * j + i_, b + 10 * j + (i_ + 1) % 10, b + 10 * (j + 1) + (i_ + 1) % 10, b + 10 * (j + 1) + i_) for i_ in range(10)]
            F += [(b + 20 + i_, b + 20 + (i_ + 1) % 10, b + 30) for i_ in range(10)]
        self.ca, self.sa = np.cos(a), np.sin(a)
        self.o = E.solid("sv_drops", V_, F, m["sv_drop"], house.dor)
        self.o.visible_shadow = False
        self.set()

    def set(self, k=0.0, t=0.0):
        show([self.o], k > 0.01)
        if k <= 0.01:
            return
        q, G = self.q, self.G
        N = self.n + self.r
        x, z = G[0] + 0.01 + (G[1] - G[0] - 0.02) * q[:, 0], G[2] + 0.01 + (G[3] - G[2] - 0.02) * q[:, 1]
        s = 0.0022 + 0.0042 * q[:, 2] ** 2
        s = s * np.clip(k * 1.6 - q[:, 3] * 0.6, 0, 1)
        tall = np.full(N, 1.1)
        i = np.arange(self.n, N)
        u = np.mod(q[i, 1] + t * (0.16 + 0.22 * q[i, 2]) + 0.03 * np.sin(5 * t + 9 * q[i, 3]), 1.0)
        z[i] = G[3] - 0.01 - (G[3] - G[2] - 0.03) * u
        x[i] += 0.006 * np.sin(24 * u + 6 * q[i, 3])
        s[i], tall[i] = 0.0052 * min(1.0, k), 2.6
        P = np.empty((N, 31, 3))
        for j, (r, d) in enumerate(((1.0, 0.0), (0.80, 0.55), (0.42, 0.88))):
            P[:, 10 * j:10 * j + 10, 0] = x[:, None] + s[:, None] * r * self.ca
            P[:, 10 * j:10 * j + 10, 2] = z[:, None] + (s * tall)[:, None] * r * (self.sa + 0.35 * np.clip(self.sa, 0, 1) * (tall[:, None] > 2))
            P[:, 10 * j:10 * j + 10, 1] = 0.0015 + 0.55 * d * s[:, None]
        P[:, 30, 0], P[:, 30, 1], P[:, 30, 2] = x, 0.0015 + 0.55 * s, z
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- the kitchen
class Chair:
    """Origin on the floor under its middle, the sitter looks down -Y. set(M, step): step = its walk in steps, None = it is only a chair."""

    def __init__(self, m, i):
        e = self.e = H.empty(f"sv_chair{i}")
        c = m["sv_chair"]
        self.legs = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                h = H.empty(f"sv_leg{i}", e, (sx * 0.165, sy * 0.160, 0.430))
                lathe(f"sv_lg{i}", [(0.0001, -0.430), (0.014, -0.429), (0.016, -0.420), (0.013, -0.330), (0.019, -0.300), (0.013, -0.270), (0.018, -0.120), (0.021, -0.060), (0.019, 0.010)], c, h, (0, 0, 0), 24, False)
                self.legs.append((sx, sy, h))
        bx(f"sv_se{i}", (0, 0, 0.440), (0.400, 0.390, 0.030), c, e, 0.012)
        o = lathe(f"sv_cu{i}", [(0.0001, 0.034), (0.110, 0.034), (0.150, 0.028), (0.168, 0.014), (0.165, 0.0)], m["sv_seat"], e, (0, 0, 0), 48, False)
        o.location = (0, -0.005, 0.455)
        for sx in (-1, 1):
            D.tube(f"sv_po{i}", [V3((sx * 0.170, 0.165 + 0.050 * u ** 1.4, 0.440 + 0.500 * u)) for u in np.linspace(0, 1, 14)], 0.0155, c, e)
            SA.BY_ball(f"sv_kn{i}", 0.024, c, e, 20, 14).location = (sx * 0.170, 0.216, 0.950)
        q = lambda u, v: (0.158 * (2 * u - 1), 0.198 + 0.010 * v + 0.018 * np.sin(PI * u), 0.700 + 0.190 * v + (0.030 * np.sin(PI * u)) * (2 * v - 1))    # noqa: E731
        K.sheet(f"sv_bk{i}", q, 40, 16, c, e, 0.016)
        K.sheet(f"sv_bl{i}", lambda u, v: (0.160 * (2 * u - 1), 0.180 + 0.006 * v + 0.014 * np.sin(PI * u), 0.565 + 0.040 * v), 30, 6, c, e, 0.012)
        self.i = i
        self.set()

    def set(self, M=None, step=None, lean=0.0):
        show([o for o in fam(self.e) if o.type != "EMPTY"], M is not None)
        if M is None:
            self.e.matrix_world = FAR
            return
        a = 0.0 if step is None else step * PI
        self.e.matrix_world = M @ tr((0, 0, 0.018 * abs(S(a)) if step is not None else 0)) @ rot(0.075 * S(a) if step is not None else 0, 4, "Y") @ rot(lean, 4, "X")
        for sx, sy, h in self.legs:
            h.rotation_euler = (0.30 * S(a + (0 if sx * sy > 0 else PI)) if step is not None else 0, 0, 0)


class Broom:
    """Its bristles on the floor at the origin, front -Y. set(M, bend): it can bow its handle like a neck."""
    L = 1.02

    def __init__(self, m, n=1500):
        e = self.e = H.empty("sv_broom")
        q = np.random.default_rng(9)
        P = []
        for _ in range(n):
            u, v, l_ = q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(0.94, 1.02)
            a = np.array((0.070 * u, 0.020 * v, 0.285))
            b = np.array((0.150 * u + 0.006 * q.normal(), 0.034 * v + 0.006 * q.normal(), 0.285 - 0.283 * l_))
            t = np.linspace(0, 1, 7)[:, None]
            c = a * (1 - t) + b * t
            c[:, 0] += 0.016 * u * np.sin(PI * t[:, 0])
            P.append(c)
        E.ribbons("sv_bris", np.array(P), np.full(7, 0.0024), m["sv_brist"], e)
        rows = []
        for z in np.linspace(0.012, 0.290, 16):
            f = (0.290 - z) / 0.28
            rows.append([(C(a) * (0.072 + 0.068 * f), S(a) * (0.021 + 0.010 * f), z) for a in [2 * PI * i / 40 for i in range(40)]])
        D.loft("sv_brcore", rows, m["sv_brist"], e, cap=True)
        for z in (0.215, 0.250):
            o = B.torus("sv_brtie", 0.088 if z < 0.23 else 0.080, 0.0045, z, m["sv_stick"], e, 0.32)
        rows = [[(C(a) * w, S(a) * d_, z) for a in [2 * PI * i / 36 for i in range(36)]] for z, w, d_ in ((0.270, 0.078, 0.026), (0.300, 0.078, 0.027), (0.325, 0.060, 0.026), (0.350, 0.026, 0.024), (0.390, 0.0165, 0.0165))]
        D.loft("sv_brhead", rows, m["sv_stick"], e, cap=True)
        self.h = VI.Tube("sv_brst", m["sv_stick"], 40, 20)
        self.h.o.parent = e
        self.k = SA.BY_ball("sv_brkn", 0.020, m["sv_stick"], e, 20, 14)
        self.set()

    def spine(self, b, u):
        """Where the handle is, u 0..1 from the head to the knob, when it bows by b (radians, forward -Y)."""
        n = 24
        p, a = V3((0, 0, 0.380)), 0.0
        for i in range(int(n * u)):
            a = b * sm((i / n - 0.25) / 0.75)
            p = p + V3((0, -S(a), C(a))) * (self.L / n)
        return p, a

    def set(self, M=None, bend=0.0):
        show([o for o in fam(self.e) if o.type != "EMPTY"], M is not None)
        self.e.matrix_world = M if M is not None else FAR
        if M is None:
            return
        self.h.set([self.spine(bend, u)[0] for u in np.linspace(0, 1, 13)], [0.0165, 0.0150, 0.0150, 0.0150, 0.0155])
        self.k.location = self.spine(bend, 1.0)[0]


class Kitchen:
    """set(on, lamp, ceil, night, porch, day, door (it opens outward: below 0), key (its turn), tap, water, suds, spot, note, front (the wall to the hall), yard, puddle): the whole room, its door and what is on its walls."""

    def __init__(self, m, sc):
        self.m = m
        e, o = self.e, self.o = H.empty("sv_house"), H.empty("sv_yard")
        self.hall = H.empty("sv_hall", e)
        hd, hw = (DX0, DX1, 0.0, DH), (WX0, WX1, WZ0, WZ1)
        rc = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]    # noqa: E731
        A.flat("sv_wb", [(X0 - 0.1, -0.1), (DX0, -0.1), (DX0, DH), (DX1, DH), (DX1, -0.1), (X1 + 0.1, -0.1), (X1 + 0.1, CE + 0.1), (X0 - 0.1, CE + 0.1)], [rc(*hw)], 0.16, m["sv_wall"], e, YB + 0.08, 0.0)
        for x0, x1 in ((X0, DX0 - 0.06), (DX1 + 0.06, X1)):
            bx("sv_wp", ((x0 + x1) / 2, YB - 0.010, 0.51), (x1 - x0, 0.020, 1.02), m["sv_pan"], e, 0.0)
            bx("sv_wr", ((x0 + x1) / 2, YB - 0.018, 1.035), (x1 - x0, 0.036, 0.034), m["sv_rail"], e, 0.006)
        for s, x in ((-1, X0), (1, X1)):
            bx("sv_ws", (x + s * 0.05, (YB + YF) / 2, CE / 2), (0.10, YB - YF + 0.3, CE + 0.2), m["sv_wall"], e, 0.0)
            bx("sv_wsp", (x - s * 0.010, (YB + YF) / 2, 0.51), (0.020, YB - YF, 1.02), m["sv_pany"], e, 0.0)
            bx("sv_wsr", (x - s * 0.018, (YB + YF) / 2, 1.035), (0.036, YB - YF, 0.034), m["sv_rail"], e, 0.006)
        A.flat("sv_wf", [(X0 - 0.1, -0.1), (-0.48, -0.1), (-0.48, 2.08), (0.44, 2.08), (0.44, -0.1), (X1 + 0.1, -0.1), (X1 + 0.1, CE + 0.1), (X0 - 0.1, CE + 0.1)], [], 0.12, m["sv_wall"], e, YF - 0.06, 0.0)
        for x0, x1 in ((X0, -0.54), (0.50, X1)):
            bx("sv_wfp", ((x0 + x1) / 2, YF + 0.010, 0.51), (x1 - x0, 0.020, 1.02), m["sv_pan"], e, 0.0)
        for x in (-0.51, 0.47):
            bx("sv_hj", (x, YF - 0.04, 1.05), (0.08, 0.20, 2.10), m["sv_rail"], e, 0.006)
        bx("sv_hj", (-0.02, YF - 0.04, 2.12), (1.06, 0.20, 0.09), m["sv_rail"], e, 0.006)
        for (x, y, z), sz in (((-0.02, YF - 1.95, 1.1), (1.7, 0.05, 2.6)), ((-0.90, YF - 1.05, 1.1), (0.05, 1.9, 2.6)), ((0.86, YF - 1.05, 1.1), (0.05, 1.9, 2.6)), ((-0.02, YF - 1.05, 2.35), (1.8, 1.9, 0.05))):
            bx("sv_hl", (x, y, z), sz, m["sv_dark"], self.hall, 0.0)
        Q.plane("sv_flo", X0 - 0.05, X1 + 0.05, YF - 2.0, YB + 0.17, 0.0, m["sv_floor"], 2, 2, e, 1)
        bx("sv_cei", (0, (YB + YF) / 2, CE + 0.05), (X1 - X0 + 0.2, YB - YF + 0.4, 0.10), m["sv_ceil"], e, 0.0)
        self.front = [q for q in fam(e) if q.name.startswith(("sv_wf", "sv_hj", "sv_hl"))]
        self._sink(m, e), self._door(m, e), self._window(m, e), self._stuff(m, e), self._rug(m, e), self._yard(m, o)
        self.L = {k: BZ.lamp("sv_l_" + k, *a) for k, a in dict(globe=("POINT", (1.0, 0.70, 0.40), 0, 0.055), ceil=("AREA", (1.0, 0.80, 0.56), 0, 2.4), night=("AREA", (0.42, 0.62, 1.0), 0, 1.1), porch=("POINT", (1.0, 0.76, 0.48), 0, 0.07), door=("AREA", (0.70, 0.84, 1.0), 0, 0.8)).items()}
        self.L["globe"].matrix_world = tr((TB.x, TB.y, 1.60))
        self.L["ceil"].matrix_world = tr((0.1, -0.9, CE - 0.03))
        self.L["night"].matrix_world = tr(((WX0 + WX1) / 2, YB + 0.5, 1.9)) @ (V3((0.4, -1.5, -0.9))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.L["porch"].matrix_world = tr((DX0 - 0.20, YB + 0.42, 2.16))
        self.L["door"].matrix_world = tr(((DX0 + DX1) / 2, YB + 1.9, 2.3)) @ (V3((0.0, -1.6, -1.2))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.all = [q for q in fam(e) + fam(o) if q.type != "EMPTY"]
        self.inn = set(q for q in fam(e))
        self.set(False)

    def _sink(self, m, e):
        y0, a, b = 1.14, 0.300, 0.200
        top = lambda x0, x1, y_0, y_1: bx("sv_top", ((x0 + x1) / 2, (y_0 + y_1) / 2, CT - 0.020), (x1 - x0, y_1 - y_0, 0.040), m["sv_top"], e, 0.003)    # noqa: E731
        x9 = 0.30
        top(X0, SX - a, y0 - 0.02, YB), top(SX + a, x9, y0 - 0.02, YB), top(SX - a, SX + a, y0 - 0.02, SY - b), top(SX - a, SX + a, SY + b, YB)
        for i in range(4):                                      # the painted doors under it
            w = (x9 - X0) / 4
            x = X0 + w * (i + 0.5)
            bx("sv_cd", (x, y0 + 0.012, 0.485), (w - 0.012, 0.022, 0.690), m["sv_blue"], e, 0.004)
            VD.leaflet("sv_cp", [(x - w / 2 + 0.03, y0 - 0.0005, 0.170), (x + w / 2 - 0.03, y0 - 0.0005, 0.170), (x + w / 2 - 0.03, y0 - 0.0005, 0.800), (x - w / 2 + 0.03, y0 - 0.0005, 0.800)], ((0.05, 0.10), (0.95, 0.10), (0.95, 0.97), (0.05, 0.97)), m["sv_cup"], e)
            SA.BY_ball("sv_ck", 0.016, m["sv_brass"], e, 18, 12).location = (x + (w / 2 - 0.055) * (1 if i % 2 == 0 else -1), y0 - 0.014, 0.500)
        bx("sv_cside", (x9 - 0.012, (y0 + YB) / 2, 0.45), (0.022, YB - y0, 0.88), m["sv_blue"], e, 0.003)
        bx("sv_ckick", ((X0 + x9) / 2, y0 + 0.07, 0.06), (x9 - X0, 0.03, 0.12), m["sv_dark"], e, 0.0)
        d = 0.200                                               # the basin
        for (x, y, z), sz in (((SX, SY, CT - d - 0.010), (2 * a, 2 * b, 0.020)), ((SX - a + 0.008, SY, CT - d / 2), (0.016, 2 * b, d + 0.012)), ((SX + a - 0.008, SY, CT - d / 2), (0.016, 2 * b, d + 0.012)), ((SX, SY - b + 0.008, CT - d / 2), (2 * a, 0.016, d + 0.012)), ((SX, SY + b - 0.008, CT - d / 2), (2 * a, 0.016, d + 0.012))):
            bx("sv_bas", (x, y, z), sz, m["sv_enam"], e, 0.006)
        for s, q in ((-1, 0), (1, 0)):
            bx("sv_lip", (SX + s * (a + 0.004), SY, CT + 0.004), (0.028, 2 * b + 0.036, 0.012), m["sv_enam"], e, 0.005), bx("sv_lip", (SX, SY + s * (b + 0.004), CT + 0.005), (2 * a + 0.036, 0.028, 0.012), m["sv_enam"], e, 0.005)
        self.wat = Q.plane("sv_wat", SX - a + 0.012, SX + a - 0.012, SY - b + 0.012, SY + b - 0.012, CT - 0.055, m["sv_water"], 2, 2, e, 1)
        self.suds = foam("sv_suds", m, e, 4600, ((SX - a + 0.015, SX + a - 0.015), (SY - b + 0.015, SY + b - 0.015), (CT - 0.060, CT + 0.020)), (0.0022, 0.0075), 3, 0.06)
        D.tube("sv_tap", D.bez([V3((SX, 1.735, CT)), V3((SX, 1.735, CT + 0.20)), V3((SX, 1.725, CT + 0.34)), V3((SX, 1.560, CT + 0.34)), V3((SX, 1.520, CT + 0.27)), V3((SX, 1.520, CT + 0.215))], 40), 0.0115, m["sv_brass"], e)
        lathe("sv_tapb", [(0.030, 0.0), (0.030, 0.008), (0.018, 0.014), (0.016, 0.05)], m["sv_brass"], e, (SX, 1.735, CT), 30, False)
        for s in (-1, 1):
            lathe("sv_taph", [(0.016, 0.0), (0.014, 0.030), (0.008, 0.034), (0.008, 0.046)], m["sv_brass"], e, (SX + s * 0.110, 1.735, CT), 24, False)
            for q in (0, PI / 2):
                o = bx("sv_tapx", (0, 0, 0), (0.060, 0.010, 0.010), m["sv_brass"], e, 0.004)
                o.matrix_local = tr((SX + s * 0.110, 1.735, CT + 0.050)) @ rot(q + 0.3 * s, 4, "Z")
        self.jet = lathe("sv_jet", [(0.0062, 0.0), (0.0050, -0.05), (0.0046, -0.12), (0.0052, -0.270)], m["sv_water"], e, (SX, 1.520, CT + 0.215), 16, False)

    def _door(self, m, e):
        for (x, z), sz in (((DX0 - 0.035, DH / 2 + 0.02), (0.085, 0.215, DH + 0.06)), ((DX1 + 0.035, DH / 2 + 0.02), (0.085, 0.215, DH + 0.06)), (((DX0 + DX1) / 2, DH + 0.046), (DX1 - DX0 + 0.175, 0.232, 0.085))):
            bx("sv_dj", (x, YB + 0.075, z), sz, m["sv_yel"], e, 0.006)
        h = self.dor = H.empty("sv_dor", e, (DX1, YB + 0.030, 0.0))   # hinge on the right; opens into the kitchen
        w = DX1 - DX0
        self.w = w
        G = self.G = (-w + 0.135, -0.135, 1.140, 1.880)         # the pane, in the door's own x and z
        A.flat("sv_dl", [(-w + 0.004, 0.012), (-0.004, 0.012), (-0.004, DH - 0.006), (-w + 0.004, DH - 0.006)], [[(G[0], G[2]), (G[1], G[2]), (G[1], G[3]), (G[0], G[3])]], 0.044, m["sv_green"], h, 0.0, 0.002)
        for s in (-1, 1):                                       # mouldings round the pane, a panel below
            for x, z, sx, sz in ((G[0], (G[2] + G[3]) / 2, 0.026, G[3] - G[2] + 0.026), (G[1], (G[2] + G[3]) / 2, 0.026, G[3] - G[2] + 0.026), (-w / 2, G[2], G[1] - G[0], 0.026), (-w / 2, G[3], G[1] - G[0], 0.026)):
                bx("sv_dm", (x, s * 0.026, z), (sx, 0.016, sz), m["sv_yel"], h, 0.004)
            for x, z, sx, sz in ((-w + 0.135, 0.57, 0.022, 0.72), (-0.135, 0.57, 0.022, 0.72), (-w / 2, 0.21, w - 0.27, 0.022), (-w / 2, 0.93, w - 0.27, 0.022)):
                bx("sv_dp", (x, s * 0.025, z), (sx, 0.010, sz), m["sv_yel"], h, 0.004)
            K_ = lathe("sv_knob", [(0.0001, 0.058), (0.018, 0.056), (0.026, 0.045), (0.026, 0.036), (0.015, 0.025), (0.010, 0.018), (0.010, 0.006), (0.022, 0.004), (0.024, 0.0)], m["sv_brass"], h, (0, 0, 0), 32, False)
            K_.matrix_local = tr((-w + 0.075, s * 0.022, 0.925)) @ rot(s * -PI / 2, 4, "X")
        self.gl = Q.plane("sv_dg", 0, 1, 0, 1, 0, m["sv_glass"], 2, 2, h, 1)
        self.gl.matrix_local = Matrix(((G[1] - G[0], 0, 0, G[0]), (0, 0, 1, 0), (0, G[3] - G[2], 0, G[2]), (0, 0, 0, 1)))
        bx("sv_kp", (-w + 0.075, -0.0235, 1.020), (0.034, 0.004, 0.090), m["sv_brass"], h, 0.002)
        k = self.key = H.empty("sv_key", h, (-w + 0.075, -0.024, 1.020))    # turns round its own y
        D.tube("sv_kst", [V3((0, 0.004, 0)), V3((0, -0.034, 0))], 0.0036, m["sv_steel"], k)
        o = SA.BY_ring("sv_kbow", 0.0150, 0.0036, m["sv_steel"], k, 36, 12)
        o.location, o.rotation_euler = (0, -0.049, 0), (0, 0, PI / 2)
        lathe("sv_kcol", [(0.0036, 0.0), (0.0062, 0.001), (0.0062, 0.005), (0.0036, 0.006)], m["sv_steel"], k, (0, 0, 0), 20, False).matrix_local = tr((0, -0.026, 0)) @ rot(PI / 2, 4, "X")
        self.rib = H.empty("sv_kribe", k)                       # its ribbon always hangs down
        D.tube("sv_krib", [V3((0, -0.062, -0.002)), V3((0.004, -0.066, -0.030)), V3((-0.003, -0.064, -0.062)), V3((0.002, -0.066, -0.085))], 0.0030, m["sv_yel"], self.rib)

    def _window(self, m, e):
        xm, zm = (WX0 + WX1) / 2, (WZ0 + WZ1) / 2
        IT = [((xm, YB + 0.06, WZ0 - 0.018), (WX1 - WX0 + 0.16, 0.25, 0.040)), ((xm, YB + 0.06, WZ1 + 0.02), (WX1 - WX0 + 0.10, 0.17, 0.050)), ((WX0 - 0.02, YB + 0.06, zm), (0.055, 0.17, WZ1 - WZ0)), ((WX1 + 0.02, YB + 0.06, zm), (0.055, 0.17, WZ1 - WZ0)),
              ((xm, YB + 0.08, zm), (0.050, 0.045, WZ1 - WZ0)), ((xm, YB + 0.08, zm + 0.12), (WX1 - WX0, 0.040, 0.030))]
        for i, (c, s) in enumerate(IT):
            bx("sv_wf_"[:-1] + "r", c, s, m["sv_yel"], e, 0.005)
        g = Q.plane("sv_wg", 0, 1, 0, 1, 0, m["sv_glass"], 2, 2, e, 1)
        g.matrix_local = Matrix(((WX1 - WX0, 0, 0, WX0), (0, 0, 1, YB + 0.082), (0, WZ1 - WZ0, 0, WZ0), (0, 0, 0, 1)))
        for s, x0, x1 in ((-1, WX0 + 0.01, WX0 + 0.25), (1, WX1 - 0.25, WX1 - 0.01)):
            K.sheet("sv_cur", lambda u, v, a=x0, b=x1: (a + (b - a) * u, YB + 0.018 + 0.016 * np.sin(u * 30), WZ1 + 0.015 - (WZ1 - WZ0 - 0.06) * v), 60, 14, m["sv_curt"], e, 0.003)
        D.tube("sv_rod", [V3((WX0 - 0.06, YB + 0.010, WZ1 + 0.012)), V3((WX1 + 0.06, YB + 0.010, WZ1 + 0.012))], 0.007, m["sv_brass"], e)
        self.spot = splat("sv_spot", m["sv_spotm"], 0.027, 12, 0.10, 6, 5, e)

    def _stuff(self, m, e):
        # calendar beside the door, dad's note over the tap
        self.cal = VD.leaflet("sv_cal", [(0.375, YB - 0.006, 1.300), (0.635, YB - 0.006, 1.300), (0.635, YB - 0.006, 1.647), (0.375, YB - 0.006, 1.647)], ((0, 0), (1, 0), (1, 1), (0, 1)), m["sv_cal"], e)
        lathe("sv_calp", [(0.0001, 0.006), (0.006, 0.004), (0.006, 0.0)], m["sv_brass"], e, (0, 0, 0), 16, False).matrix_local = tr((0.505, YB - 0.006, 1.655)) @ rot(PI / 2, 4, "X")
        self.note = VD.leaflet("sv_nt", [(-0.235, YB - 0.006, 1.330), (0.055, YB - 0.012, 1.325), (0.060, YB - 0.006, 1.615), (-0.230, YB - 0.006, 1.620)], ((0, 0), (1, 0), (1, 1), (0, 1)), m["sv_note"], e)
        # the table
        self.tab = H.empty("sv_table", e)
        lathe("sv_tt", [(0.0001, 0.0), (0.470, 0.0), (0.480, -0.006), (0.482, -0.018), (0.470, -0.030), (0.0001, -0.030)], m["sv_oil"], self.tab, tuple(TB), 72, False)
        lathe("sv_tl", [(0.200, 0.0), (0.205, 0.020), (0.110, 0.050), (0.050, 0.110), (0.042, 0.30), (0.055, 0.50), (0.040, 0.66), (0.080, 0.712)], m["sv_wood"], self.tab, (TB.x, TB.y, 0), 48, False)
        # the lamp over it
        D.tube("sv_lc", [V3((TB.x, TB.y, CE)), V3((TB.x, TB.y, 1.86))], 0.004, m["sv_dark"], e)
        lathe("sv_ls", [(0.020, 0.150), (0.050, 0.140), (0.110, 0.090), (0.175, 0.010), (0.180, 0.0), (0.172, 0.004), (0.105, 0.080), (0.045, 0.128)], m["sv_enlamp"], e, (TB.x, TB.y, 1.720), 60, False)
        SA.BY_ball("sv_lb", 0.036, m["sv_shade"], e, 24, 16).location = (TB.x, TB.y, 1.745)
        # the shelf with the plates, on the right wall
        for z in (1.300, 1.640):
            bx("sv_sh", (X1 - 0.095, -0.72, z), (0.190, 1.36, 0.024), m["sv_blue"], e, 0.004)
            bx("sv_shr", (X1 - 0.172, -0.72, z + 0.026), (0.012, 1.34, 0.022), m["sv_blue"], e, 0.003)
        for y in (-1.39, -0.05):
            bx("sv_shs", (X1 - 0.095, y, 1.50), (0.190, 0.024, 0.82), m["sv_blue"], e, 0.004)
        self.rack = [tr((X1 - 0.075, -1.20 + 0.320 * i, 1.300 + 0.012 + 0.133)) @ rot(-PI / 2 + 0.16, 4, "Y") @ rot(0.7 * i, 4, "Z") for i in range(4)] + [tr((X1 - 0.075, -1.20 + 0.320 * i, 1.640 + 0.012 + 0.133)) @ rot(-PI / 2 + 0.16, 4, "Y") @ rot(0.9 * i, 4, "Z") for i in range(4)]
        # the dresser with the jars, on the left wall
        for (x, y, z), sz in (((X0 + 0.20, -0.75, 0.44), (0.40, 1.50, 0.86)), ((X0 + 0.13, -0.75, 1.42), (0.24, 1.46, 0.022)), ((X0 + 0.13, -0.75, 1.80), (0.24, 1.46, 0.022))):
            bx("sv_dr", (x, y, z), sz, m["sv_blue"], e, 0.005)
        bx("sv_drt", (X0 + 0.21, -0.75, 0.885), (0.44, 1.54, 0.030), m["sv_top"], e, 0.005)
        for i in range(3):
            y = -0.75 + (i - 1) * 0.50
            VD.leaflet("sv_drp", [(X0 + 0.4015, y - 0.22, 0.08), (X0 + 0.4015, y + 0.22, 0.08), (X0 + 0.4015, y + 0.22, 0.80), (X0 + 0.4015, y - 0.22, 0.80)], ((0.05, 0.03), (0.95, 0.03), (0.95, 0.97), (0.05, 0.97)), m["sv_cup"], e)
        q = np.random.default_rng(3)
        for z, n in ((1.431, 8), (1.811, 6)):
            for i in range(n):
                y, r_, h_ = -1.40 + 1.30 * (i + 0.5) / n, q.uniform(0.036, 0.055), q.uniform(0.09, 0.17)
                lathe("sv_jr", [(0.0001, 0.0), (r_ * 0.9, 0.0), (r_, 0.008), (r_, h_ * 0.75), (r_ * 0.7, h_ * 0.92), (r_ * 0.72, h_), (0.0001, h_)], m[("sv_jam", "sv_yel", "sv_green", "sv_choc", "sv_must", "sv_jam", "sv_enlamp", "sv_rail")[(i + n) % 8]], e, (X0 + 0.13, y, z), 32, False)

    def _rug(self, m, e):
        self.ny, self.nx = 15, 120
        u, v = np.meshgrid(np.linspace(0, 1, self.nx), np.linspace(0, 1, self.ny))
        self.ru, self.rv = u, v
        P = [[(0, 0, 0)] * self.nx for _ in range(self.ny)]
        self.rug = BL.sheet("sv_rug", P, [[(float(u[j, i]), float(v[j, i])) for i in range(self.nx)] for j in range(self.ny)], m["sv_rug"], e)
        self.crawl()

    def crawl(self, k=0.0, t=0.0, dx=0.0, dy=0.0):
        """The rug, creeping to the door like an inchworm: k how much of it, dx, dy how far it has come."""
        u, v = self.ru, self.rv
        h = k * 0.105 * np.clip(np.sin(PI * np.clip((np.mod(u * 1.0 - t * 0.55, 1.0)) / 0.42, 0, 1)), 0, 1) ** 1.4 * (0.85 + 0.15 * np.cos(9 * v))
        x = RX0 + dx + (RX1 - RX0) * u - 0.05 * k * np.sin(2 * PI * (u - t * 0.55))
        y = RY0 + dy + (RY1 - RY0) * v
        z = 0.007 + h + 0.002 * np.sin(17 * u + 5 * v)
        self.rug.data.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel())
        self.rug.data.update()

    def _yard(self, m, o):
        Q.plane("sv_gr", -14, 16, YB + 0.17, 30, -0.17, m["sv_grass"], 2, 2, o, 1)
        A.flat("sv_fac", [(-5.0, -0.2), (DX0, -0.2), (DX0, DH), (DX1, DH), (DX1, -0.2), (6.0, -0.2), (6.0, 3.1), (-5.0, 3.1)], [[(WX0, WZ0), (WX1, WZ0), (WX1, WZ1), (WX0, WZ1)]], 0.05, m["sv_out"], o, YB + 0.190, 0.0)
        bx("sv_step", ((DX0 + DX1) / 2, YB + 0.62, -0.085), (1.24, 0.84, 0.130), m["sv_step"], o, 0.018)
        bx("sv_sill", ((DX0 + DX1) / 2, YB + 0.13, -0.012), (DX1 - DX0, 0.26, 0.030), m["sv_step"], o, 0.008)
        lathe("sv_pl_", [(0.0001, 0.05), (0.030, 0.05), (0.060, 0.02), (0.085, -0.02), (0.080, -0.025), (0.0001, -0.02)], m["sv_enlamp"], o, (DX0 - 0.20, YB + 0.40, 2.26), 30, False)
        D.tube("sv_plr", [V3((DX0 - 0.20, YB + 0.21, 2.33)), V3((DX0 - 0.20, YB + 0.33, 2.36)), V3((DX0 - 0.20, YB + 0.40, 2.30))], 0.008, m["sv_dark"], o)
        SA.BY_ball("sv_plb", 0.030, m["sv_shade"], o, 20, 14).location = (DX0 - 0.20, YB + 0.40, 2.215)
        q = np.random.default_rng(8)
        for i in range(74):                                     # a fence at the end of the garden
            x = -9 + 0.25 * i
            o_ = bx("sv_fn", (x, 9.0 + 0.02 * q.normal(), 0.42 + 0.02 * q.normal()), (0.20, 0.026, 1.18), m["sv_fence"], o, 0.0)
        for x, w, h_, y in ((-5.5, 5.0, 3.6, 17), (3.0, 5.6, 3.9, 19), (10.5, 5.0, 3.5, 17)):    # the neighbours
            A.flat("sv_nb", [(x - w / 2, -0.2), (x + w / 2, -0.2), (x + w / 2, h_ * 0.62), (x, h_ * 1.35), (x - w / 2, h_ * 0.62)], [], 0.4, m["sv_roof"], o, y, 0.0)
            for sx in (-0.24, 0.24):
                Q.plane("sv_nw", 0, 1, 0, 1, 0, m["sv_far"], 2, 2, o, 1).matrix_local = Matrix(((0.62, 0, 0, x + sx * w - 0.31), (0, 0, 1, y - 0.23), (0, 0.80, 0, 1.0), (0, 0, 0, 1)))
        for i in range(16):
            x = q.choice((-1, 1)) * q.uniform(1.4, 5.0) + 1.1
            r_ = q.uniform(0.25, 0.55)
            GN_ = SA.BY_ball("sv_bush", 1.0, m["sv_leaf"], o, 22, 14)
            GN_.matrix_local = tr((x, YB + 0.7 + abs(q.normal()) * 1.2, -0.10)) @ Matrix.Diagonal((r_, r_ * 0.8, r_ * 0.85, 1))
        self.pud = lathe("sv_pud", [(0.0001, 0.0), (0.30, 0.0)], m["sv_water"], o, (0, 0, 0), 48, False)

    def set(self, on=True, lamp=1.0, ceil=1.0, night=1.0, porch=1.0, day=0.0, door=0.0, key=0.0, tap=0.0, water=False, suds=0.0, spot=False, note=True, front=True, yard=True, puddle=None):
        m = self.m
        show(self.all, on)
        e = self.L
        e["globe"].data.energy, e["ceil"].data.energy, e["night"].data.energy, e["porch"].data.energy, e["door"].data.energy = (120 * lamp * on, 46 * ceil * on, 16 * night * on, 34 * porch * on, 150 * day * on)
        m["_shade"].default_value = 2.6 * lamp
        if not on:
            return
        self.dor.rotation_euler = (0, 0, door)
        self.key.rotation_euler, self.rib.rotation_euler = (0, key, 0), (0, -key, 0)
        show([self.jet], tap > 0.01), show([self.wat], bool(water)), show([self.suds], suds > 0.01), show([self.note], bool(note)), show(self.front, bool(front)), show([self.pud], puddle is not None)
        self.jet.scale = (max(0.05, tap), max(0.05, tap), 1)
        if puddle is not None:
            self.pud.location, self.pud.scale = puddle[:3], (puddle[3], puddle[3], 1)
        self.spot.matrix_world = onto((*SPOT[:1], YB + 0.0845, SPOT[1]), (0, 1, 0), 0.4) if spot else FAR
        if not yard:
            show([q for q in self.all if q not in self.inn], False)

    def keyhole(self):
        """Where the bow of the key is now."""
        return self.dor.matrix_world @ V3((-self.w + 0.075, -0.073, 1.020))


# ---------------------------------------------------------------- she
class SoapHead(RU.Head):
    """Carved from the same piece: no lashes to speak of, hair combed back in broad strokes to a knot like a snail."""

    def _brows(self, r, m, grey):
        for s in (-1, 1):
            L = []
            for u in np.linspace(0, 1, 16):
                x, z = 0.0120 + 0.0350 * u, 0.0275 + 0.0062 * S(min(1, u * 1.2) * 1.75) - 0.0040 * max(0, u - 0.6)
                p, _, _, _ = self.tree.ray_cast(V3((s * x, -0.3, z)), V3((0, 1, 0)))
                L.append(V3((p.x, p.y + 0.0002, p.z)))
            D.tube(self.name + "_brow", L, 0.0021, m, self.head)

    def _hair(self, r, m, grey):
        low = lambda a: np.interp(np.abs(a), (0, 0.5, 1.0, 1.35, 1.62, 1.9, 2.4, 3.15), (0.86, 0.76, 0.46, 0.20, 0.02, -0.10, -0.20, -0.22))    # noqa: E731
        nj, ni = 26, 160
        V_, F = [], []
        for j in range(nj):
            v = j / (nj - 1)
            for i in range(ni):
                a = -PI + 2 * PI * i / ni
                e = float(low(a)) * (1 - v) + (PI / 2 - 0.02) * v
                lift = 0.0015 + 0.0140 * sm(v / 0.12) + 0.0032 * abs(S(a * 9 + 1.4 * v)) * (1 - v) * min(1.0, v / 0.10) - 0.002
                V_.append(tuple(self.on((S(a) * C(e), -C(a) * C(e), S(e)), lift)))
        for j in range(nj - 1):
            for i in range(ni):
                F.append((j * ni + i, j * ni + (i + 1) % ni, (j + 1) * ni + (i + 1) % ni, (j + 1) * ni + i))
        cap = E.solid(self.name + "_cap", V_, F, m, self.head)
        self.bun = V3(self.on((0, 0.66, 0.75), 0.030))
        o = SA.BY_ball(self.name + "_bun", 1.0, m, self.head, 40, 28)
        o.matrix_local = tr(self.bun) @ rot(-0.85, 4, "X") @ Matrix.Diagonal((0.052, 0.052, 0.040, 1))
        L = [self.bun + rot(-0.85, 3, "X") @ V3((C(q) * (0.049 - 0.0030 * q), S(q) * (0.049 - 0.0030 * q), 0.004 + 0.0025 * q)) for q in np.linspace(0, 13.5, 150)]
        sp = E.tubes(self.name + "_coil", [[tuple(p) for p in L]], 0.0085, m, self.head, 10)
        self.hair = [cap, o]


FORM = np.array([                                               # z, half width, half depth, where its middle lies
    (0.000, 0.330, 0.285, 0.010), (0.030, 0.335, 0.290, 0.010), (0.160, 0.300, 0.258, 0.010), (0.450, 0.236, 0.200, 0.008), (0.800, 0.195, 0.162, 0.006), (1.020, 0.176, 0.142, 0.004), (1.180, 0.142, 0.112, 0.002),
    (1.260, 0.138, 0.108, 0.000), (1.400, 0.154, 0.120, -0.006), (1.520, 0.166, 0.122, -0.006), (1.610, 0.162, 0.104, 0.000), (1.660, 0.126, 0.080, 0.006), (1.690, 0.076, 0.060, 0.012), (1.730, 0.052, 0.050, 0.014), (1.790, 0.048, 0.048, 0.012)])
WA, NK, HS = 1.150, 1.735, 1.18                                 # where she bends, where the neck ends, the size of her head


class Tuesday:
    """Two metres and a quarter of soap. Origin on the floor, she faces -Y.
    set(M, bow (she bends forward), lift (her neck comes up again), twist (her body on her hips), face(yaw, nod, tilt, lids, jaw, smile, gaze), hands (world matrices or None), hint, t, thin (1 = whole, less = washed away), sway)."""

    def __init__(self, m, name="tu"):
        self.m, self.nm = m, name
        r = self.root = H.empty(name)
        self.nz, self.na = 96, 120
        z = np.interp(np.linspace(0, 1, self.nz), (0, 0.55, 1), (0, 1.02, 1.79))
        a = 2 * PI * np.arange(self.na) / self.na
        self.z = z
        W, D_, Y = (np.interp(z, FORM[:, 0], FORM[:, i]) for i in (1, 2, 3))
        for _ in range(4):
            for q in (W, D_, Y):
                q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        sq = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.90, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.90
        fl = np.clip((1.02 - z) / 0.9, 0, 1)[:, None] ** 0.8 * 0.018 * (np.abs(np.sin(a * 9))[None] - 0.4)    # broad flutes, as on a mould
        self.P = np.stack([sq[0][None] * (W[:, None] + fl), sq[1][None] * (D_[:, None] + fl) + Y[:, None], np.broadcast_to(z[:, None], (self.nz, self.na))], -1)
        F = [(j * self.na + i, j * self.na + (i + 1) % self.na, (j + 1) * self.na + (i + 1) % self.na, (j + 1) * self.na + i) for j in range(self.nz - 1) for i in range(self.na)]
        self.b = E.solid(name + "_body", self.P.reshape(-1, 3), F, m["sv_soap"], r)
        self.sash = H.empty(name + "_bib", r)                   # her name, pressed into her
        K.sheet(name + "_plq", lambda u, v: (0.112 * np.sign(2 * u - 1) * np.abs(2 * u - 1) ** 1.0, -0.004 - 0.016 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1)) ** 0.5, 0.046 * (2 * v - 1) * np.sqrt(np.clip(1 - (2 * u - 1) ** 2 * 0.98, 0, 1))), 60, 24, m["sv_soap"], self.sash)
        K.text(name + "_txt", "TUESDAY", 0.0375, m["sv_soap2"], (0, -0.0195, 0.000), (PI / 2, 0, 0), self.sash, 0.0022)
        o = SA.BY_ring(name + "_rng", 0.108, 0.0036, m["sv_soap2"], self.sash, 72, 12)
        o.matrix_local = tr((0, -0.0065, 0)) @ Matrix.Diagonal((1, 1, 0.40, 1))
        self.belt = [E.tubes(name + "_belt", [[(0, 0, 0)] * 72], 0.012, m["sv_soap2"], r, 10)] if False else []
        self.neck = H.empty(name + "_nk", r)
        mm = dict(m, teeth=m["sv_soap2"], eyew=m["sv_soap"], pupil=m["sv_pup"], lash=m["sv_lash"])
        self.h = SO.warped(_calm, SoapHead, name + "_h", "lady", mm, m["sv_soap"], self.neck, m["sv_iris"], m["sv_soap"], 3)
        SO.neckless(self.h, -0.170)
        self.neck.scale = (HS, HS, HS)
        for q in self.h.eyes:
            pass
        self.arm = [VI.Tube(name + f"_arm{i}", m["sv_soap"], 60, 30) for i in (0, 1)]
        self.puf = [SA.BY_ball(name + f"_puf{i}", 1.0, m["sv_soap"], None, 40, 28) for i in (0, 1)]
        self.cuf = [SA.BY_ring(name + f"_cuf{i}", 1.0, 0.20, m["sv_soap2"], None, 48, 14) for i in (0, 1)]
        self.hand = [B.Hand(name + "_hand" + "rl"[i], m["sv_soap"], m["sv_soap2"], 1 - 2 * i, 1.22, 1.22, 0.86, 0.05, 0.0) for i in (0, 1)]
        self.hide()

    def objs(self):
        return [q for q in fam(self.root) if q.type != "EMPTY"] + [q.o for q in self.arm] + self.puf + self.cuf + [q for h in self.hand for q in (h.ob, h.nob)]

    def hide(self):
        self.root.matrix_world = FAR
        show(self.objs(), False)
        for h in self.hand:
            h.place(None)

    def frame(self, z):
        """Where the middle of her is at height z, and how far she leans there."""
        n = 60
        if z <= WA:
            return V3((0, 0, z)), 0.0
        p, k = V3((0, 0, WA)), 0.0
        for i in range(n):
            q = WA + (z - WA) * (i + 0.5) / n
            k = self.lean_(q)
            p = p + V3((0, -S(k), C(k))) * ((z - WA) / n)
        return p, self.lean_(z)

    def lean_(self, z):
        return self.bow * sm((z - WA) / 0.42) - self.lift * sm((z - 1.590) / 0.14)

    def set(self, M, bow=0.0, lift=0.0, twist=0.0, face=None, hands=(None, None), hint=((-0.55, 0.30, -0.70), (0.55, 0.30, -0.70)), t=0.0, thin=1.0, sway=0.0, curls=((0.10, 0.14, 0.18, 0.24), (0.10, 0.14, 0.18, 0.24)), thumb=(0.30, 0.30), hem=0.0):
        show(self.objs(), True)
        self.root.matrix_world = M
        k = M.to_scale().x
        self.bow, self.lift = bow, lift
        P = self.P.copy()
        w = 1.0 - (1.0 - thin) * (0.55 + 0.45 * np.sin(5.0 * P[..., 2] + 3 * np.arctan2(P[..., 1], P[..., 0])) ** 2)     # washed away in runnels
        P[..., 0], P[..., 1] = P[..., 0] * w, P[..., 1] * w
        low_ = np.clip((1.0 - P[..., 2]) / 1.0, 0, 1) ** 1.3
        P[..., 0] += sway * 0.10 * low_ * math.sin(2.2 * t + 0.0) + 0.012 * low_ * np.sin(1.6 * t + 4 * P[..., 2])
        P[..., 1] += hem * low_
        i = int(np.searchsorted(self.z, WA))
        c, s_ = C(twist), S(twist)
        for j in range(self.nz):
            if self.z[j] <= WA - 0.25:
                continue
            u = float(sm((self.z[j] - WA + 0.25) / 0.45))
            a = twist * u
            x, y = P[j, :, 0].copy(), P[j, :, 1].copy()
            P[j, :, 0], P[j, :, 1] = x * C(a) - y * S(a), x * S(a) + y * C(a)
            if self.z[j] > WA:
                p, b = self.frame(float(self.z[j]))
                y = P[j, :, 1].copy()
                P[j, :, 1], P[j, :, 2] = p.y + y * C(b), p.z + y * S(b)
        self.b.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.b.data.update()
        R_ = lambda z: tr(self.frame(z)[0]) @ rot(self.frame(z)[1], 4, "X") @ rot(twist, 4, "Z")    # noqa: E731
        self.sash.matrix_local = R_(1.445) @ tr((0, -0.128 * thin, 0))
        Mn = R_(NK)
        self.neck.matrix_local = Mn @ tr((0, 0.014, 0.170 * HS - 0.030)) @ Matrix.Scale(HS, 4)
        f = dict(yaw=0.0, nod=0.0, tilt=0.0, lids=0.80, jaw=0.0, smile=0.30, gaze=(0, 0))
        f.update(face or {})
        self.h.set(**f)
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.004))
        for i, sd in enumerate((-1, 1)):                        # 0 = her right hand (her own -X)
            sh = M @ (R_(1.585) @ V3((sd * 0.158, 0.004, 0.0)))
            H_ = hands[i]
            if H_ is None:
                H_ = _hold(M, k, V3((sd * 0.285, -0.04 + 0.02 * S(1.3 * t + i), 0.86)), V3((sd * 0.02, -0.10, -1.0)), V3((-sd, 0.05, 0.0)))
            wr = H_.translation
            L1, L2 = 0.400 * k, 0.390 * k
            back = wr - H_.to_3x3() @ V3((0, 0, 0.030 * k))
            el, end = GN.Drop._bend(sh, back, L1, L2, M.to_3x3() @ V3(hint[i]))
            if (end - back).length > 1e-4:                      # out of reach: the hand comes with the arm
                if DBG and (end - back).length > 0.012:
                    print(f"REACH {'rl'[i]} {(end - back).length:.3f}", tuple(round(q, 2) for q in wr))
                H_ = tr(end - back) @ H_
                back = end
            h = self.hand[i]
            h.set(curls[i], thumb[i])
            h.place(H_ @ Matrix.Scale(k, 4))
            w_ = H_ @ V3((0, 0, -0.012 * k))
            q = k * (0.55 + 0.45 * thin)
            fo = H_ @ V3((0, 0, -0.10 * k))
            self.arm[i].set([sh, sh.lerp(el, 0.45), el + (el - (sh + back) / 2).normalized() * 0.022 * k, el.lerp(fo, 0.55), fo, w_], [v * q for v in (0.052, 0.050, 0.046, 0.043, 0.0415, 0.042, 0.040, 0.036, 0.031, 0.0275)])
            d = (el - sh).normalized()
            self.puf[i].matrix_world = tr(sh + d * 0.030 * k) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((0.076 * q, 0.072 * q, 0.092 * q, 1))
            u = (w_ - fo).normalized()
            self.cuf[i].matrix_world = tr(fo.lerp(w_, 0.35)) @ (u.to_track_quat("Y", "Z").to_matrix().to_4x4()) @ Matrix.Diagonal((0.0345 * q, 0.0345 * q, 0.0345 * q, 1))
        return M


def _calm(v):
    """Rounder, smoother, a wider mouth: a face that has been washed very often."""
    for s in (-1, 1):
        v = SO.bump(v, (s * 0.046, -0.062, -0.026), (s * 0.0040, -0.0040, 0.0010), 0.030)
        v = SO.bump(v, (s * 0.024, -0.080, -0.046), (s * 0.0035, 0.0000, 0.0020), 0.012)
    v = SO.bump(v, (0, -0.092, -0.018), (0, 0.0045, 0.0010), 0.013)
    return v


def _hold(M, k, p, f, n):
    """A hand in the world: at p of the figure (its own metres), fingers along f, palm to n."""
    q = B.grip(V3((0, 0, 0)), M.to_3x3().normalized() @ V3(f), M.to_3x3().normalized() @ V3(n))
    return tr(M @ V3(p)) @ q.to_3x3().to_4x4()


def world(p, f, n):
    """A hand in the world, given in the world."""
    return tr(p) @ B.grip(V3((0, 0, 0)), V3(f), V3(n)).to_3x3().to_4x4()


# ---------------------------------------------------------------- we
def _cheeks(h, n, seed):
    """Places for freckles: on the cheeks and across the nose."""
    q = np.random.default_rng(seed)
    L = []
    while len(L) < n:
        a, e = q.normal() * 0.46, -0.36 + 0.095 * q.normal()
        if abs(a) > 0.95 or not -0.56 < e < -0.16:
            continue
        d = V3((S(a) * C(e), -C(a) * C(e), S(e)))
        p, nn, _, _ = h.tree.ray_cast(V3(RU.SKULL) + d * 0.4, -d)
        if p is None or (abs(p.x) < 0.026 and p.z < -0.036) or any((p - w[0]).length < 0.0062 for w in L):
            continue
        if any((p - V3((s * 0.030, -0.076, 0.006))).length < 0.0185 for s in (-1, 1)):
            continue
        L.append((p, nn if nn.dot(d) > 0 else -nn))
    return L


class Freckles:
    """The ones he was born with, from his right cheek to his left: set(k): the first k are there. jam: raspberry ones, set(k, order)."""

    def __init__(self, m, p, n=30, seed=2, jam=False):
        self.L = []
        C_ = _cheeks(p.h, n, seed)
        if jam:                                                 # none on the tip of the nose: he is no clown
            C_ = []
            for s in (-1, 1):
                for a, e in ((0.33, -0.33), (0.47, -0.42), (0.52, -0.27), (0.64, -0.36), (0.40, -0.52), (0.60, -0.50), (0.76, -0.45)):
                    a, e = s * a + 0.03 * S(9 * a + s), e + 0.02 * C(17 * a * s)
                    d = V3((S(a) * C(e), -C(a) * C(e), S(e)))
                    q, nn, _, _ = p.h.tree.ray_cast(V3(RU.SKULL) + d * 0.4, -d)
                    if q is not None:
                        C_.append((q, nn if nn.dot(d) > 0 else -nn))
        for i, (at, nn) in enumerate(sorted(C_, key=lambda q: q[0].x)):
            if jam:
                o = splat(f"sv_rf{i}", m["sv_jam"], 0.0044 + 0.0009 * S(7 * i), 40 + i, 0.26, 0, 0)
            else:
                o = lathe(f"sv_fr{i}", [(0.0001, 0.0005), (0.0014, 0.0004), (0.0021, 0.0001), (0.0023, -0.0006)], m["sv_frk"], None, (0, 0, 0), 12, False)
            o.parent = p.h.head
            self.L.append((o, onto(at + nn * 0.0004, nn, 1.3 * i), 1.0 if jam else 0.75 + 0.45 * abs(S(3.1 * i))))
        self.set(n)

    def set(self, k=99.0, order=None):
        for i, (o, M, s) in enumerate(self.L):
            u = min(1.0, max(0.0, k - (order.index(i) if order else i)))
            show([o], u > 0.02)
            o.matrix_basis = M @ Matrix.Scale(max(1e-3, s * u * (1 + 0.5 * S(PI * u))), 4)

    def objs(self):
        return [o for o, _, _ in self.L]

    def at(self, i):
        """Where one of them is in the world, and which way the skin looks there."""
        M = self.L[i][0].parent.matrix_world @ self.L[i][1]
        return M.translation, (M.to_3x3() @ V3((0, 0, 1))).normalized()


def me_(m):
    """Me: eleven, freckles like my brother's, an orange striped jumper."""
    p = SK._kid(m, "ewa", 0.90, "3", "bz_hair", "boy", "sv_knit", False)
    VI._dress(p, m, "sv_knit", SK.JUMP, "sv_knitd", 0.0, 0.0, 1.0)
    lathe("ewa_nb", [(0.060, 1.296), (0.070, 1.300), (0.074, 1.322), (0.070, 1.336), (0.062, 1.338)], m["sv_knitd"], p.g.root, (0, 0.002, 0), 48, False)
    p.fr = Freckles(m, p, 30, 5)
    return p


def bro_(m):
    """My brother: five, striped pyjamas. .fr his freckles, .rf the new ones."""
    real = VI.VA.Head
    VI.VA.Head = lambda nm, mm, par, hr, st, iris, cu: real(nm, mm, par, hr, "boy", iris, False)
    try:
        p = VI._kid(m, "tik", 0.72, "bz_sk3", "bz_hd3", "bz_nl", "bz_grn", "bz_hair", "sv_pyj", "sv_pyjd", "sv_pyj", False)
    finally:
        VI.VA.Head = real
    VI._dress(p, m, "sv_pyj", BC.PYJ, "sv_pyjd", 0.0, 0.0, 1.08)
    lathe("tik_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["sv_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball("tik_bt", 0.0085, m["bz_boot"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    p.fr, p.rf = Freckles(m, p, 34, 2), Freckles(m, p, 15, 9, True)
    return p


def mom_(m):
    f = dict(m, ti_sk=m["bz_sk3"], ti_hd=m["bz_hd3"], ti_nl=m["bz_nl"])
    return TG._mama(f, "sv_coat", "bz_hair")


def dad_(m):
    """Dad: he hates doing dishes."""
    p = BA.man(m, "pap95", 1.00, (0.470, 0.280, 0.200), "sv_shirt", "bz_jean", "bz_hair", "deacon", (((0.044, -0.056, -0.034), (0.0050, -0.0030, 0.0010), 0.030), ((-0.044, -0.056, -0.034), (-0.0050, -0.0030, 0.0010), 0.030)), 5)
    BA.nohat(p)
    TG.manhair(p, m, "bz_hair", 4, 1)
    return p


def sleeve(m, name, s, bro=False):
    """My arm from my side."""
    import wadi as WD
    k = m["sv_pyj" if bro else "sv_knit"]
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd3"], nnail=m["bz_nl"], pyj=k, pyja=k, band_=m["sv_pyjd" if bro else "sv_knitd"]), s)


class Mess:
    """Everything we threw. set(k): k of them have landed."""

    def __init__(self, m):
        q = np.random.default_rng(21)
        self.L = []
        ks = ("sv_jam", "sv_must", "sv_choc", "sv_jam", "sv_jam", "sv_must")
        for i in range(46):
            w = i % 5
            if w == 0:
                p, n = (q.uniform(-1.9, 1.9), q.uniform(-1.9, 1.0), 0.003), (0, 0, 1)
            elif w == 1:
                p, n = (q.uniform(-0.38, 0.60), YB - 0.004, q.uniform(1.15, 2.3)), (0, -1, 0)
            elif w == 2:
                p, n = (X1 - 0.004, q.uniform(0.1, 1.6), q.uniform(1.15, 2.2)), (-1, 0, 0)
            elif w == 3:
                p, n = (q.uniform(X0 + 0.1, 0.2), 1.139 - 0.003, q.uniform(0.2, 0.8)), (0, -1, 0)
            else:
                p, n = (X0 + 0.004, q.uniform(0.15, 1.1), q.uniform(1.15, 2.2)), (1, 0, 0)
            o = splat(f"sv_ms{i}", m[ks[int(q.integers(6))]], q.uniform(0.045, 0.105), 100 + i, q.uniform(0.09, 0.16), int(q.integers(5, 10)), int(q.integers(3, 9)))
            self.L.append((o, p, n, q.uniform(0, 6)))
        self.set(0)

    def objs(self):
        return [q[0] for q in self.L]

    def set(self, k=0.0):
        for i, (o, p, n, a) in enumerate(self.L):
            u = min(1.0, max(0.0, k - i))
            show([o], u > 0.02)
            o.matrix_world = onto(p, n, a, u * (1 + 0.35 * S(PI * u))) if u > 0.02 else FAR


class Dirt:
    """What has landed on me: jumper and cheeks. set(k)."""

    def __init__(self, m, p, tab, seed=3):
        self.L = []
        for i, (a, z, r, key) in enumerate(((-0.30, 1.14, 0.034, "sv_jam"), (0.42, 1.02, 0.028, "sv_must"), (-0.62, 0.92, 0.030, "sv_choc"), (0.18, 0.86, 0.036, "sv_jam"), (0.75, 1.18, 0.022, "sv_choc"))):
            q = V3([float(c) for c in VI._round(tab, a, z)])
            n = V3((S(a), -C(a), 0.0))
            o = splat(f"{p.nm}_dirt{i}", m[key], r, seed + i, 0.12, 7, 4)
            o.parent = p.g.root
            self.L.append((o, onto(q + n * 0.004, n, 1.7 * i)))
        ck = sorted(_cheeks(p.h, 30, seed + 40), key=lambda q: q[0].z)
        for i, (at, nn) in enumerate((ck[4], ck[9])):
            o = splat(f"{p.nm}_dirtc{i}", m[("sv_jam", "sv_must")[i]], 0.0085, seed + 20 + i, 0.20, 0, 2)
            o.parent = p.h.head
            self.L.append((o, onto(at + nn * 0.0006, nn, 2.0 * i)))
        self.set(0)

    def objs(self):
        return [o for o, _ in self.L]

    def set(self, k=0.0):
        for i, (o, M) in enumerate(self.L):
            u = min(1.0, max(0.0, k - i))
            show([o], u > 0.02)
            o.matrix_basis = M @ Matrix.Scale(max(1e-3, u), 4)


class Lines:
    """Mustard: a line that is being drawn. set(P points, k 0..1)."""

    def __init__(self, m, name, key="sv_must", r=0.0065):
        self.name, self.m, self.r, self.o = name, m[key], r, VI.Tube(name, m[key], 150, 12)

    def set(self, P=None, k=1.0):
        if P is None or k < 0.01:
            return self.o.set()
        P = np.asarray(P, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        u = np.linspace(0, d[-1] * k, 150)
        Q_ = np.stack([np.interp(u, d, P[:, i]) for i in range(3)], 1)
        bez = D.bez
        D.bez = lambda L, n: L                                  # it goes through every point
        try:
            self.o.set([V3(p) for p in Q_], [self.r * 0.3, self.r, self.r * 1.1, self.r, self.r * 1.15, self.r, self.r * 0.5])
        finally:
            D.bez = bez


class Lens:
    """Foam wiped over the glass we look through. set(cam matrix, k 0..1, lens)."""

    def __init__(self, m):
        mt = self.mt = bpy.data.materials.new("sv_lens")
        mt.use_nodes = True
        nt, p = _tree(mt)
        N, L = nt.nodes.new, nt.links.new
        f, self.va = _mask(nt, "uv", "X", 1, 0.02, 0.10)
        tc, vo, mr, bu = N("ShaderNodeTexCoord"), N("ShaderNodeTexVoronoi"), N("ShaderNodeMapRange"), N("ShaderNodeBump")
        L(tc.outputs["UV"], vo.inputs["Vector"])
        vo.inputs["Scale"].default_value = 26.0
        L(vo.outputs["Distance"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 0.7, 1.0, 0.72
        L(vo.outputs["Distance"], bu.inputs["Height"])
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.6, 0.004
        L(bu.outputs[0], p.inputs["Normal"])
        L(f, p.inputs["Alpha"])
        p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.80, 0.84, 0.86, 1), 0.5
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.70, 0.80, 0.88, 1), 0.50
        u = np.linspace(0, 1, 2)
        self.o = BL.sheet("sv_lensp", [[(-0.5, -0.9, 0), (0.5, -0.9, 0)], [(-0.5, 0.9, 0), (0.5, 0.9, 0)]], [[(0, 0), (1, 0)], [(0, 1.8), (1, 1.8)]], mt, None)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.set()

    def set(self, cam=None, k=0.0, lens=30.0):
        on = cam is not None and k > 0.001
        show([self.o], on)
        if not on:
            self.o.matrix_world = FAR
            return
        w = 0.06 * 20.25 / lens * 1.12
        self.o.matrix_world = cam @ tr((0, 0, -0.06)) @ Matrix.Scale(w, 4)
        self.va.default_value = 1.12 - 1.26 * k

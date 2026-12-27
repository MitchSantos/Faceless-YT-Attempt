"""EP98: the last bus of a city line, forty years old, and everybody who ever fell asleep on it.
The bus stands along y: its front looks down -y (y = -6.2), its door is on the pavement side (-x). Road z 0, floor of the bus z FL. Thirteen rows of two and two. Metres.
Red belongs to the bell button and the light it switches on. Amber is warm and sleepy; blue is cold and awake."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import salar as SA
import skogs as SK
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI

fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
tr, rot = Matrix.Translation, Matrix.Rotation
PI, S, C = math.pi, math.sin, math.cos
FAR = tr((0, 0, -300))
HX, FL, YF, YR = 1.24, 0.62, -6.20, 6.10                        # half the width, the floor, front, rear
D0, D1 = -5.50, -4.40                                           # the door
ROW0, PITCH, ROWS = -3.42, 0.76, 13
SX = (-0.97, -0.52, 0.52, 0.97)                                 # the four places of a row; 0 and 3 are at the windows
ZT = 0.46                                                       # top of a cushion over the floor
W0, W1, WW = FL + 0.80, FL + 1.66, 0.62                         # a window: lower edge, upper edge, width
SPOT = V3((0, -0.13, FL + 1.24))                                # where a forehead leans, counted from the middle of the seat
MY = (3, 0)                                                     # my place: row, seat
BTN = V3((-HX + 0.052, ROW0 + 3 * PITCH - 0.51, FL + 1.38))     # the one bell button: on the pillar before my window
DRV = V3((0.62, -4.98, FL))                                     # where the driver sits
WHEEL = tr((0.62, -5.56, FL + 0.78)) @ rot(0.62, 4, "X")
SIGN = V3((0.12, -4.55, FL + 1.86))                             # over the driver, facing the passengers
STOP = V3((-2.55, -6.75, 0.14))                                 # the pole of the bus stop
KERB, WALK = -1.75, 0.14                                        # where the pavement begins, how high it is
HOUSE = -5.60                                                   # the fronts on our side


def rowy(i):
    return ROW0 + PITCH * i


def seat(i, j):
    """Middle of a cushion, on top."""
    return V3((SX[j], rowy(i), FL + ZT))


# ---------------------------------------------------------------- materials
def _nt(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


def _math(N, L, op, a, b=None, c=None):
    q = N("Math")
    q.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            q.inputs[i].default_value = v
        else:
            L(v, q.inputs[i])
    return q.outputs[0]


def fogmat(m):
    """Breath on a window. The pane is a quad whose own origin is the spot where a forehead leans. Object numbers: spot (radius), fog (how much), puls (0..1 breath in the spot).
    From outside it glows amber, from inside it is night blue and the street lamps slide over it (m["_drive"], m["_fogin"], m["_fogout"], m["_fogl"])."""
    mt, nt, N, L = _nt("om_fog")
    out = nt.nodes["Material Output"]
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    tc, sx, no, n2 = N("TexCoord"), N("SeparateXYZ"), N("TexNoise"), N("TexNoise")
    L(tc.outputs["Object"], sx.inputs[0]), L(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 16.0, 4
    mp = N("Mapping")
    mp.inputs["Scale"].default_value = (1, 34, 1.1)
    L(tc.outputs["Object"], mp.inputs[0]), L(mp.outputs[0], n2.inputs["Vector"])
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 1.0, 2
    at = {}
    for k in ("spot", "fog", "puls"):
        a = N("Attribute")
        a.attribute_type, a.attribute_name = "OBJECT", k
        at[k] = a.outputs["Fac"]
    y, z = sx.outputs["Y"], sx.outputs["Z"]
    d = _math(N, L, "SQRT", _math(N, L, "ADD", _math(N, L, "MULTIPLY", y, y), _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", z, z), 0.80)))
    d = _math(N, L, "MULTIPLY_ADD", _math(N, L, "SUBTRACT", no.outputs["Fac"], 0.5), 0.026, d)
    ho = N("MapRange")
    ho.interpolation_type = "SMOOTHSTEP"
    L(d, ho.inputs["Value"]), L(_math(N, L, "SUBTRACT", at["spot"], 0.013), ho.inputs["From Min"]), L(_math(N, L, "ADD", at["spot"], 0.019), ho.inputs["From Max"])
    hole = ho.outputs[0]                                        # 0 in the clear spot
    dr = N("MapRange")                                          # drops have run down from it
    dr.interpolation_type = "SMOOTHSTEP"
    dr.inputs["From Min"].default_value, dr.inputs["From Max"].default_value = 0.635, 0.70
    L(n2.outputs["Fac"], dr.inputs["Value"])
    lo = N("MapRange")
    lo.inputs["From Min"].default_value, lo.inputs["From Max"].default_value = 0.02, -0.10
    L(z, lo.inputs["Value"])
    run = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", dr.outputs[0], lo.outputs[0]), 0.62)
    al = _math(N, L, "MULTIPLY", hole, _math(N, L, "SUBTRACT", 1.0, run))
    pu = _math(N, L, "MULTIPLY", _math(N, L, "SUBTRACT", 1.0, hole), _math(N, L, "MULTIPLY", at["puls"], _math(N, L, "MULTIPLY_ADD", no.outputs["Fac"], 0.5, 0.45)))
    al = _math(N, L, "MULTIPLY", _math(N, L, "ADD", al, pu), at["fog"])
    # what it looks like from either side
    g, px = N("NewGeometry"), N("SeparateXYZ")
    L(g.outputs["Position"], px.inputs[0])
    dv = N("Value")
    dv.outputs[0].default_value = 0.0
    m["_drive"] = dv.outputs[0]
    u = _math(N, L, "PINGPONG", _math(N, L, "MULTIPLY_ADD", px.outputs["Y"], 1.0, dv.outputs[0]), 4.5)
    gl = N("MapRange")
    gl.interpolation_type = "SMOOTHSTEP"
    gl.inputs["From Min"].default_value, gl.inputs["From Max"].default_value = 1.15, 0.0
    L(u, gl.inputs["Value"])
    up = N("MapRange")
    up.inputs["From Min"].default_value, up.inputs["From Max"].default_value, up.inputs["To Min"].default_value = FL + 0.8, FL + 1.75, 0.25
    L(px.outputs["Z"], up.inputs["Value"])
    lamp = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", gl.outputs[0], gl.outputs[0]), up.outputs[0])
    ein, eout, el, df, tl, a1, a2, a3, mx, tp, m2 = N("Emission"), N("Emission"), N("Emission"), N("BsdfDiffuse"), N("BsdfTranslucent"), N("AddShader"), N("AddShader"), N("AddShader"), N("MixShader"), N("BsdfTransparent"), N("MixShader")
    ein.inputs[0].default_value, eout.inputs[0].default_value, el.inputs[0].default_value = (0.115, 0.200, 0.360, 1), (1.0, 0.50, 0.150, 1), (0.62, 0.74, 1.0, 1)
    ein.inputs[1].default_value, eout.inputs[1].default_value = 0.30, 0.62
    m["_fogin"], m["_fogout"] = ein.inputs[1], eout.inputs[1]
    vl = N("Value")
    vl.outputs[0].default_value = 0.0
    m["_fogl"] = vl.outputs[0]
    L(_math(N, L, "MULTIPLY", lamp, vl.outputs[0]), el.inputs[1])
    df.inputs[0].default_value = tl.inputs[0].default_value = (0.105, 0.130, 0.180, 1)
    mxd = N("MixShader")
    mxd.inputs[0].default_value = 0.5
    L(df.outputs[0], mxd.inputs[1]), L(tl.outputs[0], mxd.inputs[2])
    L(ein.outputs[0], a1.inputs[0]), L(el.outputs[0], a1.inputs[1])
    L(g.outputs["Backfacing"], mx.inputs[0]), L(eout.outputs[0], mx.inputs[1]), L(a1.outputs[0], mx.inputs[2])      # the front of the quad looks out into the street
    L(mx.outputs[0], a2.inputs[0]), L(mxd.outputs[0], a2.inputs[1])
    L(al, m2.inputs[0]), L(tp.outputs[0], m2.inputs[1]), L(a2.outputs[0], m2.inputs[2]), L(m2.outputs[0], out.inputs[0])
    del a3
    return mt


_GHOST = {}


def ghost(mt):
    """The same material, but it can go: object numbers gone (0..1) and lvl (everything above this height, in metres of the world, is not there yet)."""
    if mt is None:
        return None
    if mt.name in _GHOST and _GHOST[mt.name].name in bpy.data.materials:
        return _GHOST[mt.name]
    q = mt.copy()
    q.name = mt.name + "_gh"
    nt = q.node_tree
    N, L = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs[0].links[0].from_socket
    a, b, g, sx, tp, mx = N("Attribute"), N("Attribute"), N("NewGeometry"), N("SeparateXYZ"), N("BsdfTransparent"), N("MixShader")
    a.attribute_type = b.attribute_type = "OBJECT"
    a.attribute_name, b.attribute_name = "gone", "lvl"
    L(g.outputs["Position"], sx.inputs[0])
    no = N("TexNoise")
    no.inputs["Scale"].default_value = 26.0
    L(g.outputs["Position"], no.inputs["Vector"])
    h = _math(N, L, "MULTIPLY_ADD", _math(N, L, "SUBTRACT", no.outputs["Fac"], 0.5), 0.10, sx.outputs["Z"])
    mr = N("MapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    L(h, mr.inputs["Value"]), L(_math(N, L, "SUBTRACT", b.outputs["Fac"], 0.05), mr.inputs["From Min"]), L(_math(N, L, "ADD", b.outputs["Fac"], 0.05), mr.inputs["From Max"])
    f = _math(N, L, "MAXIMUM", a.outputs["Fac"], mr.outputs[0])
    L(f, mx.inputs[0]), L(src, mx.inputs[1]), L(tp.outputs[0], mx.inputs[2]), L(mx.outputs[0], out.inputs[0])
    _GHOST[mt.name] = q
    return q


def ghosted(obs):
    """These things can fade from now on."""
    for o in obs:
        if o.type not in ("MESH", "CURVE"):
            continue
        for i in range(len(o.data.materials)):
            o.data.materials[i] = ghost(o.data.materials[i])
        o["gone"], o["lvl"] = 0.0, 99.0
    return obs


def fade(obs, gone=0.0, lvl=99.0):
    for o in obs:
        if o.get("gone") != gone or o.get("lvl") != lvl:
            o["gone"], o["lvl"] = float(gone), float(lvl)
            o.update_tag()


def mats():
    m = BC.mats()
    for k, v in MC.mats().items():
        m.setdefault(k, v)
    MC.city_mats(m)
    n, g = D.mat, Q.gloss
    # the bus
    m["om_cream"] = g(n("om_cream", (0.500, 0.440, 0.310), 0.42, (0.440, 0.385, 0.270), 2.2, 0.05), 0.36, 0.45)
    m["om_teal"] = g(n("om_teal", (0.018, 0.105, 0.120), 0.40, (0.014, 0.084, 0.098), 2.6, 0.05), 0.34, 0.45)
    m["om_rub"] = n("om_rub", (0.012, 0.012, 0.014), 0.7)
    m["om_steel"] = BI._metal(n("om_steel", (0.480, 0.470, 0.440), 0.34, (0.380, 0.370, 0.350), 20, 0.1), 1.0)
    m["om_wall"] = n("om_wall", (0.480, 0.390, 0.250), 0.55, (0.430, 0.345, 0.220), 5.0, 0.05)
    m["om_ceil"] = n("om_ceil", (0.560, 0.500, 0.380), 0.7, (0.500, 0.440, 0.330), 3.0, 0.05)
    m["om_floor"] = VD.stripes("om_floor", ((0.060, 0.050, 0.044), (0.042, 0.036, 0.032)), 0.060, "X", 0.5, 0.0)
    m["om_seat"] = moquette("om_seat")
    m["om_shell"] = n("om_shell", (0.030, 0.105, 0.115), 0.5, (0.024, 0.086, 0.096), 7, 0.08)
    m["om_pole"] = g(n("om_pole", (0.560, 0.330, 0.060), 0.35, (0.480, 0.275, 0.048), 12, 0.05), 0.30, 0.45)
    m["om_strap"] = n("om_strap", (0.085, 0.048, 0.026), 0.6, (0.060, 0.034, 0.018), 30, 0.2)
    m["om_hand"] = n("om_hand", (0.500, 0.440, 0.330), 0.4)
    m["om_dark"] = n("om_dark", (0.010, 0.010, 0.012), 0.9)
    m["om_dash"] = n("om_dash", (0.024, 0.026, 0.030), 0.55, (0.018, 0.020, 0.023), 14, 0.2)
    m["om_plate"] = n("om_plate", (0.560, 0.500, 0.360), 0.5, (0.520, 0.460, 0.330), 6, 0.05)
    m["om_ink"] = n("om_ink", (0.018, 0.030, 0.050), 0.6)
    m["om_bulb"], q = V.emit("om_bulb", (1.0, 0.62, 0.26), 3.0)
    m["_bulb"] = q.inputs["Emission Strength"]
    m["om_led"], q = V.emit("om_led", (1.0, 0.52, 0.10), 3.0)
    m["_led"] = q.inputs["Emission Strength"]
    m["om_dial"], q = V.emit("om_dial", (1.0, 0.60, 0.22), 0.5)
    m["om_heat"], q = V.emit("om_heat", (1.0, 0.36, 0.06), 0.8)
    m["_heat"] = q.inputs["Emission Strength"]
    m["om_red"], q = V.emit("om_red", (0.86, 0.010, 0.008), 0.05)
    q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.560, 0.012, 0.010, 1), 0.30
    m["_red"] = q.inputs["Emission Strength"]
    m["om_redl"], q = V.emit("om_redl", (1.0, 0.030, 0.018), 0.0)
    q.inputs["Base Color"].default_value = (0.110, 0.012, 0.010, 1)
    m["_redl"] = q.inputs["Emission Strength"]
    m["om_dust"] = dustmat(m)
    m["om_head"], q = V.emit("om_head", (1.0, 0.88, 0.66), 0.0)
    m["_head"] = q.inputs["Emission Strength"]
    m["om_glass"], m["_glass"] = Q.pane("om_glass", 0.04)
    m["om_fog"] = fogmat(m)
    m["om_tyre"], m["om_rim"] = n("om_tyre", (0.014, 0.014, 0.015), 0.85, (0.022, 0.022, 0.023), 30, 0.2), m["om_steel"]
    # the street
    m["om_road"] = K.wet(n("om_road", (0.050, 0.054, 0.062), 0.75, (0.034, 0.037, 0.044), 5.0, 0.4), 0.10, 0.62, 0.7)
    m["om_walk"] = BZ.blocks("om_walk", (0.200, 0.200, 0.205), (0.150, 0.150, 0.156), (0.060, 0.060, 0.064), 0.70, 0.70, 0.3, True, 0.012, 0.8)
    m["om_kerb"] = n("om_kerb", (0.230, 0.230, 0.235), 0.85, (0.160, 0.160, 0.165), 9, 0.3)
    m["om_snow"] = n("om_snow", (0.560, 0.610, 0.720), 0.85, (0.500, 0.560, 0.680), 3.0, 0.30)
    m["om_print"] = n("om_print", (0.170, 0.215, 0.330), 0.95, (0.140, 0.180, 0.290), 22, 0.3)
    m["om_flake"] = n("om_flake", (0.800, 0.840, 0.900), 0.9)
    m["ri_flake"] = m["om_flake"]
    for k, c, e in (("om_flake", (0.52, 0.64, 0.90), 0.30), ("mbr0", (0.10, 0.15, 0.30), 0.075), ("mbr1", (0.10, 0.16, 0.30), 0.085), ("mbr2", (0.11, 0.15, 0.30), 0.065), ("mstone", (0.12, 0.17, 0.30), 0.10), ("mstone2", (0.12, 0.17, 0.30), 0.10), ("mcorn", (0.12, 0.17, 0.30), 0.10), ("mframe", (0.12, 0.17, 0.30), 0.10)):
        if k in m:                                              # a night in town is never quite black
            for q in m[k].node_tree.nodes:
                if q.type == "BSDF_PRINCIPLED":
                    q.inputs["Emission Color"].default_value, q.inputs["Emission Strength"].default_value = (*c, 1), e
    m["_win"].inputs["Emission Strength"].default_value = 1.15
    m["om_lamp"], q = V.emit("om_lamp", (0.74, 0.85, 1.0), 6.0)
    m["_lamp"] = q.inputs["Emission Strength"]
    m["om_sgn"] = n("om_sgn", (0.480, 0.500, 0.500), 0.5)
    # the people
    m["om_blue"], m["om_blued"] = n("om_blue", (0.040, 0.125, 0.330), 0.95, (0.030, 0.100, 0.275), 230, 0.3), n("om_blued", (0.024, 0.076, 0.215), 0.95, (0.018, 0.060, 0.175), 230, 0.3)
    m["om_muff"] = n("om_muff", (0.300, 0.470, 0.660), 1.0, (0.240, 0.390, 0.570), 60, 0.4)
    m["om_navy"], m["om_navyd"] = n("om_navy", (0.024, 0.036, 0.070), 0.95, (0.018, 0.028, 0.056), 220, 0.3), n("om_navyd", (0.012, 0.018, 0.038), 0.9)
    m["om_brass"] = BI._metal(n("om_brass", (0.700, 0.460, 0.160), 0.28), 1.0)
    for k, a in dict(camel=(0.330, 0.210, 0.105), must=(0.420, 0.250, 0.040), plum=(0.120, 0.050, 0.125), sage=(0.125, 0.170, 0.120), choc=(0.075, 0.042, 0.026), slate=(0.090, 0.115, 0.150), lilac=(0.300, 0.240, 0.400), petrol=(0.020, 0.115, 0.130), stone=(0.300, 0.290, 0.265)).items():
        m["om_" + k] = n("om_" + k, a, 0.95, tuple(q * 0.78 for q in a), 220, 0.35)
    m["om_leath"] = n("om_leath", (0.095, 0.052, 0.028), 0.5, (0.070, 0.038, 0.020), 26, 0.2)
    m["om_ivory"] = n("om_ivory", (0.520, 0.480, 0.400), 0.45)
    m["om_tin"] = BI._metal(n("om_tin", (0.420, 0.500, 0.560), 0.42, (0.350, 0.430, 0.490), 22, 0.1), 0.35)
    m["ti_oat"] = m["om_ivory"]
    return m


def moquette(name, a=(0.022, 0.098, 0.108), b=(0.016, 0.074, 0.084), c=(0.420, 0.235, 0.045), w=0.034):
    """What seats of buses are covered with: short thick wool, rows of small dashes, every second row shifted."""
    mt, nt, N, L = _nt(name)
    p = nt.nodes["Principled BSDF"]
    tc, sx, no = N("TexCoord"), N("SeparateXYZ"), N("TexNoise")
    L(tc.outputs["Object"], sx.inputs[0]), L(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 420.0, 3
    u, v = _math(N, L, "DIVIDE", sx.outputs["X"], w), _math(N, L, "DIVIDE", sx.outputs["Y"], w * 1.25)
    row = _math(N, L, "FLOOR", u)
    fu = _math(N, L, "FRACT", _math(N, L, "ADD", u, 100.0))
    fv = _math(N, L, "FRACT", _math(N, L, "ADD", _math(N, L, "MULTIPLY_ADD", row, 0.5, 100.0), v))
    k = _math(N, L, "MULTIPLY", _math(N, L, "LESS_THAN", _math(N, L, "ABSOLUTE", _math(N, L, "SUBTRACT", fu, 0.5)), 0.13), _math(N, L, "LESS_THAN", _math(N, L, "ABSOLUTE", _math(N, L, "SUBTRACT", fv, 0.5)), 0.27))
    m1, m2, bu = N("MixRGB"), N("MixRGB"), N("Bump")
    m1.inputs[1].default_value, m1.inputs[2].default_value, m2.inputs[2].default_value = (*a, 1), (*b, 1), (*c, 1)
    L(no.outputs["Fac"], m1.inputs[0]), L(m1.outputs[0], m2.inputs[1]), L(k, m2.inputs[0]), L(m2.outputs[0], p.inputs["Base Color"])
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.35, 0.002
    L(no.outputs["Fac"], bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.95
    p.inputs["Sheen Weight"].default_value = 0.35
    return mt


def dustmat(m):
    """Forty years of dust on a small round button: grey felt, thinner where the number wipe says a finger was."""
    mt, nt, N, L = _nt("om_dust")
    p, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.300, 0.270, 0.230, 1), 1.0
    tc, sx, no, a, tp, mx = N("TexCoord"), N("SeparateXYZ"), N("TexNoise"), N("Attribute"), N("BsdfTransparent"), N("MixShader")
    L(tc.outputs["Object"], sx.inputs[0]), L(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 260.0, 5
    a.attribute_type, a.attribute_name = "OBJECT", "wipe"
    d = _math(N, L, "SQRT", _math(N, L, "ADD", _math(N, L, "MULTIPLY", sx.outputs["Y"], sx.outputs["Y"]), _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", sx.outputs["Z"], sx.outputs["Z"]), 0.55)))
    d = _math(N, L, "MULTIPLY_ADD", _math(N, L, "SUBTRACT", no.outputs["Fac"], 0.5), 0.0035, d)
    mr = N("MapRange")                                          # 1 outside the fingertip
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0075, 0.0100
    L(d, mr.inputs["Value"])
    keep = _math(N, L, "SUBTRACT", 1.0, _math(N, L, "MULTIPLY", a.outputs["Fac"], _math(N, L, "SUBTRACT", 1.0, mr.outputs[0])))
    al = _math(N, L, "MULTIPLY", keep, _math(N, L, "MULTIPLY_ADD", no.outputs["Fac"], 0.55, 0.42))
    L(al, mx.inputs[0]), L(tp.outputs[0], mx.inputs[1]), L(p.outputs[0], mx.inputs[2]), L(mx.outputs[0], out.inputs[0])
    return mt


# ---------------------------------------------------------------- the bus
def _rrect(x0, x1, z0, z1, r, n=8):
    P = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, PI / 2), (x0 + r, z0 + r, PI), (x1 - r, z0 + r, 1.5 * PI)):
        P += [(cx + r * C(a0 + PI / 2 * i / n), cz + r * S(a0 + PI / 2 * i / n)) for i in range(n + 1)]
    return P


def _side(name, outer, inner, th, m, par, x):
    """A plate in the plane x: the drawing is (y, z)."""
    o = A.flat(name, outer, inner, th, m, None)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.transform(tr((x, 0, 0)) @ rot(PI / 2, 4, "Z") @ rot(PI / 2, 4, "X"))
    q = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(q)
    q.parent = par
    return q


def _arc(y, r, z0, n=18):
    a0 = math.asin(max(-1.0, min(1.0, (z0 - 0.48) / r)))
    return [(y + r * C(a), 0.48 + r * S(a)) for a in np.linspace(a0, PI - a0, n)]


def pad(k, w=0.215, d=0.215, h=0.115, crown=0.026, deep=0.066):
    """A cushion as points and faces: k 1 somebody heavy sits on it, 0 nobody does, below 0 it has just let go."""
    n, V_, F = 44, [], []
    rows = [(0.90, 0.0), (0.985, 0.012), (1.0, 0.035), (1.0, h - 0.030), (0.985, h - 0.010), (0.955, h)] + [(r, h) for r in (0.90, 0.80, 0.68, 0.55, 0.42, 0.29, 0.16, 0.04)]
    for j, (r, z) in enumerate(rows):
        for i in range(n):
            a = 2 * PI * i / n
            c, s = C(a), S(a)
            q = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
            x, y = c * q * r * w, s * q * r * d
            zz = z
            if j >= 4:
                u = 1 - max(abs(x) / w, abs(y) / d) ** 2.6
                zz += crown * (1 - 1.10 * k) * u
                dent = 0.0
                for ax in (-0.075, 0.075):
                    dent = max(dent, math.exp(-((x - ax) / 0.066) ** 2) * float(np.interp(y, (-0.215, -0.16, 0.02, 0.12, 0.20), (0.55, 0.72, 1.0, 1.0, 0.25))))
                zz -= deep * max(-0.2, k) * dent * min(1, u * 2.2)
            V_.append((x, y, zz))
    for j in range(len(rows) - 1):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    F.append(tuple(range((len(rows) - 1) * n, len(rows) * n)))
    F.append(tuple(reversed(range(n))))
    return V_, F


LEV = np.linspace(-0.45, 1.0, 17)


class Seats:
    """Fifty-two places. set(k): one number for each (row * 4 + seat), 1 squashed flat .. 0 nobody .. below 0 springing."""

    def __init__(self, m, par):
        self.cu, self.ba = [], []
        for k in LEV:
            for L, kw in ((self.cu, {}), (self.ba, dict(d=0.300, h=0.075, crown=0.020, deep=0.030))):
                me = bpy.data.meshes.new("om_pad")
                me.from_pydata(*[q if i == 0 else q for i, q in enumerate((pad(k, **kw)[0], [], pad(k, **kw)[1]))])
                me.materials.append(m["om_seat"])
                for p in me.polygons:
                    p.use_smooth = True
                L.append(me)
        T_, B_ = [], []
        self.c, self.b = [], []
        for i in range(ROWS):
            for j in range(4):
                x, y = SX[j], rowy(i)
                for L, me, M in ((self.c, self.cu[-1], tr((x, y, FL + ZT - 0.115))), (self.b, self.ba[-1], tr((x, y + 0.262, FL + ZT + 0.335)) @ rot(PI / 2 - 0.14, 4, "X"))):
                    o = bpy.data.objects.new("om_pad", me)
                    bpy.context.scene.collection.objects.link(o)
                    o.parent, o.matrix_local = par, M
                    L.append(o)
                B_.append((tr((x, y + 0.330, FL + ZT + 0.330)) @ rot(-0.14, 4, "X"), (0.432, 0.026, 0.640)))
                B_.append((tr((x, y + 0.02, FL + ZT - 0.128)), (0.420, 0.450, 0.022)))
            for s in (-1, 1):
                x, y = s * 0.745, rowy(i)
                T_ += [[(x - s * 0.30, y - 0.16, FL), (x - s * 0.30, y - 0.16, FL + ZT - 0.14)], [(x - s * 0.30, y + 0.20, FL), (x - s * 0.30, y + 0.20, FL + ZT - 0.14)]]
                # the grab rail over the two backs
                q = [(s * 0.300, y + 0.345, FL + ZT + 0.30), (s * 0.300, y + 0.385, FL + ZT + 0.665), (s * 0.330, y + 0.390, FL + ZT + 0.705), (s * 1.150, y + 0.390, FL + ZT + 0.705)]
                T_.append([tuple(p) for p in SA.catmull([V3(p) for p in q], 26)])
        BZ.boxes("om_shells", B_, m["om_shell"], par)
        E.tubes("om_frames", T_, 0.0135, m["om_steel"], par, 9)
        self.k = [None] * (ROWS * 4)
        self.set()

    def set(self, k=1.0):
        K_ = [k] * (ROWS * 4) if isinstance(k, (int, float)) else k
        for i, v in enumerate(K_):
            j = int(np.argmin(np.abs(LEV - v)))
            if j != self.k[i]:
                self.k[i] = j
                self.c[i].data, self.b[i].data = self.cu[j], self.ba[j]
            z = 0.20 * max(0.0, -v)                             # it hops off its board
            if abs(self.c[i].location.z - (FL + ZT - 0.115 + z)) > 1e-6:
                self.c[i].location.z = FL + ZT - 0.115 + z


class Bus:
    """The whole vehicle. set(door 0 shut .. 1 open, sway, t); .seats, .panes, .button(...), .bell(on)."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("om_bus")
        arcs = [(-3.72, 0.60), (3.10, 0.60)]
        for s in (-1, 1):
            x = s * HX
            y0 = D1 if s < 0 else YF + 0.02
            low = [(y0, 0.30)]
            for y, q in arcs:
                low += [(a, max(0.30, b)) for a, b in reversed(_arc(y, q, 0.30))]
            low += [(YR, 0.30), (YR, 1.26), (y0, 1.26)]
            _side("om_low", low, [], 0.030, m["om_teal"], r, x)
            H0 = []
            for i in range(ROWS):
                c = rowy(i) + SPOT.y
                H0.append(_rrect(c - WW / 2, c + WW / 2, W0, W1, 0.085))
            if s > 0:
                H0.append(_rrect(-5.62, -4.52, W0 - 0.05, W1, 0.085))        # the driver's own window
            _side("om_up", [(y0, 1.26), (YR, 1.26), (YR, 2.66), (y0, 2.66)], H0, 0.030, m["om_cream"], r, x)
            _side("om_trim", [(y0, 1.232), (YR, 1.232), (YR, 1.286), (y0, 1.286)], [], 0.044, m["om_steel"], r, x)
            _side("om_lin", [(y0 + 0.02, FL), (YR - 0.05, FL), (YR - 0.05, 2.62), (y0 + 0.02, 2.62)], [[(a, b) for a, b in q] for q in H0], 0.012, m["om_wall"], r, x - s * 0.034)
            for q in H0:                                        # rubber round every pane
                c = V3((np.mean([p[0] for p in q[:-1]]), np.mean([p[1] for p in q[:-1]]), 0))
                big = [(c.x + (a - c.x) * 1.040, c.y + (b - c.y) * 1.030) for a, b in q]
                sma = [(c.x + (a - c.x) * 0.955, c.y + (b - c.y) * 0.966) for a, b in q]
                _side("om_gask", big, [sma], 0.092, m["om_rub"], r, x - s * 0.012)
            if s < 0:
                _side("om_low", [(YF + 0.02, 0.30), (D0, 0.30), (D0, 1.26), (YF + 0.02, 1.26)], [], 0.030, m["om_teal"], r, x)
                _side("om_up", [(YF + 0.02, 1.26), (D0, 1.26), (D0, 2.66), (YF + 0.02, 2.66)], [_rrect(-6.02, -5.64, W0 - 0.05, W1, 0.07)], 0.030, m["om_cream"], r, x)
                _side("om_up", [(D0, 2.50), (D1, 2.50), (D1, 2.66), (D0, 2.66)], [], 0.030, m["om_cream"], r, x)
                _side("om_low", [(D0, 0.20), (D1, 0.20), (D1, 0.30), (D0, 0.30)], [], 0.030, m["om_rub"], r, x)
        # roof: one skin outside, one inside
        def vault(name, hw, z0, z1, mt, y0, y1):
            rows = []
            for y in np.linspace(y0, y1, 10):
                e = 1 - 0.05 * max(0, (abs(y - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 8)
                rows.append([(hw * math.copysign(abs(C(a)) ** 0.55, C(a)), y, z0 + (z1 - z0) * e * S(a) ** 0.62) for a in np.linspace(0, PI, 40)])
            return D.loft(name, rows, mt, r, cap=False, closed=False)
        vault("om_roof", HX + 0.015, 2.640, 2.960, m["om_cream"], YF, YR), vault("om_vault", HX - 0.040, 2.600, 2.850, m["om_ceil"], YF + 0.05, YR - 0.05)
        # front and back
        for y, s in ((YF, -1), (YR, 1)):
            pane = [_rrect(-1.10, -0.02, 1.42, 2.36, 0.10), _rrect(0.02, 1.10, 1.42, 2.36, 0.10)] if s < 0 else [_rrect(-0.92, 0.92, 1.62, 2.36, 0.14)]
            A.flat("om_end", _rrect(-HX, HX, 0.30, 1.26, 0.05), [], 0.05, m["om_teal"], r, y)
            top = [(-HX, 1.26), (HX, 1.26), (HX, 2.66)] + [(HX * math.copysign(abs(C(a)) ** 0.55, C(a)), 2.64 + 0.32 * S(a) ** 0.62) for a in np.linspace(0.02, PI - 0.02, 30)] + [(-HX, 2.66)]
            A.flat("om_end", top, pane + ([_rrect(-0.80, 0.80, 2.47, 2.77, 0.04)] if s < 0 else []), 0.05, m["om_cream"], r, y)
            for q in pane:
                c = (np.mean([p[0] for p in q[:-1]]), np.mean([p[1] for p in q[:-1]]))
                A.flat("om_gask", [(c[0] + (a - c[0]) * 1.03, c[1] + (b - c[1]) * 1.03) for a, b in q], [[(c[0] + (a - c[0]) * 0.965, c[1] + (b - c[1]) * 0.965) for a, b in q]], 0.085, m["om_rub"], r, y)
            bx("om_trim", (0, y + s * 0.012, 1.258), (2 * HX, 0.05, 0.054), m["om_steel"], r, 0.006), bx("om_bump", (0, y + s * 0.075, 0.44), (2 * HX + 0.03, 0.12, 0.20), m["om_steel"], r, 0.03)
        self.pan = []
        for q, y in (((-0.56, 1.89, 1.06, 0.92), YF), ((0.56, 1.89, 1.06, 0.92), YF), ((0, 1.99, 1.80, 0.72), YR)):
            o = bx("om_gls", (q[0], y, q[1]), (q[2], 0.006, q[3]), m["om_glass"], r, 0.0)
            o.visible_shadow = False
        # the box with the name of the line
        bx("om_boxb", (0, YF + 0.09, 2.62), (1.60, 0.02, 0.30), m["om_dark"], r, 0.0)
        K.text("om_line", "98  LAST BUS", 0.215, m["om_led"], (0, YF + 0.066, 2.614), (PI / 2, 0, 0), r, 0.004)
        K.text("om_lines", "98  LAST BUS", 0.130, m["om_led"], (-HX - 0.030, -3.35, 2.545), (PI / 2, 0, -PI / 2), r, 0.004)
        bx("om_boxs", (-HX - 0.018, -3.35, 2.545), (0.014, 1.02, 0.19), m["om_dark"], r, 0.004)
        self.heads = []
        for s in (-1, 1):
            q = K.disc("om_headl", 0.105, m["om_head"], r, 0, 0.004, 36)
            q.matrix_local = tr((s * 0.88, YF - 0.036, 0.84)) @ rot(PI / 2, 4, "X")
            q = lathe("om_headr", [(0.105, 0.0), (0.120, 0.008), (0.136, 0.026), (0.142, 0.012), (0.142, 0.0)], m["om_steel"], None, (0, 0, 0), 40, False)
            q.parent, q.matrix_local = r, tr((s * 0.88, YF - 0.026, 0.84)) @ rot(PI / 2, 4, "X")
            D.tube("om_wip", [V3((s * 0.56, YF - 0.040, 1.38)), V3((s * 0.42, YF - 0.052, 1.75)), V3((s * 0.34, YF - 0.050, 2.10))], 0.008, m["om_rub"], r)
            D.tube("om_mirr", D.bez([V3((s * 1.20, YF + 0.05, 2.30)), V3((s * 1.42, YF - 0.10, 2.32)), V3((s * 1.46, YF - 0.16, 2.10)), V3((s * 1.46, YF - 0.16, 1.98))], 16), 0.012, m["om_steel"], r)
            bx("om_mirg", (s * 1.46, YF - 0.16, 1.82), (0.17, 0.05, 0.32), m["om_rub"], r, 0.02)
        # wheels
        for y in (-3.72, 3.10):
            for s in (-1, 1):
                for nm, r_, wd, mt in (("om_tyre", 0.480, 0.26, "om_tyre"), ("om_rimw", 0.275, 0.272, "om_rim")):
                    q = lathe(nm, [(0.02, -wd / 2), (r_ - 0.03, -wd / 2), (r_, -wd / 2 + 0.03), (r_, wd / 2 - 0.03), (r_ - 0.03, wd / 2), (0.02, wd / 2)], m[mt], None, (0, 0, 0), 48)
                    q.parent, q.matrix_local = r, tr((s * (HX - 0.16), y, 0.48)) @ rot(PI / 2, 4, "Y")
                bx("om_well", (s * (HX - 0.42), y, 0.62), (0.80, 1.26, 0.02), m["om_dark"], r, 0.0)
        # inside: the floor with a well at the door, two steps
        bx("om_flr", (0, (D1 + YR) / 2, FL - 0.03), (2 * HX - 0.06, YR - D1, 0.06), m["om_floor"], r, 0.0), bx("om_flr", (0.24, (YF + D1) / 2, FL - 0.03), (1.94, D1 - YF, 0.06), m["om_floor"], r, 0.0)
        bx("om_stp", (-0.98, (D0 + D1) / 2, 0.30), (0.52, D1 - D0, 0.05), m["om_floor"], r, 0.004), bx("om_stpe", (-1.225, (D0 + D1) / 2, 0.318), (0.030, D1 - D0 - 0.02, 0.030), m["om_pole"], r, 0.004), bx("om_stpe", (-0.722, (D0 + D1) / 2, FL - 0.008), (0.030, D1 - D0 - 0.02, 0.030), m["om_pole"], r, 0.004)
        for x, z0, z1 in ((-0.735, 0.30, FL - 0.02), (-1.235, 0.16, 0.30)):
            bx("om_ris", (x, (D0 + D1) / 2, (z0 + z1) / 2), (0.012, D1 - D0, z1 - z0), m["om_dash"], r, 0.0)
        bx("om_wel", (-0.98, D0 - 0.02, 0.45), (0.52, 0.03, 0.36), m["om_dash"], r, 0.0), bx("om_wel", (-0.98, D1 + 0.02, 0.45), (0.52, 0.03, 0.36), m["om_dash"], r, 0.0)
        # poles, rails and straps
        T_ = []
        for s in (-1, 1):
            for i in (0, 3, 6, 9, 12):
                T_.append([(s * 0.300, rowy(i) + 0.345, FL + ZT + 0.30), (s * 0.300, rowy(i) + 0.345, 2.80)])
            T_.append([(s * 0.300, -4.05, FL + 1.86), (s * 0.300, YR - 0.30, FL + 1.86)])
        T_ += [[(-0.70, D1 + 0.06, FL), (-0.70, D1 + 0.06, 2.72)], [(0.16, -4.12, FL), (0.16, -4.12, FL + 1.14)], [(-0.70, D1 + 0.06, FL + 0.92), (-1.18, D1 + 0.06, FL + 0.92)]]
        E.tubes("om_poles", T_, 0.0165, m["om_pole"], r, 12)
        self.straps = []
        me = self._strap(m)
        q = random.Random(4)
        for s in (-1, 1):
            for i in range(23):
                o = bpy.data.objects.new("om_strapo", me)
                bpy.context.scene.collection.objects.link(o)
                o.parent = r
                self.straps.append((o, V3((s * 0.300, -3.70 + 0.41 * i, FL + 1.86)), q.uniform(0, 6.28), q.uniform(0.85, 1.15)))
        # a partition behind the driver, his seat, the dash and the wheel
        bx("om_part", (0.70, -4.12, FL + 0.55), (1.04, 0.03, 1.10), m["om_shell"], r, 0.012)
        bx("om_dseat", (DRV.x, DRV.y, FL + ZT - 0.05), (0.50, 0.50, 0.12), m["om_seat"], r, 0.04), bx("om_dseat", (DRV.x, DRV.y + 0.30, FL + ZT + 0.36), (0.50, 0.11, 0.74), m["om_seat"], r, 0.04, (0.10, 0, 0)), bx("om_dsleg", (DRV.x, DRV.y, FL + 0.18), (0.30, 0.32, 0.34), m["om_dash"], r, 0.03)
        bx("om_dash_", (0.42, YF + 0.36, FL + 0.44), (1.50, 0.56, 0.52), m["om_dash"], r, 0.06), bx("om_dashp", (DRV.x, YF + 0.60, FL + 0.70), (0.62, 0.10, 0.20), m["om_dash"], r, 0.04, (-0.5, 0, 0))
        for k in range(3):
            q = K.disc("om_dialo", 0.056, m["om_dial"], r, 0, 0.002, 32)
            q.matrix_local = tr((DRV.x + 0.17 * (k - 1), YF + 0.662, FL + 0.735)) @ rot(-PI / 2 - 0.5 + PI, 4, "X")
        o = self.wh = H.empty("om_wheel", r)
        o.matrix_local = WHEEL
        A_ = np.linspace(0, 2 * PI, 61)
        SA.BY_ring("om_wring", 0.225, 0.0155, m["om_dash"], o, 64, 14).rotation_euler = (PI / 2, 0, 0)
        del A_
        for q in (PI / 2, PI + 0.35, -0.35):
            D.tube("om_wsp", [V3((0, 0, -0.03)), V3((0.12 * C(q), 0.12 * S(q), -0.012)), V3((0.222 * C(q), 0.222 * S(q), 0))], 0.013, m["om_dash"], o)
        lathe("om_whub", [(0.0, 0.004), (0.052, 0.0), (0.058, -0.03), (0.030, -0.06), (0.030, -0.36)], m["om_dash"], o, (0, 0, 0), 28)
        bx("om_fare", (-0.36, -5.52, FL + 0.50), (0.26, 0.26, 1.00), m["om_steel"], r, 0.03)
        # the inside mirror: he sees everybody in it
        D.tube("om_mirp", [V3((0.42, YF + 0.10, 2.52)), V3((0.42, YF + 0.30, 2.46))], 0.010, m["om_steel"], r)
        bx("om_mirf", (0.42, YF + 0.33, 2.40), (0.46, 0.03, 0.17), m["om_dash"], r, 0.02, (0.16, 0, 0))
        # the sign
        e = self.sign = H.empty("om_sign", r)
        e.location = SIGN
        bx("om_sgb", (0, 0, 0), (1.32, 0.024, 0.300), m["om_plate"], e, 0.012)
        for z, t, h in ((0.064, "PLEASE DO NOT", 0.098), (-0.058, "FALL ASLEEP", 0.122)):
            K.text("om_sgt", t, h, m["om_ink"], (0, 0.0135, z), (PI / 2, 0, PI), e, 0.0015)
        for s in (-1, 1):
            D.tube("om_sgw", [V3((s * 0.52, 0, 0.145)), V3((s * 0.52, 0, 0.42))], 0.006, m["om_steel"], e)
            for z in (-1, 1):
                lathe("om_sgs", [(0.0001, 0.004), (0.009, 0.003), (0.011, 0.0)], m["om_steel"], e, (0, 0, 0), 14, False).matrix_local = tr((s * 0.625, 0.0122, z * 0.118)) @ rot(-PI / 2, 4, "X")
        # what lights up when the bell rings
        e = H.empty("om_stopl", r)
        e.location = (0.12, -4.55, FL + 2.075)
        bx("om_stb", (0, 0, 0), (0.46, 0.05, 0.105), m["om_dark"], e, 0.01)
        K.text("om_stt", "STOP", 0.092, m["om_redl"], (0, 0.0265, -0.002), (PI / 2, 0, PI), e, 0.0015)
        # the button
        e = self.btn = H.empty("om_btn", r)
        e.location = BTN
        bx("om_bpl", (0, 0, 0), (0.018, 0.080, 0.150), m["om_steel"], e, 0.006)
        q = lathe("om_bri", [(0.0215, 0.0), (0.0215, 0.012), (0.0255, 0.013), (0.0285, 0.008), (0.0285, 0.0)], m["om_rub"], None, (0, 0, 0), 44, False)
        q.parent, q.matrix_local = e, tr((0.009, 0, 0.022)) @ rot(PI / 2, 4, "Y")
        self.cap_ = H.empty("om_bcap", e)
        q = lathe("om_bcp", [(0.0001, 0.0125), (0.010, 0.0122), (0.017, 0.0108), (0.0203, 0.0070), (0.0208, 0.0), (0.0208, -0.012)], m["om_red"], None, (0, 0, 0), 44, False)
        q.parent, q.matrix_local = self.cap_, rot(PI / 2, 4, "Y")
        self.dust = q = lathe("om_bdu", [(0.0001, 0.0), (0.010, -0.0003), (0.017, -0.0017), (0.0203, -0.0055), (0.0212, -0.0125)], m["om_dust"], None, (0, 0, 0), 44, False)
        bpy.context.view_layer.update()
        q.data.transform(rot(PI / 2, 4, "Y"))
        q.parent, q.location = self.cap_, (0.0131, 0, 0)
        q["wipe"] = 0.0
        q.visible_shadow = False
        K.text("om_btx", "STOP", 0.024, m["om_ink"], (0.0100, 0, -0.045), (PI / 2, 0, PI / 2), e, 0.0006)
        # heaters under the seats: a grille each side with something glowing behind it
        for s in (-1, 1):
            bx("om_hea", (s * 1.14, 1.2, FL + 0.12), (0.10, 9.2, 0.20), m["om_dash"], r, 0.01)
            BZ.boxes("om_heg", [(tr((s * 1.086, -3.2 + 0.05 * i, FL + 0.12)), (0.006, 0.020, 0.13)) for i in range(176)], m["om_heat"], r)
        # lamps along the vault
        self.bulbs = []
        for i in range(6):
            y = -3.35 + 1.72 * i
            q = lathe("om_bul", [(0.0001, -0.075), (0.035, -0.070), (0.062, -0.050), (0.074, -0.020), (0.076, 0.0)], m["om_bulb"], r, (0, y, 2.842), 40, False)
            q.visible_shadow = False
            lathe("om_bur", [(0.076, -0.004), (0.090, -0.010), (0.094, 0.004), (0.080, 0.010)], m["om_brass"], r, (0, y, 2.842), 40, False)
            self.bulbs.append(q)
        self.seats = Seats(m, r)
        # the panes: glass and breath
        self.fog = []
        for s in (-1, 1):
            for i in range(ROWS):
                c = V3((s * (HX + 0.004), rowy(i) + SPOT.y, SPOT.z))
                y0, y1, z0, z1 = -WW / 2 + 0.01, WW / 2 - 0.01, W0 - SPOT.z + 0.01, W1 - SPOT.z - 0.01
                q = [(0, y0, z0), (0, y1, z0), (0, y1, z1), (0, y0, z1)]
                o = E.solid("om_fogp", q, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], m["om_fog"], r, False)
                o.location = c
                o["spot"], o["fog"], o["puls"] = 0.115, 1.0, 0.0
                self.fog.append(o)
                g = E.solid("om_glp", [(s * 0.006 + p[0], p[1], p[2]) for p in q], [(0, 1, 2, 3)], m["om_glass"], r, False)
                g.location, g.visible_shadow = c, False
        o = bx("om_gls", (HX, -5.07, 1.83), (0.006, 1.08, 0.90), m["om_glass"], r, 0.0)
        o.visible_shadow = False
        o = bx("om_gls", (-HX, -5.83, 1.83), (0.006, 0.36, 0.90), m["om_glass"], r, 0.0)
        o.visible_shadow = False
        # two folding leaves
        self.leaves = []
        L = (D1 - D0) / 4 - 0.006
        for s in (-1, 1):                                       # -1 the leaf that hangs at the front post
            hin = H.empty("om_leafa", r)
            mid = H.empty("om_leafb", hin)
            for h_ in (hin, mid):
                for y in (0.018, L - 0.018):
                    bx("om_lf", (0, -s * y, 1.40), (0.030, 0.036, 2.18), m["om_rub"], h_, 0.006)
                for z in (0.35, 1.02, 2.46):
                    bx("om_lf", (0, -s * L / 2, z), (0.028, L, 0.08 if z != 1.02 else 0.05), m["om_rub"], h_, 0.006)
                bx("om_lfg", (0, -s * L / 2, 1.40), (0.006, L - 0.04, 2.1), m["om_glass"], h_, 0.0).visible_shadow = False
                bx("om_lfp", (0, -s * L / 2, 0.69), (0.012, L - 0.05, 0.60), m["om_teal"], h_, 0.0)
            self.leaves.append((s, hin, mid, L))
        self.objs = [o for o in fam(r) if o.type not in ("EMPTY", "LIGHT")]
        # lamps
        self.l = []
        for i in range(4):
            q = BZ.lamp("om_in", "AREA", (1.0, 0.64, 0.32), 0.0, 0.7)
            q.parent = r
            q.matrix_local = tr((0, -3.0 + 2.6 * i, 2.70))
            q.data.shape, q.data.size_y = "RECTANGLE", 1.8
            self.l.append(q)
        q = self.dl = BZ.lamp("om_dl", "AREA", (1.0, 0.66, 0.36), 0.0, 0.35)
        q.parent, q.matrix_local = r, tr((0.10, -5.15, 2.60)) @ rot(-0.25, 4, "Y")
        q = self.rl = BZ.lamp("om_rl", "POINT", (1.0, 0.05, 0.03), 0.0, 0.04)
        q.parent, q.matrix_local = r, tr((0.12, -4.40, FL + 2.075))
        self.hl = []
        for s in (-1, 1):
            q = BZ.lamp("om_hl", "SPOT", (1.0, 0.90, 0.72), 0.0, 0.10)
            q.data.spot_size, q.data.spot_blend = 1.05, 0.8
            q.parent, q.matrix_local = r, tr((s * 0.88, YF - 0.10, 0.84)) @ V3((0, -1, -0.16)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            self.hl.append(q)
        self.on = True
        self.set()

    @staticmethod
    def _strap(m):
        e = H.empty("om_tmp")
        bx("om_st1", (0, 0, -0.105), (0.004, 0.026, 0.210), m["om_strap"], e, 0.0)
        P = [V3((0, 0.062 * C(a) * (1 + 0.0 * S(a)), -0.262 + 0.056 * S(a))) for a in np.linspace(PI / 2, PI / 2 + 2 * PI, 40)]
        E.tubes("om_st2", [[tuple(p) for p in P]], 0.0085, m["om_hand"], e, 10)
        me = MC.bake("om_strapm", fam(e))
        for o in fam(e):
            bpy.data.objects.remove(o)
        return me

    def set(self, on=True, door=0.0, t=0.0, sway=0.0, lights=1.0, y=0.0, led=3.0, head=0.0):
        """sway: how much the straps swing (1 on the road, 0.1 standing)."""
        if on != self.on:
            show(self.objs, on)
            self.on = on
        self.root.location = (0, y, 0)
        k = lights if on else 0.0
        for q in self.l:
            q.data.energy = 25.0 * k
        self.dl.data.energy = 5.0 * k
        self.m["_bulb"].default_value, self.m["_led"].default_value = 3.4 * k + 0.02, led * (1 if on else 0)
        self.m["_head"].default_value = 9.0 * head
        for q in self.hl:
            q.data.energy = 260.0 * head * (1 if on else 0)
        for o, p, ph, f in self.straps:
            a = sway * (0.16 * S(1.9 * f * t + ph * 0.25) + 0.05 * S(4.7 * f * t + ph))
            o.matrix_local = tr(p) @ rot(a, 4, "Y") @ rot(sway * 0.05 * S(2.6 * t + ph), 4, "X")
        for s, hin, mid, L in self.leaves:
            a = 1.42 * max(0.0, min(1.0, door))
            y0 = D0 + 0.006 if s < 0 else D1 - 0.006
            hin.matrix_local = tr((-HX - 0.004, y0, 0)) @ rot(s * a, 4, "Z")
            mid.matrix_local = tr((0, -s * (L + 0.004), 0)) @ rot(-2 * s * a, 4, "Z")

    def breath(self, t, spot=0.115, fog=1.0, puls=0.0, mine=None):
        """All the panes at once. puls: the sleepers breathe on their glass. mine: (spot, fog, puls) of my own window."""
        for i, o in enumerate(self.fog):
            r_ = 1 + 0.16 * S(2.3 * i + 1.0)
            v = (spot * r_ if spot > 0 else -0.1, fog, puls * max(0.0, 0.5 + 0.62 * S(2 * PI * t / 3.1 + 0.55 * (i % 13) + 1.3 * (i > 12))))
            if mine is not None and i == MY[0]:
                v = mine
            for k, q in zip(("spot", "fog", "puls"), v):
                if o.get(k) != q:
                    o[k] = float(q)
            o.update_tag()

    def bell(self, press=0.0, wipe=0.0, lit=0.0):
        self.cap_.location = (0.0215 - 0.0075 * press, 0, 0.022)
        if self.dust.get("wipe") != wipe:
            self.dust["wipe"] = float(wipe)
            self.dust.update_tag()
        self.m["_red"].default_value, self.m["_redl"].default_value, self.rl.data.energy = 0.05 + 0.85 * lit, 4.2 * lit, 5.0 * lit


# ---------------------------------------------------------------- the street
LAMPS = ((-2.35, -8.9, 1), (-2.35, 6.8, 1), (6.75, -1.4, -1), (6.75, -17.5, -1), (-2.35, -25.0, 1))


def gz(x, y):
    """Height of the snow."""
    p = sm((-1.62 - x) / 0.34) + sm((x - 6.05) / 0.34)
    z = 0.055 + 0.150 * p
    rut = max(math.exp(-((x - c) / 0.15) ** 4) for c in (-1.08, 1.08, 3.05, 5.05))
    return z - 0.044 * rut * (1 - p)


class Street:
    """The street the bus runs along. set(snow 0/1, lamps, y offset); .prints a Tracks."""

    def __init__(self, m):
        import aframe as AF
        import haricot as HC
        self.m = m
        r = self.root = H.empty("om_st")
        for k in ("mstone", "mstone2", "mcorn", "masph", "miron", "om_sgn"):
            GT.snowy(m[k])
        q = random.Random(12)
        fl = (3, 4, 3, 3, 2, 3, 4, 3, 3, 2, 3, 4, 3, 3)
        for s, x in ((-1, HOUSE), (1, 9.0)):
            for i in range(14):
                y = -44.0 + 5.62 * i + (2.1 if s > 0 else 0)
                lit = [f"{q.randrange(4)}{q.randrange(3)}" for _ in range(2)]
                MC.rowhouse(r, m, tr((x, y, WALK)) @ rot(s * -PI / 2, 4, "Z"), 5.62, fl[(i * (1 if s < 0 else 3) + (s > 0)) % 14], i * 2 + (s > 0) + 1, lit=lit)
        for i in range(4):
            MC.rowhouse(r, m, tr((-6.6 + 5.62 * i, -53.0, WALK)) @ rot(PI, 4, "Z"), 5.62, (3, 4, 3, 3)[i], 30 + i, lit=("11", "20"))
            MC.rowhouse(r, m, tr((-6.6 + 5.62 * i, 42.0, WALK)), 5.62, (4, 3, 3, 4)[i], 40 + i, lit=("12",))
        # dry
        d = self.dry = H.empty("om_dry", r)
        bx("om_roado", (2.2, -5, -0.06), (8.2, 100, 0.12), m["om_road"], d, 0.0)
        for x0, x1, xk in ((HOUSE, KERB, KERB + 0.07), (6.05, 9.0, 5.98)):
            bx("om_walko", ((x0 + x1) / 2, -5, WALK / 2), (x1 - x0, 100, WALK), m["om_walk"], d, 0.0), bx("om_kerbo", (xk, -5, WALK / 2 - 0.002), (0.15, 100, WALK), m["om_kerb"], d, 0.012)
        BZ.boxes("om_line", [(tr((2.15, -50 + 3.1 * i, 0.003)), (0.11, 1.6, 0.005)) for i in range(32)], m["om_plate"], d)
        # snow
        w = self.snow = H.empty("om_snowe", r)
        X, Y = np.meshgrid(np.linspace(HOUSE, 9.0, 150), np.concatenate([np.linspace(-52, -14.2, 60), np.linspace(-14, 4, 150), np.linspace(4.4, 42, 60)]))
        nz = np.vectorize(lambda a, b: GTnoise(a, b))(X, Y)
        Z = np.vectorize(gz)(X, Y) + nz
        rut = np.max([np.exp(-((X - c) / 0.17) ** 4) for c in (-1.08, 1.08, 3.05, 5.05)], 0)
        m["om_snowg"] = HC._mixat("om_snowg", "rut", ((0.560, 0.610, 0.720), (0.500, 0.560, 0.680), 3.0), ((0.200, 0.225, 0.290), (0.110, 0.125, 0.165), 7.0))
        SA.gridfast("om_snowf", X, Y, Z, m["om_snowg"], dict(rut=0.92 * rut)).parent = w
        for y in np.arange(-44, 36, 5.62):                      # it has slid together along the steps
            CN.heap("om_drift", m["om_snow"], w, (HOUSE + 0.10, float(y) + 1.0, WALK + 0.03), (0.42, 1.5, 0.22), float(y))
        # the lamps
        self.l, self.on_ = [], []
        for x, y, s in LAMPS:
            MC.streetlight(r, m, (x, y, WALK), s, m["om_lamp"], h=4.55)
            CN.heap("om_lcap", m["om_snow"], w, (x + s * 1.45, y, WALK + 4.60), (0.19, 0.19, 0.075), y)
            q = BZ.lamp("om_lam", "SPOT", (0.70, 0.83, 1.0), 0.0, 0.16)
            q.data.spot_size, q.data.spot_blend = 2.35, 0.7
            q.parent, q.location = r, (x + s * 1.45, y, WALK + 4.12)
            self.l.append(q)
        # the stop
        e = H.empty("om_stop", r, STOP)
        D.tube("om_spo", [V3((0, 0, -0.02)), V3((0, 0, 2.62))], 0.030, m["miron"], e)
        for q_, mt, dx in ((0.235, "om_teal", 0.0), (0.200, "om_sgn", 0.006)):
            for s in (-1, 1):
                o = K.disc("om_sdi", q_, m[mt], e, 0, 0.010, 48)
                o.matrix_local = tr((0, s * (0.030 + dx), 2.50)) @ rot(-s * PI / 2, 4, "X")
        for s in (-1, 1):
            f = H.empty("om_sico", e)
            f.matrix_local = tr((0, s * 0.047, 2.50)) @ (rot(PI, 4, "Z") if s > 0 else Matrix())
            for c, z, mt in (((0, 0.005), (0.205, 0.150), "om_teal"), ((0, 0.036), (0.170, 0.052), "om_sgn"), ((-0.060, -0.078), (0.036, 0.034), "om_teal"), ((0.060, -0.078), (0.036, 0.034), "om_teal")):
                bx("om_sic", (c[0], 0, c[1]), (z[0], 0.006, z[1]), m[mt], f, 0.012 if z[0] > 0.1 else 0.004)
        bx("om_stt", (0, 0, 1.55), (0.30, 0.025, 0.42), m["om_teal"], e, 0.01), bx("om_stt", (0, 0, 1.55), (0.25, 0.031, 0.37), m["om_sgn"], e, 0.004)
        CN.heap("om_scap", m["om_snow"], w, (STOP.x, STOP.y, STOP.z + 2.735), (0.16, 0.055, 0.050), 1.0)
        # a bench against the wall side
        e = H.empty("om_ben", r, (-3.95, -11.3, WALK))
        for i in range(4):
            bx("om_bpl", (-0.17 + 0.115 * i, 0, 0.44), (0.095, 1.55, 0.035), m["bz_wood"], e, 0.006)
        for s in (-1, 1):
            bx("om_ble", (0, s * 0.62, 0.21), (0.42, 0.05, 0.42), m["miron"], e, 0.01)
        CN.heap("om_bca", m["om_snow"], w, (-3.95, -11.3, WALK + 0.455), (0.26, 0.80, 0.105), 4.0)
        # snow on the roof of the bus (it belongs to the bus)
        rows = []
        for y in np.linspace(YF + 0.25, YR - 0.25, 40):
            e_ = 1 - (abs(y + 0.05) / 5.95) ** 14
            rows.append([(1.10 * C(a), float(y), 2.905 + (0.125 + 0.02 * V.nz(np.array([y * 1.3]), np.array([C(a) * 2]), 0.9, 2)[0]) * max(0.05, e_) * max(0.0, S(a)) ** 0.45) for a in np.linspace(0, PI, 26)])
        self.cap = D.loft("om_rcap", rows, m["om_snow"], w, cap=False, closed=False)
        self.prints = AF.Tracks(dict(m, af_print=m["om_print"]), 300)
        self.prints.o.parent = None
        self.sn = None
        self.O = {k: [o for o in fam(k_) if o.type != "EMPTY"] for k, k_ in (("dry", d), ("snow", w))}
        self.far = [o for o in fam(r) if o.type not in ("EMPTY", "LIGHT") and o not in self.O["dry"] and o not in self.O["snow"]]
        self.set()

    def set(self, snow=0, lamps=1.0, y=0.0, on=True, bus=0.0, only=None):
        """only: which street lamps really shine (numbers); bus: where the bus (and the snow on its roof) stands."""
        s = (bool(snow), bool(on))
        if s != self.sn:
            show(self.O["dry"], on and not snow), show(self.O["snow"], on and bool(snow)), show(self.far, on)
            GT.snow(1.0 if snow else 0.0)
            self.sn = s
        self.root.location = (0, y, 0)
        self.cap.location = (0, bus - y, 0)
        self.m["_lamp"].default_value = 7.0 * lamps
        for i, q in enumerate(self.l):
            q.data.energy = 520.0 * lamps if on and (only is None or i in only) else 0.0


def GTnoise(a, b):
    from mathutils import noise
    return 0.016 * noise.noise((a * 1.1, b * 1.1, 0.3)) + 0.006 * noise.noise((a * 5.0, b * 5.0, 4.3))


# ---------------------------------------------------------------- me
def me_(m):
    """Me: ten, a blue coat with a hood, fluffy earmuffs, two puffs of hair."""
    p = VI._kid(m, "om", 0.90, "bz_sk2", "bz_hd2", "bz_nl2", "bz_iris", "bz_hair2", "om_blue", "bz_boot", "bz_jean", True)
    SK.benchlegs(p, m, "bz_jean")
    VI._dress(p, m, "om_blue", VI.COAT, "om_blued", 0.0, 0.0, 1.0)
    TG.hood(p, m, "om_blue", "om_blued")
    for i in range(3):
        lathe("om_bt", [(0.0001, 0.006), (0.011, 0.004), (0.013, 0.0), (0.0001, 0.0)], m["om_ivory"], p.g.root, (0, 0, 0), 20, False).matrix_local = tr((0.0, -0.139 - 0.004 * i, 1.185 - 0.120 * i)) @ rot(PI / 2, 4, "X")
    e = p.ear = H.empty("om_ear", p.h.head)
    a = np.linspace(-0.05, PI + 0.05, 40)
    p.band = H.empty("om_eab", e)
    D.tube("om_eb", [V3((0.104 * C(q), 0.012, 0.010 + 0.132 * S(q))) for q in a], 0.0062, m["om_steel"], p.band)
    p.muf = []
    g = np.random.default_rng(6)
    for s in (-1, 1):
        q = H.empty("om_emu", e)
        q.location = (s * 0.100, 0.012, 0.004)
        SA.BY_ball("om_em", 0.040, m["om_muff"], q, 28, 20).scale = (0.62, 1.0, 1.0)
        n = 2600
        d = g.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        root = d * np.array((0.0245, 0.0395, 0.0395))
        tip = root + (d * 0.55 + g.normal(size=(n, 3)) * 0.42) * 0.017
        P = np.stack([root + (tip - root) * u for u in np.linspace(0, 1, 4)], 1)
        E.ribbons("om_ef", P, np.array((0.0016, 0.0015, 0.0012, 0.0004)), m["om_muff"], q)
        p.muf.append(q)
    p.snowh = CN.heap("om_hsn", m["om_snow"], p.g.root, (0.0, 0.118, 1.312), (0.066, 0.040, 0.030), 2.0)
    return p


def muffs(p, lift=0.0, side=1):
    """lift: 0 on both ears .. 1 one of them held away from the ear."""
    for i, s in enumerate((-1, 1)):
        k = lift if s == side else 0.0
        p.muf[i].matrix_local = tr((s * (0.100 + 0.045 * k), 0.012 - 0.01 * k, 0.004 + 0.030 * k)) @ rot(-s * 0.5 * k, 4, "Y")


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    q = WD.Sleeve(name, dict(m, boyskin=m["bz_hd2"], nnail=m["bz_nl2"], pyj=m["om_blue"], pyja=m["om_blue"], band_=m["om_blued"]), s)
    q.gh = ghosted([o for o in fam(q.h.root) if o.type == "MESH"])
    return q


# ---------------------------------------------------------------- the driver
def drv_(m):
    """Sixty-four, a navy cardigan, a cap with a brass badge, a grey moustache; he has not slept well since 1987."""
    p = BA.man(m, "omd", 1.04, (0.175, 0.092, 0.056), "om_navy", "om_navyd", "bz_grey", "deacon", (((0.046, -0.056, -0.040), (0.0080, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.040), (-0.0080, -0.0030, 0.0010), 0.032)), 41)
    BA.nohat(p)
    GN.ballcap(p.hat, m, "om_navy", "om_navyd", 1.02), GN.band(p.hat, m, "om_navyd", 0.0975, 0.004, 0.030)
    q = lathe("om_dbd", [(0.0001, 0.006), (0.011, 0.005), (0.015, 0.0), (0.0001, 0.0)], m["om_brass"], p.hat, (0, 0, 0), 20, False)
    q.matrix_local = tr((0, -0.114, 0.040)) @ rot(PI / 2 + 0.2, 4, "X")
    return p


def clench(h, G, A_, out, s, k=1.0, curl=(1.02, 1.05, 1.08, 1.12), thumb=0.85):
    """A fist round something that runs along A_ through G. s: +1 for a figure's left hand, -1 for the right."""
    A_, out = V3(A_).normalized(), V3(out)
    F = (out - A_ * out.dot(A_)).normalized()
    n = A_.cross(F) * s
    h.set(curl, thumb)
    return B.grip(V3(G) - F * 0.066 * k - n * 0.022 * k, F, n)


def rim(a, turn=0.0):
    """A place on the steering wheel (a: 0 his left .. PI his right, seen from him) and the direction of the rim there."""
    a += turn
    return WHEEL @ V3((0.225 * C(a), 0.225 * S(a), 0.0)), (WHEEL.to_3x3() @ V3((-S(a), C(a), 0))).normalized()


# ---------------------------------------------------------------- the others
FOLKF = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "assets/horror/omnibus_folk.npz")
NW = 8                                                          # steps of a walk that are kept


class Folk:
    """Everybody who fell asleep: eight people, baked walking (NW moments of one stride), looking round and stretching. Each copy can wear other colours.
    set([(who, attitude, matrix, level, gone), ...]): attitude 0.0..1.0 the moment of the stride, "look" or "yawn"; level: what is higher than this is not there yet."""
    STRIDE = 1.16

    def __init__(self, m, n=26):
        z = np.load(FOLKF)
        look_ = {q.name.split(".")[0]: q for q in m.values() if isinstance(q, bpy.types.Material)}
        for k, c in (("omf1", (0.470, 0.280, 0.200)), ("omf2", (0.230, 0.130, 0.085)), ("omf7", (0.500, 0.310, 0.225))):
            look_[k + "_skin"] = D.mat(k + "_skn", c, 0.5, tuple(0.82 * q for q in c), 26, 0.06)
        look_["fu_jeand"], look_["fu_bark"] = D.mat("om_jeand", (0.050, 0.075, 0.120), 0.95, (0.036, 0.054, 0.090), 240, 0.35), D.mat("om_bark", (0.120, 0.082, 0.052), 0.95, (0.070, 0.048, 0.032), 22, 0.7)
        nm = [str(q) for q in z["names"]]
        self.z = []
        q = random.Random(8)
        cloth = ["om_camel", "om_must", "om_plum", "om_sage", "om_choc", "om_slate", "om_lilac", "om_petrol", "om_stone"]
        for i in range(8):
            d = {}
            for k in ("walk", "look", "yawn"):
                P = z[f"{k}{i}_v"].astype(np.float32) / 2e4
                P[..., 2] += 0.9
                d[k] = (P, z[f"{k}{i}_l"].astype(np.int32), z[f"{k}{i}_n"].astype(np.int32), z[f"{k}{i}_m"].astype(np.int32), z[f"{k}{i}_s"])
            self.z.append(d)
        self.o, self.kind, self.mats = [], [None] * n, []
        for i in range(n):
            swap = {c: c if i < 8 else q.choice(cloth) for c in cloth}
            self.mats.append([ghost(look_[swap.get(k, k)]) for k in nm])
            o = bpy.data.objects.new(f"om_fo{i}", bpy.data.meshes.new(f"om_fo{i}"))
            bpy.context.scene.collection.objects.link(o)
            o["gone"], o["lvl"] = 0.0, 99.0
            self.o.append(o)
        self.set()

    def objs(self):
        return list(self.o)

    def _mesh(self, i, w, k):
        P, lp, lt, mi, s_ = self.z[w][k]
        me = bpy.data.meshes.new(f"om_fo{i}")
        me.vertices.add(P.shape[-2]), me.loops.add(len(lp)), me.polygons.add(len(lt))
        me.vertices.foreach_set("co", (P[0] if P.ndim == 3 else P).ravel()), me.loops.foreach_set("vertex_index", lp)
        me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
        for q in self.mats[i]:
            me.materials.append(q)
        me.update()
        me.polygons.foreach_set("material_index", mi), me.polygons.foreach_set("use_smooth", s_)
        me.update()
        old = self.o[i].data
        self.o[i].data = me
        bpy.data.meshes.remove(old)

    def set(self, items=()):
        for i, o in enumerate(self.o):
            o.hide_render = o.hide_viewport = i >= len(items)
            if i >= len(items):
                o.matrix_world = FAR
                continue
            w, a, M, lvl, gone = (tuple(items[i]) + (99.0, 0.0))[:5]
            k = a if isinstance(a, str) else "walk"
            if self.kind[i] != (w, k):
                self._mesh(i, w, k)
                self.kind[i] = (w, k)
            if k == "walk":
                P = self.z[w]["walk"][0]
                u = (a % 1.0) * NW
                j, f = int(u) % NW, u - int(u)
                o.data.vertices.foreach_set("co", (P[j] * (1 - f) + P[(j + 1) % NW] * f).astype(np.float32).ravel())
                o.data.update()
            o.matrix_world = M
            fade([o], gone, lvl)


def folkers(m):
    """The eight, alive: [(object, pose(kind, moment))]. Only for baking and close pictures."""
    import belfry as BE
    import boto as BT
    import school as SC
    mm = dict(m, ti_sk=m["bz_sk3"], ti_hd=m["bz_hd3"], ti_nl=m["bz_nl"])
    mb = dict(m, ti_sk=m["bz_sk2"], ti_hd=m["bz_hd2"], ti_nl=m["bz_nl2"])
    W = ((0.046, -0.056, -0.040), (0.0060, -0.0030, 0.0010), 0.032), ((-0.046, -0.056, -0.040), (-0.0060, -0.0030, 0.0010), 0.032)
    out = []

    def grown(p, hat, extra=None, k=1.0, stiff=1.0):
        def pose(kind, s=0.0):
            I = Matrix()
            kw = BT.stride(s * Folk.STRIDE, k)
            face = dict(lids=0.82, smile=0.12)
            if stiff < 1:
                kw["feet"], kw["drop"] = tuple((a, b * stiff, c * 0.6, d * 0.6) for a, b, c, d in kw["feet"]), 0.0
            if kind == "look":
                kw, face = dict(hands=(None, None)), dict(lids=1.0, smile=0.05, jaw=0.25, yaw=0.45)
                face["nod"] = -0.10
            elif kind == "yawn":
                h = [B.grip(V3((s_ * 0.40, -0.10, 1.74)), V3((s_ * 0.18, 0.10, 0.97)), V3((-s_ * 0.2, -0.95, 0.1))) for s_ in (-1, 1)]
                kw, face = dict(hands=tuple(h), lean=-0.10, hint=(0.85, 0.35, -0.2)), dict(lids=0.10, smile=0.0, jaw=1.5, nod=-0.25)
            if extra:
                kw = extra(kind, kw) or kw
            if hat:
                p.pose(I, face, True, **kw)
            else:
                p.pose(I, face, **kw)
        return p, pose

    def small(p):
        def pose(kind, s=0.0):
            if kind == "walk":
                p.stand(0, 0, 0, step=s * Folk.STRIDE * p.k * 0.8, face=dict(lids=0.85, smile=0.15))
            elif kind == "look":
                p.stand(0, 0, 0, head=-0.5, nod=-0.1, face=dict(lids=1.1, jaw=0.3))
            else:
                h = [B.grip(V3((s_ * 0.27 * p.k, -0.08, 1.60 * p.k)), V3((s_ * 0.18, 0.1, 0.97)), V3((-s_ * 0.2, -0.95, 0.1))) for s_ in (-1, 1)]
                p.stand(0, 0, 0, hands=tuple(h), hint=(0.8, 0.3, -0.2), nod=-0.2, face=dict(lids=0.1, jaw=1.4))
        return p, pose

    def hat(p, kind, key):
        BA.nohat(p)
        if kind:
            kind(p.hat, m, key)
        return p
    q = SC.Miss(dict(m, skold=m["bz_sk3"], nnail=m["bz_nl"], misscard=m["om_lilac"], missskirt=m["om_choc"], h_grey=m["bz_grey"], leather=m["om_leath"], sbrass=m["om_brass"], iris=m["bz_iris"]))
    out.append(grown(q, False, None, 1.0, 0.45))
    p = BA.man(m, "omf1", 1.05, (0.470, 0.280, 0.200), "om_camel", "om_choc", "bz_hair2", "deacon", W, 51)
    BA.nohat(p), TG.manhair(p, m, "bz_hair2", 9, 1)
    out.append(grown(p, True, None, 1.05))
    out.append(grown(hat(BA.man(m, "omf2", 1.02, (0.230, 0.130, 0.085), "om_slate", "om_navyd", "bz_hair2", "deacon", W, 52), GN.felt, "om_choc"), True, None, 1.02))
    out.append(grown(TG._mama(mm, "om_plum", "bz_hair"), False)), out.append(grown(TG._mama(mb, "om_petrol", "bz_hair2"), False))
    out.append(small(SK._kid(m, "omf5", 1.02, "3", "bz_hair3", "boy", "om_must"))), out.append(small(SK._kid(m, "omf6", 0.68, "2", "bz_hair2", "girl", "om_sage", True)))
    out.append(grown(hat(BA.man(m, "omf7", 0.99, (0.500, 0.310, 0.225), "om_stone", "bz_jean", "bz_grey", "gramps", (), 53), GN.beanie, "om_must"), True, None, 0.99))
    for p, _ in out:
        BE.thin_(p)
    return out


def bake():
    """Offline: python3 omnibus.py (writes assets/horror/omnibus_folk.npz)."""
    import belfry as BE
    m = mats()
    out, names = {}, []
    for i, (p, pose) in enumerate(folkers(m)):
        for kind in ("walk", "look", "yawn"):
            PP, first = [], None
            for j in range(NW if kind == "walk" else 1):
                pose(kind, j / NW)
                bpy.context.view_layer.update()
                me = MC.bake(f"b{kind}{i}{j}", [o for o in BE.objs_(p) if not o.hide_render])
                a = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", a)
                a = a.reshape(-1, 3)
                if j == 0:
                    lp, lt, mi, s_ = np.empty(len(me.loops), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), bool)
                    me.loops.foreach_get("vertex_index", lp), me.polygons.foreach_get("loop_total", lt), me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("use_smooth", s_)
                    ms = [q.name.split(".")[0] for q in me.materials]
                    first = len(a)
                assert len(a) == first, (i, kind, j, len(a), first)
                PP.append(a)
                bpy.data.meshes.remove(me)
            for q in ms:
                if q not in names:
                    names.append(q)
            P = np.stack(PP)
            P[..., 2] -= 0.9
            assert abs(P).max() < 1.6, (i, kind, abs(P).max())
            k = f"{kind}{i}_"
            P = P if kind == "walk" else P[0]
            out[k + "v"], out[k + "l"], out[k + "n"], out[k + "s"] = np.round(P * 2e4).astype(np.int16), lp.astype(np.uint32), lt.astype(np.uint16), s_
            out[k + "m"] = np.array([names.index(q) for q in ms], np.uint8)[mi]
            print(k, P.shape, len(lt), flush=True)
    out["names"] = np.array(names)
    np.savez_compressed(FOLKF, **out)
    print("materials", names)


def thin(src=None):
    """Offline, after bake(): every person to about a tenth of the points. Each material is thinned at the first moment of the stride;
    every point that is left takes the way of the nearest old point, so all moments keep the same faces."""
    from mathutils.kdtree import KDTree
    z = np.load(src or FOLKF)
    nm = [str(q) for q in z["names"]]
    out = {"names": z["names"]}

    def part(k):
        if k.startswith("u_") or k in ("bz_grn", "bz_iris"):
            return 0.25
        return 0.13 if "hair" in k or k == "bz_grey" else 0.17 if "skin" in k or "_sk" in k or "_hd" in k else 0.5 if k in ("om_brass", "bz_nl", "bz_nl2", "bz_ivory", "b_ivory", "e_capw") else 0.16
    for i in range(8):
        for kind in ("walk", "look", "yawn"):
            k = f"{kind}{i}_"
            V = z[k + "v"]
            V = V if V.ndim == 3 else V[None]
            l_, n_, mi, s_ = z[k + "l"].astype(np.int64), z[k + "n"].astype(np.int64), z[k + "m"], z[k + "s"]
            at = np.concatenate([[0], np.cumsum(n_)[:-1]])
            keep, L, M_, S_, base = [], [], [], [], 0
            for g in np.unique(mi):
                f = np.nonzero(mi == g)[0]
                lp = np.concatenate([l_[a:a + n] for a, n in zip(at[f], n_[f])])
                ids, inv = np.unique(lp, return_inverse=True)
                P = V[0][ids].astype(np.float32) / 2e4
                me = bpy.data.meshes.new("om_thin")
                me.vertices.add(len(ids)), me.loops.add(len(lp)), me.polygons.add(len(f))
                me.vertices.foreach_set("co", P.ravel()), me.loops.foreach_set("vertex_index", inv.astype(np.int32))
                me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(n_[f])[:-1]]).astype(np.int32))
                me.update(calc_edges=True)
                o = bpy.data.objects.new("om_thin", me)
                bpy.context.scene.collection.objects.link(o)
                o.modifiers.new("dec", "DECIMATE").ratio = part(nm[g])
                bpy.context.view_layer.update()
                e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
                Q = np.empty(len(e.vertices) * 3, np.float32)
                e.vertices.foreach_get("co", Q)
                Q = Q.reshape(-1, 3)
                e.calc_loop_triangles()
                t = np.empty(len(e.loop_triangles) * 3, np.int32)
                e.loop_triangles.foreach_get("vertices", t)
                kd = KDTree(len(P))
                for j, p in enumerate(P):
                    kd.insert(p, j)
                kd.balance()
                near = np.array([kd.find(p)[1] for p in Q], np.int64)
                t = near[t].reshape(-1, 3)
                t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
                u, w = np.unique(t, return_inverse=True)
                keep.append(ids[u]), L.append(w.reshape(-1) + base)
                base += len(u)
                M_.append(np.full(len(t), g, np.uint8)), S_.append(np.full(len(t), s_[f].mean() > 0.5))
                bpy.data.objects.remove(o)
                bpy.data.meshes.remove(me)
            keep = np.concatenate(keep)
            W = V[:, keep]
            out[k + "v"] = W if kind == "walk" else W[0]
            out[k + "l"], out[k + "m"], out[k + "s"] = np.concatenate(L).astype(np.uint16 if base < 65536 else np.uint32), np.concatenate(M_), np.concatenate(S_)
            out[k + "n"] = np.full(len(out[k + "m"]), 3, np.uint8)
        print(i, W.shape, flush=True)
    np.savez_compressed(FOLKF, **out)


def walkway(s, a, b):
    """s metres from a to b: (place, turn)."""
    a, b = V3(a), V3(b)
    d = b - a
    return a + d.normalized() * s, math.atan2(d.x, -d.y)


if __name__ == "__main__":
    bake()
    thin()

"""EP89: the stairs of an apartment house, the flat behind our door, and the visitor who does what doors say.
x = 0: our landing (the door wall at y = 1.40, the stairs toward -Y) and behind it the flat (y > 1.56); x = 1000: Mrs. Rao's door; x = 1100: upstairs; x = 2000: the street door. Metres.
Chalk white belongs to words, and to the finger that reads them."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import basso as BS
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
import salar as SA
import station as Q
import umi as U
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
DY, WT, DW, DH = 1.40, 0.16, 0.92, 2.08                         # the outside of the door wall, how thick it is, the door
HG = V3((0.46, DY + 0.075, 0.0))                                # its hinge
RISE, RUN, NST, Y0 = 0.17, 0.27, 8, -0.45
RX, UX, GX = 1000.0, 1100.0, 2000.0
CEIL = 2.74
FX, FY = 1.95, 6.20                                             # the flat: half its width, its far wall
TAB = V3((0.15, 4.62, 0.0))                                     # the kitchen table
CLK = V3((-0.86, DY + WT + 0.012, 1.74))                        # our clock, beside the door


# ---------------------------------------------------------------- materials
def _nd(m):
    nt = m.node_tree
    return nt, nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new


def wallpaint(name, low, high, line, z0=1.22, stairs=False):
    """Lime wash above, oil paint below, a painted line between them; on the stairs the line climbs with the steps."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p, N, L = _nd(m)

    def ma(op, a, b=None, clamp=False):
        q = N("Math")
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                L(v, q.inputs[i])
        return q.outputs[0]
    g, sp = N("NewGeometry"), N("SeparateXYZ")
    L(g.outputs["Position"], sp.inputs[0])
    d = ma("SUBTRACT", sp.outputs[2], z0)
    if stairs:
        a = ma("MULTIPLY", ma("MINIMUM", ma("MAXIMUM", ma("SUBTRACT", Y0, sp.outputs[1]), 0.0), RUN * NST), RISE / RUN)
        sd = ma("SUBTRACT", ma("MULTIPLY", ma("GREATER_THAN", sp.outputs[0], 0.0), 2.0), 1.0)
        d = ma("SUBTRACT", d, ma("MULTIPLY", a, sd))
    lo, ln = ma("LESS_THAN", d, 0.0), ma("LESS_THAN", ma("ABSOLUTE", ma("SUBTRACT", d, 0.016)), 0.016)
    no, n2 = N("TexNoise"), N("TexNoise")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.7, 9
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 34, 6
    L(g.outputs["Position"], no.inputs["Vector"]), L(g.outputs["Position"], n2.inputs["Vector"])
    mr = N("MapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.34, 0.68, 0.70, 1.10
    L(no.outputs["Fac"], mr.inputs["Value"])
    m1, m2, mm = N("MixRGB"), N("MixRGB"), N("MixRGB")
    m1.inputs["Color1"].default_value, m1.inputs["Color2"].default_value = (*high, 1), (*low, 1)
    m2.inputs["Color2"].default_value = (*line, 1)
    mm.blend_type, mm.inputs["Fac"].default_value = "MULTIPLY", 1.0
    L(lo, m1.inputs["Fac"]), L(m1.outputs[0], m2.inputs["Color1"]), L(ln, m2.inputs["Fac"]), L(m2.outputs[0], mm.inputs["Color1"]), L(mr.outputs[0], mm.inputs["Color2"]), L(mm.outputs[0], p.inputs["Base Color"])
    L(ma("SUBTRACT", 0.92, ma("MULTIPLY", lo, 0.52)), p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = 0.3
    bu = N("Bump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.16, 0.01
    L(n2.outputs["Fac"], bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"])
    return m


def peel(name, paint, wood, amount=0.40, scale=9.0, rough=0.55):
    """Old paint that comes off in flakes, wood under it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p, N, L = _nd(m)
    tc, no, n2, rp, mx, bu, rr = N("TexCoord"), N("TexNoise"), N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("Bump"), N("ValToRGB")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = scale, 10, 0.62
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = scale * 5, 6
    L(tc.outputs["Object"], no.inputs["Vector"]), L(tc.outputs["Object"], n2.inputs["Vector"])
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = amount - 0.012, amount + 0.012
    L(no.outputs["Fac"], rp.inputs[0])
    rr.color_ramp.elements[0].color, rr.color_ramp.elements[1].color = (*[q * 0.72 for q in paint], 1), (*[q * 1.12 for q in paint], 1)
    rr.color_ramp.elements[0].position, rr.color_ramp.elements[1].position = 0.3, 0.7
    L(n2.outputs["Fac"], rr.inputs[0])
    mx.inputs["Color1"].default_value = (*wood, 1)
    L(rp.outputs[0], mx.inputs["Fac"]), L(rr.outputs[0], mx.inputs["Color2"]), L(mx.outputs[0], p.inputs["Base Color"])
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.45, 0.002
    L(rp.outputs[0], bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rough, 0.35
    return m


def tweed(name, a, b, dust, scale=260.0):
    """Heavy cloth on a uv in metres; dust lies where the uv begins (the shoulders)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p, N, L = _nd(m)
    tc, no, n2, rp, mx, sp, mr, bu = N("TexCoord"), N("TexNoise"), N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("SeparateXYZ"), N("MapRange"), N("Bump")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = scale, 3
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 7, 8
    L(tc.outputs["UV"], no.inputs["Vector"]), L(tc.outputs["UV"], n2.inputs["Vector"]), L(tc.outputs["UV"], sp.inputs[0])
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.36, 0.66
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*b, 1), (*a, 1)
    L(no.outputs["Fac"], rp.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 0.70, 0.80, 0.05
    mu = N("Math")
    mu.operation = "MULTIPLY"
    L(sp.outputs[1], mr.inputs["Value"]), L(mr.outputs[0], mu.inputs[0]), L(n2.outputs["Fac"], mu.inputs[1])
    mx.inputs["Color2"].default_value = (*dust, 1)
    L(mu.outputs[0], mx.inputs["Fac"]), L(rp.outputs[0], mx.inputs["Color1"]), L(mx.outputs[0], p.inputs["Base Color"])
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.5, 0.002
    L(no.outputs["Fac"], bu.inputs["Height"]), L(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value, p.inputs["Sheen Weight"].default_value = 0.95, 0.15, 0.15
    return m


def chalk(name, file):
    """The picture says how much chalk lies there; the rest is the door."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p, N, L = _nd(m)
    im = N("TexImage")
    im.image = bpy.data.images.load(str(BS.HOR / file), check_existing=True)
    im.image.colorspace_settings.name = "Non-Color"
    L(im.outputs[0], p.inputs["Alpha"])
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = (0.86, 0.87, 0.85, 1), 1.0, 0.0
    return m


def twoside(name, file, back=(0.66, 0.64, 0.57)):
    """Paper with a picture on one side."""
    m = VD.printed(name, file)[0]
    nt, p, N, L = _nd(m)
    g, mx = N("NewGeometry"), N("MixRGB")
    src = p.inputs["Base Color"].links[0].from_socket
    mx.inputs["Color2"].default_value = (*back, 1)
    L(g.outputs["Backfacing"], mx.inputs["Fac"]), L(src, mx.inputs["Color1"]), L(mx.outputs[0], p.inputs["Base Color"])
    return m


def eyeball(name, r):
    """The peephole: a black middle, a small warm room behind it, a dark rim. Looks along -Y."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p, N, L = _nd(m)
    tc, sp, ma, an, rp = N("TexCoord"), N("SeparateXYZ"), N("Math"), N("Math"), N("ValToRGB")
    ma.operation, ma.inputs[1].default_value = "DIVIDE", -r
    an.operation = "ARCCOSINE"
    L(tc.outputs["Object"], sp.inputs[0]), L(sp.outputs[1], ma.inputs[0]), L(ma.outputs[0], an.inputs[0]), L(an.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    tab = ((0.0, (0, 0, 0)), (0.20, (0, 0, 0)), (0.235, (1.0, 0.50, 0.10)), (0.42, (0.80, 0.26, 0.035)), (0.62, (0.16, 0.040, 0.006)), (0.80, (0, 0, 0)))
    for i, (x, c) in enumerate(tab):
        el = e[i] if i < 2 else e.new(x)
        el.position, el.color = x, (*c, 1)
    L(rp.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 1.7
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.010, 0.009, 0.008, 1), 0.04
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 1.0, 0.01
    return m, p.inputs["Emission Strength"]


def worn(m):
    """A mat that is being wiped away: returns the socket 0..1."""
    nt, p, N, L = _nd(m)
    src = p.inputs["Base Color"].links[0].from_socket
    tc, no, mx, ad, mr = N("TexCoord"), N("TexNoise"), N("MixRGB"), N("Math"), N("MapRange")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 9, 8
    L(tc.outputs["UV"], no.inputs["Vector"])
    ad.operation = "ADD"
    L(no.outputs["Fac"], ad.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.96, 1.06
    L(ad.outputs[0], mr.inputs["Value"]), L(mr.outputs[0], mx.inputs["Fac"]), L(src, mx.inputs["Color1"]), L(mx.outputs[0], p.inputs["Base Color"])
    mx.inputs["Color2"].default_value = (0.085, 0.026, 0.017, 1)
    ad.inputs[1].default_value = 0.0
    return ad.inputs[1]


def mats():
    m = BC.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["na_wall"] = wallpaint("na_wall", (0.115, 0.235, 0.195), (0.430, 0.395, 0.300), (0.090, 0.040, 0.026), 1.22, True)
    m["na_wall2"] = wallpaint("na_wall2", (0.115, 0.235, 0.195), (0.430, 0.395, 0.300), (0.090, 0.040, 0.026), 1.22)
    m["na_in"] = wallpaint("na_in", (0.330, 0.150, 0.062), (0.470, 0.330, 0.170), (0.200, 0.075, 0.040), 0.98)
    m["na_ceil"] = n("na_ceil", (0.420, 0.405, 0.350), 0.95, (0.350, 0.335, 0.290), 3, 0.1)
    m["na_ox"] = g(n("na_ox", (0.215, 0.050, 0.032), 0.30, (0.150, 0.032, 0.022), 3.5, 0.03), 0.24, 0.5)
    m["na_oxd"] = g(n("na_oxd", (0.040, 0.036, 0.034), 0.35, (0.028, 0.025, 0.024), 6, 0.03), 0.28, 0.5)
    m["na_conc"] = n("na_conc", (0.230, 0.225, 0.200), 0.95, (0.150, 0.150, 0.135), 7, 0.5)
    m["na_iron"] = g(n("na_iron", (0.030, 0.050, 0.046), 0.45, (0.022, 0.034, 0.031), 60, 0.1), 0.4, 0.5)
    m["na_rail"] = g(U._wood("na_rail", (0.230, 0.110, 0.045), (0.130, 0.058, 0.024), "y", 6.0, 0.1), 0.25, 0.5)
    for k, a in (("na_door", (0.018, 0.105, 0.110)), ("na_doory", (0.420, 0.225, 0.045)), ("na_doorr", (0.205, 0.052, 0.036)), ("na_doorg", (0.055, 0.120, 0.060))):
        m[k] = peel(k, a, (0.110, 0.058, 0.030), 0.335, 5.0, 0.42)
    m["na_frame"] = peel("na_frame", (0.330, 0.310, 0.250), (0.130, 0.070, 0.038), 0.34, 7.0, 0.5)
    m["na_chalk"] = chalk("na_chalk", "tomorrow_chalk.png")
    m["na_chalkf"] = n("na_chalkf", (0.830, 0.840, 0.820), 1.0, (0.600, 0.610, 0.600), 160, 0.4)
    m["na_wait"], m["na_yest"], m["na_tick"] = twoside("na_wait", "tomorrow_wait.jpg"), twoside("na_yest", "tomorrow_yest.jpg"), twoside("na_tick", "tomorrow_ticket.jpg", (0.62, 0.42, 0.36))
    m["na_dogs"] = g(VD.printed("na_dogs", "tomorrow_dogs.jpg")[0], 0.22, 0.5)
    m["na_mat"] = VD.printed("na_mat", "tomorrow_mat.jpg")[0]
    m["na_matk"] = worn(m["na_mat"])
    m["na_matb"] = n("na_matb", (0.250, 0.140, 0.060), 1.0, (0.170, 0.090, 0.038), 300, 0.8)
    m["na_dial"] = VD.printed("na_dial", "tomorrow_dial.jpg")[0]
    m["na_tile"] = g(VD.printed("na_tile", "tomorrow_tile.jpg")[0], 0.30, 0.45)
    m["na_board"] = VD.printed("na_board", "tomorrow_board.jpg")[0]
    m["na_rugm"] = VD.printed("na_rugm", "tomorrow_rug.jpg")[0]
    m["na_inner"], q = V.emit("na_inner", (1.0, 0.60, 0.24), 1.6)
    m["na_innerk"] = q.inputs["Emission Strength"]
    m["na_blank"] = n("na_blank", (0.660, 0.640, 0.570), 0.95, (0.610, 0.590, 0.520), 140, 0.05)
    m["na_ink"], m["na_redh"] = n("na_ink", (0.014, 0.014, 0.017), 0.4), n("na_redh", (0.360, 0.030, 0.022), 0.4)
    m["na_brass"] = met(n("na_brass", (0.640, 0.420, 0.150), 0.24, (0.440, 0.270, 0.090), 30, 0.10), 0.95)
    m["na_wood"], m["na_woodd"] = peel("na_wood", (0.150, 0.215, 0.215), (0.125, 0.066, 0.034), 0.385, 11.0, 0.5), n("na_woodd", (0.075, 0.040, 0.022), 0.6, (0.045, 0.024, 0.013), 20, 0.3)
    m["na_hand"] = peel("na_hand", (0.165, 0.215, 0.210), (0.135, 0.080, 0.046), 0.375, 24.0, 0.6)
    m["na_nail"] = n("na_nail", (0.085, 0.060, 0.042), 0.5)
    m["na_coat"], m["na_trou"] = tweed("na_coat", (0.062, 0.076, 0.044), (0.026, 0.034, 0.022), (0.250, 0.235, 0.190)), tweed("na_trou", (0.044, 0.040, 0.038), (0.022, 0.020, 0.020), (0.05, 0.045, 0.04), 220)
    m["na_shoe"], m["na_sole"] = g(n("na_shoe", (0.070, 0.034, 0.018), 0.4, (0.034, 0.018, 0.011), 14, 0.35), 0.32, 0.5), n("na_sole", (0.028, 0.020, 0.016), 0.85)
    m["na_lace"] = n("na_lace", (0.150, 0.120, 0.080), 0.95)
    m["na_eye"], m["na_eyek"] = eyeball("na_eye", 0.0285)
    m["na_blk"] = n("na_blk", (0.004, 0.004, 0.005), 0.95)
    m["na_bulb"], q = V.emit("na_bulb", (1.0, 0.70, 0.34), 14.0)
    m["na_bulbk"] = q.inputs["Emission Strength"]
    m["na_enam"], m["na_enamw"] = g(n("na_enam", (0.020, 0.075, 0.060), 0.3), 0.22, 0.5), g(n("na_enamw", (0.560, 0.540, 0.480), 0.4), 0.3, 0.5)
    m["na_pot"], m["na_leaf"], m["na_soil"] = n("na_pot", (0.330, 0.125, 0.060), 0.9, (0.250, 0.090, 0.045), 9, 0.3), g(n("na_leaf", (0.050, 0.130, 0.045), 0.45, (0.120, 0.180, 0.060), 12, 0.1), 0.35, 0.5), n("na_soil", (0.030, 0.020, 0.014), 1.0, None, 60, 0.6)
    for k, a, b, d_ in (("na_pyj", (0.360, 0.100, 0.050), (0.560, 0.500, 0.400), 0.030), ("na_pyjb", (0.045, 0.150, 0.210), (0.520, 0.500, 0.430), 0.026)):
        m[k] = VD.stripes(k, (a, a, b), d_ * 3, "X", 0.10, 0.0006, "Object")
    m["na_pyjs"], m["na_pyjbs"] = n("na_pyjs", (0.330, 0.090, 0.046), 0.95, (0.280, 0.076, 0.040), 260, 0.25), n("na_pyjbs", (0.045, 0.140, 0.200), 0.95, (0.036, 0.115, 0.165), 260, 0.25)
    m["na_gold"] = n("na_gold", (0.700, 0.460, 0.070), 0.55, (0.620, 0.400, 0.055), 30, 0.1)
    m["na_steel"] = met(n("na_steel", (0.560, 0.560, 0.550), 0.22, (0.420, 0.420, 0.415), 50, 0.05), 0.95)
    m["na_table"] = g(U._wood("na_table", (0.250, 0.125, 0.052), (0.150, 0.070, 0.028), "x", 5.0, 0.2), 0.35, 0.4)
    m["na_shade"], q = V.emit("na_shade", (1.0, 0.62, 0.28), 2.0)
    m["na_shadek"] = q.inputs["Emission Strength"]
    m["na_nite"], q = V.emit("na_nite", (0.20, 0.34, 0.62), 0.7)
    m["na_nitek"] = q.inputs["Emission Strength"]
    m["na_gap"], q = V.emit("na_gap", (1.0, 0.74, 0.40), 0.0)
    m["na_gapk"] = q.inputs["Emission Strength"]
    m["na_web"] = n("na_web", (0.300, 0.310, 0.320), 0.9)
    m["na_news"] = n("na_news", (0.440, 0.425, 0.380), 0.95, (0.300, 0.290, 0.265), 90, 0.05)
    m["na_umb"], m["na_mac"], m["na_shirt"], m["na_wool"] = g(n("na_umb", (0.030, 0.034, 0.050), 0.45, (0.024, 0.027, 0.040), 200, 0.1), 0.4, 0.5), g(n("na_mac", (0.480, 0.290, 0.040), 0.4, (0.420, 0.250, 0.034), 20, 0.05), 0.35, 0.5), n("na_shirt", (0.115, 0.190, 0.280), 0.95, (0.090, 0.150, 0.225), 260, 0.2), n("na_wool", (0.260, 0.060, 0.075), 1.0, (0.200, 0.045, 0.058), 240, 0.5)
    for i, c in enumerate(((1.0, 0.45, 0.12), (0.20, 0.75, 1.0), (1.0, 0.25, 0.45), (0.45, 1.0, 0.40))):
        m[f"na_l{i}"], q = V.emit(f"na_l{i}", c, 9.0)
        m[f"na_l{i}k"] = q.inputs["Emission Strength"]
    m["na_eyec"] = _cateye()
    m["na_pinkn"] = g(n("na_pinkn", (0.420, 0.170, 0.150), 0.5), 0.4, 0.4)
    m["na_lidc"], m["na_orange"] = n("na_lidc", (0.420, 0.185, 0.060), 0.9, (0.300, 0.120, 0.036), 300, 0.4), n("na_orange", (0.640, 0.220, 0.020), 0.5, (0.560, 0.180, 0.016), 90, 0.25)
    m["na_white"] = n("na_white", (0.600, 0.590, 0.560), 0.95)
    return m


def _cateye():
    m = bpy.data.materials.new("na_eyec")
    m.use_nodes = True
    nt, p, N, L = _nd(m)
    tc, sp, rp = N("TexCoord"), N("SeparateXYZ"), N("ValToRGB")

    def ma(op, a, b=0.0):
        q = N("Math")
        q.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                L(v, q.inputs[i])
        return q.outputs[0]
    L(tc.outputs["Object"], sp.inputs[0])
    r = ma("SQRT", ma("ADD", ma("POWER", ma("MULTIPLY", sp.outputs[0], 1 / 0.0052), 2.0), ma("POWER", ma("MULTIPLY", sp.outputs[2], 1 / 0.0120), 2.0)))
    r = ma("ADD", r, ma("MULTIPLY", ma("GREATER_THAN", sp.outputs[1], 0.0), 9.0))
    L(r, rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.92, (0.004, 0.004, 0.004, 1), 0.99, (0.300, 0.420, 0.080, 1)
    L(rp.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = 0.08, 1.0
    p.inputs["Emission Strength"].default_value = 0.12
    L(rp.outputs[0], p.inputs["Emission Color"])
    return m


# ---------------------------------------------------------------- doors, papers, clocks
def quad(name, w, h, m, par, at=(0, 0, 0), nx=2, nz=2, flat=False):
    """An upright picture facing -Y (flat: it lies there and is read from -Y)."""
    X, Z = np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, nz)
    P = [[(x + at[0], at[1] + (z if flat else 0), at[2] + (0 if flat else z)) for x in X] for z in Z]
    return BL.sheet(name, P, [[(u, v) for u in np.linspace(0, 1, nx)] for v in np.linspace(0, 1, nz)], m, par)


class Sheet:
    """A paper, 42 x 29 cm: the writing faces -Y, its middle is the origin. set(M, bend, curl)."""

    def __init__(self, m, key, w=0.420, h=0.294):
        self.w, self.h, self.nx, self.nz = w, h, 15, 11
        self.o = quad("na_sheet_" + key, w, h, m[key], None, (0, 0, 0), self.nx, self.nz)
        self.P = np.array([tuple(q.co) for q in self.o.data.vertices])
        self.set()

    def set(self, M=None, bend=0.0, curl=0.0):
        """bend: the lower edge comes forward; curl: the two sides come forward."""
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is None:
            return
        P = self.P.copy()
        u, v = P[:, 0] / (self.w / 2), 0.5 - P[:, 2] / self.h
        P[:, 1] -= bend * v ** 2 + curl * u ** 2
        P[:, 2] += 0.35 * abs(bend) * v ** 2
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()
        self.o.matrix_world = M


class Dial:
    """A clock that looks along -Y. set(hour): 23.967 is two minutes to twelve."""

    def __init__(self, m, r, par, at=(0, 0, 0), rim="na_brass", sec=True, turn=0.0):
        e = self.e = H.empty("na_clock", par, at)
        e.rotation_euler.z = turn
        q = lathe("na_rim", [(r * 0.98, 0.0), (r * 1.02, r * 0.10), (r * 1.08, r * 0.16), (r * 1.16, r * 0.14), (r * 1.18, r * 0.04), (r * 1.14, -r * 0.06), (r * 0.2, -r * 0.06)], m[rim], e, (0, 0, 0), 72, False)
        q.rotation_euler.x = PI / 2
        n = 64
        vs = [(0, 0, 0)] + [(r * C(2 * PI * i / n), 0, r * S(2 * PI * i / n)) for i in range(n)]
        o = E.solid("na_face", vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m["na_dial"], e, False)
        uv = o.data.uv_layers.new(name="uv")
        for lp in o.data.loops:
            x, _, z = vs[lp.vertex_index]
            uv.data[lp.index].uv = (x / (2 * r) + 0.5, z / (2 * r) + 0.5)
        self.h = []
        for i, (L, w, k) in enumerate(((0.52, 0.062, "na_ink"), (0.80, 0.042, "na_ink"), (0.86, 0.014, "na_redh"))):
            g = H.empty("na_hnd", e, (0, -r * (0.030 + 0.022 * i), 0))
            bx("na_hndb", (0, 0, r * L * 0.41), (r * w, r * 0.012, r * L * 1.18), m[k], g, 0.0)
            self.h.append(g)
            if i == 2 and not sec:
                show(fam(g), False)
        q = lathe("na_boss", [(0.0001, r * 0.10), (r * 0.05, r * 0.10), (r * 0.055, r * 0.02)], m["na_ink"], e, (0, 0, 0), 20, False)
        q.rotation_euler.x = PI / 2
        self.set(23.0)

    def set(self, h, sec=0.0):
        self.h[0].rotation_euler.y = 2 * PI * (h % 12) / 12
        self.h[1].rotation_euler.y = 2 * PI * (h % 1.0)
        self.h[2].rotation_euler.y = 2 * PI * sec / 60


class Door:
    """A door in the wall whose outside is y = DY; it opens inwards. open(angle), lever(k 0..1). par: where the wall stands."""

    def __init__(self, m, key, par, at=HG, chalked=False, num=None):
        h = self.hinge = H.empty("na_hinge", par, at)
        w, d = DW - 0.012, 0.042
        bx("na_leaf", (-w / 2, 0, (0.026 + DH - 0.005) / 2), (w, d, DH - 0.031), m[key], h, 0.002)
        for sg in (-1, 1):                                      # a raised border
            for c_, s_ in (((-w / 2, 0.10), (w - 0.08, 0.030)), ((-w / 2, DH - 0.075), (w - 0.08, 0.030)), ((-0.052, DH / 2), (0.030, DH - 0.20)), ((-w + 0.052, DH / 2), (0.030, DH - 0.20))):
                bx("na_bord", (c_[0], sg * (d / 2 + 0.003), c_[1]), (s_[0], 0.011, s_[1]), m[key], h, 0.004)
        x = self.hx = -w + 0.098
        self.lv = []
        for sg in (-1, 1):
            bx("na_plate", (x, sg * (d / 2 + 0.003), 0.985), (0.046, 0.008, 0.215), m["na_brass"], h, 0.003)
            q = lathe("na_key", [(0.0001, 0.0), (0.0075, 0.0), (0.0075, 0.004), (0.0001, 0.004)], m["na_blk"], h, (0, 0, 0), 20)
            q.matrix_local = tr((x, sg * (d / 2 + 0.0055), 0.925)) @ rot(sg * -PI / 2, 4, "X")
            e = H.empty("na_lever", h, (x, sg * (d / 2 + 0.006), 1.035))
            D.tube("na_lva", [V3((0, 0, 0)), V3((0, sg * 0.044, 0)), V3((0.012, sg * 0.052, 0)), V3((0.060, sg * 0.052, 0.001)), V3((0.122, sg * 0.049, -0.004))], 0.0088, m["na_brass"], e)
            SA.BY_ball("na_lvb", 0.0125, m["na_brass"], e, 20, 14).location = (0.124, sg * 0.049, -0.004)
            self.lv.append(e)
        for sg in (-1, 1):                                      # the peephole of the door itself
            q = lathe("na_peep", [(0.0001, 0.0045), (0.0060, 0.0045), (0.0085, 0.0070), (0.0125, 0.0060), (0.0140, 0.0)], m["na_brass"], h, (0, 0, 0), 30)
            q.matrix_local = tr((-w / 2, sg * d / 2, 1.560)) @ rot(-sg * -PI / 2, 4, "X")
            SA.BY_ball("na_peepg", 0.0062, m["na_blk"], h, 18, 12).location = (-w / 2, sg * (d / 2 + 0.0035), 1.560)
        if num:
            K.text("na_num", num, 0.115, m["na_brass"], (-w / 2, -d / 2 - 0.004, 1.735), (PI / 2, 0, 0), h, 0.003)
        self.T = V3((-w / 2 + 0.030, -d / 2 - 0.0012, 1.080))   # the middle of the writing
        if chalked:
            quad("na_words", 0.660, 0.660, m["na_chalk"], h, self.T)
            bx("na_bolt", (-w + 0.100, d / 2 + 0.014, 1.420), (0.150, 0.014, 0.016), m["na_brass"], h, 0.004)
        self.set()

    def set(self, open_=0.0, lever=0.0):
        self.hinge.rotation_euler.z = -open_
        for e in self.lv:
            e.rotation_euler.y = 0.72 * lever

    def tip(self, side=-1):
        """Where the end of the lever is, in the world (call after set)."""
        bpy.context.view_layer.update()
        return self.lv[0 if side < 0 else 1].matrix_world @ V3((0.085, side * 0.050, 0.0))


def frame_(m, par, x=0.0, y=DY, w=DW, h=DH):
    """The door frame, seen from both sides, and the threshold."""
    for a in (-1, 1):
        bx("na_fr", (x + a * (w / 2 + 0.030), y + WT / 2, h / 2), (0.060, WT + 0.030, h), m["na_frame"], par, 0.004)
    bx("na_fr", (x, y + WT / 2, h + 0.030), (w + 0.12, WT + 0.030, 0.060), m["na_frame"], par, 0.004)
    bx("na_th", (x, y + WT / 2, -0.004), (w, WT + 0.01, 0.012), m["na_oxd"], par, 0.002)


class Lamp:
    """A bulb under an enamel shade on a long flex. set(swing x, swing y, how bright)."""

    def __init__(self, m, par, at, drop=0.36):
        self.m = m
        e = self.e = H.empty("na_lamp", par, at)
        D.tube("na_flex", [V3((0, 0, 0)), V3((0, 0, -drop / 2)), V3((0, 0, -drop))], 0.0032, m["na_ink"], e)
        o = lathe("na_shd", [(0.018, 0.075), (0.030, 0.055), (0.060, 0.045), (0.150, -0.020), (0.153, -0.027)], m["na_enam"], e, (0, 0, -drop), 60, False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        lathe("na_shdi", [(0.026, 0.050), (0.056, 0.040), (0.146, -0.022)], m["na_enamw"], e, (0, 0, -drop), 60, False)
        lathe("na_sock", [(0.0001, 0.085), (0.017, 0.080), (0.019, 0.030), (0.015, 0.020)], m["na_ink"], e, (0, 0, -drop), 24)
        self.b = SA.BY_ball("na_blb", 0.032, m["na_bulb"], e, 28, 20)
        self.b.location = (0, 0, -drop - 0.008)
        self.b.visible_shadow = False
        self.drop = drop

    def set(self, sx=0.0, sy=0.0):
        self.e.rotation_euler = (sx, sy, 0)


# ---------------------------------------------------------------- the stairs
def jaali(m, par, x0, x1, z0, z1, y, c=0.215):
    """A wall of pierced blocks: a square with a tilted square in it."""
    L = []
    nx, nz = round((x1 - x0) / c), round((z1 - z0) / c)
    cx, cz = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx + 1):
        L.append((tr((x0 + i * cx, y, (z0 + z1) / 2)), (0.034, 0.090, z1 - z0)))
    for j in range(nz + 1):
        L.append((tr(((x0 + x1) / 2, y + 0.0015, z0 + j * cz)), (x1 - x0, 0.090, 0.034)))
    for i in range(nx):
        for j in range(nz):
            X, Z = x0 + (i + 0.5) * cx, z0 + (j + 0.5) * cz
            for sx in (-1, 1):
                for sz in (-1, 1):
                    L.append((tr((X + sx * cx / 4, y + 0.003, Z + sz * cz / 4)) @ rot(sx * sz * PI / 4, 4, "Y"), (c * 0.72, 0.070, 0.022)))
    return BZ.boxes("na_jaali", L, m["na_conc"], par)


def plant(m, par, at, k=1.0, n=13, seed=3, h=0.62):
    """Stiff upright leaves in a clay pot."""
    e = H.empty("na_plant", par, at)
    e.scale = (k,) * 3
    lathe("na_potb", [(0.0001, 0.012), (0.085, 0.012), (0.098, 0.002), (0.128, 0.205), (0.146, 0.207), (0.150, 0.245), (0.136, 0.247), (0.124, 0.215), (0.0001, 0.215)], m["na_pot"], e, (0, 0, 0), 48)
    lathe("na_soilb", [(0.0001, 0.226), (0.128, 0.220)], m["na_soil"], e, (0, 0, 0), 40, False)
    r = random.Random(seed)
    for i in range(n):
        a, d, L = 2 * PI * i / n + r.uniform(-.3, .3), r.uniform(0.015, 0.075), h * r.uniform(0.6, 1.1)
        dx, dy = C(a), S(a)
        tw, ln = r.uniform(-0.8, 0.8), r.uniform(0.05, 0.26)
        rows = []
        for j in range(12):
            u = j / 11
            w = 0.030 * (0.55 + 1.5 * u * (1 - u)) * (1 - u ** 5) + 0.0008
            q = a + PI / 2 + tw * u
            c = V3((dx * (d + ln * u * u), dy * (d + ln * u * u), 0.205 + L * u))
            sd, nn = V3((C(q), S(q), 0)), V3((-S(q), C(q), 0))
            rows.append([tuple(c + sd * w), tuple(c + nn * 0.004 * (1 - u)), tuple(c - sd * w), tuple(c - nn * 0.004 * (1 - u) + nn * 0.002)])
        D.loft("na_lf", rows, m["na_leaf"], e)
    return e


class Landing:
    """The second floor. set(on). .door is ours, .lamp hangs in front of it."""

    def __init__(self, m):
        e = self.e = H.empty("na_land")
        W = 1.32
        w, ox = m["na_wall"], m["na_ox"]
        bx("na_fl", (0, (Y0 + DY + 0.1) / 2, -0.07), (2 * W + 0.3, DY + 0.1 - Y0, 0.14), ox, e, 0.004)
        for c_, s_ in (((0, DY - 0.05, 0.0006), (2 * W, 0.10, 0.0012)), ((-W + 0.05, 0.42, 0.0006), (0.10, 1.75, 0.0011)), ((W - 0.05, 0.42, 0.0006), (0.10, 1.75, 0.0011))):
            bx("na_flb", c_, s_, m["na_oxd"], e, 0.0)
        bx("na_ce", (0, (Y0 + DY + 0.1) / 2, CEIL + 0.07), (2 * W + 0.3, DY + 0.1 - Y0, 0.14), m["na_ceil"], e, 0.0)
        a = DW / 2 + 0.06
        for x0, x1, z0, z1 in ((-W, -a, 0, CEIL), (a, W, 0, CEIL), (-a, a, DH + 0.06, CEIL)):
            bx("na_wd", ((x0 + x1) / 2, DY + WT / 2, (z0 + z1) / 2), (x1 - x0, WT - 0.002, z1 - z0), w, e, 0.0)
        ye = Y0 - NST * RUN - 1.14
        for s in (-1, 1):
            bx("na_ws", (s * (W + 0.06), (ye + DY + 0.1) / 2, 1.3), (0.12, DY + 0.1 - ye, 6.4), w, e, 0.0)
        frame_(m, e)
        self.door = Door(m, "na_door", e, HG, True, "12")
        # two flights: up on +X, down on -X, and the platforms halfway
        top = NST * RISE
        ym = Y0 - NST * RUN
        for i in range(NST):
            y = Y0 - RUN * (i + 0.5)
            z = RISE * (i + 1)
            bx("na_su", (0.68, y, z - RISE / 2), (1.24, RUN + 0.022, RISE), ox, e, 0.006)
            if i > 1:
                bx("na_sub", (0.68, y, z - RISE - 0.09), (1.24, RUN + 0.024, 0.20), m["na_ceil"], e, 0.0)
            z = -RISE * (i + 1)
            bx("na_sd", (-0.68, y, z - 0.16), (1.24, RUN + 0.022, 0.32), ox, e, 0.006)
            bx("na_ss", (0, y, z - 0.38), (0.135, RUN + 0.030, 0.70), m["na_oxd"], e, 0.0)         # nobody sees the sky between the flights
            if i < 2:
                bx("na_st", (0.022, y, RISE * (i + 1) - 0.20), (0.070, RUN + 0.030, 0.36), m["na_oxd"], e, 0.0)
        bx("na_fr", (0, Y0 + 0.070, -0.17), (2.6, 0.10, 0.12), m["na_oxd"], e, 0.0)
        for z in (top, -top):
            bx("na_pl", (0, ym - 0.57, z - 0.08), (2 * W, 1.16, 0.16), ox, e, 0.006)
        bx("na_wb", (0, ym - 1.20, (top - top) / 2 + 0.0), (2 * W, 0.10, 2 * top), w, e, 0.0)
        jaali(m, e, -W, W, top + 0.02, top + 2.80, ym - 1.18)
        bx("na_wt", (0, ym - 1.20, top + 3.4), (2 * W, 0.10, 1.2), w, e, 0.0)
        # iron bars and a wooden rail that thousands of hands have polished
        L, P = [], []
        for i in range(NST):
            for f in (0.25, 0.75):
                y = Y0 - RUN * (i + f)
                z = RISE * (i + 1)
                L.append((tr((0.055, y, z + 0.43)), (0.012, 0.012, 0.86 + 0.10 * (0.5 - f))))
                z = -RISE * (i + 1)
                L.append((tr((-0.055, y, z + 0.46)), (0.012, 0.012, 0.92 + 0.10 * (f - 0.5))))
        BZ.boxes("na_bars", L, m["na_iron"], e)
        hz = 0.90
        D.tube("na_ru", [V3((0.055, Y0 + 0.03, hz)), V3((0.055, Y0 - 0.02, hz + 0.05)), V3((0.055, (Y0 + ym) / 2, hz + top / 2 + 0.10)), V3((0.055, ym, hz + top + 0.10))], 0.023, m["na_rail"], e)
        D.tube("na_rd", [V3((-0.055, Y0 + 0.03, hz)), V3((-0.055, Y0 - 0.06, hz)), V3((-0.055, (Y0 + ym) / 2, hz - top / 2)), V3((-0.055, ym, hz - top))], 0.023, m["na_rail"], e)
        bx("na_new", (0, Y0 + 0.035, 0.47), (0.075, 0.075, 0.94), m["na_rail"], e, 0.006)
        SA.BY_ball("na_newb", 0.052, m["na_brass"], e, 32, 22).location = (0, Y0 + 0.035, 0.985)
        self.lamp = Lamp(m, e, (0.0, DY - 0.235, 2.60), 0.085)      # it hangs from an arm over our door
        D.tube("na_arm", [V3((0, DY, 2.47)), V3((0, DY - 0.06, 2.50)), V3((0, DY - 0.13, 2.60)), V3((0, DY - 0.20, 2.625)), V3((0, DY - 0.235, 2.595))], 0.0095, m["na_iron"], e)
        lathe("na_armp", [(0.0001, 0.010), (0.034, 0.008), (0.040, 0.0)], m["na_iron"], e, (0, 0, 0), 32).matrix_local = tr((0, DY, 2.47)) @ rot(PI / 2, 4, "X")
        plant(m, e, (1.10, 1.17, 0))
        plant(m, e, (0.88, 1.24, 0), 0.62, 9, 8)
        # slippers beside the door: big, small, smaller
        for i, (x, k, key) in enumerate(((-0.72, 1.0, "bi_b2"), (-0.98, 0.70, "bi_b1"), (-1.17, 0.55, "bi_b3"))):
            for s in (-1, 1):
                q = slipper(m, e, key)
                q.matrix_local = tr((x + s * 0.052 * k, 1.23 - 0.03 * (s > 0), 0)) @ rot(PI + 0.10 * s - 0.06 * i, 4, "Z") @ Matrix.Scale(k, 4)
        bx("na_meter", (-0.98, DY - 0.045, 1.78), (0.26, 0.09, 0.34), m["na_iron"], e, 0.006)
        q = lathe("na_metg", [(0.0001, 0.006), (0.062, 0.006), (0.070, 0.0)], m["na_enamw"], e, (0, 0, 0), 36)
        q.matrix_local = tr((-0.98, DY - 0.091, 1.82)) @ rot(PI / 2, 4, "X")
        D.tube("na_cab", [V3((-0.98, DY - 0.03, 1.95)), V3((-0.98, DY - 0.03, 2.4)), V3((-0.98, DY - 0.03, CEIL))], 0.010, m["na_iron"], e)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on


def slipper(m, par, key):
    """A rubber sandal, 25 cm, toe toward -Y."""
    e = H.empty("na_slip", par)
    ring = lambda z, k: [(k * 0.046 * C(a) * (1 + 0.16 * max(0, -S(a))), k * 0.128 * S(a), z) for a in [2 * PI * i / 40 for i in range(40)]]    # noqa: E731
    D.loft("na_slb", [ring(0.0, 0.97), ring(0.004, 1.0), ring(0.014, 1.0), ring(0.017, 0.97)], m[key], e)
    for s in (-1, 1):
        D.tube("na_sls", [V3((0, -0.072, 0.018)), V3((s * 0.016, -0.045, 0.043)), V3((s * 0.040, 0.012, 0.016))], 0.0055, m["na_ink"], e)
    return e


class Front:
    """Somebody else's door, at x = x0: a piece of the same house. sign: "mat" or "dogs"."""

    def __init__(self, m, x0, key, sign, num):
        e = self.e = H.empty("na_front", None, (x0, 0, 0))
        W, w = 1.32, m["na_wall2"]
        bx("na_fl2", (0, 0.2, -0.07), (2 * W + 0.3, 2.6, 0.14), m["na_ox"], e, 0.0)
        bx("na_flb", (0, DY - 0.05, 0.0006), (2 * W, 0.10, 0.0012), m["na_oxd"], e, 0.0)
        bx("na_ce2", (0, 0.2, CEIL + 0.07), (2 * W + 0.3, 2.6, 0.14), m["na_ceil"], e, 0.0)
        a = DW / 2 + 0.06
        for x0_, x1, z0, z1 in ((-W, -a, 0, CEIL), (a, W, 0, CEIL), (-a, a, DH + 0.06, CEIL)):
            bx("na_wd2", ((x0_ + x1) / 2, DY + WT / 2, (z0 + z1) / 2), (x1 - x0_, WT - 0.002, z1 - z0), w, e, 0.0)
        for s in (-1, 1):
            bx("na_ws2", (s * (W + 0.06), 0.2, 1.4), (0.12, 2.6, 2.8), w, e, 0.0)
        frame_(m, e)
        self.door = Door(m, key, e, HG, False, num)
        self.lamp = Lamp(m, e, (0.0, 0.42, CEIL), 0.30)
        if sign == "mat":
            quad("na_mat", 0.90, 0.54, m["na_mat"], e, (0, 0.96, 0.0165), 2, 2, True)
            bx("na_matu", (0, 0.96, 0.008), (0.90, 0.54, 0.0150), m["na_matb"], e, 0.004)
            plant(m, e, (0.98, 1.15, 0), 0.9, 11, 5)
        else:
            quad("na_dogp", 0.300, 0.366, m["na_dogs"], self.door.hinge, (-DW / 2, -0.0285, 1.13))
            bx("na_dogb", (-DW / 2, -0.0245, 1.13), (0.300, 0.0060, 0.366), m["na_enamw"], self.door.hinge, 0.002)
            plant(m, e, (0.90, 1.14, 0), 1.0, 14, 6, 0.55)
            plant(m, e, (-0.98, 1.16, 0), 0.7, 9, 9)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on


class Gate:
    """The street door, seen from the street (the wall is y = 0 and we stand at -Y). .leaf is the door that says PULL, .put(M) carries it."""

    def __init__(self, m):
        e = self.e = H.empty("na_gate", None, (GX, 0, 0))
        w = m["na_wall2"]
        bx("na_gr", (0, -2.2, -0.05), (7.0, 5.0, 0.10), m["na_conc"], e, 0.0)
        bx("na_gst", (0, -0.42, 0.06), (1.9, 0.84, 0.12), m["na_ox"], e, 0.008)
        a = 0.58
        for x0, x1, z0, z1 in ((-3.4, -a, 0, 4.2), (a, 3.4, 0, 4.2), (-a, a, 2.50, 4.2)):
            bx("na_gw", ((x0 + x1) / 2, 0.10, (z0 + z1) / 2), (x1 - x0, 0.20, z1 - z0), w, e, 0.0)
        for s in (-1, 1):
            bx("na_gf", (s * (a - 0.03), 0.08, 1.31), (0.07, 0.22, 2.38), m["na_frame"], e, 0.004)
        bx("na_gf", (0, 0.08, 2.47), (2 * a, 0.22, 0.07), m["na_frame"], e, 0.004)
        # what one sees through the hole: a dim hall, the first steps
        bx("na_gh", (0, 1.6, 0.06), (2.4, 2.9, 0.12), m["na_ox"], e, 0.0)
        bx("na_gh2", (0, 2.95, 1.4), (2.4, 0.1, 2.8), w, e, 0.0)
        for s in (-1, 1):
            bx("na_gh3", (s * 1.2, 1.6, 1.4), (0.1, 2.7, 2.8), w, e, 0.0)
        bx("na_gh4", (0, 1.6, 2.75), (2.4, 2.9, 0.1), m["na_ceil"], e, 0.0)
        for i in range(5):
            bx("na_ghs", (0.35, 1.9 + 0.27 * i, 0.12 + 0.17 * (i + 0.5)), (1.1, 0.29, 0.17), m["na_ox"], e, 0.005)
        for s in (-1, 1):
            plant(m, e, (s * 0.98, -0.32, 0.12), 0.95, 12, 14 + s)
        for i, x in enumerate((-2.2, 2.2)):                     # two windows
            bx("na_gwi", (x, -0.02, 1.75), (0.86, 0.06, 1.06), m["na_frame"], e, 0.006)
            bx("na_gwg", (x, -0.052, 1.75), (0.74, 0.004, 0.94), m["na_shade"] if i else m["na_nite"], e, 0.0)
            BZ.boxes("na_gwb", [(tr((x + 0.74 * (j / 6 - 0.5), -0.066, 1.75)), (0.014, 0.014, 0.94)) for j in range(1, 6)], m["na_iron"], e)
        self.lamp = Lamp(m, e, (0, -0.55, 3.10), 0.30)
        bx("na_garm", (0, -0.26, 3.11), (0.03, 0.58, 0.03), m["na_iron"], e, 0.004)
        g = self.leaf = H.empty("na_gleaf")
        W_, H_ = 1.06, 2.28
        bx("na_gl", (0, 0, H_ / 2), (W_, 0.045, H_), m["na_doorg"], g, 0.003)
        for z0, z1 in ((0.16, 0.92), (1.42, 2.12)):
            for s in (-1, 1):
                for c_, s_ in (((0, z0), (W_ - 0.24, 0.028)), ((0, z1), (W_ - 0.24, 0.028)), ((-(W_ - 0.26) / 2, (z0 + z1) / 2), (0.028, z1 - z0)), (((W_ - 0.26) / 2, (z0 + z1) / 2), (0.028, z1 - z0))):
                    bx("na_glp", (c_[0], s * 0.026, c_[1]), (s_[0], 0.014, s_[1]), m["na_doorg"], g, 0.004)
        bx("na_pullp", (0.02, -0.0255, 1.165), (0.46, 0.006, 0.170), m["na_brass"], g, 0.002)
        K.text("na_pull", "PULL", 0.150, m["na_ink"], (0.02, -0.0295, 1.165), (PI / 2, 0, 0), g, 0.0008, str(BS.HOR.parent / "fonts/Inter-Black.otf"))
        for z in (0.42, 1.78):                                  # the hinges, torn out with their screws
            bx("na_hin", (0.545, -0.010, z), (0.050, 0.010, 0.12), m["na_steel"], g, 0.002)
        D.tube("na_ghd", [V3((-0.42, -0.02, 0.98)), V3((-0.42, -0.075, 1.00)), V3((-0.42, -0.080, 1.165)), V3((-0.42, -0.075, 1.33)), V3((-0.42, -0.02, 1.35))], 0.011, m["na_brass"], g)
        self.all = [o for o in fam(e) + fam(g) if o.type != "EMPTY"]
        self.put()
        self.v = True

    def put(self, M=None):
        self.leaf.matrix_world = M if M is not None else FAR

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on
        if not on:
            self.put()


# ---------------------------------------------------------------- our flat
def tumbler(m, par, at, k=1.0, cup=True):
    """A steel beaker in its little bowl."""
    e = H.empty("na_cup", par, at)
    e.scale = (k,) * 3
    if cup:
        lathe("na_dab", [(0.0001, 0.004), (0.030, 0.004), (0.043, 0.030), (0.048, 0.031), (0.046, 0.026), (0.032, 0.0), (0.0001, 0.0)], m["na_steel"], e, (0, 0, 0), 40)
    z = 0.005 if cup else 0.0
    lathe("na_tum", [(0.0001, z + 0.004), (0.024, z + 0.004), (0.030, z + 0.082), (0.036, z + 0.088), (0.0355, z + 0.090), (0.0285, z + 0.083), (0.0255, z), (0.0001, z)], m["na_steel"], e, (0, 0, 0), 40)
    lathe("na_tea", [(0.0001, z + 0.066), (0.0285, z + 0.066)], m["na_woodd"], e, (0, 0, 0), 30, False)
    return e


def tray(name, x0, x1, y0, y1, z, m, par, rep):
    """A floor whose picture repeats every rep metres."""
    X, Y = np.linspace(x0, x1, 2), np.linspace(y0, y1, 2)
    return BL.sheet(name, [[(x, y, z) for x in X] for y in Y], [[(x / rep, y / rep) for x in X] for y in Y], m, par)


class Flat:
    """Behind the door: a room with a rug, then an opening, then the kitchen with its table. set(on)."""

    def __init__(self, m):
        e = self.e = H.empty("na_flat")
        w, yi = m["na_in"], DY + WT
        yp = 3.70                                               # the wall between room and kitchen
        tray("na_fltile", -FX, FX, yi - 0.001, FY, 0.0, m["na_tile"], e, 0.80)
        bx("na_fc", (0, (yi + FY) / 2, CEIL + 0.05), (2 * FX + 0.2, FY - yi + 0.1, 0.1), m["na_ceil"], e, 0.0)
        a = DW / 2 + 0.06
        for x0, x1, z0, z1 in ((-FX, -a, 0, CEIL), (a, FX, 0, CEIL), (-a, a, DH + 0.06, CEIL)):
            bx("na_iw", ((x0 + x1) / 2, yi + 0.005, (z0 + z1) / 2), (x1 - x0, 0.010, z1 - z0), w, e, 0.0)
        for s in (-1, 1):
            bx("na_iw", (s * (FX + 0.05), (yi + FY) / 2, CEIL / 2), (0.10, FY - yi, CEIL), w, e, 0.0)
        o0, o1, oh = -0.72, 1.02, 2.28
        for x0, x1, z0, z1 in ((-FX, o0, 0, CEIL), (o1, FX, 0, CEIL), (o0, o1, oh, CEIL)):
            bx("na_iw", ((x0 + x1) / 2, yp, (z0 + z1) / 2), (x1 - x0, 0.12, z1 - z0), w, e, 0.0)
        # the far wall with the kitchen window
        wx0, wx1, wz0, wz1 = -0.55, 0.85, 1.12, 2.16
        for x0, x1, z0, z1 in ((-FX, wx0, 0, CEIL), (wx1, FX, 0, CEIL), (wx0, wx1, 0, wz0), (wx0, wx1, wz1, CEIL)):
            bx("na_iw", ((x0 + x1) / 2, FY + 0.06, (z0 + z1) / 2), (x1 - x0, 0.12, z1 - z0), w, e, 0.0)
        bx("na_wn", ((wx0 + wx1) / 2, FY + 0.30, (wz0 + wz1) / 2), (wx1 - wx0 + 0.5, 0.01, wz1 - wz0 + 0.5), m["na_nite"], e, 0.0)
        L = [(tr((wx0 + (wx1 - wx0) * i / 8, FY + 0.085, (wz0 + wz1) / 2)), (0.013, 0.013, wz1 - wz0)) for i in range(9)] + [(tr(((wx0 + wx1) / 2, FY + 0.085, wz0 + (wz1 - wz0) * j / 3)), (wx1 - wx0, 0.016, 0.016)) for j in range(4)]
        BZ.boxes("na_wbar", L, m["na_iron"], e)
        for c_, s_ in ((((wx0 + wx1) / 2, FY - 0.005, wz0 - 0.02), (wx1 - wx0 + 0.14, 0.05, 0.05)), (((wx0 + wx1) / 2, FY - 0.004, wz1 + 0.02), (wx1 - wx0 + 0.14, 0.03, 0.05)), ((wx0 - 0.02, FY - 0.004, (wz0 + wz1) / 2), (0.05, 0.03, wz1 - wz0)), ((wx1 + 0.02, FY - 0.004, (wz0 + wz1) / 2), (0.05, 0.03, wz1 - wz0))):
            bx("na_wfr", c_, s_, m["na_frame"], e, 0.004)
        # a counter with steel pots, a shelf with cups in a row
        bx("na_ct", (0, FY - 0.29, 0.425), (2 * FX, 0.56, 0.85), m["na_doory"], e, 0.0)
        bx("na_ctt", (0, FY - 0.30, 0.87), (2 * FX, 0.60, 0.04), m["na_oxd"], e, 0.004)
        for i in range(6):
            bx("na_ctd", (-1.62 + 0.65 * i, FY - 0.575, 0.44), (0.57, 0.016, 0.72), m["na_doory"], e, 0.006)
            SA.BY_ball("na_ctk", 0.013, m["na_brass"], e, 16, 12).location = (-1.40 + 0.65 * i, FY - 0.592, 0.66)
        for x, r, h in ((-1.45, 0.130, 0.19), (-1.12, 0.095, 0.13), (1.20, 0.150, 0.24), (1.55, 0.100, 0.15)):
            lathe("na_pan", [(0.0001, 0.0), (r * 0.86, 0.0), (r, h * 0.30), (r * 0.98, h * 0.80), (r * 0.86, h), (r * 0.98, h * 1.03), (r * 0.99, h * 1.06), (r * 0.5, h * 1.16), (r * 0.12, h * 1.18), (r * 0.12, h * 1.27), (0.0001, h * 1.28)], m["na_steel"], e, (x, FY - 0.28, 0.89), 48)
        bx("na_shf", (-1.35, FY - 0.11, 1.62), (1.05, 0.20, 0.025), m["na_table"], e, 0.003)
        for i in range(6):
            tumbler(m, e, (-1.78 + 0.165 * i, FY - 0.11, 1.633), 1.0, False)
        # the table, three chairs, a lamp above it
        T = TAB
        bx("na_tb", (T.x, T.y, 0.735), (1.02, 0.72, 0.035), m["na_table"], e, 0.006)
        bx("na_tba", (T.x, T.y, 0.68), (0.92, 0.62, 0.075), m["na_table"], e, 0.0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("na_tbl", (T.x + sx * 0.44, T.y + sy * 0.29, 0.36), (0.050, 0.050, 0.72), m["na_table"], e, 0.004)
        for x, y, t_ in ((T.x - 0.78, T.y - 0.10, -1.45), (T.x + 0.80, T.y + 0.04, 1.62)):
            BS.chair(m, e, (x, y, 0), t_, 0.98)
        lathe("na_jug", [(0.0001, 0.004), (0.050, 0.004), (0.062, 0.05), (0.050, 0.12), (0.034, 0.16), (0.040, 0.185), (0.037, 0.186), (0.031, 0.16), (0.0001, 0.02)], m["na_steel"], e, (T.x - 0.47, T.y - 0.10, 0.753), 44)
        self.klamp = Lamp(dict(m, na_bulb=m["na_shade"]), e, (T.x, T.y - 0.10, CEIL), 0.62)
        # the room: a lamp, a rug, a low bench with cushions, hooks beside the door
        self.lamp = Lamp(m, e, (0.0, 2.62, CEIL), 0.34)
        P = [[(0.10 + x, 2.55 + y, 0.006) for x in np.linspace(-0.98, 0.98, 2)] for y in np.linspace(-0.66, 0.66, 2)]
        BL.sheet("na_rug", P, [[(u, v) for u in (0, 1)] for v in (0, 1)], m["na_rugm"], e)
        bx("na_rugb", (0.10, 2.55, 0.0025), (1.98, 1.34, 0.005), m["na_wool"], e, 0.0)
        bx("na_bn", (FX - 0.30, 2.62, 0.20), (0.56, 1.70, 0.06), m["na_table"], e, 0.006)
        for y in (1.90, 3.34):
            bx("na_bnl", (FX - 0.30, y, 0.085), (0.50, 0.06, 0.17), m["na_table"], e, 0.004)
        for y, key in ((2.10, "na_wool"), (2.62, "na_gold"), (3.14, "na_shirt")):
            cushion(m, e, key, tr((FX - 0.30, y, 0.295)) @ rot(PI / 2, 4, "Z"), 0.50, 0.50, 0.13)
            cushion(m, e, key, tr((FX - 0.085, y, 0.60)) @ rot(-PI / 2, 4, "Z") @ rot(PI / 2 - 0.16, 4, "X"), 0.46, 0.40, 0.13)
        bx("na_hk", (1.18, yi + 0.020, 1.52), (0.92, 0.020, 0.075), m["na_table"], e, 0.003)
        for i in range(4):
            SA.BY_ball("na_hkb", 0.014, m["na_brass"], e, 16, 12).location = (0.84 + 0.225 * i, yi + 0.058, 1.52)
        self.bag = H.empty("na_bag", e, (0.845, yi + 0.125, 1.02))
        bag_(m, self.bag)
        for i, (x, y, z, w_, h_) in enumerate(((-1.20, 3.632, 1.72, 0.30, 0.38), (-1.58, 3.632, 1.60, 0.24, 0.30))):
            bx("na_pf", (x, y, z), (w_, 0.018, h_), m["na_table"], e, 0.004)
            bx("na_pp", (x, y - 0.0105, z), (w_ - 0.05, 0.002, h_ - 0.05), m[("na_news", "na_gold")[i]], e, 0.0)
        bx("na_ts", (-FX + 0.20, 2.62, 0.38), (0.34, 1.10, 0.76), m["na_doorg"], e, 0.006)     # a low cupboard with books
        for i in range(9):
            r = random.Random(40 + i)
            h_ = r.uniform(0.17, 0.25)
            bx("na_bk", (-FX + 0.19, 2.20 + 0.047 * i, 0.762 + h_ / 2), (0.15, 0.036, h_), m[("na_wool", "na_shirt", "na_gold", "na_doorr", "na_doorg", "na_news")[i % 6]], e, 0.002)
        plant(m, e, (-FX + 0.22, 3.02, 0.76), 0.62, 11, 21)
        self.clock = Dial(m, 0.145, e, tuple(CLK), "na_doorr", True, PI)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on


def cushion(m, par, key, M, w, h, t):
    """A cushion that lies in the plane z = 0 of M."""
    n, rows = 15, []
    for j in range(2 * n):
        s = 1 if j < n else -1
        b = (j if j < n else 2 * n - 1 - j) / (n - 1) * 2 - 1
        row = []
        for i in range(n):
            a = i / (n - 1) * 2 - 1
            f = (max(0.0, 1 - a ** 4) * max(0.0, 1 - b ** 4)) ** 0.55
            pin = 1 - 0.07 * (1 - abs(a) ** 3) * abs(b) ** 6 - 0.07 * (1 - abs(b) ** 3) * abs(a) ** 6
            row.append((a * w / 2 * pin, b * h / 2 * pin, s * f * t / 2))
        rows.append(row)
    vs = [M @ V3(p) for r in rows for p in r]
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2 * n - 1) for i in range(n - 1)]
    return E.solid("na_cush", vs, F, m[key], par)


def bag_(m, par):
    """A school satchel on a hook: hangs from (0, 0, 0.5)."""
    bx("na_bg", (0, 0, 0), (0.30, 0.11, 0.24), m["na_doorr"], par, 0.020)
    bx("na_bg2", (0, 0.060, 0.035), (0.306, 0.014, 0.175), m["na_doorr"], par, 0.006)
    for s in (-1, 1):
        bx("na_bgs", (s * 0.075, 0.070, -0.02), (0.026, 0.008, 0.13), m["na_woodd"], par, 0.002)
        bx("na_bgb", (s * 0.075, 0.075, -0.065), (0.034, 0.007, 0.030), m["na_brass"], par, 0.002)
    D.tube("na_bgt", [V3((-0.10, 0, 0.11)), V3((-0.055, -0.010, 0.34)), V3((0, -0.020, 0.500)), V3((0.055, -0.010, 0.34)), V3((0.10, 0, 0.11))], 0.010, m["na_woodd"], par)


class Gap:
    """The strip of light under our door, seen from inside. set(k, shoes): shoes = places (x) of two feet that stand in the light."""

    def __init__(self, m):
        self.k = m["na_gapk"]
        self.o = bx("na_gapb", (0, DY + 0.028, 0.013), (DW - 0.01, 0.004, 0.026), m["na_gap"], None, 0.0)
        self.s = [bx("na_gaps", (0, 0, 0), (1, 1, 1), m["na_blk"], None, 0.0) for _ in (0, 1)]
        self.set()

    def set(self, k=0.0, shoes=None, w=0.125):
        self.k.default_value = k
        self.o.hide_render = self.o.hide_viewport = k <= 0
        for i, o in enumerate(self.s):
            on = shoes is not None and k > 0
            o.matrix_world = tr((shoes[i], DY + 0.040, 0.013)) @ Matrix.Diagonal((w, 0.004, 0.030, 1)) if on else FAR


class Peep:
    """We look through the hole in the door: a round picture, dark brass round it. set(camera matrix, k)."""

    def __init__(self, m):
        mt, p = V.emit("na_peepm", (0, 0, 0), 0.0)
        p.inputs["Base Color"].default_value, p.inputs["Specular IOR Level"].default_value = (0.001, 0.001, 0.001, 1), 0.0
        n = 96
        prof = ((0.985, 0.0), (1.0, -0.006), (9.0, -0.006))
        vs = [(r * C(2 * PI * i / n), r * S(2 * PI * i / n), z) for r, z in prof for i in range(n)]
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]
        self.o = E.solid("na_peepo", vs, F, mt, None, False)
        self.set()

    def set(self, cam=None, lens=24.0, k=0.44, d=0.06):
        """k: the hole's radius as a part of the picture's width."""
        if cam is None:
            self.o.matrix_world = FAR
            return
        w = 20.25 / lens * d
        self.o.matrix_world = cam @ tr((0, 0, -d)) @ Matrix.Diagonal((w * k, w * k, 1, 1))


# ---------------------------------------------------------------- cloth that is laid along a line
def curve(P, n):
    """A soft line through the points: (n, 3)."""
    P = np.array([tuple(p) for p in P], float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) + 1e-6)])
    T = np.gradient(P, s, axis=0) if len(P) > 2 else np.repeat((P[1:] - P[:1]) / s[-1], 2, 0)
    u = np.linspace(0, s[-1], n)
    i = np.clip(np.searchsorted(s, u, side="right") - 1, 0, len(P) - 2)
    h = (s[i + 1] - s[i])[:, None]
    q = ((u - s[i])[:, None]) / h
    return (2 * q ** 3 - 3 * q ** 2 + 1) * P[i] + (q ** 3 - 2 * q ** 2 + q) * h * T[i] + (-2 * q ** 3 + 3 * q ** 2) * P[i + 1] + (q ** 3 - q ** 2) * h * T[i + 1]


def _unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


class Cloth:
    """A tube of cloth. set(C, X, a, b, fold): the middles of its rings (n, 3), the way to its right side (n, 3), half its width and half its depth. The front is the middle of the ring; the uv is in metres."""

    def __init__(self, name, m, n=40, k=40, long=1.0, girth=0.8, thick=0.0):
        self.n, self.k = n, k
        self.th = np.linspace(PI / 2, PI / 2 - 2 * PI, k + 1)
        w = k + 1
        F = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(n - 1) for i in range(k)]
        self.o = E.solid(name, np.zeros((n * w, 3)), F, m, None)
        uv = self.o.data.uv_layers.new(name="uv")
        L = np.array([(lp.vertex_index % w / k * girth, lp.vertex_index // w / (n - 1) * long) for lp in self.o.data.loops], np.float32)
        uv.data.foreach_set("uv", L.ravel())
        if thick:
            self.o.modifiers.new("t", "SOLIDIFY").thickness = thick
        self.set()

    def set(self, C_=None, X=None, a=None, b=None, fold=None, T=None):
        self.o.hide_render = self.o.hide_viewport = C_ is None
        if C_ is None:
            return
        if T is None:
            T = _unit(np.gradient(C_, axis=0))
        X = _unit(X - (X * T).sum(1)[:, None] * T)
        Y = _unit(np.cross(X, T))                               # the back
        f = 1.0 if fold is None else fold
        self.X, self.Y, self.C = X, Y, C_
        ca, sa = np.cos(self.th)[None, :, None], np.sin(self.th)[None, :, None]
        r = np.broadcast_to(np.asarray(f, float), (self.n, self.k + 1))[..., None]
        self.V = C_[:, None] + r * (ca * a[:, None, None] * X[:, None] + sa * b[:, None, None] * Y[:, None])
        self.o.data.vertices.foreach_set("co", self.V.astype(np.float32).ravel()), self.o.data.update()


def rails(P, n, X0):
    """The line and a side vector carried along it."""
    C_ = curve(P, n)
    T = _unit(np.gradient(C_, axis=0))
    X, x = [], np.array(tuple(X0), float)
    for t in T:
        x = x - t * x.dot(t)
        x = x / (np.linalg.norm(x) + 1e-9)
        X.append(x)
    return C_, np.array(X)


# ---------------------------------------------------------------- the visitor
def shoe(m, name):
    """A big old lace-up. The ankle stands over the origin, the toe points to -Y; 43 cm."""
    e = H.empty(name)
    tab = ((0.108, 0.020, 0.030, 0.085), (0.100, 0.044, 0.016, 0.105), (0.070, 0.056, 0.012, 0.128), (0.020, 0.058, 0.012, 0.138), (-0.030, 0.055, 0.012, 0.128), (-0.080, 0.056, 0.012, 0.108), (-0.140, 0.066, 0.012, 0.088), (-0.200, 0.075, 0.012, 0.078), (-0.250, 0.074, 0.013, 0.074), (-0.290, 0.062, 0.016, 0.066), (-0.315, 0.040, 0.022, 0.054), (-0.324, 0.012, 0.030, 0.042))
    Y = np.linspace(0, 1, 44)
    t_ = np.array(tab)
    s = np.linspace(0, 1, len(t_))
    rows = []
    for u in Y:
        y, w, z0, z1 = (np.interp(u, s, t_[:, i]) for i in range(4))
        row = []
        for i in range(36):
            a = 2 * PI * i / 36
            c, d = C(a), S(a)
            p = 0.62 if d > 0 else 0.35
            row.append((math.copysign(abs(c) ** 0.72, c) * w * (1 - 0.30 * max(0, d) ** 1.5), y, (z0 + z1) / 2 + math.copysign(abs(d) ** p, d) * (z1 - z0) / 2))
        rows.append(row)
    D.loft(name + "_up", rows, m["na_shoe"], e, cap=True)
    n = 60
    out = []
    for i in range(n):                                          # the sole: the outline, a little wider
        a = 2 * PI * i / n
        y = -0.108 - 0.222 * S(a)
        w = float(np.interp(-y, -t_[:, 0], t_[:, 1])) + 0.007
        w *= abs(C(a)) ** 0.22 if abs(S(a)) > 0.90 else 1
        out.append((math.copysign(w, C(a)), y))
    D.loft(name + "_so", [[(x, y, z) for x, y in out] for z in (0.0, 0.002, 0.016, 0.018)], m["na_sole"], e, cap=True)
    for i in range(4):                                          # laces
        y = -0.045 - 0.026 * i
        z = float(np.interp(-y, -t_[:, 0], t_[:, 3]))
        for sg in (-1, 1):
            D.tube(name + "_la", [V3((-sg * 0.024, y, z - 0.004)), V3((0, y - 0.012, z + 0.0045)), V3((sg * 0.024, y - 0.024, z - 0.010))], 0.0030, m["na_lace"], e)
    for sg in (-1, 1):
        D.tube(name + "_lb", [V3((0, -0.040, 0.137)), V3((sg * 0.030, -0.052, 0.150)), V3((sg * 0.046, -0.080, 0.122)), V3((sg * 0.020, -0.060, 0.128)), V3((0, -0.040, 0.137))], 0.0030, m["na_lace"], e)
    D.tube(name + "_cap", [V3((C(a) * 0.0735 * (1 - 0.30 * max(0, S(a)) ** 1.5), -0.232 + 0.010 * S(a), 0.030 + 0.046 * S(a))) for a in np.linspace(-0.2, PI + 0.2, 16)], 0.0018, m["na_sole"], e)
    return e


class Head:
    """An arched little door with a spy-hole. Origin: the middle of its lower edge; it looks along -Y."""
    EY = 0.300

    def __init__(self, m, name):
        e = self.e = H.empty(name + "_hd")
        W, Hh = 0.165, 0.480
        wd, dk = m["na_wood"], m["na_woodd"]
        n = 24
        arch = lambda w, h, z0=0.0: [(-w, z0), (w, z0)] + [(C(a) * w, h - w * 0.62 + S(a) * w * 0.62) for a in [PI * i / n for i in range(n + 1)]]    # noqa: E731
        sm_ = lambda w, h, z0: [(x, z) for x, z in arch(w, h, z0)]    # noqa: E731
        # the case: a frame, sides that go back, a rounded back
        A.flat(name + "_fr", arch(W, Hh), [arch(W - 0.030, Hh - 0.030, 0.030)], 0.050, wd, e, -0.005, 0.004)
        A.flat(name + "_fr2", arch(W + 0.012, Hh + 0.012, -0.010), [arch(W - 0.012, Hh - 0.012, 0.014)], 0.020, dk, e, 0.024, 0.003)
        rows = []
        for y, k in ((0.020, 1.0), (0.130, 1.0), (0.185, 0.94), (0.215, 0.80), (0.226, 0.55), (0.228, 0.05)):
            pts = arch(W - 0.004, Hh - 0.004, 0.004)
            c = 0.225
            row = []
            for i, (x, z) in enumerate(pts):
                row.append((x * k, y, c + (z - c) * k))
            rows.append(row)
        dn = []
        for r in rows:                                          # more points along the straight sides, so the round corners shade well
            q = []
            for i in range(len(r)):
                a, b = V3(r[i]), V3(r[(i + 1) % len(r)])
                nn = max(1, int((b - a).length / 0.03))
                q.append((a, b, nn))
            dn.append(q)
        cnt = [q[2] for q in dn[0]]
        rows = [[tuple(a.lerp(b, j / c_)) for (a, b, _), c_ in zip(q, cnt) for j in range(c_)] for q in dn]
        o = D.loft(name + "_case", rows, wd, e, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        bx(name + "_btm", (0, 0.110, 0.012), (0.29, 0.20, 0.018), dk, e, 0.004)
        # what is behind the face: a small bright hall and one more door
        A.flat(name + "_in", arch(W - 0.032, Hh - 0.034, 0.020), [], 0.004, m["na_inner"], e, 0.190, 0.0)
        A.flat(name + "_in2", arch(0.072, 0.300, 0.060), [], 0.012, wd, e, 0.180, 0.002)
        A.flat(name + "_in3", arch(0.082, 0.312, 0.052), [arch(0.072, 0.300, 0.060)], 0.020, dk, e, 0.180, 0.002)
        self.eye2 = SA.BY_ball(name + "_eye2", 0.0265, m["na_eye"], e, 40, 28)
        self.eye2.location = (0, 0.164, 0.215)
        r = lathe(name + "_rim2", [(0.0285, 0.002), (0.0300, 0.009), (0.0360, 0.0130), (0.0425, 0.010), (0.0450, 0.002), (0.0455, 0.0)], m["na_brass"], e, (0, 0, 0), 56, False)
        r.matrix_local = tr((0, 0.1735, 0.215)) @ rot(PI / 2, 4, "X")
        self.lid2 = lathe(name + "_lid2", [(0.0001, 0.0), (0.0330, 0.0), (0.0330, 0.004), (0.0001, 0.007)], m["na_brass"], e, (0, 0, 0), 40)
        # the face
        h = self.hinge = H.empty(name + "_hng", e, (W - 0.031, -0.012, 0.0))
        w_, o_ = W - 0.033, -(W - 0.031)
        s_ = H.empty(name + "_leaf", h, (o_, 0, 0))
        A.flat(name + "_lf", arch(w_, Hh - 0.033, 0.033), [], 0.026, wd, s_, 0.0, 0.002)
        A.flat(name + "_bd", sm_(w_ - 0.018, Hh - 0.051, 0.051), [sm_(w_ - 0.030, Hh - 0.063, 0.063)], 0.010, wd, s_, -0.0165, 0.003)
        for z0, z1 in ((0.078, 0.205),):
            A.flat(name + "_pn", [(-0.078, z0), (0.078, z0), (0.078, z1), (-0.078, z1)], [[(-0.069, z0 + 0.009), (0.069, z0 + 0.009), (0.069, z1 - 0.009), (-0.069, z1 - 0.009)]], 0.008, wd, s_, -0.016, 0.002)
        self.eyez = z = self.EY
        r = lathe(name + "_rim", [(0.0310, 0.004), (0.0330, 0.012), (0.0400, 0.0165), (0.0480, 0.013), (0.0510, 0.004), (0.0520, 0.0)], m["na_brass"], s_, (0, 0, 0), 64, False)
        r.matrix_local = tr((0, -0.0125, z)) @ rot(PI / 2, 4, "X")
        self.eye = SA.BY_ball(name + "_eye", 0.0285, m["na_eye"], s_, 48, 32)
        self.eye.location = (0, -0.0040, z)
        dkk = lathe(name + "_sock", [(0.0001, 0.0), (0.0315, 0.0), (0.0320, 0.005)], m["na_blk"], s_, (0, 0, 0), 40, False)
        dkk.matrix_local = tr((0, -0.0132, z)) @ rot(PI / 2, 4, "X")
        pv = self.piv = H.empty(name + "_piv", s_, (0, -0.0300, z + 0.053))
        q = lathe(name + "_cov", [(0.0001, 0.0070), (0.0200, 0.0062), (0.0360, 0.0030), (0.0385, 0.0), (0.0385, -0.0015), (0.0001, -0.0015)], m["na_brass"], pv, (0, 0, 0), 56)
        q.matrix_local = tr((0, 0, -0.053)) @ rot(PI / 2, 4, "X")
        bx(name + "_arm", (0, -0.0010, -0.010), (0.013, 0.0030, 0.026), m["na_brass"], pv, 0.001)
        q = lathe(name + "_pin", [(0.0001, 0.007), (0.0060, 0.0055), (0.0075, 0.0), (0.0040, -0.016)], m["na_brass"], pv, (0, 0, 0), 24)
        q.matrix_local = rot(PI / 2, 4, "X")
        # the letter slot
        zz = 0.142
        bx(name + "_slb", (0, -0.0150, zz), (0.108, 0.006, 0.034), m["na_brass"], s_, 0.003)
        bx(name + "_slh", (0, -0.0186, zz), (0.090, 0.0012, 0.018), m["na_blk"], s_, 0.0)
        self.flap = H.empty(name + "_flp", s_, (0, -0.0200, zz + 0.011))
        bx(name + "_flb", (0, -0.0010, -0.011), (0.092, 0.0030, 0.0215), m["na_brass"], self.flap, 0.001)
        for zq in (0.10, 0.34):                                 # hinges
            bx(name + "_hi", (W - 0.018, -0.0315, zq), (0.030, 0.004, 0.040), m["na_iron"], e, 0.001)
        SA.BY_ball(name + "_knob", 0.0115, m["na_brass"], s_, 24, 16).location = (-w_ + 0.022, -0.026, 0.236)
        self.set()

    def set(self, eye=1.0, gaze=(0.0, 0.0), face=0.0, slot=0.0, eye2=0.0):
        """eye: 1 open, 0 covered; gaze (h, v): + to its left, + up; face: how far the door stands open (radians)."""
        self.piv.rotation_euler.y = 2.35 * eye
        self.eye.rotation_euler = (-gaze[1], 0, gaze[0])
        self.hinge.rotation_euler.z = face
        self.flap.rotation_euler.x = -0.9 * slot
        self.lid2.matrix_local = tr((0, 0.132, 0.215 + 0.062 * eye2)) @ rot(PI / 2, 4, "X")


class Visitor:
    """It comes at night and does what doors say. About 2.7 m, never quite upright. Own frame: stands at the origin and looks along -Y."""
    UA, FA, TH, SH, HIP = 0.60, 0.60, 0.72, 0.72, 1.44

    def __init__(self, m, name="vis"):
        self.nm = name
        self.h = Head(m, name)
        self.coat = Cloth(name + "_coat", m["na_coat"], 72, 72, 1.75, 1.45, 0.010)
        self.coll = Cloth(name + "_coll", m["na_coat"], 14, 48, 0.16, 0.70, 0.010)
        self.neck = Cloth(name + "_neck", m["na_woodd"], 10, 24, 0.3, 0.3)
        self.sl = [Cloth(f"{name}_sl{i}", m["na_coat"], 52, 32, 1.20, 0.50, 0.006) for i in (0, 1)]
        self.tr = [Cloth(f"{name}_tr{i}", m["na_trou"], 44, 28, 1.4, 0.55) for i in (0, 1)]
        self.sh = [shoe(m, f"{name}_sh{i}") for i in (0, 1)]
        self.hands = [B.Hand(f"{name}_h{i}", m["na_hand"], m["na_nail"], s, 1.55, 1.34, 0.92, 0.10, 0.086, 0.0034) for i, s in ((0, 1), (1, -1))]
        self.but = [SA.BY_ball(name + "_but", 0.0170, m["na_brass"], None, 24, 16) for _ in range(4)]
        self.flp = [E.solid(f"{name}_pk{i}", np.zeros((24, 3)), [(j * 6 + k, j * 6 + k + 1, (j + 1) * 6 + k + 1, (j + 1) * 6 + k) for j in range(3) for k in range(5)], m["na_coat"], None) for i in (0, 1)]
        for q in self.flp:
            q.data.uv_layers.new(name="uv").data.foreach_set("uv", np.tile((0.3, 1.2), len(q.data.loops)).astype(np.float32))
            q.modifiers.new("t", "SOLIDIFY").thickness = 0.010
        # chalk on the finger that reads: its own right one
        self.tip = SA.BY_ball(name + "_chk", 1.0, m["na_chalkf"], None, 24, 16)
        # a watch that is much too small
        w = self.watch = H.empty(name + "_wat")
        self.dial = Dial(m, 0.0200, w, (0, 0, 0), "na_brass", False)
        n = 48
        V_, F = [], []
        for i in range(n):
            a = 2 * PI * i / n
            for z in (-0.0085, 0.0085):
                for r in (1.0, 1.045):
                    V_.append((0.0395 * r * C(a), 0.0310 * r * S(a), z))
        for i in range(n):
            j = (i + 1) % n
            for a, b in ((1, 3), (3, 2), (2, 0), (0, 1)):
                F.append((4 * i + a, 4 * i + b, 4 * j + b, 4 * j + a))
        self.strap = E.solid(name + "_str", V_, F, m["na_shoe"], None)
        self.root = V3((0, 0, 0))
        self.eye, self.far = V3((0, 0, 2.4)), 0.0
        self.hide()

    def objs(self):
        L = [self.coat.o, self.coll.o, self.neck.o, self.tip, self.strap] + [q.o for q in self.sl + self.tr] + self.but + self.flp
        for r in [self.h.e, self.watch] + self.sh + [h.root for h in self.hands]:
            L += [o for o in fam(r) if o.type != "EMPTY"]
        return L

    def hide(self):
        for q in [self.coat, self.coll, self.neck] + self.sl + self.tr:
            q.set()
        for o in [self.h.e, self.watch, self.tip, self.strap] + self.sh + self.but + self.flp:
            o.matrix_world = FAR
        for h in self.hands:
            h.place(None)

    def pose(self, M, hip=None, lean=0.34, curl=0.42, side=0.0, twist=0.0, head=(0.0, 0.10, 0.0), nk=0.0, feet=((-0.15, 0, 0, -0.10, 0), (0.15, 0, 0, 0.10, 0)), hands=(None, None), hint=((-0.8, 0.5, -0.5), (0.8, 0.5, -0.5)), knee=0.16, eye=1.0, gaze=(0.0, 0.0), look=None, face=0.0, slot=0.0, eye2=0.0, hour=23.967, breath=0.0, open_=0.0, collar=1.0, watch=True):
        """hip: where the pelvis is; lean/curl: how far the lower and the upper back bend forward; side: bent to its left; head = (yaw, nod, tilt); nk: neck stretched;
        feet: (x, y, z, turn, pitch), own right first; hands: world matrices of the wrists (None hangs); hint: elbows (own frame)."""
        R3 = M.to_3x3()
        L_ = lambda v: M @ V3(v)    # noqa: E731
        hip = V3(hip if hip is not None else (0, 0.06, self.HIP))
        rr = lambda a: rot(twist, 3, "Z") @ rot(side, 3, "Y") @ rot(a, 3, "X")    # noqa: E731
        up = V3((0, 0, 1))
        c1 = hip + rr(lean) @ up * 0.40
        c2 = c1 + rr(lean + curl) @ up * (0.36 + 0.010 * breath)
        c3 = c2 + rr(lean + curl * 1.35 + 0.16) @ up * (0.20 + nk)
        sx = rr(lean + curl) @ V3((1, 0, 0))
        # ------- legs
        kn, an, legs = [], [], []
        for i in (0, 1):
            f = feet[i]
            Mf = M @ tr(f[:3]) @ rot(f[3], 4, "Z") @ tr((0, -0.20, 0)) @ rot(f[4], 4, "X") @ tr((0, 0.20, 0))
            self.sh[i].matrix_world = Mf
            j = L_(hip + V3(((-1, 1)[i] * 0.105, 0, -0.02)))
            a = Mf @ V3((0, 0.02, 0.125))
            k, w = GN.Drop._bend(j, a, self.TH, self.SH, R3 @ V3(((-1, 1)[i] * knee, -1, 0.10)))
            self.far = max(self.far, (w - a).length)
            C_, X = rails([j, j.lerp(k, 0.5), k, k.lerp(a, 0.5), a, Mf @ V3((0, 0.012, 0.062))], 44, R3 @ V3((1, 0, 0)))
            u = np.linspace(0, 1, 44)
            r = np.interp(u, (0, 0.25, 0.48, 0.62, 0.90, 1), (0.080, 0.082, 0.086, 0.086, 0.078, 0.082))
            wr = 1 + 0.035 * np.sin(u * 58 + 1.3 * i)[:, None] * np.exp(-((u - 0.50) / 0.11) ** 2)[:, None] + 0.05 * np.sin(u * 95)[:, None] * np.exp(-((u - 0.94) / 0.05) ** 2)[:, None]
            self.tr[i].set(C_, X, r, r * 1.05, wr)
            legs.append((C_, r * 1.05))
            kn.append(M.inverted() @ k), an.append(M.inverted() @ a)
        # ------- the coat
        km, ss = (kn[0] + kn[1]) / 2, [(an[i] - kn[i]).normalized() for i in (0, 1)]
        dn = V3((0, 0, -1))
        hd = [(ss[i] * 0.55 + dn * 0.45).normalized() for i in (0, 1)]
        em = [kn[i] + hd[i] * 0.36 for i in (0, 1)]
        ee = (em[0] + em[1]) / 2
        th = (km - hip).normalized()
        fwd = max(0.0, -th.y)                                   # 0: the thighs hang, 1: they lie level
        lift_ = V3((0, 0, 0.018 * fwd))
        P = [c2 + rr(lean + curl) @ up * 0.075, c2, c1.lerp(c2, 0.45), c1, hip.lerp(c1, 0.35), hip + V3((0, 0, -0.03)), hip.lerp(km, 0.52) + lift_, km + lift_ + V3((0, 0.045 * (1 - fwd), 0)), ee + V3((0, 0.040 * (1 - fwd), 0))]
        n = 72
        C_ = curve(P, n)
        d = np.concatenate([[0], np.cumsum([(P[i + 1] - P[i]).length + 1e-6 for i in range(len(P) - 1)])])
        d /= d[-1]
        u = np.linspace(0, 1, n)
        kx, ex = (kn[1] - kn[0]), (em[1] - em[0])
        XS = [sx, sx, sx, sx.lerp(rr(lean) @ V3((1, 0, 0)), 0.5), rr(lean) @ V3((1, 0, 0)), V3((C(twist), S(twist), 0)), (V3((C(twist), S(twist), 0)) + kx.normalized()) * 0.5, kx.normalized(), ex.normalized()]
        X = np.stack([np.interp(u, d, [v[i] for v in XS]) for i in range(3)], 1)
        a = np.interp(u, d, (0.090, 0.232, 0.238, 0.226, 0.224, 0.232, 0.232 + kx.length * 0.10, kx.length / 2 + 0.122, ex.length / 2 + 0.136 + 0.075 * (1 - fwd)))
        b = np.interp(u, d, (0.080, 0.118, 0.152 + 0.006 * breath, 0.160, 0.164, 0.172, 0.160 + 0.040 * (1 - fwd), 0.134 + 0.072 * (1 - fwd), 0.130 + 0.115 * (1 - fwd)))
        a = np.convolve(np.pad(a, 3, "edge"), np.ones(7) / 7, "valid")
        b = np.convolve(np.pad(b, 3, "edge"), np.ones(7) / 7, "valid")
        t_ = self.coat.th[None, :]
        lo = np.clip((u - 0.42) / 0.58, 0, 1)[:, None]
        mid = np.exp(-((u - d[4]) / 0.06) ** 2)[:, None]
        fold = 1 + lo ** 1.3 * (0.075 * np.sin(7 * t_ + 0.6 + 1.2 * u[:, None]) + 0.040 * np.sin(12 * t_ + 2.1 + 3 * u[:, None])) + mid * 0.034 * np.sin(4 * t_ + 60 * u[:, None]) + 0.016 * np.sin(3 * t_ + 31 * u[:, None]) * np.sin(2 * t_ - 17 * u[:, None])
        fold = fold + 0.030 * np.exp(-((t_ + PI / 2 - 0.10) / 0.10) ** 2)         # where the coat overlaps
        Tn = np.array([tuple(R3 @ V3(v)) for v in _unit(np.gradient(C_, axis=0))])
        CW = np.array([tuple(L_(v)) for v in C_])
        XW = np.array([tuple(R3 @ V3(v)) for v in X])
        self.coat.set(CW, XW, a, b, fold, Tn)
        th_ = np.angle(np.exp(1j * (self.coat.th + PI / 2)))                       # 0 in front
        ft = np.clip(np.cos(th_), 0, 1)
        lap = np.clip((u - d[5] - 0.02) / max(1e-6, d[7] - d[5]), 0, 1)
        lap, hem = lap * lap * (3 - 2 * lap), np.clip((u - d[7]) / max(1e-6, 1 - d[7]), 0, 1)
        sag = fwd * lap[:, None] * (0.060 * np.exp(-(np.sin(th_) / 0.34) ** 2) * ft ** 0.5 + 0.020 * np.sin(9 * th_ + 5 * u[:, None]) * ft * (0.4 + hem[:, None]))[...]
        slit = hem[:, None] ** 1.6 * np.exp(-(np.abs(th_ + 0.02) / (0.05 + 0.11 * hem[:, None])) ** 2.5) * (0.05 + 0.13 * fwd)      # the coat falls open below the last button
        wave = hem[:, None] * (0.016 * np.sin(3 * th_ + 0.8) + 0.010 * np.sin(5 * th_ + 2.0)) * (0.5 + fwd)
        self.coat.V += self.coat.Y[:, None] * sag[..., None] + Tn[:, None] * (wave - slit)[..., None]
        G, GR = np.concatenate([q[0] for q in legs]), np.concatenate([q[1] for q in legs]) + 0.022    # no knee ever comes through
        j0 = int(n * 0.45)
        for _ in range(3):
            W = self.coat.V[j0:]
            o_ = W - CW[j0:, None]
            o_ = o_ / (np.linalg.norm(o_, axis=2, keepdims=True) + 1e-9)
            q = (GR[None, None] - np.linalg.norm(W[:, :, None] - G[None, None], axis=3)).max(2).clip(0, None)
            if q.max() < 0.001:
                break
            w_ = np.pad(q, ((1, 1), (0, 0)), "edge")
            q = np.maximum(q, 0.92 * np.maximum(w_[2:], w_[:-2]))
            q = np.maximum(q, 0.92 * np.maximum(np.roll(q, 1, 1), np.roll(q, -1, 1)))
            q[:4] *= np.array((0.0, 0.25, 0.5, 0.75))[:, None]
            self.coat.V[j0:] = W + o_ * q[..., None] * 1.15
        self.coat.o.data.vertices.foreach_set("co", self.coat.V.astype(np.float32).ravel()), self.coat.o.data.update()
        fi = 36                                                 # the front seam
        for i, q in enumerate(self.but):
            j = int(np.interp(d[1] + (d[5] - d[1]) * (0.20 + 0.185 * i), u, np.arange(n)))
            p, nn = V3(self.coat.V[j, fi - 3]), -V3(self.coat.Y[j])
            q.matrix_world = GN.frame(p + nn * 0.004, nn, R3 @ V3((1, 0, 0))) @ Matrix.Diagonal((1, 1, 0.5, 1))
        for i, q in enumerate(self.flp):                        # pocket flaps
            j0 = int(np.interp(d[5] + 0.015, u, np.arange(n)))
            i0 = fi + ((-1, 1)[1 - i]) * 13
            W_ = self.coat.V[j0:j0 + 4, i0 - 3:i0 + 3] + (np.array(self.coat.V[j0:j0 + 4, i0 - 3:i0 + 3]) - CW[j0:j0 + 4, None]) * 0.055
            q.data.vertices.foreach_set("co", W_.astype(np.float32).ravel()), q.data.update()
            q.matrix_world = Matrix()
        # ------- neck, collar, head
        ax = (c3 - c2).normalized()
        base = c2 + rr(lean + curl) @ up * 0.045
        self.neck.set(*[np.array([tuple(L_(base.lerp(c3 - ax * 0.024, q))) for q in np.linspace(-0.2, 1, 10)]), np.array([tuple(R3 @ sx)] * 10)], np.full(10, 0.058), np.full(10, 0.054))
        Q_ = ((0.00, 0.150), (0.030, 0.118), (0.065, 0.104), (0.100, 0.110), (0.112, 0.121), (0.098, 0.140), (0.060, 0.158), (0.020, 0.172))
        v_ = np.linspace(0, 1, 14)
        hh, rd = np.interp(v_, np.linspace(0, 1, 8), [q[0] for q in Q_]) * collar, np.interp(v_, np.linspace(0, 1, 8), [q[1] for q in Q_])
        up_ = np.array(tuple(R3 @ (ax * 0.6 + rr(lean + curl) @ up * 0.4).normalized()))
        self.coll.set(np.array(tuple(L_(c2))) + hh[:, None] * up_, np.array([tuple(R3 @ sx)] * 14), rd, rd * 0.86, 1 + 0.02 * np.sin(3 * self.coll.th)[None, :], np.array([up_] * 14))
        Mh = self.H = M @ tr(c3) @ rot(head[0], 4, "Z") @ rot(head[2], 4, "Y") @ rot(head[1], 4, "X") @ tr((0, -0.095, -0.035))
        self.h.e.matrix_world = Mh
        self.eye = Mh @ V3((0, -0.035, Head.EY))
        if look is not None:
            v = (Mh @ tr((0, 0, Head.EY))).inverted() @ V3(look)
            gaze = (max(-0.55, min(0.55, math.atan2(v.x, -v.y))), max(-0.5, min(0.5, math.atan2(v.z, math.hypot(v.x, v.y)))))
        self.h.set(eye, gaze, face, slot, eye2)
        # ------- arms
        self.S = []
        for i, s in enumerate((-1, 1)):
            j = L_(c2 + sx * s * 0.205 + rr(lean + curl) @ up * -0.030)
            self.S.append(j)
            h = self.hands[i]
            T = hands[i]
            if T is None:
                T = B.grip(L_(c2 + sx * s * 0.30 + V3((s * 0.02, -0.10, -1.10))), R3 @ V3((0, -0.10, -1)), R3 @ V3((-s, 0.05, 0)))
            w0 = T @ V3((0, 0, -0.050))
            el, w = GN.Drop._bend(j, w0, self.UA, self.FA, R3 @ V3(hint[i]))
            self.far = max(self.far, (w - w0).length)
            T = tr(w - w0) @ T
            h.place(T)
            bk = -(T.to_3x3() @ V3((0, 0, 1)))
            in_ = L_(c2 + sx * s * 0.095 + rr(lean + curl) @ up * -0.010)
            cu = T @ V3((0, 0, -0.082))
            C_, X_ = rails([in_, j, j.lerp(el, 0.5), el, el.lerp(cu, 0.55), cu + bk * 0.05, cu], 52, T.to_3x3() @ V3((1, 0, 0)))
            v = np.linspace(0, 1, 52)
            r = np.interp(v, (0, 0.10, 0.20, 0.50, 0.80, 1), (0.088, 0.098, 0.094, 0.074, 0.062, 0.066))
            wr = 1 + 0.050 * np.sin(v * 70 + 2 * i)[:, None] * np.exp(-((v - 0.52) / 0.10) ** 2)[:, None] + 0.020 * np.sin(3 * self.sl[i].th + 14 * v[:, None])
            self.sl[i].set(C_, X_, r, r, wr)
            if i == 0:                                          # the chalk
                g = h.me.vertices
                ring = [T @ g[322 + q].co for q in range(14)]
                r2 = [T @ g[266 + q].co for q in range(14)]
                a_, b_ = sum(ring, V3((0, 0, 0))) / 14, sum(r2, V3((0, 0, 0))) / 14
                self.fing = a_
                self.tip.matrix_world = GN.frame(a_, a_ - b_, R3 @ V3((0, 1, 0))) @ Matrix.Diagonal((0.0148, 0.0148, 0.0215, 1))
            elif watch:
                self.strap.matrix_world = T @ tr((0, 0, -0.050))
                self.watch.matrix_world = T @ tr((0, 0.0345, -0.050)) @ Matrix(((0, 0, -1), (0, -1, 0), (-1, 0, 0))).to_4x4()
                self.dial.set(hour)
            else:
                self.strap.matrix_world = self.watch.matrix_world = FAR
        self.kn, self.c2, self.c3, self.hipw = [L_(q) for q in kn], L_(c2), L_(c3), L_(hip)
        return Mh


def reach(at, F, n, size=1.55, long_=1.34):
    """The wrist matrix of the visitor's hand whose stretched forefinger touches `at`."""
    G = B.grip((0, 0, 0), F, n)
    return tr(V3(at)) @ G @ tr((-0.0377 * size, 0.0056 * size, -(0.086 + 0.0695 * long_) * size))


# ---------------------------------------------------------------- the cat
GING, CREAM, STRI = np.array((0.420, 0.185, 0.060)), np.array((0.560, 0.500, 0.420)), np.array((0.230, 0.085, 0.024))
CEYE = V3((0.0235, -0.0400, 0.0085))


def catmesh(m):
    """Short hair, ginger with darker bands, a white bib and white socks. Limbs along +Z, the head looks along -Y."""
    f, mix, sm, pelt = m["bi_fur"], GN.mix, GN.sm, GN.pelt
    z3 = lambda *v: np.array(v, float)    # noqa: E731
    o = {}

    def band(P, k):
        return 0.75 * sm((np.sin(P[:, 1] * k + 2.0 * np.abs(P[:, 0]) * 14) - 0.25) / 0.5)
    tb = lambda P, N: mix(mix(GING, STRI, band(P, 120) * sm((P[:, 2] + 0.030) / 0.04)), CREAM, sm((-P[:, 2] - 0.030) / 0.025))    # noqa: E731
    o["body"] = pelt("na_cbody", [((0, -0.080, 0.0), (0.056, 0.080, 0.062)), ((0, 0.010, -0.004), (0.060, 0.100, 0.064)), ((0, 0.095, 0.0), (0.060, 0.070, 0.064))], 26000, f, lambda P, N: 0.017, lambda P, N: z3(0, 1.0, -0.25), tb, 311, 0.26, 0.75, 0.0011)
    o["neck"] = pelt("na_cneck", [((0, 0, 0.040), (0.043, 0.045, 0.062))], 7000, f, lambda P, N: 0.018, lambda P, N: z3(0, 0.1, -1), lambda P, N: mix(GING, CREAM, sm((-N[:, 1] - 0.05) / 0.4)), 313, 0.30, 0.75, 0.0011)
    head = [((0, 0, 0), (0.0470, 0.0450, 0.0410)), ((0.0130, -0.0385, -0.0140), (0.0170, 0.0150, 0.0125)), ((-0.0130, -0.0385, -0.0140), (0.0170, 0.0150, 0.0125)), ((0, -0.0330, -0.0260), (0.0150, 0.0150, 0.0100)), ((0.026, -0.012, -0.012), (0.0250, 0.0280, 0.0240)), ((-0.026, -0.012, -0.012), (0.0250, 0.0280, 0.0240)), ((0, -0.0400, 0.0010), (0.0085, 0.0130, 0.0100))]

    def lh(P, N):
        e = np.minimum(np.linalg.norm(P - np.array(CEYE), axis=1), np.linalg.norm(P - np.array((-CEYE.x, CEYE.y, CEYE.z)), axis=1))
        L = np.where(P[:, 1] < -0.036, 0.0050, 0.0115)
        L = np.where(np.abs(P[:, 0]) > 0.044, 0.016, L)
        return np.where(e < 0.021, np.clip((e - 0.0115) * 0.5, 0.0004, 0.006), L)

    def th(P, N):
        k = np.maximum(sm((-P[:, 2] - 0.010) / 0.012) * sm((-P[:, 1] - 0.012) / 0.012), sm((0.006 - np.abs(P[:, 0])) / 0.004) * sm((-P[:, 1] - 0.036) / 0.008) * sm((0.030 - P[:, 2]) / 0.012))
        s = 0.8 * sm((np.sin(np.abs(P[:, 0]) * 330 + 0.6) - 0.1) / 0.5) * sm((P[:, 2] - 0.014) / 0.012) + 0.7 * sm((np.sin(P[:, 2] * 330) - 0.3) / 0.5) * sm((np.abs(P[:, 0]) - 0.034) / 0.006)
        return mix(mix(GING * 1.06, STRI, np.clip(s, 0, 1)), CREAM, k)
    o["head"] = pelt("na_chead", head, 30000, f, lh, lambda P, N: np.stack([P[:, 0] * 14, 0.8 + 0 * P[:, 0], P[:, 2] * 8], 1), th, 321, 0.24, 0.8, 0.0008)
    # an ear: a hollow triangle
    n, k, vs = 13, 9, []
    for sg, d in ((1, 0.0), (-1, 0.0035)):
        for j in range(k):
            v = j / (k - 1)
            w = 0.0245 * (1 - v ** 1.5) * (1 - 0.08 * v) + 0.0012
            for i in range(n):
                u = i / (n - 1) * 2 - 1
                vs.append((u * w, 0.0125 * u * u * (1 - 0.6 * v) - 0.0080 * (1 - u * u) * 0 + d + 0.004 * v, 0.050 * v))
    F = [(b + j * n + i, b + j * n + i + 1, b + (j + 1) * n + i + 1, b + (j + 1) * n + i) for b in (0, n * k) for j in range(k - 1) for i in range(n - 1)]
    me = bpy.data.meshes.new("na_cear")
    me.from_pydata([tuple(v) for v in vs], [], F)
    me.materials.append(m["na_pinkn"]), me.materials.append(f)
    A_ = np.zeros((len(vs), 4), np.float32)
    A_[:, :3], A_[:, 3] = GING * 0.8, 1
    me.color_attributes.new("tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", A_.ravel())
    me.polygons.foreach_set("material_index", np.array([0] * (len(F) // 2) + [1] * (len(F) // 2), np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    o["ear"] = me
    o["earf"] = pelt("na_cearf", [((0, 0.0075, 0.020), (0.0195, 0.0035, 0.0230))], 2600, f, lambda P, N: np.where(N[:, 1] > 0.0, 0.0065, 0.0002), lambda P, N: z3(0, 0.2, 1), lambda P, N: GING * np.ones((len(P), 1)), 331, 0.2, 0.8, 0.0008)
    tl = lambda P, N: mix(mix(GING, STRI, 0.7 * sm((np.sin(P[:, 2] * 210) - 0.2) / 0.5)), CREAM, sm((P[:, 2] - 0.075) / 0.012))    # noqa: E731
    o["fore1"] = pelt("na_cf1", [((0, 0, 0.022), (0.026, 0.034, 0.040)), ((0, 0, 0.062), (0.0185, 0.021, 0.042))], 5000, f, lambda P, N: 0.012, lambda P, N: z3(0, 0.2, 1), lambda P, N: mix(GING, STRI, 0.6 * sm((np.sin(P[:, 2] * 190) - 0.2) / 0.5)), 351, 0.24, 0.75, 0.0010)
    o["fore2"] = pelt("na_cf2", [((0, 0, 0.045), (0.0150, 0.0165, 0.062))], 4000, f, lambda P, N: 0.009, lambda P, N: z3(0, 0.1, 1), tl, 361, 0.22, 0.75, 0.0009)
    o["hind1"] = pelt("na_ch1", [((0, 0, 0.022), (0.033, 0.050, 0.048)), ((0, 0, 0.068), (0.022, 0.030, 0.044))], 6000, f, lambda P, N: 0.013, lambda P, N: z3(0, 0.2, 1), lambda P, N: mix(GING, STRI, 0.6 * sm((np.sin(P[:, 2] * 170 + 1) - 0.2) / 0.5)), 371, 0.25, 0.75, 0.0010)
    toes = [((x, y, -0.002), (0.0062, 0.0105, 0.0075)) for x, y in ((-0.0115, -0.0150), (-0.0040, -0.0200), (0.0040, -0.0200), (0.0115, -0.0150))]
    o["paw"] = pelt("na_cpaw", [((0, 0, 0.001), (0.0170, 0.0205, 0.0120))] + toes, 3600, f, lambda P, N: np.where(N[:, 2] < -0.5, 0.0008, 0.0052), lambda P, N: z3(0, -1, -0.1), lambda P, N: CREAM * np.ones((len(P), 1)), 381, 0.22, 0.85, 0.0008)
    o["tail"] = pelt("na_ctl", [((0, 0, 0), (0.0145, 0.0145, 0.0230))], 1500, f, lambda P, N: 0.0125, lambda P, N: z3(0, 0, 1), lambda P, N: mix(GING, STRI, 0.75 * sm((P[:, 2] - 0.002) / 0.006)), 391, 0.25, 0.7, 0.0010)
    # nose
    vs, F = [], []
    for j in range(10):
        for i in range(20):
            a, b = 2 * PI * i / 20, 0.05 + (PI - 0.1) * j / 9
            z = C(b)
            vs.append((0.0062 * (0.62 + 0.38 * (z + 0.4)) * S(b) * C(a), 0.0042 * S(b) * S(a) - 0.0535, 0.0042 * z - 0.0040))
    F = [(j * 20 + i, (j + 1) * 20 + i, (j + 1) * 20 + (i + 1) % 20, j * 20 + (i + 1) % 20) for j in range(9) for i in range(20)]
    o["nose"] = GN._many("na_cnose", [(vs, F)], m["na_pinkn"])
    return o


class Cat:
    """The neighbour's cat. pose(M, how="sit"|"hang"|"sleep"|"stand", ...): stands at the origin, looks along -Y; "hang": held under the arms at the origin; "sleep": rolled up."""
    L1, L2 = 0.088, 0.096

    def __init__(self, m, name="cat"):
        self.nm, p = name, catmesh(m)
        q = lambda k: self._ob(k, p[k])    # noqa: E731
        self.body, self.neck, self.head, self.nose = q("body"), q("neck"), q("head"), q("nose")
        self.ears = [(q("ear"), q("earf")) for _ in (0, 1)]
        self.legs = [(q("fore1"), q("fore2"), q("paw")) for _ in (0, 1)] + [(q("hind1"), q("fore2"), q("paw")) for _ in (0, 1)]
        self.tail = [q("tail") for _ in range(14)]
        self.eyes_ = [SA.BY_ball(name + "_eye", 0.0128, m["na_eyec"], None, 32, 22) for _ in (0, 1)]
        self.lids = []
        for i in range(4):
            rows = [[(C(a) * S(b) * 0.0136, S(a) * S(b) * 0.0136, C(b) * 0.0136) for a in [2 * PI * k / 32 for k in range(32)]] for b in np.linspace(0.02, PI / 2, 9)]
            o = D.loft(name + "_lid", rows, m["na_lidc"], None, cap=False)
            self.lids.append(o)
        L = []
        r = random.Random(4)
        for s in (-1, 1):
            for i in range(7):
                a, v = r.uniform(-0.35, 0.30), r.uniform(0.045, 0.070)
                p0 = V3((s * 0.0190, -0.0440 + 0.003 * (i % 3), -0.0120 - 0.0028 * (i % 3)))
                L.append([tuple(p0 + V3((s * v * u, -0.010 * u + 0.022 * u * u, v * u * S(a) - 0.012 * u * u))) for u in np.linspace(0, 1, 8)])
        self.whis = E.tubes(name + "_whis", np.array(L), 0.00034, m["na_white"], None, 4)
        self.eye = V3((0, 0, 0.3))
        self.hide()

    def _ob(self, k, me):
        o = bpy.data.objects.new(f"{self.nm}_{k}", me)
        bpy.context.scene.collection.objects.link(o)
        return o

    def objs(self):
        return [self.body, self.neck, self.head, self.nose, self.whis] + [o for q in self.ears + self.legs for o in q] + self.tail + self.eyes_ + self.lids

    def hide(self):
        for o in self.objs():
            o.matrix_world = FAR

    def pose(self, M, how="sit", head=(0.0, 0.0, 0.0), lids=1.0, look=None, gaze=(0.0, 0.0), ears=0.0, tail=0.0, breath=0.0, swing=0.0, up=None, k=1.0):
        """tail: its tip swings; ears: 1 = laid back; swing: the hind legs dangle."""
        R3 = M.to_3x3()
        T = dict(stand=((0, 0, 0.190), 0.0, (0, -0.165, 0.262), ((-0.034, -0.090, 0.014), (0.034, -0.090, 0.014)), ((-0.038, 0.115, 0.014), (0.038, 0.115, 0.014)), ((0, 0.155, 0.215), (0, 0.215, 0.215), (0.01, 0.260, 0.270), (0.02, 0.262, 0.350), (0.05, 0.240, 0.410))),
                 sit=((0, 0.040, 0.150), -0.95, (0, -0.070, 0.318), ((-0.026, -0.080, 0.014), (0.026, -0.080, 0.014)), ((-0.062, -0.028, 0.014), (0.062, -0.028, 0.014)), ((0.02, 0.140, 0.045), (0.080, 0.150, 0.026), (0.125, 0.070, 0.022), (0.115, -0.030, 0.022), (0.060, -0.100, 0.022))),
                 hang=((0, 0.010, -0.075), -1.42, (0, -0.036, 0.095), ((-0.074, -0.150, 0.018), (0.074, -0.150, 0.026)), ((-0.050, -0.105, -0.262), (0.052, -0.090, -0.275)), ((0, 0.030, -0.215), (0.004, 0.020, -0.280), (0.012, -0.030, -0.330), (0.022, -0.090, -0.320), (0.034, -0.125, -0.275))),
                 sleep=((0.010, 0.040, 0.066), 0.0, (-0.078, -0.105, 0.060), ((-0.030, -0.165, 0.016), (0.030, -0.170, 0.016)), ((-0.050, 0.020, 0.016), (0.080, -0.020, 0.020)), ((0.075, 0.120, 0.050), (0.150, 0.060, 0.036), (0.155, -0.060, 0.032), (0.085, -0.150, 0.030), (-0.020, -0.182, 0.030))))
        c, pit, hp, fp, bp, tl = T[how]
        hp = up or hp
        M = M @ Matrix.Scale(k, 4)
        B_ = M @ tr(c) @ (rot(0.55, 4, "Z") if how == "sleep" else Matrix()) @ rot(pit, 4, "X")
        wide_ = (1.22, 0.90, 1.0) if how == "sleep" else ((0.98, 1.10, 0.95) if how == "hang" else (1, 1, 1))
        self.body.matrix_world = B_ @ Matrix.Diagonal((wide_[0] + 0.03 * breath, wide_[1], wide_[2] + 0.04 * breath, 1))
        hd = self.H = M @ tr(hp) @ rot(head[0], 4, "Z") @ rot(head[2], 4, "Y") @ rot(head[1], 4, "X") @ Matrix.Scale(1.12, 4)
        for o in (self.head, self.nose, self.whis):
            o.matrix_world = hd
        a, b = B_ @ V3((0, -0.110, 0.022)), hd @ V3((0, 0.012, -0.016))
        self.neck.matrix_world = GN.frame(a, b - a, R3 @ V3((0, 1, 0.3))) @ Matrix.Diagonal((k, k, k * max(0.6, (b - a).length / 0.080 / k), 1))
        for i, sd in enumerate((-1, 1)):
            for o in self.ears[i]:
                o.matrix_world = hd @ tr((sd * 0.0285, 0.0020, 0.0270)) @ rot(sd * (0.36 + 0.55 * ears), 4, "Y") @ rot(-0.12 - 0.75 * ears, 4, "X") @ rot(sd * (0.30 - 0.9 * ears), 4, "Z")
            F = hd @ tr((sd * CEYE.x, CEYE.y + 0.0065, CEYE.z)) @ rot(sd * 0.22, 4, "Z")
            g = gaze
            if look is not None:
                v = F.inverted() @ V3(look)
                g = (max(-0.45, min(0.45, math.atan2(v.x, -v.y))), max(-0.35, min(0.35, math.atan2(v.z, math.hypot(v.x, v.y)))))
            self.eyes_[i].matrix_world = F @ rot(g[0], 4, "Z") @ rot(-g[1], 4, "X")
            self.lids[i].matrix_world = F @ rot(sd * -0.16, 4, "Y") @ rot(-0.66 + 1.10 * (1 - lids), 4, "X")
            self.lids[i + 2].matrix_world = F @ rot(sd * -0.16, 4, "Y") @ rot(0.62 - 0.62 * (1 - lids), 4, "X") @ Matrix.Diagonal((1, 1, -1, 1))
        for q, (joint, at, pole) in enumerate((((-0.032, -0.100, -0.026), fp[0], (0, 1, 0.1)), ((0.032, -0.100, -0.026), fp[1], (0, 1, 0.1)), ((-0.036, 0.100, -0.014), bp[0], (0, -1, 0.3)), ((0.036, 0.100, -0.014), bp[1], (0, -1, 0.3)))):
            a = B_ @ V3(joint)
            at = V3(at) + V3((0, swing * (0.030 if q % 2 else -0.022), 0)) * (q > 1)
            w = M @ at
            el, w = GN.Drop._bend(a, w + R3 @ V3((0, 0.004, 0.010)) * k, self.L1 * k, self.L2 * k, R3 @ V3(pole))
            s = self.legs[q]
            s[0].matrix_world = GN.frame(a, el - a, R3 @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
            s[1].matrix_world = GN.frame(el, w - el, R3 @ V3((0, 1, 0.2))) @ Matrix.Diagonal((k, k, k, 1))
            dn = (w - el).normalized()
            if how == "hang":                                   # the paws hang limp
                fw = (dn * 0.75 + R3 @ V3((0, -0.6, 0))).normalized()
                s[2].matrix_world = GN.frame(w, -(R3 @ V3((0, -1, 0.35)) - fw * fw.dot(R3 @ V3((0, -1, 0.35)))) * -1, -fw) @ Matrix.Scale(k, 4)
            else:
                s[2].matrix_world = tr(w - R3 @ V3((0, 0.004, 0.010)) * k) @ R3.to_4x4() @ Matrix.Scale(k, 4)
        P = [V3(q) for q in tl]
        P[-1] = P[-1] + V3((0.040 * tail, 0, 0.020 * abs(tail)))
        P[-2] = P[-2] + V3((0.016 * tail, 0, 0))
        G = D.bez([M @ q for q in P], 27)
        for i, o in enumerate(self.tail):
            p, d = G[2 * i], G[2 * i + 1] - G[2 * i]
            o.matrix_world = GN.frame((p + G[2 * i + 1]) / 2, d, R3 @ V3((0.3, 1, 0.3))) @ Matrix.Diagonal((k * (1.0 - 0.018 * i),) * 2 + (k * max(0.8, d.length / 0.0165 / k),) + (1,))
        self.eye = hd @ V3((0, -0.05, 0.008))
        return hd


# ---------------------------------------------------------------- the two of us
def me_(m, k=0.80):
    """Me: ten, short dark curls, brick-striped pyjamas."""
    return _boy(m, "me89", k, "na_pyj", "na_pyjs")


def bub_(m, k=0.62):
    """My brother: five, blue-striped pyjamas."""
    return _boy(m, "bub89", k, "na_pyjb", "na_pyjbs")


def _boy(m, name, k, cloth, plain):
    p = VI._kid(m, name, k, "bz_sk2", "bz_hd2", "bz_nl2", "bz_iris", "bz_hair2", cloth, "bi_sock", cloth, False)
    VI._dress(p, m, cloth, BC.PYJ, plain, 0.03, 0.0, 0.94)
    g, zs = p.g.root, p.g.zs
    co = lathe(name + "_coll", [(0.064, -0.022), (0.086, -0.030), (0.098, -0.022), (0.092, 0.000), (0.080, 0.016), (0.070, 0.016)], m[plain], g, (0, 0.002, zs + 0.002), 60, False)
    co.scale = (1.06, 1.0, 1.0)
    for z in (1.21, 1.12, 1.03, 0.94, 0.85):
        q = SA.BY_ball(name + "_but", 0.0085, m["bi_trim"], g, 18, 12)
        q.location, q.scale = VI._round(BC.PYJ, 0.0, z) * 1.02, (1, 0.45, 1)
    return p


def sleeve(m, name, s, bub=False):
    """An arm from my side."""
    import wadi as WD
    a, b = ("na_pyjb", "na_pyjbs") if bub else ("na_pyj", "na_pyjs")
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd2"], nnail=m["bz_nl2"], pyj=m[a], pyja=m[a], band_=m[b]), s)


# ---------------------------------------------------------------- what the neighbours hang on it
def hung(m, name, key, w=0.46, h=0.92, seed=1, hood=False):
    """A coat on a hook: the hook point is the origin, it hangs down, its front looks along -Y."""
    e = H.empty(name)
    r = random.Random(seed)
    ph = [r.uniform(0, 6) for _ in range(4)]
    rows = []
    n = 64
    for v in np.linspace(0, 1, 40):
        z = -0.015 - h * v
        a = np.interp(v, (0, 0.05, 0.13, 0.22, 0.6, 1), (0.020, 0.075, 0.150, 0.185, 0.200, 0.225)) * w / 0.46
        b = np.interp(v, (0, 0.05, 0.13, 0.3, 1), (0.018, 0.040, 0.060, 0.070, 0.095))
        row = []
        for i in range(n):
            t = 2 * PI * i / n
            q = 1 + (0.05 + 0.13 * v) * S(6 * t + ph[0] + v) + 0.08 * v * S(11 * t + ph[1])
            row.append((a * C(t) * (1 + 0.04 * S(9 * v + ph[2])), b * S(t) * q, z + 0.012 * S(3 * t + ph[3]) * v))
        rows.append(row)
    D.loft(name + "_c", rows, m[key], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    for s in (-1, 1):                                           # empty sleeves
        t = Cloth(name + "_s", m[key], 26, 24, h * 0.7, 0.4, 0.005)
        P = [(s * 0.090, 0, -0.10), (s * 0.170, -0.005, -0.150), (s * (0.215 + 0.02 * r.random()), -0.040, -0.36), (s * 0.225, -0.065, -0.62), (s * 0.215, -0.070, -0.30 - h * 0.45)]
        C_, X = rails([(x * w / 0.46, y, z) for x, y, z in P], 26, (0, 1, 0))
        u = np.linspace(0, 1, 26)
        rr = np.interp(u, (0, 0.2, 0.7, 1), (0.045, 0.062, 0.052, 0.056))
        t.set(C_, X, rr, rr * 0.62, 1 + 0.06 * np.sin(u * 30 + ph[0])[:, None])
        t.o.parent = e
    for i in range(4):
        v = 0.22 + 0.17 * i
        SA.BY_ball(name + "_b", 0.010, m["na_ink"], e, 16, 10).location = (0.01, -np.interp(v, (0, 0.05, 0.13, 0.3, 1), (0.018, 0.040, 0.060, 0.070, 0.095)) - 0.006, -0.015 - h * v)
    D.tube(name + "_l", [V3((-0.018, 0, -0.03)), V3((-0.010, 0, 0.004)), V3((0.010, 0, 0.004)), V3((0.018, 0, -0.03))], 0.003, m[key], e)
    if hood:
        D.loft(name + "_h", [[(C(t) * 0.085 * q, 0.030 + S(t) * 0.050 * q, -0.035 - 0.15 * v) for t in [2 * PI * i / 40 for i in range(40)]] for v, q in ((0, 0.35), (0.12, 0.8), (0.4, 1.05), (0.75, 0.95), (1, 0.4))], m[key], e, cap=True)
    return e


def brolly(m, name="na_brl"):
    """A shut umbrella that hangs by its crook from the origin."""
    e = H.empty(name)
    P = [V3((0.045 * C(a) - 0.0, 0, 0.045 * S(a) - 0.045)) for a in np.linspace(-0.4, PI, 12)] + [V3((-0.045, 0, -0.14)), V3((-0.045, 0, -0.30))]
    D.tube(name + "_k", P, 0.0085, m["na_rail"], e)
    rows = []
    for v in np.linspace(0, 1, 26):
        r = np.interp(v, (0, 0.06, 0.25, 0.7, 1), (0.012, 0.026, 0.034, 0.024, 0.006))
        rows.append([(-0.045 + r * C(t) * (1 + 0.16 * C(8 * t + 5 * v)), r * S(t) * (1 + 0.16 * C(8 * t + 5 * v)), -0.27 - 0.60 * v) for t in [2 * PI * i / 64 for i in range(64)]])
    D.loft(name + "_c", rows, m["na_umb"], e)
    D.tube(name + "_t", [V3((-0.045, 0, -0.86)), V3((-0.045, 0, -0.93))], 0.004, m["na_steel"], e)
    return e


def netbag(m, name="na_net"):
    """A string bag with three oranges and a loaf, hanging from the origin."""
    e = H.empty(name)
    r = 0.105
    L = []
    c = V3((0, 0, -0.36))
    for i in range(16):
        for s in (-1, 1):
            P = []
            for v in np.linspace(0, 1, 22):
                b = 0.10 + 2.75 * v
                a = 2 * PI * i / 16 + s * 1.5 * v
                k = r * (1 + 0.05 * S(3 * a))
                P.append(tuple(c + V3((k * S(b) * C(a), 0.80 * k * S(b) * S(a), -1.18 * k * C(b)))))
            L.append(P)
    E.tubes(name + "_n", np.array(L), 0.0016, m["na_lace"], e, 5)
    for s in (-1, 1):
        D.tube(name + "_h", [c + V3((s * 0.045, 0, 0.115)), V3((s * 0.030, 0, -0.12)), V3((0, 0, 0.002))], 0.0035, m["na_lace"], e)
    for x, y, z in ((-0.036, -0.012, -0.066), (0.038, 0.008, -0.062), (0.002, -0.012, 0.005)):
        SA.BY_ball(name + "_o", 0.041, m["na_orange"], e, 32, 22).location = c + V3((x, y, z))
    return e


def bobble(m, key="na_wool", name="na_bob"):
    """A knitted hat for the top of a door; origin: the middle of its rim."""
    e = H.empty(name)
    n, rows = 96, []
    for v in np.linspace(0, 1, 34):
        z = 0.115 * v
        q = math.sqrt(max(0.0, 1 - v ** 2.6))
        rows.append([((0.176 * q + 0.004) * C(t) * (1 + 0.012 * C(32 * t)), (0.140 * q + 0.004) * S(t) * (1 + 0.016 * C(32 * t)), z) for t in [2 * PI * i / n for i in range(n)]])
    D.loft(name + "_c", rows, m[key], e, cap=False)
    D.loft(name + "_r", [[((0.183 + 0.010 * S(PI * v)) * C(t) * (1 + 0.012 * C(32 * t)), (0.147 + 0.010 * S(PI * v)) * S(t) * (1 + 0.016 * C(32 * t)), -0.018 + 0.042 * v) for t in [2 * PI * i / n for i in range(n)]] for v in np.linspace(0, 1, 9)], m["na_gold"], e, cap=False)
    o = bpy.data.objects.new(name + "_p", GN.pelt(name + "_pm", [((0, 0, 0.140), (0.022, 0.022, 0.022))], 3500, m["bi_fur"], lambda P, N: 0.030, lambda P, N: N, lambda P, N: np.array((0.62, 0.42, 0.10)) * np.ones((len(P), 1)), 77, 0.9, 0.8, 0.0022))
    o.parent = e
    bpy.context.scene.collection.objects.link(o)
    return e


class Web:
    """Cobwebs between two things. set(list of (p, q, r)): three corners each; what is left over is gone."""

    def __init__(self, m, n=3):
        self.o = []
        for i in range(n):
            r = random.Random(60 + i)
            L = []
            ang = [0, 0.18, 0.36, 0.55, 0.74, 0.88, 1.0]
            for a in ang:                                       # spokes, in the triangle (0,0), (1,0), (0,1)
                L.append([(u * (1 - a), 0, u * a) for u in np.linspace(0, 1, 8)])
            for j in range(9):
                u = 0.14 + 0.095 * j + r.uniform(-.02, .02)
                P = []
                for k in range(len(ang) - 1):
                    for q in (0, 0.33, 0.66):
                        a = ang[k] + (ang[k + 1] - ang[k]) * q
                        P.append((u * (1 - a), 0, u * a - 0.05 * u * S(PI * q)))
                P.append((0, 0, u))
                P = P[:19]
                L.append([P[int(round(z))] for z in np.linspace(0, 18, 8)])
            self.o.append(E.tubes(f"na_web{i}", np.array(L), 0.0011, m["na_web"], None, 4))
        self.set()

    def set(self, T=()):
        for i, o in enumerate(self.o):
            if i < len(T):
                p, q, r = (V3(v) for v in T[i])
                a, b = q - p, r - p
                n = a.cross(b).normalized() * 0.1
                o.matrix_world = Matrix(((a.x, n.x, b.x, p.x), (a.y, n.y, b.y, p.y), (a.z, n.z, b.z, p.z), (0, 0, 0, 1)))
            else:
                o.matrix_world = FAR


class Lights:
    """A string of coloured bulbs. set(points, k 0..1 or a list of four)."""

    def __init__(self, m, n=18):
        self.m, self.n = m, n
        self.w = VI.Tube("na_wire", m["na_ink"], 80, 6)
        self.b = [SA.BY_ball("na_blt", 0.0125, m[f"na_l{i % 4}"], None, 18, 12) for i in range(n)]
        self.set()

    def set(self, P=None, k=1.0):
        self.w.set(P, (0.0025, 0.0025)) if P else self.w.set()
        G = D.bez([V3(p) for p in P], self.n * 2) if P else None
        for i, o in enumerate(self.b):
            o.matrix_world = tr(G[2 * i + 1] + V3((0, 0, -0.016))) @ Matrix.Diagonal((1, 1, 1.35, 1)) if P else FAR
        for i in range(4):
            self.m[f"na_l{i}k"].default_value = 9.0 * (k[i] if isinstance(k, (list, tuple)) else k)


class Game:
    """The board on the rug, two counters each, one die. set(M, places, die)."""
    N, SQ = 8, 0.0560

    def __init__(self, m):
        e = self.e = H.empty("na_game")
        bx("na_gb", (0, 0, 0.005), (0.500, 0.500, 0.010), m["na_wool"], e, 0.002)
        quad("na_gbp", 0.480, 0.480, m["na_board"], e, (0, 0, 0.0112), 2, 2, True)
        self.t = []
        for i, key in enumerate(("na_doorr", "na_gold", "na_shirt", "na_leaf")):
            q = H.empty("na_tok", e)
            lathe("na_tokb", [(0.0001, 0.0), (0.0155, 0.0), (0.0160, 0.004), (0.0080, 0.014), (0.0062, 0.024), (0.0100, 0.031), (0.0105, 0.036), (0.0070, 0.043), (0.0001, 0.0455)], m[key], q, (0, 0, 0), 28)
            q.scale = (1.35,) * 3
            self.t.append(q)
        d = self.d = H.empty("na_die", e)
        bx("na_dieb", (0, 0, 0), (0.024, 0.024, 0.024), m["na_white"], d, 0.003)
        for f, pts in (((0, 0, 1), ((0, 0), (-1, -1), (1, 1), (-1, 1), (1, -1))), ((0, -1, 0), ((-1, -1), (1, 1))), ((1, 0, 0), ((0, 0),))):
            n = V3(f)
            a = n.orthogonal().normalized()
            b = n.cross(a)
            for u, v in pts:
                q = lathe("na_pip", [(0.0001, 0.0004), (0.0022, 0.0004), (0.0024, 0.0)], m["na_ink"], d, (0, 0, 0), 12)
                q.matrix_local = tr(n * 0.0120 + a * u * 0.0062 + b * v * 0.0062) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.hide()

    def at(self, num):
        """Where a square's middle is, on the board."""
        j, i = divmod(num - 1, 8)
        i = 7 - i if j % 2 else i
        return V3(((i - 3.5) * self.SQ, (j - 3.5) * self.SQ, 0.0115))

    def objs(self):
        return [o for o in fam(self.e) if o.type != "EMPTY"]

    def hide(self):
        self.e.matrix_world = FAR

    def set(self, M, at=(3, 17, 30, 41), die=((0.17, -0.29, 0.0120), 0.4)):
        """at: numbers of squares or places on the board."""
        self.e.matrix_world = M
        for q, a in zip(self.t, at):
            q.location = self.at(a) if isinstance(a, (int, float)) else V3(a)
        self.d.matrix_local = tr(die[0]) @ (die[1] if isinstance(die[1], Matrix) else rot(die[1], 4, "Z"))


def stool(m):
    """What I stand on to reach the spy-hole: 34 cm high."""
    e = H.empty("na_stool")
    bx("na_stt", (0, 0, 0.325), (0.40, 0.30, 0.030), m["na_table"], e, 0.006)
    for sx in (-1, 1):
        bx("na_sts", (sx * 0.165, 0, 0.155), (0.026, 0.26, 0.310), m["na_table"], e, 0.004)
    bx("na_stm", (0, 0, 0.16), (0.32, 0.022, 0.07), m["na_table"], e, 0.003)
    return e


def marker(m):
    """A fat black felt pen: its tip is the origin, it stands along +Z."""
    e = H.empty("na_mark")
    lathe("na_mkt", [(0.0001, 0.0), (0.0035, 0.002), (0.0038, 0.010), (0.0060, 0.012), (0.0068, 0.026)], m["na_blk"], e, (0, 0, 0), 28)
    lathe("na_mkb", [(0.0068, 0.024), (0.0100, 0.036), (0.0102, 0.130), (0.0085, 0.136), (0.0001, 0.137)], m["na_doorr"], e, (0, 0, 0), 32)
    lathe("na_mkr", [(0.0104, 0.040), (0.0106, 0.042), (0.0106, 0.058), (0.0104, 0.060)], m["na_enamw"], e, (0, 0, 0), 32, False)
    return e

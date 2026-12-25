"""EP70: a black log bathhouse at the edge of the woods, one night every winter, a family with their backs to its door; a big shaggy hand; a boy with a red thread
round his wrist; an embroidered towel, shirts on pegs, a frozen window, a washing line in spring."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import basso as BS
import bayou as BY
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import canot as CN
import detail as D
import eire as E
import gott as GT
import hag as H
import hameln as HA
import hollow as HO
import mere as ME
import qilou as QL
import soot as SO
import timber as TI
import umi as U
import vanity as VAN
import varde as VD
import village as V
import wheat as W
import wolf as WF

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
Z0 = 0.16                                                       # the boards in front of the door, and the floor inside
DW, DH = 0.42, 1.80                                             # the doorway: half its width, its top
HX_, HY_ = 4.2, -17.5                                           # our house
PX_, TX, LX_, LY_ = 60.0, 100.0, -1.6, -6.4                     # the wall with the pegs, the towel, the washing line
WX_, WY_ = -1.5, -8.6                                           # the frozen window
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
PIC = "banya_"


# ---------------------------------------------------------------- cloth, soot, frost
_FROST = []


def frosty(m, col=(0.60, 0.69, 0.80)):
    """Hoarfrost that can creep over a material. frost(k): 0 none, 1 white all over."""
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    g, n1, n2, a1, a2, mr, w, mx = N("NewGeometry"), N("TexNoise"), N("TexNoise"), N("Math"), N("Math"), N("MapRange"), N("Value"), N("MixRGB")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 2.6, 4
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 85, 5
    ln(g.outputs["Position"], n1.inputs["Vector"]), ln(g.outputs["Position"], n2.inputs["Vector"])
    a1.operation, a1.inputs[1].default_value = "MULTIPLY_ADD", 0.75
    ln(n2.outputs["Fac"], a1.inputs[0]), ln(n1.outputs["Fac"], a1.inputs[2])
    a2.operation, a2.inputs[1].default_value = "MULTIPLY_ADD", 1.25
    ln(w.outputs[0], a2.inputs[0]), ln(a1.outputs[0], a2.inputs[2])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 1.50, 1.92
    mr.inputs["To Max"].default_value = 0.88
    ln(a2.outputs[0], mr.inputs["Value"]), ln(mr.outputs[0], mx.inputs["Fac"])
    b = p.inputs["Base Color"]
    if b.is_linked:
        ln(b.links[0].from_socket, mx.inputs["Color1"])
    else:
        mx.inputs["Color1"].default_value = b.default_value
    mx.inputs["Color2"].default_value = (*col, 1)
    ln(mx.outputs[0], b)
    w.outputs[0].default_value = -1.0
    _FROST.append(w.outputs[0])
    return m


def frost(k):
    for w in _FROST:
        w.default_value = float(k) if k > 0 else -1.0


def linen(name, a=(0.400, 0.372, 0.312), b=(0.330, 0.304, 0.250)):
    return D.mat(name, a, 0.95, b, 520, 0.24)


def printed(name, base, file="big", at=(0, 1.06), size=0.386, side=1, ink=(0.012, 0.011, 0.011)):
    """That cloth with a black hand on it, laid on in the cloth's own x and z where y * side > 0. Returns the material and how black it is."""
    m = base.copy()
    m.name = name
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    tc, sx, cb, im, mr, sp, mu, mu2, w, mx = N("TexCoord"), N("SeparateXYZ"), N("CombineXYZ"), N("TexImage"), N("MapRange"), N("SeparateColor"), N("Math"), N("Math"), N("Value"), N("MixRGB")
    im.image = bpy.data.images.load(str(BS.HOR / f"{PIC}{file}.png"), check_existing=True)
    im.image.colorspace_settings.name, im.extension = "Non-Color", "CLIP"
    ln(tc.outputs["Object"], sx.inputs[0])
    for k, c, s in (("X", at[0], size * side), ("Z", at[1], size * 1.25)):
        q = N("MapRange")
        q.clamp = False
        q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = c - s / 2, c + s / 2
        ln(sx.outputs[k], q.inputs["Value"]), ln(q.outputs[0], cb.inputs["X" if k == "X" else "Y"])
    ln(cb.outputs[0], im.inputs[0]), ln(im.outputs["Color"], sp.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = (0.03, 0.05) if side > 0 else (-0.03, -0.05)
    ln(sx.outputs["Y"], mr.inputs["Value"])
    mu.operation = mu2.operation = "MULTIPLY"
    mk = N("MapRange")                                          # darker than the picture: wet soot
    mk.inputs["From Max"].default_value = 0.62
    ln(sp.outputs[0], mk.inputs["Value"])
    ln(mk.outputs[0], mu.inputs[0]), ln(mr.outputs[0], mu.inputs[1]), ln(mu.outputs[0], mu2.inputs[0]), ln(w.outputs[0], mu2.inputs[1]), ln(mu2.outputs[0], mx.inputs["Fac"])
    b = p.inputs["Base Color"]
    ln(b.links[0].from_socket, mx.inputs["Color1"]) if b.is_linked else None
    mx.inputs["Color2"].default_value = (*ink, 1)
    ln(mx.outputs[0], b)
    w.outputs[0].default_value = 0.0
    w.name = "much_" + file
    return m, w.outputs[0]


def sooty(name, skin, soot=(0.020, 0.018, 0.017), lo=0.012, hi=0.055, much=0.93):
    """A hand's skin, black with soot from the wrist to the fingertips, thinner in the creases."""
    m = D.mat(name, skin, 0.62, tuple(0.86 * q for q in skin), 26, 0.06)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    tc, sx, n1, n2, ad, a2, mr, mx = N("TexCoord"), N("SeparateXYZ"), N("TexNoise"), N("TexNoise"), N("Math"), N("Math"), N("MapRange"), N("MixRGB")
    ln(tc.outputs["Object"], sx.inputs[0]), ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"])
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 60, 5
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 420, 3
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.060
    ln(n1.outputs["Fac"], ad.inputs[0]), ln(sx.outputs["Z"], ad.inputs[2])
    a2.operation, a2.inputs[1].default_value = "MULTIPLY_ADD", 0.022
    ln(n2.outputs["Fac"], a2.inputs[0]), ln(ad.outputs[0], a2.inputs[2])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = lo + 0.041, hi + 0.041, much
    ln(a2.outputs[0], mr.inputs["Value"]), ln(mr.outputs[0], mx.inputs["Fac"])
    b = p.inputs["Base Color"]
    ln(b.links[0].from_socket, mx.inputs["Color1"])
    mx.inputs["Color2"].default_value = (*soot, 1)
    ln(mx.outputs[0], b)
    return m


def washing(name):
    """Thin linen on a line: white from outside, but the sun behind it shows what is on the inner side. Returns the material and how strong that is."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    uv, im, sp, w, mu, di, tl, mx, ou, mc, no, tc, rp, bk, m2, dc = (N(q) for q in ("UVMap", "TexImage", "SeparateColor", "Value", "Math", "BsdfDiffuse", "BsdfTranslucent", "MixShader", "OutputMaterial", "MixRGB", "TexNoise", "TexCoord", "MapRange", "NewGeometry", "Math", "MixRGB"))
    im.image = bpy.data.images.load(str(BS.HOR / f"{PIC}big.png"), check_existing=True)
    im.image.colorspace_settings.name, im.extension = "Non-Color", "CLIP"
    ln(uv.outputs[0], im.inputs[0]), ln(im.outputs["Color"], sp.inputs[0])
    mu.operation = m2.operation = "MULTIPLY"
    ln(sp.outputs[0], mu.inputs[0]), ln(w.outputs[0], mu.inputs[1])
    mc.inputs["Color1"].default_value, mc.inputs["Color2"].default_value = (0.86, 0.80, 0.66, 1), (0.006, 0.005, 0.005, 1)
    ln(mu.outputs[0], mc.inputs["Fac"]), ln(mc.outputs[0], tl.inputs["Color"])
    fr, mxm = N("Value"), N("Math")                              # how much of it one sees on the outer side
    fr.name, mxm.operation = "front", "MAXIMUM"
    fr.outputs[0].default_value = 0.0
    ln(bk.outputs["Backfacing"], mxm.inputs[0]), ln(fr.outputs[0], mxm.inputs[1])
    ln(mxm.outputs[0], m2.inputs[0]), ln(mu.outputs[0], m2.inputs[1])
    dc.inputs["Color1"].default_value, dc.inputs["Color2"].default_value = (0.60, 0.59, 0.54, 1), (0.015, 0.014, 0.014, 1)
    ln(m2.outputs[0], dc.inputs["Fac"]), ln(dc.outputs[0], di.inputs["Color"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 260, 3
    ln(tc.outputs["Object"], no.inputs["Vector"])
    bm = N("Bump")
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = 0.16, 0.001
    ln(no.outputs["Fac"], bm.inputs["Height"]), ln(bm.outputs[0], di.inputs["Normal"])
    rp.inputs["To Min"].default_value = 0.0
    mx.inputs[0].default_value = 0.72
    ln(di.outputs[0], mx.inputs[1]), ln(tl.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    w.outputs[0].default_value = 1.0
    return m, w.outputs[0]


def towel(name="bn_towel"):
    """Linen on which cross-stitch pictures sew themselves. Returns the material and how far it has come (0..1)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    uv, a, b, o, sp, w, su, gt, mu, mx, bm, hm = (N(q) for q in ("UVMap", "TexImage", "TexImage", "TexImage", "SeparateColor", "Value", "Math", "MapRange", "Math", "MixRGB", "Bump", "MixRGB"))
    for q, f in ((a, "sewn.png"), (b, "linen.jpg"), (o, "order.png")):
        q.image = bpy.data.images.load(str(BS.HOR / f"{PIC}{f}"), check_existing=True)
        ln(uv.outputs[0], q.inputs[0])
    o.image.colorspace_settings.name = "Non-Color"
    a.image.alpha_mode = "CHANNEL_PACKED"
    ln(o.outputs["Color"], sp.inputs[0])
    su.operation, mu.operation = "SUBTRACT", "MULTIPLY"
    ln(w.outputs[0], su.inputs[0]), ln(sp.outputs[0], su.inputs[1])
    gt.inputs["From Min"].default_value, gt.inputs["From Max"].default_value = 0.0, 0.004
    ln(su.outputs[0], gt.inputs["Value"]), ln(gt.outputs[0], mu.inputs[0]), ln(a.outputs["Alpha"], mu.inputs[1])
    ln(mu.outputs[0], mx.inputs["Fac"]), ln(b.outputs["Color"], mx.inputs["Color1"]), ln(a.outputs["Color"], mx.inputs["Color2"])
    ln(mx.outputs[0], p.inputs["Base Color"])
    ln(mu.outputs[0], hm.inputs["Fac"]), ln(sp.outputs[2], hm.inputs["Color1"]), ln(sp.outputs[1], hm.inputs["Color2"])
    ln(hm.outputs[0], bm.inputs["Height"]), ln(bm.outputs[0], p.inputs["Normal"])
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = 0.55, 0.004
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.85, 0.25
    return m, w.outputs[0]


def icedpane(name="bn_pane"):
    """A window grown over with ice. small(k): a hand has thawed a hole its own size; big(k): the hole becomes another hand. Object x, z in metres round the print."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, sx = N("TexCoord"), N("SeparateXYZ")
    ln(tc.outputs["Object"], sx.inputs[0])

    def M(op, a, b=None, c=None, clamp=False):
        q = N("Math")
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]

    def pic(file, cx, cz, w, h, chan, ext="CLIP"):
        cb, im, sp = N("CombineXYZ"), N("TexImage"), N("SeparateColor")
        im.image = bpy.data.images.load(str(BS.HOR / file), check_existing=True)
        im.image.colorspace_settings.name, im.extension = "Non-Color", ext
        ln(M("ADD", M("DIVIDE", M("SUBTRACT", sx.outputs["X"], cx), w), 0.5), cb.inputs[0]), ln(M("ADD", M("DIVIDE", M("SUBTRACT", sx.outputs["Z"], cz), h), 0.5), cb.inputs[1])
        ln(cb.outputs[0], im.inputs[0]), ln(im.outputs["Color"], sp.inputs[0])
        return [sp.outputs[q] for q in chan]
    ks, kb = N("Value"), N("Value")
    ks.outputs[0].default_value = kb.outputs[0].default_value = 0.0
    n = N("TexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 42, 5
    ln(tc.outputs["Object"], n.inputs["Vector"])
    wob = M("MULTIPLY", M("SUBTRACT", n.outputs["Fac"], 0.5), 0.050)
    gs = pic(PIC + "kid.png", 0.0, 0.0, 0.250, 0.3125, (1,))[0]
    gb = pic(PIC + "big.png", 0.0, 0.030, 0.400, 0.500, (1,))[0]
    # 0.5 is the outline; the hole opens from the middle of the hand to its edge
    cs = M("MULTIPLY", M("ADD", M("SUBTRACT", gs, M("SUBTRACT", 1.0, M("MULTIPLY", ks.outputs[0], 0.5))), wob), 40.0, None, True)
    cb_ = M("MULTIPLY", M("ADD", M("SUBTRACT", gb, M("SUBTRACT", 1.0, M("MULTIPLY", kb.outputs[0], 0.5))), wob), 40.0, None, True)
    cl = M("MAXIMUM", cs, cb_)
    fr, br = pic("zem_frost.png", 0.04, 0.0, 1.02, 1.60, (1, 0), "MIRROR")
    n2 = N("TexNoise")
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 210, 6
    ln(tc.outputs["Object"], n2.inputs["Vector"])
    ice = M("ADD", M("MULTIPLY", fr, 0.62), M("MULTIPLY", n2.outputs["Fac"], 0.55), None, True)
    rp = N("ValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.15, (0.105, 0.150, 0.215, 1), 0.85, (0.44, 0.56, 0.68, 1)
    ln(ice, rp.inputs[0])
    em, di, ad, t, gl, m1, m2, ou = (N(q) for q in ("Emission", "BsdfDiffuse", "AddShader", "BsdfTransparent", "BsdfGlossy", "MixShader", "MixShader", "OutputMaterial"))
    ln(rp.outputs[0], em.inputs["Color"]), ln(rp.outputs[0], di.inputs["Color"])
    em.inputs["Strength"].default_value = 0.16
    bm = N("Bump")
    bm.inputs["Strength"].default_value, bm.inputs["Distance"].default_value = 0.5, 0.002
    ln(ice, bm.inputs["Height"]), ln(bm.outputs[0], di.inputs["Normal"])
    ln(em.outputs[0], ad.inputs[0]), ln(di.outputs[0], ad.inputs[1])
    gl.inputs["Roughness"].default_value, m1.inputs[0].default_value = 0.03, 0.05
    t.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1)
    ln(t.outputs[0], m1.inputs[1]), ln(gl.outputs[0], m1.inputs[2])
    ln(M("MULTIPLY", cl, 0.97), m2.inputs[0]), ln(ad.outputs[0], m2.inputs[1]), ln(m1.outputs[0], m2.inputs[2]), ln(m2.outputs[0], ou.inputs["Surface"])
    return m, ks.outputs[0], kb.outputs[0]


def mats():
    m = GT.folk_mats(GT.land_mats(GT.mats()))
    n, wd = D.mat, U._wood
    m.update(
        band_=bandmat(), edge_=n("bn_edge", (0.030, 0.052, 0.150), 0.9, (0.020, 0.036, 0.110), 500, 0.3), sheep_=n("bn_sheep", (0.105, 0.078, 0.056), 1.0, (0.062, 0.046, 0.034), 120, 0.7), hme=n("bn_hme", (0.034, 0.022, 0.016), 0.45, (0.060, 0.040, 0.028), 90), hsis=n("bn_hsis", (0.360, 0.238, 0.112), 0.6, (0.235, 0.146, 0.064), 90), hdad=n("bn_hdad", (0.082, 0.050, 0.030), 0.85, (0.130, 0.084, 0.052), 90),
        lin=linen("bn_lin"), linw=linen("bn_linw", (0.600, 0.580, 0.525), (0.545, 0.520, 0.462)), trs=n("bn_trs", (0.070, 0.066, 0.064), 1.0, (0.046, 0.044, 0.043), 300, 0.4), skirtd=n("bn_skirt", (0.060, 0.072, 0.092), 1.0, (0.040, 0.050, 0.066), 280, 0.4),
        valen=n("bn_valen", (0.215, 0.205, 0.195), 1.0, (0.150, 0.143, 0.136), 210, 0.7), sash_=n("bn_sash", (0.125, 0.078, 0.036), 0.95, (0.070, 0.045, 0.022), 300, 0.4), redt=BS._lit(n("bn_redt", (0.640, 0.014, 0.012), 0.6, (0.440, 0.008, 0.008), 900, 0.2), (1.0, 0.02, 0.015), 0.10),
        thrb=n("bn_thrb", (0.030, 0.110, 0.330), 0.7), thrg=n("bn_thrg", (0.040, 0.190, 0.060), 0.7), thry=n("bn_thry", (0.560, 0.360, 0.030), 0.7), thrk=n("bn_thrk", (0.110, 0.095, 0.085), 0.8),
        logk=frosty(GT.snowy(wd("bn_logk", (0.062, 0.050, 0.043), (0.021, 0.017, 0.015), "x", 0.8, 0.8), 0.86, 1.06)), logky=frosty(GT.snowy(wd("bn_logky", (0.060, 0.048, 0.042), (0.020, 0.016, 0.014), "y", 0.8, 0.8), 0.86, 1.06)), endk=frosty(n("bn_endk", (0.105, 0.078, 0.058), 0.95, (0.040, 0.030, 0.024), 26, 0.6)),
        logp=wd("bn_logp", (0.190, 0.118, 0.068), (0.105, 0.062, 0.035), "x", 0.8, 0.6), logn=wd("bn_logn", (0.300, 0.175, 0.090), (0.180, 0.098, 0.048), "x", 0.8, 0.6), logny=GT.snowy(wd("bn_logny", (0.250, 0.146, 0.076), (0.140, 0.078, 0.040), "y", 0.8, 0.6), 0.86, 1.06), lognx=GT.snowy(wd("bn_lognx", (0.250, 0.146, 0.076), (0.140, 0.078, 0.040), "x", 0.8, 0.6), 0.86, 1.06), endn=n("bn_endn", (0.330, 0.215, 0.120), 0.9, (0.200, 0.120, 0.064), 26, 0.5),
        mossk=n("bn_moss", (0.036, 0.034, 0.026), 1.0, (0.018, 0.018, 0.014), 40, 0.9), mossn=n("bn_mossn", (0.120, 0.112, 0.070), 1.0, (0.070, 0.064, 0.042), 40, 0.9),
        plk=frosty(wd("bn_plk", (0.082, 0.062, 0.050), (0.030, 0.023, 0.019), "z", 0.9, 0.7)), deckk=GT.snowy(wd("bn_deck", (0.150, 0.120, 0.095), (0.070, 0.054, 0.043), "x", 0.9, 0.7), 1.10, 1.32), floork=wd("bn_floork", (0.105, 0.078, 0.058), (0.048, 0.036, 0.028), "y", 0.9, 0.6), ironk=BI._metal(n("bn_iron", (0.075, 0.070, 0.066), 0.55, (0.110, 0.062, 0.036), 14, 0.5), 0.6),
        stones_=frosty(n("bn_stone", (0.120, 0.112, 0.106), 0.9, (0.040, 0.037, 0.035), 5, 0.7)), blackin=n("bn_black", (0.006, 0.005, 0.005), 1.0), splitw=wd("bn_split", (0.360, 0.250, 0.145), (0.230, 0.150, 0.082), "y", 0.9, 0.5), splite=n("bn_splite", (0.560, 0.420, 0.260), 0.9, (0.400, 0.280, 0.160), 20, 0.5), barkw=n("bn_barkw", (0.480, 0.455, 0.410), 0.85, (0.070, 0.060, 0.052), 11, 0.5),
        bucket=wd("bn_bucket", (0.330, 0.220, 0.120), (0.200, 0.128, 0.068), "z", 0.9, 0.4), twigv=n("bn_twigv", (0.120, 0.072, 0.040), 0.9, (0.070, 0.042, 0.025), 30, 0.3), leafv=n("bn_leafv", (0.110, 0.115, 0.045), 0.9, (0.070, 0.062, 0.026), 12, 0.2), icew=n("bn_icew", (0.420, 0.520, 0.600), 0.16, (0.300, 0.400, 0.490), 5, 0.12),
        lapa=sooty("bn_lapa", (0.265, 0.250, 0.228), (0.030, 0.027, 0.025), 0.045, 0.110, 0.78), lapn=n("bn_lapn", (0.110, 0.098, 0.084), 0.45, (0.060, 0.052, 0.044), 40, 0.2), peltg=n("bn_pelt", (0.250, 0.240, 0.222), 0.75, (0.085, 0.080, 0.074), 34, 0.0), sootsk=None,
        grassp=n("bn_grassp", (0.085, 0.190, 0.036), 0.9, (0.050, 0.120, 0.022), 4, 0.1), lawnp=n("bn_lawnp", (0.075, 0.140, 0.034), 1.0, (0.046, 0.090, 0.022), 2.2, 0.4), dand=n("bn_dand", (0.780, 0.560, 0.030), 0.7), rope70=n("bn_rope", (0.420, 0.340, 0.220), 1.0, (0.290, 0.225, 0.140), 300, 0.6), peg_=n("bn_peg", (0.480, 0.350, 0.200), 0.8, (0.360, 0.250, 0.140), 20, 0.2),
        carved=GT.snowy(n("bn_carved", (0.560, 0.580, 0.580), 0.8, (0.420, 0.440, 0.450), 7, 0.3), 0.86, 1.06), winy=V.emit("bn_winy", (1.0, 0.62, 0.26), 1.5)[0], barkb=BI.bark())
    m["bark"] = m["barkb"]
    m["sootsk"] = sooty("bn_sootsk", (0.520, 0.330, 0.238))
    m["kidskin"] = n("bn_kid", (0.490, 0.300, 0.208), 0.5, (0.420, 0.244, 0.164), 26, 0.06)
    m["snow70"] = GT.D.mat("bn_snow", (0.640, 0.700, 0.800), 0.72, (0.560, 0.630, 0.750), 7.0, 0.12)
    for k in ("snow70", "barkb", "fir", "firs", "lawnp", "grassp"):
        BI.air(m[k], 0.010)
    return m


# ---------------------------------------------------------------- log houses
def courses(name, a, b, n, m, ends, moss, par, holes=(), over=0.20, z0=0.0, seed=0):
    """Logs from a to b (x, y), n of them on top of each other. holes: (from, to, z0, z1) along the wall."""
    a, b = V3((*a, 0)), V3((*b, 0))
    d, L = (b - a).normalized(), (b - a).length
    r = random.Random(seed)
    for i in range(n):
        z = z0 + HO.PITCH * (i + 0.5)
        cuts = sorted((h[0], h[1]) for h in holes if h[2] - 0.02 < z < h[3] + 0.02)
        p = -over - r.uniform(0, 0.05)
        for c in cuts + [(L + over + r.uniform(0, 0.05), 99)]:
            if c[0] - p > 0.04:
                HO.log(name, a + d * p + V3((0, 0, z)), a + d * c[0] + V3((0, 0, z)), HO.R * r.uniform(0.96, 1.05), m, seed + i * 7 + p, None, ends, par)
            p = c[1]
        zz = z0 + HO.PITCH * i
        cuts = sorted((h[0], h[1]) for h in holes if h[2] - 0.02 < zz < h[3] + 0.02)
        p = 0.0
        for c in cuts + [(L, 99)]:
            if i and c[0] - p > 0.04:
                bx(name + "_moss", a + d * (p + c[0]) / 2 + V3((0, 0, zz)), (c[0] - p, 0.125, 0.085), moss, par, 0.012, (0, 0, math.atan2(d.y, d.x)))
            p = c[1]


def gabled(par, m, x0, x1, y0, y1, wall, rise, board, seed, ov=0.38, front=0.62, back=0.35, thick=0.24, snow=True):
    """A roof whose ridge runs along y, its gables of boards, snow on top. Returns the snow."""
    r = random.Random(seed)
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    a = math.atan2(rise, hw)
    items = []
    for y in (y0 + 0.10, y1 - 0.10):
        x = x0
        while x < x1 - 0.02:
            w = min(r.uniform(0.13, 0.19), x1 - x)
            h = max(0.05, rise * (1 - abs(x + w / 2 - cx) / hw) + 0.05)
            items.append((tr((x + w / 2, y + r.uniform(-0.004, 0.004), wall + h / 2 - 0.05)), (w - 0.007, 0.034, h)))
            x += w
    ya, yb = y0 - front, y1 + back
    for s in (-1, 1):
        run = (hw + ov) / C(a)
        items.append((tr((cx + s * (hw + ov) / 2, (ya + yb) / 2, wall + rise - run / 2 * S(a) + 0.045)) @ rot(s * a, 4, "Y"), (run, yb - ya, 0.050)))
        items.append((tr((cx + s * (hw + ov) / 2, ya - 0.014, wall + rise - run / 2 * S(a) + 0.020)) @ rot(s * a, 4, "Y"), (run + 0.02, 0.030, 0.150)))
    BI.slabs("bn_roof", items, board, par, 0.004, seed)
    for y in np.linspace(ya + 0.12, y0 - 0.1, 2):               # the rafters one sees under the front
        for s in (-1, 1):
            run = (hw + ov) / C(a)
            BI.slabs("bn_raft", [(tr((cx + s * (hw + ov) / 2, y, wall + rise - run / 2 * S(a) - 0.035)) @ rot(s * a, 4, "Y"), (run, 0.075, 0.095))], board, par, 0.003, seed + 1)
    if not snow:
        return None
    rows, ny, nx = [], 46, 40
    for j in range(ny):
        u = j / (ny - 1)
        y = ya - 0.05 + (yb - ya + 0.10) * u
        e = min(1.0, 4 * u * (1 - u) * 5) ** 0.5
        top, bot = [], []
        for i in range(nx):
            q = -1 + 2 * i / (nx - 1)
            x = q * (hw + ov + 0.05)
            zr = wall + rise * (1 - abs(x) / hw) + 0.075
            t = thick * (0.25 + 0.75 * e) * (1 - abs(q) ** 9) ** 0.5 * (1 + 0.28 * noise.noise((x * 1.1, y * 0.9, seed)) + 0.08 * noise.noise((x * 4, y * 4, seed)))
            soft = 0.10 * math.exp(-(x / 0.28) ** 2)            # the ridge is round
            top.append((cx + x, y, zr + t - soft))
            bot.append((cx + x, y, zr - 0.012))
        rows.append(top + bot[::-1])
    return D.loft("bn_roofsnow", rows, m["snow70"], par)


class Banya:
    """Front in the plane y = 0, looking to -Y; the doorway's middle at x = 0. set(door 0 shut .. 1.9 wide open, inwards; light; snow; cold)."""
    X0, X1, Y1, N, RISE = -1.95, 1.45, 3.55, 10, 1.20

    def __init__(self, m, sc):
        self.m = m
        e = self.root = H.empty("bn_house")
        R, wl = HO.R, HO.PITCH * self.N
        X0, X1, Y1 = self.X0, self.X1, self.Y1
        hole = [(-DW - 0.05 - X0, DW + 0.05 - X0, 0.23, DH - 0.02)]
        courses("bn_wf", (X0, R), (X1, R), self.N, m["logk"], m["endk"], m["mossk"], e, hole, seed=3)
        courses("bn_wb", (X0, Y1), (X1, Y1), self.N, m["logk"], m["endk"], m["mossk"], e, seed=33)
        courses("bn_wl", (X0 + 0.02, R), (X0 + 0.02, Y1), self.N, m["logky"], m["endk"], m["mossk"], e, z0=HO.PITCH / 2, seed=63)
        courses("bn_wr", (X1 - 0.02, R), (X1 - 0.02, Y1), self.N, m["logky"], m["endk"], m["mossk"], e, z0=HO.PITCH / 2, seed=93)
        self.wall = wl
        self.white = [gabled(e, m, X0 - 0.10, X1 + 0.10, 0.0, Y1 + R, wl + 0.05, self.RISE, m["plk"], 5)]
        r = random.Random(4)
        L, y = [], R
        while y < Y1:                                           # floor and ceiling
            w = r.uniform(0.17, 0.24)
            L.append((tr(((X0 + X1) / 2, y + w / 2, Z0 - 0.02 + r.uniform(-0.003, 0.003))), (X1 - X0 - 0.1, w - 0.006, 0.04)))
            L.append((tr(((X0 + X1) / 2, y + w / 2, wl - 0.03)), (X1 - X0 - 0.1, w + 0.004, 0.05)))
            y += w
        BI.slabs("bn_floor", L, m["floork"], e, 0.002, 6)
        bx("bn_under", ((X0 + X1) / 2, Y1 / 2, 0.06), (X1 - X0 - 0.1, Y1, 0.08), m["blackin"], e, 0.0)
        L, y = [], -1.36
        while y < -0.06:                                        # the boards outside
            w = 0.158
            L.append((tr((0.0 + r.uniform(-0.02, 0.02), y + w / 2, Z0 - 0.022 + r.uniform(-0.002, 0.002))), (2.36, w - 0.007, 0.044)))
            y += w
        self.deck = BI.slabs("bn_deckb", L, m["deckk"], e, 0.002, 8)
        for x in (-1.0, 0.0, 1.0):
            bx("bn_joist", (x, -0.70, 0.065), (0.12, 1.30, 0.10), m["plk"], e, 0.004)
        for s in (-1, 1):                                       # the frame
            bx("bn_jamb", (s * (DW + 0.055), 0.095, (DH + 0.10) / 2 + 0.05), (0.110, 0.290, DH + 0.0), m["plk"], e, 0.006)
        bx("bn_lintel", (0, 0.090, DH + 0.075), (2 * DW + 0.34, 0.310, 0.150), m["plk"], e, 0.006)
        bx("bn_sill", (0, 0.090, 0.165), (2 * DW + 0.02, 0.270, 0.110), m["plk"], e, 0.008)
        d = self.door = H.empty("bn_doorh", e, (DW - 0.004, 0.035, 0.0))
        L, x = [], -2 * DW + 0.012
        for w in (0.150, 0.178, 0.160, 0.182, 0.150):
            L.append((tr((x + w / 2, 0, (0.224 + DH - 0.004) / 2)), (w - 0.004, 0.036, DH - 0.004 - 0.224)))
            x += w
        BI.slabs("bn_leaf", L, m["plk"], d, 0.0015, 9)
        BI.slabs("bn_batten", [(tr((-DW, 0.032, z)), (2 * DW - 0.10, 0.030, 0.105)) for z in (0.46, 1.52)] + [(tr((-DW, 0.032, 0.99)) @ rot(0.88, 4, "Y"), (1.30, 0.026, 0.085))], m["plk"], d, 0.0015, 10)
        for z in (0.46, 1.52):                                  # straps outside
            bx("bn_strap", (-0.27, -0.0215, z), (0.52, 0.007, 0.036), m["ironk"], d, 0.002)
            for k in range(4):
                lathe("bn_nail", [(0.0, 0.005), (0.006, 0.004), (0.008, 0.0)], m["ironk"], d, (0, 0, 0), n=12).matrix_local = tr((-0.08 - 0.13 * k, -0.025, z)) @ rot(PI / 2, 4, "X")
        D.tube("bn_grip", [V3((-0.735, -0.018, 1.10)), V3((-0.735, -0.060, 1.085)), V3((-0.738, -0.066, 1.00)), V3((-0.735, -0.060, 0.915)), V3((-0.735, -0.018, 0.90))], 0.0125, m["peg_"], d)
        self.lamp = TI.Lantern(m, sc)
        hk = self.hook = H.empty("bn_hook", e, (-0.80, -0.02, 1.80))
        D.tube("bn_hk", [V3((0, 0.02, 0.02)), V3((0, -0.10, 0.03)), V3((0, -0.135, 0.0)), V3((0, -0.120, -0.022)), V3((0, -0.105, -0.010))], 0.006, m["ironk"], hk)
        self.ice = H.empty("bn_ices", e)
        ZI = dict(m, icek=m["icew"])
        import zemheri as ZE
        for s, x in ((-1, X0 - 0.10 - 0.37), (1, X1 + 0.10 + 0.37)):
            for y in np.linspace(-0.5, 3.4, 26):
                ZE.icicles("bn_ici", ZI, self.ice, x - 0.01, x + 0.01, y, wl + 0.05 - 0.30, 1, int(y * 100) + s, 0.42)
        hw = (X1 - X0) / 2 + 0.10
        for q in np.linspace(-0.96, 0.96, 40):                  # and along the front of the roof
            x = q * (hw + 0.34)
            ZE.icicles("bn_ici", ZI, self.ice, (X0 + X1) / 2 + x - 0.01, (X0 + X1) / 2 + x + 0.01, -0.635, wl + 0.05 + self.RISE * (1 - abs(x) / hw) - 0.055, 1, int(q * 200) + 7, 0.24 + 0.20 * (abs(q) > 0.8))
        self._inside(m)
        self.set()

    def _inside(self, m):
        e = self.inner = H.empty("bn_in", self.root)
        rng = random.Random(12)
        cx, cy = self.SX, self.SY = -1.12, 2.62                 # the stove: a heap of field stones round a fire
        me = [D.rock_mesh(rng, m["stones_"], 0.75) for _ in range(5)]
        L = [[] for _ in me]
        for j in range(9):
            z = Z0 + 0.07 + 0.105 * j
            rr = (0.60, 0.60, 0.59, 0.58, 0.56, 0.52, 0.45, 0.34, 0.20)[j]
            for ring in range(1 if j < 6 else 2):
                q = rr - 0.20 * ring
                n = max(3, int(2 * PI * q / 0.205))
                for i in range(n):
                    a = 2 * PI * i / n + 0.35 * j + rng.uniform(-0.08, 0.08)
                    x, y = C(a) * q, S(a) * q
                    if j < 4 and y < 0 and abs(x) < 0.185 - 0.02 * j:      # the mouth of the fire
                        continue
                    L[rng.randrange(5)].append((cx + x, cy + y, z + rng.uniform(-0.015, 0.015), rng.uniform(0.098, 0.122), rng.uniform(0, 6), rng.uniform(-0.4, 0.4)))
        for x in (-0.17, 0.0, 0.17):
            L[0].append((cx + x, cy - 0.555, Z0 + 0.500, 0.145, x * 3, 0.1))
        for q, k in zip(me, L):
            D.merged("bn_stones", q, k).parent = e
        lathe("bn_oven", [(0.42, 0.0), (0.42, 0.55), (0.30, 0.80), (0.0, 0.86)], m["blackin"], e, (cx, cy + 0.10, Z0), n=28)
        lathe("bn_pot", [(0.0, 0.0), (0.13, 0.012), (0.205, 0.08), (0.225, 0.18), (0.218, 0.25), (0.235, 0.262), (0.235, 0.275), (0.210, 0.272), (0.200, 0.18), (0.12, 0.05), (0.0, 0.035)], m["ironk"], e, (cx, cy, Z0 + 0.90), n=48)
        self.water = lathe("bn_potw", [(0.0, 0.0), (0.204, 0.0)], m["icew"], e, (cx, cy, Z0 + 1.105), n=40, cap=False)
        BI.slabs("bn_logs", [(tr((cx + x, cy - 0.40 + y, Z0 + 0.06 + z)) @ rot(a, 4, "Z"), (0.055, 0.40, 0.055)) for x, y, z, a in ((-0.07, 0, 0, 0.2), (0.07, 0.02, 0, -0.25), (0.0, 0.01, 0.055, 0.1))], m["splitw"], e, 0.006, 2)
        for z, y0, y1 in ((0.62, 1.95, 3.35), (1.05, 2.60, 3.40)):      # two benches, one above the other
            n = 5
            BI.slabs("bn_bench", [(tr((0.55, y0 + (y1 - y0) * (k + 0.5) / n, z)), (1.55, (y1 - y0) / n - 0.012, 0.045)) for k in range(n)], m["floork"], e, 0.002, 14)
            for x in (-0.12, 1.22):
                bx("bn_bleg", (x, y0 + 0.06, (z + Z0) / 2), (0.08, 0.08, z - Z0), m["floork"], e, 0.004)
        self.ashes = CN.heap("bn_ash", GT.D.mat("bn_ashm", (0.115, 0.110, 0.108), 1.0, (0.030, 0.028, 0.028), 60, 0.5), e, (cx + 0.02, cy - 0.80, Z0 + 0.012), (0.27, 0.19, 0.06), 3)

    def set(self, on=True, door=1.1, lamp=9.0, t=0.0, snow=True, ice=0.35):
        self.root.location.z = 0 if on else -500
        self.door.rotation_euler = (0, 0, -door)
        M = tr((-0.80, -0.132, 1.800 - 0.330)) @ rot(0.018 * S(1.3 * t), 4, "Y")
        self.lamp.set(M if on and lamp is not None else None, lamp or 0.0, t)
        for o in self.white:
            o.hide_render = not snow
        self.ice.scale = (1, 1, 1)
        for k, o in enumerate(self.ice.children):
            o.hide_render = (k * 0.618) % 1.0 > ice


def edge(door):
    """Where the free edge of the door is."""
    return V3((DW - 0.004 - (2 * DW - 0.012) * C(door), 0.035 + (2 * DW - 0.012) * S(door), 1.0))


# ---------------------------------------------------------------- the yard, in winter and in spring
def pathx(y):
    y = np.asarray(y, float)
    return np.interp(-y, (0, 2.0, 6.0, 10.0, 14.0, 17.5), (0, 0.0, 0.55, 2.1, 3.6, 4.2))


def white(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    d = np.abs(x - pathx(y))
    tro = 1 - np.clip((d - 0.42) / 0.60, 0, 1)
    tro = tro * tro * (3 - 2 * tro) * (y < -0.2) * np.clip((y + 17) / 1.0, 0, 1)
    yard = np.clip(1.25 - np.hypot(x / 2.3, (y + 1.7) / 1.9), 0, 1) * 2.2
    k = np.clip(np.maximum(tro, yard), 0, 1)
    deep = 0.27 + 0.13 * V.nz(x, y, 0.22, 3) + 0.05 * V.nz(x, y, 0.8, 5)
    worn = 0.035 + 0.020 * V.nz(x, y, 3.2, 6) + 0.012 * V.nz(x, y, 8.0, 7)
    bank = 0.10 * np.exp(-(((np.abs(k - 0.35)) / 0.18) ** 2))
    z = deep * (1 - k) + worn * k + bank * (1 - k) + 0.45 * np.clip((np.abs(x) - 9) / 9, 0, 1) ** 2
    return np.where((x > -1.90) & (x < 1.40) & (y > 0.02) & (y < 3.5) | (np.abs(x) < 1.10) & (y > -1.28) & (y < 0.1), -0.25, z)    # not in the house, not through the boards


def green(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    return 0.03 + 0.05 * V.nz(x, y, 0.35, 3) + 0.02 * V.nz(x, y, 1.6, 5) + 0.35 * np.clip((np.abs(x) - 9) / 9, 0, 1) ** 2


def lz(x, y, spring=False):
    z = float((green if spring else white)(x, y)[0])
    return max(z, Z0) if abs(x) < 1.18 and -1.36 < y < 0.05 else z


class Yard:
    """Snow, birches, dark firs, our house with its lit windows; or grass and leaves."""

    def __init__(self, m, rng):
        self.m = m
        e, w, g = self.root, self.w, self.g = H.empty("bn_yard"), H.empty("bn_winter"), H.empty("bn_spring")
        w.parent = g.parent = e
        u_ = lambda u: np.sign(u - 0.5) * np.abs(2 * u - 1) ** 1.7 * 26    # noqa: E731  finer in the middle
        v_ = lambda v: -2.2 + np.sign(v - 0.45) * np.abs((v - 0.45) / 0.55) ** 1.6 * 27    # noqa: E731
        for nm, f, mt, par in (("bn_snowg", white, "snow70", w), ("bn_lawn", green, "lawnp", g)):
            o = V.grid(nm, 300, 330, lambda u, v, f=f: (u_(u), v_(v), f(u_(u), v_(v))), m[mt])
            o.parent = par
        T = [(-3.7, 2.6), (-2.9, -4.4), (3.3, 1.2), (4.6, -4.8), (-5.6, -1.8), (6.4, -1.0), (-4.7, 6.2), (2.4, 6.4), (-7.0, -6.4), (0.3, 8.0), (7.4, 4.6), (-3.4, -13.4), (8.4, -9.4), (-6.8, -11.6), (1.6, -21.5), (-1.0, -20.0)]
        for k, (lv, par) in enumerate(((0, w), (420, g))):
            for q in range(2):
                r = random.Random(30 + q)
                o = W.scatter("bn_birch", BI.birch_mesh(r, dict(m, leaf=m["leafb"] if "leafb" in m else m["leafv"], twig=m["twigv"]), lv), [(x, y, float((white if k == 0 else green)(x, y)[0]) - 0.05, 0.92 + 0.13 * ((i * 7) % 3), i * 1.9) for i, (x, y) in enumerate(T) if i % 2 == q])
                o.parent = par
        r = random.Random(8)
        F = []
        while len(F) < 150:
            a, d = r.uniform(0, 2 * PI), r.uniform(10.5, 25)
            x, y = d * C(a) * 1.0, -2 + d * S(a)
            if y < -9 and -4.5 < x < 11 or abs(x) > 24 or y < -27 or y > 23:
                continue
            F.append((x, y, float(white(x, y)[0]) - 0.1, r.uniform(0.75, 1.25), r.uniform(0, 6)))
        for q in range(2):
            W.scatter("bn_firs", GT.fir_mesh(m["firs"], 3 + q, 8.5), F[q::2]).parent = e
        h = self.home = H.empty("bn_home", e, (HX_, HY_, 0))    # our house looks this way
        h.rotation_euler = (0, 0, PI - 0.12)
        hw, hd = 2.6, 4.6
        holes = [(hw + x - 0.34, hw + x + 0.34, 1.0, 1.95) for x in (-1.6, 0.0, 1.6)]
        courses("bn_hf", (-hw, 0), (hw, 0), 12, m["lognx"], m["endn"], m["mossn"], h, holes, seed=203)
        courses("bn_hs", (-hw, 0), (-hw, hd), 12, m["logny"], m["endn"], m["mossn"], h, z0=0.111, seed=233)
        courses("bn_hs", (hw, 0), (hw, hd), 12, m["logny"], m["endn"], m["mossn"], h, z0=0.111, seed=263)
        gabled(h, m, -hw - 0.1, hw + 0.1, 0, hd, 12 * HO.PITCH + 0.05, 1.9, m["lognx"], 15, thick=0.30)
        for x in (-1.6, 0.0, 1.6):
            bx("bn_glow", (x, 0.03, 1.46), (0.66, 0.01, 0.92), m["winy"], h, 0.0)
            bx("bn_bar", (x, -0.02, 1.46), (0.045, 0.04, 0.92), m["carved"], h, 0.004), bx("bn_bar", (x, -0.024, 1.60), (0.66, 0.04, 0.045), m["carved"], h, 0.004)
            for s in (-1, 1):
                bx("bn_trim", (x + s * 0.39, -0.12, 1.46), (0.13, 0.05, 1.10), m["carved"], h, 0.006)
            bx("bn_trim", (x, -0.125, 2.07), (1.06, 0.06, 0.20), m["carved"], h, 0.01), bx("bn_trim", (x, -0.125, 0.90), (0.98, 0.07, 0.10), m["carved"], h, 0.01)
        self.glow = H.empty("bn_hg", h, (0, -1.0, 1.4))
        # grass near the washing line
        r = np.random.default_rng(5)
        q = r.normal(size=(9000, 2)) * (2.6, 2.3) + (LX_ + 0.3, LY_ + 0.4)
        zz = green(q[:, 0], q[:, 1])
        for k in range(2):
            W.scatter("bn_tuft", D.tuft(random.Random(k), m["grassp"], 9, 0.17, 0.5), [(float(a), float(b), float(c) - 0.01, float(s), float(o)) for (a, b), c, s, o in zip(q[k::2], zz[k::2], r.uniform(0.6, 1.4, 4500), r.uniform(0, 6, 4500))]).parent = g
        L = []
        for a, b in r.normal(size=(110, 2)) * (2.2, 1.9) + (LX_, LY_):
            L.append((float(a), float(b), float(green(a, b)[0]) + 0.13, float(r.uniform(0.8, 1.2)), float(r.uniform(0, 6))))
        o = lathe("bn_dandt", [(0.0, 0.010), (0.012, 0.009), (0.020, 0.002), (0.012, -0.004), (0.0, -0.005)], m["dand"], None, (0, 0, 0), n=14)
        W.scatter("bn_dandy", o.data, L).parent = g
        bpy.data.objects.remove(o)
        self.set()

    def set(self, on=True, spring=False, home=True):
        self.root.location.z = 0 if on else -600
        self.w.location.z, self.g.location.z = (-700, 0) if spring else (0, -700)
        self.home.location.z = 0 if home else -700


class Stack:
    """Split birch, stacked against two posts. set(k): how much of it is left."""
    X, Y, NX, NZ = -3.95, -0.45, 21, 12

    def __init__(self, m):
        r = random.Random(21)
        e = self.root = H.empty("bn_stack", None, (0, 0, 0))
        vs, fs, mi, own = [], [], [], []
        n = 0
        for j in range(self.NZ):
            for i in range(self.NX):
                x = self.X + 0.055 + 0.112 * i + (0.056 if j % 2 else 0) + r.uniform(-0.008, 0.008)
                z = 0.16 + 0.058 + 0.107 * j + r.uniform(-0.006, 0.006)
                a0, q = r.uniform(0, 6), r.uniform(0.056, 0.064)
                kind = r.random()
                if kind < 0.45:                                 # a wedge
                    P = [(0, -0.6 * q)] + [(C(b) * q * 1.15, S(b) * q * 1.15 - 0.2 * q) for b in np.linspace(0.45, 2.7, 7)]
                elif kind < 0.75:                               # a half
                    P = [(C(b) * q * 1.05, S(b) * q * 1.05 - 0.35 * q) for b in np.linspace(0, PI, 9)]
                else:
                    P = [(C(b) * q * 0.86, S(b) * q * 0.86) for b in np.linspace(0, 2 * PI, 13)[:-1]]
                L, y = r.uniform(0.36, 0.41), self.Y + r.uniform(-0.02, 0.02)
                k = len(P)
                base = len(vs)
                for yy in (y, y + L):
                    vs += [(x + C(a0) * p[0] - S(a0) * p[1], yy, z + S(a0) * p[0] + C(a0) * p[1]) for p in P]
                fs += [tuple(base + q_ for q_ in range(k)), tuple(base + k + q_ for q_ in range(k))[::-1]] + [(base + q_, base + k + q_, base + k + (q_ + 1) % k, base + (q_ + 1) % k) for q_ in range(k)]
                flat = 0 if kind > 0.75 else 1 if kind > 0.45 else 2
                mi += [1, 1] + [0 if (flat == 1 and q_ == k - 1) or (flat == 2 and q_ in (0, k - 1)) else 2 for q_ in range(k)]
                own += [n] * (2 * k)
                n += 1
        self.n, self.v, self.own = n, np.array(vs), np.array(own)
        o = self.o = E.solid("bn_wood", vs, fs, m["splitw"], e, False)
        o.data.materials.append(m["splite"]), o.data.materials.append(m["barkw"])
        o.data.polygons.foreach_set("material_index", np.array(mi, np.int32))
        # taken from the top, a little ahead at the right
        r2 = np.random.default_rng(2)
        order = np.array([(j + 0.9 * (1 - i / self.NX) + 0.35 * r2.random()) for j in range(self.NZ) for i in range(self.NX)])
        self.rank = np.argsort(np.argsort(order)) / n
        W_ = 0.112 * self.NX + 0.10
        for x in (self.X - 0.07, self.X + W_ + 0.02):
            bx("bn_post", (x, self.Y + 0.20, 0.90), (0.11, 0.11, 1.90), m["plk"], e, 0.008)
        BI.slabs("bn_shed", [(tr((self.X + W_ / 2 - 0.02, self.Y + 0.18, 1.90)) @ rot(-0.16, 4, "X"), (W_ + 0.55, 1.00, 0.045))], m["plk"], e, 0.004, 3)
        rows = []
        for j in range(26):                                     # snow on its little roof
            u = j / 25
            x = self.X + W_ / 2 - 0.02 + (W_ + 0.62) * (u - 0.5)
            h = 0.20 * (1 - abs(2 * u - 1) ** 7) ** 0.5
            rows.append([(x, self.Y + 0.18 + 0.54 * C(a) * 1.0, 1.925 - 0.16 * 0.54 * C(a) * -1 * -1 + h * max(0, S(a)) ** 0.6 * (1 + 0.2 * noise.noise((x * 2, C(a) * 2, 3)))) for a in np.linspace(0, PI, 16)] + [(x, self.Y + 0.18 + 0.54 * q, 1.915 - 0.16 * 0.54 * q) for q in np.linspace(-1, 1, 8)])
        self.cap = D.loft("bn_shedsnow", rows, m["snow70"], e)
        bx("bn_rail", (self.X + W_ / 2 - 0.02, self.Y + 0.05, 0.12), (W_ + 0.1, 0.07, 0.07), m["plk"], e, 0.004), bx("bn_rail", (self.X + W_ / 2 - 0.02, self.Y + 0.33, 0.12), (W_ + 0.1, 0.07, 0.07), m["plk"], e, 0.004)
        self.k = None
        self.set(1.0)

    def set(self, k=1.0, on=True, snow=True):
        self.root.location.z = 0 if on else -500
        self.cap.hide_render = not snow
        if k == self.k:
            return
        self.k = k
        v = self.v.copy()
        v[(self.rank >= k)[self.own]] = (self.X, self.Y + 0.2, -3.0)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- small things
def pail(m, name="bn_pail"):
    """A wooden bucket, 26 cm high. Base at the origin. .water, .ice"""
    e = H.empty(name)
    n = 14
    for k in range(n):
        a = 2 * PI * k / n
        rows = [[(C(a + q) * r, S(a + q) * r, z) for q, r in ((-0.98 * PI / n, ro), (0.98 * PI / n, ro), (0.98 * PI / n, ro - 0.012), (-0.98 * PI / n, ro - 0.012))] for z, ro in ((0.0, 0.122), (0.255 + (0.0), 0.146))]
        D.loft(name + "_st", rows, m["bucket"], e)
    for z, r in ((0.045, 0.1275), (0.205, 0.1425)):
        lathe(name + "_hoop", [(r + 0.001, z), (r + 0.0035, z + 0.002), (r + 0.0045, z + 0.020), (r + 0.002, z + 0.022)], m["ironk"], e, n=48, cap=False)
    lathe(name + "_bot", [(0.0, 0.012), (0.118, 0.012)], m["bucket"], e, n=30, cap=False)
    D.tube(name + "_bail", [V3((-0.146, 0, 0.235)), V3((-0.120, 0.05, 0.30)), V3((0, 0.085, 0.345)), V3((0.120, 0.05, 0.30)), V3((0.146, 0, 0.235))], 0.0045, m["ironk"], e)
    w = lathe(name + "_water", [(0.0, 0.0), (0.131, 0.0)], m["wetd"], e, (0, 0, 0.215), n=40, cap=False)
    i = lathe(name + "_ice", [(0.0, 0.012), (0.09, 0.010), (0.131, 0.0)], m["icew"], e, (0, 0, 0.215), n=40, cap=False)
    i.hide_render = True
    return e, w, i


def venik(m, name="bn_ven", seed=3, leaves=520):
    """A bath broom of birch twigs with their dry leaves. The tied end at the origin, the twigs along +Z, 52 cm."""
    r = np.random.default_rng(seed)
    e = H.empty(name)
    L = []
    for _ in range(64):
        a, q = r.uniform(0, 2 * PI), 0.020 * r.random() ** 0.5
        a2, sp = a + r.normal() * 0.4, r.uniform(0.03, 0.125)
        z = np.linspace(-0.10, r.uniform(0.36, 0.52), 9)
        u = np.clip(z / 0.5, 0, 1)
        L.append([V3((C(a) * q * (1 - uu) + C(a2) * sp * uu ** 1.3, (S(a) * q * (1 - uu) + S(a2) * sp * uu ** 1.3) * 0.55, zz)) for zz, uu in zip(z, u)])
    E.tubes(name + "_tw", [[tuple(p) for p in q] for q in L], 0.0019, m["twigv"], e)
    vs, fs = [], []
    for _ in range(leaves):
        q = L[r.integers(len(L))]
        p = q[r.integers(4, 9)] + V3(r.normal(size=3) * 0.006)
        d = V3(r.normal(size=3) * (1, 0.6, 1) + np.array((0, 0, 1.3))).normalized()
        s = d.cross(V3(r.normal(size=3))).normalized()
        ln, w = r.uniform(0.030, 0.050), r.uniform(0.011, 0.018)
        n = d.cross(s) * r.uniform(-0.008, 0.008)
        b = len(vs)
        vs += [tuple(p), tuple(p + d * ln * 0.45 + s * w + n), tuple(p + d * ln), tuple(p + d * ln * 0.45 - s * w + n)]
        fs.append((b, b + 1, b + 2, b + 3))
    E.solid(name + "_lv", vs, fs, m["leafv"], e, True)
    for z in (-0.045, 0.030):
        lathe(name + "_tie", [(0.0225, z), (0.0245, z + 0.003), (0.0245, z + 0.015), (0.0225, z + 0.018)], m["rope70"], e, n=24, cap=False)
    return e


def thread(h, m, z=-0.030, col="redt", loops=3):
    """A woollen thread tied round the wrist of a hand (bengal.Hand)."""
    v = np.empty(len(h.me.vertices) * 3, np.float32)
    h.me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    out = []
    for q in range(loops):
        zz = z + 0.0036 * q
        w = v[np.abs(v[:, 2] - zz) < 0.008]
        c = (w[:, :2].max(0) + w[:, :2].min(0)) / 2
        L = []
        for i in range(44):
            a = 2 * PI * i / 44
            d = np.array((C(a), S(a)))
            L.append((*(c + d * float(((w[:, :2] - c) @ d).max() + 0.0013)), zz + 0.0014 * S(2 * a + q)))
        out.append(L + L[:2])
    L = out[0]
    p = V3(max(out[1], key=lambda q: -q[1] * 0 + q[0] * h.s * -0.3 + q[1]))      # the knot sits on the back of the wrist
    for dx, dz in ((0.008, -0.016), (-0.006, -0.020)):
        out.append([tuple(p), tuple(p + V3((dx * 0.6, 0.0035, dz * 0.35))), tuple(p + V3((dx, 0.0030, dz)))])
    o = E.tubes(h.root.name + "_thr", out, 0.0013, m[col], h.root)
    k = lathe(h.root.name + "_knot", [(0.0, -0.0028), (0.0026, -0.0014), (0.0030, 0.0), (0.0026, 0.0014), (0.0, 0.0028)], m[col], h.root, tuple(p), n=12)
    return [o, k]


# ---------------------------------------------------------------- the hand in the dark
class Lapa(BY.Paw):
    """A big old hand, grey as wet wood, the palm black with soot, long ash-coloured hair up the arm. set(curl, thumb); bend(M, shoulder, hint): the arm comes from there."""
    NA_, NS_ = 26, 40

    def __init__(self, name, m, s=-1, size=1.34, long=1.16):
        self.claws = None
        B.Hand.__init__(self, name, m["lapa"], m["lapn"], s=s, size=size, long=long, thin=1.12, knob=0.36, arm=0.07)
        self.k = size
        n, rows = 10, 9
        self.cn, self.cr = n, rows
        F_ = []
        for q in range(5):
            b = q * n * rows
            F_ += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(rows - 1) for i in range(n)]
        self.claws = E.solid(name + "_claw", np.zeros((5 * n * rows, 3)), F_, m["lapn"], self.root)
        self.last = None
        self.set((0.15, 0.15, 0.15, 0.15), 0.15)
        r = np.random.default_rng(6 if s > 0 else 7)
        # short hair on the back of the hand
        N = 2600
        z, x = r.uniform(-0.05, 0.095, N) * size, r.uniform(-0.040, 0.040, N) * size
        v = np.empty(len(self.me.vertices) * 3, np.float32)
        self.me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        up = v[v[:, 1] > 0]
        P = []
        for a, b in zip(x, z):
            d = np.hypot(up[:, 0] - a, up[:, 2] - b)
            i = int(d.argmin())
            if d[i] < 0.006:
                P.append(up[i])
        P = np.array(P, float)
        N = len(P)
        L = np.interp(P[:, 2] / size, (-0.05, 0.02, 0.095), (0.050, 0.030, 0.012)) * r.uniform(0.6, 1.2, N)
        d = np.stack([P[:, 0] * 5 + r.normal(size=N) * 0.18, 0.34 + 0 * L, 0.85 + 0 * L], 1) + r.normal(size=(N, 3)) * 0.10
        self._hair(name + "_fur", P, d, L, m["peltg"], self.root)
        # the arm: a tube and its long hair, both follow the bend
        ka, ks = self.NA_, self.NS_
        self.arm_o = E.solid(name + "_armt", np.zeros((ka * ks, 3)), [(j * ka + i, j * ka + (i + 1) % ka, (j + 1) * ka + (i + 1) % ka, (j + 1) * ka + i) for j in range(ks - 1) for i in range(ka)], m["peltg"], None)
        N = self.nh = 15000
        self.hu, self.ha = r.uniform(0.0, 1.0, N) ** 0.9, r.uniform(0, 2 * PI, N)
        self.hl = np.interp(self.hu, (0, 0.5, 0.88, 1.0), (0.150, 0.125, 0.085, 0.045)) * r.uniform(0.55, 1.2, N)
        cl = np.stack([WF._noise(np.stack([np.cos(self.ha), np.sin(self.ha), self.hu * 9], 1), 1.9, k) for k in (1, 2)], 1)
        self.hj = cl * 0.55 + r.normal(size=(N, 2)) * 0.12
        i = np.arange(N)
        fs = np.stack([i, i + N, i + 3 * N, i + 2 * N], 1).tolist() + np.stack([i + 2 * N, i + 3 * N, i + 4 * N], 1).tolist()
        self.arm_h = E.solid(name + "_armh", np.zeros((5 * N, 3)), fs, m["peltg"], None, False)
        self.bend()

    @staticmethod
    def _hair(name, P, d, L, m, par):
        d = d / np.linalg.norm(d, axis=1)[:, None]
        N = len(P)
        nr = np.array((0, 1.0, 0))[None]
        sd = np.cross(d, nr)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        w = (0.0009 + 0.006 * L)[:, None] * sd
        mid, tip = P + d * (0.5 * L)[:, None], P + d * L[:, None] - nr * (0.16 * L)[:, None]
        i = np.arange(N)
        fs = np.stack([i, i + N, i + 3 * N, i + 2 * N], 1).tolist() + np.stack([i + 2 * N, i + 3 * N, i + 4 * N], 1).tolist()
        return E.solid(name, np.concatenate([P - w, P + w, mid - 0.7 * w, mid + 0.7 * w, tip]), fs, m, par, False)

    def bend(self, M=None, sh=None, hint=(0.0, 0.3, -1.0), L=0.40, sway=0.0):
        """M: the hand's matrix; sh: where the arm comes from; None hides it all."""
        for o in (self.arm_o, self.arm_h):
            o.hide_render = o.hide_viewport = M is None
        if M is None:
            return self.place()
        self.place(M)
        wr, sh = M @ V3((0, 0, -0.050 * self.k)), V3(sh)
        d = wr - sh
        q = V3(hint) - d * (V3(hint).dot(d) / d.length_squared)
        el = sh + d * 0.5 + q.normalized() * math.sqrt(max(0.0009, L * L - d.length_squared / 4))
        f = D.bez([sh, sh.lerp(el, 0.6), el, el.lerp(wr, 0.5), M @ V3((0, 0, -0.14 * self.k)), wr], self.NS_ - 1)
        F, sd, bi = np.array([tuple(p) for p in f]), [], []
        side = None
        for j in range(len(f)):
            t = (f[min(j + 1, len(f) - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3((0, 0, 1)) - t * t.z).normalized()
            sd.append(tuple(side)), bi.append(tuple(t.cross(side)))
        sd, bi = np.array(sd), np.array(bi)
        tg = np.gradient(F, axis=0)
        tg /= np.linalg.norm(tg, axis=1)[:, None]
        u = np.linspace(0, 1, len(f))
        rad = np.interp(u, (0, 0.45, 0.85, 1.0), (0.066, 0.056, 0.041, 0.030)) * self.k / 1.34
        a = 2 * PI * np.arange(self.NA_) / self.NA_
        self.arm_o.data.vertices.foreach_set("co", (F[:, None] + rad[:, None, None] * (np.cos(a)[None, :, None] * sd[:, None] + np.sin(a)[None, :, None] * bi[:, None])).astype(np.float32).ravel())
        self.arm_o.data.update()
        at = lambda X: np.stack([np.interp(self.hu, u, X[:, c]) for c in range(3)], 1)    # noqa: E731
        s_, b_, t_ = at(sd), at(bi), at(tg)
        nr = np.cos(self.ha)[:, None] * s_ + np.sin(self.ha)[:, None] * b_
        P = at(F) + nr * (np.interp(self.hu, u, rad) - 0.002)[:, None]
        d = t_ * 0.85 + nr * 0.50 + np.cross(t_, nr) * self.hj[:, :1] + nr * 0.3 * self.hj[:, 1:] + np.array((0, 0, -0.45 + 0.05 * sway))
        d /= np.linalg.norm(d, axis=1)[:, None]
        q = np.cross(d, nr)
        q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9
        w, l_ = (0.0011 + 0.012 * self.hl)[:, None] * q, self.hl[:, None]
        mid, tip = P + d * 0.5 * l_ + nr * 0.05 * l_, P + d * l_ + np.array((0, 0, -0.22)) * l_
        self.arm_h.data.vertices.foreach_set("co", np.concatenate([P - w, P + w, mid - 0.7 * w, mid + 0.7 * w, tip]).astype(np.float32).ravel())
        self.arm_h.data.update()

    def objs(self):
        return [o for o in fam(self.root) if o.type == "MESH"] + [self.arm_o, self.arm_h]

    def gone(self):
        self.bend()


# ---------------------------------------------------------------- the family
def strip(name, _, js, rows, m, par, rep):
    """A woven band round a garment, a hair's breadth above it. js: the garment's rows it covers; rep: how often the pattern goes round."""
    n, V_, Q_ = len(rows[0]), [], []
    for c, j in enumerate(js):
        for i in range(n + 1):
            x, y, z = rows[j][i % n]
            q = 1 + 0.0028 / max(0.02, math.hypot(x, y))
            V_.append((x * q, y * q, z)), Q_.append((rep * i / n, c / (len(js) - 1)))
    o = E.solid(name, V_, [(c * (n + 1) + i, c * (n + 1) + i + 1, (c + 1) * (n + 1) + i + 1, (c + 1) * (n + 1) + i) for c in range(len(js) - 1) for i in range(n)], m, par)
    L = o.data.uv_layers.new(name="uv")
    idx = np.empty(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", idx)
    L.data.foreach_set("uv", np.array(Q_)[idx].astype(np.float32).ravel())
    return o


def bandmat(name="bn_band"):
    """Blue diamonds in cross-stitch, nothing between them."""
    m = D.mat(name, (0.1, 0.1, 0.1), 0.9)
    nt = m.node_tree
    p, uv, im = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(BS.HOR / f"{PIC}band.png"), check_existing=True)
    im.image.alpha_mode = "CHANNEL_PACKED"
    ln = nt.links.new
    ln(uv.outputs[0], im.inputs[0]), ln(im.outputs["Color"], p.inputs["Base Color"]), ln(im.outputs["Alpha"], p.inputs["Alpha"])
    return m


def cuffs(p, name, arms, m, r=0.0475, z=-0.176, h=0.030):
    """The same band round the sleeves. arms: the forearm empties."""
    for e in arms:
        rows = [[(C(a) * r * k_, S(a) * r * k_, zz) for a in [2 * PI * i / 40 for i in range(40)]] for zz, k_ in ((z, 1.03), (z - h / 2, 1.0), (z - h, 0.97))]
        strip(name + "_cuffb", 0, (0, 1, 2), rows, m["band_"], e, 1.5)


def gown(name, par, m_, tab, belt, sash, fold=0.012, n=132, band=0.0, band_=None, edge_=None):
    """A shirt worn over the trousers. tab: (z, half width, half depth); belt: its height."""
    f = lambda z, c: float(np.interp(z, [q[0] for q in tab], [q[c] for q in tab]))    # noqa: E731
    rows = []
    zs = np.concatenate([np.linspace(tab[0][0], belt - 0.03, 26), np.linspace(belt - 0.02, belt + 0.02, 6), np.linspace(belt + 0.03, tab[-1][0], 40)])
    for z in zs:
        tight = math.exp(-((z - belt) / 0.035) ** 2)
        low = max(0.0, (belt - z) / (belt - tab[0][0]))
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            ca, sa = (math.copysign(abs(q) ** 0.88, q) for q in (C(a), S(a)))
            over = math.exp(-((z - belt - 0.045) / 0.032) ** 2)        # it hangs over the sash a little
            pull = math.exp(-((z - belt - 0.05) / 0.11) ** 2)
            q = S(9 * a + 1.6 * S(3 * a) + 1.2 * noise.noise((C(a) * 2, S(a) * 2, z * 2)))
            g = fold * low ** 0.7 * 1.5 * (q - 0.35 * q * q) + 0.0055 * pull * S(13 * a + 2.6 * noise.noise((C(a) * 2.2, S(a) * 2.2, z * 3.1))) * (z > belt)
            g += 0.0065 * noise.noise((C(a) * 2.5, S(a) * 2.5, z * 6)) + 0.0045 * noise.noise((C(a) * 5.5 + 4, S(a) * 5.5, z * 15)) * (1 - low) + 0.011 * over + 0.004 * tight * S(19 * a)
            k = 1 - 0.085 * tight
            row.append((ca * (f(z, 1) * k + g), 0.003 + sa * (f(z, 2) * k + g), z))
        rows.append(row)
    o = D.loft(name + "_gown", rows, m_, par)
    w, d = f(belt, 1) * 0.915 + 0.010, f(belt, 2) * 0.915 + 0.010
    ring = lambda q, z: [(math.copysign(abs(C(a)) ** 0.88, C(a)) * (w + q), 0.003 + math.copysign(abs(S(a)) ** 0.88, S(a)) * (d + q), z) for a in [2 * PI * i / 80 for i in range(80)]]    # noqa: E731
    D.loft(name + "_sash", [ring(-0.004, belt - 0.020), ring(0.004, belt - 0.017), ring(0.005, belt + 0.017), ring(-0.004, belt + 0.020)], sash, par, cap=False)
    if band:                                                    # cross-stitch along the hem, and a slit with buttons beside the throat
        zb, hb = tab[0][0] + 0.022, band
        strip(name + "_hem", [[rows[0][i][c] for c in (0, 1)] for i in range(n)], [min(range(len(zs)), key=lambda j: abs(zs[j] - z)) for z in (zb, zb + hb / 3, zb + 2 * hb / 3, zb + hb)], rows, band_, par, 5)
        y_ = lambda z: -f(z, 2) - 0.0095    # noqa: E731
        z1 = tab[-1][0] - 0.012
        L = np.linspace(z1, z1 - 0.205, 14)
        E.solid(name + "_slit", [(0.046 + sx * 0.0115, y_(z) * (1 - 0.10 * (z > z1 - 0.03)) - 0.001 + 0.0006 * sx, z) for z in L for sx in (-1, 1)], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(13)], edge_, par)
        for z in (z1 - 0.022, z1 - 0.088, z1 - 0.154):
            lathe(name + "_btn", [(0.0, 0.0050), (0.0042, 0.0038), (0.0055, 0.0), (0.0, 0.0)], sash, par, (0, 0, 0), n=14).matrix_local = tr((0.046, y_(z) - 0.001, z)) @ rot(PI / 2, 4, "X")
    for k, x in enumerate((-0.012, 0.010)):                     # its two ends hang down at the left hip
        GT.GO._strip(name + "_sash", [(w * 0.62 + x + 0.012 * q, -d * 0.80 - 0.012 - 0.004 * q, belt - 0.005 - (0.13 + 0.03 * k) * q) for q in np.linspace(0, 1, 6)], [(0.010, 0, 0)] * 6, sash, par)
    return o


KID = ((0.560, 0.228, 0.188), (0.700, 0.208, 0.168), (0.900, 0.186, 0.150), (1.050, 0.186, 0.150), (1.150, 0.186, 0.142), (1.215, 0.180, 0.126), (1.256, 0.156, 0.106), (1.284, 0.108, 0.086), (1.305, 0.078, 0.074))
MAN = ((0.600, 0.226, 0.176), (0.760, 0.208, 0.160), (0.930, 0.190, 0.148), (1.080, 0.198, 0.152), (1.170, 0.206, 0.148), (1.225, 0.198, 0.132), (1.258, 0.170, 0.112), (1.284, 0.114, 0.092), (1.304, 0.084, 0.082))


def braids(name, mt, tie, par, many=74, seed=4):
    """Two real plaits, three strands of hair each, over the shoulders and down the front of a shirt. par: the head."""
    r = np.random.default_rng(seed)
    k = 60
    u = np.linspace(0, 1, k)
    L = []
    for sd in (-1, 1):
        K_ = np.array([(0.074, 0.044, -0.020), (0.092, 0.014, -0.058), (0.094, -0.058, -0.096), (0.094, -0.110, -0.165), (0.094, -0.130, -0.270), (0.094, -0.133, -0.395)]) * (sd, 1, 1)
        c = np.stack([np.interp(u, (0, 0.13, 0.34, 0.55, 0.74, 1.0), K_[:, c_]) for c_ in range(3)], 1)
        for _ in range(8):
            c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
        th, g = 2 * PI * 4.6 * u, np.interp(u, (0, 0.10, 0.80, 0.86, 0.885, 0.93, 1.0), (0.9, 1.0, 0.76, 0.62, 0.34, 0.95, 0.40))
        for j in range(3):
            x, y = 0.0118 * np.sin(th + 2 * PI * j / 3), 0.0070 * np.sin(2 * (th + 2 * PI * j / 3))
            f, w = r.uniform(0, 2 * PI, many), 0.0076 * np.sqrt(r.uniform(0.30, 1.0, many))
            L.append(c[None] + np.stack([(x + w[:, None] * np.cos(f)[:, None]) * g, (y + w[:, None] * np.sin(f)[:, None]) * g, 0 * g + 0.5 * w[:, None] * np.sin(2 * f)[:, None]], 2))
        z = float(np.interp(0.885, u, c[:, 2]))
        x, y = (float(np.interp(0.885, u, c[:, q])) for q in (0, 1))
        D.loft(name + "_bow", [[(x + C(a) * q, y + S(a) * q, z + dz) for a in [2 * PI * i / 20 for i in range(20)]] for dz, q in ((-0.008, 0.0072), (-0.007, 0.0092), (0.007, 0.0092), (0.008, 0.0072))], tie, par, cap=False)
        for s in (-1, 1):                                       # a small bow
            GT.GO._strip(name + "_bow", [(x + s * 0.024 * S(PI * q) ** 0.7 * (1 if q < 0.5 else 1), y - 0.011 - 0.007 * S(2 * PI * q), z + 0.010 * S(2 * PI * q) + 0.003) for q in np.linspace(0, 1, 12)], [(0, 0.001, 0.0062)] * 12, tie, par, 0.0012)
            GT.GO._strip(name + "_bow", [(x + s * 0.012 * q, y - 0.012 - 0.002 * q, z - 0.040 * q) for q in np.linspace(0, 1, 5)], [(0.0055, 0, 0.001)] * 5, tie, par, 0.0012)
    P = np.concatenate(L)
    w = np.interp(u, (0, 1), (0.0019, 0.0010))
    return E.ribbons(name + "_braid", P, w, mt, par)


def coated(p, m, on, key="sheep_"):
    """In the cold: the same clothes in dark felt. p: one of the family."""
    if getattr(p, "felt", False) == on:
        return
    p.felt = on
    for o in p.objs():
        for q in o.material_slots:
            if q.material and (on and q.material.name.startswith(("bn_lin", "bn_dadlin", "bn_sislin")) or not on and q.material.name == m[key].name):
                was = o.get("was") if not on else None
                if on:
                    o["was"] = q.material.name
                    q.material = m[key]
                elif was:
                    q.material = bpy.data.materials[was]
        if "_hem" in o.name or "_slit" in o.name or "_cuffb" in o.name or "_btn" in o.name:
            o.hide_render = on


def kin(m, name, k, hair, style, cloth, belt=0.925, bare=False):
    """One of the children, in a linen shirt with a sash, dark trousers, felt boots. Same calls as mere.Sam. bare: no boots."""
    real = HA.KidHead
    HA.KidHead = lambda nm, mm, par, *_: VAN.Head(nm, dict(mm, sky=m["kidskin"], **{hair: m[hair]}), par, hair, style, "biris", curls=style == "boy")
    try:
        p = ME.Sam(dict(m, hood2=m["lin"], bskin=m["kidskin"], sky=m["kidskin"], q_nail=m["nnail"], q_snk=m["valen"], q_sole=m["valen"], q_jean=m["trs"]), name, k)
    finally:
        HA.KidHead = real
    for o in fam(p.g.root):
        if o.name.startswith(("h_string", "h_cord", "h_knot", "h_hoodie", "h_pocket", "h_hoodneck")):
            bpy.data.objects.remove(o)
    for o in fam(p.h.root):                                     # the plaits lie on the shirt, not in it
        if o.name.startswith(name) and "_plait" in o.name:
            o.data.splines.clear()
        elif o.name.startswith(name) and "_tie" in o.name:
            o.data.clear_geometry()
    if style == "girl":
        braids(name, m[hair], m["edge_"], p.h.head)
    p.hd.hide_render = True
    p.hd.data.materials[0] = m["lin"]
    r = p.g.root
    p.gown = gown(name, r, cloth, KID, belt, m["sash_"], band=0.046, band_=m["band_"], edge_=m["edge_"])
    cuffs(p, name, [e for a in p.g.arms for e in a if "fore" in e.name] or [a[1] for a in p.g.arms], m)
    for s in (-1, 1):
        D.loft(name + "_shp", [[(s * 0.140 + 0.064 * S(PI * j / 12) * C(a), 0.004 + 0.064 * S(PI * j / 12) * S(a), p.g.zs - 0.050 - 0.060 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["lin"], r)
    D.loft(name + "_band", [[(C(a) * q, 0.004 + S(a) * q * 0.98, z) for a in [2 * PI * i / 48 for i in range(48)]] for q, z in ((0.074, 1.285), (0.082, 1.298), (0.076, 1.322), (0.072, 1.338), (0.066, 1.338), (0.066, 1.300))], m["lin"], r, cap=False)
    for lg, s in zip(p.g.legs, (-1, 1)):                        # felt boots up to the knee
        if bare:
            for o in list(fam(lg)):
                if o.name.startswith(("h_snk",)):
                    bpy.data.objects.remove(o)
                elif o.name.startswith("h_jean"):
                    for v in o.data.vertices:
                        v.co.z = -0.50 + (v.co.z + 0.65) * (0.56 / 0.71)
            f = B.foot(lg, s, m["kidskin"], m["nnail"])
            f = f if hasattr(f, "location") else next(o for o in fam(lg) if o.name.startswith("w_foot"))
            while f.parent is not lg and f.parent:
                f = f.parent
            f.location = (s * 0.082, 0.010, -0.700)
        else:
            q = lambda z, w, d, y: [(s * 0.082 + C(a) * w, y + S(a) * d, z - 0.70) for a in [2 * PI * i / 30 for i in range(30)]]    # noqa: E731
            D.loft(name + "_valen", [q(0.030, 0.052, 0.068, 0.012), q(0.070, 0.062, 0.076, 0.010), q(0.110, 0.064, 0.074, 0.010), q(0.200, 0.066, 0.070, 0.010), q(0.330, 0.074, 0.078, 0.010), q(0.345, 0.076, 0.080, 0.010), q(0.346, 0.068, 0.072, 0.010), q(0.300, 0.060, 0.064, 0.010)], m["valen"], lg, cap=False)
    p.objs = lambda: [o for q in (p.g.root, p.g.head, p.neck, p.h.root, *[h.root for h in p.g.hands], *[e for a in p.g.arms for e in a], *p.g.legs) for o in fam(q) if o.type != "EMPTY"]
    p.eye_ = lambda: p.h.head.matrix_world @ V3((0, -0.085, 0.007))
    return p


class DadHead(VD.HeadD):
    """The short beard, and hair that falls over the forehead."""

    def _hair(self, r, m, grey):
        self.hairmat = m
        GT.GO.NaHead._hair(self, r, m, grey)


class Dad(BT.Homem):
    """Tall, a brown beard, a linen shirt."""

    def __init__(self, m, cloth):
        was, BT.Cabeca = BT.Cabeca, DadHead
        try:
            super().__init__(dict(m, leath=m["valen"], menail=m["nnail"], straw_=m["inkk"], bhair=m["hdad"]), "dad", 1.07, (0.500, 0.312, 0.222), "lin", "trs", "hdad", "deacon", (((0.055, -0.045, -0.055), (0.003, -0.001, 0.0), 0.026),), seed=24)
        finally:
            BT.Cabeca = was
        g = self.g
        for o in list(fam(g.root)):
            if o.name.startswith(("l_coat", "l_button", "l_pocket", "l_collar", "dad_sh")):
                bpy.data.objects.remove(o)
        for o in list(self.hat.children_recursive):
            bpy.data.objects.remove(o)
        self.gown = gown("dad", g.root, cloth, MAN, 0.935, m["sash_"], band=0.050, band_=m["band_"], edge_=m["edge_"])
        cuffs(self, "dad", [a[1] for a in g.arms], m, 0.049, -0.180)
        for s in (-1, 1):
            D.loft("dad_shp", [[(s * 0.158 + 0.064 * S(PI * j / 12) * C(a), 0.004 + 0.066 * S(PI * j / 12) * S(a), g.zs - 0.052 - 0.062 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["lin"], g.root)
        D.loft("dad_band", [[(C(a) * q, 0.006 + S(a) * q * 0.98, z) for a in [2 * PI * i / 48 for i in range(48)]] for q, z in ((0.080, 1.270), (0.092, 1.290), (0.086, 1.316), (0.080, 1.334), (0.072, 1.334), (0.070, 1.290))], m["lin"], g.root, cap=False)
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]

    def pose(self, M, face=None, **kw):
        super().pose(M, face, None, **kw)
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.18


class Mom(VD.Mor):
    """Chestnut hair to the collar, a linen blouse, a long dark skirt."""

    def __init__(self, m):
        was, VD.HeadM = VD.HeadM, BK.HeadA
        try:
            super().__init__(dict(m, sweat=m["lin"], jeans=m["skirtd"], hairm=m["hairc"], sock=m["valen"], work=m["valen"]), 1.0)
        finally:
            VD.HeadM = was
        g = self.g
        for o in list(fam(g.root)):
            if o.name.startswith("l_coat"):
                bpy.data.objects.remove(o)
        gown("mom", g.root, m["lin"], tuple((z, w * 0.96, d) for z, w, d in ((0.938, 0.176, 0.136), *MAN[3:])), 0.965, m["sash_"], 0.006)
        rows = []
        for z in np.linspace(0.13, 0.965, 40):
            w, d = np.interp(z, (0.13, 0.5, 0.86, 0.965), (0.300, 0.262, 0.205, 0.178)), np.interp(z, (0.13, 0.5, 0.86, 0.965), (0.275, 0.228, 0.162, 0.138))
            q = 0.020 * (1 - z / 1.05)
            rows.append([(C(a) * (w + q * S(15 * a + 1.5 * S(2 * a))), 0.004 + S(a) * (d + q * S(15 * a + 1.5 * S(2 * a))), z) for a in [2 * PI * i / 150 for i in range(150)]])
        D.loft("mom_skirt", rows, m["skirtd"], g.root, cap=False)

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at) @ Matrix.Diagonal((1.09, 1.03, 0.955, 1))
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


def myarm(m, name="my_", s=1, soot=True):
    """My arm as I see it: a linen sleeve, a red thread, soot to the wrist."""
    a = Aermel(name, dict(m, boyskin=m["sootsk"] if soot else m["kidskin"], pyj=m["lin"], pyja=m["lin"]), s)
    a.thr = thread(a.h, m) if s > 0 else []
    return a


class Aermel(VD.Arm):
    """A child's arm in a linen shirt, thinner than a grown-up's, with a band of cross-stitch at the wrist."""

    def __init__(self, name, m, s):
        self.cb = None
        super().__init__(name, m, s)
        n, k = 5, self.K_
        self.cb = E.solid(name + "_cb", np.zeros((n * (k + 1), 3)), [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n - 1) for i in range(k)], m["band_"])
        L = self.cb.data.uv_layers.new(name="uv")
        idx = np.empty(len(self.cb.data.loops), np.int32)
        self.cb.data.loops.foreach_get("vertex_index", idx)
        L.data.foreach_set("uv", np.stack([(idx % (k + 1)) / k * 1.5, (idx // (k + 1)) / (n - 1)], 1).astype(np.float32).ravel())
        self.place()

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.27):
        super().place(M, sh, hint, L)
        if self.cb:
            self.cb.hide_render = self.cb.hide_viewport = M is None
        if M is None:
            return
        n, k = self.N_, self.K_ + 1
        v = np.empty(n * k * 3, np.float32)
        self.o.data.vertices.foreach_get("co", v)
        v = v.reshape(n, k, 3)
        c = v[:, :-1].mean(1)[:, None]
        u = np.linspace(0, 1, n)[:, None, None]
        a = 2 * PI * np.arange(k) / self.K_
        w = 0.80 + 0.035 * np.sin(7 * a + 9 * u[..., 0]) * np.sin(PI * u[..., 0]) + 0.05 * np.maximum(0, np.sin(31 * u[..., 0] + 1.7 * np.cos(a + 1))) * np.exp(-((u[..., 0] - 0.55) / 0.2) ** 2)
        w = np.where(u[..., 0] > 0.97, 0.97, w)
        v = c + (v - c) * w[..., None]
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()
        if self.cb:
            j = [n - 9, n - 8, n - 7, n - 6, n - 5]
            self.cb.data.vertices.foreach_set("co", (c[j] + (v[j] - c[j]) * 1.045).astype(np.float32).ravel())
            self.cb.data.update()

    def objs(self):
        return super().objs() + [self.cb]


# ---------------------------------------------------------------- the shirt by itself
class Shirt:
    """A shirt that hangs. Its shoulders' middle at the origin, its back to -Y. set(M, t, wind)."""
    NV, NA_ = 44, 72

    def __init__(self, name, m_, k=1.0, spread=0.55):
        self.k, self.sp = k, spread
        e = self.root = H.empty(name)
        a = np.linspace(0, 2 * PI, self.NA_, endpoint=False)
        v = np.linspace(0, 1, self.NV)
        self.a, self.v = np.meshgrid(a, v)
        n, h = self.NA_, self.NV
        F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(h - 1) for i in range(n)]
        self.o = E.solid(name + "_body", self._body(0, 0).reshape(-1, 3), F, m_, e)
        self.sl = []
        self.ns = 26
        G = [(j * 24 + i, (j + 1) * 24 + i, (j + 1) * 24 + (i + 1) % 24, j * 24 + (i + 1) % 24) for j in range(self.ns - 1) for i in range(24)]
        for s in (-1, 1):
            self.sl.append(E.solid(name + "_slv", self._sleeve(s, 0, 0).reshape(-1, 3), G if s > 0 else [q[::-1] for q in G], m_, e))
        P = self._body(0, 0).reshape(-1, 3)                     # the picture lies on the back only
        for o, p, on in ((self.o, P, 1), (self.sl[0], None, 0), (self.sl[1], None, 0)):
            L = o.data.uv_layers.new(name="uv")
            idx = np.empty(len(o.data.loops), np.int32)
            o.data.loops.foreach_get("vertex_index", idx)
            if on:
                uv = np.stack([-P[:, 0] / k / 0.34 + 0.5, (P[:, 2] / k + 0.325) / 0.425 + 0.5], 1)
                uv[P[:, 1] > 0.0] = (-3, -3)
            else:
                uv = np.full((len(o.data.vertices), 2), -3.0)
            L.data.foreach_set("uv", uv[idx].astype(np.float32).ravel())

    def _body(self, t, wind):
        a, v, k = self.a, self.v, self.k
        w = np.interp(v, (0, 0.06, 0.16, 0.60, 1.0), (0.150, 0.200, 0.212, 0.220, 0.250))
        ca, sa = np.cos(a), np.sin(a)
        b = np.interp(v, (0, 0.05, 0.3, 1.0), (0.004, 0.018, 0.034, 0.050)) * (1 + 0.5 * wind)
        x = np.sign(ca) * np.abs(ca) ** 0.55 * w
        y = np.sign(sa) * np.abs(sa) ** 0.8 * b * (1 + 0.35 * np.sin(5 * x / 0.2 + 2 * v))
        z = -0.80 * v - 0.055 * np.exp(-(x / 0.075) ** 2) * (1 - np.clip(v * 9, 0, 1)) + 0.02 * (np.abs(x) > 0.10) * (1 - np.clip(v * 9, 0, 1)) * -((np.abs(x) - 0.10) / 0.05)
        fold = 0.010 * np.sin(19 * x + 2.2 * v) * np.clip(v * 2, 0, 1) + 0.006 * np.sin(43 * x + 5 * v)
        sway = wind * v ** 1.5 * (0.16 + 0.05 * np.sin(1.9 * t) + 0.030 * np.sin(4.3 * t + 5 * v + 3 * x))
        return np.stack([x * k, (y + fold + sway) * k, (z + 0.10 * sway * v) * k], -1)

    def _sleeve(self, s, t, wind):
        u, a = np.meshgrid(np.linspace(0, 1, self.ns), np.linspace(0, 2 * PI, 24, endpoint=False), indexing="ij")
        ang = 0.30 + self.sp * 0.4 + 0.05 * S(1.7 * t + s) * wind
        L = 0.52
        cx = 0.165 + L * u * S(ang) * (1 - 0.25 * u)
        cz = -0.055 - L * u * C(ang) * (0.9 + 0.1 * u)
        r = np.interp(u, (0, 0.15, 0.7, 1), (0.066, 0.076, 0.062, 0.048))
        off = np.cos(a) * r
        x = cx + off * C(ang)
        z = cz + off * S(ang)
        y = np.sin(a) * r * 0.30 + 0.006 * np.sin(14 * u + 3 * np.cos(a)) + wind * u ** 1.4 * (0.12 + 0.05 * S(2.3 * t + s) + 0.02 * np.sin(5 * t + 6 * u))
        return np.stack([s * x, y, z], -1) * self.k

    def set(self, M=None, t=0.0, wind=0.0):
        self.root.matrix_world = FAR if M is None else M
        if M is None:
            return
        for o, P in ((self.o, self._body(t, wind)), (self.sl[0], self._sleeve(-1, t, wind)), (self.sl[1], self._sleeve(1, t, wind))):
            o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
            o.data.update()


def clip_(m, par, at, turn=0.0):
    """A wooden peg on the line."""
    e = H.empty("bn_clip", par, at)
    e.rotation_euler = (0, 0, turn)
    for s in (-1, 1):
        bx("bn_clipb", (0, s * 0.0065, 0.004), (0.011, 0.009, 0.072), m["peg_"], e, 0.002, (s * 0.10, 0, 0))
    return e


class Line:
    """The washing line in spring, with my shirt on it."""

    def __init__(self, m):
        e = self.root = H.empty("bn_line", None, (0, 0, 0))
        g = lambda x, y: lz(x, y, True)    # noqa: E731
        self.x0, self.x1, self.y, self.z = LX_ - 1.75, LX_ + 1.95, LY_, 1.92
        for x in (self.x0, self.x1):
            HO.log("bn_lpost", (x, self.y, g(x, self.y) - 0.2), (x + 0.03, self.y, 2.08), 0.055, m["logny"], int(x * 9), None, m["endn"], e)
        self.m = m
        P = [V3((self.x0 + (self.x1 - self.x0) * u, self.y, self.z - 0.10 * 4 * u * (1 - u))) for u in np.linspace(0, 1, 24)]
        D.tube("bn_cord", P, 0.0042, m["rope70"], e)
        self.wm, self.wk = washing("bn_wash")
        self.wf = self.wm.node_tree.nodes["front"].outputs[0]
        self.shirt = Shirt("bn_mine", self.wm, 0.92)
        self.at = V3((LX_ + 0.10, self.y, self.z - 0.105))
        for s in (-1, 1):
            clip_(m, e, (self.at.x + s * 0.125, self.y, self.z - 0.100))
        # a towel and a sheet, further along
        for k, (x, w, h) in enumerate(((LX_ - 1.10, 0.46, 0.80), (LX_ + 1.18, 0.62, 0.95))):
            U_, V_ = np.meshgrid(np.linspace(-1, 1, 30), np.linspace(0, 1, 26))
            Pp = np.stack([x + U_ * w / 2, self.y + 0.012 * np.sin(9 * U_ + 2 * V_) * V_ + 0.10 * V_ ** 1.5, self.z - 0.075 + 0.02 * U_ * (-1) ** k - h * V_], -1).reshape(-1, 3)
            o = E.solid("bn_sheet", Pp, [(j * 30 + i, (j + 1) * 30 + i, (j + 1) * 30 + i + 1, j * 30 + i + 1) for j in range(25) for i in range(29)], self.wm, e)
            q = o.data.uv_layers.new(name="uv")
            q.data.foreach_set("uv", np.full(len(o.data.loops) * 2, -3.0, np.float32))
            for s in (-1, 1):
                clip_(m, e, (x + s * w * 0.42, self.y, self.z - 0.075 + 0.02 * s * (-1) ** k * 0.84))

    def set(self, on=True, t=0.0, wind=0.35, M=None):
        self.root.location.z = 0 if on else -500
        self.shirt.set((M if M is not None else tr(self.at)) if on else None, t, wind)


class Pegs:
    """A log wall at home: five pegs, a thread on each, a shirt with a black hand on four of them. The last one is empty: the red one."""

    def __init__(self, m):
        e = self.root = H.empty("bn_pegs", None, (PX_, 0, 0))
        courses("bn_pw", (-1.7, 0.108), (2.2, 0.108), 17, m["logp"], m["endn"], m["mossn"], e, over=0.3, seed=403)
        bx("bn_prail", (0.10, -0.012, 1.720), (2.9, 0.026, 0.110), m["peg_"], e, 0.006)
        bx("bn_pfloor", (0, -1.2, -0.03), (6, 3.0, 0.06), m["floork"], e, 0.0)
        self.x = [-1.10, -0.50, 0.12, 0.72, 1.30]
        self.shirts = []
        for k, (x, s, col) in enumerate(zip(self.x, (1.10, 0.98, 0.74, 0.70, 0), ("thrg", "thry", "thrb", "thrb", "redt"))):
            lathe("bn_pp", [(0.0, 0.090), (0.012, 0.088), (0.015, 0.078), (0.010, 0.066), (0.009, 0.0)], m["peg_"], e, (0, 0, 0), n=20).matrix_local = tr((x, -0.022, 1.725)) @ rot(PI / 2 - 0.25, 4, "X")
            L = []
            for q in range(3):                                  # a bracelet of wool hangs from it
                r_, y = 0.030 + 0.0016 * q, (-0.082 if s else -0.058) - 0.003 * q
                L.append([(x + S(a) * r_ * (0.80 + 0.12 * C(a)), y - 0.004 * C(a), 1.744 - 0.041 - 0.0015 * q + C(a) * 0.041) for a in np.linspace(0, 2 * PI, 40)])
            for dx in (-0.007, 0.009):
                L.append([(x + 0.003, L[0][20][1] - 0.002, 1.664), (x + dx, L[0][20][1] - 0.006, 1.644), (x + dx * 1.9, L[0][20][1] - 0.004, 1.612 - 0.4 * dx)])
            E.tubes("bn_pthr", L, 0.0021, m[col], e)
            lathe("bn_pkn", [(0.0, -0.0045), (0.0040, -0.0022), (0.0048, 0.0), (0.0040, 0.0022), (0.0, 0.0045)], m[col], e, (x + 0.002, L[0][20][1] - 0.002, 1.662), n=14)
            if s:
                q = Shirt(f"bn_ps{k}", m["pshirt"], s, 0.15)
                q.root.parent = e
                q.set(e.matrix_world @ tr((x, -0.070, 1.735)), k * 3.0, 0.0)
                self.shirts.append(q)

    def set(self, on=True):
        self.root.location.z = 0 if on else -500


def pegshirt(m):
    """Cloth for the shirts on the pegs: linen, the black hand by uv."""
    q = m["lin"].copy()
    q.name = "bn_pshirt"
    nt = q.node_tree
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    uv, im, sp, mx = N("UVMap"), N("TexImage"), N("SeparateColor"), N("MixRGB")
    im.image = bpy.data.images.load(str(BS.HOR / f"{PIC}big.png"), check_existing=True)
    im.image.colorspace_settings.name, im.extension = "Non-Color", "CLIP"
    ln(uv.outputs[0], im.inputs[0]), ln(im.outputs["Color"], sp.inputs[0]), ln(sp.outputs[0], mx.inputs["Fac"])
    b = p.inputs["Base Color"]
    ln(b.links[0].from_socket, mx.inputs["Color1"])
    mx.inputs["Color2"].default_value = (0.012, 0.011, 0.011, 1)
    ln(mx.outputs[0], b)
    return q


class Towel:
    """The embroidered towel, 1.08 x 1.92 m of it, upright, its front to -Y, its middle at (TX, 0, 1)."""

    def __init__(self, m):
        self.mt, self.k = towel()
        nx, nz = 80, 140
        U_, V_ = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz))
        P = np.stack([TX - 0.54 + 1.08 * U_, 0.010 * np.sin(7 * U_ + 1.5 * V_) + 0.006 * np.sin(13 * U_ - 2 * V_), 0.04 + 1.92 * V_], -1).reshape(-1, 3)
        o = self.o = E.solid("bn_tow", P, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)], self.mt)
        L = o.data.uv_layers.new(name="uv")
        idx = np.empty(len(o.data.loops), np.int32)
        o.data.loops.foreach_get("vertex_index", idx)
        L.data.foreach_set("uv", np.stack([U_.ravel(), V_.ravel()], 1)[idx].astype(np.float32).ravel())

        e = self.root = H.empty("bn_towr")
        courses("bn_tw", (TX - 1.3, 0.26), (TX + 1.3, 0.26), 14, m["logn"], m["endn"], m["mossn"], e, z0=-0.55, seed=703)
        lathe("bn_rod", [(0.011, -0.78), (0.011, 0.78)], m["peg_"], e, (0, 0, 0), n=20).matrix_local = tr((TX, 0.006, 1.972)) @ rot(PI / 2, 4, "Y")
        for s in (-1, 1):
            lathe("bn_rodk", [(0.0, -0.022), (0.018, -0.012), (0.022, 0.0), (0.018, 0.012), (0.0, 0.022)], m["peg_"], e, (TX + s * 0.79, 0.006, 1.972), n=24)
            bx("bn_rodb", (TX + s * 0.66, 0.08, 1.972), (0.03, 0.17, 0.05), m["peg_"], e, 0.004)

    def set(self, on=True, k=1.0):
        self.o.location.z = self.root.location.z = 0 if on else -500
        self.k.default_value = float(k)


class Window:
    """A frozen window of our house, seen from inside (from -Y); through it one sees the bathhouse."""

    def __init__(self, m):
        e = self.root = H.empty("bn_window", None, (WX_, WY_, 0))
        self.mt, self.ks, self.kb = icedpane()
        self.c = V3((WX_ + 0.02, WY_, 1.40))
        W2, Z1, Z2 = 0.43, 0.86, 1.98
        P = [(-W2, 0, Z1), (W2, 0, Z1), (W2, 0, Z2), (-W2, 0, Z2)]
        o = self.pane = E.solid("bn_glassp", [(x - 0.02, 0, z - 1.40) for x, _, z in P], [(0, 1, 2, 3)], self.mt, e, False)
        o.location = (0.02, 0, 1.40)
        for s in (-1, 1):
            bx("bn_wfr", (s * (W2 + 0.035), -0.03, (Z1 + Z2) / 2), (0.075, 0.09, Z2 - Z1 + 0.14), m["peg_"], e, 0.006)
            bx("bn_wside", (s * (W2 + 1.07), -0.05, 1.4), (2.0, 0.20, 4.0), m["logn"], e, 0.0)
        for z in (Z1 - 0.035, Z2 + 0.035):
            bx("bn_wfr", (0, -0.034, z), (2 * W2, 0.098, 0.075), m["peg_"], e, 0.006)
        bx("bn_wsill", (0, -0.12, Z1 - 0.09), (2 * W2 + 0.30, 0.26, 0.045), m["peg_"], e, 0.008)
        bx("bn_wlow", (0, -0.05, 0.36), (2 * W2 + 0.14, 0.20, 0.80), m["logn"], e, 0.0), bx("bn_wtop", (0, -0.05, 2.78), (2 * W2 + 0.14, 0.20, 1.44), m["logn"], e, 0.0)

    def set(self, on=True, small=0.0, big=0.0):
        self.root.location.z = 0 if on else -500
        self.ks.default_value, self.kb.default_value = float(small), float(big)


def all_mats():
    m = mats()
    m["pshirt"] = pegshirt(m)
    m["dadlin"], m["dadk"] = printed("bn_dadlin", m["lin"], "big", (0.0, 1.095), 0.345)
    one_ = printed("bn_sislin1", m["lin"], "big", (0.0, 1.090), 0.440)[0]
    m["sislin"], m["sism"] = printed("bn_sislin", one_, "kid", (0.0, 1.030), 0.262)      # his hand, and one year mine
    m["sisk"] = m["sislin"].node_tree.nodes["much_big"].outputs[0]
    return m


def me(m, bare=False):
    """I am twelve: dark hair, a red thread round my wrist. bare: without boots."""
    p = kin(m, "me2" if bare else "me", 0.80, "hme", "boy", m["lin"], bare=bare)
    p.thr = thread(p.g.hands[0], m)
    return p


class Thaw:
    """Where I stand barefoot the snow goes away. set(middle, r)."""

    def __init__(self, m, n=64):
        q = D.mat("bn_thawm", (0.040, 0.034, 0.024), 0.42, (0.050, 0.075, 0.022), 24, 0.7)
        nt = q.node_tree
        N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
        tc, ns, vl, ad, mr = N("TexCoord"), N("TexNoise"), N("VectorMath"), N("Math"), N("MapRange")
        vl.operation, ad.operation, ad.inputs[1].default_value = "LENGTH", "MULTIPLY_ADD", 0.55
        ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 4.5, 4
        ln(tc.outputs["UV"], vl.inputs[0]), ln(tc.outputs["UV"], ns.inputs["Vector"])
        ln(ns.outputs["Fac"], ad.inputs[0]), ln(vl.outputs["Value"], ad.inputs[2])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.06, 1.16, 1.0, 0.0
        ln(ad.outputs[0], mr.inputs["Value"]), ln(mr.outputs[0], nt.nodes["Principled BSDF"].inputs["Alpha"])
        self.n = n
        a = np.linspace(-1.15, 1.15, n)
        self.u, self.w = (q_.ravel() for q_ in np.meshgrid(a, a))
        o = self.o = E.solid("bn_thaw", np.stack([self.u, self.w, 0 * self.u], 1), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], q)
        L = o.data.uv_layers.new(name="uv")
        idx = np.empty(len(o.data.loops), np.int32)
        o.data.loops.foreach_get("vertex_index", idx)
        L.data.foreach_set("uv", np.stack([self.u, self.w], 1)[idx].astype(np.float32).ravel())
        o.visible_shadow = False
        self.set()

    def set(self, c=None, r=0.3):
        self.o.location.z = 0 if c else -500
        if c:
            x, y = c[0] + self.u * r * 1.15, c[1] + self.w * r
            self.o.data.vertices.foreach_set("co", np.stack([x, y, white(x, y) + 0.004], 1).astype(np.float32).ravel())
            self.o.data.update()


def stovefire(m, sc):
    """Flames that look as they should and warm nothing. Call it with (where or None, t, camera)."""
    f = m["fire"] = U._fire()
    rp = next(n for n in f.node_tree.nodes if n.type == "VALTORGB")
    for e, c in zip(rp.color_ramp.elements, ((1.0, 0.30, 0.04, 1), (1.0, 0.72, 0.26, 1), (1.0, 0.42, 0.06, 1), (0.9, 0.16, 0.01, 1))):
        e.color = c
    for n in f.node_tree.nodes:
        if n.type == "EMISSION" and not n.inputs["Strength"].is_linked:
            n.inputs["Strength"].default_value = 1.7
    q = QL.Fire(m, 6, sc, 9)

    def put(c, t, cam):
        if c is None:
            return q.set([], t, tuple(cam), 0.0, 0.0)
        x, y, z = c
        q.set([(x + dx, y + dy, z + dz, s, 1.0) for dx, dy, dz, s in ((-0.09, 0, 0, 0.80), (0.08, 0.02, 0, 0.88), (0.0, -0.04, 0.02, 1.00), (-0.04, 0.05, 0.03, 0.75), (0.04, -0.07, 0, 0.62), (0.11, -0.05, 0, 0.55))], t, tuple(cam), 6.5, 0.22)
    return put

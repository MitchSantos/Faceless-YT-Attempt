"""EP74: a barrier island. Beach, dunes, a row of old cottages on stilts, a street, a road across the marsh; a wall of storm cloud far out over the sea.
Everything here has a colour, except one man. Sea towards -Y, land towards +Y; the houses look at the sea."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import car as K
import detail as D
import eire as E
import gogae as GO
import gott as GT
import hag as H
import hunan as HU
import marche as MC
import nightcar as N
import punso as PU
import ruban as RU
import school as SL
import soot as SO
import station as Q
import umi as U
import varde as VD
import village as V
import wadi as WD
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
G0 = 1.30                                                       # the ground the houses stand on
FL = 1.45                                                       # their floors above it
SHORE = -30.0                                                   # where the sea ends on a quiet day
HOOK, LAST = -9.0, 60.0                                        # x of the first door and of the last house
ROW = ((-49, "p_mint", 0), (-35.5, "p_lilac", 1), (-22, "p_coral", 0), (HOOK, "p_white", 2), (9, "p_aqua", 1), (22, "p_rose", 1), (35.5, "p_cedar", 0), (LAST, "p_sun", 3))
MARSH = 0.18                                                    # the water in the creeks


# ---------------------------------------------------------------- materials
def drained(name, col, rough, col2, scale, bump, gain=1.0):
    """A thing that belongs to me. Returns (material, socket): 1 the colour it had once, 0 nothing but grey."""
    m = D.mat(name, col, rough, col2, scale, bump)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    hs, mr = nt.nodes.new("ShaderNodeHueSaturation"), nt.nodes.new("ShaderNodeMapRange")
    va = nt.nodes.new("ShaderNodeValue")
    nt.links.new(src, hs.inputs["Color"]), nt.links.new(va.outputs[0], hs.inputs["Saturation"])
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = gain, 1.0
    nt.links.new(va.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], hs.inputs["Value"]), nt.links.new(hs.outputs["Color"], p.inputs["Base Color"])
    va.outputs[0].default_value = 0.0
    return m, va.outputs[0]


def seawater(name="st_sea"):
    """Green water with foam where the attribute says so. Returns (material, W, ripple strength, foam strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    Nn, ln = nt.nodes.new, nt.links.new
    b.inputs["Specular IOR Level"].default_value, b.inputs["IOR"].default_value = 0.9, 1.45
    tc, bp = Nn("ShaderNodeTexCoord"), Nn("ShaderNodeBump")
    hs, ws = None, []
    for k, (sc, st, amp, det) in enumerate((((0.42, 1.3, 1), 0.55, 1.0, 3), ((0.8, 1.7, 1), 2.6, 0.24, 3))):
        mp, no, mu = Nn("ShaderNodeMapping"), Nn("ShaderNodeTexNoise"), Nn("ShaderNodeMath")
        mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = sc, (0, 0, 0.12 + 0.3 * k)
        no.noise_dimensions = "4D"
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = st, det
        ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"])
        mu.operation, mu.inputs[1].default_value = "MULTIPLY", amp
        ln(no.outputs["Fac"], mu.inputs[0])
        if hs is None:
            hs = mu.outputs[0]
        else:
            ad = Nn("ShaderNodeMath")
            ln(hs, ad.inputs[0]), ln(mu.outputs[0], ad.inputs[1])
            hs = ad.outputs[0]
        ws.append(no.inputs["W"])
    bp.inputs["Distance"].default_value = 0.22
    ln(hs, bp.inputs["Height"]), ln(bp.outputs["Normal"], b.inputs["Normal"])
    at, fn, mr = Nn("ShaderNodeAttribute"), Nn("ShaderNodeTexNoise"), Nn("ShaderNodeMapRange")   # foam: torn into lace by a fine noise
    at.attribute_name = "foam"
    fn.inputs["Scale"].default_value, fn.inputs["Detail"].default_value = 2.4, 6
    mp = Nn("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.7, 1.5, 1)
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], fn.inputs["Vector"])
    su = Nn("ShaderNodeMath")
    su.operation = "SUBTRACT"
    ln(at.outputs["Fac"], su.inputs[0]), ln(fn.outputs["Fac"], su.inputs[1])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.12, 0.10
    ln(su.outputs[0], mr.inputs["Value"])
    mx = Nn("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (0.012, 0.060, 0.062, 1), (0.80, 0.86, 0.86, 1)
    ln(mr.outputs["Result"], mx.inputs["Factor"]), ln(mx.outputs["Result"], b.inputs["Base Color"])
    r2 = Nn("ShaderNodeMapRange")
    r2.inputs["To Min"].default_value, r2.inputs["To Max"].default_value = 0.07, 0.85
    ln(mr.outputs["Result"], r2.inputs["Value"]), ln(r2.outputs["Result"], b.inputs["Roughness"])
    BI.air(m, 0.0035, 0.75)
    return m, ws, bp.inputs["Strength"], mx.inputs["A"]


def beachsand(name="st_sand"):
    """Pale sand; dark and shining where the attribute "wet" says so; asphalt under blown sand where "road" says so; grass-green shade on the dunes."""
    m = D.mat(name, (0.560, 0.455, 0.325), 0.95, (0.500, 0.400, 0.280), 3.0, 0.0)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    Nn, ln = nt.nodes.new, nt.links.new
    src = p.inputs["Base Color"].links[0].from_socket
    tc = next(q for q in nt.nodes if q.type == "TEX_COORD")

    def att(k):
        a = Nn("ShaderNodeAttribute")
        a.attribute_name = k
        return a.outputs["Fac"]

    def mix(a, b_, f):
        q = Nn("ShaderNodeMix")
        q.data_type = "RGBA"
        ln(f, q.inputs["Factor"])
        for k, v in zip("AB", (a, b_)):
            if isinstance(v, tuple):
                q.inputs[k].default_value = (*v, 1)
            else:
                ln(v, q.inputs[k])
        return q.outputs["Result"]
    no = Nn("ShaderNodeTexNoise")                               # blown sand on the road in tongues
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.9, 6
    ln(tc.outputs["Object"], no.inputs["Vector"])
    mu, sb, mr = Nn("ShaderNodeMath"), Nn("ShaderNodeMath"), Nn("ShaderNodeMapRange")
    mu.operation, mu.inputs[1].default_value, sb.operation = "MULTIPLY", 1.35, "SUBTRACT"
    ln(att("road"), mu.inputs[0]), ln(mu.outputs[0], sb.inputs[0]), ln(no.outputs["Fac"], sb.inputs[1])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.10, 0.42
    ln(sb.outputs[0], mr.inputs["Value"])
    c = mix(src, (0.205, 0.155, 0.100), att("wet"))
    c = mix(c, (0.165, 0.150, 0.146), mr.outputs["Result"])
    c = mix(c, (0.055, 0.044, 0.032), att("mud"))
    ln(c, p.inputs["Base Color"])
    ad, r2 = Nn("ShaderNodeMath"), Nn("ShaderNodeMapRange")
    ad.operation = "MAXIMUM"
    ln(att("wet"), ad.inputs[0]), ln(att("mud"), ad.inputs[1])
    r2.inputs["To Min"].default_value, r2.inputs["To Max"].default_value = 0.95, 0.16
    ln(ad.outputs[0], r2.inputs["Value"]), ln(r2.outputs["Result"], p.inputs["Roughness"])
    sp = Nn("ShaderNodeMapRange")
    sp.inputs["To Min"].default_value, sp.inputs["To Max"].default_value = 0.08, 0.75
    ln(ad.outputs[0], sp.inputs["Value"]), ln(sp.outputs["Result"], p.inputs["Specular IOR Level"])
    w, n2, bp = Nn("ShaderNodeTexNoise"), Nn("ShaderNodeTexNoise"), Nn("ShaderNodeBump")        # footmarks and wind ripples
    w.inputs["Scale"].default_value, w.inputs["Detail"].default_value, n2.inputs["Scale"].default_value = 2.6, 4, 55
    ln(tc.outputs["Object"], w.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"])
    a2 = Nn("ShaderNodeMath")
    a2.operation, a2.inputs[2].default_value = "MULTIPLY_ADD", 0.0
    a2.inputs[1].default_value = 0.05
    ln(n2.outputs["Fac"], a2.inputs[0]), ln(w.outputs["Fac"], a2.inputs[2])
    iv = Nn("ShaderNodeMapRange")
    iv.inputs["To Min"].default_value, iv.inputs["To Max"].default_value = 0.55, 0.03
    ln(att("wet"), iv.inputs["Value"]), ln(iv.outputs["Result"], bp.inputs["Strength"])
    bp.inputs["Distance"].default_value = 0.10
    ln(a2.outputs[0], bp.inputs["Height"]), ln(bp.outputs["Normal"], p.inputs["Normal"])
    BI.air(m, 0.0030, 0.70)
    return m


def clear(name, k=0.20, tint=(0.94, 0.98, 1.0)):
    """A pane: I see through it, and k of what is behind me lies on it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    a, b, x, f, o = (nt.nodes.new("ShaderNode" + q) for q in ("BsdfTransparent", "BsdfGlossy", "MixShader", "Fresnel", "OutputMaterial"))
    a.inputs["Color"].default_value, b.inputs["Roughness"].default_value = (*tint, 1), 0.0
    f.inputs["IOR"].default_value = 1.45
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation, mx.inputs[1].default_value = "MAXIMUM", k
    nt.links.new(f.outputs[0], mx.inputs[0]), nt.links.new(mx.outputs[0], x.inputs[0]), nt.links.new(a.outputs[0], x.inputs[1]), nt.links.new(b.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], o.inputs[0])
    return m, mx.inputs[1]


def mats():
    m = SL.mats()
    n, g = D.mat, Q.gloss
    paint = dict(p_mint=(0.330, 0.560, 0.450), p_lilac=(0.420, 0.390, 0.620), p_coral=(0.720, 0.270, 0.200), p_white=(0.740, 0.730, 0.690), p_cedar=(0.300, 0.190, 0.115), p_aqua=(0.140, 0.480, 0.540), p_rose=(0.720, 0.420, 0.440), p_sun=(0.800, 0.540, 0.110))
    for k, c in paint.items():
        m[k] = U._wood("st_" + k, c, tuple(0.82 * q for q in c), "x", 1.2, 0.22)
    m.update(
        trimw=n("st_trim", (0.780, 0.770, 0.730), 0.6, (0.690, 0.680, 0.640), 6, 0.12), pile=U._wood("st_pile", (0.270, 0.225, 0.180), (0.170, 0.138, 0.105), "z", 1.3, 0.6), deck=U._wood("st_deck", (0.400, 0.330, 0.255), (0.290, 0.235, 0.175), "x", 1.2, 0.4),
        shing=n("st_shing", (0.250, 0.225, 0.205), 0.9, (0.165, 0.150, 0.138), 2.6, 0.5), sbead=n("st_bead", (0.700, 0.720, 0.690), 0.6, (0.640, 0.660, 0.630), 5, 0.05), sfloor=U._wood("st_floor", (0.420, 0.270, 0.150), (0.300, 0.185, 0.098), "y", 1.2, 0.2),
        sand_=beachsand(), oat=n("st_oat", (0.420, 0.395, 0.150), 0.8, (0.320, 0.330, 0.110), 5, 0.1), spart=n("st_spart", (0.235, 0.300, 0.070), 0.8, (0.360, 0.330, 0.105), 0.6, 0.1), bushs=n("st_bush", (0.045, 0.085, 0.040), 0.95, (0.075, 0.110, 0.045), 1.5, 0.6),
        nightg=n("st_dark", (0.020, 0.022, 0.026), 0.6), zincs=BI._metal(n("st_zinc", (0.45, 0.46, 0.46), 0.4, (0.36, 0.36, 0.36), 3, 0.2), 0.7), kettle=g(n("st_kettle", (0.560, 0.045, 0.030), 0.25, (0.500, 0.038, 0.026), 4), 0.18, 0.7), coalb=n("st_coal", (0.018, 0.017, 0.016), 0.9, (0.05, 0.05, 0.05), 40, 0.6),
        check=VD.stripes("st_check", [(0.700, 0.060, 0.050), (0.780, 0.750, 0.700)], 0.16, "X"), cloud=n("st_cloud", (0.560, 0.545, 0.560), 1.0, (0.490, 0.480, 0.510), 0.02, 0.0), shelf=n("st_shelf", (0.105, 0.120, 0.155), 1.0, (0.070, 0.082, 0.112), 0.02, 0.0),
        grwool0=n("st_dummy", (0.2, 0.2, 0.2)), towa=VD.stripes("st_towa", [(0.780, 0.110, 0.075), (0.800, 0.770, 0.700)], 0.17, "X"), towb=VD.stripes("st_towb", [(0.020, 0.330, 0.480), (0.700, 0.760, 0.720)], 0.22, "X"),
        towc=n("st_towc", (0.830, 0.440, 0.040), 0.95, (0.740, 0.380, 0.030), 120, 0.4), towd=VD.stripes("st_towd", [(0.700, 0.120, 0.330), (0.830, 0.560, 0.120), (0.080, 0.400, 0.380)], 0.30, "X"), towe=n("st_towe", (0.160, 0.500, 0.300), 0.95, (0.130, 0.430, 0.250), 120, 0.4),
        rope_=n("st_rope", (0.620, 0.560, 0.430), 0.9, (0.480, 0.420, 0.310), 90, 0.4), corn=n("st_corn", (0.800, 0.520, 0.060), 0.5, (0.700, 0.430, 0.045), 90, 0.5), plate_=g(n("st_plate", (0.780, 0.790, 0.770), 0.3), 0.22, 0.6),
        yellowk=n("st_yk", (0.790, 0.500, 0.050), 1.0, (0.690, 0.420, 0.036), 260, 0.5), bluek=n("st_bk", (0.040, 0.210, 0.360), 1.0, (0.030, 0.165, 0.290), 260, 0.5), hawaii=BT.chita("st_hawaii", "red") if False else m["c_red"], teald=n("st_teald", (0.020, 0.300, 0.300), 0.9, (0.016, 0.250, 0.250), 240, 0.2),
        swimc=n("st_swimc", (0.860, 0.300, 0.090), 0.85, (0.760, 0.250, 0.070), 230, 0.15), wskin=RU.skin("st_mom", (0.300, 0.160, 0.092), (0.250, 0.126, 0.070), (0.380, 0.110, 0.080), (0.085, 0.036, 0.024), 0.05), wnail=n("st_wnail", (0.430, 0.225, 0.165), 0.4), hdark=n("st_hdark", (0.020, 0.014, 0.011), 0.6, (0.042, 0.028, 0.020), 420),
        petal=n("st_petal", (0.85, 0.80, 0.70)), brassk=BI._metal(n("st_brass", (0.70, 0.48, 0.16), 0.3), 0.9), cork=n("st_cork", (0.780, 0.200, 0.090), 0.8, (0.700, 0.170, 0.070), 60, 0.4),
        carp=g(n("st_carp", (0.030, 0.380, 0.400), 0.28, (0.026, 0.330, 0.350), 3, 0.04), 0.22, 0.6), rockw=n("st_rockw", (0.720, 0.720, 0.690), 0.5, (0.640, 0.640, 0.610), 6, 0.1),
    )
    m["seaw"], m["seaW"], m["seaB"], m["seaA"] = seawater()
    m["pane"], m["panek"] = clear("st_pane")
    import khlong as KH
    m["creek"], m["creekW"], _ = KH.water("st_creekm", 0.020)
    m["birdc"] = D.mat("st_bird", (0.115, 0.100, 0.110), 0.9)
    m["win_"], m["wink"] = V.emit("st_win", (1.0, 0.66, 0.30), 1.6)
    m["bulbg"], m["bulbk"] = V.emit("st_bulb", (1.0, 0.78, 0.46), 4.0)
    m["fires"] = U._fire()
    for q in m["fires"].node_tree.nodes:
        if q.type == "VALTORGB":
            for e_, c in zip(q.color_ramp.elements, ((1.0, 0.30, 0.04, 1), (1.0, 0.72, 0.26, 1), (1.0, 0.42, 0.06, 1), (0.9, 0.16, 0.01, 1))):
                e_.color = c
        if q.type == "EMISSION":
            q.inputs["Strength"].default_value = 2.2
    # what belongs to me
    sock = m["drain"] = []
    for k, args in dict(gcoat=((0.030, 0.125, 0.230), 1.0, (0.022, 0.095, 0.180), 230, 0.35, 0.65), gcape=((0.034, 0.140, 0.250), 1.0, (0.025, 0.105, 0.195), 260, 0.35, 0.72), gtrou=((0.260, 0.190, 0.105), 0.95, (0.215, 0.155, 0.085), 210, 0.2, 0.46), gskin=((0.620, 0.400, 0.300), 0.6, (0.560, 0.350, 0.255), 24, 0.10, 0.50),
                        gnail=((0.660, 0.450, 0.380), 0.45, (0.660, 0.450, 0.380), 20, 0.0, 0.52), ghair=((0.150, 0.075, 0.030), 0.7, (0.090, 0.045, 0.020), 420, 0.0, 0.75), gboot=((0.090, 0.045, 0.022), 0.5, (0.060, 0.030, 0.015), 30, 0.2, 0.6), glinen=((0.700, 0.660, 0.560), 0.95, (0.620, 0.580, 0.490), 210, 0.2, 0.50),
                        gscarf=((0.620, 0.085, 0.050), 1.0, (0.520, 0.068, 0.040), 300, 0.4, 0.42), gpet=((0.900, 0.560, 0.030), 0.8, (0.850, 0.470, 0.020), 60, 0.2, 0.44), gpet2=((0.330, 0.170, 0.640), 0.8, (0.270, 0.130, 0.560), 60, 0.2, 0.46), gstem=((0.070, 0.210, 0.050), 0.8, (0.055, 0.165, 0.040), 40, 0.2, 0.80), geye=((0.090, 0.170, 0.210), 0.3, (0.060, 0.120, 0.150), 60, 0.0, 1.0)).items():
        m[k], s_ = drained("st_" + k, *args)
        sock.append(s_)
    for k in ("trimw", "shing", "pile", "bushs", "spart", "oat", *paint):
        BI.air(m[k], 0.0030, 0.70)
    nt, p = m["cloud"].node_tree, m["cloud"].node_tree.nodes["Principled BSDF"]     # slate below, pale on top
    ge, sx, mr, rp = (nt.nodes.new("ShaderNode" + q) for q in ("NewGeometry", "SeparateXYZ", "MapRange", "ValToRGB"))
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 26, 300
    e_ = rp.color_ramp.elements
    e_[0].position, e_[0].color, e_[1].position, e_[1].color = 0.0, (0.050, 0.060, 0.095, 1), 1.0, (0.560, 0.520, 0.520, 1)
    q = e_.new(0.16)
    q.color = (0.105, 0.112, 0.160, 1)
    q = e_.new(0.42)
    q.color = (0.330, 0.300, 0.330, 1)
    nt.links.new(ge.outputs["Position"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], rp.inputs[0]), nt.links.new(rp.outputs[0], p.inputs["Base Color"])
    BI.air(m["cloud"], 0.00055, 0.45), BI.air(m["shelf"], 0.00085, 0.60)
    return m


def colour(m, k):
    """0: I am grey. 1: I was not, once."""
    for q in m["drain"]:
        q.default_value = k


# ---------------------------------------------------------------- the land
def _sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def gz(x, y):
    """Height of the island: beach, one line of dunes, the flat ground of the houses, the marsh behind."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1, n2 = V.nz(x, y, 0.16, 3), V.nz(x, y, 0.62, 8)
    beach = np.interp(y, (-320, -75, SHORE, -12.5, -11), (-9.0, -2.4, 0.0, 1.16, G0))
    beach = beach + (0.030 * n2 + 0.020 * V.nz(x, y, 1.9, 5)) * np.clip((y + 29) / 6, 0, 1) * np.maximum(np.clip((np.abs(x) - 4.6) / 1.2, 0, 1), np.clip((-6 - y) / 2, 0, 1))
    gap = np.minimum(np.clip((np.abs(x) - 2.6) / 2.4, 0, 1), np.clip((np.abs(x - LAST + 1.8) - 1.6) / 2.6, 0, 1))
    gap = np.minimum(gap, np.clip((np.abs(x - HOOK + 1.8) - 1.3) / 2.2, 0, 1))
    dune = np.exp(-((y + 8.6 + 1.3 * n1) / 2.0) ** 2) * (1.05 + 0.75 * n1 + 0.20 * n2) * _sm(gap)
    k = _sm((y - 21.0 - 1.6 * n1) / 5.0)
    creek = np.minimum(np.abs(V.nz(x, y, 0.045, 21) + 0.35 * V.nz(x, y, 0.11, 25)), np.abs(V.nz(x, y, 0.07, 31)) + 0.02)
    marsh = 0.36 + 0.10 * n2 - 0.95 * _sm(1 - creek / 0.085)
    return (beach + dune) * (1 - k) + marsh * k


def gz1(x, y):
    return float(gz([float(x)], [float(y)])[0])


def oats(rng, m, n=15, h=0.85):
    """Sea oats: thin blades and two or three stalks with a flat, drooping head."""
    bm = SL_tuft(rng, m, n, h * 0.62)
    vs, fs = [], []
    for _ in range(3):
        a, tall = rng.uniform(0, 2 * PI), h * rng.uniform(0.95, 1.25)
        d, sd = V3((C(a), S(a), 0)), V3((-S(a), C(a), 0))
        P = [d * (0.26 * tall * u ** 2.4) + V3((0, 0, tall * (u - 0.10 * u ** 3))) for u in np.linspace(0, 1, 7)]
        b = len(vs)
        for p in P:
            vs += [tuple(p - sd * 0.0022), tuple(p + sd * 0.0022)]
        fs += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(6)]
        for j in range(11):                                     # the head
            u = 0.80 + 0.20 * j / 10
            p = d * (0.26 * tall * u ** 2.4) + V3((0, 0, tall * (u - 0.10 * u ** 3)))
            q = (sd * (1 if j % 2 else -1) * 0.7 + d * 0.5 + V3((0, 0, -0.55))).normalized()
            e_, w = p + q * 0.048, 0.0075
            r = q.cross(V3((0, 0, 1))).normalized() * w
            b = len(vs)
            vs += [tuple(p), tuple(p.lerp(e_, 0.5) + r), tuple(e_), tuple(p.lerp(e_, 0.5) - r)]
            fs.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new("st_oats")
    v0 = [tuple(v.co) for v in bm.vertices]
    f0 = [tuple(p.vertices) for p in bm.polygons]
    me.from_pydata(v0 + vs, [], f0 + [tuple(len(v0) + i for i in f) for f in fs])
    me.materials.append(m)
    return me


def SL_tuft(rng, m, n, h):
    import seawall as SW
    return SW.blade_tuft(rng, m, n, h)


def board_wall(items, x0, x1, y, z0, z1, h=0.165, d=0.030):
    """Clapboards that overlap: each one leans out a little at the foot."""
    n = max(1, round((z1 - z0) / h))
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        items.append((tr(((x0 + x1) / 2, y - 0.008 - 0.0009 * (k % 2), (a + b) / 2 + 0.008)) @ rot(-0.085, 4, "X"), (x1 - x0, d, b - a + 0.018)))


class Cottage:
    """An old beach house on stilts: clapboards, a deep porch towards the sea, a stair, a shingled roof. kind 0/1 plain, 2 the door I knock on (with a room behind it), 3 the last house (open door, a lit wall inside).
    state("ok" | "gone" | None)."""
    WD, Y0, Y1, HT = 7.4, 2.4, 8.4, 2.62

    def __init__(self, m, x, key, seed, kind=0):
        r = self.root = H.empty("st_house", None, (x, 0, G0))
        self.kind, rg = kind, random.Random(seed)
        w, y0, y1, h, z = self.WD / 2, self.Y0, self.Y1, self.HT, FL
        self.dx = 0.95                                          # the door
        cl, tw, dk, pl, sh = [], [], [], [], []
        T = lambda c, s, q=None: (tr(c) @ (q or Matrix.Identity(4)), s)    # noqa: E731
        dw, dh = (0.50, 2.10) if kind != 3 else (0.50, 2.10)
        holes = [(self.dx - dw, self.dx + dw, 0.0, dh), (-2.75, -0.95, 0.80, 2.05), (2.10, 3.10, 0.80, 2.05)]
        cuts = sorted({-w, w, *[q for a in holes for q in a[:2]]})
        for a, b in zip(cuts, cuts[1:]):                        # the front, with holes
            hs = [q for q in holes if q[0] <= a + 1e-6 and q[1] >= b - 1e-6]
            zz = [(0, h)] if not hs else [p for p in ((0, hs[0][2]), (hs[0][3], h)) if p[1] - p[0] > 0.02]
            for c, e_ in zz:
                board_wall(cl, a, b, y0, z + c, z + e_)
        for s in (-1, 1):                                       # the sides and the back
            n = round(h / 0.165)
            for k in range(n):
                cl.append(T((s * (w + 0.008), (y0 + y1) / 2, z + h * (k + 0.5) / n + 0.008), (0.030, y1 - y0, h / n + 0.018), rot(s * -0.085, 4, "Y")))
            for k in range(8):                                  # gable
                u = (k + 0.5) / 8
                cl.append(T((s * (w + 0.008), (y0 + y1) / 2 - 0.0, z + h + 1.75 * u), (0.030, (y1 - y0) * (1 - u) + 0.05, 1.75 / 8 + 0.018), rot(s * -0.085, 4, "Y")))
            tw += [T((s * (w + 0.020), y, z + h / 2), (0.075, 0.13, h + 0.04)) for y in (y0 + 0.02, y1 - 0.02)]
            for y in (4.1, 6.6):                                # side windows
                tw += [T((s * (w + 0.030), y, z + 1.42), (0.040, 0.96, 1.32))]
                sh.append(((s * (w + 0.053), y, z + 1.42), (0.010, 0.80, 1.16)))
        board_wall(cl, -w, w, y1 + 0.02, z, z + h)
        for i, (a, b, c, e_) in enumerate(holes):               # frames
            for q in (a - 0.045, b + 0.045):
                tw.append(T((q, y0 - 0.030, z + (c + e_) / 2), (0.10, 0.060, e_ - c)))
            tw.append(T(((a + b) / 2, y0 - 0.034, z + e_ + 0.055), (b - a + 0.26, 0.074, 0.12)))
            if i:
                tw.append(T(((a + b) / 2, y0 - 0.050, z + c - 0.030), (b - a + 0.26, 0.110, 0.055)))
                tw.append(T(((a + b) / 2, y0 + 0.004, z + (c + e_) / 2), (b - a, 0.030, 0.035)))
                tw += [T((a + (b - a) * u, y0 + 0.004, z + (c + e_) / 2), (0.030, 0.026, e_ - c)) for u in ((0.5,) if b - a < 1.4 else (0.333, 0.667))]
        # the porch: boards, posts, rail, a shed roof
        n = 17
        for k in range(n):
            dk.append(T((0, 0.02 + (y0 - 0.02) * (k + 0.5) / n, z - 0.020), (2 * w + 0.30, (y0 - 0.02) / n - 0.010, 0.038)))
        dk.append(T((0, 0.05, z - 0.13), (2 * w + 0.28, 0.05, 0.19)))
        self.sx = -1.80                                         # the stair
        for q in (-w - 0.02, -w + 1.12, -0.90, 1.40, w + 0.02):
            tw.append(T((q, 0.10, z + 1.20), (0.105, 0.105, 2.40)))
        for a, b in ((-w, -w + 1.12), (-0.90, 1.40), (1.40, w)):
            tw += [T(((a + b) / 2, 0.10, z + 0.90), (b - a, 0.075, 0.045)), T(((a + b) / 2, 0.10, z + 0.12), (b - a, 0.055, 0.045))]
            c = max(3, round((b - a) / 0.135))
            tw += [T((a + (b - a) * (k + 0.5) / c, 0.10, z + 0.51), (0.028, 0.028, 0.75)) for k in range(c)]
        for k in range(8):                                      # eight steps down to the sand
            dk.append(T((self.sx, -0.10 - 0.27 * k, z - 0.17 - 0.170 * k), (1.36, 0.285, 0.045)))
        for s in (-1, 1):
            q = rot(math.atan2(0.170, 0.27), 4, "X")
            tw.append(T((self.sx + s * 0.72, -1.12, z - 0.90), (0.05, 2.78, 0.22), q))
            tw.append(T((self.sx + s * 0.72, -1.12, z + 0.16), (0.07, 2.70, 0.045), q))
            tw += [T((self.sx + s * 0.72, y, z + 0.63 * y - 0.42), (0.07, 0.07, 1.26)) for y in (-0.85, -2.28)]
        tw.append(T((0, 0.10, z + 2.47), (2 * w + 0.36, 0.12, 0.17)))
        dk.append(T((0, 1.22, z + 2.70), (2 * w + 0.24, y0 + 0.02, 0.030), rot(0.10, 4, "X")))
        a_ = BZ.boxes("st_clap", cl, m[key], r)
        b_ = BZ.boxes("st_trimb", tw, m["trimw"], r)
        c_ = BZ.boxes("st_decks", dk, m["deck"], r)
        for o in (b_,):
            q = o.modifiers.new("b", "BEVEL")
            q.width, q.segments = 0.004, 1
        self.house = [a_, b_, c_]
        for i, (c, s) in enumerate(sh):
            self.house.append(bx("st_wing", c, s, m["win_"] if (kind != 2 and rg.random() < 0.5) else m["nightg"], r, 0.0))
        # the roof
        L = w + 0.42
        ym, zt = (y0 + y1) / 2, z + h + 1.86
        rf = []
        for s, ye in ((-1, y0 - 0.42), (1, y1 + 0.42)):
            ze = z + h - 0.02 - 0.05
            nn = 15
            for k in range(nn):                                 # rows of shingles
                u = (k + 0.5) / nn
                y, zz = ye + (ym - ye) * u, ze + (zt - ze) * u
                an = math.atan2(zt - ze, ym - ye) if s < 0 else math.atan2(zt - ze, ym - ye) - PI
                rf.append(T((0, y, zz + 0.012 * (k % 2)), (2 * L, math.hypot(ym - ye, zt - ze) / nn + 0.05, 0.035), rot(an - 0.05 * (1 if s < 0 else -1), 4, "X")))
        for k in range(8):                                      # and on the porch
            u = (k + 0.5) / 8
            rf.append(T((0, -0.40 + (y0 + 0.44) * u, z + 2.60 + 0.42 * u), (2 * w + 0.62, (y0 + 0.44) / 8 + 0.07, 0.032), rot(math.atan2(0.42, y0 + 0.44) - 0.05, 4, "X")))
        rf.append(T((0, ym, zt + 0.02), (2 * L, 0.16, 0.05)))
        self.house.append(BZ.boxes("st_roofs", rf, m["shing"], r))
        # stilts
        px = [-w + 0.15, -w / 2, 0.0, w / 2, w - 0.15]
        py = [0.18, y0 + 0.1, 5.2, y1 - 0.15]
        pl = [T((a, b, z / 2 - 0.55), (0.24, 0.24, z + 1.05)) for a in px for b in py]
        self.house.append(BZ.boxes("st_piles", pl, m["pile"], r))
        go = []                                                 # what the sea leaves of a house
        for a in px:
            for b in py:
                q = rg.random()
                if q < 0.12:
                    continue
                tall = z * (rg.uniform(0.35, 1.0) if q < 0.7 else rg.uniform(1.0, 1.35)) + 0.6
                go.append(T((a, b, -0.6), (0.24, 0.24, 0.01)))
                e_ = rot(rg.uniform(-0.09, 0.09), 4, "X") @ rot(rg.uniform(-0.09, 0.09), 4, "Y")
                go[-1] = (tr((a, b, -0.6)) @ e_ @ tr((0, 0, tall / 2)), (0.24, 0.24, tall))
        for _ in range(2):
            q = rg.choice(px[:-1])
            go.append(T((q + w / 4, rg.choice(py), z * 0.78), (w / 2 + 0.3, 0.09, 0.20), rot(rg.uniform(-0.22, 0.22), 4, "Y")))
        for a in (-2.0, 1.6):
            self.house += [bx("st_wingb", (a, y1 + 0.052, z + 1.42), (0.96, 0.03, 1.32), m["trimw"], r, 0.0), bx("st_wingb", (a, y1 + 0.070, z + 1.42), (0.80, 0.02, 1.16), m["win_"], r, 0.0)]
        self.ruin = [BZ.boxes("st_ruin", go, m["pile"], r)]
        for o in self.ruin[0].data.polygons:
            o.use_smooth = False
        if kind in (0, 1):                                      # windows and the door, seen from far away
            lit = m["win_"] if kind else m["nightg"]
            for a, b, c, e_ in holes[1:]:
                self.house.append(bx("st_wing", ((a + b) / 2, y0 + 0.035, z + (c + e_) / 2), (b - a, 0.01, e_ - c), lit, r, 0.0))
            self.house.append(bx("st_door", (self.dx, y0 + 0.02, z + dh / 2), (2 * dw, 0.04, dh), m["teald"] if seed % 2 else m["towc"], r, 0.004))
        else:
            self._inside(m, holes)
        for q in (2.35, 3.05) if kind != 2 else (2.45,):        # rocking chairs
            self.house += rocker(m, r, (q, 1.15, z), rg.uniform(-0.25, 0.25), "teald" if kind == 3 else "rockw")
        self.all = self.house + self.ruin
        self.state(None)

    def _inside(self, m, holes):
        x_ = self.root.location.x
        r, z, y0, w = self.root, FL, self.Y0, self.WD / 2
        yb, h = y0 + 4.6, self.HT
        ob = self.house
        for a, b, c, e_ in holes[1:]:                           # curtains behind the panes
            ob.append(bx("st_glass", ((a + b) / 2, y0 + 0.030, z + (c + e_) / 2), (b - a, 0.004, e_ - c), m["pane"], r, 0.0))
            n0 = set(bpy.data.objects)
            for s in (-1, 1):
                x = a if s < 0 else b
                BL.curtain("st_cur", *sorted((x - s * 0.02, x - s * 0.36)), y0 + 0.13, z + c - 0.12, z + e_ + 0.05, m["towe"] if self.kind == 2 else m["towb"], r)
            ob += [o for o in set(bpy.data.objects) - n0 if o.type != "EMPTY"]
        ob.append(Q.plane("st_flo", -w + 0.03, w - 0.03, y0 - 0.02, yb, z - 0.005, m["sfloor"], 2, 2, r))
        ob.append(bx("st_ceil", (0, (y0 + yb) / 2, z + h - 0.02), (2 * w - 0.1, yb - y0, 0.03), m["sbead"], r, 0.0))
        it = []                                                 # narrow white boards on the walls
        T = lambda c, s: (tr(c), s)    # noqa: E731
        n = 60
        for k in range(n):
            it.append(T((-w + 0.05 + (2 * w - 0.1) * (k + 0.5) / n, yb + 0.002 * (k % 2), z + h / 2), ((2 * w - 0.1) / n - 0.006, 0.03, h)))
        for s in (-1, 1):
            for k in range(36):
                it.append(T((s * (w - 0.05 + 0.002 * (k % 2)), y0 + 0.04 + (yb - y0 - 0.04) * (k + 0.5) / 36, z + h / 2), (0.03, (yb - y0) / 36 - 0.006, h)))
        for a, b in ((-w, holes[1][0]), (holes[1][1], holes[0][0]), (holes[0][1], holes[2][0]), (holes[2][1], w)):
            it.append(T(((a + b) / 2, y0 + 0.055, z + h / 2), (b - a - 0.02, 0.03, h)))
        for a, b, c, e_ in holes:
            if c > 0:
                it.append(T(((a + b) / 2, y0 + 0.055, z + c / 2), (b - a, 0.03, c)))
            it.append(T(((a + b) / 2, y0 + 0.055, z + (e_ + h) / 2), (b - a, 0.03, h - e_)))
        ob.append(BZ.boxes("st_bead", it, m["sbead"], r))
        ob.append(bx("st_dark", (0, yb + 0.05, z + h / 2), (2 * w - 0.05, 0.02, h), m["nightg"], r, 0.0))
        dx = self.dx
        lf = self.leaf = H.empty("st_leaf", r, (dx - 0.485, y0 + 0.020, z))      # the door leaf: a frame round one big pane
        fr = [T((0.485 - 0.435, 0, 1.045), (0.100, 0.042, 2.08)), T((0.485 + 0.435, 0, 1.045), (0.100, 0.042, 2.08)), T((0.485, 0, 0.17), (0.77, 0.040, 0.33)), T((0.485, 0, 2.02), (0.77, 0.040, 0.13))]
        ob.append(BZ.boxes("st_dfr", fr, m["teald"] if self.kind == 2 else m["trimw"], lf))
        q = ob[-1].modifiers.new("b", "BEVEL")
        q.width, q.segments = 0.004, 2
        ob.append(bx("st_dgl", (0.485, 0.0, 1.145), (0.774, 0.004, 1.622), m["pane"], lf, 0.0))
        self.glass = ob[-1]
        ob.append(lathe("st_knob", [(0.0, -0.070), (0.020, -0.068), (0.029, -0.052), (0.022, -0.036), (0.010, -0.030), (0.010, -0.018), (0.028, -0.014), (0.028, 0.0)], m["brassk"], lf, (0, 0, 0), 30, False))
        ob[-1].matrix_local = tr((0.485 + 0.435, 0, 0.98)) @ rot(-PI / 2, 4, "X")
        ob[-1].matrix_local = tr((0.485 + 0.435, -0.020, 0.98)) @ rot(PI / 2, 4, "X") @ Matrix.Scale(-1, 4, (0, 0, 1))
        if self.kind == 2:                                      # supper
            t = self.table = V3((0.93, y0 + 2.15, z))
            for a in (0, PI / 2, PI, -PI / 2):
                e_ = tr(t) @ rot(a, 4, "Z")
                for sx in (-0.17, 0.17):
                    for sy in (0.58, 0.90):
                        ob.append(bx("st_chl", (0, 0, 0), (0.032, 0.032, 0.45 if sy < 0.9 else 0.92), m["p_white"], r, 0.0))
                        ob[-1].matrix_local = e_ @ tr((sx, sy, 0.225 if sy < 0.9 else 0.46))
                ob.append(bx("st_chs", (0, 0, 0), (0.40, 0.38, 0.035), m["p_white"], r, 0.01))
                ob[-1].matrix_local = e_ @ tr((0, 0.74, 0.455))
                for zz in (0.62, 0.74, 0.86):
                    ob.append(bx("st_chb", (0, 0, 0), (0.36, 0.018, 0.055), m["p_white"], r, 0.004))
                    ob[-1].matrix_local = e_ @ tr((0, 0.905, zz))
            rows = []
            for zz, k in ((0.52, 1.0), (0.735, 0.985), (0.744, 0.97), (0.746, 0.90)):
                rows.append([(t.x + math.copysign(abs(C(a)) ** 0.42, C(a)) * 0.62 * (k + (0.02 * S(11 * a) if zz < 0.6 else 0)), t.y + math.copysign(abs(S(a)) ** 0.42, S(a)) * 0.62 * (k + (0.02 * S(11 * a) if zz < 0.6 else 0)), t.z + zz) for a in [2 * PI * i / 120 for i in range(120)]])
            ob.append(D.loft("st_cloth", rows, m["check"], r))
            bw = [(0.0, 0.752), (0.10, 0.752), (0.152, 0.80), (0.160, 0.84), (0.152, 0.84), (0.10, 0.775), (0.0, 0.770)]
            ob.append(lathe("st_bowl", bw, m["bluek"], r, (t.x, t.y, t.z), 48, False))
            for k in range(9):
                a = k * 2.4
                o = lathe("st_cob", [(0.0, -0.085), (0.016, -0.080), (0.022, -0.04), (0.023, 0.03), (0.013, 0.08), (0.0, 0.088)], m["corn"], r, (0, 0, 0), 16, False)
                o.matrix_local = tr((t.x + 0.060 * C(a) * (k > 1), t.y + 0.060 * S(a) * (k > 1), t.z + 0.815 + 0.020 * (k < 4) + 0.012 * (k % 3))) @ rot(a, 4, "Z") @ rot(1.35, 4, "Y")
                ob.append(o)
            for a in (0, PI / 2, -PI / 2, PI):
                p = (t.x + 0.40 * S(a), t.y - 0.40 * C(a), t.z + 0.747)
                ob.append(lathe("st_plat", [(0.0, 0.004), (0.075, 0.004), (0.115, 0.018), (0.118, 0.016), (0.075, 0.0), (0.0, 0.0)], m["plate_"], r, p, 40, False))
                ob.append(lathe("st_cup", [(0.0, 0.004), (0.030, 0.004), (0.036, 0.10), (0.033, 0.10), (0.028, 0.012), (0.0, 0.012)], m["towc"], r, (p[0] + 0.15 * C(a), p[1] + 0.15 * S(a), p[2]), 26, False))
            ob.append(lathe("st_shade", [(0.045, 0.30), (0.06, 0.29), (0.20, 0.10), (0.262, 0.0), (0.256, 0.0), (0.19, 0.105), (0.05, 0.285)], m["teald"], r, (t.x, t.y, z + 1.62), 56, False))
            ob.append(lathe("st_bulbo", [(0.0, -0.05), (0.035, -0.035), (0.05, 0.0), (0.035, 0.035), (0.0, 0.05)], m["bulbg"], r, (t.x, t.y, z + 1.70), 24, False))
            ob.append(D.tube("st_cord", [V3((t.x, t.y, z + 1.90)), V3((t.x, t.y, z + h - 0.03))], 0.005, m["nightg"], r))
            for x, zz, a, b, k in ((-1.2, 1.55, 0.62, 0.46, "towb"), (-0.35, 1.62, 0.34, 0.42, "p_coral"), (2.35, 1.55, 0.50, 0.62, "p_sun")):     # pictures
                ob += [bx("st_pic", (x, yb - 0.035, z + zz), (a + 0.08, 0.03, b + 0.08), m["trimw"], r, 0.004), bx("st_pic", (x, yb - 0.053, z + zz), (a, 0.01, b), m[k], r, 0.0)]
            self.lampat = V3((x_ + t.x, t.y, G0 + z + 1.62))
        else:                                                   # the last house: hooks for keys, a map of the island, a lamp on a chest
            self.hooks = V3((LAST + dx + 0.93, y0 + 0.075, G0 + z + 1.42))
            for x, zz, a, b, k in ((0.35, 1.55, 0.80, 0.56, "towd"), (1.62, 1.60, 0.44, 0.56, "p_aqua")):
                ob += [bx("st_pic", (x, yb - 0.035, z + zz), (a + 0.08, 0.03, b + 0.08), m["trimw"], r, 0.004), bx("st_pic", (x, yb - 0.053, z + zz), (a, 0.01, b), m[k], r, 0.0)]
            ob.append(bx("st_chest", (0.95, yb - 0.26, z + 0.42), (1.30, 0.44, 0.84), m["p_aqua"], r, 0.012))
            ob.append(lathe("st_lbase", [(0.0, 0.0), (0.075, 0.0), (0.085, 0.10), (0.05, 0.20), (0.016, 0.26), (0.016, 0.34)], m["p_coral"], r, (1.32, yb - 0.26, z + 0.84), 32))
            ob.append(lathe("st_lshade", [(0.10, 0.52), (0.17, 0.30), (0.166, 0.30), (0.096, 0.52)], m["bulbg"], r, (1.32, yb - 0.26, z + 0.84), 40, False))
            self.lampat = V3((x_ + 1.32, yb - 0.55, G0 + z + 1.35))

    def open(self, a):
        if self.kind > 1:
            self.leaf.rotation_euler.z = a

    def state(self, k="ok"):
        for o in self.house:
            o.hide_render = k != "ok"
        for o in self.ruin:
            o.hide_render = k != "gone"


def rocker(m, par, at, turn, key):
    e = H.empty("st_rock", par, at)
    e.rotation_euler.z = turn
    it = []
    T = lambda c, s, q=None: (tr(c) @ (q or Matrix.Identity(4)), s)    # noqa: E731
    bk = rot(-0.20, 4, "X")
    for s in (-1, 1):
        it += [T((s * 0.27, -0.20, 0.36), (0.035, 0.035, 0.60)), T((s * 0.27, -0.02, 0.665), (0.075, 0.50, 0.024)), T((s * 0.25, 0.26, 0.72), (0.035, 0.035, 1.02), bk)]
        for k in range(12):                                     # runners
            a = -0.62 + 1.24 * (k + 0.5) / 12
            it.append(T((s * 0.27, 0.02 + 0.80 * S(a), 0.82 - 0.80 * C(a)), (0.034, 0.095, 0.030), rot(a, 4, "X")))
    for k in range(7):
        it.append(T((0, -0.20 + 0.070 * k, 0.42 - 0.008 * k), (0.50, 0.060, 0.018)))
    for k in range(6):
        it.append(T((-0.19 + 0.076 * k, 0.275, 0.76), (0.046, 0.014, 0.62), bk))
    it.append(T((0, 0.345, 1.10), (0.54, 0.024, 0.12), bk)), it.append(T((0, 0.225, 0.47), (0.50, 0.024, 0.06), bk))
    return [BZ.boxes("st_rocker", it, m[key], e)]


# ---------------------------------------------------------------- water that moves
class Sheet:
    """A sheet of water on a fixed net of points. put(z, foam)."""

    def __init__(self, name, xs, ys, m, par=None):
        self.X, self.Y = np.meshgrid(xs, ys)
        nx, ny = len(xs), len(ys)
        self.o = V.grid(name, nx, ny, lambda u, v: (self.X.ravel(), self.Y.ravel(), 0 * u), m)
        self.o.parent = par
        self.at = self.o.data.attributes.new("foam", "FLOAT", "POINT")
        self.P = np.stack([self.X.ravel(), self.Y.ravel(), 0 * self.X.ravel()], 1).astype(np.float32)

    def put(self, z, foam):
        self.P[:, 2] = z.ravel()
        self.o.data.vertices.foreach_set("co", self.P.ravel())
        self.at.data.foreach_set("value", foam.ravel().astype(np.float32))
        self.o.data.update()
        self.o.hide_render = False

    def hide(self):
        self.o.hide_render = True


def _wob(x, s=0.0):
    return np.sin(0.31 * x + s) + 0.6 * np.sin(0.83 * x + 1.7 * s + 1) + 0.35 * np.sin(1.9 * x - s)


class Sea:
    """The sea in front of the beach. set(t, a): a = 1 rollers that break, 0 a mirror."""

    def __init__(self, m):
        self.m = m
        ux = np.linspace(-1, 1, 300)
        xs = 10 * ux + 330 * np.sign(ux) * np.abs(ux) ** 3.2
        uy = np.linspace(0, 1, 330)
        ys = -20.0 - 46 * uy - 760 * uy ** 5.0
        self.s = Sheet("st_seas", xs + 4, ys[::-1], m["seaw"])
        self.co = _wob(self.s.X)
        self.hide()

    def hide(self):
        self.s.hide()

    def set(self, t, a=1.0, rough=1.0, level=0.0, foam=1.0):
        X, Y = self.s.X, self.s.Y
        L, v = 12.0, 2.3                                        # from crest to crest, and how fast they come
        y = Y + 0.55 * self.co                                  # no crest is straight
        q = np.mod(y - v * t, L) / L                            # 0 at the crest … 1 just in front of the next one
        num = np.floor((y - v * t) / L)
        big = 0.80 + 0.35 * np.sin(num * 2.1)                   # some are bigger
        amp = np.interp(Y, (-240, -80, -52, -41, -35, -30), (0.10, 0.20, 0.52, 0.40, 0.13, 0.05)) * big
        crest = np.exp(-(np.minimum(q, 1 - q) * L / np.where(q < 0.5, 0.75, 2.3)) ** 2)
        z = a * amp * (crest - 0.16) + a * 0.075 * np.sin(2 * PI * (t / 5.2) + 0.12 * X) * np.interp(Y, (-44, -30), (0.0, 1.0))
        broke = np.interp(Y, (-49, -44), (0.0, 1.0))
        d = (1 - q) * L                                         # metres behind the crest that has passed
        f = np.clip(broke * np.maximum(1.10 * np.exp(-(q * L / 0.55) ** 2), 0.66 * np.exp(-d / 1.5)), 0, 1)
        edge = np.interp(Y, (-32.2, -30.6), (0, 0.62))          # the last lace on the sand
        f = np.maximum(f, edge * (0.7 + 0.3 * np.sin(2 * PI * t / 5.2 + 0.12 * X)))
        self.s.put(z + level, np.clip(f * a * foam, 0, 1))
        self.m["seaW"][0].default_value, self.m["seaW"][1].default_value = 0.10 * t, 0.35 * t
        self.m["seaB"].default_value = 0.02 + 0.55 * a * rough
        self.m["seaA"].default_value = (0.012, 0.060, 0.062, 1)


class Flood:
    """The sea where it does not belong. street(t, front): it comes up between the houses as far as y = front. part(t, x, y): it goes round whoever stands at x, y, and round his house."""

    def __init__(self, m):
        self.m = m
        self.a = Sheet("st_flooda", np.linspace(-13, 13, 210), np.linspace(-34, 20, 440), m["seaw"])
        self.b = Sheet("st_floodb", np.linspace(LAST - 17, LAST + 17, 260), np.linspace(-46, 14, 420), m["seaw"])
        self.ga = gz(self.a.X.ravel(), self.a.Y.ravel()).reshape(self.a.X.shape)
        self.gb = gz(self.b.X.ravel(), self.b.Y.ravel()).reshape(self.b.X.shape)
        self.hide()

    def hide(self):
        self.a.hide(), self.b.hide()

    def _ripple(self, t):
        self.m["seaW"][0].default_value, self.m["seaW"][1].default_value = 0.35 * t, 0.9 * t
        self.m["seaB"].default_value = 0.42
        self.m["seaA"].default_value = (0.010, 0.030, 0.036, 1)

    def street(self, t, front):
        X, Y, g = self.a.X, self.a.Y, self.ga
        fr = front + 0.55 * np.sin(0.55 * X + 0.9 * t) + 0.28 * np.sin(1.7 * X - 1.6 * t) - 0.055 * X ** 2 * 0.35
        d = fr - Y                                              # metres behind the front
        dep = 0.17 * np.sqrt(np.clip(d / 0.55, 0, 1)) + 0.034 * np.clip(d, 0, 22)
        wv = 0.055 * np.sin(1.25 * (Y - 2.6 * t) + 0.8 * np.sin(0.5 * X)) + 0.030 * np.sin(2.9 * (Y - 2.1 * t) + 1.3 * X)
        base = np.maximum(g, 1.26) if False else np.where(Y > -10, 1.30, 1.30)
        z = np.where(d > 0, base + dep + wv * np.clip(d / 1.5, 0, 1), g - 0.25)
        f = np.where(d > 0, np.maximum(np.exp(-d / 0.75), 0.60 * np.clip(np.sin(1.25 * (Y - 2.6 * t) + 0.8 * np.sin(0.5 * X)), 0, 1) ** 3 * np.clip(1 - d / 26, 0.35, 1)), 0)
        self.a.put(z, f)
        self._ripple(t)
        return lambda x, y: self.level(t, front, x, y)

    @staticmethod
    def level(t, front, x, y):
        d = front + 0.55 * S(0.55 * x + 0.9 * t) + 0.28 * S(1.7 * x - 1.6 * t) - 0.055 * x ** 2 * 0.35 - y
        if d <= 0:
            return None
        return 1.30 + 0.17 * math.sqrt(min(1, d / 0.55)) + 0.034 * min(d, 22) + (0.055 * S(1.25 * (y - 2.6 * t) + 0.8 * S(0.5 * x)) + 0.030 * S(2.9 * (y - 2.1 * t) + 1.3 * x)) * min(1, d / 1.5)

    def part(self, t, x0, y0, k=1.0, deep=0.95):
        """k: how far it has already gone round the house."""
        X, Y, g = self.b.X - x0, self.b.Y, self.gb
        yb = y0 - 0.95 + X ** 2 / 9.5                           # a bow: a parabola with him in its middle
        d = (yb - Y) / np.sqrt(1 + (X / 4.75) ** 2)             # metres outside it
        end = -7.0 + 24 * k                                     # how far inland the arms have run
        d = np.where(Y > end, d - (Y - end) * 0.8, d)
        s = np.sqrt(np.clip(d / 0.7, 0, 1))
        run = np.sign(X) * 0 + np.abs(X) + 0.35 * Y             # it streams outward along the bow
        rim = 0.40 * np.exp(-((d - 0.55) / 0.55) ** 2) * np.interp(np.abs(X), (0, 9, 17), (1.0, 0.62, 0.35))
        wv = 0.15 * np.sin(0.80 * (Y - 3.2 * t) + 0.9 * np.sin(0.4 * X)) + 0.05 * np.sin(2.6 * (run - 3.0 * t))
        z = np.where(d > 0, 1.30 + deep * s + rim + wv * np.clip(d / 2.2, 0, 1), g - 0.25)
        lace = np.clip(np.sin(2.6 * (run - 3.0 * t)) * 0.5 + 0.5, 0, 1)
        f = np.where(d > 0, np.maximum(np.exp(-((d - 0.35) / 0.75) ** 2) * (0.72 + 0.28 * lace), 0.62 * np.clip(np.sin(0.80 * (Y - 3.2 * t) + 0.9 * np.sin(0.4 * X)), 0, 1) ** 3), 0)
        self.b.put(z, f)
        self._ripple(t)


# ---------------------------------------------------------------- the island
def slab_sky(name, x0, x1, y, z0, z1, m):
    return V.grid(name, 2, 2, lambda u, v: (x0 + (x1 - x0) * u, y + 0 * u, z0 + (z1 - z0) * v), m)


class Island:
    """Everything that stands still. set(on, houses "ok" | "gone" | "one" | None, road, lamps 0..1)."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("st_land")
        ux = np.linspace(-1, 1, 430)
        xs = 64 * ux + 72 * np.sign(ux) * np.abs(ux) ** 5
        ys = np.concatenate([np.linspace(-320, -70, 12)[:-1], np.linspace(-70, -34, 40)[:-1], np.linspace(-34, 26, 330)[:-1], 26 + 150 * np.linspace(0, 1, 200) ** 1.5])
        X, Y = np.meshgrid(xs, ys)
        Z = gz(X.ravel(), Y.ravel())
        o = self.ground = V.grid("st_ground", len(xs), len(ys), lambda u, v: (X.ravel(), Y.ravel(), Z), m["sand_"])
        o.parent = r
        x, y = X.ravel(), Y.ravel()
        road = np.maximum(np.clip((8.5 - np.abs(y - 15.0) * 3.0) / 2.0, 0, 1), np.clip((2.35 - np.abs(x)) / 0.35, 0, 1) * np.clip((y + 9.5) / 1.5, 0, 1) * (y < 20))
        wet = np.clip((-0.02 - (y + 25.6) * 0.42 + 0.35 * V.nz(x, x * 0, 0.4, 2)), 0, 1)
        mud = _sm((y - 21.5) / 3.0)
        self.att = {}
        for k, v in dict(road=road, wet=wet, mud=mud).items():
            at = o.data.attributes.new(k, "FLOAT", "POINT")
            at.data.foreach_set("value", v.astype(np.float32))
            self.att[k] = (at, v.astype(np.float32))
        self.w0 = 1.0
        # the road across the marsh
        def dam(u, v):
            a, b = -4.4 + 8.8 * u, 18.0 + 158 * v
            return a, b, 1.312 - 1.25 * _sm((np.abs(a) - 2.7) / 1.6)
        q = self.dam = V.grid("st_dam", 45, 220, dam, m["sand_"])
        q.parent = r
        at = q.data.attributes.new("road", "FLOAT", "POINT")
        at.data.foreach_set("value", (np.clip((2.75 - np.abs(np.tile(np.linspace(-4.4, 4.4, 45), 220))) / 0.3, 0, 1)).astype(np.float32))
        n = np.random.default_rng(3)
        dash = [(tr((0, 21 + 4.2 * k, 1.318)), (0.10, 1.9, 0.004)) for k in range(36)]
        self.dash = BZ.boxes("st_dash", dash, m["towc"], r)
        self.water = Q.plane("st_creek", -140, 140, 20, 178, MARSH, m["creek"], 2, 2, r)
        # sea oats on the dunes, marsh grass behind
        me = oats(rng, m["oat"])
        P = np.stack([n.uniform(-100, 100, 9000), n.uniform(-12.6, -4.6, 9000)], 1)
        z = gz(P[:, 0], P[:, 1])
        self.oat = W.scatter("st_oat", me, [(a, b, c - 0.03, n.uniform(0.75, 1.25), n.uniform(0, 6.28)) for (a, b), c in zip(P, z) if c > 1.62 + 0.25 * n.random()])
        P = np.stack([n.uniform(-100, 100, 1500), n.uniform(9.6, 11.6, 1500)], 1)
        self.oat2 = W.scatter("st_oatb", me, [(a, b, G0 - 0.03, n.uniform(0.35, 0.7), n.uniform(0, 6.28)) for a, b in P if abs(a) > 3.4])
        me = SL_tuft(rng, m["spart"], 20, 0.95)
        P = np.concatenate([np.stack([n.uniform(-24, 24, 15000), 22 + 60 * n.random(15000) ** 1.3], 1), np.stack([n.uniform(26, 84, 21000), n.uniform(23, 84, 21000)], 1), np.stack([n.uniform(-95, 100, 9000), n.uniform(80, 170, 9000)], 1)])
        z = gz(P[:, 0], P[:, 1])
        self.gr = [(a, b, c - 0.04, n.uniform(0.7, 1.2) * (1.0 if b < 80 else 1.9), n.uniform(0, 6.28)) for (a, b), c in zip(P, z) if c > 0.19]
        on_ = [g for g in self.gr if abs(g[0]) < 4.3]
        self.grass = W.scatter("st_grass", me, [g for g in self.gr if abs(g[0]) >= 4.3])
        self.grass2 = W.scatter("st_grassb", me, on_)           # where the road will be one day
        for q in (self.oat, self.oat2, self.grass, self.grass2):
            q.parent = r
        # trees at the far end of the marsh
        def far(u, v):
            a = -260 + 520 * u
            h = 7.5 + 3.5 * V.nz(a, a * 0, 0.035, 4) + 1.7 * V.nz(a, a * 0, 0.19, 7) + 0.9 * V.nz(a, a * 0, 0.9, 9)
            return a, np.full_like(a, 176.0), -0.5 + v * (h + 0.5)
        self.trees = V.grid("st_far", 700, 2, far, m["bushs"])
        self.trees.parent = r
        self.houses = [Cottage(m, x, k, 7 + i, kind) for i, (x, k, kind) in enumerate(ROW)]
        self.hook, self.last = self.houses[3], self.houses[7]
        self.more = [Cottage(m, x, k, 31 + i, 0) for i, (x, k) in enumerate(((44.2, "p_mint"), (73.5, "p_coral")))]    # two more that only the morning shows, or what is left of them
        # lamps along the lane
        it, self.lampp = [], []
        for y in (-3.6, 4.4, 12.0):
            for s in (-1, 1):
                it += [(tr((s * 3.15, y, G0 + 1.75)), (0.13, 0.13, 3.7)), (tr((s * 2.86, y, G0 + 3.42)), (0.70, 0.07, 0.07))]
                self.lampp.append(V3((s * 2.55, y, G0 + 3.28)))
        self.poles = BZ.boxes("st_poles", it, m["pile"], r)
        self.bulbs, self.halos = [], []
        for i, p in enumerate(self.lampp):
            q, k = V.emit(f"st_lamp{i}", (1.0, 0.72, 0.36), 0.0)
            o = lathe("st_lampb", [(0.0, -0.10), (0.055, -0.07), (0.075, 0.0), (0.055, 0.05), (0.0, 0.06)], q, r, tuple(p), 18, False)
            c = lathe("st_lampc", [(0.0, 0.07), (0.20, 0.0), (0.21, -0.012), (0.0, 0.055)], m["zincs"], r, (p.x, p.y, p.z + 0.04), 24, False)
            li = BZ.lamp("st_laml", "POINT", (1.0, 0.70, 0.36), 0.0, 0.08)
            li.location = p - V3((0, 0, 0.12))
            self.bulbs.append((k, li)), self.halos.append(HU.halo(f"st_lh{i}", (1.0, 0.66, 0.30)))
            self.poles_ = (o, c)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.fixed = [o for o in self.obs if not o.name.endswith("_one") and "_one." not in o.name]
        self.set(False)

    def lampset(self, k, cam):
        """k: one number for each of the six lamps, 0..1 (front pair, middle pair, back pair)."""
        for (q, li), h, p, v in zip(self.bulbs, self.halos, self.lampp, k):
            q.inputs["Emission Strength"].default_value, li.data.energy = 0.05 + 7 * v, 95 * v
            h(tuple(p), cam, 1.25, 0.42 * v) if v > 0.01 else h((0, 0, -300), (0, 0, 0), 1, 0)

    def set(self, on=True, houses="ok", road=True, t=0.0, wind=1.0, wet=1.0, wink=1.6):
        for o in self.fixed:
            o.hide_render = not on
        for o in (self.dam, self.dash):
            o.hide_render = not (on and road)
        self.grass2.hide_render = self.grass2.children[0].hide_render = not on or road
        for q in self.more:
            q.state("gone" if on and houses == "one" else None)
        for i, q in enumerate(self.houses):
            q.state((dict(one="ok" if i == 7 else "gone", first="ok" if i == 7 else None).get(houses, houses) if isinstance(houses, str) else "ok" if i in houses else None) if on else None)
        if not on or not road:
            for h in self.halos:
                h((0, 0, -300), (0, 0, 0), 1, 0)
            for _, li in self.bulbs:
                li.data.energy = 0.0
        if not road:
            for o in (self.poles,):
                o.hide_render = True
            for o in self.obs:
                if o.name.startswith(("st_lampb", "st_lampc")):
                    o.hide_render = True
        self.m["wink"].inputs["Emission Strength"].default_value = wink
        self.m["creekW"].default_value = 0.08 * t
        for g, k in ((self.oat, 1.0), (self.oat2, 1.0), (self.grass, 0.7), (self.grass2, 0.7)):
            for o in g.children:
                o.rotation_euler = (k * wind * (0.085 * S(1.7 * t) + 0.05 * S(2.9 * t + 1)), k * wind * (0.10 + 0.075 * S(1.3 * t + 2)), 0)
        if abs(wet - self.w0) > 1e-3:
            at, v = self.att["wet"]
            y = np.empty(len(v) * 3, np.float32)
            self.ground.data.vertices.foreach_get("co", y)
            y = y.reshape(-1, 3)[:, 1]
            at.data.foreach_set("value", v if wet <= 1.0 else np.maximum(v, np.clip((wet - 1.0) * np.where(y < 21, 1.0, 0.0), 0, 1)).astype(np.float32))
            self.ground.data.update()
            self.w0 = wet


class Bank:
    """A wall of storm cloud far out over the sea, lit by the low sun behind me. set(on, flash)."""

    def __init__(self, m, seed=4):
        r = self.root = H.empty("st_bank")
        n, g = np.random.default_rng(seed), []
        for k in range(5):                                      # five cauliflowers
            a = B.torus  # noqa: F841
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
            o = bpy.context.object
            co = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            h = np.ones(len(co))
            for cnt, big in ((14, 0.30), (70, 0.13), (320, 0.055)):
                c = n.normal(size=(cnt, 3))
                c /= np.linalg.norm(c, axis=1)[:, None]
                d = np.sqrt(np.maximum(0, 2 - 2 * (co @ c.T))).min(1) * math.sqrt(cnt) / 2.3
                h += big * np.sqrt(np.clip(1 - np.clip(d, 0, 1) ** 2, 0, 1))
            co *= (h / 1.35)[:, None]
            o.data.vertices.foreach_set("co", co.ravel())
            for p in o.data.polygons:
                p.use_smooth = True
            o.data.materials.append(m["cloud"])
            g.append(o.data)
            bpy.data.objects.remove(o)
        sp = [[] for _ in g]
        top = lambda x: 170 + 150 * math.exp(-((x + 40) / 110) ** 2) + 80 * math.exp(-((x - 230) / 80) ** 2) + 40 * S(x * 0.017 + 1)    # noqa: E731
        for _ in range(520):
            x = n.uniform(-520, 520)
            u = n.random() ** 0.8
            z = 34 + (top(x) - 34) * u
            s = n.uniform(34, 66) * (1.10 - 0.42 * u)
            sp[int(n.integers(5))].append((x + 0.18 * (z - 34), -560 + n.uniform(-50, 40) + 0.14 * z, z, s, n.uniform(0, 6.28)))
        self.ob = [W.scatter(f"st_bankc{k}", me, q) for k, (me, q) in enumerate(zip(g, sp))]
        for o in self.ob:
            o.parent = r
        low = [(x, n.uniform(-585, -520), n.uniform(33, 44), n.uniform(15, 25), n.uniform(0, 6.28)) for x in np.arange(-560, 560, 9.0)]
        self.ob.append(W.scatter("st_banklow", g[2], low))      # its dark foot, and the rain under it
        self.ob.append(slab_sky("st_bankfoot", -660, 660, -612, -4, 60, m["shelf"]))
        q, self.rk = veil("st_rainv", (0.085, 0.100, 0.150))
        self.ob.append(V.grid("st_rainv", 90, 8, lambda u, v: (-640 + 1280 * u, -522 + 0 * u, -2 + 40 * v), q))
        self.halo = [HU.halo(f"st_flash{k}", (0.80, 0.74, 1.0)) for k in range(3)]
        for o in self.ob:
            o.visible_shadow = False if o.name.startswith("st_rainv") else True
        self.set(False)

    def set(self, on=True, flash=0.0, cam=(0, 0, 2), at=0, tint=None):
        for o in self.ob:
            o.hide_render = not on
        for k, h in enumerate(self.halo):
            if on and flash > 0 and k == at % 3:
                h(((-120, -500, 62), (110, -500, 88), (-20, -500, 46))[k], cam, 95, 0.85 * flash)
            else:
                h((0, 0, -300), (0, 0, 0), 1, 0)


def veil(name, col):
    """Rain in the distance: streaks that let the horizon through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, mp, no, mr, em, tb, mx, o = (nt.nodes.new("ShaderNode" + q) for q in ("TexCoord", "Mapping", "TexNoise", "MapRange", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = (0.035, 0.01, 0.0035), (0, 0.16, 0)
    no.inputs["Detail"].default_value = 5
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = 0.36, 0.66, 0.92
    em.inputs["Color"].default_value = (*col, 1)
    ln = nt.links.new
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], mr.inputs["Value"]), ln(mr.outputs["Result"], mx.inputs[0]), ln(tb.outputs[0], mx.inputs[1]), ln(em.outputs[0], mx.inputs[2]), ln(mx.outputs[0], o.inputs[0])
    return m, em.inputs["Strength"]


class Flock:
    """Every bird of the island, on its way inland. set(P (n,3), t): one mesh, wings that beat."""

    def __init__(self, m, n=150, seed=5):
        r = np.random.default_rng(seed)
        self.n, self.ph, self.sp = n, r.uniform(0, 6.28, n), r.uniform(7.0, 9.5, n)
        self.sz = r.uniform(0.85, 1.2, n)
        self.at = np.stack([r.normal(0, 9, n), r.uniform(-34, 34, n), r.normal(0, 2.6, n)], 1)
        f = []
        for i in range(n):
            b = 12 * i
            f += [(b, b + 1, b + 2, b + 3), (b + 1, b + 4, b + 5, b + 2), (b + 4, b + 6, b + 5), (b, b + 3, b + 8, b + 7), (b + 7, b + 8, b + 9), (b + 10, b + 3, b + 11, b + 2)][:5] + [(b + 10, b + 1, b + 0), (b + 3, b + 2, b + 11)]
        self.o = E.solid("st_birds", np.zeros((12 * n, 3)), f, m["birdc"], None, False)
        self.set()

    def set(self, c=None, t=0.0, v=7.0):
        """c: where the middle of the flock is; they fly towards +Y."""
        self.o.hide_render = c is None
        if c is None:
            return
        P = np.array(c)[None] + self.at + np.stack([0.4 * np.sin(0.9 * t + self.ph), 0.5 * np.sin(0.5 * t + 2 * self.ph), 0.25 * np.sin(1.1 * t + self.ph)], 1)
        w = 0.62 * np.sin(self.sp * t + self.ph)                # the beat
        s, o = self.sz, np.zeros(self.n)
        z1, z2 = 0.42 * np.sin(w), 0.42 * np.sin(w) + 0.46 * np.sin(1.35 * w - 0.35)
        x1, x2 = 0.42 * np.cos(w), 0.42 * np.cos(w) + 0.46 * np.cos(w)
        pts = [(o + 0.05, o + 0.16, o), (x1, o + 0.17, z1), (x1, o - 0.06, z1), (o + 0.05, o - 0.13, o), (x1, o + 0.17, z1), (x1, o - 0.06, z1), (x2, o - 0.10, z2),
               (-x1, o + 0.17, z1), (-x1, o - 0.06, z1), (-x2, o - 0.10, z2), (o, o + 0.42, o + 0.03), (o, o - 0.40, o - 0.01)]
        Vv = np.stack([np.stack(p, 1) for p in pts], 1) * s[:, None, None] + P[:, None]
        self.o.data.vertices.foreach_set("co", Vv.astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- things people bring to the beach
class Line:
    """Towels on a clothesline beside the last house. set(on, t, wind)."""
    KEYS = ("towa", "towc", "towb", "towd", "towe")

    def __init__(self, m, a=(LAST - 4.6, -1.6), b=(LAST - 10.6, 0.6)):
        r = self.root = H.empty("st_line")
        self.a, self.b = V3((*a, G0 + 2.02)), V3((*b, G0 + 2.02))
        for p in (self.a, self.b):
            bx("st_lpost", (p.x, p.y, G0 + 0.85), (0.11, 0.11, 2.5), m["trimw"], r, 0.004)
        P = [self.a.lerp(self.b, u) - V3((0, 0, 0.16 * S(PI * u))) for u in np.linspace(0, 1, 30)]
        D.tube("st_lrope", P, 0.007, m["rope_"], r)
        self.d, self.tw = (self.b - self.a), []
        for i, k in enumerate(self.KEYS):
            nx, ny = 22, 26
            o = V.grid("st_towel", nx, ny, lambda u, v: (u, v, 0 * u), m[k])
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
            o.parent = r
            w = (0.86, 0.74, 0.92, 0.70, 0.80)[i]
            u0 = 0.095 + i * 0.172
            self.tw.append((o, u0, w, (1.28, 1.10, 1.36, 1.02, 1.20)[i], nx, ny))
            for q in (0.06, 0.94):
                p = self.a + self.d * (u0 + q * w / self.d.length)
                p.z -= 0.16 * S(PI * (u0 + q * w / self.d.length)) - 0.012
                bx("st_peg", tuple(p), (0.016, 0.022, 0.075), m["pile"], r, 0.0)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True, t=0.0, wind=0.6):
        for o in self.obs:
            o.hide_render = not on
        if not on:
            return
        e_ = self.d.normalized()
        out = V3((-e_.y, e_.x, 0))
        if out.y < 0:
            out = -out
        for i, (o, u0, w, h, nx, ny) in enumerate(self.tw):
            u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
            k = u0 + u * w / self.d.length
            sag = 0.16 * np.sin(PI * k)
            sw = wind * (0.42 * v ** 1.4 * (0.9 + 0.35 * np.sin(1.7 * t + i)) + 0.085 * v * np.sin(5.2 * t - 5.0 * v + 3.0 * u + 1.3 * i) + 0.05 * v * np.sin(8.1 * t - 7 * u + i))
            sw = sw + 0.018 * np.sin(17 * u + i) * v
            z = self.a.z - sag - v * h * np.cos(np.clip(sw / h, -1, 1) * 0.9)
            P = np.stack([self.a.x + self.d.x * k + out.x * sw, self.a.y + self.d.y * k + out.y * sw, z], -1)
            o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
            o.data.update()


def brolly(m, par, at, turn, keys, k=1.0, tilt=0.22):
    """A beach umbrella with coloured panels."""
    e = H.empty("st_brol", par, at)
    e.rotation_euler = (tilt, 0, turn)
    ob = [lathe("st_brolp", [(0.016, -0.3), (0.016, 2.12), (0.0, 2.13)], m["trimw"], e, (0, 0, 0), 14)]
    n = 8
    for j in range(n):
        def f(u, v, j=j):
            a = 2 * PI * (j + u) / n
            r = 1.05 * k * v
            z = 2.10 - 0.42 * k * v ** 1.9 - 0.045 * k * np.sin(PI * u) * v
            return r * np.cos(a), r * np.sin(a), z
        q = V.grid("st_brolc", 9, 12, f, m[keys[j % len(keys)]])
        q.parent = e
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        ob.append(q)
    return ob


def deckchair(m, par, at, turn, key):
    """A low folding chair with a cloth seat."""
    e = H.empty("st_dch", par, at)
    e.rotation_euler.z = turn
    it = []
    for s in (-1, 1):
        it += [(tr((s * 0.28, 0.06, 0.38)) @ rot(-0.62, 4, "X"), (0.032, 0.032, 1.00)), (tr((s * 0.25, -0.02, 0.20)) @ rot(1.15, 4, "X"), (0.032, 0.032, 0.86)), (tr((s * 0.29, -0.06, 0.50)), (0.05, 0.50, 0.022))]
    ob = [BZ.boxes("st_dchf", it, m["pile"], e)]
    P = [(-0.36, 0.24), (-0.18, 0.205), (0.02, 0.215), (0.14, 0.34), (0.24, 0.52), (0.34, 0.76)]
    q = V.grid("st_dchc", 2, 24, lambda u, v: (-0.255 + 0.51 * u, np.interp(v, np.linspace(0, 1, 6), [p[0] for p in P]), np.interp(v, np.linspace(0, 1, 6), [p[1] for p in P])), m[key])
    q.parent = e
    q.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    return ob + [q]


def ball(m, r=0.21):
    """A beach ball in six colours; its middle is the origin."""
    e = H.empty("st_ball")
    for j, k in enumerate(("p_coral", "trimw", "p_sun", "trimw", "bluek", "trimw")):
        q = V.grid("st_ballp", 10, 22, lambda u, v, j=j: (r * np.sin(PI * v) * np.cos(2 * PI * (j + u) / 6), r * np.sin(PI * v) * np.sin(2 * PI * (j + u) / 6), -r * np.cos(PI * v)), m[k])
        q.parent = e
    e.matrix_world = FAR
    return e


class Grill:
    """A round red kettle on three legs, its lid leaning against it, coals, a flame. Origin: the ground under it."""

    def __init__(self, m, sc):
        import qilou as QL
        r = self.root = H.empty("st_grill")
        rr = 0.29
        lathe("st_ket", [(rr * S(a) + 0.0, 0.78 - rr * C(a) * 0.86) for a in np.linspace(0.0, PI / 2, 16)] + [(rr + 0.012, 0.785), (rr + 0.012, 0.795), (rr - 0.006, 0.79)] + [((rr - 0.008) * S(a), 0.785 - (rr - 0.01) * C(a) * 0.86) for a in np.linspace(PI / 2, 0.0, 12)], m["kettle"], r, (0, 0, 0), 56, False)
        for k in range(3):
            a = 0.5 + 2 * PI * k / 3
            D.tube("st_kleg", [V3((0.17 * C(a), 0.17 * S(a), 0.58)), V3((0.33 * C(a), 0.33 * S(a), 0.0))], 0.012, m["zincs"], r)
        n = np.random.default_rng(3)
        me = D.obj("st_coalm", _lump(3), m["coalb"], None)
        self.coal = D.merged("st_coals", me.data, [(0.20 * math.sqrt(a) * C(b), 0.20 * math.sqrt(a) * S(b), 0.705 + 0.02 * n.random(), 0.045, b, 0.3) for a, b in zip(n.random(46), n.uniform(0, 6.28, 46))])
        self.coal.parent = r
        bpy.data.objects.remove(me)
        self.grate = BZ.boxes("st_grate", [(tr((-0.26 + 0.026 * k, 0, 0.792)), (0.005, 2 * math.sqrt(max(0.0, 0.285 ** 2 - (-0.26 + 0.026 * k) ** 2)), 0.005)) for k in range(21)], m["zincs"], r)
        self.fire = QL.Fire(dict(m, fire=m["fires"]), 7, sc, 9)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=False, t=0.0, cam=None, k=0.0, M=None):
        for o in self.obs:
            o.hide_render = not on
        if M is not None:
            self.root.matrix_world = M
        c = (M or self.root.matrix_world).translation if on else V3((0, 0, -300))
        self.fire.set([(c.x + dx, c.y + dy, c.z + 0.74, s, (k if on else 0.0)) for dx, dy, s in ((0, 0, 1.5), (0.10, 0.03, 1.1), (-0.11, -0.02, 1.15), (0.02, -0.10, 0.95), (-0.04, 0.11, 1.0), (0.13, -0.08, 0.8), (-0.14, 0.09, 0.8))], t, cam if cam is not None else (0, 0, 0), 16 * k * on, 0.4 * k)


def _lump(seed):
    import bmesh
    from mathutils import noise
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    for v in bm.verts:
        v.co *= 0.85 + 0.35 * noise.noise(v.co * 1.3 + V3((seed, 0, 0)))
    return bm


def cooler(m, par, at, turn):
    e = H.empty("st_cool", par, at)
    e.rotation_euler.z = turn
    return [bx("st_coolb", (0, 0, 0.17), (0.56, 0.34, 0.34), m["bluek"], e, 0.02), bx("st_cooll", (0, 0, 0.375), (0.58, 0.36, 0.07), m["trimw"], e, 0.015)]


class Camp:
    """A nice evening: umbrellas, chairs, a cooler, a table. On the sand in front of the houses. set(on)."""

    def __init__(self, m, x=-1.5, y=-17.5):
        r = self.root = H.empty("st_camp")
        ob = []
        g = lambda a, b: gz1(a, b)    # noqa: E731
        for i, (a, b, t_, ks) in enumerate(((x - 3.6, y + 1.2, 0.4, ("p_coral", "trimw")), (x + 4.6, y + 2.4, -0.5, ("p_sun", "p_aqua")), (x - 14, y - 1.0, 1.0, ("p_aqua", "trimw")), (x + 17, y + 0.5, 2.0, ("p_rose", "p_sun")), (x + 36, y - 1.4, 0.3, ("p_coral", "p_sun")), (LAST + 1.6, -13.2, 0.2, ("p_coral", "trimw")), (LAST - 5.4, -14.5, 1.2, ("p_aqua", "p_sun")), (x - 31, y + 0.4, 0.8, ("p_sun", "trimw")))):
            ob += brolly(m, r, (a, b, g(a, b)), t_, ks)
        for a, b, t_, k in ((x - 3.1, y + 0.5, 0.25, "towb"), (x - 4.1, y + 0.7, -0.1, "towa"), (x + 5.0, y + 1.6, -0.35, "towd"), (x - 13.5, y - 1.8, 0.2, "towa"), (x + 17.4, y - 0.3, 0.0, "towb"), (x + 36.4, y - 2.2, 0.1, "towd"), (LAST + 1.2, -14.2, 0.2, "towb"), (LAST - 5.0, -15.4, -0.2, "towa")):
            ob += deckchair(m, r, (a, b, g(a, b)), t_, k)
        ob += cooler(m, r, (x - 2.2, y + 0.3, g(x - 2.2, y + 0.3)), 0.3)
        self.obs = ob
        self.set(False)

    def set(self, on=True):
        for o in self.obs:
            o.hide_render = not on


# ---------------------------------------------------------------- me
class GreyHead(BT.Cabeca):
    """Hair to the collar that blows to one side, in a wind nobody else feels."""

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.09, 0.02))
        c = V3(RU.SKULL)
        line = lambda a: np.interp(abs(a), (0, 0.55, 0.85, 1.10, 1.34, 1.62, 1.86, 2.2, 3.15), (0.66, 0.60, 0.44, 0.12, 0.02, 0.26, -0.10, -0.46, -0.58))    # noqa: E731
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        L, Wd = [], []
        cl = r.uniform(-PI, PI, 240)
        ce = r.random(240)
        for i in range(9800):
            q = int(r.integers(240))
            a = (cl[q] + r.normal() * 0.050 + PI) % (2 * PI) - PI
            lo = line(a)
            e = lo + (1.52 - lo) * min(1.0, max(0.0, ce[q] + 0.10 * r.normal())) ** 1.05
            p = V3(self.on(d3(a, e), 0.0010))
            n_ = (p - c).normalized()
            ln = (0.040 + 0.045 * ce[(q * 7) % 240] + 0.016 * ease(e, 0.4, 1.0)) * r.uniform(0.75, 1.12)
            pts, x = [], p.copy()
            go = (n_ * 0.55 + V3((0.75, 0.25, 0.10))).normalized()
            tw = V3((0, S(q * 1.9), C(q * 2.7))) * 0.42
            for j in range(9):
                u = j / 8
                pts.append(tuple(x))
                d = (go * (1 - u) + (V3((1.0, 0.20, -0.30 + 0.35 * S(q * 3.1))) + tw) * (0.35 + u)).normalized()
                y = x + d * (ln / 8)
                v = y - c                                       # never into the head
                s_ = V3(self.on(tuple(v.normalized()), 0.0022))
                x = y if v.length > (s_ - c).length else s_
            L.append(pts), Wd.append(r.uniform(0.00055, 0.0010))
        self.hair = [RU.strands("st_ghair", np.array(L), np.array(Wd), m, self.head)]
        rows = []
        for j in range(20):                                     # what is under it
            v = j / 19
            rows.append([tuple(float(q) for q in self.on(d3(a, line(a) + 0.05 + (PI / 2 - 0.05 - line(a)) * v), 0.0010 + 0.0050 * min(1.0, v * 5))) for a in np.linspace(-PI, PI, 72, endpoint=False)])
        self.hair.append(D.loft("st_gcap", rows, m, self.head))


class Ribbon:
    """A long scarf end, two rows of points. set(P, w): P its middle line, w half its width as vectors."""

    def __init__(self, name, m, n=34):
        self.n = n
        self.o = E.solid(name, np.zeros((3 * n, 3)), [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n - 1) for j in (0, 1)], m, None, True)
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        self.set()

    def set(self, P=None, w=None):
        self.o.hide_render = P is None
        if P is not None:
            P, w = np.array(P), np.array(w)
            self.o.data.vertices.foreach_set("co", np.stack([P - w, P, P + w], 1).astype(np.float32).ravel())
            self.o.data.update()


class Posy:
    """A small bunch of marsh flowers tied with a string. Origin where the hand holds it, flowers towards +Z. set(M, droop)."""

    def __init__(self, m, name="st_posy", seed=2):
        e = self.root = H.empty(name)
        r = random.Random(seed)
        self.ob = []
        for k in range(15):
            a, b_ = r.uniform(0, 2 * PI), r.uniform(0.15, 1.0) ** 0.7
            d = V3((C(a) * b_, S(a) * b_, 0))
            tall = r.uniform(0.115, 0.185) * (1.12 - 0.25 * b_)
            P = [d * (0.006 - 0.028 * 0) + V3((0, 0, -0.095 + 0.0)) + d * 0.004, d * 0.006, d * (0.020 + 0.022 * b_) + V3((0, 0, tall * 0.55)), d * (0.055 * b_ + 0.012) + V3((0, 0, tall))]
            P = D.bez([V3(q) for q in P], 12)
            self.ob.append(D.tube(name + "_s", P, 0.0016, m["gstem"], e))
            n_ = (P[-1] - P[-3]).normalized()
            q = H.empty(name + "_h", e)
            q.matrix_local = tr(P[-1]) @ n_.to_track_quat("Z", "Y").to_matrix().to_4x4()
            key, big = ("gpet", 0.021) if k % 3 else ("gpet2", 0.017)
            vs, fs = [], []
            for j in range(11):                                 # petals
                t_ = 2 * PI * j / 11
                u, v = V3((C(t_), S(t_), 0)), V3((-S(t_), C(t_), 0))
                b0 = len(vs)
                up = V3((0, 0, 1))
                vs += [tuple(u * 0.004 - v * 0.0015), tuple(u * 0.004 + v * 0.0015), tuple(u * big * 0.65 + v * 0.0042 + up * 0.0045), tuple(u * big + up * 0.0030), tuple(u * big * 0.65 - v * 0.0042 + up * 0.0045)]
                fs.append((b0, b0 + 1, b0 + 2, b0 + 3, b0 + 4))
            self.ob.append(E.solid(name + "_p", vs, fs, m[key], q, False))
            self.ob.append(lathe(name + "_c", [(0.0, -0.002), (0.0055, 0.0), (0.0060, 0.0030), (0.0, 0.0062)], m["ghair"], q, (0, 0, 0), 12, False))
        for k in range(7):                                      # leaves
            a = 0.4 + k * 2.4
            d, v = V3((C(a), S(a), 0)), V3((-S(a), C(a), 0))
            P = [d * 0.008 + V3((0, 0, 0.02)), d * 0.030 + V3((0, 0, 0.065)), d * 0.058 + V3((0, 0, 0.085)), d * 0.082 + V3((0, 0, 0.080))]
            w = (0.002, 0.0085, 0.0075, 0.0005)
            self.ob.append(E.solid(name + "_l", [tuple(p + v * s * q) for p, q in zip(P, w) for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], m["gstem"], e, True))
        self.ob.append(lathe(name + "_t", [(0.0085, -0.006), (0.0105, -0.004), (0.0105, 0.004), (0.0085, 0.006)], m["glinen"], e, (0, 0, 0.018), 24, False))
        self.set()

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


class Grey:
    """The one they talk about: a long travelling cloak with a cape over it, a scarf, bare hair, a bunch of flowers. pose(M, t, face, wind, **Gent words)."""
    K = 1.06

    def __init__(self, m):
        self.m = m
        was, BT.Cabeca = BT.Cabeca, GreyHead
        mm = dict(m, leath=m["gboot"], ivory=m["glinen"], menail=m["gnail"], iris=m["geye"], bhair=m["ghair"], straw_=m["ghair"], teeth=m["glinen"])
        try:
            p = self.p = BT.Homem(mm, "gm", self.K, (0.40, 0.40, 0.40), "gcoat", "gtrou", "ghair", "deacon", (((0.055, -0.045, -0.055), (-0.003, 0.0, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, -0.002, 0.0), 0.018), ((0.052, -0.055, -0.020), (0.002, -0.002, 0.0), 0.022)), seed=12)
        finally:
            BT.Cabeca = was
        for o in list(p.hat.children_recursive):
            bpy.data.objects.remove(o)
        g = p.g
        for q in (g.root, p.h.root, *[h.root for h in g.hands]):    # one grey skin, the one that can have a colour
            for o in fam(q):
                if o.type == "MESH":
                    for i, s_ in enumerate(o.data.materials):
                        if s_ and s_.name == "gm_skin":
                            o.data.materials[i] = m["gskin"]
        self.tt = [o for o in fam(p.h.root) if "_teeth" in o.name]
        for o in self.tt:
            o.hide_render = True
        ck = dict(m, cloak=m["gcoat"], brass_=m["gboot"])
        self.a, self.b = SO.Cloak(ck, "gma"), SO.Cloak(dict(ck, cloak=m["gcape"]), "gmb")
        for q in (self.a, self.b):
            for o in (*q.clasp, *q.chain):
                o.hide_render = True
        rows = []                                               # a scarf wound twice round his neck
        for j in range(120):
            u = j / 119
            a = -0.5 + 4 * PI * u
            rr = 0.086 + 0.010 * u
            c = V3((C(a) * rr, 0.004 + S(a) * rr * 1.02, 1.322 + 0.034 * u + 0.010 * S(a)))
            o_ = V3((C(a), S(a), 0))
            rows.append([tuple(c + o_ * (0.019 * C(b) * (1 + 0.16 * S(5 * b + 9 * u))) + V3((0, 0, 0.031 * S(b)))) for b in [2 * PI * i / 18 for i in range(18)]])
        self.sc = D.loft("st_gscarf", rows, m["gscarf"], g.root)
        self.rb = [Ribbon("st_gend0", m["gscarf"]), Ribbon("st_gend1", m["gscarf"])]
        self.posy = Posy(m, "st_gposy")
        for o in list(fam(g.root)):                             # nothing of a uniform about him
            if o.name.startswith(("l_button", "l_pocket", "l_collar")):
                bpy.data.objects.remove(o)
        self.i0 = int(np.argmax(self.a.u[:, 0] >= 0.0))
        g.pose(Matrix.Identity(4), feet=((-0.095, 0.02, 0, 0), (0.095, -0.03, 0, 0)))
        self.t0 = g.T.inverted()
        self.eye = V3((0, 0, 1.6))
        self.hide()

    def _flat(self, q):
        """No collar that stands up: the cloak ends under the scarf."""
        co = np.empty(len(q.o.data.vertices) * 3, np.float32)
        q.o.data.vertices.foreach_get("co", co)
        P = co.reshape(q.NU, q.NA, 3)
        P[:self.i0] = P[self.i0]
        q.o.data.vertices.foreach_set("co", P.ravel())
        q.o.data.update()

    def hide(self):
        self.p.hide()
        self.a.set(), self.b.set(), self.posy.set()
        for q in self.rb:
            q.set()

    def objs(self):
        return self.p.objs() + [self.a.o, self.b.o, self.sc] + [q.o for q in self.rb] + self.posy.ob

    def pose(self, M, t=0.0, face=None, wind=1.0, posy=True, side=1, **kw):
        """side: where the wind blows to in his own frame (+1 = +x)."""
        p = self.p
        p.pose(M, dict(dict(nod=0.06, lids=0.80, smile=0.06), **(face or {})), None, **kw)
        self.eye = p.eye
        wear = p.g.T @ self.t0
        self.a.set(wear, self.K, t, 0.10, 0.10 + 0.10 * wind * (1 + 0.4 * S(1.9 * t)), 0.8 * wind, (0.0, 0.10 * wind) if side > 0 else (0.10 * wind, 0.0), hem=0.16)
        self.b.set(wear, self.K * 1.045, t + 0.4, 0.22, 0.10 * wind, 0.6 * wind, hem=0.86, z0=1.318)
        self._flat(self.a), self._flat(self.b)
        for i, q in enumerate(self.rb):                         # the two loose ends fly
            L = (0.92, 0.70)[i]
            c0 = V3((side * 0.050, -0.092 + 0.02 * i, 1.330))
            P, w_ = [], []
            for k in range(q.n):
                u = k / (q.n - 1)
                f = wind * (0.55 + 0.45 * u)
                x = side * (0.95 * f * L * u) + 0.02 * S(2.2 * t + i)
                z = -L * u * (1.0 - 0.80 * min(1.0, wind)) + wind * u * (0.085 * S(4.6 * t - 6.0 * u + i) + 0.10 * (i - 0.5))
                y = 0.10 * u + wind * u * 0.10 * S(3.7 * t - 5.0 * u + 2 * i) + 0.10 * min(1, u * 5) * (-1 if u < 0.12 else -1 + (u - 0.12))
                P.append(tuple(wear @ (Matrix.Scale(self.K, 4) @ (c0 + V3((x, y, z))))))
                a = 0.5 * S(3.1 * t - 4.0 * u + i)
                w_.append(tuple((wear.to_3x3() @ V3((0.0, S(a), C(a)))) * 0.052))
            q.set(P, w_)
        if posy:
            h = p.g.hands[1]
            bpy.context.view_layer.update()
            self.posy.set(h.root.matrix_world.normalized() @ tr((0, -0.036, 0.072)) @ rot(PI / 2, 4, "Y") @ rot(-0.3, 4, "X"))
        else:
            self.posy.set()


class Sleeve(GO.Arm):
    """My own arm: the sleeve of a heavy old coat with a deep cuff, a linen edge under it."""

    def __init__(self, name, m, s):
        super().__init__(name, dict(m, myskin=m["gskin"], dnail=m["gnail"], puff=m["gcoat"]), s)
        self.cf = []
        for nm, prof, k in (("cuff", [(0.040, -0.030), (0.058, -0.028), (0.066, -0.040), (0.071, -0.100), (0.070, -0.165), (0.062, -0.172), (0.050, -0.168)], "gcape"), ("linen", [(0.034, -0.012), (0.043, -0.010), (0.046, -0.022), (0.046, -0.050), (0.036, -0.052)], "glinen")):
            self.cf.append(lathe(name + "_" + nm, prof, m[k], self.root, (0, 0, 0), 60, False))
        for k in range(3):
            q = lathe(name + "_btn", [(0.0, 0.004), (0.006, 0.0035), (0.0085, 0.0), (0.0, -0.001)], m["gboot"], self.root, (0, 0, 0), 20, False)
            q.matrix_local = tr((0.0, 0.0700, -0.075 - 0.030 * k)) @ rot(-PI / 2, 4, "X")
            self.cf.append(q)

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.32):
        super().place(M, sh, hint, L)
        if M is None:
            return
        v = self.o.data.vertices                                # cloth, not down: smooth the rings away
        co = np.empty(len(v) * 3, np.float32)
        v.foreach_get("co", co)
        P = co.reshape(self.N_, self.K_ + 1, 3)
        c = P.mean(1, keepdims=True)
        rr = np.linalg.norm(P - c, axis=2, keepdims=True)
        u = np.linspace(0, 1, self.N_)[:, None, None]
        a = np.linspace(0, 2 * PI, self.K_ + 1)[None, :, None]
        want = 0.074 - 0.014 * u + 0.0038 * np.sin(7 * u * PI + 1.5 * np.sin(a)) * np.clip(1 - np.abs(u - 0.5) * 1.4, 0.15, 1) + 0.0022 * np.sin(23 * u + 2 * a)
        P = c + (P - c) / np.maximum(rr, 1e-6) * want
        v.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()

    def dark(self):
        """The light passes it by and the glass does not know it."""
        for o in self.objs():
            o.visible_shadow = o.visible_glossy = False


# ---------------------------------------------------------------- them
def bare(g, m, skin, cuff, name, z=0.80):
    """Short sleeves on a Gent: bare forearms."""
    for up, fo in g.arms:
        for o in list(fam(fo)):
            if o.name.startswith("h_sleeve_el"):
                o.data = o.data.copy()
                o.data.materials[0] = skin
                o.scale = (z,) * 3
            elif o.name.startswith("h_sleeve"):
                bpy.data.objects.remove(o)
        lathe(name + "_cuff", [(0.042, -0.215), (0.062, -0.214), (0.064, -0.196), (0.058, -0.188)], m[cuff], up, (0, 0, 0), 36, False)


def ringneck(g, m, key, name, high=0.0):
    lathe(name + "_neck", [(0.076, 1.258), (0.100, 1.264), (0.106, 1.284 + high), (0.094, 1.300 + high), (0.078, 1.292 + high)], m[key], g.root, (0, 0.006, 0), 60, False)


def man(m, sweater):
    """The man at the grill: a flowered shirt, or, a moment later, a thick yellow sweater."""
    p = BT.Homem(dict(m, straw_=m["straw_"]), "mn" + "ab"[sweater], 1.07, (0.560, 0.330, 0.230), "yellowk" if sweater else "c_red", "khak", "br_hair", "deacon", (((0.055, -0.045, -0.055), (0.006, -0.002, 0.0), 0.030), ((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020), ((0.050, -0.055, -0.045), (0.006, -0.003, 0.0), 0.026)), seed=31)
    if sweater:
        ringneck(p.g, m, "yellowk", "mnb", 0.034)
    else:
        bare(p.g, m, bpy.data.materials["mna_skin"], "c_red", "mna")
    p.tt = [o for o in fam(p.h.root) if "_teeth" in o.name]
    return p


def dad(m):
    """The father at the table behind the first door."""
    p = BT.Homem(m, "dd", 1.04, (0.480, 0.290, 0.200), "p_blu", "jean", "bhair", "deacon", (((0.050, -0.055, -0.045), (0.005, -0.003, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, 0.003, 0.0), 0.020)), seed=8)
    bare(p.g, m, bpy.data.materials["dd_skin"], "p_blu", "dd")
    return p


class DarkHead(VD.HeadM):
    """Short natural curls, close at the sides, fuller on top."""

    def _hair(self, r, m, grey):
        import seawall as SW
        SW.AuntHead._hair(self, r, m, grey)


class Mom(VD.Mor):
    """The mother in the last house: short dark curls, a teal summer dress."""

    def __init__(self, m):
        was = VD.HeadM

        class He(DarkHead):
            def __init__(self, nm, _art, mm, *a):
                super().__init__(nm, "lady", mm, *a)
        VD.HeadM = He
        try:
            super().__init__(dict(m, boyskin=m["wskin"], nnail=m["wnail"], sweat=m["teald"], jeans=m["wskin"], hairm=m["hdark"], sock=m["wskin"], work=m["wskin"], iris=m["juiris"]), 1.0)
        finally:
            VD.HeadM = was
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]
        g = self.g
        for o in list(fam(g.root)):
            if o.name.startswith("mom_roll"):
                bpy.data.objects.remove(o)
            elif o.name.startswith("l_coat"):
                for v in o.data.vertices:
                    v.co.z = min(v.co.z, 1.272 + 0.02 * max(0.0, v.co.z - 1.272))
            elif o.name.startswith("mom_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.82 + V3((-s_ * 0.016, 0, -0.014))
        bare(g, m, m["wskin"], "teald", "mm", 0.74)
        lathe("mm_nk", [(0.066, 1.225), (0.058, 1.262), (0.050, 1.30), (0.047, 1.40)], m["wskin"], g.root, (0, 0.010, 0), 44, False)
        ringneck(g, m, "teald", "mm")
        rows = []
        for z in np.linspace(0.44, 0.92, 32):                   # the skirt of the dress
            w, d = np.interp(z, (0.44, 0.70, 0.86, 0.92), (0.262, 0.222, 0.186, 0.170)), np.interp(z, (0.44, 0.70, 0.86, 0.92), (0.232, 0.190, 0.146, 0.134))
            q = 0.017 * (0.95 - z) * 2
            rows.append([(C(a) * (w + q * S(10 * a)), 0.004 + S(a) * (d + q * S(10 * a)), z) for a in [2 * PI * i / 120 for i in range(120)]])
        D.loft("mm_skirt", rows, m["teald"], g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        lathe("mm_belt", [(0.170, 0.905), (0.190, 0.906), (0.190, 0.940), (0.170, 0.941)], m["towc"], g.root, (0, 0, 0), 80, False).scale = (1.0, 0.82, 1.0)
        self.hide()

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.16


def wren(m):
    """She is six. Two puffs, an orange top, a denim skirt."""
    p = SL.pupil(m, "wren", 0.66, "juskin", "juhand", "junail", "curly", "boy", "swimc", "jean_", "shoe_w", curls=True, iris="juiris", skirt="p_sun")
    for s in (-1, 1):
        MC.curls(p.h, m["curly"], (s * 0.094, 0.036, 0.088), 0.054, 1400, 5 + s, "wren_puff")
    for o in list(p.objs()):                                    # she always sits: no standing legs, no standing skirt
        if o.name.startswith(("h_jean", "wren_skirt", "wren_shin", "wren_sock")):
            o.data = o.data.copy()
            o.modifiers.clear(), o.data.clear_geometry()
    R, UP, KN = p.g.root, 0.383, -0.335                         # one step higher the seat, one step lower the feet; how far out the knees are
    for s in (-1, 1):                                           # thigh, knee, shin
        P = [V3((s * 0.070, 0.04, 0.704)), V3((s * 0.080, -0.16, 0.706)), V3((s * 0.088, KN + 0.075, 0.706)), V3((s * 0.090, KN + 0.012, 0.688)), V3((s * 0.090, KN - 0.004, 0.640)), V3((s * 0.088, KN + 0.004, 0.560)), V3((s * 0.084, KN + 0.012, UP + 0.075))]
        pts = D.bez(P, 60)
        rows, side = [], V3((1, 0, 0))
        for j, c in enumerate(pts):
            d = (pts[min(j + 1, 60)] - pts[max(j - 1, 0)]).normalized()
            up, u = side.cross(d).normalized(), j / 60
            r = float(np.interp(u, (0, 0.30, 0.48, 0.60, 0.78, 1), (0.060, 0.056, 0.050, 0.046, 0.043, 0.033)))
            rows.append([tuple(c + side * (C(a) * r) + up * (S(a) * r)) for a in [2 * PI * i / 32 for i in range(32)]])
        D.loft("wren_leg", rows, m["juhand"], R)
        lathe("wren_sockl", [(0.034, 0.050), (0.046, 0.060), (0.047, 0.125), (0.053, 0.130), (0.053, 0.158), (0.042, 0.160)], m["sockw"], R, (s * 0.084, KN + 0.012, UP), 32, False)
    rows = []                                                   # the skirt lies over both thighs
    for j in range(34):
        u = j / 33
        y = 0.128 - 0.452 * min(1.0, u * 1.04) + 0.012 * max(0.0, u - 0.962) / 0.038
        k = 1 - 0.30 * max(0.0, u - 0.93) / 0.07                # the hem turns in and lies round the legs
        w, h = (0.176 + 0.030 * u ** 0.7) * (0.35 + 0.65 * k), (0.086 - 0.020 * u) * min(1.0, 0.45 + 5 * u) * k
        rows.append([(math.copysign(abs(C(a)) ** 0.62, C(a)) * w * (1 + 0.030 * u * S(7 * a)), y, 0.648 + h * (1 + math.copysign(abs(S(a)) ** 0.80, S(a))) * (1 + 0.040 * u * S(9 * a) * (S(a) > 0))) for a in [2 * PI * i / 120 for i in range(120)]])
    D.loft("wren_lap", rows, m["p_sun"], R)
    stand = p.stand

    def sit(*a, **kw):
        M = stand(*a, **kw)
        for lg in p.g.legs:                                     # only the shoes hang here now
            lg.rotation_euler, lg.location = (0, 0, 0), (0, KN + 0.012, 0.70 + UP)
        return M
    p.stand = sit
    return p


def momarm(m, name="mo", s=-1):
    """Her bare arm, for the keys."""
    import khlong as KH
    return KH.Arm(name, dict(m, nskin=m["wskin"], nnail=m["wnail"], blouse=m["teald"], gold=m["brassk"]), s)


class Keys:
    """Car keys on a ring with a cork float shaped like a fish. Origin: the top of the ring, everything hangs down (-Z). set(M, swing)."""

    def __init__(self, m, name="st_keys"):
        e = self.root = H.empty(name)
        self.ob = [lathe(name + "_r", [(0.0130 + 0.0010 * C(a), 0.0010 * S(a)) for a in [2 * PI * i / 10 for i in range(11)]], m["zincs"], e, (0, 0, 0), 40, False)]
        self.ob[0].matrix_local = tr((0, 0, -0.013)) @ rot(PI / 2, 4, "X")
        self.sw = []
        for k, (a, key) in enumerate(((-0.24, "zincs"), (0.10, "brassk"))):
            q = H.empty(name + "_k", e, (0.002 * k, 0.004 * k - 0.002, -0.025))
            q.rotation_euler.y = a
            self.ob += [lathe(name + "_kh", [(0.0040, -0.0010), (0.0125, -0.0010), (0.0125, 0.0010), (0.0040, 0.0010)], m[key], q, (0, 0, 0), 26, False), bx(name + "_kb", (0, 0, -0.030), (0.0065, 0.0018, 0.036), m[key], q, 0.0)]
            self.ob[-2].matrix_local = tr((0, 0, -0.0085)) @ rot(PI / 2, 4, "X")
            self.ob += [bx(name + "_kt", (0.0040, 0, -0.030 - 0.006 * j), (0.0030, 0.0018, 0.0030), m[key], q, 0.0) for j in range(3)]
            self.sw.append((q, a))
        f = self.f = H.empty(name + "_f", e, (0, 0.005, -0.026))
        D.tube(name + "_st", [V3((0, 0, 0)), V3((0.002, 0, -0.014)), V3((0, 0, -0.028))], 0.0011, m["rope_"], f)
        rows = []
        for u in np.linspace(0, 1, 26):                         # the fish, head up
            w = 0.0185 * math.sqrt(max(0.0, S(PI * min(1, u * 1.18)))) if u < 0.80 else 0.0065 + 0.075 * (u - 0.80)
            d = 0.0085 * (1 - 0.55 * u)
            rows.append([(C(a) * max(w, 0.0006), S(a) * d, -0.028 - 0.072 * u) for a in [2 * PI * i / 28 for i in range(28)]])
        self.ob.append(D.loft(name + "_fi", rows, m["cork"], f))
        for s in (-1, 1):
            self.ob.append(lathe(name + "_ey", [(0.0, 0.0), (0.0026, 0.0), (0.0024, 0.0008), (0.0, 0.0010)], m["trimw"], f, (0, 0, 0), 14, False))
            self.ob[-1].matrix_local = tr((0.0045, s * 0.0078, -0.040)) @ rot(-s * PI / 2, 4, "X")
        self.set()

    def set(self, M=None, sw=0.0):
        self.root.matrix_world = M if M is not None else FAR
        for q, a in self.sw:
            q.rotation_euler.y = a + 0.6 * sw
        self.f.rotation_euler.y = sw


def keyboard(m, at):
    """A small board with three hooks beside the door, on the inside of the wall; faces +Y."""
    e = H.empty("st_kbd", None, at)
    ob = [bx("st_kbb", (0, 0, 0), (0.34, 0.018, 0.11), m["p_aqua"], e, 0.004)]
    for x in (-0.11, 0.0, 0.11):
        ob.append(D.tube("st_khk", [V3((x, 0.008, 0.012)), V3((x, 0.030, 0.008)), V3((x, 0.038, 0.014)), V3((x, 0.038, 0.026))], 0.0024, m["brassk"], e))
    return e, ob


class Wagon:
    """Their car. set(M, tail 0..1)."""

    def __init__(self, m, sc):
        nm = self.nm = N.mats()
        nm["paint"], nm["glass"] = m["carp"], m["pane"]
        nm["own"], self.k = V.emit("st_own", (1.0, 0.92, 0.74), 0.0)
        s = self.s = N.Sedan(nm, sc)
        r = s.root
        bx("st_seat", (0, -0.98, 0.80), (1.24, 0.16, 0.62), m["towb"], r, 0.05), bx("st_dashd", (0, 0.10, 0.70), (1.50, 0.9, 0.50), m["nightg"], r, 0.05)
        for x in (-0.36, 0.36):
            bx("st_seatf", (x, -0.30, 0.86), (0.46, 0.14, 0.66), m["nightg"], r, 0.05), bx("st_seath", (x, -0.33, 1.25), (0.24, 0.09, 0.16), m["nightg"], r, 0.03)
        for x in (-0.44, 0.44):                                 # a rack with a red kayak
            bx("st_rack", (x * 0, -0.52 + x, 1.492), (1.16, 0.035, 0.030), m["nightg"], r, 0.0)
        rows = []
        for u in np.linspace(0, 1, 40):
            w = 0.31 * math.sqrt(max(1e-4, S(PI * u))) ** 1.2
            rows.append([(0.10 + C(a) * w, -2.15 + 3.35 * u, 1.60 + S(a) * 0.115 * (0.4 + 0.6 * S(PI * u)) + 0.10 * abs(2 * u - 1) ** 3) for a in [2 * PI * i / 30 for i in range(30)]])
        D.loft("st_kayak", rows, m["towc"], r)
        s._done()
        self.set()

    def set(self, M=None, brake=0.0, k=0.0):
        s, on = self.s, M is not None
        s.root.matrix_world = M if on else FAR
        for o in s.all:
            o.hide_render = not on
        s.lights(0.0)
        for l_ in s.low:
            l_.energy = 0
        self.k.inputs["Emission Strength"].default_value = 0.02 + 5 * k
        self.nm["mytailk"].inputs["Emission Strength"].default_value = 0.06 + 6.0 * brake
        s.back.energy = 20 * brake * on


class Pal(VD.Mor):
    """Their friend at the grill, with a brown bob: a striped top, or, a moment later, a thick blue sweater."""

    def __init__(self, m, sweater):
        import boskop as BK
        was, VD.HeadM = VD.HeadM, BK.HeadA
        try:
            super().__init__(dict(m, sweat=m["bluek"] if sweater else m["t_str"], jeans=m["khak"], hairm=m["hairc"]), 0.98)
        finally:
            VD.HeadM = was
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]
        for o in list(fam(self.g.root)):
            if o.name.startswith("mom_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, self.g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.86 + V3((-s_ * 0.012, 0, -0.012))
            elif not sweater and o.name.startswith("mom_roll"):
                bpy.data.objects.remove(o)
            elif not sweater and o.name.startswith("l_coat"):
                for v in o.data.vertices:
                    v.co.z = min(v.co.z, 1.272 + 0.02 * max(0.0, v.co.z - 1.272))
        if not sweater:
            bare(self.g, m, m["boyskin"], "t_str", "pl", 0.76)
            lathe("pl_nk", [(0.066, 1.225), (0.058, 1.262), (0.050, 1.30), (0.047, 1.40)], m["boyskin"], self.g.root, (0, 0.010, 0), 44, False)
            ringneck(self.g, m, "t_str", "pl")
        self.hide()

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.16


def pop(m):
    """An orange ice lolly; origin the lower end of the stick, +Z up."""
    m.setdefault("popk", Q.gloss(D.mat("st_popk", (0.72, 0.045, 0.16), 0.3), 0.25, 0.5))
    e = H.empty("st_pop")
    bx("st_pops", (0, 0, 0.045), (0.009, 0.003, 0.095), m["pile"], e, 0.001)
    q = D.loft("st_popi", [[(C(a) * w, S(a) * w * 0.55, z) for a in [2 * PI * i / 26 for i in range(26)]] for z, w in ((0.070, 0.016), (0.072, 0.020), (0.120, 0.021), (0.150, 0.020), (0.163, 0.014), (0.168, 0.005))], m["popk"], e)
    q.name = "st_popi"
    e.matrix_world = FAR
    return e


def tongs(m):
    """Grill tongs: origin in the hand, +Z towards the tips."""
    e = H.empty("st_tong")
    for s in (-1, 1):
        D.tube("st_tonga", [V3((0, 0, -0.06)), V3((s * 0.012, 0, 0.0)), V3((s * 0.022, 0, 0.14)), V3((s * 0.010, 0, 0.30))], 0.004, m["zincs"], e)
    e.matrix_world = FAR
    return e

"""EP59: a back street in Istanbul in the last night of the deep winter. Something stands on the corner and asks questions.
The street runs along +Y down to the water (corner 1 at C1, corner 2 at C2), the tea house inside at TX, its front at FX.
Everything is blue and grey. Only tea is red (and the sign over the tea house). The creature is frozen fleece; it has no human face."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import aldea as AL
import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gloam as Z
import hag as H
import hunan as HU
import khlong as KH
import mere as ME
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import village as V

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
TX, FX = 60.0, 100.0
C1, C2 = 10.0, 24.0                                             # the two corners (middle of the side streets)
SLOPE = 0.045
FONTS = Path(__file__).resolve().parents[2] / "assets/fonts"
SIGN = str(FONTS / "Nunito-Black.ttf")


# ---------------------------------------------------------------- materials
def glassmat(name, k=0.10):
    """Thin glass: you see it only where it turns away from you."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    lw, mr, t, g, mx, ou = N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    lw.inputs["Blend"].default_value = 0.35
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = k, 0.75
    g.inputs["Roughness"].default_value, g.inputs["Color"].default_value = 0.06, (0.86, 0.93, 1.0, 1)
    t.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1)
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], mx.inputs[0]), nt.links.new(t.outputs[0], mx.inputs[1]), nt.links.new(g.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], ou.inputs["Surface"])
    return m


def fleecemat(name, a, b, frost=(0.62, 0.70, 0.78)):
    """Matted wool: a at the root, b in the middle, ice at the tips (point attribute "tip" 0..1)."""
    m = D.mat(name, a, 1.0, b, 30, 0.0)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    N = nt.nodes.new
    at, rp = N("ShaderNodeAttribute"), N("ShaderNodeValToRGB")
    at.attribute_name = "tip"
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (*[c * 0.35 for c in a], 1), 1.0, (*frost, 1)
    e.new(0.35).color, e.new(0.72).color = (*a, 1), (*b, 1)
    for q in [q for q in nt.links if q.to_socket == p.inputs["Base Color"]]:
        nt.links.remove(q)
    nt.links.new(at.outputs["Fac"], rp.inputs[0]), nt.links.new(rp.outputs[0], p.inputs["Base Color"])
    return m


def teamat(name="k_tea"):
    """Black tea against a light: red, and brighter towards the top."""
    m, b = V.emit(name, (0.95, 0.050, 0.010), 0.9)
    nt = m.node_tree
    N = nt.nodes.new
    tc, sx, mr, mu = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeMath")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 0.075, 0.45, 1.35
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", 0.42
    nt.links.new(tc.outputs["Object"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], mu.inputs[0]), nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.16, 0.012, 0.004, 1), 0.08
    return m, mu.inputs[1]


def frostpane(name="k_frost"):
    """Ice ferns that grow over the picture from its edges (assets/horror/zem_frost.png: when a point freezes, how bright, when the haze comes).
    Returns the material and how far it has come (0..1)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = nt.nodes.new, nt.links.new
    tc, mp, im, sp, em, t, mx, ou = (N("ShaderNode" + q) for q in ("TexCoord", "Mapping", "TexImage", "SeparateColor", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
    im.image = bpy.data.images.load(str(FONTS.parent / "horror/zem_frost.png"))
    im.image.colorspace_settings.name, im.extension = "Non-Color", "EXTEND"
    mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = (0.5, 0.5, 0), (0.94 / 1.125, 0.94 / 2.0, 1)
    ln(tc.outputs["Object"], mp.inputs["Vector"]), ln(mp.outputs[0], im.inputs[0]), ln(im.outputs["Color"], sp.inputs[0])
    k = N("ShaderNodeValue")

    def M(op, a, b, c=None):
        q = N("ShaderNodeMath")
        q.operation = op
        q.use_clamp = op != "SUBTRACT"
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    grown = M("MULTIPLY", M("SUBTRACT", k.outputs[0], sp.outputs[0]), 14.0)
    fern = M("MULTIPLY", grown, sp.outputs[1])
    haze = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", k.outputs[0], sp.outputs[2]), 2.6), 0.62)
    al = M("ADD", M("MULTIPLY", fern, 0.85), haze)
    ln(al, mx.inputs[0]), ln(t.outputs[0], mx.inputs[1]), ln(em.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    rp = N("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].color, e[1].color = (0.17, 0.25, 0.32, 1), (0.70, 0.82, 0.90, 1)
    ln(fern, rp.inputs[0]), ln(rp.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 0.55
    return m, k.outputs[0]


def mats():
    m = AL.mats()
    n, me = D.mat, BI._metal
    tones = [((0.150, 0.150, 0.150), (0.090, 0.092, 0.096)), ((0.120, 0.150, 0.175), (0.070, 0.092, 0.112)), ((0.180, 0.170, 0.155), (0.110, 0.104, 0.096)), ((0.095, 0.105, 0.112), (0.055, 0.062, 0.068)), ((0.200, 0.215, 0.220), (0.125, 0.140, 0.148))]
    for k, (a, b) in enumerate(tones):
        m[f"clap{k}"] = n(f"k_clap{k}", a, 0.92, b, 7, 0.45)
    m.update(
        plast=n("k_plast", (0.215, 0.225, 0.235), 0.95, (0.145, 0.155, 0.165), 3.0, 0.5), trim=n("k_trim", (0.120, 0.122, 0.124), 0.8, (0.075, 0.078, 0.082), 18, 0.3), snowk=n("k_snow", (0.60, 0.70, 0.80), 0.72, (0.52, 0.62, 0.73), 5, 0.16),
        trod=n("k_trod", (0.34, 0.41, 0.48), 0.55, (0.20, 0.25, 0.30), 9, 0.5), rimek=n("k_rime", (0.66, 0.75, 0.84), 0.62, (0.42, 0.50, 0.58), 26, 0.45), ironk=me(n("k_iron", (0.42, 0.45, 0.50), 0.40, (0.16, 0.17, 0.19), 40, 0.35), 0.80),
        horn=n("k_horn", (0.055, 0.055, 0.060), 0.4), paw=n("k_paw", (0.145, 0.150, 0.162), 1.0, (0.085, 0.090, 0.100), 130, 1.0), under=n("k_under", (0.030, 0.032, 0.037), 1.0, (0.016, 0.017, 0.020), 20, 0.6),
        brassk=me(n("k_brass", (0.42, 0.33, 0.20), 0.26, (0.27, 0.21, 0.13), 14, 0.12), 0.95), wool_k=n("k_woolk", (0.075, 0.085, 0.100), 0.95, (0.045, 0.052, 0.062), 210, 0.4), blackw=n("k_blackw", (0.046, 0.050, 0.058), 0.95, (0.026, 0.029, 0.035), 210, 0.45), glove=n("k_glove", (0.070, 0.074, 0.084), 0.95, (0.040, 0.043, 0.050), 300, 0.8),
        blackn=n("k_blackn", (0.062, 0.066, 0.076), 0.95), china=n("k_china", (0.60, 0.64, 0.68), 0.25), tile_=n("k_tile", (0.42, 0.47, 0.50), 0.2, (0.36, 0.42, 0.46), 3), wood_=n("k_wood", (0.120, 0.092, 0.070), 0.55, (0.075, 0.058, 0.045), 8, 0.4),
        knitk=n("k_knit", (0.150, 0.165, 0.185), 1.0, (0.095, 0.106, 0.122), 420, 0.35), shirtk=n("k_shirt", (0.42, 0.45, 0.48), 0.9, (0.36, 0.39, 0.42), 300, 0.1), apronk=n("k_apron", (0.36, 0.41, 0.46), 0.9, (0.31, 0.36, 0.41), 14, 0.15), scarfk=n("k_scarf", (0.10, 0.14, 0.19), 1.0, (0.06, 0.09, 0.13), 160, 0.9),
        capk=n("k_cap", (0.040, 0.044, 0.050), 0.85, (0.022, 0.025, 0.029), 220, 0.4), greyk=n("k_grey", (0.36, 0.38, 0.40), 0.6, (0.26, 0.28, 0.30), 60), oldk=RU.skin("k_old", (0.520, 0.365, 0.280), (0.455, 0.305, 0.230), (0.470, 0.220, 0.180), (0.150, 0.095, 0.075)),
        iceskin=RU.skin("k_iceskin", (0.500, 0.560, 0.620), (0.420, 0.490, 0.560), (0.400, 0.430, 0.520), (0.170, 0.210, 0.270)), glassk=glassmat("k_glass"), pane=Q.gloss(n("k_pane", (0.012, 0.018, 0.024), 0.12), 0.12, 0.6), cable=n("k_cable", (0.012, 0.013, 0.015), 0.8),
        fleece=fleecemat("k_fleece", (0.115, 0.120, 0.132), (0.215, 0.225, 0.245)), fleeceh=fleecemat("k_fleeceh", (0.150, 0.158, 0.172), (0.290, 0.305, 0.330)), icek=Q.gloss(n("k_ice", (0.50, 0.62, 0.72), 0.10, (0.40, 0.53, 0.64), 4), 0.08, 0.8))
    m["deepk"] = n("k_deep", (0.020, 0.025, 0.033), 1.0, (0.009, 0.012, 0.017), 90, 1.0)
    m["tea"], m["teaW"] = teamat()
    m["eyek"], m["eyekW"] = V.emit("k_eye", (0.42, 0.74, 1.0), 0.0)
    m["neon"], m["neonW"] = V.emit("k_neon", (1.0, 0.055, 0.020), 0.0)
    m["bulbk"], m["bulbkW"] = V.emit("k_bulb", (0.80, 0.92, 1.0), 4.0)
    m["glowk"], m["glowkW"] = V.emit("k_glow", (0.88, 0.80, 0.66), 0.0)
    nt = m["glowk"].node_tree                                   # steam runs down the lit glass
    em = m["glowkW"]
    ge, mp, ns, rp = (nt.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
    mp.inputs["Scale"].default_value, ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = (2.2, 1.0, 0.9), 2.6, 5.0
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.34, 0.66
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.36, 0.33, 0.28, 1), (0.92, 0.84, 0.70, 1)
    nt.links.new(ge.outputs["Position"], mp.inputs[0]), nt.links.new(mp.outputs[0], ns.inputs["Vector"]), nt.links.new(ns.outputs[0], rp.inputs[0]), nt.links.new(rp.outputs[0], em.inputs["Emission Color"])
    m["frost"], m["frostW"] = frostpane()
    return m


# ---------------------------------------------------------------- the street
def gz(x, y):
    """Height of the snow in the street (arrays)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = V.nz(np.ravel(x), np.ravel(y), 0.7).reshape(np.shape(x))
    q = V.nz(np.ravel(x) * 1.0 + 40, np.ravel(y), 3.1).reshape(np.shape(x))
    side = np.minimum(np.abs(y - C1), np.abs(y - C2))           # no bank where the side street comes in
    bank = np.clip((np.abs(x) - 1.25) / 0.9, 0, 1) ** 1.6 * 0.26 * np.clip((side - 1.2) / 0.8, 0.15, 1)
    return -SLOPE * y + 0.030 * n + 0.012 * q + bank * (1 + 0.4 * n)


def h(x, y):
    return float(gz(np.array([x]), np.array([y]))[0])


def heap(name, m, par, at, r, seed=1):
    return CN.heap(name, m["snowk"], par, at, r, seed)


def icicles(name, m, par, x0, x1, y, z, n, seed, long=0.30):
    r = random.Random(seed)
    for _ in range(n):
        L = long * r.uniform(0.25, 1.0) ** 1.4
        w = 0.010 + 0.022 * L
        lathe(name, [(0.0005, -L), (w * 0.35, -L * 0.6), (w * 0.8, -L * 0.2), (w, 0.0)], m["icek"], par, (r.uniform(x0, x1), y + r.uniform(-0.02, 0.02), z), n=8)


def house(m, M, w, floors, tone, seed, bay=True, door=True, lit=()):
    """An old wooden house. Front in the plane y = 0 looking to -Y, w wide; the upper floors hang over the street."""
    r, root = random.Random(seed), H.empty("k_house")
    H1, HF, dp = 2.75, 2.65, 5.0
    clap, trim, stone = m[f"clap{tone}"], m["trim"], m["plast"]
    bT, bS, bP, bC = [], [], [], []                             # trim, plaster, panes, boards
    A = lambda L, c, s, R=None: L.append((tr(c) @ (R or Matrix()), s))    # noqa: E731
    top = H1 + HF * (floors - 1)
    A(bS, (0, dp / 2, H1 / 2 - 1.0), (w, dp, H1 + 2.0))
    A(bS, (0, dp / 2 + 0.02, H1 + (top - H1) / 2), (w - 0.02, dp, top - H1))

    def boards(x0, x1, y, z0, z1, R=None, c=(0, 0, 0)):
        z = z0
        while z < z1 - 0.02:
            hb = 0.155 + r.uniform(-0.01, 0.01)
            q = tr(c) @ (R or Matrix()) @ tr(((x0 + x1) / 2, y - 0.012, z + hb / 2)) @ rot(0.10, 4, "X") @ rot(r.uniform(-0.003, 0.003), 4, "Y")
            bC.append((q, (x1 - x0, 0.020, hb + 0.012)))
            z += hb

    def window(x, y, z, ww, hh, on=False, R=None, c=(0, 0, 0)):
        G = tr(c) @ (R or Matrix())
        for q, s in (((x - ww / 2 - 0.035, y - 0.045, z), (0.07, 0.07, hh + 0.14)), ((x + ww / 2 + 0.035, y - 0.045, z), (0.07, 0.07, hh + 0.14)), ((x, y - 0.050, z + hh / 2 + 0.05), (ww + 0.22, 0.10, 0.09)), ((x, y - 0.070, z - hh / 2 - 0.04), (ww + 0.20, 0.15, 0.06)),
                     ((x, y - 0.035, z), (0.035, 0.03, hh)), ((x, y - 0.035, z + hh * 0.16), (ww, 0.03, 0.035))):
            bT.append((G @ tr(q), s))
        (bP if not on else glow).append((G @ tr((x, y - 0.022, z)), (ww, 0.012, hh)))
        p = G @ V3((x, y - 0.085, z - hh / 2 - 0.010))
        o = heap("k_sillsnow", m, None, (0, 0, 0), (ww * 0.56, 0.075, 0.055), r.randrange(99))
        o.matrix_world = tr(p) @ (R or Matrix())
        o.parent = root
    glow = []
    # the ground floor: a door on one side, a barred window on the other
    sd = r.choice((-1, 1))
    if door:
        x = sd * w * 0.24
        A(bP, (x, -0.012, 1.02), (0.92, 0.03, 2.04))
        for q, s in (((x - 0.50, -0.05, 1.06), (0.09, 0.11, 2.20)), ((x + 0.50, -0.05, 1.06), (0.09, 0.11, 2.20)), ((x, -0.07, 2.20), (1.20, 0.16, 0.12)), ((x, -0.16, 0.06), (1.25, 0.40, 0.16))):
            A(bT, q, s)
        for a, b, zc in ((-0.21, 0.34, 0.55), (0.21, 0.34, 0.55), (-0.21, 0.34, 1.45), (0.21, 0.34, 1.45)):
            A(bT, (x + a, -0.035, zc), (b, 0.022, 0.74))
        heap("k_stepsnow", m, root, (x + 0.2, -0.20, 0.13), (0.55, 0.17, 0.07), seed)
    xw = -sd * w * 0.22
    window(xw, 0, 1.45, 0.72, 1.00)
    for k in range(5):
        A(bT, (xw - 0.28 + 0.14 * k, -0.085, 1.45), (0.014, 0.014, 1.06))
    # the upper floors
    for f in range(floors - 1):
        z0 = H1 + HF * f
        boards(-w / 2, w / 2, 0, z0, z0 + HF)
        A(bT, (0, -0.05, z0 + 0.02), (w + 0.06, 0.12, 0.15))
        if not bay or f == floors - 2 and floors > 3:
            for k in range(3):
                window((k - 1) * w * 0.31, 0, z0 + 1.36, 0.62, 1.30, (f, k) in lit)
    for x in (-w / 2, w / 2):
        A(bT, (x, -0.025, H1 + (top - H1) / 2), (0.14, 0.09, top - H1))
    if bay:                                                     # the bay that hangs over the street, on wooden brackets
        nb = max(1, floors - 2 if floors > 3 else floors - 1)
        bw, bd, z0, z1 = w * 0.62, 0.62, H1 + 0.12, H1 + HF * nb
        A(bS, (0, -bd / 2, (z0 + z1) / 2), (bw - 0.03, bd - 0.03, z1 - z0))
        boards(-bw / 2, bw / 2, -bd, z0, z1)
        for s in (-1, 1):
            boards(-bd / 2, bd / 2, 0, z0, z1, rot(s * PI / 2, 4, "Z"), (s * bw / 2, -bd / 2, 0))
            A(bT, (s * bw / 2, -bd, (z0 + z1) / 2), (0.11, 0.11, z1 - z0))
            for x in (s * bw * 0.42,):
                for j in range(6):
                    a = j / 5 * PI / 2
                    A(bT, (x, -0.06 - 0.46 * (1 - C(a)), z0 - 0.62 + 0.56 * S(a)), (0.10, 0.13, 0.17), rot(-(PI / 2 - a) * 0.9, 4, "X"))
        A(bT, (0, -bd / 2 - 0.02, z0), (bw + 0.10, bd + 0.10, 0.12)), A(bT, (0, -bd / 2 - 0.04, z1), (bw + 0.18, bd + 0.16, 0.10))
        for f in range(nb):
            for k in range(3):
                window((k - 1) * bw * 0.31, -bd, H1 + HF * f + 1.40, bw * 0.22, 1.35, (f, k) in lit)
        heap("k_baysnow", m, root, (0, -bd / 2 - 0.06, z1 + 0.02), (bw * 0.56, bd * 0.62, 0.20), seed + 3)
        icicles("k_icicle", m, root, -bw / 2, bw / 2, -bd - 0.10, z1 - 0.04, 9, seed)
    A(bT, (0, 1.2, top + 0.04), (w + 0.5, 3.6, 0.10))           # the eaves
    heap("k_roofsnow", m, root, (0, 1.3, top + 0.08), (w * 0.60, 2.1, 0.55), seed + 5)
    icicles("k_icicle", m, root, -w / 2, w / 2, -0.58, top, 14, seed + 1, 0.45)
    for nm, L, mt in (("k_trim", bT, trim), ("k_plast", bS, stone), ("k_pane", bP, m["pane"]), ("k_clap", bC, clap), ("k_litpane", glow, m["glowk"])):
        if L:
            BZ.boxes(nm, L, mt, root)
    root.matrix_world = M
    return root


class Lamp:
    """An iron arm on the corner of a house and a tin shade under it. set(on, cam)."""

    def __init__(self, m, at, side):
        r = self.root = H.empty("k_lamp")
        D.tube("k_arm", [V3((side * 0.62, 0, 0.30)), V3((side * 0.40, 0, 0.42)), V3((side * 0.10, 0, 0.36)), V3((0, 0, 0.17))], 0.016, m["cable"], r)
        lathe("k_shade", [(0.026, 0.20), (0.034, 0.12), (0.060, 0.09), (0.190, 0.0), (0.200, -0.008), (0.186, -0.004), (0.050, 0.070)], m["trim"], r, n=36, cap=False)
        lathe("k_bulb", [(0.0005, -0.045), (0.030, -0.030), (0.040, 0.0), (0.028, 0.040), (0.016, 0.070)], m["bulbk"], r, n=20).visible_shadow = False
        heap("k_lampsnow", m, r, (0, 0, 0.075), (0.150, 0.150, 0.075), 4)
        r.matrix_world = tr(at)
        self.at = V3(at)
        self.li = BZ.lamp("k_lampl", "SPOT", (0.72, 0.88, 1.0), 0.0, 0.05)
        self.li.data.spot_size, self.li.data.spot_blend = 2.35, 0.55
        self.li.matrix_world = tr(V3(at) + V3((0, 0, -0.06)))
        self.ha, self.hb = HU.halo("k_lamph", (0.66, 0.84, 1.0)), HU.halo("k_lampg", (0.62, 0.80, 1.0))

    def set(self, k, cam):
        self.li.data.energy = 520 * k
        c = V3(cam)
        d = (c - self.at).normalized()
        self.ha(tuple(self.at + d * 0.10), cam, 0.55, 0.55 * k), self.hb(tuple(self.at + V3((0, 0, -0.35)) + d * 0.25), cam, 2.1, 0.16 * k)


class Street:
    """Two rows of wooden houses down to the water. Corner 1: a side street to the left at C1, its lamp on the right. Corner 2: to the right at C2, its lamp on the left."""
    W2 = 2.35

    def __init__(self, m, seed=2):
        self.m, r = m, H.empty("k_street")
        self.root = r
        self.ground = V.grid("k_ground", 330, 620, lambda u, v: (-16 + 32 * u, -6 + 66 * v, gz(-16 + 32 * u, -6 + 66 * v)), m["snowk"])
        self.ground.parent = r
        rg = random.Random(seed)
        L = [("L", 4.0, 5.0, 3, 1, True), ("L", -1.2, 5.2, 4, 0, False), ("L", 15.0, 5.4, 3, 2, True), ("L", 20.4, 5.2, 4, 3, True), ("L", 25.6, 5.0, 3, 4, True), ("L", 30.8, 5.2, 3, 0, False), ("L", 36.2, 5.4, 4, 1, True), ("L", 41.6, 5.2, 3, 2, True),
             ("R", -0.6, 5.2, 3, 3, True), ("R", 4.7, 5.2, 4, 2, True), ("R", 10.1, 5.4, 3, 0, False), ("R", 15.6, 5.4, 4, 4, False), ("R", 19.9, 3.1, 3, 1, True), ("R", 28.9, 5.0, 4, 3, True), ("R", 34.1, 5.2, 3, 2, True), ("R", 39.4, 5.2, 3, 0, True)]
        self.houses = []
        for k, (sd, y, w, fl, tone, bay) in enumerate(L):
            s = -1 if sd == "L" else 1
            lit = {(rg.randrange(2), rg.randrange(3))} if k in (6, 14) else ()
            M = tr((s * (self.W2 + 0.10), y, -SLOPE * y - 0.02)) @ rot(-s * PI / 2, 4, "Z")
            o = house(m, M, w - 0.10, fl, tone, 30 + k, bay, True, lit)
            o.parent = r
            self.houses.append(o)
        for (x, y, a) in ((-9.0, C1 + 3.3, 0.0), (-9.0, C1 - 3.4, PI), (9.0, C2 + 3.4, 0.0), (9.0, C2 - 3.3, PI)):    # what stands in the side streets
            o = house(m, tr((x, y, -SLOPE * y - 0.05)) @ rot(a, 4, "Z"), 6.2, 3, rg.randrange(5), rg.randrange(999), True, True)
            o.parent = r
        for y, a, b in ((2.0, 5.6, 5.0), (7.4, 5.2, 6.1), (13.4, 6.0, 5.4), (19.0, 5.6, 6.2), (27.5, 6.0, 5.2)):       # cables with snow on them
            z = -SLOPE * y
            P = [V3((-2.3 + 4.6 * u, y + 0.5 * u, z + a + (b - a) * u - 0.32 * S(PI * u))) for u in np.linspace(0, 1, 22)]
            D.tube("k_cable", P, 0.011, m["cable"], r), D.tube("k_cablesnow", [p + V3((0, 0, 0.018)) for p in P[2:-3]], 0.017, m["snowk"], r)
        self.lamp = [Lamp(m, (self.W2 - 0.50, C1 - 1.05, h(1.8, C1 - 1.05) + 3.15), 1), Lamp(m, (-self.W2 + 0.50, C2 - 1.10, h(-1.8, C2 - 1.1) + 3.15), -1)]
        # the far shore: water, a dark hill with small lights, domes
        self.sea = Q.plane("k_sea", -260, 260, 62, 700, -9.0, m["pane"], 2, 2, r)
        n = 400
        X = np.linspace(-260, 260, n)
        z = 26 + 14 * np.sin(X * 0.013 + 1) + 6 * np.sin(X * 0.041) + 1.5 * np.sin(X * 0.7)
        for c, w, hh in ((-34, 13, 26), (52, 9, 19)):           # a dome and its two thin towers, twice
            q = np.clip(1 - ((X - c) / w) ** 2, 0, None) ** 0.5
            z = np.maximum(z, (30 + hh * 0.62 * q) * (np.abs(X - c) < w))
            for s in (-1, 1):
                z = np.maximum(z, (30 + hh * 1.28) * (np.abs(X - c - s * w * 1.25) < 0.75))
        self.shore = E.solid("k_shore", [(x, 640, -9) for x in X] + [(x, 640, q) for x, q in zip(X, z)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], BI.air(D.mat("k_shorem", (0.03, 0.04, 0.05), 1.0), 0.004), r, False)
        dots, w_ = V.emit("k_dots", (0.75, 0.88, 1.0), 1.4)
        q = np.random.default_rng(4)
        P = np.stack([q.uniform(-200, 200, 130), np.full(130, 636.0), -7 + 32 * q.random(130) ** 1.6], 1)
        E.Specks("k_far", 130, dots, 0.55, 5, 1.0).set(P, 0.0)
        far = [o for o in bpy.data.objects if o.name.startswith("k_far")][0]
        far.parent = r

    def set(self, on, cam=(0, 0, 0), l1=1.0, l2=1.0):
        self.root.location.z = 0 if on else -500
        self.lamp[0].set(l1 if on else 0.0, cam), self.lamp[1].set(l2 if on else 0.0, cam)


# ---------------------------------------------------------------- it
class Fleece:
    """n strands of matted wool with k points each. set(points (n, k, 3))."""

    def __init__(self, name, n, k, m, w0=0.0042, seed=3, white=0.0):
        r = np.random.default_rng(seed)
        self.n, self.k = n, k
        b = np.arange(n)[:, None] * 2 * k
        j = np.arange(k - 1)
        F = np.stack([b + j, b + j + 1, b + k + j + 1, b + k + j], -1).reshape(-1, 4)
        self.o = E.solid(name, np.zeros((n * 2 * k, 3)) + (0, 0, -300), F, m)
        u = np.linspace(0, 1, k)
        self.w = (w0 * r.uniform(0.6, 1.3, (n, 1)) * (1 - 0.75 * u[None] ** 2))[..., None]
        self.sd = r.normal(size=(n, 1, 3))
        a = self.o.data.attributes.new("tip", "FLOAT", "POINT")
        tip = np.clip(u[None] * r.uniform(0.7, 1.15, (n, 1)) + r.normal(size=(n, 1)) * 0.05 + np.broadcast_to(white, (n,))[:, None], 0, 1)
        a.data.foreach_set("value", np.concatenate([tip, tip], 1).astype(np.float32).ravel())

    def set(self, P=None):
        self.o.hide_render = self.o.hide_viewport = P is None
        if P is None:
            return
        t = np.gradient(P, axis=1)
        sd = np.cross(t, self.sd)
        sd /= np.linalg.norm(sd, axis=2)[..., None] + 1e-9
        self.o.data.vertices.foreach_set("co", np.concatenate([P - sd * self.w, P + sd * self.w], 1).reshape(-1, 3).astype(np.float32).ravel())
        self.o.data.update()


class Comb:
    """An iron comb for wool: two rows of long teeth in a bar, a wooden grip. Held at the origin, grip along Z, teeth to -Y."""

    def __init__(self, m):
        r = self.root = H.empty("k_comb")
        lathe("k_grip", [(0.0005, -0.150), (0.020, -0.146), (0.024, -0.10), (0.019, 0.0), (0.023, 0.10), (0.018, 0.19), (0.013, 0.215)], m["wood_"], r, n=22)
        lathe("k_ferrule", [(0.021, 0.185), (0.023, 0.19), (0.021, 0.235), (0.012, 0.250)], m["ironk"], r, n=22)
        bx("k_bar", (0, 0, 0.268), (0.330, 0.052, 0.050), m["ironk"], r)
        for q in range(2):
            for k in range(15):
                x = -0.150 + 0.0214 * k + 0.0107 * q
                D.tube("k_tooth", [V3((x, -0.020 - 0.0 * q, 0.257 + 0.022 * q)), V3((x, -0.120, 0.260 + 0.022 * q)), V3((x * 1.02, -0.205, 0.246 + 0.022 * q))], 0.0032, m["ironk"], r)
        for k in range(6):
            lathe("k_combice", [(0.0004, -0.05 - 0.02 * (k % 3)), (0.006, -0.012), (0.009, 0.0)], m["icek"], r, (-0.13 + 0.05 * k, 0.0, 0.245), n=8)

    def set(self, M=None):
        self.root.matrix_world = M or FAR


class Kara:
    """Two and a half metres of frozen fleece, bent forward. Two pale eyes far inside, bells on a rope, long arms. It looks to -Y.
    pose(M, ...): hands: for each arm None or (grip place, direction of what it holds, where the back of the hand looks), all in the world."""
    TAB = np.array([(0.0, 0.46, 0.43, 0.0), (0.30, 0.45, 0.42, 0.0), (0.72, 0.385, 0.37, 0.0), (1.20, 0.330, 0.32, 0.0), (1.62, 0.400, 0.36, 0.03), (1.95, 0.465, 0.37, 0.07), (2.22, 0.400, 0.33, 0.09), (2.40, 0.270, 0.24, 0.08), (2.50, 0.09, 0.09, 0.07)])    # z, half width, half depth, y
    HC, HR = np.array((0.0, -0.46, 2.12)), np.array((0.205, 0.235, 0.315))
    SH = 0.41, -0.03, 1.94
    BELT, BR = 1.24, (0.405, 0.390)                             # where the rope is, how wide it is
    L1, L2 = 0.74, 0.74

    def __init__(self, m, seed=5):
        self.m, r = m, np.random.default_rng(seed)
        self.root, self.hd = H.empty("k_kara"), H.empty("k_karah")
        T = self.TAB
        D.loft("k_core", [[(C(a) * w * 0.94 * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, z * 3))), y + S(a) * d * 0.94 * (1 + 0.05 * noise.noise((C(a) * 2 + 7, S(a) * 2, z * 3))), z) for a in [2 * PI * i / 40 for i in range(40)]] for z, w, d, y in T], m["under"], self.root)
        D.loft("k_corehead", [[(C(a) * self.HR[0] * 0.93 * C(b), S(a) * self.HR[1] * (0.93 if S(a) > -0.2 else 0.93 - 0.16 * min(1, (-S(a) - 0.2) * 2.5) * max(0, 1 - abs(b - 0.05) / 0.5)) * C(b), self.HR[2] * 0.93 * S(b)) for a in [2 * PI * i / 32 for i in range(32)]] for b in np.linspace(-1.50, 1.50, 18)], m["deepk"], self.hd)
        # where the locks grow: 5 strands to a lock
        nl, per = 2700, 11
        z = 2.45 * r.random(nl) ** 0.85 + 0.03
        a = r.uniform(0, 2 * PI, nl)
        w, d, y = (np.interp(z, T[:, 0], T[:, q]) for q in (1, 2, 3))
        p = np.stack([np.cos(a) * w * 0.95, y + np.sin(a) * d * 0.95, z], 1)
        nn = np.stack([np.cos(a) / w, np.sin(a) / d, 0.25 + 0 * a], 1)
        nn /= np.linalg.norm(nn, axis=1)[:, None]
        ln = r.uniform(0.26, 0.50, nl) * np.clip(z / 0.42, 0.30, 1)
        self.bd = self._locks(r, p, nn, ln, per)
        self.fb = Fleece("k_fur", nl * per, 8, m["fleece"], 0.0031, 7, np.repeat(np.clip((z - 1.95) / 0.35, 0, 1) * 0.40, per))
        nh = 1100
        v = r.normal(size=(nh, 3))
        v /= np.linalg.norm(v, axis=1)[:, None]
        v = v[(v[:, 2] > -0.45)]
        keep = ~((v[:, 1] < -0.55) & (np.abs(v[:, 0]) < 0.55) & (np.abs(v[:, 2] - 0.03) < 0.19))                         # there it looks out
        v = v[keep]
        crown = np.array((0.0, 0.25, 0.97))
        f = v - crown * (v @ crown)[:, None]
        ln = r.uniform(0.24, 0.46, len(v))
        brow = (v[:, 1] < -0.10) & (v[:, 2] > 0.20) & (np.abs(v[:, 0]) < 0.75)                                              # over the hole the locks part and end early
        ln = np.where(brow, np.minimum(ln, 0.030 + 0.23 * np.clip(v[:, 2] - 0.26, 0, 1) + 0.30 * np.clip(np.abs(v[:, 0]) - 0.40, 0, 1)), ln)
        over = brow & (r.random(len(v)) < 0.34)                 # but some hang down over it: there is no face, only something behind the wool
        ln = np.where(over, r.uniform(0.16, 0.34, len(v)), ln)
        f = f + np.where(brow & ~over, 1, 0)[:, None] * np.stack([1.1 * np.sign(v[:, 0]) * (0.35 + np.abs(v[:, 0])), 0 * v[:, 0], 0 * v[:, 0]], 1)
        self.hl = self._locks(r, v * self.HR * 0.95, v * 0.62 + f * 0.75, ln, 13)
        self.fh = Fleece("k_furh", len(v) * 13, 8, m["fleeceh"], 0.0026, 8, np.repeat(np.clip((v[:, 2] - 0.55) / 0.4, 0, 1) * 0.38, 13))
        # arms: locks along the bone, u 0 shoulder .. 1 wrist
        self.arm = []
        for s in (-1, 1):
            na = 620
            u, an = r.random(na) * 1.02, r.uniform(0, 2 * PI, na)
            la = r.uniform(0.16, 0.36, na) * (1 - 0.25 * u)
            hnd = B.Hand(f"k_paw{s}", m["paw"], m["horn"], s=s, arm=0.20, size=1.52, thin=1.30, knob=0.03)
            core = [D.tube("k_armcore", [V3((0, 0, 0)), V3((0, 0, 0.5)), V3((0, 0, 1.0))], 0.1, m["under"], None) for _ in range(2)]
            self.arm.append(dict(s=s, u=u, a=an, l=la, j=r.normal(size=(na, 11, 3)), ph=r.uniform(0, 6, na), f=Fleece(f"k_fura{s}", na * 11, 7, m["fleece"], 0.0030, 9 + s), h=hnd, core=core))
        # a rope with nine bells, and ice
        D.tube("k_rope", [V3((C(a) * (self.BR[0] + 0.02), S(a) * (self.BR[1] + 0.02), self.BELT + 0.012 * S(3 * a))) for a in [2 * PI * i / 60 for i in range(61)]], 0.020, m["rope"], self.root)
        self.bells = []
        for k in range(9):
            a = -PI / 2 + (k - 4) * 0.36
            e = H.empty("k_belle", self.root, (C(a) * (self.BR[0] + 0.045), S(a) * (self.BR[1] + 0.045), self.BELT - 0.012))
            e.scale = (1.25, 1.25, 1.25)
            lathe("k_bell", [(0.012, 0.0), (0.017, -0.012), (0.030, -0.030), (0.034, -0.062), (0.044, -0.090), (0.041, -0.090), (0.030, -0.060)], m["brassk"], e, n=24, cap=False), lathe("k_clap_", [(0.0005, -0.104), (0.010, -0.096), (0.003, -0.080), (0.003, -0.03)], m["ironk"], e, n=10)
            self.bells.append((e, r.uniform(0, 6)))
        self.ice = []
        for k in range(34):
            q = int(r.integers(nl))
            L = r.uniform(0.05, 0.14)
            lathe("k_kice", [(0.0004, -L), (0.0035, -L * 0.5), (0.007, 0.0), (0.0004, 0.006)], m["icek"], self.root, tuple(p[q] + nn[q] * 0.10 - np.array((0, 0, 0.18))), n=8)
        self.eyes = [lathe("k_eyeb", [(0.0003, -0.0085), (0.0060, -0.0060), (0.0085, 0.0), (0.0060, 0.0060), (0.0003, 0.0085)], m["eyek"], self.hd, (s * 0.066, -0.205, 0.016), n=18) for s in (-1, 1)]
        self.gl = [HU.halo(f"k_eyeh{q}", (0.40, 0.70, 1.0)) for q in range(2)]
        self.hide()

    @staticmethod
    def _locks(r, p, n, ln, per):
        q = len(p)
        return dict(p=np.repeat(p, per, 0), n=np.repeat(n, per, 0), l=np.repeat(ln, per) * r.uniform(0.8, 1.1, q * per), j=r.normal(size=(q * per, 3)), g=np.repeat(r.normal(size=(q, 3)), per, 0), ph=np.repeat(r.uniform(0, 6, q), per))

    @staticmethod
    def _grow(d, k, t, down, sway):
        """Strands leave the skin along n, then hang; the strands of one lock meet again at its tip."""
        s = np.linspace(0, 1, k)[None, :, None]
        L = d["l"][:, None, None]
        wob = 0.10 * d["g"][:, None] * s * (1 - 0.3 * s) + 0.16 * sway * np.sin(2.1 * t + d["ph"])[:, None, None] * s ** 2 * np.array((1.0, 0.5, 0.0))
        side = d["j"][:, None] * 0.016 * np.sin(np.pi * np.clip(s * 0.85 + 0.12, 0, 1))
        curl = 0.018 * np.sin(9 * s + d["ph"][:, None, None]) * d["g"][:, None]
        return d["p"][:, None] + L * (d["n"][:, None] * (0.42 * s - 0.22 * s ** 2) + down * (0.95 * s ** 1.35) + wob + curl) + side

    def pose(self, M, t=0.0, lean=0.0, turn=0.0, nod=0.0, tilt=0.0, hands=(None, None), hint=(0.7, 0.35, -0.6), sway=0.3, eyes=1.0, step=0.0, cam=None):
        """lean: how far it bends over (radians, forward)."""
        for o in self.objs():
            o.hide_render = o.hide_viewport = False
        bob = 0.012 * S(1.3 * t)
        Bd = M @ tr((0, 0, bob)) @ rot(0.035 * S(PI * step), 4, "Y")

        def bend(P):                                            # the back bends from the knees up
            P = np.asarray(P, float)
            z = np.clip(P[..., 2] - 0.5, 0, None)
            a = lean * np.clip(z / 1.2, 0, 1.25) * 0.8
            out = P.copy()
            out[..., 1] = P[..., 1] * np.cos(a) - z * np.sin(a)
            out[..., 2] = np.minimum(P[..., 2], 0.5) + z * np.cos(a) + P[..., 1] * np.sin(a)
            return out
        A4 = np.array(Bd)
        world = lambda P: P @ A4[:3, :3].T + A4[:3, 3]          # noqa: E731
        self.root.matrix_world = Bd
        for o, co in self.rest:                                 # the solid body bends too
            o.data.vertices.foreach_set("co", bend(co).astype(np.float32).ravel()), o.data.update()
        P = self._grow(self.bd, 8, t, np.array((0, 0.0, -1.0)), sway)
        q = np.sqrt((P[..., 0] / self.BR[0]) ** 2 + (P[..., 1] / self.BR[1]) ** 2)                                             # the rope ties it in
        tie = np.exp(-((P[..., 2] - self.BELT) / 0.075) ** 2) * np.clip(q - 1, 0, None) / np.maximum(q, 1e-6)
        P[..., :2] *= (1 - tie)[..., None]
        P[..., 2] = np.maximum(P[..., 2], 0.012)
        self.fb.set(world(bend(P)))
        hc = bend(self.HC)
        hm = Bd @ tr(hc) @ rot(turn, 4, "Z") @ rot(nod + lean * 0.35, 4, "X") @ rot(tilt, 4, "Y")
        self.hd.matrix_world = hm
        A5 = np.array(hm)
        dn = np.array(hm.to_3x3().inverted() @ V3((0, 0, -1)))
        P = self._grow(self.hl, 8, t, dn, sway * 0.7)
        self.fh.set(P @ A5[:3, :3].T + A5[:3, 3])
        self.eye = hm @ V3((0, -0.24, 0.02))
        self.m["eyekW"].inputs["Emission Strength"].default_value = 0.95 * eyes
        for g, e in zip(self.gl, (-1, 1)):
            q = hm @ V3((e * 0.066, -0.214, 0.016))
            c = V3(cam) if cam is not None else hm @ V3((0, -3, 0))
            g(tuple(q + (c - q).normalized() * 0.075), tuple(c), 0.052, 0.34 * eyes if cam is not None else 0.0)
        for e, ph in self.bells:
            e.rotation_euler = (0.10 * S(3.1 * t + ph) * (0.3 + sway), 0.12 * S(2.7 * t + 2 * ph) * (0.3 + sway), 0)
            e.location = bend(np.array(e["at"]))
        # arms
        for q, g in zip(self.arm, hands):
            s = q["s"]
            sh = Bd @ V3(bend(np.array((s * self.SH[0], self.SH[1], self.SH[2]))))
            if g is None:
                wr = Bd @ V3(bend(np.array((s * 0.52, -0.22 + 0.03 * S(1.1 * t + s), 0.66))))
                F, n = (Bd.to_3x3() @ V3((0.05 * s, -0.20, -0.98))).normalized(), Bd.to_3x3() @ V3((-s, 0.1, 0.1))
                q["h"].set((0.42, 0.46, 0.50, 0.55), 0.35)
                HM = B.grip(wr, F, n)
            elif isinstance(g, Matrix):
                HM = g
                wr = HM.translation.copy()
                F = HM.to_3x3() @ V3((0, 0, 1))
            else:
                at, ax, out = V3(g[0]), V3(g[1]).normalized(), V3(g[2])
                F = (out - ax * out.dot(ax)).normalized()
                n = ax.cross(F) * s
                q["h"].set((1.00, 1.03, 1.06, 1.10), 0.80)
                wr = at - F * 0.100 - n * 0.033
                HM = B.grip(wr, F, n)
            q["h"].place(HM @ Matrix.Scale(1.0, 4))
            w2 = wr - F.normalized() * 0.05
            hi = Bd.to_3x3() @ V3((s * hint[0], hint[1], hint[2]))
            d = w2 - sh
            L = min(d.length, (self.L1 + self.L2) * 0.995)
            k = d.length / (self.L1 + self.L2) if d.length > (self.L1 + self.L2) * 0.995 else 1.0
            a, b = self.L1 * k, self.L2 * k
            L = d.length
            c = (a * a - b * b + L * L) / (2 * L)
            hh = math.sqrt(max(0.0, a * a - c * c))
            dn_ = d.normalized()
            pr = (hi - dn_ * hi.dot(dn_)).normalized()
            el = sh + dn_ * c + pr * hh
            P3 = np.array([sh, el, w2])
            for o, (p0, p1), (r0, r1) in zip(q["core"], ((sh, el), (el, w2)), ((1.12, 0.90), (0.90, 0.62))):
                v = p1 - p0
                o.matrix_world = tr(p0) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((r0, r0, v.length, 1))
            u = q["u"] * 2
            i = np.clip(u.astype(int), 0, 1)
            f = (u - i)[:, None]
            c0 = P3[i] * (1 - f) + P3[i + 1] * f
            ax = P3[i + 1] - P3[i]
            ax /= np.linalg.norm(ax, axis=1)[:, None]
            e1 = np.cross(ax, (0.13, 0.9, 0.31))
            e1 /= np.linalg.norm(e1, axis=1)[:, None]
            e2 = np.cross(ax, e1)
            n_ = np.cos(q["a"])[:, None] * e1 + np.sin(q["a"])[:, None] * e2
            rr = np.interp(q["u"], (0, 0.5, 1.02), (0.135, 0.100, 0.066))[:, None]
            na = len(u)
            dd = dict(p=np.repeat(c0 + n_ * rr, 11, 0), n=np.repeat(n_, 11, 0), l=np.repeat(q["l"], 11), j=q["j"].reshape(-1, 3), g=np.repeat(q["j"][:, 0], 11, 0), ph=np.repeat(q["ph"], 11))
            self_down = np.array((0, 0, -1.0)) + 0.35 * np.repeat(ax, 11, 0)[:, None]
            q["f"].set(self._grow(dd, 7, t, self_down, sway))
            q["at"] = V3(HM.translation)
        self.T = Bd

    def objs(self):
        out = [o for o in fam(self.root) + fam(self.hd) if o.type != "EMPTY"] + [self.fb.o, self.fh.o]
        for q in self.arm:
            out += [q["f"].o, *q["core"], q["h"].ob, q["h"].nob]
        return out

    def hide(self):
        if not hasattr(self, "rest"):
            self.rest = []
            for o in fam(self.root):
                if o.type == "MESH" and o.name.startswith("k_core"):
                    co = np.zeros(len(o.data.vertices) * 3)
                    o.data.vertices.foreach_get("co", co)
                    self.rest.append((o, co.reshape(-1, 3)))
            for e, _ in self.bells:
                e["at"] = tuple(e.location)
            for o in self.objs():                               # a rope is a curve: it only moves with the root
                o.visible_shadow = True
        self.root.matrix_world = self.hd.matrix_world = FAR
        self.fb.set(), self.fh.set()
        for q in self.arm:
            q["f"].set(), q["h"].place()
            for o in q["core"]:
                o.matrix_world = FAR
        for g in self.gl:
            g((0, 0, -300), (0, 0, 0), 1, 0)
        self.eye = V3((0, 0, 0))


# ---------------------------------------------------------------- tea
GL = [(0.0004, 0.000), (0.0200, 0.000), (0.0222, 0.004), (0.0225, 0.016), (0.0190, 0.034), (0.0172, 0.046), (0.0192, 0.062), (0.0238, 0.080), (0.0256, 0.090)]


def teaglass(m, par, at, full=1.0):
    """A glass like a tulip on a small saucer. Returns (glass, tea or None, saucer)."""
    s = lathe("k_saucer", [(0.0004, 0.002), (0.026, 0.002), (0.040, 0.010), (0.0445, 0.014), (0.043, 0.0125), (0.026, 0.005), (0.0004, 0.005)], m["china"], par, at, n=36)
    P = V3(at) + V3((0, 0, 0.006))
    g = lathe("k_glass", GL, m["glassk"], par, tuple(P), n=36, cap=False)
    g.visible_shadow = False
    q = [(0.0004, 0.004), *[(max(0.001, r - 0.0014), max(0.004, z)) for r, z in GL[2:7]], (0.0212, 0.074), (0.0004, 0.074)]
    e = lathe("k_teain", q, m["tea"], par, tuple(P), n=36)
    e.visible_shadow = False
    return g, e, s


class Tray:
    """A round brass tray that hangs from three rods. set(M, full, t, cam, heat): M is where the ring is held (its hole along Y); the tray hangs 0.34 under it."""
    N = 6

    def __init__(self, m, name="k_tray"):
        r = self.root = H.empty(name)
        lathe(name + "_d", [(0.0005, -0.346), (0.150, -0.346), (0.158, -0.340), (0.166, -0.322), (0.170, -0.320), (0.167, -0.324), (0.158, -0.342), (0.150, -0.3435), (0.0005, -0.3435)], m["brassk"], r, n=72)
        for k in range(3):
            a = PI / 6 + 2 * PI * k / 3
            c, s = C(a), S(a)
            D.tube(name + "_r", [V3((c * 0.160, s * 0.160, -0.335)), V3((c * 0.168, s * 0.168, -0.25)), V3((c * 0.120, s * 0.120, -0.13)), V3((c * 0.030, s * 0.030, -0.045)), V3((0, 0, -0.026))], 0.0032, m["brassk"], r)
        lathe(name + "_k", [(0.0005, -0.034), (0.010, -0.030), (0.010, -0.020), (0.0005, -0.016)], m["brassk"], r, n=20)
        D.tube(name + "_o", [V3((0.022 * C(a), 0, 0.004 + 0.022 * S(a))) for a in [2 * PI * i / 32 for i in range(33)]], 0.0036, m["brassk"], r)
        self.g = []
        for k in range(self.N):
            a = 2 * PI * k / self.N + 0.12
            self.g.append(teaglass(m, r, (0.106 * C(a), 0.106 * S(a), -0.3435)))
        lathe(name + "_b", [(0.0005, 0.0), (0.022, 0.0), (0.030, 0.014), (0.032, 0.030), (0.030, 0.030), (0.028, 0.016), (0.0005, 0.005)], m["china"], r, (0, 0, -0.3435), n=30)
        for k in range(9):
            q = random.Random(k)
            bx(name + "_s", (q.uniform(-0.015, 0.015), q.uniform(-0.015, 0.015), -0.327 + 0.005 * (k // 3)), (0.011, 0.011, 0.011), m["china"], r, 0.001, (0, 0, q.uniform(0, 1)))
        self.p = E.Puffs(name + "_p", 7, soft=True)
        self.li = BZ.lamp(name + "_l", "POINT", (1.0, 0.16, 0.05), 0.0, 0.05)

    def set(self, M=None, full=(1,) * 6, t=0.0, cam=(0, 0, 0), heat=1.0, lamp=1.0):
        self.root.matrix_world = M or FAR
        n = sum(full)
        self.li.data.energy = 0.0 if M is None else 0.16 * lamp * n / 6
        for k, (g, e, s) in enumerate(self.g):
            e.hide_render = e.hide_viewport = not full[k]
        if M is None or heat <= 0:
            self.p.hide()
            return
        self.li.location = M @ V3((0, 0, -0.20))
        for k in range(7):
            u = (t * 0.42 + k / 7) % 1.0
            a = 2 * PI * (k % 6) / 6 + 0.12
            p = M @ V3((0.106 * C(a), 0.106 * S(a), -0.25)) + V3((0.03 * S(2 * t + k), 0.01, 0.20 * u))
            self.p.set(k, tuple(p), cam, 0.050 + 0.110 * u, 0.13 * heat * S(PI * u) * full[k % 6], (0.62, 0.68, 0.74), 2.0 + k + 0.3 * t)


# ---------------------------------------------------------------- the ones who gave the wrong answer
class Frozen:
    """A snowman in the street: three balls, a cap, an apron, a scarf. But the arms have sleeves, the hands are hands, and somebody's face is in the snow.
    kind: "taxi", "baker", "guard", "tea" (holds a tray)."""

    def __init__(self, m, kind, seed):
        r = self.root = H.empty("k_frozen")
        nz = lambda x, y, z, f=1.0: noise.noise((x * f + seed, y * f, z * f))    # noqa: E731
        balls = ((0.33, 0.385, 0.40), (0.93, 0.290, 0.33), (1.30, 0.180, 0.20))                                             # height, radius, half height
        L = []
        for j in range(120):
            z = -0.05 + 1.46 * j / 119
            q = [rr * max(0.0, 1 - ((z - c) / hh) ** 2) ** 0.5 for c, rr, hh in balls]
            w = math.log(sum(math.exp(34 * v) for v in q)) / 34 if z < 1.40 else max(0.105, q[2])
            L.append([(C(a) * w * (1 + 0.055 * nz(C(a), S(a), z * 1.5, 1.7) + 0.020 * nz(C(a), S(a), z * 2, 5.0)), S(a) * w * 0.94 * (1 + 0.055 * nz(C(a) + 5, S(a), z * 1.5, 1.7) + 0.020 * nz(C(a), S(a), z * 2, 5.0)), z) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("k_fsnow", L, m["snowk"], r)
        heap("k_fheap", m, r, (0, 0, -0.04), (0.62, 0.56, 0.20), seed)
        cloth = m[{"taxi": "wool_k", "baker": "shirtk", "guard": "capk", "tea": "blackw"}[kind]]
        for s in (-1, 1):
            up = kind == "tea" and s < 0
            P = [V3((s * 0.175, 0.0, 1.215)), V3((s * 0.335, -0.02, 1.00)), V3((s * 0.265, -0.27, 0.99) if up else (s * 0.385, -0.10, 0.75))]
            for nm, mt, ra in (("k_farm", cloth, 0.056), ("k_farms", m["snowk"], 0.0545)):
                L = []
                for j in range(40):
                    u = j / 39 * 2
                    i = min(1, int(u))
                    c, ax = P[i].lerp(P[i + 1], u - i), (P[min(2, i + 1)] - P[i]).normalized()
                    e1 = ax.cross(V3((0.2, 1, 0.1))).normalized()
                    e2 = ax.cross(e1)
                    row = []
                    for a in [2 * PI * k / 32 for k in range(32)]:
                        n = e1 * C(a) + e2 * S(a)
                        t = ra * (1.12 - 0.12 * u) + (0.004 * nz(C(a), S(a), u * 3 + s * 5, 1.7) if mt is cloth else 0.026 * max(0.0, n.z + 0.18 + 0.35 * nz(C(a), S(a), u * 2 + s, 1.3)) * (1 - max(0, u - 1.75) * 4))
                        row.append(tuple(c + n * t))
                    L.append(row)
                D.loft(nm, L, mt, r)
            q = B.Hand(f"k_fh{kind}{s}", m["rimek"], m["rimek"], s=-s, arm=0.05)
            if up:
                self.ring = P[2] + V3((0.0, -0.085, -0.020))
                M_ = AL.fist(q, self.ring, (1, 0, 0), (0, -0.95, -0.2), -s)
                q.set((1.0, 1.02, 1.05, 1.1), 0.7), q.place(M_)
            else:
                d = (P[2] - P[1]).normalized()
                q.set((0.30, 0.36, 0.44, 0.52), 0.30), q.place(B.grip(P[2] + d * 0.012, d, V3((-s, -0.25, 0.1))))
            q.root.parent = r
        art = {"taxi": "deacon", "baker": "lady", "guard": "gramps", "tea": "deacon"}[kind]
        self.h = RU.Head(f"k_fhd{kind}", art, m, m["snowk"], r, m["iris"], m["snowk"], seed, False, kind != "baker")
        for o in list(self.h.hair):
            o.hide_render = o.hide_viewport = True
        self.h.root.matrix_world = tr((0, -0.050, 1.560)) @ Matrix.Scale(1.06, 4)
        self.h.set(nod=0.06, lids=0.0)
        c = V3((0, -0.050, 1.560)) + V3(RU.SKULL) * 1.06
        # a round head of snow; only the face stands out of it
        L = []
        for j in range(60):
            b = -1.45 + 2.95 * j / 59
            row = []
            for a in [2 * PI * i / 72 for i in range(72)]:
                fr = max(0.0, -S(a)) ** 3 * max(0.0, 1 - ((b + 0.12) / 0.62) ** 2)                                         # here is the face
                k = 1 + 0.05 * nz(C(a) * C(b), S(a) * C(b), S(b) + 3, 2.0) - 0.40 * fr
                row.append((c.x + C(b) * C(a) * 0.140 * (1 + 0.04 * nz(C(a), S(a), b, 2.0)), c.y + 0.018 + C(b) * S(a) * 0.150 * k, c.z + 0.005 + S(b) * 0.158 * (1 + 0.05 * nz(C(a), S(a), b, 1.6))))
            L.append(row)
        D.loft("k_fball", L, m["snowk"], r)
        if kind == "taxi":                                      # a flat cap with a badge
            lathe("k_ftcap", [(0.126, -0.012), (0.131, 0.012), (0.158, 0.040), (0.160, 0.054), (0.118, 0.070), (0.0005, 0.076)], m["capk"], r, (c.x, c.y - 0.004, c.z + 0.090), n=52)
            K.text("k_fttext", "TAKSI", 0.031, m["china"], (c.x, c.y - 0.139, c.z + 0.088), (PI / 2, 0, 0), r, 0.001, SIGN)
            D.loft("k_ftvis", [[(c.x + C(a) * q, c.y - 0.060 + S(a) * q * 1.05, c.z + 0.080 - 0.18 * max(0, q - 0.105)) for a in np.linspace(PI, 2 * PI, 24)] for q in (0.105, 0.125, 0.142, 0.148)], m["capk"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
            heap("k_ftsnow", m, r, (c.x, c.y, c.z + 0.155), (0.135, 0.135, 0.060), 5)
        if kind == "baker":                                     # an apron that froze while it was blowing, a white cap
            f = lambda u, v: (0.235 * (u - 0.5) * 2 * (0.60 + 0.40 * np.clip(v * 3, 0, 1)), -0.292 - 0.105 * np.clip(v * 1.5, 0, 1) ** 2 + 0.05 * (2 * u - 1) ** 2 - 0.09 * v ** 2 * (0.6 + 0.4 * np.sin(5 * u)), 1.17 - 0.72 * v + 0.02 * np.sin(7 * u) * v)    # noqa: E731
            o = V.grid("k_fapron", 40, 40, f, m["apronk"])
            o.parent = r
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
            for s in (-1, 1):
                D.tube("k_fstrap", [V3((s * 0.135, -0.285, 1.165)), V3((s * 0.105, -0.180, 1.290)), V3((s * 0.085, -0.10, 1.385))], 0.009, m["apronk"], r)
            lathe("k_fbcap", [(0.128, -0.03), (0.133, 0.0), (0.133, 0.055), (0.150, 0.085), (0.140, 0.125), (0.090, 0.145), (0.0005, 0.150)], m["shirtk"], r, (c.x, c.y + 0.004, c.z + 0.085), n=44)
        if kind == "guard":                                     # a peaked cap
            lathe("k_fgcap", [(0.128, -0.02), (0.133, 0.035), (0.176, 0.080), (0.170, 0.092), (0.0005, 0.104)], m["scarfk"], r, (c.x, c.y, c.z + 0.085), n=52)
            D.loft("k_fgvis", [[(c.x + C(a) * q, c.y - 0.060 + S(a) * q * 1.05, c.z + 0.070 - 0.35 * max(0, q - 0.105)) for a in np.linspace(PI, 2 * PI, 24)] for q in (0.105, 0.125, 0.142, 0.150)], m["horn"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
            heap("k_fgsnow", m, r, (c.x, c.y, c.z + 0.178), (0.145, 0.145, 0.055), 6)
        if kind == "tea":                                       # a knitted cap
            lathe("k_fkcap", [(0.140, -0.012), (0.150, 0.000), (0.150, 0.040), (0.139, 0.046), (0.128, 0.090), (0.085, 0.128), (0.0005, 0.142)], m["knitk"], r, (c.x, c.y + 0.008, c.z + 0.062), n=52)
            heap("k_fksnow", m, r, (c.x, c.y + 0.01, c.z + 0.176), (0.105, 0.105, 0.050), 7)
        if kind in ("guard", "tea"):                            # a scarf
            k = m["scarfk" if kind == "guard" else "knitk"]
            B.torus("k_fscarf", 0.158, 0.040, 1.395, k, r, 0.95)
            D.loft("k_fscarfe", [[(0.075 + x, -0.205 - 0.095 * S(min(1, v * 1.5) * PI / 2) + q, 1.39 - 0.44 * v) for x, q in ((-0.048, 0), (0.048, 0), (0.048, 0.016), (-0.048, 0.016))] for v in np.linspace(0, 1, 18)], k, r)

    def set(self, M=None):
        self.root.matrix_world = M or FAR


# ---------------------------------------------------------------- the tea house
class Tea:
    """Inside, by night: a counter, a brass boiler with two teapots on top of each other, glasses, tiles. I stand at y < 0 and look to +Y."""
    TOP = 1.02

    def __init__(self, m):
        r = self.root = H.empty("k_teah")
        X = TX
        ME._tilewall("k_tiles", (0.40, 0.46, 0.50), (0.33, 0.39, 0.43), 0.15)
        tl = bpy.data.materials["k_tiles"] if "k_tiles" in bpy.data.materials else m["tile_"]
        bx("k_twall", (X, 2.36, 1.5), (5.0, 0.12, 3.4), m["plast"], r), bx("k_twt", (X, 2.29, 0.85), (5.0, 0.03, 1.75), tl, r), bx("k_tlist", (X, 2.27, 1.74), (5.0, 0.05, 0.06), m["wood_"], r)
        for s in (-1, 1):
            bx("k_tside", (X + s * 2.0, 0.6, 1.5), (0.12, 5.0, 3.4), m["plast"], r)
        bx("k_tceil", (X, 0.6, 2.86), (5.0, 5.0, 0.10), m["wood_"], r), bx("k_tfloor", (X, 0.6, -0.06), (5.0, 5.0, 0.12), m["wood_"], r)
        bx("k_ttop", (X, 0.86, self.TOP - 0.025), (3.6, 0.62, 0.05), m["brassk"], r, 0.006), bx("k_tfront", (X, 0.62, 0.49), (3.5, 0.05, 0.98), m["wood_"], r)
        for k in range(7):
            bx("k_tpan", (X - 1.5 + 0.5 * k, 0.585, 0.52), (0.42, 0.03, 0.72), m["trim"], r, 0.01)
        # the boiler and the two pots
        c = (X - 0.62, 1.42)
        bx("k_boil", (c[0], c[1], 1.22), (0.52, 0.40, 0.46), m["brassk"], r, 0.03), bx("k_btop", (c[0], c[1], 1.458), (0.56, 0.44, 0.03), m["brassk"], r, 0.008)
        for k in range(3):
            lathe("k_tap", [(0.0005, 0), (0.012, 0.0), (0.012, 0.05), (0.018, 0.055), (0.018, 0.07), (0.0005, 0.075)], m["ironk"], r, (c[0] - 0.16 + 0.16 * k, c[1] - 0.235, 1.10), n=14)
        self.pots = []
        for k, (dx) in enumerate((-0.13, 0.14)):
            e = H.empty("k_pot", r, (c[0] + dx, c[1], 1.474))
            for z, s in ((0.0, 1.0), (0.155, 0.72)):
                lathe("k_potb", [(0.0005, z), (0.068 * s, z), (0.092 * s, z + 0.03 * s), (0.096 * s, z + 0.075 * s), (0.075 * s, z + 0.130 * s), (0.056 * s, z + 0.150 * s), (0.056 * s, z + 0.156 * s)], m["brassk"], e, n=40)
                D.tube("k_spout", [V3((0.085 * s, 0, z + 0.05 * s)), V3((0.135 * s, 0, z + 0.075 * s)), V3((0.165 * s, 0, z + 0.145 * s))], 0.012 * s, m["brassk"], e), D.tube("k_handle", [V3((-0.070 * s, 0, z + 0.135 * s)), V3((-0.150 * s, 0, z + 0.130 * s)), V3((-0.155 * s, 0, z + 0.060 * s)), V3((-0.095 * s, 0, z + 0.035 * s))], 0.008 * s, m["wood_"], e)
            lathe("k_lid", [(0.043, 0.262), (0.040, 0.272), (0.012, 0.280), (0.008, 0.290), (0.012, 0.300), (0.0005, 0.305)], m["brassk"], e, n=30)
            self.pots.append(e)
        # shelf with glasses
        for z in (1.92, 2.26):
            bx("k_shelf", (X + 0.62, 2.18, z), (1.7, 0.20, 0.03), m["wood_"], r)
            for k in range(13):
                lathe("k_sgl", GL, m["glassk"], r, (X - 0.12 + 0.123 * k, 2.17, z + 0.016), n=20, cap=False)
        for k in range(5):                                      # ready to go
            teaglass(m, r, (X + 0.30 + 0.115 * k, 0.88 + 0.05 * (k % 2), self.TOP))
        self.p = E.Puffs("k_tsteam", 8, soft=True)
        self.lamp = BZ.lamp("k_tlamp", "POINT", (1.0, 0.86, 0.72), 0.0, 0.10)
        lathe("k_tshade", [(0.02, 0.18), (0.05, 0.14), (0.17, 0.0), (0.165, 0.0), (0.045, 0.13)], m["trim"], r, (X + 0.15, 0.95, 2.22), n=36, cap=False)
        D.tube("k_tcord", [V3((X + 0.15, 0.95, 2.40)), V3((X + 0.15, 0.95, 2.82))], 0.004, m["cable"], r)
        lathe("k_tbulb", [(0.0005, -0.05), (0.03, -0.03), (0.036, 0.0), (0.02, 0.05)], m["bulbk"], r, (X + 0.15, 0.95, 2.26), n=18).visible_shadow = False
        # the coat on its hook
        self.coat = H.empty("k_coat", r, (X + 1.10, 2.10, 1.62))
        D.loft("k_coatb", [[(C(a) * w * (1 + 0.10 * S(7 * a + z * 4)), S(a) * 0.09 * (1 + 0.10 * S(7 * a)), z) for a in [2 * PI * i / 80 for i in range(80)]] for z, w in ((0.02, 0.03), (-0.06, 0.13), (-0.16, 0.205), (-0.5, 0.215), (-0.95, 0.25), (-1.05, 0.255))], m["blackw"], self.coat)

    def set(self, on, t=0.0, cam=(0, 0, 0)):
        self.root.location.z = 0 if on else -500
        self.lamp.location, self.lamp.data.energy = (TX + 0.15, 0.95, 2.10), 34.0 if on else 0.0
        if not on:
            self.p.hide()
            return
        for k in range(8):
            u = (t * 0.30 + k / 8) % 1.0
            self.p.set(k, (TX - 0.62 + (0.30 if k % 2 else -0.02) + 0.04 * S(1.5 * t + k), 1.38, 1.66 + 0.65 * u), cam, 0.05 + 0.20 * u, 0.24 * S(PI * u), (0.60, 0.62, 0.64), 3.0 + k + 0.2 * t)


class Usta:
    """The man who makes the tea: sixty-five, grey moustache, knitted waistcoat, sleeves rolled up. He stands behind his counter, faces -Y."""

    def __init__(self, m):
        mm = dict(m, skinm=m["oldk"], old=m["oldk"], shirtw=m["shirtk"], band=m["knitk"], brass=m["trim"], nail=m["handn"])
        g = self.g = BL.Gent(mm, "us", 1.04, "knitk", "coat", "greyk", 0.0, seed=11, skirt=False)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)
        self.h = SO.warped(self._face, RU.Head, "us_h", "gramps", mm, m["oldk"], None, m["brown"] if "brown" in m else m["iris"], m["greyk"], 12, True, True)
        SO.neckless(self.h, -0.170)
        self.at = V3((0, -0.014, g.zs + 0.185))
        for s in (-1, 1):                                       # round shoulders, so that no sleeve stands open
            D.loft("us_sh", [[(s * 0.172 + 0.064 * S(PI * j / 12) * C(a), 0.004 + 0.062 * S(PI * j / 12) * S(a), g.zs - 0.050 - 0.060 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["knitk"], g.root)
        # a full moustache
        r, P = np.random.default_rng(5), []
        for k in range(5200):
            s = r.choice((-1, 1))
            u = r.random() ** 0.8
            d = np.array((s * (0.02 + 0.36 * u), -1.0, -0.80 - 0.14 * u ** 2 + 0.045 * r.normal()))
            p = np.array(self.h.on(d / np.linalg.norm(d), 0.001))
            q = np.linspace(0, 1, 6)[:, None]
            v = np.array((s * (0.45 + 0.75 * u), -0.25 * (1 - u), -0.80 + 0.25 * u)) + 0.12 * r.normal(size=3)
            P.append(p + v / np.linalg.norm(v) * 0.024 * q + np.array((0, -0.0050, 0)) * np.sin(np.pi * q * 0.7))
        self.mo = RU.strands("us_mo", np.array(P), np.full(len(P), 0.0007), m["greyk"], self.h.head, 0.6)

    @staticmethod
    def _face(v):
        v = SO.bump(v, (0.0, -0.105, -0.020), (0, -0.006, 0.0), 0.022)                                                  # a strong nose
        return v

    def pose(self, M, hands=(None, None), hint=(0.45, 0.35, -0.75), face=None, **kw):
        g = self.g
        g.pose(M, hands=hands, hint=hint, **kw)
        self.h.root.matrix_world = g.T @ tr(self.at)
        self.h.set(**(face or {}))
        bpy.context.view_layer.update()
        self.eye = g.T @ (self.at + V3((0, -0.08, 0)))

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = FAR


class Front:
    """The tea house from the street: a window, a door with small panes, a red sign over it. set(on, sign 0..1, inside 0..1, door 0..1 open)."""

    def __init__(self, m):
        r = self.root = H.empty("k_front")
        X, self.m = FX, m
        o = house(m, tr((X, 0.02, 0)), 5.6, 3, 1, 71, True, False)
        o.parent = r
        for q in list(fam(o)):                                  # no bars and no window where the shop is
            pass
        bx("k_shop", (X, -0.06, 1.30), (4.9, 0.12, 2.62), m["trim"], r), bx("k_shopw", (X + 0.95, -0.135, 1.36), (2.30, 0.04, 1.62), m["wood_"], r)
        self.win = bx("k_shopg", (X + 0.95, -0.160, 1.36), (2.16, 0.02, 1.48), m["glowk"], r)
        for k in range(4):
            bx("k_shopm", (X + 0.95 - 1.08 + 0.72 * k, -0.178, 1.36), (0.04, 0.03, 1.50), m["wood_"], r)
        bx("k_shopm", (X + 0.95, -0.178, 1.72), (2.18, 0.03, 0.04), m["wood_"], r), bx("k_shops", (X + 0.95, -0.22, 0.56), (2.45, 0.22, 0.06), m["wood_"], r)
        heap("k_shopsnow", m, r, (X + 0.95, -0.24, 0.60), (1.18, 0.10, 0.07), 3)
        self.hole = bx("k_dark", (X - 0.95, -0.125, 1.04), (0.96, 0.03, 2.08), m["black0"], r)
        for q, s in (((X - 1.47, -0.16, 1.08), (0.10, 0.12, 2.20)), ((X - 0.43, -0.16, 1.08), (0.10, 0.12, 2.20)), ((X - 0.95, -0.16, 2.19), (1.14, 0.12, 0.10))):
            bx("k_dframe", q, s, m["wood_"], r, 0.006)
        d = self.leaf = H.empty("k_leaf", r, (X - 1.42, -0.165, 0))
        bx("k_dl", (0.47, 0, 0.42), (0.92, 0.045, 0.80), m["wood_"], d, 0.006), bx("k_dl", (0.47, 0, 2.06), (0.92, 0.045, 0.10), m["wood_"], d, 0.006)
        for x in (0.05, 0.47, 0.89):
            bx("k_dl", (x, 0, 1.42), (0.08 if x != 0.47 else 0.045, 0.045, 1.22), m["wood_"], d, 0.004)
        for z in (1.22, 1.62):
            bx("k_dl", (0.47, 0, z), (0.88, 0.040, 0.045), m["wood_"], d, 0.004)
        self.dp = bx("k_dpane", (0.47, 0.004, 1.42), (0.84, 0.008, 1.20), m["glowk"], d)
        lathe("k_dknob", [(0.0005, -0.05), (0.022, -0.045), (0.026, -0.030), (0.012, -0.012), (0.012, 0.0)], m["brassk"], d, (0.86, -0.022, 1.02), n=20).rotation_euler = (-PI / 2, 0, 0)
        e = self.sign = H.empty("k_sign", r, (X - 0.35, -0.40, 2.50))
        bx("k_board", (0, 0.03, 0), (1.30, 0.05, 0.46), m["capk"], e, 0.01)
        K.text("k_cay", "ÇAY", 0.46, m["neon"], (0, -0.012, -0.150), (PI / 2, 0, 0), e, 0.012, SIGN)
        heap("k_signsnow", m, e, (0, 0.02, 0.23), (0.66, 0.07, 0.07), 8)
        self.ground = V.grid("k_fg", 160, 120, lambda u, v: (X - 5 + 10 * u, -7 + 7.2 * v, 0.02 + 0.03 * V.nz(-5 + 10 * u, -7 + 7.2 * v, 0.8) + 0.10 * np.clip((v - 0.86) / 0.1, 0, 1) * (np.abs(u - 0.405) > 0.075)), m["snowk"])
        self.ground.parent = r
        self.li = BZ.lamp("k_neonl", "AREA", (1.0, 0.09, 0.04), 0.0, 1.2)
        self.lw = BZ.lamp("k_winl", "AREA", (0.95, 0.88, 0.76), 0.0, 1.8)
        self.ha = HU.halo("k_neonh", (1.0, 0.07, 0.03))

    def set(self, on, sign=0.0, inside=0.0, door=0.0, cam=(0, 0, 0)):
        self.root.location.z = 0 if on else -500
        self.leaf.rotation_euler.z = 1.55 * door                # opens inward, into the dark
        self.m["neonW"].inputs["Emission Strength"].default_value, self.m["glowkW"].inputs["Emission Strength"].default_value = 0.02 + 2.2 * sign, 0.42 * inside if on else 0.35
        self.li.matrix_world, self.li.data.energy = tr((FX - 0.35, -0.75, 2.45)) @ rot(-0.55, 4, "X"), 34 * sign * on
        self.lw.matrix_world, self.lw.data.energy = tr((FX + 0.95, -0.30, 1.4)) @ rot(-PI / 2 + 0.3, 4, "X") @ rot(PI, 4, "X"), 22 * inside * on
        self.ha((FX - 0.35, -0.60, 2.52), cam, 1.3, 0.22 * sign * on)


# ---------------------------------------------------------------- mine
def myhand(name, m, s):
    """A black glove in a black sleeve."""
    q = B.Hand(name, m["glove"], m["blackn"], s=s, arm=0.34, size=1.05, thin=1.16)
    L = []
    for j in range(70):
        u = j / 69
        r = 0.0460 + 0.024 * u ** 0.7 + 0.004 * math.exp(-((u - 0.03) / 0.03) ** 2)
        L.append([(C(a) * r * (1 + 0.05 * noise.noise((C(a) * 1.6, S(a) * 1.6, u * 11)) + 0.02 * S(u * 36 + 2 * C(a)) * math.exp(-3 * u)), S(a) * r * 0.92 * (1 + 0.05 * noise.noise((C(a) * 1.6, S(a) * 1.6, u * 11))), -0.045 - 0.86 * u) for a in [2 * PI * i / 60 for i in range(60)]])
    D.loft(name + "_sleeve", L, m["blackw"], q.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    return q


class Frost:
    """Ice over my eyes. set(camera matrix, lens, how much 0..1)."""

    def __init__(self, m):
        self.m = m
        self.o = Q.plane("k_frostp", -1.3, 1.3, -1.3, 1.3, 0.0, m["frost"], 2, 2)
        self.o.visible_shadow = self.o.visible_glossy = self.o.visible_diffuse = False
        self.set()

    def set(self, M=None, lens=30.0, k=0.0):
        self.o.hide_render = self.o.hide_viewport = M is None or k <= 0
        if self.o.hide_render:
            return
        self.m["frostW"].default_value = 1.06 * k
        d = 0.10
        self.o.matrix_world = M @ tr((0, 0, -d)) @ Matrix.Scale(d * 18 / lens, 4)


def handful(m):
    """Snow in a paw: a lump that was grabbed, full of dents and crumbs, flat underneath."""
    mt = D.mat("k_lump", (0.60, 0.66, 0.74), 0.92, (0.84, 0.89, 0.95), 90, 0.55)
    nu, nv, V_ = 150, 90, []
    for j in range(nv):
        th = PI * (j + 0.5) / nv
        for i in range(nu):
            a = 2 * PI * i / nu
            d = V3((S(th) * C(a), S(th) * S(a), C(th)))
            k = 1 + 0.20 * noise.noise(d * 1.7 + V3((3, 1, 9))) + 0.11 * noise.noise(d * 4.2) - 0.10 * abs(noise.noise(d * 7.5 + V3((5, 2, 1)))) + 0.045 * noise.noise(d * 19) + 0.028 * noise.noise(d * 41)
            p = d * 0.088 * k
            V_.append((p.x, p.y, max(-0.020, p.z * (0.86 if p.z > 0 else 0.5))))
    f = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu)] + [tuple(range(nu))[::-1], tuple((nv - 1) * nu + i for i in range(nu))]
    return E.solid("k_handful", V_, f, mt, None, True)


def rakes(m, x, y, n=3, turn=0.0, long=0.9, flat=None):
    """What the comb leaves in the snow: a few long bent strokes, each a bundle of thin lines that start and stop unevenly."""
    r, rg = H.empty("k_rakes"), random.Random(int(x * 7 + y))
    for q in range(n):
        a, bend, L = turn + (0.62, -0.30, 1.05, -0.8)[q % 4], (0.9, -0.7, 0.5, 1.1)[q % 4], long * (1.0, 0.78, 0.62, 0.9)[q % 4]
        cx, cy = x + (-0.30, 0.22, 0.46, -0.1)[q % 4], y + (0.05, -0.16, 0.28, 0.4)[q % 4]
        for k in range(8):
            u0, u1, w = rg.uniform(0, 0.16), rg.uniform(0.84, 1.0), (k - 3.5) * 0.021
            P = []
            for j in range(14):
                u = u0 + (u1 - u0) * j / 13 - 0.5
                b = a + bend * u
                px, py = cx + L * u * S(a + bend * u / 2) + w * C(b), cy + L * u * C(a + bend * u / 2) - w * S(b)
                P.append(V3((px, py, (h(px, py) if flat is None else flat) + 0.001 + 0.003 * math.sin(PI * j / 13))))
            D.tube("k_rake", P, 0.0042, m["trod"], r)
    return r


class Shape:
    """Somebody behind steamed glass: a soft dark shape on the door panes of the tea house. set(near 0..1, x, t); set() takes it away."""

    def __init__(self):
        nx, nz = 80, 110
        self.X, self.Z = (a.ravel() for a in np.meshgrid(np.linspace(-0.47, 0.47, nx), np.linspace(0.80, 2.06, nz)))
        v = np.stack([FX - 0.95 + self.X, np.full(self.X.shape, -0.1705), self.Z], 1)
        f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]
        m = bpy.data.materials.new("k_shape")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        a, r, t, o = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeValToRGB", "ShaderNodeBsdfTransparent", "ShaderNodeOutputMaterial"))
        a.attribute_name = "dark"
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (1, 1, 1, 1), (0.035, 0.045, 0.060, 1)
        nt.links.new(a.outputs["Fac"], r.inputs[0]), nt.links.new(r.outputs[0], t.inputs[0]), nt.links.new(t.outputs[0], o.inputs[0])
        self.o = E.solid("k_shape", v, f, m, None, False)
        self.o.visible_shadow = self.o.visible_diffuse = False
        self.at = self.o.data.attributes.new("dark", "FLOAT", "POINT")
        self.w = V.nz(self.X, self.Z * 0.25, 13.0, 5), V.nz(self.X, self.Z * 0.35, 26.0, 9)

    def set(self, near=None, x=0.0, t=0.0):
        self.o.hide_render = self.o.hide_viewport = near is None
        if near is None:
            return
        k, soft = 0.70 + 0.36 * near, 0.34 - 0.20 * near
        X = self.X - x + 0.010 * np.sin(1.1 * t + 3 * self.Z)
        up = np.clip((self.Z - 1.45) / 0.25, 0, 1)              # a smooth crown, everything else hangs in strands
        Z = self.Z + (0.060 * self.w[0] + 0.034 * self.w[1]) * near * (1 - 0.80 * up)
        X = X * (1 + 0.10 * self.w[1] * near * (1 - up))
        hd = 1 - np.sqrt((X / (0.235 * k)) ** 2 + ((Z - 1.52 - 0.05 * near) / (0.31 * k)) ** 2)
        sh = 1 - np.sqrt((X / (0.56 * k)) ** 2 + ((Z - 0.94) / (0.54 * k)) ** 2)
        a = np.clip((np.maximum(hd, sh * 1.1) + soft) / (2 * soft), 0, 1)
        a = a * a * (3 - 2 * a) * (0.62 + 0.36 * near)
        self.o.data.attributes["dark"].data.foreach_set("value", a.astype(np.float32))
        self.o.data.update()

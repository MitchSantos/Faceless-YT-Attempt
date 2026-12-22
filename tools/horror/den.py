"""A house in 1987, late: a panelled den with orange shag, the stairs and the front door, a kitchen, the children's room, the street outside.
And the clown, which is not a statue. Used by eps/clown.py."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import rider as R  # noqa: E402
import station as Q  # noqa: E402
import timber as W  # noqa: E402
import village as V  # noqa: E402

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -400))
bx, plane, gloss = Q.bx, Q.plane, Q.gloss
HALL, KIT, KIDS, OUT = 30.0, 60.0, 90.0, 140.0                  # where each set stands, along X


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


# ---------------------------------------------------------------- materials
def paper(name, a, b, c, size=0.24):
    """Wallpaper with big round shapes one inside the other, as in every hall of that time. Runs in object space, x or y along the wall, z up."""
    m = D.mat(name, a, 0.8)
    nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N = lambda k, op=None: (lambda q: (setattr(q, "operation", op) if op else None, q)[1])(nt.nodes.new(k))    # noqa: E731
    tc, sx, ad = next(n for n in nt.nodes if n.type == "TEX_COORD"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath", "ADD")
    nt.links.new(tc.outputs["Object"], sx.inputs[0]), nt.links.new(sx.outputs["X"], ad.inputs[0]), nt.links.new(sx.outputs["Y"], ad.inputs[1])
    waves = []
    for src in (ad.outputs[0], sx.outputs["Z"]):
        mu, co = N("ShaderNodeMath", "MULTIPLY"), N("ShaderNodeMath", "COSINE")
        mu.inputs[1].default_value = PI / size * (1.0 if src == ad.outputs[0] else 0.72)
        nt.links.new(src, mu.inputs[0]), nt.links.new(mu.outputs[0], co.inputs[0])
        waves.append(co)
    pr = N("ShaderNodeMath", "MULTIPLY")
    nt.links.new(waves[0].outputs[0], pr.inputs[0]), nt.links.new(waves[1].outputs[0], pr.inputs[1])
    ab = N("ShaderNodeMath", "ABSOLUTE")
    nt.links.new(pr.outputs[0], ab.inputs[0])
    rp = N("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (*a, 1), 1.0, (*c, 1)
    for p, q in ((0.20, a), (0.22, b), (0.44, b), (0.46, a), (0.62, a), (0.64, c)):
        e.new(p).color = (*q, 1)
    nt.links.new(ab.outputs[0], rp.inputs[0]), nt.links.new(rp.outputs[0], bs.inputs["Base Color"])
    return m


def static_(name):
    """A television with no station: snow that jumps every frame. Returns the material, its strength and the socket to move."""
    m, b = V.emit(name, (0.50, 0.66, 1.0), 1.0)
    nt = m.node_tree
    tc, mp, no, rp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexWhiteNoise", "ShaderNodeMapRange"))
    sn = nt.nodes.new("ShaderNodeVectorMath")
    sn.operation = "SNAP"
    sn.inputs[1].default_value = (0.0125, 0.0125, 0.0095)
    nt.links.new(tc.outputs["Object"], sn.inputs[0]), nt.links.new(sn.outputs[0], mp.inputs[0]), nt.links.new(mp.outputs[0], no.inputs["Vector"])
    rp.inputs["To Min"].default_value, rp.inputs["To Max"].default_value = 0.02, 1.7
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = 1.0
    nt.links.new(no.outputs["Value"], rp.inputs[0]), nt.links.new(rp.outputs[0], k.inputs[0]), nt.links.new(k.outputs[0], b.inputs["Emission Strength"])
    return m, k.inputs[1], mp.inputs["Location"]


def greasepaint():
    """White face paint that has cracked. What is painted on it sits in the attribute "paint"."""
    m = D.mat("cl_paint", (0.8, 0.78, 0.72), 0.42)
    nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N = nt.nodes.new
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    at = N("ShaderNodeAttribute")
    at.attribute_name = "paint"
    vo, mr, no, mx, nr = N("ShaderNodeTexVoronoi"), N("ShaderNodeMapRange"), N("ShaderNodeTexNoise"), N("ShaderNodeMix"), N("ShaderNodeMapRange")
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 7.5
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.4, 5
    ds = N("ShaderNodeMix")                                     # the cracks are not straight
    ds.data_type = "VECTOR"
    ds.inputs["Factor"].default_value = 0.22
    nt.links.new(tc.outputs["Object"], ds.inputs["A"]) if False else None
    n2 = N("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 5.0
    ad = N("ShaderNodeVectorMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = (0.30, 0.30, 0.30)
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"]), nt.links.new(n2.outputs["Color"], ad.inputs[0]), nt.links.new(tc.outputs["Object"], ad.inputs[2])
    nt.links.new(ad.outputs[0], vo.inputs["Vector"]), nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.022, 0.34, 1.0
    nr.inputs["From Min"].default_value, nr.inputs["From Max"].default_value, nr.inputs["To Min"].default_value, nr.inputs["To Max"].default_value = 0.46, 0.56, 1.0, 0.0
    nt.links.new(vo.outputs["Distance"], mr.inputs[0]), nt.links.new(no.outputs["Fac"], nr.inputs[0])
    mk = N("ShaderNodeMath")                                    # only some places have cracked
    mk.operation = "MAXIMUM"
    nt.links.new(mr.outputs[0], mk.inputs[0]), nt.links.new(nr.outputs[0], mk.inputs[1])
    mx.data_type, mx.blend_type, mx.inputs["Factor"].default_value = "RGBA", "MULTIPLY", 1.0
    cb = N("ShaderNodeCombineColor")
    for q in cb.inputs[:3]:
        nt.links.new(mk.outputs[0], q)
    nt.links.new(at.outputs["Color"], mx.inputs["A"]), nt.links.new(cb.outputs[0], mx.inputs["B"]), nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
    bs.inputs["Specular IOR Level"].default_value = 0.35
    return m


def mats():
    m = Q.mats()
    wood = lambda n, a, b, s: E._straw(n, a, b, s)    # noqa: E731
    m.update(
        carpet=D.mat("dn_carpet", (0.150, 0.040, 0.012), 1.0, (0.090, 0.024, 0.008), 5, 0.4), shag=D.mat("dn_shag", (0.62, 0.200, 0.044), 0.95, (0.38, 0.105, 0.022), 3.5),
        plank=[gloss(wood(f"dn_plank{k}", a, tuple(q * 0.50 for q in a), (34.0, 34.0, 1.6)), 0.38, 0.30) for k, a in enumerate(((0.150, 0.066, 0.026), (0.125, 0.054, 0.021), (0.172, 0.078, 0.031)))],
        groove=D.mat("dn_groove", (0.012, 0.006, 0.004), 0.9), ceilw=D.mat("dn_ceil", (0.50, 0.46, 0.39), 0.95, (0.42, 0.385, 0.32), 40, 0.6), walnut=gloss(wood("dn_walnut", (0.155, 0.072, 0.030), (0.070, 0.030, 0.013), (3.0, 30.0, 30.0)), 0.30, 0.4),
        drape=D.mat("dn_drape", (0.300, 0.200, 0.050), 0.95, (0.225, 0.145, 0.034), 60, 0.2), brass=m["brass"], black2=gloss(D.mat("dn_black", (0.012, 0.012, 0.013), 0.32), 0.32),
        gold=gloss(D.mat("dn_gold", (0.56, 0.300, 0.040), 0.30, (0.50, 0.262, 0.034), 30), 0.28, 0.5), key=gloss(D.mat("dn_key", (0.74, 0.69, 0.56), 0.35, (0.66, 0.61, 0.49), 30), 0.35),
        paperw=paper("dn_paper", (0.50, 0.390, 0.235), (0.42, 0.155, 0.042), (0.165, 0.070, 0.036), 0.150), whitew=D.mat("dn_white", (0.66, 0.63, 0.55), 0.5, (0.58, 0.55, 0.475), 5, 0.05), hardwood=gloss(wood("dn_hard", (0.190, 0.090, 0.036), (0.095, 0.043, 0.018), (30.0, 1.4, 30.0)), 0.26, 0.5),
        rug=D.mat("dn_rug", (0.230, 0.050, 0.036), 1.0, (0.160, 0.034, 0.026), 60, 0.6), fdoor=gloss(D.mat("dn_fdoor", (0.62, 0.59, 0.51), 0.4, (0.54, 0.51, 0.44), 4, 0.05), 0.4),
        lino=Q.tiles("dn_lino", (0.52, 0.44, 0.29), (0.205, 0.145, 0.062), 0.30, 0.22), avocado=gloss(D.mat("dn_avo", (0.185, 0.205, 0.058), 0.30, (0.160, 0.178, 0.050), 5), 0.3, 0.45), formica=gloss(D.mat("dn_form", (0.52, 0.42, 0.26), 0.3, (0.46, 0.365, 0.22), 40), 0.3),
        kidwall=D.mat("dn_kidw", (0.36, 0.40, 0.50), 0.9, (0.31, 0.345, 0.44), 2, 0.05), kidrug=D.mat("dn_kidr", (0.42, 0.36, 0.26), 1.0, (0.33, 0.28, 0.20), 60, 0.6), quilta=D.mat("dn_quilta", (0.34, 0.090, 0.075), 0.95, (0.28, 0.072, 0.060), 12, 0.35), quiltb=D.mat("dn_quiltb", (0.075, 0.150, 0.265), 0.95, (0.058, 0.120, 0.215), 12, 0.35),
        pillow=D.mat("dn_pillow", (0.70, 0.68, 0.62), 0.9, (0.62, 0.60, 0.55), 12, 0.2), sheet=D.mat("dn_sheet", (0.72, 0.69, 0.60), 0.92, (0.64, 0.61, 0.53), 10, 0.15), toy=[gloss(D.mat(f"dn_toy{k}", a, 0.4), 0.4) for k, a in enumerate(((0.50, 0.050, 0.035), (0.050, 0.150, 0.420), (0.60, 0.360, 0.040), (0.070, 0.270, 0.095)))],
        side=D.mat("dn_side", (0.300, 0.330, 0.350), 0.8, (0.250, 0.278, 0.296), 3, 0.10), shingle=D.mat("dn_shing", (0.060, 0.052, 0.050), 0.95, (0.036, 0.031, 0.031), 9, 0.8), lawn=D.mat("dn_lawn", (0.030, 0.060, 0.026), 1.0, (0.014, 0.030, 0.014), 4, 0.8), blade=D.mat("dn_blade", (0.050, 0.095, 0.036), 0.6, (0.024, 0.050, 0.020), 5),
        path=D.mat("dn_path", (0.200, 0.195, 0.185), 0.9, (0.145, 0.142, 0.136), 5, 0.4), tree2=D.mat("dn_tree", (0.004, 0.006, 0.008), 1.0),
        pyj=D.mat("dn_pyj", (0.070, 0.165, 0.330), 0.95, (0.055, 0.130, 0.270), 14, 0.35), hairb=gloss(D.mat("dn_hairb", (0.030, 0.018, 0.012), 0.5), 0.5, 0.4),
        # the clown
        paint=greasepaint(), white2=gloss(D.mat("cl_white", (0.66, 0.635, 0.575), 0.45, (0.58, 0.555, 0.50), 14, 0.08), 0.45, 0.3), satina=gloss(D.mat("cl_satina", (0.52, 0.300, 0.036), 0.36, (0.43, 0.240, 0.026), 5, 0.55), 0.36, 0.55), satinb=gloss(D.mat("cl_satinb", (0.165, 0.040, 0.210), 0.36, (0.125, 0.029, 0.165), 5, 0.55), 0.36, 0.55),
        ruff=D.mat("cl_ruff", (0.62, 0.58, 0.48), 0.75, (0.52, 0.48, 0.39), 9, 0.10), ruffe=D.mat("cl_ruffe", (0.165, 0.040, 0.210), 0.6), pom=D.mat("cl_pom", (0.56, 0.070, 0.026), 0.98, (0.42, 0.046, 0.018), 70, 0.6), glove=D.mat("cl_glove", (0.70, 0.68, 0.62), 0.85, (0.61, 0.59, 0.53), 60, 0.15),
        rust=gloss(D.mat("cl_hair", (0.36, 0.085, 0.018), 0.55, (0.24, 0.050, 0.012), 30), 0.55, 0.4), nose=gloss(D.mat("cl_nose", (0.50, 0.020, 0.014), 0.16), 0.16, 0.6), shoea=gloss(D.mat("cl_shoea", (0.42, 0.036, 0.022), 0.25, (0.34, 0.028, 0.018), 9, 0.1), 0.25, 0.6), shoeb=gloss(D.mat("cl_shoeb", (0.64, 0.60, 0.50), 0.28, (0.54, 0.50, 0.41), 9, 0.1), 0.28, 0.5),
        bell=BI._metal(D.mat("cl_bell", (0.72, 0.46, 0.13), 0.22), 1.0) or None)
    if m["bell"] is None:
        m["bell"] = bpy.data.materials["cl_bell"]
    m["snow"], m["snowk"], m["snowat"] = static_("dn_snow")
    m["shade"], m["shadek"] = V.emit("dn_shade", (1.0, 0.50, 0.17), 2.6)
    m["night"], m["nightk"] = V.emit("dn_night", (0.50, 0.22, 1.0), 2.2)
    m["pane"], m["panek"] = V.emit("dn_pane", (0.10, 0.17, 0.36), 0.5)
    outside(m["pane"])
    m["globe"], m["globek"] = V.emit("dn_globe", (1.0, 0.62, 0.28), 5.0)
    m["wina"], m["winak"] = V.emit("dn_wina", (1.0, 0.55, 0.20), 1.6)
    m["winv"], m["winvk"] = V.emit("dn_winv", (0.44, 0.17, 0.95), 1.5)
    return m


def outside(m):
    """What a window shows at night: a little sky over black hedges."""
    nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tc, no, sx, ad, rp = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeValToRGB"))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 5.0, 6
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(tc.outputs["Object"], sx.inputs[0])
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.75
    nt.links.new(no.outputs["Fac"], ad.inputs[0]), nt.links.new(sx.outputs["Z"], ad.inputs[2])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.36, (0.006, 0.010, 0.022, 1), 0.41, (0.075, 0.125, 0.27, 1)
    e.new(0.95).color = (0.026, 0.050, 0.140, 1)
    nt.links.new(ad.outputs[0], rp.inputs[0]), nt.links.new(rp.outputs[0], bs.inputs["Emission Color"])


def light(sc, name, at, col, e, size=0.08, kind="POINT"):
    li = bpy.data.lights.new(name, kind)
    li.color, li.energy = col, e
    if kind == "POINT":
        li.shadow_soft_size = size
    else:
        li.size = size
    o = bpy.data.objects.new(name, li)
    o.location = at
    o.visible_glossy = False
    sc.collection.objects.link(o)
    return o


def paint_wall(name, x0, x1, y0, y1, z0, z1, m, par=None):
    """A flat upright wall between two points on the floor."""
    return _par(V.grid(name, 2, 2, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * v), m), par)


def _par(o, p):
    o.parent = p
    return o


def panelled(name, a, b, h, m, rng, par=None, skip=()):
    """A wall of upright boards from a to b (floor points); the boards look to the left of a -> b. skip: (from, to, z0, z1) holes along it."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    L = (b - a).length
    d = (b - a) / L
    ang = math.atan2(d.y, d.x)
    n = Vector((-d.y, d.x, 0))
    x = 0.0
    while x < L - 0.01:
        w = min(rng.choice((0.09, 0.13, 0.17, 0.21)), L - x)
        c = x + w / 2
        spans = [(0.0, h)]
        for p, q, z0, z1 in skip:
            if p < c < q:
                spans = [s for s in ((0.0, z0), (z1, h)) if s[1] - s[0] > 0.02]
        for z0, z1 in spans:
            o = bx(name, tuple(a + d * c + n * (-0.012 + rng.uniform(-0.0015, 0.0015)) + Vector((0, 0, (z0 + z1) / 2))), (w - 0.007, 0.024, z1 - z0), rng.choice(m["plank"]), par, 0.004, (0, 0, ang))
            o.data.name = name
        x += w
    s = lambda z, hh, t, mt: bx(name + "_trim", tuple((a + b) / 2 + n * (t / 2 - 0.002) + Vector((0, 0, z))), (L, t, hh), mt, par, 0.005, (0, 0, ang))    # noqa: E731
    s(0.055, 0.11, 0.022, m["walnut"]), s(h - 0.035, 0.07, 0.030, m["walnut"])
    back = (a + b) / 2 - n * 0.030
    if not skip:
        bx(name + "_back", (back.x, back.y, h / 2), (L, 0.010, h), m["groove"], par, 0.001, (0, 0, ang))


def shag(name, x0, x1, y0, y1, m, n, h=0.026, seed=1, thin=0.0016):
    """The pile of a deep carpet."""
    r = np.random.default_rng(seed)
    b = np.stack([r.uniform(x0, x1, n), r.uniform(y0, y1, n), np.zeros(n)], 1)
    d = r.normal(size=(n, 3)) * (0.55, 0.55, 0)
    hh = h * r.uniform(0.7, 1.25, n)
    P = np.stack([b, b + d * hh[:, None] * 0.25 + np.stack([0 * hh, 0 * hh, hh * 0.62], 1), b + d * hh[:, None] * 0.95 + np.stack([0 * hh, 0 * hh, hh], 1)], 1)
    return E.ribbons(name, P, np.array((thin, thin * 0.9, thin * 0.35)), m)


def picture(m, par, c, w, h, k, ang=0.0):
    """A framed landscape in thick paint."""
    fr = m["walnut"] if k % 2 else m["brass"]
    e = H.empty("dn_pic", par, c)
    e.rotation_euler = (0, 0, ang)
    for x, z, sx, sz in ((0, h / 2, w + 0.05, 0.04), (0, -h / 2, w + 0.05, 0.04), (-w / 2, 0, 0.04, h), (w / 2, 0, 0.04, h)):
        bx("dn_frame", (x, -0.010, z), (sx, 0.026, sz), fr, e, 0.006)
    a = [(0.12, 0.10, 0.055), (0.050, 0.095, 0.100), (0.150, 0.075, 0.030), (0.075, 0.085, 0.045)][k % 4]
    q = D.mat(f"dn_oil{k}", a, 0.5, tuple(x * 3.2 for x in a), 5.0 + k, 0.5, None)
    bx("dn_canvas", (0, -0.002, 0), (w, 0.012, h), q, e, 0.001)
    return e


# ---------------------------------------------------------------- the den
class Den:
    """The camera sits on the sofa at the near side and looks along +Y."""
    X0, X1, Y0, Y1, Z = -2.75, 2.75, -1.6, 4.0, 2.46
    LAMP = Vector((-2.28, 3.52, 0))
    TV = Vector((1.62, 3.36, 0))
    PHONE = Vector((0.62, 0.66, 0.585))

    def __init__(self, m, rng, sc):
        X0, X1, Y0, Y1, Z = self.X0, self.X1, self.Y0, self.Y1, self.Z
        self.m = m
        plane("dn_floor", X0, X1, Y0, Y1, 0, m["carpet"]), plane("dn_ceiling", X0, X1, Y0, Y1, Z, m["ceilw"], up=-1)
        self.pile, self.flat = shag("dn_pile", X0 + 0.02, X1 - 0.02, 0.4, Y1 - 0.03, m["shag"], 150000), None
        panelled("dn_wall", (X1, Y1), (X0, Y1), Z, m, rng), panelled("dn_wall", (X0, Y1), (X0, Y0), Z, m, rng), panelled("dn_wall", (X1, Y0), (X1, Y1), Z, m, rng)
        # the window behind its drapes
        wx = 0.66
        bx("dn_wpane", (wx, Y1 - 0.030, 1.42), (0.62, 0.01, 1.05), m["pane"], None, 0.001)
        for c, s in (((wx, Y1 - 0.045, 1.42), (0.022, 0.03, 1.05)), ((wx, Y1 - 0.045, 1.42), (0.62, 0.03, 0.022)), ((wx, Y1 - 0.045, 0.88), (0.74, 0.07, 0.05)), ((wx, Y1 - 0.045, 1.96), (0.74, 0.05, 0.06))):
            bx("dn_wbar", c, s, m["whitew"], None, 0.004)
        for s in (-1, 1):
            f = lambda u, v, s=s: (wx + s * (0.24 + 0.30 * u + 0.020 * np.sin(v * 3)), Y1 - 0.105 + 0.030 * np.sin(u * 34 + s) * (0.7 + 0.3 * v), 0.10 + 1.98 * v)    # noqa: E731
            V.grid("dn_drape", 90, 14, f, m["drape"])
        bx("dn_rail", (wx, Y1 - 0.10, 2.10), (1.30, 0.022, 0.022), m["brass"], None, 0.010)
        self.tv(m, rng, sc), self.lampp(m, sc), self.phone(m), self.things(m, rng)

    def tv(self, m, rng, sc):
        e = H.empty("dn_tv", None, tuple(self.TV))
        e.rotation_euler = (0, 0, -0.30)
        bx("dn_tvbox", (0, 0, 0.44), (0.98, 0.46, 0.66), m["walnut"], e, 0.012)
        for x in (-0.42, 0.42):
            for y in (-0.17, 0.17):
                bx("dn_tvleg", (x, y, 0.055), (0.05, 0.05, 0.11), m["walnut"], e, 0.006)
        bx("dn_tvface", (-0.12, -0.232, 0.46), (0.66, 0.014, 0.53), m["black2"], e, 0.02)
        rows = []
        for j in range(25):
            v = -1 + 2 * j / 24
            rows.append([(-0.12 + 0.295 * u * (1 - 0.035 * v * v), -0.240 - 0.030 * (1 - 0.5 * (u * u + v * v)), 0.46 + 0.228 * v * (1 - 0.035 * u * u)) for u in [-1 + 2 * i / 30 for i in range(31)]])
        self.screen = D.loft("dn_screen", rows, m["snow"], e, cap=False, closed=False)
        self.screen.visible_diffuse = False
        bx("dn_tvgrill", (0.355, -0.234, 0.36), (0.20, 0.010, 0.30), m["drape"], e, 0.004)
        for z in (0.62, 0.70):
            D.loft("dn_dial", [[(0.355 + C(a) * r, y, z + S(a) * r) for a in [2 * PI * i / 28 for i in range(28)]] for y, r in ((-0.232, 0.030), (-0.246, 0.030), (-0.248, 0.027), (-0.262, 0.022), (-0.264, 0.019))], m["brass"], e)
        for s in (-1, 1):                                       # rabbit ears
            D.tube("dn_ear", [Vector((0.02, 0.05, 0.79)), Vector((0.02 + s * 0.24, 0.05, 1.22 + 0.05 * s))], 0.0032, m["brass"], e)
        D.loft("dn_earb", [[(0.02 + C(a) * r, 0.05 + S(a) * r, z) for a in [2 * PI * i / 24 for i in range(24)]] for z, r in ((0.77, 0.055), (0.785, 0.052), (0.81, 0.020))], m["black2"], e)
        self.glow = light(sc, "dn_tvl", tuple(self.TV + Vector((-0.20, -0.62, 0.50))), (0.52, 0.68, 1.0), 12, 0.42, "AREA")
        self.glow.rotation_euler = (math.radians(86), 0, math.radians(-26))

    def lampp(self, m, sc):
        x, y, _ = self.LAMP
        ring = lambda q, z, n=40: [(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        D.loft("dn_lampf", [ring(q, z) for z, q in ((0.0, 0.140), (0.018, 0.140), (0.030, 0.120), (0.045, 0.035), (0.10, 0.017), (0.62, 0.014), (0.64, 0.030), (0.68, 0.030), (0.70, 0.014), (1.42, 0.012))], m["brass"], None)
        rows = [[(x + C(a) * q * (1 + 0.018 * (i % 2)), y + S(a) * q * (1 + 0.018 * (i % 2)), z) for i, a in enumerate([2 * PI * i / 120 for i in range(120)])] for z, q in ((1.38, 0.245), (1.72, 0.155))]
        self.shade = D.loft("dn_shade", rows, m["shade"], None, cap=False)
        for z, q in ((1.38, 0.249), (1.72, 0.159)):
            D.tube("dn_shadet", [Vector(p) for p in ring(q, z)] + [Vector(ring(q, z)[0])], 0.006, m["drape"], None)
        self.shade.visible_shadow = False
        self.bulb = light(sc, "dn_bulb", (x, y, 1.50), (1.0, 0.56, 0.23), 46, 0.10)

    def phone(self, m):
        x, y, z = self.PHONE
        ring = lambda q, zz, n=48: [(x + C(a) * q, y + S(a) * q, zz) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        D.loft("dn_table", [ring(q, zz) for zz, q in ((z - 0.030, 0.285), (z - 0.026, 0.295), (z - 0.004, 0.295), (z, 0.290))], m["walnut"], None)
        D.loft("dn_tablel", [ring(q, zz) for zz, q in ((0.0, 0.17), (0.02, 0.17), (0.05, 0.055), (0.20, 0.030), (0.36, 0.045), (z - 0.03, 0.10))], m["walnut"], None)
        e = self.tel = H.empty("dn_tel", None, (x - 0.02, y + 0.02, z))
        e.rotation_euler = (0, 0, math.radians(-34))
        rows = []                                               # a wedge with a soft edge
        for y_, h, w in ((-0.112, 0.010, 0.096), (-0.110, 0.034, 0.100), (-0.060, 0.048, 0.100), (0.030, 0.076, 0.098), (0.070, 0.088, 0.094), (0.106, 0.084, 0.092), (0.112, 0.060, 0.088)):
            row = []
            for i in range(40):
                a = 2 * PI * i / 40
                ca, sa = (math.copysign(abs(q) ** 0.36, q) for q in (C(a), S(a)))
                row.append((ca * w, y_, 0.004 + (sa * 0.5 + 0.5) * h))
            rows.append(row)
        D.loft("dn_telb", rows, m["gold"], e)
        th = math.atan2(0.028, 0.09)
        for j in range(4):
            for i in range(3):
                yy = -0.078 + 0.026 * (3 - j)
                bx("dn_telk", (-0.030 + 0.030 * i, yy, 0.0515 + (yy + 0.060) * 0.311 + 0.004), (0.020, 0.017, 0.010), m["key"], e, 0.003, (th, 0, 0))
        for s in (-1, 1):
            for yy in (0.052, 0.098):
                bx("dn_telh", (s * 0.062, yy, 0.094), (0.044, 0.012, 0.022), m["gold"], e, 0.005)
        # the receiver, which is in your hand, and its curly cord
        self.rec = H.empty("dn_rec")
        rows = []
        for u in np.linspace(-1, 1, 41):
            r = 0.0155 + 0.0125 * (abs(u) ** 5)
            rows.append([(C(a) * r * 1.25, 0.034 * u * u + S(a) * r, 0.098 * u) for a in [2 * PI * i / 24 for i in range(24)]])
        D.loft("dn_recb", rows, m["gold"], self.rec)
        for u in (-1, 1):
            D.loft("dn_recc", [[(C(a) * q, yy, 0.088 * u + S(a) * q) for a in [2 * PI * i / 32 for i in range(32)]] for yy, q in ((0.030, 0.024), (0.040, 0.031), (0.056, 0.031), (0.060, 0.027))], m["gold"], self.rec)
        self.cordn, self.cordk = 34, 12
        n, k = self.cordn * self.cordk, 7
        self.cord = E.solid("dn_cord", np.zeros((n * k, 3)) + (0, 0, -400), [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)], m["gold"], None)
        self.hang()

    def hang(self, M=None, t=0.0):
        """The receiver at M (its mouth end is -Z), or on the cradle."""
        rest = self.tel.matrix_world.copy() if self.tel.matrix_world.translation.length > 0.1 else tr(self.tel.location) @ self.tel.rotation_euler.to_matrix().to_4x4()
        X = rest @ tr((0, 0.075, 0.148)) @ rot(PI / 2, 4, "Y") @ rot(-PI / 2, 4, "Z") if M is None else M
        self.rec.matrix_world = X
        a, b = rest @ Vector((-0.104, 0.06, 0.02)), X @ Vector((0, 0.030, -0.108))
        d = b - a
        sag = 0.10 + 0.10 * max(0.0, 0.9 - d.length)
        n, k = self.cordn * self.cordk, 7
        u = np.linspace(0, 1, n)
        P = np.array(a)[None] + np.array(d)[None] * u[:, None]
        P[:, 2] -= sag * np.sin(PI * u) ** 0.8 * (1 - 0.35 * u)
        P += np.stack([0 * u, 0 * u, 0.004 * np.sin(9 * u + 2.1 * t)], 1) * np.sin(PI * u)[:, None]
        t_ = np.gradient(P, axis=0)
        t_ /= np.linalg.norm(t_, axis=1)[:, None]
        q = np.cross(t_, np.array((0.2, 0.9, 0.1)))
        q /= np.linalg.norm(q, axis=1)[:, None]
        w = np.cross(t_, q)
        ph = 2 * PI * self.cordn * u
        r = 0.0068 * np.clip(np.minimum(u, 1 - u) * 30, 0.1, 1)
        P = P + (np.cos(ph) * r)[:, None] * q + (np.sin(ph) * r)[:, None] * w
        t_ = np.gradient(P, axis=0)
        t_ /= np.linalg.norm(t_, axis=1)[:, None]
        q = np.cross(t_, np.array((0.2, 0.3, 0.93)))
        q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9
        w = np.cross(t_, q)
        a_ = 2 * np.pi * np.arange(k) / k
        v = P[:, None] + 0.0021 * (np.cos(a_)[None, :, None] * q[:, None] + np.sin(a_)[None, :, None] * w[:, None])
        self.cord.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.cord.data.update()

    def things(self, m, rng):
        Y1, X0 = self.Y1, self.X0
        picture(m, None, (-0.72, Y1 - 0.02, 1.62), 0.56, 0.40, 0), picture(m, None, (-1.45, Y1 - 0.02, 1.80), 0.30, 0.38, 1), picture(m, None, (X0 + 0.02, 2.05, 1.62), 0.62, 0.44, 2, PI / 2)
        # a toy box, a ball and some blocks
        e = H.empty("dn_box", None, (-2.32, 2.10, 0))
        e.rotation_euler = (0, 0, PI / 2 - 0.05)
        bx("dn_tbox", (0, 0, 0.20), (0.66, 0.38, 0.38), m["toy"][1], e, 0.012), bx("dn_tlid", (0, 0.02, 0.405), (0.70, 0.42, 0.030), m["toy"][2], e, 0.010)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.115, location=(-1.78, 1.72, 0.125))
        o = bpy.context.object
        o.name = "dn_ball"
        o.data.materials.append(m["toy"][0]), o.data.materials.append(m["key"])
        for p in o.data.polygons:
            p.use_smooth, p.material_index = True, int(abs(p.center.z) < 0.030)
        o.rotation_euler = (0.5, 0.35, 0)
        for k, (x, y, z, a) in enumerate(((-0.30, 2.95, 0.045, 0.2), (-0.17, 3.05, 0.045, 0.9), (-0.235, 3.00, 0.120, 0.5), (0.02, 2.80, 0.045, 1.2))):
            bx("dn_block", (x, y, z), (0.072,) * 3, m["toy"][k % 4], None, 0.008, (0, 0, a))
        # a fern in a hanger
        p = Vector((2.25, 2.55, 1.72))
        D.loft("dn_pot", [[(p.x + C(a) * q, p.y + S(a) * q, p.z + z) for a in [2 * PI * i / 36 for i in range(36)]] for z, q in ((-0.14, 0.060), (-0.135, 0.078), (0.0, 0.112), (0.006, 0.112), (0.006, 0.098), (-0.02, 0.095))], m["pot"], None)
        E.tubes("dn_hanger", [np.array([p + Vector((C(a) * 0.115, S(a) * 0.115, 0)), p + Vector((C(a) * 0.06, S(a) * 0.06, 0.36)), Vector((p.x, p.y, self.Z))]) for a in (0.3, 2.4, 4.5)], 0.0045, m["string"], None)
        P = []
        for _ in range(70):
            a, L, dn = rng.uniform(0, 6.283), rng.uniform(0.25, 0.52), rng.uniform(0.25, 0.75)
            P.append([p + Vector((C(a) * L * u, S(a) * L * u, 0.02 + 0.22 * S(PI * min(1, u * 1.05)) * (1 - 0.4 * dn) - L * dn * u ** 2.4)) for u in [i / 11 for i in range(12)]])
        E.ribbons("dn_fern", np.array([[tuple(q) for q in r] for r in P]), 0.017 * np.sin(PI * np.linspace(0.06, 0.985, 12)) ** 0.8, m["leaf"], None)

    def dents(self, at, steps=()):
        """Where two big shoes have stood for a long time. at: (x, y, yaw) of whoever stood there; steps: (x, y, yaw, foot 0 or 1)."""
        n = len(self.pile.data.vertices)
        co = np.empty(3 * n, np.float32)
        self.pile.data.vertices.foreach_get("co", co)
        self.up, p = co.copy(), co.reshape(n, 3).copy()
        for x, y, yaw, feet in [(*a, (-1, 1)) for a in at] + [(*a[:3], ((-1, 1)[a[3]],)) for a in steps]:
            for s in feet:
                dx, dy = p[:, 0] - x, p[:, 1] - y
                a, b = dx * C(yaw) + dy * S(yaw) - s * 0.135, -dx * S(yaw) + dy * C(yaw) + 0.140
                w = 0.052 + 0.040 * np.clip(-b / 0.2, 0, 1)
                k = np.clip((1 - np.sqrt((a / w) ** 2 + (b / 0.235) ** 2)) * 5 + 0.5, 0, 1)
                p[:, 2] = p[:, 2] * (1 - k) + 0.0012 * k
        self.flat, self.isflat = p.ravel(), False

    def pressed(self, on):
        if self.flat is not None and on != self.isflat:
            self.isflat = on
            self.pile.data.vertices.foreach_set("co", self.flat if on else self.up)
            self.pile.data.update()

    def flicker(self, t, f, on=1.0, lamp=1.0):
        """Snow on the screen, and what it throws into the room."""
        r = random.Random(int(f) * 7 + 3)
        self.m["snowat"].default_value = (r.uniform(0, 50), r.uniform(0, 50), r.uniform(0, 50))
        k = 1 + 0.16 * S(t * 23) * S(t * 7.1) + 0.10 * S(t * 41 + 1)
        self.m["snowk"].default_value = 0.085 * k * on
        self.glow.data.energy = 15 * k * on
        self.bulb.data.energy = 46 * lamp
        self.m["shadek"].inputs["Emission Strength"].default_value = 2.6 * lamp


# ---------------------------------------------------------------- the stairs and the front door
class Hall:
    """Local frame: the stairs come down along +Y to y = 2.0; the front door is at y = 4.45."""
    RUN, RISE, N, BOT = 0.262, 0.182, 11, 2.0

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("hall", None, (HALL, 0, 0))
        plane("hl_floor", -0.62, 3.2, 1.6, 4.5, 0, m["hardwood"], par=r), plane("hl_ceil", -0.62, 3.2, 1.0, 4.5, 2.72, m["ceilw"], par=r, up=-1)
        for k in range(9):                                      # the gaps between the boards
            bx("hl_gap", (-0.55 + 0.42 * k, 3.0, 0.0006), (0.004, 3.0, 0.0012), m["groove"], r, 0.0003)
        paint_wall("hl_wall", -0.62, -0.62, -2.4, 4.5, 0, 5.2, m["paperw"], r), paint_wall("hl_wall", -0.62, -0.30, 4.5, 4.5, 0, 2.8, m["paperw"], r), paint_wall("hl_wall", 0.72, 3.2, 4.5, 4.5, 0, 2.8, m["paperw"], r)
        paint_wall("hl_wall", -0.30, 0.72, 4.5, 4.5, 2.16, 2.8, m["paperw"], r), paint_wall("hl_wall", 3.2, 3.2, 4.5, 1.0, 0, 2.8, m["paperw"], r)
        bx("hl_skirt", (-0.61, 3.28, 0.075), (0.025, 2.45, 0.15), m["whitew"], r, 0.005), bx("hl_skirt", (1.99, 4.49, 0.075), (2.45, 0.025, 0.15), m["whitew"], r, 0.005)
        RU, RI, N, BT = self.RUN, self.RISE, self.N, self.BOT
        for k in range(N):
            y, z = BT - RU * k, RI * (k + 1)
            bx("hl_riser", (0, y - 0.012, z - RI / 2 - 0.012), (1.18, 0.024, RI), m["whitew"], r, 0.002)
            bx("hl_tread", (0, y - RU / 2 + 0.012, z - 0.015), (1.20, RU + 0.036, 0.030), m["hardwood"], r, 0.010)
            bx("hl_runner", (-0.02, y - RU / 2 + 0.014, z + 0.004), (0.74, RU + 0.040, 0.012), m["carpet"], r, 0.005)
            bx("hl_runner2", (-0.02, y + 0.031 - 0.014, z - RI / 2 - 0.02), (0.74, 0.010, RI - 0.02), m["carpet"], r, 0.003)
            for q in (0.30, 0.78):                              # two balusters on every tread
                yy = y - RU * q + 0.02
                rail = 0.86 + RI * (BT - yy) / RU + 0.04
                D.loft("hl_bal", [[(0.555 + C(a) * w, yy + S(a) * w, zz) for a in [2 * PI * i / 14 for i in range(14)]] for zz, w in ((z, 0.017), (z + 0.10, 0.017), (z + 0.12, 0.022), (z + 0.15, 0.012), (z + 0.32, 0.020), (z + 0.55, 0.012), (rail, 0.011))], m["whitew"], r)
        a, b = Vector((0.555, BT + 0.05, 0.90)), Vector((0.555, BT - RU * N, 0.90 + RI * N + 0.03))
        D.tube("hl_rail", [a, (a + b) / 2, b], 0.030, m["walnut"], r)
        ring = lambda q, z: [(0.555 + C(t) * q, BT + 0.10 + S(t) * q, z) for t in [2 * PI * i / 28 for i in range(28)]]    # noqa: E731
        D.loft("hl_newel", [ring(q, z) for z, q in ((0.0, 0.055), (0.24, 0.055), (0.26, 0.062), (0.30, 0.040), (0.70, 0.046), (0.86, 0.040), (0.90, 0.056), (0.97, 0.056), (0.99, 0.030), (1.02, 0.050), (1.07, 0.060), (1.12, 0.045), (1.14, 0.010))], m["walnut"], r)
        # the front door
        for x, w, h, z in ((-0.33, 0.10, 2.16, 1.08), (0.75, 0.10, 2.16, 1.08)):
            bx("hl_case", (x, 4.47, z), (w, 0.07, h), m["whitew"], r, 0.006)
        bx("hl_case", (0.21, 4.47, 2.18), (1.18, 0.08, 0.11), m["whitew"], r, 0.006)
        d = self.door = H.empty("hl_door", r, (-0.275, 4.485, 0))
        bx("hl_leaf", (0.485, 0, 1.06), (0.965, 0.044, 2.11), m["fdoor"], d)
        for z, h in ((0.42, 0.52), (1.04, 0.54)):
            for x in (0.255, 0.715):
                bx("hl_pan", (x, -0.023, z), (0.330, 0.016, h), m["fdoor"], d, 0.010), bx("hl_pan2", (x, -0.031, z), (0.245, 0.016, h - 0.09), m["fdoor"], d, 0.010)
        for k in range(4):                                      # the fan of glass at the top
            a0, a1 = PI * k / 4 + 0.05, PI * (k + 1) / 4 - 0.05
            pts = [(0.485 + C(a) * q, -0.026, 1.56 + S(a) * q) for q, aa in ((0.10, (a0, a1)), (0.33, (a1, a0))) for a in np.linspace(*aa, 7)]
            E.solid("hl_fan", pts, [tuple(range(len(pts)))], m["pane"], d, False)
        ball = lambda at, q, mt, p: self._ball(at, q, mt, p)    # noqa: E731
        ball((0.895, -0.070, 0.98), 0.030, m["knob"], d), bx("hl_kn", (0.895, -0.028, 0.98), (0.055, 0.012, 0.13), m["knob"], d, 0.004)
        for k in range(9):                                      # a chain
            ball((0.80 + 0.022 * k, -0.040, 1.30 - 0.05 * S(PI * k / 8)), 0.007, m["brass"], d)
        bx("hl_rug", (0.30, 3.15, 0.006), (0.92, 1.45, 0.012), m["rug"], r, 0.004)
        shag("hl_pile", HALL - 0.14, HALL + 0.74, 2.45, 3.86, m["rug"], 26000, 0.012, 4, 0.0012).location.z = 0.010
        for k, (y, z, w, h) in enumerate(((3.35, 1.60, 0.34, 0.44), (2.55, 1.86, 0.28, 0.36), (1.85, 2.10, 0.32, 0.42), (1.15, 2.60, 0.30, 0.38))):
            picture(m, r, (-0.605, y, z), w, h, k, PI / 2)
        x, y = 0.35, 3.05                                       # the lamp of the hall
        D.tube("hl_cord", [Vector((x, y, 2.72)), Vector((x, y, 2.50))], 0.006, m["brass"], r)
        ring = lambda q, z: [(x + C(t) * q, y + S(t) * q, z) for t in [2 * PI * i / 36 for i in range(36)]]    # noqa: E731
        D.loft("hl_globe", [ring(q, z) for z, q in ((2.50, 0.035), (2.485, 0.075), (2.44, 0.118), (2.38, 0.130), (2.32, 0.112), (2.28, 0.070), (2.265, 0.010))], m["globe"], r).visible_shadow = False
        self.lamp = light(sc, "hl_lamp", (HALL + x, y, 2.36), (1.0, 0.62, 0.30), 42, 0.12)
        # a small table with a bowl for the keys
        bx("hl_tab", (2.35, 4.28, 0.76), (0.80, 0.32, 0.035), m["walnut"], r, 0.006)
        for q in (-0.35, 0.35):
            bx("hl_tabl", (2.35 + q, 4.28, 0.37), (0.035, 0.28, 0.75), m["walnut"], r, 0.006)

    @staticmethod
    def _ball(at, q, mt, p):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=q, location=at)
        o = bpy.context.object
        o.name, o.parent = "hl_ball", p
        o.data.materials.append(mt), o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        return o

    def open(self, a=0.0):
        self.door.rotation_euler = (0, 0, math.radians(-a))     # swings into the hall


# ---------------------------------------------------------------- the kitchen, and the way out at the back
class Kitchen:
    """You run along +Y; the back door is at y = 5."""

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("kit", None, (KIT, 0, 0))
        plane("kt_floor", -1.6, 1.6, -3.2, 5.0, 0, m["lino"], par=r), plane("kt_ceil", -1.6, 1.6, -3.2, 5.0, 2.46, m["ceilw"], par=r, up=-1)
        paint_wall("kt_wall", -1.6, -1.6, -3.2, 5.0, 0, 2.5, m["paperw"], r), paint_wall("kt_wall", 1.6, 1.6, -3.2, 5.0, 0, 2.5, m["paperw"], r)
        for x0, x1, z0, z1 in ((-1.6, -0.52, 0, 2.5), (0.52, 1.6, 0, 2.5), (-0.52, 0.52, 2.10, 2.5)):
            paint_wall("kt_wall", x0, x1, 5.0, 5.0, z0, z1, m["paperw"], r)
        for x0, x1, z0, z1 in ((-1.6, -0.5, 0, 2.5), (0.5, 1.6, 0, 2.5), (-0.5, 0.5, 2.08, 2.5)):       # the doorway you came through
            paint_wall("kt_wall", x0, x1, -1.6, -1.6, z0, z1, m["paperw"], r)
        for x in (-0.53, 0.53):
            bx("kt_case", (x, -1.6, 1.04), (0.09, 0.12, 2.08), m["whitew"], r, 0.005), bx("kt_case", (x, 4.98, 1.05), (0.08, 0.070, 2.12), m["whitew"], r, 0.005)
        bx("kt_case", (0, -1.6, 2.10), (1.15, 0.12, 0.09), m["whitew"], r, 0.005), bx("kt_case", (0, 4.98, 2.12), (1.14, 0.08, 0.08), m["whitew"], r, 0.005)
        for k in range(7):                                      # cupboards on the left
            y = -1.1 + 0.62 * k
            bx("kt_cab", (-1.32, y, 0.44), (0.56, 0.60, 0.80), m["avocado"], r, 0.008), bx("kt_cabu", (-1.42, y, 1.86), (0.36, 0.60, 0.66), m["avocado"], r, 0.008)
            bx("kt_pull", (-1.03, y + 0.20, 0.72), (0.012, 0.10, 0.014), m["brass"], r, 0.004), bx("kt_pull", (-1.23, y + 0.20, 1.60), (0.012, 0.10, 0.014), m["brass"], r, 0.004)
        bx("kt_top", (-1.30, 0.76, 0.865), (0.62, 4.36, 0.040), m["formica"], r, 0.006)
        bx("kt_fridge", (1.24, 1.75, 0.88), (0.70, 0.74, 1.76), m["avocado"], r, 0.03), bx("kt_fline", (0.886, 1.75, 1.24), (0.010, 0.74, 0.012), m["groove"], r, 0.001), bx("kt_fpull", (0.868, 1.46, 0.98), (0.022, 0.026, 0.36), m["brass"], r, 0.006)
        bx("kt_stove", (1.26, 0.42, 0.45), (0.64, 0.74, 0.90), m["whitew"], r, 0.012)
        for a in (0.18, 0.42, 0.66):
            Hall._ball((0.93, a, 0.80), 0.022, m["black2"], r)
        d = self.door = H.empty("kt_door", r, (-0.47, 5.0, 0))
        bx("kt_leaf", (0.47, 0, 0.42), (0.93, 0.044, 0.84), m["fdoor"], d)
        for c, s in (((0.06, 0, 1.45), (0.13, 0.044, 1.24)), ((0.88, 0, 1.45), (0.13, 0.044, 1.24)), ((0.47, 0, 2.01), (0.928, 0.050, 0.15)), ((0.47, 0, 0.905), (0.928, 0.050, 0.15)), ((0.47, 0, 1.45), (0.025, 0.034, 1.0)), ((0.47, 0, 1.45), (0.74, 0.041, 0.025))):
            bx("kt_leaf2", c, s, m["fdoor"], d, 0.003)
        bx("kt_pane", (0.47, 0.012, 1.45), (0.72, 0.006, 1.02), m["pane"], d, 0.001)
        Hall._ball((0.86, -0.065, 0.98), 0.028, m["knob"], d)
        self.moonl = light(sc, "kt_moon", (KIT, 4.7, 1.55), (0.42, 0.55, 1.0), 26, 0.75, "AREA")
        self.moonl.rotation_euler = (math.radians(-90 + 14), 0, 0)
        self.back = light(sc, "kt_back", (KIT + 0.1, -2.7, 2.1), (1.0, 0.58, 0.26), 32, 0.20)


# ---------------------------------------------------------------- the children's room
class KidsRoom:
    BEDS = ((-0.92, 0), (0.92, 1))

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("kids", None, (KIDS, 0, 0))
        plane("kr_floor", -2.1, 2.1, -1.2, 3.4, 0, m["kidrug"], par=r), plane("kr_ceil", -2.1, 2.1, -1.2, 3.4, 2.4, m["ceilw"], par=r, up=-1)
        paint_wall("kr_wall", -2.1, 2.1, 3.4, 3.4, 0, 2.4, m["kidwall"], r), paint_wall("kr_wall", -2.1, -2.1, -1.2, 3.4, 0, 2.4, m["kidwall"], r)
        for y0, y1, z0, z1 in ((-1.2, 0.95, 0, 2.4), (1.80, 3.4, 0, 2.4), (0.95, 1.80, 2.05, 2.4)):
            paint_wall("kr_wall", 2.1, 2.1, y0, y1, z0, z1, m["kidwall"], r)
        bx("kr_skirt", (0, 3.385, 0.06), (4.2, 0.02, 0.12), m["whitew"], r, 0.004)
        self.quilts = []
        for x, k in self.BEDS:
            bx("kr_head", (x, 3.33, 0.52), (0.98, 0.05, 0.96), m["whitew"], r, 0.03)
            bx("kr_base", (x, 2.36, 0.20), (0.94, 1.90, 0.18), m["whitew"], r, 0.02), bx("kr_matt", (x, 2.36, 0.37), (0.92, 1.88, 0.18), m["pillow"], r, 0.05)
            f = lambda u, v, x=x: (x + (u - 0.5) * 0.62 * (1 - 0.06 * np.abs(2 * v - 1) ** 3), 3.02 + (v - 0.5) * 0.40 * (1 - 0.05 * np.abs(2 * u - 1) ** 3), 0.47 + 0.115 * (np.clip(1 - np.abs(2 * u - 1) ** 3.2, 0, 1) * np.clip(1 - np.abs(2 * v - 1) ** 3.0, 0, 1)) ** 0.5 - 0.045 * np.exp(-((u - 0.5) / 0.17) ** 2 - ((v - 0.46) / 0.26) ** 2))    # noqa: E731
            V.grid("kr_pillow", 40, 30, f, m["pillow"]).parent = r

            def q(u, v, x=x, k=k):
                X, Y = (u - 0.5) * 1.30, 1.36 + 1.46 * v
                over = np.clip(np.abs(X) - 0.46, 0, None)
                lump = 0.150 * np.exp(-(X / (0.17 + 0.04 * v)) ** 2) * np.clip((v + 0.02) * 9, 0, 1) * (0.72 + 0.45 * v ** 2)
                fo = 0.012 * V.nz(X, Y, 5.0, 3.0 + k) + 0.006 * V.nz(X, Y, 14.0, 7.0 + k)
                return x + np.sign(X) * np.minimum(np.abs(X), 0.475 + over * 0.10), Y, 0.485 + lump + fo - over * 1.9
            self.quilts.append(_par(V.grid("kr_quilt", 90, 100, q, m[("quilta", "quiltb")[k]]), r))
            self.quilts[-1].modifiers.new("t", "SOLIDIFY").thickness = 0.018
        # the little lamp between the beds: a moon
        e = H.empty("kr_moon", r, (0, 3.36, 0.72))
        a = np.linspace(-PI * 0.60, PI * 0.60, 40)
        o_ = [(0.105 * C(t), 0.105 * S(t)) for t in a]
        i_ = [(0.052 + 0.082 * C(t) * 0.93, 0.0905 * S(t)) for t in a]
        rows = [[(-p[0] * s + -q_[0] * (1 - s), y, p[1] * s + q_[1] * (1 - s)) for p, q_ in zip(o_, i_)] for s, y in ((0.0, 0.0), (0.0, -0.020), (0.3, -0.034), (0.7, -0.034), (1.0, -0.020), (1.0, 0.0))]
        D.loft("kr_moonm", rows, m["night"], e, cap=False, closed=False)
        self.glow = light(sc, "kr_glow", (KIDS, 3.10, 0.80), (0.52, 0.24, 1.0), 26, 0.10)
        bx("kr_chest", (0, 3.18, 0.26), (0.52, 0.38, 0.52), m["whitew"], r, 0.012)
        for z in (0.16, 0.38):
            bx("kr_drawer", (0, 2.984, z), (0.46, 0.012, 0.19), m["whitew"], r, 0.006), Hall._ball((0, 2.968, z), 0.014, m["brass"], r)
        # the closet, which is not quite shut
        for y in (0.93, 1.82):
            bx("kr_case", (2.082, y, 1.03), (0.042, 0.08, 2.08), m["whitew"], r, 0.005)
        bx("kr_case", (2.08, 1.375, 2.09), (0.05, 0.97, 0.08), m["whitew"], r, 0.005)
        for c, s in (((2.80, 1.25, 1.1), (0.04, 1.6, 2.3)), ((2.46, 0.52, 1.1), (0.7, 0.04, 2.3)), ((2.46, 1.95, 1.1), (0.7, 0.04, 2.3))):
            bx("kr_dark", c, s, m["groove"], r, 0.002)
        d = self.closet = H.empty("kr_cdoor", r, (2.085, 1.795, 0))
        bx("kr_cleaf", (0, -0.42, 1.02), (0.036, 0.835, 2.02), m["whitew"], d, 0.006)
        for k in range(17):
            bx("kr_louv", (-0.020, -0.42, 0.20 + 0.10 * k), (0.012, 0.66, 0.070), m["whitew"], d, 0.004, (0, 0.35, 0))
        Hall._ball((-0.045, -0.775, 1.0), 0.020, m["brass"], d)
        self.shut(26)
        bx("kr_rug", (0, 1.05, 0.008), (1.35, 0.95, 0.016), m["quilta"], r, 0.006)
        for k, (x, y, a) in enumerate(((-0.42, 0.62, 0.3), (-0.30, 0.74, 1.0), (0.55, 0.35, 0.6))):
            bx("kr_block", (x, y, 0.053), (0.074,) * 3, m["toy"][k], r, 0.008, (0, 0, a))
        for k, (x, z) in enumerate(((-1.25, 1.42), (1.28, 1.36))):
            picture(m, r, (x, 3.38, z), 0.42, 0.56, 1 + 2 * k)

    def shut(self, a):
        self.closet.rotation_euler = (0, 0, math.radians(-a))


# ---------------------------------------------------------------- the house from the street
class Street:
    """The front looks to -Y, at y = 0. Upstairs, on the right, the children's window."""
    WIN = Vector((1.62, 0, 4.12))

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("street", None, (OUT, 0, 0))
        holes = [(-0.55, 0.55, 0.30, 2.50), (-3.05, -1.35, 0.95, 2.35), (1.20, 2.90, 0.95, 2.35), (self.WIN.x - 0.50, self.WIN.x + 0.50, 3.42, 4.82), (-2.45, -1.45, 3.42, 4.82), (-0.40, 0.40, 3.52, 4.62)]
        for k in range(44):                                     # clapboards, cut round the windows
            z = 0.32 + 0.122 * k
            if z > 5.55:
                break
            cuts = sorted((a, b) for a, b, z0, z1 in holes if z0 < z < z1)
            x = -4.2
            for a, b in cuts + [(4.2, 4.2)]:
                if a - x > 0.02:
                    bx("st_board", ((x + a) / 2, 0.02, z), (a - x, 0.026, 0.130), m["side"], r, 0.003, (-0.09, 0, 0)).data.name = "st_board"
                x = b
        bx("st_base", (0, 0.04, 0.13), (8.4, 0.10, 0.28), m["path"], r, 0.01)
        self.glass = {}
        for nm, (x0, x1, z0, z1), mt in (("den", holes[1], "wina"), ("dine", holes[2], "groove"), ("kids", holes[3], "winv"), ("bed", holes[4], "groove"), ("bath", holes[5], "groove")):
            x, z, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
            if nm != "kids":
                self.glass[nm] = bx("st_glass", (x, 0.055, z), (w, 0.01, h), m[mt], r, 0.001)
            for c, s in (((x, -0.005, z0 - 0.03), (w + 0.18, 0.10, 0.07)), ((x, 0.0, z1 + 0.04), (w + 0.18, 0.07, 0.09)), ((x0 - 0.04, 0.0, z), (0.088, 0.062, h + 0.06)), ((x1 + 0.04, 0.0, z), (0.088, 0.062, h + 0.06)), ((x, 0.018, z), (w, 0.026, 0.035)), ((x, 0.020, z), (0.022, 0.018, h))):
                bx("st_trim", c, s, m["whitew"], r, 0.005)
            if nm != "bath":
                for s in (-1, 1):
                    bx("st_shut", (x + s * (w / 2 + 0.23), -0.005, z), (0.28, 0.030, h + 0.06), m["satinb0"] if "satinb0" in m else m["walnut"], r, 0.006)
        # the children's room behind that window: a violet wall and the glow
        x, z = self.WIN.x, self.WIN.z
        bx("st_kback", (x, 1.65, z), (3.2, 0.04, 2.6), m["kidwall"], r, 0.002)
        for c, s in (((x - 1.5, 0.85, z), (0.04, 1.6, 2.6)), ((x + 1.5, 0.85, z), (0.04, 1.6, 2.6)), ((x, 0.85, z + 1.2), (3.0, 1.6, 0.04)), ((x, 0.85, 2.90), (3.0, 1.6, 0.04))):
            bx("st_kside", c, s, m["kidwall"], r, 0.002)
        self.vio = light(sc, "st_vio", (OUT + x - 0.55, 1.25, 3.70), (0.52, 0.22, 1.0), 55, 0.12)
        for s in (-1, 1):
            f = lambda u, v, s=s: (x + s * (0.30 + 0.20 * u), 0.10 + 0.018 * np.sin(u * 26 + s), 3.42 + 1.42 * v)    # noqa: E731
            V.grid("st_curt", 40, 6, f, m["pillow"]).parent = r
        # the front door, open, and the light of the hall
        for c, s in (((-0.74, 1.2, 1.4), (0.04, 2.4, 2.4)), ((0.74, 1.2, 1.4), (0.04, 2.4, 2.4)), ((0, 2.4, 1.4), (1.52, 0.04, 2.4)), ((0, 1.2, 2.55), (1.52, 2.4, 0.04))):
            bx("st_hall", c, s, m["paperw"], r, 0.002)
        bx("st_hallf", (0, 1.2, 0.28), (1.3, 2.4, 0.04), m["hardwood"], r, 0.002)
        self.warm = light(sc, "st_warm", (OUT, 0.9, 2.1), (1.0, 0.60, 0.27), 60, 0.10)
        for x_ in (-0.60, 0.60):
            bx("st_case", (x_, -0.01, 1.40), (0.13, 0.10, 2.30), m["whitew"], r, 0.006)
        bx("st_case", (0, -0.01, 2.56), (1.42, 0.12, 0.15), m["whitew"], r, 0.006)
        d = H.empty("st_door", r, (-0.50, 0.06, 0.30))
        d.rotation_euler = (0, 0, math.radians(82))
        bx("st_leaf", (0.485, 0, 1.06), (0.965, 0.044, 2.11), m["fdoor"], d)
        # porch, roof, chimney
        for k, (y, h) in enumerate(((-0.75, 0.28), (-1.62, 0.17))):
            bx("st_step", (0, y + 0.1 * k, h / 2), (2.1, 1.5 - 0.2 * k, h), m["path"], r, 0.012)
        for x_ in (-0.95, 0.95):
            D.loft("st_post", [[(x_ + C(a) * q, -1.30 + S(a) * q, zz) for a in [2 * PI * i / 24 for i in range(24)]] for zz, q in ((0.28, 0.085), (0.36, 0.085), (0.38, 0.062), (2.62, 0.055), (2.64, 0.085), (2.72, 0.085))], m["whitew"], r)
        bx("st_porch", (0, -0.72, 2.80), (2.3, 1.55, 0.16), m["whitew"], r, 0.01)
        rows = lambda y, z: [(-4.5, y, z), (4.5, y, z)]    # noqa: E731
        D.loft("st_roof", [rows(-0.45, 5.52), rows(-0.46, 5.62), rows(3.2, 7.65), rows(3.2, 7.55)], m["shingle"], r, cap=False, closed=False)
        for k in range(17):
            u = k / 16.0
            bx("st_shin", (0, -0.45 + 3.60 * u, 5.63 + 2.0 * u), (9.0, 0.235, 0.020), m["shingle"], r, 0.003, (math.atan2(2.0, 3.6) - 0.07, 0, 0))
        bx("st_gut", (0, -0.50, 5.52), (9.05, 0.11, 0.10), m["whitew"], r, 0.02)
        bx("st_chim", (-2.9, 1.9, 7.3), (0.62, 0.62, 1.8), m["pot"], r, 0.02)
        # the garden
        plane("st_lawn", -16, 16, -16, 6, -0.02, m["lawn"], par=r)
        bx("st_path", (0, -6.0, -0.005), (1.15, 8.2, 0.05), m["path"], r, 0.01)
        rr = np.random.default_rng(5)
        n = 60000
        px, py = rr.uniform(-5.5, 5.5, n), rr.uniform(-9.5, -0.2, n)
        ok = (np.abs(px) > 0.62) & ~((np.abs(px) < 1.1) & (py > -2.4))
        px, py = px[ok], py[ok]
        n = len(px)
        b = np.stack([px, py, np.full(n, -0.02)], 1)
        hh, dd = rr.uniform(0.035, 0.085, n), rr.normal(size=(n, 2)) * 0.022
        P = np.stack([b, b + np.stack([dd[:, 0] * 0.4, dd[:, 1] * 0.4, hh * 0.6], 1), b + np.stack([dd[:, 0], dd[:, 1], hh], 1)], 1)
        E.ribbons("st_grass", P, np.array((0.0030, 0.0026, 0.0005)), m["blade"], r)
        for x_, w, h in ((-3.7, 0.75, 0.95), (-2.3, 0.62, 0.80), (2.1, 0.68, 0.85), (3.5, 0.80, 1.00)):       # bushes under the windows
            v = []
            q = np.random.default_rng(int(abs(x_) * 10))
            for _ in range(2600):
                a, b_ = q.uniform(0, 2 * PI), math.acos(q.uniform(-0.2, 1))
                k = 1 + 0.16 * noise.noise((C(a) * 2 + x_, S(a) * 2, b_ * 2))
                p = Vector((x_ + C(a) * S(b_) * w * k, -0.62 + S(a) * S(b_) * 0.46 * k, 0.12 + C(b_) * h * k * 0.8))
                nr = q.normal(size=3) * 0.024
                v.append([tuple(p - Vector(nr)), tuple(p), tuple(p + Vector(nr))])
            E.ribbons("st_bush", np.array(v), np.array((0.004, 0.015, 0.003)), m["blade"], r)
            D.loft("st_bushc", [[(x_ + C(a) * w * 0.80 * S(t), -0.62 + S(a) * 0.36 * S(t), 0.10 + C(t) * h * 0.62) for a in [2 * PI * i / 24 for i in range(24)]] for t in np.linspace(0.05, 1.8, 10)], m["tree2"], r)
        for x_, y_, h in ((-7.2, 5.0, 9.5), (-5.9, 7.0, 11.0), (6.6, 5.4, 10.0), (8.6, 7.5, 12.0), (3.0, 9.0, 11.5), (-2.0, 9.5, 10.5)):      # big trees behind
            q = np.random.default_rng(int(abs(x_ * 7)))
            v = []
            for _ in range(5200):
                a, b_ = q.uniform(0, 2 * PI), math.acos(q.uniform(-0.8, 1))
                k = (0.55 + 0.45 * q.random() ** 0.4) * (1 + 0.30 * noise.noise((C(a) * 1.4 + x_, S(a) * 1.4, b_ * 1.6)))
                p = Vector((x_ + C(a) * S(b_) * h * 0.30 * k, y_ + S(a) * S(b_) * h * 0.30 * k, h * 0.66 + C(b_) * h * 0.36 * k))
                nr = q.normal(size=3) * 0.17
                v.append([tuple(p - Vector(nr)), tuple(p), tuple(p + Vector(nr))])
            E.ribbons("st_tree", np.array(v), np.array((0.02, 0.10, 0.015)), m["tree2"], r)
            D.tube("st_trunk", [Vector((x_, y_, 0)), Vector((x_ + 0.1, y_, h * 0.4)), Vector((x_, y_, h * 0.75))], 0.16, m["tree2"], r)


# ---------------------------------------------------------------- the clown
FEET = ((-0.115, -0.010, 0.0, 0.0), (0.115, 0.010, 0.0, 0.0))


class Clown(W.Logger):
    """A grown man's height and a bit more. Baggy satin in two colours, a ruff, white gloves, cracked white paint, bells on his shoes."""

    def __init__(self, m, name="cl", k=1.17):
        mm = dict(m, skinm=m["paint"], cla=m["satina"], clb=m["satinb"], none=m["ruff"], hairn=m["rust"], band=m["ruff"], boot=m["shoea"], sole=m["shoeb"], nail=m["glove"])
        super().__init__(mm, name, k, "cla", "clb", "toque", "none", "hairn", 0.0, 3, 40)
        for o in list(self.root.children_recursive) + [x for g in self.leg for e in g for x in fam(e)]:
            if o.type != "EMPTY" and o.name.startswith(("l_", "h_kohl")):
                bpy.data.objects.remove(o)
        self.m, r, hc, hd = m, self.root, self.hc, self.head
        face = self.face = next(o for o in hd.children if o.name.startswith("h_face"))
        self._paint(face)
        for o in self.parts():
            for i, q in enumerate(o.data.materials):
                if q and q.name.startswith("cl_paint") and not o.name.startswith(("h_face", "h_lidm")):
                    o.data.materials[i] = m["white2"]
        lid = D.mat("cl_lid", (0.055, 0.016, 0.085), 0.4)
        for o in hd.children_recursive:
            if o.name.startswith("h_lidm"):
                o.data.materials[0] = lid
        for h in self.hands:
            h.me.materials[0], h.nme.materials[0] = m["glove"], m["glove"]
            h.size = 1.0
        for i, (u, f) in enumerate(self.arms):                  # one sleeve of each colour, and wide ones
            mt = m[("satinb", "satina")[i]]
            for e, tab, L0, L1 in ((u, (0.060, 0.092, 0.100, 0.098, 0.094, 0.092, 0.088), 0.050, 0.300), (f, (0.084, 0.094, 0.098, 0.100, 0.092, 0.072, 0.040), 0.030, 0.225)):
                for o in list(e.children):
                    if o.name.startswith(("h_sleeve", "h_puff", "h_arm")) and not (o.name.startswith("h_arm") and e is f):
                        o.hide_render = o.hide_viewport = True
                rs = []
                for j in range(40):
                    w = float(np.interp(j / 39 * 6, range(7), tab))
                    rs.append([(C(a) * w * (1 + 0.10 * noise.noise((C(a) * 2, S(a) * 2, j * 0.22 + i * 5)) + 0.03 * S(7 * a + j * 0.2)), S(a) * w * (1 + 0.10 * noise.noise((C(a) * 2 + 5, S(a) * 2, j * 0.22))), L0 - L1 * j / 39) for a in [2 * PI * q / 56 for q in range(56)]])
                D.loft("c_sleeve", rs, mt, e, cap=False)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=30, ring_count=20, radius=0.088, location=(0, 0, -self.A))
            o = bpy.context.object
            o.name, o.parent = "c_elbow", u
            o.data.materials.append(mt), o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
            self._frill(f, (0, 0, -0.198), 0.036, 0.098, 13, 0.016, -0.030, seed=i)
        self._suit(m, r), self._legs(m), self._head2(m)

    # the parts ------------------------------------------------
    def _paint(self, face):
        me = face.data
        n = len(me.vertices)
        co = np.empty(3 * n, np.float32)
        (me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get("co", co)
        x, y, z = co.reshape(n, 3).T
        ax = np.abs(x)
        st = lambda d, w=0.030: np.clip(0.5 - d / w, 0, 1)    # noqa: E731
        front = np.clip(-y * 5 + 0.2, 0, 1)
        col = np.tile(np.array((0.80, 0.775, 0.70), np.float32), (n, 1))
        lay = lambda k, c: col.__setitem__(slice(None), col * (1 - k[:, None]) + np.array(c, np.float32) * k[:, None])    # noqa: E731
        lay(0.30 * np.exp(-((ax - 0.56) / 0.17) ** 2 - ((z + 0.20) / 0.15) ** 2) * front, (0.62, 0.12, 0.08))                      # old rouge
        mid = -0.500 + 0.62 * np.clip(ax - 0.10, 0, None) ** 1.7                                                             # the big smile
        th = 0.120 * np.clip(1 - (ax / 0.66) ** 3.2, 0, 1) + 0.022
        end = np.hypot(np.clip(ax - 0.60, 0, None), 0)
        dist = np.hypot(np.abs(z - mid) - th, 0) * np.sign(np.abs(z - mid) - th) + end * 1.4
        lay(st(dist - 0.030) * front, (0.030, 0.008, 0.012)), lay(st(dist) * front, (0.36, 0.018, 0.016))
        for s in (-1, 1):                                       # a tall diamond over each eye
            dx, dz = np.abs(x - s * 0.36), z - 0.10
            q = dx / 0.115 + np.where(dz > 0, dz / 0.44, -dz / 0.33)
            lay(st((q - 1.18) * 0.12) * front, (0.72, 0.42, 0.05)), lay(st((q - 1) * 0.12) * front, (0.075, 0.020, 0.115))
            br = np.abs(z - (0.66 - 2.2 * (x - s * 0.36) ** 2)) - 0.024 * np.clip(1 - (dx / 0.20) ** 2, 0, 1)
            lay(st(br) * (dx < 0.20) * front, (0.020, 0.008, 0.014))
        a = me.color_attributes.new("paint", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([col, np.ones((n, 1), np.float32)], 1).astype(np.float32).ravel())

    def _frill(self, par, at, r0, r1, waves, amp, droop, seed=0, flip=1, name="c_frill"):
        rows, n = [], waves * 14
        for j in range(12):
            u = j / 11
            q = r0 + (r1 - r0) * u
            rows.append([(at[0] + C(a) * q * (1 + 0.05 * u * noise.noise((C(a) * 2, S(a) * 2, seed))), at[1] + S(a) * q, at[2] + droop * u ** 1.6 + amp * u ** 0.8 * S(waves * a + seed) * (1 + 0.25 * noise.noise((C(a) * 3, S(a) * 3, seed + 4)))) for a in [2 * PI * i / n for i in range(n)]])
        o = D.loft(name, rows, self.m["ruff"], par, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0022
        D.tube(name + "e", [Vector(p) for p in rows[-1]] + [Vector(rows[-1][0])], 0.0028, self.m["ruffe"], par)
        return o

    def _pom(self, par, at, r, seed=0, name="c_pom"):
        """A ball of wool ends."""
        q = np.random.default_rng(seed)
        n = 900
        d = q.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        L = r * q.uniform(0.90, 1.08, n)[:, None]
        j = q.normal(size=(n, 3)) * r * 0.09
        P = np.array(at)[None, None] + np.stack([d * L * 0.35, d * L * 0.72 + j * 0.5, d * L + j], 1)
        E.ribbons(name, P, np.array((0.0012, 0.0026, 0.0030)) * r / 0.045, self.m["pom"], par)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r * 0.80, location=at)
        o = bpy.context.object
        o.name, o.parent = name + "c", par
        o.data.materials.append(self.m["pom"])

    def _suit(self, m, r):
        body = [(0.660, 0.150, 0.130, 0.004), (0.664, 0.190, 0.165, 0.004), (0.72, 0.215, 0.186, 0.0), (0.82, 0.232, 0.198, -0.006), (0.93, 0.232, 0.196, -0.010), (1.04, 0.222, 0.180, -0.008), (1.14, 0.216, 0.160, -0.004), (1.21, 0.212, 0.138, 0.0),
                (1.255, 0.190, 0.114, 0.002), (1.285, 0.135, 0.090, 0.004), (1.315, 0.074, 0.068, 0.004), (1.330, 0.060, 0.058, 0.004)]
        self.body = body
        o = W._loft("c_suit", W.fine(body), m["satina"], r, 110, 0.92, 0.075, 9)
        o.data.materials.append(m["satinb"])
        for p in o.data.polygons:
            p.material_index = int(p.center.x > 0)
        fr = lambda z: -float(np.interp(z, [q[0] for q in body], [q[2] - q[3] for q in body]))    # noqa: E731
        D.tube("c_seam", [Vector((0, fr(z) - 0.004, z)) for z in np.linspace(0.70, 1.26, 24)], 0.0035, m["ruffe"], r)
        for k, z in enumerate((0.84, 0.99, 1.13)):
            self._pom(r, (0, fr(z) - 0.034, z), 0.044, 5 + k)
        for k, (q, z, w, a) in enumerate(((0.200, 1.292, 20, 0.022), (0.176, 1.318, 18, 0.020), (0.140, 1.340, 15, 0.016))):
            self._frill(r, (0, 0.002, z), 0.058, q, w, a, -0.030 + 0.006 * k, seed=k, name="c_ruff")

    def _legs(self, m):
        self.bells = []
        for i, (th, sh, ft) in enumerate(self.leg):
            s, mt = (-1, 1)[i], m[("satina", "satinb")[i]]
            W._loft("c_thigh", W.fine([(0.075, 0.085, 0.090, 0), (0.050, 0.120, 0.128, 0), (-0.06, 0.128, 0.136, 0), (-0.20, 0.124, 0.130, 0), (-0.32, 0.118, 0.122, 0), (-0.40, 0.108, 0.112, 0), (-0.43, 0.070, 0.076, 0)]), mt, th, 60, 0.96, 0.09, 3 + i)
            W._loft("c_shin", W.fine([(0.070, 0.060, 0.066, 0), (0.045, 0.104, 0.108, 0), (0.0, 0.117, 0.121, 0), (-0.10, 0.123, 0.128, 0.002), (-0.20, 0.120, 0.126, 0.002), (-0.262, 0.100, 0.106, 0.002), (-0.286, 0.056, 0.060, 0.002), (-0.300, 0.050, 0.054, 0.002)]), mt, sh, 60, 0.96, 0.10, 6 + i)
            self._frill(sh, (0, 0.002, -0.290), 0.046, 0.100, 14, 0.015, -0.016, seed=7 + i)
            W._loft("c_sock", W.fine([(-0.270, 0.040, 0.044, 0.0), (-0.36, 0.042, 0.050, -0.006), (-0.385, 0.030, 0.036, -0.006)]), m["shoeb"], sh, 30, 1.0, 0.0, 0)
            FT = W.FT
            for nm, mat_, grow, z0, tall in (("c_shoe", m["shoea"], 0.0, 0.016, 1.0), ("c_sole", m["black2"], 0.005, 0.0, 0.0)):
                rows = []
                for y, w, h in ((0.078, 0.020, 0.050), (0.066, 0.038, 0.086), (0.020, 0.046, 0.104), (-0.035, 0.048, 0.090), (-0.090, 0.054, 0.070), (-0.150, 0.070, 0.078), (-0.205, 0.080, 0.092), (-0.250, 0.076, 0.092), (-0.285, 0.056, 0.074), (-0.302, 0.028, 0.048), (-0.308, 0.006, 0.030)):
                    hh = h if tall else 0.024
                    rows.append([(C(a) * (w + grow), y * (1.015 if grow else 1), z0 - FT + max(0, S(a) * 0.5 + 0.5) ** 0.55 * hh) for a in [2 * PI * q / 32 for q in range(32)]])
                q = D.loft(nm, rows, mat_, ft)
                q.modifiers.new("s", "SUBSURF").levels = 1
                q.modifiers["s"].render_levels = 1
                if tall:
                    q.data.materials.append(m["shoeb"])
                    for p in q.data.polygons:
                        p.material_index = int(p.center.y < -0.155)
            for j in range(4):
                D.tube("c_lace", [Vector((-0.026, -0.040 - 0.024 * j, 0.106 - 0.006 * j - FT)), Vector((0, -0.044 - 0.024 * j, 0.110 - 0.0065 * j - FT)), Vector((0.026, -0.040 - 0.024 * j, 0.106 - 0.006 * j - FT))], 0.0034, m["ruff"], ft)
            e = H.empty("c_bell", ft, (0, -0.302, 0.062 - FT))
            Hall._ball((0, 0, 0), 0.021, m["bell"], e).name = "c_bellm"
            D.tube("c_bells", [Vector((-0.0185, -0.0106, -0.004)), Vector((0, -0.0222, -0.004)), Vector((0.0185, -0.0106, -0.004))], 0.0016, m["dark"], e)
            self.bells.append(e)

    def _head2(self, m):
        hc, hd = self.hc, self.head
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=28, radius=0.0195, location=hc + Vector((0, -0.1165, -0.0215)))
        o = bpy.context.object
        o.name, o.parent = "c_nose", hd
        o.data.materials.append(m["nose"]), o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        q = np.random.default_rng(8)                            # two bushes of curls over the ears
        for s in (-1, 1):
            L = []
            for _ in range(620):
                a, b = q.uniform(-0.75, 1.25), q.uniform(-0.55, 0.95)
                n = Vector((s * C(a) * C(b), S(a) * C(b), S(b))).normalized()
                p = hc + Vector((s * 0.070, 0.022, 0.020)) + Vector((n.x * 0.012, n.y * 0.060, n.z * 0.052))
                d = (n + Vector(q.normal(size=3)) * 0.28).normalized()
                u, ln, rr, tw, f0 = d.cross(Vector((0.2, 0.5, 0.8))).normalized(), q.uniform(0.045, 0.092), q.uniform(0.0055, 0.0105), q.uniform(2.0, 3.6), q.uniform(0, 6)
                w = d.cross(u)
                L.append(np.array([tuple(p + d * ln * v + (u * C(tw * 2 * PI * v + f0) + w * S(tw * 2 * PI * v + f0)) * rr * min(1, v * 4) - Vector((0, 0, 0.018 * v * v))) for v in [i / 23 for i in range(24)]]))
            E.tubes("c_curl", L, 0.0024, m["rust"], hd, 5)
        e = H.empty("c_hat", hd, hc + Vector((0.030, 0.004, 0.112)))        # a small cone, a little to one side
        e.rotation_euler = (0.10, 0.30, 0)
        n = 48
        rows = [[(C(a) * w, S(a) * w, z) for a in [2 * PI * i / n for i in range(n)]] for z, w in ((-0.006, 0.050), (-0.004, 0.056), (0.05, 0.040), (0.10, 0.0245), (0.150, 0.0085), (0.158, 0.002))]
        o = D.loft("c_cone", rows, m["satinb"], e)
        o.data.materials.append(m["satina"])
        for p in o.data.polygons:
            p.material_index = int((math.atan2(p.center.y, p.center.x) + p.center.z * 14) % (PI / 2) < PI / 4)
        self._frill(e, (0, 0, 0.0), 0.044, 0.074, 13, 0.009, -0.004, seed=2), self._pom(e, (0, 0, 0.166), 0.021, 11)

    # how he stands ---------------------------------------------
    def stand(self, x, y, yaw=0.0, z=0.0, wave=1.0, sway=0.0, turn=0.0, nod=0.0, tilt=0.0, lean=0.0, open_=0.10, feet=FEET, hands=None, **kw):
        """Like something bought at a shop: one hand up to say hello, the other one out at the side. yaw 0 looks to -Y."""
        M = tr((x, y, z)) @ rot(yaw, 4, "Z") @ rot(sway, 4, "Y")
        R3, k = M.to_3x3(), self.k
        if hands is None:
            up = B.grip(M @ Vector((0.365 * k, -0.150 * k, 1.330 * k)), R3 @ Vector((0.16, -0.04, 1.0)), R3 @ Vector((-0.10, -1.0, -0.05)))
            lo = B.grip(M @ Vector((0.300 * k, -0.110 * k, 0.800 * k)), R3 @ Vector((0.22, -0.32, -1.0)), R3 @ Vector((-0.6, -0.7, 0.1)))
            a = [up.lerp(lo, 1 - wave) if wave < 1 else up]
            dn = B.grip(M @ Vector((-0.335 * k, -0.120 * k, 0.840 * k)), R3 @ Vector((-0.34, -0.46, -0.80)), R3 @ Vector((0.30, -0.85, 0.45)))
            hands = (dn, a[0])
        for h in self.hands:
            h.set((open_, open_ * 0.7, open_ * 0.9, open_ * 1.5), 0.0)
        self.pose(M, lean=lean, feet=feet, nod=nod, turn=turn, tilt=tilt, hands=hands, hint=(0.9, 0.35, -0.75), **kw)
        return M

    def only_shoes(self, on):
        """Under the sheet: everything above the shins is left out."""
        if on != getattr(self, "shoes", False):
            self.shoes = on
            for o in [x for e in (self.root, *[x for a in self.arms for x in a], *[g[0] for g in self.leg], *[h.root for h in self.hands]) for x in fam(e)]:
                if o.type != "EMPTY" and not o.name.startswith(self.gone):
                    if on:
                        self.was[o.name] = o.hide_render
                    o.hide_render = on or self.was.get(o.name, False)

    was, gone = {}, ("zzz",)

    def colours(self, second=False):
        """There are two of them."""
        for k, a, b in (("satina", (0.52, 0.300, 0.036), (0.060, 0.240, 0.250)), ("satinb", (0.165, 0.040, 0.210), (0.50, 0.060, 0.040)), ("rust", (0.36, 0.085, 0.018), (0.080, 0.330, 0.270)), ("pom", (0.56, 0.070, 0.026), (0.62, 0.40, 0.05))):
            R.tint(self.m[k], b if second else a, 0.80)


# ---------------------------------------------------------------- the sheet over it
class Sheet:
    """The bed sheet, played back from the cloth baked by sheetbake.py. set(matrix, frame): frame 0 is when it leaves your hands."""

    def __init__(self, m):
        f = np.load(HERE.parents[1] / "assets/horror/clown_sheet.npz")
        self.P = np.cumsum(f["d"].astype(np.int32), 0).transpose(0, 2, 1).astype(np.float32) / 2000
        self.P[..., 2] = np.minimum(self.P[..., 2], 2.440)      # there is a ceiling
        n = self.n = int(f["n"])
        i = np.arange(n * n).reshape(n, n)
        q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        self.o = E.solid("sh_sheet", self.P[0], q.tolist(), m["sheet"], None)
        k = self.o.modifiers.new("s", "SMOOTH")
        k.factor, k.iterations = 0.5, 2
        self.o.modifiers.new("d", "SUBSURF").render_levels = 1
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.0025

    def hide(self):
        self.o.hide_render = self.o.hide_viewport = True

    def set(self, M, fr):
        self.o.hide_render = self.o.hide_viewport = False
        a = max(0.0, min(len(self.P) - 1.001, fr))
        i = int(a)
        self.o.data.vertices.foreach_set("co", (self.P[i] * (1 - (a - i)) + self.P[i + 1] * (a - i)).ravel())
        self.o.data.update()
        self.o.matrix_world = M


# ---------------------------------------------------------------- the children
def children(m):
    """The big brother in blue pyjamas and the little one in a nightgown."""
    m["dress"], m["knit"], m["hair"] = m["dress"], m["knit"], m["hair"]
    a = {k: m[k] for k in m}
    girl = R.Girl(dict(a, skin=m["kid"], linen=m["pillow"]), "kg", False, False, dict(waves=7000), 3, 0.0013)
    girl.wear("waves", False)
    girl.jaw, girl.msm, girl.mop = Q.speech(girl.head, girl.hc)
    Q.curtain(girl.hair["waves"][0], girl.hc)
    boy = R.Girl(dict(a, skin=m["kid"], knit=m["pyj"], dress=m["pyj"], hair=m["hairb"], linen=m["pyj"]), "kb", False, False, dict(bun=300), 5, 0.0013)
    gone = {o.name: o for o in [boy.dress, boy.collar, *boy.cardi, *boy.short, *boy.hair["bun"]] + [o for lg in boy.legs for o in fam(lg) if o.type != "EMPTY"]}
    for o in gone.values():
        bpy.data.objects.remove(o)
    boy.hair, boy.cardi, boy.short = {}, [], []
    boy.jaw, boy.msm, boy.mop = Q.speech(boy.head, boy.hc)
    _pyjamas(boy, m)
    girl.k, girl.big, boy.k, boy.big = 0.62, 1.50, 0.70, 1.46
    for g in (girl, boy):                                       # large eyes, as small children have
        for o in g.head.children_recursive:
            if o.name.startswith(("w_eye", "h_eye")) and o.type == "EMPTY":
                o.scale = (1.22, 1.06, 1.22)
                o.location.y += 0.002
    return girl, boy


def _pyjamas(g, m):
    zs, r = g.zs, g.root
    tab = [(0.0, 0.158, 0.124, 0.002), (0.04, 0.170, 0.136, 0.0), (0.45, 0.164, 0.128, 0.0), (0.72, 0.172, 0.122, 0.0), (0.88, 0.160, 0.104, 0.002), (0.96, 0.110, 0.080, 0.004), (1.0, 0.062, 0.058, 0.004)]
    rows = []
    for j in range(60):
        u = j / 59
        w, d, yc = D.interp(tab, u)
        rows.append([(C(a) * w * (1 + 0.03 * noise.noise((C(a) * 3, S(a) * 3, u * 5))), yc + S(a) * d * (1 + 0.03 * noise.noise((C(a) * 3 + 7, S(a) * 3, u * 5))), 0.72 + (zs + 0.035 - 0.72) * u) for a in [2 * PI * i / 90 for i in range(90)]])
    D.loft("h_pyj", rows, m["pyj"], r)
    for k in range(4):
        z = 0.80 + 0.115 * k
        D.loft("h_pbut", [[(C(a) * q, y, z + S(a) * q) for a in [2 * PI * i / 14 for i in range(14)]] for y, q in ((-0.118, 0.010), (-0.138, 0.010), (-0.140, 0.007))], m["pillow"], r)
    D.loft("h_pcol", [[(C(a) * w, 0.002 + S(a) * d, z) for a in [math.radians(-78 + 336 * i / 60) for i in range(61)]] for w, d, z in ((0.056, 0.054, zs + 0.044), (0.072, 0.066, zs + 0.040), (0.098, 0.082, zs + 0.008))], m["pyj"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    for s, lg in zip((-1, 1), g.legs):
        rs = [[(s * 0.082 + C(a) * w, 0.008 + S(a) * d, z - 0.70) for a in [2 * PI * i / 40 for i in range(40)]] for z, w, d in ((0.060, 0.056, 0.060), (0.075, 0.062, 0.066), (0.30, 0.066, 0.070), (0.52, 0.076, 0.084), (0.68, 0.088, 0.100), (0.76, 0.092, 0.108))]
        D.loft("h_ppant", rs, m["pyj"], lg)
        rw = []
        for y, w, h in ((0.062, 0.014, 0.030), (0.046, 0.030, 0.062), (0.0, 0.034, 0.066), (-0.060, 0.040, 0.046), (-0.115, 0.038, 0.034), (-0.150, 0.026, 0.024), (-0.160, 0.008, 0.012)):
            rw.append([(s * 0.082 + C(a) * w, y, max(0, S(a) * 0.5 + 0.5) ** 0.5 * h - 0.70) for a in [2 * PI * i / 24 for i in range(24)]])
        D.loft("h_foot", rw, m["kid"], lg)
    # short dark hair, combed by a pillow
    hc = g.hc
    q = np.random.default_rng(6)
    P = []
    for _ in range(5200):
        a, b = q.uniform(0, 2 * PI), math.acos(q.uniform(-0.30, 1.0))
        n = np.array((C(a) * S(b), S(a) * S(b), C(b)))
        if n[1] < -0.35 and n[2] < 0.62 + 0.15 * n[0]:
            continue
        p = np.array(hc) + n * (0.0805, 0.098, 0.123) + (0, 0.004, 0.0)
        d = np.array((n[0] * 0.6 + 0.25, n[1] * 0.5 - 0.75 * max(0, n[2]), -0.55 + 0.5 * n[2])) + q.normal(size=3) * 0.22
        d /= np.linalg.norm(d)
        L = q.uniform(0.020, 0.036)
        u = np.linspace(0, 1, 6)[:, None]
        P.append(p + d * L * u + n * 0.012 * np.sin(PI * u))
    E.ribbons("h_short", np.array(P), 0.0013 * (1 - 0.6 * np.linspace(0, 1, 6)), m["hairb"], g.head)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=1, location=hc + Vector((0, 0.010, 0.006)))
    o = bpy.context.object
    o.name, o.scale, o.parent = "h_cap", (0.0805, 0.0925, 0.1215), g.head
    o.data.materials.append(m["hairb"])


def kid_pose(g, M, nod=0.0, head=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None):
    """M without scale."""
    g.head.scale = (g.big * 1.10, g.big * 1.05, g.big * 0.93)
    A, g.A = g.A, g.A * g.k
    K = Matrix.Scale(g.k, 4)
    R.Girl.pose(g, M @ K, nod, head, tilt, hands, hint, step)
    g.A = A
    for h in g.hands:
        h.root.matrix_world = h.root.matrix_world @ K
    for a in g.arms:
        for e in a:
            e.matrix_world = e.matrix_world @ K


def kid_face(g, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
    R.Girl.look(g, yaw, pitch, lids, mouth)
    g.jaw.value = g.mop.value = jaw
    g.msm.value = mouth

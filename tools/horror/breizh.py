"""A Breton village on the last night of the year: granite and slate in frost fog, the Ankou and his cart, a box bed, a tall clock, an old woman
who is not done yet. The lane runs along Y at x = 0, the room stands at x = RX. People face -Y."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import aegean as A
import bengal as B
import birch as BI
import detail as D
import eire as E
import hag as H
import hunan as HU
import rider as R
import timber as W
import umi as U
import village as V

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
RX = 60.0
WL, WR, YB, YF, WH = -1.75, 1.90, 2.30, -2.00, 2.36              # the room: left, right, back (door and clock), front, height
DOOR = (0.86, 0.45, 1.92)                                        # its door in the back wall: middle, half width, height
CLK = (-0.42, 2.02)                                              # the clock: middle, how far its face stands from the wall line
BED = (-0.70, -1.05, 1.05)                                       # the box bed: its front, and both ends
WIN = (0.55, 0.30, 1.02, 1.66)                                   # window in the right wall: middle (y), half width, bottom, top
AIR = 0.052


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


def boxes(name, items, m, par=None):
    """Plain sharp boxes in one mesh: (matrix, (sx, sy, sz))."""
    vs, fs = [], []
    for M, s in items:
        b = len(vs)
        vs += [tuple(M @ Vector((i * s[0] / 2, j * s[1] / 2, k * s[2] / 2))) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        fs += [tuple(b + q for q in f) for f in ((0, 1, 3, 2), (2, 3, 7, 6), (6, 7, 5, 4), (4, 5, 1, 0), (2, 6, 4, 0), (7, 3, 1, 5))]
    return E.solid(name, vs, fs, m, par, False)


def lamp(name, kind, col, e=0.0, size=0.1, glossy=False):
    li = bpy.data.lights.new(name, kind)
    li.color, li.energy = col, e
    if kind == "AREA":
        li.size = size
    else:
        li.shadow_soft_size = size
    o = bpy.data.objects.new(name, li)
    o.visible_camera, o.visible_glossy = False, glossy
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- materials
def blocks(name, a, b, mortar, w=0.42, h=0.20, bump=0.6, flat=False, gap=0.012, rough=0.85):
    """Cut stone in rows, no two the same. flat: a floor, else any upright wall."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rough, 0.25
    tc, sx, ad, cb, no, mx, br, fine, mc, bp, sm = N("TexCoord"), N("SeparateXYZ"), N("Math"), N("CombineXYZ"), N("TexNoise"), N("MixRGB"), N("TexBrick"), N("TexNoise"), N("MixRGB"), N("Bump"), N("Math")
    ln(tc.outputs["Object"], sx.inputs[0])
    if flat:
        ln(sx.outputs["X"], cb.inputs["X"]), ln(sx.outputs["Y"], cb.inputs["Y"])
    else:
        ln(sx.outputs["X"], ad.inputs[0]), ln(sx.outputs["Y"], ad.inputs[1]), ln(ad.outputs[0], cb.inputs["X"]), ln(sx.outputs["Z"], cb.inputs["Y"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.6, 3
    mx.blend_type, mx.inputs["Fac"].default_value = "ADD", 0.055
    ln(cb.outputs[0], no.inputs["Vector"]), ln(cb.outputs[0], mx.inputs["Color1"]), ln(no.outputs["Color"], mx.inputs["Color2"]), ln(mx.outputs[0], br.inputs["Vector"])
    br.inputs["Scale"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Mortar Smooth"].default_value = 1.0, w, h, gap, 0.45
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (*a, 1), (*b, 1), (*mortar, 1)
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 26, 6
    ln(tc.outputs["Object"], fine.inputs["Vector"])
    mc.blend_type, mc.inputs["Fac"].default_value = "OVERLAY", 0.75
    ln(br.outputs["Color"], mc.inputs["Color1"]), ln(fine.outputs["Color"], mc.inputs["Color2"])
    hs = N("HueSaturation")
    hs.inputs["Saturation"].default_value = 0.55
    ln(mc.outputs[0], hs.inputs["Color"]), ln(hs.outputs[0], p.inputs["Base Color"])
    sm.operation = "SUBTRACT"
    ln(fine.outputs["Fac"], sm.inputs[0]), ln(br.outputs["Fac"], sm.inputs[1])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, 0.022
    ln(sm.outputs[0], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


def cobble(name):
    """Round paving stones with frost on them."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.42, 0.5
    tc, vo, rp, no, fr, mx, bp, mp = N("TexCoord"), N("TexVoronoi"), N("ValToRGB"), N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("Bump"), N("Mapping")
    mp.inputs["Scale"].default_value = (1.0, 0.80, 1.0)
    ln(tc.outputs["Object"], mp.inputs["Vector"]), ln(mp.outputs[0], vo.inputs["Vector"]), ln(tc.outputs["Object"], no.inputs["Vector"])
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 8.5
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.02, 0.16, (0.006, 0.007, 0.009, 1), (0.090, 0.092, 0.100, 1)
    ln(vo.outputs["Distance"], rp.inputs[0])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.2, 7
    e = fr.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.46, 0.66, (0, 0, 0, 1), (0.62, 0.62, 0.62, 1)
    ln(no.outputs["Fac"], fr.inputs[0]), ln(fr.outputs[0], mx.inputs["Fac"]), ln(rp.outputs[0], mx.inputs["Color1"])
    mx.inputs["Color2"].default_value = (0.34, 0.39, 0.46, 1)
    ln(mx.outputs[0], p.inputs["Base Color"])
    r2 = N("ValToRGB")
    e = r2.color_ramp.elements
    e[0].position, e[1].position = 0.0, 0.24
    r2.color_ramp.interpolation = "EASE"
    ln(vo.outputs["Distance"], r2.inputs[0]), ln(r2.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.85, 0.030
    ln(bp.outputs[0], p.inputs["Normal"])
    return m


def wax(m, spec=0.45):
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = spec
    return m


def mats():
    m = R.mats({})
    out = lambda q, k=AIR, most=0.985: BI.air(q, k, most)    # noqa: E731
    m["wall"] = out(blocks("z_granite", (0.200, 0.190, 0.178), (0.120, 0.118, 0.120), (0.078, 0.076, 0.074)))
    m["quoin"] = out(D.mat("z_quoin", (0.330, 0.315, 0.290), 0.85, (0.225, 0.215, 0.205), 24, 0.6))
    m["slate"] = out(wax(D.mat("z_slate", (0.060, 0.070, 0.088), 0.38, (0.030, 0.036, 0.048), 5, 0.3)))
    m["lane"] = out(cobble("z_lane"))
    m["paint"] = out(D.mat("z_paint", (0.040, 0.105, 0.115), 0.60, (0.026, 0.070, 0.080), 14, 0.5))
    m["iron"] = BI._metal(D.mat("z_iron", (0.075, 0.074, 0.076), 0.45, (0.030, 0.029, 0.030), 40, 0.5), 0.8)
    m["tin"] = m["iron"]
    m["flame"], _ = V.emit("z_flame", (1.0, 0.56, 0.18), 24)
    m["cartw"] = out(D.mat("z_cartw", (0.120, 0.096, 0.076), 0.85, (0.052, 0.042, 0.035), 11, 0.8))
    m["cloth"] = out(D.mat("z_cloak", (0.026, 0.026, 0.031), 0.95, (0.012, 0.012, 0.016), 22, 0.6))
    m["felt"] = out(D.mat("z_felt", (0.022, 0.021, 0.024), 0.80, (0.011, 0.011, 0.013), 60, 0.3))
    m["velvet"] = out(wax(D.mat("z_velvet", (0.040, 0.030, 0.045), 0.45, (0.022, 0.016, 0.026), 60), 0.5))
    m["buckle"] = out(BI._metal(D.mat("z_buckle", (0.52, 0.47, 0.38), 0.32, (0.30, 0.26, 0.20), 40, 0.2), 0.95))
    m["bone"] = out(D.mat("z_bone", (0.310, 0.280, 0.225), 0.62, (0.180, 0.155, 0.115), 30, 0.35))
    m["dry"] = D.mat("z_dry", (0.360, 0.320, 0.265), 0.60, (0.230, 0.190, 0.150), 60, 0.4)
    m["dryn"] = D.mat("z_dryn", (0.250, 0.210, 0.150), 0.35, (0.160, 0.130, 0.090), 40)
    m["white"] = D.mat("z_white", (0.560, 0.550, 0.520), 0.50, (0.400, 0.390, 0.370), 50)
    m["bark"] = out(D.mat("z_bark", (0.070, 0.066, 0.062), 0.95, (0.030, 0.029, 0.029), 14, 0.9))
    # inside
    m["lime"] = D.mat("z_lime", (0.470, 0.415, 0.330), 0.95, (0.330, 0.285, 0.220), 2.2, 0.25)
    m["slab"] = blocks("z_slab", (0.135, 0.128, 0.120), (0.085, 0.084, 0.088), (0.022, 0.020, 0.019), 0.62, 0.46, 0.5, True, 0.010, 0.48)
    m["beam"] = D.mat("z_beam", (0.075, 0.050, 0.033), 0.80, (0.034, 0.022, 0.015), 9, 0.6)
    m["oak"] = wax(D.mat("z_oak", (0.170, 0.075, 0.030), 0.33, (0.085, 0.034, 0.014), 7, 0.25), 0.55)
    m["oakd"] = wax(D.mat("z_oakd", (0.095, 0.040, 0.018), 0.38, (0.045, 0.018, 0.009), 7, 0.25), 0.5)
    m["brass"] = BI._metal(D.mat("z_brass", (0.72, 0.47, 0.17), 0.24, (0.48, 0.28, 0.09), 30, 0.1), 1.0)
    m["dial"] = wax(D.mat("z_dial", (0.700, 0.650, 0.540), 0.22, (0.600, 0.545, 0.440), 7), 0.5)
    m["ink"] = D.mat("z_ink", (0.012, 0.011, 0.012), 0.5)
    m["cut"] = m["ink"]
    m["quilt"] = quilt()
    m["linen2"] = D.mat("z_linen", (0.620, 0.590, 0.520), 0.92, (0.520, 0.490, 0.420), 34, 0.5)
    m["shawl"] = D.mat("z_shawl", (0.090, 0.135, 0.190), 0.98, (0.050, 0.080, 0.120), 60, 0.9)
    m["red"] = D.mat("z_red", (0.420, 0.030, 0.024), 0.95, (0.260, 0.016, 0.014), 160, 0.8)
    m["mine"] = D.mat("z_mine", (0.480, 0.285, 0.205), 0.50, (0.400, 0.215, 0.150), 60, 0.25)
    m["minen"] = D.mat("z_minen", (0.560, 0.380, 0.300), 0.30)
    m["jersey"] = D.mat("z_jersey", (0.070, 0.088, 0.110), 0.98, (0.036, 0.046, 0.062), 150, 0.8)
    m["wool1"] = D.mat("z_wool1", (0.030, 0.030, 0.038), 0.95, (0.016, 0.016, 0.022), 40, 0.6)
    m["grey"] = D.mat("z_greyh", (0.190, 0.150, 0.110), 0.45, (0.105, 0.080, 0.058), 40)
    return m


def quilt():
    """Patches of ochre, cream and brown wool."""
    m = bpy.data.materials.new("z_quilt")
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.95, 0.1
    uv, vo, rp, no, mx, bp = N("Attribute"), N("TexVoronoi"), N("ValToRGB"), N("TexNoise"), N("MixRGB"), N("Bump")
    uv.attribute_name = "sq"
    vo.distance, vo.inputs["Randomness"].default_value, vo.inputs["Scale"].default_value = "CHEBYCHEV", 0.0, 1.0
    ln(uv.outputs["Vector"], vo.inputs["Vector"])
    wn = N("TexWhiteNoise")
    ln(vo.outputs["Position"], wn.inputs["Vector"]), ln(wn.outputs["Value"], rp.inputs[0])
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    cols = ((0.0, (0.440, 0.260, 0.080)), (0.22, (0.520, 0.440, 0.310)), (0.42, (0.215, 0.105, 0.050)), (0.60, (0.350, 0.300, 0.220)), (0.78, (0.300, 0.150, 0.045)))
    for k, (q, c) in enumerate(cols):
        el = e[k] if k < 2 else e.new(q)
        el.position, el.color = q, (*c, 1)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 140, 3
    tc = N("TexCoord")
    ln(tc.outputs["Object"], no.inputs["Vector"])
    mx.blend_type, mx.inputs["Fac"].default_value = "MULTIPLY", 0.55
    ln(rp.outputs[0], mx.inputs["Color1"]), ln(no.outputs["Fac"], mx.inputs["Color2"]), ln(mx.outputs[0], p.inputs["Base Color"])
    ln(no.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.004
    ln(bp.outputs[0], p.inputs["Normal"])
    return m


# ---------------------------------------------------------------- the village
def slates(name, w, L, m, par, rng, sw=0.21, sh=0.17):
    """One slope of a roof: rows of slates in the plane z = 0, x across, y up the slope."""
    vs, fs = [], []
    for j in range(int(L / sh) + 1):
        y, x = j * sh, -w / 2 - (0.5 * sw if j % 2 else 0)
        while x < w / 2:
            a, b = max(-w / 2, x + 0.004), min(w / 2, x + sw * rng.uniform(0.97, 1.0))
            if b - a > 0.03:
                y0, z0 = y - rng.uniform(0.0, 0.014), 0.026 + rng.uniform(-0.002, 0.006)
                y1 = min(L, y + sh * 1.12)
                n = len(vs)
                vs += [(a, y0, z0), (b, y0, z0 + rng.uniform(-0.003, 0.003)), (b, y1, 0.004), (a, y1, 0.004), (a, y0, z0 - 0.016), (b, y0, z0 - 0.016)]
                fs += [(n, n + 1, n + 2, n + 3), (n + 4, n + 5, n + 1, n)]
            x += sw
    return E.solid(name, vs, fs, m, par, False)


class House:
    """Granite, two chimneys, a slate roof. Its own front looks to -Y at y = 0."""
    W_, D_, HH, RISE = 5.4, 4.4, 2.55, 2.55

    def __init__(self, k, m, M, seed, door=0.9, wins=(-1.35,)):
        rng = random.Random(seed)
        r = self.root = H.empty("z_house")
        r.matrix_world = M
        w, d, h, up = self.W_, self.D_, self.HH, self.RISE
        V.box("z_body", (0, d / 2, h / 2), (w, d, h), m["wall"], 0).parent = r
        v = [(-w / 2, 0, h), (-w / 2, d, h), (-w / 2, d / 2, h + up), (w / 2, 0, h), (w / 2, d, h), (w / 2, d / 2, h + up)]
        E.solid("z_gable", v, [(0, 2, 1), (3, 4, 5)], m["wall"], r, False)
        a, L = math.atan2(up, d / 2), math.hypot(up, d / 2)
        for s in (0, 1):
            e = H.empty("z_slope", r, (0, d * s, h))
            e.rotation_euler = (a, 0, PI * s)
            o = slates("z_slates", w + 0.24, L + 0.20, m["slate"], e, rng)
            o.location.y = -0.20
        V.box("z_ridge", (0, d / 2, h + up + 0.02), (w + 0.24, 0.20, 0.07), m["slate"], 0.02).parent = r
        for s in (-1, 1):
            V.box("z_chim", (s * (w / 2 - 0.32), d / 2, h + up + 0.35), (0.62, 0.86, 1.10), m["wall"], 0.02).parent = r
            V.box("z_chimc", (s * (w / 2 - 0.32), d / 2, h + up + 0.92), (0.76, 1.00, 0.10), m["quoin"], 0.02).parent = r
        q = []

        def frame(x, z0, z1, hw):                               # big dressed stones round an opening
            z, j = z0, 0
            while z < z1 - 0.02:
                t = min(z1 - z, rng.uniform(0.26, 0.36))
                for s in (-1, 1):
                    b = 0.34 if (j + (s > 0)) % 2 else 0.21
                    q.append((tr((x + s * (hw + b / 2), 0.0, z + t / 2)), (b, 0.16, t - 0.012)))
                z, j = z + t, j + 1
            q.append((tr((x, 0.0, z1 + 0.14)), (2 * hw + 0.66, 0.17, 0.27)))
        frame(door, 0, 1.92, 0.46)
        self.door = door
        BI.slabs("z_door", [(tr((door - 0.46 + 0.092 + 0.184 * i, -0.012, 0.96)), (0.178, 0.05, 1.90)) for i in range(5)] + [(tr((door, -0.045, z)), (0.86, 0.03, 0.11)) for z in (0.38, 1.50)], m["paint"], r, 0.002, seed)
        V.box("z_step", (door, -0.24, 0.05), (1.20, 0.42, 0.12), m["quoin"], 0.02).parent = r
        self.gm, self.gb = V.emit(f"z_win{k}", (1.0, 0.56, 0.20), 2.0)
        BI.air(self.gm, AIR * 0.6, 0.97)
        self.li = []
        for x in wins:
            frame(x, 0.92, 1.92, 0.36)
            q.append((tr((x, -0.03, 0.86)), (1.06, 0.24, 0.12)))
            V.box("z_pane", (x, -0.020, 1.42), (0.72, 0.03, 1.00), self.gm, 0).parent = r
            boxes("z_bars", [(tr((x + i * 0.24 - 0.36, -0.045, 1.42)), (0.035 if i in (0, 3) else 0.022, 0.030, 1.00)) for i in (0, 1.5, 3)] + [(tr((x, -0.045, 0.93 + i * 0.327)), (0.72, 0.030, 0.035 if i in (0, 3) else 0.022)) for i in range(4)], m["quoin"], r)
            for s in (-1, 1):                                   # shutters, folded back on the wall
                BI.slabs("z_shut", [(tr((x + s * (0.36 + 0.36 + 0.10 * (i - 1.0) + 0.02), -0.110, 1.42)), (0.096, 0.030, 0.98)) for i in range(3)] + [(tr((x + s * 0.74, -0.132, z)), (0.28, 0.020, 0.07)) for z in (1.12, 1.72)], m["paint"], r, 0.002, seed + 3 + s)
            o = lamp("z_winl", "AREA", (1.0, 0.60, 0.26), 0.0, 0.7)
            o.parent, o.matrix_local = r, tr((x, -0.20, 1.42)) @ rot(-PI / 2 - 0.5, 4, "X")
            self.li.append(o)
        BI.slabs("z_quoins", q, m["quoin"], r, 0.006, seed + 1)
        self.set(1.0)

    def set(self, k):
        self.gb.inputs["Emission Strength"].default_value = 2.0 * k
        for o in self.li:
            o.data.energy = 14 * k


class Lane:
    """Two rows of houses, low walls between them, bare trees, the chapel at the end."""

    def __init__(self, m, rng):
        left = lambda y: tr((-2.35, y, 0)) @ rot(PI / 2, 4, "Z")    # noqa: E731
        right = lambda y: tr((2.35, y, 0)) @ rot(-PI / 2, 4, "Z")    # noqa: E731
        self.h = [House(0, m, left(3.4), 3, 1.1, (-1.2,)), House(1, m, right(7.6), 5, -1.2, (1.0,)), House(2, m, left(11.6), 8, -1.3, (0.9,)), House(3, m, right(16.0), 11, 1.2, (-1.1,)),
                  House(4, m, left(20.2), 14, 1.1, (-1.2,)), House(5, m, right(24.6), 17, -1.2, (1.0,))]
        g = lambda u, v: (-14 + 28 * u, -14 + 74 * v, 0.030 * V.nz(u * 28, v * 74, 0.55) - 0.035 * np.exp(-((np.abs(-14 + 28 * u) - 0.62) / 0.10) ** 2) + 0.05 * np.clip((np.abs(-14 + 28 * u) - 1.8) / 1.0, 0, 1))    # noqa: E731
        self.ground = V.grid("z_ground", 170, 300, g, m["lane"])
        rocks = [D.rock_mesh(random.Random(70 + k), m["quoin"] if k == 1 else m["wall"], 0.80) for k in range(5)]
        for s, spans in ((-1, ((-9.0, 0.6), (6.2, 8.8), (14.4, 17.4), (23.0, 34.0))), (1, ((-9.0, 4.8), (10.4, 13.2), (18.8, 21.8), (27.4, 38.0)))):
            for y0, y1 in spans:
                self._wall(s, y0, y1, rng, rocks)
        T_ = [E.thorn(random.Random(40 + k), m["bark"]) for k in range(2)]
        for k, (x, y, s) in enumerate(((-4.4, 7.4, 1.55), (4.6, 12.0, 1.7), (-4.2, 16.2, 1.6), (4.8, 1.2, 1.5), (-4.8, -4.0, 1.5), (4.5, 20.6, 1.7), (-5.0, 27.0, 1.9), (5.0, 31.0, 1.9))):
            D.put(T_[k % 2], x, y, -0.05, s, 1.7 * k).name = "z_tree"
        # the chapel: a square tower, an openwork spire
        e = self.chapel = H.empty("z_chapel")
        e.matrix_world = tr((0.55, 44.0, 0))
        V.box("z_nave", (0, 5.5, 2.4), (6.4, 9.0, 4.8), m["wall"], 0).parent = e
        E.solid("z_naver", [(-3.3, 1, 4.8), (3.3, 1, 4.8), (0, 1, 8.4), (-3.3, 10, 4.8), (3.3, 10, 4.8), (0, 10, 8.4)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], m["slate"], e, False)
        V.box("z_tower", (0, 0, 4.4), (2.7, 2.7, 8.8), m["wall"], 0.03).parent = e
        for x in (-0.95, 0.95):
            for y in (-0.95, 0.95):
                V.box("z_belf", (x, y, 9.7), (0.42, 0.42, 2.0), m["quoin"], 0.02).parent = e
        V.box("z_belt", (0, 0, 10.8), (2.7, 2.7, 0.30), m["quoin"], 0.03).parent = e
        D.loft("z_spire", [[(C(a) * q, S(a) * q, z) for a in [PI / 8 + 2 * PI * i / 8 for i in range(8)]] for z, q in ((10.9, 1.15), (19.0, 0.05), (19.3, 0.01))], m["wall"], e)
        for x in (-1.15, 1.15):
            for y in (-1.15, 1.15):
                D.loft("z_pinn", [[(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / 6 for i in range(6)]] for z, q in ((10.9, 0.24), (13.0, 0.01))], m["quoin"], e)
        self.bm, self.bb = V.emit("z_bellm", (1.0, 0.58, 0.24), 0.0)
        BI.air(self.bm, AIR * 0.45, 0.95)
        V.box("z_belll", (0, 1.1, 9.7), (1.5, 0.05, 1.8), self.bm, 0).parent = e
        self.bell = H.empty("z_bell", e, (0, 0.2, 10.45))
        D.loft("z_bellb", [[(C(a) * q, S(a) * q, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, q in ((-0.95, 0.50), (-0.93, 0.52), (-0.80, 0.44), (-0.50, 0.33), (-0.22, 0.28), (-0.10, 0.20), (-0.04, 0.02))], m["slate"], self.bell)
        D.tube("z_clap", [Vector((0, 0, -0.3)), Vector((0, 0, -1.08))], 0.05, m["slate"], self.bell)

    def _wall(self, s, y0, y1, rng, rocks):
        z = 0.03
        while z < 0.95:
            hh, y = rng.uniform(0.10, 0.16), y0 + rng.uniform(0, 0.15)
            while y < y1:
                wd = rng.choice((0.18, 0.25, 0.34, 0.42)) * rng.uniform(0.85, 1.2)
                o = D.put(rng.choice(rocks), s * (2.42 + rng.uniform(-0.03, 0.03)), y + wd / 2, z + rng.uniform(-0.01, 0.01), (wd * 0.54, 0.22, hh * 0.95), PI / 2 + rng.uniform(-0.09, 0.09))
                o.name = "z_wallst"
                y += wd
            z += hh * 1.55


# ---------------------------------------------------------------- the cart
class Cart:
    """Two wheels, a box of old boards, two shafts he holds. It follows him: same frame, he stands at the origin."""
    AX, RW = 2.05, 0.58

    def __init__(self, m):
        r = self.root = H.empty("cart")
        w = m["cartw"]
        rg = random.Random(6)
        it = []
        for i in range(5):                                      # the floor
            it.append((tr((-0.38 + 0.19 * i, 2.10, 0.76)) @ rot(rg.uniform(-0.01, 0.01), 4, "Z"), (0.18, 1.70, 0.035)))
        for s in (-1, 1):
            for j, z in enumerate((0.86, 1.02)):
                it.append((tr((s * 0.485, 2.10, z)) @ rot(rg.uniform(-0.02, 0.02), 4, "X"), (0.030, 1.72, 0.135)))
            for y in (1.32, 2.10, 2.88):
                it.append((tr((s * 0.515, y, 0.92)), (0.045, 0.060, 0.46)))
            it.append((tr((s * 0.44, 1.46, 0.715)) , (0.075, 3.10, 0.075)))
        for y in (1.26, 2.95):
            for z in (0.86, 1.02):
                it.append((tr((0, y, z)), (0.98, 0.030, 0.135)))
        it.append((tr((0, self.AX, 0.62)), (0.90, 0.11, 0.11)))
        BI.slabs("cart_box", it, w, r, 0.006, 3)
        for s in (-1, 1):                                       # the shafts taper to round handles
            P = D.bez([Vector((s * 0.44, 1.20, 0.72)), Vector((s * 0.42, 0.60, 0.78)), Vector((s * 0.345, 0.25, 0.93)), Vector((s * 0.335, -0.42, 0.96))], 30)
            rows = []
            for j, p in enumerate(P):
                u = j / 30
                q = 0.034 - 0.013 * min(1, u * 1.5)
                if j == 30:
                    q *= 0.6
                t = (P[min(30, j + 1)] - P[max(0, j - 1)]).normalized()
                x = t.cross(Vector((0, 0, 1))).normalized()
                z = x.cross(t)
                rows.append([tuple(p + x * C(a) * q * (1 + 0.05 * noise.noise((C(a) * 2, u * 9, s))) + z * S(a) * q) for a in [2 * PI * i / 18 for i in range(18)]])
            D.loft("cart_shaft", rows, w, r)
        self.wheels = []
        for s in (-1, 1):
            e = H.empty("cart_wheel", r, (s * 0.615, self.AX, self.RW))
            R_, n = self.RW, 72
            for nm, q0, q1, wd, mt in (("cart_rim", R_ - 0.085, R_ - 0.012, 0.062, w), ("cart_tyre", R_ - 0.012, R_, 0.066, m["iron"])):
                D.loft(nm, [[(x, C(2 * PI * i / n) * q, S(2 * PI * i / n) * q) for i in range(n)] for x, q in ((-wd / 2, q0), (-wd / 2, q1), (wd / 2, q1), (wd / 2, q0), (-wd / 2, q0))], mt, e, cap=False)
            D.loft("cart_hub", [[(x, C(a) * q, S(a) * q) for a in [2 * PI * i / 24 for i in range(24)]] for x, q in ((-0.10, 0.045), (-0.085, 0.066), (-0.04, 0.085), (0.04, 0.085), (0.095, 0.062), (0.115, 0.040))], w, e)
            it = []
            for i in range(10):
                M = rot(2 * PI * (i + 0.5) / 10, 4, "X")
                it.append((M @ tr((0, 0, (0.07 + R_ - 0.08) / 2)), (0.034, 0.046, R_ - 0.13)))
            BI.slabs("cart_spoke", it, w, e, 0.003, 9 + s)
            self.wheels.append(e)
        D.tube("cart_axle", [Vector((-0.74, self.AX, self.RW)), Vector((0.74, self.AX, self.RW))], 0.022, m["iron"], r)
        self.straw = E.ribbons("cart_straw", self._straw(), np.full(4, 0.003), D.mat("z_straw", (0.330, 0.240, 0.110), 0.9, (0.220, 0.155, 0.070), 30), r)
        BI.air(self.straw.data.materials[0], AIR, 0.985)

    def _straw(self):
        r = np.random.default_rng(4)
        n = 3800
        p = np.stack([r.uniform(-0.45, 0.45, n), r.uniform(1.30, 2.92, n), 0.79 + 0.07 * r.random(n)], 1)
        a, L = r.uniform(0, 2 * PI, n), r.uniform(0.05, 0.13, n)
        d = np.stack([np.cos(a), np.sin(a), r.normal(0, 0.28, n)], 1) * L[:, None]
        p[:, 0] = np.clip(p[:, 0], -0.44 + np.abs(d[:, 0]), 0.44 - np.abs(d[:, 0]))
        p[:, 1] = np.clip(p[:, 1], 1.31 + np.abs(d[:, 1]), 2.90 - np.abs(d[:, 1]))
        u = np.linspace(-0.9, 0.9, 4)[None, :, None]
        return p[:, None] + d[:, None] * u

    def set(self, M=None, gone=0.0):
        self.root.matrix_world = FAR if M is None else M
        for e in self.wheels:
            e.rotation_euler.x = gone / self.RW


# ---------------------------------------------------------------- the hat, and who wears it
def hat(name, m, par=None):
    """The wide Breton hat: a low round crown, a broad brim turned up a little, a velvet band with a buckle and two long ends behind. Origin: the middle of the brim."""
    e = H.empty(name, par)
    n = 96
    rows = []
    for q, z in ((0.098, 0.004), (0.16, 0.000), (0.225, 0.004), (0.262, 0.016), (0.276, 0.030), (0.279, 0.034), (0.275, 0.036), (0.258, 0.024), (0.222, 0.012), (0.16, 0.009), (0.112, 0.016)):
        rows.append([(C(a) * q * 0.97, S(a) * q * 1.03, z + 0.022 * max(0, q - 0.12) / 0.15 * C(2 * a) + 0.006 * noise.noise((C(a) * 2, S(a) * 2, 3))) for a in [2 * PI * i / n for i in range(n)]])
    D.loft("hat_brim", rows, m["felt"], e, cap=False)
    rows = []
    for z, q in ((0.004, 0.114), (0.030, 0.113), (0.070, 0.109), (0.092, 0.103), (0.107, 0.088), (0.114, 0.060), (0.112, 0.025), (0.111, 0.003)):
        rows.append([(C(a) * q * 0.95, S(a) * q * 1.12, z + 0.003 * noise.noise((C(a) * 2, S(a) * 2, z * 20))) for a in [2 * PI * i / n for i in range(n)]])
    D.loft("hat_crown", rows, m["felt"], e)
    D.loft("hat_band", [[(C(a) * q * 0.95, S(a) * q * 1.12, z) for a in [2 * PI * i / n for i in range(n)]] for z, q in ((0.012, 0.114), (0.013, 0.1185), (0.060, 0.1155), (0.061, 0.110))], m["velvet"], e, cap=False)
    a = math.radians(-128)
    M = tr((C(a) * 0.1135, S(a) * 0.1335, 0.037)) @ rot(a + PI / 2, 4, "Z")
    boxes("hat_buckle", [(M @ tr((0, 0, z)), (0.050, 0.006, 0.006)) for z in (-0.021, 0.021)] + [(M @ tr((x, 0, 0)), (0.006, 0.006, 0.048)) for x in (-0.022, 0.0, 0.022)], m["buckle"], e)
    for s in (-1, 1):                                           # the two ribbons
        P = D.bez([Vector((s * 0.018, 0.128, 0.036)), Vector((s * 0.030, 0.23, 0.052)), Vector((s * 0.045, 0.330, 0.02)), Vector((s * 0.060, 0.335, -0.16)), Vector((s * 0.085, 0.300, -0.33))], 26)
        rows = [[tuple(p + Vector((q * 0.021, 0.004 * S(j * 0.7 + q), 0))) for q in (-1, -0.5, 0, 0.5, 1)] for j, p in enumerate(P)]
        D.loft("hat_tail", rows, m["velvet"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0016
    return e


def bell(name, m, par, r0, r1, L, seed=0.0, z0=0.03):
    """A wide sleeve that hangs from the origin down -Z."""
    rows = []
    for j in range(26):
        u = j / 25
        q = r0 + (r1 - r0) * u ** 1.4
        rows.append([(C(a) * q * (1 + 0.10 * u * S(5 * a + 3 * u + seed) + 0.05 * noise.noise((C(a) * 2, S(a) * 2, u * 4 + seed))), S(a) * q * (1 + 0.10 * u * S(5 * a + 3 * u + seed)), z0 - (L + z0) * u) for a in [2 * PI * i / 48 for i in range(48)]])
    o = D.loft(name, rows, m, par, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    return o


class Ankou:
    """Very tall, very thin: a long black cloak to the ground, white hair, the hat. pose(matrix, ..., hands=[right, left])."""
    ZS, AL = 1.66, 0.345

    def __init__(self, m):
        r = self.root = H.empty("ankou")
        rows, prof = [], [(0.012, 0.400, 0.360, 0.05, 0.030), (0.10, 0.375, 0.330, 0.045, 0.030), (0.45, 0.310, 0.255, 0.025, 0.026), (0.95, 0.245, 0.185, 0.010, 0.018), (1.30, 0.225, 0.155, 0.004, 0.012), (1.52, 0.222, 0.135, 0.0, 0.007), (1.63, 0.196, 0.112, 0.0, 0.004), (1.70, 0.120, 0.085, 0.004, 0.002), (1.755, 0.066, 0.064, 0.006, 0.0), (1.80, 0.058, 0.060, 0.004, 0.0)]
        for j in range(80):
            z = 0.012 + (1.80 - 0.012) * j / 79
            w, d, yc, fo = D.interp(prof, z)
            row = []
            for i in range(150):
                a = 2 * PI * i / 150
                f = fo * (S(a * 11 + 2.2 * noise.noise((C(a), S(a), z * 0.9))) + 1.1 * noise.noise((C(a) * 3, S(a) * 3, z * 1.4)))
                row.append((C(a) * (w + f), yc + S(a) * (d + f), z + (0.030 * noise.noise((C(a) * 5, S(a) * 5, 1)) + 0.02 if j == 0 else 0)))
            rows.append(row)
        D.loft("ak_cloak", rows, m["cloth"], r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        rows = []                                               # a short cape over the shoulders
        for j in range(22):
            u = j / 21
            w, d = 0.088 + 0.190 * u ** 0.62, 0.082 + 0.108 * u ** 0.62
            rows.append([(C(a) * w * (1 + 0.05 * u * S(9 * a + 2 * u)), 0.006 + S(a) * d * (1 + 0.05 * u * S(9 * a + 2 * u)), 1.782 - 0.30 * u ** 1.25 - 0.10 * u * u) for a in [2 * PI * i / 110 for i in range(110)]])
        D.loft("ak_cape", rows, m["cloth"], r, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        h = self.head = H.empty("ak_head", r, (0, -0.030, 1.90))
        _, _, me = BI.load("skull")
        me.materials.append(m["bone"])
        o = self.skull = bpy.data.objects.new("ak_skull", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.scale = h, (1.08, 1.08, 1.12)
        V.box("ak_dark", (0, 0.004, -0.005), (0.085, 0.085, 0.09), m["ink"], 0.03).parent = h
        g = np.random.default_rng(3)                            # long white hair, from under the hat
        n = 5200
        a = g.uniform(-0.62, PI + 0.62, n)
        P0 = np.stack([np.cos(a) * 0.076, 0.012 + np.sin(a) * 0.098, g.uniform(0.020, 0.075, n)], 1)
        out = np.stack([np.cos(a), np.sin(a) * 0.9, 0 * a], 1)
        L = g.uniform(0.26, 0.52, n)
        u = np.linspace(0, 1, 12)[None, :, None]
        way = np.stack([0.10 * np.cos(a) + g.normal(0, 0.03, n), 0.05 + 0.06 * np.sin(a) + g.normal(0, 0.03, n), -np.ones(n)], 1)
        P = P0[:, None] + way[:, None] * L[:, None, None] * u + out[:, None] * 0.035 * np.sin(PI * np.clip(u * 1.1, 0, 1)) + 0.010 * np.sin(u * 9 + a[:, None, None] * 7) * out[:, None] * u
        self.hair = E.ribbons("ak_hair", P, 0.0013 * (1 - 0.7 * np.linspace(0, 1, 12)), m["white"], h)
        self.hat = hat("ak_hat", m, h)
        self.hat.location = (0, 0.004, 0.066)
        self.arms, self.hands = [], []
        for k, s in enumerate((-1, 1)):
            up, fo = H.empty("ak_up"), H.empty("ak_fo")
            bell("ak_slu", m["cloth"], up, 0.060, 0.062, self.AL + 0.02, k)
            bell("ak_slf", m["cloth"], fo, 0.056, 0.098, self.AL - 0.055, k + 4)
            hd = B.Hand("ak_hand", m["dry"], m["dryn"], s=-s, size=1.06, long=1.22, thin=0.70, knob=0.34, arm=0.12)
            self.arms.append((up, fo)), self.hands.append(hd)
        self.hide()

    def hide(self):
        for e in (self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands]):
            e.matrix_world = FAR

    def pose(self, M, nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), curl=(0.9, 0.9), hint=(0.8, 0.45, -0.35), hat_=True, bare=False):
        self.root.matrix_world = M
        self.head.rotation_euler = (nod, tilt, turn)
        R3 = M.to_3x3().normalized()
        for o in fam(self.hat):
            o.hide_render = o.hide_viewport = not hat_
        for i, (u, f) in enumerate(self.arms):
            sd = (-1, 1)[i]
            sh = M @ Vector((sd * 0.185, -0.005, self.ZS - 0.035))
            hm = hands[i]
            w = hm.translation.copy() if hm else sh + R3 @ Vector((sd * 0.07, -0.05, -(2 * self.AL - 0.05)))
            v = w - sh
            L = min(v.length, 2 * self.AL - 0.004)
            v = v.normalized()
            w = sh + v * L
            q = R3 @ Vector((sd * hint[0], hint[1], hint[2]))
            hp = q - v * q.dot(v)
            el = sh + v * L / 2 + hp.normalized() * math.sqrt(max(1e-6, self.AL ** 2 - L * L / 4))
            u.matrix_world, f.matrix_world = H.Arm._frame(sh, el - sh, hp), H.Arm._frame(el, w - el, hp)
            h = self.hands[i]
            if hm:
                hm = hm.copy()
                hm.translation = w
                h.set((curl[i],) * 4, 0.8 * curl[i])
                h.place(hm)
            else:
                h.set((0.30, 0.34, 0.38, 0.42), 0.15)
                h.place(B.grip(w, w - el, R3 @ Vector((-sd, 0.15, 0))))


# ---------------------------------------------------------------- the grandmother
class Gran:
    """The sculpted old woman: white bonnet with a frill, blue shawl, nightgown, red knitted wristlets."""

    def __init__(self, sc, m):
        y = self.y = A.yiayia(sc)
        ch = {"a_scarf": m["linen2"], "a_shawl": m["shawl"], "a_dress": m["linen2"]}
        for o in list(bpy.data.objects):
            if o.name.startswith(("y_", "g_")) and o.type in ("MESH", "CURVE") and o.data.materials:
                k = ch.get(o.data.materials[0].name.split(".")[0])
                if k:
                    o.data.materials[0] = k
        for o in [o for o in bpy.data.objects if o.name.startswith("y_wimple")]:
            o.data.materials[0] = m["linen2"]
        self.lap = y.lap + y.kneel
        sf = next(o for o in y.head.children if o.name.startswith("y_scarfm"))
        P = np.array([tuple(v.co) for v in sf.data.vertices]).reshape(60, 110, 3)
        ed = [P[i, 0] for i in range(59, 16, -1)] + [P[i, 109] for i in range(17, 60)]
        ed = np.array(ed)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ed, axis=0), axis=1))])
        n = 520
        q = np.linspace(0, s[-1], n)
        ln = np.stack([np.interp(q, s, ed[:, k]) for k in range(3)], 1)
        c = np.array(y.hc) + (0, -0.05, 0.0)
        out = ln - c
        out[:, 1] = 0
        out /= np.linalg.norm(out, axis=1)[:, None]
        rows = []
        for j in range(7):                                      # the frill
            u = j / 6
            w = np.sin(q * 2 * PI / 0.026) * 0.0085 * u
            rows.append(ln + out * (0.030 * u + 0.004)[None] if False else ln + out * (0.030 * u) + np.array((0, -1.0, 0)) * (0.010 * u + w)[:, None] + np.array((0, 0, 0.0)) )
        o = D.loft("y_frill", [[tuple(p) for p in r] for r in rows], m["linen2"], y.head, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.0012
        self.wrist = []
        for a in y.arms:
            rows = []
            for j in range(26):
                u = j / 25
                r_ = 0.0275 + 0.003 * S(PI * u) - 0.002 * u + 0.0012 * S(u * 60)
                rows.append([(C(t) * r_ * (1 + 0.03 * S(18 * t)), S(t) * r_ * 0.92 * (1 + 0.03 * S(18 * t)), -0.165 - 0.150 * u) for t in [2 * PI * i / 72 for i in range(72)]])
            o = D.loft("y_wrist", rows, m["red"], a.f, cap=False)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.0035
            self.wrist.append(o)
        self.hands = [B.Hand("gr_hand", y.skinm, m["minen"], s=-s, size=0.90, long=1.04, thin=0.80, knob=0.30, arm=0.12) for s in (-1, 1)]
        for a in y.arms:                                        # the hands of the old model are not used
            for o in fam(a.h):
                if o.type in ("MESH", "CURVE"):
                    o.hide_render = o.hide_viewport = True
        for a in y.arms:                                        # a nightgown is hemmed, not torn
            for o in fam(a.u):
                if o.name.startswith("g_sleeve"):
                    v = o.data.vertices
                    k = len(v) // 20
                    zz = np.array([q.co.z for q in v]).reshape(20, k)
                    a0, a1 = zz[16].mean(), zz[-1].mean()
                    for j in range(17, 20):
                        for i in range(k):
                            v[j * k + i].co.z = a0 + (a1 - a0) * (j - 16) / 3
        for a in y.arms:                                        # the sleeve bends with the elbow and is gathered at the wrist
            for o in fam(a.u):
                if o.name.startswith("g_sleeve"):
                    v = o.data.vertices
                    lo = min(q.co.z for q in v)
                    for q in v:
                        q.co.z = 0.03 + (q.co.z - 0.03) * (H.A + 0.020) / (0.03 - lo)
                        w = min(1.0, max(0.0, (-q.co.z - (H.A - 0.075)) / 0.065))
                        f_ = 1 - 0.30 * w * w * (3 - 2 * w)             # tucked into the elbow
                        q.co.x, q.co.y = q.co.x * f_, q.co.y * f_
            rows = []
            for j in range(34):
                u = j / 33
                r_ = float(np.interp(u, (0, 0.10, 0.35, 0.75, 0.90, 1.0), (0.040, 0.0585, 0.0600, 0.0560, 0.0420, 0.0300)))
                z = 0.046 - 0.232 * u
                rows.append([(C(t) * r_ * f, S(t) * r_ * f, z + 0.004 * S(3 * t + 5 * u)) for t, f in ((t, 1 + 0.035 * S(6 * t + 5 * u) * min(1, 4 * (1 - u) + 0.3) + 0.05 * noise.noise((C(t) * 1.6, S(t) * 1.6, u * 7 + a.s))) for t in [2 * PI * i / 72 for i in range(72)])])
            bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=0.0595, location=(0, 0, 0))
            o = bpy.context.object
            o.name, o.parent = "y_elbow", a.f
            o.data.materials.append(m["linen2"])
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
            D.loft("y_fsleeve", rows, m["linen2"], a.f).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        self.hat = hat("gr_hat", m)
        self.cape = H.empty("gr_cape")
        rows = []
        for j in range(60):                                     # the same cloak on somebody half his size: it lies in a ring on the floor
            u = j / 59
            z = 1.04 * (1 - u / 0.80) if u < 0.80 else 0.0
            w = float(np.interp(u, (0, 0.05, 0.14, 0.30, 0.60, 0.80, 0.90, 1.0), (0.115, 0.250, 0.385, 0.430, 0.445, 0.480, 0.600, 0.680)))
            d = float(np.interp(u, (0, 0.05, 0.14, 0.30, 0.60, 0.80, 0.90, 1.0), (0.105, 0.180, 0.275, 0.335, 0.370, 0.410, 0.530, 0.610)))
            z += (0.030 + 0.045 * S(PI * min(1, (u - 0.80) / 0.20))) if u >= 0.80 else 0.030 * (u / 0.80)
            op = math.radians(np.interp(u, (0, 0.10, 0.30, 1.0), (30, 25, 0.6, 0.6)))
            row = []
            for i in range(161):
                a = -PI / 2 + op + (2 * PI - 2 * op) * i / 160
                f = 1 + min(1, u * 2) * (0.050 * S(a * 10 + 2 * noise.noise((C(a), S(a), 2))) + 0.07 * noise.noise((C(a) * 2.6, S(a) * 2.6, u * 3)))
                row.append((C(a) * w * f, S(a) * d * f + 0.02, z + (0.030 * noise.noise((C(a) * 5, S(a) * 5, u * 8)) if u > 0.8 else 0)))
            rows.append(row)
        D.loft("gr_cloak", rows, m["cloth"], self.cape, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.007
        self.hide()

    def hide(self):
        self.y.pose(), self.dress(False)
        for h in self.hands:
            h.place()

    def dress(self, on, M=None, H_=None):
        self.cape.matrix_world = M if on and M is not None else FAR
        self.hat.matrix_world = H_ if on and H_ is not None else FAR

    def pose(self, *a, bare=False, curl=((0.30, 0.34, 0.38, 0.42),) * 2, thumb=(0.2, 0.2), **k):
        for o in self.lap:
            o.hide_render = o.hide_viewport = True
        k.setdefault("s", 0.80)
        self.y.pose(*a, **k)
        for a_ in self.y.arms if bare else ():                 # both arms under the cloak
            a_.reach(Vector((0, -500, -80)), Vector((0, -500, -80.5)), Vector((0, 1, 0)))
        for i, h in enumerate(self.hands):
            h.set(curl[i], thumb[i])
            h.place(B.grip(self.y.arms[i].h.matrix_world.translation, k["fingers"][i], k["palms"][i]))

    def headm(self):
        return self.y.root.matrix_world @ tr(self.y.nk) @ self.y.head.rotation_euler.to_matrix().to_4x4() @ tr(self.y.hc)


def mother(m):
    """Black wool, a small white Breton cap over her bun, an apron."""
    mm = dict(m, dress=m["wool1"], knit=m["wool1"], hair=m["grey"], linen=m["linen2"])
    g = R.Girl(mm, "mo", False, False, dict(bun=1), 4)
    g.wear("bun", True)
    hc, hd = g.hc, g.head
    rows = []
    for j in range(18):                                         # the cap: a low band of starched linen that stands up behind the forehead
        u = j / 17
        q = (1 - max(0, (u - 0.60) / 0.40) ** 2.2 * 0.97) ** 0.5
        rows.append([tuple(hc + Vector((C(a) * (0.0905 + 0.004 * u) * q, 0.030 + S(a) * (0.098 + 0.004 * u) * q, 0.062 + 0.118 * u - 0.075 * (S(a) * 0.5 + 0.5) * (1 - 0.35 * u)))) for a in [2 * PI * i / 80 for i in range(80)]])
    D.loft("mo_cap", rows, m["linen2"], hd)
    for s in (-1, 1):                                           # two strings
        P = D.bez([hc + Vector((s * 0.090, 0.020, 0.010)), hc + Vector((s * 0.092, 0.010, -0.06)), hc + Vector((s * 0.080, 0.000, -0.14)), hc + Vector((s * 0.085, -0.055, -0.24))], 16)
        D.loft("mo_string", [[tuple(p + Vector((0.002 * q, q * 0.012, 0))) for q in (-1, 0, 1)] for p in P], m["linen2"], hd, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0012
    rows = []                                                   # the apron
    for j in range(30):
        u = j / 29
        w, d = 0.150 + 0.115 * u, 0.142 + 0.115 * u
        rows.append([(C(a) * w * (1 + 0.03 * u * S(a * 15)), S(a) * d * (1 + 0.03 * u * S(a * 15)) - 0.006, 0.955 - 0.46 * u) for a in [math.radians(-152 + 124 * i / 50) for i in range(51)]])
    D.loft("mo_apron", rows, m["linen2"], g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
    return g


# ---------------------------------------------------------------- the clock
class Clock:
    """A tall case clock. The middle of its foot is at the origin, it looks to -Y."""
    ZD, RD = 1.80, 0.155

    def __init__(self, m, par):
        r = self.root = H.empty("z_clock", par)
        o, od = m["oak"], m["oakd"]
        bx = lambda n, c, s, mt, b=0.008: setattr(V.box(n, c, s, mt, b), "parent", r)    # noqa: E731
        bx("ck_foot", (0, 0, 0.14), (0.46, 0.30, 0.28), o), bx("ck_foot2", (0, 0, 0.295), (0.42, 0.27, 0.04), od)
        it = [(tr((s * 0.165, 0, 0.93)), (0.040, 0.24, 1.26)) for s in (-1, 1)] + [(tr((0, 0.10, 0.93)), (0.33, 0.03, 1.26)), (tr((0, -0.10, 0.40)), (0.30, 0.035, 0.20)), (tr((0, -0.10, 1.50)), (0.30, 0.035, 0.14))]
        BI.slabs("ck_case", it, o, r, 0.001, 1)
        bx("ck_neck", (0, 0, 1.575), (0.44, 0.29, 0.045), od)
        ring = lambda q, y, n=72, z=self.ZD: [(C(2 * PI * i / n) * q, y, z + S(2 * PI * i / n) * q) for i in range(n)]    # noqa: E731
        bx("ck_head", (0, 0.030, self.ZD), (0.42, 0.18, 0.42), o)
        bx("ck_mask", (0, -0.075, self.ZD), (0.42, 0.045, 0.42), o, 0.01)
        rows = []
        for j in range(13):                                     # the bonnet
            x = -0.26 + 0.52 * j / 12
            z = 2.010 + 0.105 * C(PI * (x / 0.52)) ** 1.0
            rows.append([(x, y, z + dz) for y, dz in ((-0.135, 0), (-0.150, 0.022), (-0.140, 0.045), (0.12, 0.045), (0.12, 0.0))])
        D.loft("ck_top", rows, od, r)
        D.loft("ck_dial", [ring(self.RD, -0.100), ring(self.RD, -0.104), ring(0.004, -0.104)], m["dial"], r)
        D.loft("ck_bezel", [ring(self.RD + 0.026, -0.097), ring(self.RD + 0.022, -0.112), ring(self.RD + 0.010, -0.116), ring(self.RD - 0.002, -0.106)], m["brass"], r, cap=False)
        c = (0, 0, self.ZD)
        it, ch = [], dict(I=((0, 0.0, 0.0),), V=((-0.0060, 0.20, 0.0), (0.0060, -0.20, 0.0)), X=((0, 0.36, 0.0), (0, -0.36, 0.0)))
        wd = dict(I=0.0105, V=0.0220, X=0.0210)
        for k, t in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
            M = tr(c) @ rot(2 * PI * k / 12, 4, "Y") @ tr((0, -0.1050, 0.1195))
            x = -sum(wd[q] for q in t) / 2
            for q in t:
                for dx, a, _ in ch[q]:
                    it.append((M @ tr((x + wd[q] / 2 + dx, 0, 0)) @ rot(a, 4, "Y"), (0.0056 if a <= 0 else 0.0026, 0.0012, 0.034)))
                x += wd[q]
        for k in range(60):
            M = tr(c) @ rot(2 * PI * k / 60, 4, "Y") @ tr((0, -0.1050, 0.1460))
            it.append((M, (0.0036 if k % 5 == 0 else 0.0014, 0.0012, 0.0085)))
        boxes("ck_num", it, m["ink"], r)
        self.hh, self.mh = H.empty("ck_h", r, (0, -0.110, self.ZD)), H.empty("ck_m", r, (0, -0.114, self.ZD))
        E.solid("ck_hour", [(-0.0045, 0, -0.016), (0.0045, 0, -0.016), (0.0050, 0, 0.050), (0.0125, 0, 0.066), (0, 0, 0.092), (-0.0125, 0, 0.066), (-0.0050, 0, 0.050)], [(0, 1, 2, 3, 4, 5, 6)], m["ink"], self.hh, False).modifiers.new("t", "SOLIDIFY").thickness = 0.002
        E.solid("ck_min", [(-0.0036, 0, -0.024), (0.0036, 0, -0.024), (0.0034, 0, 0.090), (0.0085, 0, 0.106), (0, 0, 0.138), (-0.0085, 0, 0.106), (-0.0034, 0, 0.090)], [(0, 1, 2, 3, 4, 5, 6)], m["ink"], self.mh, False).modifiers.new("t", "SOLIDIFY").thickness = 0.002
        D.loft("ck_pin", [[(C(a) * q, y, self.ZD + S(a) * q) for a in [2 * PI * i / 20 for i in range(20)]] for y, q in ((-0.108, 0.008), (-0.121, 0.0075), (-0.123, 0.004))], m["brass"], r)
        p = self.pend = H.empty("ck_pend", r, (0, -0.030, 1.46))
        V.box("ck_rod", (0, 0, -0.33), (0.010, 0.004, 0.70), m["brass"], 0.001).parent = p
        D.loft("ck_bob", [[(C(a) * q, y, -0.72 + S(a) * q) for a in [2 * PI * i / 48 for i in range(48)]] for y, q in ((0.008, 0.050), (0.0, 0.074), (-0.010, 0.066), (-0.016, 0.040), (-0.018, 0.002))], m["brass"], p)
        bx("ck_back", (0, 0.082, 0.95), (0.30, 0.01, 1.1), m["ink"], 0)

    def set(self, minutes, t, go=True):
        """minutes: from midnight (-10 is ten to twelve)."""
        self.mh.rotation_euler.y = 2 * PI * minutes / 60
        self.hh.rotation_euler.y = 2 * PI * minutes / 720
        self.pend.rotation_euler.y = 0.085 * S(PI * t) if go else 0.0


# ---------------------------------------------------------------- the room
class Room:
    def __init__(self, m, rng):
        r = self.root = H.empty("z_room", None, (RX, 0, 0))
        dx, dw, dh = DOOR
        back = E.wall("rm_back", WL - 0.1, WR + 0.1, WH, [(dx - dw, dx + dw, 0.0, dh)], m["lime"], r, 0.018, 3.0, 0.07, 0.42)
        back.matrix_local = tr((0, YB, 0))
        side = E.wall("rm_side", -YB - 0.1, -YF + 0.1, WH, [(-WIN[0] - WIN[1], -WIN[0] + WIN[1], WIN[2], WIN[3])], m["lime"], r, 0.018, 9.0, 0.07, 0.36)
        side.matrix_local = tr((WR, 0, 0)) @ rot(-PI / 2, 4, "Z")
        E.wall("rm_front", -WR - 0.1, -WL + 0.1, WH, [], m["lime"], r, 0.018, 5.0, 0.12).matrix_local = tr((0, YF, 0)) @ rot(PI, 4, "Z")
        E.wall("rm_left", YF - 0.1, YB + 0.1, WH, [], m["lime"], r, 0.018, 6.0, 0.12).matrix_local = tr((WL, 0, 0)) @ rot(PI / 2, 4, "Z")
        # the thickness of the walls, so no light comes round them
        V.box("rm_blk", ((WL + dx - dw) / 2 - 0.33, YB + 0.27, WH / 2), (dx - dw - WL + 0.54, 0.26, WH + 0.2), m["ink"], 0).parent = r
        V.box("rm_blk", ((dx + dw + WR) / 2 + 0.33, YB + 0.27, WH / 2), (WR - dx - dw + 0.54, 0.26, WH + 0.2), m["ink"], 0).parent = r
        V.box("rm_blk", (dx, YB + 0.27, (dh + WH) / 2 + 0.08), (2 * dw + 0.2, 0.26, WH - dh + 0.04), m["ink"], 0).parent = r
        for y0, y1, z0, z1 in ((YF - 0.2, WIN[0] - WIN[1] - 0.05, 0, WH), (WIN[0] + WIN[1] + 0.05, YB + 0.1, 0, WH), (WIN[0] - WIN[1] - 0.05, WIN[0] + WIN[1] + 0.05, 0, WIN[2] - 0.05), (WIN[0] - WIN[1] - 0.05, WIN[0] + WIN[1] + 0.05, WIN[3] + 0.05, WH)):
            V.box("rm_blk", (WR + 0.24, (y0 + y1) / 2, (z0 + z1) / 2), (0.26, y1 - y0, z1 - z0 + (0.2 if z1 == WH else 0)), m["ink"], 0).parent = r
        g = V.grid("rm_floor", 4, 4, lambda u, v: (WL - 0.2 + (WR - WL + 0.4) * u, YF - 0.2 + (YB - YF + 0.62) * v, 0 * u), m["slab"])
        g.parent = r
        BI.slabs("rm_boards", [(tr((WL + 0.10 + 0.2 * k, 0.1, WH + 0.035)), (0.195, YB - YF + 0.6, 0.03)) for k in range(20)], m["beam"], r, 0.003, 4)
        for y in (-1.45, -0.35, 0.75, 1.85):
            V.box("rm_beam", (0.05, y, WH - 0.055), (WR - WL + 0.3, 0.17, 0.19), m["beam"], 0.015).parent = r
        self.clock = Clock(m, r)
        self.clock.root.location = (CLK[0], CLK[1] + 0.09, 0)
        # window: a small cross of wood, four frosted panes
        fr = D.mat("z_sash", (0.050, 0.110, 0.118), 0.55, (0.030, 0.072, 0.080), 14, 0.4)
        wy, hw, z0, z1 = WIN
        it = [(tr((WR + 0.22, wy + s * hw, (z0 + z1) / 2)), (0.05, 0.05, z1 - z0)) for s in (-1, 0, 1)] + [(tr((WR + 0.22, wy, z)), (0.05, 2 * hw, 0.05)) for z in (z0 + 0.02, (z0 + z1) / 2, z1 - 0.02)]
        BI.slabs("rm_sash", it, fr, r, 0.001, 3)
        V.box("rm_sill", (WR + 0.10, wy, z0 - 0.012), (0.34, 2 * hw + 0.12, 0.04), m["oak"], 0.01).parent = r
        q = V.grid("rm_pane", 60, 60, lambda u, v: (WR + 0.235 + 0 * u, wy - hw + 2 * hw * u, z0 + (z1 - z0) * v), frost(wy, hw, z0, z1))
        q.parent, q.visible_shadow = r, False
        for s in (-1, 1):                                       # small checked curtains, tied back
            rows = []
            for j in range(26):
                u = j / 25
                wd = 0.150 - 0.085 * S(PI * min(1, u * 0.80)) ** 2
                rows.append([(WR - 0.030 - 0.016 * S(q_ * 16 + s), wy + s * (hw + 0.05 - 2 * wd * q_ * 1.0), z1 + 0.09 - 0.74 * u) for q_ in [i / 36 for i in range(37)]])
            D.loft("rm_curt", rows, m["linen2"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.002
        D.tube("rm_rod", [Vector((WR - 0.03, wy - hw - 0.12, z1 + 0.092)), Vector((WR - 0.03, wy + hw + 0.12, z1 + 0.092))], 0.007, m["iron"], r)
        # the door: opens into the room, hinged on the right
        e = self.d = H.empty("rm_door", r, (dx + dw - 0.02, YB + 0.10, 0))
        BI.slabs("rm_doorb", [(tr((-0.02 - 0.172 * (i + 0.5), 0, dh / 2 + 0.025)), (0.168, 0.042, dh - 0.072)) for i in range(5)] + [(tr((-0.44, -0.034, z)), (0.80, 0.028, 0.115)) for z in (0.36, 1.50)] , fr, e, 0.002, 6)
        lx = -2 * dw + 0.13
        boxes("rm_latchp", [(tr((lx, -0.026, 1.02)), (0.045, 0.010, 0.17)), (tr((lx, -0.060, 1.00)), (0.014, 0.060, 0.10))], m["iron"], e)
        self.bar = H.empty("rm_bar", e, (lx + 0.14, -0.038, 1.07))
        boxes("rm_barm", [(tr((-0.13, 0, 0)), (0.30, 0.012, 0.026))], m["iron"], self.bar)
        BI.slabs("rm_frame", [(tr((dx + s * (dw + 0.005), YB + 0.115, dh / 2)), (0.06, 0.09, dh)) for s in (-1, 1)] + [(tr((dx, YB + 0.115, dh - 0.01)), (2 * dw + 0.06, 0.09, 0.06))], m["oakd"], r, 0.002, 2)
        self._bed(m, r, rng)
        # what is behind the door
        o = V.grid("rm_yard", 60, 60, lambda u, v: (-9 + 18 * u, YB + 0.42 + 16 * v, 0.02 * V.nz(u * 18, v * 16, 0.6) - 0.02), m["lane"])
        o.parent = r
        # table by the bed with the candle
        T_ = self.tab = (-0.36, -0.98)
        ring = lambda z, q, n=40: [(T_[0] + C(2 * PI * i / n) * q, T_[1] + S(2 * PI * i / n) * q, z) for i in range(n)]    # noqa: E731
        D.loft("rm_table", [ring(z, q) for z, q in ((0.0, 0.13), (0.03, 0.125), (0.05, 0.05), (0.40, 0.028), (0.70, 0.040), (0.845, 0.045), (0.850, 0.205), (0.862, 0.215), (0.878, 0.215), (0.884, 0.205))], m["oak"], r)
        self.can, self.flamec, self.cl = E.candle(RX + T_[0], T_[1], 0.884, m)
        self.fire = lamp("rm_fire", "AREA", (1.0, 0.50, 0.20), 0, 0.8)
        self.fire.matrix_world = tr((RX + 1.45, -1.70, 0.55)) @ Vector((-0.75, 0.80, 0.25)).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def _bed(self, m, r, rng):
        xf, y0, y1 = BED
        o, od = m["oak"], m["oakd"]
        top, z0, z1 = 2.06, 0.80, 1.74                           # the opening
        ya, yb = -0.90, 0.60
        it = [(tr((xf, (y0 + y1) / 2, z0 / 2)), (0.05, y1 - y0, z0)), (tr((xf, (y0 + y1) / 2, (z1 + top) / 2)), (0.05, y1 - y0, top - z1)), (tr((xf, (y0 + ya) / 2, (z0 + z1) / 2)), (0.05, ya - y0, z1 - z0)), (tr((xf, (yb + y1) / 2, (z0 + z1) / 2)), (0.05, y1 - yb, z1 - z0))]
        BI.slabs("bd_front", it, o, r, 0.001, 2)
        BI.slabs("bd_ends", [(tr(((xf + WL) / 2, y, top / 2)), (xf - WL, 0.045, top)) for y in (y0 + 0.02, y1 - 0.02)] + [(tr((WL + 0.05, 0, top / 2)), (0.03, y1 - y0, top)), (tr(((xf + WL) / 2, 0, top)), (xf - WL + 0.12, y1 - y0 + 0.10, 0.05))], od, r, 0.001, 3)
        V.box("bd_cornice", (xf + 0.035, 0, top + 0.02), (0.13, y1 - y0 + 0.14, 0.075), od, 0.02).parent = r
        for z in (z0 - 0.005, z1 + 0.005):
            V.box("bd_rail", (xf + 0.034, 0, z), (0.035, y1 - y0, 0.050), od, 0.010).parent = r
        # rows of turned spindles in round openings, the way these beds are carved
        sp, rim, back = [], [], []

        def wheel(y, z, q, n=12):
            back.append((y, z, q))
            rim.append([Vector((xf + 0.036, y + C(a) * q, z + S(a) * q)) for a in [2 * PI * i / 48 for i in range(49)]])
            rim.append([Vector((xf + 0.040, y + C(a) * q * 0.30, z + S(a) * q * 0.30)) for a in [2 * PI * i / 30 for i in range(31)]])
            for i in range(n):
                a = 2 * PI * (i + 0.5) / n
                sp.append((Vector((xf + 0.038, y + C(a) * q * 0.32, z + S(a) * q * 0.32)), Vector((xf + 0.038, y + C(a) * q * 0.97, z + S(a) * q * 0.97))))
        for y in (-0.72, -0.24, 0.24, 0.72):
            wheel(y, (z1 + top) / 2 + 0.005, 0.112, 10)
        wheel(0.83, 1.46, 0.165, 14), wheel(0.83, 1.08, 0.165, 14)
        for y in (-0.70, 0.0, 0.70):
            V.box("bd_panel", (xf + 0.030, y, 0.60), (0.022, 0.58, 0.22), od, 0.008).parent = r
        E.tubes("bd_rims", [[tuple(p) for p in q] for q in rim], 0.0095, o, r, 8)
        rows = []
        vs, fs = [], []
        for a, b in sp:
            d = b - a
            u = d.normalized()
            x = Vector((1, 0, 0))
            y = u.cross(x)
            k = len(vs)
            for j in range(9):
                w = j / 8
                q = 0.0050 + 0.0042 * abs(S(PI * 2 * w)) ** 1.5
                p = a + d * w
                vs += [tuple(p + (x * C(t) + y * S(t)) * q) for t in [2 * PI * i / 8 for i in range(8)]]
            fs += [(k + j * 8 + i, k + j * 8 + (i + 1) % 8, k + (j + 1) * 8 + (i + 1) % 8, k + (j + 1) * 8 + i) for j in range(8) for i in range(8)]
        E.solid("bd_spind", vs, fs, m["brass"] if False else o, r)
        for y, z, q in back:
            D.loft("bd_disc", [[(xf + 0.0265, y + C(a) * w, z + S(a) * w) for a in [2 * PI * i / 40 for i in range(40)]] for w in (q, 0.002)], m["ink"], r, cap=False)
        na = []
        for z in (z0 - 0.005, z1 + 0.005):                      # brass nails
            na += [(xf + 0.053, y, z) for y in np.arange(-1.0, 1.01, 0.05)]
        me = bpy.data.meshes.new("bd_nail")
        import bmesh
        bm = bmesh.new()
        for p in na:
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.0085, matrix=tr(p) @ Matrix.Diagonal((0.55, 1, 1, 1)))
        bm.to_mesh(me), bm.free()
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(m["brass"])
        ob = bpy.data.objects.new("bd_nail", me)
        ob.parent = r
        bpy.context.scene.collection.objects.link(ob)
        # the chest in front of it, which is the step up
        V.box("bd_chest", (xf + 0.24, 0.08, 0.215), (0.36, 1.50, 0.43), o, 0.012).parent = r
        V.box("bd_chestl", (xf + 0.24, 0.08, 0.445), (0.41, 1.56, 0.035), od, 0.010).parent = r
        # straw mattress, pillows, the quilt
        mx = (xf + WL) / 2 - 0.0
        self.mx = mx
        V.box("bd_matt", (mx, 0, 0.66), (xf - WL - 0.10, y1 - y0 - 0.10, 0.22), m["linen2"], 0.06).parent = r

        def pillow(at, sx, sy, sz, M):
            rows = []
            for j in range(30):
                v = -1 + 2 * j / 29
                row = []
                for i in range(60):
                    a = 2 * PI * i / 60
                    e_ = (1 - abs(v) ** 3.2) ** 0.5 if abs(v) < 1 else 0.0
                    ca, sa = (math.copysign(abs(q) ** 0.75, q) for q in (C(a), S(a)))
                    row.append(tuple(tr(at) @ M @ Vector((v * sx, ca * sy * (0.90 + 0.10 * e_), sa * sz * max(0.04, e_) * (1 + 0.10 * noise.noise((v * 3, ca * 2, sa * 2)))))))
                rows.append(row)
            return D.loft("bd_pillow", rows, m["linen2"], r)
        pillow((mx, -0.80, 0.93), 0.42, 0.26, 0.13, rot(1.05, 4, "X"))
        pillow((mx, -0.83, 1.16), 0.38, 0.24, 0.12, rot(1.15, 4, "X"))
        self.quilts = []
        for full in (True, False):
            def f(u, v, full=full):
                x, y = -0.47 + 0.94 * u, (-0.42 if full else -0.55) + (1.40 if full else 1.53) * v
                z = 0.800 + 0.010 * np.sin(y * 9 + x * 4) + 0.012 * V.nz(x * 3, y * 3, 1.3)
                if full:
                    z = z + 0.245 * np.exp(-np.abs(x / 0.25) ** 3.0) * np.exp(-np.clip(y + 0.12, 0, 9) / 0.36) + 0.110 * (np.exp(-((np.abs(x) - 0.10) / 0.085) ** 2)) * np.clip((0.90 - y) / 0.12, 0, 1)
                    z = z + 0.008 * np.sin(x * 24 + 5 * y) * np.exp(-np.abs(y + 0.2) / 0.3)
                edge = np.clip((np.abs(x) - 0.42) / 0.05, 0, 1)
                return mx + x, y, z - 0.09 * edge ** 2
            o_ = V.grid("bd_quilt", 110, 160, f, m["quilt"])
            o_.parent = r
            o_.modifiers.new("t", "SOLIDIFY").thickness = 0.016
            at = o_.data.attributes.new("sq", "FLOAT_VECTOR", "POINT")
            u, v = np.meshgrid(np.linspace(0, 1, 110), np.linspace(0, 1, 160))
            at.data.foreach_set("vector", np.stack([u.ravel() * 7, v.ravel() * 10, 0 * u.ravel()], 1).astype(np.float32).ravel())
            self.quilts.append(o_)

    def set(self, t, minutes=-10, candle=1.0, fire=1.0, full=True, door=0.0, latch=0.0, go=True):
        self.clock.set(minutes, t, go)
        self.d.rotation_euler.z = math.radians(door)
        self.bar.rotation_euler.y = 0.16 * latch
        for o, k in zip(self.quilts, (True, False)):
            o.hide_render = o.hide_viewport = k != full
        f = 1 + 0.06 * S(t * 13) * S(t * 4.7) + 0.05 * S(t * 21 + 1)
        self.cl.data.energy = 13 * f * candle
        self.cl.data.color = (1.0, 0.66, 0.34)
        self.flamec.scale = (1, 1, 1)
        self.flamec.hide_render = candle < 0.02
        self.fire.data.color = (1.0, 0.64, 0.34)
        self.fire.data.energy = 60 * fire * (1 + 0.09 * S(t * 11.0) + 0.06 * S(t * 17.3 + 1))


def frost(wy, hw, z0, z1):
    """Glass with frost flowers growing in from the edges."""
    m = bpy.data.materials.new("z_frost")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, sx, vo, no, tp, tl, mx, ou, rp, gl, m2 = N("TexCoord"), N("SeparateXYZ"), N("TexVoronoi"), N("TexNoise"), N("BsdfTransparent"), N("BsdfTranslucent"), N("MixShader"), N("OutputMaterial"), N("ValToRGB"), N("BsdfGlossy"), N("MixShader")
    ln(tc.outputs["Object"], sx.inputs[0])

    def dist(sock, c, h):
        a, b, d = N("Math"), N("Math"), N("Math")
        a.operation, b.operation, d.operation = "SUBTRACT", "ABSOLUTE", "DIVIDE"
        a.inputs[1].default_value, d.inputs[1].default_value = c, h
        ln(sock, a.inputs[0]), ln(a.outputs[0], b.inputs[0]), ln(b.outputs[0], d.inputs[0])
        return d.outputs[0]
    # each half pane: how close to its own edge
    y, z = dist(sx.outputs["Y"], wy, hw), dist(sx.outputs["Z"], (z0 + z1) / 2, (z1 - z0) / 2)
    f = []
    for q in (y, z):
        a, b, c = N("Math"), N("Math"), N("Math")
        a.operation, b.operation, c.operation = "SUBTRACT", "ABSOLUTE", "MULTIPLY"
        a.inputs[1].default_value, c.inputs[1].default_value = 0.5, 2.0
        ln(q, a.inputs[0]), ln(a.outputs[0], b.inputs[0]), ln(b.outputs[0], c.inputs[0])
        f.append(c.outputs[0])
    mxm, ad = N("Math"), N("Math")
    mxm.operation, ad.operation = "MAXIMUM", "ADD"
    ln(f[0], mxm.inputs[0]), ln(f[1], mxm.inputs[1])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 11, 8, 1.6
    vo.inputs["Scale"].default_value = 26
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Color"], vo.inputs["Vector"])
    k = N("Math")
    k.operation, k.inputs[1].default_value = "MULTIPLY", 0.95
    ln(no.outputs["Fac"], k.inputs[0]), ln(mxm.outputs[0], ad.inputs[0]), ln(k.outputs[0], ad.inputs[1]), ln(ad.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.92, 1.32 if False else 1.0, (0.06, 0.06, 0.06, 1), (0.86, 0.86, 0.86, 1)
    tl.inputs["Color"].default_value = (0.66, 0.76, 0.86, 1)
    gl.inputs["Roughness"].default_value = 0.12
    m2.inputs["Fac"].default_value = 0.05
    ln(tp.outputs[0], mx.inputs[1]), ln(tl.outputs[0], mx.inputs[2]), ln(rp.outputs[0], mx.inputs["Fac"]), ln(mx.outputs[0], m2.inputs[1]), ln(gl.outputs[0], m2.inputs[2]), ln(m2.outputs[0], ou.inputs["Surface"])
    return m


# ---------------------------------------------------------------- the little lights he collects
class Souls:
    def __init__(self, n):
        self.s = []
        for k in range(n):
            mt, b = V.emit(f"so_m{k}", (0.80, 0.92, 1.0), 14.0)
            o = A.ball("so_ball", (0, 0, 0), (0.011, 0.011, 0.016), mt, None, 16)
            o.visible_shadow = False
            li = lamp(f"so_l{k}", "POINT", (0.70, 0.86, 1.0), 0, 0.03)
            self.s.append((o, HU.halo(f"so_h{k}", (0.60, 0.82, 1.0)), li))

    def set(self, k, at, cam, on=1.0, e=1.6, r=0.17):
        o, h, li = self.s[k]
        if at is None or on < 0.01:
            o.matrix_world, li.matrix_world, li.data.energy = FAR, FAR, 0
            h((0, 0, -400), cam, 1, 0)
            return
        at = Vector(at)
        o.matrix_world, li.matrix_world, li.data.energy = tr(at) @ Matrix.Scale(max(0.05, on), 4), tr(at), e * on
        h(at + (Vector(cam) - at).normalized() * 0.03, cam, r, 0.75 * on)

"""EP58: a village in Galicia, wet slate and moss. Somebody walks through it every night with a cross in his hand and does not know it.
My bedroom at x = 0, the bakery at KX, my hall at HX (the front door in the plane y = 0, I look along +Y), the hall of somebody far away at YX, a neighbour's door at GX, the lane at LX.
Warm is only wax and what burns on it. The dead are ordinary people in Sunday coats; only standing water shows them."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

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
import kidul as KI
import myrka as MY
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
KX, HX, YX, GX, LX = 40.0, 80.0, 120.0, 160.0, 240.0
FONTS = Path(__file__).resolve().parents[2] / "assets/fonts"
INTER, PEN = str(FONTS / "Inter-Black.otf"), str(FONTS / "NothingYouCouldDo.ttf")
DH = 2.02                                                       # how high a front door is


# ---------------------------------------------------------------- materials
def waxmat(name, a, b, z0, z1, k):
    """Wax: it lets a little light through under the flame (between z0 and z1 of the object)."""
    m = Q.gloss(D.mat(name, a, 0.42, b, 60, 0.12), 0.40, 0.5)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    if k:
        tc, sx, mr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(tc.outputs["Object"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = z0, z1, k
        p.inputs["Emission Color"].default_value = (1.0, 0.46, 0.13, 1)
        nt.links.new(mr.outputs["Result"], p.inputs["Emission Strength"])
    return m


def flamemat(name="w_flame", k=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    tc, sx, rp, em, ou = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    mr = N("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.004, 0.044
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.10, 0.16, 0.42, 1), 1.0, (1.0, 0.60, 0.18, 1)
    for q, c in ((0.18, (0.62, 0.24, 0.10, 1)), (0.45, (1.0, 0.66, 0.26, 1)), (0.75, (1.0, 0.70, 0.30, 1))):
        e.new(q).color = c
    nt.links.new(tc.outputs["Object"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs["Color"]), nt.links.new(em.outputs[0], ou.inputs["Surface"])
    em.inputs["Strength"].default_value = k
    return m


def standing(name="w_pool"):
    """Rain water that stands in the lane. Returns (material, W of the ripples)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = (0.46, 0.50, 0.50, 1), 0.012, 0.92
    p.inputs["IOR"].default_value, p.inputs["Specular IOR Level"].default_value = 1.45, 0.9
    tc, no, bp = (nt.nodes.new("ShaderNode" + q) for q in ("TexCoord", "TexNoise", "Bump"))
    no.noise_dimensions = "4D"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.6, 2
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.035, 0.05
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], bp.inputs["Height"]), nt.links.new(bp.outputs[0], p.inputs["Normal"])
    return m, no.inputs["W"]


def stripes(name, a, b, n=150.0, axis="X", rough=0.92):
    """Striped cotton: the stripes run round the figure or along the sleeve (a wave of the angle, "A", or of one axis)."""
    m = D.mat(name, a, rough, tuple(0.88 * q for q in a), 420, 0.15)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    N = lambda q: nt.nodes.new("ShaderNode" + q)                # noqa: E731
    tc, sx, si, mu, gt, mx = N("TexCoord"), N("SeparateXYZ"), N("Math"), N("Math"), N("MapRange"), N("Mix")
    nt.links.new(tc.outputs["Object"], sx.inputs[0])
    if axis == "A":
        at = N("Math")
        at.operation = "ARCTAN2"
        nt.links.new(sx.outputs["X"], at.inputs[0]), nt.links.new(sx.outputs["Y"], at.inputs[1]), nt.links.new(at.outputs[0], mu.inputs[0])
    else:
        nt.links.new(sx.outputs[axis], mu.inputs[0])
    mu.operation, mu.inputs[1].default_value, si.operation = "MULTIPLY", n, "SINE"
    nt.links.new(mu.outputs[0], si.inputs[0]), nt.links.new(si.outputs[0], gt.inputs["Value"])
    gt.inputs["From Min"].default_value, gt.inputs["From Max"].default_value = 0.30, 0.55
    mx.data_type = "RGBA"
    nt.links.new(gt.outputs["Result"], mx.inputs["Factor"]), nt.links.new(src, mx.inputs[6])
    mx.inputs[7].default_value = (*b, 1)
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    return m


def mats():
    m = MY.mats()
    n, g = D.mat, Q.gloss
    air = lambda q, k=0.055, most=0.96: BI.air(q, k, most)      # noqa: E731
    wd = lambda nm, a, b, al, bu=0.5: U._wood(nm, a, b, al, 1.0, bu)    # noqa: E731
    pale = lambda nm, k=1.0: RU.skin(nm, (0.600 * k, 0.505 * k, 0.450 * k), (0.540 * k, 0.440 * k, 0.390 * k), (0.470, 0.300, 0.270), (0.240, 0.190, 0.200))    # noqa: E731
    m.update(
        pale=pale("w_pale", 0.74), pales=n("w_pales", (0.610, 0.490, 0.420), 0.50, (0.545, 0.425, 0.360), 60, 0.22), palen=n("w_palen", (0.620, 0.520, 0.480), 0.32), hands_=n("w_hands", (0.560, 0.365, 0.265), 0.50, (0.490, 0.300, 0.210), 60, 0.22),
        handn=n("w_handn", (0.620, 0.440, 0.370), 0.32), eyeb=n("w_eyeb", (0.105, 0.090, 0.060), 0.12, (0.060, 0.050, 0.034), 400), hairx=n("w_hair", (0.050, 0.036, 0.026), 0.55, (0.026, 0.019, 0.014), 60),
        pyj=stripes("w_pyj", (0.330, 0.375, 0.420), (0.140, 0.175, 0.225), 26.0, "A"), pyjs=stripes("w_pyjs", (0.330, 0.375, 0.420), (0.140, 0.175, 0.225), 13.0, "A"),
        loden=n("w_loden", (0.040, 0.052, 0.046), 0.95, (0.026, 0.035, 0.031), 420, 0.22), button=n("w_button", (0.030, 0.024, 0.020), 0.4), gum=g(n("w_gum", (0.026, 0.046, 0.034), 0.3, (0.020, 0.036, 0.027), 6, 0.05), 0.24, 0.6),
        gums=n("w_gums", (0.085, 0.078, 0.062), 0.7, (0.060, 0.055, 0.045), 30, 0.2), mud=n("w_mud", (0.060, 0.046, 0.032), 0.45, (0.036, 0.028, 0.020), 18, 0.6),
        wax=waxmat("w_wax", (0.750, 0.545, 0.285), (0.680, 0.475, 0.230), 0, 1, 0), waxc=waxmat("w_waxc", (0.740, 0.540, 0.280), (0.670, 0.470, 0.220), 0.110, 0.172, 1.5), wick=n("w_wick", (0.012, 0.010, 0.009), 0.9),
        crossz=wd("w_crossz", (0.085, 0.052, 0.030), (0.040, 0.024, 0.014), "z"), crossx=wd("w_crossx", (0.085, 0.052, 0.030), (0.040, 0.024, 0.014), "x"), cup=BI._metal(n("w_cup", (0.090, 0.085, 0.080), 0.5, (0.040, 0.036, 0.034), 40, 0.4), 0.85),
        lime_=n("w_lime", (0.420, 0.435, 0.420), 0.95, (0.340, 0.355, 0.340), 3, 0.25), limed=n("w_limed", (0.135, 0.165, 0.160), 0.8, (0.110, 0.138, 0.134), 5, 0.15), ceil_=n("w_ceil", (0.300, 0.310, 0.300), 0.95),
        beamy=wd("w_beamy", (0.085, 0.066, 0.050), (0.042, 0.033, 0.026), "y"), beamx=wd("w_beamx", (0.085, 0.066, 0.050), (0.042, 0.033, 0.026), "x"), beamz=wd("w_beamz", (0.085, 0.066, 0.050), (0.042, 0.033, 0.026), "z"),
        boardy=wd("w_boardy", (0.135, 0.110, 0.088), (0.075, 0.060, 0.048), "y", 0.35), topx=wd("w_topx", (0.190, 0.150, 0.115), (0.110, 0.086, 0.066), "x", 0.25),
        doorz=wd("w_doorz", (0.052, 0.088, 0.074), (0.030, 0.054, 0.046), "z", 0.45), linen_=n("w_linen", (0.520, 0.550, 0.560), 0.95, (0.450, 0.480, 0.495), 520, 0.15), blanket=n("w_blanket", (0.120, 0.160, 0.158), 1.0, (0.085, 0.118, 0.118), 260, 0.55),
        band_=n("w_band", (0.340, 0.370, 0.365), 1.0, (0.270, 0.300, 0.296), 260, 0.5), shade=n("w_shade", (0.480, 0.500, 0.480), 0.9), china=g(n("w_china", (0.520, 0.560, 0.570), 0.3, (0.48, 0.52, 0.53), 4), 0.25, 0.6),
        crust=n("w_crust", (0.250, 0.150, 0.080), 0.85, (0.130, 0.072, 0.036), 14, 0.8), flour=n("w_flour", (0.560, 0.530, 0.470), 1.0, (0.460, 0.425, 0.360), 26, 0.6), white_=n("w_white", (0.560, 0.580, 0.580), 0.92, (0.500, 0.520, 0.525), 480, 0.15),
        coin=BI._metal(n("w_coin", (0.420, 0.400, 0.350), 0.35, (0.300, 0.280, 0.240), 60, 0.2), 0.95), coind=BI._metal(n("w_coind", (0.300, 0.210, 0.140), 0.40, (0.220, 0.150, 0.100), 60, 0.2), 0.95),
        phoneb=g(n("w_phoneb", (0.012, 0.012, 0.014), 0.2), 0.16, 0.6), inkb=n("w_inkb", (0.016, 0.022, 0.060), 0.6), spoon=n("w_spoon", (0.330, 0.255, 0.175), 0.6, (0.240, 0.180, 0.120), 30, 0.2), penb=g(n("w_penb", (0.020, 0.030, 0.080), 0.2), 0.18, 0.6), pend_=n("w_pend", (0.42, 0.43, 0.43), 0.4),
        granite=air(BZ.blocks("w_granite", (0.200, 0.205, 0.200), (0.125, 0.135, 0.132), (0.060, 0.072, 0.062))), wall=air(BZ.blocks("w_wall", (0.200, 0.205, 0.200), (0.125, 0.135, 0.132), (0.060, 0.072, 0.062))),
        quoin=air(n("w_quoin", (0.270, 0.278, 0.268), 0.9, (0.180, 0.192, 0.182), 18, 0.6)), slate=air(g(n("w_slate", (0.056, 0.066, 0.074), 0.38, (0.030, 0.037, 0.043), 5, 0.3), 0.36, 0.5)), paint=air(n("w_paint", (0.050, 0.088, 0.076), 0.6, (0.030, 0.056, 0.048), 14, 0.5)),
        rubble=air(n("w_rubble", (0.150, 0.158, 0.152), 0.95, (0.080, 0.094, 0.080), 7, 0.9)), moss_=air(n("w_moss", (0.050, 0.082, 0.040), 1.0, (0.030, 0.052, 0.026), 40, 1.0)), bark=air(n("w_bark", (0.060, 0.062, 0.060), 0.95, (0.028, 0.030, 0.030), 14, 0.9)),
        lane=air(BZ.cobble("w_lane")), grass_=air(n("w_grass", (0.034, 0.056, 0.034), 1.0, (0.020, 0.036, 0.022), 22, 0.8)), fern=air(n("w_fern", (0.040, 0.082, 0.040), 0.75, (0.024, 0.052, 0.026), 18)), slats=air(wd("w_slats", (0.110, 0.092, 0.074), (0.060, 0.050, 0.042), "z")),
        ash1=n("w_ash1", (0.100, 0.108, 0.112), 0.95, (0.070, 0.077, 0.080), 200, 0.3), ash2=n("w_ash2", (0.170, 0.178, 0.180), 0.95, (0.130, 0.137, 0.140), 200, 0.3), ash3=n("w_ash3", (0.290, 0.280, 0.262), 0.7, (0.240, 0.232, 0.218), 40, 0.1), ashh=n("w_ashh", (0.200, 0.200, 0.195), 0.8),
        shawlk=n("w_shawlk", (0.030, 0.034, 0.038), 1.0, (0.018, 0.021, 0.025), 220, 0.5), knit_=n("w_knit", (0.200, 0.232, 0.250), 1.0, (0.140, 0.166, 0.182), 120, 0.8), steel_=BI._metal(n("w_steel", (0.420, 0.440, 0.450), 0.25), 0.95),
        panel=g(n("w_panel", (0.500, 0.520, 0.530), 0.4, (0.47, 0.49, 0.50), 3, 0.04), 0.35, 0.5), paperw=n("w_paperw", (0.235, 0.290, 0.315), 0.95, (0.215, 0.268, 0.292), 4, 0.1), mat_=n("w_mat", (0.120, 0.118, 0.105), 1.0, (0.070, 0.070, 0.062), 160, 1.0),
        porch=air(wd("w_porch", (0.200, 0.205, 0.200), (0.130, 0.135, 0.133), "x", 0.4)), conc_=air(n("w_conc", (0.170, 0.178, 0.180), 0.85, (0.130, 0.138, 0.140), 12, 0.4)), hedge=air(n("w_hedge", (0.022, 0.040, 0.026), 0.9, (0.012, 0.024, 0.016), 12, 0.8)),
    )
    for k in ("skold",):
        m[k] = RU.skin("w_skold", (0.500, 0.385, 0.320), (0.430, 0.315, 0.255), (0.430, 0.240, 0.200), (0.200, 0.140, 0.130))
    m["flame_"] = flamemat()
    m["pool"], m["poolW"] = standing()
    m["film"], m["filmW"] = KI.film("w_film")
    m["brass"], m["bloom"], m["wood"], m["sock"], m["grey"] = m["coin"], m["white_"], m["beamz"], m["pyj"], m["ashh"]
    m["osd"], m["osdk"] = V.emit("w_osd", (0.80, 0.92, 0.88), 0.9)
    m["osdr"], _ = V.emit("w_osdr", (0.92, 0.95, 0.95), 0.9)
    m["bulb"], m["bulbk"] = V.emit("w_bulb", (0.80, 0.95, 1.0), 0.0)
    return m


# ---------------------------------------------------------------- candles
CL = 0.172                                                      # a candle from the hand to the wick


def _candlemesh(m, seed, L=CL, r=0.0118):
    q = random.Random(seed)
    rows = [[(C(a) * w * (1 + 0.05 * S(3 * a + z * 60)), S(a) * w * (1 + 0.05 * S(3 * a + z * 60)), z) for a in [2 * PI * i / 28 for i in range(28)]]
            for z, w in ((-0.050, r * 0.98), (0.0, r), (L * 0.5, r * 1.0), (L - 0.010, r * 0.98), (L + 0.002, r * 1.03), (L + 0.003, r * 0.90), (L - 0.004, r * 0.60), (L - 0.006, 0.0008))]
    o = [D.loft("w_cb", rows, m["waxc"], None)]
    for k in range(5):
        a, ln = q.uniform(0, 2 * PI), q.uniform(0.02, 0.105)
        P = [V3((C(a) * (r + 0.0006), S(a) * (r + 0.0006), L + 0.001 - ln * u)) for u in (0, 0.25, 0.5, 0.75, 1.0)]
        o.append(D.tube("w_cd", P, 0.0021, m["waxc"], None))
        o.append(lathe("w_ce", [(0.0002, -0.0052), (0.0026, -0.0034), (0.0032, 0.0), (0.0024, 0.0034), (0.0002, 0.0060)], m["waxc"], None, tuple(P[-1]), 12))
    o.append(D.tube("w_ck", [V3((0, 0, L - 0.006)), V3((0.0006, 0, L + 0.004)), V3((0.0018, 0, L + 0.011))], 0.0009, m["wick"], None))
    return joined("w_candle", o)


def joined(name, obs):
    """One mesh of many objects, as they stand."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs, mi, ms, sm = [], [], [], [], []
    n = 0
    for o in obs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        if not me or not len(me.vertices):
            continue
        P = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", P)
        M = np.array(o.matrix_world)
        P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        ix = []
        for q in (o.data.materials or [None]):
            if q not in ms:
                ms.append(q)
            ix.append(ms.index(q))
        for f in me.polygons:
            fs.append([n + v for v in f.vertices]), mi.append(ix[min(f.material_index, len(ix) - 1)]), sm.append(f.use_smooth)
        vs.append(P)
        n += len(P)
        ev.to_mesh_clear()
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate(vs).tolist(), [], fs)
    for q in ms:
        me.materials.append(q)
    me.polygons.foreach_set("material_index", mi), me.polygons.foreach_set("use_smooth", sm)
    me.update()
    r = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(r)
    for o in obs:
        bpy.data.objects.remove(o)
    return r


class Row:
    """n candles nobody carries. set(k, M, on, t, cam): M stands where the hand would be. done(cam) hands the few real lights to the nearest flames."""

    def __init__(self, m, n, lamps=6, name="w_row"):
        base = [_candlemesh(m, 3 + k) for k in range(3)]
        self.b, self.f, self.h = [], [], []
        fl = lathe(name + "_f", [(0.0003, -0.004), (0.0040, 0.002), (0.0060, 0.009), (0.0054, 0.018), (0.0034, 0.029), (0.0014, 0.039), (0.0001, 0.044)], m["flame_"], None, n=18)
        for k in range(n):
            q = bpy.data.objects.new(name, base[k % 3].data)
            f = bpy.data.objects.new(name + "_f", fl.data)
            for o in (q, f):
                bpy.context.scene.collection.objects.link(o)
            f.visible_shadow = f.visible_diffuse = False
            self.b.append(q), self.f.append(f), self.h.append(HU.halo(f"{name}_h{k}", (1.0, 0.52, 0.18)))
        for o in (*base, fl):
            bpy.data.objects.remove(o)
        self.li = [BZ.lamp(f"{name}_l{k}", "POINT", (1.0, 0.56, 0.24), 0.0, 0.016) for k in range(lamps)]
        self.n = n
        self.clear()

    def clear(self):
        self.on = []
        for k in range(self.n):
            self.set(k)
        self.done((0, 0, 0))

    def set(self, k, M=None, on=1.0, t=0.0, cam=(0, 0, 0), e=4.0, glow=0.30, r=0.20, lean=(0.0, 0.0), size=1.0):
        b, f = self.b[k], self.f[k]
        no = M is None
        b.hide_render = b.hide_viewport = no
        f.hide_render = f.hide_viewport = no or on < 0.02
        if no:
            self.h[k]((0, 0, -300), cam, 1, 0)
            return
        b.matrix_world = M
        if on < 0.02:
            self.h[k]((0, 0, -300), cam, 1, 0)
            return
        p = M @ V3((0.0018, 0, CL + 0.009))
        s = 1.7 * k
        fk = 1 + 0.07 * S(8.7 * t + s) + 0.05 * S(14.3 * t + 2.1 * s)
        f.matrix_world = tr(p) @ rot(lean[0] + 0.07 * S(5.9 * t + s), 4, "Y") @ rot(-lean[1] + 0.05 * S(4.7 * t + 2 * s), 4, "X") @ Matrix.Diagonal((1.25 * size * on ** 0.5, 1.25 * size * on ** 0.5, 1.25 * size * on * fk, 1))
        q = p + V3((0, 0, 0.018))
        self.h[k](tuple(q), cam, r, glow * on * fk)
        self.on.append((q, e * on * fk))

    def done(self, cam):
        L = sorted(self.on, key=lambda q: (q[0] - V3(cam)).length / max(0.2, q[1]) ** 0.5)
        for i, li in enumerate(self.li):
            li.data.energy = 0.0
            if i < len(L):
                li.location, li.data.energy = L[i][0], L[i][1]
        self.on = []


class Cross:
    """A plain wooden cross on a staff, two candles on its arms. The origin is where the fist holds it. set(M, row, k, …) also sets candles k and k + 1 of a Row."""
    ARM, AX, TOP = 0.520, 0.158, 0.76

    def __init__(self, m):
        r = self.root = H.empty("xr")
        bx("xr_staff", (0, 0, 0.055), (0.029, 0.026, 1.41), m["crossz"], r, 0.005), bx("xr_arm", (0, -0.0015, self.ARM), (0.385, 0.026, 0.032), m["crossx"], r, 0.005)
        for s in (-1, 1):
            lathe("xr_cup", [(0.0001, 0.0), (0.017, 0.0), (0.020, 0.004), (0.0165, 0.008), (0.0165, 0.026), (0.0185, 0.028), (0.0175, 0.030), (0.0135, 0.026), (0.0001, 0.020)], m["cup"], r, (s * self.AX, 0, self.ARM + 0.015), 30)
        q = random.Random(4)
        run = lambda P, w: (D.tube("xr_w", [V3(p) for p in P], w, m["wax"], r), lathe("xr_we", [(0.0002, -1.9 * w), (1.05 * w, -1.1 * w), (1.35 * w, 0), (1.0 * w, 1.2 * w), (0.0002, 2.4 * w)], m["wax"], r, P[-1], 12))    # noqa: E731
        for s in (-1, 1):
            for k in range(7):                                  # it runs over the arm and hangs from it
                x, y = s * self.AX + q.uniform(-0.034, 0.030), -0.0165 if k % 3 else 0.0135
                ln = q.uniform(0.03, 0.10)
                run([(x, y * 0.5, self.ARM + 0.018), (x + 0.001, y, self.ARM + 0.012), (x, y, self.ARM - 0.016), (x + 0.001, y * 0.9, self.ARM - 0.016 - ln * 0.6), (x, y * 0.9, self.ARM - 0.016 - ln)], q.uniform(0.0022, 0.0036))
            for k in range(4):
                lathe("xr_wp", [(0.0002, 0.006), (0.010, 0.005), (0.015, 0.001), (0.0002, 0.0)], m["wax"], r, (s * self.AX + 0.014 * (k - 1.5), 0.0, self.ARM + 0.0155), 14)
        for k in range(9):                                      # and down the staff to the hand
            a = -PI / 2 + q.uniform(-1.0, 1.0)
            z1 = q.uniform(0.035, 0.32)
            x, y = 0.0155 * C(a), 0.0145 * S(a)
            run([(x, y, self.ARM - 0.02), (x * 1.05, y * 1.05, (self.ARM + z1) / 2), (x, y, z1)], q.uniform(0.0020, 0.0036))
        self.set()

    def set(self, M=None, row=None, k=0, **kw):
        self.root.matrix_world = FAR if M is None else M
        if row and M is not None:
            for i, s in enumerate((-1, 1)):
                row.set(k + i, M @ tr((s * self.AX, 0, self.ARM + 0.020)) @ Matrix.Scale(0.55 + 0.10 * i, 4), **kw)


# ---------------------------------------------------------------- the one who walks in front
def thin(v):
    """He has been up every night since November."""
    b = SO.bump
    b(v, (0.056, -0.052, -0.044), (-0.0048, 0.003, 0), 0.023), b(v, (0.060, -0.055, -0.010), (0.0032, -0.001, 0.0), 0.016), b(v, (0.030, -0.080, -0.014), (0, 0.0022, 0), 0.011), b(v, (0.034, -0.078, -0.086), (0.0030, 0, 0.001), 0.022)
    return v


class XanHead(MY.Face):
    """Hair somebody has slept on: it falls from the crown over the forehead, and stands up where the pillow was."""
    LINE = ((0, 0.45, 0.80, 1.02, 1.22, 1.36, 1.62, 1.86, 2.2, 3.15), (0.66, 0.62, 0.50, 0.30, 0.06, 0.10, 0.30, 0.02, -0.24, -0.32))

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.1, 0))
        line = lambda a: np.interp(abs(a), *self.LINE)          # noqa: E731
        crown = np.array((0.10, 0.46, 0.88))
        crown /= np.linalg.norm(crown)
        dr = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        nq = 150
        cd = []
        while len(cd) < nq:                                     # the locks
            d = r.normal(size=3)
            d /= np.linalg.norm(d)
            a, e = math.atan2(d[0], -d[1]), math.asin(d[2])
            if e > line(a) + 0.03:
                cd.append((d, r.uniform(0.55, 1.35), r.normal() * 0.60, r.uniform(0.3, 1.3)))
        L, W_ = [], []
        for i in range(10500):
            d0, lk, tw, up = cd[int(r.integers(nq))]
            d = d0 + r.normal(size=3) * 0.075
            d /= np.linalg.norm(d)
            a, e = math.atan2(d[0], -d[1]), math.asin(max(-1, min(1, d[2])))
            if e < line(a) + 0.01 * r.normal():
                continue
            x = V3(self.on(d, 0.0010))
            front = max(0.0, C(a)) * max(0.0, 1 - max(0, e - 0.9) / 0.6)
            ln = (0.036 + 0.026 * max(0, S(e)) + 0.012 * front) * lk * r.uniform(0.85, 1.1)
            if abs(a) > 1.0 and e < 0.35:
                ln *= 0.55
            f0 = d - crown
            f0 = f0 - d * f0.dot(d)
            f0 = V3(f0 / max(1e-6, np.linalg.norm(f0)))
            f0 = Matrix.Rotation(tw, 3, V3(d)) @ f0
            pts, n_ = [tuple(x)], V3(d)
            for j in range(1, 11):
                u = j / 10
                f = (f0 - n_ * f0.dot(n_)).normalized()
                x = x + f * (ln / 10) + V3((0, 0, -0.0009 * u))
                g, nn, _, _ = self.tree.find_nearest(x)
                if nn.dot(g - V3((0, 0.022, min(g.z, 0.02)))) < 0:
                    nn = -nn
                n_, f0 = nn, f
                k = 0.0012 + (0.0085 + 0.0075 * up * max(0.0, S(e)) ** 2) * S(PI * min(1, u * 0.72 + 0.10))
                x = g + nn * k
                pts.append(tuple(x))
            L.append(pts), W_.append(r.uniform(0.0005, 0.0009))
        self.hair = [RU.strands(self.name + "_hair", np.array(L), W_, m, self.head, 0.6)]
        rows = []
        for i in range(97):                                     # what lies under the strands
            a = -PI + 2 * PI * i / 96
            rows.append([tuple(self.on(dr(a, b), 0.0020 if j else 0.0)) for j, b in enumerate(np.linspace(line(a) + 0.07, PI / 2, 26))])
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))


class Xan:
    """A man of thirty in striped pyjamas, rubber boots and his grandfather's loden coat. pose(M, face=dict(lids=0 …), hands=…)."""
    K = 1.08

    def __init__(self, m):
        self.m = m
        base = dict(m, skinm=m["pales"], shirtw=m["pyj"], brass=m["button"], boot=m["gum"], sole=m["gums"], band=m["pyj"], nail=m["palen"])
        g = self.g = BL.Gent(base, "xa", self.K, "loden", "pyj", "hairx", 0.0, 31)
        for o in [o for o in fam(g.head) if o != g.head]:
            bpy.data.objects.remove(o)
        for th, sh, ft in g.leg:                                # boots up to the knee
            TI._loft("xa_gum", TI.fine([(-0.10, 0.0735, 0.0800, 0.004), (-0.105, 0.0765, 0.0830, 0.004), (-0.125, 0.0765, 0.0830, 0.004), (-0.130, 0.0735, 0.0800, 0.004), (-0.22, 0.0700, 0.0770, 0.004), (-0.31, 0.0610, 0.0680, 0.002), (-0.36, 0.0600, 0.0700, 0.0)]), m["gum"], sh, 40, 2.2, 0.0, 3)
        self.at = V3((0, -0.012, g.zs + 0.172))
        mm = dict(m, warm=m["pale"], blue=m["eyeb"], dry=m["hairx"])
        self.h = SO.warped(thin, XanHead, "xf", mm, None, False)
        SO.neckless(self.h, -0.176)
        self.eye = V3((0, 0, 0))
        g.pose(Matrix.Identity(4))
        self.hide()

    def parts(self):
        return self.g.parts() + [o for o in fam(self.h.root) if o.type != "EMPTY"]

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = FAR

    def pose(self, M, face=None, **kw):
        self.g.pose(M, **kw)
        self.g.tail()
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.0, smile=0.0), **(face or {})))
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))

    def walk(self, M, s, face=None, **kw):
        self.g.walk(M, s, **kw)
        self.g.tail()
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.0, smile=0.0), **(face or {})))
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


def treads(P, q):
    """Walking from one foothold to the next. P: footholds (x, y, z, heading), right foot first; q: how many steps are done. Returns (M, feet) for a Logger's pose."""
    n = int(max(1, min(len(P) - 2, math.floor(q))))
    u = max(0.0, min(1.0, q - n))
    e = u * u * (3 - 2 * u)
    a, b, c = P[n - 1], P[n], P[n + 1]
    mix = lambda p, r, k: tuple(x + (y - x) * k for x, y in zip(p, r))    # noqa: E731
    p0, p1 = mix(a, b, 0.5), mix(b, c, 0.5)
    x, y, z, h = mix(p0, p1, 0.35 * u + 0.65 * e)
    low = min(a[2], b[2]) + (min(b[2], c[2]) - min(a[2], b[2])) * e    # the lower foot; it must not jump from one step to the next
    z = min(z, low + 0.10) - 0.012 - 0.018 * S(PI * u)
    M = tr((x, y, z)) @ rot(h, 4, "Z")
    fx, fy, fz, _ = mix(a, c, e)
    fz += 0.075 * S(PI * u) + max(0.0, max(a[2], c[2]) - fz) * S(PI * u) * 0.75
    inv = M.inverted()
    st, sw = inv @ V3(b[:3]), inv @ V3((fx, fy, fz))
    fst, fsw = (st.x, st.y, st.z, 0.30 * max(0, u - 0.7) / 0.3), (sw.x, sw.y, sw.z, 0.34 * S(PI * u) * (1 - u) - 0.14 * u * S(PI * u))
    return M, ((fst, fsw) if n % 2 == 0 else (fsw, fst))


def fist(h, G, A, out, s, curl=(1.02, 1.04, 1.06, 1.08), th=0.80):
    """A hand closed round something that runs along A through G; the fingers come from `out`."""
    A, out = V3(A).normalized(), V3(out)
    F = (out - A * out.dot(A)).normalized()
    n = A.cross(F) * s
    h.set(curl, th)
    return B.grip(V3(G) - F * 0.066 - n * 0.022, F, n)


# ---------------------------------------------------------------- my own hands, and what is on them
def myhand(name, m, s, sleeve="pyjs", skin="pales", nail="palen", cuff=0.070, bare=0.0):
    """My hand in a pyjama sleeve. bare: the sleeve is rolled up by that much."""
    h = B.Hand(name, m[skin], m[nail], s=s, arm=0.34, size=1.02, thin=0.96 if skin == "pales" else 1.06)
    rows, z0 = [], -cuff - bare
    for j in range(80):
        u = j / 79
        r = 0.0400 + 0.020 * u ** 0.7 + (0.006 * math.exp(-((u - 0.03) / 0.03) ** 2) if bare else 0.0)
        rows.append([(C(a) * r * (1 + 0.040 * noise.noise((C(a) * 1.6, S(a) * 1.6, u * 12)) + 0.018 * S(u * 40 + 2.2 * C(a)) * math.exp(-3 * u)), S(a) * r * 0.90 * (1 + 0.040 * noise.noise((C(a) * 1.6, S(a) * 1.6, u * 12))), z0 - 0.86 * u) for a in [2 * PI * i / 64 for i in range(64)]])
    D.loft(name + "_sleeve", rows, m[sleeve], h.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0032
    return h


def _skin(h):
    """The skin of a hand as it is posed now, in its own space: points, normals, faces."""
    bpy.context.view_layer.update()
    ev = h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    P, N = np.zeros(len(me.vertices) * 3), np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", P), me.vertices.foreach_get("normal", N)
    F = [tuple(f.vertices) for f in me.polygons]
    ev.to_mesh_clear()
    return P.reshape(-1, 3), N.reshape(-1, 3), F


def waxed(h, m, name, runs, seed=1):
    """Wax on a hand, for the curl it has now. runs: (side -1 palm | 1 back, ((x, z), …) in the plane of the hand, width, thickness)."""
    P, N, F = _skin(h)
    th = np.full(len(P), -1.0)
    rip = np.array([noise.noise((p[0] * 160 + seed, p[1] * 160, p[2] * 90)) for p in P])
    for sd, L, r, k in runs:
        L = np.array(L, float)
        d2 = np.full(len(P), 9.0)
        U_ = np.zeros(len(P))
        for i, (a, b) in enumerate(zip(L, L[1:])):
            v = b - a
            u = np.clip(((P[:, [0, 2]] - a) @ v) / max(1e-9, v @ v), 0, 1)
            q = ((P[:, [0, 2]] - a - u[:, None] * v) ** 2).sum(1)
            U_ = np.where(q < d2, (i + u) / (len(L) - 1), U_)
            d2 = np.minimum(d2, q)
        w = r * (0.80 + 0.25 * np.sin(U_ * 9 + seed) + 0.45 * np.exp(-((U_ - 1) / 0.10) ** 2))
        q = k * (1.25 * np.exp(-d2 / w ** 2) - 0.38 + 0.10 * rip) * (0.8 + 0.5 * np.exp(-((U_ - 1) / 0.12) ** 2))
        q = np.where(N[:, 1] * sd > -0.15, q, -1.0)
        th = np.maximum(th, q)
    keep = th > 0
    f = [q for q in F if any(keep[i] for i in q)]
    ix = sorted({i for q in f for i in q})
    new = {o: i for i, o in enumerate(ix)}
    ix = np.array(ix)
    X = P[ix] + N[ix] * np.clip(th[ix], -0.0006, None)[:, None]
    o = E.solid(name, X, [tuple(new[i] for i in q) for q in f], m["wax"], h.root, True)
    return o


class Ink:
    """Handwriting on the inside of a forearm, letter by letter. lines: (text, z of the first letter, how far up round the arm (angle), height). show(n): how many letters are there."""

    def __init__(self, h, m, lines, key="inkb"):
        from mathutils.bvhtree import BVHTree
        P, _, F = _skin(h)
        T = BVHTree.FromPolygons(P.tolist(), F)
        self.o, self.p = [], []
        s = h.s
        for body, z0, a0, size in lines:
            z = z0
            for ch in body:
                if ch == " ":
                    z += size * 0.40
                    continue
                cu = bpy.data.curves.new("ink", "FONT")
                cu.body, cu.size, cu.font, cu.resolution_u, cu.offset = ch, size, bpy.data.fonts.load(PEN, check_existing=True), 6, 0.00022
                q = bpy.data.objects.new("ink", cu)
                bpy.context.scene.collection.objects.link(q)
                bpy.context.view_layer.update()
                me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                bpy.data.objects.remove(q)
                import bmesh
                bm = bmesh.new()
                bm.from_mesh(me)
                for _ in range(2):
                    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.0012], cuts=1, use_grid_fill=False)
                bmesh.ops.triangulate(bm, faces=bm.faces)
                wide = max((v.co.x for v in bm.verts), default=0.004)
                c = []
                for v in bm.verts:
                    zz, a = z + v.co.x, s * (a0 + v.co.y / 0.034)      # along the arm towards the hand, up the letter round the arm
                    d = V3((S(a), -C(a), 0))
                    hit = T.ray_cast(d * 0.12 + V3((0, 0, zz)), -d)
                    p, nn = (hit[0], hit[1]) if hit[0] else (d * 0.034 + V3((0, 0, zz)), d)
                    v.co = p + nn * 0.00035 * (1 if nn.dot(d) > 0 else -1)
                    c.append(v.co.copy())
                bm.to_mesh(me), bm.free()
                me.materials.clear(), me.materials.append(m[key])
                o = bpy.data.objects.new("ink", me)
                o.parent = h.root
                bpy.context.scene.collection.objects.link(o)
                self.o.append(o), self.p.append(sum(c, V3((0, 0, 0))) / max(1, len(c)))
                z += wide + size * 0.10
        self.n = len(self.o)

    def show(self, n):
        for i, o in enumerate(self.o):
            o.hide_render = o.hide_viewport = i >= n


# ---------------------------------------------------------------- where I sleep
class Bedroom:
    """Whitewash and granite, a grey window on the left, the bed with its head at y = 0 (I lie in it and look along +Y). The boots stand on the right of it, the wet way to them comes from the door."""
    BT, BZX = 0.56, 0.93

    def __init__(self, m):
        r = self.root = H.empty("wb")
        rng = random.Random(3)
        mm = dict(m, wood=m["beamy"], sheet=m["linen_"], red=m["linen_"])
        B.bed("r", -0.68, 0.62, -0.35, 1.95, self.BT, mm, rng)
        for o in [o for o in bpy.data.objects if o.name.startswith("r_") and o.parent is None]:
            o.name, o.parent = "wb_" + o.name, r

        def cover(u, v):                                        # the blanket, turned back at my waist
            x, y = -0.80 + 1.54 * u, 0.74 + 1.40 * v
            e = np.maximum(0, np.maximum(-0.66 - x, x - 0.60)) / 0.14
            knee = 0.10 * np.exp(-((x + 0.20) / 0.13) ** 2 - ((y - 1.18) / 0.34) ** 2) + 0.09 * np.exp(-((x - 0.13) / 0.13) ** 2 - ((y - 1.24) / 0.38) ** 2) + 0.07 * np.exp(-((x + 0.03) / 0.30) ** 2 - ((y - 1.84) / 0.10) ** 2)
            z = self.BT + 0.045 + knee + 0.013 * V.nz(x * 4, y * 4, 1.0) + 0.007 * V.nz(x * 14, y * 6, 1.0, 3)
            return np.clip(x, -0.72, 0.66), y, z - 0.30 * np.clip(e, 0, 1) ** 1.1
        V.grid("wb_cover", 130, 120, cover, m["blanket"]).parent = r

        def fold(u, v):
            x, a = -0.80 + 1.54 * u, 2 * PI * v
            e = np.clip(np.maximum(0, np.maximum(-0.66 - x, x - 0.60)) / 0.14, 0, 1)
            n = 0.012 * V.nz(x * 5, 0 * x + 1.0, 1.0)
            return np.clip(x, -0.73, 0.67), 0.77 + 0.085 * np.cos(a) + n, self.BT + 0.062 + 0.026 * np.sin(a) + n * 0.6 - 0.30 * e ** 1.1
        V.grid("wb_fold", 130, 30, fold, m["linen_"]).parent = r
        bx("wb_floor", (0.3, 1.2, -0.03), (5.4, 6.0, 0.06), m["boardy"], r, 0)
        for k in range(24):
            bx("wb_gap", (-2.3 + 0.21 * k, 1.2, 0.0004), (0.006, 6.0, 0.002), m["wick"], r, 0)
        bx("wb_wall", (0.3, 3.62, 1.3), (5.4, 0.2, 2.6), m["lime_"], r, 0), bx("wb_wall", (2.62, 1.2, 1.3), (0.2, 6.0, 2.6), m["lime_"], r, 0), bx("wb_ceil", (0.3, 1.2, 2.62), (5.6, 6.2, 0.06), m["ceil_"], r, 0)
        for a, b, c, d in ((-1.8, 0.35, 0, 2.6), (1.25, 4.2, 0, 2.6), (0.35, 1.25, 0, 0.92), (0.35, 1.25, 2.08, 2.6)):
            bx("wb_wall", (-1.98, (a + b) / 2, (c + d) / 2), (0.36, b - a, d - c), m["lime_"], r, 0)
        for y in (0.33, 1.27):
            bx("wb_frame", (-1.88, y, 1.5), (0.10, 0.05, 1.20), m["beamz"], r, 0.004)
        for z, h in ((0.92, 0.06), (2.08, 0.05), (1.52, 0.03)):
            bx("wb_frame", (-1.88, 0.8, z), (0.10, 0.94, h), m["beamy"], r, 0.004)
        bx("wb_frame", (-1.88, 0.8, 1.5), (0.05, 0.03, 1.16), m["beamz"], r, 0.004)
        for y in (0.4, 1.7, 3.0):
            bx("wb_beam", (0.3, y, 2.50), (5.4, 0.14, 0.18), m["beamx"], r, 0.012)
        for z in (0.36,):                                       # a chair with nothing on it but a coat
            bx("wb_seat", (1.62, 2.88, 0.45), (0.42, 0.42, 0.035), m["topx"], r, 0.008)
            for x in (-0.18, 0.18):
                for y in (-0.18, 0.18):
                    bx("wb_leg", (1.62 + x, 2.88 + y, 0.22 if y < 0 else 0.47), (0.035, 0.035, 0.44 if y < 0 else 0.94), m["beamz"], r, 0.004)
            for h in (0.62, 0.78, 0.92):
                bx("wb_rung", (1.62, 3.06, h), (0.40, 0.022, 0.05), m["topx"], r, 0.005)
        # the boots, and how they came here
        self.boots = H.empty("wb_boots", r)
        for s in (-1, 1):
            e = H.empty("wb_b", self.boots, (self.BZX + 0.085 * s, 1.62 + 0.03 * s, 0))
            e.rotation_euler = (0, 0, PI + 0.10 * s)
            boot(m, e)
        self.film = KI.Film("wbfilm", m, 0.45, 2.30, 0.95, 3.45, 0.0035, 0.018)
        self.prints = [KI_print(m, r, x, y, a, s) for x, y, a, s in ((1.62, 3.10, 0.95, 1), (1.42, 2.62, 1.05, -1), (1.36, 2.30, 0.55, 1), (1.08, 2.06, 0.55, -1))]

    def set(self, on, t=0.0, wet=False):
        self.root.location = (0, 0, 0 if on else -500)
        if not (on and wet):
            self.film.set()
            return
        P = ((1.62, 3.10), (1.42, 2.62), (1.36, 2.30), (1.08, 2.06), (0.93, 1.62))
        self.film.set(lambda x, y, n: (max(0.0, 0) + np.max([0.26 * (1 + 0.5 * (i == 4)) - np.hypot(x - a, (y - b) * 0.8) for i, (a, b) in enumerate(P)], 0) - 0.10 + 0.16 * n) / 0.05, 0.1 * t, 0.62)


def boot(m, par):
    """A rubber boot, muddy to the ankle: foot to -Y, sole at z = 0."""
    n = 40
    rows = []
    for z, w, d, y in ((0.012, 0.050, 0.142, -0.050), (0.030, 0.053, 0.148, -0.052), (0.060, 0.052, 0.140, -0.047), (0.085, 0.049, 0.118, -0.030), (0.110, 0.047, 0.088, -0.005), (0.150, 0.048, 0.072, 0.012), (0.220, 0.053, 0.069, 0.014), (0.300, 0.058, 0.073, 0.012), (0.345, 0.060, 0.076, 0.010), (0.346, 0.0635, 0.0795, 0.010), (0.362, 0.0635, 0.0795, 0.010), (0.363, 0.058, 0.074, 0.010), (0.30, 0.055, 0.070, 0.012), (0.16, 0.044, 0.064, 0.012)):
        rows.append([(C(a) * w * (1 + 0.03 * noise.noise((C(a) * 2, S(a) * 2, z * 14))), y + S(a) * d * (1 + 0.02 * noise.noise((C(a) * 2, S(a) * 2, z * 14 + 5))), z) for a in [2 * PI * i / n for i in range(n)]])
    D.loft("wb_gum", rows, m["gum"], par, cap=False).modifiers.new("s", "SUBSURF").render_levels = 1
    D.loft("wb_sole", [[(C(a) * w, -0.050 + S(a) * d, z) for a in [2 * PI * i / n for i in range(n)]] for z, w, d in ((0.0, 0.052, 0.144), (0.004, 0.056, 0.150), (0.020, 0.056, 0.150), (0.024, 0.052, 0.146))], m["gums"], par)
    q = random.Random(9)
    for k in range(26):                                         # mud, up to the ankle
        a, z = q.uniform(0, 2 * PI), 0.02 + 0.075 * q.random() ** 1.6
        o = CN.heap("wb_mud", m["mud"], par, (C(a) * 0.050, -0.050 + S(a) * (0.144 - 0.5 * max(0, z - 0.05)), z), (q.uniform(0.010, 0.022), q.uniform(0.010, 0.026), q.uniform(0.006, 0.013)), k)
        o.scale = (1, 1, 1)


def KI_print(m, par, x, y, a, s):
    """One muddy print of a rubber boot on the boards."""
    e = H.empty("wb_p", par, (x, y, 0.0020))
    e.rotation_euler = (0, 0, PI - a)
    for k in range(9):
        z = -0.128 + 0.031 * k
        if k == 6:
            continue
        w = (0.030, 0.042, 0.047, 0.047, 0.043, 0.036, 0.0, 0.034, 0.030)[k]
        o = CN.heap("wb_pr", m["mud"], e, (0.004 * s * S(k), z, 0), (w, 0.010, 0.0035), 7 * k + int(9 * x))
        o.name = "wb_pr"
    return e


# ---------------------------------------------------------------- the bakery
class Bakery:
    """A counter from the customer's side: I look along +Y. The top is at z = 0.98."""
    TOP = 0.98

    def __init__(self, m):
        r = self.root = H.empty("wk", None, (KX, 0, 0))
        T = self.TOP
        bx("wk_top", (0, 0.36, T - 0.025), (2.6, 0.74, 0.05), m["topx"], r, 0.012), bx("wk_front", (0, 0.10, T / 2 - 0.03), (2.5, 0.10, T - 0.06), m["lime_"], r, 0.004)
        bx("wk_floor", (0, 1.0, -0.03), (4.6, 5.0, 0.06), m["boardy"], r, 0), bx("wk_wall", (0, 2.10, 1.4), (4.6, 0.2, 2.8), m["lime_"], r, 0)
        for s in (-1, 1):
            bx("wk_wall", (s * 2.2, 0.8, 1.4), (0.2, 3.2, 2.8), m["lime_"], r, 0)
        q = random.Random(6)
        for z in (1.05, 1.42, 1.80):
            bx("wk_shelf", (0, 1.86, z), (2.7, 0.30, 0.035), m["topx"], r, 0.006)
            for k in range(6):
                self.loaf(m, r, (-1.05 + 0.42 * k + q.uniform(-0.03, 0.03), 1.84, z + 0.018), q.uniform(0.80, 1.0), q.uniform(-0.6, 0.6), k + int(z * 10))
        self.bread = H.empty("wk_bread", r)
        self.loaf(m, self.bread, (0, 0, 0), 1.0, 0.0, 77)
        self.coins = []
        for k, (x, y, big) in enumerate(((0.0, 0.0, 1.0), (0.030, 0.012, 0.86), (0.010, -0.027, 0.95))):
            e = H.empty("wk_c", r)
            c = lathe("wk_coin", [(0.0001, 0.0), (0.0115 * big, 0.0), (0.0122 * big, 0.0003), (0.0122 * big, 0.0018), (0.0115 * big, 0.0022), (0.0105 * big, 0.0018), (0.0001, 0.0018)], m["coin" if k != 1 else "coind"], e, n=48)
            c.location.z = 0.0
            self.coins.append((e, V3((x, y, 0.0005 + (0.0023 if k == 2 else 0)))))
        self.li = [BZ.lamp(f"wk_l{k}", "POINT", (0.86, 0.95, 1.0), 0.0, 0.05) for k in range(1)]

    @staticmethod
    def loaf(m, par, at, k, a, seed):
        """A round Galician loaf with a knot on top, dusted with flour."""
        e = H.empty("wk_lf", par, at)
        e.rotation_euler, e.scale = (0, 0, a), (k, k, k)
        rows = []
        for z, r in ((0.0, 0.085), (0.006, 0.112), (0.030, 0.128), (0.055, 0.122), (0.078, 0.098), (0.094, 0.064), (0.100, 0.044), (0.107, 0.034), (0.122, 0.036), (0.134, 0.030), (0.141, 0.014), (0.142, 0.001)):
            rows.append([(C(b) * r * (1 + 0.07 * noise.noise((C(b) * 2, S(b) * 2, z * 14 + seed))), S(b) * r * (1 + 0.07 * noise.noise((C(b) * 2 + 7, S(b) * 2, z * 14 + seed))), z * (1 + 0.08 * noise.noise((C(b), S(b), seed)))) for b in [2 * PI * i / 40 for i in range(40)]])
        o = D.loft("wk_loaf", rows, m["crust"], e)
        o.modifiers.new("s", "SUBSURF").render_levels = 1
        q = np.random.default_rng(seed)
        for k_ in range(4):                                     # cracks, white with flour
            b = 2 * PI * k_ / 4 + q.uniform(-0.3, 0.3)
            P = [V3((C(b + 0.25 * u) * D.interp([(0.0, 0.046), (1.0, 0.124)], u)[0], S(b + 0.25 * u) * D.interp([(0.0, 0.046), (1.0, 0.124)], u)[0], D.interp([(0.0, 0.103), (0.35, 0.090), (0.7, 0.066), (1.0, 0.036)], u)[0])) for u in np.linspace(0, 1, 9)]
            D.tube("wk_crk", P, 0.0045, m["flour"], e)
        return e

    def set(self, on, loaf=(0.17, 0.44), coins=(0.0, 0.30)):
        self.root.location.z = 0 if on else -500
        self.bread.location = (loaf[0], loaf[1], self.TOP)
        for e, p in self.coins:
            e.location = (coins[0] + p.x, coins[1] + p.y, self.TOP + p.z)


# ---------------------------------------------------------------- a hall with a front door
class Hall:
    """The front door is in the plane y = 0 at x = DX, hinged on its left, it opens towards me; I look along +Y. kind "old": my house, stairs on the left that come down towards me. kind "new": somebody else's."""
    DW, DX = 0.96, 0.42

    def __init__(self, m, X, kind):
        self.kind, self.m, old = kind, m, kind == "old"
        r = self.root = H.empty("wh_" + kind, None, (X, 0, 0))
        self.X = X
        wl, fl, tm = m["lime_" if old else "paperw"], m["boardy" if old else "topx"], m["beamz" if old else "panel"]
        x0, x1, dw, dx, ht = (-1.05, 1.25, self.DW, self.DX, 2.52)
        bx("wh_floor", (0.1, -2.3, -0.03), (2.9, 5.2, 0.06), fl, r, 0)
        if old:
            for k in range(13):
                bx("wh_gap", (x0 - 0.1 + 0.20 * k, -2.3, 0.0004), (0.006, 5.2, 0.002), m["wick"], r, 0)
        if old:                                                 # over the stairs it goes up into the dark
            bx("wh_ceil", (0.62, -2.3, ht + 0.05), (1.66, 5.2, 0.10), m["ceil_"], r, 0), bx("wh_ceil", (-0.72, -3.35, ht + 0.05), (1.02, 3.10, 0.10), m["ceil_"], r, 0)
            bx("wh_shaft", (-0.19, -0.9, 3.5), (0.05, 2.0, 1.9), wl, r, 0), bx("wh_shaft", (-0.72, -1.83, 3.5), (1.1, 0.05, 1.9), wl, r, 0), bx("wh_shaft", (-0.62, 0.02, 3.5), (1.0, 0.05, 1.9), wl, r, 0), bx("wh_shaft", (-0.62, -0.9, 4.42), (1.2, 2.2, 0.05), wl, r, 0)
        else:
            bx("wh_ceil", (0.1, -2.3, ht + 0.03), (2.9, 5.2, 0.06), m["ceil_"], r, 0)
        for x in (x0 - 0.1, x1 + 0.1):
            bx("wh_wall", (x, -2.3, ht / 2 - 0.1 + (0.95 if old else 0)), (0.2, 5.2, ht + 0.4 + (1.9 if old else 0)), wl, r, 0)
            bx("wh_skirt", (x + (0.108 if x < 0 else -0.108), -2.3, 0.07), (0.018, 4.9, 0.14), tm, r, 0.004)
        th = 0.44 if old else 0.24
        for a, b, c, d in ((x0 - 0.2, dx - dw / 2, -0.3, ht + 0.1), (dx + dw / 2, x1 + 0.2, -0.3, ht + 0.1), (dx - dw / 2, dx + dw / 2, DH, ht + 0.1)):
            bx("wh_wall", ((a + b) / 2, th / 2, (c + d) / 2), (b - a, th, d - c), wl, r, 0)
        for s in (-1, 1):
            bx("wh_jamb", (dx + s * (dw / 2 + 0.035), -0.010, DH / 2 + 0.02), (0.09, 0.05, DH + 0.06), tm, r, 0.006)
            bx("wh_jin", (dx + s * (dw / 2 - 0.006), th / 2, DH / 2), (0.012, th, DH), m["quoin"] if old else tm, r, 0.002)
        bx("wh_jamb", (dx, -0.010, DH + 0.045), (dw + 0.16, 0.052, 0.09), m["beamx"] if old else tm, r, 0.006)
        bx("wh_sill", (dx, th / 2 + 0.05, -0.012), (dw + 0.02, th + 0.16, 0.036), m["quoin"], r, 0.006)
        self.leaf = H.empty("wh_leaf", r, (dx - dw / 2 + 0.006, 0.030, 0.012))
        if old:
            for k in range(6):
                w = (dw - 0.012) / 6
                bx("wh_brd", (w * (k + 0.5), 0, DH / 2 - 0.01), (w - 0.005, 0.040, DH - 0.02), m["doorz"], self.leaf, 0.004)
            for z in (0.30, 1.02, 1.74):
                bx("wh_bat", (dw / 2 - 0.006, -0.032, z), (dw - 0.10, 0.028, 0.115), m["doorz"], self.leaf, 0.005)
            bx("wh_lock", (dw - 0.115, -0.034, 1.10), (0.15, 0.030, 0.11), m["iron"], self.leaf, 0.004)
            lathe("wh_knob", [(0.0001, 0.050), (0.012, 0.049), (0.019, 0.040), (0.017, 0.030), (0.008, 0.022), (0.008, 0.0), (0.0001, 0.0)], m["iron"], self.leaf, (dw - 0.115, -0.048, 1.115), 24).rotation_euler = (PI / 2, 0, 0)
        else:
            bx("wh_brd", (dw / 2 - 0.006, 0, DH / 2 - 0.01), (dw - 0.012, 0.042, DH - 0.02), m["limed"], self.leaf, 0.004)
            for z0, z1 in ((0.20, 0.92), (1.10, 1.86)):
                bx("wh_pan", (dw / 2 - 0.006, -0.024, (z0 + z1) / 2), (dw - 0.30, 0.016, z1 - z0), m["limed"], self.leaf, 0.006)
            lathe("wh_knob", [(0.0001, 0.060), (0.018, 0.058), (0.026, 0.046), (0.024, 0.034), (0.010, 0.026), (0.010, 0.006), (0.026, 0.005), (0.026, 0.0), (0.0001, 0.0)], m["steel_"], self.leaf, (dw - 0.085, -0.021, 1.02), 30).rotation_euler = (PI / 2, 0, 0)
        if old:                                                 # seven steps that come down towards me
            for k in range(8):
                y = -2.02 + 0.265 * k
                bx("wh_step", (-0.62, y + 0.14, 0.185 * (k + 1) - 0.02), (0.86, 0.29, 0.04), m["topx"], r, 0.006), bx("wh_rise", (-0.62, y + 0.14 + 0.13, 0.185 * (k + 1) / 2 - 0.02), (0.84, 0.26, 0.185 * (k + 1) - 0.04), m["lime_"], r, 0)
            bx("wh_post", (-0.175, -2.00, 0.55), (0.075, 0.075, 1.10), m["beamz"], r, 0.010)
            L, a = math.hypot(2.0, 1.40), math.atan2(1.40, 2.0)
            e = H.empty("wh_rail", r, (-0.175, -1.98, 1.02))
            e.rotation_euler = (a, 0, 0)
            bx("wh_hand", (0, L / 2, 0), (0.055, L, 0.05), m["beamy"], e, 0.012)
            for k in range(7):
                z = 0.185 * (k + 1)
                bx("wh_bal", (-0.175, -1.88 + 0.265 * k, z + 0.42), (0.028, 0.028, 0.86), m["beamz"], r, 0.004)
        else:
            bx("wh_mat", (dx, 0.72, 0.008), (0.80, 0.48, 0.024), m["mat_"], r, 0.006)
            K.text("wh_wel", "WELCOME", 0.125, m["wick"], (dx, 0.72, 0.0215), (0, 0, 0), r, 0.0006, str(FONTS / "Lora-Bold.ttf"))
            for k in range(3):
                bx("wh_hook", (1.232, -1.10 - 0.16 * k, 1.62), (0.03, 0.02, 0.05), m["steel_"], r, 0.004)
        if old:
            self.garden = V.grid("wh_g", 60, 60, lambda u, v: (-7 + 15 * u, th + 0.06 + 16 * v, -0.05 + 0.03 * V.nz(-7 + 15 * u, 16 * v, 0.7)), m["lane"])
            rocks, q = [D.rock_mesh(random.Random(70 + k), m["quoin"] if k == 1 else m["rubble"], 0.80) for k in range(4)], random.Random(12)
            z = 0.0
            while z < 1.15:                                     # over the way: a wall, a house, a bare tree
                hh, x = q.uniform(0.12, 0.18), -5.0
                while x < 7.0:
                    wd = q.choice((0.22, 0.30, 0.42, 0.50))
                    o = D.put(q.choice(rocks), x + wd / 2, 7.6 + q.uniform(-0.03, 0.03), z, (wd * 0.54, 0.22, hh * 0.95), q.uniform(-0.06, 0.06), 0)
                    o.name, o.parent = "wh_ws", r
                    x += wd
                z += hh * 1.55
            self.over = BZ.House(30, m, tr((X - 2.4, 10.5, 0)), 21, 1.2, (-1.1,))
            o = D.put(E.thorn(random.Random(43), m["bark"]), 3.6, 9.4, -0.05, 1.7, 0.6)
            o.name, o.parent = "wh_tree", r
        else:
            self.garden = V.grid("wh_g", 60, 60, lambda u, v: (-7 + 15 * u, 1.75 + 16 * v, -0.20 + 0.04 * V.nz(-7 + 15 * u, 16 * v, 0.7)), m["grass_"])
            for k in range(9):
                bx("wh_por", (dx, th + 0.10 + 0.16 * k, -0.030), (2.9, 0.154, 0.04), m["porch"], r, 0.004)
            for k in range(8):
                bx("wh_path", (dx + 0.05 * S(k), 2.10 + 1.15 * k, -0.155), (1.15, 1.08, 0.05), m["conc_"], r, 0.012)
            q = random.Random(8)
            for x, y, s in ((-2.7, 6.4, 1.0), (3.4, 7.4, 1.2), (-3.3, 9.6, 1.3), (2.9, 11.0, 1.0)):
                for k in range(5):
                    o = CN.heap("wh_hdg", m["hedge"], r, (x + q.uniform(-0.8, 0.8), y + q.uniform(-0.4, 0.4), 0.2), (0.6 * s, 0.5 * s, 0.7 * s), k)
        self.garden.parent = r
        self.lamp = BZ.lamp("wh_lamp", "POINT", (1, 1, 1), 0.0, 0.05)
        self.set(False)

    def set(self, on, door=0.0):
        """door: 0 shut … 1 wide open (it swings towards me)."""
        self.root.location.z = 0 if on else -500
        if self.kind == "old":
            self.over.root.location.z = 0 if on else -500
            self.over.set(0.0)
        self.leaf.rotation_euler.z = -1.62 * door


def picture(name, file, k=1.0):
    """A photo that shines: what a screen shows."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    im, em, ou = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    im.image = bpy.data.images.load(str(Path(__file__).resolve().parents[2] / "assets/horror" / file), check_existing=True)
    nt.links.new(im.outputs["Color"], em.inputs["Color"]), nt.links.new(em.outputs[0], ou.inputs["Surface"])
    em.inputs["Strength"].default_value = k
    return m


class Ledge:
    """A shelf on the wall with a tin on it: the phone leans there. The place for its foot is the origin."""

    def __init__(self, m, at):
        r = self.root = H.empty("wj", None, at)
        self.at = V3(at)
        bx("wj_b", (0.10, 0.06, -0.014), (0.62, 0.24, 0.028), m["topx"], r, 0.005)
        lathe("wj_tin", [(0.0001, 0.0), (0.036, 0.0), (0.0375, 0.002), (0.0360, 0.004), (0.0360, 0.096), (0.0375, 0.098), (0.0375, 0.108), (0.0355, 0.110), (0.0001, 0.110)], m["cup"], r, (0.0, 0.072, 0.0), 40)
        for k, (x, y) in enumerate(((0.26, 0.05), (0.31, 0.07))):
            lathe("wj_jar", [(0.0001, 0.0), (0.024, 0.0), (0.027, 0.006), (0.027, 0.060), (0.021, 0.072), (0.021, 0.082), (0.0001, 0.082)], m["china"], r, (x, y, 0), 30)

    def set(self, on):
        self.root.location = self.at if on else self.at + V3((0, 0, -500))


class Mobile:
    """The phone that keeps watch: it leans on a tin on the shelf, its picture is the hall."""

    def __init__(self, m, shot):
        r = self.root = H.empty("wm")
        bx("wm_body", (0, 0, 0.074), (0.0715, 0.0085, 0.148), m["phoneb"], r, 0.0036)
        BL.sheet("wm_pic", [[V3((-0.0325, -0.0047, 0.005)), V3((0.0325, -0.0047, 0.005))], [V3((-0.0325, -0.0047, 0.143)), V3((0.0325, -0.0047, 0.143))]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], shot, r)
        self.dot = K.disc("wm_dot", 0.0022, m["osdr"], r, 0, 0.0003, 20)
        self.dot.matrix_local = tr((-0.0262, -0.0050, 0.1345)) @ rot(PI / 2, 4, "X")
        self.set()

    def set(self, M=None, rec=True):
        self.root.matrix_world = FAR if M is None else M
        self.dot.hide_render = not rec


class Osd:
    """What the phone writes over its picture. It hangs in front of the lens. set(cam matrix, lens, seconds)."""

    def __init__(self, m):
        r = self.root = H.empty("wo")
        self.t = K.text("wo_t", "00:00", 0.040, m["osd"], (0.0, 0.420, 0), (0, 0, 0), r, 0, INTER)
        self.d = K.disc("wo_d", 0.0085, m["osdr"], r, 0, 0.0002, 24)
        self.d.location = (-0.112, 0.420, 0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("wo_c", (sx * 0.232, sy * 0.455, 0), (0.044, 0.0035, 0.0002), m["osd"], r, 0), bx("wo_c", (sx * 0.2525, sy * 0.4355, 0), (0.0035, 0.0425, 0.0002), m["osd"], r, 0)
        for o in fam(r):
            if o.type != "EMPTY":
                o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.set()

    def set(self, M=None, ln=24.0, sec=0, on=True):
        self.root.matrix_world = FAR if M is None else M @ tr((0, 0, -0.5)) @ Matrix.Scale(0.5 * 36 / ln, 4)
        self.d.hide_render = not on
        self.t.data.body = f"{int(sec) // 3600:02d}:{int(sec) // 60 % 60:02d}:{int(sec) % 60:02d}"


# ---------------------------------------------------------------- the people of the village
class OldHead(RU.Head):
    """An old woman under a headscarf."""
    CLOTH = None

    def _hair(self, r, m, grey):
        import ulua as UL
        UL.HealHead._hair(self, r, m, grey)


class Vecina(RU.Lady):
    """Old, in a dark dress, a knitted shawl and a headscarf."""

    def __init__(self, m, name, shawl="knit_"):
        OldHead.CLOTH, OldHead.GOLD = m["shawlk"], m["coin"]
        real, RU.Head = RU.Head, OldHead
        try:
            super().__init__(name, dict(m, black=m["ash1"], sky=m["hands_"]), True, "black")
        finally:
            RU.Head = real
        self.rib.none()
        rs = []
        for j in range(44):
            u = j / 43
            row = []
            for i in range(161):
                q = -1 + 2 * i / 160
                a_ = PI / 2 + q * (PI * 0.95)
                fr = 0.5 + 0.5 * C(a_ + PI / 2)
                z = 1.366 - 0.030 * fr - (0.340 + 0.18 * (1 - fr) - 0.03 * fr) * u
                w, d, yc, _ = D.interp(RU.Lady.TAB, z)
                sd = abs(C(a_)) ** 2
                k = 0.013 + 0.020 * u + 0.008 * S(8 * q * PI + 1.6 * S(5 * u)) * u
                row.append((C(a_) * (w + k + 0.058 * sd * min(1, u * 3.0)), yc + S(a_) * (d + k + 0.005), z))
            rs.append(row)
        self.shawl = D.loft(name + "_shawl", rs, m[shawl], self.g.root, cap=False, closed=False)
        self.shawl.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        q, fr = random.Random(3), []
        for p in rs[-1]:
            for _ in range(2):
                dx, dy = q.gauss(0, 0.004), q.gauss(0, 0.004)
                fr.append([(p[0] + dx * v, p[1] + dy * v, p[2] + 0.004 - 0.050 * v) for v in (0, 0.33, 0.67, 1.0)])
        E.tubes(name + "_fringe", fr, 0.0012, m[shawl], self.g.root, 5)
        self.h.root.location.z -= 0.026

    def objs(self):
        out = [o for q in (self.g.root, *self.g.legs) for o in fam(q)]
        for a in getattr(self.g, "arms", []):
            for q in (a if isinstance(a, (list, tuple)) else (a,)):
                q = getattr(q, "root", q)
                if hasattr(q, "children"):
                    out += fam(q)
        for h in self.g.hands:
            out += fam(h.root)
        seen = {}
        for o in out:
            if o.type != "EMPTY":
                seen[o.name] = o
        return list(seen.values())


class Spoons:
    """Two wooden spoons from her kitchen, held crosswise. The origin is where they cross; the long one stands along +Z."""

    def __init__(self, m):
        r = self.root = H.empty("wn")
        for L, a, z in ((0.40, 0.0, 0.0), (0.27, PI / 2, 0.0)):
            e = H.empty("wn_n", r, (0, -0.0095 if a else 0.0, z))
            e.rotation_euler = (0, a, 0)
            lathe("wn_s", [(0.0001, -L * 0.60), (0.0060, -L * 0.60 + 0.002), (0.0070, -L * 0.60 + 0.010), (0.0058, -L * 0.25), (0.0052, L * 0.24), (0.0070, L * 0.30)], m["spoon"], e, n=20)
            o = lathe("wn_b", [(0.0001, -0.036), (0.012, -0.031), (0.022, -0.016), (0.0255, 0.004), (0.021, 0.022), (0.011, 0.031), (0.0001, 0.034)], m["spoon"], e, n=32)
            o.matrix_local = tr((0, 0, L * 0.30 + 0.034)) @ Matrix.Diagonal((1, 0.30, 1, 1))
        self.set()

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


class Dead:
    """Who carries the candles. Only what mirrors can see them: no camera ray, no shadow. Three people are built, the others are their doubles a few steps behind."""

    def __init__(self, m, n=6):
        self.a = TI.Logger(dict(m, skinm=m["hands_"]), "wd1", 1.06, "ash1", "ash2", "cap", "ash2", "ashh", 0.25, 21, 2600)
        self.b = TI.Logger(dict(m, skinm=m["hands_"]), "wd2", 1.00, "ash2", "ash1", "felt", "felt", "ashh", 1.0, 34, 3200)
        self.v = Vecina(m, "wd3", "shawlk")
        self.src = [self.a.parts(), self.v.objs(), self.b.parts()]
        self.src = [[o for o in q if o.type != "EMPTY"] for q in self.src]
        self.cl = []
        for k in range(3, n):
            q = []
            for o in self.src[k % 3]:
                c = bpy.data.objects.new("wdc", o.data)
                bpy.context.scene.collection.objects.link(c)
                for md in o.modifiers:
                    if md.type in ("SUBSURF", "SOLIDIFY", "REMESH", "SMOOTH"):
                        w = c.modifiers.new(md.name, md.type)
                        for p in ("levels", "render_levels", "thickness", "offset", "voxel_size", "mode", "use_smooth_shade", "factor", "iterations"):
                            if hasattr(md, p):
                                setattr(w, p, getattr(md, p))
                q.append(c)
            self.cl.append(q)
        for o in [o for q in (*self.src, *self.cl) for o in q]:
            o.visible_camera = o.visible_shadow = o.visible_diffuse = False
        self.n = n
        self.hide()

    def hide(self):
        self.a.hide(), self.b.hide(), self.v.hide()
        for q in self.cl:
            for o in q:
                o.hide_render = o.hide_viewport = True

    def set(self, P, t, step):
        """P: (x, y, turn) of everybody, step: metres walked. Returns where their candles stand (matrices)."""
        out = []
        for k, (x, y, a) in enumerate(P[:3]):
            M = tr((x, y, 0)) @ rot(a, 4, "Z")
            g = (self.a, self.v, self.b)[k]
            G = M @ V3((-0.02, -0.30 if k != 1 else -0.25, 0.94 if k != 1 else 0.88))
            up = M.to_3x3()
            h = g.hands[0] if k != 1 else g.g.hands[0]
            gr = fist(h, G, (0, 0, 1), up @ V3((0.50, -0.86, 0)), h.s if hasattr(h, "s") else 1)
            if k != 1:
                g.walk(M, step + 0.4 * k, nod=0.02, arms=(gr, None)) if False else g.pose(M, hands=(gr, None), feet=((-0.085, 0.10 * S(4 * step + k), 0, 0), (0.085, -0.10 * S(4 * step + k), 0, 0)), nod=0.05)
                g.look(0.0, 0.02, 0.85, 0.0)
            else:
                g.pose(M, hands=(gr, None), nod=0.08, lids=0.75)
            out.append(tr(G))
        bpy.context.view_layer.update()
        for k in range(3, min(len(P), self.n)):
            x, y, a = P[k]
            s = k % 3
            x0, y0, a0 = P[s]
            R = tr((x, y, 0)) @ rot(a - a0, 4, "Z") @ tr((-x0, -y0, 0))
            for o, c in zip(self.src[s], self.cl[k - 3]):
                c.hide_render = c.hide_viewport = o.hide_render
                c.matrix_world = R @ o.matrix_world
            out.append(R @ out[s])
        return out


# ---------------------------------------------------------------- outside
PUD = (0.10, 5.3, 1.45, 2.15)                                   # the puddle: middle, half its width, half its length
WATER = -0.014


def lz(x, y):
    """How high the lane is (arrays, x from the middle of the lane)."""
    q = ((x - PUD[0]) / PUD[2]) ** 2 + ((y - PUD[1]) / PUD[3]) ** 2
    n = V.nz(np.ravel(x), np.ravel(y), 0.8).reshape(np.shape(x))
    k = V.nz(np.ravel(x) * 1.0 + 9, np.ravel(y), 2.4).reshape(np.shape(x))
    return 0.020 + 0.018 * n + 0.05 * np.clip((np.abs(x) - 1.7) / 0.8, 0, 1) ** 2 - 0.085 / (1 + np.exp(np.clip((q - 1 + 0.45 * k) * 5.0, -40, 40)))


class Lane:
    """Granite houses, low walls, a stone cross at the fork, a granary on legs, standing water."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("wl", None, (LX, 0, 0))
        left = lambda y, x=-2.75: tr((LX + x, y, 0)) @ rot(PI / 2, 4, "Z")    # noqa: E731
        right = lambda y, x=2.75: tr((LX + x, y, 0)) @ rot(-PI / 2, 4, "Z")    # noqa: E731
        self.h = [BZ.House(20, m, left(4.0), 3, 1.1, (-1.2,)), BZ.House(21, m, right(10.4), 5, -1.2, (1.0,)), BZ.House(22, m, left(14.4), 8, -1.3, (0.9,)), BZ.House(23, m, right(19.0), 11, 1.2, (-1.1,)), BZ.House(24, m, left(22.6), 14, 1.1, (-1.2,)),
                  BZ.House(25, m, right(28.4), 17, -1.2, (1.0,))]
        for h in self.h:
            b = h.gm.node_tree.nodes["Principled BSDF"].inputs if "Principled BSDF" in h.gm.node_tree.nodes else None
            if b:
                b["Emission Color"].default_value = (0.62, 0.84, 1.0, 1)
            for o in h.li:
                o.data.color = (0.62, 0.84, 1.0)
        g = lambda u, v: (-16 + 32 * u, -14 + 74 * v, lz(-16 + 32 * u, -14 + 74 * v))    # noqa: E731
        self.ground = V.grid("wl_far", 170, 300, g, m["lane"])
        near = lambda u, v: (-2.3 + 4.6 * u, 1.0 + 9.0 * v, lz(-2.3 + 4.6 * u, 1.0 + 9.0 * v) + 0.002)    # noqa: E731
        self.near = V.grid("wl_near", 230, 420, near, m["lane"])
        self.pool = V.grid("wl_pool", 2, 2, lambda u, v: (-2.0 + 4.2 * u, 2.4 + 5.8 * v, 0 * u + WATER), m["pool"])
        self.ground.parent = self.near.parent = self.pool.parent = r
        rocks = [D.rock_mesh(random.Random(70 + k), m["quoin"] if k == 1 else m["rubble"], 0.80) for k in range(5)]
        for s, spans in ((-1, ((-9.0, 1.2), (6.8, 11.5), (17.3, 19.8), (25.4, 38.0))), (1, ((-9.0, 1.4), (4.6, 7.5), (13.3, 16.2), (21.8, 25.6), (31.3, 40.0)))):
            for y0, y1 in spans:
                n0 = {o.name for o in bpy.data.objects if o.name.startswith("z_wallst")}
                BZ.Lane._wall(self, s, y0, y1, rng, rocks)
                for o in [o for o in bpy.data.objects if o.name.startswith("z_wallst") and o.name not in n0]:
                    o.name, o.parent = "wl_ws", r
                    o.location.x += 0.22 * s
                for k in range(int((y1 - y0) * 3.0)):           # moss on the top of it, ferns at its foot
                    y = rng.uniform(y0, y1)
                    o = CN.heap("wl_moss", m["moss_"], r, (s * (2.64 + rng.uniform(-0.12, 0.10)), y, rng.uniform(0.86, 0.98)), (rng.uniform(0.10, 0.22), rng.uniform(0.14, 0.34), rng.uniform(0.04, 0.08)), k)
        ferns = [D.fern(random.Random(5 + k), m["fern"]) for k in range(2)]
        for k in range(46):
            s = rng.choice((-1, 1))
            y = rng.uniform(-7, 34)
            o = bpy.data.objects.new("wl_fern", ferns[k % 2])
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.rotation_euler, o.scale = r, (s * rng.uniform(2.18, 2.42), y, 0.03), (0, 0, rng.uniform(0, 6)), [rng.uniform(0.35, 0.65)] * 3
        T_ = [E.thorn(random.Random(40 + k), m["bark"]) for k in range(2)]
        for k, (x, y, s) in enumerate(((-4.6, 8.4, 1.6), (4.8, 5.0, 1.5), (-4.6, 18.4, 1.7), (4.9, 14.6, 1.7), (-5.0, 27.6, 1.9), (5.0, 24.0, 1.8), (-4.6, -2.6, 1.5))):
            o = D.put(T_[k % 2], x, y, -0.05, s, 1.7 * k)
            o.name, o.parent = "wl_tree", r
        self._cruceiro(m, (-1.72, 9.2, 0.03)), self._horreo(m, (4.9, -1.3, 0.0))
        self.set(False)

    def _cruceiro(self, m, at):
        e = H.empty("wl_cr", self.root, at)
        e.rotation_euler = (0, 0, 0.10)
        for k, (w, h) in enumerate(((1.00, 0.17), (0.72, 0.17), (0.48, 0.20))):
            bx("wl_cs", (0, 0, 0.17 * k + h / 2), (w, w, h), m["quoin"], e, 0.03)
        D.loft("wl_cc", [[(C(a) * q, S(a) * q, z) for a in [PI / 8 + 2 * PI * i / 8 for i in range(8)]] for z, q in ((0.54, 0.115), (0.60, 0.115), (0.62, 0.092), (2.30, 0.075), (2.32, 0.100), (2.40, 0.135), (2.50, 0.150), (2.53, 0.110))], m["quoin"], e)
        bx("wl_cx", (0, 0, 2.92), (0.115, 0.10, 0.82), m["quoin"], e, 0.02), bx("wl_cx", (0, -0.002, 3.04), (0.54, 0.096, 0.115), m["quoin"], e, 0.02)
        q = random.Random(2)
        for k in range(16):
            a = q.uniform(0, 2 * PI)
            w = (0.46, 0.33, 0.21)[k % 3]
            CN.heap("wl_cm", m["moss_"], e, (C(a) * w, S(a) * w, 0.17 * (k % 3 + 1)), (q.uniform(0.05, 0.12), q.uniform(0.05, 0.12), 0.025), k)

    def _horreo(self, m, at):
        """The granary: a narrow house on six stone legs."""
        e = H.empty("wl_ho", self.root, at)
        for x in (-0.55, 0.55):
            for y in (-1.7, 0, 1.7):
                D.loft("wl_hl", [[(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / 10 for i in range(10)]] for z, q in ((0, 0.17), (1.10, 0.12), (1.11, 0.33), (1.19, 0.31), (1.20, 0.1))], m["quoin"], e)
        bx("wl_hb", (0, 0, 1.30), (1.45, 4.3, 0.20), m["quoin"], e, 0.02), bx("wl_hb", (0, 0, 2.62), (1.45, 4.3, 0.12), m["quoin"], e, 0.02)
        for x in (-0.66, 0.66):
            for k in range(30):
                bx("wl_hs", (x, -2.05 + 0.1414 * k, 1.98), (0.04, 0.115, 1.20), m["slats"], e, 0)
        for y in (-2.08, 2.08):
            bx("wl_he", (0, y, 1.98), (1.36, 0.12, 1.20), m["quoin"], e, 0.02)
        E.solid("wl_hr", [(-0.92, -2.3, 2.66), (0, -2.3, 3.28), (0.92, -2.3, 2.66), (-0.92, 2.3, 2.66), (0, 2.3, 3.28), (0.92, 2.3, 2.66)], [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1), (3, 4, 5), (0, 3, 5, 2)], m["slate"], e, False)

    def set(self, on, lit=(0,) * 6, t=0.0):
        self.root.location.z = 0 if on else -500
        for k, h in enumerate(self.h):
            h.root.location.z = 0 if on else -500
            h.set(0.0)
            h.gb.inputs["Emission Strength"].default_value = 1.1 * lit[k] if on else 0.0
            for o in h.li:
                o.data.energy = 7.0 * lit[k] if on else 0.0
        self.m["poolW"].default_value = 0.35 * t


class Porta:
    """A neighbour's door from the lane: a granite front in the plane y = 0 at GX, I look along +Y. Dark inside."""

    def __init__(self, m):
        r = self.root = H.empty("wg", None, (GX, 0, 0))
        hw, th = 0.47, 0.42
        for a, b, c, d in ((-3.4, -hw, -0.2, 3.4), (hw, 3.4, -0.2, 3.4), (-hw, hw, 1.96, 3.4)):
            bx("wg_wall", ((a + b) / 2, th / 2, (c + d) / 2), (b - a, th, d - c), m["granite"], r, 0)
        q, z, j = random.Random(4), 0.0, 0
        while z < 1.94:
            h = min(1.96 - z, q.uniform(0.26, 0.36))
            for s in (-1, 1):
                b = 0.36 if (j + (s > 0)) % 2 else 0.22
                bx("wg_q", (s * (hw + b / 2), 0.0, z + h / 2), (b, 0.06, h - 0.012), m["quoin"], r, 0.012)
            z, j = z + h, j + 1
        bx("wg_q", (0, 0.0, 2.10), (2 * hw + 0.66, 0.08, 0.27), m["quoin"], r, 0.014)
        bx("wg_step", (0, -0.22, 0.04), (1.25, 0.46, 0.13), m["quoin"], r, 0.02)
        bx("wg_floor", (0, 1.8, 0.05), (3.2, 3.4, 0.06), m["boardy"], r, 0), bx("wg_back", (0, 3.0, 1.4), (3.4, 0.1, 3.0), m["limed"], r, 0), bx("wg_ceil", (0, 1.8, 2.5), (3.4, 3.4, 0.06), m["limed"], r, 0)
        for s in (-1, 1):
            bx("wg_side", (s * 1.6, 1.8, 1.3), (0.1, 3.4, 2.8), m["limed"], r, 0)
        self.leaf = H.empty("wg_leaf", r, (-hw + 0.004, 0.20, 0.09))
        for k in range(5):
            w = (2 * hw - 0.01) / 5
            bx("wg_brd", (w * (k + 0.5), 0, 0.93), (w - 0.005, 0.042, 1.86), m["doorz"], self.leaf, 0.004)
        for z in (0.34, 1.52):
            bx("wg_hin", (0.36, -0.024, z), (0.66, 0.008, 0.045), m["iron"], self.leaf, 0.002)
        lathe("wg_ring", [(0.0001, 0.012), (0.020, 0.010), (0.024, 0.0), (0.0001, 0.0)], m["iron"], self.leaf, (0.80, -0.022, 1.00), 24).rotation_euler = (PI / 2, 0, 0)
        B.torus("wg_rg", 0.034, 0.005, 0.0, m["iron"], self.leaf).matrix_local = tr((0.80, -0.036, 0.968)) @ rot(PI / 2, 4, "X")
        self.ground = V.grid("wg_g", 80, 80, lambda u, v: (-4 + 8 * u, -6 + 6.1 * v, 0.010 * V.nz(np.ravel(u) * 9, np.ravel(v) * 9, 0.9).reshape(np.shape(u)) - 0.03), m["lane"])
        self.ground.parent = r
        for k, (x, s) in enumerate(((-0.95, 0.5), (1.15, 0.6), (-1.7, 0.45), (2.0, 0.5))):
            o = bpy.data.objects.new("wg_fern", D.fern(random.Random(31 + k), m["fern"]))
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.scale = r, (x, -0.10, 0.0), (s, s, s)
        self.set(False)

    def set(self, on, door=1.0):
        """door: 1 wide open (it swings into the house) … 0 shut."""
        self.root.location.z = 0 if on else -500
        self.leaf.rotation_euler.z = 1.60 * door

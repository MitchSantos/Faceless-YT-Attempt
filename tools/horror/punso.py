"""punso.py: the world of EP67, the anthill with a light on (after the nuno sa punso, the old man of the mound, Philippines).
Two worlds. The path: one unit is a nuno's metre, seven of them make one of mine (F). The village: ordinary metres; there somebody
stands over us for whom sixteen of ours make one (G). Warm yellow light means that somebody is home.
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import basso as BS
import belle as BL
import bengal as B
import birch as BI
import boskop as BK
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import hag as H
import hameln as HA
import hunan as HU
import khlong as KH
import koi as KO
import mere as ME
import rehe as RH
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
F, G = 7.0, 16.0
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show


def scl(k):
    return Matrix.Diagonal((k, k, k, 1))


# ---------------------------------------------------------------- materials
def soil(name, a1, a2, g1, g2, k=1.0, grit=21.0):
    """Trodden earth where the mesh says `road` = 1, darker ground under the grass where it says 0. k: how large the pattern is."""
    m = D.mat(name, a1, 1.0, a2, 2.6 / k, 0.6)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p, tc = nt.nodes["Principled BSDF"], nt.nodes["Texture Coordinate"].outputs["Object"]
    src = p.inputs["Base Color"].links[0].from_socket
    at, mx, ns, rp, f1, f2, mu, n2, bp = N("Attribute"), N("MixRGB"), N("TexNoise"), N("ValToRGB"), N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("TexNoise"), N("Bump")
    at.attribute_name = "road"
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.3 / k, 9
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.35, 0.68
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*g1, 1), (*g2, 1)
    ln(tc, ns.inputs["Vector"]), ln(ns.outputs["Fac"], rp.inputs[0])
    ln(at.outputs["Fac"], mx.inputs[0]), ln(rp.outputs[0], mx.inputs[1]), ln(src, mx.inputs[2])
    f1.inputs["Scale"].default_value, f1.inputs["Detail"].default_value = grit / k, 12
    f2.color_ramp.elements[0].position, f2.color_ramp.elements[1].position = 0.36, 0.66
    f2.color_ramp.elements[0].color, f2.color_ramp.elements[1].color = (0.50, 0.48, 0.46, 1), (1.28, 1.24, 1.18, 1)
    mu.blend_type, mu.inputs[0].default_value = "MULTIPLY", 1.0
    ln(tc, f1.inputs["Vector"]), ln(f1.outputs["Fac"], f2.inputs[0]), ln(mx.outputs[0], mu.inputs[1]), ln(f2.outputs[0], mu.inputs[2]), ln(mu.outputs[0], p.inputs["Base Color"])
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 30 / k, 10
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.75, 0.02 * k
    ln(tc, n2.inputs["Vector"]), ln(n2.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


def cracked(name, a, b, dark, sc=30.0, width=0.055, depth=0.6, rough=0.95, dist=0.004):
    """Mud that has dried: plates with dark seams between them."""
    m = D.mat(name, a, rough, b, sc * 0.35, 0.3)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p, tc = nt.nodes["Principled BSDF"], nt.nodes["Texture Coordinate"].outputs["Object"]
    src = p.inputs["Base Color"].links[0].from_socket
    vo, mr, mx, bp, n2, ad, wr = N("TexVoronoi"), N("MapRange"), N("MixRGB"), N("Bump"), N("TexNoise"), N("Math"), N("MixRGB")
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", sc
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = sc * 0.8, 6
    wr.inputs[0].default_value = 0.10 / max(1e-6, sc / 10)     # the seams wander
    ln(tc, wr.inputs[1]), ln(tc, n2.inputs["Vector"]), ln(n2.outputs["Color"], wr.inputs[2]), ln(wr.outputs[0], vo.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, width
    ln(vo.outputs["Distance"], mr.inputs["Value"])
    mx.inputs[1].default_value = (*dark, 1)
    ln(mr.outputs["Result"], mx.inputs[0]), ln(src, mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 1.0
    ln(mr.outputs["Result"], ad.inputs[0]), ln(n2.outputs["Fac"], ad.inputs[2])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = depth, dist
    ln(ad.outputs[0], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


def sawali(name, a, b, cell=0.045, ax="X"):
    """Walls of split bamboo, woven: over two, under two. ax: the axis the wall runs along."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, sx = N("TexCoord"), N("SeparateXYZ")
    ln(tc.outputs["Object"], sx.inputs[0])

    def op(k, x, y=None):
        q = N("Math")
        q.operation = k
        for i, v in enumerate((x, y)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                ln(v, q.inputs[i])
        return q.outputs[0]
    u, v = op("DIVIDE", sx.outputs[ax], cell), op("DIVIDE", sx.outputs["Z"], cell)
    fu, fv = op("FRACT", u), op("FRACT", v)
    st = op("FLOORED_MODULO", op("ADD", op("FLOOR", u), op("FLOOR", v)), 4.0)      # a twill runs up the wall
    lo = op("LESS_THAN", st, 1.5)
    su, sv = op("SINE", op("MULTIPLY", fu, PI)), op("SINE", op("MULTIPLY", fv, PI))
    hu = op("MULTIPLY", op("POWER", sv, 0.35), op("ADD", 0.72, op("MULTIPLY", 0.28, su)))      # a strip lying flat
    hv = op("MULTIPLY", op("POWER", su, 0.35), op("ADD", 0.72, op("MULTIPLY", 0.28, sv)))      # one standing up
    h = op("ADD", op("MULTIPLY", hu, lo), op("MULTIPLY", hv, op("SUBTRACT", 1.0, lo)))
    ns, rp, mu, mr, bp = N("TexNoise"), N("ValToRGB"), N("MixRGB"), N("MapRange"), N("Bump")
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 5.0, 8
    ln(tc.outputs["Object"], ns.inputs["Vector"]), ln(ns.outputs["Fac"], rp.inputs[0])
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.32, 0.70
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*b, 1), (*a, 1)
    mr.inputs["From Min"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.30, 0.22, 1.0
    sh = op("MULTIPLY", mr.outputs["Result"], op("ADD", 0.86, op("MULTIPLY", 0.14, lo)))
    ln(h, mr.inputs["Value"])
    mu.blend_type, mu.inputs[0].default_value = "MULTIPLY", 1.0
    ln(rp.outputs[0], mu.inputs[1]), ln(sh, mu.inputs[2]), ln(mu.outputs[0], p.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.006
    ln(h, bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.65, 0.3
    return m


def treadmat(name, a, b, cell=0.012):
    """The underside of a slipper: small raised diamonds, worn and dusty."""
    m = D.mat(name, a, 0.85, b, 9, 0.0)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p, tc = nt.nodes["Principled BSDF"], nt.nodes["Texture Coordinate"].outputs["Object"]
    src = p.inputs["Base Color"].links[0].from_socket
    mp, ck, mx, bp = N("Mapping"), N("TexChecker"), N("MixRGB"), N("Bump")
    mp.inputs["Rotation"].default_value, mp.inputs["Scale"].default_value = (0, 0, PI / 4), (1 / cell, 1 / cell, 0.001)
    ck.inputs["Scale"].default_value, ck.inputs["Color1"].default_value, ck.inputs["Color2"].default_value = 1.0, (1, 1, 1, 1), (0.34, 0.33, 0.32, 1)
    ln(tc, mp.inputs[0]), ln(mp.outputs[0], ck.inputs["Vector"])
    mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 1.0
    ln(src, mx.inputs[1]), ln(ck.outputs["Color"], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.9, 0.0015
    ln(ck.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


def stripy(name, cols, period, axis="Z"):
    return VD.stripes(name, cols, period, axis, 0.10, 0.0)


def mats():
    m = BT.mats()
    for k, v in BK.mats().items():
        m.setdefault(k, v)
    n, g = D.mat, Q.gloss
    cloth = lambda nm, a, b, sc=520, bu=0.15: n(nm, a, 0.92, b, sc, bu)    # noqa: E731
    wd = lambda nm, a, b, al, bu=0.4: U._wood(nm, a, b, al, 1.0, bu)    # noqa: E731
    m.update(
        soila=soil("ps_soila", (0.250, 0.142, 0.082), (0.165, 0.092, 0.054), (0.040, 0.044, 0.018), (0.090, 0.082, 0.034), F),
        soilb=soil("ps_soilb", (0.265, 0.168, 0.105), (0.180, 0.112, 0.070), (0.044, 0.050, 0.022), (0.098, 0.094, 0.042), 1.0),
        mud_=cracked("ps_mud", (0.225, 0.118, 0.062), (0.150, 0.078, 0.043), (0.052, 0.028, 0.017), 2.6, 0.035, 0.8, 0.97, 0.05), mudin=n("ps_mudin", (0.300, 0.165, 0.085), 1.0, (0.210, 0.112, 0.060), 3.0, 0.7),
        clays=cracked("ps_clays", (0.205, 0.112, 0.064), (0.152, 0.082, 0.047), (0.064, 0.034, 0.022), 62, 0.075, 0.45, 0.80, 0.0012), root_=n("ps_root", (0.390, 0.285, 0.170), 0.85, (0.270, 0.185, 0.105), 420), amberi_=g(n("ps_amber", (0.420, 0.190, 0.030), 0.15, (0.260, 0.100, 0.014), 300), 0.10, 0.7),
        blade=n("ps_blade", (0.070, 0.135, 0.030), 0.55, (0.036, 0.082, 0.020), 1.4, 0.1), blade2=n("ps_blade2", (0.150, 0.150, 0.048), 0.7, (0.092, 0.100, 0.032), 1.7, 0.1), leafy=g(n("ps_leafy", (0.050, 0.120, 0.034), 0.4, (0.028, 0.075, 0.024), 0.9, 0.2), 0.42, 0.4),
        dry_=n("ps_dry", (0.240, 0.135, 0.056), 0.8, (0.145, 0.080, 0.036), 3.0, 0.4), peb=n("ps_peb", (0.230, 0.205, 0.175), 0.8, (0.135, 0.120, 0.105), 2.2, 0.4), moss_=n("ps_moss", (0.070, 0.105, 0.026), 1.0, (0.040, 0.066, 0.018), 14, 0.9),
        twig=wd("ps_twig", (0.230, 0.140, 0.075), (0.130, 0.078, 0.044), "z"), plankz=wd("ps_plankz", (0.260, 0.155, 0.078), (0.145, 0.084, 0.044), "z"), plankx=wd("ps_plankx", (0.260, 0.155, 0.078), (0.145, 0.084, 0.044), "x"),
        bamz=wd("ps_bamz", (0.420, 0.300, 0.130), (0.300, 0.205, 0.085), "z", 0.15), bamx=wd("ps_bamx", (0.420, 0.300, 0.130), (0.300, 0.205, 0.085), "x", 0.15), bamy=wd("ps_bamy", (0.400, 0.285, 0.125), (0.280, 0.190, 0.080), "y", 0.15),
        sawx=sawali("ps_sawx", (0.400, 0.290, 0.150), (0.255, 0.172, 0.085)), sawy=sawali("ps_sawy", (0.400, 0.290, 0.150), (0.255, 0.172, 0.085), 0.045, "Y"), nipa=n("ps_nipa", (0.225, 0.158, 0.092), 1.0, (0.120, 0.082, 0.050), 24, 1.0),
        nipai=n("ps_nipai", (0.200, 0.140, 0.080), 1.0, (0.110, 0.076, 0.046), 30, 0.8), ptrunk=n("ps_ptrunk", (0.135, 0.108, 0.082), 0.95, (0.072, 0.058, 0.046), 9, 0.6), pfrond=n("ps_pfrond", (0.050, 0.092, 0.026), 0.6, (0.028, 0.056, 0.017), 3),
        rred=g(n("ps_rred", (0.560, 0.030, 0.026), 0.5, (0.450, 0.022, 0.020), 30, 0.03), 0.42, 0.4), rbrown=g(n("ps_rbrown", (0.120, 0.066, 0.036), 0.6, (0.080, 0.044, 0.025), 22, 0.1), 0.50, 0.3), rblue=g(n("ps_rblue", (0.030, 0.150, 0.470), 0.5, (0.022, 0.110, 0.370), 30, 0.03), 0.42, 0.4),
        rgreen=g(n("ps_rgreen", (0.120, 0.270, 0.130), 0.5, (0.090, 0.210, 0.100), 30, 0.03), 0.42, 0.4), rwhite=g(n("ps_rwhite", (0.640, 0.620, 0.570), 0.5, (0.540, 0.520, 0.470), 30, 0.03), 0.42, 0.4),
        tredr=treadmat("ps_tredr", (0.230, 0.022, 0.020), (0.150, 0.026, 0.020)), tredb=treadmat("ps_tredb", (0.150, 0.092, 0.056), (0.085, 0.056, 0.038)), oldsk=n("ps_oldsk", (0.255, 0.145, 0.088), 0.6, (0.180, 0.098, 0.060), 34, 0.25),
        camisa=cloth("ps_camisa", (0.185, 0.150, 0.075), (0.140, 0.112, 0.055), 300, 0.35), neighb=cloth("ps_neighb", (0.090, 0.190, 0.330), (0.070, 0.155, 0.280), 420, 0.12), rustp=cloth("ps_rustp", (0.150, 0.062, 0.036), (0.105, 0.042, 0.026), 300, 0.35), tee=cloth("ps_tee", (0.330, 0.420, 0.330), (0.285, 0.370, 0.285), 520, 0.12), mytee=cloth("ps_mytee", (0.560, 0.530, 0.450), (0.480, 0.450, 0.375), 520, 0.12),
        strip=stripy("ps_strip", ((0.600, 0.560, 0.450), (0.560, 0.215, 0.045)), 0.075), shorts_=cloth("ps_shorts", (0.105, 0.120, 0.090), (0.078, 0.090, 0.068), 380, 0.3), greyt=cloth("ps_greyt", (0.140, 0.125, 0.105), (0.095, 0.085, 0.072), 300, 0.4),
        capm=g(BI._metal(n("ps_capm", (0.560, 0.460, 0.250), 0.35, (0.420, 0.330, 0.170), 30, 0.1), 0.7), 0.34, 0.5), capin=g(n("ps_capin", (0.600, 0.580, 0.520), 0.4, (0.500, 0.480, 0.420), 20), 0.35, 0.4), brice=g(n("ps_brice", (0.030, 0.012, 0.024), 0.3, (0.012, 0.006, 0.012), 90, 0.05), 0.24, 0.6),
        nleaf=g(n("ps_nleaf", (0.070, 0.190, 0.040), 0.4, (0.045, 0.130, 0.028), 6.0, 0.2), 0.36, 0.5), icec=iceblock("ps_ice"), icew=n("ps_icew", (0.80, 0.86, 0.90), 0.4, (0.66, 0.76, 0.84), 5, 0.3), string=n("ps_string", (0.400, 0.340, 0.230), 0.95, (0.300, 0.250, 0.165), 90, 0.4),
        net_=KO._net("ps_net", 0.16), sheet_=cloth("ps_sheet", (0.330, 0.345, 0.360), (0.270, 0.285, 0.300), 260, 0.2), board_=n("ps_board", (0.420, 0.330, 0.215), 0.95, (0.350, 0.270, 0.175), 8, 0.3), paint_=n("ps_paint", (0.050, 0.090, 0.180), 0.7, (0.038, 0.070, 0.145), 20), dark_=n("ps_dark", (0.010, 0.009, 0.008), 1.0),
        frame_=wd("ps_frame", (0.140, 0.070, 0.034), (0.080, 0.040, 0.021), "x"),
    )
    m["film"], m["filmk"] = Q.pane("ps_film", 0.12)
    for k, c, e in (("home", (1.0, 0.56, 0.18), 2.2), ("homed", (1.0, 0.50, 0.15), 0.9), ("bulb_", (1.0, 0.70, 0.36), 6.0)):
        m[k], b = V.emit("ps_" + k, c, e)
        m[k + "k"] = b.inputs["Emission Strength"]
    m["mosses"] = m["moss_"]
    ic = m["icec"].node_tree.nodes["Principled BSDF"]           # light goes through it
    ic.inputs["Transmission Weight"].default_value, ic.inputs["IOR"].default_value = 0.62, 1.12
    ic.inputs["Emission Color"].default_value, ic.inputs["Emission Strength"].default_value = (0.45, 0.68, 0.95, 1), 0.05
    return m


# ---------------------------------------------------------------- the path (one unit is a nuno's metre)
def way(y):
    """Where the middle of the path runs."""
    y = np.asarray(y, float)
    return 0.7 * np.sin(y * 0.062) * np.clip(np.abs(y) / 12 - 0.35, 0, 1) * 2.2


def lay(x, y):
    """The height of the ground, and how much of it is path."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    q = np.abs(x - way(y)) + 0.9 * V.nz(x, y, 0.16, 4.0) + 0.35 * V.nz(x, y, 0.7, 9.0)
    r = 1 - np.clip((q - 4.6) / 1.3, 0, 1)
    r = r * r * (3 - 2 * r)
    z = 0.55 * (1 - r) * np.clip((q - 4.0) / 5, 0, 1) + 0.10 * V.nz(x, y, 0.30, 2.0) + 0.05 * V.nz(x, y, 1.1, 6.0) - 0.10 * r * np.clip(1 - np.abs(q) / 4.6, 0, 1)
    near = np.exp(-((x / 5.0) ** 2 + ((y + 1.5) / 5.5) ** 2) ** 2)      # level in front of the door
    return z * (1 - 0.88 * near), r


def lz(x, y):
    return float(lay(np.array([x]), np.array([y]))[0][0])


def tuft(rng, m, n, h, spread=0.35, wide=0.05):
    """Grass as it looks from below: each blade folded along its middle, bent over."""
    bm = bmesh.new()
    for _ in range(n):
        a, L = rng.uniform(0, 2 * PI), h * rng.uniform(0.45, 1.1)
        d, sd = V3((C(a), S(a), 0)), V3((-S(a), C(a), 0))
        p, ang, w0, last = d * rng.uniform(0, spread) + V3((0, 0, -0.05)), rng.uniform(1.15, 1.52), wide * rng.uniform(0.6, 1.25), None
        bend = rng.uniform(0.02, 0.16)
        for j in range(9):
            u = j / 8
            w = w0 * (1 - u ** 1.7) * (0.6 + 0.4 * min(1, u * 5)) + 0.002
            t = d * C(ang) + V3((0, 0, S(ang)))
            up = sd.cross(t)
            cur = [bm.verts.new(p - sd * w + up * 0.45 * w), bm.verts.new(p), bm.verts.new(p + sd * w + up * 0.45 * w)]
            if last:
                bm.faces.new((last[0], last[1], cur[1], cur[0])), bm.faces.new((last[1], last[2], cur[2], cur[1]))
            last = cur
            p = p + t * (L / 8)
            ang -= bend * (0.5 + 1.6 * u)
    me = bpy.data.meshes.new("ps_tuft")
    bm.to_mesh(me), bm.free()
    me.materials.append(m)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return me


def broad(rng, m, n=6, h=1.6):
    """A weed with round leaves on stalks."""
    bm = bmesh.new()
    for i in range(n):
        a = i * 2.4 + rng.uniform(-0.4, 0.4)
        d, sd, L = V3((C(a), S(a), 0)), V3((-S(a), C(a), 0)), h * rng.uniform(0.55, 1.05)
        P = [d * (0.05 + 0.55 * L * u ** 1.6) + V3((0, 0, L * (u - 0.18 * u * u))) for u in np.linspace(0, 1, 8)]
        for p, q in zip(P, P[1:]):
            bm.faces.new([bm.verts.new(v) for v in (p - sd * 0.018, p + sd * 0.018, q + sd * 0.014, q - sd * 0.014)])
        r, tip = 0.40 * h * rng.uniform(0.6, 1.0), P[-1]
        t = (d * 0.92 + V3((0, 0, rng.uniform(-0.45, 0.15)))).normalized()
        up = sd.cross(t)
        rows = []
        for u in np.linspace(0, 1, 10):
            w = r * 0.62 * S(PI * min(1, 0.10 + 0.90 * u)) ** 0.7 * (1.12 - 0.4 * u)
            rows.append([bm.verts.new(tip + t * (r * 1.6 * u - 0.1 * r) + sd * (w * v) + up * (0.22 * w * abs(v) - 0.30 * r * u * u + 0.02 * r * S(9 * u + 5 * v))) for v in (-1, -0.5, 0, 0.5, 1)])
        for A, B_ in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((A[k], A[k + 1], B_[k + 1], B_[k]))
    me = bpy.data.meshes.new("ps_broad")
    bm.to_mesh(me), bm.free()
    me.materials.append(m)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return me


def dryleaf(rng, m, L=1.1):
    """One curled leaf that has fallen."""
    bm, rows = bmesh.new(), []
    a, b = rng.uniform(0.5, 1.4), rng.uniform(-0.5, 0.5)
    for u in np.linspace(0, 1, 9):
        w = L * 0.26 * S(PI * min(1, 0.06 + 0.94 * u)) ** 0.8
        rows.append([bm.verts.new((w * v, L * (u - 0.5), 0.03 + 0.5 * a * w * v * v + 0.10 * L * a * (2 * u - 1) ** 2 + b * w * v * u * 0.6)) for v in np.linspace(-1, 1, 7)])
    for A, B_ in zip(rows, rows[1:]):
        for k in range(6):
            bm.faces.new((A[k], A[k + 1], B_[k + 1], B_[k]))
    me = bpy.data.meshes.new("ps_dryl")
    bm.to_mesh(me), bm.free()
    me.materials.append(m)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return me


MT = ((0.0, 3.05), (0.25, 2.62), (0.7, 2.34), (1.4, 2.08), (2.2, 1.78), (3.0, 1.38), (3.6, 0.98), (4.1, 0.55), (4.38, 0.24), (4.46, 0.0))
DW, DH = 0.46, 1.62                                             # half the width of the door, and its height


def skinof(th, z, seed=3.0):
    """How far the mound reaches in direction th at height z."""
    th, z = np.asarray(th, float), np.asarray(z, float)
    r = np.interp(z, [a for a, _ in MT], [b for _, b in MT])
    c, s = np.cos(th), np.sin(th)
    n1 = np.array([noise.noise((a * 1.1, b * 1.1, q * 0.55 + seed)) for a, b, q in zip(c, s, z)])
    n2 = np.array([noise.noise((a * 3.2, b * 3.2, q * 1.5 + seed)) for a, b, q in zip(c, s, z)])
    n3 = np.array([noise.noise((a * 8.5, b * 8.5, q * 3.6 + seed)) for a, b, q in zip(c, s, z)])
    k = np.clip(r / 1.2, 0, 1)
    return r + k * (0.42 * n1 + 0.20 * np.abs(n2) + 0.075 * n3)


def front(x, z):
    """The y of the mound's skin at the front, above x."""
    th = -PI / 2
    for _ in range(8):
        r = float(skinof([th], [z])[0])
        th = -PI / 2 + math.asin(max(-0.98, min(0.98, x / max(0.05, r))))
    r = float(skinof([th], [z])[0])
    return V3((r * C(th), r * S(th), z)), th


class Punso:
    """The mound. set(day): by day it is a heap of earth; by night there is a door, a lamp over it, two windows, washing on a line.
    set(day, door 0..1, light 0..1, who 0..1, t)."""

    def __init__(self, m, rng):
        self.m = m
        r0 = self.root = H.empty("pu")
        nt, nz = 300, 150

        def body(name, hole):
            th, zz = np.meshgrid(np.linspace(-PI / 2 - PI, -PI / 2 + PI, nt), 4.46 * np.linspace(0, 1, nz) ** 0.92)
            th, zz = th.ravel(), zz.ravel()
            r = skinof(th, zz)
            x, y = r * np.cos(th), r * np.sin(th)
            if hole:
                w = DW + 0.03
                top = DH - 0.42 + np.sqrt(np.clip(0.42 ** 2 - (np.abs(x) * 0.42 / w) ** 2, 0, None))
                inn = (np.abs(x) < w) & (zz < top + 0.02) & (y < 0)
                y = np.where(inn, y + 1.35, y)
            i = np.arange(nt * nz).reshape(nz, nt)
            q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            return E.solid(name, np.stack([x, y, zz - 0.02], 1), q, m["mud_"], r0)
        self.nightb, self.dayb = body("pu_body", True), body("pu_dayb", False)
        n = self.n = H.empty("pu_night", r0)
        d = self.d = H.empty("pu_dayo", r0)
        y0 = front(0.0, 0.9)[0].y
        self.y0 = y0
        # the room behind the door: a lit wall, a shelf with cups, a peg with a hat
        bx("pu_back", (0, y0 + 1.33, 0.85), (1.3, 0.04, 1.8), m["mudin"], n, 0.0)
        for s in (-1, 1):
            bx("pu_side", (s * 0.50, y0 + 0.80, 0.85), (0.04, 1.15, 1.75), m["mudin"], n, 0.0)
        bx("pu_ceil", (0, y0 + 0.80, 1.66), (1.1, 1.15, 0.04), m["mudin"], n, 0.0)
        bx("pu_shelf", (0.02, y0 + 1.22, 1.02), (0.74, 0.18, 0.035), m["plankx"], n, 0.004)
        for x, k in ((-0.22, 0.9), (0.0, 1.1), (0.22, 0.8)):
            cap(m, n, (x, y0 + 1.21, 1.04), k * 0.75)
        self.candle = lathe("pu_cand", [(0.026, 0.0), (0.026, 0.19), (0.0001, 0.195)], m["rwhite"], n, (0.30, y0 + 1.22, 1.04), 16)
        self.fl = lathe("pu_fl", [(0.0001, 0.0), (0.018, 0.022), (0.020, 0.040), (0.010, 0.085), (0.0001, 0.115)], m["bulb_"], n, (0.30, y0 + 1.22, 1.245), 14)
        # a frame of twigs round the door
        P = [(-DW - 0.02, 0.0)] + [(-DW * C(a) * 1.04, DH - 0.42 + 0.44 * S(a)) for a in np.linspace(0, PI, 15)] + [(DW + 0.02, 0.0)]
        for k, (rr, dy) in enumerate(((0.075, -0.10), (0.055, -0.02), (0.050, -0.17))):
            q = [V3((x * (1 + 0.10 * (k == 1)), front(x, max(0.1, z))[0].y * 0.35 + y0 * 0.65 + dy + 0.02 * S(9 * i + k), z * (1 + 0.035 * (k == 1)))) for i, (x, z) in enumerate(P)]
            D.tube("pu_fr", q, rr, m["twig"], n)
        for x, z, s in ((-0.62, 0.10, 0.16), (0.63, 0.08, 0.18), (-0.70, 0.03, 0.12), (0.76, 0.02, 0.12), (0.55, 0.02, 0.10)):
            o = D.obj("pu_st", self._stone(rng), m["peb"], n)
            o.location, o.scale = (x, y0 - 0.16, z), (s, s * 0.9, s * 0.8)
        bx("pu_sill", (0, y0 - 0.16, 0.035), (0.98, 0.42, 0.07), m["plankx"], n, 0.012)
        # the leaf: three boards with a small window; it hangs on the left and opens outwards
        self.hinge = H.empty("pu_hi", n, (-DW + 0.02, y0 - 0.08, 0.075))
        w = 2 * DW - 0.05
        for i in range(3):
            x = w * (i + 0.5) / 3
            hgt = DH - 0.12 - 0.42 * (abs(x - w / 2) / (w / 2)) ** 2.2
            if i == 1:                                          # with a hole to look through
                bx("pu_lf", (x, 0, 0.46), (w / 3 - 0.008, 0.055, 0.92), m["plankz"], self.hinge, 0.006), bx("pu_lf", (x, 0, (1.20 + hgt) / 2), (w / 3 - 0.008, 0.055, hgt - 1.20), m["plankz"], self.hinge, 0.006)
            else:
                bx("pu_lf", (x, 0, hgt / 2), (w / 3 - 0.008, 0.055, hgt), m["plankz"], self.hinge, 0.006)
        for z in (0.30, 0.95, 1.18):
            bx("pu_lb", (w / 2, -0.035, z), (w - 0.06, 0.03, 0.075), m["plankx"], self.hinge, 0.005)
        o = lathe("pu_knob", [(0.0001, 0.060), (0.030, 0.052), (0.038, 0.030), (0.020, 0.008), (0.016, 0.0)], m["capm"], self.hinge, n=20)
        o.matrix_local = tr((w - 0.10, -0.045, 0.72)) @ rot(PI / 2, 4, "X")
        # the lamp over the door hangs from a bent twig
        p0 = front(0.34, 2.02)[0]
        self.lamp = V3((0.30, y0 - 0.44, 1.80))
        D.tube("pu_hook", [p0 + V3((0, 0.12, 0)), p0 + V3((0, -0.12, 0.10)), V3((0.30, y0 - 0.38, 2.10)), V3((0.30, y0 - 0.44, 2.02))], 0.022, m["twig"], n)
        lathe("pu_lg", [(0.045, -0.115), (0.060, -0.10), (0.062, 0.06), (0.045, 0.085)], m["home"], n, self.lamp, 20)
        for z, rr in ((-0.125, 0.074), (0.085, 0.070)):
            lathe("pu_lm", [(0.0001, z), (rr, z), (rr, z + 0.022), (0.0001, z + 0.030)], m["capm"], n, self.lamp, 24)
        D.tube("pu_ls", [self.lamp + V3((0, 0, 0.10)), self.lamp + V3((0.0, 0.0, 0.22))], 0.006, m["string"], n)
        # round windows: the second one has somebody small behind it
        self.win = []
        for x, z, rr in ((1.02, 1.62, 0.27), (-0.95, 2.18, 0.23), (0.22, 3.02, 0.17)):
            p, th = front(x, z)
            a, b = front(x + 0.15, z)[0] - front(x - 0.15, z)[0], front(x, z + 0.15)[0] - front(x, z - 0.15)[0]
            nn = a.cross(b).normalized()
            nn = -nn if nn.y > 0 else nn
            up = (V3((0, 0, 1)) - nn * nn.z).normalized()
            R = Matrix((up.cross(-nn), -nn, up)).transposed().to_4x4()
            e = H.empty("pu_w", n)
            e.matrix_local = tr(p + nn * 0.05) @ R
            ob = lathe("pu_gl", [(0.0001, 0.0), (rr, 0.0)], m["home"], e, n=36)
            ob.matrix_local = rot(PI / 2, 4, "X")
            D.tube("pu_wr", [V3((C(q) * (rr + 0.02), -0.02, S(q) * (rr + 0.02))) for q in np.linspace(0, 2 * PI, 25)], 0.045, m["twig"], e)
            for q in (0, PI / 2):
                D.tube("pu_wx", [V3((C(q) * rr, -0.028, S(q) * rr)), V3((0, -0.032, 0)), V3((-C(q) * rr, -0.028, -S(q) * rr))], 0.013, m["twig"], e)
            self.win.append((e, rr))
        e, rr = self.win[1]
        self.who = H.empty("pu_who", e)                         # a small head and shoulders
        for nm, prof, at in (("pu_wh", [(0.0001, -0.062), (0.030, -0.055), (0.050, -0.020), (0.054, 0.015), (0.045, 0.045), (0.0001, 0.062)], (0, -0.010, 0.0)), ("pu_wb", [(0.022, 0.0), (0.030, -0.030), (0.085, -0.055), (0.100, -0.10), (0.100, -0.20)], (0, -0.010, -0.045))):
            o = lathe(nm, prof, m["dark_"], self.who, at, 24)
            o.scale = (1, 0.12, 1)
        # washing: two twigs, a string, his shirt, small shorts and a striped shirt
        a, b = V3((1.75, -2.75, 0)), V3((3.55, -1.75, 0))
        for q in (a, b):
            D.tube("pu_pole", [q + V3((0, 0, -0.1)), q + V3((0.02, 0.02, 0.8)), q + V3((-0.01, 0, 1.55))], 0.030, m["twig"], n)
        ln = [a.lerp(b, u) + V3((0, 0, 1.48 - 0.16 * S(PI * u))) for u in np.linspace(0, 1, 21)]
        D.tube("pu_line", ln, 0.006, m["string"], n)
        self.wash, ax = [], (b - a).normalized()
        for u, kind, k, mt in ((0.22, "shirt", 0.60, m["camisa"]), (0.53, "shorts", 0.38, m["shorts_"]), (0.80, "shirt", 0.42, m["strip"])):
            e = H.empty("pu_wa", n, a.lerp(b, u) + V3((0, 0, 1.48 - 0.16 * S(PI * u))))
            e.rotation_euler.z = math.atan2(ax.y, ax.x)
            q = H.empty("pu_wq", e)
            washing(q, kind, k, mt), self.wash.append(q)
        # a chimney of clay
        p = V3((-0.45, 0.35, 3.62))
        lathe("pu_ch", [(0.10, -0.3), (0.11, 0.55), (0.145, 0.60), (0.145, 0.68), (0.10, 0.68), (0.09, 0.4)], m["mudin"], n, p, 20)
        self.smoke_at = p + V3((0, 0, 0.75))
        # grass that grows on it
        r_ = random.Random(8)
        t1, t2 = [tuft(r_, m["blade"], 16, 0.62, 0.10, 0.030) for _ in range(2)], tuft(r_, m["blade2"], 14, 0.55, 0.10, 0.026)
        L = [[], [], []]
        for _ in range(130):
            th, z = r_.uniform(0, 2 * PI), 4.2 * r_.random() ** 0.8
            if abs(((th + PI / 2 + PI) % (2 * PI)) - PI) < 0.62 and z < 3.4:
                continue
            rr = float(skinof([th], [z])[0])
            L[r_.randrange(3)].append((rr * C(th) * 0.98, rr * S(th) * 0.98, z - 0.04, r_.uniform(0.6, 1.3), r_.uniform(0, 6.28)))
        for me, q in zip((*t1, t2), L):
            W.scatter("pu_gr", me, q).parent = r0
        # by day: a few small holes and crumbs, nothing more
        for x, z, rr in ((0.35, 0.95, 0.07), (-0.52, 1.52, 0.055), (0.10, 2.30, 0.05), (0.95, 0.62, 0.045)):
            p, _ = front(x, z)
            o = lathe("pu_hole", [(0.0001, 0.0), (rr, 0.0)], m["dark_"], d, n=20)
            o.matrix_local = tr(p + V3((0, -0.02, 0))) @ rot(PI / 2 - 0.25, 4, "X")
        self.li = BZ.lamp("pu_li", "POINT", (1.0, 0.62, 0.26), 0.0, 0.07)
        self.lw = [BZ.lamp(f"pu_lw{i}", "SPOT", (1.0, 0.60, 0.24), 0.0, 0.10) for i in range(2)]
        for q, (e, _) in zip(self.lw, self.win):
            q.data.spot_size, q.data.spot_blend = 2.2, 0.8
        self.lin = BZ.lamp("pu_lin", "POINT", (1.0, 0.60, 0.24), 0.0, 0.08)

    @staticmethod
    def _stone(rng):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        s = rng.uniform(0, 50)
        for v in bm.verts:
            v.co *= 1 + 0.32 * noise.noise(v.co * 0.9 + V3((s, 0, 0)))
        return bm

    def door(self):
        """The middle of the doorstep."""
        return self.root.matrix_world @ V3((0, self.y0 - 0.45, 0.07))

    def set(self, day=False, door=0.0, light=1.0, who=0.0, t=0.0, wind=1.0):
        m = self.m
        show([self.dayb] + [o for o in fam(self.d) if o.type != "EMPTY"], day)
        show([self.nightb] + [o for o in fam(self.n) if o.type != "EMPTY"], not day)
        self.hinge.rotation_euler.z = -1.95 * door
        fk = 1 + 0.05 * S(7.1 * t) + 0.035 * S(12.7 * t + 1)
        on = 0.0 if day else light
        m["homek"].default_value, m["bulb_k"].default_value = 2.2 * on * fk, 6.0 * on
        bpy.context.view_layer.update()
        W_ = self.root.matrix_world
        self.li.location, self.li.data.energy = W_ @ (self.lamp + V3((0, -0.02, -0.02))), 34.0 * on * fk
        self.lin.location, self.lin.data.energy = W_ @ V3((0.05, self.y0 + 0.75, 1.30)), 26.0 * on * fk
        for q, (e, rr) in zip(self.lw, self.win):
            M = e.matrix_world
            q.matrix_world = M @ tr((0, -0.10, 0)) @ rot(PI / 2, 4, "X")
            q.data.energy = 26.0 * on * fk
        self.who.location = (0.0, 0.0, -0.30 + 0.26 * who)
        show(fam(self.who)[0:], (not day) and who > 0.01)
        for i, q in enumerate(self.wash):
            q.rotation_euler.x = wind * (0.10 * S(1.3 * t + i) + 0.05 * S(2.9 * t + 2 * i))


def washing(e, kind, k, mt):
    """A shirt or a pair of shorts hung up by its hem; origin on the line, it hangs down along -Z, wide along X."""
    if kind == "shirt":
        O_ = [(-0.27, 0.0), (0.27, 0.0), (0.27, -0.50), (0.50, -0.42), (0.55, -0.60), (0.25, -0.76), (0.09, -0.79), (0.0, -0.75), (-0.09, -0.79), (-0.25, -0.76), (-0.55, -0.60), (-0.50, -0.42), (-0.27, -0.50)]
    else:
        O_ = [(-0.28, 0.0), (0.28, 0.0), (0.36, -0.66), (0.07, -0.68), (0.0, -0.30), (-0.07, -0.68), (-0.36, -0.66)]
    pts = [(V3((x, 0, z)) * k) for x, z in O_]
    me = bpy.data.meshes.new("ps_wash")
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts:
        v.co.y = 0.05 * k * S(v.co.x / k * 9 + 2) * min(1, -v.co.z / k * 2 + 0.2) + 0.03 * k * S(v.co.z / k * 7)
    bm.to_mesh(me), bm.free()
    me.materials.append(mt)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new("ps_wash", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = e
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    for x in (-0.20, 0.20):                                     # pegs
        bx("ps_peg", (x * k, 0, 0.0), (0.018, 0.030, 0.075), e_mat(mt), e, 0.0)
    return o


def e_mat(mt):
    return bpy.data.materials.get("ps_twig") or mt


# ---------------------------------------------------------------- what is on the table
def cap(m, par, at, k=1.0, fill=0, seed=1, up=False):
    """The lid of a bottle, open side up: a bowl. 0.21 wide. fill: grains of black rice."""
    e = H.empty("cp", par, at)
    e.scale = (k,) * 3
    n = 21 * 6
    out = []
    for z, r, w in ((0.0, 0.086, 0.0), (0.004, 0.091, 0.0), (0.016, 0.0945, 0.0012), (0.040, 0.099, 0.0035), (0.048, 0.103, 0.0050), (0.049, 0.101, 0.0045), (0.040, 0.0955, 0.0030), (0.014, 0.089, 0.0), (0.006, 0.084, 0.0)):
        out.append([(C(a) * (r + w * S(21 * a)), S(a) * (r + w * S(21 * a)), z) for a in [2 * PI * i / n for i in range(n)]])
    D.loft("cp_m", out, m["capm"], e, cap=False)
    lathe("cp_b", [(0.0001, 0.001), (0.087, 0.001)], m["capm"], e, n=40), lathe("cp_i", [(0.0001, 0.007), (0.0885, 0.007)], m["capin"], e, n=40)
    if fill:
        r = np.random.default_rng(seed)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1.0)
        gr = bpy.data.meshes.new("cp_grain")
        for v in bm.verts:
            v.co = V3((v.co.x * 0.0034, v.co.y * 0.0034, v.co.z * 0.0088))
        bm.to_mesh(gr), bm.free()
        co = np.empty(len(gr.vertices) * 3, np.float32)
        gr.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        fs = [tuple(p.vertices) for p in gr.polygons]
        Vv, Ff = [], []
        for i in range(fill):
            q, a = 0.084 * math.sqrt(r.random()), r.uniform(0, 2 * PI)
            top = 0.050 + 0.030 * (1 - (q / 0.084) ** 2)
            z = top - 0.011 * r.random() if i % 5 else top - 0.002
            R = Matrix.Rotation(r.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(PI / 2 + r.normal() * 0.35, 3, "X")
            b = len(Vv) * 1
            Ff += [tuple(b + j for j in f) for f in fs]
            Vv += [tuple(R @ V3(p) + V3((q * C(a), q * S(a), z))) for p in co]
        E.solid("cp_rice", np.array(Vv), Ff, m["brice"], e)
        lathe("cp_rb", [(0.0001, 0.071), (0.045, 0.062), (0.080, 0.044), (0.087, 0.030)], m["brice"], e, n=32)
    return e


class Table:
    """Supper in front of the door: a slice of a branch, a piece of banana leaf, three lids of black rice, three stones to sit on. Origin in the middle of the table."""
    TOP = 0.40

    def __init__(self, m, rng):
        e = self.root = H.empty("ta")
        lathe("ta_leg", [(0.17, 0.0), (0.15, 0.10), (0.14, 0.33)], m["ptrunk"], e, n=24)
        n = 72
        L = [[(C(a) * r * (1 + 0.035 * S(3 * a + 1) + 0.02 * S(7 * a)), S(a) * r * (1 + 0.035 * S(3 * a + 1) + 0.02 * S(7 * a)), z) for a in [2 * PI * i / n for i in range(n)]] for r, z in ((0.50, 0.325), (0.535, 0.335), (0.535, 0.385), (0.520, 0.395))]
        D.loft("ta_bark", L, m["ptrunk"], e, cap=False)
        self._rings(e, m)
        rows = [[(-0.40 + 0.80 * u + 0.02 * S(8 * v), -0.24 + 0.48 * v + 0.012 * S(u * 13), self.TOP + 0.004 + 0.012 * S(u * 7 + 1) * (2 * v - 1) ** 2 + 0.020 * abs(2 * v - 1) ** 3) for u in np.linspace(0, 1, 40)] for v in np.linspace(0, 1, 14)]
        D.loft("ta_leaf", rows, m["nleaf"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        self.cups = [cap(m, e, at, 1.0, 230, i + 1) for i, at in enumerate(((-0.24, -0.06, self.TOP + 0.010), (0.06, 0.10, self.TOP + 0.010), (0.27, -0.10, self.TOP + 0.010)))]
        self.seats = []
        for x, y, s in ((-0.92, 0.10, 0.23), (0.30, 0.86, 0.21), (0.98, -0.12, 0.17)):
            o = D.obj("ta_seat", Punso._stone(rng), m["peb"], e)
            o.location, o.scale = (x, y, 0.09), (s, s * 0.95, 0.15)
            self.seats.append(o)

    def _rings(self, e, m):
        """The cut face of the branch with its years."""
        q = D.mat("ps_rings", (0.420, 0.270, 0.135), 0.8, (0.300, 0.180, 0.085), 5, 0.2)
        nt = q.node_tree
        p, tc = nt.nodes["Principled BSDF"], nt.nodes["Texture Coordinate"].outputs["Object"]
        w, mx = nt.nodes.new("ShaderNodeTexWave"), nt.nodes.new("ShaderNodeMixRGB")
        w.wave_type, w.rings_direction = "RINGS", "Z"
        w.inputs["Scale"].default_value, w.inputs["Distortion"].default_value, w.inputs["Detail Scale"].default_value = 7.0, 2.2, 1.5
        src = p.inputs["Base Color"].links[0].from_socket
        mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 0.55
        nt.links.new(tc, w.inputs["Vector"]), nt.links.new(src, mx.inputs[1]), nt.links.new(w.outputs["Color"], mx.inputs[2]), nt.links.new(mx.outputs[0], p.inputs["Base Color"])
        n = 72
        L = [[(C(a) * r * (1 + 0.035 * S(3 * a + 1) + 0.02 * S(7 * a)), S(a) * r * (1 + 0.035 * S(3 * a + 1) + 0.02 * S(7 * a)), self.TOP - 0.004) for a in [2 * PI * i / n for i in range(n)]] for r in (0.522, 0.3, 0.1, 0.001)]
        D.loft("ta_face", L, q, e, cap=False)

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


# ---------------------------------------------------------------- feet
def outline(L=0.268, w=0.047, n=56, side=1):
    """The shape of a slipper, toes towards -Y; the inner edge is the straighter one."""
    P = []
    for i in range(n):
        a = 2 * PI * i / n
        y = 0.5 * L * S(a)
        u = 0.5 - y / L                                         # 1 at the toes
        half = w * (0.74 + 0.26 * u) * (1 - 0.13 * math.exp(-((u - 0.42) / 0.17) ** 2))
        x = half * math.copysign(abs(C(a)) ** 0.62, C(a))
        P.append((x - side * 0.004 * u, y - 0.036))
    return P


def slipper(m, name, par, side=1, col="rred", strap=None, sole=None, L=0.268, w=0.047, foot=True, th=0.017):
    """A flip-flop. Origin on the ground under the ankle, toes towards -Y; the foot stands at z = th."""
    e = H.empty(name, par)
    P = outline(L, w, side=side)
    c = (0.0, -0.036)
    ring = lambda k, z: [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k, z + 0.004 * (y > 0.05) * (y - 0.05) / 0.05 * (z > 0.004)) for x, y in P]    # noqa: E731
    D.loft(name + "_s", [ring(0.985, 0.0025), ring(1.0, 0.0050), ring(1.0, th * 0.55), ring(0.992, th * 0.62), ring(1.0, th * 0.70), ring(0.992, th - 0.0015), ring(0.970, th)], m[col], e, cap=True)
    b = E.solid(name + "_t", np.array(ring(0.985, 0.0)), [tuple(range(len(P)))[::-1]], m[sole or "tredr"], e, False)
    D.loft(name + "_r", [ring(0.985, 0.0), ring(0.985, 0.0030)], m[sole or "tredr"], e, cap=False)
    q = m[strap or col]
    top = th + (0.052 if foot else 0.040)
    root = V3((side * 0.0085, -0.112, th - 0.002))
    D.tube(name + "_p", [root, root + V3((0, 0.003, 0.016)), root + V3((0, 0.012, 0.030))], 0.0034, q, e)
    for s in (-1, 1):                                           # two bands from the toes to the sides
        A = [root + V3((0, 0.006, 0.026)), V3((s * 0.026, -0.070, top - 0.010)), V3((s * 0.045, -0.020, top - 0.020)), V3((s * 0.043, 0.020, th + 0.010)), V3((s * 0.040, 0.034, th - 0.003))]
        X_ = D.bez(A, 18)
        rows = []
        for i, p in enumerate(X_):
            t = (X_[min(18, i + 1)] - X_[max(0, i - 1)]).normalized()
            o = V3((s * 0.75, 0, 0.66))
            wd = t.cross(o).normalized()
            ww = 0.0060 + 0.0055 * S(PI * min(1, i / 18 * 1.1))
            nn = wd.cross(t).normalized()
            nn = nn if nn.z > 0 else -nn
            rows.append([p + wd * (ww * C(a)) + nn * (0.0022 * S(a)) for a in [2 * PI * j / 14 for j in range(14)]])
        D.loft(name + "_b", rows, q, e, cap=True)
    return e, b


def foot_(par, side, skin, nail, at=(0, 0, 0), k=1.0, top=0.13):
    """A bare foot, the leg above the ankle folded away so that another one can take over."""
    e = H.empty("ft", par, at)
    e.scale = (k,) * 3
    B.foot(e, side, skin, nail)
    trim(e, top)
    return e


def trim(e, top=0.13):
    for o in fam(e):
        if o.type == "MESH" and o.name.startswith("w_footm"):
            for v in o.data.vertices:
                if v.co.z > top:
                    u = min(1.0, (v.co.z - top) / 0.03)
                    v.co = V3((v.co.x * (1 - 0.35 * u), 0.030 + (v.co.y - 0.030) * (1 - 0.35 * u), top + (v.co.z - top) * 0.10))


SHIN = ((0.095, 0.0226, 0.030), (0.14, 0.0229, 0.030), (0.18, 0.0246, 0.031), (0.22, 0.0275, 0.034), (0.27, 0.0325, 0.039), (0.33, 0.0385, 0.043), (0.39, 0.0425, 0.043), (0.45, 0.0420, 0.037), (0.50, 0.0400, 0.031), (0.54, 0.0405, 0.026), (0.575, 0.0430, 0.022), (0.62, 0.0455, 0.022), (0.70, 0.0485, 0.028), (0.85, 0.0580, 0.032), (1.10, 0.0700, 0.032), (1.60, 0.0860, 0.032), (2.70, 0.1050, 0.032))


def shin(name, m, par, hi=1.10, z0=0.0, k=1.0):
    """From the ankle to over the knee; it leans about the empty it hangs on."""
    T_ = [q for q in SHIN if q[0] <= hi + 1e-6]
    zz = np.linspace(T_[0][0], T_[-1][0], 48)
    r, y = (np.interp(zz, [q[0] for q in T_], [q[i] for q in T_]) for i in (1, 2))
    for _ in range(3):
        r[1:-1], y[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4, (y[:-2] + 2 * y[1:-1] + y[2:]) / 4
    return D.loft(name, [[(C(a) * q * k, w + S(a) * q * k * 1.05, z - z0) for a in [2 * PI * i / 40 for i in range(40)]] for z, q, w in zip(zz, r, y)], m, par, cap=True)


class Leg:
    """A foot in a flip-flop and the leg over it, as far as the knee and on. Origin on the ground under the ankle, toes towards -Y.
    set(M, lean): the leg leans about the ankle; the foot stays with M. bare: without the slipper."""

    def __init__(self, m, name, side=1, skin="nskin", nail="menail", col="rred", sole="tredr", trousers=None, w=0.047):
        self.root = H.empty(name)
        self.sl, self.sole = slipper(m, name + "_f", self.root, side, col, None, sole, w=w)
        self.ft = foot_(self.root, side, m[skin], m[nail], (0, 0, 0.0165))
        self.up = H.empty(name + "_u", self.root, (0, 0.030, 0.0165 + 0.07))
        o = shin(name + "_sh", m[skin], self.up, 2.70, 0.07)
        o.data.transform(tr((0, -0.030, 0)))
        if trousers:                                            # rolled up under the knee
            rows = []
            for z, r, f in ((0.345, 0.056, 0.0), (0.338, 0.064, 0.0), (0.345, 0.070, 0.0), (0.380, 0.072, 0.0), (0.390, 0.066, 0.0), (0.402, 0.070, 0.3), (0.48, 0.074, 1.0), (0.59, 0.079, 1.0), (0.74, 0.086, 1.0), (1.05, 0.098, 1.0), (1.55, 0.112, 1.0), (2.20, 0.125, 1.0)):
                rows.append([(C(a) * (r + 0.005 * f * S(5 * a + 9 * z)), 0.006 + S(a) * (r + 0.005 * f * S(4 * a + 7 * z)), z) for a in [2 * PI * i / 64 for i in range(64)]])
            D.loft(name + "_tr", rows, m[trousers], self.up, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        self.set()

    def set(self, M=None, lean=(0.0, 0.0)):
        self.root.matrix_world = FAR if M is None else M
        self.up.rotation_euler = (lean[0], lean[1], 0)

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]


# ---------------------------------------------------------------- the old man of the mound
class Nuno(BT.Homem):
    """A forearm's length of old man, made of the earth he lives in: grass grows on his head, his beard is roots. pose() as in boto, without the hat."""
    BIG = 1.36

    def __init__(self, m):
        q = dict(m, greyh2=m["root_"], leath=m["rbrown"], menail=m["root_"], iris=m["amberi_"])
        warp = (((0.0, -0.108, -0.018), (0.0, -0.0135, -0.0030), 0.018), ((0.014, -0.098, -0.022), (0.0075, -0.0050, 0.0), 0.012), ((0.044, -0.062, -0.028), (0.0080, -0.0080, 0.0040), 0.021), ((0.030, -0.080, 0.026), (0.0, -0.0050, 0.0010), 0.013), ((0.086, 0.010, 0.000), (0.012, -0.002, 0.010), 0.022))
        super().__init__(q, "nu", 1.0, (0.205, 0.112, 0.064), "camisa", "rustp", "greyh2", "gramps", warp, "straw_", 31)
        for o in fam(self.hat):
            if o.type != "EMPTY":
                bpy.data.objects.remove(o)
        g = self.g
        for o in list(g.parts()):
            n = o.name
            if n.startswith(("l_button", "l_pocket", "l_collar", "l_boot", "l_foot", "l_sole")) or (n.startswith("h_sleeve") and not n.startswith("h_sleeve_el") and o.parent.name.startswith("nu_fore")):
                bpy.data.objects.remove(o)
            elif n.startswith("h_sleeve_el"):
                o.data = o.data.copy()
                o.data.materials[0] = m["clays"]
                o.scale = (0.80,) * 3
            elif n.startswith("nu_sh") and o.type == "MESH":    # the shoulders slope
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.94 + V3((-s_ * 0.016, 0, 0.000))
            elif n.startswith("l_coat"):                        # and he likes his supper
                for v in o.data.vertices:
                    k = 1 + 0.24 * math.exp(-((v.co.z - 0.94) / 0.12) ** 2)
                    v.co.x, v.co.y = v.co.x * (1 + 0.5 * (k - 1)), v.co.y * k
        for o in self.objs():
            for s in o.material_slots:
                if s.material and s.material.name.startswith("nu_skin"):
                    s.material = m["clays"]
        for s, (th, sh, ft) in zip((-1, 1), g.leg):
            lathe("nu_shin", [(0.022, -0.402), (0.025, -0.36), (0.033, -0.28), (0.041, -0.20), (0.045, -0.12)], m["clays"], sh, (0, 0.004, 0), 28)
            foot_(ft, s, m["clays"], m["root_"], (0, -0.004, -0.0775 + 0.0165), 1.0, 0.09), slipper(m, "nu_sl", ft, s, "rbrown", None, "tredb").__getitem__(0).location.__setitem__(2, -0.0775)
        for o in list(self.h.hair):
            bpy.data.objects.remove(o)
        self.h.hair = []
        self.brow = [o for o in fam(self.h.head) if "brow" in o.name]
        for o in fam(self.h.head):
            if "brow" in o.name:
                for s in o.material_slots:
                    s.material = m["moss_"]
        self._beard(m), self._grass(m)

    def pose(self, M, face=None, **kw):
        kw.pop("hat", None)
        super().pose(M, face, hat=None, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at + V3((0, 0.004, 0.030))) @ scl(self.BIG)
        q = (face or {}).get("smile", 0.25)
        joy, woe = min(1.0, max(0.0, (q - 0.30) / 0.55)), min(1.0, max(0.0, (0.15 - q) / 0.15))
        for e, s in self.wing:                                  # the moustache smiles with him
            e.rotation_euler = (0, -s * (0.62 * joy - 0.12 * woe), 0)
        for o in self.brow:
            o.location.z = 0.0068 * joy - 0.0030 * woe
            o.location.y = 0.0012 * joy - 0.0012 * woe
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))

    def _grass(self, m):
        """What grows on the mound grows on him."""
        r, h = random.Random(12), self.h
        L = [tuft(r, m[k], 11, 1.0, 0.05, 0.034) for k in ("blade", "blade", "blade2", "blade2")] + [broad(r, m["leafy"], 4, 1.0)]
        for me, k in zip(L, (0.115, 0.085, 0.100, 0.070, 0.085)):
            me.transform(scl(k))
        n = 0
        while n < 150:
            a, e = r.uniform(-PI, PI), r.uniform(-0.25, PI / 2)
            lo = np.interp(abs(a), (0, 0.7, 1.15, 1.6, 2.2, PI), (0.74, 0.60, 0.42, 0.22, -0.05, -0.18))
            if e < lo or r.random() > C(e) * 0.8 + 0.25:
                continue
            d = V3((S(a) * C(e), -C(a) * C(e), S(e)))
            p = V3(h.on(tuple(d), 0.0))
            up = (d * 0.75 + V3((0, 0.10, 0.55)) + V3((r.gauss(0, 0.16), r.gauss(0, 0.16), 0))).normalized()
            o = bpy.data.objects.new("nu_gr", L[4 if n % 23 == 7 else r.randrange(4)])
            bpy.context.scene.collection.objects.link(o)
            o.parent = h.head
            o.matrix_local = tr(p) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(r.uniform(0, 6.28), 4, "Z") @ scl(r.uniform(0.7, 1.15))
            n += 1
        rows = []                                               # moss between the blades
        for a in np.linspace(-PI, PI, 97):
            lo = np.interp(abs(a), (0, 0.7, 1.15, 1.6, 2.2, PI), (0.70, 0.56, 0.38, 0.18, -0.09, -0.22)) + 0.05 * S(9 * a) + 0.03 * S(23 * a)
            rows.append([tuple(h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0 if j == 0 else 0.0030 + 0.0022 * S(17 * a + 9 * e) * C(13 * e))) for j, e in enumerate(np.linspace(lo, PI / 2, 26))])
        D.loft("nu_moss", rows, m["moss_"], h.head, cap=False, closed=False)

    def _beard(self, m):
        h, r = self.h, np.random.default_rng(5)
        P, w = [], []
        st = 26
        while len(P) < 4200:                                    # from ear to ear, bushy, down to the belly
            a, e = r.normal() * 0.80, r.uniform(-1.20, -0.10)
            if abs(a) > 1.62 or (abs(a) < 0.36 and e > -0.70) or e > np.interp(abs(a), (0.36, 0.62, 0.95, 1.30, 1.62), (-0.64, -0.50, -0.34, -0.16, 0.02)):
                continue
            p = np.array(h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0008))
            L = (0.250 - 0.150 * min(1, abs(a) / 1.35) ** 1.5) * r.uniform(0.55, 1.08)
            u = np.linspace(0, 1, st)
            ph, cu = 5 * a + r.normal() * 0.5, r.uniform(0.004, 0.010)
            X = np.zeros((st, 3))
            X[:, 0] = p[0] * (1 + 0.30 * np.sin(PI * u) - 0.55 * u ** 2.0) + cu * np.sin(16 * u + ph) * u + 0.012 * r.normal() * u
            X[:, 1] = p[1] - 0.026 * np.sin(PI * np.minimum(1, u * 1.2)) - 0.014 * u + cu * np.cos(16 * u + ph) * u
            zz = p[2] - L * u + 0.012 * np.sin(PI * u)
            X[:, 1] = np.minimum(X[:, 1], np.interp(zz, (-0.40, -0.30, -0.17, -0.10), (-0.136, -0.120, -0.104, -0.01)) - 0.014 * r.random())
            X[:, 2] = zz
            P.append(X), w.append(r.uniform(0.0006, 0.0013))
        RU.strands("nu_be", np.array(P), w, m["root_"], h.head, 0.7)
        P, w = [[], []], [[], []]
        for i in range(1100):                                   # a short thick moustache on top of it, one wing for each cheek
            s, q = (-1 if i % 2 else 1), r.random()
            p = np.array(h.on((s * (0.02 + 0.34 * q), -0.92, -0.50 - 0.05 * q + 0.05 * r.normal()), 0.0012))
            L, u = r.uniform(0.022, 0.046), np.linspace(0, 1, 10)
            X = np.zeros((10, 3))
            X[:, 0], X[:, 1], X[:, 2] = p[0] + s * L * 0.62 * u + 0.0016 * np.sin(12 * u + i), p[1] - 0.010 * np.sin(PI * np.minimum(1, u * 1.4)), p[2] - L * 0.70 * u ** 1.4
            P[i % 2].append(X), w[i % 2].append(r.uniform(0.0006, 0.0012))
        was = RU.SKULL
        RU.SKULL = V3((0, 10, 0))
        self.wing = []
        try:
            for k, s in enumerate((1, -1)):
                c = np.array(h.on((s * 0.03, -0.92, -0.50), 0.0))
                e = H.empty("nu_wing", h.head, tuple(c))
                RU.strands("nu_mo", np.array(P[k]) - c, w[k], m["root_"], e, 0.7)
                self.wing.append((e, s))
        finally:
            RU.SKULL = was


def weavemat():
    """Split bamboo, woven round and round."""
    m = bpy.data.materials.get("ps_salm")
    if m:
        return m
    m = D.mat("ps_salm", (0.430, 0.300, 0.130), 0.75, (0.300, 0.195, 0.080), 36, 0.2)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p, tc = nt.nodes["Principled BSDF"], nt.nodes["Texture Coordinate"].outputs["Object"]
    src = p.inputs["Base Color"].links[0].from_socket
    sx, at, ln_, ck, cx, mx, bp = N("SeparateXYZ"), N("Math"), N("VectorMath"), N("TexChecker"), N("CombineXYZ"), N("MixRGB"), N("Bump")
    at.operation, ln_.operation = "ARCTAN2", "LENGTH"
    ln(tc, sx.inputs[0]), ln(sx.outputs["Y"], at.inputs[0]), ln(sx.outputs["X"], at.inputs[1]), ln(tc, ln_.inputs[0])
    a, b = N("Math"), N("Math")
    a.operation = b.operation = "MULTIPLY"
    a.inputs[1].default_value, b.inputs[1].default_value = 36 / PI, 95.0
    ln(at.outputs[0], a.inputs[0]), ln(ln_.outputs["Value"], b.inputs[0]), ln(a.outputs[0], cx.inputs[0]), ln(b.outputs[0], cx.inputs[1])
    ck.inputs["Scale"].default_value, ck.inputs["Color1"].default_value, ck.inputs["Color2"].default_value = 1.0, (1, 1, 1, 1), (0.58, 0.54, 0.48, 1)
    ln(cx.outputs[0], ck.inputs["Vector"])
    mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 1.0
    ln(src, mx.inputs[1]), ln(ck.outputs["Color"], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.0015
    ln(ck.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    return m


# ---------------------------------------------------------------- my cousin
class TalaHead(BK.HeadA, KH.NakHead):
    """Black hair to the collar, a long parted fringe."""


class Tala(KH.Nak):
    """My cousin, sixteen: a sage green T-shirt, a flowered skirt to the knee, green slippers. pose() as in khlong; big(W): the whole of her through W."""
    FACE, HEAD = staticmethod(KH.nakface), TalaHead
    TAB = [(0.86, 0.190, 0.162, 0.000, 0.004), (0.94, 0.180, 0.150, 0.002, 0.006), (0.98, 0.168, 0.138, 0.002, 0.006), (1.05, 0.152, 0.120, 0.000, 0.005), (1.12, 0.145, 0.113, 0.000, 0.005), (1.175, 0.145, 0.118, -0.007, 0.003), (1.215, 0.147, 0.112, -0.007, 0.002),
           (1.26, 0.146, 0.098, -0.002, 0.0), (1.30, 0.125, 0.086, 0.004, 0.0), (1.325, 0.096, 0.078, 0.010, 0.0)]

    def __init__(self, m, name="tl"):
        with BT.quick():
            super().__init__(dict(m, blouse=m["tee"], skirt=m["c_yel"], sash=m["tee"]), name)
        for a in self.arms:
            for b in a.b:
                b.hide_render = True

    def _sash(self, m):
        pass

    def _jasmine(self, m):
        """A clip in her hair."""
        c = V3(self.h.on((0.80, -0.50, 0.42), 0.0150))
        n = V3((0.80, -0.50, 0.30)).normalized()
        o = bx(self.name + "_clip", (0, 0, 0), (0.044, 0.010, 0.006), m["rred"] if False else m["flag1"], self.h.head, 0.002)
        o.matrix_local = tr(c) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(0.5, 4, "Z")

    def _skirts(self, m):
        super()._skirts(m)
        bpy.data.objects.remove(self.stand)
        rows = []
        for z in np.linspace(0.520, 0.985, 46):
            u = (z - 0.520) / 0.465
            w, d = np.interp(u, (0, 0.40, 0.75, 0.92, 1.0), (0.262, 0.230, 0.186, 0.152, 0.140)), np.interp(u, (0, 0.40, 0.75, 0.92, 1.0), (0.225, 0.194, 0.152, 0.122, 0.112))
            rows.append([(C(a) * (w + f), 0.004 + S(a) * (d + f), z + 0.006 * S(3 * a) * (1 - u)) for a in [2 * PI * i / 180 for i in range(180)] for f in [0.016 * (1 - u) ** 0.8 * S(9 * a + 1.4 * noise.noise((C(a), S(a), u))) + 0.002 * S(40 * a) * u]])
        self.stand = D.loft(self.name + "_wide", rows, m["skirt"], self.root, cap=False)
        self.stand.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        for s, e in zip((-1, 1), list(self.feet)):
            trim(e)
            for o in fam(e):
                if o.type != "EMPTY":
                    o.location.z += 0.0165
            slipper(m, self.name + "_sl", e, s, "rgreen", None, "tredb")
            shin(self.name + "_leg", m["nskin"], e, 0.80)

    def big(self, W_):
        """Everything pose() has set, seen through W_ (scale and all)."""
        self.root.matrix_world = W_ @ self.root.matrix_world
        for a in self.arms:
            mine(a, W_)


def mine(a, W_, hand=None):
    """An arm of khlong worked out in my own metres, put into the world through W_."""
    bpy.context.view_layer.update()
    a.o.matrix_world, a.cap.matrix_world = W_ @ tr(a.o.location), W_ @ tr(a.cap.location)
    a.h.root.matrix_world = W_ @ (a.h.root.matrix_world if hand is None else hand)
    for b in a.b:
        b.matrix_world = FAR


def myarm(m, name, s):
    """My own bare arm: a twelve year old in a washed-out T-shirt."""
    a = KH.Arm(name, dict(m, blouse=m["mytee"]), s)
    for b in a.b:
        b.hide_render = True
    return a


def boy(m, k=0.66):
    """Her brother, seven: a striped T-shirt, shorts, blue slippers."""
    real = HA.KidHead
    m.setdefault("bblk", m["bhair"])
    HA.KidHead = lambda nm, mm, par, *_: real(nm, dict(mm, sky=m["nskin"]), par, "bblk", "boy", "iris")
    try:
        p = ME.Sam(dict(m, hood2=m["strip"], bskin=m["nskin"], sky=m["nskin"], q_nail=m["nnail"], q_snk=m["nskin"], q_sole=m["rblue"], q_jean=m["shorts_"]), "bo", k)
    finally:
        HA.KidHead = real
    p.hd.hide_render = True
    for o in {q for a in p.g.arms for e in a for q in fam(e)} | set(fam(p.g.root)):
        n = o.name
        if n.startswith(("h_cord", "h_string", "h_knot", "h_pocket", "h_snk")) or (n.startswith("h_sleeve") and not n.startswith("h_sleeve_el") and o.parent.name.startswith("bo_fore")):
            bpy.data.objects.remove(o)
        elif n.startswith("h_sleeve_el"):
            o.data = o.data.copy()
            o.data.materials[0] = m["nskin"]
            o.scale = (0.76,) * 3
        elif n.startswith("h_jean"):                            # shorts
            for v in o.data.vertices:
                v.co.z = max(v.co.z, -0.265 + 0.02 * (v.co.z + 0.265))
    for s, e in zip((-1, 1), p.g.leg if hasattr(p.g, "leg") else p.g.legs):
        e = e[0] if isinstance(e, (tuple, list)) else e
        q = H.empty("bo_f", e, (s * 0.082, 0.0, -0.70))
        foot_(q, s, m["nskin"], m["nnail"], (0, 0, 0.0165)), slipper(m, "bo_sl", q, s, "rblue", None, "tredb"), shin("bo_sh", m["nskin"], q, 0.54)
    return p


# ---------------------------------------------------------------- ice
def iceblock(name):
    """Clear ice: one looks through it, the edges are white, clouds and cracks inside."""
    m = D.mat(name, (0.40, 0.56, 0.66), 0.10, (0.66, 0.76, 0.82), 6.0, 0.10)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.8
    ou = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
    lw, no, rp, ad, mx, tb, tc = N("LayerWeight"), N("TexNoise"), N("MapRange"), N("Math"), N("MixShader"), N("BsdfTransparent"), N("TexCoord")
    lw.inputs["Blend"].default_value = 0.42
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 1.6, 3.0, 1.2
    ln(tc.outputs["Generated"], no.inputs["Vector"]), ln(no.outputs["Fac"], rp.inputs[0])
    for i, v in zip((1, 2, 3, 4), (0.42, 0.66, 0.16, 0.62)):
        rp.inputs[i].default_value = v
    ad.operation, ad.use_clamp = "ADD", True
    ln(lw.outputs["Facing"], ad.inputs[0]), ln(rp.outputs["Result"], ad.inputs[1])
    tb.inputs["Color"].default_value = (0.74, 0.89, 0.96, 1)
    ln(ad.outputs[0], mx.inputs[0]), ln(tb.outputs[0], mx.inputs[1]), ln(b.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    return m


def lump(name, m, par, r, seed=1, long=1.0):
    """A block of ice with soft edges, cloudy in its heart."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=9, use_grid_fill=True)
    for v in bm.verts:
        p = v.co
        q = (abs(p.x) ** 5 + abs(p.y) ** 5 + abs(p.z) ** 5) ** 0.2
        p = p / q * (1 + 0.05 * noise.noise(p * 1.4 + V3((seed, 0, 0))) + 0.02 * noise.noise(p * 4 + V3((0, seed, 0))))
        v.co = V3((p.x * r, p.y * r * 0.9, p.z * r * long))
    o = D.obj(name, bm, m["icec"], par)
    return o


class Bag:
    """A clear plastic bag, tied at the top, with lumps of ice and melted water. Origin at the knot; it hangs along -Z. 24 cm long."""

    def __init__(self, m, seed=2):
        e = self.root = H.empty("bg")
        r = random.Random(seed)
        n = 72
        rows = []
        for z, q in ((0.055, 0.030), (0.040, 0.022), (0.018, 0.011), (0.0, 0.0075), (-0.018, 0.013), (-0.040, 0.034), (-0.070, 0.058), (-0.110, 0.071), (-0.155, 0.074), (-0.195, 0.068), (-0.222, 0.048), (-0.232, 0.020), (-0.233, 0.001)):
            rows.append([(C(a) * q * (1 + 0.10 * S(6 * a + 30 * z) * (0.3 + 0.7 * (z > -0.06))), S(a) * q * (0.86 + 0.09 * S(5 * a + 1 + 24 * z)), z + (0.012 * S(3 * a) if z > 0.03 else 0)) for a in [2 * PI * i / n for i in range(n)]])
        self.film = D.loft("bg_f", rows, m["film"], e, cap=False)
        self.film.visible_shadow = False
        self.ice = []
        for i, (x, y, z, q) in enumerate(((-0.028, -0.010, -0.195, 0.027), (0.030, 0.006, -0.192, 0.028), (0.000, -0.028, -0.150, 0.026), (-0.034, 0.018, -0.142, 0.024), (0.034, 0.010, -0.138, 0.025), (0.004, 0.028, -0.110, 0.022), (-0.008, -0.022, -0.100, 0.021), (0.020, -0.004, -0.080, 0.017))):
            o = lump("bg_i", m, e, q, i)
            o.location, o.rotation_euler = (x, y, z), (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3))
            self.ice.append(o)
        D.tube("bg_k", [V3((C(a) * 0.0088, S(a) * 0.0085, 0.0012 * S(2 * a))) for a in np.linspace(0, 4 * PI, 40)], 0.0022, m["rred"], e)
        self.set()

    def set(self, M=None, left=8):
        self.root.matrix_world = FAR if M is None else M
        for i, o in enumerate(self.ice):
            show(fam(o), i < left)


# ---------------------------------------------------------------- the path in the evening
class Flies:
    """A few fireflies: small green-gold points that swell and fade."""

    def __init__(self, name, box, n, r, seed=4):
        self.m, b = V.emit(name, (0.70, 1.0, 0.25), 9.0)
        R_ = random.Random(seed)
        self.o, self.q = [], []
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me), bm.free()
        me.materials.append(self.m)
        for i in range(n):
            o = bpy.data.objects.new(name, me)
            bpy.context.scene.collection.objects.link(o)
            o.visible_shadow = o.visible_diffuse = False
            self.o.append(o), self.q.append((*[R_.uniform(a, b_) for a, b_ in box], R_.uniform(0, 6.28), R_.uniform(0.5, 1.1)))
        self.w = (box[0][1] - box[0][0]) * 0.03

    def set(self, on=False, t=0.0):
        for o, (x, y, z, ph, s) in zip(self.o, self.q):
            k = max(0.0, S(1.5 * s * t + ph)) ** 1.5 if on else 0.0
            o.hide_render = o.hide_viewport = k < 0.03
            o.location = (x + self.w * S(0.7 * s * t + ph), y + self.w * C(0.5 * s * t + 2 * ph), z + 0.5 * self.w * S(0.9 * s * t + 3 * ph))
            o.scale = (0.3 + 0.7 * k,) * 3


class Field:
    """The path between the palms, in the nuno's measure. The mound stands in the middle of it, at the origin; its door looks to -Y, where I come from."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("fi")
        sg = lambda a: np.sign(a) * np.abs(a) ** 2.1          # noqa: E731
        o = V.grid("fi_g", 300, 330, lambda u, v: (lambda x, y: (x, y, lay(x, y)[0]))(130 * sg(2 * u - 1), 20 + 150 * sg(2 * v - 1.0)), m["soila"])
        o.parent = r
        co = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        a = o.data.attributes.new("road", "FLOAT", "POINT")
        a.data.foreach_set("value", lay(co[:, 0], co[:, 1])[1].astype(np.float32))
        R_ = random.Random(5)
        T1 = [tuft(R_, m["blade"], 24, 2.3), tuft(R_, m["blade"], 22, 3.0, 0.45, 0.055), tuft(R_, m["blade2"], 20, 2.4), tuft(R_, m["blade"], 16, 1.2, 0.22, 0.040), broad(R_, m["leafy"], 6, 1.7)]
        L, n = [[] for _ in T1], 0
        P = np.array([(R_.uniform(-46, 46), R_.uniform(-34, 78)) for _ in range(15000)])
        zz, rd = lay(P[:, 0], P[:, 1])
        for (x, y), z, q in zip(P, zz, rd):
            d = abs(x - float(way(y)))
            if q > 0.55 or R_.random() < q * 1.3 or (d > 14 and R_.random() < 0.35):
                continue
            k = R_.choice((0, 0, 1, 1, 2, 3, 3)) if R_.random() > 0.035 else 4
            if d < 6.6:
                k = R_.choice((3, 3, 0, 2)) if k != 4 else 4
            s = R_.uniform(0.7, 1.15) * (0.75 if d < 6.6 else 1.0) * (1 + 0.5 * min(1, max(0, (d - 9) / 12)))
            L[k].append((x, y, z - 0.05, s, R_.uniform(0, 6.28)))
        for x, y in ((-5.2, -9.5), (5.6, -7.2), (4.4, -13.5), (-4.6, 4.8), (5.2, 6.0), (-6.0, -2.5), (6.4, -1.6)):      # islands at the edge
            for _ in range(7):
                a_, b_ = x + R_.gauss(0, 0.5), y + R_.gauss(0, 0.6)
                L[R_.choice((0, 3, 3, 2))].append((a_, b_, lz(a_, b_) - 0.05, R_.uniform(0.6, 0.95), R_.uniform(0, 6.28)))
        self.grass = [W.scatter("fi_t", me, q) for me, q in zip(T1, L)]
        for q in self.grass:
            q.parent = r
        # what lies on it: leaves, stones, twigs
        L = [[] for _ in range(4)]
        D_ = [dryleaf(R_, m["dry_"], q) for q in (1.2, 0.9, 1.5, 1.1)]
        for _ in range(190):
            x, y = R_.uniform(-11, 11), R_.uniform(-22, 34)
            if math.hypot(x, y) < 3.3 or (abs(x) < 3.6 and -5.8 < y < 0):
                continue
            L[R_.randrange(4)].append((x, y, lz(x, y) + 0.03, R_.uniform(0.6, 1.1), R_.uniform(0, 6.28)))
        for me, q in zip(D_, L):
            W.scatter("fi_l", me, q).parent = r
        for k in range(3):
            me = bpy.data.meshes.new("fi_s")
            bm = Punso._stone(R_)
            bm.to_mesh(me), bm.free()
            me.materials.append(m["peb"])
            me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
            q = []
            for _ in range(130):
                x, y = R_.uniform(-9, 9), R_.uniform(-22, 34)
                if math.hypot(x, y) < 3.1 or (abs(x) < 1.2 and -6 < y < 0):
                    continue
                q.append((x, y, lz(x, y) + 0.01, 0.05 + 0.20 * R_.random() ** 3, R_.uniform(0, 6.28)))
            W.scatter("fi_s", me, q).parent = r
        # palms and bananas, far too large for him
        pm = [B.palm_mesh(random.Random(3 + i), (m["ptrunk"], m["pfrond"]), h, ln) for i, (h, ln) in enumerate(((8.5, 0.9), (7.4, 1.6)))]
        W.scatter("fi_p", pm[0], [(x, y, -0.3, F * s, a) for x, y, s, a in ((-27, 30, 1.0, 0.3), (38, 44, 1.1, 2.5), (-48, 62, 1.1, 1.1), (16, 88, 1.0, 4.0), (62, 90, 1.2, 0.6), (-24, 104, 1.1, 5.2), (58, 14, 0.95, 3.3))]).parent = r
        W.scatter("fi_p", pm[1], [(x, y, -0.3, F * s, a) for x, y, s, a in ((26, 26, 0.9, 2.9), (-60, 26, 1.0, 0.2), (-10, 120, 1.1, 1.9), (36, 112, 1.0, 3.6), (-80, 92, 1.1, 5.0))]).parent = r
        bn = B.banana_mesh(random.Random(9), (m["stem"], m["pfrond"]), 2.4)
        W.scatter("fi_b", bn, [(x, y, -0.2, F * s, a) for x, y, s, a in ((-19, 20, 1.0, 0.5), (-22, 13, 0.8, 2.0), (21, 14, 0.9, 1.0), (27, 34, 1.1, 3.0), (-30, 46, 1.0, 4.4), (-24, -6, 0.9, 5.1), (26, -4, 0.85, 2.2))]).parent = r
        far = D.mat("ps_far", (0.012, 0.024, 0.024), 1.0, (0.008, 0.016, 0.018), 0.4)
        for y0, h0, sd in ((190.0, 34.0, 1), (166.0, 24.0, 2)):
            X = np.linspace(-240, 240, 700)
            hh = h0 + 9 * np.array([noise.noise((x * 0.03, sd, 0)) for x in X]) + 5 * np.array([abs(noise.noise((x * 0.14, sd, 3))) for x in X])
            D.loft("fi_far", [[(x, y0 - 8 * (1 - v), h * v - 1) for x, h in zip(X, hh)] for v in (0.0, 0.4, 0.8, 1.0)], far, r, cap=False, closed=False)
        # my cousin's house at the end of it: one window
        e = H.empty("fi_h", r, (9.0, 128.0, 3.0))
        bx("fi_hb", (0, 0, 9), (26, 10, 15), far, e, 0.0)
        E.solid("fi_hr", np.array([(-19, -9, 15), (19, -9, 15), (19, 9, 15), (-19, 9, 15), (0, 0, 31)]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], far, e, False)
        self.hl = [bx("fi_hw", (x, -5.2, 8.5), (w, 0.1, h), m["homed"], e, 0.0) for x, w, h in ((-5.5, 5.0, 5.0), (5.0, 4.2, 9.0))]
        self.fly = Flies("ps_fly", ((-17, 17), (-4, 40), (1.0, 7.0)), 26, 0.055)
        self.set(False)

    def set(self, on=True, day=False, t=0.0):
        self.root.location.z = 0.0 if on else -900.0
        self.fly.set(on and not day, t)
        show(self.hl, on and not day)


# ---------------------------------------------------------------- the village, in our measure
FL = 1.0                                                        # how high the house stands


def yard(x, y):
    """Height of the ground and how much of it is bare: the yard, and the path that leads through it."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    q = np.minimum(np.hypot(x / 1.05, (y - 1.0) / 1.1) - 1.1, np.abs(x - 0.9 * way(y * 0.8)) * 1.15 + 0.6) + 1.0 * V.nz(x, y, 0.22, 4.0) + 0.3 * V.nz(x, y, 0.9, 9.0)
    r = 1 - np.clip((q - 4.2) / 1.2, 0, 1)
    r = r * r * (3 - 2 * r)
    return 0.10 * (1 - r) + 0.035 * V.nz(x, y, 0.8, 2.0) * (1 - 0.6 * r), r


def bamboo(name, a, b, r, m, par, every=0.36):
    """A pole with its knots."""
    a, b = V3(a), V3(b)
    L = (b - a).length
    zz, rr = [], []
    k = 0.0
    while k < L:
        for d, q in ((0.0, 1.0), (0.012, 1.10), (0.024, 1.0), (every * 0.5, 0.965)):
            if k + d < L:
                zz.append(k + d), rr.append(q * r)
        k += every
    zz.append(L), rr.append(r)
    o = D.loft(name, [[(C(q) * w, S(q) * w, z) for q in [2 * PI * i / 18 for i in range(18)]] for z, w in zip(zz, rr)], m["bamz"], par, cap=True)
    o.matrix_local = tr(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    return o


def roof(m, par, x, y0, y1, ridge, z0, z1, rows=17, seed=1, over=0.0):
    """Four slopes of nipa palm that meet in a short ridge."""
    q = dict(thatch=m["nipa"], thatchi=m["nipai"])
    ym, d = (y0 + y1) / 2 + over, 0.16
    a, b = (-ridge, ym, z1), (ridge, ym, z1)
    KH.thatch("ro_f", (-ridge, ym - d, z1), (ridge, ym - d, z1), (x, y0, z0), (-x, y0, z0), q, par, rows, seed, 1500)
    KH.thatch("ro_b", (-ridge, ym + d, z1), (ridge, ym + d, z1), (x, y1, z0), (-x, y1, z0), q, par, rows, seed + 1, 1100)
    KH.thatch("ro_l", (-ridge, ym - d, z1), (-ridge, ym + d, z1), (-x, y1, z0), (-x, y0, z0), q, par, rows, seed + 2, 1100)
    KH.thatch("ro_r", (ridge, ym - d, z1), (ridge, ym + d, z1), (x, y1, z0), (x, y0, z0), q, par, rows, seed + 3, 1100)
    R_ = random.Random(seed)
    L = []
    for i in range(420):                                        # a bundle tied over the ridge
        s, u = R_.choice((-1, 1)), R_.uniform(-ridge - 0.12, ridge + 0.12)
        L.append((V3((u, ym, z1 + 0.10 + R_.uniform(0, 0.05))), V3((u + R_.gauss(0, 0.04), ym + s * R_.uniform(0.25, 0.48), z1 - R_.uniform(0.10, 0.34)))))
    bm = bmesh.new()
    for p, w in L:
        mid = p.lerp(w, 0.5) + V3((0, 0, 0.09))
        for a_, b_ in ((p, mid), (mid, w)):
            bm.faces.new([bm.verts.new(v) for v in (a_ - V3((0.013, 0, 0)), a_ + V3((0.013, 0, 0)), b_ + V3((0.010, 0, 0)), b_ - V3((0.010, 0, 0)))])
    D.obj("ro_t", bm, m["nipa"], par, shade=False)


class Photo:
    """A framed photograph; it looks to -Y of its empty. (assets/horror/anthill_boy.jpg)"""
    W_, H_ = 0.185, 0.245

    def __init__(self, m, par, at):
        e = self.root = H.empty("ph", par, at)
        w, h = self.W_ / 2, self.H_ / 2
        if "boypic" not in m:
            try:
                m["boypic"] = VD.printed("ps_boypic", "anthill_boy.jpg")[0]
            except RuntimeError:
                m["boypic"] = m["paint_"]
        VD.leaflet("ph_p", [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["boypic"], e)
        t = 0.022
        for x, z, a, b in ((0, h + t / 2, 2 * w + 2 * t, t), (0, -h - t / 2, 2 * w + 2 * t, t), (-w - t / 2, 0, t, 2 * h), (w + t / 2, 0, t, 2 * h)):
            bx("ph_f", (x, -0.004, z), (a, 0.024, b), m["frame_"], e, 0.004)
        bx("ph_b", (0, 0.008, 0), (2 * w + 0.03, 0.006, 2 * h + 0.03), m["frame_"], e, 0.0)


class Barrio:
    """My cousin's house on its bamboo legs, the yard, the palms. The front looks to -Y. set(on, day, light, t)."""
    BULB = V3((-0.35, -0.78, FL + 1.80))

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("ba")
        sg = lambda a: np.sign(a) * np.abs(a) ** 1.9          # noqa: E731
        o = V.grid("ba_g", 260, 260, lambda u, v: (lambda x, y: (x, y, yard(x, y)[0]))(70 * sg(2 * u - 1), 6 + 80 * sg(2 * v - 1)), m["soilb"])
        o.parent = r
        co = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        o.data.attributes.new("road", "FLOAT", "POINT").data.foreach_set("value", yard(co[:, 0], co[:, 1])[1].astype(np.float32))
        h = self.h = H.empty("ba_h", r)
        X, Y, W0 = 2.2, 3.8, 2.10
        for x in (-X + 0.05, 0.0, X - 0.05):
            for y in (-1.42, 0.0, 1.9, Y):
                bamboo("ba_p", (x, y, -0.1), (x, y, FL + (1.96 if y < -1 else 0.0)), 0.052, m, h)
        for y in (-1.45, 0.02, 1.9, Y):
            bamboo("ba_b", (-X - 0.1, y, FL - 0.09), (X + 0.1, y, FL - 0.09), 0.045, m, h)
        KH.boards("ba_fl", -X, X, -1.55, Y, FL, 0.058, m["bamy"], h, seed=3, thick=0.022, gd=0.010)
        # walls: a window on the left, the door on the right, the photograph between them
        dx0, dx1, dh, wx0, wx1, wa, wb = 0.62, 1.42, 1.84, -1.62, -0.52, 0.72, 1.52
        for x0, x1, a, b in ((-X, wx0, 0, W0), (wx0, wx1, 0, wa), (wx0, wx1, wb, W0), (wx1, dx0, 0, W0), (dx0, dx1, dh, W0), (dx1, X, 0, W0)):
            bx("ba_w", ((x0 + x1) / 2, 0, FL + (a + b) / 2), (x1 - x0, 0.03, b - a), m["sawx"], h, 0.0)
        for s in (-1, 1):
            bx("ba_s", (s * X, Y / 2, FL + W0 / 2), (0.03, Y, W0), m["sawy"], h, 0.0)
        bx("ba_k", (0, Y, FL + W0 / 2), (2 * X, 0.03, W0), m["sawx"], h, 0.0)
        for x, a, b in ((wx0, wa, wb), (wx1, wa, wb), (dx0, 0, dh), (dx1, 0, dh), (-X, 0, W0), (X, 0, W0)):
            bamboo("ba_f", (x, -0.03, FL + a - 0.02), (x, -0.03, FL + b + 0.03), 0.026, m, h, 0.30)
        for x0, x1, z in ((wx0, wx1, wa), (wx0, wx1, wb), (dx0, dx1, dh), (-X, X, W0 - 0.02), (-X, wx0, 0.04), (wx1, dx0, 0.04)):
            bamboo("ba_f", (x0 - 0.05, -0.035, FL + z), (x1 + 0.05, -0.035, FL + z), 0.024, m, h, 0.30)
        q = self.sh = H.empty("ba_sh", h, ((wx0 + wx1) / 2, -0.06, FL + wb + 0.02))      # the shutter, held up by a stick
        q.rotation_euler.x = -1.05
        bx("ba_shp", (0, 0, -(wb - wa) / 2), (wx1 - wx0 + 0.10, 0.022, wb - wa + 0.06), m["sawx"], q, 0.0)
        for z in (-0.02, -(wb - wa) + 0.0):
            bamboo("ba_shf", (-(wx1 - wx0) / 2 - 0.06, -0.012, z), ((wx1 - wx0) / 2 + 0.06, -0.012, z), 0.018, m, q, 0.30)
        bamboo("ba_st", ((wx0 + wx1) / 2 + 0.30, -0.06, FL + wa + 0.02), ((wx0 + wx1) / 2 + 0.30, -0.70, FL + wb - 0.40), 0.014, m, h, 0.25)
        self.room = [bx("ba_in", (0, 1.6, FL + W0 / 2), (2 * X - 0.1, 0.02, W0 - 0.05), m["homed"], h, 0.0)]
        for x0, x1, c in ((wx0, (wx0 + wx1) / 2 - 0.28, "c_blu"), ((wx0 + wx1) / 2 + 0.34, wx1, "c_blu")):      # curtains
            rows = [[(x0 + (x1 - x0) * u, 0.10 + 0.022 * S(u * 26 + 2 * v), FL + wb + 0.02 - (wb - wa + 0.10) * v) for u in np.linspace(0, 1, 60)] for v in np.linspace(0, 1, 10)]
            D.loft("ba_cu", rows, m["whit2"], h, cap=False, closed=False)
        self.photo = Photo(m, h, (0.05, -0.030, FL + 1.42))
        # rail, steps, slippers
        for z in (0.42, 0.80):
            bamboo("ba_r", (-X, -1.46, FL + z), (0.42, -1.46, FL + z), 0.024, m, h)
        for x in np.linspace(-X + 0.25, 0.40, 9):
            bamboo("ba_r", (x, -1.46, FL), (x, -1.46, FL + 0.80), 0.013, m, h, 0.27)
        bamboo("ba_r", (0.44, -1.46, FL - 0.02), (0.44, -1.46, FL + 1.96), 0.040, m, h)
        self.steps = []
        for i in range(4):
            y, z = -1.72 - 0.25 * i, FL - 0.20 - 0.20 * i
            bx("ba_t", (0.98, y, z), (0.96, 0.24, 0.04), m["plankx"], h, 0.006), self.steps.append((y, z + 0.02))
        for x in (0.50, 1.46):
            bamboo("ba_tr", (x, -2.72, 0.0), (x, -1.52, FL + 0.02), 0.036, m, h)
        self.shoes = []
        for k, (c, x, y, a) in enumerate((("rgreen", 0.72, -2.84, 0.10), ("rgreen", 0.84, -2.82, -0.06), ("rred", 1.16, -2.86, 0.16), ("rred", 1.28, -2.83, 0.02))):
            e, _ = slipper(m, "ba_sl", h, 1 if k % 2 else -1, c, None, "tredb", 0.268 if k < 2 else 0.24, foot=False)
            e.location, e.rotation_euler.z = (x, y, 0.012), PI + a
            self.shoes.append(e)
        # things under the house and beside it
        for i, (x, y, k) in enumerate(((-1.5, 0.6, 1.0), (-1.05, 0.9, 0.8))):
            lathe("ba_jar", [(0.10, 0.0), (0.19, 0.10), (0.23, 0.26), (0.20, 0.42), (0.12, 0.50), (0.135, 0.55), (0.11, 0.55), (0.10, 0.48)], m["clayb"], h, (x, y, 0.0), 40).scale = (k, k, k)
        for i in range(11):
            y = 0.35 + 0.13 * (i % 4) + 0.05 * (i // 4)
            HO_log(m, h, (0.6, y, 0.07 + 0.12 * (i // 4)), (1.7, y + 0.03, 0.07 + 0.12 * (i // 4)), 0.055, i)
        roof(m, h, 3.05, -2.05, 4.75, 0.42, FL + 1.93, FL + 4.25, 17, 1)
        # the bulb under the eave
        D.tube("ba_wire", [self.BULB + V3((0, 0, 0.42)), self.BULB + V3((0, 0, 0.09))], 0.004, m["dark_"], h)
        lathe("ba_sock", [(0.0001, 0.10), (0.018, 0.10), (0.020, 0.045), (0.014, 0.035)], m["dark_"], h, self.BULB, 18)
        lathe("ba_bulb", [(0.0001, -0.052), (0.020, -0.046), (0.031, -0.022), (0.030, 0.004), (0.016, 0.036), (0.0001, 0.040)], m["bulb_"], h, self.BULB, 22)
        self.li = BZ.lamp("ba_li", "POINT", (1.0, 0.70, 0.38), 0.0, 0.05)
        self.lw = BZ.lamp("ba_lw", "AREA", (1.0, 0.62, 0.28), 0.0, 0.9)
        self.ld = BZ.lamp("ba_ld", "AREA", (1.0, 0.62, 0.28), 0.0, 0.8)
        self.halo = HU.halo("ps_halo", (1.0, 0.62, 0.26))
        # grass, flowers, bananas, palms
        R_ = random.Random(15)
        T1 = [tuft(R_, m["blade"], 24, 2.3), tuft(R_, m["blade"], 22, 3.0, 0.45, 0.055), tuft(R_, m["blade2"], 20, 2.4), broad(R_, m["leafy"], 6, 1.9)]
        L = [[] for _ in T1]
        P = np.array([(R_.uniform(-24, 24), R_.uniform(-22, 30)) for _ in range(12000)])
        zz, rd = yard(P[:, 0], P[:, 1])
        for (x, y), z, q in zip(P, zz, rd):
            if q > 0.5 or R_.random() < q * 1.4:
                continue
            L[R_.choice((0, 0, 1, 2)) if R_.random() > 0.05 else 3].append((x, y, z - 0.01, R_.uniform(0.10, 0.18), R_.uniform(0, 6.28)))
        for me, q in zip(T1, L):
            W.scatter("ba_t1", me, q).parent = r
        pm = [B.palm_mesh(random.Random(3 + i), (m["ptrunk"], m["pfrond"]), hh, ln) for i, (hh, ln) in enumerate(((8.5, 0.9), (7.4, 1.6)))]
        W.scatter("ba_pa", pm[0], [(x, y, -0.05, s, a) for x, y, s, a in ((-6.8, 6.6, 0.95, 0.3), (8.4, 8.8, 1.1, 2.5), (-11.5, 0.5, 1.0, 1.1), (3.4, 13.5, 1.1, 4.0), (13.0, 1.5, 1.0, 3.2), (-9.0, 15.0, 1.1, 5.2), (-15.0, -9.0, 1.0, 0.4), (12.0, -10.0, 1.05, 2.2))]).parent = r
        W.scatter("ba_pa", pm[1], [(x, y, -0.05, s, a) for x, y, s, a in ((7.2, 3.4, 0.9, 2.9), (-7.8, -4.2, 0.95, 0.4), (-2.0, 16.5, 1.1, 1.9), (17.0, 8.0, 1.0, 3.6))]).parent = r
        bn = B.banana_mesh(random.Random(9), (m["stem"], m["pfrond"]), 2.4)
        W.scatter("ba_bn", bn, [(x, y, -0.03, s, a) for x, y, s, a in ((-5.2, 3.0, 1.0, 0.5), (-5.8, 1.6, 0.85, 2.0), (5.2, 4.8, 1.0, 1.0), (6.0, 0.6, 0.9, 3.0), (-5.0, 5.6, 1.1, 4.4), (4.6, 6.6, 0.95, 5.1), (-6.4, -2.2, 0.8, 1.4))]).parent = r
        # the neighbours, asleep
        for i, (x, y, a, k) in enumerate(((-19.0, 9.0, 0.5, 0.9), (20.0, 15.0, -0.6, 1.0), (3.0, 27.0, 0.1, 1.0))):
            e = H.empty("ba_n", r, (x, y, 0))
            e.rotation_euler.z, e.scale = a, (k,) * 3
            bx("ba_nb", (0, 1.5, 1.95), (4.0, 3.4, 2.0), m["dteakx"], e, 0.0)
            roof(m, e, 2.8, -0.9, 3.9, 0.4, 2.75, 4.9, 9, 20 + i)
        self.fly = Flies("ps_flyb", ((-9, 9), (-6, 12), (0.4, 2.2)), 18, 0.010, 9)
        self.set(False)

    def set(self, on=True, day=False, light=1.0, t=0.0, cam=(0, 0, 0)):
        m = self.m
        self.root.location.z = 0.0 if on else -900.0
        k = light if on and not day else 0.0
        fk = 1 + 0.015 * S(9.1 * t) + 0.01 * S(23.0 * t)
        if on:
            m["homedk"].default_value, m["bulb_k"].default_value = 1.10 * k + (0.035 if day else 0.0), 7.0 * k
        self.li.location, self.li.data.energy = self.BULB, 26.0 * k * fk
        self.lw.matrix_world = tr((-1.07, 0.35, FL + 1.12)) @ rot(PI / 2, 4, "X") @ rot(PI, 4, "Y") @ rot(PI, 4, "X")
        self.ld.matrix_world = tr((1.02, 0.35, FL + 0.95)) @ rot(PI / 2, 4, "X") @ rot(PI, 4, "Y") @ rot(PI, 4, "X")
        self.lw.data.energy, self.ld.data.energy = 24.0 * k, 26.0 * k
        self.halo(tuple(self.BULB), cam, 0.42, 0.35 * k) if k > 0 else self.halo((0, 0, -300), cam, 1, 0)
        self.fly.set(on and not day, t)


def HO_log(m, par, a, b, r, seed):
    import hollow as HO
    return HO.log("ba_lg", a, b, r, m["ptrunk"], seed, parent=par)


SX, BX_ = 60.0, 120.0                                           # the ice window; my bed


class Store:
    """The neighbour's window, where ice is sold: a counter, shelves, a sign painted on cardboard. It looks to -Y."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("so", None, (SX, 0, 0))
        x0, x1, a, b, h = -0.72, 0.72, 0.98, 1.92, 2.6
        for u, v, p, q in ((-3.0, x0, 0, h), (x1, 3.0, 0, h), (x0, x1, 0, a), (x0, x1, b, h)):
            bx("so_w", ((u + v) / 2, 0, (p + q) / 2), (v - u, 0.03, q - p), m["sawx"], r, 0.0)
        for x in (x0, x1, -2.9, 2.9):
            bamboo("so_p", (x, -0.035, 0), (x, -0.035, h), 0.034, m, r)
        for z in (a, b):
            bamboo("so_p", (x0 - 0.1, -0.045, z), (x1 + 0.1, -0.045, z), 0.028, m, r)
        bx("so_c", (0, -0.10, a + 0.035), (1.62, 0.46, 0.035), m["plankx"], r, 0.006)
        bx("so_in", (0, 1.5, 1.4), (3.4, 0.03, 2.8), m["dteakx"], r, 0.0), bx("so_fl", (0, 0.8, 0.02), (3.4, 1.5, 0.04), m["dteakx"], r, 0.0)
        for s in (-1, 1):
            bx("so_sd", (s * 1.7, 0.75, 1.4), (0.03, 1.5, 2.8), m["dteakz"], r, 0.0)
        R_ = random.Random(4)
        cs = [m[f"flag{i}"] for i in range(6)] + [m["whit"], m["capm"], m["clayb"]]
        for z in (1.02, 1.34, 1.66):
            bx("so_s", (0, 1.36, z), (2.6, 0.24, 0.025), m["plankx"], r, 0.0)
            x = -1.22
            while x < 1.2:
                w, hh = R_.uniform(0.06, 0.12), R_.uniform(0.10, 0.22)
                if R_.random() < 0.5:
                    bx("so_i", (x + w / 2, 1.32, z + 0.0125 + hh / 2), (w * 0.92, 0.08, hh), R_.choice(cs), r, 0.006)
                else:
                    lathe("so_i", [(0.0001, 0.0), (w * 0.44, 0.0), (w * 0.44, hh * 0.72), (w * 0.26, hh * 0.84), (w * 0.26, hh), (0.0001, hh)], R_.choice(cs), r, (x + w / 2, 1.32, z + 0.0125), 20)
                x += w + R_.uniform(0.01, 0.05)
        for i in range(7):                                      # strips of small bags, hung in the window
            x = -0.60 + 0.075 * i if i < 4 else 0.36 + 0.085 * (i - 4)
            c = R_.choice(cs[:6])
            for j in range(4 + i % 3):
                bx("so_h", (x, 0.05 + 0.004 * (j % 2), b - 0.10 - 0.082 * j), (0.056, 0.010, 0.074), c, r, 0.003, (0.08 * (-1) ** j, 0, R_.uniform(-0.1, 0.1)))
        # the sign
        s = self.sign = H.empty("so_g", r, (-0.16, -0.075, 0.55))
        s.rotation_euler.y = 0.045
        bx("so_gb", (0, 0, 0), (0.66, 0.012, 0.46), m["board_"], s, 0.003)
        font = str(BS.HOR.parent / "fonts" / "Nunito-Black.ttf")
        K.text("so_g1", "ICE", 0.23, m["paint_"], (0, -0.0085, 0.065), (PI / 2, 0, 0), s, 0.0006, font), K.text("so_g2", "FOR SALE", 0.098, m["paint_"], (0, -0.0085, -0.140), (PI / 2, 0, 0), s, 0.0006, font)
        D.tube("so_gs", [V3((-0.28, 0.0, 0.22)), V3((0, 0.0, 0.36)), V3((0.28, 0.0, 0.22))], 0.003, m["string"], s)
        rows = []                                               # a tin roof throws the shadow
        for v in np.linspace(0, 1, 5):
            rows.append([(-3.2 + 6.4 * u, 0.35 - 1.35 * v, 2.72 - 0.34 * v + 0.016 * S(2 * PI * u * 6.4 / 0.14)) for u in np.linspace(0, 1, 360)])
        D.loft("so_r", rows, m["tin"], r, cap=False, closed=False)
        o = V.grid("so_gr", 60, 60, lambda u, v: (-8 + 16 * u, -10 + 11 * v, 0.02 * V.nz(u * 9, v * 9, 1.0, 3)), m["soilb"])
        o.data.attributes.new("road", "FLOAT", "POINT").data.foreach_set("value", np.ones(3600, np.float32))
        o.parent = r
        self.set(False)

    def set(self, on=True):
        self.root.location.z = 0.0 if on else -900.0


class Bed:
    """My bed under its net, a window with the moon in it. I lie with my head at -Y and look along +Y."""
    WIN = (-0.55, 0.75, 0.98, 2.02)

    def __init__(self, m, rng):
        r = self.root = H.empty("bd", None, (BX_, 0, 0))
        x0, x1, a, b = self.WIN
        h, Y = 2.5, 2.7
        for u, v, p, q in ((-2.2, x0, 0, h), (x1, 2.2, 0, h), (x0, x1, 0, a), (x0, x1, b, h)):
            bx("bd_w", ((u + v) / 2, Y, (p + q) / 2), (v - u, 0.03, q - p), m["sawx"], r, 0.0)
        for s in (-1, 1):
            bx("bd_s", (s * 2.0, 0.6, h / 2), (0.03, 4.3, h), m["sawy"], r, 0.0)
        bx("bd_c", (0, 0.6, h), (4.2, 4.4, 0.04), m["nipai"], r, 0.0)
        for x in (x0, x1):
            bamboo("bd_f", (x, Y - 0.035, a - 0.03), (x, Y - 0.035, b + 0.03), 0.028, m, r, 0.3)
        for z in (a, b):
            bamboo("bd_f", (x0 - 0.06, Y - 0.045, z), (x1 + 0.06, Y - 0.045, z), 0.028, m, r, 0.3)
        for x in (x0 + (x1 - x0) * k / 5 for k in range(1, 5)):
            bamboo("bd_f", (x, Y - 0.02, a), (x, Y - 0.02, b), 0.010, m, r, 0.3)
        KH.boards("bd_fl", -2.0, 2.0, -1.5, Y, 0.0, 0.07, m["bamy"], r, seed=5, thick=0.02, gd=0.008)
        bx("bd_b", (0, 0.1, 0.40), (1.16, 2.1, 0.10), m["plankx"], r, 0.01), bx("bd_m", (0, 0.1, 0.50), (1.10, 2.04, 0.12), m["whit2"], r, 0.04)

        def cover(u, v):                                        # my knees under a sheet
            x, y = -0.62 + 1.24 * u, -0.40 + 1.62 * v
            legs = 0.0
            for c, k, yk in ((-0.115, 0.20, 0.46), (0.125, 0.155, 0.40)):
                hgt = np.interp(y, (-0.4, -0.1, yk - 0.1, yk, yk + 0.12, 1.02, 1.09, 1.16), (0.13, 0.13, k - 0.012, k, k - 0.02, 0.100, 0.165, 0.03))
                legs = np.maximum(legs, hgt * np.exp(-((x - c) / 0.105) ** 2))
            z = 0.565 + legs * np.clip((0.60 - np.abs(x)) / 0.12, 0, 1) - 0.34 * np.clip((np.abs(x) - 0.53) / 0.09, 0, 1)
            f = V.nz(x, y, 3.2, 4.0)
            return x, y, z + 0.011 * np.sin(24 * (x * 0.8 + 0.45 * y) + 5 * f) * np.exp(-legs * 3) + 0.006 * f
        o = V.grid("bd_sh", 170, 200, cover, m["sheet_"])
        o.parent = r
        for o in B.net("bd_n", -0.80, 0.80, -1.10, 1.42, 0.30, 2.05, m["net_"], m["string"], None).values():
            o.parent = r
        for o in [o for o in bpy.data.objects if o.name.startswith("r_string") and o.parent is None]:
            o.parent = r
        pm = B.palm_mesh(random.Random(4), (m["ptrunk"], m["pfrond"]), 8.5, 0.9)
        W.scatter("bd_pa", pm, [(x, y, -3.6, s, q) for x, y, s, q in ((-3.6, 13.0, 0.9, 0.3), (5.8, 17.0, 1.0, 2.6), (1.2, 26.0, 0.95, 4.2), (-9.0, 24.0, 1.1, 1.0))]).parent = r
        self.set(False)

    def set(self, on=True):
        self.root.location.z = 0.0 if on else -900.0


# ---------------------------------------------------------------- small things
def fan(m, name="fn"):
    """A round fan of woven palm on a handle. Origin where the hand holds it, the leaf along +Z, its flat side to -Y."""
    e = H.empty(name)
    n = 72
    rim = lambda k: [(0.125 * k * S(a) * (1 + 0.10 * C(a)), 0.004 * S(3 * a) * k, 0.205 + 0.135 * k * -C(a)) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
    D.loft(name + "_l", [rim(k) for k in (0.001, 0.25, 0.5, 0.75, 1.0)], m["weave"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
    c = V3((0, 0, 0.205))
    D.loft(name + "_r", [[p_ + (p_ - c).normalized() * (0.0045 * C(a)) + V3((0, 0.0045 * S(a), 0)) for p_ in map(V3, rim(1.0))] for a in [2 * PI * i / 12 for i in range(13)]], m["flag0"], e, cap=False)
    D.tube(name + "_h", [V3((0, 0, -0.06)), V3((0, 0, 0.03)), V3((0, 0, 0.10))], 0.0095, m["bamz"], e)
    return e


def torch(m, name="to"):
    """A flashlight: origin in the hand, it shines along -Y. Returns the empty and its lamp."""
    e = H.empty(name)
    for prof, mt in (([(0.0001, -0.075), (0.017, -0.072), (0.017, 0.055), (0.026, 0.078), (0.027, 0.098), (0.023, 0.098)], "flag2"), ([(0.0001, 0.0988), (0.0235, 0.0988)], "tolens")):
        if mt == "tolens" and mt not in m:
            m[mt] = V.emit("ps_tolens", (1.0, 0.93, 0.78), 14.0)[0]
        lathe(name + "_b", prof, m[mt], e, n=26).matrix_local = rot(PI / 2, 4, "X")
    li = BZ.lamp(name + "_li", "SPOT", (1.0, 0.92, 0.76), 0.0, 0.02)
    li.data.spot_size, li.data.spot_blend = 0.62, 0.5
    li.parent = e
    li.matrix_local = tr((0, -0.12, 0)) @ rot(-PI / 2, 4, "X") @ rot(PI, 4, "Y") @ rot(PI, 4, "Y")
    return e, li


def stools(m):
    """Two flat stones in front of the door."""
    out = []
    for i, x in enumerate((-0.86, 0.84)):
        o = D.obj("st_s", Punso._stone(random.Random(7 + i)), m["peb"], None)
        o.location, o.scale = (x, -3.50, (0.09, 0.055)[i]), (0.24, 0.22, (0.15, 0.115)[i])
        out.append(o)
    return out


def pair(m, col, k, at, turn=0.0, open_=0.105):
    """Two slippers side by side, left where somebody stepped out of them."""
    e = H.empty("pr", None, at)
    e.rotation_euler.z = turn
    for s in (-1, 1):
        q, _ = slipper(m, "pr_s", e, s, col, None, "tredb", foot=False)
        q.location, q.rotation_euler.z, q.scale = (s * open_ * 0.62 * k, 0.03 * s * k, 0.0), 0.09 * s, (k,) * 3
    return e


class Drops:
    """Melted water, drop by drop."""

    def __init__(self, m, n=3):
        self.o = [B_ball("dr", 1.0, m["icew"]) for _ in range(n)]

    def set(self, at=None, t=0.0, r=0.02, g=9.8, every=0.9, ground=0.0):
        for i, o in enumerate(self.o):
            u = (t + every * i / len(self.o)) % every
            z = 0 if at is None else at.z - 0.5 * g * max(0.0, u - 0.12) ** 2
            on = at is not None and z > ground
            o.hide_render = o.hide_viewport = not on
            if on:
                o.location, o.scale = (at.x, at.y, z), (r * 0.85, r * 0.85, r * 1.25)


def B_ball(name, r, mt):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=r)
    return D.obj(name, bm, mt, None)


def seated(p, k):
    """The boy's legs: 0 he stands on them, 1 stretched out in front of him."""
    for lg in p.g.legs:
        lg.rotation_euler.x -= 1.42 * k


def dish(m):
    """One lid of black rice, to be handed over."""
    e = H.empty("dish")
    cap(m, e, (0, 0, -0.024), 1.0, 230, 9)
    return e


def neighbour(m):
    """The man who sells the ice: short grey hair, a friendly face, a blue shirt."""
    return BT.Homem(m, "nb", 1.04, (0.330, 0.200, 0.130), "neighb", "greyp", "greyh2", "gramps", (((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020), ((0.050, -0.055, -0.045), (0.004, -0.002, 0.0), 0.026)), "straw_", 27)

"""pampa.py: the world of EP64, the seventh son (after the lobizon of Argentina). A sheep farm on the plain: a barn of grey planks with a tin
roof, a wind pump, a white house, a long kitchen table, seven brothers and a dog. Sky blue belongs to the youngest alone; gold is the evening,
the medal, and in the end something else. What is on the outside of the barn door is modelled into the wood.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gogae as GO
import hag as H
import hunan as HU
import khlong as KH
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import varde as VD
import village as V
import wheat as W
import wolf as WF

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
KX, PX = 200.0, 250.0                                           # where the kitchen and the old book are
WB, DB, HE, HR = 3.70, 8.60, 3.05, 4.75                         # the barn: half its width, depth, eaves, ridge
DW, DH = 1.25, 2.70                                             # one leaf of the door
HY = -19.0                                                      # the front of the house looks at the barn from here
AIRK = 0.0062


# ---------------------------------------------------------------- materials
def _a(q, k=AIRK, most=1.0):
    return BI.air(q, k, most)


def dirt():
    """Trodden earth in the yard, short dry grass round it. The mesh carries `road` 0..1."""
    m = D.mat("mp_dirt", (0.270, 0.195, 0.125), 1.0, (0.180, 0.128, 0.082), 2.6, 0.6)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    at, mx, ns, rp = (nt.nodes.new("ShaderNode" + k) for k in ("Attribute", "MixRGB", "TexNoise", "ValToRGB"))
    at.attribute_name = "road"
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.1, 9
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.35, 0.68
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.085, 0.080, 0.035, 1), (0.200, 0.165, 0.075, 1)
    nt.links.new(nt.nodes["Texture Coordinate"].outputs["Object"], ns.inputs["Vector"]), nt.links.new(ns.outputs["Fac"], rp.inputs[0])
    nt.links.new(at.outputs["Fac"], mx.inputs[0]), nt.links.new(rp.outputs[0], mx.inputs[1]), nt.links.new(src, mx.inputs[2])
    f1, f2, mu, m2, bp = (nt.nodes.new("ShaderNode" + k) for k in ("TexNoise", "ValToRGB", "MixRGB", "TexNoise", "Bump"))      # grit
    tc = nt.nodes["Texture Coordinate"].outputs["Object"]
    f1.inputs["Scale"].default_value, f1.inputs["Detail"].default_value = 21, 12
    f2.color_ramp.elements[0].position, f2.color_ramp.elements[1].position = 0.36, 0.66
    f2.color_ramp.elements[0].color, f2.color_ramp.elements[1].color = (0.50, 0.48, 0.46, 1), (1.28, 1.25, 1.20, 1)
    mu.blend_type, mu.inputs[0].default_value = "MULTIPLY", 1.0
    nt.links.new(tc, f1.inputs["Vector"]), nt.links.new(f1.outputs["Fac"], f2.inputs[0])
    nt.links.new(mx.outputs[0], mu.inputs[1]), nt.links.new(f2.outputs[0], mu.inputs[2]), nt.links.new(mu.outputs[0], p.inputs["Base Color"])
    m2.inputs["Scale"].default_value, m2.inputs["Detail"].default_value = 34, 10
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.75, 0.02
    nt.links.new(tc, m2.inputs["Vector"]), nt.links.new(m2.outputs["Fac"], bp.inputs["Height"])
    if p.inputs["Normal"].links:
        nt.links.new(p.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    nt.links.new(bp.outputs[0], p.inputs["Normal"])
    return m


def clawed():
    """Old grey plank; where the point attribute `raw` is 1 the wood is fresh."""
    m = U._wood("mp_claw", (0.150, 0.128, 0.105), (0.070, 0.058, 0.047), "z", 1.0, 0.55)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    at, mx = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMixRGB")
    at.attribute_name = "raw"
    mx.inputs[2].default_value = (0.520, 0.310, 0.145, 1)
    nt.links.new(at.outputs["Fac"], mx.inputs[0]), nt.links.new(src, mx.inputs[1]), nt.links.new(mx.outputs[0], p.inputs["Base Color"])
    return m


def mats():
    m = dict(BT.mats())
    n, g = D.mat, Q.gloss
    cloth = lambda nm, a, b, sc=420, bu=0.30: n(nm, a, 0.95, b, sc, bu)    # noqa: E731
    wood = lambda nm, a, b, al, sc=1.0, bu=0.5: U._wood(nm, a, b, al, sc, bu)    # noqa: E731
    gr, gd = (0.160, 0.138, 0.113), (0.078, 0.065, 0.053)
    m.update(
        dirt=_a(dirt()), claw=_a(clawed()), plz=_a(wood("mp_plz", gr, gd, "z")), plx=_a(wood("mp_plx", gr, gd, "x")), ply=_a(wood("mp_ply", gr, gd, "y")),
        tinr=_a(BI._metal(n("mp_tin", (0.300, 0.290, 0.275), 0.55, (0.215, 0.120, 0.070), 1.7, 0.15), 0.55)), iron_=_a(BI._metal(n("mp_iron", (0.075, 0.066, 0.060), 0.55, (0.120, 0.062, 0.036), 16, 0.4), 0.6)),
        steel=BI._metal(n("mp_steel", (0.460, 0.455, 0.440), 0.32, (0.360, 0.355, 0.345), 60, 0.1), 0.85), brassy=BI._metal(n("mp_brassy", (0.560, 0.400, 0.150), 0.30, (0.440, 0.300, 0.105), 60, 0.1), 0.85),
        hay=n("mp_hay", (0.500, 0.365, 0.145), 0.9, (0.330, 0.225, 0.085), 60, 0.8), hays=n("mp_hays", (0.560, 0.420, 0.185), 0.75, (0.400, 0.285, 0.115), 9), cord=n("mp_cord", (0.330, 0.250, 0.150), 1.0, (0.230, 0.170, 0.100), 240, 0.6),
        blade=_a(n("mp_blade", (0.270, 0.225, 0.095), 0.85, (0.160, 0.150, 0.062), 5)), plume=_a(n("mp_plume", (0.690, 0.640, 0.540), 0.9, (0.560, 0.510, 0.420), 30)),
        lime=_a(n("mp_lime", (0.620, 0.600, 0.550), 0.95, (0.520, 0.500, 0.455), 2.2, 0.35)), roofc=_a(n("mp_roofc", (0.270, 0.105, 0.060), 0.9, (0.180, 0.070, 0.042), 6, 0.6)), green_=_a(n("mp_green", (0.060, 0.130, 0.095), 0.6, (0.045, 0.100, 0.074), 14, 0.2)),
        bark=_a(n("mp_bark", (0.175, 0.150, 0.125), 0.95, (0.085, 0.072, 0.060), 5, 1.2)), leafo=_a(n("mp_leafo", (0.070, 0.105, 0.036), 0.75, (0.040, 0.066, 0.022), 3)),
        woolt=_a(n("mp_woolt", (0.820, 0.790, 0.720), 0.95, (0.700, 0.665, 0.590), 46, 0.0)), wool=_a(n("mp_wool", (0.560, 0.510, 0.430), 1.0, (0.400, 0.355, 0.290), 46, 1.2)), sface=_a(n("mp_sface", (0.060, 0.050, 0.044), 0.85, (0.038, 0.032, 0.029), 40, 0.2)), seye=g(n("mp_seye", (0.200, 0.120, 0.030), 0.2), 0.12, 0.8),
        s_crm=_a(cloth("mp_crm", (0.440, 0.385, 0.290), (0.365, 0.318, 0.238))), s_den=_a(cloth("mp_den", (0.085, 0.130, 0.190), (0.062, 0.098, 0.146), 380)), s_och=_a(cloth("mp_och", (0.330, 0.190, 0.065), (0.260, 0.146, 0.050))), s_gry=_a(cloth("mp_gry", (0.170, 0.168, 0.160), (0.125, 0.124, 0.118))),
        t_brn=_a(cloth("mp_tbrn", (0.105, 0.068, 0.042), (0.078, 0.050, 0.031), 380)), t_blk=_a(cloth("mp_tblk", (0.034, 0.032, 0.032), (0.023, 0.022, 0.022), 380)), t_olv=_a(cloth("mp_tolv", (0.100, 0.098, 0.060), (0.074, 0.073, 0.045), 380)),
        cel=_a(cloth("mp_cel", (0.130, 0.330, 0.520), (0.092, 0.250, 0.410), 330, 0.55)), celb=_a(cloth("mp_celb", (0.110, 0.300, 0.490), (0.080, 0.225, 0.385), 240, 0.6)), blank=_a(cloth("mp_blank", (0.230, 0.200, 0.160), (0.165, 0.142, 0.112), 300, 0.5)), dogb=_a(cloth("mp_dogb", (0.300, 0.052, 0.040), (0.220, 0.036, 0.028), 300, 0.5)),
        feltk=_a(cloth("mp_feltk", (0.022, 0.021, 0.022), (0.015, 0.014, 0.015), 300, 0.4)), feltr=_a(cloth("mp_feltr", (0.300, 0.030, 0.026), (0.225, 0.021, 0.019), 300, 0.4)), feltn=_a(cloth("mp_feltn", (0.030, 0.040, 0.070), (0.021, 0.029, 0.052), 300, 0.4)), feltb=_a(cloth("mp_feltb", (0.130, 0.090, 0.055), (0.096, 0.066, 0.040), 300, 0.4)),
        ker_r=_a(cloth("mp_kerr", (0.330, 0.030, 0.026), (0.250, 0.022, 0.019), 300, 0.2)), ker_w=_a(cloth("mp_kerw", (0.580, 0.560, 0.510), (0.500, 0.480, 0.435), 300, 0.2)), ker_n=_a(cloth("mp_kern", (0.028, 0.038, 0.066), (0.020, 0.028, 0.049), 300, 0.2)),
        hairb=g(n("mp_hairb", (0.028, 0.019, 0.013), 0.6, (0.016, 0.011, 0.008), 900), 0.50, 0.4), hairm=g(n("mp_hairm", (0.085, 0.048, 0.026), 0.6, (0.055, 0.031, 0.017), 900), 0.50, 0.4),
        meskin=n("mp_meskin", (0.470, 0.290, 0.198), 0.5, (0.395, 0.240, 0.162), 26, 0.06), menail_=g(n("mp_menail", (0.560, 0.385, 0.300), 0.4), 0.35, 0.5),
        wallk=n("mp_wallk", (0.400, 0.455, 0.385), 0.95, (0.345, 0.396, 0.334), 3.0, 0.25), dado=n("mp_dado", (0.180, 0.245, 0.195), 0.7, (0.150, 0.208, 0.165), 5, 0.15), floork=wood("mp_floork", (0.215, 0.115, 0.062), (0.130, 0.068, 0.037), "y"), tablew=wood("mp_tablew", (0.265, 0.160, 0.088), (0.160, 0.092, 0.050), "y"), benchw=wood("mp_benchw", (0.230, 0.140, 0.078), (0.140, 0.082, 0.045), "y"), benchz=wood("mp_benchz", (0.230, 0.140, 0.078), (0.140, 0.082, 0.045), "z"),
        enam=g(n("mp_enam", (0.640, 0.630, 0.590), 0.25, (0.590, 0.580, 0.540), 8), 0.20, 0.6), rimb=g(n("mp_rimb", (0.030, 0.055, 0.130), 0.3), 0.25, 0.6), crust=n("mp_crust", (0.340, 0.165, 0.066), 0.55, (0.225, 0.100, 0.040), 22, 0.5), crumb=n("mp_crumb", (0.660, 0.540, 0.350), 0.95, (0.560, 0.440, 0.270), 40, 0.8),
        gourd=g(n("mp_gourd", (0.150, 0.075, 0.035), 0.4, (0.095, 0.046, 0.022), 12, 0.2), 0.34, 0.5), yerba=n("mp_yerba", (0.110, 0.135, 0.040), 1.0, (0.065, 0.082, 0.024), 200, 1.0), framew=g(wood("mp_framew", (0.145, 0.078, 0.040), (0.085, 0.045, 0.024), "z"), 0.4, 0.4), mount_=n("mp_mount", (0.590, 0.560, 0.480), 0.9, (0.550, 0.520, 0.445), 9),
        ribc=cloth("mp_ribc", (0.170, 0.390, 0.600), (0.140, 0.340, 0.540), 300, 0.1), ribw=cloth("mp_ribw", (0.680, 0.670, 0.640), (0.620, 0.610, 0.585), 300, 0.1), tongue_=n("mp_tongue", (0.420, 0.160, 0.140), 0.5),
        winp=_a(g(n("mp_winp", (0.030, 0.040, 0.050), 0.15), 0.10, 0.9)), phoneb_=g(n("mp_phoneb", (0.018, 0.018, 0.020), 0.35), 0.22, 0.6),
    )
    m["gold"], m["goldk"] = V.emit("mp_gold", (1.0, 0.40, 0.025), 1.6)
    q = m["brassy"].node_tree.nodes["Principled BSDF"].inputs
    q["Emission Color"].default_value, q["Emission Strength"].default_value = (1.0, 0.60, 0.14, 1), 0.10
    t_ = m["gold"].node_tree
    p_ = t_.nodes["Principled BSDF"]
    at_, ra_ = t_.nodes.new("ShaderNodeAttribute"), t_.nodes.new("ShaderNodeValToRGB")
    at_.attribute_name = "tone"
    e_ = ra_.color_ramp.elements
    e_[0].color, e_[1].color = (0.020, 0.006, 0.001, 1), (1.0, 0.56, 0.08, 1)
    e_.new(0.45).color = (0.62, 0.20, 0.012, 1)
    t_.links.new(at_.outputs["Fac"], ra_.inputs[0]), t_.links.new(ra_.outputs[0], p_.inputs["Emission Color"])
    m["white_e"], m["glint"] = n("mp_whe", (0.070, 0.040, 0.024), 0.25), V.emit("mp_glint", (0.85, 0.93, 1.0), 0.9)[0]
    m["pup"] = n("mp_pup", (0.004, 0.003, 0.002), 0.2)
    m["irisb"] = m["iris"].copy()                               # my brothers' eyes; in the evening there is something in them
    m["irisk"] = next(q for q in m["irisb"].node_tree.nodes if q.type == "BSDF_PRINCIPLED")
    m["irisk"].inputs["Emission Color"].default_value, m["irisk"].inputs["Emission Strength"].default_value = (1.0, 0.46, 0.05, 1), 0.0
    m["osd"], m["osdr"] = V.emit("mp_osd", (0.86, 0.92, 0.88), 1.1)[0], V.emit("mp_osdr", (1.0, 0.05, 0.03), 2.0)[0]
    m["scr"], m["scrk"] = V.emit("mp_scr", (0.030, 0.045, 0.075), 1.0)
    m["dig"], m["digk"] = V.emit("mp_dig", (0.90, 0.95, 1.0), 2.4)
    m["wing"], m["wingk"] = V.emit("mp_wing", (1.0, 0.56, 0.22), 0.0)
    m["disc"], m["disck"] = V.emit("mp_disc", (1.0, 0.27, 0.055), 1.9)
    m["flam"], m["flamk"] = V.emit("mp_flam", (1.0, 0.52, 0.14), 6.0)
    q = bpy.data.materials.new("mp_lglass")                     # the lantern's glass: clear, a little shine
    q.use_nodes = True
    nt = q.node_tree
    a, b, x = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeMixShader")
    a.inputs[0].default_value, b.inputs["Roughness"].default_value, x.inputs[0].default_value = (1.0, 0.93, 0.82, 1), 0.08, 0.07
    nt.links.new(a.outputs[0], x.inputs[1]), nt.links.new(b.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], nt.nodes["Material Output"].inputs[0])
    m["lglass"] = q
    m["farl"] = [_a(n(f"mp_far{k}", (0.050, 0.060, 0.036), 1.0, (0.026, 0.033, 0.020), 0.3, 0.0), q) for k, q in enumerate((0.0070, 0.0050))]
    return m


# ---------------------------------------------------------------- planks
def planking(name, x0, x1, y, z0, top, m, par, w=0.168, gap=0.006, seed=1, thick=0.030):
    """Upright planks from x0 to x1 in the plane y; top(x) says how high they go."""
    r, vs, fs = random.Random(seed), [], []
    x = x0
    while x < x1 - 0.02:
        a, b = x, min(x1, x + w * r.uniform(0.86, 1.14))
        if x1 - b < 0.05:
            b = x1
        d, k = r.gauss(0, 0.0035), len(vs)
        za, zb, z_ = top(a) - 0.004, top(b) - 0.004, z0 + r.uniform(0, 0.02)
        for u, zt in ((a + gap / 2, za), (b - gap / 2, zb)):
            vs += [(u, y + d - thick / 2, z_), (u, y + d + thick / 2, z_), (u, y + d + thick / 2, zt), (u, y + d - thick / 2, zt)]
        fs += [tuple(k + q for q in f) for f in ((0, 4, 7, 3), (1, 2, 6, 5), (0, 3, 2, 1), (4, 5, 6, 7), (3, 7, 6, 2), (0, 1, 5, 4))]
        x = b
    return E.solid(name, vs, fs, m, par, False)


def gouges(r, x0, x1, z0, z1, n, mid=None):
    """n strokes of a paw: (x, z at the top, slant, length, claws, spacing, depth, freshness, bend)."""
    out = []
    for _ in range(n):
        x = r.uniform(x0, x1) if mid is None or r.random() < 0.4 else mid + r.gauss(0, 0.20)
        L = r.uniform(0.34, 0.95)
        zt = min(z1, max(z0 + L * 0.8, r.gauss(z0 + (z1 - z0) * 0.68, (z1 - z0) * 0.26)))
        out.append((x, zt, r.gauss(0, 0.20), L, r.choice((4, 4, 4, 5)), r.uniform(0.030, 0.040), r.uniform(0.008, 0.019), r.uniform(0.35, 1.0) ** 0.7, r.gauss(0, 0.10)))
    return out


def clawpanel(name, x0, x1, z0, z1, cuts, m, par, y=0.0, seed=1, step=0.0045, seams=(), hole=None):
    """The outside of a wooden wall as one relief that faces -Y: planks, their grain, and what has been dragged through them."""
    nx, nz_ = int((x1 - x0) / step) + 1, int((z1 - z0) / step) + 1
    gx, gz_ = np.linspace(x0, x1, nx), np.linspace(z0, z1, nz_)
    X, Z = np.meshgrid(gx, gz_)
    r = np.random.default_rng(seed)
    smooth = lambda a, k: np.apply_along_axis(lambda q: np.convolve(q, np.ones(k) / k, "same"), 0, a)    # noqa: E731
    grain = smooth(r.normal(size=X.shape), 41) * 6.4
    ragged = smooth(r.normal(size=X.shape), 5) * 2.2
    dep = 0.0011 * grain
    for s in seams:
        dep += 0.0100 * np.exp(-((X - s) / 0.0042) ** 2)
    k = np.searchsorted(np.asarray(sorted(seams)), gx) if len(seams) else np.zeros(nx, int)
    dep += r.normal(0, 0.0030, 60)[k][None]
    raw, cut = np.zeros_like(X), np.zeros_like(X)
    for (x, zt, sl, L, nc, sp, dp, fr, bend) in cuts:
        for j in range(nc):
            off = (j - (nc - 1) / 2)
            top_ = zt - 0.012 * abs(off) * (1.6 if off < 0 else 1.0) - 0.004 * j
            ln = L * (1 - 0.09 * abs(off))
            sel = (gz_ < top_ + 0.01) & (gz_ > top_ - ln - 0.01)
            if not sel.any():
                continue
            u = np.clip((top_ - gz_[sel]) / ln, 0, 1)
            cx = x + off * sp * (1 + 0.16 * u) + (sl * u + bend * u * u) * L + 0.0016 * np.sin(u * 23 + j)
            e = np.clip(u / 0.05, 0, 1) ** 0.6 * (1 - u) ** 0.55
            w = (0.0054 + 0.0030 * e)[:, None]
            q = np.exp(-(((gx[None] - cx[:, None]) + 0.0011 * ragged[sel]) / w) ** 2) * e[:, None] * (0.82 + 0.16 * ragged[sel])
            cut[sel] = np.maximum(cut[sel], dp * q)
            raw[sel] = np.maximum(raw[sel], np.clip(q * 1.7 - 0.22, 0, 1) * fr)
            lip = np.exp(-((np.abs(gx[None] - cx[:, None]) - w * 1.7) / 0.0028) ** 2) * e[:, None]
            dep[sel] -= 0.0016 * lip * (0.6 + 0.5 * ragged[sel])
    dep = dep + cut
    keep = np.ones((nz_ - 1, nx - 1), bool)
    xc, zc = (gx[:-1] + gx[1:]) / 2, (gz_[:-1] + gz_[1:]) / 2
    for s in seams:
        keep[:, np.abs(xc - s) < step * 0.55] = False
    if hole:                                                    # clawed right through: a ragged slot
        hx, hz, hw, hh = hole
        ang = np.arctan2((zc[:, None] - hz) / hh, (xc[None] - hx) / hw)
        rad = np.hypot((zc[:, None] - hz) / hh, (xc[None] - hx) / hw)
        rim = lambda a: 1 + 0.10 * np.sin(5 * a + 1) + 0.05 * np.sin(11 * a) + 0.46 * np.sin(a) ** 2 * (np.abs(((np.cos(a) * 2.7 + 0.2 * np.sin(a)) % 1.0) - 0.42) - 0.27)    # noqa: E731  (long splinters along the grain)
        keep &= rad > rim(ang)
        rv, av = np.hypot((Z - hz) / hh, (X - hx) / hw), np.arctan2((Z - hz) / hh, (X - hx) / hw)
        pad = np.pad(keep, 1, constant_values=True)
        n_ = pad[:-1, :-1].astype(int) + pad[:-1, 1:] + pad[1:, :-1] + pad[1:, 1:]
        edge = (n_ < 4) & (n_ > 0) & (rv < 1.9)                 # the rim of the hole lies on its line, not on the grid
        f_ = np.where(edge, rim(av) / np.maximum(rv, 1e-3), 1.0)
        X, Z = hx + (X - hx) * f_, hz + (Z - hz) * f_
        rr = np.hypot((Z - hz) / hh, (X - hx) / hw)
        raw = np.maximum(raw, np.clip(1.7 - rr, 0, 1) * 0.9)
        dep += 0.012 * np.clip(1.9 - rr, 0, 1)
    i = np.arange(nx * nz_).reshape(nz_, nx)
    fc = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[keep]
    o = E.solid(name, np.stack([X.ravel(), (y + dep).ravel(), Z.ravel()], 1), fc.tolist(), m, par)
    o.data.attributes.new("raw", "FLOAT", "POINT").data.foreach_set("value", np.clip(raw, 0, 1).astype(np.float32).ravel())
    return o


# ---------------------------------------------------------------- hay
def bale_mesh(m, seed=1):
    """A small square bale: pressed straw, two cords."""
    r = np.random.default_rng(seed)
    L, w, h = 0.92, 0.45, 0.37
    vs, fs, mi = [], [], []

    def add(P, F, k):
        b = len(vs)
        vs.extend(map(tuple, P)), fs.extend(tuple(b + q for q in f) for f in F), mi.extend([k] * len(F))
    n = 26
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)):
        u, v = np.meshgrid(np.linspace(-0.5, 0.5, n), np.linspace(-0.5, 0.5, n))
        d = [None] * 3
        o1, o2 = [q for q in (0, 1, 2) if q != ax]
        e = np.maximum(np.abs(u), np.abs(v))
        d[ax] = s * 0.5 * (1 - 0.10 * np.clip((e - 0.42) / 0.08, 0, 1) ** 2) + 0 * u
        d[o1], d[o2] = u * (1 - 0.0 * e), v
        P = np.stack(d, -1).reshape(-1, 3) * (L, w, h)
        P[:, ax] += s * (r.normal(0, 0.006, len(P)) - 0.020 * (np.exp(-((np.abs(P[:, 0]) - 0.21) / 0.020) ** 2) if ax != 0 else 0))
        i = np.arange(n * n).reshape(n, n)
        F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        add(P, F if s * (1 if ax != 1 else -1) > 0 else F[:, ::-1], 0)
    for _ in range(1500):                                       # loose straws on every side
        ax = r.choice(3, p=(0.14, 0.43, 0.43))
        s = r.choice((-1, 1))
        p = r.uniform(-0.5, 0.5, 3) * (L, w, h)
        p[ax] = s * 0.5 * (L, w, h)[ax] - s * 0.004
        a = r.normal(size=3) * (1.0, 1.0, 1.0)
        a[ax] = s * abs(r.normal()) * 0.35
        a /= np.linalg.norm(a)
        q = np.cross(a, r.normal(size=3))
        q = q / np.linalg.norm(q) * r.uniform(0.0011, 0.0022)
        l_ = r.uniform(0.04, 0.15)
        add([p - q, p + q, p + a * l_ + q * 0.7, p + a * l_ - q * 0.7], [(0, 1, 2, 3)], 1)
    for x in (-0.21, 0.21):
        ring = [(x, -w / 2 + 0.012, -h / 2 + 0.012), (x, w / 2 - 0.012, -h / 2 + 0.012), (x, w / 2 - 0.012, h / 2 - 0.012), (x, -w / 2 + 0.012, h / 2 - 0.012)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            a, b = V3(a), V3(b)
            d = (b - a).normalized()
            t = d.cross(V3((1, 0, 0)))
            P = [c + (V3((1, 0, 0)) * C(q) + t * S(q)) * 0.0035 for c in (a, b) for q in (0, PI / 2, PI, 1.5 * PI)]
            add(P, [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)], 2)
    me = bpy.data.meshes.new("mp_bale")
    me.from_pydata(vs, [], fs)
    for q in ("hay", "hays", "cord"):
        me.materials.append(m[q])
    me.polygons.foreach_set("material_index", mi)
    me.update()
    return me


def straws(name, P0, m, par, seed=1, long=(0.05, 0.20), up=0.012, w=0.0016):
    """Loose straw lying about: one bent blade per point of P0 (n, 3)."""
    r = np.random.default_rng(seed)
    n = len(P0)
    a, L = r.uniform(0, 2 * PI, n), r.uniform(*long, n)
    u = np.linspace(-0.5, 0.5, 5)
    d = np.stack([np.cos(a), np.sin(a), r.normal(0, 0.10, n)], 1)
    P = P0[:, None] + d[:, None] * (u[None, :, None] * L[:, None, None])
    P[..., 2] += np.abs(r.normal(0, up, n))[:, None] * (1 - (2 * u[None]) ** 2) + 0.003
    return E.ribbons(name, P, np.full(5, w), m, par)


# ---------------------------------------------------------------- the barn
class Barn:
    """Front in the plane y = 0, looking at the yard (-Y); inside from y 0 to DB. set(on, open_=(left, right) degrees, bolt outside 0..1, bolt inside 0..1, second lock 0..1)"""

    def __init__(self, m, rng, sc):
        e = self.root = H.empty("bn_root")
        self.m = m
        roof = lambda x: HE + (HR - HE) * (1 - abs(x) / WB)    # noqa: E731
        # the front: planks with claw marks next to the door, plain ones beyond and above
        r = random.Random(12)
        for s in (-1, 1):
            a, b = (DW, DW + 0.86) if s > 0 else (-DW - 0.86, -DW)
            sm = [a + 0.172 * k for k in range(0, 6)]
            clawpanel("bn_jamb", a, b, 0.02, DH + 0.30, gouges(r, a + 0.06, b - 0.10, 0.5, 2.5, 7), m["claw"], e, -0.018, 7 + s, 0.0065, sm)
            planking("bn_f", a, b, 0.002, 0.02, lambda x: DH + 0.30, m["plz"], e, 0.172, 0.0, 3 + s, 0.022)
            planking("bn_f", *((b, WB) if s > 0 else (-WB, a)), 0.0, 0.02, roof, m["plz"], e, seed=5 + s)
            planking("bn_f", *((DW, b) if s > 0 else (a, -DW)), 0.0, DH + 0.30, roof, m["plz"], e, seed=15 + s)
        planking("bn_f", -DW, DW, 0.0, DH + 0.17, roof, m["plz"], e, seed=9)
        bx("bn_lint", (0, 0.055, DH + 0.10), (2 * DW + 0.62, 0.17, 0.20), m["plx"], e, 0.012)
        for s in (-1, 1):
            bx("bn_post", (s * (DW + 0.085), 0.085, (DH + 0.1) / 2), (0.16, 0.15, DH + 0.1), m["plz"], e, 0.012)
        # back and sides
        o = planking("bn_b", -WB, WB, 0.0, 0.02, roof, m["plz"], e, seed=21)
        o.location = (0, DB, 0)
        for s in (-1, 1):
            o = planking("bn_s", 0.0, DB, 0.0, 0.02, lambda x: HE, m["plz"], e, gap=0.009, seed=30 + s)
            o.matrix_local = tr((s * WB, 0, 0)) @ rot(PI / 2, 4, "Z")
        # posts, ties, rafters
        for y in (0.10, 2.90, 5.70, DB - 0.10):
            for s in (-1, 1):
                bx("bn_p", (s * (WB - 0.11), y, HE / 2), (0.17, 0.17, HE), m["plz"], e, 0.014)
            if y > 1:
                bx("bn_t", (0, y, HE - 0.10), (2 * WB - 0.1, 0.13, 0.20), m["plx"], e, 0.014)
                bx("bn_k", (0, y, (HE + HR) / 2 - 0.1), (0.13, 0.13, HR - HE - 0.2), m["plz"], e, 0.012)
        ang = math.atan2(HR - HE, WB)
        for s in (-1, 1):
            for k in range(5):
                u = 0.08 + k * 0.22
                bx("bn_r", (s * WB * (1 - u), DB / 2, HE + (HR - HE) * u - 0.045), (0.06, DB, 0.09), m["ply"], e, 0.006)
            nx = 1040
            y_, v = np.meshgrid(np.linspace(-0.35, DB + 0.3, nx), np.linspace(-0.08, 1.0, 5))
            z_ = HE + (HR - HE) * v + 0.026 + 0.0115 * np.sin(y_ * 2 * PI / 0.076) + 0.006 * np.sin(y_ * 1.7 + v)
            i = np.arange(nx * 5).reshape(5, nx)
            f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            E.solid("bn_roof", np.stack([(s * WB * (1 - v)).ravel(), y_.ravel(), z_.ravel()], 1), f, m["tinr"], e)
        del ang
        # the floor: earth and straw
        gx, gy = np.meshgrid(np.linspace(-WB - 0.02, WB + 0.02, 90), np.linspace(-0.02, DB, 100))
        z = 0.012 + 0.012 * V.nz(gx.ravel(), gy.ravel(), 1.9, 3) + 0.005 * V.nz(gx.ravel(), gy.ravel(), 7, 5)
        i = np.arange(9000).reshape(100, 90)
        o = E.solid("bn_floor", np.stack([gx.ravel(), gy.ravel(), z], 1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["dirt"], e)
        o.data.attributes.new("road", "FLOAT", "POINT").data.foreach_set("value", np.ones(9000, np.float32))
        q = np.random.default_rng(6)
        n = 5200
        P = np.stack([q.uniform(-WB + 0.1, WB - 0.1, n), q.uniform(0.1, DB - 0.2, n) , np.full(n, 0.022)], 1)
        straws("bn_straw", P, m["hays"], e, 3)
        # hay on both sides, a gap in the middle
        me = bale_mesh(m)
        sp = []
        for s in (-1, 1):
            for lv in range(5):
                for k in range(8):
                    y0 = 3.55 + 0.48 * k + (0.10 if lv % 2 else 0)
                    if lv > 2 + (k * 7 + lv * 3) % 3 or y0 > DB - 0.35 or (s < 0 and y0 < 4.4):
                        continue
                    sp.append((s * (WB - 0.62 - 0.05 * lv + rng.gauss(0, 0.02)), y0, 0.20 + 0.372 * lv, 1.0, rng.gauss(0, 0.03)))
        for x, y, z, a in ((-0.55, 7.9, 0.20, 0.1), (0.45, 7.95, 0.20, -0.05), (-0.05, 7.92, 0.572, 0.06), (1.28, 7.9, 0.20, 0.02), (-1.42, 7.9, 0.20, 0.0)):
            sp.append((x, y, z, 1.0, a))
        self.bales = W.scatter("bn_bales", me, sp)
        self.bales.parent = e
        self.one = me
        # the leaves of the door
        self.leaf = []
        for s in (-1, 1):
            h = H.empty("bn_hinge", e, (s * DW, -0.004, 0.0))
            wd = DW - 0.0125
            a, b = (0.0, wd) if s < 0 else (-wd, 0.0)
            pw = wd / 7
            sm = [a + pw * k for k in range(1, 7)]
            cr = random.Random(40 + s)
            hole = (wd - 0.052, 2.150, 0.030, 0.078) if s < 0 else None
            clawpanel("bn_out", a, b, 0.045, DH - 0.02, gouges(cr, a + 0.10, b - 0.10, 0.55, 2.55, 25, b - 0.22 if s < 0 else a + 0.22), m["claw"], h, -0.030, 50 + s, 0.0045, sm, hole)
            it = []
            for k in range(7):
                x_ = a + pw * (k + 0.5)
                if hole and k == 6:                             # the plank with the slot in it: two halves
                    it += [(tr((x_, -0.004, (0.045 + 2.050) / 2)), (pw - 0.006, 0.026, 2.005)), (tr((x_, -0.004, (2.228 + DH - 0.02) / 2)), (pw - 0.006, 0.026, DH - 0.02 - 2.228))]
                else:
                    it.append((tr((x_, -0.004, DH / 2 + 0.012)), (pw - 0.006, 0.026, DH - 0.066)))
            BZ.boxes("bn_in", it, m["plz"], h)
            for z in (0.34, 1.36, 2.42):
                bx("bn_bat", ((a + b) / 2, 0.026, z), (wd - 0.03, 0.032, 0.135), m["plx"], h, 0.004)
            for z0, z1 in ((0.42, 1.28), (1.44, 2.34)):
                L = math.hypot(wd - 0.20, z1 - z0)
                o = bx("bn_br", (0, 0, 0), (L, 0.028, 0.115), m["plx"], h, 0.004)
                o.matrix_local = tr(((a + b) / 2, 0.026, (z0 + z1) / 2)) @ rot(-s * math.atan2(z1 - z0, wd - 0.20) * 1.0, 4, "Y")
            for z in (0.34, 2.42):
                bx("bn_strap", (-s * wd * 0.375, -0.040, z), (wd * 0.74, 0.008, 0.052), m["iron_"], h, 0.003)
                lathe("bn_pin", [(0.014, -0.045), (0.014, 0.045)], m["iron_"], h, (0, -0.030, z), n=16)
            self.leaf.append((h, s))
        # the bolt on their side, the bolt on mine
        self.bolts = []
        for side, y, z in ((-1, -0.062, 1.225), (1, 0.066, 1.225)):
            for hinge, x in ((0, DW - 0.36), (0, DW - 0.10), (1, -DW + 0.11)):
                h = self.leaf[hinge][0]
                for dz in (-0.024, 0.024):
                    bx("bn_stp", (x, y - side * 0.012, z + dz), (0.030, 0.034, 0.010), m["iron_"], h, 0.002)
                bx("bn_stp", (x, y + side * 0.012, z), (0.030, 0.008, 0.058), m["iron_"], h, 0.002)
                bx("bn_plate", (x, y - side * 0.028, z), (0.060, 0.006, 0.100), m["iron_"], h, 0.002)
            b_ = H.empty("bn_bolt", self.leaf[0][0], (DW - 0.36, y - side * 0.002, z))
            o = lathe("bn_rod", [(0.0, -0.20), (0.0125, -0.196), (0.0125, 0.294), (0.0, 0.300)], m["steel"], b_, n=20)
            o.matrix_local = rot(PI / 2, 4, "Y")
            k_ = lathe("bn_knob", [(0.0085, 0.0), (0.0085, 0.045), (0.017, 0.052), (0.019, 0.064), (0.013, 0.074), (0.0, 0.076)], m["steel"], b_, n=20)
            k_.matrix_local = tr((-0.075, 0, 0)) @ rot(-side * PI / 2, 4, "X")
            self.bolts.append((b_, y - side * 0.002, z, side))
        # my second lock: a chain through two rings and a padlock
        q = self.lock2 = H.empty("bn_lock2", e)
        for s in (-1, 1):
            o = B.torus("bn_ring", 0.026, 0.0055, 0, m["iron_"], q, 1.0)
            o.matrix_local = tr((s * 0.105, 0.070, 1.520)) @ rot(PI / 2, 4, "Y")
            bx("bn_plate", (s * 0.105, 0.046, 1.520), (0.058, 0.010, 0.085), m["iron_"], q, 0.002)
        P = [V3((x, 0.084 + 0.010 * C(x * 30), 1.520 - 0.075 * (1 - (x / 0.115) ** 2) + dz)) for x, dz in [(-0.115 + 0.23 * k / 14, 0.0) for k in range(15)]]
        for k in range(14):
            c = (P[k] + P[k + 1]) / 2
            d = (P[k + 1] - P[k]).normalized()
            o = B.torus("bn_link", 0.0105, 0.0030, 0, m["steel"], q, 1.0)
            o.matrix_local = tr(c) @ d.to_track_quat("X", "Z").to_matrix().to_4x4() @ rot(PI / 2 * (k % 2), 4, "X") @ Matrix.Diagonal((1.30, 0.80, 1, 1))
        p = self.pad = H.empty("bn_pad", q, (0.0, 0.098, 1.425))
        bx("bn_padb", (0, 0, -0.050), (0.066, 0.026, 0.058), m["brassy"], p, 0.006)
        self.shk = H.empty("bn_shk", p)
        D.tube("bn_shkt", [V3((-0.021, 0, -0.024))] + [V3((0.021 * -C(a), 0, 0.012 + 0.021 * S(a))) for a in np.linspace(0, PI, 14)] + [V3((0.021, 0, -0.024))], 0.0046, m["steel"], self.shk)
        lathe("bn_keyh", [(0.0, 0.0), (0.0052, 0.0)], m["pup"], p, n=14).matrix_local = tr((0, 0.0135, -0.050)) @ rot(-PI / 2, 4, "X")
        # a lantern on a nail, a saddle rack, a fork
        self.lant = H.empty("bn_lant", e, (-1.72, 0.20, 1.98))
        lathe("bn_lb", [(0.0, 0.0), (0.062, 0.0), (0.066, 0.012), (0.062, 0.055), (0.030, 0.068), (0.030, 0.080)], m["tin"], self.lant, (0, 0, -0.30), n=30)
        lathe("bn_lg", [(0.030, 0.080), (0.050, 0.110), (0.052, 0.150), (0.034, 0.195)], m["lglass"], self.lant, (0, 0, -0.30), n=30, cap=False).visible_shadow = False
        lathe("bn_lt", [(0.034, 0.195), (0.046, 0.200), (0.030, 0.232), (0.012, 0.240), (0.0, 0.241)], m["tin"], self.lant, (0, 0, -0.30), n=30)
        D.tube("bn_lh", [V3((0.055 * -C(a), 0, -0.20 + 0.16 * S(a) ** 0.7)) for a in np.linspace(0.05, PI - 0.05, 20)], 0.0025, m["iron_"], self.lant)
        lathe("bn_lf", [(0.0, 0.0), (0.008, 0.008), (0.0085, 0.018), (0.004, 0.034), (0.0, 0.042)], m["wing"], self.lant, (0, 0, -0.205), n=14).visible_shadow = False
        D.tube("bn_fork", [V3((-1.62, 0.16, 0.05)), V3((-1.70, 0.11, 1.65))], 0.017, m["benchz"], e)
        self.set()

    def set(self, on=True, open_=(0.0, 0.0), out=0.0, mine=0.0, second=None):
        self.root.location = (0, 0, 0) if on else (0, 0, -500)
        for (h, s), a in zip(self.leaf, open_):
            h.rotation_euler = (0, 0, math.radians(a) * (1 if s > 0 else -1))
        for (b, y, z, side), k in zip(self.bolts, (out, mine)):
            b.location = (DW - 0.36 + 0.185 * k, y, z)
        self.lock2.location = (0, 0, 0) if second is not None else (0, 0, -500)
        if second is not None:
            self.shk.location = (0, 0, 0.016 * (1 - second))

    def handle(self, i):
        """Where the knob of bolt i (0 theirs, 1 mine) is right now."""
        b, y, z, side = self.bolts[i]
        return b.matrix_world @ V3((-0.075, side * 0.060, 0))


# ---------------------------------------------------------------- the yard and the plain
def gz(x, y):
    return 0.05 * S(x * 0.13 + 1) * S(y * 0.11) * min(1, max(0, (math.hypot(x, y + 8) - 9) / 10))


def ombu(m, par, at, seed=3, k=1.0):
    """The tree of the plain: a foot like poured wax, a wide low crown."""
    r = random.Random(seed)
    e = H.empty("yd_ombu", par, at)
    e.scale = (k,) * 3
    rows = []
    for z in (-0.1, 0.0, 0.10, 0.25, 0.5, 0.9, 1.4, 2.0):
        row = []
        for i in range(64):
            a = 2 * PI * i / 64
            q = 0.55 + 1.25 * math.exp(-max(0, z) / 0.28) * (0.6 + 0.4 * S(6 * a + 0.4) + 0.2 * S(11 * a)) + 0.05 * S(5 * a + z)
            row.append((C(a) * q, S(a) * q, z + 0.05 * noise.noise(V3((C(a) * 2, S(a) * 2, z)))))
        rows.append(row)
    D.loft("yd_foot", rows, m["bark"], e)
    tips = []

    def limb(p, d, L, w, dep):
        pts, q = [p], p.copy()
        for _ in range(4):
            d = (d + V3((r.gauss(0, 0.16), r.gauss(0, 0.16), 0.10 * r.random()))).normalized()
            q = q + d * L / 4
            pts.append(q.copy())
        D.loft("yd_limb", [[tuple(c + V3((C(a), S(a) * 0.9, -S(a) * 0.3)) * w * (1 - 0.40 * j / 4)) for a in [2 * PI * i / 14 for i in range(14)]] for j, c in enumerate(pts)], m["bark"], e)
        if dep == 0:
            tips.extend((pts[2], pts[3], pts[4]))
            return
        for _ in range(3):
            a = r.uniform(0, 6.283)
            limb(pts[-1] - d * 0.05, (d + V3((C(a), S(a), 0.15)) * 0.75).normalized(), L * 0.72, w * 0.62, dep - 1)
    for j in range(6):
        a = 2 * PI * j / 6 + r.uniform(-0.3, 0.3)
        limb(V3((C(a) * 0.22, S(a) * 0.22, 1.75)), V3((C(a) * 0.85, S(a) * 0.85, 0.62)).normalized(), 1.75, 0.30, 2)
    g = np.random.default_rng(seed)
    T_ = np.array([tuple(t) for t in tips])
    n = 26000
    c = T_[g.integers(len(T_), size=n)] + g.normal(size=(n, 3)) * (0.42, 0.42, 0.26)
    a = g.normal(size=(n, 3)) * (1, 1, 0.5)
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(a, g.normal(size=(n, 3)))
    b /= np.linalg.norm(b, axis=1)[:, None]
    s = g.uniform(0.045, 0.080, n)[:, None]
    P = np.stack([c - a * s, c + b * s * 0.42, c + a * s, c - b * s * 0.42], 1).reshape(-1, 3)
    E.solid("yd_crown", P, np.arange(4 * n).reshape(-1, 4), m["leafo"], e, False)
    return e


class Pump:
    """The wind pump: a tower of angle iron, a wheel of eighteen blades, a tail. set(turn)"""

    def __init__(self, m, par, at, h=7.6):
        e = H.empty("yd_pump", par, at)
        it = []
        leg = lambda z: 0.92 * (1 - z / h) + 0.12    # noqa: E731

        def bar(a, b, w):
            a, b = V3(a), V3(b)
            it.append((tr((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4(), (w, w, (b - a).length)))
        zs = [h * (1 - (1 - k / 6) ** 1.25) for k in range(7)]
        cs = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(6):
            q0, q1 = leg(zs[k]), leg(zs[k + 1])
            for j in range(4):
                a, b = cs[j], cs[(j + 1) % 4]
                bar((a[0] * q0, a[1] * q0, zs[k]), (a[0] * q1, a[1] * q1, zs[k + 1]), 0.060)
                bar((a[0] * q0, a[1] * q0, zs[k]), (b[0] * q1, b[1] * q1, zs[k + 1]), 0.026)
                bar((a[0] * q1, a[1] * q1, zs[k + 1]), (b[0] * q1, b[1] * q1, zs[k + 1]), 0.034)
        bar((0, 0, 0), (0, 0, h), 0.030)
        BZ.boxes("yd_tower", it, m["steel"], e)
        self.head = H.empty("yd_head", e, (0, 0, h + 0.16))
        bx("yd_gear", (0, 0, 0), (0.22, 0.46, 0.26), m["steel"], self.head, 0.03)
        bx("yd_boom", (0, 0.95, 0.02), (0.05, 1.7, 0.05), m["steel"], self.head, 0)
        E.solid("yd_tail", [(0.0, 1.25, -0.18), (0.0, 2.25, -0.42), (0.0, 2.25, 0.46), (0.0, 1.25, 0.22)], [(0, 1, 2, 3)], m["tinr"], self.head, False)
        w = self.wheel = H.empty("yd_wheel", self.head, (0, -0.34, 0.02))
        vs, fs = [], []
        for k in range(18):
            a = 2 * PI * k / 18
            for r_, q in ((0.46, 0.055), (0.80, 0.110), (1.22, 0.165)):
                for s in (-1, 1):
                    b_ = a + s * q / r_ * 0.95
                    vs.append((C(b_) * r_, s * 0.055 * r_, S(b_) * r_))
            b = 6 * k
            fs += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)]
        E.solid("yd_blades", vs, fs, m["tinr"], w, False)
        for r_ in (0.50, 1.16):
            D.tube("yd_hoop", [V3((C(a) * r_, 0.02, S(a) * r_)) for a in np.linspace(0, 2 * PI, 49)], 0.012, m["steel"], w)
        for k in range(6):
            D.tube("yd_spoke", [V3((0, 0, 0)), V3((C(k * PI / 3) * 1.18, 0.02, S(k * PI / 3) * 1.18))], 0.013, m["steel"], w)
        self.root = e

    def set(self, a, yaw=0.35):
        self.wheel.rotation_euler = (0, a, 0)
        self.head.rotation_euler = (0, 0, yaw)


def sheep_obs(m, name="yd_sheep"):
    """One sheep, standing, looking along -Y, 0.86 m at the shoulder: a cloud on black legs."""
    e = H.empty(name)
    rows = []
    for j in range(26):
        th = PI * (j + 0.02) / 25.04
        row = []
        for i in range(56):
            a = 2 * PI * i / 56
            d = V3((S(th) * C(a), -C(th), S(th) * S(a)))
            q = 1 + 0.085 * (1 - abs(noise.noise(d * 5.2))) ** 3 + 0.05 * noise.noise(d * 9) + 0.10 * noise.noise(d * 1.6)
            row.append((d.x * 0.275 * q, d.y * 0.50 * q + 0.10, 0.66 + d.z * 0.285 * q * (1.0 if d.z > 0 else 0.88)))
        rows.append(row)
    D.loft(name + "_w", rows, m["wool"], e)
    neck = H.empty(name + "_n", e, (0, -0.36, 0.80))
    D.loft(name + "_nk", [[(C(a) * w, y + S(a) * w * 0.4, z + S(a) * w) for a in [2 * PI * i / 24 for i in range(24)]] for y, z, w in ((0.10, -0.06, 0.17), (-0.02, 0.04, 0.150), (-0.10, 0.12, 0.118), (-0.14, 0.17, 0.085))], m["wool"], neck)
    D.loft(name + "_hd", [[(C(a) * w, y + S(a) * h * 0.30, z + S(a) * h) for a in [2 * PI * i / 24 for i in range(24)]] for y, z, w, h in ((-0.07, 0.20, 0.050, 0.060), (-0.11, 0.205, 0.072, 0.080), (-0.17, 0.185, 0.068, 0.074), (-0.24, 0.150, 0.050, 0.056), (-0.300, 0.118, 0.040, 0.043), (-0.325, 0.106, 0.026, 0.028), (-0.332, 0.102, 0.006, 0.008))], m["sface"], neck)
    CN.heap(name + "_tf", m["wool"], neck, (0, -0.085, 0.262), (0.070, 0.070, 0.050), 3.0)
    for s in (-1, 1):
        D.loft(name + "_er", [[(s * (0.060 + 0.105 * u) , -0.105 + C(a) * w, 0.222 - 0.045 * u + S(a) * 0.010) for a in [2 * PI * i / 14 for i in range(14)]] for u, w in ((0, 0.016), (0.35, 0.030), (0.75, 0.026), (1.0, 0.006))], m["sface"], neck)
        lathe(name + "_ey", [(0.013 * S(q), 0.013 * C(q)) for q in np.linspace(0.02, PI - 0.02, 12)], m["seye"], neck, (s * 0.0585, -0.170, 0.210), n=16)
        bx(name + "_pu", (s * 0.0710, -0.174, 0.210), (0.003, 0.012, 0.005), m["pup"], neck, 0.001)
    for x, y in ((-0.13, -0.20), (0.13, -0.20), (-0.13, 0.40), (0.13, 0.40)):
        D.loft(name + "_lg", [[(x + C(a) * w, y + S(a) * w, z) for a in [2 * PI * i / 14 for i in range(14)]] for z, w in ((0.50, 0.050), (0.30, 0.032), (0.24, 0.036), (0.08, 0.025), (0.045, 0.034), (0.0, 0.036))], m["sface"], e)
    return e, neck


class Yard:
    """Everything outside. set(on, wheel angle, seconds, window light 0..1)"""

    def __init__(self, m, rng, sc):
        e = self.root = H.empty("yd_root")
        xs = np.concatenate([np.linspace(-260, -34, 22), np.linspace(-32, -9, 40), np.linspace(-8.8, 8.8, 170), np.linspace(9, 32, 40), np.linspace(34, 260, 22)])
        ys = np.concatenate([np.linspace(-280, -46, 22), np.linspace(-44, -24, 34), np.linspace(-23.6, 1.0, 230), np.linspace(1.5, 24, 34), np.linspace(27, 260, 20)])
        X, Y = np.meshgrid(xs, ys)
        x, y = X.ravel(), Y.ravel()
        nz_ = V.nz(x, y, 0.33, 3)
        d = np.hypot(np.maximum(np.abs(x) - 5.2, 0), np.maximum(np.abs(y + 9.5) - 9.0, 0))
        road = np.clip(0.9 - d / 2.2 + 0.55 * nz_, 0, 1)
        z = 0.05 * np.sin(x * 0.13 + 1) * np.sin(y * 0.11) * np.clip((np.hypot(x, y + 8) - 9) / 10, 0, 1) + 0.022 * nz_ + 0.010 * V.nz(x, y, 2.3, 5) + 0.004 * V.nz(x, y, 7.0, 6)
        z -= 0.03 * ((np.abs(x) < WB + 0.05) & (y > -0.02) & (y < DB))
        nx, ny = len(xs), len(ys)
        i = np.arange(nx * ny).reshape(ny, nx)
        o = E.solid("yd_ground", np.stack([x, y, z], 1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["dirt"], e)
        o.data.attributes.new("road", "FLOAT", "POINT").data.foreach_set("value", road.astype(np.float32))
        inside = lambda a, b: abs(a) < WB + 0.25 and -0.3 < b < DB + 0.3 or 3.0 < a < 11.5 and HY - 6.5 < b < HY + 0.4    # noqa: E731
        bare = lambda a, b: math.hypot(max(abs(a) - 5.2, 0), max(abs(b + 9.5) - 9.0, 0))    # noqa: E731
        self.tall = []
        for k in range(2):
            me = GO.susuki(random.Random(50 + k), m, (0.86, 1.05)[k])
            sp = []
            while len(sp) < 330:
                a, b = rng.uniform(-42, 42), rng.uniform(-58, 34)
                if inside(a, b) or bare(a, b) < 7.5 or abs(a) < 7 and b < -20 and rng.random() < 0.8:
                    continue
                sp.append((a, b, gz(a, b) - 0.02, rng.uniform(0.7, 1.2), rng.gauss(0, 0.5)))
            p = W.scatter(f"yd_tall{k}", me, sp)
            p.parent = e
            self.tall.append(next(q for q in p.children))
        low = D.tuft(random.Random(4), m["blade"], 40, 0.17, 0.60)
        sp = []
        while len(sp) < 7500:
            a = rng.uniform(-30, 30) if rng.random() < 0.6 else rng.uniform(-13, 13)
            b = rng.uniform(-48, 24) if rng.random() < 0.6 else rng.uniform(-22, 1)
            q = bare(a, b)
            if inside(a, b) or q < 0.5 + 1.6 * rng.random() or math.hypot(a + 7.95, b + 4.75) < 0.30:
                continue
            sp.append((a, b, gz(a, b) - 0.01, rng.uniform(0.6, 1.5), rng.uniform(0, 6.28)))
        W.scatter("yd_low", low, sp).parent = e
        peb = D.rock_mesh(random.Random(8), D.mat("mp_peb", (0.215, 0.170, 0.125), 1.0, (0.140, 0.108, 0.080), 9, 0.4), 0.7)
        sp = [(rng.uniform(-8, 8), rng.uniform(-22, -0.4), 0.004, rng.uniform(0.006, 0.026) * (1 if rng.random() < 0.93 else 1.8), rng.uniform(0, 6.28)) for _ in range(5200)]
        W.scatter("yd_peb", peb, sp).parent = e
        for k, (R, h0) in enumerate(((150, 2.9), (260, 3.8))):  # rows of far trees where the plain ends
            rr = random.Random(5 + k)
            rows, n = [[], [], [], []], 520
            for j in range(n):
                a = 2 * PI * j / n
                g_ = min(1.0, max(0.0, 2.6 * noise.noise(V3((C(a) * 7.3, S(a) * 7.3, k * 9.0))) - 0.25)) ** 0.7
                h = 0.25 + h0 * g_ * (0.62 + 0.55 * noise.noise(V3((C(a) * 95, S(a) * 95, 3))) + 0.30 * rr.random())
                for l_, u in enumerate((0, 0.5, 0.85, 1.0)):
                    rows[l_].append((C(a) * (R + 0.6 * l_), S(a) * (R + 0.6 * l_) - 8, -0.5 + (h + 0.5) * u))
            D.loft("yd_far", rows, m["farl"][k], e, cap=False).visible_shadow = False
        self.pump = Pump(m, e, (-6.9, -15.8, 0))
        rows = [[(-5.0 + C(a) * q, -14.6 + S(a) * q, z_) for a in [2 * PI * j / 48 for j in range(48)]] for z_, q in ((0.0, 0.95), (0.62, 0.95), (0.62, 0.88), (0.10, 0.88))]
        D.loft("yd_tank", rows, m["tinr"], e, cap=False)
        self.tree = ombu(m, e, (9.6, -9.5, 0.0), 3, 0.95)
        self.house(m, e)
        self.fold(m, e, rng)

    # the house, low and white
    def house(self, m, par):
        e = self.hs = H.empty("yd_house", par, (7.2, HY, 0))
        BZ.boxes("yd_walls", [(tr((0, -2.6, 1.45)), (7.6, 5.0, 2.9))], m["lime"], e)
        bx("yd_base", (0, -0.085, 0.14), (7.64, 0.06, 0.28), m["roofc"], e, 0.01)
        for s in (-1, 1):
            E.solid("yd_roof", [(-4.1, -2.6 + s * 3.05, 2.82), (4.1, -2.6 + s * 3.05, 2.82), (4.1, -2.6, 3.95), (-4.1, -2.6, 3.95)], [(0, 1, 2, 3)], m["tinr"], e, False)
        for s in (-1, 1):
            E.solid("yd_gab", [(s * 3.79, -5.1, 2.85), (s * 3.79, -0.1, 2.85), (s * 3.79, -2.6, 3.92)], [(0, 1, 2)], m["lime"], e, False)
        bx("yd_dr", (-0.2, -0.085, 1.06), (0.94, 0.05, 2.12), m["green_"], e, 0.01)
        for x in (-2.35, 1.95):
            bx("yd_wn", (x, -0.090, 1.50), (0.86, 0.04, 1.06), m["wing"], e, 0)
            bx("yd_wnb", (x, -0.068, 1.50), (0.040, 0.03, 1.06), m["green_"], e, 0)
            bx("yd_wnb", (x, -0.068, 1.62), (0.86, 0.03, 0.040), m["green_"], e, 0)
            for s in (-1, 1):
                bx("yd_sht", (x + s * 0.66, -0.066, 1.50), (0.42, 0.045, 1.12), m["green_"], e, 0.006)
            bx("yd_sill", (x, -0.05, 0.945), (1.02, 0.14, 0.05), m["lime"], e, 0.006)
        for x in (-3.4, -1.15, 1.10, 3.4):
            bx("yd_pp", (x, 1.35, 1.14), (0.11, 0.11, 2.28), m["plz"], e, 0.01)
        bx("yd_pb", (0, 1.35, 2.32), (7.1, 0.10, 0.12), m["plx"], e, 0.01)
        E.solid("yd_prf", [(-3.8, 1.62, 2.36), (3.8, 1.62, 2.36), (3.8, -0.1, 2.80), (-3.8, -0.1, 2.80)], [(0, 1, 2, 3)], m["tinr"], e, False)
        bx("yd_bnch", (-2.35, 0.26, 0.44), (1.5, 0.32, 0.05), m["plx"], e, 0.008)
        for x in (-2.95, -1.75):
            bx("yd_bnch", (x, 0.26, 0.21), (0.05, 0.26, 0.42), m["plz"], e, 0.006)

    # the sheep behind the wire
    def fold(self, m, par, rng):
        e = self.pen = H.empty("yd_fold", par)
        x0, x1, y0, y1 = -14.5, -8.6, -8.6, -1.6
        it = []
        for x, y in [(x1, y0 + 1.4 * k) for k in range(6)] + [(x0 + 1.475 * k, y1) for k in range(4)] + [(x0 + 1.475 * k, y0) for k in range(4)]:
            it.append((tr((x, y, 0.56)) @ rot(rng.gauss(0, 0.03), 4, "X") @ rot(rng.gauss(0, 0.03), 4, "Y"), (0.085, 0.085, 1.20)))
        BZ.boxes("yd_posts", it, m["plz"], e)
        for z in (0.30, 0.55, 0.80, 1.05):
            for a, b in (((x1 - 0.045, y0, z), (x1 - 0.045, y1, z)), ((x0, y1 + 0.045, z), (x1, y1 + 0.045, z)), ((x0, y0 + 0.045, z), (x1, y0 + 0.045, z))):
                D.tube("yd_wire", [V3(a), V3(b)], 0.0032, m["steel"], e)
        self.flock = []
        for k, (x, y, a) in enumerate(((-9.75, -4.55, 1.05), (-10.7, -3.55, 1.25), (-10.15, -6.05, 0.95), (-11.7, -4.75, 1.45), (-11.4, -6.6, 1.15), (-12.8, -5.6, 1.35), (-12.5, -3.4, 1.55))):
            o, nk = sheep_obs(m, f"yd_shp{k}")
            o.parent = e
            o.location, o.rotation_euler, o.scale = (x, y, 0.0), (0, 0, a), (0.92 + 0.03 * (k % 3),) * 3
            self.flock.append((o, nk, a))
        # the bell collar in the grass
        q = self.collar = H.empty("yd_collar", par, (-8.05, -4.75, 0.035))
        q.rotation_euler = (0, 0, 0.5)
        P = [V3((C(a) * 0.115, S(a) * 0.090, 0.006 + 0.010 * S(2 * a + 1))) for a in np.linspace(0.25, 2 * PI - 0.10, 60)]
        GO._strip("yd_col", [tuple(p) for p in P], [(0.0, 0.0, 0.0165)] * 60, m["leath"], q, 0.005)
        b = H.empty("yd_bell", q, (0.128, -0.052, 0.030))
        b.rotation_euler = (1.25, 0.2, 0.6)
        lathe("yd_bl", [(0.012, 0.030), (0.020, 0.026), (0.026, 0.0), (0.034, -0.036), (0.037, -0.042), (0.033, -0.040), (0.024, 0.0), (0.010, 0.022)], m["brassy"], b, n=36, cap=False)
        lathe("yd_cl", [(0.0, -0.046), (0.0075, -0.040), (0.0075, -0.034), (0.002, -0.028), (0.002, 0.02)], m["iron_"], b, n=14)

    def set(self, on=True, wheel=0.0, t=0.0, win=0.0, collar=True, stare=None, bare=False):
        self.root.location = (0, 0, 0) if on else (0, 0, -500)
        self.hs.location.z = self.tree.location.z = self.pump.root.location.z = -90 if bare else 0      # nothing between the low sun and the barn
        self.pump.set(wheel)
        self.m_k = win
        for k, o in enumerate(self.tall):
            o.rotation_euler = (0.030 * S(0.8 * t + k) + 0.018 * S(1.9 * t + 2 * k), 0.028 * S(0.7 * t + 1.7 * k), 0)
        self.collar.scale = (1.0 if collar else 0.0001,) * 3
        for k, (o, nk, a) in enumerate(self.flock):
            q = 0.10 * S(0.6 * t + 1.9 * k)
            if stare is not None:                              # they all look at the same point
                p = nk.matrix_world.translation
                q = max(-1.1, min(1.1, (math.atan2(stare[0] - p.x, -(stare[1] - p.y)) - a + PI) % (2 * PI) - PI)) + 0.02 * S(0.8 * t + k)
            nk.rotation_euler = (0.06 * S(0.5 * t + k), 0, q)


# ---------------------------------------------------------------- the brothers
def boina(m, par, key, k=1.0, tilt=(0.10, 0.22)):
    """A wide flat beret, pulled to one side."""
    e = H.empty("bo_na", par)
    e.matrix_local = rot(tilt[0], 4, "X") @ rot(tilt[1], 4, "Y") @ Matrix.Scale(k, 4)
    rows = []
    for q, z in ((0.0885, -0.020), (0.0930, -0.018), (0.0945, -0.006), (0.0935, 0.004), (0.106, 0.010), (0.126, 0.019), (0.138, 0.029), (0.137, 0.040), (0.122, 0.050), (0.090, 0.057), (0.050, 0.061), (0.012, 0.062)):
        rows.append([(C(a) * q * (1 + 0.012 * S(3 * a + 1)) + 0.018 * max(0, q - 0.094) / 0.04, S(a) * q * 1.06, z + 0.007 * S(2 * a + 0.5) * min(1, max(0, (q - 0.09) / 0.03))) for a in [2 * PI * i / 72 for i in range(72)]])
    D.loft("bo_nb", rows, m[key], e, cap=False)
    lathe("bo_nk", [(0.0035, 0.060), (0.0045, 0.072), (0.0, 0.074)], m[key], e, n=10)
    return e


def chambergo(m, par, key):
    """A gaucho's hat: low round crown, wide flat brim."""
    e = H.empty("bo_ch", par)
    rows = [[(C(a) * q, S(a) * q * 1.10, z + 0.006 * C(2 * a) * max(0, q - 0.09) / 0.08) for a in [2 * PI * i / 72 for i in range(72)]] for q, z in ((0.004, 0.092), (0.050, 0.090), (0.074, 0.080), (0.084, 0.060), (0.0885, 0.006), (0.100, 0.0), (0.150, 0.003), (0.178, 0.008), (0.180, 0.004), (0.150, -0.002), (0.0885, -0.006), (0.086, 0.02))]
    D.loft("bo_cr", rows, m[key], e, cap=False)
    D.loft("bo_cb", [[(C(a) * q, S(a) * q * 1.10, z) for a in [2 * PI * i / 72 for i in range(72)]] for q, z in ((0.0900, 0.008), (0.0905, 0.012), (0.0885, 0.030), (0.0872, 0.032))], m["leath"], e, cap=False)
    return e


def ears(par, m, k=1.0):
    """Only their shadow is ever seen: two long ears and a muzzle."""
    out = []
    for s in (-1, 1):
        rows = [[(s * (0.052 + 0.030 * u) + C(a) * w, 0.020 + S(a) * w * 0.55, 0.060 + 0.205 * u) for a in [2 * PI * i / 14 for i in range(14)]] for u, w in ((0, 0.046), (0.35, 0.042), (0.7, 0.024), (1.0, 0.002))]
        out.append(D.loft("bo_ear", rows, m["sface"], par))
    out.append(D.loft("bo_muz", [[(C(a) * w, -0.05 - 0.19 * u, -0.055 - 0.02 * u + S(a) * w * 0.85) for a in [2 * PI * i / 14 for i in range(14)]] for u, w in ((0, 0.060), (0.5, 0.046), (1.0, 0.034), (1.06, 0.004))], m["sface"], par))
    for o in out:
        o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return out


SIX = (                                                         # name, size, skin, shirt, trousers, hair, warp, hat, neckerchief, seed, beard, head
    ("br1", 1.11, (0.420, 0.255, 0.172), "s_crm", "t_blk", "hairb", (((0.055, -0.045, -0.055), (0.005, -0.002, 0.0), 0.028), ((0.0, -0.105, -0.028), (0, -0.004, 0.0), 0.016)), ("boina", "feltk"), "ker_r", 31, 0, "beard"),
    ("br2", 1.13, (0.370, 0.215, 0.140), "p_red", "t_brn", "hairb", (((0.050, -0.060, -0.045), (-0.003, 0.001, 0.0), 0.028), ((0.0, -0.100, -0.030), (0, -0.003, -0.003), 0.016)), ("chamb", "feltb"), None, 32, 2600, None),
    ("br3", 1.07, (0.455, 0.290, 0.205), "s_den", "t_olv", "hairm", (((0.055, -0.045, -0.055), (0.006, -0.001, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, 0.003, 0.001), 0.018)), None, "ker_w", 33, 1500, None),
    ("br4", 1.09, (0.400, 0.240, 0.160), "p_grn", "t_blk", "hairb", (((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020), ((0.050, -0.055, -0.045), (0.004, -0.003, 0.0), 0.026)), ("boina", "feltr"), None, 34, 0, None),
    ("br5", 1.05, (0.435, 0.270, 0.186), "s_och", "t_brn", "hairm", (((0.050, -0.055, -0.050), (0.002, 0.0, 0.0), 0.026), ((0.0, -0.060, 0.020), (0, -0.003, 0.0), 0.030)), None, "ker_n", 35, 3000, None),
    ("br6", 1.04, (0.460, 0.292, 0.200), "s_gry", "t_olv", "hairb", (((0.055, -0.045, -0.055), (-0.002, 0.0, 0.0), 0.024), ((0.0, -0.105, -0.026), (0, 0.001, -0.001), 0.016)), ("boina", "feltn"), "ker_r", 36, 0, None),
)


class Bro(BT.Homem):
    """One of the six. pose() as Homem. ears are there for the light alone."""

    def __init__(self, m, i):
        nm, k, skin, shirt, trous, hair, warp, hat, ker, seed, beard, head = SIX[i]
        mm = dict(m, menail=m["menail_"], straw_=m["feltk"], bhair=m[hair], iris=m["irisb"])
        real = BT.Cabeca
        try:
            if head == "beard":
                BT.Cabeca = VD.HeadD
            super().__init__(mm, nm, k, skin, shirt, trous, hair, "deacon", warp, "straw_", seed, 0)
        finally:
            BT.Cabeca = real
        for o in list(self.hat.children_recursive):
            bpy.data.objects.remove(o)
        for o in list(fam(self.g.root)):                        # the buttons of the pockets sit crooked: away with them
            if o.type == "MESH" and len(o.data.vertices) and o.data.materials and o.data.materials[0] == m["ivory"]:
                x = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices) + o.location.x
                if abs(x) > 0.03:
                    bpy.data.objects.remove(o)
        if beard:
            self.stubble(m[hair], beard, seed)
        self.has = hat is not None
        if hat:
            boina(m, self.hat, hat[1], 1.0, (0.10, 0.22 if i % 2 else -0.20)) if hat[0] == "boina" else chambergo(m, self.hat, hat[1])
        self.ear = ears(self.h.head, m)
        self.fang = []
        for s in (-1, 1):                                       # two of his teeth
            e = H.empty(nm + "_fg", self.h.head, (s * 0.0100, -0.0898, -0.0690))
            lathe(nm + "_fang", [(0.0, -0.0122), (0.0008, -0.0104), (0.0020, -0.0050), (0.0026, 0.0), (0.0, 0.0010)], m["ivory"], e, n=14)
            self.fang.append(e)
        self.teeth(0.0)
        for o in fam(self.g.root):                              # the shoulders slope
            if o.name.startswith(nm + "_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, self.g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.84 + V3((-s_ * 0.013, 0, -0.012))
        if ker:                                                 # a neckerchief with a knot in front
            z0 = self.g.zs
            rows = [[(C(a) * q, 0.002 + S(a) * q * 0.94 - 0.012 * max(0, -S(a)), z0 + z + 0.012 * S(a) + 0.004 * S(7 * a + z * 90)) for a in [2 * PI * j / 60 for j in range(60)]] for z, q in ((0.012, 0.078), (0.022, 0.088), (0.040, 0.082), (0.058, 0.070), (0.064, 0.060))]
            D.loft(nm + "_kr", rows, m[ker], self.g.root, cap=False)
            CN.heap(nm + "_kk", m[ker], self.g.root, (0.0, -0.092, z0 + 0.012), (0.020, 0.016, 0.022), seed)
            for s in (-1, 1):
                GO._strip(nm + "_kt", [(s * (0.004 + 0.026 * u), -0.100 - 0.022 * S(PI * u * 0.6), z0 + 0.008 - 0.085 * u) for u in np.linspace(0, 1, 9)], [(0.006 + 0.014 * u, 0.0, 0.0) for u in np.linspace(0, 1, 9)], m[ker], self.g.root, 0.003)
        self.tufts = None
        self.wolfish(False)

    def stubble(self, mat, many, seed):
        """A few days without a razor: thick on the jaw and the lip, thinning out up the cheeks, no hard edge."""
        r, P = np.random.default_rng(seed), []
        for _ in range(int(many * 1.5)):
            a, e = r.uniform(-1.45, 1.45), r.uniform(-1.12, -0.30)
            top = -0.70 + 0.34 * min(1.0, abs(a) / 1.15) ** 2     # the line of the beard climbs toward the ears
            p = min(1.0, max(0.0, (top - e) / 0.26)) ** 1.6
            if abs(a) < 0.34 and -0.66 < e < -0.50:              # the upper lip
                p = max(p, 0.8 * (1 - abs(a) / 0.40))
            if (abs(a) < 0.30 and -0.80 < e < -0.62) or r.random() > p * min(1.0, (1.45 - abs(a)) / 0.25):
                continue
            q = np.array(self.h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0005))
            v = np.array((S(a) * 0.5, -0.5, -0.8)) + 0.25 * r.normal(size=3)
            P.append(q + v / np.linalg.norm(v) * r.uniform(0.0030, 0.0050) * np.linspace(0, 1, 4)[:, None])
        RU.strands(self.g.root.name + "_be", np.array(P), np.full(len(P), 0.00030), mat, self.h.head, 0.6)

    def teeth(self, k):
        for e in self.fang:
            e.scale = (1.0, 1.0, max(0.001, k))
            for o in e.children:
                o.hide_render = k <= 0.01

    def wolfish(self, on):
        for o in self.ear:
            o.hide_render = not on

    def wool(self, m, spots):
        """Bits of wool that have caught somewhere (points in the torso's own frame)."""
        self.tufts = []
        for j, (*p, k) in enumerate(spots):                      # a little lock of curls, not a pebble
            r, P = np.random.default_rng(40 + j), []
            u = np.linspace(0, 1, 12)
            for _ in range(150):
                q = np.array(p) + r.normal(size=3) * np.array((0.0085, 0.0030, 0.0070)) * k
                d = r.normal(size=3) * np.array((1.0, 0.5, 0.8)) + np.array((0, -0.45, -0.5))
                d, w, f = d / np.linalg.norm(d), r.uniform(0.0018, 0.0034) * k, r.uniform(9, 15)
                e1 = np.cross(d, (0.3, 0.2, 0.9))
                e1 /= np.linalg.norm(e1)
                e2, h0 = np.cross(d, e1), r.uniform(0, 6)
                P.append(q + d * (0.013 * k * r.uniform(0.5, 1.1)) * u[:, None] + w * (np.cos(h0 + f * u)[:, None] * e1 + np.sin(h0 + f * u)[:, None] * e2))
            self.tufts.append(RU.strands("bo_wl", np.array(P), np.full(len(P), 0.00055), m["woolt"], self.g.root, 0.8))

    def pose(self, M, face=None, hat=True, **kw):
        super().pose(M, face, hat if self.has else None, **kw)


class Me(BT.Homem):
    """The seventh: seventeen, a head shorter, a sky blue jersey his mother knitted."""

    def __init__(self, m):
        mm = dict(m, menail=m["menail_"], cel_=m["cel"], straw_=m["feltk"], bhair=m["hairm"])
        real = BT.Cabeca
        try:
            BT.Cabeca = GO.NaHead
            super().__init__(mm, "yo", 0.98, (0.490, 0.315, 0.225), "cel_", "jean", "hairm", "deacon", (((0.055, -0.045, -0.055), (0.004, 0.003, 0.004), 0.030), ((0.0, -0.105, -0.028), (0, 0.004, 0.003), 0.018), ((0.0, -0.075, -0.100), (0, 0.003, 0.004), 0.034)), "straw_", 41, 0)
        finally:
            BT.Cabeca = real
        for o in list(fam(self.g.root)):
            if o.name.startswith(("l_button", "l_pocket", "l_collar")):
                bpy.data.objects.remove(o)
            elif o.name.startswith("yo_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, self.g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.86 + V3((-s_ * 0.012, 0, -0.010))
        z0 = self.g.zs                                          # the rolled neck of the jersey
        D.loft("yo_nk", [[(C(a) * q, 0.002 + S(a) * q * 0.96, z0 + z + 0.006 * S(a)) for a in [2 * PI * j / 60 for j in range(60)]] for z, q in ((-0.030, 0.092), (-0.006, 0.090), (0.012, 0.079), (0.034, 0.071), (0.046, 0.068), (0.050, 0.063), (0.040, 0.058))], m["celb"], self.g.root, cap=False)

        self.gums = [o for o in fam(self.h.root) if "_teeth" in o.name]

    def pose(self, M, face=None, hat=None, **kw):
        super().pose(M, face, None, **kw)
        for o in self.gums:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.2


def dog(sc, fur=30000):
    """The farm dog: black with a white chest."""
    w = WF.Wolf(sc, fur=fur, seed=11, coat=((0.018, 0.015, 0.014), (0.034, 0.027, 0.023), (0.500, 0.470, 0.420)), hair=0.52)
    w.eye_b.inputs["Emission Strength"].default_value = 0.0
    w.eye_b.inputs["Base Color"].default_value = (0.045, 0.022, 0.010, 1)
    return w


class Brazo(GO.Arm):
    """My arm in the sky blue jersey."""

    def __init__(self, name, m, s):
        super().__init__(name, dict(m, myskin=m["meskin"], dnail=m["menail_"], puff=m["cel"]), s)

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.30):
        self.h.place(M) if M is not None else self.h.place()
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is None:
            return
        wr, sh = M @ V3((0, 0, -0.055)), V3(sh)
        d = wr - sh
        q = V3(hint) - d * (V3(hint).dot(d) / d.length_squared)
        el = sh + d * 0.5 + q.normalized() * math.sqrt(max(0.0009, L * L - d.length_squared / 4))
        f = D.bez([sh, sh.lerp(el, 0.6), el, el.lerp(wr, 0.5), M @ V3((0, 0, -0.12)), wr], self.N_ - 1)
        a = 2 * PI * np.arange(self.K_ + 1) / self.K_
        side, P = None, []
        for j, p in enumerate(f):
            t = (f[min(j + 1, self.N_ - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3((0, 0, 1)) - t * t.z).normalized()
            b, u = t.cross(side), j / (self.N_ - 1)
            r = np.interp(u, (0, 0.5, 0.84, 0.90, 0.915, 0.985, 1), (0.066, 0.056, 0.046, 0.042, 0.038, 0.037, 0.033))
            r = r * (1 + 0.035 * np.sin(u * 31 + 1.8 * np.cos(a)) * min(1, (1 - u) * 7)) + (0.0012 * np.sign(np.sin(a * 17)) if u > 0.91 else 0)
            P.append(np.array(p)[None] + r[:, None] * (np.cos(a)[:, None] * np.array(side)[None] + np.sin(a)[:, None] * np.array(b)[None]))
        self.o.data.vertices.foreach_set("co", np.concatenate(P).astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- my bed in the straw
BED = (0.0, 3.00, 0.300)                                        # the middle of the hollow I lie in


class Bed:
    """A heap of straw in the middle of the barn, my blanket, the dog's red one. set(on, which way the blanket lies 0..2, steal 0..1, breath)"""

    def __init__(self, m, seed=2):
        e = self.root = H.empty("be_root")
        nx, ny = 150, 100
        x, y = (q.ravel() for q in np.meshgrid(np.linspace(-1.55, 1.55, nx), np.linspace(-0.95, 1.00, ny)))
        self.top = lambda a, b: BED[2] * np.clip(1.16 - (np.abs(a) / 1.42) ** 3.2 - (np.abs(b) / 0.84) ** 2.5, 0, 1) ** 1.15
        z = self.top(x, y) + 0.016 * V.nz(x, y, 5.0, 3) + 0.010 * V.nz(x, y, 15.0, 5)
        z = np.where(self.top(x, y) < 0.004, -0.05, z)
        i = np.arange(nx * ny).reshape(ny, nx)
        E.solid("be_heap", np.stack([x + BED[0], y + BED[1], z], 1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["hay"], e)
        r = np.random.default_rng(seed)
        P = np.stack([r.normal(0, 0.72, 5200), r.normal(0, 0.46, 5200)], 1)
        P = P[(np.abs(P[:, 0]) < 1.7) & (np.abs(P[:, 1]) < 1.05)]
        h = self.top(P[:, 0], P[:, 1])
        straws("be_straw", np.stack([P[:, 0] + BED[0], P[:, 1] + BED[1], np.maximum(h, 0.012) + 0.010], 1), m["hays"], e, seed, (0.06, 0.22), 0.020)
        # my blanket: over the legs and up to the chest, my feet are at -x
        self.mine = []
        n, k = 120, 84
        u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, k)))
        i = np.arange(n * k).reshape(k, n)
        F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        for q in range(3):
            up = (0.36, 0.30, 0.40)[q]
            x = -0.98 + (0.98 + up) * u + 0.05 * V.nz(v * 2, u, 1.3, 4 + q) * u
            y = v * (0.60 + 0.05 * np.sin(5 * u + q))
            body = np.interp(x, (-0.95, -0.84, -0.70, -0.30, -0.05, 0.12, 0.45), ((0.12, 0.345, 0.285, 0.310, 0.325, 0.326, 0.320), (0.10, 0.260, 0.300, 0.360, 0.385, 0.400, 0.410), (0.12, 0.345, 0.285, 0.310, 0.325, 0.326, 0.320))[q])
            wide = np.interp(x, (-0.95, -0.30, 0.10, 0.45), (0.21, 0.235, 0.275, 0.270))
            z = BED[2] + 0.014 + body * np.clip(1 - (np.abs(y) / (wide * 1.22)) ** 2.6, 0, 1) ** 0.62
            low = self.top(x, y) + 0.022
            z = np.where(np.abs(y) > wide * 1.05, np.maximum(low, z - 0.02), np.maximum(z, low))
            z += 0.024 * V.nz(x * 0.7, y * 0.45, 5.0, 11 + q) * np.clip(1.3 - np.abs(v), 0, 1) + 0.006 * V.nz(x, y, 17.0, 3 + q)
            o = E.solid(f"be_mine{q}", np.stack([x + BED[0], y + BED[1], z], 1), F, m["blank"], e)
            t = o.modifiers.new("t", "SOLIDIFY")
            t.thickness, t.offset = 0.008, 1.0
            self.mine.append((o, np.stack([x + BED[0], y + BED[1], z], 1), u))
        # the red one
        n, k = 70, 60
        self.uv = [q.ravel() for q in np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, k))]
        i = np.arange(n * k).reshape(k, n)
        self.red = E.solid("be_red", np.zeros((n * k, 3)), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["dogb"], e)
        t = self.red.modifiers.new("t", "SOLIDIFY")
        t.thickness, t.offset = 0.007, 1.0
        self.set()

    def redpts(self, k, at):
        """The red blanket on the dog lying at `at` (its middle), k = 1: over my shoulders."""
        u, v = self.uv
        fold = 0.012 * V.nz(u * 2, v * 2, 1.7, 8) + 0.005 * V.nz(u * 2, v * 2, 5.0, 2)
        ax, ay = at[0] + 0.36 * u, at[1] + 0.40 * v + 0.02 * u
        az = 0.030 + 0.290 * np.clip(1 - (np.abs(ay - at[1]) / 0.285) ** 2.1, 0, 1) ** 0.72 * np.clip(1.15 - np.abs(ax - at[0]) ** 2 * 3.2, 0, 1) + 1.6 * fold
        A = np.stack([ax, ay, np.maximum(np.maximum(az, 0.030), self.top(ax - BED[0], ay - BED[1]) + 0.032 + 0.5 * fold)], 1)
        bx_, by = BED[0] + 0.10 - 0.33 * v, BED[1] + 0.08 + 0.42 * u
        d = np.abs(by - BED[1])
        bz = np.maximum(BED[2] + 0.030 + 0.335 * np.clip(1 - (d / 0.355) ** 2.6, 0, 1) ** 0.62, self.top(bx_ - BED[0], by - BED[1]) + 0.035) + 1.5 * fold
        Bp = np.stack([bx_, by, bz], 1)
        lead = np.clip(k * 1.55 - 0.55 * (0.5 + 0.5 * v), 0, 1)     # the corner in my hand goes first
        q = (lead * lead * (3 - 2 * lead))[:, None]
        P = A * (1 - q) + Bp * q
        P[:, 2] += 0.20 * np.sin(PI * q[:, 0]) + 0.02 * np.sin(PI * q[:, 0]) * np.sin(9 * u + 4 * v)
        return P

    def set(self, on=True, which=0, steal=0.0, br=0.0, at=(0.10, 4.02), red=True):
        self.root.location = (0, 0, 0) if on else (0, 0, -500)
        for q, (o, P, u) in enumerate(self.mine):
            o.hide_render = q != which
            if q == which:
                Z = P.copy()
                Z[:, 2] += 0.011 * br * np.clip((u - 0.55) / 0.3, 0, 1) * np.clip((P[:, 2] - BED[2]) / 0.15, 0, 1)
                o.data.vertices.foreach_set("co", Z.astype(np.float32).ravel())
                o.data.update()
        self.red.hide_render = not red
        if red:
            self.now = self.redpts(steal, at)
            self.red.data.vertices.foreach_set("co", self.now.astype(np.float32).ravel())
            self.red.data.update()


# ---------------------------------------------------------------- the kitchen
class Kitchen:
    """A long table along Y, benches on both sides, my place at the near end (y = 0). The wall with the frame is at x = KX - 1.9."""

    def __init__(self, m, sc):
        e = self.root = H.empty("kt_root", None, (KX, 0, 0))
        x0, x1, y0, y1, T = -1.95, 2.05, -1.9, 4.15, 2.75
        self.box = (x0, x1, y0, y1, T)
        KH.boards("kt_floor", x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 0.0, 0.145, m["floork"], e, gap=0.003, seed=3) if False else Q.plane("kt_floor", x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 0.0, m["floork"], 2, 2, e)
        o = E.wall("kt_back", x0 - 0.2, x1 + 0.2, T, ((0.10, 1.10, 1.02, 2.12),), m["wallk"], e, 0.010, 2.0, 0.06, 0.26)
        o.location = (0, y1, 0)
        o = E.wall("kt_left", y0 - 0.2, y1 + 0.2, T, (), m["wallk"], e, 0.010, 3.0, 0.06)
        o.matrix_local = tr((x0, 0, 0)) @ rot(PI / 2, 4, "Z")
        o = E.wall("kt_right", y0 - 0.2, y1 + 0.2, T, (), m["wallk"], e, 0.010, 5.0, 0.06)
        o.matrix_local = tr((x1, 0, 0)) @ rot(PI / 2, 4, "Z") @ Matrix.Scale(-1, 4, (0, 1, 0))
        bx("kt_near", (0, y0 - 0.1, T / 2), (x1 - x0 + 0.6, 0.12, T), m["wallk"], e, 0)
        bx("kt_ceil", (0, (y0 + y1) / 2, T + 0.04), (x1 - x0 + 0.6, y1 - y0 + 0.6, 0.06), m["lime"], e, 0)
        for y in (-0.6, 0.7, 2.0, 3.3):
            bx("kt_beam", (0, y, T - 0.07), (x1 - x0 + 0.1, 0.13, 0.15), m["benchw"], e, 0.012)
        for a, b, w in ((x0, x1, "b"), ):
            for u0, u1 in ((a, 0.10), (1.10, b), (0.10, 1.10)):
                bx("kt_dado", ((u0 + u1) / 2, y1 - 0.012, 0.48), (u1 - u0, 0.020, 0.96), m["dado"], e, 0)
            bx("kt_rail", ((a + b) / 2, y1 - 0.022, 0.975), (b - a, 0.030, 0.035), m["benchw"], e, 0.004)
        for s, x in ((1, x0), (-1, x1)):
            bx("kt_dado", (x + s * 0.012, (y0 + y1) / 2, 0.48), (0.020, y1 - y0, 0.96), m["dado"], e, 0)
            bx("kt_rail", (x + s * 0.022, (y0 + y1) / 2, 0.975), (0.030, y1 - y0, 0.035), m["benchw"], e, 0.004)
        # the window at the end: bars, a sill, morning outside
        for x in (0.10, 0.60, 1.10):
            bx("kt_wb", (x, y1 + 0.13, 1.57), (0.045, 0.05, 1.10), m["benchz"], e, 0.004)
        for z in (1.02, 1.62, 2.12):
            bx("kt_wb", (0.60, y1 + 0.13, z), (1.04, 0.05, 0.045), m["benchz"], e, 0.004)
        bx("kt_sill", (0.60, y1 + 0.02, 1.005), (1.16, 0.26, 0.035), m["benchw"], e, 0.006)
        # the table
        for k in range(5):
            bx("kt_top", (-0.36 + 0.18 * k, 1.42, 0.745), (0.176, 3.04, 0.040), m["tablew"], e, 0.004)
        for x in (-0.36, 0.36):
            for y in (0.08, 2.78):
                bx("kt_leg", (x, y, 0.36), (0.075, 0.075, 0.72), m["benchz"], e, 0.008)
            bx("kt_apr", (x, 1.42, 0.675), (0.028, 2.7, 0.095), m["tablew"], e, 0.003)
        for x in (-0.72, 0.72):
            bx("kt_bench", (x, 1.52, 0.440), (0.27, 2.55, 0.040), m["benchw"], e, 0.006)
            for y in (0.42, 2.62):
                bx("kt_bl", (x, y, 0.21), (0.22, 0.045, 0.42), m["benchz"], e, 0.006)
        # seven plates: six full, one that is being eaten from
        self.at = [(-0.265, 0.84), (0.265, 0.84), (-0.265, 1.62), (0.265, 1.62), (-0.265, 2.36), (0.0, 2.76)]
        for x, y in self.at + [(0.0, 0.13)]:
            self.plate(m, e, (x, y, 0.765))
        for j, (x, y) in enumerate(self.at):
            for k in range(2):
                self.croissant(m, e, (x - 0.030 + 0.055 * k, y + 0.012 * (-1) ** k, 0.7925 + 0.004 * k), 0.8 + 1.9 * k + j)
            self.mug(m, e, (x + (0.150 if x <= 0 else -0.150), y + 0.055, 0.765), 0.7 * j)
        self.mine = self.croissant(m, e, (0.030, 0.150, 0.793), 0.5)
        self.mug(m, e, (0.185, 0.215, 0.765), 0.4)
        self.crumbs = straws("kt_crumb", np.stack([np.random.default_rng(3).normal(0, 0.045, 60), np.random.default_rng(4).normal(0.10, 0.030, 60), np.full(60, 0.7775)], 1), m["crust"], e, 5, (0.003, 0.008), 0.0006, 0.0016)
        # mate, a kettle, a loaf
        lathe("kt_mate", [(0.012, 0.0), (0.030, 0.006), (0.040, 0.030), (0.038, 0.056), (0.026, 0.078), (0.027, 0.084), (0.023, 0.084), (0.022, 0.074)], m["gourd"], e, (0.04, 1.22, 0.765), n=36)
        lathe("kt_yer", [(0.0, 0.0), (0.0225, 0.001)], m["yerba"], e, (0.04, 1.22, 0.842), n=24)
        D.tube("kt_bomb", [V3((0.045, 1.22, 0.80)), V3((0.075, 1.205, 0.905)), V3((0.090, 1.198, 0.930))], 0.0032, m["steel"], e)
        lathe("kt_ket", [(0.0, 0.0), (0.085, 0.0), (0.098, 0.014), (0.096, 0.055), (0.070, 0.100), (0.045, 0.118), (0.046, 0.123), (0.010, 0.131), (0.0, 0.131)], m["enam"], e, (-0.03, 2.02, 0.765), n=44)
        lathe("kt_ketk", [(0.006, 0.131), (0.012, 0.141), (0.009, 0.151), (0.0, 0.153)], m["rimb"], e, (-0.03, 2.02, 0.765), n=16)
        D.tube("kt_keth", [V3((-0.03, 2.02 - 0.078 * C(a), 0.860 + 0.105 * S(a))) for a in np.linspace(0.15, PI - 0.15, 20)], 0.0055, m["rimb"], e)
        # the wall: the letter and the medal
        q = self.fr = H.empty("kt_frame", e)
        q.matrix_local = tr((x0 + 0.03, 1.35, 1.56)) @ rot(PI / 2, 4, "Z")      # hangs on the left wall, looks along +X
        w, h = 0.46, 0.60
        for c, s in (((0, 0, h / 2 + 0.022), (w + 0.09, 0.034, 0.046)), ((0, 0, -h / 2 - 0.022), (w + 0.09, 0.034, 0.046)), ((-w / 2 - 0.022, 0.0012, 0), (0.046, 0.033, h - 0.002)), ((w / 2 + 0.022, 0.0012, 0), (0.046, 0.033, h - 0.002))):
            bx("kt_fr", c, s, m["framew"], q, 0.006)
        bx("kt_frb", (0, 0.012, 0), (w, 0.004, h), m["mount_"], q, 0)
        pm = BL.paper("mp_letter", "padrino")
        BL.sheet("kt_letter", [[V3((-0.195, 0.004, -0.095)), V3((0.195, 0.004, -0.095))], [V3((-0.195, 0.004, 0.275)), V3((0.195, 0.004, 0.275))]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], pm if not isinstance(pm, tuple) else pm[0], q)
        md = self.med = H.empty("kt_med", q, (0.0, -0.004, -0.112))
        for s in (-1, 1):
            for j, key in enumerate(("ribc", "ribw", "ribc")):
                GO._strip("kt_rib", [(s * 0.006 + s * (0.030) * (1 - u) + (j - 1) * 0.0085, -0.002 - 0.0015 * (s > 0) , -0.075 * u) for u in np.linspace(0, 1, 5)], [(0.0043, 0, 0)] * 5, m[key], md, 0.0012)
        d = self.disc = H.empty("kt_disc", md, (0.0, -0.007, -0.110))
        dk = lathe("kt_coin", [(0.0, 0.003), (0.036, 0.003), (0.0385, 0.0045), (0.041, 0.0045), (0.0425, 0.002), (0.0425, -0.002), (0.0, -0.002)], m["brassy"], d, n=72)
        dk.matrix_local = rot(PI / 2, 4, "X")
        it = []
        for k in range(16):
            a = 2 * PI * k / 16
            it.append((tr((S(a) * 0.027, -0.0036, C(a) * 0.027)) @ rot(a, 4, "Y"), (0.0030 if k % 2 else 0.0046, 0.0022, 0.012 if k % 2 else 0.015)))
        BZ.boxes("kt_rays", it, m["brassy"], d)
        lathe("kt_sun", [(0.0, 0.0048), (0.014, 0.0044), (0.0185, 0.0030)], m["brassy"], d, n=40).matrix_local = rot(PI / 2, 4, "X")
        K.text("kt_7", "7", 0.030, m["pup"], (0, -0.0053, 0.0), (PI / 2, 0, 0), d, 0.0008)
        B.torus("kt_loop", 0.0075, 0.0016, 0, m["brassy"], d, 1.0).matrix_local = tr((0, 0, 0.0475)) @ rot(PI / 2, 4, "X")
        D.tube("kt_glass", [V3((0, 0, 0)), V3((0, 0.001, 0))], 0.0001, m["steel"], q)

    def plate(self, m, par, at):
        lathe("kt_pl", [(0.0, 0.004), (0.062, 0.004), (0.080, 0.010), (0.104, 0.016), (0.106, 0.0175), (0.102, 0.0185), (0.078, 0.0135), (0.060, 0.0085), (0.0, 0.0080)], m["enam"], par, at, n=56)
        lathe("kt_plr", [(0.1035, 0.0160), (0.1065, 0.0172), (0.1035, 0.0192)], m["rimb"], par, at, n=56, cap=False)

    def croissant(self, m, par, at, turn, k=1.0, bite=False):
        """A medialuna: seven rolls on a half circle."""
        n, rows = 60, []
        for i in range(n):
            u = i / (n - 1)
            a = PI * (0.08 + 0.84 * u)
            w = 0.0215 * S(PI * min(1, max(0, 0.06 + 0.88 * u))) ** 0.7 * (0.90 + 0.13 * abs(S(PI * u * 6.5)))
            if bite and u > 0.72:
                continue
            c = V3((C(a) * 0.042, S(a) * 0.042 - 0.024, w * 0.86))
            d = V3((C(a), S(a), 0))
            rows.append([tuple(c + d * C(q) * w + V3((0, 0, S(q) * w * 0.86))) for q in [2 * PI * j / 26 for j in range(26)]])
        o = D.loft("kt_med_", rows, m["crust"], par)
        o.matrix_local = tr(at) @ rot(turn, 4, "Z") @ Matrix.Scale(k, 4)
        return o

    def mug(self, m, par, at, turn):
        e = H.empty("kt_mug", par, at)
        e.rotation_euler = (0, 0, turn)
        lathe("kt_mg", [(0.0, 0.0), (0.037, 0.0), (0.039, 0.004), (0.039, 0.074), (0.040, 0.076), (0.037, 0.076), (0.036, 0.070), (0.036, 0.008), (0.0, 0.006)], m["enam"], e, n=40)
        lathe("kt_mgr", [(0.0372, 0.0745), (0.0408, 0.0765), (0.0372, 0.0780)], m["rimb"], e, n=40, cap=False)
        lathe("kt_mgc", [(0.0, 0.0), (0.0362, 0.0)], m["char"], e, (0, 0, 0.060), n=30)
        D.tube("kt_mgh", [V3((0.038 + 0.026 * S(a), 0, 0.040 + 0.024 * C(a))) for a in np.linspace(0.2, PI - 0.2, 16)], 0.0036, m["enam"], e)

    def set(self, on=True, swing=0.0):
        self.root.location = (KX, 0, 0) if on else (KX, 0, -500)
        self.disc.rotation_euler = (0, 0, swing)


# ---------------------------------------------------------------- the old book, the phone
class Book:
    """The page everybody on the plain knows. It lies on dark wood, lit by a lamp. Width 0.62, height 0.30, its middle at (PX, 0, 0)."""

    def __init__(self, m):
        e = self.root = H.empty("bk_root", None, (PX, 0, 0))
        Q.plane("bk_wood", -1.2, 1.2, -1.2, 1.2, -0.012, m["tablew"], 2, 2, e)
        pm = BL.paper("mp_page", "seven")
        n = 90
        xs = np.linspace(-0.31, 0.31, n)
        hz = lambda x: 0.012 * math.exp(-((x + 0.34) / 0.10) ** 2) + 0.0035 * S(x * 9 + 1)    # noqa: E731
        P = [[V3((x, y, hz(x) + 0.0015 * S(x * 21 + y * 14))) for x in xs] for y in np.linspace(-0.155, 0.155, 24)]
        UV = [[((x + 0.31) / 0.62, (y + 0.155) / 0.31) for x in xs] for y in np.linspace(-0.155, 0.155, 24)]
        BL.sheet("bk_page", P, UV, pm if not isinstance(pm, tuple) else pm[0], e)
        bx("bk_block", (0, 0, -0.0075), (0.632, 0.322, 0.008), m["mount_"], e, 0.002)

    def set(self, on=True):
        self.root.location = (PX, 0, 0) if on else (PX, 0, -500)


class Phone:
    """My phone. set(matrix, what it shows: "film" | "3:07" | None)"""

    def __init__(self, m):
        r = self.root = H.empty("ph_root")
        bx("ph_body", (0, 0, 0.074), (0.0715, 0.0085, 0.148), m["phoneb_"], r, 0.0036)
        self.scr = bx("ph_scr", (0, -0.0044, 0.074), (0.0660, 0.0006, 0.1400), m["scr"], r, 0)
        self.film = H.empty("ph_film", r)
        self.clock = H.empty("ph_clock", r)
        K.text("ph_t", "3:07", 0.0235, m["dig"], (0, -0.0052, 0.098), (PI / 2, 0, 0), self.clock, 0, GO_FONT)
        K.text("ph_d", "SATURDAY", 0.0074, m["dig"], (0, -0.0052, 0.1235), (PI / 2, 0, 0), self.clock, 0, LORA)
        q = K.disc("ph_dot", 0.0034, m["osdr"], self.film, 0, 0.0003, 24)
        q.matrix_local = tr((-0.0085, -0.0052, 0.131)) @ rot(PI / 2, 4, "X")
        K.text("ph_rec", "REC", 0.0062, m["dig"], (0.0065, -0.0052, 0.1290), (PI / 2, 0, 0), self.film, 0, GO_FONT)
        o = B.torus("ph_btn", 0.0070, 0.0007, 0, m["dig"], self.film, 1.0)
        o.matrix_local = tr((0, -0.0052, 0.0170)) @ rot(PI / 2, 4, "X")
        self.btn = K.disc("ph_btr", 0.0052, m["osdr"], self.film, 0, 0.0003, 24)
        self.btn.matrix_local = tr((0, -0.0052, 0.0170)) @ rot(PI / 2, 4, "X")
        self.set()

    def set(self, M=None, show_=None):
        self.root.matrix_world = FAR if M is None else M
        for e, k in ((self.film, "film"), (self.clock, "3:07")):
            for o in fam(e):
                o.hide_render = show_ != k


import aldea as AL                                              # noqa: E402

GO_FONT = AL.INTER
LORA = AL.INTER.replace("Inter-Black.otf", "Lora-Bold.ttf") if isinstance(AL.INTER, str) else AL.INTER.with_name("Lora-Bold.ttf")


# ---------------------------------------------------------------- what waits outside
class Eye:
    """An eye behind the slot, much too high up. set(where, look (x, z), lid 0..1)"""

    def __init__(self, m, r=0.026):
        e = self.root = H.empty("ey_root")
        self.ball = H.empty("ey_ball", e)
        n = 40
        lathe("ey_b", [(r * S(a), r * C(a)) for a in np.linspace(0.02, PI - 0.02, n)], m["white_e"], self.ball, n=48).matrix_local = rot(PI / 2, 4, "X")
        rng, na, nr = np.random.default_rng(64), 180, 9          # the iris: streaks, a pale ring round the pupil, a dark rim
        ray = np.convolve(rng.uniform(0, 1, na + 4), np.ones(3) / 3, "same")[2:-2]
        P, tone = [], []
        for j in range(nr):
            q = j / (nr - 1)
            b = 0.30 + 0.70 * q
            for i in range(na):
                a = 2 * PI * i / na
                P.append((r * 1.008 * S(b) * C(a), r * 1.008 * C(b), r * 1.008 * S(b) * S(a)))
                tone.append(float(np.clip((0.95 - 0.45 * q) * (0.35 + 0.95 * ray[i]) * (1 - ease(q, 0.72, 0.98)), 0, 1)))
        o = E.solid("ey_i", P, [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr - 1) for i in range(na)], m["gold"], self.ball)
        o.data.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", tone)
        o = lathe("ey_w", [(0.0, 0.0008), (0.0026, 0.0004), (0.0030, 0.0)], m["glint"], self.ball, n=20)
        o.matrix_local = tr((0.0072, r * 0.985, 0.0088)) @ rot(-PI / 2, 4, "X")
        o = lathe("ey_p", [(r * 1.012 * S(a), r * 1.012 * C(a)) for a in np.linspace(0.0, 0.34, 10)], m["pup"], self.ball, n=36, cap=False)
        o.matrix_local = rot(-PI / 2, 4, "X")
        self.lids = []
        for s in (-1, 1):
            rows = [[(r * 1.10 * S(b) * C(a) * 1.05, r * 1.10 * S(b) * S(a) * s * 0 + r * 1.12 * C(a - PI / 2) * S(b) * 0 + 0, 0) for a in np.linspace(0, PI, 24)] for b in np.linspace(0, 1, 2)]
            del rows
            h = H.empty("ey_lid", e)
            P = [[(r * 1.14 * C(u), r * 1.14 * S(u) * C(w), s * r * 1.14 * S(u) * S(w)) for u in np.linspace(0, PI, 30)] for w in np.linspace(0.0, PI / 2 + 0.5, 16)]
            E.solid("ey_ld", [q for row in P for q in row], [(j * 30 + i, j * 30 + i + 1, (j + 1) * 30 + i + 1, (j + 1) * 30 + i) for j in range(15) for i in range(29)], m["sface"], h)
            self.lids.append((h, s))
        self.set()

    def set(self, at=None, look=(0, 0), lid=0.0):
        self.root.location = (0, -400, -90) if at is None else at
        self.root.rotation_euler = (look[1], 0, look[0])        # the whole eye turns, lids and all
        for h, s in self.lids:
            h.rotation_euler = (s * (0.62 - 0.62 * lid), 0, 0)


class Treats:
    """What my brothers leave for me: on a bale a folded blanket, a flask, a plate of empanadas; next to it a lantern. set(on, lantern 0..1)"""

    def __init__(self, m, one):
        e = self.root = H.empty("tr_root", None, (-0.42, 1.62, 0))
        e.rotation_euler = (0, 0, 0.16)
        for z, a in ((0.20, 0.0), ):
            o = bpy.data.objects.new("tr_bale", one)
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.rotation_euler = e, (0, 0, z), (0, 0, a)
        r = np.random.default_rng(3)
        for k in range(4):                                      # my blanket, folded in four
            n = 34
            u, v = (q.ravel() for q in np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)))
            q = np.clip((np.maximum(np.abs(u), np.abs(v)) - 0.86) / 0.14, 0, 1) ** 2
            z = 0.398 + 0.030 * (k + 1) - 0.013 * q + 0.004 * V.nz(u, v, 2.1, 4 + k) - 0.004 * k * np.abs(u)
            x, y = -0.245 + u * (0.158 + 0.003 * r.random()), 0.01 + v * (0.170 + 0.004 * r.random())
            i = np.arange(n * n).reshape(n, n)
            o = E.solid("tr_bl", np.stack([x, y, z], 1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["blank"], e)
            s = o.modifiers.new("t", "SOLIDIFY")
            s.thickness, s.offset = 0.026, -1.0
        lathe("tr_fl", [(0.0, 0.0), (0.040, 0.0), (0.043, 0.006), (0.043, 0.176), (0.040, 0.190), (0.030, 0.200)], m["green_"], e, (0.315, 0.075, 0.392), n=44)
        lathe("tr_fc", [(0.0335, 0.196), (0.0350, 0.200), (0.0350, 0.244), (0.031, 0.250), (0.0, 0.251)], m["steel"], e, (0.315, 0.075, 0.392), n=44)
        lathe("tr_fb", [(0.0436, 0.150), (0.0440, 0.153), (0.0440, 0.166), (0.0436, 0.169)], m["steel"], e, (0.315, 0.075, 0.392), n=44, cap=False)
        at = V3((0.075, -0.045, 0.392))
        lathe("tr_pl", [(0.0, 0.004), (0.062, 0.004), (0.080, 0.010), (0.104, 0.016), (0.106, 0.0175), (0.102, 0.0185), (0.078, 0.0135), (0.060, 0.0085), (0.0, 0.0080)], m["enam"], e, at, n=56)
        lathe("tr_plr", [(0.1035, 0.0160), (0.1065, 0.0172), (0.1035, 0.0192)], m["rimb"], e, at, n=56, cap=False)
        for k, (x, y, z, a, b) in enumerate(((-0.030, 0.022, 0.012, 0.4, 0.0), (0.038, -0.020, 0.012, 2.4, 0.0), (0.004, 0.006, 0.047, 1.3, 0.10))):
            self.empanada(m, e, at + V3((x, y, z)), a, b, k)
        self.l = H.empty("tr_lant", e, (0.62, -0.28, 0.0))
        lathe("tr_lb", [(0.0, 0.0), (0.070, 0.0), (0.075, 0.014), (0.070, 0.062), (0.034, 0.076), (0.034, 0.090)], m["iron_"], self.l, n=36)
        g = lathe("tr_lg", [(0.034, 0.090), (0.056, 0.124), (0.059, 0.168), (0.038, 0.220)], m["lglass"], self.l, n=36, cap=False)
        g.visible_shadow = False
        lathe("tr_lt", [(0.038, 0.218), (0.052, 0.224), (0.034, 0.262), (0.014, 0.272), (0.0, 0.273)], m["iron_"], self.l, n=36)
        for s in (-1, 1):
            D.tube("tr_lw", [V3((s * 0.074, 0, 0.03)), V3((s * 0.080, 0, 0.13)), V3((s * 0.060, 0, 0.235))], 0.0036, m["iron_"], self.l)
        D.tube("tr_lh", [V3((0.066 * -C(a), 0.03 * S(a), 0.220 + 0.155 * S(a) ** 0.7)) for a in np.linspace(0.05, PI - 0.05, 24)], 0.0028, m["iron_"], self.l)
        lathe("tr_lf", [(0.0, 0.0), (0.0085, 0.010), (0.0095, 0.022), (0.005, 0.042), (0.0, 0.054)], m["flam"], self.l, (0, 0, 0.098), n=16).visible_shadow = False
        self.set(False)

    def empanada(self, m, par, at, turn, tip, k):
        nu, nv, rows = 40, 13, []
        for j in range(nv):
            v = j / (nv - 1)                                    # 0 the straight side .. 1 the crimped edge
            row = []
            for i in range(nu):
                a = PI * i / (nu - 1)
                q = 0.066 * v
                z = 0.024 * max(0.0, 1 - (v / 0.84) ** 2.2) ** 0.5 * (0.55 + 0.45 * S(a)) if v < 0.84 else 0.0045 + 0.0028 * S(i * 1.35 + 9 * v)
                row.append((C(a) * q, S(a) * q * 0.92 - 0.028, max(0.004, z + 0.004)))
            rows.append(row)
        P = [p for row in rows for p in row]
        o = E.solid("tr_em", P, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], m["crust"], par)
        s = o.modifiers.new("t", "SOLIDIFY")
        s.thickness, s.offset = 0.004, -1.0
        o.matrix_local = tr(at) @ rot(turn, 4, "Z") @ rot(tip, 4, "X")

    def set(self, on=True):
        self.root.location = (-0.42, 1.62, 0) if on else (-0.42, 1.62, -500)


class Shades:
    """Tall shapes that stand or walk outside the barn; one only sees them where they darken the gaps. set([(x, y, height)] or None)"""

    def __init__(self, m, n=6):
        self.o = []
        for i in range(n):
            e = H.empty("sd_")
            for s in (-1, 1):
                D.loft("sd_l", [[(s * 0.13 + C(a) * w, S(a) * w * 1.1, z) for a in [2 * PI * j / 16 for j in range(16)]] for z, w in ((0.0, 0.085), (0.05, 0.080), (0.12, 0.050), (0.40, 0.055), (0.62, 0.095), (0.90, 0.130))], m["sface"], e)
            D.loft("sd_b", [[(C(a) * w, S(a) * w * 0.7, z) for a in [2 * PI * j / 20 for j in range(20)]] for z, w in ((0.78, 0.15), (0.95, 0.24), (1.45, 0.33), (1.75, 0.34), (1.92, 0.20), (2.00, 0.13), (2.20, 0.13), (2.34, 0.10), (2.38, 0.02))], m["sface"], e)
            self.o.append(e)
        self.set()

    def set(self, at=None):
        for i, e in enumerate(self.o):
            q = at[i] if at and i < len(at) else None
            e.matrix_world = FAR if q is None else tr((q[0], q[1], 0)) @ Matrix.Scale(q[2] / 2.38, 4)


class Lids:
    """My own eyelids, right in front of the lens. set(camera matrix, closed 0..1)"""

    def __init__(self, m):
        self.o = []
        mt = D.mat("ld_", (0.012, 0.007, 0.005), 1.0)
        for s in (-1, 1):
            n = 40
            P = [(0.10 * (2 * i / (n - 1) - 1), s * (0.006 * (1 - (2 * i / (n - 1) - 1) ** 2) * 0 + (0.0 if j == 0 else 0.20)) + (s * -0.010 * (1 - (2 * i / (n - 1) - 1) ** 2) if j == 0 else 0), 0) for j in range(2) for i in range(n)]
            o = E.solid("ld_o", P, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mt)
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.o.append((o, s))
        self.set()

    def set(self, M=None, k=0.0):
        for o, s in self.o:
            o.matrix_world = FAR if M is None or k <= 0.0 else M @ tr((0, s * (0.052 * (1 - k) + 0.004 * k) , -0.05))


def sun_disc(m):
    """The evening sun as a thing one can look at (a canot.Moon in another colour)."""
    o = CN.Moon(dict(m, moon=m["disc"]))
    o.set((0, 0, 0))
    o.h = HU.halo("pa_sunh", (1.0, 0.42, 0.13))
    return o


def strawhair(m, head, seed=4, n=16):
    """Straw in my hair."""
    r, P = np.random.default_rng(seed), []
    for _ in range(n):
        a, e = r.uniform(-1.9, 1.9), r.uniform(0.62, 1.25)
        p = np.array(head.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.010))
        d = r.normal(size=3)
        d /= np.linalg.norm(d)
        n_ = p - np.array(RU.SKULL)
        n_ /= np.linalg.norm(n_)
        d = d - n_ * d.dot(n_) * 0.75
        P.append(p + d * np.linspace(-0.5, 0.5, 5)[:, None] * r.uniform(0.03, 0.075) + n_ * 0.006)
    return E.ribbons("yo_strw", np.array(P), np.full(5, 0.0013), m["hays"], head.head)

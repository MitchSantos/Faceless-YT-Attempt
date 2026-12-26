"""EP72: a white one-room schoolhouse and its big black door, six children hand in hand, a seventh who is only ever a shadow; a hall of boards with
a row of hooks, a clock, a playground with chalk on it, two cars in the rain, a teacher."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import bengal as B
import birch as BI
import boskop as BK
import breizh as BZ
import car as K
import detail as D
import eire as E
import gott as GT
import hag as H
import hameln as HA
import marche as MC
import mere as ME
import punso as PU
import rails as RL
import soot as SO
import station as Q
import umi as U
import vanity as VAN
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
DW, DH = 1.62, 2.58                                             # the doorway: half its width, its height
HW, HD, HH = 3.05, 9.40, 3.85                                   # the hall: half its width, its depth, its height
YG = -0.17                                                      # the playground lies one step lower
YS = -1.95                                                      # where the landing ends
HOOKX, HOOKZ = HW - 0.06, 1.34


def mats():
    m = MC.mats()
    n, g = D.mat, Q.gloss
    m.update(
        sfloor=[U._wood(f"sk_floor{i}", a, b_, "y", 1.0, 0.30) for i, (a, b_) in enumerate((((0.250, 0.150, 0.078), (0.150, 0.086, 0.044)), ((0.218, 0.128, 0.066), (0.128, 0.072, 0.036)), ((0.285, 0.176, 0.094), (0.180, 0.106, 0.054))))],
        sgap=n("sk_gap", (0.020, 0.013, 0.008), 0.95), splas=n("sk_plas", (0.560, 0.520, 0.415), 0.92, (0.500, 0.460, 0.362), 2.2, 0.16), swain=n("sk_wain", (0.215, 0.290, 0.225), 0.55, (0.172, 0.240, 0.184), 9, 0.10),
        srail=n("sk_rail", (0.150, 0.210, 0.165), 0.5, (0.120, 0.172, 0.134), 12, 0.12), sceil=n("sk_ceil", (0.470, 0.440, 0.365), 0.9, (0.420, 0.392, 0.322), 4, 0.10),
        sdoor=g(n("sk_door", (0.028, 0.030, 0.034), 0.42, (0.046, 0.047, 0.050), 5.5, 0.32), 0.40, 0.45), siron=g(n("sk_iron", (0.034, 0.032, 0.032), 0.5, (0.075, 0.046, 0.030), 26, 0.4), 0.45, 0.5), sworn=n("sk_worn", (0.205, 0.180, 0.145), 0.7, (0.110, 0.095, 0.075), 14, 0.5),
        sclap=n("sk_clap", (0.560, 0.555, 0.520), 0.75, (0.490, 0.480, 0.440), 6, 0.25), strim=n("sk_trim", (0.600, 0.595, 0.560), 0.6, (0.530, 0.520, 0.480), 8, 0.15), sroof=BZ.blocks("sk_roof", (0.105, 0.108, 0.112), (0.066, 0.068, 0.072), (0.022, 0.022, 0.024), 0.26, 0.17, 0.5),
        sstone=n("sk_stone", (0.330, 0.318, 0.290), 0.85, (0.250, 0.240, 0.216), 5, 0.5), sbell=BI._metal(n("sk_bell", (0.420, 0.270, 0.100), 0.36, (0.300, 0.180, 0.066), 14, 0.2), 1.0), sface=n("sk_face", (0.660, 0.640, 0.560), 0.4), sink=n("sk_ink", (0.012, 0.011, 0.010), 0.5),
        sred=n("sk_red", (0.420, 0.040, 0.022), 0.5), slabel=n("sk_label", (0.560, 0.500, 0.360), 0.9, (0.490, 0.430, 0.300), 14, 0.2), sbrass=BI._metal(n("sk_brass", (0.460, 0.320, 0.120), 0.34, (0.340, 0.220, 0.080), 60, 0.2), 1.0),
        sgrass=n("sk_blade", (0.150, 0.235, 0.050), 0.9, (0.225, 0.270, 0.075), 8), schalkw=chalk("sk_cw", (0.80, 0.79, 0.74)), schalkp=chalk("sk_cp", (0.760, 0.330, 0.400)), schalkb=chalk("sk_cb", (0.330, 0.560, 0.700)), schalky=chalk("sk_cy", (0.780, 0.640, 0.200)),
        old_card=n("sk_oldc", (0.300, 0.082, 0.070), 1.0, (0.215, 0.056, 0.050), 300, 0.55), thread_=n("sk_thread", (0.60, 0.58, 0.50), 0.9),
        paper1=n("sk_pa1", (0.640, 0.190, 0.095), 0.9), paper2=n("sk_pa2", (0.690, 0.480, 0.100), 0.9), paper3=n("sk_pa3", (0.130, 0.380, 0.385), 0.9), paper4=n("sk_pa4", (0.62, 0.58, 0.47), 0.9),
        # what they wear
        t_org=n("sk_torg", (0.620, 0.215, 0.040), 0.95, (0.520, 0.170, 0.030), 260, 0.22), t_teal=n("sk_tteal", (0.040, 0.250, 0.250), 0.95, (0.030, 0.200, 0.200), 260, 0.22), t_red=n("sk_tred", (0.500, 0.046, 0.040), 0.95, (0.410, 0.034, 0.030), 260, 0.22),
        t_mus=n("sk_tmus", (0.640, 0.430, 0.060), 0.95, (0.540, 0.355, 0.046), 260, 0.22), t_blu=n("sk_tblu", (0.105, 0.190, 0.390), 0.95, (0.080, 0.150, 0.315), 260, 0.22), t_str=VD.stripes("sk_tstr", ((0.560, 0.550, 0.500), (0.080, 0.230, 0.120)), 0.052, "Z", 0.1, 0.0),
        jean_=n("sk_jean", (0.062, 0.088, 0.150), 0.9, (0.044, 0.064, 0.112), 210, 0.3), khak=n("sk_khak", (0.330, 0.265, 0.165), 0.9, (0.275, 0.220, 0.135), 210, 0.3), navy_=n("sk_navy", (0.030, 0.042, 0.086), 0.9, (0.022, 0.032, 0.066), 210, 0.3), denk=n("sk_denk", (0.120, 0.170, 0.270), 0.9, (0.090, 0.130, 0.215), 210, 0.35),
        shoe_w=n("sk_shw", (0.600, 0.590, 0.550), 0.6, (0.520, 0.510, 0.470), 40, 0.15), shoe_r=n("sk_shr", (0.420, 0.050, 0.035), 0.6, (0.350, 0.040, 0.028), 40, 0.15), shoe_k=n("sk_shk", (0.040, 0.042, 0.050), 0.6, (0.028, 0.030, 0.036), 40, 0.15), shoe_g=n("sk_shg", (0.140, 0.290, 0.180), 0.6, (0.110, 0.240, 0.146), 40, 0.15),
        ssole=n("sk_sole", (0.560, 0.540, 0.480), 0.7), sockw=n("sk_sock", (0.580, 0.570, 0.530), 0.95, (0.500, 0.490, 0.450), 400, 0.3),
        h_fair=n("sk_hfair", (0.520, 0.360, 0.165), 0.45, (0.360, 0.235, 0.100), 90), h_aub=n("sk_haub", (0.330, 0.105, 0.034), 0.45, (0.215, 0.064, 0.022), 90), h_blk=n("sk_hblk", (0.020, 0.016, 0.014), 0.40, (0.034, 0.026, 0.022), 90), h_mid=n("sk_hmid", (0.165, 0.092, 0.044), 0.45, (0.100, 0.055, 0.027), 90),
        h_grey=n("sk_hgrey", (0.330, 0.325, 0.315), 0.6, (0.215, 0.210, 0.205), 420), misscard=n("sk_mcard", (0.150, 0.205, 0.235), 1.0, (0.112, 0.155, 0.180), 320, 0.5), missskirt=n("sk_mskirt", (0.190, 0.150, 0.125), 0.95, (0.140, 0.108, 0.090), 240, 0.35), ghost_=n("sk_ghost", (0.1, 0.1, 0.1), 0.9),
    )
    m["spane"], m["_pane72"] = pane72()
    m["sasph"] = asphalt72()
    m["swetst"], m["_wet"] = m["sstone"], None
    m.setdefault("biris2", n("sk_iris2", (0.050, 0.030, 0.016), 0.3, (0.028, 0.016, 0.009), 60))
    return m


def chalk(name, col):
    """Chalk on rough ground: it only catches on the grains that stand up."""
    m = D.mat(name, col, 1.0, tuple(0.85 * q for q in col), 60)
    nt = m.node_tree
    t, r, g = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeNewGeometry")
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 130, 3
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Max"].default_value = 0.40, 0.58, 0.88
    nt.links.new(g.outputs["Position"], t.inputs["Vector"]), nt.links.new(t.outputs["Fac"], r.inputs["Value"]), nt.links.new(r.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    return m


def pane72():
    """The high windows of the hall: old glass with the sky behind it. (material, node)"""
    m, b = V.emit("sk_pane", (0.60, 0.72, 0.80), 1.0)
    b.inputs["Base Color"].default_value = (0.30, 0.34, 0.36, 1)
    return m, b


def asphalt72():
    """A playground: pale old tarmac with cracks, and grass where the point attribute `road` says so."""
    m = D.mat("sk_asph", (0.290, 0.280, 0.258), 0.95, (0.225, 0.217, 0.200), 2.4, 0.35)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    vo, cr, mx, ge = N("TexVoronoi"), N("MapRange"), N("MixRGB"), N("NewGeometry")
    vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 0.42
    no, ad = N("TexNoise"), N("VectorMath")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.6, 3
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = (0.30,) * 3
    ln(ge.outputs["Position"], no.inputs["Vector"]), ln(no.outputs["Color"], ad.inputs[0]), ln(ge.outputs["Position"], ad.inputs[2]), ln(ad.outputs[0], vo.inputs["Vector"])
    cr.inputs["From Max"].default_value = 0.0065
    ln(vo.outputs["Distance"], cr.inputs["Value"])
    mx.inputs["Color1"].default_value = (0.150, 0.142, 0.126, 1)
    ln(cr.outputs["Result"], mx.inputs["Fac"]), ln(src, mx.inputs["Color2"])
    at, n2, m2, a2, g2 = N("Attribute"), N("TexNoise"), N("MapRange"), N("Math"), N("ValToRGB")
    at.attribute_name = "road"
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 7.0, 6
    a2.operation, a2.inputs[1].default_value = "MULTIPLY_ADD", 0.55
    ln(ge.outputs["Position"], n2.inputs["Vector"]), ln(n2.outputs["Fac"], a2.inputs[0]), ln(at.outputs["Fac"], a2.inputs[2])
    m2.inputs["From Min"].default_value, m2.inputs["From Max"].default_value = 0.70, 0.84
    ln(a2.outputs[0], m2.inputs["Value"])
    g2.color_ramp.elements[0].position, g2.color_ramp.elements[1].position = 0.35, 0.68
    g2.color_ramp.elements[0].color, g2.color_ramp.elements[1].color = (0.105, 0.150, 0.040, 1), (0.200, 0.225, 0.070, 1)
    ln(n2.outputs["Fac"], g2.inputs["Fac"])
    m3 = N("MixRGB")
    ln(m2.outputs["Result"], m3.inputs["Fac"]), ln(g2.outputs["Color"], m3.inputs["Color1"]), ln(mx.outputs["Color"], m3.inputs["Color2"]), ln(m3.outputs["Color"], p.inputs["Base Color"])
    ro = N("Value")
    ro.name = "wet"
    ro.outputs[0].default_value = 0.95
    ln(ro.outputs[0], p.inputs["Roughness"])
    return m


# ---------------------------------------------------------------- the door
class Door:
    """Two black leaves, hinged at the jambs, that open outwards. set(a): 0 shut, 1 wide open. As a thing it is only a door."""

    def __init__(self, m):
        self.root = H.empty("sk_doors")
        self.leaf = []
        for s in (-1, 1):
            e = H.empty(f"sk_leaf{s}", self.root, (s * DW, -0.02, 0))
            w = DW - 0.006
            it, ir = [], []
            nb = 9                                              # upright boards, no two the same width
            r = random.Random(4 + s)
            wd = [1 + 0.35 * r.random() for _ in range(nb)]
            k = w / sum(wd)
            x = 0.0
            for q in wd:
                it.append((tr((-s * (x + q * k / 2), 0.004 * r.random(), DH / 2 + 0.006)) @ rot(0.001 * r.uniform(-1, 1), 4, "Y"), (q * k - 0.004, 0.048, DH - 0.016)))
                x += q * k
            BI.slabs("sk_leafb", it, m["sdoor"], e, 0.0015, 3 + s)
            for z, h in ((0.20, 0.17), (1.05, 0.15), (DH - 0.24, 0.17)):     # ledges, on the inside
                bx("sk_ledge", (-s * w / 2, 0.040, z), (w - 0.10, 0.036, h), m["sdoor"], e, 0.006)
            for z in (0.36, DH - 0.42):                         # straps outside
                bx("sk_strap", (-s * w * 0.40, -0.030, z), (w * 0.78, 0.010, 0.062), m["siron"], e, 0.003)
                for q in range(6):
                    ir.append((tr((-s * (0.10 + 0.21 * q), -0.038, z)), (0.020, 0.012, 0.020)))
                lathe("sk_pin", [(0.018, -0.05), (0.018, 0.05)], m["siron"], e, (0, -0.030, z), 14, True)
            BZ.boxes("sk_nail", ir, m["siron"], e)
            for y in (-0.050, 0.080):                           # a ring to pull on, on both sides
                D.tube("sk_ring", [V3((-s * (w - 0.14) + 0.046 * C(a), y, 1.08 + 0.046 * S(a))) for a in [2 * PI * i / 24 for i in range(25)]], 0.0075, m["siron"], e)
                bx("sk_plate", (-s * (w - 0.14), y * 0.62 + 0.004, 1.13), (0.050, 0.020, 0.090), m["siron"], e, 0.004)
            self.leaf.append(e)
        self.obs = [o for o in fam(self.root) if o.type != "EMPTY"]
        self.set(1.0)

    def set(self, a, on=True, shadow=True):
        for s, e in zip((-1, 1), self.leaf):
            e.rotation_euler = (0, 0, s * a * 1.80)
        for o in self.obs:
            o.hide_render, o.visible_shadow = not on, shadow


def clockface(m, par, at, r=0.23, h=3, mi=0):
    """A school clock. Looks to +Y. Returns (hour hand, minute hand)."""
    e = H.empty("sk_clock", par, at)
    q = lathe("sk_cl", [(r * 0.2, 0.0), (r * 1.12, 0.0), (r * 1.16, 0.02), (r * 1.14, 0.055), (r * 1.03, 0.060), (r * 1.0, 0.040)], m["srail"], e, (0, 0, 0), 64, False)
    q.rotation_euler = (-PI / 2, 0, 0)
    q = K.disc("sk_clf", r * 1.02, m["sface"], e, 0.0, 0.004, 64)
    q.rotation_euler, q.location = (-PI / 2, 0, 0), (0, 0.030, 0)
    for i in range(12):
        a = 2 * PI * (i + 1) / 12
        K.text("sk_num", str(i + 1), r * 0.27, m["sink"], (-S(a) * r * 0.76, 0.0355, C(a) * r * 0.76), (PI / 2, 0, PI), e, 0.0004)
    BZ.boxes("sk_tick", [(rot(-2 * PI * i / 60, 4, "Y") @ tr((0, 0.0352, r * 0.94)), (r * (0.030 if i % 5 == 0 else 0.012), 0.002, r * (0.10 if i % 5 == 0 else 0.05))) for i in range(60)], m["sink"], e)
    out = []
    for nm, L, w, y in (("h", 0.50, 0.060, 0.040), ("m", 0.80, 0.040, 0.044), ("s", 0.86, 0.012, 0.048)):
        g = H.empty("sk_hand" + nm, e, (0, y, 0))
        bx("sk_h" + nm, (0, 0, r * L * 0.42), (r * w, 0.0025, r * L * 1.16), m["sink"] if nm != "s" else m["sred"], g, 0.0)
        out.append(g)
    q = K.disc("sk_boss", r * 0.05, m["sink"], e, 0.0, 0.004, 20)
    q.rotation_euler, q.location = (-PI / 2, 0, 0), (0, 0.052, 0)

    def go(hour):
        out[0].rotation_euler = (0, -2 * PI * (hour % 12) / 12, 0)
        out[1].rotation_euler = (0, -2 * PI * (hour % 1.0), 0)
        out[2].rotation_euler = (0, -2 * PI * ((hour * 60) % 1.0), 0)
    go(h + mi / 60)
    return go


# ---------------------------------------------------------------- the hall
NAMES = ("BEN", "ROSIE", "TOBY", "IVY", "SAM", "ELI", "NORA")


class Hall:
    """Boards, a sage green dado, cream plaster, a row of hooks on the +X side; at y = 0 the doorway, at y = HD the wall the shadows climb."""

    def __init__(self, m):
        self.m = m
        r = self.root = H.empty("sk_hall")
        g = random.Random(3)
        rows = [[], [], []]
        nx, w = 46, 2 * HW / 46
        for i in range(nx):
            y = -0.30 - g.random() * 2.4
            while y < HD:
                L = g.uniform(2.2, 3.6)
                a, b_ = max(y, -0.30), min(y + L, HD + 0.1)
                if b_ - a > 0.05:
                    if abs(-HW + w * (i + 0.5)) > DW and a < 0:
                        a = 0.0
                    rows[g.randrange(3)].append((tr((-HW + w * (i + 0.5), (a + b_) / 2, -0.012 - 0.0012 * g.random())), (w - 0.004, b_ - a - 0.003, 0.024)))
                y += L
        for q, mt in zip(rows, m["sfloor"]):
            BZ.boxes("sk_board", q, mt, r)
        Q.plane("sk_under", -HW - 0.2, HW + 0.2, -0.30, HD + 0.2, -0.030, m["sgap"], 2, 2, r)
        bx("sk_sill", (0, -0.16, 0.004), (2 * DW, 0.30, 0.020), m["sworn"], r, 0.006)       # the threshold, hollow with shoes
        # walls: solid slabs, so that no light finds a way round
        T_ = 0.30
        for nm, c, s in (("back", (0, HD + T_ / 2, HH / 2), (2 * HW + 2 * T_, T_, HH + 0.3)), ("lintel", (0, -T_ / 2, (DH + HH) / 2 + 0.05), (2 * DW + 0.02, T_ - 0.04, HH - DH + 0.1)),
                         ("jambl", (-(DW + HW + T_) / 2, -T_ / 2, HH / 2), (HW + T_ - DW, T_ - 0.04, HH + 0.1)), ("jambr", ((DW + HW + T_) / 2, -T_ / 2, HH / 2), (HW + T_ - DW, T_ - 0.04, HH + 0.1))):
            bx("sk_w" + nm, c, s, m["splas"], r, 0.0)
        bx("sk_wceil", (0, HD / 2 - 0.1, HH + 0.10), (2 * HW + 2 * T_, HD + 0.7, 0.20), m["sceil"], r, 0.0)
        for i in range(5):
            bx("sk_beam", (0, 0.9 + 1.95 * i, HH - 0.09), (2 * HW, 0.16, 0.20), m["sceil"], r, 0.008)
        self.pane = []
        for s in (-1, 1):                                       # the long walls; tall windows on the -X side
            wins = ((1.55, 2.65), (4.05, 5.15), (6.55, 7.65)) if s < 0 else ()
            z0, z1 = 1.62, 3.30
            e = H.empty("sk_long", r, (s * (HW + T_ / 2), 0, 0))
            ys = [0.0] + [q for a in wins for q in a] + [HD]
            for i in range(0, len(ys), 2):
                bx("sk_wside", (0, (ys[i] + ys[i + 1]) / 2, HH / 2), (T_, ys[i + 1] - ys[i] + 0.0, HH + 0.1), m["splas"], e, 0.0)
            for a, b_ in wins:
                bx("sk_wlow", (0, (a + b_) / 2, z0 / 2), (T_, b_ - a, z0), m["splas"], e, 0.0), bx("sk_whigh", (0, (a + b_) / 2, (z1 + HH) / 2 + 0.05), (T_, b_ - a, HH - z1 + 0.1), m["splas"], e, 0.0)
                p = Q.plane("sk_glass", 0, 1, 0, 1, 0, m["spane"], 2, 2, e)
                p.matrix_local = tr((-0.02, a, z0)) @ Matrix(((0, 0, 1, 0), (b_ - a, 0, 0, 0), (0, z1 - z0, 0, 0), (0, 0, 0, 1)))
                it = [(tr((0.02, (a + b_) / 2, z)), (0.036, b_ - a, 0.034)) for z in np.linspace(z0, z1, 5)] + [(tr((0.024, y, (z0 + z1) / 2)), (0.040, 0.034, z1 - z0)) for y in np.linspace(a, b_, 4)]
                BZ.boxes("sk_munt", it, m["strim"], e)
                bx("sk_sillw", (0.17, (a + b_) / 2, z0 - 0.015), (0.10, b_ - a + 0.16, 0.034), m["strim"], e, 0.006)
                for y in (a - 0.05, b_ + 0.05):
                    bx("sk_case", (0.157, y, (z0 + z1) / 2), (0.022, 0.10, z1 - z0 + 0.02), m["strim"], e, 0.003)
                bx("sk_case", (0.160, (a + b_) / 2, z1 + 0.055), (0.028, b_ - a + 0.24, 0.11), m["strim"], e, 0.003)
        # the dado, board by board
        dz = 0.98
        it = [(tr((s * (HW - 0.008), 0.05 + 0.10 * (i + 0.5), dz / 2)), (0.016, 0.097, dz)) for s in (-1, 1) for i in range(93)]
        it += [(tr((-HW + 0.10 * (i + 0.5), HD - 0.008, dz / 2)), (0.097, 0.016, dz)) for i in range(61)]
        it += [(tr((s * (DW + 0.18 + 0.10 * (i + 0.5)), 0.008, dz / 2)), (0.097, 0.016, dz)) for s in (-1, 1) for i in range(12) if DW + 0.18 + 0.10 * (i + 1) < HW]
        BZ.boxes("sk_dado", it, m["swain"], r)
        for s in (-1, 1):
            bx("sk_cap", (s * (HW - 0.016), HD / 2, dz + 0.016), (0.034, HD - 0.03, 0.036), m["srail"], r, 0.006), bx("sk_skirt", (s * (HW - 0.014), HD / 2, 0.06), (0.030, HD - 0.03, 0.12), m["srail"], r, 0.006)
            bx("sk_cap", (s * (DW + 0.18 + HW) / 2, 0.016, dz + 0.016), (HW - DW - 0.22, 0.034, 0.036), m["srail"], r, 0.006)
            bx("sk_jambi", (s * (DW + 0.085), 0.018, DH / 2 + 0.04), (0.17, 0.040, DH + 0.08), m["srail"], r, 0.005)
            bx("sk_reveal", (s * (DW + 0.006), -0.135, DH / 2), (0.014, 0.30, DH), m["srail"], r, 0.0)
        bx("sk_cap", (0, HD - 0.016, dz + 0.016), (2 * HW - 0.05, 0.034, 0.036), m["srail"], r, 0.006), bx("sk_skirt", (0, HD - 0.014, 0.06), (2 * HW - 0.05, 0.030, 0.12), m["srail"], r, 0.006)
        bx("sk_head", (0, 0.022, DH + 0.095), (2 * DW + 0.44, 0.050, 0.19), m["srail"], r, 0.006), bx("sk_headr", (0, -0.135, DH + 0.004), (2 * DW, 0.30, 0.014), m["srail"], r, 0.0)
        self.clock = clockface(m, r, (0, 0.012, DH + 0.60), 0.25)
        # hooks and names
        bx("sk_hookb", (HOOKX - 0.004, 2.55, HOOKZ), (0.026, 2.75, 0.120), m["srail"], r, 0.006)
        self.hook = []
        for i, nme in enumerate(NAMES):                         # hers is the last one, next to the door
            y = 1.45 + 0.365 * (6 - i)
            D.tube("sk_hook", [V3((HOOKX - 0.015, y, HOOKZ + 0.02)), V3((HOOKX - 0.055, y, HOOKZ + 0.005)), V3((HOOKX - 0.085, y, HOOKZ + 0.020)), V3((HOOKX - 0.088, y, HOOKZ + 0.052))], 0.0058, m["sbrass"], r)
            q = bx("sk_lab", (HOOKX - 0.012, y, HOOKZ + 0.155), (0.004, 0.262, 0.092), m["slabel"], r, 0.0)
            K.text("sk_labt", nme, 0.066, m["sink"], (HOOKX - 0.0146, y, HOOKZ + 0.155), (PI / 2, 0, -PI / 2), r, 0.0002, font=K.FONT.replace("Lora-Bold.ttf", "Nunito-Black.ttf"))
            self.hook.append(V3((HOOKX - 0.075, y, HOOKZ + 0.012)))
        self.card = cardigan(m, r, self.hook[-1] + V3((0.022, 0, 0)))
        # on the far wall: paper letters and a chain of paper children
        self.letters(m, r)
        for y in (3.0, 6.6):                                    # two globes that are never lit in June
            D.tube("sk_rod", [V3((0, y, HH)), V3((0, y, HH - 0.42))], 0.009, m["siron"], r)
            lathe("sk_glo", [(0.17 * S(PI * i / 24), 0.17 * -C(PI * i / 24)) for i in range(25)], m["sface"], r, (0, y, HH - 0.58), 40, False)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.set(True)

    def letters(self, m, r):
        word = "HAPPY SUMMER"
        x = -1.92
        ps = [m["paper1"], m["paper2"], m["paper3"]]
        P = []
        for i, c in enumerate(word):
            z = 2.70 - 0.16 * (1 - ((x + 0.0) / 2.05) ** 2)
            P.append(V3((x, HD - 0.022, z + 0.20)))
            if c != " ":
                bx("sk_flag", (x, HD - 0.018, z), (0.285, 0.004, 0.36), ps[i % 3], r, 0.0, )
                K.text("sk_let", c, 0.27, m["paper4"], (x, HD - 0.0225, z), (PI / 2, 0, 0), r, 0.0006)
            x += 0.35
        D.tube("sk_lstring", P, 0.004, m["thread_"], r)

    def set(self, on, day=1.0, col=(0.60, 0.72, 0.80), hour=3.0):
        b = self.m["_pane72"]
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), day
        self.clock(hour)
        show(self.obs, on)


def cardigan(m, par, at):
    """A small red cardigan that has hung on its hook for a very long time. It hangs from the loop of its neck, flat against the +X wall."""
    e = H.empty("sk_card", par, at)
    n, k = 96, 60
    rows = []
    for j in range(k):
        u = j / (k - 1)                                         # from the hook down
        z = 0.012 - 0.50 * u
        w = float(np.interp(u, (0, 0.05, 0.12, 0.22, 0.5, 1.0), (0.012, 0.045, 0.095, 0.120, 0.128, 0.142)))
        d = float(np.interp(u, (0, 0.05, 0.12, 0.3, 1.0), (0.010, 0.022, 0.036, 0.044, 0.046)))
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            f = 1 + 0.16 * ease(u, 0.1, 0.8) * S(5 * a + 1.2 * S(2 * a + 3 * u)) * 0.5
            row.append((-d * f * max(-0.35, C(a)) - 0.012, w * S(a) * (1 + 0.05 * S(7 * a + 4 * u)), z + 0.006 * S(3 * a)))
        rows.append(row)
    D.loft("sk_cardb", rows, m["old_card"], e)
    for s in (-1, 1):                                           # the sleeves
        P = D.bez([V3((-0.030, s * 0.085, -0.075)), V3((-0.046, s * 0.150, -0.130)), V3((-0.040, s * 0.168, -0.270)), V3((-0.030, s * 0.160, -0.435))], 40)
        D.loft("sk_cards", [[tuple(p + V3((C(a) * q * 0.80, S(a) * q, 0)) * (1 + 0.05 * S(3 * a + 20 * i / 40))) for a in [2 * PI * t / 28 for t in range(28)]] for i, p in enumerate(P) for q in [0.034 - 0.006 * i / 40 + (0.003 if i > 36 else 0)]], m["old_card"], e)
    for i in range(5):
        q = K.disc("sk_btn", 0.0085, m["sface"], e, 0, 0.004, 16)
        q.rotation_euler, q.location = (0, -PI / 2, 0), (-0.060 - 0.004 * S(i), 0.012, -0.13 - 0.078 * i)
    return e


# ---------------------------------------------------------------- outside
class Yard:
    """The front of the schoolhouse, the landing, a playground with chalk on it, grass, a fence, trees, the road."""

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("sk_yard")
        f = self.front = H.empty("sk_front", r)
        # clapboards round the doorway
        WX, Z1 = HW + 0.45, 4.05
        it = []
        h = 0.135
        for i in range(int((Z1 - YG) / h)):
            z = YG + h * (i + 0.5)
            for a, b_ in (((-WX, -DW - 0.16), (DW + 0.16, WX)) if z < DH + 0.18 else ((-WX, WX),)):
                it.append((tr(((a + b_) / 2, -0.312, z)) @ rot(-0.13, 4, "X"), (b_ - a, 0.018, h + 0.012)))
        zt, i = Z1, 0
        PK = 6.35
        while zt < PK - 0.10:                                   # the gable
            w = (WX + 0.10) * (1 - (zt - Z1 + h / 2) / (PK - Z1))
            it.append((tr((0, -0.312, zt + h / 2)) @ rot(-0.13, 4, "X"), (2 * w, 0.018, h + 0.012)))
            zt += h
        BZ.boxes("sk_claps", it, m["sclap"], f)
        E.solid("sk_gableb", [(-WX, -0.29, YG), (WX, -0.29, YG), (WX, -0.29, Z1), (0, -0.29, PK), (-WX, -0.29, Z1), (-DW, -0.29, YG), (-DW, -0.29, DH), (DW, -0.29, DH), (DW, -0.29, YG)], [(0, 5, 6, 4), (8, 1, 2, 7), (4, 6, 7, 2, 3)], m["strim"], f, False)
        for s in (-1, 1):
            bx("sk_corner", (s * (WX - 0.05), -0.335, (Z1 + YG) / 2), (0.15, 0.030, Z1 - YG), m["strim"], f, 0.004)
            bx("sk_case2", (s * (DW + 0.09), -0.338, DH / 2 + 0.04), (0.18, 0.045, DH + 0.10), m["strim"], f, 0.005)
            a = math.atan2(PK - Z1, WX)
            L = math.hypot(PK - Z1, WX) + 0.45
            q = bx("sk_barge", (s * (WX / 2 + 0.10), -0.40, (PK + Z1) / 2 + 0.02), (L, 0.04, 0.20), m["strim"], f, 0.004)
            q.rotation_euler = (0, s * a, 0)
            q = bx("sk_roofs", (s * (WX / 2 + 0.12), HD / 2 - 0.05, (PK + Z1) / 2 + 0.16), (L + 0.10, HD + 1.0, 0.07), m["sroof"], f, 0.0)
            q.rotation_euler = (0, s * a, 0)
            for y0 in (0.0,):
                bx("sk_sidew", (s * WX, HD / 2 + 0.1, (Z1 + YG) / 2), (0.06, HD + 0.7, Z1 - YG), m["sclap"], f, 0.0)
        bx("sk_head2", (0, -0.345, DH + 0.16), (2 * DW + 0.50, 0.062, 0.20), m["strim"], f, 0.005), bx("sk_drip", (0, -0.375, DH + 0.275), (2 * DW + 0.60, 0.13, 0.035), m["strim"], f, 0.005)
        # the bell in its little house
        for x in (-0.44, 0.44):
            for y in (-0.05, 0.83):
                bx("sk_post", (x, y, PK + 0.55), (0.11, 0.11, 1.30), m["strim"], f, 0.004)
        bx("sk_bbase", (0, 0.39, PK - 0.02), (1.16, 1.16, 0.40), m["sclap"], f, 0.004), bx("sk_btop", (0, 0.39, PK + 1.20), (1.20, 1.20, 0.10), m["strim"], f, 0.004)
        E.solid("sk_bcap", [(-0.68, -0.29, PK + 1.25), (0.68, -0.29, PK + 1.25), (0.68, 1.07, PK + 1.25), (-0.68, 1.07, PK + 1.25), (0, 0.39, PK + 2.05)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m["sroof"], f, False)
        lathe("sk_bellb", [(0.02, 0.40), (0.10, 0.39), (0.13, 0.32), (0.15, 0.18), (0.20, 0.06), (0.25, 0.0), (0.235, 0.0), (0.13, 0.20)], m["sbell"], f, (0, 0.39, PK + 0.55), 48, False)
        # the landing and the ground
        self.stone = bx("sk_land", (0, (YS - 0.29) / 2, YG / 2 - 0.12), (2 * DW + 1.05, -YS - 0.29, -YG + 0.24 - 0.012), m["sstone"], r, 0.012)
        nx, ny = 150, 220
        X, Y = np.meshgrid(np.linspace(-15, 15, nx), np.linspace(-34, 0.0, ny), indexing="ij")
        road = np.clip(np.minimum(np.minimum(5.3 - np.abs(X), Y + 12.6) * 1.2 + 0.5, 1.0), 0, 1)
        road = np.maximum(road, np.clip((1.2 - np.abs(Y + 17.6)) * 1.2 + 0.5, 0, 1))
        z = YG - 0.012 + (1 - road) * (0.035 + 0.05 * V.nz(X.ravel(), Y.ravel(), 0.5, 3).reshape(X.shape))
        o = E.solid("sk_ground", np.stack([X, Y, z], -1).reshape(-1, 3), [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], m["sasph"], r)
        o.data.attributes.new("road", "FLOAT", "POINT").data.foreach_set("value", road.astype(np.float32).ravel())
        self.ground = o
        t = D.tuft(rng, m["sgrass"], 9, 0.10, 0.5)
        sp = []
        while len(sp) < 5200:
            x, y = rng.uniform(-13, 13), rng.uniform(-33, 0)
            on = (abs(x) < 5.55 and y > -12.85) or abs(y + 17.6) < 1.5
            if on and not (rng.random() < 0.004):
                continue
            sp.append((x, y, YG + 0.01, rng.uniform(0.6, 1.4), rng.uniform(0, 6.28)))
        W.scatter("sk_tufts", t, sp).parent = r
        P = []                                                  # a white fence along the road, open where the path goes through
        for i in range(-52, 53):
            x = i * 0.19
            if abs(x) > 1.6:
                P += [(tr((x, -15.6, YG + 0.44)), (0.085, 0.020, 0.88)), (tr((x, -15.6, YG + 0.90)) @ rot(PI / 4, 4, "Y"), (0.060, 0.0198, 0.060))]
        for s in (-1, 1):
            P += [(tr((s * 5.75, -15.56, YG + zz)), (8.3, 0.035, 0.075)) for zz in (0.26, 0.68)] + [(tr((s * 1.62, -15.55, YG + 0.50)), (0.13, 0.13, 1.06))]
        self.fence = BZ.boxes("sk_fence", P, m["strim"], r)
        me = [ME.tree(m) for _ in range(1)][0]
        self.trees = W.scatter("sk_trees", me, [(-8.5, -24, 0.3, 3.0, 0.4), (-3.6, -27, 0.2, 3.8, 1.9), (2.2, -26, 0.4, 3.3, 3.0), (7.6, -24.5, 0.2, 3.9, 4.4), (12, -21, 0.2, 3.4, 2.2), (-12.6, -19.5, 0.2, 3.6, 5.0), (-9.6, -6.8, 0.2, 2.5, 1.2), (10.2, -5.8, 0.2, 2.7, 0.3)])
        self.trees.parent = r
        self.maple = RL.oak(random.Random(8), dict(m, **{}), 6.4, 4.6, 15000) if False else None
        self.chalk()
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.face = [o for o in fam(f) if o.type != "EMPTY"]
        self.set(True)

    def chalk(self):
        """Hopscotch, and a row of children holding hands, the way children draw them. The last one has braids."""
        m, r, zc = self.m, self.root, YG - 0.012 + 0.0040
        g = random.Random(6)

        def line(P, mt, w=0.020):
            P = [V3((x + g.uniform(-0.004, 0.004), y + g.uniform(-0.004, 0.004), 0)) for x, y in P]
            Z_ = []
            for a, b_ in zip(P, P[1:]):
                k = max(2, int((b_ - a).length / 0.05))
                Z_ += [a.lerp(b_, i / k) for i in range(k)]
            Z_.append(P[-1])
            L, R = [], []
            for i, p in enumerate(Z_):
                d = (Z_[min(i + 1, len(Z_) - 1)] - Z_[max(i - 1, 0)]).normalized()
                q = V3((-d.y, d.x, 0)) * w * (0.42 + 0.16 * g.random())
                L.append((p.x + q.x, p.y + q.y, zc)), R.append((p.x - q.x, p.y - q.y, zc))
            n = len(Z_)
            E.solid("sk_chalk", L + R, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], mt, r, False)
        # hopscotch: x to the right, y towards the school
        x0, y0, q = 3.05, -9.6, 0.46
        cells = [(0, 0), (0, 1), (-0.5, 2), (0.5, 2), (0, 3), (-0.5, 4), (0.5, 4), (0, 5)]
        for i, (a, b_) in enumerate(cells):
            x, y = x0 + a * q, y0 + b_ * q
            line([(x - q / 2, y), (x + q / 2, y), (x + q / 2, y + q), (x - q / 2, y + q), (x - q / 2, y)], m["schalkw"])
            t = K.text("sk_hop", str(i + 1), 0.27, m["schalkw"], (x, y + q / 2, zc), (0, 0, 0), r, 0.0002)
            t.data.align_y = "CENTER"
        # the row of children
        kc = (m["schalky"], m["schalkw"], m["schalkb"], m["schalkw"], m["schalkp"], m["schalky"], m["schalkw"])
        X0, Y0, st = -4.2, -8.7, 0.52
        ring = lambda x, y, a: [(x + a * C(2 * PI * i / 18), y + a * S(2 * PI * i / 18)) for i in range(19)]    # noqa: E731
        for i, mt in enumerate(kc):
            x = X0 + st * i
            line(ring(x, Y0 + 0.80, 0.105), mt), line([(x, Y0 + 0.69), (x, Y0 + 0.36)], mt), line([(x - 0.10, Y0), (x, Y0 + 0.36), (x + 0.10, Y0)], mt)
            line([(x - st / 2 + 0.01, Y0 + 0.44), (x, Y0 + 0.60), (x + st / 2 - 0.01, Y0 + 0.44)], mt)
            if i == 6:
                for s in (-1, 1):
                    line([(x + s * 0.09, Y0 + 0.84), (x + s * 0.17, Y0 + 0.74), (x + s * 0.15, Y0 + 0.66), (x + s * 0.20, Y0 + 0.58)], m["schalkp"])
        sun_ = (-3.9, -6.4)
        line(ring(*sun_, 0.26), m["schalky"], 0.028)
        for i in range(10):
            a = 2 * PI * i / 10
            line([(sun_[0] + 0.33 * C(a), sun_[1] + 0.33 * S(a)), (sun_[0] + 0.50 * C(a), sun_[1] + 0.50 * S(a))], m["schalky"], 0.024)

    def set(self, on, wet=0.0, front=True):
        self.m["sasph"].node_tree.nodes["wet"].outputs[0].default_value = 0.95 - 0.68 * wet
        self.m["sstone"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85 - 0.60 * wet
        show(self.obs, on)
        if on and not front:
            show(self.face, False)


class Regen:
    """Rain that falls outside the door only. set(t, cam, k): k = how much light it catches."""

    def __init__(self, n=2600, box=((-7, 7), (-15, -0.9), (YG, 5.4))):
        r = np.random.default_rng(6)
        self.b = np.array(box, float)
        self.p = r.random((n, 3)) * (self.b[:, 1] - self.b[:, 0])
        self.v = r.uniform(0.85, 1.15, n)
        self.n = n
        m = self.mt = bpy.data.materials.new("sk_rain")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        at, em, tb, ad, mu, o = (nt.nodes.new("ShaderNode" + q) for q in ("Attribute", "Emission", "BsdfTransparent", "AddShader", "Math", "OutputMaterial"))
        at.attribute_name, mu.operation, em.inputs["Color"].default_value = "lit", "MULTIPLY", (0.80, 0.90, 1.0, 1)
        ln = nt.links.new
        ln(at.outputs["Fac"], mu.inputs[0]), ln(mu.outputs[0], em.inputs["Strength"]), ln(tb.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], o.inputs["Surface"])
        self.k = mu.inputs[1]
        self.o = E.solid("sk_rainm", np.zeros((4 * n, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], m, None, False)
        self.at = self.o.data.attributes.new("lit", "FLOAT", "POINT")
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = self.o.visible_transmission = False
        self.set()

    def set(self, t=0.0, cam=None, k=0.0, beam=0.0, lamps=()):
        self.o.hide_render = cam is None
        if cam is None:
            return
        cam = np.array(cam)
        lo, sz = self.b[:, 0], self.b[:, 1] - self.b[:, 0]
        vel = np.stack([0.5 * self.v, 0 * self.v, -8.6 * self.v], 1)
        P = lo + (self.p + vel * t) % sz
        d = vel / np.linalg.norm(vel, axis=1)[:, None]
        v = P - cam
        r = np.linalg.norm(v, axis=1)
        sd = np.cross(d, v)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        L = (np.linalg.norm(vel, axis=1) / 40)[:, None]
        w = np.maximum(0.0008, 0.00042 * r)[:, None]
        lit = np.full(self.n, 0.10)
        for q in lamps:                                         # drops in front of a lamp shine
            q = np.array(q)
            dd = np.linalg.norm(P - q, axis=1)
            lit += beam * np.exp(-((P[:, 0] - q[0]) / (0.5 + 0.18 * np.abs(P[:, 1] - q[1]))) ** 2) * np.exp(-((P[:, 2] - q[2]) / (0.4 + 0.10 * np.abs(P[:, 1] - q[1]))) ** 2) / (0.6 + 0.12 * dd)
        lit = lit * np.clip((r - 0.8) / 1.2, 0, 1)
        co = np.stack([P + sd * w, P - sd * w, P - sd * w + d * L, P + sd * w + d * L], 1).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.at.data.foreach_set("value", np.repeat(lit, 4).astype(np.float32))
        self.o.data.update()
        self.k.default_value = k


# ---------------------------------------------------------------- the children
def _head(m, skin, hair, style, curls, iris):
    def make(nm, mm, par, *_):
        return VAN.Head(nm, dict(mm, sky=m[skin], **{hair: m[hair]}), par, hair, style, iris, curls)
    return make


def pupil(m, name, k, skin, hand, nail, hair, style, top, low, shoe, curls=False, short=False, iris="biris", skirt=None):
    """One of us, on the last day of school: a T-shirt, jeans or shorts, trainers. Same calls as mere.Sam."""
    real = HA.KidHead
    mk = _head(m, skin, hair, style, curls, iris)

    def once(*a):
        HA.KidHead = real
        return mk(*a)
    HA.KidHead = once
    try:
        p = ME.Sam(dict(m, hood2=m[top], bskin=m[hand], sky=m[skin], q_nail=m[nail], q_snk=m[shoe], q_sole=m["ssole"], q_jean=m[low]), name, k)
    finally:
        HA.KidHead = real
    p.nm = name
    p.hd.hide_render = True
    for o in {q for a in p.g.arms for e in a for q in fam(e)} | set(fam(p.g.root)):
        n = o.name
        if n.startswith(("h_cord", "h_string", "h_knot", "h_pocket", "h_hoodneck")) or (n.startswith("h_sleeve") and not n.startswith("h_sleeve_el") and o.parent.name.startswith(name + "_fore")):
            bpy.data.objects.remove(o)
        elif n.startswith("h_sleeve_el"):
            o.data = o.data.copy()
            o.data.materials[0] = m[hand]
            o.scale = (0.76,) * 3
        elif n.startswith("h_jean") and (short or skirt):
            for v in o.data.vertices:
                v.co.z = max(v.co.z, (-0.30 if short else -0.10) + 0.02 * (v.co.z + 0.30))
    lathe(name + "_rib", [(0.060, -0.030), (0.092, -0.026), (0.094, -0.008), (0.084, 0.002), (0.074, 0.000), (0.066, -0.012)], m[top], p.g.root, (0, 0.000, p.g.zs + 0.002), 48, False)
    lathe(name + "_nk", [(0.060, -0.05), (0.056, 0.0), (0.050, 0.05), (0.050, 0.10)], m[hand], p.g.root, (0, 0.006, p.g.zs - 0.010), 40, False)
    if short or skirt:
        for s, e in zip((-1, 1), p.g.legs):
            q = H.empty(name + "_f", e, (s * 0.082, 0.010, -0.70))
            PU.shin(name + "_shin", m[hand], q, 0.56)
            lathe(name + "_sock", [(0.030, 0.06), (0.036, 0.08), (0.036, 0.15), (0.042, 0.155), (0.042, 0.195), (0.034, 0.197)], m["sockw"], q, (0, 0.014, 0), 30, False)
    if skirt:
        rows = []
        for j in range(22):
            u = j / 21
            w, d = 0.165 + 0.115 * u ** 0.8, 0.130 + 0.110 * u ** 0.8
            rows.append([(C(a) * w * (1 + 0.07 * u * S(9 * a)), 0.002 + S(a) * d * (1 + 0.07 * u * S(9 * a)), 0.735 - 0.340 * u) for a in [2 * PI * i / 108 for i in range(108)]])
        D.loft(name + "_skirt", rows, m[skirt], p.g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    stand = p.stand

    def go(*a, **kw):
        M = stand(*a, **kw)
        p.eye = p.h.root.matrix_world @ V3((0, -0.085, 0.010))
        return M
    p.stand = go
    p.objs = lambda: [o for q in (p.g.root, p.g.head, p.neck, p.h.root, *[h.root for h in p.g.hands], *[e for a in p.g.arms for e in a], *p.g.legs) for o in fam(q) if o.type != "EMPTY" and o is not p.hd]
    p.ghost = lambda on: BK.ghostly(p.objs(), on)

    def dark(on):                                               # on: stands in the light and throws no shadow
        for o in p.objs():
            o.visible_shadow = not on
    p.bare = dark
    return p


def ponytail(p, m, mt, name):
    r = np.random.default_rng(3)
    u = np.linspace(0, 1, 30)
    K_ = np.array([(0, 0.110, 0.100), (0, 0.165, 0.128), (0, 0.205, 0.090), (0, 0.215, 0.010), (0, 0.190, -0.080), (0, 0.165, -0.150)])
    c = np.stack([np.interp(u, np.linspace(0, 1, 6), K_[:, i]) for i in range(3)], 1)
    for _ in range(5):
        c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    n = 520
    f, w = r.uniform(0, 2 * PI, n), 0.030 * np.sqrt(r.uniform(0.02, 1.0, n))
    g = np.interp(u, (0, 0.06, 0.4, 0.8, 1.0), (0.25, 0.42, 1.0, 0.80, 0.22))
    L = c[None] + np.stack([w[:, None] * np.cos(f)[:, None] * g, 0.7 * w[:, None] * np.sin(f)[:, None] * g, 0.6 * w[:, None] * np.sin(f)[:, None] * g], 2)
    p.h.hair.append(E.ribbons(name + "_pony", L, np.interp(u, (0, 1), (0.0022, 0.0012)), mt, p.h.head))
    q = lathe(name + "_tie2", [(0.011, -0.007), (0.018, -0.004), (0.018, 0.004), (0.011, 0.007)], m["t_teal"], p.h.head, (0, 0, 0), 24, False)
    q.location, q.rotation_euler = (0, 0.118, 0.106), (-0.95, 0, 0)


def ballcap(p, m, mt, name):
    """A baseball cap, a little too big."""
    e = H.empty(name + "_capx", p.h.head, (0, 0.012, 0.052))
    e.rotation_euler = (0.10, 0, 0)
    rows = [[(C(a) * 0.113 * C(b), S(a) * 0.121 * C(b), 0.100 * S(b)) for a in [2 * PI * i / 48 for i in range(48)]] for b in np.linspace(0.0, PI / 2 - 0.02, 16)]
    D.loft(name + "_capd", rows, mt, e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    v, f = [], []
    for j in range(9):
        for i in range(25):
            a = -PI / 2 + (i / 24 - 0.5) * 2.0
            q = 1 + 0.62 * j / 8 * C((i / 24 - 0.5) * 2.0) ** 0.5
            v.append((C(a) * 0.112 * (1 + (q - 1) * 0.30), S(a) * 0.119 * q, 0.004 - 0.020 * (j / 8) ** 1.4 - 0.018 * abs(i / 12 - 1) ** 2 * j / 8))
    f = [(j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i) for j in range(8) for i in range(24)]
    E.solid(name + "_capb", v, f, mt, e).modifiers.new("t", "SOLIDIFY").thickness = 0.004


WHO = ("ben", "rosie", "toby", "ivy", "sam", "eli")


def child(m, name):
    if name == "ben":                                           # curls, orange, shorts
        return pupil(m, name, 0.74, "juskin", "juhand", "junail", "curly", "boy", "t_org", "khak", "shoe_w", curls=True, short=True, iris="juiris")
    if name == "rosie":                                         # two puffs, teal
        p = pupil(m, name, 0.70, "juskin", "juhand", "junail", "curly", "boy", "t_teal", "jean_", "shoe_r", curls=True, iris="juiris")
        for s in (-1, 1):
            MC.curls(p.h, m["curly"], (s * 0.092, 0.040, 0.084), 0.050, 1300, 5 + s, "rosie_puff")
        return p
    if name == "toby":                                          # straw hair, stripes, the smallest
        return pupil(m, name, 0.64, "kidskin", "kidskin", "nnail", "h_fair", "boy", "t_str", "navy_", "shoe_g", short=True)
    if name == "ivy":                                           # a ponytail, red, a denim skirt
        p = pupil(m, name, 0.76, "kidskin", "kidskin", "nnail", "h_mid", "boy", "t_red", "jean_", "shoe_w", skirt="denk")
        ponytail(p, m, m["h_mid"], name)
        return p
    if name == "sam":                                           # black hair under a cap, blue
        p = pupil(m, name, 0.72, "nskin", "nskin", "nnail", "h_blk", "boy", "t_blu", "jean_", "shoe_k", iris="biris2")
        ballcap(p, m, m["t_org"], name)
        return p
    return pupil(m, "eli", 0.72, "kidskin", "kidskin", "nnail", "h_aub", "boy", "t_mus", "jean_", "shoe_w")                     # me


class Nora:
    """She is never in the picture. Only the light knows that she is there: two braids that stand off, a wide dress, thin legs. Same calls as mere.Sam."""

    def __init__(self, m, k=0.72):
        g_ = m["ghost_"]
        mm = dict(m, **{q: g_ for q in ("hood2", "bskin", "kidskin", "q_nail", "q_snk", "q_sole", "q_jean")})
        real, keep = HA.KidHead, m
        HA.KidHead = lambda nm, mx, par, *_: real(nm, dict(mx, sky=m["kidskin"], h_mid=g_), par, "h_mid", "girl", "biris")
        try:
            p = self.p = ME.Sam(mm, "nora", k)
        finally:
            HA.KidHead = real
        for o in fam(p.g.root):
            if o.name.startswith(("h_cord", "h_string", "h_knot", "h_pocket", "h_hoodneck")):
                bpy.data.objects.remove(o)
        for o in fam(p.h.root):
            if o.name.startswith("nora") and "_plait" in o.name:
                o.data.splines.clear()
            elif o.name.startswith("nora") and "_tie" in o.name:
                o.data.clear_geometry()
        p.hd.hide_render = True
        self.k, self.g, self.h = k, p.g, p.h
        self.br = []
        for s in (-1, 1):
            e = H.empty("nora_br", p.h.head, (s * 0.080, 0.010, 0.030))      # they stand off to the sides and end in the air, clear of her shoulders
            P = D.bez([V3((0, 0, 0)), V3((s * 0.060, 0.0, 0.052)), V3((s * 0.150, 0.0, 0.050)), V3((s * 0.215, 0.0, -0.030)), V3((s * 0.262, 0, -0.150))], 60)
            rows = []
            for i, q in enumerate(P):
                u = i / 60
                d = (P[min(i + 1, 60)] - P[max(i - 1, 0)]).normalized()
                a_ = d.cross(V3((0, 1, 0))).normalized()
                w = (0.0250 - 0.006 * u) * (1 + 0.30 * abs(S(PI * u * 6.0)) - 0.15)
                w *= 0.50 if 0.80 < u < 0.86 else (1.30 if u >= 0.86 else 1)
                rows.append([tuple(q + a_ * C(t) * w + V3((0, 1, 0)) * S(t) * w * 0.8) for t in [2 * PI * j / 20 for j in range(20)]])
            D.loft("nora_brm", rows, g_, e)
            q_ = P[50]
            for q in (-1, 1):                                   # a bow at the end
                E.solid("nora_bow", [(q_.x, -0.006, q_.z), (q_.x + q * 0.066, -0.006, q_.z + 0.040), (q_.x + q * 0.062, -0.006, q_.z - 0.030), (q_.x, 0.006, q_.z), (q_.x + q * 0.066, 0.006, q_.z + 0.040), (q_.x + q * 0.062, 0.006, q_.z - 0.030)],
                        [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], g_, e, False)
            self.br.append(e)
        rows = []
        for j in range(26):                                     # the dress
            u = j / 25
            w, d = 0.128 + 0.165 * u ** 1.15, 0.105 + 0.160 * u ** 1.15
            rows.append([(C(a) * w * (1 + 0.05 * u * S(8 * a)), S(a) * d * (1 + 0.05 * u * S(8 * a)), 0.840 - 0.420 * u) for a in [2 * PI * i / 96 for i in range(96)]])
        D.loft("nora_dress", rows, g_, p.g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        for lg, s in zip(p.g.legs, (-1, 1)):
            for o in fam(lg):
                if o.name.startswith("h_jean"):                 # thin legs
                    for v in o.data.vertices:
                        v.co.x, v.co.y = s * 0.082 + (v.co.x - s * 0.082) * 0.62, v.co.y * 0.62
        self.objs = lambda: [o for q in (p.g.root, p.g.head, p.neck, p.h.root, *[h.root for h in p.g.hands], *[e for a in p.g.arms for e in a], *p.g.legs) for o in fam(q) if o.type != "EMPTY" and o is not p.hd]
        self.nm = "nora"
        BK.ghostly(self.objs(), True)

    def hide(self):
        self.p.hide()

    def swing(self, a=0.0, b=0.0):
        for e, q in zip(self.br, (a, b)):
            e.rotation_euler = (0, q, 0)

    def stand(self, *a, **kw):
        return self.p.stand(*a, **kw)

    def ghost(self, on):
        BK.ghostly(self.objs(), True)


# ---------------------------------------------------------------- the grown-ups
class Miss(VD.Mor):
    """Our teacher, sixty: grey hair cut to the jaw, a blue cardigan, a long skirt."""

    def __init__(self, m, art="ladyold"):
        was = VD.HeadM

        class Grey(BK.HeadA):
            def __init__(self, nm, _art, mm, *a):
                super().__init__(nm, art, mm, *a)
        VD.HeadM = Grey
        try:
            super().__init__(dict(m, boyskin=m["skold"] if art != "lady" else m["kidskin"], nnail=m["nnail"], sweat=m["misscard"], jeans=m["missskirt"], hairm=m["h_grey"], sock=m["leather"], work=m["leather"], steel=m["sbrass"], iris=m["iris"]), 0.98)
        finally:
            VD.HeadM = was
        g = self.g
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]
        for o in fam(g.root):                                   # shoulders that slope
            if o.name.startswith("mom_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.80 + V3((-s_ * 0.016, 0, -0.016))
        rows = []
        for z in np.linspace(0.16, 0.90, 36):
            w, d = np.interp(z, (0.16, 0.5, 0.84, 0.90), (0.240, 0.215, 0.186, 0.172)), np.interp(z, (0.16, 0.5, 0.84, 0.90), (0.215, 0.190, 0.146, 0.136))
            q = 0.013 * (1 - z)
            rows.append([(C(a) * (w + q * S(12 * a)), 0.004 + S(a) * (d + q * S(12 * a)), z) for a in [2 * PI * i / 120 for i in range(120)]])
        D.loft("miss_skirt", rows, m["missskirt"], g.root)
        for i in range(5):
            q = K.disc("miss_btn", 0.0095, m["sbrass"], g.root, 0, 0.005, 18)
            q.rotation_euler, q.location = (PI / 2, 0, 0), (0.004, -0.1415 + 0.006 * abs(i - 2), 1.20 - 0.085 * i)
        self.hide()

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.16


def myarm(m, name="my_", s=-1):
    """My own arm in the mustard T-shirt: a bare forearm."""
    return VD.Arm(name, dict(m, boyskin=m["kidskin"], pyj=m["t_mus"], pyja=m["t_mus"]), s)


class Cars:
    """Two cars at the fence that came to fetch us; they face the door. set(on, k): k = how bright the headlights are."""

    def __init__(self, m, sc):
        import nightcar as N
        import hunan as HU
        nm = N.mats()
        self.cars = []
        for i, (x, y, col) in enumerate(((-0.55, -14.2, (0.055, 0.110, 0.125)), (2.35, -14.9, (0.230, 0.200, 0.150)))):
            q = dict(nm)
            q["paint"] = Q.gloss(D.mat(f"sk_paint{i}", col, 0.3, tuple(0.85 * v for v in col), 3), 0.25, 0.6)
            q["own"], q["ownk"] = V.emit(f"sk_own{i}", (1.0, 0.90, 0.70), 0.0)
            c = N.Sedan(q, sc)
            c.root.matrix_world = tr((x, y, YG))
            for li in c.low:
                li.energy = 0
            c.back.energy = 0
            c.k_ = q["ownk"]
            self.cars.append(c)
        self.lamp = [V3((x + s * 0.63, y + 2.27, YG + 0.66)) for x, y in ((-0.55, -14.2), (2.35, -14.9)) for s in (-1, 1)]
        self.halo = [HU.halo(f"sk_halo{i}", (1.0, 0.90, 0.72)) for i in range(4)]
        self.obs = [o for c in self.cars for o in fam(c.root) if o.type not in ("EMPTY", "LIGHT")]
        for o in self.obs:
            o["was"] = bool(o.hide_render)
        self.set(False)

    def set(self, on, k=0.0, cam=None, size=1.0):
        for o in self.obs:
            o.hide_render = not on or o["was"]
        for i, c in enumerate(self.cars):
            c.k_.inputs["Emission Strength"].default_value = 16 * k + 0.02
            for li in c.low:
                li.energy = 0
            c.back.energy = 0
        for p, h in zip(self.lamp, self.halo):
            if on and k > 0.01 and cam is not None:
                h(p + V3((0, 0.12, 0)), cam, 0.95 * size * (0.6 + 0.4 * k), 1.5 * k)
            else:
                h(V3((0, 0, -300)), V3((0, 0, 0)), 0.01, 0.0)


# ---------------------------------------------------------------- what plays in the yard
def dog72(sc):
    """The dog of the house next door: ginger and white. It has a shadow."""
    import wolf as WF
    w = WF.Wolf(sc, fur=22000, seed=9, coat=((0.330, 0.150, 0.050), (0.470, 0.250, 0.095), (0.660, 0.560, 0.420)), hair=0.42)
    w.eye_b.inputs["Emission Strength"].default_value = 0.0
    w.eye_b.inputs["Base Color"].default_value = (0.020, 0.011, 0.007, 1)
    return w


def ball72(m, r=0.115):
    """A red rubber ball with a yellow stripe."""
    e = H.empty("sk_ball")
    lathe("sk_bl", [(r * S(a), -r * C(a)) for a in np.linspace(0.005, PI - 0.005, 40)], m["sred"], e, n=60)
    lathe("sk_bs", [(r * 1.004 * S(a), -r * 1.004 * C(a)) for a in np.linspace(PI / 2 - 0.16, PI / 2 + 0.16, 8)], m["paper2"], e, n=60, cap=False)
    return e


class leaves72:
    """A few leaves of September that come down and lie round two shoes."""

    def __init__(self, m, n=46):
        import gogae as GG
        r = np.random.default_rng(12)
        mt = [D.mat("sk_leaf%d" % i, c, 0.8, tuple(0.7 * q for q in c), 40, 0.3) for i, c in enumerate(((0.560, 0.200, 0.035), (0.600, 0.360, 0.050)))]
        self.L = [GG.Leaves("sk_lv%d" % i, n, q, 3 + i) for i, q in enumerate(mt)]
        self.rest = [np.stack([r.uniform(-1.6, 2.4, n), r.uniform(-1.0, 2.6, n), 0 * r.random(n)], 1) for _ in mt]
        self.at = [np.where(r.random(n) < 0.62, -9.0, r.uniform(0.0, 2.6, n)) for _ in mt]      # when each one lands; most lie there already
        self.ph = [r.uniform(0, 6.28, n) for _ in mt]
        self.set()

    def set(self, t=0.0, c=None, u=0.0):
        for L, R, a, p in zip(self.L, self.rest, self.at, self.ph):
            if c is None:
                L.set()
                continue
            q = R + np.array((c[0], c[1], c[2] + 0.006))
            h = np.clip(a - u, 0, 9)
            P = q + np.stack([0.16 * np.sin(3.1 * u + p) * np.minimum(1, h) + 0.25 * h, 0.10 * np.cos(2.7 * u + p) * np.minimum(1, h), 0.62 * h], 1)
            L.set(P, q)

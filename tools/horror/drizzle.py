"""EP115: a small wooden hand that grants three wishes; my room with a window full of rain; our street wet, dry, under pennies and under water; a ball field; a lake that is gone.
My room is at the origin (the window in the back wall, +Y), the street at x = 60, the field at x = 160, the lake at x = 260. Metres.
Cobalt blue belongs to the rain and to all the water that comes from it, and to nothing else."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BA
import belle as BL
import bengal as B
import bespoke as BE
import birch as BI
import biscuit as BC
import breizh as BZ
import detail as D
import duckwell as DW
import eire as E
import ginkgo as GK
import gott as GT
import gumnut as GN
import hag as H
import haricot as HC
import marche as MC
import murmur as MU
import rails as RA
import salar as SA
import skein as SN
import skogs as SK
import souris as RI
import station as Q
import tangren as TG
import umi as U
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
G2 = PI / 2
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease, sm = GT.fam, GT.show, A.bx, A.lathe, A.ease, GN.sm
FAR = tr((0, 0, -300))
COB, COBD = (0.030, 0.120, 0.900), (0.010, 0.036, 0.330)
X0, X1, Y0, Y1, HH = -1.72, 1.72, -2.05, 1.80, 2.52             # my room
CX = 0.28                                                       # the middle of the window and of the desk
WIN = (CX - 0.62, CX + 0.62, 1.03, 2.10)
DESK = (CX, 1.43, 0.74)                                         # its top
SILL = Y1 - 0.060, 0.958                                        # y of its middle, z of its top
BEDX, BEDY = X0 + 0.56, -0.56                                   # where the bed's own frame stands
HANDAT = (CX - 0.02, 1.30, 0.740)                               # where the wooden hand stands on the desk
TIDE = 1.16                                                     # how high the water stood once
SX = 60.0                                                       # the street: my house looks to -Y, the road at y = -9
FX = 160.0                                                      # the field: home plate
LX = 260.0                                                      # the lake: the end of the jetty
HOR = Path(__file__).resolve().parents[2] / "assets" / "horror"
SEA = 5.55                                                      # how high the water stands in the street at last
RIDGE = 7.60


# ---------------------------------------------------------------- materials
def _crack(name, a, b, scale, deep):
    """Mud that has dried: plates, and dark lines between them."""
    m, nt, p, tc, ln, N = BA._mat(name)
    n1, v, mr, mx, no, m2, bp = (N("ShaderNode" + k) for k in ("TexNoise", "TexVoronoi", "MapRange", "MixRGB", "TexNoise", "MixRGB", "Bump"))
    ad = N("ShaderNodeMixRGB")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = scale * 0.7, 3
    ad.inputs[0].default_value = 0.10
    ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], ad.inputs[1]), ln(n1.outputs["Color"], ad.inputs[2])
    v.feature = "DISTANCE_TO_EDGE"
    v.inputs["Scale"].default_value = scale
    ln(ad.outputs[0], v.inputs["Vector"]), ln(v.outputs["Distance"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.012, 0.050
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.1, 4
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], m2.inputs[0])
    m2.inputs[1].default_value, m2.inputs[2].default_value = (*a, 1), (*b, 1)
    ln(mr.outputs[0], mx.inputs[0]), ln(m2.outputs[0], mx.inputs[2])
    mx.inputs[1].default_value = (*[0.16 * q for q in b], 1)
    ln(mx.outputs[0], p.inputs["Base Color"]), ln(mr.outputs[0], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = deep, 0.02
    p.inputs["Roughness"].default_value = 0.95
    return m


def _stain(name, col):
    """Where water stood: a brown edge that fades away downwards. Attribute tone.r: how strong."""
    m, nt, p, tc, ln, N = BA._mat(name)
    at, tp, mx, out = N("ShaderNodeVertexColor"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
    sp = N("ShaderNodeSeparateColor")
    at.layer_name = "tone"
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (*col, 1), 0.95
    ln(at.outputs["Color"], sp.inputs[0]), ln(sp.outputs[0], mx.inputs[0]), ln(tp.outputs[0], mx.inputs[1]), ln(p.outputs[0], mx.inputs[2]), ln(mx.outputs[0], out.inputs["Surface"])
    return m


def _wet(name, col, em, a):
    """Rain: cobalt, a little light of its own, and thin."""
    m, nt, p, tc, ln, N = BA._mat(name)
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (*col, 1), 0.12
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*col, 1), em
    p.inputs["Alpha"].default_value = a
    return m, p.inputs["Emission Strength"]


def _writing(name, a, b):
    """The note while it is being written: picture a, and picture b as far as the pencil has come. Returns (material, how far: u of the last line 0..1)."""
    m, nt, p, tc, ln, N = BA._mat(name)
    x, le, mx = N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeMixRGB")
    I_ = []
    for f in (a, b):
        q = N("ShaderNodeTexImage")
        q.image = bpy.data.images.load(str(HOR / f), check_existing=True)
        ln(tc.outputs["UV"], q.inputs["Vector"]), I_.append(q)
    le.operation = "LESS_THAN"
    ln(tc.outputs["UV"], x.inputs[0]), ln(x.outputs["X"], le.inputs[0]), ln(le.outputs[0], mx.inputs[0]), ln(I_[0].outputs["Color"], mx.inputs[1]), ln(I_[1].outputs["Color"], mx.inputs[2]), ln(mx.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    return m, le.inputs[1]


def _heap(name):
    """Pennies from further away: round scales, some new, most of them old."""
    m, nt, p, tc, ln, N = BA._mat(name)
    v, r, bp, no = (N("ShaderNode" + k) for k in ("TexVoronoi", "ValToRGB", "Bump", "TexNoise"))
    v.inputs["Scale"].default_value = 34.0
    ln(tc.outputs["Object"], v.inputs["Vector"])
    sp = N("ShaderNodeSeparateColor")
    ln(v.outputs["Color"], sp.inputs[0]), ln(sp.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].color, e[1].color = (0.145, 0.052, 0.024, 1), (0.62, 0.235, 0.105, 1)
    e.new(0.55).color = (0.300, 0.108, 0.048, 1)
    ln(r.outputs[0], p.inputs["Base Color"]), ln(v.outputs["Distance"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value, bp.invert = 0.9, 0.012, True
    p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = 0.72, 0.42
    return m


def mats():
    m = BE.mats()
    n, g = D.mat, Q.gloss
    # the hand
    m["dz_hand"] = g(U._wood("dz_hand", (0.420, 0.205, 0.085), (0.215, 0.088, 0.034), "z", 26.0, 0.42), 0.46, 0.35)
    m["dz_handd"] = g(U._wood("dz_handd", (0.250, 0.112, 0.045), (0.130, 0.052, 0.022), "z", 22.0, 0.30), 0.42, 0.35)
    # my room
    m["dz_papx"], m["dz_papy"] = (VD.stripes("dz_pap" + ax.lower(), [(0.560, 0.430, 0.285), (0.610, 0.485, 0.335), (0.560, 0.430, 0.285), (0.470, 0.290, 0.190)], 0.300, ax, 0.05, 0.0) for ax in "XY")
    m["dz_ceil"], m["dz_floor"] = n("dz_ceil", (0.600, 0.545, 0.460), 0.95, (0.550, 0.495, 0.415), 5, 0.05), BC.boards("dz_floor", (0.300, 0.185, 0.108), (0.180, 0.102, 0.056))
    m["dz_trim"] = n("dz_trim", (0.690, 0.635, 0.545), 0.55, (0.640, 0.585, 0.500), 24, 0.06)
    m["dz_wood"], m["dz_woodz"], m["dz_top"] = U._wood("dz_wood", (0.370, 0.215, 0.112), (0.225, 0.120, 0.058), "x", 5.0, 0.2), U._wood("dz_woodz", (0.370, 0.215, 0.112), (0.225, 0.120, 0.058), "z", 5.0, 0.2), g(U._wood("dz_top", (0.400, 0.232, 0.120), (0.250, 0.134, 0.064), "x", 4.0, 0.12), 0.40, 0.35)
    m["dz_brass"] = BI._metal(n("dz_brass", (0.560, 0.350, 0.130), 0.34, (0.430, 0.260, 0.090), 40, 0.05), 0.85)
    m["dz_stain"] = _stain("dz_stain", (0.115, 0.062, 0.030))
    m["dz_rug"] = BC.rings("dz_rug", ((0.420, 0.155, 0.085), (0.560, 0.440, 0.290), (0.300, 0.190, 0.120), (0.500, 0.300, 0.130)))
    m["dz_quilt"] = BC.patch("dz_quilt", ((0.520, 0.210, 0.110), (0.600, 0.480, 0.320), (0.350, 0.240, 0.150), (0.560, 0.360, 0.150), (0.420, 0.130, 0.080)))
    m["dz_sheet"] = n("dz_sheet", (0.720, 0.665, 0.570), 0.95, (0.660, 0.605, 0.515), 90, 0.2)
    m["dz_iron"] = g(n("dz_iron", (0.120, 0.070, 0.048), 0.5), 0.45, 0.4)
    m["dz_shade"], q = V.emit("dz_shade", (1.0, 0.62, 0.28), 1.0)
    m["_shade"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.420, 0.270, 0.130, 1)
    m["dz_curt"] = n("dz_curt", (0.520, 0.265, 0.130), 0.95, (0.440, 0.215, 0.102), 60, 0.3)
    m["dz_paper"], m["dz_ink"] = n("dz_paper", (0.640, 0.540, 0.390), 0.95, (0.570, 0.475, 0.335), 14, 0.15), n("dz_ink", (0.040, 0.026, 0.020), 0.6)
    for k in ("note", "homework", "march", "october", "nodive", "score"):
        m["dz_" + k] = VD.printed("dz_" + k, f"threefingers/{k}.png")[0]
    m["dz_wnote"], m["_wrote"] = _writing("dz_wnote", "threefingers/note0.png", "threefingers/note.png")
    for i, c in enumerate(((0.420, 0.120, 0.070), (0.520, 0.340, 0.130), (0.230, 0.170, 0.110), (0.560, 0.470, 0.340), (0.290, 0.095, 0.075))):
        m[f"dz_bk{i}"] = n(f"dz_bk{i}", c, 0.8, tuple(0.8 * q for q in c), 60, 0.2)
    m["dz_leath"], m["dz_leathd"] = g(n("dz_leath", (0.360, 0.165, 0.070), 0.6, (0.260, 0.112, 0.046), 26, 0.35), 0.48, 0.35), n("dz_leathd", (0.150, 0.066, 0.030), 0.8)
    m["dz_ball"], m["dz_seam"] = n("dz_ball", (0.700, 0.660, 0.580), 0.6, (0.620, 0.575, 0.495), 40, 0.1), n("dz_seam", (0.480, 0.070, 0.045), 0.8)
    # water
    m["dz_rain"], m["_rain"] = _wet("dz_rain", COB, 0.85, 0.62)
    m["dz_drop"], m["_drop"] = _wet("dz_drop", COB, 0.45, 0.92)
    m["dz_pud"], m["_pudw"], m["_pudr"] = DW._water("dz_pud", 0.05, (0.012, 0.050, 0.360), 0.002, 0.2)
    m["dz_sea"], m["_seaw"], m["_sear"] = DW._water("dz_sea", 0.11, (0.010, 0.045, 0.340), 0.0050, 0.75)
    # coins
    m["dz_cent"] = BI._metal(n("dz_cent", (0.560, 0.215, 0.098), 0.34, (0.340, 0.120, 0.054), 90, 0.10), 0.80)
    m["dz_centd"] = BI._metal(n("dz_centd", (0.260, 0.100, 0.050), 0.50, (0.170, 0.066, 0.034), 60, 0.10), 0.60)
    m["dz_heap"] = _heap("dz_heap")
    # the street
    m["dz_grass"], m["dz_dust"] = n("dz_grass", (0.115, 0.120, 0.066), 1.0, (0.070, 0.078, 0.044), 1.4, 0.8), _crack("dz_dust", (0.520, 0.350, 0.190), (0.400, 0.252, 0.128), 1.9, 0.8)
    m["dz_tar"], m["dz_tard"] = g(n("dz_tar", (0.066, 0.062, 0.064), 0.4, (0.046, 0.043, 0.045), 30, 0.2), 0.26, 0.5), n("dz_tard", (0.330, 0.240, 0.155), 0.95, (0.250, 0.178, 0.112), 3, 0.3)
    m["dz_walk"] = n("dz_walk", (0.360, 0.330, 0.290), 0.9, (0.290, 0.262, 0.226), 5, 0.3)
    for i, c in enumerate(((0.560, 0.455, 0.310), (0.420, 0.215, 0.130), (0.400, 0.345, 0.255), (0.590, 0.510, 0.390))):
        m[f"dz_h{i}"] = VD.stripes(f"dz_h{i}", [c, tuple(0.86 * q for q in c)], 0.36, "Z", 0.5, 0.0, on="Object")
    m["dz_roof"], m["dz_roof1"] = n("dz_roof", (0.165, 0.088, 0.062), 0.9, (0.100, 0.052, 0.038), 7, 0.6), n("dz_roof1", (0.205, 0.158, 0.120), 0.9, (0.135, 0.102, 0.078), 7, 0.6)
    m["dz_brick"] = BZ.blocks("dz_brick", (0.340, 0.130, 0.080), (0.250, 0.088, 0.054), (0.300, 0.250, 0.200), 0.22, 0.075, 0.5, True, 0.012, 0.9)
    m["dz_pane"] = g(n("dz_pane", (0.030, 0.028, 0.030), 0.1), 0.08, 0.7)
    m["dz_lit"], m["_lit"] = (lambda q: (q[0], q[1].inputs["Emission Strength"]))(V.emit("dz_lit", (1.0, 0.70, 0.38), 1.0))
    m["dz_door"] = n("dz_door", (0.350, 0.110, 0.065), 0.6, (0.300, 0.092, 0.054), 8, 0.1)
    m["dz_bark"], m["dz_tleaf"] = n("dz_bark", (0.135, 0.092, 0.062), 0.95, (0.066, 0.044, 0.030), 9, 0.6), GK.fanmat("dz_tleaf", ((0.150, 0.150, 0.060), (0.115, 0.125, 0.052), (0.190, 0.170, 0.065)), 0.0, 0.3)
    m["dz_far"] = n("dz_far", (0.270, 0.220, 0.165), 1.0, (0.220, 0.178, 0.132), 0.2, 0.2)
    # the field
    m["dz_turf"] = n("dz_turf", (0.170, 0.190, 0.075), 1.0, (0.120, 0.142, 0.056), 1.1, 0.7)
    m["dz_clay"] = n("dz_clay", (0.420, 0.215, 0.110), 0.95, (0.340, 0.165, 0.082), 1.6, 0.4)
    m["dz_chalk"], m["dz_post"], m["dz_wire"] = n("dz_chalk", (0.740, 0.710, 0.650), 0.95), n("dz_post", (0.290, 0.225, 0.160), 0.9, (0.200, 0.150, 0.104), 6, 0.3), n("dz_wire", (0.360, 0.330, 0.290), 0.5)
    # the lake
    m["dz_mud"] = _crack("dz_mud", (0.470, 0.330, 0.205), (0.340, 0.226, 0.134), 1.15, 1.0)
    m["dz_plank"] = U._wood("dz_plank", (0.350, 0.262, 0.180), (0.215, 0.152, 0.098), "x", 5.0, 0.6)
    m["dz_boat"], m["dz_boati"] = n("dz_boat", (0.560, 0.180, 0.095), 0.7, (0.440, 0.135, 0.070), 4, 0.2), n("dz_boati", (0.440, 0.335, 0.215), 0.85, (0.330, 0.245, 0.152), 9, 0.3)
    m["dz_stone"], m["dz_feath"] = n("dz_stone", (0.430, 0.385, 0.325), 0.9, (0.340, 0.300, 0.250), 5, 0.4), n("dz_feath", (0.480, 0.420, 0.350), 0.95, (0.330, 0.285, 0.235), 60, 0.2)
    m["dz_tin"] = BI._metal(n("dz_tin", (0.470, 0.445, 0.410), 0.40, (0.360, 0.340, 0.310), 20, 0.1), 0.7)
    # people
    P = dict(dz_uni=(0.640, 0.585, 0.490), dz_slv=(0.420, 0.125, 0.070), dz_slvd=(0.330, 0.095, 0.052), dz_pant=(0.590, 0.540, 0.455), dz_pyj=(0.165, 0.270, 0.150), dz_pyjd=(0.660, 0.590, 0.480), dz_mom=(0.360, 0.190, 0.130), dz_dad=(0.330, 0.270, 0.180), dz_old=(0.420, 0.330, 0.230), dz_man=(0.260, 0.180, 0.130), dz_trou=(0.200, 0.160, 0.130))
    for k, c in P.items():
        m[k] = n(k, c, 0.95, tuple(0.84 * q for q in c), 170, 0.25)
    m["dz_cap"], m["dz_capd"] = n("dz_cap", (0.420, 0.120, 0.066), 0.9, (0.350, 0.098, 0.054), 160, 0.2), n("dz_capd", (0.300, 0.080, 0.046), 0.9)
    m["dz_shoe"] = n("dz_shoe", (0.150, 0.090, 0.060), 0.7, (0.110, 0.064, 0.042), 40, 0.2)
    m["dz_umb"], m["dz_umbd"] = n("dz_umb", (0.480, 0.175, 0.085), 0.7, (0.410, 0.145, 0.070), 30, 0.1), n("dz_umbd", (0.120, 0.075, 0.050), 0.5)
    m["dz_spark"] = V.emit("dz_spark", (1.0, 0.92, 0.78), 5.0)[0]
    return m


def _uv(name, P, m, par, flip=False):
    """A rectangle with a picture: its four corners, from the lower left one round."""
    return VD.leaflet(name, P, [(0, 0), (1, 0), (1, 1), (0, 1)], m, par)


# ---------------------------------------------------------------- the hand
class Wish:
    """The wooden hand, 0.215 m tall on its foot. set(M (its foot), left: how many fingers still stand (3 .. 0, also between), quiver)."""
    K = 0.92

    def __init__(self, m):
        e = self.root = H.empty("dz_wish")
        self.foot = [lathe("dz_foot", MU.MI.round6([(0.0001, 0.0), (0.046, 0.0), (0.050, 0.004), (0.050, 0.012), (0.043, 0.018), (0.030, 0.022), (0.024, 0.030), (0.0225, 0.040), (0.027, 0.047), (0.029, 0.052), (0.026, 0.058), (0.0001, 0.060)], 3), m["dz_handd"], e, (0, 0, 0), 60, False)]
        for z, r in ((0.0085, 0.0508), (0.0500, 0.0298)):
            B.torus("dz_ftr", r, 0.0012, z, m["dz_hand"], e)
        self.h = B.Hand("dz_wh", m["dz_hand"], m["dz_handd"], 1, 1.0, 1.02, 1.04, 0.12, 0.05)
        self.h.nob.hide_render = self.h.nob.hide_viewport = True    # it is carved from one piece
        self.set()

    def set(self, M=None, left=3.0, quiver=0.0):
        self.root.matrix_world = M if M is not None else FAR
        if M is None:
            self.h.place(None)
            return
        f = lambda i: ease(left, i, i + 1)                      # noqa: E731
        c = lambda k: 0.03 + 1.42 * (1 - k)                     # noqa: E731
        self.h.set((c(f(0)) + quiver, c(f(1)) + quiver, c(f(2)) + quiver, 1.42), 1.0)
        self.h.place(M @ tr((0, 0, 0.066)) @ Matrix.Scale(self.K, 4))

    def tip(self, i=1):
        """The point of finger i (0 the first one) while it stands."""
        x0, z0, L, r, sp = B.Hand.F[i]
        return self.root.matrix_world @ V3((x0 * self.K, 0, 0.066 + self.K * (z0 + L)))


# ---------------------------------------------------------------- rain
class Rain:
    """Streaks round the camera. set(cam, look (unit vector), t, k 0..1 how many, long, wide, v, keep=f(P) -> bool, hang 0..1: the drops stand still in the air)"""
    BOX = np.array((9.0, 13.0, 6.5))

    def __init__(self, m, n=5200, name="dz_rn"):
        g = np.random.default_rng(115)
        self.n, self.b, self.v = n, g.random((n, 3)) * self.BOX, g.uniform(0.86, 1.14, n)
        self.u = g.random(n)
        self.o = E.solid(name, np.zeros((6 * n, 3)), [tuple(range(6 * j, 6 * j + 6)) for j in range(n)], m["dz_rain"], None, False)
        self.o.visible_shadow = False
        self.set()

    def set(self, cam=None, look=(0, 1, 0), t=0.0, k=1.0, long=0.30, wide=0.0016, v=7.5, keep=None, hang=0.0, wind=0.05, near=0.55):
        self.o.hide_render = self.o.hide_viewport = cam is None or k <= 0
        if self.o.hide_render:
            return
        cam, look = np.array(cam, float), np.array(look, float)
        mid = cam + look * np.array((3.6, 5.2, 0)) * 1.0 + np.array((0, 0, 0.4))
        P = self.b.copy()
        P[:, 2] -= v * self.v * t
        P[:, 0] += wind * v * t
        lo = mid - self.BOX / 2
        P = lo + (P - lo) % self.BOX
        d = P - cam
        f = np.linalg.norm(d, axis=1)
        on = (self.u < k) & (f > near) & (P[:, 2] > 0.0)
        if keep is not None:
            on &= keep(P)
        side = np.cross(d / f[:, None], (0, 0, 1.0))
        side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9
        up = np.array((-wind, 0, 1.0))
        L = (long * (1 - hang) + 0.016 * hang) * (0.7 + 0.6 * self.u)
        w = np.maximum(0.0011, wide * f) * (1 + 1.2 * hang)
        w = np.where(hang > 0.5, np.maximum(w, 0.0045), w)
        a, b = side * w[:, None] / 2, up[None] * (L / 2)[:, None]
        Q_ = np.stack([P - b, P - 0.55 * b - a, P + 0.25 * b - 0.55 * a, P + b, P + 0.25 * b + 0.55 * a, P - 0.55 * b + a], 1)
        Q_[~on] = (0, 0, -900)
        self.o.data.vertices.foreach_set("co", Q_.reshape(-1, 3).astype(np.float32).ravel())
        self.o.data.update()


class Pane:
    """Drops on the outside of my window. set(t, k 0..1): some sit, some run and leave a line."""

    def __init__(self, m, par, many=330, run=18):
        g = np.random.default_rng(7)
        self.w = (WIN[0], WIN[1], WIN[2], WIN[3])
        self.y = Y1 + 0.052
        self.p = np.stack([g.uniform(WIN[0], WIN[1], many), np.full(many, self.y), g.uniform(WIN[2], WIN[3], many)], 1)
        self.r, self.u = 0.0026 + 0.0052 * g.random(many) ** 2.4, g.random(many)
        q = bpy.data.meshes.new("dz_bead")
        s = SA.BY_ball("dz_bead0", 1.0, m["dz_drop"], None, 10, 8)
        s.data.transform(Matrix.Diagonal((1.0, 0.45, 1.12, 1)))
        me = s.data
        bpy.data.objects.remove(s), bpy.data.meshes.remove(q)
        self.sw = RI.Swarm("dz_beads", me, many + run, par)
        self.sw.o.visible_shadow = self.sw.one.visible_shadow = False
        self.rx, self.rp, self.rv, self.ra = g.uniform(WIN[0] + 0.02, WIN[1] - 0.02, run), g.random(run), g.uniform(0.10, 0.34, run), g.uniform(0, 6, run)
        self.K = 26
        self.o = E.solid("dz_trail", np.zeros((run * self.K * 2, 3)), [(j * self.K * 2 + 2 * i, j * self.K * 2 + 2 * i + 1, j * self.K * 2 + 2 * i + 3, j * self.K * 2 + 2 * i + 2) for j in range(run) for i in range(self.K - 1)], m["dz_drop"], par, False)
        self.o.visible_shadow = False

    def _x(self, j, z):
        return self.rx[j] + 0.012 * np.sin(9 * z + self.ra[j]) + 0.006 * np.sin(23 * z + 2 * self.ra[j])

    def set(self, t=0.0, k=1.0):
        self.o.hide_render = k <= 0
        if k <= 0:
            self.sw.set()
            return
        Ms = [tr(tuple(p)) @ Matrix.Scale(float(r), 4) for p, r, u in zip(self.p, self.r, self.u) if u < k]
        H_, z0 = WIN[3] - WIN[2], WIN[2]
        V_ = np.full((len(self.rx), self.K, 2, 3), -900.0)
        for j in range(len(self.rx)):
            if self.ra[j] / 6 > k:
                continue
            q = self.rp[j] * (H_ + 0.5) + self.rv[j] * (t + 0.6 * S(0.9 * t + self.ra[j]) * 0.8)
            z = WIN[3] - (q % (H_ + 0.5))
            if z > z0 + 0.004:
                Ms.append(tr((float(self._x(j, z)), self.y - 0.001, z)) @ Matrix.Scale(0.0072, 4))
            zz = np.clip(np.linspace(z, min(WIN[3], z + 0.42), self.K), z0, WIN[3])
            w = 0.0034 * np.linspace(1, 0.15, self.K)
            x = self._x(j, zz)
            V_[j, :, 0], V_[j, :, 1] = np.stack([x - w / 2, np.full(self.K, self.y - 0.002), zz], 1), np.stack([x + w / 2, np.full(self.K, self.y - 0.002), zz], 1)
        self.sw.set(Ms)
        self.o.data.vertices.foreach_set("co", V_.reshape(-1, 3).astype(np.float32).ravel()), self.o.data.update()


class Rings:
    """Rings where rain hits water. set(t, (x0, x1, y0, y1), z, k, size): z is a number."""

    def __init__(self, m, n=70):
        g = np.random.default_rng(9)
        self.n, self.p, self.u = n, g.random((n, 2)), g.random(n)
        o = lathe("dz_ring0", [(0.90, 0.0), (0.955, 0.030), (1.0, 0.0)], m["dz_drop"], None, (0, 0, 0), 40, False)
        o2 = lathe("dz_ring1", [(0.52, 0.0), (0.555, 0.022), (0.59, 0.0)], m["dz_drop"], None, (0, 0, 0), 36, False)
        me = MC.bake("dz_ring", [o, o2])
        for q in (o, o2):
            bpy.data.objects.remove(q)
        self.sw = RI.Swarm("dz_rings", me, n)
        self.sw.o.visible_shadow = self.sw.one.visible_shadow = False
        self.set()

    def set(self, t=0.0, box=None, z=0.0, k=1.0, size=0.16, keep=None):
        if box is None:
            self.sw.set()
            return
        L = []
        for i in range(self.n):
            if self.u[i] > k:
                continue
            c = t * 1.7 + 7 * self.u[i]
            q, a = int(c), c % 1.0
            r = random.Random(1000 * i + q)
            x, y = box[0] + (box[1] - box[0]) * r.random(), box[2] + (box[3] - box[2]) * r.random()
            if keep is None or keep(x, y):
                L.append(tr((x, y, z + 0.0015)) @ Matrix.Scale(size * (0.12 + 0.88 * a ** 0.7) * (0.6 + 0.8 * r.random()), 4))
        self.sw.set(L)


# ---------------------------------------------------------------- my room
def _crumple(seed, r=0.036):
    """A note somebody has read and thrown away."""
    me = D.rock_mesh(random.Random(seed), None, 0.92) if False else None
    s = SA.BY_ball("dz_cr", 1.0, None, None, 22, 16)
    g = np.empty(len(s.data.vertices) * 3, np.float32)
    s.data.vertices.foreach_get("co", g)
    g = g.reshape(-1, 3)
    k = np.random.default_rng(seed)
    d = k.normal(size=(26, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    c = np.min(np.where(g @ d.T > 0.1, k.uniform(0.70, 1.0, 26)[None] / np.maximum(g @ d.T, 0.1), 9.0), 1)
    g = g * (np.minimum(c, 1.08) * (1 + k.uniform(-0.05, 0.05, len(g))))[:, None] * r
    return s, g


class Room:
    """set(on, view=0..: nothing here; lamp 0..1, month 0 March 1 October, k_notes how many crumpled notes lie there, uncurl: one of them lies open)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("dz_room")
        M = dict(m, yn_trim=m["dz_trim"], yn_win=m["dz_pane"])
        SN.wallx("dz_wl", X0, X1, Y1, 0, HH, m["dz_papx"], e, [WIN]), SN.wallx("dz_wl", X0, X1, Y0, 0, HH, m["dz_papx"], e)
        SN.wally("dz_wm", Y0, Y1, X0, 0, HH, m["dz_papy"], e), SN.wally("dz_wm", Y0, Y1, X1, 0, HH, m["dz_papy"], e)
        SN.flat_("dz_fl", X0, X1, Y0, Y1, 0.0, m["dz_floor"], e), SN.flat_("dz_cl", X0, X1, Y0, Y1, HH, m["dz_ceil"], e)
        SN.skirting(M, e, ((X0, Y1 - 0.012), (X1, Y1 - 0.012)), ((X0 + 0.012, Y0), (X0 + 0.012, Y1)), ((X1 - 0.012, Y0), (X1 - 0.012, Y1)), ((X0, Y0 + 0.012), (X1, Y0 + 0.012)))
        # a door in the wall on the right
        q = H.empty("dz_dq", e)
        q.matrix_local = tr((X1, -1.05, 0)) @ rot(-G2, 4, "Z")
        BC.door_(q, dict(m, bi_brass=m["dz_brass"]), "dz_door", 0.80, 2.0, "dz_dleaf", 0.030)
        SN.frame(M, q, 0.0, 0.80, 2.0, 0.0)
        # the window: a frame, a cross, a sill
        n0 = {o.name for o in e.children}
        SN.window(M, e, *WIN, Y1)
        for o in [o for o in e.children if o.name not in n0 and o.name.startswith("yn_gl")]:
            bpy.data.objects.remove(o)                          # one looks right through it
        for x0, x1, z0, z1 in ((WIN[0] - 0.01, WIN[0], WIN[2], WIN[3]), (WIN[1], WIN[1] + 0.01, WIN[2], WIN[3]), (WIN[0], WIN[1], WIN[3], WIN[3] + 0.01), (WIN[0], WIN[1], WIN[2] - 0.01, WIN[2])):
            bx("dz_rv", ((x0 + x1) / 2, Y1 + 0.075, (z0 + z1) / 2), (max(0.012, x1 - x0), 0.15, max(0.012, z1 - z0)), m["dz_trim"], e, 0.0)
        self.pane = Pane(m, e)
        for s in (-1, 1):                                       # curtains, pushed aside
            r = []
            for z in np.linspace(0.90, 2.26, 14):
                r.append([((WIN[0] if s < 0 else WIN[1]) + s * (0.20 * u - 0.045), Y1 - 0.085 - 0.020 * S(u * 30 + 1.2 * s), z) for u in np.linspace(0, 1, 60)])
            D.loft("dz_cu", r, m["dz_curt"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        D.tube("dz_cr", [V3((WIN[0] - 0.30, Y1 - 0.085, 2.275)), V3((WIN[1] + 0.30, Y1 - 0.085, 2.275))], 0.010, m["dz_brass"], e)
        # where the water stood
        n = 240
        for wall in range(4):
            a, b = ((X0, X1), (Y0, Y1), (X1, X0), (Y1, Y0))[wall]
            V_, C_, f = [], [], []
            for i in range(n):
                p = a + (b - a) * i / (n - 1)
                h = TIDE + 0.010 * S(3.1 * p + wall) + 0.005 * S(11.0 * p + 2 * wall) + 0.0025 * S(37 * p)
                x, y = ((p, Y1 - 0.0022), (X1 - 0.0022, p), (p, Y0 + 0.0022), (X0 + 0.0022, p))[wall]
                for j, (dz, k) in enumerate(((0.004, 0.0), (0.0, 0.80), (-0.010, 0.55), (-0.040, 0.24), (-0.16, 0.11), (-0.55, 0.05), (-1.02, 0.03))):
                    V_.append((x, y, h + dz)), C_.append((k * (0.85 + 0.3 * abs(S(5 * p + j))),) * 3)
            for i in range(n - 1):
                gap = wall == 0 and WIN[0] - 0.02 < a + (b - a) * (i + 0.5) / (n - 1) < WIN[1] + 0.02      # not across the glass
                f += [(7 * i + j, 7 * i + j + 1, 7 * i + j + 8, 7 * i + j + 7) for j in range(4 if gap else 0, 6)]
            o = GT._grid("dz_tide", V_, f, m["dz_stain"], np.array(C_), e)
            o.visible_shadow = False
        # the desk
        x, y, z = DESK
        bx("dz_dk", (x, y, z - 0.016), (1.26, 0.62, 0.032), m["dz_top"], e, 0.006)
        for s in (-1, 1):
            for yy in (y - 0.27, y + 0.27):
                bx("dz_dkl", (x + s * 0.585, yy, (z - 0.032) / 2), (0.052, 0.052, z - 0.032), m["dz_woodz"], e, 0.006)
        bx("dz_dkf", (x, y - 0.262, z - 0.086), (1.12, 0.022, 0.108), m["dz_wood"], e, 0.003), bx("dz_dkb", (x, y + 0.262, z - 0.086), (1.12, 0.022, 0.108), m["dz_wood"], e, 0.003)
        for s in (-1, 1):
            bx("dz_dks", (x + s * 0.560, y, z - 0.086), (0.022, 0.50, 0.108), m["dz_wood"], e, 0.003)
            bx("dz_drw", (x + s * 0.275, y - 0.276, z - 0.086), (0.50, 0.014, 0.090), m["dz_wood"], e, 0.004)
            SA.BY_ball("dz_dkn", 0.012, m["dz_brass"], e, 18, 12).location = (x + s * 0.275, y - 0.293, z - 0.086)
        r_, x_ = random.Random(3), x + 0.30                     # books at the right end
        for i in range(6):
            a, b = r_.uniform(0.022, 0.044), r_.uniform(0.17, 0.235)
            bx("dz_bk", (x_ + a / 2, y + 0.17, z + b / 2), (a - 0.002, 0.15, b), m[f"dz_bk{i % 5}"], e, 0.002)
            x_ += a
        lathe("dz_jar", [(0.0001, 0.0), (0.034, 0.0), (0.036, 0.004), (0.036, 0.092), (0.033, 0.092), (0.033, 0.008), (0.0001, 0.008)], m["dz_bk1"], e, (x + 0.52, y + 0.02, z), 40, False)
        for i in range(4):
            a = 1.6 * i + 0.4
            D.tube("dz_pen", [V3((x + 0.52 + 0.012 * C(a), y + 0.02 + 0.012 * S(a), z + 0.012)), V3((x + 0.52 + 0.030 * C(a), y + 0.02 + 0.030 * S(a), z + 0.165 + 0.008 * i))], 0.0036, m[("dz_bk0", "dz_wood", "dz_bk1", "dz_ink")[i]], e)
        # a lamp
        lx, ly = x - 0.47, y + 0.13
        lathe("dz_lf", [(0.0001, 0.018), (0.040, 0.016), (0.066, 0.008), (0.068, 0.0), (0.0001, 0.0)], m["dz_brass"], e, (lx, ly, z), 50, False), D.tube("dz_lp", [V3((lx, ly, z + 0.01)), V3((lx, ly, z + 0.27))], 0.0065, m["dz_brass"], e)
        self.shade = lathe("dz_ls", [(0.112, 0.235), (0.058, 0.375)], m["dz_shade"], e, (lx, ly, z), 60, False)
        self.shade.visible_shadow = False
        self.lp = BZ.lamp("dz_ll", "POINT", (1.0, 0.66, 0.34), 0, 0.045)
        self.lp.location = (lx, ly, z + 0.30)
        # a shelf, a calendar, a rug
        bx("dz_sh", (X1 - 0.12, 0.62, 1.52), (0.22, 0.90, 0.026), m["dz_wood"], e, 0.004)
        r_, y_ = random.Random(6), 0.24
        while y_ < 0.80:
            a, b = r_.uniform(0.018, 0.042), r_.uniform(0.15, 0.23)
            bx("dz_bk", (X1 - 0.11, y_ + a / 2, 1.533 + b / 2), (0.15, a - 0.002, b), m[f"dz_bk{r_.randrange(5)}"], e, 0.002)
            y_ += a
        ball_(m, e, 0.040).location = (X1 - 0.12, 0.94, 1.573)
        o = lathe("dz_rg", [(0.0001, 0.010), (0.70, 0.010), (0.76, 0.007), (0.78, 0.0)], m["dz_rug"], e, (0.62, 0.30, 0.0), 90)
        o.location = (-0.10, -0.55, 0.002)
        self.cal = []
        for k in ("march", "october"):                          # on the wall beside the window
            p = H.empty("dz_ca", e)
            cx, cz, w, h = 1.31, 1.62, 0.135, 0.174
            _uv("dz_cal", [(cx - w, Y1 - 0.010, cz - h), (cx + w, Y1 - 0.010, cz - h), (cx + w, Y1 - 0.007, cz + h), (cx - w, Y1 - 0.007, cz + h)], m["dz_" + k], p)
            SA.BY_ball("dz_nail", 0.007, m["dz_brass"], p, 14, 10).location = (cx, Y1 - 0.012, cz + h - 0.012)
            self.cal.append(p)
        # the notes under my bed
        self.nt = []
        r_ = random.Random(21)
        for i in range(34):
            s, g = _crumple(40 + i % 9)
            s.data.vertices.foreach_set("co", g.astype(np.float32).ravel()), s.data.update()
            s.data.materials.clear(), s.data.materials.append(m["dz_paper"])
            s.data.polygons.foreach_set("use_smooth", np.zeros(len(s.data.polygons), bool))
            s.name, s.parent = "dz_crn", e
            a, b = r_.random(), r_.random()
            s.location, s.rotation_euler = (BEDX - 0.36 + 0.78 * a, 0.02 + 1.30 * b, 0.030 + 0.052 * (i % 5 == 4)), (r_.uniform(0, 6), r_.uniform(0, 6), r_.uniform(0, 6))
            self.nt.append(s)
        self.nt.sort(key=lambda s: -s.location.x if s.location.z < 0.05 else 9)
        self.open = []
        for x, y, a, sd in ((BEDX + 0.22, 0.30, -0.70, 3), (BEDX + 0.02, 0.62, -0.52, 5)):         # two that have come open again
            o = AK_sheet_note("dz_open", m, sd)
            o.parent = e
            o.matrix_local = tr((x, y, 0.012)) @ rot(a, 4, "Z")
            self.open.append(o)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.on = None
        self.set(False)

    def set(self, on=True, t=0.0, wet=1.0, lamp=0.0, month=0, notes=34, opened=2, bed=None):
        if on != self.on:
            self.e.location = (0, 0, 0) if on else (0, 0, -600)
            self.on = on
        self.pane.set(t, wet if on else 0.0)
        self.lp.data.energy = 7.0 * lamp if on else 0
        self.m["_shade"].default_value = 0.9 * lamp
        if on:
            for i, p in enumerate(self.cal):
                p.location.z = 0 if i == month else -50
            for i, s in enumerate(self.nt):
                s.hide_render = i >= notes
            for i, s in enumerate(self.open):
                s.hide_render = i >= opened


def AK_sheet_note(name, m, seed, w=0.090, h=0.112, k=0.010, key="dz_note"):
    """A note on the floor that has been a ball once: creased all over."""
    n = 26
    g = np.random.default_rng(seed)
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
    z = np.zeros_like(u)
    for _ in range(9):
        a, d = g.uniform(0, PI), g.uniform(-0.8, 0.8)
        z += g.uniform(0.3, 1.0) * np.abs(u * C(a) + v * S(a) - d)
    z = (z - z.min()) / (z.max() - z.min())
    z = k * (0.10 + 1.0 * z) + 0.6 * k * np.clip(u * u + v * v - 1.0, 0, 1)
    return BL.sheet(name, np.stack([u * w, v * h, z], 2), np.stack([(u + 1) / 2, (v + 1) / 2], 2), m[key], None)


def ball_(m, par, r=0.037):
    """A baseball."""
    e = H.empty("dz_bl", par)
    SA.BY_ball("dz_ball", r, m["dz_ball"], e, 30, 20)
    P = []
    for i in range(97):
        a = 2 * PI * i / 96
        p = V3((C(a) + 0.42 * C(3 * a) * 0 + 0.0, S(a) * 0.55 + 0.0, 0.62 * S(2 * a)))
        p = V3((0.40 * C(a) * 1.0 + 0.60 * C(a) * abs(C(a)), S(a), 0.75 * S(2 * a)))
        P.append(p.normalized() * (r + 0.0002))
    E.tubes("dz_sm", [[tuple(p) for p in P]], 0.0011, m["dz_seam"], e, 6)
    return e


class Note:
    """The note. set(M: its middle, x to the right, z up, it looks to -Y; bend)."""
    W, H = 0.090, 0.1116

    def __init__(self, m, key="dz_note", w=None, name="dz_nt"):
        self.w = w or self.W
        self.h = self.w * 1.24
        self.u, self.v = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(-1, 1, 17))
        self.o = BL.sheet(name, self._p(0.0), np.stack([(self.u + 1) / 2, (self.v + 1) / 2], 2), m[key], None)
        self.back = BL.sheet(name + "b", self._p(0.0, 0.0010), np.stack([(self.u + 1) / 2, (self.v + 1) / 2], 2), m["dz_paper"], None)
        self.last = 0.0
        self.set()

    def _p(self, b, dy=0.0):
        return np.stack([self.u * self.w, dy - 0.010 * np.abs(self.v) * (1 if b == 0 else 1) + b * self.u ** 2, self.v * self.h], 2)

    def set(self, M=None, bend=0.0):
        for o, d in ((self.o, 0.0), (self.back, 0.0010)):
            o.matrix_world = M if M is not None else FAR
            if M is not None and bend != self.last:
                o.data.vertices.foreach_set("co", self._p(bend, d).reshape(-1, 3).astype(np.float32).ravel()), o.data.update()
        if M is not None:
            self.last = bend


# ---------------------------------------------------------------- pennies
def cent(m, r=0.0095, name="dz_c"):
    """A penny with a rim, as a mesh."""
    o = lathe(name, [(0.0001, 0.00058), (0.0082, 0.00058), (0.0086, 0.00078), (0.0093, 0.00078), (0.0095, 0.00055), (0.0095, -0.00055), (0.0093, -0.00078), (0.0086, -0.00078), (0.0082, -0.00058), (0.0001, -0.00058)], m["dz_cent"], None, (0, 0, 0), 26, False)
    o.data.transform(Matrix.Scale(r / 0.0095, 4))
    o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
    me = o.data
    bpy.data.objects.remove(o)
    return me


class Pennies:
    """My room fills with them. set(z: how high they stand (None: not at all), t, fall 0..1). hole=(x, y, r): somebody stands in there."""

    def __init__(self, m, n=5200, f=420):
        g = np.random.default_rng(5)
        self.e = H.empty("dz_pn")
        self.high = lambda x, y: 0.10 * np.exp(-((np.asarray(x) - 0.1) ** 2 + (np.asarray(y) + 0.2) ** 2) / 0.9) + 0.030 * np.sin(3.1 * np.asarray(x) + 1.0) * np.cos(2.7 * np.asarray(y))    # noqa: E731
        N = 90
        u, v = np.meshgrid(np.linspace(X0 + 0.01, X1 - 0.01, N), np.linspace(Y0 + 0.01, Y1 - 0.02, N))
        i = np.arange(N * N).reshape(N, N)
        GT._grid("dz_pns", np.stack([u, v, self.high(u, v) - 0.006], 2).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["dz_heap"], None, self.e)
        me = cent(m, 0.0150)
        self.sw = RI.Swarm("dz_pnc", me, n, self.e)
        x, y = g.uniform(X0 + 0.02, X1 - 0.02, n), g.uniform(Y0 + 0.02, Y1 - 0.03, n)
        L = []
        for a, b, c, d, w in zip(x, y, g.uniform(0, 6.28, n), g.normal(0, 0.30, n), g.normal(0, 0.30, n)):
            L.append(tr((a, b, float(self.high(a, b)) + 0.002 + 0.006 * abs(d))) @ rot(d, 4, "X") @ rot(w, 4, "Y") @ rot(c, 4, "Z"))
        self.sw.set(L)
        self.f = RI.Swarm("dz_pnf", me, f)
        self.fx, self.fy, self.fp, self.fv, self.fa = g.normal(0.25, 0.42, f), g.normal(0.45, 0.42, f), g.random(f), g.uniform(0.9, 1.1, f), g.uniform(-9, 9, (f, 3))
        self.one = MC.put("dz_one", cent(m, 0.0120), None, None)
        self.set()

    def set(self, z=None, t=0.0, fall=0.0, one=None):
        self.e.location = (0, 0, z if z is not None else -700)
        self.one.matrix_world = one if one is not None else FAR
        if fall <= 0:
            self.f.set()
            return
        L = []
        z = z or 0.0
        for i in range(int(self.f.n * min(1, fall))):
            q = (self.fp[i] + 1.35 * self.fv[i] * t) % 1.0
            zz = HH - (HH - z) * (0.35 * q + 0.65 * q * q)
            L.append(tr((float(np.clip(self.fx[i], X0 + 0.05, X1 - 0.05)), float(np.clip(self.fy[i], Y0 + 0.1, Y1 - 0.12)), zz)) @ rot(self.fa[i][0] * t, 4, "X") @ rot(self.fa[i][1] * t, 4, "Y"))
        self.f.set(L)


# ---------------------------------------------------------------- the street
def house_(m, par, at, turn, wall, roof, w=7.0, d=6.2, h=5.3, ridge=7.6, porch=True, seed=1, gap=None):
    """A house of two floors with its gable to the sides; it looks to -Y. gap=(x0, x1, z0, z1): that window stands open and dark. Returns its empty."""
    e = H.empty("dz_hs", par)
    e.matrix_local = tr(at) @ rot(turn, 4, "Z")
    M = m[wall]
    wins = [(-2.1, 1.45, 1.0, 1.45), (2.1, 1.45, 1.0, 1.45), (-2.1, 4.05, 0.95, 1.30), (0.0, 4.05, 0.80, 1.30), (2.1, 4.05, 0.95, 1.30)]
    for y, s in ((-d / 2, -1), (d / 2, 1)):
        SN.wallx("dz_hw", -w / 2, w / 2, y, 0, h, M, e, [(x - a / 2, x + a / 2, z - b / 2, z + b / 2) for x, z, a, b in wins] if s < 0 else ())
    for s in (-1, 1):                                           # the gables
        V_ = [(s * w / 2, -d / 2, 0), (s * w / 2, d / 2, 0), (s * w / 2, d / 2, h), (s * w / 2, 0, ridge - 0.10), (s * w / 2, -d / 2, h)]
        E.solid("dz_hg", V_, [(0, 1, 2, 3, 4)], M, e, False)
        for y in (-1.35, 1.35):
            bx("dz_hf", (s * (w / 2 + 0.02), y, 4.05), (0.05, 1.05, 1.42), m["dz_trim"], e, 0.0), bx("dz_hp", (s * (w / 2 + 0.036), y, 4.05), (0.05, 0.86, 1.22), m["dz_pane"], e, 0.0)
        a = math.atan2(ridge - h, d / 2)
        L = math.hypot(d / 2, ridge - h) + 0.45
        o = bx("dz_rf", (0, 0, 0), (w + 0.7, L, 0.12), m[roof], e, 0.0)
        c = V3((0, s * (d / 2 + 0.36) / 2, (ridge + h - 0.27) / 2 + 0.05))
        o.matrix_local = tr(c) @ rot(-s * a, 4, "X")
        bx("dz_cn", (s * (w / 2 + 0.0), 0, 0), (0.0, 0.0, 0.0), m["dz_trim"], e, 0.0) if False else None
    for i, (x, z, a, b) in enumerate(wins):
        k = 0.09
        for xx in (x - a / 2 - k / 2, x + a / 2 + k / 2):
            bx("dz_hf", (xx, -d / 2 - 0.02, z), (k, 0.07, b + 2 * k), m["dz_trim"], e, 0.0)
        for zz in (z - b / 2 - k / 2, z + b / 2 + k / 2):
            bx("dz_hf", (x, -d / 2 - 0.021, zz), (a, 0.07, k), m["dz_trim"], e, 0.0)
        if i != gap:
            bx("dz_hp", (x, -d / 2 + 0.05, z), (a, 0.02, b), m["dz_lit" if (i * 7 + seed) % 5 == 0 else "dz_pane"], e, 0.0)
            bx("dz_hm", (x, -d / 2 + 0.025, z), (0.045, 0.03, b), m["dz_trim"], e, 0.0), bx("dz_hm", (x, -d / 2 + 0.024, z), (a, 0.03, 0.045), m["dz_trim"], e, 0.0)
        else:
            bx("dz_hv", (x, -d / 2 + 1.1, z), (a + 0.6, 0.02, b + 0.6), m["dz_ink"], e, 0.0)
    # door, steps, porch
    bx("dz_hd", (0, -d / 2 - 0.02, 1.12), (0.98, 0.07, 2.08), m["dz_door"], e, 0.0), SA.BY_ball("dz_hk", 0.035, m["dz_brass"], e, 16, 12).__setattr__("location", (0.36, -d / 2 - 0.085, 1.10))
    for s in (-1, 1):
        bx("dz_hf", (s * 0.555, -d / 2 - 0.022, 1.13), (0.12, 0.09, 2.26), m["dz_trim"], e, 0.0)
    bx("dz_hf", (0, -d / 2 - 0.023, 2.24), (1.23, 0.09, 0.14), m["dz_trim"], e, 0.0)
    for i in range(2):
        bx("dz_st", (0, -d / 2 - 0.45 + 0.17 * i, 0.055 + 0.09 * i), (1.7, 0.9 - 0.34 * i, 0.09), m["dz_walk"], e, 0.0)
    if porch:
        bx("dz_pr", (0, -d / 2 - 0.55, 2.56), (2.3, 1.25, 0.10), m[roof], e, 0.0)
        for s in (-1, 1):
            bx("dz_pp", (s * 1.0, -d / 2 - 1.05, 1.27), (0.11, 0.11, 2.50), m["dz_trim"], e, 0.0)
    cx = 1.9 if seed % 2 else -1.9
    bx("dz_ch", (cx, 0.0, ridge + 0.25), (0.72, 0.56, 1.9), m["dz_brick"], e, 0.0), bx("dz_ch2", (cx, 0.0, ridge + 1.22), (0.86, 0.70, 0.12), m["dz_walk"], e, 0.0)
    return e


class Street:
    """put(M): the whole street stands in M (None: at its own place, x = 60). state "wet", "dry", "sea"; mine=False: my own house is left out. heap 0..1: pennies"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("dz_street")
        self.gr = [SN.flat_("dz_gd", -60, 60, -70, 40, 0.0, m["dz_grass"], e)]
        self.rd = [bx("dz_rd", (0, -9.5, -0.035), (120, 5.4, 0.10), m["dz_tar"], e, 0.0)]
        for y in (-6.05, -12.95):
            bx("dz_wk", (0, y, -0.02), (120, 1.2, 0.13), m["dz_walk"], e, 0.0)
        bx("dz_pa", (0, -4.4, -0.03), (1.3, 2.4, 0.09), m["dz_walk"], e, 0.0)
        self.mine = house_(m, e, (0, 0, 0), 0, "dz_h0", "dz_roof", seed=1, gap=4)
        self.hs = [self.mine]
        for i, (x, y, a, w, r, rg) in enumerate(((-11.5, 0.6, 0.0, 1, "dz_roof1", 7.5), (11.8, 0.3, 0.0, 2, "dz_roof", 7.9), (23.5, 0.8, 0.0, 3, "dz_roof1", 7.4), (-23, 0.4, 0.0, 3, "dz_roof", 7.7), (0.8, -19.6, PI, 3, "dz_roof", 7.8), (-11.0, -19.2, PI, 2, "dz_roof1", 7.4), (12.6, -19.4, PI, 1, "dz_roof1", 7.7), (-23, -19.6, PI, 0, "dz_roof", 7.5), (24.4, -19.2, PI, 0, "dz_roof", 7.9))):
            self.hs.append(house_(m, e, (x, y, 0), a, f"dz_h{w}", r, ridge=rg, porch=i % 2 == 0, seed=i + 2))
        r = random.Random(12)
        tm = dict(m, bark=m["dz_bark"], leafx=m["dz_tleaf"])
        full, bare = RA.oak(random.Random(4), tm, 7.4, 4.6, 15000), MC.bare_tree(dict(mbark=m["dz_bark"]), 7.0, 6)
        self.green, self.dead = [], []
        for x, y, k in ((-6.0, -4.6, 0.80), (6.4, -4.9, 0.72), (17.5, -4.4, 0.9), (-17.2, -4.4, 0.95), (-5.4, -14.8, 0.85), (6.9, -14.6, 0.8), (18.4, -14.8, 0.95), (-17, -14.8, 0.9), (-8, 11, 1.3), (6, 13, 1.4), (16, 11, 1.2), (-18, 12, 1.3), (-8, -31, 1.4), (5, -33, 1.5), (15, -31, 1.3), (-20, -32, 1.4)):
            M = tr((x, y, 0)) @ rot(r.uniform(0, 6), 4, "Z") @ Matrix.Scale(k, 4)
            self.green.append(MC.put("dz_tr", full, M, e)), self.dead.append(MC.put("dz_trd", bare, M, e))
        self.close = [(a, b) for a, b in zip(self.green, self.dead) if -6 < a.matrix_local.translation.y < 20]    # they would stand in my room
        # hills far away
        for y, s in ((60, 1), (-95, 2)):
            u = np.linspace(-150, 150, 80)
            zz = 9 + 5 * np.sin(0.034 * u + s) + 2.2 * np.sin(0.11 * u + 3 * s)
            V_ = [(x, y, -3.0) for x in u] + [(x, y, z) for x, z in zip(u, zz)]
            o = GT._grid("dz_hl", V_, [(i, i + 1, i + 81, i + 80) for i in range(79)], m["dz_far"], None, e)
            o.visible_shadow = False
        # puddles
        self.pu = []
        g = np.random.default_rng(2)
        self.pp = ((1.9, -8.3, 1.5, 0.62), (-2.6, -10.3, 1.9, 0.70), (0.4, -4.6, 0.62, 0.42), (4.9, -10.1, 1.3, 0.55), (-5.8, -8.5, 1.1, 0.5), (-1.9, -3.9, 0.8, 0.5), (8.6, -8.9, 1.4, 0.6))
        for x, y, a, b in self.pp:
            k = 1 + 0.16 * np.sin(3 * np.linspace(0, 2 * PI, 60, endpoint=False) + g.uniform(0, 6)) + 0.08 * np.sin(7 * np.linspace(0, 2 * PI, 60, endpoint=False) + g.uniform(0, 6))
            V_ = [(x, y, 0.0)] + [(x + a * q * C(w), y + b * q * S(w), 0.0) for q, w in zip(k, np.linspace(0, 2 * PI, 60, endpoint=False))]
            o = E.solid("dz_pu", V_, [(0, i + 1, (i + 1) % 60 + 1) for i in range(60)], m["dz_pud"], e, False)
            o.location.z = 0.0215 if -12.2 < y < -6.8 else 0.0475 if abs(x) < 0.7 else 0.008
            o.visible_shadow = False
            self.pu.append(o)
        # the sea at last
        self.sea = SN.flat_("dz_se", -160, 160, -130, 110, 0.0, m["dz_sea"], e)
        # a bird bath in our garden
        self.bb = lathe("dz_bb", MU.MI.round6([(0.0001, 0.0), (0.20, 0.0), (0.21, 0.03), (0.13, 0.07), (0.075, 0.14), (0.065, 0.45), (0.085, 0.60), (0.20, 0.655), (0.335, 0.72), (0.345, 0.745), (0.325, 0.748), (0.20, 0.690), (0.0001, 0.672)], 3), m["dz_stone"], H.empty("dz_bbe", e, (-3.0, -4.7, 0)), (0, 0, 0), 70, False)
        # buckets, put out in case
        self.bk = []
        me = lathe("dz_bu", [(0.0001, 0.004), (0.105, 0.004), (0.110, 0.0), (0.145, 0.27), (0.149, 0.272), (0.145, 0.274), (0.140, 0.268), (0.107, 0.012), (0.0001, 0.012)], m["dz_tin"], None, (0, 0, 0), 40, False)
        for i in range(30):
            x, y = -7.5 + 0.98 * (i % 15) + 0.25 * S(5 * i), (-5.5, -7.5)[i // 15] - 0.12 * C(3 * i)
            o = me if i == 0 else bpy.data.objects.new("dz_bu", me.data)
            if i:
                bpy.context.scene.collection.objects.link(o)
            o.parent, o.location = e, (x, y, 0.03 if i < 15 else 0.015)
            self.bk.append(o)
        # a million dollars
        h = self.hp = H.empty("dz_heapq", e)
        N = 130

        def f(x, y):
            a = 3.55 * np.exp(-(((x - 2.0) / 2.5) ** 2 + ((y + 4.6) / 2.1) ** 2) ** 0.82)
            b = 2.10 * np.exp(-(((x + 1.6) / 2.1) ** 2 + ((y + 4.9) / 1.7) ** 2) ** 0.85)
            c = 0.42 * np.exp(-(((x - 0.6) / 4.4) ** 2 + ((y + 6.4) / 2.4) ** 2) ** 1.4)
            k = np.maximum(np.maximum(a, b), c) + 0.5 * np.minimum(a, b) - 0.12
            return k + 0.05 * np.sin(2.1 * x + y) * np.cos(1.7 * y)
        self.pile = f
        u, v = np.meshgrid(np.linspace(-6.0, 8.0, N), np.linspace(-9.6, -3.06, N))
        i = np.arange(N * N).reshape(N, N)
        self.pl = GT._grid("dz_pile", np.stack([u, v, f(u, v)], 2).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["dz_heap"], None, h)
        me2 = cent(m, 0.030)
        L = []
        while len(L) < 9000:
            x, y = g.uniform(-5.4, 7.6), g.uniform(-9.4, -3.1)
            z = float(f(np.float64(x), np.float64(y)))
            if z > -0.02:
                L.append(tr((x, y, max(0.02, z) + 0.012)) @ rot(g.normal(0, 0.5), 4, "X") @ rot(g.normal(0, 0.5), 4, "Y"))
        self.hc = RI.Swarm("dz_hc", me2, len(L), h)
        self.hc.set(L)
        self.pr = RI.Swarm("dz_pour", me2, 520, h)
        self.pq = g.random((520, 4))
        self.on = self.state = self.at = None
        self.put(None, "wet", on=False)

    def put(self, M=None, state="wet", on=True, mine=True, heap=False, t=0.0, sea=SEA, buckets=False, puddle=1.0):
        key = (on, state, mine, heap, buckets)
        self.e.matrix_world = (M if M is not None else tr((SX, 0, 0))) if on else tr((0, 0, -800))
        self.sea.location.z = sea if state == "sea" else -40
        self.m["_seaw"].default_value, self.m["_pudw"].default_value = 0.35 * t, 0.5 * t
        if heap and on:
            L = []
            for a, b, c, d in self.pq:                          # out of my window and down
                q = (a + 0.95 * t) % 1.0
                y = -3.0 - 0.15 - 1.35 * q - 0.35 * b
                x = 2.1 + 0.62 * (c - 0.5) * (1 + 0.8 * q)
                L.append(tr((x, y, max(float(self.pile(np.float64(x), np.float64(y))) + 0.02, 3.75 + 0.30 * d * (1 - q) - 3.2 * q * q))) @ rot(9 * a + 11 * t, 4, "X") @ rot(5 * b + 7 * t, 4, "Y"))
            self.pr.set(L)
        if key == self.state:
            return
        self.state = key
        dry = state == "dry"
        self.gr[0].data.materials[0], self.rd[0].data.materials[0] = self.m["dz_dust" if dry else "dz_grass"], self.m["dz_tard" if dry else "dz_tar"]
        show(self.green, state == "wet"), show(self.dead, dry)
        if not mine:
            for q in self.close:
                show(q, False)
        for o in self.pu:
            o.scale = (1, 1, 1) if state == "wet" else (0, 0, 0)
        self.mine.location.z = 0 if mine else -60
        self.hp.location.z = 0 if heap else -60
        if not heap:
            self.pr.set()
        for o in self.bk:
            o.scale = (1, 1, 1) if buckets else (0, 0, 0)


VIEW = tr((CX, 1.9 - 3.1, -2.95)) @ rot(PI, 4, "Z") @ tr((-2.1, 0, 0))    # the street as I see it from my window upstairs


# ---------------------------------------------------------------- the field
class Field:
    """Home plate at (160, 0); the pitcher stands towards +Y. set(on)"""

    def __init__(self, m):
        e = self.e = H.empty("dz_field", None, (FX, 0, 0))
        N = 200
        u, v = np.meshgrid(np.linspace(-1, 1, N), np.linspace(0, 1, N))
        x, y = 34 * u * (0.25 + 0.75 * np.abs(u)), -9 + 60 * v ** 1.4
        SN.flat_("dz_ft", -70, 70, -12, 90, 0.0, m["dz_turf"], e)
        R = lambda name, P, z, mat: E.solid(name, [(a, b, z) for a, b in P], [tuple(range(len(P)))], mat, e, False)    # noqa: E731
        k = np.linspace(0, 2 * PI, 60, endpoint=False)
        R("dz_f1", [(3.6 * C(a), 0.3 + 3.4 * S(a)) for a in k], 0.006, m["dz_clay"])
        q = 13.0
        R("dz_f2", [(0.9 * s, 1.2) if i == 0 else p for i, p in enumerate([(0, 0)])] if False else [(1.6, 1.2), (q + 1.6, q - 0.3), (q - 0.6, q + 2.0), (-0.7, 2.2)], 0.007, m["dz_clay"]) if False else None
        for s in (1, -1):
            a, b = V3((s * 1.2, 1.2, 0)), V3((s * q, q, 0))
            d = (b - a).normalized() * 0.0
            w = V3((s * 0.62, -0.62, 0))
            R("dz_f3", [tuple((a + w))[:2], tuple((b + w))[:2], tuple((b - w))[:2], tuple((a - w))[:2]][::s], 0.008, m["dz_clay"])
            w = V3((0.045, -0.045 * s, 0))
            a, b = V3((s * 0.45, 0.45, 0)), V3((s * 34, 34, 0))
            R("dz_f4", [(a.x + 0.05, a.y), (b.x + 0.05, b.y), (b.x - 0.05, b.y), (a.x - 0.05, a.y)][::1 if s > 0 else -1], 0.011, m["dz_chalk"])
        R("dz_f5", [(1.5 * C(a), 13.0 + 1.5 * S(a)) for a in k], 0.009, m["dz_clay"])
        R("dz_pl", [(0, -0.22), (0.22, 0.0), (0.22, 0.24), (-0.22, 0.24), (-0.22, 0.0)], 0.016, m["dz_chalk"])
        for x, y in ((q, q), (-q, q), (0, 2 * q)):
            bx("dz_ba", (x, y, 0.04), (0.38, 0.38, 0.08), m["dz_chalk"], e, 0.02)
        # the scoreboard, a fence, trees
        bx("dz_sb", (0, 30.0, 4.0), (8.4, 0.24, 4.3), m["dz_post"], e, 0.0)
        _uv("dz_sc", [(-4.0, 29.86, 2.0), (4.0, 29.86, 2.0), (4.0, 29.86, 6.0), (-4.0, 29.86, 6.0)], m["dz_score"], e)
        for x in (-3.2, 3.2):
            bx("dz_sp", (x, 30.1, 1.2), (0.24, 0.24, 2.4), m["dz_post"], e, 0.0)
        for i in range(36):
            bx("dz_fp", (-35 + 2 * i, 33.0, 0.9), (0.09, 0.09, 1.8), m["dz_post"], e, 0.0)
        for z in (0.5, 1.1, 1.7):
            bx("dz_fr", (0, 33.0, z), (72, 0.05, 0.10), m["dz_post"], e, 0.0)
        r = random.Random(5)
        full = RA.oak(random.Random(9), dict(m, bark=m["dz_bark"], leafx=m["dz_tleaf"]), 7.8, 5.2, 15000)
        for i in range(20):
            MC.put("dz_ftr", full, tr((-42 + 4.4 * i + r.uniform(-1, 1), 40 + r.uniform(-3, 5), 0)) @ rot(r.uniform(0, 6), 4, "Z") @ Matrix.Scale(r.uniform(0.9, 1.35), 4), e)
        # what is left of the rain
        for x, y, a, b in ((-2.6, 1.4, 0.8, 0.30), (2.9, 3.2, 1.0, 0.34), (-1.2, 6.8, 1.3, 0.40), (3.8, -0.6, 0.7, 0.28)):
            R("dz_fpu", [(x + a * (1 + 0.15 * S(3 * w)) * C(w), y + b * (1 + 0.15 * S(3 * w)) * S(w)) for w in k], 0.013, m["dz_pud"]).visible_shadow = False
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True):
        self.e.location = (FX, 0, 0) if on else (FX, 0, -900)


# ---------------------------------------------------------------- the lake
def boat_(m, name="dz_bt"):
    """A rowing boat, 2.7 m long, along Y, its keel at z = 0."""
    e = H.empty(name)
    n, k = 25, 22

    def hull(d):
        R_ = []
        for i in range(n):
            q = i / (n - 1)
            y = -1.35 + 2.7 * q
            w = 0.55 * max(0.02, (1 - abs(2 * q - 1.04) ** 2.6)) ** 0.75 if q < 0.96 else 0.44 * (1 - q) / 0.04 * 0 + 0.44
            w = 0.56 * (S(PI * min(1, 0.06 + 0.70 * q)) ** 0.8)
            z1 = 0.44 + 0.16 * (1 - q) ** 2.2 + 0.05 * q ** 3
            z0 = 0.13 * (1 - q) ** 3
            R_.append([((w - d) * S(a) * (1 if abs(a) < 1.2 else 1), y, z0 + d + (z1 - z0 - d) * (1 - C(a)) ** 0.75 / (1 - C(1.45)) ** 0.75) for a in np.linspace(-1.45, 1.45, k)])
        return R_
    D.loft(name + "h", hull(0.0), m["dz_boat"], e, cap=False, closed=False), D.loft(name + "i", hull(0.022), m["dz_boati"], e, cap=False, closed=False)
    h = hull(0.010)
    for j in (0, k - 1):
        D.tube(name + "g", [V3(r[j]) for r in h[::3]], 0.022, m["dz_boati"], e)
    r = h[-1]                                                   # the board at the back
    E.solid(name + "t", [tuple(p) for p in r], [tuple(range(k))], m["dz_boat"], e, False)
    for y, w in ((-0.35, 0.93), (0.45, 1.02)):
        bx(name + "s", (0, y, 0.30), (w, 0.22, 0.026), m["dz_boati"], e, 0.004)
    D.tube(name + "o", [V3((0.20, -0.95, 0.40)), V3((0.26, 1.05, 0.36))], 0.018, m["dz_boati"], e)
    bx(name + "ob", (0.274, 1.32, 0.352), (0.15, 0.52, 0.018), m["dz_boati"], e, 0.006)
    e.matrix_world = FAR
    return e


class Lake:
    """The jetty comes from the shore at -Y and ends at (260, 0); under it the bottom of the lake, 1.9 m further down. set(on)"""
    Z = 1.90

    def __init__(self, m):
        e = self.e = H.empty("dz_lake", None, (LX, 0, 0))
        N = 190
        u, v = np.meshgrid(np.linspace(-1, 1, N), np.linspace(0, 1, N))
        x, y = 70 * u * (0.15 + 0.85 * u * u), -16 + 100 * v ** 1.7
        r = np.hypot(x * 0.55, y - 34)
        z = np.maximum(0, (r - 30) * 0.10) ** 1.2 + 0.08 * np.sin(0.5 * x) * np.cos(0.4 * y)
        z = np.where(y < -5.5, np.maximum(z, self.Z * sm_((-5.5 - y) / 3.2)), z)
        i = np.arange(N * N).reshape(N, N)
        self.gr = GT._grid("dz_lb", np.stack([x, y, z], 2).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["dz_mud"], None, e)
        for k in range(27):
            bx("dz_jp", (0.012 * S(5 * k), -8.6 + 0.325 * k, self.Z), (1.42 + 0.03 * S(9 * k), 0.285, 0.045), m["dz_plank"], e, 0.006).rotation_euler.z = 0.012 * S(7 * k)
        for s in (-1, 1):
            bx("dz_jb", (s * 0.56, -4.35, self.Z - 0.095), (0.09, 8.8, 0.13), m["dz_plank"], e, 0.0)
            for y_ in (-6.4, -4.2, -2.1, -0.12):
                lathe("dz_jl", [(0.0001, self.Z + 0.46), (0.070, self.Z + 0.45), (0.078, self.Z + 0.40), (0.082, 0.9), (0.092, -0.3)], m["dz_post"], e, (s * 0.72, y_, 0), 26, False)
        # how high it stood
        for s in (-1, 1):
            for y_ in (-4.2, -2.1, -0.12):
                lathe("dz_jw", [(0.0838, self.Z - 0.62), (0.0855, self.Z - 0.60), (0.0855, self.Z - 0.52), (0.0835, self.Z - 0.50)], m["dz_chalk"], e, (s * 0.72, y_, 0), 26, False)
        p = H.empty("dz_ns", e, (0.72, -0.12, self.Z + 0.86))
        bx("dz_nd", (0, -0.098, 0), (0.78, 0.026, 0.45), m["dz_post"], p, 0.006), bx("dz_np", (0, -0.075, -0.15), (0.06, 0.03, 0.80), m["dz_post"], p, 0.0)
        for s in (1, -1):
            _uv("dz_nb", [(-0.375 * s, -0.098 - 0.0145 * s, -0.21), (0.375 * s, -0.098 - 0.0145 * s, -0.21), (0.375 * s, -0.098 - 0.0145 * s, 0.21), (-0.375 * s, -0.098 - 0.0145 * s, 0.21)], m["dz_nodive"], p)
        p.rotation_euler.z = 0.12
        b = self.bt = boat_(m, "dz_lbt")
        b.parent = e
        b.matrix_world = Matrix.Identity(4)
        b.matrix_local = tr((-1.95, 1.25, 0.10)) @ rot(0.55, 4, "Z") @ rot(0.42, 4, "Y")
        P = [V3((-0.70, -0.12, self.Z + 0.30)), V3((-0.83, 0.05, 1.45)), V3((-0.92, 0.10, 0.55)), V3((-1.12, 0.05, 0.10)), V3((-1.38, 0.08, 0.45))]
        D.tube("dz_rp", D.bez(P, 40), 0.011, m["dz_boati"], e)
        # shore: dead trees, hills
        q, bare = random.Random(8), MC.bare_tree(dict(mbark=m["dz_bark"]), 6.0, 3)
        for k in range(16):
            a = -0.35 + 0.24 * k + q.uniform(-0.05, 0.05)
            x_, y_ = 46 * C(a) * 1.35, 34 + 40 * S(a)
            if y_ > 2:
                MC.put("dz_ltr", bare, tr((x_, y_, 1.4)) @ rot(q.uniform(0, 6), 4, "Z") @ Matrix.Scale(q.uniform(0.9, 1.5), 4), e)
        w = np.linspace(-150, 150, 90)
        zz = 11 + 6 * np.sin(0.03 * w + 1) + 2.5 * np.sin(0.09 * w)
        o = GT._grid("dz_lh", [(a, 92, -2) for a in w] + [(a, 92, b_) for a, b_ in zip(w, zz)], [(i_, i_ + 1, i_ + 91, i_ + 90) for i_ in range(89)], m["dz_far"], None, e)
        o.visible_shadow = False
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.set(False)

    def set(self, on=True):
        self.e.location = (LX, 0, 0) if on else (LX, 0, -900)


def sm_(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- things
class Flood:
    """Water in my room. set(z or None): how high it stands."""

    def __init__(self, m):
        u, v = np.meshgrid(np.linspace(X0 + 0.003, X1 - 0.003, 60), np.linspace(Y0 + 0.003, Y1 - 0.003, 60))
        i = np.arange(3600).reshape(60, 60)
        self.o = GT._grid("dz_flood", np.stack([u, v, 0.006 * np.sin(5 * u + 2 * v) * np.cos(4 * v)], 2).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["dz_sea"], None, None)
        self.set()

    def set(self, z=None):
        self.o.location.z = z if z is not None else -700


class Umbrella:
    """set(M): the hand holds it at the origin, +Z along the stick; 1.0 m wide."""

    def __init__(self, m, name="dz_ub"):
        e = self.root = H.empty(name)
        n = 8
        rows = []
        for q in np.linspace(0.02, 1, 14):
            r = []
            for i in range(96):
                a = 2 * PI * i / 96
                k = abs(S(a * n / 2))                           # between two ribs the silk is drawn in
                R_ = 0.52 * q * (1 - 0.055 * k * q)
                r.append((R_ * C(a), R_ * S(a), 0.80 - 0.25 * q ** 2.1 - 0.018 * k * q))
            rows.append(r)
        o = D.loft(name + "s", rows, m["dz_umb"], e, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.002
        E.tubes(name + "r", [[(0.52 * q * C(a), 0.52 * q * S(a), 0.794 - 0.25 * q ** 2.1) for q in np.linspace(0.03, 1.0, 9)] for a in [2 * PI * i / n for i in range(n)]], 0.0028, m["dz_umbd"], e, 6)
        E.tubes(name + "t", [[(0.012 * C(a), 0.012 * S(a), 0.50), (0.27 * C(a), 0.27 * S(a), 0.735)] for a in [2 * PI * i / n for i in range(n)]], 0.0022, m["dz_umbd"], e, 6)
        D.tube(name + "k", [V3((0, 0, -0.16)), V3((0, 0, 0.4)), V3((0, 0, 0.87))], 0.0085, m["dz_umbd"], e)
        lathe(name + "g", [(0.0001, -0.20), (0.012, -0.196), (0.015, -0.17), (0.0145, -0.05), (0.011, -0.035), (0.0001, -0.03)], m["dz_woodz"], e, (0, 0, 0), 24, False)
        self.set()

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


def glove_(m, name="dz_gl"):
    """A baseball glove; the wrist at the origin, fingers +Z, its pocket to -Y. For the left hand."""
    e = H.empty(name)
    F = ((-0.070, 0.030, 0.135, 0.021, -0.30), (-0.034, 0.075, 0.150, 0.022, -0.12), (0.006, 0.085, 0.152, 0.022, 0.02), (0.046, 0.072, 0.140, 0.022, 0.16))
    for i, (x, z, L, r, a) in enumerate(F):
        P = [V3((x + S(a) * L * q, -0.012 - 0.055 * q * q, z + C(a) * L * q)) for q in np.linspace(-0.3, 1, 9)]
        D.tube(f"{name}f{i}", P, r, m["dz_leath"], e)
        SA.BY_ball(f"{name}t{i}", r * 1.0, m["dz_leath"], e, 18, 14).location = P[-1]
    P = [V3((0.074, -0.010, 0.015)), V3((0.112, -0.040, 0.060)), V3((0.128, -0.066, 0.120)), V3((0.122, -0.080, 0.172))]
    D.tube(name + "th", D.bez(P, 16), 0.024, m["dz_leath"], e), SA.BY_ball(name + "tt", 0.024, m["dz_leath"], e, 18, 14).__setattr__("location", P[-1])
    rows = []                                                   # the palm: a pad with a hollow
    for q in np.linspace(-1, 1, 22):
        w = 0.092 * math.sqrt(max(0.0, 1 - abs(q) ** 3.2)) + 0.004
        rows.append([(0.010 + w * C(a), -0.010 + 0.030 * S(a) + (0.022 * (1 - (C(a)) ** 2) if S(a) < 0 else 0), 0.045 + 0.085 * q) for a in [2 * PI * i / 40 for i in range(40)]])
    D.loft(name + "p", rows, m["dz_leath"], e, cap=True)
    for i in range(5):                                          # the web between thumb and first finger
        z = 0.105 + 0.022 * i
        D.tube(name + "w", [V3((0.066 + 0.010 * i * 0.6, -0.040 - 0.006 * i, z)), V3((0.120, -0.072 - 0.003 * i, z + 0.004))], 0.0065, m["dz_leathd"], e)
    B.torus(name + "c", 0.050, 0.014, -0.040, m["dz_leathd"], e)
    e.matrix_world = FAR
    return e


def feather_(m, name="dz_fe"):
    e = H.empty(name)
    n = 40
    L, R_ = [], []
    for i in range(n):
        q = i / (n - 1)
        w = 0.017 * S(PI * min(1, q * 1.05) ** 0.7) ** 0.8 * (0.94 + 0.06 * S(40 * q))
        L.append((0.10 * q, 0.0, 0.012 * S(PI * q))), R_.append(w)
    V_ = [(x, s * w, z - 0.004 * abs(s)) for (x, y, z), w in zip(L, R_) for s in (-1, 0, 1)]
    E.solid(name + "v", V_, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n - 1) for j in range(2)], m["dz_feath"], e)
    D.tube(name + "q", [V3((-0.030, 0, -0.002)), V3((0.05, 0, 0.0115)), V3((0.095, 0, 0.003))], 0.0011, m["dz_chalk"], e)
    e.matrix_world = FAR
    return e


# ---------------------------------------------------------------- people
def kid_(m, name, k, skin, hair, style, curls=False, cap=True, puffs=False):
    """Somebody of our team: a cream shirt with rust-coloured sleeves, a cap."""
    p = SK._kid(m, name, k, skin, hair, style, "dz_uni", curls=curls, puffs=puffs, jean="dz_pant")
    VI._dress(p, m, "dz_uni", SK.JUMP, "dz_slvd", 0.0, 0.0, 1.02)
    for t_ in p.sl:
        t_.o.data.materials[0] = m["dz_slv"]
    lathe(name + "_nb", [(0.060, 1.296), (0.072, 1.300), (0.074, 1.314), (0.063, 1.322)], m["dz_slv"], p.g.root, (0, 0.002, 0), 48, False)
    for o in p.objs():
        if o.name.startswith(name + "_boot"):
            for j in range(len(o.data.materials)):
                o.data.materials[j] = m["dz_shoe"]
    if cap:
        q = p.capq = H.empty(name + "_cq", p.h.head, (0, 0.006, 0.052))
        q.rotation_euler.x = -0.06
        GN.ballcap(q, m, "dz_cap", "dz_capd", 1.10, name + "_cp", 1.10)
    GK.cuffs(p, m, "dz_slvd")
    SK.benchlegs(p, m, "dz_pant")
    return p


def me_(m):
    """Me on the day of the game."""
    p = kid_(m, "me115", 0.84, "2", "bz_hair2", "boy", True)
    HC.kneel(p, m, "dz_pant", "dz_shoe")
    return p


def pyj_(m):
    """Me in the morning and at night."""
    p = SK._kid(m, "mp115", 0.84, "2", "bz_hair2", "boy", "dz_pyj", curls=True, jean="dz_pyj")
    VI._dress(p, m, "dz_pyj", BC.PYJ, "dz_pyjd", 0.0, 0.0, 1.05)
    lathe("mp115_nb", [(0.060, 1.298), (0.070, 1.302), (0.072, 1.318), (0.062, 1.324)], m["dz_pyjd"], p.g.root, (0, 0.002, 0), 48, False)
    for i in range(4):
        SA.BY_ball("mp115_bt", 0.0085, m["dz_pyjd"], p.g.root, 16, 12).location = (0, -0.146 + 0.012 * (i == 0), 1.215 - 0.105 * i)
    for o in p.objs():                                          # slippers
        if o.name.startswith("mp115_boot"):
            for j in range(len(o.data.materials)):
                o.data.materials[j] = m["dz_pyjd"]
    GK.cuffs(p, m, "dz_pyjd")
    SK.benchlegs(p, m, "dz_pyj")
    return p


def pencil_(m, name="dz_pc"):
    """Its point at the origin, along +Z."""
    e = H.empty(name)
    lathe(name + "a", [(0.0001, 0.0), (0.0009, 0.004)], m["dz_ink"], e, (0, 0, 0), 12, False), lathe(name + "b", [(0.0009, 0.004), (0.0036, 0.019)], m["dz_boati"], e, (0, 0, 0), 14, False)
    lathe(name + "c", [(0.0036, 0.019), (0.0037, 0.150), (0.0001, 0.150)], m["dz_boat"], e, (0, 0, 0), 14, False)
    e.matrix_world = FAR
    return e


def team_(m):
    return [kid_(m, f"tm{i}", k, sk, h, st, cu) for i, (k, sk, h, st, cu) in enumerate(((0.80, "", "bz_hair", "boy", False), (0.86, "3", "bz_hair3", "girl", False), (0.78, "", "bz_hair2", "boy", False), (0.83, "2", "bz_hair2", "girl", False)))]


def mom_(m):
    p = TG._mama(dict(m, ti_sk=m["bz_sk2"], ti_hd=m["bz_hd2"], ti_nl=m["bz_nl2"], fu_jeand=m["dz_trou"]), "dz_mom", "bz_hair2")
    return p


def dad_(m):
    p = BA.man(m, "dad115", 1.02, (0.335, 0.190, 0.120), "dz_dad", "dz_trou", "bz_hair2", "deacon", (((0.052, -0.050, -0.055), (0.005, -0.002, 0.0), 0.034), ((-0.052, -0.050, -0.055), (-0.005, -0.002, 0.0), 0.034)), 24)
    BA.nohat(p), TG.manhair(p, m, "bz_hair2", 6, 1, 6500, 0.10)
    return p


def old_(m):
    p = BA.man(m, "old115", 0.97, (0.520, 0.330, 0.245), "dz_old", "dz_man", "bz_grey", "gramps", (((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020),), 8)
    BA.nohat(p), TG.manhair(p, m, "bz_grey", 5, 1, 4200, 0.34)
    return p


def sleeve_(m, name, s):
    import wadi as WD
    sk = D.mat("dz_skh", (0.330, 0.175, 0.105), 0.55, (0.290, 0.150, 0.090), 30, 0.06)
    return WD.Sleeve(name, dict(m, boyskin=sk, nnail=m["bz_nl2"], pyj=m["dz_pyj"], pyja=m["dz_pyj"], band_=m["dz_pyjd"]), s)


def drop_(m, name="dz_dp"):
    """One drop, 26 mm tall, its middle at the origin."""
    o = lathe(name, MU.MI.round6([(0.0001, -0.010), (0.007, -0.007), (0.0092, 0.0), (0.0065, 0.007), (0.0022, 0.013), (0.0001, 0.016)], 3), m["dz_drop"], None, (0, 0, 0), 24, False)
    o.matrix_world = FAR
    return o

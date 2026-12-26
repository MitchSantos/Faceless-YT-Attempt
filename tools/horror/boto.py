"""EP60: a village on stilts on the Amazon in Brazil, on the night of the June party.
The dance floor lies at y -8 … 0 with the band at the far end, the pier runs along +Y into the dark river.
Everybody wears flowers and checks. Only the men from the river wear white, and what looks like their hats, belts and shoes are fish."""
import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import detail as D
import eire as E
import hag as H
import hunan as HU
import khlong as KH
import kidul as KI
import iwate as J
import qilou as QL
import rider as R_
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import ulua as UL
import umi as U
import village as V

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show, smooth = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show, KI.smooth
ART = Path(__file__).resolve().parents[2] / "assets/horror"

WZ = -1.15                                                      # the river in June: high
DX, DY0, DY1 = 4.3, -8.6, 0.0                                   # the dance floor
PX, PY = 0.85, 13.0                                             # the pier: half its width, where it ends
STY, STH = -7.0, 0.38                                           # the front edge of the stage, its height


# ---------------------------------------------------------------- materials
def chita(name, kind, scale=1.6, rough=0.9):
    """Flowered cotton, printed from all sides."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tc, mp, im, no, bu, hs = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexImage", "ShaderNodeTexNoise", "ShaderNodeBump", "ShaderNodeHueSaturation"))
    im.image = bpy.data.images.load(str(ART / f"chita_{kind}.jpg"), check_existing=True)
    im.projection, im.projection_blend = "BOX", 0.25
    mp.inputs["Scale"].default_value = (scale,) * 3
    no.inputs["Scale"].default_value, bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 420, 0.12, 0.002
    hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = 0.92, 0.72
    ln = nt.links.new
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], im.inputs[0]), ln(im.outputs[0], hs.inputs["Color"]), ln(hs.outputs[0], p.inputs["Base Color"])
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], bu.inputs["Height"]), ln(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = rough, 0.25
    return m


def rayskin():
    """From across the floor it is pale straw. Close up it is wet, with rings on it."""
    m = D.mat("b_ray", (0.640, 0.600, 0.500), 0.32, (0.560, 0.510, 0.410), 55, 0.10)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    vo, r1, mx, k = (nt.nodes.new(q) for q in ("ShaderNodeTexVoronoi", "ShaderNodeValToRGB", "ShaderNodeMix", "ShaderNodeValue"))
    vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = 24.0, 0.75
    r1.color_ramp.elements[0].position, r1.color_ramp.elements[0].color = 0.10, (0.45, 0.45, 0.45, 1)
    r1.color_ramp.elements[1].position, r1.color_ramp.elements[1].color = 0.52, (0, 0, 0, 1)
    for q, c in ((0.20, 1.0), (0.30, 1.0), (0.40, 0.0)):
        r1.color_ramp.elements.new(q).color = (c, c, c, 1)
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    src = p.inputs["Base Color"].links[0].from_socket
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = (0.120, 0.088, 0.060, 1)
    ln = nt.links.new
    uv = nt.nodes.new("ShaderNodeAttribute")
    uv.attribute_name = "flat"                                  # the rings stay where they are while the skin moves
    ln(uv.outputs["Vector"], vo.inputs["Vector"]), ln(vo.outputs["Distance"], r1.inputs[0]), ln(r1.outputs[0], mu.inputs[0]), ln(k.outputs[0], mu.inputs[1])
    ln(mu.outputs[0], mx.inputs["Factor"]), ln(src, mx.inputs[6]), ln(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Specular IOR Level"].default_value = 0.6
    k.outputs[0].default_value = 0.10
    return m, k.outputs[0], p.inputs["Roughness"]


def mats():
    m = KI.mats()
    n, g = D.mat, Q.gloss
    cloth = lambda nm, a, b, sc=520, bu=0.15: n(nm, a, 0.92, b, sc, bu)    # noqa: E731
    wd = lambda nm, a, b, al, bu=0.5: U._wood(nm, a, b, al, 1.0, bu)    # noqa: E731
    m.update(
        whit=cloth("b_whit", (0.720, 0.705, 0.660), (0.640, 0.625, 0.580), 430, 0.18), whit2=cloth("b_whit2", (0.660, 0.645, 0.600), (0.590, 0.575, 0.530), 430, 0.18), shirt_=cloth("b_shirt", (0.600, 0.590, 0.555), (0.540, 0.530, 0.495), 620, 0.08),
        bface=RU.skin("b_face", (0.455, 0.278, 0.200), (0.400, 0.236, 0.166), (0.430, 0.115, 0.100), (0.150, 0.060, 0.044), 0.05), bhair=g(n("b_hair", (0.012, 0.010, 0.011), 0.3, (0.006, 0.006, 0.007), 900), 0.22, 0.8), dolph=g(n("b_dolph", (0.460, 0.215, 0.205), 0.2, (0.400, 0.175, 0.170), 60, 0.04), 0.16, 0.8), holed=n("b_holed", (0.050, 0.016, 0.016), 0.4), eyed=g(n("b_eyed", (0.012, 0.009, 0.008), 0.1), 0.08, 0.9),
        c_red=chita("b_cred", "red"), c_yel=chita("b_cyel", "yel"), c_blu=chita("b_cblu", "blu"),
        p_red=TI.plaid("b_pred", (0.300, 0.035, 0.026), (0.045, 0.012, 0.014), 0.055), p_blu=TI.plaid("b_pblu", (0.030, 0.095, 0.190), (0.180, 0.110, 0.040), 0.060), p_grn=TI.plaid("b_pgrn", (0.045, 0.145, 0.075), (0.250, 0.170, 0.040), 0.055), p_org=TI.plaid("b_porg", (0.390, 0.130, 0.025), (0.120, 0.030, 0.020), 0.060), p_pur=TI.plaid("b_ppur", (0.170, 0.045, 0.120), (0.340, 0.150, 0.040), 0.055),
        jean=cloth("b_jean", (0.045, 0.070, 0.115), (0.032, 0.052, 0.088), 380, 0.3), brownp=cloth("b_brownp", (0.120, 0.078, 0.045), (0.090, 0.058, 0.033), 380, 0.3), greyp=cloth("b_greyp", (0.095, 0.092, 0.088), (0.070, 0.068, 0.065), 380, 0.3),
        straw_=n("b_straw", (0.420, 0.290, 0.120), 0.9, (0.310, 0.205, 0.080), 190, 0.6), strawd=n("b_strawd", (0.300, 0.190, 0.080), 0.9, (0.215, 0.135, 0.055), 190, 0.6), br_hair=n("b_brhair", (0.060, 0.034, 0.020), 0.6, (0.034, 0.019, 0.011), 90), greyh2=n("b_greyh", (0.350, 0.340, 0.325), 0.6, (0.290, 0.281, 0.268), 420),
        eel=g(n("b_eel", (0.052, 0.040, 0.026), 0.25, (0.030, 0.024, 0.017), 60, 0.10), 0.20, 0.8), eelb=g(n("b_eelb", (0.360, 0.150, 0.045), 0.3, (0.250, 0.095, 0.030), 60, 0.08), 0.24, 0.7), amberi=g(n("b_amberi", (0.640, 0.330, 0.050), 0.15, (0.420, 0.170, 0.020), 260), 0.08, 0.9), gillr=g(n("b_gillr", (0.330, 0.060, 0.050), 0.3, (0.230, 0.036, 0.032), 200, 0.4), 0.22, 0.6),
        fishw=g(n("b_fishw", (0.560, 0.540, 0.490), 0.3, (0.420, 0.400, 0.350), 90, 0.35), 0.24, 0.7), fishd=g(n("b_fishd", (0.120, 0.085, 0.055), 0.35, (0.070, 0.050, 0.034), 110, 0.45), 0.26, 0.7),
        pearl=g(n("b_pearl", (0.330, 0.022, 0.026), 0.2, (0.200, 0.010, 0.014), 34), 0.12, 0.9), ivory=g(n("b_ivory", (0.620, 0.560, 0.430), 0.3), 0.22, 0.6), blackk=g(n("b_blackk", (0.012, 0.011, 0.012), 0.3), 0.20, 0.7), bell1=n("b_bell1", (0.090, 0.020, 0.022), 0.6), bell2=n("b_bell2", (0.420, 0.300, 0.110), 0.45), leath=n("b_leath", (0.110, 0.058, 0.030), 0.7, (0.080, 0.042, 0.022), 60, 0.2),
        tan=n("b_tan", (0.360, 0.215, 0.120), 0.8, (0.285, 0.165, 0.090), 26, 0.2), skinh=n("b_drum", (0.560, 0.470, 0.330), 0.6, (0.47, 0.385, 0.265), 12, 0.05), chrome=BI._metal(n("b_chrome", (0.620, 0.620, 0.600), 0.2), 0.95),
        deckx=wd("b_deckx", (0.235, 0.165, 0.105), (0.120, 0.082, 0.052), "x"), decky=wd("b_decky", (0.235, 0.165, 0.105), (0.120, 0.082, 0.052), "y"), deckz=wd("b_deckz", (0.200, 0.140, 0.090), (0.100, 0.070, 0.045), "z"), tin=BI._metal(n("b_tin", (0.260, 0.250, 0.240), 0.5, (0.190, 0.110, 0.070), 1.6, 0.2), 0.55),
        trim_=n("b_trim", (0.420, 0.390, 0.290), 0.8, (0.350, 0.320, 0.240), 30, 0.2), clay_=n("b_clay", (0.230, 0.130, 0.075), 1.0, (0.165, 0.092, 0.052), 9, 0.6), char=n("b_char", (0.030, 0.022, 0.018), 0.9, (0.012, 0.010, 0.009), 24, 0.8),
        sky=m["nskin"], brown=m["nhair"], rib=m["silk"], bloom=n("b_bloom", (0.560, 0.030, 0.050), 0.6, (0.42, 0.015, 0.03), 40),
    )
    for k, (a, b) in dict(h_blu=((0.040, 0.210, 0.260), (0.024, 0.150, 0.190)), h_yel=((0.420, 0.240, 0.045), (0.320, 0.175, 0.030)), h_red=((0.330, 0.075, 0.045), (0.240, 0.050, 0.030)), h_grn=((0.090, 0.225, 0.105), (0.060, 0.165, 0.075))).items():
        m[k] = wd("b_" + k, a, b, "x", 0.6)
    for i, c in enumerate(((0.480, 0.035, 0.030), (0.560, 0.330, 0.030), (0.030, 0.150, 0.330), (0.050, 0.260, 0.110), (0.520, 0.120, 0.200), (0.560, 0.170, 0.025))):
        q = m[f"flag{i}"] = n(f"b_flag{i}", c, 0.8, tuple(0.86 * v for v in c), 9)
        b_ = q.node_tree.nodes["Principled BSDF"].inputs           # thin paper with a bulb behind it
        b_["Emission Color"].default_value, b_["Emission Strength"].default_value = (*c, 1), 0.10
    m["ray"], m["rayk"], m["rayr"] = rayskin()
    m["bulb"], m["bulbk"] = V.emit("b_bulb", (1.0, 0.66, 0.30), 5.0)
    m["winl"], m["winlk"] = V.emit("b_winl", (1.0, 0.56, 0.22), 0.9)
    f = m["fire"] = U._fire()
    f.name = "b_fire"
    rp = next(q for q in f.node_tree.nodes if q.type == "VALTORGB")
    for e, c in zip(rp.color_ramp.elements, ((1.0, 0.30, 0.04, 1), (1.0, 0.72, 0.26, 1), (1.0, 0.42, 0.06, 1), (0.9, 0.16, 0.01, 1))):
        e.color = c
    next(q for q in f.node_tree.nodes if q.type == "EMISSION").inputs["Strength"].default_value = 1.6
    return m


class quick:
    """While people are built whose first face is thrown away again anyway: leave that face out. thin: keep every n-th hair, wider."""

    def __init__(self, thin=1):
        self.thin = thin

    def __enter__(self):
        self.was = B.Woman.face, R_.ear, RU.strands, R_.age
        n, full = self.thin, RU.strands

        def face(s, m, hc, skin):
            s.key = s.fac = None
            s.gaze, s.lids = [], []
            D.loft("w_face", [[(0.01 * C(a), 0.01 * S(a), 0.01 * z) for a in (0, 2, 4)] for z in (0, 1)], skin, s.head)

        def strands(name, lines, w, m, par, k=0.55):
            if n == 1:
                return full(name, lines, w, m, par, k)
            w = np.asarray(w, float)
            return full(name, np.asarray(lines, float)[::n], (w[::n] if w.ndim else w) * (1 + 0.62 * (n - 1)), m, par, k)
        B.Woman.face, R_.ear, RU.strands, R_.age = face, (lambda *a: []), strands, (lambda o: None)

    def __exit__(self, *a):
        B.Woman.face, R_.ear, RU.strands, R_.age = self.was


# ---------------------------------------------------------------- the hat
class Ray:
    """A freshwater stingray that is worn. Origin where the hat sits on the head (the brim), up +Z, its nose to -Y.
    set(M, t, hat=1 … 0, ripple, eyes 0..1, wet): hat 1: a white hat, the tail lies round the crown as a band. hat 0: a ray, flapping."""
    NR, NA, NT = 34, 120, 46

    def __init__(self, m, name="ry"):
        self.m, nr, na = m, self.NR, self.NA
        self.root = H.empty(name)
        f = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr - 1) for i in range(na)]
        self.o = E.solid(name + "_b", np.zeros((nr * na, 3)), f + [tuple(range(na - 1, -1, -1))], m["ray"], self.root)
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.0045
        r, a = np.meshgrid(np.linspace(0.02, 1, nr), 2 * np.pi * np.arange(na) / na, indexing="ij")
        self.r, self.a = r, a
        q = self.o.data.attributes.new("flat", "FLOAT_VECTOR", "POINT")
        q.data.foreach_set("vector", np.stack([r * np.cos(a) * 0.17, r * np.sin(a) * 0.17, 0 * r], -1).reshape(-1, 3).astype(np.float32).ravel())
        nt = self.NT
        self.tl = E.solid(name + "_t", np.zeros((nt * 10, 3)), [(j * 10 + i, j * 10 + (i + 1) % 10, (j + 1) * 10 + (i + 1) % 10, (j + 1) * 10 + i) for j in range(nt - 1) for i in range(10)], m["ray"], self.root)
        q = self.tl.data.attributes.new("flat", "FLOAT_VECTOR", "POINT")
        q.data.foreach_set("vector", np.stack([np.repeat(np.linspace(0, 0.5, nt), 10), np.tile(np.linspace(0, 0.05, 10), nt), 0.3 + np.zeros(nt * 10)], -1).astype(np.float32).ravel())
        self.eyes = []
        for s in (-1, 1):
            e = H.empty(name + "_e", self.root)
            for nm, y_, rad, k in (("i", -0.0012, (0.0098, 0.0092, 0.0098), "amberi"), ("p", -0.0078, (0.0022, 0.0030, 0.0062), "pupil")):
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=26, v_segments=16, radius=1.0, matrix=tr((0, y_, 0)) @ Matrix.Diagonal((*rad, 1)))
                D.obj(name + "_e" + nm, bm, m[k], e)
            lid = H.empty(name + "_l", e)
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=26, v_segments=18, radius=0.0118)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.0008], context="VERTS")
            o = D.obj(name + "_ld", bm, m["ray"], lid)
            o.data.attributes.new("flat", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.full(len(o.data.vertices) * 3, 0.9, np.float32))
            base = D.obj(name + "_ls", self._bump(), m["ray"], e)
            base.data.attributes.new("flat", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.full(len(base.data.vertices) * 3, 0.9, np.float32))
            self.eyes.append((e, lid, s))
        self.set()

    @staticmethod
    def _bump():
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=26, v_segments=14, radius=1.0, matrix=tr((0, 0.0045, -0.0050)) @ Matrix.Diagonal((0.0135, 0.0125, 0.0095, 1)))
        return bm

    def surf(self, r, a, t, hat, rip, flap):
        """Points of the skin. r 0..1, a: angle."""
        s = hat
        # the hat: a crown with a pinch in front, a brim that dips before and behind
        rr = np.interp(r, (0, 0.30, 0.44, 0.50, 0.54, 1.0), (0.0, 0.062, 0.083, 0.0905, 0.0950, 0.182))
        zz = np.interp(r, (0, 0.18, 0.30, 0.40, 0.46, 0.50, 0.54, 0.62, 1.0), (0.100, 0.108, 0.112, 0.098, 0.052, 0.012, 0.002, 0.000, 0.008))
        front = np.clip(-np.sin(a), 0, 1)
        zz = zz - 0.020 * np.exp(-(r / 0.22) ** 2) * (1 + 0.5 * front) - 0.014 * np.exp(-((r - 0.30) / 0.10) ** 2) * front ** 4
        brim = np.clip((r - 0.54) / 0.46, 0, 1)
        zz = zz + brim ** 1.5 * (0.016 * np.cos(2 * a) - 0.012 * front) + rip * brim ** 1.3 * 0.013 * np.sin(7 * a - 5.2 * t)
        X, Y, Z = rr * np.cos(a), rr * np.sin(a) * 1.10, zz
        # the ray: a flat disc, a little longer than wide, that runs waves along its edge
        R = 0.205 * (1 + 0.05 * np.cos(2 * a) - 0.04 * front ** 6)
        wave = np.sin(3 * np.abs(np.arctan2(np.cos(a), -np.sin(a))) - 8.5 * t)
        side = np.abs(np.cos(a)) ** 0.8
        x, y = r * R * np.cos(a), r * R * np.sin(a)
        z = 0.034 * np.clip(1 - (r / 0.62) ** 2, 0, 1) ** 0.8 + 0.004 + flap * r ** 2.0 * (0.034 * wave * (0.35 + 0.65 * side) + 0.045 * np.sin(8.5 * t) * side)
        return np.stack([X * s + x * (1 - s), Y * s + y * (1 - s), Z * s + z * (1 - s)], -1)

    def set(self, M=None, t=0.0, hat=1.0, ripple=0.0, eyes=0.0, wet=0.0, flap=1.0, gaze=(0.0, 0.0)):
        self.root.matrix_world = FAR if M is None else M
        if M is None:
            return
        hat = float(hat)
        self.m["rayk"].default_value = 0.10 + 0.72 * wet
        self.m["rayr"].default_value = 0.62 - 0.44 * wet
        P = self.surf(self.r, self.a, t, hat, ripple, flap)
        self.o.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel()), self.o.data.update()
        # the tail: round the crown, or behind with a slow wave
        u = np.linspace(0, 1, self.NT)
        w = PI / 2 + 6.55 * u
        A = np.stack([np.cos(w) * (0.0935 + 0.0050 * (u > 0.93)), np.sin(w) * (0.0935 + 0.0050 * (u > 0.93)) * 1.10, 0.020 + 0.012 * u], -1)
        A += np.stack([0 * u, 0 * u, ripple * 0.003 * np.sin(9 * u * PI - 5 * t)], -1)
        L = np.stack([0.050 * np.sin(4.5 * u - 6 * t) * u, 0.150 + 0.46 * u, 0.010 + 0.040 * np.sin(3.5 * u - 5 * t) * u], -1)
        k = np.clip((1 - hat) * 1.7 - 0.7 * (1 - u), 0, 1)[:, None]      # it lets go at the tip first
        k = k * k * (3 - 2 * k)
        P = A * (1 - k) + L * k
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        up = np.tile((0.0, 0.0, 1.0), (self.NT, 1))
        N1 = np.cross(T, up)
        N1 /= np.linalg.norm(N1, axis=1, keepdims=True) + 1e-9
        N2 = np.cross(N1, T)
        h = 0.0135 * (1 - u) ** 0.55 + 0.0014                      # as a band it is flat and high, as a tail round
        b = np.linspace(0, 2 * PI, 10, endpoint=False)
        fl = (0.36 + 0.40 * k[:, 0])
        Q_ = P[:, None] + N1[:, None] * (np.cos(b)[None] * (h * fl)[:, None])[..., None] + N2[:, None] * (np.sin(b)[None] * h[:, None])[..., None]
        self.tl.data.vertices.foreach_set("co", Q_.reshape(-1, 3).astype(np.float32).ravel()), self.tl.data.update()
        for e, lid, s in self.eyes:                             # two small bumps on the front of the crown; then they open
            aa = -PI / 2 + s * 0.52
            r_ = 0.425 * hat + 0.36 * (1 - hat)
            p, q1, q2 = (V3(self.surf(np.array(r_ + d1), np.array(aa + d2), t, hat, ripple, flap).tolist()) for d1, d2 in ((0, 0), (0.03, 0), (0, 0.06)))
            n = (q1 - p).cross(q2 - p).normalized()
            if n.z < 0:
                n = -n
            f = V3((s * 0.42, -0.90, 0.10 + 0.25 * (1 - hat))).normalized()
            x = f.cross(V3((0, 0, 1))).normalized()
            R3 = Matrix((-x, -f, V3((0, 0, 1)))).transposed()
            zx = R3.col[1].cross(V3((0, 0, 1)))
            e.matrix_local = tr(p + n * (0.0045 - 0.0068 * hat)) @ Matrix((zx, R3.col[1], V3((0, 0, 1)))).transposed().to_4x4() @ rot(gaze[0], 4, "Z") @ rot(gaze[1], 4, "X")
            lid.rotation_euler.x = 1.45 * (1 - eyes) - 0.55 * eyes

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]


def stride(s, k, long=1.16, swing=1.0):
    """How feet, arms and hips stand after s metres of walking: keywords for pose()."""
    ph, ft = s / long, []
    for i in (0, 1):
        p = (ph + 0.5 * i) % 1.0
        a = 0.30 / k * long
        if p < 0.60:
            u = p / 0.60
            y = -a + 2 * a * u
            z, r = 0.050 * max(0, (u - 0.62) / 0.38) ** 1.5, -0.22 * max(0, 1 - u / 0.16) + 0.60 * max(0, (u - 0.62) / 0.38) ** 1.4
        else:
            u = (p - 0.60) / 0.40
            e = u * u * (3 - 2 * u)
            y = a - 2 * a * e
            z, r = 0.050 * (1 - u) ** 2 + 0.105 * abs(S(PI * u)) ** 1.2, 0.60 * (1 - u) ** 1.6 - 0.22 * u ** 2
        ft.append(((-0.080, 0.080)[i], y, z, r))
    q = 2 * PI * ph
    sw = 0.17 * S(q + PI / 2) * swing
    return dict(drop=0.038 + 0.020 * C(2 * q), lean=0.055, twist=0.05 * S(q + PI / 2), feet=ft, hands=(("swing", sw), ("swing", -sw)))


# ---------------------------------------------------------------- the stranger
class BotoHead(RU.Head):
    """A calm, good-looking man of thirty with wet black hair combed back, and a small round hole where it parts."""
    AT, RAD, MANY = np.array((0.0, 0.30, 0.954)), 0.029, 12500
    LINE = (0.86, 0.80, 0.52, 0.16, 0.10, 0.34, 0.06, -0.30, -0.40)    # how high the hair begins, from the brow round to the nape

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.1, 0))
        c = V3(RU.SKULL.tolist()) if hasattr(RU.SKULL, "tolist") else V3(RU.SKULL)
        hole = V3(self.on(self.AT, 0.0))
        line = lambda a: np.interp(abs(a), (0, 0.55, 0.85, 1.10, 1.34, 1.62, 1.86, 2.2, 3.15), self.LINE)    # noqa: E731
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        L, W_ = [], []
        cl = r.uniform(-PI, PI, 150)
        for i in range(self.MANY):
            q = int(r.integers(150))
            a = cl[q] + r.normal() * 0.045
            a = (a + PI) % (2 * PI) - PI
            lo = line(a)
            e = lo + (1.45 - lo) * r.random() ** 1.15
            p = V3(self.on(d3(a, e), 0.0012))
            if (p - hole).length < self.RAD * 1.06:
                continue
            ln, pts, ok = (0.052 + 0.016 * S(q * 2.3)) * r.uniform(0.8, 1.1), [], True
            x = p.copy()
            for j in range(12):
                u = j / 11
                gg, n_, _, _ = self.tree.find_nearest(x)
                if n_.dot(gg - c) < 0:
                    n_ = -n_
                h = 0.0012 + 0.0085 * S(PI * min(1, u * 0.75 + 0.10)) * (0.55 + 0.45 * ((q * 7) % 10) / 10)
                y = gg + n_ * h
                if (gg - hole).length < self.RAD * 1.02:            # it goes round the hole
                    away = (y - hole)
                    away = (away - n_ * away.dot(n_)).normalized()
                    y = hole + away * self.RAD * 1.04 + n_ * h
                pts.append(tuple(y))
                back = V3((0.10 * x.x / 0.09, 1.0, -0.15 if x.y < 0.03 else -0.15 - 11.0 * (x.y - 0.03)))
                back = (back - n_ * back.dot(n_)).normalized()
                x = y + back * (ln / 11)
            L.append(pts), W_.append(r.uniform(0.0005, 0.0010))
        self.hair = [RU.strands(self.name + "_hair", np.array(L), W_, m, self.head, 0.45)]
        rows = []
        for i in range(97):
            a = -PI + 2 * PI * i / 96
            lo = line(a) + 0.05
            rows.append([tuple(self.on(d3(a, b), 0.0020 if j else 0.0)) for j, b in enumerate(np.linspace(lo, PI / 2, 40))])
        cap = D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False)
        bm = bmesh.new()
        bm.from_mesh(cap.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - hole).length < self.RAD * 0.98], context="FACES")
        bm.to_mesh(cap.data), bm.free()
        self.hair.append(cap)


class Hole:
    """The place on his head that he breathes through: smooth skin, a crescent that opens and closes. Hangs from a BotoHead."""
    NA, RINGS = 72, (0.0, 0.10, 0.22, 0.40, 0.65, 1.0)

    def __init__(self, m, h):
        self.h, na = h, self.NA
        n = np.array(h.AT) / np.linalg.norm(h.AT)
        u = np.array((1.0, 0, 0))
        self.v = np.cross(n, u)
        self.u, self.n = u, n
        k = len(self.RINGS) + 3
        f = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(k - 1) for i in range(na)]
        self.o = E.solid("bh_hole", np.zeros((k * na, 3)), f, m["dolph"], h.head)
        self.o.data.materials.append(m["holed"])
        for i, p in enumerate(self.o.data.polygons):
            if i < 2 * na:
                p.material_index = 1
        A = 2 * np.pi * np.arange(na) / na
        c = np.array(h.on(h.AT, 0.0))
        R = h.RAD * 1.16
        self.out = np.array([h.on(c + (u * np.cos(q) + self.v * np.sin(q)) * R + n * 0.03 - np.array(RU.SKULL), 0.0004) for q in A])
        self.c, self.A = c, A
        self.set(0.0)

    def set(self, k):
        A, R = self.A, self.h.RAD
        x = np.cos(A) * R * (0.40 + 0.03 * k)
        y = np.sin(A) * R * (0.028 + 0.30 * k) + R * (0.16 * (np.cos(A) ** 2) - 0.10)          # a crescent, its horns to the back
        lift = 0.0030 + 0.0014 * k
        inner = self.c + x[:, None] * self.u + y[:, None] * self.v + self.n * lift
        mid = self.c + self.v * R * -0.02
        rows = [mid + (inner - mid) * 0.35 - self.n * 0.0190, mid + (inner - mid) * 0.72 - self.n * 0.0095, inner - self.n * 0.0014]
        for q in self.RINGS:
            p = inner * (1 - q) + self.out * q
            hump = 0.0026 * S(PI * min(1, 0.18 + q * 0.90)) * (1 + 0.5 * k)
            rows.append(p + self.n * hump)
        self.o.data.vertices.foreach_set("co", np.concatenate(rows).astype(np.float32).ravel()), self.o.data.update()


def goodface(v):
    return SO.bump(v, (0.036, -0.058, -0.070), (0.002, -0.001, 0.001), 0.020)


class Boto:
    """White jacket, open; white trousers; an eel for a belt; two fish for shoes; a ray for a hat.
    pose(M, t, hat=True, ripple, belt=(open, look), gill 0..1, face=dict(…), **pose keywords)."""
    K = 1.10

    def __init__(self, m, name="bo", seed=8, fine=True, tool=None):
        self.m, self.name, k = m, name, self.K
        base = dict(m, skinm=m["bface"], shirtw=m["shirt_"], brass=m["ivory"], nail=m["menail"], band=m["whit"], boot=m["eel"], sole=m["eel"])
        with quick():
            g = self.g = BL.Gent(base, name, k, "whit", "whit2", "bhair", 0.0, seed, skirt=False)
        for o in [o for o in fam(g.head) if o != g.head]:
            bpy.data.objects.remove(o)
        for o in list(fam(g.root)) + [q for lg in g.leg for e in lg for q in fam(e)]:
            if o.name.startswith(("l_pocket", "l_button", "l_boot", "l_shin", "l_collar", "l_foot", "l_sole")):
                bpy.data.objects.remove(o)
        r = g.root
        TI._loft(name + "_skirt", TI.fine([(0.690, 0.204, 0.160, 0.006), (0.76, 0.198, 0.153, 0.005), (0.84, 0.190, 0.146, 0.003), (0.92, 0.1845, 0.1400, 0.000)]), m["whit"], r, 90, 0.86, 0.020, 4)
        for s, (th, sh, ft) in zip((-1, 1), g.leg):             # long trousers over the shoes
            TI._loft(name + "_shin", TI.fine([(0.045, 0.030, 0.036, 0), (0.030, 0.047, 0.054, 0), (0.0, 0.0600, 0.0670, 0), (-0.10, 0.068, 0.076, 0.002), (-0.28, 0.068, 0.078, 0.0), (-0.328, 0.070, 0.082, -0.004), (-0.330, 0.058, 0.070, -0.004)]), m["whit2"], sh, 40, 1.0, 0.020, 7 + s)
        for s in (-1, 1):                                       # round shoulders
            D.loft(name + "_sh", [[(s * 0.166 + 0.0620 * S(PI * j / 12) * C(a), 0.004 + 0.0610 * S(PI * j / 12) * S(a), g.zs - 0.056 - 0.054 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["whit"], r)
        P = lambda x, z, o: KI.Boss.front(self, x, z, o)          # noqa: E731
        half = lambda z: float(np.interp(z, (0.70, 0.90, 1.10, 1.24, 1.318), (0.078, 0.066, 0.052, 0.046, 0.058)))    # noqa: E731
        D.loft(name + "_trs", [[P(half(z) * 1.06 * u, z, 0.0040 + (0.010 if z < 0.80 else 0.0)) for u in np.linspace(-1, 1, 15)] for z in np.linspace(0.692, 0.905, 16)], m["whit2"], r, cap=False, closed=False)
        D.loft(name + "_shirt", [[P(half(z) * 1.06 * u, z, 0.0034 + 0.0016 * S(z * 90 + 5 * u)) for u in np.linspace(-1, 1, 15)] for z in np.linspace(0.900, 1.318, 40)], m["shirt_"], r, cap=False, closed=False)
        for z in np.linspace(0.985, 1.250, 5):
            x, y, _ = P(0.0, z, 0.0045)
            lathe(name + "_bt", [(0.0001, 0.0025), (0.0050, 0.002), (0.0055, 0.0), (0.0001, 0.0)], m["ivory"], r, (0, 0, 0), 16).matrix_local = tr((x, y, z)) @ rot(PI / 2, 4, "X")
        for s in (-1, 1):                                       # the edges of the jacket and its lapels
            rows = []
            for z in np.linspace(0.690, 1.314, 60):
                q = (z - 1.02) / 0.30
                wd_ = 0.014 if z < 1.02 else (0.014 + 0.050 * smooth(min(1, q / 0.55)) if q < 0.62 else (0.036 if q < 0.68 else 0.052 - 0.05 * (q - 0.68)))
                rows.append([P(s * (half(z) - 0.006 + float(wd_) * u), z, 0.0085 + 0.0060 * S(PI * min(1, u * 0.85 + 0.12))) for u in np.linspace(0, 1, 9)])
            D.loft(name + "_lap", rows, m["whit"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0040
        D.loft(name + "_neck", [[(C(a) * w, 0.004 + S(a) * w * 0.97 + (0.010 if z > 1.34 else 0) * max(0, -S(a)), z - 0.026 * max(0, -S(a)) ** 3 * (z > 1.32)) for a in [2 * PI * i / 48 for i in range(48)]] for z, w in ((1.290, 0.074), (1.312, 0.0790), (1.332, 0.0760), (1.352, 0.0740), (1.354, 0.0690), (1.330, 0.0670))], m["shirt_"], r, cap=False)
        for s in (-1, 1):                                       # an open shirt collar
            rows = []
            for v in np.linspace(0, 1, 9):
                row = []
                for u in np.linspace(0, 1, 34):
                    a = 0.30 + (PI - 0.30) * u
                    w = 0.0740 + 0.0170 * v ** 1.3
                    z = 1.350 - 0.022 * math.exp(-(u / 0.22) ** 2) - v * (0.032 + 0.040 * math.exp(-((u - 0.03) / 0.16) ** 2))
                    x, y = s * S(a) * w, 0.004 - C(a) * w * 0.97
                    if u < 0.4:
                        y = min(y, P(x, min(z, 1.33), 0.0150)[1])
                    row.append((x, y, z))
                rows.append(row)
            D.loft(name + "_col", rows, m["shirt_"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0025
        zc = g.zs + 0.185
        self.at = V3((0, -0.014, zc))
        BotoHead.MANY = 12500 if fine else 3500
        mm = dict(m, teeth=m["teeth"] if "teeth" in m else m["ivory"])
        self.h = SO.warped(goodface, BotoHead, name + "_h", "deacon", mm, m["bface"], None, m["iris"], m["bhair"], 8, False, True)
        SO.neckless(self.h, -0.170)
        self.hole = Hole(m, self.h) if fine else None
        self.hat = Ray(m, name + "_ry")
        self._eel(m), self._shoes(m)
        self.eye = V3((0, 0, 1.7))
        self.hide()

    BODY = KI.Boss.BODY

    # the belt
    def _eel(self, m):
        r, nm = self.g.root, self.name
        rows = []
        n = 90
        for i in range(n):                                      # from under the jacket on one side to a blunt head in the middle
            u = i / (n - 1)
            x = 0.108 - 0.138 * u
            hh = 0.0235 * float(np.interp(u, (0, 0.70, 0.84, 0.93, 0.98, 1.0), (0.92, 0.95, 1.06, 1.0, 0.70, 0.12)))
            dd = 0.0125 * float(np.interp(u, (0, 0.70, 0.86, 0.95, 1.0), (0.95, 1.0, 1.25, 1.0, 0.15)))
            c = V3(KI.Boss.front(self, x, 0.922, 0.0135 - 0.0400 * smooth((abs(x) - 0.052) / 0.030)))
            c.z += 0.002 * S(6 * u)
            rows.append([(c.x, c.y - dd * C(b), c.z + hh * S(b)) for b in [2 * PI * q / 30 for q in range(30)]])
        D.loft(nm + "_eel", rows, m["eel"], r)
        rows = [[(p[0], p[1] - 0.0008 if p[2] < 0.914 else p[1] + 0.004, p[2] - 0.0006) for p in row[18:28]] for row in rows[8:86]]
        D.loft(nm + "_eelb", rows, m["eelb"], r, cap=False, closed=False)
        L = [V3(KI.Boss.front(self, x, 0.922 - 0.0050 + 0.0030 * S((x + 0.03) * 70), 0.0262 - 0.30 * max(0, -0.010 - x))) for x in np.linspace(0.008, -0.0265, 16)]
        D.tube(nm + "_mouth", L, 0.0009, m["pupil"], r)             # a mouth that goes a long way back
        rows = []                                               # the rest of it, round to the other side
        for i in range(60):
            u = i / 59
            x = -0.022 - 0.086 * u
            hh, dd = 0.0205 * (1 - 0.10 * u), 0.0085
            c = V3(KI.Boss.front(self, x, 0.922, 0.0085 - 0.0350 * smooth((abs(x) - 0.052) / 0.030)))
            rows.append([(c.x, c.y - dd * C(b), c.z + hh * S(b)) for b in [2 * PI * q / 26 for q in range(26)]])
        D.loft(nm + "_eel2", rows, m["eel"], r)
        e = self.ee = H.empty(nm + "_ee", r)
        p = KI.Boss.front(self, 0.0015, 0.9315, 0.0262)
        e.matrix_local = tr(p) @ rot(-0.10, 4, "Z")
        self.eb = H.empty(nm + "_eb", e)
        for q, y_, rad, k in (("i", 0.0, (0.0086, 0.0076, 0.0086), "amberi"), ("p", -0.0050, (0.0052, 0.0034, 0.0052), "pupil")):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0, matrix=tr((0, y_, 0)) @ Matrix.Diagonal((*rad, 1)))
            D.obj(nm + "_ee" + q, bm, m[k], self.eb)
        self.el = []
        for s in (-1, 1):
            q = H.empty(nm + "_el", e)
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=0.0100)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if s * v.co.z < -0.0004], context="VERTS")
            D.obj(nm + "_eld", bm, m["eel"], q)
            self.el.append((q, s))

    # the shoes
    def _shoes(self, m):
        nm = self.name
        self.gills = []
        for i, (th, sh, ft) in enumerate(self.g.leg):
            s = (-1, 1)[i]
            z0 = -TI.FT
            rows = []
            prof = ((0.105, 0.010, 0.030, 0.034), (0.100, 0.026, 0.044, 0.040), (0.075, 0.037, 0.064, 0.044), (0.030, 0.041, 0.070, 0.046), (-0.030, 0.042, 0.060, 0.042), (-0.080, 0.048, 0.050, 0.036), (-0.125, 0.050, 0.044, 0.032), (-0.160, 0.044, 0.038, 0.028), (-0.186, 0.030, 0.030, 0.024), (-0.198, 0.012, 0.020, 0.020))
            ys = np.linspace(0, len(prof) - 1, 46)
            col = lambda c, v: float(np.interp(v, range(len(prof)), [q[c] for q in prof]))    # noqa: E731
            for v in ys:
                y, w, h_, zc = (col(c, v) for c in range(4))
                row = []
                for a in [2 * PI * q / 36 for q in range(36)]:
                    zz = zc + S(a) * h_ * (0.92 if S(a) > 0 else 0.0) - (zc - 0.004) * max(0, -S(a)) ** 0.4
                    row.append((s * 0.006 + C(a) * w * (1 - 0.18 * max(0, S(a))), y, z0 + zz))
                rows.append(row)
            o = D.loft(nm + "_fish", rows, m["fishw"], ft)
            for f in o.data.polygons:
                f.use_smooth = True
            back = []                                           # a dark back like the top of a two-tone shoe
            for v in np.linspace(0.5, 7.8, 40):
                y, w, h_, zc = (col(c, v) for c in range(4))
                back.append([(s * 0.006 + C(a) * w * (1 - 0.18 * max(0, S(a))) * 1.012, y, z0 + zc + S(a) * h_ * 0.92 + 0.0012) for a in np.linspace(0.55, PI - 0.55, 15)])
            D.loft(nm + "_fback", back, m["fishd"], ft, cap=False, closed=False)
            for q in (-1, 1):
                e = H.empty(nm + "_fe", ft, (s * 0.006 + q * 0.0325, -0.150, z0 + 0.044))
                for k, off, rad in (("amberi", 0.0, 0.0072), ("pupil", 0.0034, 0.0046)):
                    bm = bmesh.new()
                    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=rad)
                    D.obj(nm + "_fe_", bm, m[k], e).location = (q * off, -0.0008, 0.0006)
                # the gill cover: a plate that swings out at the back, red below
                side = lambda y, z: V3((s * 0.006 + q * float(np.interp(-y, [-p[0] for p in prof], [p[1] for p in prof])) * (1.0 - 0.10 * max(0, z / 0.04)), y, z0 + 0.036 + z))    # noqa: E731, B023
                R_ = []
                for u in np.linspace(0, 1, 9):
                    R_.append([tuple(side(-0.112 + 0.056 * u, 0.026 * v * math.sqrt(max(0, 1 - (u * 0.94) ** 2)) - 0.004) + V3((q * 0.0006, 0, 0))) for v in np.linspace(-1, 1, 11)])
                D.loft(nm + "_gred", R_, m["gillr"], ft, cap=False, closed=False)
                for c_ in (0.35, 0.62, 0.86):
                    D.tube(nm + "_grake", [side(-0.112 + 0.056 * c_, 0.024 * v * math.sqrt(1 - (c_ * 0.94) ** 2) - 0.004) + V3((q * 0.0014, 0, 0)) for v in np.linspace(-1, 1, 9)], 0.0011, m["gillr"], ft)
                hinge = side(-0.114, -0.004)
                gl = H.empty(nm + "_gl", ft, tuple(hinge))
                R_ = []
                for u in np.linspace(0, 1, 12):
                    R_.append([tuple(side(-0.114 + 0.062 * u, 0.030 * v * math.sqrt(max(0, 1 - (u * 0.97) ** 2.4)) - 0.004) - hinge + V3((q * (0.0022 + 0.0030 * S(PI * u)), 0, 0))) for v in np.linspace(-1, 1, 15)])
                pl = D.loft(nm + "_gplate", R_, m["fishd"], gl, cap=False, closed=False)
                pl.modifiers.new("t", "SOLIDIFY").thickness = 0.0024
                self.gills.append((gl, q))
            # a tail at the heel, two small fins
            T_ = [[(s * 0.006 + 0.002 * C(9 * v), 0.098 + 0.040 * u, z0 + 0.048 + v * (0.010 + 0.040 * u ** 1.2) + 0.014 * u) for v in np.linspace(-0.75, 1, 9)] for u in np.linspace(0, 1, 7)]
            D.loft(nm + "_ftail", T_, m["fishd"], ft, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003

    def parts(self):
        return self.g.parts() + [o for o in fam(self.h.root) if o.type != "EMPTY"]

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = FAR
        self.hat.set(None)

    def crown(self):
        """Where the hat sits: a matrix, nose of the ray to his face."""
        return self.h.head.matrix_world @ tr((0, 0.016, 0.0800)) @ rot(-0.10, 4, "X")

    def pose(self, M, t=0.0, hat=True, ripple=0.35, belt=(0.0, 0.0), gill=0.0, face=None, wet=0.0, walk=None, **kw):
        """walk: metres walked."""
        if walk is not None:
            kw = dict(stride(walk, self.K), **kw)
        kw.setdefault("feet", ((-0.095, 0.01, 0, 0), (0.095, -0.02, 0, 0)))
        self.g.pose(M, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.86, smile=0.25), **(face or {})))
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))
        self.hat.set(self.crown() if hat else None, t, 1.0, ripple, 0.0, wet)
        for q, s in self.el:
            q.rotation_euler.x = -s * (0.10 + 1.05 * belt[0])
        self.eb.rotation_euler = (0.0, 0.0, belt[1])
        for gl, q in self.gills:
            gl.rotation_euler.z = q * 0.52 * gill


# ---------------------------------------------------------------- my sister, my uncle, the neighbours, me
class Moca(KH.Nak):
    """My sister: eighteen, a dress of flowered cotton with a wide skirt, three ruffles, a red flower behind her ear. pose() as in khlong."""

    def __init__(self, m, name="mo", key="c_red"):
        self.key = key
        q = dict(m, blouse=m[key], sash=m["flag1"], skirt=m[key])
        with quick():
            super().__init__(q, name)
        for a in self.arms:
            for b in a.b:
                b.hide_render = True
        for s in (-1, 1):                                       # round puffed sleeves
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=44, v_segments=28, radius=1.0)
            for v in bm.verts:
                v.co = V3((v.co.x * 0.074, v.co.y * 0.070, v.co.z * 0.084)) * (1 + 0.030 * S(11 * math.atan2(v.co.y, v.co.x)) * (1 - abs(v.co.z)))
            D.obj(name + "_puff", bm, m[key], self.tors).location = (s * 0.106, 0.006, 1.226 - KH.WAIST)

    def _sash(self, m):
        """A ribbon round the waist with a bow at the back."""
        rows = []
        for z, o in ((0.955, 0.004), (0.957, 0.0085), (0.975, 0.0095), (0.995, 0.0085), (0.997, 0.004)):
            w, d, yc, _ = D.interp(self.TAB, z)
            rows.append([(C(a) * (w + o + 0.004), yc + S(a) * (d + o + 0.004), z - KH.WAIST) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft(self.name + "_rib", rows, m["sash"], self.tors, cap=False)
        for s in (-1, 1):
            L = [[(s * (0.004 + 0.070 * S(PI * u) + 0.03 * u), 0.128 + 0.018 * S(2 * PI * u), 0.975 - KH.WAIST + (v - 0.5) * (0.020 + 0.042 * S(PI * u)) + 0.02 * S(PI * u)) for v in np.linspace(0, 1, 7)] for u in np.linspace(0, 1, 18)]
            D.loft(self.name + "_bow", L, m["sash"], self.tors, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0025
            L = [[(s * (0.010 + 0.05 * u + (v - 0.5) * (0.022 + 0.018 * u)), 0.126 + 0.05 * u + 0.006 * S(9 * u + s), 0.965 - KH.WAIST - 0.24 * u) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 14)]
            D.loft(self.name + "_bowt", L, m["sash"], self.tors, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0025

    def _jasmine(self, m):
        """One red hibiscus behind the ear."""
        c = V3(self.h.on((0.86, -0.22, 0.30), 0.020))
        n = V3((0.80, -0.55, 0.30)).normalized()
        q = n.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for k in range(5):
            a = 2 * PI * k / 5
            rows = []
            for u in np.linspace(0, 1, 9):
                w = 0.020 * S(PI * (0.12 + 0.80 * u)) ** 0.8
                rows.append([(C(a) * 0.036 * u - S(a) * w * v, S(a) * 0.036 * u + C(a) * w * v, 0.016 * u ** 1.6 + 0.004 * S(6 * v + 5 * u)) for v in np.linspace(-1, 1, 7)])
            o = D.loft(self.name + "_fl", rows, m["bloom"], self.h.head, cap=False, closed=False)
            o.matrix_local = tr(c) @ q
        o = D.tube(self.name + "_fs", [V3((0, 0, 0)), V3((0.002, 0, 0.018)), V3((0.006, 0, 0.034))], 0.0016, m["flag1"], self.h.head)
        o.matrix_local = tr(c) @ q

    def tread(self, s=None):
        """Small steps under the skirt after s metres (None: she stands)."""
        for i, (o, M) in enumerate(self.stood):
            q = 0.0 if s is None else 2 * PI * (s / 0.86 + 0.5 * (i % 2))
            o.matrix_local = tr((0, 0.0 if s is None else 0.130 * C(q), 0.0 if s is None else 0.045 * max(0, S(q)))) @ M

    def _skirts(self, m):
        super()._skirts(m)
        bpy.data.objects.remove(self.stand)
        rows = []
        for z in np.linspace(0.200, 0.990, 90):
            u = (z - 0.200) / 0.790
            w, d = np.interp(u, (0, 0.30, 0.62, 0.86, 0.96, 1.0), (0.400, 0.345, 0.262, 0.186, 0.150, 0.144)), np.interp(u, (0, 0.30, 0.62, 0.86, 0.96, 1.0), (0.370, 0.318, 0.236, 0.160, 0.126, 0.120))
            step = 0.0                                          # each ruffle stands out over the next
            for zt in (0.42, 0.63):
                step += 0.020 * math.exp(-max(0, (z - zt) / 0.030)) * (z >= zt)
            row = []
            for i in range(216):
                a = 2 * PI * i / 216
                f = 0.030 * (1 - u) ** 0.8 * (S(a * 13 + 1.6 * noise.noise((C(a) * 1.4, S(a) * 1.4, u * 1.2))) + 0.5 * S(a * 27 + 4 * u)) + 0.0045 * S(a * 40) * float(smooth((u - 0.80) / 0.1)) + step * (1 + 0.5 * S(a * 31 + z * 9))
                row.append((C(a) * (w + f), S(a) * (d + f) + 0.004, z + 0.010 * S(a * 3 + 1) * (1 - u)))
            rows.append(row)
        self.stand = D.loft(self.name + "_wide", rows, m["skirt"], self.root, cap=False)
        self.stand.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        for s in (-1, 1):
            lg = lathe(self.name + "_leg", [(0.036, 0.055), (0.034, 0.10), (0.047, 0.24), (0.050, 0.34), (0.055, 0.50)], m["nskin"], self.root, (s * 0.080, 0.022, 0), 28)
            self.feet.append(lg)
        self.stood = [(o, o.matrix_local.copy()) for o in self.feet]


class Sanfona:
    """An accordion, red mother-of-pearl. Origin in its middle, keys to -X … set(M, open 0..1, bend)."""

    def __init__(self, m, name="sa"):
        r = self.root = H.empty(name)
        self.a, self.b = H.empty(name + "_a", r), H.empty(name + "_b", r)
        for e, s in ((self.a, -1), (self.b, 1)):
            bx(name + "_box", (s * 0.050, 0, 0), (0.095, 0.175, 0.400), m["pearl"], e, 0.018)
            for z in (-0.17, 0.17):
                bx(name + "_tr", (s * 0.050, 0, z), (0.099, 0.179, 0.010), m["chrome"], e, 0.003)
            for i in range(7):
                bx(name + "_gr", (s * 0.050, -0.089, -0.125 + 0.0415 * i), (0.062, 0.004, 0.016), m["blackk"], e, 0.003)
        bx(name + "_kb", (-0.112, -0.030, 0), (0.030, 0.085, 0.400), m["blackk"], self.a, 0.006)
        for i in range(19):
            bx(name + "_k", (-0.132, -0.030, -0.180 + 0.020 * i), (0.012, 0.080, 0.0185), m["ivory"], self.a, 0.002)
            if i % 7 not in (2, 6):
                bx(name + "_kk", (-0.140, -0.010, -0.170 + 0.020 * i), (0.010, 0.045, 0.010), m["blackk"], self.a, 0.002)
        for i in range(5):
            for j in range(12):
                lathe(name + "_bt", [(0.0001, 0.006), (0.0050, 0.005), (0.0058, 0.0), (0.0001, 0.0)], m["ivory"], self.b, (0, 0, 0), 10).matrix_local = tr((0.099, -0.045 + 0.020 * i, -0.140 + 0.025 * j)) @ rot(PI / 2, 4, "Y")
        self.n = 23
        k = 4
        f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(self.n - 1) for i in range(k)]
        self.bel = E.solid(name + "_bel", np.zeros((self.n * k, 3)), f, m["bell1"], r, False)
        self.bel.data.materials.append(m["bell2"])
        for i, p in enumerate(self.bel.data.polygons):
            p.material_index = (i // k) % 4 == 1
        self.straps = []

    def strap(self, m, rows):
        """rows: points of a leather strap in the local frame of the box."""
        self.straps.append(D.loft("sa_strap", rows, m["leath"], self.root, cap=False, closed=False))
        self.straps[-1].modifiers.new("t", "SOLIDIFY").thickness = 0.005

    def ends(self, op, bend=0.0):
        w = 0.030 + 0.30 * op
        A = tr((-w / 2, 0, 0)) @ rot(0.55 * bend * op, 4, "Y")
        Z = tr((w / 2, 0, 0)) @ rot(-0.55 * bend * op, 4, "Y")
        return A, Z

    def set(self, M=None, op=0.0, bend=0.4):
        self.root.matrix_world = FAR if M is None else M
        if M is None:
            return
        A, Z = self.ends(op, bend)
        self.a.matrix_local, self.b.matrix_local = A, Z
        P = []
        for j in range(self.n):
            u = j / (self.n - 1)
            q = (0.080 - 0.012 * (j % 2), 0.186 - 0.012 * (j % 2))
            for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = V3((0, sy * q[0], sz * q[1]))
                P.append((A @ c).lerp(Z @ c, u))
        self.bel.data.vertices.foreach_set("co", np.array(P, np.float32).ravel()), self.bel.data.update()


def pet_hat(m, par, at, key="straw_", k=1.0, tilt=0.06):
    """An ordinary straw hat."""
    r = UL.widehat(dict(m, coat=m["leath"]), par, at, m[key], 0.86 * k, tilt)
    return r


class Tio:
    """My uncle: sixty, a checked shirt, grey stubble and a short moustache, bareheaded with his own straw hat in his hand; the accordion on his back."""

    def __init__(self, m):
        mm = dict(m, skinm=m["oldskin"], old=m["oldskin"], shirtw=m["p_org"], band=m["leath"], brass=m["ivory"], nail=m["menail"], boot=m["leath"], sole=m["leath"])
        with quick():
            g = self.g = BL.Gent(mm, "ti", 1.05, "p_org", "jean", "greyh2", 0.0, seed=11, skirt=False)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)

        def face(v):
            v = SO.bump(v, (0.0, -0.105, -0.020), (0, 0.003, 0.0), 0.020)
            return SO.bump(v, (0.055, -0.050, -0.050), (0.004, -0.002, 0.0), 0.024)
        self.h = SO.warped(face, RU.Head, "ti_h", "gramps", dict(mm, teeth=m["ivory"]), m["oldskin"], None, m["iris"], m["greyh2"], 12, True, True)
        SO.neckless(self.h, -0.170)
        self.at = V3((0, -0.014, g.zs + 0.185))
        for s in (-1, 1):
            D.loft("ti_sh", [[(s * 0.172 + 0.066 * S(PI * j / 12) * C(a), 0.004 + 0.064 * S(PI * j / 12) * S(a), g.zs - 0.050 - 0.060 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["p_org"], g.root)
        r, P = np.random.default_rng(5), []
        for k in range(3000):                                   # the moustache
            s = r.choice((-1, 1))
            u = r.random() ** 0.8
            d = np.array((s * (0.02 + 0.30 * u), -1.0, -0.80 - 0.10 * u ** 2 + 0.035 * r.normal()))
            p = np.array(self.h.on(d / np.linalg.norm(d), 0.001))
            q = np.linspace(0, 1, 6)[:, None]
            v = np.array((s * (0.45 + 0.75 * u), -0.25 * (1 - u), -0.80 + 0.25 * u)) + 0.12 * r.normal(size=3)
            P.append(p + v / np.linalg.norm(v) * 0.0125 * q + np.array((0, -0.0040, 0)) * np.sin(np.pi * q * 0.7))
        keep, RU.SKULL = RU.SKULL, np.array((0.0, 10.0, 0.0))    # these hairs show their flat side to the front
        self.mo = RU.strands("ti_mo", np.array(P), np.full(len(P), 0.0006), m["greyh2"], self.h.head, 0.6)
        RU.SKULL = keep
        self.sa = Sanfona(m, "tsa")
        self.sa.set(tr((0, 0, 0)), 0.0)
        self.back = tr((0, 0.250, 1.090)) @ rot(PI, 4, "Z") @ rot(PI / 2, 4, "Y") @ rot(0.0, 4, "Z")
        for s in (-1, 1):                                       # two straps over his shoulders
            L = []
            for z, y, x in ((1.20, 0.165, 0.105), (1.285, 0.125, 0.108), (1.330, 0.040, 0.108), (1.310, -0.055, 0.108), (1.24, -0.128, 0.112), (1.13, -0.148, 0.126), (1.02, -0.140, 0.150), (0.97, -0.080, 0.182), (0.98, 0.02, 0.196), (1.00, 0.110, 0.178), (1.01, 0.160, 0.140)):
                L.append((s * x, y, z))
            P = curve(L, 60)
            rows = []
            for i, p in enumerate(P):
                t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
                n = V3((p.x * 0.7, p.y - 0.0, max(0, p.z - 1.24) * 4)).normalized()
                b = t.cross(n).normalized()
                rows.append([tuple(p + b * v) for v in np.linspace(-0.020, 0.020, 5)])
            D.loft("ti_strap", rows, m["leath"], g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
        self.hat = H.empty("ti_hat")
        pet_hat(m, self.hat, (0, 0, 0))
        self.eye = V3((0, 0, 1.6))
        self.hide()

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = self.hat.matrix_world = FAR
        self.sa.set(None)

    def objs(self):
        return self.g.parts() + [o for q in (self.h.root, self.sa.root) for o in fam(q) if o.type != "EMPTY"]

    def pose(self, M, face=None, hat=None, box=True, walk=None, **kw):
        """hat: a world matrix for the hat, or None (it is not shown). walk: metres walked."""
        if walk is not None:
            kw = dict(stride(walk, 1.05), **kw)
        kw.setdefault("feet", ((-0.095, 0.01, 0, 0), (0.095, -0.02, 0, 0)))
        self.g.pose(M, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.90, smile=0.2), **(face or {})))
        self.sa.set(self.g.T @ self.back if box else None, 0.0)
        self.hat.matrix_world = FAR if hat is None else hat
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


def curve(L, n):
    """A smooth line through all the points."""
    P = np.array([L[0]] + list(L) + [L[-1]], float)
    out = []
    for q in np.linspace(0, len(L) - 1.0001, n + 1):
        i, u = int(q), q - int(q)
        a, b, c, d = P[i:i + 4]
        out.append(V3(tuple(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))))
    return out


class Povo:
    """Five couples who dance. pose(t, spots, on): spots: (x, y, turn, phase) for each couple."""
    MEN = (("p_red", "jean", "straw_"), ("p_blu", "brownp", "strawd"), ("p_grn", "greyp", "straw_"), ("p_pur", "jean", "strawd"), ("p_org", "brownp", "straw_"))
    LAD = ("c_yel", "c_blu", "c_red", "c_yel", "c_blu")

    def __init__(self, m, n=4):
        sk = [D.mat(f"b_sk{i}", a, 0.5, tuple(0.82 * q for q in a), 26, 0.06) for i, a in enumerate(((0.360, 0.210, 0.130), (0.250, 0.135, 0.080), (0.420, 0.258, 0.170), (0.310, 0.175, 0.105)))]
        self.men, self.lad = [], []
        for i in range(n):
            a, b, h = self.MEN[i % 5]
            q = dict(m, skinm=sk[i % 4], old=sk[i % 4], shirtw=m[a], brass=m["ivory"], boot=m["leath"], sole=m["leath"], band=m["leath"])
            g = BL.Gent(q, f"pm{i}", 1.04 + 0.02 * (i % 3), a, b, "bhair", 0.0, 40 + i, skirt=False)
            for o in [o for o in g.head.children_recursive if o.name.startswith("l_beard")]:
                bpy.data.objects.remove(o)
            J.crop("k_crop", g.head, g.hc, m[("bhair", "greyh2", "bhair", "br_hair")[i % 4]], 6000, (0.010, 0.018), 6 + i)
            hat = pet_hat(m, g.head, tuple(g.hc + V3((0, 0.010, 0.056))), h, 0.86, 0.08)
            self.men.append((g, hat))
            lm = dict(m, sky=sk[(i + 1) % 4])
            with quick(4):
                self.lad.append(RU.Lady(f"pl{i}", lm, False, self.LAD[i % 5]))
        self.hide()

    def hide(self):
        for g, _ in self.men:
            g.hide()
        for g in self.lad:                                      # hands and arms hang on roots of their own
            g.hide()
            g.root.matrix_world = FAR

    def couple(self, i, x, y, turn, ph, t, beat=0.52, hatless=False):
        """Close hold, two steps to one side and back, slowly turning."""
        g, hat = self.men[i]
        l_ = self.lad[i]
        q = t / beat + ph
        sway = S(PI * q / 2)
        M = tr((x, y, 0)) @ rot(turn, 4, "Z") @ tr((0.075 * sway, 0.0, 0.012 * abs(S(PI * q))))
        MM = M @ tr((0, 0.155, 0))                              # he faces -Y of the pair, she +Y
        ML = M @ tr((0.03, -0.165, 0)) @ rot(PI, 4, "Z")
        st = lambda k: 0.050 * max(0, S(PI * q + k * PI))       # noqa: E731
        # his right hand is hands[0]: it goes round her; the left one is held out
        hold = M @ V3((0.47, -0.010, 1.300 + 0.025 * S(PI * q)))
        rnd = M @ V3((-0.030, -0.310, 1.120))
        M3 = M.to_3x3()
        g.pose(MM, nod=0.10, turn=0.25, tilt=0.03 * sway, roll=0.03 * sway, hands=(B.grip(rnd, M3 @ V3((0.75, -0.55, -0.10)), M3 @ V3((0.35, 0.92, 0.0))), B.grip(hold, M3 @ V3((0.35, -0.35, 0.86)), M3 @ V3((0.10, -0.95, -0.25)))),
               feet=((-0.085, 0.0, st(0), 0), (0.085, 0.0, st(1), 0)))
        for h in g.hands:
            h.set((0.30, 0.34, 0.38, 0.44), 0.25)
        s1 = M @ V3((-0.185, 0.090, 1.365))
        hs = (B.grip(hold + M3 @ V3((0.0, -0.030, 0.0)), M3 @ V3((0.30, 0.35, 0.88)), M3 @ V3((0.10, 0.95, -0.25))), B.grip(s1, M3 @ V3((0.10, 0.93, 0.20)), M3 @ V3((0.15, 0.10, -0.98))))
        l_.pose(ML, hands=hs, yaw=-0.20, nod=0.0, tilt=0.04 * sway, lids=0.85, smile=0.40, jaw=0.0)


def myhand(name, m, s, key="p_blu"):
    """My hand: a checked shirt, sleeves rolled down."""
    return KI.myhand(name, dict(m, linen=m[key]), s, key)


# ---------------------------------------------------------------- the band
class Band:
    """Six men in white on the stage, always the same six: accordion in the middle, drum, triangle, guitar, tambourine, flute.
    set(t, on, tip 0..1, who): `who` touches his brim. ripple: how much their hats move."""
    X = (-1.95, -1.20, -0.42, 0.42, 1.20, 1.95)
    TURN = (0.22, 0.12, 0.04, -0.04, -0.12, -0.22)

    def __init__(self, m, n=6):
        self.m = m
        self.men = [Boto(m, f"b{i}", 8, fine=False) for i in range(n)]
        self.sa = Sanfona(m, "bsa")
        q = self.drum = H.empty("b_drum")
        lathe("b_dr", [(0.170, -0.105), (0.176, -0.100), (0.176, 0.100), (0.170, 0.105)], m["tan"], q, n=60, cap=False)
        for z in (-0.108, 0.108):
            lathe("b_ds", [(0.0001, 0.001), (0.168, 0.001), (0.174, -0.003), (0.0001, -0.004)], m["skinh"], q, (0, 0, z), 60)
            D.tube("b_dh", [V3((C(a) * 0.180, S(a) * 0.180, z * 0.92)) for a in [2 * PI * i / 60 for i in range(61)]], 0.009, m["leath"], q)
        for i in range(12):
            a, b = 2 * PI * i / 12, 2 * PI * (i + 0.5) / 12
            D.tube("b_dc", [V3((C(a) * 0.181, S(a) * 0.181, -0.10)), V3((C(b) * 0.181, S(b) * 0.181, 0.10))], 0.0028, m["skinh"], q)
        self.sticks = [D.tube("b_stk", [V3((0, 0, -0.06)), V3((0, 0, 0.24))], 0.007, m["deckz"], None) for _ in range(2)]
        for o in self.sticks:
            lathe("b_stb", [(0.0001, -0.016), (0.014, -0.010), (0.017, 0.0), (0.014, 0.010), (0.0001, 0.016)], m["leath"], o, (0, 0, 0.245), 16)
        t_ = self.tri = H.empty("b_tri")
        D.tube("b_trt", [V3((0.012, 0, 0.0)), V3((0.095, 0, -0.165)), V3((-0.095, 0, -0.165)), V3((-0.010, 0, 0.0))], 0.0050, m["chrome"], t_)
        self.rod = D.tube("b_rod", [V3((0, 0, -0.03)), V3((0, 0, 0.20))], 0.0035, m["chrome"], None)
        g = self.gui = H.empty("b_gui")                           # a guitar: body in the xz plane, its face to -Y, the neck to +X
        rows = []
        for y in (-0.046, -0.044, 0.044, 0.046):
            k = 1.0 if abs(y) < 0.045 else 0.985
            rows.append([(x * k, y, z * k) for x, z in self._body()])
        D.loft("b_gb", rows, m["tan"], g)
        D.loft("b_gt", [[(x * k, -0.0475, z * k) for x, z in self._body()] for k in (0.96, 0.0001)], m["h_yel"], g, cap=False)
        lathe("b_gh", [(0.0001, 0), (0.044, 0), (0.044, 0.001), (0.0001, 0.001)], m["blackk"], g, n=40).matrix_local = tr((0.060, -0.0482, 0)) @ rot(PI / 2, 4, "X")
        bx("b_gn", (0.400, -0.034, 0), (0.42, 0.026, 0.050), m["leath"], g, 0.005), bx("b_gp", (0.665, -0.028, 0), (0.13, 0.020, 0.072), m["leath"], g, 0.006), bx("b_gr", (-0.090, -0.050, 0), (0.020, 0.010, 0.130), m["leath"], g, 0.003)
        for i in range(6):
            z = -0.020 + 0.008 * i
            D.tube("b_gs", [V3((-0.090, -0.056, z)), V3((0.610, -0.0500, z * 0.85))], 0.0007, m["chrome"], g)
        p = self.pan = H.empty("b_pan")
        lathe("b_ph", [(0.128, -0.020), (0.134, -0.018), (0.134, 0.018), (0.128, 0.020)], m["h_red"], p, n=50, cap=False), lathe("b_ps", [(0.0001, 0.0205), (0.130, 0.0205), (0.130, 0.019), (0.0001, 0.019)], m["skinh"], p, n=50)
        for i in range(10):
            a = 2 * PI * i / 10
            lathe("b_pj", [(0.0001, 0.003), (0.016, 0.001), (0.0001, -0.002)], m["bell2"], p, (C(a) * 0.140, S(a) * 0.140, 0), 14)
        self.flu = D.tube("b_flu", [V3((-0.07, 0, 0)), V3((0.33, 0, 0))], 0.0095, m["deckx"], None)
        self.set(0, False)

    @staticmethod
    def _body():
        out = []
        for i in range(80):
            a = 2 * PI * i / 80
            x = C(a) * 0.235
            w = 0.150 if x < -0.02 else 0.118
            waist = 1 - 0.22 * math.exp(-((x - 0.045) / 0.060) ** 2)
            out.append((x, S(a) * (w + (0.150 - 0.118) * 0.5 * (1 - math.tanh((x + 0.02) / 0.05)) * 0 + 0.0) * waist))
        return out

    def hide(self):
        self.set(0, False)

    def set(self, t, on=True, tip=0.0, who=2, ripple=0.35, look=None, smile=0.25, still=0.0):
        """still 1: they have stopped playing and look at us (they never do)."""
        if not on:
            for b in self.men:
                b.hide()
            self.sa.set(None)
            for o in (self.drum, *self.sticks, self.tri, self.rod, self.gui, self.pan, self.flu):
                o.matrix_world = FAR
            return
        bt = t / 0.52
        for i, b in enumerate(self.men):
            q = bt + 0.0
            sw = S(PI * q / 2 + 0.3 * i)
            M = tr((self.X[i], STY - 0.52 - 0.10 * (i % 2), STH)) @ rot(PI + self.TURN[i], 4, "Z") @ tr((0.018 * sw, 0, 0))
            R = M.to_3x3()
            P = lambda x, y, z: M @ V3((x, y, z))                 # noqa: E731, B023
            Dv = lambda x, y, z: R @ V3((x, y, z))                # noqa: E731, B023
            kw = dict(nod=0.06 + 0.05 * abs(S(PI * q)), turn=0.06 * sw, roll=0.02 * sw)
            cur = [((0.35, 0.40, 0.45, 0.50), 0.3)] * 2
            if i == 2:                                          # accordion on his chest
                op = 0.34 + 0.30 * S(PI * q / 2)
                X = P(0, -0.265, 1.200)
                X = tr(X) @ R.to_4x4() @ rot(0.06 * sw, 4, "Y")
                self.sa.set(X, op, 0.5)
                A, Z = self.sa.ends(op, 0.5)
                ha, hb = X @ A @ V3((-0.155, -0.035, 0.03)), X @ Z @ V3((0.130, -0.010, -0.02))
                hs = (B.grip(ha + Dv(0, 0.085, -0.06), Dv(0.05, -0.80, 0.60), Dv(1, 0.05, 0.02)), B.grip(hb + Dv(0.012, 0.085, -0.06), Dv(-0.05, -0.80, 0.60), Dv(-1, 0.05, 0.02)))
            elif i == 1:                                        # drum
                c = P(0.02, -0.330, 1.020)
                self.drum.matrix_world = tr(c) @ R.to_4x4() @ rot(PI / 2 - 0.25, 4, "Y") @ rot(0, 4, "Z")
                hs, cur = [], [((0.95, 1.0, 1.04, 1.08), 0.8)] * 2
                for s, k in ((-1, 0.0), (1, 0.5)):
                    u = abs(S(PI * (q + k))) ** 1.5
                    w = P(s * 0.330, -0.30, 1.03 + 0.10 * u)
                    a_ = Dv(-s * 0.72, -0.35, -0.10 + 0.55 * u).normalized()
                    self.sticks[0 if s < 0 else 1].matrix_world = tr(w + a_ * 0.045 + Dv(0, -0.030, 0)) @ a_.to_track_quat("Z", "Y").to_matrix().to_4x4()
                    F = (Dv(0, -0.75, 0.10) - a_ * a_.dot(Dv(0, -0.75, 0.10))).normalized()
                    hs.append(B.grip(w, F, a_.cross(F) * s))
                hs = tuple(hs)
            elif i == 3:                                        # triangle
                c = P(0.18, -0.36, 1.42)
                self.tri.matrix_world = tr(c) @ R.to_4x4() @ rot(0.15 * sw, 4, "Y")
                u = abs(S(PI * q * 2)) ** 2
                w = P(-0.115, -0.34, 1.255 + 0.02 * u)
                a_ = Dv(0.93, -0.10, 0.20 + 0.10 * u).normalized()
                self.rod.matrix_world = tr(w + a_ * 0.05 + Dv(0, -0.028, 0)) @ a_.to_track_quat("Z", "Y").to_matrix().to_4x4()
                F = (Dv(0, -0.80, 0.10) - a_ * a_.dot(Dv(0, -0.80, 0.10))).normalized()
                hs, cur = (B.grip(w, F, a_.cross(F) * -1), B.grip(c + Dv(0.015, 0.075, 0.035), Dv(-0.05, -0.92, -0.10), Dv(-0.10, 0.10, -0.98))), [((0.95, 1.0, 1.04, 1.08), 0.8), ((0.80, 0.95, 1.05, 1.10), 0.6)]
            elif i == 4:                                        # guitar
                G_ = tr(P(-0.055, -0.235, 1.075)) @ R.to_4x4() @ rot(-0.36, 4, "Y")
                self.gui.matrix_world = G_
                u = S(PI * q * 2)
                hs = (B.grip(G_ @ V3((0.045, -0.095, 0.110 + 0.02 * u)), G_.to_3x3() @ V3((0.25, 0.25, -0.93)), G_.to_3x3() @ V3((0.05, 0.96, 0.26))), B.grip(G_ @ V3((0.470, 0.035, -0.040)), G_.to_3x3() @ V3((0.10, -0.62, 0.78)), G_.to_3x3() @ V3((0.0, -0.78, -0.62)) * -1 if False else G_.to_3x3() @ V3((0.02, -0.76, -0.64))))
                cur = [((0.45, 0.50, 0.55, 0.60), 0.4), ((0.85, 0.90, 0.95, 1.0), 0.3)]
            elif i == 5:                                        # tambourine
                c = P(0.17, -0.32, 1.23)
                n = Dv(-0.90, -0.30, 0.25).normalized()
                self.pan.matrix_world = tr(c) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(0.2 * S(PI * q * 2), 4, "Z")
                u = abs(S(PI * q)) ** 2
                hs = (B.grip(P(-0.02 - 0.10 * u, -0.30, 1.15), Dv(0.55, -0.35, 0.74), Dv(0.88, -0.25, -0.40)), B.grip(c + Dv(0.035, 0.02, -0.200), Dv(-0.10, -0.12, 0.98), Dv(-0.98, 0.0, -0.10)))
                cur = [((0.12, 0.14, 0.16, 0.20), 0.2), ((0.70, 0.75, 0.80, 0.85), 0.5)]
            else:                                               # flute
                c = P(0.0, -0.135, 1.490)
                a_ = Dv(-0.93, -0.18, -0.24).normalized()
                self.flu.matrix_world = tr(c) @ a_.to_track_quat("X", "Z").to_matrix().to_4x4()
                hs = (B.grip(c + a_ * 0.250 + Dv(0.005, 0.045, -0.085), Dv(0.05, -0.35, 0.93), Dv(0.05, -0.93, -0.35) * -1 if False else Dv(0.10, -0.90, -0.30)), B.grip(c + a_ * 0.125 + Dv(0.0, -0.075, -0.075), Dv(-0.10, 0.45, 0.88), Dv(-0.05, 0.88, -0.45)))
                cur = [((0.55, 0.55, 0.55, 0.60), 0.35)] * 2
            if i == who and tip > 0:                            # two fingers to the brim
                k = float(smooth(tip))
                hat = self.men[i].h.head.matrix_world
                br = P(-0.150, -0.185, 1.650)
                up = B.grip(br + Dv(-0.055, 0.02, -0.085), Dv(0.52, -0.10, 0.85), Dv(0.82, 0.25, -0.50))
                hs = (KH.blend(hs[0], up, k), hs[1])
                cur = [(tuple(a * (1 - k) + b_ * k for a, b_ in zip(cur[0][0], (0.10, 0.14, 0.75, 0.85))), 0.4), cur[1]]
                kw["nod"] = kw["nod"] * (1 - k) + 0.16 * k
                hat = hat
            for h, (c4, th) in zip(b.g.hands, cur):
                h.set(c4, th)
            fc = dict(nod=0.0, yaw=0.0, lids=0.80, smile=smile, gaze=(0, 0))
            if look is not None:
                d = R.inverted() @ (V3(look) - P(0, 0, 1.6))
                fc["yaw"] = max(-0.6, min(0.6, math.atan2(d.x, -d.y)))
            b.pose(M, t + 0.37 * i, ripple=ripple, face=fc, hands=hs, **kw)


# ---------------------------------------------------------------- the village
def swallow(w, h, n=5):
    """A paper flag with a swallow's tail, hanging from its top edge. Returns points and faces."""
    P = [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, -h), (0, 0, -h * 0.66), (-w / 2, 0, -h)]
    return P, [(0, 1, 3), (1, 2, 3), (0, 3, 4)]


class Strings:
    """Lines of paper flags and bulbs over the floor. set(t, wind)."""

    def __init__(self, m, posts, seed=4):
        r = random.Random(seed)
        self.rows, self.bulbs = [], []
        cols = [[[], []] for _ in range(6)]
        for i, (a, b, sag) in enumerate(posts):
            a, b = V3(a), V3(b)
            e = H.empty("b_str", None, tuple((a + b) / 2))
            n = 44
            P = [a.lerp(b, u) - (a + b) / 2 + V3((0, 0, -sag * 4 * u * (1 - u))) for u in np.linspace(0, 1, n + 1)]
            D.tube("b_line", P, 0.0035, m["blackk"], e)
            L = (b - a).length
            d = (b - a).normalized()
            k = int(L / 0.235)
            V_, F, M_ = [], [], []
            for j in range(k):
                u = (j + 0.5) / k
                c = a.lerp(b, u) - (a + b) / 2 + V3((0, 0, -sag * 4 * u * (1 - u)))
                w, h = 0.170, 0.215
                tw, sw = r.uniform(-0.22, 0.22), r.uniform(-0.30, 0.30)
                x = (d + V3((0, 0, -sag * 4 * (1 - 2 * u) / L))).normalized()
                y = V3((0, 0, 1)).cross(x).normalized()
                z = (V3((0, 0, 1)) + y * sw).normalized()
                pts, fs = swallow(w, h)
                q = len(V_)
                for px, _, pz in pts:
                    V_.append(tuple(c + x * px * C(tw) + y * (px * S(tw) + 0.03 * (pz / h) ** 2 * sw) + z * pz))
                F += [tuple(q + v for v in f) for f in fs]
                M_ += [(i + j) % 6] * 3
            o = E.solid("b_flags", np.array(V_), F, m["flag0"], e, False)
            for q in range(1, 6):
                o.data.materials.append(m[f"flag{q}"])
            o.data.polygons.foreach_set("material_index", M_)
            self.rows.append((e, r.uniform(0, 6)))
            for u in (0.16, 0.39, 0.61, 0.84):                    # bulbs
                c = a.lerp(b, u) - (a + b) / 2 + V3((0, 0, -sag * 4 * u * (1 - u)))
                lathe("b_sock", [(0.0001, 0.0), (0.016, 0.0), (0.018, -0.045), (0.0001, -0.046)], m["blackk"], e, tuple(c), 14)
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=0.034)
                D.obj("b_bulb", bm, m["bulb"], e).location = tuple(c + V3((0, 0, -0.076)))
                self.bulbs.append((e, c + V3((0, 0, -0.076))))

    def set(self, t, wind=1.0):
        for e, ph in self.rows:
            e.rotation_euler = (0.050 * wind * S(1.3 * t + ph) + 0.02 * S(2.9 * t + 2 * ph), 0, 0)


def balloon(name, m, at, r=0.17, a=0, b=1):
    """A paper balloon in two colours."""
    e = H.empty(name, None, at)
    for k in range(12):
        rows = [[(C(w) * r * R, S(w) * r * R, z * r) for w in np.linspace(2 * PI * k / 12, 2 * PI * (k + 1) / 12, 4)] for z, R in ((-1.25, 0.30), (-0.9, 0.62), (-0.4, 0.93), (0.1, 1.02), (0.6, 0.86), (0.95, 0.52), (1.12, 0.10))]
        D.loft(name + "_b", rows, m[f"flag{a if k % 2 else b}"], e, cap=False, closed=False)
    D.tube(name + "_s", [V3((0, 0, r * 1.1)), V3((0, 0, r * 1.1 + 0.5))], 0.003, m["blackk"], e)
    return e


class Casa:
    """A painted plank house on stilts under a tin roof, a lit window and a lit door. Its front looks along -Y of the empty."""

    def __init__(self, m, at, turn, key, seed, w=3.6, lit=True):
        r = random.Random(seed)
        e = self.root = H.empty("ca", None, at, )
        e.rotation_euler.z = turn
        d, h, z0 = 3.0, 2.15, 0.0
        for a in (-1, 0, 1):
            for b in (0.0, d):
                lathe("ca_p", [(0.075, -3.4), (0.070, z0)], m["deckz"], e, (a * (w / 2 - 0.1), b, 0), n=12)
        bx("ca_fl", (0, d / 2 - 0.45, z0), (w + 0.3, d + 1.3, 0.09), m["deckx"], e, 0.0)
        dx, dw, dh = -w * 0.22, 0.78, 1.82
        wx, ww, wa, wb = w * 0.24, 0.80, 0.80, 1.62
        P = [(-w / 2, dx - dw / 2, 0, h), (dx - dw / 2, dx + dw / 2, dh, h), (dx + dw / 2, wx - ww / 2, 0, h), (wx - ww / 2, wx + ww / 2, 0, wa), (wx - ww / 2, wx + ww / 2, wb, h), (wx + ww / 2, w / 2, 0, h)]
        for x0, x1, a, b in P:
            bx("ca_w", ((x0 + x1) / 2, 0, z0 + 0.045 + (a + b) / 2), (x1 - x0, 0.045, b - a), m[key], e, 0.0)
        for s in (-1, 1):
            bx("ca_s", (s * w / 2, d / 2, z0 + 0.045 + h / 2), (0.045, d, h), m[key], e, 0.0)
        bx("ca_b", (0, d, z0 + 0.045 + h / 2), (w, 0.045, h), m[key], e, 0.0)
        for i in range(1, 12):                                  # the gaps between the planks
            z = z0 + 0.045 + h * i / 12
            for x0, x1, a, b in P:
                if a < z - z0 - 0.045 < b:
                    bx("ca_g", ((x0 + x1) / 2, -0.0235, z), (x1 - x0, 0.004, 0.012), m["char"], e, 0.0)
        fr = lambda x, z, sx, sz: bx("ca_f", (x, -0.030, z), (sx, 0.05, sz), m["trim_"], e, 0.004)    # noqa: E731
        for c, wd, a, b in ((dx, dw, 0.0, dh), (wx, ww, wa, wb)):
            for s in (-1, 1):
                fr(c + s * (wd / 2 + 0.035), z0 + 0.045 + (a + b) / 2, 0.07, b - a + 0.13)
            fr(c, z0 + 0.045 + b + 0.035, wd + 0.14, 0.07)
            if a:
                fr(c, z0 + 0.045 + a - 0.035, wd + 0.20, 0.07)
        if lit:
            bx("ca_in", (0, 1.4, z0 + 0.045 + h / 2), (w - 0.08, 0.02, h - 0.03), m["winl"], e, 0.0)
        for s in (-1, 1):                                       # shutters stand open
            bx("ca_sh", (wx + s * (ww / 2 + 0.24), -0.055, z0 + 0.045 + (wa + wb) / 2), (0.40, 0.025, wb - wa + 0.02), m["trim_"], e, 0.003, (0, 0, s * r.uniform(-0.25, 0.0)))
        for s in (-1, 1):                                       # tin roof in two halves, corrugated
            rows = []
            for v in np.linspace(0, 1, 5):
                rows.append([(-w / 2 - 0.25 + (w + 0.5) * u, d / 2 + s * (d / 2 + (0.75 if s < 0 else 0.35)) * v, z0 + 0.045 + h + 0.95 * (1 - v) + 0.016 * S(2 * PI * u * (w + 0.5) / 0.14) - 0.05 * v) for u in np.linspace(0, 1, int(w * 60))])
            D.loft("ca_r", rows, m["tin"], e, cap=False, closed=False)
        g = [(-w / 2, 0.0, h), (-w / 2, d, h), (-w / 2, d / 2, h + 0.93)]
        for s in (-1, 1):
            E.solid("ca_ga", np.array([(s * w / 2, y, z0 + 0.045 + z) for _, y, z in g]), [(0, 1, 2)], m[key], e, False)


class Aldeia:
    """The floor, the pier, the stage, houses, boats, forest, the river. Everything stands still but the flags.
    set(t, cam, wind, stars)."""

    def __init__(self, m, rng):
        self.m = m
        KH.boards("b_floor", -DX, DX, DY0, DY1, 0.0, 0.165, m["decky"], seed=3, thick=0.045, gd=0.007)
        KH.boards("b_pier", -PX, PX, 0.0, PY, 0.0, 0.170, m["decky"], seed=5, thick=0.045, gd=0.008)
        for y in np.arange(DY0 + 0.3, DY1, 1.35):
            bx("b_beam", (0, y, -0.12), (2 * DX, 0.12, 0.14), m["deckx"], None, 0.0)
        for y in np.arange(0.8, PY, 1.7):
            bx("b_beam", (0, y, -0.10), (2 * PX + 0.1, 0.11, 0.11), m["deckx"], None, 0.0)
            for s in (-1, 1):
                lathe("b_pile", [(0.070, -2.2), (0.066, 0.02), (0.0001, 0.025)], m["deckz"], None, (s * (PX + 0.06), float(y), 0.0), 16)
        for s in (-1, 1):                                       # two taller posts at the very end, with rope
            lathe("b_mast", [(0.075, -2.4), (0.070, 0.92), (0.055, 0.98), (0.0001, 0.985)], m["deckz"], None, (s * (PX + 0.02), PY - 0.05, 0.0), 20)
            for i in range(4):
                D.tube("b_rope", [V3((s * (PX + 0.02) + C(a) * 0.082, PY - 0.05 + S(a) * 0.082, 0.55 + 0.022 * i + 0.022 * a / 2 / PI)) for a in np.linspace(0, 2 * PI, 30)], 0.011, m["straw_"], None)
        for x in (-DX + 0.1, 0.0, DX - 0.1):
            for y in np.arange(DY0 + 0.2, DY1 + 0.1, 2.0):
                lathe("b_pile", [(0.085, -3.0), (0.080, -0.05)], m["deckz"], None, (x, float(y), 0.0), 14)
        # corner posts, a rail along both sides
        self.posts = [(-DX + 0.12, -0.12), (DX - 0.12, -0.12), (-DX + 0.12, -4.0), (DX - 0.12, -4.0), (-DX + 0.12, STY - 0.05), (DX - 0.12, STY - 0.05)]
        for x, y in self.posts:
            lathe("b_post", [(0.060, -0.05), (0.050, 3.25), (0.0001, 3.26)], m["deckz"], None, (x, y, 0.0), 18)
            for i in range(26):                                 # twisted with paper ribbon
                a = i * 0.55
                bx("b_rib", (x + C(a) * 0.058, y + S(a) * 0.058, 0.5 + i * 0.105), (0.05, 0.05, 0.055), m[f"flag{(i // 3) % 6}"], None, 0.0, (0, 0.5, a))
        for s in (-1, 1):
            for z in (0.48, 0.90):
                bx("b_rail", (s * (DX - 0.08), (STY - 0.3) / 2, z), (0.045, -STY - 0.3, 0.075), m["decky"], None, 0.006)
        for x0, x1 in ((-DX + 0.1, -PX - 0.15), (PX + 0.15, DX - 0.1)):
            for z in (0.48, 0.90):
                bx("b_rail", ((x0 + x1) / 2, -0.10, z), (x1 - x0, 0.045, 0.075), m["deckx"], None, 0.006)
            lathe("b_post", [(0.050, -0.05), (0.046, 0.98), (0.0001, 0.985)], m["deckz"], None, (x1 if x0 < 0 else x0, -0.10, 0.0), 16)
        # the gate to the pier
        for s in (-1, 1):
            lathe("b_post", [(0.050, -0.05), (0.044, 2.55), (0.0001, 2.56)], m["deckz"], None, (s * (PX + 0.15), -0.10, 0.0), 16)
        self.gate = Strings(m, [((-PX - 0.15, -0.10, 2.50), (PX + 0.15, -0.10, 2.50), 0.10)], 9)
        # flags from side to side and along
        p = self.posts
        z = 3.18
        L = [((-DX + 0.12, y, z), (DX - 0.12, y, z), 0.34) for y in (-0.12, -2.05, -4.0, -5.6)]
        L += [((-DX + 0.12, -0.12, z), (DX - 0.12, -4.0, z), 0.30), ((DX - 0.12, -2.05, z), (-DX + 0.12, -5.6, z), 0.30)]
        self.str = Strings(m, L, 4)
        self.bal = [balloon("b_bal", m, q, 0.17, a, b) for q, a, b in (((-2.2, -3.1, 2.62), 1, 0), ((1.9, -1.5, 2.66), 5, 2), ((2.4, -4.9, 2.60), 1, 3), ((-1.3, -5.2, 2.70), 4, 1))]
        # the stage
        bx("b_stage", (0, STY - 0.80, STH / 2), (4.9, 1.60, STH - 0.03), m["deckx"], None, 0.004)
        KH.boards("b_stfl", -2.45, 2.45, STY - 1.62, STY + 0.04, STH, 0.16, m["decky"], seed=8, thick=0.03, gd=0.006)
        rows = []
        for v in np.linspace(0, 1, 16):                         # flowered cloth behind them
            rows.append([(-2.5 + 5.0 * u, STY - 1.62 + 0.035 * S(u * 46) * (0.4 + 0.6 * v), STH + 2.75 * (1 - v) - 0.10 * S(PI * u * 4) ** 2 * (1 - v)) for u in np.linspace(0, 1, 150)])
        D.loft("b_back", rows, m["c_yel"], None, cap=False, closed=False)
        for s in (-1, 1):
            lathe("b_post", [(0.050, 0), (0.044, 3.25), (0.0001, 3.26)], m["deckz"], None, (s * 2.52, STY - 1.62, 0.0), 16)
        bx("b_rail", (0, STY - 1.62, 3.17), (5.1, 0.05, 0.05), m["deckx"], None, 0.004)
        rows = [[(-2.45 + 4.9 * u, STY + 0.05 + 0.012 * S(u * 70), STH - 0.02 - (0.30 + 0.05 * abs(S(u * 38))) * v) for u in np.linspace(0, 1, 180)] for v in np.linspace(0, 1, 5)]
        D.loft("b_front", rows, m["c_red"], None, cap=False, closed=False)
        # the fire: logs stacked in a square on a box of clay
        x, y = self.fire_at = (3.05, -2.55)
        bx("b_fbox", (x, y, 0.06), (1.35, 1.35, 0.14), m["clay_"], None, 0.02)
        r = random.Random(2)
        for i in range(8):
            for s in (-1, 1):
                q = 0.40 - 0.018 * i
                a, b = ((x - q - 0.12, y + s * q, 0.20 + 0.105 * i), (x + q + 0.12, y + s * q, 0.20 + 0.105 * i)) if i % 2 else ((x + s * q, y - q - 0.12, 0.20 + 0.105 * i), (x + s * q, y + q + 0.12, 0.20 + 0.105 * i))
                HO_log("b_log", a, b, r.uniform(0.046, 0.058), m["char"] if i > 4 else m["deckz"], i * 2 + s)
        # houses, boats, forest
        for at, tn, k, sd, w in (((-7.4, -6.6, 0.15), PI / 2 + 0.10, "h_blu", 1, 3.8), ((7.6, -7.2, 0.15), -PI / 2 - 0.12, "h_red", 2, 3.8), ((-6.0, -12.4, 0.15), PI - 0.30, "h_yel", 3, 4.2), ((5.4, -12.8, 0.15), PI + 0.22, "h_grn", 4, 4.0), ((-10.6, 0.8, 0.10), PI / 2 + 0.35, "h_yel", 5, 3.6), ((11.2, 0.2, 0.10), -PI / 2 - 0.40, "h_blu", 6, 3.6), ((-0.4, -14.6, 0.15), PI, "h_red", 7, 3.8)):
            Casa(m, at, tn, k, sd, w)
        for a, b in (((-DX, -6.4), (-7.2, -6.6)), ((DX, -7.0), (7.4, -7.2)), ((-1.0, DY0), (-0.6, -14.4)), ((-6.6, -8.2), (-10.2, -0.4))):    # walkways
            d = V3((b[0] - a[0], b[1] - a[1], 0))
            e = H.empty("b_walk", None, (a[0], a[1], -0.02))
            e.rotation_euler.z = math.atan2(d.y, d.x) - PI / 2
            KH.boards("b_wk", -0.45, 0.45, 0, d.length, 0.0, 0.18, m["decky"], e, seed=12, thick=0.04, gd=0.008)
        self.boats = []
        for x, y, a in ((-2.6, 2.2, 1.45), (-3.4, 5.0, 1.62), (2.9, 1.7, -1.50), (-6.2, 3.2, 0.7), (6.6, 3.4, -0.9)):
            q = KH.Boat(m)
            self.boats.append((q, x, y, a, r.uniform(0, 6)))
        wm, self.W, self.rip = KH.water("b_water", 0.028)
        V.grid("b_river", 2, 2, lambda u, v: (-300 + 600 * u, -120 + 520 * v, WZ + 0 * u), wm)
        bk = m["bankk"] = D.mat("b_bank", (0.030, 0.034, 0.020), 1.0, (0.018, 0.022, 0.012), 3, 0.6)
        V.grid("b_shore", 160, 30, lambda u, v: (-70 + 140 * u, -15.5 - 60 * v, WZ - 0.4 + 2.2 * np.clip(v * 7, 0, 1) + 0.15 * np.sin(u * 60) * v), bk)
        self._forest(m, rng)
        m["moon"] = m.get("moon") or V.emit("b_moon", (0.80, 0.88, 1.0), 3.0)[0]
        self.moon = CN.Moon(m)
        self.stars = CN.stars(5, 900)

    def _forest(self, m, rng):
        """The far bank: a black wall of crowns with palms standing over it; and the same behind the village."""
        far = m["farw"] = D.mat("b_farw", (0.014, 0.026, 0.020), 1.0, (0.008, 0.015, 0.012), 0.6, 0.5)
        r = np.random.default_rng(6)
        for y0, h0, seed, nx in ((92.0, 9.0, 1, 900), (84.0, 6.5, 2, 900)):
            X = np.linspace(-170, 170, nx)
            H_ = h0 + 2.4 * np.array([noise.noise((x * 0.045, seed, 0)) for x in X]) + 1.5 * np.array([abs(noise.noise((x * 0.23, seed, 3))) for x in X]) + 0.5 * r.random(nx)
            rows = [[(x, y0 - 3.0 * (1 - v), WZ - 0.3 + (h + 0.3) * v) for x, h in zip(X, H_)] for v in (0.0, 0.35, 0.8, 1.0)]
            D.loft("b_far", rows, far, None, cap=False, closed=False)
        q = B.palm_mesh(random.Random(3), (m["palmt"], m["palml"]), 8.5, 0.10)
        W_ = [(x, y, WZ, s, a) for x, y, s, a in ((-10.5, -12.0, 1.0, 0.3), (10.4, -11.0, 1.1, 2.1), (-3.2, -17.0, 1.15, 4.0), (3.4, -16.4, 0.95, 5.2), (-14.0, -5.0, 1.05, 1.2), (14.6, -5.6, 1.0, 3.3), (-8.4, -16.5, 1.25, 2.6), (8.0, -17.5, 1.2, 0.9))]
        for x in (-62, -38, -21, -7, 9, 26, 44, 70):
            W_.append((x + 3 * S(x), 80.0, WZ + 1.0, 1.35 + 0.2 * S(2.0 * x), x * 1.7))
        import wheat
        wheat.scatter("b_palms", q, W_)

    def set(self, t, cam, wind=1.0, moon=(0.18, 1.0, 0.24), stars=0.8):
        self.str.set(t, wind), self.gate.set(t + 3, 0.6 * wind)
        for i, e in enumerate(self.bal):
            e.rotation_euler = (0.06 * wind * S(1.1 * t + i), 0.05 * wind * S(1.4 * t + 2 * i), 0.3 * S(0.4 * t + i))
        for q, x, y, a, ph in self.boats:
            q.set(tr((x, y, WZ + 0.02 * S(0.9 * t + ph))) @ rot(a + 0.02 * S(0.5 * t + ph), 4, "Z") @ rot(0.03 * S(1.1 * t + ph), 4, "Y"))
        self.W.default_value = 0.35 * t
        c = cam.translation
        self.stars.location = c
        d = V3(moon).normalized()
        self.moon.set(c, d, 0.030, 0.30)


def HO_log(name, a, b, r, m, seed):
    import hollow
    return hollow.log(name, a, b, r, m, seed)


# ---------------------------------------------------------------- what the river does, and the lights
class Boil:
    """The river closes over something: rings that run outwards, and drops for a splash. at: x, y. set(s seconds after it, big 0..1)."""

    def __init__(self, m, name="bo_r", n=900, rings=4, wide=2.6):
        wm = bpy.data.materials.get("b_water") or m.get("ringw")   # the river itself, otherwise the patch shows
        if wm is None:
            wm = m["ringw"] = Q.gloss(D.mat("b_ringw", (0.020, 0.030, 0.036), 0.06, (0.012, 0.020, 0.026), 8), 0.05, 0.9)
        dm = m["dropw"] = m.get("dropw") or Q.gloss(D.mat("b_dropw", (0.340, 0.400, 0.440), 0.05, (0.24, 0.30, 0.34), 8), 0.05, 0.9)
        self.wide, self.nr, self.na = wide, 90, 96
        r, a = np.meshgrid(np.linspace(0.02, 1, self.nr), 2 * np.pi * np.arange(self.na) / self.na, indexing="ij")
        self.r, self.a, self.k = r, a, rings
        na = self.na
        f = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(self.nr - 1) for i in range(na)]
        self.o = E.solid(name, np.zeros((self.nr * na, 3)), f, wm, None)
        g = np.random.default_rng(4)
        self.n = n
        b, up = g.uniform(0, 6.28, n), 0.7 + 2.5 * g.random(n) ** 1.7
        out = g.uniform(0.25, 1.0, n) * (1.35 - up * 0.30)
        self.v = np.stack([out * np.cos(b), out * np.sin(b), up], 1)
        self.d = g.uniform(0, 0.12, n)
        self.p = E.Specks(name + "d", n, dm, 0.0065, 3, 1.0)
        self.set(None)

    def set(self, s, at=(0, 0), big=1.0, drops=1.0):
        if s is None or s < 0:
            self.o.matrix_world = FAR
            return self.p.set(None)
        self.o.matrix_world = tr((0, 0, WZ + 0.004))
        R = self.r * self.wide
        z = 0 * R
        for i in range(self.k):                                 # rings, one after the other
            q = s - 0.28 * i
            if q > 0:
                c = 0.10 + 0.62 * q
                w = 0.050 + 0.030 * q
                z += 0.034 * big * math.exp(-0.75 * q) * np.cos((R - c) / w * 1.6) * np.exp(-((R - c) / w) ** 2)
        z *= np.clip((1 - self.r) * 5, 0, 1)
        P = np.stack([at[0] + R * np.cos(self.a), at[1] + R * np.sin(self.a), z], -1).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()), self.o.data.update()
        if s > 1.3 or drops <= 0:
            return self.p.set(None)
        T = np.maximum(0, s - self.d)[:, None]
        P = np.array((at[0], at[1], WZ)) + self.v * T * drops + np.array((0, 0, -4.9)) * T * T
        P[(P[:, 2] < WZ) | (T[:, 0] <= 0), 2] = -300
        self.p.set(P, 0.0)


class Dorso:
    """A pink back that rolls over once: out of the water, round, and under again. set(at, heading, u 0..1)."""

    def __init__(self, m):
        n, k = 90, 48
        rows = []
        for i in range(n):                                      # a long body along Y, its back up; bent into an arc when it is placed
            u = i / (n - 1)
            w = float(np.interp(u, (0, 0.10, 0.30, 0.55, 0.80, 1.0), (0.05, 0.17, 0.235, 0.225, 0.12, 0.035)))
            rows.append([(C(a) * w, 0.0, S(a) * w * 1.05 + 0.085 * math.exp(-((u - 0.56) / 0.13) ** 2) * max(0, S(a)) ** 10) for a in [2 * PI * j / k for j in range(k)]])
        self.R = np.array(rows)
        self.n, self.k = n, k
        self.o = D.loft("b_dorso", rows, m["dolph"], None)
        self.set()

    def set(self, at=None, head=0.0, u=0.0):
        if at is None or not 0 < u < 1:
            self.o.matrix_world = FAR
            return
        L, rad = 2.3, 0.80
        P = self.R.copy()
        a = (np.linspace(0, 1, self.n) - 0.5) * L / rad + (0.5 - u) * 2.4 * 1.45
        r = rad + P[:, :, 2]
        y, z = np.sin(a)[:, None] * r, np.cos(a)[:, None] * r - rad
        Q_ = np.stack([P[:, :, 0], y, z], -1).reshape(-1, 3)
        co = np.zeros((len(self.o.data.vertices), 3))
        co[:len(Q_)] = Q_
        self.o.data.vertices.foreach_set("co", co.astype(np.float32).ravel()), self.o.data.update()
        self.o.matrix_world = tr((at[0], at[1], WZ - 0.02)) @ rot(head, 4, "Z")


class Luz:
    """The light of the party: four warm lamps in the strings, the fire with its flames and sparks. set(t, cam, k, fire)."""
    AT = ((-2.1, -2.4), (2.0, -2.2), (-2.0, -5.5), (2.0, -5.5))

    def __init__(self, m, sc, fire_at):
        self.p = [BZ.lamp(f"b_party{i}", "POINT", (1.0, 0.66, 0.34), 0.0, 0.25) for i in range(4)]
        for o, (x, y) in zip(self.p, self.AT):
            o.location = (x, y, 2.92)
        self.at = fire_at
        self.f = QL.Fire(m, 26, sc, 9)
        r = random.Random(3)
        self.s = [(r.uniform(-0.27, 0.27), r.uniform(-0.27, 0.27), r.uniform(0.25, 0.95), r.uniform(0.55, 1.15)) for _ in range(26)]
        self.sp = E.Specks("b_spark", 60, V.emit("b_sparkm", (1.0, 0.42, 0.08), 7.0)[0], 0.006, 3, 1.0)
        g = np.random.default_rng(8)
        self.q = g.random((60, 4))

    def set(self, t, cam, k=1.0, fire=1.0, e=50.0):
        for i, o in enumerate(self.p):
            o.data.energy = e * k * (1 + 0.03 * S(3.1 * t + i))
        x, y = self.at
        if fire <= 0:
            self.f.set([], t, cam, 0, 0)
            return self.sp.set(None)
        self.f.set([(x + a, y + b, 0.20 + z * 0.75, s * (0.85 + 0.15 * S(5 * t + 9 * a)), fire) for a, b, z, s in self.s], t, cam, 95 * fire, 0.5)
        u = (self.q[:, 0] + t * (0.22 + 0.20 * self.q[:, 1])) % 1.0
        P = np.stack([x + (self.q[:, 2] - 0.5) * 0.7 + 0.5 * u * np.sin(3 * t * 0.6 + 9 * self.q[:, 3]), y + (self.q[:, 3] - 0.5) * 0.7 + 0.3 * u * np.cos(2 * t + 7 * self.q[:, 2]), 0.9 + 3.6 * u], 1)
        self.sp.set(P, 0.0)


class Sopro:
    """His breath: a short plume of fine drops out of the top of his head. set(cam, at, dir, s seconds after it opens)."""

    def __init__(self, m):
        self.p = E.Puffs("b_sopro", 8, True)
        g = np.random.default_rng(2)
        n = 420
        self.v = np.stack([g.normal(0, 0.20, n), g.normal(0, 0.20, n), 0.75 + 0.75 * g.random(n)], 1)
        self.d = g.uniform(0, 0.34, n)
        self.s = E.Specks("b_soprod", n, m.get("dropw") or Q.gloss(D.mat("b_dropw", (0.340, 0.400, 0.440), 0.05), 0.05, 0.9), 0.0016, 3, 1.0)

    def set(self, cam=None, at=None, n=(0, 0, 1), s=None):
        if at is None or s is None or s <= 0 or s > 1.5:
            for k in range(8):
                self.p.set(k, (0, 0, -300), cam or (0, 0, 0), 0.1, 0.0, (1, 1, 1), 0.0)
            return self.s.set(None)
        A, N_ = V3(at), V3(n).normalized()
        for k in range(8):
            q = s - 0.045 * k
            u = max(0.0, min(1.0, q / 0.85))
            p = A + N_ * (0.03 + 0.26 * (1 - (1 - u) ** 2.2)) + V3((0.02 * S(5 * k), 0.02 * C(7 * k), 0.0)) * u
            self.p.set(k, tuple(p), cam, 0.030 + 0.105 * u, 0.0 if q <= 0 else 0.26 * (1 - u) ** 1.3 * min(1, q / 0.05), (0.62, 0.70, 0.76), 0.4 * k + s)
        R = N_.to_track_quat("Z", "Y").to_matrix()
        T = np.maximum(0, s - self.d)[:, None]
        P = np.array(A) + (self.v @ np.array(R).T) * T * np.exp(-1.2 * T) + np.array((0, 0, -2.6)) * T * T
        P[(T[:, 0] <= 0) | (T[:, 0] > 0.75), 2] = -300
        self.s.set(P, 0.0)


class Rastro:
    """Wet marks on the boards where he stepped: not quite the shape of a shoe. A list of (x, y, turn, side, strength)."""

    def __init__(self, m, items):
        import mere
        wm = mere._wet("b_wet", (0.030, 0.022, 0.016), 0.80)
        for i, (x, y, a, s, k) in enumerate(items):
            e = H.empty("b_mark", None, (x, y, 0.0028))
            e.rotation_euler.z = a
            r = random.Random(i)
            for (cx, cy, rx, ry) in ((0.004 * s, -0.085, 0.050, 0.078), (0.002 * s, 0.035, 0.040, 0.062), (0.0, 0.125, 0.052, 0.022)):
                P = [(cx + C(b) * rx * k * (1 + 0.14 * S(3 * b + i) + 0.06 * S(7 * b)), cy + S(b) * ry * k * (1 + 0.12 * S(2 * b + 2 * i)), 0) for b in [2 * PI * q / 40 for q in range(40)]]
                E.solid("b_mk", np.array([(cx, cy, 0.0004)] + P), [(0, 1 + q, 1 + (q + 1) % 40) for q in range(40)], wm, e)
            for _ in range(5):                                  # drops beside it
                b, q, z = r.uniform(0, 6.28), r.uniform(0.09, 0.20), r.uniform(0.006, 0.015)
                E.solid("b_mk", np.array([(C(b) * q + C(g) * z, S(b) * q + S(g) * z, 0) for g in [2 * PI * j / 16 for j in range(16)]]), [tuple(range(16))], wm, e)


# ---------------------------------------------------------------- two who dance: him and my sister
def lead(bo, mo, M, t, beat=0.52, gap=0.195, ripple=0.4, his=None, hers=None, out=1.0, sway=1.0, lady=False, **kw):
    """Close hold. M: the middle between them on the floor; he looks along -Y of it, she at him. Returns the place of their joined hands."""
    q = t / beat
    s = S(PI * q / 2) * sway
    M = M @ tr((0.060 * s, 0, 0.010 * abs(S(PI * q)) * sway))
    R = M.to_3x3()
    Dv = lambda x, y, z: R @ V3((x, y, z))                        # noqa: E731
    hold_ = M @ V3((0.44 * out + 0.04, -0.015, 1.300 + 0.02 * S(PI * q) * sway))
    step = lambda k: 0.045 * max(0, S(PI * q + k * PI)) * sway    # noqa: E731
    rnd = M @ V3((-0.045, -gap - 0.155, 1.115))
    h = (B.grip(rnd, Dv(0.78, -0.50, -0.10), Dv(0.35, 0.92, 0.0)), B.grip(hold_, Dv(0.35, -0.35, 0.86), Dv(0.10, -0.95, -0.25)))
    for a in bo.g.hands:
        a.set((0.24, 0.28, 0.32, 0.38), 0.25)
    bo.pose(M @ tr((0, gap, 0)), t, ripple=ripple, face=his, hands=h, feet=((-0.090, 0.0, step(0), 0), (0.090, 0.0, step(1), 0)), roll=0.025 * s, **kw)
    ML = M @ tr((0.02, -gap - 0.015, 0)) @ rot(PI, 4, "Z")
    s1 = M @ V3((-0.200, gap - 0.070, 1.385))
    if lady:                                                    # one of the neighbours
        mo.pose(ML, hands=(B.grip(hold_ + Dv(-0.01, -0.034, 0.0), Dv(0.30, 0.35, 0.88), Dv(0.10, 0.95, -0.25)), B.grip(s1, Dv(0.12, 0.93, 0.14), Dv(0.10, 0.10, -0.98))), **(hers or {}))
        return hold_
    for a in mo.arms:
        a.h.set((0.24, 0.28, 0.32, 0.36), 0.22)
    mo.pose(ML, sit=False, lean=0.0, hands=(B.grip(hold_ + Dv(-0.01, -0.034, 0.0), Dv(0.30, 0.35, 0.88), Dv(0.10, 0.95, -0.25)), B.grip(s1, Dv(0.12, 0.93, 0.14), Dv(0.10, 0.10, -0.98))),
            hint=((-0.6, 0.3, -0.7), (0.6, 0.1, -0.75)), **(hers or {}))
    return hold_


# ---------------------------------------------------------------- three men at the entrance, close enough to see who they are
class Cabeca(BotoHead):
    """Short hair combed back, no secret in it."""
    RAD, MANY = 1e-4, 9000
    LINE = (0.58, 0.56, 0.42, 0.10, 0.04, 0.30, 0.04, -0.32, -0.42)


class Homem:
    """A man of the village with a sculpted face. pose(M, face, hat=True (on his head) | matrix | None, **pose keywords)."""

    def __init__(self, m, name, k, skin, shirt, trous, hair, sculpt="deacon", warp=(), key="straw_", seed=21, beard=0):
        self.k = k
        sk = D.mat(name + "_skin", skin, 0.5, tuple(0.82 * q for q in skin), 26, 0.06)
        mm = dict(m, skinm=sk, old=sk, shirtw=m[shirt], band=m["leath"], brass=m["ivory"], nail=m["menail"], boot=m["leath"], sole=m["leath"])
        with quick():
            g = self.g = BL.Gent(mm, name, k, shirt, trous, "bhair", 0.0, seed=seed, skirt=False)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)

        def face(v):
            for at, by, r in warp:
                v = SO.bump(v, at, by, r)
            return v
        old = sculpt == "gramps"
        self.h = SO.warped(face, RU.Head if old else Cabeca, name + "_h", sculpt, dict(mm, teeth=m["ivory"]), sk, None, m["iris"], m[hair], seed, old, True)
        SO.neckless(self.h, -0.170)
        self.at = V3((0, -0.014, g.zs + 0.185))
        for s in (-1, 1):
            D.loft(name + "_sh", [[(s * 0.172 + 0.066 * S(PI * j / 12) * C(a), 0.004 + 0.064 * S(PI * j / 12) * S(a), g.zs - 0.050 - 0.060 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m[shirt], g.root)
        if beard:                                               # a few days without a razor
            r, P = np.random.default_rng(seed), []
            for _ in range(beard):
                a, e = r.normal() * 0.62, r.uniform(-1.05, -0.42)
                if abs(a) > 1.35 or (abs(a) < 0.30 and -0.80 < e < -0.60):
                    continue
                p = np.array(self.h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.0006))
                v = np.array((S(a) * 0.5, -0.5, -0.8)) + 0.25 * r.normal(size=3)
                P.append(p + v / np.linalg.norm(v) * 0.0055 * np.linspace(0, 1, 4)[:, None])
            RU.strands(name + "_be", np.array(P), np.full(len(P), 0.00045), m[hair], self.h.head, 0.6)
        self.hat = H.empty(name + "_hat")
        rows = []
        for q, z in ((0.004, 0.106), (0.045, 0.104), (0.068, 0.094), (0.080, 0.070), (0.0865, 0.020), (0.0895, 0.004), (0.100, -0.001), (0.130, -0.002), (0.158, 0.006), (0.167, 0.012), (0.166, 0.008), (0.130, -0.006), (0.090, -0.005), (0.0850, 0.004), (0.0820, 0.040)):
            rows.append([(C(a) * q, S(a) * q * 1.12, z + 0.012 * C(2 * a) * max(0, q - 0.09) / 0.08) for a in [2 * PI * i / 72 for i in range(72)]])
        D.loft(name + "_hs", rows, m[key], self.hat, cap=False)
        D.loft(name + "_hb", [[(C(a) * q, S(a) * q * 1.12, z) for a in [2 * PI * i / 72 for i in range(72)]] for q, z in ((0.0905, 0.006), (0.0915, 0.009), (0.0892, 0.026), (0.0872, 0.028))], m["leath"], self.hat, cap=False)
        self.eye = V3((0, 0, 1.6))
        self.hide()

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = self.hat.matrix_world = FAR

    def objs(self):
        return self.g.parts() + [o for q in (self.h.root, self.hat) for o in fam(q) if o.type != "EMPTY"]

    def crown(self):
        return self.h.head.matrix_world @ tr((0, 0.016, 0.076)) @ rot(0.10, 4, "X")

    def pose(self, M, face=None, hat=True, **kw):
        kw.setdefault("feet", ((-0.095, 0.01, 0, 0), (0.095, -0.02, 0, 0)))
        self.g.pose(M, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.92, smile=0.25), **(face or {})))
        bpy.context.view_layer.update()
        self.hat.matrix_world = FAR if hat is None else self.crown() if hat is True else hat
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


def homens(m):
    """The three of them: a young one, an old one, a tall one."""
    return [Homem(m, "h1", 1.06, (0.350, 0.200, 0.125), "p_red", "jean", "bhair", "deacon", (((0.055, -0.045, -0.055), (0.004, -0.001, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, 0.003, 0.001), 0.018)), "straw_", 21),
            Homem(m, "h2", 1.02, (0.270, 0.150, 0.092), "p_blu", "brownp", "greyh2", "gramps", (((0.0, -0.105, -0.020), (0, 0.004, 0.0), 0.020), ((0.050, -0.055, -0.045), (0.005, -0.003, 0.0), 0.026)), "strawd", 22),
            Homem(m, "h3", 1.09, (0.410, 0.250, 0.165), "p_grn", "greyp", "br_hair", "deacon", (((0.050, -0.060, -0.045), (0.006, -0.002, 0.0), 0.028), ((0.0, -0.100, -0.030), (0, -0.002, -0.002), 0.016)), "straw_", 23)]

"""EP73: a flat coast below the level of the sea. A straight road on a dam, ditches full of water, flooded rice, palms with ringed trunks; my aunt's yellow taxi;
somebody whose legs look like two of those trunks and who only wants to look at the moon; a house on stilts with a round lamp in the window."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gott as GT
import hag as H
import hunan as HU
import khlong as KH
import marche as MC
import nightcar as N
import ruban as RU
import school as SL
import station as Q
import umi as U
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
RW = 2.60                                                       # half the road
FX = 2.95                                                       # his feet stand at x = +-FX
WL = -0.66                                                      # the water in the ditches and between the rice
HX, HY, HF = -19.0, 92.0, 2.05                                  # the house: the middle of its window wall, and its floor


# ---------------------------------------------------------------- materials
def ringed(name, a, b, dark, every=0.36, axis="Z"):
    """The bark of a palm: pale, a dark ring at every scar of a leaf, fine cracks along the trunk."""
    m = D.mat(name, a, 0.92, b, 1.6, 0.35)
    nt = m.node_tree
    Nn, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    tc, sx, no, ad, md, rp, mx, n2, mp, bu = Nn("TexCoord"), Nn("SeparateXYZ"), Nn("TexNoise"), Nn("Math"), Nn("Math"), Nn("ValToRGB"), Nn("MixRGB"), Nn("TexNoise"), Nn("Mapping"), Nn("Bump")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 3
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.42
    md.operation, md.inputs[1].default_value = "PINGPONG", every / 2
    ln(tc.outputs["Object"], sx.inputs[0]), ln(tc.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], ad.inputs[0]), ln(sx.outputs[axis], ad.inputs[2]), ln(ad.outputs[0], md.inputs[0])
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.018, 0.075
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.56, 0.54, 0.50, 1), (1, 1, 1, 1)
    ln(md.outputs[0], rp.inputs["Fac"])
    mx.blend_type, mx.inputs["Fac"].default_value = "MULTIPLY", 1.0
    mp.inputs["Scale"].default_value = (9.0, 9.0, 0.7)
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 3.2, 5
    ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], n2.inputs["Vector"])
    m2, r2 = Nn("MixRGB"), Nn("MapRange")
    r2.inputs["From Min"].default_value, r2.inputs["From Max"].default_value = 0.30, 0.56
    m2.inputs["Color1"].default_value = (*dark, 1)
    ln(n2.outputs["Fac"], r2.inputs["Value"]), ln(r2.outputs["Result"], m2.inputs["Fac"]), ln(src, m2.inputs["Color2"])
    dm = Nn("HueSaturation")
    dm.name = "dim"
    ln(m2.outputs["Color"], mx.inputs["Color1"]), ln(rp.outputs["Color"], mx.inputs["Color2"]), ln(mx.outputs["Color"], dm.inputs["Color"]), ln(dm.outputs["Color"], p.inputs["Base Color"])
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.55, 0.03
    a2 = Nn("Math")
    a2.operation, a2.inputs[1].default_value = "MULTIPLY_ADD", 0.45
    ln(n2.outputs["Fac"], a2.inputs[0]), ln(rp.outputs["Color"], a2.inputs[2]), ln(a2.outputs[0], bu.inputs["Height"]), ln(bu.outputs["Normal"], p.inputs["Normal"])
    return m


def moonmat(name, e=1.0, tint=(0.93, 0.95, 1.0), eye=False, seed=0.0):
    """The face of the moon, as light: pale, with grey seas. eye: there is a ring in it, and in the middle of the ring a round grey crater. Returns (material, strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    Nn, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tc, no, mr, mx, em, ou, of = Nn("TexCoord"), Nn("TexNoise"), Nn("MapRange"), Nn("MixRGB"), Nn("Emission"), Nn("OutputMaterial"), Nn("VectorMath")
    of.operation, of.inputs[1].default_value = "ADD", (seed, seed * 0.7, 0)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = 1.35, 4, 0.55
    ln(tc.outputs["Object"], of.inputs[0]), ln(of.outputs[0], no.inputs["Vector"])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.44, 0.56
    ln(no.outputs["Fac"], mr.inputs["Value"])
    mx.inputs["Color1"].default_value, mx.inputs["Color2"].default_value = (*tint, 1), (*[0.60 * v for v in tint], 1)
    ln(mr.outputs["Result"], mx.inputs["Fac"])
    col = mx.outputs["Color"]
    if eye:
        sx, xz, ln_, rp, m2 = Nn("SeparateXYZ"), Nn("CombineXYZ"), Nn("VectorMath"), Nn("ValToRGB"), Nn("MixRGB")
        ln_.operation = "LENGTH"
        ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["X"], xz.inputs[0]), ln(sx.outputs["Z"], xz.inputs[1]), ln(xz.outputs[0], ln_.inputs[0])
        r = rp.color_ramp
        r.elements[0].position, r.elements[1].position = 0.0, 1.0
        r.elements[0].color, r.elements[1].color = (0.36, 0.38, 0.43, 1), (1, 1, 1, 1)
        for x, c in ((0.165, 0.40), (0.195, 0.80), (0.42, 0.88), (0.455, 0.60), (0.485, 0.66), (0.52, 1.0)):
            q = r.elements.new(x)
            q.color = (c, c, min(1, c * 1.05), 1)
        ln(ln_.outputs["Value"], rp.inputs["Fac"])
        m2.blend_type, m2.inputs["Fac"].default_value = "MULTIPLY", 1.0
        ln(col, m2.inputs["Color1"]), ln(rp.outputs["Color"], m2.inputs["Color2"])
        col = m2.outputs["Color"]
    ln(col, em.inputs["Color"]), ln(em.outputs[0], ou.inputs["Surface"])
    em.inputs["Strength"].default_value = e
    return m, em.inputs["Strength"]


def tarmac():
    """The road on the dam. Point attributes: road (1 tar, 0 earth and grass), pud (1: a puddle as flat as a mirror)."""
    m = D.mat("sw_tar", (0.105, 0.106, 0.112), 0.90, (0.066, 0.067, 0.072), 3.2, 0.45)
    nt = m.node_tree
    Nn, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    src, nor = p.inputs["Base Color"].links[0].from_socket, p.inputs["Normal"].links[0].from_socket
    ge, a1, a2, no, m1, m2, gr, n2, mx, mw, ro, bp = Nn("NewGeometry"), Nn("Attribute"), Nn("Attribute"), Nn("TexNoise"), Nn("MapRange"), Nn("MapRange"), Nn("ValToRGB"), Nn("TexNoise"), Nn("MixRGB"), Nn("MixRGB"), Nn("MapRange"), nor.node
    a1.attribute_name, a2.attribute_name = "road", "pud"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.6, 7
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 9.0, 6
    ln(ge.outputs["Position"], no.inputs["Vector"]), ln(ge.outputs["Position"], n2.inputs["Vector"])

    def edge(at, mr, lo, hi, k):
        q = Nn("Math")
        q.operation, q.inputs[1].default_value = "MULTIPLY_ADD", k
        ln(no.outputs["Fac"], q.inputs[0]), ln(at.outputs["Fac"], q.inputs[2]), ln(q.outputs[0], mr.inputs["Value"])
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
    edge(a1, m1, 0.72, 0.84, 0.55), edge(a2, m2, 0.795, 0.815, 0.60)
    gr.color_ramp.elements[0].position, gr.color_ramp.elements[1].position = 0.36, 0.66
    gr.color_ramp.elements[0].color, gr.color_ramp.elements[1].color = (0.075, 0.095, 0.036, 1), (0.170, 0.155, 0.085, 1)
    ln(n2.outputs["Fac"], gr.inputs["Fac"]), ln(m1.outputs["Result"], mx.inputs["Fac"]), ln(gr.outputs["Color"], mx.inputs["Color1"]), ln(src, mx.inputs["Color2"])
    mw.inputs["Color2"].default_value = (0.012, 0.014, 0.018, 1)
    ln(m2.outputs["Result"], mw.inputs["Fac"]), ln(mx.outputs["Color"], mw.inputs["Color1"]), ln(mw.outputs["Color"], p.inputs["Base Color"])
    ro.inputs["To Min"].default_value, ro.inputs["To Max"].default_value = 0.90, 0.03
    ln(m2.outputs["Result"], ro.inputs["Value"]), ln(ro.outputs["Result"], p.inputs["Roughness"])
    fl = Nn("Math")                                              # no bumps on a puddle
    fl.operation, fl.inputs[0].default_value = "SUBTRACT", 1.0
    ln(m2.outputs["Result"], fl.inputs[1])
    st = bp.inputs["Strength"].default_value
    ms = Nn("Math")
    ms.operation, ms.inputs[1].default_value = "MULTIPLY", st
    ln(fl.outputs[0], ms.inputs[0]), ln(ms.outputs[0], bp.inputs["Strength"])
    sp = Nn("MapRange")
    sp.inputs["To Min"].default_value, sp.inputs["To Max"].default_value = 0.25, 1.0
    ln(m2.outputs["Result"], sp.inputs["Value"]), ln(sp.outputs["Result"], p.inputs["Specular IOR Level"])
    return m


def mats():
    m = SL.mats()
    n, g = D.mat, Q.gloss
    m.update(
        gbark=ringed("sw_gbark", (0.420, 0.385, 0.325), (0.330, 0.300, 0.250), (0.150, 0.125, 0.095), 0.40), pbark=ringed("sw_pbark", (0.360, 0.325, 0.270), (0.280, 0.250, 0.205), (0.130, 0.108, 0.080), 0.30),
        gbarkh=ringed("sw_gbarkh", (0.420, 0.385, 0.325), (0.330, 0.300, 0.250), (0.150, 0.125, 0.095), 0.40), gnail=n("sw_gnail", (0.300, 0.255, 0.190), 0.6, (0.220, 0.185, 0.135), 6, 0.3), frond=n("sw_frond", (0.060, 0.098, 0.040), 0.7, (0.090, 0.120, 0.050), 5, 0.2), rice=n("sw_rice", (0.145, 0.205, 0.090), 0.8, (0.195, 0.235, 0.110), 5, 0.1),
        ricefar=n("sw_ricef", (0.105, 0.150, 0.072), 0.95, (0.150, 0.185, 0.095), 0.35, 0.6), tar=tarmac(), bush=n("sw_bush", (0.026, 0.042, 0.028), 0.95, (0.040, 0.058, 0.034), 2, 0.6),
        taxiy=g(n("sw_taxi", (0.640, 0.395, 0.018), 0.30, (0.560, 0.340, 0.014), 3, 0.05), 0.26, 0.6), taxik=n("sw_taxik", (0.012, 0.012, 0.012), 0.5), postw=n("sw_postw", (0.560, 0.555, 0.520), 0.7, (0.430, 0.425, 0.390), 9, 0.3),
        aunts=RU.skin("sw_aunt", (0.330, 0.180, 0.105), (0.275, 0.142, 0.080), (0.400, 0.120, 0.090), (0.092, 0.040, 0.026), 0.05), auntn=n("sw_auntn", (0.440, 0.235, 0.175), 0.4),
        coral=n("sw_coral", (0.480, 0.105, 0.062), 0.95, (0.400, 0.082, 0.048), 240, 0.16), coral2=n("sw_coral2", (0.420, 0.086, 0.050), 0.95, (0.350, 0.068, 0.040), 300, 0.2), auntj=n("sw_auntj", (0.045, 0.052, 0.080), 0.95, (0.034, 0.040, 0.062), 210, 0.3), hsilver=n("sw_hsil", (0.215, 0.205, 0.195), 0.7, (0.130, 0.122, 0.115), 420, 0.2),
        horn=g(n("sw_horn", (0.060, 0.022, 0.012), 0.3, (0.030, 0.012, 0.008), 30), 0.25, 0.6), boards=U._wood("sw_boards", (0.560, 0.600, 0.560), (0.450, 0.490, 0.455), "x", 1.4, 0.35), wallg=U._wood("sw_wallg", (0.300, 0.400, 0.350), (0.240, 0.330, 0.285), "x", 1.4, 0.30),
        frame_=n("sw_frame", (0.580, 0.570, 0.520), 0.6, (0.500, 0.490, 0.440), 9, 0.15), shut_=n("sw_shut", (0.080, 0.190, 0.180), 0.7, (0.060, 0.150, 0.142), 8, 0.2), floorw=U._wood("sw_floor", (0.270, 0.165, 0.090), (0.180, 0.105, 0.055), "y", 1.2, 0.3),
        zinc=BI._metal(n("sw_zinc", (0.330, 0.335, 0.340), 0.5, (0.230, 0.180, 0.150), 1.4, 0.3), 0.6), kwool=n("sw_kwool", (0.560, 0.255, 0.050), 1.0, (0.450, 0.195, 0.036), 160, 0.9), kwool2=n("sw_kwool2", (0.520, 0.480, 0.390), 1.0, (0.440, 0.400, 0.320), 160, 0.9),
        swfrog=g(n("sw_frog", (0.120, 0.190, 0.045), 0.3, (0.060, 0.100, 0.024), 40, 0.4), 0.28, 0.6), swfrogb=n("sw_frogb", (0.420, 0.400, 0.240), 0.4, (0.350, 0.330, 0.190), 30, 0.2), swgold=g(n("sw_gold", (0.520, 0.330, 0.040), 0.3), 0.2, 0.7),
        curt=n("sw_curt", (0.400, 0.330, 0.230), 0.95, (0.340, 0.275, 0.190), 260, 0.2), pjs=VD.stripes("sw_pjs", [(0.300, 0.400, 0.420), (0.560, 0.540, 0.480)], 0.030, "X"),
    )
    m["frond"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.35
    m["moonf"], m["moonk"] = moonmat("sw_moon", 2.6)
    m["eyef"], m["eyek"] = moonmat("sw_eye", 2.6, eye=True, seed=3.1)
    m["lampf"], m["lampk"] = moonmat("sw_lamp", 2.2, (1.0, 0.84, 0.56), seed=1.7)
    m["win_"], m["wink"] = V.emit("sw_win", (1.0, 0.62, 0.26), 0.0)
    m["sign_"], m["signk"] = V.emit("sw_sign", (1.0, 0.86, 0.55), 0.0)
    m["glint"], m["glintk"] = V.emit("sw_glint", (1.0, 0.90, 0.70), 6.0)
    m["mglint"], m["mglintk"] = V.emit("sw_mglint", (0.90, 0.95, 1.0), 2.4)
    m["watr"], m["watrw"], m["watrk"] = KH.water("sw_water", 0.012)
    return m


# ---------------------------------------------------------------- the land
def gz(x, y):
    """Height of the land: a dam with the road on it, a ditch on each side, flooded fields with low banks."""
    a = np.abs(x)
    q = V.nz(x, y, 0.55, 3)
    road = -0.022 * (a / RW) ** 2 - np.clip((a - RW) / 1.3, 0, 1) ** 2 * 0.05
    k = np.clip((a - 3.95 - 0.10 * q) / 1.05, 0, 1)
    dam = road - k * k * (3 - 2 * k) * 1.28
    k2 = np.clip((a - 7.0 - 0.12 * q) / 1.0, 0, 1)
    k3 = np.clip((a - 8.9 - 0.10 * q) / 0.7, 0, 1)
    b = lambda d: np.clip(1 - np.abs(d) / 0.55, 0, 1)    # noqa: E731
    banks = np.maximum(b((y + 200 + 8) % 17.0 - 8.5), np.maximum(b(a - 27), np.maximum(b(a - 47), b(a - 70))))
    field = -0.98 + 0.58 * banks * banks * (3 - 2 * banks)
    out = dam + k2 * k2 * (3 - 2 * k2) * 1.02
    return out * (1 - k3) + field * k3 + 0.03 * V.nz(x, y, 2.2, 8) * np.clip((a - 3.0) / 0.6, 0, 1)


def gz1(x, y):
    return float(gz(np.array([float(x)]), np.array([float(y)]))[0])


PUDDLES = [(0.05, 9.7, 1.75, 1.9), (-0.75, 21.0, 0.8, 1.5), (1.5, -31.0, 0.7, 1.6), (-1.6, -14.5, 0.6, 1.2)]


def posts(m, par):
    """White kerb posts with a black head, every six metres on both sides."""
    bm = bmesh.new()
    me = lathe("sw_post", [(0.075, -0.3), (0.070, 0.52), (0.071, 0.52)], m["postw"], par, (0, 0, 0), 14)
    mk = lathe("sw_postk", [(0.0725, 0.52), (0.070, 0.70), (0.050, 0.735), (0.0, 0.740)], m["taxik"], par, (0, 0, 0), 14)
    bm.free()
    at = [(s * 4.02, y, gz1(s * 4.02, y), 1.0, 0.0) for y in np.arange(-75, 120, 6.0) for s in (-1, 1) if abs(y + 1) > 4]
    for o in (me, mk):
        o.hide_render = True
        W.scatter(o.name + "s", o.data, at).parent = par


def blade_tuft(rng, m, n=14, h=0.62):
    bm = bmesh.new()
    for _ in range(n):
        a, r, tall = rng.uniform(0, 2 * PI), rng.uniform(0, 0.045), h * rng.uniform(0.7, 1.12)
        p, d = V3((C(a) * r, S(a) * r, 0)), V3((C(a), S(a), 0))
        sd, last = V3((-S(a), C(a), 0)), None
        for j in range(6):
            u = j / 5
            q = p + d * (0.22 * tall * u ** 2.0) + V3((0, 0, tall * (u - 0.22 * u * u)))
            w = 0.0075 * (1 - u) ** 0.6 + 0.0008
            cur = (bm.verts.new(q - sd * w), bm.verts.new(q + sd * w))
            if last:
                bm.faces.new((last[0], last[1], cur[1], cur[0]))
            last = cur
    me = bpy.data.meshes.new("sw_tuft")
    bm.to_mesh(me), bm.free()
    me.materials.append(m)
    return me


def stilt(m, par, at, turn, k=1.0, lit=0, key="boards"):
    """A small house on stilts, far away: boards, a tin roof, two windows."""
    e = H.empty("sw_far", par, at)
    e.rotation_euler.z = turn
    e.scale = (k,) * 3
    w, d, z0, h = 5.6, 5.0, 2.0, 2.5
    for x in (-w / 2 + 0.2, 0, w / 2 - 0.2):
        for y in (0.2, d - 0.2):
            bx("sw_leg", (x, y, z0 / 2 - 0.5), (0.18, 0.18, z0 + 1.0), m["postw"], e, 0.0)
    bx("sw_body", (0, d / 2, z0 + h / 2), (w, d, h), m[key], e, 0.0)
    o = E.solid("sw_roof", [(-w / 2 - 0.4, -0.5, z0 + h - 0.1), (w / 2 + 0.4, -0.5, z0 + h - 0.1), (w / 2 + 0.4, d + 0.5, z0 + h - 0.1), (-w / 2 - 0.4, d + 0.5, z0 + h - 0.1), (-w / 2 - 0.4, d / 2, z0 + h + 1.5), (w / 2 + 0.4, d / 2, z0 + h + 1.5)],
                [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)], m["zinc"], e, False)
    o.name = "sw_roof"
    for i, x in enumerate((-1.45, 1.45)):
        bx("sw_wf", (x, -0.02, z0 + 1.4), (1.02, 0.05, 1.12), m["frame_"], e, 0.0)
        bx("sw_wg", (x, -0.05, z0 + 1.4), (0.86, 0.02, 0.96), m["win_"] if i < lit else m["taxik"], e, 0.0)
    return e


class Coast:
    """The road and everything along it. set(on, t, cam, moon=(direction or None, angular size), stars, win)."""

    def __init__(self, m, rng):
        self.m, r = m, H.empty("sw_land")
        self.root = r
        nx, ny = 210, 620
        ux = np.linspace(-1, 1, nx)
        xs = np.sign(ux) * (7.5 * np.abs(ux) + 122 * np.abs(ux) ** 5.0)

        def f(u, v):
            x, y = np.interp(u, np.linspace(0, 1, nx), xs), -130 + 290 * v
            return x, y, gz(x, y)
        o = V.grid("sw_ground", nx, ny, f, m["tar"])
        o.parent = r
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        road = np.clip((RW + 0.35 - np.abs(co[:, 0])) / 0.7, 0, 1)
        pud = np.zeros(len(co))
        for x, y, a, b in PUDDLES:
            pud = np.maximum(pud, np.clip(1.35 - np.hypot((co[:, 0] - x) / a, (co[:, 1] - y) / b), 0, 1))
        for k, v in dict(road=road, pud=np.minimum(pud, 1.0)).items():
            at = o.data.attributes.new(k, "FLOAT", "POINT")
            at.data.foreach_set("value", v.astype(np.float32))
        self.ground = o
        for s in (-1, 1):
            q = Q.plane("sw_wat", *sorted((s * 4.3, s * 131)), -130, 160, WL, m["watr"], 2, 2, r)
            q.name = "sw_wat"
        posts(m, r)
        # rice: every plant near the road, further away only its colour
        n = np.random.default_rng(5)
        sp = []
        for s in (-1, 1):
            for y in np.arange(-62, 118, 0.42):
                for x in np.arange(9.9, 26.2, 0.46):
                    if n.random() < 0.13 * (x - 9.9) / 16 * 3 or ((y + 208) % 17.0 - 8.5) ** 2 < 0.36:
                        continue
                    sp.append((s * (x + n.normal() * 0.05), y + n.normal() * 0.05, -0.99, n.uniform(0.85, 1.25), n.uniform(0, 6.28)))
        self.rice = W.scatter("sw_rice", blade_tuft(rng, m["rice"]), sp)
        self.rice.parent = r
        for s in (-1, 1):
            Q.plane("sw_ricef", *sorted((s * 27.6, s * 131)), -130, 160, -0.42, m["ricefar"], 2, 2, r)
        gs = [(s * n.uniform(3.55, 4.6), y, 0, n.uniform(0.35, 0.62), n.uniform(0, 6.28)) for s in (-1, 1) for y in n.uniform(-70, 118, 900)]
        gs += [(s * n.uniform(7.6, 9.1), y, 0, n.uniform(0.6, 1.0), n.uniform(0, 6.28)) for s in (-1, 1) for y in n.uniform(-70, 118, 900)]
        X, Y = np.array([g[0] for g in gs]), np.array([g[1] for g in gs])
        Zz = gz(X, Y)
        self.grass = W.scatter("sw_grass", blade_tuft(rng, m["sgrass"], 16, 0.55), [(g[0], g[1], z - 0.02, g[3], g[4]) for g, z in zip(gs, Zz) if abs(abs(g[0]) - FX) > 0.8 or abs(g[1]) > 6])
        self.grass.parent = r
        self.palms = []
        ms = [B.palm_mesh(rng, (m["pbark"], m["frond"]), h, ln) for h, ln in ((9.5, 1.1), (12.5, 1.8), (7.4, 0.5))]
        pl = [(-8.6, -33, 0, 0.4), (8.8, -46, 1, 2.6), (-8.7, -58, 1, 1.4), (8.5, -21, 2, 3.4), (-8.7, 17, 2, 5.5), (8.7, 27, 0, 3.2), (-8.8, 41, 1, 0.8), (8.9, 55, 1, 2.2), (-24, 60, 0, 1.0), (24, -12, 1, 4.0), (-27, -20, 0, 2.0), (30, 40, 0, 1.0),
              (-34, 84, 1, 2.0), (27, 90, 2, 0.3), (-12.5, 101, 0, 3.6), (-47, 30, 1, 1.1), (47, 64, 0, 5.0), (52, -30, 1, 2.0), (-55, -48, 0, 0.0), (9, 110, 1, 1.0)]
        for x, y, k, a in pl:
            o = bpy.data.objects.new("sw_palm", ms[k])
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location, o.rotation_euler.z = r, (x, y, gz1(x, y) - 0.1), a
            self.palms.append(o)
        # what stands on the horizon
        for k, (y, z) in enumerate(((158, 0), (-128, 0))):
            def hz(u, v, y=y, k=k):
                x = (u * 2 - 1) * 170
                h = 3.2 + 2.2 * V.nz(x, x * 0, 0.05, 4 + k) + 1.4 * V.nz(x, x * 0, 0.31, 7) + 0.7 * V.nz(x, x * 0, 1.7, 9)
                return x, np.full_like(x, float(y)), -1.0 + v * (h + 1.0)
            V.grid("sw_horizon", 700, 2, hz, m["bush"]).parent = r
        for s in (-1, 1):
            def hs(u, v, s=s):
                y = -130 + 290 * u
                h = 3.0 + 2.0 * V.nz(y, y * 0, 0.05, 14 + s) + 1.2 * V.nz(y, y * 0, 0.31, 17) + 0.6 * V.nz(y, y * 0, 1.7, 19)
                return np.full_like(y, s * 126.0), y, -1.0 + v * (h + 1.0)
            V.grid("sw_horizon", 600, 2, hs, m["bush"]).parent = r
        self.far = [stilt(m, r, p, a, k, l_, c) for p, a, k, l_, c in (((-39, 10, -0.6), 0.5, 1.0, 1, "boards"), ((44, 34, -0.6), -0.8, 1.1, 0, "wallg"), ((58, -8, -0.6), -1.3, 1.0, 2, "boards"), ((-66, 58, -0.6), 0.7, 1.2, 1, "wallg"), ((36, 118, -0.6), 0.2, 1.0, 0, "boards"))]
        # the sky
        self.stars = CN.stars(4, 620)
        self.moon = lathe("sw_moond", [(S(PI * i / 40), -C(PI * i / 40)) for i in range(41)], m["moonf"], None, (0, 0, 0), 64, False)
        self.moon.visible_shadow = self.moon.visible_diffuse = False
        self.halo = HU.halo("sw_moonh", (0.55, 0.70, 1.0))
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.on = True

    def set(self, on, t=0.0, cam=None, moon=None, size=0.052, stars=1.0, glow=0.30, lit=0.0):
        if on != self.on:
            for o in self.obs:
                o.hide_render = not on or o.name.startswith(("sw_post.", "sw_postk.")) or o.name in ("sw_post", "sw_postk")
            self.on = on
        for o in self.obs:
            if o.name in ("sw_post", "sw_postk"):
                o.hide_render = True
        self.stars.hide_render = not on or stars <= 0
        if not on:
            self.moon.matrix_world = FAR
            return self.halo((0, 0, -300), (0, 0, 0), 1, 0)
        self.m["watrw"].default_value = 0.10 * t
        self.m["wink"].inputs["Emission Strength"].default_value = lit
        self.stars.location = cam
        for o in self.rice.children:
            o.rotation_euler = (0.050 * S(1.3 * t), 0.045 * S(1.05 * t + 1), 0)
        if moon is None:
            self.moon.matrix_world = FAR
            return self.halo((0, 0, -300), cam, 1, 0)
        d = V3(moon).normalized()
        p = V3(cam) + d * 700
        self.moon.matrix_world = tr(p) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4() @ Matrix.Scale(700 * size, 4)
        self.halo(tuple(V3(cam) + d * 690), cam, 690 * size * 5.0, glow)


# ---------------------------------------------------------------- he
def bone(o, a, b, front):
    """Puts a limb whose own -Z runs from a to b, its own -Y toward `front`."""
    a, b, f = V3(a), V3(b), V3(front)
    z = (a - b).normalized()
    y = -(f - z * f.dot(z)).normalized()
    o.matrix_world = tr(a) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()


def loftz(name, tab, m, par, n=44, ring=0.40, amp=0.016, lump=0.03, seed=1, cap=True):
    """A limb of ringed bark. tab: (z, half width, half depth, x, y) from the top down."""
    T = np.array(tab, float)[::-1]
    zs = np.linspace(T[0, 0], T[-1, 0], max(24, int((T[-1, 0] - T[0, 0]) / 0.07)))
    c = [np.interp(zs, T[:, 0], T[:, k]) for k in range(1, 5)]
    w = np.hanning(9) / np.hanning(9).sum()
    c = [np.convolve(np.pad(q, 4, mode="edge"), w, "valid") for q in c]
    a = np.linspace(0, 2 * PI, n, endpoint=False)
    rows = []
    for i, z in enumerate(zs):
        v = V.nz(1.3 * np.cos(a) + seed, 1.3 * np.sin(a) + z * 0.55, 1.0, seed * 2.0)
        k = 1 + amp * (1 - 2 * abs(((z / ring) % 1.0) - 0.5) * 2) + lump * v
        rows.append([(float(c[2][i] + c[0][i] * C(q) * j), float(c[3][i] + c[1][i] * S(q) * j), float(z)) for q, j in zip(a, k)])
    return D.loft(name, rows, m, par, cap=cap)


class Gazer:
    """Twenty-two metres of him, all of it bark. He looks along his own -Y. pose(M, lean 0 upright .. 2.7 head down, squat, feet, gaze, head, arms, lids).
    What he has for an eye is as round and as pale as what he looks at."""
    THIGH, SHIN, ANK, HIPX, HIPZ = 5.65, 5.35, 0.95, 0.92, 11.55
    TORSO, NECK, SHX = 6.4, 1.9, 1.62

    def __init__(self, m):
        b = m["gbark"]
        self.m = m
        self.leg, self.arm = [], []
        for i, s in enumerate((-1, 1)):
            th, sh, ft = (H.empty(f"gz_{k}{i}") for k in ("thigh", "shin", "foot"))
            loftz("gz_th", [(0.55, 0.62, 0.66, 0, 0), (-0.4, 0.78, 0.82, 0, 0), (-2.2, 0.66, 0.68, 0, 0), (-4.2, 0.50, 0.50, 0, 0), (-5.1, 0.52, 0.54, 0, 0.02), (-5.65, 0.56, 0.58, 0, 0.0), (-6.05, 0.36, 0.36, 0, 0.06)], b, th, seed=3 + i)
            # the knee: a cap like a boulder, two knobs beside it
            loftz("gz_sh", [(0.42, 0.34, 0.34, 0, 0.06), (0.10, 0.54, 0.54, 0, 0.0), (-0.55, 0.50, 0.50, 0, 0.0), (-1.2, 0.47, 0.50, 0, 0.09), (-2.2, 0.45, 0.50, 0, 0.14), (-3.6, 0.36, 0.39, 0, 0.06), (-4.7, 0.36, 0.38, 0, 0.0), (-5.35, 0.42, 0.46, 0, 0.0), (-5.75, 0.40, 0.44, 0, 0.0)], b, sh, seed=6 + i)
            self._lump("gz_cap", (0, -0.36, -0.02), (0.40, 0.30, 0.50), b, sh, 11 + i), self._lump("gz_knob", (0.36, -0.06, -0.10), (0.24, 0.28, 0.34), b, sh, 13), self._lump("gz_knob", (-0.36, -0.06, -0.10), (0.24, 0.28, 0.34), b, sh, 14)
            self._foot(m, ft, s)
            self.leg.append((th, sh, ft))
            up, fo = H.empty(f"gz_up{i}"), H.empty(f"gz_fo{i}")
            loftz("gz_ua", [(0.35, 0.34, 0.34, 0, 0), (-0.2, 0.46, 0.44, 0, 0), (-2.4, 0.32, 0.32, 0, 0), (-4.4, 0.30, 0.31, 0, 0), (-4.9, 0.33, 0.33, 0, 0), (-5.2, 0.24, 0.24, 0, 0)], b, up, seed=20 + i)
            loftz("gz_fa", [(0.25, 0.22, 0.22, 0, 0), (-0.15, 0.33, 0.33, 0, 0), (-1.4, 0.34, 0.33, 0, 0), (-3.6, 0.23, 0.21, 0, 0), (-4.8, 0.24, 0.17, 0, 0), (-5.1, 0.22, 0.15, 0, 0)], b, fo, seed=23 + i)
            h = B.Hand(f"gz_hand{i}", b, m["gnail"], -1 if s < 0 else 1, size=0.96, long=1.42, thin=0.80, knob=0.20, arm=0.05)
            self.arm.append((up, fo, h))
        self.arm = [self.arm[0], self.arm[1]]
        t = self.body = H.empty("gz_body")
        loftz("gz_torso", [(6.75, 0.30, 0.34, 0, 0.0), (6.45, 0.95, 0.52, 0, 0.0), (6.1, 1.62, 0.66, 0, 0.02), (5.2, 1.48, 0.78, 0, 0.0), (3.6, 1.16, 0.70, 0, -0.02), (2.0, 0.94, 0.58, 0, 0.0), (0.7, 1.10, 0.66, 0, 0.02), (-0.4, 1.12, 0.74, 0, 0.04), (-1.1, 0.70, 0.60, 0, 0.02)], b, t, 60, seed=31)
        self.neck = H.empty("gz_neck")
        loftz("gz_nk", [(1.0, 0.46, 0.50, 0, 0), (0.0, 0.44, 0.48, 0, 0), (-1.2, 0.46, 0.50, 0, 0), (-2.4, 0.60, 0.56, 0, 0)], m["gbarkh"], self.neck, seed=33)
        e = self.head = H.empty("gz_head")                      # its middle is the middle of the skull; the face looks along -Y
        self._skull(m["gbarkh"], e)
        nt = m["gbarkh"].node_tree
        self.dim = nt.nodes["dim"].inputs["Value"]
        em, mx = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")    # how much the night swallows his head
        ou = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
        src = ou.inputs["Surface"].links[0].from_socket
        nt.links.new(src, mx.inputs[1]), nt.links.new(em.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], ou.inputs["Surface"])
        em.inputs["Color"].default_value = (0.044, 0.069, 0.114, 1)
        self.veil = mx.inputs["Fac"] if "Fac" in mx.inputs else mx.inputs[0]
        self.veil.default_value, self.veilc = 0.0, em.inputs["Color"]
        self.ball = lathe("gz_eye", [(S(PI * i / 48), -C(PI * i / 48)) for i in range(49)], m["eyef"], e, (0, 0, 0), 72, False)
        self.ball.data.transform(rot(PI / 2, 4, "X"))
        self.ball.visible_shadow = self.ball.visible_diffuse = False
        self.lid = []
        for s in (-1, 1):                                       # two half shells that turn about the axis of the eye
            q = H.empty("gz_lide", e)
            o = lathe("gz_lid", [(1.045 * S(PI / 2 * i / 24), s * 1.045 * C(PI / 2 * i / 24)) for i in range(25)] + [(1.075, 0.0), (1.10, s * 0.05), (1.075, s * 0.11)], b, q, (0, 0, 0), 72, False)
            o.data.materials.clear(), o.data.materials.append(m["gbarkh"])
            self.lid.append(q)
        self.halo = HU.halo("gz_halo", (0.55, 0.70, 1.0))
        self.eye = V3((0, 0, 0))
        self.hide()

    def _lump(self, name, at, r, b, par, seed):
        a = [(S(PI * i / 18), -C(PI * i / 18)) for i in range(19)]
        o = lathe(name, [(p * (1 + 0.05 * S(seed + 9 * i)), q) for i, (p, q) in enumerate(a)], b, par, (0, 0, 0), 28, False)
        o.data.transform(tr(at) @ Matrix.Diagonal((*r, 1)))
        return o

    def _foot(self, m, e, s):
        """Four and a half metres of foot. The empty sits in the ankle, 0.95 above the ground."""
        b, z0 = m["gbark"], -self.ANK
        tab = [(0.92, 0.30, 0.30, 0.36), (0.80, 0.52, 0.52, 0.52), (0.45, 0.62, 0.66, 0.66), (0.0, 0.60, 0.98, 0.98), (-0.6, 0.58, 0.96, 0.92), (-1.3, 0.62, 0.78, 0.66), (-2.0, 0.70, 0.60, 0.46), (-2.55, 0.74, 0.46, 0.34), (-2.85, 0.70, 0.40, 0.28), (-3.0, 0.52, 0.30, 0.22)]
        T = np.array(tab)[::-1]
        ys = np.linspace(-3.0, 0.92, 60)
        rows = []
        for y in ys:
            w, h, _ = (float(np.interp(y, T[:, 0], T[:, k])) for k in (1, 2, 3))
            row = []
            for i in range(44):
                a = 2 * PI * i / 44
                c, q = C(a), S(a)
                x = w * math.copysign(abs(c) ** 0.8, c)
                z = h * 0.5 + h * 0.5 * math.copysign(abs(q) ** (0.55 if q < 0 else 0.95), q)
                k = 1 + 0.012 * S(y * 16) + 0.02 * S(3 * a + y)
                row.append((x * k + s * 0.05 * S(PI * (y + 3) / 3.9), y, z0 + z * k))
            rows.append(row)
        D.loft("gz_ft", rows, b, e)
        for j in range(5):                                      # the big toe is on the inner side
            r = 0.30 - 0.040 * j if j else 0.33
            x = -s * (0.52 - 0.265 * j - (0.05 if j else 0))
            y0, long = -2.86 + 0.09 * j ** 1.35, 1.10 - 0.13 * j
            rows = []
            for i in range(26):
                u = i / 25
                rr = r * (0.86 + 0.16 * S(PI * min(1, u * 1.1)) + 0.10 * math.exp(-((u - 0.45) / 0.10) ** 2)) * (1 if u < 0.80 else math.sqrt(max(0.0, 1 - ((u - 0.80) / 0.2) ** 2)) + 0.02)
                rows.append([(x + rr * C(a), y0 - long * u, z0 + 0.02 + r * 0.92 * (1 - 0.12 * u) + rr * 0.92 * S(a)) for a in [2 * PI * q / 24 for q in range(24)]])
            D.loft("gz_toe", rows, b, e)
            n = lathe("gz_nail", [(S(PI / 2 * i / 8), 0.14 * C(PI / 2 * i / 8)) for i in range(9)], m["gnail"], e, (0, 0, 0), 24, False)
            n.matrix_local = tr((x, y0 - long * 0.80, z0 + 0.02 + r * 1.62)) @ rot(0.30, 4, "X") @ Matrix.Diagonal((r * 0.62, r * 0.80, r * 0.9, 1))

    def _skull(self, b, e):
        """A long smooth head round one big socket."""
        rows = []
        for i in range(56):
            u = i / 55
            z = -1.95 + 3.75 * u
            q = abs((z + 0.08) / (1.92 if z < 0 else 1.90))
            r = max(0.0, 1 - q ** 2.3) ** 0.5
            w, d = 1.36 * r, 1.42 * r
            row = []
            for k in range(72):
                a = 2 * PI * k / 72
                x, y = w * C(a), 0.45 + d * S(a)
                n = math.hypot(x, z)
                if y < 0.45:                                    # the socket: a round hole pushed in from the front
                    inn = 1 - ease(n, 1.02, 1.24)
                    y = y * (1 - inn) + 0.62 * inn
                    y -= 0.10 * math.exp(-((n - 1.24) / 0.13) ** 2)
                row.append((x, y, z))
            rows.append(row)
        D.loft("gz_skull", rows, b, e)
        for s in (-1, 1):
            self._lump("gz_ear", (s * 1.36, 0.62, -0.10), (0.12, 0.30, 0.42), b, e, 3)
        D.tube("gz_mouth", [V3((0.46 * x, -0.66 + 0.30 * x * x, -1.33 - 0.03 * (1 - x * x))) for x in np.linspace(-1, 1, 9)], 0.028, self.m["taxik"], e)

    def hide(self):
        for q in [e for l_ in self.leg for e in l_] + [self.body, self.neck, self.head] + [e for a in self.arm for e in a[:2]]:
            q.matrix_world = FAR
        for a in self.arm:
            a[2].place()
        self.halo((0, 0, -300), (0, 0, 0), 1, 0)

    def pose(self, M, lean=-0.05, squat=0.0, feet=((-FX, 0, 0, 0.0), (FX, 0, 0, 0.0)), knee=(0.0, 0.0), out=0.25, head=None, gaze=(0, 0), hands=(None, None), lids=1.0, cam=None, glow=0.0, shift=(0, 0), tw=0.0, k=None):
        """feet: (x, y, how high, turn) for his right (-x) and left. head: a world matrix or None (it looks up at the sky). lids 1 open .. 0 shut. glow: the shine round the eye.
        tw: he turns at the hips. k: how far the head has gone from looking up at the sky (0) to the matrix `head` (1; without k it is there)."""
        R = M.to_3x3()
        hz = self.HIPZ - squat
        P = V3((shift[0], shift[1] + 0.10, hz))
        T = M @ tr(P) @ rot(tw, 4, "Z") @ rot(lean, 4, "X")
        self.body.matrix_world = T
        for i, s in enumerate((-1, 1)):
            x, y, z, a = feet[i]
            fa = V3((S(a), -C(a), 0))
            lift = max(0.0, z)
            ank = V3((x, y, z + self.ANK))
            hip = P + V3((s * self.HIPX, 0, -0.35))
            L1, L2 = self.THIGH, self.SHIN
            v = ank - hip
            q = min(v.length, L1 + L2 - 0.02 - knee[i])
            pole = (V3((s * out, -1.0, 0)) + fa * 0.6).normalized()
            n = v.normalized()
            pole = (pole - n * pole.dot(n)).normalized()
            c = (L1 * L1 + q * q - L2 * L2) / (2 * L1 * q)
            kn = hip + n * L1 * c + pole * L1 * math.sqrt(max(0.0, 1 - c * c))
            if knee[i]:                                         # the hip gives way with the knee
                hip = ank - n * q
                kn = hip + n * L1 * c + pole * L1 * math.sqrt(max(0.0, 1 - c * c))
            th, sh, ft = self.leg[i]
            bone(th, M @ hip, M @ kn, R @ pole), bone(sh, M @ kn, M @ ank, R @ (pole * 0.5 + fa))
            ft.matrix_world = M @ tr(ank) @ rot(a, 4, "Z") @ rot(-0.16 * min(1.0, lift), 4, "X")
        nk = T @ V3((0, -0.02, self.TORSO))
        up = min(lean, 0.9) - 0.62                              # at rest: the face turned up to the sky
        Rt = R @ rot(tw, 3, "Z")
        hc = nk + (Rt @ V3((0, -S(up), C(up)))) * self.NECK * 1.35
        rest = tr(hc) @ (Rt @ rot(-0.85 + 0.6 * max(0.0, lean), 3, "X")).to_4x4()
        if head is None:
            head = rest
        elif k is not None:
            a_, b_ = rest.to_quaternion(), head.to_quaternion()
            head = tr(rest.to_translation().lerp(head.to_translation(), k)) @ a_.slerp(b_, k).to_matrix().to_4x4()
        hc = head @ V3((0, 0.75, -0.95))
        bone(self.neck, hc, nk, head.to_3x3() @ V3((0, -1, 0)))
        self.neck.matrix_world = self.neck.matrix_world @ Matrix.Diagonal((1, 1, max(0.4, (hc - nk).length / 1.95), 1))
        self.head.matrix_world = head
        self.eye = head @ V3((0, -1.0, 0))
        self.ball.matrix_local = rot(gaze[0], 4, "Z") @ rot(gaze[1], 4, "X")
        for s, q in zip((-1, 1), self.lid):                     # shut: the rims meet a little below the middle
            q.rotation_euler.x = (0.10 - 1.36 * lids) if s > 0 else (0.10 + 1.20 * lids)
        for i, s in enumerate((-1, 1)):
            up, fo, h = self.arm[i]
            sh = T @ V3((s * self.SHX, 0.0, 5.75))
            hd = hands[i]
            if hd is None:                                      # they hang
                w = sh + R @ V3((s * 0.35, -0.55, 0)) + V3((0, 0, -9.6))
                hd = B.grip(w, R @ V3((s * 0.05, -0.12, -1)), R @ V3((-s, 0.1, 0)))
            w = hd.to_translation()
            v = w - sh
            q = min(v.length, 9.85)
            n = v.normalized()
            pole = (R @ V3((s * 0.5, 0.9, 0.1)))
            pole = (pole - n * pole.dot(n)).normalized()
            c = (4.9 ** 2 + q * q - 5.0 ** 2) / (2 * 4.9 * q)
            el = sh + n * 4.9 * c + pole * 4.9 * math.sqrt(max(0.0, 1 - c * c))
            bone(up, sh, el, -pole), bone(fo, el, sh + n * q, -pole)
            h.place(tr(sh + n * q) @ hd.to_quaternion().to_matrix().to_4x4() @ Matrix.Scale(12.5, 4))
        if cam is not None and glow:
            q = head @ V3((0, -1.25, 0))                        # well in front of him, or his own neck would cut it in two
            self.halo(tuple(q.lerp(V3(cam), 0.32)), cam, 5.0 * 0.68, glow)
        else:
            self.halo((0, 0, -300), (0, 0, 0), 1, 0)

    def objs(self):
        return [o for q in [e for l_ in self.leg for e in l_] + [self.body, self.neck, self.head] + [e for a in self.arm for e in (a[0], a[1], a[2].root)] for o in fam(q) if o.type not in ("EMPTY",)]


# ---------------------------------------------------------------- the taxi
class Taxi:
    """My aunt's car. set(M, inside, k) k: how bright the headlights are, sign 0..1. The driver sits on the right, as she should on this coast."""

    def __init__(self, m, sc):
        nm = self.nm = N.mats()
        nm["paint"] = m["taxiy"]
        nm["own"], nm["ownk"] = V.emit("sw_own", (1.0, 0.92, 0.74), 0.0)
        self.m = m
        s = self.s = N.Sedan(nm, sc)
        r = s.root
        for q in (-1, 1):                                       # a chequered belt
            for i in range(26):
                for j in (0, 1):
                    if (i + j) % 2:
                        bx("sw_chk", (q * 0.8985, -1.62 + 0.118 * i, 0.700 + 0.052 * j), (0.010, 0.118, 0.052), m["taxik"], r, 0.0)
        bx("sw_signb", (0, -0.52, 1.475), (0.46, 0.14, 0.03), m["taxik"], r, 0.005)
        N.pillow("sw_signl", [((0, -0.52, 1.488), 0.205, 0.060, "z"), ((0, -0.52, 1.500), 0.215, 0.066, "z"), ((0, -0.52, 1.590), 0.200, 0.056, "z"), ((0, -0.52, 1.605), 0.170, 0.040, "z")], m["sign_"], r)
        for q in (-1, 1):
            K.text("sw_signt", "TAXI", 0.098, m["taxik"], (0, -0.52 + q * 0.0672, 1.546), (PI / 2, 0, PI if q > 0 else 0), r, 0.004, font=str(K.__file__).replace("tools/horror/car.py", "assets/fonts/Inter-Black.otf"))
        s._done()
        self.sc, self.c = sc, None
        self.k = 0.0
        self.set()

    def cabin(self):
        if self.c is None:
            c = self.c = N.Cabin(self.nm, self.sc)
            c.root.name = "sw_cab"
            c.all = [o for o in fam(c.root) if o.type not in ("EMPTY", "LIGHT")]
            c.txt = [o for o in c.all if o.type == "FONT"]
            c.on = True
            c.show(False)
            for q in bpy.data.materials:
                q.cycles.emission_sampling = "NONE"
        return self.c

    def set(self, M=None, inside=False, k=0.0, sign=0.0, dash=0.0, steer=0.0, brake=0.0):
        s, on = self.s, M is not None
        s.root.matrix_world = M if on and not inside else FAR
        for o in s.all:
            o.hide_render = not (on and not inside)
        s.lights(0.0)
        self.nm["ownk"].inputs["Emission Strength"].default_value = 14 * k + 0.02
        for l_ in s.low:
            l_.energy = 1300 * k * (on and not inside)
        self.nm["mytailk"].inputs["Emission Strength"].default_value = 0.02 + 0.9 * (k > 0) + 5.0 * brake
        s.back.energy = (1.6 * (k > 0) + 16 * brake) * (on and not inside)
        self.m["signk"].inputs["Emission Strength"].default_value = 0.10 + 2.4 * sign
        if inside or self.c:
            c = self.cabin()
            c.show(bool(on and inside))
            for o in c.txt:
                o.hide_render = True
            for o in c.all:                                     # no screen in this old car
                if o.name.startswith(("n_grid", "n_way", "n_you", "n_tab", "n_lit", "n_arc")):
                    o.hide_render = True
            c.root.matrix_world = (M @ Matrix.Scale(-1, 4, (1, 0, 0))) if on and inside else FAR
            c.gauge(0, steer, 0.0, dash, 0.0)
            c.lamps(k if on and inside else 0.0)


# ---------------------------------------------------------------- my aunt and me
class AuntHead(VD.HeadM):
    """Short grey curls close to the head."""

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.09, 0.03))
        low = lambda a: float(np.interp(abs(a), (0, 0.55, 0.95, 1.35, 1.75, 2.3, PI), (0.74, 0.68, 0.42, 0.04, -0.24, -0.48, -0.56)))    # noqa: E731
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        rows = []
        for j in range(26):
            v = j / 25
            row = []
            for i in range(72):
                a = -PI + 2 * PI * i / 72
                e = low(a) + 0.02 + (PI / 2 - 0.02 - low(a)) * v
                row.append(tuple(float(q) for q in self.on(d3(a, e), 0.0012 + 0.0085 * min(1.0, v * 5))))
            rows.append(row)
        self.hair = [D.loft("aunt_cap", rows, m, self.head)]
        L, W_ = [], []
        q = np.random.default_rng(8)
        while len(L) < 4600:
            a, z = q.uniform(-PI, PI), q.uniform(-0.55, 1.0)
            e = math.asin(z)
            if e < low(a) - 0.03 + q.normal() * 0.05:
                continue
            d = d3(a, e)
            u = np.cross(d, (0.3, 0.2, 0.9))
            u /= np.linalg.norm(u)
            v = np.cross(d, u)
            edge = min(1.0, (e - low(a)) / 0.25 + 0.25)
            c = self.on(d, 0.0055 + 0.0100 * edge)
            q0, ph, sg, tall = q.uniform(0.0060, 0.0110), q.uniform(0, 2 * PI), q.choice((-1, 1)), q.uniform(0.004, 0.012) * edge
            L.append([tuple(c + u * q0 * C(ph + sg * 0.95 * k) + v * q0 * S(ph + sg * 0.95 * k) + d * tall * k / 8) for k in range(9)]), W_.append(q.uniform(0.0008, 0.0014))
        self.hair.append(RU.strands("aunt_curl", L, W_, m, self.head))


class Aunt(VD.Mor):
    """My aunt: grey curls, big round glasses, a coral shirt, dark trousers. .moons(k, at): the moon in both her glasses."""

    def __init__(self, m):
        was = VD.HeadM

        class He(AuntHead):
            def __init__(self, nm, _art, mm, *a):
                super().__init__(nm, "lady", mm, *a)
        VD.HeadM = He
        try:
            super().__init__(dict(m, boyskin=m["aunts"], nnail=m["auntn"], sweat=m["coral"], jeans=m["auntj"], hairm=m["hsilver"], sock=m["leather"], work=m["leather"], iris=m["juiris"]), 0.98)
        finally:
            VD.HeadM = was
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]
        g, sk = self.g, m["aunts"]
        for o in list(fam(g.root)):                             # a cotton shirt with short sleeves instead of the thick sweater
            if o.name.startswith("mom_roll"):
                bpy.data.objects.remove(o)
            elif o.name.startswith("l_coat"):                   # it ends at the neck
                for v in o.data.vertices:
                    v.co.z = min(v.co.z, 1.272 + 0.02 * max(0.0, v.co.z - 1.272))
            elif o.name.startswith("mom_sh"):
                for v in o.data.vertices:
                    s_ = 1 if v.co.x > 0 else -1
                    c_ = V3((s_ * 0.172, 0.004, g.zs - 0.050))
                    v.co = c_ + (v.co - c_) * 0.82 + V3((-s_ * 0.016, 0, -0.014))
        for up, fo in g.arms:
            for o in list(fam(fo)):
                if o.name.startswith("h_sleeve_el"):
                    o.data = o.data.copy()
                    o.data.materials[0] = sk
                    o.scale = (0.74,) * 3
                elif o.name.startswith("h_sleeve"):
                    bpy.data.objects.remove(o)
            lathe("aunt_cuff", [(0.040, -0.215), (0.059, -0.214), (0.061, -0.196), (0.056, -0.188)], m["coral2"], up, (0, 0, 0), 36, False)
        lathe("aunt_nk", [(0.066, 1.225), (0.058, 1.262), (0.050, 1.30), (0.047, 1.40)], sk, g.root, (0, 0.010, 0), 44, False)
        lathe("aunt_neck", [(0.074, 1.262), (0.100, 1.266), (0.104, 1.284), (0.092, 1.297), (0.078, 1.290)], m["coral2"], g.root, (0, 0.006, 0), 60, False)
        for s in (-1, 1):                                       # small gold rings in her ears
            q = lathe("aunt_ear", [(0.0105 + 0.0014 * C(a), 0.0014 * S(a)) for a in [2 * PI * i / 10 for i in range(11)]], m["sbrass"], self.h.head, (0, 0, 0), 30, False)
            q.matrix_local = tr((s * 0.0830, -0.004, -0.040)) @ rot(PI / 2, 4, "Y") @ rot(0.2, 4, "X")
        hd = self.h.head
        self.gl = []
        for s in (-1, 1):
            c = V3((s * 0.0325, -0.1010, 0.0050))
            f = rot(s * 0.13, 4, "Z")
            at = tr(c) @ f
            q = lathe("aunt_rim", [(0.0292 + 0.0023 * C(a), 0.0023 * S(a)) for a in [2 * PI * i / 12 for i in range(13)]], m["horn"], hd, (0, 0, 0), 64, False)
            q.matrix_local = at @ rot(PI / 2, 4, "X")
            D.tube("aunt_arm", [at @ V3((s * 0.0270, 0, 0.006)), V3((s * 0.0760, -0.070, 0.013)), V3((s * 0.0800, 0.004, 0.012))], 0.0017, m["horn"], hd)
            q = lathe("aunt_moon", [(0.0, 0.0), (0.0060, 0.0), (0.0064, 0.0002)], m["mglint"], hd, (0, 0, 0), 30, False)
            q.visible_shadow = q.visible_diffuse = False
            self.gl.append((q, at))
        D.tube("aunt_bridge", [V3((-0.0062, -0.1035, 0.0100)), V3((0, -0.1055, 0.0125)), V3((0.0062, -0.1035, 0.0100))], 0.0019, m["horn"], hd)
        self.moons(0)
        self.hide()

    def moons(self, k, at=(0.004, 0.009), size=1.0):
        """k: how much of it there is; at: where in the glass (x, z)."""
        for q, M in self.gl:
            q.hide_render = k <= 0
            q.matrix_local = M @ tr((at[0], -0.0016, at[1])) @ rot(PI / 2, 4, "X") @ Matrix.Scale(size, 4)
        self.h.m_k = None if False else 0

    def pose(self, M, face=None, **kw):
        super().pose(M, face, **kw)
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.16


def nephew(m):
    """Me, eleven: short curls, a teal T-shirt, shorts."""
    return SL.pupil(m, "me", 0.80, "juskin", "juhand", "junail", "curly", "boy", "t_teal", "khak", "shoe_w", curls=True, short=True, iris="juiris")


def auntarm(m, name="au", s=1):
    """Her bare arm with two bracelets."""
    return KH.Arm(name, dict(m, nskin=m["aunts"], nnail=m["auntn"], blouse=m["coral"], gold=m["sbrass"]), s)


def myarm(m, name="my_", s=1):
    return VD.Arm(name, dict(m, boyskin=m["juhand"], nnail=m["junail"], pyj=m["pjs"], pyja=m["pjs"]), s)


class Frog:
    """A tree frog that has chosen a very quiet place to sit. set(M, puff)."""

    def __init__(self, m):
        self.root, self.th = B.frog(dict(m, frog=m["swfrog"], frogb=m["swfrogb"], gold=m["swgold"], dark=m["taxik"]))
        self.sz = tuple(self.th.scale)
        self.set()

    def set(self, M=None, puff=0.0):
        self.root.matrix_world = M if M is not None else FAR
        self.th.scale = tuple(q * (1 + 0.55 * puff) for q in self.sz)


# ---------------------------------------------------------------- the house with the round lamp
class Home:
    """Its window wall looks along +Y; the room is behind it. set(on, lamp 0..1, hat (world matrix or None)). Everything in the room is measured from the window sill."""

    def __init__(self, m, sc):
        self.m = m
        r = self.root = H.empty("sw_home", None, (HX, HY, HF))
        w, d, h = 2.35, 4.2, 2.5
        W0, W1, X = 0.90, 1.98, 0.66                            # the window
        self.sill = V3((HX, HY - 0.10, HF + W0))
        for key, y, t in (("wallg", -0.10, 0.03), ("boards", 0.03, 0.03)):    # inside green, outside white boards
            P = [(-w, -X, 0, h), (X, w, 0, h), (-X, X, 0, W0), (-X, X, W1, h)]
            for i, (a, b, c, e_) in enumerate(P):
                n = max(1, round((e_ - c) / 0.155))
                for k in range(n):
                    z0, z1 = c + (e_ - c) * k / n, c + (e_ - c) * (k + 1) / n
                    bx("sw_brd", ((a + b) / 2, y + 0.0009 * (k % 2), (z0 + z1) / 2), (b - a, t, z1 - z0 - 0.004), m[key], r, 0.002)
        bx("sw_gapk", (-(w + X) / 2, -0.035, h / 2), (w - X, 0.09, h), m["taxik"], r, 0.0), bx("sw_gapk", ((w + X) / 2, -0.035, h / 2), (w - X, 0.09, h), m["taxik"], r, 0.0)
        bx("sw_gapk", (0, -0.035, W0 / 2), (2 * X, 0.09, W0), m["taxik"], r, 0.0), bx("sw_gapk", (0, -0.035, (W1 + h) / 2), (2 * X, 0.09, h - W1), m["taxik"], r, 0.0)
        for y, dy in ((-0.125, 0.030), (0.058, 0.030)):         # the trim
            for s in (-1, 1):
                bx("sw_trim", (s * (X + 0.045), y, (W0 + W1) / 2), (0.09, dy, W1 - W0), m["frame_"], r, 0.004)
            bx("sw_trim", (0, y, W1 + 0.05), (2 * X + 0.22, dy + 0.012, 0.10), m["frame_"], r, 0.004)
        for s in (-1, 1):
            bx("sw_jamb", (s * (X - 0.012), -0.035, (W0 + W1) / 2), (0.024, 0.18, W1 - W0), m["frame_"], r, 0.002)
        bx("sw_jamb", (0, -0.035, W1 - 0.012), (2 * X - 0.05, 0.17, 0.024), m["frame_"], r, 0.002)
        bx("sw_sill", (0, -0.110, W0 - 0.020), (2 * X + 0.30, 0.36, 0.040), m["frame_"], r, 0.006)
        for s in (-1, 1):                                       # shutters, folded back outside
            q = H.empty("sw_shute", r, (s * (X + 0.02), 0.080, 0))
            q.rotation_euler.z = s * 0.16
            bx("sw_shutf", (s * 0.33, 0.02, (W0 + W1) / 2), (0.62, 0.03, W1 - W0), m["shut_"], q, 0.004)
            for k in range(13):
                bx("sw_slat", (s * 0.33, 0.042, W0 + 0.08 + 0.077 * k), (0.50, 0.020, 0.050), m["shut_"], q, 0.002, (0.5, 0, 0))
        bx("sw_fl", (0, -d / 2 + 0.05, -0.05), (2 * w, d + 0.1, 0.10), m["floorw"], r, 0.0), bx("sw_ce", (0, -d / 2 + 0.05, h + 0.05), (2 * w, d + 0.1, 0.10), m["boards"], r, 0.0)
        for s in (-1, 1):
            bx("sw_side", (s * (w + 0.04), -d / 2 + 0.05, h / 2), (0.08, d + 0.18, h), m["wallg"], r, 0.0)
        bx("sw_back", (0, -d + 0.02, h / 2), (2 * w, 0.08, h), m["wallg"], r, 0.0)
        # outside: legs, roof, a stair, the rest of the house
        for x in (-w - 1.9, -w, 0, w):
            for y in (-0.15, -2.1, -d + 0.2):
                bx("sw_stl", (x, y, -HF / 2 - 0.45), (0.17, 0.17, HF + 0.7), m["postw"], r, 0.0)
        bx("sw_wing", (-w - 1.05, -d / 2, h / 2), (1.94, d, h), m["boards"], r, 0.0), bx("sw_wingf", (-w - 1.05, -d / 2, -0.05), (2.1, d + 0.2, 0.10), m["floorw"], r, 0.0)
        bx("sw_dr", (-w - 1.05, 0.012, 1.02), (0.86, 0.03, 2.0), m["shut_"], r, 0.004)
        for k in range(9):
            bx("sw_st", (-w - 1.05, 0.40 + 0.25 * k, -0.16 - 0.225 * k), (0.95, 0.28, 0.05), m["floorw"], r, 0.004)
        x0, x1 = -w - 2.4, w + 0.45
        o = E.solid("sw_rf", [(x0, 0.75, h - 0.02), (x1, 0.75, h - 0.02), (x1, -d - 0.6, h - 0.02), (x0, -d - 0.6, h - 0.02), (x0, -d / 2, h + 1.45), (x1, -d / 2, h + 1.45)], [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)], m["zinc"], r, False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.05
        # inside, by the window: curtains, the lamp, its hat
        import belle as BL
        for s in (-1, 1):
            BL.curtain("sw_cur", *sorted((s * 0.62, s * 1.02)), -0.205, W0 - 0.55, W1 + 0.13, m["curt"], r)
        D.tube("sw_rod", [V3((-1.15, -0.205, W1 + 0.150)), V3((1.15, -0.205, W1 + 0.150))], 0.011, m["sbrass"], r)
        e = self.lamp = H.empty("sw_lampe", r, (0.0, -0.155, W0))
        self.R = 0.098
        lathe("sw_foot", [(0.0, 0.0), (0.066, 0.0), (0.070, 0.006), (0.060, 0.020), (0.046, 0.028), (0.040, 0.030)], m["floorw"], e, (0, 0, 0), 48, False)
        ball = lathe("sw_globe", [(self.R * S(PI * i / 36), -self.R * C(PI * i / 36)) for i in range(37)], m["lampf"], e, (0, 0, 0), 60, False)
        ball.location.z = 0.022 + self.R
        ball.visible_shadow = False
        me = ball.data                                          # its pattern is drawn as if it were as big as the real one
        for v in me.vertices:
            v.co /= self.R
        ball.scale = (self.R,) * 3
        self.ball = ball
        self.sw = bx("sw_swt", (0.058, -0.020, 0.013), (0.012, 0.018, 0.010), m["sbrass"], e, 0.003)
        li = bpy.data.lights.new("sw_lampl", "POINT")
        li.shadow_soft_size, li.color = 0.09, (1.0, 0.80, 0.50)
        self.li = li
        q = bpy.data.objects.new("sw_lampl", li)
        q.parent, q.location, q.visible_camera, q.visible_glossy = e, (0, 0, 0.022 + self.R), False, False
        sc.collection.objects.link(q)
        self.hat = self._hat(m)
        self.halo = HU.halo("sw_lamph", (1.0, 0.72, 0.38))
        self.obs = [o for o in fam(r) if o.type not in ("EMPTY", "LIGHT")]
        self.set()

    def _hat(self, m):
        """A knitted hat, open below; its origin is the middle of the rim."""
        e = H.empty("sw_hat")
        n, rows = 132, []
        for j in range(44):
            v = j / 43
            z = 0.205 * v
            q = 0.112 * math.sqrt(max(0.0, 1 - max(0.0, (v - 0.30) / 0.70) ** 2.4)) + 0.004
            rows.append([(C(a) * q * (1 + 0.018 * S(33 * a) * (v < 0.94)), S(a) * q * (1 + 0.018 * S(33 * a) * (v < 0.94)), z + 0.0016 * S(2 * PI * 14 * v)) for a in [2 * PI * i / n for i in range(n)]])
        o = D.loft("sw_hatk", rows, m["kwool"], e, cap=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = -0.006
        lathe("sw_hatb", [(0.109, 0.0), (0.123, 0.004), (0.126, 0.024), (0.122, 0.046), (0.110, 0.050)], m["kwool2"], e, (0, 0, 0), 90, False)
        r = np.random.default_rng(2)
        L = []
        for _ in range(900):
            d = r.normal(size=3)
            d /= np.linalg.norm(d)
            L.append([tuple(np.array((0, 0, 0.222)) + d * q) for q in (0.004, 0.020, 0.036 * r.uniform(0.85, 1.1))])
        E.tubes("sw_pom", L, 0.0011, m["kwool2"], e, 4)
        return e

    def set(self, on=False, lamp=0.0, hat=None, cam=None, glow=0.0, e=9.0, wide=0.62):
        for o in self.obs:
            o.hide_render = not on
        self.hat.matrix_world = hat if on and hat is not None else FAR
        self.m["lampk"].default_value = 0.05 + 1.15 * lamp
        self.li.energy = e * lamp * on
        at = self.root.matrix_world @ self.lamp.matrix_local @ V3((0, 0, 0.022 + self.R))
        if cam is not None and on and glow:
            self.halo(tuple(at), cam, wide, glow)
        else:
            self.halo((0, 0, -300), (0, 0, 0), 1, 0)


class Clouds:
    """Grey rags high up that drift in front of the moon. set(cam, direction, k): k 0 far to the left of it .. 1 right on it."""

    def __init__(self, n=14):
        self.p = E.Puffs("sw_cloud", n, True)
        r = random.Random(6)
        self.q = [(r.uniform(-1, 1) * 78, r.uniform(-1, 1) * 24, r.uniform(34, 62), r.uniform(0, 60)) for _ in range(n)]
        for k, q in enumerate(((0, 0, 104, 0), (-34, 6, 92, 9), (30, -5, 96, 21), (4, 12, 88, 33), (-8, -10, 90, 47))):
            self.q[k] = q                                       # the thick middle: behind it there is no moon
        self.n = n

    def set(self, cam=None, d=None, x=0.0, a=0.9, col=(0.030, 0.040, 0.062), t=0.0):
        for k, (u, v, r, w) in enumerate(self.q):
            if cam is None:
                self.p.set(k, (0, 0, -300), (0, 0, 0), 1, 0.0, col, 0.0)
                continue
            d_ = V3(d).normalized()
            sx = d_.cross(V3((0, 0, 1))).normalized()
            up = sx.cross(d_)
            p = V3(cam) + d_ * (600 + 3 * k) + sx * (u + x) + up * v
            self.p.set(k, tuple(p), tuple(cam), r, a, col, w + 0.05 * t)

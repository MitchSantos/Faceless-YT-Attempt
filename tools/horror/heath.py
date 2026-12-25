"""EP69: a heath in the east of the Netherlands on a foggy night. A bike whose lamp only burns while the front wheel turns, a boy with a flat tire,
a gate that is always open, three women made of fog, a hall with black and white tiles."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import gogae as GG
import hag as H
import hameln as HA
import hunan as HU
import khlong as KH
import machi as MA
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import varde as VD
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
RX, HX, BX_, MX = 90.0, 160.0, 205.0, 235.0                     # the rink, the hall at home, my room, the hill cut open
WR, FA, BA = 0.345, 0.62, -0.48                                 # the bike: wheel radius, front axle, rear axle
LAMP = V3((0, 0.545, 0.835))                                    # its lamp, on the fork
GY, LY, HY = 86.0, 44.0, 122.0                                  # along the path: the gate, the boy, home
MND = ((-13.5, 36.0, 7.0, 2.7), (-17.0, 53.0, 8.2, 3.3), (-12.8, 69.0, 6.6, 2.5))
fam, show, bx, lathe, ease = GG.fam, GG.show, A.bx, A.lathe, A.ease


def px(y):
    """The middle of the path."""
    return 0.85 * np.sin(np.asarray(y) / 17.0) + 0.30 * np.sin(np.asarray(y) / 7.3 + 1.0)


def way(y):
    """How the path is turned there (0: along +Y, + to the left)."""
    return -math.atan(float(px(y + 0.05) - px(y - 0.05)) / 0.1)


def hump(x, y):
    z = np.zeros_like(x)
    for a, b, r, h in MND:
        d = np.clip(np.hypot(x - a, (y - b) * 0.94) / r, 0, 1)
        z = np.maximum(z, h * (0.5 + 0.5 * np.cos(PI * d)) ** 0.85)
    return z


def land(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    off = np.clip((np.abs(x - px(y)) - 1.1) / 3.0, 0, 1)
    return hump(x, y) + off * (0.16 * V.nz(x, y, 0.16, 3) + 0.07 * V.nz(x, y, 0.7, 8) + 0.05)


def lz(x, y):
    return float(land(x, y)[0])


# ---------------------------------------------------------------- air and cloth
def air(m, k=0.085):
    """Fog between me and the thing, unless it has some already."""
    if not any(n.type == "CAMERA" for n in m.node_tree.nodes):
        BI.air(m, k)
    return m


_AIR = [0, []]


def thick(k):
    """How thick the fog is everywhere: 0.085 on the path, 0.02 when one can see across the heath."""
    if len(bpy.data.materials) != _AIR[0]:
        _AIR[0], _AIR[1] = len(bpy.data.materials), []
        for m in bpy.data.materials:
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "CAMERA" and n.outputs["View Distance"].links:
                        _AIR[1].append(n.outputs["View Distance"].links[0].to_node.inputs[1])
    for q in _AIR[1]:
        q.default_value = -k


def soil():
    """Pale sand where people ride, dark peat under the heather. The mesh carries `road` 0..1."""
    m = D.mat("ht_soil", (0.255, 0.236, 0.200), 1.0, (0.176, 0.160, 0.134), 3.0, 0.5)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    at, mx, ns, rp = (nt.nodes.new("ShaderNode" + k) for k in ("Attribute", "MixRGB", "TexNoise", "ValToRGB"))
    at.attribute_name = "road"
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 1.8, 9
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.35, 0.68
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.036, 0.034, 0.028, 1), (0.082, 0.074, 0.056, 1)
    nt.links.new(nt.nodes["Texture Coordinate"].outputs["Object"], ns.inputs["Vector"]), nt.links.new(ns.outputs["Fac"], rp.inputs[0])
    nt.links.new(at.outputs["Fac"], mx.inputs[0]), nt.links.new(rp.outputs[0], mx.inputs[1]), nt.links.new(src, mx.inputs[2]), nt.links.new(mx.outputs[0], p.inputs["Base Color"])
    return m


def strata():
    """A cut through a hill: turf, grey bleached sand, a rusty band, yellow sand. The mesh carries `deep` in metres."""
    m = D.mat("ht_strata", (0.30, 0.25, 0.18), 1.0, (0.21, 0.17, 0.12), 2.2, 0.8)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    at, ns, ad, mr, rp, mx = (nt.nodes.new("ShaderNode" + k) for k in ("Attribute", "TexNoise", "Math", "MapRange", "ValToRGB", "MixRGB"))
    at.attribute_name = "deep"
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value = 2.6, 7
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.34
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.17, 1.77
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.022, 0.018, 0.014, 1), 1.0, (0.250, 0.180, 0.100, 1)
    for q, c in ((0.085, (0.030, 0.024, 0.018, 1)), (0.115, (0.205, 0.195, 0.178, 1)), (0.215, (0.170, 0.158, 0.140, 1)), (0.245, (0.040, 0.026, 0.018, 1)), (0.300, (0.165, 0.080, 0.034, 1)), (0.42, (0.265, 0.185, 0.098, 1))):
        k = e.new(q)
        k.color = c
    nt.links.new(nt.nodes["Texture Coordinate"].outputs["Object"], ns.inputs["Vector"]), nt.links.new(ns.outputs["Fac"], ad.inputs[0]), nt.links.new(at.outputs["Fac"], ad.inputs[2])
    nt.links.new(ad.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs["Result"], rp.inputs[0])
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.55
    nt.links.new(rp.outputs[0], mx.inputs[1]), nt.links.new(src, mx.inputs[2])
    g = nt.nodes.new("ShaderNodeGamma")
    g.inputs[1].default_value = 0.72
    nt.links.new(mx.outputs[0], g.inputs[0]), nt.links.new(g.outputs[0], p.inputs["Base Color"])
    return m


def ghost(name, col, e=0.10, z0=0.05, z1=0.95, edge=1.7, noisy=0.55):
    """Fog that has the shape of somebody: no hard edge, nothing below the knees. Returns (material, how much of it, z0, z1)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new

    def math_(op, a, b):
        n = N("Math")
        n.operation = op
        for i, q in enumerate((a, b)):
            if hasattr(q, "links"):
                ln(q, n.inputs[i])
            else:
                n.inputs[i].default_value = q
        return n.outputs[0]
    ge, sx, mr, lw, tc, no, va, df, em, ad, tp, mx, ou = (N(k) for k in ("NewGeometry", "SeparateXYZ", "MapRange", "LayerWeight", "TexCoord", "TexNoise", "Value", "BsdfDiffuse", "Emission", "AddShader", "BsdfTransparent", "MixShader", "OutputMaterial"))
    ln(ge.outputs["Position"], sx.inputs[0]), ln(sx.outputs["Z"], mr.inputs["Value"])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = z0, z1
    lw.inputs["Blend"].default_value = 0.5
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.2, 5
    ln(tc.outputs["Object"], no.inputs["Vector"])
    body = math_("SUBTRACT", 1.0, math_("POWER", lw.outputs["Facing"], edge))
    wool = math_("ADD", 1.0 - noisy, math_("MULTIPLY", no.outputs["Fac"], 2 * noisy))
    al = math_("MULTIPLY", math_("MULTIPLY", body, wool), math_("MULTIPLY", mr.outputs["Result"], va.outputs[0]))
    al = math_("MINIMUM", al, 1.0)
    df.inputs["Color"].default_value = em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = e
    ln(df.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(al, mx.inputs[0]), ln(tp.outputs[0], mx.inputs[1]), ln(ad.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    va.outputs[0].default_value = 1.0
    return m, va.outputs[0], mr.inputs["From Min"], mr.inputs["From Max"]


def dissolve(m, z0=0.0, z1=0.6):
    """A copy of a material that can go to fog from the feet up. Returns (material, how far 0..1, height socket)."""
    m = m.copy()
    nt = m.node_tree
    N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    ge, sx, no, m1, ad, mr, mu, tp, mx = (N(k) for k in ("NewGeometry", "SeparateXYZ", "TexNoise", "Math", "Math", "MapRange", "Math", "BsdfTransparent", "MixShader"))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 5.0, 6
    ln(ge.outputs["Position"], sx.inputs[0]), ln(ge.outputs["Position"], no.inputs["Vector"])
    m1.operation, ad.operation, mu.operation = "MULTIPLY_ADD", "ADD", "MULTIPLY"
    m1.inputs[1].default_value, m1.inputs[2].default_value = 0.55, -0.275
    ln(no.outputs["Fac"], m1.inputs[0]), ln(sx.outputs["Z"], ad.inputs[0]), ln(m1.outputs[0], ad.inputs[1]), ln(ad.outputs[0], mr.inputs["Value"])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = z0, z1
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
    ln(mr.outputs["Result"], mu.inputs[0])
    mu.inputs[1].default_value = 0.0
    ln(mu.outputs[0], mx.inputs[0]), ln(src, mx.inputs[1]), ln(tp.outputs[0], mx.inputs[2]), ln(mx.outputs[0], out.inputs["Surface"])
    return m, mu.inputs[1], mr.inputs["From Max"]


def mats():
    m = dict(GG.mats())
    n, g = D.mat, Q.gloss
    j = lambda nm, a, b: g(D.mat(nm, a, 0.46, b, 9.0, 0.10), 0.46, 0.40)     # noqa: E731  shiny padded cloth
    m.update(
        htsoil=soil(), stemh=n("ht_stem", (0.070, 0.058, 0.044), 1.0, (0.044, 0.036, 0.028), 40, 0.1), flowh=n("ht_flow", (0.150, 0.074, 0.112), 1.0, (0.098, 0.052, 0.072), 60, 0.1),
        moor=n("ht_moor", (0.300, 0.262, 0.170), 1.0, (0.205, 0.172, 0.108), 8, 0.1), junip=n("ht_junip", (0.030, 0.044, 0.030), 1.0, (0.018, 0.028, 0.020), 20, 0.1), barkh=n("ht_bark", (0.30, 0.30, 0.28), 0.9, (0.09, 0.085, 0.08), 9, 0.4),
        frame=g(n("ht_frame", (0.022, 0.110, 0.108), 0.30), 0.28, 0.55), frame2=g(n("ht_frame2", (0.075, 0.082, 0.095), 0.34), 0.34, 0.5), rubb=n("ht_rubb", (0.022, 0.022, 0.024), 0.85, (0.034, 0.034, 0.036), 90, 0.2),
        chr_=BI._metal(n("ht_chr", (0.56, 0.58, 0.60), 0.22), 0.92), alu=BI._metal(n("ht_alu", (0.38, 0.40, 0.42), 0.42, (0.30, 0.31, 0.33), 30, 0.05), 0.8), sadl=g(n("ht_sadl", (0.036, 0.030, 0.026), 0.5, (0.050, 0.042, 0.036), 50, 0.1), 0.45, 0.4),
        redr=g(n("ht_redr", (0.42, 0.020, 0.016), 0.2), 0.18, 0.6), gatew=n("ht_gatew", (0.62, 0.63, 0.60), 0.72, (0.40, 0.41, 0.38), 3.2, 0.35), postw=n("ht_postw", (0.200, 0.180, 0.155), 0.95, (0.115, 0.102, 0.088), 5, 0.6),
        jackn=j("ht_jackn", (0.045, 0.085, 0.120), (0.034, 0.066, 0.094)), jackg=j("ht_jackg", (0.250, 0.262, 0.262), (0.200, 0.212, 0.212)), jackc=j("ht_jackc", (0.040, 0.046, 0.060), (0.030, 0.034, 0.046)),
        capk=n("ht_capk", (0.105, 0.130, 0.150), 0.95, (0.070, 0.088, 0.104), 210, 0.3), capc=n("ht_capc", (0.052, 0.074, 0.110), 0.95, (0.036, 0.052, 0.080), 210, 0.3), blondh=n("ht_blond", (0.330, 0.250, 0.140), 0.6, (0.245, 0.180, 0.096), 420, 0.05),
        brownk=n("ht_brownk", (0.115, 0.068, 0.038), 0.6, (0.082, 0.048, 0.027), 420, 0.05), greyk=n("ht_greyk", (0.150, 0.145, 0.138), 0.7, (0.090, 0.086, 0.082), 420, 0.05), amberb=g(n("ht_amber", (0.62, 0.235, 0.030), 0.18, (0.44, 0.140, 0.016), 60, 0.02), 0.14, 0.7))
    m["myskin"] = n("ht_myskin", (0.640, 0.440, 0.335), 0.5, (0.560, 0.370, 0.275), 26, 0.06)
    m["trailm"] = n("ht_trail", (0.330, 0.350, 0.340), 1.0, (0.240, 0.255, 0.250), 3, 0.2)
    m.update(rkyard=n("ht_yard", (0.250, 0.262, 0.270), 0.9, (0.150, 0.158, 0.166), 1.3, 0.5), rkwood=n("ht_rkwood", (0.062, 0.100, 0.112), 0.75, (0.040, 0.068, 0.078), 6, 0.35), rkdoor=g(n("ht_rkdoor", (0.040, 0.066, 0.092), 0.5, (0.030, 0.050, 0.072), 7, 0.2), 0.45, 0.4), rkroof=n("ht_rkroof", (0.060, 0.062, 0.066), 0.95, (0.040, 0.041, 0.044), 9, 0.4),
             rksnow=n("ht_rksnow", (0.60, 0.64, 0.68), 0.8, (0.50, 0.54, 0.58), 5, 0.3), mdsoil=strata(), mddark=n("ht_mddark", (0.050, 0.042, 0.034), 1.0, (0.030, 0.025, 0.020), 5, 0.6), mdstone=n("ht_mdstone", (0.270, 0.262, 0.250), 0.92, (0.160, 0.152, 0.142), 3.4, 0.6), mdpot=n("ht_mdpot", (0.300, 0.165, 0.092), 0.85, (0.200, 0.105, 0.060), 14, 0.35),
             hsbrick=BZ.blocks("ht_hsbrick", (0.200, 0.090, 0.060), (0.130, 0.058, 0.042), (0.25, 0.235, 0.21), 0.22, 0.066, 0.4, False, 0.010), hsthat=n("ht_hsthat", (0.150, 0.132, 0.098), 1.0, (0.090, 0.078, 0.058), 16, 0.6), hdoor=g(n("ht_hdoor", (0.028, 0.088, 0.066), 0.35, (0.022, 0.070, 0.054), 5, 0.1), 0.32, 0.5),
             hltile=Q.tiles("ht_hltile", (0.050, 0.052, 0.056), (0.50, 0.49, 0.45), 0.245, 0.24), hlceil=n("ht_hlceil", (0.42, 0.40, 0.36), 0.9), hlwall=n("ht_hlwall", (0.300, 0.310, 0.275), 0.9, (0.260, 0.270, 0.240), 2.2, 0.12), hlwain=g(n("ht_hlwain", (0.42, 0.42, 0.38), 0.5, (0.36, 0.36, 0.32), 3, 0.1), 0.45, 0.4), hlpane=n("ht_hlpane", (0.030, 0.045, 0.055), 0.15),
             hlc0=n("ht_hlc0", (0.150, 0.110, 0.066), 0.95, (0.105, 0.076, 0.046), 210, 0.2), hlc1=n("ht_hlc1", (0.056, 0.070, 0.088), 0.9, (0.040, 0.050, 0.064), 210, 0.2), hlc2=n("ht_hlc2", (0.105, 0.045, 0.040), 0.95, (0.076, 0.032, 0.030), 210, 0.2), hlwood=n("ht_hlwood", (0.180, 0.110, 0.062), 0.55, (0.115, 0.068, 0.038), 7, 0.15), hlrun=n("ht_hlrun", (0.095, 0.050, 0.044), 1.0, (0.060, 0.034, 0.032), 260, 0.4), hlmat=n("ht_hlmat", (0.120, 0.092, 0.058), 1.0, (0.076, 0.058, 0.038), 300, 0.7),
             rmwall=n("ht_rmwall", (0.150, 0.180, 0.200), 0.9, (0.130, 0.158, 0.176), 2.5, 0.1), rmsheet=n("ht_rmsheet", (0.52, 0.52, 0.50), 0.9), rmquilt=n("ht_rmquilt", (0.110, 0.140, 0.170), 0.95, (0.080, 0.104, 0.130), 260, 0.25))
    m["dnail"] = n("ht_nail", (0.700, 0.500, 0.420), 0.35)
    for q in m.values():
        if hasattr(q, "node_tree") and q.use_nodes and q.name.startswith("ht_"):
            air(q)
    return m


# ---------------------------------------------------------------- the bike
def torus_x(name, R, r, m, par, n=72, k=12, wide=1.0):
    """A ring round the X axis."""
    a, b = 2 * PI * np.arange(n) / n, 2 * PI * np.arange(k) / k
    v = np.stack([np.tile(r * wide * np.sin(b), n), ((R + r * np.cos(b))[None] * np.cos(a)[:, None]).ravel(), ((R + r * np.cos(b))[None] * np.sin(a)[:, None]).ravel()], 1)
    f = [(i * k + q, i * k + (q + 1) % k, (i + 1) % n * k + (q + 1) % k, (i + 1) % n * k + q) for i in range(n) for q in range(k)]
    return E.solid(name, v, f, m, par)


def guard(name, R, a0, a1, w, m, par, at, n=44):
    """A mudguard: a strip round the wheel from angle a0 to a1 (0 = front, 90 = top)."""
    rows = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        rows.append([(q * w, at[1] + C(a) * (R - 0.012 * abs(q) ** 2.2), at[2] + S(a) * (R - 0.012 * abs(q) ** 2.2)) for q in np.linspace(-1, 1, 9)])
    o = D.loft(name, rows, m, par, cap=False, closed=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0025
    return o


class Bike:
    """A plain Dutch bike. Origin on the ground under the pedals, it rides to +Y. set(M, metres, steer, on, cam): the lamp burns with `on`."""

    def __init__(self, m, sc, name="bk", paint="frame", warm=True, flat=False):
        self.name, self.warm = name, warm
        r = self.root = H.empty(name)
        self.stm = H.empty(name + "_st", r)                     # what turns with the handlebar
        fz = WR - (0.030 if flat else 0.0)
        self.fw, self.rw = H.empty(name + "_fw", self.stm, (0, FA, fz)), H.empty(name + "_rw", r, (0, BA, WR))
        for k, e in enumerate((self.fw, self.rw)):
            t = torus_x(name + "_tyre", WR - 0.021, 0.021, m["rubb"], e)
            if flat and k == 0:                                 # no air in it
                for v in t.data.vertices:
                    if v.co.z < -fz + 0.004:
                        d = -fz + 0.004 - v.co.z
                        v.co.z, v.co.x = -fz + 0.004 + 0.0004 * d, v.co.x * (1 + 22 * d)
            torus_x(name + "_wall", WR - 0.036, 0.0095, m["whit"], e, k=8, wide=1.6)
            torus_x(name + "_rim", WR - 0.045, 0.009, m["chr_"], e, k=8, wide=1.5)
            L = []
            for i in range(36):
                a, b = 2 * PI * i / 36, 2 * PI * (i + (3 if i % 4 < 2 else -3)) / 36
                s = 1 if i % 2 else -1
                L.append([(s * 0.026, C(b) * 0.020, S(b) * 0.020), (s * 0.014, C((a + b) / 2) * 0.16, S((a + b) / 2) * 0.16), (0, C(a) * (WR - 0.046), S(a) * (WR - 0.046))])
            E.tubes(name + "_spoke", L, 0.0011, m["chr_"], e, 5)
            D.tube(name + "_hub", [V3((-0.034, 0, 0)), V3((0.034, 0, 0))], 0.017, m["alu"], e)
            D.tube(name + "_axle", [V3((-0.058, 0, 0)), V3((0.058, 0, 0))], 0.006, m["chr_"], e)
            a = 0.6
            self._cat(m, e, a)
        pt, ST = m[paint], self.stm
        T = lambda nm, P, q, mt=pt, par=r: D.tube(name + nm, [V3(p) for p in P], q, mt, par)      # noqa: E731
        hb, ht = V3((0, 0.435, 0.640)), V3((0, 0.375, 0.880))   # the head of the frame
        bb, se = V3((0, 0.0, 0.285)), V3((0, -0.155, 0.700))
        self.axis = (ht - hb).normalized()
        self.hb = hb
        T("_head", [hb, ht], 0.0205), T("_down", D.bez([hb + V3((0, -0.01, 0.03)), V3((0, 0.30, 0.42)), V3((0, 0.12, 0.31)), bb], 24), 0.0175)
        T("_top", D.bez([ht - self.axis * 0.05, V3((0, 0.22, 0.62)), V3((0, 0.02, 0.50)), bb.lerp(se, 0.45)], 24), 0.0155), T("_seatt", [bb, se], 0.0165), T("_post", [se, V3((0, -0.185, 0.785))], 0.0125, m["chr_"])
        T("_bb", [bb + V3((-0.036, 0, 0)), bb + V3((0.036, 0, 0))], 0.022)
        for s in (-1, 1):
            T("_stay", [bb + V3((s * 0.020, -0.02, 0)), V3((s * 0.040, -0.22, 0.300)), V3((s * 0.050, BA, WR))], 0.0095)
            T("_stay", [se + V3((s * 0.012, 0, -0.03)), V3((s * 0.040, -0.36, 0.480)), V3((s * 0.050, BA, WR))], 0.0085)
            T("_fork", D.bez([hb + V3((s * 0.026, 0.006, -0.012)), V3((s * 0.044, 0.475, 0.520)), V3((s * 0.046, 0.560, 0.390)), V3((s * 0.046, FA, fz))], 20), 0.0105, pt, ST)
            for y in (-0.36, -0.64):                            # the carrier's legs
                T("_leg", [V3((s * 0.052, BA, WR + 0.01)), V3((s * 0.062, y * 0.55 + BA * 0.45, 0.60)), V3((s * 0.062, y, 0.735))], 0.0045, m["rubb"])
        T("_crown", [hb + V3((-0.030, 0.006, -0.012)), hb + V3((0.030, 0.006, -0.012))], 0.013, pt, ST)
        for x in (-0.062, -0.020, 0.020, 0.062):
            T("_rack", [V3((x, -0.250, 0.735)), V3((x, -0.700, 0.735))], 0.0045, m["rubb"])
        for y in (-0.25, -0.40, -0.55, -0.70):
            T("_rack", [V3((-0.066, y, 0.733)), V3((0.066, y, 0.733))], 0.0045, m["rubb"])
        guard(name + "_mudf", WR + 0.022, 20, 162, 0.030, pt, ST, (0, FA, fz)), guard(name + "_mudr", WR + 0.022, 8, 208, 0.030, pt, r, (0, BA, WR))
        q = guard(name + "_white", WR + 0.0245, 186, 208, 0.030, m["whit"], r, (0, BA, WR), 10)
        q.scale = (1.02, 1, 1)
        q = lathe(name + "_tail", [(0.0001, 0.022), (0.014, 0.020), (0.022, 0.010), (0.024, 0.0), (0.0001, 0.0)], m["redr"], r, n=24)
        q.matrix_local = tr((0, BA - 0.262, 0.690)) @ rot(PI / 2, 4, "X")
        # the saddle
        rows = []
        for i in range(25):
            u = i / 24
            y, w = 0.115 - 0.255 * u, np.interp(u, (0, 0.08, 0.35, 0.60, 0.85, 1.0), (0.010, 0.026, 0.034, 0.066, 0.084, 0.050))
            z = 0.822 + 0.010 * S(PI * u) * -1 + 0.012 * max(0, u - 0.6) / 0.4
            rows.append([(C(a) * w, y - 0.185, z + (0.020 * S(a) if S(a) > 0 else 0.030 * S(a) * (0.6 + 0.4 * u))) for a in [2 * PI * j / 28 for j in range(28)]])
        D.loft(name + "_sadl", rows, m["sadl"], r)
        for s in (-1, 1):
            q = [V3((s * 0.040 + 0.0135 * C(a), -0.262 + 0.0135 * S(a), 0.765 + 0.040 * a / (2 * PI * 4))) for a in np.linspace(0, 2 * PI * 4, 60)]
            D.tube(name + "_spring", q, 0.0022, m["chr_"], r)
        T("_rail", [V3((-0.045, -0.262, 0.766)), V3((0, -0.185, 0.782)), V3((0.045, -0.262, 0.766))], 0.005, m["chr_"])
        # chain case, cranks
        n_ = 40
        out = [(0.040, *(np.array((0.0, 0.285)) + 0.098 * np.array((C(a), S(a))))) for a in np.linspace(-PI / 2 + 0.10, PI / 2 + 0.10, n_)] + [(0.040, *(np.array((BA, WR)) + 0.052 * np.array((C(a), S(a))))) for a in np.linspace(PI / 2 + 0.10, 1.5 * PI + 0.10, n_)]
        c = np.mean(np.array(out), 0)
        sh = lambda k, x: [(x, c[1] + (p[1] - c[1]) * k, c[2] + (p[2] - c[2]) * k) for p in out]    # noqa: E731
        D.loft(name + "_case", [sh(0.97, 0.034), sh(1.0, 0.038), sh(1.0, 0.052), sh(0.97, 0.056), sh(0.5, 0.0565), sh(0.02, 0.0565)], pt, r, cap=False)
        cr = self.crank = H.empty(name + "_crk", r, tuple(bb))
        self.ped = []
        for s in (-1, 1):
            D.tube(name + "_arm", [V3((s * 0.066, 0, 0)), V3((s * 0.074, 0, -s * 0.165))], 0.0085, m["chr_"], cr)
            e = H.empty(name + "_ped", cr, (s * 0.115, 0, -s * 0.165))
            bx(name + "_pedb", (0, 0, 0), (0.072, 0.086, 0.020), m["rubb"], e, 0.004)
            for y in (-0.040, 0.040):
                bx(name + "_pedr", (0, y * 1.09, 0), (0.050, 0.004, 0.012), m["amberb"], e, 0.001)
            self.ped.append(e)
        D.tube(name + "_spind", [V3((-0.066, 0, 0)), V3((0.066, 0, 0))], 0.008, m["chr_"], cr)
        self.stand_ = T("_kick", [V3((-0.030, -0.06, 0.270)), V3((-0.075, -0.075, 0.16)), V3((-0.135, -0.085, 0.006))], 0.0075, m["alu"])
        # the handlebar
        top = ht + self.axis * 0.115
        self.top = top
        T("_stem", [ht - self.axis * 0.01, top], 0.0125, m["chr_"], ST), lathe(name + "_nut", [(0.0001, -0.014), (0.021, -0.012), (0.021, 0.010), (0.012, 0.016), (0.0001, 0.016)], m["chr_"], ST, tuple(ht), n=20)
        self.grip = []
        P = [V3((0, 0.004, 0)), V3((0.07, 0.010, 0.010)), V3((0.16, 0.012, 0.030)), V3((0.225, -0.030, 0.045)), V3((0.243, -0.110, 0.038)), V3((0.250, -0.235, 0.020))]
        for s in (-1, 1):
            q = D.bez([V3((s * p.x, top.y + p.y, top.z + p.z)) for p in P], 40)
            T("_bar", q, 0.0110, m["chr_"], ST)
            g0, g1 = V3((s * 0.2445, top.y - 0.135, top.z + 0.0355)), V3((s * 0.250, top.y - 0.245, top.z + 0.0185))
            T("_grip", [g0, g0.lerp(g1, 0.5), g1], 0.0165, m["rubb"], ST)
            self.grip.append((g0.lerp(g1, 0.48), (g0 - g1).normalized()))
            D.tube(name + "_lever", D.bez([V3((s * 0.236, top.y - 0.060, top.z + 0.030)), V3((s * 0.232, top.y - 0.10, top.z - 0.022)), V3((s * 0.240, top.y - 0.225, top.z - 0.030))], 14), 0.0045, m["chr_"], ST)
            D.tube(name + "_cable", D.bez([V3((s * 0.232, top.y - 0.052, top.z + 0.026)), V3((s * 0.15, top.y + 0.13, top.z + 0.02)), V3((s * 0.03, top.y + 0.11, top.z - 0.10)), hb + V3((s * 0.020, 0.030, 0.10))], 24), 0.0032, m["rubb"], ST)
        be = self.bell = H.empty(name + "_bell", ST, (0.115, top.y + 0.010, top.z + 0.048))
        lathe(name + "_bellc", [(0.0285, 0.0), (0.0290, 0.004), (0.0265, 0.015), (0.017, 0.0235), (0.0001, 0.0265)], m["chr_"], be, n=36, cap=False)
        lathe(name + "_bellb", [(0.0001, -0.016), (0.012, -0.016), (0.012, -0.002), (0.0001, -0.002)], m["rubb"], be, n=20)
        # the lamp: a chrome egg on the fork, and the bottle that feeds it
        L_ = self.lamp = H.empty(name + "_lamp", ST, tuple(LAMP))
        z_y = rot(-PI / 2, 4, "X")                              # +z looks forward
        q = lathe(name + "_lb", [(0.0001, -0.078), (0.018, -0.074), (0.034, -0.056), (0.044, -0.026), (0.047, 0.0), (0.0485, 0.006), (0.0465, 0.011), (0.043, 0.0105), (0.0425, 0.004)], m["chr_"], L_, n=44, cap=False)
        q.matrix_local = z_y
        self.lm, self.lk = V.emit(name + "_lens", (1.0, 0.80, 0.46) if warm else (0.74, 0.90, 1.0), 0.0)
        self.lk.inputs["Base Color"].default_value, self.lk.inputs["Roughness"].default_value = (0.30, 0.31, 0.30, 1), 0.16
        q = lathe(name + "_lens", [(0.0430, 0.006), (0.036, 0.0125), (0.020, 0.0165), (0.0001, 0.0180)], self.lm, L_, n=44, cap=False)
        q.matrix_local, q.visible_shadow = z_y, False
        T("_lbrk", [hb + V3((0, 0.018, 0.09)), LAMP + V3((0, -0.040, -0.052)), LAMP + V3((0, -0.018, -0.040))], 0.006, m["chr_"], ST)
        dy = self.dyn = H.empty(name + "_dyn", ST)
        dy.matrix_local = tr((-0.052, 0.500, 0.590)) @ rot(-0.32, 4, "X") @ rot(0.10, 4, "Y")
        lathe(name + "_db", [(0.0001, -0.070), (0.010, -0.069), (0.0165, -0.060), (0.0190, -0.044), (0.0190, 0.012), (0.0165, 0.022), (0.0085, 0.028), (0.0085, 0.036), (0.0001, 0.036)], m["alu"], dy, n=36)
        self.roll = H.empty(name + "_drl", dy, (0, 0, 0.045))
        lathe(name + "_dr", [(0.0001, -0.009), (0.0118, -0.009), (0.0125, -0.006), (0.0125, 0.007), (0.0118, 0.010), (0.0001, 0.010)], m["chr_"], self.roll, n=24)
        for a in range(12):
            bx(name + "_drt", (C(a * PI / 6) * 0.0126, S(a * PI / 6) * 0.0126, 0), (0.0018, 0.0018, 0.013), m["alu"], self.roll, 0.0)
        T("_dbrk", [V3((-0.046, 0.487, 0.535)), V3((-0.052, 0.506, 0.575))], 0.006, m["alu"], ST)
        D.tube(name + "_wire", D.bez([V3((-0.052, 0.478, 0.525)), V3((-0.075, 0.46, 0.60)), V3((-0.040, 0.47, 0.74)), LAMP + V3((-0.01, -0.072, -0.012))], 26), 0.0022, m["rubb"], ST)
        # what the lamp does to the fog
        li = bpy.data.lights.new(name + "_spot", "SPOT")
        li.color, li.spot_blend, li.shadow_soft_size, li.spot_size, li.energy = (1.0, 0.82, 0.54) if warm else (0.74, 0.88, 1.0), 0.85, 0.022, math.radians(52), 0
        self.li, self.lo = li, bpy.data.objects.new(name + "_spot", li)
        sc.collection.objects.link(self.lo)
        self.lo.visible_glossy = False
        self.halo = HU.halo(name + "_halo", (1.0, 0.76, 0.42) if warm else (0.66, 0.86, 1.0))
        self.cones = [self._cone(name + f"_cone{k}", (1.0, 0.80, 0.50) if warm else (0.66, 0.84, 1.0), r1, L) for k, (r1, L) in enumerate(((1.30, 7.5), (0.62, 6.2)))]
        self.on = 0.0
        self.hide()

    def _cat(self, m, e, a):
        """A reflector between the spokes: one sees that the wheel turns."""
        q = bx(self.name + "_cat", (0, C(a) * 0.215, S(a) * 0.215), (0.010, 0.070, 0.026), m["amberb"], e, 0.003)
        q.rotation_euler = (a + PI / 2, 0, 0)

    def _cone(self, name, col, r1, L):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N, ln = (lambda k: nt.nodes.new("ShaderNode" + k)), nt.links.new
        tc, sx, ex, lw, sb, pw, m1, m2, no, m3, em, tp, ad, ou = (N(k) for k in ("TexCoord", "SeparateXYZ", "Math", "LayerWeight", "Math", "Math", "Math", "Math", "TexNoise", "Math", "Emission", "BsdfTransparent", "AddShader", "OutputMaterial"))
        ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["Y"], ex.inputs[1])
        ex.operation, ex.inputs[0].default_value = "POWER", 0.52                   # half as bright every metre
        lw.inputs["Blend"].default_value = 0.5
        sb.operation, sb.inputs[0].default_value = "SUBTRACT", 1.0
        ln(lw.outputs["Facing"], sb.inputs[1]), ln(sb.outputs[0], pw.inputs[0])
        pw.operation, pw.inputs[1].default_value, m1.operation, m2.operation, m3.operation = "POWER", 2.2, "MULTIPLY", "MULTIPLY", "MULTIPLY"
        ln(ex.outputs[0], m1.inputs[0]), ln(pw.outputs[0], m1.inputs[1]), ln(m1.outputs[0], m2.inputs[0])
        m2.inputs[1].default_value = 0.0
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.7, 5
        ge = N("NewGeometry")
        ln(ge.outputs["Position"], no.inputs["Vector"]), ln(no.outputs["Fac"], m3.inputs[0]), ln(m2.outputs[0], m3.inputs[1]), ln(m3.outputs[0], em.inputs["Strength"])
        em.inputs["Color"].default_value = (*col, 1)
        ln(em.outputs[0], ad.inputs[0]), ln(tp.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
        n = 56
        rows = [[(C(a) * (0.040 + (r1 - 0.040) * u), 0.02 + L * u, S(a) * (0.040 + (r1 - 0.040) * u)) for a in [2 * PI * i / n for i in range(n)]] for u in np.linspace(0, 1, 26)]
        o = D.loft(name, rows, m, None, cap=False)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        return o, m2.inputs[1]

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]

    def hide(self):
        self.root.matrix_world = FAR
        self.li.energy = 0
        self.halo((0, 0, -300), (0, 0, 0), 1, 0)
        for o, k in self.cones:
            o.hide_render = o.hide_viewport = True

    def set(self, M, dist=0.0, steer=0.0, on=0.0, cam=(0, 0, 0), e=170.0, lift=0.0, kick=False, front=None, beam=1.0, glow=1.0, pedal=None, warmth=1.0):
        """M: the bike on the ground, riding to its own +Y. dist: metres ridden. front: turns of the front wheel alone (metres). lift: the front wheel is that high."""
        M = M @ tr((0, BA, WR)) @ rot(math.asin(min(0.7, lift / (FA - BA))), 4, "X") @ tr((0, -BA, -WR))
        self.M = M
        self.root.matrix_world = M
        Sm = tr(self.hb) @ rot(steer, 4, self.axis) @ tr(-self.hb)
        self.stm.matrix_local = Sm
        self.fw.rotation_euler = (-(dist if front is None else front) / WR, 0, 0)
        self.rw.rotation_euler = (-dist / WR, 0, 0)
        self.roll.rotation_euler = (0, 0, (dist if front is None else front) / 0.0125 * 0.31)
        a = -dist / WR / 2.1 if pedal is None else pedal
        self.crank.rotation_euler = (a, 0, 0)
        for p in self.ped:
            p.rotation_euler = (-a, 0, 0)
        self.a = a
        self.stand_.hide_render = not kick
        self.Sm = M @ Sm
        self.eye = self.Sm @ (LAMP + V3((0, 0.03, 0)))
        d = (self.Sm.to_3x3() @ V3((0, 1, -0.085))).normalized()
        self.dir = d
        on = max(0.0, on)
        self.lk.inputs["Emission Strength"].default_value = 5.5 * on * glow
        self.li.energy = e * on
        self.lo.matrix_world = tr(self.eye) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4()
        far = (V3(cam) - self.eye).length
        self.halo(self.eye + d * 0.01, cam, 0.10 + 0.13 * min(far, 6.0) ** 0.8, (0.45 + 0.50 * min(1.0, far / 5.0)) * on * glow)
        for (o, k), q in zip(self.cones, (0.30, 0.50)):
            o.hide_render = o.hide_viewport = on * beam < 0.01
            k.default_value = q * on * beam
            o.matrix_world = tr(self.eye) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4()

    def pedal(self, s):
        """Where the pedal is in the world: s = -1 its left (-X), 1 its right."""
        return self.M @ V3((0, 0.0, 0.285)) + (self.M.to_3x3() @ (rot(self.a, 3, "X") @ V3((s * 0.115, 0, -s * 0.165))))

    def hand(self, s):
        """The grip on that side: (place, direction to the front) in the world."""
        p, d = self.grip[0 if s < 0 else 1]
        return self.Sm @ p, (self.Sm.to_3x3() @ d).normalized()


def roll_(y, side=0.0, lean=0.0):
    """The bike on the path at y."""
    return tr((float(px(y)) + side, y, 0.0)) @ rot(way(y), 4, "Z") @ rot(lean, 4, "Y")


# ---------------------------------------------------------------- the heath
def heather(rng, m, n=130, r=0.30, h=0.34):
    """One bush of dead heather: thin stems that spread, each with a rusty purple tip."""
    P = np.random.default_rng(rng.randrange(9999))
    v, f, mi = [], [], []

    def leaf(a, b, w, k):
        d = V3(b) - V3(a)
        s = d.cross(V3(P.normal(size=3))).normalized() * w
        i = len(v)
        v.extend([tuple(V3(a) - s), tuple(V3(a) + s), tuple(V3(b) + s * 0.5), tuple(V3(b) - s * 0.5)])
        f.append((i, i + 1, i + 2, i + 3)), mi.append(k)
    for _ in range(n):
        a, q = P.uniform(0, 2 * PI), math.sqrt(P.random()) * r
        p0 = np.array((C(a) * q * 0.45, S(a) * q * 0.45, -0.03))
        top = np.array((C(a) * q, S(a) * q, h * (1 - 0.45 * (q / r) ** 2) * P.uniform(0.70, 1.10)))
        mid = p0 * 0.4 + top * 0.6 + P.normal(size=3) * 0.02
        leaf(p0, mid, 0.0032, 0), leaf(mid, top, 0.0026, 0)
        for j in range(5):
            u = P.uniform(0.35, 1.0)
            c = mid + (top - mid) * u
            leaf(c, c + P.normal(size=3) * 0.014 + np.array((0, 0, 0.030)), 0.0062, 1 if P.random() < 0.72 else 0)
    me = bpy.data.meshes.new("ht_heather")
    me.from_pydata(v, [], f)
    me.materials.append(m["stemh"]), me.materials.append(m["flowh"])
    me.polygons.foreach_set("material_index", mi)
    return me


def fence(name, m, par, P, gap=2.6, h=1.05):
    """Old oak posts and two wires."""
    r = random.Random(7)
    a, b = V3(P[0]), V3(P[1])
    n = max(1, round((b - a).length / gap))
    q = [a.lerp(b, i / n) for i in range(n + 1)]
    w = [[], []]
    for p in q:
        z = lz(p.x, p.y)
        t = lathe(name + "_post", [(0.0001, -0.25), (0.052, -0.25), (0.050, 0.4), (0.046, h), (0.030, h + 0.03), (0.0001, h + 0.035)], m["postw"], par, (0, 0, 0), 12)
        t.location, t.rotation_euler = (p.x, p.y, z), (r.gauss(0, 0.04), r.gauss(0, 0.04), r.uniform(0, 6))
        for k, u in enumerate((0.55, 0.95)):
            w[k].append(V3((p.x, p.y - 0.05, z + h * u)))
    for k in (0, 1):
        D.tube(name + "_wire", w[k], 0.0028, m["alu"], par)


class Gate:
    """A white farm gate across the path at y = GY. set(open 0..1, shake)."""

    def __init__(self, m):
        self.x, y = float(px(GY)), GY
        r = self.root = H.empty("ht_gate", None, (self.x, y, 0))
        for s in (-1, 1):
            lathe("gt_post", [(0.0001, -0.3), (0.085, -0.3), (0.085, 1.36), (0.060, 1.42), (0.0001, 1.45)], m["postw"], r, (s * 1.22, 0, 0), 20)
        g = self.leaf = H.empty("gt_leaf", r, (-1.12, 0, 0))
        L = 2.20
        for i, z in enumerate((0.26, 0.48, 0.70, 0.93, 1.17)):
            bx("gt_bar", (L / 2, 0, z), (L, 0.030, 0.085), m["gatew"], g, 0.005)
        for x in (0.045, L - 0.045):
            bx("gt_stile", (x, 0.032, 0.72), (0.095, 0.034, 1.06), m["gatew"], g, 0.005)
        d = V3((L - 0.12, 0, 0.86))
        q = bx("gt_brace", (0, 0, 0), (d.length, 0.028, 0.080), m["gatew"], g, 0.005)
        q.location, q.rotation_euler = (L / 2, 0.034, 0.72), (0, -math.atan2(d.z, d.x), 0)
        for z in (0.34, 1.05):
            D.tube("gt_hinge", [V3((-0.030, 0.0, z)), V3((0.30, -0.020, z))], 0.010, m["iron"], g)
        e = self.latch = H.empty("gt_latch", g, (L - 0.10, -0.030, 0.93))
        D.tube("gt_bolt", [V3((-0.15, 0, 0)), V3((0.115, 0, 0))], 0.011, m["iron"], e)
        D.tube("gt_knob", [V3((-0.10, 0, 0)), V3((-0.10, -0.060, 0.0)), V3((-0.10, -0.070, -0.045))], 0.009, m["iron"], e)
        for x in (-0.13, 0.02):
            bx("gt_staple", (L - 0.10 + x, -0.026, 0.93), (0.022, 0.036, 0.050), m["iron"], g, 0.003)
        bx("gt_keep", (1.165, -0.026, 0.93), (0.050, 0.050, 0.070), m["iron"], r, 0.004)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on=True, k=0.0, bolt=0.0, shake=0.0):
        show(self.obs, on)
        self.leaf.rotation_euler = (0, 0, 1.62 * k + shake)
        self.latch.location.x = 2.10 - 0.09 * bolt


class Heath:
    def __init__(self, m, rng, sc):
        e = self.root = H.empty("ht_heath")
        X_ = np.concatenate([np.linspace(-62, -24, 46), np.linspace(-23.4, -2.0, 88), np.linspace(-1.92, 1.92, 97), np.linspace(2.0, 24, 74), np.linspace(25, 62, 34)])
        ys = np.concatenate([np.linspace(-34, -6, 50), np.linspace(-5.8, 128, 900)])
        X, Y = np.meshgrid(X_, ys)
        X = X + px(Y)
        x, y = X.ravel(), Y.ravel()
        d = np.abs(x - px(y))
        nz = V.nz(x, y, 0.55, 3)
        road = np.clip((0.94 + 0.20 * nz + 0.08 * V.nz(x, y, 2.6, 5) - d) / 0.24 + 0.5, 0, 1)
        z = land(x, y) + 0.030 * V.nz(x, y, 1.7, 9) * (1 - 0.8 * road) + 0.006 * V.nz(x, y, 9.0, 4)
        z -= 0.022 * road * np.exp(-(d / 0.22) ** 2) + 0.018 * road
        nx, ny = len(X_), len(ys)
        i = np.arange(nx * ny).reshape(ny, nx)
        o = self.ground = E.solid("ht_ground", np.stack([x, y, z], 1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m["htsoil"], e)
        o.data.attributes.new("road", "FLOAT", "POINT").data.foreach_set("value", road.astype(np.float32))
        self.sway = []

        def strew(name, me, n, near, far, s0, s1, sink=0.02, tufty=2.0):
            sp = []
            while len(sp) < n:
                b = rng.uniform(-30, 126)
                a = float(px(b)) + rng.choice((-1, 1)) * (near + (far - near) * rng.random() ** tufty)
                if any(math.hypot(a - q[0], b - q[1]) < q[2] * 0.72 and rng.random() < 0.75 for q in MND):
                    continue
                if abs(b - LY) < 2.6 and 0.4 < a - float(px(b)) < 3.0 or (abs(b - GY) < 0.5 and abs(a - float(px(b))) < 1.6) or b > 112:
                    continue
                sp.append((a, b, rng.uniform(s0, s1), rng.uniform(0, 6.28)))
            zz = land([q[0] for q in sp], [q[1] for q in sp])
            p = W.scatter(name, me, [(q[0], q[1], float(z_) - sink, q[2], q[3]) for q, z_ in zip(sp, zz)])
            p.parent = e
            self.sway.append(next(iter(p.children)))
        for k in range(3):
            strew(f"ht_he{k}", heather(random.Random(20 + k), m), 2700, 1.35, 26, 0.75, 1.55)
        strew("ht_moor", D.tuft(random.Random(4), m["moor"], 46, 0.34, 0.60), 2600, 1.02, 9, 0.6, 1.25, 0.01, 3.0)
        strew("ht_moor2", D.tuft(random.Random(5), m["moor"], 60, 0.62, 0.50), 700, 1.7, 22, 0.7, 1.3, 0.01)
        mm = dict(m, leaf=m["junip"])
        jp = [bpy.data.meshes.new_from_object(self._junip(rng, mm, k)) for k in range(2)]
        for k, (a, b, s) in enumerate(((5.6, 6, 1.0), (-6.2, 14, 1.2), (8.0, 21, 1.3), (-5.2, 26, 0.8), (6.8, 34, 1.1), (4.6, 38.6, 0.9), (5.4, 49, 1.2), (-5.8, 58, 0.8), (7.4, 60, 1.4), (5.0, 71, 0.9), (-5.0, 79, 1.1), (6.4, 81, 1.2), (12, 44, 1.5), (15, 66, 1.3), (11, 12, 1.2), (-4.4, -4, 0.9), (-7, 97, 1.1), (6, 101, 1.0))):
            o = bpy.data.objects.new("ht_jun", jp[k % 2])
            sc.collection.objects.link(o)
            a += float(px(b))
            o.parent, o.location, o.scale, o.rotation_euler = e, (a, b, lz(a, b) - 0.05), (s, s, s * rng.uniform(0.9, 1.15)), (0, 0, rng.uniform(0, 6))
        fence("ht_fl", m, e, ((float(px(GY)) - 1.3, GY, 0), (-34, GY + 2, 0))), fence("ht_fr", m, e, ((float(px(GY)) + 1.3, GY, 0), (36, GY + 1, 0)))
        # a little white signpost like a mushroom
        q = self.sign = H.empty("ht_sign", e, (float(px(LY - 2.4)) - 1.55, LY - 2.4, lz(float(px(LY - 2.4)) - 1.55, LY - 2.4)))
        lathe("ht_mush", [(0.0001, -0.10), (0.115, -0.10), (0.105, 0.26), (0.235, 0.275), (0.245, 0.300), (0.215, 0.400), (0.120, 0.445), (0.0001, 0.450)], m["whit"], q, (0, 0, 0), 44)
        self.obs = [o for o in fam(e) if o.type != "EMPTY"]
        self.on = True

    def _junip(self, rng, m, k):
        me = MA.bush(rng, m, 2600, (0.52, 0.52, 1.35))
        me.transform(tr((0, 0, 1.25)))
        o = bpy.data.objects.new("ht_junx", me)
        bpy.context.scene.collection.objects.link(o)
        o.hide_render = True
        o.location = (0, 0, -300)
        return o

    def set(self, on, t=0.0):
        if on != self.on:
            show(self.obs, on)
            self.on = on
        if on:
            for k, o in enumerate(self.sway):
                w = 1.3 * t + 1.9 * k
                o.rotation_euler = (0.030 * S(w), 0.026 * S(0.83 * w + 1), 0)


class Fog:
    """The fog itself: low sheets that drift, and soft clouds that can be put anywhere. sheets(t, cam, colour, k); clouds: .p.set(...)."""

    def __init__(self, rng):
        L = []
        for i in range(26):
            y = -8 + 5.0 * i + rng.uniform(-1.2, 1.2)
            L.append((float(px(y)) + rng.uniform(-4, 4), y, rng.uniform(11, 17), rng.uniform(1.3, 2.6), rng.uniform(0.34, 0.60)))
        self.m = TI.Mist(rng, L)
        self.p = E.Puffs("ht_puff", 34, True)

    def sheets(self, t, cam, col, k=1.0):
        self.m.set(t, cam, col, k)

    def hide(self):
        self.p.hide()

    def objs(self):
        return [q[0] for q in self.m.c] + [q[0] for q in self.p.p]


# ---------------------------------------------------------------- people
def youth(v, k=1.0):
    """The clay head of a grown man, made fourteen: full cheeks, a short narrow jaw, a small nose, bigger eyes sockets left alone."""
    z = v[:, 2].copy()
    low = np.clip((-0.004 - z) / 0.075, 0, 1) * np.clip((z + 0.160) / 0.030, 0, 1)
    v[:, 0] *= 1 - 0.150 * k * low * np.clip((0.050 - v[:, 1]) / 0.060, 0, 1)
    v[:, 2] = np.where(z > -0.118, 0.007 + (z - 0.007) * np.where(z < 0.007, 1 - 0.105 * k, 1.0), z + 0.0131 * k)
    for at, by, q in (((0.050, -0.052, -0.026), (0.0040, -0.0062, 0.0), 0.022), ((0.040, -0.066, -0.052), (0.0050, -0.0068, 0.0), 0.019), ((0.058, -0.022, -0.052), (0.0040, -0.0020, 0.0), 0.022), ((0.052, -0.066, 0.000), (-0.0010, 0.0030, 0.0), 0.014),
                      ((0.0, -0.106, -0.018), (0.0, 0.0065, 0.0030), 0.013), ((0.012, -0.098, -0.022), (-0.0014, 0.0020, 0.001), 0.009), ((0.026, -0.074, -0.082), (-0.0010, 0.0010, 0.003), 0.018)):
        v = SO.bump(v, at, tuple(k * c for c in by), q)
    return v


class Mens(BT.Homem):
    """Somebody in a padded jacket. cap: a knitted hat of that material, else his own short hair."""

    def __init__(self, m, name, k, skin, jack, trous, hair, warp=(), cap=None, pack=None, beard=0, seed=21, shoe="sadl", big=1.0, young=0.0):
        self.big = big
        was, BT.Cabeca = BT.Cabeca, GG.NaHead
        old = SO.warped
        SO.warped = lambda fn, cls, *a: old(lambda v: youth(fn(v), young) if young else fn(v), cls, *a)
        try:
            super().__init__(dict(m, leath=m[shoe]), name, k, skin, jack, trous, hair, "deacon", warp, beard=beard, seed=seed)
        finally:
            BT.Cabeca, SO.warped = was, old
        g = self.g
        for o in list(fam(g.root)):
            if o.name.startswith(("l_coat", "l_button", "l_pocket", "l_collar", name + "_sh")):
                bpy.data.objects.remove(o)
        tab = [(0.755, 0.150, 0.110, 0), (0.760, 0.184, 0.146, 0), (0.86, 0.196, 0.156, 0), (1.00, 0.198, 0.156, 0), (1.14, 0.210, 0.154, 0), (1.21, 0.214, 0.144, 0.002), (1.250, 0.194, 0.124, 0.005), (1.280, 0.140, 0.100, 0.006), (1.304, 0.088, 0.086, 0.006)]
        f = lambda z, c: float(np.interp(z, [q[0] for q in tab], [q[c] for q in tab]))    # noqa: E731
        rows = []
        for z in np.linspace(0.760, 1.300, 90):
            q = 1 + 0.045 * (abs(S(PI * (z - 0.76) / 0.075)) ** 0.5 - 0.6)
            rows.append((z, f(z, 1) * q, f(z, 2) * q, f(z, 3)))
        TI._loft(name + "_puff", rows, m[jack], g.root, 90, 0.9, 0.018, 5)
        for s in (-1, 1):
            D.loft(name + "_shp", [[(s * 0.158 + 0.066 * S(PI * j / 12) * C(a), 0.004 + 0.074 * S(PI * j / 12) * S(a), g.zs - 0.070 - 0.066 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m[jack], g.root)
        D.loft(name + "_col", [[(C(a) * q, 0.008 + S(a) * q * 0.98, z) for a in [2 * PI * i / 48 for i in range(48)]] for q, z in ((0.078, 1.262), (0.097, 1.284), (0.100, 1.300), (0.094, 1.313), (0.098, 1.328), (0.092, 1.342), (0.084, 1.346), (0.076, 1.336), (0.074, 1.290))], m[jack], g.root, cap=False)
        D.tube(name + "_zip", [V3((0, f(z, 3) - f(z, 2) - 0.006, z)) for z in np.linspace(0.79, 1.27, 14)], 0.0035, m["alu"], g.root)
        self.bag = []
        if pack:
            self.bag = [TI._loft(name + "_bag", TI.fine([(0.800, 0.090, 0.050, 0.225), (0.806, 0.130, 0.078, 0.225), (0.90, 0.142, 0.092, 0.232), (1.05, 0.140, 0.086, 0.228), (1.20, 0.128, 0.068, 0.212), (1.250, 0.100, 0.046, 0.200), (1.256, 0.060, 0.024, 0.200)]), m[pack], g.root, 70, 0.6, 0.03, 2)]
            for s in (-1, 1):                                   # his skates hang on it
                e = H.empty(name + "_skt", g.root, (s * 0.075, 0.345, 0.930))
                e.rotation_euler = (0.10, 0, PI / 2 + 0.12 * s)
                q = 26
                D.loft(name + "_boot", [[(cx + C(a) * w, S(a) * d, z) for a in [2 * PI * i / q for i in range(q)]] for z, w, d, cx in ((0.000, 0.112, 0.034, 0.030), (0.030, 0.116, 0.038, 0.030), (0.060, 0.080, 0.038, 0.000), (0.095, 0.056, 0.036, -0.036), (0.150, 0.052, 0.036, -0.046), (0.156, 0.044, 0.030, -0.046))], m["rubb"], e)
                bx(name + "_blade", (0.020, 0, -0.050), (0.360, 0.0035, 0.024), m["chr_"], e, 0.001)
                for x in (-0.06, 0.10):
                    D.tube(name + "_tubes", [V3((x, 0, 0.002)), V3((x, 0, -0.042))], 0.009, m["alu"], e)
                self.bag += [o for o in fam(e) if o.type != "EMPTY"]
        self.capo = []
        self.tt = [o for o in fam(self.h.root) if "_teeth" in o.name]
        if cap:
            hd = self.h.head
            on = lambda a, e_, q: tuple(self.h.on((S(a) * C(e_), -C(a) * C(e_), S(e_)), q))    # noqa: E731
            rows = []
            low = lambda a: np.interp(abs(a), (0, 0.9, 1.5, 2.3, 3.15), (0.42, 0.34, 0.06, -0.20, -0.28))    # noqa: E731
            for j in range(30):
                u = j / 29
                row = []
                for i in range(120):
                    a = 2 * PI * i / 120 - PI
                    e_ = low(a) + (PI / 2 - 0.02 - low(a)) * u
                    rib = 0.0016 * S(60 * a)
                    q = 0.0170 + (0.0065 if u < 0.24 else 0.0) + 0.010 * u ** 3 + rib * (1 - u) + (-0.012 if j == 0 else 0)
                    row.append(on(a, e_, q))
                rows.append(row)
            self.capo = [D.loft(name + "_cap", rows, m[cap], hd, cap=False)]
            p = V3(self.h.on((0, 0.05, 1), 0.030))
            r = np.random.default_rng(6)
            d = r.normal(size=(900, 3))
            d /= np.linalg.norm(d, axis=1)[:, None]
            self.capo.append(E.ribbons(name + "_pom", np.array(p)[None, None] + d[:, None] * (0.034 * np.linspace(0.1, 1, 4))[None, :, None] * r.uniform(0.85, 1.05, (900, 1, 1)), 0.0014 * np.ones(4), m[cap], hd))

    def pose(self, M, face=None, **kw):
        super().pose(M, face, None, **kw)
        for o in self.tt:
            o.hide_render = (face or {}).get("jaw", 0.0) < 0.18
        if self.big != 1.0:                                     # a boy's head is large for his body
            self.h.root.matrix_world = self.g.T @ tr(self.at + V3((0, -0.004, 0.150 * (self.big - 1)))) @ Matrix.Scale(self.big, 4)
            bpy.context.view_layer.update()
            self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))

    def ride(self, bk, t=0.0, lean=0.30, face=None, nod=0.0, turn=0.0, down=0.0, tilt=0.0):
        """He sits on that bike and pedals: hands on the grips, feet on the pedals. down 1: he has slid off the saddle and stands over it, both feet on the ground."""
        k = self.k
        zh, ys = 0.905 - 0.175 * down, -0.165 + 0.215 * down    # his hips
        lean = lean * (1 - 0.45 * down)
        M = bk.M @ tr((0, ys, zh - 0.775 * k)) @ rot(PI, 4, "Z")
        Mi = M.inverted()
        ft = []
        for s in (-1, 1):                                       # his right foot (-x of his own frame) is on the bike's right pedal (+X)
            p = Mi @ bk.pedal(-s)
            g_ = (s * 0.170, -0.030 + 0.05 * s, -(zh - 0.775 * k) / k + 0.004, 0.0)
            q = (p.x / k + 0.0, p.y / k - 0.01, p.z / k + 0.022, 0.10 + 0.22 * S(bk.a + (0 if s > 0 else PI)))
            ft.append(tuple(a + (b - a) * down for a, b in zip(q, g_)))
        hs = []
        for s in (-1, 1):
            p, d = bk.hand(-s)
            # s = -1: his right hand, at the bike's right grip
            hs.append(hold_(self.g.hands[0 if s < 0 else 1], p, d, bk.M.to_3x3() @ V3((s * 0.20, 0.55, -0.80)), s < 0))
        self.pose(M, face, lean=lean, feet=tuple(ft), hands=tuple(hs), hint=(0.80, 0.30, -0.75), nod=nod - lean * 0.55, turn=turn, tilt=tilt, drop=0.0, knees=(0.03, 0.03))


def hold_(h, G, thumb, d, right, most=0.50, curl=(0.96, 1.0, 1.04, 1.08), th=0.80):
    """A hand closed round something that runs along `thumb` (that is where its thumb points) through G; the forearm comes in along d."""
    T_, d = V3(thumb).normalized(), V3(d).normalized()
    c = d.dot(T_)
    F0 = (d - T_ * c).normalized()
    n = T_.cross(F0) * (1 if right else -1)
    F = (F0 + T_ * max(-most, min(most, c / max(0.2, math.sqrt(max(0.0, 1 - c * c)))))).normalized()
    h.set(curl, th)
    return B.grip(V3(G) - F * 0.066 - n * 0.022, F, n)


def clasp_(h, G, A_, out, s, k=1.0):
    return GG.clench(h, G, A_, out, s, k, (0.96, 1.0, 1.04, 1.08), 0.80)


ME_W = (((0.0, -0.105, -0.030), (0, 0.006, 0.0), 0.016), ((0.050, -0.060, -0.030), (0.004, -0.003, 0.0), 0.024), ((0.0, -0.085, -0.098), (0, 0.005, 0.004), 0.022))
LAD_W = (((0.0, -0.105, -0.030), (0, 0.003, 0.002), 0.014), ((0.052, -0.050, -0.040), (0.007, -0.003, 0.0), 0.026), ((0.030, -0.070, -0.090), (-0.003, 0.004, 0.004), 0.020))
CO_W = (((0.0, -0.105, -0.030), (0, -0.002, 0.0), 0.016), ((0.045, -0.060, -0.085), (0.005, -0.002, 0.0), 0.024))


def ik(m):
    """Me, fourteen: a dark blue jacket, a grey hat with a bobble, skates on my backpack."""
    return Mens(m, "ik", 0.93, (0.640, 0.440, 0.335), "jackn", "jeang", "brownk", ME_W, cap="capk", pack="jackc", big=1.17, young=1.0)


def coach(m):
    """He has been standing next to ice for thirty years."""
    return Mens(m, "co", 1.10, (0.275, 0.158, 0.098), "jackc", "jackc", "greyk", CO_W, cap="capc", beard=1700, seed=8)


class Lad(Mens):
    """The boy with the flat tire. gone(0..1, height): he goes to fog from the feet up."""

    def __init__(self, m):
        super().__init__(m, "la", 0.95, (0.610, 0.430, 0.340), "jackg", "jeang", "blondh", LAD_W, seed=5, big=1.17, young=0.85)
        self.k_ = melt(self.objs())

    def gone(self, k=0.0, z=0.6):
        for a, b in self.k_:
            a.default_value, b.default_value = k, z


def melt(obs):
    """Everything these objects are made of gets a copy that can go to fog. Returns the sockets."""
    done, out = {}, []
    for o in obs:
        if not hasattr(o.data, "materials"):
            continue
        for i, q in enumerate(o.data.materials):
            if q is None:
                continue
            if q.name not in done:
                c, a, b = dissolve(q)
                done[q.name] = c
                out.append((a, b))
            o.data.materials[i] = done[q.name]
    return out


# ---------------------------------------------------------------- the three
class WiefHead(KH.NakHead):
    """Pale hair, parted in the middle, falling loose."""

    def _hair(self, r, m, grey):
        self.bun = V3(self.on((0, 0.80, 0.60), 0.012))
        self.hair = []
        rows = []
        edge = lambda a: np.interp(abs(a), (0, 0.18, 0.55, 0.95, 1.30, 1.7, 3.15), (0.80, 0.69, 0.47, 0.12, -0.24, -0.50, -0.62))    # noqa: E731
        az = np.linspace(-PI, PI, 150)[:-1]
        for j in range(26):
            u = j / 25
            row = []
            for a in az:
                e = edge(a) + (PI / 2 - 0.02 - edge(a)) * u
                q = 0.006 + 0.010 * S(PI * min(1, u * 0.8 + 0.12)) + 0.0014 * S(34 * a + 3 * S(5 * a)) - 0.005 * math.exp(-(a / 0.05) ** 2) * (1 - 0.5 * u)
                row.append(tuple(self.on((S(a) * C(e), -C(a) * C(e), S(e)), q)))
            rows.append(row)
        D.loft(self.name + "_cap", rows, m, self.head, cap=False)


class Wief(KH.Nak):
    """One of the three: a long linen dress, amber round her neck, two long pale braids; below the knees she is only fog. be(k) how much of her there is; flow(t, wind)."""
    HEAD, FACE = WiefHead, staticmethod(lambda v: v)

    def __init__(self, m, name, seed=1, amber=True):
        self.K, self.Z = [], []
        col = dict(nskin=((0.34, 0.350, 0.320), 0.040, 7.0, 0.0), blouse=((0.235, 0.280, 0.285), 0.040, 1.9, 0.45), nhair=((0.250, 0.192, 0.112), 0.020, 3.0, 0.12), eyew=((0.42, 0.46, 0.46), 0.05, 6.0, 0.0), iris=((0.055, 0.075, 0.080), 0.0, 6.0, 0.0), pupil=((0.006, 0.008, 0.010), 0.0, 6.0, 0.0), lash=((0.10, 0.12, 0.12), 0.0, 6.0, 0.0))
        q = dict(m)
        for k, (c, e, ed, no) in col.items():
            mt, va, z0, z1 = ghost(f"{name}_{k}", c, e, 0.10, 1.05, ed, no)
            q[k] = mt
            self.K.append(va), self.Z.append((z0, z1))
        q.update(nnail=q["nskin"], sash=q["blouse"], skirt=q["blouse"], teeth=q["eyew"], gold=q["nskin"])
        self.am, self.lin = m["amberb"] if amber else None, q["blouse"]
        super().__init__(q, name)
        for a in self.arms:
            for b in (*a.b, a.cap):
                b.hide_render = True
        self.sl = [E.solid(f"{name}_slv{i}", np.zeros((30 * 40, 3)), [(j * 40 + q, j * 40 + (q + 1) % 40, (j + 1) * 40 + (q + 1) % 40, (j + 1) * 40 + q) for j in range(29) for q in range(40)], self.lin) for i in (0, 1)]
        rng = np.random.default_rng(seed)
        k, many, fly = 64, 100, 110                             # two braids of three strands each, and what has come loose
        n = 6 * many + fly
        P, u = np.zeros((n, k, 3)), np.linspace(0, 1, k)
        hc = np.array(KH.HC)
        self.ph, self.lock = rng.uniform(0, 6.28, n), np.zeros(n)
        i = 0
        for sd in (-1, 1):
            top = np.array(self.h.on((sd * 0.93, 0.10, 0.02), 0.010)) + hc
            K_ = np.array([top, top + (sd * 0.004, -0.010, -0.075), (sd * 0.098, -0.080, 1.318), (sd * 0.108, -0.142, 1.200), (sd * 0.112, -0.150, 1.05), (sd * 0.122, -0.155, 0.80)])
            c = np.stack([np.interp(u, (0, 0.11, 0.28, 0.46, 0.67, 1.0), K_[:, c_]) for c_ in range(3)], 1)
            for _ in range(10):
                c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
            th, g = 2 * PI * 7.5 * u, np.interp(u, (0, 0.10, 0.80, 0.88, 0.90, 0.94, 1.0), (0.6, 1.0, 0.72, 0.60, 0.34, 0.9, 0.45))
            for j in range(3):
                x, y = 0.0150 * np.sin(th + 2 * PI * j / 3), 0.0085 * np.sin(2 * (th + 2 * PI * j / 3))
                f, w = rng.uniform(0, 2 * PI, many), 0.0088 * np.sqrt(rng.uniform(0.35, 1.0, many))
                P[i:i + many] = c[None] + np.stack([(x + w[:, None] * np.cos(f)[:, None]) * g, (y + w[:, None] * np.sin(f)[:, None]) * g, 0 * g + 0.5 * w[:, None] * np.sin(2 * f)[:, None]], 2)
                self.lock[i:i + many], self.ph[i:i + many] = 1.3 * sd, 1.3 * sd
                i += many
        for i in range(6 * many, n):                            # single hairs that drift
            a, e = rng.choice((-1, 1)) * rng.uniform(0.95, 2.6), rng.uniform(-0.3, 0.5)
            p0 = np.array(self.h.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.012)) + hc
            ln, dx = rng.uniform(0.08, 0.30), np.array((S(a) * rng.uniform(0.05, 0.40), -C(a) * 0.15 + rng.uniform(-0.05, 0.25), 0))
            P[i] = p0[None] + dx[None] * (ln * 0.75 * u ** 1.3)[:, None] - np.array((0, 0, 1.0))[None] * (ln * (0.75 * u ** 1.6 - 0.18 * u))[:, None]
            self.lock[i] = rng.uniform(0, 6.28)
        self.P0, self.u = P, u
        self.w = np.interp(u, (0, 1), (0.0021, 0.0009))[None] * np.r_[np.ones(6 * many), np.full(fly, 0.42)][:, None]
        self.loose = np.r_[np.full(6 * many, 0.55), np.full(fly, 1.3)][:, None]
        self.hr = E.ribbons(name + "_long", P, self.w[0], q["nhair"], None)
        t = np.gradient(P, axis=1)
        sd = np.cross(t, np.random.default_rng(3).normal(size=(n, 1, 3)))
        self.sd = sd / (np.linalg.norm(sd, axis=2)[..., None] + 1e-9) * self.w[:, :, None]
        self.hr.matrix_world = FAR
        for o in self.objs():
            o.visible_shadow = False

    def _sash(self, m):
        """A woven belt, and amber on a cord."""
        for z, r in ((1.010, 0.010), (0.996, 0.010)):
            w, d, yc, _ = D.interp(self.TAB, z)
            D.tube(self.name + "_belt", [V3((C(a) * (w + 0.012), yc + S(a) * (d + 0.012), z - KH.WAIST + 0.004 * S(3 * a))) for a in np.linspace(0, 2 * PI, 61)], r, m["skirt"], self.tors)
        if self.am:
            for i in range(17):
                a = -PI / 2 + (i - 8) * 0.150
                z = 1.272 - 0.046 * C((i - 8) * 0.19) ** 2
                w, d, yc, _ = D.interp(self.TAB, z)
                r = 0.0080 - 0.0004 * abs(i - 8)
                o = lathe(self.name + "_amb", [(0.0001, -r), (r * 0.7, -r * 0.72), (r, 0), (r * 0.7, r * 0.72), (0.0001, r)], self.am, self.tors, (C(a) * (w + 0.010), yc + S(a) * (d + 0.012), z - KH.WAIST), 12)

    def _jasmine(self, m):
        pass

    def _skirts(self, m):
        rows = []
        for z in np.linspace(0.02, 0.990, 50):
            u = (z - 0.02) / 0.97
            w, d = np.interp(u, (0, 0.12, 0.40, 0.70, 0.88, 1.0), (0.390, 0.318, 0.238, 0.196, 0.166, 0.150)), np.interp(u, (0, 0.12, 0.40, 0.70, 0.88, 1.0), (0.360, 0.285, 0.205, 0.164, 0.138, 0.126))
            rows.append([(C(a) * (w + f_), S(a) * (d + f_) + 0.004, z) for a in [2 * PI * i / 160 for i in range(160)] for f_ in (0.026 * (1 - u) ** 0.8 * (S(a * 11 + 1.6 * noise.noise((C(a) * 1.4, S(a) * 1.4, u * 1.2))) + 0.4 * S(a * 25 + 3 * u)),)])
        self.stand = D.loft(self.name + "_wide", rows, m["skirt"], self.root, cap=False)
        self.seat = E.solid(self.name + "_seat", [(0, 0, 0), (0.001, 0, 0), (0, 0.001, 0)], [(0, 1, 2)], m["skirt"], self.root)
        self.feet = self.sfeet = []

    def objs(self):
        return super().objs() + ([self.hr, *self.sl] if hasattr(self, "hr") else [])

    def hide(self):
        super().hide()
        if hasattr(self, "hr"):
            self.hr.matrix_world = FAR
            for o in self.sl:
                o.location = (0, -400, 0)

    def be(self, k=1.0, z0=0.10, z1=1.05):
        for q in self.K:
            q.default_value = k
        for a, b in self.Z:
            a.default_value, b.default_value = z0, z1

    def stand_(self, M, t=0.0, k=1.0, wind=(0.0, 0.0), lean=0.0, turn=0.0, hands=(None, None), hint=((-0.30, 0.65, -0.5), (0.30, 0.65, -0.5)), z0=0.10, z1=1.05, **face):
        self.pose(M, False, lean, turn, hands, hint, **dict(dict(lids=0.62, smile=0.10), **face))
        self.be(k, z0, z1)
        for a_, o in zip(self.arms, self.sl):                   # wide linen sleeves
            T_ = V3(a_.P[-1] - a_.P[0]).normalized()
            X, sd = [], V3((1, 0, 0))
            for j in range(30):
                v = j / 29
                i = int(np.argmin(np.abs(np.linspace(0, 1, a_.n) * a_.L - (0.0 + (a_.L - 0.065) * v))))
                T_ = V3(a_.P[min(i + 6, a_.n - 1)] - a_.P[max(i - 6, 0)]).normalized()
                sd = (sd - T_ * sd.dot(T_)).normalized()
                b_ = T_.cross(sd)
                g = 2 * PI * np.arange(40) / 40
                rr = np.interp(v, (0, 0.06, 0.22, 0.55, 0.85, 1.0), (0.018, 0.043, 0.052, 0.050, 0.068, 0.080)) * (1 + 0.07 * v * np.sin(6 * g + 1.5 * v + a_.s))
                X.append(np.array(a_.P[i])[None] + np.array((0, 0, -0.016 * v * v))[None] + rr[:, None] * (np.cos(g)[:, None] * np.array(sd)[None] + np.sin(g)[:, None] * np.array(b_)[None]))
            a_.cap.location = (0, -400, 0)
            o.location = (0, 0, 0)
            o.data.vertices.foreach_set("co", np.concatenate(X).astype(np.float32).ravel())
            o.data.update()
        u = self.u[None]
        P = self.P0.copy()
        g = self.loose
        P[:, :, 0] += g * ((0.014 * np.sin(3 * u + self.lock[:, None] + 1.1 * t) + 0.004 * np.sin(7 * u + self.ph[:, None] + 1.9 * t)) * u ** 1.2 + wind[0] * u ** 1.7)
        P[:, :, 1] += g * (0.008 * np.cos(4 * u + self.lock[:, None] + 0.9 * t) * u - 0.006 * u + np.minimum(wind[1], 0.2 * g) * u ** 1.7)
        P[:, :, 2] += g * 0.5 * (abs(wind[0]) + abs(wind[1])) * u ** 2
        self.hr.data.vertices.foreach_set("co", np.concatenate([P - self.sd, P + self.sd], 1).astype(np.float32).ravel())
        self.hr.data.update()
        self.hr.matrix_world = self.T @ tr((0, 0, -KH.WAIST))


# ---------------------------------------------------------------- the rink, the hill cut open, home
class Rink:
    """The skating club: a wooden hut with one lit window and a lamp over the door, the ice behind it. My bike leans here."""
    DOOR = V3((RX - 1.05, 1.62, 0))

    def __init__(self, m, rng):
        r = self.root = H.empty("rk")
        X = RX
        V.grid("rk_yard", 60, 60, lambda u, v: (X - 14 + 28 * u, -10 + 12.0 * v, 0.03 * V.nz(u * 28, v * 12, 0.7, 3)), m["rkyard"]).parent = r
        L, b = [], random.Random(4)
        for i in range(52):                                     # upright boards
            x = X - 4.6 + 0.18 * i
            if abs(x - self.DOOR.x) < 0.50 or abs(x - (X + 1.25)) < 0.72:
                hs = ((2.12, 2.75),) if abs(x - self.DOOR.x) < 0.50 else ((0.0, 0.98), (2.02, 2.75))
            else:
                hs = ((0.0, 2.75),)
            for a, c in hs:
                L.append((tr((x, 1.80 + b.uniform(-0.004, 0.004), (a + c) / 2)), (0.172, 0.030, c - a)))
        BZ.boxes("rk_wall", L, m["rkwood"], r)
        BZ.boxes("rk_trim", [(tr((self.DOOR.x + s * 0.52, 1.775, 1.07)), (0.10, 0.05, 2.14)) for s in (-1, 1)] + [(tr((self.DOOR.x, 1.775, 2.17)), (1.14, 0.056, 0.11))]
                 + [(tr((X + 1.25 + s * 0.73, 1.775, 1.50)), (0.09, 0.05, 1.12)) for s in (-1, 1)] + [(tr((X + 1.25, 1.775, z)), (1.55, 0.056, 0.09)) for z in (0.95, 2.05)] + [(tr((X + 1.25, 1.780, 1.50)), (0.04, 0.03, 1.0))], m["whit"], r)
        bx("rk_door", (self.DOOR.x, 1.800, 1.05), (0.94, 0.045, 2.10), m["rkdoor"], r, 0.004)
        lathe("rk_knob", [(0.0001, 0.05), (0.024, 0.045), (0.027, 0.03), (0.012, 0.02), (0.012, 0.0)], m["chr_"], r, (0, 0, 0), 20).matrix_local = tr((self.DOOR.x + 0.38, 1.776, 1.04)) @ rot(PI / 2, 4, "X")
        wl, self.wk = V.emit("rk_win", (1.0, 0.72, 0.38), 1.0)
        self.win = bx("rk_pane", (X + 1.25, 1.815, 1.50), (1.40, 0.01, 1.05), wl, r, 0.0)
        bx("rk_roof", (X, 1.35, 2.92), (9.6, 1.9, 0.09), m["rkroof"], r, 0.0)
        for i in range(9):
            bx("rk_raft", (X - 4.4 + 1.1 * i, 1.10, 2.83), (0.07, 1.30, 0.10), m["rkwood"], r, 0.0)
        CN.heap("rk_snow", m["rksnow"], r, (X - 3.2, 1.45, 0.02), (1.3, 0.55, 0.22), 5)
        CN.heap("rk_snow", m["rksnow"], r, (X + 3.3, 1.40, 0.02), (1.5, 0.60, 0.26), 8)
        bl, self.bk = V.emit("rk_bulb", (1.0, 0.76, 0.44), 9.0)
        self.lamp = V3((self.DOOR.x, 1.52, 2.42))
        lathe("rk_shade", [(0.030, 0.07), (0.040, 0.06), (0.135, -0.03), (0.140, -0.04)], m["rkdoor"], r, tuple(self.lamp), 36, False)
        q = lathe("rk_bulbo", [(0.0001, -0.055), (0.024, -0.045), (0.030, -0.020), (0.018, 0.020), (0.0001, 0.03)], bl, r, tuple(self.lamp), 20)
        q.visible_shadow = False
        D.tube("rk_arm", [self.lamp + V3((0, 0, 0.07)), self.lamp + V3((0, 0, 0.16)), self.lamp + V3((0, 0.28, 0.16))], 0.010, m["rkdoor"], r)
        # skates on nails, a bench, a sign
        bx("rk_bench", (X - 2.75, 1.52, 0.44), (1.30, 0.34, 0.05), m["rkwood"], r, 0.004)
        for s in (-1, 1):
            bx("rk_bleg", (X - 2.75 + s * 0.55, 1.52, 0.21), (0.05, 0.30, 0.42), m["rkwood"], r, 0.004)
        bx("rk_sign", (X + 1.25, 1.760, 2.36), (1.70, 0.03, 0.30), m["whit"], r, 0.004)
        K.text("rk_txt", "IJSCLUB", 0.20, m["rkdoor"], (X + 1.25, 1.741, 2.36), (PI / 2, 0, 0), r, 0.002)
        self.li = BZ.lamp("rk_li", "POINT", (1.0, 0.74, 0.42), 0.0, 0.05)
        self.li.location = self.lamp + V3((0, -0.02, -0.10))
        self.halo = HU.halo("rk_halo", (1.0, 0.74, 0.42))
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on, cam=(0, 0, 0), k=1.0):
        show(self.obs, on)
        self.li.data.energy = 60 * k if on else 0
        self.halo(self.lamp + V3((0, 0, -0.03)) if on else (0, 0, -300), cam, 0.42, 0.5 * k if on else 0)


class Mound:
    """One of the hills, cut open like a cake: grass, sand, peat, and in the middle a small room of boulders where somebody has been asleep for a very long time."""
    AT = V3((MX, 0.75, 0.62))

    def __init__(self, m, rng):
        r = self.root = H.empty("md")
        X, R_, h = MX, 4.6, 2.55
        top = lambda x: h * (0.5 + 0.5 * np.cos(PI * np.clip(np.abs(x) / R_, 0, 1))) ** 0.85    # noqa: E731
        self.cx, self.cz, a_, b_ = 0.0, 0.66, 1.42, 0.60
        inside = lambda x, z: ((np.abs(x - self.cx) / a_) ** 2.6 + (np.abs(z - self.cz) / b_) ** 2.6)    # noqa: E731
        # the cut face: columns of soil from far below to the grass
        nx, nz_ = 420, 470
        u, v = np.meshgrid(np.linspace(-7.5, 7.5, nx), np.linspace(0, 1, nz_))
        x = u.ravel()
        z = -7.6 + (top(x) + 7.6 + 0.03 * V.nz(x, x * 0, 1.7, 4)) * v.ravel()
        y = 0.035 * V.nz(x, z, 1.5, 3) + 0.014 * V.nz(x, z, 7.0, 5)
        w = inside(x, z)
        d = np.clip((1.10 - w) / 0.12, 0, 1)
        k = np.arange(nx * nz_).reshape(nz_, nx)
        f = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4)
        keep = (w[f] > 1.0).any(1)
        o = self.face = E.solid("md_face", np.stack([X + x, y - 0.05 * d, z], 1), f[keep], m["mdsoil"], r)
        o.data.attributes.new("deep", "FLOAT", "POINT").data.foreach_set("value", (top(x) - z).astype(np.float32))
        # the grass behind and on top
        def back(u, v):
            a, b = -7.5 + 15 * u, 9.0 * v
            q = np.hypot(a, b * 0.94)
            return X + a, b + 0.03, h * (0.5 + 0.5 * np.cos(PI * np.clip(q / R_, 0, 1))) ** 0.85 + 0.03 * V.nz(a, b, 1.7, 4)
        V.grid("md_back", 180, 90, back, m["htsoil"]).parent = r
        sp = []
        while len(sp) < 900:
            a, b = rng.uniform(-7.2, 7.2), 0.03 + 7.5 * rng.random() ** 1.8
            z_ = float(back(np.array([(a + 7.5) / 15]), np.array([b / 9.0]))[2][0])
            sp.append((X + a, b + 0.04, z_ - 0.02, rng.uniform(0.6, 1.1), rng.uniform(0, 6.28)))
        W.scatter("md_tuft", D.tuft(random.Random(4), m["moor"], 46, 0.26, 0.60), sp[:520]).parent = r
        W.scatter("md_heat", heather(random.Random(9), m), [(q[0], q[1] + 0.12, q[2], q[3], q[4]) for q in sp[520:]]).parent = r
        # the room: a hollow behind the hole, lined with boulders
        rows = []
        for j in range(18):
            q = j / 17
            s = math.sqrt(max(0.0, 1 - q ** 2.4)) if j < 17 else 0.02
            rows.append([(X + self.cx + math.copysign(abs(C(a)) ** (2 / 2.6), C(a)) * a_ * 1.02 * max(s, 0.02), 0.02 + 1.45 * q, self.cz + math.copysign(abs(S(a)) ** (2 / 2.6), S(a)) * b_ * 1.02 * max(s, 0.02)) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("md_room", rows, m["mddark"], r, cap=False)
        bx("md_bed", (X, 0.62, 0.115), (2.30, 0.95, 0.10), m["mdstone"], r, 0.03)
        for i in range(30):
            a = 2 * PI * i / 30 + rng.uniform(-0.05, 0.05)
            s = rng.uniform(0.13, 0.21)
            q = bpy.data.objects.new("md_rock", D.rock_mesh(rng, m["mdstone"], 0.7))
            bpy.context.scene.collection.objects.link(q)
            q.parent, q.scale, q.rotation_euler = r, (s * 1.15, s, s * 0.95), (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
            q.location = (X + math.copysign(abs(C(a)) ** (2 / 2.6), C(a)) * (a_ + 0.06), 0.06 + rng.uniform(-0.05, 0.05), self.cz + math.copysign(abs(S(a)) ** (2 / 2.6), S(a)) * (b_ + 0.05))
        for i in range(26):                                     # stones in the soil
            a, b = rng.uniform(-5, 5), rng.uniform(-1.4, 1.9)
            if b > float(top(np.array([a]))[0]) - 0.25 or float(inside(np.array([a]), np.array([b]))[0]) < 1.9:
                continue
            s = rng.uniform(0.035, 0.10)
            q = bpy.data.objects.new("md_peb", D.rock_mesh(rng, m["mdstone"], 0.7))
            bpy.context.scene.collection.objects.link(q)
            q.parent, q.scale, q.location, q.rotation_euler = r, (s * 1.3, s, s * 0.8), (X + a, -0.01, b), (0, rng.uniform(0, 6), 0)
        # a pot with a grooved neck, beside her
        lathe("md_pot", [(0.0001, 0.0), (0.050, 0.004), (0.098, 0.060), (0.110, 0.110), (0.088, 0.160), (0.066, 0.182), (0.066, 0.200), (0.092, 0.262), (0.086, 0.262), (0.058, 0.204), (0.058, 0.18), (0.0001, 0.10)], m["mdpot"], r, (X - 1.06, 0.40, 0.165), 48, False)
        for i in range(12):                                     # roots
            a = rng.uniform(-3.6, 3.6)
            z0 = float(top(np.array([a]))[0]) - 0.02
            P = [V3((X + a, -0.03, z0))]
            for j in range(7):
                P.append(P[-1] + V3((rng.gauss(0, 0.05), rng.gauss(0, 0.012), -rng.uniform(0.04, 0.10))))
            D.tube("md_root", P, rng.uniform(0.004, 0.009), m["barkh"], r)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on):
        show(self.obs, on)


class House:
    """Home, seen from the path: a long low farmhouse under a thatched roof, two windows with light in them."""

    def __init__(self, m, rng):
        r = self.root = H.empty("hs")
        x0 = self.x = float(px(HY))
        Y = HY
        w, hh = 6.4, 2.35
        q = []
        for a, b in ((-w, -3.4), (-2.0, -0.50), (0.50, 1.9), (3.3, w)):
            q.append((tr((x0 + (a + b) / 2, Y + 0.15, hh / 2)), (b - a, 0.30, hh)))
        for a, b in ((-3.4, -2.0), (1.9, 3.3)):
            q += [(tr((x0 + (a + b) / 2, Y + 0.15, 0.42)), (b - a, 0.30, 0.84)), (tr((x0 + (a + b) / 2, Y + 0.15, 2.22)), (b - a, 0.30, 0.26))]
        q.append((tr((x0, Y + 0.15, 2.24)), (1.0, 0.30, 0.22)))
        BZ.boxes("hs_wall", q, m["hsbrick"], r)
        wl, self.wk = V.emit("hs_win", (1.0, 0.70, 0.36), 1.6)
        F_ = []
        for c in (-2.7, 2.6):
            bx("hs_pane", (x0 + c, Y + 0.18, 1.47), (1.36, 0.01, 1.26), wl, r, 0.0)
            F_ += [(tr((x0 + c + s * 0.67, Y + 0.02, 1.47)), (0.09, 0.08, 1.30)) for s in (-1, 0, 1)] + [(tr((x0 + c, Y + 0.02, z)), (1.42, 0.087, 0.08)) for z in (0.86, 1.62, 2.08)]
        F_ += [(tr((x0 + s * 0.50, Y + 0.02, 1.07)), (0.10, 0.09, 2.14)) for s in (-1, 1)] + [(tr((x0, Y + 0.02, 2.13)), (1.10, 0.097, 0.10))]
        BZ.boxes("hs_trim", F_, m["whit"], r)
        bx("hs_door", (x0, Y + 0.10, 1.04), (0.92, 0.05, 2.08), m["hdoor"], r, 0.004)
        e, rg = 0.55, 6.2
        self.roof = KH.thatch("hs_roof", (x0 - w + 1.6, Y + 4.2, rg), (x0 + w - 1.6, Y + 4.2, rg), (x0 + w + 0.4, Y - e, 2.16), (x0 - w - 0.4, Y - e, 2.16), dict(m, thatch=m["hsthat"], thatchi=m["hsthat"]), r, 18, 3, 1500)
        for s in (-1, 1):
            KH.thatch("hs_roof2", (x0 + s * (w - 1.6), Y + 4.2, rg), (x0 + s * (w - 1.601), Y + 4.2, rg), (x0 + s * (w + 0.4), Y - e, 2.16), (x0 + s * (w + 0.4), Y + 8.8, 2.16), dict(m, thatch=m["hsthat"], thatchi=m["hsthat"]), r, 18, 4, 500)
        bx("hs_chim", (x0 + 1.6, Y + 4.2, 6.5), (0.75, 0.75, 1.3), m["hsbrick"], r, 0.0)
        self.lamp = V3((x0 + 0.78, Y - 0.16, 1.95))
        bl, self.bk = V.emit("hs_bulb", (1.0, 0.76, 0.42), 7.0)
        lathe("hs_lan", [(0.0001, -0.09), (0.05, -0.08), (0.062, 0.05), (0.0001, 0.06)], bl, r, tuple(self.lamp), 20), lathe("hs_lanc", [(0.085, 0.05), (0.03, 0.12), (0.0001, 0.13)], m["iron"], r, tuple(self.lamp), 20, False)
        self.li = BZ.lamp("hs_li", "POINT", (1.0, 0.74, 0.42), 0.0, 0.06)
        self.li.location = self.lamp + V3((0, -0.12, 0))
        self.halo = [HU.halo(f"hs_h{i}", (1.0, 0.70, 0.36)) for i in range(3)]
        for i in range(26):                                     # a low hedge
            a = -8.5 + 0.68 * i
            if abs(a) < 1.5:
                continue
            o = bpy.data.objects.new("hs_hedge", MA.bush(rng, dict(m, leaf=m["junip"]), 700, (0.50, 0.38, 0.52)))
            bpy.context.scene.collection.objects.link(o)
            o.parent, o.location = r, (x0 + a, Y - 5.6, 0.45)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on, cam=(0, 0, 0), k=1.0):
        show(self.obs, on)
        self.li.data.energy = 34 * k if on else 0
        for h, p, rr, q in zip(self.halo, (self.lamp, V3((self.x - 2.7, HY - 0.1, 1.47)), V3((self.x + 2.6, HY - 0.1, 1.47))), (0.7, 2.6, 2.6), (0.5, 0.30, 0.30)):
            h(p if on else (0, 0, -300), cam, rr, q * k if on else 0)


class Hall:
    """The hall at home: black and white tiles, the front door at y = 0, coats on hooks, a staircase at the far end. lock 0..1."""
    W_, L_ = 0.98, 5.4

    def __init__(self, m, rng):
        r = self.root = H.empty("hl")
        X, w, L = HX, self.W_, self.L_
        Q.plane("hl_floor", X - w - 0.1, X + w + 0.1, -0.1, L + 0.1, 0.0, m["hltile"], 2, 2, r), bx("hl_ceil", (X, L / 2, 2.66), (2 * w + 0.3, L + 0.4, 0.10), m["hlceil"], r, 0.0)
        for s in (-1, 1):
            bx("hl_side", (X + s * (w + 0.06), L / 2, 1.31), (0.12, L + 0.3, 2.64), m["hlwall"], r, 0.0)
            BZ.boxes("hl_wain", [(tr((X + s * (w - 0.012), L / 2, 0.50)), (0.024, L, 1.00))], m["hlwain"], r)
            BZ.boxes("hl_rail", [(tr((X + s * (w - 0.022), L / 2, 1.02)), (0.044, L, 0.055)), (tr((X + s * (w - 0.018), L / 2, 0.07)), (0.036, L, 0.14))] + [(tr((X + s * (w - 0.026), 0.30 + 0.62 * i, 0.55)), (0.012, 0.035, 0.84)) for i in range(9)], m["hlwain"], r)
        # the end wall with the front door and a pane over it
        t = 0.20
        BZ.boxes("hl_front", [(tr((X + s * (w + 0.50) / 2 + s * 0.02, -t / 2, 1.31)), (w - 0.46, t, 2.64)) for s in (-1, 1)] + [(tr((X, -t / 2, 2.56)), (1.0, t, 0.16))], m["hlwall"], r)
        BZ.boxes("hl_frame", [(tr((X + s * 0.50, 0.012, 1.22)), (0.09, 0.05, 2.44)) for s in (-1, 1)] + [(tr((X, 0.012, z)), (1.08, 0.057, 0.08)) for z in (2.14, 2.46)], m["hlwain"], r)
        self.pane = bx("hl_pane", (X, -0.05, 2.30), (0.94, 0.008, 0.26), m["hlpane"], r, 0.0)
        bx("hl_door", (X, -0.045, 1.05), (0.92, 0.05, 2.10), m["hdoor"], r, 0.004)
        for z, h in ((0.52, 0.66), (1.50, 0.86)):
            bx("hl_dpan", (X, -0.018, z), (0.62, 0.014, h), m["hdoor"], r, 0.008)
        self.lock = H.empty("hl_lock", r, (X - 0.36, -0.010, 1.10))
        bx("hl_plate", (X - 0.36, -0.016, 1.06), (0.060, 0.010, 0.26), m["brass"], r, 0.003)
        lathe("hl_knob", [(0.0001, 0.062), (0.022, 0.058), (0.028, 0.044), (0.022, 0.030), (0.010, 0.022), (0.010, 0.0)], m["brass"], r, (0, 0, 0), 26).matrix_local = tr((X - 0.36, -0.012, 0.98)) @ rot(-PI / 2, 4, "X")
        D.tube("hl_key", [V3((0, 0.0, 0)), V3((0, 0.040, 0))], 0.0040, m["iron"], self.lock)
        D.tube("hl_bow", [V3((C(a) * 0.017, 0.040, S(a) * 0.021 + 0.0)) for a in np.linspace(0, 2 * PI, 25)], 0.0036, m["iron"], self.lock)
        # hooks and coats on the left when one looks at the door (+X)
        bx("hl_hookb", (X + w - 0.040, 3.05, 1.70), (0.026, 1.50, 0.10), m["hlwain"], r, 0.004)
        self.coats = []
        for i, k in enumerate(("hlc0", "hlc1", "hlc2")):
            y = 2.52 + 0.52 * i
            D.tube("hl_hook", [V3((X + w - 0.03, y, 1.71)), V3((X + w - 0.10, y, 1.69)), V3((X + w - 0.11, y, 1.73))], 0.006, m["brass"], r)
            q = H.empty("hl_coate", r, (X + w - 0.118, y, 1.70))
            q.rotation_euler = (0, 0, PI / 2 + (0.05, -0.04, 0.03)[i])
            ln_ = (0.94, 0.72, 1.02)[i]
            HA.cloth("hl_coat", [(-ln_, 0.205, 0.070, 0, 0), (-0.60, 0.182, 0.068, 0, 0), (-0.24, 0.172, 0.066, 0, 0), (-0.150, 0.160, 0.062, 0, 0), (-0.085, 0.112, 0.056, 0, 0), (-0.045, 0.066, 0.050, 0, 0), (0.010, 0.058, 0.044, 0, 0)], m[k], q, 0.007, 90, 60, 4)
            for s in (-1, 1):
                HA.cloth("hl_slv", [(-0.74, 0.056, 0.050, s * 0.222, -0.012), (-0.45, 0.056, 0.052, s * 0.205, 0.0), (-0.20, 0.056, 0.052, s * 0.168, 0.0), (-0.110, 0.030, 0.034, s * 0.128, 0.0)], m[k], q, 0.003, 40, 40, 3)
            HA.cloth("hl_scol", [(-0.052, 0.070, 0.055, 0, 0), (-0.010, 0.078, 0.062, 0, 0), (0.018, 0.070, 0.056, 0, 0), (0.016, 0.060, 0.046, 0, 0)], m[k], q, 0.001, 40, 14, 3)
            self.coats.append(q)
        # stairs at the end
        for i in range(9):
            bx("hl_step", (X, L - 1.25 + 0.24 * i, 0.09 + 0.185 * i), (2 * w - 0.02, 0.28, 0.185), m["hlwood"], r, 0.006)
        bx("hl_runner", (X, 2.4, 0.004), (0.70, 3.2, 0.007), m["hlrun"], r, 0.0)
        bx("hl_mat", (X, 0.45, 0.006), (0.76, 0.46, 0.012), m["hlmat"], r, 0.004)
        gl, self.gk = V.emit("hl_globe", (1.0, 0.80, 0.52), 1.4)
        self.globe = lathe("hl_globe", [(max(0.0001, 0.130 * S(q)), -0.130 * C(q)) for q in np.linspace(0, 2.72, 30)], gl, r, (X, 2.3, 2.38), 40, False)
        self.globe.visible_shadow = False
        lathe("hl_gl", [(0.055, 0.09), (0.060, 0.12), (0.060, 0.24)], m["brass"], r, (X, 2.3, 2.38), 30, False)
        self.li = BZ.lamp("hl_li", "POINT", (1.0, 0.78, 0.50), 0.0, 0.12)
        self.li.location = (X, 2.3, 2.30)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on, lamp=1.0, lock=0.0, e=26.0):
        show(self.obs, on)
        self.li.data.energy = e * lamp if on else 0
        self.gk.inputs["Emission Strength"].default_value = 0.03 + 1.4 * lamp
        self.lock.rotation_euler = (0, PI / 2 * lock, 0)


class Room:
    """My room: dark, a bed, a door with a gap under it. The hall lamp of my bike comes in there."""

    def __init__(self, m, rng):
        r = self.root = H.empty("rm")
        X = BX_
        bx("rm_floor", (X, 0, -0.03), (4.6, 5.0, 0.06), m["hlwood"], r, 0.0), bx("rm_ceil", (X, 0, 2.60), (4.6, 5.0, 0.06), m["hlceil"], r, 0.0)
        dw, Y = 0.46, 2.0
        BZ.boxes("rm_wall", [(tr((X + s * (2.2 + dw) / 2, Y + 0.10, 1.30)), (2.2 - dw, 0.20, 2.6)) for s in (-1, 1)] + [(tr((X, Y + 0.10, 2.36)), (2 * dw, 0.20, 0.52))] + [(tr((X + s * 2.25, 0, 1.30)), (0.10, 5.0, 2.6)) for s in (-1, 1)], m["rmwall"], r)
        BZ.boxes("rm_frame", [(tr((X + s * (dw + 0.04), Y - 0.012, 1.07)), (0.10, 0.04, 2.14)) for s in (-1, 1)] + [(tr((X, Y - 0.012, 2.15)), (1.10, 0.047, 0.10))], m["hlwain"], r)
        bx("rm_door", (X, Y + 0.06, 1.075), (2 * dw - 0.008, 0.045, 2.07), m["hlwain"], r, 0.003)
        for z, h in ((0.60, 0.70), (1.52, 0.86)):
            bx("rm_dpan", (X, Y + 0.036, z), (0.58, 0.012, h), m["hlwain"], r, 0.008)
        lathe("rm_knob", [(0.0001, 0.055), (0.020, 0.052), (0.025, 0.040), (0.010, 0.020), (0.010, 0.0)], m["brass"], r, (0, 0, 0), 24).matrix_local = tr((X + 0.36, Y + 0.036, 1.02)) @ rot(PI / 2, 4, "X")
        bx("rm_out", (X, Y + 1.6, -0.03), (2.4, 3.0, 0.06), m["hlwood"], r, 0.0)
        sl, self.sk = V.emit("rm_slit", (1.0, 0.80, 0.50), 0.0)
        self.slit = bx("rm_slit", (X, Y + 0.085, 0.020), (2 * dw, 0.004, 0.036), sl, r, 0.0)
        self.slit.visible_shadow = False
        # the bed: I look past my own feet
        rows = []
        bx("rm_foot", (X - 0.15, -0.38, 0.36), (1.06, 0.06, 0.72), m["hlwood"], r, 0.010), bx("rm_bedb", (X - 0.15, -1.45, 0.26), (1.00, 2.10, 0.20), m["hlwood"], r, 0.01), bx("rm_matt", (X - 0.15, -1.45, 0.44), (0.96, 2.04, 0.18), m["rmsheet"], r, 0.05)

        def quilt(u, v):
            a, b = -0.60 + 1.20 * u, -1.98 + 1.54 * v
            z = 0.60 + 0.030 * V.nz(a, b, 3.0, 4) + 0.012 * V.nz(a, b, 9.0, 6)
            z += 0.10 * np.exp(-((np.abs(a) - 0.13) / 0.10) ** 2) * np.clip((b + 2.3) / 0.5, 0, 1) * np.clip((-0.42 - b) / 0.12 + 0.2, 0, 1) + 0.09 * np.exp(-((b + 0.62) / 0.10) ** 2) * np.exp(-((np.abs(a) - 0.12) / 0.09) ** 2)
            z -= 0.26 * np.clip((np.abs(a) - 0.47) / 0.13, 0, 1) ** 1.6
            return X - 0.15 + a, b, z
        self.quilt = V.grid("rm_quilt", 130, 160, quilt, m["rmquilt"])
        self.quilt.parent = r
        self.li = BZ.lamp("rm_li", "AREA", (1.0, 0.82, 0.54), 0.0, 0.9)
        self.li.data.shape, self.li.data.size, self.li.data.size_y = "RECTANGLE", 0.90, 0.05
        self.li.matrix_world = tr((X, Y - 0.02, 0.030)) @ V3((0, -1, 0.02)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on, k=0.0, e=16.0):
        show(self.obs, on)
        self.sk.inputs["Emission Strength"].default_value = 5.0 * k
        self.li.data.energy = e * k if on else 0


class Trail:
    """Where I ran: a line trodden into the pale moor, seen from above. set(0..1)."""

    def __init__(self, m, c, r, a0, a1):
        cu = self.cu = bpy.data.curves.new("tr_line", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.13, 2
        sp = cu.splines.new("POLY")
        self.at, n = (lambda u: (c[0] + r * (1 + 0.10 * S(5 * PI * u)) * C(a0 + (a1 - a0) * u), c[1] + r * (1 + 0.10 * S(5 * PI * u)) * S(a0 + (a1 - a0) * u))), 160
        sp.points.add(n)
        for i in range(n + 1):
            x, y = self.at(i / n)
            sp.points[i].co = (x, y, lz(x, y) + 0.03, 1)
        cu.materials.append(m["trailm"])
        cu.bevel_factor_mapping_end = "SPLINE"
        self.o = bpy.data.objects.new("tr_line", cu)
        bpy.context.scene.collection.objects.link(self.o)

    def set(self, k=0.0):
        self.o.hide_render = k <= 0.001
        self.cu.bevel_factor_end = min(1.0, max(0.0, k))

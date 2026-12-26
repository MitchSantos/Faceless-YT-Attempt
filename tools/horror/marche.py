"""marche.py: the world of EP68, the day a whole city wears masks (after the Nain Rouge of Detroit). A street of brown brick at the end of winter,
a parade of painted paper heads, June who is an owl, Ollie who is five and dressed as him, and the one they are all out for.
Red belongs to two people only.
"""
import math
import random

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
import eier as X
import eire as E
import hag as H
import hameln as HA
import khlong as KH
import mere as ME
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import vanity as VA
import village as V
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
RX = 160.0                                                      # the room at home
GX = 80.0                                                       # the place before there was a city


def points(name, rough, spec, bump=0.0, scale=60.0, key="tone"):
    """A material that takes its colour from the points; bump = the grain of torn paper."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeVertexColor")
    a.layer_name = key
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, spec
    if bump:
        c, n, q = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, 4
        q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = bump, 0.004
        nt.links.new(c.outputs["Object"], n.inputs["Vector"]), nt.links.new(n.outputs["Fac"], q.inputs["Height"]), nt.links.new(q.outputs["Normal"], b.inputs["Normal"])
    return m


def dyed(name, rough=0.92, scale=230.0, bump=0.25, dark=1.0):
    """Wool in the colour of the object that wears it."""
    m = D.mat(name, (0.5, 0.5, 0.5), rough, (0.40, 0.40, 0.40), scale, bump)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    old = b.inputs["Base Color"].links[0].from_socket
    i, x = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeVectorMath")
    x.operation = "MULTIPLY"
    y = nt.nodes.new("ShaderNodeVectorMath")
    y.operation = "SCALE"
    y.inputs["Scale"].default_value = 2.0 * dark
    nt.links.new(old, x.inputs[0]), nt.links.new(i.outputs["Color"], x.inputs[1]), nt.links.new(x.outputs[0], y.inputs[0]), nt.links.new(y.outputs[0], b.inputs["Base Color"])
    return m


def scarfmat(name):
    """Scarves: everybody has another one."""
    m = D.mat(name, (0.5, 0.5, 0.5), 0.95, (0.42, 0.42, 0.42), 160, 0.5)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    i, r = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    cs = ((0.42, 0.36, 0.24), (0.060, 0.140, 0.150), (0.340, 0.230, 0.060), (0.130, 0.120, 0.100), (0.110, 0.150, 0.070), (0.300, 0.300, 0.290))
    e = r.color_ramp.elements
    while len(e) < len(cs):
        e.new(0.5)
    for k, c in enumerate(cs):
        e[k].position, e[k].color = k / len(cs), (*c, 1)
    nt.links.new(i.outputs["Random"], r.inputs["Fac"]), nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return m


def mats():
    m = BT.mats()
    for k, v in BK.mats().items():
        m.setdefault(k, v)
    n, g = D.mat, Q.gloss
    br = lambda k, a, b_: BZ.blocks(k, a, b_, (0.150, 0.138, 0.120), 0.225, 0.076, 0.55, gap=0.010)    # noqa: E731
    m.update(
        # the city: brown, grey, ochre. No red anywhere
        mbr0=br("mc_br0", (0.150, 0.098, 0.066), (0.098, 0.064, 0.045)), mbr1=br("mc_br1", (0.205, 0.158, 0.108), (0.140, 0.104, 0.070)), mbr2=br("mc_br2", (0.118, 0.098, 0.084), (0.074, 0.062, 0.054)),
        mstone=n("mc_stone", (0.330, 0.300, 0.250), 0.9, (0.240, 0.215, 0.178), 7, 0.4), mstone2=n("mc_stone2", (0.245, 0.232, 0.205), 0.9, (0.170, 0.160, 0.142), 9, 0.4), mcorn=n("mc_corn", (0.105, 0.112, 0.098), 0.7, (0.070, 0.075, 0.066), 9, 0.2),
        mframe=n("mc_frame", (0.420, 0.390, 0.320), 0.6, (0.340, 0.315, 0.260), 14, 0.15), mglass=g(n("mc_glass", (0.030, 0.040, 0.046), 0.08, (0.022, 0.028, 0.034), 2), 0.06, 0.65), miron=g(n("mc_iron", (0.028, 0.030, 0.032), 0.5, (0.016, 0.017, 0.018), 40, 0.2), 0.45, 0.4),
        masph=n("mc_asph", (0.128, 0.126, 0.122), 0.82, (0.094, 0.093, 0.092), 3.2, 0.45), mwalk=BZ.blocks("mc_walk", (0.270, 0.258, 0.232), (0.215, 0.205, 0.185), (0.110, 0.105, 0.095), 1.25, 1.25, 0.35, True, gap=0.010, rough=0.92), mkerb=n("mc_kerb", (0.250, 0.240, 0.215), 0.9, (0.185, 0.178, 0.160), 8, 0.4),
        msnow=n("mc_snow", (0.62, 0.64, 0.66), 0.75, (0.48, 0.49, 0.50), 9, 0.7), mbark=n("mc_bark", (0.095, 0.076, 0.058), 0.95, (0.055, 0.044, 0.034), 26, 0.9),
        mdoor0=g(n("mc_door0", (0.045, 0.120, 0.125), 0.5, (0.035, 0.095, 0.100), 14, 0.15), 0.42, 0.4), mdoor1=g(n("mc_door1", (0.250, 0.165, 0.040), 0.5, (0.205, 0.132, 0.032), 14, 0.15), 0.42, 0.4), mdoor2=g(n("mc_door2", (0.055, 0.075, 0.045), 0.5, (0.042, 0.058, 0.035), 14, 0.15), 0.42, 0.4), mbrass=BI._metal(n("mc_brass", (0.55, 0.37, 0.13), 0.32, (0.42, 0.27, 0.09), 20, 0.1), 0.9),
        # paper heads and those who carry them
        mpaint=points("mc_paint", 0.66, 0.30, 0.55, 55), mpaper=n("mc_paper", (0.420, 0.375, 0.290), 0.9, (0.340, 0.300, 0.230), 40, 0.6), mhole=n("mc_hole", (0.006, 0.006, 0.007), 0.9), mstring=n("mc_string", (0.55, 0.52, 0.44), 0.8),
        mcoat=dyed("mc_coat"), mtrou=dyed("mc_trou", 0.92, 260, 0.2, 0.42), mscarf=scarfmat("mc_scarf"), mglove=n("mc_glove", (0.052, 0.046, 0.042), 0.9, (0.034, 0.030, 0.028), 200, 0.3), mboot=g(n("mc_boot", (0.048, 0.034, 0.026), 0.5, (0.028, 0.020, 0.016), 40, 0.2), 0.45, 0.35),
        mdrum=g(n("mc_drum", (0.050, 0.150, 0.160), 0.4, (0.040, 0.120, 0.130), 6, 0.1), 0.35, 0.45), mskinh=n("mc_skinh", (0.62, 0.57, 0.46), 0.7, (0.52, 0.47, 0.37), 5, 0.1), mhoop=g(n("mc_hoop", (0.420, 0.290, 0.090), 0.4, (0.350, 0.235, 0.070), 14, 0.15), 0.35, 0.45), mstick=n("mc_stick", (0.45, 0.33, 0.18), 0.6, (0.36, 0.26, 0.14), 30, 0.2), mfelt=n("mc_felt", (0.55, 0.52, 0.45), 0.95, (0.46, 0.43, 0.37), 90, 0.6),
        # June and Ollie
        juskin=RU.skin("mc_juskin", (0.330, 0.180, 0.105), (0.275, 0.142, 0.080), (0.380, 0.140, 0.105), (0.080, 0.034, 0.022), 0.05), juhand=n("mc_juhand", (0.300, 0.162, 0.094), 0.46, (0.250, 0.132, 0.076), 30, 0.08), junail=n("mc_junail", (0.420, 0.255, 0.170), 0.35), curly=n("mc_curly", (0.020, 0.015, 0.012), 0.7, (0.036, 0.027, 0.021), 260, 0.2), juiris=m["iris"],
        jucoat=n("mc_jucoat", (0.060, 0.175, 0.170), 0.92, (0.045, 0.138, 0.134), 230, 0.3), jujean=n("mc_jujean", (0.070, 0.085, 0.125), 0.85, (0.046, 0.058, 0.090), 170, 0.3), juknit=n("mc_juknit", (0.520, 0.360, 0.090), 0.95, (0.420, 0.285, 0.066), 150, 0.6),
        olcoat=g(n("mc_olcoat", (0.520, 0.032, 0.018), 0.4, (0.440, 0.025, 0.014), 7, 0.10), 0.32, 0.45), olrim=n("mc_olrim", (0.400, 0.022, 0.014), 0.6), olboot=g(n("mc_olboot", (0.640, 0.430, 0.045), 0.3, (0.560, 0.370, 0.036), 5, 0.05), 0.22, 0.5), olblue=n("mc_olblue", (0.055, 0.130, 0.330), 0.95, (0.040, 0.100, 0.260), 170, 0.7), olgreen=n("mc_olgreen", (0.110, 0.250, 0.060), 0.95, (0.085, 0.200, 0.045), 170, 0.7),
        yarn=n("mc_yarn", (0.026, 0.022, 0.022), 0.95, (0.040, 0.034, 0.034), 220, 0.5),
        # him
        hired=n("mc_hired", (0.300, 0.022, 0.015), 0.95, (0.190, 0.012, 0.009), 34, 0.75), hirim=n("mc_hirim", (0.150, 0.075, 0.045), 0.95, (0.080, 0.040, 0.025), 60, 0.8), hiboot=n("mc_hiboot", (0.040, 0.026, 0.019), 0.75, (0.020, 0.013, 0.010), 22, 0.7), hihand=n("mc_hihand", (0.330, 0.050, 0.030), 0.50, (0.215, 0.028, 0.018), 42, 0.30), hinail=g(n("mc_hinail", (0.060, 0.034, 0.024), 0.4, (0.035, 0.020, 0.014), 30, 0.2), 0.35, 0.4),
        hiskin=RU.skin("mc_hiskin", (0.360, 0.056, 0.034), (0.230, 0.030, 0.019), (0.460, 0.050, 0.030), (0.060, 0.016, 0.010), 0.12), hieye=amber("mc_hieye"), hibeard=n("mc_hibeard", (0.090, 0.070, 0.058), 0.8, (0.150, 0.125, 0.105), 300, 0.2),
    )
    return m


# ---------------------------------------------------------------- one mesh out of many
def bake(name, obs):
    """Everything in obs as it stands now, in one mesh: positions, materials, painted points."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    P, F, FN, MI, SM, T_, ms = [], [], [], [], [], [], []
    b = 0
    for o in obs:
        if o.type not in ("MESH", "CURVE"):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        n = len(me.vertices)
        if not n:
            e.to_mesh_clear()
            continue
        p = np.zeros(n * 3, np.float32)
        me.vertices.foreach_get("co", p)
        A = np.array(o.matrix_world)
        p = p.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]
        lp, k = np.zeros(len(me.loops), np.int32), len(me.polygons)
        me.loops.foreach_get("vertex_index", lp)
        lt, mi, sm = np.zeros(k, np.int32), np.zeros(k, np.int32), np.zeros(k, bool)
        me.polygons.foreach_get("loop_total", lt), me.polygons.foreach_get("material_index", mi), me.polygons.foreach_get("use_smooth", sm)
        slot = [q.material for q in o.material_slots] or [None]
        for q in slot:
            if q not in ms:
                ms.append(q)
        look = np.array([ms.index(q) for q in slot])
        col = np.ones((n, 4), np.float32)
        a = me.color_attributes.get("tone") if hasattr(me, "color_attributes") else None
        if a is not None and a.domain == "POINT" and len(a.data) == n:
            c = np.zeros(n * 4, np.float32)
            a.data.foreach_get("color", c)
            col = c.reshape(-1, 4)
        P.append(p), F.append(lp + b), FN.append(lt), MI.append(look[np.clip(mi, 0, len(slot) - 1)]), SM.append(sm), T_.append(col)
        b += n
        e.to_mesh_clear()
    P, F, FN, MI, SM, T_ = np.concatenate(P), np.concatenate(F), np.concatenate(FN), np.concatenate(MI), np.concatenate(SM), np.concatenate(T_)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P)), me.loops.add(len(F)), me.polygons.add(len(FN))
    me.vertices.foreach_set("co", P.astype(np.float32).ravel()), me.loops.foreach_set("vertex_index", F.astype(np.int32))
    me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(FN)[:-1]]).astype(np.int32))
    for q in ms:
        me.materials.append(q)
    me.update()
    me.polygons.foreach_set("material_index", MI.astype(np.int32)), me.polygons.foreach_set("use_smooth", SM)
    me.color_attributes.new("tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", T_.astype(np.float32).ravel())
    me.update(), me.validate()
    return me


def put(name, me, M=None, par=None, col=None):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = par
    if M is not None:
        o.matrix_world = M
    if col is not None:
        o.color = (*col, 1)
    return o


def drop(*obs):
    for o in obs:
        for q in list(fam(o))[::-1]:
            bpy.data.objects.remove(q)


# ---------------------------------------------------------------- painted paper
def _dir(a, e):
    return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)


def paper(name, R, m, par, paint, bumps=(), holes=(), span=(-PI, PI), rise=(-1.15, PI / 2), n=(150, 110), shape=None, thick=0.0045, inner="mpaper", seed=1):
    """Paper pulp over a balloon. R: the three radii; bumps (a, e, radius, height) in angles; holes (a, e, half width, half height), cut clean through;
    paint(a, e, d) -> colours (n, 3); shape(P, a, e, d) -> P for anything else. a = 0 looks to -Y."""
    na, ne = n
    A, E_ = np.meshgrid(np.linspace(span[0], span[1], na), np.linspace(rise[0], rise[1], ne), indexing="ij")
    A, E_ = A.ravel(), E_.ravel()
    kill = np.zeros(len(A), bool)
    for ha, he, hw, hh in holes:                                # the rim of a hole lies exactly on its outline
        x, y = (A - ha) * np.cos(he) / hw, (E_ - he) / hh
        q = np.hypot(x, y)
        st = max((span[1] - span[0]) / na / hw, (rise[1] - rise[0]) / ne / hh)
        kill |= q < 1 - 0.55 * st
        rim = (q >= 1 - 0.55 * st) & (q < 1 + 0.75 * st)
        A[rim], E_[rim] = ha + x[rim] / q[rim] * hw / math.cos(he), he + y[rim] / q[rim] * hh
    d = _dir(A, E_)
    r = np.ones(len(A))
    for ba, be, br, bh in bumps:
        q = np.arccos(np.clip(d @ _dir(np.array(ba), np.array(be)), -1, 1))
        r += bh * np.exp(-(q / br) ** 2)
    r += 0.012 * ME.V.nz(d[:, 0] * 3 + seed, d[:, 1] * 3 + d[:, 2] * 2.1, 1.0, seed) + 0.004 * ME.V.nz(d[:, 0] * 11 + seed, d[:, 2] * 11 + d[:, 1] * 7, 1.0, seed + 1)
    P = d * r[:, None] * np.array(R)
    if shape:
        P = shape(P, A, E_, d)
    i = (np.arange(na - 1)[:, None] * ne + np.arange(ne - 1)[None]).ravel()
    f = np.stack([i, i + ne, i + ne + 1, i + 1], 1)
    f = f[~kill[f].any(1)]
    col = np.clip(paint(A, E_, d), 0, 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P)), me.loops.add(f.size), me.polygons.add(len(f))
    me.vertices.foreach_set("co", P.astype(np.float32).ravel()), me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)), me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    me.color_attributes.new("tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
    me.update(), me.validate()
    me.materials.append(m["mpaint"]), me.materials.append(m[inner])
    o = put(name, me, None, par)
    q = o.modifiers.new("t", "SOLIDIFY")
    q.thickness, q.offset, q.material_offset, q.material_offset_rim = thick, -1, 1, 1
    return o


def _mix(a, b_, k):
    return np.asarray(a) * (1 - k[:, None]) + np.asarray(b_) * k[:, None]


def _sm(x, a, b_):
    t = np.clip((x - a) / (b_ - a), 0, 1)
    return t * t * (3 - 2 * t)


def _brush(d, seed, k=0.10):
    """Uneven poster paint."""
    return 1 + k * ME.V.nz(d[:, 0] * 9 + seed, d[:, 2] * 3.2 + d[:, 1], 1.0, seed) + 0.6 * k * ME.V.nz(d[:, 0] * 28, d[:, 2] * 9 + seed, 1.0, seed + 3)


def _pts(name, items, m, par, col=None):
    """Small painted extras: items (outline points, thickness)."""
    out = []
    for P, th in items:
        n = len(P)
        me = bpy.data.meshes.new(name)
        c = np.mean(P, 0)
        me.from_pydata([tuple(p) for p in P] + [tuple(c)], [], [(i, (i + 1) % n, n) for i in range(n)])
        me.update()
        if col is not None:
            me.color_attributes.new("tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.tile((*col, 1.0), n + 1))
        me.materials.append(m)
        o = put(name, me, None, par)
        q = o.modifiers.new("t", "SOLIDIFY")
        q.thickness, q.offset = th, 0
        out.append(o)
    return out


def tinted(o, col):
    """Gives a finished mesh one painted colour."""
    a = o.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.tile((*col, 1.0), len(o.data.vertices)).astype(np.float32))
    return o


BIG = (0.205, 0.195, 0.225)                                     # a head that goes over a head
EYES = ((-0.42, 0.06, 0.115, 0.135), (0.42, 0.06, 0.115, 0.135))


def _cone(name, a, b_, r0, r1, m, par, n=20, bend=0.0, flat=1.0):
    a, b_ = V3(a), V3(b_)
    ax = (b_ - a)
    s = ax.cross(V3((0, 1, 0)))
    s = (s if s.length > 1e-4 else V3((1, 0, 0))).normalized()
    u = ax.normalized().cross(s)
    rows = [[a + ax * k + u * bend * S(PI * k) + (s * C(q) + u * S(q) * flat) * (r0 + (r1 - r0) * k) for q in [2 * PI * i / n for i in range(n)]] for k in np.linspace(0, 1, 12)]
    return D.loft(name, rows, m, par, cap=True)


def head_moon(m, r):
    pal, dim, ink = (0.560, 0.540, 0.450), (0.330, 0.345, 0.340), (0.045, 0.055, 0.080)

    def paint(a, e, d):
        k = np.zeros(len(a))
        for ca, ce, cr in ((0.9, 0.55, 0.22), (-1.0, 0.20, 0.17), (0.25, 0.95, 0.20), (1.35, -0.25, 0.24), (-0.75, -0.75, 0.15), (2.4, 0.4, 0.4), (-2.3, 0.6, 0.3)):
            k = np.maximum(k, 1 - _sm(np.arccos(np.clip(d @ _dir(np.array(ca), np.array(ce)), -1, 1)), cr * 0.75, cr))
        c = _mix(pal, dim, k * 0.8)
        y = -0.52 + 0.30 * (a / 0.60) ** 2                      # a sleepy painted mouth
        c = _mix(c, ink, (1 - _sm(np.abs(e - y), 0.020, 0.036)) * (np.abs(a) < 0.60))
        return c * _brush(d, 3)[:, None]
    return [paper("mk_moon", (0.225, 0.205, 0.235), m, r, paint, bumps=((0, -0.12, 0.17, 0.16), (0.60, -0.28, 0.24, 0.05), (-0.60, -0.28, 0.24, 0.05)), holes=EYES, seed=3)]


def head_sun(m, r):
    gold, deep, ink = (0.640, 0.400, 0.055), (0.460, 0.250, 0.030), (0.070, 0.045, 0.020)

    def paint(a, e, d):
        q = np.hypot(np.abs(a) - 0.62, e + 0.28)
        c = _mix(gold, deep, 0.8 * (1 - _sm(q, 0.13, 0.19)))
        y = -0.60 + 0.42 * (a / 0.55) ** 2
        c = _mix(c, ink, (1 - _sm(np.abs(e - y), 0.024, 0.040)) * (np.abs(a) < 0.55))
        return c * _brush(d, 5)[:, None]
    out = [paper("mk_sun", (0.205, 0.190, 0.215), m, r, paint, bumps=((0, -0.10, 0.17, 0.13),), holes=EYES, seed=5)]
    for i in range(16):
        q = 2 * PI * i / 16
        w, L = 0.040, (0.115 if i % 2 else 0.078)
        c, s, t = V3((0, 0.03, 0)), V3((C(q), 0, S(q))), V3((-S(q), 0, C(q)))
        out += _pts("mk_ray", [([c + s * 0.180 + t * w, c + s * 0.180 - t * w, c + s * (0.190 + L)], 0.008)], m["mpaint"], r, deep if i % 2 else gold)
    return out


def head_hare(m, r):
    fur, pale, ink = (0.330, 0.270, 0.190), (0.560, 0.510, 0.400), (0.060, 0.045, 0.035)

    def paint(a, e, d):
        c = _mix(fur, pale, (1 - _sm(np.hypot(a / 0.60, (e + 0.40) / 0.45), 0.75, 1.0)))
        c = _mix(c, ink, (1 - _sm(np.abs(a), 0.014, 0.030)) * (e < -0.28) * (e > -0.58))
        c = _mix(c, ink, 1 - _sm(np.hypot(a / 0.12, (e + 0.20) / 0.075), 0.80, 1.0))
        for k in range(-7, 8):                                  # painted tufts
            c = _mix(c, pale, 0.5 * (1 - _sm(np.abs(a - 0.42 * k - 0.07 * np.sin(9 * e + k)), 0.012, 0.03)) * (e > 0.45))
        return c * _brush(d, 7)[:, None]
    out = [paper("mk_hare", (0.185, 0.215, 0.210), m, r, paint, bumps=((0, -0.35, 0.42, 0.22), (0.24, -0.42, 0.17, 0.07), (-0.24, -0.42, 0.17, 0.07)), holes=((-0.52, 0.10, 0.11, 0.14), (0.52, 0.10, 0.11, 0.14)), seed=7)]
    for s in (-1, 1):
        P = [V3((s * 0.075, 0.02, 0.180)), V3((s * 0.095, 0.035, 0.320)), V3((s * (0.115 if s < 0 else 0.150), 0.030, 0.430)), V3((s * (0.120 if s < 0 else 0.260), 0.010, 0.545 if s < 0 else 0.440))]
        q = D.bez(P, 24)
        w = lambda k: 0.050 * S(PI * (0.10 + 0.84 * k)) ** 0.7    # noqa: E731
        rows = [[p + V3((w(i / 24) * x, 0.018 * (x * x - 0.5), 0)) for x in np.linspace(-1, 1, 11)] for i, p in enumerate(q)]
        o = D.loft("mk_ear", rows, m["mpaint"], r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        me = o.data
        c = [(*(pale if 2 < (i % 11) < 8 and 11 < i < 230 else fur), 1.0) for i in range(len(me.vertices))]
        me.color_attributes.new("tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(c, np.float32).ravel())
        out.append(o)
    return out


def head_crow(m, r):
    ink, blue, ring = (0.026, 0.028, 0.036), (0.060, 0.080, 0.125), (0.470, 0.430, 0.330)

    def paint(a, e, d):
        k = 0.5 + 0.5 * np.sin(17 * a) * np.sin(22 * e + 3 * np.abs(np.sin(8.5 * a)))
        c = _mix(ink, blue, k * 0.55 * (np.abs(a) > 0.7))
        for s in (-1, 1):
            q = np.hypot((a - s * 0.50) / 0.21, (e - 0.12) / 0.235)
            c = _mix(c, ring, 1 - _sm(q, 0.92, 1.0))
        return c * _brush(d, 9, 0.16)[:, None]
    out = [paper("mk_crow", (0.190, 0.205, 0.215), m, r, paint, bumps=((0, -0.15, 0.30, 0.12),), holes=((-0.50, 0.12, 0.115, 0.13), (0.50, 0.12, 0.115, 0.13)), seed=9)]
    out.append(tinted(_cone("mk_beak", (0, -0.165, -0.035), (0, -0.455, -0.120), 0.075, 0.006, m["mpaint"], r, 24, 0.030, 0.72), (0.215, 0.190, 0.140)))
    for i in range(7):
        a = -0.9 + 0.3 * i
        out += _pts("mk_tuft", [([V3((0.10 * S(a) + 0.018, 0.05, 0.195)), V3((0.10 * S(a) - 0.018, 0.05, 0.195)), V3((0.17 * S(a), 0.13, 0.275 + 0.02 * (i % 2)))], 0.006)], m["mpaint"], r, ink)
    return out


def head_fish(m, r):
    sc, belly, ink = (0.150, 0.300, 0.300), (0.520, 0.500, 0.390), (0.030, 0.050, 0.055)

    def paint(a, e, d):
        g = np.sin(14 * a + PI * np.floor(e * 7.0)) * 0.5 + 0.5
        c = _mix(sc, (0.085, 0.190, 0.200), _sm(g, 0.6, 0.95) * (np.abs(a) > 0.75))
        c = _mix(c, belly, 1 - _sm(e + 0.18 * np.cos(a), -0.42, -0.22))
        for s in (-1, 1):
            q = np.hypot((a - s * 0.62) / 0.23, (e - 0.16) / 0.25)
            c = _mix(c, (0.600, 0.570, 0.450), 1 - _sm(q, 0.90, 1.0))
        q = np.hypot(a / 0.26, (e + 0.28) / 0.15)
        c = _mix(c, ink, 1 - _sm(q, 0.60, 0.72))
        return c * _brush(d, 11)[:, None]
    out = [paper("mk_fish", (0.175, 0.225, 0.220), m, r, paint, bumps=((0, -0.12, 0.20, 0.14), (0, -0.44, 0.20, 0.14), (0, -0.28, 0.13, -0.10)), holes=((-0.62, 0.16, 0.115, 0.13), (0.62, 0.16, 0.115, 0.13)), seed=11)]
    fin = [V3((0, -0.06 + 0.23 * k, 0.205 - 0.05 * k * k + (0.115 * S(PI * min(1, k * 1.05)) * (1 + 0.14 * (i % 2))))) for i, k in enumerate(np.linspace(0, 1, 13))]
    out += _pts("mk_fin", [(fin + [V3((0, 0.17, 0.12)), V3((0, 0.05, 0.18))], 0.008)], m["mpaint"], r, (0.420, 0.290, 0.070))
    return out


def head_cat(m, r):
    fur, dark, pale, ink = (0.250, 0.235, 0.215), (0.090, 0.085, 0.082), (0.550, 0.520, 0.440), (0.040, 0.035, 0.035)

    def paint(a, e, d):
        k = _sm(np.sin(20 * a) * (e > 0.42) + np.sin(17 * e + 3 * np.abs(a)) * (np.abs(a) > 0.95), 0.3, 0.6)
        c = _mix(fur, dark, k)
        c = _mix(c, pale, 1 - _sm(np.hypot(a / 0.42, (e + 0.38) / 0.24), 0.80, 1.0))
        c = _mix(c, ink, 1 - _sm(np.hypot(a / 0.095, (e + 0.20) / 0.055), 0.80, 1.0))
        y = -0.42 + 0.16 * np.abs(np.sin(a / 0.30 * PI / 2 * 1.0 + PI / 2))
        c = _mix(c, ink, (1 - _sm(np.abs(e - y + 0.02), 0.014, 0.028)) * (np.abs(a) < 0.40))
        return c * _brush(d, 13)[:, None]
    out = [paper("mk_cat", (0.215, 0.190, 0.195), m, r, paint, bumps=((0, -0.32, 0.30, 0.13),), holes=((-0.46, 0.08, 0.135, 0.10), (0.46, 0.08, 0.135, 0.10)), seed=13)]
    for s in (-1, 1):
        out.append(tinted(_cone("mk_ear", (s * 0.120, 0.01, 0.120), (s * 0.170, 0.02, 0.275), 0.066, 0.006, m["mpaint"], r, 20, 0.0, 0.42), fur))
        for k in range(3):
            D.tube("mk_whisk", [V3((s * 0.070, -0.205, -0.065 - 0.016 * k)), V3((s * 0.165, -0.225, -0.050 - 0.030 * k)), V3((s * 0.265, -0.200, -0.060 - 0.045 * k))], 0.0022, m["mstring"], r)
    return out


def head_house(m, r):
    """Somebody came as his own house."""
    e = H.empty("mk_house", r)
    wall, trim, lit = tinted, (0.520, 0.470, 0.350), (0.045, 0.045, 0.050)
    b = [tinted(bx("mk_hwall", (0, 0.0, -0.030), (0.330, 0.300, 0.350), m["mpaint"], e, 0.012), (0.300, 0.330, 0.250))]
    ro = D.loft("mk_hroof", [[(-0.205, y, 0.140), (0, y, 0.320), (0.205, y, 0.140), (0.185, y, 0.122), (0, y, 0.286), (-0.185, y, 0.122)] for y in (-0.185, 0.185)], m["mpaint"], e, cap=True)
    b.append(tinted(ro, (0.130, 0.105, 0.085)))
    b.append(tinted(E.solid("mk_hgab", [(x, y, z) for y in (-0.148, 0.148) for x, z in ((-0.165, 0.14), (0.165, 0.14), (0, 0.286))], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m["mpaint"], e, False), (0.300, 0.330, 0.250)))
    for s in (-1, 1):
        b.append(bx("mk_hwin", (s * 0.078, -0.151, 0.035), (0.082, 0.004, 0.098), m["mhole"], e, 0.0))
        for c, d_ in (((s * 0.078, -0.155, 0.088), (0.108, 0.014, 0.013)), ((s * 0.078, -0.155, -0.018), (0.108, 0.014, 0.013)), ((s * 0.078 - 0.047, -0.155, 0.035), (0.013, 0.014, 0.112)), ((s * 0.078 + 0.047, -0.155, 0.035), (0.013, 0.014, 0.112)), ((s * 0.078, -0.155, 0.035), (0.006, 0.010, 0.100)), ((s * 0.078, -0.155, 0.035), (0.090, 0.010, 0.006))):
            b.append(tinted(bx("mk_hfr", c, d_, m["mpaint"], e, 0.001), trim))
    b.append(tinted(bx("mk_hdoor", (0, -0.153, -0.128), (0.078, 0.010, 0.142), m["mpaint"], e, 0.003), (0.050, 0.150, 0.165)))
    b.append(tinted(bx("mk_hchim", (0.105, 0.03, 0.290), (0.055, 0.060, 0.110), m["mpaint"], e, 0.003), (0.330, 0.290, 0.220)))
    return b


def head_bear(m, r):
    fur, pale, ink = (0.165, 0.105, 0.062), (0.420, 0.320, 0.210), (0.030, 0.024, 0.022)

    def paint(a, e, d):
        c = _mix(fur, pale, 1 - _sm(np.hypot(a / 0.46, (e + 0.34) / 0.34), 0.86, 1.0))
        c = _mix(c, ink, 1 - _sm(np.hypot(a / 0.15, (e + 0.12) / 0.085), 0.82, 1.0))
        y = -0.52 + 0.22 * (a / 0.36) ** 2
        c = _mix(c, ink, (1 - _sm(np.abs(e - y), 0.018, 0.034)) * (np.abs(a) < 0.36))
        return c * _brush(d, 15, 0.16)[:, None]
    out = [paper("mk_bear", (0.210, 0.200, 0.212), m, r, paint, bumps=((0, -0.30, 0.34, 0.24),), holes=((-0.46, 0.14, 0.095, 0.105), (0.46, 0.14, 0.095, 0.105)), seed=15)]
    for s in (-1, 1):
        o = tinted(bx("mk_ear", (0, 0, 0), (0.1, 0.1, 0.1), m["mpaint"], r, 0.0), fur)
        bpy.data.objects.remove(o)
        q = D.loft("mk_ear", [[(s * 0.150 + 0.062 * S(PI * j / 10) * C(a), 0.01 - 0.030 * C(PI * j / 10), 0.165 + 0.062 * S(PI * j / 10) * S(a)) for a in [2 * PI * i / 24 for i in range(24)]] for j in range(1, 10)], m["mpaint"], r)
        out.append(tinted(q, fur))
    return out


HEADS = dict(moon=head_moon, sun=head_sun, hare=head_hare, crow=head_crow, fish=head_fish, cat=head_cat, house=head_house, bear=head_bear)


def heads(m):
    """The paper heads, each one mesh with the neck of its wearer at the origin (chin edge about z -0.19)."""
    out = {}
    for k, fn in HEADS.items():
        r = H.empty("mk_r")
        fn(m, r)
        obs = fam(r)
        me = bake("mk_" + k, obs)
        # a dark inside, so nobody sees through
        out[k] = me
        drop(r)
    return out


def owl(m, name="owl"):
    """June's mask: only the front of a face. Origin in the middle of her head."""
    r = H.empty(name)
    cream, brown, deep, ring = (0.560, 0.490, 0.350), (0.270, 0.165, 0.075), (0.120, 0.070, 0.034), (0.600, 0.540, 0.400)

    def paint(a, e, d):
        u, v = a * 8.0, e * 8.5
        row = np.floor(v)
        x = (u + 0.5 * (row % 2)) % 1.0 - 0.5
        y = v - row
        edge = _sm(y - (1 - 3.2 * x * x) * 0.55, -0.10, 0.10)
        c = _mix(brown, cream, 0.75 * edge)
        c = _mix(c, deep, 0.6 * (1 - _sm(np.abs(y - (1 - 3.2 * x * x) * 0.55), 0.05, 0.13)))
        for s in (-1, 1):
            q = np.hypot((a - s * 0.42) / 0.40, (e - 0.08) / 0.42)
            c = _mix(c, ring, 1 - _sm(q, 0.92, 1.0))
            th = np.arctan2(e - 0.08, a - s * 0.42)
            c = _mix(c, brown, (1 - _sm(q, 0.90, 1.0)) * _sm(np.sin(26 * th), 0.45, 0.8) * _sm(q, 0.52, 0.6) * 0.7)
            c = _mix(c, deep, (1 - _sm(np.abs(q - 0.97), 0.03, 0.07)))
        return c * _brush(d, 17)[:, None]

    def shape(P, a, e, d):
        for s in (-1, 1):                                       # two ear tufts drawn out of the edge
            q = np.exp(-((a - s * 0.92) / 0.22) ** 2) * _sm(e, 0.62, 1.02)
            P = P + q[:, None] * np.array((s * 0.040, 0.030, 0.105))
        return P
    o = paper(name + "_f", (0.150, 0.158, 0.150), m, r, paint, bumps=((0.42, 0.08, 0.30, 0.05), (-0.42, 0.08, 0.30, 0.05), (0, -0.10, 0.16, 0.10)), holes=((-0.42, 0.08, 0.175, 0.185), (0.42, 0.08, 0.175, 0.185)), span=(-1.42, 1.42), rise=(-0.62, 1.05), n=(170, 110), shape=shape, thick=0.004, seed=17)
    tinted(_cone(name + "_beak", (0, -0.158, 0.012), (0, -0.196, -0.066), 0.026, 0.003, m["mpaint"], r, 20, 0.010, 0.85), (0.480, 0.320, 0.060))
    return r


def his_face(m, name="hm"):
    """What Ollie wears: red poster paint, a big round nose, teeth somebody painted with great care, a string and two strips of tape. Origin in the middle of his head."""
    r = H.empty(name)
    red, deep, ink, tooth = (0.560, 0.035, 0.020), (0.300, 0.016, 0.012), (0.022, 0.016, 0.018), (0.660, 0.610, 0.470)

    def paint(a, e, d):
        c = _mix(red, deep, 0.75 * (1 - _sm(np.hypot((np.abs(a) - 0.66) / 0.24, (e + 0.26) / 0.20), 0.6, 1.0)))
        for s in (-1, 1):                                       # brows with a lot of feeling
            x = (s * a - 0.44) / 0.36
            y = 0.40 + 0.10 * x - 0.10 * x * x
            c = _mix(c, ink, (1 - _sm(np.abs(e - y), 0.050 * np.clip(1.1 - 0.5 * x, 0.3, 2), 0.070 * np.clip(1.1 - 0.5 * x, 0.3, 2))) * (np.abs(x) < 1))
        w = 0.70
        mid = -0.62 + 0.30 * (a / w) ** 2
        hf = 0.125 * np.clip(1 - (a / w) ** 2, 0, 1) ** 0.5
        inside = (1 - _sm(np.abs(e - mid) - hf, -0.005, 0.012)) * (np.abs(a) < w)
        c = _mix(c, ink, inside)
        t = np.abs((a / 0.155) % 1.0 - 0.5) * 2                 # up and down, like a saw
        zig = np.abs((e - mid) / np.maximum(hf, 1e-3)) > (0.12 + 0.62 * t)
        c = _mix(c, tooth, inside * zig * (np.abs(e - mid) < hf * 0.90))
        return c * _brush(d, 19, 0.13)[:, None]
    o = paper(name + "_f", (0.150, 0.160, 0.185), m, r, paint, bumps=((0, -0.10, 0.17, 0.24), (0.62, -0.26, 0.26, 0.08), (-0.62, -0.26, 0.26, 0.08), (0.42, 0.40, 0.24, 0.05), (-0.42, 0.40, 0.24, 0.05), (0, -0.95, 0.30, 0.12)),
              holes=((-0.40, 0.11, 0.135, 0.145), (0.40, 0.11, 0.135, 0.145)), span=(-1.36, 1.36), rise=(-1.02, 1.02), n=(190, 140), thick=0.004, seed=19)
    for s, a, e, q in ((1, 1.12, 0.62, 0.5), (-1, 0.95, -0.52, -0.4)):         # tape
        d = V3(_dir(np.array(s * a), np.array(e)))
        p = V3((d.x * 0.153, d.y * 0.163, d.z * 0.188))
        t = bx(name + "_tape", (0, 0, 0), (0.062, 0.0016, 0.022), m["mskinh"], r, 0.0)
        t.matrix_local = tr(p) @ d.to_track_quat("-Y", "Z").to_matrix().to_4x4() @ rot(q, 4, "Y")
    for s in (-1, 1):                                           # the string
        D.tube(name + "_string", [V3((s * 0.140, -0.030, 0.0)), V3((s * 0.168, 0.030, 0.004)), V3((s * 0.150, 0.120, 0.010)), V3((s * 0.060, 0.170, 0.012)), V3((0, 0.180, 0.012))], 0.0035, m["mstring"], r)
    return r


# ---------------------------------------------------------------- those who carry the heads
class Crowd:
    """Grown-ups in long coats under paper heads. bodies: 8 steps of a walk, a few that stand, cheer or drum; every one is a single mesh, so a street full of them costs little.
    walk(i, M, metres, ...), stand(i, M, kind). A body's head sits at .neck[kind]."""

    def __init__(self, m, many=60, names=None):
        g = BL.Gent(dict(m, skinm=m["mglove"], old=m["mglove"], shirtw=m["mcoat"], band=m["mcoat"], brass=m["mhoop"], nail=m["mglove"], boot=m["mboot"], sole=m["mboot"]), "cw", 1.10, "mcoat", "mtrou", "bhair", 0.0, seed=5, skirt=True)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)
        zs = g.zs
        sc = lathe("cw_scarf", [(0.060, -0.030), (0.105, -0.028), (0.122, 0.004), (0.116, 0.040), (0.098, 0.066), (0.070, 0.070), (0.060, 0.050)], m["mscarf"], g.root, (0, -0.004, zs - 0.010), 48, False)
        sc.scale = (1.06, 0.98, 1.0)
        end = [[(0.045 + 0.045 * x + 0.010 * S(3 * v), -0.128 - 0.040 * S(PI * min(1, v * 1.2)) + 0.004 * S(9 * x), zs + 0.010 - 0.330 * v) for x in np.linspace(-1, 1, 9)] for v in np.linspace(0, 1, 16)]
        q = D.loft("cw_scarfe", end, m["mscarf"], g.root, cap=False, closed=False)
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        self.g, self.body, self.neck = g, {}, {}
        for j in range(16):
            g.walk(tr((0, 0, 0)), j / 16 * 1.16, None, 0.0, 0.0, 1.5)
            self._keep(f"w{j}")
        G_ = B.grip
        g.pose(tr((0, 0, 0)), feet=((-0.095, 0.01, 0, 0), (0.095, -0.02, 0, 0)), lean=0.02)
        self._keep("s0")
        g.pose(tr((0, 0, 0)), feet=((-0.12, -0.02, 0, 0), (0.10, 0.02, 0, 0)), twist=0.12, hands=(G_((-0.13, -0.215, 1.16), (0.90, -0.10, 0.25), (0.1, 0.9, 0.2)), G_((0.10, -0.235, 1.10), (-0.92, -0.05, 0.15), (-0.1, 0.9, 0.2))))
        self._keep("s1")
        for k, (z1, z2) in enumerate(((2.02, 1.90), (1.88, 2.04))):             # both arms up
            g.pose(tr((0, 0, 0)), feet=((-0.11, 0.0, 0, 0), (0.11, 0.0, 0, 0)), hands=(G_((-0.34, -0.10, z1), (-0.15, -0.15, 0.95), (0.1, -0.95, 0.1)), G_((0.36, -0.12, z2), (0.2, -0.2, 0.95), (-0.1, -0.95, 0.1))), hint=(0.9, 0.1, -0.3))
            self._keep(f"c{k}")
        g.pose(tr((0, 0, 0)), lean=0.62, nod=-0.30, drop=0.06, feet=((-0.13, 0.05, 0, 0), (0.12, -0.10, 0, 0)), knees=(0.05, 0.05), hands=(G_((-0.20, -0.42, 0.62), (0.2, -0.3, -0.9), (0.3, 0.9, 0.0)), G_((0.20, -0.44, 0.62), (-0.2, -0.3, -0.9), (-0.3, 0.9, 0.0))))
        self._keep("bow")
        # my father: one arm up, holding the boots of the one on his shoulder
        g.pose(tr((0, 0, 0)), feet=((-0.11, 0.0, 0, 0), (0.12, -0.02, 0, 0)), hands=(None, G_((0.150, -0.350, 1.330), (0.93, -0.05, 0.30), (-0.05, 0.99, -0.05))), hint=(0.9, -0.35, -0.5))
        self._keep("dad")
        # a big drum on the belly, a stick with a felt ball on either side
        dr = self.drum(m)
        for j in range(16):
            s_ = j / 16 * 1.16
            a, b_ = 0.5 + 0.5 * C(2 * PI * j / 16), 0.5 - 0.5 * C(2 * PI * j / 16)
            hs = []
            for s, k in ((-1, a), (1, b_)):
                w = V3((s * (0.400 + 0.060 * (1 - k)), -0.330, 1.120 + 0.150 * (1 - k)))
                hs.append(G_(w, V3((-s * 0.10, -0.95, 0.10 + 0.35 * (1 - k))), V3((-s * 0.95, 0.05, -0.1))))
            self._walkarms(g, s_, tuple(hs))
            dr.matrix_world = tr((0, -0.030, 1.02 + 0.015 * C(4 * PI * j / 16))) @ rot(0.05, 4, "X")
            for (st, ball), h, s, k in zip(self.sticks, g.hands, (-1, 1), (a, b_)):
                H_ = h.root.matrix_world
                p0 = H_ @ V3((0, -0.040, 0.075))
                tgt = dr.matrix_world @ V3((s * (0.200 + 0.150 * (1 - k)), -0.30, 0.10 + 0.10 * (1 - k)))
                st.matrix_world = tr(p0) @ (tgt - p0).to_track_quat("Z", "Y").to_matrix().to_4x4()
            self._keep(f"d{j}", [dr, *[q[0] for q in self.sticks]])
        drop(dr, *[q[0] for q in self.sticks])
        for p in g.parts():
            pass
        self.heads = heads(m)
        r = random.Random(11)
        COL = ((0.050, 0.075, 0.110), (0.130, 0.110, 0.060), (0.060, 0.085, 0.060), (0.165, 0.140, 0.105), (0.075, 0.070, 0.072), (0.060, 0.120, 0.125), (0.210, 0.150, 0.050), (0.105, 0.080, 0.110), (0.140, 0.150, 0.150))
        kinds = names or [q for q in HEADS if q != "bear"]
        self.f = []
        for i in range(many):
            k = kinds[(i * 5 + i // 8) % len(kinds)]
            b = put("cw_body", self.body["s0"], FAR, None, COL[(i * 4 + i // 9) % len(COL)])
            h = put("cw_head", self.heads[k], FAR)
            self.f.append(dict(b=b, h=h, k=k, s=r.uniform(0.93, 1.06), ph=r.random(), sway=r.uniform(-1, 1), hs=r.uniform(0.92, 1.05)))
        self.many = many
        g.hide()
        self.hide()

    @staticmethod
    def _walkarms(g, s, hands):
        """The legs of a walk, the arms somewhere else."""
        keep = g.pose

        def pose(M, hands_=None, **kw):
            kw.pop("hands", None)
            return keep(M, hands=hands, hint=(0.95, 0.35, -0.35), **kw)
        g.pose = pose
        try:
            g.walk(tr((0, 0, 0)), s, None, 0.0, 0.0, 0.0)
        finally:
            del g.pose

    def _keep(self, k, more=()):
        bpy.context.view_layer.update()
        g = self.g
        g.tail()
        self.body[k] = bake("cw_" + k, [o for o in g.parts()] + [o for q in more for o in fam(q)])
        self.neck[k] = g.head.matrix_world.copy()

    def drum(self, m):
        e = H.empty("cw_drum")
        R_, L_ = 0.335, 0.360
        c = (0, -0.50, 0.0)
        ax = lambda x, r, a: (c[0] + x, c[1] + C(a) * r, c[2] + S(a) * r)    # noqa: E731
        ring = lambda x, r, n=56: [ax(x, r, 2 * PI * i / n) for i in range(n)]    # noqa: E731
        D.loft("cw_dshell", [ring(-L_ / 2, R_), ring(L_ / 2, R_)], m["mdrum"], e, cap=False)
        for s in (-1, 1):
            D.loft("cw_dskin", [ring(s * L_ / 2, 0.002), ring(s * (L_ / 2 + 0.004), R_ * 0.55), ring(s * L_ / 2, R_ * 0.985)], m["mskinh"], e, cap=False)
            D.loft("cw_dhoop", [ring(s * (L_ / 2 - 0.022), R_ + 0.002), ring(s * (L_ / 2 - 0.022), R_ + 0.018), ring(s * (L_ / 2 + 0.018), R_ + 0.018), ring(s * (L_ / 2 + 0.018), R_ - 0.004)], m["mhoop"], e, cap=False)
        for i in range(12):
            a0, a1 = 2 * PI * i / 12, 2 * PI * (i + 0.5) / 12
            for x0, x1, a, b_ in ((-1, 1, a0, a1), (1, -1, a1, a0 + 2 * PI / 12)):
                D.tube("cw_dcord", [V3(ax(x0 * L_ * 0.45, R_ + 0.010, a)), V3(ax(x1 * L_ * 0.45, R_ + 0.010, b_))], 0.0040, m["mstring"], e)
        for s in (-1, 1):
            D.tube("cw_dstrap", [V3((s * 0.12, -0.170, 0.10)), V3((s * 0.135, -0.150, 0.28)), V3((s * 0.120, -0.060, 0.385)), V3((s * 0.10, 0.08, 0.370))], 0.013, m["mboot"], e)
        self.sticks = []
        for s in (-1, 1):
            q = H.empty("cw_stick")
            D.tube("cw_stickw", [V3((0, 0, -0.10)), V3((0, 0, 0.255))], 0.0085, m["mstick"], q)
            b = lathe("cw_ball", [(0.046 * S(PI * i / 12), 0.285 - 0.046 * C(PI * i / 12)) for i in range(13)], m["mfelt"], q, (0, 0, 0), 24, False)
            self.sticks.append((q, b))
        return e

    def hide(self):
        for q in self.f:
            q["b"].hide_render = q["h"].hide_render = True

    def one(self, i, M, body="s0", turn=0.0, nod=0.0, tilt=0.0, head=None, col=None, s=None):
        q = self.f[i]
        s = s or q["s"]
        A = M @ Matrix.Scale(s, 4)
        q["b"].data, q["b"].matrix_world, q["b"].hide_render = self.body[body], A, False
        if col:
            q["b"].color = (*col, 1)
        h = q["h"]
        h.data, h.hide_render = self.heads[head or q["k"]], False
        N = A @ self.neck[body]
        h.matrix_world = N @ rot(turn, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y") @ tr((0, -0.004, 0.115)) @ Matrix.Scale(q["hs"] / 1.10 * 0.98, 4)
        return h.matrix_world

    def walk(self, i, M, metres, drum=False, **kw):
        """Ahead is -Y of M."""
        q = self.f[i]
        ph = metres / (1.16 * q["s"]) + (0.0 if drum else q["ph"])
        j = int(ph * 16) % 16
        kw.setdefault("turn", 0.16 * S(2 * PI * ph / 3 + 5 * q["ph"]))
        kw.setdefault("tilt", 0.05 * S(2 * PI * ph))
        return self.one(i, M, ("d" if drum else "w") + str(j), **kw)

    def objs(self):
        return [o for q in self.f for o in (q["b"], q["h"])]


# ---------------------------------------------------------------- the two children, and him
def boots(p, m, key, high=0.300, worn=False):
    """Boots over the bottom of the trousers instead of trainers."""
    for i, (s, lg) in enumerate(zip((-1, 1), p.g.legs)):
        for o in list(fam(lg)):
            if o.name.startswith(("h_snk", "h_snksole")):
                bpy.data.objects.remove(o)
            elif o.name.startswith("h_jean") and o.type == "MESH":       # the trousers go down inside the boot
                q = o.matrix_local.copy()
                qi = q.inverted()
                for v in o.data.vertices:
                    c = q @ v.co
                    k = 1 - 0.55 * ease(-c.z, 0.70 - high - 0.01, 0.70 - high + 0.04)
                    v.co = qi @ V3((s * 0.082 + (c.x - s * 0.082) * k, 0.008 + (c.y - 0.008) * k, c.z))
        rows = []
        for z, w, d, y in ((0.0, 0.0, 0.0, -0.045), (0.0, 0.058, 0.140, -0.045), (0.030, 0.062, 0.146, -0.047), (0.060, 0.060, 0.136, -0.040), (0.095, 0.056, 0.098, -0.010), (0.130, 0.055, 0.076, 0.006), (0.200, 0.062, 0.076, 0.010), (high, 0.075, 0.086, 0.012), (high + 0.006, 0.079, 0.090, 0.012), (high + 0.018, 0.079, 0.090, 0.012), (high + 0.018, 0.070, 0.080, 0.012), (high - 0.060, 0.064, 0.074, 0.012)):
            rows.append([(s * 0.082 + C(a) * w * (1 + (0.05 * noise.noise((C(a) * 2, S(a) * 2, z * 20)) if worn else 0)), y + S(a) * d * (1 - 0.10 * max(0, S(a)) * (z < 0.09)), z + (0.010 * noise.noise((C(a) * 3, S(a) * 3, 5.0)) if worn and z > 0.2 else 0)) for a in [2 * PI * k / 36 for k in range(36)]])
        o = D.loft(p.nm + "_boot", rows, m[key], lg, cap=False)
        o.location.z = -0.70


def mitten(p, m, i, key):
    """A knitted mitten over the hand."""
    h, s = p.g.hands[i], (-1, 1)[i]
    for o in fam(h.root):
        if o.type != "EMPTY":
            o.hide_render = True
            o.hide_viewport = True
    s = h.s
    rows = []
    for z, w, d in ((-0.030, 0.036, 0.034), (0.0, 0.037, 0.034), (0.030, 0.036, 0.032), (0.045, 0.046, 0.034), (0.090, 0.054, 0.036), (0.135, 0.050, 0.033), (0.165, 0.036, 0.027), (0.180, 0.016, 0.014), (0.182, 0.001, 0.001)):
        rows.append([(C(a) * w * (1 + 0.012 * S(18 * a) * (z < 0.04)), -0.010 * (z > 0.02) + S(a) * d, z) for a in [2 * PI * k / 36 for k in range(36)]])
    o = D.loft(p.nm + "_mitt", rows, m[key], h.root, cap=False)
    ax = V3((s * 0.62, -0.12, 0.78)).normalized()
    u = ax.cross(V3((0, 1, 0))).normalized()
    v = ax.cross(u)
    c = V3((s * 0.022, -0.008, 0.050))
    t = D.loft(p.nm + "_mitt", [[c + ax * z + (u * C(a) + v * S(a)) * w for a in [2 * PI * k / 20 for k in range(20)]] for z, w in ((0.0, 0.022), (0.025, 0.024), (0.055, 0.023), (0.078, 0.015), (0.086, 0.002))], m[key], h.root)
    p.mitts = getattr(p, "mitts", []) + [o, t]


def shoulders(p, m, key):
    """Closes the gap between the body and the sleeves."""
    zs = p.g.zs
    for s in (-1, 1):
        q = lathe(p.nm + "_sho", [(0.066 * S(PI * i / 14), -0.066 * C(PI * i / 14)) for i in range(15)], m[key], p.g.root, (0, 0, 0), 28, False)
        q.location, q.scale = (s * 0.140, 0.004, zs - 0.046), (1.0, 0.98, 0.86)


def coat(p, m, key, low=0.42, wide=1.0, torn=False, buttons=None, name="_skirt"):
    """The coat goes on below the hips."""
    rows = []
    r = random.Random(4)
    for z, w, d in ((0.80, 0.182, 0.146), (0.74, 0.192, 0.158), (0.66, 0.205, 0.172), (0.56, 0.218, 0.186), (low, 0.232, 0.200)):
        rows.append([(C(a) * w * wide * (1 + 0.030 * S(7 * a) * (0.80 - z) / 0.38), S(a) * d * wide * (1 + 0.030 * S(7 * a + 1) * (0.80 - z) / 0.38), z - ((0.035 * (0.5 + 0.5 * S(23 * a + 2 * S(5 * a))) if torn else 0) if z == low else 0)) for a in [2 * PI * k / 92 for k in range(92)]])
    o = D.loft(p.nm + name, rows, m[key], p.g.root, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.010
    shoulders(p, m, key)
    if buttons:
        for z in (0.70, 0.86, 1.02, 1.16):
            q = lathe(p.nm + "_btn", [(0.0, 0.010), (0.014, 0.010), (0.018, 0.006), (0.018, 0.0)], m[buttons], p.g.root, (0, 0, 0), 20, False)
            q.matrix_local = tr((0.0, -(0.158 + 0.012 * (z < 0.8)), z)) @ rot(PI / 2, 4, "X")


class Hooded:
    """A small one with the hood up. ollie=True: my brother in a shiny red raincoat, a paper face on a string, one blue mitten and one green, yellow boots.
    Else: him. stand(x, y, turn, ...) like mere.Sam; face keywords go to the head. mask: True on the face, False off, "up" on his forehead."""

    def __init__(self, m, name, ollie, k=0.62):
        self.nm, self.k, self.m, self.ollie = name, k, m, ollie
        mm = dict(m, hood=m["olcoat" if ollie else "hired"], kid=m["juhand" if ollie else "hihand"], nail=m["junail" if ollie else "hinail"], jean=m["jujean" if ollie else "hiboot"], snk=m["olrim" if ollie else "hirim"], sole=m["mboot"], hair=m["curly"])
        keep, Q.blacken = Q.blacken, (lambda *a, **q: None)
        g = self.g = Q.Kid(mm, name, k, 1.0, True, 5 if ollie else 9)
        Q.blacken = keep
        g.look = lambda *a, **q: None
        hood = []
        for o in list(g.head.children_recursive):
            if o.type == "EMPTY":
                continue
            if o.name.startswith(("h_hoodshell", "h_hoodrim")):
                hood.append(o)
            elif not o.name.startswith("h_neck"):
                bpy.data.objects.remove(o)
        hc = g.hc
        for o in hood:                                          # a bigger hood for a bigger head
            o.matrix_local = tr(hc + V3((0, 0.012, 0.020))) @ Matrix.Diagonal((1.52, 1.34, 1.30, 1)) @ tr(-hc) @ o.matrix_local
        self.neck = H.empty(name + "_n", g.head, hc + V3((0, 0.004, -0.010)))
        if ollie:
            self.neck.scale = (1.36, 1.36, 1.32)
            self.h = VA.Head(name + "f", dict(m, sky=m["juskin"]), self.neck, "curly", "boy", "juiris", True)
            self.mask = his_face(m, name + "_m")
            boots(self, m, "olboot")
            coat(self, m, "olcoat", 0.44, buttons="olboot")
            mitten(self, m, 0, "olblue"), mitten(self, m, 1, "olgreen")
        else:
            self.neck.scale = (1.36, 1.36, 1.36)
            self.h = Rouge(name + "f", m, self.neck)
            self.mask = None
            boots(self, m, "hiboot", 0.330, True)
            coat(self, m, "hired", 0.40, 1.03, True)
            for o in hood:
                if o.name.startswith("h_hoodrim"):              # worn fur round the hood
                    o.data.bevel_depth = 0.011 if o.type == "CURVE" else 0
        for o in fam(g.root):
            if o.name.startswith(("h_cord", "h_pocket")):
                bpy.data.objects.remove(o)
        self.face = {}
        self.hide()

    def hide(self):
        self.g.hide()
        if self.mask:
            self.mask.matrix_world = FAR

    def stand(self, x, y, turn=0.0, z=0.0, nod=0.0, head=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None, lean=0.0, face=None, mask=True, M=None, sit=None):
        g = self.g
        g.head.scale = (1, 1, 1)
        A, g.A = g.A, g.A * self.k
        M = (M if M is not None else tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X")) @ Matrix.Scale(self.k, 4)
        g.pose(M, nod, head, tilt, hands, hint, step)
        g.A = A
        if sit is not None:
            for lg, s in zip(g.legs, (-1, 1)):
                lg.rotation_euler.x = -1.42 * sit
        for q in (*g.hands,):
            q.root.matrix_world = q.root.matrix_world @ Matrix.Scale(self.k, 4)
        for a in g.arms:
            for e in a:
                e.matrix_world = e.matrix_world @ Matrix.Scale(self.k, 4)
        self.h.set(**(face or dict(lids=0.95, smile=0.25)))
        bpy.context.view_layer.update()
        self.H = self.neck.matrix_world.copy()
        self.eye = self.H @ V3((0, -0.085, 0.010))
        if self.mask:
            self.mask.matrix_world = FAR if mask is False else self.H @ (tr((0, 0.004, 0.105)) @ rot(-0.95, 4, "X") @ Matrix.Scale(0.70, 4) if mask == "up" else tr((0, -0.020, 0.004)) @ Matrix.Scale(0.66, 4))
        return M

    def objs(self):
        g = self.g
        return [o for q in (g.root, g.head, self.neck, self.h.root, *([self.mask] if self.mask else []), *[h.root for h in g.hands], *[e for a in g.arms for e in a], *getattr(g, "legs", [])) for o in fam(q) if o.type != "EMPTY"]


class Rouge:
    """His face: brick red, wide, a hundred thousand lines from laughing, a round nose, brows and a short beard like old moss, amber eyes.
    Friendly, and that is the worst of it. set(yaw, nod, tilt, gaze (degrees), lids 1 open, jaw 0..1, smile) like ruban.Head."""

    def __init__(self, name, m, par):
        self.m = m
        self.root = H.empty(name, par)
        g = self.head = H.empty(name + "_g", self.root, (0, -0.010, -0.004))
        g.scale = (1.02, 1.02, 0.98)
        self.q, self.v, self.me = BI.load("goblin")
        for at, by, r in (((0.0, -0.105, -0.022), (0, -0.016, 0.002), 0.017), ((0.013, -0.100, -0.026), (0.006, -0.006, 0), 0.012), ((0.050, -0.070, -0.032), (0.006, -0.008, 0.006), 0.022)):
            self.v = SO.bump(self.v, at, by, r)
        self.me.materials.append(m["hiskin"])
        c = self.q["c"].astype(float)
        self.me.color_attributes.new("map", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).ravel())
        put(name + "_face", self.me, None, g)
        r = np.random.default_rng(6)
        self.jaw = H.empty(name + "_jaw", g, (0, 0, -0.02))
        L, W_ = [], []
        for i in range(900):                                    # a short beard round the chin
            a = r.normal() * 0.50
            if abs(a) > 1.15:
                continue
            p0 = np.array((0.052 * S(a), -0.088 + 0.030 * a * a * 0.6 + 0.004 * r.random(), -0.090 + 0.020 * a * a + 0.012 * r.random()))
            ln = r.uniform(0.018, 0.036)
            d = np.array((0.35 * S(a) + 0.12 * r.normal(), -0.42 + 0.10 * r.normal(), -0.85))
            L.append([tuple(p0 + d * ln * k / 6 + np.array((0, 0.10 * ln * (k / 6) ** 2, 0))) for k in range(7)]), W_.append(r.uniform(0.0005, 0.0009))
        self.beard = RU.strands(name + "_beard", L, W_, m["hibeard"], self.jaw)
        L, W_ = [], []
        for s in (-1, 1):                                       # brows
            for i in range(420):
                u = r.random()
                p0 = np.array((s * (0.014 + 0.052 * u), -0.093 + 0.030 * u * u - 0.003, 0.034 + 0.010 * S(PI * u) - 0.004 * u + 0.004 * r.normal()))
                d = np.array((s * (0.75 + 0.25 * r.normal()), -0.40, 0.35 + 0.30 * r.normal() - 0.7 * u))
                ln = r.uniform(0.012, 0.022)
                L.append([tuple(p0 + d * ln * k / 6 + np.array((0, 0, -0.35 * ln * (k / 6) ** 2))) for k in range(7)]), W_.append(r.uniform(0.0005, 0.0009))
        self.brow = RU.strands(name + "_brow", L, W_, m["hibeard"], g)
        lip = lambda x: -0.0540 + 9.5 * x * x    # noqa: E731
        self.teeth = []
        for i in range(8):                                      # square teeth with gaps, like the painted ones
            x = (i - 3.5) / 3.5 * 0.0330
            y0 = -0.0850 + 9.0 * x * x
            q = bx(name + "_tooth", (0, 0, 0), (0.0068, 0.0030, 0.0105), m["ivory"], g, 0.0012)
            q.matrix_local = tr((x, y0, lip(x) + 0.0015)) @ rot(-14 * x, 4, "Z")
            self.teeth.append(q)
        self.eyes = []
        for s in (-1, 1):
            e = H.empty(name + "_eye", g, (s * 0.0370, -0.0700, 0.0100))
            q = lathe(name + "_eyew", [(0.0184 * S(PI * i / 20), -0.0184 * C(PI * i / 20)) for i in range(21)], m["hieye"], e, (0, 0, 0), 30, False)
            q.rotation_euler.x = PI / 2                         # the axis of the eye looks at us
            self.eyes.append(e)
        self.hair = []
        self.set()

    def set(self, yaw=0.0, nod=0.0, tilt=0.0, gaze=(0, 0), lids=1.0, jaw=0.0, smile=0.0):
        P, q = self.v.copy(), self.q
        a = math.radians(22) * jaw
        an = a * q["j"].astype(float)
        y, z = P[:, 1].copy(), P[:, 2] + 0.02
        P[:, 1], P[:, 2] = y * np.cos(an) - z * np.sin(an), -0.02 + y * np.sin(an) + z * np.cos(an)
        P += smile * q["sm"].astype(float)
        k = q["l"].astype(float) * ((1 - lids) * math.radians(40))
        y, z = P[:, 1] + 0.0700, P[:, 2] - 0.0100
        P[:, 1], P[:, 2] = -0.0700 + y * np.cos(k) - z * np.sin(k), 0.0100 + y * np.sin(k) + z * np.cos(k)
        self.me.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.me.update()
        self.jaw.rotation_euler.x = a
        for e in self.eyes:
            e.rotation_euler = (math.radians(gaze[1]), 0, math.radians(gaze[0]))
        self.root.matrix_basis = rot(yaw, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y")


def amber(name):
    """An eye seen along its axis (z of the object): dark in the middle, amber, a dark rim, old ivory."""
    m = D.mat(name, (0.5, 0.4, 0.3), 0.10)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links):
        nt.links.remove(l)
    c, x, d, r = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeValToRGB")
    d.operation = "DIVIDE"
    d.inputs[1].default_value = 0.0184
    nt.links.new(c.outputs["Object"], x.inputs[0]), nt.links.new(x.outputs["Z"], d.inputs[0]), nt.links.new(d.outputs[0], r.inputs["Fac"]), nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.300, 0.215, 0.130, 1)
    e[1].position, e[1].color = 1.0, (0.003, 0.002, 0.002, 1)
    for p, col in ((0.70, (0.460, 0.375, 0.250)), (0.775, (0.060, 0.022, 0.006)), (0.80, (0.380, 0.170, 0.022)), (0.90, (0.560, 0.300, 0.045)), (0.945, (0.300, 0.110, 0.012)), (0.955, (0.003, 0.002, 0.002))):
        q = e.new(p)
        q.color = (*col, 1)
    b.inputs["Specular IOR Level"].default_value = 0.7
    return m


def curls(p, m, at, r, many, seed, name):
    """A puff of tight curls."""
    q = np.random.default_rng(seed)
    L, W_ = [], []
    for _ in range(many):
        d = q.normal(size=3)
        d /= np.linalg.norm(d)
        u = np.cross(d, (0.3, 0.2, 0.9))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        ph, q0, tall, sg = q.uniform(0, 2 * PI), q.uniform(0.006, 0.011), q.uniform(0.004, 0.014), q.choice((-1, 1))
        c = np.array(at) + d * r * 0.94
        L.append([tuple(c + u * q0 * C(ph + sg * 0.95 * k) + v * q0 * S(ph + sg * 0.95 * k) + d * tall * k / 8) for k in range(9)]), W_.append(q.uniform(0.0006, 0.0011))
    keep = RU.SKULL
    RU.SKULL = np.array(at)
    try:
        p.hair.append(RU.strands(name, L, W_, m, p.head))
    finally:
        RU.SKULL = keep
    o = lathe(name + "_core", [(r * 0.95 * S(PI * i / 14), -r * 0.95 * C(PI * i / 14)) for i in range(15)], m, p.head, (0, 0, 0), 28, False)
    o.location = at


def june(m, k=0.84):
    """Thirteen: a teal coat, a mustard scarf, two puffs of curls, and an owl."""
    real = HA.KidHead

    def head(nm, mm, par, *_):
        HA.KidHead = real
        return VA.Head(nm, dict(mm, sky=m["juskin"]), par, "curly", "boy", "juiris", True)
    cls = VA.Head
    HA.KidHead = head
    try:
        p = ME.Sam(dict(m, hood2=m["jucoat"], bskin=m["juhand"], q_nail=m["junail"], q_snk=m["mboot"], q_sole=m["mboot"], q_jean=m["jujean"]), "june", k)
    finally:
        HA.KidHead = real
    p.nm = "june"
    for o in fam(p.g.root):
        if o.name.startswith(("h_string", "h_cord", "h_knot", "h_pocket")):
            bpy.data.objects.remove(o)
    bpy.data.objects.remove(p.hd)
    p.hd = put("june_hoodd", bpy.data.meshes.new("none"), None, p.g.root)
    p.n = p.j = 0
    for s in (-1, 1):
        curls(p.h, m["curly"], (s * 0.078, 0.046, 0.090), 0.046, 1500, 5 + s, "june_puff")
    boots(p, m, "mboot", 0.240)
    coat(p, m, "jucoat", 0.36, 1.0, buttons="mbrass")
    zs = p.g.zs
    sc = lathe("june_scarf", [(0.066, -0.045), (0.112, -0.042), (0.134, -0.008), (0.128, 0.030), (0.106, 0.060), (0.078, 0.064), (0.066, 0.040)], m["juknit"], p.g.root, (0, 0.002, zs + 0.004), 60, False)
    sc.scale = (1.08, 1.0, 1.0)
    end = [[(-0.060 + 0.044 * x + 0.012 * S(3 * v), -0.146 - 0.034 * S(PI * min(1, v * 1.2)) + 0.004 * S(9 * x), zs + 0.004 - 0.340 * v) for x in np.linspace(-1, 1, 9)] for v in np.linspace(0, 1, 16)]
    D.loft("june_scarfe", end, m["juknit"], p.g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.012
    p.owl = owl(m, "june_owl")
    p.string = None
    stand = p.stand

    def go(*a, mask=False, **kw):
        """mask: True on her face, False away, a matrix, or 0..1 = how far she has pushed it up."""
        M = _sam_stand(p, *a, **kw)
        N = p.h.root.matrix_world
        p.eye = N @ V3((0, -0.085, 0.010))
        q = float(mask) if isinstance(mask, (int, float)) and not isinstance(mask, bool) else None
        if mask is False:
            p.owl.matrix_world = FAR
        elif mask is True or q is not None:
            u = q or 0.0
            p.owl.matrix_world = N @ tr((0, -0.018 + 0.040 * u, 0.012 + 0.085 * u)) @ rot(-0.98 * u, 4, "X") @ Matrix.Scale(0.70, 4)
        else:
            p.owl.matrix_world = mask
        return M
    p.stand = go
    p.objs = lambda: [o for q in (p.g.root, p.g.head, p.neck, p.h.root, p.owl, *[h.root for h in p.g.hands], *[e for a in p.g.arms for e in a], *getattr(p.g, "legs", [])) for o in fam(q) if o.type != "EMPTY"]
    hide = p.hide

    def gone():
        p.g.hide()
        p.owl.matrix_world = FAR
    p.hide = gone
    p.hide()
    return p


def _sam_stand(p, x=0, y=0, turn=0.0, z=0.0, nod=0.0, head=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None, lean=0.0, face=None):
    g = p.g
    g.head.scale = (1, 1, 1)
    A, g.A = g.A, g.A * p.k
    M = tr((x, y, z)) @ rot(turn, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(p.k, 4)
    g.pose(M, nod, head, tilt, hands, hint, step)
    g.A = A
    for q in (*g.hands,):
        q.root.matrix_world = q.root.matrix_world @ Matrix.Scale(p.k, 4)
    for a in g.arms:
        for e in a:
            e.matrix_world = e.matrix_world @ Matrix.Scale(p.k, 4)
    p.h.set(**(face or dict(lids=0.95, smile=0.25)))
    bpy.context.view_layer.update()
    return M


# ---------------------------------------------------------------- the street
def warmglass(name, col=(1.0, 0.66, 0.30), e=1.0):
    """A window or a globe that can be lit: returns (material, principled node)."""
    mt, b = V.emit(name, col, e)
    b.inputs["Base Color"].default_value = (0.10, 0.09, 0.07, 1)
    b.inputs["Roughness"].default_value = 0.10
    return mt, b


def rowhouse(par, m, M, w=5.6, floors=3, seed=1, base=1.05, deep=7.0, door=None, lit=()):
    """A narrow brick house, front in the plane y = 0 of M facing -Y, x from -w/2 to w/2: real window holes, stone lintels, a cornice, a stoop with iron rails."""
    r = random.Random(seed)
    e = H.empty("rw", par)
    e.matrix_world = M
    br = m["mbr%d" % (seed % 3)]
    st, fr = m["mstone" if seed % 2 else "mstone2"], m["mframe"]
    fh, ww, wh = 3.05, 0.98, 1.72
    top = base + floors * fh + 0.35
    dx = -w / 2 + 0.95 if r.random() < 0.5 else w / 2 - 0.95      # the door
    nx = 3
    xs = [-w / 2 + w * (i + 0.5) / nx for i in range(nx)]
    B_, S_, F_, G_, L_, K_ = [], [], [], [], [], []
    di = int(np.argmin([abs(x - dx) for x in xs]))
    y0, th = 0.0, 0.30
    B_.append((tr((0, 0.06 + th / 2 - 0.10, base / 2 - 0.05)), (w, th, base + 0.10)))
    S_.append((tr((0, -0.045, base - 0.03)), (w, 0.12, 0.13)))
    for f in range(floors):
        z0 = base + f * fh
        sill = z0 + (0.62 if f else 0.55)
        for i, x in enumerate(xs):
            isd = f == 0 and i == di
            bot, hi, hw = (z0, 2.35, 1.02) if isd else (sill, wh, ww)
            if bot > z0:
                B_.append((tr((x, th / 2, (z0 + bot) / 2)), (hw, th, bot - z0)))
            B_.append((tr((x, th / 2, (bot + hi + z0 + fh) / 2)), (hw, th, z0 + fh - bot - hi)))
            S_.append((tr((x, -0.020, bot + hi + 0.10)), (hw + 0.26, 0.10, 0.20)))
            if isd:
                D_ = m["mdoor%d" % (door if door is not None else r.randrange(3))]
                bx("rw_door", (x, 0.17, bot + 1.05), (0.90, 0.055, 2.10), D_, e, 0.006)
                for a in (-1, 1):
                    for zz, hh in ((0.48, 0.62), (1.45, 0.92)):
                        bx("rw_dpan", (x + a * 0.21, 0.139, bot + zz), (0.29, 0.016, hh), D_, e, 0.006)
                lathe("rw_knob", [(0.0, 0.055), (0.026, 0.045), (0.030, 0.030), (0.014, 0.016), (0.014, 0.0)], m["mbrass"], e, (0, 0, 0), 18, False).matrix_local = tr((x + 0.36, 0.142, bot + 0.98)) @ rot(PI / 2, 4, "X")
                F_ += [(tr((x + a * 0.480, 0.15, bot + 1.16)), (0.07, 0.10, 2.32)) for a in (-1, 1)] + [(tr((x, 0.15, bot + 2.14)), (0.94, 0.08, 0.06))]
                G_.append((tr((x, 0.17, bot + 2.25)), (0.90, 0.01, 0.18)))
                continue
            S_.append((tr((x, -0.050, bot - 0.045)), (hw + 0.22, 0.20, 0.09)))
            k = f"{f}{i}"
            (L_ if k in lit else G_).append((tr((x, 0.19, bot + hi / 2)), (hw, 0.008, hi)))
            F_ += [(tr((x + a * (hw / 2 - 0.035), 0.165, bot + hi / 2)), (0.07, 0.07, hi)) for a in (-1, 1)]
            F_ += [(tr((x, 0.165, bot + q)), (hw, 0.07 if q != hi / 2 else 0.085, 0.07)) for q in (0.035, hi / 2, hi - 0.035)]
            h_ = r.choice((0.18, 0.30, 0.45, 0.0, 0.0))
            if h_ and k not in lit:                             # a blind half down
                K_.append((tr((x, 0.182, bot + hi - h_ * hi / 2)), (hw - 0.12, 0.004, h_ * hi)))
        for i in range(nx + 1):                                 # the piers
            a = -w / 2 if i == 0 else xs[i - 1] + (0.51 if f == 0 and i - 1 == di else ww / 2)
            b_ = w / 2 if i == nx else xs[i] - (0.51 if f == 0 and i == di else ww / 2)
            B_.append((tr(((a + b_) / 2, th / 2, z0 + fh / 2)), (b_ - a, th, fh)))
    zt = base + floors * fh
    B_.append((tr((0, th / 2, zt + 0.30)), (w, th, 0.60)))
    B_ += [(tr((a * (w / 2 - 0.11), deep / 2 + 0.15, (zt + 0.5) / 2)), (0.20, deep - 0.3, zt + 0.5)) for a in (-1, 1)] + [(tr((0, deep, (zt + 0.5) / 2)), (w, 0.2, zt + 0.5))]
    C_ = [(tr((0, -0.10, zt + 0.42)), (w - 0.02, 0.26, 0.12)), (tr((0, -0.17, zt + 0.55)), (w + 0.02, 0.42, 0.14)), (tr((0, -0.20, zt + 0.645)), (w + 0.04, 0.50, 0.05))]
    n = int(w / 0.42)
    C_ += [(tr((-w / 2 + (i + 0.5) * w / n, -0.10, zt + 0.24)), (0.12, 0.22, 0.26)) for i in range(n)]
    BZ.boxes("rw_brick", B_, br, e), BZ.boxes("rw_stone", S_, st, e), BZ.boxes("rw_frame", F_, fr, e), BZ.boxes("rw_glass", G_, m["mglass"], e), BZ.boxes("rw_corn", C_, m["mcorn"], e)
    if K_:
        BZ.boxes("rw_blind", K_, m["mpaper"], e)
    if L_:
        BZ.boxes("rw_lit", L_, m["mwin"], e)
    BZ.boxes("rw_roof", [(tr((0, deep / 2, zt + 0.42)), (w - 0.1, deep, 0.10))], m["masph"], e)
    # the stoop
    ns = 6
    x = xs[di]
    T_ = [(tr((x, -0.24 * (ns - i) / 1.0 / 1.0 + 0.02, base * (i + 1) / ns / 2)), (1.36, 0.26, base * (i + 1) / ns)) for i in range(ns)]
    T_ += [(tr((x, -0.10, base / 2)), (1.36, 0.30, base))]
    BZ.boxes("rw_stoop", T_, st, e)
    for a in (-1, 1):
        q = [V3((x + a * 0.62, -1.42, 0.98)), V3((x + a * 0.62, -0.16, base + 0.92))]
        D.tube("rw_rail", q, 0.020, m["miron"], e)
        for i in range(8):
            k = i / 7
            y = -1.42 + 1.26 * k
            zf = base * max(1, min(ns, math.floor((y + 1.44) / 0.24) + 1)) / ns
            D.tube("rw_bar", [V3((x + a * 0.62, y, zf - 0.01)), V3((x + a * 0.62, y, 0.98 + (base - 0.06) * k))], 0.0095 if i % 7 else 0.018, m["miron"], e)
    e["door"] = x
    return e


def streetlight(par, m, at, side, glow, arm=1.45, h=4.55):
    """A post with a long arm that bends over the road; the globe hangs at its end. side: +1 the arm goes to +x."""
    e = H.empty("sl", par, at)
    lathe("sl_foot", [(0.0, 0.0), (0.17, 0.0), (0.17, 0.10), (0.13, 0.16), (0.12, 0.62), (0.085, 0.70), (0.070, 0.78), (0.0, 0.78)], m["miron"], e, (0, 0, 0), 24)
    D.tube("sl_post", [V3((0, 0, 0.7)), V3((0, 0, 2.6)), V3((0, 0, h - 0.10))], 0.058, m["miron"], e)
    q = D.bez([V3((0, 0, h - 0.35)), V3((0, 0, h + 0.02)), V3((side * 0.22, 0, h + 0.10)), V3((side * 0.50, 0, h + 0.10))], 18)
    D.tube("sl_arm", list(q), 0.044, m["miron"], e), D.tube("sl_arm", [V3((side * 0.48, 0, h + 0.10)), V3((side * arm, 0, h + 0.10))], 0.044, m["miron"], e)
    D.tube("sl_br", list(D.bez([V3((0, 0, h - 0.75)), V3((side * 0.15, 0, h - 0.25)), V3((side * 0.45, 0, h - 0.10)), V3((side * 0.70, 0, h + 0.08))], 16)), 0.020, m["miron"], e)
    lathe("sl_cap", [(0.0, 0.10), (0.050, 0.09), (0.060, 0.0), (0.150, -0.06), (0.190, -0.13), (0.180, -0.135), (0.0, -0.10)], m["miron"], e, (side * arm, 0, h), 28)
    lathe("sl_globe", [(0.150 * S(PI * i / 16), -0.225 - 0.150 * C(PI * i / 16)) for i in range(17)], glow, e, (side * arm, 0, h), 28, False)
    return e


def bunting(par, m, a, b_, seed, sag=0.55, n=17):
    r = random.Random(seed)
    P = [V3(a).lerp(V3(b_), i / 40) + V3((0, 0, -sag * 4 * (i / 40) * (1 - i / 40))) for i in range(41)]
    D.tube("bt_line", P, 0.006, m["mstring"], par)
    vs, fs, ms = [], [], []
    keys = ["mb0", "mb1", "mb2", "mb3"]
    for i in range(n):
        u = (i + 0.5) / n
        p = V3(a).lerp(V3(b_), u) + V3((0, 0, -sag * 4 * u * (1 - u)))
        d = (V3(b_) - V3(a)).normalized()
        sw = 0.05 * r.uniform(-1, 1)
        c = len(vs)
        vs += [tuple(p - d * 0.13), tuple(p + d * 0.13), tuple(p + V3((d.y * sw * 3, 0.06 + sw, -0.34)))]
        fs.append((c, c + 1, c + 2)), ms.append((i + seed) % 4)
    me = bpy.data.meshes.new("bt_flags")
    me.from_pydata(vs, [], fs)
    for k in keys:
        me.materials.append(m[k])
    me.polygons.foreach_set("material_index", ms)
    me.update()
    o = put("bt_flags", me, None, par)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.004


def city_mats(m):
    n = D.mat
    m["mwin"], wb = warmglass("mc_win", (1.0, 0.62, 0.26), 0.0)
    m["mglobe"], gb = warmglass("mc_globe", (1.0, 0.72, 0.38), 0.0)
    gb.inputs["Base Color"].default_value = (0.55, 0.52, 0.45, 1)
    m["_win"], m["_globe"], m["_gl"] = wb, gb, []
    for i in range(len(LAMPS)):
        m["mglobe%d" % i], q = warmglass("mc_globe%d" % i, (1.0, 0.72, 0.38), 0.0)
        q.inputs["Base Color"].default_value = (0.55, 0.52, 0.45, 1)
        m["_gl"].append(q)
    m.update(mb0=n("mc_b0", (0.480, 0.440, 0.330), 0.85, (0.42, 0.38, 0.28), 14), mb1=n("mc_b1", (0.050, 0.165, 0.175), 0.85, (0.042, 0.14, 0.15), 14), mb2=n("mc_b2", (0.480, 0.300, 0.050), 0.85, (0.42, 0.26, 0.042), 14), mb3=n("mc_b3", (0.060, 0.080, 0.140), 0.85, (0.05, 0.068, 0.12), 14),
             mgrass=n("mc_grass", (0.170, 0.155, 0.070), 0.95, (0.100, 0.100, 0.045), 1.6, 0.6), mblade=n("mc_blade", (0.215, 0.190, 0.085), 0.9, (0.130, 0.130, 0.052), 8), mriver=Q.gloss(n("mc_river", (0.050, 0.075, 0.085), 0.12, (0.035, 0.055, 0.062), 3, 0.15), 0.10, 0.5), mhaze=n("mc_haze", (0.250, 0.250, 0.245), 0.95, (0.215, 0.216, 0.212), 0.4), micek=BI_ice("mc_ice"),
             mwallp=n("mc_wallp", (0.165, 0.215, 0.180), 0.9, (0.150, 0.198, 0.165), 9, 0.10), mwain=n("mc_wain", (0.380, 0.350, 0.280), 0.6, (0.335, 0.308, 0.245), 12, 0.15), mfloor=U._wood("mc_floor", (0.165, 0.092, 0.042), (0.105, 0.056, 0.026), "x", 5.0, 0.2), mceil=n("mc_ceil", (0.44, 0.42, 0.37), 0.95), mcurt=n("mc_curt", (0.400, 0.330, 0.190), 0.95, (0.340, 0.280, 0.160), 120, 0.3),
             mtable=U._wood("mc_table", (0.120, 0.064, 0.030), (0.075, 0.040, 0.020), "x", 7.0, 0.2), mrug=n("mc_rug", (0.060, 0.120, 0.135), 0.98, (0.045, 0.095, 0.108), 90, 0.7), mshade=n("mc_shade", (0.60, 0.52, 0.36), 0.8))
    return m


def BI_ice(name):
    """Clear ice: seen through in the middle, bright at the edges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N = lambda q: nt.nodes.new("ShaderNode" + q)    # noqa: E731
    out = nt.nodes["Material Output"]
    b, t, x, lw = nt.nodes["Principled BSDF"], N("BsdfTransparent"), N("MixShader"), N("LayerWeight")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = (0.62, 0.76, 0.84, 1), 0.06, 0.9
    lw.inputs["Blend"].default_value = 0.42
    q = N("MapRange")
    q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = 0.22, 0.95
    nt.links.new(lw.outputs["Facing"], q.inputs["Value"]), nt.links.new(q.outputs["Result"], x.inputs[0]), nt.links.new(t.outputs[0], x.inputs[1]), nt.links.new(b.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], out.inputs["Surface"])
    return m


LAMPS = ((-3.62, 1.2, 1), (3.62, 9.0, -1), (-3.62, 17.0, 1), (3.62, 25.0, -1), (-3.62, 33.0, 1))


class Street:
    """The road runs along y. set(on, flags, lamps 0..1 (or one value for each), windows, ice 0..1)."""
    H = 5.55

    def __init__(self, m, rng):
        self.m = m
        r = self.root = H.empty("st")
        bx("st_road", (0, 20, -0.17), (6.7, 80, 0.10), m["masph"], r, 0.0)
        for s in (-1, 1):
            bx("st_walk", (s * 4.55, 20, -0.05), (2.2, 80, 0.10), m["mwalk"], r, 0.0), bx("st_kerb", (s * 3.40, 20, -0.052), (0.16, 80, 0.12), m["mkerb"], r, 0.012)
        fl = (3, 3, 4, 3, 2, 3, 4, 3, 3, 3)
        self.houses = []
        for s in (-1, 1):
            for i in range(10):
                y = -9.0 + 5.62 * i + (2.1 if s > 0 else 0)
                lit = [f"{rng.randrange(4)}{rng.randrange(3)}" for _ in range(2)]
                self.houses.append(rowhouse(r, m, tr((s * self.H, y, 0)) @ rot(s * -PI / 2, 4, "Z"), 5.62, fl[(i * (1 if s < 0 else 3) + (s > 0)) % 10], i * 2 + (s > 0) + 1, lit=lit))
        # the far end: a block across, then taller ones in the haze
        for i in range(4):
            rowhouse(r, m, tr((-8.4 + 5.62 * i, 54.0, 0)), 5.62, (3, 4, 3, 3)[i], 30 + i, lit=("11",))
        BZ.boxes("st_far", [(tr((x, 90, h / 2)), (w, 12, h)) for x, w, h in ((-14, 11, 27), (-3.5, 8, 38), (6.5, 9, 24), (17, 11, 33))], m["mhaze"], r)
        self.lamps = [streetlight(r, m, (x, y, 0), s, m["mglobe%d" % i]) for i, (x, y, s) in enumerate(LAMPS)]
        for i in range(8):
            z = 5.7 + 0.3 * (i % 2)
            bunting(r, m, (-self.H + 0.02, 0.5 + 5.6 * i, z), (self.H - 0.02, 1.6 + 5.6 * i, z + 0.2), i)
        self.flags = [o for o in r.children if o.name.startswith("bt_")]
        self.snow = []
        for i in range(26):                                     # what is left of the winter
            s = rng.choice((-1, 1))
            y = rng.uniform(-6, 46)
            q = CN.heap("st_heap", m["msnow"], r, (s * rng.uniform(3.22, 3.34), y, -0.13), (rng.uniform(0.18, 0.30), rng.uniform(0.35, 1.0), rng.uniform(0.05, 0.12)), i)
            self.snow.append(q)
        self.ice = H.empty("st_ice", r)
        x, y, s = LAMPS[0]
        rr = random.Random(5)
        for i in range(44):
            k = i / 43
            L = rr.uniform(0.10, 0.42) * (1.0 if k > 0.28 else 0.6)
            px = x + s * (0.10 + 1.34 * k)
            pz = 4.55 + (0.055 if k > 0.28 else -0.10 + 0.5 * k)
            q = lathe("st_icic", [(0.0006, -L), (0.0060, -L * 0.6), (0.0105, -L * 0.2), (0.0150, 0.0)], m["micek"], self.ice, (0, 0, 0), 10, False)
            q.location = (px, y + rr.uniform(-0.02, 0.02), pz)
        for z in np.linspace(0.8, 4.2, 9):                      # and a skin of it round the post
            pass
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.fix = {id(o) for o in self.flags} | {id(o) for o in fam(self.ice)}

    def set(self, on=True, flags=True, lamps=0.0, win=0.0, ice=0.0, up=0.12):
        """up: the road lies 0.12 below the pavement; at 0.12 whoever walks on it stands at z = 0."""
        show(self.obs, on)
        self.root.location.z = up
        if not on:
            return
        show(self.flags, flags)
        show(fam(self.ice), ice > 0.01)
        for q in self.ice.children:
            q.scale = (0.5 + 0.5 * ice, 0.5 + 0.5 * ice, max(0.02, ice))
        for i, q in enumerate(self.m["_gl"]):
            q.inputs["Emission Strength"].default_value = lamps[i] if isinstance(lamps, (tuple, list)) else lamps
        self.m["_win"].inputs["Emission Strength"].default_value = win


class Before:
    """A field by a river, and one stone in it. set(on, k): k 0 = nothing but grass, 1 = the city has grown round the stone. He sits at .seat."""

    def __init__(self, m, rng):
        r = self.root = H.empty("bf")
        X = GX
        V.grid("bf_ground", 90, 70, lambda u, v: (X - 45 + 90 * u, -14 + 90 * v, -0.03 + 0.10 * ME.V.nz(u * 22, v * 24, 1.0, 3) * np.clip((v - 0.1) * 6, 0, 1)), m["mgrass"]).parent = r
        self.river = Q.plane("bf_river", X - 70, X + 70, 40, 62, 0.10, m["mriver"], 2, 2, r, True) if False else bx("bf_river", (X, 50, 0.06), (140, 20, 0.02), m["mriver"], r, 0.0)
        me = D.tuft(random.Random(3), m["mblade"], 26, 0.34, 0.5)
        sp = []
        for _ in range(2600):
            x, y = rng.uniform(-11, 11), rng.uniform(-5.0, 30) ** 1.0
            if math.hypot(x, y) > 0.7 and not (y < -1.5 and abs(x) < 1.3):
                sp.append((X + x, y, -0.02, rng.uniform(0.5, 1.4), rng.uniform(0, 6.3)))
        self.grass = W.scatter("bf_tufts", me, sp)
        self.stone = put("bf_stone", D.rock_mesh(random.Random(12), m["mstone2"], 0.7), tr((X, 0, 0.14)) @ Matrix.Diagonal((0.50, 0.42, 0.40, 1)), r)
        self.trees = []
        for i, (x, y, h) in enumerate(((-6.5, 9, 5.5), (5.2, 12, 6.5), (-2.4, 21, 7), (9.5, 19, 7), (-11, 17, 6.5), (2.6, 30, 8))):
            q = put("bf_tree", bare_tree(m, h, 3 + i), tr((X + x, y, -0.1)), r)
            self.trees.append(q)
        # the city that comes up
        self.up = []
        for i in range(5):
            e = H.empty("bf_up", None)
            rowhouse(e, m, tr((X - 11.24 + 5.62 * i, 8.0, 0)), 5.62, (3, 4, 3, 2, 3)[i], 41 + i, lit=())
            self.up.append((e, (0.42, 0.16, 0.0, 0.26, 0.5)[i]))
        for i in range(4):
            e = H.empty("bf_up", None)
            BZ.boxes("bf_far", [(tr((X - 15 + 10 * i, 26 + 3 * (i % 2), 8 + 2.5 * (i % 3))), (8, 6, 16 + 5 * (i % 3)))], m["mhaze"], e)
            self.up.append((e, 0.55 + 0.08 * i))
        self.pave = H.empty("bf_pave", None)
        bx("bf_road", (X, 3.9, 0.02), (60, 4.4, 0.06), m["masph"], self.pave, 0.0), bx("bf_walk", (X, 7.05, 0.06), (60, 1.9, 0.12), m["mwalk"], self.pave, 0.0), bx("bf_walk", (X, -1.6, 0.06), (60, 6.6, 0.12), m["mwalk"], self.pave, 0.0), bx("bf_kerb", (X, 1.72, 0.055), (60, 0.16, 0.135), m["mkerb"], self.pave, 0.01)
        self.lamp = H.empty("bf_up", None)
        streetlight(self.lamp, m, (X + 1.75, 1.35, 0.12), -1, m["mglobe"], 1.0, 3.9)
        self.up.append((self.lamp, 0.62))
        self.obs = [o for q in (r, self.pave, *[e for e, _ in self.up]) for o in fam(q) if o.type != "EMPTY"]
        self.seat = V3((X, -0.02, 0.50))

    def set(self, on=True, k=0.0):
        show(self.obs, on), show([self.grass, *[o for o in bpy.data.objects if o.name.startswith("bf_tufts")]], on)
        if not on:
            return
        for e, d in self.up:
            u = min(1.0, max(0.0, (k - d * 0.72) / 0.28))
            g = 0.0 if u <= 0 else 1 - (1 - u) ** 3 * math.cos(u * 7.0)       # up, a little too far, and back
            e.scale = (1, 1, max(0.0001, g))
            for o in fam(e):
                if o.type != "EMPTY":
                    o.hide_render = u <= 0
        p = ease(k, 0.02, 0.34)
        self.pave.location = (0, 0, -0.16 * (1 - p))
        for o in fam(self.pave):
            if o.type != "EMPTY":
                o.hide_render = p <= 0.0
        self.grass.scale = (1, 1, max(0.001, 1 - ease(k, 0.0, 0.22)))
        self.grass.location.z = -0.30 * ease(k, 0.0, 0.22)
        for i, q in enumerate(self.trees):
            q.scale = (1, 1, max(0.0001, 1 - ease(k, 0.04 * i, 0.04 * i + 0.16)))


def bare_tree(m, h, seed):
    """A tree before the leaves, as one mesh."""
    r = random.Random(seed)
    vs, fs = [], []

    def limb(p, d, L, w, lvl):
        n, sd = 6, 7
        base = len(vs)
        q = V3(p)
        rows = []
        for i in range(n + 1):
            k = i / n
            rad = w * (1 - 0.55 * k)
            a = d.orthogonal().normalized()
            b_ = d.cross(a)
            rows.append((q.copy(), d.copy()))
            vs.extend(tuple(q + (a * C(2 * PI * j / sd) + b_ * S(2 * PI * j / sd)) * rad) for j in range(sd))
            d = (d + V3((r.gauss(0, 0.10), r.gauss(0, 0.10), 0.05 + r.gauss(0, 0.05)))).normalized()
            q = q + d * L / n
        for i in range(n):
            for j in range(sd):
                fs.append((base + i * sd + j, base + i * sd + (j + 1) % sd, base + (i + 1) * sd + (j + 1) % sd, base + (i + 1) * sd + j))
        if lvl < 4:
            for c in range(3 if lvl else 5):
                i = r.randint(2 if lvl else 3, n)
                p2, d2 = rows[i]
                az = r.uniform(0, 2 * PI)
                o = (d2 * 0.72 + V3((C(az), S(az), 0.25)) * 0.75).normalized()
                limb(p2, o, L * r.uniform(0.52, 0.72), w * (1 - 0.55 * i / n) * 0.62, lvl + 1)
    limb((0, 0, 0), V3((0, 0, 1)), h * 0.55, h * 0.022, 0)
    me = bpy.data.meshes.new("bare_tree")
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    me.materials.append(m["mbark"])
    me.update()
    return me


class Home:
    """The front room, one floor up from nothing: the door with its bolt on the left, a tall window on the right, and the street behind it. bolt 0..1 (1 = locked)."""
    WX, WW, Z0, Z1, Y = 0.62, 1.30, 0.80, 2.30, 1.90
    DX = -1.22
    LOW = -0.36

    def __init__(self, m, rng):
        r = self.root = H.empty("hm")
        X, Y = RX, self.Y
        self.m = m
        wx, ww, z0, z1 = X + self.WX, self.WW, self.Z0, self.Z1
        bx("hm_floor", (X, -0.6, -0.05), (5.4, 5.4, 0.10), m["mfloor"], r, 0.0), bx("hm_ceil", (X, -0.6, 2.78), (5.4, 5.4, 0.10), m["mceil"], r, 0.0)
        for s in (-1, 1):
            bx("hm_side", (X + s * 2.45, -0.6, 1.36), (0.14, 5.4, 2.8), m["mwallp"], r, 0.0), bx("hm_wain", (X + s * 2.37, -0.6, 0.42), (0.03, 5.4, 0.84), m["mwain"], r, 0.0), bx("hm_rail", (X + s * 2.355, -0.6, 0.86), (0.06, 5.4, 0.05), m["mwain"], r, 0.006)
        bx("hm_back", (X, -3.2, 1.36), (5.0, 0.1, 2.8), m["mwallp"], r, 0.0)
        t = 0.24
        L, R_ = X - 2.45, X + 2.45
        dx = X + self.DX
        BZ.boxes("hm_wall", [(tr(((a + b_) / 2, Y + t / 2, (c + d) / 2)), (b_ - a, t, d - c)) for a, b_, c, d in ((L, dx - 0.47, 0, 2.75), (dx - 0.47, dx + 0.47, 2.12, 2.75), (dx + 0.47, wx - ww / 2, 0, 2.75), (wx - ww / 2, wx + ww / 2, 0, z0), (wx - ww / 2, wx + ww / 2, z1, 2.75), (wx + ww / 2, R_, 0, 2.75))], m["mwallp"], r)
        BZ.boxes("hm_wainb", [(tr(((a + b_) / 2, Y - 0.012, 0.42)), (b_ - a, 0.024, 0.84)) for a, b_ in ((L, dx - 0.56), (dx + 0.56, wx - ww / 2 - 0.10), (wx + ww / 2 + 0.10, R_))] + [(tr(((a + b_) / 2, Y - 0.028, 0.865)), (b_ - a, 0.056, 0.05)) for a, b_ in ((L, dx - 0.56), (dx + 0.56, wx - ww / 2 - 0.10), (wx + ww / 2 + 0.10, R_))], m["mwain"], r)
        F_ = [(tr((dx + s * 0.52, Y - 0.016, 1.08)), (0.11, 0.05, 2.16)) for s in (-1, 1)] + [(tr((dx, Y - 0.016, 2.18)), (1.15, 0.05, 0.13))]
        F_ += [(tr((wx + s * (ww / 2 + 0.05), Y - 0.018, (z0 + z1) / 2)), (0.11, 0.055, z1 - z0 + 0.10)) for s in (-1, 1)] + [(tr((wx, Y - 0.018, z1 + 0.055)), (ww + 0.24, 0.06, 0.12)), (tr((wx, Y - 0.055, z0 - 0.02)), (ww + 0.30, 0.17, 0.05)), (tr((wx, Y - 0.012, z0 - 0.09)), (ww + 0.20, 0.04, 0.09))]
        yg = Y + 0.13
        F_ += [(tr((wx + s * (ww / 2 - 0.03), yg, (z0 + z1) / 2)), (0.06, 0.06, z1 - z0)) for s in (-1, 1)] + [(tr((wx, yg, q)), (ww, 0.06, 0.06)) for q in (z0 + 0.03, z1 - 0.03)] + [(tr((wx, yg - 0.012, 1.86)), (ww, 0.05, 0.05))]
        BZ.boxes("hm_trim", F_, m["mwain"], r)
        self.pane = bx("hm_pane", (wx, yg, (z0 + z1) / 2), (ww - 0.10, 0.004, z1 - z0 - 0.10), m["mpane"], r, 0.0)
        # the door
        bx("hm_door", (dx, Y + 0.045, 1.05), (0.92, 0.05, 2.10), m["mdoor0"], r, 0.004)
        for s in (-1, 1):
            for z, h in ((0.52, 0.66), (1.46, 0.98)):
                bx("hm_dpan", (dx + s * 0.215, Y + 0.018, z), (0.30, 0.014, h), m["mdoor0"], r, 0.006)
        lathe("hm_knob", [(0.0, 0.066), (0.024, 0.062), (0.032, 0.046), (0.026, 0.030), (0.012, 0.022), (0.012, 0.004), (0.030, 0.003), (0.030, 0.0)], m["mbrass"], r, (0, 0, 0), 24, False).matrix_local = tr((dx + 0.375, Y + 0.020, 1.00)) @ rot(PI / 2, 4, "X")
        bx("hm_lock", (dx + 0.385, Y + 0.006, 1.24), (0.12, 0.030, 0.085), m["mbrass"], r, 0.004), bx("hm_keep", (dx + 0.500, Y - 0.046, 1.24), (0.045, 0.030, 0.095), m["mbrass"], r, 0.004)
        self.turn = H.empty("hm_turn", r, (dx + 0.385, Y - 0.012, 1.24))
        bx("hm_thumb", (0, -0.014, 0), (0.014, 0.024, 0.056), m["mbrass"], self.turn, 0.003)
        # coats on hooks, a lamp, a rug, a radiator under the window
        bx("hm_hookb", (X - 0.36, Y - 0.014, 1.66), (0.50, 0.024, 0.08), m["mwain"], r, 0.004)
        for x_, k in ((-0.50, "mb1"), (-0.22, "mb2")):
            q = HA.cloth("hm_coat", [(-0.62, 0.115, 0.050, 0, 0), (-0.30, 0.100, 0.055, 0, 0), (-0.06, 0.080, 0.045, 0, 0), (0.0, 0.020, 0.018, 0, 0)], m[k], r, 0.010, 48, 40)
            q.location = (X + x_, Y - 0.085, 1.66)
        for i in range(9):
            q = lathe("hm_radi", [(0.0, 0.10), (0.026, 0.11), (0.030, 0.15), (0.024, 0.20), (0.024, 0.52), (0.030, 0.57), (0.026, 0.61), (0.0, 0.62)], m["mwain"], r, (0, 0, 0), 14)
            q.location, q.scale = (wx - 0.40 + 0.10 * i, Y - 0.11, 0), (1, 1.9, 1)
        lathe("hm_rug", [(0.0, 0.014), (0.95, 0.014), (1.02, 0.010), (1.03, 0.0)], m["mrug"], r, (X + 0.05, -0.55, 0.0), 72, False)
        tb = V3((X + 1.95, 1.30, 0))
        lathe("hm_table", [(0.0, 0.66), (0.27, 0.66), (0.28, 0.645), (0.27, 0.63), (0.030, 0.62), (0.026, 0.10), (0.16, 0.02), (0.16, 0.0), (0.0, 0.0)], m["mtable"], r, tuple(tb), 40)
        lathe("hm_lampf", [(0.0, 0.0), (0.075, 0.0), (0.080, 0.02), (0.040, 0.05), (0.070, 0.14), (0.075, 0.20), (0.030, 0.27), (0.010, 0.30), (0.010, 0.40)], m["mdoor1"], r, (tb.x, tb.y, 0.66), 32)
        self.shade = lathe("hm_shade", [(0.170, 0.30), (0.105, 0.53)], m["mshadel"], r, (tb.x, tb.y, 0.66), 40, False)
        self.lamp = tb + V3((0, 0, 1.08))
        for s in (-1, 1):                                       # curtains, tied back
            BL.curtain("hm_curt", *((wx - ww / 2 - 0.20, wx - ww / 2 + 0.16) if s < 0 else (wx + ww / 2 - 0.16, wx + ww / 2 + 0.20)), Y - 0.10, 0.70, 2.44, m["mcurt"], r)
        D.tube("hm_rod", [V3((wx - ww / 2 - 0.30, Y - 0.10, 2.46)), V3((wx + ww / 2 + 0.30, Y - 0.10, 2.46))], 0.013, m["mbrass"], r)
        # outside
        e = self.out = H.empty("hm_out", r)
        z = self.LOW
        bx("ho_walk", (X + 2, Y + 1.7, z - 0.05), (40, 2.6, 0.10), m["mwalk"], e, 0.0), bx("ho_road", (X + 2, Y + 6.6, z - 0.17), (40, 7.4, 0.10), m["masph"], e, 0.0), bx("ho_walk", (X + 2, Y + 11.4, z - 0.05), (40, 2.4, 0.10), m["mwalk"], e, 0.0)
        for i in range(6):
            rowhouse(e, m, tr((X - 12.0 + 5.62 * i, Y + 12.6, z)), 5.62, (3, 4, 3, 3, 4, 3)[i], 52 + i)
        for i in range(3):
            bunting(e, m, (X - 6 + 5 * i, Y + 0.5, z + 5.2), (X - 5 + 5 * i, Y + 12.4, z + 5.4), 20 + i)
        BZ.boxes("ho_front", [(tr((X + s * 6.0, Y + 0.15, 3.0)), (7.0, 0.2, 9.0)) for s in (-1, 1)], m["mbr1"], e)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on=True, lock=0.0, lamp=1.0, inside=True):
        show(self.obs, on)
        if on:
            self.turn.rotation_euler.y = PI / 2 * lock
            self.m["_shade"].inputs["Emission Strength"].default_value = lamp


def home_mats(m):
    m["mshadel"], b = V.emit("mc_shadel", (1.0, 0.70, 0.36), 1.0)
    b.inputs["Base Color"].default_value = (0.50, 0.42, 0.28, 1)
    m["_shade"] = b
    p = bpy.data.materials.new("mc_pane")                       # window glass: almost nothing, and a little shine
    p.use_nodes = True
    nt = p.node_tree
    q, t, x, g = nt.nodes["Material Output"], nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfGlossy")
    g.inputs["Roughness"].default_value = 0.02
    x.inputs[0].default_value = 0.055
    nt.links.new(t.outputs[0], x.inputs[1]), nt.links.new(g.outputs[0], x.inputs[2]), nt.links.new(x.outputs[0], q.inputs["Surface"])
    m["mpane"], m["_pane"] = p, x
    return m


def all_mats():
    return home_mats(city_mats(mats()))

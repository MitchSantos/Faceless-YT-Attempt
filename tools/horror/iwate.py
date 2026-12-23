"""An old farmhouse in the north of Japan in a winter when the snow buried the road: one room with a hearth and paper walls, five cousins,
a grandmother with a tray of rice cakes, a grandfather with a wooden camera, and the house itself, ninety years apart.
The room is round the origin (floor z = 0, the door in the far wall at +Y). The house stands at y = HY, its front faces -Y."""
import math
import random
from pathlib import Path

import bmesh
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
import oahu as O
import rider as R
import station as Q
import timber as W
import umi as U
import village as V

C, S, PI = math.cos, math.sin, math.pi
FAR = B.FAR = R.FAR = Matrix.Translation((0, -450, -80))
tr, rot = Matrix.Translation, Matrix.Rotation
OUT = Path(__file__).resolve().parents[2] / "assets/horror"
fam = W.fam
AIR = 0.020
XW, YF, YN, HH = 2.70, 2.25, -2.25, 2.42                          # the room: half width, far wall, near wall, height of the walls
HX, HY = 0.0, 60.0                                              # the house
FL = 0.52                                                       # its floor above the yard
HXY = (-1.45, 0.55)                                             # the hearth


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- materials
def _mth(nt, op, a, b=0.0):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, q in enumerate((a, b)):
        if isinstance(q, (int, float)):
            n.inputs[i].default_value = q
        else:
            nt.links.new(q, n.inputs[i])
    return n.outputs[0]


def cloth(name, a, b, kind, col, n=22, k=1.0):
    """Cotton with a woven pattern that runs round the body (object space: z up). kind: stripe, check, kasuri (small crosses), dots, plain."""
    m = D.mat(name, a, 0.95, b, 120, 0.35)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src = bs.links[0].from_socket
    tc, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    x, y, z = sp.outputs
    ang = _mth(nt, "ARCTAN2", x, _mth(nt, "MULTIPLY", y, -1.0))
    u = _mth(nt, "MULTIPLY", ang, n)                             # n waves round the body
    v = _mth(nt, "MULTIPLY", z, 2 * PI / 0.050 * k)
    su, sv = _mth(nt, "COSINE", u), _mth(nt, "COSINE", v)
    if kind == "stripe":
        f = _mth(nt, "GREATER_THAN", su, 0.62)
    elif kind == "check":
        f = _mth(nt, "MULTIPLY", _mth(nt, "ADD", _mth(nt, "GREATER_THAN", su, 0.10), _mth(nt, "GREATER_THAN", sv, 0.10)), 0.5)
    elif kind == "kasuri":
        a_, b_ = _mth(nt, "GREATER_THAN", su, 0.955), _mth(nt, "GREATER_THAN", sv, 0.955)
        a2, b2 = _mth(nt, "GREATER_THAN", su, 0.55), _mth(nt, "GREATER_THAN", sv, 0.55)
        f = _mth(nt, "MAXIMUM", _mth(nt, "MULTIPLY", a_, b2), _mth(nt, "MULTIPLY", a2, b_))
    elif kind == "dots":                                        # small five-petalled flowers
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = 17.0 * k, 0.45
        nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
        f = _mth(nt, "LESS_THAN", vo.outputs["Distance"], 0.27)
        g = _mth(nt, "LESS_THAN", vo.outputs["Distance"], 0.085)
        f = _mth(nt, "SUBTRACT", f, _mth(nt, "MULTIPLY", g, 0.75))
    else:
        return m
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(f, mx.inputs["Factor"]), nt.links.new(src, mx.inputs["A"])
    mx.inputs["B"].default_value = (*col, 1)
    nt.links.new(mx.outputs["Result"], bs)
    return m


def _rush():
    """Rush matting: fine ribs."""
    m = D.mat("j_rush", (0.385, 0.330, 0.165), 0.75, (0.270, 0.225, 0.105), 3.5, 0.15)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src = bs.links[0].from_socket
    tc, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    f = _mth(nt, "ADD", 0.86, _mth(nt, "MULTIPLY", _mth(nt, "SINE", _mth(nt, "MULTIPLY", sp.outputs[0], 2 * PI / 0.0085)), 0.14))
    mx = nt.nodes.new("ShaderNodeVectorMath")
    mx.operation = "SCALE"
    nt.links.new(src, mx.inputs[0]), nt.links.new(f, mx.inputs["Scale"]), nt.links.new(mx.outputs[0], bs)
    return m


def _ink(name, seed):
    """Old paper doors with mountains in thin ink."""
    m = D.mat(name, (0.500, 0.430, 0.310), 0.92, (0.400, 0.335, 0.235), 1.6, 0.05)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src = bs.links[0].from_socket
    g, sp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(g.outputs["Position"], sp.inputs[0])
    lo = None
    for k, (sc, h, amp, dk) in enumerate(((0.75, 1.06, 0.95, 0.16), (1.35, 0.78, 0.70, 0.30), (2.4, 0.52, 0.42, 0.42))):
        no = nt.nodes.new("ShaderNodeTexNoise")
        no.noise_dimensions = "1D"
        no.inputs["Detail"].default_value = 6
        no.inputs["Scale"].default_value = sc
        nt.links.new(_mth(nt, "ADD", _mth(nt, "ADD", sp.outputs[0], _mth(nt, "MULTIPLY", sp.outputs[1], 1.7)), seed + 11.3 * k), no.inputs["W"])
        top = _mth(nt, "ADD", _mth(nt, "MULTIPLY", _mth(nt, "SUBTRACT", no.outputs["Fac"], 0.5), 2 * amp), h)
        d = _mth(nt, "SUBTRACT", top, sp.outputs[2])             # above 0: inside the mountain
        q = _mth(nt, "MULTIPLY", _mth(nt, "MULTIPLY", _mth(nt, "GREATER_THAN", d, 0.0), _mth(nt, "MAXIMUM", 0.0, _mth(nt, "SUBTRACT", 1.0, _mth(nt, "MULTIPLY", d, 1.9)))), dk)
        lo = q if lo is None else _mth(nt, "MAXIMUM", lo, q)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(lo, mx.inputs["Factor"]), nt.links.new(src, mx.inputs["A"])
    mx.inputs["B"].default_value = (0.045, 0.050, 0.055, 1)
    nt.links.new(mx.outputs["Result"], bs)
    return m


def snowy(m, lo=0.30, hi=0.62, col=(0.62, 0.68, 0.76)):
    """Snow lies on everything that looks up."""
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
    lk = bs.links[0] if bs.links else None
    g, sp, no, mr = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(g.outputs["Normal"], sp.inputs[0]), nt.links.new(g.outputs["Position"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 3.0, 5
    nt.links.new(_mth(nt, "ADD", sp.outputs[2], _mth(nt, "MULTIPLY", _mth(nt, "SUBTRACT", no.outputs["Fac"], 0.5), 0.7)), mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    if lk:
        nt.links.new(lk.from_socket, mx.inputs["A"])
    else:
        mx.inputs["A"].default_value = bs.default_value
    mx.inputs["B"].default_value = (*col, 1)
    nt.links.new(mx.outputs["Result"], bs)
    return m


def mats():
    m = {**U.mats(), **O.mats()}
    a = lambda q, k=AIR, most=0.96: BI.air(q, k, most)    # noqa: E731
    wd = lambda n, c, ax, s=1.0, b=0.6: U._wood(n, c, tuple(q * 0.45 for q in c), ax, s, b)    # noqa: E731
    m.update(
        # clothes
        red=cloth("j_red", (0.400, 0.020, 0.016), (0.285, 0.013, 0.011), "kasuri", (0.640, 0.580, 0.500), 11, 0.55), kasuri=cloth("j_kasuri", (0.034, 0.052, 0.110), (0.020, 0.032, 0.072), "kasuri", (0.56, 0.57, 0.54), 13, 0.62),
        plum=cloth("j_plum", (0.250, 0.070, 0.150), (0.170, 0.045, 0.100), "stripe", (0.560, 0.330, 0.150), 17), check=cloth("j_check", (0.225, 0.130, 0.058), (0.150, 0.085, 0.038), "check", (0.055, 0.095, 0.065), 11, 0.60),
        mustard=cloth("j_mustard", (0.470, 0.290, 0.060), (0.350, 0.205, 0.040), "dots", (0.300, 0.060, 0.030), 9, 0.9), leaf=cloth("j_leaf", (0.105, 0.215, 0.170), (0.070, 0.150, 0.118), "kasuri", (0.60, 0.62, 0.54), 11, 0.55),
        granny=cloth("j_granny", (0.066, 0.064, 0.088), (0.044, 0.042, 0.060), "stripe", (0.195, 0.190, 0.215), 34), apron=D.mat("j_apron", (0.300, 0.285, 0.250), 0.95, (0.225, 0.212, 0.184), 24, 0.5),
        quilt=D.mat("j_quilt", (0.215, 0.120, 0.062), 1.0, (0.150, 0.080, 0.042), 34, 0.9), quilt2=D.mat("j_quilt2", (0.095, 0.120, 0.170), 1.0, (0.062, 0.080, 0.118), 34, 0.9),
        band=D.mat("j_band", (0.030, 0.028, 0.034), 0.9, (0.018, 0.017, 0.021), 120, 0.3), cream=D.mat("j_cream", (0.560, 0.520, 0.430), 0.95, (0.460, 0.425, 0.350), 120, 0.3),
        ob1=D.mat("j_ob1", (0.520, 0.340, 0.080), 0.8, (0.400, 0.250, 0.056), 60, 0.5), ob2=D.mat("j_ob2", (0.085, 0.170, 0.225), 0.9, (0.055, 0.120, 0.165), 60, 0.5), ob3=D.mat("j_ob3", (0.330, 0.050, 0.040), 0.9, (0.240, 0.034, 0.028), 60, 0.5),
        jblack=D.mat("j_hair", (0.0125, 0.0105, 0.0105), 0.40, (0.0065, 0.0055, 0.0060), 200, 0.35), stub=D.mat("j_stub", (0.040, 0.034, 0.032), 0.85, (0.024, 0.021, 0.020), 420, 0.5),
        # the room
        rush=_rush(), heri=D.mat("j_heri", (0.022, 0.034, 0.030), 0.85, (0.014, 0.022, 0.020), 60, 0.2), smoke=wd("j_smoke", (0.066, 0.040, 0.025), "z"), smokex=wd("j_smokex", (0.066, 0.040, 0.025), "x"), smokey=wd("j_smokey", (0.066, 0.040, 0.025), "y"),
        clay=D.mat("j_clay", (0.235, 0.180, 0.115), 0.97, (0.150, 0.112, 0.072), 2.2, 0.5), ink=_ink("j_ink", 3.0), lacq=D.mat("j_lacq", (0.016, 0.011, 0.010), 0.30), ash=D.mat("j_ash", (0.300, 0.285, 0.265), 1.0, (0.200, 0.190, 0.176), 16, 0.8),
        iron=D.mat("j_iron", (0.034, 0.031, 0.030), 0.55, (0.055, 0.042, 0.035), 60, 0.8), mochi=D.mat("j_mochi", (0.740, 0.710, 0.640), 0.55, (0.660, 0.625, 0.550), 9, 0.12), traym=wd("j_tray", (0.165, 0.050, 0.030), "x", 2.0, 0.2),
        knife=BI._metal(D.mat("j_knife", (0.42, 0.42, 0.43), 0.28, (0.30, 0.30, 0.31), 30, 0.1), 0.9), dark=D.mat("j_dark", (0.004, 0.0035, 0.004), 1.0), thread=[D.mat(f"j_thr{k}", c, 0.6, tuple(q * 0.7 for q in c), 160, 0.4) for k, c in enumerate(((0.520, 0.030, 0.022), (0.560, 0.360, 0.060), (0.060, 0.200, 0.190), (0.600, 0.560, 0.460)))],
        bale=E._straw("j_bale", (0.420, 0.300, 0.120), (0.250, 0.170, 0.062), (30.0, 3.0, 30.0)) if hasattr(E, "_straw") else D.mat("j_bale", (0.42, 0.30, 0.12), 0.95), straw2=D.mat("j_straw2", (0.460, 0.340, 0.150), 0.95, (0.300, 0.210, 0.090), 30, 0.7),
        # the yard
        snowm=a(D.mat("j_snow", (0.640, 0.690, 0.760), 0.80, (0.560, 0.615, 0.695), 2.4, 0.45)), wall=a(wd("j_wall", (0.082, 0.056, 0.038), "z")), wallx=a(wd("j_wallx", (0.082, 0.056, 0.038), "x")), plas=a(D.mat("j_plas", (0.330, 0.285, 0.215), 0.95, (0.225, 0.190, 0.140), 2.2, 0.4)),
        thatch=a(D.mat("j_thatch", (0.170, 0.128, 0.076), 1.0, (0.066, 0.052, 0.034), 22, 1.0)), stone=a(snowy(D.mat("j_stone", (0.170, 0.172, 0.165), 0.95, (0.085, 0.090, 0.084), 6, 0.8))), print=a(D.mat("j_print", (0.300, 0.360, 0.450), 0.95, (0.250, 0.305, 0.385), 9, 0.4)),
        cedar=a(snowy(D.mat("j_cedar", (0.030, 0.048, 0.034), 1.0, (0.014, 0.024, 0.018), 5, 1.0), 0.25, 0.60, (0.50, 0.57, 0.66)), 0.030), polem=a(D.mat("j_pole", (0.230, 0.225, 0.215), 0.9, (0.170, 0.166, 0.158), 6, 0.3)), wire=a(D.mat("j_wire", (0.010, 0.010, 0.012), 0.6)),
        dish=a(D.mat("j_dish", (0.52, 0.53, 0.54), 0.5)), bcloth=D.mat("j_bcloth", (0.014, 0.013, 0.016), 0.95, (0.008, 0.008, 0.010), 40, 0.7), cherry=wd("j_cherry", (0.220, 0.088, 0.036), "x", 2.0, 0.2), bell=D.mat("j_bellows", (0.050, 0.014, 0.012), 0.6),
        glass=D.mat("j_glass", (0.020, 0.024, 0.034), 0.05), tabi=D.mat("j_tabi", (0.560, 0.535, 0.480), 0.95, (0.450, 0.430, 0.385), 60, 0.3))
    m["shoji"], m["shojik"] = V.emit("j_shoji", (0.36, 0.52, 0.86), 0.20)
    m["win"], m["wink"] = V.emit("j_win", (1.0, 0.56, 0.22), 1.6)
    BI.air(m["win"], AIR, 0.9)
    m["win2"], m["win2k"] = V.emit("j_win2", (1.0, 0.56, 0.22), 1.6)
    BI.air(m["win2"], AIR, 0.9)
    m["coal"], m["coalk"] = V.emit("j_coal", (1.0, 0.20, 0.03), 7.0)
    m["bulb"], m["bulbk"] = V.emit("j_bulb", (0.80, 0.92, 1.0), 0.0)
    m["flashm"], m["flashk"] = V.emit("j_flash", (1.0, 0.98, 0.94), 0.0)
    for k in ("jblack",):
        m[k].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.5
    return m


# ---------------------------------------------------------------- the cousins
def _prof(tab, z):
    return [float(np.interp(z, [q[0] for q in tab], [q[j] for q in tab])) for j in (1, 2, 3)]


def kimono(name, m, col, par, tab, lap=0.010, n=132, k=86, folds=0.020, seed=1, skin=None, neck=1.0, tuck=0.0):
    """A cotton kimono: straight, the left side over the right, a crossed collar. tab: (z, half width, half depth, y of the middle) from the hem up.
    Returns the robe with the keys "st" (a step: the hem goes to the front and back), "sx", "sy"."""
    z0, z1 = tab[0][0], tab[-1][0]
    rows = []
    for j in range(k):
        z = z0 + (z1 - z0) * j / (k - 1)
        w, d, yc = _prof(tab, z)
        lo = max(0.0, 1 - (z - z0) / 0.55)
        e = -PI / 2 - 0.16 + 0.34 * min(1, (z - z0) / 0.9)       # where the upper side ends on the front
        row = []
        for i in range(n):
            a = 2 * PI * i / n
            q = ((a - e + PI) % (2 * PI)) - PI                  # angle from the edge
            up = lap * (0.5 + 0.5 * math.tanh(q / 0.020)) * max(0.0, 1 - max(0, q) / 1.7)
            f = 1 + folds * (noise.noise((C(a) * 2.6 + seed, S(a) * 2.6, z * 2.4)) + 0.9 * lo * noise.noise((C(a) * 4.4, S(a) * 4.4 + seed, z * 0.9)))
            row.append((C(a) * (w * f + up), yc + S(a) * (d * f + up), z + (0.004 * noise.noise((C(a) * 5, S(a) * 5, 3)) if j == 0 else 0)))
        rows.append(row)
    o = D.loft(name + "_robe", rows, m, par, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    v = np.array([p for r_ in rows for p in r_])
    o.shape_key_add(name="Basis")
    lo = np.clip((0.86 - v[:, 2]) / 0.66, 0, 1) ** 1.3
    keys = {}
    for nm, dl in (("st", np.stack([0 * lo, np.sign(v[:, 1]) * np.minimum(1, np.abs(v[:, 1]) / 0.07) * 0.10 * lo, 0.012 * lo], 1)), ("sx", np.stack([0.10 * lo, 0 * lo, 0 * lo], 1)), ("sy", np.stack([0 * lo, 0.10 * lo, 0 * lo], 1))):
        q = o.shape_key_add(name=nm)
        q.data.foreach_set("co", (v + dl).astype(np.float32).ravel())
        q.slider_min, q.slider_max = -2, 2
        keys[nm] = q

    def front(x, z, out):
        w, d, yc = _prof(tab, z)
        return Vector((x, yc - d * math.sqrt(max(0.0, 1 - min(1, abs(x / w)) ** 2)) - out, z))
    zt = z1
    vx = lambda z: float(np.interp(z, (zt - 0.130, zt - 0.080, zt - 0.028, zt), (0.0, 0.032, 0.062, 0.075)))    # noqa: E731
    if skin:                                                    # the open neck
        o.data.materials.append(skin)
        for p in o.data.polygons:
            if p.center.y < 0 and p.center.z > zt - 0.130 and abs(p.center.x) < vx(p.center.z):
                p.material_index = 1
    for s, out in ((-1, 0.006), (1, 0.012)):                     # the collar: down from the neck, the left over the right, into the sash
        mid = [Vector((0.0, 0.070 * neck, zt + 0.030)), Vector((s * 0.062 * neck, 0.044 * neck, zt + 0.030)), Vector((s * 0.080 * neck, -0.012, zt + 0.012)), front(s * 0.062, zt - 0.028, out), front(s * 0.032, zt - 0.080, out), front(-s * 0.010, zt - 0.142, out), front(-s * 0.050, zt - 0.205, out), front(-s * 0.082, zt - 0.260, out), front(-s * 0.098, zt - 0.302, out * 0.6)]
        if tuck:
            mid = [q for q in mid if q.z > tuck + 0.02] + [front(-s * 0.088, tuck, out * 0.8)]
        P = D.bez(mid[:6] if s < 0 else mid, 48)
        rs = []
        for i, p in enumerate(P):
            t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            nn = Vector((p.x * 1.2, p.y, 0.0)).normalized() if i > (20 if s < 0 else 14) else Vector((p.x, p.y, 0.2)).normalized()
            sd = t.cross(nn).normalized()
            rs.append([tuple(p + sd * q + nn * h) for q, h in ((-0.029, 0.0), (-0.026, 0.0055), (0.0, 0.0065), (0.026, 0.0055), (0.029, 0.0))])
        D.loft(name + "_col", rs, col, par, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    return o, keys


def sash(name, m, par, tab, z=0.955, h=0.085, bow=True, out=0.012):
    rows = []
    for u, q in ((0.0, 0.002), (0.10, 1.0), (0.5, 1.10), (0.90, 1.0), (1.0, 0.002)):
        zz = z - h / 2 + h * u
        w, d, yc = _prof(tab, zz)
        rows.append([(C(a) * (w * 1.02 + out * q), yc + S(a) * (d * 1.02 + out * q), zz + 0.003 * S(5 * a + 2) + 0.004 * noise.noise((C(a) * 3, S(a) * 3, u * 4))) for a in [2 * PI * i / 96 for i in range(96)]])
    D.loft(name + "_sash", rows, m, par, cap=False)
    if bow:
        w, d, yc = _prof(tab, z)
        yb = yc + d * 1.02 + out + 0.018
        for s in (-1, 1):
            A.ball(name + "_bow", (s * 0.058, yb + 0.006, z + 0.012), (0.056, 0.022, 0.034), m, par, 20)
            D.loft(name + "_tail", [[(s * (0.018 + 0.030 * u) + C(a) * (0.020 + 0.010 * u), yb + 0.004 - 0.012 * u + S(a) * 0.007, z - 0.17 * u) for a in [2 * PI * i / 16 for i in range(16)]] for u in np.linspace(0, 1, 9)], m, par)
        A.ball(name + "_knot", (0, yb + 0.010, z + 0.004), (0.022, 0.020, 0.026), m, par, 16)


def sleeves(name, g, m, r=0.058, wrist=0.052, bag=0.0, seed=1, ln=0.90):
    """Tube sleeves on both arms. bag: how much the lower sleeve hangs."""
    out = []
    for i, (u, f) in enumerate(g.arms):
        for par, r0, r1, z0, z1 in ((u, r * 1.02, r * 0.96, 0.030, -g.A - 0.004), (f, r * 0.96, wrist, 0.010, -g.A * ln)):
            rs = []
            for j in range(30):
                q = j / 29
                rr = r0 + (r1 - r0) * q
                rs.append([(C(a) * rr * (1 + 0.045 * noise.noise((C(a) * 2 + i, S(a) * 2 + seed, j * 0.30))), S(a) * rr * (1 + 0.045 * noise.noise((C(a) * 2 + 5, S(a) * 2, j * 0.30 + seed))) + bag * q * max(0.0, S(a)) * 0.10, z0 + (z1 - z0) * q) for a in [2 * PI * k / 40 for k in range(40)]])
            o = D.loft(name + "_slv", rs, m, par, cap=False)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
            out.append(o)
        out += [A.ball(name + "_sel", (0, 0, -g.A), (r * 0.965,) * 3, m, u, 26), A.ball(name + "_ssh", (0, 0, -0.004), (r * 1.10, r * 1.06, r * 1.02), m, u, 26)]
    return out


def bob(name, head, hc, m, cut=-0.092, fringe=0.030, seed=1, n=5200, puff=1.0, part=0.62):
    """Black hair cut straight all round: over the eyebrows in front, at the jaw behind. A shell with combed grooves, loose strands on top."""
    rng = np.random.default_rng(seed)
    gr = [rng.uniform(0, 9) for _ in range(3)]

    def edge(a):                                                # where it is cut, for the angle from the face
        q = abs(a)
        u = min(1.0, max(0.0, (q - part) / 0.16))
        u = u * u * (3 - 2 * u)
        return fringe + 0.004 * S(9 * a) + (cut - fringe) * u

    def at(a, v, lift=0.0):
        """a: angle from the face (0 = front), v: 0 crown .. 1 the cut edge."""
        ze = edge(a)
        rx, rf, rb, rz = 0.0915 * puff, 0.1085, 0.1080 * puff, 0.1330
        ry = rf if abs(a) < PI / 2 else rb
        # the way down: a quarter of an ellipse to the widest level, then straight, a little inward at the end
        zw = 0.006
        L1, L2 = 0.165, max(0.0, zw - ze)
        s_ = v * (L1 + L2) if ze < zw else v * L1 * math.acos(min(1, max(-1, (ze - zw) / rz))) / (PI / 2)
        if s_ <= L1:
            b = s_ / L1 * PI / 2
            rr, z = S(b), zw + C(b) * rz
        else:
            q = (s_ - L1) / max(L2, 1e-6)
            rr, z = 1.0 + 0.045 * S(PI * 0.8 * q) - 0.030 * q * q, zw - (s_ - L1)
        g_ = 0.0022 * noise.noise((a * 13 + gr[0], v * 1.2, gr[1])) + 0.0016 * noise.noise((a * 34 + gr[1], v * 1.0, gr[2]))
        x, y = S(a) * (rx * rr + g_ + lift), -C(a) * (ry * rr + g_ + lift)
        return hc + Vector((x, y + 0.006, z + lift * 0.5))
    N, J = 420, 40
    rows = [[at(-PI + 2 * PI * i / N, 0.006 + 0.994 * j / (J - 1)) for i in range(N)] for j in range(J)]
    o = D.loft(name, rows, m, head, cap=False)
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.faces.new([bm.verts[i] for i in range(N)])
    bm.to_mesh(me)
    bm.free()
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    P = []
    for _ in range(n):
        a = rng.uniform(-PI, PI)
        v0, v1 = rng.uniform(0.06, 0.75), min(1.0, rng.uniform(0.80, 1.04))
        l0 = rng.uniform(0.0006, 0.0032)
        da = rng.normal() * 0.05
        P.append([tuple(at(a + da * u * u, min(1.015, v0 + (v1 - v0) * u), l0 * (1 + 0.5 * u))) for u in np.linspace(0, 1, 12)])
    s = E.ribbons(name + "_str", np.array(P), 0.0011 * (1 - 0.55 * np.linspace(0, 1, 12)), m, head)
    return [o, s]


def crop(name, head, hc, m, n=9000, L=(0.006, 0.012), seed=6):
    """A boy's head after the clippers."""
    q = np.random.default_rng(seed)
    P = []
    for _ in range(n):
        a, b = q.uniform(0, 2 * PI), math.acos(q.uniform(-0.34, 1.0))
        v = np.array((C(a) * S(b), S(a) * S(b), C(b)))
        if v[1] < -0.22 and v[2] < 0.44 - 0.30 * abs(v[0]):
            continue
        p = np.array(hc) + v * (0.0830, 0.1046, 0.1262) + (0, 0.004, 0.0)
        d = v * 0.8 + np.array((0, -0.10, -0.35)) + q.normal(size=3) * 0.20
        d /= np.linalg.norm(d)
        l_ = q.uniform(*L)
        P.append(p + d * l_ * np.linspace(0, 1, 4)[:, None])
    o = E.ribbons(name, np.array(P), 0.0012 * (1 - 0.6 * np.linspace(0, 1, 4)), m, head)
    c = A.ball(name + "_cap", hc + Vector((0, 0.0040, 0.0)), (0.0828, 0.1046, 0.1262), m, head, 96)
    bm = bmesh.new()                                            # it stops at the hairline
    bm.from_mesh(c.data)
    f = lambda p: ((p.x - hc.x) / 0.0828, (p.y - hc.y - 0.004) / 0.1046, (p.z - hc.z) / 0.1262)    # noqa: E731
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if f(v.co)[2] < -0.36 or (f(v.co)[1] < -0.22 and f(v.co)[2] < 0.46 - 0.30 * abs(f(v.co)[0]))], context="VERTS")
    bm.to_mesh(c.data)
    bm.free()
    return [o, c]


KTAB = [(0.215, 0.196, 0.158, 0.004), (0.45, 0.192, 0.154, 0.004), (0.80, 0.182, 0.146, 0.002), (0.98, 0.174, 0.138, 0.0), (1.12, 0.180, 0.132, 0.0), (1.22, 0.170, 0.112, 0.002), (1.275, 0.126, 0.090, 0.004), (1.305, 0.088, 0.076, 0.004)]


class Cousin(R.Girl):
    """A child in a cotton kimono. k: size, big: head. hair: "bob" (kw: cut, fringe...), "crop". vest: a quilted one without sleeves."""

    def __init__(self, m, name, k, big, robe, belt, hair="bob", vest=None, seed=1, collar="band", skin=None, eye=1.20, wide=1.0, **kw):
        super().__init__(dict(m, skin=skin or m["kid"], linen=m[robe], knit=m[robe], dress=m[robe], hair=m["jblack"]), name, False, False, {}, seed, 0.0013)
        gone = [self.dress, self.collar, *self.cardi, *self.short, *self.long] + [o for lg in self.legs for o in fam(lg) if o.name.startswith("h_shoe")]
        for o in {q.name: q for q in gone}.values():
            bpy.data.objects.remove(o)
        self.cardi, self.short, self.long = [], [], []
        self.k, self.big, self.wide = k, big, wide
        self.jaw, self.msm, self.mop = Q.speech(self.head, self.hc)
        self.robe, self.key_ = kimono(name, m[robe], m[collar], self.root, KTAB, seed=seed, skin=skin or m["kid"])
        sash(name, m[belt], self.root, KTAB)
        self.long = sleeves(name, self, m[robe], seed=seed)
        self.hair = {}
        self.tress = crop(name + "_crop", self.head, self.hc, m["stub"], seed=seed) if hair == "crop" else bob(name + "_bob", self.head, self.hc, m["jblack"], seed=seed, **kw)
        self.socks = []
        for s, lg in zip((-1, 1), self.legs):                     # socks with a split toe
            rw = []
            for y, w, h in ((0.070, 0.016, 0.040), (0.050, 0.032, 0.078), (0.0, 0.036, 0.078), (-0.060, 0.041, 0.052), (-0.115, 0.039, 0.040), (-0.150, 0.028, 0.030), (-0.162, 0.010, 0.014)):
                rw.append([(s * 0.082 + C(a) * w, y, max(0, S(a) * 0.5 + 0.5) ** 0.5 * h - 0.70) for a in [2 * PI * i / 26 for i in range(26)]])
            self.socks.append(D.loft(name + "_tabi", rw, m["tabi"], lg))
            D.loft(name + "_tabi", [[(s * 0.078 + C(a) * 0.040, 0.014 + S(a) * 0.042, z - 0.70) for a in [2 * PI * i / 24 for i in range(24)]] for z in (0.045, 0.09, 0.13)], m["tabi"], lg)
        self.boots = []
        for s, lg in zip((-1, 1), self.legs):                     # straw boots for the snow
            rs = [[(s * 0.080 + C(a) * w * (1 + 0.05 * noise.noise((C(a) * 5, S(a) * 5, z * 30))), y + S(a) * d, z - 0.70) for a in [2 * PI * i / 40 for i in range(40)]] for z, w, d, y in
                  ((0.0, 0.050, 0.100, -0.040), (0.012, 0.058, 0.112, -0.040), (0.050, 0.060, 0.110, -0.036), (0.085, 0.058, 0.082, -0.012), (0.12, 0.057, 0.062, 0.010), (0.20, 0.060, 0.064, 0.012), (0.27, 0.064, 0.068, 0.012), (0.285, 0.058, 0.062, 0.012))]
            self.boots.append(D.loft(name + "_boot", rs, m["straw2"], lg))
            for z in (0.105, 0.165, 0.225):
                self.boots.append(E.tubes(name + "_boot", [[(s * 0.080 + C(a) * 0.063, 0.011 + S(a) * 0.068, z - 0.70) for a in np.linspace(0, 2 * PI, 25)]], 0.0055, m["rope2"], lg))
        self.lap = []                                           # kneeling: folded legs under the cloth
        rs = []
        for u in np.linspace(0, 1, 22):
            b = u * PI / 2
            rs.append([(math.copysign(abs(C(a)) ** 0.62, C(a)) * 0.205 * C(b) ** 0.45, -0.150 + math.copysign(abs(S(a)) ** 0.75, S(a)) * 0.285 * C(b) ** 0.45, 0.560 + 0.215 * S(b) * (1 - 0.12 * max(0, -S(a))) + 0.006 * noise.noise((C(a) * 3, S(a) * 3, u * 3))) for a in [2 * PI * i / 72 for i in range(72)]])
        self.lap.append(D.loft(name + "_lap", rs, m[robe], self.root))
        if vest:
            rs = []
            for z in np.linspace(0.815, 1.290, 34):
                w, d, yc = _prof(KTAB, z)
                op = 0.30 + 0.22 * max(0, (z - 1.12) / 0.17)
                puf = 0.020 + 0.006 * abs(S((z - 0.815) / 0.475 * PI * 6)) + 0.004
                rs.append([(C(a) * (w + puf), yc + S(a) * (d + puf), z) for a in [-PI / 2 + op + (2 * PI - 2 * op) * i / 100 for i in range(101)]])
            D.loft(name + "_vest", rs, m[vest], self.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.016
        for o in self.head.children_recursive:                   # large eyes, as small children have
            if o.name.startswith(("w_eye", "h_eye")) and o.type == "EMPTY":
                o.scale = (eye, 1.05, eye)
                o.location.y += 0.0018
        self.boot(False), self.kneel(False)

    def boot(self, on):
        for o in self.boots:
            o.hide_render = o.hide_viewport = not on
        for o in self.socks:
            o.hide_render = o.hide_viewport = on

    def kneel(self, on):
        for o in self.lap:
            o.hide_render = o.hide_viewport = not on

    def stand(self, M, nod=0.0, head=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None, stride=0.62, sway=(0.0, 0.0), curl=0.35):
        """M without scale, feet on the ground, face to -Y."""
        self.head.scale = (self.big * 1.10 * self.wide, self.big * 1.05, self.big * 0.93)
        a, self.A = self.A, self.A * self.k
        K = Matrix.Scale(self.k, 4)
        self.pose(M @ K, nod, head, tilt, hands, hint, step)
        self.A = a
        st = 0.0
        for lg in self.legs:
            lg.rotation_euler.x *= stride
            st = max(st, abs(lg.rotation_euler.x) / 0.30)
        self.key_["st"].value, self.key_["sx"].value, self.key_["sy"].value = 1.25 * st, sway[0], sway[1]
        for h in self.hands:
            h.root.matrix_world = h.root.matrix_world @ K
            h.set((curl, curl + 0.04, curl + 0.08, curl + 0.12), 0.25)
        for q in self.arms:
            for e in q:
                e.matrix_world = e.matrix_world @ K
        self.M = M

    def face(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
        R.Girl.look(self, yaw, pitch, lids, mouth)
        self.jaw.value = self.mop.value = jaw
        self.msm.value = mouth

    def eye(self):
        """The middle of the face, in the world (after stand)."""
        return self.M @ Vector((0, -0.10, 1.335 + self.big * 0.93 * 0.12)) * self.k if False else self.M @ (Vector((0, -0.10, 1.335 + self.big * 0.93 * 0.122)) * self.k)


def cousins(m):
    """Five of them, tallest first."""
    return [Cousin(m, "c0", 0.800, 1.34, "kasuri", "ob2", "crop", vest="quilt", seed=3, eye=1.26, wide=0.97),
            Cousin(m, "c1", 0.735, 1.40, "plum", "ob1", "bob", seed=5, cut=-0.150, fringe=0.024, eye=1.34),
            Cousin(m, "c2", 0.685, 1.44, "check", "band", "crop", seed=8, eye=1.32, wide=1.05),
            Cousin(m, "c3", 0.640, 1.48, "mustard", "ob3", "bob", vest="quilt2", seed=11, cut=-0.070, fringe=0.040, eye=1.38, puff=1.03),
            Cousin(m, "c4", 0.565, 1.56, "leaf", "ob1", "bob", seed=14, cut=-0.052, fringe=0.046, eye=1.44, wide=1.04, puff=1.02)]


def sixth(m):
    """The one in red."""
    return Cousin(m, "me", 0.650, 1.47, "red", "band", "bob", seed=21, collar="cream", cut=-0.060, fringe=0.034, eye=1.42, skin=m["kid"])


# ---------------------------------------------------------------- grandmother, grandfather
GTAB = [(0.075, 0.218, 0.178, 0.0), (0.40, 0.214, 0.174, 0.0), (0.80, 0.204, 0.164, 0.0), (1.00, 0.192, 0.152, -0.002), (1.14, 0.184, 0.138, -0.006), (1.23, 0.168, 0.108, 0.0), (1.285, 0.118, 0.084, 0.002), (1.318, 0.066, 0.062, 0.006)]


class Granny(O.Tutu):
    """The grandmother: silver hair in a knot, a dark striped kimono, a pale apron."""
    K = 0.93

    def __init__(self, m, sc):
        super().__init__(dict(m, cotton=m["granny"]), sc)
        g = self.g
        nt = self.y.skinm.node_tree
        rp = next(n for n in nt.nodes if n.type == "VALTORGB")
        rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.400, 0.232, 0.150, 1), (0.500, 0.310, 0.208, 1)
        for o in [self.dress, *fam(self.flower), *g.short] + [q for q in bpy.data.objects if q.name.startswith(("tu_frill", "tu_shoulder"))]:
            bpy.data.objects.remove(o)
        g.short = []
        self.dress, ks = kimono("tu", m["granny"], m["cream"], g.root, GTAB, folds=0.016, seed=4, skin=self.y.skinm, neck=0.88, tuck=1.045)
        self.sw = [ks["sx"], ks["sy"]]
        self.st = ks["st"]
        sash("tu", m["band"], g.root, GTAB, 0.985, 0.13, False)
        self.slv = sleeves("tu", g, m["granny"], 0.060, 0.056, 0.22, 4, 0.72)
        s = 1.03                                                # a larger head than life, as everybody here has
        self.y.head.scale = (s,) * 3
        self.y.head.location = g.hc - Vector(self.y.hc) * s + Vector((0, 0.002, 0.004))
        rs = []                                                 # the apron, tied over the sash
        for z in np.linspace(0.33, 1.020, 30):
            w, d, yc = _prof(GTAB, z)
            q = 0.018 + 0.006 * (1.02 - z)
            half = 1.02 - 0.10 * (z > 0.95)
            rs.append([(C(a) * (w + q + 0.004 * S(a * 21)), yc + S(a) * (d + q + 0.005 * S(a * 17) * (1.1 - z)), z) for a in [-PI / 2 - half + 2 * half * i / 70 for i in range(71)]])
        D.loft("tu_apron", rs, m["apron"], g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        w, d, yc = _prof(GTAB, 1.0)
        E.tubes("tu_string", [[((w + 0.021) * C(a), yc + (d + 0.021) * S(a), 1.004 + 0.002 * S(3 * a)) for a in np.linspace(0, 2 * PI, 61)]], 0.006, m["apron"], g.root)
        for k in range(len(self.tears)):
            self.tear(k, None)
        self.hide()

    def pose(self, M, st=0.0, **kw):
        super().pose(M, **kw)
        self.st.value = st


def grandpa(m):
    g = U.Fisher(m, "gramps", 0.99)
    return g


class Camera_:
    """A wooden plate camera on three legs, a black cloth over its back. It looks to +Y of its own frame."""

    def __init__(self, m):
        r = self.root = H.empty("k_root")
        z = 1.22
        V_ = lambda n, c, s, q, b=0.005: self._b(V.box(n, c, s, q, b))    # noqa: E731
        V_("k_back", (0, -0.13, z), (0.30, 0.06, 0.28), m["cherry"]), V_("k_front", (0, 0.13, z), (0.20, 0.035, 0.20), m["cherry"]), V_("k_bed", (0, 0.0, z - 0.150), (0.22, 0.34, 0.028), m["cherry"])
        rows = []
        for i in range(25):
            u = i / 24
            q = 0.132 + (0.090 - 0.132) * u - 0.010 * (i % 2)
            rows.append([(x * q, -0.10 + 0.215 * u, z + y * q * 0.92) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        o = D.loft("k_bellows", rows, m["bell"], r, cap=False)
        for p in o.data.polygons:
            p.use_smooth = False
        ring = lambda pr: [[(C(a) * q, y, z + S(a) * q) for a in [2 * PI * i / 40 for i in range(40)]] for y, q in pr]    # noqa: E731
        D.loft("k_lens", ring(((0.146, 0.050), (0.155, 0.050), (0.156, 0.042), (0.215, 0.042), (0.222, 0.046), (0.232, 0.046), (0.233, 0.038), (0.205, 0.034))), m["brass"], r, cap=False)
        A.ball("k_glass", (0, 0.200, z), (0.036, 0.014, 0.036), m["glass"], r, 24)
        for a in (PI / 2, PI / 2 + 2.15, PI / 2 - 2.15):
            D.tube("k_leg", [Vector((0.05 * C(a), 0.05 * S(a), z - 0.165)), Vector((0.22 * C(a), 0.22 * S(a), z * 0.5)), Vector((0.40 * C(a), 0.40 * S(a), -0.05))], 0.014, m["cherry"], r)
        # the cloth: over the back of the camera and over whoever is under it
        n, k = 64, 40
        vs = []
        for j in range(k):
            v = j / (k - 1)
            y = -0.07 - 0.62 * v
            top = (z + 0.150) if v < 0.16 else (z + 0.150 + 0.080 * ease(v, 0.16, 0.50) - 0.34 * ease(v, 0.62, 1.0) ** 1.4)
            wd = 0.158 + 0.055 * ease(v, 0.1, 0.5)
            for i in range(n):
                q = -1 + 2 * i / (n - 1)
                a = q * 1.0
                sd = max(0.0, abs(a) - 0.42) / 0.58
                x = math.copysign(min(1, abs(a) / 0.42) ** 0.8 * wd + 0.035 * sd, a)
                zz = top - 0.030 * min(1, abs(a) / 0.42) ** 4 - (0.46 - 0.22 * ease(v, 0.55, 1.0)) * sd ** 1.05 + 0.012 * noise.noise((q * 5, v * 6, 1.0)) * (0.3 + sd)
                vs.append((x + 0.014 * noise.noise((zz * 9, v * 7, 2.0)) * sd, y + 0.016 * noise.noise((q * 6, zz * 5, 5.0)) * sd, zz))
        o = E.solid("k_cloth", vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)], m["bcloth"], r)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        # the tray for the flash powder
        p = self.pan = H.empty("k_pan")
        D.tube("k_stick", [Vector((0, 0, -0.16)), Vector((0, 0, 0)), Vector((0, 0, 0.16))], 0.012, m["cherry"], p)
        for c, s in (((0, 0, 0.165), (0.26, 0.055, 0.008)), ((0, 0.026, 0.176), (0.26, 0.004, 0.024)), ((0, -0.026, 0.176), (0.26, 0.004, 0.024))):
            V.box("k_tray", c, s, m["iron"], 0.002).parent = p
        self.fl = A.ball("k_flash", (0, 0, 0.27), (0.20, 0.07, 0.10), m["flashm"], p, 24)
        self.fl.visible_shadow = False
        self.set()

    def _b(self, o):
        o.parent = self.root
        return o

    def set(self, M=None, pan=None, flash=0.0):
        self.root.matrix_world = M if M is not None else FAR
        self.pan.matrix_world = pan if pan is not None else FAR
        self.fl.scale = (max(1e-4, flash),) * 3


# ---------------------------------------------------------------- the room
def _lat(name, c, w, h, m, paper, par=None, nx=4, nz=6, solid=0.0, face=-1):
    """A sliding screen in the plane x-z, its lattice toward face*Y. solid: how much of it is board at the bottom."""
    e = H.empty(name + "_p", par, c)
    b = lambda q, s, mt, bv=0.002: setattr(V.box(name, q, s, mt, bv), "parent", e)    # noqa: E731
    fr = 0.034
    b((0, 0, h / 2), (w - 0.01, 0.006, h - 0.01), paper, 0.0)
    for s in (-1, 1):
        b((s * (w / 2 - fr / 2), 0, h / 2), (fr, 0.030, h), m["smoke"])
    b((0, 0, fr / 2 + 0.002), (w - 2 * fr, 0.030, fr), m["smokex"]), b((0, 0, h - fr / 2), (w - 2 * fr, 0.030, fr), m["smokex"])
    z0 = h * solid
    if solid:
        b((0, face * 0.004, z0 / 2), (w - 2 * fr, 0.014, z0), m["smokex"]), b((0, 0, z0), (w - 2 * fr, 0.030, fr), m["smokex"])
    for i in range(1, nx):
        b((-w / 2 + fr + (w - 2 * fr) * i / nx, face * 0.008, (z0 + h) / 2), (0.010, 0.014, h - z0 - fr), m["smoke"], 0.001)
    for i in range(1, nz):
        b((0, face * 0.008, z0 + (h - z0 - fr) * i / nz), (w - 2 * fr, 0.014, 0.010), m["smokex"], 0.001)
    return e


def _fus(name, c, w, h, m, paper, par=None, face=-1):
    """A paper door: a thin black frame, a round pull."""
    e = H.empty(name + "_p", par, c)
    b = lambda q, s, mt, bv=0.002: setattr(V.box(name, q, s, mt, bv), "parent", e)    # noqa: E731
    b((0, 0, h / 2), (w - 0.01, 0.018, h - 0.01), paper, 0.0)
    for s in (-1, 1):
        b((s * (w / 2 - 0.011), 0, h / 2), (0.022, 0.030, h), m["lacq"]), b((0, 0, h / 2 + s * (h / 2 - 0.011)), (w, 0.030, 0.022), m["lacq"])
    for s in (-1, 1):
        o = A.ball(name + "_pull", (w / 2 - 0.085, face * 0.0125, 0.86), (0.027, 0.005, 0.027), m["iron"], e, 20)
        break
    return e, o


class Room:
    """Tatami, a sunken hearth, dark posts; the far wall has two sliding doors in the middle, the right wall is paper windows with the snow light behind."""

    def __init__(self, m, sc, rng):
        self.m = m
        b = V.box
        b("j_under", (0, 0, -0.10), (2 * XW + 0.5, YF - YN + 0.5, 0.10), m["dark"], 0.0)
        for i in range(3):                                      # mats
            for j in range(5):
                x, y = -1.8 + 1.8 * i, -1.8 + 0.9 * j
                b("j_mat", (x, y, -0.025 + rng.uniform(-0.001, 0.001)), (1.796, 0.896, 0.05), m["rush"], 0.004)
                for s in (-1, 1):
                    b("j_heri", (x, y + s * 0.432, 0.0008), (1.796, 0.030, 0.0030), m["heri"], 0.0)
        # posts and beams
        for x in (-XW, -0.93, 0.93, XW):
            b("j_post", (x, YF + 0.03, 1.35), (0.125, 0.125, 2.80), m["smoke"], 0.006)
        for x in (-XW, -0.90, 0.90, XW):
            b("j_post", (x, YN - 0.03, 1.35), (0.125, 0.125, 2.80), m["smoke"], 0.006)
        for y in (-0.75, 0.75):
            for x in (-XW, XW):
                b("j_post", (x + math.copysign(0.03, x), y, 1.35), (0.125, 0.125, 2.80), m["smoke"], 0.006)
        h = self.h = 1.80
        for y in (YF + 0.02, YN - 0.02):
            b("j_lintel", (0, y, h + 0.055), (2 * XW, 0.12, 0.11), m["smokex"], 0.004), b("j_plate", (0, y, HH + 0.06), (2 * XW + 0.2, 0.16, 0.16), m["smokex"], 0.006)
            b("j_upper", (0, y + math.copysign(0.03, y), (h + HH) / 2 + 0.05), (2 * XW, 0.05, HH - h), m["clay"], 0.0)
        for x in (-XW, XW):
            b("j_lintel", (x + math.copysign(0.02, x), 0, h + 0.055), (0.12, YF - YN, 0.11), m["smokey"], 0.004), b("j_plate", (x, 0, HH + 0.06), (0.16, YF - YN + 0.2, 0.16), m["smokey"], 0.006)
            b("j_upper", (x + math.copysign(0.05, x), 0, (h + HH) / 2 + 0.05), (0.05, YF - YN, HH - h), m["clay"], 0.0)
        for y in (-1.5, 0.0, 1.5):                               # bent, smoke-black beams, and nothing but dark above them
            D.loft("j_beam", [[(x, y + 0.05 * S(x * 1.3 + y) + C(a) * (0.115 + 0.012 * S(3 * x)), 2.62 + 0.09 * C(x * 0.6) + S(a) * 0.125) for a in [2 * PI * i / 24 for i in range(24)]] for x in np.linspace(-XW - 0.1, XW + 0.1, 28)], m["smokex"], None)
        for x in (-1.2, 1.2):
            D.loft("j_beam", [[(x + C(a) * 0.085, y, 2.86 + S(a) * 0.09) for a in [2 * PI * i / 20 for i in range(20)]] for y in np.linspace(YN - 0.1, YF + 0.1, 8)], m["smokey"], None)
        b("j_top", (0, 0, 3.30), (2 * XW + 0.8, YF - YN + 0.8, 0.05), m["dark"], 0.0)
        for x in (-XW - 0.25, XW + 0.25):
            b("j_shell", (x, 0, 2.95), (0.05, YF - YN + 0.8, 0.8), m["dark"], 0.0)
        for y in (YF + 0.14, YN - 0.14):
            b("j_shell", (0, y, 2.95), (2 * XW + 0.8, 0.05, 0.8), m["dark"], 0.0)
        # far wall: fixed paper doors at the sides, two that slide in the middle, a passage behind
        self.pulls = []
        for s in (-1, 1):
            for q in (0, 1):
                e, o = _fus("j_fus", (s * (1.36 + 0.84 * q), YF + 0.045 - 0.0 * q, 0.004), 0.84, h, m, m["ink"])
                if s > 0:
                    pass
        self.slide = [_fus("j_slide", (s * 0.4425, YF + (0.040 if s < 0 else 0.004), 0.004), 0.885, h, m, m["ink"])[0] for s in (-1, 1)]
        b("j_passw", (0, YF + 1.30, 1.3), (2 * XW, 0.05, 2.8), m["clay"], 0.0), b("j_passf", (0, YF + 0.70, -0.03), (2 * XW, 1.20, 0.06), m["smokex"], 0.0), b("j_passc", (0, YF + 0.70, 2.75), (2 * XW, 1.40, 0.05), m["dark"], 0.0)
        for s in (-1, 1):
            b("j_shell", (s * (XW + 0.05), YF + 0.70, 1.3), (0.05, 1.40, 2.9), m["dark"], 0.0)
        # near wall: paper doors all the way
        for k, x in enumerate((-2.26, -1.38, -0.45, 0.45, 1.38, 2.26)):
            _fus("j_fusn", (x, YN - 0.045, 0.004), 0.88 if abs(x) > 1 else 0.86, h, m, m["ink"], None, 1)
        # left wall: clay, boards below, a shelf niche
        b("j_left", (-XW - 0.05, 0, 0.9), (0.05, YF - YN, 1.85), m["clay"], 0.0)
        for q in range(26):
            b("j_wains", (-XW - 0.016, YN + 0.09 + 0.173 * q, 0.36), (0.020, 0.168, 0.72), m["smoke"], 0.003)
        b("j_rail", (-XW - 0.004, 0, 0.74), (0.05, YF - YN, 0.06), m["smokey"], 0.004)
        # right wall: paper windows, the snow light behind
        self.win = []
        for k in range(5):
            y = YN + 0.45 + 0.90 * k
            e = _lat("j_sho", (XW + 0.030, y, 0.004), 0.895, h, m, m["shoji"], None, 4, 7, 0.20)
            e.rotation_euler.z = -PI / 2
            self.win.append(e)
        # the hearth
        hx, hy = HXY
        for s in (-1, 1):
            b("j_hearth", (hx + s * 0.44, hy, 0.022), (0.075, 0.955, 0.048), m["lacq"], 0.004), b("j_hearth", (hx, hy + s * 0.44, 0.022), (0.805, 0.075, 0.048), m["lacq"], 0.004)
        V.grid("j_ash", 60, 60, lambda u, v: (hx - 0.41 + 0.82 * u, hy - 0.41 + 0.82 * v, 0.012 + 0.035 * np.exp(-((u - 0.5) ** 2 + (v - 0.5) ** 2) / 0.03) + 0.006 * V.nz(u * 9, v * 9, 1.0)), m["ash"])
        self.coals = []
        for k in range(16):
            a, r_ = rng.uniform(0, 6.3), 0.13 * math.sqrt(rng.random())
            o = D.put(D.rock_mesh(random.Random(k), m["coal"] if k % 3 else m["iron"], 0.10), hx + C(a) * r_, hy + S(a) * r_, 0.050 + 0.02 * rng.random(), (0.040, 0.032, 0.028), rng.uniform(0, 6))
            self.coals.append(o)
        # the kettle on its hook
        kt = self.kettle = H.empty("j_kettle", None, (hx, hy, 0.20))
        ring = lambda pr: [[(C(a) * q, S(a) * q, z) for a in [2 * PI * i / 48 for i in range(48)]] for z, q in pr]    # noqa: E731
        D.loft("j_kbody", ring(((0.0, 0.055), (0.008, 0.085), (0.040, 0.112), (0.080, 0.117), (0.115, 0.100), (0.135, 0.066), (0.142, 0.060), (0.144, 0.058), (0.150, 0.050), (0.158, 0.020), (0.166, 0.012), (0.176, 0.013), (0.180, 0.004))), m["iron"], kt)
        D.tube("j_kspout", [Vector((0.095, 0, 0.085)), Vector((0.135, 0, 0.115)), Vector((0.158, 0, 0.140))], 0.014, m["iron"], kt)
        D.tube("j_khandle", [Vector((0, -0.085, 0.122)), Vector((0, -0.098, 0.20)), Vector((0, 0, 0.262)), Vector((0, 0.098, 0.20)), Vector((0, 0.085, 0.122))], 0.0060, m["iron"], kt)
        D.tube("j_hook", [Vector((0.018, 0, 0.285)), Vector((0.0, 0, 0.253)), Vector((-0.018, 0, 0.285)), Vector((0, 0, 0.36)), Vector((0, 0, 0.60))], 0.0065, m["iron"], kt)
        D.tube("j_pole", [Vector((0, 0, 0.55)), Vector((0, 0, 1.4)), Vector((0, 0, 2.45))], 0.022, m["smoke"], kt)
        D.loft("j_fish", [[(x, C(a) * w * 0.35, 0.72 + S(a) * w) for a in [2 * PI * i / 20 for i in range(20)]] for x, w in ((-0.17, 0.050), (-0.13, 0.018), (-0.06, 0.042), (0.03, 0.052), (0.11, 0.036), (0.15, 0.010))], m["smokex"], kt)
        self.fire = bpy.data.objects.new("j_fire", bpy.data.lights.new("j_fire", "POINT"))
        self.fire.data.color, self.fire.data.shadow_soft_size = (1.0, 0.44, 0.14), 0.10
        self.fire.location = (hx, hy, 0.135)
        sc.collection.objects.link(self.fire)
        self.back = bpy.data.objects.new("j_pass", bpy.data.lights.new("j_pass", "AREA"))
        self.back.data.size, self.back.data.color = 0.9, (1.0, 0.70, 0.40)
        self.back.matrix_world = tr((0, YF + 1.1, 1.9)) @ (Vector((0, -1, -0.55)).to_track_quat("-Z", "Y").to_matrix().to_4x4())
        self.back.visible_camera = False
        sc.collection.objects.link(self.back)

    def set(self, t, door=0.0, fire=1.0, blue=1.0, hall=0.0):
        """door: 0 shut, 1 both screens open."""
        for s, e in zip((-1, 1), self.slide):
            e.location.x = s * (0.4425 + 0.80 * door)
        fl = 1 + 0.10 * S(9.1 * t) * S(3.7 * t + 1) + 0.06 * S(23 * t)
        self.fire.data.energy = 17 * fire * fl
        self.m["coalk"].inputs["Emission Strength"].default_value = 6.0 * (0.4 + 0.6 * fire) * fl
        self.m["shojik"].inputs["Emission Strength"].default_value = 0.20 * blue
        self.back.data.energy = 60 * hall


# ---------------------------------------------------------------- things
class Tray:
    """A lacquered tray with rice cakes; and one large cake on a board that is cut in six."""

    def __init__(self, m):
        r = self.root = H.empty("t_root")
        w, d = 0.21, 0.145
        V.box("t_tray", (0, 0, 0.006), (2 * w, 2 * d, 0.010), m["traym"], 0.003).parent = r
        for c, s in (((0, d, 0.020), (2 * w, 0.010, 0.030)), ((0, -d, 0.020), (2 * w, 0.010, 0.030)), ((w, 0, 0.020), (0.010, 2 * d, 0.030)), ((-w, 0, 0.020), (0.010, 2 * d, 0.030))):
            V.box("t_rim", c, s, m["traym"], 0.003).parent = r
        for k, (x, y, z) in enumerate(((-0.125, 0.060, 0), (0.0, 0.062, 0), (0.125, 0.058, 0), (-0.125, -0.062, 0), (0.0, -0.060, 0), (0.125, -0.062, 0), (-0.060, 0.0, 1), (0.066, 0.004, 1))):
            z0 = 0.012 + 0.042 * z
            D.loft("t_mochi", [[(x + C(a) * q, y + S(a) * q, z0 + h) for a in [2 * PI * i / 40 for i in range(40)]] for h, q in ((0.0, 0.040), (0.004, 0.050), (0.018, 0.056), (0.032, 0.050), (0.041, 0.034), (0.044, 0.010))], m["mochi"], r)
        b = self.board = H.empty("t_board")
        V.box("t_plank", (0, 0, 0.014), (0.40, 0.34, 0.028), m["hinoki"], 0.004).parent = b
        self.cut = []
        R_ = 0.115
        for k in range(6):
            e = H.empty("t_wedge", b, (0, 0, 0.0285))
            a0, a1 = k * PI / 3, (k + 1) * PI / 3
            pl = lambda q: [(0.0, 0.0)] + [(C(a) * q, S(a) * q) for a in np.linspace(a0, a1, 15)]    # noqa: E731
            rows = [[(x, y, h) for x, y in pl(q)] for h, q in ((0.0, R_ * 0.93), (0.006, R_), (0.028, R_ * 1.015), (0.042, R_ * 0.97), (0.050, R_ * 0.88))]
            o = D.loft("t_wed", rows, m["mochi"], e)
            for p in o.data.polygons:
                p.use_smooth = False
            self.cut.append((e, (a0 + a1) / 2))
        n = self.knife = H.empty("t_knife")
        D.loft("t_blade", [[(x, y, z) for y, z in ((0.0, 0.0), (0.0013, 0.012), (0.0018, h), (-0.0018, h), (-0.0013, 0.012))] for x, h in ((-0.20, 0.006), (-0.17, 0.030), (-0.10, 0.044), (0.0, 0.046))], m["knife"], n)
        D.loft("t_grip", [[(x, C(a) * 0.011, 0.030 + S(a) * 0.015) for a in [2 * PI * i / 20 for i in range(20)]] for x in (0.0, 0.004, 0.115, 0.120)], m["hinoki"], n)
        self.set()

    def set(self, M=None, board=None, knife=None, open_=0.0, gone=()):
        self.root.matrix_world = M if M is not None else FAR
        self.board.matrix_world = board if board is not None else FAR
        self.knife.matrix_world = knife if knife is not None else FAR
        for k, (e, a) in enumerate(self.cut):
            e.location = (C(a) * 0.020 * open_, S(a) * 0.020 * open_, 0.0285 if k not in gone else -60)


def temari(m):
    """A thread ball: wound threads in four colours."""
    e = H.empty("b_ball")
    r = 0.062
    A.ball("b_core", (0, 0, 0), (r,) * 3, m["thread"][0], e, 48)
    for k in range(3):                                          # chrysanthemums of thread round the poles and the belt
        for q in range(8):
            a = 2 * PI * q / 8 + 0.2 * k
            lines = []
            for w in np.linspace(-0.10, 0.10, 7):
                P = []
                for u in np.linspace(0, 1, 17):
                    b = 0.10 + 1.16 * u
                    az = a + (0.36 * S(PI * u) + w)
                    v = Vector((C(az) * S(b), S(az) * S(b), C(b)))
                    P.append(tuple((v if k == 0 else Vector((v.x, v.y, -v.z))) * (r + 0.0014)))
                lines.append(P)
            if k < 2:
                E.tubes("b_thr", lines, 0.0016, m["thread"][1 + (q + k) % 3], e)
    E.tubes("b_belt", [[(C(a) * (r + 0.0016), S(a) * (r + 0.0016), z) for a in np.linspace(0, 2 * PI, 65)] for z in np.linspace(-0.007, 0.007, 6)], 0.0016, m["thread"][3], e)
    return e


def bales(m, at):
    """Rice bales in a pyramid."""
    x0, y0 = at
    out = []

    def bale(x, y, z, s):
        e = H.empty("s_bale", None, (x, y, z))
        rg = random.Random(s)
        rows = []
        for j in range(40):
            u = -1 + 2 * j / 39
            q = 0.205 * (1 - 0.10 * abs(u) ** 3) * (0.86 if abs(u) > 0.97 else 1) - 0.010 * sum(math.exp(-((u - c) / 0.035) ** 2) for c in (-0.72, -0.36, 0.0, 0.36, 0.72))
            rows.append([(0.36 * u, C(a) * q * (1 + 0.03 * noise.noise((u * 3 + s, C(a) * 3, S(a) * 3))), S(a) * q * (1 + 0.03 * noise.noise((u * 3, C(a) * 3 + s, S(a) * 3)))) for a in [2 * PI * i / 60 for i in range(60)]])
        D.loft("s_straw", rows, m["bale"], e)
        E.tubes("s_rope", [[(0.36 * c + 0.004 * S(4 * a) + d, C(a) * 0.202, S(a) * 0.202) for a in np.linspace(0, 2 * PI, 41)] for c in (-0.72, -0.36, 0.0, 0.36, 0.72) for d in (-0.008, 0.008)], 0.0085, m["rope2"], e)
        for s_ in (-1, 1):
            E.tubes("s_end", [[(s_ * (0.362 + 0.004 * q), C(a + 0.5 * q) * 0.03 * q, S(a + 0.5 * q) * 0.03 * q) for q in np.linspace(0.2, 5.6, 10)] for a in np.linspace(0, 2 * PI, 9)[:-1]], 0.006, m["rope2"], e)
        e.rotation_euler.x = rg.uniform(0, 3)
        out.append(e)
    r = 0.200
    for lv, n in enumerate((4, 3, 2, 1)):
        for k in range(n):
            bale(x0, y0 + (k - (n - 1) / 2) * 2 * r, r + lv * r * 1.735, lv * 7 + k)
    return out


class Photo:
    """The old photograph, front and back."""

    def __init__(self, m):
        e = self.root = H.empty("p_root")
        w, h = self.w, self.h = 0.156, 0.112

        def tex(nm, f):
            q = bpy.data.materials.new(nm)
            q.use_nodes = True
            nt = q.node_tree
            bs = nt.nodes["Principled BSDF"].inputs
            im = nt.nodes.new("ShaderNodeTexImage")
            p = OUT / f
            if p.exists():
                im.image = bpy.data.images.load(str(p), check_existing=True)
            uv = nt.nodes.new("ShaderNodeUVMap")
            uv.uv_map = "uv"
            nt.links.new(uv.outputs[0], im.inputs[0]), nt.links.new(im.outputs[0], bs["Base Color"])
            bs["Roughness"].default_value, bs["Specular IOR Level"].default_value = 0.42, 0.30
            return q
        n = 14
        for nm, f, z, s in (("p_front", "iwate_photo.jpg", 0.0006, 1), ("p_back", "iwate_back.jpg", -0.0006, -1)):
            vs, fs, uvs = [], [], []
            for j in range(n):
                for i in range(n):
                    u, v = i / (n - 1), j / (n - 1)
                    curl = 0.006 * (2 * u - 1) ** 2 + 0.003 * (2 * v - 1) ** 2 * (2 * u - 1) + 0.004 * max(0, u + v - 1.6)
                    vs.append(((u - 0.5) * w, (v - 0.5) * h, curl + z))
            for j in range(n - 1):
                for i in range(n - 1):
                    q = (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i)
                    fs.append(q if s > 0 else q[::-1])
            o = E.solid(nm, vs, fs, tex(nm + "m", f), e)
            uv = o.data.uv_layers.new(name="uv")
            for l_ in o.data.loops:
                u, v = l_.vertex_index % n / (n - 1), l_.vertex_index // n / (n - 1)
                uv.data[l_.index].uv = (u, v) if s > 0 else (1 - u, v)

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


# ---------------------------------------------------------------- the house and the yard
def ground(x, y):
    """Deep snow: drifts, a trodden path to the door."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = HY - y                                                   # metres in front of the house
    z = 0.10 * np.sin(x * 0.45 + 0.6 * np.sin(d * 0.31)) * np.sin(d * 0.52 + 1.0) + 0.05 * np.sin(x * 1.3 + d * 0.9)
    k = np.clip((np.abs(x - HX) - 0.75) / 1.1, 0, 1)
    k = k * k * (3 - 2 * k)
    yard = np.clip((d - 5.4) / 3.0, 0, 1)                        # the yard near the house is trodden
    z = 0.10 + (z + 0.40) * np.maximum(k * (0.35 + 0.65 * np.clip((np.abs(x - HX) - 2.6) / 1.6, 0, 1)), 0.0) * (0.75 + 0.45 * yard)
    return z


class House:
    """The farmhouse: dark timber, paper windows, a door of two screens, a thatched roof under a metre of snow. set(...) switches it off, breaks it, or brings it to today."""

    def __init__(self, m, sc, rng):
        self.m = m
        b = V.box
        w, h, y = 7.6, 2.30, HY
        b("h_body", (HX, y + 3.3, h / 2 + FL), (w, 3.4, h), m["plas"], 0.0)
        for s in (-1, 1):                                       # the front wall, open where the door is
            b("h_wall", (HX + s * (w / 4 + 0.27), y + 0.08, h / 2 + FL), (w / 2 - 0.54, 0.10, h), m["plas"], 0.0)
            b("h_inner", (HX + s * 1.25, y + 0.95, h / 2 + FL), (0.05, 1.70, h), m["dark"], 0.0), b("h_side", (HX + s * w / 2, y + 1.6, h / 2 + FL), (0.10, 3.2, h), m["plas"], 0.0)
        b("h_innerb", (HX, y + 1.75, h / 2 + FL), (2.5, 0.05, h), m["dark"], 0.0), b("h_innert", (HX, y + 0.95, FL + 2.02), (2.5, 1.7, 0.05), m["dark"], 0.0), b("h_innerf", (HX, y + 0.95, FL - 0.03), (2.5, 1.75, 0.06), m["wallx"], 0.0)
        b("h_over", (HX, y + 0.08, FL + 2.08), (1.10, 0.10, 0.46), m["plas"], 0.0)
        xs = [HX - w / 2 + i * w / 7 for i in range(8)]
        for x in xs:
            b("h_post", (x, y - 0.005, h / 2 + FL - 0.02), (0.13, 0.13, h + 0.1), m["wall"])
        for z in (FL + 0.05, FL + 1.90, FL + 2.26):
            for q in ((-1, 1) if z < 1 else (0,)):
                b("h_beam", (HX + q * (w / 4 + 0.27), y - 0.02, z), ((w / 2 - 0.54) if q else w + 0.1, 0.12, 0.12), m["wallx"])
        for i in (0, 6):
            for z in (0.62, 1.02, 1.42):
                b("h_board", ((xs[i] + xs[i + 1]) / 2, y + 0.018, FL + z), (0.96, 0.03, 0.05), m["wallx"], 0.003)
        for i in (1, 2, 4, 5):                                   # paper windows between the posts
            cx = (xs[i] + xs[i + 1]) / 2
            mt = m["win"] if i in (1, 4) else m["win2"]
            b("h_paper", (cx, y + 0.020, FL + 0.98), (0.94, 0.012, 1.74), mt, 0.0)
            for k in range(1, 5):
                b("h_lat", (cx - 0.47 + k * 0.188, y + 0.004, FL + 0.98), (0.016, 0.022, 1.74), m["wall"], 0.002)
            for k in range(1, 8):
                b("h_lat", (cx, y + 0.004, FL + 0.11 + k * 0.2175), (0.94, 0.022, 0.014), m["wallx"], 0.002)
        # the door: two screens on one track
        self.door = [_lat("h_door", (HX + s * 0.262, y + (0.030 if s < 0 else -0.004), FL + 0.115), 0.535, 1.72, dict(m, smoke=m["wall"], smokex=m["wallx"]), m["win"], None, 3, 6, 0.26) for s in (-1, 1)]
        b("h_sill", (HX, y - 0.02, FL + 0.085), (1.10, 0.16, 0.05), m["wallx"])
        b("h_deck", (HX, y - 0.46, FL + 0.010), (w * 0.98, 0.80, 0.055), m["wallx"])
        for i in range(8):
            b("h_leg", (HX - w / 2 + 0.3 + i * (w - 0.6) / 7, y - 0.76, FL / 2 - 0.02), (0.09, 0.09, FL), m["wall"])
        st = D.put(D.rock_mesh(random.Random(8), m["stone"], 0.14), HX, y - 1.16, 0.20, (0.62, 0.27, 0.72), 0.05)
        st.name = "h_step"
        for s in (-1, 1):                                       # snow lies on the ends of the veranda
            V.grid("h_decksnow", 60, 14, lambda u, v, s=s: (HX + s * (1.05 + 2.72 * u), y - 0.86 + 0.80 * v, FL + 0.030 + 0.16 * np.minimum(1, u * 5) * (1 - 0.75 * v) * np.minimum(1, (v + 0.02) * 9) * (1 + 0.35 * V.nz(u * 7, v * 2, 1.0, 3 * s))), m["snowm"])
        # the roof
        prof = [(2.30, 1.06, 1.04), (2.52, 1.20, 1.25), (2.66, 1.18, 1.22), (3.6, 0.86, 0.86), (4.6, 0.52, 0.44), (5.25, 0.36, 0.10), (5.4, 0.30, 0.03)]
        sprof = [(2.56, 1.205, 1.262), (2.60, 1.250, 1.320), (2.74, 1.262, 1.335), (2.92, 1.225, 1.290), (3.25, 1.105, 1.145), (3.80, 0.905, 0.900), (4.30, 0.735, 0.690), (4.85, 0.560, 0.450), (5.35, 0.445, 0.240), (5.62, 0.390, 0.130), (5.74, 0.300, 0.055), (5.76, 0.22, 0.01)]
        cy = y + 2.6

        def shell(pr, n, jag, wob, fine):
            pr = [tuple(q) for q in pr]
            if fine > 1:
                z_ = np.array([q[0] for q in pr])
                i_ = np.linspace(0, len(pr) - 1, (len(pr) - 1) * fine + 1)
                pr = [tuple(float(np.interp(i, range(len(pr)), [q[c] for q in pr])) for c in range(3)) for i in i_]
                del z_
            rows = []
            for z, kx, ky in pr:
                row = []
                for i in range(n):
                    t = i / n * 4
                    sd, u = int(t), t - int(t)
                    c = [(-1 + 2 * u, -1), (1, -1 + 2 * u), (1 - 2 * u, 1), (-1, 1 - 2 * u)][sd]
                    p = max(abs(c[0]), abs(c[1]))
                    rn = (abs(c[0]) ** 9 + abs(c[1]) ** 9) ** (1 / 9)   # corners a little round
                    c = (c[0] * p / rn, c[1] * p / rn)
                    row.append((HX + c[0] * (w / 2 * kx + jag * noise.noise((i * 0.7, z * 3, 1))), cy + c[1] * (2.75 * ky + jag * noise.noise((i * 0.7, z * 3, 7))), z + 0.26 + wob * noise.noise((c[0] * 5, c[1] * 5, z * 1.4))))
                rows.append(row)
            return rows
        self.roof = [D.loft("h_roof", shell(prof, 240, 0.05, 0.04, 3), m["thatch"], None), D.loft("h_roofsnow", shell(sprof, 360, 0.015, 0.13, 5), m["snowm"], None, cap=True)]
        rows = []
        bm = bmesh.new()
        for _ in range(4200):
            x = HX + rng.uniform(-1, 1) * w / 2 * 1.18
            yy = cy - 2.75 * 1.24 + rng.uniform(-0.05, 0.22)
            L = rng.uniform(0.08, 0.22)
            d = Vector((rng.gauss(0, 0.10), rng.gauss(-0.10, 0.10), -1)).normalized()
            a, s = Vector((x, yy, 2.76 + rng.uniform(-0.04, 0.03))), Vector((0.006, 0, 0))
            bm.faces.new([bm.verts.new(a - s), bm.verts.new(a + s), bm.verts.new(a + d * L)])
        self.roof.append(D.obj("h_fringe", bm, m["thatch"], shade=False))
        ice = D.mat("h_ice", (0.42, 0.50, 0.58), 0.10)
        BI.air(ice, AIR, 0.9)
        L_ = []
        for k in range(46):                                     # icicles
            x = HX + rng.uniform(-1, 1) * w / 2 * 1.12
            q = rng.uniform(0.08, 0.34)
            L_.append((x, cy - 2.75 * 1.285, 2.80, q))
        for x, yy, z, q in L_:
            self.roof.append(D.loft("h_icicle", [[(x + C(a) * r_, yy + S(a) * r_, z - q * u) for a in [2 * PI * i / 8 for i in range(8)]] for u, r_ in ((0, 0.016), (0.4, 0.011), (0.8, 0.005), (1.0, 0.001))], ice, None))
        self.sag = []
        for o in self.roof:                                      # what happens to a house nobody lives in
            o.shape_key_add(name="Basis")
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3).copy()
            q = np.exp(-((v[:, 0] - HX - 0.9) / 1.25) ** 2)
            up = np.clip((v[:, 2] - 2.5) / 3.2, 0, 1)
            v[:, 2] -= q * (0.25 + 2.3 * up ** 1.1) * (0.6 + 0.4 * np.clip((v[:, 2] - 2.4) / 0.8, 0, 1))
            v[:, 0] -= (v[:, 0] - HX - 0.9) * 0.10 * up
            k = o.shape_key_add(name="sag")
            k.data.foreach_set("co", v.ravel())
            self.sag.append(k)
        lt = self.glow = bpy.data.objects.new("h_glow", bpy.data.lights.new("h_glow", "AREA"))
        lt.data.shape, lt.data.size, lt.data.size_y, lt.data.color = "RECTANGLE", 5.5, 1.2, (1.0, 0.58, 0.26)
        lt.location, lt.rotation_euler = (HX, y - 0.10, FL + 1.0), (math.radians(-78), 0, 0)
        lt.visible_camera = False
        sc.collection.objects.link(lt)
        # today: a wire on a pole, a lamp, a dish on the wall
        n0 = set(bpy.data.objects)
        px, py = HX + 3.35, y - 3.1
        D.loft("n_pole", [[(px + C(a) * q, py + S(a) * q, z) for a in [2 * PI * i / 24 for i in range(24)]] for z, q in ((0, 0.13), (7.5, 0.095))], m["polem"], None)
        for z in (6.9, 6.4):
            b("n_arm", (px, py, z), (1.3, 0.07, 0.07), m["polem"])
            for q in (-0.55, 0.0, 0.55):
                P = [Vector((px + q + (u * 26 - 13) * 0.94, py + (u * 26 - 13) * 0.10 - 2.0 * (u - 0.5), z + 0.10 + 1.1 * (2 * u - 1) ** 2 - 0.0)) for u in np.linspace(0, 1, 12)]
                E.tubes("n_wire", [[tuple(p) for p in P]], 0.010, m["wire"])
        E.tubes("n_wire", [[(px + (HX + 2.4 - px) * u, py + (y - 0.35 - py) * u, 6.2 + (3.0 - 6.2) * u - 0.7 * S(PI * u)) for u in np.linspace(0, 1, 12)]], 0.010, m["wire"])
        D.tube("n_lamparm", [Vector((px, py, 4.6)), Vector((px - 0.5, py + 0.1, 4.85)), Vector((px - 0.95, py + 0.15, 4.75))], 0.025, m["polem"], None)
        A.ball("n_shade", (px - 1.0, py + 0.15, 4.72), (0.17, 0.17, 0.07), m["polem"], None, 24), A.ball("n_bulb", (px - 1.0, py + 0.15, 4.66), (0.085,) * 3, m["bulb"], None, 20)
        D.loft("n_dish", [[(HX + 3.0 + C(a) * q * 0.30, y - 0.20 - 0.10 * (1 - q * q), FL + 1.62 + S(a) * q * 0.33) for a in [2 * PI * i / 36 for i in range(36)]] for q in (0.05, 0.4, 0.7, 0.9, 1.0)], m["dish"], None, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.01
        D.tube("n_dishl", [Vector((HX + 3.0, y - 0.22, FL + 1.32)), Vector((HX + 3.0, y - 0.45, FL + 1.38)), Vector((HX + 3.0, y - 0.58, FL + 1.55))], 0.012, m["polem"], None)
        self.now = [o for o in bpy.data.objects if o not in n0]
        li = self.street = bpy.data.objects.new("n_light", bpy.data.lights.new("n_light", "POINT"))
        li.data.color, li.data.shadow_soft_size, li.location = (0.80, 0.92, 1.0), 0.10, (px - 1.0, py + 0.15, 4.52)
        sc.collection.objects.link(li)

    def set(self, win=1.0, win2=None, glow=None, sag=0.0, door=0.0, now=False, lamp=0.0, shown=True):
        win2 = win if win2 is None else win2
        self.m["wink"].inputs["Emission Strength"].default_value, self.m["win2k"].inputs["Emission Strength"].default_value = 1.6 * win + 0.004, 1.6 * win2 + 0.004
        for k, v in ((self.m["wink"], win), (self.m["win2k"], win2)):
            k.inputs["Base Color"].default_value = (0.30, 0.27, 0.22, 1)
        self.glow.data.energy = 34 * ((win + win2) / 2 if glow is None else glow)
        for k in self.sag:
            k.value = sag
        self.door[1].location.x = HX + 0.262 - 0.0 * door
        self.door[0].location.x = HX - 0.262
        self.door[1].location.x = HX + 0.262 + 0.50 * door
        for o in self.now:
            o.hide_render = o.hide_viewport = not now
        self.street.data.energy = 130 * lamp if now else 0
        self.m["bulbk"].inputs["Emission Strength"].default_value = 9 * lamp


class Yard:
    """Snow, cedars, a jizo buried to the shoulders, footprints that come one by one."""

    def __init__(self, m, rng):
        def patch(name, x0, x1, y0, y1, nx, ny, fine=0.0):
            def f(u, v):
                x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
                z = ground(x, y) + 0.030 * V.nz(x, y, 1.3) + 0.010 * V.nz(x, y, 5.0, 3)
                p = np.exp(-(((x - HX + 0.12 * np.sin(y * 1.7)) / 0.30) ** 2)) * (y < HY - 1.3) * fine
                z = z - 0.035 * p + 0.028 * p * V.nz(x, y, 7.0, 9)      # many feet have gone along the middle
                return x, y, z - 0.6 * ((np.abs(x - HX) < 3.85) & (y > HY - 0.02))
            return V.grid(name, nx, ny, f, m["snowm"])
        patch("yd_snow", -9, 9, HY - 17, HY + 1.0, 300, 300, 1.0)
        V.grid("yd_snowfar", 90, 90, lambda u, v: (-90 + 180 * u, HY - 80 + 180 * v, 0.20 + 0.5 * V.nz(-90 + 180 * u, HY - 80 + 180 * v, 0.06) - 3.0 * ((np.abs(-90 + 180 * u) < 8.0) & (HY - 80 + 180 * v > HY - 16) & (HY - 80 + 180 * v < HY + 0.2)) + 9 * np.clip((180 * v - 80 - 22) / 60, 0, 1) ** 1.2), m["snowm"])
        kinds = []
        for s in range(4):                                       # cedars, heavy with snow
            rg = random.Random(s)
            rows = []
            H_ = 1.0
            for j in range(64):
                u = j / 63
                tier = (u * 11 + 0.3 * s) % 1.0
                q = 0.215 * (1 - u) ** 0.85 * (1.12 - 0.62 * tier) + 0.004
                rows.append([(C(a) * q * (1 + 0.30 * noise.noise((C(a) * 3.2 + s, S(a) * 3.2, u * 14))), S(a) * q * (1 + 0.30 * noise.noise((C(a) * 3.2, S(a) * 3.2 + s, u * 14))), 0.06 + H_ * u + (0.030 * tier - 0.020) * (1 - u) + 0.012 * noise.noise((C(a) * 6, S(a) * 6, u * 30))) for a in [2 * PI * i / 72 for i in range(72)]])
            o = D.loft("yd_cedar0", rows, m["cedar"], None)
            kinds.append(o.data)
            bpy.data.objects.remove(o)
            del rg
        for _ in range(230):
            a = rng.uniform(0, 1)
            x = rng.uniform(-38, 38)
            y = HY + rng.uniform(8, 42) if a < 0.62 else HY - rng.uniform(1, 34)
            if a >= 0.62:
                x = math.copysign(rng.uniform(6.5, 30), x)
            h = rng.uniform(6.5, 13)
            o = bpy.data.objects.new("yd_cedar", rng.choice(kinds))
            o.location, o.scale, o.rotation_euler = (x, y, -0.2 + 9 * max(0.0, min(1.0, (y - HY - 22) / 60)) ** 1.2), (h * 0.9, h * 0.9, h), (0, 0, rng.uniform(0, 6))
            bpy.context.scene.collection.objects.link(o)
        # the wayside jizo, buried to its shoulders, a red bib
        n0 = set(bpy.data.objects)
        self.jizo = (HX - 1.30, HY - 8.6)
        jx, jy = self.jizo
        jz = float(ground(jx, jy))
        V.jizo(jx, jy, 0.35, rng, 1.35)
        for o in [o for o in bpy.data.objects if o not in n0]:
            if o.parent is None:
                o.location.z += jz - 0.44
        A.ball("yd_jcap", (jx, jy, jz + 0.60), (0.150, 0.150, 0.085), m["snowm"], None, 24)
        self.prints = []                                        # small bare feet
        for k in range(15):
            y = HY - 1.62 - 0.40 * k
            x = HX + 0.02 + (0.062 if k % 2 else -0.062) + 0.10 * S(k * 0.55)
            z = float(ground(x, y)) - 0.030
            e = H.empty("yd_print", None, (x, y, z))
            s = 1 if k % 2 else -1
            for c, r_ in [((0, 0.045, 0), (0.030, 0.036, 0.0075)), ((s * -0.003, -0.030, 0), (0.036, 0.042, 0.0075))] + [((s * (0.028 - 0.0145 * q), -0.086 - 0.010 * S(q * 0.9), 0), (0.0085 - 0.0010 * q, 0.0105 - 0.001 * q, 0.0065)) for q in range(5)]:
                A.ball("yd_foot", c, r_, m["print"], e, 16)
            self.prints.append((e, z))
        self.set(0)

    def set(self, steps=0.0):
        for k, (e, z) in enumerate(self.prints):
            e.location.z = z if k < steps else -60


def ink_back(path):
    """The back of the photograph: five names, a year, in ink."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    r = np.random.default_rng(4)
    W_, H_ = 1248, 896
    a = np.full((H_, W_, 3), (214, 196, 158), float)
    lo = np.asarray(Image.fromarray((r.random((14, 20)) * 255).astype(np.uint8)).resize((W_, H_), Image.BICUBIC), float) / 255 - 0.5
    a += lo[..., None] * 34 + r.normal(size=(H_, W_, 1)) * 5
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    F = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", n)    # noqa: E731
    ink = Image.new("L", (W_, H_), 0)

    def col(txt, x, y, n):
        for ch in txt:
            t = Image.new("L", (n * 2, n * 2), 0)
            ImageDraw.Draw(t).text((n // 2, n // 2), ch, font=F(n), fill=255, stroke_width=2, stroke_fill=255)
            t = t.rotate(r.uniform(-4, 4), Image.BICUBIC).transform(t.size, Image.AFFINE, (1, 0.10, -n * 0.10, 0.03, 1, 0), Image.BICUBIC)
            ink.paste(t, (int(x - n // 2 + r.uniform(-4, 4)), int(y - n // 2)), t)
            y += n * 1.06
    col("昭和十年冬", 1090, 120, 74)
    for k, nm in enumerate(("太郎", "ハナ", "二郎", "キヨ", "サチ")):
        col(nm, 880 - 165 * k, 250, 128)
    ink = ink.filter(ImageFilter.GaussianBlur(1.6))
    k = np.asarray(ink, float)[..., None] / 255 * (0.80 + 0.25 * lo[..., None])
    a = np.asarray(im, float) * (1 - np.clip(k, 0, 1)) + np.array((38, 30, 34)) * np.clip(k, 0, 1)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=92)

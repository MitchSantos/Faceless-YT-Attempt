"""A beach in Hawaii at night: black sand, the old path from the mountain to the sea, a tent in the middle of it, the Night Marchers, and somebody's grandmother.
The path runs along Y: the mountain is at +Y, the sea at -Y. Everybody walks toward -Y."""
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
import den as DN
import detail as D
import eire as E
import hag as H
import hunan as HU
import rider as R
import timber as W
import umi as U
import village as V

C, S, PI = math.cos, math.sin, math.pi
FAR = B.FAR = R.FAR = Matrix.Translation((0, -450, -80))             # out of sight: under the sea, because we look out over it
tr, rot = Matrix.Translation, Matrix.Rotation
OUT = Path(__file__).resolve().parents[2] / "assets/horror"
AIR = 0.020
SEA = -0.34
WX = -0.55                                                      # where they walk
LX, LY = 0.78, 3.55                                             # where you lie: the middle of the head
CK = 1.12                                                       # how big you are
fam = W.fam


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def height(x, y):
    """The beach: flat on the path, dunes beside it, down into the sea."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = -0.060 * np.maximum(0, -y - 5.2) - 0.22 * np.maximum(0, -y - 11.0) + 0.030 * np.maximum(0, y - 14)
    k = np.clip((np.abs(x) - 1.8) / 4.0, 0, 1) * np.clip((y + 7) / 5, 0, 1)
    return z + k * (0.16 * np.sin(x * 0.55 + 0.4 * np.sin(y * 0.3)) * np.sin(y * 0.42 + 1.0) + 0.10 * np.clip(np.abs(x) - 3, 0, 9) * 0.35)


# ---------------------------------------------------------------- materials
def _feathers(name, a, b, c):
    """Thousands of small feathers: rows of points in two colours, a dark hem. Uses the attribute "uv": round the body, down the back."""
    m = D.mat(name, a, 0.62, tuple(q * 0.72 for q in a), 140, 0.7)
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    bs = nt.nodes["Principled BSDF"]
    src = bs.inputs["Base Color"].links[0].from_socket
    at, sp = N("ShaderNodeAttribute"), N("ShaderNodeSeparateXYZ")
    at.attribute_name = "puv"
    ln(at.outputs["Vector"], sp.inputs[0])

    def mth(op, x, y=None):
        n = N("ShaderNodeMath")
        n.operation = op
        for k, q in enumerate((x, y)):
            if q is None:
                continue
            if isinstance(q, (int, float)):
                n.inputs[k].default_value = q
            else:
                ln(q, n.inputs[k])
        return n.outputs[0]
    u, v = sp.outputs["X"], sp.outputs["Y"]
    tri = mth("ABSOLUTE", mth("SUBTRACT", mth("FRACT", mth("MULTIPLY", u, 7.0)), 0.5))
    fr = mth("FRACT", mth("MULTIPLY", v, 2.6))
    big = mth("LESS_THAN", mth("ADD", mth("MULTIPLY", tri, 1.30), 0.10), fr)
    thin = mth("LESS_THAN", mth("ABSOLUTE", mth("SUBTRACT", mth("ADD", mth("MULTIPLY", tri, 1.30), 0.10), fr)), 0.055)
    hem = mth("GREATER_THAN", v, 0.945)
    for f, col in ((big, b), (thin, c), (hem, c)):
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        ln(f, mx.inputs["Factor"]), ln(src, mx.inputs["A"])
        mx.inputs["B"].default_value = (*col, 1)
        src = mx.outputs["Result"]
    ln(src, bs.inputs["Base Color"])
    return m


def _print():
    """Cotton with coral hibiscus and blue-green leaves on cream. The picture is made once and kept."""
    f = OUT / "tutu_print.png"
    n = 640
    if not f.exists():
        from PIL import Image
        yy, xx = np.mgrid[0:n, 0:n].astype(float) / n
        im = np.ones((n, n, 3)) * (0.86, 0.80, 0.68)
        r = np.random.default_rng(12)

        def put(cx, cy, fn, col):
            dx, dy = (xx - cx + 0.5) % 1 - 0.5, (yy - cy + 0.5) % 1 - 0.5
            a = np.clip(fn(dx, dy) * 90, 0, 1)[..., None]
            im[:] = im * (1 - a) + np.array(col) * a

        def leaf(L, w, g):
            def fn(dx, dy):
                x, y = dx * C(g) + dy * S(g), -dx * S(g) + dy * C(g)
                e = w * np.sin(np.pi * np.clip(x / L, 0, 1)) ** 0.8 * (1 - 0.28 * (np.sin(x / L * 34) > 0.55)) - np.abs(y)
                return np.where((x > 0) & (x < L), np.where(np.abs(y) < 0.0035, -1, e), -1)
            return fn

        def flower(q, g):
            return lambda dx, dy: q * (0.50 + 0.50 * np.abs(np.cos(2.5 * (np.arctan2(dy, dx) + g))) ** 0.55) - np.hypot(dx, dy)
        spots = [(0.22, 0.24, 0.135), (0.72, 0.42, 0.150), (0.30, 0.76, 0.145), (0.84, 0.90, 0.105)]
        for x, y, q in spots:
            for k in range(3):
                put(x, y, leaf(q * 1.95, q * 0.36, r.uniform(0, 6.28)), ((0.10, 0.36, 0.36), (0.16, 0.46, 0.42))[k % 2])
        for x, y, q in spots:
            g = r.uniform(0, 6.28)
            put(x, y, flower(q, g), (0.80, 0.20, 0.17))
            put(x, y, flower(q * 0.72, g), (0.88, 0.33, 0.24))
            put(x, y, flower(q * 0.30, g), (0.50, 0.06, 0.09))
            put(x + 0.02, y - 0.02, leaf(q * 0.75, 0.012, g + 0.5), (0.95, 0.75, 0.25))
        Image.fromarray((np.clip(im, 0, 1) * 255).astype("uint8")).save(f)
    m = D.mat("o_print", (0.6, 0.5, 0.4), 0.92, None, 90, 0.35)
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    tc, sx, at, cb, tx = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"), N("ShaderNodeCombineXYZ"), N("ShaderNodeTexImage")
    at.operation = "ARCTAN2"
    m1, m2 = N("ShaderNodeMath"), N("ShaderNodeMath")
    m1.operation = m2.operation = "MULTIPLY"
    m1.inputs[1].default_value, m2.inputs[1].default_value = 4 / (2 * PI), 2.75
    ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["X"], at.inputs[0]), ln(sx.outputs["Y"], at.inputs[1]), ln(at.outputs[0], m1.inputs[0]), ln(sx.outputs["Z"], m2.inputs[0])
    ln(m1.outputs[0], cb.inputs[0]), ln(m2.outputs[0], cb.inputs[1]), ln(cb.outputs[0], tx.inputs["Vector"])
    tx.image = bpy.data.images.load(str(f))
    ln(tx.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def _sand():
    """Black sand: grains, small ripples, glints, and wet where the sea was."""
    m = D.mat("o_sand", (0.046, 0.043, 0.047), 0.72, (0.026, 0.025, 0.029), 5.0)
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    b = nt.nodes["Principled BSDF"]
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    prev = None
    for sc, det, st, ds, sy in ((9.0, 3, 0.55, 0.016, 1.8), (520.0, 1, 0.55, 0.0011, 1.0)):
        mp, no, bp = N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeBump")
        mp.inputs["Scale"].default_value = (1, sy, 1)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = sc, det
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = st, ds
        ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], bp.inputs["Height"])
        if prev:
            ln(prev, bp.inputs["Normal"])
        prev = bp.outputs["Normal"]
    ln(prev, b.inputs["Normal"])
    vo, gt, sx, mr, mx = N("ShaderNodeTexWhiteNoise"), N("ShaderNodeMath"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeMath")
    sn = N("ShaderNodeVectorMath")
    sn.operation, sn.inputs[1].default_value = "SNAP", (0.0016,) * 3
    gt.operation, gt.inputs[1].default_value = "GREATER_THAN", 0.988
    ln(tc.outputs["Object"], sn.inputs[0]), ln(sn.outputs[0], vo.inputs["Vector"]), ln(vo.outputs["Value"], gt.inputs[0])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = -9.6, -7.4, 0.16, 0.74
    ln(tc.outputs["Object"], sx.inputs[0]), ln(sx.outputs["Y"], mr.inputs["Value"])
    mx.operation, mx.inputs[1].default_value = "MULTIPLY_ADD", -0.45
    ln(gt.outputs[0], mx.inputs[0]), ln(mr.outputs[0], mx.inputs[2]), ln(mx.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.42
    return BI.air(m, AIR)


def _canvas(name, col):
    m = D.mat(name, col, 0.9, tuple(q * 0.8 for q in col), 60, 0.25)
    nt = m.node_tree
    b, ou = nt.nodes["Principled BSDF"], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    t, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    t.inputs["Color"].default_value = (*[min(1, q * 1.25) for q in col], 1)
    mx.inputs[0].default_value = 0.62
    nt.links.new(b.outputs[0], mx.inputs[1]), nt.links.new(t.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], ou.inputs["Surface"])
    return m


def _petal():
    m = D.mat("o_petal", (0.86, 0.83, 0.74), 0.45, (0.80, 0.78, 0.70), 60, 0.06)
    nt = m.node_tree
    N, ln = nt.nodes.new, nt.links.new
    tc, le, rp = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath"), N("ShaderNodeValToRGB")
    le.operation = "LENGTH"
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.006, (0.90, 0.36, 0.010, 1), 0.024, (0.86, 0.83, 0.76, 1)
    q = e.new(0.013)
    q.color = (0.92, 0.60, 0.060, 1)
    ln(tc.outputs["Object"], le.inputs[0]), ln(le.outputs["Value"], rp.inputs[0]), ln(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.9, 0.85, 0.75, 1)
    nt.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.02
    return m


def mats():
    m = {**W.mats(), **DN.mats()}
    out = lambda q, k=AIR, most=0.97: BI.air(q, k, most)    # noqa: E731
    m["sand"] = _sand()
    m["lava"] = out(D.mat("o_lava", (0.040, 0.040, 0.042), 0.80, (0.016, 0.016, 0.018), 9, 1.0))
    m["moss"] = out(D.mat("o_moss", (0.050, 0.090, 0.034), 0.95, (0.026, 0.050, 0.020), 26, 0.8))
    m["mount"] = BI.air(D.mat("o_mount", (0.024, 0.058, 0.044), 1.0, (0.010, 0.026, 0.024), 0.16, 0.0), 0.0046, 0.92)
    m["ptrunk"] = out(D.mat("o_ptrunk", (0.150, 0.120, 0.090), 0.9, (0.080, 0.062, 0.046), 16, 0.9))
    m["frond"] = out(BI._leafy(D.mat("o_frond", (0.040, 0.105, 0.036), 0.42, (0.022, 0.062, 0.026), 3.0, 0.2)))
    m["brown"] = D.mat("o_brown", (0.300, 0.158, 0.088), 0.44, (0.225, 0.112, 0.060), 30, 0.10)
    m["brownn"] = D.mat("o_brownn", (0.420, 0.270, 0.190), 0.32, (0.360, 0.220, 0.150), 30)
    m["cape"] = _feathers("o_cape", (0.360, 0.018, 0.014), (0.640, 0.330, 0.018), (0.016, 0.014, 0.014))
    m["crest"] = D.mat("o_crest", (0.640, 0.330, 0.018), 0.62, (0.480, 0.220, 0.012), 190, 0.8)
    m["casque"] = D.mat("o_casque", (0.360, 0.018, 0.014), 0.62, (0.240, 0.012, 0.010), 190, 0.8)
    m["malo"] = D.mat("o_malo", (0.330, 0.170, 0.070), 0.95, (0.200, 0.090, 0.040), 42, 0.5)
    m["koa"] = D.mat("o_koa", (0.120, 0.050, 0.024), 0.34, (0.060, 0.024, 0.012), 16, 0.3)
    m["wrap"] = D.mat("o_wrap", (0.090, 0.066, 0.044), 0.95, (0.030, 0.022, 0.016), 60, 0.9)
    m["tooth"] = D.mat("o_tooth", (0.62, 0.55, 0.42), 0.35, (0.50, 0.42, 0.30), 40)
    m["silver"] = D.mat("o_silver", (0.700, 0.725, 0.750), 0.42, (0.520, 0.540, 0.565), 30)
    m["silver"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.5
    m["cotton"] = _print()
    nt = m["cotton"].node_tree                                  # old cotton, washed often: next to it her face can be read
    p = nt.nodes["Principled BSDF"].inputs["Base Color"]
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Value"].default_value = 0.56
    nt.links.new(p.links[0].from_socket, hs.inputs["Color"]), nt.links.new(hs.outputs["Color"], p)
    m["petal"] = _petal()
    m["hood"] = D.mat("o_hood", (0.060, 0.170, 0.185), 0.97, (0.038, 0.115, 0.130), 130, 0.8)
    m["jean"] = D.mat("o_jean", (0.060, 0.072, 0.105), 0.95, (0.036, 0.044, 0.070), 90, 0.5)
    m["tentc"] = _canvas("o_tentc", (0.520, 0.250, 0.075))
    m["tentf"] = D.mat("o_tentf", (0.050, 0.070, 0.075), 0.9, (0.034, 0.048, 0.052), 60, 0.4)
    m["bag"] = D.mat("o_bag", (0.060, 0.085, 0.160), 0.85, (0.040, 0.060, 0.115), 20, 0.5)
    m["rope2"] = D.mat("o_rope", (0.42, 0.36, 0.26), 0.95)
    m["tear"] = D.mat("o_tear", (0.80, 0.84, 0.86), 0.02)
    m["tear"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
    f = m["flame3"] = U._fire()
    f.name = "o_fire"
    for n in f.node_tree.nodes:
        if n.type == "VALTORGB":
            for q, col in zip(n.color_ramp.elements, ((1.0, 0.46, 0.10, 1), (1.0, 0.62, 0.20, 1), (1.0, 0.30, 0.035, 1), (0.85, 0.070, 0.004, 1))):
                q.color = col
        elif n.type == "EMISSION":
            n.inputs["Strength"].default_value = 8.0
    m["minen2"] = D.mat("o_minen", (0.56, 0.38, 0.30), 0.30)
    return m


# ---------------------------------------------------------------- the beach
def bake(o, name):
    """The mesh as it looks after its modifiers."""
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name = name
    return me


def rock(rng, s=1.0, moss=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    o = Vector([rng.uniform(0, 50) for _ in range(3)])
    sc = Vector((rng.uniform(0.8, 1.25), rng.uniform(0.7, 1.1), rng.uniform(0.5, 0.8)))
    for v in bm.verts:
        p = v.co.copy()
        k = 1 + 0.32 * noise.noise(p * 1.1 + o) + 0.13 * noise.noise(p * 3.1 + o) + 0.05 * noise.noise(p * 8 + o)
        v.co = Vector([a * b for a, b in zip(p * k, sc)]) * s
    return bm


class Beach:
    def __init__(self, m, rng, sc):
        self.m = m
        sg = lambda s, a: np.sign(s) * np.abs(s) ** a    # noqa: E731
        def land(u, v):
            x, y = 90 * sg(2 * u - 1, 2.4), 1.0 + np.where(v < 0.42, -46 * ((0.42 - v) / 0.42) ** 1.9, 96 * ((v - 0.42) / 0.58) ** 2.1)
            return x, y, height(x, y)
        self.sand = V.grid("o_sand", 330, 420, land, m["sand"])
        self.sand.shape_key_add(name="Basis")                   # room for the finer sand
        k = self.dip = self.sand.shape_key_add(name="dip")
        co = np.empty(len(self.sand.data.vertices) * 3, np.float32)
        self.sand.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        q = np.maximum(np.abs(co[:, 0] - LX + 0.265) / 1.065, np.abs(co[:, 1] - LY + 0.15) / 1.60)
        co[:, 2] -= 0.075 * np.clip((0.83 - q) / 0.10, 0, 1)
        k.data.foreach_set("co", co.ravel())
        self.sea = U.sea(m)
        self.water = bpy.data.objects["u_water"]
        self.water.location.z = SEA
        V.grid("o_floor", 2, 2, lambda u, v: (-300 + 600 * u, 60 + 300 * v, -0.2 + 0 * u), m["sand"])
        # the mountains: green walls with folds, like a curtain
        def peak(x, y):
            x, y = np.asarray(x, float), np.asarray(y, float)
            top = 47 + 13 * np.sin(x * 0.028 + 0.8) + 7 * np.sin(x * 0.071 + 2) + 3 * np.sin(x * 0.19)
            p = np.clip((y - 74) / 62, 0, 1)
            fold = np.abs(np.sin(x * 0.115 + 0.55 * np.sin(x * 0.043) + 0.25 * np.sin(y * 0.09)))
            fine = np.abs(np.sin(x * 0.41 + 0.6 * np.sin(x * 0.13 + y * 0.05)))
            return top * p ** 1.55 * (1 - 0.34 * fold * (1 - p) ** 0.4 * p ** 0.2) - 2.4 * fine * p * (1 - 0.6 * p) - 1.0
        self.peak = peak
        V.grid("o_mount", 420, 90, lambda u, v: (-190 + 380 * u, 70 + 72 * v, peak(-190 + 380 * u, 70 + 72 * v)), m["mount"])
        self.trees = []
        me = [B.palm_mesh(random.Random(k), (m["ptrunk"], m["frond"]), h, ln) for k, h, ln in ((3, 7.4, 1.5), (5, 8.8, -1.1), (8, 6.3, 2.0))]
        for k, (x, y, a, s) in enumerate(((-3.6, 7.5, 2.4, 1.0), (4.1, 9.2, 0.4, 0.95), (-5.6, 11.5, 0.8, 1.1), (6.8, 5.4, 5.6, 1.05), (-2.9, 15.5, 3.4, 0.9), (3.0, 17.0, 5.2, 1.05), (-8.2, 6.4, 1.6, 1.0), (8.8, 12.6, 2.9, 1.1),
                                          (-6.4, 19, 4.0, 1.0), (5.4, 21.5, 0.9, 1.0), (-3.4, 24, 5.0, 1.1), (3.6, 27.5, 2.0, 1.1), (-10.5, 14, 2.2, 1.2), (11.5, 18, 4.4, 1.15), (-7.6, 0.6, 2.9, 0.9), (9.6, 0.2, 0.3, 0.92), (-13, 24, 0.2, 1.2), (13.5, 26, 3, 1.2), (0.8, 33, 2, 1.15), (-1.9, 38, 4, 1.2))):
            o = bpy.data.objects.new("o_palm", me[k % 3])
            sc.collection.objects.link(o)
            o.matrix_world = tr((x, y, float(height(x, y)) - 0.10)) @ rot(a, 4, "Z") @ Matrix.Scale(s, 4)
            self.trees.append(o)
        bn = [B.banana_mesh(random.Random(k), (m["ptrunk"], m["frond"]), 1.7) for k in (2, 9)]
        for k in range(26):
            sd = rng.choice((-1, 1))
            y = rng.uniform(8, 32)
            x = sd * (2.3 + rng.random() ** 1.4 * 9)
            o = bpy.data.objects.new("o_bush", bn[k % 2])
            sc.collection.objects.link(o)
            o.matrix_world = tr((x, y, float(height(x, y)) - 0.05)) @ rot(rng.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(rng.uniform(0.55, 1.05), 4)
            self.trees.append(o)
        rk = []
        for k in range(5):
            bm = rock(random.Random(k + 40))
            o = D.obj("o_rock", bm, m["lava"], None)
            o.matrix_world = FAR
            rk.append(o.data)
        def stone(x, y, s, z=0.0):
            o = bpy.data.objects.new("o_rock", rk[rng.randrange(5)])
            sc.collection.objects.link(o)
            o.matrix_world = tr((x, y, float(height(x, y)) + z)) @ rot(rng.uniform(0, 6.28), 4, "Z") @ Matrix.Scale(s, 4)
        for sd in (-1, 1):                                      # the old path has stones along it
            y = 5.6
            while y < 34:
                stone(sd * 1.42 + rng.uniform(-0.10, 0.10) - 0.1, y, rng.uniform(0.11, 0.23), 0.01)
                y += rng.uniform(0.34, 0.80)
        for x, y, s in ((-6.8, -7.5, 1.0), (-8.0, -8.6, 1.5), (-5.9, -8.9, 0.7), (8.6, -9.4, 1.3), (10.4, -8.0, 1.8), (7.4, -10.6, 0.8), (-12, -10, 2.4), (15, -11, 2.6)):
            stone(x, y, s)
        for a in range(12):
            stone(rng.choice((-1, 1)) * rng.uniform(2.4, 9), rng.uniform(4, 16), rng.uniform(0.10, 0.34))
        # foam where the sea ends
        q = bpy.data.materials.new("o_foam")
        q.use_nodes = True
        nt = q.node_tree
        nt.nodes.clear()
        N, ln = nt.nodes.new, nt.links.new
        tc, n1, vr, mu, r1, at, sx, m2, df, em, ad, tp, mx, ou = (N(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeTexVoronoi", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeAttribute", "ShaderNodeSeparateXYZ", "ShaderNodeMath",
                                                                         "ShaderNodeBsdfDiffuse", "ShaderNodeEmission", "ShaderNodeAddShader", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
        n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, vr.inputs["Scale"].default_value = 2.6, 6, 11
        vr.feature = "DISTANCE_TO_EDGE"
        at.attribute_name = "fo"
        mu.operation, r1.interpolation_type, m2.operation = "ADD", "SMOOTHSTEP", "MULTIPLY"
        r1.inputs["From Min"].default_value, r1.inputs["From Max"].default_value = 0.34, 0.70
        sb = N("ShaderNodeMath")
        sb.operation, sb.inputs[1].default_value, sb.inputs[2].default_value = "MULTIPLY_ADD", -1.6, 0.30
        ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], vr.inputs["Vector"]), ln(vr.outputs["Distance"], sb.inputs[0]), ln(sb.outputs[0], mu.inputs[0]), ln(n1.outputs["Fac"], mu.inputs[1])
        ln(mu.outputs[0], r1.inputs["Value"]), ln(at.outputs["Vector"], sx.inputs[0]), ln(r1.outputs[0], m2.inputs[0]), ln(sx.outputs["X"], m2.inputs[1])
        ln(df.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(m2.outputs[0], mx.inputs[0]), ln(tp.outputs[0], mx.inputs[1]), ln(ad.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
        df.inputs["Color"].default_value = (0.70, 0.76, 0.76, 1)
        self.foamk, self.foamc = em.inputs["Strength"], em.inputs["Color"]
        self.nx, self.ny = 420, 16
        self.fx = np.linspace(-34, 34, self.nx)
        self.foam = []
        for k in range(3):
            o = V.grid(f"o_foam{k}", self.nx, self.ny, lambda u, v: (-34 + 68 * u, v, 0 * u), q)
            o.visible_shadow = False
            v = np.repeat(np.linspace(0, 1, self.ny), self.nx)
            w = np.sin(np.pi * np.clip(v * 1.02, 0, 1)) ** 0.7 * np.where(v < 0.25, 1.0, 1 - 0.55 * (v - 0.25))
            a = o.data.attributes.new("fo", "FLOAT_VECTOR", "POINT")
            a.data.foreach_set("vector", np.stack([w, w * 0, w * 0], 1).astype(np.float32).ravel())
            self.foam.append(o)

    def set(self, t, glow=0.5, col=(0.10, 0.80, 0.85)):
        self.sea(t)
        self.water.location.z = SEA + 0.030 * S(0.62 * t)
        self.foamk.default_value, self.foamc.default_value = glow, (*col, 1)
        x = self.fx
        for k, o in enumerate(self.foam):
            ph = 0.62 * t
            if k == 0:                                          # the edge itself, breathing
                y0, wd = -10.95 - 0.50 * S(ph) * 1.0, 0.55
                z0 = None
            else:                                               # low waves coming in
                u = (0.115 * t + 0.5 * k) % 1.0
                y0, wd = -19.0 + 7.6 * u, 0.50 + 0.6 * u
                z0 = 0.055 * S(PI * u)
            wob = 0.75 * np.sin(x * 0.33 + 2.1 * k + 0.12 * t) + 0.42 * np.sin(x * 0.83 + 1.3 * k + 1) + 0.16 * np.sin(x * 2.1 + 0.6 * t) + 0.07 * np.sin(x * 5.3 + k)
            v = np.linspace(0, 1, self.ny)[:, None]
            y = y0 + wob - wd * v * (1 + 0.35 * np.sin(x * 0.9 + k))
            X = np.repeat(x[None], self.ny, 0)
            lvl = self.water.location.z + 0.008
            z = np.maximum(height(X, y) + 0.007, lvl) if z0 is None else lvl + z0 * np.sin(np.pi * np.clip(1 - v, 0, 1)) + 0 * y
            o.data.vertices.foreach_set("co", np.stack([X, y, z + 0 * y], -1).astype(np.float32).ravel())
            o.data.update()

    def trail(self, u):
        """A point of the way down the mountain, 0 at the ridge, 1 where the trees begin."""
        u = np.asarray(u, float)
        y = 132 - 60 * u ** 0.92
        x = 3 + 17 * np.cos(3.0 * u * PI + 0.35) * (1 - 0.72 * u) + 2.5 * np.sin(u * 17) * (1 - u)
        return np.stack([x, y - 0.6, self.peak(x, y) + 2.2], -1)


# ---------------------------------------------------------------- the sand you lay in
def _sole(px, py, L=0.232, side=1):
    """How deep a bare foot goes in, at points of its own frame (toes toward +y). 0..1"""
    d = np.full(px.shape, 9.0)
    k = L / 0.232
    for x, y, a, b in ((0.0, -0.078, 0.029, 0.036), (0.010 * side, -0.030, 0.022, 0.045), (0.006 * side, 0.018, 0.030, 0.040), (0.000, 0.052, 0.041, 0.030)):
        d = np.minimum(d, (np.hypot((px - x * k) / (a * k), (py - y * k) / (b * k)) - 1) * 0.9)
    for i, (x, y, r) in enumerate(((-0.0270, 0.0985, 0.0125), (-0.0085, 0.1050, 0.0088), (0.0070, 0.1010, 0.0080), (0.0205, 0.0925, 0.0075), (0.0325, 0.0800, 0.0068))):
        d = np.minimum(d, (np.hypot((px - x * side * k) / (r * k), (py - y * k) / (r * 1.25 * k)) - 1) * 0.42)
    return d


SX, SY, SH = 0.12, 4.22, 0.72                                   # where she stands when she looks at you, and which way
PRINTS = tuple((SX + s * 0.082 * C(SH), SY + s * 0.082 * S(SH), SH + 0.10 * s, -s) for s in (-1, 1))      # x, y, heading, which foot; the toes point at you


def _press(d, depth, w=0.30):
    """Pushed in, with a small rim round it."""
    return -depth * (1 - np.clip(d / w + 0.5, 0, 1) ** 2 * (3 - 2 * np.clip(d / w + 0.5, 0, 1))) + depth * 0.30 * np.exp(-((d - w * 0.95) / (w * 0.55)) ** 2)


def dent(x, y):
    """The shape you leave behind. x, y: world."""
    X, Y = x - LX, y - LY
    d = np.full(x.shape, 9.0)
    def cap(ax, ay, bx, by, r0, r1):
        nonlocal d
        vx, vy = bx - ax, by - ay
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.minimum(d, np.hypot(X - ax - t * vx, Y - ay - t * vy) - (r0 + (r1 - r0) * t))
    cap(0, 0.02, 0, -0.04, 0.105, 0.10)
    cap(0, -0.30, 0, -0.68, 0.20, 0.165)
    for s in (-1, 1):
        cap(0.09 * s, -0.80, 0.10 * s, -1.42, 0.082, 0.050)
    cap(-0.20, -0.26, -0.44, 0.00, 0.052, 0.046), cap(-0.44, 0.00, -0.38, 0.27, 0.046, 0.050)
    cap(0.20, -0.26, 0.40, -0.02, 0.052, 0.046), cap(0.40, -0.02, 0.10, 0.12, 0.046, 0.045)
    return _press(d, 0.032, 0.075)


def patches(m):
    """Finer sand round the place. Returns [night, morning]."""
    out = []
    for q in range(2):
        def f(u, v, q=q):
            x, y = LX - 1.33 + 2.13 * u, LY - 1.75 + 3.20 * v
            e = np.minimum(np.minimum(u, 1 - u) * 2.13, np.minimum(v, 1 - v) * 3.20) + 0.045 * V.nz(x, y, 3.0, 8)
            z = dent(x, y) + 0.0055 * V.nz(x, y, 7.0, 3) + 0.0022 * V.nz(x, y, 22.0, 5)
            if q:
                for X, Y, a, sd in PRINTS:
                    dx, dy = x - X, y - Y
                    z = z + _press(_sole(-dx * C(a) - dy * S(a), dx * S(a) - dy * C(a), 0.226, sd), 0.0165, 0.36)
            return x, y, 0.0045 + z - 0.016 * np.clip(1 - e / 0.32, 0, 1) ** 2
        n = (400, 600) if q == 0 else (680, 1020)
        out.append(V.grid(f"o_patch{q}", *n, f, m["sand"]))
    return out


# ---------------------------------------------------------------- flowers
def plumeria(m, par=None, name="o_plum", s=1.0, seed=1):
    """Five white petals that overlap like a pinwheel, yellow inside. Faces +Z, about 7 cm across."""
    e = H.empty(name, par)
    vs, fs, n, k = [], [], 13, 9
    for q in range(5):
        b = len(vs)
        g = q * 2 * PI / 5 + 0.05 * S(q * 3 + seed)
        for j in range(n):
            u = j / (n - 1)
            for i in range(k):
                w = -1 + 2 * i / (k - 1)
                r_ = 0.0015 + 0.0370 * u
                wd = 0.0030 + 0.0150 * S(PI * min(1, 0.10 + 0.72 * u)) ** 0.9 * (1 if u < 0.80 else math.sqrt(max(0.02, 1 - ((u - 0.80) / 0.205) ** 2)))
                x, y = r_, w * wd + 0.006 * u * u
                z = 0.0030 + 0.0100 * S(PI * 0.55 * u) + 0.0042 * w * (0.4 + u) + 0.0035 * w * w * (1 - u) - 0.006 * u ** 3
                vs.append((x * C(g) - y * S(g), x * S(g) + y * C(g), z))
        fs += [(b + j * k + i, b + j * k + i + 1, b + (j + 1) * k + i + 1, b + (j + 1) * k + i) for j in range(n - 1) for i in range(k - 1)]
    o = E.solid(name + "_m", np.array(vs), fs, m["petal"], e)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.0007
    o.scale = (s,) * 3
    return e


# ---------------------------------------------------------------- the tent
class Tent:
    HW, L, HT = 0.88, 1.12, 1.26

    def __init__(self, m, sc):
        e = self.root = H.empty("tent")
        w, L, h = self.HW, self.L, self.HT
        sag = lambda u, v: 0.035 * S(PI * u) * S(PI * v)    # noqa: E731
        for s in (-1, 1):
            rows = []
            for j in range(40):
                v = j / 39
                rows.append([(s * (w * (1 - u) - sag(u, v) + 0.05 * (1 - u) ** 8), -L + 2 * L * v, h * u - 0.05 * S(PI * v) * u ** 6 - sag(u, v) * 0.6 + 0.004 * noise.noise((u * 7, v * 9, s))) for u in [i / 24 for i in range(25)]])
            D.loft("tn_side", rows, m["tentc"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
            rows = []                                           # the door: a flap tied back at the side
            for j in range(26):
                u = j / 25
                z = h * (0.985 - u * 0.97)
                x1 = s * w * (1 - z / h)
                f = 0.10 + 0.50 * (1 - math.exp(-((u - 0.62) / 0.30) ** 2)) * u
                row = []
                for i in range(15):
                    q = i / 14
                    row.append((x1 * (1 - f * q * 0.75), L + 0.012 + 0.030 * S(q * 9 + u * 3) * u, z))
                rows.append(row)
            D.loft("tn_flap", rows, m["tentc"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
            D.tube("tn_pole", [Vector((s * (w + 0.03), L + 0.02, 0)), Vector((s * -0.05, L + 0.02, h + 0.07))], 0.011, m["koa"], e)
            D.tube("tn_guy", [Vector((0, L + 0.02, h)), Vector((s * 0.95, L + 0.95, 0.0))], 0.003, m["rope2"], e)
        rows = [[(x * w * (1 - v), -L, h * v) for x in [-1 + 2 * i / 12 for i in range(13)]] for v in [j / 14 for j in range(15)]]
        D.loft("tn_back", rows, m["tentc"], e, cap=False, closed=False)
        D.tube("tn_ridge", [Vector((0, -L, h - 0.01)), Vector((0, 0, h - 0.055)), Vector((0, L + 0.06, h - 0.01))], 0.009, m["koa"], e)
        D.loft("tn_floor", [[(x * w, y, 0.018 + 0.006 * noise.noise((x * 5, y * 5, 1))) for x in [-1 + 2 * i / 20 for i in range(21)]] for y in [-L + 2 * L * j / 30 for j in range(31)]], m["tentf"], e, cap=False, closed=False)
        D.loft("tn_bag", [[(0.30 + C(a) * 0.29 * q, y, 0.075 + S(a) * 0.060 * q + 0.012 * noise.noise((C(a) * 3, y * 6, 2))) for a in [2 * PI * i / 40 for i in range(40)]]
                          for y, q in [(-1.05 + 1.75 * j / 40, min(1.0, 0.72 + 3 * min(j / 40, 1 - j / 40))) for j in range(41)]], m["bag"], e)
        # what she used to make for you
        self.lei = H.empty("lei", e, (-0.10, L - 0.02, h - 0.20))
        r = random.Random(3)
        n = 26
        for i in range(n):
            a = -PI / 2 + 2 * PI * i / n
            p = Vector((0.095 * C(a) * (1 - 0.25 * S(a)), 0.012 * S(3 * a), 0.155 * S(a) - 0.100))
            f = plumeria(m, self.lei, "lei_f", 0.92, i)
            o_ = Vector((C(a) * 0.5, r.uniform(-0.9, 0.3), S(a) * 0.4))
            f.matrix_local = tr(p) @ o_.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(r.uniform(0, 6), 4, "Z")
        D.tube("lei_s", [Vector((0, 0, 0.055)), Vector((0.004, 0, 0.17))], 0.002, m["rope2"], self.lei)
        self.lamp = W.Lantern(m, sc)

    def set(self, t, on=True, k=1.0):
        self.root.matrix_world = Matrix.Identity(4) if on else FAR
        self.lei.rotation_euler = (0.05 * S(1.3 * t), 0.07 * S(1.0 * t + 1), 0.15 * S(0.7 * t))
        self.lamp.set(tr((-0.42, -0.35, 0.02)) if on else None, 5.5 * k, t)


# ---------------------------------------------------------------- the marchers
class Fist:
    """A baked fist that never opens."""

    def __init__(self, name, me):
        self.root = H.empty(name)
        for q in me:
            o = bpy.data.objects.new(name + "_m", q)
            bpy.context.scene.collection.objects.link(o)
            o.parent = self.root

    def place(self, M=None):
        self.root.matrix_world = FAR if M is None else M


def model(m):
    """One warrior in pieces, to be copied."""
    q = {k: H.empty("mdl_" + k) for k in ("root", "head", "up", "fo", "th", "sh", "ftl", "ftr")}
    sk = m["brown"]
    # chest, belly, back
    rows = []
    for z, w, d, y in W.fine([(0.800, 0.140, 0.102, 0.0), (0.86, 0.146, 0.106, 0.0), (0.95, 0.146, 0.104, 0.0), (1.05, 0.164, 0.114, -0.002), (1.14, 0.186, 0.124, -0.004), (1.21, 0.196, 0.118, -0.002), (1.262, 0.176, 0.098, 0.002), (1.300, 0.112, 0.074, 0.004), (1.325, 0.062, 0.056, 0.004)], 7):
        row = []
        for i in range(96):
            a = 2 * PI * i / 96
            x, y_ = C(a) * w, S(a) * d
            f = max(0.0, -S(a))
            pec = 0.016 * f ** 1.5 * sum(math.exp(-((x - s * 0.078) / 0.052) ** 2 - ((z - 1.165) / 0.050) ** 2) for s in (-1, 1))
            abd = 0.0045 * f ** 2 * sum(math.exp(-((x - s * 0.034) / 0.022) ** 2) for s in (-1, 1)) * max(0, S((z - 0.80) * 44)) * (0.84 < z < 1.10)
            bk = 0.010 * max(0.0, S(a)) ** 2 * math.exp(-(x / 0.018) ** 2)
            row.append((x, y + y_ - pec - abd - bk * 1.0, z))
        rows.append(row)
    D.loft("c_chest", rows, sk, q["root"])
    W._loft("c_hip", W.fine([(0.690, 0.118, 0.086, 0.010), (0.72, 0.148, 0.112, 0.008), (0.80, 0.152, 0.112, 0.004), (0.862, 0.150, 0.110, 0.0), (0.866, 0.140, 0.100, 0.0)]), m["malo"], q["root"], 60, 0.9, 0.02)
    for s, z1, y0 in ((-1, 0.36, -0.128), (1, 0.46, 0.128)):   # the loincloth, front and back
        rows = [[(0.082 * (1 + 0.10 * u) * x, y0 - s * -0.012 * S(PI * u) + 0.007 * S(x * 5 + 2 * u) * u, 0.868 - (0.868 - z1) * u) for x in [-1 + 2 * i / 14 for i in range(15)]] for u in [j / 24 for j in range(25)]]
        D.loft("c_malo", rows, m["malo"], q["root"], cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    for k in range(17):                                         # a cord with teeth
        a = -PI / 2 + (k - 8) * 0.150
        p = Vector((C(a) * 0.118, S(a) * 0.168 + 0.020, 1.262 - 0.075 * math.cos((k - 8) * 0.19)))
        D.loft("c_teeth", [[tuple(p + Vector((C(b) * r_, S(b) * r_ * 0.7, -h))) for b in [2 * PI * i / 10 for i in range(10)]] for h, r_ in ((0, 0.004), (0.008, 0.0068), (0.030, 0.0050), (0.046, 0.001))], m["tooth"], q["root"])
    # the cloak
    nu, nv, rows, uv = 170, 90, [], []
    for j in range(nv):
        v = j / (nv - 1)
        z = float(np.interp(v, (0, 0.05, 0.12, 0.30, 1), (1.338, 1.322, 1.272, 1.080, 0.275)))
        w = float(np.interp(v, (0, 0.05, 0.12, 0.30, 0.65, 1), (0.074, 0.140, 0.232, 0.262, 0.320, 0.375)))
        d = float(np.interp(v, (0, 0.05, 0.12, 0.30, 0.65, 1), (0.070, 0.095, 0.138, 0.172, 0.220, 0.270)))
        op = math.radians(float(np.interp(v, (0, 0.05, 0.12, 0.25, 0.5, 1), (22, 38, 74, 92, 88, 84))))
        row = []
        for i in range(nu):
            u = i / (nu - 1)
            a = -PI / 2 + op + (2 * PI - 2 * op) * u
            f = 1 + min(1, v * 2.2) * (0.070 * S(u * 2 * PI * 7 + 1.2 * noise.noise((u * 3, v * 1.5, 2))) + 0.05 * noise.noise((u * 5, v * 2, 4))) * (0.35 + 0.65 * v)
            row.append((C(a) * w * f, S(a) * d * f + 0.012, z + 0.012 * noise.noise((u * 9, v * 3, 1)) * v))
            uv.append((u, v, 0))
        rows.append(row)
    cp = D.loft("c_cape", rows, m["cape"], q["root"], cap=False, closed=False)
    at = cp.data.attributes.new("puv", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", np.array(uv, np.float32).ravel())
    v0 = np.array([p for r_ in rows for p in r_])
    vv = np.array(uv)[:, 1:2]
    cp.shape_key_add(name="Basis")
    for nm, dl in (("side", np.concatenate([0.16 * vv ** 2, 0 * vv, 0.02 * vv ** 2], 1)), ("back", np.concatenate([0 * vv, 0.20 * vv ** 2, 0.045 * vv ** 2], 1)), ("wave", np.concatenate([0 * vv, 0.05 * vv * np.sin(vv * 9 + np.array(uv)[:, :1] * 9), 0 * vv], 1))):
        k = cp.shape_key_add(name=nm)
        k.data.foreach_set("co", (v0 + dl).astype(np.float32).ravel())
        k.slider_min, k.slider_max = -2, 2
    cp.modifiers.new("t", "SOLIDIFY").thickness = 0.010
    # the head: a face, and the helmet with its crest
    g = R.Girl(dict(m, skin=sk, old=sk, nail=m["brownn"], dress=m["malo"], knit=m["malo"], linen=m["malo"], hair=m["hairb"]), "src", False, False, {}, 7)
    g.look(0, -4, 0.66, 0.0)
    hc = g.hc
    q["head"].matrix_world = Matrix.Identity(4)
    for o in list(g.head.children):
        if o.type != "EMPTY" and o.name.startswith("h_brow"):
            pass
        o.parent = q["head"]
        o.matrix_parent_inverse = Matrix.Identity(4)
    keep = {o.name for o in fam(q["head"])}
    g.root.matrix_world = FAR
    for o in [o for o in fam(g.root) if o.name not in keep] + [o for a in g.arms for e in a for o in fam(e)] + [o for h in g.hands for o in fam(h.root)]:
        try:
            bpy.data.objects.remove(o)
        except ReferenceError:
            pass
    rows = []
    for zz, a, b, oy in ((-0.030, 0.0905, 0.075, 0.034), (0.000, 0.0935, 0.095, 0.018), (0.036, 0.0935, 0.1130, 0.004), (0.046, 0.0965, 0.1170, 0.002), (0.060, 0.0950, 0.1150, 0.002), (0.095, 0.0860, 0.1040, 0.004), (0.125, 0.0650, 0.0800, 0.006), (0.143, 0.0350, 0.0440, 0.006), (0.149, 0.004, 0.005, 0.006)):
        rows.append([tuple(hc + Vector((C(t_) * a, oy + S(t_) * b, zz + (0.070 * max(0, -S(t_) - 0.10) if zz < 0.03 else 0.0)))) for t_ in [2 * PI * i / 72 for i in range(72)]])
    D.loft("c_helm", rows, m["casque"], q["head"], cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    P = D.bez([hc + Vector(p) for p in ((0, -0.128, 0.070), (0, -0.098, 0.150), (0, -0.010, 0.196), (0, 0.090, 0.168), (0, 0.150, 0.090), (0, 0.168, 0.010))], 40)
    rows = []
    for j, p in enumerate(P):
        u = j / (len(P) - 1)
        t_ = (P[min(len(P) - 1, j + 1)] - P[max(0, j - 1)]).normalized()
        nn = Vector((1, 0, 0)).cross(t_).normalized() * -1
        nn = nn if nn.dot(p - hc) > 0 else -nn
        hh, ww = 0.050 * (1 - 0.35 * u) * min(1, 0.35 + 6 * u) * (1 if u < 0.92 else max(0.15, 1 - (u - 0.92) / 0.08)), 0.021 * (1 - 0.25 * u)
        rows.append([tuple(p + Vector((math.copysign(abs(C(b)) ** 0.6, C(b)) * ww, 0, 0)) + nn * (math.copysign(abs(S(b)) ** 0.6, S(b)) * hh)) for b in [2 * PI * i / 24 for i in range(24)]])
    D.loft("c_crest", rows, m["crest"], q["head"])
    # arms and legs of somebody who walks a lot
    A0 = 0.258
    for par, tab in ((q["up"], ((0.030, 0.020), (0.022, 0.046), (0.0, 0.056), (-0.05, 0.0560), (-0.11, 0.0530), (-0.17, 0.0470), (-0.23, 0.0410), (-0.262, 0.0385), (-0.282, 0.030))), (q["fo"], ((0.034, 0.024), (0.022, 0.0380), (0.0, 0.0420), (-0.05, 0.0460), (-0.11, 0.0420), (-0.18, 0.0330), (-0.23, 0.0275), (-0.262, 0.0265)))):
        W._loft("c_arm", W.fine([(z, r_, r_ * 0.95, 0.0) for z, r_ in tab]), sk, par, 30, 1.0)
    W._loft("c_thigh", W.fine([(0.040, 0.050, 0.055, 0), (0.030, 0.074, 0.082, 0), (-0.04, 0.083, 0.092, 0), (-0.18, 0.074, 0.084, -0.004), (-0.30, 0.056, 0.062, -0.002), (-0.36, 0.050, 0.055, 0), (-0.400, 0.036, 0.040, 0)]), sk, q["th"], 40, 0.95)
    W._loft("c_shin", W.fine([(0.040, 0.030, 0.034, 0), (0.026, 0.046, 0.050, 0), (0.0, 0.050, 0.054, 0), (-0.05, 0.050, 0.056, 0.008), (-0.11, 0.0520, 0.0600, 0.014), (-0.18, 0.0440, 0.0520, 0.012), (-0.26, 0.0320, 0.0370, 0.005), (-0.33, 0.0285, 0.0330, 0.001), (-0.372, 0.0290, 0.0340, -0.001), (-0.395, 0.022, 0.026, -0.002)]), sk, q["sh"], 40, 1.0)
    D.loft("c_band", [[(C(a) * r_, S(a) * r_ * 1.10 + 0.012, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, r_ in ((-0.215, 0.041), (-0.216, 0.047), (-0.235, 0.0475), (-0.255, 0.042), (-0.256, 0.034))], m["wrap"], q["sh"])
    for s, k in ((-1, "ftr"), (1, "ftl")):
        e = H.empty("ft_tmp")
        have = set(bpy.data.objects)
        B.foot(e, s, sk, m["brownn"])
        new = [o for o in bpy.data.objects if o not in have]
        for o in new:
            me = bake(o, "c_foot")
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.115], context="VERTS")
            bm.to_mesh(me), bm.free()
            x = bpy.data.objects.new("c_foot" if o.name.startswith("w_foot") else "c_toenail", me)
            bpy.context.scene.collection.objects.link(x)
            x.parent, x.location = q[k], (0, -0.031, -W.FT + 0.001)
        for o in new:
            bpy.data.objects.remove(o)
        bpy.data.objects.remove(e)
    q["fist"] = []
    for s in (-1, 1):
        h = B.Hand("c_hand", sk, m["brownn"], s=-s, size=1.02, knob=0.12, thin=1.04, arm=0.05)
        h.set(*U.CURLS["fist"])
        h.place(Matrix.Identity(4))
        q["fist"].append([bake(h.ob, "c_fist"), bake(h.nob, "c_fistn")])
        for o in (h.ob, h.nob, h.root):
            bpy.data.objects.remove(o)
    for k, e in q.items():
        if k != "fist":
            e.matrix_world = FAR
    return q


class Marcher(W.Logger):
    """Walks, stands, holds a torch and a spear. Everything comes from one model."""

    def __init__(self, q, m, name, k=1.16):
        self.k, self.zs, self.A, self.name, self.seat = k, 1.285, 0.258, name, False
        self.root = H.empty(name + "_root")
        self.head = H.empty(name + "_head", self.root, (0, -0.006, self.zs + 0.050))
        cl = lambda src, par: [U._clone(o, par) for o in list(src.children)]    # noqa: E731
        got = cl(q["root"], self.root)
        cl(q["head"], self.head)
        self.cape = next(o for o in got if o.name.startswith("c_cape"))
        self.cape.data = self.cape.data.copy()
        self.keys = self.cape.data.shape_keys.key_blocks
        self.arms = [(H.empty(name + "_up"), H.empty(name + "_fo")) for _ in (0, 1)]
        for u, f in self.arms:
            cl(q["up"], u), cl(q["fo"], f)
        self.hands = [Fist(name + "_fist", q["fist"][i]) for i in (0, 1)]
        self.leg = []
        for i in (0, 1):
            g = tuple(H.empty(name + s) for s in ("_th", "_sh", "_ft"))
            cl(q["th"], g[0]), cl(q["sh"], g[1]), cl(q[("ftr", "ftl")[i]], g[2])
            self.leg.append(g)
        self.spear = spear(m, name)
        self.torch = torch(m, name)
        self.tip = Vector((0, 0, -400))
        self.hide()

    def hide(self):
        super().hide()
        self.spear.matrix_world = self.torch.matrix_world = FAR
        self.tip = Vector((0, 0, -400))

    def carry(self, M, s=0.0, t=0.0, ph=0.0, nod=0.0, turn=0.0, stand=False, spear=True, torch=True, at=None, low=0.0, face=0.0):
        """Walks s metres (or stands), spear in the right hand, torch in the left. at: where the butt of the spear stands (world)."""
        arms = [None, None]
        kw = dict(nod=nod, turn=turn)
        go = (lambda a: self.pose(M, drop=0.012, nod=nod, turn=turn, twist=face, feet=((-0.095, 0.02, 0.0, 0.0), (0.095, -0.02, 0.0, 0.0)), hands=a)) if stand else (lambda a: self.walk(M, s, arms=a, **kw))
        go([("swing", 0.0), ("swing", 0.0)])
        T, k = self.T, self.k
        R3 = T.to_3x3().normalized()
        if spear:
            g = T @ Vector((-0.300, -0.215, 1.060))
            if at is not None:
                d = (g - Vector(at)).normalized()
            else:
                d = (R3 @ Vector((-0.03, -0.05 + 0.03 * S(t * 1.1 + ph), 1.0))).normalized()
            arms[0] = self.clasp(T, 0, g, d, (0.25, 0.2, 0.0), hint=(0.8, 0.7, -0.5))
            q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            self.spear.matrix_world = tr(Vector(at) if at is not None else g - d * 1.02) @ q
        if torch:
            g = T @ Vector((0.345, -0.235, 1.060 - low))
            d = (R3 @ Vector((0.10, -0.16 + 0.03 * S(t * 1.3 + ph), 1.0))).normalized()
            arms[1] = self.clasp(T, 1, g, d, (-0.25, 0.2, 0.0), hint=(0.8, 0.7, -0.5))
            self.torch.matrix_world = tr(g - d * 0.34) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            self.tip = g + d * (TL - 0.34 - 0.035)
        for i in (0, 1):
            if arms[i] is None:
                arms[i] = ("swing", 0.0)
        go(arms)
        v = 0.0 if stand else 1.0
        self.keys["side"].value = 0.16 * S(s * 5.4 + ph) * v + 0.05 * S(t * 0.9 + ph)
        self.keys["back"].value = 0.42 * v + 0.10 * S(t * 1.2 + ph) + 0.10 * S(s * 10.8 + ph) * v
        self.keys["wave"].value = S(t * 1.9 + ph)

    def parts(self):
        return super().parts()


TL = 1.10


def spear(m, name):
    e = H.empty(name + "_spear")
    D.tube(name + "_shaft", [Vector((0, 0, 0)), Vector((0, 0, 1.2)), Vector((0, 0, 2.36))], 0.0145, m["koa"], e)
    rows = []
    for z, w in ((2.34, 0.0146), (2.38, 0.020), (2.44, 0.030), (2.50, 0.031), (2.58, 0.022), (2.66, 0.006), (2.672, 0.001)):
        rows.append([(C(a) * w, S(a) * w * 0.42, z) for a in [2 * PI * i / 20 for i in range(20)]])
    D.loft(name + "_blade", rows, m["koa"], e)
    D.loft(name + "_bind", [[(C(a) * r_, S(a) * r_, z) for a in [2 * PI * i / 20 for i in range(20)]] for z, r_ in ((2.25, 0.0140), (2.255, 0.0185), (2.335, 0.0185), (2.340, 0.0140))], m["wrap"], e)
    return e


def torch(m, name):
    e = H.empty(name + "_torch")
    D.tube(name + "_staff", [Vector((0, 0, 0)), Vector((0, 0, TL - 0.14))], 0.0150, m["koa"], e)
    rows = []
    for j in range(24):
        u = j / 23
        r_ = float(np.interp(u, (0, 0.08, 0.5, 0.92, 1), (0.016, 0.026, 0.036, 0.040, 0.026)))
        rows.append([(C(a) * r_ * (1 + 0.06 * S(a * 5 + u * 26)), S(a) * r_ * (1 + 0.06 * S(a * 5 + u * 26)), TL - 0.22 + 0.20 * u) for a in [2 * PI * i / 40 for i in range(40)]])
    D.loft(name + "_head", rows, m["wrap"], e)
    return e


class Torches(U.Fires):
    """The fires on top: orange. set(spots, t, camera, power, near)."""

    def __init__(self, m, n, sc, lights=4, seed=4):
        h, HU.halo = HU.halo, (lambda name, col, f=HU.halo: f(name, (1.0, 0.36, 0.07)))
        try:
            super().__init__(dict(m, fire=m["flame3"]), n, sc, lights, seed)
        finally:
            HU.halo = h
        for o in self.l:
            o.data.color, o.data.shadow_soft_size = (1.0, 0.47, 0.15), 0.05


# ---------------------------------------------------------------- your grandmother
def _silver(y, mat, seed=9):
    """Silver hair combed back into a bun, grown on her own head: it follows the skull and stops at the hairline."""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(q) for q in y.v], [tuple(f.vertices) for f in y.f.data.polygons])
    c0 = Vector((0, 0.004, 0.012))
    ax = Vector((0, 0.86, -0.50)).normalized()
    e1 = Vector((1, 0, 0))
    e2 = ax.cross(e1)
    line = np.array(((-0.20, 0.082), (-0.066, 0.078), (-0.060, 0.050), (-0.050, 0.012), (-0.040, -0.016), (-0.018, -0.031), (0.010, -0.020), (0.030, -0.048), (0.044, -0.082), (0.20, -0.086)))
    r = np.random.default_rng(seed)
    tb = r.normal(size=64)

    def field(yy, zz):                                          # metres inside the hair, seen from the side
        best, sg = 9.0, 1.0
        for a, b in zip(line, line[1:]):
            d = b - a
            u = min(1.0, max(0.0, ((yy - a[0]) * d[0] + (zz - a[1]) * d[1]) / (d @ d)))
            q = math.hypot(yy - a[0] - u * d[0], zz - a[1] - u * d[1])
            if q < best:
                best, sg = q, 1.0 if d[0] * (zz - a[1]) - d[1] * (yy - a[0]) > 0 else -1.0
        return best * sg

    def wave(ph):                                               # combed locks, all running to the bun
        i = ph / (2 * PI) * 64
        k = int(i) % 64
        f = i - int(i)
        return (tb[k] * (1 - f) + tb[(k + 1) % 64] * f)

    I, J = 92, 620
    vs, sf = [], np.zeros((I, J))
    R_ = np.zeros((I, J))
    for i in range(I):
        th = PI * (0.03 + 0.955 * i / (I - 1))
        for j in range(J):
            ph = 2 * PI * j / J + 0.10 * S(2 * th)
            d = ax * C(th) + (e1 * C(ph) + e2 * S(ph)) * S(th)
            hit, *_ = bvh.ray_cast(c0 + d * 0.5, -d)
            hit = hit or c0 + d * 0.09
            q = field(hit.y, hit.z)
            sf[i, j] = q
            on = min(1.0, max(0.0, q / 0.014)) * min(1.0, 3.0 * S(th))
            h = float(np.interp(q, (-0.030, -0.006, 0.0, 0.007, 0.020, 0.045), (-0.012, -0.006, -0.0012, 0.0052, 0.0100, 0.0125))) + on * (0.0011 * S(ph * 62 + 3 * S(ph * 5)) + 0.0013 * wave(ph))
            R_[i, j] = (hit - c0).length + h
            vs.append(c0 + d * R_[i, j])
    ok = sf > -0.016
    fs = [(i * J + j, i * J + (j + 1) % J, (i + 1) * J + (j + 1) % J, (i + 1) * J + j) for i in range(I - 1) for j in range(J) if ok[i, j] or ok[i + 1, j] or ok[i, (j + 1) % J]]
    out = [E.solid("tu_hair", [tuple(v) for v in vs], fs, mat, y.f)]
    V_ = np.array([tuple(v) for v in vs]).reshape(I, J, 3)      # single hairs lying on it
    P = []
    for _ in range(1100):
        j = int(r.integers(J))
        i1 = int(np.argmax(sf[:, j] < 0.001)) or I - 1
        ii = np.linspace(2, max(4, i1 - r.uniform(0, 3)), 22)
        k = ii.astype(int).clip(0, I - 2)
        f = (ii - k)[:, None]
        q = V_[k, j] * (1 - f) + V_[k + 1, j] * f
        n = q - np.array(c0)
        P.append(q + n / np.linalg.norm(n, axis=1)[:, None] * (0.0006 + 0.0016 * r.random()) * np.sin(np.linspace(0, PI, 22))[:, None])
    out.append(E.ribbons("tu_hairs", np.array(P), np.full(22, 0.00042), mat, y.f))
    at = V_[0].mean(0) + np.array(ax) * 0.003                   # the bun, a coil
    Q = ax.to_track_quat("Y", "Z").to_matrix()
    rows, cc = [], []
    N = 130
    for j in range(N):
        u = j / (N - 1)
        a, q = 4.6 * PI * u, 0.0330 * (1 - u) + 0.0040
        cc.append(Vector((q * C(a), 0.002 + 0.022 * u, q * S(a))))
    for j in range(N):
        u = j / (N - 1)
        t_ = (cc[min(N - 1, j + 1)] - cc[max(0, j - 1)]).normalized()
        yy = Vector((0, 1, 0))
        xx = yy.cross(t_).normalized()
        q = 0.0150 * min(1, 0.4 + 6 * u) * (1 - 0.30 * u)
        rows.append([tuple(Vector(at) + Q @ (cc[j] + (xx * C(a) + yy * S(a)) * q * (1 + 0.055 * S(7 * a + 9 * u * PI)))) for a in [2 * PI * i / 44 for i in range(44)]])
    out.append(D.loft("tu_hairbun", rows, mat, y.f))
    return out


class Tutu:
    """A small old woman in a long flowered dress, silver hair down her back, a flower behind her ear, no shoes."""
    K = 0.985

    def __init__(self, m, sc):
        y = self.y = A.yiayia(sc)
        sk = y.skinm
        q_ = np.clip((y.v[:, 1] + 0.020) / 0.05, 0, 1) * np.clip((y.v[:, 2] + 0.075) / 0.03, 0, 1) + np.clip((y.v[:, 2] - 0.070) / 0.03, 0, 1)
        y.v[:] = y.v + (np.array((0, 0.015, 0.02)) - y.v) * (0.085 * np.clip(q_, 0, 1))[:, None]      # room for the hair
        P = y.v                                                 # a rounder, broader face: another family
        x, yy, z = P[:, 0].copy(), P[:, 1].copy(), P[:, 2].copy()
        nose = np.exp(-(x / 0.026) ** 2 - ((z + 0.030) / 0.020) ** 2) * (yy < -0.085)
        cheek = np.exp(-((np.abs(x) - 0.046) / 0.022) ** 2 - ((z + 0.045) / 0.032) ** 2) * (yy < -0.02)
        mouth = np.exp(-(x / 0.030) ** 2 - ((z + 0.071) / 0.016) ** 2) * (yy < -0.07)
        P[:, 0] = x * (1.035 + 0.34 * nose + 0.05 * cheek)
        P[:, 1] = yy + 0.0065 * nose * np.clip((-yy - 0.095) / 0.02, 0, 1) - 0.0060 * cheek - 0.0022 * mouth
        nt = sk.node_tree
        rp = next(n for n in nt.nodes if n.type == "VALTORGB")
        rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.330, 0.182, 0.108, 1), (0.410, 0.238, 0.146, 1)
        for n in nt.nodes:
            if n.type == "MIX" and tuple(round(q, 3) for q in n.inputs["B"].default_value[:3]) == (0.330, 0.105, 0.070):
                n.inputs["B"].default_value = (0.420, 0.140, 0.092, 1)
        g = self.g = R.Girl(dict(m, skin=sk, old=sk, nail=m["brownn"], dress=m["cotton"], knit=m["cotton"], linen=m["cotton"], hair=m["silver"]), "tu", False, True, {}, 9)
        for o in [g.dress, g.collar, *g.cardi, *g.long] + [o for lg in g.legs for o in fam(lg)] + [o for o in g.head.children_recursive]:
            try:
                bpy.data.objects.remove(o)
            except ReferenceError:
                pass
        g.cardi, g.long, g.legs = [], [], []
        g.seat = True                                           # (no legs to swing)
        keep = {o.name for o in fam(y.head) if o.name.startswith(("y_head", "y_face", "y_eye", "y_iris", "y_pupil", "y_teeth", "y_tooth"))}
        y.head.parent = g.head
        y.head.matrix_parent_inverse = Matrix.Identity(4)
        s = 0.90
        y.head.scale = (s,) * 3
        y.head.location = g.hc - Vector(y.hc) * s + Vector((0, 0.004, -0.004))
        for o in [o for o in bpy.data.objects if o.name.startswith(("y_", "g_", "yaga")) and o.name not in keep]:
            bpy.data.objects.remove(o)
        self.hair = _silver(y, m["silver"])
        rows = []
        n = 150
        prof = [(0.105, 0.285, 0.205, 0.0), (0.30, 0.262, 0.196, 0.0), (0.60, 0.226, 0.176, 0.0), (0.86, 0.196, 0.158, -0.002), (1.05, 0.178, 0.140, -0.006), (1.16, 0.176, 0.132, -0.008), (1.24, 0.166, 0.104, 0.0), (1.292, 0.118, 0.080, 0.004), (1.322, 0.080, 0.068, 0.004)]
        for j in range(96):
            zz = 0.105 + (1.322 - 0.105) * j / 95
            w, d, yc = D.interp(prof, zz)
            fo = 0.075 * max(0.0, 1 - (zz - 0.1) / 0.95) ** 1.2 + 0.006
            row = []
            for i in range(n):
                a = 2 * PI * i / n
                f = 1 + fo * (S(a * 11 + 1.6 * noise.noise((C(a), S(a), zz * 1.2))) + 0.7 * noise.noise((C(a) * 2.6, S(a) * 2.6, zz * 1.8)))
                row.append((C(a) * w * f, yc + S(a) * d * f, zz + (0.012 * S(a * 11 + 0.5) if j == 0 else 0) - 0.030 * max(0.0, 1 - j / 14) * (0.4 + 0.6 * S(a))))
            rows.append(row)
        self.dress = D.loft("tu_dress", rows, m["cotton"], g.root, cap=False)
        self.dress.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        v0 = np.array([p for r_ in rows for p in r_])
        self.dress.shape_key_add(name="Basis")
        lo = np.clip((0.95 - v0[:, 2]) / 0.85, 0, 1)[:, None] ** 1.6
        self.sw = []
        for nm, dl in (("sx", np.array((0.10, 0, 0.0))), ("sy", np.array((0, 0.10, 0.0)))):
            k = self.dress.shape_key_add(name=nm)
            k.data.foreach_set("co", (v0 + lo * dl).astype(np.float32).ravel())
            k.slider_min, k.slider_max = -2, 2
            self.sw.append(k)
        for o in g.short:                                       # wide sleeves to the elbow
            o.scale = (1.16, 1.16, 1.55)
            A.ball("tu_shoulder", (0, 0, -0.002), (0.066, 0.060, 0.056), m["cotton"], o.parent, 24)
        rows = []
        for q, dz in ((0.0, -0.012), (0.004, 0.012), (0.006, 0.028), (0.016, 0.036), (0.022, 0.026)):      # a frill round the neck
            rows.append([(C(a) * (0.060 + q) * (1 + 0.05 * S(13 * a) * q / 0.02), 0.004 + S(a) * (0.058 + q) * (1 + 0.05 * S(13 * a) * q / 0.02), 1.318 + dz) for a in [2 * PI * i / 130 for i in range(130)]])
        D.loft("tu_frill", rows, m["cotton"], g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.feet = [H.empty("tu_ft") for _ in (0, 1)]
        for e, s_ in zip(self.feet, (-1, 1)):
            B.foot(e, s_, sk, m["brownn"])
        self.flower = plumeria(m, g.head, "tu_flower", 1.15)
        fz = Vector((0.92, -0.42, 0.28)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.flower.matrix_local = tr(g.hc + Vector((0.096, -0.030, 0.034))) @ fz
        self.tears = []
        face = y.f
        bpy.context.view_layer.update()
        for s_, zz in ((-1, -0.022), (1, -0.022), (-1, -0.040), (1, -0.052)):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=1.0)
            o = D.obj("tu_tear", bm, m["tear"], face)
            self.tears.append((o, s_))
        self.face = face
        self.hide()

    def tear(self, k, u):
        """The way of tear k down the cheek, u 0..1 (None: no tear)."""
        o, s = self.tears[k]
        if u is None:
            o.scale = (0, 0, 0)
            return
        z = -0.012 - 0.080 * u
        x = s * (0.0330 + 0.010 * S(PI * 0.7 * u))
        ok, p, n, _ = self.face.ray_cast(Vector((x, -0.4, z)), Vector((0, 1, 0)))
        o.location = p if ok else (0, 0, -9)
        r_ = 0.0024 * min(1, 5 * u + 0.35)
        o.scale = (r_, r_ * 0.75, r_ * (1.5 + 1.2 * S(PI * u)))

    def hide(self):
        self.g.hide()
        for e in self.feet:
            e.matrix_world = FAR

    def pose(self, M, feet=((-0.075, 0, 0), (0.075, 0, 0)), nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), lids=0.12, smile=0.25, jaw=0.0, look=(0, 0), hint=(0.55, 0.45, -0.60), sway=(0, 0), t=0.0):
        """feet: (x, y, z) in her frame."""
        G = M @ Matrix.Scale(self.K, 4)
        self.g.pose(G, nod=nod, turn=turn, tilt=tilt, hands=[h @ Matrix.Scale(self.K, 4) if h is not None else None for h in hands], hint=hint)
        for e, (x, y, z) in zip(self.feet, feet):
            e.matrix_world = G @ tr((x, y - 0.075, z)) @ Matrix.Scale(0.94, 4)
        self.y.face(jaw, smile, lids, look)
        self.sw[0].value, self.sw[1].value = sway

    def parts(self):
        return self.g.parts() + [o for e in self.feet for o in fam(e) if o.type != "EMPTY"]


# ---------------------------------------------------------------- you
def you(m):
    """Somebody in a blue-green hoodie, seen from outside."""
    g = R.Girl(dict(m, skin=m["kid"], linen=m["hood"], knit=m["hood"], dress=m["hood"], hair=m["hairb"]), "yo", False, False, dict(bun=300), 5, 0.0013)
    for o in {o.name: o for o in [g.dress, g.collar, *g.cardi, *g.short, *g.hair["bun"]] + [o for lg in g.legs for o in fam(lg) if o.type != "EMPTY"]}.values():
        bpy.data.objects.remove(o)
    g.hair, g.cardi, g.short = {}, [], []
    DN._pyjamas(g, dict(m, pyj=m["hood"]))
    for o in fam(g.root):
        if o.name.startswith("h_pbut"):
            bpy.data.objects.remove(o)
        elif o.name.startswith("h_ppant"):
            o.data.materials[0] = m["jean"]
    rows = []                                                   # the hood, lying on the back
    for j in range(16):
        u = j / 15
        rows.append([(C(a) * (0.070 + 0.050 * S(PI * u)) * (1 + 0.06 * noise.noise((C(a) * 2, S(a) * 2, u * 3))), 0.045 + S(a) * (0.060 + 0.045 * S(PI * u)) + 0.045 * u, g.zs + 0.055 - 0.14 * u) for a in [2 * PI * i / 48 for i in range(48)]])
    D.loft("yo_hood", rows, m["hood"], g.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.010
    A.ball("yo_nape", (0, 0.040, g.zs + 0.020), (0.082, 0.062, 0.050), m["hood"], g.root, 28)
    g.look(0, 0, 0.0, 0.0)
    g.k = CK
    return g


def prone(turn=0.0):
    """Face down, the head toward the mountain, its middle at (LX, LY)."""
    hz = (1.285 + 0.050 + 0.120) * CK
    return tr((LX, LY - hz, 0.150)) @ rot(-PI / 2, 4, "X") @ rot(PI, 4, "Z") @ Matrix.Scale(CK, 4)


def lie(g, t=0.0, grab=0.0, head=0.0, breath=0.0):
    """One arm out in front on the path side, the other under the forehead."""
    M = prone()
    M = tr((0, 0, 0.003 * S(2.6 * t) * breath)) @ M
    h0 = Vector((LX - 0.37, LY + 0.235, 0.030))                 # the hand on the path side
    h1 = Vector((LX + 0.105, LY + 0.115, 0.034))
    H0 = B.grip(h0, Vector((0.10, 1.0, -0.06)), Vector((0, 0, -1)))
    H1 = B.grip(h1, Vector((-1.0, 0.42, -0.05)), Vector((0, 0, -1)))
    g.pose(M, nod=0.06, turn=head, hands=[H1, H0], hint=(1.0, -0.15, 0.1))
    c = 0.16 + 0.30 * grab
    g.hands[1].set((c, c + 0.04, c + 0.06, c + 0.02), 0.15 + 0.2 * grab), g.hands[0].set((0.2, 0.22, 0.24, 0.26), 0.2)
    return M


# ---------------------------------------------------------------- your eyelids
class Lids:
    """Two dark curved edges in front of the lens. set(camera matrix, k, glow): k 0 open, 1 shut; glow: fire seen through them."""

    def __init__(self):
        self.m = bpy.data.materials.new("o_lid")
        self.m.use_nodes = True
        nt = self.m.node_tree
        nt.nodes.clear()
        em, ou, tc, no, rp = (nt.nodes.new(q) for q in ("ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 26, 5
        e = rp.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = 0.30, (0.10, 0.006, 0.002, 1), 0.72, (0.62, 0.075, 0.016, 1)
        nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], rp.inputs[0]), nt.links.new(rp.outputs[0], em.inputs["Color"]), nt.links.new(em.outputs[0], ou.inputs["Surface"])
        self.k = em.inputs["Strength"]
        self.o = []
        for s in (-1, 1):
            vs, n = [], 41
            for j in range(12):
                for i in range(n):
                    x = -1 + 2 * i / (n - 1)
                    e_ = -0.0105 * (1 - x * x) * (0.6 if s < 0 else 1.0)          # the edge bows away from the middle
                    vs.append((x * 0.075, s * (-e_ * 1.0 + 0.0 + 0.012 * j), 0))
            f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(11) for i in range(n - 1)]
            o = E.solid("o_lidm", np.array(vs), f, self.m, None)
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.o.append((o, s))

    def set(self, cam=None, k=0.0, glow=0.0, d=0.055):
        self.k.default_value = glow
        for o, s in self.o:
            o.hide_render = o.hide_viewport = cam is None or k <= 0.001
            if not o.hide_render:
                o.matrix_world = cam @ tr((0, s * (0.0600 * (1 - k) - 0.0112 * k * (1.0 if s > 0 else 0.6)), -d))


# ---------------------------------------------------------------- lights on the mountain
class Far_:
    """The line of torches seen from far away. set(t, from, to, camera): which part of the way it covers."""
    N = 54

    def __init__(self, beach):
        self.b = beach
        em, self.k = V.emit("o_farfire", (1.0, 0.42, 0.10), 26)
        self.r = np.random.default_rng(8).random(self.N)
        n = self.N
        self.o = E.solid("o_fars", np.zeros((n * 6, 3)) + (0, 0, -400), [tuple(6 * i + k for k in range(6)) for i in range(n)], em, None, False)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        a = np.arange(6) * PI / 3
        self.hex = np.stack([np.cos(a), 0 * a, np.sin(a) * 1.5], -1) * 0.13

    def set(self, t, head=None, gap=0.0135):
        n = self.N
        self.o.hide_render = self.o.hide_viewport = head is None
        if head is None:
            return
        u = head - gap * np.arange(n) - 0.004 * self.r
        P = self.b.trail(np.clip(u, 0, 1.0))
        P[:, 2] += 0.25 * np.sin(6 * t + 20 * self.r)
        P[(u <= 0) | (u > 1)] = (0, 0, -400)
        v = P[:, None] + self.hex[None] * (1 + 0.35 * np.sin(9 * t + 30 * self.r))[:, None, None]
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()

"""An Irish lane at night, a whitewashed cottage inside and out, the woman who cries, the old man by the fire, the comb and the tongs."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import car as K
import detail as D
import hag as H
import hollow as HO
import hunan as HU
import loch as L
import rider as R
import village as V
import wheat as W

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
RX = 300.0                                                       # the room stands far away from the lane
EX, EY = 3.6, 26.0                                               # the cottage from outside
COMB = (0.10, 2.30)                                              # where it lies
WIN = (-0.45, 0.40, 0.85, 1.65)                                  # window: centre, half width, bottom, top
DOOR = (1.375, 0.425, 0.0, 1.85)
HW, HD, WH, RISE = 2.5, 1.9, 2.15, 1.55                          # half the room, height of the walls, height of the roof
TH = 0.50                                                        # walls half a metre thick


def ss(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def lane(y):
    """Middle of the road."""
    return -1.7 * ss((np.asarray(y, float) - 10.0) / 12.0)


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.abs(x - lane(y))
    z = 0.012 * np.exp(-(d / 0.24) ** 2) - 0.030 * np.exp(-((d - 0.62) / 0.17) ** 2) + 0.11 * ss((d - 1.0) / 0.55) * (1 - 0.9 * ss((y - 18.0) / 3.0) * (x > lane(y)))
    z = z + 0.55 * ss((d - 5) / 25) + 0.022 * np.sin(x * 1.7 + y * 0.6) * np.sin(y * 1.3 - x * 0.4) * ss((d - 1.0) / 1.0) * (1 - 0.8 * ss((y - 18.0) / 3.0) * (x > lane(y)))
    return z


# ---------------------------------------------------------------- materials
def _straw(name, a, b, stretch=(2.0, 46.0, 46.0)):
    m = D.mat(name, a, 0.95, b, 3.0, 0.9)
    nt = m.node_tree
    no, tc = next(n for n in nt.nodes if n.type == "TEX_NOISE"), next(n for n in nt.nodes if n.type == "TEX_COORD")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]), nt.links.new(mp.outputs[0], no.inputs["Vector"])
    return m


def mats():
    m = R.mats(K.mats())
    m.update(lime=D.mat("e_lime", (0.50, 0.49, 0.45), 0.95, (0.27, 0.27, 0.245), 3.2, 0.55, (0.0, 0.75, (0.10, 0.115, 0.075))),
             limei=D.mat("e_limei", (0.47, 0.42, 0.34), 0.95, (0.30, 0.255, 0.195), 2.6, 0.60, (0.0, 0.55, (0.15, 0.12, 0.085))),
             thatch=_straw("e_thatch", (0.115, 0.095, 0.052), (0.048, 0.044, 0.028), (30.0, 2.0, 2.0)), under=_straw("e_under", (0.070, 0.048, 0.026), (0.022, 0.016, 0.010), (34.0, 2.0, 2.0)),
             strand=D.mat("e_strand", (0.150, 0.125, 0.070), 0.9, (0.070, 0.062, 0.036), 20), rope=D.mat("e_rope", (0.120, 0.105, 0.072), 0.95, (0.055, 0.049, 0.034), 60, 0.6),
             sward=D.mat("e_sward", (0.030, 0.052, 0.022), 0.9, (0.012, 0.024, 0.011), 7, 0.9), blade2=D.mat("e_blade", (0.050, 0.092, 0.034), 0.42, (0.024, 0.052, 0.019), 11, 0.1),
             mud=D.mat("e_mud", (0.062, 0.054, 0.043), 0.62, (0.026, 0.023, 0.019), 9, 1.0), iron2=D.mat("e_iron", (0.036, 0.034, 0.033), 0.48, (0.060, 0.044, 0.034), 22, 0.45),
             oak=D.mat("e_oak", (0.100, 0.066, 0.041), 0.75, (0.044, 0.029, 0.019), 9, 0.7), paint2=D.mat("e_paint", (0.150, 0.040, 0.028), 0.55, (0.075, 0.021, 0.016), 14, 0.5),
             earth=D.mat("e_earth", (0.070, 0.053, 0.038), 1.0, (0.036, 0.028, 0.021), 6, 0.6),
             blanket=D.mat("e_blanket", (0.215, 0.046, 0.034), 0.98, (0.125, 0.026, 0.021), 150, 0.8), tweed=D.mat("e_tweed", (0.092, 0.080, 0.060), 1.0, (0.040, 0.036, 0.030), 70, 1.0),
             white=D.mat("e_white", (0.60, 0.585, 0.55), 0.55, (0.42, 0.405, 0.375), 60), aran=D.mat("e_aran", (0.44, 0.405, 0.330), 0.98, (0.30, 0.270, 0.212), 90, 0.9))
    for k in ("iron2",):
        BI._metal(m[k], 0.75)
    st = [D.mat(f"e_rock{k}", c, 0.95, tuple(q * 0.45 for q in c), 6, 0.9) for k, c in enumerate(((0.170, 0.172, 0.160), (0.115, 0.122, 0.112), (0.145, 0.142, 0.120)))]
    m["rocks"] = st
    si = D.mat("e_silver", (0.86, 0.87, 0.85), 0.30, (0.66, 0.68, 0.67), 40, 0.10)
    q = si.node_tree.nodes["Principled BSDF"].inputs
    q["Metallic"].default_value, q["Specular IOR Level"].default_value = 0.72, 0.6
    gm = D.mat("e_gem", (0.02, 0.30, 0.13), 0.08, (0.01, 0.20, 0.09), 10)
    gm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.8
    m["silver"], m["gem"] = si, gm
    for k in ("lime", "thatch", "strand", "rope", "sward", "blade2", "mud", "paint2"):
        BI.air(m[k], 0.030, 0.92)
    for q in st:
        BI.air(q, 0.030, 0.92)
    return m


# ---------------------------------------------------------------- small things
def tubes(name, lines, r, m, par=None, sides=5):
    """Many thin tubes as one mesh. lines: list of point lists."""
    vs, fs = [], []
    a = 2 * np.pi * np.arange(sides) / sides
    for ln in lines:
        P = np.array(ln, float)
        n, b = len(P), len(vs) and sum(len(v) for v in vs)
        t = np.gradient(P, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        u = np.cross(t, np.array((0.13, 0.27, 0.95)))
        u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9
        w = np.cross(t, u)
        vs.append((P[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])).reshape(-1, 3))
        fs += [(b + j * sides + i, b + j * sides + (i + 1) % sides, b + (j + 1) * sides + (i + 1) % sides, b + (j + 1) * sides + i) for j in range(n - 1) for i in range(sides)]
    return solid(name, np.concatenate(vs), fs, m, par)


def solid(name, v, f, m, par=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v).tolist(), [], [tuple(q) for q in f])
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth))
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = par
    bpy.context.scene.collection.objects.link(o)
    return o


def ribbons(name, P, w, m, par=None):
    """P: (hairs, points, 3); w: half width per point."""
    n, k = P.shape[:2]
    t = np.gradient(P, axis=1)
    sd = np.cross(t, np.random.default_rng(3).normal(size=(n, 1, 3)))
    sd /= np.linalg.norm(sd, axis=2)[..., None] + 1e-9
    v = np.concatenate([P - sd * w[None, :, None], P + sd * w[None, :, None]], 1).reshape(-1, 3)
    j = np.arange(k - 1)
    b = np.arange(n)[:, None] * 2 * k
    f = np.stack([b + j, b + j + 1, b + k + j + 1, b + k + j], -1).reshape(-1, 4)
    return solid(name, v, f, m, par)


def cards(rng, spots, col=(0.62, 0.86, 0.80)):
    """Low mist in soft sheets. spots: (x, y, half width, height, strength). Returns the sockets that move them."""
    out = []
    for k, (x, y, hw, h, st) in enumerate(spots):
        m = bpy.data.materials.new(f"e_mist{k}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        N, ln = (lambda q: nt.nodes.new(q)), nt.links.new
        co, sx, mp, no, mr, up, dn, sd, m1, m2, m3, m4, ab, tr_, em, ad, ou = (N(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMapRange",
                                                                               "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
        mp.inputs["Scale"].default_value = (0.20, 1.0, 0.70)
        mp.inputs["Location"].default_value = (k * 3.1, 0, 0)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 4
        for q in (mr, up, dn, sd):
            q.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.34, 0.72
        up.inputs["From Min"].default_value, up.inputs["From Max"].default_value = 0.0, 0.25 * h
        dn.inputs["From Min"].default_value, dn.inputs["From Max"].default_value, dn.inputs["To Min"].default_value, dn.inputs["To Max"].default_value = 0.25 * h, h, 1.0, 0.0
        sd.inputs["From Min"].default_value, sd.inputs["From Max"].default_value, sd.inputs["To Min"].default_value, sd.inputs["To Max"].default_value = 0.45 * hw, hw, 1.0, 0.0
        ab.operation = "ABSOLUTE"
        for q in (m1, m2, m3, m4):
            q.operation = "MULTIPLY"
        m3.inputs[1].default_value = st
        ln(co.outputs["Object"], sx.inputs[0]), ln(co.outputs["Object"], mp.inputs["Vector"]), ln(mp.outputs[0], no.inputs["Vector"]), ln(no.outputs["Fac"], mr.inputs["Value"]), ln(sx.outputs["X"], ab.inputs[0]), ln(ab.outputs[0], sd.inputs["Value"])
        ln(sx.outputs["Z"], up.inputs["Value"]), ln(sx.outputs["Z"], dn.inputs["Value"]), ln(up.outputs[0], m1.inputs[0]), ln(dn.outputs[0], m1.inputs[1]), ln(m1.outputs[0], m2.inputs[0]), ln(mr.outputs[0], m2.inputs[1])
        ln(m2.outputs[0], m4.inputs[0]), ln(sd.outputs[0], m4.inputs[1]), ln(m4.outputs[0], m3.inputs[0])
        ln(m3.outputs[0], em.inputs["Strength"]), ln(tr_.outputs[0], ad.inputs[0]), ln(em.outputs[0], ad.inputs[1]), ln(ad.outputs[0], ou.inputs["Surface"])
        em.inputs["Color"].default_value = (*col, 1)
        o = V.grid("b_mist", 2, 2, lambda u, v, h=h, hw=hw: (-hw + 2 * hw * u, 0 * u, h * v), m)
        o.location = (x, y, 0.0)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        out.append((o, mp.inputs["Location"], 0.05 + 0.02 * (k % 4), m3.inputs[1], st, k * 3.1))
    return out


class Puffs:
    """Dust or smoke that hides what is behind it. set(k, at, camera, radius, how thick, colour)."""

    def __init__(self, name, n, soft=False):
        """soft: the edge of the disc itself can never show, however thick the smoke."""
        self.p = []
        for k in range(n):
            m = bpy.data.materials.new(f"{name}{k}")
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            N, ln = (lambda q: nt.nodes.new(q)), nt.links.new
            co, le, fa, no, mu, m2, cl, tr_, em, mx, ou = (N(q) for q in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeTexNoise", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeClamp", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
            le.operation, mu.operation, m2.operation, fa.interpolation_type = "LENGTH", "MULTIPLY", "MULTIPLY", "SMOOTHSTEP"
            fa.inputs["From Min"].default_value, fa.inputs["From Max"].default_value, fa.inputs["To Min"].default_value, fa.inputs["To Max"].default_value = 0.05, 0.74, 1.0, 0.0
            no.noise_dimensions = "4D"
            no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.7, 5
            no.inputs["W"].default_value = k * 7.3
            rp = N("ShaderNodeMapRange")
            rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value = 0.22, 0.56
            pu, ps = N("ShaderNodeMath"), N("ShaderNodeMath")              # the noise eats into the edge, so it is never a round ball
            pu.operation, pu.inputs[1].default_value, pu.inputs[2].default_value, ps.operation = "MULTIPLY_ADD", -1.9, 0.95, "ADD"
            ln(co.outputs["Object"], le.inputs[0]), ln(co.outputs["Object"], no.inputs["Vector"]), ln(no.outputs["Fac"], rp.inputs["Value"]), ln(no.outputs["Fac"], pu.inputs[0]), ln(pu.outputs[0], ps.inputs[0]), ln(le.outputs["Value"], ps.inputs[1]), ln(ps.outputs[0], fa.inputs["Value"])
            ln(fa.outputs[0], mu.inputs[0]), ln(rp.outputs[0], mu.inputs[1]), ln(mu.outputs[0], m2.inputs[0]), ln(m2.outputs[0], cl.inputs[0]), ln(cl.outputs[0], mx.inputs[0]), ln(tr_.outputs[0], mx.inputs[1]), ln(em.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
            if soft:
                ed, m3 = N("ShaderNodeMapRange"), N("ShaderNodeMath")
                ed.interpolation_type, m3.operation = "SMOOTHSTEP", "MULTIPLY"
                ed.inputs["From Min"].default_value, ed.inputs["From Max"].default_value, ed.inputs["To Min"].default_value, ed.inputs["To Max"].default_value = 0.45, 0.97, 1.0, 0.0
                ln(le.outputs["Value"], ed.inputs["Value"]), ln(cl.outputs[0], m3.inputs[0]), ln(ed.outputs["Result"], m3.inputs[1]), ln(m3.outputs[0], mx.inputs[0])
            bpy.ops.mesh.primitive_circle_add(vertices=40, radius=1, fill_type="NGON")
            o = bpy.context.object
            o.name = name
            o.data.materials.append(m)
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            self.p.append((o, m2.inputs[1], em.inputs["Color"], no.inputs["W"], k * 7.3))
        self.hide()

    def hide(self):
        for o, *_ in self.p:
            o.hide_render = o.hide_viewport = True

    def set(self, k, at, cam, r, a, col, w=0.0):
        o, st, cl, ww, w0 = self.p[k]
        o.hide_render = o.hide_viewport = a < 0.004
        o.matrix_world = tr(at) @ (Vector(cam) - Vector(at)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(k * 1.7, 4, "Z") @ Matrix.Scale(r, 4)
        st.default_value, ww.default_value = a, w0 + w
        cl.default_value = (*col, 1)


class Specks:
    """Bits of straw and grit that fall. set(list of places, turn)."""

    def __init__(self, name, n, m, size=0.010, seed=5, thin=0.10):
        r = np.random.default_rng(seed)
        self.n = n
        a, b = r.normal(size=(n, 3)), r.normal(size=(n, 3))
        a /= np.linalg.norm(a, axis=1)[:, None]
        b = np.cross(a, b)
        b /= np.linalg.norm(b, axis=1)[:, None]
        sz = size * r.uniform(0.35, 1.5, (n, 1))
        self.a, self.b, self.r = a * sz, b * sz * thin, r.random((n, 4))
        self.o = solid(name, np.zeros((n * 4, 3)) + (0, -400, 0), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], m, None, False)

    def set(self, P=None, spin=0.0):
        self.o.hide_render = self.o.hide_viewport = P is None
        if P is None:
            return
        q = spin * (0.5 + self.r[:, 3:4] * 2) * 6
        a, b = self.a * np.cos(q) + self.b / 0.10 * np.sin(q), self.b
        v = np.stack([P - a - b, P + a - b, P + a + b, P - a + b], 1).reshape(-1, 3)
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()


def candle(x, y, z, m):
    ring = lambda p: [[(x + C(t) * r, y + S(t) * r, z + zz) for t in [2 * PI * i / 36 for i in range(36)]] for zz, r in p]    # noqa: E731
    wx = D.mat("e_wax", (0.62, 0.55, 0.40), 0.5, (0.50, 0.43, 0.30), 20)
    out = [D.loft("e_saucer", ring([(0.0, 0.030), (0.004, 0.040), (0.016, 0.060), (0.019, 0.061), (0.009, 0.040), (0.008, 0.002)]), m["oak"], None),
           D.loft("e_candle", ring([(0.008, 0.026), (0.012, 0.0205), (0.03, 0.0190), (0.100, 0.0180), (0.106, 0.0160), (0.102, 0.012), (0.101, 0.001)]), wx, None),
           D.tube("e_wick", [Vector((x, y, z + 0.100)), Vector((x + 0.001, y, z + 0.113))], 0.0013, m["cut"], None)]
    fm, _ = V.emit("e_flame", (1.0, 0.55, 0.17), 20)
    fl = D.loft("e_flamec", ring([(0.109, 0.0016), (0.116, 0.0058), (0.125, 0.0066), (0.138, 0.0040), (0.154, 0.0006)]), fm, None)
    ld = bpy.data.lights.new("e_candle", "POINT")
    ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.55, 0.22), 0.012, 3.0
    lo = bpy.data.objects.new("e_candle", ld)
    lo.location = (x, y, z + 0.132)
    bpy.context.scene.collection.objects.link(lo)
    return out, fl, lo


# ---------------------------------------------------------------- the comb and the tongs
def comb(m, name="comb"):
    """Long side along X, teeth down -Z, 12 cm wide. The hand holds the back at z = 0.012."""
    e = H.empty(name)
    top = lambda x: 0.022 + 0.013 * C(x / 0.060 * PI / 2) ** 0.8 + 0.0022 * abs(S(x / 0.060 * PI * 2.0))    # noqa: E731
    rows = []
    for i in range(80):
        x = -0.0600 + 0.1200 * i / 79
        h, t = top(x * 0.998), 0.0021 + 0.0009 * C(x / 0.060 * PI / 2)
        q = [(-t, 0.001), (-t * 1.05, h * 0.5), (-t, h - 0.0012), (-t * 0.5, h), (t * 0.5, h), (t, h - 0.0012), (t * 1.05, h * 0.5), (t, 0.001), (t * 0.6, -0.0005), (-t * 0.6, -0.0005)]
        rows.append([(x, y, z) for y, z in q])
    D.loft("comb_back", rows, m["silver"], e)
    vs, fs = [], []
    N = 25
    for k in range(-1, N + 1):                                    # the teeth, the last one on each side thicker
        big = k in (-1, N)
        x, w, L_ = (-0.0572 if k < 0 else 0.0572) if big else -0.0500 + 0.1000 * k / (N - 1), 0.0028 if big else 0.00115, 0.0400 if big else 0.0385
        b = len(vs)
        for z, q in ((0.002, 1.0), (-L_ * 0.6, 0.85), (-L_ * 0.93, 0.50), (-L_, 0.18)):
            vs += [(x - w * q, -0.0013 * q, z), (x + w * q, -0.0013 * q, z), (x + w * q, 0.0013 * q, z), (x - w * q, 0.0013 * q, z)]
        fs += [(b + 4 * j + i, b + 4 * j + (i + 1) % 4, b + 4 * j + 4 + (i + 1) % 4, b + 4 * j + 4 + i) for j in range(3) for i in range(4)] + [(b + 12, b + 13, b + 14, b + 15)]
    solid("comb_teeth", vs, fs, m["silver"], e, False)
    for s in (-1, 1):                                            # the pattern: a border, a running scroll, a green stone
        y = s * 0.0031
        ln = [[(x, s * 0.0024, top(x) - 0.0022) for x in np.linspace(-0.0560, 0.0560, 60)], [(x, s * 0.0024, 0.0040) for x in np.linspace(-0.0565, 0.0565, 40)]]
        for k in range(-3, 4):
            if k:
                cx, cz, g = k * 0.0145, 0.0128 + 0.0030 * (1 - abs(k) / 4), 1 if k > 0 else -1
                ln.append([(cx + g * (0.0062 - 0.0050 * u) * C(u * 11 + 0.3), y * 0.92, cz + (0.0055 - 0.0045 * u) * S(u * 11 + 0.3)) for u in np.linspace(0, 1, 40)])
                ln.append([(cx - g * 0.0145 * u + g * 0.0030, y * 0.88, cz - 0.0050 * S(PI * u)) for u in np.linspace(0, 0.85, 14)])
        tubes("comb_scroll", ln, 0.00085, m["silver"], e, 6)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1, location=(0, s * 0.0022, 0.0185))
        o = bpy.context.object
        o.name, o.scale, o.parent = "comb_gem", (0.0062, 0.0028, 0.0062), e
        o.data.materials.append(m["gem"])
        bpy.ops.object.shade_smooth()
        tubes("comb_ringt", [[(0.0070 * C(a), s * 0.0026, 0.0185 + 0.0070 * S(a)) for a in np.linspace(0, 2 * PI, 30)]], 0.0010, m["silver"], e, 6)
    return e


class Tongs:
    """Long iron fire tongs. Handle at the origin, tips along +X. set(ruin 0..1, open 0..1)."""
    N, K, LEN = 90, 12, 0.60

    def __init__(self, m):
        self.root = H.empty("tongs")
        n, k = self.N, self.K
        f = [(a * n * k + j * k + i, a * n * k + j * k + (i + 1) % k, a * n * k + (j + 1) * k + (i + 1) % k, a * n * k + (j + 1) * k + i) for a in range(2) for j in range(n - 1) for i in range(k)]
        f += [tuple(a * n * k + i for i in range(k)) for a in range(2)] + [tuple(a * n * k + (n - 1) * k + i for i in range(k)) for a in range(2)]
        self.o = solid("tongs_arms", np.zeros((2 * n * k, 3)), f, m["iron2"], self.root)
        rows = [[(x, C(a) * r, S(a) * r) for a in [2 * PI * i / 22 for i in range(22)]] for x, r in ((-0.128, 0.002), (-0.126, 0.010), (-0.116, 0.0145), (-0.104, 0.011), (-0.098, 0.0082), (-0.060, 0.0088), (0.0, 0.0094), (0.040, 0.0092), (0.052, 0.0165), (0.068, 0.0175), (0.076, 0.009))]
        D.loft("tongs_grip", rows, m["iron2"], self.root)
        D.tube("tongs_pin", [Vector((0.060, 0, -0.024)), Vector((0.060, 0.0003, 0.024))], 0.0062, m["iron2"], self.root)
        self.last = None
        self.set(0.0, 0.3)

    def tip(self, k=0.0):
        """Middle between the tips, on the straight tongs."""
        return Vector((self.LEN - 0.012, 0, 0))

    def set(self, k, op=0.3):
        if (k, op) == self.last:
            return
        self.last = (k, op)
        n, s = self.N, np.linspace(0.060, self.LEN, self.N)
        u = np.clip((s - 0.150) / (self.LEN - 0.150), 0, 1)
        th = k * (2.75 * u ** 1.4 + 0.22 * np.sin(u * 17))         # the whole thing curls up
        ds = s[1] - s[0]
        cx, cz = 0.060 + np.cumsum(np.cos(th)) * ds - ds, np.cumsum(np.sin(th)) * ds
        cy = k * 0.045 * np.sin(u * 6.0) * u
        cen = np.stack([cx, cy, cz], 1)
        T = np.gradient(cen, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        nr = np.stack([-T[:, 2], 0 * s, T[:, 0]], 1)
        nr /= np.linalg.norm(nr, axis=1)[:, None]
        bi = np.cross(T, nr)
        ph = k * 9.0 * u                                           # and round itself
        gap = (0.0100 + (0.020 + 0.022 * op) * np.sin(PI * np.clip(u * 0.98 + 0.02, 0, 1)) ** 0.8 * (1 - 0.35 * k) + 0.012 * op * u) + 0.016 * k * u * np.abs(np.sin(u * 11))
        gap = np.where(s < 0.150, 0.0100 + 0 * s, gap)
        v = []
        a = 2 * np.pi * np.arange(self.K) / self.K
        disc = ss((s - self.LEN + 0.040) / 0.012) * np.sqrt(np.clip(1 - ((s - self.LEN + 0.018) / 0.0185) ** 2, 0, 1)) * (s > self.LEN - 0.037)
        for sg in (1, -1):
            d1 = sg * (np.cos(ph)[:, None] * nr + np.sin(ph)[:, None] * bi)
            d2 = np.cross(T, d1)
            c = cen + d1 * (gap - 0.0050 * disc * (1 - op))[:, None]
            r1, r2 = 0.0074 - 0.0036 * disc, 0.0080 + 0.0135 * disc
            if sg < 0:                                             # one arm has snapped
                cut = np.clip((s - self.LEN * (1.02 - 0.26 * min(1, k * 1.2))) / 0.01, 0, 1) * (k > 0.05)
                r1, r2 = r1 * (1 - 0.96 * cut), r2 * (1 - 0.96 * cut)
                j0 = int(np.argmax(cut > 0.5)) if cut.max() > 0.5 else n
                c[j0:] = c[min(j0, n - 1)]
            v.append((c[:, None] + r1[:, None, None] * np.cos(a)[None, :, None] * d1[:, None] + r2[:, None, None] * np.sin(a)[None, :, None] * d2[:, None]).reshape(-1, 3))
        self.o.data.vertices.foreach_set("co", np.concatenate(v).astype(np.float32).ravel())
        self.o.data.update()


def myhand(name, m, skin, nail, wool, s=1, cuff=0.088, length=0.92, **kw):
    """A hand seen from its owner, in a sleeve."""
    h = B.Hand(name, skin, nail, s=s, arm=0.34, **kw)
    rows = []
    for j in range(92):
        u = j / 91
        z = -cuff - length * u
        r = 0.0370 + 0.016 * min(1, u * 12) + 0.014 * u
        rib = 0.0016 if u < 0.07 else 0.0007
        rows.append([(C(a) * r * (1 + rib / r * S(a * 26)) * (1 + 0.03 * noise.noise((C(a) * 2, S(a) * 2, u * 20))), S(a) * r * 0.90 * (1 + rib / r * S(a * 26)), z + 0.004 * (j == 0)) for a in [2 * PI * i / 104 for i in range(104)]])
    o = D.loft(name + "_sleeve", rows, wool, h.root, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    return h


def clasp(M, i, zs, A0, G, A, side, back=0.066, off=0.027, hint=(0.55, 0.45, -0.60), bend=0.55, start=(0, -1, 0)):
    """The hand of arm i (0 right, 1 left) in a fist round something that runs along A through G. side: which way the palm looks (local)."""
    R3 = M.to_3x3().normalized()
    A = Vector(A).normalized()
    sd = (-1, 1)[i]
    sh = M @ Vector((sd * 0.146, 0.004, zs - 0.034))
    F = R3 @ Vector(start)
    q = R3 @ Vector((sd * hint[0], hint[1], hint[2]))
    pn = R3 @ Vector(side)
    for _ in range(12):
        Fp = (F - A * F.dot(A) * (1 - bend)).normalized()
        n = (pn - Fp * pn.dot(Fp)).normalized()
        w = Vector(G) - Fp * back - n * off
        v = w - sh
        ln = min(v.length, 2 * A0 - 0.003)
        v = v.normalized()
        hp = q - v * q.dot(v)
        el = sh + v * ln / 2 + hp.normalized() * math.sqrt(max(1e-6, A0 ** 2 - ln * ln / 4))
        F = (F * 0.5 + (sh + v * ln - el).normalized() * 0.5).normalized()
    return B.grip(w, Fp, n)


# ---------------------------------------------------------------- the woman who cries
BACK = [(-0.105, 0.072, 0.072), (-0.129, 0.120, 0.092), (-0.167, 0.190, 0.124), (-0.250, 0.230, 0.154), (-0.595, 0.266, 0.216), (-1.035, 0.356, 0.316)]    # below the middle of the head: half width, half depth of the cloak
CHEST = [(-0.105, 0.070, 0.060), (-0.150, 0.150, 0.082), (-0.190, 0.190, 0.098), (-0.255, 0.200, 0.114), (-0.335, 0.200, 0.122), (-0.435, 0.190, 0.124), (-0.53, 0.200, 0.142), (-0.65, 0.240, 0.184), (-0.85, 0.290, 0.240)]


def tresses(name, parent, hc, m, n, seed, length=0.74, width=0.0010, smooth=0):
    """Very long silver hair in locks: over the cloak behind, down her chest in front. Shape keys: wind, wind2, and nod, turn, tilt,
    which keep the long part hanging still while the head moves."""
    r = np.random.default_rng(seed)
    HRX = np.array((0.080, 0.098, 0.122)) * 1.045
    d = r.normal(size=(3000, 3))
    d /= np.linalg.norm(d, axis=1)[:, None]
    bald = lambda v: (v[:, 2] < -0.42) | ((v[:, 1] < -0.52) & (v[:, 2] < 0.60)) | ((v[:, 1] < 0.02) & (v[:, 2] < 0.05))    # noqa: E731
    d = d[~bald(d)][:760]
    st, u = 34, np.linspace(0, 1, 34)
    V0, V1, V2, F, b = [], [], [], [], 0
    tabs = [[np.array(q) for q in zip(*t[::-1])] for t in (BACK, CHEST)]
    for q in d:
        side = 1.0 if q[0] > 0.0 else -1.0
        s_, w_, ph = r.random(), r.random(), 3 * q[0] + 2 * q[1]
        front = q[1] < 0.06 + 0.12 * r.normal()
        ln = length * (r.uniform(0.60, 1.10) if front else r.uniform(0.72, 1.16))
        bz, bw, bd = tabs[int(front)]
        p = q * HRX
        Pc = [p.copy()]
        dirn = q * np.array((0.6, 0.6, 0.2)) + np.array((side * (0.16 + 0.10 * w_) * min(1.0, abs(q[0]) * 2.5) if q[1] > 0.1 or front else side * 0.30, 0.02 if front else 0.12, 0.10))
        for j in range(1, st):
            dirn = dirn * 0.70 + np.array((0, 0, -1.0)) * 0.30
            x = p + dirn / np.linalg.norm(dirn) * ln / (st - 1)
            e = x / HRX
            Rr, lim = np.linalg.norm(e), 1.035 + 0.045 * s_
            if x[1] > -0.045 or x[2] > 0.045:
                if Rr < lim:
                    x = e / Rr * lim * HRX
            elif abs(x[0]) < 0.069 and x[2] < 0.045:
                x[0] = side * (0.069 + 0.010 * s_)
            k = ss((-0.040 - x[2]) / 0.115)
            if k > 0:
                w, dp = np.interp(x[2], bz, bw), np.interp(x[2], bz, bd) * (1.0 if front else 1.10) + (0.006 if front else 0.010) + 0.012 * s_
                xx = side * np.clip(abs(x[0]), 0.040 + 0.055 * w_, 0.066 + 0.066 * w_) if front else np.clip(x[0] * 1.10, -0.175, 0.175)
                yy = dp * math.sqrt(max(0.05, 1 - min(1, abs(xx) / w) ** 2))
                x[0] += (xx - x[0]) * k * (0.35 if k < 1 else 0.5)
                x[1] += ((-yy if front else yy) - x[1]) * k * (0.45 if k < 1 else 0.7)
            p = x
            Pc.append(x.copy())
        Pc = np.array(Pc)
        for _ in range(smooth):
            Pc[1:-1] = (Pc[:-2] + 2 * Pc[1:-1] + Pc[2:]) / 4
        low = np.clip((-0.02 - Pc[:, 2]) / 0.12, 0, 1)[:, None]
        Pc[:, 0] += low[:, 0] * (0.010 * np.sin(u * 9 + ph * 4 + 3 * s_) + 0.005 * np.sin(u * 21 + ph * 9))
        out = -1.0 if front else 1.0
        for _ in range(n // len(d)):
            v = q + r.normal(size=3) * 0.095
            v /= np.linalg.norm(v)
            if (v[1] < -0.50 and v[2] < 0.60) or v[2] < -0.5:
                continue
            c, off = r.uniform(0.84, 1.0), (v - q) * HRX * (1.03 + 0.04 * r.random())
            P = np.stack([np.interp(u * c, u, Pc[:, i]) for i in range(3)], 1)
            lw = np.interp(u * c, u, low[:, 0])[:, None]
            tail = (1 - 0.72 * u ** 1.6)[:, None]
            P = P + (off * (1 - lw) + np.array((off[0] * 0.95, out * (abs(off[1]) * 0.35 + 0.007 * r.random()), 0)) * lw) * tail
            P = P + np.stack([np.sin(u * 17 + 6.3 * r.random()), np.sin(u * 13 + 6.3 * r.random()) * 0.4, 0 * u], 1) * 0.0014 * lw + r.normal(size=P.shape) * 0.00025
            t = np.gradient(P, axis=0)
            sd = np.cross(t, P + np.array((0, 0, 0.05)))
            sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
            w = (width * (1 - 0.75 * u ** 2.5))[:, None]
            k = (np.clip((u - 0.12) / 0.88, 0, 1) ** 1.6)[:, None]
            a1 = k * np.array((0.075 + 0.030 * S(ph * 3), (-0.030 if front else 0.050) + 0.020 * C(ph * 2), 0.012 + 0.02 * s_))
            a2 = k * (np.sin(u * 7 + ph * 2)[:, None] * np.array((0.026, 0.0, 0.0)) + np.array((-0.012, 0.0, 0.0)))
            V0.append(np.concatenate([P - sd * w, P + sd * w]))
            V1.append(np.concatenate([a1, a1])), V2.append(np.concatenate([a2, a2]))
            F += [(b + j, b + j + 1, b + st + j + 1, b + st + j) for j in range(st - 1)]
            b += 2 * st
    V0, V1, V2 = np.concatenate(V0) + np.array(hc), np.concatenate(V1), np.concatenate(V2)
    o = solid(name, V0, F, m, parent)
    o.shape_key_add(name="Basis")
    keys = []
    zr = V0[:, 2] - 0.0                                           # from the neck, round which the head turns
    kk = ss((0.02 - zr) / 0.12)
    nod, trn, tlt = (np.zeros_like(V0) for _ in range(3))
    nod[:, 1], trn[:, 0], trn[:, 1], tlt[:, 0] = zr * kk, V0[:, 1] * kk, -V0[:, 0] * kk, -zr * kk
    for nm, a in (("wind", V1), ("wind2", V2), ("nod", nod), ("turn", trn), ("tilt", tlt)):
        k = o.shape_key_add(name=nm)
        k.data.foreach_set("co", (V0 + a).astype(np.float32).ravel())
        k.slider_min, k.slider_max = -2.0, 2.0
        keys.append(k)
    import bmesh
    bm = bmesh.new()                                              # what lies under the strands
    bmesh.ops.create_uvsphere(bm, u_segments=60, v_segments=44, radius=1.025)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.62 or (v.co.y < -0.50 and v.co.z < 0.62) or (v.co.y < 0.0 and v.co.z < 0.04) or (v.co.y < 0.35 and v.co.z < -0.35)], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.080, v.co.y * 0.098, v.co.z * 0.122)) + Vector(hc)
    cap = D.obj(name + "_cap", bm, m, parent)
    return [o, cap], keys


def cloak(name, m, parent, prof, ops, seed=1, folds=1.0, hood=True):
    """Hangs from the shoulders, open in front. prof as in rider.coat; ops: (u, opening in degrees from the front)."""
    e = H.empty(name, parent)
    rows = []
    for j in range(90):
        u = j / 89
        w, d, z, yc = D.interp(prof, u)
        op = math.radians(float(np.interp(u, *zip(*ops))))
        row = []
        for i in range(170):
            q = i / 169
            a = -PI / 2 + op + (2 * PI - 2 * op) * q
            f = folds * min(1, u * 1.3) * (0.055 * S(a * 9 + 1.6 * noise.noise((C(a), S(a), seed))) + 0.060 * noise.noise((C(a) * 2.5, S(a) * 2.5, u * 2 + seed)))
            row.append((C(a) * w * (1 + f), yc + S(a) * d * (1 + f), z + (0.014 * noise.noise((C(a) * 4, S(a) * 4, 3)) if j == 89 else 0)))
        rows.append(row)
    o = D.loft(name + "_c", rows, m, e, cap=False, closed=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    if hood:
        w0, d0, z0, y0 = prof[0]  if len(prof[0]) == 4 else prof[0][1:]
        rows = []
        for r_, dz in ((-0.004, -0.012), (0.004, 0.012), (0.020, 0.024), (0.042, 0.018), (0.060, -0.006), (0.060, -0.034), (0.046, -0.050)):
            rows.append([(C(a) * (w0 + r_ * (0.7 + 0.5 * max(0, S(a)))), S(a) * (d0 + r_ * (0.6 + 0.9 * max(0, S(a)))) + y0, z0 + dz * (0.8 + 0.5 * max(0, S(a))) + 0.004 * S(a * 9)) for a in [math.radians(-90 + 26 + (360 - 52) * i / 90) for i in range(91)]])
        D.loft(name + "_h", rows, m, e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    return e


class Ban(R.Girl):
    def __init__(self, m):
        pale = D.mat("ban_skin", (0.62, 0.575, 0.540), 0.40, (0.535, 0.480, 0.455), 34, 0.05)
        green = D.mat("ban_dress", (0.030, 0.092, 0.056), 0.85, (0.015, 0.052, 0.034), 30, 0.35)
        sil = D.mat("ban_hair", (0.60, 0.615, 0.62), 0.36, (0.40, 0.42, 0.43), 90, 0.3)
        sil.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.5
        wool = D.mat("ban_cloak", (0.105, 0.112, 0.116), 0.98, (0.058, 0.063, 0.068), 150, 0.7)
        for q in (pale, green, sil, wool):
            BI.air(q, 0.030, 0.92)
        self.mm = mm = dict(m, skin=pale, dress=green, knit=green, linen=green, hair=sil, nail=D.mat("ban_nail", (0.50, 0.46, 0.45), 0.3), shoe=wool)
        super().__init__(mm, "ban", False, False, {}, 3)
        for o in [o for o in self.head.children_recursive if o.name.startswith("h_brow")] + [self.collar] + self.cardi + self.short:
            bpy.data.objects.remove(o)
        self.cardi, self.short = [], []
        hc = self.hc
        self.tress, self.wind = tresses("ban_hair", self.head, hc, sil, 15000, 4)
        for s in (-1, 1):                                          # brows that ask for something
            D.tube("ban_brow", [hc + Vector((s * x, y, z)) for x, y, z in ((0.0110, -0.0920, 0.0395), (0.0230, -0.0905, 0.0385), (0.0385, -0.0815, 0.0345), (0.0490, -0.0695, 0.0275))], 0.0016, D.mat("ban_browm", (0.33, 0.33, 0.33), 0.7), self.head)
        for o in [o for o in self.head.children_recursive if o.name.startswith("h_iris")]:
            o.data.materials[0] = D.mat("ban_iris", (0.17, 0.27, 0.25), 0.08, (0.075, 0.130, 0.125), 300)
        lid = D.mat("ban_lid", (0.50, 0.375, 0.355), 0.45, (0.43, 0.315, 0.300), 34, 0.05)
        BI.air(lid, 0.030, 0.92)
        for o in [o for o in self.head.children_recursive if o.name.startswith("h_lidm")]:
            o.data.materials[0] = lid
        face = [o for o in self.head.children if o.name.startswith("h_face")][0]
        self.redden(face)
        wet = D.mat("ban_tear", (0.80, 0.83, 0.82), 0.04)
        wet.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
        wet.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.42
        bpy.context.view_layer.update()
        self.tears = []
        for s in (-1, 1):
            pts = []
            for u in np.linspace(0, 1, 9):
                x, z = s * (0.370 + 0.055 * S(u * 2.2) + 0.012 * S(u * 9)), -0.120 - 0.44 * u
                hit, at, n, _ = face.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
                if hit:
                    pts.append(face.matrix_local @ (at - n * 0.001))
            if len(pts) > 3:
                self.tears.append(D.tube("ban_tears", pts, 0.0012, wet, self.head))
        R.sweep("ban_skirt", [(0, 0, 0.035), (0, 0, 0.30), (0, 0, 0.62), (0, 0, 0.84), (0, 0, 0.95), (0, 0, 1.005)], [(0.335, 0.300, 2.0), (0.312, 0.268, 1.9), (0.262, 0.215, 1.6), (0.212, 0.168, 1.1), (0.160, 0.125, 0.6), (0.1330, 0.1030, 0.3)], green, self.root, seed=4, hem=0.02)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(self.dress.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.962], context="VERTS")
        bm.to_mesh(self.dress.data)
        bm.free()
        belt = D.mat("ban_belt", (0.30, 0.285, 0.235), 0.8, (0.085, 0.080, 0.062), 170, 0.7)
        BI.air(belt, 0.030, 0.92)
        D.loft("ban_beltr", [[(C(t) * (0.1375 + g), 0.0005 + S(t) * (0.1070 + g), z) for t in [2 * PI * i / 70 for i in range(70)]] for z, g in ((0.985, 0.0), (0.987, 0.004), (1.000, 0.005), (1.017, 0.0025), (1.019, -0.002))], belt, self.root, cap=False)
        for lg in self.legs:
            for o in list(lg.children):
                bpy.data.objects.remove(o)
        nv = len(face.data.vertices)
        base = np.empty(nv * 3)
        face.data.shape_keys.key_blocks[0].data.foreach_get("co", base)
        base = base.reshape(-1, 3)
        ax, z, fr = np.abs(base[:, 0]), base[:, 2], np.clip(-base[:, 1] * 3, 0, 1)
        dz = -0.075 * np.exp(-((ax - 0.27) / 0.10) ** 2 - ((z + 0.44) / 0.085) ** 2) + 0.016 * np.exp(-(ax / 0.12) ** 2 - ((z + 0.44) / 0.07) ** 2)
        self.wail(face, base)
        self.sad = face.shape_key_add(name="sad")
        self.sad.data.foreach_set("co", (base + np.stack([0 * z, 0 * z, dz * fr], 1)).astype(np.float32).ravel())
        self.sad.value = 1.0
        prof = [(0.0, 0.066, 0.064, 1.350, 0.004), (0.045, 0.116, 0.088, 1.326, 0.004), (0.09, 0.186, 0.120, 1.288, 0.006), (0.16, 0.226, 0.150, 1.205, 0.010), (0.50, 0.262, 0.212, 0.86, 0.012), (0.80, 0.352, 0.312, 0.42, 0.010), (1.0, 0.415, 0.372, 0.09, 0.010)]
        self.cloak = cloak("ban_cloak", wool, self.root, prof, [(0, 22), (0.05, 46), (0.12, 76), (0.45, 80), (1.0, 62)], 5, hood=False)
        P = [(x, -0.080 - 0.030 * (1 - (x / 0.062) ** 2) ** 0.5, 1.316 - 0.016 * (1 - (x / 0.062) ** 2)) for x in np.linspace(-0.062, 0.062, 24)]
        tubes("ban_chain", [P], 0.0030, m["silver"], self.root, 6)
        for s in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=(s * 0.064, -0.082, 1.316))
            o = bpy.context.object
            o.name, o.scale, o.parent = "ban_clasp", (0.011, 0.0055, 0.011), self.root
            o.data.materials.append(m["silver"])
            bpy.ops.object.shade_smooth()

    def wail(self, o, base):
        """Her mouth opens to cry: a long oval, the jaw drops. (The face it is borrowed from could only grin.)"""
        x, y, z = base[:, 0], base[:, 1], base[:, 2]
        fr = np.clip(-y * 4, 0, 1)
        r = np.sqrt((x / (0.135 - 0.02 * np.clip((z + 0.5) / 0.1, 0, 1))) ** 2 + ((z + 0.555) / 0.140) ** 2)
        jaw = ss((-0.47 - z) / 0.22)
        dy = 0.15 * ss((1.0 - r) / 0.45) - 0.040 * np.exp(-((r - 1.16) / 0.17) ** 2) + 0.030 * np.exp(-((np.abs(x) - 0.47) / 0.12) ** 2 - ((z + 0.36) / 0.20) ** 2)
        q = base + np.stack([0 * x, dy * fr, -0.075 * jaw * fr], 1)
        o.data.shape_keys.key_blocks["smile"].data.foreach_set("co", q.astype(np.float32).ravel())
        me = o.data
        vi = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", vi)
        c = np.empty(len(me.loops) * 4)
        me.color_attributes["dark0"].data.foreach_get("color", c)
        c = c.reshape(-1, 4)
        c[:, :3] *= 1 - (ss((1.06 - r) / 0.24) * fr)[vi][:, None] * np.array((0.955, 0.985, 0.985))
        me.color_attributes["dark1"].data.foreach_set("color", c.ravel())
        me.update()

    def redden(self, o):
        """She has been crying for a long time: red round the eyes and at the nose. No blood."""
        me = o.data
        n = len(me.vertices)
        v = np.empty(n * 3)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        x, z, fr = np.abs(v[:, 0]), v[:, 2], np.clip(-v[:, 1] * 3, 0, 1)
        g = np.exp(-((x - 0.365) / 0.155) ** 2 - ((z - 0.045) / 0.125) ** 2) * fr + 0.40 * np.exp(-(x / 0.10) ** 2 - ((z + 0.13) / 0.08) ** 2) * fr
        g = np.clip(g, 0, 1)
        vi = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", vi)
        for a in me.color_attributes:
            c = np.empty(len(a.data) * 4)
            a.data.foreach_get("color", c)
            c = c.reshape(-1, 4)
            c[:, :3] *= 1 - g[vi][:, None] * np.array((0.06, 0.36, 0.32))
            a.data.foreach_set("color", c.ravel())
        me.update()

    def pose(self, M, nod=0.0, turn=0.0, tilt=0.0, *a, **k):
        super().pose(M, nod, turn, tilt, *a, **k)
        for q, v in zip(self.wind[2:], (nod, turn, tilt)):
            q.value = v

    def blow(self, t, k=1.0):
        a = 0.55 + 0.32 * S(t * 0.9) + 0.18 * S(t * 2.3 + 1)
        self.wind[0].value, self.wind[1].value = k * a, k * (0.6 * S(t * 1.7) + 0.4 * S(t * 3.1 + 2))


# ---------------------------------------------------------------- your grandfather
class Grandda(R.Girl):
    def __init__(self, m, name, seat):
        skin = D.mat(name + "_skin", (0.46, 0.300, 0.225), 0.55, (0.350, 0.205, 0.150), 62, 0.45)
        cord = D.mat(name + "_cord", (0.060, 0.052, 0.044), 0.95, (0.034, 0.030, 0.026), 60, 0.6)
        if not seat:
            for q in (skin, cord):
                BI.air(q, 0.030, 0.92)
        rug = lambda n, k: rugged(D.mat(n, (0.150, 0.044, 0.034), 0.98, (0.085, 0.024, 0.019), 150, 0.8), k)    # noqa: E731
        mm = dict(m, old=skin, skin=skin, dress=rug("gf_blankets", "lap") if seat else cord, knit=m["tweed"], hair=m["white"], nail=m["nail"])
        super().__init__(mm, name, seat, True, {}, 6)
        for o in [o for o in self.head.children_recursive if o.name.startswith("h_brow")] + self.short:
            bpy.data.objects.remove(o)
        self.short = []
        hc, hd, w = self.hc, self.head, m["white"]
        at = lambda rows: [[tuple(Vector(p) + hc) for p in q] for q in rows]    # noqa: E731
        crown = []
        for zz, a, b, oy in ((0.040, 0.088, 0.106, 0.006), (0.052, 0.098, 0.118, 0.004), (0.070, 0.110, 0.131, 0.0), (0.094, 0.112, 0.133, -0.004), (0.114, 0.096, 0.112, -0.010), (0.126, 0.055, 0.065, -0.016), (0.129, 0.004, 0.005, -0.018)):
            crown.append([(C(t) * a * (1 + 0.012 * S(8 * t)), oy + S(t) * b, zz + 0.016 * max(0, S(t)) + 0.003 * S(5 * t)) for t in [2 * PI * i / 70 for i in range(70)]])
        D.loft("gf_cap", at(crown), m["tweed"], hd)
        D.loft("gf_visor", at([[(C(t) * a, -0.074 + S(t) * b, zz - 0.17 * max(0, -S(t)) * b) for t in [2 * PI * i / 50 for i in range(50)]] for zz, a, b in ((0.048, 0.074, 0.090), (0.052, 0.079, 0.096), (0.058, 0.080, 0.097), (0.063, 0.072, 0.086))]), m["tweed"], hd)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.008, location=hc + Vector((0, -0.018, 0.129)))
        o = bpy.context.object
        o.name, o.parent = "gf_button", hd
        o.data.materials.append(m["tweed"])
        face = [o for o in self.head.children if o.name.startswith("h_face")][0]
        bpy.context.view_layer.update()
        r = np.random.default_rng(8)
        P, k = [], 9

        def root(x, z):                                            # a place on the skin
            hit, p, n, _ = face.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
            return (np.array(face.matrix_local @ p) - np.array(hc), np.array(n)) if hit else (None, None)
        grid = {}
        for _ in range(15000):
            c = r.random()
            if c < 0.70:                                           # beard
                a = r.uniform(-1, 1)
                x, z = a * 0.86, -0.30 - 0.66 * r.random() ** 0.8
                if abs(x) < 0.30 and z > -0.60 or abs(x) < 0.62 and z > -0.36:
                    continue
                ln, dn = 0.050 + 0.050 * (1 - abs(a)) * r.uniform(0.6, 1.1), np.array((x * 0.35, -0.30, -1.0))
            elif c < 0.80:                                         # moustache
                x, z = r.uniform(-0.36, 0.36), r.uniform(-0.40, -0.33)
                ln, dn = 0.030 + 0.016 * r.random(), np.array((np.sign(x) * 1.3, -0.55, -0.55))
            elif c < 0.845:                                        # brows
                sx = r.choice((-1, 1))
                x = sx * r.uniform(0.16, 0.62)
                z = 0.285 - 0.30 * (abs(x) - 0.38) ** 2 + r.normal() * 0.022
                ln, dn = 0.014 * r.uniform(0.7, 1.3), np.array((sx * 1.0, -0.75, 0.10))
            else:                                                  # round the back, under the cap
                a = r.uniform(-0.42, PI + 0.42)
                p = np.array((C(a) * 0.086, 0.004 + S(a) * 0.104, r.uniform(-0.050, 0.046)))
                dn, ln = np.array((C(a) * 0.35, S(a) * 0.35, -0.95)), r.uniform(0.022, 0.052)
                n = np.array((C(a), S(a), 0))
                x = None
            if x is not None:
                key = (round(x, 2), round(z, 2))
                if key not in grid:
                    grid[key] = root(*key)
                p, n = grid[key]
                if p is None:
                    continue
            dn = dn / np.linalg.norm(dn) + r.normal(size=3) * 0.16
            u = np.linspace(0, 1, k)[:, None]
            q = p + n / np.linalg.norm(n) * 0.0008 + dn * ln * u + n * 0.012 * np.sin(PI * u * 0.8) * (0.3 if c > 0.8 else 1) + np.array((0, 0, -0.010)) * u ** 2
            P.append(q + np.array(hc) + r.normal(size=(1, 3)) * 0.0012)
        ribbons("gf_hair", np.array(P), 0.00100 * (1 - 0.65 * np.linspace(0, 1, k)), w, hd)
        rows = []                                                  # the beard has a body under the strands
        for j in range(16):
            u = j / 15
            zz, wd, dp = -0.070 - 0.066 * u, 0.056 * (1 - u ** 2.2) ** 0.5 + 0.002, 0.030 * (1 - u ** 2.0) ** 0.5 + 0.002
            rows.append([(C(t) * wd, -0.050 - 0.008 * S(PI * u) + S(t) * dp, zz) for t in [2 * PI * i / 40 for i in range(40)]])
        D.loft("gf_beard", at(rows), w, hd)
        self.wear(None, True)
        if not seat:                                               # out in the night he keeps the blanket round him
            for s, lg in zip((-1, 1), self.legs):
                D.loft("gf_trouser", [[(s * 0.078 + C(a) * r_ * (1 + 0.05 * S(3 * a + z * 20)), 0.012 + S(a) * r_, z - 0.70) for a in [2 * PI * i / 30 for i in range(30)]] for z, r_ in ((0.035, 0.066), (0.10, 0.068), (0.30, 0.074), (0.50, 0.082), (0.66, 0.088))], cord, lg)
            prof = [(0.0, 0.082, 0.078, 1.338, 0.004), (0.05, 0.128, 0.100, 1.318, 0.004), (0.10, 0.204, 0.136, 1.276, 0.006), (0.17, 0.246, 0.170, 1.190, 0.008), (0.50, 0.276, 0.220, 0.86, 0.010), (0.80, 0.318, 0.268, 0.56, 0.010), (1.0, 0.340, 0.290, 0.36, 0.010)]
            for q in [x for a in self.arms for x in a]:               # his arms are under it
                for o in list(q.children):
                    bpy.data.objects.remove(o)
            for q in self.hands:
                q.ob.hide_render = q.nob.hide_render = True
            q = rug("gf_blanketn", "round")
            BI.air(q, 0.030, 0.92)
            self.cloak = cloak("gf_blanket", q, self.root, prof, [(0, 16), (0.1, 14), (0.5, 12), (1.0, 20)], 9, hood=False)


def rugged(m, how):
    """Weaves a check into a blanket. how: "lap" (seated: the rug ends at the waist, above it a striped shirt) or "round"."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, ln = nt.nodes.new, nt.links.new
    col = b.inputs["Base Color"].links[0].from_socket
    tc, sx = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    ln(tc.outputs["Object"], sx.inputs[0])

    def f(op, *q):
        n = N("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate(q):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                ln(v, n.inputs[i])
        return n.outputs[0]

    def mix(k, a, c):
        n = N("ShaderNodeMix")
        n.data_type = "RGBA"
        ln(k, n.inputs["Factor"]), ln(a, n.inputs["A"])
        if isinstance(c, tuple):
            n.inputs["B"].default_value = (*c, 1)
        else:
            ln(c, n.inputs["B"])
        return n.outputs["Result"]
    X_, Y_, Z_ = sx.outputs
    if how == "lap":
        p, q = f("MULTIPLY", X_, 1 / 0.115), f("MULTIPLY", f("SUBTRACT", Y_, Z_), 1 / 0.115)
    else:
        p, q = f("MULTIPLY", f("ARCTAN2", Y_, X_), 2.4), f("MULTIPLY", Z_, 1 / 0.115)
    band = lambda v, a, w: f("LESS_THAN", f("ABSOLUTE", f("SUBTRACT", f("FRACT", f("ADD", v, 20.0)), a)), w)    # noqa: E731
    for v in (p, q):
        col = mix(f("MULTIPLY", band(v, 0.30, 0.13), 0.62), col, (0.018, 0.026, 0.022))
    for v in (p, q):
        col = mix(f("MULTIPLY", band(v, 0.78, 0.030), 0.70), col, (0.300, 0.255, 0.175))
    if how == "lap":
        shirt = D.mat("gf_shirt_tmp", (0.3, 0.3, 0.3))
        bpy.data.materials.remove(shirt)
        rgb = N("ShaderNodeRGB")
        rgb.outputs[0].default_value = (0.340, 0.315, 0.255, 1)
        sh = mix(band(f("MULTIPLY", X_, 1 / 0.021), 0.5, 0.11), rgb.outputs[0], (0.110, 0.125, 0.135))
        col = mix(f("GREATER_THAN", Z_, 0.205), col, sh)
    ln(col, b.inputs["Base Color"])
    return m


def chair(m, par):
    """Its seat is 0.43 high; he faces -Y."""
    t = m["oak"]
    for s in (-1, 1):
        D.tube("chair_post", [Vector((s * 0.250, 0.225, 0)), Vector((s * 0.250, 0.235, 0.5)), Vector((s * 0.240, 0.300, 1.12))], 0.020, t, par)
        D.tube("chair_leg", [Vector((s * 0.250, -0.215, 0)), Vector((s * 0.250, -0.215, 0.655))], 0.019, t, par)
        D.tube("chair_arm", [Vector((s * 0.250, 0.245, 0.660)), Vector((s * 0.272, 0.0, 0.672)), Vector((s * 0.262, -0.255, 0.660))], 0.021, t, par)
        D.tube("chair_rung", [Vector((s * 0.250, 0.225, 0.20)), Vector((s * 0.250, -0.215, 0.20))], 0.012, t, par)
    BI.slabs("chair_slat", [(tr((0, 0.240 + 0.072 * (z - 0.5) / 0.6, z)) @ rot(-0.11, 4, "X"), (0.470, 0.016, 0.070)) for z in (0.64, 0.79, 0.94, 1.08)] + [(tr((0, 0, 0.415)), (0.52, 0.47, 0.035))], t, par, 0.002)
    D.tube("chair_rung", [Vector((-0.250, -0.215, 0.24)), Vector((0.250, -0.215, 0.24))], 0.012, t, par)


# ---------------------------------------------------------------- walls with holes in them
def wall(name, x0, x1, hh, holes, m, par, amp=0.016, seed=1.0, step=0.075, reveal=0.0, top=None, zt=1.0):
    """A limewashed wall in the plane y = 0, seen from -Y. holes: (x0, x1, z0, z1). The sides of the holes run back to y = reveal."""
    def cut(a, b, pts):
        P = sorted({a, b, *[p for p in pts if a < p < b]})
        out = []
        for p, q in zip(P, P[1:]):
            out += list(np.linspace(p, q, max(2, int(round((q - p) / step)) + 1)))[:-1]
        return np.array(out + [b])
    xs, zs = cut(x0, x1, [q for h in holes for q in h[:2]]), cut(0, hh, [q for h in holes for q in h[2:]])
    bump = lambda x, z: amp * (noise.noise((x * 1.1, z * 1.1, seed)) + 0.45 * noise.noise((x * 4.3, z * 4.3, seed + 7)))    # noqa: E731
    at = lambda x, z: (x, bump(x, z), z * (top(x) / hh if top else 1))    # noqa: E731
    v = [at(x, z) for z in zs for x in xs]
    nx, f = len(xs), []
    for j in range(len(zs) - 1):
        for i in range(nx - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if not any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes):
                f.append((j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i))
    if reveal:
        for a, b, c, d in holes:
            xi, zi = [x for x in xs if a - 1e-6 <= x <= b + 1e-6], [z for z in zs if c - 1e-6 <= z <= d + 1e-6]
            loop = [(x, d) for x in xi] + [(b, z) for z in zi[::-1][1:]] + ([(x, c) for x in xi[::-1][1:]] + [(a, z) for z in zi[1:-1]] if c > 0.01 else [])
            closed = c > 0.01
            if not closed:
                loop = [(a, z) for z in zi[:-1]] + loop
            n = len(loop)
            b0 = len(v)
            for k in range(6):
                u = k / 5
                v += [(x + 0.4 * amp * noise.noise((x * 5, z * 5, u * 3 + seed)) * min(1, u * 5) * (1 - u), at(x, z)[1] * (1 - u) + reveal * u, z) for x, z in loop]
            for k in range(5):
                for i in range(n if closed else n - 1):
                    f.append((b0 + k * n + i, b0 + (k + 1) * n + i, b0 + (k + 1) * n + (i + 1) % n, b0 + k * n + (i + 1) % n))
    return solid(name, v, f, m, par)


# ---------------------------------------------------------------- the cottage from outside
class Cottage:
    """Front toward -Y. fall(u): the roof, 0 whole, 1 down."""

    def __init__(self, m, rng, x, y):
        r = self.root = H.empty("cot", None, (x, y, 0))
        ox, oy = HW + TH, HD + TH
        w, d = (0.45 - 0.40, 0.45 + 0.40, WIN[2], WIN[3]), (-DOOR[0] - DOOR[1], -DOOR[0] + DOOR[1], 0.0, DOOR[3])
        zr = lambda y_: WH + RISE * (1 - abs(y_) / oy)    # noqa: E731
        for nm, M, a, h, top, holes, rv in (("front", tr((0, -oy, 0)), ox, WH, None, [w, d], TH), ("back", tr((0, oy, 0)) @ rot(PI, 4, "Z"), ox, WH, None, [], 0),
                                            ("east", tr((ox, 0, 0)) @ rot(PI / 2, 4, "Z"), oy, WH, zr, [], 0), ("west", tr((-ox, 0, 0)) @ rot(-PI / 2, 4, "Z"), oy, WH, zr, [], 0),
                                            ("infront", tr((0, -HD, 0)) @ rot(PI, 4, "Z"), HW, WH, None, [(-w[1], -w[0], w[2], w[3]), (-d[1], -d[0], d[2], d[3])], 0), ("inback", tr((0, HD, 0)), HW, WH, None, [], 0),
                                            ("ineast", tr((HW, 0, 0)) @ rot(-PI / 2, 4, "Z"), oy, WH, zr, [], 0), ("inwest", tr((-HW, 0, 0)) @ rot(PI / 2, 4, "Z"), oy, WH, zr, [], 0)):
            wall("cot_" + nm, -a, a, h, holes, m["lime"] if not nm.startswith("in") else m["limei"], r, 0.035, len(nm) + 2.0, 0.09, rv, top).matrix_local = M
        BI.slabs("cot_cap", [(tr((s * (HW + TH / 2), 0, WH + 0.0)), (TH - 0.06, 2 * oy - 0.1, 0.05)) for s in ()] + [(tr((0, s * (HD + TH / 2), WH - 0.03)), (2 * ox - 0.1, TH - 0.06, 0.05)) for s in (-1, 1)], m["lime"], r)
        V.box("cot_floor", (0, 0, 0.0), (2 * HW + 0.02, 2 * HD + 0.02, 0.04), m["earth"]).parent = r
        # door and window
        t = m["paint2"]
        self.door = H.empty("cot_door", r, (d[0] + 0.03, -oy + 0.16, 0))
        dw = d[1] - d[0] - 0.05
        BI.slabs("cot_doorb", [(tr(((k + 0.5) * dw / 5, 0, 0.93)), (dw / 5 - 0.005, 0.040, 1.80)) for k in range(5)] + [(tr((dw / 2, 0.034, z)), (dw - 0.04, 0.028, 0.10)) for z in (0.35, 0.95, 1.55)], t, self.door)
        BI.slabs("cot_frame", [(tr((q, -oy + 0.13, 0.93)), (0.055, 0.12, 1.86)) for q in (d[0] + 0.01, d[1] - 0.01)] + [(tr(((d[0] + d[1]) / 2, -oy + 0.13, 1.84)), (d[1] - d[0], 0.12, 0.06))]
                 + [(tr((q, -oy + 0.12, (w[2] + w[3]) / 2)), (0.045, 0.06, w[3] - w[2])) for q in (w[0] + 0.02, w[1] - 0.02)] + [(tr(((w[0] + w[1]) / 2, -oy + 0.12, q)), (w[1] - w[0], 0.06, 0.045)) for q in (w[2] + 0.02, w[3] - 0.02)]
                 + [(tr(((w[0] + w[1]) / 2, -oy + 0.12, (w[2] + w[3]) / 2)), (0.040, 0.05, w[3] - w[2])), (tr(((w[0] + w[1]) / 2, -oy + 0.12, (w[2] + w[3]) / 2)), (w[1] - w[0], 0.045, 0.030))], t, r)
        self.gm, b = V.emit("cot_glow", (1.0, 0.46, 0.14), 2.2)
        self.glow = b.inputs["Emission Strength"]
        V.box("cot_pane", ((w[0] + w[1]) / 2, -oy + 0.165, (w[2] + w[3]) / 2), (w[1] - w[0], 0.006, w[3] - w[2]), self.gm).parent = r
        ld = bpy.data.lights.new("cot_spill", "POINT")
        ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.48, 0.17), 0.25, 14
        self.spill = bpy.data.objects.new("cot_spill", ld)
        self.spill.location, self.spill.parent = ((w[0] + w[1]) / 2, -oy - 0.55, 1.35), r
        self.spill.visible_camera = False
        bpy.context.scene.collection.objects.link(self.spill)
        ld = bpy.data.lights.new("cot_in", "POINT")
        ld.color, ld.shadow_soft_size, ld.energy = (1.0, 0.44, 0.14), 0.3, 60
        self.inside = bpy.data.objects.new("cot_in", ld)
        self.inside.location, self.inside.parent = (1.5, -0.2, 0.9), r
        bpy.context.scene.collection.objects.link(self.inside)
        # chimney
        ch = [(tr((ox - 0.30, 0, 3.55 + 0.30 * k)), (0.62 - 0.01 * k, 0.70 - 0.01 * k, 0.31)) for k in range(4)] + [(tr((ox - 0.30, 0, 4.66)), (0.72, 0.80, 0.08))]
        BI.slabs("cot_chim", ch, m["lime"], r, 0.012, 3)
        # stones showing where the limewash has gone
        # ---- the roof, in slabs that can fall
        rr = np.random.default_rng(12)
        self.zt = lambda x_, y_: WH + 0.26 + RISE * (1 - np.sqrt(np.asarray(y_, float) ** 2 + 0.05) / oy) - 0.16 * ss((np.abs(y_) - oy) / 0.42) + 0.030 * np.sin(np.asarray(x_) * 2.1 + 1) * np.sin(np.asarray(y_) * 1.7) + 0.05 * np.abs(np.asarray(x_) / 3) ** 3
        hx, hy = ox + 0.16, oy + 0.36
        self.seeds = np.stack([rr.uniform(-hx, hx, 54), rr.uniform(-hy, hy, 54)], 1)
        nx, ny = 170, 130
        X, Y = np.meshgrid(np.linspace(-hx, hx, nx), np.linspace(-hy, hy, ny))
        Z = self.zt(X, Y) + 0.012 * np.random.default_rng(3).normal(size=X.shape) * 0.6
        q = np.arange(nx * ny).reshape(ny, nx)
        Fq = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)
        P = np.stack([X, Y, Z], -1).reshape(-1, 3)
        own = self._own(P[Fq].mean(1)[:, :2])
        vs, fs, vo, b = [], [], [], 0
        for k in range(len(self.seeds)):
            fk = Fq[own == k]
            if not len(fk):
                continue
            ids, inv = np.unique(fk, return_inverse=True)
            vs.append(P[ids]), fs.append(inv.reshape(-1, 4) + b), vo.append(np.full(len(ids), k))
            b += len(ids)
        o = solid("cot_roof", np.concatenate(vs), np.concatenate(fs).tolist(), m["thatch"], r)
        md = o.modifiers.new("t", "SOLIDIFY")
        md.thickness, md.offset = 0.24, -1.0
        self.parts = [(o, np.concatenate(vs), np.concatenate(vo))]
        # ropes over the thatch
        seg, so = [], []
        def rope(pts):
            for a in range(0, len(pts) - 1, 4):
                s_ = pts[a:a + 5]
                if len(s_) > 1:
                    seg.append(s_), so.append(self._own(np.array(s_).mean(0)[None, :2])[0])
        for xk in np.linspace(-hx + 0.22, hx - 0.22, 13):
            rope([(xk + 0.02 * S(yy * 3 + xk), yy, float(self.zt(xk, yy)) + 0.016) for yy in np.linspace(-hy + 0.01, hy - 0.01, 60)])
        for yk in (-2.45, -1.75, -1.05, -0.4, 0.4, 1.05, 1.75, 2.45):
            rope([(xx, yk + 0.02 * S(xx * 4), float(self.zt(xx, yk)) + 0.030) for xx in np.linspace(-hx + 0.03, hx - 0.03, 60)])
        o = tubes("cot_ropes", seg, 0.013, m["rope"], r, 6)
        v = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", v)
        self.parts.append((o, v.reshape(-1, 3), np.concatenate([np.full(len(s_) * 6, k) for s_, k in zip(seg, so)])))
        # straw that sticks out: eaves and all over
        n = 15000
        e = rr.random(n) < 0.45
        px = rr.uniform(-hx, hx, n)
        py = np.where(e, rr.choice((-1, 1), n) * (hy - rr.random(n) * 0.10), rr.uniform(-hy, hy, n))
        pz = self.zt(px, py) - np.where(e, rr.random(n) * 0.22, -0.004)
        sg = np.sign(py)
        dn = np.stack([rr.normal(0, 0.10, n), sg * (0.75 + 0.2 * rr.random(n)), -0.62 + rr.normal(0, 0.12, n) + np.where(e, -0.15, 0.10)], 1)
        ln = np.where(e, rr.uniform(0.05, 0.17, n), rr.uniform(0.05, 0.16, n))
        u = np.linspace(0, 1, 3)
        HP = np.stack([px, py, pz], 1)[:, None] + dn[:, None] * ln[:, None, None] * u[None, :, None] + np.array((0, 0, -0.03))[None, None] * (u ** 2)[None, :, None]
        o = ribbons("cot_straw", HP, 0.0035 * np.array((1.0, 0.8, 0.3)), m["strand"], r)
        v = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", v)
        self.parts.append((o, v.reshape(-1, 3), np.repeat(self._own(HP[:, 0, :2]), 6)))
        # rafters, seen when it is down
        self.raf = []
        for k in range(11):
            xk = -HW + 0.25 + 0.45 * k
            s_ = -1 if k % 2 else 1
            g = H.empty("cot_raf", r)
            HO.log("cot_rafter", (0, -1.25, 0), (0, 1.25, 0), 0.052, m["oak"], k + 40, None, m["oak"], g)
            M0 = tr((xk, s_ * oy / 2, WH + RISE / 2 + 0.04)) @ rot(-s_ * math.atan2(RISE, oy), 4, "X")
            M1 = tr((xk + rr.uniform(-0.4, 0.4), s_ * rr.uniform(0.0, 0.9), rr.uniform(0.75, 1.65))) @ rot(rr.uniform(-1.2, 1.2), 4, "Z") @ rot(-s_ * rr.uniform(-0.2, 1.1), 4, "X")
            self.raf.append((g, M0, M1, abs(xk - 1.3) / 5))
        c = np.stack([self.seeds[:, 0], self.seeds[:, 1], self.zt(self.seeds[:, 0], self.seeds[:, 1])], 1)
        self.cen = c
        edge = np.minimum(ss((HW - 0.05 - np.abs(c[:, 0])) / 0.5), ss((HD - 0.05 - np.abs(c[:, 1])) / 0.5))
        self.edge = edge
        self.delay = 0.05 + 0.085 * np.hypot(c[:, 0] - 1.3, c[:, 1]) + rr.uniform(0, 0.05, len(c))
        self.end = np.where(edge > 0.4, rr.uniform(0.55, 1.45, len(c)), c[:, 2] - rr.uniform(0.25, 0.70, len(c)))
        self.ax = rr.normal(size=(len(c), 3)) * np.array((1, 1, 0.35))
        self.ax += np.stack([-np.sign(c[:, 1]) * (edge < 0.4) * 2.5, np.sign(c[:, 0]) * (edge < 0.4) * 1.0, 0 * c[:, 0]], 1)      # those on the walls tip inward
        self.ax /= np.linalg.norm(self.ax, axis=1)[:, None]
        self.ang = np.where(edge > 0.4, rr.uniform(0.35, 1.35, len(c)), rr.uniform(0.30, 0.75, len(c)))
        self.last = 0.0
        self.debris = Specks("cot_debris", 700, m["strand"], 0.075, 6, 0.09)
        self.dust = Puffs("cot_dust", 26)
        self.debris.set(None)

    def _own(self, xy):
        d = ((np.asarray(xy)[:, None] - self.seeds[None]) ** 2 * np.array((1.0, 0.75))).sum(2)
        return d.argmin(1)

    def fall(self, u):
        """u in seconds since the beam broke."""
        if u == self.last or (u <= 0 and self.last == 0.0):
            return
        self.last = max(0.0, u)
        g = np.clip(u - self.delay * 3.0, 0, None)
        drop = np.minimum(0.5 * 9.0 * g ** 2, np.maximum(0, self.cen[:, 2] - self.end))
        f = drop / np.maximum(1e-6, self.cen[:, 2] - self.end)
        a = self.ang * f ** 1.4
        k = self.ax
        cs, sn = np.cos(a), np.sin(a)
        inw = np.stack([-self.cen[:, 0] * 0.10 * f, -np.sign(self.cen[:, 1]) * 0.28 * f * (self.edge < 0.4) - self.cen[:, 1] * 0.10 * f, -drop], 1)
        for o, v, own in self.parts:
            q = v - self.cen[own]
            K_, c, s = k[own], cs[own][:, None], sn[own][:, None]
            q = q * c + np.cross(K_, q) * s + K_ * (K_ * q).sum(1)[:, None] * (1 - c)
            p = q + self.cen[own] + inw[own]
            p[:, 2] = np.maximum(p[:, 2], 0.10)
            o.data.vertices.foreach_set("co", p.astype(np.float32).ravel())
            o.data.update()
        for g_, M0, M1, dl in self.raf:
            w = min(1.0, max(0.0, (u - 0.15 - dl) / 0.55)) ** 2
            l0, q0, _ = M0.decompose()
            l1, q1, _ = M1.decompose()
            g_.matrix_local = tr(l0.lerp(l1, w)) @ q0.slerp(q1, w).to_matrix().to_4x4()

    def clouds(self, u, cam, moon=(0.24, 0.31, 0.30)):
        """Dust and flying straw, u seconds since the fall began."""
        at = self.root.location
        if u <= 0:
            self.dust.hide(), self.debris.set(None)
            return
        for k in range(26):
            r = random.Random(k * 7 + 1)
            t0 = (0.30 if k % 4 else 0.85) + 0.45 * r.random()
            q = u - t0
            if q <= 0:
                self.dust.set(k, at, cam, 0.1, 0.0, moon)
                continue
            out = k % 4 == 0                                       # some of it bursts from the door and the window
            x, y = r.uniform(-2.6, 2.6), r.uniform(-1.0, 1.6)
            z = 2.7
            if out:
                x, y, z = (0.45 if k % 8 else -1.375) + r.uniform(-0.3, 0.3), -3.3, 0.8 + r.uniform(-0.2, 0.3)
            e = 1 - math.exp(-q * 1.5)
            p = Vector((x + r.uniform(-1, 1) * 1.1 * e + 0.10 * q, y + (-1.7 * e if out else r.uniform(-0.9, 0.8) * e), z + (0.15 * e if out else r.uniform(0.3, 2.0) * e) + 0.05 * q))
            a = min(1, q / 0.25) * math.exp(-q * (0.17 if not out else 0.26)) * (1.10 if not out else 0.55)
            sh = 0.72 + 0.5 * r.random()
            self.dust.set(k, at + p, cam, (0.8 if not out else 0.5) + (1.7 if not out else 1.3) * e + 0.10 * q, a, [c * sh for c in moon], 0.10 * q)
        q = np.clip(u - 0.25 - 0.5 * self.debris.r[:, 0], 0, None)
        R_ = self.debris.r
        th = R_[:, 1] * 6.283
        v = 0.8 + 2.6 * R_[:, 2]
        P = np.stack([(R_[:, 3] * 2 - 1) * 2.4 + np.cos(th) * v * q * 0.7, (R_[:, 0] * 2 - 1) * 1.8 + np.sin(th) * v * q * 0.7, 2.6 + (1.0 + 3.4 * R_[:, 1]) * q - 2.6 * q ** 2], 1)
        gone = (q <= 0)
        P[:, 2] = np.maximum(P[:, 2], 0.05 + 0.02 * R_[:, 1])
        P[gone] = (0, 0, -30)
        self.debris.set(P + np.array(at), u)


# ---------------------------------------------------------------- the lane
def drywall(name, xf, y0, y1, rng, rocks, h=0.92, side=1):
    """Stones laid without mortar, along the lane. xf(y): the face toward the road; side: which way is outside."""
    z = 0.04
    while z < h:
        hh, y = rng.uniform(0.085, 0.145), y0 + rng.uniform(0, 0.15)
        top = z + hh * 1.55 >= h
        while y < y1:
            wd = rng.choice((0.14, 0.19, 0.25, 0.34)) * rng.uniform(0.85, 1.2)
            x = float(xf(y + wd / 2))
            sl = math.atan2(float(xf(y + 0.3)) - float(xf(y)), 0.3)
            zg = float(height(x, y))
            o = D.put(rng.choice(rocks), x + side * (0.10 + 0.05 * z) + rng.uniform(-0.03, 0.03), y + wd / 2, zg + z + rng.uniform(-0.015, 0.015), (wd * 0.54, 0.20 if not top else 0.24, hh * 0.92), PI / 2 - sl + rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08))
            o.name = name
            y += wd
        z += hh * 1.55


def thorn(rng, m, wind=(1.0, 0.15)):
    """A hawthorn that has stood in the wind all its life: a short bent trunk and a crown combed to one side."""
    import bmesh
    bm = bmesh.new()

    def limb(p, d, ln, r, depth, sides):
        seg = 7 if depth > 1 else 5
        rows, q = [], p.copy()
        for k in range(seg + 1):
            u = k / seg
            x = d.cross(Vector((0.3, 0.2, 1))).normalized()
            y = d.cross(x).normalized()
            rr = r * (1 - 0.72 * u)
            rows.append([bm.verts.new(q + (x * C(t) + y * S(t)) * rr * (1 + 0.16 * noise.noise((C(t) * 2 + q.x * 3, S(t) * 2, q.z * 3)))) for t in [2 * PI * i / sides for i in range(sides)]])
            if depth and k >= (3 if depth == 3 else 1):
                for _ in range(2 if depth == 3 else 1 + (rng.random() < 0.6)):
                    s = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.25, 0.55))).normalized()
                    limb(q, (d * 0.45 + s * 0.95 + Vector((wind[0], wind[1], 0)) * 0.30).normalized(), ln * rng.uniform(0.42, 0.66), rr * 0.58, depth - 1, max(3, sides - 3))
            d = (d + Vector((rng.gauss(0.06 * wind[0], 0.17), rng.gauss(0.06 * wind[1], 0.17), rng.gauss(-0.02, 0.12)))).normalized()
            q = q + d * ln / seg
        for a, b in zip(rows, rows[1:]):
            for i in range(sides):
                bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    limb(Vector((0, 0, -0.2)), Vector((0.22, 0.05, 1)).normalized(), 2.3, 0.17, 3, 10)
    me = bpy.data.meshes.new("e_thorn")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return me


def moon(sc):
    """A white disc far away with its glow. Returns put(direction, camera, strength)."""
    mm, b = V.emit("e_moon", (0.92, 0.97, 1.0), 3.0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=5.2)
    o = bpy.context.object
    o.name = "e_moon"
    o.data.materials.append(mm)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    glow, wide = HU.halo("e_halo", (0.62, 0.84, 0.86)), HU.halo("e_halow", (0.34, 0.52, 0.52))

    def put(d, cam, k=1.0):
        d = Vector(d).normalized()
        o.location = Vector(cam) + d * 340
        o.hide_render = k <= 0
        b.inputs["Emission Strength"].default_value = 1.9 * k
        glow(Vector(cam) + d * 330, cam, 26, 0.42 * k), wide(Vector(cam) + d * 325, cam, 95, 0.20 * k)
    return put


def outdoors(m, rng):
    def f(u, v):
        s = u * 2 - 1
        x, y = np.sign(s) * np.abs(s) ** 2.1 * 62, -20 + 110 * v ** 1.55
        return x, y, height(x, y) - 0.012
    out = [K.grid("e_ground", 240, 300, f, m["sward"])]
    out.append(K.grid("e_lane", 60, 420, lambda u, v: (lane(-20 + 70 * v) + (u * 2 - 1) * (1.02 + 0.10 * np.sin(v * 190) + 0.05 * np.sin(v * 431)), -20 + 70 * v, height(lane(-20 + 70 * v) + (u * 2 - 1) * 1.02, -20 + 70 * v) + 0.007 + 0.006 * V.nz(u * 14, v * 420, 1.0) - 0.05 * np.abs(u * 2 - 1) ** 6), m["mud"]))
    out.append(K.grid("e_yardp", 40, 40, lambda u, v: (0.2 + 6.0 * u, 18.6 + 5.4 * v, height(0.2 + 6.0 * u, 18.6 + 5.4 * v) + 0.010 + 0.008 * V.nz(u * 30, v * 30, 1.0) - 0.06 * np.maximum(np.abs(u * 2 - 1), np.abs(v * 2 - 1) * (v < 0.5)) ** 8), m["mud"]))
    rocks = [D.rock_mesh(random.Random(690 + k), m["rocks"][k % 3], 0.80) for k in range(9)]
    pebb = [D.rock_mesh(random.Random(790 + k), m["rocks"][k % 3], 0.55) for k in range(4)]
    drywall("e_wall", lambda y: lane(y) - 2.05, -13, 40, rng, rocks, 0.95, -1)
    drywall("e_wall", lambda y: lane(y) + 2.05, -13, 17.6, rng, rocks, 0.95, 1)
    sp = [[] for _ in pebb]
    for _ in range(900):                                          # loose stones in the ruts
        y = rng.uniform(-10, 24)
        x = float(lane(y)) + rng.choice((-1, 1)) * rng.gauss(0.68, 0.20)
        if math.hypot(x - COMB[0], y - COMB[1]) > 0.30:
            sp[rng.randrange(4)].append((x, y, float(height(x, y)) + 0.004, rng.uniform(0.008, 0.026), rng.uniform(0, 6.28)))
    for me, s_ in zip(pebb, sp):
        out.append(W.scatter("e_pebbles", me, s_))
    short, tall = D.tuft(rng, m["blade2"], 34, 0.075, 0.75), D.tuft(rng, m["blade2"], 30, 0.24, 0.60)
    a, b = [], []
    for _ in range(9000):                                         # the grassy middle and the verges
        y = -11 + 38 * rng.random() ** 1.2
        c = float(lane(y))
        if rng.random() < 0.42:
            x = c + rng.gauss(0, 0.13)
            if abs(x - c) > 0.34 or math.hypot((x - COMB[0]) / 0.13, (y - COMB[1]) / 0.13) < 1 or abs(x - COMB[0]) < 0.12 and COMB[1] - 0.52 < y < COMB[1]:
                continue
            a.append((x, y, float(height(x, y)) - 0.006, rng.uniform(0.45, 1.15), rng.uniform(0, 6.28)))
        else:
            sd = rng.choice((-1, 1))
            x = c + sd * rng.uniform(1.02, 1.95)
            if sd > 0 and y > 17.4:
                continue
            b.append((x, y, float(height(x, y)) - 0.02, rng.uniform(0.35, 1.0) * (0.55 + 0.6 * (abs(x - c) - 1.0)), rng.uniform(0, 6.28)))
    for _ in range(5200):                                         # the fields
        y, sd = rng.uniform(-8, 44), rng.choice((-1, 1))
        x = float(lane(y)) + sd * (2.6 + 16 * rng.random() ** 1.7)
        if EX - 4.2 < x < EX + 4.2 and EY - 9 < y < EY + 3.2 or sd > 0 and x < float(lane(y)) + 3.4 and y > 17:
            continue
        b.append((x, y, float(height(x, y)) - 0.03, rng.uniform(0.8, 1.7), rng.uniform(0, 6.28)))
    out += [W.scatter("e_tufts", short, a), W.scatter("e_tufts", tall, b)]
    # the place where the comb lies: single wet blades and drops on them
    gx, gy = COMB
    r = np.random.default_rng(21)
    n = 2600
    rr, th = 0.030 + 0.42 * r.random(n) ** 0.8, r.uniform(0, 6.283, n)
    px, py = gx + rr * np.cos(th) * 0.72, gy + rr * np.sin(th) * 1.15
    keep = ~((np.abs(px - gx) < 0.060) & (py < gy + 0.012) & (py > gy - 0.34))
    px, py, rr = px[keep], py[keep], rr[keep]
    n = len(px)
    hh = (0.022 + 0.055 * r.random(n)) * (0.45 + 0.55 * np.clip((np.hypot(px - gx, py - gy) - 0.05) / 0.14, 0, 1)) * np.where(py < gy - 0.06, 0.55, 1.0)
    ln = r.normal(size=(n, 2)) * 0.45
    u = np.linspace(0, 1, 6)
    P = np.stack([px[:, None] + ln[:, :1] * hh[:, None] * u ** 1.8, py[:, None] + ln[:, 1:] * hh[:, None] * u ** 1.8, height(px, py)[:, None] - 0.004 + hh[:, None] * (u - 0.25 * u ** 2.5)], -1)
    out.append(ribbons("e_near", P, 0.0021 * (1 - u * 0.92) + 0.0001, m["blade2"]))
    dm = D.mat("e_dew", (0.85, 0.92, 0.90), 0.03)
    dm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object
    me = o.data
    me.materials.append(dm)
    bpy.data.objects.remove(o)
    ix = r.integers(0, n, 420)
    j = r.integers(2, 6, 420)
    dots = [(*P[a_, b_], 0.0006 + 0.0011 * r.random(), 0, 0) for a_, b_ in zip(ix, j)]
    q = D.merged("e_dews", me, dots)
    q.data.polygons.foreach_set("use_smooth", np.ones(len(q.data.polygons), bool))
    out.append(q)
    # hills, a thorn tree nobody cuts down
    for k, (y, h, c) in enumerate(((58, 7.0, (0.016, 0.026, 0.024)), (88, 15.0, (0.022, 0.034, 0.034)))):
        hm = D.mat(f"e_hill{k}", c, 1.0)
        BI.air(hm, 0.012, 0.90)
        out.append(K.grid("e_hill", 160, 6, lambda u, v, y=y, h=h, k=k: ((u * 2 - 1) * 110, y + 0 * u, v * h * (0.55 + 0.45 * np.sin(u * 7 + 2 * k + 1) * np.sin(u * 3.1 + k) + 0.05 * V.nz(u * 40, 0 * u + k, 1.0)) - 0.5), hm))
        o = K.grid("e_hillb", 160, 6, lambda u, v, y=y, h=h, k=k: ((u * 2 - 1) * 110, -y * 0.8 + 0 * u, v * h * (0.50 + 0.45 * np.sin(u * 6 + 3 * k) * np.sin(u * 2.7 + 2 * k)) - 0.5), hm)
        out.append(o)
    bk = D.mat("e_bark", (0.075, 0.070, 0.058), 0.95, (0.030, 0.029, 0.025), 14, 0.9)
    BI.air(bk, 0.030, 0.92)
    m["thorn"] = bk
    T_ = [thorn(random.Random(40 + k), bk) for k in range(3)]
    for k, (x, y, s) in enumerate(((-4.6, 11.5, 1.15), (10.4, 32.0, 1.5), (-7.5, 24.0, 1.2), (5.6, 6.5, 0.95), (-9.0, 3.0, 1.2), (6.2, -7.0, 1.0), (-4.7, -9.0, 1.1), (13.5, 19.0, 1.2))):
        o = D.put(T_[k % 3], x, y, float(height(x, y)) - 0.05, s, 0.25 * S(k * 2.2))
        o.name = "e_tree"
        out.append(o)
    return out


# ---------------------------------------------------------------- the room
class Room:
    """Inside the cottage, at x = RX. The window and the door are in the wall at +Y, the hearth at -X."""

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("room", None, (RX, 0, 0))
        w = (WIN[0] - WIN[1], WIN[0] + WIN[1], WIN[2], WIN[3])
        d = (DOOR[0] - DOOR[1], DOOR[0] + DOOR[1], 0.0, DOOR[3])
        have = set(bpy.data.objects)
        fs = L.fireside(0, 0, 0, random.Random(7))
        new = [o for o in bpy.data.objects if o not in have]
        for o in [o for o in new if o.name.startswith(("gf_", "chair", "firecool"))]:
            bpy.data.objects.remove(o)
        h = self.hearth = H.empty("room_hearth", r)
        h.matrix_local = tr((-HW, 0.0, 0)) @ rot(PI / 2, 4, "Z")
        for o in [o for o in bpy.data.objects if o not in have and o is not h]:
            if o.parent is None:
                o.parent = h
        self.fire, self.froom, self.flames = fs["fire"], fs["room"], fs["flames"]
        front = wall("room_front", -HW, HW, WH, [w, d], m["limei"], r, 0.020, 3.0, 0.06, TH - 0.12)
        front.matrix_local = tr((0, HD, 0))
        V.box("room_out", (0, 0, 0), (0.01, 0.01, 0.01), m["earth"]).parent = r
        BI.slabs("room_block", [(tr((x_, HD + TH - 0.05, z_)), (a, 0.10, b)) for x_, z_, a, b in (((-HW - 0.6 + w[0]) / 2, WH / 2, w[0] + HW + 0.6, WH), ((w[1] + d[0]) / 2, WH / 2, d[0] - w[1], WH), ((d[1] + HW + 0.6) / 2, WH / 2, HW + 0.6 - d[1], WH), (WIN[0], (w[3] + WH) / 2, 0.82, WH - w[3]), (WIN[0], w[2] / 2, 0.82, w[2]), (DOOR[0], (d[3] + WH) / 2, 0.87, WH - d[3]))], m["earth"], r)
        wall("room_back", -HW, HW, WH, [], m["limei"], r, 0.020, 5.0, 0.12).matrix_local = tr((0, -HD, 0)) @ rot(PI, 4, "Z")
        wall("room_side", -HD, HD, WH, [], m["limei"], r, 0.020, 9.0, 0.12, 0, lambda y: WH + RISE * (1 - abs(y) / HD)).matrix_local = tr((HW, 0, 0)) @ rot(-PI / 2, 4, "Z")
        V.box("room_floor", (-0.3, 0, -0.030), (2 * HW + 2.2, 2 * HD + 1.0, 0.04), m["earth"]).parent = r
        V.box("room_backing", (-HW - 0.85, 0, 1.6), (0.10, 2 * HD + 1.2, 3.4), m["earth"]).parent = r
        V.box("room_doorback", (DOOR[0], HD + 0.245, 0.93), (0.90, 0.02, 1.90), m["earth"]).parent = r
        # under the thatch
        for s in (-1, 1):
            o = K.grid("room_thatch", 90, 40, lambda u, v, s=s: (-HW - 0.3 + (2 * HW + 0.6) * u, s * (HD + 0.45) * (1 - v), WH - 0.02 - RISE * 0.45 / HD + (RISE + RISE * 0.45 / HD) * v + 0.10 + 0.020 * V.nz(u * 60, v * 20, 1.0)), m["under"])
            o.parent = r
        self.thatch = [o for o in bpy.data.objects if o.name.startswith("room_thatch")]
        a = math.atan2(RISE, HD)
        for k in range(10):
            x_ = -HW + 0.15 + k * 0.52
            for s in (-1, 1):
                HO.log("room_rafter", (x_, s * (HD + 0.10), WH + 0.02), (x_ + rng.uniform(-0.05, 0.05), s * 0.02, WH + RISE + 0.02), 0.042, m["oak"], k + 10 * (s > 0), None, m["oak"], r)
        for y_, z_ in ((0.0, WH + RISE - 0.02), (0.95, WH + RISE / 2 + 0.0), (-0.95, WH + RISE / 2 + 0.0)):
            HO.log("room_purlin", (-HW - 0.1, y_, z_ - 0.075), (HW + 0.1, y_, z_ - 0.075), 0.050, m["oak"], int(y_ * 9) + 71, None, m["oak"], r)
        for x_ in (0.45, 1.95):
            HO.log("room_beam", (x_, -HD - 0.1, WH + 0.03), (x_, HD + 0.1, WH + 0.03), 0.088, m["oak"], int(x_ * 10) + 3, None, m["oak"], r)
        self.bx = -1.15                                             # the beam over him, whole and in two halves
        self.whole = HO.log("room_whole", (self.bx, -HD - 0.1, WH + 0.03), (self.bx, HD + 0.1, WH + 0.03), 0.090, m["oak"], 5, None, m["oak"], r)
        self.broken = []
        self.halves = []
        for s in (-1, 1):
            e = H.empty("room_half", r, (self.bx, s * (HD + 0.1), WH + 0.03))
            L_ = HD + 0.1 - 0.30 + 0.02
            self.broken.append(HO.log("room_bad", (0, 0, 0), (0, -s * L_, 0), 0.090, m["oak"], 5, None, m["oak"], e))
            rr = random.Random(9)
            sp = []
            for k in range(26):                                    # long splinters at the break
                aa, q = rr.uniform(0, 6.28), 0.078 * math.sqrt(rr.random())
                ln = rr.uniform(0.10, 0.34)
                x_, z_ = C(aa) * q, S(aa) * q
                sp.append((tr((x_, -s * (L_ + ln / 2 - 0.03), z_)) @ rot(rr.uniform(-0.06, 0.06), 4, "X") @ rot(rr.uniform(-0.05, 0.05), 4, "Z"), (0.016, ln, 0.022)))
            self.broken.append(BI.slabs("room_splint", sp, m["oak"], e, 0.004, 4 + s))
            self.halves.append((e, s))
        # window: two sashes that swing into the room
        self.sash = []
        yy = HD + TH - 0.10
        BI.slabs("room_wframe", [(tr((q, yy, (w[2] + w[3]) / 2)), (0.045, 0.07, w[3] - w[2])) for q in (w[0] + 0.01, w[1] - 0.01)] + [(tr((WIN[0], yy, q)), (w[1] - w[0], 0.07, 0.045)) for q in (w[2] + 0.01, w[3] - 0.01)], m["paint2"], r, 0.002)
        V.box("room_sill", (WIN[0], HD + 0.16, w[2] - 0.005), (w[1] - w[0] + 0.10, 0.44, 0.045), m["oak"], 0.012).parent = r
        g = bpy.data.materials.new("e_glass")
        g.use_nodes = True
        b = g.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.80, 0.90, 0.87, 1), 0.10
        b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = 1.0, 1.10
        sw, sh = WIN[1] - 0.030, w[3] - w[2] - 0.050
        for s in (-1, 1):
            e = H.empty("room_sash", r, (WIN[0] + s * (WIN[1] - 0.030), yy - 0.045, w[2] + 0.025))
            c = -s * sw / 2
            BI.slabs("room_sashf", [(tr((q, 0, sh / 2)), (0.034, 0.028, sh)) for q in (-s * 0.017, -s * (sw - 0.017))] + [(tr((c, 0, q)), (sw, 0.028, 0.034)) for q in (0.017, sh - 0.017)] + [(tr((c, 0, sh / 2)), (sw, 0.024, 0.020))], m["paint2"], e, 0.0015)
            o = V.box("room_glass", (c, 0, sh / 2), (sw - 0.05, 0.004, sh - 0.05), g)
            o.parent = e
            o.visible_shadow = False
            self.sash.append((e, s))
        self.can, self.flamec, self.cl = candle(RX + WIN[0] - 0.29, HD + 0.10, w[2] + 0.018, m)
        self.trim(m, r, HD, w)
        # door
        dw = d[1] - d[0] - 0.02
        BI.slabs("room_door", [(tr((d[0] + 0.01 + (k + 0.5) * dw / 5, HD + 0.20, 0.925)), (dw / 5 - 0.005, 0.040, 1.84)) for k in range(5)] + [(tr((DOOR[0], HD + 0.166, z)), (dw - 0.05, 0.030, 0.11)) for z in (0.40, 1.52)], m["paint2"], r, 0.003, 6)
        bz = self.bz = 1.10
        BI.slabs("room_boltp", [(tr((d[1] - 0.20, HD + 0.174, bz)), (0.20, 0.010, 0.085))], m["iron2"], r, 0.001)
        for q in (d[1] - 0.27, d[1] - 0.135):
            D.tube("room_staple", [Vector((q, HD + 0.176, bz + 0.027)), Vector((q, HD + 0.146, bz + 0.022)), Vector((q, HD + 0.140, bz)), Vector((q, HD + 0.146, bz - 0.022)), Vector((q, HD + 0.176, bz - 0.027))], 0.0055, m["iron2"], r)
        BI.slabs("room_keep", [(tr((d[1] + 0.012, HD + 0.156, bz + s * 0.030)), (0.050, 0.070, 0.024)) for s in (-1, 1)] + [(tr((d[1] + 0.012, HD + 0.118, bz)), (0.050, 0.014, 0.084))], m["iron2"], r, 0.001)
        e = self.bolt = H.empty("room_bolt", r, (d[1] - 0.20, HD + 0.158, bz))
        D.loft("room_boltr", [[(x_, C(q) * r_, S(q) * r_) for q in [2 * PI * i / 24 for i in range(24)]] for x_, r_ in ((-0.165, 0.004), (-0.160, 0.0115), (0.120, 0.0118), (0.128, 0.009), (0.130, 0.002))], m["iron2"], e)
        D.tube("room_boltk", [Vector((-0.150, 0, 0)), Vector((-0.151, -0.035, 0)), Vector((-0.151, -0.052, 0.0))], 0.0085, m["iron2"], e)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=14, radius=0.0165, location=(-0.151, -0.062, 0))
        o = bpy.context.object
        o.name, o.parent = "room_boltk", e
        o.data.materials.append(m["iron2"])
        bpy.ops.object.shade_smooth()
        # his chair
        self.CH = tr((RX - 1.28, 0.62, 0)) @ rot(math.radians(-34), 4, "Z")
        self.chair = H.empty("room_chair", None)
        self.chair.matrix_world = self.CH
        chair(m, self.chair)
        # the hook the tongs hang on; a small table with a lamp-less mug
        self.hook = Vector((RX - HW + 0.125, -0.92, 1.12))
        D.tube("room_hook", [self.hook + Vector((-0.10, 0, 0.02)), self.hook + Vector((0.0, 0, 0.016)), self.hook + Vector((0.026, 0, 0.0)), self.hook + Vector((0.030, 0, 0.022))], 0.0052, m["iron2"], None)
        self.outside = []
        o = K.grid("room_yard", 60, 60, lambda u, v: (RX - 14 + 28 * u, HD + TH + 0.0 + 22 * v, -0.02 + 0.03 * V.nz(u * 30, v * 30, 1.0)), m["sward"])
        self.outside.append(o)
        rocks = [D.rock_mesh(random.Random(890 + k), m["rocks"][k % 3], 0.80) for k in range(6)]
        for z in (0.06, 0.22, 0.38, 0.54, 0.70, 0.86):
            x_ = -5.0
            while x_ < 5.0:
                wd = rng.choice((0.19, 0.25, 0.34)) * rng.uniform(0.85, 1.2)
                o = D.put(rng.choice(rocks), RX + x_ + wd / 2, 9.4 + rng.uniform(-0.03, 0.03), z, (wd * 0.54, 0.2, 0.105), rng.uniform(-0.08, 0.08))
                o.name = "room_fieldwall"
                self.outside.append(o)
                x_ += wd
        t_ = D.tuft(rng, m["blade2"], 30, 0.20, 0.55)
        self.outside.append(W.scatter("room_tufts", t_, [(RX + rng.uniform(-5, 5), rng.uniform(3.4, 13), -0.02, rng.uniform(0.6, 1.4), rng.uniform(0, 6.28)) for _ in range(1400)]))
        hm = bpy.data.materials["e_hill0"]
        self.outside.append(K.grid("room_hill", 80, 4, lambda u, v: (RX - 60 + 120 * u, 50 + 0 * u, v * 7 * (0.7 + 0.3 * np.sin(u * 9 + 2)) - 0.5), hm))
        o = D.put(bpy.data.meshes["e_thorn"], RX + 1.5, 12.0, -0.1, 1.1, 0.4)
        o.name = "room_tree"
        self.outside.append(o)

    def trim(self, m, r, y, w):
        """A cross of rushes over the window, a shelf with plates, a coat on a peg."""
        c = H.empty("room_cross", r, (WIN[0], y - 0.030, 1.895))
        c.rotation_euler.y = 0.06
        L_ = []
        for k in range(4):
            q = rot(PI / 2 * k, 4, "Y")
            for i in range(9):
                x_ = -0.026 + 0.0065 * i
                L_.append([q @ Vector((x_ * f, -0.004 * (i % 2), z)) for z, f in ((-0.02 + 0.006 * i, 1.0), (0.07, 0.92), (0.103, 0.62), (0.118, 0.75), (0.150, 1.15 + 0.1 * S(i * 7)))])
            L_.append([q @ Vector((0.0185 * C(a), -0.002 + 0.0075 * S(a), 0.104)) for a in [2 * PI * i / 14 for i in range(15)]])
            L_ += [[q @ Vector((-0.030 + 0.007 * i, -0.0075, -0.030 + 0.007 * i)), q @ Vector((0.030 - 0.007 * i, -0.0075, -0.030 + 0.007 * i))] for i in range(5)]
        tubes("room_rushes", [[tuple(p) for p in q] for q in L_], 0.0033, D.mat("e_rush", (0.36, 0.285, 0.130), 0.8, (0.20, 0.155, 0.070), 60, 0.3), c, 6)
        V.box("room_shelf", (-1.60, y - 0.085, 1.560), (0.86, 0.150, 0.026), m["oak"], 0.004).parent = r
        for x_ in (-1.92, -1.28):
            V.box("room_shelfb", (x_, y - 0.045, 1.500), (0.028, 0.070, 0.100), m["oak"], 0.004).parent = r
        cream, blue = D.mat("e_delft", (0.50, 0.48, 0.42), 0.25, (0.44, 0.42, 0.36), 9), D.mat("e_blue", (0.045, 0.080, 0.170), 0.3, (0.060, 0.100, 0.200), 40)
        for k, (x_, R_) in enumerate(((-1.86, 0.098), (-1.625, 0.110), (-1.385, 0.094))):
            e = H.empty("room_plate", r, (x_, y - 0.052, 1.575 + R_ * 0.985))
            e.rotation_euler.x = PI / 2 - 0.20
            for a_, b_, mt in ((0.0, 0.70, cream), (0.70, 0.93, blue), (0.93, 1.0, cream)):
                D.loft("room_platem", [[(C(t) * R_ * q, S(t) * R_ * q, 0.016 * max(0, (q - 0.62) / 0.38) ** 1.3) for t in [2 * PI * i / 60 for i in range(60)]] for q in np.linspace(max(a_, 0.002), b_, 7)], mt, e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        D.tube("room_peg", [Vector((0.42, y + 0.02, 1.640)), Vector((0.42, y - 0.070, 1.655))], 0.011, m["oak"], r)
        rows = []
        for j in range(60):
            u_ = j / 59
            wd, dp = 0.030 + 0.125 * ss(u_ * 1.7) + 0.030 * u_, 0.022 + 0.032 * ss(u_ * 2.2)
            rows.append([(0.42 + C(t) * wd * (1 + 0.10 * S(t * 5 + u_ * 1.3) * u_), y - 0.050 - dp * 0.35 + S(t) * dp * (1 + 0.22 * S(t * 7 + 1.5) * u_), 1.668 - 0.80 * u_ + 0.012 * S(t * 3) * (j == 59)) for t in [2 * PI * i / 90 for i in range(90)]])
        D.loft("room_coat", rows, m["tweed"], r)

    def set(self, opened=0.0, bolt=0.0, crack=0.0):
        """opened: the window, 0 shut to 1; bolt: 0 open, 1 shut; crack: seconds since the beam broke."""
        for e, s in self.sash:
            e.rotation_euler.z = s * math.radians(96) * opened
        self.bolt.location.x = DOOR[0] + DOOR[1] - 0.20 + 0.105 * bolt
        g = max(0.0, crack)
        self.whole.hide_render = self.whole.hide_viewport = g > 0
        for o in self.broken:
            o.hide_render = o.hide_viewport = g <= 0
        for e, s in self.halves:
            a = min(1.05, 0.035 * min(1, g * 18) + 1.55 * max(0, g - 0.22) ** 2)
            e.rotation_euler.x = s * a
        for o in self.thatch:
            o.location.z = -0.5 * 5.0 * max(0, g - 0.35) ** 2

    def flicker(self, t, k=1.0, candle_on=True):
        f = 1 + 0.10 * S(t * 11.0) + 0.07 * S(t * 17.3 + 1) + 0.05 * S(t * 29 + 2)
        self.fire.data.energy, self.froom.data.energy = 60 * f * k, 95 * f * k
        for e, ph in self.flames:
            e.scale = (1, 1, k * (0.85 + 0.30 * S(t * 9 + ph) * S(t * 5.3 + 2 * ph) + 0.12 * S(t * 23 + ph)))
        self.flamec.hide_render = not candle_on
        self.cl.data.energy = 2.2 * (1 + 0.06 * S(t * 13) + 0.05 * S(t * 21 + 1)) if candle_on else 0.0

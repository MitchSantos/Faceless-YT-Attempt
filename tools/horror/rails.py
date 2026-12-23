"""A railroad crossing at night, a street of low houses at dawn, an old school in tall grass, a map, and a car that goes there by itself (Nightmare
Minutes EP32). Every place has its own root: the crossing (road along y, rails along x at y = 0), the street (along y, my house at y = 0 on the right),
the school (its front at y = 22, the street along x at y = 0). For views from inside the car the car stays at the origin and the place moves."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import car as K  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import nightcar as N  # noqa: E402
import station as Q  # noqa: E402
import village as V  # noqa: E402
import wheat as W  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot, V3 = Matrix.Translation, Matrix.Rotation, Vector
FAR = tr((0, 0, -900))
bx, fam, ss = N.bx, N.fam, K.ss
LANE = 1.75
HAZE = 0.021


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def nz(x, y, f, s=0.0):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    q = np.array([noise.noise((a * f + s, b * f, s)) for a, b in zip(x.ravel(), y.ravel())]).reshape(x.shape)
    return q if q.ndim else float(q)


def bricks(name, a, b, mortar, size=0.075, length=0.215):
    """Red brick, laid in rows on whatever wall it is (object space, x and y both count as along)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc, sx, ad, cb, br, no, mx = (nt.nodes.new(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeCombineXYZ", "ShaderNodeTexBrick", "ShaderNodeTexNoise", "ShaderNodeMix"))
    ln = nt.links.new
    ad.operation = "ADD"
    ge = nt.nodes.new("ShaderNodeNewGeometry")
    ln(ge.outputs["Position"], sx.inputs[0]), ln(sx.outputs[0], ad.inputs[0]), ln(sx.outputs[1], ad.inputs[1]), ln(ad.outputs[0], cb.inputs[0]), ln(sx.outputs[2], cb.inputs[1])
    ln(cb.outputs[0], br.inputs["Vector"])
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (*a, 1), (*b, 1), (*mortar, 1)
    br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1.0, 0.006, length, size
    ln(tc.outputs["Object"], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 6
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.75
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.30, 0.66
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.42, 0.40, 0.38, 1), (1, 1, 1, 1)
    ln(no.outputs["Fac"], rp.inputs[0]), ln(br.outputs["Color"], mx.inputs["A"]), ln(rp.outputs[0], mx.inputs["B"]), ln(mx.outputs["Result"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value, bp.invert = 0.7, 0.006, True
    ln(br.outputs["Fac"], bp.inputs["Height"]), ln(bp.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.92
    return m


def mats():
    m = N.mats()
    q = Q.mats()
    for k in ("kid", "hood", "hoodin", "jean", "snk", "sole", "hair", "cut", "dark"):
        if k in q and k not in m:
            m[k] = q[k]
    M, g = D.mat, Q.gloss
    m.update(
        ballast=M("x_ballast", (0.230, 0.215, 0.205), 0.95, (0.100, 0.093, 0.090), 34, 1.0), sleeper=M("x_sleep", (0.085, 0.066, 0.052), 0.9, (0.045, 0.036, 0.030), 9, 0.6), railt=N.K._metal(M("x_rail", (0.55, 0.52, 0.50), 0.30, (0.34, 0.27, 0.22), 9), 0.8),
        tar=M("x_tar", (0.105, 0.102, 0.108), 0.82, (0.066, 0.064, 0.069), 7, 0.35), pad=M("x_pad", (0.150, 0.140, 0.136), 0.9, (0.090, 0.084, 0.082), 12, 0.5), dirt=M("x_dirt", (0.150, 0.125, 0.098), 0.95, (0.080, 0.068, 0.052), 2.3, 0.9),
        lawn=M("x_lawn", (0.110, 0.140, 0.070), 1.0, (0.060, 0.082, 0.040), 5, 0.9), blade=M("x_blade", (0.205, 0.235, 0.110), 0.7, (0.125, 0.150, 0.066), 5), dry=M("x_dry", (0.420, 0.340, 0.200), 0.8, (0.260, 0.205, 0.115), 5),
        signw=g(M("x_signw", (0.74, 0.73, 0.70), 0.45, (0.60, 0.58, 0.54), 6, 0.1), 0.45, 0.4), signk=M("x_signk", (0.010, 0.010, 0.011), 0.7), post=M("x_post", (0.52, 0.51, 0.49), 0.6, (0.32, 0.30, 0.28), 7, 0.3),
        bark=M("x_bark", (0.110, 0.088, 0.074), 0.95, (0.052, 0.042, 0.036), 7, 1.0), leafx=M("x_leaf", (0.070, 0.098, 0.050), 0.8, (0.036, 0.054, 0.028), 3), curb=M("x_curb", (0.420, 0.405, 0.385), 0.9, (0.290, 0.278, 0.262), 6, 0.4),
        sida=M("x_sida", (0.560, 0.540, 0.490), 0.8, (0.470, 0.450, 0.405), 3, 0.1), sidb=M("x_sidb", (0.350, 0.420, 0.440), 0.8, (0.285, 0.350, 0.370), 3, 0.1), sidc=M("x_sidc", (0.560, 0.450, 0.330), 0.8, (0.460, 0.365, 0.262), 3, 0.1),
        sidd=M("x_sidd", (0.430, 0.245, 0.205), 0.85, (0.335, 0.185, 0.152), 3, 0.1), trimw=M("x_trimw", (0.680, 0.665, 0.625), 0.6, (0.580, 0.565, 0.530), 5, 0.1), shin=M("x_shin", (0.120, 0.108, 0.108), 0.95, (0.070, 0.062, 0.064), 10, 0.8),
        doorr=M("x_doorr", (0.300, 0.070, 0.055), 0.5), doorg=M("x_doorg", (0.085, 0.180, 0.150), 0.5), shut=M("x_shut", (0.075, 0.090, 0.110), 0.6), pane=g(M("x_pane", (0.020, 0.026, 0.034), 0.08), 0.06, 0.6),
        brk=bricks("x_brick", (0.330, 0.120, 0.082), (0.225, 0.080, 0.058), (0.300, 0.275, 0.245)), stone=M("x_stone", (0.560, 0.525, 0.465), 0.85, (0.390, 0.362, 0.315), 2.2, 0.4), ply=M("x_ply", (0.420, 0.330, 0.215), 0.85, (0.310, 0.238, 0.150), 5, 0.4),
        doors=M("x_doors", (0.215, 0.315, 0.290), 0.6, (0.140, 0.180, 0.160), 3.4, 0.4), brass=N.K._metal(M("x_brass", (0.50, 0.37, 0.16), 0.38, (0.28, 0.24, 0.13), 9), 0.9), rope=M("x_rope", (0.42, 0.38, 0.30), 0.9),
        loco=g(M("x_loco", (0.180, 0.060, 0.034), 0.5, (0.095, 0.036, 0.024), 2.0, 0.2), 0.45, 0.4), locos=M("x_locos", (0.60, 0.42, 0.09), 0.55, (0.36, 0.25, 0.06), 3, 0.2), boxa=M("x_boxa", (0.220, 0.088, 0.055), 0.8, (0.120, 0.052, 0.036), 1.6, 0.4),
        boxb=M("x_boxb", (0.270, 0.275, 0.270), 0.8, (0.150, 0.138, 0.125), 1.6, 0.4), boxc=M("x_boxc", (0.330, 0.255, 0.120), 0.8, (0.170, 0.125, 0.070), 1.6, 0.4), under=M("x_under", (0.020, 0.018, 0.018), 0.9), tin=g(M("x_tin", (0.780, 0.765, 0.740), 0.35), 0.35, 0.5),
        tinb=M("x_tinb", (0.120, 0.230, 0.420), 0.5), table=N.U._wood("x_table", (0.300, 0.165, 0.085), (0.165, 0.085, 0.045), "x", 1.0, 0.5) if hasattr(N, "U") else M("x_table", (0.260, 0.145, 0.078), 0.55, (0.150, 0.080, 0.044), 3, 0.3),
        mapp=M("x_mapp", (0.720, 0.665, 0.545), 0.85, (0.640, 0.580, 0.460), 7, 0.15), mapr=M("x_mapr", (0.400, 0.360, 0.300), 0.9), mapg=M("x_mapg", (0.530, 0.590, 0.420), 0.9), mapk=M("x_mapk", (0.055, 0.050, 0.048), 0.8), redp=M("x_redp", (0.560, 0.024, 0.018), 0.65),
        beltg=M("x_beltg", (0.150, 0.150, 0.165), 0.75, (0.100, 0.100, 0.112), 300, 0.4), pencilw=g(M("x_pencil", (0.520, 0.028, 0.020), 0.35), 0.3, 0.5), lead=M("x_lead", (0.62, 0.45, 0.26), 0.7))
    for k, c, e in (("sigl", (1.0, 0.040, 0.014), 1.0), ("sigr", (1.0, 0.040, 0.014), 1.0), ("eyeh", (1.0, 0.94, 0.80), 30.0), ("ditch", (1.0, 0.92, 0.76), 14.0), ("winl", (1.0, 0.70, 0.36), 1.0), ("strl", (1.0, 0.72, 0.42), 9.0), ("doorl", (1.0, 0.80, 0.52), 1.0)):
        m[k], m[k + "k"] = V.emit("x_" + k, c, e)
    for k in ("ballast", "sleeper", "railt", "tar", "pad", "dirt", "lawn", "blade", "dry", "signw", "post", "bark", "leafx", "curb", "sida", "sidb", "sidc", "sidd", "trimw", "shin", "doorr", "doorg", "shut", "brk", "stone", "ply", "doors", "loco", "locos",
              "boxa", "boxb", "boxc", "under", "strl", "winl"):
        BI.air(m[k], HAZE)
    return m


# ---------------------------------------------------------------- plants
def oak(rng, m, h=7.5, spread=5.2, leaves=17000):
    """A live oak: a short trunk, limbs that go out more than up, leaves in heavy clouds."""
    v, f, mi = [], [], []

    def rod(P, r, n=8):
        b = len(v)
        for j, p in enumerate(P):
            d = (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized()
            x = d.cross(V3((0.3, 0.2, 1) if abs(d.z) < 0.9 else (1, 0, 0))).normalized()
            y = d.cross(x)
            for i in range(n):
                a = 2 * PI * i / n
                q = p + (x * C(a) + y * S(a)) * r[j] * (1 + 0.10 * noise.noise(p * 2.0 + V3((C(a), S(a), 0))))
                v.append(tuple(q))
        for j in range(len(P) - 1):
            for i in range(n):
                f.append((b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i)), mi.append(0)
    tips = []

    def limb(p, d, L, r, depth):
        P, R_ = [p.copy()], [r]
        n = 7
        for k in range(n):
            d = (d + V3((rng.gauss(0, 0.17), rng.gauss(0, 0.17), rng.gauss(0.02, 0.13)))).normalized()
            p = p + d * L / n
            P.append(p.copy()), R_.append(r * (1 - 0.58 * (k + 1) / n))
            if depth < 3 and k >= 2 and rng.random() < (0.75 if depth < 2 else 0.5):
                q = (d + V3((rng.gauss(0, 0.75), rng.gauss(0, 0.75), rng.uniform(-0.05, 0.55)))).normalized()
                limb(p, q, L * rng.uniform(0.48, 0.70), r * (1 - 0.5 * (k + 1) / n) * 0.62, depth + 1)
        rod(P, R_, 10 if depth == 0 else 6)
        if depth >= 1:
            tips.append((p, L))
    top = V3((rng.gauss(0, 0.2), rng.gauss(0, 0.2), h * 0.26))
    rod([V3((0, 0, -0.3)), V3((0, 0, 0.15)), top * 0.5, top], [0.52, 0.36, 0.30, 0.30], 14)
    for k in range(6):
        a = 2 * PI * k / 6 + rng.uniform(-0.3, 0.3)
        limb(top + V3((0, 0, rng.uniform(-0.2, 0.1))), V3((C(a), S(a), rng.uniform(0.35, 0.95))).normalized(), spread * rng.uniform(0.75, 1.05), 0.20, 0)
    b0 = len(v)
    r = np.random.default_rng(rng.randrange(9999))
    T_ = np.array([t[0] for t in tips])
    c = T_[r.integers(0, len(T_), leaves)] + r.normal(size=(leaves, 3)) * np.array((0.50, 0.50, 0.30))
    a, b_ = r.normal(size=(leaves, 3)), r.normal(size=(leaves, 3))
    a /= np.linalg.norm(a, axis=1)[:, None]
    b_ = np.cross(a, b_)
    b_ /= np.linalg.norm(b_, axis=1)[:, None]
    s = r.uniform(0.035, 0.085, (leaves, 1)) * h / 7.5
    q = np.stack([c - a * s, c + b_ * s * 0.5, c + a * s, c - b_ * s * 0.5], 1).reshape(-1, 3)
    v += [tuple(p) for p in q.tolist()]
    f += [(b0 + 4 * i, b0 + 4 * i + 1, b0 + 4 * i + 2, b0 + 4 * i + 3) for i in range(leaves)]
    mi += [1] * leaves
    me = bpy.data.meshes.new("x_oak")
    me.from_pydata(v, [], f)
    me.materials.append(m["bark"]), me.materials.append(m["leafx"])
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", np.array([q == 0 for q in mi], bool))
    me.update()
    return me


def tufts(name, me, spots, par):
    o = D.merged(name, me, spots)
    o.parent = par
    return o


class Place:
    """Something with a root that is there or is not. at(matrix) puts it."""
    def _done(self):
        self.objs = [o for o in fam(self.root) if o.type != "EMPTY"]
        self.lamps = [o.data for o in self.objs if o.type == "LIGHT"]
        self.on = True
        self.show(False)

    def show(self, on):
        if on != self.on:
            for o in self.objs:
                o.hide_render = o.hide_viewport = not on
            self.on = on

    def at(self, M=None):
        self.root.matrix_world = M if M is not None else Matrix()


def lamp(sc, name, kind, par, at, col, size=0.1, to=None, deg=60):
    li = bpy.data.lights.new(name, kind)
    li.color, li.energy = col, 0
    if kind == "AREA":
        li.size = size
    else:
        li.shadow_soft_size = size
    if kind == "SPOT":
        li.spot_size, li.spot_blend = math.radians(deg), 0.9
    o = bpy.data.objects.new(name, li)
    o.parent = par
    o.matrix_local = tr(at) @ ((V3(to) - V3(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4() if to else Matrix())
    o.visible_camera = o.visible_glossy = False
    sc.collection.objects.link(o)
    return li


# ---------------------------------------------------------------- the crossing
def rise(y):
    """How high the road is: up to the rails, level across them, and on up the hill."""
    return 0.95 * ss((np.asarray(y, float) + 34) / 29) + 2.3 * ss((np.asarray(y, float) - 4.5) / 62)


def on_road(y, x=LANE):
    p = math.atan2(float(rise(y + 0.7) - rise(y - 0.7)), 1.4)
    return tr((x, y, float(rise(y)) + 0.012)) @ rot(p, 4, "X")


def land(x, y):
    ax = np.abs(np.asarray(x, float))
    n = nz(x, y, 0.16) * 0.42 * ss((ax - 6) / 9) + nz(x, y, 0.9, 3) * 0.05 * ss((ax - 4) / 2)
    bed = np.exp(-(np.asarray(y, float) / 2.6) ** 4)
    return rise(y) - 0.10 * ss((ax - 3.3) / 0.7) - (0.34 * ss((ax - 4.2) / 2.2) - n) * (1 - bed)


class Cross(Place):
    """set(red=(left, right), flash of the lamps)."""
    SIG = [V3((4.55, -4.4, 0)), V3((-4.55, 4.4, 0))]

    def __init__(self, m, sc, rng):
        r = self.root = H.empty("x_cross")
        self.m = m
        nx, ny = 150, 190
        xs, ys = np.sign(np.linspace(-1, 1, nx)) * np.abs(np.linspace(-1, 1, nx)) ** 2.0 * 70, np.linspace(-1, 1, ny)
        ys = np.sign(ys) * np.abs(ys) ** 1.7 * 86

        def g(u, v):
            x, y = np.interp(u, np.linspace(0, 1, nx), xs), np.interp(v, np.linspace(0, 1, ny), ys)
            return x, y, land(x, y) - 0.02
        K.sheet("x_land", g, nx - 1, ny - 1, m["dirt"], r)
        for y0, y1 in ((-86, -1.75), (1.75, 86)):
            K.sheet("x_road", lambda u, v, y0=y0, y1=y1: ((u * 2 - 1) * 3.35, y0 + (y1 - y0) * v, rise(y0 + (y1 - y0) * v) + 0.030 * (1 - (u * 2 - 1) ** 2) + 0.004), 8, 90, m["tar"], r)
        zt = self.zt = float(rise(0.0))
        bx("x_pad", (0, 0, zt - 0.012), (6.9, 1.30, 0.06), m["pad"], r, 0.01)
        for s in (-1, 1):
            bx("x_pad", (0, s * 1.26, zt - 0.012), (6.9, 0.96, 0.06), m["pad"], r, 0.01)
            rl = [(-0.036, 0.0), (0.036, 0.0), (0.036, -0.045), (0.010, -0.060), (0.010, -0.135), (0.070, -0.160), (-0.070, -0.160), (-0.010, -0.135), (-0.010, -0.060), (-0.036, -0.045)]
            D.loft("x_railb", [[(x, s * 0.7175 + a, zt + 0.018 + b) for a, b in rl] for x in np.linspace(-90, 90, 31)], m["railt"], r).data.polygons.foreach_set("use_smooth", np.zeros(30 * 10 + 2, bool))
        K.sheet("x_bed", lambda u, v: (-90 + 180 * u, (v * 2 - 1) * 2.7, zt - 0.115 - 0.42 * ss((np.abs(v * 2 - 1) - 0.52) / 0.48) + 0.015 * nz(-90 + 180 * u, v * 5.4, 6)), 500, 24, m["ballast"], r)
        n = 0
        for k in range(-140, 141):
            x = k * 0.62
            if abs(x) > 3.6:
                bx("x_sl", (x, rng.gauss(0, 0.02), zt - 0.150 + rng.gauss(0, 0.004)), (0.24, 2.55, 0.10), m["sleeper"], r, 0.0, (0, 0, rng.gauss(0, 0.01))) if abs(x) < 34 else None
                n += 1
        for s in (-1, 1):                                       # paint on the road: the stop line, the X and two Rs
            y = s * 5.6
            bx("x_stop", (-s * -1.7, -abs(y) if s > 0 else abs(y), float(rise(-abs(y) if s > 0 else abs(y))) + 0.036), (3.0, 0.45, 0.004), m["white"], r, 0.0)
        for y0, y1 in ((-86, -7), (7, 86)):
            for d in (-0.10, 0.10):
                K.sheet("x_line", lambda u, v, y0=y0, y1=y1, d=d: (d - 0.05 + 0.10 * u, y0 + (y1 - y0) * v, rise(y0 + (y1 - y0) * v) + 0.0385), 2, 70, m["yellow"], r)
        # the signs: a white cross, two red lamps with black discs
        self.disc = []
        for i, q in enumerate(self.SIG):
            z0 = float(land(q.x, q.y))
            e = H.empty("x_sig", r, (q.x, q.y, z0))
            e.rotation_euler = (0, 0, 0 if i == 0 else PI)
            D.tube("x_mast", [V3((0, 0, -0.2)), V3((0, 0, 2.0)), V3((0, 0, 4.15))], 0.052, m["post"], e), bx("x_foot", (0, 0, 0.10), (0.42, 0.42, 0.34), m["curb"], e, 0.03)
            for a, t in ((0.86, "RAILROAD"), (-0.86, "CROSSING")):
                p = H.empty("x_arm", e, (0, -0.075 - 0.012 * (a < 0), 3.62))
                p.rotation_euler = (0, a if a > 0 else a, 0)
                bx("x_plank", (0, 0, 0), (1.28, 0.012, 0.232), m["signw"], p, 0.002)
                K.text("x_word", t, 0.158, m["signk"], (0, -0.0075, 0.0), (PI / 2, 0, 0), p, font=N.FONT)
            bx("x_bar", (0, -0.06, 2.72), (1.10, 0.05, 0.06), m["post"], e, 0.005)
            for j, s in enumerate((-1, 1)):
                k = K.disc("x_disc", 0.255, m["signk"], e, 0, 0.012)
                k.matrix_local = tr((s * 0.42, -0.105, 2.72)) @ rot(PI / 2, 4, "X")
                k = D.loft("x_lens", [[(C(a) * q_, S(a) * q_, z) for a in [2 * PI * i_ / 40 for i_ in range(40)]] for z, q_ in ((0.0, 0.148), (0.020, 0.140), (0.036, 0.105), (0.043, 0.05), (0.044, 0.002))], m[("sigl", "sigr")[j]], e)
                k.matrix_local = tr((s * 0.42, -0.118, 2.72)) @ rot(PI / 2, 4, "X")
                h = D.loft("x_visor", [[(C(a) * 0.158, S(a) * 0.158, z + (0.0 if z == 0 else 0.10 * max(0, S(a)))) for a in [math.radians(-20) + math.radians(220) * i_ / 30 for i_ in range(31)]] for z in (0.0, 0.16)], m["signk"], e, cap=False, closed=False)
                h.matrix_local = tr((s * 0.42, -0.110, 2.72)) @ rot(PI / 2, 4, "X")
                h.modifiers.new("t", "SOLIDIFY").thickness = 0.005
            self.disc.append(e)
        self.red = [[lamp(sc, "x_red", "POINT", e, (s * 0.42, -0.42, 2.72), (1.0, 0.05, 0.015), 0.10) for s in (-1, 1)] for e in self.disc]
        # wooden poles with wires along the track, trees, grass, a fence
        for x in range(-98, 99, 28):
            D.tube("x_pole", [V3((x, 6.8, 0)), V3((x + 0.05, 6.8, 5.0)), V3((x, 6.8, 9.2))], 0.12, m["bark"], r), bx("x_polea", (x, 6.8, 8.5), (0.10, 2.0, 0.12), m["bark"], r, 0.01)
            for q in (-0.85, -0.35, 0.35, 0.85):
                D.tube("x_wire", [V3((x + 28 * j / 6, 6.8 + q, 8.62 - 1.0 * 4 * (j / 6) * (1 - j / 6))) for j in range(7)], 0.011, m["under"], r)
        oaks = [oak(rng, m, rng.uniform(6.5, 8.5), rng.uniform(4.2, 5.6)) for _ in range(3)]
        sp = [[], [], []]
        for x, y in ((-10.5, 15), (12, 12.5), (-15, -13), (14.5, -10.5), (-24, 9), (27, 14), (-30, -20), (24, -22), (-12, 34), (13, 38), (-20, 30), (22, 33), (-38, 18), (40, -12), (10.5, -30), (-11.5, -32), (36, 30), (-34, 40), (-48, -6), (50, 10)):
            sp[rng.randrange(3)].append((x, y, float(land(x, y)) - 0.05, rng.uniform(0.85, 1.35), rng.uniform(0, 6.28)))
        for k in range(3):
            if sp[k]:
                W.scatter(f"x_oaks{k}", oaks[k], sp[k]).parent = r
        self.oaks = oaks
        rr = np.random.default_rng(4)
        for k, (mt, h, n) in enumerate((("dry", 0.34, 1500), ("blade", 0.24, 1900), ("dry", 0.50, 700))):
            me, s_ = D.tuft(rng, m[mt], 20, h, 0.55), []
            while len(s_) < n:
                x, y = rr.choice((-1, 1)) * (3.55 + abs(rr.normal()) * (3.0 if k < 2 else 6.0)), rr.normal() * 15
                if abs(y) < 2.9 and rr.random() < 0.93:
                    continue
                s_.append((x, y, float(land(x, y)) - 0.03, rr.uniform(0.6, 1.4), rr.uniform(0, 6.3), 0))
            tufts("x_tuft", me, s_, r)
        self._done()

    def set(self, left=0.0, right=0.0, k=1.0):
        for q, e in (("sigl", left), ("sigr", right)):
            self.m[q + "k"].inputs["Emission Strength"].default_value = 0.03 + 7.0 * e
        for pair in self.red:
            for li, e in zip(pair, (left, right)):
                li.energy = 120 * e * k


class Train(Place):
    """An engine and its cars on the rails. set(x of its nose): it runs toward -X, the engine first; the gaps are open to the eye."""
    LEN, GAP, NCAR = 13.6, 2.5, 7

    def __init__(self, m, sc):
        r = self.root = H.empty("x_train")
        self.m = m
        zt = float(rise(0.0)) + 0.018

        def truck(x):
            for y in (-0.72, 0.72):
                for q in (-0.95, 0.95):
                    o = D.loft("t_whl", [[(x + q + C(a) * rr, y + yy, zt + 0.46 + S(a) * rr) for a in [2 * PI * i / 32 for i in range(32)]] for yy, rr in ((-0.06, 0.40), (-0.06, 0.46), (0.06, 0.46), (0.06, 0.40))], m["railt"], r)
                    o.name = "t_whl"
                bx("t_frame", (x, y * 1.42, zt + 0.50), (2.7, 0.12, 0.30), m["under"], r, 0.04)
        # the engine: nose toward -X
        bx("t_deck", (9.0, 0, zt + 1.16), (18.0, 3.0, 0.24), m["under"], r, 0.02), bx("t_tank", (9.4, 0, zt + 0.72), (5.0, 2.5, 0.72), m["under"], r, 0.12)
        truck(3.2), truck(14.8)
        bx("t_nose", (1.62, 0, zt + 2.12), (1.7, 1.75, 1.72), m["loco"], r, 0.10), bx("t_cab", (3.75, 0, zt + 2.86), (2.6, 3.0, 3.20), m["loco"], r, 0.10), bx("t_hood", (11.3, 0, zt + 2.66), (12.6, 1.95, 2.80), m["loco"], r, 0.08)
        bx("t_strip", (0.765, 0, zt + 1.92), (0.02, 1.60, 0.34), m["locos"], r, 0.0), bx("t_cow", (0.10, 0, zt + 0.56), (0.20, 2.9, 0.80), m["locos"], r, 0.03)
        for s in (-1, 1):
            bx("t_wind", (2.44, s * 0.72, zt + 3.62), (0.03, 0.86, 0.72), m["pane"], r, 0.02), bx("t_side", (3.7, s * 1.505, zt + 3.60), (1.3, 0.02, 0.72), m["pane"], r, 0.02), bx("t_line", (9.0, s * 1.505, zt + 1.16), (18.0, 0.012, 0.16), m["locos"], r, 0.0)
            N.lens("t_ditch", 0.115, m["ditch"], r, (0.02, s * 0.92, zt + 1.36), (-1, 0, 0)), N.lens("t_head", 0.105, m["eyeh"], r, (0.755, s * 0.135, zt + 2.62), (-1, 0, 0))
            D.tube("t_rail", [V3((x, s * 1.46, zt + 2.12)) for x in (5.3, 11, 17.9)], 0.018, m["locos"], r)
            for x in np.arange(5.3, 18, 1.8):
                D.tube("t_railp", [V3((x, s * 1.46, zt + 1.25)), V3((x, s * 1.46, zt + 2.12))], 0.016, m["locos"], r)
            for k in range(7):
                bx("t_vent", (6.4 + 1.35 * k, s * 0.985, zt + 3.10), (0.95, 0.02, 1.0), m["under"], r, 0.0)
        # the cars
        self.gaps = []
        x = 18.0
        for k in range(self.NCAR):
            self.gaps.append(x)
            bx("t_coup", (x + self.GAP / 2, 0, zt + 0.95), (self.GAP + 0.3, 0.18, 0.20), m["under"], r, 0.03)
            x += self.GAP
            mt, L = ("boxa", "boxb", "boxa", "boxc", "boxb", "boxa", "boxc")[k % 7], self.LEN
            bx("t_box", (x + L / 2, 0, zt + 2.58), (L, 2.92, 3.02), m[mt], r, 0.04), bx("t_sill", (x + L / 2, 0, zt + 1.00), (L, 2.6, 0.20), m["under"], r, 0.02)
            truck(x + 2.0), truck(x + L - 2.0)
            for s in (-1, 1):
                for j in range(15):
                    if abs(j - 7) > 1:
                        bx("t_rib", (x + 0.35 + (L - 0.7) * j / 14, s * 1.475, zt + 2.58), (0.09, 0.05, 2.98), m[mt], r, 0.0)
                bx("t_door", (x + L / 2, s * 1.485, zt + 2.50), (2.5, 0.05, 2.70), m[mt], r, 0.01), bx("t_doorr", (x + L / 2, s * 1.50, zt + 3.90), (5.2, 0.06, 0.07), m["under"], r, 0.0)
            x += L
        self.length = x
        self.beam = [lamp(sc, "t_beam", "SPOT", r, (0.6, s * 0.2, zt + 2.6), (1.0, 0.93, 0.78), 0.12, (-14, s * 0.3, zt + 0.9), 46) for s in (-1, 1)]
        self._done()

    def set(self, x=None, k=1.0):
        self.show(x is not None)
        if x is None:
            for q in self.beam:
                q.energy = 0
            return
        self.root.matrix_local = tr((x, 0, 0))
        for q in self.beam:
            q.energy = 9000 * k


# ---------------------------------------------------------------- the street
def house(m, par, M, side, door, garage=1, w=11.0, lit=None, seed=1):
    """A low house of the sixties. Its front looks to -Y; garage: 1 at its right end, -1 at its left."""
    r = H.empty("x_house", par)
    r.matrix_local = M
    d, hw = 7.0, 2.62
    bx("s_body", (0, d / 2, hw / 2 + 0.10), (w, d, hw), m[side], r, 0.0), bx("s_base", (0, d / 2, 0.09), (w + 0.05, d + 0.05, 0.24), m["curb"], r, 0.0)
    for k in range(17):                                         # boards
        bx("s_board", (0, -0.012, 0.28 + 0.148 * k), (w, 0.022, 0.150), m[side], r, 0.002, (-0.10, 0, 0))
    a = math.atan2(1.55, d / 2 + 0.5)
    for s in (-1, 1):                                           # the roof
        L = math.hypot(1.55, d / 2 + 0.5)
        o = H.empty("s_slope", r, (0, d / 2 + s * (d / 2 + 0.5) / 2, hw + 0.10 + 1.55 / 2 - 0.02))
        o.rotation_euler = (-s * a, 0, 0)
        bx("s_roof", (0, 0, 0), (w + 0.9, L + 0.02, 0.10), m["shin"], o, 0.0)
        for k in range(15):
            bx("s_shin", (0, -L / 2 + L * (k + 0.5) / 15, 0.058), (w + 0.92, L / 15 + 0.02, 0.012), m["shin"], o, 0.002, (0.03 * -s * -1 if s < 0 else -0.03, 0, 0))
    for s in (-1, 1):
        E.solid("s_gable", [(s * w / 2, 0, hw + 0.08), (s * w / 2, d, hw + 0.08), (s * w / 2, d / 2, hw + 1.50)], [(0, 1, 2)], m[side], r, False)
    bx("s_gut", (0, -0.52, hw + 0.02), (w + 0.9, 0.10, 0.12), m["trimw"], r, 0.02)
    gx = garage * (w / 2 - 1.95)
    bx("s_gar", (gx, -0.030, 1.20), (2.75, 0.05, 2.15), m["trimw"], r, 0.004)
    for k in range(4):
        bx("s_gars", (gx, -0.060, 0.40 + 0.54 * k), (2.62, 0.012, 0.47), m["trimw"], r, 0.012)
    for x_, wd, z, h_ in ((-garage * 3.7, 1.9, 1.55, 1.25), (-garage * 1.0, 1.0, 1.60, 1.10)):
        mt = "winl" if lit == (0 if abs(x_) > 2 else 1) else "pane"
        bx("s_pane", (x_, -0.030, z), (wd, 0.02, h_), m[mt], r, 0.0)
        for q in (-1, 1):
            bx("s_trim", (x_, -0.045, z + q * (h_ / 2 + 0.03)), (wd + 0.16, 0.05, 0.08), m["trimw"], r, 0.004), bx("s_trim", (x_ + q * (wd / 2 + 0.03), -0.045, z), (0.08, 0.05, h_ + 0.10), m["trimw"], r, 0.004)
            bx("s_shut", (x_ + q * (wd / 2 + 0.24), -0.045, z), (0.32, 0.03, h_ + 0.08), m["shut"], r, 0.004)
        bx("s_mun", (x_, -0.046, z), (0.035, 0.02, h_), m["trimw"], r, 0.0), bx("s_mun", (x_, -0.046, z), (wd, 0.02, 0.030), m["trimw"], r, 0.0)
    dx = garage * 0.75
    bx("s_door", (dx, -0.036, 1.22), (0.92, 0.05, 2.06), m[door], r, 0.006), bx("s_doort", (dx, -0.050, 2.30), (1.14, 0.05, 0.10), m["trimw"], r, 0.004), bx("s_step", (dx, -0.62, 0.10), (1.9, 1.15, 0.20), m["curb"], r, 0.02)
    for q in (-1, 1):
        bx("s_doort", (dx + q * 0.52, -0.050, 1.22), (0.10, 0.05, 2.10), m["trimw"], r, 0.004)
    rr = np.random.default_rng(seed)
    for x_, wx, h_ in ((-garage * 4.6, 0.62, 0.75), (-garage * 3.2, 0.70, 0.85), (-garage * 2.0, 0.55, 0.65)):      # bushes
        v = []
        for _ in range(1500):
            a, b_ = rr.uniform(0, 2 * PI), math.acos(rr.uniform(-0.2, 1))
            k = 1 + 0.16 * noise.noise((C(a) * 2 + x_, S(a) * 2, b_ * 2 + seed))
            p = V3((x_ + C(a) * S(b_) * wx * k, -0.72 + S(a) * S(b_) * 0.42 * k, 0.10 + C(b_) * h_ * k * 0.85))
            nr = rr.normal(size=3) * 0.036
            v.append([tuple(p - V3(nr)), tuple(p), tuple(p + V3(nr))])
        E.ribbons("s_bush", np.array(v), np.array((0.006, 0.022, 0.005)), m["leafx"], r)
        D.loft("s_bushc", [[(x_ + C(a) * wx * 0.82 * S(t), -0.72 + S(a) * 0.34 * S(t), 0.08 + C(t) * h_ * 0.70) for a in [2 * PI * i / 20 for i in range(20)]] for t in np.linspace(0.05, 1.8, 9)], m["leafx"], r)
    return r


class Street(Place):
    """Low houses on both sides, one every 17 metres. My house is the first on the right (x > 0) with its driveway round y = DR."""
    STEP, DR = 17.0, 3.5

    def __init__(self, m, sc, rng, oaks):
        r = self.root = H.empty("x_street")
        self.m = m
        Y0, Y1 = -46, 150
        K.sheet("s_road", lambda u, v: ((u * 2 - 1) * 3.6, Y0 + (Y1 - Y0) * v, 0.05 * (1 - (u * 2 - 1) ** 2) - 0.02), 8, 60, m["tar"], r)
        for s in (-1, 1):
            bx("s_curb", (s * 3.70, (Y0 + Y1) / 2, 0.03), (0.20, Y1 - Y0, 0.17), m["curb"], r, 0.02)
            K.sheet("s_lawn", lambda u, v, s=s: (s * (3.75 + 34 * u), Y0 + (Y1 - Y0) * v, 0.085 + 0.10 * ss((u * 34 - 3) / 5) + 0.03 * nz(u * 34 * s, Y0 + (Y1 - Y0) * v, 0.35)), 60, 160, m["lawn"], r)
            for k in range(int((Y1 - Y0) / 1.6)):
                bx("s_walk", (s * 5.65, Y0 + 1.6 * (k + 0.5), 0.110 + rng.gauss(0, 0.004)), (1.25, 1.585, 0.06), m["curb"], r, 0.008) if k < 75 else None
        sides, doors = ("sida", "sidb", "sidc", "sidd"), ("doorr", "doorg", "trimw")
        for k in range(-2, 8):
            y = k * self.STEP
            for s in (-1, 1):
                j = (k * 2 + (s > 0) + 9) * 7 % 11
                M = tr((s * 12.2, y, 0.16)) @ rot(-s * PI / 2, 4, "Z")
                mine = k == 0 and s > 0
                house(m, r, M, "sida" if mine else sides[j % 4], "doorr" if mine else doors[j % 3], 1 if mine else (1, -1)[j % 2], lit=None if mine else (0, None, None, 1, None)[j % 5], seed=j)
                gy = y + (1 if mine else (1, -1)[j % 2]) * s * -1 * -3.55 * (1 if s > 0 else 1)
                bx("s_drive", (s * 8.0, gy, 0.128), (8.5, 3.0, 0.07), m["curb"], r, 0.01)
                bx("s_mbox", (s * 4.25, y - 1.5 * s, 1.10), (0.46, 0.20, 0.24), m[("post", "shut", "trimw")[j % 3]], r, 0.06), D.tube("s_mpost", [V3((s * 4.25, y - 1.5 * s, 0)), V3((s * 4.25, y - 1.5 * s, 1.0))], 0.045, m["bark"], r)
                if mine:
                    self.drive = gy
        sp = [[], [], []]
        for k in range(-2, 9):
            for s in (-1, 1):
                sp[rng.randrange(3)].append((s * rng.uniform(7.2, 8.2), k * self.STEP + rng.uniform(-1, 1) - 7.4 * s * (1 if s > 0 else -1), 0.10, rng.uniform(0.80, 1.05), rng.uniform(0, 6.28)))
                sp[rng.randrange(3)].append((s * rng.uniform(21, 26), k * self.STEP + rng.uniform(-6, 6), 0.0, rng.uniform(1.0, 1.4), rng.uniform(0, 6.28)))
        for k in range(3):
            W.scatter(f"s_oaks{k}", oaks[k], sp[k]).parent = r
        self.lp = []
        for k in range(-1, 4):                                  # street lamps
            y = k * 34 + 11.0
            D.tube("s_lp", [V3((-4.3, y, 0)), V3((-4.3, y, 5.4)), V3((-4.1, y, 6.1)), V3((-3.0, y, 6.5)), V3((-2.2, y, 6.5))], 0.055, m["post"], r)
            bx("s_lh", (-2.0, y, 6.47), (0.62, 0.26, 0.10), m["post"], r, 0.03), bx("s_lg", (-2.0, y, 6.41), (0.44, 0.18, 0.03), m["strl"], r, 0.01)
            self.lp.append(lamp(sc, "s_lamp", "SPOT", r, (-2.0, y, 6.35), (1.0, 0.72, 0.42), 0.15, (-1.6, y, 0), 130))
        n = 52000                                               # the grass along the way
        rr = np.random.default_rng(6)
        px, py = rr.uniform(3.82, 10.0, n), rr.uniform(-9, 46, n)
        px[: n // 4] *= -1
        ok = (np.abs(np.abs(px) - 5.65) > 0.66)
        for k in range(-1, 4):
            ok &= ~((px > 0) & (np.abs(py - (k * self.STEP + 3.55)) < 1.55)) & ~((px > 0) & (np.abs(py - (k * self.STEP - 3.55)) < 1.55)) & ~((px < 0) & (np.abs(np.abs(py - k * self.STEP) - 3.55) < 1.55))
        px, py = px[ok], py[ok]
        n = len(px)
        b = np.stack([px, py, 0.075 + 0.10 * ss((np.abs(px) - 6.75) / 5)], 1)
        hh, dd = rr.uniform(0.04, 0.11, n), rr.normal(size=(n, 2)) * 0.03
        P = np.stack([b, b + np.stack([dd[:, 0] * 0.4, dd[:, 1] * 0.4, hh * 0.6], 1), b + np.stack([dd[:, 0], dd[:, 1], hh], 1)], 1)
        E.ribbons("s_grass", P, np.array((0.0050, 0.0044, 0.0008)), m["blade"], r)
        self._done()

    def set(self, k=0.0, win=0.0):
        """k: the street lamps; win: lit windows."""
        self.m["strlk"].inputs["Emission Strength"].default_value = 0.05 + 9 * k
        self.m["winlk"].inputs["Emission Strength"].default_value = 0.04 + 1.3 * win
        for q in self.lp:
            q.energy = 420 * k


# ---------------------------------------------------------------- the school
class School(Place):
    """Two floors of brick, closed for thirty years. set(door 0..1, light behind it, swing of the bell); walk(points): grass that makes room."""
    Y = 22.0

    def __init__(self, m, sc, rng, oaks):
        r = self.root = H.empty("x_school")
        self.m, Y, W_, HT = m, self.Y, 12.5, 7.9
        K.sheet("k_road", lambda u, v: (-60 + 120 * u, (v * 2 - 1) * 3.3, 0.05 * (1 - (v * 2 - 1) ** 2) - 0.02), 40, 8, m["tar"], r)
        for s in (-1, 1):
            bx("k_curb", (0, s * 3.40, 0.03), (120, 0.20, 0.17), m["curb"], r, 0.02)
        K.sheet("k_yard", lambda u, v: (-45 + 90 * u, 3.45 + 60 * v, 0.09 + 0.05 * nz(-45 + 90 * u, 60 * v, 0.4)), 90, 60, m["dirt"], r), K.sheet("k_yardb", lambda u, v: (-60 + 120 * u, -3.45 - 40 * v, 0.09 + 0 * u), 20, 10, m["dirt"], r)
        for k in range(13):                                     # the path, in slabs that have moved
            bx("k_path", (rng.gauss(0, 0.02), 4.2 + 1.26 * k, 0.125 + rng.gauss(0, 0.006)), (1.9, 1.22, 0.07), m["curb"], r, 0.012, (rng.gauss(0, 0.012), rng.gauss(0, 0.012), rng.gauss(0, 0.01)))
        cols = [3.9 + 2.35 * k for k in range(4)]
        wins = [(s * x, z) for s in (-1, 1) for x in cols for z in (2.35, 5.65)] + [(0.0, 5.75)]
        ww, wh = 1.45, 2.10
        # walls round the windows: piers and bands
        for s in (-1, 1):
            xs = [2.9] + [q for x in cols for q in (x - ww / 2, x + ww / 2)] + [W_]
            for a, b in zip(xs[::2], xs[1::2]):
                bx("k_pier", (s * (a + b) / 2, Y + 0.20, HT / 2), (b - a, 0.40, HT), m["brk"], r, 0.0)
            for z0, z1 in ((0.0, 2.35 - wh / 2), (2.35 + wh / 2, 5.65 - wh / 2), (5.65 + wh / 2, HT)):
                for x in cols:
                    bx("k_band", (s * x, Y + 0.20, (z0 + z1) / 2), (ww, 0.40, z1 - z0), m["brk"], r, 0.0)
            bx("k_side", (s * W_, Y + 5.2, HT / 2), (0.40, 10.0, HT), m["brk"], r, 0.0)
        for z, h, o in ((0.45, 0.9, 0.06), (4.05, 0.22, 0.05), (HT + 0.16, 0.34, 0.12)):
            for s in (-1, 1):
                bx("k_stone", (s * (2.9 + W_) / 2, Y - o / 2 + 0.05, z), (W_ - 2.9 + 0.1, 0.1 + o, h), m["stone"], r, 0.01)
        bx("k_roof", (0, Y + 5.2, HT + 0.02), (2 * W_, 10.0, 0.20), m["shin"], r, 0.0)
        r2 = random.Random(3)
        for i, (x, z) in enumerate(wins):                       # frames, dark panes, some boards
            y = Y + 0.22 if x else Y - 0.86
            bx("k_dark", (x, y + 0.10, z), (ww, 0.02, wh), m["pane"], r, 0.0)
            for q in (-1, 0, 1):
                bx("k_mun", (x + q * ww / 2 * 0.96, y, z), (0.07, 0.07, wh), m["trimw"], r, 0.0)
            for q in (-1, -0.02, 0.5, 1):
                bx("k_mun", (x, y, z + q * wh / 2 * 0.97), (ww, 0.07, 0.07), m["trimw"], r, 0.0)
            bx("k_sill", (x, y - 0.24, z - wh / 2 - 0.05), (ww + 0.22, 0.20, 0.11), m["stone"], r, 0.01), bx("k_lint", (x, y - 0.215, z + wh / 2 + 0.11), (ww + 0.30, 0.05, 0.22), m["stone"], r, 0.01)
            if x and z < 3 or i in (1, 11):
                bx("k_ply", (x, y - 0.075, z + (0.0 if i % 3 else 0.12)), (ww - 0.06, 0.03, wh - 0.10 - (0.0 if i % 3 else 0.24)), m["ply"], r, 0.002, (0, r2.gauss(0, 0.012), 0))
        # the middle bay with the entrance
        YB = Y - 1.05
        dw, dh = 1.95, 2.95
        for s in (-1, 1):
            bx("k_bay", (s * (dw / 2 + (2.9 - dw / 2) / 2), YB + 0.20, 2.0), (2.9 - dw / 2, 0.40, 4.0), m["brk"], r, 0.0), bx("k_bays", (s * 2.9, YB + 0.62, (HT + 0.9) / 2), (0.40, 1.24, HT + 0.9), m["brk"], r, 0.0)
            bx("k_bayw", (s * (ww / 2 + (2.9 - ww / 2) / 2), YB + 0.20, 6.4), (2.9 - ww / 2, 0.40, HT + 0.9 - 4.0 - 0.02), m["brk"], r, 0.0), bx("k_pil", (s * (dw / 2 + 0.28), YB - 0.10, 1.70), (0.42, 0.26, 3.3), m["stone"], r, 0.02)
        bx("k_bayt", (0, YB + 0.20, (dh + 4.0) / 2 + 0.05), (dw, 0.40, 4.0 - dh - 0.1), m["brk"], r, 0.0), bx("k_bayt", (0, YB + 0.20, 4.36), (ww, 0.40, 0.72), m["brk"], r, 0.0), bx("k_bayt", (0, YB + 0.20, 7.85), (ww, 0.40, 1.90), m["brk"], r, 0.0)
        bx("k_ent", (0, YB - 0.14, 3.52), (dw + 1.35, 0.34, 0.62), m["stone"], r, 0.03), bx("k_entc", (0, YB - 0.20, 3.90), (dw + 1.65, 0.46, 0.14), m["stone"], r, 0.02)
        K.text("k_name", "ELEMENTARY SCHOOL", 0.232, m["signk"], (0, YB - 0.315, 3.52), (PI / 2, 0, 0), r, 0.004)
        K.text("k_year", "1926", 0.40, m["stone"], (0, YB - 0.012, 7.50), (PI / 2, 0, 0), r, 0.02)
        bx("k_cap", (0, YB + 0.55, HT + 1.02), (6.3, 1.55, 0.26), m["stone"], r, 0.02)
        for k in range(4):
            bx("k_step", (0, YB - 0.30 - 0.32 * (3 - k) / 1 + 0.16 * 0, 0.08 + 0.13 * k), (3.6 - 0.0 * k, 0.60 + 0.64 * 0 + 0.0, 0.14), m["stone"], r, 0.012)
        bx("k_land", (0, YB + 0.10, 0.26), (3.4, 0.9, 0.52), m["stone"], r, 0.01)
        # the doors: two leaves with small panes; behind them a hall
        self.leaf = []
        for s in (-1, 1):
            e = H.empty("k_leaf", r, (s * dw / 2, YB + 0.10, 0.53))
            bx("k_dr", (-s * dw / 4, 0, dh / 2 - 0.20), (dw / 2 - 0.012, 0.055, dh - 0.42), m["doors"], e, 0.004)
            for z in (0.36, 0.95):
                bx("k_dp", (-s * dw / 4, -0.032, z), (0.64, 0.014, 0.48), m["doors"], e, 0.010)
            for i in range(2):
                for j in range(3):
                    bx("k_dg", (-s * dw / 4 + (i - 0.5) * 0.31, -0.030, 1.42 + 0.35 * j), (0.27, 0.010, 0.31), m["pane"], e, 0.0)
            bx("k_dh", (-s * (dw / 2 - 0.10), -0.060, 1.05), (0.035, 0.05, 0.30), m["brass"], e, 0.010)
            self.leaf.append(e)
        for c, s in (((0, YB + 5.0, 1.9), (dw, 0.05, 3.0)), ((-1.3, YB + 2.7, 1.9), (0.05, 4.7, 3.0)), ((1.3, YB + 2.7, 1.9), (0.05, 4.7, 3.0)), ((0, YB + 2.7, 3.35), (2.7, 4.7, 0.05)), ((0, YB + 2.7, 0.50), (2.7, 4.7, 0.05))):
            bx("k_hall", c, s, m["sidc"], r, 0.0)
        self.hall = lamp(sc, "k_hall", "POINT", r, (0, YB + 1.9, 2.5), (1.0, 0.74, 0.42), 0.25)
        # the bell over the entrance
        zb = HT + 1.15
        for s in (-1, 1):
            for y in (0.12, 0.98):
                bx("k_bp", (s * 0.62, YB + y, zb + 0.75), (0.15, 0.15, 1.5), m["trimw"], r, 0.01)
        E.solid("k_broof", [(-0.95, YB - 0.22, zb + 1.5), (0.95, YB - 0.22, zb + 1.5), (0.95, YB + 1.32, zb + 1.5), (-0.95, YB + 1.32, zb + 1.5), (0, YB + 0.55, zb + 2.5)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], m["shin"], r, False)
        self.bell = H.empty("k_bell", r, (0, YB + 0.55, zb + 1.34))
        D.loft("k_bellb", [[(C(a) * q, S(a) * q, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, q in ((-0.02, 0.02), (-0.03, 0.12), (-0.10, 0.18), (-0.34, 0.23), (-0.50, 0.30), (-0.58, 0.37), (-0.60, 0.37), (-0.56, 0.33), (-0.40, 0.24))], m["brass"], self.bell, cap=False)
        D.tube("k_clap", [V3((0, 0, -0.1)), V3((0, 0, -0.60))], 0.03, m["under"], self.bell), D.tube("k_axle", [V3((-0.66, 0, 0.0)), V3((0.66, 0, 0.0))], 0.035, m["under"], self.bell)
        # a flagpole with nothing on it
        D.tube("k_pole", [V3((-6.2, 14.5, 0)), V3((-6.2, 14.5, 5)), V3((-6.2, 14.5, 9.6))], 0.050, m["post"], r), D.tube("k_rope", [V3((-6.12, 14.45, 9.3)), V3((-6.05, 14.40, 5)), V3((-6.12, 14.45, 1.2))], 0.008, m["rope"], r)
        sp = [[], [], []]
        for x, y, s_ in ((-13.5, 13, 1.1), (14.5, 11.5, 1.25), (-20, 24, 1.3), (21, 27, 1.4), (-26, 9, 1.2), (28, 12, 1.2), (-9, 38, 1.5), (10, 40, 1.5), (-16, -14, 1.2), (12, -13, 1.2), (30, -12, 1.2), (-34, -10, 1.2)):
            sp[rng.randrange(3)].append((x, y, 0.05, s_, rng.uniform(0, 6.28)))
        for k in range(3):
            if sp[k]:
                W.scatter(f"k_oaks{k}", oaks[k], sp[k]).parent = r
        self._grass(rng)
        self._done()

    def _grass(self, rng):
        n = 34000
        r = np.random.default_rng(8)
        y = 3.6 + 16.6 * r.random(n) ** 1.25
        x = r.uniform(-1, 1, n) * (4.0 + 0.42 * (y - 3.6))
        keep = (np.abs(x) > 0.98) | (r.random(n) < 0.05)
        x, y = x[keep], y[keep]
        n = len(x)
        h = r.uniform(0.32, 0.86, n) * (1 - 0.55 * np.exp(-((np.abs(x) - 0.98) / 0.30) ** 2)) * np.where(np.abs(x) < 0.98, 0.35, 1.0)
        a = r.uniform(0, 2 * np.pi, n)
        self.b = np.stack([x, y, np.full(n, 0.06)], 1)
        self.d = np.stack([np.cos(a), np.sin(a)], 1) * (0.10 + 0.30 * r.random((n, 1))) * h[:, None]
        self.h, self.w = h, r.uniform(0.0045, 0.0085, n)
        self.sd = np.stack([-np.sin(a + 0.5), np.cos(a + 0.5), np.zeros(n)], 1)
        self.ph = r.uniform(0, 6.28, n)
        self.U = np.array((0.0, 0.36, 0.70, 1.0))
        f = [(8 * i + 2 * j, 8 * i + 2 * j + 1, 8 * i + 2 * j + 3, 8 * i + 2 * j + 2) for i in range(n) for j in range(3)]
        me = bpy.data.meshes.new("k_grass")
        me.from_pydata(np.zeros((n * 8, 3)).tolist(), [], f)
        me.materials.append(self.m["dry"]), me.materials.append(self.m["blade"])
        me.polygons.foreach_set("material_index", np.repeat(r.random(n) < 0.45, 3).astype(np.int32))
        o = self.gr = bpy.data.objects.new("k_grass", me)
        o.parent = self.root
        bpy.context.scene.collection.objects.link(o)
        self.walk([], 0.0)

    def walk(self, P, t=0.0, wind=0.5):
        """P: (x, y, how strongly) of everybody who stands in it, and of where they have been."""
        push, down = np.zeros((len(self.h), 2)), np.zeros(len(self.h))
        for x, y, k in P:
            d = self.b[:, :2] - np.array((x, y))
            q = np.hypot(d[:, 0], d[:, 1]) + 1e-4
            w = k * np.exp(-(q / 0.36) ** 4)
            push, down = np.maximum(push * 0 + w[:, None], 0) * np.sign(d) * 0 + push + (d / q[:, None]) * w[:, None], np.maximum(down, w)
        nn = np.linalg.norm(push, axis=1)
        push = push / np.maximum(nn, 1.0)[:, None]
        sway = 0.055 * wind * np.sin(1.7 * t + self.ph * 0.5 + self.b[:, 0] * 0.7)
        out = np.empty((len(self.h), 4, 2, 3), np.float32)
        for j, u in enumerate(self.U):
            c = self.b.copy()
            c[:, :2] += self.d * u * u + push * (0.62 * self.h * u ** 1.3)[:, None]
            c[:, 0] += sway * u * u * self.h
            c[:, 2] += self.h * (u - 0.22 * u * u) * (1 - 0.72 * down)
            w = (self.w * (1 - u) ** 0.6 + 0.0006)[:, None] * self.sd
            out[:, j, 0], out[:, j, 1] = c - w, c + w
        self.gr.data.vertices.foreach_set("co", out.ravel())
        self.gr.data.update()

    def set(self, door=0.0, light=0.0, bell=0.0):
        for e, s in zip(self.leaf, (-1, 1)):
            e.rotation_euler = (0, 0, s * -door * (1.0 if s > 0 else 0.82))
        self.hall.energy = 160 * light
        self.bell.rotation_euler = (bell, 0, 0)


# ---------------------------------------------------------------- the car, on its springs
def handmask(seed, w=150, h=180):
    """One small hand in powder: alpha 0..1, fingers up, thumb to the left."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    x, y = (x / w - 0.5) * 1.0, (y / h) * 1.2                  # x -0.5..0.5, y 0..1.2 (fingers at the top)
    r = np.random.default_rng(seed)

    def cap(a, b, r0, r1):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
        return np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t) - (r0 + (r1 - r0) * t)
    sd = np.hypot((x - 0.02) / 1.0, (y - 0.34) / 1.12) - 0.215                                       # the palm
    sd = np.maximum(sd, -(np.hypot(x - 0.03, y - 0.33) - 0.085 + 0.02 * r.normal()))                  # its hollow does not touch
    tone = np.ones_like(x)
    for bx_, ang, ln in ((-0.150, 0.20, 0.335), (-0.035, 0.05, 0.390), (0.080, -0.07, 0.355), (0.182, -0.24, 0.265)):
        ang += r.normal() * 0.05
        p, dr = np.array((bx_, 0.555 - 0.6 * abs(bx_ - 0.01) ** 1.3)), np.array((-S(ang), C(ang)))
        q = 0.0
        for k, (g, w0) in enumerate(((0.36, 0.046), (0.30, 0.044), (0.26, 0.043))):                  # three pads with a crease between them
            a, b = p + dr * ln * (q + 0.05), p + dr * ln * (q + g - 0.05)
            sd = np.minimum(sd, cap(a, b, w0, w0 * 0.97))
            q += g + 0.02
    a = np.array((-0.200, 0.30))
    for g0, g1, w0 in ((0.0, 0.45, 0.060), (0.60, 1.0, 0.050)):
        d = np.array((-0.150, 0.190))
        sd = np.minimum(sd, cap(a + d * g0, a + d * g1, w0, w0 * 0.92))
    n = np.zeros_like(x)
    for f, k in ((9, 0.5), (22, 0.35), (60, 0.30)):
        q = r.random((int(h / w * f) + 3, f + 3))
        yi, xi = np.linspace(0, q.shape[0] - 1.001, h), np.linspace(0, q.shape[1] - 1.001, w)
        y0, x0 = yi.astype(int), xi.astype(int)
        fy, fx = (yi - y0)[:, None], (xi - x0)[None, :]
        n += k * ((q[y0][:, x0] * (1 - fx) + q[y0][:, x0 + 1] * fx) * (1 - fy) + (q[y0 + 1][:, x0] * (1 - fx) + q[y0 + 1][:, x0 + 1] * fx) * fy)
    a = np.clip(0.5 - (sd + 0.030 * (n - 0.6)) / 0.020, 0, 1) * np.clip(0.35 + 1.25 * n, 0.25, 1) * tone
    a *= np.clip(1.15 - 0.45 * r.random((h, w)) * (n < 0.62), 0, 1)
    return a.astype(np.float32)


def powdermat(name, img, col=(0.86, 0.85, 0.83), k=1.0, rough=0.95, glow=None):
    """White dust where the picture is white; the object's own colour (red channel) says how much of it is there."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (*col, 1), rough
    t, oi, sp, mu, mk = (nt.nodes.new(q) for q in ("ShaderNodeTexImage", "ShaderNodeObjectInfo", "ShaderNodeSeparateColor", "ShaderNodeMath", "ShaderNodeMath"))
    t.image, t.extension = img, "CLIP"
    mu.operation, mk.operation, mk.inputs[1].default_value = "MULTIPLY", "MULTIPLY", k
    if glow:
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*glow, 1), 1.0
    nt.links.new(oi.outputs["Color"], sp.inputs[0]), nt.links.new(t.outputs["Color"], mu.inputs[0]), nt.links.new(sp.outputs[0], mu.inputs[1]), nt.links.new(mu.outputs[0], mk.inputs[0]), nt.links.new(mk.outputs[0], p.inputs["Alpha"])
    return m


def picture(name, a):
    h, w = a.shape
    im = bpy.data.images.new(name, w, h, float_buffer=True, is_data=True)
    q = np.ones((h, w, 4), np.float32)
    q[..., :3] = a[..., None]
    im.pixels.foreach_set(q.ravel())
    im.pack()
    return im


def decal(name, f, nu, nv, m, par):
    """A thin sheet with its own picture coordinates. f(u, v) -> point."""
    v = [tuple(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    fc = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = E.solid(name, v, fc, m, par, True)
    uv = o.data.uv_layers.new(name="u")
    for p in o.data.polygons:
        for li in p.loop_indices:
            k = o.data.loops[li].vertex_index
            uv.data[li].uv = ((k % (nu + 1)) / nu, (k // (nu + 1)) / nv)
    o.visible_shadow = False
    return o


class Ride:
    """My car seen from outside, with springs. put(matrix, sink=(rear left, rear right, front), roll=metres rolled); prints(list) and dust(k)."""
    PR = ((-0.60, 0.952, 0.10), (-0.45, 0.935, -0.12), (-0.25, 0.965, 0.05), (-0.10, 0.940, -0.08), (0.10, 0.960, 0.10), (0.25, 0.935, -0.10), (0.43, 0.955, 0.06), (0.58, 0.940, -0.06), (-0.33, 0.830, 0.20), (0.33, 0.825, -0.15))

    def __init__(self, m, sc):
        self.car = c = N.Sedan(m, sc)
        self.m = m
        b = self.body = H.empty("x_springs", c.root)
        self.whl = []
        bpy.context.view_layer.update()
        gone = [o for o in fam(c.root) if o.name.startswith("n_cpanel") or o.name.startswith("n_pillar") and max((o.matrix_world @ V3(q)).y for q in o.bound_box) < -1.0]
        c.all = [o for o in c.all if o not in gone]
        for o in gone:
            bpy.data.objects.remove(o)
        gh = [(0.930, 0.794, -1.99, 1.04), (1.02, 0.772, -1.90, 0.92), (1.20, 0.710, -1.70, 0.70), (1.36, 0.640, -1.50, 0.48), (1.405, 0.606, -1.43, 0.38), (1.425, 0.585, -1.40, 0.34)]

        def edge(z, w, y0, y1, a, g):                            # the same corner as the glass, a little outside it
            cy, h = (y0 + y1) / 2, (y1 - y0) / 2
            return (w + g) * abs(C(a)) ** 0.34, cy - (h + g) * abs(S(a)) ** 0.42, z
        for s in (-1, 1):                                        # the panel between the back door and the back window
            rows = []
            for q in gh:
                A = [0.30 + (1.24 - 0.30) * k / 22 for k in range(23)]
                out = [edge(*q, a, 0.016) for a in A]
                inn = [edge(*q, a, -0.010) for a in reversed(A)]
                rows.append([(s * x, y, z) for x, y, z in out + inn])
            c.all.append(D.loft("n_sail", rows, m["paint"], c.root))
        for o in list(c.root.children):
            if o is b:
                continue
            if o.name.startswith("n_whl"):
                self.whl.append((o, o.location.copy()))
            else:
                o.parent = b
        bpy.context.view_layer.update()
        ob = next(o for o in fam(b) if o.name.startswith("n_body"))
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        dirn = V3((0, 1.0, -0.62)).normalized()
        up = V3((0, 0.62, 1.0)).normalized()

        def onto(p, off=0.0016):
            hit, q, n, _ = ev.ray_cast(p - dirn * 2.0, dirn)
            return (q + n.normalized() * off) if hit else p
        self.pic = [picture(f"x_hand{k}", handmask(11 + k)) for k in range(4)]
        self.pm = [powdermat(f"x_print{k}", q) for k, q in enumerate(self.pic)]
        self.pr = []
        for k, (x, z, a) in enumerate(self.PR):
            hit, c0, _, _ = ev.ray_cast(V3((x, -4.0, z)) , V3((0, 1, 0)))
            c0 = c0 if hit else V3((x, -2.33, z))
            fl, w, h = (-1 if k % 2 else 1), 0.112, 0.112 * 1.2
            ax, ay = V3((C(a), 0, 0)) + up * S(a), up * C(a) - V3((S(a), 0, 0))
            self.pr.append(decal("x_print", lambda u, v, c0=c0, ax=ax, ay=ay, fl=fl, w=w, h=h: onto(c0 + ax * fl * (u - 0.5) * w + ay * (v - 0.42) * h), 14, 16, self.pm[k % 4], b))
        r = np.random.default_rng(2)
        n = np.zeros((220, 520))
        for f, q in ((7, 0.55), (20, 0.35), (60, 0.25)):
            g = r.random((f + 3, int(f * 2.4) + 3))
            yi, xi = np.linspace(0, g.shape[0] - 1.001, 220), np.linspace(0, g.shape[1] - 1.001, 520)
            y0, x0 = yi.astype(int), xi.astype(int)
            fy, fx = (yi - y0)[:, None], (xi - x0)[None, :]
            n += q * ((g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx) * fy)
        yy, xx = np.mgrid[0:220, 0:520]
        edge = np.clip(np.minimum(np.minimum(xx, 519 - xx) / 70.0, np.minimum(yy, 219 - yy) / 40.0), 0, 1)
        n = np.clip((n - 0.42) * 1.5, 0, 1) * edge * np.clip(0.45 + 1.1 * r.random((220, 520)), 0, 1)
        self.dm = powdermat("x_dust", picture("x_dustp", n.astype(np.float32)))
        cen = V3((0, -2.26, 0.90))
        self.du = decal("x_dust", lambda u, v: onto(cen + V3((1, 0, 0)) * (u - 0.5) * 1.62 + up * (v - 0.5) * 0.62, 0.0010), 90, 34, self.dm, b)
        self.extra = [*self.pr, self.du]
        c.all += self.extra
        self.prints(0), self.dust(0)

    def put(self, M=None, sink=(0, 0, 0), roll=0.0, steer=0.0):
        c = self.car
        on = M is not None
        if on != c.on:
            for o in c.all:
                o.hide_render = not on
            c.on = on
        c.root.matrix_world = M if on else FAR
        l, r_, f = sink
        z = 0.030 - (l + r_) / 4 - f / 2
        self.body.matrix_local = tr((0, 0, z)) @ rot(((l + r_) / 2 - f) / 2.84, 4, "X") @ rot((r_ - l) / 1.6, 4, "Y")
        for o, at in self.whl:
            o.matrix_local = tr(at) @ rot(steer if at.y > 0 else 0, 4, "Z") @ rot(-roll / 0.33, 4, "X")

    def prints(self, a):
        a = [a] * len(self.pr) if isinstance(a, (int, float)) else list(a) + [0] * (len(self.pr) - len(a))
        for o, k in zip(self.pr, a):
            o.color = (k, k, k, 1)

    def dust(self, k):
        self.du.color = (k, k, k, 1)


class Back:
    """What happens on the back seat: cushions that go down, belts that close round nobody, a small hand on the fogged window."""
    XS = (-0.45, 0.0, 0.45)

    def __init__(self, m, cab):
        self.cab = cab
        self.keys = []
        for nm, y0, ax in (("n_bench", -0.93, 2), ("n_bback", None, 1)):
            o = next(o for o in fam(cab.root) if o.name.startswith(nm))
            co = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            o.shape_key_add(name="Basis")
            ks = []
            for x in self.XS:
                q = co.copy()
                if ax == 2:
                    q[:, 2] -= 0.082 * np.exp(-(((q[:, 0] - x) / 0.150) ** 2 + ((q[:, 1] - y0) / 0.165) ** 2) ** 1.5) * (q[:, 2] > 0.40)
                else:
                    q[:, 1] -= 0.045 * np.exp(-(((q[:, 0] - x) / 0.130) ** 2 + ((q[:, 2] - 0.72) / 0.17) ** 2) ** 1.5)
                s = o.shape_key_add(name=f"sit{x}")
                s.data.foreach_set("co", q.ravel())
                ks.append(s)
            self.keys.append(ks)
        for o in [o for o in fam(cab.root) if o.name.startswith("n_strap")]:
            o.hide_render = True
            cab.all.remove(o)
            bpy.data.objects.remove(o)
        self.belt = []
        for x, s, bk in ((-0.45, -1, -0.16), (0.0, 1, 0.215), (0.45, 1, 0.16)):
            top = V3((s * 0.560, -1.345, 1.005)) if x else V3((0.12, -1.345, 0.990))
            low = V3((s * 0.670, -1.120, 0.500)) if x else V3((-0.20, -1.115, 0.500))
            sgn = 1 if x <= 0 else -1                            # the buckle is on this side of the child
            b = V3((bk, -1.075, 0.570))
            if x:
                off = D.bez([top, V3((s * 0.600, -1.290, 0.930)), V3((s * 0.655, -1.215, 0.720)), low], 40)
            else:
                off = D.bez([top, V3((0.09, -1.235, 0.985)), V3((-0.02, -1.120, 0.740)), V3((-0.14, -1.085, 0.600)), low], 40)
            sh = x - sgn * 0.070 * (1 if x else -1) * (1 if x else -1)
            on = D.bez([top, V3((x - sgn * 0.075, -1.200, 0.965)), V3((x - sgn * 0.060, -1.060, 0.900)), V3((x, -1.025, 0.760)), V3((x + sgn * 0.10, -1.030, 0.640)), b], 24)
            lap = D.bez([b, V3((x + sgn * 0.10, -0.965, 0.600)), V3((x, -0.930, 0.610)), V3((x - sgn * 0.13, -0.985, 0.590)), low], 16)
            P1 = [on[i] for i in range(25)] + [lap[i] for i in range(1, 17)]
            P0 = [off[i] for i in range(41)]
            del sh
            v = np.zeros((41 * 4, 3))
            f = [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(40) for i in range(4)]
            o = E.solid("x_belt", v, f, m["beltg"], cab.root, False)
            tg = bx("x_tongue", (0, 0, 0), (0.030, 0.006, 0.044), m["chrome"], cab.root, 0.002)
            self.belt.append((o, tg, np.array([tuple(p) for p in P0]), np.array([tuple(p) for p in P1]), x))
            cab.all += [o, tg]
        # the fogged window, and the hand on its inside
        w = self.win = []
        n = np.clip(0.80 + 0.12 * np.random.default_rng(3).normal(size=(90, 160)), 0, 1).astype(np.float32)
        hm = np.zeros((900, 1600), np.float32) + 1.0
        a = handmask(23, 150, 220)
        self.full = np.kron(n, np.ones((10, 10), np.float32))
        k = hm * (0.86 + 0.14 * self.full)
        j0, i0 = 300, 890
        k[j0:j0 + 220, i0:i0 + 150] *= 1 - 0.94 * np.clip(a * 1.5, 0, 1)
        r = np.random.default_rng(9)
        for q in range(5):                                      # and the water that runs from it
            c, ln, y0 = i0 + int(r.uniform(22, 128)), int(r.uniform(60, 230)), j0 + int(r.uniform(8, 90))
            ys = np.arange(max(0, y0 - ln), y0)
            for y in ys:
                cc = c + int(3 * math.sin(y * 0.06 + q))
                k[y, cc - 2:cc + 2] *= 0.35
        self.fm = [powdermat("x_fog0", picture("x_fogp0", hm * (0.86 + 0.14 * self.full)), (0.50, 0.48, 0.52), 1.0, 0.6, (0.30, 0.235, 0.265)), powdermat("x_fog1", picture("x_fogp1", k), (0.50, 0.48, 0.52), 1.0, 0.6, (0.30, 0.235, 0.265))]
        f = lambda u, v: V3(((u * 2 - 1) * (0.655 - 0.075 * v), -1.925 + 0.495 * v + 0.004, 1.002 + 0.392 * v))    # noqa: E731
        self.fog = [decal("x_fog", f, 2, 2, q, cab.root) for q in self.fm]
        cab.all += self.fog
        e = self.lever = H.empty("x_brake", cab.root, (0.075, -0.265, 0.560))      # the parking brake
        D.tube("x_brk", [V3((0, 0, 0)), V3((0, 0.12, 0.006)), V3((0, 0.17, 0.010))], 0.0075, m["chrome"], e), D.tube("x_brg", [V3((0, 0.105, 0.005)), V3((0, 0.16, 0.009)), V3((0, 0.235, 0.014))], 0.0150, m["soft"], e), D.tube("x_brb", [V3((0, 0.232, 0.014)), V3((0, 0.246, 0.015))], 0.0072, m["chrome"], e)
        cab.all += [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def pull(self, k):
        self.lever.rotation_euler = (0.42 * k, 0, 0)
        bpy.context.view_layer.update()
        return self.lever.matrix_world @ V3((0, 0.170, 0.012))

    def set(self, sit=(0, 0, 0), belt=(0, 0, 0), fog=(0.0, 0.0)):
        """sit, belt: left, middle, right (from behind the wheel, looking forward), 0..1. fog: plain, with the hand."""
        for ks in self.keys:
            for s, k in zip(ks, sit):
                s.value = k
        for (o, tg, P0, P1, x), k in zip(self.belt, belt):
            k0 = ease(k, 0.0, 1.0)
            u = np.linspace(0, 1, 41)[:, None]
            P = P0 * (1 - k0) + P1 * k0
            P[:, 1] += 0.07 * S(PI * k0) * np.sin(np.pi * u[:, 0])
            T_ = np.gradient(P, axis=0)
            T_ /= np.linalg.norm(T_, axis=1)[:, None]
            nr = np.array((0.0, 1.0, 0.35 * k0)) - T_ * (T_ @ np.array((0.0, 1.0, 0.35 * k0)))[:, None]
            sd0 = np.array((0.0, 1.0, 0.0)) - T_ * T_[:, 1:2]
            nr = nr * k0 + np.array((-1.0 if x >= 0 else 1.0, 0, 0)) * (1 - k0)
            nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-9
            sd = np.cross(T_, nr)
            sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
            del sd0
            w, h = 0.0235, 0.0014
            v = np.stack([P - sd * w - nr * h, P + sd * w - nr * h, P + sd * w + nr * h, P - sd * w + nr * h], 1)
            o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
            o.data.update()
            p = V3(P[24])
            tg.matrix_local = tr(p + V3((0, 0.004, -0.004))) @ rot(0.5 - 0.5 * (1 - k0), 4, "X")
        for o, k in zip(self.fog, fog):
            o.color = (k, k, k, 1)
            o.hide_render = k < 0.004 or not self.cab.on


# ---------------------------------------------------------------- the powder, the map
class Tin:
    """Baby powder: a white bottle with a blue cap. The origin is its middle, the holes are at +Z."""

    def __init__(self, m):
        e = self.root = H.empty("x_tin")
        rs = lambda tab: [[(math.copysign(abs(C(a)) ** 0.8, C(a)) * q, math.copysign(abs(S(a)) ** 0.8, S(a)) * q * 0.62, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, q in tab]    # noqa: E731
        D.loft("x_tinb", rs(((-0.085, 0.034), (-0.082, 0.038), (-0.02, 0.0385), (0.050, 0.0385), (0.062, 0.036), (0.070, 0.028))), m["tin"], e), D.loft("x_tinc", rs(((0.068, 0.028), (0.070, 0.0300), (0.092, 0.0300), (0.095, 0.027))), m["tinb"], e)
        bx("x_tinl", (0, -0.0242, -0.010), (0.056, 0.0012, 0.070), m["tinb"], e, 0.0)
        for t, z, s in (("BABY", 0.006, 0.0165), ("POWDER", -0.014, 0.0130)):
            K.text("x_tint", t, s, m["tin"], (0, -0.0252, z), (PI / 2, 0, 0), e, font=N.FONT)

    def put(self, M=None):
        self.root.matrix_world = M if M is not None else FAR


class Map(Place):
    """A road map on the kitchen table. line(k): how far the red pencil has come; tip(k): where it is now."""
    HOME, RAIL, SCH = V3((-0.030, -0.205, 0)), V3((-0.006, 0.010, 0)), V3((0.010, 0.215, 0))

    def __init__(self, m, sc):
        r = self.root = H.empty("x_map")
        self.m = m
        bx("m_table", (0, 0, -0.025), (1.7, 1.2, 0.05), m["table"], r, 0.004)
        K.sheet("m_paper", lambda u, v: ((u * 2 - 1) * 0.30, (v * 2 - 1) * 0.36, 0.0022 + 0.0030 * np.exp(-((np.abs(u * 2 - 1) - 0.5) / 0.03) ** 2) + 0.0030 * np.exp(-((v - 0.5) / 0.012) ** 2)), 90, 110, m["mapp"], r)
        z = 0.0060
        rd = lambda P, w, mt="mapr", dz=0.0: E.solid("m_road", *self._strip(P, w, z + dz), m[mt], r, False)    # noqa: E731
        for x0, y0, x1, y1 in ((-0.24, 0.10, -0.12, 0.30), (0.08, -0.30, 0.27, -0.16), (0.12, 0.05, 0.25, 0.16)):       # parks, a lake
            E.solid("m_green", [(x0, y0, z - 0.0008), (x1, y0 + 0.012, z - 0.0008), (x1 - 0.01, y1, z - 0.0008), (x0 + 0.015, y1 - 0.01, z - 0.0008)], [(0, 1, 2, 3)], m["mapg"], r, False)
        rng = random.Random(4)
        for k in range(9):
            y = -0.31 + 0.075 * k + rng.uniform(-0.01, 0.01)
            if abs(y - 0.01) > 0.03:
                rd([(-0.285, y + rng.uniform(-0.02, 0.02)), (-0.02, y), (0.285, y + rng.uniform(-0.03, 0.03))], 0.0016)
        for x in (-0.22, -0.13, 0.09, 0.16, 0.235):
            rd([(x, -0.345), (x + rng.uniform(-0.02, 0.02), 0), (x + rng.uniform(-0.03, 0.03), 0.345)], 0.0016)
        self.P = [V3(p) for p in D.bez([V3((-0.034, -0.345, 0)), V3((-0.028, -0.18, 0)), V3((-0.004, 0.0, 0)), V3((0.012, 0.19, 0)), V3((0.016, 0.345, 0))], 80)]
        rd([(p.x, p.y) for p in self.P], 0.0040, "mapr", 0.0002)
        rl = [(-0.290, 0.028), (-0.10, 0.012), (0.10, 0.008), (0.290, -0.012)]
        rd(rl, 0.0010, "mapk", 0.0006)
        for k in range(50):
            u = k / 49
            x = -0.285 + 0.57 * u
            y = float(np.interp(x, [q[0] for q in rl], [q[1] for q in rl]))
            bx("m_tie", (x, y, z + 0.0006), (0.0013, 0.0090, 0.0002), m["mapk"], r, 0.0)
        hx, hy = self.HOME.x + 0.034, self.HOME.y
        E.solid("m_home", [(hx - 0.011, hy - 0.010, z + 0.001), (hx + 0.011, hy - 0.010, z + 0.001), (hx + 0.011, hy + 0.004, z + 0.001), (hx, hy + 0.015, z + 0.001), (hx - 0.011, hy + 0.004, z + 0.001)], [(0, 1, 2, 3, 4)], m["mapk"], r, False)
        t = lambda s, x, y, q: K.text("m_word", s, q, m["mapk"], (x, y, z + 0.0008), (0, 0, 0), r, 0.0001, N.FONT)    # noqa: E731
        t("HOME", hx + 0.045, hy, 0.0165), t("RAILROAD", -0.115, 0.030, 0.0140), t("ELEMENTARY", 0.108, 0.226, 0.0165), t("SCHOOL", 0.090, 0.205, 0.0165)
        bx("m_sch", (0.034, 0.215, z + 0.0008), (0.018, 0.024, 0.0004), m["mapk"], r, 0.0)
        n = len(self.P)
        self.i0, self.i1 = min(range(n), key=lambda i: abs(self.P[i].y - self.HOME.y)), min(range(n), key=lambda i: abs(self.P[i].y - self.SCH.y))
        self.red = E.solid("m_red", [(0, 0, 0)] * 122, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(60)], m["redp"], r, False)
        self.z = z
        e = self.pen = H.empty("m_pen", r)
        D.loft("m_penb", [[(C(a) * q, S(a) * q, zz) for a in [2 * PI * i / 6 for i in range(6)]] for zz, q in ((0.022, 0.0038), (0.150, 0.0038), (0.150, 0.0001))], m["pencilw"], e).data.polygons.foreach_set("use_smooth", np.zeros(12 + 2, bool))
        D.loft("m_penw", [[(C(a) * q, S(a) * q, zz) for a in [2 * PI * i / 16 for i in range(16)]] for zz, q in ((0.007, 0.0013), (0.0225, 0.0038))], m["lead"], e), D.loft("m_penl", [[(C(a) * q, S(a) * q, zz) for a in [2 * PI * i / 12 for i in range(12)]] for zz, q in ((0.0, 0.0004), (0.0072, 0.0014))], m["redp"], e)
        for o in fam(r):
            if o.type != "EMPTY" and not o.name.startswith(("m_pen", "m_table")):
                o.visible_shadow = False
        self._done()

    @staticmethod
    def _strip(P, w, z):
        P = [V3((*p[:2], 0)) for p in P]
        v = []
        for j, p in enumerate(P):
            d = (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized()
            n = V3((-d.y, d.x, 0)) * w
            v += [(p.x - n.x, p.y - n.y, z), (p.x + n.x, p.y + n.y, z)]
        return v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(P) - 1)]

    def tip(self, k):
        i = self.i0 + (self.i1 - self.i0) * k
        a = int(min(i, len(self.P) - 2))
        p = self.P[a].lerp(self.P[a + 1], i - a)
        return V3((p.x + 0.0012 * S(k * 40), p.y, self.z + 0.0012))

    def line(self, k):
        v = []
        for j in range(61):
            p = self.tip(k * j / 60)
            w = 0.0022 * (1 + 0.25 * noise.noise((j * 0.4, 0, 0)))
            v += [(p.x - w, p.y, p.z), (p.x + w, p.y, p.z)]
        self.red.data.vertices.foreach_set("co", np.array(v, np.float32).ravel())
        self.red.data.update()


def rim(cab, a):
    """A place on the wheel's rim, and which way the rim runs there."""
    M = cab.wheel.matrix_local
    return M @ V3((0.180 * C(a), 0.176 * S(a), 0)), (M.to_3x3() @ V3((-S(a), C(a), 0))).normalized()


def hold(h, G, tan, s, curl=0.80, thumb=0.35, fd=(-0.20, 0.86, 0.46), pn=(-0.62, 0.10, -0.60), off=0.0):
    """A fist round the rim at G; off: how far the open hand has come away from it."""
    F = V3((fd[0] * s, fd[1], fd[2]))
    F = (F - tan * F.dot(tan)).normalized()
    n = V3((pn[0] * s, pn[1], pn[2]))
    n = (n - F * n.dot(F)).normalized()
    k = min(1.0, off * 9)
    h.set([curl * (1 - 0.72 * k)] * 4, thumb * (1 - 0.6 * k)), h.place(B.grip(G - F * 0.068 - n * (0.028 + off), F, n))


def children(m):
    """Seven of them, the way one sees them between two freight cars: only shapes."""
    dk = D.mat("x_shape", (0.016, 0.014, 0.020), 0.95)
    keep = Q.blacken
    Q.blacken = lambda *a, **k: None
    mm = dict(m, kid=dk, hood=dk, jean=dk, snk=dk, sole=dk, hair=dk, dress=dk, knit=dk, linen=dk, shoe=dk, skin=dk, old=dk, nail=dk, hoodin=dk)
    out = []
    for i, (k, boy) in enumerate(((0.78, True), (0.70, False), (0.64, True), (0.74, False), (0.60, False), (0.70, True), (0.66, False))):
        g = Q.Kid(mm, f"kd{i}", k, 1.18, boy, 3 + i)
        p = bx("kd_pack", (0, 0.165, 1.10), (0.27, 0.14, 0.34), dk, g.root, 0.05)
        p.name = "h_pack"
        for o in g.parts():
            for j in range(len(o.data.materials)):
                o.data.materials[j] = dk
        out.append(g)
    Q.blacken = keep
    return out

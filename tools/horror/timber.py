"""The north woods in October (Nightmare Minutes EP17): golden larches in blue mist, loggers with axes, one very wide pine, a shaving
mirror on a branch, and the Hide-Behind: as thin as a sapling, as tall as the lower branches, always on the other side of something."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import hunan as HU  # noqa: E402
import rider as R  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -400))
AIR = 0.034                                                     # how fast things fade into the mist

MT = Vector((-13.0, 9.0, 0))                                    # the tree the mirror hangs on
PINE, PR = Vector((16.0, 8.0, 0)), 1.02                         # the widest pine in the forest
AX = Vector((-11.0, -13.0, 0))                                  # where the axe is
CL = Vector((48.0, 0.0, 0))                                     # the clearing
CROCK = Vector((1.55, 9.6, 0))                                  # the rock


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


def trail(y):
    return 0.55 * math.sin(y * 0.13) if y > 0 else 0.0


def height(x, y):
    """A forest floor that is flat where people walk."""
    q = 0.34 * noise.noise((x * 0.11, y * 0.11, 3.3)) + 0.10 * noise.noise((x * 0.45, y * 0.45, 8.1))
    k = 1.0
    for px, py, r0, r1 in ((MT.x, MT.y, 2.0, 5.0), (PINE.x, PINE.y, 4.0, 8.0), (AX.x, AX.y, 2.0, 5.0), (CL.x, CL.y, 11.0, 19.0)):
        k = min(k, ease((math.hypot(x - px, y - py) - r0) / (r1 - r0)))
    k = min(k, ease((abs(x - trail(y)) - 0.8) / 2.4))
    return q * k


# ---------------------------------------------------------------- materials
def _needles(m, glow=0.0):
    """Thin golden needles: the light comes through them."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tl, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.55
    em, ad = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeAddShader")
    em.name, em.inputs["Strength"].default_value = "own", glow
    nt.links.new(src, tl.inputs["Color"]), nt.links.new(b.outputs[0], mx.inputs[1]), nt.links.new(tl.outputs[0], mx.inputs[2])
    nt.links.new(src, em.inputs["Color"]), nt.links.new(mx.outputs[0], ad.inputs[0]), nt.links.new(em.outputs[0], ad.inputs[1]), nt.links.new(ad.outputs[0], out.inputs["Surface"])
    return m


def _bark(name, a, b, sc, bump, plates=0.0):
    """Bark that runs up the tree: noise squeezed sideways, with dark cracks."""
    m = D.mat(name, a, 0.95, b, 3.0, 0.0)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new(k)), nt.links.new
    tc, src = next(n for n in nt.nodes if n.type == "TEX_COORD"), bs.inputs["Base Color"].links[0].from_socket
    mp, no, vo, mr, mi, bp, ad = N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeTexVoronoi"), N("ShaderNodeMapRange"), N("ShaderNodeMix"), N("ShaderNodeBump"), N("ShaderNodeMath")
    mp.inputs["Scale"].default_value = (sc, sc, sc * 0.22)
    ln(tc.outputs["Object"], mp.inputs["Vector"]), ln(mp.outputs[0], no.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.6, 7
    ds = N("ShaderNodeVectorMath")                              # the noise bends the cracks
    ds.operation = "MULTIPLY_ADD"
    ds.inputs[1].default_value = (0.5, 0.5, 0.5)
    ln(no.outputs["Color"], ds.inputs[0]), ln(mp.outputs[0], ds.inputs[2])
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.0
    ln(ds.outputs[0], vo.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.16 + plates
    ln(vo.outputs["Distance"], mr.inputs["Value"])
    mi.data_type = "RGBA"
    mi.inputs["A"].default_value = (*[q * 0.30 for q in b], 1)
    ln(mr.outputs[0], mi.inputs["Factor"]), ln(src, mi.inputs["B"]), ln(mi.outputs["Result"], bs.inputs["Base Color"])
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.35
    ln(no.outputs["Fac"], ad.inputs[0]), ln(mr.outputs[0], ad.inputs[2]), ln(ad.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, 0.03
    ln(bp.outputs["Normal"], bs.inputs["Normal"])
    return m


def plaid(name, a, b, size=0.075):
    """A wool jacket in two colours of checks."""
    m = D.mat(name, a, 1.0, tuple(q * 0.72 for q in a), 220, 0.5)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    N, ln = (lambda k: nt.nodes.new(k)), nt.links.new
    tc, src = next(n for n in nt.nodes if n.type == "TEX_COORD"), bs.inputs["Base Color"].links[0].from_socket
    sx, u = N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath")
    ln(tc.outputs["Object"], sx.inputs[0])
    u.operation, u.inputs[1].default_value = "MULTIPLY_ADD", 1.0
    ln(sx.outputs["Y"], u.inputs[0]), ln(sx.outputs["X"], u.inputs[2])

    def stripe(sk):
        p, g = N("ShaderNodeMath"), N("ShaderNodeMath")
        p.operation, p.inputs[1].default_value = "PINGPONG", size
        g.operation, g.inputs[1].default_value = "GREATER_THAN", size * 0.5
        ln(sk, p.inputs[0]), ln(p.outputs[0], g.inputs[0])
        return g.outputs[0]
    s1, s2 = stripe(u.outputs[0]), stripe(sx.outputs["Z"])
    ad, mu, mi = N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMix")
    ln(s1, ad.inputs[0]), ln(s2, ad.inputs[1])
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", 0.47
    ln(ad.outputs[0], mu.inputs[0])
    mi.data_type = "RGBA"
    mi.inputs["B"].default_value = (*b, 1)
    ln(mu.outputs[0], mi.inputs["Factor"]), ln(src, mi.inputs["A"]), ln(mi.outputs["Result"], bs.inputs["Base Color"])
    return m


def mats():
    m = R.mats(dict(cut=D.mat("s_cut", (0.02, 0.02, 0.02), 0.9), dark=D.mat("s_dark", (0.004, 0.004, 0.005), 0.9)))
    a = lambda q, k=AIR: BI.air(q, k)    # noqa: E731
    st = D.mat("t_steel", (0.42, 0.42, 0.41), 0.30, (0.20, 0.18, 0.16), 24, 0.25)
    BI._metal(st, 0.85)
    m.update(
        bark=a(_bark("t_bark", (0.150, 0.094, 0.066), (0.072, 0.050, 0.040), 22, 0.9)), pine=a(_bark("t_pine", (0.300, 0.150, 0.080), (0.150, 0.080, 0.050), 9.5, 1.0, 0.05)),
        twig=a(D.mat("t_twig", (0.075, 0.052, 0.040), 0.95, (0.040, 0.030, 0.024), 20)), gold=a(_needles(D.mat("t_gold", (0.80, 0.42, 0.040), 0.6, (0.62, 0.25, 0.020), 1.6), 0.30), 0.017),
        gold2=a(_needles(D.mat("t_gold2", (0.74, 0.47, 0.060), 0.6, (0.58, 0.33, 0.030), 2.6), 0.30), 0.017), soil=a(D.mat("t_soil", (0.215, 0.125, 0.048), 0.98, (0.072, 0.060, 0.036), 1.1, 0.9)),
        litter=a(D.mat("t_litter", (0.60, 0.325, 0.060), 0.8, (0.36, 0.175, 0.034), 1.5)), grass=a(D.mat("t_grass", (0.250, 0.190, 0.070), 0.8, (0.120, 0.115, 0.045), 1.0)),
        fern=a(_needles(D.mat("t_fern", (0.300, 0.150, 0.045), 0.8, (0.150, 0.085, 0.030), 2.0))), moss=a(D.mat("t_moss", (0.085, 0.105, 0.034), 1.0, (0.036, 0.052, 0.020), 9, 1.0)),
        rock=a(D.mat("t_rock", (0.200, 0.200, 0.192), 0.95, (0.050, 0.068, 0.034), 2.3, 1.0)), cutw=a(D.mat("t_cutw", (0.52, 0.34, 0.18), 0.85, (0.40, 0.24, 0.12), 34, 0.4)),
        steel=st, haft=D.mat("t_haft", (0.36, 0.215, 0.110), 0.55, (0.24, 0.135, 0.070), 16, 0.3), tin=BI._metal(D.mat("t_tin", (0.30, 0.29, 0.27), 0.42, (0.17, 0.13, 0.10), 30, 0.3), 0.8), cord=D.mat("t_cord", (0.30, 0.24, 0.16), 0.95),
        thing=a(_bark("t_thing", (0.044, 0.035, 0.030), (0.020, 0.016, 0.014), 40, 1.0), 0.026), thingh=a(D.mat("t_thingh", (0.040, 0.034, 0.028), 0.9, (0.018, 0.015, 0.013), 30), 0.026), claw=a(D.mat("t_claw", (0.105, 0.080, 0.058), 0.4, (0.040, 0.030, 0.024), 26, 0.2), 0.026),
        wool1=a(plaid("t_wool1", (0.300, 0.032, 0.026), (0.018, 0.016, 0.016)), 0.026), wool2=a(plaid("t_wool2", (0.085, 0.110, 0.060), (0.022, 0.024, 0.018)), 0.026), wool3=a(D.mat("t_wool3", (0.125, 0.088, 0.055), 1.0, (0.080, 0.056, 0.036), 160, 0.5), 0.026),
        wool4=a(plaid("t_wool4", (0.085, 0.105, 0.165), (0.024, 0.026, 0.036)), 0.026), wool5=a(plaid("t_wool5", (0.330, 0.215, 0.075), (0.060, 0.034, 0.018)), 0.026), wool6=a(D.mat("t_wool6", (0.080, 0.086, 0.092), 1.0, (0.050, 0.054, 0.060), 160, 0.5), 0.026),
        felt=a(D.mat("t_felt", (0.105, 0.078, 0.054), 1.0, (0.062, 0.046, 0.034), 60, 0.5), 0.026), felt2=a(D.mat("t_felt2", (0.040, 0.038, 0.036), 1.0, (0.024, 0.023, 0.022), 60, 0.5), 0.026), band=a(D.mat("t_band", (0.030, 0.022, 0.018), 0.7), 0.026),
        knitr=a(D.mat("t_knitr", (0.250, 0.040, 0.030), 1.0, (0.160, 0.026, 0.020), 110, 0.8), 0.026), knitg=a(D.mat("t_knitg", (0.150, 0.145, 0.130), 1.0, (0.095, 0.092, 0.084), 110, 0.8), 0.026),
        pants=a(D.mat("t_pants", (0.082, 0.066, 0.050), 0.95, (0.050, 0.041, 0.033), 130, 0.4), 0.026), pants2=a(D.mat("t_pants2", (0.050, 0.058, 0.078), 0.95, (0.033, 0.038, 0.052), 130, 0.4), 0.026), boot=a(D.mat("t_boot", (0.110, 0.056, 0.030), 0.55, (0.052, 0.028, 0.018), 14, 0.5), 0.026),
        sole=a(D.mat("t_sole", (0.030, 0.024, 0.020), 0.9), 0.026), white=a(D.mat("t_white", (0.52, 0.50, 0.46), 0.6, (0.34, 0.325, 0.30), 60), 0.026), brown=a(D.mat("t_brown", (0.095, 0.050, 0.026), 0.55, (0.050, 0.026, 0.014), 60), 0.026), black=a(D.mat("t_black", (0.026, 0.020, 0.017), 0.5, (0.014, 0.011, 0.010), 60), 0.026),
        red=a(D.mat("t_redh", (0.230, 0.090, 0.034), 0.55, (0.140, 0.050, 0.020), 60), 0.026), skinm=a(D.mat("t_skinm", (0.60, 0.425, 0.340), 0.55, (0.490, 0.315, 0.240), 62, 0.30), 0.026), bandana=D.mat("t_bandana", (0.300, 0.040, 0.030), 0.95, (0.190, 0.026, 0.020), 60, 0.3))
    m["eye"], m["eyek"] = V.emit("t_eye", (1.0, 0.66, 0.24), 1.0)
    m["glow"] = [n.inputs["Strength"] for k in ("gold", "gold2") for n in m[k].node_tree.nodes if n.name == "own"]
    m["flame"], m["flamek"] = V.emit("t_flame", (1.0, 0.56, 0.18), 9.0)
    return m


# ---------------------------------------------------------------- larches
def larch_mesh(rng, m, h, r0, low=5.0, rough=0.06, bark=0, tufts=6200, wob=0.30, side=2.6, flare=0.55):
    """A larch in October: straight trunk, dead stubs below, drooping golden branches above."""
    bm = bmesh.new()
    ox = rng.uniform(0, 99)
    ax = lambda z: Vector((wob * (noise.noise((z * 0.16, ox, 0)) - noise.noise((0, ox, 0))) * min(1, max(0, z) / 4), wob * (noise.noise((z * 0.16, ox, 7)) - noise.noise((0, ox, 7))) * min(1, max(0, z) / 4), z))    # noqa: E731
    rad = lambda z: r0 * (1 - 0.90 * max(0, z) / h) * (1 + flare * math.exp(-max(z, 0) * 4.5))    # noqa: E731
    n = 40 if r0 > 0.5 else 24
    prev, z, zs = None, -0.3, []
    while z < h * 0.985:
        zs.append(z)
        z += (0.09 if z < 3.2 else 0.30 if z < 8 else 1.1) if r0 > 0.12 else (0.14 if z < 1 else 0.5)
    lob, ph = rng.randint(4, 6), rng.uniform(0, 6)
    for z in zs:
        c, row = ax(z), []
        fl = math.exp(-max(z, 0) * 5)
        for i in range(n):
            a = 2 * PI * i / n
            f = 1 + rough * noise.noise((C(a) * 3.2 + ox, S(a) * 3.2, z * 0.8)) + rough * 0.7 * noise.noise((C(a) * 9 + ox, S(a) * 9, z * 2.2)) + 0.30 * fl * max(0, C(a * lob + ph)) ** 2 * (flare > 0.3)
            row.append(bm.verts.new(c + Vector((C(a), S(a), 0)) * rad(z) * f))
        if prev:
            for i in range(n):
                bm.faces.new((prev[i], prev[(i + 1) % n], row[(i + 1) % n], row[i])).material_index = 0
        prev = row
    tips = []

    def limb(p, d, L, r, depth, droop, live):
        seg, rows, q = 6, [], p.copy()
        for k in range(seg + 1):
            u = k / seg
            x = d.cross(Vector((0.3, 0.2, 1))).normalized()
            y = d.cross(x).normalized()
            rr = r * (1 - 0.85 * u)
            rows.append([bm.verts.new(q + x * C(t) * rr + y * S(t) * rr) for t in [2 * PI * i / 4 for i in range(4)]])
            if depth and k:
                for sg in (-1, 1):
                    s = (x * sg + Vector((rng.gauss(0, 0.2), rng.gauss(0, 0.2), -0.35 * live + rng.gauss(0, 0.2)))).normalized()
                    limb(q, (d * 0.55 + s * 0.8).normalized(), L * (0.50 - 0.28 * u) * rng.uniform(0.7, 1.2), rr * 0.5, 0, droop, live)
            if live and (depth == 0 or u > 0.3):
                tips.append((q.copy(), d.copy()))
            d = (d + Vector((rng.gauss(0, 0.08), rng.gauss(0, 0.08), droop + rng.gauss(0, 0.06)))).normalized()
            q = q + d * L / seg
        for a, b in zip(rows, rows[1:]):
            for i in range(4):
                bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])).material_index = 1
    z = low
    while z < h * 0.97:
        w = 1 - (z - low) / (h - low)
        for _ in range(rng.randint(2, 4)):
            a = rng.uniform(0, 6.283)
            limb(ax(z) + Vector((0, 0, rng.uniform(-0.2, 0.2) * min(1, h / 12))), Vector((C(a), S(a), rng.uniform(-0.12, 0.30))).normalized(), (0.25 + side * w ** 0.75) * rng.uniform(0.7, 1.15), max(0.006, rad(z) * 0.22), 1, -0.045, 1)
        z += (0.55 + 0.35 * w) * min(1, h / 14)
    if low > 3:                                                 # dead stubs
        for _ in range(rng.randint(5, 9)):
            z, a = rng.uniform(2.3, low), rng.uniform(0, 6.283)
            limb(ax(z), Vector((C(a), S(a), rng.uniform(-0.3, 0.2))).normalized(), rng.uniform(0.25, 0.9), rad(z) * 0.09, 0, -0.02, 0)
    big = h > 9
    for _ in range(tufts):
        p, d = rng.choice(tips)
        p = p + d * rng.uniform(0, 0.12) + Vector((rng.gauss(0, 0.03), rng.gauss(0, 0.03), rng.gauss(0, 0.02)))
        for _k in range(3 if big else 5):                       # a tuft of needles
            a = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.1, 0.8))).normalized()
            b = a.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
            L, w = (rng.uniform(0.09, 0.19), 0.017) if big else (rng.uniform(0.032, 0.055), 0.0038)
            bm.faces.new([bm.verts.new(p + a * L * i + b * w * j) for i, j in ((0, 0), (0.5, 1), (1, 0), (0.5, -1))]).material_index = 2
    me = bpy.data.meshes.new("larch")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    for q in (m["pine"] if bark else m["bark"], m["twig"], m["gold"] if rng.random() < 0.6 else m["gold2"]):
        me.materials.append(q)
    return me


HOT = ((0.0, 0.0, 2.2, 9.0), (0.0, 12.0, 3.0, 7.0), (MT.x, MT.y - 1.0, 2.5, 3.0), (PINE.x, PINE.y - 2.0, 3.6, 3.6), (AX.x, AX.y - 1.0, 2.6, 2.6), (CL.x, CL.y, 5.0, 8.0))
KEY = {}                                                        # trees with a job: name -> (x, y, radius)


def trunk(name, z):
    """How thick a tree with a job is at this height."""
    x, y, r = KEY[name]
    return r * (1 - 0.90 * z / (18.0 if name == "mirror" else 20.0))


def forest(rng, m):
    bm_ = V.grid("t_ground", 300, 250, lambda u, v: _ground(u, v), m["soil"])
    bm_.data.polygons.foreach_set("use_smooth", np.ones(len(bm_.data.polygons), bool))
    trees = []
    kinds = [larch_mesh(rng, m, rng.uniform(17, 25), rng.uniform(0.17, 0.34), rng.uniform(4.2, 7.0)) for _ in range(9)]
    young = [larch_mesh(rng, m, rng.uniform(2.4, 5.0), rng.uniform(0.022, 0.045), 0.25, 0.02, 0, 2600, 0.10, rng.uniform(0.8, 1.2), 0.2) for _ in range(6)]
    spots = []

    def add(name, x, y, r, h=20.0, low=5.0, **kw):
        me = larch_mesh(random.Random(sum(map(ord, name))), m, h, r, low, 0.035, wob=0.10, flare=0.18, **kw)
        o = D.put(me, x, y, height(x, y) - 0.02, 1, 0)
        o.name = "t_key_" + name
        spots.append((x, y)), trees.append(o)
        KEY[name] = (x, y, r)
    add("hook", 0.95, -3.55, 0.20), add("back", -0.92, -9.0, 0.19), add("side", 1.60, -3.0, 0.24), add("thin", -1.45, 9.4, 0.17)
    add("post", 1.52, -6.3, 0.27), add("mirror", MT.x, MT.y, 0.19, 18, 4.5), add("axe", AX.x, AX.y, 0.26)
    me = larch_mesh(random.Random(77), m, 33, PR, 9.0, 0.07, 1, 7000, 0.0, 3.6, 0.22)
    o = D.put(me, PINE.x, PINE.y, -0.03, 1, 0)
    o.name = "t_key_pine"
    spots.append((PINE.x, PINE.y)), trees.append(o)

    def free(x, y, w):
        if abs(x - trail(y)) < 1.25 + w and -30 < y < 34:
            return False
        if math.hypot((x - CL.x) / 8.5, (y - CL.y) / 13.0) < 1:
            return False
        if abs(x - PINE.x) < 1.7 + w and PINE.y - 17 < y < PINE.y:
            return False
        for q, r in ((MT + Vector((0, -1.6, 0)), 2.5), (PINE + Vector((0, 0.2, 0)), 4.8), (PINE + Vector((0, -5, 0)), 3.0), (AX + Vector((0, -1.8, 0)), 2.6), (CROCK, 1.8)):
            if math.hypot(x - q.x, y - q.y) < r + w:
                return False
        return True
    for n, ks, w, sc in ((640, kinds, 0.5, (0.85, 1.20)), (420, young, 0.0, (0.7, 1.35))):
        k = 0
        while k < n:
            x, y = rng.uniform(-46, 78), rng.uniform(-42, 58)
            if not free(x, y, w) or ks is young and 0.6 < x < 4.6 and -1.5 < y < 9.5 or w and 1.0 < x < 4.3 and 0.5 < y < 7.0 or any((x - a) ** 2 + (y - b) ** 2 < (1.7 if w else 0.8) ** 2 for a, b in spots):
                continue
            spots.append((x, y))
            trees.append(D.put(rng.choice(ks), x, y, height(x, y) - 0.03, rng.uniform(*sc), rng.uniform(0, 6.283), rng.gauss(0, 0.018)))
            k += 1
    for i, o in enumerate(trees):                               # most crowns let the sun by, or it would be night down here
        o.visible_shadow = i % 5 < 2 and not (o.location.x > CL.x - 4 and abs(o.location.y - CL.y) < 22)
    # the floor
    r = np.random.default_rng(3)

    def near(n, w=1.0, clear=False):
        out = []
        while len(out) < n:
            x0, y0, a, b = HOT[r.integers(0, len(HOT) - (0 if clear else 1))]
            x, y = x0 + r.normal() * a, y0 + r.normal() * b
            if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < (q[2] * 1.2) ** 2 for q in KEY.values()) or math.hypot(x - PINE.x, y - PINE.y) < PR * 1.25 or w and abs(x - trail(y)) < 0.55 * w:
                continue
            out.append((x, y))
        return out
    for k in range(3):
        me = D.tuft(rng, m["grass"], 22, rng.uniform(0.16, 0.30), 0.6)
        D.merged("t_grass", me, [(x, y, height(x, y) - 0.01, r.uniform(0.6, 1.3), r.uniform(0, 6.3), 0) for x, y in near(900, 1.0)])
    for k in range(2):
        D.merged("t_fern", D.fern(rng, m["fern"]), [(x, y, height(x, y) - 0.02, r.uniform(0.5, 1.0), r.uniform(0, 6.3), 0) for x, y in near(150, 1.7) if math.hypot(x - MT.x, y - MT.y + 1) > 1.4 and math.hypot(x - PINE.x, y - PINE.y + 2) > 2.4])
    for k in range(3):                                          # fallen needles lie in little heaps
        bm = bmesh.new()
        for _ in range(26):
            a, p, L = r.uniform(0, 6.283), r.normal(size=2) * 0.055, r.uniform(0.020, 0.040)
            d, s = Vector((C(a), S(a), r.normal() * 0.18)) * L, Vector((-S(a), C(a), 0)) * 0.0016
            q = Vector((*p, 0.004 + 0.008 * r.random()))
            bm.faces.new([bm.verts.new(v) for v in (q - d - s, q + d - s, q + d + s, q - d + s)])
        me = bpy.data.meshes.new("lit")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m["litter"])
        D.merged("t_litter", me, [(x, y, height(x, y) + 0.004, r.uniform(0.7, 1.7), r.uniform(0, 6.3), 0) for x, y in near(5200, 0.0, True)])
    for k in range(5):
        me = D.rock_mesh(rng, m["rock"] if k % 2 else m["moss"], 0.6)
        for x, y in near(9, 1.9):
            if math.hypot(x - MT.x, y - MT.y) > 1.6 and math.hypot(x - PINE.x, y - PINE.y + 3) > 3.4 and math.hypot(x - AX.x, y - AX.y + 1) > 1.8:
                D.put(me, x, y, height(x, y) - 0.03, r.uniform(0.10, 0.34), r.uniform(0, 6))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    for v in bm.verts:
        p = v.co.copy()
        a = 1 + 0.34 * noise.noise(p * 0.9 + Vector((4.2, 1.1, 0))) + 0.13 * noise.noise(p * 2.3) + 0.055 * noise.noise(p * 5.5) + 0.022 * noise.noise(p * 13) + 0.008 * noise.noise(p * 31)
        k = p.dot(Vector((0.35, -0.72, 0.60)))                  # a flat face where the frost split it
        v.co = p * a * (1 - 0.16 * max(0, k - 0.62) / 0.38)
        v.co.z *= 0.86
    me = bpy.data.meshes.new("boulder")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(m["rock"])
    o = D.put(me, CROCK.x, CROCK.y, 0.16, (0.92, 0.74, 0.98), 0.4)
    o.name = "t_boulder"
    for (x, y, a, L, q) in ((-2.9, 4.5, 0.5, 5.0, 0.17), (3.4, -9.2, 1.9, 4.2, 0.15), (PINE.x - 4.4, PINE.y - 5.6, 0.9, 5.4, 0.19), (AX.x + 2.6, AX.y + 2.2, -0.5, 5.0, 0.17)):
        import hollow as HO
        d = Vector((C(a), S(a), 0)) * L / 2
        HO.log("t_log", Vector((x, y, q * 0.72)) - d, Vector((x, y, q * 0.80)) + d, q, m["bark"], int(x * 3), None, m["cutw"] if x < 6 else m["twig"])
    return trees


def _ground(u, v):
    x, y = -60 + 156 * u, -56 + 130 * v
    return x, y, np.vectorize(height)(x, y)


# ---------------------------------------------------------------- the loggers
SW, HZ, L1, FT = 0.176, 0.775, 0.360, 0.078                     # half the shoulders, height of the hips, a thigh and a shin, the ankle


def _loft(name, tab, m, par, n=64, sq=0.86, wr=0.0, seed=0, cap=True, op=None):
    """Rings (z, half width, half depth, y): a little square, with folds."""
    rows = []
    for j, (z, w, d, yc) in enumerate(tab):
        row = []
        for i in range(n + (1 if op else 0)):
            a = 2 * PI * i / n if op is None else -PI / 2 + math.radians(op) + (2 * PI - 2 * math.radians(op)) * i / n
            ca, sa = (math.copysign(abs(q) ** sq, q) for q in (C(a), S(a)))
            f = 1 + wr * (noise.noise((C(a) * 2.4, S(a) * 2.4 + seed, z * 9)) + 0.6 * noise.noise((C(a) * 6, S(a) * 6 + seed, z * 17)))
            row.append((ca * w * f, yc + sa * d * f, z))
        rows.append(row)
    return D.loft(name, rows, m, par, cap=cap, closed=op is None)


def fine(tab, k=5):
    """More rings between the given ones."""
    z = [q[0] for q in tab]
    t = np.linspace(0, len(tab) - 1, (len(tab) - 1) * k + 1)
    return [tuple(float(np.interp(u, range(len(tab)), [q[c] for q in tab])) for c in range(len(z) and 4)) for u in t]


class Logger(R.Girl):
    """Faces -Y. pose(matrix without scale, ...): feet are found from the hips, so he can walk, stand and sit on the ground."""

    def __init__(self, m, name, k=1.12, coat="wool1", pants="pants", hat="felt", hatm="felt", hair="brown", beard=1.0, seed=1, hairs=5000, bandana=False):
        mm = dict(m, old=m["skinm"], skin=m["skinm"], dress=m[coat], knit=m[coat], hair=m[hair])
        super().__init__(mm, name, False, True, {}, seed)
        self.k = k
        gone = [self.dress, self.collar, *self.cardi, *self.short] + [o for lg in self.legs for o in fam(lg)] + [o for o in self.head.children_recursive if o.name.startswith("h_brow")]
        for o in gone:
            bpy.data.objects.remove(o)
        self.cardi, self.short, self.hair = [], [], {}
        r, wl, pn = self.root, m[coat], m[pants]
        for o in self.long:                                     # a man's arms fill the sleeves
            o.scale = (1.16, 1.16, 1)
        body = [(0.800, 0.150, 0.110, 0.004), (0.801, 0.172, 0.130, 0.004), (0.83, 0.181, 0.138, 0.002), (0.92, 0.181, 0.137, 0.0), (1.02, 0.182, 0.134, -0.002), (1.12, 0.194, 0.134, -0.002), (1.20, 0.203, 0.128, 0.0), (1.255, 0.188, 0.112, 0.004), (1.292, 0.138, 0.090, 0.006), (1.318, 0.082, 0.072, 0.006), (1.334, 0.062, 0.060, 0.004)]
        _loft("l_coat", fine(body), wl, r, 90, 0.84, 0.030, seed)
        for z0, w, d in ((1.310, 0.0, 0.0),):                   # the collar, turned down
            rows = []
            for q, dz in ((0.0, 0.0), (0.004, 0.026), (0.015, 0.034), (0.034, 0.018), (0.056, -0.020), (0.062, -0.034)):
                rows.append([(C(a) * (0.066 + q), S(a) * (0.064 + q) + 0.004, z0 + dz - 0.010 * max(0, -S(a))) for a in [math.radians(-90 + 20 + 320 * i / 60) for i in range(61)]])
            D.loft("l_collar", rows, wl, r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        for j in range(5):                                      # buttons
            z = 0.875 + 0.088 * j
            d = float(np.interp(z, [q[0] for q in body], [q[2] for q in body]))
            b = D.loft("l_button", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 16 for i in range(16)]] for y, q in ((0.004, 0.0105), (-0.004, 0.0105), (-0.006, 0.008))], m["band"], r)
            b.location = (0.012, -d - 0.004, z)
        for s in (-1, 1):                                       # two chest pockets
            rows = [[(s * 0.088 + 0.052 * (-1 + 2 * i / 12), -float(np.interp(z, [q[0] for q in body], [q[2] for q in body])) * (1 - 0.42 * abs((s * 0.088 + 0.052 * (-1 + 2 * i / 12)) / 0.195) ** 2.6) - 0.007, z) for i in range(13)] for z in np.linspace(1.045, 1.155, 7)]
            D.loft("l_pocket", rows, wl, r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.007
        _loft("l_seat", fine([(0.700, 0.120, 0.086, 0.012), (0.706, 0.142, 0.106, 0.010), (0.74, 0.154, 0.116, 0.008), (0.80, 0.156, 0.116, 0.006), (0.86, 0.154, 0.112, 0.004)]), pn, r, 60, 0.9, 0.02, seed + 3)
        if bandana:
            D.loft("l_bandana", [[(C(a) * w * (1 + 0.04 * S(7 * a)), 0.002 + S(a) * d * (1 + 0.04 * S(7 * a)), z) for a in [2 * PI * i / 60 for i in range(60)]] for z, w, d in ((1.316, 0.060, 0.058), (1.322, 0.070, 0.066), (1.338, 0.071, 0.067), (1.350, 0.062, 0.060), (1.352, 0.052, 0.050))], m["bandana"], r)
        # legs: thigh, shin with the trouser tucked into a tall boot, foot
        self.leg = []
        for s in (-1, 1):
            th, sh, ft = H.empty(name + "_th"), H.empty(name + "_sh"), H.empty(name + "_ft")
            _loft("l_thigh", fine([(0.040, 0.050, 0.055, 0), (0.030, 0.076, 0.084, 0), (-0.04, 0.086, 0.096, 0), (-0.18, 0.078, 0.088, 0), (-0.32, 0.066, 0.074, 0), (-0.375, 0.056, 0.064, 0), (-0.40, 0.034, 0.040, 0)]), pn, th, 40, 1.0, 0.035, seed + s)
            _loft("l_shin", fine([(0.045, 0.030, 0.036, 0), (0.030, 0.052, 0.060, 0), (0.0, 0.064, 0.072, 0), (-0.06, 0.068, 0.076, 0.004), (-0.13, 0.071, 0.078, 0.006), (-0.165, 0.062, 0.068, 0.006), (-0.170, 0.040, 0.045, 0.006)]), pn, sh, 40, 1.0, 0.040, seed + 2 * s)
            _loft("l_boot", fine([(-0.140, 0.052, 0.056, 0.005), (-0.141, 0.0580, 0.0630, 0.005), (-0.150, 0.0590, 0.0640, 0.005), (-0.24, 0.051, 0.057, 0.005), (-0.31, 0.043, 0.049, 0.002), (-0.37, 0.041, 0.047, 0.0), (-0.40, 0.030, 0.036, 0)]), m["boot"], sh, 36, 1.0, 0.022, seed + 5 * s)
            for nm, mt, grow, z0, hs in (("l_foot", "boot", 0.0, 0.014, 1.0), ("l_sole", "sole", 0.004, 0.0, 0.0)):
                rows = []
                for y, w, h in ((0.066, 0.018, 0.050), (0.054, 0.034, 0.086), (0.015, 0.040, 0.100), (-0.045, 0.042, 0.082), (-0.100, 0.046, 0.060), (-0.150, 0.043, 0.052), (-0.180, 0.030, 0.042), (-0.194, 0.012, 0.030)):
                    hh = h if hs else 0.022
                    rows.append([(C(a) * (w + grow), y * (1.02 if grow else 1), z0 - FT + max(0, S(a) * 0.5 + 0.5) ** 0.55 * hh) for a in [2 * PI * i / 26 for i in range(26)]])
                D.loft(nm, rows, m[mt], ft)
            self.leg.append((th, sh, ft))
        self._head(m, hat, hatm, hair, beard, seed, hairs)

    def _head(self, m, hat, hatm, hair, beard, seed, hairs):
        hc, hd, w, ht = self.hc, self.head, m[hair], m[hatm]
        at = lambda rows: [[tuple(Vector(p) + hc) for p in q] for q in rows]    # noqa: E731
        if hat == "felt":                                       # a soft hat with a brim that has seen rain
            rows = []
            for zz, a, b, oy, dent in ((0.050, 0.086, 0.106, 0.004, 0), (0.060, 0.094, 0.114, 0.004, 0), (0.085, 0.094, 0.113, 0.004, 0), (0.115, 0.088, 0.106, 0.004, 0), (0.142, 0.079, 0.096, 0.004, 0.2), (0.158, 0.064, 0.082, 0.004, 0.6), (0.160, 0.040, 0.058, 0.004, 1.0), (0.152, 0.018, 0.036, 0.004, 1.0), (0.146, 0.003, 0.010, 0.004, 1.0)):
                rows.append([(C(t) * a, oy + S(t) * b, zz + 0.006 * C(2 * t) * (1 - dent) - 0.018 * dent * max(0, -S(t)) ** 2) for t in [2 * PI * i / 60 for i in range(60)]])
            D.loft("l_hat", at(rows), ht, hd)
            rows = []
            for q, up in ((0.0, 0.0), (0.010, 0.006), (0.030, 0.004), (0.055, -0.002), (0.076, -0.004), (0.080, 0.0)):
                rows.append([(C(t) * (0.090 + q), 0.004 + S(t) * (0.110 + q), 0.052 + up + 0.016 * (q / 0.08) * C(2 * t + 0.4) + 0.010 * (q / 0.08) * noise.noise((C(t) * 1.6, S(t) * 1.6, seed))) for t in [2 * PI * i / 72 for i in range(72)]])
            D.loft("l_brim", at(rows), ht, hd, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
            D.loft("l_hatband", at([[(C(t) * a, 0.004 + S(t) * b, zz + 0.006 * C(2 * t)) for t in [2 * PI * i / 60 for i in range(60)]] for zz, a, b in ((0.060, 0.0955, 0.1155), (0.064, 0.0970, 0.1170), (0.080, 0.0965, 0.1160), (0.084, 0.0950, 0.1140))]), m["band"], hd, cap=False)
        elif hat == "toque":                                    # a knitted cap, rolled at the edge
            rows = [[(C(t) * a * (1 + 0.012 * S(26 * t)), 0.006 + S(t) * b * (1 + 0.012 * S(26 * t)), zz + 0.020 * S(t)) for t in [2 * PI * i / 156 for i in range(156)]] for zz, a, b in
                    ((0.036, 0.086, 0.104), (0.034, 0.096, 0.114), (0.046, 0.100, 0.118), (0.066, 0.099, 0.117), (0.076, 0.094, 0.112), (0.078, 0.090, 0.108), (0.100, 0.088, 0.105), (0.130, 0.074, 0.088), (0.152, 0.048, 0.058), (0.162, 0.020, 0.024), (0.164, 0.002, 0.002))]
            D.loft("l_toque", at(rows), ht, hd)
        else:                                                   # a flat cap
            rows = [[(C(t) * a * (1 + 0.012 * S(8 * t)), oy + S(t) * b, zz + 0.016 * max(0, S(t)) + 0.003 * S(5 * t)) for t in [2 * PI * i / 70 for i in range(70)]] for zz, a, b, oy in
                    ((0.040, 0.088, 0.106, 0.006), (0.052, 0.098, 0.118, 0.004), (0.070, 0.110, 0.131, 0.0), (0.094, 0.112, 0.133, -0.004), (0.114, 0.096, 0.112, -0.010), (0.126, 0.055, 0.065, -0.016), (0.129, 0.004, 0.005, -0.018))]
            D.loft("l_cap", at(rows), ht, hd)
            D.loft("l_visor", at([[(C(t) * a, -0.074 + S(t) * b, zz - 0.17 * max(0, -S(t)) * b) for t in [2 * PI * i / 50 for i in range(50)]] for zz, a, b in ((0.048, 0.074, 0.090), (0.052, 0.079, 0.096), (0.058, 0.080, 0.097), (0.063, 0.072, 0.086))]), ht, hd)
        # beard, moustache, brows, hair under the hat
        face = [o for o in hd.children if o.name.startswith("h_face")][0]
        bpy.context.view_layer.update()
        r = np.random.default_rng(seed + 8)
        P, k, grid = [], 9, {}

        def root(x, z):
            hit, p, n, _ = face.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
            return (np.array(face.matrix_local @ p) - np.array(hc), np.array(n)) if hit else (None, None)
        full = beard >= 0.8
        for _ in range(hairs):
            c = r.random()
            if c < 0.70 and not full:
                continue
            if c < 0.70:
                a = r.uniform(-1, 1)
                x, z = a * 0.86, -0.30 - 0.66 * r.random() ** 0.8
                if abs(x) < 0.26 and z > -0.475 or abs(x) < 0.62 and z > -0.36:
                    continue
                ln, dn = (0.050 + 0.050 * (1 - abs(a)) * r.uniform(0.6, 1.1)) * beard, np.array((x * 0.35, -0.30, -1.0))
            elif c < 0.80:
                x, z = r.uniform(-0.36, 0.36), r.uniform(-0.40, -0.33)
                ln, dn = 0.030 + 0.016 * r.random(), np.array((np.sign(x) * 1.3, -0.55, -0.55))
            elif c < 0.845:
                sx = r.choice((-1, 1))
                x = sx * r.uniform(0.16, 0.62)
                z = 0.285 - 0.30 * (abs(x) - 0.38) ** 2 + r.normal() * 0.022
                ln, dn = 0.014 * r.uniform(0.7, 1.3), np.array((sx * 1.0, -0.75, 0.10))
            else:
                a = r.uniform(-0.42, PI + 0.42)
                p = np.array((C(a) * 0.086, 0.004 + S(a) * 0.104, r.uniform(-0.050, 0.046)))
                dn, ln = np.array((C(a) * 0.35, S(a) * 0.35, -0.95)), r.uniform(0.022, 0.052)
                n, x = np.array((C(a), S(a), 0)), None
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
        E.ribbons("l_beard", np.array(P), 0.00100 * math.sqrt(15000 / hairs) * (1 - 0.65 * np.linspace(0, 1, k)), w, hd)
        if full:
            rows = []
            for j in range(16):
                u = j / 15
                zz, wd, dp = -0.070 - 0.066 * u * beard, 0.056 * (1 - u ** 2.2) ** 0.5 + 0.002, 0.030 * (1 - u ** 2.0) ** 0.5 + 0.002
                rows.append([(C(t) * wd, -0.050 - 0.008 * S(PI * u) + S(t) * dp, zz) for t in [2 * PI * i / 40 for i in range(40)]])
            D.loft("l_beardb", at(rows), w, hd)

    def parts(self):
        return [o for e in (self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands], *[x for g in self.leg for x in g]) for o in fam(e) if o.type != "EMPTY"]

    def hide(self):
        for e in (self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands], *[x for g in self.leg for x in g]):
            e.matrix_world = FAR

    def shoulder(self, T, i):
        return T @ Vector(((-1, 1)[i] * SW, 0.004, self.zs - 0.048))

    def pose(self, M, drop=0.0, lean=0.0, feet=((-0.085, 0.0, 0.0, 0.0), (0.085, 0.0, 0.0, 0.0)), nod=0.0, turn=0.0, tilt=0.0, hands=(None, None), hint=(0.75, 0.55, -0.55), twist=0.0, knees=(0.0, 0.0), roll=0.0):
        """feet: (x, y, z, pitch) on the ground, in his own frame. hands: world matrices, None hangs, or ("swing", a). knees: how far they fall outwards."""
        K = Matrix.Scale(self.k, 4)
        G = M @ K
        T = G @ tr((0, 0, HZ - drop)) @ rot(lean, 4, "X") @ rot(roll, 4, "Y") @ rot(twist, 4, "Z") @ tr((0, 0, -HZ))
        T0 = G @ tr((0, 0, HZ - drop)) @ rot(lean * 0.5, 4, "X") @ tr((0, 0, -HZ))
        self.root.matrix_world = self.T = T
        self.head.rotation_euler = (nod, tilt, turn)
        fw = (M.to_3x3() @ Vector((0, -1, 0))).normalized()
        sd = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
        A = L1 * self.k
        for i, (th, sh, ft) in enumerate(self.leg):
            s = (-1, 1)[i]
            hp = T0 @ Vector((s * 0.080, 0.006, HZ))
            x, y, z, p = feet[i]
            an = G @ Vector((x, y, z + FT))
            v = an - hp
            L = min(v.length, 2 * A - 0.002)
            v = v.normalized()
            an = hp + v * L
            f = fw + sd * s * knees[i] + Vector((0, 0, 0.02))
            pp = f - v * f.dot(v)
            kn = hp + v * L / 2 + pp.normalized() * math.sqrt(max(1e-6, A * A - L * L / 4))
            th.matrix_world = H.Arm._frame(hp, kn - hp, pp) @ K
            sh.matrix_world = H.Arm._frame(kn, an - kn, pp) @ K
            ft.matrix_world = tr(an) @ M.to_3x3().to_4x4() @ rot(s * 0.10 + s * 0.4 * knees[i], 4, "Z") @ rot(p, 4, "X") @ K
        R3 = T.to_3x3().normalized()
        A = self.A * self.k
        for i, (u, f) in enumerate(self.arms):
            s, sh, hm = (-1, 1)[i], self.shoulder(T, i), hands[i]
            if isinstance(hm, tuple):
                w, hm = sh + R3 @ Vector((s * 0.050, -0.030 - hm[1], -(2 * A - 0.03) * (1 - 0.10 * abs(hm[1])))), None
            else:
                w = hm.translation.copy() if hm else sh + R3 @ Vector((s * 0.055, -0.030, -(2 * A - 0.025)))
            v = w - sh
            L = min(v.length, 2 * A - 0.003)
            v = v.normalized()
            w = sh + v * L
            q = R3 @ Vector((s * hint[0], hint[1], hint[2]))
            pp = q - v * q.dot(v)
            el = sh + v * L / 2 + pp.normalized() * math.sqrt(max(1e-6, A * A - L * L / 4))
            u.matrix_world, f.matrix_world = H.Arm._frame(sh, el - sh, pp) @ K, H.Arm._frame(el, w - el, pp) @ K
            if hm:
                hm = hm.copy()
                hm.translation = w
            else:
                hm = B.grip(w, w - el, R3 @ Vector((-s, 0.15, 0)))
            self.hands[i].place(hm @ K)

    def clasp(self, T, i, at, along, side, back=0.066, off=0.027, hint=(0.75, 0.55, -0.55), bend=0.55, start=(0, -1, 0)):
        """The fist of arm i round something that runs along a line. T: his frame (self.T of the same pose)."""
        A = Vector(along).normalized()
        R3 = T.to_3x3().normalized()
        s, k, A0 = (-1, 1)[i], self.k, self.A * self.k
        sh = self.shoulder(T, i)
        F, q, pn = R3 @ Vector(start), R3 @ Vector((s * hint[0], hint[1], hint[2])), R3 @ Vector(side)
        for _ in range(14):
            Fp = (F - A * F.dot(A) * (1 - bend)).normalized()
            n = (pn - Fp * pn.dot(Fp)).normalized()
            w = Vector(at) - Fp * back * k - n * off * k
            v = w - sh
            ln = min(v.length, 2 * A0 - 0.003)
            v = v.normalized()
            hp = q - v * q.dot(v)
            el = sh + v * ln / 2 + hp.normalized() * math.sqrt(max(1e-6, A0 ** 2 - ln * ln / 4))
            F = (F * 0.5 + (sh + v * ln - el).normalized() * 0.5).normalized()
        return B.grip(w, Fp, n)

    def walk(self, M, s, axe=None, nod=0.10, turn=0.0, swing=1.0, arms=None):
        """s: metres walked."""
        ST, K = 1.16, self.k
        ph = s / ST
        ft = []
        for i in (0, 1):
            p = (ph + 0.5 * i) % 1.0
            a = 0.30 / K * ST
            if p < 0.60:
                u = p / 0.60
                y = -a + 2 * a * u
                z, r = 0.050 * max(0, (u - 0.62) / 0.38) ** 1.5, -0.22 * max(0, 1 - u / 0.16) + 0.60 * max(0, (u - 0.62) / 0.38) ** 1.4
            else:
                u = (p - 0.60) / 0.40
                e = u * u * (3 - 2 * u)
                y = a - 2 * a * e
                z, r = 0.050 * (1 - u) ** 2 + 0.105 * S(PI * u) ** 1.2, 0.60 * (1 - u) ** 1.6 - 0.22 * u ** 2
            ft.append(((-0.075, 0.075)[i], y, z, r))
        q = 2 * PI * ph
        b = 0.020 * C(2 * q)
        sw = 0.17 * S(q + PI / 2) * swing
        h = [("swing", sw), ("swing", -sw)]
        M = M @ tr((0.012 * S(q), 0, 0))
        kw = dict(drop=0.038 + b, lean=0.055, nod=nod, turn=turn + 0.05 * S(q), twist=0.05 * S(q + PI / 2), feet=ft)
        if axe:                                                 # on the right shoulder
            self.pose(M, hands=h, **kw)
            d = Vector((-0.030, 0.175, 0.205)).normalized()
            g = Vector((-0.168, -0.168, 1.105))
            G = self.T @ g
            dw = (self.T.to_3x3() @ d).normalized()
            h[0] = self.clasp(self.T, 0, G, dw, (0.25, 0.55, -0.5), hint=(0.9, 0.35, -0.7))
            axe.hold(G, dw, self.T.to_3x3().normalized() @ Vector((0.0, 1.0, -0.8)), 0.20, self.k)
        self.pose(M, hands=arms or h, **kw)


class Axe:
    """A felling axe. The haft runs along +Z from its end (0) to the head (0.84); the edge looks along -Y."""
    L = 0.84

    def __init__(self, m, name="axe"):
        e = self.root = H.empty(name)
        rows = []
        for j in range(40):
            u = j / 39
            z = self.L * u
            a = 0.0145 + 0.0050 * math.exp(-(u / 0.05) ** 2) + 0.004 * u
            c = 0.018 * S(PI * 1.35 * u) - 0.010 * (1 - u) ** 4
            q = 0.4 if j == 0 else 1
            rows.append([(C(t) * a * 0.72 * q, S(t) * a * 1.25 * q + c, z) for t in [2 * PI * i / 20 for i in range(20)]])
        D.loft("a_haft", rows, m["haft"], e)
        rows = []                                               # the head: eye block at the haft, thinning to a curved edge
        for y, w, z0, z1 in ((0.062, 0.017, 0.755, 0.825), (0.058, 0.019, 0.750, 0.830), (0.020, 0.020, 0.752, 0.830), (-0.015, 0.019, 0.750, 0.832), (-0.060, 0.012, 0.738, 0.842), (-0.105, 0.0065, 0.722, 0.852), (-0.138, 0.0012, 0.712, 0.858), (-0.146, 0.0003, 0.722, 0.850)):
            row = []
            for i in range(24):
                a = 2 * PI * i / 24
                ca, sa = (math.copysign(abs(q) ** 0.35, q) for q in (C(a), S(a)))
                row.append((ca * w, y - 0.010 * (1 - sa * sa) * (y < -0.12), (z0 + z1) / 2 + sa * (z1 - z0) / 2))
            rows.append(row)
        o = D.loft("a_head", rows, m["steel"], e)
        o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
        D.loft("a_wedge", [[(C(a) * 0.012, S(a) * 0.022 + 0.004, z) for a in [2 * PI * i / 20 for i in range(20)]] for z in (0.80, self.L + 0.006)], m["haft"], e)

    def hold(self, at, along, edge, s, k=1.0):
        """The point s metres up the haft is at `at`; the haft runs along `along`."""
        z = Vector(along).normalized()
        y = -(Vector(edge) - z * Vector(edge).dot(z)).normalized()
        self.root.matrix_world = tr(at) @ Matrix((y.cross(z), y, z)).transposed().to_4x4() @ Matrix.Scale(k, 4) @ tr((0, 0, -s))

    def hide(self):
        self.root.matrix_world = FAR


class Glass:
    """A round shaving mirror in a tin frame with a hanging ring."""
    RD = 0.125

    def __init__(self, m):
        e = self.root = H.empty("glass")
        g = bpy.data.materials.new("t_mirror")
        g.use_nodes = True
        b = g.node_tree.nodes["Principled BSDF"].inputs
        b["Metallic"].default_value, b["Roughness"].default_value, b["Base Color"].default_value = 1.0, 0.012, (0.86, 0.87, 0.85, 1)
        r = self.RD
        rg = lambda q, y, n=72: [(C(a) * q, y, S(a) * q) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        o = D.loft("g_mirrorface", [rg(r, 0.0), rg(r * 0.5, 0.0), rg(0.0005, 0.0)], g, e, cap=False)
        o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
        D.loft("g_mirrorback", [rg(r, 0.010), rg(r * 1.03, 0.012), rg(r * 0.6, 0.018), rg(0.001, 0.020)], m["tin"], e, cap=False)
        rows = []
        for t in [2 * PI * i / 90 for i in range(91)]:
            rows.append([(C(t) * (r + 0.0065 * C(q)), 0.003 + 0.0085 * S(q), S(t) * (r + 0.0065 * C(q))) for q in [2 * PI * i / 12 for i in range(12)]])
        D.loft("g_mirrorrim", rows, m["tin"], e, cap=False)
        D.tube("g_mirrorcord", [Vector((-0.060, 0.012, 0.112)), Vector((-0.020, 0.012, 0.215)), Vector((0.0, 0.010, 0.232)), Vector((0.020, 0.012, 0.215)), Vector((0.060, 0.012, 0.112))], 0.0022, m["cord"], e)

    def place(self, at, yaw=0.0, pitch=0.0, sway=0.0):
        self.root.matrix_world = tr(at) @ rot(yaw, 4, "Z") @ rot(pitch, 4, "X") @ rot(sway, 4, "Y")

    def hide(self):
        self.root.matrix_world = FAR


# ---------------------------------------------------------------- the Hide-Behind
class Twigs:
    """Four long fingers laid round something. The axis of that thing is Z of the matrix; `turn` slides them round it."""

    def __init__(self, m, name, R0, n=4, length=0.30, gap=0.060, thick=0.0105, seed=1, s=1):
        self.f = []
        r = random.Random(seed)
        for k in range(n):
            e = H.empty(f"{name}_f")
            L = length * (0.86, 1.05, 1.0, 0.80, 0.7)[k] * r.uniform(0.96, 1.04)
            z0, rows, N = (k - (n - 1) / 2) * gap, [], 54
            sag = (k - (n - 1) / 2) * 0.10
            for j in range(N):
                u = j / (N - 1)
                kn = (0.30, 0.62, 0.86)
                bow = 0.0
                for a, b in zip((0.0, *kn), (*kn, 1.0)):
                    if a <= u <= b:
                        bow = S(PI * (u - a) / (b - a)) * (b - a)
                w = thick * (1 - 0.46 * u) * (1 + 0.34 * sum(math.exp(-((u - q) / 0.030) ** 2) for q in kn)) * (0.06 + 0.94 * min(1, (1 - u) / 0.16) ** 0.8)
                lift = thick * 0.94 + min(0.058, 0.30 * R0) * bow * (1 if u < 0.86 else 0.2)
                lift = max(lift, w * 0.96)
                an = s * L * u / R0
                c = Vector((C(an) * (R0 + lift), S(an) * (R0 + lift), z0 + sag * L * u + 0.004 * S(u * 9 + k)))
                rows.append((c, w, an))
            pts = []
            for c, w, an in rows:
                x, y = Vector((C(an), S(an), 0)), Vector((0, 0, 1))
                pts.append([c + x * C(t) * w + y * S(t) * w for t in [2 * PI * i / 14 for i in range(14)]])
            q = int(N * 0.86)
            D.loft(name + "_finger", pts[:q + 1], m["thing"], e), D.loft(name + "_nail", pts[q - 1:], m["claw"], e)
            self.f.append(e)

    def set(self, M=None, turn=0.0, wave=0.0, t=0.0):
        """turn 0: the tips are a finger's length past the edge. wave: they drum."""
        for k, e in enumerate(self.f):
            e.matrix_world = FAR if M is None else M @ rot(turn + wave * S(t * 5.2 - k * 0.85), 4, "Z")


def laid(m, name, ob, xs, y0, length, thick, seed=1):
    """Fingers that come over the top of a rough thing from behind (+Y) and hang down the front. xs: where each one lies."""
    bpy.context.view_layer.update()
    inv, r, out = ob.matrix_world.inverted(), random.Random(seed), []

    def ray(p, d):
        a = inv @ Vector(p)
        ok, q, n, _ = ob.ray_cast(a, (inv @ (Vector(p) + Vector(d)) - a).normalized())
        return (ob.matrix_world @ q, (ob.matrix_world.to_3x3() @ n).normalized()) if ok else None
    for k, x in enumerate(xs):
        prof = [q for q in (ray((x, y0 - 0.012 * j, 4.0), (0, 0, -1)) for j in range(70)) if q]
        P = [prof[0]]
        for q in prof:
            if (q[0] - P[-1][0]).length > 0.012:
                P.append(q)
        L = length * (0.86, 1.05, 1.0, 0.78)[k] * r.uniform(0.95, 1.05)
        acc, use = 0.0, [P[0]]
        for a, b in zip(P, P[1:]):
            acc += (b[0] - a[0]).length
            use.append(b)
            if acc > L:
                break
        N, rows, kn = 54, [], (0.30, 0.62, 0.86)
        for j in range(N):
            u = j / (N - 1)
            f = u * (len(use) - 1)
            i = min(len(use) - 2, int(f))
            c, n = use[i][0].lerp(use[i + 1][0], f - i), use[i][1].lerp(use[i + 1][1], f - i).normalized()
            bow = next(S(PI * (u - a) / (b - a)) * (b - a) for a, b in zip((0.0, *kn), (*kn, 1.0)) if a <= u <= b)
            w = thick * (1 - 0.46 * u) * (1 + 0.34 * sum(math.exp(-((u - q) / 0.030) ** 2) for q in kn)) * (0.06 + 0.94 * min(1, (1 - u) / 0.16) ** 0.8)
            rows.append((c + n * max(w, thick * 0.94 + 0.075 * bow * (1 if u < 0.86 else 0.2)), n, w))
        for _ in range(3):
            rows = [rows[0]] + [((a[0] + b[0] * 2 + c[0]) / 4, b[1], b[2]) for a, b, c in zip(rows, rows[1:], rows[2:])] + [rows[-1]]
        pts = []
        for j, (c, n, w) in enumerate(rows):
            t = (rows[min(N - 1, j + 1)][0] - rows[max(0, j - 1)][0]).normalized()
            x_ = t.cross(n).normalized()
            y_ = x_.cross(t)
            pts.append([c + x_ * C(a) * w + y_ * S(a) * w for a in [2 * PI * i / 14 for i in range(14)]])
        q = int(N * 0.86)
        e = H.empty(name + "_f")
        D.loft(name + "_finger", pts[:q + 1], m["thing"], e), D.loft(name + "_nail", pts[q - 1:], m["claw"], e)
        out.append((e, pts[0][0]))
    return out


class Hider:
    """Stands on two thin legs, faces -Y. The spine is a curve from the hips to the head, so it can bend right over a man."""
    HIP, SHL, TOP = 1.52, 2.66, 3.06

    def __init__(self, sc, m, seed=2):
        rng = random.Random(seed)
        self.m = m
        self.o = E.solid("w_spine", np.zeros((56 * 18, 3)) + (0, 0, -400), [(j * 18 + i, j * 18 + (i + 1) % 18, (j + 1) * 18 + (i + 1) % 18, (j + 1) * 18 + i) for j in range(55) for i in range(18)] + [tuple(range(18))[::-1], tuple(55 * 18 + i for i in range(18))], m["thing"])
        self.lump = np.array([[1 + 0.16 * noise.noise((C(2 * PI * i / 18) * 1.7, S(2 * PI * i / 18) * 1.7, j * 0.22)) for i in range(18)] for j in range(56)])
        r = np.random.default_rng(seed)
        self.nh = 900
        self.hu, self.ha, self.hl, self.hj = r.uniform(0.02, 0.97, self.nh), r.uniform(0, 2 * PI, self.nh), r.uniform(0.05, 0.20, self.nh), r.normal(size=(self.nh, 3)) * 0.018
        kk = 5
        f = []
        for i in range(self.nh):
            b = i * 2 * kk
            f += [(b + j, b + j + 1, b + kk + j + 1, b + kk + j) for j in range(kk - 1)]
        self.fur = E.solid("w_fur", np.zeros((self.nh * 2 * kk, 3)) + (0, 0, -400), f, m["thingh"])
        self.leg = []
        for s in (-1, 1):
            a, b, c = H.empty("w_th"), H.empty("w_sh"), H.empty("w_ft")
            for par, r0, r1, L in ((a, 0.040, 0.029, 0.80), (b, 0.031, 0.020, 0.80)):
                rows = [[(C(q) * w * (1 + 0.16 * noise.noise((C(q) * 2, S(q) * 2, z * 5 + s))), S(q) * w * (1 + 0.16 * noise.noise((C(q) * 2 + 4, S(q) * 2, z * 5))), z) for q in [2 * PI * i / 14 for i in range(14)]]
                        for z, w in [(0.018 - (L + 0.030) * j / 25, (r0 + (r1 - r0) * j / 25 + 0.010 * math.exp(-(j / 2.2) ** 2)) * (0.45 if j == 0 else 0.8 if j == 25 else 1)) for j in range(26)]]
                D.loft("w_leg", rows, m["thing"], par)
            for q in range(4):                                  # roots for feet
                an = -PI / 2 + (q - 1.5) * 0.42
                d = Vector((C(an), S(an), 0))
                D.tube("w_toe", [Vector((0, 0, 0.055)), d * 0.09 + Vector((0, 0, 0.040)), d * 0.19 + Vector((0, 0, 0.016)), d * 0.27 + Vector((0, 0, 0.006))], 0.0115, m["thing"], c)
            self.leg.append((a, b, c))
        self.arm = []
        for s in (-1, 1):
            a = Limb(s, dict(m, skin=m["thing"], cloth=m["thing"]))
            for e in (a.u, a.f, a.h):
                for o in fam(e):
                    if o.name.startswith("g_sleeve"):
                        bpy.data.objects.remove(o)
                    elif o.name.startswith("g_nail"):
                        o.data.materials.clear(), o.data.materials.append(m["claw"])
                    elif o.type != "EMPTY":
                        o.name = "w_" + o.name[2:]
            for par in (a.u, a.f):
                for o in fam(par):
                    if o.type != "EMPTY":
                        o.scale = (0.56, 0.60, 1)
                ln, tp = [], []
                for q in range(6):                              # little twigs along the arm, some still with gold on them
                    z, an, L = -0.03 - 0.26 * (q + rng.random()) / 6, rng.uniform(0, 6.283), rng.uniform(0.035, 0.105)
                    d = Vector((C(an), S(an), rng.uniform(-0.9, 0.2))).normalized()
                    p = [Vector((C(an) * 0.008, S(an) * 0.008, z))]
                    for _ in range(5):
                        p.append(p[-1] + d * L / 5)
                        d = (d + Vector((rng.gauss(0, 0.2), rng.gauss(0, 0.2), rng.gauss(0, 0.2)))).normalized()
                    ln.append(p), tp.extend(p[3:])
                E.tubes("w_twigsa", ln, 0.0019, m["thing"], par)
                bm = bmesh.new()
                for _ in range(95):
                    p = Vector(rng.choice(tp))
                    d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.1, 0.8))).normalized()
                    b = d.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
                    bm.faces.new([bm.verts.new(p + d * 0.017 * i + b * 0.0015 * j) for i, j in ((0, 0), (0.5, 1), (1, 0), (0.5, -1))])
                D.obj("w_tuftsa", bm, m["gold2"], par, shade=False)
            for o in fam(a.h):                                  # fingers as long as twigs
                if "palm" in o.name:
                    o.scale = (0.66, 0.75, 1)
                elif o.type != "EMPTY":
                    o.scale = (0.72, 0.72, 1.75)
                    o.location.z += 0.060 if "knuckle" not in o.name else 0.0
                    if "knuckle" in o.name:
                        o.scale, o.location = (0.66, 0.66, 1.4), (o.location.x * 0.72, o.location.y * 0.72, o.location.z * 1.75 + 0.060)
            self.arm.append(a)
        # the head: a long knot of wood with two pale eyes, twigs on top with a little gold left on them
        h = self.head = H.empty("w_head")
        rows = []
        for j in range(40):
            u = j / 39
            z = -0.045 + 0.40 * u
            w = 0.034 + 0.040 * S(PI * min(1, u * 1.10 + 0.05)) ** 0.8 - 0.030 * max(0, u - 0.80) / 0.20
            row = []
            for i in range(44):
                a = 2 * PI * i / 44
                f_ = 1 + 0.10 * noise.noise((C(a) * 2.2, S(a) * 2.2, z * 14)) + 0.05 * noise.noise((C(a) * 6, S(a) * 6, z * 30))
                fr = max(0, -S(a)) ** 2
                x, y = C(a) * w * 0.94, S(a) * w * 1.08
                ez = math.exp(-((z - 0.205) / 0.026) ** 2)
                y += fr * 0.030 * ez * math.exp(-((abs(x) - 0.030) / 0.015) ** 2)      # the hollows of the eyes
                y += fr * 0.012 * math.exp(-((z - 0.085) / 0.050) ** 2) * math.exp(-(x / 0.012) ** 2)
                row.append((x * f_, y * f_, z))
            rows.append(row)
        self.skull = D.loft("w_skull", rows, m["thing"], h)
        self.eyes = []
        for s in (-1, 1):
            e = H.empty("w_eyeh", h, (s * 0.0295, -0.050, 0.205))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1)
            o = bpy.context.object
            o.name, o.scale, o.parent = "w_eyeb", (0.0100, 0.0062, 0.0100), e
            o.data.materials.append(m["eye"])
            o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1, location=(0, -0.0054, 0))
            p = bpy.context.object
            p.name, p.scale, p.parent = "w_pupil", (0.0022, 0.0016, 0.0072), e
            p.data.materials.append(m["dark"])
            self.eyes.append(e)
        tw, tips = [], []
        for k in range(9):
            a, L = rng.uniform(0, 6.283), rng.uniform(0.25, 0.62)
            p = Vector((C(a) * 0.028, S(a) * 0.028, 0.325))
            d = Vector((C(a) * 0.5, S(a) * 0.5, 1)).normalized()
            ln = [p]
            for q in range(7):
                d = (d + Vector((rng.gauss(0, 0.16), rng.gauss(0, 0.16), rng.gauss(0.02, 0.10)))).normalized()
                ln.append(ln[-1] + d * L / 7)
                if q > 1 and rng.random() < 0.7:
                    d2 = (d + Vector((rng.gauss(0, 0.7), rng.gauss(0, 0.7), rng.gauss(0, 0.3)))).normalized()
                    s2 = [ln[-1] + d2 * L * 0.12 * w for w in range(5)]
                    tw.append(s2), tips.extend(s2[2:])
            tw.append(ln), tips.extend(ln[5:])
        E.tubes("w_twigs", tw, 0.0036, m["thing"], h)
        bm = bmesh.new()
        for _ in range(900):
            p = Vector(rng.choice(tips))
            a = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0.1, 0.8))).normalized()
            b = a.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
            bm.faces.new([bm.verts.new(p + a * 0.036 * i + b * 0.0030 * j) for i, j in ((0, 0), (0.5, 1), (1, 0), (0.5, -1))])
        D.obj("w_tufts", bm, m["gold2"], h, shade=False)
        self.hide()

    def parts(self):
        return [self.o] + [o for e in (*[x for g in self.leg for x in g], *[x for a in self.arm for x in (a.u, a.f, a.h)], self.head) for o in fam(e) if o.type != "EMPTY" and o.name[:7] not in ("w_twigs", "w_tufts")]

    def show(self, camera=True, shadow=True):
        for o in (self.o, self.fur, *[o for e in (*[x for g in self.leg for x in g], *[x for a in self.arm for x in (a.u, a.f, a.h)], self.head) for o in fam(e) if o.type != "EMPTY"]):
            o.visible_camera, o.visible_shadow = camera, shadow

    def hide(self):
        for e in (*[x for g in self.leg for x in g], *[x for a in self.arm for x in (a.u, a.f, a.h)], self.head):
            e.matrix_world = FAR
        for o in (self.o, self.fur):
            o.matrix_world = FAR

    def pose(self, M, head=(0.0, 0.0, None), mid=(0.0, 0.05), hands=("down", "down"), feet=((-0.07, 0.0, 0.0), (0.07, 0.0, 0.0)), nod=0.0, turn=0.0, tilt=0.0, lids=1.0, hip=(0.0, 0.0, 0.0), glow=1.0, neck=None):
        """head: where the bottom of the head is, in its own frame (None: standing height). mid: how the back bows (x, y). hands: "down", "up",
        ("up", spread) or (world wrist, world finger direction, world palm direction)."""
        V3 = Vector
        h0 = V3((hip[0], hip[1], self.HIP + hip[2]))
        h3 = V3((head[0], head[1], self.TOP if head[2] is None else head[2]))
        L = self.TOP - self.HIP
        up = 0.42 * L
        h1 = h0 + V3((mid[0] * 0.4, mid[1] * 0.4, up))
        fwd = V3((h3.x - h0.x, h3.y - h0.y, 0))
        low = max(0.0, (self.TOP - h3.z) / 1.2)                 # the lower the head, the more the neck comes from above
        h2 = h3 + V3((mid[0], mid[1], 0)) - fwd * 0.30 * min(1, low * 1.4) + V3((0, 0, -up * (1 - 2.4 * min(1, low))))
        if neck:                                                # which way the neck comes from
            h2 = h3 + V3(neck)
        u = np.linspace(0, 1, 56)[:, None]
        P = [np.array(q) for q in (h0, h1, h2, h3)]
        c = (1 - u) ** 3 * P[0] + 3 * u * (1 - u) ** 2 * P[1] + 3 * u * u * (1 - u) * P[2] + u ** 3 * P[3]
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        x = np.cross(np.array((0.0, -1.0, 0.02)), t)
        x /= np.linalg.norm(x, axis=1)[:, None] + 1e-9
        y = np.cross(t, x)
        w = np.interp(u[:, 0], (0, 0.03, 0.10, 0.45, 0.66, 0.74, 0.84, 1.0), (0.030, 0.058, 0.066, 0.056, 0.078, 0.062, 0.036, 0.033))
        a = 2 * np.pi * np.arange(18) / 18
        r_ = w[:, None] * self.lump
        v = c[:, None] + (r_ * np.cos(a))[..., None] * x[:, None] + (r_ * 0.86 * np.sin(a))[..., None] * y[:, None]
        self.o.data.vertices.foreach_set("co", v.reshape(-1, 3).astype(np.float32).ravel()), self.o.data.update()
        self.o.matrix_world = self.fur.matrix_world = M
        k = self.hu * 55
        j = np.minimum(54, k.astype(int))
        fr = (k - j)[:, None]
        ip = lambda q: q[j] * (1 - fr) + q[j + 1] * fr    # noqa: E731
        cc, xx, yy = ip(c), ip(x), ip(y)
        ww = (w[j] * (1 - fr[:, 0]) + w[j + 1] * fr[:, 0])[:, None]
        n = np.cos(self.ha)[:, None] * xx + np.sin(self.ha)[:, None] * yy
        b0 = cc + n * ww * 0.92
        q = np.linspace(0, 1, 5)[None, :, None]
        pts = b0[:, None] + n[:, None] * 0.030 * np.sin(q * 1.9) + (np.array((0, 0, -1.0)) * self.hl[:, None])[:, None] * q ** 1.3 + self.hj[:, None] * q * 1.4
        sd = np.cross(n, np.array((0, 0, 1.0))) * 0.0024
        ww2 = (1 - 0.8 * q)
        self.fur.data.vertices.foreach_set("co", np.concatenate([pts - sd[:, None] * ww2, pts + sd[:, None] * ww2], 1).reshape(-1, 3).astype(np.float32).ravel()), self.fur.data.update()
        # legs
        fw, sd_ = (M.to_3x3() @ V3((0, -1, 0))).normalized(), (M.to_3x3() @ V3((1, 0, 0))).normalized()
        for i, (th, sh, ft) in enumerate(self.leg):
            s = (-1, 1)[i]
            hp, an = M @ (h0 + V3((s * 0.036, 0, 0.02))), M @ V3((feet[i][0], feet[i][1], feet[i][2] + 0.055))
            d = an - hp
            L = min(d.length, 1.598)
            d = d.normalized()
            an = hp + d * L
            f = fw + sd_ * s * 0.25
            pp = f - d * f.dot(d)
            kn = hp + d * L / 2 + pp.normalized() * math.sqrt(max(1e-6, 0.64 - L * L / 4))
            th.matrix_world, sh.matrix_world = H.Arm._frame(hp, kn - hp, pp), H.Arm._frame(kn, an - kn, pp)
            ft.matrix_world = tr(an - V3((0, 0, 0.055))) @ M.to_3x3().to_4x4()
        # arms
        R3 = M.to_3x3().normalized()
        for i, arm in enumerate(self.arm):
            s = (-1, 1)[i]
            j = 36
            sh = M @ V3(c[j] + x[j] * s * 0.070)
            q = hands[i]
            if q is None:
                arm.u.matrix_world = arm.f.matrix_world = arm.h.matrix_world = FAR
            elif q == "down":
                arm.reach(sh, sh + R3 @ V3((s * 0.20, -0.02, -1.27)), R3 @ V3((s * 0.9, 0.4, 0)), R3 @ V3((-s, 0, 0)))
            elif q[0] == "up":
                sp = q[1]
                arm.reach(sh, sh + R3 @ V3((s * (0.42 + 0.25 * sp), 0.05 * s, 0.98 - 0.35 * sp)), R3 @ V3((s, 0.2, -0.6)), R3 @ V3((0, -1, 0)), R3 @ V3((s * 0.45, 0, 1)))
            else:
                arm.reach(sh, V3(q[0]), R3 @ V3((s * 0.9, 0.5, 0.1)), V3(q[2]), V3(q[1]))
        q = t[-1]
        self.head.matrix_world = M @ tr(h3) @ rot(turn, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y")
        for e in self.eyes:
            e.scale.z = max(0.02, lids)
        self.m["eyek"].inputs["Emission Strength"].default_value = 0.62 * glow

    def walk(self, M, s, **kw):
        """Long steps: s metres walked."""
        ft = []
        for i in (0, 1):
            p = (s / 2.2 + 0.5 * i) % 1.0
            if p < 0.6:
                ft.append(((-0.05, 0.05)[i], -0.66 + 1.32 * p / 0.6, 0.0))
            else:
                u = (p - 0.6) / 0.4
                e = u * u * (3 - 2 * u)
                ft.append(((-0.05, 0.05)[i], 0.66 - 1.32 * e, 0.26 * S(PI * u)))
        q = 2 * PI * s / 2.2
        kw.setdefault("hip", (0.02 * S(q), 0, -0.10 + 0.03 * C(2 * q)))
        self.pose(M, feet=ft, **kw)


class Limb(BI.LongArm):
    K = 2.15


# ---------------------------------------------------------------- a lantern
class Lantern:
    """An oil lantern. Base at the origin."""

    def __init__(self, m, sc):
        e = self.root = H.empty("lantern")
        ring = lambda z, r, n=32: [(C(a) * r, S(a) * r, z) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        D.loft("o_tank", [ring(z, r) for z, r in ((0.0, 0.066), (0.004, 0.072), (0.038, 0.072), (0.046, 0.060), (0.052, 0.036), (0.070, 0.034), (0.072, 0.030))], m["tin"], e)
        D.loft("o_top", [ring(z, r) for z, r in ((0.188, 0.030), (0.192, 0.044), (0.202, 0.044), (0.210, 0.026), (0.238, 0.026), (0.242, 0.036), (0.250, 0.030), (0.256, 0.006))], m["tin"], e)
        for s in (-1, 1):
            D.tube("o_arm", [Vector((s * 0.066, 0, 0.040)), Vector((s * 0.076, 0, 0.12)), Vector((s * 0.070, 0, 0.20)), Vector((s * 0.034, 0, 0.226))], 0.0055, m["tin"], e)
        D.tube("o_bail", [Vector((-0.074, 0, 0.170)), Vector((-0.060, 0.03, 0.29)), Vector((0, 0.045, 0.325)), Vector((0.060, 0.03, 0.29)), Vector((0.074, 0, 0.170))], 0.0022, m["tin"], e)
        g = bpy.data.materials.new("o_glassm")
        g.use_nodes = True
        nt = g.node_tree
        nt.nodes.clear()
        t, gl, mx, o = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
        t.inputs["Color"].default_value, gl.inputs["Roughness"].default_value, mx.inputs["Fac"].default_value = (1.0, 0.93, 0.80, 1), 0.05, 0.10
        nt.links.new(t.outputs[0], mx.inputs[1]), nt.links.new(gl.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs["Surface"])
        q = D.loft("o_glass", [ring(z, r) for z, r in ((0.072, 0.030), (0.090, 0.046), (0.120, 0.054), (0.150, 0.048), (0.188, 0.030))], g, e, cap=False)
        q.visible_shadow = False
        self.fl = D.loft("o_flame", [[(C(a) * r, S(a) * r * 0.5, z) for a in [2 * PI * i / 16 for i in range(16)]] for z, r in ((0.076, 0.002), (0.084, 0.010), (0.096, 0.012), (0.112, 0.007), (0.128, 0.001))], m["flame"], e)
        self.fl.visible_shadow = False
        li = bpy.data.lights.new("o_light", "POINT")
        li.shadow_soft_size, li.color = 0.035, (1.0, 0.58, 0.24)
        self.li = bpy.data.objects.new("o_light", li)
        self.li.parent, self.li.location = e, (0, 0, 0.105)
        bpy.context.scene.collection.objects.link(self.li)

    def set(self, M=None, e=0.0, t=0.0):
        self.root.matrix_world = FAR if M is None else M
        k = 1 + 0.07 * S(t * 11.3) * S(t * 4.1) + 0.04 * S(t * 19)
        self.li.data.energy, self.fl.scale = (0 if M is None else e * k), (1, 1, k)


# ---------------------------------------------------------------- the air
class Fall:
    """Needles coming down, a few at a time, in a box round the camera."""

    def __init__(self, m, n=420, seed=5):
        r = np.random.default_rng(seed)
        self.p, self.v = r.random((n, 3)), 0.32 + 0.30 * r.random(n)
        self.q = r.random((n, 3))
        self.s = E.Specks("t_fall", n, m["gold"], 0.017, seed, 0.07)

    def set(self, t, at, k=1.0):
        box = np.array((9.0, 9.0, 4.4))
        p = self.p * box
        p[:, 2] = (p[:, 2] - self.v * t) % box[2]
        p[:, 0] += 0.22 * np.sin(1.1 * t + self.q[:, 0] * 6.3)
        p[:, 1] += 0.18 * np.sin(0.9 * t + self.q[:, 1] * 6.3)
        p = p + np.array((at[0] - box[0] / 2, at[1] - box[1] / 2, 0.02))
        p[self.q[:, 2] > k] = (0, 0, -400)
        d = np.linalg.norm(p - np.array(at), axis=1)            # none right on the lens
        p[d < 0.75] = (0, 0, -400)
        self.s.set(p, t * 0.55)


class Mist:
    """Flat sheets of mist between the trunks. set(colour, strength)."""

    def __init__(self, rng, places):
        self.c = E.cards(rng, places, (1, 1, 1))
        self.em = [[n for n in o.data.materials[0].node_tree.nodes if n.type == "EMISSION"][0] for o, *_ in self.c]

    def set(self, t, cam, col, k=1.0):
        for (o, loc, sp, st, s0, x0), em in zip(self.c, self.em):
            v = Vector((cam[0], cam[1], 0)) - o.location
            o.rotation_euler.z = math.atan2(v.x, -v.y)
            loc.default_value = (x0 + sp * t, 0, 0)
            st.default_value = s0 * k * ease((v.length - 2.0) / 3.0)
            em.inputs["Color"].default_value = (*col, 1)

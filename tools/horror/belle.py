"""A grand hotel in Paris during the World's Fair of 1889: the desk with its board of keys, a corridor on the third floor, room 342 twice
(with roses, and an hour later in blue), the wall that was papered over again and again, a cab that takes the long way, and the people who
are very sorry. Rose belongs to her, blue is the lie."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import barbe as A
import bengal as B
import birch as BI
import breizh as BZ
import car as K
import detail as D
import eire as E
import hag as H
import rider as R
import station as Q
import timber as TI
import village as V

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
CX, RX, WX, VX = 40.0, 80.0, 120.0, 160.0                       # corridor, room, wall, cab; the desk is at 0
ROOT = Path(__file__).resolve().parents[2]
SERIF, HAND = str(ROOT / "assets/fonts/Lora-Bold.ttf"), str(ROOT / "assets/fonts/HomemadeApple.ttf")
KEY = Vector((0.27, 1.700, 1.788))                              # the hook of 342
CT = 1.06                                                       # top of the counter
DOORS = (-0.35, 1.55, 3.45)                                     # y of the doors 340, 342, 344
TILE = 0.62                                                     # metres of one repeat of a wallpaper
ease, fam, show, bx, lathe, flat = A.ease, A.fam, A.show, A.bx, A.lathe, A.flat


def paper(name, kind, wet=0.80, back=(0.60, 0.55, 0.46)):
    """Printed paper (uv in tiles), plain on its back."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b, N, ln = nt.nodes["Principled BSDF"], (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    tx, ge, mx = N("TexImage"), N("NewGeometry"), N("MixRGB")
    tx.image, tx.extension = bpy.data.images.load(str(ROOT / f"assets/horror/{kind}.jpg"), check_existing=True), "REPEAT"
    mx.inputs[2].default_value = (*back, 1)
    ln(ge.outputs["Backfacing"], mx.inputs[0]), ln(tx.outputs[0], mx.inputs[1]), ln(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = wet, 0.35
    return m


def sheet(name, P, UV, m, par=None):
    """A grid of points (rows) with its own places on the print."""
    n, k = len(P), len(P[0])
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for r in P for p in r], [], [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n - 1) for i in range(k - 1)])
    flatuv = [q for r in UV for q in r]
    uv = me.uv_layers.new(name="uv")
    for lp in me.loops:
        uv.data[lp.index].uv = flatuv[lp.vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = par
    bpy.context.scene.collection.objects.link(o)
    return o


def wall(name, a, b, z0, z1, m, par=None):
    """A papered wall from a to b (floor points). Its front looks to the left of a -> b."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return sheet(name, [[(*b, z0), (*a, z0)], [(*b, z1), (*a, z1)]], [[(L / TILE, z0 / TILE), (0, z0 / TILE)], [(L / TILE, z1 / TILE), (0, z1 / TILE)]], m, par)


def mats():
    m = A.mats()
    g, n, wood = Q.gloss, D.mat, E._straw
    m.update(
        recipe=paper("p_recm", "recipe", 0.9, (0.70, 0.66, 0.55)), regr=paper("p_regr", "register", 0.85), regl=paper("p_regl", "register_l", 0.85),
        roses=paper("p_roses", "wp_roses"), bluep=paper("p_blue", "wp_blue"), rosesw=paper("p_rosesw", "wp_roses", 0.42), bluew=paper("p_bluew", "wp_blue", 0.16), green=paper("p_green", "wp_green"), stripes=paper("p_stripes", "wp_stripes"), birds=paper("p_birds", "wp_birds"),
        mah=g(wood("p_mah", (0.112, 0.042, 0.027), (0.056, 0.020, 0.013), (18.0, 1.0, 18.0)), 0.16, 0.6), mahz=g(wood("p_mahz", (0.112, 0.042, 0.027), (0.056, 0.020, 0.013), (18.0, 18.0, 1.0)), 0.18, 0.55), walnut=g(wood("p_wal", (0.075, 0.042, 0.026), (0.034, 0.019, 0.012), (26.0, 1.6, 26.0)), 0.25, 0.45),
        cream=n("p_cream", (0.50, 0.440, 0.340), 0.75, (0.455, 0.395, 0.300), 8, 0.05), plum=n("p_plum", (0.115, 0.030, 0.048), 0.85, (0.082, 0.020, 0.034), 60, 0.2), tassel=n("p_tassel", (0.300, 0.030, 0.060), 0.8, (0.190, 0.016, 0.036), 160, 0.4), runr=n("p_run", (0.190, 0.028, 0.046), 1.0, (0.125, 0.017, 0.030), 120, 0.5),
        runs=n("p_runs", (0.46, 0.33, 0.13), 1.0, (0.36, 0.25, 0.09), 90, 0.4), page=n("p_page", (0.760, 0.700, 0.560), 0.85, (0.690, 0.625, 0.480), 12, 0.05), penink=g(n("p_ink", (0.012, 0.016, 0.048), 0.35), 0.35, 0.5), rule=n("p_rule", (0.44, 0.25, 0.22), 0.9), leather=g(n("p_leather", (0.115, 0.028, 0.022), 0.5, (0.075, 0.018, 0.014), 60, 0.3), 0.45, 0.4),
        tail=n("p_tail", (0.020, 0.020, 0.027), 0.8, (0.012, 0.012, 0.017), 90, 0.2), waist=n("p_waist", (0.190, 0.032, 0.052), 0.8, (0.150, 0.024, 0.040), 60, 0.2), tweed=n("p_tweed", (0.110, 0.090, 0.066), 0.95, (0.066, 0.053, 0.039), 170, 0.5), grey=n("p_grey", (0.110, 0.108, 0.115), 0.9, (0.078, 0.076, 0.083), 90, 0.3), shirtw=n("p_shirtw", (0.70, 0.68, 0.63), 0.85),
        slick=g(n("p_slick", (0.022, 0.014, 0.010), 0.28, (0.010, 0.006, 0.005), 60), 0.26, 0.7), silver=g(n("p_silver", (0.44, 0.42, 0.40), 0.5, (0.30, 0.285, 0.27), 60), 0.45, 0.5), brownh=g(n("p_brown", (0.090, 0.045, 0.022), 0.45, (0.050, 0.024, 0.012), 60), 0.42, 0.5),
        mdress=n("p_mdress", (0.235, 0.095, 0.120), 0.92, (0.175, 0.066, 0.086), 60, 0.25), shawl=n("p_shawl", (0.480, 0.400, 0.330), 0.95, (0.390, 0.320, 0.260), 90, 0.4), ddress=n("p_ddress", (0.070, 0.130, 0.118), 0.92, (0.048, 0.094, 0.086), 60, 0.25), dcoat=n("p_dcoat", (0.150, 0.120, 0.080), 0.95, (0.108, 0.086, 0.056), 90, 0.3),
        carpet=n("p_carpet", (0.330, 0.140, 0.110), 0.95, (0.100, 0.075, 0.070), 26, 0.5), bagh=g(n("p_bagh", (0.120, 0.060, 0.028), 0.5, (0.070, 0.034, 0.016), 40), 0.4, 0.5), sheetw=n("p_sheetw", (0.68, 0.65, 0.59), 0.9, (0.61, 0.58, 0.52), 6, 0.1), quiltr=n("p_quiltr", (0.440, 0.120, 0.150), 0.9, (0.360, 0.090, 0.115), 20, 0.2), quiltb=n("p_quiltb", (0.140, 0.200, 0.270), 0.9, (0.105, 0.155, 0.215), 20, 0.2),
        curtr=n("p_curtr", (0.330, 0.066, 0.090), 0.9, (0.260, 0.046, 0.066), 40, 0.2), curtb=n("p_curtb", (0.095, 0.150, 0.215), 0.9, (0.070, 0.112, 0.165), 40, 0.2), paste=g(n("p_paste", (0.24, 0.36, 0.50), 0.08), 0.05, 0.9), plastr=n("p_plastr", (0.430, 0.380, 0.310), 0.95, (0.320, 0.275, 0.220), 14, 0.4), pencil=n("p_pencil", (0.060, 0.058, 0.066), 0.6), pencill=n("p_pencill", (0.62, 0.58, 0.52), 0.8),
        iron2=n("p_tower", (0.070, 0.040, 0.026), 0.8), roof=n("p_roof", (0.020, 0.024, 0.036), 0.9), house=n("p_house", (0.085, 0.074, 0.062), 0.95, (0.060, 0.052, 0.044), 3, 0.1), hide=g(n("p_hide", (0.040, 0.050, 0.036), 0.45, (0.026, 0.034, 0.024), 40, 0.3), 0.42, 0.4), bone=n("p_bone", (0.60, 0.54, 0.42), 0.5),
        gskin=n("p_gskin", (0.600, 0.405, 0.315), 0.5, (0.520, 0.330, 0.250), 40, 0.12), oldsk=n("p_oldsk", (0.640, 0.450, 0.355), 0.55, (0.560, 0.370, 0.285), 50, 0.16), meskin=n("p_me", (0.62, 0.43, 0.34), 0.5, (0.54, 0.35, 0.27), 60, 0.2), suit=n("p_suit", (0.060, 0.056, 0.070), 0.95, (0.040, 0.037, 0.048), 170, 0.4),
    )
    m["checker"] = Q.gloss(D.mat("p_check", (0.42, 0.38, 0.32), 0.14), 0.14, 0.5)
    nt = m["checker"].node_tree
    ck, tc = nt.nodes.new("ShaderNodeTexChecker"), next((q for q in nt.nodes if q.type == "TEX_COORD"), None) or nt.nodes.new("ShaderNodeTexCoord")
    ck.inputs["Scale"].default_value, ck.inputs[1].default_value, ck.inputs[2].default_value = 2.5, (0.46, 0.42, 0.35, 1), (0.060, 0.035, 0.032, 1)
    nt.links.new(tc.outputs["Object"], ck.inputs[0]), nt.links.new(ck.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    for k, c, e in (("lamp", (1.0, 0.72, 0.40), 5.0), ("bulbs", (1.0, 0.74, 0.40), 9.0), ("dusk0", (0.055, 0.075, 0.170), 1.0), ("dusk1", (0.44, 0.200, 0.170), 1.0), ("winl", (1.0, 0.66, 0.30), 1.6), ("beacon", (1.0, 0.94, 0.80), 26.0), ("flamec", (1.0, 0.62, 0.22), 12.0)):
        m[k], m[k + "k"] = V.emit("p_" + k, c, e)
    # evening sky: plum at the roofs, ink above
    m["dusk"] = bpy.data.materials.new("p_dusk")
    m["dusk"].use_nodes = True
    nt = m["dusk"].node_tree
    b, tc, sx, rp = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, (0.360, 0.165, 0.120, 1), 1.0, (0.016, 0.024, 0.064, 1)
    e.new(0.22).color, e.new(0.55).color = (0.190, 0.092, 0.125, 1), (0.050, 0.048, 0.110, 1)
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], rp.inputs[0]), nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Base Color"].default_value, b.inputs["Emission Strength"].default_value, b.inputs["Roughness"].default_value = (0, 0, 0, 1), 1.0, 1.0
    return m


# ---------------------------------------------------------------- the people
class Gent(TI.Logger):
    """A man of 1889 in a long coat with a white collar. hair: name of the material; beard 0 = only a moustache; part: hair combed flat."""

    def __init__(self, m, name, k, coat, trous, hair, beard, seed=7, skirt=True, vest=None):
        super().__init__(m, name, k, coat, trous, "cap", coat, hair, beard, seed, 12000)
        for o in list(bpy.data.objects):
            if o.name.startswith(("l_cap", "l_visor")) and o.parent == self.head:
                bpy.data.objects.remove(o)
        for o in fam(self.root):
            if o.name.startswith(("l_collar", "l_button")):
                o.data.materials[0] = m["shirtw" if "coll" in o.name else "brass"]
        if skirt:
            TI._loft("l_skirt", TI.fine([(0.470, 0.222, 0.176, 0.004), (0.60, 0.206, 0.162, 0.004), (0.74, 0.190, 0.146, 0.004), (0.84, 0.184, 0.138, 0.003), (0.90, 0.183, 0.137, 0.001)]), m[coat], self.root, 90, 0.86, 0.030, 9, cap=False, op=5).modifiers.new("s", "SOLIDIFY").thickness = 0.006
        hc, rng = self.hc, np.random.default_rng(seed)
        c, q = Vector((0, 0.008, 0.020)) + hc, (0.0850, 0.1050, 0.1080)

        def pt(la, th, k=1.0):
            return (c.x + q[0] * k * S(la), c.y - q[1] * k * C(la) * C(th), c.z + q[2] * k * C(la) * S(th))
        line = lambda la: 0.76 + 0.10 * abs(S(la * 1.9)) ** 1.5 - 0.12 * max(0, abs(la) - 0.95)    # noqa: E731
        rows = [[pt(la, line(la) + (3.45 - line(la)) * u, 0.955 + 0.034 * min(1, u * 7) + 0.006 * noise.noise((la * 11, u * 4, seed))) for la in np.linspace(-1.40, 1.40, 70)] for u in np.linspace(0, 1, 46) ** 1.3]
        D.loft("l_scalp", rows, m[hair], self.head, cap=False, closed=False)
        n, k_ = 9500, 11
        la, a0, ln = rng.uniform(-1.38, 1.38, n), rng.uniform(0.0, 1.0, n), rng.uniform(0.7, 1.5, n)
        P = np.zeros((n, k_, 3))
        for i in range(n):
            t0 = line(la[i]) - 0.02 + 0.05 * rng.random() + 2.1 * a0[i] ** 1.9
            f = 0.985 + 0.020 * rng.random()
            for j in range(k_):
                u = j / (k_ - 1)
                P[i, j] = pt(la[i] * (1 + 0.05 * u), min(3.75, t0 + ln[i] * u), f + 0.048 * S(PI * min(1, u * 0.9 + 0.05)) * (1 - 0.6 * a0[i]) * C(la[i] * 0.8) + 0.003 * S(la[i] * 40 + 3 * u))
        E.ribbons("l_hairt", P, 0.00125 * (1 - 0.6 * np.linspace(0, 1, k_)), m[hair], self.head)


    def tail(self):
        """The tail of the coat gives way to the legs: call after pose() or walk(). Every point of it is pushed out along its own ray until it lies in front of thigh, knee and boot,
        and what hangs below a raised knee hangs from the knee."""
        o = getattr(self, "_tail", None)
        if o is None:
            o = self._tail = [q for q in fam(self.root) if q.name.startswith("l_skirt")][0]
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            self._base = v.reshape(-1, 91, 3).astype(float)     # rings from the hem up, 91 points each, open in front
        b = self._base
        inv = self.root.matrix_world.inverted()
        cx = np.array((0.0, 0.0))
        d = b[:, :, :2] - cx
        r0 = np.linalg.norm(d, axis=2)
        d = d / r0[:, :, None]
        out = r0.copy()
        z = b[:, :, 2]
        for th, sh, ft in self.leg:
            h, k, a = (np.array(inv @ q.matrix_world.translation) for q in (th, sh, ft))
            for p, q, ra, rb in ((h, k, 0.092, 0.082), (k, a, 0.084, 0.088)):
                for u in np.linspace(0, 1, 26):                 # balls along the leg
                    c, R = p + (q - p) * u, ra + (rb - ra) * u + 0.012
                    w = R * R - (z - c[2]) ** 2
                    m_ = d[:, :, 0] * c[0] + d[:, :, 1] * c[1]
                    D_ = m_ * m_ - (c[0] ** 2 + c[1] ** 2) + w
                    out = np.maximum(out, np.where((w > 0) & (D_ > 0), m_ + np.sqrt(np.maximum(D_, 0)), 0))
        push = out - r0
        for i in range(len(push) - 2, -1, -1):                  # downwards: it hangs from what sticks out above it
            push[i] = np.maximum(push[i], push[i + 1] - 0.10 * abs(z[i + 1, 0] - z[i, 0]))
        top = push
        for _ in range(3):                                      # cloth has no corners
            q = np.pad(top, ((1, 1), (3, 3)), "edge")
            wide = sum(w * q[1:-1, 3 + s_:q.shape[1] - 3 + s_] for s_, w in ((-3, 0.08), (-2, 0.14), (-1, 0.18), (0, 0.20), (1, 0.18), (2, 0.14), (3, 0.08)))
            top = np.maximum(push, 0.5 * wide + 0.25 * (q[:-2, 3:-3] + q[2:, 3:-3]))
        fix = np.clip((0.90 - z) / 0.12, 0, 1)                  # sewn to the coat at the waist
        r = r0 + np.maximum(push * (fix > 0.05), top * fix)
        v = b.copy()
        v[:, :, :2] = cx + d * r[:, :, None]
        o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        o.data.update()


def groomed(g, m, hair, seed=3):
    """A gentleman from the barber: short sides, fine brows, a thin moustache with waxed tips that leaves the smile free."""
    import bmesh
    hd, hc = g.head, g.hc
    bpy.data.objects.remove([q for q in hd.children if q.name.startswith("l_beard")][0])
    for o in [q for q in hd.children if q.name.startswith("l_hairt")]:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        gone = [f for f in bm.faces for v in [f.calc_center_median() - hc] if v.z < (0.012 if v.y < 0.02 else -0.045)]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    face = [o for o in hd.children if o.name.startswith("h_face")][0]
    bpy.context.view_layer.update()
    r, P = np.random.default_rng(seed), []

    def root(x, z):
        hit, p, n, _ = face.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
        return np.array(face.matrix_local @ p)
    for sx in (-1, 1):
        for _ in range(210):
            x = r.uniform(0.17, 0.60)
            z = 0.290 - 0.34 * (x - 0.40) ** 2 + r.normal() * 0.010
            p, d = root(sx * x, z) + np.array((0, -0.0012, 0)), np.array((sx * 1.0, -0.15, 0.30 - 1.1 * (x - 0.30))) + r.normal(size=3) * 0.12
            u = np.linspace(0, 1, 5)[:, None]
            P.append(p + d / np.linalg.norm(d) * 0.0085 * u + np.array((0, 0.0020, 0)) * u ** 2)
        for q in range(420):                                    # the moustache
            u = r.random() ** 0.9
            x = 0.03 + 0.36 * u
            z = -0.345 - 0.030 * u + 0.090 * max(0, u - 0.72) / 0.28
            p = root(sx * min(x, 0.34), min(z, -0.330)) + np.array((sx * 0.085 * max(0, x - 0.34), -0.0018 - 0.004 * u, (z - min(z, -0.330)) * 0.10 + r.normal() * 0.0016 * (1 - 0.7 * u)))
            d = np.array((sx * 1.0, -0.12, -0.10 + 0.95 * max(0, u - 0.45)))
            v = np.linspace(0, 1, 5)[:, None]
            P.append(p + d / np.linalg.norm(d) * 0.012 * v + np.array((0, 0.0, 0.0010)) * v ** 2)
    E.ribbons("l_groom", np.array(P), 0.0013 * (1 - 0.6 * np.linspace(0, 1, 5)), m[hair], hd)
    return g


def bowtie(m, g, col="tail"):
    o = [D.loft("p_bow", [[(s * x, -0.004 - 0.010 * C(a), w * S(a)) for a in [2 * PI * i / 16 for i in range(16)]] for x, w in ((0.004, 0.007), (0.018, 0.015), (0.040, 0.019), (0.044, 0.002))], m[col], g.root) for s in (-1, 1)]
    return o


def people(m):
    """The clerk, the doctor, two men with rolls of paper."""
    base = dict(m, skinm=m["gskin"])
    ck = groomed(Gent(base, "ck", 1.10, "tail", "trous", "slick", 0.0, 5), m, "slick")
    dr = Gent(base, "dr", 1.12, "tweed", "trous", "silver", 0.80, 9)
    # his glasses: two rings and a bridge
    hc = dr.hc
    for s in (-1, 1):
        D.tube("p_glass", [Vector((hc.x + s * 0.034 + C(a) * 0.022, hc.y - 0.112, hc.z + 0.006 + S(a) * 0.022)) for a in [2 * PI * i / 20 for i in range(21)]], 0.0016, m["brass"], dr.head)
    D.tube("p_glass", [Vector((hc.x - 0.012, hc.y - 0.114, hc.z + 0.010)), Vector((hc.x, hc.y - 0.118, hc.z + 0.015)), Vector((hc.x + 0.012, hc.y - 0.114, hc.z + 0.010))], 0.0016, m["brass"], dr.head)
    w1 = TI.Logger(dict(base, wool1=m["grey"]), "w1", 1.06, "wool1", "pants", "cap", "grey", "brownh", 0.0, 51, 5000)
    w2 = TI.Logger(dict(base, wool1=m["tweed"]), "w2", 1.02, "wool1", "pants", "cap", "tweed", "slick", 0.3, 52, 5000)
    return ck, dr, w1, w2


def women(m):
    """My mother in her chair; and the two who come after us."""
    q = dict(m, old=m["oldsk"])
    mo = R.Girl(dict(q, dress=m["mdress"], knit=m["shawl"], hair=m["silver"]), "mo", True, True, dict(bun=5200), 61)
    mo.wear("bun", True)
    da = R.Girl(dict(q, dress=m["ddress"], knit=m["dcoat"], hair=m["brownh"]), "da", False, False, dict(bun=5200), 62)
    da.wear("bun", True)
    gm = R.Girl(dict(q, dress=m["mdress"], knit=m["shawl"], hair=m["silver"]), "gm", False, True, dict(bun=5200), 63)
    gm.wear("bun", True)
    return mo, da, gm


# ---------------------------------------------------------------- things
def key_obs(m, name="p_key", tag="342"):
    """Hangs from the origin: ring, shank, bit, a brass tag and a tassel."""
    r = H.empty(name)
    D.tube(name + "r", [Vector((C(a) * 0.014, 0, -0.014 + S(a) * 0.014)) for a in [2 * PI * i / 20 for i in range(21)]], 0.0026, m["brass"], r)
    lathe(name + "s", [(0.0040, -0.028), (0.0060, -0.031), (0.0040, -0.035), (0.0038, -0.082), (0.0046, -0.084), (0.0030, -0.088)], m["brass"], r, n=16)
    bx(name + "b", (0.0085, 0, -0.077), (0.013, 0.0032, 0.013), m["brass"], r, 0.0006), bx(name + "b", (0.0065, 0, -0.064), (0.008, 0.0032, 0.005), m["brass"], r, 0.0006)
    D.tube(name + "c", [Vector((0.0, -0.002, -0.004)), Vector((-0.012, -0.006, -0.020)), Vector((-0.017, -0.006, -0.050))], 0.0016, m["tassel"], r)
    lathe(name + "t", [(0.002, -0.048), (0.008, -0.053), (0.008, -0.060), (0.0055, -0.064), (0.0095, -0.074), (0.0125, -0.104), (0.0115, -0.110), (0.001, -0.109)], m["tassel"], r, (-0.017, -0.006, 0), 20)
    return r


class Desk:
    """A counter of dark red wood, the register, a bell, an ink pot; behind it the board with every key of the house."""

    BOOK = Vector((-0.03, 0.130, CT))

    def __init__(self, m, rng, sc):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("desk")
        Q.plane("p_floor", -3.2, 3.2, -4.6, 1.8, 0, m["checker"], par=r), Q.plane("p_ceil", -3.2, 3.2, -4.6, 1.8, 3.1, m["cream"], par=r, up=-1)
        wall("p_back", (3.2, 1.80), (-3.2, 1.80), 0, 3.1, m["cream"], r)
        for s in (-1, 1):
            bx("p_side", (s * 3.22, -1.4, 1.55), (0.06, 6.4, 3.1), m["cream"], r, 0)
        # counter
        bx("p_ct", (0, 0.275, CT - 0.022), (3.9, 0.66, 0.044), m["mah"], r, 0.012), bx("p_ctb", (0, 0.30, (CT - 0.044) / 2), (3.7, 0.50, CT - 0.044), m["mahz"], r, 0.004), bx("p_plinth", (0, 0.29, 0.06), (3.8, 0.56, 0.12), m["mah"], r, 0.012)
        for i in range(7):
            x = -1.59 + 0.53 * i
            bx("p_pan", (x, 0.045, 0.56), (0.42, 0.024, 0.74), m["mahz"], r, 0.012), bx("p_pan", (x, 0.036, 0.56), (0.32, 0.024, 0.64), m["mahz"], r, 0.012)
        D.tube("p_rail", [Vector((-1.9, 0.0, 0.18)), Vector((1.9, 0.0, 0.18))], 0.018, m["brass"], r)
        # the board
        W_, H_ = 0.27, 0.25
        y1 = 1.79
        bx("p_board", (0, y1 - 0.01, 1.71), (7 * W_ + 0.10, 0.02, 5 * H_ + 0.12), m["mah"], r, 0.002)
        for j in range(6):
            bx("p_shelf", (0, y1 - 0.075, 1.085 + H_ * j), (7 * W_ + 0.06, 0.13, 0.014), m["mah"], r, 0.002)
        for i in range(8):
            bx("p_post", (-3.5 * W_ + W_ * i, y1 - 0.075, 1.71), (0.0136, 0.126, 5 * H_ + 0.010), m["mahz"], r, 0.002)
        for z, h in ((1.71 + 2.5 * H_ + 0.10, 0.16), (1.02, 0.08)):
            bx("p_cor", (0, y1 - 0.085, z), (7 * W_ + 0.20, 0.17, h), m["mah"], r, 0.020)
        proto = key_obs(m, "p_keyp")
        parts = [o for o in fam(proto) if o.type != "EMPTY"]
        for j in range(5):
            for i in range(7):
                x, z = -3 * W_ + W_ * i, 1.085 + H_ * j + 0.205
                no = f"{j + 1}{38 + i}"
                bx("p_plate", (x, y1 - 0.142, 1.085 + H_ * j + 0.0), (0.075, 0.004, 0.026), m["brass"], r, 0.002)
                K.text("p_no", no, 0.022, m["penink"], (x, y1 - 0.1448, 1.085 + H_ * j - 0.001), (PI / 2, 0, 0), r, 0.0002, SERIF)
                D.tube("p_hook", D.bez([Vector((x, y1 - 0.022, z)), Vector((x, y1 - 0.060, z - 0.012)), Vector((x, y1 - 0.082, z - 0.010)), Vector((x, y1 - 0.082, z + 0.008))], 10), 0.0026, m["brass"], r)
                if (j, i) != (2, 4) and rng.random() < 0.80:
                    a = rng.uniform(-0.05, 0.05)
                    for o in parts:
                        c = o.copy()
                        c.parent = r
                        c.matrix_world = tr((x, y1 - 0.074, z - 0.002)) @ rot(a, 4, "Y") @ rot(rng.uniform(-0.5, 0.5), 4, "Z") @ o.matrix_world
                        bpy.context.scene.collection.objects.link(c)
                if rng.random() < 0.35:
                    bx("p_letter", (x + rng.uniform(-0.05, 0.05), y1 - 0.055, 1.085 + H_ * j + 0.050), (0.012, 0.090, 0.085), m["page"], r, 0.001).rotation_euler.y = rng.uniform(-0.5, 0.5)
        for o in fam(proto):
            bpy.data.objects.remove(o)
        # columns and curtains left and right of it
        for s in (-1, 1):
            lathe("p_col", [(0.19, 0), (0.19, 0.12), (0.155, 0.16), (0.145, 0.24), (0.135, 2.60), (0.155, 2.66), (0.20, 2.74), (0.20, 2.86)], m["mahz"], r, (s * 1.36, 1.60, 0), 40)
            for z in (0.20, 2.63):
                lathe("p_colr", [(0.150, -0.02), (0.166, 0), (0.150, 0.02)], m["brass"], r, (s * 1.36, 1.60, z), 40, False)
            # lamps on brass posts at both ends of the counter
            lathe("p_lst", [(0.085, 0), (0.085, 0.012), (0.030, 0.030), (0.013, 0.060), (0.011, 0.40), (0.020, 0.42), (0.034, 0.44), (0.030, 0.452)], m["brass"], r, (s * 1.02, 0.34, CT), 32)
            o = lathe("p_globe", [(0.034, 0.0), (0.075, 0.030), (0.092, 0.075), (0.080, 0.125), (0.045, 0.155), (0.034, 0.165)], m["lamp"], r, (s * 1.02, 0.34, CT + 0.452), 36)
            o.visible_shadow = False
        # register, open, turned to us
        bk = self.book = H.empty("p_book", r, self.BOOK)
        bx("p_cover", (0, 0, 0.006), (0.62, 0.42, 0.012), m["leather"], bk, 0.004)
        for s in (-1, 1):
            P, UV = [], []
            for j in range(2):
                P.append([(s * 0.300 * u, (-0.195, 0.195)[j], 0.012 + 0.030 * (S(PI * min(1, u * 1.15) ** 0.55) ** 0.8 if u < 0.87 else 0) + 0.004) for u in np.linspace(0, 1, 24)])
                UV.append([(u, j) for u in np.linspace(0, 1, 24)])
            sheet("p_pages", P if s > 0 else [q[::-1] for q in P], UV, m["regl" if s < 0 else "page"], bk)
        # the page as a sheet of its own, for tearing
        self.page = sheet("p_page", [[(0, 0, 0)] * 14 for _ in range(18)], [[(i / 13, j / 17) for i in range(14)] for j in range(18)], m["regr"], None)
        self.stub = sheet("p_stub", [[(0.006 + 0.010 * u + (0.006 * noise.noise((j * 0.9, 3, 1)) if u else 0), -0.195 + 0.39 * j / 40, 0.030 + 0.016 * u) for u in (0, 1)] for j in range(41)], [[(u, j / 40) for u in (0, 1)] for j in range(41)], m["page"], bk)
        # bell, ink, pen
        lathe("p_bellb", [(0.050, 0), (0.050, 0.008), (0.040, 0.014)], m["walnut"], r, (0.47, 0.10, CT), 32), lathe("p_bell", [(0.044, 0.014), (0.043, 0.026), (0.034, 0.044), (0.016, 0.054), (0.004, 0.056), (0.004, 0.066), (0.008, 0.068), (0.007, 0.074), (0.001, 0.075)], m["brass"], r, (0.47, 0.10, CT), 40)
        lathe("p_inkp", [(0.030, 0), (0.033, 0.010), (0.030, 0.036), (0.014, 0.044), (0.016, 0.052), (0.010, 0.052), (0.010, 0.040)], m["penink"], r, (-0.46, 0.24, CT), 28)
        self.pen = H.empty("p_pen")
        lathe("p_penh", [(0.0008, 0), (0.0022, 0.012), (0.0036, 0.026), (0.0042, 0.060), (0.0036, 0.150), (0.0015, 0.165)], m["walnut"], self.pen, n=14), lathe("p_penn", [(0.0006, -0.002), (0.0024, 0.012), (0.0034, 0.024)], m["brass"], self.pen, n=14)
        self.key = key_obs(m, "p_k342")
        bx("p_k342p", (0.004, -0.014, -0.050), (0.040, 0.0022, 0.026), m["brass"], self.key, 0.003)
        K.text("p_k342n", "342", 0.017, m["penink"], (0.004, -0.0153, -0.0505), (PI / 2, 0, 0), self.key, 0.0002, SERIF)
        D.tube("p_k342c", [Vector((0.002, -0.002, -0.004)), Vector((0.004, -0.012, -0.022)), Vector((0.004, -0.014, -0.038))], 0.0011, m["brass"], self.key)
        # behind us: the door to the street
        bx("p_front", (0, -4.62, 2.75), (6.4, 0.10, 0.70), m["cream"], r, 0)
        for s in (-1, 1):
            bx("p_front", (s * 2.1, -4.62, 1.2), (2.2, 0.10, 2.4), m["cream"], r, 0), bx("p_fcase", (s * 1.00, -4.57, 1.2), (0.12, 0.12, 2.4), m["mahz"], r, 0.01), bx("p_fmid", (s * 0.05, -4.57, 1.2), (0.08, 0.06, 2.4), m["mahz"], r, 0.006)
            for z, h in ((0.30, 0.60), (1.25, 0.05), (2.36, 0.10)):
                bx("p_leafd", (s * 0.51, -4.57, z), (0.86, 0.05, h), m["mahz"], r, 0.006)
            Q.plane("p_pane", s * 0.51 - 0.43, s * 0.51 + 0.43, 0.6, 2.32, 0, m["winl"], par=r).matrix_local = tr((0, -4.60, 0)) @ rot(-PI / 2, 4, "X")
        self.lights = [BZ.lamp(f"dk{k}", "POINT", (1.0, 0.72, 0.42), 0.0, 0.09) for k in range(3)]
        self.lights[0].location, self.lights[1].location, self.lights[2].location = (-1.02, 0.34, CT + 0.55), (1.02, 0.34, CT + 0.55), (0, -1.9, 2.25)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY") and o not in fam(self.key) and o not in fam(self.pen) and o not in (self.page, self.stub)]
        self.keyo, self.peno = ([o for o in fam(q) if o.type != "EMPTY"] for q in (self.key, self.pen))

    def tear(self, u):
        """The page lets go of the book from the top. u: 0 flat, 1 free in his hand (up and turned towards him)."""
        B_ = tr(self.BOOK)
        n, k = 18, 14
        for j in range(n):
            v = j / (n - 1)
            f = max(0.0, min(1.0, u * 1.7 - 0.7 * (1 - v)))
            f = f * f * (3 - 2 * f)
            for i in range(k):
                x = 0.012 + 0.288 * i / (k - 1)
                y = -0.195 + 0.39 * v
                a = 1.15 * f
                p = Vector((0.012 + (x - 0.012) * C(a * 0.35) + 0.06 * f, y + 0.10 * f + 0.05 * f * v, 0.030 + 0.20 * f + (x - 0.012) * S(a) * 0.55 + 0.05 * f * v + 0.012 * S(3 * v + 5 * x) * f))
                if f <= 0:
                    p.z = 0.0215 + 0.030 * (S(PI * min(1, x / 0.300 * 1.15) ** 0.55) ** 0.8 if x < 0.26 else 0)
                self.page.data.vertices[j * k + i].co = B_ @ p
        self.page.data.update()
        self.page.matrix_world = Matrix()

    def set(self, on=True, k=1.0, key="hook", pen=None, page=None):
        """key: "hook", None or a matrix. pen: a matrix or None (it lies in front of the ink). page: None whole, else how far it is torn out."""
        show(self.obs, on), show(self.keyo, on and key is not None), show(self.peno, on)
        show([self.page], on), show([self.stub], on and page is not None)
        for q, e in zip(self.lights, (26, 26, 34)):
            q.data.energy = e * k if on else 0.0
        if not on:
            return
        self.tear(page or 0.0)
        if key is not None:
            self.key.matrix_world = tr(KEY + Vector((0, 0.016, 0))) if isinstance(key, str) else key
        self.pen.matrix_world = pen if pen is not None else tr((-0.42, 0.115, CT + 0.004)) @ rot(-0.3, 4, "Z") @ rot(PI / 2, 4, "Y")


class Corridor:
    """Third floor: cream and gold stripes, three doors on the left, a red runner, gas lamps between the doors."""

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("corr")
        X0, X1, Y0, Y1, HT = CX - 0.80, CX + 0.80, -3.0, 6.2, 2.75
        Q.plane("p_cf", X0, X1, Y0, Y1, 0, m["walnut"], par=r), Q.plane("p_cc", X0, X1, Y0, Y1, HT, m["cream"], par=r, up=-1)
        bx("p_runner", (CX, (Y0 + Y1) / 2, 0.005), (0.94, Y1 - Y0 - 0.1, 0.010), m["runr"], r, 0.003)
        for s in (-1, 1):
            bx("p_runs", (CX + s * 0.41, (Y0 + Y1) / 2, 0.0053), (0.030, Y1 - Y0 - 0.1, 0.0112), m["runs"], r, 0.002)
        wall("p_cw", (X0, Y1), (X0, Y0), 0.9, HT, m["stripes"], r), wall("p_cw", (X1, Y0), (X1, Y1), 0.9, HT, m["stripes"], r), wall("p_cw", (X1, Y1), (X0, Y1), 0.9, HT, m["stripes"], r), wall("p_cw", (X0, Y0), (X1, Y0), 0.9, HT, m["stripes"], r)
        for x in (X0, X1):
            s = 1 if x == X0 else -1
            bx("p_wains", (x + s * 0.008, (Y0 + Y1) / 2, 0.45), (0.016, Y1 - Y0, 0.90), m["mahz"], r, 0.0), bx("p_wainr", (x + s * 0.018, (Y0 + Y1) / 2, 0.91), (0.036, Y1 - Y0, 0.040), m["mah"], r, 0.008), bx("p_skirt", (x + s * 0.014, (Y0 + Y1) / 2, 0.07), (0.028, Y1 - Y0, 0.14), m["mah"], r, 0.008), bx("p_cornice", (x + s * 0.04, (Y0 + Y1) / 2, HT - 0.05), (0.08, Y1 - Y0, 0.10), m["cream"], r, 0.03)
        bx("p_wains", (CX, Y1 - 0.008, 0.45), (1.6, 0.016, 0.90), m["mahz"], r, 0.0), bx("p_wainr", (CX, Y1 - 0.018, 0.91), (1.6, 0.036, 0.040), m["mah"], r, 0.008)
        bx("p_pic", (CX, Y1 - 0.02, 1.62), (0.62, 0.04, 0.78), m["brass"], r, 0.012), bx("p_pic", (CX, Y1 - 0.043, 1.62), (0.50, 0.01, 0.66), m["plum"], r, 0.002)
        bx("p_wains", (CX, Y0 + 0.008, 0.45), (1.6, 0.016, 0.90), m["mahz"], r, 0.0), bx("p_wainr", (CX, Y0 + 0.018, 0.91), (1.6, 0.036, 0.040), m["mah"], r, 0.008), bx("p_skirt", (CX, Y0 + 0.014, 0.07), (1.6, 0.028, 0.14), m["mah"], r, 0.008)
        self.leaf = {}
        for y, no in zip(DOORS, ("340", "342", "344")):
            for d in (-0.50, 0.50):
                bx("p_dc", (X0 + 0.030, y + d, 1.10), (0.060, 0.11, 2.20), m["mahz"], r, 0.010)
            bx("p_dc", (X0 + 0.034, y, 2.255), (0.068, 1.16, 0.12), m["mah"], r, 0.012), bx("p_dl", (X0 + 0.022, y, 1.09), (0.024, 0.90, 2.18), m["mahz"], r, 0.002)
            for z, h in ((0.50, 0.70), (1.36, 0.80)):
                for q in (-0.205, 0.205):
                    bx("p_dp", (X0 + 0.036, y + q, z), (0.018, 0.30, h), m["mahz"], r, 0.010), bx("p_dp", (X0 + 0.042, y + q, z), (0.018, 0.21, h - 0.10), m["mahz"], r, 0.010)
            bx("p_dn", (X0 + 0.040, y, 1.945), (0.012, 0.150, 0.070), m["brass"], r, 0.004)
            K.text("p_dnt", no, 0.052, m["penink"], (X0 + 0.0465, y, 1.944), (PI / 2, 0, PI / 2), r, 0.0004, SERIF)
            bx("p_lockp", (X0 + 0.037, y + 0.385, 1.02), (0.008, 0.050, 0.190), m["brass"], r, 0.003)
            lathe("p_knob", [(0.010, 0.0), (0.010, 0.030), (0.027, 0.036), (0.031, 0.050), (0.024, 0.063), (0.001, 0.068)], m["brass"], r, n=28).matrix_local = tr((X0 + 0.038, y + 0.385, 1.050)) @ rot(PI / 2, 4, "Y")
            bx("p_keyh", (X0 + 0.0415, y + 0.385, 0.965), (0.002, 0.007, 0.022), m["penink"], r, 0.0)
        self.li = []
        for y in (-1.30, 0.60, 2.50, 4.40):
            for s, x in ((1, X0), (-1, X1)):
                if s > 0 or y in (0.60, 4.40):
                    D.tube("p_arm", D.bez([Vector((x + s * 0.01, y, 1.62)), Vector((x + s * 0.13, y, 1.55)), Vector((x + s * 0.16, y, 1.66)), Vector((x + s * 0.15, y, 1.73))], 18), 0.008, m["brass"], r)
                    lathe("p_rose", [(0.045, 0.0), (0.045, 0.012), (0.020, 0.022), (0.001, 0.024)], m["brass"], r, n=28).matrix_local = tr((x, y, 1.62)) @ rot(s * PI / 2, 4, "Y")
                    lathe("p_cup", [(0.012, 0.0), (0.038, 0.010), (0.042, 0.018), (0.030, 0.020)], m["brass"], r, (x + s * 0.15, y, 1.725), 28)
                    lathe("p_tulip", [(0.030, 0.0), (0.050, 0.020), (0.058, 0.060), (0.050, 0.095), (0.066, 0.130)], m["lamp"], r, (x + s * 0.15, y, 1.742), 32, False).visible_shadow = False
        for k, y in enumerate((-1.30, 0.60, 2.50, 4.40)):
            q = BZ.lamp(f"cl{k}", "POINT", (1.0, 0.70, 0.40), 0.0, 0.10)
            q.location = (CX - 0.50, y, 1.98)
            self.li.append(q)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, on=True, k=1.0):
        show(self.obs, on)
        for q in self.li:
            q.data.energy = 26.0 * k if on else 0.0


def tower(m, par=None, scale=1.0, at=(0, 0, 0), rng=None):
    """The iron tower, new that year, with gas lamps along its edges and a beam at the top. 300 units high."""
    r = H.empty("p_tw", par, at)
    r.scale = (scale,) * 3
    prof = [(0, 62.0, 13.0), (57, 33.0, 8.5), (115, 18.5, 5.5), (190, 8.8, 4.0), (276, 3.6, 3.2)]
    zs, hw, th = zip(*prof)
    w, t = (lambda z: float(np.interp(z, zs, hw)) - (1.6 * S(PI * min(1, z / 57)) if z < 57 else 0)), (lambda z: float(np.interp(z, zs, th)))
    lines, dots = [], []
    Z = list(np.linspace(0, 276, 38))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                lines.append([Vector((sx * (w(z) - ox * 2 * t(z) * 0.5), sy * (w(z) - oy * 2 * t(z) * 0.5), z)) for z in Z])
            for a, b in zip(Z, Z[1:]):
                for f in (0, 1):
                    p = lambda q, z, f=f: Vector((sx * (w(z) - (q if f == 0 else 0) * t(z)), sy * (w(z) - (0 if f == 0 else q) * t(z)), z))    # noqa: E731
                    lines += [[p(0, a), p(1, b)], [p(1, a), p(0, b)], [p(0, b), p(1, b)]]
            dots += [(sx * (w(z) + 0.5), sy * (w(z) + 0.5), z) for z in np.linspace(4, 270, 46)]
    for sx, sy in ((0, -1), (0, 1), (1, 0), (-1, 0)):           # the great arches between the feet
        pts = [Vector(((x if sy else sx * (w(z) - 0.5)), (x if sx else sy * (w(z) - 0.5)), z)) for a in np.linspace(0.05, PI - 0.05, 26) for x, z in [(C(a) * 38, 8 + S(a) * 34)]]
        lines += [pts, [p + Vector((0, 0, 4)) for p in pts]]
        dots += [tuple(p + Vector((0, 0, -1))) for p in pts[::2]]
    E.tubes("p_twl", lines, 0.62, m["iron2"], r, 5)
    for z, h, q in ((57, 6, 37), (115, 5, 21), (276, 6, 7)):
        bx("p_twp", (0, 0, z), (2 * q, 2 * q, h), m["iron2"], r, 0)
        dots += [(s * q, -q - 0.6, z + 1) for s in np.linspace(-1, 1, 15)] + [(sx * (q + 0.6), s * q, z + 1) for sx in (-1, 1) for s in np.linspace(-1, 1, 9)]
    lathe("p_twt", [(4.5, 279), (5.0, 288), (2.0, 293), (0.8, 296), (0.5, 312)], m["iron2"], r, n=16)
    me = D.rock_mesh(random.Random(2), m["bulbs"], 1.0)
    o = D.merged("p_twd", me, [(x, y, z, 1.15, 0, 0) for x, y, z in dots])
    o.parent = r
    o.visible_shadow = False
    b = lathe("p_beac", [(0.5, 283), (2.6, 285), (2.6, 288), (0.5, 290)], m["beacon"], r, n=16)
    return r


class Outside:
    """What stands behind a window: the evening, roofs with a few lit windows, the tower."""

    def __init__(self, m, rng, at, name, tw=0.040):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty(name, None, at)
        V.grid("p_sky", 2, 2, lambda u, v: ((u - 0.5) * 90, 44.0 + 0 * u, -9 + 40 * v), m["dusk"]).parent = r
        for row, (y, z0) in enumerate(((13.0, -4.6), (19.0, -4.0), (27.0, -3.4))):
            x = -24.0
            while x < 24:
                w_ = rng.uniform(2.6, 4.4)
                h = z0 + rng.uniform(3.0, 3.9) + 0.35 * row
                bx("p_hs", (x + w_ / 2, y, (h - 8) / 2), (w_ - 0.02, 3.0, h + 8), m["house"], r, 0)
                R_ = [[(x + a, y + b, z) for a, b in ((0.02, -1.5), (w_ - 0.02, -1.5), (w_ - 0.02, 1.5), (0.02, 1.5))] if q == 0 else [(x + a, y + b, z) for a, b in ((0.35, -0.9), (w_ - 0.35, -0.9), (w_ - 0.35, 0.9), (0.35, 0.9))] for q, z in ((0, h), (1, h + 1.0))]
                D.loft("p_rf", R_, m["roof"], r, shade=False) if False else D.loft("p_rf", R_, m["roof"], r)
                for i in range(int(w_ / 0.75)):
                    for z in (h - 0.75, h - 1.75, h - 2.75):
                        if rng.random() < 0.55:
                            bx("p_wl", (x + 0.45 + 0.75 * i, y - 1.51, z), (0.26, 0.02, 0.52), m["winl"], r, 0)
                for _ in range(rng.randint(1, 3)):
                    bx("p_ch", (x + rng.uniform(0.5, w_ - 0.5), y, h + 1.2), (0.40, 0.30, 0.9), m["house"], r, 0)
                x += w_
        self.tw = tower(m, r, tw, (0.0, 36.0, -5.0))
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, on=True, x=0.0, k=0.040, z=-5.0):
        show(self.obs, on)
        self.tw.location, self.tw.scale = (x, 36.0, z), (k, k, k)


def curtain(name, x0, x1, y, z0, z1, m, par, tie=None, side=1):
    """Heavy cloth in folds, held to one side at the height tie."""
    def f(u, v):
        z = z0 + (z1 - z0) * v
        g = np.exp(-((z - (tie or 0)) / 0.42) ** 2)
        a = g * 0.62 + np.where(z < tie, 0.30, 0.0) * (1 - g) if tie else 0 * z
        w_ = (x1 - x0) * (1 - a)
        x = x0 + w_ * u if side < 0 else x1 - w_ * (1 - u)
        return (x, y + 0.035 * np.sin(u * 2 * PI * 6.5 + 0.4 * np.sin(z * 2)) * (1 - 0.35 * a), z)
    o = V.grid(name, 110, 30, f, m)
    o.parent = par
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.006
    return o


class Room:
    """342. set("rose") as she saw it, set("blue") as they show it."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("room342")
        X0, X1, Y1, HT = RX - 1.75, RX + 1.75, 4.3, 2.85
        self.X0, self.X1, self.Y1 = X0, X1, Y1
        wx, ww, wh = RX + 0.42, 1.20, 2.30                      # the window
        self.wx = wx
        Q.plane("p_rf", X0, X1, 0, Y1, 0, m["walnut"], par=r), Q.plane("p_rc", X0, X1, 0, Y1, HT, m["cream"], par=r, up=-1), bx("p_bk", (RX, -0.05, HT / 2), (3.5, 0.1, HT), m["cream"], r, 0)
        for x, s in ((X0, 1), (X1, -1)):
            bx("p_sk", (x + s * 0.014, Y1 / 2, 0.08), (0.028, Y1, 0.16), m["cream"], r, 0.008), bx("p_co", (x + s * 0.05, Y1 / 2, HT - 0.06), (0.10, Y1, 0.12), m["cream"], r, 0.03)
        bx("p_co", (RX, Y1 - 0.05, HT - 0.06), (3.5, 0.10, 0.12), m["cream"], r, 0.03)
        for a, b in ((X0, wx - ww / 2 - 0.09), (wx + ww / 2 + 0.09, X1)):
            bx("p_sk", ((a + b) / 2, Y1 - 0.014, 0.08), (b - a, 0.028, 0.16), m["cream"], r, 0.008)
        for s in (-1, 1):
            bx("p_wf", (wx + s * (ww / 2 + 0.045), Y1 - 0.02, wh / 2), (0.09, 0.14, wh), m["cream"], r, 0.012), bx("p_wf", (wx + s * (ww / 2 - 0.03), Y1 + 0.02, wh / 2), (0.06, 0.05, wh), m["cream"], r, 0.008), bx("p_wf", (wx + s * 0.032, Y1 + 0.02, wh / 2), (0.064, 0.05, wh), m["cream"], r, 0.008)
            for z, h in ((0.22, 0.44), (1.02, 0.030), (1.62, 0.030), (wh - 0.04, 0.08)):
                bx("p_wf", (wx + s * ww / 4, Y1 + 0.02, z), (ww / 2, 0.044, h), m["cream"], r, 0.005)
        bx("p_wf", (wx, Y1 - 0.02, wh + 0.05), (ww + 0.18, 0.15, 0.10), m["cream"], r, 0.015)
        D.tube("p_rod", [Vector((wx - 0.98, Y1 - 0.13, 2.50)), Vector((wx + 0.98, Y1 - 0.13, 2.50))], 0.016, m["brass"], r)
        for k in range(13):                                     # the little balcony
            D.tube("p_bal", [Vector((wx - 0.75 + 0.125 * k, Y1 + 0.42, 0.0)), Vector((wx - 0.75 + 0.125 * k, Y1 + 0.42, 0.86))], 0.009, m["iron"], r)
        D.tube("p_bal", [Vector((wx - 0.80, Y1 + 0.42, 0.88)), Vector((wx + 0.80, Y1 + 0.42, 0.88))], 0.016, m["iron"], r)
        # a gas arm on the left wall, above the bed
        self.common = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        self.mode = {}
        for mode, wp, cu, q in (("rose", "roses", "curtr", "quiltr"), ("blue", "bluep", "curtb", "quiltb")):
            n1 = set(bpy.data.objects)
            wall("p_w", (X0, Y1), (X0, 0), 0.0, HT, m[wp], r), wall("p_w", (X1, 0), (X1, Y1), 0.0, HT, m[wp], r)
            wall("p_w", (wx - ww / 2 - 0.05, Y1), (X0, Y1), 0.0, HT, m[wp], r), wall("p_w", (X1, Y1), (wx + ww / 2 + 0.05, Y1), 0.0, HT, m[wp], r), wall("p_w", (wx + ww / 2 + 0.05, Y1), (wx - ww / 2 - 0.05, Y1), wh + 0.05, HT, m[wp], r)
            curtain("p_cu", wx - 0.98, wx - 0.40, Y1 - 0.14, 0.05, 2.49, m[cu], r, 1.05, -1), curtain("p_cu", wx + 0.40, wx + 0.98, Y1 - 0.14, 0.05, 2.49, m[cu], r, 1.05, 1)
            bx("p_rug", (RX + 0.35, 2.25, 0.006), (1.9, 2.3, 0.012), m["runr" if mode == "rose" else "quiltb"], r, 0.004), bx("p_rug", (RX + 0.35, 2.25, 0.0066), (1.7, 2.1, 0.0125), m["carpet" if mode == "rose" else "curtb"], r, 0.004)
            self._bed(m, r, mode, m[q])
            if mode == "rose":
                self._chair(m, r)
                self.bagr = H.empty("p_bagr", r, (RX - 0.28, 1.05, 0))
                bag(m, self.bagr)
                # her hat on the bed post, a glass on a small table
                hat(m, H.empty("p_hatr", r, (X0 + 1.62, 1.86, 1.06)))
                lathe("p_tab", [(0.17, 0), (0.17, 0.015), (0.025, 0.05), (0.018, 0.52), (0.05, 0.56), (0.24, 0.575), (0.24, 0.60)], m["mah"], r, (RX + 1.36, 3.30, 0), 36), lathe("p_gl", [(0.024, 0.600), (0.030, 0.70), (0.028, 0.70), (0.022, 0.606)], m["frost"], r, (RX + 1.32, 3.24, 0), 24)
            else:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        bx("p_dkl", (RX + 1.32 + sx * 0.28, 3.20 + sy * 0.42, 0.36), (0.045, 0.045, 0.72), m["walnut"], r, 0.006)
                bx("p_dkt", (RX + 1.32, 3.20, 0.735), (0.68, 0.98, 0.035), m["walnut"], r, 0.008), bx("p_dkp", (RX + 1.30, 3.12, 0.754), (0.21, 0.29, 0.004), m["page"], r, 0.001)
            self.mode[mode] = [o for o in bpy.data.objects if o not in n1 and o.type not in ("LIGHT", "EMPTY")]
        n1 = set(bpy.data.objects)
        D.tube("p_arm", D.bez([Vector((X0 + 0.01, 1.25, 1.72)), Vector((X0 + 0.14, 1.25, 1.65)), Vector((X0 + 0.17, 1.25, 1.76)), Vector((X0 + 0.16, 1.25, 1.83))], 18), 0.008, m["brass"], r)
        lathe("p_cup", [(0.012, 0.0), (0.038, 0.010), (0.042, 0.018), (0.030, 0.020)], m["brass"], r, (X0 + 0.16, 1.25, 1.825), 28)
        lathe("p_tulip", [(0.030, 0.0), (0.050, 0.020), (0.058, 0.060), (0.050, 0.095), (0.066, 0.130)], m["lamp"], r, (X0 + 0.16, 1.25, 1.842), 32, False).visible_shadow = False
        self.common += [o for o in bpy.data.objects if o not in n1 and o.type not in ("LIGHT", "EMPTY")]
        self.li = BZ.lamp("rl0", "POINT", (1.0, 0.72, 0.42), 0.0, 0.10)
        self.li.location = (X0 + 0.42, 1.25, 1.98)

    def _bed(self, m, r, mode, q):
        x0, x1, y0, y1, top = self.X0 + 0.06, self.X0 + 1.62, 1.86, 3.22, 0.58
        yc = (y0 + y1) / 2
        rows = []
        for j in range(26):                                     # quilt: a soft slab that hangs over the edges
            v = j / 25
            e = 0.10 * (1 - v)
            rows.append([((x0 + x1) / 2 + 0.06 + ((x1 - x0) / 2 - 0.02 + e * 0.4) * math.copysign(abs(C(a)) ** 0.25, C(a)) * (1 if v < 0.86 else 1 - (v - 0.86) * 3.5), yc + ((y1 - y0) / 2 + e * 0.6 + 0.012 * S(a * 17) * (1 - v)) * math.copysign(abs(S(a)) ** 0.25, S(a)) * (1 if v < 0.86 else 1 - (v - 0.86) * 3.5), 0.20 + (top - 0.20) * min(1, v / 0.80) ** 0.8 + 0.035 * max(0, v - 0.8) / 0.2) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("p_quilt", rows, q, r)
        for y in (yc - 0.32, yc + 0.32):
            D.loft("p_pil", [[(x0 + 0.24 + 0.19 * math.copysign(abs(C(a)) ** 0.6, C(a)) * k, y + 0.29 * math.copysign(abs(S(a)) ** 0.6, S(a)) * k, top + 0.075 + z) for a in [2 * PI * i / 40 for i in range(40)]] for z, k in ((-0.075, 0.55), (-0.05, 0.9), (0.0, 1.0), (0.05, 0.9), (0.085, 0.5))], m["sheetw"], r)
        if mode == "rose":                                      # brass
            for x, h in ((x0, 1.28), (x1 + 0.06, 1.00)):
                for y in (y0, y1):
                    lathe("p_bp", [(0.022, 0), (0.022, h), (0.034, h + 0.01), (0.040, h + 0.045), (0.026, h + 0.075), (0.002, h + 0.082)], m["brass"], r, (x, y, 0), 24)
                for z in (h - 0.06, 0.42):
                    D.tube("p_br", [Vector((x, y0, z)), Vector((x, y1, z))], 0.013, m["brass"], r)
                for k in range(1, 8):
                    y = y0 + (y1 - y0) * k / 8
                    D.tube("p_br", [Vector((x, y, 0.42)), Vector((x, y, h - 0.06))], 0.008, m["brass"], r)
        else:                                                   # dark wood
            bx("p_hb", (x0, yc, 0.70), (0.06, y1 - y0 + 0.10, 1.40), m["walnut"], r, 0.02), bx("p_hb", (x1 + 0.08, yc, 0.42), (0.06, y1 - y0 + 0.10, 0.84), m["walnut"], r, 0.02), bx("p_hb", (x0, yc, 1.42), (0.09, y1 - y0 + 0.18, 0.06), m["walnut"], r, 0.02)

    def _chair(self, m, r):
        """Her armchair: the seat at 0.45, in front of the window, half turned to us."""
        g = self.chair = H.empty("p_ch", r, (RX + 0.62, 3.05, 0))
        g.rotation_euler.z = 0.22
        bx("p_chs", (0, -0.02, 0.36), (0.62, 0.60, 0.17), m["curtr"], g, 0.05)
        rows = []
        for j in range(18):
            v = j / 17
            z = 0.36 + 0.86 * v
            w_ = 0.335 * (1 - 0.45 * max(0, v - 0.72) ** 1.4 / 0.17) if v > 0.72 else 0.335
            rows.append([(w_ * C(a), 0.30 + 0.10 * v + 0.065 * S(a) * (1 if S(a) > 0 else 1.0), z) for a in [2 * PI * i / 40 for i in range(40)]])
        D.loft("p_chb", rows, m["curtr"], g)
        for s in (-1, 1):
            bx("p_cha", (s * 0.345, 0.02, 0.49), (0.085, 0.56, 0.30), m["curtr"], g, 0.035), bx("p_cha", (s * 0.345, 0.0, 0.655), (0.10, 0.58, 0.045), m["mah"], g, 0.020)
            for y in (-0.26, 0.28):
                lathe("p_chl", [(0.016, 0), (0.028, 0.10), (0.032, 0.28)], m["mah"], g, (s * 0.27, y, 0), 16)

    def set(self, on=True, mode="rose", k=1.0):
        show(self.common, on)
        for q, o in self.mode.items():
            show(o, on and q == mode)
        self.li.data.energy = 26.0 * k if on else 0.0


def bag(m, par, name="p_bag"):
    """A carpet bag; the handle runs along y at z 0.40."""
    rows = []
    for j in range(20):
        v = j / 19
        w_, d = 0.235 * (0.90 + 0.12 * S(PI * v)) * (1 - 0.12 * v), 0.115 * (0.85 + 0.45 * S(PI * v ** 0.8)) * (1 - 0.72 * max(0, v - 0.55) / 0.45)
        rows.append([(d * math.copysign(abs(C(a)) ** 0.7, C(a)) + 0.004 * noise.noise((a * 2, v * 5, 1)), w_ * math.copysign(abs(S(a)) ** 0.55, S(a)), 0.012 + 0.285 * v) for a in [2 * PI * i / 60 for i in range(60)]])
    D.loft(name, rows, m["carpet"], par)
    bx(name + "f", (0, 0, 0.302), (0.040, 0.43, 0.022), m["brass"], par, 0.006), bx(name + "l", (0, 0, 0.318), (0.030, 0.045, 0.018), m["brass"], par, 0.004)
    for s in (-1, 1):
        bx(name + "s", (0, s * 0.12, 0.155), (0.31, 0.030, 0.012), m["bagh"], par, 0.004) if False else None
    D.tube(name + "h", D.bez([Vector((0, -0.095, 0.310)), Vector((0, -0.095, 0.400)), Vector((0, -0.060, 0.402)), Vector((0, 0, 0.402)), Vector((0, 0.060, 0.402)), Vector((0, 0.095, 0.400)), Vector((0, 0.095, 0.310))], 40), 0.011, m["bagh"], par)
    return par


def hat(m, par, ribbon="quiltr"):
    """A straw hat with a rose ribbon and a flower."""
    lathe("p_hat", [(0.165, 0.0), (0.168, 0.004), (0.100, 0.018), (0.092, 0.030), (0.088, 0.085), (0.070, 0.102), (0.001, 0.106)], m["bone"], par, n=48), lathe("p_hatb", [(0.0945, 0.024), (0.0925, 0.052)], m[ribbon], par, n=48, cap=False)
    for k in range(9):
        a = k * 2.4
        q = 0.006 + 0.0035 * k
        D.loft("p_hatf", [[(0.080 + C(a) * q + C(b) * 0.014 * z, -0.062 + S(a) * q * 0.4 + S(b) * 0.014 * z, 0.044 + S(a) * q + 0.010 * z) for b in [2 * PI * i / 12 for i in range(12)]] for z in (0.3, 1.0, 0.6)], m[ribbon], par)
    return par


# ---------------------------------------------------------------- the wall
LAYER = ("bluew", "rosesw", "green", "stripes", "birds")
YEAR = {"green": "1878", "stripes": "1867", "birds": "1855"}


class Wall:
    """A piece of wall, 1.7 m wide, seen from -Y. Every paper has a torn strip in it; the strips hang down."""
    HW, TOP = 0.86, 0.95                                        # half width; the picture is higher than this
    TIP = (-0.235, -0.165, -0.090, -0.020)                      # where each tear ends below
    WID = (0.205, 0.168, 0.128, 0.088)

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("wallp", None, (WX, 0, 1.40))
        self.full, self.torn, self.strip = [], [], []
        N = 150
        for k, q in enumerate(LAYER):
            y, zs = -0.0016 * (len(LAYER) - k), np.linspace(-1.30, self.TOP, N)
            uv = lambda x, z, k=k: ((x + 0.31 * k) / TILE + 0.24, (z + 0.13 * k) / TILE + 0.18)    # noqa: E731
            self.full.append(sheet("p_full", [[(-self.HW, y, zs[0]), (self.HW, y, zs[0])], [(-self.HW, y, zs[-1]), (self.HW, y, zs[-1])]], [[uv(-self.HW, zs[0]), uv(self.HW, zs[0])], [uv(-self.HW, zs[-1]), uv(self.HW, zs[-1])]], m[q], r))
            if k == len(LAYER) - 1:
                break
            tip, w_ = self.TIP[k], self.WID[k]

            def edge(z, s, k=k, tip=tip, w_=w_):
                """x of the tear at the height z, on the side s."""
                u = max(0.0, (z - tip) / 0.24)
                return 0.012 * k * S(k) + s * w_ * min(1.0, u ** 0.7) * (1 + 0.05 * S(z * 9 + k)) + (0.018 * noise.noise((z * 7, k * 3.1, s)) + 0.007 * noise.noise((z * 37, k * 5.3, s))) * min(1.0, u * 5)
            self.edge = getattr(self, "edge", []) + [edge]
            both = []
            for s in (-1, 1):
                xs = [[(edge(z, s) + (s * self.HW - edge(z, s)) * i / 6) for i in range(7)] for z in zs]
                xs = [q_ if s > 0 else q_[::-1] for q_ in xs]
                both.append(sheet("p_torn", [[(x, y, z) for x in q_] for q_, z in zip(xs, zs)], [[uv(x, z) for x in q_] for q_, z in zip(xs, zs)], m[q], r))
                # the white, fluffy edge of the tear
                rim = [[(edge(z, s) - s * i * (0.0040 + 0.0030 * noise.noise((z * 60, k, s))), y + 0.0004 + 0.0004 * i, z) for i in ((0, 1) if s < 0 else (1, 0))] for z in zs if z > tip + 0.002]
                rim = [[(x if s > 0 else x, y_, z) for x, y_, z in q_] for q_ in rim]
                both.append(sheet("p_rim", rim, [[(0, 0), (0, 0)] for _ in rim], m["page"], r))
            self.torn.append(both)
            sz = np.linspace(tip, self.TOP, 120)
            o = sheet("p_strip", [[(0, 0, 0)] * 15 for _ in sz], [[uv(edge(z, -1) + (edge(z, 1) - edge(z, -1)) * i / 14, z) for i in range(15)] for z in sz], m[q], r)
            self.strip.append((o, sz, y))
        self.note = {}
        for q, txt in YEAR.items():                             # somebody dated the wall with a pencil before the next paper went on
            k = LAYER.index(q)
            self.note[q] = K.text("p_note", txt, 0.066, m["pencil" if q == "stripes" else "pencill"], (0.010 * (k % 2), -0.0016 * (len(LAYER) - k) - 0.0006, 0.085 + 0.016 * k), (PI / 2, 0.05, 0), r, 0.0, HAND)
        # wet paste that runs out under the new paper
        self.run = []
        for x, z, L in ((0.030, -0.055, 0.085), (0.062, -0.040, 0.130), (0.085, -0.075, 0.060)):
            g = H.empty("p_run", r, (x, -0.0088, z))
            D.loft("p_paste", [[(q * C(a), -0.45 * q * abs(S(a)) if S(a) < 0 else 0.0, -L * v) for a in [2 * PI * i / 14 for i in range(14)]] for v, q in ((0, 0.0006), (0.1, 0.0016), (0.6, 0.0017), (0.86, 0.0024), (0.96, 0.0032), (1.0, 0.0012))], m["paste"], g)
            self.run.append(g)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def pull(self, k, u):
        """Strip k comes off from the top: u 0 on the wall, 1 hanging from its tip."""
        o, sz, y0 = self.strip[k]
        L, tip = sz[-1] - sz[0], sz[0]
        p = tip + L * (1 - u) + 0.004                           # up to here it still sticks
        rad = 0.040 + 0.012 * k
        i = 0
        for j, z in enumerate(sz):
            d = z - p
            if d <= 0:
                y, zz = y0 - 0.0004, z
            elif d < PI * rad * 0.94:
                a = d / rad
                y, zz = y0 - rad * (1 - C(a)), p + rad * S(a)
            else:
                e = d - PI * rad * 0.94
                a = PI * 0.94
                y, zz = y0 - rad * (1 - C(a)) - e * S(PI - a) * 0.20 - 0.030 * S(min(PI, e * 5)) * 0.5, p + rad * S(a) - e
            for c in range(15):
                x0, x1 = self.edge[k](z, -1), self.edge[k](z, 1)
                b = c / 14 * 2 - 1
                o.data.vertices[i].co = (x0 + (x1 - x0) * c / 14, y - (0.018 * b * b * min(1, max(0, d) * 9)), zz)
                i += 1
        o.data.update()

    def grip(self, k, u):
        """The world point of the loose upper end of strip k."""
        o = self.strip[k][0]
        n = len(o.data.vertices)
        return self.root.matrix_world @ o.data.vertices[n - 8].co, self.root.matrix_world @ o.data.vertices[n - 8 - 15 * 6].co

    def set(self, on=True, u=(0, 0, 0, 0), wet=0.0):
        """u: how far each of the four strips has come off; from 1 on it is gone."""
        show(self.obs, False)
        if not on:
            return
        for i, g in enumerate(self.run):
            k = max(0.0, min(1.0, wet * 1.5 - 0.25 * i))
            show(fam(g), k > 0.02 and u[0] <= 0)
            g.scale = (1, 1, max(0.02, k))
        for k in range(len(LAYER)):
            covered = k > 0 and u[k - 1] <= 0
            if k == len(LAYER) - 1:
                show([self.full[k]], not covered)
            elif not covered:
                show([self.full[k]], u[k] <= 0), show(self.torn[k], u[k] > 0), show([self.strip[k][0]], 0 < u[k] < 1)
                if 0 < u[k] < 1:
                    self.pull(k, u[k])
            if LAYER[k] in self.note:
                o, z = self.note[LAYER[k]], self.note[LAYER[k]].location.z      # it leaves with its strip
                ends = self.TIP[k] + (self.TOP - self.TIP[k]) * (1 - u[k]) if k < 4 else 9.0
                show([o], not covered and (k == 4 or u[k] <= 0 or ends > z + 0.09))


class Bulge:
    """The same wall, whole again. Somebody pushes a hand against it from the other side."""

    def __init__(self, m):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("p_blg", None, (WX, 0, 1.40))
        h = B.Hand("p_tmp", m["meskin"], m["meskin"], 1, 1.12)
        h.set((0.02, 0.0, 0.03, 0.06), -0.10)
        h.place(B.grip(Vector((0.005, 0, -0.085)), Vector((-0.06, 0, 1)), Vector((0, -1, 0))))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        N, X0, X1, Z0, Z1 = 170, -0.24, 0.24, -0.26, 0.26
        xs, zs = np.linspace(X0, X1, N), np.linspace(Z0, Z1, N)
        Y = np.full((N, N), np.nan)
        for o in [q for q in fam(h.root) if q.type == "MESH"]:
            e = o.evaluated_get(dg)
            Mi = o.matrix_world.inverted()
            d = (Mi.to_3x3() @ Vector((0, 1, 0))).normalized()
            for j, z in enumerate(zs):
                for i, x in enumerate(xs):
                    ok, p, _, _ = e.ray_cast(Mi @ Vector((x, -1.0, z)), d)
                    if ok:
                        y = (o.matrix_world @ p).y
                        Y[j, i] = y if np.isnan(Y[j, i]) else min(y, Y[j, i])
        on = ~np.isnan(Y)
        h_ = np.where(on, 0.030 - 0.5 * np.clip(np.nan_to_num(Y) + 0.012, -0.012, 0.030), 0.0)

        def blur(a, s):
            k = np.exp(-0.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2)
            k /= k.sum()
            a = np.apply_along_axis(lambda q: np.convolve(q, k, "same"), 0, a)
            return np.apply_along_axis(lambda q: np.convolve(q, k, "same"), 1, a)
        h_ *= np.clip((np.linspace(Z0, Z1, N)[:, None] + 0.155) / 0.10, 0, 1) ** 1.3
        self.H = 0.80 * blur(h_, 2) + 0.55 * np.maximum(blur(h_, 9) - 0.25 * blur(h_, 2), 0) + 0.45 * blur(h_, 20)
        rr = np.hypot(xs[None, :] / 0.24, zs[:, None] / 0.26)
        self.H *= np.clip((1.0 - rr) / 0.35, 0, 1) ** 1.0
        for o in fam(h.root):
            bpy.data.objects.remove(o)
        uv = lambda x, z: (x / TILE + 0.24, z / TILE + 0.18)    # noqa: E731
        q = lambda x, z: (x, -0.008, z)    # noqa: E731
        self.xs, self.zs, self.N = xs, zs, N
        self.o = sheet("p_push", [[q(x, z) for x in xs] for z in zs], [[uv(x, z) for x in xs] for z in zs], m["bluew"], r)
        for a, b, c, d in ((-1.3, X0, -1.4, 1.3), (X1, 1.3, -1.4, 1.3), (X0, X1, -1.4, Z0), (X0, X1, Z1, 1.3)):
            sheet("p_rest", [[q(a, c), q(b, c)], [q(a, d), q(b, d)]], [[uv(a, c), uv(b, c)], [uv(a, d), uv(b, d)]], m["bluew"], r)
        self.obs = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, on=True, u=0.0, t=0.0):
        show(self.obs, on)
        if not on:
            return
        k = u * (1 + 0.05 * S(3.1 * t))
        a = np.zeros((self.N * self.N, 3), "f")
        a[:, 0], a[:, 1], a[:, 2] = np.tile(self.xs, self.N), -0.008 - k * self.H.ravel(), np.repeat(self.zs, self.N)
        self.o.data.vertices.foreach_set("co", a.ravel())
        self.o.data.update()


class Trade:
    """What the two men carry: rolls of blue paper on a shoulder; a pail of paste with a brush and with what they took down."""

    def __init__(self, m):
        r = self.rolls = H.empty("p_rolls")
        for x, z in ((-0.036, 0), (0.036, 0), (0.0, 0.062)):
            o = sheet("p_roll", [[(x + 0.034 * C(a), y, z + 0.034 * S(a)) for a in np.linspace(0, 2 * PI, 25)] for y in (-0.36, 0.36)], [[(0.11 * q, v) for q in np.linspace(0, 1, 25)] for v in (0, 1.1)], m["bluep"], r)
            for y in (-0.36, 0.36):
                D.loft("p_rolle", [[(x + q * C(a), y, z + q * S(a)) for a in [2 * PI * i / 24 for i in range(24)]] for q in (0.034, 0.026, 0.018, 0.009)], m["page"], r, cap=False)
        bx("p_strap", (0, 0, -0.004), (0.150, 0.022, 0.080), m["bagh"], r, 0.004) if False else None
        p = self.pail = H.empty("p_pail")                       # hangs from its handle at the origin
        lathe("p_pailb", [(0.095, -0.50), (0.100, -0.495), (0.128, -0.235), (0.134, -0.230), (0.128, -0.226), (0.120, -0.240), (0.096, -0.480), (0.001, -0.480)], m["steel"] if "steel" in m else m["iron"], p, n=40)
        lathe("p_pastep", [(0.001, -0.285), (0.118, -0.286)], m["sheetw"], p, n=36, cap=False) if False else D.loft("p_pastep", [[(q * C(a), q * S(a), -0.285) for a in [2 * PI * i / 36 for i in range(36)]] for q in (0.117, 0.06, 0.002)], m["sheetw"], p, cap=False)
        D.tube("p_pailh", D.bez([Vector((-0.131, 0, -0.235)), Vector((-0.125, 0, -0.10)), Vector((-0.050, 0, -0.004)), Vector((0, 0, 0)), Vector((0.050, 0, -0.004)), Vector((0.125, 0, -0.10)), Vector((0.131, 0, -0.235))], 30), 0.0035, m["iron"], p)
        for k, (a0, x, y, L, q) in enumerate(((0.4, 0.045, 0.03, 0.26, 0.7), (1.9, -0.05, 0.02, 0.22, -0.5), (3.6, -0.02, -0.055, 0.28, 0.2))):
            sheet("p_scrap", [[(x + (0.075 * (i / 8 - 0.5)) * C(a0) * (1 + 0.3 * j / 10) + 0.022 * S(j * 0.5 + k) , y + (0.075 * (i / 8 - 0.5)) * S(a0) + 0.018 * S(i * 0.8 + j * 0.35), -0.30 + L * j / 10 - 0.10 * max(0, j / 10 - 0.6) ** 1.2 * 2) for i in range(9)] for j in range(11)], [[(q + 0.16 * i / 8, k * 0.3 + 0.42 * j / 10) for i in range(9)] for j in range(11)], m["roses"], p)
        self.obs = [o for q in (r, p) for o in fam(q) if o.type != "EMPTY"]

    def hide(self):
        show(self.obs, False)

    def walk(self, st, s, t, cx):
        """Both men come along the corridor towards us; s metres on their way."""
        show(self.obs, True)
        M1, M2 = tr((cx - 0.16, 5.1 - s, 0)), tr((cx + 0.20, 5.9 - s, 0)) @ rot(-0.02, 4, "Z")
        b = 0.012 * abs(S(PI * s / 0.62))
        R1 = M1 @ tr((-0.215, 0.02, 1.455 + b)) @ rot(-0.20, 4, "X")
        self.rolls.matrix_world = R1
        st.w1.hands[0].set((0.45, 0.48, 0.52, 0.56), 0.20)
        g = R1 @ Vector((-0.012, -0.260, -0.052))
        st.w1.walk(M1, s, arms=(B.grip(g + Vector((0.02, 0.03, -0.11)), Vector((-0.08, -0.25, 1)), Vector((0.25, 0.9, 0.35))), ("swing", 0.30)))
        P2 = M2 @ tr((0.285, -0.02, 0.715 + b)) @ rot(0.05 * S(PI * s / 0.62), 4, "X")
        self.pail.matrix_world = P2
        st.w2.hands[1].set((0.86, 0.90, 0.92, 0.94), 0.70)
        st.w2.walk(M2, s + 0.3, arms=(("swing", 0.30), B.grip(P2.translation + Vector((0.022, 0.0, 0.085)), Vector((0, 0, -1)), Vector((-1, 0, 0)))))
        st.w1.look(0, 0, 0.8, 0.0), st.w2.look(0, 0, 0.8, 0.0)


# ---------------------------------------------------------------- the cab
class Cab:
    """Inside a closed carriage, looking out of its side window."""

    def __init__(self, m, rng):
        n0 = set(bpy.data.objects)
        r = self.root = H.empty("cab", None, (VX, 0, 0))
        flat("p_cabw", [(-1.6, -0.2), (1.6, -0.2), (1.6, 2.6), (-1.6, 2.6)], [[(-0.36, 0.92), (0.36, 0.92), (0.36, 1.62), (0.30, 1.72), (0.16, 1.77), (-0.16, 1.77), (-0.30, 1.72), (-0.36, 1.62)]], 0.06, m["hide"], r, 0.60, 0.004)
        for j in range(9):                                      # padded leather with buttons
            for i in range(14):
                x, z = -1.17 + 0.18 * i + (0.09 if j % 2 else 0), 0.10 + 0.16 * j
                if not (abs(x) < 0.46 and 0.82 < z < 1.88):
                    lathe("p_btn", [(0.011, 0), (0.009, 0.006), (0.001, 0.008)], m["brass"], r, n=14).matrix_local = tr((x, 0.568, z)) @ rot(PI / 2, 4, "X")
        pts = [(-0.36, 0.92), (0.36, 0.92), (0.36, 1.62), (0.30, 1.72), (0.16, 1.77), (-0.16, 1.77), (-0.30, 1.72), (-0.36, 1.62), (-0.36, 0.92)]
        D.tube("p_cabf", [Vector((x, 0.565, z)) for x, z in pts], 0.020, m["mah"], r)
        curtain("p_cabc", -0.44, -0.20, 0.545, 0.80, 1.86, m["curtr"], r, 1.18, -1), curtain("p_cabc", 0.20, 0.44, 0.545, 0.80, 1.86, m["curtr"], r, 1.18, 1)
        D.tube("p_cabr", [Vector((-0.50, 0.545, 1.87)), Vector((0.50, 0.545, 1.87))], 0.009, m["brass"], r)
        bx("p_sill", (0, 0.55, 0.875), (0.86, 0.07, 0.030), m["mah"], r, 0.008)
        self.inn = [o for o in bpy.data.objects if o not in n0 and o.type not in ("LIGHT", "EMPTY")]
        # the street goes by: houses in one long row with gaps, lamps closer to us
        n1 = set(bpy.data.objects)
        s = self.street = H.empty("p_street", r)
        self.LEN = 36.0
        x = -36.0
        cells = []
        while x < 0:
            w_ = min(rng.uniform(2.6, 4.2), -x)
            if w_ < 1.4:
                break
            cells.append((x, w_, rng.uniform(0.35, 1.05), [rng.random() < 0.55 for _ in range(12)]))
            x += w_ + (rng.uniform(0.6, 1.4) if rng.random() < 0.35 else 0.0)
        for rep in (0, 1, 2):
            for x, w_, h, lit in cells:
                X = x + 36.0 * rep
                bx("p_ho", (X + w_ / 2, 10.0, h / 2 - 1.5), (w_ - 0.03, 2.0, h + 3.0), m["house"], s, 0)
                D.loft("p_hr", [[(X + a, 10.0 + b, z) for a, b in ((0.0 + q, -1.0 + q), (w_ - q, -1.0 + q), (w_ - q, 1.0 - q), (q, 1.0 - q))] for z, q in ((h, 0.02), (h + 0.55, 0.28))], m["roof"], s)
                for i, on in enumerate(lit):
                    a, b = i % 4, i // 4
                    if on and 0.5 + a * 0.8 < w_ - 0.3:
                        bx("p_hw", (X + 0.5 + a * 0.8, 8.99, h - 0.45 - 0.62 * b), (0.20, 0.02, 0.36), m["winl"], s, 0)
            for k in range(4):
                X = -33.0 + 9.0 * k + 36.0 * rep
                D.tube("p_lp", [Vector((X, 4.2, -1.0)), Vector((X, 4.2, 1.50))], 0.032, m["iron"], s)
                lathe("p_lg", [(0.05, 1.50), (0.10, 1.70), (0.115, 1.72), (0.02, 1.84)], m["lamp"], s, (X, 4.2, 0), 12).visible_shadow = False
        self.str = [o for o in bpy.data.objects if o not in n1 and o.type not in ("LIGHT", "EMPTY")]
        n1 = set(bpy.data.objects)
        V.grid("p_sky2", 2, 2, lambda u, v: ((u - 0.5) * 120, 60.0 + 0 * u, -14 + 50 * v), m["dusk"]).parent = r
        self.tw = tower(m, r, 0.068, (0, 44.0, -4.6))
        self.far = [o for o in bpy.data.objects if o not in n1 and o.type not in ("LIGHT", "EMPTY")]

    def set(self, on=True, s=0.0, tx=0.0, jolt=0.0):
        """s: metres driven. tx: where the tower stands."""
        show(self.inn + self.str + self.far, on)
        self.root.location.z = jolt
        self.street.location = ((-s) % self.LEN - self.LEN, 0, -jolt)
        self.tw.location.x = tx

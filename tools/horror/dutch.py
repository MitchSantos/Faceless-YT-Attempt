"""Fog off the Cape (Nightmare Minutes EP25): a small freighter on a sea like glass, an old Dutch ship with every sail full and a red light inside her,
the boat she lowers, and the letters. The sea is z = 0, our deck is z = DK, our rail runs along y = 0 and the open water is on the +Y side."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector as V3, noise  # noqa: E402

import umi as U  # noqa: E402
import birch as BI  # noqa: E402
import car as K  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import hunan as HU  # noqa: E402
import station as Q  # noqa: E402
import village as V  # noqa: E402

B, W = U.B, U.W
C, S, PI = math.cos, math.sin, math.pi
tr, rot, fam, ease = W.tr, W.rot, W.fam, W.ease
AIR = U.AIR = 0.027
DK, RAIL = 1.35, 2.37
FONTS = HERE.parents[1] / "assets/fonts"
OLDHAND, MYHAND = str(FONTS / "HomemadeApple.ttf"), str(FONTS / "NothingYouCouldDo.ttf")
LAMP = V3((1.05, -2.35, DK + 0.90))                              # the storm lantern on the hatch
MAST = V3((4.6, -3.2, 0))


def bx(name, c, s, m, par=None, bevel=0.006, rt=(0, 0, 0)):
    return Q.bx(name, c, s, m, par, bevel, rt)


def _air(q, k=AIR):
    return BI.air(q, k)


# ---------------------------------------------------------------- materials
def _sail():
    """Old canvas: stained, and the light comes through it."""
    m = D.mat("d_sail", (0.50, 0.43, 0.31), 0.95, (0.22, 0.175, 0.115), 0.42, 0.3)
    nt, N, ln = U._nodes(m)
    b = nt.nodes["Principled BSDF"]
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tl, mx = N("ShaderNodeBsdfTranslucent"), N("ShaderNodeMixShader")
    src = b.inputs["Base Color"].links[0].from_socket
    ln(src, tl.inputs["Color"]), ln(b.outputs[0], mx.inputs[1]), ln(tl.outputs[0], mx.inputs[2]), ln(mx.outputs[0], out.inputs["Surface"])
    mx.inputs[0].default_value = 0.55
    return m


def _ink(name, col, write=False):
    """Ink. write: only the part left of a line can be seen, returns also the place of that line."""
    m = D.mat(name, col, 0.8)
    if not write:
        return m, None
    nt, N, ln = U._nodes(m)
    b = nt.nodes["Principled BSDF"]
    tc, sx = next(n for n in nt.nodes if n.type == "TEX_COORD"), N("ShaderNodeSeparateXYZ")
    ln(tc.outputs["Object"], sx.inputs[0])
    lt = N("ShaderNodeMath")
    lt.operation, lt.inputs[1].default_value = "LESS_THAN", 9.0
    ln(sx.outputs["X"], lt.inputs[0]), ln(lt.outputs[0], b.inputs["Alpha"])
    return m, lt.inputs[1]


def mats():
    m = U.mats()
    a = _air
    m.update(
        oak=a(U._wet(U._wood("d_oak", (0.088, 0.064, 0.044), (0.022, 0.018, 0.014), "x", 0.5, 0.9), 0.42, 0.5)), spar=a(U._wood("d_spar", (0.120, 0.086, 0.056), (0.050, 0.036, 0.025), "z", 0.5)), sail=a(_sail()),
        tar=a(D.mat("d_tar", (0.024, 0.020, 0.016), 0.8, (0.012, 0.010, 0.008), 30)), weed=a(U._wet(D.mat("d_weed", (0.050, 0.070, 0.030), 0.4, (0.022, 0.032, 0.015), 30, 0.4), 0.35, 0.5)),
        paint=a(U._wet(D.mat("d_paint", (0.052, 0.082, 0.088), 0.5, (0.036, 0.056, 0.060), 1.3, 0.3), 0.42, 0.4)), boot=m["boot"], steelw=a(U._wet(D.mat("d_steelw", (0.42, 0.43, 0.40), 0.5, (0.30, 0.305, 0.28), 1.7, 0.3), 0.45, 0.35)),
        deckw=a(U._wet(U._wood("d_deckw", (0.215, 0.160, 0.105), (0.120, 0.086, 0.057), "x", 0.7), 0.34, 0.55)), capr=a(U._wet(U._wood("d_capr", (0.205, 0.120, 0.066), (0.110, 0.062, 0.036), "x"), 0.30, 0.55)),
        canvas=a(D.mat("d_canvas", (0.150, 0.165, 0.115), 0.95, (0.095, 0.105, 0.075), 2.2, 0.5)), blackm=a(D.mat("d_black", (0.020, 0.020, 0.022), 0.45, (0.012, 0.012, 0.013), 20)), brass=a(BI._metal(D.mat("d_brass", (0.55, 0.38, 0.14), 0.32, (0.33, 0.22, 0.08), 20, 0.2), 0.9)),
        tinm=a(BI._metal(D.mat("d_tinm", (0.52, 0.53, 0.52), 0.40, (0.30, 0.30, 0.29), 18, 0.3), 0.7)), redp=a(D.mat("d_redp", (0.46, 0.045, 0.030), 0.6, (0.32, 0.030, 0.022), 5)), whitep=a(D.mat("d_whitep", (0.66, 0.64, 0.58), 0.7, (0.52, 0.50, 0.45), 5)),
        fred=a(D.mat("d_fred", (0.42, 0.034, 0.030), 0.9, (0.31, 0.024, 0.022), 3)), fwhite=a(D.mat("d_fwhite", (0.68, 0.65, 0.57), 0.9, (0.54, 0.51, 0.44), 3)),
        oil=a(U._wet(D.mat("d_oil", (0.50, 0.165, 0.026), 0.35, (0.35, 0.105, 0.018), 7, 0.4), 0.34, 0.5)), crew=a(U._wet(D.mat("d_crew", (0.050, 0.062, 0.074), 0.6, (0.028, 0.034, 0.042), 40, 0.5), 0.55, 0.35)), navy=a(U._wet(D.mat("d_navy", (0.040, 0.056, 0.092), 0.7, (0.022, 0.030, 0.050), 60, 0.5), 0.50, 0.40)),
        toque=a(D.mat("d_toque", (0.055, 0.070, 0.110), 1.0, (0.034, 0.043, 0.070), 120, 0.7)), skinme=a(D.mat("d_skinme", (0.55, 0.375, 0.290), 0.55, (0.44, 0.275, 0.205), 55, 0.3)), skingh=a(U._wet(D.mat("d_skingh", (0.300, 0.330, 0.285), 0.4, (0.185, 0.215, 0.185), 40, 0.35), 0.40, 0.40)),
        mine=a(D.mat("d_mine", (0.52, 0.345, 0.265), 0.5, (0.42, 0.265, 0.195), 45, 0.25)), minen=a(D.mat("d_minen", (0.62, 0.46, 0.39), 0.35)), ghn=a(D.mat("d_ghn", (0.200, 0.215, 0.185), 0.4)), greyb=a(D.mat("d_greyb", (0.300, 0.300, 0.265), 0.6, (0.165, 0.170, 0.150), 60)),
        paper=a(D.mat("d_paper", (0.56, 0.44, 0.27), 0.95, (0.40, 0.29, 0.165), 16, 0.15)), paper2=a(D.mat("d_paper2", (0.50, 0.385, 0.225), 0.95, (0.33, 0.235, 0.130), 11, 0.15)), white=a(D.mat("d_whitepaper", (0.80, 0.79, 0.74), 0.9, (0.74, 0.73, 0.68), 7)),
        wax=a(U._wet(D.mat("d_wax", (0.30, 0.018, 0.014), 0.3), 0.28, 0.6)), blue=a(D.mat("d_blue", (0.050, 0.095, 0.270), 0.8)), stone=a(D.mat("d_stone", (0.205, 0.205, 0.185), 0.95, (0.090, 0.100, 0.072), 5.5, 0.9)), cut=a(D.mat("d_cut", (0.018, 0.019, 0.016), 1.0)),
        turf=a(D.mat("d_turf", (0.060, 0.078, 0.032), 1.0, (0.030, 0.040, 0.018), 6, 0.6)), cliff=BI.air(D.mat("d_cliff", (0.050, 0.046, 0.042), 0.95, (0.022, 0.021, 0.021), 1.2, 1.0), 0.014), string=a(D.mat("d_string", (0.34, 0.27, 0.165), 1.0, (0.21, 0.160, 0.095), 90, 0.5)))
    m["inkold"], _ = _ink("d_inkold", (0.050, 0.026, 0.013))
    m["inkme"], _ = _ink("d_inkme", (0.016, 0.022, 0.080))
    m["inkw"], m["writeto"] = _ink("d_inkw", (0.016, 0.022, 0.080), True)
    m["inkw2"], m["writeto2"] = _ink("d_inkw2", (0.016, 0.022, 0.080), True)
    m["ember"], m["emberk"] = V.emit("d_ember", (1.0, 0.15, 0.040), 5.0)
    m["inkold"].use_fake_user = True
    m["pane"], m["panek"] = V.emit("d_pane", (1.0, 0.66, 0.30), 2.2)
    m["flame"], m["flamek"] = V.emit("d_flame", (1.0, 0.58, 0.20), 14.0)
    m["bulb"], m["bulbk"] = V.emit("d_bulb", (1.0, 0.92, 0.76), 8.0)
    m["far1"], m["far1k"] = V.emit("d_far1", (1.0, 0.95, 0.82), 6.0)
    m["farg"], m["fargk"] = V.emit("d_farg", (0.15, 1.0, 0.45), 6.0)
    for k in ("skinme", "crew", "paint", "steelw", "oil", "mine", "minen"):       # colours a shot may change
        m[k + "_c"] = [e for n in m[k].node_tree.nodes if n.type == "VALTORGB" for e in n.color_ramp.elements][:2]
    return m


def tint(m, key, dark, light):
    a, b = m[key + "_c"]
    a.color, b.color = (*dark, 1), (*light, 1)


def ink(name, body, size, m, at, rt, par, font, bold=0.02, deep=0.0001):
    o = K.text(name, body, size, m, at, rt, par, deep, font)
    o.data.offset = bold * size
    return o


def torn(name, f, nx, ny, keep, m, par):
    """A sheet with some of its little squares gone. keep(u, v) -> bool array."""
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    x, y, z = f(u.ravel(), v.ravel())
    i = np.arange(nx * ny).reshape(ny, nx)
    fc = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    k = keep((u[:-1, :-1] + 0.5 / (nx - 1)).ravel(), (v[:-1, :-1] + 0.5 / (ny - 1)).ravel())
    return E.solid(name, np.stack([x, y, z], 1), fc[k], m, par, True)


def nz(p, s=1.0, o=0.0):
    return np.array([noise.noise((a * s + o, b * s, 3.7 * o)) for a, b in p])


# ---------------------------------------------------------------- her: the old ship, bow along +X
class Dutchman:
    LEN, HB = 32.0, 4.3

    def __init__(self, m, sc):
        self.m, r = m, H.empty("d_ship")
        self.root = r
        rng = random.Random(16)
        self._hull(m, r, rng)
        self._rig(m, r, rng)
        self.li = []
        for k, (x, y, z, e, sz) in enumerate(((9.0, 0, 8.5, 1500, 2.4), (-1.2, 0, 8.5, 1900, 2.6), (-11.0, 0, 9.5, 1100, 2.0), (4.0, 0, 5.6, 900, 1.6), (3.0, 0, 18.0, 900, 2.0))):
            li = bpy.data.lights.new(f"d_glow{k}", "POINT")
            li.color, li.shadow_soft_size = (1.0, 0.17, 0.050), sz
            o = bpy.data.objects.new(f"d_glow{k}", li)
            o.location, o.parent = (x, y, z), r
            o.visible_camera = o.visible_glossy = False
            sc.collection.objects.link(o)
            self.li.append((li, e, sz))
        self.halo = [HU.halo(f"d_red{k}", (1.0, 0.20, 0.060)) for k in range(3)]

    def side(self, u, v):
        """A place on her port side (y > 0)."""
        u, v = np.asarray(u, float), np.asarray(v, float)
        b = np.where(u < 0.30, 0.70 + 0.30 * np.sin(np.clip(u / 0.30, 0, 1) * PI / 2), np.where(u < 0.66, 1.0, np.sqrt(np.clip(1 - ((u - 0.66) / 0.34) ** 2.2, 0, 1))))
        p = np.where(v < 0.45, 0.50 + 0.50 * np.sin(np.clip(v / 0.45, 0, 1) * PI / 2), 1 - 0.30 * np.clip((v - 0.45) / 0.55, 0, 1) ** 1.4)
        zr = 4.7 + 5.2 * np.clip((0.32 - u) / 0.32, 0, 1) ** 1.15 + 2.3 * np.clip((u - 0.76) / 0.24, 0, 1) ** 1.3
        x = -16.0 + 32.0 * u + np.clip((u - 0.86) / 0.14, 0, 1) * 2.2 * np.clip(v, 0, 1) - np.clip((0.10 - u) / 0.10, 0, 1) * 1.6 * np.clip(v - 0.3, 0, 1)
        return x, np.maximum(self.HB * b * p, 0.03), -1.2 + (zr + 1.2) * v

    def _hull(self, m, r, rng):
        P = lambda u, v: V3([float(q) for q in self.side(u, v)])    # noqa: E731
        for s in (-1, 1):
            def f(u, v, s=s):
                x, y, z = self.side(u, v)
                y = y + 0.035 * np.sin(z * 14) * (z > 0.3) + 0.05 * nz(np.stack([x, z], 1), 0.8, s)
                return x, s * y, z
            hole = lambda u, v, s=s: ~((nz(np.stack([u * 26, v * 9], 1), 1.0, 7 + s) > 0.47) & (v > 0.38) & (v < 0.93))    # noqa: E731
            torn("d_hull", f, 220, 60, hole, m["oak"], r)
            K.sheet("d_inner", lambda u, v, s=s: (self.side(u, v)[0], s * (self.side(u, v)[1] * 0.93 - 0.05), self.side(u, v)[2]), 60, 14, m["ember"], r)
            ln = [np.array([P(u, v) * 1.0 for u in np.linspace(0.0, 0.995, 70)]) * (1, s, 1) + (0, s * 0.05, 0) for v in (0.40, 0.475, 0.62, 0.76, 0.88)]
            E.tubes("d_wale", ln, 0.11, m["oak"], r, 6)
            E.tubes("d_rail", [np.array([P(u, 1.0) for u in np.linspace(0.0, 0.995, 80)]) * (1, s, 1)], 0.14, m["oak"], r, 8)
            v_, f_, lv, lf = [], [], [], []
            for u in np.arange(0.20, 0.84, 0.075):              # gun ports: a red square under an open lid
                c, t = P(u, 0.565), (P(u + 0.01, 0.565) - P(u - 0.01, 0.565)).normalized()
                n = V3((-t.y, t.x, 0.0)).normalized() * (1 if t.x > 0 else -1)
                up = V3((0, 0, 1))
                for dst, lst, off, h0, h1, out in ((v_, f_, 0.10, -0.34, 0.34, 0.0), (lv, lf, 0.13, 0.36, 0.52, 0.55)):
                    k0 = len(dst)
                    for a, h, o_ in ((-0.38, h0, 0), (0.38, h0, 0), (0.38, h1, out), (-0.38, h1, out)):
                        q = c + t * a + up * h + n * (off + o_)
                        dst.append((q.x, s * q.y, q.z))
                    lst.append((k0, k0 + 1, k0 + 2, k0 + 3))
            E.solid("d_port", v_, f_, m["ember"], r, False)
            E.solid("d_lid", lv, lf, m["tar"], r, False).modifiers.new("t", "SOLIDIFY").thickness = 0.07
            W_, wd = [], []                                     # weed that hangs down her side
            for _ in range(210):
                u, v = rng.uniform(0.02, 0.96), rng.choice((0.40, 0.475, 0.62, 0.76, 1.0, 0.30))
                q, L = P(u, v), rng.uniform(0.3, 1.7) * (1.4 if v == 0.30 else 1)
                W_.append([(q.x + 0.05 * S(9 * j + u * 40), s * (q.y + 0.12 - 0.02 * j), q.z - L * j / 5) for j in range(6)])
                wd.append(rng.uniform(0.03, 0.09))
            E.ribbons("d_weed", np.array(W_), np.array(wd)[:, None] * np.array([1, 1, 0.9, 0.7, 0.5, 0.15])[None], m["weed"], r) if False else E.tubes("d_weed", [np.array(q) for q in W_], 0.035, m["weed"], r, 4)
        # deck, transom, castle walls
        K.sheet("d_deck", lambda u, v: (self.side(u, 0.86)[0], (2 * v - 1) * self.side(u, 0.86)[1] * 0.97, self.side(u, 0.80)[2]), 40, 8, m["oak"], r)
        vs = np.linspace(0.18, 1.0, 14)
        a = [P(0.0, v) for v in vs]
        E.solid("d_transom", [(q.x, s * q.y, q.z) for s in (-1, 1) for q in a], [(i, i + 1, 15 + i, 14 + i) for i in range(13)], m["oak"], r, False)
        x0 = P(0.0, 0.72).x - 0.14
        for z, n in ((6.9, 5), (4.9, 4)):
            for k in range(n):
                y = (k - (n - 1) / 2) * 0.98
                bx("d_sfr", (x0 + 0.05, y, z), (0.16, 0.78, 1.10), m["tar"], r, 0.02), bx("d_swin", (x0 - 0.02, y, z), (0.14, 0.56, 0.88), m["ember"], r, 0.02)
                bx("d_sbar", (x0 - 0.10, y, z), (0.03, 0.05, 0.9), m["tar"], r, 0.0), bx("d_sbar", (x0 - 0.10, y, z), (0.03, 0.58, 0.05), m["tar"], r, 0.0)
        for y in (-2.0, 0, 2.0):                                # three big stern lanterns
            z = 10.7 + (y == 0) * 0.5
            bx("d_lpost", (-17.0, y, z - 0.7), (0.10, 0.10, 1.2), m["tar"], r, 0.01)
            D.loft("d_lant", [[(-17.0 + C(t) * q, y + S(t) * q, z + h) for t in [2 * PI * i / 8 for i in range(8)]] for h, q in ((-0.08, 0.14), (0.0, 0.26), (0.62, 0.32), (0.70, 0.24))], m["ember"], r)
            D.loft("d_lcap", [[(-17.0 + C(t) * q, y + S(t) * q, z + h) for t in [2 * PI * i / 8 for i in range(8)]] for h, q in ((0.68, 0.38), (0.86, 0.22), (1.05, 0.03))], m["tar"], r)
        # the beak and the bowsprit
        D.tube("d_sprit", [V3((14.5, 0, 6.0)), V3((18.5, 0, 7.6)), V3((23.0, 0, 9.5))], 0.24, m["spar"], r)
        D.tube("d_beak", [V3((16.4, 0, 3.6)), V3((18.6, 0, 4.4)), V3((20.4, 0, 6.6))], 0.20, m["oak"], r)
        for s in (-1, 1):
            D.tube("d_beak", [V3((15.0, s * 1.6, 5.2)), V3((18.0, s * 0.6, 4.9)), V3((20.3, 0, 6.4))], 0.09, m["oak"], r)

    def _rig(self, m, r, rng):
        lines, thin = [], []
        self.sails = []
        for j, (mx, base, top, r0, rows) in enumerate(((9.5, 5.2, 27.0, 0.36, ((7.4, 13.6, 6.3, 5.6), (14.2, 21.0, 5.3, 3.5), (21.5, 25.4, 3.3, 2.2))), (-0.8, 3.6, 30.5, 0.42, ((7.0, 14.6, 7.2, 6.4), (15.2, 23.4, 6.0, 3.9), (23.9, 28.6, 3.7, 2.5))),
                                                       (-10.8, 7.5, 23.5, 0.30, ((14.6, 20.6, 4.2, 2.8),)))):
            D.loft("d_mast", [[(mx + C(t) * q, S(t) * q, z) for t in [2 * PI * i / 14 for i in range(14)]] for z, q in ((base - 2.5, r0), (rows[0][1], r0 * 0.85), (top, r0 * 0.30))], m["spar"], r)
            zt = rows[0][1] + 0.35
            D.loft("d_top", [[(mx + C(t) * q, S(t) * q, z) for t in [2 * PI * i / 20 for i in range(20)]] for z, q in ((zt - 0.25, 0.75), (zt, 1.15), (zt + 0.45, 1.25))], m["oak"], r)
            for i, (z0, z1, w0, w1) in enumerate(rows):
                h, bil = z1 - z0, 0.40 * (z1 - z0) ** 0.9 * (1.0 if i < 2 else 0.8)
                o_ = rng.uniform(0, 50)

                def f(u, v, z0=z0, h=h, w0=w0, w1=w1, bil=bil, mx=mx, o_=o_):
                    q = 2 * u - 1
                    full = (1 - np.abs(q) ** 2.4) ** 0.85 * np.sin(PI * (0.10 + 0.84 * v)) ** 0.75
                    wr = 0.11 * np.sin(q * 34 + 3 * v) * np.exp(-((v - 1.0) / 0.10) ** 2) + 0.10 * nz(np.stack([u * 5, v * 5], 1), 1.0, o_)
                    return mx + 0.45 + bil * full + wr, q * (w0 + (w1 - w0) * v) * (1 - 0.05 * np.sin(PI * v)), z0 + h * v + 0.13 * h * (1 - q * q) * (1 - v) ** 2

                def keep(u, v, o_=o_):
                    n = nz(np.stack([u * 7, v * 6], 1), 1.0, o_ + 9) + 0.45 * nz(np.stack([u * 24, v * 20], 1), 1.0, o_ + 3)
                    edge = 0.60 * np.exp(-v / 0.055) + 0.40 * np.exp(-np.minimum(u, 1 - u) / 0.018)
                    return n + 0.55 * edge < 0.56
                self.sails.append(torn("d_sail", f, 84, 66, keep, m["sail"], r))
                for z, w_ in ((z1 + 0.12, w1),) + (((z0 - 0.02, w0),) if i else ()):    # the yards
                    D.loft("d_yard", [[(mx + 0.42 + C(t) * q, y, z + S(t) * q) for t in [2 * PI * k / 10 for k in range(10)]] for y, q in ((-w_ * 1.12, 0.05), (-w_ * 0.5, 0.13), (0, 0.17), (w_ * 0.5, 0.13), (w_ * 1.12, 0.05))], m["spar"], r)
                for s in (-1, 1):
                    lines += [np.array([(mx + 0.4, s * w1 * 1.08, z1 + 0.1), (mx, 0, min(top, z1 + 2.2))]), np.array([(mx + 0.4, s * w1 * 1.08, z1 + 0.1), (mx - 5.5, s * 2.0, max(5.0, z0 - 1.0))])]
            u0 = (mx + 16.0) / 32.0
            for s in (-1, 1):                                   # shrouds with their ladders
                foot = []
                for k in range(6):
                    x, y, z = (float(q) for q in self.side(u0 - 0.008 - 0.017 * k, 0.99))
                    foot.append(np.array((x, s * (y + 0.22), z)))
                    lines.append(np.array([foot[-1], (mx - 0.10, s * 0.7, zt)]))
                    if k < 4:
                        lines.append(np.array([(mx - 0.15 * k, s * 1.15, zt + 0.4), (mx - 0.05, s * 0.12, min(top - 1.0, rows[-1][0] + 1.0) if len(rows) > 1 else top - 1)]))
                head = np.array((mx - 0.10, s * 0.7, zt))
                for q in np.arange(0.04, 0.93, 0.055):
                    a, b = foot[0] + (head - foot[0]) * q, foot[-1] + (head - foot[-1]) * q
                    thin.append(np.array([a, (a + b) / 2 - (0, 0, 0.05), b]))
        for a, b in (((9.5, 0, 26.5), (22.5, 0, 9.3)), ((9.5, 0, 13.9), (20.5, 0, 8.4)), ((-0.8, 0, 30), (9.4, 0, 21)), ((-0.8, 0, 15), (9.4, 0, 5.4)), ((-10.8, 0, 23), (-0.8, 0, 15)), ((-10.8, 0, 14), (-0.8, 0, 4.6)), ((-10.8, 0, 23), (-17, 0, 10.4))):
            lines.append(np.array([a, b]))
        E.tubes("d_line", lines, 0.040, m["tar"], r, 5), E.tubes("d_rat", thin, 0.022, m["tar"], r, 4)
        # the sail under the bowsprit, and the slanted one behind
        f = lambda u, v: (18.8 + 1.3 * (1 - (2 * u - 1) ** 2) * np.sin(PI * (0.1 + 0.8 * v)) + 0.4 * v, (2 * u - 1) * 3.0, 3.6 + 3.2 * v)    # noqa: E731
        self.sails.append(torn("d_sail", f, 50, 36, lambda u, v: nz(np.stack([u * 7, v * 5], 1), 1.0, 88) + 0.4 * np.exp(-v / 0.07) < 0.42, m["sail"], r))
        D.loft("d_yard", [[(19.2 + C(t) * q, y, 6.9 + S(t) * q) for t in [2 * PI * k / 10 for k in range(10)]] for y, q in ((-3.3, 0.04), (0, 0.12), (3.3, 0.04))], m["spar"], r)
        f = lambda u, v: (-7.4 - 8.0 * u, 1.3 * np.sin(PI * u) * np.sin(PI * (0.1 + 0.8 * v)), 9.4 + 1.2 * u + v * (1.0 + 7.0 * u))    # noqa: E731
        self.sails.append(torn("d_sail", f, 56, 44, lambda u, v: nz(np.stack([u * 8, v * 6], 1), 1.0, 61) + 0.4 * np.exp(-v / 0.06) < 0.40, m["sail"], r))
        self.pen = [V.grid("d_pennant", 40, 5, lambda u, v: (0 * u, u, v), m["sail"]) for _ in range(2)]
        for o in self.pen:
            o.parent = r

    def set(self, M=None, k=1.0, t=0.0, cam=None, s=1.0, halo=1.0):
        """M: where, bow along +X. k: how much she glows. s: her size (small, for a view from far away)."""
        self.root.matrix_world = (M @ Matrix.Scale(s, 4)) if M is not None else tr((0, -900, -200))
        for li, e, sz in self.li:
            li.energy = e * k * s * s * (1 + 0.10 * S(t * 2.3 + e) + 0.05 * S(t * 7.1 + e)) if M is not None else 0.0
            li.shadow_soft_size = sz * s
        self.m["emberk"].inputs["Emission Strength"].default_value = 1.05 * k * (1 + 0.10 * S(t * 2.3))
        for o, z, L in zip(self.pen, (30.4, 26.9), (6.0, 4.0)):
            n = len(o.data.vertices)
            u, v = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 5))
            u, v = u.ravel(), v.ravel()
            x0 = -0.8 if z > 28 else 9.5
            co = np.stack([x0 + u * L, 0.55 * u * np.sin(6.5 * u - t * 7.0), z - 0.5 * u - (v - 0.5) * 0.75 * (1 - 0.8 * u) + 0.12 * np.sin(5 * u - t * 6)], 1)
            assert len(co) == n
            o.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
            o.data.update()
        for h, (x, z, q, a) in zip(self.halo, ((2.0, 8.0, 17.0, 0.17), (8.0, 14.0, 13.0, 0.10), (-13.0, 8.0, 9.0, 0.12))):
            if M is None or cam is None:
                h((0, -900, -200), (0, 0, 0), 1.0, 0.0)
            else:
                p = M @ V3((x * s, 0, z * s))
                d = (p - V3(cam)).normalized()
                h(p + d * 9.0 * s, cam, q * s, a * k * halo)


# ---------------------------------------------------------------- us: a small freighter, bow along +X
def beam(x):
    """Half her width."""
    if x > 6:
        return 3.2 * math.sqrt(max(0.0, 1 - ((x - 6) / 10.2) ** 2.3))
    return 3.2 * (1 - 0.30 * max(0.0, (-x - 10) / 6) ** 2)


def sheer(x):
    return 1.25 * max(0.0, (x - 6) / 10) ** 1.7 + 0.35 * max(0.0, (-x - 9) / 7) ** 1.5


class Coaster:
    CY = -3.2

    def __init__(self, m, sc):
        self.m, r = m, H.empty("c_ship")
        self.root, cy = r, self.CY
        xs = np.linspace(-16, 16.18, 120)
        bm_, sh = np.array([beam(x) for x in xs]), np.array([sheer(x) for x in xs])
        at = lambda u, a: np.interp(u, np.linspace(0, 1, 120), a)    # noqa: E731
        for s in (-1, 1):
            K.sheet("c_hull", lambda u, v, s=s: (at(u, xs) + 0.5 * v * np.clip((u - 0.9) / 0.1, 0, 1), cy + s * (at(u, bm_) + 0.02) * (0.90 + 0.10 * v), -0.8 + v * (RAIL - 0.04 + 0.8 + at(u, sh))), 160, 14, m["paint"], r)
            K.sheet("c_inner", lambda u, v, s=s: (at(u, xs), cy + s * np.maximum(at(u, bm_) - 0.085, 0.0), DK - 0.05 + v * (RAIL - DK + 0.02 + at(u, sh))), 160, 6, m["steelw"], r)
            rows = []
            for x, b, h in zip(xs, bm_, sh):                    # the wooden rail
                rows.append([(x + 0.5 * max(0, (x - 13) / 3.18), cy + s * (b - 0.040 + q), RAIL + h + z) for q, z in ((-0.085, -0.028), (-0.095, 0.0), (-0.085, 0.026), (0.075, 0.026), (0.088, 0.0), (0.075, -0.028))])
            D.loft("c_rail", rows, m["capr"], r)
            E.tubes("c_band", [np.array([(x, cy + s * (beam(x) + 0.05), 1.25 + sheer(x)) for x in np.linspace(-16, 15.9, 90)])], 0.055, m["paint"], r, 6)
            for x in np.arange(-14.5, 13.0, 1.25):              # the knees that hold the bulwark
                y = cy + s * (beam(x) - 0.19)
                h = RAIL - DK - 0.06 + sheer(x)
                E.solid("c_knee", [(x + d, y - s * 0.10 * k, z) for d in (-0.012, 0.012) for k, z in ((3.0, DK), (-1.0, DK), (-1.0, DK + h), (0.0, DK + h))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4)], m["steelw"], r, False)
        K.sheet("c_deck", lambda u, v: (at(u, xs), cy + (2 * v - 1) * np.maximum(at(u, bm_) - 0.05, 0), DK + 0 * u + at(u, sh)), 120, 10, m["deckw"], r)
        E.tubes("c_seam", [np.array([(x, y, DK + 0.001 + sheer(x)) for x in np.linspace(-6.4, 13.0, 24)]) for y in np.arange(cy - 3.0, cy + 3.05, 0.17) if abs(y - cy) < 2.9], 0.0045, m["blackm"], r, 4)
        self._house(m, r)
        self._waist(m, r)
        self._mast(m, r)
        self.weed = self._weed(m, r)
        self.li = []
        for n, kind, col, p, sz in (("c_bulk", "POINT", (1.0, 0.70, 0.36), (-6.10, -1.55, DK + 2.05), 0.07), ("c_lamp", "POINT", (1.0, 0.60, 0.25), tuple(LAMP + V3((0, 0, 0.16))), 0.030), ("c_top", "SPOT", (1.0, 0.88, 0.70), (MAST.x - 0.25, MAST.y, DK + 5.2), 0.10), ("c_own", "POINT", (1.0, 0.16, 0.045), (1.5, -3.2, DK + 1.6), 1.3)):
            li = bpy.data.lights.new(n, kind)
            li.color, li.shadow_soft_size = col, sz
            o = bpy.data.objects.new(n, li)
            o.location, o.parent = p, r
            if kind == "SPOT":
                li.spot_size, li.spot_blend = 2.1, 0.7
            sc.collection.objects.link(o)
            o.visible_camera = False
            self.li.append(li)
        self.halo = [HU.halo(n, c) for n, c in (("c_h0", (1.0, 0.66, 0.32)), ("c_h1", (1.0, 0.58, 0.24)), ("c_h2", (1.0, 0.90, 0.72)), ("c_h3", (1.0, 0.18, 0.055)))]

    def _house(self, m, r):
        cy = self.CY
        bx("c_house", (-9.4, cy, DK + 1.25), (5.8, 4.5, 2.50), m["steelw"], r, 0.05), bx("c_houser", (-9.35, cy, DK + 2.54), (6.3, 5.0, 0.10), m["paint"], r, 0.02)
        bx("c_bridge", (-9.1, cy, DK + 3.72), (3.8, 4.3, 2.26), m["steelw"], r, 0.05), bx("c_bridger", (-9.05, cy, DK + 4.92), (4.3, 4.8, 0.10), m["paint"], r, 0.02)
        for k in range(5):
            y = cy + (k - 2) * 0.80
            bx("c_wfr", (-7.19, y, DK + 3.95), (0.05, 0.70, 0.82), m["blackm"], r, 0.01), bx("c_win", (-7.17, y, DK + 3.95), (0.05, 0.60, 0.72), m["pane"], r, 0.01)
        for s in (-1, 1):
            for k in range(3):
                bx("c_win", (-7.9 - 1.15 * k, cy + s * 2.16, DK + 3.95), (0.80, 0.05, 0.72), m["pane"], r, 0.01)
            for k in range(4):
                o = K.disc("c_port", 0.19, m["pane"], r, 0, 0.03)
                o.matrix_local = tr((-7.6 - 1.2 * k, cy + s * 2.26, DK + 1.55)) @ rot(-s * PI / 2, 4, "X")
        bx("c_door", (-6.49, cy - 0.9, DK + 1.05), (0.06, 0.80, 1.90), m["paint"], r, 0.03), bx("c_sill", (-6.44, cy - 0.9, DK + 0.10), (0.16, 0.90, 0.20), m["paint"], r, 0.01)
        for z in (0.45, 1.05, 1.65):
            bx("c_dog", (-6.44, cy - 0.56, DK + z), (0.05, 0.16, 0.045), m["tinm"], r, 0.008)
        o = K.disc("c_port", 0.17, m["pane"], r, 0, 0.03)
        o.matrix_local = tr((-6.47, cy + 0.55, DK + 1.60)) @ rot(PI / 2, 4, "Y")
        o = B.torus("c_portr", 0.19, 0.028, 0, m["brass"], r, 1.0)
        o.matrix_local = tr((-6.45, cy + 0.55, DK + 1.60)) @ rot(PI / 2, 4, "Y")
        # a lamp in a cage beside the door, a life ring, her name
        D.loft("c_blamp", [[(-6.44 + h, -1.55 + C(t) * q, DK + 2.05 + S(t) * q) for t in [2 * PI * i / 20 for i in range(20)]] for h, q in ((0.0, 0.10), (0.05, 0.10), (0.06, 0.075))], m["blackm"], r)
        D.loft("c_bulb", [[(-6.38 + h, -1.55 + C(t) * q, DK + 2.05 + S(t) * q) for t in [2 * PI * i / 20 for i in range(20)]] for h, q in ((0.0, 0.065), (0.05, 0.068), (0.09, 0.050), (0.105, 0.012))], m["bulb"], r)
        E.tubes("c_cage", [np.array([(-6.40 + 0.15 * S(a), -1.55 + C(b) * 0.092 * C(a), DK + 2.05 + S(b) * 0.092 * C(a)) for a in np.linspace(0, PI / 2, 9)]) for b in np.arange(0, 2 * PI, PI / 3)], 0.005, m["blackm"], r, 5)
        g = H.empty("c_ringe", r)
        g.matrix_local = tr((-6.40, cy + 1.18, DK + 1.28)) @ rot(PI / 2, 4, "Y")
        for k in range(8):
            a = np.linspace(k * PI / 4 + 0.0, (k + 1) * PI / 4, 9)
            D.loft("c_ring", [[((0.30 + 0.062 * C(b)) * C(q), (0.30 + 0.062 * C(b)) * S(q), 0.052 * S(b)) for b in [2 * PI * i / 14 for i in range(14)]] for q in a], m["redp" if k % 2 else "whitep"], g, cap=False)
        bx("c_name", (-6.475, cy + 0.10, DK + 2.18), (0.03, 1.70, 0.24), m["blackm"], r, 0.006)
        K.text("c_namet", "CONSTANCE", 0.185, m["whitep"], (-6.455, cy + 0.10, DK + 2.18), (PI / 2, 0, PI / 2), r, 0.002)
        D.loft("c_funnel", [[(-11.4 + C(t) * 0.62 - 0.10 * z, cy + S(t) * 0.50, DK + 2.5 + z) for t in [2 * PI * i / 28 for i in range(28)]] for z in (0.0, 2.0, 3.6)], m["paint"], r), D.loft("c_funnelb", [[(-11.4 + C(t) * 0.635 - 0.10 * z, cy + S(t) * 0.515, DK + 2.5 + z) for t in [2 * PI * i / 28 for i in range(28)]] for z in (2.2, 3.0)], m["redp"], r, cap=False)

    def _waist(self, m, r):
        cy = self.CY
        bx("c_coam", (2.6, cy, DK + 0.40), (4.2, 3.0, 0.80), m["steelw"], r, 0.03)
        K.sheet("c_tarp", lambda u, v: (0.42 + 4.36 * u, cy + 1.60 * (2 * v - 1), DK + 0.835 + 0.012 * np.sin(u * 40) * np.exp(-((v - 0.5) / 0.6) ** 2) - 0.32 * np.clip((np.abs(2 * v - 1) - 0.955) / 0.045, 0, 1) - 0.32 * np.clip((np.abs(2 * u - 1) - 0.975) / 0.025, 0, 1)), 90, 60, m["canvas"], r)
        for x in (1.5, 2.6, 3.7):
            bx("c_batten", (x, cy, DK + 0.858), (0.07, 3.2, 0.025), m["blackm"], r, 0.004)
        for j, (x, y, R0) in enumerate(((-1.6, -0.75, 0.30), (-4.6, -5.4, 0.34))):      # rope, coiled
            L = []
            for k in range(5):
                a = np.linspace(0, 2 * PI, 41)
                L.append(np.stack([x + (R0 - 0.012 * (k % 2)) * np.cos(a), y + (R0 - 0.012 * (k % 2)) * np.sin(a), 0 * a + DK + 0.035 + 0.055 * k], 1))
            E.tubes("c_coil", L, 0.030, m["rope"], r, 8)
        for x, y in ((-3.6, -0.62), (-3.1, -0.62), (7.0, -0.80), (7.5, -0.80)):          # bollards
            D.loft("c_boll", [[(x + C(t) * q, y + S(t) * q, DK + z) for t in [2 * PI * i / 20 for i in range(20)]] for z, q in ((0, 0.11), (0.34, 0.11), (0.35, 0.145), (0.40, 0.145), (0.42, 0.10))], m["blackm"], r)
        # the storm lantern on the hatch
        g = self.lantern = H.empty("c_storm", r)
        g.location = LAMP - V3((0, 0, 0.04))
        ring = lambda z, q: [(C(t) * q, S(t) * q, z) for t in [2 * PI * i / 24 for i in range(24)]]    # noqa: E731
        D.loft("c_lb", [ring(z, q) for z, q in ((0.0, 0.075), (0.045, 0.078), (0.055, 0.060), (0.072, 0.050))], m["brass"], g), D.loft("c_lt", [ring(z, q) for z, q in ((0.232, 0.045), (0.240, 0.058), (0.262, 0.052), (0.285, 0.030), (0.300, 0.034), (0.308, 0.010))], m["brass"], g)
        E.tubes("c_lw", [np.array([(s * 0.050, 0, 0.055), (s * 0.075, 0, 0.12), (s * 0.075, 0, 0.21), (s * 0.048, 0, 0.250)]) for s in (-1, 1)] + [np.array([(0.075 * C(a), 0, 0.26 + 0.115 * S(a)) for a in np.linspace(0, PI, 15)])], 0.0040, m["brass"], g, 6)
        gl = D.loft("c_glass", [ring(z, q) for z, q in ((0.072, 0.036), (0.10, 0.050), (0.15, 0.055), (0.20, 0.046), (0.232, 0.036))], K.glassmat(), g, cap=False)
        gl.visible_shadow = False
        self.flame = D.loft("c_flame", [ring(z, q) for z, q in ((0.0, 0.0035), (0.008, 0.0085), (0.020, 0.0100), (0.036, 0.0060), (0.054, 0.0006))], m["flame"], g)
        self.flame.location, self.flame.visible_shadow = (0, 0, 0.088), False
        # a tin mug, and the log
        k = H.empty("c_mug", r)
        k.location = (1.62, -2.02, DK + 0.862)
        D.loft("c_mugb", [ring(z, q) for z, q in ((0.0, 0.036), (0.002, 0.040), (0.080, 0.042), (0.082, 0.039), (0.010, 0.037))], m["tinm"], k)
        E.tubes("c_mugh", [np.array([(0.040 + 0.028 * S(a), 0, 0.042 + 0.026 * C(a)) for a in np.linspace(0, PI, 11)])], 0.0035, m["tinm"], k, 6)
        self.log = g = H.empty("c_log", r)
        g.matrix_local = tr((1.30, -1.985, DK + 0.862)) @ rot(PI, 4, "Z")
        bx("c_logc", (0, 0, 0.004), (0.300, 0.215, 0.008), m["blackm"], g, 0.003)
        for s in (-1, 1):
            K.sheet("c_page", lambda u, v, s=s: (s * (0.002 + 0.140 * u), -0.100 + 0.200 * v, 0.011 + 0.010 * np.sin(PI * np.clip(u * 1.15, 0, 1)) * (1 - 0.6 * u)), 24, 3, m["white"], g)
        hgt = lambda x: 0.0122 + 0.010 * S(PI * min(1, abs(x) / 0.14 * 1.15)) * (1 - 0.6 * abs(x) / 0.14)    # noqa: E731
        E.tubes("c_rule", [np.array([(x, y, hgt(x)) for x in np.linspace(s * 0.010, s * 0.134, 14)]) for s in (-1, 1) for y in np.arange(-0.080, 0.085, 0.0200)], 0.00022, m["blue"], g, 3)
        for y, a, b in ((0.0620, "0100", "Fog."), (0.0420, "0200", "Fog."), (0.0220, "0300", "Thick fog.")):
            ink("c_logt", a, 0.0165, m["inkme"], (0.028, y, 0.0212), (0, 0, 0), g, MYHAND, 0.026), ink("c_logt", b, 0.0165, m["inkme"], (0.082, y, 0.0212), (0, 0, 0), g, MYHAND, 0.026)
        self.wrote = [ink("c_logw", "0400", 0.0165, m["inkme"], (0.028, 0.0020, 0.0212), (0, 0, 0), g, MYHAND, 0.026), ink("c_logw", "Fog. No wind.", 0.0165, m["inkw"], (0.092, 0.0020, 0.0212), (0, 0, 0), g, MYHAND, 0.026)]
        self.pencil = p = H.empty("c_pencil", r)
        D.loft("c_pen", [ring(z, q) for z, q in ((0.0, 0.0006), (0.016, 0.0036), (0.150, 0.0036))], m["redp"], p), D.loft("c_pent", [ring(z, q) for z, q in ((-0.0005, 0.0004), (0.0052, 0.0014))], m["blackm"], p)

    def _mast(self, m, r):
        x, y = MAST.x, MAST.y
        D.loft("c_mast", [[(x + C(t) * q, y + S(t) * q, DK + z) for t in [2 * PI * i / 20 for i in range(20)]] for z, q in ((0, 0.17), (6.0, 0.13), (9.6, 0.055), (9.7, 0.02))], m["steelw"], r)
        D.tube("c_boom", [V3((x - 0.2, y, DK + 1.7)), V3((x - 3.0, y, DK + 3.1)), V3((x - 5.8, y, DK + 4.5))], 0.075, m["spar"], r)
        bx("c_cross", (x, y, DK + 6.0), (0.12, 2.4, 0.10), m["steelw"], r, 0.02)
        ln = [np.array([(x, y, DK + 9.2), (15.6, y, DK + 1.2 + sheer(15.6))]), np.array([(x, y, DK + 9.2), (-7.4, y, DK + 5.0)]), np.array([(x, y, DK + 6.1), (x - 5.8, y, DK + 4.5)])]
        for s in (-1, 1):
            ln += [np.array([(x + d, y + s * (beam(x + d) - 0.12), RAIL), (x, y + s * 0.10, DK + 6.0)]) for d in (-1.3, 0.0, 1.3)]
        E.tubes("c_stay", ln, 0.016, m["blackm"], r, 5)
        D.loft("c_mlamp", [[(x - 0.22 + C(t) * q, y + S(t) * q, DK + z) for t in [2 * PI * i / 16 for i in range(16)]] for z, q in ((5.42, 0.05), (5.44, 0.09), (5.26, 0.15), (5.24, 0.14))], m["blackm"], r)
        K.disc("c_mbulb", 0.085, m["bulb"], r, 0, 0.03).location = (x - 0.22, y, DK + 5.27)
        # the flag, on its halyard behind the mast
        self.fn = (41, 25)
        u, v = np.meshgrid(np.linspace(0, 1, 41), np.linspace(0, 1, 25))
        self.fu, self.fv = u.ravel(), v.ravel()
        i = np.arange(41 * 25).reshape(25, 41)
        fc = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        self.flag = E.solid("c_flag", np.zeros((41 * 25, 3)), fc, m["fred"], r, True)
        self.flag.data.materials.append(m["fwhite"])
        cu, cv = (u[:-1, :-1] + 1 / 80).ravel(), (v[:-1, :-1] + 1 / 48).ravel()
        self.flag.data.polygons.foreach_set("material_index", ((np.abs(cu - 0.5) / 0.30 + np.abs(cv - 0.5) / 0.36) < 1).astype(np.int32))
        E.tubes("c_haly", [np.array([(x - 0.14, y, DK + 9.3), (x - 0.14, y, DK + 6.1)])], 0.007, m["rope"], r, 5)

    def fly(self, t, k):
        """The flag. k = 0: it hangs, k = 1: it streams out toward +X +Y as if there were a gale."""
        L, Hh = 2.1, 1.35
        u, v = self.fu, self.fv
        th = math.radians(-84 + 84 * k)
        d = V3((0.80, 0.60, 0)).normalized()
        n = V3((-d.y, d.x, 0))
        wv = 0.20 * k * u ** 0.8 * np.sin(8.2 * u + 1.6 * v - 11.0 * t) + 0.07 * k * u * np.sin(17 * u - 3 * v - 17 * t)
        fo = (1 - k) * (0.10 * np.sin(v * 10 + u * 5) * np.clip(u * 3, 0, 1) + 0.03 * np.sin(v * 23 + 2 * u))
        along = u * L * (math.cos(th) + 0.02) + (1 - k) * (0.16 * (1 - v) + 0.10 * np.sin(3.0 * u + 5 * v)) * np.clip(u * 2, 0, 1) + 0.035 * k * u * np.cos(8.2 * u - 11 * t)
        up = v * Hh * (1 - (1 - k) * 0.42 * u) + u * L * math.sin(th) * (0.86 + 0.14 * k) - 0.10 * k * u * u
        P = np.array((MAST.x - 0.14, MAST.y, DK + 7.75)) + along[:, None] * np.array(d) + (wv + fo)[:, None] * np.array(n)
        P[:, 2] += up
        self.flag.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.flag.data.update()

    def _weed(self, m, r):
        rng = random.Random(4)
        L = []
        for _ in range(330):
            x, s = rng.uniform(-15, 13), rng.choice((-1, 1))
            y, z = self.CY + s * (beam(x) + 0.09), rng.choice((RAIL + sheer(x) + 0.02, 1.25 + sheer(x), 0.75))
            h = rng.uniform(0.15, 1.0)
            L.append(np.array([(x + 0.04 * S(7 * j + x), y + s * 0.015 * j, z - h * j / 4) for j in range(5)]))
        for _ in range(60):
            q = rng.uniform(0, 1)
            a, b = V3((MAST.x, MAST.y, DK + 9.2)), V3((15.6, MAST.y, DK + 2.4)) if rng.random() < 0.5 else V3((-7.4, MAST.y, DK + 5.0))
            p, h = a.lerp(b, q), rng.uniform(0.3, 1.5)
            L.append(np.array([(p.x + 0.05 * S(5 * j + q * 9), p.y, p.z - h * j / 4) for j in range(5)]))
        o = E.tubes("c_weed", L, 0.017, m["weed"], r, 4)
        return o

    def lights(self, t, cam, lamp=1.0, bulk=1.0, top=1.0, red=0.0, pane=1.0, lean=0.0):
        fl = 1 + 0.05 * S(t * 9.3) * S(t * 2.7) + 0.03 * S(t * 17)
        for li, e in zip(self.li, (52 * bulk, 9.0 * lamp * fl, 190 * top, 160 * red * (1 + 0.1 * S(2.1 * t)))):
            li.energy = e
        self.m["bulbk"].inputs["Emission Strength"].default_value = 9.0 * max(bulk, top) + 0.02
        self.m["flamek"].inputs["Emission Strength"].default_value = 16.0 * lamp * fl
        self.m["panek"].inputs["Emission Strength"].default_value = 2.0 * pane
        self.flame.scale, self.flame.rotation_euler = (1, 1, fl if lamp > 0.05 else 0.02), (0, lean, 0)
        R = self.root.matrix_world
        for h, (p, q, a) in zip(self.halo, ((V3((-6.28, -1.55, DK + 2.05)), 1.35, 0.42 * bulk), (LAMP + V3((0, 0, 0.09)), 0.40, 0.26 * lamp), (V3((MAST.x - 0.22, MAST.y, DK + 5.25)), 1.7, 0.42 * top), (V3((0, -3.2, 5.0)), 15.0, 0.13 * min(red, 1.6)))):
            p = R @ p
            h(p + (V3(cam) - p).normalized() * (0.05 if q < 5 else -2), cam, q, a)


# ---------------------------------------------------------------- the boat she lowers. Bow along +Y, water at z = 0
class Jol:
    L = 6.3
    ROW = (-0.95, 0.30)                                         # where the two pairs sit

    def __init__(self, m, name="jol"):
        r = self.root = H.empty(name)
        f = lambda u, v, g=0.0: self.at(u, (2 * v - 1) * (PI / 2), g)    # noqa: E731
        for g in (0.0, -0.030):
            K.sheet("j_shell", lambda u, v, g=g: tuple(np.array([self.at(a, (2 * b - 1) * (PI / 2), g) for a, b in zip(u, v)]).T), 60, 34, m["oak"], r)
        E.tubes("j_strake", [np.array([self.at(u, a, 0.008) for u in np.linspace(0.0, 1.0, 40)]) for a in (-1.25, -1.0, -0.72, 0.72, 1.0, 1.25)], 0.013, m["oak"], r, 5)
        E.tubes("j_gun", [np.array([self.at(u, s * PI / 2, 0.0) for u in np.linspace(0.0, 1.0, 50)]) for s in (-1, 1)], 0.034, m["spar"], r, 8)
        a = np.linspace(-PI / 2, PI / 2, 19)
        E.solid("j_transom", [self.at(0.0, q, 0.0) for q in a], [tuple(range(19))], m["oak"], r, False).modifiers.new("t", "SOLIDIFY").thickness = 0.05
        for y in (*self.ROW, 1.55, -2.35):
            w = self.half(y) * 0.97
            bx("j_thwart", (0, y, 0.365), (2 * w, 0.26, 0.040), m["spar"], r, 0.008)
        for x in np.arange(-0.42, 0.43, 0.168):
            bx("j_floor", (x, -0.2, 0.020), (0.150, 4.4, 0.022), m["spar"], r, 0.004)
        self.oars = []
        for k in range(4):
            o = H.empty(f"{name}_oar{k}", r)
            D.loft("j_loom", [[(C(t) * q, y, S(t) * q) for t in [2 * PI * i / 10 for i in range(10)]] for y, q in ((-0.95, 0.018), (-0.72, 0.019), (-0.70, 0.030), (0.0, 0.031), (1.9, 0.024))], m["spar"], o)
            D.loft("j_blade", [[(C(t) * w, y, S(t) * h) for t in [2 * PI * i / 12 for i in range(12)]] for y, w, h in ((1.75, 0.024, 0.024), (2.0, 0.060, 0.012), (2.5, 0.078, 0.009), (2.62, 0.066, 0.007))], m["spar"], o)
            self.oars.append(o)
            s, y = (-1, 1)[k % 2], self.ROW[k // 2] - 0.42
            p = V3((s * self.half(y), y, self.rz((y + self.L / 2) / self.L) + 0.02))
            for d in (-0.05, 0.05):
                bx("j_pin", (p.x, p.y + d, p.z + 0.05), (0.022, 0.022, 0.13), m["tar"], r, 0.004)

    def rz(self, u):
        return 0.60 + 0.34 * max(0.0, u - 0.55) ** 1.5 * 2.2 + 0.10 * max(0.0, 0.35 - u)

    def hb(self, u):
        return 0.80 * (0.70 + 0.30 * S(min(1, u / 0.42) * PI / 2)) if u < 0.42 else 0.80 * math.sqrt(max(0.0, 1 - ((u - 0.42) / 0.581) ** 2.3))

    def half(self, y):
        return self.hb((y + self.L / 2) / self.L)

    def at(self, u, a, g=0.0):
        h, zr = self.hb(u) + g, self.rz(u)
        zk = -0.16 + 0.30 * max(0.0, (u - 0.78) / 0.22) ** 2
        return (h * math.copysign(abs(S(a)) ** 0.75, a), self.L * (u - 0.5) + 0.10 * max(0.0, u - 0.9) * 10 * (1 - abs(a) * 0.3), zr - (zr - zk + g) * abs(C(a)) ** 0.62)

    def oar(self, k, ph, ship=0.0):
        """ph: where in the stroke (radians). ship: 1 = the blade is held up, out of the water. Returns the place and direction of the handle."""
        s, y = (-1, 1)[k % 2], self.ROW[k // 2] - 0.42
        p = V3((s * self.half(y), y, self.rz((y + self.L / 2) / self.L) + 0.055))
        sw, dip = 0.42 * C(ph) * (1 - ship), (0.115 + 0.13 * max(-0.35, S(ph))) * (1 - ship) - 0.05 * ship
        d = V3((s * C(sw), S(sw) * 1.0, -dip * 1.35)).normalized()
        zz = d.cross(V3((0, 0, 1))).normalized().cross(d)
        M = Matrix((d.cross(zz), d, zz)).transposed().to_4x4()
        self.oars[k].matrix_local = tr(p) @ M
        return self.oars[k].matrix_local @ V3((0, -0.86, 0)), d


class Rowers:
    """Four people who pull the oars and never look up."""

    def __init__(self, m):
        mm = dict(m, skinm=m["skingh"], hair=m["greyb"])
        self.p = []
        for k, (hat, hm, hr, bd) in enumerate((("toque", "knitg", "grey", 0.9), ("felt", "felt2", "grey", 0.6), ("felt", "felt", "grey", 1.0), ("toque", "toque", "grey", 0.4))):
            g = W.Logger(dict(mm, grey=m["greyb"]), f"row{k}", 1.06, coat="crew", pants="pants2", hat=hat, hatm=hm, hair="grey", beard=bd, seed=20 + k, hairs=1500)
            self.p.append(g)

    def pose(self, J, X, t, rate=2.3, ship=0.0, k0=0):
        """J: the boat, X: where it lies."""
        for k, g in enumerate(self.p):
            ph = t * rate + 0.05 * k
            at, d = J.oar(k, ph, ship)
            s, y = (-1, 1)[k % 2], J.ROW[k // 2]
            lean = (0.10 - 0.30 * C(ph)) * (1 - ship) + 0.12 * ship
            Q_ = X @ tr((s * 0.27, y, 0.0))
            R = X.to_3x3()
            hs = []
            for i, off in enumerate((-0.10, 0.10)):
                p, a = X @ (at + d * s * off * (1 if i else 1) * s), R @ d
                hs.append(U.fist(p, a * (1 if s > 0 else -1), R @ V3((0, 1.0, 0.35)), (-1, 1)[i]))
            g.pose(Q_, drop=0.36, lean=-lean * 0.9, feet=((-0.10, -0.52, 0.03, 0.10), (0.10, -0.52, 0.03, 0.10)), nod=0.34 + 0.05 * S(ph), turn=0.04 * S(k * 3), hands=hs)
            for h in g.hands:
                h.set([0.92] * 4, 0.55)

    def hide(self):
        for g in self.p:
            g.hide()


# ---------------------------------------------------------------- the man who holds out the letters, and me
def _barnacles(name, spots, m, par, seed=3):
    r = random.Random(seed)
    v, f = [], []
    for p, n, q in spots:
        n = V3(n).normalized()
        a = n.orthogonal().normalized()
        b = n.cross(a)
        k0 = len(v)
        for rr, h in ((1.0, -0.2), (0.86, 0.35), (0.50, 0.85), (0.34, 0.80), (0.22, 0.30)):
            for i in range(9):
                t = 2 * PI * i / 9
                w = q * rr * (1 + 0.14 * r.uniform(-1, 1))
                v.append(tuple(V3(p) + a * C(t) * w + b * S(t) * w + n * h * q))
        for j in range(4):
            for i in range(9):
                f.append((k0 + 9 * j + i, k0 + 9 * j + (i + 1) % 9, k0 + 9 * j + 9 + (i + 1) % 9, k0 + 9 * j + 9 + i))
        f.append(tuple(k0 + 36 + i for i in range(9)))
    return E.solid(name, v, f, m, par, True)


def _mouth(g):
    face = next(o for o in g.head.children if o.name.startswith("h_face"))
    if face.data.shape_keys is None:
        face.shape_key_add(name="Basis")
    return Q.speech(g.head, g.hc)


def captain(m):
    """Three hundred years at sea: a wide black hat, a long grey beard, a blue coat with brass buttons, barnacles."""
    mm = dict(m, skinm=m["skingh"], grey=m["greyb"], band=m["brass"])
    g = W.Logger(mm, "cap", 1.13, coat="navy", pants="pants2", hat="felt", hatm="tar", hair="grey", beard=1.0, seed=9, hairs=7000)
    hc = g.hc
    for o in list(g.root.children_recursive):
        if o.name.startswith(("l_hat", "l_brim", "l_pocket", "l_collar")):
            bpy.data.objects.remove(o)
    hat = H.empty("l_hatg", g.head)                             # pushed back, so that his eyes can be seen
    hat.matrix_local = tr(hc + V3((0, 0.006, 0.012))) @ rot(-0.20, 4, "X") @ tr(-hc)
    ring = lambda a, b, z, w=0.0, n=72: [tuple(hc + V3((C(t) * a, 0.004 + S(t) * b, z + w * S(3 * t + 0.7) + 0.016 * S(t)))) for t in [2 * PI * i / n for i in range(n)]]    # noqa: E731
    D.loft("l_hat3", [ring(0.093, 0.113, 0.046), ring(0.093, 0.113, 0.060), ring(0.088, 0.106, 0.110), ring(0.079, 0.095, 0.170), ring(0.071, 0.085, 0.222, 0.004), ring(0.064, 0.077, 0.232, 0.004), ring(0.030, 0.036, 0.222, 0.004)], m["tar"], hat)
    D.loft("l_brim3", [ring(0.092 + q, 0.112 + q, 0.050 + z, w) for q, z, w in ((0.0, 0.0, 0.0), (0.020, 0.004, 0.001), (0.060, 0.001, 0.004), (0.092, -0.008, 0.008), (0.096, -0.010, 0.008))], m["tar"], hat, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    D.loft("l_band3", [ring(0.0965, 0.1165, 0.054), ring(0.0950, 0.1150, 0.082)], m["navy"], hat, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
    for x, z, w, h in ((-0.021, 0, 0.006, 0.040), (0.021, 0, 0.006, 0.040), (0, 0.017, 0.044, 0.006), (0, -0.017, 0.044, 0.006)):
        bx("l_buckle", tuple(hc + V3((x, -0.1165, 0.052 + z))), (w, 0.006, h), m["brass"], hat, 0.001)
    rows = []                                                   # a wide linen collar, once white
    for q, z in ((0.0, 1.345), (0.012, 1.352), (0.050, 1.325), (0.095, 1.268), (0.125, 1.205), (0.127, 1.200)):
        rows.append([(C(t) * (0.066 + q * 1.18), 0.004 + S(t) * (0.062 + q * 0.80), z - 0.010 * S(9 * t) * (q / 0.127) ** 2 - 0.030 * (q / 0.127) * abs(C(t)) ** 2 * -0.6) for t in [math.radians(-90 + 7 + 346 * i / 90) for i in range(91)]])
    D.loft("l_linen", rows, m["paper2"], g.root, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    r = random.Random(6)
    sp = []
    for _ in range(26):
        t, q = r.uniform(2.4, 4.2), r.uniform(0.015, 0.085)
        sp.append((hc + V3((C(t) * (0.092 + q), 0.004 + S(t) * (0.112 + q), 0.056 + 0.016 * S(t))), (0, 0, 1), r.uniform(0.004, 0.010)))
    _barnacles("l_barn", sp, m["barnacle"], hat)
    sp = [(V3((-0.150 + r.uniform(-0.035, 0.035), r.uniform(-0.05, 0.05), 1.268 + r.uniform(-0.012, 0.010))), (-0.5, 0, 1), r.uniform(0.005, 0.012)) for _ in range(24)]
    _barnacles("l_barn", sp, m["barnacle"], g.root)
    g.mouth = _mouth(g)
    return g


def sailor(m):
    """Me: orange oilskins and a knitted cap."""
    mm = dict(m, skinm=m["skinme"], band=m["blackm"])
    g = W.Logger(mm, "sail", 1.10, coat="oil", pants="oil", hat="toque", hatm="toque", hair="brown", beard=0.35, seed=4, hairs=5000)
    g.mouth = _mouth(g)
    return g


# ---------------------------------------------------------------- the letters
def letter(m, name, lines, kind="old", seed=1):
    """An envelope in the XY plane, the address on +Z. lines: (text, x, y, size)."""
    g = H.empty(name)
    r = random.Random(seed)
    w, h = (0.205, 0.135) if kind == "old" else (0.220, 0.112)
    pm = m["white"] if kind == "new" else m["paper" if seed % 2 else "paper2"]
    n = 0.0016 if kind == "old" else 0.0004
    ed = lambda q, k: n * noise.noise((q * 38 + seed * 5, k * 9.0, 0))    # noqa: E731
    f = lambda u, v, z=0.0: ((u - 0.5) * w + np.where((u < 0.001) | (u > 0.999), np.array([ed(b, 1 + a) for a, b in zip(u, v)]), 0), (v - 0.5) * h + np.where((v < 0.001) | (v > 0.999), np.array([ed(a, 3 + b) for a, b in zip(u, v)]), 0),    # noqa: E731
                             z + 0.0022 * np.sin(u * 5 + seed) * np.sin(v * 4 + seed) * (1 if kind == "old" else 0.4))
    K.sheet("e_top", lambda u, v: f(u, v, 0.0011), 24, 16, pm, g), K.sheet("e_bot", lambda u, v: f(u, v, -0.0011), 24, 16, pm, g).data.flip_normals()
    E.tubes("e_edge", [np.stack(f(np.array(a), np.array(b), 0.0), 1) for a, b in ((np.linspace(0, 1, 24), np.zeros(24)), (np.linspace(0, 1, 24), np.ones(24)), (np.zeros(16), np.linspace(0, 1, 16)), (np.ones(16), np.linspace(0, 1, 16)))], 0.0012, pm, g, 5)
    for k, (tx, x, y, sz) in enumerate(lines):
        ink("e_ink", tx, sz, m["inkold"] if kind == "old" else m["inkme"], (x, y, 0.0037 if kind == "old" else 0.0024), (0, 0, r.uniform(-0.02, 0.02) if kind == "old" else 0.0), g, OLDHAND if kind == "old" else MYHAND, 0.016 if kind == "old" else 0.026)
    if kind == "new":                                           # airmail stripes and a stamp
        q = 0.011
        for i in range(20):
            for y in (-1, 1):
                x = -w / 2 + w * (i + 0.5) / 20
                bx("e_strip", (x, y * (h / 2 - 0.0032), 0.0017), (w / 20 * 0.56, 0.0050, 0.0006), m["redp" if i % 2 else "blue"], g, 0.0, (0, 0, 0))
        bx("e_stamp", (w / 2 - 0.026, h / 2 - 0.026, 0.0021), (0.026, 0.031, 0.0006), m["whitep"], g, 0.0), bx("e_stampi", (w / 2 - 0.026, h / 2 - 0.026, 0.0025), (0.021, 0.026, 0.0005), m["blue"], g, 0.0)
        K.disc("e_stamps", 0.0062, m["whitep"], g, 0, 0.0003).location = (w / 2 - 0.026, h / 2 - 0.022, 0.0028)
    else:                                                       # a seal on the back shows as a bump at the edge, a stain on the front
        K.disc("e_seal", 0.013, m["wax"], g, -0.0042, -0.0012, 18).location = (0.004, -0.004, 0)
    return g


NAMES = ((("To my wife", -0.020, 0.034, 0.0165), ("Grietje Jans", 0.0, 0.004, 0.0215), ("Amsterdam", 0.018, -0.034, 0.0180)), (("Widow Claes", -0.010, 0.022, 0.0205), ("Herring Lane, Hoorn", 0.0, -0.020, 0.0150)),
         (("Pieter de Graaf", 0.0, 0.026, 0.0200), ("The Old Fish Gate", 0.0, -0.006, 0.0150), ("Delft", 0.030, -0.040, 0.0180)), (("My little Anna", 0.0, 0.020, 0.0205), ("Weavers Alley, Leiden", 0.0, -0.022, 0.0140)))
MOM = (("Mom", -0.040, 0.012, 0.0330), ("14 Harbor Street", -0.004, -0.022, 0.0165))


class Bundle:
    """Many letters under one string. The top one can be read. Origin: the middle of the stack."""

    def __init__(self, m, name="bundle", n=13):
        g = self.root = H.empty(name)
        r = random.Random(3)
        for i in range(n):
            q = letter(m, f"{name}{i}", NAMES[0] if i == n - 1 else (), "old", 2 + i)
            q.parent = g
            q.matrix_local = tr((r.uniform(-0.006, 0.006), r.uniform(-0.005, 0.005), (i - (n - 1) / 2) * 0.0050)) @ rot(r.uniform(-0.05, 0.05) * (i < n - 1), 4, "Z")
        self.h = h = n * 0.0050 / 2 + 0.002
        a, b = 0.1035, 0.0690
        for x, y in ((1, 0), (0, 1)):
            w = a if x else b
            P = [V3((w * c * x, w * c * y, z)) for c, z in ((-0.92, h), (0, h + 0.0012), (0.92, h), (1.02, 0.0), (0.92, -h), (0, -h - 0.001), (-0.92, -h), (-1.02, 0), (-0.92, h))]
            off = V3((0, 0.040, 0)) if x else V3((-0.062, 0, 0))
            E.tubes("e_string", [np.array([tuple(p + off) for p in P])], 0.0014, m["string"], g, 6)
        k = V3((-0.062, 0.040, h + 0.002))
        E.tubes("e_string", [np.array([tuple(k + V3((s * 0.016 * S(q), 0.010 * S(2 * q), 0.003 * S(q)))) for q in np.linspace(0, PI, 14)]) for s in (-1, 1)] + [np.array([tuple(k), tuple(k + V3((s * 0.012, -0.018, 0.001))), tuple(k + V3((s * 0.017, -0.034, -0.001)))]) for s in (-1, 1)], 0.0013, m["string"], g, 6)

    def set(self, M=None):
        self.root.matrix_world = M if M is not None else tr((0, -700, -90))


def page(m):
    """The letter itself."""
    g = H.empty("page")
    f = lambda u, v, z=0.0: ((u - 0.5) * 0.150, (v - 0.5) * 0.205, z + 0.0055 * np.exp(-((v - 0.66) / 0.018) ** 2) * -0.4 + 0.006 * np.cos((u - 0.5) * 2.4) - 0.006 + 0.0025 * np.exp(-((v - 0.33) / 0.018) ** 2))    # noqa: E731
    K.sheet("e_page", lambda u, v: f(u, v), 30, 60, m["white"], g, 0.0004)
    for k, (tx, x, y, sz) in enumerate((("Dear Mom,", -0.022, 0.066, 0.0215), ("Don't worry.", -0.004, 0.030, 0.0200), ("We'll be around", 0.0, -0.006, 0.0185), ("the Cape any day now.", 0.0, -0.034, 0.0170))):
        ink("e_ink", tx, sz, m["inkme"], (x, y, 0.0036), (0, 0, 0), g, MYHAND, 0.024)
    return g


def grave(m):
    """A slab in the grass with the name that was on the first letter."""
    g = H.empty("grave")
    rows = []
    for y, k in ((-0.07, 0.99), (-0.055, 1.0), (0.055, 1.0), (0.07, 0.99)):
        ring = [(-0.36 * k, y, -0.3), (0.36 * k, y, -0.3)] + [(0.36 * k * C(a), y, 0.72 + 0.24 * k * S(a)) for a in np.linspace(0, PI, 25)]
        rows.append([(x + 0.006 * noise.noise((x * 6, z * 6, y)), yy + 0.008 * noise.noise((x * 5, z * 5, 9)), z) for x, yy, z in ring])
    D.loft("g_slab", rows, m["stone"], g)
    for tx, z, s, fo in (("GRIETJE", 0.700, 0.135, None), ("JANS", 0.555, 0.135, None), ("1612 - 1689", 0.400, 0.098, None)):
        K.text("g_cut", tx, s, m["cut"], (0, -0.0760, z), (PI / 2, 0, 0), g, 0.0008, str(FONTS / "Lora-Bold.ttf"))
    rng = random.Random(3)
    K.sheet("g_turf", lambda u, v: (-3 + 6 * u, -1.6 + 9 * v, 0.03 * nz(np.stack([u * 9, v * 12], 1), 1.0, 2)), 60, 60, m["turf"], g)
    L = []
    for _ in range(5200):
        x, y = rng.uniform(-1.7, 1.7), rng.uniform(-1.1, 3.0)
        if abs(x) < 0.38 and abs(y) < 0.09:
            continue
        h, a = rng.uniform(0.04, 0.15) * (1.5 if abs(y) < 0.2 and abs(x) < 0.5 else 1), rng.uniform(0, 6.28)
        L.append(np.array([(x, y, -0.01), (x + 0.012 * C(a), y + 0.012 * S(a), h * 0.6), (x + 0.04 * C(a), y + 0.04 * S(a), h)]))
    E.tubes("g_grass", L, 0.0022, m["turf"], g, 3)
    for x, y, a in ((-1.25, 1.6, 0.06), (1.15, 2.0, -0.08), (0.25, 2.9, 0.03)):
        D.loft("g_far", [[(x + q[0] * 0.8 + 0.1 * a * q[2], y + yy, q[2] * 0.9) for q in rows[0]] for yy in (-0.06, 0.06)], m["stone"], g)
    return g


# ---------------------------------------------------------------- the Cape, and somebody else's ship
def cape(m):
    """The rock she never gets round. In a small world: one metre is eight."""
    g = H.empty("cape")

    def top(x):
        return np.interp(x, (-9, -6.4, -5.2, -4.0, -2.4, -1.2, 0.2, 2.5, 9), (0.0, 0.0, 0.75, 1.35, 2.35, 2.9, 3.05, 3.7, 4.4))

    def f(u, v):
        x = -9 + 18 * u
        h = top(x)
        n = nz(np.stack([x * 1.2, v * 3.2], 1), 1.0, 5) + 0.5 * nz(np.stack([x * 3.6, v * 9], 1), 1.0, 8)
        return x + 0.10 * n, 1.9 * v ** 0.8 * (h > 0.02) - 0.45 * n, -0.05 + h * v ** 0.85 + 0.12 * n * v * (h > 0.02)
    K.sheet("k_cliff", f, 240, 60, m["cliff"], g)
    return g


class Liner:
    """A modern bow in the fog: mostly two lights."""

    def __init__(self, m):
        g = self.root = H.empty("liner")
        rows = lambda s: (lambda u, v: (-30 + 34 * u + 1.8 * v * np.clip((u - 0.8) / 0.2, 0, 1), s * (4.4 * np.sqrt(np.clip(1 - np.clip((u - 0.62) / 0.38, 0, 1) ** 2.2, 0, 1)) * (0.75 + 0.25 * v) + 0.02), -0.5 + 6.6 * v + 1.2 * v * np.clip((u - 0.8) / 0.2, 0, 1)))    # noqa: E731
        for s in (-1, 1):
            K.sheet("o_hull", rows(s), 70, 10, m["paint"], g)
        bx("o_house", (-20, 0, 9.0), (7.0, 7.4, 7.5), m["steelw"], g, 0.1)
        for z in (8.2, 10.6):
            for k in range(6):
                bx("o_win", (-16.47, -2.9 + 1.16 * k, z), (0.06, 0.62, 0.50), m["far1"], g, 0.0)
        D.tube("o_mast", [V3((-6, 0, 5)), V3((-6, 0, 9)), V3((-6, 0, 13.0))], 0.16, m["steelw"], g)
        self.pts = (V3((-6, 0, 13.0)), V3((-17.5, 0, 15.0)), V3((-15.5, 4.2, 8.2)))
        for p, mt in zip(self.pts, ("far1", "far1", "farg")):
            D.loft("o_lamp", [[tuple(p + V3((C(t) * q, S(t) * q, z))) for t in [2 * PI * i / 12 for i in range(12)]] for z, q in ((-0.14, 0.05), (-0.08, 0.13), (0.08, 0.13), (0.14, 0.05))], m[mt], g)
        self.halo = [HU.halo(f"o_h{k}", c) for k, c in enumerate(((1.0, 0.93, 0.78), (1.0, 0.93, 0.78), (0.18, 1.0, 0.45)))]

    def set(self, M=None, cam=None, k=1.0):
        self.root.matrix_world = M if M is not None else tr((0, -800, -150))
        for h, p, q in zip(self.halo, self.pts, (2.3, 2.3, 1.9)):
            if M is None:
                h((0, -800, -150), (0, 0, 0), 1, 0)
            else:
                p = M @ p
                h(p + (V3(cam) - p).normalized() * 0.5, cam, q, 0.85 * k)

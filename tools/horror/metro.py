"""A metro at night (Nightmare Minutes EP29): one car, painted green or left as bare aluminium, with doors that slide; the people who ride in it; a tiled
station with stairs, and one of raw concrete that was never opened. The rails run along Y in the middle of the car (x = 0), trains go towards -Y, the
platform is on the +X side, floor and platform are z = 0. The tiled station is at X = 0, the raw one at X = KY, the empty tunnel at X = TX."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import rider as R  # noqa: E402
import station as Q  # noqa: E402
import timber as W  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot, V3 = Matrix.Translation, Matrix.Rotation, Vector
FAR = tr((0, 0, -400))
KY, TX = 100.0, 200.0
HW, LN, DW, DH = 1.40, 8.0, 1.30, 1.95                          # half width, half length, door
DOORS = (-5.2, 0.0, 5.2)
PITCH = 16.55                                                   # from one car to the next
EDGE, BACK, SOFFIT = 1.52, 6.8, 3.05                            # platform edge, back wall, ceiling
FONT = HERE.parents[1] / "assets/fonts/Inter-Black.otf"
fam, ease = W.fam, W.ease


def bx(name, c, s, m, par=None, bevel=0.004, rt=(0, 0, 0)):
    o = V.box(name, c, s, m, bevel, rt)
    o.parent = par
    return o


def words(name, s, size, m, par, at, rt=(PI / 2, 0, 0), font=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = s, size, "CENTER", "CENTER", 0.0006
    cu.font = bpy.data.fonts.load(str(font or FONT), check_existing=True)
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler = par, at, rt
    return o


def tile(name, col, col2, grout, w, h, rough=0.25, gap=0.005):
    """Glazed tiles on a wall: x + y runs along it, z is up."""
    m = D.mat(name, col, rough, col2, 1.3, 0.0)
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src, L = bs.links[0].from_socket, nt.links.new
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    sp, ad, cb, br, mx = (nt.nodes.new("ShaderNode" + k) for k in ("SeparateXYZ", "Math", "CombineXYZ", "TexBrick", "Mix"))
    L(tc.outputs["Object"], sp.inputs[0]), L(sp.outputs["X"], ad.inputs[0]), L(sp.outputs["Y"], ad.inputs[1]), L(ad.outputs[0], cb.inputs[0]), L(sp.outputs["Z"], cb.inputs[1]), L(cb.outputs[0], br.inputs["Vector"])
    br.offset = 0.0
    for k, v in (("Scale", 1.0), ("Brick Width", w), ("Row Height", h), ("Mortar Size", gap), ("Mortar Smooth", 0.2)):
        br.inputs[k].default_value = v
    g = [a / max(b, 1e-3) for a, b in zip(grout, col)]
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (1, 1, 1, 1), (0.86, 0.88, 0.87, 1), (*g, 1)
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    ia, ib = [i for i in mx.inputs if i.type == "RGBA"]
    L(src, ia), L(br.outputs["Color"], ib), L([o for o in mx.outputs if o.type == "RGBA"][0], bs)
    return m


def mats():
    m = W.mats()
    R.mats(m)
    a = lambda q, k=0.018, most=1.0: BI.air(q, k, most)    # noqa: E731
    met = BI._metal
    m.update(
        alu=met(D.mat("t_alu", (0.70, 0.72, 0.74), 0.30, (0.56, 0.58, 0.60), 7, 0.06), 0.88), green=D.mat("t_green", (0.030, 0.165, 0.072), 0.30, (0.022, 0.125, 0.056), 3, 0.03), cream=D.mat("t_cream", (0.62, 0.55, 0.40), 0.32, (0.54, 0.47, 0.34), 3, 0.03),
        rubber=D.mat("t_rubber", (0.014, 0.014, 0.016), 0.7), under=a(D.mat("t_under", (0.030, 0.029, 0.028), 0.9, (0.018, 0.017, 0.017), 14, 0.5)), chrome=met(D.mat("t_chrome", (0.80, 0.81, 0.82), 0.12, (0.72, 0.73, 0.74), 30), 1.0),
        roof=a(D.mat("t_roof", (0.20, 0.205, 0.21), 0.6, (0.13, 0.133, 0.137), 6, 0.2)), lamw=D.mat("t_lamw", (0.60, 0.61, 0.56), 0.40, (0.54, 0.55, 0.50), 2, 0.02), lamg=D.mat("t_lamg", (0.46, 0.50, 0.50), 0.42, (0.39, 0.43, 0.435), 2, 0.02), ceilw=D.mat("t_ceilw", (0.66, 0.66, 0.62), 0.6),
        lino=D.mat("t_lino", (0.115, 0.105, 0.090), 0.40, (0.075, 0.069, 0.060), 60, 0.1), linog=D.mat("t_linog", (0.090, 0.105, 0.112), 0.40, (0.058, 0.070, 0.076), 60, 0.1), plush=D.mat("t_plush", (0.300, 0.085, 0.035), 0.95, (0.190, 0.050, 0.022), 90, 0.35), plushg=D.mat("t_plushg", (0.080, 0.110, 0.140), 0.95, (0.050, 0.072, 0.095), 90, 0.35),
        strap=D.mat("t_strap", (0.12, 0.065, 0.034), 0.6, (0.075, 0.040, 0.022), 20, 0.2), ring=D.mat("t_ringm", (0.70, 0.66, 0.54), 0.35),
        tile=a(tile("t_tile", (0.50, 0.58, 0.51), (0.43, 0.52, 0.455), (0.20, 0.21, 0.19), 0.15, 0.15, 0.22)), tiled=a(tile("t_tiled", (0.052, 0.125, 0.100), (0.040, 0.100, 0.080), (0.10, 0.11, 0.10), 0.15, 0.15, 0.22)), pave=a(D.mat("t_pave", (0.300, 0.298, 0.282), 0.30, (0.225, 0.223, 0.210), 4, 0.06)),
        brick=a(D.mat("t_brick", (0.300, 0.130, 0.085), 0.92, (0.170, 0.075, 0.052), 9, 0.45)),
        edge=a(D.mat("t_edge", (0.70, 0.68, 0.60), 0.6, (0.56, 0.54, 0.47), 12, 0.1)), slab=a(D.mat("t_slab", (0.42, 0.42, 0.40), 0.85, (0.32, 0.32, 0.30), 3, 0.2)), raw=a(D.mat("t_raw", (0.200, 0.196, 0.188), 0.95, (0.098, 0.096, 0.093), 2.2, 0.7), 0.045), rawd=a(D.mat("t_rawd", (0.115, 0.112, 0.108), 0.95, (0.062, 0.060, 0.058), 3.1, 0.8), 0.045),
        dark=a(D.mat("t_dark", (0.040, 0.039, 0.037), 0.95, (0.022, 0.021, 0.020), 3, 0.6), 0.045), rail=met(D.mat("t_rail", (0.50, 0.49, 0.47), 0.30, (0.34, 0.33, 0.31), 30, 0.1), 0.9), bed=a(D.mat("t_bed", (0.070, 0.062, 0.055), 0.98, (0.034, 0.030, 0.027), 22, 1.0), 0.045), bench=a(D.mat("t_bench", (0.24, 0.125, 0.058), 0.5, (0.17, 0.085, 0.040), 14, 0.2)),
        navyb=a(D.mat("t_navyb", (0.022, 0.045, 0.135), 0.4)), white=a(D.mat("t_white", (0.80, 0.80, 0.76), 0.5)), ink=D.mat("t_ink", (0.012, 0.012, 0.013), 0.8), news=D.mat("t_news", (0.66, 0.62, 0.52), 0.95, (0.58, 0.54, 0.44), 6, 0.05), photo=D.mat("t_photo", (0.16, 0.155, 0.145), 0.9, (0.42, 0.41, 0.38), 28),
        rcoat=D.mat("t_rcoat", (0.048, 0.062, 0.110), 0.95, (0.030, 0.040, 0.074), 160, 0.25), rskirt=D.mat("t_rskirt", (0.060, 0.058, 0.066), 0.95, (0.040, 0.039, 0.045), 160, 0.2), redhat=D.mat("t_redhat", (0.52, 0.026, 0.024), 0.95, (0.38, 0.018, 0.017), 140, 0.3),
        ocoat=D.mat("t_ocoat", (0.165, 0.120, 0.155), 0.95, (0.115, 0.082, 0.108), 150, 0.3), oskirt=D.mat("t_oskirt", (0.075, 0.066, 0.060), 0.95, (0.050, 0.044, 0.040), 150, 0.2), ycoat=D.mat("t_ycoat", (0.330, 0.235, 0.090), 0.95, (0.250, 0.175, 0.064), 140, 0.3), silver=D.mat("t_silver", (0.56, 0.55, 0.53), 0.45, (0.42, 0.41, 0.40), 40), blond=D.mat("t_blond", (0.42, 0.275, 0.115), 0.45, (0.30, 0.19, 0.078), 40), chest=D.mat("t_chest", (0.115, 0.055, 0.026), 0.45, (0.070, 0.033, 0.016), 40),
        tcoat=D.mat("t_tcoat", (0.052, 0.054, 0.060), 0.95, (0.032, 0.033, 0.038), 170, 0.3), tfelt=D.mat("t_tfelt", (0.040, 0.041, 0.046), 0.95, (0.026, 0.026, 0.030), 90, 0.3),
        bag=D.mat("t_bag", (0.085, 0.040, 0.022), 0.35, (0.055, 0.026, 0.015), 16, 0.15), mine=D.mat("t_mine", (0.095, 0.120, 0.105), 0.95, (0.062, 0.080, 0.070), 120, 0.4))
    m["glass"], m["mirror"] = Q.pane("t_glass", 0.07)
    m["tubew"], m["tubewk"] = V.emit("t_tubew", (1.0, 0.80, 0.52), 7.0)
    m["tubec"], m["tubeck"] = V.emit("t_tubec", (0.74, 1.0, 0.95), 8.0)
    m["tubep"], m["tubepk"] = V.emit("t_tubep", (0.90, 1.0, 0.86), 7.0)
    m["head"], m["headk"] = V.emit("t_head", (1.0, 0.93, 0.78), 60.0)
    m["tail"], m["tailk"] = V.emit("t_tail", (1.0, 0.03, 0.015), 14.0)
    m["stair"], m["stairk"] = V.emit("t_stair", (1.0, 0.83, 0.60), 5.0)
    m["passl"], m["passlk"] = V.emit("t_passl", (1.0, 0.70, 0.38), 14.0)
    return m


# ---------------------------------------------------------------- the car
def rounded(y0, y1, z0, z1, r, x, n=6):
    P = []
    for cy, cz, a0 in ((y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180), (y1 - r, z0 + r, 270)):
        P += [V3((x, cy + r * C(math.radians(a0 + 90 * i / n)), cz + r * S(math.radians(a0 + 90 * i / n)))) for i in range(n + 1)]
    return P


class Car:
    """kind "silver": bare metal, cold light. kind "green": paint, warm light. root.location moves it; doors(k): 0 shut, 1 open; light(k); sway(t, k)."""

    def __init__(self, m, kind, sc):
        self.kind, self.m = kind, m
        si = kind == "silver"
        r = self.root = H.empty("car_" + kind)
        self.copy = []                                          # objects the other cars of the train share
        sk, lam, lino, pl, tube = (m["alu"], m["lamg"], m["linog"], m["plushg"], m["tubec"]) if si else (m["green"], m["lamw"], m["lino"], m["plush"], m["tubew"])
        self.leaf, self.straps = [], []
        n0 = set(bpy.data.objects)

        def sheet(x, y0, y1, z0, z1, mt, wave):
            nz = 2 if not wave else int((z1 - z0) / 0.0075)
            amp = 0.0058 if wave else 0
            V.grid("t_skin", 2, nz, lambda u, v: (x + math.copysign(1, x) * amp * np.sin((z0 + (z1 - z0) * v) * 2 * PI / 0.060), y0 + (y1 - y0) * u, z0 + (z1 - z0) * v), mt).parent = r

        def bay(s, y0, y1, wins):
            """A piece of wall between two doors, with windows cut into it."""
            for x, mt, w in ((s * HW, sk, si), (s * (HW - 0.075), lam, False)):
                sheet(x, y0, y1, -0.16 if x == s * HW else 0.0, 0.92, mt, w)
                sheet(x, y0, y1, 1.70, 2.14, m["cream"] if not si and x == s * HW else mt, w and True)
                e = [y0] + [q for a, b in wins for q in (a, b)] + [y1]
                for a, b in zip(e[::2], e[1::2]):
                    sheet(x, a, b, 0.92, 1.70, m["cream"] if not si and x == s * HW else mt, False)
            for a, b in wins:
                for x in (HW + 0.002, HW - 0.077):
                    D.tube("t_seal", rounded(a, b, 0.92, 1.70, 0.075, s * x) + [V3((s * x, b, 1.62))], 0.011, m["rubber"], r)
                for c, z in (((a + b) / 2, 0.92), ((a + b) / 2, 1.70)):
                    bx("t_sill", (s * (HW - 0.0375), c, z), (0.080, b - a, 0.006), m["rubber"], r, 0.001)
                for y in (a, b):
                    bx("t_sill", (s * (HW - 0.0375), y, 1.31), (0.080, 0.006, 0.78), m["rubber"], r, 0.001)
                g = V.grid("t_pane", 2, 2, lambda u, v, a=a, b=b: (np.full_like(u, s * (HW - 0.03)), a + (b - a) * u, 0.92 + 0.78 * v), m["glass"])
                g.parent, g.visible_shadow = r, False
        h = DW / 2
        cuts = [-LN] + [q for d in DOORS for q in (d - h, d + h)] + [LN]
        for a, b in zip(cuts[::2], cuts[1::2]):
            w = b - a
            wins = [(a + 0.42, a + w / 2 - 0.09), (a + w / 2 + 0.09, b - 0.42)] if w > 3 else [(a + 0.36, b - 0.42)] if w > 1.4 else []
            bay(1, a, b, wins)
        k = 7
        step = 2 * (LN - 0.35) / k
        bay(-1, -LN, LN, [(-LN + 0.35 + step * i + 0.09, -LN + 0.35 + step * (i + 1) - 0.09) for i in range(k)])
        for d in DOORS:                                         # two leaves each
            bx("t_lintel", (HW - 0.040, d, 2.045), (0.080, DW, 0.19), m["cream"] if not si else sk, r, 0.004)
            for s in (-1, 1):
                L = H.empty("leaf", r, (HW - 0.040, d + s * h / 2, 0))
                L["y0"], L["s"] = d + s * h / 2, s
                w = h - 0.006
                z0, z1 = 0.95, 1.72
                for c, sz in (((0, 0, z0 / 2 + 0.004), (0.034, w, z0 - 0.008)), ((0, 0, (z1 + DH) / 2), (0.034, w, DH - z1)), ((0, -w / 2 + 0.045, (z0 + z1) / 2), (0.034, 0.090, z1 - z0)), ((0, w / 2 - 0.045, (z0 + z1) / 2), (0.034, 0.090, z1 - z0))):
                    bx("t_leaf", c, sz, sk, L, 0.003)
                bx("t_nose", (0, -s * (w / 2 + 0.001), DH / 2), (0.030, 0.012, DH - 0.02), m["rubber"], L, 0.004)
                g = V.grid("t_dpane", 2, 2, lambda u, v: (0 * u, (u - 0.5) * (w - 0.18), z0 + (z1 - z0) * v), m["glass"])
                g.parent, g.visible_shadow = L, False
                for x in (0.019, -0.019):
                    D.tube("t_dseal", rounded(-w / 2 + 0.088, w / 2 - 0.088, z0 - 0.002, z1 + 0.002, 0.05, x), 0.008, m["rubber"], L).data.materials[0] = m["rubber"]
                self.leaf.append(L)
            bx("t_step", (HW - 0.02, d, 0.004), (0.13, DW, 0.012), m["alu"], r, 0.003)
        # roof, ceiling, floor, ends
        V.grid("t_roof", 26, 2, lambda u, v: (-HW * np.cos(PI * u), -LN + 2 * LN * v, 2.13 + 0.36 * np.sin(PI * u) ** 0.7), sk if si else m["roof"]).parent = r
        V.grid("t_ceil", 26, 2, lambda u, v: (-(HW - 0.075) * np.cos(PI * u), -LN + 2 * LN * v, 2.12 + 0.14 * np.sin(PI * u) ** 0.5), m["ceilw"]).parent = r
        bx("t_floor", (0, 0, -0.03), (2 * HW - 0.02, 2 * LN, 0.06), lino, r, 0.004)
        bx("t_frame", (0, 0, -0.20), (2 * HW - 0.10, 2 * LN - 0.1, 0.28), m["under"], r, 0.02)
        for y in (-5.4, 5.4):                                   # bogies
            bx("t_bogie", (0, y, -0.62), (2.0, 2.5, 0.34), m["under"], r, 0.05)
            for q in (-0.85, 0.85):
                for s in (-1, 1):
                    D.loft("t_wheel", [[(s * 0.72 + dx, y + q + C(a) * rr, -0.67 + S(a) * rr) for a in [2 * PI * i / 30 for i in range(30)]] for dx, rr in ((-0.06, 0.05), (-0.055, 0.40), (0.055, 0.40), (0.06, 0.05))], m["under"], r)
        for y in range(-3, 4, 2):
            bx("t_gear", (0.3 * (-1) ** y, y * 0.9, -0.52), (1.7, 1.1, 0.40), m["under"], r, 0.03)
        for s in (-1, 1):
            y = s * LN
            nose = s < 0
            self._end(m, sk, lam, y, s, si)
        for q in (-0.55, 0.55):                                 # the light strips
            for i in range(11):
                o = bx("t_strip", (q, -7.0 + 1.4 * i, 2.235), (0.13, 1.18, 0.030), tube, r, 0.010)
                o.visible_shadow = o.visible_diffuse = False
        # benches: one long one opposite the doors, short ones between them
        self.seats = []
        n = 27
        for i in range(n):
            y = -LN + 0.62 + (2 * LN - 1.24) * (i + 0.5) / n
            self._pad(pl, -1, y, (2 * LN - 1.24) / n - 0.012)
            self.seats.append((-1, y))
        for a, b in ((-4.35, -0.85), (0.85, 4.35)):
            for i in range(6):
                self._pad(pl, 1, a + (b - a) * (i + 0.5) / 6, (b - a) / 6 - 0.012)
            for y in (a - 0.035, b + 0.035):                    # a screen at the end of the bench
                bx("t_screen", (HW - 0.33, y, 0.62), (0.50, 0.026, 0.80), lam, r, 0.010)
        bx("t_plinth", (-1.10, 0, 0.16), (0.36, 2 * LN - 1.30, 0.32), lam, r, 0.006)
        for a in (-2.6, 2.6):
            bx("t_plinth", (1.10, a, 0.16), (0.36, 3.4, 0.32), lam, r, 0.006)
        # poles and straps
        for d in DOORS:
            for x, y in ((0.62, d - 0.82), (0.62, d + 0.82)):
                D.tube("t_pole", [V3((x, y, 0.0)), V3((x, y, 1.1)), V3((x, y, 2.24))], 0.0165, m["chrome"], r)
        for x in (-0.72, 0.72):
            D.tube("t_rail2", [V3((x, -7.3, 1.93)), V3((x, 0, 1.93)), V3((x, 7.3, 1.93))], 0.0145, m["chrome"], r)
            for y in np.arange(-6.9, 7.0, 0.62):
                if x > 0 and min(abs(y - d) for d in DOORS) < 0.9:
                    continue
                e = H.empty("strap", r, (x, y, 1.93))
                bx("t_strapb", (0, 0, -0.10), (0.005, 0.026, 0.20), m["strap"], e, 0.001)
                D.tube("t_strapr", [V3((0, 0.046 * S(a), -0.246 + 0.046 * C(a))) for a in [2 * PI * i / 20 for i in range(21)]], 0.0062, m["ring"], e)
                self.straps.append((e, y))
            for y in np.arange(-6.5, 6.6, 2.6):
                D.tube("t_drop", [V3((x, y, 1.93)), V3((x, y, 2.10)), V3((x, y, 2.24))], 0.010, m["chrome"], r)
        # a line map over the windows
        for y in (-2.6, 2.6):
            for s in (-1, 1):
                bx("t_map", (s * (HW - 0.082), y, 1.92), (0.006, 1.5, 0.20), m["white"], r, 0.002)
                bx("t_mapl", (s * (HW - 0.087), y, 1.92), (0.004, 1.30, 0.016), m["green"], r, 0.001)
                for i in range(12):
                    bx("t_mapd", (s * (HW - 0.090), y - 0.62 + 0.113 * i, 1.92), (0.004, 0.026, 0.026), m["ink"], r, 0.008)
        self.own = [o for o in bpy.data.objects if o not in n0]
        # light
        self.li = []
        for y in (-5.3, 0.0, 5.3):
            li = bpy.data.lights.new("t_li", "AREA")
            li.shape, li.size, li.size_y, li.color = "RECTANGLE", 1.3, 4.6, (0.74, 1.0, 0.95) if si else (1.0, 0.76, 0.46)
            o = bpy.data.objects.new("t_li", li)
            sc.collection.objects.link(o)
            o.parent, o.location, o.visible_camera, o.visible_glossy = r, (0, y, 2.20), False, False
            self.li.append(o)
        self.more = []

    def _end(self, m, sk, lam, y, s, si):
        """A flat front with round corners: two windows, a door, lamps, the sign above."""
        r = self.root
        out = [(-HW, -0.16), (-HW, 2.13)] + [(-HW * C(PI * u), 2.13 + 0.36 * S(PI * u) ** 0.7) for u in np.linspace(0.04, 0.96, 20)] + [(HW, 2.13), (HW, -0.16)]
        D.loft("t_end", [[(x * k, y + s * d, 1.0 + (z - 1.0) * k) for x, z in out] for d, k in ((-0.002, 1.0), (0.03, 0.997), (0.055, 0.975), (0.058, 0.9), (0.058, 0.02))], sk, r, cap=False)
        bx("t_endin", (0, y - s * 0.06, 1.12), (2 * HW - 0.16, 0.02, 2.26), lam, r, 0.002)
        for x, w in ((-0.86, 0.80), (0.86, 0.80)):
            bx("t_cabw", (x, y + s * 0.058, 1.36), (w, 0.012, 0.74), m["ink"], r, 0.05)
            g = bx("t_cabg", (x, y + s * 0.064, 1.36), (w - 0.05, 0.006, 0.69), m["mirrorb"] if "mirrorb" in m else m["rubber"], r, 0.05)
            g.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.12
        bx("t_cabd", (0, y + s * 0.060, 0.95), (0.74, 0.012, 1.86), sk, r, 0.010)
        bx("t_cabdw", (0, y + s * 0.066, 1.38), (0.46, 0.010, 0.66), m["ink"], r, 0.05)
        bx("t_sign", (0, y + s * 0.066, 2.06), (1.30, 0.014, 0.21), m["ink"], r, 0.012)
        for x in (-0.98, 0.98):
            for z, mt, q in ((0.52, "head" if s < 0 else "under", 0.085), (0.31, "tail" if s > 0 else "under", 0.052)):
                D.loft("t_lampr", [[(x + C(a) * k, y + s * d, z + S(a) * k) for a in [2 * PI * i / 32 for i in range(32)]] for d, k in ((0.055, q + 0.022), (0.080, q + 0.020), (0.082, q + 0.004), (0.066, q))], m["chrome"], r, cap=False)
                o = D.loft("t_lamp", [[(x + C(a) * k, y + s * d, z + S(a) * k) for a in [2 * PI * i / 32 for i in range(32)]] for d, k in ((0.070, q), (0.073, q * 0.6), (0.074, 0.002))], m[mt], r, cap=False)
                o.visible_shadow = o.visible_diffuse = False
        for z in (-0.02,):
            bx("t_bump", (0, y + s * 0.10, z), (1.0, 0.16, 0.12), m["under"], r, 0.03)

    def _pad(self, mt, s, y, w):
        r = self.root
        bx("t_seat", (s * 1.075, y, 0.395), (0.47, w, 0.13), mt, r, 0.035)
        bx("t_back", (s * 1.268, y, 0.70), (0.085, w, 0.46), mt, r, 0.030, (0, s * 0.10, 0))

    def train(self, sc, n=3):
        """The cars behind this one: the same meshes again."""
        for k in range(1, n):
            q = H.empty(f"{self.kind}_{k}", self.root, (0, PITCH * k, 0))
            new = {}
            for o in self.own:
                c = o.copy()
                c.name = o.name
                sc.collection.objects.link(c)
                new[o] = c
            for o, c in new.items():
                c.parent = new.get(o.parent, q)
                c.matrix_parent_inverse = o.matrix_parent_inverse
                self.more.append(c)
        return self

    def doors(self, k):
        for L in self.leaf:
            L.location.y = L["y0"] + L["s"] * k * (DW / 2 - 0.025)

    def light(self, k, e=62.0):
        for o in self.li:
            o.data.energy = e * k
        (self.m["tubeck"] if self.kind == "silver" else self.m["tubewk"]).inputs["Emission Strength"].default_value = 8.0 * k

    def sway(self, t, k):
        for e, y in self.straps:
            e.rotation_euler = (0.10 * k * S(5.1 * t + y), 0.13 * k * S(3.7 * t + 0.6 * y), 0)

    def put(self, x=0.0, y=0.0, on=True):
        self.root.location = (x, y, 0) if on else (0, 0, -400)


# ---------------------------------------------------------------- where it runs
class Stop:
    """A platform between two tunnels. kind "tile": lights, stairs, a clock. kind "raw": concrete, nothing else."""

    def __init__(self, m, kind, sc, X=0.0):
        self.kind, raw = kind, kind == "raw"
        r = self.root = H.empty("stop_" + kind)
        rng = random.Random(4)
        wall, flo, cei, low = (m["raw"], m["rawd"], m["raw"], m["raw"]) if raw else (m["tile"], m["pave"], m["slab"], m["tiled"])
        Y = 24.0
        w = EDGE - (BACK + 0.0)
        bx("p_floor", ((EDGE + BACK) / 2, 0, -0.10), (-w, 2 * Y, 0.20), flo, r, 0.004)
        bx("p_side", (EDGE + 0.06, 0, -0.65), (0.10, 2 * Y, 0.90), m["raw"], r, 0.004)
        bx("p_edge", (EDGE + 0.055, 0, 0.003), (0.11, 2 * Y, 0.012), m["raw"] if raw else m["edge"], r, 0.002)
        if not raw:
            bx("p_line", (EDGE + 0.62, 0, 0.002), (0.10, 2 * Y, 0.006), m["edge"], r, 0.001)
        bx("p_bed", (-0.3, 0, -1.20), (3.8, 2 * Y + 90, 0.10), m["bed"], r, 0.004)
        for s in (-1, 1):
            bx("p_rail", (s * 0.72, 0, -1.03), (0.065, 2 * Y + 90, 0.13), m["rail"], r, 0.010)
        me = V.box("p_sleeper", (0, 0, 0), (2.3, 0.22, 0.10), m["dark"], 0.01)
        me.parent, me.location = r, (0, -66, -1.13)
        for i in range(1, 220):
            o = me.copy()
            sc.collection.objects.link(o)
            o.parent, o.location = r, (0, -66 + 0.6 * i, -1.13)
        bx("p_far", (-2.16, 0, 1.0), (0.12, 2 * Y, 4.3), wall, r, 0.004)
        bx("p_farlow", (-2.13, 0, -0.55), (0.12, 2 * Y, 1.2), low, r, 0.004)
        bx("p_ceil", ((BACK - 2.2) / 2, 0, SOFFIT + 0.10), (BACK + 2.2, 2 * Y, 0.20), cei, r, 0.004)
        a, b, z = 3.2, 5.8, 2.35                                # where the stairs are, or should be
        for y0, y1 in ((-Y, a), (b, Y)):
            bx("p_back", (BACK + 0.06, (y0 + y1) / 2, 1.5), (0.12, y1 - y0, 3.2), wall, r, 0.004)
            if not raw:
                bx("p_backlow", (BACK + 0.03, (y0 + y1) / 2, 0.375), (0.10, y1 - y0, 0.75), low, r, 0.004)
        bx("p_backtop", (BACK + 0.06, (a + b) / 2, (z + 3.1) / 2), (0.12, b - a, 3.1 - z), wall, r, 0.004)
        for y in (a, b):
            bx("p_jamb", (BACK - 0.01, y, z / 2), (0.16, 0.14, z), m["rawd"] if raw else m["edge"], r, 0.006)
        bx("p_jamb", (BACK - 0.01, (a + b) / 2, z), (0.16, b - a + 0.14, 0.14), m["rawd"] if raw else m["edge"], r, 0.006)
        if raw:
            bx("p_blind", (BACK + 0.09, (a + b) / 2, z / 2), (0.10, b - a, z), m["rawd"], r, 0.004)      # a doorway with a wall in it
            q = V.box("p_brick", (0, 0, 0), (0.10, 0.245, 0.088), m["brick"], 0.008)
            q.parent, q.location = r, (0, 0, -3)
            for j in range(23):
                for i in range(11):
                    y = a + 0.03 + 0.26 * i + (0.13 if j % 2 else 0)
                    if a + 0.10 < y < b - 0.10:
                        o = q.copy()
                        sc.collection.objects.link(o)
                        o.parent, o.location, o.rotation_euler = r, (BACK + 0.030 + 0.010 * rng.random(), y, 0.055 + 0.101 * j), (0, 0, rng.uniform(-0.012, 0.012))
        else:
            for i in range(14):
                bx("p_stair", (BACK + 0.35 + 0.30 * i, (a + b) / 2, 0.08 + 0.165 * i), (0.32, b - a, 0.17), m["edge"], r, 0.006)
            for y in (a - 0.03, b + 0.03):
                bx("p_well", (BACK + 2.4, y, 2.2), (4.7, 0.06, 5.0), wall, r, 0.004)
            bx("p_wellt", (BACK + 2.6, (a + b) / 2, 4.3), (5.0, b - a, 0.06), m["slab"], r, 0.004)
            q = bx("p_welll", (BACK + 1.9, (a + b) / 2, 4.2), (0.14, 1.6, 0.05), m["stair"], r, 0.01)
            q.visible_shadow = q.visible_diffuse = False
        for y in range(-22, 21, 6) if raw else range(-18, 19, 6):   # pillars (the raw ones leave the view out of the door free)
            bx("p_col", (4.6, y, SOFFIT / 2), (0.46, 0.46, SOFFIT), m["raw"] if raw else m["tile"], r, 0.02)
            if not raw:
                bx("p_collow", (4.6, y, 0.375), (0.475, 0.475, 0.75), low, r, 0.02)
        for s in (-1, 1):                                       # the tunnels
            y = s * (Y + 0.1)
            bx("p_port", ((BACK + 1.75) / 2, y, 1.0), (BACK - 1.75, 0.2, 4.4), wall, r, 0.004)
            bx("p_port", (-0.2, y, 2.88), (4.0, 0.2, 0.55), wall, r, 0.004)
            for x in (-2.12, 1.80):
                bx("p_tunw", (x, s * (Y + 22), 0.8), (0.10, 44, 4.1), m["dark"], r, 0.004)
            bx("p_tunt", (-0.16, s * (Y + 22), 2.72), (4.0, 44, 0.10), m["dark"], r, 0.004)
            for i in range(4):
                bx("p_cable", (-2.04, s * (Y + 22), 0.9 + 0.12 * i), (0.05, 44, 0.05), m["under"], r, 0.01)
        self.tube, self.li = [], []
        if not raw:
            for x in (2.75, 5.75):
                for y in np.arange(-22, 22.1, 2.75):
                    o = bx("p_tube", (x, y, SOFFIT - 0.05), (0.075, 1.5, 0.045), m["tubep"], r, 0.02)
                    bx("p_tubeb", (x, y, SOFFIT - 0.012), (0.17, 1.62, 0.03), m["white"], r, 0.006)
                    o.visible_shadow = o.visible_diffuse = False
                    self.tube.append(o)
            for y in (-13.0, -4.4, 4.4, 13.0):
                li = bpy.data.lights.new("p_li", "AREA")
                li.shape, li.size, li.size_y, li.color = "RECTANGLE", 3.6, 8.0, (0.90, 1.0, 0.84)
                o = bpy.data.objects.new("p_li", li)
                sc.collection.objects.link(o)
                o.parent, o.location, o.visible_camera, o.visible_glossy = r, (4.1, y, SOFFIT - 0.09), False, False
                self.li.append(o)
            li = bpy.data.lights.new("p_st", "AREA")
            li.size, li.color, li.energy = 1.4, (1.0, 0.80, 0.55), 60
            o = self.st = bpy.data.objects.new("p_st", li)
            sc.collection.objects.link(o)
            o.parent, o.location, o.visible_camera = r, (BACK + 1.9, 4.5, 4.05), False
            # bench, bin, clock, map
            for y in (-3.0, 9.0):
                for i in range(4):
                    bx("p_bench", (BACK - 0.62 + 0.12 * i, y, 0.45), (0.10, 1.9, 0.035), m["bench"], r, 0.008)
                for i in range(2):
                    bx("p_bench", (BACK - 0.12, y, 0.66 + 0.14 * i), (0.035, 1.9, 0.10), m["bench"], r, 0.008)
                for q in (-0.7, 0.7):
                    bx("p_benchl", (BACK - 0.42, y + q, 0.22), (0.42, 0.05, 0.44), m["under"], r, 0.01)
            for i in range(3):
                bx("p_poster", (-2.09, -9.0 + 9.0 * i, 1.35), (0.02, 1.5, 1.05), (m["navyb"], m["cream"], m["rcoat"])[i], r, 0.004)
            c = self.clock = H.empty("p_clock", r, (3.3, 1.6, 2.45))
            D.loft("p_clockb", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 48 for i in range(48)]] for y, q in ((0.07, 0.01), (0.07, 0.27), (0.06, 0.285), (-0.06, 0.285), (-0.07, 0.27), (-0.062, 0.262))], m["ink"], c, cap=False)
            D.loft("p_clockf", [[(C(a) * q, -0.062, S(a) * q) for a in [2 * PI * i / 48 for i in range(48)]] for q in (0.262, 0.01)], m["white"], c, cap=False)
            for i in range(12):
                a = i * PI / 6
                bx("p_tick", (S(a) * 0.222, -0.066, C(a) * 0.222), (0.013 if i % 3 else 0.022, 0.004, 0.050), m["ink"], c, 0.001, (0, a, 0))
            self.hand = [bx("p_hand", (0, -0.072 - 0.003 * k, 0), (w_, 0.004, 2 * ln), m["ink"], c, 0.001) for k, (w_, ln) in enumerate(((0.024, 0.075), (0.015, 0.105)))]
            for h, ln in zip(self.hand, (0.075, 0.105)):       # turn round their foot
                for v in h.data.vertices:
                    v.co.z += ln * 0.86
            D.tube("p_clockr", [V3((0, 0, 0.27)), V3((0, 0, 0.42)), V3((0, 0, 0.62))], 0.014, m["ink"], c)
            self.time(1, 13)
        else:
            for k in range(26):                                 # rubble, planks and a bucket that somebody left
                x, y = rng.uniform(2.4, 6.4), rng.uniform(-16, 16)
                o = bx("p_rub", (x, y, 0.03), (rng.uniform(0.05, 0.22), rng.uniform(0.05, 0.20), rng.uniform(0.04, 0.10)), m["rawd"], r, 0.01, (rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(0, 3)))
            for k in range(4):
                bx("p_plank", (5.6 + 0.12 * k, -2.6 + 0.2 * k, 0.03 + 0.035 * k), (0.20, 3.2, 0.03), m["bench"], r, 0.004, (0, 0, 0.10 * k - 0.1))
            for y in (-14, -8, -2, 4, 10):                      # iron that waits for a ceiling
                for q in range(5):
                    D.tube("p_iron", [V3((2.4 + 0.8 * q, y, SOFFIT + 0.02)), V3((2.4 + 0.8 * q, y + 0.01, SOFFIT - 0.20)), V3((2.42 + 0.8 * q, y + 0.03, SOFFIT - 0.36))], 0.008, m["bench"], r)
        # the name
        nm = "KYMLINGE" if raw else None
        if nm:
            for y in (-6.0, 5.2):
                bx("p_name", (-2.08, y, 1.42), (0.03, 2.5, 0.42), m["navyb"], r, 0.006)
                words("p_namet", nm, 0.30, m["white"], r, (-2.062, y, 1.42), (PI / 2, 0, PI / 2))
            for y in (-7.0, -0.1):                              # and on the wall across from the doors
                bx("p_name", (BACK - 0.012, y, 1.62), (0.03, 2.7, 0.44), m["navyb"], r, 0.006)
                words("p_namet", nm, 0.32, m["white"], r, (BACK - 0.030, y, 1.62), (PI / 2, 0, -PI / 2))
        r.location = (X, 0, 0)

    def time(self, h, mi):
        self.hand[0].rotation_euler.y = 2 * PI * ((h % 12) + mi / 60) / 12
        self.hand[1].rotation_euler.y = 2 * PI * mi / 60

    def light(self, k, m, e=78.0, lamps=None):
        for i, o in enumerate(self.li):
            o.data.energy = e * (k if lamps is None else lamps[i])
        m["tubepk"].inputs["Emission Strength"].default_value = 7.0 * k


class Tube:
    """The tunnel seen from a moving train: walls that slide by, a lamp now and then."""

    def __init__(self, m, X=TX):
        r = self.root = H.empty("tube", None, (X, 0, 0))
        for x in (-2.12, 2.12):
            bx("u_wall", (x, 0, 0.8), (0.10, 60, 4.1), m["dark"], r, 0.004)
        bx("u_top", (0, 0, 2.75), (4.3, 60, 0.10), m["dark"], r, 0.004)
        bx("u_bed", (0, 0, -1.2), (4.3, 60, 0.10), m["bed"], r, 0.004)
        s = self.slide = H.empty("uslide", r)
        self.lamps = []
        for i in range(-3, 5):
            for x in (-1, 1):
                for q in range(3):
                    bx("u_rib", (x * 2.05, 8.0 * i + 2.67 * q, 0.8), (0.10, 0.30, 4.0), m["under"], s, 0.01)
                o = bx("u_lamp", (x * 2.02, 8.0 * i + 1.3, 1.72), (0.07, 0.30, 0.11), m["passl"], s, 0.02)
                o.visible_shadow = o.visible_diffuse = False

    def run(self, s):
        """s: metres the train has gone."""
        self.slide.location.y = s % 8.0


# ---------------------------------------------------------------- the people
class Lady(R.Girl):
    """A woman in a coat. seat=True sits on a bench 0.45 m high (origin on the floor under her), else stands; walk(M, metres)."""

    def __init__(self, m, name, seat, old, coat, skirt, hair, style, seed, hat=None):
        super().__init__(dict(m, dress=m[skirt], knit=m[coat], hair=m[hair], linen=m[coat]), name, seat, old, style, seed, 0.0016)
        for o in self.short:
            bpy.data.objects.remove(o)
        self.short = []
        for u, f in self.arms:                                  # sleeves of the coat over her arms
            for par, r0, r1, z0, z1 in ((u, 0.062, 0.050, 0.040, -self.A - 0.008), (f, 0.050, 0.044, 0.010, -self.A * 0.90)):
                rs = [[(C(a) * q, S(a) * q * 0.94, z0 + (z1 - z0) * j / 14) for a in [2 * PI * i / 40 for i in range(40)]] for j in range(15) for q in [(r0 + (r1 - r0) * j / 14) * (0.62 if j == 0 and par is u else 1) * (1 + 0.02 * S(j * 2.1 + seed))]]
                D.loft("h_csleeve", rs, m[coat], par, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        z = 0.32 if seat else 0.95
        for k in range(3):                                      # the coat is buttoned
            bx("h_cbut", (0.0, -0.150 if seat else -0.140, z + 0.07 * k), (0.016, 0.010, 0.016), m["ink"], self.root, 0.004)
        rows = []                                               # its front, closed
        prof = [(0.17, 0.165, 0.150), (0.28, 0.150, 0.142), (0.40, 0.160, 0.128), (0.50, 0.130, 0.095), (0.565, 0.065, 0.066)] if seat else [(0.55, 0.305, 0.262), (0.75, 0.256, 0.212), (0.90, 0.200, 0.166), (1.02, 0.166, 0.138), (1.14, 0.170, 0.128), (1.24, 0.150, 0.098), (1.305, 0.066, 0.066)]
        for zz in np.linspace(prof[0][0], prof[-1][0], 34):
            w, d = np.interp(zz, [p[0] for p in prof], [p[1] for p in prof]), np.interp(zz, [p[0] for p in prof], [p[2] for p in prof])
            rows.append([(C(a) * w, (0.020 if seat else 0.0) + S(a) * d, zz) for a in [2 * PI * i / 72 for i in range(72)]])
        D.loft("h_coat", rows, m[coat], self.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
        if seat:                                                # stockings and shoes
            for s in (-1, 1):
                D.tube("h_shin", [V3((s * 0.085, -0.52, -0.02)), V3((s * 0.085, -0.52, -0.20)), V3((s * 0.085, -0.50, -0.40))], 0.036, m["ink"], self.root)
                rs = []
                for y, w, h, zz in ((0.066, 0.018, 0.030, 0.0), (0.050, 0.030, 0.060, 0.0), (0.0, 0.034, 0.064, 0.0), (-0.06, 0.038, 0.044, 0.0), (-0.12, 0.036, 0.034, 0.0), (-0.160, 0.024, 0.026, 0.0), (-0.176, 0.008, 0.014, 0.004)):
                    rs.append([(s * 0.088 + C(a) * w, y - 0.52, -0.448 + zz + max(0, S(a) * 0.5 + 0.5) ** 0.6 * h) for a in [2 * PI * i / 22 for i in range(22)]])
                D.loft("h_shoe", rs, m["shoe"], self.root)
        if hat:
            hc = self.hc                                        # a soft round hat, a little to one side
            rs = [[(C(a) * q * 1.02 + 0.012, 0.010 + S(a) * q * 1.18 + dy, zz + 0.012 * C(a)) for a in [2 * PI * i / 60 for i in range(60)]] for zz, q, dy in ((0.052, 0.084, 0), (0.058, 0.092, 0), (0.072, 0.110, 0.004), (0.094, 0.118, 0.008), (0.118, 0.108, 0.012), (0.136, 0.078, 0.014), (0.146, 0.040, 0.014), (0.149, 0.003, 0.014))]
            D.loft("h_hat", [[tuple(V3(p) + hc) for p in q] for q in rs], m[hat], self.head)
            D.tube("h_hatp", [V3(p) + hc for p in ((0.012, 0.024, 0.146), (0.014, 0.025, 0.156), (0.020, 0.026, 0.166))], 0.0045, m[hat], self.head)

    def sit(self, M, **kw):
        self.pose(M @ tr((0, 0, 0.452)), **kw)

    def walk(self, M, s, **kw):
        self.pose(M, step=s, **kw)

    def hide(self):
        for e in (self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands]):
            e.matrix_world = FAR

    def parts(self):
        return [o for e in (self.root, *[x for a in self.arms for x in a], *[h.root for h in self.hands]) for o in fam(e) if o.type != "EMPTY"]


class Paper:
    """A newspaper, held open by its two edges. Its front page looks along -Y; origin in the middle of the fold."""

    def __init__(self, m, date="MARCH 9, 1968"):
        r = self.root = H.empty("paper")
        for s in (-1, 1):
            V.grid("n_page", 14, 18, lambda u, v: (s * 0.29 * u, 0.055 * (1 - (1 - u) ** 2) * 0.5 - 0.16 * u, 0.42 * (v - 0.5) + 0.006 * np.sin(5 * u + 3 * v)), m["news"]).parent = r
            f = H.empty("n_face", r, (0, 0, 0))
            f.rotation_euler.z = s * math.atan2(-0.130, 0.29)
            for k in range(3):
                for j in range(15 if k != 1 or s < 0 else 7):
                    bx("n_line", (s * (0.045 + 0.082 * k + 0.018), -0.010, (0.055 if s < 0 else 0.085) - 0.0155 * j), (0.070 * (1 if (j * 7 + k) % 5 else 0.6), 0.0016, 0.0042), m["photo"], f, 0.0002)
            if s > 0:
                bx("n_pic", (0.145, -0.010, -0.095), (0.165, 0.0016, 0.105), m["photo"], f, 0.0005)
                words("n_date", date, 0.030, m["ink"], f, (0.148, -0.012, 0.168))
                words("n_head", "NIGHT TRAIN", 0.034, m["ink"], f, (0.148, -0.012, 0.128))
            else:
                words("n_title", "THE EVENING", 0.036, m["ink"], f, (-0.148, -0.012, 0.160))
                words("n_head", "STILL MISSING", 0.030, m["ink"], f, (-0.148, -0.012, 0.100))

    def put(self, M=None):
        self.root.matrix_world = M or FAR


def people(m):
    """Everybody who rides at this hour."""
    p = dict(
        paper=W.Logger(m, "pp", 1.12, "wool2", "pants", "felt", "felt", "brown", 0.0, 3, 4200), cap=W.Logger(m, "pc", 1.10, "wool3", "pants2", "cap", "wool6", "black", 0.5, 5, 4200),
        tall=W.Logger(m, "pt", 1.19, "tcoat", "pants", "felt", "tfelt", "white", 1.0, 9, 6500), man=W.Logger(m, "pm", 1.08, "wool4", "khaki2" if "khaki2" in m else "pants", "cap", "wool1", "red", 0.0, 13, 3600))
    p["red"], p["red2"] = Lady(m, "pr", True, False, "rcoat", "rskirt", "chest", dict(waves=3600), 2, "redhat"), Lady(m, "prs", False, False, "rcoat", "rskirt", "chest", dict(waves=3600), 2, "redhat")
    p["old"], p["old2"] = Lady(m, "po", True, True, "ocoat", "oskirt", "silver", dict(bun=5200), 5), Lady(m, "pos", False, True, "ocoat", "oskirt", "silver", dict(bun=5200), 5)
    p["young"] = Lady(m, "py", False, False, "ycoat", "rskirt", "blond", dict(long=4200), 8)
    return p


SIT = dict(drop=0.288, lean=0.0, feet=((-0.12, -0.42, 0, 0), (0.12, -0.40, 0, 0)), knees=(0.06, 0.06))


def bench(X, y, s=-1, z=0.0):
    """The place of somebody on the bench opposite the doors (s=-1) or next to them (s=1)."""
    return tr((X + s * 1.055, y, z)) @ rot(PI / 2 * -s, 4, "Z")

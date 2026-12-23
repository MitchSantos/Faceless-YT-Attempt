"""An apartment house with one elevator (Nightmare Minutes EP31): the steel cabin with a mirror, a corridor that is every floor from two to ten, the
entrance hall on one, the house from outside, and the people who ride. The cabin stands round (0, 0): the doors are in its +Y side, the mirror in its
-Y side, the buttons to the right of the doors. The corridor lies beyond y = LY, its window is in the wall at y = HY."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import metro as ME  # noqa: E402
import rider as R  # noqa: E402
import station as Q  # noqa: E402
import timber as W  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot, V3 = Matrix.Translation, Matrix.Rotation, Vector
FAR = tr((0, 0, -400))
CX, CY, CZ, DW, DH = 0.86, 0.80, 2.36, 1.04, 2.08              # half width, half depth, height; the doors
LY, HY, HX, HZ = 1.02, 3.35, 4.2, 2.52                          # where the corridor begins and ends; its half length and height
FX = 60.0                                                       # the house from outside stands here
BTN = {n: (0.585 + 0.100 * ((n - 1) % 2), 0.945 + 0.088 * ((n - 1) // 2)) for n in range(1, 11)}      # the buttons: x, z
PY = CY - 0.012                                                 # the face of their plate
bx, words, fam, ease = ME.bx, ME.words, W.fam, W.ease


def mats():
    m = ME.mats()
    q = Q.mats()
    for k in ("kid", "hood", "hoodin", "jean", "snk", "sole", "black", "skin", "hair", "cut", "dark"):
        if k in q and k not in m:
            m[k] = q[k]
    m["dark"] = D.mat("e_dark", (0.004, 0.004, 0.005), 0.9)
    met = BI._metal
    m.update(
        steelw=met(D.mat("e_steelw", (0.62, 0.63, 0.60), 0.36, (0.54, 0.55, 0.52), 60, 0.05), 0.85), steeld=met(D.mat("e_steeld", (0.60, 0.61, 0.60), 0.27, (0.52, 0.53, 0.52), 50, 0.04), 0.92), mir=met(D.mat("e_mir", (0.86, 0.90, 0.88), 0.015), 1.0),
        plate=met(D.mat("e_plate", (0.70, 0.70, 0.67), 0.22, (0.64, 0.64, 0.61), 80), 0.95), panel=D.mat("e_panel", (0.62, 0.58, 0.47), 0.45, (0.56, 0.52, 0.42), 3, 0.03), ter=D.mat("e_ter", (0.36, 0.35, 0.31), 0.30, (0.13, 0.13, 0.12), 95, 0.02),
        walla=D.mat("e_walla", (0.62, 0.60, 0.50), 0.75, (0.55, 0.53, 0.44), 2.2, 0.06), wallb=D.mat("e_wallb", (0.150, 0.265, 0.225), 0.42, (0.115, 0.215, 0.180), 2.6, 0.05), linem=D.mat("e_line", (0.085, 0.150, 0.130), 0.5), num=D.mat("e_num", (0.070, 0.135, 0.115), 0.55, (0.060, 0.115, 0.100), 20),
        aptd=D.mat("e_aptd", (0.255, 0.300, 0.300), 0.35, (0.215, 0.255, 0.255), 4, 0.04), frame=D.mat("e_frame", (0.55, 0.56, 0.52), 0.4), ceilm=D.mat("e_ceil", (0.60, 0.60, 0.55), 0.9, (0.52, 0.52, 0.47), 14, 0.1), hfl=D.mat("e_hfl", (0.31, 0.31, 0.28), 0.26, (0.17, 0.17, 0.155), 90, 0.02),
        btn=met(D.mat("e_btn", (0.78, 0.78, 0.75), 0.25), 0.8), blackp=D.mat("e_blackp", (0.006, 0.007, 0.007), 0.12), orange=D.mat("e_orange", (0.80, 0.225, 0.012), 0.42, (0.72, 0.170, 0.008), 120, 0.35), stalk=D.mat("e_stalk", (0.10, 0.14, 0.03), 0.7),
        net=D.mat("e_net", (0.78, 0.12, 0.018), 0.6), coat=D.mat("e_coat", (0.470, 0.455, 0.400), 0.95, (0.390, 0.375, 0.325), 150, 0.3), skirt=D.mat("e_skirt", (0.080, 0.078, 0.076), 0.95, (0.055, 0.053, 0.052), 150, 0.2), pale=D.mat("e_pale", (0.62, 0.50, 0.42), 0.5, (0.56, 0.435, 0.36), 34, 0.05),
        grey=D.mat("e_grey", (0.105, 0.112, 0.115), 0.95, (0.075, 0.080, 0.083), 150, 0.3), houses=D.mat("e_houses", (0.030, 0.036, 0.044), 0.95, (0.020, 0.024, 0.030), 2, 0.1), face=BI.air(D.mat("e_face", (0.360, 0.345, 0.300), 0.9, (0.270, 0.258, 0.224), 1.2, 0.3), 0.010, 0.9),
        khood=D.mat("e_khood", (0.150, 0.180, 0.200), 0.95, (0.110, 0.135, 0.152), 240, 0.12), mineg=D.mat("e_mineg", (0.120, 0.135, 0.145), 0.95, (0.086, 0.098, 0.106), 120, 0.4), street=D.mat("e_street", (0.055, 0.058, 0.062), 0.45, (0.036, 0.038, 0.042), 8, 0.3), pot=D.mat("e_pot", (0.30, 0.27, 0.22), 0.7, (0.24, 0.215, 0.175), 6, 0.1), leaf=D.mat("e_leaf", (0.045, 0.085, 0.045), 0.5, (0.030, 0.058, 0.030), 8, 0.1), note=D.mat("e_note", (0.70, 0.69, 0.62), 0.8))
    m["black2"] = D.mat("e_black2", (0.016, 0.014, 0.015), 0.38, (0.010, 0.009, 0.010), 40)
    for k, c, e in (("led", (0.74, 1.0, 0.88), 5.0), ("lit", (0.92, 1.0, 0.94), 6.0), ("cab", (0.96, 1.0, 0.92), 5.0), ("tube", (0.88, 1.0, 0.90), 6.0), ("cwin", (1.0, 0.86, 0.62), 1.4), ("redl", (1.0, 0.004, 0.002), 0.8), ("lamps", (1.0, 0.80, 0.52), 22.0), ("fwin", (1.0, 0.84, 0.58), 2.0), ("shaft", (0.62, 0.86, 0.84), 0.10), ("cabo", (0.92, 1.0, 0.95), 9.0)):
        m[k], m[k + "k"] = V.emit("e_" + k, c, e)
    return m


def area(sc, name, p, q, sx, sy, col):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    o.data.shape, o.data.size, o.data.size_y, o.data.color = "RECTANGLE", sx, sy, col
    o.matrix_world = tr(p) @ (V3(q) - V3(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    o.visible_camera = o.visible_glossy = False
    sc.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- the cabin
class Cabin:
    """set(floor, arrow, lit, light, door): the number over the doors, -1/0/1, the buttons that burn, how bright it is, 0 shut .. 1 open."""

    def __init__(self, m, sc):
        self.m = m
        r = self.root = H.empty("cb_root")
        bx("cb_floor", (0, 0, -0.03), (2 * CX, 2 * CY, 0.06), m["ter"], r, 0.0)
        bx("cb_ceil", (0, 0, CZ + 0.03), (2 * CX, 2 * CY, 0.06), m["panel"], r, 0.0)
        for s in (-1, 1):                                       # side walls: three steel panels with dark gaps
            bx("cb_back", (s * (CX + 0.030), 0, CZ / 2), (0.02, 2 * CY + 0.1, CZ), m["blackp"], r, 0.0)
            for k in range(3):
                bx("cb_side", (s * (CX + 0.008), -CY + 2 * CY / 3 * (k + 0.5), CZ / 2 + 0.05), (0.024, 2 * CY / 3 - 0.008, CZ - 0.12), m["steelw"], r, 0.003)
            bx("cb_kick", (s * (CX - 0.004), 0, 0.055), (0.012, 2 * CY, 0.11), m["steeld"], r, 0.002)
            D.tube("cb_rail", [V3((s * (CX - 0.055), y, 0.92)) for y in np.linspace(-CY + 0.12, CY - 0.30, 9)], 0.017, m["chrome"], r)
            for y in (-CY + 0.18, CY - 0.36):
                D.tube("cb_railh", [V3((s * (CX - 0.055), y, 0.92)), V3((s * (CX - 0.030), y, 0.905)), V3((s * CX, y, 0.90))], 0.009, m["chrome"], r)
        bx("cb_backw", (0, -CY - 0.008, 0.46), (2 * CX, 0.024, 0.92), m["steelw"], r, 0.003), bx("cb_backt", (0, -CY - 0.008, 2.23), (2 * CX, 0.024, 0.26), m["steelw"], r, 0.003)
        bx("cb_mir", (0, -CY - 0.004, 1.51), (2 * CX - 0.05, 0.010, 1.16), m["mir"], r, 0.002)
        for z in (0.925, 2.095):
            bx("cb_mirf", (0, -CY + 0.006, z), (2 * CX, 0.014, 0.018), m["chrome"], r, 0.002)
        D.tube("cb_rail", [V3((x, -CY + 0.060, 0.86)) for x in np.linspace(-0.66, 0.66, 9)], 0.017, m["chrome"], r)
        w = (2 * CX - DW) / 2                                   # the front: two returns, the head over the doors
        for s in (-1, 1):
            bx("cb_ret", (s * (DW / 2 + w / 2), CY + 0.010, CZ / 2), (w, 0.030, CZ), m["steelw"], r, 0.003)
        bx("cb_head", (0, CY + 0.010, (DH + CZ) / 2), (DW, 0.030, CZ - DH), m["steelw"], r, 0.003)
        for s in (-1, 1):                                       # light: two long strips
            bx("cb_strip", (s * 0.36, 0, CZ - 0.004), (0.13, 1.16, 0.010), m["cab"], r, 0.002), bx("cb_stripf", (s * 0.36, 0, CZ - 0.001), (0.17, 1.20, 0.008), m["chrome"], r, 0.002)
        # the plate with the buttons
        bx("cb_plate", (0.635, PY + 0.004, 1.22), (0.250, 0.012, 0.92), m["plate"], r, 0.004)
        self.btn, self.ring = {}, {}
        for n, (x, z) in BTN.items():
            e = self.btn[n] = H.empty("cb_b", r, (x, PY, z))
            D.loft("cb_btn", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 36 for i in range(36)]] for y, q in ((0.004, 0.0300), (-0.004, 0.0300), (-0.008, 0.0285), (-0.0095, 0.024), (-0.0095, 0.0005))], m["btn"], e)
            words("cb_no", str(n), 0.030, m["ink"], e, (0, -0.0102, 0))
            self.ring[n] = D.loft("cb_ring", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 36 for i in range(36)]] for y, q in ((-0.0015, 0.0312), (-0.0070, 0.0318), (-0.0070, 0.0372), (-0.0015, 0.0378))], m["lit"], e, cap=False)
        for x, s in ((0.585, "<>"), (0.685, "><")):
            e = H.empty("cb_b", r, (x, PY, 0.845))
            D.loft("cb_btn", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 36 for i in range(36)]] for y, q in ((0.004, 0.0270), (-0.004, 0.0270), (-0.008, 0.0255), (-0.0090, 0.021), (-0.0090, 0.0005))], m["btn"], e)
            words("cb_no", s, 0.022, m["ink"], e, (0, -0.0100, 0))
        for k in range(5):                                      # the loudspeaker
            for j in range(9):
                bx("cb_hole", (0.587 + 0.012 * j, PY - 0.0025, 1.475 + 0.012 * k), (0.0055, 0.002, 0.0055), m["ink"], r, 0.0)
        words("cb_text", "MAX 8 PERSONS  550 KG", 0.0125, m["ink"], r, (0.635, PY - 0.0032, 1.615))
        # the number over the doors
        bx("cb_disp", (0, CY - 0.012, 2.215), (0.330, 0.020, 0.150), m["blackp"], r, 0.006)
        self.no = {n: words("cb_led", str(n), 0.118, m["led"], r, (0.045, CY - 0.024, 2.213)) for n in range(1, 11)}
        self.arrow = {}
        for s in (-1, 1):
            o = E.solid("cb_arrow", [(-0.024, 0, -0.020 * s), (0.024, 0, -0.020 * s), (0, 0, 0.022 * s)], [(0, 1, 2)], m["led"], r, False)
            o.location = (-0.095, CY - 0.0235, 2.213)
            self.arrow[s] = o
        bx("cb_note", (-0.66, CY - 0.0075, 1.50), (0.200, 0.003, 0.275), m["note"], r, 0.0)      # a notice
        words("cb_noteh", "NOTICE", 0.030, m["ink"], r, (-0.66, CY - 0.010, 1.595))
        for k in range(7):
            bx("cb_notel", (-0.665 - 0.008 * (k % 3), CY - 0.010, 1.550 - 0.024 * k), (0.150 - 0.016 * (k % 3), 0.001, 0.006), m["ink"], r, 0.0)
        # the doors: a pair in the cabin, a pair on the landing
        self.leaf = []
        for s in (-1, 1):
            e = H.empty("cb_door", r)
            bx("cb_leaf", (s * DW / 4, CY + 0.055, DH / 2), (DW / 2 - 0.003, 0.030, DH), m["steeld"], e, 0.003)
            bx("cb_leafo", (s * DW / 4, CY + 0.150, DH / 2), (DW / 2 - 0.003, 0.030, DH), m["steeld"], e, 0.003)
            self.leaf.append((s, e))
        bx("cb_sill", (0, CY + 0.10, -0.012), (DW + 0.1, 0.24, 0.024), m["alu"], r, 0.002)
        for y in (CY + 0.055, CY + 0.150):
            bx("cb_slot", (0, y, 0.0005), (DW + 0.1, 0.010, 0.002), m["ink"], r, 0.0)
        for s in (-1, 1):                                       # the shaft beside the gap, and the frame on the landing
            bx("cb_jamb", (s * (DW / 2 + 0.030), CY + 0.195, DH / 2 + 0.02), (0.060, 0.070, DH + 0.04), m["alu"], r, 0.004)
        bx("cb_jamb", (0, CY + 0.195, DH + 0.040), (DW + 0.12, 0.070, 0.080), m["alu"], r, 0.004)
        self.li = [area(sc, "cb_li", (s * 0.36, 0, CZ - 0.02), (s * 0.36, 0, 0), 0.13, 1.1, (0.96, 1.0, 0.90)) for s in (-1, 1)]
        self.set(1)

    def set(self, floor=1, arrow=0, lit=(), light=1.0, door=0.0, press=None):
        for n, o in self.no.items():
            o.hide_render = o.hide_viewport = n != floor
        for s, o in self.arrow.items():
            o.hide_render = o.hide_viewport = s != arrow
        for n, o in self.ring.items():
            o.hide_render = o.hide_viewport = n not in lit
            self.btn[n].location.y = PY + (0.0045 * press[1] if press and press[0] == n else 0.0)
        for s, e in self.leaf:
            e.location.x = s * (DW / 2 - 0.012) * door
        for o in self.li:
            o.data.energy = 15.0 * light
        self.m["cabk"].inputs["Emission Strength"].default_value = 5.0 * light + 0.01

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]


# ---------------------------------------------------------------- the city behind the window
class City:
    """Towers with lit windows. set(k, red): how many windows burn, the one red light."""

    def __init__(self, m, rng, z0=-27.0, y0=22.0):
        self.m = m
        vs, fs, wv, wf = [], [], [], []

        def quad(V_, F_, a, b, c, d):
            i = len(V_)
            V_.extend((a, b, c, d)), F_.append((i, i + 1, i + 2, i + 3))
        for row in range(4):
            y = y0 + 15 * row
            x = -46 - 4 * row
            while x < 46 + 4 * row:
                w, h = rng.uniform(6, 13), rng.uniform(14, 34) + 3 * row
                quad(vs, fs, (x, y, z0), (x + w, y, z0), (x + w, y, z0 + h), (x, y, z0 + h)), quad(vs, fs, (x, y, z0 + h), (x + w, y, z0 + h), (x + w, y + 8, z0 + h), (x, y + 8, z0 + h))
                for s in (x, x + w):
                    quad(vs, fs, (s, y, z0), (s, y + 8, z0), (s, y + 8, z0 + h), (s, y, z0 + h))
                nx, nz = int(w / 1.7), int(h / 2.8)
                for i in range(nx):
                    for j in range(nz):
                        if rng.random() < 0.42:
                            a, b = x + 0.5 + i * 1.7, z0 + 1.0 + j * 2.8
                            quad(wv, wf, (a, y - 0.05, b), (a + 0.9, y - 0.05, b), (a + 0.9, y - 0.05, b + 1.2), (a, y - 0.05, b + 1.2))
                x += w + rng.uniform(1.0, 6.0)
        self.t, self.w = E.solid("ci_tower", vs, fs, m["houses"], None, False), E.solid("ci_win", wv, wf, m["cwin"], None, False)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.30, location=(5.2, 44, 3.4))
        self.r = bpy.context.object
        self.r.name, self.r0 = "ci_red", self.r.location.copy()
        self.r.data.materials.append(m["redl"])
        self.mast = D.tube("ci_mast", [V3((5.2, 44, -8)), V3((5.2, 44, -2)), V3((5.2, 44, 3.2))], 0.10, m["houses"], None)

    def set(self, on=True, k=1.0, red=False, at=None, size=1.0):
        """at: the red light has left its mast."""
        self.r.location, self.r.scale = at or self.r0, (size,) * 3
        for o in (self.t, self.w, self.mast):
            o.hide_render = o.hide_viewport = not on
        self.w.hide_render = self.w.hide_viewport = not on or k < 0.02
        self.m["cwink"].inputs["Emission Strength"].default_value = 1.4 * k
        self.r.hide_render = self.r.hide_viewport = not (on and red)


# ---------------------------------------------------------------- every floor from two to ten
class Hall:
    """set(floor, k): which number is on the wall and what stands about; how bright the tubes are."""

    def __init__(self, m, sc, rng):
        self.m, self.by = m, {}
        r = self.root = H.empty("ha_root")
        bx("ha_floor", (0, (LY + HY) / 2, -0.03), (2 * HX, HY - LY, 0.06), m["hfl"], r, 0.0), bx("ha_ceil", (0, (LY + HY) / 2, HZ + 0.03), (2 * HX, HY - LY, 0.06), m["ceilm"], r, 0.0)

        def wall(x0, x1, y, z0, z1, th=0.10):
            """Green below, cream above, with a dark line between."""
            for a, b, mt in ((z0, min(z1, 1.12), "wallb"), (max(z0, 1.15), z1, "walla")):
                if b > a:
                    bx("ha_wall", ((x0 + x1) / 2, y, (a + b) / 2), (x1 - x0, th, b - a), m[mt], r, 0.0)
            if z0 < 1.12 < z1:
                bx("ha_line", ((x0 + x1) / 2, y, 1.135), (x1 - x0, th + 0.004, 0.030), m["linem"], r, 0.0)
        X0, X1, Z0, Z1 = 0.02, 1.34, 0.95, 2.12                 # the window
        wall(-HX, X0, HY + 0.05, 0, HZ), wall(X1, HX, HY + 0.05, 0, HZ), wall(X0, X1, HY + 0.05, 0, Z0), wall(X0, X1, HY + 0.05, Z1, HZ)
        for z in (Z0, (Z0 + Z1) / 2 + 0.12, Z1):
            bx("ha_win", ((X0 + X1) / 2, HY + 0.02, z), (X1 - X0 + 0.08, 0.07, 0.045), m["frame"], r, 0.004)
        for x in (X0, (X0 + X1) / 2, X1):
            bx("ha_win", (x, HY + 0.02, (Z0 + Z1) / 2), (0.045, 0.066, Z1 - Z0), m["frame"], r, 0.004)
        bx("ha_sill", ((X0 + X1) / 2, HY - 0.04, Z0 - 0.03), (X1 - X0 + 0.16, 0.16, 0.035), m["frame"], r, 0.006)
        for s in (-1, 1):                                       # the side where the elevator is, and the ends
            wall(min(s * (DW / 2 + 0.06), s * HX), max(s * (DW / 2 + 0.06), s * HX), LY - 0.05, 0, HZ), bx("ha_end", (s * HX, (LY + HY) / 2, HZ / 2), (0.1, HY - LY, HZ), m["walla"], r, 0.0)
        bx("ha_over", (0, LY - 0.05, (DH + 0.08 + HZ) / 2), (DW + 0.12, 0.10, HZ - DH - 0.08), m["walla"], r, 0.0)
        bx("ha_skirt", (-HX / 2 + 0.01, HY - 0.006, 0.05), (HX, 0.012, 0.10), m["linem"], r, 0.002), bx("ha_skirt", (HX / 2 + 0.67, HY - 0.006, 0.05), (HX - 1.34, 0.012, 0.10), m["linem"], r, 0.002)
        for x in (-2.35, 2.45):                                 # doors of apartments
            bx("ha_dfr", (x, HY - 0.006, 1.04), (0.98, 0.030, 2.10), m["frame"], r, 0.006), bx("ha_door", (x, HY - 0.020, 1.02), (0.88, 0.036, 2.03), m["aptd"], r, 0.006)
            D.tube("ha_knob", [V3((x + 0.34, HY - 0.04, 1.02)), V3((x + 0.34, HY - 0.085, 1.02)), V3((x + 0.25, HY - 0.090, 1.02))], 0.010, m["chrome"], r)
            bx("ha_eye", (x, HY - 0.042, 1.50), (0.030, 0.010, 0.030), m["chrome"], r, 0.004)
        self.call = bx("ha_call", (0.80, LY + 0.006, 1.12), (0.090, 0.012, 0.170), m["plate"], r, 0.003)
        for z in (1.055, 1.185):
            bx("ha_screw", (0.80, LY + 0.0125, z), (0.007, 0.003, 0.007), m["ink"], r, 0.001)
        e = self.cbtn = H.empty("ha_cb", None, (0.80, LY + 0.012, 1.12))       # a round button, and the ring that says "I heard you"
        D.loft("cb_btn", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 36 for i in range(36)]][::-1] for y, q in ((-0.004, 0.0270), (0.004, 0.0270), (0.008, 0.0255), (0.0095, 0.021), (0.0095, 0.0005))], m["btn"], e)
        self.cring = D.loft("cb_ring", [[(C(a) * q, y, S(a) * q) for a in [2 * PI * i / 36 for i in range(36)]] for y, q in ((0.0015, 0.0282), (0.0070, 0.0288), (0.0070, 0.0336), (0.0015, 0.0342))], m["lit"], e, cap=False)
        self.tubes = []
        for y in (1.75, 2.75):
            self.tubes.append(bx("ha_tube", (0, y, HZ - 0.035), (1.25, 0.050, 0.040), m["tube"], r, 0.012)), bx("ha_tubef", (0, y, HZ - 0.008), (1.34, 0.13, 0.016), m["frame"], r, 0.004)
        for n in range(2, 11):
            q = [words("ha_no", str(n), 0.86, m["num"], r, (-0.72, HY - 0.003, 1.62)), words("ha_f", "F", 0.42, m["num"], r, (-0.72 + (0.42 if n < 10 else 0.64), HY - 0.003, 1.47))]
            self.by[n] = q
        new = lambda n, *q: self.by[n].extend(o for e in q for o in fam(e))    # noqa: E731
        # what makes one floor different from the next
        self.by[4] += [bx("ha_box", (-0.95, HY - 0.28, 0.19 + 0.36 * k), (0.52, 0.40, 0.36), m["note"], r, 0.006, (0, 0, 0.12 * k)) for k in range(2)]
        self.by[2] += self._plant(-0.20, HY - 0.30, 0.95, rng, 7) + self._plant(1.55, HY - 0.32, 0.6, rng, 6)
        e = H.empty("ha_shoes", r)
        for k in range(5):
            for s in (-1, 1):
                D.loft("ha_shoe", [[(-1.25 + 0.27 * k + s * 0.050 + C(a) * w, HY - 0.20 + y, 0.004 + max(0, S(a) * 0.5 + 0.5) ** 0.6 * h) for a in [2 * PI * i / 18 for i in range(18)]] for y, w, h in ((0.10, 0.018, 0.05), (0.06, 0.034, 0.075), (-0.02, 0.038, 0.060), (-0.10, 0.036, 0.042), (-0.15, 0.012, 0.02))],
                       m[("ink", "coat", "grey", "wallb", "note")[k]], e)
        new(6, e)
        e = H.empty("ha_umb", r)                                # five: an umbrella stand and a folded shopping trolley
        D.loft("ha_stand", [[(-1.32 + C(a) * q, HY - 0.24 + S(a) * q, z) for a in [2 * PI * i / 36 for i in range(36)]] for z, q in ((0.0, 0.105), (0.02, 0.110), (0.46, 0.120), (0.46, 0.112), (0.03, 0.10))], m["pot"], e)
        for k, (dx, mt) in enumerate(((-0.03, "ink"), (0.04, "grey"))):
            D.tube("ha_umbr", [V3((-1.32 + dx, HY - 0.24, 0.05)), V3((-1.32 + 1.6 * dx, HY - 0.23, 0.50)), V3((-1.32 + 2.2 * dx, HY - 0.215, 0.78))], 0.028 - 0.006 * k, m[mt], e)
        new(5, e)
        self.li = [area(sc, "ha_li", (0, y, HZ - 0.07), (0, y, 0), 1.25, 0.06, (0.90, 1.0, 0.90)) for y in (1.75, 2.75)]
        self.base = [o for o in fam(r) if o.type != "EMPTY" and all(o not in q for q in self.by.values())]

    def _plant(self, x, y, h, rng, n):
        r = self.root
        out = [D.loft("ha_pot", [[(x + C(a) * q, y + S(a) * q, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, q in ((0.0, 0.10), (0.02, 0.115), (0.24, 0.150), (0.26, 0.155), (0.26, 0.140), (0.21, 0.135))], self.m["pot"], r)]
        L = []
        for i in range(n * 5):
            a, t = rng.uniform(0, 2 * PI), rng.uniform(0.3, 1.0)
            L.append([(x + C(a) * 0.30 * t * u ** 1.5, y + S(a) * 0.22 * t * u ** 1.5, 0.22 + h * u * (1.25 - 0.55 * u * t)) for u in np.linspace(0, 1, 12)])
        return out + [E.ribbons("ha_leaf", np.array(L), 0.016 * np.sin(np.linspace(0.25, PI, 12)) + 0.001, self.m["leaf"], r)]

    def set(self, floor=5, k=1.0, button=False, ring=False, tubes=(1, 1)):
        """button: the plate beside the elevator has one. tubes: which of the two lights are on."""
        for o in fam(self.cbtn):
            if o.type != "EMPTY":
                o.hide_render = o.hide_viewport = floor is None or not (ring if o == self.cring else button)
        for o in self.base:
            o.hide_render = o.hide_viewport = floor is None
        for n, q in self.by.items():
            for o in q:
                o.hide_render = o.hide_viewport = n != floor
        for o, q in zip(self.li, tubes):
            o.data.energy = 15.0 * k * q if floor is not None else 0.0
        for o, q in zip(self.tubes, tubes):
            o.data.materials[0] = self.m["tube" if q > 0.5 else "frame"]
        if floor is not None:
            self.m["tubek"].inputs["Emission Strength"].default_value = 6.0 * k + 0.01


class Lobby:
    """The ground floor: the way out is glass, and behind it is the street."""

    def __init__(self, m, sc, rng):
        r = self.root = H.empty("lo_root")
        bx("lo_floor", (0, (LY + 3.6) / 2, -0.03), (2 * HX, 3.6 - LY, 0.06), m["hfl"], r, 0.0), bx("lo_ceil", (0, (LY + 3.6) / 2, HZ + 0.03), (2 * HX, 3.6 - LY, 0.06), m["ceilm"], r, 0.0)
        for s in (-1, 1):
            bx("lo_wall", (s * (DW / 2 + 0.06 + 1.8), LY - 0.05, HZ / 2), (3.6, 0.10, HZ), m["walla"], r, 0.0), bx("lo_wall", (s * 2.75, 3.6, HZ / 2), (2.7, 0.12, HZ), m["walla"], r, 0.0), bx("lo_wall", (s * HX, 2.3, HZ / 2), (0.1, 2.7, HZ), m["walla"], r, 0.0)
        bx("lo_over", (0, LY - 0.05, (DH + 0.08 + HZ) / 2), (DW + 0.12, 0.10, HZ - DH - 0.08), m["walla"], r, 0.0)
        for x in (-1.38, 0.0, 1.38):
            bx("lo_post", (x, 3.6, 1.12), (0.060, 0.070, 2.24), m["alu"], r, 0.004)
        for z in (0.05, 2.24):
            bx("lo_post", (0, 3.6, z), (2.82, 0.070, 0.09), m["alu"], r, 0.004)
        bx("lo_wall", (0, 3.6, 2.40), (2.8, 0.12, 0.24), m["walla"], r, 0.0)
        for s in (-1, 1):
            D.tube("lo_pull", [V3((s * 0.12, 3.54, 0.85)), V3((s * 0.12, 3.52, 1.05)), V3((s * 0.12, 3.54, 1.25))], 0.014, m["chrome"], r)
        for i in range(5):                                      # letter boxes
            for j in range(3):
                bx("lo_mail", (-1.72 - 0.30 * i, 3.52, 1.05 + 0.24 * j), (0.28, 0.06, 0.22), m["aptd"], r, 0.006), bx("lo_slot", (-1.72 - 0.30 * i, 3.488, 1.10 + 0.24 * j), (0.17, 0.006, 0.014), m["ink"], r, 0.0)
        bx("lo_walk", (0, 5.4, -0.08), (30, 3.5, 0.10), m["pave"] if "pave" in m else m["hfl"], r, 0.0), bx("lo_road", (0, 10.5, -0.16), (40, 7.0, 0.10), m["street"], r, 0.0), bx("lo_walk", (0, 15.5, -0.08), (40, 3.0, 0.10), m["hfl"], r, 0.0)
        for x in (-3.4, 2.6, 7.5, -9.0):                        # lamps along the street
            D.tube("lo_pole", [V3((x, 6.7, -0.05)), V3((x, 6.7, 2.2)), V3((x, 6.7, 3.5)), V3((x, 6.35, 3.75))], 0.045, m["ink"], r)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=0.15, location=(x, 6.25, 3.68))
            o = bpy.context.object
            o.name, o.parent = "lo_lamp", r
            o.data.materials.append(m["lamps"])
        for x0, x1, z0 in ((-22.0, -4.1, -0.1), (4.1, 22.0, -0.1), (-4.1, 4.1, 2.52)):      # the front of the house, from the pavement
            bx("lo_front", ((x0 + x1) / 2, 3.76, (z0 + 14.0) / 2), (x1 - x0, 0.20, 14.0 - z0), m["face"], r, 0.0)
        for k in range(9):
            for j in range(4):
                if abs(-16.8 + 4.2 * k) > 4.2 or j:
                    bx("lo_frontw", (-16.8 + 4.2 * k, 3.87, 1.55 + 2.86 * j), (1.5, 0.05, 1.35), m["fwin"] if (k * 3 + j * 5) % 7 in (1, 4) else m["blackp"], r, 0.0), bx("lo_frontm", (-16.8 + 4.2 * k, 3.90, 1.55 + 2.86 * j), (0.07, 0.06, 1.35), m["frame"], r, 0.0)
        for k in range(6):                                      # shops on the other side
            bx("lo_shop", (-13.5 + 5.4 * k, 17.6, 2.6), (5.3, 1.0, 5.4), m["houses"], r, 0.0), bx("lo_shopw", (-13.5 + 5.4 * k, 17.05, 1.25), (3.9, 0.04, 1.9), m["fwin"], r, 0.0)
            for j in range(3):
                if (k * 5 + j * 3) % 4:
                    bx("lo_shopu", (-15.1 + 5.4 * k + 1.6 * j, 17.05, 3.9), (0.9, 0.04, 1.1), m["cwin"], r, 0.0)
        self.li = [area(sc, "lo_li", (0, 2.3, HZ - 0.05), (0, 2.3, 0), 1.6, 0.8, (1.0, 0.94, 0.80)), area(sc, "lo_li", (2.4, 6.0, 3.6), (0.5, 5.2, 0), 0.4, 0.4, (1.0, 0.76, 0.46)), area(sc, "lo_li", (-3.2, 6.0, 3.6), (-1.5, 5.2, 0), 0.4, 0.4, (1.0, 0.76, 0.46))]
        self.set(False)

    def set(self, on=True):
        for o in fam(self.root):
            o.hide_render = o.hide_viewport = not on
        for o, e in zip(self.li, (40, 130, 130)):
            o.data.energy = e if on else 0


class House:
    """The whole house at night, ten floors, seen from the street at x = FX. set(z): how high the cabin is in its glass shaft."""

    def __init__(self, m, rng):
        r = self.root = H.empty("fx_root", None, (FX, 0, 0))
        bx("fx_body", (0, 5.0, 14.6), (17.0, 9.0, 29.4), m["face"], r, 0.0), bx("fx_roof", (0, 5.0, 29.5), (17.6, 9.6, 0.5), m["houses"], r, 0.0)
        for f in range(10):
            z = 0.5 + 2.86 * f
            bx("fx_band", (0, 0.42, z - 0.10), (17.1, 0.30, 0.18), m["houses"], r, 0.0)
            for i in range(8):
                if i in (3, 4):
                    continue
                x = -7.35 + 2.1 * i
                on = rng.random() < 0.30
                bx("fx_win", (x, 0.47, z + 1.25), (1.25, 0.10, 1.35), m["fwin"] if on else m["blackp"], r, 0.0), bx("fx_mul", (x, 0.40, z + 1.25), (0.06, 0.06, 1.35), m["frame"], r, 0.0)
                bx("fx_rail", (x, 0.12, z + 0.40), (1.75, 0.06, 0.70), m["houses"], r, 0.0)
        bx("fx_shaft", (0, 0.40, 14.6), (1.9, 0.30, 28.8), m["shaft"], r, 0.0)
        for s in (-1, 1):
            bx("fx_shaftf", (s * 1.0, 0.22, 14.6), (0.16, 0.42, 28.9), m["frame"], r, 0.0)
        for f in range(11):
            bx("fx_shaftb", (0, 0.20, 0.45 + 2.86 * f), (1.9, 0.10, 0.10), m["frame"], r, 0.0)
        self.cab = bx("fx_cab", (0, 0.18, 0), (1.35, 0.10, 2.1), m["cabo"], r, 0.02)
        for f in range(10):
            words("fx_no", str(f + 1), 0.95, m["houses"], r, (1.95, 0.40, 1.65 + 2.86 * f))
        bx("fx_door", (0, 0.10, 1.2), (3.2, 0.5, 2.4), m["fwin"], r, 0.0), bx("fx_canopy", (0, -0.9, 2.65), (4.2, 2.6, 0.18), m["houses"], r, 0.0)
        bx("fx_ground", (0, -12, -0.05), (80, 34, 0.10), m["street"], r, 0.0)
        for x in (-9.5, 9.0):
            D.tube("fx_pole", [V3((x, -5, 0)), V3((x, -5, 3)), V3((x, -5, 5.2))], 0.06, m["ink"], r)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.24, location=(0, 0, 0))
            o = bpy.context.object
            o.name, o.parent, o.location = "fx_lamp", r, (x, -5, 5.3)
            o.data.materials.append(m["lamps"])

    def set(self, on=True, floor=1.0):
        for o in fam(self.root):
            o.hide_render = o.hide_viewport = not on
        self.cab.location.z = 1.70 + 2.86 * (floor - 1)


# ---------------------------------------------------------------- the oranges
def ball(m, par=None, r=0.041):
    e = H.empty("o_ball", par)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=30, ring_count=20, radius=r, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.z *= 0.92 - 0.16 * math.exp(-((v.co.x ** 2 + v.co.y ** 2) ** 0.5 / 0.010) ** 2)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    o.name, o.parent = "o_orange", e
    o.data.materials.append(m["orange"])
    s = bx("o_stalk", (0, 0, r * 0.80), (0.007, 0.007, 0.005), m["stalk"], e, 0.001)
    s.rotation_euler.z = 0.5
    return e


class Bag:
    """A net full of oranges that hangs from a hand. put(p, t): p is where the fingers hold it."""

    def __init__(self, m, seed=2):
        e = self.root = H.empty("o_bag")
        P = [(-0.040, 0.020, -0.405), (0.042, 0.012, -0.408), (0.002, -0.048, -0.392), (0.004, 0.052, -0.350), (-0.052, -0.022, -0.335), (0.050, -0.030, -0.338), (-0.020, 0.030, -0.282), (0.030, 0.020, -0.268), (0.002, -0.034, -0.262)]
        rng = random.Random(seed)
        for p in P:
            b = ball(m, e, 0.0415)
            b.location, b.rotation_euler = p, (rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4), rng.uniform(0, 6))
        prof = [(-0.455, 0.020), (-0.448, 0.055), (-0.420, 0.092), (-0.370, 0.102), (-0.310, 0.099), (-0.265, 0.082), (-0.215, 0.050), (-0.160, 0.024), (-0.100, 0.013), (-0.030, 0.010), (0.010, 0.012)]
        z, q = [a for a, _ in prof], [b for _, b in prof]
        L = []
        for k in range(18):
            for s in (-1, 1):
                L.append([(C(2 * PI * k / 18 + s * 3.4 * u) * np.interp(h, z, q), S(2 * PI * k / 18 + s * 3.4 * u) * np.interp(h, z, q), h) for u, h in zip(np.linspace(0, 1, 40), np.linspace(-0.455, 0.0, 40))])
        E.tubes("o_net", L, 0.0011, m["net"], e, 4)
        bx("o_tag", (0.018, -0.020, -0.120), (0.036, 0.003, 0.050), m["note"], e, 0.001, (0.1, 0.2, 0.3))
        self.put()

    def put(self, p=None, t=0.0, sway=1.0, yaw=0.0):
        self.root.matrix_world = tr(p) @ rot(yaw, 4, "Z") @ rot(0.05 * sway * S(2.6 * t), 4, "X") @ rot(0.06 * sway * S(2.1 * t + 1), 4, "Y") if p is not None else FAR

    def objs(self):
        return [o for o in fam(self.root) if o.type != "EMPTY"]


# ---------------------------------------------------------------- who rides
class Her(ME.Lady):
    """A neighbour in a pale coat. Nothing about her is strange, if you look."""

    def __init__(self, m):
        super().__init__(dict(m, skin=m["pale"], jb=m["black2"]), "her", False, False, "coat", "skirt", "jb", dict(long=6400), 12)
        self.jaw, self.msm, self.mop = Q.speech(self.head, self.hc)
        for lg in self.legs:                                    # stockings
            for o in fam(lg):
                if o.name.startswith("h_leg"):
                    o.data.materials.clear(), o.data.materials.append(m["skirt"])

    def look(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
        super().look(yaw, pitch, lids, mouth)
        self.jaw.value = self.mop.value = jaw
        self.msm.value = mouth

    def hold(self, M, side=1, out=0.05, low=0.785):
        """The hand that carries the bag: it hangs, the fingers are closed."""
        R3 = M.to_3x3()
        return B.grip(M @ V3((side * (0.215 + out), -0.040, low)), R3 @ V3((side * 0.04, -0.10, -1)), R3 @ V3((-side, 0.05, 0)))


class Tip:
    """Where the tip of the pointing finger is, seen from the wrist: so a finger can be laid on a button."""
    CURL, THUMB = (0.06, 0.86, 0.92, 0.95), 0.75

    def __init__(self, h):
        h.set(self.CURL, self.THUMB), h.place(Matrix())
        bpy.context.view_layer.update()
        o = h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        q = max((h.ob.matrix_world @ v.co for v in o.data.vertices), key=lambda c: c.z)
        self.h, self.v = h, q.copy()
        h.place()

    def put(self, at, fingers, palm):
        self.h.set(self.CURL, self.THUMB)
        M = B.grip((0, 0, 0), fingers, palm)
        self.h.place(tr(V3(at) - M.to_3x3() @ self.v) @ M)


class Rod:
    """A thin thing between two points: a leash."""

    def __init__(self, m, r=0.004):
        self.o = bx("rod", (0, 0, 0.5), (2 * r, 2 * r, 1.0), m, None, 0.0)

    def put(self, a=None, b=None):
        if a is None:
            self.o.matrix_world = FAR
            return
        a, b = V3(a), V3(b)
        c = (a + b) / 2
        self.o.matrix_world = tr(c) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (b - a).length, 1))


def feet(m):
    """What I see of myself when I look down: jeans and sneakers."""
    k = Q.Kid(m, "mef", 1.0, 1.0, True, 5)
    legs = [o for lg in k.legs for o in fam(lg)]
    for o in k.parts():
        if o not in legs:
            o.hide_render = o.hide_viewport = True
    return k

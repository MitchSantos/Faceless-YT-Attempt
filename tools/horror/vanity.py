"""EP51, the mirror game: a pink and mint bathroom at a sleepover, and the same bathroom behind the glass.
World: the glass is the plane y = 0. The real room lies at y < 0 (you stand in it and look along +Y); its twin at y > 0 is the same room turned over like a
glove, so that every word in it is the wrong way round without anybody having to write it so. Seen from the twin through the glass, the words of the real room
can be read. frame(side) turns "my" coordinates (I look along +Y, the glass at y = 0) into the world, whichever side I am standing on."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bengal as B
import birch as BI
import detail as D
import eier as X
import eire as E
import hag as H
import hameln as HA
import koi as Y
import mere as M
import ruban as RU
import village as V
from barbe import fam, show
from car import text

PI, S, C, V3 = math.pi, math.sin, math.cos, Vector
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -90))
BLACK = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "assets/fonts/Nunito-Black.ttf")
bx, lathe, ease = Y.bx, Y.lathe, Y.ease
XL, XR, YB, HC = -1.30, 1.10, -2.40, 2.36                       # the room: left and right wall, the wall with the door, the ceiling
GX, GZ0, GZ1 = 0.310, 1.02, 1.84                                # the glass: half width, bottom, top
DX0, DX1, DH = -0.42, 0.34, 1.98                                # the door
PX, PZ = 0.735, 1.500                                           # the middle of the poster
SH = 1.170                                                      # height of our shoulders' line (the foot of the neck)


def frame(side):
    """My coordinates into the world. side: +1 at home, -1 behind the glass."""
    return Matrix.Identity(4) if side > 0 else rot(PI, 4, "Z")


def mats():
    m = M.mats()
    n, met = D.mat, BI._metal
    m.update(
        pinkt=M._tilewall("v_pinkt", (0.560, 0.235, 0.270), (0.500, 0.200, 0.235), 0.108), mint=n("v_mint", (0.270, 0.440, 0.375), 0.75, (0.235, 0.395, 0.335), 1.6, 0.06), trim=n("v_trim", (0.016, 0.016, 0.018), 0.14),
        ftile=M.Q.tiles("v_ftile", (0.560, 0.530, 0.470), (0.052, 0.054, 0.058), 0.150, 0.2), ceil=n("v_ceil", (0.540, 0.520, 0.470), 0.95, (0.500, 0.480, 0.430), 2.0, 0.08), dwhite=n("v_dwhite", (0.600, 0.560, 0.480), 0.42, (0.560, 0.520, 0.445), 5, 0.06),
        pinke=n("v_pinke", (0.600, 0.290, 0.310), 0.10, (0.570, 0.265, 0.285), 3), curt=n("v_curt", (0.560, 0.520, 0.440), 0.85, (0.500, 0.465, 0.395), 30, 0.1), dot=n("v_dot", (0.560, 0.080, 0.105), 0.8), brassv=met(n("v_brassv", (0.620, 0.440, 0.190), 0.22, (0.520, 0.360, 0.150), 30), 1.0),
        paper=n("v_paper", (0.700, 0.660, 0.550), 0.75, (0.665, 0.625, 0.520), 3, 0.03), redp=n("v_redp", (0.620, 0.040, 0.050), 0.7), navyp=n("v_navyp", (0.030, 0.055, 0.110), 0.7), toothw=n("v_toothw", (0.800, 0.790, 0.750), 0.5), cheek=n("v_cheek", (0.720, 0.260, 0.270), 0.7),
        towel=n("v_towel", (0.190, 0.380, 0.330), 1.0, (0.150, 0.315, 0.272), 160, 0.9), rug=n("v_rug", (0.560, 0.210, 0.250), 1.0, (0.440, 0.150, 0.185), 70, 1.0), hallw=n("v_hallw", (0.500, 0.330, 0.160), 0.9, (0.455, 0.295, 0.140), 3, 0.05), hallf=n("v_hallf", (0.230, 0.115, 0.055), 0.45, (0.160, 0.078, 0.038), 9, 0.2),
        cream=n("v_cream", (0.620, 0.580, 0.490), 0.95, (0.570, 0.530, 0.445), 300, 0.05), navy=n("v_navy", (0.030, 0.062, 0.125), 0.95, (0.022, 0.048, 0.100), 300, 0.05), yel=n("v_yel", (0.700, 0.400, 0.045), 0.95, (0.640, 0.355, 0.036), 300, 0.05), ygreen=n("v_ygreen", (0.105, 0.225, 0.140), 0.95, (0.080, 0.180, 0.110), 300, 0.05),
        plaidp=n("v_plaidp", (0.350, 0.060, 0.060), 0.95, (0.110, 0.040, 0.050), 18, 0.1), ink=n("v_ink", (0.012, 0.014, 0.022), 0.85), torchm=n("v_torchm", (0.560, 0.055, 0.045), 0.28), rubb=n("v_rubb", (0.018, 0.018, 0.020), 0.6), brushb=n("v_brushb", (0.080, 0.230, 0.420), 0.25), brushp=n("v_brushp", (0.620, 0.120, 0.260), 0.25),
        cupm=n("v_cupm", (0.250, 0.450, 0.390), 0.25), tubew=n("v_tubew", (0.760, 0.750, 0.720), 0.30), speck=n("v_speck", (0.780, 0.780, 0.760), 0.6), curly=n("v_curly", (0.020, 0.015, 0.012), 0.7, (0.036, 0.027, 0.021), 260, 0.9), frameb=n("v_frameb", (0.110, 0.055, 0.028), 0.4, (0.070, 0.034, 0.018), 20, 0.2),
        dial=n("v_dial", (0.700, 0.670, 0.580), 0.6), bskin2=RU.skin("v_skin2", (0.330, 0.180, 0.105), (0.275, 0.142, 0.080), (0.380, 0.140, 0.105), (0.080, 0.034, 0.022), 0.05), hskin2=n("v_hskin2", (0.300, 0.162, 0.094), 0.46, (0.250, 0.130, 0.073), 26, 0.06), nail2=n("v_nail2", (0.480, 0.300, 0.220), 0.30), irisk=n("v_irisk", (0.060, 0.030, 0.014), 0.10, (0.030, 0.014, 0.007), 900),
    )
    m["globe"], m["globeh"] = V.emit("v_globe", (1.0, 0.80, 0.56), 0.0)
    m["globe2"], m["globeh2"] = V.emit("v_globe2", (1.0, 0.80, 0.56), 0.0)
    m["lensv"], m["lensvh"] = V.emit("v_lensv", (1.0, 0.86, 0.62), 0.0)
    m["shade"], m["shadeh"] = V.emit("v_shade", (1.0, 0.62, 0.28), 1.0)
    return m


# ---------------------------------------------------------------- the room, and its twin
def words(name, body, size, m, at, turn, par, deep=0.0015):
    """Letters on a wall. turn: which way they face (0 = towards -Y)."""
    return text(name, body, size, m, at, (PI / 2, 0, turn), par, deep)


class Side:
    """One of the two rooms: its door, its lamps' strength, its clock and its poster."""

    def __init__(self, root, k):
        self.root, self.k = root, k
        get = lambda n: next(o for o in fam(root) if o.name.split(".")[0] == n)    # noqa: E731
        self.hinge, self.hands, self.poster, self.torch, self.curtain = get("v_hinge"), [get(f"v_hand{i}") for i in range(3)], get("v_poster"), get("v_torch"), get("v_curtain")
        self.letters = sorted((o for o in fam(root) if o.name.startswith("v_let")), key=lambda o: o.name)
        self.rest = [o.matrix_local.copy() for o in self.letters]
        self.hrest = [o.matrix_local.copy() for o in self.hands]

    def hide(self, off=True):
        for o in fam(self.root):
            if o.type != "EMPTY":
                o.hide_render = off

    def set(self, door=0.0, clock=3.0, sec=0.0, torch=None, turn=1.0):
        """door 0..1; clock in hours; sec in seconds; torch: a matrix in the room or None; turn: how far the letters have turned round (1 as printed, -1 the other way)."""
        self.hinge.rotation_euler = (0, 0, 1.42 * door)
        for o, a, r in zip(self.hands, (clock / 12, clock % 1.0, sec / 60), self.hrest):
            o.matrix_local = r @ rot(-2 * PI * a, 4, "Y")
        for o in self.torch.children:
            o.hide_render = torch is None
        if torch is not None:
            self.torch.matrix_local = torch
        for i, (o, r) in enumerate(zip(self.letters, self.rest)):
            o.matrix_local = r @ rot(PI / 2 * (1 - (turn(i) if callable(turn) else turn)), 4, "Z")


def _clock(m, par):
    """Over the door. It faces +Y, into the room."""
    e = H.empty("v_clock", par, (-0.04, YB + 0.012, 2.150))
    e.rotation_euler = (0, 0, PI)
    q = lathe("v_cl", [(0.0005, 0.0), (0.128, 0.0), (0.140, 0.010), (0.140, 0.030), (0.130, 0.036), (0.124, 0.030), (0.122, 0.022), (0.0005, 0.022)], m["dwhite"], e, n=64)
    q.matrix_local = rot(PI / 2, 4, "X")
    q = lathe("v_cd", [(0.0005, 0.0235), (0.121, 0.0235)], m["dial"], e, n=64, cap=False)
    q.matrix_local = rot(PI / 2, 4, "X")
    for h in range(1, 13):
        a = 2 * PI * h / 12
        o = text("v_cn", str(h), 0.030, m["ink"], (0, 0, 0), (PI / 2, 0, 0), e, 0.0006)
        o.location = (0.096 * S(a), -0.0250, 0.096 * C(a))
    for i, (ln, w) in enumerate(((0.056, 0.0050), (0.084, 0.0036), (0.092, 0.0014))):
        h = H.empty(f"v_hand{i}", e, (0, -0.0270 - 0.0012 * i, 0))
        bx("v_handb", (0, 0, ln / 2 - 0.010), (w * 2, 0.0008, ln + 0.02), m["ink" if i < 2 else "redp"], h, 0.0)


def _poster(m, par):
    """BRUSH YOUR TEETH, and a tooth that does as it says. On the wall beside the door, facing +Y."""
    e = H.empty("v_poster", par, (PX, YB + 0.017, PZ + 0.02))
    e.rotation_euler = (0, 0, PI)
    bx("v_pp", (0, 0.008, 0), (0.480, 0.015, 0.700), m["paper"], e, 0.0)
    for s in (-1, 1):
        bx("v_pf", (s * 0.246, 0, 0), (0.014, 0.012, 0.716), m["trim"], e, 0.002), bx("v_pf", (0, 0, s * 0.356), (0.506, 0.012, 0.014), m["trim"], e, 0.002)
    k = 0
    for body, z, size in (("BRUSH", 0.232, 0.122), ("YOUR", 0.110, 0.122), ("TEETH", -0.012, 0.122)):
        wd = {"B": .68, "R": .70, "U": .72, "S": .60, "H": .74, "Y": .70, "O": .76, "T": .64, "E": .60}
        x = -sum(wd[c] for c in body) * size * 0.98 / 2
        for c in body:
            w = wd[c] * size * 0.98
            h = H.empty(f"v_let{k:02d}", e, (x + w / 2, -0.0015, z + 0.030))
            text("v_ltr", c, size, m["redp"], (0, -0.0005, 0), (PI / 2, 0, 0), h, 0.0006)
            x += w
            k += 1
    t = [(-0.062, 0.050), (-0.072, 0.010), (-0.064, -0.030), (-0.050, -0.070), (-0.034, -0.078), (-0.020, -0.040), (0.0, -0.028), (0.020, -0.040), (0.034, -0.078), (0.050, -0.070), (0.064, -0.030), (0.072, 0.010), (0.062, 0.050), (0.034, 0.066), (0.0, 0.056), (-0.034, 0.066)]
    n_ = len(t)
    cr = [Vector(p) for p in t]
    out = []
    for i in range(n_):                                          # a closed smooth curve through the points
        p0, p1, p2, p3 = cr[i - 1], cr[i], cr[(i + 1) % n_], cr[(i + 2) % n_]
        for j in range(6):
            u = j / 6
            out.append(0.5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    for d, mt, g in ((0.0, "navyp", 1.09), (-0.0010, "toothw", 1.0)):
        E.solid("v_tooth", [(p.x * g, -0.0010 + d, p.y * g - 0.185) for p in out], [tuple(range(len(out)))], m[mt], e, False)
    disc = lambda x, z, a, b, mt, y: E.solid("v_toothf", [(x + a * C(2 * PI * i / 24), y, z + b * S(2 * PI * i / 24)) for i in range(24)], [tuple(range(24))], m[mt], e, False)    # noqa: E731
    for s in (-1, 1):
        disc(s * 0.024, -0.172, 0.0075, 0.0110, "navyp", -0.0030), disc(s * 0.044, -0.192, 0.0100, 0.0065, "cheek", -0.0030)
    D.tube("v_smile", [V3((0.024 * S(a), -0.0032, -0.186 - 0.016 * C(a))) for a in np.linspace(-1.1, 1.1, 12)], 0.0026, m["navyp"], e)
    return e


def _torch(m, par):
    """A red plastic flashlight, its light goes along +Z."""
    e = H.empty("v_torch", par)
    lathe("v_tb", [(0.0005, -0.150), (0.0170, -0.150), (0.0185, -0.146), (0.0185, -0.030), (0.0270, 0.004), (0.0300, 0.034), (0.0275, 0.037), (0.0262, 0.028)], m["torchm"], e, cap=False)
    lathe("v_tr", [(0.0305, 0.010), (0.0325, 0.012), (0.0325, 0.032), (0.0305, 0.034)], m["rubb"], e, cap=False), lathe("v_tl", [(0.0005, 0.029), (0.0265, 0.029)], m["lensv"], e, cap=False)
    bx("v_tsw", (0, -0.0195, -0.075), (0.012, 0.007, 0.026), m["rubb"], e, 0.003)
    return e


def room(m, par):
    """Everything on one side of the glass."""
    e = par
    W_, YM = XR - XL, YB / 2
    # the wall with the glass in it
    for x0, x1, z0, z1 in ((XL, -GX, 0, HC), (GX, XR, 0, HC), (-GX, GX, 0, GZ0), (-GX, GX, GZ1, HC)):
        zt = 1.300
        if z0 < zt:
            bx("v_wa", ((x0 + x1) / 2, -0.007, (z0 + min(z1, zt)) / 2), (x1 - x0, 0.013, min(z1, zt) - z0), m["pinkt"], e, 0.0)
        if z1 > zt:
            bx("v_wb", ((x0 + x1) / 2, -0.005, (max(z0, zt) + z1) / 2), (x1 - x0, 0.009, z1 - max(z0, zt)), m["mint"], e, 0.0)
    for s in (-1, 1):                                            # its frame, and three globes over it
        bx("v_gf", (s * (GX + 0.020), -0.012, (GZ0 + GZ1) / 2), (0.046, 0.024, GZ1 - GZ0 + 0.086), m["dwhite"], e, 0.006)
    for z in (GZ0 - 0.020, GZ1 + 0.020):
        bx("v_gf", (0, -0.012, z), (2 * GX - 0.006, 0.0232, 0.046), m["dwhite"], e, 0.004)
    bx("v_bar", (0, -0.026, 1.985), (0.62, 0.030, 0.085), m["brassv"], e, 0.008)
    # the other walls: tiles below, a black edge, mint above
    for nm, c, s in (("l", (XL - 0.02, YM), (0.04, -YB)), ("r", (XR + 0.02, YM), (0.04, -YB))):
        bx("v_w" + nm, (c[0], c[1], 0.65), (s[0], s[1], 1.30), m["pinkt"], e, 0.0), bx("v_w" + nm, (c[0], c[1], 1.83), (s[0] - 0.006, s[1], 1.06), m["mint"], e, 0.0)
        bx("v_tr" + nm, (c[0] + (0.022 if nm == "l" else -0.022), c[1], 1.312), (0.012, s[1], 0.030), m["trim"], e, 0.003)
    for x0, x1, z0 in ((XL, DX0, 0), (DX1, XR, 0), (DX0, DX1, DH)):
        if z0 == 0:
            bx("v_wd", ((x0 + x1) / 2, YB - 0.05, 0.65), (x1 - x0, 0.10, 1.30), m["pinkt"], e, 0.0), bx("v_trd", ((x0 + x1) / 2, YB + 0.004, 1.312), (x1 - x0, 0.012, 0.030), m["trim"], e, 0.003)
        bx("v_wd", ((x0 + x1) / 2, YB - 0.052, (max(1.30, z0) + HC) / 2), (x1 - x0, 0.10, HC - max(1.30, z0)), m["mint"], e, 0.0)
    bx("v_floor", ((XL + XR) / 2, YM - 0.05, -0.02), (W_, -YB + 0.10, 0.04), m["ftile"], e, 0.0), bx("v_ceil", ((XL + XR) / 2, YM, HC + 0.02), (W_ + 0.08, -YB + 0.04, 0.04), m["ceil"], e, 0.0)
    # the door and its case
    for s, x in ((-1, DX0 - 0.030), (1, DX1 + 0.030)):
        bx("v_dj", (x, YB - 0.045, DH / 2), (0.075, 0.135, DH - 0.005), m["dwhite"], e, 0.005)
    bx("v_dj", ((DX0 + DX1) / 2, YB - 0.045, DH + 0.035), (DX1 - DX0 + 0.150, 0.150, 0.075), m["dwhite"], e, 0.005)
    h = H.empty("v_hinge", e, (DX0 + 0.012, YB + 0.004, 0))
    w = DX1 - DX0 - 0.024
    bx("v_door", (w / 2, -0.020, DH / 2 + 0.004), (w, 0.036, DH - 0.012), m["dwhite"], h, 0.004)
    for z, hh in ((0.52, 0.70), (1.42, 0.86)):
        for x in (0.27, 0.73):
            bx("v_dp", (w * x, 0.000, z), (w * 0.34, 0.012, hh), m["dwhite"], h, 0.010), bx("v_dp", (w * x, -0.040, z), (w * 0.34, 0.012, hh), m["dwhite"], h, 0.010)
    for y, a in ((0.0, -PI / 2), (-0.040, PI / 2)):
        q = lathe("v_knob", [(0.0005, 0), (0.026, 0.003), (0.027, 0.012), (0.011, 0.020), (0.010, 0.034), (0.025, 0.046), (0.028, 0.060), (0.020, 0.072), (0.0005, 0.075)], m["brassv"], h, n=36)
        q.matrix_local = tr((w - 0.065, y, 0.98)) @ rot(a, 4, "X")
    # the basin, a glass shelf with our things, a towel on its ring
    prof = [(0.235, 0.838), (0.262, 0.842), (0.268, 0.834), (0.266, 0.800), (0.235, 0.745), (0.150, 0.690), (0.085, 0.660), (0.078, 0.30), (0.105, 0.05), (0.120, 0.0)]
    inn = [(0.235, 0.838), (0.222, 0.822), (0.200, 0.770), (0.130, 0.725), (0.030, 0.715), (0.0005, 0.715)]
    for nm, pr in (("v_basin", prof), ("v_bowl", inn)):
        rows = [[(1.08 * r * C(a), -0.262 + 0.86 * r * S(a), z) for a in [2 * PI * i / 72 for i in range(72)]] for r, z in pr]
        D.loft(nm, rows, m["pinke"], e, cap=False)
    bx("v_bback", (0, -0.034, 0.825), (0.46, 0.055, 0.075), m["pinke"], e, 0.014)
    D.tube("v_tap", D.bez([V3((0, -0.060, 0.850)), V3((0, -0.066, 0.940)), V3((0, -0.140, 0.960)), V3((0, -0.178, 0.920)), V3((0, -0.180, 0.900))], 20), 0.011, m["chrome"], e)
    for s in (-1, 1):
        lathe("v_tapk", [(0.0005, 0.900), (0.018, 0.898), (0.022, 0.888), (0.020, 0.872), (0.010, 0.866), (0.010, 0.842)], m["chrome"], e, (s * 0.105, -0.066, 0), 24)
    bx("v_shelf", (0, -0.070, 0.962), (0.62, 0.105, 0.010), m["tubew"], e, 0.003)
    lathe("v_cup", [(0.0005, 0.968), (0.030, 0.968), (0.034, 1.052), (0.031, 1.052), (0.028, 0.974), (0.0005, 0.974)], m["cupm"], e, (0.215, -0.072, 0), 40)
    for a, tl, mt in ((0.6, 0.20, "brushb"), (2.7, 0.24, "brushp")):
        d = V3((C(a) * tl, S(a) * tl * 0.6, 1)).normalized()
        o0 = V3((0.215 - C(a) * 0.012, -0.072 - S(a) * 0.012, 0.976))
        D.tube("v_br", [o0 + d * q for q in (0, 0.05, 0.10, 0.165)], 0.0036, m[mt], e)
        bx("v_brh", tuple(o0 + d * 0.158 + V3((0, -0.008, 0))), (0.010, 0.012, 0.026), m["toothw"], e, 0.002)
    q = H.empty("v_paste", e, (0.105, -0.076, 0.972))
    q.rotation_euler = (0, 0, 0.12)
    D.loft("v_pt", [[(0.024 * C(a) * w_, 0.015 * S(a) * d_, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, w_, d_ in ((0.0, 0.40, 0.64), (0.014, 0.42, 0.66), (0.016, 0.80, 1.1), (0.050, 0.94, 1.1), (0.105, 1.02, 0.6), (0.122, 1.06, 0.14), (0.130, 1.06, 0.12))], m["tubew"], q, cap=True)
    words("v_ptw", "MINT", 0.0165, m["mint"], (0, -0.0178, 0.050), 0.0, q, 0.0006), bx("v_ptb", (0, -0.0160, 0.036), (0.034, 0.0020, 0.004), m["redp"], q, 0.0)
    lathe("v_soap", [(0.0005, 0.968), (0.032, 0.968), (0.036, 0.980), (0.028, 0.994), (0.0005, 0.997)], m["pinke"], e, (-0.225, -0.072, 0), 36)
    lathe("v_tring", [(0.0005, 0), (0.024, 0), (0.024, 0.010), (0.0005, 0.012)], m["chrome"], e, n=30).matrix_local = tr((XR - 0.002, -0.42, 1.52)) @ rot(-PI / 2, 4, "Y")
    q = B.torus("v_ring", 0.075, 0.0045, 0.0, m["chrome"], e)
    q.matrix_local = tr((XR - 0.022, -0.42, 1.440)) @ rot(PI / 2, 4, "Y")
    V.grid("v_towel", 30, 40, lambda u, v: (XR - 0.030 - 0.018 * np.sin(u * 19) * np.minimum(1, v * 3) - 0.012, -0.42 + (u - 0.5) * (0.10 + 0.16 * np.minimum(1, v * 2.4)), 1.372 - 0.52 * v), m["towel"]).parent = e
    # a bathtub on the left behind a curtain with dots, a rug, a laundry basket
    tx, ty, hx, hy = XL + 0.36, -1.62, 0.36, 0.76
    ring = lambda a, b, z: [(tx + math.copysign(abs(C(q)) ** 0.4, C(q)) * a, ty + math.copysign(abs(S(q)) ** 0.4, S(q)) * b, z) for q in [2 * PI * i / 96 for i in range(96)]]    # noqa: E731
    D.loft("v_tub", [ring(hx - 0.005, hy - 0.005, 0.0), ring(hx - 0.005, hy - 0.005, 0.52), ring(hx, hy, 0.545), ring(hx - 0.012, hy - 0.012, 0.556), ring(hx - 0.070, hy - 0.070, 0.550), ring(hx - 0.085, hy - 0.085, 0.50), ring(hx - 0.13, hy - 0.15, 0.16)], m["pinke"], e, cap=False)
    D.tube("v_rod", [V3((XL + 0.735, y, 2.02)) for y in np.linspace(YB, -0.80, 6)], 0.010, m["chrome"], e)
    cu = H.empty("v_curtain", e)
    f = lambda u, v: (XL + 0.735 + (0.036 * np.sin(u * 62 + 1.2 * np.sin(u * 9)) + 0.012 * np.sin(u * 23)) * (0.55 + 0.45 * v), YB + 0.04 + 1.02 * u, 2.00 - 1.62 * v)    # noqa: E731
    V.grid("v_curt", 260, 40, f, m["curt"]).parent = cu
    rr = random.Random(4)
    pts, dots = [], []
    for j in range(13):
        for i in range(17):
            u, v = (i + 0.5 * (j % 2) + 0.3) / 17.5, (j + 0.5) / 13
            pts.append((u, v))
    vs, fs = [], []
    for u, v in pts:                                             # dots that lie on the folds
        n0 = len(vs)
        aa = np.array([2 * PI * k / 20 for _ in range(5) for k in range(20)])
        rr_ = np.array([q / 4 for q in range(5) for k in range(20)])
        P0 = lambda du, dv: np.stack([np.ravel(q * np.ones(100)) for q in f(u + 0.0125 * rr_ * np.cos(aa) + du, v + 0.0150 * rr_ * np.sin(aa) + dv)], 1)    # noqa: E731
        nn = np.cross(P0(1e-4, 0) - P0(-1e-4, 0), P0(0, 1e-4) - P0(0, -1e-4))
        nn = nn / np.linalg.norm(nn, axis=1)[:, None]
        nn = nn * np.sign(nn[:, :1])
        vs += [tuple(q) for q in P0(0, 0) + nn * 0.0022]
        fs += [(n0 + 20 * q + k, n0 + 20 * q + (k + 1) % 20, n0 + 20 * q + 20 + (k + 1) % 20, n0 + 20 * q + 20 + k) for q in range(4) for k in range(20)]
    E.solid("v_cdots", vs, fs, m["dot"], cu, True)
    bx("v_rug", (0.02, -0.78, 0.014), (0.78, 0.50, 0.026), m["rug"], e, 0.012)
    lathe("v_bask", [(0.0005, 0.0), (0.150, 0.0), (0.175, 0.40), (0.178, 0.50), (0.166, 0.50), (0.160, 0.42), (0.0005, 0.41)], m["paper"], e, (XR - 0.22, -1.88, 0), 48)
    _clock(m, e), _poster(m, e), _torch(m, e)
    # the hall: a warm wall, a picture, a lamp
    hy0, hy1 = YB - 0.10, YB - 1.62
    bx("v_hf", (0, (hy0 + hy1) / 2, -0.02), (4.4, hy0 - hy1, 0.04), m["hallf"], e, 0.0), bx("v_hw", (0, hy1 - 0.02, HC / 2), (4.4, 0.04, HC), m["hallw"], e, 0.0), bx("v_hc", (0, (hy0 + hy1) / 2, HC + 0.02), (4.4, hy0 - hy1, 0.04), m["ceil"], e, 0.0)
    for x0, x1, z0 in ((-2.2, DX0 - 0.030, 0.0), (DX1 + 0.030, 2.2, 0.0), (DX0 - 0.031, DX1 + 0.031, DH)):    # this side of the bathroom wall
        bx("v_hb", ((x0 + x1) / 2, hy0 - 0.004, (z0 + HC) / 2), (x1 - x0, 0.008, HC - z0), m["hallw"], e, 0.0)
        if z0 == 0:
            bx("v_hs", ((x0 + x1) / 2, hy0 - 0.013, 0.06), (x1 - x0 - 0.02, 0.012, 0.12), m["dwhite"], e, 0.003)
    bx("v_hs", (0, hy1 + 0.010, 0.06), (4.4, 0.020, 0.12), m["dwhite"], e, 0.004)
    for x, z, w_, h_, mt in ((-0.62, 1.58, 0.30, 0.38, "mint"), (0.46, 1.66, 0.36, 0.28, "navyp"), (0.92, 1.42, 0.22, 0.28, "yel")):
        bx("v_pic", (x, hy1 + 0.012, z), (w_, 0.022, h_), m["frameb"], e, 0.004), bx("v_pic", (x, hy1 + 0.024, z), (w_ - 0.05, 0.004, h_ - 0.05), m["paper"], e, 0.0), bx("v_pic", (x, hy1 + 0.027, z - 0.02), (w_ - 0.12, 0.003, h_ - 0.16), m[mt], e, 0.0)
    return e


def twin(root):
    """The same room behind the glass. Meshes are shared, places are not."""
    new = {}
    for o in [root, *root.children_recursive]:
        q = o.copy()
        new[o] = q
        bpy.context.scene.collection.objects.link(q)
    for o, q in new.items():
        if o is not root:
            q.parent = new[o.parent]
            q.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    new[root].matrix_world = Matrix.Diagonal((1, -1, 1, 1))
    return new[root]


class Rooms:
    """Both sides, the glass between them, and their lamps. at(side) is a Side."""

    def __init__(self, m, sc):
        r = H.empty("v_root")
        room(m, r)
        bpy.context.view_layer.update()
        q = twin(r)
        for o in fam(q):                                         # the globes and the torch over there have their own switch
            for s in getattr(o, "material_slots", ()):
                pass
        bpy.context.view_layer.update()
        self.m, self.s = m, {1: Side(r, 1), -1: Side(q, -1)}
        self.glob = {}
        for k, mt in ((1, "globe"), (-1, "globe2")):
            self.glob[k] = [lathe(f"v_globe{k}", [(0.0005, -0.056), (0.030, -0.048), (0.050, -0.026), (0.056, 0.0), (0.050, 0.026), (0.030, 0.048), (0.0005, 0.056)], m[mt], None, (x, -k * 0.098, 1.985), 32) for x in (-0.20, 0.0, 0.20)]
            for o in self.glob[k]:
                o.visible_shadow = False
        L = M.BZ.lamp
        self.lamp = {k: [L(f"v_lamp{k}{i}", "POINT", (1.0, 0.80, 0.56), 0.0, 0.055, False) for i in range(3)] for k in (1, -1)}
        for k, q in self.lamp.items():
            for o, x in zip(q, (-0.20, 0.0, 0.20)):
                o.matrix_world = tr((x, -k * 0.110, 1.985))
        self.hall = {k: L(f"v_hall{k}", "AREA", (1.0, 0.66, 0.34), 0.0, 0.70, False) for k in (1, -1)}
        for k, o in self.hall.items():
            o.matrix_world = tr((0.30, k * (YB - 0.80), HC - 0.05))
        self.beam = {k: L(f"v_beam{k}", "SPOT", (1.0, 0.84, 0.62), 0.0, 0.012, False) for k in (1, -1)}
        for o in self.beam.values():
            o.data.spot_size, o.data.spot_blend = math.radians(96), 0.75
        # specks of toothpaste on the glass: the only thing that tells you there is one
        g = np.random.default_rng(3)
        vs, fs = [], []
        for i in range(46):
            x, z, a = g.uniform(-GX, GX) * 0.95, GZ0 + 0.02 + abs(g.normal(0, 0.16)), abs(g.normal(0.0002, 0.0004)) + 0.0003
            n0 = len(vs)
            vs += [(x + a * C(2 * PI * j / 9) * g.uniform(0.8, 1.2), 0.0, z + a * S(2 * PI * j / 9) * g.uniform(0.8, 1.3)) for j in range(9)]
            fs.append(tuple(range(n0, n0 + 9)))
        o = E.solid("v_specks", vs, fs, m["speck"], None, False)
        o.visible_shadow = False
        self.specks = o

    def light(self, k, globes=0.0, hall=0.0, beam=0.0, at=None, to=None):
        """globes, hall and beam in watts, at and to in world coordinates."""
        self.m["globeh" if k > 0 else "globeh2"].inputs["Emission Strength"].default_value = 2.6 * min(1.0, globes / 14.0)
        for o in self.lamp[k]:
            o.data.energy = globes / 3
        self.hall[k].data.energy = hall
        self.beam[k].data.energy = beam
        if at is not None:
            self.beam[k].matrix_world = tr(at) @ (V3(to) - V3(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


# ---------------------------------------------------------------- people
def chest(m, par, lines, tab, mt="ink"):
    """Words printed on a shirt: letters that follow the chest."""
    out = []
    for body, z, size in lines:
        o = text("v_shirt", body, size, m[mt], (0, 0, 0), (PI / 2, 0, 0), None, 0.0004, BLACK)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        M_ = o.matrix_world.copy()
        bpy.data.objects.remove(o)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.010], cuts=2)
        for v in bm.verts:
            p = M_ @ v.co
            p.z += z
            w = float(np.interp(p.z, [q[0] for q in tab], [q[1] for q in tab]))
            d = float(np.interp(p.z, [q[0] for q in tab], [q[2] for q in tab]))
            y0 = float(np.interp(p.z, [q[0] for q in tab], [q[4] for q in tab]))
            v.co = (p.x, y0 - d * math.sqrt(max(0.05, 1 - (p.x / w) ** 2)) - 0.0070, p.z)
        bm.to_mesh(me)
        q = bpy.data.objects.new("v_shirt", me)
        bpy.context.scene.collection.objects.link(q)
        q.parent = par
        out.append(q)
    return out


TAB = [(-0.640, 0.150, 0.108, 0, 0.012), (-0.520, 0.146, 0.104, 0, 0.012), (-0.400, 0.136, 0.098, 0, 0.012), (-0.260, 0.134, 0.097, 0, 0.010), (-0.140, 0.140, 0.094, 0, 0.008), (-0.070, 0.141, 0.084, 0, 0.006), (-0.040, 0.134, 0.077, 0, 0.006), (-0.012, 0.108, 0.070, 0, 0.006),
       (0.014, 0.078, 0.062, 0, 0.006), (0.034, 0.063, 0.058, 0, 0.006), (0.050, 0.058, 0.056, 0, 0.004)]


class Head(HA.KidHead):
    """A child's head with a fringe over the forehead, or with short curls all over."""

    def __init__(self, name, m, par, hair, style, iris, curls=False):
        self.curls = curls
        super().__init__(name, m, par, hair, style, iris)

    def _hair(self, r, m, grey):
        super()._hair(r, m, grey)
        L, W_ = [], []
        on = lambda a, e, h: tuple(self.on((S(a) * C(e), -C(a) * C(e), S(e)), h))    # noqa: E731
        if self.curls:
            for _ in range(2600):
                a, e = r.uniform(-PI, PI), math.asin(r.uniform(-0.40, 1.0))
                if e < float(np.interp(abs(a), (0, 0.7, 1.15, 1.45, 1.8, 2.4, 3.15), (0.40, 0.36, 0.08, -0.16, -0.30, -0.42, -0.46))):
                    continue
                ph, q0, tall, sg = r.uniform(0, 2 * PI), r.uniform(0.045, 0.075), r.uniform(0.006, 0.017), r.choice((-1, 1))
                L.append([on(a + q0 * C(ph + sg * 0.95 * k) / max(0.3, C(e)), e + q0 * S(ph + sg * 0.95 * k), 0.002 + tall * k / 8) for k in range(9)]), W_.append(r.uniform(0.0006, 0.0011))
        else:
            K_ = [(r.uniform(-1.05, 1.05), 0.07 * r.normal(), 0.20 * r.normal()) for _ in range(34)]
            girl = self.style == "girl"
            for _ in range(5200):
                a = r.uniform(-1.05, 1.05)
                c = min(K_, key=lambda q: abs(q[0] - a))
                e0 = r.uniform(0.55, 1.18)
                e1 = 0.235 + 0.10 * abs(a) ** 2 * (0 if girl else 1) + c[1] * (0.6 if girl else 1.0) + 0.03 * r.normal()
                sw = (0.10 if girl else 0.34) + 0.6 * c[2]
                a1 = a + (c[0] - a) * 0.35 + sw * (1 if not girl else (1 if a > 0 else -1) * 0.6)
                L.append([on(a * (0.55 + 0.45 * min(1, k / 3)) + (a1 - a) * (k / 8) ** 1.5, e0 + (e1 - e0) * k / 8, 0.0040 + 0.0085 * S(PI * min(1, 0.12 + 0.80 * k / 8)) + 0.0012 * r.random()) for k in range(9)])
                W_.append(r.uniform(0.0004, 0.0008))
        self.hair.append(RU.strands(self.name + "_fringe", L, W_, m, self.head))


class Pal:
    """One of us, eleven years old, from the hips up, in a long-sleeved pyjama top. Origin at the foot of the neck; looks to -Y.
    hair: a material key and a style for hameln.KidHead."""

    def __init__(self, m, name, skin="sky", nail="nail", hskin="bskin", hair="dk", style="boy", iris="biris", top="cream", sleeve="navy", says=(), k=1.0, curls=False):
        self.name, self.k, self.m = name, k, m
        r = self.root = H.empty(name + "_root")
        self.neck = H.empty(name + "_n", r, (0, 0, 0.142))
        self.neck.scale = (1.06, 1.06, 1.06)
        self.h = Head(name, dict(m, sky=m[skin]), self.neck, hair, style, iris, curls)
        if style == "girl":
            self._bunches(m[hair])
        self.base, self.big = self.h.v0.copy(), [tuple(e.scale) for e in self.h.eyes]
        self.cl = HA.cloth(name + "_b", TAB, m[top], r, 0.0030, 96, 80)
        self._folds()
        lathe(name + "_col", [(0.0600, 0.034), (0.0650, 0.040), (0.0640, 0.054), (0.0590, 0.057), (0.0550, 0.050)], m[sleeve], r, (0, 0.004, 0), 48, False).scale = (1.0, 0.97, 1.0)
        lathe(name + "_hip", [(0.060, -0.715), (0.105, -0.700), (0.128, -0.660), (0.128, -0.580)], m["plaidp"], r, (0, 0.012, 0), 48, False).scale = (1.0, 0.74, 1.0)
        self.leg = []
        for s in (-1, 1):
            e = H.empty(f"{name}_leg", r, (s * 0.064, 0.012, -0.600))
            rows = [[((g + 0.0030 * S(3 * a_ + 9 * z)) * C(a_), (g + 0.0030 * S(3 * a_ + 9 * z)) * 1.04 * S(a_), z) for a_ in [2 * PI * i / 36 for i in range(36)]]
                    for z in np.linspace(-0.512, 0.0, 26) for g in [float(np.interp(z, (-0.512, -0.49, -0.30, -0.10, 0.0), (0.0540, 0.0520, 0.0540, 0.0610, 0.0600))) + 0.0022 * S(z * 70) * float(np.interp(z, (-0.5, -0.36), (1, 0)))]]
            D.loft(name + "_tr", rows, m["plaidp"], e, cap=False)
            ft = H.empty(name + "_ft", e, (0, 0, -0.570))
            ft.scale = (0.80, 0.80, 0.80)
            B.foot(ft, s, m[hskin], m[nail])
            self.leg.append((e, ft))
        self.says = chest(m, r, says, TAB) if says else []
        self.hand = [B.Hand(f"{name}_h{s}", m[hskin], m[nail], s=s, size=0.80, thin=1.0, knob=0.02, arm=0.085) for s in (-1, 1)]
        self.sl = [D.loft(f"{name}_sl{s}", [[(0, 0, 0.001 * i + 0.01 * j) for i in range(24)] for j in range(40)], m[sleeve], None) for s in (-1, 1)]
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.M = FAR
        self.hide()

    def _folds(self):
        """Cloth that hangs from two shoulders and gathers above the waist."""
        me = self.cl.data
        P = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        a, z = np.arctan2(P[:, 0], -P[:, 1]), P[:, 2]
        low = np.clip((-0.10 - z) / 0.35, 0, 1)
        f = 0.0050 * low * np.sin(7 * a + 1.6 * np.sin(2 * a + 5 * z) + 3 * z) + 0.0045 * np.exp(-((z + 0.46) / 0.10) ** 2) * np.sin(z * 95 + 2.4 * np.sin(1.5 * a))
        f += 0.0040 * np.exp(-((z + 0.10) / 0.07) ** 2) * np.sin(16 * np.abs(a) + 22 * z)
        n = np.stack([np.sin(a), -np.cos(a), 0 * a], 1)
        P = P + n * f[:, None]
        me.vertices.foreach_set("co", P.astype(np.float32).ravel())
        me.update()

    def _bunches(self, m):
        """Two short plaits that lie on her shoulders."""
        h = self.h.head
        for o in list(h.children):
            if o.name.startswith((self.name + "_plait", self.name + "_tie")):
                bpy.data.objects.remove(o)
        for s in (-1, 1):
            P = D.bez([V3((s * 0.074, 0.040, -0.046)), V3((s * 0.104, 0.046, -0.052)), V3((s * 0.122, 0.036, -0.082)), V3((s * 0.132, 0.020, -0.118))], 44)
            for k in range(3):
                q = []
                for i, p in enumerate(P):
                    f, g = 2 * PI * (i / 44 * 2.6 + k / 3), 0.0085 - 0.0030 * i / 44
                    q.append(p + V3((0.8 * g * C(f), g * S(f) * 0.7, 0.35 * g * S(2 * f))))
                D.tube(self.name + "_plait", q, 0.0088, m, h)
            D.tube(self.name + "_plait", [V3((s * 0.132, 0.020, -0.116)), V3((s * 0.137, 0.014, -0.134)), V3((s * 0.143, 0.006, -0.144))], 0.0085, m, h)
            for r_ in (0.0125,):
                q = B.torus(self.name + "_tie", r_, 0.0035, 0.0, self.m["redp"], h)
                q.matrix_local = tr((s * 0.1325, 0.0190, -0.1190)) @ (V3((s * 0.3, -0.35, -1))).to_track_quat("Z", "Y").to_matrix().to_4x4()

    def hide(self):
        show(self.obs + self.sl, False)
        for h in self.hand:
            h.place()

    def warp(self, k=0.0):
        """What a face does when you look at it in the dark for too long."""
        v = self.base.copy()
        if k:
            x, y, z = v.T
            low = np.clip((-0.010 - z) / 0.075, 0, 1)
            up = np.clip((z - 0.005) / 0.030, 0, 1) * np.clip((0.062 - z) / 0.030, 0, 1) * (y < 0)      # only the brow: the skull stays under its hair
            v[:, 2] = z - k * (0.030 * low ** 1.3) + k * 0.012 * up
            v[:, 0] = x * (1 - k * 0.16 * low * (z > -0.10)) + k * 0.010 * np.sin(z * 34) * np.clip(1 - np.abs(z) / 0.10, 0, 1)
        self.h.v0 = v
        for i, (e, s) in enumerate(zip(self.h.eyes, self.big)):
            e.scale = tuple(q * (1 + k * (0.10 + 0.22 * i)) if j != 1 else q for j, q in enumerate(s))

    def rest(self, i, sway=0.0):
        """A hand that hangs: in the coordinates of the root."""
        s = (-1, 1)[i]
        return B.grip(V3((s * 0.182, -0.014 + sway, -0.500)), V3((-s * 0.05, -0.12, -1)), V3((-s, 0.05, 0)))

    def pose(self, at, hands=(None, None), hint=None, curl=None, lift=(0, 0), step=0.0, **face):
        """at: matrix of the root in the world. hands: (left in the picture when it looks at us, right) as world matrices, or None = hanging.
        curl: per hand ((four fingers), thumb). hint: per hand which way the elbow goes, in the root's coordinates."""
        self.hide()
        self.M = at
        show(self.obs, True)
        self.root.matrix_world = at @ Matrix.Scale(self.k, 4)
        self.h.set(**face)
        for (e, ft), s in zip(self.leg, (-1, 1)):
            e.rotation_euler, ft.rotation_euler = (s * step, 0, 0), (-0.75 * s * step, 0, 0)
        R = at.to_3x3()
        for i, (h, s, o, G) in enumerate(zip(self.hand, (-1, 1), self.sl, hands)):
            hang = G is None
            G = at @ self.rest(i, (-1, 1)[i] * 0.22 * step) if hang else G
            h.set(*(curl[i] if curl and curl[i] else ((0.30, 0.36, 0.42, 0.50), 0.25)))
            h.place(G)
            show([o], True)
            a = at @ V3((s * 0.098, 0.008, -0.064 + lift[i]))
            w, b = G @ V3((0, 0, -0.040)), G @ V3((0, 0, -0.115))
            hv = V3(hint[i]) if hint and hint[i] else V3((s * 0.22, 1.0, 0.0)) if hang else V3((s * 0.08, 0.06, -0.15))
            L1, L2 = 0.240, 0.222                                # upper arm; forearm down to the hem of the sleeve
            d = w - a
            ln = d.length
            along = max(0.0, min(ln, (ln * ln + L1 * L1 - L2 * L2) / (2 * max(ln, 1e-4))))
            mid = a + d.normalized() * along
            bend = math.sqrt(max(0.0, L1 * L1 - along * along)) if ln < L1 + L2 else 0.0
            hw = R @ hv
            hw = hw - d.normalized() * hw.dot(d.normalized())
            el = mid + (hw.normalized() * bend if hw.length > 1e-4 else V3((0, 0, 0)))
            n = 39
            P = [a.lerp(el, q / 20) if q < 20 else el.lerp(b, (q - 20) / 11) if q < 31 else b.lerp(w, (q - 31) / 8) for q in range(n + 1)]
            for _ in range(9):                                   # the elbow is round
                P = [P[0]] + [(P[q - 1] + P[q] * 2 + P[q + 1]) / 4 for q in range(1, n)] + [P[-1]]
            R_, x = [], (R @ V3((0, -1, 0)))
            out = (el - mid).normalized() if bend > 1e-3 else x
            for q, p in enumerate(P):
                e = (P[min(n, q + 1)] - P[max(0, q - 1)]).normalized()
                x = (x - e * x.dot(e)).normalized()              # carried along the arm, so that the cloth never twists
                y = e.cross(x)
                g = float(np.interp(q / n, (0, 0.10, 0.25, 0.5, 0.80, 0.93, 0.97, 1.0), (0.036, 0.046, 0.044, 0.038, 0.034, 0.033, 0.0285, 0.0275)))
                near = math.exp(-((q - 20) / 5.5) ** 2)
                for j in range(24):
                    c = 2 * PI * j / 24
                    d_ = x * C(c) + y * S(c)
                    f = 0.0030 * near * S(q * 1.75) * (0.5 - 0.5 * d_.dot(out)) + 0.0020 * S(3 * c + 0.45 * q) * min(1, q / 6) + 0.0022 * S(q * 1.2 + 2 * c) * float(0.62 < q / n < 0.93)
                    R_.append(tuple(p + d_ * (g + f)))
            o.data.vertices.foreach_set("co", np.array(R_, np.float32).ravel())
            o.data.update()

    def head(self, p=(0, -0.09, 0.0)):
        return self.h.head.matrix_world @ V3(p)


def myhand(name, m, s):
    """My own hand in the navy sleeve of the same top."""
    return X.myhand(name, dict(m, sky=m["bskin"], linen=m["navy"]), s)


TWO, THREE = ((0.03, 0.05, 1.12, 1.16), 0.95), ((0.04, 0.05, 0.08, 1.20), 0.95)


def fingers(k):
    """From two fingers (0) to three (1)."""
    return tuple(a + (b - a) * k for a, b in zip(TWO[0], THREE[0])), 0.95


def boy(m, name):
    return Pal(m, name)


def maya(m):
    return Pal(m, "maya", hair="auburn", style="girl", iris="irisk", top="yel", sleeve="yel", says=(("KEEP IT", -0.112, 0.050), ("REAL", -0.186, 0.092)), k=1.0)


def theo(m):
    return Pal(m, "theo", skin="bskin2", nail="nail2", hskin="hskin2", hair="curly", style="boy", iris="irisk", top="ygreen", sleeve="ygreen", k=1.03, curls=True)

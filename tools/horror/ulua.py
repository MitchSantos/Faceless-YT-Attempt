"""EP54: a sea fort at Veracruz, one cell in it, and a ship of charcoal that lives on the wall.
The drawing is made of flat ribbons that lie on the stones; it can grow line by line, fill its sails and sail round the corner of the room."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import antigua as AN
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eire as E
import hag as H
import hunan as HU
import khlong as KH
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import umi as U
import village as V

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -400, 0))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show

# ---------------------------------------------------------------- the cell: x -XW..XW, y -YF..YB, the drawing is on the wall y = YB
XW, YB, YF, CH = 1.75, 2.0, 2.0, 2.75
WIN = (0.10, 0.86, 1.30, 2.12)          # the window in the left wall: y from, y to, z from, z to
DOOR = (-0.95, 0.0, 1.96)               # the door in the right wall: y from, y to, height


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def on_wall(u, v, lift):
    """The walls unrolled: u = 0 is the middle of the back wall, u < -XW runs along the left wall to the window, u > XW along the right wall."""
    x, y = u.copy(), np.full_like(u, YB) - lift
    a, b = u < -XW + 0.0, u > XW
    x[a], y[a] = -XW + lift[a], YB + (u[a] + XW)
    x[b], y[b] = XW - lift[b], YB - (u[b] - XW)
    return np.stack([x, y, v], -1)


def flat_at(M):
    """An upright sheet somewhere else (the sea outside): u to its right, v up."""
    M = np.array(M)

    def f(u, v, lift):
        P = np.stack([u, -lift, v], -1)
        return P @ M[:3, :3].T + M[:3, 3]
    return f


# ---------------------------------------------------------------- lines
def _res(P, n):
    P = np.asarray(P, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.linspace(0, d[-1] if d[-1] > 0 else 1, n)
    return np.stack([np.interp(t, d, P[:, k]) for k in range(2)], 1)


def _arc(a, b, sag, n=14):
    """From a to b; sag: how far the middle is pushed to the left of the way."""
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, n)[:, None]
    nr = np.array((-(b - a)[1], (b - a)[0]))
    return a + (b - a) * t + nr * sag * 4 * t * (1 - t)


class Lines:
    """Collects strokes: (slack points, full points, width, darkness, birth, death of the birth, group)."""

    def __init__(self, seed=3):
        self.r, self.L = np.random.default_rng(seed), []

    def add(self, P, w=0.007, a=0.9, t=(0, 1), g="hull", full=None, twice=0.35):
        P = np.asarray(P, float)
        F = P if full is None else np.asarray(full, float)
        self.L.append((P, F, w, a, t, g))
        if self.r.random() < twice:                             # the hand goes over it once more, a little beside it
            o = self.r.normal(size=2) * 0.0045
            self.L.append((P[1:] + o, F[1:] + o, w * 0.6, a * 0.65, (t[0] + 0.3 * (t[1] - t[0]), t[1]), g))

    def smear(self, P, w, a, t, g, full=None):
        self.L.append((np.asarray(P, float), np.asarray(P if full is None else full, float), w, a, t, g))


def sheer(x):
    """The rail of the ship, seen from her port side; the bow is at the left. x: -1 .. 1."""
    return 0.235 + 0.10 * x * x + 0.17 * smooth((x - 0.44) / 0.07) + 0.115 * smooth((x - 0.76) / 0.05) + 0.085 * smooth((-x - 0.62) / 0.06)


def ship(seed=3):
    """A small merchant ship of 1700: three masts, ten sails, every rope. One unit is half her length."""
    G = Lines(seed)
    r = G.r
    X = np.linspace(-0.93, 0.955, 60)
    # hull: 0 .. 0.42 of the work (the first night)
    G.add(np.stack([X, sheer(X)], 1), 0.013, 1.0, (0.00, 0.09), twice=1)
    G.add(np.stack([X[2:-2], sheer(X[2:-2]) - 0.035], 1), 0.007, 0.8, (0.03, 0.12))
    G.add(_arc((-0.93, float(sheer(np.array(-0.93)))), (-0.66, -0.02), 0.22), 0.013, 1.0, (0.08, 0.12), twice=1)
    G.add([(0.955, float(sheer(np.array(0.955)))), (0.945, 0.38), (0.90, 0.16), (0.80, -0.02)], 0.013, 1.0, (0.10, 0.14), twice=1)
    for k, q in enumerate((0.20, 0.40, 0.60, 0.80)):            # the wales
        xa, xb = -0.90 + 0.22 * q ** 1.5, 0.945 - 0.12 * q ** 1.4
        x = np.linspace(xa, xb, 50)
        base = 0.235 + 0.10 * x * x
        G.add(np.stack([x, base * (1 - q) - 0.02 * q - 0.015 * S(q * 3)], 1), 0.008 if k != 1 else 0.012, 0.85, (0.13 + 0.02 * k, 0.20 + 0.02 * k))
    for _ in range(260):                                        # shade: strokes along and across the planks, darker towards the stern
        x = -0.86 + 1.76 * r.random() ** 0.8
        q = r.random()
        y = (0.235 + 0.10 * x * x) * (1 - q)
        ln = r.uniform(0.05, 0.17)
        G.add(_arc((x, y), (x + ln, y + 0.02 * x * ln / 0.1 - 0.004), r.normal() * 0.03, 8), r.uniform(0.005, 0.012), r.uniform(0.30, 0.85) * (0.80 + 0.35 * x), (0.20 + 0.14 * r.random(), 0.0), twice=0)
    for _ in range(9):
        x = r.uniform(-0.6, 0.7)
        G.smear(_arc((x - 0.24, r.uniform(0.02, 0.18)), (x + 0.24, r.uniform(0.02, 0.18)), 0.03, 10), 0.115, 0.44, (0.22 + 0.1 * r.random(), 0.0), "hull")
    for x in np.linspace(-0.60, 0.72, 27):                      # the posts of the rail
        y = float(sheer(np.array(x)))
        G.add([(x, y), (x + 0.002, y + 0.038)], 0.006, 0.85, (0.28 + 0.03 * x, 0.0), twice=0)
    G.add(np.stack([X[8:-9], sheer(X[8:-9]) + 0.040], 1), 0.007, 0.85, (0.28, 0.33))
    for k in range(3):                                          # the stern: three windows, a lantern
        x0, y0 = 0.60 + 0.115 * k, 0.335 + 0.022 * k
        P = np.array(((0, 0), (0.070, 0.012), (0.070, 0.092), (0, 0.080), (0, 0))) + (x0, y0)
        G.add(P, 0.007, 0.95, (0.30 + 0.01 * k, 0.34), twice=0), G.add([P[0] + (0.035, 0.006), P[3] + (0.035, 0.006)], 0.005, 0.8, (0.32, 0.35), twice=0), G.add([P[0] + (0, 0.04), P[1] + (0, 0.04)], 0.005, 0.8, (0.32, 0.35), twice=0)
    G.add([(0.955, 0.60), (0.985, 0.70)], 0.007, 0.9, (0.33, 0.35)), G.add([(0.965, 0.70), (1.005, 0.70), (1.0, 0.755), (0.97, 0.755), (0.965, 0.70)], 0.007, 0.9, (0.34, 0.36))
    G.add([(-0.92, 0.36), (-1.36, 0.63)], 0.013, 1.0, (0.35, 0.38), twice=1), G.add([(-0.94, 0.33), (-1.08, 0.40), (-1.05, 0.455)], 0.008, 0.9, (0.36, 0.39))
    # masts and yards: 0.40 .. 0.55
    masts = ((-0.50, 1.50, 0.022), (0.02, 1.86, 0.026), (0.60, 1.36, 0.018))
    for k, (x, h, w) in enumerate(masts):
        y0 = float(sheer(np.array(x)))
        for s in (-1, 1):
            G.add([(x + s * w / 2, y0), (x + s * w / 3 + 0.010, (y0 + h) / 2), (x + 0.016 + s * w / 6, h)], 0.007, 0.95, (0.40 + 0.03 * k, 0.45 + 0.03 * k), "rig")
        G.smear([(x, y0), (x + 0.016, h)], w * 1.05, 0.55, (0.42 + 0.03 * k, 0.46 + 0.03 * k), "rig")
        yt = y0 + (h - y0) * 0.56                               # the top
        G.add([(x - 0.060, yt), (x + 0.075, yt), (x + 0.060, yt - 0.030), (x - 0.045, yt - 0.030), (x - 0.060, yt)], 0.007, 0.95, (0.46, 0.49), "rig")

    def square(xm, yt, yb, wt, wb, t, bul):
        """A square sail in three-quarter view: the wind comes from the right."""
        n = 16
        vv = np.linspace(0, 1, n)

        def edge(s, f):
            b = (bul * S(PI * 0.62) if f else 0.012)
            off = -(bul if f else 0.010) * np.sin(PI * (0.10 + 0.80 * vv)) + (0.0 if f else 0.008 * np.sin(9 * vv + 3 * s))
            x_ = xm + s * (wt + (wb - wt) * vv) + off * (1.25 - 0.45 * s) - b * 0
            y_ = yt + (yb - yt) * vv + (0.045 * s * s * 0 + (0.030 * vv * (1 - s * s) if f else -0.020 * vv * (1 - s * s) + 0.012 * vv * S(7 * s)))
            return np.stack([x_, y_], 1)
        G.add([(xm - wt - 0.045, yt + 0.004), (xm, yt + 0.016), (xm + wt + 0.045, yt + 0.004)], 0.012, 1.0, (t, t + 0.03), "rig", twice=1)
        for s in (-1.0, 1.0):
            G.add(edge(s, 0), 0.009, 0.95, (t + 0.02, t + 0.05), "sail", edge(s, 1))
        ss = np.linspace(-1, 1, 14)
        lo = [np.array([edge(q, f)[-1] for q in ss]) for f in (0, 1)]
        G.add(lo[0], 0.010, 0.95, (t + 0.03, t + 0.06), "sail", lo[1], twice=1)
        for s in (-0.66, -0.33, 0.0, 0.33, 0.66):               # the seams of the cloth
            G.add(edge(s, 0)[1:-1], 0.0045, 0.50, (t + 0.05, t + 0.08), "sail", edge(s, 1)[1:-1], twice=0)
        for q in (0.30, 0.42):                                  # reef lines
            row = [np.array([edge(z, f)[int(q * (n - 1))] for z in ss[1:-1]]) for f in (0, 1)]
            G.add(row[0], 0.004, 0.50, (t + 0.06, t + 0.08), "sail", row[1], twice=0)
        for _ in range(34):                                     # shade in the hollow, at the lee side
            s, a_ = r.uniform(0.15, 0.95), r.uniform(0.05, 0.75)
            i0 = int(a_ * (n - 1))
            i1 = min(n - 1, i0 + r.integers(3, 6))
            G.add(edge(s, 0)[i0:i1 + 1], r.uniform(0.006, 0.013), r.uniform(0.22, 0.50), (t + 0.05 + 0.03 * r.random(), 0.0), "sail", edge(s, 1)[i0:i1 + 1], twice=0)
        for s in (0.45, 0.80):
            G.smear(edge(s, 0), wb * 0.36, 0.42, (t + 0.06, 0.0), "sail", edge(s, 1))
    square(-0.50, 0.95, 0.50, 0.21, 0.25, 0.56, 0.115), square(-0.49, 1.35, 1.02, 0.14, 0.20, 0.60, 0.085)
    square(0.02, 1.08, 0.46, 0.25, 0.29, 0.63, 0.135), square(0.03, 1.52, 1.15, 0.17, 0.24, 0.67, 0.095), square(0.034, 1.75, 1.57, 0.10, 0.15, 0.71, 0.055)
    square(0.61, 1.27, 0.98, 0.10, 0.155, 0.73, 0.070)
    # the slanting sail on the last mast, and two on the bowsprit
    for A_, B_, C_, bl, t in (((0.44, 0.60), (0.80, 1.00), (0.93, 0.62), 0.05, 0.75), ((-1.33, 0.635), (-0.56, 1.20), (-0.72, 0.56), 0.07, 0.77), ((-1.12, 0.51), (-0.56, 0.92), (-0.66, 0.47), 0.05, 0.79)):
        P = [np.array(q, float) for q in (A_, B_, C_)]
        for (a, b), k in (((0, 1), 0.2), ((1, 2), 1.0), ((2, 0), 0.8)):
            G.add(_arc(P[a], P[b], 0.01), 0.009, 0.95, (t, t + 0.03), "sail", _arc(P[a], P[b], -bl * k * 1.4), twice=0.6)
        for q in (0.25, 0.5, 0.75):
            a, b = P[0] + (P[1] - P[0]) * q, P[2] + (P[1] - P[2]) * q
            G.add(_arc(a, b, 0.0), 0.0045, 0.5, (t + 0.03, t + 0.05), "sail", _arc(a, b, bl * 0.6), twice=0)
        for _ in range(12):
            q, w0 = r.random(), r.uniform(0.35, 0.8)
            a, b = P[0] + (P[1] - P[0]) * q, P[2] + (P[1] - P[2]) * q
            G.add(_arc(a + (b - a) * w0, a + (b - a) * min(1, w0 + 0.2), 0.0, 8), 0.009, 0.36, (t + 0.03, 0.0), "sail", twice=0)
    # every rope: 0.82 .. 0.97
    for k, (x, h, w) in enumerate(masts):
        y0 = float(sheer(np.array(x)))
        yt = y0 + (h - y0) * 0.56 - 0.03
        feet = [x + 0.03 + 0.036 * j for j in range(6)]
        for j, f in enumerate(feet):                            # the shrouds
            G.add([(f, float(sheer(np.array(f))) + 0.02), (x + 0.012, yt)], 0.0042, 0.80, (0.82 + 0.012 * k + 0.004 * j, 0.0), "rig", twice=0)
        for q in np.linspace(0.10, 0.88, 13):                   # and their steps
            a = np.array((feet[0], y0 + 0.02)) * (1 - q) + np.array((x + 0.012, yt)) * q
            b = np.array((feet[-1], float(sheer(np.array(feet[-1]))) + 0.02)) * (1 - q) + np.array((x + 0.012, yt)) * q
            G.add([a, b], 0.0036, 0.70, (0.86 + 0.01 * k, 0.0), "rig", twice=0)
        for s in (0.05, 0.11):
            G.add([(x + s, yt + 0.03), (x + 0.018, h - 0.06)], 0.0036, 0.7, (0.88, 0.0), "rig", twice=0)
    for a, b in (((-0.485, 1.47), (-1.35, 0.625)), ((-0.485, 1.20), (-1.12, 0.49)), ((0.035, 1.82), (-0.47, 1.10)), ((0.03, 1.12), (-0.46, 0.36)), ((0.615, 1.32), (0.04, 1.10)), ((0.61, 0.98), (0.06, 0.40)), ((0.62, 1.30), (0.95, 0.63)),
                 ((-0.75, 1.36), (-0.40, 0.42)), ((-0.76, 0.96), (-0.88, 0.44)), ((0.31, 1.09), (0.56, 0.47)), ((0.23, 1.53), (0.56, 0.90)), ((-0.24, 0.96), (0.0, 1.10)), ((-0.30, 1.09), (-0.47, 1.28)), ((0.76, 1.28), (0.95, 0.64)), ((0.17, 1.76), (0.58, 1.20))):
        G.add(_arc(a, b, 0.012), 0.0038, 0.78, (0.90 + 0.05 * r.random(), 0.0), "rig", _arc(a, b, -0.020), twice=0.1)
    for x, h, ln in ((-0.484, 1.50, 0.20), (0.036, 1.86, 0.30), (0.616, 1.36, 0.17)):    # the pennants
        n = 16
        u = np.linspace(0, 1, n)
        for s in (0, 1):
            slack = np.stack([x + 0.012 * np.sin(5 * u) + 0.018 * s * (1 - u), h - ln * 0.8 * u], 1)
            full = np.stack([x - ln * u, h + 0.02 + 0.030 * (s - 0.5) * 2 * (1 - u) + 0.022 * np.sin(5.5 * u + 0.4) * u], 1)
            G.add(slack, 0.007, 0.95, (0.955, 0.975), "flag", full, twice=0)
        G.smear(np.stack([x + 0.009 + 0.012 * np.sin(5 * u), h - ln * 0.75 * u], 1), 0.026, 0.60, (0.965, 0.0), "flag", np.stack([x - ln * 0.9 * u, h + 0.02 + 0.022 * np.sin(5.5 * u + 0.4) * u], 1))
    return G.L


def lady():
    """Herself, drawn: a scarf round her head, a shawl, a wide skirt. The feet are at (0, 0), she is 0.30 high. full = she waves."""
    G = Lines(9)
    r = G.r
    a = np.linspace(0, 2 * PI, 22)
    G.add(np.stack([0.021 * np.cos(a), 0.262 + 0.027 * np.sin(a)], 1), 0.006, 1.0, (0.0, 0.15), "her", twice=1)
    G.add(np.stack([-0.002 + 0.029 * np.cos(a[:12]), 0.272 + 0.024 * np.sin(a[:12])], 1), 0.010, 1.0, (0.1, 0.2), "her", twice=1)
    G.add([(0.022, 0.285), (0.045, 0.300), (0.052, 0.282), (0.028, 0.277)], 0.007, 1.0, (0.15, 0.25), "her")
    G.add([(-0.004, 0.238), (-0.006, 0.226)], 0.010, 0.9, (0.2, 0.25), "her", twice=0)
    G.add([(-0.045, 0.190), (-0.020, 0.222), (0.012, 0.224), (0.044, 0.192), (0.030, 0.140), (-0.026, 0.146), (-0.045, 0.190)], 0.008, 1.0, (0.2, 0.4), "her")
    for k in range(9):
        x = -0.038 + 0.0085 * k
        G.add([(x, 0.205 - 0.3 * abs(x)), (x + 0.012, 0.150)], 0.007, 0.70, (0.3, 0.45), "her", twice=0)
    G.add([(-0.022, 0.146), (-0.050, 0.070), (-0.082, 0.004), (0.0, -0.004), (0.080, 0.006), (0.048, 0.076), (0.026, 0.142)], 0.008, 1.0, (0.4, 0.7), "her", twice=1)
    for k in range(10):
        q = -1 + 2 * k / 9
        G.add(_arc((0.018 * q, 0.140), (0.072 * q, 0.010), 0.03 * q), 0.005, 0.65, (0.6, 0.85), "her", twice=0)
    arm, up = [(-0.040, 0.198), (-0.062, 0.160), (-0.052, 0.118)], [(-0.038, 0.202), (-0.074, 0.232), (-0.082, 0.285)]
    G.add(arm, 0.010, 1.0, (0.5, 0.7), "her", up, twice=1)
    G.add([(0.040, 0.196), (0.060, 0.158), (0.044, 0.120)], 0.010, 1.0, (0.55, 0.75), "her", twice=1)
    return G.L


def coal(name="u_coal", grain=1.0):
    """Charcoal on rough stone: it only takes where the stone is high. Point attribute "ink": how hard the hand pressed."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = (0.010, 0.0095, 0.010, 1), 0.92, 0.10
    at, tc, n1, n2, ad, mu, sb, cl = N("Attribute"), N("TexCoord"), N("TexNoise"), N("TexNoise"), N("Math"), N("Math"), N("Math"), N("Math")
    at.attribute_name = "ink"
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 210 / grain, 2, 34 / grain, 3
    ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"])
    ad.operation, ad.inputs[1].default_value = "MULTIPLY_ADD", 0.55
    ln(n1.outputs["Fac"], ad.inputs[0])
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", 0.45
    ln(n2.outputs["Fac"], mu.inputs[0]), ln(mu.outputs[0], ad.inputs[2])       # 0.25 .. 0.75
    sb.operation = "SUBTRACT"
    hb = N("Math")
    hb.operation, hb.inputs[1].default_value, hb.inputs[2].default_value = "MULTIPLY_ADD", 0.50, 0.335
    ln(at.outputs["Fac"], hb.inputs[0]), ln(hb.outputs[0], sb.inputs[0]), ln(ad.outputs[0], sb.inputs[1])
    cl.operation, cl.use_clamp, cl.inputs[1].default_value = "MULTIPLY", True, 5.5
    ln(sb.outputs[0], cl.inputs[0])
    gt = N("Math")                                              # no ink, no grain
    gt.operation, gt.use_clamp, gt.inputs[1].default_value = "MULTIPLY", True, 12.0
    ln(at.outputs["Fac"], gt.inputs[0])
    en = N("Math")
    en.operation = "MULTIPLY"
    ln(cl.outputs[0], en.inputs[0]), ln(gt.outputs[0], en.inputs[1]), ln(en.outputs[0], p.inputs["Alpha"])
    return m


class Drawing:
    """The ship, the sea round her and the woman on her deck, as one mesh of ribbons.
    set(place, u, v, k, prog, full, t, alive, sea, her, wave, clip, fade): place = on_wall or flat_at(M); (u, v) = the water line amidships; k = half her length in metres."""

    def __init__(self, name, m, seed=3, n=26, grain=1.0):
        L = ship(seed)
        nh = len(L)
        L = L + lady()
        self.n = n
        self.P0, self.P1 = np.array([_res(q[0], n) for q in L]), np.array([_res(q[1], n) for q in L])
        self.w, self.a = np.array([q[2] for q in L]), np.array([q[3] for q in L])
        self.t0 = np.array([q[4][0] for q in L])
        self.t1 = np.array([max(q[4][1], q[4][0] + 0.012) for q in L])
        self.g = np.array([q[5] for q in L])
        self.her = np.arange(len(L)) >= nh
        r = np.random.default_rng(seed + 50)
        NW, self.nw = 34, n * 3                                 # the sea: 34 long lines are kept apart, they have more points
        self.wv = [(r.uniform(-1.0, 1.0), -0.02 - 0.42 * (j / NW) ** 1.15 + 0.01 * r.normal(), r.uniform(0.18, 0.55), r.uniform(0, 6), r.uniform(0.005, 0.011), r.uniform(0.55, 0.95)) for j in range(NW)]
        self.J = r.normal(size=(5, len(L), 5, 2))
        self.O = r.uniform(0.0, 1.0, len(L) + NW)
        self.pr = 0.82 + 0.18 * np.sin(np.linspace(0, 9, n)[None] * r.uniform(0.6, 1.8, (len(L), 1)) + r.uniform(0, 6, (len(L), 1)))
        ns, nv = len(L), NW
        F = []
        for s in range(ns):
            b = s * n * 2
            F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(n - 1)]
        q0 = ns * n * 2
        for s in range(nv):
            b = q0 + s * self.nw * 2
            F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(self.nw - 1)]
        self.N = q0 + nv * self.nw * 2
        self.m = coal(name + "_coal", grain)
        self.o = E.solid(name, np.zeros((self.N, 3)), F, self.m, None, False)
        self.o.data.attributes.new("ink", "FLOAT", "POINT")
        self.o.visible_shadow = False

    def tip(self, prog, u, v, k):
        """Where on the wall the charcoal is at this moment: the front of the strongest line that is being drawn."""
        P, w = [], []
        for d in (-0.012, -0.006, 0.0, 0.006, 0.012):
            f = (prog + d - self.t0) / (self.t1 - self.t0)
            on = np.where((f > 0) & (f <= 1) & ~self.her)[0]
            if len(on) == 0:
                on = np.array([int(np.argmin(np.abs(self.t0 - prog - d) + self.her * 9))])
            i = on[np.argmax(self.w[on] * (self.t1 - self.t0)[on])]
            P.append(self.P0[i, int(np.clip(f[i], 0, 1) * (self.n - 1))])
        return np.mean(P, 0) * k + np.array((u, v))

    def _strip(self, P, w, a, lift, place):
        """P (s, n, 2) -> verts and ink."""
        T = np.gradient(P, axis=1)
        T /= np.linalg.norm(T, axis=2)[..., None] + 1e-9
        N = np.stack([-T[..., 1], T[..., 0]], -1) * w[..., None] / 2
        Q = np.stack([P - N, P + N], 2).reshape(-1, 2)
        lf = np.broadcast_to(lift[:, None, None], (P.shape[0], P.shape[1], 2)).reshape(-1)
        return place(Q[:, 0], Q[:, 1], lf), np.repeat(a.reshape(-1), 2)

    def set(self, place=None, u=0.0, v=0.80, k=0.92, prog=1.0, full=0.0, t=0.0, alive=0.0, sea=0.0, her=0.0, wave=0.0, clip=None, fade=1.0, rock=0.0, at=(0.70, 0.40), lift=0.006, deep=1.0, seaw=1.0, bold=1.0):
        """prog: how much of the ship is drawn; her: how much of the woman; sea: strength of the waves; clip: nothing is seen left of this u; rock: angle; deep: how far down the sea goes."""
        if place is None:
            self.o.location = (0, 0, -300)
            return
        self.o.location = (0, 0, 0)
        n = self.n
        s = np.linspace(0, 1, n)
        j = int(t * 7) % 5 if alive > 0 else 0
        c5 = np.linspace(0, 1, 5)
        hat = np.clip(1 - np.abs(s[:, None] - c5[None]) * 4, 0, 1)                  # (n, 5)
        jit = np.einsum("ni,sid->snd", hat, self.J[j]) * (0.0022 if alive <= 0 else 0.0022 + 0.0012 * alive)
        f = np.where(self.her, wave, full)[:, None, None]
        P = self.P0 + (self.P1 - self.P0) * f
        fl = (self.g == "flag")[:, None]
        sl = (self.g == "sail")[:, None]
        P[..., 1] += fl * full * alive * 0.024 * np.sin(6.5 * s[None] - 9 * t + self.P0[:, :1, 0] * 3) * s[None]
        P[..., 0] += sl * full * alive * 0.007 * np.sin(3.1 * t + 5 * P[..., 1]) * np.sin(PI * s)[None]
        h = self.her
        P[h] = P[h] * 1.10 + np.array(at)
        P = P + jit
        c_, s_ = C(rock), S(rock)
        P = np.stack([P[..., 0] * c_ - P[..., 1] * s_, P[..., 0] * s_ + P[..., 1] * c_ + 0.018 * alive * S(1.7 * t)], -1)
        f_ = np.clip((np.where(h, her, prog) - self.t0) / (self.t1 - self.t0), 0, 1)
        end = smooth((f_[:, None] * 1.06 - s[None]) / 0.05) * (f_[:, None] > 0)
        tap = np.clip(np.minimum(s, 1 - s) * 9, 0, 1) ** 0.6
        a = self.a[:, None] * self.pr * (0.45 + 0.55 * tap[None]) * end * fade
        wd = np.maximum(self.w[:, None] * (0.55 + 0.45 * tap[None]), 0.0034 / max(0.2, k)) * (0.90 + 0.2 * self.pr)
        W = P * k + np.array((u, v))
        wd = wd * bold
        self.last = (W, f_)
        if clip is not None:
            a = a * np.clip((W[..., 0] - clip) / 0.04, 0, 1)
        X0, I0 = self._strip(W, wd * k, a, lift + 0.004 * self.O[:len(P)], place)
        # the sea
        z = np.linspace(-0.5, 0.5, self.nw)
        Q, A, WW = [], [], []
        for q, (x, y, ln, ph, w, dark) in enumerate(self.wv):
            d = 1 - y * 1.2
            xx = x * 1.55 * seaw + ln * z * 1.15 * d
            if alive > 0:                                       # the lines run to the right: she sails to the left
                sh = (0.16 * t * alive * d + ph) % 1.0
                xx = xx + (sh - 0.5) * 0.45
                dark = dark * S(PI * sh) ** 0.6
            am = (0.012 + 0.020 * sea) * d
            yy = y * deep + am * (np.abs(np.sin(xx * 15 / d + ph + 1.3 * t * alive)) - 0.5) + 0.010 * sea * np.sin(xx * 4 + ph - 2 * t * alive)
            Q.append(np.stack([xx, yy], 1)), WW.append(np.full(self.nw, w * d)), A.append(np.full(self.nw, dark) * np.clip(np.minimum(z + 0.5, 0.5 - z) * 8, 0, 1) * min(1.0, sea * 1.6) * fade)
        Q, A, WW = np.array(Q) * k + np.array((u, v)), np.array(A), np.array(WW) * k
        if clip is not None:
            A = A * np.clip((Q[..., 0] - clip) / 0.04, 0, 1)
        X1, I1 = self._strip(Q, WW, A, lift + 0.004 * self.O[len(P):], place)
        me = self.o.data
        me.vertices.foreach_set("co", np.concatenate([X0, X1]).astype(np.float32).ravel())
        me.attributes["ink"].data.foreach_set("value", np.concatenate([I0, I1]).astype(np.float32))
        me.update()


# ---------------------------------------------------------------- materials
def rough_wall(name, stone, plaster, k=0.47, soft=0.03, sc=0.85):
    """Coral stone in rows, and what is left of the lime on it. k: the smaller, the more lime."""
    m = BZ.blocks(name, *stone, 0.50, 0.27, 0.8, gap=0.020)
    nt = m.node_tree
    N, ln = (lambda q: nt.nodes.new("ShaderNode" + q)), nt.links.new
    p = nt.nodes["Principled BSDF"]
    src, hs = p.inputs["Base Color"].links[0].from_socket, p.inputs["Normal"].links[0].from_node
    tc, no, rp, n2, mx, cr = N("TexCoord"), N("TexNoise"), N("MapRange"), N("TexNoise"), N("MixRGB"), N("ValToRGB")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = sc, 7, 5.0, 8
    ln(tc.outputs["Object"], no.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"])
    rp.inputs["From Min"].default_value, rp.inputs["From Max"].default_value = k - soft, k + soft
    ln(no.outputs["Fac"], rp.inputs["Value"])
    e = cr.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = 0.30, 0.72, (*plaster[1], 1), (*plaster[0], 1)
    ln(n2.outputs["Fac"], cr.inputs[0]), ln(rp.outputs[0], mx.inputs["Fac"]), ln(src, mx.inputs["Color1"]), ln(cr.outputs[0], mx.inputs["Color2"]), ln(mx.outputs[0], p.inputs["Base Color"])
    h0 = hs.inputs["Height"].links[0].from_socket               # the lime is smoother, and it lies on top
    a, b, c = N("Math"), N("Math"), N("Math")
    a.operation, b.operation, b.inputs[1].default_value, c.operation = "MULTIPLY", "MULTIPLY_ADD", 0.30, "ADD"
    iv = N("Math")
    iv.operation, iv.inputs[0].default_value = "SUBTRACT", 1.0
    ln(rp.outputs[0], iv.inputs[1]), ln(h0, a.inputs[0]), ln(iv.outputs[0], a.inputs[1]), ln(n2.outputs["Fac"], b.inputs[0]), ln(rp.outputs[0], b.inputs[2])
    ln(a.outputs[0], c.inputs[0]), ln(b.outputs[0], c.inputs[1]), ln(c.outputs[0], hs.inputs["Height"])
    return m


def film(name="u_film"):
    """Water on the floor. Point attribute "wet": 0 dry .. 1. Returns (material, W of the ripples)."""
    m, W, st = KH.water(name, 0.10)
    nt = m.node_tree
    for q in nt.nodes:
        if q.type == "MAPPING":
            q.inputs["Scale"].default_value = (5.0, 5.0, 1)
    p = nt.nodes["Principled BSDF"]
    out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
    if out.inputs["Surface"].links[0].from_node is not p:       # no haze indoors
        nt.links.new(p.outputs[0], out.inputs["Surface"])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "wet"
    nt.links.new(at.outputs["Fac"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.06
    return m, W


def mats():
    m = AN.mats()
    for k, q in KH.mats().items():
        m.setdefault(k, q)
        m["k_" + k] = q
    n, g = D.mat, Q.gloss
    cloth = lambda nm, a, b, sc=520, bu=0.15: n(nm, a, 0.92, b, sc, bu)    # noqa: E731
    wd = lambda nm, a, b, al, bu=0.5: U._wood(nm, a, b, al, 1.0, bu)    # noqa: E731
    fe = lambda nm, a, b: BI._metal(n(nm, a, 0.55, b, 26, 0.45), 0.7)    # noqa: E731
    coral, lime = ((0.250, 0.205, 0.145), (0.150, 0.120, 0.086), (0.085, 0.070, 0.052)), ((0.480, 0.405, 0.290), (0.330, 0.270, 0.185))
    m.update(
        cellb=rough_wall("u_cellb", coral, lime, 0.40), cell=rough_wall("u_cell", coral, lime, 0.52), vault=rough_wall("u_vault", coral, ((0.33, 0.275, 0.195), (0.22, 0.18, 0.125)), 0.50),
        flag=BZ.blocks("u_flag", (0.200, 0.170, 0.128), (0.120, 0.102, 0.080), (0.050, 0.042, 0.034), 0.66, 0.52, 0.6, flat=True, gap=0.016), oakd=wd("u_oakd", (0.150, 0.086, 0.046), (0.074, 0.042, 0.024), "z", 0.7),
        oakh=wd("u_oakh", (0.150, 0.086, 0.046), (0.074, 0.042, 0.024), "y", 0.7), oakb=wd("u_oakb", (0.100, 0.062, 0.036), (0.050, 0.031, 0.019), "x", 0.7), ironb=fe("u_ironb", (0.060, 0.052, 0.046), (0.090, 0.044, 0.024)), keym=n("u_keym", (0.330, 0.285, 0.230), 0.38, (0.200, 0.140, 0.095), 60, 0.3),
        hskin=RU.skin("u_hskin", (0.215, 0.108, 0.062), (0.178, 0.086, 0.049), (0.245, 0.084, 0.064), (0.060, 0.026, 0.018), 0.05), hnail=n("u_hnail", (0.360, 0.215, 0.160), 0.28, (0.310, 0.180, 0.130), 30),
        hhair=g(n("u_hhair", (0.012, 0.009, 0.008), 0.5, (0.006, 0.005, 0.005), 900), 0.45, 0.4), linen_=cloth("u_linen", (0.560, 0.510, 0.420), (0.470, 0.420, 0.335)), skirt_=cloth("u_skirt", (0.520, 0.465, 0.370), (0.430, 0.375, 0.290), 380, 0.2),
        sea=cloth("u_sea", (0.028, 0.105, 0.225), (0.016, 0.066, 0.150), 430, 0.22), coat=cloth("u_coat", (0.150, 0.088, 0.052), (0.098, 0.057, 0.034), 300, 0.35), cuff=cloth("u_cuff", (0.250, 0.052, 0.040), (0.180, 0.034, 0.028), 300, 0.3),
        coalm=n("u_coalm", (0.020, 0.019, 0.020), 0.75, (0.008, 0.008, 0.009), 60, 0.9), sooty=n("u_sooty", (0.030, 0.026, 0.025), 0.9, (0.130, 0.080, 0.056), 38, 0.1), clay_=n("u_clay", (0.300, 0.135, 0.070), 0.8, (0.215, 0.092, 0.048), 12, 0.3),
        strawm=n("u_straw", (0.330, 0.240, 0.120), 0.95, (0.200, 0.138, 0.066), 90, 0.7), wool_=cloth("u_wool", (0.200, 0.165, 0.120), (0.130, 0.105, 0.076), 160, 0.5), candle_=n("u_candle", (0.66, 0.57, 0.40), 0.45, (0.55, 0.46, 0.31), 20, 0.1),
    )
    m["pane_"] = Q.pane("u_pane", 0.10)[0]
    m["film"], m["filmW"] = film()
    return m


# ---------------------------------------------------------------- small things
class Light:
    """The jailer's lantern: a tin box with four panes and a candle. The origin is under it, 0.34 high with the ring. set(M, on, t)."""

    def __init__(self, m, name="lt"):
        r = self.root = H.empty(name)
        w = 0.052
        bx(name + "_b", (0, 0, 0.008), (0.125, 0.125, 0.016), m["ironb"], r, 0.004), bx(name + "_t", (0, 0, 0.188), (0.128, 0.128, 0.010), m["ironb"], r, 0.004)
        for x in (-1, 1):
            for y in (-1, 1):
                bx(name + "_p", (x * w, y * w, 0.100), (0.009, 0.009, 0.170), m["ironb"], r, 0.002)
        for a in range(4):
            q = bx(name + "_g", (0, 0, 0), (0.096, 0.0012, 0.168), m["pane_"], r, 0)
            q.matrix_local = rot(PI / 2 * a, 4, "Z") @ tr((0, w, 0.100))
            q.visible_shadow = False
            D.tube(name + "_w", [V3((-0.048, w + 0.004, 0.100)), V3((0.048, w + 0.004, 0.100))], 0.0018, m["ironb"], q.parent).matrix_local = rot(PI / 2 * a, 4, "Z")
        lathe(name + "_c", [(0.0001, 0.262), (0.014, 0.258), (0.018, 0.240), (0.030, 0.232), (0.074, 0.195), (0.076, 0.190), (0.0001, 0.190)], m["ironb"], r, n=28)
        D.tube(name + "_r", [V3((C(a) * 0.034, 0, 0.292 + S(a) * 0.034)) for a in [2 * PI * i / 28 for i in range(29)]], 0.0036, m["ironb"], r)
        lathe(name + "_k", [(0.0001, 0.094), (0.010, 0.094), (0.012, 0.090), (0.012, 0.016), (0.0001, 0.016)], m["candle_"], r, n=24)
        fm, self.fk = V.emit(name + "_f", (1.0, 0.56, 0.16), 5.0)
        self.fl = lathe(name + "_fl", [(0.0004, 0.096), (0.0044, 0.103), (0.0062, 0.110), (0.0052, 0.121), (0.0028, 0.133), (0.0001, 0.147)], fm, r, n=20)
        self.fl.visible_shadow = self.fl.visible_diffuse = False
        self.halo = HU.halo(name + "_h", (1.0, 0.50, 0.17))
        self.li = BZ.lamp(name + "_l", "POINT", (1.0, 0.60, 0.28), 0.0, 0.020, False)
        self.set()

    def set(self, M=None, on=1.0, t=0.0, e=9.0, cam=None, halo=0.30):
        if M is None:
            self.root.matrix_world, self.li.data.energy = FAR, 0.0
            self.halo(None, None, 0, 0) if False else self.halo((0, -400, 0), (0, 0, 0), 0.1, 0.0)
            return
        self.root.matrix_world = M
        fk = 1 + 0.07 * S(11 * t) * S(3.7 * t + 1) + 0.04 * S(23 * t)
        self.fk.inputs["Emission Strength"].default_value = 5.0 * on
        self.fl.scale = (1, 1, max(0.01, on * fk))
        p = M @ V3((0, 0, 0.120))
        self.li.location, self.li.data.energy = p, e * on * fk
        self.halo(tuple(p), cam if cam is not None else (0, 0, 0), 0.26, halo * on * fk)


def stick(m, name="u_stick", L=0.075, r=0.0075):
    """A stub of charcoal along +Z, broken at both ends."""
    q = random.Random(4)
    rows = []
    for i in range(12):
        u = i / 11
        k = r * (1.0 - 0.25 * u) * (0.55 + 0.45 * min(1, min(u, 1 - u) * 9))
        rows.append([(C(a) * k * (1 + 0.14 * noise.noise((C(a) * 2, S(a) * 2, u * 7))), S(a) * k * (1 + 0.14 * noise.noise((C(a) * 2, S(a) * 2, u * 7 + 3))), (u - 0.5) * L + q.uniform(-0.0008, 0.0008)) for a in [2 * PI * j / 14 for j in range(14)]])
    return D.loft(name, rows, m["coalm"], None)


def key(m, name="u_key"):
    """An iron key as long as a hand: the ring at the origin, the shaft along +Z, the bit at the end to +X."""
    r = H.empty(name)
    D.tube(name + "_r", [V3((C(a) * 0.024, 0, S(a) * 0.019 - 0.014)) for a in [2 * PI * i / 32 for i in range(33)]], 0.0042, m["keym"], r)
    D.tube(name + "_s", [V3((0, 0, 0.004)), V3((0, 0, 0.060)), V3((0, 0, 0.128))], 0.0052, m["keym"], r)
    lathe(name + "_c", [(0.0001, 0.006), (0.0085, 0.008), (0.0095, 0.014), (0.0065, 0.019), (0.0085, 0.024), (0.0001, 0.027)], m["keym"], r, n=20)
    for x, z, w, h in ((0.0145, 0.121, 0.021, 0.007), (0.0110, 0.112, 0.014, 0.012), (0.0145, 0.102, 0.021, 0.008), (0.0205, 0.112, 0.006, 0.005)):
        bx(name + "_b", (x, 0, z), (w, 0.0042, h), m["keym"], r, 0.0008)
    return r


# ---------------------------------------------------------------- the cell
class Cell:
    """One room in the wall of the fort. set(t, door, wet): the door swings out into the passage (0 shut), wet = how far the water has come over the floor."""

    def __init__(self, m):
        r = self.root = H.empty("cl")
        top = lambda x: CH + 0.62 * math.sqrt(max(0.0, 1 - (x / XW) ** 2))    # noqa: E731
        E.wall("cl_back", -XW, XW, CH, [], m["cellb"], r, 0.0025, 3.0, 0.09, 0.0, top).location = (0, YB, 0)
        E.wall("cl_front", -XW, XW, CH, [], m["cell"], r, 0.012, 5.0, 0.09, 0.0, top).matrix_local = tr((0, -YF, 0)) @ rot(PI, 4, "Z")
        E.wall("cl_left", -YF, YB, CH, [WIN], m["cellb"], r, 0.0025, 7.0, 0.075, 0.62).matrix_local = tr((-XW, 0, 0)) @ rot(PI / 2, 4, "Z")
        E.wall("cl_right", -YB, YF, CH, [(-DOOR[1], -DOOR[0], 0.0, DOOR[2])], m["cell"], r, 0.012, 9.0, 0.08, 0.34).matrix_local = tr((XW, 0, 0)) @ rot(-PI / 2, 4, "Z")
        V.grid("cl_vault", 60, 60, lambda u, v: (XW * np.cos(PI * u), -YF - 0.02 + (YB + YF + 0.04) * v, CH + 0.62 * np.sin(PI * u) + 0.012 * V.nz(u * 9, v * 9, 1.0)), m["vault"]).parent = r
        V.grid("cl_floor", 90, 100, lambda u, v: (-XW - 0.35 + (2 * XW + 0.70) * u, -YF - 0.35 + (YB + YF + 0.70) * v, 0.006 * V.nz(u * 7, v * 8, 1.0)), m["flag"]).parent = r
        for k in range(4):                                      # the window: bars, a sill
            y = WIN[0] + (WIN[1] - WIN[0]) * (k + 0.5) / 4
            D.tube("cl_bar", [V3((-XW - 0.30, y, WIN[2] - 0.03)), V3((-XW - 0.30, y, WIN[3] + 0.03))], 0.0125, m["ironb"], r)
        D.tube("cl_bar", [V3((-XW - 0.30, WIN[0] - 0.03, 1.72)), V3((-XW - 0.30, WIN[1] + 0.03, 1.72))], 0.0100, m["ironb"], r)
        # the door: planks, a small hole with bars, straps and nails; it hangs at y = DOOR[1] and opens into the passage
        w = DOOR[1] - DOOR[0]
        h = self.hinge = H.empty("cl_hinge", r, (XW + 0.10, DOOR[1], 0))
        q = random.Random(5)
        n = 7
        self.hole = (-w / 2 - w / 14 * 1.0, 1.36, 1.60)
        for i in range(n):
            y = -w * (i + 0.5) / n
            for z0, z1 in (((0.012, 1.36), (1.60, DOOR[2] - 0.01)) if i in (2, 3, 4) else ((0.012, DOOR[2] - 0.01),)):
                bx("cl_plank", (q.uniform(-0.002, 0.002), y, (z0 + z1) / 2), (0.060, w / n - 0.004, z1 - z0), m["oakd"], h, 0.005)
        for z in (0.32, 1.02, 1.74):
            bx("cl_strap", (-0.034, -w / 2, z), (0.008, w - 0.05, 0.062), m["ironb"], h, 0.002), bx("cl_strap", (0.034, -w / 2, z), (0.008, w - 0.05, 0.062), m["ironb"], h, 0.002)
            for i in range(n):
                for s in (-1, 1):
                    K.disc("cl_nail", 0.012, m["ironb"], h, 0.0, 0.007, 10).matrix_local = tr((s * 0.037, -w * (i + 0.5) / n, z)) @ rot(s * PI / 2, 4, "Y")
        for y in (-w * 2.95 / n, -w * 4.05 / n):
            D.tube("cl_gb", [V3((0, y, 1.34)), V3((0, y, 1.62))], 0.0080, m["ironb"], h)
        bx("cl_lock", (-0.045, -w + 0.10, 1.12), (0.022, 0.150, 0.190), m["ironb"], h, 0.004), bx("cl_lock", (0.045, -w + 0.10, 1.12), (0.022, 0.150, 0.190), m["ironb"], h, 0.004)
        for s in (-1, 1):
            K.disc("cl_kh", 0.0085, m["cut2"], h, 0.0, 0.0006, 16).matrix_local = tr((s * 0.0565, -w + 0.085, 1.13)) @ rot(s * PI / 2, 4, "Y")
            bx("cl_kh", (s * 0.0567, -w + 0.085, 1.112), (0.0006, 0.007, 0.030), m["cut2"], h, 0)
        bx("cl_lint", (XW + 0.17, (DOOR[0] + DOOR[1]) / 2, DOOR[2] + 0.07), (0.30, w + 0.30, 0.14), m["oakh"], r, 0.01)
        # the passage behind it
        V.grid("cl_pfloor", 20, 40, lambda u, v: (XW + 0.30 + 1.65 * u, -3.0 + 5.4 * v, 0 * u), m["flag"]).parent = r
        E.wall("cl_pwall", -3.0, 2.4, 2.6, [], m["cell"], r, 0.012, 13.0, 0.12).matrix_local = tr((XW + 1.90, 0, 0)) @ rot(-PI / 2, 4, "Z") @ Matrix.Scale(-1, 4, (1, 0, 0))
        bx("cl_pceil", (XW + 1.08, -0.3, 2.64), (1.80, 5.4, 0.08), m["oakb"], r, 0), bx("cl_pend", (XW + 1.0, 2.44, 1.3), (2.0, 0.08, 2.7), m["cell"], r, 0), bx("cl_pend", (XW + 1.0, -3.04, 1.3), (2.0, 0.08, 2.7), m["cell"], r, 0)
        # straw, a blanket, a bowl, a jug: along the right wall
        rr, bm = random.Random(8), bmesh.new()
        for _ in range(2600):
            x, y = 1.18 + rr.gauss(0, 0.20), 1.12 + rr.gauss(0, 0.36)
            if x > XW - 0.04 or y > YB - 0.05:
                continue
            a, L_ = rr.uniform(0, PI), rr.uniform(0.08, 0.22)
            z = 0.010 + 0.075 * math.exp(-((x - 1.22) / 0.26) ** 2 - ((y - 1.12) / 0.55) ** 2) * rr.random() ** 0.5
            d, s_ = V3((C(a), S(a), rr.gauss(0, 0.10))) * L_ / 2, V3((-S(a), C(a), 0)) * 0.0018
            p = V3((x, y, z))
            bm.faces.new([bm.verts.new(p - d - s_), bm.verts.new(p + d - s_), bm.verts.new(p + d + s_), bm.verts.new(p - d + s_)])
        D.obj("cl_straw", bm, m["strawm"], r, shade=False)
        V.grid("cl_blanket", 60, 60, lambda u, v: (0.98 + 0.52 * u + 0.02 * np.sin(9 * v), 1.05 + 0.62 * v, 0.070 + 0.045 * np.sin(PI * u) + 0.020 * V.nz(u * 5, v * 6, 1.0) + 0.010 * np.sin(22 * u + 4 * v) - 0.06 * (np.abs(2 * u - 1) ** 8 + np.abs(2 * v - 1) ** 8).clip(0, 1)), m["wool_"]).parent = r
        lathe("cl_bowl", [(0.0001, 0.006), (0.040, 0.004), (0.070, 0.034), (0.086, 0.058), (0.081, 0.058), (0.064, 0.034), (0.034, 0.014), (0.0001, 0.013)], m["clay_"], r, (1.02, 0.36, 0), 36)
        lathe("cl_jug", [(0.0001, 0.0), (0.060, 0.0), (0.095, 0.070), (0.098, 0.120), (0.070, 0.190), (0.040, 0.225), (0.043, 0.262), (0.052, 0.275), (0.046, 0.275), (0.036, 0.258), (0.0001, 0.20)], m["clay_"], r, (1.34, 0.42, 0), 40)
        # water on the floor
        nx, ny = 150, 170
        x, y = np.meshgrid(np.linspace(-XW + 0.005, XW - 0.005, nx), np.linspace(-YF + 0.005, YB - 0.006, ny))
        self.fx, self.fy = x.ravel(), y.ravel()
        z = 0.010 + 0 * self.fx
        g_ = np.arange(nx * ny).reshape(ny, nx)
        self.film = E.solid("cl_film", np.stack([self.fx, self.fy, z], 1), np.stack([g_[:-1, :-1], g_[:-1, 1:], g_[1:, 1:], g_[1:, :-1]], -1).reshape(-1, 4), m["film"], None)
        self.film.data.attributes.new("wet", "FLOAT", "POINT")
        self.film.visible_shadow = False
        self.fn = 0.55 * V.nz(self.fx, self.fy, 1.1, 21) + 0.30 * V.nz(self.fx, self.fy, 3.7, 22) + 0.10 * V.nz(self.fx, self.fy, 12.0, 23)
        self.W, self.lw = m["filmW"], None
        self.lamp = BZ.lamp("cl_pl", "POINT", (1.0, 0.60, 0.28), 0.0, 0.05, False)
        self.lamp.location = (XW + 1.1, 0.7, 2.0)
        self.set(0)

    def set(self, t, door=0.0, wet=0.0, passage=0.0):
        self.hinge.rotation_euler = (0, 0, door)
        self.lamp.data.energy = passage
        self.W.default_value = 0.8 * t
        self.film.location = (0, 0, 0) if wet > 0 else (0, 0, -300)
        if wet > 0 and wet != self.lw:                          # it comes from the wall with the ship
            a = smooth((wet * 4.6 - (YB - self.fy) + 1.1 * self.fn) / 0.16)
            self.film.data.attributes["wet"].data.foreach_set("value", (0.80 * a).astype(np.float32))
            self.film.data.update()
            self.lw = wet


# ---------------------------------------------------------------- the prisoner
def healface(v):
    """The same clay once more: a wider, softer nose, fuller lips, round cheeks."""
    v = KH.nakface(v)
    P = KH._push
    P(v, (0.0125, -0.094, -0.0215), (0.0034, -0.0006, 0.0), 0.0085), P(v, (0, -0.104, -0.018), (0, 0.0026, -0.0006), 0.013), P(v, (0, -0.095, 0.004), (0, 0.0022, 0), 0.012)
    P(v, (0.012, -0.094, -0.0425), (0.0008, -0.0026, 0.0010), 0.010), P(v, (0.012, -0.092, -0.0545), (0.0008, -0.0030, -0.0010), 0.010)
    P(v, (0.048, -0.052, -0.030), (0.0022, -0.0024, 0.0), 0.022)
    return v


class HealHead(KH.NakHead):
    """Her hair is under a scarf: a band round the brow, folds to the crown, a knot over the left ear; a few curls at the temples."""

    def _hair(self, r, m, grey):
        self.bun = V3(self.on((0, 0.80, 0.60), 0.012))
        self.hair = []
        sc = self.scarf = type(self).CLOTH
        az = np.linspace(-PI, PI, 145)
        edge = np.interp(np.abs(az), (0, 0.5, 0.95, 1.25, 1.55, 1.95, 2.5, PI), (0.475, 0.43, 0.26, 0.08, -0.04, -0.16, -0.38, -0.44))
        pole = np.array((0.05, 0.42, 0.90))
        pole /= np.linalg.norm(pole)
        unit = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        rows = []
        for j in range(26):
            u = j / 25
            row = []
            for a, e in zip(az[:-1], edge[:-1]):
                d = unit(a, e) * (1 - u) + pole * u
                d /= np.linalg.norm(d)
                f = 0.0030 * S(a * 7 + 2.5 * S(3 * u + a) + 5 * u) * S(PI * min(1, u * 1.1)) + 0.0018 * S(a * 17 - 9 * u) * (1 - u)
                row.append(tuple(self.on(d, 0.0075 + 0.0085 * S(PI * min(1, 0.10 + u * 0.9)) ** 0.8 + 0.010 * u + f)))
            rows.append(row)
        self.cloth = D.loft(self.name + "_scarf", rows, sc, self.head, cap=False)
        for k, (de, rad, ph) in enumerate(((0.02, 0.0082, 0.0), (0.105, 0.0076, 2.0))):  # two twisted folds make the band
            P = [V3(self.on(unit(a, e + de + 0.025 * S(3 * a + ph)), 0.0085)) for a, e in zip(az[:-1], edge[:-1])]
            ring = []
            n = len(P)
            for i, p in enumerate(P):
                tg = (P[(i + 1) % n] - P[i - 1]).normalized()
                o = (p - V3(RU.SKULL)).normalized()
                o = (o - tg * o.dot(tg)).normalized()
                b = tg.cross(o)
                ring.append([tuple(p + (o * C(q) + b * S(q)) * rad * (1 + 0.16 * S(3 * q + 26 * i / n * PI + ph))) for q in [2 * PI * h / 14 for h in range(14)]])
            ring.append(ring[0])
            D.loft(f"{self.name}_band{k}", ring, sc, self.head, cap=False)
        kn = V3(self.on(unit(1.42, 0.30), 0.016))               # the knot
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
        for v in bm.verts:
            v.co = V3((v.co.x * 0.013, v.co.y * 0.017, v.co.z * 0.015)) * (1 + 0.12 * noise.noise(v.co * 3) + 0.10 * S(6 * math.atan2(v.co.y, v.co.z)))
        D.obj(self.name + "_knot", bm, sc, self.head).location = kn
        for s, (dx, dy, dz) in enumerate(((0.020, 0.018, -0.075), (0.026, 0.045, -0.055))):
            rw = []
            for i in range(14):
                u = i / 13
                c = kn + V3((dx * u ** 0.7 + 0.004 * S(5 * u), dy * u + 0.003 * S(7 * u), dz * u ** 1.2))
                w = 0.006 + 0.016 * u ** 0.8
                rw.append([tuple(c + V3((0.004 * S(3 * PI * q + 2 * u) * u, (q - 0.5) * 2 * w, 0.006 * (q - 0.5) * u))) for q in np.linspace(0, 1, 9)])
            o = D.loft(f"{self.name}_tail{s}", rw, sc, self.head, cap=False, closed=False)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.0022
        L = []                                                  # curls
        for s in (-1, 1):
            for _ in range(46):
                a = s * r.uniform(1.02, 1.50)
                e = np.interp(abs(a), az[72:], edge[72:]) - r.uniform(0.02, 0.17) * (1.1 - 0.5 * abs(abs(a) - 1.25))
                p = V3(self.on(unit(a, e), 0.0030))
                o = (p - V3(RU.SKULL)).normalized()
                t1 = o.cross(V3((0, 0, 1))).normalized()
                t2 = o.cross(t1)
                R_, ph = r.uniform(0.0028, 0.0046), r.uniform(0, 6)
                L.append([tuple(p + (t1 * C(ph + 11 * q) + t2 * S(ph + 11 * q)) * R_ * (1 - 0.5 * q) + o * 0.0030 * q) for q in np.linspace(0, 1, 16)])
        E.tubes(self.name + "_curl", L, 0.00075, m, self.head, 6)
        for s in (-1, 1):                                       # rings of gold
            p = self.on((s * 1.0, 0.10, -0.36), 0.0035)
            D.tube(self.name + "_ear", [V3(p) + V3((0.002 * s, S(a) * 0.0125, C(a) * 0.0125 - 0.0125)) for a in [2 * PI * i / 28 for i in range(29)]], 0.0011, type(self).GOLD, self.head)


class Healer(KH.Nak):
    """Cotton blouse, a wide pale skirt, a shawl as blue as the sea. pose() as in khlong."""
    FACE, HEAD = staticmethod(healface), HealHead

    def __init__(self, m, name="hl"):
        HealHead.CLOTH, HealHead.GOLD = m["sea"], m["k_gold"]
        q = dict(m, nskin=m["hskin"], nnail=m["hnail"], blouse=m["linen_"], sash=m["sea"], skirt=m["skirt_"], nhair=m["hhair"], gold=m["k_gold"], iris=m["k_iris"], jas=m["k_jas"])
        super().__init__(q, name)
        for a in self.arms:                                     # no bangles in here
            for b in a.b:
                b.hide_render = True
        self.puff = []                                          # the shoulders of the blouse, so that the sleeves do not hang beside it
        for s in (-1, 1):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=1.0)
            for v in bm.verts:
                v.co = V3((v.co.x * 0.068, v.co.y * 0.063, v.co.z * 0.082)) * (1 + 0.020 * S(9 * math.atan2(v.co.y, v.co.z)))
            o = D.obj(name + "_puff", bm, m["linen_"], self.tors)
            o.location = (s * 0.098, 0.006, 1.228 - KH.WAIST)
            self.puff.append(o)

    def _jasmine(self, m):
        pass

    def _skirts(self, m):
        super()._skirts(m)
        bpy.data.objects.remove(self.stand)                     # a wide skirt in deep folds instead of the woven cloth
        rows = []
        for z in np.linspace(0.055, 0.990, 56):
            u = (z - 0.055) / 0.935
            w, d = np.interp(u, (0, 0.30, 0.62, 0.86, 0.96, 1.0), (0.335, 0.300, 0.248, 0.190, 0.158, 0.152)), np.interp(u, (0, 0.30, 0.62, 0.86, 0.96, 1.0), (0.300, 0.265, 0.214, 0.158, 0.134, 0.128))
            row = []
            for i in range(216):
                a = 2 * PI * i / 216
                f = 0.030 * (1 - u) ** 0.8 * (S(a * 11 + 1.6 * noise.noise((C(a) * 1.4, S(a) * 1.4, u * 1.2))) + 0.5 * S(a * 23 + 4 * u)) + 0.0045 * S(a * 40) * smooth((u - 0.80) / 0.1)
                row.append((C(a) * (w + f), S(a) * (d + f) + 0.004, z + 0.010 * S(a * 3 + 1) * (1 - u)))
            rows.append(row)
        self.stand = D.loft(self.name + "_wide", rows, m["skirt"], self.root, cap=False)
        self.stand.modifiers.new("t", "SOLIDIFY").thickness = 0.004


def myhand(name, m, s, key="coat"):
    """The jailer's hand: a brown coat with a red cuff."""
    h = E.myhand(name, m, m["k_meskin"], m["k_menail"], m[key], s, size=0.98)
    rad = 0.047
    c = lathe(name + "_cuff", [(rad - 0.004, -0.092), (rad + 0.002, -0.090), (rad + 0.004, -0.120), (rad + 0.005, -0.165), (rad + 0.001, -0.168), (rad - 0.004, -0.160)], m["cuff"], h.root, n=40)
    c.scale = (1.0, 0.86, 1.0)
    return h


# ---------------------------------------------------------------- her door, and the people of the town
def widehat(m, par, at, col, k=1.0, tilt=0.0):
    """A straw hat with a wide brim."""
    r = H.empty("u_hat", par)
    r.matrix_local = tr(at) @ rot(tilt, 4, "X") @ Matrix.Scale(k, 4)
    rows = []
    for rad, z in ((0.004, 0.118), (0.050, 0.114), (0.074, 0.094), (0.084, 0.055), (0.090, 0.010), (0.100, 0.002), (0.150, 0.004), (0.205, 0.022), (0.226, 0.040), (0.224, 0.036), (0.150, -0.002), (0.095, -0.006)):
        rows.append([(C(a) * rad, S(a) * rad * 1.10, z + 0.018 * C(2 * a) * max(0, rad - 0.10) / 0.12) for a in [2 * PI * i / 64 for i in range(64)]])
    D.loft("u_hat_s", rows, col, r, cap=False)
    D.loft("u_hat_b", [[(C(a) * q, S(a) * q * 1.10, z) for a in [2 * PI * i / 64 for i in range(64)]] for q, z in ((0.0915, 0.008), (0.0925, 0.012), (0.0895, 0.034), (0.0875, 0.036))], m["coat"], r, cap=False)
    return r


class Folk:
    """Five people at her door, always in the same order. pose(k, t): k = 0 they come to be cured, k = 1 they point at her."""

    def __init__(self, m):
        n = D.mat
        sk = lambda nm, a: n(nm, a, 0.5, tuple(0.80 * q for q in a), 26, 0.08)    # noqa: E731
        q = lambda s, **k: dict(m, skinm=s, shirtw=m["linen_"], brass=m["k_brass"], boot=m["k_boot"] if "k_boot" in m else m["boot"], **k)    # noqa: E731
        a, b, c = sk("u_f1", (0.300, 0.165, 0.098)), sk("u_f2", (0.440, 0.270, 0.185)), sk("u_f3", (0.360, 0.215, 0.140))
        cl = lambda nm, a_: n(nm, a_, 0.94, tuple(0.72 * v for v in a_), 260, 0.3)    # noqa: E731
        self.fish = TI.Logger(q(a, wool1=m["linen_"], pants=cl("u_p1", (0.200, 0.160, 0.110))), "f1", 1.08, "wool1", "pants", "cap", "wool1", "brown", 0.75, 31, 5000)
        self.rich = BL_Gent(q(b, u_red=cl("u_red", (0.300, 0.050, 0.036)), u_tr=cl("u_tr", (0.070, 0.050, 0.040))), "f3", 1.10, "u_red", "u_tr", "brown", 0.0, 34)
        self.old = TI.Logger(q(c, wool1=cl("u_w2", (0.110, 0.150, 0.095)), pants=cl("u_p2", (0.120, 0.095, 0.070)), brown=m["white"]), "f5", 1.03, "wool1", "pants", "cap", "wool1", "brown", 1.0, 37, 5000)
        for g in (self.fish, self.rich, self.old):              # no lumberjack caps here
            for o in list(bpy.data.objects):
                if o.name.startswith(("l_cap", "l_visor")) and o.parent == g.head:
                    bpy.data.objects.remove(o)
        widehat(m, self.fish.head, tuple(self.fish.hc + V3((0, 0.010, 0.052))), m["strawm"], 1.02, 0.10)
        widehat(m, self.old.head, tuple(self.old.hc + V3((0, 0.012, 0.050))), m["wool_"], 0.98, 0.06)
        widehat(m, self.rich.head, tuple(self.rich.hc + V3((0, 0.010, 0.056))), m["coalm"], 0.94, 0.08)
        lm = dict(m, sky=m["k_nskin"], u_gr=cl("u_gr", (0.105, 0.135, 0.075)), u_br=cl("u_br", (0.165, 0.080, 0.050)))
        self.wife, self.gran = RU.Lady("f2", lm, False, "u_gr"), RU.Lady("f4", lm, True, "u_br")
        self.all = (self.fish, self.wife, self.rich, self.gran, self.old)
        self.X = ((-0.98, 2.95, 0.30), (-0.48, 2.45, 0.16), (0.10, 2.75, 0.0), (0.56, 2.35, -0.20), (1.08, 2.90, -0.32))

    def hide(self):
        for g in self.all:
            g.hide() if hasattr(g, "hide") else setattr(g.root, "matrix_world", FAR)
        for g in (self.wife, self.gran):
            for o in g.parts():
                if o.parent is None:
                    o.matrix_world = FAR

    def pose(self, k, t, at, up=1.0, ox=0.0):
        """at: the eye they look at (or point at). up: how far the arms have come up."""
        at = V3(at)
        for i, (g, (x, y, a)) in enumerate(zip(self.all, self.X)):
            M = tr((x + ox, y, 0)) @ rot(-a, 4, "Z")
            br = 0.006 * S(1.7 * t + 2.1 * i)
            lady = i in (1, 3)
            sh = M @ V3((-0.17, 0, 1.36 if not lady else 1.24))
            if k:                                               # an arm straight at us
                d = (at + V3((0.05 * (i - 2), 0, -0.05)) - sh).normalized()
                u = smooth(up * 1.4 - 0.10 * i)
                d = V3((0.10 * (i - 2), -0.25, -1)).normalized().lerp(d, float(u)).normalized()
                w = sh + d * (0.50 if not lady else 0.47) + V3((0, 0, br))
                h = B.grip(w, d, V3((0, 0, -1)).lerp(V3((0.4, 0, -1)), 0.5))
                hs = (h, None)
            else:                                               # hats, baskets, a hand on the heart
                w = M @ V3((-0.05, -0.155 if not lady else -0.150, 1.16 if not lady else 1.10)) + V3((0, 0, br))
                hs = (B.grip(w, (M.to_3x3() @ V3((0.85, -0.15, 0.45))), (M.to_3x3() @ V3((0.10, 1, 0.05)))), None)
            tn = 0.10 * S(0.8 * t + i)
            if lady:
                g.pose(M, hands=hs, **(dict(yaw=0.0, nod=0.06 if k else 0.0, lids=0.86, smile=0.0, jaw=0.0) if k else dict(yaw=0.0 + tn, nod=0.0, lids=0.90, smile=0.42, jaw=0.0)))
                hnd = g.g.hands[0] if hasattr(g.g, "hands") else None
            else:
                g.pose(M, nod=0.10 if k else 0.02, turn=0.0 if k else tn, tilt=0.0, hands=hs)
                g.look(0.0, 0.02, 0.80 if k else 1.0, 0.0 if k else 0.45)
                hnd = g.hands[0]
            if hnd is not None and hasattr(hnd, "set"):
                hnd.set((0.02, 0.95, 1.0, 1.0), 0.7) if k else hnd.set((0.16, 0.20, 0.24, 0.30), 0.2)


def BL_Gent(*a, **k):
    import belle as BL
    return BL.Gent(*a, **k)


class Doorway:
    """Her front door from inside: two posts, a sill, bunches of herbs; outside a street with coloured houses."""

    def __init__(self, m, rng):
        r = self.root = H.empty("dw")
        for s in (-1, 1):
            bx("dw_post", (s * 1.02, 0.78, 1.3), (0.72, 0.16, 2.9), m["cell"], r, 0.01), bx("dw_jamb", (s * 0.640, 0.75, 1.25), (0.085, 0.24, 2.6), m["oakd"], r, 0.008)
        bx("dw_lint", (0, 0.75, 2.36), (1.50, 0.24, 0.16), m["oakb"], r, 0.01), bx("dw_top", (0, 0.79, 2.75), (3.0, 0.14, 0.64), m["cell"], r, 0)
        AN.house(r, m, tr((-5.2, 5.6, 0)), 5.2, "ochre1", 71, 3.6, (1.4,), 3.4), AN.house(r, m, tr((0.0, 5.6, 0)), 5.2, "cream", 72, 2.6, (0.9, 4.2), 3.7), AN.house(r, m, tr((-10.0, 5.6, 0)), 4.8, "rose", 73, 2.0, (), 3.5), AN.house(r, m, tr((5.2, 5.6, 0)), 5.0, "teal", 74, 2.0, (), 3.5)
        V.grid("dw_st", 60, 40, lambda u, v: (-12 + 24 * u, 0.9 + 4.6 * v, 0.02 * V.nz(u * 30, v * 9, 1.0) - 0.02), m["street"]).parent = r
        bx("dw_fl", (0, -0.2, -0.02), (3.0, 2.2, 0.04), m["flag"], r, 0)
        q = random.Random(12)
        for i in range(5):                                      # herbs hung up to dry
            x = -0.50 + 0.25 * i
            L, bm = 0.24 + 0.07 * q.random(), bmesh.new()
            for _ in range(150):
                a, z = q.uniform(0, 2 * PI), q.random()
                rr = 0.010 + 0.050 * z
                p, d = V3((x + C(a) * rr, 0.60 + S(a) * rr, 2.26 - L * z)), V3((C(a) * 0.4, S(a) * 0.4, -1)).normalized()
                s = V3((-S(a), C(a), 0)) * 0.010
                bm.faces.new([bm.verts.new(p), bm.verts.new(p + d * 0.022 + s), bm.verts.new(p + d * 0.050), bm.verts.new(p + d * 0.022 - s)])
            D.obj("dw_herb", bm, m["leafb"] if i % 2 else m["strawm"], r, shade=False)
            D.tube("dw_str", [V3((x, 0.60, 2.32)), V3((x, 0.60, 2.24))], 0.003, m["strawm"], r)


# ---------------------------------------------------------------- the fort in the sea
def waves(name="u_sea_w"):
    """The open sea. Returns (material, W)."""
    m, W, st = KH.water(name, 0.55)
    nt = m.node_tree
    for q in nt.nodes:
        if q.type == "MAPPING":
            q.inputs["Scale"].default_value = (0.35, 0.80, 1)
        elif q.type == "TEX_NOISE":
            q.inputs["Detail"].default_value = 5
        elif q.type == "BUMP":
            q.inputs["Distance"].default_value = 0.35
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.006, 0.022, 0.046, 1), 0.10
    return m, W


class SeaFort:
    """Walls straight out of the water, a turret on every corner. The middle of its front is at the origin, it looks to -Y, the water is z = 0."""

    def __init__(self, m):
        r = self.root = H.empty("sf")
        st = BZ.blocks("u_fort", (0.205, 0.172, 0.128), (0.130, 0.108, 0.082), (0.070, 0.060, 0.048), 1.5, 0.62, 0.7, gap=0.05)
        st = BI.air(st, 0.0045, 0.90) or st

        def slab(name, pts, h, bat=0.6, z0=-0.8):
            """A battered block on a ground plan (counter-clockwise)."""
            n = len(pts)
            cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
            rows = []
            for z, k in ((z0, 1.0), (h, 0.0), (h + 0.01, -0.03), (h + 0.28, -0.03), (h + 0.30, 0.0), (h + 1.25, 0.0), (h + 1.25, 0.8), (h + 0.2, 0.8)):
                row = []
                for x, y in pts:
                    d = math.hypot(x - cx, y - cy)
                    q = (d + bat * k) / d if k <= 1 and z < h + 1.2 else (d - 0.9 * k) / d
                    row.append((cx + (x - cx) * q, cy + (y - cy) * q, z))
                rows.append(row)
            return D.loft(name, rows, st, r, cap=True)
        a = slab("sf_wall", [(-24, 0), (24, 0), (24, 26), (-24, 26)], 7.0)
        for s in (-1, 1):                                       # the pointed bastions
            slab("sf_bast", [(s * 24 + q[0] * s, q[1]) for q in ((-5, 3), (2, -5.5), (9, -6.5), (8, 1), (1, 9))][::s], 7.4, 0.8)
            self._turret(m, st, r, (s * 33.0, -6.4, 7.4))
        for x, y in ((-14, 0.0), (14, 0.0)):
            self._turret(m, st, r, (x, y - 0.1, 7.1), 0.8)
        slab("sf_keep", [(4, 9), (13, 9), (13, 18), (4, 18)], 14.0, 0.2, 6.0), slab("sf_house", [(-17, 10), (0, 10), (0, 19), (-17, 19)], 10.2, 0.1, 6.0)
        self._turret(m, st, r, (4.6, 9.3, 14.6), 0.8), self._turret(m, st, r, (12.4, 9.3, 14.6), 0.8)
        self.lit = V.emit("sf_lit", (1.0, 0.60, 0.24), 3.0)
        dk = m["cut2"]
        for x, z, l in ((-9.0, 3.4, 0), (-4.5, 3.4, 1), (0.0, 3.4, 0), (4.5, 3.4, 0), (9.0, 3.4, 0)):      # cells near the water, one of them has a light
            y = -0.6 * (1 - (z + 0.8) / 7.8) - 0.02
            bx("sf_cell", (x, y, z), (0.85, 0.10, 0.85), self.lit[0] if l else dk, r, 0)
            for i in range(3):
                bx("sf_bar", (x - 0.21 + 0.21 * i, y - 0.07, z), (0.05, 0.05, 0.9), dk, r, 0)
        for x, z, l in ((-14.5, 8.9, 1), (-11.0, 8.9, 0), (-7.5, 8.9, 0), (-4.0, 8.9, 0)):
            bx("sf_win", (x, 9.92, z), (0.8, 0.10, 1.2), self.lit[0] if l else dk, r, 0)
        bx("sf_win", (8.5, 8.92, 12.2), (0.8, 0.10, 1.2), dk, r, 0)
        bx("sf_gate", (-19.0, -0.5, 1.5), (2.4, 0.5, 3.6), dk, r, 0), bx("sf_quay", (-19.0, -2.2, 0.15), (5.0, 3.6, 0.7), st, r, 0.05)
        D.tube("sf_pole", [V3((8.5, 13.5, 15)), V3((8.5, 13.5, 21))], 0.06, dk, r)
        rng, dkr = random.Random(6), BI.air(D.mat("sf_rock", (0.034, 0.032, 0.030), 0.95, (0.016, 0.016, 0.016), 3, 0.8), 0.0045, 0.90)      # rocks at its feet
        me = [D.rock_mesh(rng, dkr, 0.7) for _ in range(3)]
        for i in range(110):
            x = rng.uniform(-31, 31)
            o = D.put(me[i % 3], x, -1.0 - rng.random() ** 2 * 2.6 - (6.4 if abs(x) > 23 else 0), rng.uniform(-0.55, -0.10), rng.uniform(0.35, 1.7), rng.uniform(0, 6), rng.uniform(-0.3, 0.3))
            o.parent = r

    def _turret(self, m, st, r, at, k=1.0):
        prof = [(0.05, -1.7), (0.45, -1.2), (1.05, -0.25), (1.12, 0.0), (1.12, 0.12), (0.95, 0.16), (0.95, 2.2), (1.08, 2.28), (1.08, 2.42), (0.90, 2.5), (0.72, 2.95), (0.35, 3.25), (0.09, 3.35), (0.10, 3.62), (0.0001, 3.70)]
        lathe("sf_tur", [(a * k, b * k) for a, b in prof], st, r, at, 28)
        for a in (-PI / 2, -PI / 2 - 0.9, -PI / 2 + 0.9):
            o = bx("sf_slit", (0, 0, 0), (0.06, 0.30, 1.0), m["cut2"], r, 0)
            o.matrix_local = tr(V3(at) + V3((C(a) * 0.93 * k, S(a) * 0.93 * k, 1.25 * k))) @ rot(a, 4, "Z") @ Matrix.Scale(k, 4)


class Outside:
    """The sea in front of the window (z = SEA), and the fort seen from a boat, 500 m to the right of everything."""
    SEA, FX = -4.6, 500.0

    def __init__(self, m):
        self.m, self.W = waves()
        g = lambda nm, x0, x1, y0, y1, z, n: V.grid(nm, n, n, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z + 0 * u), self.m)    # noqa: E731
        self.a, self.b = g("sea_a", -420, -2.45, -420, 420, self.SEA, 8), g("sea_b", self.FX - 420, self.FX + 420, -200, 640, 0.0, 8)
        self.fort = SeaFort(m)
        self.fort.root.matrix_world = tr((self.FX, 78, 0))
        self.moon = CN.Moon(dict(m, moon=m["k_moon"]))
        self.moon.o.visible_glossy = True
        self.moon.set((0, 0, 0), None)
        self.stars = CN.stars(5, 900)
        self.boat = KH.Boat(m)
        self.boat.root.matrix_world = FAR

    def set(self, t, near=False):
        self.W.default_value = 0.42 * t
        self.a.hide_render, self.b.hide_render = near, not near
        show([o for o in fam(self.fort.root) if o.type != "EMPTY"], near)


def tally(m, name, n, u0, v0, per=7, seed=2, w=0.0075, h=0.10):
    """Strokes in fives, on the wall."""
    r = np.random.default_rng(seed)
    P, k = [], 0
    for i in range(n):
        g, j = divmod(i, 5)
        row, col = divmod(g, per)
        x, y = u0 + col * 1.5 * h, v0 - row * 1.55 * h
        if j < 4:
            a, b = (x + 0.24 * h * j, y), (x + 0.24 * h * j + r.normal() * 0.04 * h, y + h * r.uniform(0.85, 1.05))
        else:
            a, b = (x - 0.20 * h, y + 0.20 * h + r.normal() * 0.06 * h), (x + 0.94 * h, y + h * 0.82 + r.normal() * 0.06 * h)
        P.append(_arc(a, b, r.normal() * 0.02, 10))
    P = np.array(P)
    T = np.gradient(P, axis=1)
    T /= np.linalg.norm(T, axis=2)[..., None]
    N = np.stack([-T[..., 1], T[..., 0]], -1) * w / 2
    Q = np.stack([P - N, P + N], 2).reshape(-1, 2)
    X = on_wall(Q[:, 0], Q[:, 1], np.full(len(Q), 0.007))
    F = [(s * 20 + 2 * i, s * 20 + 2 * i + 1, s * 20 + 2 * i + 3, s * 20 + 2 * i + 2) for s in range(n) for i in range(9)]
    o = E.solid(name, X, F, coal(name + "_m"), None, False)
    s = np.linspace(0, 1, 10)
    o.data.attributes.new("ink", "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.tile(0.92 * np.clip(np.minimum(s, 1 - s) * 9, 0.3, 1), n), 2).astype(np.float32))
    o.visible_shadow = False
    return o

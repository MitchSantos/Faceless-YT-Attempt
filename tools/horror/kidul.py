"""EP56: a hotel on the south coast of Java, and the one room in it that is kept for the Queen of the Southern Sea.
The corridor runs along +Y to the green door at y = 0; her room lies behind it, then the terrace, then the sea. Stairs, lobby, wave and the front of the house stand elsewhere.
Her face is never shown. Whatever is green is hers."""
import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import belle as BL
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
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show

CW, CH, CL = 1.05, 2.55, 12.0                                   # the corridor: half its width, its height, its length
RX0, RX1, RY0, RY1, RH = -1.55, 1.70, 0.14, 5.0, 2.80           # her room
BX0, BX1, BY0, BY1, BT = -1.42, 0.72, 2.35, 3.95, 0.60          # her bed: the head at BX0
SX, LX, WX, FX = 60.0, 100.0, 150.0, 220.0                      # stairs, lobby, wave, the house from outside
SEA = -9.0
LORA = str(Path(__file__).resolve().parents[2] / "assets/fonts/Lora-Bold.ttf")


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- materials
def terrazzo(name, base, a, b, scale=60, rough=0.16):
    m = D.mat(name, base, rough, tuple(q * 0.9 for q in base), 3)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tc, vo, r1, r2, sx, m1, m2 = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexVoronoi", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeSeparateColor", "ShaderNodeMix", "ShaderNodeMix"))
    vo.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]), nt.links.new(vo.outputs["Color"], sx.inputs[0])
    for r, s0, s1 in ((r1, 0.70, 0.72), (r2, 0.84, 0.86)):
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = s0, s1
        nt.links.new(sx.outputs[0], r.inputs["Value"])
    gate = nt.nodes.new("ShaderNodeMapRange")                   # chips are round, not cells
    gate.inputs["From Min"].default_value, gate.inputs["From Max"].default_value, gate.inputs["To Min"].default_value, gate.inputs["To Max"].default_value = 0.36, 0.42, 1.0, 0.0
    nt.links.new(vo.outputs["Distance"], gate.inputs["Value"])
    src = p.inputs["Base Color"].links[0].from_socket
    for mx, r, col in ((m1, r1, a), (m2, r2, b)):
        mx.data_type = "RGBA"
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        nt.links.new(r.outputs[0], mu.inputs[0]), nt.links.new(gate.outputs[0], mu.inputs[1]), nt.links.new(mu.outputs[0], mx.inputs["Factor"])
        ca, cb, res = mx.inputs[6], mx.inputs[7], mx.outputs[2]
        nt.links.new(src, ca)
        cb.default_value = (*col, 1)
        src = res
    nt.links.new(src, p.inputs["Base Color"])
    p.inputs["Specular IOR Level"].default_value = 0.6
    return m


def film(name="q_film"):
    """Water on the floor. Point attribute "wet": 0 dry .. 1. Returns (material, W of the ripples)."""
    m, W, st = KH.water(name, 0.12)
    nt = m.node_tree
    for q in nt.nodes:
        if q.type == "MAPPING":
            q.inputs["Scale"].default_value = (5.0, 5.0, 1)
    p = nt.nodes["Principled BSDF"]
    out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
    if out.inputs["Surface"].links[0].from_node is not p:
        nt.links.new(p.outputs[0], out.inputs["Surface"])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "wet"
    nt.links.new(at.outputs["Fac"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.05
    return m, W


def soaked(name="q_soak"):
    """Linen with water in it. Point attribute "wet"."""
    m = D.mat(name, (0.070, 0.120, 0.100), 0.08, (0.055, 0.098, 0.082), 500, 0.04)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "wet"
    nt.links.new(at.outputs["Fac"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.05, 0.9
    return m


def seawater(name="q_sea"):
    """Point attribute "foam": 0 .. 1. Returns (material, W, ripple strength)."""
    m, W, st = KH.water(name, 0.40)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    for q in nt.nodes:
        if q.type == "MAPPING":
            q.inputs["Scale"].default_value = (0.45, 1.10, 1)
        elif q.type == "BUMP":
            q.inputs["Distance"].default_value = 0.30
        elif q.type == "TEX_NOISE":
            q.inputs["Detail"].default_value = 5
    at, no, tc, mu, mr, mx = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeTexNoise", "ShaderNodeTexCoord", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeMix"))
    at.attribute_name, mu.operation, mx.data_type = "foam", "SUBTRACT", "RGBA"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 7
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(at.outputs["Fac"], mu.inputs[0]), nt.links.new(no.outputs["Fac"], mu.inputs[1])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.10, 0.22
    nt.links.new(mu.outputs[0], mr.inputs["Value"]), nt.links.new(mr.outputs[0], mx.inputs["Factor"])
    mx.inputs[6].default_value, mx.inputs[7].default_value = (0.004, 0.030, 0.034, 1), (0.62, 0.72, 0.74, 1)
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.06, 0.85
    nt.links.new(mr.outputs[0], rr.inputs["Value"]), nt.links.new(rr.outputs[0], p.inputs["Roughness"])
    return m, W, st


def veil(name, col, a):
    """A thin sheet of light that everything behind it sinks into (under water)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    t, e, mx, o = (nt.nodes.new(k) for k in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    e.inputs["Color"].default_value, e.inputs["Strength"].default_value, mx.inputs["Fac"].default_value = (*col, 1), 1.0, a
    nt.links.new(t.outputs[0], mx.inputs[1]), nt.links.new(e.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m


def mats():
    m = KH.mats()
    n, g = D.mat, Q.gloss
    cloth = lambda nm, a, b, sc=520, bu=0.15: n(nm, a, 0.92, b, sc, bu)    # noqa: E731
    wd = lambda nm, a, b, al, bu=0.5: U._wood(nm, a, b, al, 1.0, bu)    # noqa: E731
    m.update(
        terr=terrazzo("q_terr", (0.420, 0.385, 0.320), (0.150, 0.110, 0.080), (0.620, 0.600, 0.540)), plast=n("q_plast", (0.520, 0.480, 0.395), 0.95, (0.455, 0.415, 0.335), 3, 0.10), ceilw=n("q_ceil", (0.560, 0.535, 0.470), 0.95, (0.50, 0.475, 0.41), 2, 0.05),
        tkz=wd("q_tkz", (0.235, 0.118, 0.056), (0.128, 0.062, 0.030), "z"), tkx=wd("q_tkx", (0.235, 0.118, 0.056), (0.128, 0.062, 0.030), "x"), tky=wd("q_tky", (0.235, 0.118, 0.056), (0.128, 0.062, 0.030), "y"),
        whited=g(n("q_whited", (0.560, 0.540, 0.485), 0.4, (0.51, 0.49, 0.435), 3, 0.05), 0.35, 0.5), emer=g(n("q_emer", (0.008, 0.155, 0.075), 0.3, (0.006, 0.118, 0.058), 4, 0.08), 0.22, 0.6), emer2=g(n("q_emer2", (0.006, 0.105, 0.052), 0.3, (0.005, 0.080, 0.040), 4, 0.08), 0.26, 0.6),
        cela=n("q_cela", (0.150, 0.300, 0.215), 0.95, (0.125, 0.262, 0.186), 3, 0.10), brs=BI._metal(n("q_brs", (0.640, 0.430, 0.170), 0.28, (0.470, 0.300, 0.110), 40), 0.95), gld=BI._metal(n("q_gld", (0.780, 0.520, 0.170), 0.22, (0.620, 0.390, 0.115), 90), 0.95),
        silk=g(n("q_silk", (0.010, 0.255, 0.120), 0.42, (0.006, 0.180, 0.086), 260, 0.06), 0.34, 0.55), silkw=g(n("q_silkw", (0.008, 0.215, 0.105), 0.25, (0.005, 0.150, 0.074), 260, 0.05), 0.17, 0.8), linen=cloth("q_linen", (0.640, 0.625, 0.580), (0.575, 0.560, 0.515), 600, 0.10),
        jade=cloth("q_jade", (0.010, 0.290, 0.125), (0.007, 0.215, 0.094), 420, 0.16), tan_=cloth("q_tan", (0.420, 0.335, 0.215), (0.345, 0.270, 0.168), 420, 0.16), tanp=cloth("q_tanp", (0.300, 0.235, 0.150), (0.245, 0.190, 0.120), 420, 0.16), tie_=cloth("q_tie", (0.330, 0.045, 0.030), (0.250, 0.033, 0.022), 300, 0.1),
        maid=cloth("q_maid", (0.330, 0.300, 0.245), (0.275, 0.250, 0.200), 460, 0.14), bskin=n("q_bskin", (0.395, 0.228, 0.140), 0.48, (0.330, 0.182, 0.108), 26, 0.06), slk=g(n("q_slk", (0.014, 0.011, 0.010), 0.4, (0.007, 0.006, 0.006), 900), 0.30, 0.6), qskin=RU.skin("q_qskin", (0.420, 0.250, 0.155), (0.365, 0.210, 0.128), (0.400, 0.090, 0.075), (0.120, 0.048, 0.034), 0.05),
        ink=n("q_ink", (0.020, 0.017, 0.014), 0.7), enam=g(n("q_enam", (0.640, 0.620, 0.560), 0.3, (0.60, 0.58, 0.52), 4), 0.25, 0.6), sandb=n("q_sandb", (0.200, 0.170, 0.128), 1.0, (0.150, 0.125, 0.092), 3, 0.4), petr=n("q_petr", (0.42, 0.030, 0.040), 0.7, (0.30, 0.02, 0.03), 60), petw=n("q_petw", (0.70, 0.66, 0.56), 0.7, (0.62, 0.57, 0.46), 60),
        ptrunk=n("q_ptrunk", (0.060, 0.050, 0.042), 0.95, (0.035, 0.030, 0.026), 14, 0.6), frond=n("q_frond", (0.022, 0.052, 0.030), 0.7, (0.014, 0.036, 0.022), 12), conc=n("q_conc", (0.150, 0.150, 0.150), 0.95, (0.115, 0.116, 0.120), 0.4, 0.2), glassd=g(n("q_glassd", (0.006, 0.010, 0.014), 0.12), 0.10, 0.7),
        shellm=g(n("q_shellm", (0.560, 0.470, 0.370), 0.35, (0.36, 0.22, 0.14), 40, 0.1), 0.30, 0.6), phone=g(n("q_phone", (0.018, 0.016, 0.015), 0.25), 0.18, 0.6), bub=Q.pane("q_bub", 0.30)[0], glassn=Q.gloss(n("q_glassn", (0.006, 0.012, 0.018), 1.0), 1.0, 0.0), concw=n("q_concw", (0.030, 0.060, 0.052), 0.95), inkw=n("q_inkw", (0.002, 0.010, 0.007), 0.9), deepm=n("q_deepm", (0.004, 0.022, 0.022), 1.0),
    )
    m["soak"] = soaked()
    m["film"], m["filmW"] = film()
    m["sea"], m["seaW"], m["seaS"] = seawater()
    m["opal"], m["opalk"] = V.emit("q_opal", (1.0, 0.80, 0.54), 2.0)
    m["strip"], m["stripk"] = V.emit("q_strip", (1.0, 0.66, 0.34), 3.0)
    m["win"], m["wink"] = V.emit("q_win", (0.20, 1.0, 0.55), 1.2)
    return m


# ---------------------------------------------------------------- small helpers
def globe(m, par, at, r=0.10):
    """An opal glass globe on a short brass stem."""
    lathe("q_globe", [(0.0001, -r)] + [(r * S(a), -r * C(a)) for a in np.linspace(0.12, PI - 0.35, 22)], m["opal"], par, at, 36, cap=False).visible_shadow = False
    lathe("q_stem", [(0.040, r * 0.92), (0.046, r * 0.92), (0.040, r * 1.10), (0.012, r * 1.16), (0.012, r * 1.9), (0.050, r * 1.95), (0.050, r * 2.05)], m["brs"], par, at, 28)


def panel_door(m, key, par, w, h, th=0.042):
    """A door leaf: origin at the hinge (foot), it runs to +X; front -Y."""
    bx("q_leaf", (w / 2, 0, h / 2), (w, th, h), m[key], par, 0.003)
    fr = m[key + "2"] if key + "2" in m else m[key]
    for x0, x1, z0, z1 in ((0.10, w / 2 - 0.05, 0.18, 0.86), (w / 2 + 0.05, w - 0.10, 0.18, 0.86), (0.10, w / 2 - 0.05, 1.06, h - 0.14), (w / 2 + 0.05, w - 0.10, 1.06, h - 0.14)):
        for s in (-1, 1):
            y = s * (th / 2 + 0.003)
            for a, b, c, d in ((x0, x1, z0, z0 + 0.022), (x0, x1, z1 - 0.022, z1), (x0, x0 + 0.022, z0, z1), (x1 - 0.022, x1, z0, z1)):
                bx("q_mould", ((a + b) / 2, y, (c + d) / 2), (b - a, 0.014, d - c), fr, par, 0.003)
            bx("q_field", ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0 - 0.10, 0.012, z1 - z0 - 0.10), m[key], par, 0.004)


def knob(m, par, at, r=0.026):
    for s in (-1, 1):
        o = lathe("q_knob", [(0.0001, 0.062), (0.016, 0.060), (r, 0.046), (r * 0.92, 0.034), (0.010, 0.026), (0.010, 0.006), (0.027, 0.005), (0.027, 0.0), (0.0001, 0.0)], m["brs"], par, (0, 0, 0), 32)
        o.matrix_local = tr((at[0], at[1] + s * 0.021, at[2])) @ rot(-s * PI / 2, 4, "X")


def scallop(name, m, par, s=0.05):
    """A sea shell, flat on its back: it faces +Z, the hinge is at -Y."""
    rows, n = [], 72
    for j in range(16):
        u = j / 15
        row = []
        for i in range(n + 1):
            a = PI * (0.08 + 0.84 * i / n)
            rr = u * (1 + 0.045 * abs(S(9 * (a - PI / 2) * 1.07)) * u)
            row.append((s * rr * C(a) * 1.02, s * (rr * S(a) - 0.05), s * (0.34 * S(PI * min(1, 0.12 + 0.88 * u)) + 0.040 * abs(C(9 * (a - PI / 2) * 1.07)) * u)))
        rows.append(row)
    o = D.loft(name, rows, m, par, cap=False, closed=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = s * 0.05
    bx(name + "_e", (0, -0.03 * s, 0.05 * s), (0.62 * s, 0.24 * s, 0.13 * s), m, par, 0.04 * s)
    return o


def petals(m, par, at, r, n, seed, red=0.6):
    rr, bm = random.Random(seed), [bmesh.new(), bmesh.new()]
    for _ in range(n):
        a, q = rr.uniform(0, 2 * PI), r * math.sqrt(rr.random())
        M = tr((at[0] + C(a) * q, at[1] + S(a) * q, at[2] + rr.uniform(0, 0.012))) @ rot(rr.uniform(0, 6), 4, "Z") @ rot(rr.gauss(0, 0.35), 4, "X") @ Matrix.Diagonal((0.013, 0.010, 0.0022, 1))
        bmesh.ops.create_uvsphere(bm[rr.random() > red], u_segments=10, v_segments=6, radius=1.0, matrix=M)
    D.obj("q_petr", bm[0], m["petr"], par), D.obj("q_petw", bm[1], m["petw"], par)


class Film:
    """Water on a flat floor x0..x1, y0..y1. set(field(x, y) -> 0..1, t)."""

    def __init__(self, name, m, x0, x1, y0, y1, z, n=0.016, key="film"):
        nx, ny = int((x1 - x0) / n) + 2, int((y1 - y0) / n) + 2
        x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
        self.x, self.y = x.ravel(), y.ravel()
        g = np.arange(nx * ny).reshape(ny, nx)
        self.o = E.solid(name, np.stack([self.x, self.y, z + 0 * self.x], 1), np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4), m[key], None)
        self.o.data.attributes.new("wet", "FLOAT", "POINT")
        self.o.visible_shadow = False
        self.n = 0.55 * V.nz(self.x, self.y, 1.3, 21) + 0.30 * V.nz(self.x, self.y, 4.1, 22) + 0.12 * V.nz(self.x, self.y, 13.0, 23)
        self.W = m["filmW"]
        self.set()

    def set(self, f=None, t=0.0, a=0.82):
        self.o.location = (0, 0, 0) if f else (0, 0, -300)
        if f:
            self.o.data.attributes["wet"].data.foreach_set("value", (a * smooth(f(self.x, self.y, self.n))).astype(np.float32))
            self.o.data.update()
            self.W.default_value = 0.9 * t


# ---------------------------------------------------------------- the corridor
class Corridor:
    def __init__(self, m):
        r = self.root = H.empty("co")
        self.m = m
        bx("co_floor", (0, -CL / 2 + 0.1, -0.05), (2 * CW + 0.8, CL + 0.7, 0.10), m["terr"], r, 0), bx("co_ceil", (0, -CL / 2, CH + 0.05), (2 * CW + 0.8, CL + 0.7, 0.10), m["ceilw"], r, 0)
        Y = (-2.3, -4.9, -7.5, -10.1)
        for s in (-1, 1):
            x = s * (CW + 0.05)
            ed = [0.0] + [v for y in Y for v in (y + 0.46, y - 0.46)] + [-CL]
            for a, b in zip(ed[::2], ed[1::2]):
                bx("co_wall", (x, (a + b) / 2, CH / 2), (0.10, a - b, CH), m["plast"], r, 0), bx("co_dado", (s * (CW - 0.006), (a + b) / 2, 0.46), (0.018, a - b, 0.92), m["tkz"], r, 0.002), bx("co_rail", (s * (CW - 0.014), (a + b) / 2, 0.945), (0.040, a - b, 0.045), m["tky"], r, 0.006)
                bx("co_skirt", (s * (CW - 0.012), (a + b) / 2, 0.055), (0.026, a - b, 0.11), m["tky"], r, 0.004)
            for k, y in enumerate(Y):
                bx("co_over", (x, y, (2.10 + CH) / 2), (0.10, 0.94, CH - 2.10), m["plast"], r, 0)
                for q in (-0.475, 0.475):
                    bx("co_jamb", (s * (CW + 0.01), y + q, 1.06), (0.10, 0.07, 2.12), m["tkz"], r, 0.006)
                bx("co_head", (s * (CW + 0.01), y, 2.115), (0.10, 1.02, 0.07), m["tky"], r, 0.006)
                e = H.empty("co_d", r)
                e.matrix_local = tr((s * (CW + 0.055), y - 0.44 * s, 0.01)) @ rot(s * PI / 2, 4, "Z")
                panel_door(m, "whited", e, 0.88, 2.07), knob(m, e, (0.80, 0, 0.98))
                K.text("co_no", str(300 + 2 * (len(Y) - k) + (s > 0)), 0.085, m["brs"], (0.44, -0.0245, 1.62), (PI / 2, 0, 0), e, 0.004)
        for a, b in ((-CW - 0.4, -0.50), (0.50, CW + 0.4)):     # the wall with her door
            bx("co_end", ((a + b) / 2, 0.07, CH / 2), (b - a, 0.14, CH), m["plast"], r, 0)
            q0, q1 = max(a, -CW), min(b, CW)
            bx("co_dado", ((q0 + q1) / 2, -0.006, 0.46), (q1 - q0, 0.018, 0.92), m["tkz"], r, 0.002), bx("co_rail", ((q0 + q1) / 2, -0.014, 0.945), (q1 - q0, 0.040, 0.045), m["tkx"], r, 0.006), bx("co_skirt", ((q0 + q1) / 2, -0.012, 0.055), (q1 - q0, 0.026, 0.11), m["tkx"], r, 0.004)
        bx("co_end", (0, 0.07, (2.12 + CH) / 2), (1.00, 0.14, CH - 2.12), m["plast"], r, 0)
        for s in (-1, 1):
            bx("co_jamb", (s * 0.52, 0.03, 1.06), (0.12, 0.20, 2.12), m["tkz"], r, 0.008)
        bx("co_head", (0, 0.025, 2.177), (1.20, 0.22, 0.11), m["tkx"], r, 0.008)
        bx("co_far", (0, -CL - 0.05, CH / 2), (2 * CW + 0.4, 0.1, CH), m["plast"], r, 0)
        self.leaf = H.empty("co_leaf", r)                       # her door: green, a shell where the others have a number
        panel_door(m, "emer", self.leaf, 0.916, 2.085), knob(m, self.leaf, (0.835, 0, 0.98), 0.029)
        e = H.empty("co_sh", self.leaf)
        e.matrix_local = tr((0.458, -0.0310, 1.560)) @ rot(PI / 2, 4, "X")
        scallop("co_shell", m["gld"], e, 0.115)
        self.strip = bx("co_strip", (0, 0.075, 0.009), (0.90, 0.004, 0.018), m["strip"], None, 0)
        self.li = []
        for y in (-1.45, -5.2, -8.9):
            globe(m, r, (0, y, CH - 0.21)), self.li.append(BZ.lamp("co_l", "POINT", (1.0, 0.74, 0.46), 0.0, 0.10))
            self.li[-1].location = (0, y, CH - 0.21)
        self.out = BZ.lamp("co_out", "AREA", (1.0, 0.66, 0.34), 0.0, 0.8)
        self.out.data.shape, self.out.data.size, self.out.data.size_y = "RECTANGLE", 0.86, 0.02
        self.out.matrix_world = tr((0, -0.005, 0.014)) @ V3((0, -1, -0.03)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self.film = Film("co_film", m, -CW + 0.02, CW - 0.02, -7.0, 0.0, 0.0035)
        self.marks = []

    def set(self, t, lamp=8.0, door=0.0, strip=0.0, col=(1.0, 0.66, 0.34), k=2.0):
        """door: how far it stands open (into the room). strip: the light in the gap under it."""
        self.leaf.matrix_world = tr((-0.458, 0.024, 0.016)) @ rot(door, 4, "Z")
        for i, li in enumerate(self.li):
            li.data.energy = lamp
        self.m["opalk"].inputs["Emission Strength"].default_value = k * min(1.0, lamp / 8.0) + 0.02
        em = self.m["stripk"].inputs
        em["Emission Strength"].default_value = 4.5 * strip
        for nm in ("Emission Color", "Color"):
            if nm in em:
                em[nm].default_value = (*col, 1)
        self.strip.location = (0, 0, 0) if strip > 0.01 else (0, 0, -300)
        self.out.data.energy, self.out.data.color = 2.6 * strip, col


# ---------------------------------------------------------------- her room
def _post(m, par, x, y):
    lathe("bd_post", [(0.044, 0.0), (0.044, 0.05), (0.030, 0.08), (0.030, 0.16), (0.046, 0.20), (0.046, 0.62), (0.034, 0.66), (0.027, 0.74), (0.036, 0.80), (0.026, 0.88), (0.022, 1.30), (0.030, 1.36), (0.022, 1.42), (0.022, 2.08), (0.034, 2.12), (0.034, 2.16)], m["tkz"], par, (x, y, 0), 28)
    lathe("bd_fin", [(0.0001, 2.275), (0.010, 2.255), (0.026, 2.215), (0.022, 2.185), (0.030, 2.160)], m["gld"], par, (x, y, 0), 28)


class Bed:
    """Teak and gold, a canopy of green silk. set(kind): "made", "in" (somebody lies in it), "open" (white sheet, the cover thrown back)."""

    def __init__(self, m):
        r = self.root = H.empty("bd")
        xm, ym, lx, ly = (BX0 + BX1) / 2, (BY0 + BY1) / 2, BX1 - BX0, BY1 - BY0
        for x in (BX0, BX1):
            for y in (BY0, BY1):
                _post(m, r, x, y)
        for y in (BY0, BY1):
            bx("bd_rail", (xm, y, 0.33), (lx, 0.045, 0.17), m["tkx"], r, 0.008), bx("bd_top", (xm, y, 2.12), (lx, 0.035, 0.05), m["tkx"], r, 0.005), bx("bd_gold", (xm, y - 0.024 * (1 if y == BY0 else -1), 0.33), (lx - 0.16, 0.006, 0.030), m["gld"], r, 0.002)
        for x in (BX0, BX1):
            bx("bd_rail", (x, ym, 0.33), (0.045, ly, 0.17), m["tky"], r, 0.008), bx("bd_top", (x, ym, 2.12), (0.035, ly, 0.05), m["tky"], r, 0.005)
        rows = [[(BX0 - 0.015 + 0.035 * abs(2 * u - 1) ** 2 * k, BY0 + ly * u, 0.60 + (0.62 + 0.26 * S(PI * u) ** 0.8) * v) for u in np.linspace(0.02, 0.98, 40)] for v, k in ((0, 0), (0.5, 0.3), (1, 1))]     # the head board
        o = D.loft("bd_head", rows, m["tkz"], r, cap=False, closed=False)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.045
        D.tube("bd_crest", [V3(p) + V3((0.012, 0, 0.012)) for p in rows[-1]], 0.022, m["gld"], r)
        bx("bd_mat", (xm, ym, BT - 0.105), (lx - 0.06, ly - 0.06, 0.21), m["linen"], r, 0.05)
        V.grid("bd_canopy", 60, 40, lambda u, v: (BX0 + lx * u, BY0 + ly * v, 2.145 + 0.050 * np.sin(PI * u) * np.sin(PI * v) + 0.006 * np.sin(PI * 16 * u)), m["silk"]).parent = r
        for y, s in ((BY0, -1), (BY1, 1)):                      # the valance, in swags
            V.grid("bd_val", 260, 14, lambda u, v: (BX0 + lx * u, y + s * (0.026 + 0.012 * np.sin(2 * PI * 46 * u) * v), 2.135 - (0.10 + 0.115 * np.abs(np.sin(PI * 5 * u)) ** 0.8) * v), m["silk"]).parent = r
        V.grid("bd_val", 200, 14, lambda u, v: (BX1 + 0.026 + 0.012 * np.sin(2 * PI * 34 * u) * v, BY0 + ly * u, 2.135 - (0.10 + 0.115 * np.abs(np.sin(PI * 4 * u)) ** 0.8) * v), m["silk"]).parent = r
        for x in (BX0, BX1):                                    # silk drawn together at the posts
            for y, s in ((BY0, 1), (BY1, -1)):
                rows = []
                for z in np.linspace(2.10, 0.42, 40):
                    w = 0.040 + 0.050 * abs(z - 1.02) ** 0.8 * (1 if z > 1.02 else 0.8)
                    rows.append([(x + C(a) * w * (1 + 0.16 * S(9 * a + 1.5 * z)), y + s * 0.02 + S(a) * w * 0.8 * (1 + 0.16 * S(9 * a + 1.5 * z)), z) for a in [2 * PI * i / 72 for i in range(72)]])
                D.loft("bd_drape", rows, m["silk"], r, cap=False), lathe("bd_tie", [(0.046, 1.00), (0.052, 1.01), (0.052, 1.035), (0.046, 1.045)], m["gld"], r, (x, y + s * 0.02, 0), 30, cap=False)
        self.pil = [self._pillow(m, r, (BX0 + 0.30, ym + s * 0.37, BT + 0.075)) for s in (-1, 1)]
        nz = lambda u, v, f: V.nz(u * 3, v * 3, f)              # noqa: E731

        def cover(u, v, body=None, x0=0.52, sag=1.0):
            x, y = BX0 + x0 + (lx - x0 + 0.03) * u, BY0 - 0.035 + (ly + 0.07) * v
            e = np.maximum(np.maximum(np.abs(v - 0.5) * 2 - 0.90, 0) / 0.10, np.maximum(u - 0.955, 0) / 0.045)
            z = BT + 0.026 + 0.004 * nz(u, v, 2.0) - 0.20 * np.clip(e, 0, 1) ** 1.6 * sag
            if body is not None:
                z = np.maximum(z, body(x, y) * np.clip(1 - e, 0, 1) + z * np.clip(e, 0, 1))
            return x, y, z

        def lying(x, y):
            """What a man looks like under a cover."""
            q = np.clip((x - (BX0 + 0.52)) / 1.58, 0, 1)
            w = np.interp(q, (0, 0.25, 0.6, 0.93, 1.0), (0.275, 0.265, 0.22, 0.17, 0.13))
            h = np.interp(q, (0, 0.2, 0.45, 0.85, 0.94, 1.0), (0.285, 0.275, 0.225, 0.165, 0.270, 0.08))
            d = np.abs(y - ym) / w
            legs = 1 - 0.32 * np.exp(-((y - ym) / 0.05) ** 2) * np.clip((q - 0.42) / 0.1, 0, 1)
            return BT + 0.02 + h * legs * np.sqrt(np.clip(1 - np.clip(d, 0, 1) ** 2.2, 0, 1)) + 0.05 * np.exp(-((d - 0.9) / 0.5) ** 2) + 0.008 * np.sin(26 * x + 9 * y) + 0.006 * np.sin(17 * y - 11 * x)
        self.k = {}
        mk = lambda nm, f, key, nx=130, ny=110: self._put(V.grid(nm, nx, ny, f, m[key]), r)     # noqa: E731
        self.k["made"] = [mk("bd_cov", lambda u, v: cover(u, v), "silk"), mk("bd_fold", lambda u, v: self._fold(cover, u, v), "linen", 40, 110)]
        self.k["in"] = [mk("bd_covi", lambda u, v: cover(u, v, lying, 0.80), "silk", 190, 170), mk("bd_foldi", lambda u, v: self._fold(lambda a, b, **k: cover(a, b, lying, 0.80), u, v), "linen", 40, 170)]
        self.k["open"] = [mk("bd_sheet", lambda u, v: (lambda c: (c[0] - 0.0, c[1], c[2] - 0.010 + 0.004 * nz(u, v, 5.0)))(cover(u, v, None, 0.03)), "linen", 200, 150)]
        self.set("made")

    def _put(self, o, r):
        o.parent = r
        return o

    def _fold(self, f, u, v):
        x, y, z = f(0 * u + 0.004 + 0.13 * u, v)
        return x, y, z + 0.007 + 0.006 * np.sin(PI * u) ** 0.5

    def _pillow(self, m, r, at):
        rows = []
        for z, k in ((-0.080, 0.55), (-0.066, 0.82), (-0.035, 0.97), (0.0, 1.0), (0.032, 0.95), (0.056, 0.80), (0.070, 0.55), (0.076, 0.22)):
            rows.append([(C(a_) * 0.0 + 0.215 * math.copysign(abs(C(a_)) ** 0.62, C(a_)) * k, 0.325 * math.copysign(abs(S(a_)) ** 0.62, S(a_)) * k, z + 0.006 * noise.noise((C(a_) * 3, S(a_) * 3, z * 9))) for a_ in [2 * PI * i / 64 for i in range(64)]])
        o = D.loft("bd_pil", rows, m["linen"], r)
        o.location = at
        return o

    def set(self, kind):
        for k, q in self.k.items():
            show(q, k == kind)


class Room:
    """set(t, wind, open): the curtains at the terrace move by themselves."""

    def __init__(self, m):
        r = self.root = H.empty("rm")
        self.m = m
        xm, w = (RX0 + RX1) / 2, RX1 - RX0
        bx("rm_floor", (xm, 2.6, -0.05), (w + 0.6, 5.6, 0.10), m["tkx"], r, 0), bx("rm_ceil", (xm, 2.6, RH + 0.05), (w + 0.6, 5.6, 0.10), m["ceilw"], r, 0)
        for s, x in ((-1, RX0), (1, RX1)):
            bx("rm_wall", (x + s * 0.05, 2.6, RH / 2), (0.10, 5.3, RH), m["cela"], r, 0), bx("rm_dado", (x - s * 0.006, 2.57, 0.47), (0.018, 4.86, 0.94), m["emer2"], r, 0.002), bx("rm_rail", (x - s * 0.014, 2.57, 0.96), (0.040, 4.86, 0.040), m["gld"], r, 0.006)
        for a, b in ((RX0 - 0.1, -1.04), (1.19, RX1 + 0.1)):    # beside the way to the terrace
            bx("rm_wall", ((a + b) / 2, RY1 + 0.06, RH / 2), (b - a, 0.12, RH), m["cela"], r, 0)
        bx("rm_wall", (0.075, RY1 + 0.06, (2.34 + RH) / 2), (2.24, 0.12, RH - 2.34), m["cela"], r, 0)
        for x in (-1.06, 1.21):
            bx("rm_jamb", (x, RY1 + 0.03, 1.18), (0.08, 0.20, 2.36), m["tkz"], r, 0.006)
        bx("rm_head", (0.075, RY1 + 0.03, 2.38), (2.43, 0.20, 0.09), m["tkx"], r, 0.006)
        for a, b in ((RX0 - 0.1, -0.50), (0.50, RX1 + 0.1)):    # the back of the corridor wall
            bx("rm_back", ((a + b) / 2, 0.145, RH / 2), (b - a, 0.012, RH), m["cela"], r, 0)
        bx("rm_back", (0, 0.145, (2.12 + RH) / 2), (1.00, 0.012, RH - 2.12), m["cela"], r, 0)
        # the terrace
        bx("rm_terr", (0.1, 6.0, -0.11), (5.2, 1.9, 0.20), m["terr"], r, 0.01), bx("rm_hand", (0.1, 6.86, 0.985), (5.2, 0.16, 0.07), m["terr"], r, 0.012), bx("rm_foot", (0.1, 6.86, 0.06), (5.2, 0.12, 0.12), m["terr"], r, 0.01)
        prof = [(0.040, 0.12), (0.040, 0.16), (0.026, 0.20), (0.052, 0.36), (0.050, 0.46), (0.024, 0.66), (0.026, 0.82), (0.040, 0.90), (0.040, 0.95)]
        self.bal = [lathe("rm_bal", prof, m["whited"], r, (-2.3 + 0.24 * k, 6.86, 0), 20) for k in range(21)]
        self.cur = [E.solid("rm_cur", np.zeros((60 * 40, 3)), [(j * 60 + i, j * 60 + i + 1, (j + 1) * 60 + i + 1, (j + 1) * 60 + i) for j in range(39) for i in range(59)], m["silk"], r) for _ in range(2)]
        # what people bring her: petals in a bowl, incense, a comb
        e = H.empty("rm_table", r, (1.32, 2.55, 0))
        lathe("rm_tab", [(0.0001, 0.60), (0.215, 0.60), (0.225, 0.590), (0.215, 0.572), (0.040, 0.560), (0.026, 0.50), (0.040, 0.30), (0.026, 0.12), (0.120, 0.03), (0.130, 0.0)], m["tkz"], e, (0, 0, 0), 40)
        lathe("rm_bowl", [(0.0001, 0.612), (0.050, 0.606), (0.110, 0.640), (0.128, 0.672), (0.121, 0.672), (0.100, 0.646), (0.0001, 0.632)], m["brs"], e, (-0.04, -0.02, 0), 40)
        petals(m, e, (-0.04, -0.02, 0.652), 0.105, 90, 4)
        for k in range(3):
            D.tube("rm_inc", [V3((0.12 + 0.006 * k, 0.08, 0.60)), V3((0.10 + 0.034 * k, 0.09 + 0.01 * k, 0.86))], 0.0018, m["tkz"], e)
        self.smk = E.Puffs("rm_smk", 10, True)
        lathe("rm_ln", [(0.012, 0.0), (0.040, 0.02), (0.046, 0.06), (0.040, 0.10), (0.012, 0.12), (0.008, 0.16)], m["opal"], r, (1.30, 4.45, 1.62), 28, cap=False)
        D.tube("rm_lc", [V3((1.30, 4.45, 1.77)), V3((1.30, 4.45, RH))], 0.005, m["brs"], r)
        self.lamp = BZ.lamp("rm_l", "POINT", (1.0, 0.70, 0.40), 0.0, 0.06)
        self.lamp.location = (1.30, 4.45, 1.58)
        self.bed = Bed(m)

    def set(self, t, wind=1.0, lamp=0.0, smoke=0.0, cam=(0, 0, 0)):
        self.lamp.data.energy = lamp
        n, k = 60, 40
        u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k))
        for j, o in enumerate(self.cur):
            s = (-1, 1)[j]
            ed = 0.075 + s * 1.10
            d = 1 - v                                           # 0 at the rod, 1 at the hem
            wd = 0.34 + 0.05 * np.sin(1.1 * t + 2 * j) * d * wind
            sw = wind * d ** 1.6 * (0.16 * np.sin(1.25 * t + 1.7 * j) + 0.07 * np.sin(2.3 * t + 3.0 * u + j))
            x = ed - s * wd * u
            y = RY1 - 0.09 + 0.030 * np.sin(2 * PI * 6.5 * u + 0.8 * np.sin(1.6 * t + 3 * d)) * (0.6 + 0.4 * d) - 0.20 * wind * d ** 2 * (0.6 + 0.4 * np.sin(1.25 * t + j)) + 0.3 * sw * (0.4 + u)
            o.data.vertices.foreach_set("co", np.stack([x + 0.4 * sw * u, y, 0.03 + 2.29 * v], -1).reshape(-1, 3).astype(np.float32).ravel())
            o.data.update()
        for i in range(10):
            q = (0.21 * t + i / 10) % 1.0
            if smoke:
                self.smk.set(i, (1.42 + 0.03 * S(5 * q + t * 0.7) * q, 2.64, 0.87 + 0.85 * q), cam, 0.012 + 0.055 * q, float(0.30 * smoke * S(PI * min(1, q * 1.05))), (0.55, 0.60, 0.62), 0.5 * t + i)
            else:
                self.smk.set(i, (0, 0, -300), cam, 0.01, 0.0, (0, 0, 0), 0.0)


# ---------------------------------------------------------------- the sea
class Sea:
    """The bay below the terrace. set(t, k): k = 1 the surf rolls in, 0 it lies still like glass."""

    def __init__(self, m, rng):
        self.m = m
        nx, ny = 260, 420
        u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, ny))
        self.X, self.Y = (110 * np.sign(u) * np.abs(u) ** 1.35).ravel(), (16 + 190 * v ** 1.7).ravel()
        g = np.arange(nx * ny).reshape(ny, nx)
        self.o = E.solid("se_near", np.stack([self.X, self.Y, 0 * self.X], 1), np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4), m["sea"], None)
        self.o.data.attributes.new("foam", "FLOAT", "POINT")
        self.far = E.solid("se_far", [(-2500, 205, SEA - 0.05), (2500, 205, SEA - 0.05), (2500, 2600, SEA - 0.05), (-2500, 2600, SEA - 0.05)], [(0, 1, 2, 3)], m["sea"], None)
        self.sand = V.grid("se_sand", 80, 80, lambda a, b: (-90 + 180 * a, 7.2 + 22 * b, SEA + 1.9 - 0.150 * (22 * b) + 0.10 * V.nz(a * 60, b * 10, 1.0)), m["sandb"])
        self.w1, self.w2 = 0.5 * V.nz(self.X, self.Y * 0.2, 0.045, 3), 0.5 * V.nz(self.X, self.Y * 0.4, 0.16, 5)
        self.palms = []
        me = [B.palm_mesh(random.Random(k), (m["ptrunk"], m["frond"]), h, ln) for k, h, ln in ((3, 9.2, 1.3), (5, 8.4, -1.2))]
        for k, x, y, a in ((0, -3.3, 9.6, 2.6), (1, 3.5, 10.4, 0.2), (0, 6.6, 12.5, 4.2), (1, -7.2, 12.0, 2.0)):
            o = bpy.data.objects.new("se_palm", me[k])
            bpy.context.scene.collection.objects.link(o)
            self.palms.append((o, x, y, a))
        self.stars = CN.stars(9, 700)
        self.moon = CN.Moon(m)

    def set(self, t, k=1.0, cam=(0, 0, 0), moon=None, stars=True, on=True):
        for o in (self.o, self.sand, self.far):
            o.location.z = 0 if on else -400
        self.stars.location = cam if stars else (0, 0, -900)
        self.moon.set(cam, moon, 0.034, 0.36)
        for i, (o, x, y, a) in enumerate(self.palms):
            sw = k * (0.030 * S(1.15 * t + 1.3 * i) + 0.015 * S(2.6 * t + i))
            o.matrix_world = tr((x, y, SEA + 1.2 if on else -400)) @ rot(sw, 4, "Y") @ rot(a + 0.5 * sw, 4, "Z")
        if not on:
            return
        self.m["seaW"].default_value, self.m["seaS"].default_value = 0.7 * t, 0.025 + 0.42 * k
        d = self.Y - 23.0                                       # metres from the edge of the water
        ph = 2 * PI * (np.power(np.maximum(d + 8, 0.1), 0.72) * 0.30 + 0.13 * t) + 2.2 * self.w1
        c = np.cos(ph)
        near = np.exp(-np.clip(d, 0, None) / 38)
        cr = np.clip(c, 0, 1) ** 3.5
        z = SEA + k * ((0.25 + 0.95 * near) * (cr - 0.25) * np.clip((d + 6) / 10, 0.05, 1) + 0.16 * self.w2)
        lag = np.clip(np.cos(ph - 0.75), 0, 1) ** 2.2           # white water runs behind the crest, towards the beach it covers everything
        f = k * np.clip(np.clip((26 - d) / 20, 0, 1) * (0.95 * cr + 0.80 * lag) + 0.85 * np.exp(-((d - 1.0 - 2.0 * np.sin(0.8 * t + 3 * self.w1)) / 1.6) ** 2), 0, 1)
        self.o.data.vertices.foreach_set("co", np.stack([self.X, self.Y, z], 1).astype(np.float32).ravel())
        self.o.data.attributes["foam"].data.foreach_set("value", (f * 0.95 + 0.0 * f).astype(np.float32)), self.o.data.update()


# ---------------------------------------------------------------- the stairs
STEPS, RISE, RUN, SW_ = 11, 0.168, 0.285, 0.80
SY0 = 0.0                                                       # where the first riser stands
STOP_, SZT = SY0 + STEPS * RUN, STEPS * RISE


class Stairs:
    def __init__(self, m):
        r = self.root = H.empty("st", None, (SX, 0, 0))
        bx("st_floor", (0, SY0 - 2.5, -0.05), (2 * SW_ + 0.4, 5.0, 0.10), m["terr"], r, 0)
        for i in range(STEPS):
            y, z = SY0 + i * RUN, (i + 1) * RISE
            bx("st_step", (0, y + (STOP_ - y) / 2 + 0.6, z - RISE / 2), (2 * SW_ + 0.1, STOP_ - y + 1.2, RISE), m["terr"], r, 0.004), bx("st_nose", (0, y + 0.012, z - 0.012), (2 * SW_ + 0.02, 0.05, 0.026), m["whited"], r, 0.006)
        D_ = STOP_ + 1.55                                       # the wall behind the landing
        bx("st_land", (1.6, STOP_ + 0.78, SZT - 0.05), (4.8, 1.56, 0.10), m["terr"], r, 0)
        bx("st_wall", (-SW_ - 0.05, 0.3, 2.4), (0.10, 9.8, 4.9), m["plast"], r, 0), bx("st_wall", (SW_ + 0.05, STOP_ / 2 - 2.2, 2.4), (0.10, STOP_ + 4.4, 4.9), m["plast"], r, 0)
        for a, b, c, d in ((-SW_, -0.42, 0, 4.9), (0.42, 4.0, 0, 4.9), (-0.42, 0.42, 0, SZT + 0.95), (-0.42, 0.42, SZT + 2.10, 4.9)):
            bx("st_back", ((a + b) / 2, D_ + 0.05, (c + d) / 2), (b - a, 0.10, d - c), m["plast"], r, 0)
        for x in (-0.44, 0.0, 0.44):
            bx("st_win", (x, D_ + 0.03, SZT + 1.52), (0.045, 0.09, 1.20), m["tkz"], r, 0.004)
        for z in (0.93, 1.60, 2.12):
            bx("st_win", (0, D_ + 0.03, SZT + z), (0.92, 0.09, 0.045), m["tkx"], r, 0.004)
        bx("st_ceil", (1.2, 1.2, 4.85), (6.4, 9.0, 0.10), m["ceilw"], r, 0), bx("st_side", (4.0, STOP_ + 0.78, 3.4), (0.1, 1.6, 3.2), m["plast"], r, 0)
        bx("st_front", (2.5, STOP_ - 0.02, 3.4), (3.3, 0.06, 3.2), m["plast"], r, 0)
        sl = math.atan2(RISE, RUN)
        for s in (-1, 1):                                       # rails
            D.tube("st_rail", [V3((s * (SW_ - 0.065), SY0 - 0.25, 0.88)), V3((s * (SW_ - 0.065), SY0 - 0.02, 0.90)), V3((s * (SW_ - 0.065), STOP_ - 0.10, SZT + 0.88)), V3((s * (SW_ - 0.065), STOP_ + 0.10, SZT + 0.90))], 0.024, m["tky"], r)
            for k in range(3):
                q = 0.3 + 1.2 * k
                D.tube("st_hold", [V3((s * SW_, q, 0.84 + q * math.tan(sl))), V3((s * (SW_ - 0.065), q, 0.87 + q * math.tan(sl)))], 0.008, m["brs"], r)
        globe(m, r, (0.0, STOP_ + 0.75, 4.55 - 0.6), 0.11)
        self.lamp = BZ.lamp("st_l", "POINT", (1.0, 0.74, 0.46), 0.0, 0.10)
        self.lamp.location = (SX, STOP_ + 0.75, 3.95)
        # the way up, for cloth and for water
        P = [(0, y, 0.0) for y in np.linspace(-4.0, -0.10, 60)]
        for i in range(STEPS):
            y, z = SY0 + i * RUN, (i + 1) * RISE
            P += [(0, y - 0.012, z - RISE + 0.02), (0, y - 0.014, z - 0.03), (0, y + 0.02, z), (0, y + RUN * 0.55, z), (0, y + RUN - 0.06, z)]
        c = (0.55, STOP_ + 0.20)
        P += [(0, STOP_ + 0.05, SZT), (0, STOP_ + 0.18, SZT)] + [(c[0] - 0.55 * C(a), c[1] + 0.55 * S(a), SZT) for a in np.linspace(0.08, PI / 2, 16)] + [(x, c[1] + 0.55, SZT) for x in np.linspace(0.65, 3.6, 20)]
        self.path, self.wpath = self._way(P, 0.10), self._way(P, 0.012)

    def _way(self, P, soft):
        """Points of a line on the steps → (length, points, side, normal), rounded over `soft` metres."""
        P = np.array(P, float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = 1600
        s = np.linspace(0, d[-1], n)
        q = np.stack([np.interp(s, d, P[:, k]) for k in range(3)], 1)
        w = max(1, int(soft / (d[-1] / n)))
        ker = np.hanning(2 * w + 3)
        ker /= ker.sum()
        z0 = q[:, 2].copy()
        q = np.stack([np.convolve(np.pad(q[:, k], w + 1, "edge"), ker, "valid") for k in range(3)], 1)
        if soft > 0.05:                                         # cloth lies on the noses of the steps, it cannot go through them
            q[:, 2] = np.maximum(q[:, 2] + 0.045 * (np.gradient(q[:, 2]) > 0.02 * d[-1] / n * 5), 0)
            for _ in range(3):
                q[:, 2] = np.maximum(q[:, 2], np.convolve(np.pad(np.maximum(q[:, 2], z0 + 0.012), 12, "edge"), np.ones(25) / 25, "valid"))
        t = np.gradient(q, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        h = np.stack([t[:, 1], -t[:, 0], 0 * t[:, 0]], 1)
        h /= np.linalg.norm(h, axis=1)[:, None] + 1e-9
        return s, q + np.array((SX, 0, 0)), h, np.cross(h, t)


class Train:
    """A long wet dress that drags behind somebody. set(way, s0, s1, w(v), t): v = 0 at her, 1 at the end of the cloth."""

    def __init__(self, m, name="qt", nu=84, nv=340):
        self.nu, self.nv = nu, nv
        self.o = E.solid(name, np.zeros((nu * nv, 3)), [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], m["silkw"], None)
        self.u, self.v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
        self.r = 0.5 * V.nz(self.u.ravel() * 2, self.v.ravel() * 9, 1.0, 4).reshape(nv, nu)
        self.set()

    def set(self, way=None, s0=0.0, s1=1.0, w=(0.30, 0.55), t=0.0, high=0.05, near=0.0):
        self.o.location = (0, 0, 0) if way else (0, 0, -400)
        if not way:
            return
        L, P, sd, up = way
        u, v = self.u, self.v
        s = s0 + (s1 - s0) * v
        wd = w[0] + (w[1] - w[0]) * smooth(v * 1.6)
        end = np.clip((v - 0.86) / 0.14, 0, 1)
        wd = wd * np.sqrt(np.clip(1 - 0.92 * end ** 2, 0.02, 1)) * (1 + 0.05 * np.sin(9 * v + 1.3))
        k = np.stack([np.interp(s.ravel(), L, P[:, i]) for i in range(3)], 1), np.stack([np.interp(s.ravel(), L, sd[:, i]) for i in range(3)], 1), np.stack([np.interp(s.ravel(), L, up[:, i]) for i in range(3)], 1)
        ph = 2.6 * self.r + 3.0 * v + 0.35 * np.sin(1.4 * t + 7 * v)
        f = 0.5 + 0.5 * np.sin(PI * (7.5 * u) + ph)
        g = 0.5 + 0.5 * np.sin(PI * (3.2 * u) - 1.6 * ph + 1.0)
        h = high * (0.62 * f + 0.55 * g) * (1 - 0.55 * v) * (1 - np.abs(u) ** 6) + 0.008 + 0.010 * np.sin(38 * v + 5 * u + 2 * self.r) * (1 - v * 0.5) + 0.010
        h = h + near * np.exp(-(s - min(s0, s1)) / 0.22 if s1 > s0 else -(s0 - s) / 0.22) * (1 - 0.5 * u * u)
        x = u * wd + 0.05 * np.sin(5 * v + 0.6 * t) * v + 0.020 * np.cos(PI * 7.5 * u + ph) * (1 - v)
        X = k[0] + k[1] * x.ravel()[:, None] + k[2] * np.maximum(h, 0.006).ravel()[:, None]
        self.o.data.vertices.foreach_set("co", X.astype(np.float32).ravel()), self.o.data.update()


class Creep:
    """Water that runs along a way (also up the stairs). set(way, s0, s1, w, t)."""

    def __init__(self, m, name="qc", nu=60, nv=900):
        self.nu, self.nv = nu, nv
        self.o = E.solid(name, np.zeros((nu * nv, 3)), [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], m["film"], None)
        self.o.data.attributes.new("wet", "FLOAT", "POINT")
        self.o.visible_shadow = False
        self.u, self.v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
        self.set()

    def set(self, way=None, s0=0.0, s1=1.0, w=0.7, t=0.0, a=0.85):
        self.o.location = (0, 0, 0) if way else (0, 0, -400)
        if not way:
            return
        L, P, sd, up = way
        s = (s0 + (s1 - s0) * self.v)
        I = lambda A: np.stack([np.interp(s.ravel(), L, A[:, i]) for i in range(3)], 1)    # noqa: E731, E741
        X = I(P) + I(sd) * (self.u * w).ravel()[:, None] + I(up) * (0.006 + 0.004 * np.sin(24 * s - 9 * t + 4 * self.u)).ravel()[:, None]
        n = V.nz((self.u * w * 2.6).ravel(), (s * 1.7 - 0.0 * t).ravel(), 1.0, 7).reshape(s.shape) * 0.5
        f = smooth((1.02 - np.abs(self.u) + 0.55 * n) / 0.25) * smooth(((s1 - s) + 0.30 * n) / 0.14) * smooth((s - s0) / 0.3)
        self.o.data.vertices.foreach_set("co", X.astype(np.float32).ravel())
        self.o.data.attributes["wet"].data.foreach_set("value", (a * f).ravel().astype(np.float32)), self.o.data.update()


def straight(x, y0, y1, z=0.0, n=60):
    """A way along the floor of the corridor from y0 to y1."""
    y = np.linspace(y0, y1, n)
    P = np.stack([x + 0 * y, y, z + 0 * y], 1)
    s = np.sign(y1 - y0)
    return np.abs(y - y0), P, np.tile((s, 0, 0), (n, 1)).astype(float), np.tile((0, 0, 1), (n, 1)).astype(float)


# ---------------------------------------------------------------- the lobby
def jacket(m, name="jk"):
    """A uniform jacket on its hanger. The hook of the hanger is at the origin, it looks to -Y. Returns a list of objects."""
    e = H.empty(name)
    rows = []
    for z, w, d, y in ((-0.800, 0.235, 0.095, 0.0), (-0.70, 0.232, 0.092, 0.0), (-0.55, 0.215, 0.088, 0.0), (-0.42, 0.222, 0.094, 0.0), (-0.30, 0.232, 0.098, 0.0), (-0.22, 0.236, 0.088, 0.0), (-0.165, 0.222, 0.066, 0.004), (-0.130, 0.160, 0.050, 0.008), (-0.100, 0.085, 0.044, 0.010), (-0.080, 0.060, 0.046, 0.010)):
        rows.append([(math.copysign(abs(C(a)) ** 0.75, C(a)) * w, y + math.copysign(abs(S(a)) ** 0.9, S(a)) * d * (1 + 0.05 * S(7 * a + 9 * z)), z) for a in [2 * PI * i / 56 for i in range(56)]])
    D.loft(name + "_b", rows, m["jade"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.006
    for s in (-1, 1):
        q = D.bez([V3((s * 0.205, 0.004, -0.185)), V3((s * 0.262, 0.0, -0.30)), V3((s * 0.275, -0.006, -0.50)), V3((s * 0.268, -0.030, -0.755))], 26)
        rows = []
        for i, p in enumerate(q):
            u = i / 26
            rows.append([tuple(p + V3((C(a) * (0.066 - 0.018 * u), S(a) * (0.070 - 0.016 * u), 0.02 * C(a) * -s * (1 - u))) * (1 + 0.05 * S(5 * a + 20 * u))) for a in [2 * PI * k / 28 for k in range(28)]])
        D.loft(name + "_s", rows, m["jade"], e, cap=False)
        D.loft(name + "_c", [[tuple(q[-1] + V3((C(a) * r, S(a) * r * 1.05, z))) for a in [2 * PI * k / 28 for k in range(28)]] for z, r in ((0.05, 0.0515), (0.05, 0.053), (0.042, 0.0535), (0.036, 0.053))], m["gld"], e, cap=False)
        # the lapel
        L = [(s * 0.012, -0.098, -0.42), (s * 0.095, -0.094, -0.20), (s * 0.085, -0.080, -0.125), (s * 0.050, -0.048, -0.082), (s * 0.030, -0.066, -0.13)]
        E.solid(name + "_l", [(x, y - 0.006, z) for x, y, z in L], [(0, 1, 2, 3, 4) if s < 0 else (4, 3, 2, 1, 0)], m["jade"], e, False).modifiers.new("t", "SOLIDIFY").thickness = 0.005
    for z in (-0.46, -0.56, -0.66):
        lathe(name + "_k", [(0.0001, 0.006), (0.009, 0.005), (0.011, 0.0), (0.0001, 0.0)], m["gld"], e, (0, 0, 0), 20).matrix_local = tr((0.012, -0.096, z)) @ rot(PI / 2, 4, "X")
    bx(name + "_t", (0.105, -0.100, -0.285), (0.075, 0.004, 0.024), m["gld"], e, 0.002)
    D.tube(name + "_h", [V3((C(a) * 0.022, 0, -0.022 + S(a) * 0.022)) for a in np.linspace(-0.4, PI, 16)] + [V3((-0.022, 0, -0.04)), V3((0, 0, -0.065)), V3((0, 0, -0.10))], 0.0025, m["brs"], e)
    return e


def key(m, par, at, tag, green=False):
    """A room key on a hook: a brass key and a drop of wood with the number."""
    e = H.empty("ky", par, at)
    D.tube("ky_h", [V3((0, 0.012, 0.004)), V3((0, -0.016, 0.0)), V3((0, -0.020, 0.010))], 0.0022, m["brs"], e)
    D.tube("ky_r", [V3((C(a) * 0.011, -0.013, -0.009 + S(a) * 0.011)) for a in np.linspace(0, 2 * PI, 25)], 0.0014, m["brs"], e)
    D.tube("ky_s", [V3((0.006, -0.011, -0.018)), V3((0.012, -0.011, -0.075))], 0.0026, m["brs"], e)
    bx("ky_b", (0.0165, -0.011, -0.068), (0.011, 0.0024, 0.012), m["brs"], e, 0.0006)
    D.tube("ky_o", [V3((0.0055 + C(a) * 0.009, -0.011, -0.0245 + S(a) * 0.009)) for a in np.linspace(0, 2 * PI, 25)], 0.0020, m["brs"], e)
    if green:
        D.tube("ky_g", D.bez([V3((0, -0.013, -0.020)), V3((-0.010, -0.015, -0.034)), V3((-0.012, -0.015, -0.046))], 10), 0.0024, m["silk"], e)
        q = H.empty("ky_sh", e)
        q.matrix_local = tr((-0.012, -0.018, -0.068)) @ rot(PI / 2, 4, "X") @ rot(PI, 4, "Z")
        scallop("ky_shell", m["gld"], q, 0.030)
    else:
        lathe("ky_w", [(0.0001, 0.0), (0.010, -0.004), (0.017, -0.026), (0.015, -0.046), (0.0001, -0.052)], m["tkz"], e, (-0.008, -0.013, -0.020), 24).scale = (1, 0.45, 1)
        K.text("ky_n", tag, 0.0135, m["enam"], (-0.008, -0.0215, -0.049), (PI / 2, 0, 0), e, 0.0004)
    return e


class Lobby:
    def __init__(self, m):
        r = self.root = H.empty("lb", None, (LX, 0, 0))
        self.m = m
        bx("lb_floor", (0, 0, -0.05), (7, 7, 0.10), m["terr"], r, 0), bx("lb_back", (0, 2.65, 1.5), (7, 0.1, 3.0), m["plast"], r, 0), bx("lb_ceil", (0, 0, 3.05), (7, 7, 0.1), m["ceilw"], r, 0)
        for k in range(46):                                     # teak slats behind the desk
            bx("lb_slat", (-1.62 + 0.072 * k, 2.585, 1.30), (0.046, 0.03, 2.6), m["tkz"], r, 0.004)
        for s in (-1, 1):
            bx("lb_side", (s * 2.6, 0, 1.5), (0.1, 6, 3), m["plast"], r, 0)
        bx("lb_desk", (0, 1.62, 0.52), (3.1, 0.50, 1.04), m["tkx"], r, 0.012), bx("lb_top", (0, 1.60, 1.06), (3.24, 0.62, 0.045), m["terr"], r, 0.012), bx("lb_gold", (0, 1.366, 0.93), (3.1, 0.006, 0.025), m["gld"], r, 0.002)
        # the keys
        kx, kz = -0.42, 1.80
        bx("lb_kb", (kx, 2.555, kz), (0.98, 0.030, 0.80), m["tkx"], r, 0.006)
        for k in range(6):
            bx("lb_kv", (kx - 0.48 + 0.192 * k, 2.503, kz), (0.016, 0.094, 0.79), m["tkz"], r, 0.002)
        for k in range(5):
            bx("lb_kh", (kx, 2.500, kz - 0.392 + 0.196 * k), (0.98, 0.10, 0.016), m["tkx"], r, 0.002)
        n = 401
        for j in range(4):
            for i in range(5):
                x, z = kx - 0.384 + 0.192 * i, kz + 0.392 - 0.196 * j - 0.055
                if (i, j) == (4, 2):
                    self.hers = (LX + x, 2.50, z - 0.05)
                    key(m, r, (x, 2.532, z), "", True)
                else:
                    if (i * 7 + j * 5) % 6 != 1:
                        key(m, r, (x, 2.532, z), str(n))
                n += 1
        # the rule, in enamel
        sx, sz = 0.62, 1.86
        self.sign = (LX + sx, 2.54, sz)
        bx("lb_sg0", (sx, 2.550, sz), (0.62, 0.020, 0.44), m["emer2"], r, 0.012), bx("lb_sg1", (sx, 2.538, sz), (0.585, 0.006, 0.405), m["enam"], r, 0.008)
        for k, (tx, sz_, dz) in enumerate((("DEAR GUESTS", 0.042, 0.130), ("PLEASE DO NOT", 0.052, 0.050), ("WEAR GREEN", 0.074, -0.034), ("ON THE BEACH", 0.052, -0.118))):
            K.text("lb_tx", tx, sz_, m["emer2" if k == 2 else "ink"], (sx, 2.5345, sz + dz), (PI / 2, 0, 0), r, 0.0006, LORA)
        lathe("lb_bell", [(0.0001, 0.058), (0.012, 0.057), (0.030, 0.046), (0.040, 0.022), (0.042, 0.010), (0.036, 0.010), (0.036, 0.0), (0.0001, 0.0)], m["brs"], r, (0.72, 1.46, 1.083), 36)
        for x in (-1.2, 1.2):
            globe(m, r, (x, 0.6, 2.62), 0.12)
        # the new uniforms
        e = self.rack = H.empty("lb_rack", r, (0.66, 0.72, 0))
        for s in (-1, 1):
            D.tube("lb_rp", [V3((s * 0.60, 0, 0.05)), V3((s * 0.60, 0, 1.66))], 0.014, m["brs"], e), bx("lb_rf", (s * 0.60, 0, 0.035), (0.05, 0.46, 0.03), m["brs"], e, 0.006)
        D.tube("lb_rb", [V3((-0.64, 0, 1.66)), V3((0.64, 0, 1.66))], 0.014, m["brs"], e)
        j0 = jacket(m)
        j0.parent = e
        self.jk = [j0]
        for k in range(1, 6):
            j = U._clone(j0, e)
            self.jk.append(j)
        for k, j in enumerate(self.jk):
            j.matrix_local = tr((-0.42 + 0.168 * k, 0.0, 1.690)) @ rot(-0.98 + 0.03 * S(5 * k), 4, "Z")
        self.nu, self.nv = 70, 150
        self.cl = E.solid("lb_cloth", np.zeros((70 * 150, 3)), [(j * 70 + i, j * 70 + i + 1, (j + 1) * 70 + i + 1, (j + 1) * 70 + i) for j in range(149) for i in range(69)], m["linen"], e)
        self.cl.modifiers.new("t", "SOLIDIFY").thickness = 0.004
        self.set(0.0)

    def set(self, q=0.0, on=True):
        """q: how far the cover has slid off (0 .. 1)."""
        u, v = np.meshgrid(np.linspace(-1, 1, self.nu), np.linspace(0, 1, self.nv))
        # the way of the cloth: up at the back, over the bar, down in front, along the floor
        Y = np.array([0.34, 0.36, 0.30, 0.10, 0.0, -0.10, -0.30, -0.36, -0.40, -0.44, -0.50, -0.70, -1.9])
        Z = np.array([0.32, 0.90, 1.52, 1.70, 1.725, 1.70, 1.52, 0.90, 0.32, 0.05, 0.02, 0.02, 0.02])
        d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(Y), np.diff(Z)))])
        s = v * d[8] + q * (d[9] + 0.12)
        y, z = np.interp(s, d, Y), np.interp(s, d, Z)
        dn = np.clip((s - d[9]) / 0.4, 0, None)                 # what has reached the floor lies in folds
        y = np.where(s > d[9], -0.44 - 0.30 * (1 - np.exp(-0.8 * dn)) - 0.05 * np.sin(9 * dn + 2 * u), y)
        z = np.where(s > d[9], 0.03 + 0.10 * np.abs(np.sin(5.5 * dn + 1.4 * u)) + 0.02 * np.sin(17 * u), z)
        x = u * (0.70 - 0.04 * q) + 0.018 * np.sin(2.2 * s + 1) * u
        fold = 0.018 * np.sin(17 * u + 1.3 * np.sin(1.7 * s)) * np.clip(np.abs(1.70 - z) / 0.5, 0, 1)
        y = y + np.where(y < 0, -1, 1) * fold
        self.cl.data.vertices.foreach_set("co", np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32).ravel()), self.cl.data.update()
        self.cl.location = (0, 0, 0) if q < 0.999 or on else (0, 0, -300)


# ---------------------------------------------------------------- a wave like silk
def wavemat(name="q_wave"):
    m, W, st = seawater(name)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    mx = p.inputs["Base Color"].links[0].from_node
    mx.inputs[6].default_value = (0.004, 0.120, 0.062, 1)
    at, mu = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMath")
    at.attribute_name, mu.operation = "thin", "MULTIPLY"
    mu.inputs[1].default_value = 0.42
    nt.links.new(at.outputs["Fac"], mu.inputs[0]), nt.links.new(mu.outputs[0], p.inputs["Emission Strength"])
    p.inputs["Emission Color"].default_value = (0.02, 0.62, 0.30, 1)
    for q in nt.nodes:
        if q.type == "TEX_NOISE" and q.noise_dimensions == "3D":
            q.inputs["Scale"].default_value = 3.4
        if q.type == "MAPPING":
            q.inputs["Scale"].default_value = (0.9, 2.6, 2.6)
    return m, W, st


class Wave:
    """One wave at night with the moon behind it. set(t, k): k 0 .. 1 how high it has come up."""

    def __init__(self, m):
        self.mt, self.W, self.S = wavemat()
        nu, nv = self.nu, self.nv = 260, 190
        self.o = E.solid("wv", np.zeros((nu * nv, 3)), [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], self.mt, None)
        for a in ("foam", "thin"):
            self.o.data.attributes.new(a, "FLOAT", "POINT")
        self.u, self.v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
        self.r1, self.r2 = V.nz((self.u * 3).ravel(), (self.v * 1.5).ravel(), 1.0, 5).reshape(nv, nu) * 0.5, V.nz((self.u * 16).ravel(), (self.v * 9).ravel(), 1.0, 6).reshape(nv, nu) * 0.5
        self.set()

    def set(self, t=0.0, k=None):
        self.o.location = (WX, 0, 0) if k is not None else (0, 0, -400)
        if k is None:
            return
        u, v = self.u, self.v
        x = 9.0 * u
        vk = (0, 0.24, 0.34, 0.42, 0.50, 0.57, 0.62, 0.66, 0.69, 0.71, 0.74, 0.80, 0.87, 1.0)
        a = np.interp(v, vk, (-6.5, -1.3, -0.30, 0.34, 0.66, 0.58, 0.32, 0.10, -0.04, 0.00, 0.22, 0.75, 1.9, 9.0))
        b = np.interp(v, vk, (0.0, 0.02, 0.12, 0.34, 0.62, 0.86, 0.96, 0.97, 0.89, 0.97, 1.05, 1.02, 0.70, 0.0))
        for _ in range(9):
            a[1:-1], b[1:-1] = (a[:-2] + 2 * a[1:-1] + a[2:]) / 4, (b[:-2] + 2 * b[1:-1] + b[2:]) / 4
        H_ = k * (2.35 + 0.30 * self.r1 + 0.16 * np.sin(0.9 * x + 0.5 * t)) * (1 - 0.55 * np.abs(u + 0.15) ** 2)
        fold = np.sin(4.2 * x + 2.5 * self.r1 + 0.8 * t)        # it falls in folds, like a dress
        y = a * (0.55 + 0.45 * k) + 0.40 * np.sin(0.5 * x + 0.8) + 0.13 * fold * np.clip(b * 2, 0, 1) * k
        z = b * H_ + 0.05 * self.r2 * (1 - b) + 0.05 * np.sin(1.3 * x + 2 * a - 1.4 * t) * (1 - b)
        thin = np.clip((b - 0.06) / 0.88, 0, 1) ** 1.25 * k * (0.70 + 0.42 * fold)
        foam = np.exp(-((v - 0.695) / 0.022) ** 2) * (0.75 + 0.9 * self.r2) * k + 0.16 * np.clip(1 - np.abs(v - 0.16) / 0.12, 0, 1) * (0.6 + self.r1)
        self.o.data.vertices.foreach_set("co", np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32).ravel())
        self.o.data.attributes["foam"].data.foreach_set("value", foam.astype(np.float32).ravel()), self.o.data.attributes["thin"].data.foreach_set("value", thin.astype(np.float32).ravel())
        self.o.data.update()
        self.W.default_value, self.S.default_value = 0.7 * t, 0.35


# ---------------------------------------------------------------- the house from the water, and the house in the water
class Front:
    """Five floors at the edge of the bay. In the water it stands on its head, and there the lights are on."""
    NF, NB, BWD, FH = 5, 5, 3.3, 2.9

    def __init__(self, m):
        nf, nb, w, h = self.NF, self.NB, self.BWD, self.FH
        self.up, self.dn = H.empty("fr_up", None, (FX, 0, 0.5)), H.empty("fr_dn", None, (FX, 0, 0.5))
        W2 = nb * w / 2
        for root, lit in ((self.up, False), (self.dn, True)):
            wall, gl, it = m["conc"] if not lit else m["concw"], m["glassn"] if not lit else m["win"], []
            it += [(tr((0, 1.4, nf * h / 2 + 0.6)), (2 * W2 + 0.6, 2.0, nf * h + 1.2)), (tr((0, 0.2, nf * h + 1.35)), (2 * W2 + 1.6, 3.6, 0.35))]
            for f in range(nf):
                it += [(tr((0, 0.0, f * h + 0.55)), (2 * W2 + 0.7, 1.5, 0.18)), (tr((0, -0.70, f * h + 1.02)), (2 * W2 + 0.7, 0.08, 0.80))]
            for b in range(nb + 1):
                it.append((tr((-W2 + b * w, 0.0, nf * h / 2 + 0.6)), (0.22, 1.5, nf * h + 1.2)))
            BZ.boxes("fr_wall", it, wall, root)
            BZ.boxes("fr_win", [(tr((-W2 + (b + 0.5) * w, 0.38, f * h + 1.72)), (w - 0.9, 0.05, 1.95)) for f in range(nf) for b in range(nb)], gl, root)
            BZ.boxes("fr_mul", [(tr((-W2 + (b + 0.5) * w + dx, 0.34, f * h + 1.72)), (0.07, 0.05, 1.95)) for f in range(nf) for b in range(nb) for dx in (-0.4, 0.4)], wall, root)
        self.ppl = []                                           # who works there
        for k, (f, b, kind) in enumerate(((0, 1, 0), (0, 3, 1), (1, 0, 1), (1, 2, 0), (1, 4, 1), (2, 1, 2), (2, 3, 0), (3, 2, 1), (3, 4, 0))):
            self.ppl.append((self._man(m, kind), -W2 + (b + 0.5) * w, f * h + 0.70, k, kind))
        self.sea = V.grid("fr_sea", 3, 3, lambda u, v: (FX - 60 + 120 * u, -60 + 60.4 * v, 0 * u), self._skin(m))
        for o in fam(self.up):
            o.visible_glossy = False
        for o in fam(self.dn):
            o.visible_camera = o.visible_diffuse = o.visible_shadow = False
        self.rest = [(self.up, 0.5), (self.dn, 0.5), (self.sea, 0.0)]
        me = B.palm_mesh(random.Random(12), (m["ptrunk"], m["frond"]), 9.5, 1.6)
        for x, y, a, s in ((-13.0, 0.5, 2.8, 1.15), (12.6, 0.0, 0.3, 1.2), (-16.5, 2.5, 2.0, 1.4), (17, 2, 1.0, 1.3)):
            o = bpy.data.objects.new("fr_palm", me)
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = tr((FX + x, y, 0.2)) @ rot(a, 4, "Z") @ Matrix.Scale(s, 4)
            self.rest.append((o, 0.2))
        self.rest.append((V.grid("fr_hill", 120, 2, lambda u, v: (FX - 120 + 240 * u, 40 + 0 * u, -0.5 + v * (9 + 5 * np.sin(5 * u + 1) + 3 * np.sin(13 * u) + 1.2 * np.sin(41 * u))), m["far"]), 0.0))
        self.rest.append((BZ.boxes("fr_quay", [(tr((FX, 1.0, 0.05)), (240, 2.6, 0.9))], m["conc"], None), 0.0))

    def _skin(self, m):
        """Still water, long soft ripples."""
        q, self.W, st = KH.water("fr_skin", 0.5)
        for n in q.node_tree.nodes:
            if n.type == "MAPPING":
                n.inputs["Scale"].default_value = (0.20, 0.75, 1)
            elif n.type == "BUMP":
                n.inputs["Distance"].default_value, n.inputs["Strength"].default_value = 0.022, 0.6
            elif n.type == "TEX_NOISE":
                n.inputs["Detail"].default_value = 1.5
        p = q.node_tree.nodes["Principled BSDF"]
        p.inputs["Roughness"].default_value = 0.0
        return q

    def _man(self, m, kind):
        """A dark shape behind a window: 0 carries a pile of sheets, 1 pushes a cart, 2 stands and waves."""
        e = H.empty("fr_man", self.dn)
        ell = lambda cx, cz, a, b, n=24: [(cx + C(q) * a, 0, cz + S(q) * b) for q in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        bits = [ell(0, 1.63, 0.105, 0.135), [(-0.20, 0, 0.78), (0.20, 0, 0.78), (0.215, 0, 1.40), (0.10, 0, 1.50), (-0.10, 0, 1.50), (-0.215, 0, 1.40)], [(-0.17, 0, 0.0), (-0.03, 0, 0.0), (0.0, 0, 0.80), (-0.19, 0, 0.80)], [(0.05, 0, 0.0), (0.18, 0, 0.0), (0.19, 0, 0.80), (0.0, 0, 0.80)]]
        if kind == 0:
            bits += [[(0.15, 0, 1.02), (0.62, 0, 1.02), (0.62, 0, 1.42), (0.15, 0, 1.42)], [(0.10, 0, 1.30), (0.10, 0, 1.16), (0.40, 0, 0.95), (0.42, 0, 1.03)]]
        elif kind == 1:
            bits += [[(0.55, 0, 0.12), (1.25, 0, 0.12), (1.25, 0, 0.98), (0.55, 0, 0.98)], [(0.12, 0, 1.32), (0.12, 0, 1.18), (0.56, 0, 0.92), (0.56, 0, 1.00)], ell(0.68, 0.08, 0.08, 0.08), ell(1.12, 0.08, 0.08, 0.08)]
        for k, q in enumerate(bits):
            E.solid("fr_bit", [(x, 0.002 * k, z) for x, _, z in q], [tuple(range(len(q)))], m["inkw"], e, False)
        if kind == 2:
            self.arm = H.empty("fr_arm", e, (0.19, 0, 1.38))
            E.solid("fr_bit", [(-0.05, 0, 0.0), (0.05, 0, 0.0), (0.045, 0, 0.62), (-0.045, 0, 0.62)], [(0, 1, 2, 3)], m["inkw"], self.arm, False)
        return e

    def set(self, t=0.0, on=True):
        for o, z in self.rest:
            o.location.z = z if on else -500
        if not on:
            return
        self.W.default_value = 0.35 * t
        for e, x, z, k, kind in self.ppl:
            sp = (0.42, 0.30, 0.0)[kind] * (-1) ** k
            q = ((sp * t + 0.37 * k * 3) % 3.0) - 1.5 if sp else 0.0
            e.location = (x + 0.9 * q if sp else x, 0.30, z + 0.012 * abs(S(5 * t + k)))
            e.scale = (1 if sp >= 0 else -1, 1, 1)
        self.arm.rotation_euler = (0, 0.55 + 0.38 * S(5.0 * t), 0)


# ---------------------------------------------------------------- her
class QueenHead(KH.NakHead):
    """Only ever seen from behind: black hair, a crown of golden leaves."""

    def _hair(self, r, m, grey):
        self.bun = V3(self.on((0, 0.80, 0.60), 0.012))
        self.hair = []
        az = np.linspace(0.62, 2 * PI - 0.62, 120)              # open at the face
        rows = []
        for j in range(24):
            u = j / 23
            rows.append([tuple(self.on((S(a) * C(e), -C(a) * C(e), S(e)), 0.007 + 0.008 * S(PI * min(1, u * 0.8 + 0.1)) + 0.0010 * S(60 * a))) for a in az for e in (-0.52 + (PI / 2 - 0.04 + 0.52) * u,)])
        D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False)
        cr = type(self).GOLD
        ring = lambda e, k: [tuple(self.on((S(a) * C(e), -C(a) * C(e), S(e)), k)) for a in np.linspace(0, 2 * PI, 97)[:-1]]    # noqa: E731
        D.loft(self.name + "_cr", [ring(0.62, 0.012), ring(0.62, 0.020), ring(0.80, 0.022), ring(0.80, 0.013)], cr, self.head, cap=False)
        for k in range(15):                                     # leaves, the highest in front
            a = 2 * PI * k / 15
            h = 0.046 + 0.030 * C(a) ** 2 * (1 if C(a) > 0 else 0.35)
            p, n = V3(self.on((S(a) * C(0.72), -C(a) * C(0.72), S(0.72)), 0.020)), V3((S(a), -C(a), 0))
            t = V3((C(a), S(a), 0))
            up = (V3((0, 0, 1)) + n * 0.22).normalized()
            ro = []
            for i in range(12):
                u = i / 11
                w = 0.0165 * S(PI * min(1, 0.16 + 0.84 * u)) ** 0.75
                ro.append([tuple(p + up * h * u + t * w * q + n * (0.004 * (1 - q * q) + 0.006 * u * u)) for q in np.linspace(-1, 1, 7)])
            D.loft(self.name + "_lf", ro, cr, self.head, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0022


class Queen(KH.Nak):
    """Green silk, gold, hair to the backs of her knees. She is always seen from behind. pose() as in khlong, then flow(M, t, k)."""
    FACE, HEAD = staticmethod(KH.nakface), QueenHead

    def __init__(self, m, name="qn"):
        QueenHead.GOLD = m["gld"]
        q = dict(m, nskin=m["qskin"], blouse=m["silk"], sash=m["gld"], skirt=m["silkw"], nhair=m["slk"], gold=m["gld"])
        super().__init__(q, name)
        # hair: every strand leaves the head somewhere, goes down over the back, and ends near the floor
        rng = np.random.default_rng(5)
        n, k = 5200, 30
        a = rng.uniform(0.85, 2 * PI - 0.85, n)                 # 0 is her face
        e = rng.uniform(-0.35, 1.25, n)
        d = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], 1)
        P = np.zeros((n, k, 3))
        hc = np.array(KH.HC)
        u = np.linspace(0, 1, k)
        end = 0.50 + 0.16 * rng.random(n) + 0.10 * np.abs(np.sin(a))
        for i in range(n):
            p0 = np.array(self.h.on(tuple(d[i]), 0.010)) + hc
            b = a[i] - PI                                       # -: to one side of the back, +: to the other
            back = np.array((-S(b) * 0.150 * (1 + 0.10 * rng.normal()), 0.118 + 0.030 * C(b) + 0.030 * rng.random(), 1.27))
            mid = np.array((back[0] * 1.02, back[1] + 0.012, 0.98))
            low = np.array((back[0] * (1.12 + 0.25 * rng.random()), back[1] + 0.055 + 0.035 * rng.random(), end[i]))
            side = p0 + (np.array((d[i][0], max(d[i][1], 0.15), 0)) * 0.026 + np.array((0, 0, -0.07)))
            K_ = np.array([p0, side, back, mid, low])
            s = np.array((0, 0.10, 0.36, 0.62, 1.0))
            for c in range(3):
                P[i, :, c] = np.interp(u, s, K_[:, c])
            for _ in range(7):
                P[i, 1:-1] = (P[i, :-2] + 2 * P[i, 1:-1] + P[i, 2:]) / 4
        ph = rng.uniform(0, 6.28, n)
        lock = np.round(a * 11) * 1.7                           # it is wet: it hangs in locks
        P[:, :, 0] += (0.010 * np.sin(5 * u[None] + lock[:, None]) + 0.004 * np.sin(13 * u[None] + ph[:, None])) * u[None] ** 1.2
        P[:, :, 1] += 0.008 * np.cos(6 * u[None] + lock[:, None]) * u[None]
        self.P0, self.ph, self.lock, self.uu, self.aa = P, ph, lock, u, a
        w = 0.0024 * (1 - 0.6 * u ** 2)
        self.hr = E.ribbons(name + "_long", P, w, m["slk"], None)
        t = np.gradient(P, axis=1)
        sd = np.cross(t, np.random.default_rng(3).normal(size=(n, 1, 3)))
        self.sd = sd / (np.linalg.norm(sd, axis=2)[..., None] + 1e-9) * w[None, :, None]
        self.hr.matrix_world = FAR

    def _jasmine(self, m):
        pass

    def _skirts(self, m):
        super()._skirts(m)
        bpy.data.objects.remove(self.stand)
        rows = []
        for z in np.linspace(0.004, 0.990, 60):
            u = (z - 0.004) / 0.986
            w, d = np.interp(u, (0, 0.12, 0.40, 0.70, 0.88, 1.0), (0.330, 0.268, 0.215, 0.192, 0.166, 0.150)), np.interp(u, (0, 0.12, 0.40, 0.70, 0.88, 1.0), (0.330, 0.245, 0.185, 0.160, 0.138, 0.126))
            row = []
            for i in range(200):
                a = 2 * PI * i / 200
                f = 0.024 * (1 - u) ** 0.9 * (S(a * 12 + 1.6 * noise.noise((C(a) * 1.4, S(a) * 1.4, u * 1.2))) + 0.4 * S(a * 27 + 3 * u))
                row.append((C(a) * (w + f), S(a) * (d + f) + 0.004 + 0.16 * max(0, S(a)) * (1 - u) ** 5, z))
            rows.append(row)
        self.stand = D.loft(self.name + "_wide", rows, m["skirt"], self.root, cap=False)
        self.stand.modifiers.new("t", "SOLIDIFY").thickness = 0.004

    def hide(self):
        super().hide()
        if hasattr(self, "hr"):
            self.hr.matrix_world = FAR

    def flow(self, M, t, k=0.0):
        """k = 0: her hair hangs. k = 1: it stands in the air as if there were water round her."""
        u, P = self.uu[None], self.P0.copy()
        b = self.aa - PI
        P[:, :, 0] += 0.004 * np.sin(1.1 * t + self.lock[:, None]) * u ** 1.5
        if k > 0:
            q = k * u ** 1.5
            wv = np.sin(1.5 * t + 4.5 * u + self.lock[:, None])
            P[:, :, 0] += q * (-np.sin(b)[:, None] * (0.17 + 0.09 * np.sin(self.lock)[:, None]) + 0.075 * wv)
            P[:, :, 1] += q * (0.17 + 0.09 * np.sin(1.3 * self.lock + 0.9 * t)[:, None] + 0.03 * np.cos(1.2 * t + self.ph)[:, None])
            P[:, :, 2] += q * (0.24 + 0.19 * np.sin(1.7 * self.lock)[:, None] + 0.04 * np.cos(1.3 * t + 5 * u + self.ph[:, None]))
        v = np.concatenate([P - self.sd, P + self.sd], 1)
        self.hr.matrix_world = M
        self.hr.data.vertices.foreach_set("co", v.reshape(-1, 3).astype(np.float32).ravel()), self.hr.data.update()

    def objs(self):
        return super().objs() + [self.hr]


# ---------------------------------------------------------------- the new manager
def nametag(m, name, par=None):
    e = H.empty(name, par)
    bx(name + "0", (0, 0, 0), (0.078, 0.005, 0.026), m["gld"], e, 0.003), bx(name + "1", (0, -0.0030, 0), (0.071, 0.002, 0.020), m["ink"], e, 0.001)
    K.text(name + "2", "MANAGER", 0.0128, m["enam"], (0, -0.0044, -0.001), (PI / 2, 0, 0), e, 0.0004)
    return e


class Boss:
    """Slick hair, thin moustache, a tan suit, later a green one. The tie is loose: tie(t, k), k = 1 it floats."""
    BODY = ((0.70, 0.158, 0.006), (0.80, 0.146, 0.004), (0.92, 0.138, 0.0), (1.02, 0.134, -0.002), (1.12, 0.134, -0.002), (1.20, 0.128, 0.0), (1.255, 0.112, 0.004), (1.292, 0.090, 0.006), (1.318, 0.072, 0.006), (1.334, 0.060, 0.004))

    def front(self, x, z, off=0.0):
        """Where the cloth of his chest is."""
        zz, d, o = zip(*self.BODY)
        w = np.interp(z, (0.8, 1.20, 1.255, 1.292, 1.334), (0.195, 0.210, 0.195, 0.150, 0.070))
        return (x, float(-np.interp(z, zz, d) * (1 - 0.42 * abs(x / w) ** 2.6) + np.interp(z, zz, o)) - off, z)

    def __init__(self, m):
        self.m = m
        base = dict(m, skinm=m["bskin"], shirtw=m["linen"], brass=m["gld"], nail=m["menail"])
        g = self.g = BL.Gent(base, "bs", 1.08, "tan_", "tanp", "slk", 0.0, 12, skirt=False)
        BL.groomed(g, m, "slk")
        for o in list(fam(g.root)) + [q for lg in g.leg for e in lg for q in fam(e)]:
            if o.name.startswith(("l_pocket", "l_button", "l_boot", "l_shin", "l_collar")):
                bpy.data.objects.remove(o)
        coat, r = m["tan_"], g.root
        TI._loft("bs_skirt", TI.fine([(0.690, 0.199, 0.156, 0.006), (0.76, 0.194, 0.150, 0.005), (0.84, 0.188, 0.144, 0.003), (0.92, 0.1835, 0.1395, 0.000)]), coat, r, 90, 0.86, 0.020, 4)
        for s, (th, sh, ft) in zip((-1, 1), g.leg):             # long trousers over his shoes
            TI._loft("bs_shin", TI.fine([(0.045, 0.040, 0.046, 0), (0.030, 0.058, 0.066, 0), (0.0, 0.066, 0.074, 0), (-0.12, 0.066, 0.074, 0.002), (-0.30, 0.062, 0.070, 0.0), (-0.385, 0.062, 0.072, -0.004), (-0.387, 0.050, 0.060, -0.004)]), m["tanp"], sh, 40, 1.0, 0.020, 7 + s)
        P = lambda x, z, o: self.front(x, z, o)                 # noqa: E731
        V0, V1 = 1.045, 1.318                                   # the opening of the jacket
        half = lambda z: 0.052 * ((z - V0) / (V1 - V0)) ** 0.8 if z > V0 else 0.0    # noqa: E731
        D.loft("bs_shirt", [[P(half(z) * 1.15 * u, z, 0.0030) for u in np.linspace(-1, 1, 15)] for z in np.linspace(V0, V1, 24)], m["linen"], r, cap=False, closed=False)
        for s in (-1, 1):
            rows = []
            for z in np.linspace(V0 - 0.012, V1 - 0.004, 40):
                q = (z - V0) / (V1 - V0)
                wd = 0.006 + 0.052 * smooth(min(1, q / 0.62)) if q < 0.70 else (0.032 if q < 0.76 else 0.046 - 0.05 * (q - 0.76))
                x0 = max(half(z), 0.0) - 0.004
                rows.append([P(s * (x0 + wd * u), z, 0.0065 + 0.0045 * S(PI * min(1, u * 0.9 + 0.1))) for u in np.linspace(0, 1, 9)])
            D.loft("bs_lapel", rows, coat, r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0035
        D.loft("bs_neck", [[(C(a) * w, 0.004 + S(a) * w * 0.97, z) for a in [2 * PI * i / 48 for i in range(48)]] for z, w in ((1.290, 0.074), (1.312, 0.0775), (1.330, 0.0700), (1.350, 0.0660), (1.352, 0.0600), (1.330, 0.0600))], m["linen"], r, cap=False)
        for s in (-1, 1):                                       # the shirt collar folds over the band and lies on the lapels
            rows = []
            for v in np.linspace(0, 1, 10):
                row = []
                for u in np.linspace(0, 1, 40):
                    a = 0.10 + 0.62 * v * math.exp(-9 * u) * 0.35 + (PI - 0.10) * u
                    w = 0.0685 + 0.0165 * v ** 1.3 * (1 + 0.5 * math.exp(-5 * u))
                    z = 1.352 + 0.006 * S(PI * min(1, v * 3)) - v * (0.034 + 0.044 * math.exp(-((u - 0.05) / 0.17) ** 2))
                    x, y = s * S(a) * w, 0.004 - C(a) * w * 0.97
                    if u < 0.5:
                        y = min(y, P(x, z, 0.0105)[1])
                    row.append((x, y, z))
                rows.append(row)
            D.loft("bs_collar", rows, m["linen"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0025
        for z in (1.018, 0.935):
            x, y, _ = P(0.010, z, 0.002)
            lathe("bs_but", [(0.0001, 0.006), (0.009, 0.005), (0.0105, 0.0), (0.0001, 0.0)], m["gld"], r, (0, 0, 0), 20).matrix_local = tr((x, y, z)) @ rot(PI / 2, 4, "X")
        D.loft("bs_edge", [[P(0.022 * q * (1 - 1.6 * max(0, 0.86 - z)), z, 0.0045) for q in (0, 0.5, 1)] for z in np.linspace(0.70, V0, 20)], coat, r, cap=False, closed=False)
        self.slots = [(o, i) for o in g.parts() if o.type in ("MESH", "CURVE") for i, q in enumerate(o.data.materials) if q == m["tan_"]]
        e = self.tag = nametag(m, "bs_tag", g.root)
        e.matrix_local = tr(V3(P(0.098, 1.150, 0.010))) @ rot(0.26, 4, "Z")
        self.nu, self.nv = 9, 40
        self.t = E.solid("bs_tie", np.zeros((9 * 40, 3)), [(j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i) for j in range(39) for i in range(8)], m["tie_"], g.root)
        self.t.modifiers.new("t", "SOLIDIFY").thickness = 0.003
        self.kn = D.loft("bs_knot", [[(C(a) * w, y + S(a) * 0.009, z) for a in [2 * PI * i / 24 for i in range(24)]] for z, w, y in ((1.281, 0.008, -0.094), (1.286, 0.0125, -0.092), (1.306, 0.0170, -0.082), (1.312, 0.0130, -0.078))], m["tie_"], g.root)
        self.wear(False), self.tie(0)

    def wear(self, green):
        for o, i in self.slots:
            o.data.materials[i] = self.m["jade" if green else "tan_"]
        show(fam(self.tag), green)

    def tie(self, t, k=0.0):
        u, v = np.meshgrid(np.linspace(-1, 1, self.nu), np.linspace(0, 1, self.nv))
        wd = np.interp(v, (0, 0.80, 0.94, 1.0), (0.0075, 0.025, 0.021, 0.001))
        L = 0.37
        z0 = 1.286 - L * v
        y0 = np.array([self.front(0, z, 0.011)[1] for z in z0[:, 0]])[:, None] + 0 * u
        a = 0.62 + 0.45 * np.sin(1.6 * t) * v + 0.55 * np.sin(3.6 * v - 2.0 * t)      # under water it rises and curls
        z1, y1 = 1.286 + np.cumsum(np.sin(a), 0) * L / self.nv, -0.094 - np.cumsum(np.cos(a), 0) * L / self.nv
        x1 = 0.05 * np.sin(2.4 * v + 1.3 * t) * v
        P = np.stack([u * wd + k * x1, y0 + (y1 - y0) * k - 0.003 * (1 - u * u), z0 + (z1 - z0) * k], -1)
        self.t.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel()), self.t.data.update()

    def hide(self):
        self.g.hide()

    def lying(self, x=BX0 + 0.33, y=(BY0 + BY1) / 2 - 0.36, z=BT + 0.180):
        """On his back on her bed, shoes and all, the head on the pillow at -X; x: where the middle of the head is."""
        return tr((x + 1.565, y, z)) @ Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_4x4()


def myhand(name, m, s, sleeve="maid"):
    """The hand of the one who makes the beds: a cotton sleeve with a narrow cuff."""
    h = B.Hand(name, m["meskin"], m["menail"], s=s, arm=0.34, size=1.04)
    for nm, z0, L, r0, r1, key, n in (("_cuff", -0.052, 0.046, 0.0375, 0.0405, "linen", 10), ("_sleeve", -0.092, 0.90, 0.0390, 0.0545, sleeve, 80)):
        rows = []
        for j in range(n):
            u = j / (n - 1)
            r = r0 + (r1 - r0) * u ** 0.8
            f = 0.0 if nm == "_cuff" else 1.0
            rows.append([(C(a) * r * (1 + f * (0.035 * noise.noise((C(a) * 1.6, S(a) * 1.6, u * 13)) + 0.020 * S(u * 46 + 2.2 * C(a)) * math.exp(-3 * u))), S(a) * r * 0.90 * (1 + f * 0.035 * noise.noise((C(a) * 1.6, S(a) * 1.6, u * 13 + 5))), z0 - L * u) for a in [2 * PI * i / 44 for i in range(44)]])
        D.loft(name + nm, rows, m[key], h.root, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
    return h


# ---------------------------------------------------------------- under water
class Deep:
    """The room full of sea: sheets of green dusk before the camera, bubbles, small fish."""

    def __init__(self, m):
        self.v = [V.grid("dp_v", 2, 2, lambda u, v: (-3 + 6 * u, -5 + 10 * v, 0 * u), mt) for mt in [veil("q_veil", (0.011, 0.085, 0.070), 0.0445)] for _ in range(24)]      # many thin ones: no hard line where one cuts through the bed
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0)
        me = bpy.data.meshes.new("dp_b")
        bm.to_mesh(me), me.materials.append(m["bub"]), me.shade_smooth()
        self.b, r = [], random.Random(8)
        for k in range(70):
            o = bpy.data.objects.new("dp_b", me)
            bpy.context.scene.collection.objects.link(o)
            o.visible_shadow = False
            self.b.append((o, r.uniform(-1.2, 1.4), r.uniform(1.9, 4.6), r.uniform(0, 2.6), 0.004 + 0.014 * r.random() ** 3, r.uniform(0, 6)))
        self.f = []
        for k in range(9):
            e = H.empty("dp_f")
            L = 0.10 + 0.05 * r.random()
            D.loft("dp_fb", [[(C(a) * w * 0.35 * L, y * L, S(a) * w * L) for a in [2 * PI * i / 16 for i in range(16)]] for y, w in ((-0.5, 0.02), (-0.42, 0.12), (-0.2, 0.22), (0.05, 0.20), (0.3, 0.08), (0.40, 0.05))], m["gld" if k % 3 else "silkw"], e)
            E.solid("dp_ft", [(0, 0.38 * L, 0), (0, 0.62 * L, 0.17 * L), (0, 0.55 * L, 0), (0, 0.62 * L, -0.17 * L)], [(0, 1, 2, 3)], m["gld" if k % 3 else "silkw"], e, False)
            p, sp, y, z = r.uniform(0, 6), r.uniform(0.35, 0.7), r.uniform(2.2, 3.4), r.uniform(0.8, 1.9)
            self.f.append((e, p, sp, 2.36 if y < 2.95 else 3.48, min(z, 1.30) if y < 2.95 else z))      # they swim round him, not through him
        self.set()

    def set(self, t=0.0, cam=None, on=True):
        for k, o in enumerate(self.v):
            o.matrix_world = cam @ tr((0, 0, -(0.35 + 0.135 * k))) if cam is not None and on else FAR
        for o, x, y, z, r, p in self.b:
            h = (z + 0.55 * t) % 2.6
            o.matrix_world = tr((x + 0.05 * S(3 * t + p), y + 0.04 * C(2.6 * t + p), 0.05 + h)) @ Matrix.Diagonal((r, r, r * 0.86, 1)) if cam is not None and on else FAR
        for e, p, sp, y, z in self.f:
            x = ((sp * t + p) % 3.4) - 1.6
            e.matrix_world = tr((x, y + 0.10 * S(1.3 * t + p), z + 0.08 * S(1.7 * t + p))) @ rot(PI / 2 + 0.25 * S(9 * t + p), 4, "Z") if cam is not None and on else FAR


def ribbonway(t):
    """The way her dress takes through the flooded room, past the doors of the terrace."""
    u = np.linspace(0, 1, 240)
    P = np.stack([2.3 - 4.6 * u, 4.62 - 0.55 * np.sin(PI * u), 1.35 + 0.34 * np.sin(5.0 * u + 0.6 * t) + 0.2 * u], 1)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    g = np.gradient(P, axis=0)
    g /= np.linalg.norm(g, axis=1)[:, None]
    a = 0.5 * np.sin(6 * u - 1.2 * t)
    sd = np.stack([0 * u, np.sin(a), np.cos(a)], 1)
    return d, P, sd, np.cross(g, sd)


def caustic(sc, name="q_caus"):
    """Light that has come through moving water. Returns (lamp, W)."""
    o = BZ.lamp(name, "SPOT", (0.45, 1.0, 0.80), 0.0, 0.03)
    li = o.data
    li.spot_size, li.spot_blend, li.use_nodes = 1.7, 0.5, True
    nt = li.node_tree
    em = next(q for q in nt.nodes if q.type == "EMISSION")
    tc, no, vo, mp, ad = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeTexVoronoi", "ShaderNodeMapRange", "ShaderNodeVectorMath"))
    vo.voronoi_dimensions, vo.feature = "4D", "SMOOTH_F1"
    vo.inputs["Scale"].default_value, vo.inputs["Smoothness"].default_value, no.inputs["Scale"].default_value = 7.0, 0.35, 5.0
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = (0.22, 0.22, 0.22)
    nt.links.new(tc.outputs["Normal"], no.inputs["Vector"]), nt.links.new(no.outputs["Color"], ad.inputs[0]), nt.links.new(tc.outputs["Normal"], ad.inputs[2]), nt.links.new(ad.outputs[0], vo.inputs["Vector"])
    mp.inputs["From Min"].default_value, mp.inputs["From Max"].default_value, mp.inputs["To Min"].default_value, mp.inputs["To Max"].default_value = 0.30, 0.62, 0.12, 5.0
    nt.links.new(vo.outputs["Distance"], mp.inputs["Value"]), nt.links.new(mp.outputs[0], em.inputs["Strength"])
    return o, vo.inputs["W"]

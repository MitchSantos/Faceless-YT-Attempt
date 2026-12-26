"""varde.py: the world of EP61, The Early One (Norway). A small wooden house in deep snow at night: a couch, a television, a front door with
a frosted pane, a clock above it; outside a porch, a road, spruces, and the plow Dad drives. Blue belongs to the snow and the television,
orange to the plow alone.
"""
import math
import random
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import belle as BL
import bengal as B
import birch as BI
import breizh as BZ
import canot as CN
import car as K
import detail as D
import eier as X
import eire as E
import hag as H
import khlong as KH
import nightcar as N
import ruban as RU
import soot as SO
import station as Q
import timber as TI
import village as V

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, -500, -90))
bx, lathe, ease, fam, show = SO.bx, SO.lathe, KH.ease, KH.fam, KH.show
FONT = str(Path(__file__).resolve().parents[2] / "assets/fonts/Inter-Black.otf")

XF, XO = -3.60, -3.80                                           # the front wall: its inner and its outer face
X1, Y0, Y1, TOP = 2.60, -2.90, 2.30, 2.42                       # the other walls, the ceiling
DY, DW, DH = -0.92, 0.94, 2.06                                  # the door: middle, width, height
PY0, PY1, PZ0, PZ1 = 0.17, 0.77, 1.10, 1.86                     # its pane, measured from the hinge and from the floor
WY0, WY1, WZ0, WZ1 = 0.62, 1.72, 0.98, 1.98                     # the window
SEAT = 0.46                                                     # the top of the couch
YARD, RX = -0.52, -16.5                                         # the snow outside; the middle of the road
TV = V3((-0.05, -2.62, 0.98))


# ---------------------------------------------------------------- materials
def paneled(name, col, k=0.05):
    """Painted boards: a little uneven, half matt."""
    return Q.gloss(D.mat(name, col, 0.55, tuple(q * 0.88 for q in col), 9, 0.10), 0.52, 0.25)


def icepane(name="v_pane"):
    """A frosted pane that lets the light of the snow through. Returns material, strength socket, colour socket."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    N_ = nt.nodes.new
    tc, n1, n2, rp, mx = N_("ShaderNodeTexCoord"), N_("ShaderNodeTexNoise"), N_("ShaderNodeTexVoronoi"), N_("ShaderNodeValToRGB"), N_("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value = 7.0, 8.0, 0.68
    n2.feature = "SMOOTH_F1"
    n2.inputs["Scale"].default_value = 26.0
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.30, 0.72
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.42, 0.50, 0.60, 1), (1.0, 1.0, 1.0, 1)
    ln = nt.links.new
    ln(tc.outputs["Object"], n1.inputs["Vector"]), ln(tc.outputs["Object"], n2.inputs["Vector"]), ln(n1.outputs["Fac"], rp.inputs[0])
    mx.inputs[0].default_value = 1.0
    ln(rp.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0.24, 0.46, 0.80, 1)
    ln(mx.outputs[2], p.inputs["Emission Color"])
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (0.10, 0.13, 0.17, 1), 0.35
    p.inputs["Emission Strength"].default_value = 0.42
    return m, p.inputs["Emission Strength"], mx.inputs[7]


def reflex(name, base, bands, axis="Z", away=False):
    """Dark work cloth with sewn-on reflecting tape. bands: (from, to) along the object's axis. Returns material, strength of the tape."""
    m = D.mat(name, base, 0.85, tuple(q * 0.72 for q in base), 210, 0.18)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N_, ln = nt.nodes.new, nt.links.new
    tc, sp = N_("ShaderNodeTexCoord"), N_("ShaderNodeSeparateXYZ")
    ln(tc.outputs["Object"], sp.inputs[0])
    z = sp.outputs[axis]
    if away:
        q = N_("ShaderNodeMath")
        q.operation = "ABSOLUTE"
        ln(z, q.inputs[0])
        z = q.outputs[0]
    tot = None
    for a, b in bands:
        q = N_("ShaderNodeMath")
        q.operation = "COMPARE"
        q.inputs[1].default_value, q.inputs[2].default_value = (a + b) / 2, abs(b - a) / 2
        ln(z, q.inputs[0])
        if tot is None:
            tot = q.outputs[0]
        else:
            s = N_("ShaderNodeMath")
            s.operation = "MAXIMUM"
            ln(tot, s.inputs[0]), ln(q.outputs[0], s.inputs[1])
            tot = s.outputs[0]
    mx = N_("ShaderNodeMix")
    mx.data_type = "RGBA"
    old = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].links else None
    if old:
        ln(old, mx.inputs[6])
    else:
        mx.inputs[6].default_value = (*base, 1)
    mx.inputs[7].default_value = (0.150, 0.162, 0.175, 1)
    ln(tot, mx.inputs[0]), ln(mx.outputs[2], p.inputs["Base Color"])
    k = N_("ShaderNodeMath")
    k.operation = "MULTIPLY"
    ln(tot, k.inputs[0])
    k.inputs[1].default_value = 0.0
    p.inputs["Emission Color"].default_value = (0.86, 0.94, 1.0, 1)
    ln(k.outputs[0], p.inputs["Emission Strength"])
    return m, k.inputs[1], p.inputs["Emission Color"]


def stripes(name, cols, period, axis="X", bump=0.5, wob=0.004, on="Object"):
    """Woven stripes of several colours: the rag rug, the pyjamas."""
    m = D.mat(name, cols[0], 0.95, tuple(q * 0.8 for q in cols[0]), 160, bump)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N_, ln = nt.nodes.new, nt.links.new
    tc, sp, no, a1, a2, fr, rp = (N_("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "TexNoise", "Math", "Math", "Math", "ValToRGB"))
    ln(tc.outputs[on], sp.inputs[0]), ln(tc.outputs[on], no.inputs["Vector"])
    no.inputs["Scale"].default_value = 14.0
    a1.operation, a2.operation, fr.operation = "MULTIPLY_ADD", "DIVIDE", "FRACT"
    ln(no.outputs["Fac"], a1.inputs[0])
    a1.inputs[1].default_value = wob
    ln(sp.outputs[axis], a1.inputs[2]), ln(a1.outputs[0], a2.inputs[0])
    a2.inputs[1].default_value = period
    ln(a2.outputs[0], fr.inputs[0]), ln(fr.outputs[0], rp.inputs[0])
    rp.color_ramp.interpolation = "CONSTANT"
    e = rp.color_ramp.elements
    n = len(cols)
    e[0].position, e[0].color = 0.0, (*cols[0], 1)
    e[1].position, e[1].color = 1 / n, (*cols[1], 1)
    for i in range(2, n):
        q = e.new(i / n)
        q.color = (*cols[i], 1)
    ln(rp.outputs[0], p.inputs["Base Color"])
    return m


def starcloth(name, size=0.22):
    """Knitted stars, dark blue on white, the way mittens have been knitted for a hundred and fifty years (assets/horror/varde_knit.jpg)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    N_, ln = nt.nodes.new, nt.links.new
    tc, mp, im, bu = N_("ShaderNodeTexCoord"), N_("ShaderNodeMapping"), N_("ShaderNodeTexImage"), N_("ShaderNodeBump")
    im.image = bpy.data.images.load(str(Path(FONT).parents[1] / "horror/varde_knit.jpg"), check_existing=True)
    mp.inputs["Scale"].default_value = (1 / size,) * 3
    ln(tc.outputs["UV"], mp.inputs[0]), ln(mp.outputs[0], im.inputs[0]), ln(im.outputs[0], p.inputs["Base Color"]), ln(im.outputs[0], bu.inputs["Height"])
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.35, 0.004
    ln(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.95
    return m


def printed(name, file, glow=None):
    """A picture on a surface with uv. glow: it shines (a screen); returns material, strength, the x offset."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tc, mp, im = (nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexImage"))
    im.image = bpy.data.images.load(str(Path(FONT).parents[1] / "horror" / file), check_existing=True)
    nt.links.new(tc.outputs["UV"], mp.inputs[0]), nt.links.new(mp.outputs[0], im.inputs[0])
    p.inputs["Roughness"].default_value = 0.8 if glow is None else 0.3
    if glow is None:
        nt.links.new(im.outputs[0], p.inputs["Base Color"])
        return m, None, None
    p.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1)
    nt.links.new(im.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = glow
    return m, p.inputs["Emission Strength"], mp.inputs["Location"]


def leaflet(name, P, UV, m, par):
    """One quad with a picture: four corners, four uv."""
    o = E.solid(name, P, [(0, 1, 2, 3)], m, par, False)
    L = o.data.uv_layers.new(name="uv")
    for i in range(4):
        L.data[i].uv = UV[i]
    return o


def mats():
    m = dict(KH.mats())
    m.update(CN.mats())
    n = D.mat
    pane, m["paneE"], m["paneC"] = icepane()
    blue, m["digE"] = V.emit("v_dig", (0.36, 0.70, 1.0), 2.2)
    scr, m["tvE"], m["tvX"] = printed("v_tv", "varde_tv.jpg", 1.6)
    note, _, _ = printed("v_note", "varde_note.jpg")
    coat, r1, c1 = reflex("v_coat", (0.030, 0.042, 0.064), ((0.930, 0.972), (1.090, 1.132)))
    arm, r2, c2 = reflex("v_coata", (0.030, 0.042, 0.064), ((0.125, 0.168),), away=True)
    m.update(
        coat_=coat, coata=arm, pane=pane, dig=blue, tvs=scr, note=note, skind=n("v_dad", (0.520, 0.300, 0.212), 0.5, (0.455, 0.238, 0.166), 26, 0.06),
        wallp=paneled("v_wall", (0.235, 0.300, 0.350)), ceil=paneled("v_ceil", (0.520, 0.550, 0.570)), trim=paneled("v_trim", (0.560, 0.590, 0.610)), doorp=paneled("v_door", (0.070, 0.135, 0.200)),
        dark_=n("v_core", (0.020, 0.022, 0.026), 0.95), floor_=Q.gloss(n("v_floor", (0.330, 0.255, 0.185), 0.5, (0.235, 0.175, 0.122), 7, 0.10), 0.42, 0.35),
        couch=n("v_couch", (0.120, 0.155, 0.195), 1.0, (0.085, 0.112, 0.145), 260, 0.35), couchd=n("v_couchd", (0.085, 0.112, 0.145), 1.0, (0.062, 0.082, 0.108), 260, 0.35),
        rug=stripes("v_rug", ((0.36, 0.42, 0.48), (0.055, 0.085, 0.150), (0.44, 0.47, 0.50), (0.110, 0.190, 0.280), (0.040, 0.050, 0.070), (0.36, 0.42, 0.48), (0.150, 0.170, 0.190)), 0.30, "X", 0.9, 0.02),
        pyj=stripes("v_pyj", ((0.50, 0.55, 0.60), (0.50, 0.55, 0.60), (0.070, 0.130, 0.260)), 0.030, "X", 0.10), pyja=stripes("v_pyja", ((0.50, 0.55, 0.60), (0.50, 0.55, 0.60), (0.070, 0.130, 0.260)), 1 / 11, "X", 0.10, 0.012, "UV"), knit=starcloth("v_knit"), sock=n("v_sock", (0.440, 0.450, 0.450), 1.0, (0.330, 0.340, 0.345), 330, 0.5),
        mat_=n("v_mat", (0.060, 0.055, 0.050), 1.0, (0.030, 0.028, 0.026), 420, 0.9), stove=Q.gloss(n("v_stove", (0.022, 0.023, 0.026), 0.5, (0.034, 0.034, 0.036), 40, 0.25), 0.42, 0.4), steel=BI._metal(n("v_steel", (0.55, 0.56, 0.58), 0.30, (0.45, 0.46, 0.48), 60, 0.05), 1.0),
        house_=paneled("v_house", (0.110, 0.150, 0.190)), sno=n("v_sno", (0.80, 0.85, 0.93), 0.80, (0.70, 0.77, 0.88), 60, 0.25), snoy=n("v_snoy", (0.62, 0.70, 0.84), 0.85, (0.52, 0.61, 0.78), 2.4, 0.30),
        sweat=n("v_sweat", (0.330, 0.370, 0.410), 1.0, (0.240, 0.275, 0.310), 330, 0.5), jeans=n("v_jeans", (0.045, 0.075, 0.130), 0.95, (0.032, 0.056, 0.100), 260, 0.2), hairm=n("v_hairm", (0.230, 0.150, 0.085), 0.55, (0.160, 0.100, 0.055), 90), halsw=n("v_hals", (0.120, 0.140, 0.165), 1.0, (0.080, 0.096, 0.116), 330, 0.6), beanie=n("v_beanie", (0.040, 0.070, 0.110), 1.0, (0.026, 0.046, 0.076), 330, 0.6), work=n("v_work", (0.046, 0.050, 0.058), 0.9, (0.034, 0.038, 0.044), 210, 0.18), bootr=Q.gloss(n("v_boot", (0.030, 0.027, 0.025), 0.5, (0.022, 0.020, 0.018), 60, 0.12), 0.45, 0.35),
        hairb=n("v_hairb", (0.150, 0.082, 0.042), 0.6, (0.095, 0.052, 0.027), 90), parka=n("v_parka", (0.060, 0.170, 0.330), 0.8, (0.045, 0.130, 0.260), 60, 0.2), mount=n("v_mount", (0.050, 0.078, 0.125), 1.0), fjord=Q.gloss(n("v_fjord", (0.006, 0.012, 0.022), 0.3), 0.20, 0.5),
        icek=Q.gloss(n("v_icek", (0.42, 0.56, 0.70), 0.12), 0.08, 0.6), planter=n("v_pot", (0.42, 0.46, 0.50), 0.6), leafd=n("v_leafd", (0.030, 0.075, 0.050), 0.8), boyskin=n("v_boy", (0.560, 0.370, 0.285), 0.5, (0.500, 0.310, 0.230), 26, 0.06), blackb=Q.gloss(n("v_black", (0.010, 0.011, 0.013), 0.4), 0.35, 0.5),
    )
    m["tape"], m["tapeC"] = (r1, r2), (c1, c2)
    return m


# ---------------------------------------------------------------- boards
def cuts(a0, a1, z0, z1, holes, w):
    """Boards of width w from a0 to a1, cut round the holes (a0, a1, z0, z1): pieces (a, a', z, z')."""
    A = sorted({a0, a1, *[a0 + w * i for i in range(1, int((a1 - a0) / w) + 1) if a0 + w * i < a1 - 0.02], *[h[0] for h in holes], *[h[1] for h in holes]})
    out = []
    for a, b in zip(A, A[1:]):
        if b - a < 1e-4:
            continue
        zz = [(z0, z1)]
        for h in holes:
            if a >= h[0] - 1e-6 and b <= h[1] + 1e-6:
                zz = [q for p, q_ in zz for q in ((p, min(q_, h[2])), (max(p, h[3]), q_)) if q[1] - q[0] > 1e-3]
        out += [(a, b, p, q) for p, q in zz]
    return out


def planks(name, at, axis, P, m, par, thick, gap=0.004):
    """axis "y": pieces run along Y in the plane x = at; "x": along X in the plane y = at."""
    L = []
    for a, b, p, q in P:
        c, s = ((at, (a + b) / 2, (p + q) / 2), (thick, b - a - gap, q - p)) if axis == "y" else (((a + b) / 2, at, (p + q) / 2), (b - a - gap, thick, q - p))
        L.append((tr(c), s))
    return BZ.boxes(name, L, m, par)


class Pute:
    """A seat cushion that gives way. dent(k, x, y): k metres deep."""

    def __init__(self, name, c, size, m, par, seed=1):
        nr, na = 34, 96
        a = np.linspace(0, 2 * PI, na, endpoint=False)
        ex = 0.30
        R = (np.abs(np.cos(a)) ** (2 / ex) + np.abs(np.sin(a)) ** (2 / ex)) ** (-ex / 2)
        u = np.linspace(0, 1, nr)
        rr = np.where(u < 0.62, u / 0.62 * 0.90, 0.90 + 0.10 * np.sin(np.clip((u - 0.62) / 0.20, 0, 1) * PI / 2))
        zz = np.where(u < 0.62, 1.0, np.where(u < 0.82, 1 - 0.30 * (1 - np.cos(np.clip((u - 0.62) / 0.20, 0, 1) * PI / 2)), 0.70 - 0.70 * (u - 0.82) / 0.18))
        X_, Y_ = (rr[:, None] * (R * np.cos(a))[None]).ravel(), (rr[:, None] * (R * np.sin(a))[None]).ravel()
        Z_ = np.repeat(zz, na)
        puff = 0.022 * (1 - np.clip(np.hypot(X_, Y_), 0, 1) ** 2) * (Z_ > 0.95)
        self.P = np.stack([c[0] + X_ * size[0] / 2, c[1] + Y_ * size[1] / 2, c[2] + Z_ * size[2] + puff + 0.004 * V.nz(X_ * 3, Y_ * 3, 1.3, seed)], 1)
        i = np.arange(nr * na).reshape(nr, na)
        F = np.stack([i[:-1], np.roll(i[:-1], -1, 1), np.roll(i[1:], -1, 1), i[1:]], -1).reshape(-1, 4)
        self.o = E.solid(name, self.P, F.tolist(), m, par, True)
        self.top = c[2] + size[2]

    def dent(self, k=0.0, x=0.0, y=0.0, r=0.20):
        P = self.P.copy()
        d = np.hypot((P[:, 0] - x) / (1.25 * r), (P[:, 1] - y) / r)
        up = np.clip((P[:, 2] - self.top + 0.10) / 0.10, 0, 1)
        P[:, 2] -= up * (k * np.exp(-d ** 2.4) - 0.16 * k * np.exp(-((d - 1.45) / 0.35) ** 2))
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()


class Skygge:
    """Somebody behind the frosted pane of the door: a soft dark shape. Lives on the door leaf. set(k 0..1, side, near 0..1, t); set() takes it away."""

    def __init__(self, par, y0, y1, z0, z1, x=0.0):
        ny, nz = 90, 116
        self.Y, self.Z = (a.ravel() for a in np.meshgrid(np.linspace(y0, y1, ny), np.linspace(z0, z1, nz)))
        self.mid = (y0 + y1) / 2
        v = np.stack([np.full(self.Y.shape, x), self.Y, self.Z], 1)
        f = [(j * ny + i, j * ny + i + 1, (j + 1) * ny + i + 1, (j + 1) * ny + i) for j in range(nz - 1) for i in range(ny - 1)]
        m = bpy.data.materials.new("v_shape")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        a, r, t, o = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeValToRGB", "ShaderNodeBsdfTransparent", "ShaderNodeOutputMaterial"))
        a.attribute_name = "dark"
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (1, 1, 1, 1), (0.018, 0.026, 0.040, 1)
        nt.links.new(a.outputs["Fac"], r.inputs[0]), nt.links.new(r.outputs[0], t.inputs[0]), nt.links.new(t.outputs[0], o.inputs[0])
        self.o = E.solid("v_shape", v, f, m, par, False)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.o.data.attributes.new("dark", "FLOAT", "POINT")
        self.w = V.nz(self.Y, self.Z, 24.0, 5)

    def set(self, k=None, side=0.0, near=1.0, t=0.0, nod=0.0):
        self.o.hide_render = self.o.hide_viewport = k is None or k <= 0.004
        if self.o.hide_render:
            return
        g, soft = 0.86 + 0.14 * near, 0.46 - 0.30 * near
        y = (self.Y - self.mid - side - 0.004 * S(0.9 * t)) / g + 0.006 * self.w
        z = (self.Z - 1.0) / g + 1.0 - 0.02 * nod + 0.004 * S(1.3 * t)
        hd = 1 - np.sqrt((y / 0.108) ** 2 + ((z - 1.615) / 0.150) ** 2)          # the head, the hat a little wider
        cp = 1 - np.sqrt((y / 0.120) ** 2 + ((z - 1.680) / 0.105) ** 2)
        nk = np.minimum(1 - np.abs(y) / 0.075, 1 - np.abs(z - 1.47) / 0.12)
        sh = np.minimum(1 - np.abs(y) / 0.285, (1.435 - 0.55 * np.maximum(0, np.abs(y) - 0.06) - z) / 0.12)
        a = np.clip((np.maximum(np.maximum(hd, cp), np.maximum(nk, sh)) + soft) / (2 * soft), 0, 1)
        a = a * a * (3 - 2 * a) * k
        self.o.data.attributes["dark"].data.foreach_set("value", a.astype(np.float32))
        self.o.data.update()


# ---------------------------------------------------------------- the house from inside
class Stue:
    """One room: the couch looks at the television (-Y); the front door and the window are in the wall at x = XF."""
    TIMES = ("9:50", "9:51", "9:52", "9:59", "10:00", "10:01", "10:10")

    def __init__(self, m, sc):
        self.m, r = m, H.empty("v_room")
        self.root = r
        door, win = (DY - DW / 2, DY + DW / 2, 0.0, DH), (WY0, WY1, WZ0, WZ1)
        planks("v_wf", XF - 0.009, "y", cuts(Y0, Y1, 0.0, TOP, (door, win), 0.115), m["wallp"], r, 0.018)
        planks("v_wfc", (XF - 0.018 + XO + 0.02) / 2, "y", cuts(Y0 - 0.2, Y1 + 0.2, -0.60, TOP + 0.1, (door, win), 9.0), m["dark_"], r, abs(XO - XF) - 0.038, 0.0)
        planks("v_wb", Y1 + 0.009, "x", cuts(XF, X1, 0.0, TOP, (), 0.115), m["wallp"], r, 0.018), planks("v_wt", Y0 - 0.009, "x", cuts(XF, X1, 0.0, TOP, (), 0.115), m["wallp"], r, 0.018)
        planks("v_ws", X1 + 0.009, "y", cuts(Y0, Y1, 0.0, TOP, (), 0.115), m["wallp"], r, 0.018)
        BZ.boxes("v_core", [(tr((-0.5, Y1 + 0.10, 1.1)), (6.6, 0.16, 3.4)), (tr((-0.5, Y0 - 0.10, 1.1)), (6.6, 0.16, 3.4)), (tr((X1 + 0.10, -0.3, 1.1)), (0.16, 5.6, 3.4)), (tr((-0.5, -0.3, TOP + 0.09)), (6.6, 5.6, 0.14)), (tr((-0.5, -0.3, -0.10)), (6.6, 5.6, 0.14))], m["dark_"], r)
        BZ.boxes("v_ceil", [(tr((-0.5, y + 0.07, TOP + 0.008)), (6.3, 0.136, 0.016)) for y in np.arange(Y0, Y1, 0.14)], m["ceil"], r)
        rg = random.Random(3)
        L = []
        for y in np.arange(Y0, Y1, 0.17):
            c = rg.uniform(-2.2, 1.4)
            L += [(tr(((XF + c) / 2, y + 0.085, -0.014 + rg.uniform(-0.001, 0.001))), (c - XF - 0.004, 0.166, 0.028)), (tr(((c + X1) / 2, y + 0.085, -0.014 + rg.uniform(-0.001, 0.001))), (X1 - c, 0.166, 0.028))]
        BZ.boxes("v_floor", L, m["floor_"], r)
        T = m["trim"]
        for y in (DY - DW / 2 - 0.050, DY + DW / 2 + 0.050):
            bx("v_trimd", (XF + 0.014, y, (DH + 0.10) / 2), (0.028, 0.100, DH + 0.10), T, r, 0.005)
        bx("v_trimd", (XF + 0.018, DY, DH + 0.055), (0.036, DW + 0.24, 0.110), T, r, 0.006), bx("v_sillh", (XF - 0.06, DY, 0.006), (0.20, DW, 0.016), T, r, 0.004)
        for y in (WY0 - 0.045, WY1 + 0.045):
            bx("v_trimw", (XF + 0.014, y, (WZ0 + WZ1) / 2), (0.028, 0.090, WZ1 - WZ0 + 0.18), T, r, 0.005)
        for z in (WZ0 - 0.045, WZ1 + 0.045):
            bx("v_trimw", (XF + 0.016, (WY0 + WY1) / 2, z), (0.032, WY1 - WY0 + 0.18, 0.090), T, r, 0.005)
        bx("v_sill", (XF + 0.075, (WY0 + WY1) / 2, WZ0 - 0.012), (0.17, WY1 - WY0 + 0.24, 0.026), T, r, 0.006)
        for a, b, z0, z1 in ((Y0, DY - DW / 2 - 0.10, 0, 0.11), (DY + DW / 2 + 0.10, Y1, 0, 0.11)):
            bx("v_base", (XF + 0.010, (a + b) / 2, 0.055), (0.020, b - a, 0.11), T, r, 0.003)
        for a in (Y0, Y1):
            bx("v_base", (-0.5, a + (0.010 if a < 0 else -0.010), 0.055), (6.2, 0.020, 0.11), T, r, 0.003)
        # the window: frosted panes between bars
        w = Q.plane("v_winp", -0.5, 0.5, -0.5, 0.5, 0, m["pane"], 2, 2, r)
        w.matrix_local = tr((XF - 0.085, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2)) @ rot(PI / 2, 4, "Y") @ Matrix.Diagonal((WZ1 - WZ0, WY1 - WY0, 1, 1))
        self.panes = [w]
        for y in (WY0 + (WY1 - WY0) / 3, WY0 + 2 * (WY1 - WY0) / 3):
            bx("v_bar", (XF - 0.075, y, (WZ0 + WZ1) / 2), (0.030, 0.026, WZ1 - WZ0), T, r, 0.004)
        bx("v_bar", (XF - 0.075, (WY0 + WY1) / 2, WZ0 + 0.52), (0.030, WY1 - WY0, 0.026), T, r, 0.004)
        for s, a in ((-1, WY0 - 0.02), (1, WY1 + 0.02)):
            q = H.empty("v_curt", r)
            q.matrix_local = tr((XF + 0.10, a, 0)) @ rot(PI / 2, 4, "Z")
            BL.curtain("v_curtain", -0.16, 0.16, 0.0, WZ0 - 0.16, WZ1 + 0.16, m["trim"], q)
        D.tube("v_rod", [V3((XF + 0.10, WY0 - 0.30, WZ1 + 0.17)), V3((XF + 0.10, (WY0 + WY1) / 2, WZ1 + 0.17)), V3((XF + 0.10, WY1 + 0.30, WZ1 + 0.17))], 0.010, m["steel"], r)
        lathe("v_pot", [(0.001, 0.0), (0.045, 0.0), (0.060, 0.09), (0.064, 0.10), (0.058, 0.10), (0.054, 0.085), (0.001, 0.085)], m["planter"], r, (XF + 0.085, 1.30, WZ0 + 0.002))
        D.tuft(random.Random(4), m["leafd"], 26, 0.20, 0.6)
        me = D.tuft(random.Random(4), m["leafd"], 26, 0.17, 0.7)
        D.put(me, XF + 0.085, 1.30, WZ0 + 0.085, 1.0, 0.0, 0.0)
        # the door
        self.leaf = f = H.empty("v_leaf", r)
        f.matrix_local = tr((XF - 0.050, DY - DW / 2, 0))
        P = cuts(0.004, DW - 0.004, 0.006, DH - 0.004, ((PY0, PY1, PZ0, PZ1),), 9.0)
        planks("v_dcore", 0.0, "y", P, m["doorp"], f, 0.046, 0.0)
        for y0, y1, z0, z1 in ((0.12, 0.45, 0.16, 0.94), (0.49, 0.82, 0.16, 0.94)):
            for s in (-1, 1):
                bx("v_dpan", (s * 0.024, (y0 + y1) / 2, (z0 + z1) / 2), (0.014, y1 - y0, z1 - z0), m["doorp"], f, 0.010), bx("v_dpan2", (s * 0.030, (y0 + y1) / 2, (z0 + z1) / 2), (0.012, y1 - y0 - 0.09, z1 - z0 - 0.09), m["doorp"], f, 0.008)
        for s in (-1, 1):
            for y in (PY0 - 0.014, PY1 + 0.014):
                bx("v_dfr", (s * 0.027, y, (PZ0 + PZ1) / 2), (0.020, 0.036, PZ1 - PZ0 + 0.064), m["doorp"], f, 0.006)
            for z in (PZ0 - 0.014, PZ1 + 0.014):
                bx("v_dfr", (s * 0.027, (PY0 + PY1) / 2, z), (0.020, PY1 - PY0, 0.036), m["doorp"], f, 0.006)
        p = Q.plane("v_dpane", -0.5, 0.5, -0.5, 0.5, 0, m["pane"], 2, 2, f)
        p.matrix_local = tr((0, (PY0 + PY1) / 2, (PZ0 + PZ1) / 2)) @ rot(PI / 2, 4, "Y") @ Matrix.Diagonal((PZ1 - PZ0, PY1 - PY0, 1, 1))
        self.panes.append(p)
        for q in self.panes:
            q.visible_shadow = q.visible_diffuse = False
        self.shape = Skygge(f, PY0, PY1, PZ0, PZ1, 0.004)
        for s in (-1, 1):
            bx("v_plate", (s * 0.028, DW - 0.075, 1.00), (0.008, 0.044, 0.235), m["steel"], f, 0.004)
            D.tube("v_keyh", [V3((s * 0.030, DW - 0.075, 0.935)), V3((s * 0.034, DW - 0.075, 0.935))], 0.009, m["blackb"], f)
        self.note = leaflet("v_note", [(0.0460 + 0.003 * b, 0.310 + a * 0.155, 0.800 + b * 0.116 + 0.004 * a) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ((0, 0), (1, 0), (1, 1), (0, 1)), m["note"], f)
        self.note.visible_shadow = False
        for a in (-1, 1):
            bx("v_tapen", (0.0496, 0.310 + a * 0.130, 0.913), (0.0008, 0.052, 0.020), m["trim"], f, 0.0)
        self.handle = h = H.empty("v_handle", f)
        for s in (-1, 1):
            D.tube("v_hand", [V3((s * 0.030, 0, 0)), V3((s * 0.066, 0, 0)), V3((s * 0.076, -0.012, 0)), V3((s * 0.076, -0.060, 0.0)), V3((s * 0.074, -0.118, 0.002))], 0.0095, m["steel"], h)
        # the clock above the door
        self.clock = c = H.empty("v_clock", r)
        c.matrix_local = tr((XF + 0.020, DY, 2.275))
        bx("v_cbox", (0, 0, 0), (0.040, 0.400, 0.170), m["blackb"], c, 0.012)
        self.dig = {s: K.text("v_time", s, 0.128, m["dig"], (0.0212, 0, 0), (PI / 2, 0, PI / 2), c, 0.0006, FONT) for s in self.TIMES}
        # the television on a low bench
        bx("v_bench", (TV.x, Y0 + 0.24, 0.26), (1.90, 0.40, 0.34), m["trim"], r, 0.012), bx("v_benchl", (TV.x, Y0 + 0.24, 0.05), (1.70, 0.34, 0.10), m["dark_"], r, 0.0)
        for x in (-0.62, 0.0, 0.62):
            bx("v_benchd", (TV.x + x, Y0 + 0.443, 0.26), (0.58, 0.012, 0.28), m["ceil"], r, 0.006)
        bx("v_tvb", (TV.x, TV.y - 0.030, TV.z), (1.12, 0.050, 0.650), m["blackb"], r, 0.012), bx("v_tvf", (TV.x, TV.y - 0.06, 0.55), (0.30, 0.20, 0.24), m["blackb"], r, 0.01)
        self.screen = leaflet("v_tvs", [(TV.x + a * 0.5375, TV.y + 0.0004, TV.z + b * 0.3025) for a, b in ((1, -1), (-1, -1), (-1, 1), (1, 1))], ((0, 0), (1 / 3, 0), (1 / 3, 1), (0, 1)), m["tvs"], r)
        self.tv = BZ.lamp("v_tvl", "AREA", (0.42, 0.66, 1.0), 0.0, 0.9)
        self.tv.matrix_world = tr((TV.x, TV.y + 0.03, TV.z)) @ V3((0, 1, 0.02)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        self._couch(m, r), self._hall(m, r)
        # the plow's light comes through the panes as it turns
        self.spots = []
        for k in range(2):
            l_ = bpy.data.lights.new(f"v_beacon{k}", "SPOT")
            l_.spot_size, l_.spot_blend, l_.shadow_soft_size, l_.color, l_.energy = math.radians(74), 0.75, 0.10, (1.0, 0.36, 0.03), 0
            o = bpy.data.objects.new(f"v_beacon{k}", l_)
            sc.collection.objects.link(o)
            o.visible_glossy = False
            self.spots.append(o)
        self.on = True

    def _couch(self, m, r):
        a, b = m["couch"], m["couchd"]
        bx("v_cbase", (0, 0.14, 0.20), (2.02, 0.86, 0.20), b, r, 0.03)
        for x in (-0.92, 0.92):
            for y in (-0.22, 0.50):
                bx("v_cleg", (x, y, 0.05), (0.06, 0.06, 0.10), m["dark_"], r, 0.006)
        self.seat = [Pute("v_seatL", (-0.455, 0.06, 0.29), (0.90, 0.74, SEAT - 0.29), a, r, 1), Pute("v_seatR", (0.455, 0.06, 0.29), (0.90, 0.74, SEAT - 0.29), a, r, 2)]
        for i, x in enumerate((-0.455, 0.455)):
            q = H.empty("v_backe", r)
            q.matrix_local = tr((x, 0.50, 0.66)) @ rot(PI / 2 - 0.16, 4, "X")
            Pute("v_back", (0, 0, -0.02), (0.90, 0.50, 0.17), a, q, 3 + i)
        bx("v_cback", (0, 0.60, 0.50), (2.02, 0.14, 0.72), b, r, 0.05)
        for s in (-1, 1):
            D.loft("v_arm", [[(s * 1.02 + 0.105 * w * C(t), y, 0.38 + 0.255 * w * (abs(S(t)) ** 0.75) * (1 if S(t) > 0 else -1)) for t in [2 * PI * i / 40 for i in range(40)]] for y, w in ((-0.300, 0.2), (-0.296, 0.80), (-0.270, 0.96), (-0.22, 1.0), (0.55, 1.0), (0.62, 0.96), (0.645, 0.6))], b, r, cap=True)
        # a knitted blanket over the back and a cushion with a star
        def thrown(u, v):
            s = v * 1.20
            y = np.where(s < 0.42, 0.315 + 0.10 * s, np.where(s < 0.70, 0.357 + (s - 0.42) / 0.28 * 0.36, 0.735))
            z = np.where(s < 0.42, 0.50 + s * 0.98, np.where(s < 0.70, 0.945 + 0.022 * np.sin((s - 0.42) / 0.28 * PI), 0.935 - (s - 0.70)))
            return 0.60 + 0.36 * u + 0.010 * np.sin(9 * v + 3 * u), y + 0.006 * np.sin(17 * u), z
        o = V.grid("v_throw", 26, 60, thrown, m["knit"])
        o.parent = r
        self._uv(o, 26, 60, 0.36, 1.20)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        cu = self.cushion = H.empty("v_cush", r)
        cu.matrix_local = tr((0.86, 0.22, 0.64)) @ rot(-0.42, 4, "Z") @ rot(-0.32, 4, "X")

        def pil(u, v, s=1):
            x, z = 2 * u - 1, 2 * v - 1
            t = 0.080 * (np.clip(1 - np.abs(x) ** 2.6, 0, 1) * np.clip(1 - np.abs(z) ** 2.6, 0, 1)) ** 0.55
            q = 1 - 0.07 * (np.abs(x * z))
            return 0.20 * x * q, s * t, 0.20 * z * q
        for s in (-1, 1):
            o = V.grid("v_cushs", 40, 40, (lambda u, v, s=s: pil(u, v, s)), m["knit"])
            o.parent = cu
            self._uv(o, 40, 40, 0.40, 0.40)

    @staticmethod
    def _uv(o, nx, ny, sx, sy):
        u, v = (a.ravel() for a in np.meshgrid(np.linspace(0, sx, nx), np.linspace(0, sy, ny)))
        L = o.data.uv_layers.new(name="uv")
        idx = np.empty(len(o.data.loops), np.int32)
        o.data.loops.foreach_get("vertex_index", idx)
        L.data.foreach_set("uv", np.stack([u[idx], v[idx]], 1).astype(np.float32).ravel())

    def _hall(self, m, r):
        q = Q.plane("v_rug", -2.72, -0.40, -1.34, -0.62, 0.008, m["rug"], 60, 14, r)
        bx("v_rugb", (-1.56, -0.98, 0.003), (2.32, 0.72, 0.008), m["mat_"], r, 0.002)
        n = len(q.data.vertices)
        c = np.empty(3 * n, np.float32)
        q.data.vertices.foreach_get("co", c)
        c = c.reshape(n, 3)
        c[:, 2] += 0.004 * V.nz(c[:, 0], c[:, 1], 2.0, 3)
        q.data.vertices.foreach_set("co", c.ravel())
        bx("v_mat", (-3.14, DY, 0.007), (0.52, 0.80, 0.014), m["mat_"], r, 0.004)
        # pegs, my jacket, a scarf; his peg is empty
        bx("v_peg", (XF + 0.012, -2.10, 1.55), (0.022, 1.00, 0.100), m["trim"], r, 0.005)
        for y in (-2.50, -2.23, -1.96, -1.69):
            D.tube("v_pegh", [V3((XF + 0.02, y, 1.545)), V3((XF + 0.075, y, 1.550)), V3((XF + 0.095, y, 1.575))], 0.0085, m["steel"], r)
        TBL = [(1.560, 0.030, 0.030), (1.520, 0.075, 0.045), (1.470, 0.150, 0.058), (1.36, 0.185, 0.075), (1.18, 0.200, 0.085), (1.02, 0.215, 0.090), (0.96, 0.210, 0.085), (0.95, 0.180, 0.060)]
        zz = np.linspace(1.560, 0.950, 60)
        T = np.array(TBL)[::-1]
        W_, D_ = np.interp(zz, T[:, 0], T[:, 1]), np.interp(zz, T[:, 0], T[:, 2])
        D.loft("v_parka", [[(XF + 0.105 + d * S(t) * (1 + 0.10 * S(5 * t + 9 * z)), -2.50 + w * C(t), z) for t in [2 * PI * i / 72 for i in range(72)]] for z, w, d in zip(zz, W_, D_)], m["parka"], r, cap=True)
        for s in (-1, 1):
            D.tube("v_parks", [V3((XF + 0.105, -2.50 + s * 0.13, 1.47)), V3((XF + 0.13, -2.50 + s * 0.215, 1.30)), V3((XF + 0.145, -2.50 + s * 0.225, 1.08))], 0.052, m["parka"], r)
        for k, y in enumerate((-2.23, -2.20)):
            D.loft("v_scarf", [[(XF + 0.080 + 0.018 * k + 0.014 * C(t), y + 0.055 * S(t) * (1 + 0.1 * S(z * 14)), z) for t in [2 * PI * i / 24 for i in range(24)]] for z in np.linspace(1.565, 0.92 - 0.12 * k, 30)], m["knitw" if k else "knitb"], r, cap=True)
        # the stove, cold
        bx("v_stv", (-3.14, 0.10, 0.47), (0.44, 0.40, 0.66), m["stove"], r, 0.02), bx("v_stvt", (-3.14, 0.10, 0.815), (0.50, 0.46, 0.035), m["stove"], r, 0.008), bx("v_stvd", (-2.915, 0.10, 0.50), (0.014, 0.28, 0.32), m["stove"], r, 0.008)
        for a, b in ((-0.17, -0.15), (-0.17, 0.15), (0.17, -0.15), (0.17, 0.15)):
            bx("v_stvl", (-3.14 + a, 0.10 + b, 0.07), (0.035, 0.035, 0.14), m["stove"], r, 0.006)
        D.tube("v_stvp", [V3((-3.20, 0.10, 0.82)), V3((-3.20, 0.10, 1.6)), V3((-3.20, 0.10, TOP))], 0.065, m["stove"], r)
        # skis by the door
        for i, y in enumerate((-0.31, -0.24)):
            D.tube("v_ski", [V3((XF + 0.16 - 0.02 * i, y, 0.02)), V3((XF + 0.10, y, 1.0)), V3((XF + 0.05, y, 1.78)), V3((XF + 0.09, y, 1.93))], 0.017, m["doorp"], r)

    def set(self, clock="9:50", door=0.0, handle=0.0, pane=1.0, orange=None, tv=1.0, t=0.0, dents=((0, 0, 0), (0, 0, 0)), dig=1.0):
        """door: radians open (inwards). orange: None, or the phase of the beacon in turns. tv: brightness of the television."""
        m = self.m
        self.leaf.matrix_local = tr((XF - 0.050, DY - DW / 2, 0)) @ rot(-door, 4, "Z")
        self.handle.matrix_local = tr((0, DW - 0.075, 1.045)) @ rot(0.62 * handle, 4, "X")
        for s, o in self.dig.items():
            o.hide_render = o.hide_viewport = s != clock
        m["digE"].inputs["Emission Strength"].default_value = 2.2 * dig
        k = 0.0
        if orange is not None:
            q = (orange % 1.0) * 2 - 1                          # -1 .. 1: it comes from the right, passes, goes
            k = math.exp(-(q / 0.36) ** 2)
        a, b = V3((0.20, 0.43, 0.80)), V3((1.0, 0.34, 0.03))
        m["paneC"].default_value = (*a.lerp(b, min(1, 1.25 * k)), 1)
        m["paneE"].default_value = (0.42 + 0.85 * k) * pane
        for i, o in enumerate(self.spots):
            o.data.energy = 0.0
            if orange is None:
                continue
            q = (orange % 1.0) * 2 - 1
            w = ((WY0 + WY1) / 2, DY)[i]
            p = V3((-6.4, w - 3.4 * q, 0.35))
            aim = V3((XF, w, (1.50, 1.48)[i]))
            o.matrix_world = tr(p) @ (aim - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            o.data.energy = 5200 * max(0, 1 - abs(q)) ** 0.7
        fl = tvlight(t)
        self.tv.data.energy = 34 * tv * fl
        m["tvE"].default_value = 0.85 * tv * fl + 0.004
        m["tvX"].default_value[0] = (film(t) % 3) / 3
        c = V3((0.42, 0.66, 1.0)).lerp(V3((0.62, 0.80, 1.0)), 0.5 + 0.5 * S(0.7 * t))
        self.tv.data.color = tuple(c)
        for s, (k, x, y) in zip(self.seat, dents):
            s.dent(k, x, y)


def _film():
    r = random.Random(7)
    cut, lev = [0.0], [1.0]
    while cut[-1] < 200:
        cut.append(cut[-1] + r.uniform(1.1, 3.2)), lev.append(r.uniform(0.72, 1.18))
    return cut, lev


CUT, LEV = _film()


def film(t):
    """Which picture of the film is on."""
    return max(k for k, c in enumerate(CUT) if c <= max(0.0, t))


def tvlight(t):
    """The pictures change: brighter and darker, in steps with soft edges, never a flash."""
    t = max(0.0, t)
    cut, lev = CUT, LEV
    i = film(t)
    u = min(1.0, (t - cut[i]) / 0.16)
    return (lev[i - 1] if i else lev[0]) * (1 - u) + lev[i] * u + 0.04 * S(5.3 * t)


# ---------------------------------------------------------------- Dad
def crust(name, mt, par, onto, xs, ys, mask, thick, seed, step=0.0026, f=46.0):
    """Snow that lies on something: its upper side copies the cloth below and gets thicker towards the middle. mask(x, y, noise) > 0 where there is snow. onto None: flat ground."""
    from mathutils.bvhtree import BVHTree
    nx, ny = int((xs[1] - xs[0]) / step) + 1, int((ys[1] - ys[0]) / step) + 1
    X_, Y_ = np.meshgrid(np.linspace(*xs, nx), np.linspace(*ys, ny))
    x, y = X_.ravel(), Y_.ravel()
    k = mask(x, y, V.nz(x, y, f, seed) + 0.45 * V.nz(x, y, f * 2.7, seed + 5))
    z = np.zeros(len(x))
    if onto is not None:
        bpy.context.view_layer.update()
        R, tab = par.matrix_world.inverted(), []
        for o in onto:
            M = R @ o.matrix_world
            tab.append(BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]))
        for i in range(len(x)):
            h = [q[0].z for q in (b.ray_cast(V3((x[i], y[i], 3.0)), V3((0, 0, -1))) for b in tab) if q[0] is not None]
            if h:
                z[i] = max(h)
            else:
                z[i], k[i] = np.nan, -1.0
        lost = np.isnan(z)
        z[lost] = np.nanmin(z) - 0.02
    up = thick * np.sqrt(np.clip(k, 0, 1)) * (1 + 0.30 * V.nz(x, y, f * 1.6, seed + 11)) + 0.0011 * V.nz(x, y, 300.0, seed + 3) * (k > 0.1)
    z = z + np.where(k > 0, up, np.maximum(k, -0.5) * 0.010 - 0.0004)
    K = k.reshape(ny, nx) > 0
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1) if K[max(0, j - 1):j + 3, max(0, i - 1):i + 3].any()]
    return E.solid(name, np.stack([x, y, z], 1), F, mt, par, True)


class Far:
    """Dad: a big man in a dark work jacket with reflecting tape, a knitted hat. pose(M, face, snow, tape, **pose keywords); sit(M)."""

    def __init__(self, m, name="dad", k=1.10):
        self.k, self.m, self.name = k, m, name
        mm = dict(m, skinm=m["skind"], old=m["skind"], shirtw=m["coat_"], band=m["work"], brass=m["steel"], nail=m["nnail"], boot=m["bootr"], sole=m["bootr"])
        g = self.g = BL.Gent(mm, name, k, "coat_", "work", "hairb", 0.0, seed=8, skirt=False)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)
        for o in fam(g.root):
            if o.name.startswith("l_button"):
                bpy.data.objects.remove(o)
        for a in g.arms:
            for e in a:
                for o in fam(e):
                    if o.type == "MESH" and o.data.materials and o.data.materials[0] == m["coat_"]:
                        o.data.materials[0] = m["coata"]

        def face(v):
            v = SO.bump(v, (0.050, -0.055, -0.060), (0.006, -0.002, -0.001), 0.030)            # a broader jaw
            return SO.bump(v, (0.0, -0.105, -0.022), (0, -0.004, 0.0), 0.017)
        self.h = SO.warped(face, HeadD, name + "_h", "deacon", dict(mm, teeth=m["ivory"]) if "ivory" in m else mm, m["skind"], None, m["iris"], m["hairb"], 8, False, True)
        SO.neckless(self.h, -0.170)
        self.at = V3((0, -0.014, g.zs + 0.185))
        for s in (-1, 1):
            D.loft(name + "_sh", [[(s * 0.172 + 0.068 * S(PI * j / 12) * C(a), 0.004 + 0.066 * S(PI * j / 12) * S(a), g.zs - 0.050 - 0.060 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["coat_"], g.root)
        D.loft(name + "_col", [[(C(a) * q, 0.006 + S(a) * q * 0.92, z - (0.022 if S(a) < -0.5 else 0)) for a in [2 * PI * i / 64 for i in range(64)]] for q, z in ((0.074, 1.262), (0.090, 1.290), (0.090, 1.306), (0.086, 1.340), (0.084, 1.362), (0.078, 1.364), (0.074, 1.340), (0.078, 1.290))], m["coat_"], g.root, cap=False)
        rows = []
        for i in range(26):
            u = i / 25
            q, z = 0.0665 + 0.010 * S(PI * u) ** 0.6 + 0.0025 * S(u * 19) - 0.013 * (1 - ease(u, 0.32, 0.55)), 1.315 + 0.098 * u
            rows.append([(C(a) * q * (0.98 + 0.012 * S(30 * a)), 0.012 - 0.020 * u + S(a) * q * 1.06 * (1 + 0.012 * S(30 * a)), z - 0.012 * S(a) - 0.004 * S(3 * a + 1)) for a in [2 * PI * j / 180 for j in range(180)]])
        D.loft(name + "_warm", rows, m["halsw"], g.root, cap=False)
        for th, sh, ft in g.leg:
            for e, q, dz in ((sh, 0.064, 0.0), (th, 0.080, -0.02)):
                D.loft(name + "_knee", [[(q * S(PI * j / 12) * C(a), q * 1.04 * S(PI * j / 12) * S(a), dz - q * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["work"], e)
        D.tube(name + "_zip", [V3((0, -0.1415, z)) for z in np.linspace(0.83, 1.26, 9)], 0.0032, m["steel"], g.root)
        self.cap = H.empty(name + "_beanie")
        rows = []
        for u in np.linspace(0, 1, 40):
            a_ = u * PI / 2
            q, z = 0.0885 * C(a_) ** 0.62 + 0.0006, -0.012 + 0.118 * S(a_) ** 1.05
            rows.append([(C(a) * q * (0.93 + 0.012 * S(34 * a) * (1 - u)), S(a) * q * 1.14 * (1 + 0.012 * S(34 * a) * (1 - u)), z) for a in [2 * PI * i / 170 for i in range(170)]])
        D.loft(name + "_bean", rows, m["beanie"], self.cap, cap=False)
        D.loft(name + "_beanr", [[(C(a) * q * (0.945 + 0.014 * S(34 * a)), S(a) * q * 1.15, z) for a in [2 * PI * i / 170 for i in range(170)]] for q, z in ((0.0880, -0.020), (0.0930, -0.017), (0.0950, 0.004), (0.0945, 0.024), (0.0915, 0.033), (0.0860, 0.034))], m["beanie"], self.cap, cap=False)
        # snow that hasn't melted
        self.snow = []
        body = [o for o in fam(g.root) if o.name.startswith(("l_coat", name + "_sh"))]
        for q in (-1, 1):
            self.snow.append(crust(name + "_sn", m["sno"], g.root, body, sorted((q * 0.099, q * 0.216)), (-0.062, 0.066),
                                   lambda x, y, n, q=q: 1.05 - ((abs(x) - 0.143) / 0.058) ** 2 - ((y - 0.004) / 0.050) ** 2 + 0.75 * n, 0.0130, 9 + q))
        self.snow.append(crust(name + "_snc", m["sno"], self.cap, [o for o in self.cap.children if "beanr" not in o.name], (-0.070, 0.070), (-0.080, 0.080),
                               lambda x, y, n: 0.10 + 1.7 * n - 0.55 * (x * x + y * y) / 0.0036, 0.0085, 21))
        self.eye = V3((0, 0, 1.6))
        self.hide()

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = self.cap.matrix_world = FAR

    def objs(self):
        return self.g.parts() + [o for q in (self.h.root, self.cap) for o in fam(q) if o.type != "EMPTY"]

    def pose(self, M, face=None, snow=False, **kw):
        kw.setdefault("feet", ((-0.095, 0.01, 0, 0), (0.095, -0.02, 0, 0)))
        self.g.pose(M, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.88, smile=0.18), **(face or {})))
        for o in self.snow:
            o.hide_render = o.hide_viewport = not snow
        bpy.context.view_layer.update()
        self.cap.matrix_world = self.h.head.matrix_world @ tr((0, 0.014, 0.052)) @ rot(-0.16, 4, "X")
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))

    def sit(self, x=-0.44, y=0.04, turn=0.0, face=None, snow=False, lean=0.10, hands=None, k=1.0, **kw):
        """On the couch, his hands on his knees. k: 0 standing in front of it .. 1 down."""
        X = tr((x, y, 0)) @ rot(turn, 4, "Z")
        if hands is None:
            hands = tuple(X @ B.grip(V3((s * 0.150, -0.335, 0.612)), V3((-s * 0.10, -0.93, -0.36)), V3((-s * 0.10, 0.34, -0.93))) for s in (-1, 1))
        self.pose(X, face, snow, drop=0.262 * k, lean=lean * k, hands=hands, feet=((-0.125, -0.37 * k - 0.01, 0, 0), (0.130, -0.34 * k - 0.01, 0, 0)), knees=(0.10, 0.10), hint=(0.80, 0.45, -0.40), **kw)


class HeadD(RU.Head):
    """Short brown hair, most of it under the hat, and a short beard that goes with the jaw."""
    BEARD = 11000

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._beard(self.hairmat)

    def _beard(self, m):
        v = self.v0
        x, y, z = v.T
        line = np.interp(y, (-0.095, -0.075, -0.055, -0.030, -0.012, 0.004), (-0.074, -0.060, -0.046, -0.026, 0.004, 0.030))
        low = np.interp(y, (-0.075, -0.045, -0.015, 0.010), (-0.118, -0.112, -0.086, -0.050))
        edge = 0.0035 * V.nz(x * 1.0, z * 1.0, 260.0, 4)
        k = np.clip((line + edge - z) / 0.006, 0, 1) * np.clip((z - low + edge) / 0.006, 0, 1) * (y < 0.003)
        k = np.maximum(k, np.clip((0.0325 - np.abs(x)) / 0.004, 0, 1) * np.clip((-0.0385 + 0.10 * np.abs(x) * -1 + edge * 0.5 - z) / 0.003, 0, 1) * (z > -0.056) * (y < -0.055))
        k *= ((x / 0.0245) ** 2 + ((z + 0.0615) / 0.0088) ** 2 > 1) | (y > -0.045)
        r = np.random.default_rng(11)
        i = r.choice(len(v), self.BEARD, p=k / k.sum())
        c = np.array((0, 0.0, -0.03))
        n = np.array([tuple(self.tree.find_nearest(V3(p))[1]) for p in v[i]])
        n *= np.sign((n * (v[i] - c)).sum(1))[:, None] + 1e-9
        way = np.stack([0.30 * np.sign(x[i]) * (np.abs(x[i]) > 0.004) * (z[i] > -0.058), 0.25 + 0 * i, -1.0 + 0 * i], 1) + r.normal(0, 0.16, (len(i), 3))
        way -= n * (way * n).sum(1)[:, None]
        way /= np.linalg.norm(way, axis=1)[:, None]
        L = r.uniform(0.0050, 0.0092, len(i)) * np.clip(k[i], 0.35, 1)
        j = r.normal(0, 0.0007, (len(i), 3))
        P = np.stack([j + n * (0.0003 + L[:, None] * (0.62 * u - 0.30 * u * u)) + way * L[:, None] * 0.86 * u for u in (0.0, 0.35, 0.7, 1.0)], 1)
        o = E.ribbons(self.name + "_beard", P, np.array((0.00036, 0.00034, 0.00026, 0.00006)), m, self.root)
        self.bi, self.bo = np.repeat(i, 8), np.array([tuple(q.co) for q in o.data.vertices])
        self.beard = o

    def set(self, *a, **k):
        super().set(*a, **k)
        if hasattr(self, "beard"):
            R = np.array(self.rot.to_matrix())
            self.beard.data.vertices.foreach_set("co", (self.now[self.bi] + self.bo @ R.T).astype(np.float32).ravel())
            self.beard.data.update()

    def _hair(self, r, m, grey):
        self.bun, self.hairmat = V3((0, 0.1, 0)), m
        c = V3(tuple(RU.SKULL))
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        line = lambda a: np.interp(abs(a), (0, 0.55, 0.85, 1.10, 1.34, 1.52, 1.68, 1.84, 2.02, 2.4, 3.15), (0.60, 0.58, 0.42, 0.10, -0.02, 0.26, 0.20, -0.14, -0.52, -0.70, -0.74))    # noqa: E731
        L, W_ = [], []
        for i in range(8200):
            a = r.uniform(-PI, PI)
            lo = line(a) + 0.05 * r.random() ** 2
            e = lo + (0.75 - lo) * r.random()
            x, pts = V3(self.on(d3(a, e), 0.0010)), []
            ln = r.uniform(0.012, 0.022)
            for j in range(6):
                gg, n_, _, _ = self.tree.find_nearest(x)
                if n_.dot(gg - c) < 0:
                    n_ = -n_
                y = gg + n_ * (0.0010 + 0.0030 * j / 5)
                pts.append(tuple(y))
                x = y + V3((0.25 * S(a), 0.55, -0.80)).normalized() * (ln / 5)
            L.append(pts), W_.append(r.uniform(0.0004, 0.0008))
        self.hair = [RU.strands(self.name + "_hair", np.array(L), W_, m, self.head, 0.45)]
        rows = []
        for i in range(97):
            a = -PI + 2 * PI * i / 96
            rows.append([tuple(self.on(d3(a, b), 0.0016 if j else 0.0)) for j, b in enumerate(np.linspace(line(a) + 0.05, PI / 2, 30))])
        self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))


class HeadM(RU.Head):
    """Hair to the collar, parted in the middle, tucked in at the ends."""

    def _hair(self, r, m, grey):
        self.bun = V3((0, 0.09, 0.03))
        c = np.array(tuple(RU.SKULL))
        d3 = lambda a, e: np.array((S(a) * C(e), -C(a) * C(e), S(e)))    # noqa: E731
        st, lk = 30, r.uniform(0.0, 1.0, 64)

        def way(a, h, end, wob, ph=0.0):
            """One hair: from the parting over the skull, then straight down, and a little in at the end."""
            s, v = math.copysign(1, a), min(1.0, max(0.0, (abs(a) - 0.98) / (PI - 0.98)))
            f = 0.92 + 1.55 * v                                 # where on the parting it starts: forehead .. crown
            d0, d1 = np.array((s * 0.03, -C(f), S(f))), d3(a, -0.05)
            d0 /= np.linalg.norm(d0)
            om = math.acos(float(np.clip(d0 @ d1, -1, 1)))
            P, n1 = np.zeros((st, 3)), 18
            for j in range(n1):
                w = j / (n1 - 1)
                d = (d0 * S((1 - w) * om) + d1 * S(w * om)) / S(om)
                P[j] = self.on(d, 0.0022 + (0.0050 + 0.0060 * h) * min(1, w * 2.4 + 0.30) + wob * w)
            q = P[n1 - 1].copy()
            for j in range(n1, st):
                w = (j - n1 + 1) / (st - n1)
                k = 1 + 0.07 * S(PI * w * 0.8) - 0.17 * w ** 2.4
                P[j] = (q[0] * k, c[1] + (q[1] - c[1]) * k, q[2] + (end - q[2]) * w)
            for _ in range(5):
                P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
            w = np.linspace(0, 1, st)
            P[:, 0] += -0.0022 * C(a) * w * np.sin(7 * w + ph)
            P[:, 1] += 0.0022 * S(abs(a)) * w * np.sin(7 * w + ph)
            return P
        L, W_ = [], []
        for _ in range(8200):
            s, i = (-1 if r.random() < 0.5 else 1), int(r.integers(64))
            a = 0.98 + (PI + 0.05 - 0.98) * min(1, max(0, lk[i] + r.normal() * 0.012))
            L.append(way(s * a, r.random(), -0.128 + 0.012 * r.random() + 0.010 * C(a * 1.0), 0.0026 * S(lk[i] * 90), lk[i] * 40))
            W_.append(r.uniform(0.00055, 0.00100))
        self.hair = [RU.strands(self.name + "_hair", np.array(L), W_, m, self.head, 0.35)]
        for s in (-1, 1):                                       # a closed layer below, so that no skin shows between the hairs
            rows = [way(s * a, 0.0, -0.122, 0.0) for a in np.linspace(1.00, PI + 0.05, 60)]
            self.hair.append(D.loft(self.name + "_cap", rows, m, self.head, cap=False, closed=False))


class Mor:
    """Mom, in a knitted sweater; mostly seen from the side."""

    def __init__(self, m, k=1.0):
        self.k = k
        mm = dict(m, skinm=m["boyskin"], old=m["boyskin"], shirtw=m["sweat"], band=m["work"], brass=m["steel"], nail=m["nnail"], boot=m["sock"], sole=m["sock"])
        g = self.g = BL.Gent(mm, "mom", k, "sweat", "jeans", "hairm", 0.0, seed=5, skirt=False)
        for o in list(g.head.children_recursive):
            bpy.data.objects.remove(o)
        for o in fam(g.root):
            if o.name.startswith(("l_button", "l_pocket", "l_collar")):
                bpy.data.objects.remove(o)
        self.h = HeadM("mom_h", "lady", dict(mm, teeth=m["ivory"]) if "ivory" in m else mm, m["boyskin"], None, m["iris"], m["hairm"], 4, False, False)
        SO.neckless(self.h, -0.170)
        self.at = V3((0, -0.014, g.zs + 0.185))
        for s in (-1, 1):
            D.loft("mom_sh", [[(s * 0.172 + 0.066 * S(PI * j / 12) * C(a), 0.004 + 0.064 * S(PI * j / 12) * S(a), g.zs - 0.050 - 0.060 * C(PI * j / 12)) for a in [2 * PI * i / 32 for i in range(32)]] for j in range(1, 12)], m["sweat"], g.root)
        D.loft("mom_roll", [[(C(a) * q, 0.006 + S(a) * q * 0.95, z) for a in [2 * PI * i / 64 for i in range(64)]] for q, z in ((0.086, 1.262), (0.098, 1.286), (0.095, 1.304), (0.084, 1.330), (0.080, 1.362), (0.074, 1.372), (0.070, 1.360), (0.072, 1.310))], m["sweat"], g.root, cap=False)
        self.eye = V3((0, 0, 1.5))
        self.hide()

    def hide(self):
        self.g.hide()
        self.h.root.matrix_world = FAR

    def objs(self):
        return self.g.parts() + [o for o in fam(self.h.root) if o.type != "EMPTY"]

    def pose(self, M, face=None, **kw):
        self.g.pose(M, **kw)
        self.h.root.matrix_world = self.g.T @ tr(self.at)
        self.h.set(**dict(dict(nod=0.0, lids=0.8, smile=0.0), **(face or {})))
        bpy.context.view_layer.update()
        self.eye = self.h.head.matrix_world @ V3((0, -0.085, 0.007))


# ---------------------------------------------------------------- me
class Arm:
    """My own arm in striped pyjamas: a boy's hand and a sleeve that reaches back to me. place(M, shoulder); place() takes it away."""
    N_, K_ = 44, 33

    def __init__(self, name, m, s):
        self.s = s
        self.h = X.myhand(name, dict(m, sky=m["boyskin"], nail=m["nnail"], linen=m["pyj"]), s)
        for o in list(self.h.root.children_recursive):
            if o.name.startswith(name + "_sleeve"):
                bpy.data.objects.remove(o)
        n, k = self.N_, self.K_
        self.o = E.solid(name + "_sl", np.zeros((n * (k + 1), 3)), [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n - 1) for i in range(k)], m["pyja"])
        L = self.o.data.uv_layers.new(name="uv")
        idx = np.empty(len(self.o.data.loops), np.int32)
        self.o.data.loops.foreach_get("vertex_index", idx)
        L.data.foreach_set("uv", np.stack([(idx % (k + 1)) / k, (idx // (k + 1)) / n], 1).astype(np.float32).ravel())
        self.root = self.h.root
        self.place()

    def set(self, *a):
        self.h.set(*a)

    def place(self, M=None, sh=None, hint=(0.4, 0.3, -0.8), L=0.27):
        self.h.place(M) if M is not None else self.h.place()
        self.o.hide_render = self.o.hide_viewport = M is None
        if M is None:
            return
        wr, sh = M @ V3((0, 0, -0.058)), V3(sh)
        d = wr - sh
        q = V3(hint) - d * (V3(hint).dot(d) / d.length_squared)
        el = sh + d * 0.5 + q.normalized() * math.sqrt(max(0.0009, L * L - d.length_squared / 4))
        f = D.bez([sh, sh.lerp(el, 0.6), el, el.lerp(wr, 0.5), M @ V3((0, 0, -0.12)), wr], self.N_ - 1)
        a = 2 * PI * np.arange(self.K_ + 1) / self.K_
        side, P = None, []
        for j, p in enumerate(f):
            t = (f[min(j + 1, self.N_ - 1)] - f[max(j - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized() if side else (V3((0, 0, 1)) - t * t.z).normalized()
            b, u = t.cross(side), j / (self.N_ - 1)
            r = np.interp(u, (0, 0.5, 0.85, 0.95, 1), (0.060, 0.050, 0.042, 0.038, 0.0305))
            r = r * (1 + 0.05 * (0.4 + math.exp(-((u - 0.5) / 0.14) ** 2)) * np.sin(u * 46 + 2.0 * np.cos(a)) * min(1, (1 - u) * 9))
            P.append(np.array(p)[None] + r[:, None] * (np.cos(a)[:, None] * np.array(side)[None] + np.sin(a)[:, None] * np.array(b)[None]))
        self.o.data.vertices.foreach_set("co", np.concatenate(P).astype(np.float32).ravel())
        self.o.data.update()

    def objs(self):
        return [o for o in fam(self.root) if o.type in ("MESH", "CURVE")] + [self.o]


class Bein:
    """My own lap and legs on the couch, in pyjamas and wool socks. set(on)."""

    def __init__(self, m, x=0.42):
        r = self.root = H.empty("me_legs")
        for s in (-1, 1):
            P = [V3((x + s * 0.070, 0.10, SEAT + 0.060)), V3((x + s * 0.082, -0.10, SEAT + 0.074)), V3((x + s * 0.090, -0.30, SEAT + 0.062)), V3((x + s * 0.092, -0.375, SEAT + 0.022)), V3((x + s * 0.092, -0.395, SEAT - 0.08)), V3((x + s * 0.090, -0.41, 0.24)), V3((x + s * 0.088, -0.42, 0.13))]
            P = D.bez(P, 60)
            rows, q = [], None
            for i, p in enumerate(P):
                u = i / (len(P) - 1)
                t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
                n = V3((1, 0, 0))
                b = t.cross(n).normalized()
                w = np.interp(u, (0, 0.45, 0.60, 0.80, 1.0), (0.066, 0.058, 0.055, 0.050, 0.054)) * (1 + 0.03 * S(u * 60))
                rows.append([tuple(p + n * w * C(a) * (1 + 0.02 * S(5 * a + 20 * u)) + b * w * S(a)) for a in [2 * PI * j / 48 for j in range(48)]])
            D.loft("me_leg", rows, m["pyj"], r, cap=True)
            D.tube("me_sockl", [V3((x + s * 0.088, -0.42, 0.20)), V3((x + s * 0.088, -0.42, 0.12)), V3((x + s * 0.088, -0.425, 0.075))], 0.040, m["sock"], r)
            D.loft("me_sock", [[(x + s * (0.088 + 0.012 * v) + w * C(a), -0.385 - 0.205 * v, 0.040 + h_ * S(a)) for a in [2 * PI * j / 32 for j in range(32)]] for v, w, h_ in ((0.0, 0.012, 0.010), (0.04, 0.030, 0.032), (0.25, 0.036, 0.040), (0.55, 0.039, 0.036), (0.80, 0.041, 0.030), (0.95, 0.032, 0.022), (1.0, 0.010, 0.008))], m["sock"], r, cap=True)
        TI._loft("me_top", TI.fine([(SEAT + z, w, d, y) for z, w, d, y in ((-0.005, 0.176, 0.150, 0.170), (0.080, 0.182, 0.158, 0.164), (0.150, 0.178, 0.152, 0.168), (0.230, 0.164, 0.128, 0.186),
                                    (0.310, 0.156, 0.112, 0.208), (0.370, 0.150, 0.100, 0.228))], 5), m["pyj"], r, 72, 0.90, 0.06, 3).location.x = x    # my pyjama top: without it the legs begin in the air
        self.all = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, on=True, top=True):
        """top: only when I look down at myself. Seen from the room it would be a shirt without a head."""
        show(self.all, on)
        show([o for o in self.all if o.name.startswith("me_top")], on and top)


# ---------------------------------------------------------------- crumbs of snow from a boot
class Klumper:
    """Snow from the tread of two boots on the mat (print), and the crumbs that fall when he stamps (all)."""

    def __init__(self, m, at, name="v_kl", seed=4, n=34):
        r = random.Random(seed)
        self.root = H.empty(name)
        self.root.matrix_world = tr(at)

        def tread(x, y, n_):
            """Packed snow keeps the shape of the grooves it came out of: bars across, a gap in the middle, half of it gone."""
            q = np.where(y < 0, -1.0, 1.0)
            u, v = x + 0.012 * q, np.abs(y) - 0.112 - 0.10 * np.where(y < 0, x + 0.012, x - 0.012) * 0.6
            hw = np.interp(u, (-0.150, -0.143, -0.120, -0.085, -0.040, 0.010, 0.075, 0.115, 0.138, 0.146), (0.0, 0.020, 0.034, 0.036, 0.029, 0.034, 0.047, 0.043, 0.026, 0.0))
            sole = np.clip((hw - np.abs(v)) / 0.007, -1, 1)
            bar = 0.5 + 0.5 * np.cos(2 * PI * (u + 0.55 * np.abs(v)) / 0.036)
            return np.minimum(sole, 1.25 * bar + 0.02 + 0.9 * (np.abs(np.abs(v) - 0.018) < 0.006)) + 2.1 * n_ - 0.16
        self.print = crust(name + "_p", m["sno"], self.root, None, (-0.19, 0.19), (-0.20, 0.20), tread, 0.0115, 3, 0.0021, 34.0)
        self.crumbs = []
        for i in range(n):
            x, y = r.uniform(-0.23, 0.24), (1 if i % 2 else -1) * 0.112 + r.gauss(0, 0.062)
            b = r.uniform(0.0032, 0.0085) * (1.4 if r.random() < 0.12 else 1)
            self.crumbs.append(CN.heap(name + "h", m["sno"], self.root, (x, max(-0.25, min(0.25, y)), 0.0), (b * r.uniform(0.8, 1.3), b * r.uniform(0.8, 1.3), b * r.uniform(0.6, 0.9)), 60 + i))
        self.all = self.crumbs + [self.print]

    def set(self, on=True):
        show(self.all, on)


# ---------------------------------------------------------------- outside
def yz(x, y):
    """Height of the snow: the yard, the banks the plow has thrown up, the road, the slope down to the water."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.abs(x - RX)
    z = YARD + 0.10 * V.nz(x.ravel() * 0.35, y.ravel() * 0.35, 1.0, 4).reshape(x.shape) * np.clip((XO - 2.0 - x) / 2, 0, 1)
    bank = 0.95 * np.exp(-((d - 3.05) / 0.62) ** 2) * (1 + 0.22 * V.nz(x.ravel() * 0.2, y.ravel() * 1.1, 1.0, 9).reshape(x.shape))
    road = np.clip((2.75 - d) / 0.45, 0, 1)
    z = z * (1 - road) + (YARD - 0.10) * road + bank
    down = np.clip((RX - 6 - x) / 26, 0, 1)
    return z - 7.5 * down ** 1.5


class Gard:
    """The house from outside, the snow, the road, the wood, the water and the mountains."""

    def __init__(self, m, rng):
        self.m, r = m, H.empty("g_root")
        self.root = r
        xs = np.concatenate([np.linspace(XO, -13, 60), np.linspace(-13.1, -20, 90), np.linspace(-20.3, -52, 50)])
        ys = np.concatenate([np.linspace(-90, -24, 60), np.linspace(-23.6, 23.6, 190), np.linspace(24, 90, 60)])
        X_, Y_ = np.meshgrid(xs, ys)
        Z_ = yz(X_, Y_)
        nx, ny = len(xs), len(ys)
        i = np.arange(nx * ny).reshape(ny, nx)
        F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        E.solid("g_snow", np.stack([X_.ravel(), Y_.ravel(), Z_.ravel()], 1), F.tolist(), m["snoy"], r, True)
        for s in (-1, 1):                                       # beside and behind the house
            Q.plane("g_side", XO - 0.02, 40, *((-90, Y0 - 0.35) if s < 0 else (Y1 + 0.35, 90)), YARD, m["snoy"], 2, 2, r)
        Q.plane("g_water", -900, -50, -900, 900, -7.7, m["fjord"], 2, 2, r)
        q = np.random.default_rng(6)
        for k, (d, h0, hh) in enumerate(((420, 40, 110), (640, 70, 190))):
            y = np.linspace(-900, 900, 260)
            z = h0 + hh * np.abs(V.nz(y / 210 + 7 * k, 0 * y, 1.0, 11 + k)) + 14 * V.nz(y / 40, 0 * y, 1.0, 5 + k)
            v = np.concatenate([np.stack([0 * y - d, y, 0 * y - 9], 1), np.stack([0 * y - d - 60, y, z], 1)])
            n = len(y)
            mm = BI.air(D.mat(f"g_mt{k}", (0.12, 0.16, 0.22) if k else (0.050, 0.070, 0.100), 1.0), 0.0012, 0.80)
            E.solid("g_mount", v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mm, r, False)
        # the front of the house: boards, trim, roof with snow on it
        door, win = (DY - DW / 2, DY + DW / 2, 0.0, DH), (WY0, WY1, WZ0, WZ1)
        planks("g_wall", XO - 0.012, "y", cuts(Y0 - 0.30, Y1 + 0.30, YARD - 0.1, 2.66, (door, win), 0.150), m["house_"], r, 0.024, 0.006)
        T = m["trim"]
        for y in (DY - DW / 2 - 0.055, DY + DW / 2 + 0.055):
            bx("g_trim", (XO - 0.036, y, 1.05), (0.030, 0.110, 2.22), T, r, 0.005)
        bx("g_trim", (XO - 0.040, DY, DH + 0.06), (0.036, DW + 0.30, 0.12), T, r, 0.005)
        for y in (WY0 - 0.05, WY1 + 0.05):
            bx("g_trim", (XO - 0.036, y, (WZ0 + WZ1) / 2), (0.030, 0.100, WZ1 - WZ0 + 0.2), T, r, 0.005)
        for z in (WZ0 - 0.05, WZ1 + 0.05):
            bx("g_trim", (XO - 0.040, (WY0 + WY1) / 2, z), (0.036, WY1 - WY0 + 0.26, 0.100), T, r, 0.005)
        for y in (Y0 - 0.30, Y1 + 0.30):
            bx("g_corner", (XO - 0.030, y, 1.05), (0.050, 0.16, 3.4), T, r, 0.005)
            bx("g_gable", (-0.4, y, 1.05), (6.9, 0.06, 3.4), m["house_"], r, 0.0)

        def roof(u, v, up=0.0):
            x = XO - 0.65 + 4.6 * v
            return x, Y0 - 0.75 + (Y1 - Y0 + 1.5) * u, 2.42 + 0.62 * (x - XO + 0.65) + up
        o = V.grid("g_roof", 2, 2, lambda u, v: roof(u, v), m["dark_"])
        o.parent = r
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.12
        L = []
        for j in range(14):
            v = j / 13
            L.append((v, 0.30 * (1 - (1 - min(1, v * 6)) ** 2) ** 0.5 + 0.02))
        o = V.grid("g_roofs", 60, 40, lambda u, v: (lambda p: (p[0] - 0.10 * (1 - v) ** 8, p[1], p[2] + 0.10 + 0.34 * np.sqrt(np.clip(1 - (1 - np.clip(v * 9, 0, 1)) ** 2, 0, 1)) * (1 + 0.06 * np.sin(7 * u + 2))))(roof(u, v)), m["snoy"])
        o.parent = r
        bx("g_fascia", (XO - 0.62, (Y0 + Y1) / 2, 2.44), (0.05, Y1 - Y0 + 1.5, 0.20), T, r, 0.006)
        import zemheri as Z_
        q_ = H.empty("g_ice", r)
        q_.matrix_local = tr((XO - 0.66, 0, 0)) @ rot(PI / 2, 4, "Z")
        Z_.icicles("g_icic", m, q_, Y0 - 0.5, Y1 + 0.5, 0.0, 2.36, 46, 4, 0.30)
        self._porch(m, r)
        # the wood on both sides, and across the road
        rg = random.Random(12)
        P1, P2 = [], []
        for _ in range(420):
            x, y = rg.uniform(-46, 14), rg.uniform(-70, 70)
            if RX - 5.5 < x < RX + 5.0 or (-14 < x and -8.0 < y < 8.0) or (x < RX and -13 < y < 13 and rg.random() < 0.94):
                continue
            (P1 if rg.random() < 0.5 else P2).append((x, y, float(yz(min(x, XO - 0.1), y)) - 0.25, rg.uniform(0.62, 1.15), rg.uniform(0, 6.3)))
        import wheat as W
        mm = dict(m, snow=m["snoy"])
        for nm, P, sd in (("g_sp1", P1, 4), ("g_sp2", P2, 9)):
            W.scatter(nm, CN.spruce(random.Random(sd), mm, 9.5, 2.1), P).parent = r
        self.objs = [o for o in fam(r) if o.type not in ("EMPTY",)]
        self.crumbs = None

    def _porch(self, m, r):
        a, b, y0, y1 = XO - 1.65, XO - 0.02, DY - 1.10, DY + 1.10
        KH.boards("g_deck", a, b, y0, y1, -0.02, 0.13, m["house_"], r, None, 4)
        for x in (a + 0.06,):
            for y in (y0 + 0.06, y1 - 0.06):
                bx("g_post", (x, y, 1.05), (0.095, 0.095, 2.50), m["trim"], r, 0.006)
        for y in (y0 + 0.06, y1 - 0.06):
            for z in (0.42, 0.86):
                bx("g_rail", ((a + b) / 2, y, z), (b - a, 0.045, 0.085), m["trim"], r, 0.006)
            for i in range(7):
                bx("g_bal", (a + 0.18 + i * 0.225, y, 0.62), (0.030, 0.030, 0.42), m["trim"], r, 0.004)
            CN.heap("g_railsn", m["snoy"], r, ((a + b) / 2, y, 0.90), (0.78, 0.055, 0.075), 7)
        for i in range(2):
            bx("g_step", (a - 0.16 - 0.30 * i, DY, -0.19 - 0.17 * i), (0.32, 1.30, 0.17), m["house_"], r, 0.008)

        def lie(u, v):                                          # nobody has walked here
            x, y = a - 0.02 + (b - a - 0.02) * u, y0 + 0.02 + (y1 - y0 - 0.04) * v
            e = np.minimum(np.minimum(u, 1 - 0.98 * u) * 9, np.minimum(v, 1 - v) * 14)
            return x, y, -0.018 + 0.052 * np.clip(e, 0, 1) ** 0.5 * (1 + 0.16 * V.nz(x * 1.7, y * 1.7, 1.0, 3)) * (0.45 + 0.55 * np.clip((XO - 0.05 - x) / 0.5, 0, 1))
        self.lie = V.grid("g_lie", 120, 150, lie, m["snoy"])
        self.lie.parent = r
        self.lie0 = np.array([tuple(v.co) for v in self.lie.data.vertices])
        for i in range(2):
            o = V.grid("g_stsn", 40, 30, (lambda u, v, i=i: (a - 0.32 - 0.30 * i + 0.32 * u, DY - 0.64 + 1.28 * v, -0.105 - 0.17 * i + 0.055 * np.clip(np.minimum(np.minimum(u, 1 - u) * 6, np.minimum(v, 1 - v) * 14), 0, 1) ** 0.5)), m["snoy"])
            o.parent = r
        bx("g_mat", (XO - 0.36, DY, 0.014), (0.46, 0.78, 0.02), m["mat_"], r, 0.004)

    def tread(self, steps=()):
        """Boot prints in the snow on the porch: (x, y, turn). None: untouched."""
        P = self.lie0.copy()
        for x, y, a in steps:
            u, v = P[:, 0] - x, P[:, 1] - y
            lx, ly = u * C(a) + v * S(a), -u * S(a) + v * C(a)
            wd = 0.052 + 0.010 * np.cos(lx * 14)
            d = np.maximum(np.abs(lx) / 0.155, np.abs(ly) / wd)
            k = np.clip((1.12 - d) / 0.18, 0, 1)
            P[:, 2] = np.where(k > 0, np.minimum(P[:, 2], P[:, 2] * (1 - k) + (-0.010 + 0.004 * np.sin(lx * 130)) * k), P[:, 2]) + 0.010 * np.exp(-((d - 1.28) / 0.14) ** 2)
        self.lie.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.lie.data.update()

    def set(self, on=True):
        show(self.objs, on)


class Plog:
    """Dad's plow: a truck with a blade, one orange light turning on its roof, and the snow it throws. set(y, t, on): it drives along +Y."""

    def __init__(self, m, sc):
        nm = N.mats()
        nm["cream"] = Q.gloss(D.mat("p_blue", (0.040, 0.085, 0.150), 0.4, (0.034, 0.072, 0.128), 5, 0.04), 0.35, 0.5)
        self.t = N.Pickup(nm, sc)
        r = self.root = self.t.root
        self.bl = H.empty("p_blade", r)
        self.bl.matrix_local = tr((0, 3.22, 0.50)) @ rot(-0.36, 4, "Z")
        o = V.grid("p_bl", 40, 16, lambda u, v: ((u * 2 - 1) * 1.55, 0.13 * np.cos((v - 0.45) * 2.3) - 0.10 + 0.05 * u, -0.42 + 0.92 * v), m["steel"])
        o.parent = self.bl
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.03
        bx("p_edge", (0, 0.02, -0.43), (3.10, 0.05, 0.07), m["stove"], self.bl, 0.01)
        for s in (-1, 1):
            D.tube("p_arm", [V3((s * 0.42, 2.55, 0.52)), V3((s * 0.42, 2.85, 0.52)), V3((s * 0.42, 3.12, 0.55))], 0.05, m["stove"], r)
        self.lens, self.lk = V.emit("p_amber", (1.0, 0.36, 0.03), 6.0)
        lathe("p_dome", [(0.001, 0.17), (0.040, 0.166), (0.070, 0.145), (0.082, 0.10), (0.084, 0.0), (0.001, 0.0)], self.lens, r, (0, -0.10, 1.93))
        lathe("p_domeb", [(0.001, 0.0), (0.10, 0.0), (0.10, 0.045), (0.001, 0.045)], m["stove"], r, (0, -0.10, 1.888))
        self.sp = []
        for k in range(2):
            l_ = bpy.data.lights.new(f"p_turn{k}", "SPOT")
            l_.spot_size, l_.spot_blend, l_.shadow_soft_size, l_.color, l_.energy = math.radians(66), 0.9, 0.12, (1.0, 0.36, 0.03), 0
            o = bpy.data.objects.new(f"p_turn{k}", l_)
            sc.collection.objects.link(o)
            o.visible_glossy = False
            self.sp.append(o)
        self.halo = BZ.HU.halo("p_halo", (1.0, 0.36, 0.03)) if hasattr(BZ, "HU") else None
        self.fl = E.Puffs("p_spray", 26, 0.9)
        me, _ = V.emit("p_fleck", (0.75, 0.86, 1.0), 0.42)
        self.sk = E.Specks("p_flecks", 700, me, 0.0105, 3, 0.9)
        self.rnd = np.random.default_rng(4).random((700, 5))
        self.on = False

    def set(self, y=None, t=0.0, cam=(0, 0, 0), x=RX, z=YARD - 0.08, turn=0.0, spray=1.0, k=1.0):
        if y is None:
            self.t.root.matrix_world = FAR
            self.t.lights(0.0)
            for o in self.sp:
                o.data.energy = 0
            self.fl.hide(), self.sk.set(None)
            if self.halo:
                self.halo((0, 0, -300), (0, 0, 0), 0.01, 0.0)
            return
        M = tr((x, y, z)) @ rot(turn, 4, "Z")
        self.t.root.matrix_world = M
        self.t.lights(0.55 * k, 0.0, 0.0, 1.0, 0.45)
        a = 2 * PI * 0.92 * t
        p = M @ V3((0, -0.10, 2.06))
        for i, o in enumerate(self.sp):
            d = V3((C(a + PI * i), S(a + PI * i), -0.12))
            o.matrix_world = tr(p) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4()
            o.data.energy = 5200 * k
        c = (V3(cam) - p).normalized()
        f = max(abs(c.x * C(a) + c.y * S(a)), 0) ** 6
        self.lk.inputs["Emission Strength"].default_value = (2.4 + 9 * f) * k
        if self.halo:
            self.halo(p, cam, 0.9 + 0.9 * f, (0.10 + 0.55 * f) * k)
        R = self.rnd
        for i in range(26):                                     # the wave of snow off the right end of the blade
            q = (t * 1.35 + i / 26) % 1.0
            w = R[i]
            at = M @ V3((1.35 + 2.7 * q + 0.3 * w[0], 3.1 - 2.6 * q + 0.4 * w[1], 0.15 + 1.35 * q * (1 - 0.72 * q) * (0.8 + 0.5 * w[2])))
            self.fl.set(i, at, cam, 0.30 + 0.85 * q, 0.30 * spray * S(PI * min(1, q * 1.05)) ** 0.8, (0.52, 0.64, 0.82), 0.0)
        q = (t * 1.5 + R[:, 0]) % 1.0
        P = np.stack([1.4 + 3.0 * q + 0.5 * R[:, 1], 3.1 - 2.4 * q + 0.6 * R[:, 2], 0.1 + 2.3 * q * (1 - 0.86 * q) * (0.4 + 0.9 * R[:, 3])], 1)
        P = np.array([tuple(M @ V3(v)) for v in P])
        P[np.linalg.norm(P - np.array(tuple(cam)), axis=1) < 3.4] = (0, 0, -300)       # a square is a square, close to the lens
        self.sk.set(P, 0.0) if spray > 0.05 else self.sk.set(None)

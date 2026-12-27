"""EP101: the arcade. One long room: the street door at y = +6.4, the game with no name at the far end (y = GY), looking back at the door. Metres.
Green is the light of the game, and of whoever is playing it. Nothing else in here is green."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3

import barbe as A
import bazyl as BZL
import belle as BL
import bengal as B
import birch as BI
import biscuit as BC
import breizh as BZ
import car as K
import detail as D
import eire as E
import gott as GT
import gumnut as GN
import hag as H
import marche as MC
import outback as OB
import salar as SA
import savon as SV
import skogs as SK
import station as Q
import tangren as TG
import varde as VD
import village as V
import vitrine as VI

PI, S, C = math.pi, math.sin, math.cos
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
FAR = tr((0, 0, -300))
RX, Y0, Y1, RZ = 3.10, -6.60, 6.40, 3.00                        # half the width of the room, its back wall, its street door, its ceiling
GY = -5.35                                                      # where the game stands
PW, PH = 72, 96                                                 # the pixels of the game
SW, SH = 0.372, 0.496                                           # its glass
TILT = math.atan2(0.165, 0.470)
SC = V3((0.0, -0.150, 1.262))                                   # middle of a screen in the frame of its cabinet (front = -y)


# ---------------------------------------------------------------- materials
def _tile(name, x0, y0, x1, y1, e=0.0, rough=0.3):
    """A piece of the picture with all our games on it (x, y in parts of the picture, y from the top), as uv: returns (material, uv corners)."""
    return name, ((x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0)), e, rough


def lit_picture(name, file, e):
    """A picture that glows."""
    m = SV.picture(name, file, "uv", 1.0, 0.25, False, 0.0)
    nt = m.node_tree
    p = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
    im = next(q for q in nt.nodes if q.type == "TEX_IMAGE")
    nt.links.new(im.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = e
    return m


def phosphor(name="ar_pix"):
    """What the game draws with: attribute lit, 0 dark .. 1 bright."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, link = nt.nodes.new, nt.links.new
    for q in list(nt.nodes):
        nt.nodes.remove(q)
    out, em, at, cr, st = N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission"), N("ShaderNodeAttribute"), N("ShaderNodeValToRGB"), N("ShaderNodeMath")
    at.attribute_name = "lit"
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.0008, 0.0100, 0.0030, 1)
    e[1].position, e[1].color = 1.0, (0.360, 1.0, 0.420, 1)
    q = e.new(0.55)
    q.color = (0.020, 0.480, 0.085, 1)
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = 1.6
    val = N("ShaderNodeValue")
    val.outputs[0].default_value = 1.6
    link(at.outputs["Fac"], cr.inputs["Fac"]), link(cr.outputs["Color"], em.inputs["Color"]), link(val.outputs[0], em.inputs["Strength"]), link(em.outputs[0], out.inputs["Surface"])
    nt.nodes.remove(st)
    return m, val.outputs[0]


def mats():
    m = TG.moremats(BC.mats())
    n, g, met = D.mat, Q.gloss, BI._metal
    m["ar_pix"], m["_pix"] = phosphor()
    m["ar_glass"] = g(n("ar_glass", (0.0012, 0.0060, 0.0024), 0.12), 0.06, 0.5)
    m["ar_black"] = g(n("ar_black", (0.0080, 0.0078, 0.0090), 0.42, (0.0060, 0.0060, 0.0070), 60, 0.06), 0.34, 0.45)
    m["ar_blackg"] = g(n("ar_blackg", (0.0050, 0.0050, 0.0060), 0.14), 0.09, 0.55)
    m["ar_bez"], m["ar_trim"] = g(n("ar_bez", (0.014, 0.013, 0.016), 0.4), 0.30, 0.4), g(n("ar_trim", (0.030, 0.028, 0.030), 0.5), 0.35, 0.4)
    m["ar_art"], m["ar_scr"] = lit_picture("ar_art", "arcade_games.jpg", 1.5), lit_picture("ar_scr", "arcade_games.jpg", 1.7)
    m["ar_carpet"] = SV.picture("ar_carpet", "arcade_carpet.jpg", "object", 2.0, 0.95, False, 0.0)
    for q in m["ar_carpet"].node_tree.nodes:
        if q.type == "TEX_IMAGE":
            q.extension = "REPEAT"
    m["ar_note"] = SV.picture("ar_note", "arcade_note.jpg", "uv", 1.0, 0.8, False, 0.0)
    for i, c in enumerate(((0.300, 0.060, 0.030), (0.040, 0.060, 0.240), (0.330, 0.150, 0.020), (0.150, 0.030, 0.190), (0.280, 0.035, 0.100))):
        m[f"ar_side{i}"] = g(n(f"ar_side{i}", c, 0.45, tuple(0.85 * q for q in c), 30, 0.05), 0.35, 0.4)
    m["ar_wall"], m["ar_wall2"] = n("ar_wall", (0.082, 0.050, 0.130), 0.9, (0.066, 0.040, 0.108), 5, 0.12), n("ar_wall2", (0.020, 0.016, 0.040), 0.8, (0.016, 0.012, 0.032), 9, 0.1)
    m["ar_ceil"], m["ar_frame"] = n("ar_ceil", (0.030, 0.024, 0.044), 0.9, (0.024, 0.020, 0.036), 3, 0.2), met(n("ar_frame", (0.300, 0.290, 0.300), 0.35, (0.24, 0.23, 0.24), 60, 0.05), 0.8)
    m["ar_neon"], q = V.emit("ar_neon", (1.0, 0.16, 0.34), 5.0)
    m["_neon"] = q.inputs["Emission Strength"]
    m["ar_neon2"], q = V.emit("ar_neon2", (1.0, 0.42, 0.08), 5.0)
    m["_neon2"] = q.inputs["Emission Strength"]
    m["ar_lampg"], q = V.emit("ar_lampg", (1.0, 0.62, 0.30), 4.0)
    m["_lamp"] = q.inputs["Emission Strength"]
    m["ar_but"], q = V.emit("ar_but", (0.10, 1.0, 0.24), 0.5)
    m["_but"] = q.inputs["Emission Strength"]
    q.inputs["Base Color"].default_value = (0.020, 0.320, 0.060, 1)
    m["ar_btr"], m["ar_bty"], m["ar_btb"], m["ar_btw"] = (g(n("ar_bt" + k, c, 0.25), 0.15, 0.6) for k, c in (("r", (0.620, 0.040, 0.025)), ("y", (0.760, 0.420, 0.020)), ("b", (0.030, 0.090, 0.480)), ("w", (0.700, 0.640, 0.560))))
    m["ar_steel"], m["ar_gold"] = met(n("ar_steel", (0.420, 0.400, 0.390), 0.28, (0.34, 0.33, 0.32), 90, 0.05), 0.9), met(n("ar_gold", (0.640, 0.380, 0.080), 0.28, (0.52, 0.30, 0.06), 80, 0.1), 0.9)
    m["ar_cord"], m["ar_plug"] = n("ar_cord", (0.016, 0.015, 0.016), 0.5), n("ar_plug", (0.022, 0.020, 0.022), 0.45)
    m["ar_sock"], m["ar_dust"] = n("ar_sock", (0.560, 0.500, 0.420), 0.45, (0.500, 0.440, 0.360), 40, 0.05), n("ar_dust", (0.330, 0.300, 0.270), 1.0, (0.260, 0.235, 0.210), 60, 0.6)
    m["ar_night"], q = V.emit("ar_night", (0.10, 0.16, 0.42), 0.5)
    m["_street"], m["_streetc"] = q.inputs["Emission Strength"], q.inputs["Emission Color"]
    m["ar_led"], q = V.emit("ar_led", (0.10, 1.0, 0.25), 5.0)
    m["ar_pcb"] = D.mat("ar_pcb", (0.012, 0.060, 0.030), 0.45)
    m["ar_far"], q = V.emit("ar_far", (1.0, 0.60, 0.28), 2.0)
    m["_far"] = q.inputs["Emission Strength"]
    m["ar_count"], m["ar_wood"] = n("ar_count", (0.300, 0.120, 0.060), 0.6, (0.250, 0.095, 0.048), 12, 0.2), n("ar_wood", (0.340, 0.185, 0.080), 0.6, (0.270, 0.140, 0.060), 9, 0.2)
    # what people wear
    k = lambda nm, c, sc=260: n(nm, c, 0.92, tuple(0.82 * q for q in c), sc, 0.22)    # noqa: E731
    m["ar_hood"], m["ar_hoodd"], m["ar_pack"], m["ar_packd"] = k("ar_hood", (0.640, 0.175, 0.030)), k("ar_hoodd", (0.500, 0.130, 0.024)), k("ar_pack", (0.700, 0.440, 0.050), 180), k("ar_packd", (0.110, 0.080, 0.060), 180)
    m["ar_plum"], m["ar_plumd"], m["ar_rust"], m["ar_rustd"] = k("ar_plum", (0.170, 0.055, 0.150)), k("ar_plumd", (0.120, 0.038, 0.105)), k("ar_rust", (0.420, 0.070, 0.045)), k("ar_rustd", (0.320, 0.052, 0.034))
    m["ar_navy"], m["ar_navyd"], m["ar_cordu"] = k("ar_navy", (0.050, 0.070, 0.180)), k("ar_navyd", (0.036, 0.050, 0.130)), k("ar_cordu", (0.190, 0.120, 0.070))
    m["ar_gray"], m["ar_grayd"], m["ar_grayt"] = k("ar_gray", (0.150, 0.152, 0.162), 420), k("ar_grayd", (0.105, 0.106, 0.114), 420), k("ar_grayt", (0.055, 0.054, 0.056), 420)
    m["ar_paper"], m["ar_leath"] = n("ar_paper", (0.700, 0.640, 0.520), 0.9), n("ar_leath", (0.060, 0.034, 0.022), 0.6, (0.045, 0.026, 0.017), 60, 0.3)
    return m


# ---------------------------------------------------------------- what the game shows
_F = {"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110", "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
      "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000", "G": "01110 10001 10000 10111 10001 10001 01110", "H": "10001 10001 10001 11111 10001 10001 10001",
      "I": "01110 00100 00100 00100 00100 00100 01110", "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
      "N": "10001 11001 10101 10011 10001 10001 10001", "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
      "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
      "W": "10001 10001 10001 10101 10101 11011 10001", "Y": "10001 10001 01010 00100 00100 00100 00100", "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
      "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110", "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
      "7": "11111 00001 00010 00100 01000 01000 01000", "9": "01110 10001 10001 01111 00001 00001 01110", "?": "01110 10001 00001 00110 00100 00000 00100", ".": "00000 00000 00000 00000 00000 01100 01100", "!": "00100 00100 00100 00100 00100 00000 00100", " ": "00000 " * 7}
_G = {k: np.array([[int(c) for c in r] for r in v.split()], np.float32) for k, v in _F.items()}


def stamp(P, x, y, G, g=1.0):
    """Puts a small picture (rows of 0..1, nan or < 0 = leave it) on the big one."""
    h, w = G.shape
    x, y = int(round(x)), int(round(y))
    a, b, c, d = max(0, -x), max(0, -y), min(w, PW - x), min(h, PH - y)
    if c > a and d > b:
        q = G[b:d, a:c]
        t = P[y + b:y + d, x + a:x + c]
        t[q >= 0] = q[q >= 0] * g


def write(P, s, y, g=1.0, x=None, k=1):
    """One line of letters, k times as big, in the middle if no x is given."""
    w = (6 * len(s) - 1) * k
    x = (PW - w) // 2 if x is None else x
    for i, c in enumerate(s):
        G = np.kron(_G[c], np.ones((k, k), np.float32))
        stamp(P, x + 6 * k * i, y, np.where(G > 0, G, -1), g)


def _spr(s, dark=0.10):
    v = {".": -1.0, "#": 1.0, "o": 0.62, "-": 0.34, "k": dark}
    return np.array([[v[c] for c in r] for r in s.split()], np.float32)


KID = {q: _spr(s) for q, s in dict(                             # me, with a backpack, going right
    a="...###... ..#####.. ..##ok#.. ..#oook.. ...oo.... oo.##.... ooo###... ooo##o... ooo##o... .oo###... ...###... ...#.#... ..##.#... ..#..##.. ..##.##..",
    b="...###... ..#####.. ..##ok#.. ..#oook.. ...oo.... oo.##.... ooo###... ooo#o#... ooo#o#... .oo###... ...###... ...##.... ...##.... ...##.... ...###...",
    stand="...###... ..#####.. ..##ok#.. ..#oook.. ...oo.... oo.##.... ooo###... ooo#o#... ooo#o#... .oo#o#... ...###... ...#.#... ...#.#... ...#.#... ...####..",
    hand="...###..o ..#####.o ..##ok#.# ..#oook.# ...oo..## oo.##.##. ooo####.. ooo###... ooo###... .oo###... ...###... ...#.#... ...#.#... ...#.#... ...####..").items()}
FACE = _spr(".....#######..... ...###########... ..#############.. .###############. .###ooooooooo###. .##ooooooooooo##. .#ooooooooooooo#. .#oo##ooooo##oo#. .#o#kk#ooo#kk#o#. .#o#kk#ooo#kk#o#. .#oo##ooooo##oo#. ..ooooo---ooooo.. "
            "..ooooooooooooo.. ...oook###kooo... ....ooo---ooo.... ......ooooo...... ...###ooooo###... .######ooo######.")
CAB = _spr("####### #ooooo# ####### ##kkkk. ##k--k. ##k--k. ##kkkk. ######. ####### ######. ######. ######. ######. ######. ######. ######.")
NEW = _spr("ooooooo okkkkko ooooooo okkkkko ok###ko ok###ko ok###ko okkkkko ooooooo okkkkk. okkkkk. okkkkk. okkkkk. okkkkk. okkkkk. ooooooo")


def blank(g=0.045):
    P = np.full((PH, PW), g, np.float32)
    P[::2] *= 0.7
    return P


def arcade(t, x, pose="walk", glow=1.0, hud=None, seen=0.0):
    """Our arcade as the game sees it, from the side. x: where I am (0 at the machine .. 1 at the right edge). hud: a line on top."""
    P = blank()
    P[68:71] = 0.55                                             # the floor
    for i in range(12):
        stamp(P, 6 * i + (0 if i % 2 else 3), 73 + 6 * (i % 3), np.array([[0.22, 0.22, 0.22]], np.float32))
    P[14:16] = 0.34                                             # the ceiling, and three lamps
    for i in range(3):
        stamp(P, 14 + 20 * i, 16, _spr("..#.. ..#.. .###. #####"), 0.55)
    for i in range(5):                                          # the others: quite dim
        stamp(P, 22 + 10 * i, 52, CAB, 0.34)
    stamp(P, 3, 46, np.kron(NEW, np.ones((1, 1), np.float32)), 0.9 * glow)
    P[62:68, 3:10] = np.maximum(P[62:68, 3:10], 0.10)
    sx = 9 + x * 58
    if pose == "walk":
        G = KID["a" if int(t * 5.5) % 2 == 0 else "b"]
    elif pose == "face":
        G = KID["stand"][:, ::-1]
    else:
        G = KID[pose]
    G = np.kron(G, np.ones((1, 1), np.float32))
    stamp(P, sx, 68 - G.shape[0], G, 1.0)
    if hud:
        write(P, hud, 4, 0.9)
    return P


def frame(P, g=0.6):
    P[2, 2:-2] = P[-3, 2:-2] = P[2:-2, 2] = P[2:-2, -3] = g


class Screen:
    """A grid of small lamps behind dark glass. set(matrix of the cabinet, picture)"""

    def __init__(self, m, nm="ar_screen", w=SW, h=SH):
        self.w, self.h = w, h
        dx, dy = w / PW, h / PH
        j, i = np.mgrid[0:PH, 0:PW]
        cx, cz = (i.ravel() + 0.5) * dx - w / 2, h / 2 - (j.ravel() + 0.5) * dy
        a, b = dx * 0.44, dy * 0.40
        V_ = np.stack([np.stack([cx + sx * a, np.zeros_like(cx), cz + sz * b], -1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3)
        # a tube is not flat
        r2 = (V_[:, 0] / (w / 2)) ** 2 + (V_[:, 2] / (h / 2)) ** 2
        V_[:, 1] = -0.0016 + 0.0075 * r2 * 0.5
        me = bpy.data.meshes.new(nm)
        n = PW * PH
        me.vertices.add(4 * n), me.loops.add(4 * n), me.polygons.add(n)
        me.vertices.foreach_set("co", V_.astype(np.float32).ravel())
        me.loops.foreach_set("vertex_index", np.arange(4 * n, dtype=np.int32))
        me.polygons.foreach_set("loop_start", np.arange(0, 4 * n, 4, dtype=np.int32))
        me.update(calc_edges=True)
        me.attributes.new("lit", "FLOAT", "POINT")
        me.materials.append(m["ar_pix"])
        o = self.o = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(o)
        f = lambda u, v: ((u - 0.5) * (w + 0.02), 0.0075 * 0.5 * (((u - 0.5) * 2) ** 2 + ((v - 0.5) * 2) ** 2) + 0.0006, (v - 0.5) * (h + 0.02))    # noqa: E731
        self.g = V.grid(nm + "_g", 24, 24, f, m["ar_glass"])
        for q in (self.o, self.g):
            q.visible_shadow = False
        self.P = None
        self.set()

    def set(self, M=None, P=None):
        for q in (self.o, self.g):
            q.hide_render = q.hide_viewport = M is None
            q.matrix_world = FAR if M is None else M
        if M is not None and P is not None:
            a = self.o.data.attributes["lit"].data
            a.foreach_set("value", np.repeat(np.clip(P, 0, 1).astype(np.float32).ravel(), 4))
            self.o.data.update()
            self.o.update_tag()


def on_screen(M):
    """The matrix of a screen in a cabinet that stands at M."""
    return M @ tr(SC) @ rot(-TILT, 4, "X")


# ---------------------------------------------------------------- cabinets
SIDE = ((-0.340, 0.0), (-0.340, 0.800), (-0.470, 0.850), (-0.470, 0.930), (-0.275, 1.005), (-0.075, 1.560), (-0.330, 1.560), (-0.345, 1.780), (0.300, 1.800), (0.345, 1.740), (0.345, 0.0))


def quad(name, P, uv, m, par):
    return BL.sheet(name, [[P[0], P[1]], [P[3], P[2]]], [[uv[0], uv[1]], [uv[3], uv[2]]], m, par)


def cabinet(m, nm, kind, side):
    """One of ours: painted sides, its name in lights. kind 0..7."""
    e = H.empty(nm)
    W_ = 0.335
    for s in (-1, 1):
        OB.prism(nm + "_s", SIDE, s * W_ - 0.011, s * W_ + 0.011, m[f"ar_side{side}"], e, 0.004)
    rail = [V3((0, y - 0.004 * (y < 0), z)) for y, z in SIDE]
    for s in (-1, 1):                                           # the soft edge round the sides
        E.tubes(nm + "_t", [[V3((s * W_, p.y, p.z)) for p in rail]], 0.0125, m["ar_trim"], e, 8)
    bx(nm + "_f", (0, -0.310, 0.405), (0.648, 0.020, 0.790), m["ar_black"], e, 0.002), bx(nm + "_b", (0, 0.330, 0.88), (0.648, 0.016, 1.74), m["ar_black"], e, 0.002), bx(nm + "_p", (0, 0.0, 1.785), (0.648, 0.60, 0.016), m["ar_black"], e, 0.002)
    OB.prism(nm + "_cp", ((-0.455, 0.845), (-0.462, 0.922), (-0.268, 0.998), (-0.268, 0.845)), -0.324, 0.324, m["ar_bez"], e, 0.003)
    M_ = tr(SC) @ rot(-TILT, 4, "X")
    for x, z, w, h in ((-0.262, 0, 0.140, 0.60), (0.262, 0, 0.140, 0.60), (0, 0.275, 0.40, 0.052), (0, -0.275, 0.40, 0.052)):
        o = bx(nm + "_z", (0, 0, 0), (w, 0.014, h), m["ar_bez"], e, 0.003)
        o.matrix_local = M_ @ tr((x, 0.004, z))
    if kind is not None:
        u, v = (kind % 4) / 4, 0.5 + (kind // 4) / 4
        P = [M_ @ V3((sx * SW / 2 * 1.04, 0.006, sz * SH / 2 * 1.04)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        quad(nm + "_scr", [tuple(p) for p in P], ((u, 0.75 - (v - 0.5)), (u + 0.25, 0.75 - (v - 0.5)), (u + 0.25, 1.0 - v), (u, 1.0 - v)), m["ar_scr"], e)
        u, v = (kind % 2) / 2, (kind // 2) / 8
        z = lambda q: -0.334 - 0.012 * q    # noqa: E731
        quad(nm + "_mq", [(-0.318, z(0), 1.578), (0.318, z(0), 1.578), (0.318, z(1), 1.762), (-0.318, z(1), 1.762)], ((u, 1 - v - 0.125), (u + 0.5, 1 - v - 0.125), (u + 0.5, 1 - v), (u, 1 - v)), m["ar_art"], e)
        bx(nm + "_cd", (0, -0.324, 0.46), (0.230, 0.014, 0.300), m["ar_steel"], e, 0.004)      # two slots for coins
        for s in (-1, 1):
            bx(nm + "_cs", (s * 0.055, -0.333, 0.53), (0.044, 0.008, 0.070), m["ar_btr"], e, 0.002), bx(nm + "_cl", (s * 0.055, -0.338, 0.535), (0.005, 0.004, 0.034), m["ar_black"], e, 0.0)
    else:
        bx(nm + "_mq", (0, -0.336, 1.670), (0.640, 0.020, 0.196), m["ar_blackg"], e, 0.003)      # no name
    X = Matrix.LocRotScale(V3((0, -0.365, 0.968)), None, None) @ rot(math.atan2(0.076, 0.194), 4, "X")
    st = lathe(nm + "_st", [(0.0001, 0.0), (0.026, 0.0), (0.020, 0.006), (0.006, 0.010), (0.006, 0.060), (0.0001, 0.060)], m["ar_steel"], e, (0, 0, 0), 24)
    st.matrix_local = X @ tr((-0.165, 0, 0))
    b = SA.BY_ball(nm + "_ball", 0.0205, m["ar_btr" if kind is not None else "ar_black"], e, 24, 16)
    b.matrix_local = X @ tr((-0.165, 0, 0.072))
    L = []
    for i in range(3 if kind is not None else 1):
        q = lathe(nm + "_bt", [(0.0001, 0.0125), (0.0135, 0.0115), (0.0165, 0.007), (0.0165, 0.0), (0.0215, 0.0), (0.0215, -0.004), (0.0001, -0.004)][::-1], m[("ar_btr", "ar_bty", "ar_btb")[(i + side) % 3] if kind is not None else "ar_but"], e, (0, 0, 0), 28)
        q.matrix_local = X @ tr((0.085 + 0.062 * i, 0.012 * (i % 2), 0.0005))
        L.append(q)
    e["b"] = L[0].name
    return e


class Game:
    """The one that has no name. set(M, picture, door 0..1, press 0..1, power, cord)"""

    def __init__(self, m):
        self.m = m
        e = self.e = cabinet(m, "ar_game", None, 0)
        for o in fam(e):                                        # black, all of it
            if o.type in ("MESH", "CURVE") and o.name.startswith(("ar_game_s", "ar_game_t")) and not o.name.startswith("ar_game_st"):
                o.data.materials[0] = m["ar_black"]
            if o.name.startswith("ar_game_b") and not o.name.startswith(("ar_game_bt", "ar_game_ba")):
                back = o
        bpy.data.objects.remove(back)
        self.but = bpy.data.objects[e["b"]]
        self.b0 = self.but.matrix_basis.copy()
        self.hin = H.empty("ar_ghin", e)                        # its back: a door
        self.hin.location = (0.324, 0.334, 0.0)
        bx("ar_gdoor", (-0.324, 0.0, 0.88), (0.640, 0.016, 1.735), m["ar_black"], self.hin, 0.003)
        for z in (1.45, 1.50, 1.55):
            bx("ar_gvent", (-0.324, 0.010, z), (0.30, 0.004, 0.012), m["ar_glass"], self.hin, 0.0)
        bx("ar_pcb", (0, 0.030, 0.84), (0.520, 0.010, 0.92), m["ar_pcb"], e, 0.0)          # what is in it: a board, and something that is awake
        r = np.random.default_rng(101)
        BZ.boxes("ar_chip", [(tr((r.uniform(-0.21, 0.21), 0.043, 0.44 + 0.80 * (i + r.uniform(0, 0.8)) / 22)), (r.choice((0.030, 0.052, 0.086)), 0.016, r.choice((0.016, 0.024)))) for i in range(22)], m["ar_blackg"], e)
        BZ.boxes("ar_chipg", [(tr((-0.235 + 0.0094 * i, 0.037, 0.41)), (0.0048, 0.006, 0.026)) for i in range(51)], m["ar_gold"], e)
        BZ.boxes("ar_led", [(tr((x, 0.044, z)), (0.012, 0.016, 0.012)) for x, z in ((-0.20, 1.27), (-0.17, 1.27), (-0.14, 1.27), (0.19, 1.22), (0.08, 0.70), (-0.06, 0.92))], m["ar_led"], e)
        E.tubes("ar_wire", [[V3((x, 0.05, 1.28)), V3((x + 0.02, 0.10, 1.36)), V3((x * 0.6, 0.08, 1.47)), V3((x * 0.4, 0.0, 1.56))] for x in (-0.08, -0.06, -0.04, 0.10, 0.12)], 0.0035, m["ar_rust"], e, 6)
        bx("ar_gin", (0, -0.292, 0.40), (0.640, 0.006, 0.78), m["ar_wood"], e, 0.0), bx("ar_gin", (0, 0.02, 0.010), (0.640, 0.62, 0.014), m["ar_wood"], e, 0.0)
        for s in (-1, 1):
            bx("ar_gin", (s * 0.3215, 0.03, 0.78), (0.004, 0.60, 1.50), m["ar_wood"], e, 0.0)
        self.s = Screen(m)
        self.li = [BZ.lamp("ar_gl0", "AREA", (0.16, 1.0, 0.30), 0.0, 0.42), BZ.lamp("ar_gl1", "POINT", (0.16, 1.0, 0.30), 0.0, 0.10)]
        for q in self.li:
            q.visible_glossy = False
        self.p = [o for o in fam(e) if o.type != "EMPTY"]
        self.wasd = None
        self.set(None)

    def set(self, M=None, P=None, door=0.0, press=0.0, power=1.0, inside=0.0, light=1.0):
        if self.wasd != (M is not None):
            show(self.p, M is not None)
            self.wasd = M is not None
        self.e.matrix_world = FAR if M is None else M
        self.hin.rotation_euler = (0, 0, -1.85 * door)
        self.but.matrix_basis = self.b0 @ tr((0, 0, -0.0065 * press))
        self.s.set(None if M is None else on_screen(M), P)
        self.m["_pix"].default_value = 1.6 * power
        for q in self.li:
            q.data.energy = 0.0
        if M is not None:
            X = on_screen(M)
            self.li[0].matrix_world = X @ tr((0, -0.03, 0)) @ rot(-PI / 2, 4, "X")
            self.li[0].data.energy = 8.0 * power * light
            self.li[1].matrix_world = M @ tr((0.0, 0.10, 0.75))
            self.li[1].data.energy = 9.0 * inside


# ---------------------------------------------------------------- the room
ROW = [(s, Y0 + 2.10 + 0.86 * i) for s in (-1, 1) for i in range(9)]


class Room:
    """set(on, day 0..1, neon 0..1)"""

    def __init__(self, m):
        self.m = m
        e = self.e = H.empty("ar_room")
        o = Q.plane("ar_floor", -RX, RX, Y0, Y1, 0.0, m["ar_carpet"], 2, 2, e)
        for s in (-1, 1):
            bx("ar_w", (s * (RX + 0.05), (Y0 + Y1) / 2, RZ / 2), (0.10, Y1 - Y0 + 0.2, RZ), m["ar_wall"], e, 0.0), bx("ar_w2", (s * (RX - 0.004), (Y0 + Y1) / 2, 0.42), (0.012, Y1 - Y0, 0.84), m["ar_wall2"], e, 0.0)
        bx("ar_w", (0, Y0 - 0.05, RZ / 2), (2 * RX, 0.10, RZ), m["ar_wall"], e, 0.0)
        bx("ar_c", (0, (Y0 + Y1) / 2, RZ + 0.05), (2 * RX, Y1 - Y0 + 0.2, 0.10), m["ar_ceil"], e, 0.0)
        for i in range(5):                                      # beams
            bx("ar_beam", (0, Y0 + 1.6 + 2.5 * i, RZ - 0.07), (2 * RX, 0.16, 0.14), m["ar_wall2"], e, 0.004)
        # neon along the walls, one pink and one orange line, with a hop in it
        for s in (-1, 1):
            for z, k in ((2.42, "ar_neon"), (2.30, "ar_neon2")):
                L = []
                y = Y0 + 0.4
                while y < Y1 - 0.5:
                    L += [V3((s * (RX - 0.035), y, z)), V3((s * (RX - 0.035), y + 1.9, z)), V3((s * (RX - 0.035), y + 2.05, z + 0.16)), V3((s * (RX - 0.035), y + 2.35, z + 0.16)), V3((s * (RX - 0.035), y + 2.5, z))]
                    y += 2.5
                E.tubes("ar_ne", [L], 0.011, m[k], e, 8)
        # round lamps
        self.lp = []
        for i, (x, y) in enumerate(((0, -4.0), (0, -1.2), (0, 1.6), (0, 4.4))):
            lathe("ar_lp", [(0.0001, 0.0), (0.12, 0.012), (0.155, 0.075), (0.120, 0.135), (0.03, 0.150)], m["ar_lampg"], e, (x, y, RZ - 0.62), 32).visible_shadow = False
            bx("ar_lc", (x, y, RZ - 0.24), (0.008, 0.008, 0.48), m["ar_cord"], e, 0.0)
            q = BZ.lamp(f"ar_ll{i}", "POINT", (1.0, 0.58, 0.30), 0.0, 0.14)
            q.location = (x, y, RZ - 0.56)
            self.lp.append(q)
        self.ne = []
        for s in (-1, 1):
            q = BZ.lamp(f"ar_nl{s}", "AREA", (1.0, 0.22, 0.30), 0.0, 1.0)
            q.data.shape, q.data.size, q.data.size_y = "RECTANGLE", 0.3, 11.0
            q.matrix_world = tr((s * (RX - 0.10), 0.0, 2.36)) @ rot(-s * 1.15, 4, "Y")
            q.visible_glossy = False
            self.ne.append(q)
        # the street door
        self.st = []
        for x, w in ((-2.15, 1.70), (2.15, 1.70), (0.0, 0.0)):
            for a, b, c, d in (((x - w / 2), 1.30, 0.07, 2.60), ((x + w / 2), 1.30, 0.07, 2.60)) if w else ():
                bx("ar_fr", (a, Y1, b), (c, 0.09, d), m["ar_frame"], e, 0.004)
        for z in (0.05, 2.62):
            bx("ar_fr", (0, Y1, z), (2 * RX, 0.09, 0.08), m["ar_frame"], e, 0.004)
        bx("ar_fr", (0, Y1, 2.83), (2 * RX, 0.12, 0.34), m["ar_wall2"], e, 0.0)
        for s in (-1, 1):                                       # two leaves with long handles
            bx("ar_fr", (s * 0.035, Y1, 1.30), (0.05, 0.06, 2.50), m["ar_frame"], e, 0.004), bx("ar_hd", (s * 0.12, Y1 - 0.07, 1.10), (0.026, 0.026, 0.55), m["ar_gold"], e, 0.010)
        # the street: a house front with windows, one lamp
        q = bx("ar_out", (0, Y1 + 9.0, 3.0), (26, 0.1, 9), m["ar_night"], e, 0.0)
        L = [(tr((x, Y1 + 8.9, z)), (0.9, 0.04, 1.2)) for x, z in ((-6.2, 1.6), (-4.1, 1.6), (-1.3, 3.6), (1.2, 1.5), (3.0, 3.7), (5.4, 1.6), (6.9, 3.7), (-3.2, 3.7))]
        q.visible_shadow = False                                # the morning sun comes over it
        BZ.boxes("ar_outw", L, m["ar_far"], e).visible_shadow = False
        bx("ar_pave", (0, Y1 + 4.6, -0.06), (26, 9, 0.10), m["ar_wall2"], e, 0.0)
        # a counter with prizes at the front left, a change machine at the front right
        bx("ar_ct", (-2.45, 4.55, 0.48), (0.62, 2.3, 0.96), m["ar_count"], e, 0.008), bx("ar_ct", (-2.45, 4.55, 0.985), (0.70, 2.4, 0.04), m["ar_wood"], e, 0.006)
        for z in (1.45, 1.95):
            bx("ar_sf", (-RX + 0.16, 4.55, z), (0.30, 2.3, 0.03), m["ar_wood"], e, 0.003)
        g = np.random.default_rng(3)
        for z in (1.465, 1.965):                                # soft animals that nobody ever wins
            for i in range(6):
                k = ("ar_btr", "ar_bty", "ar_plum", "ar_btw", "ar_pack", "ar_rust")[int(g.integers(6))]
                y, r = 3.62 + 0.37 * i, g.uniform(0.095, 0.120)
                b = SA.BY_ball("ar_toy", r, m[k], e, 20, 14)
                b.location, b.scale = (-RX + 0.19, y, z + 0.88 * r), (0.85, 1.0, 0.95)
                hd = SA.BY_ball("ar_toy", 0.72 * r, m[k], e, 20, 14)
                hd.location = (-RX + 0.215, y, z + 2.15 * r)
                for s in (-1, 1):
                    q = SA.BY_ball("ar_toy", 0.27 * r, m[k], e, 12, 8)
                    q.location = (-RX + 0.205, y + s * 0.50 * r, z + 2.80 * r)
                    q = SA.BY_ball("ar_toy", 0.085 * r, m["ar_blackg"], e, 10, 8)
                    q.location = (-RX + 0.215 + 0.66 * r, y + s * 0.26 * r, z + 2.24 * r)
        bx("ar_chg", (RX - 0.24, 4.9, 0.85), (0.44, 0.62, 1.70), m["ar_side2"], e, 0.012), bx("ar_chg", (RX - 0.465, 4.9, 1.05), (0.02, 0.44, 0.50), m["ar_steel"], e, 0.006), bx("ar_chg", (RX - 0.478, 4.9, 1.15), (0.01, 0.16, 0.02), m["ar_black"], e, 0.0)
        # the socket in the back wall; nothing is in it
        self.sock = V3((0.62, Y0 + 0.012, 0.34))
        bx("ar_so", tuple(self.sock), (0.086, 0.014, 0.125), m["ar_sock"], e, 0.005)
        for z in (-0.028, 0.028):
            for x in (-0.012, 0.012):
                bx("ar_so2", tuple(self.sock + V3((x, 0.0068, z + 0.004))), (0.0045, 0.003, 0.016), m["ar_black"], e, 0.0)
            lathe("ar_so3", [(0.0001, 0.0), (0.0042, 0.0)], m["ar_black"], e, (0, 0, 0), 14, False).matrix_local = tr(self.sock + V3((0, 0.0078, z - 0.014))) @ rot(PI / 2, 4, "X")
        self.cab = []
        order = (0, 5, 2, 7, 4, 1, 6, 3, 0, 3, 6, 1, 7, 2, 5, 0, 4, 3)
        for i, (s, y) in enumerate(ROW):
            c = cabinet(m, f"ar_c{i}", order[i], (i * 3 + (s > 0)) % 5)
            c.matrix_world = tr((s * (RX - 0.42), y, 0)) @ rot(s * PI / 2 * -1, 4, "Z")
            c.parent = e
            self.cab.append(c)
        self.p = [o for o in fam(e) if o.type != "EMPTY"]
        self.was = None

    def set(self, on=True, day=0.0, neon=1.0, lamps=1.0):
        if on != self.was:
            show(self.p, on)
            self.was = on
        m = self.m
        m["_neon"].default_value, m["_neon2"].default_value, m["_lamp"].default_value = 5.0 * neon + 0.02, 4.0 * neon + 0.02, 3.6 * lamps + 0.05
        for q in self.lp:
            q.data.energy = 330.0 * lamps if on else 0.0
        for q in self.ne:
            q.data.energy = 150.0 * neon if on else 0.0
        a, b = np.array((0.050, 0.075, 0.210)), np.array((0.95, 0.78, 0.56))
        m["_streetc"].default_value = (*(a + (b - a) * day), 1)
        m["_street"].default_value = 0.55 + 1.6 * day
        m["_far"].default_value = 2.2 * (1 - day) + 0.3 * day


class Plug:
    """The other end of the game. set(points) lays the cord; the plug hangs at the end of it."""

    def __init__(self, m):
        self.t = VI.Tube("ar_cable", m["ar_cord"], 60, 12)
        e = self.e = H.empty("ar_plugg")
        lathe("ar_pg", [(0.0001, -0.002), (0.007, 0.0), (0.012, 0.012), (0.0185, 0.022), (0.0185, 0.046), (0.0001, 0.046)], m["ar_plug"], e, (0, 0, 0), 24)
        for x in (-0.0065, 0.0065):
            bx("ar_pg", (x, 0, 0.055), (0.0016, 0.0065, 0.020), m["ar_gold"], e, 0.0004)
        self.p = [o for o in fam(e) if o.type != "EMPTY"]
        self.set()

    def set(self, P=None):
        show(self.p, P is not None)
        if P is None:
            self.t.set()
            self.e.matrix_world = FAR
            return
        P = [V3(p) for p in P]
        self.t.set(P, [0.0052] * len(P))
        d = (P[-1] - P[-2]).normalized()
        self.e.matrix_world = tr(P[-1]) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()


class Coin:
    def __init__(self, m):
        self.o = lathe("ar_coin", [(0.0001, 0.0), (0.0118, 0.0), (0.0122, 0.0008), (0.0118, 0.0016), (0.0001, 0.0013)], m["ar_gold"], None, (0, 0, 0), 36)
        self.set()

    def set(self, M=None):
        self.o.hide_render = self.o.hide_viewport = M is None
        self.o.matrix_world = FAR if M is None else M


class Notes:
    """A small notebook: its page faces -y when it is held up; and a pencil. set(M, pencil matrix)"""

    def __init__(self, m):
        e = self.e = H.empty("ar_book")
        BL.sheet("ar_page", [[(-0.056, -0.0062, -0.077), (0.056, -0.0062, -0.077)], [(-0.056, -0.0062, 0.077), (0.056, -0.0062, 0.077)]], [[(0, 0), (1, 0)], [(0, 1), (1, 1)]], m["ar_note"], e)
        bx("ar_pgs", (0, 0.0, 0), (0.113, 0.011, 0.155), m["ar_paper"], e, 0.0008), bx("ar_cov", (0, 0.0075, 0), (0.120, 0.004, 0.163), m["ar_leath"], e, 0.0012)
        E.tubes("ar_spi", [[V3((-0.050 + 0.0078 * i, 0.010 * C(a), 0.078 + 0.0085 * S(a))) for a in np.linspace(0, 2 * PI, 13)] for i in range(14)], 0.0009, m["ar_steel"], e, 6)
        p = self.pe = H.empty("ar_pen")                         # the point is the origin, it stands up along +z
        lathe("ar_pn", [(0.0001, 0.0), (0.0008, 0.002), (0.0036, 0.016), (0.0036, 0.150), (0.0001, 0.150)], m["ar_pack"], p, (0, 0, 0), 12), lathe("ar_pt", [(0.0001, -0.0002), (0.0010, 0.0024), (0.0016, 0.0062), (0.0001, 0.0062)], m["ar_black"], p, (0, 0, 0), 10)
        lathe("ar_pe", [(0.0001, 0.150), (0.0038, 0.150), (0.0038, 0.160), (0.0001, 0.162)], m["ar_btr"], p, (0, 0, 0), 12)
        self.p, self.q = [o for o in fam(e) if o.type != "EMPTY"], [o for o in fam(p) if o.type != "EMPTY"]
        self.set()

    def set(self, M=None, N=None):
        show(self.p, M is not None), show(self.q, N is not None)
        self.e.matrix_world, self.pe.matrix_world = FAR if M is None else M, FAR if N is None else N


class Front:
    """The other side of the glass, where you are: a very thin film of the game right in front of the camera. set(camera matrix, lens, picture, k)"""

    def __init__(self, m):
        self.s = Screen(dict(m), "ar_front", 0.2025, 0.36)
        mt, self.v = phosphor("ar_pixf")
        nt = mt.node_tree
        N, link = nt.nodes.new, nt.links.new
        em = next(q for q in nt.nodes if q.type == "EMISSION")
        out = next(q for q in nt.nodes if q.type == "OUTPUT_MATERIAL")
        ad, ts = N("ShaderNodeAddShader"), N("ShaderNodeBsdfTransparent")
        link(em.outputs[0], ad.inputs[0]), link(ts.outputs[0], ad.inputs[1]), link(ad.outputs[0], out.inputs["Surface"])
        self.s.o.data.materials[0] = mt
        for k in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
            setattr(self.s.o, k, False)
        self.off()

    def off(self):
        self.s.set()
        self.s.g.hide_render = self.s.g.hide_viewport = True

    def set(self, cam=None, lens=35.0, P=None, k=0.3):
        if cam is None or k < 0.002:
            return self.off()
        d = lens / 100.0                                        # at this distance the picture is 0.36 high
        self.s.set(cam @ tr((0, 0, -d)) @ rot(PI / 2, 4, "X") @ rot(0.0, 4, "Z"), P)
        self.s.g.hide_render = self.s.g.hide_viewport = True
        self.v.default_value = k


# ---------------------------------------------------------------- people
def pack(p, m, key="ar_pack", dark="ar_packd"):
    """A backpack on a child."""
    r = p.g.root
    rows = []
    for z, w, d, y in ((0.905, 0.030, 0.020, 0.215), (0.910, 0.105, 0.052, 0.218), (0.960, 0.128, 0.074, 0.226), (1.060, 0.128, 0.076, 0.226), (1.160, 0.118, 0.066, 0.216), (1.215, 0.088, 0.046, 0.200), (1.232, 0.030, 0.018, 0.190)):
        rows.append([(math.copysign(abs(C(a)) ** 0.55, C(a)) * w, y + math.copysign(abs(S(a)) ** 0.55, S(a)) * d, z) for a in np.linspace(0, 2 * PI, 44, endpoint=False)])
    L = [D.loft(p.g.root.name + "_pk", rows, m[key], r, cap=True)]
    rows = [[(math.copysign(abs(C(a)) ** 0.55, C(a)) * w, y + math.copysign(abs(S(a)) ** 0.55, S(a)) * 0.026, z) for a in np.linspace(0, 2 * PI, 36, endpoint=False)] for z, w, y in ((0.940, 0.060, 0.292), (0.950, 0.092, 0.296), (1.030, 0.094, 0.300), (1.065, 0.080, 0.294))]
    L.append(D.loft(p.g.root.name + "_pq", rows, m[dark], r, cap=True))
    for s in (-1, 1):
        P = [V3(q) for q in ((s * 0.086, 0.150, 1.205), (s * 0.092, 0.060, 1.292), (s * 0.098, -0.060, 1.262), (s * 0.106, -0.146, 1.130), (s * 0.128, -0.120, 1.010), (s * 0.150, 0.020, 0.950), (s * 0.112, 0.165, 0.945))]
        L.append(VD.leaflet and D.tube(p.g.root.name + "_ps", D.bez(P, 30), 0.0125, m[dark], r))
    a, b = p.objs, p.hide
    p.objs = lambda: a() + L
    return p


def me_(m):
    """Me: an orange hoodie, short curls, a yellow backpack."""
    p = SK._kid(m, "kme", 0.86, "2", "bz_hair2", "boy", "ar_hood", curls=True, jean="ar_cordu")
    VI._dress(p, m, "ar_hood", SK.JUMP, "ar_hoodd", 0.0, 0.0, 1.03)
    TG.hood(p, m, "ar_hood", "ar_hoodd")
    return pack(p, m)


def kids_(m):
    """Three who were just about to start."""
    a = SK._kid(m, "kga", 0.97, "3", "bz_hair2", "girl", "ar_plum", jean="bz_jean")
    VI._dress(a, m, "ar_plum", SK.JUMP, "ar_plumd", 0.0, 0.0, 1.02)
    b = SK._kid(m, "kgb", 0.80, "", "bz_hair3", "parted", "ar_navy", jean="ar_cordu")
    VI._dress(b, m, "ar_navy", SK.JUMP, "ar_navyd", 0.0, 0.0, 1.03)
    c = SK._kid(m, "kgc", 0.90, "2", "bz_hair", "boy", "ar_rust", curls=True, jean="bz_jean")
    VI._dress(c, m, "ar_rust", SK.JUMP, "ar_rustd", 0.0, 0.0, 1.03)
    return a, b, c


def gray_(m):
    """A man in a gray work coat. He is very polite, and he never says a word."""
    p = BZL.man(m, "dgray", 1.03, (0.480, 0.300, 0.215), "ar_gray", "ar_grayt", "bz_grey", "deacon", (((0.044, -0.056, -0.034), (0.0050, -0.0030, 0.0010), 0.030), ((-0.044, -0.056, -0.034), (-0.0050, -0.0030, 0.0010), 0.030)), 71)
    BZL.nohat(p), TG.manhair(p, m, "bz_grey", 9, 1)
    a = np.linspace(-PI / 2 + 0.05, 1.5 * PI - 0.05, 72)
    rows = [[(w * C(q), d * S(q) + 0.004, z) for q in a] for z, w, d in ((1.005, 0.196, 0.150), (0.95, 0.202, 0.158), (0.80, 0.214, 0.180), (0.62, 0.226, 0.200), (0.50, 0.230, 0.208), (0.485, 0.231, 0.209))]
    vs = [v for r in rows for v in r]
    n = len(a)
    o = E.solid("dgray_coat", vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n - 1)], m["ar_gray"], p.g.root)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
    L = [o]
    for i in range(4):
        q = lathe("dgray_bt", [(0.0001, 0.005), (0.008, 0.004), (0.010, 0.0), (0.0001, 0.0)], m["ar_grayd"], p.g.root, (0, 0, 0), 16, False)
        q.matrix_local = tr((0.0, -0.1475 + 0.004 * abs(i - 1.5), 1.20 - 0.105 * i)) @ rot(PI / 2, 4, "X")
        L.append(q)
    bx("dgray_pk", (0.090, -0.139, 1.165), (0.085, 0.010, 0.095), m["ar_grayd"], p.g.root, 0.004)
    return p


def sleeve(m, name, s):
    """My arm from my side."""
    import wadi as WD
    return WD.Sleeve(name, dict(m, boyskin=m["bz_hd2"], nnail=m["bz_nl2"], pyj=m["ar_hood"], pyja=m["ar_hood"], band_=m["ar_hoodd"]), s)

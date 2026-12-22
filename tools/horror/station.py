"""A gas station in the middle of the night (Nightmare Minutes EP16): the store behind a glass door, rain on the forecourt, two children who knock,
and a front door at home. Inside is y < 0, outside y > 0; the door stands at the origin and views look along +Y."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import car as K  # noqa: E402
import detail as D  # noqa: E402
import hag as H  # noqa: E402
import hunan as HU  # noqa: E402
import rider as R  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot = Matrix.Translation, Matrix.Rotation
FAR = tr((0, 0, -400))
HOME = 60.0                                                     # the front door at home
SIGN = Vector((0.93, -0.034, 1.40))                             # where the sign hangs, on the window beside the door
BANKS = (-0.95, -2.75, -4.55)                                   # the three rows of light, from the door inwards


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


# ---------------------------------------------------------------- materials
def gloss(m, r=0.2, sp=0.5):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = r, sp
    return m


def tiles(name, a, b, size, r=0.14):
    m = D.mat(name, a, r)
    nt, bs = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    ck, no, mr, mx = nt.nodes.new("ShaderNodeTexChecker"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix")
    ck.inputs["Scale"].default_value = 1 / size
    ck.inputs["Color1"].default_value, ck.inputs["Color2"].default_value = (*a, 1), (*b, 1)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.001, 0.001, 0.31)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]), nt.links.new(mp.outputs[0], ck.inputs["Vector"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.2, 6                 # years of mopping
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], mr.inputs["Value"])
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.62, 1.08
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    cb = nt.nodes.new("ShaderNodeCombineColor")
    for q in cb.inputs[:3]:
        nt.links.new(mr.outputs[0], q)
    nt.links.new(ck.outputs["Color"], mx.inputs["A"]), nt.links.new(cb.outputs[0], mx.inputs["B"]), nt.links.new(mx.outputs["Result"], bs.inputs["Base Color"])
    return gloss(m, r, 0.5)


def pane(name, k=0.10):
    """Window glass that costs nothing: see-through, with a thin mirror on top. Returns the material and the socket for how much it mirrors."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    t, g, mx, o = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    t.inputs["Color"].default_value, g.inputs["Roughness"].default_value = (0.93, 0.98, 0.96, 1), 0.0
    mx.inputs["Fac"].default_value = k
    nt.links.new(t.outputs[0], mx.inputs[1]), nt.links.new(g.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m, mx.inputs["Fac"]


def mats():
    m = R.mats(dict(cut=D.mat("s_cut", (0.02, 0.02, 0.02), 0.9), dark=D.mat("s_dark", (0.004, 0.004, 0.005), 0.9)))
    m.update(
        floor=tiles("s_floor", (0.62, 0.66, 0.60), (0.105, 0.225, 0.185), 0.42), wall=D.mat("s_wall", (0.56, 0.64, 0.57), 0.7, (0.47, 0.56, 0.49), 2.0, 0.05),
        ceil=D.mat("s_ceil", (0.62, 0.66, 0.62), 0.9, (0.54, 0.59, 0.55), 30, 0.2), alu=K._metal(D.mat("s_alu", (0.60, 0.62, 0.62), 0.32, (0.50, 0.52, 0.52), 40), 0.9), steel=K._metal(D.mat("s_steel", (0.32, 0.34, 0.34), 0.35), 0.8),
        rubber=D.mat("s_rubber", (0.015, 0.015, 0.016), 0.8), counter=D.mat("s_counter", (0.30, 0.10, 0.055), 0.30, (0.22, 0.070, 0.040), 5, 0.05), top=gloss(D.mat("s_top", (0.42, 0.45, 0.42), 0.22, (0.34, 0.38, 0.36), 60)),
        plast=D.mat("s_plast", (0.075, 0.078, 0.080), 0.45), shelf=D.mat("s_shelf", (0.55, 0.57, 0.53), 0.5, (0.47, 0.49, 0.45), 9, 0.05),
        asphalt=K.wet(D.mat("s_asphalt", (0.060, 0.063, 0.068), 0.4, (0.034, 0.036, 0.040), 9, 0.35), 0.03, 0.34, 0.8), walk=K.wet(D.mat("s_walk", (0.185, 0.188, 0.185), 0.5, (0.125, 0.130, 0.130), 5, 0.30), 0.04, 0.30, 1.3),
        dryprint=D.mat("s_dryprint", (0.120, 0.114, 0.106), 0.95, (0.090, 0.085, 0.079), 40, 0.25), dryspot=D.mat("s_dryspot", (0.265, 0.250, 0.230), 0.95, (0.215, 0.202, 0.186), 40, 0.25), knob=D.mat("s_knob", (0.30, 0.235, 0.120), 0.34, (0.22, 0.17, 0.085), 14, 0.2),
        drywalk=D.mat("s_drywalk", (0.46, 0.45, 0.42), 0.95, (0.38, 0.37, 0.345), 30, 0.2), kerb=D.mat("s_kerb", (0.40, 0.30, 0.04), 0.5, (0.28, 0.20, 0.03), 9, 0.2), pumpw=gloss(D.mat("s_pumpw", (0.62, 0.62, 0.58), 0.3, (0.52, 0.52, 0.48), 6)),
        pumpr=gloss(D.mat("s_pumpr", (0.46, 0.035, 0.030), 0.28, (0.36, 0.026, 0.022), 6)), can=D.mat("s_can", (0.50, 0.53, 0.52), 0.6, (0.40, 0.43, 0.43), 2.5, 0.1), tree=D.mat("s_tree", (0.006, 0.009, 0.010), 1.0),
        card=D.mat("s_card", (0.80, 0.77, 0.68), 0.55, (0.72, 0.68, 0.58), 14, 0.05), red=D.mat("s_red", (0.62, 0.030, 0.028), 0.45, (0.54, 0.024, 0.022), 30), navy=D.mat("s_navy", (0.030, 0.050, 0.115), 0.5), white=D.mat("s_white", (0.80, 0.80, 0.76), 0.5),
        string=D.mat("s_string", (0.45, 0.42, 0.34), 0.9), shirt=D.mat("s_shirt", (0.105, 0.150, 0.185), 0.95, (0.080, 0.118, 0.150), 220, 0.12), mine=D.mat("s_mine", (0.50, 0.325, 0.240), 0.5, (0.405, 0.245, 0.178), 34, 0.08), boot=D.mat("s_boot", (0.105, 0.060, 0.032), 0.55, (0.075, 0.042, 0.022), 12, 0.15),
        kid=D.mat("s_kid", (0.545, 0.415, 0.345), 0.50, (0.490, 0.365, 0.305), 34, 0.06), black=gloss(D.mat("s_black", (0.0015, 0.0015, 0.002), 0.04), 0.03, 0.8), hood=D.mat("s_hood", (0.260, 0.070, 0.050), 0.95, (0.205, 0.052, 0.040), 240, 0.12), hoodin=D.mat("s_hoodin", (0.085, 0.026, 0.022), 1.0),
        jean=D.mat("s_jean", (0.060, 0.090, 0.150), 0.95, (0.042, 0.066, 0.115), 200, 0.12), snk=D.mat("s_snk", (0.60, 0.58, 0.52), 0.6, (0.52, 0.50, 0.44), 30, 0.05), sole=D.mat("s_sole", (0.70, 0.69, 0.64), 0.6),
        siding=D.mat("s_siding", (0.52, 0.55, 0.53), 0.75, (0.44, 0.47, 0.46), 3, 0.08), hdoor=gloss(D.mat("s_hdoor", (0.030, 0.085, 0.080), 0.35, (0.022, 0.066, 0.063), 6, 0.06), 0.35), trim=D.mat("s_trim", (0.72, 0.73, 0.70), 0.55, (0.64, 0.65, 0.62), 8, 0.05),
        porch=D.mat("s_porch", (0.200, 0.185, 0.165), 0.7, (0.135, 0.122, 0.108), 5, 0.3), mat=D.mat("s_mat", (0.330, 0.215, 0.105), 1.0, (0.225, 0.140, 0.064), 160, 0.9), matk=D.mat("s_matk", (0.030, 0.022, 0.016), 1.0), brass=K._metal(D.mat("s_brass", (0.70, 0.48, 0.17), 0.28), 0.9),
        hall=D.mat("s_hall", (0.120, 0.105, 0.085), 0.9, (0.090, 0.078, 0.064), 3), pot=D.mat("s_pot", (0.34, 0.135, 0.070), 0.8, (0.26, 0.10, 0.052), 8, 0.2), leaf=D.mat("s_leaf", (0.050, 0.115, 0.040), 0.45, (0.032, 0.078, 0.028), 8, 0.1))
    m["glass"], m["mirror"] = pane("s_glass")
    m["tubes"] = [V.emit(f"s_tube{k}", (0.80, 1.0, 0.88), 7.0) for k in range(3)]
    m["neon"], m["neonk"] = V.emit("s_neon", (1.0, 0.045, 0.060), 9.0)
    m["cool"], m["coolk"] = V.emit("s_cool", (0.62, 0.92, 1.0), 2.4)
    m["canl"], m["canlk"] = V.emit("s_canl", (0.90, 1.0, 0.95), 8.0)
    m["exit"], m["exitk"] = V.emit("s_exit", (0.10, 1.0, 0.35), 3.0)
    return m


def plane(name, x0, x1, y0, y1, z, m, nx=2, ny=2, par=None, up=1):
    o = V.grid(name, nx, ny, lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, 0 * u + z), m)
    if up < 0:
        o.data.flip_normals()
    o.parent = par
    return o


def bx(name, c, s, m, par=None, bevel=0.004, rt=(0, 0, 0)):
    o = V.box(name, c, s, m, bevel, rt)
    o.parent = par
    return o


# ---------------------------------------------------------------- the shop
class Shop:
    W, BACK, TOP = 3.35, -6.6, 2.78

    def __init__(self, m, rng, sc):
        r = self.root = H.empty("shop")
        W, BK, Z = self.W, self.BACK, self.TOP
        self.m = m
        plane("shop_floor", -W, W, BK, -0.02, 0.0, m["floor"], par=r)
        plane("shop_ceil", -W, W, BK, -0.02, Z, m["ceil"], par=r, up=-1)
        for k in range(1, 12):                                  # the grid that carries the ceiling panels
            bx("shop_cgrid", (0, BK + 0.6 * k, Z - 0.004), (2 * W, 0.028, 0.012), m["shelf"], r, 0.002)
        for k in range(-5, 6):
            bx("shop_cgrid", (0.6 * k + 0.0, BK / 2, Z - 0.005), (0.028, -BK, 0.012), m["shelf"], r, 0.002)
        for x, y, sx, sy in ((-W, BK / 2, 0.06, -BK), (W, BK / 2, 0.06, -BK), (0, BK, 2 * W, 0.06)):
            bx("shop_wall", (x, y, Z / 2), (sx, sy, Z), m["wall"], r)
        # ---- the front: posts, a low wall, big panes
        for x in (-W, -2.0, -0.53, 0.53, 1.55, W):
            bx("shop_post", (x, 0.0, Z / 2), (0.075, 0.10, Z), m["alu"], r)
        bx("shop_head", (0, 0.0, 2.24), (2 * W, 0.095, 0.10), m["alu"], r)
        bx("shop_over", (0, 0.0, 2.55), (2 * W, 0.085, 0.52), m["wall"], r)
        for x0, x1 in ((-W, -0.56), (0.56, W)):
            bx("shop_sillw", ((x0 + x1) / 2, 0.0, 0.25), (x1 - x0, 0.09, 0.50), m["wall"], r)
            bx("shop_sill", ((x0 + x1) / 2, 0.0, 0.52), (x1 - x0, 0.13, 0.05), m["alu"], r)
            plane("shop_pane", x0, x1, 0, 1, 0, m["glass"], par=r).matrix_world = tr((0, 0.004, 0.545)) @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((1, 1.66, 1, 1))
        bx("shop_step", (0, 0.03, 0.008), (0.99, 0.22, 0.016), m["alu"], r, 0.004)
        # ---- red neon round the windows, on the inside
        for a, b in ((-1.93, -0.61), (0.61, 1.49)):
            P = [(a, -0.075, 2.12), (b, -0.075, 2.12), (b, -0.075, 0.64), (a, -0.075, 0.64), (a, -0.075, 2.12)]
            self._neon(P, r)
        # ---- three rows of light
        self.bank = []
        for k, y in enumerate(BANKS):
            for x in (-1.35, 1.35):
                plane("shop_tube", x - 0.60, x + 0.60, y - 0.15, y + 0.15, Z - 0.012, m["tubes"][k][0], par=r, up=-1)
                bx("shop_tray", (x, y, Z - 0.003), (1.30, 0.40, 0.012), m["white"], r, 0.003)
            li = bpy.data.lights.new(f"bank{k}", "AREA")
            li.shape, li.size, li.size_y, li.color = "RECTANGLE", 3.6, 0.3, (0.80, 1.0, 0.87)
            o = bpy.data.objects.new(f"bank{k}", li)
            o.location, o.parent = (0, y, Z - 0.05), r
            o.visible_camera = False
            sc.collection.objects.link(o)
            self.bank.append(li)
        # ---- shelves on both sides of the aisle, a cooler along the right wall
        goods = [gloss(D.mat(f"s_g{k}", c, 0.35, tuple(q * 0.75 for q in c), 9), 0.32) for k, c in enumerate(((0.62, 0.10, 0.06), (0.70, 0.42, 0.05), (0.10, 0.28, 0.40), (0.14, 0.36, 0.16), (0.66, 0.62, 0.52), (0.42, 0.10, 0.28), (0.72, 0.24, 0.07), (0.09, 0.12, 0.26), (0.48, 0.52, 0.16), (0.30, 0.16, 0.09)))]
        for sd in (-1, 1):
            x = sd * 1.62
            bx("shop_gback", (x + sd * 0.02, -2.95, 0.72), (0.03, 2.9, 1.40), m["shelf"], r)
            for z in (0.10, 0.46, 0.82, 1.16):
                dp = 0.40 if z < 0.2 else 0.32
                bx("shop_gshelf", (x - sd * dp / 2, -2.95, z), (dp, 2.9, 0.026), m["shelf"], r)
                bx("shop_grail", (x - sd * (dp + 0.004), -2.95, z + 0.010), (0.008, 2.9, 0.042), m["white"], r, 0.002)
                y = -4.36
                while y < -1.62:
                    k, w, h = rng.randrange(len(goods)), rng.uniform(0.09, 0.20), rng.uniform(0.15, 0.27)
                    n = rng.randint(1, 3)
                    for _ in range(n):
                        if y > -1.60 - w:
                            break
                        if rng.random() < 0.95:
                            q = bx("shop_goods", (x - sd * (dp - 0.09), y + w / 2, z + 0.014 + h / 2), (0.13, w - 0.012, h), goods[k], r, 0.022 if rng.random() < 0.6 else 0.005, (0, 0, rng.uniform(-0.06, 0.06)))
                            bx("shop_label", (x - sd * (dp - 0.09 + 0.0665), y + w / 2, z + 0.014 + h * 0.52), (0.003, (w - 0.012) * 0.62, h * 0.34), goods[(k + 4) % 10], r, 0.001, q.rotation_euler[:])
                        y += w + 0.004
                    y += rng.choice((0.0, 0.0, 0.02, 0.10))
            for y in (-4.41, -1.49):
                bx("shop_gend", (x - sd * 0.18, y, 0.70), (0.42, 0.03, 1.40), m["shelf"], r)
        for k in range(4):                                      # cooler doors
            y = -1.35 - 0.86 * k
            bx("shop_cbox", (W - 0.10, y, 1.08), (0.14, 0.80, 1.96), m["cool"], r)
            bx("shop_cfr", (W - 0.20, y - 0.42, 1.08), (0.06, 0.05, 2.04), m["steel"], r)
            for z in (0.42, 0.86, 1.30, 1.74):
                bx("shop_csh", (W - 0.21, y, z - 0.10), (0.06, 0.78, 0.014), m["steel"], r)
                for j in range(7):
                    bx("shop_bottle", (W - 0.215, y - 0.33 + 0.11 * j, z + 0.02), (0.055, 0.062, 0.21), goods[(k * 3 + int(z * 5) + j // 3) % 10], r, 0.020)
        # ---- the counter you stand behind
        bx("shop_cnt", (0.35, -5.02, 0.46), (3.9, 0.50, 0.92), m["counter"], r)
        bx("shop_ctop", (0.35, -5.02, 0.94), (4.0, 0.60, 0.045), m["top"], r, 0.012)
        bx("shop_reg", (0.92, -5.02, 1.06), (0.40, 0.36, 0.20), m["plast"], r, 0.02)
        bx("shop_regs", (0.92, -4.98, 1.27), (0.34, 0.05, 0.22), m["plast"], r, 0.02, (0.35, 0, 0))
        bx("shop_regp", (0.92, -5.008, 1.268), (0.29, 0.006, 0.17), m["exit"], r, 0.002, (0.35, 0, 0))
        cup = [[(-0.62 + C(a) * q, -5.10 + S(a) * q, z) for a in [2 * PI * i / 32 for i in range(32)]] for z, q in ((0.965, 0.031), (0.97, 0.032), (1.075, 0.042), (1.078, 0.043), (1.074, 0.040), (1.050, 0.038))]
        D.loft("shop_cup", cup, m["white"], r)
        for k in range(3):
            for j in range(6):
                bx("shop_candy", (-0.10 + 0.075 * j, -4.88 + 0.055 * k, 0.985 + 0.030 * k), (0.066, 0.040, 0.045 + 0.03 * k), goods[(j * 2 + k) % 10], r, 0.006)
        bx("shop_mat", (0, -0.62, 0.007), (1.05, 0.72, 0.013), m["rubber"], r, 0.004)
        # ---- a clock over the door: three in the morning
        ck = H.empty("shop_clock", r, (0, -0.075, 2.50))
        ck.rotation_euler = (PI / 2, 0, 0)
        K.disc("shop_ckr", 0.170, m["plast"], ck, 0.0, 0.024), K.disc("shop_ckf", 0.153, m["white"], ck, 0.024, 0.027)
        for k in range(12):
            a = PI / 2 - 2 * PI * k / 12
            bx("shop_cktick", (C(a) * 0.128, S(a) * 0.128, 0.0285), (0.030 if k % 3 == 0 else 0.018, 0.009 if k % 3 == 0 else 0.005, 0.002), m["plast"], ck, 0.0005, (0, 0, a))
        self.hour = H.empty("shop_ckhp", ck, (0, 0, 0.031))
        bx("shop_ckh", (0, 0.036, 0), (0.012, 0.088, 0.003), m["plast"], self.hour, 0.001)
        self.minute = H.empty("shop_ckmp", ck, (0, 0, 0.034))
        bx("shop_ckm", (0, 0.052, 0), (0.008, 0.118, 0.003), m["plast"], self.minute, 0.001)
        # ---- the door: opens inwards, hinged on the right as you look out
        d = self.door = H.empty("shop_door", r, (0.475, 0.0, 0.0))
        for c, s in (((-0.475, 0, 2.115), (0.93, 0.044, 0.10)), ((-0.475, 0, 0.13), (0.93, 0.044, 0.20)), ((-0.905, 0, 1.095), (0.07, 0.044, 2.13)), ((-0.045, 0, 1.095), (0.07, 0.044, 2.13))):
            bx("shop_dfr", c, s, m["alu"], d)
        g = plane("shop_dpane", -0.87, -0.08, 0, 1, 0, m["glass"], par=d)
        g.matrix_parent_inverse = Matrix()
        g.matrix_basis = tr((0, 0.0, 0.23)) @ rot(PI / 2, 4, "X") @ Matrix.Diagonal((1, 1.835, 1, 1))
        bx("shop_dbar", (-0.475, -0.062, 0.98), (0.80, 0.022, 0.036), m["steel"], d, 0.008)
        for x in (-0.86, -0.09):
            bx("shop_dbarh", (x, -0.040, 0.98), (0.030, 0.050, 0.044), m["steel"], d, 0.004)
        bx("shop_lockp", (-0.905, -0.026, 1.20), (0.044, 0.010, 0.110), m["steel"], d, 0.004)
        self.turn = H.empty("shop_turn", d, (-0.905, -0.034, 1.20))
        bx("shop_lockt", (0, -0.012, 0), (0.014, 0.024, 0.052), m["alu"], self.turn, 0.005)
        # ---- a brass bell over it
        self.bell = H.empty("shop_bell", r, (-0.20, -0.11, 2.19))
        bw = [[(C(a) * q, S(a) * q, z) for a in [2 * PI * i / 28 for i in range(28)]] for z, q in ((0.0, 0.006), (-0.004, 0.016), (-0.020, 0.022), (-0.040, 0.027), (-0.050, 0.035), (-0.052, 0.033), (-0.040, 0.024))]
        D.loft("shop_bellb", bw, m["brass"], self.bell)
        bx("shop_bella", (-0.20, -0.085, 2.200), (0.010, 0.075, 0.008), m["steel"], r, 0.002)
        # ---- the sign
        self.sign = H.empty("shop_sign", r)
        bx("shop_sboard", (0, 0, 0), (0.340, 0.006, 0.225), m["card"], self.sign, 0.004)
        for sd in (1, -1):                                      # +1: the side the street sees
            rr = (PI / 2, 0, PI) if sd > 0 else (PI / 2, 0, 0)
            y = 0.0036 * sd
            col = m["red"] if sd > 0 else m["navy"]
            for c, s in (((0, y, 0.0945), (0.318, 0.0012, 0.008)), ((0, y, -0.0945), (0.318, 0.0012, 0.008)), ((0.155, y, 0), (0.008, 0.0012, 0.197)), ((-0.155, y, 0), (0.008, 0.0012, 0.197))):
                bx("shop_sline", c, s, col, self.sign, 0.0002)
            if sd > 0:
                K.text("shop_sa", "COME IN", 0.074, col, (0, y, 0.036), rr, self.sign), K.text("shop_sb", "WE'RE OPEN", 0.046, col, (0, y, -0.042), rr, self.sign)
            else:
                K.text("shop_sc", "SORRY", 0.046, col, (0, y, 0.046), rr, self.sign), K.text("shop_sd", "CLOSED", 0.074, col, (0, y, -0.030), rr, self.sign)
        self.hook = bx("shop_hook", (SIGN.x, -0.022, SIGN.z + 0.205), (0.022, 0.018, 0.022), m["steel"], r, 0.006)
        self.str = [D.tube("shop_string", [Vector((0, 0, 0)), Vector((0, 0, 0.5)), Vector((0, 0, 1))], 0.0012, m["string"], r) for _ in range(2)]
        self.flip(0.0, 0.0)

    def _neon(self, P, r):
        me = bpy.data.curves.new("shop_neon", "CURVE")
        me.dimensions, me.bevel_depth, me.bevel_resolution = "3D", 0.0085, 3
        sp = me.splines.new("POLY")
        sp.points.add(len(P) - 1)
        for q, p in zip(sp.points, P):
            q.co = (*p, 1)
        me.materials.append(self.m["neon"])
        o = bpy.data.objects.new("shop_neon", me)
        o.parent = r
        bpy.context.scene.collection.objects.link(o)

    def flip(self, a, out, sway=0.0):
        """a: 0 the street reads OPEN, 1 it reads CLOSED. out: metres it is pulled off the glass."""
        M = tr(SIGN + Vector((0, -out, -0.03 * out))) @ rot(PI * a, 4, "Z") @ rot(sway, 4, "Y")
        self.sign.matrix_world = M
        for o, sx in zip(self.str, (-0.145, 0.145)):
            p, q = M @ Vector((sx, 0, 0.108)), Vector((SIGN.x, -0.034, SIGN.z + 0.205))
            d = q - p
            o.matrix_world = tr(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1))
        return M

    def clock(self, h):
        """h: hours, 3.05 is three minutes past three."""
        self.hour.rotation_euler.z, self.minute.rotation_euler.z = -2 * PI * h / 12, -2 * PI * (h % 1)

    def lights(self, k, e=60.0):
        """k: how bright each row of light is."""
        for q, li, (_, b) in zip(k, self.bank, self.m["tubes"]):
            li.energy = e * q
            b.inputs["Emission Strength"].default_value = 7.0 * q + 0.02


# ---------------------------------------------------------------- outside
class Yard:
    def __init__(self, m, rng, sc):
        r = self.root = H.empty("yard")
        plane("yard_walk", -7, 7, 0.0, 1.75, 0.0, m["walk"], par=r)
        bx("yard_kerb", (0, 1.80, -0.045), (14, 0.12, 0.10), m["kerb"], r, 0.02)
        plane("yard_asph", -45, 45, 1.80, 75, -0.085, m["asphalt"], par=r)
        # canopy, its lights, two pumps
        bx("yard_can", (0, 8.2, 4.55), (13.0, 6.2, 0.62), m["can"], r, 0.03)
        bx("yard_canr", (0, 5.08, 4.55), (13.05, 0.05, 0.20), m["neon"], r, 0.01)
        for x in (-4.3, -1.45, 1.45, 4.3):
            for y in (6.6, 9.4):
                plane("yard_lamp", x - 0.42, x + 0.42, y - 0.28, y + 0.28, 4.225, m["canl"], par=r, up=-1)
        for sx in (-1, 1):
            bx("yard_col", (sx * 2.55, 8.2, 2.05), (0.36, 0.36, 4.4), m["can"], r, 0.03)
            bx("yard_isl", (sx * 2.55, 8.2, -0.02), (1.1, 3.0, 0.15), m["drywalk"], r, 0.05)
            for y in (7.35,):
                x = sx * 2.55
                bx("yard_pump", (x, y, 0.80), (0.62, 0.42, 1.50), m["pumpw"], r, 0.04)
                bx("yard_pumpt", (x, y, 1.64), (0.66, 0.46, 0.22), m["pumpr"], r, 0.03)
                bx("yard_pumps", (x, y - 0.214, 1.26), (0.42, 0.010, 0.26), m["plast"], r, 0.004)
                bx("yard_pumpd", (x, y - 0.221, 1.29), (0.30, 0.004, 0.08), m["exit"], r, 0.001)
                D.tube("yard_hose", D.bez([Vector((x + 0.33, y - 0.05, 1.38)), Vector((x + 0.62, y - 0.25, 1.10)), Vector((x + 0.60, y - 0.25, 0.30)), Vector((x + 0.36, y - 0.10, 0.72))], 20), 0.020, m["rubber"], r)
        # a tall sign by the road
        for x in (-6.4, -4.6):
            bx("yard_spole", (x, 17.0, 3.2), (0.14, 0.14, 6.6), m["can"], r)
        bx("yard_sbox", (-5.5, 17.0, 6.1), (2.7, 0.30, 1.5), m["navy"], r, 0.04)
        K.text("yard_gas", "GAS", 1.22, m["neon"], (-5.5, 16.84, 6.08), (PI / 2, 0, 0), r, 0.01)
        # a line of black trees behind the road
        for k in range(70):
            x, h = -42 + 84 * k / 69 + rng.uniform(-0.6, 0.6), rng.uniform(3.6, 8.0)
            y = 40 + rng.uniform(-4, 6)
            D.loft("yard_tree", [[(x + C(a) * q * h * 0.20 * (1 + 0.25 * S(a * 5 + k)), y + S(a) * q * h * 0.20, z * h) for a in [2 * PI * i / 9 for i in range(9)]] for z, q in ((0.0, 0.9), (0.25, 1.0), (0.5, 0.72), (0.75, 0.42), (1.0, 0.03))], m["tree"], r)
        self.can = []
        for x in (-2.9, 2.9):
            li = bpy.data.lights.new("canl", "AREA")
            li.shape, li.size, li.size_y, li.color = "RECTANGLE", 4.5, 3.6, (0.88, 1.0, 0.95)
            o = bpy.data.objects.new("canl", li)
            o.location, o.parent = (x, 8.0, 4.15), r
            o.visible_camera = o.visible_glossy = False
            sc.collection.objects.link(o)
            self.can.append(li)
        self.red = []                                           # what the neon throws on the walk
        for x in (-1.15, 1.15):
            li = bpy.data.lights.new("neonl", "AREA")
            li.shape, li.size, li.size_y, li.color = "RECTANGLE", 0.9, 1.3, (1.0, 0.07, 0.08)
            o = bpy.data.objects.new("neonl", li)
            o.visible_camera = o.visible_glossy = False
            o.matrix_world = tr((x, 0.10, 1.55)) @ (Vector((x * 0.1, 0.75, 0.95)) - Vector((x, 0.10, 1.55))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            o.parent = r
            sc.collection.objects.link(o)
            self.red.append(li)
        self.patch = []                                         # and while they stand there nothing falls round them
        for k, (rx, ry) in enumerate(((0.27, 0.24), (0.23, 0.22))):
            e = H.empty(f"yard_patch{k}", r)
            self.patch.append(e)
            D.loft("yard_foot", [[(C(a) * rx * q * (1 + 0.16 * noise.noise((C(a) * 1.7 + 5 * k, S(a) * 1.7, 2.0)) + 0.05 * noise.noise((C(a) * 7, S(a) * 7 + 3 * k, 4.0))), S(a) * ry * q * (1 + 0.16 * noise.noise((C(a) * 1.7 + 5 * k, S(a) * 1.7, 2.0)) + 0.05 * noise.noise((C(a) * 7, S(a) * 7 + 3 * k, 4.0))), 0.0) for a in [2 * PI * i / 90 for i in range(90)]] for q in (1.0, 0.6, 0.02)], m["dryspot"], e, cap=False)
        self.dry = []                                           # where they stood it is dry: two soles each
        for nm in ("a", "b"):
            e = H.empty("yard_dry" + nm, r)
            self.dry.append(e)
            for s in (-1, 1):
                a = np.linspace(0, 2 * PI, 60, endpoint=False)
                yy = np.sin(a)
                w = 0.036 * (1 - 0.20 * np.exp(-((yy + 0.10) / 0.30) ** 2)) * np.sqrt(np.clip(1 - np.abs(yy) ** 3.2, 0, 1)) * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.0
                rows = [[(s * 0.078 + float(w_) * q + 0.004 * q * noise.noise((float(y_) * 5 + 9 * s, q * 3, 1.0)), 0.110 * float(y_) * q + 0.052, 0.0) for w_, y_ in zip(w, yy)] for q in (1.0, 0.6, 0.02)]
                D.loft("yard_foot", rows, m["dryprint"], e, cap=False)


class Rain(K.Rain):
    """The same rain, lit by the canopy and the shop, and never indoors. `keep`: columns (x, y, radius) in which nothing falls."""

    def fall(self, cam, fwd, t, k=1.0, amb=0.16, keep=(), edge=0.30):
        old, K.LAMPS = K.LAMPS, []
        super().pose(cam, fwd, t, 0.0, 0.0, k, 1.0, inside=False, ground=0.0)
        K.LAMPS = old
        N = self.n + self.sp
        co = np.empty(12 * N, np.float32)
        self.me.vertices.foreach_get("co", co)
        lit = np.empty(4 * N, np.float32)
        self.at.data.foreach_get("value", lit)
        P = co.reshape(N, 4, 3).mean(1)
        x, y, z = P.T
        w = amb + 0.55 * np.exp(-np.clip(y - 0.3, 0, None) / 1.5) * np.exp(-(x / 3.2) ** 2) + 0.75 * np.exp(-((y - 4.4) / 1.6) ** 2) * (z < 4.6)
        w[(y < edge) | ((np.abs(x) < 6.6) & (y > 5.1) & (y < 11.3) & (z < 4.9))] = 0
        for a, b, r in keep:
            w[(x - a) ** 2 + (y - b) ** 2 < r * r] = 0
        self.at.data.foreach_set("value", lit * np.repeat(w, 4).astype(np.float32))
        self.me.update()


# ---------------------------------------------------------------- the children
def curtain(o, hc, st=26):
    """Hair that keeps to both sides of a face: every strand is moved as one smooth curve, never point by point."""
    n = len(o.data.vertices)
    co = np.empty(3 * n, np.float32)
    o.data.vertices.foreach_get("co", co)
    p = (co.reshape(n, 3) - np.array(hc, np.float32)).reshape(-1, 2, st, 3)      # strands, two edges, points down the strand
    c = p.mean(1)
    k = (c[..., 1] < -0.010) & (c[..., 2] < 0.066) & (c[..., 2] > -0.20)
    r = np.random.default_rng(3).random(len(p))[:, None]
    m_ = (c[..., 0] * k).sum(1) / np.maximum(1, k.sum(1))
    s = np.where(m_ < 0.012, -1.0, 1.0)[:, None]
    lim = (0.0585 + 0.006 * np.clip((0.030 - c[..., 2]) / 0.08, 0, 1) + 0.014 * r) * np.clip((0.080 - c[..., 2]) / 0.075, 0.12, 1)
    e = np.maximum(0, lim - s * c[..., 0]) * k
    w = np.exp(-((np.arange(st)[:, None] - np.arange(st)[None]) / 4.5) ** 2)
    env = (e[:, None, :] * w[None]).max(2)
    env = (np.pad(env, ((0, 0), (1, 1)), "edge")[:, :-2] + 2 * env + np.pad(env, ((0, 0), (1, 1)), "edge")[:, 2:]) / 4
    env = np.clip(np.minimum(env, lim + 0.004 - s * c[..., 0]), 0, None)          # never further out than it has to go
    env = (np.pad(env, ((0, 0), (1, 1)), "edge")[:, :-2] + 2 * env + np.pad(env, ((0, 0), (1, 1)), "edge")[:, 2:]) / 4
    p[..., 0] += (s * env)[:, None, :]
    q = k.any(1)                                                # and no corners in them
    for _ in range(9):
        p[q, :, 1:-1] = (p[q, :, :-2] + 2 * p[q, :, 1:-1] + p[q, :, 2:]) / 4
    o.data.vertices.foreach_set("co", (p.reshape(n, 3) + np.array(hc, np.float32)).astype(np.float32).ravel())
    o.data.update()


def blacken(g, m, big=1.42):
    """Eyes that are black all the way across, and larger than they should be."""
    for o in g.head.children_recursive:
        if o.name.startswith(("w_eye", "h_eye")) and o.type == "EMPTY":
            o.scale = (big, 1.12, big)
            o.location.y += 0.004
        if o.name.startswith(("h_eyeb", "h_irisb", "h_pupilb")):
            o.data.materials[0] = m["black"]
            if not o.name.startswith("h_eyeb"):
                o.hide_render = True


def speech(head, hc, seed=0):
    """A jaw for wheat._face: the chin drops, the mouth opens dark. Returns the keys to set, 0 shut .. 1 wide."""
    J = 0.098
    face = next(o for o in head.children if o.name.startswith("h_face"))
    n = len(face.data.vertices)
    K = face.data.shape_keys.key_blocks
    co = np.empty(3 * n, np.float32)
    K[0].data.foreach_get("co", co)
    p = co.reshape(n, 3).copy()
    d = np.clip(-0.500 - p[:, 2], 0, 1)
    w = np.exp(-(p[:, 0] / 0.30) ** 4) * np.where(d > 0.004, 1.0, 0.0) * np.exp(-(d / 0.42) ** 2.6) * (p[:, 1] < 0)
    lip = np.exp(-(p[:, 0] / 0.17) ** 4) * np.exp(-((p[:, 2] + 0.455) / 0.045) ** 2) * (p[:, 1] < 0)
    p[:, 2] += -J * w * (0.45 + 0.55 * np.exp(-(p[:, 0] / 0.17) ** 4)) + 0.016 * lip
    p[:, 1] += 0.030 * w * np.clip(d / 0.3, 0, 1)
    k = face.shape_key_add(name="open")
    k.data.foreach_set("co", p.astype(np.float32).ravel())
    out = [k]

    def rows(op, sm):
        R_ = []
        for i in range(25):
            u = -1 + i / 12
            wd = 0.150 + 0.21 * sm
            x = u * wd
            z0 = -0.500 + sm * (0.98 * min(abs(x), 0.56) ** 3.3 - 0.010)
            q = max(0.0, 1 - u * u) ** 0.6
            for j in range(7):
                v = j / 6
                z = z0 + 0.012 * op * q - v * op * J * 1.02 * q
                y = -math.sqrt(max(0.0, 1 - x * x - (z0 - 0.02) ** 2)) * (1 - 0.27 * abs(z0) ** 1.6)
                R_.append((x * (1 - 0.27 * abs(z0) ** 1.6), y - 0.012 * op * q + 0.055 * (1 - op) - 0.020 * op * v * q, z))
        return R_
    me = bpy.data.meshes.new("h_mouth")
    me.from_pydata(rows(0, 0), [], [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(24) for j in range(6)])
    o = bpy.data.objects.new("h_mouth", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(D.mat("s_mouth", (0.020, 0.006, 0.006), 0.55, (0.010, 0.003, 0.003), 20))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o.parent, o.location, o.scale, o.rotation_euler = head, face.location, face.scale, face.rotation_euler
    o.shape_key_add(name="Basis")
    for nm, a in (("smile", (0, 1)), ("open", (1, 0))):
        q = o.shape_key_add(name=nm)
        q.data.foreach_set("co", np.array(rows(*a), np.float32).ravel())
        out.append(q)
    return out


class Kid(R.Girl):
    """R.Girl made smaller, with a bigger head. hood=True: a boy in jeans and a hooded sweatshirt."""

    def __init__(self, m, name, k, big, hood, seed=1):
        mm = dict(m, skin=m["kid"])
        if hood:
            mm["knit"] = m["hood"]
        super().__init__(mm, name, False, False, dict(bun=300) if hood else dict(waves=7000), seed, 0.0013)
        self.k, self.big, self.hood = k, big, hood
        blacken(self, m)
        self.jaw, self.msm, self.mop = speech(self.head, self.hc)
        if hood:
            gone = [self.dress, self.collar, *self.cardi, *self.short, *self.hair["bun"]]
            gone += [o for lg in self.legs for o in fam(lg) if o.type != "EMPTY"]
            for o in {q.name: q for q in gone}.values():
                bpy.data.objects.remove(o)
            self.hair, self.cardi, self.short = {}, [], []
            self._boy(m, seed)
        else:
            self.wear("waves", True)
            curtain(self.hair["waves"][0], self.hc)

    def look(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
        super().look(yaw, pitch, lids, mouth)
        self.jaw.value = self.mop.value = jaw
        self.msm.value = mouth

    def _boy(self, m, seed):
        zs, r = self.zs, self.root
        rows = []
        tab = [(0.0, 0.150, 0.118, 0.004), (0.04, 0.172, 0.138, 0.002), (0.10, 0.186, 0.150, 0.0), (0.45, 0.176, 0.138, 0.0), (0.72, 0.178, 0.128, 0.0), (0.88, 0.166, 0.108, 0.002), (0.96, 0.120, 0.086, 0.004), (1.0, 0.078, 0.070, 0.004)]
        for j in range(60):
            u = j / 59
            w, d, yc = D.interp(tab, u)
            rib = 0.012 if u < 0.05 else 0.0
            rows.append([(C(a) * w * (1 + rib * S(60 * a) + 0.026 * noise.noise((C(a) * 3, S(a) * 3, u * 5 + seed))), yc + S(a) * d * (1 + rib * S(60 * a) + 0.030 * noise.noise((C(a) * 3 + 7, S(a) * 3, u * 5))), 0.70 + (zs + 0.020 - 0.70) * u) for a in [2 * PI * i / 120 for i in range(120)]])
        D.loft("h_hoodie", rows, m["hood"], r)
        po = [[((-1 + 2 * i / 24) * (0.088 + 0.030 * (1 - v) ** 2), -0.146 - 0.010 * S(PI * v) * C((-1 + 2 * i / 24) * 1.2) + 0.030 * abs(-1 + 2 * i / 24) ** 2.2, 0.80 + 0.17 * v) for i in range(25)] for v in np.linspace(0, 1, 12)]
        q = D.loft("h_pocket", po, m["hood"], r, cap=False, closed=False)
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.008
        for s, lg in zip((-1, 1), self.legs):
            rs = []
            for z, w, d in ((0.050, 0.060, 0.064), (0.075, 0.062, 0.066), (0.11, 0.057, 0.060), (0.17, 0.060, 0.062), (0.35, 0.066, 0.068), (0.50, 0.076, 0.082), (0.66, 0.088, 0.098), (0.76, 0.092, 0.108)):
                rs.append([(s * 0.082 + C(a) * w * (1 + 0.03 * noise.noise((C(a) * 2, S(a) * 2, z * 14 + s))), 0.010 + S(a) * d * (1 + 0.04 * noise.noise((C(a) * 2 + 4, S(a) * 2, z * 16))), z - 0.70) for a in [2 * PI * i / 44 for i in range(44)]])
            D.loft("h_jean", rs, m["jean"], lg)
            for nm, z0, k, mt in (("h_snksole", 0.0, 1.0, m["sole"]), ("h_snk", 0.022, 0.93, m["snk"])):
                rw = []
                for y, w, h in ((0.070, 0.016, 0.030), (0.052, 0.032, 0.072), (0.010, 0.037, 0.082), (-0.040, 0.040, 0.066), (-0.090, 0.042, 0.050), (-0.140, 0.037, 0.043), (-0.170, 0.024, 0.036), (-0.182, 0.008, 0.024)):
                    hh = 0.026 if nm == "h_snksole" else h
                    rw.append([(s * 0.082 + C(a) * w * k, y * (1 if k == 1 else 0.98), z0 + max(0, S(a) * 0.5 + 0.5) ** 0.5 * hh) for a in [2 * PI * i / 24 for i in range(24)]])
                D.loft(nm, rw, mt, lg).location.z = -0.70
        # the hood: a shell round the head, open at the face
        hc = self.hc
        n0, n1 = 40, 44
        rs = []
        for j in range(n0):
            u = j / (n0 - 1)                                    # 0 at the rim round the face, 1 at the back of the head
            row = []
            for i in range(n1):
                a = 2 * PI * i / n1
                rim = Vector((C(a) * 0.082, -0.078 + 0.020 * abs(C(a)) ** 2 + 0.012 * max(0, -S(a)), S(a) * (0.112 if S(a) > 0 else 0.140) - 0.004))
                ph = u * PI / 2
                w, h = 0.100 + 0.010 * S(ph), (0.140 if S(a) > 0 else 0.160)
                p = Vector((C(a) * w, 0.0, S(a) * h)) * C(ph) + Vector((0, 0.128, 0.0)) * S(ph)
                p.z -= 0.030 * u * u
                b = ease(u / 0.22)
                q = rim * (1 - b) + (p + Vector((0, -0.045 * (1 - S(ph)), 0))) * b
                q *= 1 + 0.018 * noise.noise((C(a) * 2.4, S(a) * 2.4, u * 5))
                row.append(hc + q)
            rs.append(row)
        o = D.loft("h_hoodshell", rs, m["hood"], self.head, cap=False)
        bpy.context.view_layer.update()
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        D.tube("h_hoodrim", [hc + Vector((C(a) * 0.083, -0.080 + 0.020 * abs(C(a)) ** 2 + 0.012 * max(0, -S(a)), S(a) * (0.113 if S(a) > 0 else 0.141) - 0.004)) for a in [2 * PI * i / 48 for i in range(49)]], 0.0062, m["hood"], self.head)
        cp = [[(C(a) * w, 0.004 + S(a) * d, z) for a in [2 * PI * i / 60 for i in range(60)]] for z, w, d in ((zs - 0.012, 0.128, 0.098), (zs + 0.022, 0.112, 0.094), (zs + 0.050, 0.092, 0.088), (zs + 0.075, 0.086, 0.086))]
        q = D.loft("h_hoodneck", cp, m["hood"], r, cap=False)
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.010
        for s in (-1, 1):                                       # its two cords
            D.tube("h_cord", [Vector((s * 0.030, -0.096, zs + 0.030)), Vector((s * 0.034, -0.132, zs - 0.030)), Vector((s * 0.036, -0.140, zs - 0.130))], 0.0030, m["snk"], r)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=24, radius=1, location=hc + Vector((0, 0.012, 0.004)))
        q = bpy.context.object                                  # dark hair under it
        q.name, q.scale, q.parent = "h_cap", (0.0835, 0.0900, 0.1230), self.head
        q.data.materials.append(m["hair"])

    def stand(self, x, y, turn=0.0, z=0.0, nod=0.0, head=0.0, tilt=0.0, hands=(None, None), hint=(0.55, 0.45, -0.60), step=None):
        """turn 0: faces the shop (-Y)."""
        self.head.scale = (self.big * 1.10, self.big * 1.05, self.big * 0.93)      # rounder than a grown face
        A, self.A = self.A, self.A * self.k                     # arms and hands shrink with them
        self.pose(tr((x, y, z)) @ rot(turn, 4, "Z") @ Matrix.Scale(self.k, 4), nod, head, tilt, hands, hint, step)
        self.A = A
        for h in self.hands:
            h.root.matrix_world = h.root.matrix_world @ Matrix.Scale(self.k, 4)
        for a in self.arms:
            for e in a:
                e.matrix_world = e.matrix_world @ Matrix.Scale(self.k, 4)


# ---------------------------------------------------------------- the front door at home
class Home:
    def __init__(self, m, rng, sc):
        r = self.root = H.empty("home", None, (HOME, 0, 0))
        for k in range(26):                                     # clapboards
            z = 0.06 + 0.115 * k
            for x0, x1 in (((-3.4, -0.62), (0.62, 3.4)) if z < 2.20 else ((-3.4, 3.4),)):
                bx("home_board", ((x0 + x1) / 2, 0.030, z), (x1 - x0, 0.030, 0.122), m["siding"], r, 0.003, (-0.10, 0, 0))
        bx("home_wallb", (-2.0, 0.09, 1.5), (2.8, 0.08, 3.2), m["hall"], r), bx("home_wallb", (2.0, 0.09, 1.5), (2.8, 0.08, 3.2), m["hall"], r), bx("home_wallb", (0, 0.09, 2.66), (1.3, 0.08, 0.92), m["hall"], r)
        for x in (-0.56, 0.56):
            bx("home_trim", (x, 0.0, 1.10), (0.13, 0.10, 2.22), m["trim"], r, 0.006)
        bx("home_trim", (0, 0.0, 2.25), (1.30, 0.12, 0.15), m["trim"], r, 0.006)
        bx("home_sill", (0, 0.05, 0.012), (1.0, 0.26, 0.030), m["porch"], r, 0.006)
        d = self.door = H.empty("home_door", r, (0.485, 0.045, 0))
        bx("home_leaf", (-0.485, 0, 1.105), (0.965, 0.044, 2.12), m["hdoor"], d)
        for z, h in ((0.44, 0.56), (1.10, 0.52), (1.74, 0.50)):
            for x in (-0.715, -0.255):
                bx("home_panel", (x, -0.023, z), (0.335, 0.016, h), m["hdoor"], d, 0.012)
                bx("home_panel2", (x, -0.031, z), (0.250, 0.016, h - 0.09), m["hdoor"], d, 0.012)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.031, location=(-0.905, -0.062, 1.00))
        q = bpy.context.object
        q.name, q.parent = "home_knob", d
        q.data.materials.append(m["knob"]), q.data.polygons.foreach_set("use_smooth", np.ones(len(q.data.polygons), bool))
        bx("home_knobp", (-0.905, -0.026, 1.03), (0.052, 0.010, 0.19), m["knob"], d, 0.004)
        for k in range(22):
            bx("home_plank", (-3.3 + 0.30 * k, -1.35, -0.018), (0.290, 2.6, 0.036), m["porch"], r, 0.005)
        bx("home_under", (0, -1.35, -0.085), (6.8, 2.6, 0.06), m["matk"], r)
        # the mat
        a = self.mat = H.empty("home_mat", r, (0, -0.40, 0.0))
        bx("home_matb", (0, 0, 0.009), (0.80, 0.47, 0.018), m["mat"], a, 0.004)
        for c, s in (((0, 0.197, 0.0186), (0.735, 0.012, 0.0016)), ((0, -0.197, 0.0186), (0.735, 0.012, 0.0016)), ((0.362, 0, 0.0186), (0.012, 0.405, 0.0016)), ((-0.362, 0, 0.0186), (0.012, 0.405, 0.0016))):
            bx("home_matl", c, s, m["matk"], a, 0.0003)
        K.text("home_welcome", "WELCOME", 0.158, m["matk"], (0, 0.0, 0.0190), (0, 0, 0), a, 0.0008)
        # a plant in a pot, a lamp by the door
        P = [(0.0, 0.10), (0.02, 0.105), (0.26, 0.145), (0.27, 0.160), (0.31, 0.162), (0.31, 0.145), (0.27, 0.135)]
        D.loft("home_pot", [[(1.02 + C(t) * q, -0.36 + S(t) * q, z) for t in [2 * PI * i / 40 for i in range(40)]] for z, q in P], m["pot"], r)
        for k in range(46):
            t, l_ = rng.uniform(0, 6.283), rng.uniform(0.20, 0.42)
            b = Vector((1.02 + C(t) * 0.04, -0.36 + S(t) * 0.04, 0.27))
            e = b + Vector((C(t) * l_ * 0.62, S(t) * l_ * 0.62, l_ * rng.uniform(0.5, 1.1)))
            mid = (b + e) / 2 + Vector((0, 0, 0.09))
            pts = D.bez([b, mid, mid + (e - mid) * 0.5 + Vector((0, 0, 0.03)), e], 9)
            sd = Vector((-S(t), C(t), 0))
            rows = [[p - sd * w, p + Vector((0, 0, 0.004)), p + sd * w] for p, w in zip(pts, (0.004, 0.009, 0.014, 0.017, 0.018, 0.016, 0.012, 0.007, 0.001))]
            D.loft("home_leafp", rows, m["leaf"], r, cap=False, closed=False)
        bx("home_lampb", (-0.92, -0.03, 1.80), (0.10, 0.05, 0.16), m["plast"], r)
        self.lamp, self.lampk = V.emit("s_hlamp", (1.0, 0.72, 0.40), 5.0)
        bx("home_lampg", (-0.92, -0.105, 1.80), (0.085, 0.085, 0.14), self.lamp, r, 0.02)
        # the hall behind the door
        for c, s in (((-0.80, 1.6, 1.3), (0.06, 3.0, 2.7)), ((0.80, 1.6, 1.3), (0.06, 3.0, 2.7)), ((0, 3.1, 1.3), (1.7, 0.06, 2.7)), ((0, 1.6, 2.62), (1.7, 3.0, 0.06)), ((0, 1.62, -0.02), (1.7, 3.0, 0.04))):
            bx("home_hall", c, s, m["hall"], r)
        self.boots = []
        for s in (-1, 1):
            e = H.empty("home_boot", r)
            rows = []
            for y, w, h in ((0.135, 0.010, 0.030), (0.125, 0.030, 0.055), (0.095, 0.046, 0.068), (0.045, 0.051, 0.078), (-0.010, 0.049, 0.094), (-0.055, 0.045, 0.120), (-0.090, 0.043, 0.150), (-0.130, 0.040, 0.155), (-0.155, 0.024, 0.140)):
                rows.append([(C(t) * w, y, max(0, S(t) * 0.5 + 0.5) ** 0.5 * h) for t in [2 * PI * i / 28 for i in range(28)]])
            D.loft("home_bootm", rows, m["boot"], e)
            leg = [[(C(t) * q * 1.05, -0.090 + S(t) * q, z) for t in [2 * PI * i / 36 for i in range(36)]] for z, q in ((0.085, 0.066), (0.12, 0.068), (0.30, 0.070), (0.88, 0.085))]
            leg = [[(x, y - 0.32 * max(0, z - 0.10), z) for x, y, z in ring] for ring in leg]
            D.loft("home_jean", leg, m["jean"], e, cap=True)
            for j in range(4):
                bx("home_lace", (0, 0.030 - 0.028 * j, 0.083 + 0.012 * j), (0.052, 0.006, 0.005), m["string"], e, 0.002, (0.4, 0, 0.12 * (-1) ** j))
            self.boots.append(e)

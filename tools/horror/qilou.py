"""A covered walkway in an old Taiwanese street, late, in the rain: shop shutters, lamps, signs, scooters, a tin drum in which somebody burns paper
money; an envelope; two parents who hope; their daughter's photograph; and a bride made of bamboo and paper with a face from a calendar.
Red belongs to three things only: the envelope, the thread and the bride."""
import math
import random
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import bor as W
import breizh as BZ
import car as K
import detail as D
import eire as E
import hag as H
import rider as R
import station as Q
import timber as TI
import village as V

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
ASSETS = Path(__file__).resolve().parents[2] / "assets"
SIGN = str(ASSETS / "fonts/NotoSansTC-Black-signs.otf")
FACE, PORTRAIT = ASSETS / "horror/bride_face.jpg", ASSETS / "horror/bride_photo.jpg"
XW, XC, HT = -1.70, 1.50, 3.05                                  # the walkway: shop fronts, columns, ceiling
COLS = (-4.8, -0.6, 3.6, 7.8, 12.0, 16.2, 20.4)
DRUM = (-1.02, 5.45)                                            # where paper money burns
MX, HX, DY = 40.0, 80.0, 5.0                                    # mailboxes, home, the inside of your own door
DXC = HX - 0.30                                                 # the middle of the door
BOWL = (HX + 0.72, 3.35, 0.46)                                  # a steel bowl on a stool


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def fam(o):
    return [o] + [x for c in o.children for x in fam(c)]


def show(obs, on):
    for o in obs:
        o.hide_render = o.hide_viewport = not on


bx = Q.bx


def lathe(name, prof, m, par=None, at=(0, 0, 0), n=40, cap=True):
    """prof: (radius, z)."""
    return D.loft(name, [[(at[0] + C(a) * r, at[1] + S(a) * r, at[2] + z) for a in [2 * PI * i / n for i in range(n)]] for r, z in prof], m, par, cap=cap)


def picture(name, path, rough=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Base Color"].default_value = rough, (0.45, 0.42, 0.38, 1)
    if Path(path).exists():
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image, tx.extension = bpy.data.images.load(str(path), check_existing=True), "EXTEND"
        nt.links.new(tx.outputs[0], b.inputs["Base Color"])
    return m


def printed(name, w, h, m, par, z=0.0):
    """A flat picture, lying in x-y, seen from +Z."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="uv")
    for q, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        q.uv = c
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.parent = par
    bpy.context.scene.collection.objects.link(o)
    return o


def mats():
    m = TI.mats()
    g, n = Q.gloss, D.mat
    m.update(
        # the walkway
        floor=Q.tiles("q_floor", (0.150, 0.165, 0.150), (0.098, 0.112, 0.106), 0.30, 0.15), curb=g(n("q_curb", (0.165, 0.170, 0.162), 0.35, (0.105, 0.110, 0.106), 6, 0.3), 0.30), road=g(n("q_road", (0.030, 0.034, 0.038), 0.16, (0.016, 0.018, 0.021), 30, 0.22), 0.13, 0.6),
        wall=n("q_wall", (0.340, 0.350, 0.300), 0.9, (0.235, 0.250, 0.215), 2.2, 0.12, (0.0, 0.7, (0.110, 0.125, 0.105))), ceil=n("q_ceil", (0.300, 0.310, 0.280), 0.95, (0.200, 0.215, 0.190), 1.3, 0.10), column=Q.tiles("q_col", (0.330, 0.400, 0.360), (0.275, 0.345, 0.315), 0.055, 0.20),
        shut=[g(n(f"q_shut{k}", a, 0.42, b, 3.0, 0.08, (0.0, 0.5, tuple(q * 0.45 for q in a))), 0.40) for k, (a, b) in enumerate((((0.200, 0.255, 0.250), (0.130, 0.165, 0.160)), ((0.330, 0.325, 0.270), (0.225, 0.215, 0.175)), ((0.115, 0.210, 0.205), (0.075, 0.140, 0.140))))],
        steel=g(n("q_steel", (0.36, 0.37, 0.37), 0.30, (0.24, 0.25, 0.25), 20, 0.05), 0.28, 0.6), pipe=n("q_pipe", (0.30, 0.31, 0.29), 0.6, (0.19, 0.20, 0.18), 5), dark=n("q_dark", (0.010, 0.012, 0.014), 0.8), wood=E._straw("q_wood", (0.210, 0.125, 0.066), (0.110, 0.062, 0.032), (26.0, 26.0, 1.6)),
        crate=g(n("q_crate", (0.055, 0.180, 0.210), 0.45), 0.45), stool=g(n("q_stool", (0.060, 0.230, 0.215), 0.38, (0.045, 0.185, 0.172), 8), 0.36), tin=n("q_tin", (0.150, 0.130, 0.110), 0.5, (0.070, 0.052, 0.040), 9, 0.25), soot=n("q_soot", (0.018, 0.015, 0.013), 0.9, (0.045, 0.036, 0.028), 12, 0.3),
        tea=[g(n(f"q_tea{k}", c, 0.35), 0.33) for k, c in enumerate(((0.055, 0.150, 0.105), (0.330, 0.240, 0.090), (0.075, 0.115, 0.160), (0.330, 0.310, 0.250), (0.200, 0.110, 0.055)))],
        jossp=n("q_joss", (0.560, 0.430, 0.190), 0.9, (0.470, 0.345, 0.140), 40, 0.2), gold=g(n("q_gold", (0.780, 0.520, 0.120), 0.30, (0.560, 0.340, 0.060), 50, 0.15), 0.30, 0.7),
        # paper, thread, hair, money
        red=g(n("q_red", (0.520, 0.016, 0.018), 0.40, (0.370, 0.008, 0.012), 34, 0.16), 0.40, 0.45), redp=n("q_redp", (0.560, 0.016, 0.018), 0.62, (0.400, 0.008, 0.010), 7, 0.28), redd=n("q_redd", (0.300, 0.006, 0.010), 0.7), thread=n("q_thread", (0.700, 0.012, 0.016), 0.6), burnt=n("q_burnt", (0.020, 0.010, 0.009), 0.95, (0.055, 0.016, 0.012), 30, 0.5),
        note=n("q_note", (0.250, 0.330, 0.330), 0.8, (0.180, 0.260, 0.270), 90, 0.05), note2=n("q_note2", (0.110, 0.185, 0.205), 0.8), notew=n("q_notew", (0.520, 0.540, 0.500), 0.8), strand=g(n("q_strand", (0.020, 0.014, 0.012), 0.35), 0.35, 0.6), photob=n("q_photob", (0.70, 0.68, 0.62), 0.5),
        # the bride
        paperskin=n("q_pskin", (0.900, 0.735, 0.580), 0.75, (0.840, 0.665, 0.510), 30, 0.12), bamboo=g(n("q_bamboo", (0.420, 0.320, 0.130), 0.45, (0.300, 0.215, 0.075), 14, 0.1), 0.42), hairp=g(n("q_hairp", (0.016, 0.014, 0.016), 0.30, (0.030, 0.026, 0.028), 26, 0.20), 0.30, 0.55), news=n("q_news", (0.420, 0.400, 0.340), 0.95, (0.200, 0.190, 0.165), 160, 0.05),
        # clothes and skin of the people
        shirt=n("q_shirt", (0.300, 0.330, 0.300), 0.95, (0.225, 0.255, 0.235), 60, 0.25), vest=n("q_vest", (0.090, 0.115, 0.125), 0.95, (0.060, 0.080, 0.090), 50, 0.3), slacks=n("q_slacks", (0.075, 0.078, 0.080), 0.95, (0.050, 0.052, 0.055), 40, 0.2), dressm=n("q_dressm", (0.200, 0.225, 0.250), 0.95, (0.145, 0.165, 0.190), 34, 0.2),
        cardim=n("q_cardim", (0.115, 0.170, 0.165), 0.98, (0.080, 0.125, 0.122), 70, 0.4), apron=n("q_apron", (0.330, 0.320, 0.270), 0.95, (0.245, 0.235, 0.195), 30, 0.2), greyw=n("q_greyw", (0.420, 0.415, 0.400), 0.5, (0.290, 0.285, 0.275), 90), darkw=n("q_darkw", (0.030, 0.024, 0.022), 0.45, (0.016, 0.013, 0.012), 90),
        milkd=n("q_milkd", (0.560, 0.540, 0.470), 0.95, (0.470, 0.450, 0.390), 40, 0.2), bluek=n("q_bluek", (0.150, 0.260, 0.330), 0.98, (0.110, 0.200, 0.260), 80, 0.4),
        oldskin=n("q_old", (0.600, 0.420, 0.315), 0.55, (0.520, 0.340, 0.245), 50, 0.16), manskin=n("q_man", (0.560, 0.385, 0.285), 0.52, (0.480, 0.310, 0.225), 40, 0.12),
        me=n("q_me", (0.640, 0.440, 0.330), 0.5, (0.560, 0.360, 0.260), 60, 0.2), men=g(n("q_men", (0.640, 0.460, 0.380), 0.3), 0.3), raincoat=g(n("q_coat", (0.120, 0.200, 0.200), 0.4, (0.090, 0.160, 0.160), 5, 0.1), 0.40), jeans=n("q_jeans", (0.060, 0.085, 0.130), 0.95, (0.040, 0.058, 0.092), 110, 0.35),
        # home
        hall=n("q_hall", (0.380, 0.420, 0.370), 0.92, (0.310, 0.350, 0.305), 1.8, 0.08), htile=Q.tiles("q_htile", (0.300, 0.300, 0.265), (0.215, 0.220, 0.200), 0.20, 0.22), door=g(n("q_door", (0.052, 0.128, 0.122), 0.38, (0.038, 0.098, 0.094), 7, 0.06), 0.36, 0.5), frame=n("q_frame", (0.180, 0.205, 0.190), 0.6),
        slip=g(n("q_slip", (0.62, 0.64, 0.62), 0.5), 0.5), slipb=g(n("q_slipb", (0.045, 0.150, 0.360), 0.45), 0.45), brush=n("q_brush", (0.085, 0.270, 0.250), 0.7), brushh=n("q_brushh", (0.240, 0.200, 0.120), 0.9), cloth=n("q_cloth", (0.28, 0.27, 0.23), 0.95), mail=g(n("q_mail", (0.225, 0.270, 0.260), 0.40, (0.165, 0.205, 0.198), 7, 0.08), 0.38), white=n("q_white", (0.70, 0.70, 0.66), 0.6), ink=n("q_ink", (0.015, 0.016, 0.018), 0.6))
    for k, (c, r) in dict(sc0=((0.085, 0.290, 0.290), 0.18), sc1=((0.560, 0.540, 0.460), 0.20), sc2=((0.030, 0.034, 0.040), 0.16), sc3=((0.200, 0.220, 0.230), 0.18), seat=((0.014, 0.014, 0.016), 0.42), tyre=((0.012, 0.012, 0.013), 0.8), lampg=((0.55, 0.56, 0.52), 0.08), amber=((0.36, 0.17, 0.03), 0.2)).items():
        m[k] = g(n("q_" + k, c, r), r, 0.6)
    for k, c, s in (("tube", (0.86, 1.0, 0.90), 7.5), ("warm", (1.0, 0.70, 0.36), 3.0), ("glyph", (1.0, 0.98, 0.88), 3.2), ("teal", (0.030, 0.420, 0.360), 1.5), ("green", (0.060, 0.400, 0.110), 1.4), ("yel", (0.900, 0.560, 0.080), 1.7), ("blu", (0.045, 0.210, 0.560), 1.6), ("milk", (0.80, 0.90, 0.80), 1.9), ("winw", (1.0, 0.60, 0.24), 0.85), ("winc", (0.40, 0.72, 0.74), 0.55), ("doorl", (1.0, 0.62, 0.28), 0.9), ("rain", (0.50, 0.66, 0.68), 0.42), ("slit", (0.98, 0.90, 0.62), 6.0), ("ember", (1.0, 0.36, 0.06), 7.0), ("day", (0.80, 0.90, 1.0), 3.4), ("holes", (1.0, 0.34, 0.05), 5.0)):
        m[k], m[k + "k"] = V.emit("q_" + k, c, s)
    f = m["fire"] = W.U._fire()
    f.name = "q_fire"
    rp = next(n for n in f.node_tree.nodes if n.type == "VALTORGB")
    for e, c in zip(rp.color_ramp.elements, ((1.0, 0.30, 0.04, 1), (1.0, 0.72, 0.26, 1), (1.0, 0.42, 0.06, 1), (0.9, 0.16, 0.01, 1))):
        e.color = c
    next(n for n in f.node_tree.nodes if n.type == "EMISSION").inputs["Strength"].default_value = 1.7
    m["facem"], m["photom"] = picture("q_face", FACE, 0.62), picture("q_photo", PORTRAIT, 0.30)
    return m


def sign(m, par, at, w, h, body, back, turn=0.0, tall=False, d=0.16, size=None):
    """A lamp box with writing. Its face looks to -Y before `turn`."""
    e = H.empty("q_sign", par)
    e.location, e.rotation_euler.z = at, turn
    bx("q_sg", (0, 0, 0), (w, d, h), m[back], e, 0.012), bx("q_sgf", (0, 0, 0), (w + 0.045, d * 0.70, h + 0.045), m["steel"], e, 0.008)
    s = size or (w * 0.74 if tall else h * 0.74)
    ink = m["ink"] if back in ("milk", "yel") else m["glyph"]
    for f in (-1, 1):
        for i, ch in enumerate(body if tall else [body]):
            z = (len(body) - 1) / 2 * s * 1.10 - i * s * 1.10 if tall else 0.0
            K.text("q_sgt", ch, s, ink, (0, f * (d / 2 + 0.003), z - 0.02 * s), (PI / 2, 0, 0 if f < 0 else PI), e, 0.0008, SIGN)
    return e


def shutter(name, y0, y1, z1, m, par, x=XW):
    def f(u, v):
        z = v * z1
        p = (z / 0.085) % 1.0
        return x + 0.016 * np.sin(PI * p) ** 0.7, y0 + (y1 - y0) * u, z
    o = V.grid(name, 3, int(z1 / 0.0085), f, m)
    o.parent = par
    return o


class Scooter:
    """Its nose points along +X. The seat is at z 0.78, between x -0.10 and -0.78."""

    def __init__(self, m, body, name="q_scoot"):
        r = self.root = H.empty(name)
        c, bl, st = m[body], m["seat"], m["steel"]
        for x in (0.62, -0.60):
            rows = [[(x + (0.170 + 0.055 * C(b)) * C(a), 0.052 * S(b), 0.226 + (0.170 + 0.055 * C(b)) * S(a)) for b in [2 * PI * j / 16 for j in range(16)]] for a in [2 * PI * i / 40 for i in range(41)]]
            D.loft("q_tyre", rows, m["tyre"], r, cap=False)
            for s in (-1, 1):
                D.loft("q_hub", [[(x + C(a) * q, s * y, 0.226 + S(a) * q) for a in [2 * PI * i / 32 for i in range(32)]] for q, y in ((0.150, 0.010), (0.140, 0.026), (0.050, 0.030), (0.040, 0.046), (0.002, 0.047))], st, r, cap=False)
        el = lambda x, w, z0, z1, p=2.6, n=40: [(x, math.copysign(abs(C(a)) ** (2 / p), C(a)) * w, (z0 + z1) / 2 + math.copysign(abs(S(a)) ** (2 / p), S(a)) * (z1 - z0) / 2) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        D.loft("q_tail", [el(*q) for q in ((-0.02, 0.100, 0.36, 0.66), (-0.05, 0.128, 0.31, 0.73), (-0.20, 0.150, 0.33, 0.755), (-0.45, 0.158, 0.40, 0.765), (-0.70, 0.140, 0.50, 0.775), (-0.86, 0.095, 0.58, 0.765), (-0.93, 0.050, 0.63, 0.735))], c, r)
        D.loft("q_seat", [el(*q) for q in ((-0.05, 0.080, 0.735, 0.765), (-0.08, 0.112, 0.725, 0.790), (-0.22, 0.140, 0.725, 0.800), (-0.40, 0.146, 0.735, 0.803), (-0.46, 0.148, 0.740, 0.822), (-0.66, 0.138, 0.745, 0.838), (-0.80, 0.112, 0.750, 0.835), (-0.86, 0.070, 0.765, 0.815))], bl, r)
        bx("q_deck", (0.10, 0, 0.300), (0.40, 0.27, 0.070), c, r, 0.02), bx("q_mat", (0.10, 0, 0.337), (0.34, 0.23, 0.008), bl, r, 0.003)
        sh = lambda z, x, w, d, k=0.0: [(x + 0.055 * (1 - (2 * i / 24 - 1) ** 2) + k, (2 * i / 24 - 1) * w, z) for i in range(25)] + [(x + 0.055 * (1 - (2 * i / 24 - 1) ** 2) + k - d, (2 * i / 24 - 1) * w * 0.94, z) for i in range(24, -1, -1)]    # noqa: E731
        D.loft("q_shield", [sh(*q) for q in ((0.27, 0.285, 0.120, 0.05), (0.33, 0.300, 0.155, 0.06), (0.55, 0.330, 0.195, 0.06), (0.75, 0.305, 0.180, 0.07), (0.90, 0.270, 0.130, 0.08), (0.985, 0.245, 0.095, 0.07))], c, r)
        D.loft("q_nose", [el(*q) for q in ((0.20, 0.060, 0.93, 1.02), (0.24, 0.100, 0.90, 1.05), (0.30, 0.108, 0.88, 1.045), (0.345, 0.080, 0.90, 1.01))], c, r)
        D.loft("q_lens", [el(*q) for q in ((0.338, 0.074, 0.905, 1.005), (0.356, 0.062, 0.915, 0.990), (0.360, 0.020, 0.94, 0.97))], m["lampg"], r)
        D.loft("q_fend", [[(0.62 + (0.250 + dz) * C(a) , y, 0.226 + (0.250 + dz) * S(a)) for y, dz in ((-0.072, -0.030), (-0.060, 0.004), (0, 0.012), (0.060, 0.004), (0.072, -0.030), (0.060, -0.004), (0, 0.004), (-0.060, -0.004))] for a in np.linspace(0.35, 2.75, 26)], c, r)
        for s in (-1, 1):
            D.tube("q_fork", [Vector((0.62, s * 0.080, 0.226)), Vector((0.47, s * 0.075, 0.50)), Vector((0.40, s * 0.05, 0.62))], 0.016, st, r)
            D.tube("q_bar", [Vector((0.235, s * 0.07, 0.985)), Vector((0.225, s * 0.18, 1.010)), Vector((0.185, s * 0.33, 1.005))], 0.012, st, r), D.tube("q_grip", [Vector((0.200, s * 0.235, 1.008)), Vector((0.180, s * 0.350, 1.004))], 0.019, bl, r)
            D.tube("q_mirs", [Vector((0.225, s * 0.18, 1.010)), Vector((0.235, s * 0.235, 1.12)), Vector((0.215, s * 0.265, 1.195))], 0.006, bl, r)
            D.loft("q_mir", [[(0.215 + dx, s * 0.270 + C(a) * 0.062 * q, 1.235 + S(a) * 0.046 * q) for a in [2 * PI * i / 32 for i in range(32)]] for q, dx in ((0.05, 0.022), (0.85, 0.018), (1.0, 0.0), (0.96, -0.006), (0.05, -0.006))], bl, r)
            bx("q_turn", (0.33, s * 0.105, 0.86), (0.03, 0.055, 0.045), m["amber"], r, 0.012)
        bx("q_rear", (-0.925, 0, 0.690), (0.02, 0.10, 0.045), m["amber"], r, 0.008), bx("q_plate", (-0.905, 0, 0.520), (0.008, 0.190, 0.120), m["white"], r, 0.003, (0, 0.25, 0)), D.tube("q_stand", [Vector((-0.22, -0.09, 0.30)), Vector((-0.26, -0.16, 0.012)), Vector((-0.30, -0.16, 0.012))], 0.011, st, r)
        D.loft("q_exh", [[(x, -0.150 + C(a) * q, 0.290 + (x + 0.35) * -0.10 + S(a) * q) for a in [2 * PI * i / 24 for i in range(24)]] for x, q in ((-0.22, 0.020), (-0.36, 0.024), (-0.40, 0.050), (-0.78, 0.054), (-0.82, 0.040), (-0.80, 0.015))], st, r)

    def place(self, x, y, yaw, z=0.0):
        self.root.matrix_world = tr((x, y, z)) @ rot(yaw, 4, "Z")


class Arcade:
    def __init__(self, m, rng):
        r = self.root = H.empty("q_arcade")
        self.m = m
        y0, y1 = -5.0, 26.0
        Q.plane("q_floor", XW - 2.6, 1.86, y0, y1, 0.0, m["floor"], par=r), bx("q_curb", (1.93, (y0 + y1) / 2, -0.085), (0.16, y1 - y0, 0.17), m["curb"], r, 0.01)
        V_ = lambda u, v: (2.0 + 9.0 * u, y0 + (y1 - y0 + 8) * v, -0.165 + 0.010 * V.nz(u * 9, v * 34, 0.7) - 0.02 * np.exp(-((u - 0.06) / 0.05) ** 2))    # noqa: E731
        V.grid("q_road", 60, 200, V_, m["road"]).parent = r
        Q.plane("q_ceil", XW, 1.86, y0, y1, HT, m["ceil"], par=r, up=-1), bx("q_beam", (1.62, (y0 + y1) / 2, HT - 0.16), (0.46, y1 - y0, 0.36), m["wall"], r, 0.01), bx("q_front", (1.62, (y0 + y1) / 2, HT + 2.2), (0.46, y1 - y0, 4.4), m["wall"], r, 0.01)
        for y in COLS:
            bx("q_column", (XC + 0.10, y, HT / 2), (0.46, 0.46, HT), m["column"], r, 0.012), bx("q_colb", (XC + 0.10, y, 0.09), (0.50, 0.50, 0.18), m["curb"], r, 0.01)
        bx("q_end", (0.0, y1, HT / 2), (3.7, 0.1, HT), m["wall"], r, 0), bx("q_end0", (0.0, y0 - 0.05, HT / 2), (3.9, 0.1, HT), m["column"], r, 0)
        # shop after shop
        kinds = ("shut", "shut", "open", "shut", "shut", "shut", "shut")
        for k, kd in enumerate(kinds):
            a = -4.8 + 4.2 * k
            b = a + 4.2
            bx("q_pier", (XW - 0.12, a, HT / 2), (0.30, 0.34, HT), m["wall"], r, 0.01), bx("q_lint", (XW - 0.12, (a + b) / 2, HT - 0.27), (0.26, 4.2, 0.54), m["wall"], r, 0.01)
            if kd == "shut":
                shutter("q_shut", a + 0.17, b - 0.17, HT - 0.53, m["shut"][k % 3], r)
                bx("q_sbar", (XW + 0.015, (a + b) / 2, 0.045), (0.035, 3.86, 0.08), m["steel"], r, 0.006)
            else:
                self._shop(m, r, a, b, rng)
            bx("q_meter", (XW + 0.09, a - 0.02, 1.75), (0.12, 0.20, 0.30), m["pipe"], r, 0.02), D.tube("q_pipe", [Vector((XW + 0.07, a + 0.10, 0)), Vector((XW + 0.07, a + 0.10, HT))], 0.022, m["pipe"], r)
        # things people leave outside at night
        for x, y, w, d, h, k in ((-1.38, 1.05, 0.42, 0.30, 0.27, "crate"), (-1.38, 1.05, 0.42, 0.30, 0.27, "crate"), (-1.42, 9.3, 0.40, 0.55, 0.62, "cloth"), (-1.40, 13.6, 0.44, 0.32, 0.28, "crate")):
            z = 0.27 if (x, y, k) in getattr(self, "_seen", set()) else 0.0
            self._seen = getattr(self, "_seen", set()) | {(x, y, k)}
            bx("q_box", (x, y, z + h / 2), (w, d, h - 0.01), m[k], r, 0.012, (0, 0, 0.08 if z else -0.05))
        for x, y, q in ((-1.36, -0.1, 0.20), (-1.40, 8.55, 0.24), (1.22, 12.5, 0.19)):          # plants in pots
            lathe("q_pot", ((q * 0.62, 0), (q * 0.80, q), (q * 0.84, q * 1.05), (q * 0.74, q * 1.05), (q * 0.70, q * 0.9)), m["tin"], r, (x, y, 0), 28)
            lf = []
            for i in range(46):
                a, tl, ln = rng.uniform(0, 2 * PI), rng.uniform(0.3, 1.1), rng.uniform(0.28, 0.55)
                lf.append([(x + C(a) * S(tl * u) * ln, y + S(a) * S(tl * u) * ln, q + ln * u * C(tl * u * 0.8)) for u in np.linspace(0, 1, 9)])
            E.ribbons("q_leaf", np.array(lf), 0.016 * np.sin(PI * np.linspace(0.12, 1, 9)) ** 0.7 + 0.0005, D.mat("q_leafm", (0.040, 0.125, 0.060), 0.4, (0.022, 0.075, 0.038), 9), r)
        # lamps on the ceiling, signs under it
        self.tubes = []
        for y in (-3.4, 1.4, 5.6, 9.8, 14.0, 18.2, 22.4):
            bx("q_tubeb", (-0.10, y, HT - 0.035), (0.16, 1.26, 0.05), m["white"], r, 0.006)
            self.tubes.append(D.tube("q_tube", [Vector((-0.10, y - 0.58, HT - 0.085)), Vector((-0.10, y + 0.58, HT - 0.085))], 0.017, m["tube"], r))
        for y, body, back, w in ((-2.6, "福", "green", 0.62), (3.0, "茶", "teal", 0.66), (7.35, "麵", "yel", 0.66), (11.6, "藥局", "milk", 0.98), (15.8, "米", "green", 0.62), (20.0, "傘", "blu", 0.62)):
            sign(m, r, (0.62, y, 2.60), w, 0.46, body, back, size=0.36)
            for s in (-1, 1):
                D.tube("q_hang", [Vector((0.62 + s * w * 0.36, y, 2.82)), Vector((0.62 + s * w * 0.36, y, HT))], 0.008, m["steel"], r)
        # the other side of the street
        x = 10.6
        yy = y0
        k = 0
        while yy < y1 + 6:
            w_, h_ = rng.uniform(4.2, 6.0), rng.uniform(8.5, 13.0)
            bx("q_house", (x + 2.0, yy + w_ / 2, h_ / 2 - 0.2), (4.0, w_ - 0.05, h_), m[("wall", "column", "pipe")[k % 3]], r, 0.02)
            shutter("q_hshut", yy + 0.25, yy + w_ - 0.25, 2.85, m["shut"][(k + 1) % 3], r, x - 0.05)
            bx("q_awn", (x - 0.55, yy + w_ / 2, 3.05), (1.2, w_ - 0.2, 0.10), m["shut"][k % 3], r, 0.01, (0, -0.14, 0))
            if k % 3 == 0:                                      # a lit door between two shutters
                bx("q_hdoor", (x - 0.09, yy + w_ * 0.72, 1.12), (0.05, 0.95, 2.1), m["doorl"], r, 0)
                for j in range(5):
                    bx("q_hbar", (x - 0.13, yy + w_ * 0.72 - 0.44 + 0.22 * j, 1.12), (0.03, 0.03, 2.15), m["steel"], r, 0)
                for z_ in (0.10, 0.80, 1.50, 2.18):
                    bx("q_hbar", (x - 0.13, yy + w_ * 0.72, z_), (0.03, 1.0, 0.035), m["steel"], r, 0)
            for f in range(int((h_ - 3.6) / 2.9)):
                for q in range(2):
                    c_ = (x - 0.02, yy + w_ * (0.28 + 0.44 * q), 4.6 + 2.9 * f)
                    lit = rng.random()
                    bx("q_win", c_, (0.06, 1.25, 1.35), m["winw"] if lit < 0.24 else m["winc"] if lit < 0.38 else m["dark"], r, 0)
                    for j in range(6):
                        bx("q_cage", (x - 0.24, c_[1] - 0.62 + 0.25 * j, c_[2]), (0.02, 0.02, 1.4), m["steel"], r, 0)
                    bx("q_cage", (x - 0.24, c_[1], c_[2] - 0.7), (0.02, 1.35, 0.03), m["steel"], r, 0), bx("q_ac", (x - 0.28, c_[1] + 0.95, c_[2] - 0.5), (0.45, 0.62, 0.45), m["pipe"], r, 0.02)
            yy += w_
            k += 1
        for y, z, w, body, back in ((-1.5, 4.7, 0.80, "米麵", "yel"), (2.2, 5.4, 0.95, "永安藥局", "teal"), (5.6, 4.4, 0.78, "茶", "green"), (8.2, 5.6, 0.90, "福安", "blu"), (11.3, 4.8, 0.80, "豆花", "milk"), (14.2, 5.6, 0.9, "水果", "yel"), (17.4, 4.7, 0.8, "鎖", "teal"), (20.6, 5.5, 0.9, "冰茶", "green"), (24.2, 4.8, 0.9, "燈", "blu")):
            sign(m, r, (x - 0.75, y, z), w, w * 0.88 * len(body) + 0.12, body, back, 0.0, True)
            bx("q_arm", (x - 0.2, y, z + 0.3), (0.5, 0.05, 0.05), m["steel"], r, 0)
        # scooters, tails under the roof
        self.scoots = []
        for k, (y, c, dy) in enumerate(((4.45, "sc2", 0.05), (5.25, "sc0", -0.04), (6.05, "sc1", 0.03), (6.90, "sc3", -0.06), (8.75, "sc1", 0.04), (9.60, "sc2", -0.03), (10.5, "sc3", 0.06), (13.0, "sc0", 0.0), (13.9, "sc2", 0.05), (1.10, "sc3", -0.03), (0.25, "sc0", 0.05))):
            s = Scooter(m, c)
            s.place(1.86, y, dy, 0.0)
            s.root.parent = r
            self.scoots.append(s)
        for s in self.scoots:                                   # the front wheel stands on the lower road
            s.root.matrix_world = s.root.matrix_world @ rot(0.095, 4, "Y") @ tr((0, 0, -0.012))
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        # rain past the edge of the roof
        self.n = 3400
        q = np.random.default_rng(6)
        self.rr = q.random((self.n, 4))
        self.rain = E.solid("q_rain", np.zeros((self.n * 4, 3)), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(self.n)], m["rain"], None, False)
        self.rain.visible_shadow = False
        self.n2 = 260                                           # and where it lands
        self.rs = q.random((self.n2, 3))
        a = [2 * PI * i / 12 for i in range(13)]
        self.ring = np.array([(C(t) * k_, S(t) * k_) for t in a for k_ in (0.86, 1.0)])
        f = [(26 * i + 2 * j, 26 * i + 2 * j + 1, 26 * i + 2 * j + 3, 26 * i + 2 * j + 2) for i in range(self.n2) for j in range(12)]
        self.splash = E.solid("q_splash", np.zeros((self.n2 * 26, 3)), f, m["rain"], None, False)
        self.splash.visible_shadow = False
        self.lamps = [BZ.lamp(f"q_l{k}", "AREA", (0.80, 1.0, 0.88), 0.0, 0.9) for k in range(3)]
        for k, (o, y) in enumerate(zip(self.lamps, (1.4, 5.6, 9.8))):
            o.location = (-0.10, y, HT - 0.12)
        self.shop = BZ.lamp("q_ls", "AREA", (1.0, 0.68, 0.36), 0.0, 1.3)
        self.shop.matrix_world = tr((XW - 0.6, 5.6, 2.35)) @ (Vector((0.4, 5.6, 0.3)) - Vector((XW - 0.6, 5.6, 2.35))).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def _shop(self, m, r, a, b, rng):
        """A tea shop that is still open: a warm deep room, shelves of tins, a counter."""
        x0 = XW - 2.5
        bx("q_sback", (x0, (a + b) / 2, 1.3), (0.1, 4.2, 2.7), m["apron"], r, 0)
        for y in (a + 0.05, b - 0.05):
            bx("q_sside", (XW - 1.35, y, 1.3), (2.3, 0.08, 2.7), m["apron"], r, 0)
        bx("q_stop", (XW - 1.35, (a + b) / 2, 2.62), (2.4, 4.2, 0.08), m["ceil"], r, 0)
        for z in (0.55, 0.98, 1.41, 1.84, 2.27):
            bx("q_shelf", (x0 + 0.22, (a + b) / 2, z), (0.34, 3.9, 0.03), m["wood"], r, 0.003)
            y = a + 0.35
            while y < b - 0.3:
                q, h = rng.uniform(0.055, 0.085), rng.uniform(0.17, 0.30)
                lathe("q_teatin", ((q, 0), (q, h * 0.82), (q * 0.97, h * 0.83), (q * 0.97, h), (q * 0.2, h + 0.004)), rng.choice(m["tea"]), r, (x0 + 0.24, y, z + 0.016), 20)
                y += q * 2 + rng.uniform(0.02, 0.07)
        bx("q_count", (XW - 1.0, b - 1.15, 0.45), (0.50, 1.7, 0.90), m["wood"], r, 0.01), bx("q_ctop", (XW - 1.0, b - 1.15, 0.92), (0.58, 1.8, 0.04), m["wood"], r, 0.006)
        for k in range(2):
            bx("q_bulb", (XW - 1.2, a + 1.1 + 2.0 * k, 2.54), (0.5, 0.09, 0.05), m["warm"], r, 0.01)

    def set(self, on=True, t=0.0, k=1.0, shop=1.0, wet=True):
        show(self.obs, on)
        for q, o in enumerate(self.lamps):
            o.data.energy = (46, 30, 26)[q] * k if on else 0
        self.shop.data.energy = 70 * shop if on else 0
        self.rain.hide_render = self.rain.hide_viewport = self.splash.hide_render = self.splash.hide_viewport = not (on and wet)
        if not (on and wet):
            return
        r = self.rr
        x, y = 2.05 + 8.0 * r[:, 0] ** 1.3, -3.0 + 24.0 * r[:, 1]
        sp = 7.0 + 2.0 * r[:, 3]
        z = 7.0 - (r[:, 2] * 7.2 + sp * t) % 7.2
        ln, w = 0.16 + 0.10 * r[:, 3], 0.0016 + 0.0010 * r[:, 0]
        dx = 0.05
        P = np.stack([np.stack([x - w, y, z], 1), np.stack([x + w, y, z], 1), np.stack([x + w + dx * ln, y, z + ln], 1), np.stack([x - w + dx * ln, y, z + ln], 1)], 1)
        self.rain.data.vertices.foreach_set("co", P.reshape(-1, 3).astype(np.float32).ravel())
        self.rain.data.update()
        s = self.rs
        ph = (t * (1.6 + s[:, 2]) + 7 * s[:, 2]) % 1.0
        c = np.floor(t * (1.6 + s[:, 2]) + 7 * s[:, 2])
        px, py = 2.2 + 5.5 * ((s[:, 0] + 0.618 * c) % 1.0) ** 1.4, -2.0 + 16.0 * ((s[:, 1] + 0.381 * c) % 1.0)
        rad = (0.012 + 0.075 * ph) * (ph < 0.85)
        v = np.zeros((self.n2, 26, 3))
        v[:, :, 0], v[:, :, 1] = px[:, None] + rad[:, None] * self.ring[None, :, 0], py[:, None] + rad[:, None] * self.ring[None, :, 1]
        v[:, :, 2] = -0.146
        self.splash.data.vertices.foreach_set("co", v.reshape(-1, 3).astype(np.float32).ravel())
        self.splash.data.update()


class Fire(W.Fire):
    """The same small flames with one glow for all of them, so it does not turn white. glow: its strength."""

    def set(self, spots, t, cam, power=9.0, glow=0.35):
        super().set(spots, t, cam, power)
        for q, (_, halo) in enumerate(self.f):
            if q == 0 and spots:
                n = len(spots)
                c = [sum(p[i] for p in spots) / n for i in range(3)]
                big = max(p[3] for p in spots)
                halo((c[0], c[1], c[2] + 0.12 * big), cam, 0.55 * big, glow * (1 + 0.10 * S(8.1 * t)))
            else:
                halo((0, 0, -400), cam, 1, 0)


class Drum:
    """An old oil tin on bricks, with holes, and the paper money that goes into it."""

    def __init__(self, m, sc):
        r = self.root = H.empty("q_drum")
        x, y = DRUM
        lathe("q_drumw", ((0.225, 0.10), (0.232, 0.105), (0.232, 0.20), (0.238, 0.21), (0.232, 0.22), (0.232, 0.40), (0.238, 0.41), (0.232, 0.42), (0.232, 0.575), (0.240, 0.585), (0.232, 0.595), (0.222, 0.590), (0.222, 0.16), (0.0, 0.16)), m["tin"], r, (x, y, 0), 56, False)
        lathe("q_drumi", ((0.219, 0.585), (0.219, 0.300), (0.12, 0.33), (0.0, 0.345)), m["soot"], r, (x, y, 0), 48, False)
        for k in range(3):
            a = 2 * PI * k / 3 + 0.5
            bx("q_dbrick", (x + 0.17 * C(a), y + 0.17 * S(a), 0.05), (0.20, 0.10, 0.10), m["pipe"], r, 0.01, (0, 0, a))
        for z in (0.27, 0.34):
            for k in range(14):
                a = 2 * PI * (k + (0.5 if z > 0.3 else 0)) / 14
                o = K.disc("q_hole", 0.013, m["holes"], r, 0.0, 0.0008, 16)
                o.matrix_local = tr((x + 0.2328 * C(a), y + 0.2328 * S(a), z)) @ rot(a, 4, "Z") @ rot(PI / 2, 4, "Y")
        # the stack that is still waiting, on a stool
        sx, sy = x + 0.02, y + 0.62
        self.stool = (sx, sy)
        rng = random.Random(3)
        for q in range(26):
            bx("q_jp", (x - 0.44 + rng.uniform(-0.006, 0.006), y + 0.10 + rng.uniform(-0.006, 0.006), 0.262 + 0.0042 * q), (0.145, 0.200, 0.0036), m["jossp"], r, 0.0, (0, 0, rng.uniform(-0.06, 0.06)))
        bx("q_jgold", (x - 0.44, y + 0.10, 0.262 + 0.0042 * 26), (0.075, 0.075, 0.0012), m["gold"], r, 0.0), bx("q_jbox", (x - 0.44, y + 0.10, 0.13), (0.30, 0.34, 0.255), m["crate"], r, 0.01)
        self.sheets = []
        for q in range(4):                                      # the ones in the fire, half burnt
            a = 1.1 + 1.5 * q
            o = V.grid("q_jb", 10, 14, lambda u, v: ((u - 0.5) * 0.13, 0.02 * np.sin(3 * u) + 0.03 * v ** 2, (v - 0.5) * 0.18), m["jossp"])
            o.parent, o.matrix_local = r, tr((x + 0.09 * C(a), y + 0.09 * S(a), 0.43)) @ rot(a, 4, "Z") @ rot(0.4, 4, "X")
            self.sheets.append(o)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.fire = Fire(m, 6, sc, 9)
        self.ash = E.Specks("q_ash", 70, m["ember"], 0.0055, 4)
        self.r = np.random.default_rng(8).random((70, 5))

    def set(self, on, t, cam, k=1.0):
        show(self.obs, on)
        if not on:
            self.fire.set([], t, cam), self.ash.set(None)
            return
        x, y = DRUM
        P = [(x + 0.10 * C(a), y + 0.10 * S(a), 0.34 + 0.03 * S(2 * a), 0.92 - 0.10 * (j % 2), 1.0) for j, a in enumerate([2 * PI * i / 5 for i in range(5)])] + [(x, y, 0.36, 1.25, 1.0)]
        self.fire.set(P, t, cam, 20 * k, 0.38 * k)
        r = self.r
        u = (t * (0.30 + 0.25 * r[:, 0]) + r[:, 1]) % 1.0
        a = 6.28 * r[:, 2] + 2.4 * u + t * 0.4
        q = 0.05 + 0.40 * u ** 1.3 * (0.4 + r[:, 3])
        z = 0.55 + 1.75 * u
        P = np.stack([x + q * np.cos(a) + 0.20 * u, y + q * np.sin(a), z], 1)
        P[u > 0.45 + 0.5 * r[:, 4]] = (0, -400, 0)
        self.ash.set(P, 0.0)


# ---------------------------------------------------------------- the envelope
class Thread:
    """A thread through any points: set([places])."""
    N = 120

    def __init__(self, m, name="q_thr", r=0.0011):
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 3
        cu.splines.new("POLY").points.add(self.N - 1)
        cu.materials.append(m["thread"])
        self.o = bpy.data.objects.new(name, cu)
        bpy.context.scene.collection.objects.link(self.o)

    def set(self, P=None, r=None):
        show([self.o], P is not None)
        if P is None:
            return
        P = D.bez([Vector(p) for p in P], 160)
        L = np.cumsum([0] + [(b - a).length for a, b in zip(P, P[1:])])
        q = np.array([tuple(p) for p in P])
        s = np.linspace(0, L[-1], self.N)
        v = np.stack([np.interp(s, L, q[:, i]) for i in range(3)] + [np.ones(self.N)], 1)
        if r:
            self.o.data.bevel_depth = r
        self.o.data.splines[0].points.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update_tag()


def pillow(name, w, h, thick, m, par, up=1, y0=0.0):
    def f(u, v):
        q = (1 - np.abs(2 * u - 1) ** 5) * (1 - np.clip(1 - 2 * v, 0, 1) ** 7)          # shut at the sides and the bottom, open at the top
        return (u - 0.5) * w, y0 + (v - 0.5) * h, up * (0.0004 + thick / 2 * q + 0.0004 * V.nz(u * 5, v * 9, 1.0) * q)
    o = V.grid(name, 30, 50, f, m)
    if up < 0:
        o.data.flip_normals()
    o.parent = par
    return o


class Envelope:
    """Lies in x-y, its face up, its mouth at +Y. Full of money. open_: the flap; out: how far notes, hair and photograph stick out (0..1 each)."""
    W, L, T = 0.092, 0.176, 0.0150

    def __init__(self, m, name="q_env"):
        r = self.root = H.empty(name)
        w, l_ = self.W, self.L
        self.body = [pillow(name + "f", w, l_, self.T, m["red"], r), pillow(name + "b", w, l_, self.T, m["red"], r, -1)]
        self.face = [K.text(name + "t", "囍", 0.050, m["gold"], (0, 0.004, self.T / 2 + 0.0006), (0, 0, 0), r, 0.0003, SIGN)]
        for y in (-0.072, 0.074):
            self.face.append(bx(name + "l", (0, y, self.T / 2 * 0.62), (0.060, 0.0013, 0.0010), m["gold"], r, 0.0))
        self.flap = V.grid(name + "fl", 20, 12, lambda u, v: ((u - 0.5) * w * (1 - 0.30 * v ** 2), 0.034 * v, 0.0006 + 0.002 * np.sin(PI * v)), m["red"])
        self.flap.parent = r
        self.notes, self.hair, self.photo = [], H.empty(name + "h", r), H.empty(name + "p", r)
        rng = random.Random(6)
        for k in range(7):
            e = H.empty(name + "n", r)
            z = -0.0030 + 0.0009 * k
            bx(name + "nt", (0, 0, 0), (0.068, 0.150, 0.0007), m["note"], e, 0), bx(name + "nt", (0, 0.070, 0.0004), (0.060, 0.006, 0.0002), m["note2"], e, 0), bx(name + "nt", (0.018, 0.045, 0.0004), (0.022, 0.030, 0.0002), m["notew"], e, 0), bx(name + "nt", (-0.016, 0.050, 0.0004), (0.026, 0.0018, 0.0002), m["note2"], e, 0)
            self.notes.append((e, z, rng.uniform(-0.05, 0.05), rng.uniform(0.6, 1.0)))
        P = np.zeros((170, 14, 3))                              # a lock of long black hair, tied
        for i in range(170):
            a, q = rng.uniform(0, 2 * PI), rng.random() ** 0.5
            for j in range(14):
                u = j / 13
                w_ = 0.0022 + 0.0095 * u ** 1.4
                P[i, j] = (C(a) * q * w_ + 0.012 * S(2.6 * u) * u, 0.030 - 0.100 * u - 0.012 * rng.random() * u, S(a) * q * w_ * 0.45)
        P[:, :, 1] += 0.012
        E.ribbons(name + "hr", P, 0.0005 * np.ones(14), m["strand"], self.hair)
        D.tube(name + "ht", [Vector((0.0034 * C(a), 0.026 + 0.0007 * k / 8, 0.0028 * S(a))) for k, a in enumerate(np.linspace(0, 10 * PI, 90))], 0.0008, m["thread"], self.hair)
        bx(name + "ph", (0, 0, 0), (0.064, 0.090, 0.0007), m["photob"], self.photo, 0), printed(name + "pp", 0.057, 0.082, m["photom"], self.photo, 0.0006)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.mouth = Vector((0.012, l_ / 2, 0.002))

    def set(self, M=None, open_=0.0, cash=0.30, hair=None, photo=None, burnt=0.0):
        show(self.obs, M is not None)
        if M is None:
            return
        self.root.matrix_world = M
        self.flap.matrix_local = tr((0, self.L / 2 - 0.0005, -0.0060)) @ rot(-0.35, 4, "X")
        show([self.flap], bool(open_))
        for e, z, a, k in self.notes:
            e.matrix_local = tr((0.10 * a, 0.004 + 0.085 * cash * k, z)) @ rot(a * min(1, 2 * cash) * 0.8, 4, "Z")
        for e, q, z in ((self.hair, hair, 0.0092), (self.photo, photo, 0.0072)):
            show([o for o in fam(e) if o.type != "EMPTY"], q is not None)
            if q is not None:
                e.matrix_local = q if isinstance(q, Matrix) else tr((0, 0.02 + 0.10 * q, z))


# ---------------------------------------------------------------- she
class Bride:
    """Paper and bamboo, 1.52 m. Faces -Y. She has no joints to speak of: whoever carries her turns her."""

    def __init__(self, m):
        r = self.root = H.empty("bride")
        self.m = m
        tri = lambda a, n: 2 * abs(2 * ((a * n / (2 * PI)) % 1.0) - 1) - 1    # noqa: E731 - the folds are sharp: it is paper
        def cone(name, prof, folds, deep, mt, par, n=192, sq=0.80, seed=0, at=(0, 0, 0)):    # noqa: E306
            rows = []
            for z, q, dp in prof:
                rows.append([(at[0] + C(a) * q * (1 + deep * dp * tri(a, folds) + 0.010 * noise.noise((C(a) * 3 + seed, S(a) * 3, z * 9))), at[1] + S(a) * q * sq * (1 + deep * dp * tri(a, folds) + 0.010 * noise.noise((C(a) * 3, S(a) * 3 + seed, z * 9))), at[2] + z) for a in [2 * PI * i / n for i in range(n)]])
            o = D.loft(name, rows, mt, par, cap=False)
            for p in o.data.polygons:
                p.use_smooth = False
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.0025
            return o
        z = np.linspace(0, 1, 16)
        cone("b_skirt", [(0.030 + 0.80 * u, 0.310 - 0.175 * u ** 0.85, 1.0 - 0.55 * u) for u in z], 30, 0.055, m["redp"], r)
        cone("b_hem", [(0.050 + 0.045 * u, (0.310 - 0.175 * (0.025 + 0.056 * u) ** 0.85) * 1.012, 1.0) for u in (0, 1)], 30, 0.055, m["gold"], r)
        cone("b_hem", [(0.120 + 0.010 * u, (0.310 - 0.175 * (0.115 + 0.012 * u) ** 0.85) * 1.012, 1.0) for u in (0, 1)], 30, 0.055, m["gold"], r)
        cone("b_jacket", [(0.680 + 0.36 * u, 0.205 - 0.052 * u, 0.5 * (1 - u)) for u in z] + [(1.090, 0.156, 0), (1.130, 0.162, 0), (1.165, 0.150, 0), (1.195, 0.110, 0), (1.215, 0.060, 0), (1.222, 0.052, 0)], 14, 0.030, m["redp"], r, 120, 0.68)
        cone("b_jhem", [(0.690 + 0.030 * u, 0.2085 - 0.004 * u, 0.5) for u in (0, 1)], 14, 0.030, m["gold"], r, 120, 0.68)
        cone("b_collar", [(1.212, 0.053, 0), (1.258, 0.049, 0)], 6, 0.0, m["redp"], r, 48, 0.92), cone("b_collar", [(1.254, 0.0505, 0), (1.262, 0.0500, 0)], 6, 0.0, m["gold"], r, 48, 0.92)
        front = lambda z_: -float(np.interp(z_, (0.68, 1.04, 1.09, 1.13, 1.165, 1.195, 1.215), (0.205, 0.153, 0.156, 0.162, 0.150, 0.110, 0.060))) * 0.68 * 1.03 - 0.003    # noqa: E731
        rows = [[(x, front(z_) - 0.0008, z_) for x in (-0.0060, 0.0060)] for z_ in np.linspace(0.69, 1.205, 24)]
        D.loft("b_line", rows, m["gold"], r, cap=False, closed=False)
        for k in range(4):                                      # knots down the front
            z_ = 0.86 + 0.085 * k
            D.tube("b_knot", [Vector((x, front(z_) - 0.004 + 0.004 * abs(x) / 0.03, z_ + 0.004 * C(x * 160))) for x in np.linspace(-0.030, 0.030, 13)], 0.0026, m["gold"], r)
        md = H.empty("b_med", r)                                # the round sign on her breast
        md.matrix_local = tr((0, front(1.00) - 0.004, 0.985)) @ rot(PI / 2 - 0.12, 4, "X")
        K.disc("b_medal", 0.052, m["redd"], md, -0.0012, 0.0, 48), W_ring(md, 0.052, 0.0022, m["gold"]), K.text("b_medt", "囍", 0.066, m["gold"], (0, 0, 0.0006), (0, 0, 0), md, 0.0003, SIGN)
        self.arm = []
        for s in (-1, 1):
            e = H.empty("b_arm", r)
            e.location = (s * 0.150, 0.004, 1.150)
            cone("b_sleeve", [(0.030, 0.006, 0), (0.026, 0.026, 0), (0.012, 0.044, 0), (-0.012, 0.054, 0.1), (-0.10, 0.060, 0.3), (-0.22, 0.072, 0.5), (-0.34, 0.092, 0.9), (-0.40, 0.104, 1.0)], 13, 0.060, m["redp"], e, 104, 0.86, s), cone("b_cuff", [(-0.372, 0.1005, 0.95), (-0.402, 0.1060, 1.0)], 13, 0.060, m["gold"], e, 104, 0.86, s)
            D.tube("b_stick", [Vector((0.004, 0.006, -0.02)), Vector((0, 0.004, -0.47))], 0.0060, m["bamboo"], e), D.tube("b_stick", [Vector((-0.012, -0.004, -0.24)), Vector((0.010, 0.004, -0.455))], 0.0045, m["bamboo"], e)
            cone("b_news", [(-0.10, 0.026, 0), (-0.385, 0.030, 0), (-0.392, 0.022, 0)], 7, 0.05, m["news"], e, 42, 1.0, 5 + s)
            self._hand(m, e, s)
            self.arm.append(e)
        h = self.head = H.empty("b_head", r)
        h.location = (0, 0, 1.262)
        D.tube("b_neck", [Vector((0, 0, 1.18)), Vector((0, 0, 1.30))], 0.0085, m["bamboo"], r), lathe("b_neckp", ((0.034, -0.030), (0.031, 0.0), (0.033, 0.040)), m["paperskin"], h, n=24, cap=False)
        self._head(m, h)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def _hand(self, m, e, s):
        """Cut out of card, like a glove pattern: a palm, four fingers, a thumb."""
        pts = [(-0.016, 0.0), (-0.024, -0.030)]
        for k, (x, ln) in enumerate(((-0.0215, 0.060), (-0.0070, 0.068), (0.0075, 0.064), (0.0215, 0.050))):
            z0 = -0.066 - (0.004 if k in (1, 2) else 0)
            pts += [(x - 0.0060, z0)] + [(x - 0.0060 * C(a), z0 - ln - 0.006 * S(a) + 0.006) for a in np.linspace(0, PI, 7)] + [(x + 0.0060, z0)]
        pts += [(0.028, -0.040), (0.046, -0.062), (0.0515, -0.058), (0.0510, -0.050), (0.030, -0.014), (0.016, 0.0)]
        rows = [[(s * -x, y + 0.10 * (z / 0.13) ** 2 * 0.12, z - 0.452) for x, z in pts] for y in (-0.0012, 0.0012)]
        import bmesh
        bm = bmesh.new()
        a, b = ([bm.verts.new(p) for p in q] for q in rows)
        fs = [bm.faces.new(a), bm.faces.new(b[::-1])] + [bm.faces.new((a[i], b[i], b[(i + 1) % len(a)], a[(i + 1) % len(a)])) for i in range(len(a))]
        bmesh.ops.triangulate(bm, faces=fs[:2])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        D.obj("b_hand", bm, m["paperskin"], e, False)

    def _head(self, m, h):
        q, c = (0.084, 0.088, 0.112), Vector((0, -0.004, 0.128))
        n, k = 72, 60
        v, f = [], []
        for j in range(k + 1):
            p = PI * j / k
            for i in range(n):
                a = 2 * PI * i / n
                x, y, z = S(p) * C(a), S(p) * S(a), C(p)
                w = 1 - 0.20 * max(0, -z) ** 1.7                # a chin
                v.append((c.x + q[0] * x * w, c.y + q[1] * y * (1 - 0.08 * max(0, -z)), c.z + q[2] * z))
        for j in range(k):
            for i in range(n):
                f.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
        me = bpy.data.meshes.new("b_face")
        me.from_pydata(v, [], f)
        uv = me.uv_layers.new(name="uv")
        for l_ in me.loops:
            p = me.vertices[l_.vertex_index].co
            s = 1.0 if p.y < c.y + 0.02 else 6.0                # behind the ears there is only paper
            uv.data[l_.index].uv = (min(0.985, max(0.015, 0.5 + s * (p.x - c.x) / 0.200)), min(0.985, max(0.015, 0.5 + (p.z - c.z) / 0.250)))
        me.materials.append(m["facem"])
        for p in me.polygons:
            p.use_smooth = True
        me.validate()
        o = bpy.data.objects.new("b_face", me)
        o.parent = h
        bpy.context.scene.collection.objects.link(o)
        # hair: glossy black paper in strips, parted in the middle, a knot on top
        line = lambda a: 0.50 + 0.10 * C(a) ** 2 - 0.92 * min(1, abs(a) / 1.45) ** 2.2    # noqa: E731 - lowest edge (angle over the horizon) by direction
        rows = []
        for u in np.linspace(0, 1, 30):
            row = []
            for a in np.linspace(-PI, PI, 145)[:-1]:
                lo = line(a) if abs(a) < 1.45 else -0.42 - 0.12 * min(1, (abs(a) - 1.45) / 0.8)
                th = lo + (PI / 2 - lo) * u
                b = 1.045 + 0.030 * min(1, u * 5) + 0.012 * S(a * 26) * (1 - u) + 0.006 * noise.noise((a * 5, th * 4, 1))
                part = 0.018 * math.exp(-(a / 0.05) ** 2) * u
                row.append((c.x + q[0] * b * S(a) * C(th), c.y - q[1] * b * C(a) * C(th), c.z + q[2] * (b - part) * S(th)))
            rows.append(row)
        D.loft("b_hair", rows, m["hairp"], h, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.003
        for x, y, z, w in ((0, 0.018, 0.258, 1.0), (-0.052, 0.022, 0.236, 0.72), (0.052, 0.022, 0.236, 0.72)):
            rows = [[(x + C(a) * 0.040 * w * S(p) * (1 + 0.05 * S(9 * a + 5 * p)), y + S(a) * 0.036 * w * S(p), z + 0.030 * w * C(p)) for a in [2 * PI * i / 40 for i in range(40)]] for p in np.linspace(0.02, PI - 0.02, 20)]
            D.loft("b_knob", rows, m["hairp"], h)
        for x, y, z, w, yaw, pitch in ((-0.066, -0.040, 0.216, 1.0, -0.75, 0.35), (0.066, -0.040, 0.216, 1.0, 0.75, 0.35), (0.0, -0.034, 0.262, 0.90, 0.0, 0.45)):    # paper flowers
            e = H.empty("b_flow", h)
            e.matrix_local = tr((x, y, z)) @ rot(yaw, 4, "Z") @ rot(PI / 2 - pitch, 4, "X") @ Matrix.Scale(w, 4)
            for lay, (rad, up, np_) in enumerate(((0.032, 0.000, 8), (0.024, 0.005, 7), (0.015, 0.010, 6))):
                rows = [[(C(a) * rad * u * (0.80 + 0.20 * abs(C(np_ * a / 2))), S(a) * rad * u * (0.80 + 0.20 * abs(C(np_ * a / 2))), up + 0.012 * u ** 2 + 0.003 * S(np_ * a) * u) for a in [2 * PI * i / 64 + 0.3 * lay for i in range(64)]] for u in (0.05, 0.4, 0.75, 1.0)]
                D.loft("b_petal", rows, m["red" if lay % 2 == 0 else "redp"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0008
            K.disc("b_eye", 0.0050, m["gold"], e, 0.012, 0.016, 16)
        fan = []                                                # a comb of gold paper rays
        for k_ in range(13):
            a = PI * (0.14 + 0.72 * k_ / 12)
            rr = 0.062 + 0.012 * (k_ % 2)
            fan.append([(C(a) * u, 0.030 + 0.006 * u / 0.06, 0.262 + S(a) * u * 0.92) for u in np.linspace(0.026, rr, 5)])
        E.ribbons("b_comb", np.array(fan), 0.0046 * np.array((0.6, 0.8, 1.0, 1.0, 0.15)), m["gold"], h)
        self.drops = []
        for s in (-1, 1):                                       # strings of gold paper beads beside her face
            for j, (x, y) in enumerate(((0.081, -0.030), (0.088, -0.012))):
                e = H.empty("b_drop", h)
                e.location = (s * x, y, 0.178)
                for i in range(6 - j):
                    lathe("b_bead", ((0.0006, 0.0052), (0.0040, 0.0030), (0.0048, 0.0), (0.0040, -0.0030), (0.0006, -0.0052)), m["gold"], e, (0, 0, -0.006 - 0.0125 * i), 12)
                D.tube("b_beadl", [Vector((0, 0, 0)), Vector((0, 0, -0.08))], 0.0005, m["gold"], e)
                self.drops.append(e)

    def set(self, M=None, turn=0.0, nod=0.0, tilt=0.0, arms=((0.10, 0.12), (0.10, 0.12)), sway=0.0, t=0.0):
        """arms: (forward, out) for the left and the right of the picture's figure. Everything creaks a little when she sways."""
        show(self.obs, M is not None)
        if M is None:
            return
        self.root.matrix_world = M @ rot(sway, 4, "Y")
        for e, s, (fw, ou) in zip(self.arm, (-1, 1), arms):
            e.matrix_local = tr((s * 0.150, 0.004, 1.150)) @ rot(-fw, 4, "X") @ rot(-s * ou, 4, "Y")
        self.head.matrix_local = tr((0, 0, 1.262)) @ rot(turn, 4, "Z") @ rot(nod, 4, "X") @ rot(tilt, 4, "Y")
        for i, e in enumerate(self.drops):
            e.rotation_euler = (-nod * 0.8 + 0.05 * S(2.1 * t + i), -tilt * 0.8 - sway + 0.07 * S(1.7 * t + 2 * i), 0)


def W_ring(par, r, q, m):
    rows = [[((r + q * C(b)) * C(a), (r + q * C(b)) * S(a), q * S(b)) for b in [2 * PI * j / 8 for j in range(8)]] for a in [2 * PI * i / 64 for i in range(65)]]
    return D.loft("b_ring", rows, m, par, cap=False)


# ---------------------------------------------------------------- the living
def shaved(g):
    """No moustache and short hair for one of the men from the woods."""
    import bmesh
    o = [q for q in g.head.children if q.name.startswith("l_beard")][0]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = []
    for f in bm.faces:
        v = f.calc_center_median() - g.hc
        if (v.y < -0.045 and v.z < -0.004) or v.z < -0.022:
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return g


def people(m):
    """Her father, her mother, and the one who burns the paper."""
    m = dict(m, old=m["oldskin"], skinm=m["manskin"])
    f = TI.Logger(dict(m, wool1=m["vest"], pants=m["slacks"], boot=m["dark"], band=m["steel"]), "fa", 1.02, "wool1", "pants", "cap", "vest", "greyw", 0.0, 31, 9000)
    g = R.Girl(dict(m, dress=m["dressm"], knit=m["cardim"], hair=m["greyw"]), "mo", False, True, dict(bun=5200), 34)
    g.wear("bun", True)
    k = TI.Logger(dict(m, wool1=m["shirt"], pants=m["slacks"], boot=m["dark"], band=m["steel"]), "kp", 0.98, "wool1", "pants", "cap", "shirt", "darkw", 0.0, 37, 9000)
    return shaved(f), g, shaved(k)


def daughter(m):
    """The girl in the photograph."""
    g = R.Girl(dict(m, dress=m["milkd"], knit=m["bluek"], hair=m["darkw"]), "da", False, False, dict(long=5200), 41)
    g.wear("long", True)
    return g


class Frame:
    """Her picture in a small wooden frame. The middle at the origin, it looks to -Y."""

    def __init__(self, m):
        r = self.root = H.empty("q_frame")
        w, h = 0.128, 0.184
        for c, s in (((0, 0, h / 2), (w + 0.022, 0.014, 0.016)), ((0, 0, -h / 2), (w + 0.022, 0.014, 0.016)), ((-w / 2, 0, 0), (0.016, 0.014, h)), ((w / 2, 0, 0), (0.016, 0.014, h))):
            bx("q_frm", c, s, m["wood"], r, 0.003)
        bx("q_frb", (0, 0.003, 0), (w, 0.005, h), m["wood"], r, 0)
        o = printed("q_frp", w - 0.008, h - 0.008, m["photom"], r, 0)
        o.matrix_local = tr((0, -0.0012, 0)) @ rot(PI / 2, 4, "X")
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, M=None):
        show(self.obs, M is not None)
        if M is not None:
            self.root.matrix_world = M


class Feet:
    """Your own bare feet, jeans rolled up. set([matrix of each foot on the floor])."""

    def __init__(self, m):
        self.e = [H.empty("q_ft") for _ in (0, 1)]
        for e, s in zip(self.e, (-1, 1)):
            B.foot(e, s, m["me"], m["men"])
            rows = []
            for j in range(60):
                u = j / 59
                z, r = 0.185 + 0.90 * u, 0.066 + 0.034 * u + (0.005 if u < 0.06 else 0)
                rows.append([(C(a) * r * (1 + 0.030 * noise.noise((C(a) * 2, S(a) * 2, z * 14 + s))), 0.026 + 0.02 * u + S(a) * r * 1.08, z) for a in [2 * PI * i / 54 for i in range(54)]])
            D.loft("q_jean", rows, m["jeans"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004

    def set(self, Ms=None):
        for k, e in enumerate(self.e):
            e.matrix_world = FAR if Ms is None else Ms[k]
            show([o for o in fam(e) if o.type != "EMPTY"], Ms is not None)


# ---------------------------------------------------------------- where you live
class Mail:
    """A row of steel letter boxes in the entrance."""
    SLOT = Vector((MX + 0.165, 0.905, 1.512))

    def __init__(self, m):
        r = self.root = H.empty("q_mailr")
        bx("q_mw", (MX, 1.10, 1.3), (4.0, 0.2, 2.8), m["hall"], r, 0), bx("q_mt", (MX, 0.995, 0.50), (4.0, 0.02, 1.0), m["column"], r, 0), Q.plane("q_mf", MX - 2, MX + 2, -3, 1.0, 0.0, m["htile"], par=r), bx("q_mside", (MX + 1.5, -0.5, 1.3), (0.1, 3.2, 2.8), m["hall"], r, 0)
        for i in range(4):
            for j in range(4):
                x, z = MX - 0.495 + 0.33 * i, 1.00 + 0.225 * j
                bx("q_mb", (x, 0.955, z), (0.320, 0.09, 0.215), m["mail"], r, 0.006), bx("q_ms", (x, 0.9085, z + 0.062), (0.205, 0.004, 0.020), m["dark"], r, 0.0), bx("q_ml", (x, 0.905, z + 0.078), (0.225, 0.012, 0.006), m["steel"], r, 0.002)
                bx("q_mn", (x - 0.095, 0.9085, z - 0.030), (0.060, 0.003, 0.034), m["white"], r, 0.001), K.text("q_mnt", str(201 + 100 * j + i), 0.024, m["ink"], (x - 0.095, 0.9065, z - 0.031), (PI / 2, 0, 0), r, 0.0002, SIGN)
                o = K.disc("q_mk", 0.009, m["steel"], r, 0, 0.006, 20)
                o.matrix_local = tr((x + 0.110, 0.910, z - 0.030)) @ rot(PI / 2, 4, "X")
        bx("q_mtb", (MX, 0.93, 2.30), (1.3, 0.10, 0.06), m["white"], r, 0.01), D.tube("q_mtu", [Vector((MX - 0.58, 0.86, 2.28)), Vector((MX + 0.58, 0.86, 2.28))], 0.016, m["tube"], r)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.lamp = BZ.lamp("q_mla", "AREA", (0.84, 1.0, 0.90), 0.0, 0.8)
        self.lamp.matrix_world = tr((MX, 0.35, 2.35)) @ (Vector((0, 0.5, -1.0))).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def set(self, on=True):
        show(self.obs, on)
        self.lamp.data.energy = 15 if on else 0


class Room:
    """The inside of your own front door. A gap of two centimetres under it, and the light of the stairs."""

    def __init__(self, m, rng):
        r = self.root = H.empty("q_room")
        x0, x1 = HX - 1.55, HX + 1.65
        w, h = 0.94, 2.06
        Q.plane("q_rf", x0, x1, -1.0, DY + 0.8, 0.0, m["htile"], par=r), Q.plane("q_rc", x0, x1, -1.0, DY, 2.62, m["ceil"], par=r, up=-1)
        a, b = DXC - w / 2, DXC + w / 2
        bx("q_rw", ((x0 + a) / 2 - 0.02, DY + 0.06, 1.31), (a - x0 - 0.04, 0.12, 2.62), m["hall"], r, 0), bx("q_rw", ((x1 + b) / 2 + 0.02, DY + 0.06, 1.31), (x1 - b - 0.04, 0.12, 2.62), m["hall"], r, 0), bx("q_rw", (DXC, DY + 0.06, (h + 0.05 + 2.62) / 2), (w + 0.08, 0.12, 2.62 - h - 0.05), m["hall"], r, 0)
        bx("q_rs", (x0 - 0.05, 2.0, 1.31), (0.1, 6.2, 2.62), m["hall"], r, 0), bx("q_rs", (x1 + 0.05, 2.0, 1.31), (0.1, 6.2, 2.62), m["hall"], r, 0), bx("q_rb", (HX, -1.05, 1.31), (3.4, 0.1, 2.62), m["hall"], r, 0)
        for x in (a - 0.035, b + 0.035):
            bx("q_fr", (x, DY - 0.005, h / 2 + 0.02), (0.075, 0.17, h + 0.05), m["frame"], r, 0.006)
        bx("q_fr", (DXC, DY - 0.005, h + 0.055), (w + 0.145, 0.17, 0.075), m["frame"], r, 0.006)
        bx("q_dr", (DXC, DY + 0.035, 0.024 + (h - 0.024) / 2), (w - 0.006, 0.045, h - 0.024), m["door"], r, 0.004)
        for zc, zh in ((1.47, 0.92), (0.54, 0.74)):             # two pressed panels
            for dx, dz, sx, sz in ((0, zh / 2, w - 0.26, 0.018), (0, -zh / 2, w - 0.26, 0.018), ((w - 0.26) / 2, 0, 0.018, zh), (-(w - 0.26) / 2, 0, 0.018, zh)):
                bx("q_dp", (DXC + dx, DY + 0.010, zc + dz), (sx, 0.012, sz), m["door"], r, 0.005)
        lathe("q_peep", ((0.016, 0.0), (0.016, 0.006), (0.010, 0.008), (0.009, 0.004)), m["steel"], r, n=24).matrix_local = tr((DXC, DY + 0.012, 1.50)) @ rot(PI / 2, 4, "X")
        bx("q_lock", (b - 0.085, DY - 0.002, 1.02), (0.075, 0.030, 0.17), m["steel"], r, 0.008), D.tube("q_knob", [Vector((b - 0.085, DY - 0.015, 0.985)), Vector((b - 0.085, DY - 0.062, 0.985)), Vector((b - 0.115, DY - 0.068, 0.985)), Vector((b - 0.200, DY - 0.066, 0.985))], 0.0095, m["steel"], r)
        bx("q_bolt", (b - 0.060, DY + 0.002, 1.28), (0.115, 0.024, 0.040), m["steel"], r, 0.006)
        D.tube("q_chain", [Vector((b - 0.11, DY - 0.012, 1.285)), Vector((b - 0.05, DY - 0.022, 1.235)), Vector((b + 0.035, DY - 0.095, 1.285))], 0.0045, m["steel"], r)
        # the stairs outside: one strip of light, and whoever stands in it
        self.slit = bx("q_slit", (DXC, DY + 0.105, 0.0118), (w - 0.02, 0.004, 0.0228), m["slit"], r, 0)
        self.shoe = [bx("q_shoe", (DXC + dx, DY + 0.080, 0.0118), (0.105, 0.030, 0.0236), m["dark"], None, 0) for dx in (-0.075, 0.075)]
        # a shelf for shoes, the slippers everybody has, a calendar
        for z in (0.03, 0.24, 0.45):
            bx("q_rack", (HX + 1.36, DY - 0.62, z), (0.34, 0.92, 0.022), m["wood"], r, 0.004)
        for y in (DY - 1.07, DY - 0.17):
            bx("q_rack", (HX + 1.36, y, 0.24), (0.34, 0.022, 0.46), m["wood"], r, 0.004)
        for k, (x, y, a_, z) in enumerate(((HX - 1.13, DY - 0.42, 0.10, 0), (HX - 1.005, DY - 0.40, 0.02, 0), (HX + 1.34, DY - 0.86, PI / 2, 0.041), (HX + 1.34, DY - 0.73, PI / 2, 0.041), (HX + 1.34, DY - 0.46, PI / 2, 0.251), (HX + 1.34, DY - 0.33, PI / 2, 0.251))):
            self._slipper(m, r, x, y, a_, z, k < 2)
        bx("q_cal", (HX + 0.90, DY - 0.008, 1.52), (0.24, 0.012, 0.36), m["white"], r, 0.003), K.text("q_calt", "10", 0.15, m["ink"], (HX + 0.90, DY - 0.016, 1.50), (PI / 2, 0, 0), r, 0.0002, SIGN), bx("q_calh", (HX + 0.90, DY - 0.016, 1.665), (0.24, 0.010, 0.050), m["stool"], r, 0.003)
        # a stool with a steel bowl, a lighter
        bxs, bys, bz = BOWL
        bx("q_st", (bxs, bys, bz - 0.030), (0.40, 0.34, 0.030), m["stool"], r, 0.012)
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx("q_stl", (bxs + sx * 0.155, bys + sy * 0.125, (bz - 0.04) / 2), (0.040, 0.040, bz - 0.04), m["stool"], r, 0.008, (sy * 0.05, -sx * 0.05, 0))
        lathe("q_bowl", ((0.055, 0.0), (0.060, 0.002), (0.100, 0.030), (0.128, 0.068), (0.134, 0.071), (0.130, 0.073), (0.124, 0.070), (0.096, 0.034), (0.058, 0.008), (0.001, 0.007)), m["steel"], r, (bxs - 0.02, bys, bz - 0.014), 56, False)
        bx("q_lit", (bxs + 0.160, bys - 0.080, bz - 0.006), (0.024, 0.075, 0.012), m["crate"], r, 0.005), bx("q_litm", (bxs + 0.160, bys - 0.036, bz - 0.006), (0.022, 0.014, 0.011), m["steel"], r, 0.002)
        # a window on the left with the wet street behind it
        self.win = bx("q_wi", (x0 + 0.004, 2.95, 1.50), (0.012, 1.05, 1.15), m["teal"], r, 0)
        for y in (2.42, 2.95, 3.48):
            bx("q_wis", (x0 + 0.018, y, 1.50), (0.03, 0.045, 1.22), m["steel"], r, 0.004)
        for z in (0.91, 2.09):
            bx("q_wis", (x0 + 0.018, 2.95, z), (0.03, 1.12, 0.045), m["steel"], r, 0.004)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]
        self.m = m
        self.stairs = BZ.lamp("q_lst", "AREA", (0.96, 0.92, 0.70), 0.0, 0.4)

    def _slipper(self, m, r, x, y, a, z, big):
        e = H.empty("q_slp", r)
        e.matrix_local = tr((x, y, z)) @ rot(a, 4, "Z")
        out = [(0.043 * (1 + 0.16 * S(t)) * C(t), 0.126 * S(t)) for t in [2 * PI * i / 40 for i in range(40)]]
        D.loft("q_sls", [[(px * q, py * (1 - (1 - q) * 0.4), zz) for px, py in out] for q, zz in ((0.96, 0.0), (1.0, 0.005), (1.0, 0.018), (0.96, 0.022), (0.01, 0.020))], m["slip"], e)
        for y0 in (0.012, 0.050):
            rows = [[(0.050 * C(t), y0 + dy, 0.012 + 0.046 * S(t)) for dy in (0.0, 0.032)] for t in np.linspace(0, PI, 24)]
            D.loft("q_slb", rows, m["slipb"], e, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.005

    def set(self, on=True, feet=None, day=0.0):
        """feet: how far apart from the middle of the door whoever is outside stands, None: nobody."""
        show(self.obs, on), show(self.shoe, on and feet is not None)
        self.m["slitk"].inputs["Emission Strength"].default_value = 6.0 - 3.0 * day
        self.win.data.materials[0] = self.m["day" if day > 0.5 else "teal"]
        if feet is not None:
            for o, dx in zip(self.shoe, (-0.078, 0.078)):
                o.location.x = DXC + dx + feet


class Broom:
    """A plain broom with green bristles. Its sweeping edge is at the origin, bristles toward -Z, the stick goes up +Z."""

    def __init__(self, m):
        r = self.root = H.empty("q_broom")
        D.tube("q_brs", [Vector((0, 0, 0.16)), Vector((0, 0, 1.30))], 0.0115, m["bamboo"], r)
        D.loft("q_brh", [[(C(a) * w, S(a) * d, z) for a in [2 * PI * i / 40 for i in range(40)]] for z, w, d in ((0.200, 0.016, 0.016), (0.170, 0.030, 0.018), (0.135, 0.105, 0.021), (0.095, 0.118, 0.022), (0.092, 0.100, 0.018))], m["stool"], r)
        q = np.random.default_rng(3)
        n = 1500
        u, w = q.uniform(-1, 1, n), q.uniform(-1, 1, n)
        k = np.linspace(0, 1, 6)
        P = np.zeros((n, 6, 3))
        for j, s in enumerate(k):
            P[:, j] = np.stack([u * (0.108 + 0.030 * s) + 0.003 * np.sin(9 * u + 4 * s), w * (0.017 + 0.011 * s), 0.098 - (0.098 - 0.004 * q.random(n)) * s], 1)
        E.ribbons("q_brb", P, 0.0009 * np.ones(6), m["brush"], r)
        self.obs = [o for o in fam(r) if o.type != "EMPTY"]

    def set(self, M=None):
        show(self.obs, M is not None)
        if M is not None:
            self.root.matrix_world = M

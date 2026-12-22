"""A black sea in the fog (Nightmare Minutes EP18): a small wooden boat, one paper lantern, a grandfather in a sashiko coat, two ladles,
blue fires on the water, and the drowned, who hold on to the boat and ask."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import hunan as HU  # noqa: E402
import rider as R  # noqa: E402
import timber as W  # noqa: E402
import village as V  # noqa: E402

C, S, PI = math.cos, math.sin, math.pi
tr, rot, FAR, fam, ease = W.tr, W.rot, W.FAR, W.fam, W.ease
AIR = 0.060

# the boat: y, half width at the top, half width of the bottom, height of the rail, height of the bottom
RIB = ((-2.75, 0.045, 0.020, 0.90, 0.30), (-2.45, 0.185, 0.070, 0.75, 0.10), (-2.0, 0.355, 0.170, 0.62, -0.03), (-1.4, 0.510, 0.300, 0.535, -0.10), (-0.4, 0.610, 0.400, 0.480, -0.13), (0.6, 0.620, 0.420, 0.470, -0.13),
       (1.6, 0.575, 0.380, 0.500, -0.12), (2.4, 0.500, 0.320, 0.560, -0.08))
FLOOR, SEAT = 0.080, 0.62                                       # height of the floor boards, and where he sits
BEAMS = (-1.45, -0.42, SEAT, 1.70)
TIP = Vector((0.24, -0.62, 1.66))                               # where the lantern hangs from


def rib(y):
    """Half width at the top and at the bottom, height of the rail and of the bottom: one smooth line through the ribs."""
    y = min(2.4, max(-2.75, y))
    i = next(k for k in range(len(RIB) - 1) if y <= RIB[k + 1][0])
    a, b = RIB[i], RIB[i + 1]
    h = b[0] - a[0]
    u = (y - a[0]) / h

    def tan(k, c):
        p, q = RIB[max(0, k - 1)], RIB[min(len(RIB) - 1, k + 1)]
        return (q[c] - p[c]) / (q[0] - p[0]) * h
    return [a[c] * (2 * u ** 3 - 3 * u * u + 1) + tan(i, c) * (u ** 3 - 2 * u * u + u) + b[c] * (3 * u * u - 2 * u ** 3) + tan(i + 1, c) * (u ** 3 - u * u) for c in range(1, 5)]


def rail(s, y, dz=0.0):
    """The top of the boat's side."""
    w, _, g, _ = rib(y)
    return Vector((s * w, y, g + dz))


def side(s, y, z):
    """The outer face of the planks at a height."""
    w, c, g, b = rib(y)
    u = (z - b) / (g - b)
    return Vector((s * (c + (w - c) * u + 0.022), y, z))


# ---------------------------------------------------------------- materials
def _nodes(m):
    nt = m.node_tree
    return nt, (lambda k: nt.nodes.new(k)), nt.links.new


def _math(nt, op, a, b=None):
    q = nt.nodes.new("ShaderNodeMath")
    q.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            q.inputs[i].default_value = v
        else:
            nt.links.new(v, q.inputs[i])
    return q.outputs[0]


def sashiko(name, a, b, thread):
    """Dark blue cotton with rows of small white stitches, every other row shifted by half a stitch."""
    m = D.mat(name, a, 1.0, b, 60, 0.4)
    nt, N, ln = _nodes(m)
    bs = nt.nodes["Principled BSDF"]
    tc, src = next(n for n in nt.nodes if n.type == "TEX_COORD"), bs.inputs["Base Color"].links[0].from_socket
    sx = N("ShaderNodeSeparateXYZ")
    ln(tc.outputs["Object"], sx.inputs[0])
    u = _math(nt, "ADD", sx.outputs["X"], _math(nt, "MULTIPLY", sx.outputs["Y"], 0.85))
    v = _math(nt, "DIVIDE", sx.outputs["Z"], 0.0215)
    row = _math(nt, "FLOOR", v)
    ln1 = _math(nt, "LESS_THAN", _math(nt, "FRACT", v), 0.17)
    ln2 = _math(nt, "LESS_THAN", _math(nt, "FRACT", _math(nt, "ADD", _math(nt, "DIVIDE", u, 0.0150), _math(nt, "MULTIPLY", row, 0.5))), 0.60)
    k = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", ln1, ln2), 0.80)
    mi = N("ShaderNodeMix")
    mi.data_type = "RGBA"
    mi.inputs["B"].default_value = (*thread, 1)
    ln(k, mi.inputs["Factor"]), ln(src, mi.inputs["A"]), ln(mi.outputs["Result"], bs.inputs["Base Color"])
    return m


def _wet(m, rough=0.22, spec=0.6):
    q = m.node_tree.nodes["Principled BSDF"].inputs
    q["Roughness"].default_value, q["Specular IOR Level"].default_value = rough, spec
    return m


def _wood(name, a, b, along, scale=1.0, bump=0.7):
    st = [38.0, 38.0, 38.0]
    st["xyz".index(along)] = 1.7
    m = E._straw(name, a, b, tuple(q * scale for q in st))
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.68
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.35
    return m


def _stream():
    """Water in the air: mostly clear, with bright edges."""
    m = bpy.data.materials.new("u_stream")
    m.use_nodes = True
    nt, N, ln = _nodes(m)
    b = nt.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Specular IOR Level"].default_value = (0.42, 0.56, 0.62, 1), 0.06, 1.0
    b["Alpha"].default_value = 0.62
    return m


def _fire():
    """A cold flame: white at the root, blue, clear at the edges."""
    m = bpy.data.materials.new("u_fire")
    m.use_nodes = True
    nt, N, ln = _nodes(m)
    nt.nodes.clear()
    tc, sx, rp, lw, em, tp, mx, ou = (N(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeLayerWeight", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    ln(tc.outputs["Object"], sx.inputs[0])
    z = _math(nt, "DIVIDE", sx.outputs["Z"], 0.36)
    ln(z, rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.02, (0.02, 0.16, 0.42, 1), 0.95, (0.02, 0.16, 0.60, 1)
    q = rp.color_ramp.elements.new(0.22)
    q.color = (0.36, 0.86, 1.0, 1)
    q = rp.color_ramp.elements.new(0.50)
    q.color = (0.06, 0.46, 0.95, 1)
    lw.inputs["Blend"].default_value = 0.35
    f = _math(nt, "MULTIPLY", _math(nt, "POWER", _math(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), 1.6), _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", _math(nt, "POWER", _math(nt, "MAXIMUM", z, 0.0), 2.0), 0.75)))
    ln(rp.outputs[0], em.inputs["Color"]), ln(f, mx.inputs["Fac"]), ln(tp.outputs[0], mx.inputs[1]), ln(em.outputs[0], mx.inputs[2]), ln(mx.outputs[0], ou.inputs["Surface"])
    em.inputs["Strength"].default_value = 5.5
    return m


def mats():
    m = W.mats()
    a = lambda q, k=AIR: BI.air(q, k)    # noqa: E731
    m.update(
        hull=a(_wood("u_hull", (0.150, 0.106, 0.070), (0.060, 0.042, 0.029), "y")), plank=a(_wood("u_plank", (0.205, 0.148, 0.098), (0.090, 0.064, 0.043), "x")), beam=a(_wood("u_beam", (0.185, 0.130, 0.084), (0.080, 0.056, 0.038), "x")),
        post=a(_wood("u_post", (0.130, 0.092, 0.062), (0.054, 0.039, 0.028), "z")), copper=a(BI._metal(D.mat("u_copper", (0.090, 0.170, 0.135), 0.6, (0.115, 0.070, 0.045), 20, 0.4), 0.5)),
        bamboo=a(D.mat("u_bamboo", (0.300, 0.225, 0.095), 0.45, (0.185, 0.135, 0.055), 5, 0.15)), hinoki=a(_wood("u_hinoki", (0.62, 0.440, 0.255), (0.42, 0.275, 0.150), "z", 1.6)), hinokih=a(_wood("u_hinokih", (0.56, 0.390, 0.220), (0.37, 0.240, 0.130), "y", 1.6)),
        bark2=a(D.mat("u_cherry", (0.130, 0.042, 0.026), 0.45, (0.070, 0.024, 0.016), 30, 0.2)), drift=a(_wet(_wood("u_drift", (0.062, 0.056, 0.050), (0.022, 0.021, 0.020), "x", 1.5), 0.34, 0.6)), barnacle=a(D.mat("u_barnacle", (0.50, 0.49, 0.44), 0.8, (0.29, 0.29, 0.26), 160, 0.6)),
        indigo=a(sashiko("u_indigo", (0.030, 0.050, 0.118), (0.017, 0.028, 0.072), (0.56, 0.56, 0.50))), indigo2=a(D.mat("u_indigo2", (0.028, 0.038, 0.074), 1.0, (0.016, 0.022, 0.046), 120, 0.4)), collar=a(D.mat("u_collar", (0.012, 0.014, 0.022), 0.9, (0.007, 0.008, 0.013), 120, 0.3)),
        towel=a(D.mat("u_towel", (0.60, 0.585, 0.53), 1.0, (0.43, 0.42, 0.385), 90, 0.5)), rope=a(D.mat("u_rope", (0.36, 0.275, 0.155), 1.0, (0.22, 0.165, 0.090), 90, 0.7)), straw=a(D.mat("u_strawm", (0.42, 0.33, 0.17), 0.9, (0.25, 0.19, 0.09), 20, 0.3)),
        pale=a(_wet(D.mat("u_pale", (0.340, 0.425, 0.420), 0.3, (0.205, 0.285, 0.300), 26, 0.35))), palen=a(_wet(D.mat("u_palen", (0.130, 0.165, 0.160), 0.3, (0.070, 0.090, 0.090), 40), 0.2)), wethair=a(_wet(D.mat("u_wethair", (0.0100, 0.0125, 0.0140), 0.2, (0.0050, 0.0060, 0.0075), 60), 0.20, 0.9)),
        stream=_stream(), fire=_fire(), shroud=a(_wet(D.mat("u_shroud", (0.040, 0.056, 0.062), 0.35, (0.018, 0.026, 0.030), 40, 0.5), 0.34, 0.6)), dress=D.mat("u_none", (0, 0, 0)))
    m["seaw"] = _wet(D.mat("u_seaw", (0.006, 0.014, 0.018), 0.06, (0.004, 0.010, 0.014), 14, 0.25), 0.05, 0.9)
    m["cloudy"], m["cloudyk"] = V.emit("u_cloudy", (0.62, 0.86, 0.88), 0.0)
    q = m["cloudy"].node_tree.nodes["Principled BSDF"].inputs
    q["Base Color"].default_value, q["Roughness"].default_value = (0.50, 0.60, 0.60, 1), 0.08
    return m


# ---------------------------------------------------------------- the sea
def sea(m):
    """Black water. Returns set(time)."""
    q = D.mat("u_sea", (0.0030, 0.0085, 0.0120), 0.075)
    nt, N, ln = _nodes(q)
    b = nt.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.75
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    hs, ws = None, []
    for k, (sc, st, amp, det) in enumerate((((0.55, 1.25, 1), 1.0, 1.0, 2), ((1.0, 1.9, 1), 3.4, 0.28, 3), ((1.3, 1.0, 1), 11.0, 0.055, 2))):
        mp, no = N("ShaderNodeMapping"), N("ShaderNodeTexNoise")
        mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = sc, (0, 0, 0.35 + 0.5 * k)
        no.noise_dimensions = "4D"
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = st, det
        ln(tc.outputs["Object"], mp.inputs[0]), ln(mp.outputs[0], no.inputs["Vector"])
        h = _math(nt, "MULTIPLY", no.outputs["Fac"], amp)
        hs = h if hs is None else _math(nt, "ADD", hs, h)
        ws.append((no.inputs["W"], (0.32, 0.55, 0.9)[k]))
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, 0.115
    ln(hs, bp.inputs["Height"]), ln(bp.outputs["Normal"], b.inputs["Normal"])
    BI.air(q, AIR)
    V.grid("u_water", 2, 2, lambda u, v: (-260 + 520 * u, -260 + 520 * v, 0 * u), q)

    def put(t):
        for w, sp in ws:
            w.default_value = sp * t
    return put


# ---------------------------------------------------------------- the boat
def _beam(name, secs, m, par):
    """secs: a list of four-cornered cross sections."""
    v = [p for s in secs for p in s]
    n = len(secs)
    f = [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(n - 1) for i in range(4)] + [(3, 2, 1, 0), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    o = E.solid(name, v, f, m, par, False)
    q = o.modifiers.new("b", "BEVEL")
    q.width, q.segments, q.limit_method = 0.005, 2, "ANGLE"
    return o


class Boat:
    def __init__(self, name, m, sc, pole=True):
        e = self.root = H.empty(name)
        ys = np.linspace(-2.75, 2.4, 70)
        r = random.Random(3)
        for s in (-1, 1):                                       # two broad planks a side, the upper one over the lower
            for nm, u0, u1, out in (("b_plank1", 0.0, 0.56, 0.0), ("b_plank2", 0.50, 1.0, 0.017)):
                secs = []
                for y in ys:
                    w, c, g, b = rib(y)
                    p = [(s * (c + (w - c) * u + d + out), y, b + (g - b) * u) for u, d in ((u0, -0.012), (u0, 0.012), (u1, 0.012), (u1, -0.012))]
                    secs.append(p if s > 0 else p[::-1])
                _beam(nm, secs, m["hull"], e)
            secs = []
            for y in ys:
                w, _, g, _ = rib(y)
                p = [(s * (w + d), y, g + z) for d, z in ((-0.026, -0.004), (0.042, -0.004), (0.042, 0.022), (-0.026, 0.022))]
                secs.append(p if s > 0 else p[::-1])
            _beam("b_rail", secs, m["beam"], e)
            D.tube("b_peg", [rail(s, -2.30, -0.045) + Vector((s * 0.015, 0, 0)), rail(s, -2.30, -0.030) + Vector((s * 0.105, 0, 0))], 0.0095, m["beam"], e)
            for y, z, w, h in ((-1.05, 0.30, 0.11, 0.07), (1.10, 0.24, 0.13, 0.06), (0.05, 0.16, 0.09, 0.09)):      # copper patches with nails
                P = [side(s, y + a, z + c) + Vector((s * (0.010 if z < 0.2 else 0.012), 0, 0)) for a, c in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
                o = E.solid("b_patch", P, [(0, 1, 2, 3)], m["copper"], e, False)
                o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
        secs = [[(-c, y, b - 0.014), (c, y, b - 0.014), (c, y, b + 0.014), (-c, y, b + 0.014)] for y in ys for _, c, _, b in [rib(y)]]
        _beam("b_bottom", secs, m["hull"], e)
        w, c, g, b = rib(2.4)
        E.solid("b_transom", [(-c, 2.385, b), (c, 2.385, b), (w, 2.385, g), (-w, 2.385, g), (-c, 2.42, b), (c, 2.42, b), (w, 2.42, g), (-w, 2.42, g)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m["plank"], e, False)
        P = [Vector(p) for p in ((0, -2.40, 0.02), (0, -2.66, 0.28), (0, -2.80, 0.66), (0, -2.93, 1.02), (0, -3.02, 1.26))]
        P = D.bez(P, 16)
        secs = []
        for i, p in enumerate(P):
            t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
            n = Vector((0, -t.z, t.y))
            k = 1 - 0.25 * i / (len(P) - 1)
            secs.append([tuple(p + Vector((q * 0.036 * k, 0, 0)) + n * z * k) for q, z in ((-1, -0.045), (1, -0.045), (1, 0.060), (-1, 0.060))])
        _beam("b_stem", secs, m["post"], e)
        _beam("b_deck", [[(-w + 0.02, y, g - 0.035), (w - 0.02, y, g - 0.035), (w - 0.02, y, g - 0.012), (-w + 0.02, y, g - 0.012)] for y in np.linspace(-2.70, -2.12, 9) for w, _, g, _ in [rib(y)]], m["hull"], e)
        it = []
        y = -2.05
        while y < 2.30:                                         # floor boards across, with gaps
            d = r.uniform(0.125, 0.165)
            wd = 2 * (min(side(1, y + q * d / 2, FLOOR - 0.012).x for q in (-1, 1)) - 0.045)
            it.append((tr((0, y + d / 2, FLOOR - 0.011)) @ rot(r.uniform(-0.004, 0.004), 4, "Z"), (wd, d, 0.020)))
            y += d + 0.010
        BI.slabs("b_floor", it, m["plank"], e, 0.0025, 4)
        for y in BEAMS:                                         # the cross beams stick out over the water, as they do on these boats
            w, _, g, _ = rib(y)
            ww = w + 0.135
            d = 0.085 if y != SEAT else 0.135
            o = BI.slabs("b_beam", [(tr((0, y, g + 0.022 + 0.026)), (2 * ww, d, 0.052))], m["beam"], e, 0.002, int(y * 10))
        self.o = None
        if pole:                                                # the lantern's bamboo, tied to the second beam
            P = D.bez([Vector(p) for p in ((0.50, -0.335, 0.10), (0.485, -0.350, 0.70), (0.450, -0.385, 1.30), (0.370, -0.480, 1.66), (TIP.x, TIP.y, 1.700))], 56)
            D.tube("b_pole", P, 0.0135, m["bamboo"], e)
            for q in (6, 15, 24, 33, 42):
                t = (P[q + 1] - P[q]).normalized()
                D.tube("b_knot", [P[q] - t * 0.004, P[q] + t * 0.004], 0.0165, m["bamboo"], e)
            a = np.linspace(0, 6 * PI, 70)                      # rope round the pole and the beam
            E.tubes("b_lash", [np.stack([0.486 + 0.034 * np.cos(a), -0.352 + 0.030 * np.sin(a), 0.548 + 0.020 * a / 9], 1)], 0.0052, m["rope"], e, 7)
            E.tubes("b_hang", [np.array([(TIP.x, TIP.y, 1.700), (TIP.x, TIP.y, TIP.z + 0.018)])], 0.0025, m["rope"], e)
            c0 = Vector((-0.20, 1.98, FLOOR + 0.012))           # a coil of line and a basket behind him
            a = np.linspace(0, 11 * PI, 260)
            E.tubes("b_coil", [np.stack([c0.x + (0.115 + 0.022 * np.sin(a * 0.31)) * np.cos(a), c0.y + (0.115 + 0.022 * np.sin(a * 0.31)) * np.sin(a), c0.z + 0.0028 * a + 0.004 * np.sin(a * 3)], 1)], 0.0085, m["rope"], e, 8)
            ln = []
            for j in range(15):
                z = FLOOR + 0.004 + 0.018 * j
                q = 0.135 + 0.040 * j / 14
                aa = np.linspace(0, 2 * PI, 73)
                ln.append(np.stack([0.20 + q * np.cos(aa), 2.00 + q * 0.86 * np.sin(aa), z + 0.0055 * np.sin(aa * 18 + PI * j)], 1))
            E.tubes("b_basket", ln, 0.0068, m["straw"], e, 6)
            E.tubes("b_basket", [np.array([(0.20 + q * C(a), 2.00 + q * 0.86 * S(a), z) for q, z in ((0.133, FLOOR), (0.150, FLOOR + 0.12), (0.176, FLOOR + 0.265))]) for a in np.linspace(0, 2 * PI, 19)[:-1]], 0.0050, m["straw"], e, 5)

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


class Light:
    """The paper lantern on its pole."""

    def __init__(self, sc, k=1.0):
        self.c = V.Chochin(sc)
        self.c.stick.hide_render = self.c.stick.hide_viewport = True
        for o in self.c.parts:
            for q in o.data.materials:
                if q.name.startswith("ch_rim") and "own" not in q:
                    q["own"] = 1

    def set(self, M=None, on=1.0, t=0.0, sway=(0.0, 0.0)):
        c = self.c
        if M is None:
            c.set((0, 0, -400), (0, 0, 0), 0.0)
            return
        k = on * (1 + 0.045 * S(t * 9.7) * S(t * 3.3) + 0.03 * S(t * 17))
        X = M @ rot(sway[0], 4, "X") @ rot(sway[1], 4, "Y")
        c.set(X.translation, X.to_euler(), k)
        c.stick.hide_render = c.stick.hide_viewport = True
        c.o.matrix_world = X
        c.l.location = X @ Vector((0, 0, -0.16))


# ---------------------------------------------------------------- the ladles
class Ladle:
    """A bentwood ladle. The origin is the middle of the cup, its mouth looks along +Z, the handle runs along +Y. kind: good, cut (no bottom), new."""
    RD, HT, LN = 0.088, 0.112, 0.47

    def __init__(self, m, kind, name):
        e = self.root = H.empty(name)
        r, h = self.RD, self.HT / 2
        rg = lambda q, z, n=72: [(C(a) * q, S(a) * q, z) for a in [2 * PI * i / n for i in range(n)]]    # noqa: E731
        o = D.loft("k_cup", [rg(r, -h), rg(r, h), rg(r - 0.0012, h + 0.0012), rg(r - 0.0048, h + 0.0012), rg(r - 0.006, h), rg(r - 0.006, -h), rg(r - 0.0048, -h - 0.0012), rg(r - 0.0012, -h - 0.0012), rg(r, -h)], m["hinoki"], e, cap=False)
        o.modifiers.new("b", "EDGE_SPLIT").split_angle = 0.7
        for z in (-0.030, 0.034):                               # strips of cherry bark hold it together
            D.loft("k_band", [rg(r, z - 0.005), rg(r + 0.0016, z - 0.0045), rg(r + 0.0016, z + 0.0045), rg(r, z + 0.005)], m["bark2"], e, cap=False)
        P = [self.at(u) for u in np.linspace(0, 1, 14)]
        rows = []
        d = (P[-1] - P[0]).normalized()
        x = Vector((1, 0, 0))
        z = x.cross(d)
        for u in np.linspace(0, 1, 30):
            p, q = self.at(u), 0.0105 - 0.0018 * u + 0.0016 * math.exp(-((1 - u) / 0.03) ** 2)
            k = 0.35 if u in (0.0, 1.0) else 1.0
            rows.append([tuple(p + x * C(a) * q * k + z * S(a) * q * 0.82 * k) for a in [2 * PI * i / 18 for i in range(18)]])
        D.loft("k_handle", rows, m["hinokih"], e)
        D.loft("k_wedge", [[(0.019 * i, (r + 0.0005) * math.sqrt(1 - (0.019 * i / r) ** 2) + 0.004, j) for i, j in ((-1, -0.018), (1, -0.018), (1, 0.013), (-1, 0.013))], [(0.012 * i, r + 0.012, j) for i, j in ((-1, -0.011), (1, -0.011), (1, 0.008), (-1, 0.008))]], m["hinokih"], e)
        a = np.linspace(0, 2 * PI, 25)                          # a loop of cord at the end of the handle
        q = self.at(1.0) + d * 0.004
        E.tubes("k_loop", [np.stack([q.x + 0.018 * np.sin(a), q.y + d.y * 0.030 * (1 - np.cos(a)) - 0.012, q.z + d.z * 0.030 * (1 - np.cos(a))], 1)], 0.0022, m["rope"], e, 6)
        if kind == "good":
            D.loft("k_bottom", [rg(r - 0.006, -h + 0.003), rg(r - 0.006, -h + 0.010), rg(0.001, -h + 0.010)], m["hinokih"], e)
        if kind == "new":
            self._new(m, e, r, h)
        self.water = D.loft("k_water", [rg(r - 0.0062, 0.0), rg(0.001, 0.0)], m["seaw"], e, cap=False)
        self.fill(None)

    def _new(self, m, e, r, h):
        """Somebody's repair: a round of driftwood with barnacles, sewn on with long black hair."""
        rg = np.random.default_rng(8)
        rows = []
        for z, q in ((-h - 0.013, 0.02), (-h - 0.0135, 0.80), (-h - 0.012, 1.02), (-h - 0.005, 1.055), (-h + 0.0015, 1.04), (-h + 0.002, 0.02)):
            rows.append([(C(a) * r * q * (1 + 0.030 * noise.noise((C(a) * 1.7, S(a) * 1.7, 3.0))), S(a) * r * q * (1 + 0.030 * noise.noise((C(a) * 1.7, S(a) * 1.7, 3.0))), z + 0.0025 * noise.noise((C(a) * q * 3, S(a) * q * 3, 9.0))) for a in [2 * PI * i / 90 for i in range(90)]])
        D.loft("k_patch", rows, m["drift"], e)
        ln = []
        for k in range(30):                                     # stitches over the edge, up through the wood of the cup
            a = 2 * PI * (k + rg.uniform(-0.18, 0.18)) / 30
            b = a + rg.uniform(0.05, 0.13)
            for j in range(9):
                f = rg.normal(size=3) * 0.0011
                p = [((r - 0.017) * C(a), (r - 0.017) * S(a), -h - 0.0145), ((r * 1.05) * C(a * 0.7 + b * 0.3), (r * 1.05) * S(a * 0.7 + b * 0.3), -h - 0.0135), ((r * 1.075) * C(a * 0.4 + b * 0.6), (r * 1.075) * S(a * 0.4 + b * 0.6), -h - 0.003), ((r + 0.0025) * C(b), (r + 0.0025) * S(b), -h + 0.012 + 0.004 * rg.random()), ((r - 0.001) * C(b), (r - 0.001) * S(b), -h + 0.017)]
                ln.append(np.array([tuple(q) for q in D.bez([Vector(q) + Vector(f) for q in p], 10)]))
        for k in range(46):                                     # ends that were never cut
            a = rg.uniform(0, 2 * PI)
            p, d = Vector((r * 1.05 * C(a), r * 1.05 * S(a), -h - 0.012)), Vector((C(a) * 0.5, S(a) * 0.5, -0.8)) + Vector(rg.normal(size=3)) * 0.25
            L = rg.uniform(0.05, 0.20)
            P = []
            for j in range(12):
                P.append(tuple(p))
                d = (d * 0.8 + Vector((0, 0, -0.35)) + Vector(rg.normal(size=3)) * 0.12).normalized()
                p = p + d * L / 11
            ln.append(np.array(P))
        E.tubes("k_stitch", ln[:270], 0.00085, m["wethair"], e, 4), E.tubes("k_ends", ln[270:], 0.00060, m["wethair"], e, 4)
        n = 0
        while n < 30:
            a, q = rg.uniform(0, 2 * PI), r * math.sqrt(rg.random()) * 0.86
            s = rg.uniform(0.0034, 0.0090)
            g = [1 + 0.09 * S(9 * b + n) + 0.16 * noise.noise((C(b) * 1.3 + n, S(b) * 1.3, 0.3)) for b in [2 * PI * i / 36 for i in range(36)]]
            ox, oy = rg.normal(size=2) * 0.16 * s
            rg_ = lambda w, z: [((C(a) * q) + C(b) * s * w * g[i] + ox * z, (S(a) * q) + S(b) * s * w * g[i] + oy * z, -h - 0.013 - s * z) for i, b in enumerate([2 * PI * i / 36 for i in range(36)])]    # noqa: E731, B023
            D.loft("k_barnacle", [rg_(w, z) for w, z in ((1.05, 0.0), (0.94, 0.25), (0.74, 0.62), (0.52, 0.98), (0.44, 1.06), (0.36, 1.00))], m["barnacle"], e, cap=False)
            D.loft("k_barnacle", [rg_(0.37, 0.99), rg_(0.10, 0.55), rg_(0.01, 0.50)], m["dark"], e, cap=False)
            n += 1

    @classmethod
    def at(cls, u):
        """A point on the handle, 0 at the cup, 1 at the end."""
        return Vector((0, cls.RD + 0.004 + cls.LN * u, -0.004 + 0.107 * u))

    def place(self, M=None):
        self.root.matrix_world = FAR if M is None else M

    def held(self, at, along, up, u=0.55):
        """The point u of the handle is at `at`; the handle points along `along`, away from the cup; the mouth looks roughly to `up`."""
        d = self.at(1) - self.at(0)
        y = Vector(along).normalized()
        z = (Vector(up) - y * Vector(up).dot(y)).normalized()
        L = Matrix((y.cross(z), y, z)).transposed().to_4x4()
        q = math.atan2(d.z, d.y)
        M = L @ rot(-q, 4, "X")
        M = tr(Vector(at) - (M @ self.at(u) - M.translation)) @ M
        self.place(M)
        return M

    def fill(self, z):
        """Water inside, up to a height in the cup; None: dry."""
        self.water.hide_render = self.water.hide_viewport = z is None
        if z is not None:
            self.water.location.z = z


def plug(m):
    """The round of wood that was cut out of the ladle."""
    r = Ladle.RD - 0.0065
    e = H.empty("plug")
    rg = lambda q, z: [(C(a) * q * (1 + 0.006 * S(11 * a)), S(a) * q * (1 + 0.006 * S(17 * a)), z) for a in [2 * PI * i / 72 for i in range(72)]]    # noqa: E731
    D.loft("k_plug", [rg(0.001, -0.0035), rg(r, -0.0035), rg(r, 0.0035), rg(0.001, 0.0035)], m["hinokih"], e).modifiers.new("b", "EDGE_SPLIT").split_angle = 0.7
    return e


class Pour:
    """Water that falls: a bundle of thin ropes of it that break into drops. set(top, radius, how far down, time, amount)."""
    N, K = 52, 30

    def __init__(self, m, name, seed=1):
        r = np.random.default_rng(seed)
        self.a, self.q, self.w = r.uniform(0, 2 * PI, self.N), np.sqrt(r.random(self.N)), r.random((self.N, 4))
        n, k, s = self.N, self.K, 7
        f = [(b * k * s + j * s + i, b * k * s + j * s + (i + 1) % s, b * k * s + (j + 1) * s + (i + 1) % s, b * k * s + (j + 1) * s + i) for b in range(n) for j in range(k - 1) for i in range(s)]
        self.o = E.solid(name, np.zeros((n * k * s, 3)) + (0, 0, -400), f, m["stream"], None)
        self.o.visible_shadow = False

    def set(self, at=None, rad=0.05, drop=0.8, t=0.0, k=1.0, d=(0, 0), thick=0.0062):
        self.o.hide_render = self.o.hide_viewport = at is None or k <= 0
        if at is None or k <= 0:
            return
        u = np.linspace(0, 1, self.K)
        a = 2 * np.pi * np.arange(7) / 7
        P = np.zeros((self.N, self.K, 7, 3))
        for i in range(self.N):
            z = -drop * u ** 1.5
            sq = 1 - 0.55 * (1 - np.exp(-u * 3.0))              # it draws together as it falls
            wob = (0.006 + 0.012 * self.w[i, 2]) * np.sin(7 * u + t * 21 + 6 * self.w[i, 0]) * u
            x = at[0] + rad * self.q[i] * sq * C(self.a[i]) + wob + d[0] * u
            y = at[1] + rad * self.q[i] * sq * S(self.a[i]) + 0.008 * np.cos(8 * u + t * 19 + 6 * self.w[i, 1]) * u + d[1] * u
            br = np.sin(2 * np.pi * (u * (3 + 5 * self.w[i, 2]) - t * (4 + 2 * self.w[i, 3])) + 6 * self.w[i, 0])
            r = thick * (0.5 + 0.7 * self.w[i, 1]) * np.clip(1 - 0.60 * u + (0.35 + 1.3 * u) * br, 0.0, None) * (self.w[i, 3] < k)
            P[i, :, :, 0], P[i, :, :, 1], P[i, :, :, 2] = x[:, None] + r[:, None] * np.cos(a), y[:, None] + r[:, None] * np.sin(a), (at[2] + z)[:, None]
        self.o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.o.data.update()


class Drops:
    """Single drops that fall from a place, one after another."""

    def __init__(self, m, name, n=14, seed=2):
        self.n, self.r = n, np.random.default_rng(seed).random((n, 5))
        v = np.array([(C(b) * S(a), S(b) * S(a), C(a) * 1.5) for a in np.linspace(0, PI, 7) for b in np.linspace(0, 2 * PI, 9)[:-1]])
        self.v = v
        f = [(k * 56 + 8 * j + i, k * 56 + 8 * j + (i + 1) % 8, k * 56 + 8 * j + 8 + (i + 1) % 8, k * 56 + 8 * j + 8 + i) for k in range(n) for j in range(6) for i in range(8)]
        self.o = E.solid(name, np.zeros((n * 56, 3)) + (0, 0, -400), f, m["stream"], None)

    def set(self, spots=None, t=0.0, floor=0.0, size=0.0050, every=0.9):
        """spots: places they can fall from (world)."""
        self.o.hide_render = self.o.hide_viewport = not spots
        if not spots:
            return
        out = []
        for k in range(self.n):
            p = spots[k % len(spots)]
            c = (t / (every * (0.7 + 0.6 * self.r[k, 0])) + self.r[k, 1]) % 1.0
            q = c * every * (0.7 + 0.6 * self.r[k, 0])
            hang = 0.28 * every
            z = p[2] - 0.004 - (0.0 if q < hang else 4.9 * (q - hang) ** 2)
            s = size * (0.7 + 0.6 * self.r[k, 2]) * min(1, q / hang)
            if z < floor + 0.004:
                s = 0
            out.append(self.v * s + (p[0] + 0.02 * (self.r[k, 3] - 0.5), p[1] + 0.02 * (self.r[k, 4] - 0.5), z))
        self.o.data.vertices.foreach_set("co", np.concatenate(out).astype(np.float32).ravel())
        self.o.data.update()


# ---------------------------------------------------------------- the blue fires
class Fires:
    K, A = 15, 16

    def __init__(self, m, n, sc, lights=5, seed=4):
        self.n, self.r = n, np.random.default_rng(seed).random((n, 5))
        self.f = []
        k, a = self.K, self.A
        fc = [(j * a + i, j * a + (i + 1) % a, (j + 1) * a + (i + 1) % a, (j + 1) * a + i) for j in range(k - 1) for i in range(a)]
        for q in range(n):
            o = E.solid(f"f_fire{q}", np.zeros((k * a, 3)), fc, m["fire"], None)
            o.visible_shadow = False
            self.f.append((o, HU.halo(f"f_halo{q}", (0.10, 0.50, 1.0))))
        self.l = []
        for q in range(lights):
            li = bpy.data.lights.new(f"f_light{q}", "POINT")
            li.color, li.shadow_soft_size = (0.24, 0.62, 1.0), 0.10
            o = bpy.data.objects.new(f"f_light{q}", li)
            sc.collection.objects.link(o)
            self.l.append(o)

    def set(self, spots, t, cam, power=9.0, near=None):
        """spots: (x, y, z, size, on 0..1) for each fire. The strongest ones near `near` really give light."""
        for q, (o, halo) in enumerate(self.f):
            x, y, z, s, on = spots[q] if q < len(spots) else (0, 0, -400, 1, 0)
            o.hide_render = o.hide_viewport = on < 0.01
            if on < 0.01:
                halo((0, 0, -400), cam, 1, 0)
                continue
            r = self.r[q]
            z = z + 0.05 * S(1.3 * t + 6 * r[0])
            x, y = x + 0.06 * S(0.7 * t + 6 * r[1]), y + 0.06 * S(0.6 * t + 6 * r[2])
            u = np.linspace(0, 1, self.K)
            a = 2 * np.pi * np.arange(self.A) / self.A
            rad = 0.060 * np.sqrt(np.clip(np.sin(np.pi * np.clip(u * 1.55, 0, 0.5) / 1.0), 0, 1)) * (1 - u) ** 0.85 + 0.0005
            ph = 6 * r[3]
            cx = 0.075 * u ** 1.6 * np.sin(5.5 * u - 6.5 * t + ph) + 0.02 * u * np.sin(3.1 * t + ph)
            cy = 0.075 * u ** 1.6 * np.cos(4.7 * u - 5.9 * t + ph)
            h = 0.34 * (1 + 0.16 * S(7.3 * t + ph) * S(3.1 * t))
            v = np.stack([cx[:, None] + rad[:, None] * np.cos(a), cy[:, None] + rad[:, None] * np.sin(a), np.repeat((u * h)[:, None], self.A, 1)], -1)
            o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
            o.data.update()
            o.matrix_world = tr((x, y, z)) @ Matrix.Scale(s * (0.4 + 0.6 * on), 4)
            halo((x, y, z + 0.10 * s), cam, 0.62 * s, 0.42 * on * (1 + 0.12 * S(8.1 * t + ph)))
        nr = Vector(near) if near is not None else Vector(cam)
        best = sorted((q for q in range(min(self.n, len(spots))) if spots[q][4] > 0.05), key=lambda q: (Vector(spots[q][:3]) - nr).length)
        for i, o in enumerate(self.l):
            if i < len(best):
                x, y, z, s, on = spots[best[i]]
                o.location, o.data.energy = (x, y, z + 0.16 * s), power * on * s * s * (1 + 0.14 * S(7.7 * t + i))
            else:
                o.location, o.data.energy = (0, 0, -400), 0.0


# ---------------------------------------------------------------- grandfather
class Fisher(W.Logger):
    def __init__(self, m, name="gramps", k=1.02):
        mm = dict(m, boot=m["indigo2"], sole=m["straw"], band=m["collar"])
        super().__init__(mm, name, k, "indigo", "indigo2", "toque", "felt", "white", 0.5, 11, 6500)
        for o in list(self.root.children_recursive):
            if o.name.startswith(("l_collar", "l_button", "l_pocket", "l_toque")):
                bpy.data.objects.remove(o)
        r = self.root
        body = [(0.83, 0.181, 0.138), (0.92, 0.181, 0.137), (1.02, 0.182, 0.134), (1.12, 0.194, 0.134), (1.20, 0.203, 0.128), (1.255, 0.170, 0.108), (1.30, 0.095, 0.078), (1.335, 0.064, 0.060)]

        def front(x, z, out):
            w, d = (float(np.interp(z, [q[0] for q in body], [q[j] for q in body])) for j in (1, 2))
            return Vector((x, -d * (1 - 0.42 * min(1, abs(x / w)) ** 2.6) - out, z))
        for s, out in ((1, 0.007), (-1, 0.013)):                # the two edges of the coat cross on the chest
            mid = [Vector((0.0, 0.062, 1.352)), Vector((s * 0.052, 0.040, 1.352)), Vector((s * 0.074, -0.010, 1.338)), front(s * 0.064, 1.292, out), front(s * 0.034, 1.215, out), front(-s * 0.012, 1.110, out), front(-s * 0.050, 1.000, out), front(-s * 0.074, 0.905, out), front(-s * 0.082, 0.845, out)]
            P = D.bez(mid, 48)
            rows = []
            for i, p in enumerate(P):
                t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
                n = Vector((p.x * 1.2, p.y * 1.0, 0.0)).normalized() if i > 14 else Vector((p.x, p.y, 0.2)).normalized()
                sd = t.cross(n).normalized()
                rows.append([tuple(p + sd * q + n * h) for q, h in ((-0.024, 0.0), (-0.021, 0.0055), (0.0, 0.0065), (0.021, 0.0055), (0.024, 0.0))])
            D.loft("l_lapel", rows, m["collar"], r, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        a = np.linspace(0, 2 * PI, 91)
        w, d = 0.1895, 0.1430
        E.tubes("l_belt", [np.stack([(w + 0.004 * q) * np.cos(a), (d + 0.004 * q) * np.sin(a) + 0.0, 0.905 + 0.011 * q + 0.004 * np.sin(3 * a)], 1) for q in (-1, 0, 1)], 0.0075, m["rope"], r, 8)
        E.tubes("l_belt", [np.array([(0.045 + 0.02 * q, -d - 0.013 - 0.006 * S(PI * u), 0.905 - 0.15 * u) for u in np.linspace(0, 1, 9)]) for q in (0, 1)], 0.0065, m["rope"], r, 8)
        rows = []                                               # a towel twisted round his forehead
        for i in range(121):
            a_ = 2 * PI * i / 120
            c = Vector((C(a_) * 0.0885, 0.002 + S(a_) * 0.1075, 0.056 + 0.016 * S(a_))) + self.hc
            u = Vector((C(a_), S(a_), 0))
            q = 0.0125 + 0.0012 * S(9 * a_)
            rows.append([tuple(c + u * C(b) * q + Vector((0, 0, 1)) * S(b) * q * 1.12) for b in [2 * PI * j / 18 + 11 * a_ for j in range(18)]])
        for r_ in rows:
            for j in range(0, 18, 6):
                pass
        D.loft("l_towel", [[tuple(Vector(p) + (Vector(p) - self.hc).normalized() * (0.0022 if j % 6 < 3 else -0.0018)) for j, p in enumerate(q)] for q in rows], m["towel"], self.head, cap=False)
        kn = self.hc + Vector((0.040, -0.098, 0.046))           # the knot
        for a_, L in ((0.5, 0.055), (2.3, 0.050)):
            P = [kn, kn + Vector((C(a_) * L * 0.5, -0.014, S(a_) * L * 0.5)), kn + Vector((C(a_) * L, -0.010, S(a_) * L))]
            D.loft("l_towel", [[tuple(p + Vector((-S(a_) * C(b) * w_, S(b) * w_ * 0.45, C(a_) * C(b) * w_))) for b in [2 * PI * j / 14 for j in range(14)]] for p, w_ in zip(D.bez(P, 12), np.linspace(0.008, 0.018, 13))], m["towel"], self.head)


# ---------------------------------------------------------------- the drowned
def _clone(o, par):
    q = o.copy()
    bpy.context.scene.collection.objects.link(q)
    q.parent = par
    q.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    for c in o.children:
        _clone(c, q)
    return q


class Faces:
    """Heads in the water. put(k, x, y, z of the eyes, heading, nod, tilt). They all open their mouths together."""
    EYE = 0.130                                                 # the eyes above the origin of a head

    def __init__(self, m, n):
        mm = dict(m, skin=m["pale"], old=m["pale"], hair=m["wethair"], knit=m["collar"], linen=m["collar"])
        self.src, self.all = [], []
        for k in range(3):
            g = R.Girl(mm, f"dr{k}", True, k == 1, {"long": (2600, 2200, 3000)[k]}, 21 + 5 * k, 0.0012)
            for o in [g.dress, g.collar, *g.cardi, *g.short, *g.long] + [o for x in g.arms for e in x for o in fam(e)] + [o for h in g.hands for o in fam(h.root)]:
                try:
                    bpy.data.objects.remove(o)
                except ReferenceError:
                    pass
            for o in list(g.head.children_recursive):
                if o.name.startswith("h_irisb"):
                    o.data.materials[0] = m["cloudy"]
                elif o.name.startswith(("h_pupilb", "h_kohl", "h_brow")):
                    if o.name.startswith("h_pupilb"):
                        o.scale = (0.0017, 0.0030, 0.0017)
                    else:
                        bpy.data.objects.remove(o)
            g.look(0, 0, 0.92, 0.0)
            self.src.append(g)
        rg = np.random.default_rng(6)                           # hair that floats round each head
        P = []
        for _ in range(420):
            a, L = rg.uniform(0, 2 * PI), rg.uniform(0.10, 0.34)
            u = np.linspace(0, 1, 14)
            q, ph = 0.076 + L * u, rg.uniform(0, 6)
            aa = a + 0.55 * u * S(a * 3 + 1) + 0.10 * np.sin(u * 7 + ph)
            P.append(np.stack([np.cos(aa) * q, np.sin(aa) * q * 1.08, 0.0025 + 0.0020 * rg.random() + 0.0 * u], 1))
        P = np.array(P)
        n_, k_ = P.shape[:2]
        t = np.gradient(P, axis=1)
        sd = np.stack([-t[..., 1], t[..., 0], 0 * t[..., 0]], -1)
        sd /= np.linalg.norm(sd, axis=2)[..., None] + 1e-9
        w = 0.0017 * (1 - 0.7 * np.linspace(0, 1, k_))[None, :, None]
        v = np.concatenate([P - sd * w, P + sd * w], 1).reshape(-1, 3)
        j, b = np.arange(k_ - 1), np.arange(n_)[:, None] * 2 * k_
        self.float = E.solid("d_float", v, np.stack([b + j, b + j + 1, b + k_ + j + 1, b + k_ + j], -1).reshape(-1, 4), m["wethair"], None)
        self.rings = []
        for k in range(n):
            e = H.empty(f"face{k}")
            q = _clone(self.src[k % 3].head, e)
            f = self.float.copy()
            bpy.context.scene.collection.objects.link(f)
            self.all.append((e, q, f))
        for g in self.src:
            g.root.matrix_world = FAR
        self.float.matrix_world = FAR
        for q in range(n):
            self.put(q)

    def mouth(self, v):
        for g in self.src:
            g.key.value = g.fac.default_value = v

    def put(self, k, x=0, y=0, z=None, heading=0.0, nod=0.0, tilt=0.0, turn=0.0, s=1.0):
        e, q, f = self.all[k]
        if z is None:
            e.matrix_world = f.matrix_world = FAR
            return
        e.matrix_world = tr((x, y, z)) @ rot(heading, 4, "Z") @ Matrix.Scale(s, 4) @ tr((0, 0, -self.EYE))
        q.location, q.rotation_euler = (0, 0, 0), (nod, tilt, turn)
        top = 0.12
        f.matrix_world = tr((x, y, 0.0)) @ rot(heading + 1.7 * k, 4, "Z") @ Matrix.Scale(s * min(1.0, max(0.02, (z + top) / 0.12)), 4) if z > -top else FAR


CURLS = dict(grip=((0.50, 0.55, 0.57, 0.52), 0.25), grip2=((0.60, 0.53, 0.58, 0.66), 0.10), ask=((0.10, 0.06, 0.09, 0.16), 0.0), fist=((0.93, 0.95, 0.95, 0.93), 0.85))


def fist(at, along, up, side=1, k=1.04):
    """Matrix for a closed hand round something: which way it runs, which way the fingers would point if they were straight."""
    A = Vector(along).normalized()
    F = (Vector(up) - A * Vector(up).dot(A)).normalized()
    n = A.cross(F) * side
    return B.grip(Vector(at) - F * 0.070 * k - n * 0.030 * k, F, n)


class Body:
    """The one that comes close: wet cloth on narrow shoulders, down into the water."""

    def __init__(self, m):
        e = self.root = H.empty("shroud")
        rows = []
        for z, w, d in ((-1.30, 0.200, 0.150), (-0.80, 0.190, 0.140), (-0.45, 0.192, 0.125), (-0.27, 0.186, 0.105), (-0.215, 0.160, 0.092), (-0.180, 0.105, 0.076), (-0.150, 0.060, 0.056), (-0.120, 0.048, 0.048)):
            rows.append((z, w, d, 0.012))
        W._loft("d_shroud", W.fine(rows, 8), m["shroud"], e, 90, 0.9, 0.050, 5)
        self.hide()

    def hide(self):
        self.root.matrix_world = FAR

    def set(self, M):
        self.root.matrix_world = M


class Grips:
    """Many wet hands from a few baked ones. put(k, matrix)."""

    def __init__(self, m, kinds):
        self.baked = {}
        for kind in sorted(set(q for q, _ in kinds)):
            for s in (-1, 1):
                h = B.Hand(f"bk_{kind}{s}", m["pale"], m["palen"], s=s, size=1.04, long=1.16, thin=0.84, knob=0.16, arm=0.62)
                h.set(*CURLS[kind])
                bpy.context.view_layer.update()
                me = bpy.data.meshes.new_from_object(h.ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
                self.baked[kind, s] = (me, h.nme.copy())
                for o in (h.ob, h.nob, h.root):
                    bpy.data.objects.remove(o)
        self.all = []
        for k, (kind, s) in enumerate(kinds):
            e = H.empty(f"grip{k}")
            for me, nm in zip(self.baked[kind, s], ("d_hand", "d_nail")):
                o = bpy.data.objects.new(f"{nm}{k}", me)
                o.parent = e
                bpy.context.scene.collection.objects.link(o)
            self.all.append((e, s))
            e.matrix_world = FAR

    def put(self, k, M=None):
        self.all[k][0].matrix_world = FAR if M is None else M


def hook(s, y, lean=0.0, up=0.0, out=0.0):
    """Matrix (boat space) for a hand that holds the rail from outside: s the side of the boat, up: how far it still has to come."""
    p = rail(s, y)
    k = 1 - min(1.0, max(0.0, up) / 0.09)                       # it comes up beside the planks and only then folds over
    k = k * k * (3 - 2 * k)
    out = out + 0.055 * (1 - k)
    f = Vector((-s * (0.10 + 0.44 * k), lean, 1.0)).normalized()
    pm = Vector((-s, 0, -0.8 * k))
    return B.grip(p + Vector((s * (0.074 + out), -0.055 * lean, -0.034 - up)), f, pm)


def rod(m):
    """A bamboo fishing rod with its line, along +Z."""
    e = H.empty("rod")
    P = [Vector((0, 0.10 * (z / 2.3) ** 2, z)) for z in np.linspace(-0.20, 2.30, 24)]
    rows = []
    for z, p in zip(np.linspace(0, 1, 24), P):
        r = 0.0125 * (1 - 0.72 * z) * (1.12 if int(z * 23) % 4 == 0 else 1)
        rows.append([tuple(p + Vector((C(a) * r, S(a) * r, 0))) for a in [2 * PI * i / 12 for i in range(12)]])
    D.loft("u_rodm", rows, m["bamboo"], e)
    return e

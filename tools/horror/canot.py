"""New Year's Eve over Quebec (Nightmare Minutes EP41): a birchbark canoe with eight lumberjacks in it, the forest and the frozen river far below, a village
with a steeple, a lumber camp, a lit window with a dance behind it, and a very well dressed man who does the steering.
The canoe lies along +Y, its bow at +Y, its floor at z 0. The land hangs under one empty, so that it can pass below."""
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

import belle as BL  # noqa: E402
import bengal as B  # noqa: E402
import birch as BI  # noqa: E402
import breizh as BZ  # noqa: E402
import car as K  # noqa: E402
import detail as D  # noqa: E402
import eire as E  # noqa: E402
import hag as H  # noqa: E402
import hunan as HU  # noqa: E402
import qilou as QL  # noqa: E402
import station as Q  # noqa: E402
import timber as TI  # noqa: E402
import village as V  # noqa: E402
import wheat as W  # noqa: E402

C, S, PI, FAR = math.cos, math.sin, math.pi, B.FAR
tr, rot = Matrix.Translation, Matrix.Rotation
ASSETS = Path(__file__).resolve().parents[2] / "assets"
NUM = str(ASSETS / "fonts/Nunito-Black.ttf")
bx, lathe, show, fam, ease = QL.bx, QL.lathe, QL.show, QL.fam, QL.ease
L, WD = 4.9, 0.76                                               # half length and half width of the canoe
ROWS = (-1.90, -0.55, 0.80, 2.10)                               # where the four benches are
RISE = (0.0, 0.0, 0.05, 0.13)                                   # the front benches sit a little higher
STERN = -3.62                                                   # where the steersman stands
HAZE = 0.0052                                                   # how fast the land fades
VILLAGE, CAMP = (0.0, 260.0), (0.0, -300.0)                     # places on the land
WX = 300.0                                                      # the lit window


def mats():
    m = TI.mats()
    n, far = D.mat, lambda q: BI.air(q, HAZE)                    # noqa: E731
    lamp, lampk = V.emit("c_lamp", (1.0, 0.62, 0.24), 2.6)
    moon, mb = V.emit("c_moon", (1.0, 0.95, 0.82), 1.25)
    nt = moon.node_tree                                         # the seas on it
    nz, rp, tc = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeTexCoord")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 3.0
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.40, 0.56
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.62, 0.62, 0.60, 1), (1.0, 0.95, 0.82, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]), nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]), nt.links.new(rp.outputs["Color"], mb.inputs["Emission Color"])
    num, _ = V.emit("c_num", (1.0, 0.56, 0.12), 1.25)
    glow, _ = V.emit("c_room", (1.0, 0.66, 0.28), 1.15)
    m.update(
        birchb=n("c_birch", (0.600, 0.455, 0.300), 0.75, (0.440, 0.310, 0.195), 5.0, 0.35), birchi=n("c_birchi", (0.430, 0.270, 0.150), 0.8, (0.330, 0.200, 0.110), 7.0, 0.3), rib=n("c_rib", (0.520, 0.370, 0.215), 0.7, (0.420, 0.285, 0.160), 18, 0.2),
        pitch=n("c_pitch", (0.022, 0.018, 0.016), 0.45), rail=n("c_rail", (0.330, 0.205, 0.110), 0.6, (0.240, 0.145, 0.078), 15, 0.3), root=n("c_root", (0.200, 0.120, 0.060), 0.9),
        paddle=n("c_paddle", (0.480, 0.330, 0.180), 0.55, (0.390, 0.255, 0.135), 13, 0.2), paint=n("c_paint", (0.060, 0.120, 0.200), 0.55), robe=n("c_robe", (0.105, 0.066, 0.040), 1.0, (0.052, 0.034, 0.022), 26, 1.0),
        snow=n("c_snow", (0.78, 0.83, 0.92), 0.85, (0.68, 0.74, 0.86), 9, 0.35), wool7=n("c_wool7", (0.180, 0.170, 0.150), 1.0, (0.120, 0.112, 0.098), 60, 0.4), wool8=n("c_wool8", (0.055, 0.110, 0.120), 1.0, (0.035, 0.074, 0.082), 60, 0.4),
        knitb=n("c_knitb", (0.060, 0.082, 0.130), 1.0, (0.036, 0.052, 0.088), 110, 0.8), knitw=n("c_knitw", (0.480, 0.440, 0.370), 1.0, (0.360, 0.330, 0.270), 110, 0.8), redk=n("c_redk", (0.560, 0.030, 0.026), 1.0, (0.400, 0.018, 0.018), 110, 0.8),
        black=n("c_black", (0.020, 0.020, 0.026), 0.80, (0.012, 0.012, 0.016), 120, 0.25), glove=Q.gloss(n("c_glove", (0.016, 0.015, 0.017), 0.42, (0.010, 0.010, 0.011), 40, 0.35), 0.40, 0.4), dark2=Q.gloss(n("c_dark2", (0.020, 0.016, 0.014), 0.5), 0.45, 0.3), silk=n("c_silk", (0.012, 0.012, 0.015), 0.30),
        cuffw=n("c_cuff", (0.70, 0.68, 0.64), 0.8), land=far(n("c_land", (0.62, 0.70, 0.84), 0.9, (0.50, 0.58, 0.74), 0.07, 0.3)), ice=far(Q.gloss(n("c_ice", (0.20, 0.28, 0.40), 0.6, (0.30, 0.38, 0.50), 0.05, 0.1), 0.6, 0.18)),
        needle=far(n("c_needle", (0.030, 0.052, 0.056), 1.0, (0.018, 0.034, 0.040), 3)), snowt=far(n("c_snowt", (0.66, 0.74, 0.88), 0.9)), stone=far(n("c_stone", (0.250, 0.240, 0.230), 0.95, (0.170, 0.165, 0.165), 2.4, 0.5)),
        tinr=far(n("c_tinr", (0.360, 0.400, 0.450), 0.45, (0.270, 0.310, 0.360), 3, 0.2)), logw=far(n("c_logw", (0.150, 0.098, 0.064), 0.95, (0.090, 0.060, 0.042), 6, 0.6)), wallw=n("c_wallw", (0.460, 0.440, 0.410), 0.95, (0.360, 0.350, 0.335), 5, 0.5),
        iron=n("c_iron", (0.030, 0.032, 0.038), 0.55, (0.055, 0.042, 0.036), 14, 0.4), lamp=lamp, moon=moon, num=num, room=glow, shade=n("c_shade", (0.004, 0.003, 0.003), 1.0), shutter=n("c_shutter", (0.050, 0.105, 0.120), 0.85, (0.035, 0.078, 0.090), 8, 0.3))
    m["lampk"] = lampk
    return m


# ---------------------------------------------------------------- the canoe
def half(s):
    return WD * (1 - abs(s) ** 2.7) ** 0.62


def gun(s):
    """Height of the gunwale."""
    return 0.62 + 0.62 * abs(s) ** 5.0


def low(s):
    return 0.015 + 0.17 * abs(s) ** 6


def hull_at(s, a, k=1.0):
    """s -1 stern .. 1 bow, a -1 left rail .. 0 keel .. 1 right rail."""
    w, g, z0 = half(s) * k, gun(s), low(s)
    q = abs(a)
    x = math.copysign(min(1.0, (math.sin(q * PI / 2)) ** 0.72 * 1.06 - 0.06 * q ** 6), a) * w
    z = z0 + (1 - k) * 0.6 + (g - z0 - (1 - k) * 0.6) * (1 - math.cos(q * PI / 2)) ** 0.86
    u = max(0.0, (abs(s) - 0.80) / 0.20)
    bow = 0.30 * u * u * math.sin(PI * min(1, (z - z0) / max(0.01, g - z0)) * 0.62 + 0.25)    # the stem swings out and comes back
    return x, s * L + math.copysign(bow, s), z


class Canoe:
    def __init__(self, m, name="canoe"):
        r = self.root = H.empty(name)
        ss = [math.copysign(1 - (1 - abs(q)) ** 1.35, q) for q in np.linspace(-1, 1, 121)]
        aa = np.linspace(-1, 1, 41)
        o = D.loft("c_hull", [[hull_at(s, a) for a in aa] for s in ss], m["birchb"], r, cap=False, closed=False)
        o.data.materials.append(m["birchi"])
        t = o.modifiers.new("t", "SOLIDIFY")
        t.thickness, t.offset, t.material_offset = 0.012, 0.0, 1
        ribs = []
        for k in range(43):
            s = -0.90 + 1.8 * k / 42
            rows = [[hull_at(s + d, a, 0.972) for d in (-0.0042, 0.0042)] for a in np.linspace(-0.97, 0.97, 25)]
            ribs.append(D.loft("c_ribs", rows, m["rib"], r, cap=False, closed=False))
            ribs[-1].modifiers.new("t", "SOLIDIFY").thickness = 0.010
        for a in (-1, 1):
            P = [Vector(hull_at(s, a)) for s in np.linspace(-0.985, 0.985, 60)]
            D.tube("c_gun", [p + Vector((0, 0, 0.006)) for p in P], 0.021, m["rail"], r)
            for j in range(64):                                 # the lashing
                s = -0.93 + 1.86 * j / 63
                p, q = Vector(hull_at(s, a)), Vector(hull_at(s + 0.011, a))
                D.tube("c_lash", [p + Vector((a * 0.018, 0, -0.022)), p.lerp(q, 0.5) + Vector((0, 0, 0.030)), q + Vector((-a * 0.020, 0, -0.018))], 0.0075, m["root"], r)
        for s in (-0.985, 0.985):                               # the stems, sewn and pitched
            D.tube("c_stem", [Vector(hull_at(s, a_)) for a_ in np.linspace(0, 1, 14)], 0.020, m["rail"], r)
        for s in (-0.72, -0.43, -0.14, 0.17, 0.46, 0.74):       # seams of the bark, black with pitch
            D.loft("c_seam", [[(p[0] * 1.012, p[1], p[2] - 0.006) for p in (hull_at(s + d + 0.004 * S(a * 9 + s * 5), a) for d in (-0.0045, 0.0045))] for a in np.linspace(-0.97, 0.97, 31)], m["pitch"], r, cap=False, closed=False)
        for y, up in zip(ROWS, RISE):                           # benches
            w = half(y / L) - 0.02
            bx("c_bench", (0, y, 0.255 + up), (2 * w - 0.10, 0.24, 0.030), m["rib"], r, 0.006)
        for y in (-2.75, 3.15):
            w = half(y / L) - 0.01
            bx("c_thwart", (0, y, gun(y / L) - 0.035), (2 * w, 0.075, 0.028), m["rail"], r, 0.006)
        bx("c_deckb", (0, STERN - 0.02, 0.078), (0.50, 0.66, 0.026), m["rib"], r, 0.006)
        for a in (-1, 1):                                       # a painted star on both sides of the bow and the stern
            for s in (0.80, -0.80):
                c = [hull_at(s + 0.030 * C(q) * (1 if k % 2 else 0.42), a * (0.60 + 0.20 * S(q) * (1 if k % 2 else 0.42))) for k in range(17) for q in [2 * PI * k / 16]]
                c0 = hull_at(s, a * 0.60)
                E.solid("c_star", [(c0[0] * 1.03, c0[1], c0[2])] + [(p[0] * 1.035 + a * 0.004, p[1], p[2]) for p in c[:16]], [(0, 1 + k, 1 + (k + 1) % 16) for k in range(16)], m["paint"], r, False)
        rnd = random.Random(3)                                  # snow that has blown in: along the ribs, on the thwarts, on the deck ends
        self.white = []
        for y in (-2.75, 3.15):
            w = half(y / L) - 0.03
            self.white.append(heap("c_drift", m["snow"], r, (0, y, gun(y / L) - 0.022), (w, 0.034, 0.020), rnd.random() * 9))
        for s, ln in ((0.93, 0.30),):
            self.white.append(heap("c_drift", m["snow"], r, (0, s * L, 0.40), (0.13, ln, 0.05), 4.0))
        for k in range(9):
            y = rnd.uniform(-1.3, 3.9)
            self.white.append(heap("c_drift", m["snow"], r, (rnd.choice((-1, 1)) * (half(y / L) - 0.30), y, 0.10), (0.10, 0.20, 0.026), rnd.random() * 9))

    def set(self, M=None):
        self.root.matrix_world = M or FAR


def heap(name, m, par, at, r, seed=0.0, n=30, hang=0.0):
    """A small lump of lying snow: a flat dome with an uneven edge. hang: how far its edge comes down round something round."""
    rows = []
    for j in range(9):
        q = j / 8
        e = C(q * PI / 2) ** 0.7
        rows.append([(at[0] + C(a) * r[0] * max(0.01, e) * (1 + 0.16 * noise.noise((C(a) * 1.6 + seed, S(a) * 1.6, seed))), at[1] + S(a) * r[1] * max(0.01, e) * (1 + 0.16 * noise.noise((C(a) * 1.6 + seed, S(a) * 1.6, seed + 4))),
                      at[2] + r[2] * (S(q * PI / 2) - 0.25) * (1 + 0.25 * noise.noise((C(a) * 1.3 * e, S(a) * 1.3 * e, seed + 8))) - hang * e ** 2.2) for a in [2 * PI * i / n for i in range(n)]])
    return D.loft(name, rows, m, par)


class Paddle:
    """Its grip at the origin, the blade along -Z."""

    def __init__(self, m, name="c_pad", ln=1.50, long_=False):
        r = self.root = H.empty(name)
        self.ln = ln
        D.loft("c_padg", [[(C(a) * w, S(a) * 0.017, z) for a in [2 * PI * i / 20 for i in range(20)]] for z, w in ((0.030, 0.016), (0.026, 0.034), (0.008, 0.038), (-0.012, 0.026), (-0.040, 0.016))], m["paddle"], r)
        b = 0.62 if long_ else 0.52
        D.loft("c_pads", [[(C(a) * q, S(a) * q, z) for a in [2 * PI * i / 16 for i in range(16)]] for z, q in ((-0.03, 0.0155), (-0.3, 0.0165), (-(ln - b), 0.0165))], m["paddle"], r)
        rows = []
        for j in range(20):
            u = j / 19
            w = 0.018 + 0.066 * math.sin(PI * min(1.0, 0.04 + u * 0.60)) ** 1.1 * (1 if u < 0.86 else math.sqrt(max(0.0, 1 - ((u - 0.86) / 0.14) ** 2)) * 0.97 + 0.03)
            rows.append([(C(a) * w, S(a) * (0.016 * (1 - u) + 0.0055), -(ln - b) - b * u) for a in [2 * PI * i / 24 for i in range(24)]])
        D.loft("c_padb", rows, m["paddle"], r)

    def set(self, A=None, d=None, face=None):
        """A: the grip, d: which way the blade is, face: which way its flat side looks."""
        if A is None:
            self.root.matrix_world = FAR
            return
        z = -Vector(d).normalized()
        y = Vector(face)
        y = (y - z * y.dot(z)).normalized()
        x = y.cross(z)
        self.root.matrix_world = Matrix(((x.x, y.x, z.x, A[0]), (x.y, y.y, z.y, A[1]), (x.z, y.z, z.z, A[2]), (0, 0, 0, 1)))


# ---------------------------------------------------------------- the men
WHO = (                                                         # bench, side, coat, hat, hat's stuff, hair, beard
    (0, -1, "wool4", "cap", "band", "brown", 0.9), (0, 1, "wool3", "toque", "redk", "brown", 0.0),
    (1, -1, "wool5", "toque", "knitg", "red", 1.0), (1, 1, "wool8", "felt", "felt", "brown", 0.8),
    (2, -1, "wool6", "felt", "felt2", "white", 1.0), (2, 1, "wool2", "toque", "knitb", "brown", 0.0),
    (3, -1, "wool7", "toque", "knitw", "white", 0.9), (3, 1, "wool4", "cap", "felt", "red", 0.0))
RED, COOK = 1, 6
SIT = 0.470


class Man(TI.Logger):
    """A lumberjack who sits on a bench and rows, with snow on his cap and shoulders."""

    def __init__(self, m, i):
        b, s, coat, hat, stuff, hair, beard = WHO[i]
        super().__init__(m, f"w{i}", 1.12 - 0.015 * (i % 3), coat, "pants" if i % 2 else "pants2", hat, stuff, hair, beard, 11 + i, 5200 if i in (RED, COOK) else 2600, bandana=i in (2, 5))
        self.i, self.side, self.b = i, s, b
        w = half(ROWS[b] / L)
        self.x, self.y = s * min(0.300, w - 0.30), ROWS[b]
        self.x0 = self.x
        for h in self.hands:                                    # mittens would hide the grip: knitted gloves
            for o in fam(h.root):
                if o.type == "MESH":
                    for k in range(len(o.data.materials)):
                        o.data.materials[k] = m[("knitg", "wool7", "knitb")[i % 3]]
        top = {"toque": (0.172, 0.070, 0.082, 0.026), "felt": (0.150, 0.060, 0.074, 0.018), "cap": (0.118, 0.082, 0.094, 0.020)}[hat]
        hc = self.hc
        self.white = [heap("w_sn", m["snow"], self.head, (hc.x, hc.y + 0.004, hc.z + top[0]), top[1:], i * 3.1, hang=0.052 if hat == "toque" else 0.0)]
        if hat == "felt":
            for a in (0.6, 2.4, 4.0, 5.3):
                self.white.append(heap("w_sn", m["snow"], self.head, (hc.x + 0.130 * C(a), hc.y + 0.004 + 0.150 * S(a), hc.z + 0.056 + 0.010 * C(2 * a + 0.4)), (0.046, 0.044, 0.014), i + a))
        for s_ in (-1, 1):
            self.white.append(heap("w_sn", m["snow"], self.root, (s_ * 0.128, 0.010, 1.268), (0.066, 0.074, 0.024), i * 2 + s_))
            self.white.append(heap("w_sn", m["snow"], self.root, (s_ * 0.082, 0.058, 1.284), (0.062, 0.052, 0.020), i * 2 + s_ + 5))
        self.pad = Paddle(m, "w_pad")
        self.lap = lap(m, i)
        if i == COOK:
            self.jaw, self.msm, self.mop = Q.speech(self.head, self.hc)

    def look(self, yaw=0.0, pitch=0.0, lids=1.0, mouth=0.0, jaw=0.0):
        super().look(yaw, pitch, lids, mouth)
        if self.i == COOK and hasattr(self, "jaw"):
            self.jaw.value = self.mop.value = jaw
            self.msm.value = mouth

    def away(self):
        self.hide(), self.pad.set(), setattr(self.lap, "matrix_world", FAR)

    def sit(self, G, t, w=1.0, row=1.0, nod=0.0, turn=0.0, tilt=0.0, hold=None, look=(0, 0, 1.0, 0.0), aft=False, lean_=0.06, round_=0.0, hint=(0.70, 0.45, -0.60)):
        """G: the canoe. row: 1 rows, 0 holds the paddle still across his knees. hold: matrices for his hands (then he does not row). aft: he has turned round on his bench."""
        s, z = self.side, RISE[self.b]
        M = G @ tr((self.x, self.y + (0.02 if aft else -0.02), z)) @ rot(0.0 if aft else PI, 4, "Z")
        ph = w * t + 0.16 * self.b + 0.05 * (self.i % 2)
        c, u = C(ph), max(0.0, S(ph))
        kw = dict(drop=SIT, nod=nod, turn=turn, tilt=tilt, hint=hint)
        lean = 0.12 + 0.10 * c * row
        if hold is not None or aft:
            self.pose(M, lean=lean_, hands=hold or (("swing", 0.16), ("swing", 0.16)), **kw)
            self.pad.set()
        else:
            tw = -s * 0.10 * c * row + round_                    # round_: he looks back over his shoulder
            self.pose(M, lean=lean, twist=tw, **kw)
            a = 0.16 * c * row
            A = G @ Vector((self.x + s * 0.03, self.y + 0.41 + 0.5 * a, z + 0.86 + 0.04 * u * row))
            P = G @ Vector((s * (half(self.y / L) + 0.075), self.y + 0.34 + a, gun(self.y / L) + 0.06 + 0.15 * u * row))
            d = (P - A).normalized()
            R3 = G.to_3x3()
            self.pad.set(A, d, R3 @ Vector((0.15 * s, 1, 0)))
            for h_ in self.hands:
                h_.set((1.02, 1.05, 1.08, 1.12), 0.85)
            i_in, i_out = (0, 1) if s < 0 else (1, 0)           # he looks to +Y, so his side -1 is at +X
            h = [None, None]
            h[i_in] = self.clasp(self.T, i_in, A - d * 0.004, R3 @ Vector((1, 0, 0)), (0, -0.3, -1), back=0.070, off=0.030)
            h[i_out] = self.clasp(self.T, i_out, A + d * 0.50, d, (0, -1, 0.2))
            if round_:                                          # that hand lets go and comes to rest on his knee
                q = -1 if i_in == 0 else 1
                T3 = self.T.to_3x3().normalized()
                rest = B.grip(self.T @ Vector((q * 0.085, -0.250, 0.885)), T3 @ Vector((-q * 0.25, -0.90, -0.35)), T3 @ Vector((0, 0.35, -0.94)))
                h[i_in] = h[i_in].lerp(rest, min(1.0, abs(round_) / 0.30))
            self.pose(M, lean=lean, twist=tw, hands=tuple(h), **kw)
        self.look(look[0], look[1], look[2], look[3])
        for g in self.leg:                                      # his legs are under the fur
            for e in g:
                e.matrix_world = FAR
        self.lap.matrix_world = G @ tr((self.x, self.y, z)) @ rot(PI if aft else 0.0, 4, "Z")

    def mouth(self):
        return self.head.matrix_world @ (self.hc + Vector((0, -0.112, -0.040)))

    def parts(self):
        return super().parts() + [self.lap]


def lap(m, i):
    """A buffalo robe over his knees; it hides the legs."""
    s = WHO[i][1]
    w = 0.245

    def f(u, v):
        x = (u * 2 - 1) * w
        y = -0.14 + 0.86 * v
        k = np.exp(-(((np.abs(x) - 0.105) / 0.085) ** 2))
        z = 0.375 + 0.105 * k * np.clip((v - 0.10) / 0.25, 0, 1) - 0.34 * np.clip((v - 0.72) / 0.28, 0, 1) ** 1.6 - 0.10 * np.clip((np.abs(x) - 0.19) / 0.06, 0, 1)
        z = z + 0.012 * V.nz(x * 9 + i, y * 9, 1.0) + 0.006 * V.nz(x * 30 + i, y * 30, 1.0)
        return x + 0 * s, y, z
    o = V.grid("w_lap", 31, 41, f, m["robe"])
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.020
    o.matrix_world = FAR
    return o


class Gent(BL.Gent):
    """The man at the back. Good black cloth, a tall hat, black gloves. Not one flake on him."""

    def __init__(self, m):
        q = dict(m, shirtw=m["cuffw"], brass=m["iron"])
        super().__init__(q, "gent", 1.17, "black", "black", "dark2", 0.0, 5)
        BL.groomed(self, q, "dark2")
        for h in self.hands:
            for o in fam(h.root):
                if o.type == "MESH":
                    for k in range(len(o.data.materials)):
                        o.data.materials[k] = m["glove"]
        e = H.empty("gent_hat", self.head, self.hc + Vector((0, 0.004, 0.058)))
        e.rotation_euler.x = -0.05
        lathe("gent_hatl", [(0.150, 0.010), (0.152, 0.004), (0.120, -0.004), (0.099, 0.000), (0.096, 0.016), (0.090, 0.090), (0.097, 0.182), (0.094, 0.190), (0.004, 0.192)], m["silk"], e, n=56)
        lathe("gent_hatb", [(0.0985, 0.006), (0.0975, 0.034)], m["black"], e, n=56)
        e.scale = (1.0, 1.16, 1.0)
        self.pad = Paddle(m, "gent_pad", 2.35, True)

    def stand(self, G, t, d=(0.53, -0.08, -0.85), at=(0.26, 0.42, 1.42), nod=0.0, turn=0.0, tilt=0.0, drop=0.0):
        """In the stern, looking to the bow, both hands on the long paddle."""
        M = G @ tr((0, STERN - 0.05, 0.092)) @ rot(PI, 4, "Z")
        at = (at[0], at[1], at[2] - 0.8 * drop)
        kw = dict(drop=drop, lean=0.02, nod=nod, turn=turn, tilt=tilt, hint=(0.75, 0.35, -0.60), feet=((-0.10, 0.02, 0, 0), (0.10, -0.06, 0, 0)))
        self.pose(M, **kw)
        A, dd, R3 = G @ Vector((at[0], STERN + at[1], at[2])), G.to_3x3() @ Vector(d).normalized(), G.to_3x3()
        self.pad.set(A, dd, R3 @ Vector((0.9, 0.3, 0)))
        for h_ in self.hands:
            h_.set((1.02, 1.05, 1.08, 1.12), 0.85)
        h = [self.clasp(self.T, 0, A + dd * 0.52, dd, (0, -1, 0.2)), self.clasp(self.T, 1, A + dd * 0.06, dd, (0, -1, 0.1))]
        self.pose(M, hands=tuple(h), **kw)

    def away(self):
        self.hide(), self.pad.set()


def myhand(name, m, s):
    """My own hand: a tight black glove, a line of white cuff, the wide sleeve of a black coat."""
    h = B.Hand(name, m["glove"], m["glove"], s=s, arm=0.16, size=1.04)
    rows = []
    for j in range(70):
        u = j / 69
        r = 0.0500 + 0.010 * min(1, u * 9) + 0.016 * u
        f = 0.0045 * S(u * 31 + 1.4 * S(u * 9)) * min(1, u * 6)     # it folds where the arm bends
        rows.append([(C(a) * (r + f * (0.6 + 0.4 * C(a * 2 + u * 7))) * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, u * 11 + s))), S(a) * (r + f) * 0.92 * (1 + 0.05 * noise.noise((C(a) * 2, S(a) * 2, u * 11 + s + 5))), -0.062 - 0.78 * u) for a in [2 * PI * i / 44 for i in range(44)]])
    o = D.loft(name + "_sleeve", rows, m["black"], h.root, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    D.loft(name + "_cuff", [[(C(a) * r, S(a) * r * 0.90, z) for a in [2 * PI * i / 40 for i in range(40)]] for r, z in ((0.0400, -0.075), (0.0425, -0.046), (0.0410, -0.043), (0.0385, -0.046), (0.0370, -0.075))], m["cuffw"], h.root, cap=False)
    return h


# ---------------------------------------------------------------- the land
def river(y):
    return 34 * np.sin(y * 0.0105 + 0.6) + 11 * np.sin(y * 0.031)


def clear(x, y):
    """0 where nothing may grow: the river, the village, the camp."""
    k = np.clip((np.abs(x - 46 - river(y)) - 17) / 5, 0, 1)
    k = k * np.clip((np.hypot((x - VILLAGE[0]) / 1.0, (y - VILLAGE[1]) / 1.5) - 46) / 10, 0, 1)
    return k * np.clip((np.hypot(x - CAMP[0], y - CAMP[1]) - 23) / 7, 0, 1)


def height(x, y):
    h = 9.0 * V.nz(x, y, 0.0085) + 3.0 * V.nz(x, y, 0.031, 3) + 0.35 * V.nz(x, y, 0.21, 6)
    far = np.clip((np.abs(x) - 150) / 190, 0, 1)
    h = h + 46 * far * far * (0.7 + 0.6 * V.nz(x, y, 0.0065, 9))
    return h * clear(x, y)


def spruce(rng, m, h=11.0, r=2.5):
    """Seen from above: tiers of boughs, each with snow lying on it."""
    vs, fs, mi = [], [], []

    def cone(z0, z1, r0, n, mat, wob, ph):
        k = len(vs)
        vs.append((0, 0, z1))
        for i in range(n):
            a = 2 * PI * i / n + ph
            q = r0 * (1 + wob * (1 if i % 2 else -1) + 0.10 * rng.uniform(-1, 1))
            vs.append((C(a) * q, S(a) * q, z0 - 0.10 * r0 * (1 if i % 2 else 0)))
        for i in range(n):
            fs.append((k, k + 1 + i, k + 1 + (i + 1) % n)), mi.append(mat)
    n = 9
    for j in range(n):
        u = j / n
        z0, r0 = h * (0.10 + 0.84 * u), r * (1 - u) ** 0.85 + 0.10
        ph = rng.uniform(0, 6)
        cone(z0, z0 + h * 0.21 * (1 - 0.45 * u), r0, 18, 0, 0.17, ph)
        cone(z0 + 0.07 * r0 + 0.05, z0 + h * 0.21 * (1 - 0.45 * u) + 0.05, r0 * rng.uniform(0.66, 0.84), 18, 1, 0.20, ph + 0.1)
    me = bpy.data.meshes.new("c_spruce")
    me.from_pydata(vs, [], fs)
    me.materials.append(m["needle"]), me.materials.append(m["snowt"])
    me.polygons.foreach_set("material_index", mi)
    return me


def house(m, r, x, y, z, turn, w, d, h, rng, chim=True):
    e = H.empty("c_house", r)
    e.matrix_local = tr((x, y, z)) @ rot(turn, 4, "Z")
    bx("c_hw", (0, 0, h / 2 - 0.5), (w, d, h + 1), m["logw"] if rng.random() < 0.6 else m["stone"], e)
    q, t = 0.55, h + w * 0.52
    E.solid("c_hr", [(-w / 2 - q, -d / 2 - 0.4, h - 0.45), (0, -d / 2 - 0.4, t), (w / 2 + q, -d / 2 - 0.4, h - 0.45), (-w / 2 - q, d / 2 + 0.4, h - 0.45), (0, d / 2 + 0.4, t), (w / 2 + q, d / 2 + 0.4, h - 0.45)], [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1), (3, 4, 5), (0, 3, 5, 2)], m["snowt"], e, False)
    for k in (-1, 1):
        for sx in (-1, 1):
            if rng.random() < 0.85:
                bx("c_hwin", (sx * w * 0.24, k * (d / 2 + 0.02), h * 0.52), (0.80, 0.05, 1.0), m["lamp"], e)
            if rng.random() < 0.7:
                bx("c_hwin", (k * (w / 2 + 0.02), sx * d * 0.24, h * 0.52), (0.05, 0.80, 1.0), m["lamp"], e)
    if chim:
        bx("c_hc", (w * 0.12, d * 0.30, t + 0.2), (0.7, 0.7, 1.8), m["stone"], e)
    return e


def steeple(m, r, x, y, z):
    """A stone church with a bright tin spire and a big iron cross. The foot of the cross is 25 m above the ground."""
    e = H.empty("c_church", r, (x, y, z))
    bx("c_chn", (0, 9.5, 3.6), (9.0, 15.0, 9.2), m["stone"], e)
    E.solid("c_chr", [(-5.1, 1.7, 7.9), (0, 1.7, 13.4), (5.1, 1.7, 7.9), (-5.1, 17.4, 7.9), (0, 17.4, 13.4), (5.1, 17.4, 7.9)], [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1), (3, 4, 5), (0, 3, 5, 2)], m["snowt"], e, False)
    bx("c_cht", (0, 0, 6.5), (4.2, 4.2, 15.0), m["stone"], e)
    for k in range(4):
        bx("c_chw", (S(k * PI / 2) * 2.12, -C(k * PI / 2) * 2.12, 11.4), (1.1 if k % 2 == 0 else 0.06, 0.06 if k % 2 == 0 else 1.1, 2.3), m["lamp"], e)
    for z0, w in ((14.0, 4.7), (13.6, 4.45)):
        bx("c_chs", (0, 0, z0), (w, w, 0.30), m["tinr"], e)
    prof = [(2.25, 14.15), (1.55, 15.2), (1.32, 15.7), (1.30, 17.6), (1.62, 17.75), (1.60, 17.95), (1.02, 18.7), (0.66, 20.3), (0.36, 22.6), (0.13, 24.6), (0.085, 25.0)]
    o = D.loft("c_spire", [[(C(a) * q, S(a) * q, zz) for a in [2 * PI * i / 8 + PI / 8 for i in range(8)]] for q, zz in prof], m["tinr"], e)
    o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
    cross(m, e, (0, 0, 25.0))
    for q, zz in ((1.70, 17.97), (4.75 / 1.41, 14.17)):         # snow on the ledges
        D.loft("c_chsn", [[(C(a) * q * k, S(a) * q * k, zz + h) for a in [2 * PI * i / 8 + PI / 8 for i in range(8)]] for k, h in ((1.0, 0.0), (0.98, 0.09), (0.70, 0.16))], m["snowt"], e, cap=False)
    return e


def cross(m, par, at, k=1.0):
    """Wrought iron, 2.3 m tall, with trefoil ends and a ring of rays."""
    e = H.empty("c_cross", par, at)
    e.scale = (k, k, k)
    bx("c_crv", (0, 0, 1.15), (0.085, 0.060, 2.30), m["iron"], e, 0.012), bx("c_crh", (0, 0, 1.55), (1.36, 0.060, 0.085), m["iron"], e, 0.012)
    for x, z in ((-0.68, 1.55), (0.68, 1.55), (0, 2.30)):
        d = Vector((x, 0, z - 1.55)).normalized()
        for q in (0.0, 1.05, -1.05):
            v = Matrix.Rotation(q * 1.3, 3, "Y") @ d
            c = Vector((x, 0, z)) + v * 0.085
            D.loft("c_crt", [[(c.x + C(a) * w, yy, c.z + S(a) * w) for a in [2 * PI * i / 20 for i in range(20)]] for yy, w in ((-0.024, 0.040), (-0.030, 0.052), (0.030, 0.052), (0.024, 0.040))], m["iron"], e)
    for a in range(4):
        q = PI / 4 + a * PI / 2
        for w in (-0.22, 0.0, 0.22):
            D.tube("c_crr", [Vector((C(q + w) * 0.07, 0, 1.55 + S(q + w) * 0.07)), Vector((C(q + w) * (0.40 if w == 0 else 0.31), 0, 1.55 + S(q + w) * (0.40 if w == 0 else 0.31)))], 0.012, m["iron"], e)
    lathe("c_crb", [(0.02, 0.30), (0.14, 0.20), (0.19, 0.06), (0.14, -0.08), (0.05, -0.16)], m["iron"], e, n=28)
    heap("c_crsn", m["snow"], e, (-0.36, 0, 1.600), (0.26, 0.034, 0.035), 2.0), heap("c_crsn", m["snow"], e, (0.36, 0, 1.600), (0.27, 0.034, 0.032), 5.0)
    return e


class Land:
    """set(matrix): where the ground is under the canoe."""

    def __init__(self, m, seed=4):
        rng, r = random.Random(seed), H.empty("c_land")
        self.root = r
        g = V.grid("c_ground", 260, 330, lambda u, v: ((lambda x, y: (x, y, height(x, y)))(-390 + 780 * u, -420 + 990 * v)), m["land"])
        g.parent = r
        yy = np.linspace(-430, 570, 220)
        rv = river(yy) + 46
        q = D.loft("c_river", [[(float(x + k), float(y), 0.10) for k in (-16.5, -8, 0, 8, 16.5)] for x, y in zip(rv, yy)], m["ice"], r, cap=False, closed=False)
        q.visible_shadow = False
        n, pts = 0, []
        R = np.random.default_rng(seed)
        X = R.normal(0, 95, 40000)
        Y = R.uniform(-400, 555, 40000)
        ok = (np.abs(X) < 330) & (clear(X, Y) > 0.7)
        X, Y = X[ok], Y[ok]
        grid = {}
        keep = []
        for i, (x, y) in enumerate(zip(X, Y)):                  # not two in one place
            k = (int(x // 3.4), int(y // 3.4))
            if k in grid:
                continue
            grid[k] = 1
            keep.append(i)
        X, Y = X[keep], Y[keep]
        Z = height(X, Y)
        me = [spruce(rng, m, h, w) for h, w in ((11.5, 2.5), (9.0, 2.2), (13.5, 2.7), (7.0, 1.9))]
        for k in range(4):
            sp = [(float(x), float(y), float(z) - 0.3, rng.uniform(0.75, 1.25), rng.uniform(0, 6.28)) for j, (x, y, z) in enumerate(zip(X, Y, Z)) if j % 4 == k]
            W.scatter("c_wood", me[k], sp).parent = r
        self.count = len(X)
        # the village
        vx, vy = VILLAGE
        steeple(m, r, vx, vy, 0)
        for x, y, a, w, d, h in ((-15, -14, 0.2, 7, 9, 3.4), (-17, 6, -0.1, 7, 10, 3.2), (-16, 26, 0.15, 6.5, 9, 3.3), (15, -22, 0.1, 7, 9, 3.4), (14, -3, -0.12, 6.5, 8, 3.2), (17, 20, 0.1, 7, 10, 3.6), (-30, -4, 0.5, 7, 9, 3.2), (-32, 18, 0.4, 6, 8, 3.0),
                                 (-14, -38, 0.05, 7, 9, 3.4), (13, -44, -0.2, 7, 9, 3.3), (-27, -28, 0.7, 6.5, 8, 3.1), (12, 40, 0.3, 7, 9, 3.3), (-14, 48, 0.0, 7, 9, 3.4)):
            house(m, r, vx + x, vy + y, 0, a, w, d, h, rng)
        self.camp(m, r, rng)

    def camp(self, m, r, rng):
        """A long log cabin with a stove pipe, a woodpile, a lantern on a hook. Its door looks to -Y."""
        e = self.cabin = H.empty("c_camp", r, (CAMP[0] + 3.2, CAMP[1] + 9.0, 0))
        w, d, h = 8.4, 5.6, 2.35
        for k in range(9):
            z = 0.14 + k * 0.265
            for y in (-d / 2, d / 2):
                for x0, x1 in (((-w / 2 - 0.3, -0.62), (0.62, 1.42), (2.58, w / 2 + 0.3)) if y < 0 and 3 <= k <= 6 else ((-w / 2 - 0.3, -0.62), (0.62, w / 2 + 0.3)) if y < 0 and k < 8 else ((-w / 2 - 0.3, w / 2 + 0.3),)):
                    D.tube("c_log", [Vector((x0, y, z)), Vector(((x0 + x1) / 2, y + 0.012, z)), Vector((x1, y, z))], 0.142, m["logw"], e)
            for x in (-w / 2, w / 2):
                D.tube("c_log", [Vector((x, -d / 2 - 0.3, z + 0.13)), Vector((x + 0.01, 0, z + 0.13)), Vector((x, d / 2 + 0.3, z + 0.13))], 0.142, m["logw"], e)
        bx("c_cdoor", (0, -d / 2 + 0.02, 1.08), (1.20, 0.10, 2.16), m["rail"], e, 0.01)
        bx("c_cwin", (2.0, -d / 2 + 0.05, 1.33), (1.14, 0.05, 1.00), m["lamp"], e)
        for x in (1.72, 2.0, 2.28):
            bx("c_cbar", (x, -d / 2 - 0.02, 1.33), (0.045, 0.05, 1.02), m["rail"], e)
        bx("c_cbar", (2.0, -d / 2 - 0.02, 1.33), (1.16, 0.05, 0.045), m["rail"], e)
        t = h + 1.75

        def roof(u, v):
            x = -w / 2 - 0.55 + (w + 1.1) * u
            y = (-d / 2 - 0.75) + (d + 1.5) * v
            z = t - np.abs(y) * (t - h + 0.12) / (d / 2 + 0.2)
            z = z + 0.10 + 0.07 * V.nz(x, y, 0.7) + 0.13 * np.minimum(1, (0.5 - np.abs(v - 0.5)) * 14) * np.minimum(1, (0.5 - np.abs(u - 0.5)) * 18)
            return x, y, z
        o = V.grid("c_croof", 70, 60, roof, m["snowt"])
        o.parent = e
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.26
        for x in (-w / 2, w / 2):
            E.solid("c_gable", [(x, -d / 2, h), (x, d / 2, h), (x, 0, t - 0.1)], [(0, 1, 2)], m["logw"], e, False)
        lathe("c_pipe", [(0.10, 0.0), (0.10, 1.25), (0.15, 1.27), (0.15, 1.36), (0.02, 1.46)], m["iron"], e, (-2.2, 0.8, t - 0.55), 24)
        R = random.Random(8)
        for j in range(4):
            for i in range(11 - j):
                x, z = -4.0 + 0.30 * i + 0.15 * j, 0.15 + 0.255 * j
                D.tube("c_wood_", [Vector((x, -d / 2 - 0.95, z)), Vector((x, -d / 2 - 0.40, z + 0.004))], 0.135 * R.uniform(0.85, 1.0), m["logw"], e)
        heap("c_wsn", m["snow"], e, (-2.5, -d / 2 - 0.68, 1.12), (1.35, 0.32, 0.13), 3.0)
        # who walked where: eight men from the door to the canoe, and one line of narrow shoes that comes out of the woods to its stern
        dent = V.M("c_dent", (0.30, 0.38, 0.54), 1.0) if hasattr(V, "M") else D.mat("c_dent", (0.30, 0.38, 0.54), 1.0)
        vs, fs = [], []

        def step(x, y, a, s, w, ln):
            for (u0, r0, r1) in ((0.055 * ln, 0.046 * w, 0.088 * ln), (-0.100 * ln, 0.036 * w, 0.044 * ln)):
                k = len(vs)
                for i in range(14):
                    q = 2 * PI * i / 14
                    px, py = C(q) * r0 + s, S(q) * r1 + u0
                    vs.append((x + C(a) * px - S(a) * py, y + S(a) * px + C(a) * py, 0.012))
                fs.append(tuple(range(k, k + 14)))

        def trail(P, w, ln, stride, wob):
            Q_ = D.bez([Vector((*p, 0)) for p in P], 90)
            d, k = 0.0, 0
            for a, b in zip(Q_, Q_[1:]):
                d += (b - a).length
                if d > stride:
                    d, k = 0.0, k + 1
                    g = math.atan2(-(b - a).x, (b - a).y)
                    step(a.x + wob * R.uniform(-1, 1), a.y + wob * R.uniform(-1, 1), g + 0.1 * wob * R.uniform(-9, 9), 0.095 if k % 2 else -0.095, w, ln)
        cx, cy = CAMP
        for i in range(8):
            y_ = -3.6 + 1.0 * i
            trail([(cx + 3.2 + R.uniform(-0.4, 0.4), cy + 5.6), (cx + 1.6 + R.uniform(-1, 1), cy + 3.2), (cx - 1.0 + 0.5 * y_, cy + 1.6 + R.uniform(-0.5, 0.5)), (cx - 3.0 + 0.97 * y_, cy + 2.4 - 0.25 * y_)], 1.25, 1.25, 0.62, 0.07)
        trail([(cx + 0.5, cy - 14.0), (cx - 3.2, cy - 8.5), (cx - 5.0, cy - 3.0), (cx - 7.3, cy + 3.9)], 0.85, 1.12, 0.74, 0.0)
        E.solid("c_prints", vs, fs, dent, r, False)

    def set(self, M=None):
        self.root.matrix_world = M or FAR


class Pane:
    """The farmhouse with the dance in it: whitewashed logs, blue shutters, a window of twelve panes; it looks to -Y. Behind the curtain people turn."""

    def __init__(self, m):
        have = set(bpy.data.objects)
        r = self.root = H.empty("c_pane", None, (WX, 0, 0))
        for k in range(12):
            z = 0.12 + 0.27 * k
            for x0, x1 in (((-3.6, -0.72), (0.72, 3.6)) if 3 <= k <= 8 else ((-3.6, 3.6),)):
                bx("p_log", ((x0 + x1) / 2, 0, z), (x1 - x0, 0.24, 0.258), m["wallw"], r, 0.03)
        for a, b in (((0, -0.04, 0.80), (1.62, 0.34, 0.09)), ((0, -0.02, 2.44), (1.62, 0.30, 0.10)), ((-0.76, -0.02, 1.62), (0.10, 0.30, 1.56)), ((0.76, -0.02, 1.62), (0.10, 0.30, 1.56))):
            bx("p_fr", a, b, m["rail"], r, 0.008)
        for x in (-0.36, 0.0, 0.36):
            bx("p_bar", (x, 0.02, 1.62), (0.032 if x else 0.052, 0.045, 1.56), m["rail"], r)
        for z in (1.23, 1.62, 2.01):
            bx("p_bar", (0, 0.02, z), (1.46, 0.045, 0.032), m["rail"], r)
        for s in (-1, 1):
            e = H.empty("p_sh", r, (s * 0.84, -0.165, 1.62))
            e.rotation_euler.z = -s * 0.12
            bx("p_shb", (s * 0.36, 0, 0), (0.70, 0.045, 1.60), m["shutter"], e, 0.006)
            for z in (-0.55, 0.0, 0.55):
                bx("p_shs", (s * 0.36, -0.032, z), (0.66, 0.022, 0.09), m["shutter"], e, 0.004)
        glow = V.grid("p_glow", 2, 2, lambda u, v: (-0.9 + 1.8 * u, 0.62 + 0 * u, 0.7 + 1.9 * v), m["room"])
        glow.parent = r
        heap("p_sill", m["snow"], r, (0, -0.13, 0.848), (0.80, 0.12, 0.060), 6.0)
        for k in range(11):
            x = -0.74 + 0.148 * k
            ln = 0.09 + 0.10 * abs(S(k * 2.3))
            D.tube("p_ice", [Vector((x, -0.12, 2.40)), Vector((x, -0.12, 2.40 - ln * 0.6)), Vector((x + 0.002, -0.12, 2.40 - ln))], 0.010, m["snow"], r)
        gr = V.grid("p_ground", 60, 60, lambda u, v: (-7 + 14 * u, -9 + 9.1 * v, -0.02 + 0.10 * V.nz(-7 + 14 * u, 9.1 * v, 0.5) + 0.03 * V.nz(-7 + 14 * u, 9.1 * v, 2.0) + 0.42 * np.exp(-((9.1 - 9.1 * v) / 0.9) ** 2)), m["snow"])
        gr.parent = r
        self.pairs = []
        for k in range(3):                                      # a man and a woman, cut out of black
            e = H.empty(f"p_pair{k}", r)
            for w, skirt in ((0, False), (1, True)):
                g = H.empty("p_one", e, ((w * 2 - 1) * 0.205, 0, 0))
                body = [(0.0, 0.0), (0.0, 0.0)]
                if skirt:
                    body = [(-0.30, 0.0), (-0.25, 0.35), (-0.10, 0.80), (-0.085, 0.95), (-0.135, 1.22), (-0.10, 1.32), (-0.035, 1.36), (-0.035, 1.40)]
                    hd, cy = 0.118, 1.52
                else:
                    body = [(-0.13, 0.0), (-0.15, 0.5), (-0.155, 0.90), (-0.165, 1.10), (-0.195, 1.36), (-0.15, 1.46), (-0.045, 1.50), (-0.042, 1.55)]
                    hd, cy = 0.122, 1.68
                P = [(x * 1.32, z) for x, z in body] + [(hd * S(a) * 0.86 * -1, cy - hd * 1.12 * C(a)) for a in np.linspace(0.45, PI - 0.02, 12)]
                P = P + [(-x, z) for x, z in reversed(P)]
                if skirt:                                       # a bun
                    P = P[:len(P) // 2] + [(-0.035, cy + 0.16), (0.035, cy + 0.16)] + P[len(P) // 2:]
                E.solid("p_cut", [(x, 0, z) for x, z in P], [tuple(range(len(P)))], m["shade"], g, False)
            D.tube("p_arms", [Vector((-0.30, -0.004, 1.32)), Vector((-0.05, -0.004, 1.28)), Vector((0.05, -0.004, 1.26)), Vector((0.28, -0.004, 1.18))], 0.042, m["shade"], e)
            self.pairs.append(e)
        self.obs = [o for o in bpy.data.objects if o not in have]

    def set(self, on, t=0.0, kiss=0.0):
        show(self.obs, on)
        for k, e in enumerate(self.pairs):
            u = 1.35 * t + k * 2.1
            x = 0.62 * S(u * 0.55 + k) * (1 - kiss) + (0.10, -0.95, 1.05)[k] * kiss
            q = C(u * 1.35)
            q = math.copysign(max(0.62, abs(q)), q) * (1 - kiss) + 1.0 * kiss
            e.matrix_local = tr((x, 0.42 + 0.05 * k, 0.55 + 0.055 * abs(S(u * 2.7)) * (1 - kiss) - 0.02 * k)) @ Matrix.Diagonal((q * (1 - 0.28 * kiss), 1, 1, 1))


# ---------------------------------------------------------------- the air
class Snow:
    """Flakes that fly past. set(t, camera, wind (m/s), size of the box)."""

    def __init__(self, n=1100, seed=6):
        m, _ = V.emit("c_flake", (0.80, 0.88, 1.0), 0.55)
        self.f = E.Specks("c_flakes", n, m, 0.0085, seed, 0.9)
        self.r = np.random.default_rng(seed + 1).random((n, 3))
        self.f.o.visible_shadow = False

    def set(self, t, cam=None, wind=(0, -7, -1.2), box=(9.0, 14.0, 9.0), near=1.7):
        if cam is None:
            return self.f.set(None)
        B_ = np.array(box)
        c = np.array(cam)
        P = (self.r * B_ + np.array(wind) * t * (0.8 + 0.4 * self.r[:, :1]) + 0.16 * np.sin(2.1 * t + 9 * self.r[:, [1, 2, 0]]) - c) % B_ - B_ / 2
        d = np.linalg.norm(P, axis=1)
        P[d < near] += (0, 0, -300)
        self.f.set(P + c, 0.0)


def stars(seed=2, n=520):
    rng = random.Random(seed)
    bm = bmesh.new()
    for _ in range(n):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.9 + 0.10)).normalized()
        c, s = d * 760, 0.62 * rng.uniform(0.5, 1) ** 2 * (2.0 if rng.random() < 0.07 else 1.1)
        u = d.cross(Vector((0.3, 0.2, 1))).normalized() * s
        v = d.cross(u).normalized() * s
        bm.faces.new([bm.verts.new(c + a) for a in (u, v, -u, -v)])
    o = D.obj("c_stars", bm, V.emit("c_star_", (0.80, 0.88, 1.0), 1.6)[0], shade=False)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


class Moon:
    def __init__(self, m):
        self.o = K.disc("c_moond", 1.0, m["moon"], None, 0.0, 0.001, 64)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        self.h = HU.halo("c_moonh", (0.62, 0.76, 1.0))

    def set(self, cam, d=None, r=0.052, k=0.34):
        """d: which way it is from the camera, r: its size as an angle."""
        if d is None:
            self.o.matrix_world = FAR
            return self.h((0, 0, -300), cam, 1, 0)
        p = Vector(cam) + Vector(d).normalized() * 700
        self.o.matrix_world = tr(p) @ (-Vector(d)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(700 * r, 4)
        self.h(tuple(Vector(cam) + Vector(d).normalized() * 690), cam, 690 * r * 5.2, k)


class Count:
    """The numbers one to eight, over their heads."""

    def __init__(self, m):
        self.o = [K.text(f"c_n{k + 1}", str(k + 1), 1.0, m["num"], (0, 0, -300), (0, 0, 0), None, 0.03, NUM) for k in range(8)]
        for o in self.o:
            o.visible_shadow = False

    def set(self, k, at=None, cam=None, s=0.2):
        o = self.o[k]
        o.hide_render = o.hide_viewport = at is None or s < 0.002
        if at is None:
            return
        o.matrix_world = tr(at) @ (Vector(cam) - Vector(at)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(s, 4)

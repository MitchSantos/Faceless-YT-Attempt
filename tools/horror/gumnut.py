"""EP87: a gum forest at night, a guide with forks in his hat, and what sits in the trees.
x = 0 the path through the forest (it runs along +Y), x = 1000 the camp fire, x = 2000 the dining room, x = 3000 the crown of a tree in the moonlight. Metres.
Whatever glints in this forest is either a fork or an eye."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import allee as AL
import barbe as A
import basso as BS
import bazyl as BA
import belle as BL
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import car as K
import detail as D
import eire as E
import fuente as FU
import gott as GT
import hag as H
import marche as MC
import murmur as MU
import outback as OB
import ruban as RU
import salar as SA
import soot as SO
import station as Q
import umi as U
import varde as VD
import village as V
import vitrine as VI
import wheat as W

PI, S, C = math.pi, math.sin, math.cos
FAR = Matrix.Translation((0, 0, -300))
tr, rot = Matrix.Translation, Matrix.Rotation
fam, show, bx, lathe, ease = GT.fam, GT.show, A.bx, A.lathe, A.ease
CX, RX, TX = 1000.0, 2000.0, 3000.0
FONT = VD.FONT


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def frame(p, z, y=None):
    """A matrix at p whose +Z points along z and whose +Y is as close to y as it can be."""
    z = V3(z).normalized()
    y = V3(y if y is not None else (0, 1, 0))
    y = y - z * y.dot(z)
    if y.length < 1e-4:
        y = V3((1, 0, 0)) - z * z.x
    y.normalize()
    x = y.cross(z)
    return Matrix(((x.x, y.x, z.x, p[0]), (x.y, y.y, z.y, p[1]), (x.z, y.z, z.z, p[2]), (0, 0, 0, 1)))


# ---------------------------------------------------------------- fur
def furmat(name, sheen=0.25):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "tone"
    nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.75, 0.18
    b.inputs["Sheen Weight"].default_value = sheen
    return m


def _balls(balls, rng, n):
    """n points spread over the outside of several ellipsoids (centre, radii), with their normals."""
    P, N = [], []
    w = np.array([(r[0] * r[1] + r[1] * r[2] + r[0] * r[2]) for _, r in balls])
    for (c, r), k in zip(balls, (n * w / w.sum()).astype(int) + 1):
        d = rng.normal(size=(int(k * 2.6), 3))
        d /= np.linalg.norm(d, axis=1)[:, None]
        a = np.sqrt((d / np.array(r)) ** 2 @ np.ones(3))
        d = d[rng.random(len(d)) < a * min(r)][:k]
        P.append(np.array(c) + d * np.array(r))
        q = d / np.array(r)
        N.append(q / np.linalg.norm(q, axis=1)[:, None])
    P, N = np.concatenate(P), np.concatenate(N)
    ok = np.ones(len(P), bool)
    for c, r in balls:
        ok &= (((P - np.array(c)) / np.array(r)) ** 2).sum(1) > 0.93
    return P[ok], N[ok]


def _wave(p, f, seed):
    r = np.random.default_rng(seed)
    out = np.zeros(len(p))
    for _ in range(6):
        out += np.sin(p @ (r.normal(size=3) * f) + r.uniform(0, 6.3))
    return out / 6


def pelt(name, balls, n, m, length, lie, tone, seed=1, lift=0.75, skin=None, width=0.0021, segs=3):
    """One piece of an animal: its ellipsoids and the wool on them, as one mesh.
    length(P, N) -> metres; lie(P, N) -> the way it is combed; tone(P, N) -> colours (n, 3); skin: how dark it is underneath."""
    rng = np.random.default_rng(seed)
    vs, fs, col, base = [], [], [], 0
    for c, r in balls:
        nu, nv = 40, 22
        u, v = np.meshgrid(np.linspace(0, 2 * PI, nu, endpoint=False), np.linspace(0.02, PI - 0.02, nv))
        d = np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)], -1).reshape(-1, 3)
        p = np.array(c) + d * np.array(r)
        q = d / np.array(r)
        vs.append(p), col.append(tone(p, q / np.linalg.norm(q, axis=1)[:, None]) * (0.40 if skin is None else skin))
        for j in range(nv - 1):
            for i in range(nu):
                a, b = base + j * nu + i, base + j * nu + (i + 1) % nu
                fs.append((a, a + nu, b + nu, b))
        base += len(p)
    P, N = _balls(balls, rng, n)
    n = len(P)
    L = np.broadcast_to(np.asarray(length(P, N), float), (n,)) * rng.uniform(0.70, 1.15, n)
    t = np.array(lie(P, N), float) * np.ones((n, 1))
    t = t - (t * N).sum(1)[:, None] * N
    clump = np.stack([_wave(P, 46, seed + s) for s in (1, 2, 3)], 1) * 0.42
    d = t * (1.05 - lift) + N * lift + clump + rng.normal(size=(n, 3)) * 0.13
    d /= np.linalg.norm(d, axis=1)[:, None]
    side = np.cross(d, N + rng.normal(size=(n, 3)) * 0.4)
    side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9
    curl = np.cross(N, d) * rng.normal(size=(n, 1)) * 0.22 - np.array((0, 0, 0.16)) + t * 0.18
    u = np.linspace(0, 1, segs + 1)
    X = P[:, None] - N[:, None] * 0.004 + (d[:, None] * u[None, :, None] + curl[:, None] * (u ** 2)[None, :, None]) * L[:, None, None]
    wd = (width * (1 - 0.72 * u ** 1.5))[None, :, None] * np.clip(L / 0.028, 0.45, 1.4)[:, None, None]
    hv = np.concatenate([X - side[:, None] * wd, X + side[:, None] * wd], 1).reshape(-1, 3)
    j = np.arange(segs)
    b = np.arange(n)[:, None] * 2 * (segs + 1) + base
    f = np.stack([b + j, b + j + 1, b + segs + 1 + j + 1, b + segs + 1 + j], -1).reshape(-1, 4)
    ct = tone(P, N) * (1 + 0.32 * _wave(P, 34, seed + 9) + rng.normal(size=n) * 0.16)[:, None].clip(0.4, 1.7)
    sh = 0.42 + 0.95 * u ** 0.8
    hc = (ct[:, None] * sh[None, :, None])
    vs.append(hv), col.append(np.concatenate([hc, hc], 1).reshape(-1, 3))
    V_, C_ = np.concatenate(vs), np.concatenate(col)
    me = bpy.data.meshes.new(name)
    me.from_pydata(V_.tolist(), [], fs + f.tolist())
    at = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.concatenate([C_, np.ones((len(C_), 1))], 1).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(m)
    return me


GREY, RUST, PALE, WHITE, DARK = (np.array(q) for q in ((0.150, 0.138, 0.132), (0.215, 0.120, 0.070), (0.400, 0.365, 0.330), (0.600, 0.570, 0.530), (0.055, 0.047, 0.043)))


def mix(a, b, k):
    k = np.clip(k, 0, 1)[:, None]
    return a * (1 - k) + b * k


HEAD = [((0, 0, 0), (0.205, 0.180, 0.170)), ((0.120, -0.040, -0.060), (0.110, 0.115, 0.095)), ((-0.120, -0.040, -0.060), (0.110, 0.115, 0.095)), ((0, -0.120, -0.075), (0.088, 0.085, 0.066))]
EYE = V3((0.094, -0.1310, 0.032))
EAR = V3((0.188, 0.012, 0.118))
JAW = V3((0, -0.060, -0.105))


def bearmesh(m):
    """Every piece of the bear once; all the bears share them."""
    f = m["gn_fur"]
    z3 = lambda *v: np.array(v, float)    # noqa: E731
    out = {}
    # the body: pear-shaped, rust on the back, pale in front
    body = [((0, 0.010, 0.215), (0.265, 0.235, 0.225)), ((0, 0.000, 0.400), (0.215, 0.185, 0.210)), ((0, -0.010, 0.545), (0.150, 0.135, 0.110))]
    tb = lambda P, N: mix(mix(GREY, RUST, sm((P[:, 1] + 0.02) / 0.16) * 0.75), PALE, sm((-N[:, 1] - 0.35) / 0.4) * sm((0.17 - np.abs(P[:, 0])) / 0.07))    # noqa: E731
    out["body"] = pelt("dp_body", body, 26000, f, lambda P, N: 0.040, lambda P, N: z3(0, 0.05, -1), tb, 11, 0.62)
    # the head: round and wide, short wool round the mouth and the nose
    def lh(P, N):
        r = np.hypot(P[:, 0] / 0.085, (P[:, 2] + 0.045) / 0.085)
        face = sm((-P[:, 1] - 0.09) / 0.05)
        L = 0.030 * (1 - face) + face * np.interp(r, (0, 0.55, 1.0, 1.8), (0.007, 0.011, 0.019, 0.028))
        e = np.minimum(np.linalg.norm(P - np.array(EYE), axis=1), np.linalg.norm(P - np.array((-EYE.x, EYE.y, EYE.z)), axis=1))
        L = np.where(e < 0.070, np.clip((e - 0.032) * 0.62, 0.006, 0.022), L)
        return np.where((np.abs(P[:, 0]) > 0.15) & (P[:, 2] < 0), 0.046, L)
    th = lambda P, N: mix(mix(GREY, RUST, sm((P[:, 2] - 0.04) / 0.12) * 0.40), WHITE, sm((-P[:, 2] - 0.062) / 0.035) * sm((-P[:, 1] - 0.02) / 0.05))    # noqa: E731
    out["head"] = pelt("dp_head", HEAD, 46000, f, lh, lambda P, N: np.stack([P[:, 0] * 3.0, 0.5 + 0 * P[:, 0], P[:, 2] * 2.2 - 0.12], 1), th, 21, 0.50, 0.62, 0.0019)
    # an ear: a round pad with a white mop in front
    te = lambda P, N: mix(GREY * 0.8, WHITE, sm((-P[:, 1] + 0.006) / 0.02))    # noqa: E731
    out["ear"] = pelt("dp_ear", [((0, 0, 0.030), (0.098, 0.034, 0.092))], 7000, f, lambda P, N: np.where(P[:, 1] < 0, 0.060, 0.030) * (0.7 + 0.5 * sm(-P[:, 2] / 0.08 + 0.4)), lambda P, N: np.stack([P[:, 0] * 6, -0.35 + 0 * P[:, 0], P[:, 2] * 7 - 0.10], 1), te, 31, 0.55, 0.35, 0.0019)
    # limbs, along +Z from the joint
    ta = lambda P, N: mix(GREY, RUST, sm((N[:, 1]) / 0.6) * 0.55)    # noqa: E731
    out["arm1"] = pelt("dp_arm1", [((0, 0, 0.02), (0.098, 0.095, 0.095)), ((0, 0, 0.115), (0.082, 0.080, 0.130))], 8000, f, lambda P, N: 0.034, lambda P, N: z3(0, 0, 1), ta, 41, 0.60)
    out["arm2"] = pelt("dp_arm2", [((0, 0, 0.010), (0.078, 0.078, 0.080)), ((0, 0, 0.115), (0.066, 0.064, 0.125))], 7000, f, lambda P, N: 0.030, lambda P, N: z3(0, 0, 1), ta, 51, 0.58)
    out["leg1"] = pelt("dp_leg1", [((0, 0, 0.02), (0.130, 0.125, 0.120)), ((0, 0, 0.130), (0.105, 0.102, 0.130))], 9000, f, lambda P, N: 0.036, lambda P, N: z3(0, 0, 1), ta, 61, 0.60)
    out["leg2"] = pelt("dp_leg2", [((0, 0, 0.010), (0.095, 0.092, 0.085)), ((0, 0, 0.090), (0.075, 0.072, 0.100))], 6000, f, lambda P, N: 0.030, lambda P, N: z3(0, 0, 1), ta, 71, 0.58)
    # a paw: +Z to the fingers, palm -Y
    tp = lambda P, N: mix(mix(GREY, PALE, sm((P[:, 2] - 0.02) / 0.05) * 0.5), DARK, sm((-N[:, 1] - 0.55) / 0.2))    # noqa: E731
    toes = [((x, 0.004, z), (0.0185, 0.0200, 0.0330)) for x, z in ((-0.043, 0.088), (-0.015, 0.102), (0.016, 0.102), (0.045, 0.086))] + [((0.062, -0.012, 0.030), (0.0190, 0.0190, 0.0300))]
    out["paw"] = pelt("dp_paw", [((0, 0, 0.030), (0.064, 0.036, 0.068))] + toes, 7000, f, lambda P, N: np.where(N[:, 1] < -0.5, 0.003, 0.017), lambda P, N: z3(0, 0, 1), tp, 81, 0.45, 0.8, 0.0017)
    out["chin"] = pelt("dp_chin", [((0, -0.055, -0.012), (0.070, 0.062, 0.030))], 3000, f, lambda P, N: 0.012, lambda P, N: z3(0, 0.3, -1), lambda P, N: np.ones((len(P), 1)) * WHITE, 91, 0.5)
    lid = pelt("dp_lid", [((0, 0, 0), (0.0432, 0.0432, 0.0432))], 11000, f, lambda P, N: np.where(P[:, 2] > 0.002, 0.0070, 0.0002), lambda P, N: z3(0, 0.3, 1), lambda P, N: mix(DARK * 0.7, GREY * 0.9, sm((P[:, 2] - 0.001) / 0.012)), 95, 0.40, 0.8, 0.0012)
    v = np.array([q.co for q in lid.vertices])                   # only the upper half of the ball
    low = v[:, 2] < 0
    v[low, 2] = 0
    r = np.linalg.norm(v[low], axis=1)
    v[low] *= (np.minimum(r, 0.0422) / (r + 1e-9))[:, None]
    lid.vertices.foreach_set("co", v.ravel())
    out["lid"] = lid
    return out


def _spike(rows, m, name, sides=10):
    """A pointed thing along a line: rows = (point, radius)."""
    P = [V3(p) for p, _ in rows]
    vs = []
    for i, (p, r) in enumerate(rows):
        t = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        F = frame(p, t, (0.3, 1, 0.1))
        vs.append([F @ V3((C(2 * PI * j / sides) * r, S(2 * PI * j / sides) * r, 0)) for j in range(sides)])
    v = [q for row in vs for q in row]
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(len(rows) - 1) for j in range(sides)]
    f += [tuple(range(sides))[::-1], tuple(range((len(rows) - 1) * sides, len(rows) * sides))]
    return v, f


def _many(name, parts, m):
    vs, fs, b = [], [], 0
    for v, f in parts:
        vs += [tuple(q) for q in v]
        fs += [tuple(i + b for i in q) for q in f]
        b += len(v)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
    me.materials.append(m)
    return me


def _claws(m):
    out = []
    for x, y, z, a, g in ((-0.043, 0.004, 0.114, -0.10, 1.0), (-0.015, 0.004, 0.130, -0.03, 1.08), (0.016, 0.004, 0.130, 0.03, 1.08), (0.045, 0.004, 0.112, 0.12, 1.0), (0.066, -0.014, 0.054, 0.55, 0.95)):
        d, rows = V3((S(a), 0.10, C(a))), []
        for i in range(9):
            u = i / 8
            p = V3((x, y, z)) + d * 0.052 * g * u + V3((0, -0.030 * g * u ** 2.0, 0))
            rows.append((p, 0.0098 * (1 - u) ** 0.75 + 0.0007))
        out.append(_spike(rows, m, "c"))
    return _many("dp_claws", out, m)


def irismat():
    """An eye of theirs: brown at the rim, orange inside, a slit that stands upright."""
    m = D.mat("gn_iris", (0.5, 0.2, 0.05), 0.08)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    for k in ("Base Color", "Normal"):
        for l_ in list(p.inputs[k].links):
            nt.links.remove(l_)
    new, L = nt.nodes.new, nt.links.new
    tc, sep = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])

    def math_(op, a, b):
        q = new("ShaderNodeMath")
        q.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                L(x, q.inputs[i])
        return q.outputs[0]
    x, z = sep.outputs["X"], sep.outputs["Z"]
    slit = new("ShaderNodeValue")
    slit.outputs[0].default_value = 0.0045
    r = math_("SQRT", math_("ADD", math_("MULTIPLY", x, x), math_("MULTIPLY", z, z)), 0.0)
    e = math_("SQRT", math_("ADD", math_("POWER", math_("DIVIDE", math_("ABSOLUTE", x, 0.0), slit.outputs[0]), 2.0), math_("POWER", math_("DIVIDE", math_("ABSOLUTE", z, 0.0), 0.0265), 2.0)), 0.0)
    ramp = new("ShaderNodeValToRGB")
    L(math_("DIVIDE", r, 0.0395), ramp.inputs[0])
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.10, (0.90, 0.36, 0.045, 1)
    el[1].position, el[1].color = 0.99, (0.016, 0.009, 0.006, 1)
    for at, c in ((0.55, (0.72, 0.235, 0.022, 1)), (0.80, (0.250, 0.070, 0.012, 1)), (0.88, (0.030, 0.014, 0.008, 1))):
        q = el.new(at)
        q.color = c
    pup = new("ShaderNodeMapRange")
    L(e, pup.inputs["Value"])
    pup.inputs["From Min"].default_value, pup.inputs["From Max"].default_value = 0.92, 1.08
    mx = new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(pup.outputs["Result"], mx.inputs["Factor"])
    mx.inputs[6].default_value = (0.004, 0.003, 0.003, 1)
    L(ramp.outputs[0], mx.inputs[7])
    L(mx.outputs[2], p.inputs["Base Color"])
    L(mx.outputs[2], p.inputs["Emission Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.10, 1.0, 0.02
    p.inputs["Emission Strength"].default_value = 0.0
    return m, slit.outputs[0], p.inputs["Emission Strength"]


class Drop:
    """One of them. Its own frame: it sits at the origin and looks along -Y; about a metre high to the top of its ears.
    pose(M, ...): see there. Everything it is made of is a stiff piece with wool on it, the wool hides the joints."""
    SH, HIP = V3((0.165, -0.010, 0.520)), V3((0.155, -0.030, 0.165))
    A1, A2, L1, L2 = 0.215, 0.215, 0.215, 0.165

    def __init__(self, m, name, parts):
        self.name, self.m = name, m
        q = lambda k: self._ob(k, parts[k])    # noqa: E731
        self.body, self.head, self.chin = q("body"), q("head"), q("chin")
        self.ears, self.lids, self.eyes_ = [q("ear") for _ in range(2)], [q("lid") for _ in range(4)], []
        self.arm, self.leg = [(q("arm1"), q("arm2"), q("paw")) for _ in range(2)], [(q("leg1"), q("leg2"), q("paw")) for _ in range(2)]
        self.claw = [self._ob("claws", parts["claws"]) for _ in range(4)]
        for o in (self.arm[0][2], self.leg[0][2], self.claw[0], self.claw[2]):
            pass
        for s in (-1, 1):
            e = SA.BY_ball(name + "_eye", 0.0400, m["gn_iris"], None, 40, 28)
            self.eyes_.append(e)
        self.spark = [SA.BY_ball(name + "_spk", 0.0065 if i % 2 == 0 else 0.0032, m["gn_spark"], None, 14, 10) for i in range(4)]
        self.nose = self._ob("nose", parts["nose"])
        self.smile = Grin(m, name)
        self.eye = V3((0, 0, 1))
        self.hide()

    def _ob(self, k, me):
        o = bpy.data.objects.new(f"{self.name}_{k}", me)
        bpy.context.scene.collection.objects.link(o)
        return o

    def objs(self):
        return [self.body, self.head, self.chin, self.nose, self.smile.o, self.smile.t] + self.ears + self.lids + self.eyes_ + self.spark + [o for q in self.arm + self.leg for o in q] + self.claw

    def hide(self):
        for o in self.objs():
            o.matrix_world = FAR

    @staticmethod
    def _bend(a, b, l1, l2, pole):
        """Two bones from a to b: the elbow, and where the end really is."""
        a, b = V3(a), V3(b)
        d = b - a
        n = d.length
        if n > (l1 + l2) * 0.995:
            b = a + d * ((l1 + l2) * 0.995 / n)
            d = b - a
            n = d.length
        n = max(n, abs(l1 - l2) + 0.02)
        d = d.normalized()
        x = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
        p = V3(pole)
        p = p - d * p.dot(d)
        p = p.normalized() if p.length > 1e-5 else V3((0, 1, 0))
        return a + d * x + p * math.sqrt(max(0.0, l1 * l1 - x * x)), b

    def pose(self, M, hands=((-0.17, -0.27, 0.27), (0.17, -0.27, 0.27)), feet=((-0.215, -0.36, 0.07), (0.215, -0.36, 0.07)), hdir=((0.35, -0.45, -0.8), (-0.35, -0.45, -0.8)), fdir=((-0.12, -0.42, 0.90), (0.12, -0.42, 0.90)),
             palm=((0.3, 0.9, 0.0), (-0.3, 0.9, 0.0)), sole=((0, -0.9, -0.4), (0, -0.9, -0.4)), hpole=((-1, 0.4, -0.5), (1, 0.4, -0.5)), fpole=((-0.6, -0.4, 0.7), (0.6, -0.4, 0.7)), lean=0.0, turn=0.0, tilt=0.0,
             head=(0.0, 0.0, 0.0), neck=0.0, lids=1.0, low=0.0, gaze=(0.0, 0.0), slit=0.0045, jaw=0.0, grin=0.0, grip=1.0, puff=1.0, ears=0.0, glow=None, s=1.0, look=None, shine=0.0):
        """hands/feet: where they are, in its own frame, own right first (-X); hdir/fdir where the fingers point; palm/sole which way they face.
        lean: the body tips forward (radians), head = (yaw, nod, tilt). lids 1 open, 0 shut, 1.4 round; shine: the sparkle in a cute eye; jaw 0..1; grin 0..1; look: a point in the world for its eyes."""
        M = M @ Matrix.Scale(s, 4)
        T = M @ tr((0, 0, 0.12)) @ rot(turn, 4, "Z") @ rot(tilt, 4, "Y") @ rot(lean, 4, "X") @ tr((0, 0, -0.12))
        self.body.matrix_world = T @ Matrix.Diagonal((puff, puff, 0.5 + 0.5 * puff, 1))
        hd = self.H = T @ tr((0, -0.050 - 0.02 * neck, 0.715 + 0.05 * neck)) @ rot(-lean * 0.8, 4, "X") @ rot(head[0], 4, "Z") @ rot(head[2], 4, "Y") @ rot(head[1], 4, "X") @ Matrix.Scale(1.10, 4)
        self.head.matrix_world = hd
        for i, sd in enumerate((-1, 1)):
            self.ears[i].matrix_world = hd @ tr((sd * EAR.x, EAR.y, EAR.z)) @ rot(sd * (0.72 - 0.35 * ears), 4, "Y") @ rot(-sd * 0.30, 4, "Z") @ rot(0.10 + 0.25 * ears, 4, "X")
            e = V3((sd * EYE.x, EYE.y, EYE.z))
            out = rot(sd * 0.21, 4, "Z") @ rot(-0.04, 4, "X")
            g = (gaze[0], gaze[1])
            if look is not None:
                v = (hd @ tr(e) @ out).inverted() @ V3(look)
                g = (max(-0.55, min(0.55, math.atan2(v.x, -v.y))), max(-0.45, min(0.45, math.atan2(v.z, math.hypot(v.x, v.y)))))
            F = hd @ tr(e) @ out
            self.eyes_[i].matrix_world = F @ rot(g[0], 4, "Z") @ rot(-g[1], 4, "X")
            for j, (x_, z_) in enumerate(((-0.34, 0.40), (0.30, -0.34))):
                n_ = V3((x_, -math.sqrt(1 - x_ * x_ - z_ * z_), z_))
                self.spark[2 * i + j].matrix_world = F @ rot(g[0] * 0.8, 4, "Z") @ rot(-g[1] * 0.8, 4, "X") @ tr(n_ * 0.0392) @ Matrix.Scale(max(0.001, shine), 4) if shine > 0.02 else FAR
            self.lids[i].matrix_world = F @ rot(-0.55 + 1.02 * (1 - lids), 4, "X")
            self.lids[i + 2].matrix_world = F @ rot(0.62 - 0.70 * max(low, 1 - lids), 4, "X") @ Matrix.Diagonal((1, 1, -1, 1))
        J = hd @ tr(JAW) @ rot(0.35 * jaw, 4, "X") @ tr((0, 0, -0.012 * jaw))
        self.chin.matrix_world, self.nose.matrix_world = J, hd
        self.smile.set(hd, grin, jaw)
        P = []
        for kind, (seg, at, dr, pl, pole, l1, l2, joint) in enumerate(((self.arm, hands, hdir, palm, hpole, self.A1, self.A2, self.SH), (self.leg, feet, fdir, sole, fpole, self.L1, self.L2, self.HIP))):
            for i, sd in enumerate((-1, 1)):
                a = T @ V3((sd * joint.x, joint.y, joint.z))
                w = M @ V3(at[i])
                R = M.to_3x3().normalized()
                el, w = self._bend(a, w, l1 * s, l2 * s, R @ V3(pole[i]))
                back = R @ V3((0, 1, 0.2))
                q = seg[i]
                q[0].matrix_world = frame(a, el - a, back) @ Matrix.Diagonal((s, s, (el - a).length / l1, 1))
                q[1].matrix_world = frame(el, w - el, back) @ Matrix.Diagonal((s, s, (w - el).length / l2, 1))
                pw = frame(w, R @ V3(dr[i]), -(R @ V3(pl[i]))) @ Matrix.Diagonal((s * (1 if sd < 0 else -1) * (1.0 if kind == 0 else 1.10), s * (1.0 if kind == 0 else 1.10), s * (1.0 if kind == 0 else 1.05), 1))
                q[2].matrix_world = self.claw[2 * kind + i].matrix_world = pw
                P.append(w)
        self.ends = P
        self.m["gn_slit"].default_value = slit
        if glow is not None:
            self.m["gn_eyek"].default_value = glow
        self.eye = hd @ V3((0, -0.19, 0.02))
        return T


class Grin:
    """The smile: a black line under the nose that grows until it nearly reaches the ears, and what is in it. set(head matrix, 0..1)."""
    N, T, R, Q = 72, 17, 7, 5                                    # points along the lips, teeth in a row, points round a tooth, rings of a tooth

    def __init__(self, m, name):
        n, t = self.N, self.T
        f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(4) for i in range(n)]
        self.o = E.solid(name + "_grin", np.zeros((5 * (n + 1), 3)), f, m["gn_maw"])
        k, q = self.R, self.Q
        f = [(o_ + j * k + i, o_ + j * k + (i + 1) % k, o_ + (j + 1) * k + (i + 1) % k, o_ + (j + 1) * k + i) for o_ in range(0, 2 * t * k * q, k * q) for j in range(q - 1) for i in range(k)]
        self.t = E.solid(name + "_grint", np.zeros((2 * t * k * q, 3)), f, m["gn_tooth"])
        for o in (self.o, self.t):
            o.visible_shadow = False
        # how far the face reaches in every direction, without the dips between cheeks and mouth
        A_ = self.A = np.linspace(-1.75, 1.75, 141)
        Z_ = self.Z = np.linspace(-0.17, 0.09, 40)
        raw = np.array([[self.reach(a, z) for a in A_] for z in Z_])
        w = np.exp(-(np.arange(-14, 15) / 7.0) ** 2)
        big = np.max([np.roll(raw, i, 1) - 0.0009 * i * i for i in range(-9, 10)], 0)
        self.G = np.array([np.convolve(np.pad(q_, 14, "edge"), w / w.sum(), "valid") for q_ in big])

    @staticmethod
    def reach(a, z):
        best, d = 0.02, V3((S(a), -C(a), 0))
        for c, r in HEAD:
            q = V3((d.x / r[0], d.y / r[1], 0))
            p = V3((-c[0] / r[0], -c[1] / r[1], (z - c[2]) / r[2]))
            aa, bb, cc = q.dot(q), 2 * q.dot(p), p.dot(p) - 1
            D_ = bb * bb - 4 * aa * cc
            if D_ > 0:
                best = max(best, (-bb + math.sqrt(D_)) / (2 * aa))
        return best

    def on(self, a, z, off):
        """Points in front of the face, for arrays of angles and heights."""
        i, j = (a + 1.75) / 3.5 * 140, (np.clip(z, -0.17, 0.09) + 0.17) / 0.26 * 39
        i0, j0 = np.clip(i.astype(int), 0, 139), np.clip(j.astype(int), 0, 38)
        u, v = i - i0, j - j0
        G = self.G
        r = (G[j0, i0] * (1 - u) + G[j0, i0 + 1] * u) * (1 - v) + (G[j0 + 1, i0] * (1 - u) + G[j0 + 1, i0 + 1] * u) * v + off + 0.022 * sm((np.abs(a) - 0.35) / 0.5)
        return np.stack([np.sin(a) * r, -np.cos(a) * r, z], -1)

    def set(self, hd, k, o=0.0):
        """k: the smile; o: a mouth that is only open, to speak or to growl."""
        if k <= 0.002 and o <= 0.02:
            self.o.matrix_world = self.t.matrix_world = FAR
            return
        w, n, t = 0.34 + 1.06 * k ** 0.8, self.N, self.T
        line = lambda x: -0.116 + 0.158 * (np.abs(x) * w / 1.40) ** 1.9    # noqa: E731
        half = lambda x: 0.0012 + 0.0345 * k ** 1.3 * np.maximum(0.0, 1 - x * x) ** 0.55    # noqa: E731
        if k <= 0.002:
            w = 0.40 + 0.06 * o
            line = lambda x: -0.118 - 0.016 * o + 0.012 * x * x    # noqa: E731
            half = lambda x: 0.0012 + 0.0300 * o * np.maximum(0.0, 1 - x * x) ** 0.55    # noqa: E731
        x = np.linspace(-1, 1, n + 1)
        rows = [self.on(x * w, line(x) + s * (half(x) + 0.0030), 0.0135 + b_) for s, b_ in ((1, 0.0), (0.72, 0.0022), (0.0, 0.0028), (-0.72, 0.0022), (-1, 0.0))]
        self.o.data.vertices.foreach_set("co", np.concatenate(rows).astype(np.float32).ravel())
        self.o.data.update()
        P = []
        th = 2 * PI * np.arange(self.R) / self.R
        for s in (1, -1):
            c = np.linspace(-0.93, 0.93, t) if s > 0 else np.linspace(-0.93 + 0.93 / (t - 1), 0.93 - 0.93 / (t - 1), t)
            wide = 0.5 * 1.86 / (t - 1) * w * 0.155 * 0.92        # half a tooth, in metres
            ln = np.where(np.arange(t) % 4 == 1, 1.62, 1.22) * (1.0 if s > 0 else 0.90)
            if k <= 0.002:                                      # two fangs and some small ones
                ln = np.where(np.abs(np.abs(c) - 0.55) < 0.07, 1.05, 0.42) * (1.0 if s > 0 else 0.75)
            h = half(c)
            for q in np.linspace(0, 1, self.Q):
                rr = wide * (1 - q ** 1.7) * np.minimum(1.0, h / 0.014) + 0.0003
                z = (line(c) + s * h)[:, None] - s * (h * ln * q)[:, None]
                a = (c * w)[:, None] + np.cos(th)[None] * rr[:, None] / 0.155
                P.append(self.on(a, z + 0 * a, 0.0200 + 0.0042 * S(PI * q)) + np.stack([0 * a, -np.sin(th)[None] * rr[:, None] * 0.55, 0 * a], -1))
        # rings of one tooth lie together
        P = np.array(P).reshape(2, self.Q, t, self.R, 3).transpose(0, 2, 1, 3, 4)
        self.t.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        self.t.data.update()
        self.o.matrix_world = self.t.matrix_world = hd


def bearparts(m):
    out = bearmesh(m)
    out["claws"] = _claws(m["gn_claw"])
    # the nose: black leather, a long egg that stands upright, two nostrils
    nu, nv = 64, 40
    v = []
    for j in range(nv):
        for i in range(nu):
            a, b = 2 * PI * i / nu, 0.02 + (PI - 0.04) * j / (nv - 1)
            d = V3((S(b) * C(a), S(b) * S(a), C(b)))
            wd = 0.0385 + 0.0085 * float(sm(np.array((-d.z + 0.3) / 1.0)))
            p = V3((d.x * wd, d.y * 0.034, d.z * 0.064))
            for s in (-1, 1):
                p.y += 0.016 * math.exp(-(((d.x * wd - s * 0.0205) / 0.0085) ** 2 + ((d.z * 0.064 + 0.034) / 0.0100) ** 2)) * (d.y < 0)
            v.append(p + V3((0, -0.188, -0.022)))
    f = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv - 1) for i in range(nu)]
    out["nose"] = _many("dp_nose", [(v, f)], m["gn_nose"])
    return out


# ---------------------------------------------------------------- a fork
FORK = 0.235                                                     # how long it is


def forkmesh(m):
    """Four prongs up, the end of the handle at the origin, its face to -Y. A little bigger than life."""
    cy = lambda z: 0.0025 * S(z * 22) - 0.013 * max(0.0, (z - 0.150) / 0.085) ** 1.6 + 0.010 * max(0.0, 1 - abs(z - 0.150) / 0.045) ** 2    # noqa: E731

    def loft(rows, n=16, pw=0.62):
        v, f = [], []
        for x, z, w, t in rows:
            for j in range(n):
                a = 2 * PI * j / n
                v.append((x + w / 2 * math.copysign(abs(C(a)) ** pw, C(a)), cy(z) + t / 2 * math.copysign(abs(S(a)) ** pw, S(a)), z))
        k = len(rows)
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
        return v, f + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
    zs = np.linspace(0, 1, 26)
    prof = lambda z: float(np.interp(z, (0, 0.004, 0.014, 0.030, 0.060, 0.100, 0.124, 0.138, 0.148, 0.158, 0.168, 0.177), (0.006, 0.0140, 0.0192, 0.0205, 0.0150, 0.0100, 0.0085, 0.0100, 0.0175, 0.0268, 0.0305, 0.0300)))    # noqa: E731
    out = [loft([(0, 0.177 * u, prof(0.177 * u), 0.0044 - 0.0012 * max(0, u - 0.7) / 0.3) for u in zs])]
    for i in range(4):
        x = (i - 1.5) * 0.0085
        out.append(loft([(x, 0.172 + 0.063 * u, 0.0050 * (1 - 0.35 * u) * (1.0 if u < 0.86 else max(0.10, (1 - u) / 0.14)), 0.0031 * (1.0 if u < 0.86 else max(0.16, (1 - u) / 0.14))) for u in np.linspace(0, 1, 12)], 10))
    return _many("gn_fork", out, m["gn_steel"])


class Forks:
    """n of them. put(i, matrix) or put(i) for none."""

    def __init__(self, m, name, n):
        self.me = bpy.data.meshes.get("gn_fork") or forkmesh(m)
        self.o = []
        for i in range(n):
            o = bpy.data.objects.new(f"{name}_fk{i}", self.me)
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = FAR
            self.o.append(o)

    def put(self, i, M=None):
        self.o[i].matrix_world = FAR if M is None else M

    def hide(self):
        for o in self.o:
            o.matrix_world = FAR


# ---------------------------------------------------------------- hats, each with a band that holds a fork
def _ringrows(prof, n=84, sy=1.12, wob=None):
    return [[(C(a) * (r + (wob(a, i) if wob else 0)), S(a) * (r + (wob(a, i) if wob else 0)) * sy, z) for a in [2 * PI * j / n for j in range(n)]] for i, (r, z) in enumerate(prof)]


def band(par, m, key, r=0.0975, z0=0.006, z1=0.026, sy=1.12, nm="gn_band"):
    D.loft(nm, _ringrows([(r - 0.0014, z0 - 0.001), (r + 0.0006, z0), (r + 0.0006, z1), (r - 0.0014, z1 + 0.001)], 84, sy), m[key], par, cap=False)


def bucket(par, m, key, k=1.0, nm="gn_bucket"):
    """A cloth hat with a brim that hangs down all round."""
    P = MU.MI.round6([(0.0001, 0.104), (0.050, 0.104), (0.078, 0.100), (0.0855, 0.088), (0.0895, 0.040), (0.0925, 0.004), (0.0980, -0.002), (0.1180, -0.018), (0.1370, -0.036), (0.1385, -0.039), (0.1360, -0.038), (0.1160, -0.022), (0.0960, -0.006), (0.0905, 0.002)], 4)
    wob = lambda a, i: 0.0022 * S(5 * a + 1) * (P[i][0] > 0.10)    # noqa: E731
    D.loft(nm, [[(x * k, y * k, z * k) for x, y, z in r] for r in _ringrows(P, 90, 1.12, wob)], m[key], par, cap=False)
    for r, z in ((0.1075, -0.0085), (0.1165, -0.0155), (0.1255, -0.0235)):    # rows of stitches
        D.loft(nm + "s", _ringrows([((r + d) * k, (z + d * 0.4) * k) for d in (-0.0006, 0.0, 0.0006)], 84), m["gn_thread"], par, cap=False)


def sunhat(par, m, key, k=1.0, nm="gn_sunh"):
    P = MU.MI.round6([(0.0001, 0.100), (0.040, 0.100), (0.072, 0.092), (0.0870, 0.062), (0.0915, 0.010), (0.0960, 0.001), (0.1400, 0.000), (0.1900, -0.012), (0.1915, -0.0145), (0.1400, -0.0035), (0.0955, -0.0035), (0.0905, 0.004)], 4)
    wob = lambda a, i: 0.003 * S(4 * a) * (P[i][0] > 0.13)    # noqa: E731
    D.loft(nm, [[(x * k, y * k, z * k + 0.016 * C(2 * a_) * max(0.0, math.hypot(x, y) - 0.10) / 0.09) for (x, y, z), a_ in zip(r, [2 * PI * j / 90 for j in range(90)])] for r in _ringrows(P, 90, 1.12, wob)], m[key], par, cap=False)


def felt(par, m, key, nm="gn_felt"):
    """The guide's hat: a pinched crown, a wide brim that turns up at the sides."""
    P = MU.MI.round6([(0.0001, 0.098), (0.030, 0.099), (0.060, 0.104), (0.0755, 0.094), (0.0830, 0.060), (0.0885, 0.016), (0.0905, 0.004), (0.1000, 0.000), (0.1350, 0.000), (0.1800, 0.004), (0.1815, 0.002), (0.1350, -0.0045), (0.0985, -0.0045), (0.0895, 0.000)], 4)
    rows = []
    for r in _ringrows(P, 96):
        q = []
        for x, y, z in r:
            h = math.hypot(x, y / 1.12)
            if h < 0.088 and z > 0.03:                          # the pinch along the top and one on each side
                k = float(sm(np.array((z - 0.045) / 0.05)))
                z -= 0.020 * k * math.exp(-(x / 0.020) ** 2) * (1 if h < 0.07 else 0.6)
                e = math.exp(-((y + 0.062) / 0.022) ** 2 - ((z - 0.074) / 0.020) ** 2)
                x -= math.copysign(0.013 * e, x)
            if h > 0.10:
                z += 0.030 * (abs(x) / 0.18) ** 2.4 - 0.010 * (max(0, -y) / 0.20) ** 2
            q.append((x, y, z))
        rows.append(q)
    D.loft(nm, rows, m[key], par, cap=False)


def beanie(par, m, key, nm="gn_bean"):
    P = [(0.0965 * C(a) ** 0.70, 0.010 + 0.112 * S(a)) for a in np.linspace(0.0, PI / 2 - 0.02, 18)]
    D.loft(nm, _ringrows(P, 90, 1.13), m[key], par, cap=False)
    D.loft(nm + "r", _ringrows([(0.094, -0.012), (0.1015, -0.013), (0.1050, 0.004), (0.1035, 0.026), (0.0970, 0.030)], 90, 1.13), m[key], par, cap=False)


def ballcap(par, m, key, keyb, k=1.0, nm="gn_cap", sy=1.12):
    """A cap with a peak; the opening is a circle of radius 0.0945, 1.12 times as long."""
    P = [(0.0945 * C(a) ** 0.66, 0.004 + 0.104 * S(a)) for a in np.linspace(0.0, PI / 2 - 0.02, 20)]
    D.loft(nm, [[(x * k, y * k, z * k) for x, y, z in r] for r in _ringrows(P, 90, sy)], m[key], par, cap=False)
    rows = []
    for q in np.linspace(0, 1, 12):                             # the peak
        r = []
        for u in np.linspace(-1, 1, 41):
            a = u * 1.12
            x, y = 0.0935 * S(a), -0.0935 * C(a) * sy
            out = 0.078 * max(0.0, 1 - abs(u) ** 2.6) ** 0.62
            r.append((x * (1 + 0.06 * q) * k, (y - out * q) * k, (0.012 - 0.020 * q ** 1.4 - 0.022 * (abs(x) / 0.09) ** 2 * (0.35 + 0.65 * q)) * k))
        rows.append(r)
    D.loft(nm + "p", rows, m[key], par, cap=False, closed=False).modifiers.new("t", "SOLIDIFY").thickness = 0.0036
    for i in range(6):                                          # seams
        a = i * PI / 3 + PI / 6
        D.tube(nm + "s", [V3((C(a) * r * k, S(a) * r * sy * k, z * k)) for r, z in P[::2]], 0.0012, m[keyb], par)
    lathe(nm + "b", [(0.0001, 0.1105 * k), (0.006, 0.1100 * k), (0.0085, 0.1070 * k), (0.007, 0.1040 * k)], m[key], par, (0, 0, 0), 20)


def tucked(a, r=0.0945, z=0.004, sy=1.12, lean=0.05, k=1.0):
    """Where a fork stands that has been pushed behind the band: a = 0 is the front, + to the wearer's left (+X)."""
    return tr((S(a) * r, -C(a) * r * sy, z)) @ rot(a, 4, "Z") @ rot(lean, 4, "X") @ Matrix.Scale(k, 4)


# ---------------------------------------------------------------- the forest
def px(y):
    """The middle of the path."""
    return 0.55 * np.sin(np.asarray(y, float) * 0.11) * np.clip((np.abs(np.asarray(y, float)) - 4) / 8, 0, 1)


def gz(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    off = np.abs(x - px(y))
    side = sm((off - 0.85) / 1.6)
    n = 0.10 * np.sin(0.9 * x + 0.6 * y) + 0.08 * np.sin(1.7 * x - 1.1 * y + 1.3) + 0.05 * np.sin(3.1 * x + 2.3 * y)
    return side * (0.10 + n + 0.020 * np.clip(off - 2, 0, 20)) + 0.008 * np.sin(5 * x + 1) * np.sin(4.2 * y)


def soilmat(name="gn_soil"):
    m, nt, p, tc, link, nn = BA._mat(name)
    at = nn("ShaderNodeAttribute")
    at.attribute_name = "pth"
    no, n2 = nn("ShaderNodeTexNoise"), nn("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 2.2, 8, 34, 6
    for q in (no, n2):
        link(tc.outputs["Object"], q.inputs["Vector"])
    r1, r2, mx = nn("ShaderNodeValToRGB"), nn("ShaderNodeValToRGB"), nn("ShaderNodeMix")
    mx.data_type = "RGBA"
    for r, a, b in ((r1, (0.072, 0.052, 0.036), (0.145, 0.098, 0.062)), (r2, (0.190, 0.128, 0.078), (0.290, 0.205, 0.130))):
        e = r.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = 0.34, (*a, 1), 0.68, (*b, 1)
        link(no.outputs["Fac"], r.inputs["Fac"])
    link(at.outputs["Fac"], mx.inputs["Factor"]), link(r1.outputs[0], mx.inputs["A"]), link(r2.outputs[0], mx.inputs["B"]), link(mx.outputs["Result"], p.inputs["Base Color"])
    bu = nn("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.7, 0.012
    link(n2.outputs["Fac"], bu.inputs["Height"]), link(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.95, 0.15
    return m


def barkmat(name="gn_bark"):
    """Skin of a gum tree: smooth and pale, streaked where the old bark has come off, and rough and dark near the ground (attribute "rgh")."""
    m, nt, p, tc, link, nn = BA._mat(name)
    mp, no, n2, n3 = nn("ShaderNodeMapping"), nn("ShaderNodeTexNoise"), nn("ShaderNodeTexNoise"), nn("ShaderNodeTexNoise")
    mp.inputs["Scale"].default_value = (9, 9, 0.75)
    link(tc.outputs["Object"], mp.inputs["Vector"])
    for q, v, s_, d in ((no, mp.outputs[0], 0.62, 5), (n2, mp.outputs[0], 5.0, 7), (n3, tc.outputs["Object"], 1.7, 3)):
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = s_, d
        link(v, q.inputs["Vector"])
    r = nn("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.30, (0.180, 0.178, 0.168, 1), 0.74, (0.560, 0.530, 0.455, 1)
    e.new(0.43).color, e.new(0.50).color, e.new(0.57).color = (0.300, 0.290, 0.260, 1), (0.430, 0.395, 0.325, 1), (0.400, 0.270, 0.190, 1)
    link(no.outputs["Fac"], r.inputs["Fac"])
    r2 = nn("ShaderNodeValToRGB")
    e = r2.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.36, (0.030, 0.022, 0.017, 1), 0.66, (0.135, 0.092, 0.064, 1)
    link(n2.outputs["Fac"], r2.inputs["Fac"])
    at, ad, mr = nn("ShaderNodeAttribute"), nn("ShaderNodeMath"), nn("ShaderNodeMapRange")
    at.attribute_name = "rgh"
    link(at.outputs["Fac"], ad.inputs[0]), link(n3.outputs["Fac"], ad.inputs[1])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.94, 1.04
    link(ad.outputs[0], mr.inputs["Value"])
    mx = nn("ShaderNodeMix")
    mx.data_type = "RGBA"
    link(mr.outputs[0], mx.inputs["Factor"]), link(r.outputs[0], mx.inputs["A"]), link(r2.outputs[0], mx.inputs["B"]), link(mx.outputs["Result"], p.inputs["Base Color"])
    st, bu = nn("ShaderNodeMath"), nn("ShaderNodeBump")
    st.operation = "MULTIPLY_ADD"
    link(mr.outputs[0], st.inputs[0])
    st.inputs[1].default_value, st.inputs[2].default_value = 0.85, 0.12
    bu.inputs["Distance"].default_value = 0.022
    link(st.outputs[0], bu.inputs["Strength"]), link(n2.outputs["Fac"], bu.inputs["Height"]), link(bu.outputs[0], p.inputs["Normal"])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.72, 0.25
    return m


def tonemat(name, rough=0.6, spec=0.3, through=0.0):
    m = furmat(name, 0.0)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = rough, spec
    if through:
        W._translucent(m, through)
    return m


def tonemesh(name, V_, F, C_, m):
    """V_ (n, 3), F (k, 4), C_ (n, 3) colours of the points."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V_)), me.loops.add(4 * len(F)), me.polygons.add(len(F))
    me.vertices.foreach_set("co", np.asarray(V_, np.float32).ravel())
    me.loops.foreach_set("vertex_index", np.asarray(F, np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(F), 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True)
    a = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([C_, np.ones((len(C_), 1))], 1).astype(np.float32).ravel())
    me.materials.append(m)
    return me


def sickles(P, A_, N, L, wd, col, rng, bend=0.22):
    """Gum leaves: long, narrow, bent like a sickle. P: the stalks, A_: which way they go, N: which way they face (n, 3), L lengths, col (n, 3). Returns points, faces, colours."""
    n = len(P)
    A_ = A_ / np.linalg.norm(A_, axis=1)[:, None]
    B_ = np.cross(N, A_)
    B_ /= np.linalg.norm(B_, axis=1)[:, None] + 1e-9
    N = np.cross(A_, B_)
    u = np.array([0.0, 0.16, 0.40, 0.68, 1.0])
    w = np.array([0.10, 0.80, 1.00, 0.68, 0.04]) * wd
    b = rng.uniform(-1, 1, n) * bend
    cur = rng.normal(0, 0.10, n)
    mid = P[:, None] + A_[:, None] * (L[:, None] * u)[..., None] + B_[:, None] * (L[:, None] * b[:, None] * 4 * u * (1 - u))[..., None] + N[:, None] * (L[:, None] * cur[:, None] * u ** 2)[..., None]
    e = B_[:, None] * (L[:, None] * w)[..., None]
    lift = N[:, None] * (L[:, None] * w * 0.35)[..., None]
    V_ = np.stack([mid - e + lift, mid, mid + e + lift], 2).reshape(-1, 3)    # n x 5 x 3
    one = np.array([(3 * j + i, 3 * j + i + 1, 3 * j + i + 4, 3 * j + i + 3) for j in range(4) for i in range(2)])
    F = (one[None] + 15 * np.arange(n)[:, None, None]).reshape(-1, 4)
    return V_, F, np.repeat(col, 15, 0) * np.tile(np.repeat((0.80, 1.0, 1.0, 0.95, 0.80), 3), n)[:, None]


FALLEN = np.array(((0.250, 0.130, 0.070), (0.330, 0.200, 0.120), (0.210, 0.150, 0.105), (0.360, 0.260, 0.180), (0.170, 0.090, 0.055), (0.300, 0.115, 0.070)))
GREENS = np.array(((0.115, 0.155, 0.105), (0.150, 0.185, 0.120), (0.095, 0.135, 0.105), (0.170, 0.190, 0.130), (0.200, 0.175, 0.110)))


def litter(name, m, n, box, seed=1, zf=gz, dens=None):
    """Fallen leaves on the ground inside box = (x0, x1, y0, y1)."""
    r = np.random.default_rng(seed)
    x, y = r.uniform(box[0], box[1], n), r.uniform(box[2], box[3], n)
    if dens is not None:
        k = r.random(n) < dens(x, y)
        x, y = x[k], y[k]
        n = len(x)
    a = r.uniform(0, 2 * PI, n)
    P = np.stack([x, y, zf(x, y) + 0.006 + 0.016 * r.random(n)], 1)
    A_ = np.stack([np.cos(a), np.sin(a), r.normal(0, 0.16, n)], 1)
    N = np.stack([r.normal(0, 0.28, n), r.normal(0, 0.28, n), np.ones(n)], 1)
    L = r.uniform(0.075, 0.150, n)
    col = FALLEN[r.integers(0, len(FALLEN), n)] * r.uniform(0.55, 1.05, (n, 1))
    o = bpy.data.objects.new(name, tonemesh(name, *sickles(P, A_, N, L, 0.085, col, r), m["gn_dry"]))
    bpy.context.scene.collection.objects.link(o)
    return o


def spray(r, at, d, n, reach, dark=1.0, big=1.0):
    """Leaves hanging from a twig that goes from `at` along d. Returns what sickles returns."""
    at, d = np.array(at), np.array(d) / np.linalg.norm(d)
    u = r.random(n)
    P = at + d * (u * reach)[:, None] + r.normal(0, 0.075 * reach / 0.5, (n, 3))
    A_ = np.array((0, 0, -1.0)) + d * 0.35 + r.normal(0, 0.42, (n, 3))
    N = r.normal(size=(n, 3)) + np.array((0, 0, 0.2))
    return sickles(P, A_, N, r.uniform(0.10, 0.19, n) * big, 0.095, GREENS[r.integers(0, len(GREENS), n)] * r.uniform(0.6, 1.1, (n, 1)) * dark, r, 0.18)


def glue(parts):
    V_, F, C_, b = [], [], [], 0
    for v, f, c in parts:
        V_.append(v), F.append(f + b), C_.append(c)
        b += len(v)
    return np.concatenate(V_), np.concatenate(F), np.concatenate(C_)


def trunkrows(seed, h, r, n=40, k=30, flare=0.55, bow=0.18, taper=0.55):
    """(rings, points, 3): a trunk that leans a little this way and that."""
    g = np.random.default_rng(seed)
    p1, p2, a0 = g.uniform(0, 6.3, 3), g.uniform(0, 6.3, 3), g.uniform(0, 6.3)
    z = np.concatenate([np.linspace(-0.25, 0.9, 12), np.linspace(1.0, h, n - 12)])
    a = np.linspace(0, 2 * PI, k, endpoint=False)
    cx = bow * np.sin(z * 0.55 + p1[0]) + 0.05 * np.sin(z * 1.5 + p1[1])
    cy = bow * np.sin(z * 0.48 + p2[0]) + 0.05 * np.sin(z * 1.3 + p2[1])
    cx, cy = cx - np.interp(0, z, cx), cy - np.interp(0, z, cy)
    R = r * (1 - (1 - taper) * np.clip(z / h, 0, 1)) * (1 + flare * np.exp(-np.clip(z + 0.1, 0, 9) / 0.30))
    lob = 1 + 0.05 * np.sin(2 * a[None] + 0.5 * z[:, None] + a0) + 0.035 * np.sin(3 * a[None] - 0.9 * z[:, None]) + 0.10 * np.sin(5 * a[None] + a0) * np.exp(-np.clip(z[:, None], 0, 9) / 0.35)
    return np.stack([cx[:, None] + np.cos(a)[None] * R[:, None] * lob, cy[:, None] + np.sin(a)[None] * R[:, None] * lob, z[:, None] + 0 * a[None]], -1), np.stack([cx, cy, z], 1), R


def treemesh(m, seed, h=8.5, r=0.21, crown=True, rough=1.3, strips=16):
    """A whole gum tree as one mesh: trunk, limbs, hanging leaves, and the old bark that hangs down in ribbons."""
    g, rr = np.random.default_rng(seed), random.Random(seed)
    rows, mid, R = trunkrows(seed, h * 0.72, r)
    nr, nk = rows.shape[:2]
    V_, F, G = [rows.reshape(-1, 3)], [], [np.repeat(1 - np.clip(mid[:, 2] / rough, 0, 2) * 0.5, nk)]
    i, j = np.meshgrid(np.arange(nr - 1), np.arange(nk), indexing="ij")
    F.append(np.stack([i * nk + j, i * nk + (j + 1) % nk, (i + 1) * nk + (j + 1) % nk, (i + 1) * nk + j], -1).reshape(-1, 4))
    b = nr * nk
    leaves = []

    def limb(p, d, L, q, lvl):
        nonlocal b
        pts, d = [np.array(p)], np.array(d) / np.linalg.norm(d)
        for _ in range(7):
            d = d + g.normal(0, 0.11, 3) + np.array((0, 0, 0.045))
            d /= np.linalg.norm(d)
            pts.append(pts[-1] + d * L / 7)
        sd = 10 if lvl == 0 else 7
        ring = []
        for s_, pt in enumerate(pts):
            t = pts[min(7, s_ + 1)] - pts[max(0, s_ - 1)]
            t /= np.linalg.norm(t)
            x = np.cross(t, (0.31, 0.95, 0.1))
            x /= np.linalg.norm(x)
            y = np.cross(t, x)
            a = np.linspace(0, 2 * PI, sd, endpoint=False)
            ring.append(pt + (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y) * q * (1 - 0.55 * s_ / 7))
        V_.append(np.concatenate(ring)), G.append(np.zeros(8 * sd))
        ii, jj = np.meshgrid(np.arange(7), np.arange(sd), indexing="ij")
        F.append(b + np.stack([ii * sd + jj, ii * sd + (jj + 1) % sd, (ii + 1) * sd + (jj + 1) % sd, (ii + 1) * sd + jj], -1).reshape(-1, 4))
        b += 8 * sd
        if lvl >= 2:
            leaves.append(spray(g, pts[2], pts[7] - pts[2], 120, 0.95 * L, 1.0, 1.35))
            return
        for s_ in range(3):
            a = g.uniform(0, 6.3)
            limb(pts[7 - 2 * s_], d + np.array((C(a), S(a), 0.1)) * g.uniform(0.6, 1.0), L * g.uniform(0.55, 0.78), q * 0.52, lvl + 1)
    if crown:
        for s_ in range(3):
            a = s_ * 2.1 + g.uniform(0, 1)
            limb(mid[-1 - 3 * (s_ == 2)], (C(a) * 0.75, S(a) * 0.75, 1), h * 0.24, R[-1] * 0.80, 0)
    me = bpy.data.meshes.new("gn_tree")
    V_, F, G = np.concatenate(V_), np.concatenate(F), np.concatenate(G)
    me.vertices.add(len(V_)), me.loops.add(4 * len(F)), me.polygons.add(len(F))
    me.vertices.foreach_set("co", V_.astype(np.float32).ravel()), me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(F), 4, dtype=np.int32)), me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True)
    a = me.attributes.new("rgh", "FLOAT", "POINT")
    a.data.foreach_set("value", G.astype(np.float32))
    me.materials.append(m["gn_bark"])
    # ribbons of old bark: they come loose at the top and hang
    T = []
    for _ in range(strips):
        z0 = g.uniform(1.9, h * 0.66)
        c = np.array([np.interp(z0, mid[:, 2], mid[:, q]) for q in (0, 1)])
        q = float(np.interp(z0, mid[:, 2], R))
        a, L, w, n = g.uniform(0, 6.3), g.uniform(0.5, 1.6), g.uniform(0.010, 0.034), 20
        u = np.linspace(0, 1, n)
        cu, ph = g.uniform(0.012, 0.045), g.uniform(0, 6.3)
        out = q + 0.004 + (0.05 + 0.22 * g.random()) * u ** 1.6 + cu * u * np.sin(7 * u + ph)
        tw = g.choice((-1.0, 1.0)) * g.uniform(1.5, 5.5) * u ** 1.4
        aa = a + 0.16 * u * np.sin(6 * u + a)
        P = np.stack([c[0] + np.cos(aa) * out, c[1] + np.sin(aa) * out, z0 - L * u], 1)
        s_ = np.stack([-np.sin(a) * np.cos(tw), np.cos(a) * np.cos(tw), np.sin(tw) * 0.25], 1) + np.stack([np.cos(a) * np.sin(tw), np.sin(a) * np.sin(tw), 0 * u], 1)
        w = w * (1 - 0.85 * u ** 1.6)[:, None]
        v = np.stack([P - s_ * w, P + s_ * w * 0.2 + np.stack([np.cos(aa), np.sin(aa), 0 * u], 1) * w * 0.5, P + s_ * w], 1).reshape(-1, 3)
        f = np.array([(3 * j + i, 3 * j + i + 1, 3 * j + i + 4, 3 * j + i + 3) for j in range(n - 1) for i in range(2)])
        T.append((v, f, np.tile(np.array((0.235, 0.150, 0.100)) * g.uniform(0.6, 1.3), (len(v), 1))))
    return me, (tonemesh("gn_strips", *glue(T), m["gn_dry"]) if T else None), (tonemesh("gn_leaves", *glue(leaves), m["gn_leaf"]) if leaves else None)


class Trees:
    """Gum trees standing at spots (x, y, z, size, turn, kind)."""

    def __init__(self, m, name, spots, kinds=5, crowns=True, seed=11):
        self.o = []
        lib = [treemesh(m, seed + i, 8.0 + 0.8 * (i % 3), 0.16 + 0.035 * (i % 4), crowns, 0.8 + 0.5 * (i % 3)) for i in range(kinds)]
        for i, (x, y, z, s_, a, k) in enumerate(spots):
            for me in lib[k % kinds]:
                if me is None:
                    continue
                o = bpy.data.objects.new(f"{name}{i}", me)
                bpy.context.scene.collection.objects.link(o)
                o.matrix_world = tr((x, y, z)) @ rot(a, 4, "Z") @ Matrix.Scale(s_, 4)
                self.o.append(o)
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.o, on)
            self.v = on


CLIMB = (-1.05, 5.75)                                            # the tree the second one comes down
BOUGH = (2.35, 0.40)                                             # the tree whose branch hangs over the path


class Forest:
    """The path and everything beside it. set(on)."""

    def __init__(self, m):
        r = random.Random(4)
        n = np.random.default_rng(4)
        X, Y = np.meshgrid(np.concatenate([np.linspace(-26, -5, 36), np.linspace(-4.8, 4.8, 150), np.linspace(5, 26, 36)]), np.concatenate([np.linspace(-22, -7, 40), np.linspace(-6.9, 13, 260), np.linspace(13.2, 40, 60)]))
        off = np.abs(X - px(Y))
        self.o = [SA.gridfast("gn_ground", X, Y, gz(X, Y), m["gn_soil"], dict(pth=1 - sm((off - 0.45) / 0.75)))]
        den = lambda x, y: np.clip(0.20 + 0.85 * sm((np.abs(x - px(y)) - 0.35) / 0.8), 0, 1) * np.clip(1.25 - np.hypot(x, y - 3) / 14, 0.16, 1)    # noqa: E731
        self.o.append(litter("gn_lit", m, 46000, (-7, 7, -9, 15), 2, gz, den))
        spots = [(*CLIMB, 0.0, 1.12, 0.6, 1), (*BOUGH, 0.0, 1.10, 2.2, 2)]
        near = [(-1.95, -1.9), (-2.35, 1.25), (3.0, 3.3), (2.6, -2.6), (-2.7, 3.7), (1.75, 7.2), (-2.05, -5.0), (2.2, -5.8), (-2.2, 8.6), (3.3, 5.3), (-3.6, 6.6)]
        spots += [(x, y, 0, r.uniform(0.85, 1.2), r.uniform(0, 6.3), r.randrange(5)) for x, y in near]
        for _ in range(6000):
            x, y = r.uniform(-17, 17), r.uniform(-15, 30)
            if abs(x - float(px(y))) < 2.3 or (abs(x) < 3.2 and -6.5 < y < 9):
                continue
            if all((x - q[0]) ** 2 + (y - q[1]) ** 2 > 1.9 ** 2 for q in spots):
                spots.append((x, y, 0, r.uniform(0.75, 1.35), r.uniform(0, 6.3), r.randrange(5)))
            if len(spots) > 125:
                break
        self.spots = spots = [(x, y, float(gz(x, y)) - 0.05, *q) for x, y, _, *q in spots]
        self.trees = Trees(m, "gn_tree", spots)
        fe = [D.fern(random.Random(i), m["gn_fern"]) for i in range(3)]
        gr = [D.tuft(random.Random(i), m["gn_grass"], 90, 0.42, 0.75) for i in range(3)]
        for me, k, lo, big in [(q, 26, 1.35, 1.25) for q in fe] + [(q, 95, 1.15, 1.0) for q in gr]:
            P = []
            while len(P) < k:
                x, y = r.uniform(-7, 7), r.uniform(-9, 16)
                if abs(x - float(px(y))) > lo and not (abs(x) < 1.9 and -0.5 < y < 1.5) and all((x - q[0]) ** 2 + (y - q[1]) ** 2 > 0.10 for q in spots):
                    P.append((x, y, float(gz(x, y)) - 0.02, big * r.uniform(0.6, 1.25), r.uniform(0, 6.3)))
            o = W.scatter("gn_under", me, P)
            self.o += [o] + list(o.children)
        rk = D.rock_mesh(random.Random(5), m["gn_rock"], 0.6)
        self.o += [D.put(rk, x, y, float(gz(x, y)) - 0.05, q, a) for x, y, q, a in ((-1.45, 0.75, 0.17, 0.3), (1.35, 2.35, 0.13, 1.9), (-1.6, 4.4, 0.22, 2.5), (1.7, -1.3, 0.20, 0.9), (1.30, 6.3, 0.15, 4.0))]
        self.v = True

    def set(self, on=False):
        self.trees.set(on)
        if on != self.v:
            show(self.o, on)
            self.v = on


# ---------------------------------------------------------------- the branch over the path
class Bough:
    """A long branch from the tree at BOUGH, over the path. set(on, k, shake): k 0 as it grew, 1 bent down by something heavy."""
    A_, B_ = V3((2.32, 0.40, 3.62)), V3((-1.55, 0.02, 3.42))
    SEAT = 0.60                                                  # how far along it something sits

    def __init__(self, m):
        g = np.random.default_rng(3)
        self.v = True
        T, F, C_, tb = [], [], [], 0
        L = []

        def tube(pts, r0, r1, sd=14, w0=None):
            nonlocal tb
            pts = [np.array(q, float) for q in pts]
            n = len(pts)
            out = []
            for i, q in enumerate(pts):
                t = pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]
                t /= np.linalg.norm(t)
                x = np.cross(t, (0.1, 0.3, 0.95))
                x /= np.linalg.norm(x)
                y = np.cross(t, x)
                a = np.linspace(0, 2 * PI, sd, endpoint=False)
                r = r0 + (r1 - r0) * i / (n - 1)
                r = r * (1 + 0.06 * np.sin(3 * a + i * 0.5) + 0.05 * np.sin(2 * a - i * 0.3))
                out.append(q + np.cos(a)[:, None] * x * r[:, None] + np.sin(a)[:, None] * y * r[:, None])
            ii, jj = np.meshgrid(np.arange(n - 1), np.arange(sd), indexing="ij")
            F.append(tb + np.stack([ii * sd + jj, ii * sd + (jj + 1) % sd, (ii + 1) * sd + (jj + 1) % sd, (ii + 1) * sd + jj], -1).reshape(-1, 4))
            T.append(np.concatenate(out))
            tb += n * sd
            return pts
        main = tube([self.line(u) for u in np.linspace(-0.02, 1, 44)], 0.098, 0.022, 18)
        for u, a, ln in ((0.30, 1.0, 0.8), (0.42, -1.2, 0.9), (0.76, 1.3, 1.0), (0.84, -0.9, 0.9), (0.92, 0.8, 0.8), (1.0, -0.2, 0.7), (0.70, -1.5, 0.8)):
            d = np.array((-0.75, 0.65 * a, 0.35)) if u != 0.42 else np.array((0.45, -0.75, 0.10))    # never over the face of what sits there
            p = np.array(self.line(u))
            q = [p]
            for _ in range(9):
                d = d + g.normal(0, 0.10, 3) + np.array((0, 0, -0.06))
                d /= np.linalg.norm(d)
                q.append(q[-1] + d * ln / 9)
            q = tube(q, 0.020, 0.005, 7)
            for j in (3, 6, 9):
                e = d + g.normal(0, 0.5, 3)
                L.append(spray(g, q[j], e, 85, 0.45))
        P = np.concatenate(T)
        self.o = SA_quads("gn_bough", P, np.concatenate(F), m["gn_bark"])
        a = self.o.data.attributes.new("rgh", "FLOAT", "POINT")
        a.data.foreach_set("value", np.full(len(P), 0.12, np.float32))
        v, f, c = glue(L)
        self.l = bpy.data.objects.new("gn_boughl", tonemesh("gn_boughl", v, f, c, m["gn_leaf"]))
        bpy.context.scene.collection.objects.link(self.l)
        self.P, self.Q = P, v
        self.up, self.uq = self.along(P), self.along(v)
        self.set()

    @classmethod
    def line(cls, u):
        p = cls.A_.lerp(cls.B_, u)
        return (p.x, p.y + 0.10 * S(3.0 * u), p.z + 0.16 * S(PI * min(1, max(0, u))) + 0.03 * S(9 * u))

    def along(self, P):
        return np.clip((self.A_.x - P[:, 0]) / (self.A_.x - self.B_.x), 0, 1.3)

    @staticmethod
    def sag(u, k):
        return -0.66 * k * np.asarray(u) ** 1.7

    def seat(self, k, u=None):
        """Where something sits on it."""
        u = self.SEAT if u is None else u
        p = V3(self.line(u))
        return p + V3((0, 0, float(self.sag(u, k)) + 0.050))

    def set(self, on=False, k=0.0, shake=0.0, t=0.0):
        if on != self.v:
            show([self.o, self.l], on)
            self.v = on
        if not on:
            return
        for o, P, u in ((self.o, self.P, self.up), (self.l, self.Q, self.uq)):
            q = P.copy()
            q[:, 2] += self.sag(u, k) + shake * 0.035 * u * np.sin(31 * t + 3 * u)
            if o is self.l:
                q[:, 0] += (0.012 + 0.05 * shake) * np.sin(2.3 * t + 9 * P[:, 1] + 5 * P[:, 2]) * u
            o.data.vertices.foreach_set("co", q.astype(np.float32).ravel())
            o.data.update()


def SA_quads(name, P, F, m):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P)), me.loops.add(4 * len(F)), me.polygons.add(len(F))
    me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel()), me.loops.foreach_set("vertex_index", np.asarray(F, np.int32).ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(F), 4, dtype=np.int32)), me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- eyes in the dark
class Eyes:
    """n pairs. set([(place, how wide the pair, open 0..1), ...], cam)."""

    def __init__(self, m, n, name="gn_eyes"):
        vs, fs, mi = [], [], []

        def disc(cx, rx, ry, z, k):
            b = len(vs)
            vs.extend([(cx + rx * C(2 * PI * i / 32), ry * S(2 * PI * i / 32), z) for i in range(32)])
            fs.append(tuple(range(b, b + 32))), mi.append(k)
        for s in (-1, 1):
            disc(s * 0.5, 0.185, 0.185, 0.0, 0), disc(s * 0.5, 0.036, 0.165, 0.01, 1), disc(s * 0.5 - 0.07, 0.026, 0.026, 0.02, 2)
        self.o = []
        for i in range(n):
            o = E.solid(f"{name}{i}", vs, fs, m["gn_eyes"], None, False)
            o.data.materials.append(m["gn_nose"]), o.data.materials.append(m["gn_spark"])
            o.data.polygons.foreach_set("material_index", mi)
            o.visible_shadow = False
            self.o.append(o)
        self.set()

    def set(self, L=(), cam=(0, 0, 0)):
        for i, o in enumerate(self.o):
            if i >= len(L) or L[i][2] <= 0.02:
                o.matrix_world = FAR
                continue
            p, w, k = L[i]
            d = (V3(cam) - V3(p)).normalized()
            o.matrix_world = frame(p, d, (0, 0, 1)) @ Matrix.Diagonal((w, w * k, w, 1))


# ---------------------------------------------------------------- the sign beside the path
SIGN = (-1.42, 3.05, 0.26)                                       # x, y, how far it is turned


def sign(m):
    e = H.empty("gn_sign")
    e.matrix_world = tr((SIGN[0], SIGN[1], float(gz(SIGN[0], SIGN[1])))) @ rot(SIGN[2], 4, "Z")
    w, h, z0 = 0.86, 1.29, 0.72
    n = 6
    for i in range(n):
        a, b = i / n, (i + 1) / n
        g = 0.004
        y = -0.012 - 0.004 * (i % 2)
        P = [[(w * (u - 0.5), y - 0.002 * S(9 * u + i), z0 + h * a + g + (h / n - 2 * g) * v) for u in np.linspace(0, 1, 12)] for v in (0, 1)]
        BL.sheet("gn_signp", P, [[(u, a + (b - a) * v) for u in np.linspace(0, 1, 12)] for v in (0, 1)], m["gn_sign"], e)
        bx("gn_signb", (0, y + 0.0165, z0 + h * (a + b) / 2), (w, 0.028, h / n - 2 * g), m["gn_post"], e, 0.003)
    for s in (-1, 1):
        D.tube("gn_signl", [V3((s * 0.36, 0.055, -0.25)), V3((s * 0.362, 0.055, 1.0)), V3((s * 0.358, 0.055, 2.10))], 0.040, m["gn_post"], e)
    for s in (-1, 1):                                           # a little roof
        q = bx("gn_signr", (0, 0, 0), (1.06, 0.25, 0.022), m["gn_post"], e, 0.004)
        q.matrix_local = tr((0, 0.035 + s * 0.108, 2.115)) @ rot(-s * 0.42, 4, "X")
    return e


# ---------------------------------------------------------------- the camp
FIRE = V3((0.0, 0.0, 0.10))


class Camp:
    def __init__(self, m, sc):
        X, Y = np.meshgrid(np.concatenate([np.linspace(-16, -4.2, 24), np.linspace(-4, 4, 110), np.linspace(4.2, 16, 24)]), np.concatenate([np.linspace(-8, -4.2, 10), np.linspace(-4, 6, 130), np.linspace(6.2, 24, 34)]))
        zf = self.z = lambda x, y: 0.02 * np.sin(1.7 * np.asarray(x, float) + 0.9 * np.asarray(y, float)) + 0.10 * sm((np.hypot(np.asarray(x, float), np.asarray(y, float) - 0.4) - 3.0) / 4) * (1 + np.sin(0.8 * np.asarray(x, float)))
        g = SA.gridfast("gn_cground", X, Y, zf(X, Y), m["gn_soil"], dict(pth=0.85 * (1 - sm((np.hypot(X, Y - 0.4) - 1.6) / 1.6))))
        g.location.x = CX
        den = lambda x, y: np.clip(0.18 + sm((np.hypot(x, y) - 0.9) / 1.8), 0, 1)    # noqa: E731
        li = litter("gn_clit", m, 15000, (-5, 5, -4, 8), 5, zf, den)
        li.location.x = CX
        e = self.e = H.empty("gn_camp")
        e.location.x = CX
        rk = D.rock_mesh(random.Random(8), m["gn_rock"], 0.7)
        self.o = [g, li]
        for i in range(11):                                     # stones round the fire
            a = 2 * PI * i / 11
            o = D.put(rk, 0.40 * C(a), 0.40 * S(a), 0.035, 0.080 + 0.012 * S(5 * i), i * 1.7)
            o.parent = e
        for a, z, q in ((0.3, 0.075, 0.05), (1.4, 0.085, 0.06), (2.5, 0.075, -0.05), (0.9, 0.135, 0.02)):
            d = V3((C(a), S(a), q))
            D.tube("gn_log", [V3((0, 0, z)) + d * s for s in (-0.29, -0.1, 0.1, 0.29)], 0.038, m["gn_char"], e)
        for x, y, a, L in ((0.0, 1.32, 0.0, 1.7), (-1.55, 0.35, 1.25, 1.4), (1.60, 0.30, -1.25, 1.4)):    # logs to sit on
            d = V3((C(a), S(a), 0))
            o = D.tube("gn_seat", [V3((x, y, 0.20)) + d * s * L / 2 + V3((0, 0, 0.012 * S(5 * s))) for s in np.linspace(-1, 1, 9)], 0.185, m["gn_logb"], e)
            for s in (-1, 1):
                q = lathe("gn_seate", [(0.0001, 0.0), (0.12, 0.002), (0.182, 0.0), (0.185, -0.02)], m["gn_logc"], e, (0, 0, 0), 30, False)
                q.matrix_local = frame(V3((x, y, 0.20)) + d * s * (L / 2 + 0.004) + V3((0, 0, 0.012 * S(5 * s))), d * s)
        for x, y, a, k in ((-2.7, 4.3, 0.45, "gn_tenta"), (2.3, 5.0, -0.35, "gn_tentb")):    # two tents with a lamp inside
            M = tr((x, y, float(zf(x, y)))) @ rot(a, 4, "Z")
            q = H.empty("gn_tent", e)
            q.matrix_local = M
            for s in (-1, 1):
                P = [[(s * 0.95 * (1 - v) ** 0.92, -1.2 + 2.4 * u, 1.30 * v - 0.10 * S(PI * v) - 0.03 * S(PI * u) * S(PI * v)) for u in np.linspace(0, 1, 16)] for v in np.linspace(0, 1, 14)]
                BL.sheet("gn_tentw", P, [[(0, 0)] * 16 for _ in range(14)], m[k], q)
                BL.sheet("gn_tentf", [[(s * 0.95 * (1 - v) ** 0.92 * u, -1.2, 1.30 * v - 0.10 * S(PI * v)) for u in np.linspace(0.02, 1, 8)] for v in np.linspace(0, 1, 14)], [[(0, 0)] * 8 for _ in range(14)], m[k], q)
        self.trees = Trees(m, "gn_ct", [(CX + x, y, -0.05, q, a, k) for x, y, q, a, k in ((-3.4, 2.4, 1.1, 0.3, 0), (3.3, 2.6, 1.2, 1.3, 1), (-1.5, 6.6, 1.0, 2.3, 2), (0.9, 7.6, 1.25, 3.3, 3), (4.6, 6.0, 1.1, 4.4, 4), (-5.2, 5.4, 1.3, 5.0, 1), (-3.6, 8.9, 1.2, 0.8, 0), (3.2, 9.5, 1.3, 1.8, 2),
                                                 (-6.6, 9.0, 1.2, 2.2, 3), (6.8, 9.2, 1.1, 0.2, 0), (0.2, 11.8, 1.3, 1.1, 1), (-2.4, 13.0, 1.2, 0.4, 4), (4.9, 13.0, 1.4, 2.0, 2), (-5.6, 14.0, 1.2, 0, 1), (7.5, 5.0, 1.2, 0.9, 3), (-7.4, 3.8, 1.1, 1.7, 2), (2.0, 15.5, 1.3, 3.9, 0), (-0.6, 17.5, 1.2, 0.5, 3))], 5, True, 31)
        import qilou as QI
        self.fire = QI.Fire(m, 9, sc, 9)
        self.e.location.x = CX
        self.o += [q for q in fam(e) if q.type != "EMPTY"]
        self.v = True

    def set(self, on=False, t=0.0, cam=(0, 0, 0), power=60.0):
        self.trees.set(on)
        if on != self.v:
            show(self.o, on)
            self.v = on
        f = 1 + 0.10 * S(9.1 * t) + 0.07 * S(14.3 * t + 1)
        P = [(CX + x, y, z, q * (1 + 0.12 * S(7 * t + 2 * i)), 1.0) for i, (x, y, z, q) in enumerate(((-0.02, 0, 0.12, 0.95), (-0.13, 0.05, 0.10, 0.75), (0.12, -0.03, 0.10, 0.80), (0.04, 0.12, 0.11, 0.70), (-0.05, -0.12, 0.10, 0.66)))]
        self.fire.set(P if on else [], t, cam, power * f, 0.30)


def sausage(m, name="gn_saus"):
    """On the prongs of a fork: lies along X, the origin in its middle."""
    e = H.empty(name)
    n = 26
    rows = []
    for i in range(n):
        u = -1 + 2 * i / (n - 1)
        r = 0.0175 * max(0.0, 1 - abs(u) ** 5) ** 0.5 + 0.0004
        c = V3((0.062 * u, 0.0, -0.014 * u * u))
        rows.append([(c.x, c.y + r * C(a), c.z + r * S(a)) for a in [2 * PI * j / 22 for j in range(22)]])
    D.loft(name + "b", rows, m["gn_saus"], e, cap=True)
    for u in (-0.55, -0.18, 0.2, 0.56):                        # the marks of the fire
        D.tube(name + "l", [V3((0.062 * u + 0.004 * q, 0.0178 * C(q), 0.0178 * S(q) - 0.014 * u * u)) for q in np.linspace(-0.6, 2.4, 10)], 0.0021, m["gn_char"], e)
    return e


STICK = 0.46                                                     # how far from the hand the fork begins


class _Stick:
    """A branch with a fork tied to its end. The hand holds it at the origin, the fork is on +Z. set(matrix)."""

    def __init__(self, m):
        self.root = H.empty("gn_stick")
        D.tube("gn_stickw", [V3((0.004 * S(9 * z), 0.003 * C(7 * z), z)) for z in np.linspace(-0.22, STICK + 0.075, 14)], 0.0088, m["gn_twig"], self.root)
        o = bpy.data.objects.new("gn_stickf", bpy.data.meshes.get("gn_fork") or forkmesh(m))
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location = self.root, (0, -0.0125, STICK)
        for z in np.linspace(STICK + 0.012, STICK + 0.062, 8):
            D.loft("gn_sticks", _ringrows([(0.0142, z - 0.003), (0.0158, z), (0.0142, z + 0.003)], 20, 1.12), m["gn_thread"], self.root, cap=False).location.y = -0.005
        self.all = [q for q in fam(self.root) if q.type != "EMPTY"]
        self.set()

    def set(self, M=None):
        self.root.matrix_world = FAR if M is None else M


def stick(m):
    return _Stick(m)


class Rug:
    """A blanket round someone's shoulders. set(the frame of the figure)."""

    def __init__(self, m):
        n, k = 70, 34
        P = []
        for j in range(k):
            v = j / (k - 1)
            z = 1.355 - 0.70 * v
            r = np.interp(v, (0, 0.05, 0.12, 0.25, 0.5, 1), (0.098, 0.160, 0.250, 0.330, 0.355, 0.385))
            ry = np.interp(v, (0, 0.05, 0.12, 0.25, 0.5, 1), (0.105, 0.140, 0.185, 0.240, 0.260, 0.290))
            row = []
            for i in range(n):
                a = (-2.72 + 5.44 * i / (n - 1)) * (1 - 0.22 * min(1, v / 0.35))                  # 0 is the back; open in front
                f_ = 1 + 0.045 * v * S(9 * a + 1) + 0.02 * S(17 * a)
                row.append((S(a) * r * f_, C(a) * ry * f_ + 0.012, z + 0.012 * S(3 * a) * v))
            P.append(row)
        self.o = D.loft("gn_rug", P, m["gn_rug"], None, cap=False, closed=False)
        self.o.modifiers.new("t", "SOLIDIFY").thickness = 0.012
        self.set()

    def set(self, M=None):
        self.o.matrix_world = FAR if M is None else M


def can(m):
    """A tin of beans, open. The origin under it."""
    e = H.empty("gn_can")
    P = [(0.0001, 0.0), (0.036, 0.0), (0.0375, 0.003)] + [(0.0365 + 0.0007 * S(z * 900), z) for z in np.linspace(0.006, 0.098, 40)] + [(0.0378, 0.101), (0.0378, 0.104), (0.0352, 0.104), (0.0350, 0.080)]
    lathe("gn_canb", P, m["gn_tin"], e, (0, 0, 0), 60, False)
    D.loft("gn_canl", _ringrows([(0.0381, 0.016), (0.0384, 0.017), (0.0384, 0.088), (0.0381, 0.089)], 60, 1.0), m["gn_label"], e, cap=False)
    r = np.random.default_rng(2)
    lathe("gn_cans", [(0.0001, 0.0865), (0.02, 0.0862), (0.0352, 0.0850)], m["gn_sauce"], e, (0, 0, 0), 40, False)
    for _ in range(46):
        a, q = r.uniform(0, 6.3), 0.031 * math.sqrt(r.random())
        o = SA.BY_ball("gn_bean", 0.0056, m["gn_bean"], e, 12, 9)
        o.location, o.scale, o.rotation_euler = (q * C(a), q * S(a), 0.0875 + 0.0025 * r.random()), (1.55, 0.95, 0.9), (r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0, 3))
    o = lathe("gn_lid", [(0.0001, 0.0), (0.034, 0.0), (0.0345, 0.001)], m["gn_tin"], e, (0, 0, 0), 40, False)    # the lid stands up at the back
    o.matrix_local = tr((0, 0.036, 0.104)) @ rot(1.25, 4, "X") @ tr((0, 0.034, 0))
    return e


# ---------------------------------------------------------------- high up, in the moonlight
class Crown:
    """The fork of a tree, close: x around TX. A place to sleep: SEAT."""
    SEAT = V3((0.0, 0.0, 0.0))

    def __init__(self, m):
        g = np.random.default_rng(12)
        L, self.o = [], []

        def limb(pts, r0, r1):
            P = D.bez([V3(q) for q in pts], 40)
            rows = []
            for i, q in enumerate(P):
                t = (P[min(40, i + 1)] - P[max(0, i - 1)]).normalized()
                F_ = frame(q, t, (0.2, 1, 0.1))
                r = r0 + (r1 - r0) * i / 40
                rows.append([tuple(F_ @ V3((C(a) * r * (1 + 0.05 * S(3 * a + i * 0.15)), S(a) * r * (1 + 0.05 * S(2 * a - i * 0.1)), 0))) for a in [2 * PI * j / 34 for j in range(34)]])
            o = D.loft("gn_limb", rows, m["gn_bark"], None, cap=False)
            q = o.data.attributes.new("rgh", "FLOAT", "POINT")
            q.data.foreach_set("value", np.full(len(o.data.vertices), 0.10, np.float32))
            o.location.x = TX
            self.o.append(o)
            return P
        limb([(0.30, 0.34, -4.2), (0.24, 0.32, -2.0), (0.14, 0.28, -0.9), (0.02, 0.24, -0.16)], 0.27, 0.215)
        limb([(0.05, 0.26, -0.42), (0.36, 0.32, 0.15), (0.56, 0.36, 0.95), (0.62, 0.50, 2.6)], 0.165, 0.085)
        limb([(-0.02, 0.25, -0.42), (-0.42, 0.20, -0.12), (-0.98, 0.10, 0.28), (-2.1, -0.05, 0.75)], 0.150, 0.060)
        limb([(0.02, 0.30, -0.35), (-0.05, 0.52, 0.30), (-0.16, 0.72, 1.20), (-0.42, 0.95, 2.6)], 0.130, 0.060)
        tw = []
        for p, d, n, q in (((-1.35, 0.05, 0.46), (-0.3, -0.5, 0.2), 90, 0.8), ((-1.8, 0.0, 0.64), (-0.6, 0.3, 0.1), 90, 0.8), ((0.62, 0.44, 1.7), (0.8, -0.3, 0.2), 90, 0.8), ((0.60, 0.40, 1.25), (0.7, -0.5, -0.1), 80, 0.7), ((-0.30, 0.85, 1.9), (-0.7, -0.4, 0.2), 110, 0.9),
                           ((0.64, 0.50, 2.3), (-0.5, -0.8, 0.1), 110, 1.0), ((-0.40, 0.92, 2.4), (0.6, -0.9, 0.0), 110, 1.0), ((-0.7, 0.16, 0.12), (-0.2, -0.6, 0.35), 40, 0.45)):
            L.append(spray(g, p, d, n, q, 1.0, 1.0))
            dd = V3(d).normalized()
            o = D.tube("gn_twig", [V3(p) + dd * q * s + V3((0, 0, -0.10 * s * s)) for s in np.linspace(0, 1, 8)], 0.010, m["gn_twig"], None)
            o.location.x = TX
            self.o.append(o)
        o = bpy.data.objects.new("gn_crownl", tonemesh("gn_crownl", *glue(L), m["gn_leaf"]))
        bpy.context.scene.collection.objects.link(o)
        o.location.x = TX
        self.o.append(o)
        self.far = Trees(m, "gn_ft", [(TX + x, y, -7.5 + z, q, a, k) for x, y, z, q, a, k in ((-3.6, 5.5, 0, 1.2, 0.3, 0), (2.9, 6.5, 0.3, 1.1, 1.3, 1), (-1.0, 9.0, -0.6, 1.2, 2.3, 2), (5.5, 9.5, 0, 1.2, 3.3, 3), (-6.5, 9.5, 0.2, 1.2, 4.4, 4), (1.5, 13.0, -0.3, 1.2, 0.5, 0), (-4.0, 14.5, 0, 1.25, 1.5, 1))], 5, True, 51)
        self.v = True

    def set(self, on=False):
        self.far.set(on)
        if on != self.v:
            show(self.o, on)
            self.v = on


# ---------------------------------------------------------------- at home
class Dining:
    """A table under a lamp. Dad sits at (RX - 0.42, 0.35), Mom at (RX + 0.45, 0.30)."""

    def __init__(self, m):
        e = self.e = H.empty("gn_din")
        e.location.x = RX
        Q.plane("gn_dfl", -3, 3, -3.4, 1.62, 0.0, m["gn_floor"], 2, 2, e)
        for x0, x1, z0, z1 in ((-3, 0.62, 0, 2.7), (1.62, 3, 0, 2.7), (0.62, 1.62, 0, 1.02), (0.62, 1.62, 2.05, 2.7)):    # the wall and the hole for a window
            bx("gn_dw", ((x0 + x1) / 2, 1.70, (z0 + z1) / 2), (x1 - x0, 0.16, z1 - z0), m["gn_wall"], e, 0.0)
        for s in (-1, 1):
            bx("gn_dw", (s * 3.05, -0.9, 1.35), (0.1, 5.2, 2.7), m["gn_wall"], e, 0.0)
        bx("gn_dc", (0, -0.9, 2.75), (6.2, 5.3, 0.1), m["gn_white"], e, 0.0)
        bx("gn_dsk", (-1.19, 1.612, 0.05), (3.62, 0.018, 0.10), m["gn_whitep"], e, 0.003)
        for a, b in (((1.12, 1.60, 1.02), (1.10, 0.09, 0.045)), ((1.12, 1.605, 2.06), (1.08, 0.05, 0.055)), ((0.615, 1.605, 1.54), (0.055, 0.05, 1.06)), ((1.625, 1.605, 1.54), (0.055, 0.05, 1.06)), ((1.12, 1.68, 1.54), (0.035, 0.04, 1.02)), ((1.12, 1.68, 1.60), (1.0, 0.04, 0.032))):
            bx("gn_dwf", a, b, m["gn_whitep"], e, 0.004)
        q = Q.plane("gn_dnight", 0.45, 1.8, 0.9, 2.2, 0.0, m["gn_dark"], 2, 2, e)
        q.matrix_local = tr((0, 1.95, 0)) @ rot(PI / 2, 4, "X")
        # a photograph of the holiday: a tree with two orange dots in it
        bx("gn_pf", (-0.95, 1.605, 1.72), (0.50, 0.025, 0.38), m["gn_frame"], e, 0.004)
        VD.leaflet("gn_pp", [(-1.165, 1.590, 1.565), (-0.735, 1.590, 1.565), (-0.735, 1.590, 1.875), (-1.165, 1.590, 1.875)], [(0, 0), (1, 0), (1, 1), (0, 1)], m["gn_photo"], e)
        # the table
        bx("gn_tt", (0, -0.30, 0.735), (1.65, 0.84, 0.035), m["gn_table"], e, 0.008)
        for x in (-0.74, 0.74):
            for y in (-0.64, 0.04):
                bx("gn_tl", (x, y, 0.36), (0.06, 0.06, 0.72), m["gn_table"], e, 0.006)
        for x in (-0.42, 0.45):                                 # plates, forks beside them (one is missing)
            BS.plate(m, e, (x, -0.42, 0.754), 0.130)
            BS.glass_(m, e, (x + 0.20, -0.20, 0.754))
        self.food = []
        g = np.random.default_rng(3)
        for x in (-0.42, 0.45):
            for _ in range(26):                                 # spaghetti
                a, r = g.uniform(0, 6.3), g.uniform(0.018, 0.062)
                P = [V3((x + g.normal() * 0.010 + r * C(a + 5.2 * u), -0.42 + g.normal() * 0.004 + r * S(a + 5.2 * u), 0.770 + 0.020 * g.random() * S(PI * u) + 0.028 * max(0, 1 - r / 0.062))) for u in np.linspace(0, 1, 20)]
                D.tube("gn_pasta", P, 0.0021, m["gn_pasta"], e)
            q = SA.BY_ball("gn_sau", 0.040, m["gn_sauce"], e, 28, 18)
            q.location, q.scale = (x, -0.42, 0.800), (1.0, 1.0, 0.36)
        lathe("gn_lsh", [(0.030, 0.150), (0.034, 0.150), (0.070, 0.110), (0.165, 0.0), (0.168, 0.0), (0.072, 0.114), (0.036, 0.155)], m["gn_reds"], e, (0.0, -0.30, 1.78), 60, False)
        lathe("gn_lin", [(0.0001, 0.085), (0.02, 0.082), (0.034, 0.062), (0.036, 0.040), (0.024, 0.018), (0.0001, 0.010)], m["gn_bulb"], e, (0.0, -0.30, 1.80), 30, False)
        D.tube("gn_lc", [V3((0, -0.30, 1.92)), V3((0, -0.30, 2.72))], 0.004, m["gn_bandd"], e)
        self.all = [o for o in fam(e) if o.type != "EMPTY"]
        self.v = True

    def set(self, on=False):
        if on != self.v:
            show(self.all, on)
            self.v = on


class Drift:
    """Leaves in the air. set(points, turns): one turn (three angles) per leaf."""

    def __init__(self, m, n, seed=3, name="gn_drift"):
        r = np.random.default_rng(seed)
        self.n, self.m, self.L = n, m, r.uniform(0.085, 0.150, n)
        self.col = np.where(r.random(n)[:, None] < 0.5, FALLEN[r.integers(0, 6, n)], GREENS[r.integers(0, 5, n)]) * r.uniform(0.8, 1.2, (n, 1))
        self.a0, self.w, self.seed = r.uniform(0, 6.3, (n, 3)), r.uniform(1.5, 5.0, (n, 3)) * r.choice((-1, 1), (n, 3)), seed
        self.o = bpy.data.objects.new(name, tonemesh(name, *sickles(np.zeros((n, 3)), np.tile((1.0, 0, 0), (n, 1)), np.tile((0, 0, 1.0), (n, 1)), self.L, 0.090, self.col, np.random.default_rng(seed)), m["gn_leaf"]))
        bpy.context.scene.collection.objects.link(self.o)
        self.o.location.z = -400

    def set(self, P=None, t=0.0):
        if P is None:
            self.o.location.z = -400
            return
        self.o.location.z = 0
        a = self.a0 + self.w * t
        A_ = np.stack([np.cos(a[:, 0]) * np.cos(a[:, 1] * 0.5), np.sin(a[:, 0]) * np.cos(a[:, 1] * 0.5), np.sin(a[:, 1] * 0.5)], 1)
        N = np.stack([np.sin(a[:, 2]) * 0.8, np.cos(a[:, 2]) * 0.3, np.ones(self.n)], 1)
        v, _, _ = sickles(np.asarray(P, float), A_, N, self.L, 0.090, self.col, np.random.default_rng(self.seed))
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()


def wool(m, name="gn_wool"):
    """A tuft of grey wool that has stayed on the prongs of a fork. In the frame of the fork."""
    r = np.random.default_rng(9)
    n = 520
    c = np.stack([r.uniform(-0.014, 0.014, n), r.normal(-0.006, 0.003, n), r.uniform(0.200, 0.238, n)], 1)
    d = r.normal(size=(n, 3)) + np.array((0, -0.3, 0.5))
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.linspace(0, 1, 5)[None, :, None]
    k = r.normal(size=(n, 3)) * 0.010
    P = c[:, None] + d[:, None] * u * r.uniform(0.014, 0.034, (n, 1, 1)) + k[:, None] * u ** 2
    o = E.tubes(name, P, 0.0009, m["gn_grey"], None, 4)
    return o


# ---------------------------------------------------------------- people
class Guest:
    """Someone with a hat and forks in it. pose(M, face, forks=how many are in the hat, **pose keywords)."""

    def __init__(self, m, p, forks, hat=None):
        self.p, self.k, self.g, self.h = p, p.k, p.g, p.h
        self.hr = p.hat if hat is None else hat                 # what the hat hangs on
        self.own = hat is None
        self.at = list(forks)
        self.f = Forks(m, "f_" + p.g.root.name, len(self.at))
        self.eye = V3((0, 0, 1.6))
        self.hide()

    def pose(self, M, face=None, forks=None, wob=0.0, **kw):
        if self.own:
            self.p.pose(M, face, True, **kw)
        else:
            self.p.pose(M, face, **kw)
            self.hr.matrix_world = self.crown()
        bpy.context.view_layer.update()
        H_ = self.top = self.hr.matrix_world.copy()
        n = len(self.at) if forks is None else forks
        for i, L_ in enumerate(self.at):
            self.f.put(i, H_ @ L_ @ rot(wob, 4, "Y") @ Matrix.Scale(1 / H_.to_scale().x, 4) if i < n else None)
        self.eye = self.p.eye
        return self

    def crown(self):
        return self.h.head.matrix_world @ tr((0, 0.016, 0.076)) @ rot(0.10, 4, "X")

    def hide(self):
        self.p.hide()
        self.f.hide()
        self.hr.matrix_world = FAR

    def objs(self):
        return self.p.objs() + self.f.o + ([] if self.own else [o for o in fam(self.hr) if o.type != "EMPTY"])


def _glasses(m, h, key="bz_iron"):
    for s in (-1, 1):
        q = SA.BY_ring("gn_gl", 0.0245, 0.0016, m[key], h, 44, 10)
        q.location, q.rotation_euler = (s * 0.0335, -0.1045, 0.004), (0, 0, s * 0.16)
        D.tube("gn_glarm", [V3((s * 0.057, -0.100, 0.007)), V3((s * 0.086, -0.060, 0.010)), V3((s * 0.092, 0.004, 0.012))], 0.0014, m[key], h)
    D.tube("gn_glbr", D.bez([V3((-0.0105, -0.108, 0.006)), V3((0, -0.1125, 0.010)), V3((0.0105, -0.108, 0.006))], 8), 0.0014, m[key], h)


ROUND = (((0.050, -0.055, -0.050), (0.012, -0.004, 0.0), 0.034), ((0.0, -0.105, -0.020), (0.0, -0.006, -0.002), 0.022), ((0.0, -0.080, -0.095), (0.0, -0.003, -0.006), 0.026))
LEAN = (((0.050, -0.060, -0.045), (0.005, -0.002, 0.0), 0.028), ((0.0, -0.100, -0.030), (0, -0.003, -0.002), 0.016))


def guide(m):
    """He has done this walk four hundred times. Four forks."""
    p = BA.man(m, "g87", 1.07, (0.430, 0.245, 0.165), "gn_khaki", "gn_navy", "bz_hair3", "deacon", (((0.055, -0.045, -0.055), (0.004, -0.001, 0.0), 0.026), ((0.0, -0.105, -0.020), (0, 0.003, 0.001), 0.018)), 41)
    BA.nohat(p)
    felt(p.hat, m, "gn_felt"), band(p.hat, m, "gn_bandd")
    return Guest(m, p, [tucked(a) for a in (-0.32, 0.32, -0.98, 0.98)])


def dad(m):
    """My father, who has never in his life not laughed at something."""
    p = BA.man(m, "d87", 1.05, (0.520, 0.335, 0.245), "gn_reds", "gn_khaki", "bz_hair", "deacon", ROUND, 43)
    BA.nohat(p)
    bucket(p.hat, m, "gn_white", 1.03), band(p.hat, m, "gn_navy", 0.1000)
    # the black stuff behind his ears
    p.jam = []
    for s in (-1, 1):
        r = np.random.default_rng(6 + s)
        for i, (y, z, q) in enumerate(((0.030, -0.014, 0.017), (0.036, 0.004, 0.013), (0.026, -0.038, 0.012), (0.046, -0.026, 0.011), (0.020, -0.056, 0.008))):
            o = SA.BY_ball("d87_jam", q, m["gn_jam"], p.h.head, 20, 14)
            o.location, o.scale = (s * (0.0800 - 0.10 * max(0, y - 0.030)), y + 0.004, z), (0.42, 1.0, 1.15 + 0.2 * r.random())
            p.jam.append(o)
    return Guest(m, p, [tucked(0.42, 0.0965, 0.004, 1.12, 0.05)])


def tall(m):
    p = BA.man(m, "t87", 1.13, (0.235, 0.130, 0.080), "gn_grns", "bz_jean", "bz_hair2", "deacon", LEAN, 45)
    BA.nohat(p)
    beanie(p.hat, m, "gn_rusty")
    return Guest(m, p, [tucked(0.30, 0.1075, -0.010, 1.13, 0.10)])


def old(m):
    p = BA.man(m, "o87", 0.99, (0.480, 0.315, 0.235), "gn_navy", "gn_khaki", "bz_grey", "gramps", (((0.0, -0.105, -0.020), (0, 0.003, 0.0), 0.020), ((0.050, -0.055, -0.045), (0.003, -0.002, 0.0), 0.026)), 47)
    BA.nohat(p)
    bucket(p.hat, m, "gn_khaki", 1.0, "gn_buck2"), band(p.hat, m, "gn_bandd", 0.0975)
    _glasses(m, p.h.head)
    return Guest(m, p, [tucked(-0.35)])


def lady(m):
    f = {k: v for k, v in FU.mats().items() if k.startswith("fu_") or k not in m}
    f.update(m)
    p = FU.Mama(dict(f, fu_wool=m["gn_plum"]))
    e = H.empty("l87_hat")
    sunhat(e, m, "gn_straw", 1.10), band(e, m, "gn_reds", 0.1070, 0.007, 0.030)
    p.k = getattr(p, "k", 1.0)
    return Guest(m, p, [tucked(0.35, 0.1035, 0.005)], e)


def mum(m):
    """At home, at the table."""
    f = {k: v for k, v in FU.mats().items() if k.startswith("fu_") or k not in m}
    f.update(m)
    return FU.Mama(dict(f, fu_wool=m["gn_grns"]))


def grown(m):
    """Me, twenty years later: the same yellow cap."""
    p = BA.man(m, "w87", 1.02, (0.500, 0.325, 0.235), "gn_blu", "gn_navy", "bz_hair", "deacon", (((0.0, -0.105, -0.020), (0, 0.007, 0.002), 0.020), ((0.050, -0.055, -0.045), (0.002, -0.001, 0.0), 0.026), ((0.0, -0.080, -0.095), (0, 0.004, 0.004), 0.024)), 49)
    BA.nohat(p)
    ballcap(p.hat, m, "gn_yel", "gn_yeld"), band(p.hat, m, "gn_blub", 0.0985, 0.012, 0.028)
    return Guest(m, p, [tucked(a, 0.0960, 0.013) for a in (-0.32, 0.32, -0.98, 0.98)])


def me_(m, k=0.80):
    """Me: a yellow cap, a blue jacket. .fork is the fork in the cap; stand(..., fork=True|False)."""
    p = VI._kid(m, "me87", k, "bz_sk", "bz_hd", "bz_nl", "bz_grn", "bz_hair", "gn_blu", "bz_boot", "bz_jean", False)
    MC.boots(p, m, "bz_boot", 0.215), VI._dress(p, m, "gn_blu", VI.PUFF, "gn_blub", 0.0, 0.0, 1.0)
    g, zs = p.g.root, p.g.zs
    co = lathe("me87_coll", [(0.068, -0.026), (0.094, -0.030), (0.108, -0.016), (0.106, 0.010), (0.096, 0.030), (0.084, 0.036), (0.074, 0.030)], m["gn_blub"], g, (0, 0.002, zs + 0.004), 60, False)
    co.scale = (1.06, 1.0, 1.0)
    # the hood lies on the back
    rows = []
    for u in np.linspace(0, 1, 16):
        a = PI * u
        w, d = 0.125 * S(a) ** 0.55 + 0.004, 0.052 * S(a) ** 0.6 + 0.002
        c = V3((0, 0.085 + 0.055 * S(PI * u * 0.75), zs + 0.030 - 0.215 * u))
        rows.append([(c.x + w * C(t), c.y + d * S(t) * (1.0 if S(t) > 0 else 0.55), c.z + 0.012 * C(2 * t)) for t in [2 * PI * j / 40 for j in range(40)]])
    D.loft("me87_hood", rows, m["gn_blu"], g, cap=True)
    for s in (-1, 1):                                           # strings, zip
        D.tube("me87_str", D.bez([V3((s * 0.045, -0.098, zs - 0.012)), V3((s * 0.050, -0.128, zs - 0.060)), V3((s * 0.046, -0.142, zs - 0.120)), V3((s * 0.048, -0.146, zs - 0.165))], 12), 0.0036, m["gn_white"], g)
    e = p.cap = H.empty("me87_cap", p.h.head)
    e.matrix_local = tr((0, 0.017, 0.030)) @ rot(-0.10, 4, "X") @ Matrix.Diagonal((1.135, 1.145, 1.16, 1))
    ballcap(e, m, "gn_yel", "gn_yeld"), band(e, m, "gn_blub", 0.0985, 0.012, 0.028)
    p.fork = Forks(m, "me87", 1)
    p.tuck = tucked(0.55, 0.0965, 0.014, 1.12, 0.04)
    stand, hide, objs = p.stand, p.hide, p.objs

    def go(*a, fork=True, **kw):
        M = stand(*a, **kw)
        bpy.context.view_layer.update()
        H_ = p.top = e.matrix_world.copy()
        c = [H_.col[i].to_3d().normalized() for i in range(3)]
        q = H_ @ p.tuck.translation
        R = Matrix((c[0], c[1], c[2])).transposed().to_4x4() @ p.tuck.to_3x3().to_4x4()
        p.fork.put(0, tr(q) @ R if fork else None)
        return M

    def gone():
        hide()
        p.fork.hide()
    p.stand, p.hide, p.objs = go, gone, lambda: objs() + p.fork.o
    return p


def mats():
    m = BA.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["gn_fur"] = furmat("gn_fur")
    m["gn_iris"], m["gn_slit"], m["gn_eyek"] = irismat()
    m["gn_spark"], m["gn_sparkk"] = V.emit("gn_spark", (1.0, 0.97, 0.92), 1.6)
    m["gn_sparkk"] = m["gn_sparkk"].inputs["Emission Strength"]
    m["gn_claw"] = g(n("gn_claw", (0.045, 0.034, 0.028), 0.35, (0.090, 0.070, 0.055), 60, 0.15), 0.30, 0.5)
    m["gn_nose"] = g(n("gn_nose", (0.022, 0.018, 0.018), 0.42, (0.040, 0.033, 0.032), 320, 0.55), 0.36, 0.5)
    m["gn_maw"], m["gn_tooth"] = n("gn_maw", (0.030, 0.006, 0.007), 0.5), g(n("gn_tooth", (0.640, 0.590, 0.480), 0.30, (0.520, 0.450, 0.330), 40, 0.05), 0.25, 0.5)
    m["gn_steel"] = g(met(n("gn_steel", (0.800, 0.800, 0.790), 0.22, (0.700, 0.695, 0.680), 30, 0.03), 1.0), 0.20, 0.5)
    m["gn_soil"], m["gn_bark"] = soilmat(), barkmat()
    m["gn_dry"], m["gn_leaf"] = tonemat("gn_dry", 0.62, 0.30, 0.10), tonemat("gn_leaf", 0.42, 0.45, 0.30)
    m["gn_fern"], m["gn_grass"], m["gn_rock"] = n("gn_fern", (0.070, 0.125, 0.050), 0.6, (0.045, 0.085, 0.036), 9, 0.1), n("gn_grass", (0.200, 0.185, 0.100), 0.75, (0.120, 0.130, 0.066), 6, 0.1), n("gn_rock", (0.170, 0.160, 0.150), 0.9, (0.105, 0.098, 0.090), 7, 0.6)
    W._translucent(m["gn_fern"], 0.25)
    m["gn_yel"], m["gn_yeld"] = n("gn_yel", (0.660, 0.390, 0.040), 0.88, (0.560, 0.315, 0.032), 260, 0.25), n("gn_yeld", (0.420, 0.230, 0.022), 0.9)
    m["gn_blu"] = n("gn_blu", (0.050, 0.120, 0.235), 0.95, (0.036, 0.092, 0.190), 280, 0.35)
    m["gn_blub"] = n("gn_blub", (0.036, 0.086, 0.175), 0.95, (0.026, 0.066, 0.140), 200, 0.5)
    m["gn_felt"], m["gn_bandd"] = n("gn_felt", (0.150, 0.092, 0.054), 0.92, (0.105, 0.064, 0.038), 60, 0.25), g(n("gn_bandd", (0.040, 0.026, 0.018), 0.5, (0.026, 0.017, 0.012), 40, 0.1), 0.45, 0.4)
    m["gn_white"], m["gn_khaki"], m["gn_straw"] = n("gn_white", (0.560, 0.540, 0.480), 0.92, (0.470, 0.450, 0.395), 320, 0.2), n("gn_khaki", (0.245, 0.220, 0.140), 0.92, (0.185, 0.165, 0.105), 300, 0.2), n("gn_straw", (0.520, 0.390, 0.200), 0.85, (0.390, 0.280, 0.135), 150, 0.5)
    m["gn_rusty"], m["gn_thread"], m["gn_olv"] = n("gn_rusty", (0.300, 0.085, 0.036), 0.95, (0.215, 0.060, 0.027), 170, 0.7), n("gn_thread", (0.300, 0.285, 0.245), 0.9), n("gn_olv", (0.120, 0.125, 0.066), 0.92, (0.086, 0.090, 0.048), 260, 0.25)
    m["gn_reds"], m["gn_grns"], m["gn_navy"] = n("gn_reds", (0.330, 0.070, 0.055), 0.92, (0.250, 0.052, 0.042), 260, 0.2), n("gn_grns", (0.080, 0.190, 0.165), 0.9, (0.060, 0.150, 0.130), 260, 0.2), n("gn_navy", (0.045, 0.055, 0.080), 0.92, (0.032, 0.040, 0.060), 260, 0.2)
    m["gn_eyes"], q = V.emit("gn_eyes", (1.0, 0.36, 0.03), 5.0)
    m["gn_eyesk"] = q.inputs["Emission Strength"]
    m["gn_sign"], m["gn_photo"] = VD.printed("gn_sign", "gumnut_sign.jpg")[0], VD.printed("gn_photo", "gumnut_photo.jpg")[0]
    m["gn_post"] = U._wood("gn_post", (0.190, 0.145, 0.105), (0.110, 0.082, 0.060), "z", 5.0, 0.5)
    m["gn_char"], m["gn_logb"], m["gn_logc"] = n("gn_char", (0.035, 0.028, 0.024), 0.9, (0.085, 0.066, 0.052), 30, 0.7), n("gn_logb", (0.190, 0.135, 0.092), 0.9, (0.095, 0.066, 0.046), 14, 0.9), n("gn_logc", (0.330, 0.240, 0.150), 0.85, (0.230, 0.160, 0.100), 22, 0.3)
    m["gn_tenta"], q = V.emit("gn_tenta", (1.0, 0.44, 0.13), 0.20)
    q.inputs["Base Color"].default_value = (0.42, 0.16, 0.05, 1)
    m["gn_tentb"], q = V.emit("gn_tentb", (0.62, 0.72, 0.28), 0.13)
    q.inputs["Base Color"].default_value = (0.14, 0.20, 0.08, 1)
    m["gn_saus"] = g(n("gn_saus", (0.290, 0.090, 0.040), 0.30, (0.190, 0.052, 0.026), 40, 0.12), 0.25, 0.55)
    m["gn_tin"] = g(met(n("gn_tin", (0.560, 0.560, 0.550), 0.32, (0.470, 0.470, 0.460), 60, 0.05), 1.0), 0.28, 0.5)
    m["gn_label"], m["gn_sauce"], m["gn_bean"] = n("gn_label", (0.120, 0.260, 0.250), 0.6, (0.100, 0.225, 0.215), 30, 0.03), g(n("gn_sauce", (0.300, 0.060, 0.022), 0.35, (0.220, 0.042, 0.018), 50, 0.25), 0.28, 0.5), g(n("gn_bean", (0.470, 0.210, 0.090), 0.35, (0.390, 0.165, 0.070), 80, 0.05), 0.28, 0.5)
    m["gn_twig"] = n("gn_twig", (0.180, 0.135, 0.100), 0.85, (0.110, 0.080, 0.060), 20, 0.3)
    m["gn_floor"] = U._wood("gn_floor", (0.230, 0.150, 0.090), (0.150, 0.096, 0.058), "y", 5.0, 0.12)
    m["gn_wall"], m["gn_whitep"], m["gn_dark"] = n("gn_wall", (0.330, 0.300, 0.215), 0.92, (0.300, 0.272, 0.195), 3, 0.04), g(n("gn_whitep", (0.560, 0.540, 0.490), 0.5, (0.520, 0.500, 0.450), 8, 0.03), 0.45, 0.35), n("gn_dark", (0.006, 0.010, 0.016), 0.9)
    m["gn_table"], m["gn_frame"] = U._wood("gn_table", (0.300, 0.190, 0.110), (0.200, 0.122, 0.070), "x", 5.0, 0.10), U._wood("gn_frame", (0.110, 0.070, 0.045), (0.070, 0.044, 0.030), "x", 5.0, 0.2)
    m["gn_pasta"] = g(n("gn_pasta", (0.600, 0.430, 0.200), 0.4, (0.540, 0.380, 0.170), 60, 0.03), 0.35, 0.45)
    m["gn_bulb"] = V.emit("gn_bulb", (1.0, 0.78, 0.48), 7.0)[0]
    m["gn_grey"] = n("gn_grey", (0.330, 0.310, 0.290), 0.8, (0.230, 0.215, 0.200), 90)
    m["gn_rug"] = VD.stripes("gn_rug", ((0.330, 0.290, 0.220), (0.110, 0.130, 0.120), (0.330, 0.290, 0.220), (0.290, 0.100, 0.055)), 0.16, "Z", 0.35, 0.01, "Object")
    m["gn_plum"], m["gn_jam"] = n("gn_plum", (0.190, 0.070, 0.150), 0.92, (0.140, 0.052, 0.112), 260, 0.3), g(n("gn_jam", (0.022, 0.012, 0.008), 0.25, (0.034, 0.018, 0.011), 60, 0.1), 0.18, 0.55)
    for k in ("gn_soil", "gn_bark", "gn_dry", "gn_leaf", "gn_fern", "gn_grass", "gn_rock", "gn_tenta", "gn_tentb"):
        BI.air(m[k], 0.050)
    return m

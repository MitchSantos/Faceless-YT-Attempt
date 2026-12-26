"""EP87: a gum forest at night, a guide with forks in his hat, and what sits in the trees.
x = 0 the path through the forest (it runs along +Y), x = 1000 the camp fire, x = 2000 the dining room, x = 3000 the crown of a tree in the moonlight. Metres.
Whatever glints in this forest is either a fork or an eye."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector as V3, noise

import barbe as A
import bengal as B
import birch as BI
import boto as BT
import breizh as BZ
import car as K
import detail as D
import eire as E
import gott as GT
import hag as H
import marche as MC
import murmur as MU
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


def mats():
    m = VI.mats()
    n, g, met = D.mat, Q.gloss, BI._metal
    m["gn_fur"] = furmat("gn_fur")
    m["gn_iris"], m["gn_slit"], m["gn_eyek"] = irismat()
    m["gn_spark"], m["gn_sparkk"] = V.emit("gn_spark", (1.0, 0.97, 0.92), 1.6)
    m["gn_sparkk"] = m["gn_sparkk"].inputs["Emission Strength"]
    m["gn_claw"] = g(n("gn_claw", (0.045, 0.034, 0.028), 0.35, (0.090, 0.070, 0.055), 60, 0.15), 0.30, 0.5)
    m["gn_nose"] = g(n("gn_nose", (0.022, 0.018, 0.018), 0.42, (0.040, 0.033, 0.032), 320, 0.55), 0.36, 0.5)
    m["gn_maw"], m["gn_tooth"] = n("gn_maw", (0.030, 0.006, 0.007), 0.5), g(n("gn_tooth", (0.640, 0.590, 0.480), 0.30, (0.520, 0.450, 0.330), 40, 0.05), 0.25, 0.5)
    return m

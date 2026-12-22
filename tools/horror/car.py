"""A car from the fifties on a wet road at night: dashboard, wipers, drops on the glass, rain in the headlights, a bend, a bridge with a
gap in its rail, a cemetery gate, one small white stone, a coat, and the woman who rides along.
Everything is in car space: the car stands at the origin looking along +Y and the road moves under it."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import bengal as B
import birch as BI
import detail as D
import hag as H
import village as V
import wheat as W

C, S, PI = math.cos, math.sin, math.pi
FAR = B.FAR
FONT = D.__file__.replace("tools/horror/detail.py", "assets/fonts/Lora-Bold.ttf")
EYE = (-0.36, 0.0, 1.21)
LAMPS = ((-0.60, 2.42, 0.70), (0.60, 2.42, 0.70))
GIRL, OUT = 74.0, 5.0                     # where she stands: metres along the road, metres right of its middle
BR0, BR1, GAP = 150.0, 174.0, (158.0, 162.5)
GATE, DX, DY = 11.0, 1.55, 24.0           # the gate, and Danny's stone


def ss(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def grid(name, nx, ny, f, m):
    return V.grid(name, nx, ny, lambda u, v: tuple(np.array(np.broadcast_to(np.asarray(q, float), u.shape)) for q in f(u, v)), m)


# ---------------------------------------------------------------- the road
DS = 0.25
_s = np.arange(-60, 300, DS)
_k = -(1 / 58) * ss((_s - 56) / 12) * (1 - ss((_s - 100) / 14))
_a = np.cumsum(_k) * DS
_x, _y = np.cumsum(np.sin(_a)) * DS, np.cumsum(np.cos(_a)) * DS
_x, _y = _x - np.interp(0, _s, _x), _y - np.interp(0, _s, _y)


def path(s):
    return np.interp(s, _s, _x), np.interp(s, _s, _y), np.interp(s, _s, _a)


def at(s, off):
    x, y, a = path(s)
    return x + np.cos(a) * off, y - np.sin(a) * off


def car(s, off=1.75):
    x, y = at(s, off)
    return Matrix.Translation((float(x), float(y), 0)) @ Matrix.Rotation(-float(path(s)[2]), 4, "Z")


def strip(name, o0, o1, s0, s1, m, nx=2, step=0.5, z=0.0, f=None, parent=None):
    ny = int((s1 - s0) / step) + 1

    def g(u, v):
        s, o = s0 + (s1 - s0) * v, o0 + (o1 - o0) * u
        x, y = at(s, o)
        return x, y, (z + 0 * x) if f is None else f(s, o)
    ob = grid(name, nx, ny, g, m)
    ob.parent = parent
    return ob


def wet(m, lo=0.07, hi=0.55, scale=0.9):
    """Puddles: patches of the same ground that shine."""
    nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tc, no, mr = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMapRange")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = scale, 5
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.42, 0.60
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]), nt.links.new(no.outputs["Fac"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.6
    return m


def mats():
    m = dict(
        asphalt=wet(D.mat("c_asphalt", (0.120, 0.122, 0.124), 0.4, (0.070, 0.073, 0.076), 9, 0.25)),
        gravel=wet(D.mat("c_gravel", (0.230, 0.215, 0.190), 0.8, (0.120, 0.112, 0.100), 26, 1.0), 0.20, 0.8, 1.4),
        grass=D.mat("c_grass", (0.034, 0.046, 0.022), 0.75, (0.020, 0.026, 0.014), 1.6, 0.8),
        blade=D.mat("c_blade", (0.080, 0.105, 0.042), 0.45, (0.050, 0.062, 0.028), 3),
        yellow=D.mat("c_yellow", (0.62, 0.36, 0.03), 0.45, (0.42, 0.24, 0.02), 14, 0.2), white=D.mat("c_white", (0.60, 0.60, 0.56), 0.5, (0.34, 0.34, 0.32), 12, 0.2),
        bark=D.mat("c_bark", (0.080, 0.070, 0.058), 0.8, (0.036, 0.032, 0.028), 7, 1.0), moss=D.mat("c_moss", (0.040, 0.046, 0.022), 0.9, (0.026, 0.024, 0.016), 14, 1.0),
        iron=D.mat("c_iron", (0.022, 0.024, 0.024), 0.38, (0.050, 0.032, 0.022), 14, 0.3), stone=D.mat("c_stone", (0.215, 0.215, 0.205), 0.70, (0.110, 0.115, 0.105), 5, 0.7, (0.0, 0.30, (0.050, 0.058, 0.036))),
        marble=D.mat("c_marble", (0.62, 0.62, 0.60), 0.42, (0.46, 0.47, 0.46), 4.5, 0.25, (0.0, 0.16, (0.110, 0.120, 0.085))), cut=D.mat("c_cut", (0.045, 0.045, 0.045), 0.9),
        rail=D.mat("c_rail", (0.36, 0.37, 0.36), 0.42, (0.20, 0.17, 0.14), 5, 0.3), water=D.mat("c_water", (0.004, 0.006, 0.007), 0.05, (0.003, 0.005, 0.006), 2, 0.4))
    for q in ("asphalt", "gravel", "grass", "blade", "yellow", "white", "bark", "moss", "iron", "stone", "rail"):
        BI.air(m[q], 0.030)
    b = m["marble"].node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.4
    return m


def road(rng, m):
    """Returns the root: put car(s).inverted() on it and the car is s metres down the road."""
    r = H.empty("r_root")
    strip("r_asphalt", -3.6, 3.6, -20, 260, m["asphalt"], 9, 0.5, f=lambda s, o: 0.05 * (1 - (o / 3.6) ** 2) + 0 * s, parent=r)
    for a, b, q in ((-0.17, -0.06, "yellow"), (0.06, 0.17, "yellow"), (-3.38, -3.27, "white"), (3.27, 3.38, "white")):
        strip("r_line", a, b, -20, 260, m[q], 2, 0.5, f=lambda s, o: 0.05 * (1 - (o / 3.6) ** 2) + 0.005 + 0 * s, parent=r)

    def bank(s, o):
        d = np.abs(o) - 3.6
        z = -0.02 - 0.05 * ss(d / 0.5) - 0.28 * np.exp(-((d - 2.9) / 0.8) ** 2) + 0.05 * V.nz(s, o, 0.6) * ss(d / 1.2) + 0.9 * ss((d - 5) / 20) * (1 + 0.6 * V.nz(s, o, 0.06))
        return z
    for s0, s1 in ((-20, BR0), (BR1, 260)):
        for sg in (-1, 1):
            strip("r_shoulder", sg * 3.58, sg * 5.45, s0, s1, m["gravel"], 6, 0.6, f=lambda s, o: bank(s, o) + 0.012, parent=r)
            strip("r_bank", sg * 5.3, sg * 34, s0, s1, m["grass"], 26, 1.2, f=bank, parent=r)
    strip("r_river", -40, 40, BR0 - 3, BR1 + 3, m["water"], 8, 2.0, z=-3.2, parent=r)
    tufts = D.tuft(rng, m["blade"], 34, 0.42, 0.55)
    sp = []
    for _ in range(5200):
        s, o = rng.uniform(-15, 200), rng.choice((-1, 1)) * (5.3 + 9 * rng.random() ** 1.7)
        if BR0 - 1 < s < BR1 + 1 or (abs(s - GIRL) < 1.0 and 0 < o < 6.0):
            continue
        x, y = at(s, o)
        sp.append((float(x), float(y), float(bank(np.array([s]), np.array([o]))[0]) - 0.02, rng.uniform(0.6, 1.5), rng.uniform(0, 6.28)))
    W.scatter("r_tufts", tufts, sp).parent = r
    T_ = [D.tree_mesh(rng, m["bark"], m["moss"]) for _ in range(6)]
    n = 0
    while n < 120:
        s, o = rng.uniform(-12, 225), rng.choice((-1, 1)) * (9.0 + 17 * rng.random() ** 1.4)
        if BR0 - 4 < s < BR1 + 4:
            continue
        x, y = at(s, o)
        D.put(rng.choice(T_), float(x), float(y), 0.1, rng.uniform(0.8, 1.35), rng.uniform(0, 6.28)).parent = r
        n += 1
    amber, _ = V.emit("r_reflex", (1.0, 0.42, 0.06), 1.4)       # posts with reflectors round the outside of the bend
    for k in range(13):
        s = 50 + 5.0 * k
        if abs(s - GIRL) < 2.2:
            continue
        x, y = at(s, 5.75)
        p = D.loft("r_post", [[(C(a) * 0.055, S(a) * 0.055, z) for a in [2 * PI * i / 12 for i in range(12)]] for z in (-0.3, 0.86, 0.90)], m["white"], r)
        p.location = (float(x), float(y), 0)
        q = D.loft("r_glint", [[(C(a) * 0.036, dy, S(a) * 0.036) for a in [2 * PI * i / 14 for i in range(14)]] for dy in (0.0, -0.012)], amber, r)
        q.location, q.rotation_euler = (float(x), float(y) - 0.060, 0.76), (0, 0, -float(path(s)[2]))
    # the bridge: posts and two rails, and a piece on the right that is not there any more
    for sg in (-1, 1):
        ss_ = [BR0 + 2.0 * k for k in range(13)]
        for s in ss_:
            if sg > 0 and GAP[0] < s < GAP[1]:
                continue
            x, y = at(s, sg * 4.05)
            BI.slabs("r_bpost", [(Matrix.Translation((float(x), float(y), 0.35)) @ Matrix.Rotation(-float(path(s)[2]), 4, "Z"), (0.16, 0.20, 1.5))], m["rail"], r)
        for z in (0.46, 0.86):
            segs = ((BR0, BR1),) if sg < 0 else ((BR0, GAP[0]), (GAP[1], BR1))
            for a, b in segs:
                pts = [Vector((*[float(q) for q in at(s, sg * 4.05)], z)) for s in np.linspace(a, b, 8)]
                if sg > 0:                                      # bent out over the water where it broke
                    i, j = (-1, -2) if b < BR1 else (0, 1)
                    pts[i] = Vector((*[float(q) for q in at(b if b < BR1 else a, 4.65)], z - 0.16 - 0.1 * (z > 0.6)))
                D.tube("r_brail", pts, 0.055, m["rail"], r)
    strip("r_deck", -4.3, -3.5, BR0 - 0.5, BR1 + 0.5, m["stone"], 2, 1.0, z=0.10, parent=r), strip("r_deck", 3.5, 4.3, BR0 - 0.5, BR1 + 0.5, m["stone"], 2, 1.0, z=0.10, parent=r)
    return r


# ---------------------------------------------------------------- the rain
def cone(P, ambient=0.03):
    """How much headlight falls on points in the air."""
    k = np.full(len(P), ambient)
    for L in LAMPS:
        v = P - np.array(L)
        y = np.maximum(v[:, 1], 0.05)
        q = (v[:, 0] ** 2 + (v[:, 2] + 0.05 * y) ** 2) / y ** 2
        k += np.where(v[:, 1] > 0, np.exp(-q / 0.13) * 1.1 / (1 + (y / 7.0) ** 2), 0)
    return k


class Rain:
    BOX = np.array((15.0, 26.0, 7.0))

    def __init__(self, n=5200, splash=1500):
        r = np.random.default_rng(5)
        self.p, self.n, self.sp = r.random((n, 3)) * self.BOX, n, splash
        N = n + splash
        me = bpy.data.meshes.new("rain")
        me.from_pydata([(0, 0, -99)] * (4 * N), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(N)])
        self.at = me.attributes.new("lit", "FLOAT", "POINT")
        m = bpy.data.materials.new("rain")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        a, em, tr, ad, mu, o = (nt.nodes.new(q) for q in ("ShaderNodeAttribute", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeMath", "ShaderNodeOutputMaterial"))
        a.attribute_name, mu.operation = "lit", "MULTIPLY"
        em.inputs["Color"].default_value = (0.78, 0.92, 1.0, 1)
        nt.links.new(a.outputs["Fac"], mu.inputs[0]), nt.links.new(mu.outputs[0], em.inputs["Strength"])
        nt.links.new(tr.outputs[0], ad.inputs[0]), nt.links.new(em.outputs[0], ad.inputs[1]), nt.links.new(ad.outputs[0], o.inputs["Surface"])
        self.k = mu.inputs[1]
        me.materials.append(m)
        self.o = bpy.data.objects.new("rain", me)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = self.o.visible_transmission = False
        bpy.context.scene.collection.objects.link(self.o)
        self.me = me

    def pose(self, cam, fwd, t, gone, speed, k=1.0, ambient=0.03, inside=True, ground=0.0):
        """gone: metres driven so far; speed: m/s now. inside: no rain in the car."""
        cam = np.array(cam)
        vel = np.array((0.5, -speed, -8.5))
        c = cam + np.array(fwd) * 9.0 - self.BOX / 2
        c[2] = ground
        P = (self.p + np.array((0.5 * t, -gone, -8.5 * t)) - c) % self.BOX + c
        d = vel / np.linalg.norm(vel)
        L = np.linalg.norm(vel) / 34
        v = P - cam
        r = np.linalg.norm(v, axis=1)
        side = np.cross(np.broadcast_to(d, v.shape), v)
        side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9
        lit = cone(P, ambient)
        w = np.maximum(0.0009, 0.00036 * r)
        bad = r < 0.6
        if inside:
            bad |= (np.abs(P[:, 0]) < 0.95) & (P[:, 1] > -2.6) & (P[:, 1] < 2.6) & (P[:, 2] < 1.62)
            bad |= (r < 1.9)
        lit = np.where(bad, 0, lit) * np.clip((r - 0.5) / 1.2, 0, 1)
        a, b = P - d * L / 2, P + d * L / 2
        Q = np.stack([a - side * w[:, None], a + side * w[:, None], b + side * w[:, None], b - side * w[:, None]], 1)
        i_ = np.arange(self.sp)                                 # drops that burst on the road: two thin sprays that rise and fall
        LIFE = 0.17
        cy = np.floor((t + LIFE * ((i_ * 0.618) % 1)) / LIFE)
        age = ((t + LIFE * ((i_ * 0.618) % 1)) / LIFE) - cy
        rnd = lambda k: np.modf(np.abs(np.sin(i_ * 12.9898 + cy * 78.233 + k * 37.719)) * 43758.5453)[0]    # noqa: E731
        X = np.stack([rnd(1) * 12 - 6, cam[1] + np.sign(fwd[1] or 1) * (2.0 + 20 * rnd(2) ** 1.6) - speed * age * LIFE, np.full(self.sp, ground + 0.012)], 1)
        s2 = np.cross(X - cam, (0, 0, 1.0))
        s2 /= np.linalg.norm(s2, axis=1)[:, None]
        rr = np.linalg.norm(X - cam, axis=1)
        sg = np.where(i_ % 2, 1.0, -1.0)[:, None]
        up = np.array((0, 0, 1.0))
        dr = up * (0.75 - 0.5 * age[:, None]) + s2 * sg * (0.35 + 0.5 * rnd(3)[:, None])
        h = (0.016 + 0.034 * rnd(4))[:, None] * np.sin(PI * np.clip(age, 0.05, 1))[:, None]
        ww = np.maximum(0.0014, 0.00042 * rr)[:, None]
        A0, B0 = X + dr * h * 0.5, X + dr * h * 1.6
        nn = np.cross(dr, X - cam)
        nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
        Q2 = np.stack([A0 - nn * ww, A0 + nn * ww, B0 + nn * ww * 0.5, B0 - nn * ww * 0.5], 1)
        l2 = cone(X, ambient) * 1.1 * (1 - age ** 2)
        if inside:
            l2 = np.where((np.abs(X[:, 0]) < 1.0) & (X[:, 1] < 2.7) & (X[:, 1] > -2.6), 0, l2)
        self.me.vertices.foreach_set("co", np.concatenate([Q, Q2]).astype(np.float32).ravel())
        self.at.data.foreach_set("value", np.repeat(np.concatenate([lit, l2]), 4).astype(np.float32))
        self.me.update()
        self.k.default_value = k


# ---------------------------------------------------------------- drops on glass and the wipers
WB, WT = Vector((0, 0.865, 0.985)), Vector((0, 0.500, 1.425))      # foot and head of the windshield
WUP = (WT - WB).normalized()
WN = Vector((0, -WUP.z, WUP.y)) * -1                                # outwards (+Y, up)
PIV = ((-0.50, 0.0), (0.08, 0.0))
RAD, PER, TH0, TH1 = (0.13, 0.46), 1.55, math.radians(4), math.radians(112)


def wiper(t):
    return TH0 + (TH1 - TH0) * (0.5 - 0.5 * math.cos(2 * PI * t / PER))


def glassmat():
    m = bpy.data.materials.new("c_drop")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    rf, gl, mx, fr, o = (nt.nodes.new(q) for q in ("ShaderNodeBsdfRefraction", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeFresnel", "ShaderNodeOutputMaterial"))
    rf.inputs["IOR"].default_value, rf.inputs["Roughness"].default_value, gl.inputs["Roughness"].default_value = 1.33, 0.02, 0.05
    rf.inputs["Color"].default_value = gl.inputs["Color"].default_value = (1, 1, 1, 1)
    nt.links.new(fr.outputs[0], mx.inputs["Fac"]), nt.links.new(rf.outputs[0], mx.inputs[1]), nt.links.new(gl.outputs[0], mx.inputs[2]), nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m


class Drops:
    """Little domes of water on a pane. u, v: metres across and up from the pane's foot."""
    RI, SG = 4, 10

    def __init__(self, name, n, w, h, frame, m, seed=1, size=(0.0010, 0.0036)):
        r = self.r = np.random.default_rng(seed)
        self.n, self.frame, self.h = n, frame, h
        self.u, self.v = r.uniform(-w / 2, w / 2, n), r.uniform(0, h, n)
        self.s = size[0] + (size[1] - size[0]) * r.random(n) ** 2.6
        self.ph, self.sl = r.uniform(0.03, 1.15, n), np.where(r.random(n) < 0.10, r.uniform(0.02, 0.07, n), 0)
        a = 2 * PI * np.arange(self.SG) / self.SG
        rows = [(1.0, 0.0), (0.86, 0.30), (0.56, 0.52), (0.22, 0.62)]
        self.base = np.array([(rr * C(q), rr * S(q), z) for rr, z in rows for q in a] + [(0, 0, 0.64)])
        k = len(self.base)
        f = [(j * self.SG + i, j * self.SG + (i + 1) % self.SG, (j + 1) * self.SG + (i + 1) % self.SG, (j + 1) * self.SG + i) for j in range(self.RI - 1) for i in range(self.SG)]
        f += [((self.RI - 1) * self.SG + i, (self.RI - 1) * self.SG + (i + 1) % self.SG, k - 1) for i in range(self.SG)]
        if frame[1].cross(frame[2]).dot(frame[3]) < 0:
            f = [q[::-1] for q in f]
        me = bpy.data.meshes.new(name)
        me.from_pydata([(0, 0, 0)] * (k * n), [], [tuple(q + k * j for q in g) for j in range(n) for g in f])
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(m)
        self.me = me
        self.o = bpy.data.objects.new(name, me)
        self.o.visible_shadow = self.o.visible_diffuse = self.o.visible_glossy = False
        bpy.context.scene.collection.objects.link(self.o)

    def pose(self, t, wipe=True, run=1.0):
        v = (self.v - self.sl * run * t) % self.h if run else self.v
        sz = self.s.copy()
        long = 1 + 1.6 * (self.sl > 0)
        if wipe:
            age = np.full(self.n, 9.0)
            for px, pz in PIV:
                a, r = np.arctan2(v - pz, self.u - px), np.hypot(self.u - px, v - pz)
                q = (a - TH0) / (TH1 - TH0)
                ok = (q > 0) & (q < 1) & (r > RAD[0]) & (r < RAD[1])
                t1 = PER / (2 * PI) * np.arccos(np.clip(1 - 2 * q, -1, 1))
                p = t % PER
                last = np.where(p >= PER - t1, p - (PER - t1), np.where(p >= t1, p - t1, p + t1))
                age = np.where(ok, np.minimum(age, last), age)
            sz = sz * np.clip((age - self.ph) / 0.07, 0, 1) * np.where(age < 8, 0.85, 1.0)
        P = self.base[None] * sz[:, None, None]
        P = P * np.stack([np.ones(self.n), long, np.ones(self.n)], 1)[:, None, :]
        P = P + np.stack([self.u, v, np.zeros(self.n)], 1)[:, None, :]
        o, x, y, z = (np.array(q) for q in self.frame)
        self.me.vertices.foreach_set("co", (o + P[..., :1] * x + P[..., 1:2] * y + P[..., 2:3] * z).astype(np.float32).ravel())
        self.me.update()


# ---------------------------------------------------------------- the car
def _metal(m, k=1.0, r=None):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = k
    if r is not None:
        b.inputs["Roughness"].default_value = r
    return m


def text(name, body, size, m, at_, rot, parent, deep=0.0004, font=FONT):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, deep, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.materials.append(m)
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler, o.parent = at_, rot, parent
    bpy.context.scene.collection.objects.link(o)
    return o


def disc(name, r, m, parent, z0=0.0, z1=0.002, n=48):
    return D.loft(name, [[(C(a) * r, S(a) * r, z) for a in [2 * PI * i / n for i in range(n)]] for z in (z0, z1)], m, parent)


def sheet(name, f, nx, ny, m, parent, thick=0.0):
    o = grid(name, nx, ny, f, m)
    o.parent = parent
    if thick:
        o.modifiers.new("t", "SOLIDIFY").thickness = thick
    return o


class Car:
    def __init__(self, sc):
        self.root = r = H.empty("car")
        P = dict(paint=_metal(D.mat("c_paint", (0.012, 0.040, 0.038), 0.16, (0.010, 0.034, 0.032), 3), 0.0), dash=D.mat("c_dash", (0.030, 0.092, 0.088), 0.26, (0.026, 0.080, 0.076), 3), cream=D.mat("c_cream", (0.52, 0.46, 0.35), 0.38, (0.46, 0.40, 0.30), 6),
                 chrome=_metal(D.mat("c_chrome", (0.62, 0.62, 0.60), 0.13, (0.55, 0.55, 0.54), 6), 1.0), rubber=D.mat("c_rubber", (0.010, 0.010, 0.010), 0.65), leather=D.mat("c_leather", (0.150, 0.034, 0.028), 0.42, (0.095, 0.022, 0.019), 22, 0.35),
                 lining=D.mat("c_lining", (0.20, 0.18, 0.145), 0.95, (0.165, 0.148, 0.118), 60, 0.3), dark=D.mat("c_dark", (0.006, 0.006, 0.007), 0.9), dial=D.mat("c_dial", (0.012, 0.018, 0.017), 0.6))
        for k in ("paint", "dash", "cream"):
            q = P[k].node_tree.nodes["Principled BSDF"].inputs
            q["Specular IOR Level"].default_value, q["Coat Weight"].default_value, q["Coat Roughness"].default_value = 0.5, 0.6, 0.06
        self.m = P
        glow, self.glow = V.emit("c_glow", (1.0, 0.46, 0.10), 1.6)
        face, self.face = V.emit("c_face", (0.75, 0.30, 0.05), 0.045)
        red, _ = V.emit("c_needle", (1.0, 0.13, 0.03), 1.8)
        # ---- dashboard
        prof = [(0.875, 0.965), (0.80, 0.994), (0.70, 1.002), (0.61, 1.000), (0.560, 0.985), (0.540, 0.955), (0.536, 0.915), (0.542, 0.860), (0.560, 0.810), (0.600, 0.765), (0.66, 0.74), (0.74, 0.735)]
        ys, zs = np.array([p[0] for p in prof]), np.array([p[1] for p in prof])
        q = np.arange(len(prof))
        sheet("c_dashb", lambda u, v: ((u * 2 - 1) * 0.71, np.interp(v * (len(prof) - 1), q, ys) + 0.03 * (u * 2 - 1) ** 4, np.interp(v * (len(prof) - 1), q, zs)), 30, 60, P["dash"], r)
        D.tube("c_trim", [Vector((x, 0.531 + 0.03 * (x / 0.71) ** 4, 0.862)) for x in np.linspace(-0.70, 0.70, 9)], 0.0055, P["chrome"], r)
        D.tube("c_trim", [Vector((x, 0.553 + 0.03 * (x / 0.71) ** 4, 0.984)) for x in np.linspace(-0.70, 0.70, 9)], 0.0035, P["chrome"], r)
        R = Matrix.Rotation(math.radians(80), 4, "X")            # dials look back at the driver and a little up

        def dial(name, x, z, rad, parent=r):
            e = H.empty(name, parent)
            e.matrix_local = Matrix.Translation((x, 0.531, z)) @ R
            disc("c_back", rad, P["dial"], e, 0.0, 0.004)
            disc("c_lit", rad * 0.93, face, e, 0.004, 0.0045)
            B.torus("c_bezel", rad * 1.03, 0.0052, 0.006, P["chrome"], e, 1.0)
            return e
        sp = dial("c_speed", -0.36, 0.917, 0.066)
        for k in range(21):
            a = math.radians(215 - 250 * k / 20)
            r0, r1 = (0.046, 0.058) if k % 2 == 0 else (0.051, 0.058)
            D.tube("c_tick", [Vector((C(a) * r0, S(a) * r0, 0.0055)), Vector((C(a) * r1, S(a) * r1, 0.0055))], 0.0007 if k % 2 else 0.0011, glow, sp)
            if k % 4 == 0:
                text("c_num", str(5 * k), 0.0135, glow, (C(a) * 0.036, S(a) * 0.036, 0.0055), (0, 0, 0), sp)
        self.needle = H.empty("c_needle", sp, (0, 0, 0.0075))
        D.tube("c_need", [Vector((-0.012, 0, 0)), Vector((0.050, 0, 0))], 0.0011, red, self.needle), disc("c_hub", 0.006, P["chrome"], self.needle, -0.002, 0.003, 20)
        ck = self.clock = dial("c_clock", 0.215, 0.917, 0.040)   # it stopped at twenty to twelve
        for k in range(12):
            a = 2 * PI * k / 12
            D.tube("c_tick", [Vector((C(a) * 0.0305, S(a) * 0.0305, 0.0055)), Vector((C(a) * 0.0355, S(a) * 0.0355, 0.0055))], 0.0009 if k % 3 else 0.0014, glow, ck)
        for k, s_ in enumerate(("12", "3", "6", "9")):
            a = PI / 2 - k * PI / 2
            text("c_num", s_, 0.0098, glow, (C(a) * 0.0235, S(a) * 0.0235, 0.0055), (0, 0, 0), ck)
        hh, mm = math.radians(90 - (11 + 40 / 60) * 30), math.radians(90 - 40 * 6)
        D.tube("c_hand", [Vector((0, 0, 0.0072)), Vector((C(hh) * 0.0165, S(hh) * 0.0165, 0.0072))], 0.0013, glow, ck)
        D.tube("c_hand", [Vector((0, 0, 0.0080)), Vector((C(mm) * 0.0275, S(mm) * 0.0275, 0.0080))], 0.0010, glow, ck)
        disc("c_hub", 0.0028, P["chrome"], ck, 0.006, 0.0095, 16)
        ra = H.empty("c_radio", r)                                # the radio, tuned to nothing
        ra.matrix_local = Matrix.Translation((-0.02, 0.531, 0.915)) @ R
        for a, b, z0, z1, q_ in ((0.088, 0.024, 0.0, 0.004, P["dial"]), (0.082, 0.018, 0.004, 0.0045, face)):
            D.loft("c_band", [[(x * a, y * b, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (z0, z1)], q_, ra)
        D.tube("c_trimr", [Vector((x, y, 0.004)) for x, y in ((-0.09, -0.026), (0.09, -0.026), (0.09, 0.026), (-0.09, 0.026), (-0.09, -0.026), (0.0, -0.026))][:5], 0.003, P["chrome"], ra)
        for k in range(23):
            x = -0.072 + 0.144 * k / 22
            D.tube("c_tick", [Vector((x, 0.004, 0.0055)), Vector((x, 0.011 if k % 2 else 0.015, 0.0055))], 0.0006, glow, ra)
        for k, s_ in enumerate(("55", "70", "90", "110", "140", "160")):
            text("c_num", s_, 0.0085, glow, (-0.066 + 0.0264 * k, -0.0065, 0.0055), (0, 0, 0), ra)
        self.tune = D.tube("c_point", [Vector((0, -0.016, 0.007)), Vector((0, 0.016, 0.007))], 0.0009, red, ra)
        for s_ in (-1, 1):
            k = H.empty("c_knob", ra, (s_ * 0.112, 0, 0))
            for rr, z0, z1, q_ in ((0.0165, 0, 0.016, P["cream"]), (0.0175, 0, 0.005, P["chrome"]), (0.010, 0.016, 0.019, P["chrome"])):
                disc("c_knobd", rr, q_, k, z0, z1, 28)
        # ---- the wheel nobody seems to hold
        w = self.wheel = H.empty("c_wheel", r)
        ax = Vector((0, -0.885, 0.466)).normalized()
        xv = Vector((1, 0, 0))
        self.wm = Matrix.Translation((-0.36, 0.335, 0.925)) @ Matrix((xv, ax.cross(xv), ax)).transposed().to_4x4()
        w.matrix_local = self.wm
        B.torus("c_rim", 0.200, 0.0105, 0.0, P["cream"], w, 1.0), B.torus("c_horn", 0.108, 0.0042, -0.006, P["chrome"], w, 1.0)
        for a in (math.radians(8), math.radians(172), math.radians(270)):
            D.tube("c_spoke", [Vector((C(a) * 0.026, S(a) * 0.026, -0.030)), Vector((C(a) * 0.11, S(a) * 0.11, -0.012)), Vector((C(a) * 0.196, S(a) * 0.196, 0))], 0.0072, P["cream"], w)
        disc("c_boss", 0.034, P["cream"], w, -0.050, -0.012, 40), disc("c_bossc", 0.021, P["chrome"], w, -0.012, -0.007, 32)
        D.tube("c_column", [Vector((0, 0, -0.04)), Vector((0, 0, -0.30))], 0.026, P["dash"], w)
        # ---- frame of the windshield, roof, doors
        top = [Vector((x, WT.y - 0.05 * (x / 0.66) ** 2, WT.z - 0.012 * (x / 0.66) ** 2)) for x in np.linspace(-0.655, 0.655, 11)]
        D.tube("c_header", [p + Vector((0, -0.012, 0.018)) for p in top], 0.030, P["lining"], r)
        for s_ in (-1, 1):
            D.tube("c_apillar", [Vector((s_ * 0.735, 0.90, 0.95)), Vector((s_ * 0.700, 0.72, 1.18)), Vector((s_ * 0.665, 0.475, 1.418))], 0.030, P["dash"], r)
            D.tube("c_siderail", [Vector((s_ * 0.665, 0.475, 1.418)), Vector((s_ * 0.665, 0.0, 1.440)), Vector((s_ * 0.665, -0.50, 1.425))], 0.028, P["lining"], r)
            D.tube("c_bpillar", [Vector((s_ * 0.715, -0.455, 0.90)), Vector((s_ * 0.700, -0.47, 1.18)), Vector((s_ * 0.665, -0.50, 1.44))], 0.034, P["lining"], r)
            D.tube("c_sill", [Vector((s_ * 0.722, 0.86, 0.978)), Vector((s_ * 0.722, 0.2, 0.978)), Vector((s_ * 0.722, -0.50, 0.978))], 0.021, P["dash"], r)
            D.tube("c_vent", [Vector((s_ * 0.715, 0.52, 0.99)), Vector((s_ * 0.682, 0.47, 1.41))], 0.0075, P["chrome"], r)
            sheet("c_door", lambda u, v, s_=s_: (s_ * (0.705 - 0.030 * np.exp(-((v - 0.52) / 0.05) ** 2)), -0.60 + 1.45 * u, 0.20 + 0.785 * v), 6, 60, P["leather"], r)
            sheet("c_doortop", lambda u, v, s_=s_: (s_ * (0.7035 - 0.004 * S(3.1)), -0.60 + 1.45 * u, 0.74 + 0.245 * v), 3, 8, P["dash"], r)
            D.tube("c_doortrim", [Vector((s_ * 0.700, y, 0.742)) for y in (-0.58, 0.1, 0.80)], 0.0055, P["chrome"], r)
        e = H.empty("c_crank", r, (0.694, 0.16, 0.690))
        D.tube("c_cranka", [Vector((0, 0, 0)), Vector((-0.022, 0, 0))], 0.012, P["chrome"], e), D.tube("c_crankb", [Vector((-0.022, 0, 0)), Vector((-0.026, -0.03, 0.045)), Vector((-0.026, -0.052, 0.080))], 0.0062, P["chrome"], e)
        D.tube("c_crankk", [Vector((-0.026, -0.052, 0.080)), Vector((-0.052, -0.052, 0.080))], 0.0105, P["cream"], e)
        sheet("c_roof", lambda u, v: ((u * 2 - 1) * 0.675, 0.475 - 2.0 * v, 1.445 - 0.030 * np.abs(u * 2 - 1) ** 3 + 0.004 * np.sin(v * 40)), 16, 30, P["lining"], r)
        sheet("c_floor", lambda u, v: ((u * 2 - 1) * 0.74, 0.74 - 2.4 * v, 0.20 + 0 * u), 2, 2, P["dark"], r), sheet("c_fire", lambda u, v: ((u * 2 - 1) * 0.74, 0.745 + 0.09 * v, 0.20 + 0.78 * v), 2, 2, P["dark"], r)
        sheet("c_rear", lambda u, v: ((u * 2 - 1) * 0.74, -1.50 + 0 * u, 0.2 + 1.3 * v), 2, 2, P["dark"], r)
        for s_ in (-1, 1):
            sheet("c_quarter", lambda u, v, s_=s_: (s_ * 0.70, -1.52 + 1.04 * u, 0.2 + 1.26 * v), 2, 2, P["dark"], r)
        # ---- one long red bench
        pl = lambda x: 0.010 * np.abs(np.sin(x * 34)) ** 0.5    # noqa: E731
        q2 = np.array([(0.26, 0.30), (0.275, 0.42), (0.245, 0.500), (0.16, 0.523), (0.0, 0.505), (-0.20, 0.480), (-0.285, 0.475)])
        sheet("c_bench", lambda u, v: ((u * 2 - 1) * 0.68, np.interp(v * 6, range(7), q2[:, 0]), np.interp(v * 6, range(7), q2[:, 1]) + pl((u * 2 - 1) * 0.68) * (np.abs(v - 0.62) < 0.36)), 180, 40, P["leather"], r)
        q3 = np.array([(-0.275, 0.46), (-0.300, 0.62), (-0.345, 0.82), (-0.385, 0.955), (-0.425, 0.992), (-0.475, 0.975), (-0.50, 0.90), (-0.50, 0.3)])
        sheet("c_backrest", lambda u, v: ((u * 2 - 1) * 0.68, np.interp(v * 7, range(8), q3[:, 0]) + pl((u * 2 - 1) * 0.68) * (v < 0.40), np.interp(v * 7, range(8), q3[:, 1])), 180, 46, P["leather"], r)
        # ---- mirror
        D.tube("c_marm", [Vector((0, 0.500, 1.408)), Vector((0, 0.455, 1.372))], 0.006, P["chrome"], r)
        mi = H.empty("c_mirror", r)
        mi.matrix_local = Matrix.Translation((0.0, 0.440, 1.355)) @ Matrix.Rotation(math.radians(14), 4, "Z")
        for k, q_ in ((0, P["chrome"]), (1, P["dark"])):
            D.loft("c_mirrorb", [[(x * (0.098 - 0.005 * k), y - 0.003 * k, z * (0.029 - 0.004 * k)) for x, z in [(math.copysign(abs(C(a)) ** 0.45, C(a)), math.copysign(abs(S(a)) ** 0.6, S(a))) for a in [2 * PI * i / 40 for i in range(40)]]] for y in (0.010, -0.004)], q_, mi)
        # ---- hood
        def hood(u, v):
            x, y = (u * 2 - 1) * 0.84, 0.90 + 1.52 * v
            a = np.abs(x) / 0.84
            z = 0.955 - 0.045 * v ** 2 - 0.16 * v ** 9 + 0.020 * np.exp(-(x / 0.05) ** 2) - 0.030 * np.exp(-((a - 0.62) / 0.12) ** 2) + 0.020 * np.exp(-((a - 0.80) / 0.13) ** 2) - 0.16 * ss((a - 0.88) / 0.12)
            return x * (1 - 0.05 * v), y, z
        sheet("c_hood", hood, 60, 40, P["paint"], r)
        D.tube("c_hoodtrim", [Vector((0, y, 0.955 + 0.026 - 0.045 * ((y - 0.9) / 1.52) ** 2 - 0.16 * ((y - 0.9) / 1.52) ** 9)) for y in np.linspace(0.92, 2.20, 12)], 0.006, P["chrome"], r)
        D.loft("c_mascot", [[(C(a) * w_, y, 0.965 + h_ + S(a) * w_ * 0.8) for a in [2 * PI * i / 16 for i in range(16)]] for y, w_, h_ in ((2.02, 0.004, 0.012), (2.08, 0.014, 0.014), (2.16, 0.017, 0.014), (2.24, 0.010, 0.012), (2.29, 0.003, 0.008))], P["chrome"], r)
        # ---- wipers, outside on the glass
        self.wip = []
        for px, pz in PIV:
            e = H.empty("c_wiper", r)
            D.tube("c_warm", [Vector((0, 0, -0.012)), Vector((0.30, 0, -0.014))], 0.0036, P["chrome"], e), D.tube("c_wblade", [Vector((RAD[0], 0, -0.006)), Vector((RAD[1], 0, -0.006))], 0.0042, P["rubber"], e)
            self.wip.append((e, WB + Vector((px, 0, 0)) + WUP * pz))
        # ---- light in here
        self.li = {}
        for n, kind, at_, to, size, col in (("dashl", "AREA", (-0.30, 0.44, 0.93), (-0.30, -0.5, 1.02), 0.16, (1.0, 0.52, 0.18)), ("dashr", "AREA", (0.10, 0.47, 0.90), (0.42, -0.25, 0.86), 0.20, (1.0, 0.50, 0.17)),
                                            ("window", "AREA", (1.25, 0.28, 1.42), (0.35, -0.06, 1.02), 0.62, (0.50, 0.78, 1.0)), ("front", "AREA", (0.30, 1.25, 1.50), (0.30, -0.1, 0.95), 0.7, (0.62, 0.84, 1.0))):
            l_ = bpy.data.lights.new("c_" + n, kind)
            l_.size, l_.color, l_.energy = size, col, 0
            o = bpy.data.objects.new("c_" + n, l_)
            o.matrix_world = Matrix.Translation(at_) @ (Vector(to) - Vector(at_)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            o.visible_camera = o.visible_glossy = o.visible_transmission = False
            sc.collection.objects.link(o)
            self.li[n] = l_
        self.head = []
        for L in LAMPS:
            l_ = bpy.data.lights.new("c_head", "SPOT")
            l_.spot_size, l_.spot_blend, l_.shadow_soft_size, l_.color = math.radians(74), 0.85, 0.06, (1.0, 0.90, 0.70)
            o = bpy.data.objects.new("c_head", l_)
            o.matrix_world = Matrix.Translation(L) @ Vector((0.0, 1, -0.045)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            sc.collection.objects.link(o)
            self.head.append(l_)
        l_ = self.pool = bpy.data.lights.new("c_pool", "SPOT")    # what the lamps leave on the wet road
        l_.spot_size, l_.spot_blend, l_.shadow_soft_size, l_.color = math.radians(58), 1.0, 0.5, (1.0, 0.90, 0.72)
        o = bpy.data.objects.new("c_pool", l_)
        o.matrix_world = Matrix.Translation((0, 2.6, 3.4)) @ Vector((0.02, 1, -0.30)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        o.visible_glossy = False
        sc.collection.objects.link(o)
        dm = glassmat()
        X = Vector((1, 0, 0))
        self.front = Drops("c_dropsf", 1500, 1.30, 0.55, (WB + WN * 0.002, X, WUP, WN), dm, 3)
        self.side = Drops("c_dropss", 1100, 1.00, 0.43, (Vector((0.722, 0.02, 0.985)), Vector((0, 1, 0)), Vector((-0.09, 0, 1)).normalized(), Vector((1, 0, 0.09)).normalized()), dm, 9, (0.0009, 0.0040))
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        self.all = [o for o in fam(r) if o.type != "EMPTY"] + [self.front.o, self.side.o]
        self.on = True

    def show(self, on):
        if on != self.on:
            for o in self.all:
                o.hide_render = not on
            self.on = on

    def pose(self, t, steer=0.0, mph=30.0, wipe=True, tune=0.0):
        self.wheel.matrix_local = self.wm @ Matrix.Rotation(steer, 4, "Z")
        self.needle.rotation_euler.z = math.radians(215 - 250 * min(100, max(0, mph)) / 100)
        self.tune.location.x = tune
        a = wiper(t) if wipe else TH0
        F_ = Matrix((Vector((1, 0, 0)), WUP, -WN)).transposed().to_4x4()
        for e, p in self.wip:
            e.matrix_local = Matrix.Translation(p + WN * 0.003) @ F_ @ Matrix.Rotation(a, 4, "Z")
        if self.on:
            self.front.pose(t, wipe), self.side.pose(t, False)

"""The Boo Hag: a thin old shape in grey cloth, long hair hanging over her face, long hands. No gore, nobody's likeness.
Several still bodies (walking, crouched, climbing, leaning over you) share hands that reach with real elbows."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

import detail as D

A = 0.31                                   # upper arm and forearm length
HR = Vector((0.074, 0.092, 0.116))         # half sizes of the skull


def mats():
    sk = D.mat("g_skin", (0.150, 0.180, 0.195), 0.62, (0.095, 0.118, 0.132), 24, 0.5)
    cl = D.mat("g_cloth", (0.205, 0.225, 0.240), 0.98, (0.115, 0.130, 0.145), 9, 0.7, (0.0, 0.5, (0.050, 0.052, 0.050)))
    hr = D.mat("g_hair", (0.250, 0.265, 0.275), 0.55, (0.120, 0.130, 0.140), 40)
    ey = bpy.data.materials.new("g_eye")
    ey.use_nodes = True
    b = ey.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.40, 0.44, 0.44, 1), 0.10
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.70, 0.86, 0.90, 1), 0.55
    return dict(skin=sk, cloth=cl, hair=hr, eye=ey, dark=D.mat("g_dark", (0.004, 0.004, 0.005), 1.0))


def empty(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.location, e.parent = loc, parent
    bpy.context.scene.collection.objects.link(e)
    return e


def face(parent, m):
    """Sunken: deep dark sockets with two small wet eyes, hollow cheeks, a thin mouth a little open."""
    g = lambda x, z, cx, cz, sx, sz: math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)    # noqa: E731
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=150, v_segments=110, radius=1)
    lay = bm.loops.layers.color.new("dark")
    dk = {}
    for v in bm.verts:
        x, y, z = v.co
        k = 1 - 0.30 * max(0, -z) ** 1.5
        d = q = 0.0
        if y < 0.1:
            e2 = g(x, z, 0.37, 0.10, 0.19, 0.15) + g(x, z, -0.37, 0.10, 0.19, 0.15)
            d += -0.34 * e2 + 0.10 * (g(x, z, 0.36, 0.34, 0.26, 0.075) + g(x, z, -0.36, 0.34, 0.26, 0.075))
            d += 0.25 * g(x, z, 0, -0.17, 0.085, 0.10) + 0.15 * g(x, z, 0, 0.05, 0.060, 0.22) + 0.10 * (g(x, z, 0.52, -0.10, 0.16, 0.075) + g(x, z, -0.52, -0.10, 0.16, 0.075))
            d += -0.14 * (g(x, z, 0.48, -0.42, 0.15, 0.17) + g(x, z, -0.48, -0.42, 0.15, 0.17))
            mo = math.exp(-(x / 0.27) ** 4) * math.exp(-((z + 0.52 - 0.10 * x * x) / 0.040) ** 2)
            d += -0.20 * mo + 0.05 * math.exp(-(x / 0.27) ** 4) * (math.exp(-((z + 0.43) / 0.04) ** 2) + math.exp(-((z + 0.61) / 0.045) ** 2)) + 0.09 * g(x, z, 0, -0.82, 0.20, 0.13)
            d += 0.012 * math.sin(z * 60 + 5 * x) * math.exp(-(x / 0.5) ** 2) * (z > 0.35) + 0.010 * math.sin(x * 70) * math.exp(-((z + 0.47) / 0.10) ** 2)
            q = min(1, 0.93 * e2 ** 0.8 + 0.97 * mo + 0.35 * (g(x, z, 0.48, -0.42, 0.18, 0.2) + g(x, z, -0.48, -0.42, 0.18, 0.2)))
        dk[v] = q
        v.co = (x * k * (1 + d * 0.25) * HR.x, (y * k - d) * HR.y if y < 0.1 else y * HR.y, z * HR.z)
    for f in bm.faces:
        for lp in f.loops:
            c = 1 - dk[lp.vert]
            lp[lay] = (c, c, c, 1)
    sk = m["skin"].copy()
    nt, bs = sk.node_tree, sk.node_tree.nodes["Principled BSDF"]
    src = bs.inputs["Base Color"].links[0].from_socket
    vc, mu = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
    vc.layer_name, mu.data_type, mu.blend_type = "dark", "RGBA", "MULTIPLY"
    mu.inputs["Factor"].default_value = 1.0
    nt.links.new(src, mu.inputs["A"]), nt.links.new(vc.outputs["Color"], mu.inputs["B"]), nt.links.new(mu.outputs["Result"], bs.inputs["Base Color"])
    D.obj("g_face", bm, sk, parent)
    eyes = []
    for s in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.0068, location=(s * 0.0265, -0.0585, 0.0120))
        o = bpy.context.object
        o.name, o.parent = "g_eyeball", parent
        o.data.materials.append(m["eye"])
        eyes.append(o)
    return eyes


def head(name, pitch, m, parent, n=1500, seed=1, part=0.0, length=(0.42, 0.72), floor=None, roll=0.0):
    """A head looking `pitch` degrees down (180 = upside down). The hair hangs the way the world pulls it.
    part: how much of the face the hair leaves free (0..1). Returns (empty at the neck joint, eyes)."""
    rng = random.Random(seed)
    e = empty(name, parent)
    R = Matrix.Rotation(math.radians(roll), 3, "Y") @ Matrix.Rotation(math.radians(pitch), 3, "X")
    c = R @ Vector((0, -0.018, 0.112))                         # skull centre from the top of the neck
    h = empty(name + "_f", e, c)
    h.rotation_euler = R.to_euler()
    eyes = face(h, m)
    Ri = R.transposed()
    bm = bmesh.new()
    k = 0
    while k < n:
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        if v.z < -0.25 or (v.y < -0.42 and v.z < 0.62) or (v.y < 0 and v.z < 0.0):
            continue
        k += 1
        cl_ = noise.noise(v * 3.2 + Vector((seed, 0, 0)))
        p = Vector((v.x * HR.x, v.y * HR.y, v.z * HR.z)) * 1.02
        d = (R @ v) * 0.45 + Vector((0, 0, -0.25))
        p = R @ p
        L, st = rng.uniform(*length) * (1 + 0.25 * cl_), 17
        path = [p.copy()]
        for j in range(st):
            u = j / st
            d = d.lerp(Vector((0.10 * noise.noise((v.x * 5, v.y * 5, u * 2 + seed)), 0.10 * noise.noise((v.x * 5 + 9, v.y * 5, u * 2)), -1)), 0.34).normalized()
            p = p + d * L / st
            q = Ri @ p
            w = Vector((q.x / HR.x, q.y / HR.y, q.z / HR.z))
            lim = 1.05 if w.y > -0.3 else 1.16
            if w.length < lim:
                w = w.normalized() * lim
                p = R @ Vector((w.x * HR.x, w.y * HR.y, w.z * HR.z))
            q = Ri @ p
            if part and q.y < -0.03 and q.z < 0.075:           # drawn aside from the face
                lim2 = part * 0.062
                if abs(q.x) < lim2:
                    q.x = math.copysign(lim2 + 0.012 * rng.random(), v.x if abs(v.x) > 0.02 else rng.uniform(-1, 1))
                    p = R @ q
            if floor is not None and p.z + c.z < floor:
                p.z = floor - c.z + 0.002 * rng.random()
            path.append(p.copy())
        if part:                                               # no strand may cross the open face
            loc = [Ri @ q for q in path]
            if any(b.y < -0.02 and b.z < 0.085 and (a.x * b.x < 0 or (b - a).length > 2.2 * L / st) for a, b in zip(loc, loc[1:])):
                continue
        s = Vector((-v.y, v.x, 0.3 * rng.uniform(-1, 1)))
        s = (R @ s).normalized() if s.length > 0.05 else Vector((1, 0, 0))
        prev = None
        for j, q in enumerate(path):
            w = s * 0.0021 * (1 - 0.75 * j / st)
            row = (bm.verts.new(q + c - w), bm.verts.new(q + c + w))
            if prev:
                bm.faces.new((prev[0], prev[1], row[1], row[0]))
            prev = row
    D.obj("g_hairo", bm, m["hair"], e)
    # a cap of hair under the strands so the scalp never shows
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=60, v_segments=40, radius=1.02)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.45 or (v.co.y < -0.46 and v.co.z < 0.60) or (v.co.y < -0.1 and v.co.z < 0)], context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * HR.x, v.co.y * HR.y, v.co.z * HR.z))
    D.obj("g_cap", bm, m["hair"], h)
    D.tube("g_neck", [Vector((0, 0.03, -0.09)), Vector((0, 0.012, 0)), c + R @ Vector((0, 0.03, -0.055))], 0.036, m["skin"], e)
    return e, eyes


def robe(name, m, parent, pts, rad, seed=1, lumps=(), folds=0.05, rag=0.06, n=132):
    """Cloth on a bent spine. pts: from the hem up; rad: (half width, half depth) at each point. lumps: knees and the like."""
    k_ = 60
    P = D.bez([Vector(p) for p in pts], k_)
    rows = []
    for j, c in enumerate(P):
        t = (P[min(k_, j + 1)] - P[max(0, j - 1)]).normalized()
        nn = t.cross(Vector((1, 0, 0))).normalized()
        nn = -nn if nn.y > 0 else nn                          # nn points to her front (-Y)
        u = j / k_ * (len(rad) - 1)
        i = min(int(u), len(rad) - 2)
        f = u - i
        f = f * f * (3 - 2 * f)
        w, d = rad[i][0] * (1 - f) + rad[i + 1][0] * f, rad[i][1] * (1 - f) + rad[i + 1][1] * f
        low = 1 - j / k_
        row = []
        for i in range(n):
            a = 2 * math.pi * i / n
            q = 1 + folds * (0.35 + low) * (math.sin(a * 12 + 2.2 * noise.noise((a, j * 0.05, seed))) * 0.6 + 1.2 * noise.noise((math.cos(a) * 2.2, math.sin(a) * 2.2, j * 0.055 + seed)))
            p = c + Vector((math.cos(a) * w * q, 0, 0)) + nn * math.sin(a) * d * q
            for lc, lr, lv in lumps:
                p += Vector(lv) * math.exp(-((p - Vector(lc)).length / lr) ** 2)
            if j < 3 and rag:                                  # a torn hem
                p -= t * rag * max(0, noise.noise((a * 5, seed, 2)) + 0.5 * noise.noise((a * 17, seed, 5))) * (3 - j) / 3
            row.append(tuple(p))
        rows.append(row)
    o = D.loft(name, rows, m, parent, cap=False)
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.006
    return o


class Arm:
    """Two bones and a long hand. reach(shoulder, wrist, elbow_hint, palm_dir) in world space."""

    def __init__(self, s, m):
        self.s = s
        self.u, self.f, self.h = empty("g_upper"), empty("g_fore"), empty("g_handr")
        rows = []
        for j in range(20):                                    # a wide torn sleeve
            k = j / 19
            r = (0.046 + 0.018 * k) * (1 if j > 2 else (0.45, 0.80, 0.95)[j])
            rows.append([(math.cos(a) * r * (1 + 0.10 * math.sin(5 * a + k * 6)), math.sin(a) * r * (1 + 0.10 * math.sin(5 * a + k * 6)), 0.03 - (A + 0.07) * k - (0.035 * abs(math.sin(a * 3.5)) if j == 19 else 0)) for a in [2 * math.pi * i / 44 for i in range(44)]])
        D.loft("g_sleeve", rows, m["cloth"], self.u, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
        for par, r0, r1 in ((self.u, 0.026, 0.021), (self.f, 0.024, 0.0155)):
            rs = []
            for j in range(24):
                k = j / 23
                r = r0 + (r1 - r0) * k + 0.004 * math.sin(math.pi * k) + 0.006 * math.exp(-(k / 0.07) ** 2)
                rs.append([(math.cos(a) * r, math.sin(a) * r * 0.88, 0.012 - (A + 0.016) * k) for a in [2 * math.pi * i / 26 for i in range(26)]])
            D.loft("g_arm", rs, m["skin"], par)
        # the hand: palm toward -Y, fingers down -Z
        rs = []
        for j in range(14):
            k = j / 13
            rs.append([(math.cos(a) * (0.017 + 0.019 * math.sin(math.pi * min(1, k * 0.72 + 0.12))), math.sin(a) * (0.012 - 0.002 * k), -0.092 * k) for a in [2 * math.pi * i / 28 for i in range(28)]])
        D.loft("g_palm", rs, m["skin"], self.h)
        nail = D.mat("g_nail", (0.21, 0.20, 0.165), 0.4, (0.13, 0.12, 0.10), 30)
        for q in range(4):
            x = -0.027 + 0.018 * q
            L = (0.100, 0.118, 0.112, 0.088)[q if s > 0 else 3 - q]
            sp = (q - 1.5) * 0.010
            p = [Vector((x, 0.002, -0.080)), Vector((x + sp, 0.012, -0.080 - L * 0.42)), Vector((x + sp * 1.7, 0.002, -0.080 - L * 0.80)), Vector((x + sp * 2.0, -0.022, -0.080 - L * 1.12))]
            D.tube("g_finger", p, 0.0066, m["skin"], self.h)
            for kn in p[1:3]:
                bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=0.0082, location=kn)
                o = bpy.context.object
                o.name, o.parent = "g_knuckle", self.h
                o.data.materials.append(m["skin"])
            d = (p[3] - p[2]).normalized()
            D.tube("g_nail", [p[3] - d * 0.006, p[3] + d * 0.010, p[3] + d * 0.024 + Vector((0, -0.004, 0))], 0.0038, nail, self.h, flat=0.0)
        t = -s
        p = [Vector((t * 0.026, 0, -0.022)), Vector((t * 0.052, -0.012, -0.055)), Vector((t * 0.058, -0.028, -0.092))]
        D.tube("g_thumb", p, 0.0075, m["skin"], self.h)
        D.tube("g_nail", [p[2], p[2] + Vector((0, -0.008, -0.012)), p[2] + Vector((0, -0.014, -0.020))], 0.0038, nail, self.h)

    @staticmethod
    def _frame(o, d, front):
        z = -d.normalized()
        y = -(front - z * front.dot(z))
        y = y.normalized() if y.length > 1e-4 else Vector((0, 1, 0))
        x = y.cross(z)
        return Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4()

    def reach(self, sh, wr, hint, palm=Vector((0, -1, 0)), fingers=None):
        v = wr - sh
        L = min(v.length, 2 * A - 0.004)
        v = v.normalized()
        wr = sh + v * L
        k = math.sqrt(max(1e-6, A * A - L * L / 4))
        hp = hint - v * hint.dot(v)
        el = sh + v * L / 2 + hp.normalized() * k
        self.u.matrix_world = self._frame(sh, el - sh, hp)
        self.f.matrix_world = self._frame(el, wr - el, hp)
        self.h.matrix_world = self._frame(wr, fingers or (wr - el), palm)
        self.wrist = wr


class Hag:
    """Bodies: 'stand', 'crouch', 'climb', 'lean', each with its own heads. pose() shows one body with one head."""

    def __init__(self, sc):
        m = self.m = mats()
        self.root = {}
        self.sh = {}                                           # shoulder points of each body, local
        r = self.root["stand"] = empty("hag_stand")
        robe("g_robe", m["cloth"], r, [(0, 0.06, 0.13), (0, 0.05, 0.60), (0, 0.07, 1.00), (0, -0.02, 1.27), (0, -0.15, 1.41)], [(0.23, 0.19), (0.185, 0.15), (0.150, 0.115), (0.175, 0.105), (0.052, 0.050)], 1, rag=0.12)
        self.sh["stand"] = [Vector((s * 0.165, -0.045, 1.315)) for s in (-1, 1)]
        self.feet = []
        for s in (-1, 1):
            f = empty("g_foot", r, (s * 0.080, 0, 0))
            D.tube("g_leg", [Vector((0, 0.062, 0.02)), Vector((0, 0.050, 0.13)), Vector((s * 0.004, 0.058, 0.46))], 0.027, m["skin"], f)
            D.tube("g_footm", [Vector((0, 0.085, 0.026)), Vector((0, 0.01, 0.044)), Vector((s * 0.005, -0.075, 0.026)), Vector((s * 0.008, -0.118, 0.015))], 0.0255, m["skin"], f)
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.013, location=(sx * 0.024, 0.050, 0.072))
                o = bpy.context.object
                o.name, o.parent = "g_ankle", f
                o.data.materials.append(m["skin"])
            for k in range(5):
                x = s * 0.008 + (k - 2) * 0.0125
                D.tube("g_toe", [Vector((x, -0.098, 0.017)), Vector((x * 1.15, -0.138, 0.017)), Vector((x * 1.25, -0.168 + 0.007 * abs(k - 2 + s), 0.008))], 0.0072, m["skin"], f)
            for k in range(4):
                D.tube("g_tendon", [Vector((s * 0.002 + (k - 1.5) * 0.008, -0.01, 0.062)), Vector((s * 0.005 + (k - 1.5) * 0.012, -0.055, 0.048)), Vector((s * 0.008 + (k - 1.5) * 0.0125, -0.105, 0.028))], 0.0030, m["skin"], f)
            self.feet.append(f)
        r = self.root["crouch"] = empty("hag_crouch")
        knees = [((s * 0.155, -0.22, 0.44), 0.13, (s * 0.02, -0.15, 0.03)) for s in (-1, 1)]
        robe("g_robe", m["cloth"], r, [(0, 0.10, 0.012), (0, 0.10, 0.20), (0, 0.06, 0.42), (0, -0.02, 0.63), (0, -0.17, 0.79)], [(0.31, 0.29), (0.32, 0.28), (0.255, 0.20), (0.185, 0.115), (0.050, 0.048)], 2, lumps=knees, rag=0.0)
        self.sh["crouch"] = [Vector((s * 0.165, -0.075, 0.705)) for s in (-1, 1)]
        for s in (-1, 1):                                      # toes out from under the cloth
            for k in range(5):
                x = s * 0.12 + (k - 2) * 0.0135
                D.tube("g_toe", [Vector((x, -0.19, 0.018)), Vector((x, -0.245, 0.018)), Vector((x, -0.278 + 0.007 * abs(k - 2 + s), 0.008))], 0.0072, m["skin"], r)
        r = self.root["climb"] = empty("hag_climb")            # origin: on the sill, she comes in along -Y
        robe("g_robe", m["cloth"], r, [(0, 0.62, -0.62), (0, 0.46, -0.20), (0, 0.27, 0.10), (0, 0.03, 0.235), (0, -0.14, 0.285)], [(0.20, 0.16), (0.18, 0.14), (0.150, 0.110), (0.170, 0.095), (0.050, 0.048)], 3, rag=0.05)
        self.sh["climb"] = [Vector((s * 0.160, 0.00, 0.235)) for s in (-1, 1)]
        r = self.root["lean"] = empty("hag_lean")              # sitting on you: the crouch, bent low over your face
        robe("g_robe", m["cloth"], r, [(0, 0.20, 0.00), (0, 0.20, 0.14), (0, 0.13, 0.34), (0, -0.06, 0.52), (0, -0.25, 0.60)], [(0.29, 0.25), (0.30, 0.25), (0.235, 0.17), (0.180, 0.110), (0.050, 0.048)], 4, lumps=[((s * 0.20, -0.02, 0.24), 0.13, (s * 0.09, -0.10, 0.04)) for s in (-1, 1)], rag=0.0)
        self.sh["lean"] = [Vector((s * 0.165, -0.13, 0.53)) for s in (-1, 1)]
        nk = dict(stand=(0, -0.165, 1.425), crouch=(0, -0.185, 0.80), climb=(0, -0.155, 0.290), lean=(0, -0.265, 0.605), under=(0, 0, 0))
        self.root["under"] = empty("hag_under")                # only the head, hanging in upside down
        self.heads, self.eyes = {}, {}
        for body, key, pitch, kw in (("stand", "down", 34, dict(seed=2)), ("crouch", "count", 58, dict(seed=3, floor=-0.76)), ("crouch", "up", -4, dict(seed=4, part=0.75, length=(0.40, 0.62))),
                                     ("climb", "in", 6, dict(seed=5, part=0.45, length=(0.40, 0.65))), ("lean", "face", 46, dict(seed=6, part=1.0, length=(0.34, 0.55))), ("under", "flip", 8, dict(seed=7, part=1.0, length=(0.30, 0.50), roll=180, floor=-0.35))):
            self.heads[key], self.eyes[key] = head("hag_h_" + key, pitch, m, self.root[body], **kw)
            self.heads[key].location = nk[body]
        self.arms = [Arm(-1, m), Arm(1, m)]
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        self._fam = fam
        self._hide = {k: [o for o in fam(h) if o.type != "EMPTY"] for k, h in self.heads.items()}

    def parts(self):
        return [o for r in list(self.root.values()) + [x for a in self.arms for x in (a.u, a.f, a.h)] for o in self._fam(r) if o.type != "EMPTY"]

    def pose(self, body=None, at=(0, 0, 0), heading=0.0, head=None, hands=None, step=None, nod=0.0, turn=0.0, tilt=0.0, eyes=1.0, hint=None, palm=None, lean=0.0, feet=None):
        """hands: two world points for the wrists, None = hanging. body None: she is not there."""
        far = Matrix.Translation((0, -500, -50))
        M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(lean, 4, "X")
        for k, r in self.root.items():
            r.matrix_world = M if k == body else far
        if feet:                                               # she stands there and only her head comes down
            self.root["stand"].matrix_world = Matrix.Translation(feet[:3]) @ Matrix.Rotation(math.radians(feet[3]), 4, "Z")
        for k, obs in self._hide.items():
            for o in obs:
                o.hide_render = o.hide_viewport = k != head
        if head:
            self.heads[head].rotation_euler = (nod, tilt, turn)
        self.m["eye"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.16 * eyes
        if body == "stand":
            ph = (step or 0) / 0.44 * math.pi
            for f, q in zip(self.feet, (0, math.pi)):
                f.location.y = -0.11 * math.sin(ph + q) if step is not None else 0
                f.location.z = 0.045 * max(0, math.cos(ph + q)) if step is not None else 0
        R = M.to_3x3()
        for i, a in enumerate(self.arms):
            if body in (None, "under"):
                a.reach(Vector((0, -500, -80)), Vector((0, -500, -80.5)), Vector((0, 1, 0)))
                continue
            s = (-1, 1)[i]
            sh = M @ self.sh[body][i]
            w = hands[i] if hands and hands[i] is not None else sh + R @ Vector((s * 0.03, -0.07 + (0.05 * math.sin((step or 0) / 0.44 * math.pi + (0 if s > 0 else math.pi)) if step is not None else 0), -0.56))
            a.reach(sh, Vector(w), R @ (hint or Vector((s * 0.7, 0.6, 0.1))), palm=(palm or R @ Vector((-s * 1.0, 0.15, 0))))

"""A black horse, wet through: smooth coat, long dripping mane and tail. One skinned mesh; the head and neck move, it breathes.
Its hooves can be put on the wrong way round (backward=True): the kelpie of Scottish folklore.
Built facing +F (forward), S (side), Z (up); heading 0 looks toward -Y like every other figure here."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import detail as D

R = {"body": ((-0.60, 0, 1.18), (0.42, 0, 1.16)), "neck": ((0.50, 0, 1.28), (0.93, 0, 1.74)), "head": ((0.93, 0, 1.74), (1.36, 0, 1.34)),
     "tail": ((-0.80, 0, 1.24), (-0.98, 0, 0.55))}
NAMES = list(R)


def _balls():
    out = []

    def run(a, b, r0, r1, n=10, sq=(1, 1, 1), bow=(0, 0, 0)):
        a, b = np.array(a, float), np.array(b, float)
        for i in range(n):
            u = i / (n - 1)
            out.append((a + (b - a) * u + np.array(bow) * math.sin(math.pi * u), r0 + (r1 - r0) * u, sq))
    run((-0.58, 0, 1.19), (-0.30, 0, 1.17), 0.265, 0.270, 6, (1, 0.90, 1.0))              # croup and flank
    run((-0.34, 0, 1.13), (0.28, 0, 1.12), 0.275, 0.295, 12, (1, 0.86, 1.0), (0, 0, -0.03))   # barrel
    run((0.20, 0, 1.18), (0.50, 0, 1.18), 0.285, 0.225, 8, (1, 0.80, 1.12))             # shoulder and chest
    run((-0.22, 0, 1.285), (0.34, 0, 1.385), 0.120, 0.105, 12, (1.25, 0.62, 0.9))              # withers
    run((0.44, 0, 1.24), (0.92, 0, 1.70), 0.215, 0.118, 14, (1, 0.58, 1), (-0.02, 0, 0.05))  # arched neck
    run((0.40, 0, 1.40), (0.90, 0, 1.80), 0.085, 0.070, 12, (1, 0.60, 1), (-0.03, 0, 0.08))  # crest
    run((0.94, 0, 1.755), (1.10, 0, 1.63), 0.108, 0.098, 7, (1, 0.80, 1))              # skull
    run((1.08, 0, 1.64), (1.33, 0, 1.395), 0.099, 0.080, 11, (1, 0.70, 1))             # long nose
    run((1.32, 0, 1.395), (1.368, 0, 1.352), 0.080, 0.066, 5, (1, 0.84, 1))             # muzzle
    run((1.20, 0, 1.40), (1.325, 0, 1.302), 0.060, 0.042, 7, (1, 0.90, 0.8))           # lower lip
    run((1.06, 0, 1.545), (1.25, 0, 1.365), 0.078, 0.058, 9, (1, 0.66, 0.9))             # jaw
    for s in (1, -1):
        out.append((np.array((1.045, s * 0.040, 1.585)), 0.108, (1, 0.60, 1)))         # round cheek
        out.append((np.array((1.078, s * 0.066, 1.712)), 0.037, (1.45, 0.7, 0.9)))       # brow
        out.append((np.array((1.365, s * 0.036, 1.372)), 0.024, (1, 0.8, 1)))          # nostril wing
        o = s * 0.155
        run((0.40, o * 0.90, 1.05), (0.36, o, 0.84), 0.135, 0.082, 8, (1.1, 0.72, 1))
        run((0.36, o, 0.86), (0.395, o, 0.50), 0.076, 0.050, 10, (1.05, 0.90, 1))
        out.append((np.array((0.400, o, 0.475)), 0.056, (1, 0.95, 1.15)))              # knee
        run((0.398, o, 0.44), (0.392, o, 0.165), 0.037, 0.034, 9, (1.12, 0.85, 1))
        out.append((np.array((0.388, o, 0.140)), 0.045, (1.05, 0.95, 1)))              # fetlock
        run((0.395, o, 0.120), (0.420, o, 0.075), 0.037, 0.043, 5)
        o = s * 0.165
        run((-0.50, o * 0.80, 1.10), (-0.38, o, 0.82), 0.205, 0.112, 9, (1.12, 0.66, 1))
        run((-0.38, o, 0.84), (-0.60, o, 0.53), 0.098, 0.052, 11, (1.1, 0.80, 1))
        out.append((np.array((-0.632, o, 0.520)), 0.050, (1.2, 0.8, 1.05)))            # hock
        run((-0.615, o, 0.48), (-0.575, o, 0.165), 0.043, 0.036, 10, (1.12, 0.85, 1))
        out.append((np.array((-0.572, o, 0.140)), 0.046, (1.05, 0.95, 1)))
        run((-0.565, o, 0.120), (-0.540, o, 0.075), 0.037, 0.043, 5)
    return out


HOOF = [(0.420, 0.155), (0.420, -0.155), (-0.540, 0.165), (-0.540, -0.165)]


def _body():
    bpy.ops.object.select_all(action="DESELECT")
    obs = []
    for c, r, sq in _balls():
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=c)
        o = bpy.context.object
        o.scale = [r * q for q in sq]
        obs.append(o)
    for s in (1, -1):
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=0.036, radius2=0.005, depth=0.150, location=(0.935, s * 0.058, 1.895), rotation=(-s * 0.18, 0.10, 0))
        o = bpy.context.object
        o.scale = (0.62, 1, 1)
        obs.append(o)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.0115
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.65, 12
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    f = [tuple(p.vertices) for p in me.polygons]
    v = v.reshape(-1, 3)
    bpy.data.objects.remove(o)
    return v, f


def _bone(p):
    """How much each point follows neck and head (the body stays put)."""
    a, b = np.array(R["neck"][0]), np.array(R["neck"][1])
    u = ((p - a) @ (b - a)) / ((b - a) @ (b - a))
    n = np.clip((u + 0.10) / 0.45, 0, 1)
    n = n * n * (3 - 2 * n) * (p[:, 2] > 0.9)
    c = np.array(R["head"][1]) - b
    h = np.clip(((p - b) @ c) / (c @ c) / 0.22 + 0.45, 0, 1) * (p[:, 0] > 0.80) * (p[:, 2] > 1.1)
    return n, h * h * (3 - 2 * h)


class Horse:
    def __init__(self, sc, backward=True, seed=5):
        r = np.random.default_rng(seed)
        v, f = _body()
        # wet locks: strands gather in clumps and hang straight down with a last bend where the water runs off
        S, W, F, G = [], [], [], []                     # strand points, widths, face offsets, roots

        def lock(root, d0, L, width, n=9, side=0.0, curl=0.03):
            pts, q, d = [], np.array(root, float), np.array(d0, float)
            ph, k = r.uniform(0, 6.3), r.uniform(0.6, 1.4)
            for i in range(n):
                u = i / (n - 1)
                pts.append(q.copy())
                d = d * 0.62 + np.array((0.0, 0.0, -1.0)) * 0.38
                q = q + d / np.linalg.norm(d) * L / (n - 1) + np.array((math.sin(ph + u * 5 * k), math.cos(ph + u * 4 * k), 0)) * curl * L / n * 1.6
            S.append(np.array(pts)), W.append(width), G.append(np.array(root))
        crest = lambda u: np.array((0.36 + 0.57 * u - 0.045 * math.sin(math.pi * u), 0, 1.475 + 0.375 * u + 0.085 * math.sin(math.pi * u)))    # noqa: E731
        for c in range(112):                             # mane: most of it over the near side
            u = (c + r.uniform(-0.4, 0.4)) / 111
            s = 1 if r.random() < 0.80 else -1
            base, L = crest(min(1, max(0, u))), r.uniform(0.50, 0.92) * (1.05 - 0.25 * u)
            for _ in range(r.integers(7, 13)):
                p = base + np.array((r.normal(0, 0.007), s * r.uniform(0.004, 0.022), r.normal(0, 0.004)))
                lock(p, (r.normal(0.02, 0.05), s * r.uniform(0.75, 1.05), 0.30), L * r.uniform(0.82, 1.06), r.uniform(0.0016, 0.0034), side=s)
        for c in range(9):                               # forelock
            for _ in range(8):
                p = np.array((0.965, r.normal(0, 0.022), 1.852))
                lock(p, (0.9, r.normal(0, 0.25), 0.12), r.uniform(0.18, 0.32), r.uniform(0.0014, 0.0028))
        for c in range(46):                              # tail
            a = r.uniform(0, 6.3)
            base = np.array((-0.835 + 0.018 * math.cos(a), 0.022 * math.sin(a), 1.27 - 0.10 * r.random()))
            dr, L = (-0.85, r.normal(0, 0.13), 0.02), r.uniform(0.80, 1.16)
            for _ in range(11):
                lock(base + r.normal(0, 0.006, 3), dr, L * r.uniform(0.9, 1.04), r.uniform(0.0018, 0.0038), 12)
        for x, y in HOOF:                                # feathering round the fetlocks
            for _ in range(46):
                a = r.uniform(0, 6.3)
                lock((x - 0.026 + 0.040 * math.cos(a), y + 0.040 * math.sin(a), 0.155 + r.uniform(-0.02, 0.03)), (math.cos(a) * 0.5, math.sin(a) * 0.5, -0.6), r.uniform(0.07, 0.13),
                     r.uniform(0.0012, 0.0022), 5)
        vs, fs, off, own = [v], [tuple(q) for q in f], len(v), [v]
        for p, w, g in zip(S, W, G):                     # each lock is a thin three-sided strand
            n = len(p)
            t = np.gradient(p, axis=0)
            t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
            a = np.cross(t, (0.31, 0.95, 0.05))
            a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9
            b = np.cross(t, a)
            ww = w * (1 - 0.75 * np.linspace(0, 1, n) ** 2.5)[:, None]
            ring = np.concatenate([p + a * ww, p - 0.5 * a * ww + 0.87 * b * ww, p - 0.5 * a * ww - 0.87 * b * ww])
            for i in range(n - 1):
                for k in range(3):
                    j = (k + 1) % 3
                    fs.append((off + k * n + i, off + j * n + i, off + j * n + i + 1, off + k * n + i + 1))
            vs.append(ring), own.append(np.repeat(g[None], 3 * n, 0))
            off += 3 * n
        # the coat: short wet hair, stuck together in little points, lying back and down (forward along the nose)
        tri = np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)])
        A, B, C = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
        nr = np.cross(B - A, C - A)
        ar = np.linalg.norm(nr, axis=1)
        nr /= ar[:, None] + 1e-12
        N = 120000
        k = r.choice(len(tri), N, p=ar / ar.sum())
        a, b = r.random((2, N))
        fl = a + b > 1
        a[fl], b[fl] = 1 - a[fl], 1 - b[fl]
        p = A[k] + (B[k] - A[k]) * a[:, None] + (C[k] - A[k]) * b[:, None]
        n = nr[k]
        fwd = p[:, 0] > 0.98
        leg = p[:, 2] < 0.85
        lay = np.where(fwd[:, None], (0.75, 0, -0.75), np.where(leg[:, None], (-0.15, 0, -1.0), (-0.75, 0, -0.62)))
        wave = sum(np.sin(p @ (r.normal(size=3) * 26) + r.uniform(0, 6)) for _ in range(5)) / 5
        lay = lay + np.stack([0.35 * wave, 0.25 * np.roll(wave, 7), 0.2 * wave], 1)
        t = lay - (lay * n).sum(1)[:, None] * n
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        d = t * 0.95 + n * (0.16 + 0.10 * r.random(N))[:, None] + r.normal(size=(N, 3)) * 0.05
        L = (0.022 * np.where(fwd, 0.55, np.where(leg, 0.75, 1.0)) * r.uniform(0.6, 1.2, N) * (1 + 0.4 * wave))[:, None]
        sd = np.cross(d, n)
        sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9
        w = sd * r.uniform(0.0007, 0.0014, N)[:, None]
        q0 = p - n * 0.001
        i = np.arange(N) + off
        coat_f = np.stack([i, i + N, i + 2 * N], 1)
        self.n_hair = off
        self.rest = np.concatenate(vs + [q0 - w, q0 + w, p + d * L])
        self.n_body = len(v)
        self.bn, self.bh = _bone(np.concatenate(own + [p, p, p]))
        self.drop = np.concatenate([np.zeros(len(v))] + [np.tile(np.linspace(0, 1, len(q)), 3) for q in S] + [np.zeros(3 * N)])
        hair_n = len(fs)
        fs += list(map(tuple, coat_f))
        me = bpy.data.meshes.new("horse")
        me.from_pydata(self.rest.tolist(), [], fs)
        coat = D.mat("horse_coat", (0.014, 0.014, 0.016), 0.50, (0.007, 0.007, 0.008), 30, 0.10)
        q = coat.node_tree.nodes["Principled BSDF"]
        q.inputs["Specular IOR Level"].default_value = 0.40
        q.inputs["Coat Weight"].default_value, q.inputs["Coat Roughness"].default_value = 0.12, 0.25
        hair = D.mat("horse_hair", (0.010, 0.010, 0.011), 0.22, (0.005, 0.005, 0.006), 20)
        hair.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.6
        me.materials.append(coat), me.materials.append(hair)
        idx = np.zeros(len(fs), np.int32)
        idx[len(f):hair_n] = 1
        me.polygons.foreach_set("material_index", idx)
        me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
        self.me, self.ob = me, bpy.data.objects.new("horse_body", me)
        self.root = bpy.data.objects.new("horse", None)
        sc.collection.objects.link(self.root), sc.collection.objects.link(self.ob)
        self.ob.parent = self.root
        horn = D.mat("hoof", (0.055, 0.050, 0.045), 0.35, (0.025, 0.022, 0.020), 14, 0.3)
        k = -1 if backward else 1
        for x, y in HOOF:                                # a hoof slopes toward its toe; these slope the wrong way
            rows = []
            for u in np.linspace(0, 1, 8):
                z, sl = 0.088 * (1 - u), 0.050 * u * k
                rr = 0.045 + 0.022 * u
                rows.append([(x + sl + rr * 1.12 * math.cos(a) * (1.0 if math.cos(a) * k > 0 else 0.80), y + rr * math.sin(a), z) for a in
                             [2 * math.pi * i / 36 for i in range(36)]])
            rows = [[(b, -a, c) for a, b, c in q] for q in rows]                       # forward is -Y
            D.loft("horse_hoof", rows, horn, self.root)
        eye = D.mat("horse_eye", (0.004, 0.004, 0.005), 0.04)
        eye.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.8
        self.eyes = []
        for s in (1, -1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.0225)
            o = bpy.context.object
            o.name, o.parent = "horse_eye", self.root
            o.data.materials.append(eye)
            for q in o.data.polygons:
                q.use_smooth = True
            self.eyes.append((o, np.array((1.090, s * 0.0745, 1.688))))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1)
            o = bpy.context.object
            o.name, o.parent, o.scale, o.rotation_euler = "horse_nostril", self.root, (0.007, 0.012, 0.019), (0.5, s * 0.35, 0)
            o.data.materials.append(eye)
            self.eyes.append((o, np.array((1.402, s * 0.047, 1.383))))

    def pose(self, x, y, heading, neck=0.0, nod=0.0, yaw=0.0, t=0.0, z=0.0, s=1.0):
        """neck: + lowers the neck (degrees). nod: + tucks the nose in. yaw: turns neck and head."""
        ry = lambda a: np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))    # + brings the front down  # noqa: E731
        rz = lambda a: np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)))    # noqa: E731
        N = rz(math.radians(yaw * 0.55)) @ ry(math.radians(neck + 0.6 * math.sin(t * 1.1)))
        Hh = rz(math.radians(yaw * 0.45)) @ ry(math.radians(nod + 0.5 * math.sin(t * 0.9 + 1)))
        p0, p1 = np.array(R["neck"][0]), np.array(R["neck"][1])
        P = self.rest
        a = (P - p0) @ N.T + p0
        q1 = (p1 - p0) @ N.T + p0
        b = (P - p1) @ (N @ Hh).T + q1
        out = P + (a - P) * self.bn[:, None]
        out = out + (b - a) * (self.bh * self.bn)[:, None]
        # hair hangs: undo the turn along each lock, so the ends still point down
        k, e = self.n_body, self.n_hair
        dr = self.drop[k:e]
        i0 = np.flatnonzero(np.diff(np.concatenate([[1], dr])) < 0)
        seg = np.searchsorted(i0, np.arange(e - k), side="right") - 1
        root = out[k:e][i0[seg]]
        rr = P[k:e][i0[seg]]
        d = dr[:, None] ** 0.5
        hang = root + (P[k:e] - rr) + np.array((0, 1, 0)) * 0.006 * np.sin(t * 1.4 + rr[:, :1] * 9) * dr[:, None]
        out[k:e] = out[k:e] * (1 - d) + hang * d
        for q in (slice(0, k), slice(e, None)):          # breathing
            out[q] += np.array((0, 1, 0)) * (0.004 * math.sin(t * 1.5) * np.sign(P[q, 1:2]) * np.exp(-(P[q, :1] / 0.35) ** 2) * (P[q, 2:3] > 0.8))
        co = np.stack([out[:, 1], -out[:, 0], np.maximum(out[:, 2], 0.003)], 1)
        self.me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.me.update()
        for o, c in self.eyes:
            q = (c - p1) @ (N @ Hh).T + q1
            o.location = (q[1], -q[0], q[2])
        q = (np.array((1.12, 0, 1.62)) - p1) @ (N @ Hh).T + q1
        self.head = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Vector((q[1], -q[0], q[2]))
        self.root.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Scale(max(s, 1e-4), 4)

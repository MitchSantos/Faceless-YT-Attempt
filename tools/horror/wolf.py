"""A wolf: one skinned mesh (body and fur) on a small skeleton, posed every frame with legs that reach their footprints.

    w = Wolf(scene); w.pose(x, y, heading_deg, gait="walk"|"stand"|"sit"|"trot", phase=metres walked, k=blend to sit, ...)
Built facing +F (forward), S (side), Z (up); placed so that heading 0 looks toward -Y like every other figure here.
"""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

# bone: (parent, head, tail) in (forward, side, up)
R = {
    "pelvis": (None, (-0.40, 0, 0.70), (-0.10, 0, 0.71)),
    "spine": ("pelvis", (-0.10, 0, 0.71), (0.20, 0, 0.71)),
    "chest": ("spine", (0.20, 0, 0.71), (0.36, 0, 0.75)),
    "neck": ("chest", (0.34, 0, 0.76), (0.56, 0, 0.94)),
    "head": ("neck", (0.56, 0, 0.94), (0.83, 0, 0.88)),
    "jaw": ("head", (0.60, 0, 0.870), (0.79, 0, 0.825)),
    "tail1": ("pelvis", (-0.46, 0, 0.72), (-0.62, 0, 0.56)),
    "tail2": ("tail1", (-0.62, 0, 0.56), (-0.72, 0, 0.32)),
}
LEG = {"F": ((0.27, 0.66), (0.20, 0.42), (0.25, 0.15), (0.29, 0.03)), "H": ((-0.34, 0.64), (-0.26, 0.40), (-0.47, 0.23), (-0.42, 0.03))}
SIDE = {"FL": 0.105, "FR": -0.105, "HL": 0.10, "HR": -0.10}
for L, s in SIDE.items():
    a, b, c, d = [(f, s, z) for f, z in LEG[L[0]]]
    par = "chest" if L[0] == "F" else "pelvis"
    R[L + "1"], R[L + "2"], R[L + "3"] = (par, a, b), (L + "1", b, c), (L + "2", c, d)
NAMES = list(R)
H = {n: np.array(v[1], float) for n, v in R.items()}
T = {n: np.array(v[2], float) for n, v in R.items()}


def _balls():
    """(centre, radius, squash) of the clay-like volumes that make up the body."""
    out = []

    def run(a, b, r0, r1, n=9, sq=(1, 1, 1), bow=0.0):
        a, b = np.array(a, float), np.array(b, float)
        for i in range(n):
            u = i / (n - 1)
            c = a + (b - a) * u
            c[2] += bow * math.sin(math.pi * u)
            out.append((c, r0 + (r1 - r0) * u, sq))
    run((-0.42, 0, 0.69), (-0.12, 0, 0.70), 0.115, 0.118, sq=(1, 0.92, 1.0))
    run((-0.14, 0, 0.69), (0.24, 0, 0.66), 0.115, 0.158, sq=(1, 0.80, 1.05))         # tucked belly to deep ribs
    run((0.16, 0, 0.66), (0.34, 0, 0.70), 0.155, 0.125, sq=(1, 0.80, 1.1))
    run((0.28, 0, 0.74), (0.55, 0, 0.92), 0.125, 0.092, sq=(1, 0.82, 1))
    run((0.55, 0, 0.950), (0.63, 0, 0.945), 0.094, 0.082, 5, sq=(1, 1.08, 0.92))       # skull
    run((0.64, 0, 0.918), (0.805, 0, 0.880), 0.060, 0.042, 9, sq=(1, 0.88, 0.82))      # muzzle
    run((0.61, 0, 0.880), (0.780, 0, 0.838), 0.044, 0.027, 9, sq=(1, 0.95, 0.62))      # jaw
    run((-0.46, 0, 0.71), (-0.62, 0, 0.56), 0.045, 0.052)
    run((-0.62, 0, 0.56), (-0.72, 0, 0.32), 0.052, 0.018)
    for s in (1, -1):
        out.append((np.array((0.605, s * 0.056, 0.915)), 0.050, (1, 0.8, 0.9)))                    # cheeks
        a, b, c, d = [np.array((f, s * 0.105, z)) for f, z in LEG["F"]]
        run(a + (0, -s * 0.02, 0.02), b, 0.082, 0.048, sq=(1.1, 0.75, 1))
        run(b, c, 0.045, 0.030)
        run(c, d + (-0.02, 0, 0.015), 0.030, 0.030)
        out.append((d + np.array((0.012, 0, 0.004)), 0.038, (1.35, 1.05, 0.75)))
        a, b, c, d = [np.array((f, s * 0.10, z)) for f, z in LEG["H"]]
        run(a + (0, -s * 0.02, 0.0), b, 0.108, 0.062, sq=(1.15, 0.72, 1))
        run(b, c, 0.055, 0.030)
        run(c, d + (-0.02, 0, 0.015), 0.029, 0.028)
        out.append((d + np.array((0.012, 0, 0.004)), 0.037, (1.35, 1.05, 0.75)))
    return out


def balls_mesh(name, parts, sub):
    """Many ball-like volumes as one object: parts are 4x4 matrices of a unit ico sphere (or (matrix, vertices, faces)). One mesh from
    arrays: Blender's add operators walk the whole scene for every single ball."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    unit = (np.array([v.co for v in bm.verts]), [tuple(v.index for v in q.verts) for q in bm.faces])
    bm.free()
    vs, fs, n = [], [], 0
    for q in parts:
        m, (v, f) = (q[0], q[1:]) if isinstance(q, tuple) else (q, unit)
        m = np.array(m)
        vs.append(v @ m[:3, :3].T + m[:3, 3])
        fs += [tuple(i + n for i in g) for g in f]
        n += len(v)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.concatenate(vs).tolist(), [], fs)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


_BODY = []


def _body():
    if _BODY:                                                 # the second dog of a pack has the same bones
        return _BODY[0]
    parts = []
    for c, r, sq in _balls():
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = np.diag([r * q for q in sq]), c
        parts.append(m)
    t = [2 * math.pi * i / 20 for i in range(20)]
    cone = (np.array([(0.043 * math.sin(a), 0.043 * math.cos(a), -0.0625) for a in t] + [(0.004 * math.sin(a), 0.004 * math.cos(a), 0.0625) for a in t]),
            [(i, 20 + i, 20 + (i + 1) % 20, (i + 1) % 20) for i in range(20)] + [tuple(range(20)), tuple(range(39, 19, -1))])
    for s in (1, -1):                                         # ears: cupped triangles
        parts.append((Matrix.LocRotScale(Vector((0.545, s * 0.056, 1.055)), Euler((-s * 0.16, -0.10, 0)), Vector((0.55, 1, 1))), *cone))
    o = balls_mesh("body", parts, 3)
    m = o.modifiers.new("r", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.0095
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.6, 7
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", v)
    f = [tuple(p.vertices) for p in me.polygons]
    v = v.reshape(-1, 3)
    bpy.data.objects.remove(o)
    _BODY.append((v, f))
    return v, f


def _segdist(p, a, b):
    d = b - a
    t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * d), axis=1)


def _weights(p):
    D = np.stack([_segdist(p, H[n], T[n]) for n in NAMES], 1)
    for j, n in enumerate(NAMES):
        if n[:2] in SIDE:                                     # a leg never moves the other side of the body
            s = math.copysign(1, SIDE[n[:2]])
            D[:, j] += np.clip(0.03 - p[:, 1] * s, 0, None) * 8
            if n.endswith("1"):
                D[:, j] += np.clip(p[:, 2] - H[n][2], 0, None) * 1.5
    w = 1 / (D + 0.012) ** 5
    k = np.argsort(-w, 1)[:, 4:]
    np.put_along_axis(w, k, 0, 1)
    return w / w.sum(1, keepdims=True)


def _noise(p, f, seed):
    r = np.random.default_rng(seed)
    out = np.zeros(len(p))
    for _ in range(6):
        k = r.normal(size=3) * f
        out += np.sin(p @ k + r.uniform(0, 6.3))
    return out / 6


class Wolf:
    def __init__(self, sc, fur=60000, seed=4, coat=None, hair=1.0, throat=0.0):
        """coat: (dark, middle, light) colours; hair: length of the fur, 1 for a winter wolf, about 0.35 for a village dog."""
        rng = np.random.default_rng(seed)
        v, f = _body()
        tri = np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)])
        A, B, C = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
        nr = np.cross(B - A, C - A)
        ar = np.linalg.norm(nr, axis=1)
        nr /= ar[:, None] + 1e-12
        k = rng.choice(len(tri), fur, p=ar / ar.sum())
        u, w = rng.random((2, fur))
        fl = u + w > 1
        u[fl], w[fl] = 1 - u[fl], 1 - w[fl]
        p = A[k] + (B[k] - A[k]) * u[:, None] + (C[k] - A[k]) * w[:, None]
        n = nr[k]
        D = np.stack([_segdist(p, H[q], T[q]) for q in NAMES], 1)
        near = np.array(NAMES)[D.argmin(1)]
        # hair length and lie: long ruff and tail, short muzzle and shins; it all lies back and down
        L, back = np.full(fur, 0.055), np.tile((-0.9, 0, -0.45), (fur, 1)).astype(float)
        for names, length, lie in ((("neck", "chest"), 0.088, (-0.85, 0, -0.55)), (("spine",), 0.060, (-0.95, 0, -0.35)),
                                   (("pelvis",), 0.062, (-0.85, 0, -0.55)), (("tail1", "tail2"), 0.105, (-0.55, 0, -0.85)),
                                   (("head",), 0.026, (-1, 0, 0.12)), (("jaw",), 0.016, (-1, 0, -0.2)),
                                   (("FL1", "FR1", "HL1", "HR1"), 0.042, (-0.35, 0, -0.95)),
                                   (("FL2", "FR2", "HL2", "HR2"), 0.018, (-0.15, 0, -1)), (("FL3", "FR3", "HL3", "HR3"), 0.011, (0.1, 0, -1))):
            q = np.isin(near, names)
            L[q], back[q] = length, lie
        eye = np.minimum(np.linalg.norm(p - (0.690, 0.046, 0.962), axis=1), np.linalg.norm(p - (0.690, -0.046, 0.962), axis=1))
        muz = p[:, 0] > 0.69
        L[muz] = 0.009
        ear = p[:, 2] > 1.0
        L[ear], back[ear] = 0.013, (0, 0, 1)
        L[eye < 0.030] = 0.004
        ruff = (near == "head") & (p[:, 0] < 0.60) & ~ear
        L[ruff], back[ruff] = 0.060, (-0.8, 0, -0.5)
        if throat:                                            # seen from the front when he sits up
            q = (p[:, 0] > 0.49) & (p[:, 0] < 0.70) & (p[:, 2] < 0.872) & ~ear & np.isin(near, ("head", "jaw", "neck"))
            L[q], back[q] = throat, (-0.45, 0, -0.95)
        back[:, 1] += np.sign(p[:, 1]) * 0.25 * (np.abs(p[:, 1]) > 0.03)
        t = back - (back * n).sum(1)[:, None] * n
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        clump = np.stack([_noise(p, 38, s) for s in (1, 2, 3)], 1) * 0.30
        d = t * 0.86 + n * 0.42 + clump + rng.normal(size=(fur, 3)) * 0.10
        d /= np.linalg.norm(d, axis=1)[:, None]
        L = np.maximum(L * hair, np.minimum(L, 0.010)) * rng.uniform(0.65, 1.15, fur)
        side = np.cross(d, n)
        side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9
        W = (0.0017 + 0.017 * L)[:, None] * side
        mid = p + d * (L * 0.5)[:, None] + n * (L * 0.05)[:, None]
        tip = p + d * L[:, None] + np.array((0, 0, -1.0)) * (L * 0.14)[:, None]
        root = p - n * 0.004
        blades = np.concatenate([root - W, root + W, mid - W * 0.75, mid + W * 0.75, tip])
        N, F = len(v), fur
        i = np.arange(F) + N
        faces = [tuple(q) for q in f] + list(map(tuple, np.stack([i, i + F, i + 3 * F, i + 2 * F], 1))) + \
            list(map(tuple, np.stack([i + 2 * F, i + 3 * F, i + 4 * F], 1)))
        self.rest = np.concatenate([v, blades])
        wb = _weights(p)
        self.w = np.concatenate([_weights(v)] + [wb] * 5)
        # colour: charcoal saddle, grey-brown flanks, pale throat, belly, cheeks and legs
        def tone(q):
            h = np.clip((q[:, 2] - 0.58) / 0.22, 0, 1)
            legs = np.clip((0.50 - q[:, 2]) / 0.2, 0, 1)
            hd = q[:, 0] > 0.50
            pale = np.where(hd, np.clip((0.915 - q[:, 2]) / 0.05, 0, 1), np.maximum(1 - h, legs * 0.55))
            dark, mid_, light = (np.array(q) for q in (coat or ((0.018, 0.016, 0.015), (0.085, 0.070, 0.056), (0.27, 0.225, 0.175))))
            s = np.clip(h * 1.5 - 0.6, 0, 1) * ~hd + hd * np.clip((q[:, 2] - 0.95) / 0.06, 0, 1) * 0.6
            return (mid_ + (light - mid_) * pale[:, None]) * (1 - s[:, None]) + dark * s[:, None]
        cb = tone(p) * (1 + 0.45 * _noise(p, 30, 9) + rng.normal(size=F) * 0.22)[:, None].clip(0.35, 1.9)
        col = np.concatenate([tone(v) * 0.45] + [cb * 0.45] * 2 + [cb * 0.9] * 2 + [cb * 1.5])
        me = bpy.data.meshes.new("wolf")
        me.from_pydata(self.rest.tolist(), [], faces)
        at = me.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
        for q in me.polygons:
            q.use_smooth = True
        m = bpy.data.materials.new("wolf_fur")
        m.use_nodes = True
        nt, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "tone"
        nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.65, 0.25
        me.materials.append(m)
        self.me = me
        self.ob = bpy.data.objects.new("wolf_fur", me)
        self.root = bpy.data.objects.new("wolf", None)
        sc.collection.objects.link(self.root)
        sc.collection.objects.link(self.ob)
        self.ob.parent = self.root
        # eyes with real eye-shine (they catch the lantern), nose
        self.eye_m = bpy.data.materials.new("wolf_eye")
        self.eye_m.use_nodes = True
        q = self.eye_m.node_tree.nodes["Principled BSDF"]
        q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.02, 0.012, 0.004, 1), 0.08
        q.inputs["Emission Color"].default_value = (1.0, 0.36, 0.04, 1)
        self.eye_b = q
        nm = bpy.data.materials.new("wolf_nose")
        nm.use_nodes = True
        q = nm.node_tree.nodes["Principled BSDF"]
        q.inputs["Base Color"].default_value, q.inputs["Roughness"].default_value = (0.006, 0.006, 0.006, 1), 0.3
        self.bits = []
        for c, r, sq, mm in (((0.690, 0.046, 0.962), 0.0135, (1, 1, 0.8), self.eye_m), ((0.690, -0.046, 0.962), 0.0135, (1, 1, 0.8), self.eye_m),
                             ((0.846, 0, 0.893), 0.020, (0.85, 1.2, 0.85), nm),
                             ((0.6985, 0.0502, 0.9645), 0.0064, (1, 1, 1.15), nm), ((0.6985, -0.0502, 0.9645), 0.0064, (1, 1, 1.15), nm)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r)
            o = bpy.context.object
            o.name = "wolf_bit"
            o.data.materials.append(mm)
            for z in o.data.polygons:
                z.use_smooth = True
            o.parent = self.root
            self.bits.append((o, np.array(c), sq))

    # ------------------------------------------------ posing
    def pose(self, x, y, heading, dist=0.0, gait="walk", sit=0.0, look=(0.0, 0.0), low=0.0, crouch=0.0, jaw=0.0, eyes=1.0, s=1.0, t=0.0,
             z=0.0, pitch=0.0, lie=0.0, wag=None, tail=0.0):
        """dist: metres covered so far (drives the legs). look: (yaw, pitch) of the head in degrees. low: head carried low
        (stalking) 0..1. sit 0..1. crouch: body lowered in metres."""
        M, swing = {}, wag
        ry = lambda a: np.array(((math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))))    # + lifts the front  # noqa: E731
        rz = lambda a: np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1)))    # noqa: E731

        def tf(rot, piv, off=(0, 0, 0)):
            m = np.eye(4)
            m[:3, :3] = rot
            m[:3, 3] = np.array(piv) - rot @ np.array(piv) + np.array(off)
            return m
        stride = {"walk": 0.72, "trot": 1.05, "run": 1.9, "stand": 0.72}[gait]
        ph = (dist / stride) % 1.0
        mv = 0.0 if gait == "stand" else 1.0 - sit
        br = 0.003 * math.sin(t * 2.4)
        bob = mv * {"walk": 0.010, "trot": 0.022, "run": 0.05, "stand": 0}[gait] * math.sin(4 * math.pi * ph)
        k = sit * sit * (3 - 2 * sit)
        lz = lie * lie * (3 - 2 * lie)                        # lying down, chin on the paws
        base = tf(ry(math.radians(41) * k + pitch + mv * 0.012 * math.sin(4 * math.pi * ph + 1)), (0.10, 0, 0.70),
                  (-0.02 * k, 0, -0.105 * k - 0.475 * lz - crouch + bob + br * (1 + 2 * lz)))
        M["pelvis"] = base
        sway = mv * 0.035 * math.sin(2 * math.pi * ph)
        M["spine"] = M["pelvis"] @ tf(rz(sway) @ ry(-0.10 * k), H["spine"])
        M["chest"] = M["spine"] @ tf(rz(-sway) @ ry(-0.12 * k), H["chest"])
        yaw, pit = (math.radians(a) for a in look)
        M["neck"] = M["chest"] @ tf(rz(yaw * 0.5) @ ry(-0.95 * low + 0.02 * k - 1.02 * lz + pit * 0.3 - bob * 1.5), H["neck"])
        M["head"] = M["neck"] @ tf(rz(yaw * 0.5) @ ry(0.72 * low - 0.32 * k + 0.72 * lz + pit * 0.7), H["head"])
        M["jaw"] = M["head"] @ tf(ry(-jaw), H["jaw"])
        wag = 0.10 * math.sin(2 * math.pi * ph * 1.0 + 0.6) * mv + 0.05 * math.sin(t * 1.3)
        if swing is not None:                                 # a friendly tail
            wag = swing
        M["tail1"] = M["pelvis"] @ tf(rz(wag + 0.7 * lz) @ ry(-0.55 * k + 0.55 * lz - tail), H["tail1"])
        M["tail2"] = M["tail1"] @ tf(rz(wag * 1.4) @ ry(0.95 * k), H["tail2"])
        off = {"walk": dict(HL=0.0, FL=0.25, HR=0.5, FR=0.75), "trot": dict(HL=0.0, FR=0.02, HR=0.5, FL=0.52),
               "run": dict(HL=0.0, HR=0.12, FL=0.5, FR=0.62)}.get(gait, dict(HL=0, FL=0.25, HR=0.5, FR=0.75))
        duty = {"walk": 0.64, "trot": 0.48, "run": 0.32}.get(gait, 0.64)
        for L, s_ in SIDE.items():
            j = [H[L + "1"], H[L + "2"], H[L + "3"], T[L + "3"]]
            par = M["chest" if L[0] == "F" else "pelvis"]
            hip = (par @ np.append(j[0], 1))[:3]
            foot = np.array(j[3])
            u = (ph + off[L]) % 1.0
            reach = stride * duty
            if u < duty:                                      # planted: the paw stays where it is on the ground
                foot[0] += mv * reach * (0.5 - u / duty)
                lift, curl = 0.0, 0.0
            else:
                q = (u - duty) / (1 - duty)
                foot[0] += mv * reach * (-0.5 + q * q * (3 - 2 * q))
                lift = mv * math.sin(math.pi * q) * {"walk": 0.075, "trot": 0.11, "run": 0.16}.get(gait, 0.07)
                curl = mv * math.sin(math.pi * q)
            foot[2] += lift
            fv = j[2] - j[3]                                  # paw to wrist / hock
            if L[0] == "F":
                foot[0] += (-0.01) * k
                foot = foot * (1 - lz) + np.array((0.62, s_ * 1.15, 0.035)) * lz
                a = -0.9 * curl - 1.30 * lz
            else:
                foot = foot * (1 - k) + np.array((-0.06, s_ * 1.5, 0.03)) * k
                foot = foot * (1 - lz) + np.array((-0.10, s_ * 1.9, 0.03)) * lz
                a = 0.75 * curl + 1.18 * max(k, lz)           # sitting: the hock lies back along the ground
            hock = foot + ry(-a if L[0] == "F" else a) @ fv
            l1, l2 = np.linalg.norm(j[1] - j[0]), np.linalg.norm(j[2] - j[1])
            d = hock - hip
            D = np.linalg.norm(d[[0, 2]])
            Dm = min(D, (l1 + l2) * 0.999)
            if D > Dm:                                        # too far: bring the hock in rather than stretch the leg
                hock = hip + d * (Dm / D)
                hock[1] = hip[1] + d[1]
            ang = math.atan2(d[2], d[0])
            c = (l1 * l1 + Dm * Dm - l2 * l2) / (2 * l1 * max(Dm, 1e-4))
            b = math.acos(min(1, max(-1, c)))
            ang += -b if L[0] == "F" else b                   # elbows point back, knees point forward
            knee = hip + np.array((math.cos(ang) * l1, 0, math.sin(ang) * l1))
            knee[1] = hip[1] + (hock[1] - hip[1]) * 0.5
            for bn, (r0, r1), (p0, p1) in ((L + "1", (j[0], j[1]), (hip, knee)), (L + "2", (j[1], j[2]), (knee, hock)),
                                           (L + "3", (j[2], j[3]), (hock, foot))):
                a0 = math.atan2(r1[2] - r0[2], r1[0] - r0[0])
                a1 = math.atan2(p1[2] - p0[2], p1[0] - p0[0])
                m = np.eye(4)
                m[:3, :3] = ry(a1 - a0)
                m[:3, 3] = p0 - m[:3, :3] @ r0
                M[bn] = m
        self.M = M                                            # where every bone is, for things worn on them
        A = np.stack([M[n][:3] for n in NAMES])               # bones x 3 x 4
        P = np.concatenate([self.rest, np.ones((len(self.rest), 1))], 1)
        out = np.einsum("vb,bij,vj->vi", self.w, A, P, optimize=True)
        co = np.stack([out[:, 1], -out[:, 0], np.maximum(out[:, 2], 0.004)], 1)      # forward becomes -Y; never below ground
        self.me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.me.update()
        hm = M["head"]
        for o, c, sq in self.bits:
            q = hm[:3, :3] @ c + hm[:3, 3]
            o.location = (q[1], -q[0], q[2])
            o.scale = sq
        self.eye_b.inputs["Emission Strength"].default_value = 1.25 * eyes
        self.root.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Scale(max(s, 1e-4), 4)
        q = hm[:3, :3] @ np.array((0.75, 0, 0.92)) + hm[:3, 3]
        self.head = self.root.matrix_world @ Vector((q[1], -q[0], q[2]))

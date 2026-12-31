"""CuboLab stage: one file per episode (tools/explainer/eps/<name>.py) with the sets, the camera, the captions and the sound.

    build(st) -> objects     st.set("mesa", ...) opens a set; everything made afterwards belongs to it
    pose(st, O, t) -> dict   {"pts": {name: world position}, numbers...} for the overlay
    EP = dict(end, shots, title, caps, tags, counter, card, cues, ...)
    python tools/explainer/eps/<name>.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
    python tools/explainer/eps/<name>.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

A set stands on the same desk, 40 units to the right of the one before; only the set in the picture is rendered.
Camera keys: (time, set, target, frame height, azimuth, elevation[, "cut"]); two keys make a move, "cut" jumps.
People (Boneco) look like the ones of the earlier episodes, but they have joints, hands, shoes and a mouth.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
import kit  # noqa: E402
import style_frames as sf  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402,F401
from kit import FPS, ball, lerp, mat, pop, ramp, smooth, text  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402

bpy = kit.bpy
V = Vector
PI = math.pi
T, R = Matrix.Translation, Matrix.Rotation
STEP = 40.0
NAVY = (22, 38, 84)


# ---- shapes ------------------------------------------------------------------------------------------------------
_made = [0]


def _grow():
    """Under two thousandths, a little different for every shape: two faces never lie exactly in each other (that renders as black specks)."""
    _made[0] += 1
    return 0.0018 * (_made[0] * 0.6180339887 % 1)


def box(name, loc, size, *a, **k):
    g = _grow()
    return kit.box(name, loc, tuple(c + min(g, 0.1 * c) for c in size), *a, **k)


def cyl(name, loc, r, *a, **k):
    return kit.cyl(name, loc, r + min(_grow() / 2, 0.05 * r), *a, **k)


def _add(o):
    bpy.context.collection.objects.link(o)
    return o


def mesh(name, vs, fs, m, smooth_shade=True, bevel=0.0, sub=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.update()
    o = _add(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = smooth_shade
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, 3, "ANGLE", math.radians(40)
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    if sub:
        s = o.modifiers.new("sub", "SUBSURF")
        s.levels = s.render_levels = sub
    if m:
        me.materials.append(m)
    return o


def lathe(name, prof, m, loc=(0, 0, 0), seg=48, sub=0):
    """Turn a profile [(radius, z), ...] round the z axis."""
    vs, fs = [], []
    n = len(prof)
    for i in range(seg):
        a = 2 * PI * i / seg
        vs += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            fs.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    o = mesh(name, vs, fs, m, True, 0.0, sub)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.location = loc
    return o


def blob(name, loc, radii, m, seg=32):
    o = ball(name, (0, 0, 0), 1.0, m, seg)
    o.scale = radii
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    return o


def prism(name, poly, depth, m, loc=(0, 0, 0), bevel=0.02, rot=(0, 0, 0)):
    """A flat shape in the x-z plane, thick along y (front at -y)."""
    n = len(poly)
    depth += min(_grow(), 0.1 * depth)
    vs = [(x, -depth / 2, z) for x, z in poly] + [(x, depth / 2, z) for x, z in poly]
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = mesh(name, vs, fs, m, False, bevel)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.location, o.rotation_euler = loc, rot
    return o


def tube(name, pts, r, m, closed=False, taper=None, res=4):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, res, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        sp.points[k].co = (*p, 1.0)
        sp.points[k].radius = taper[k] if taper else 1.0
    sp.use_cyclic_u = closed
    if m:
        cu.materials.append(m)
    return _add(bpy.data.objects.new(name, cu))


def retube(o, pts, taper=None):
    sp = o.data.splines[0]
    for k, p in enumerate(pts):
        sp.points[k].co = (*p, 1.0)
        if taper:
            sp.points[k].radius = taper[k]


def bez(ps, n=24):
    """A smooth line through the points (Catmull-Rom)."""
    ps = [V(p) for p in ps]
    q = [2 * ps[0] - ps[1], *ps, 2 * ps[-1] - ps[-2]]
    out = []
    seg = len(ps) - 1
    for i in range(n + 1):
        u = i / n * seg
        k = min(int(u), seg - 1)
        t = u - k
        a, b, c, d = q[k:k + 4]
        out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def ring(name, loc, r, w, m, rot=(0, 0, 0), seg=48):
    o = tube(name, [(r * math.cos(2 * PI * k / seg), r * math.sin(2 * PI * k / seg), 0) for k in range(seg)], w, m, True)
    o.location, o.rotation_euler = loc, rot
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = _add(bpy.data.objects.new(name, None))
    e.location, e.parent = loc, parent
    return e


def join(name, objs, loc=(0, 0, 0)):
    e = empty(name)
    for o in objs:
        o.parent = e
    e.location = loc
    return e


def family(o):
    return [o] + [x for c in o.children for x in family(c)]


def show(objs, on):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        for x in family(o):
            x.hide_render = x.hide_viewport = not on


def put(o, loc=None, rot=None, s=None):
    if loc is not None:
        o.location = loc
    if rot is not None:
        o.rotation_euler = rot
    if s is not None:
        o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    show(o, s is None or (s if isinstance(s, (int, float)) else min(s)) > 1e-4)
    return o


def glass(name, col=(0.90, 0.97, 1.0), alpha=0.16):
    m = mat(name, col, 0.12, clay=0)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


def copy(o, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """The same shape once more (shares the mesh)."""
    q = _add(o.copy())
    q.parent = None
    q.location, q.rotation_euler, q.scale = loc, rot, (s, s, s)
    return q


def merge(name, objs, sub=0):
    """Several shapes become one object (their modifiers are applied first)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def tint(name, emission=0.0, clay=True):
    """A material that takes the object's .color, so it can change over time."""
    return kit.color_mat(name, emission, clay)


# ---- people ------------------------------------------------------------------------------------------------------
SOFT = 7          # pictures an arm takes for a move that the script makes from one picture to the next (0.3 s)
STEPS = Path(__file__).resolve().parent / "eps" / "steps.json"          # those moves, found by steps.py: {title: [[person, what, which, picture, how far], ...]}


class Boneco:
    """A cube person with joints, about 1.1 tall. face 0 looks at us (-Y), PI/2 to the right (+X)."""
    n = 0
    now, steps = 0, {}

    def __init__(self, M, shirt="accent", skin=1, hair=0, pants=0, you=False, s=1.0, cap=None, long_hair=False):
        Boneco.n += 1
        self.k, self.you, self.seed, self.no = s, you, Boneco.n * 1.37, Boneco.n
        get = lambda q, i: M[q][i] if isinstance(i, int) else i    # noqa: E731
        shirt = M["accent"] if shirt == "accent" else get("shirt", shirt)
        skin, hair, pants = get("skin", skin), get("hair", hair), get("pants", pants)
        self.root = empty("boneco")
        self.body = empty("bbody", parent=self.root)
        self.head = empty("bhead", parent=self.body)
        self.arm = [empty("barm", parent=self.body) for _ in (0, 1)]
        self.leg = [empty("bleg", parent=self.root) for _ in (0, 1)]

        def add(p, o):
            o.parent = p
            return o
        self.torso = add(self.body, box("torso", (0, 0, 0.18), (0.36, 0.22, 0.38), shirt, 0.05))
        for i in (0, 1):
            add(self.arm[i], box("sleeve", (0, 0, -0.13), (0.10, 0.14, 0.30), shirt, 0.03))
            add(self.arm[i], box("hand", (0, 0, -0.305), (0.098, 0.130, 0.085), skin, 0.03))
            add(self.leg[i], box("leg", (0, 0, -0.13), (0.14, 0.17, 0.30), pants, 0.03))
            add(self.leg[i], box("shoe", (0, -0.018, -0.262), (0.148, 0.215, 0.070), M["dark"], 0.03))
        add(self.head, box("skull", (0, 0, 0.18), (0.44, 0.40, 0.38), skin, 0.09))
        self.hair = [add(self.head, box("hair", (0, 0.02, 0.38), (0.46, 0.43, 0.11), hair, 0.04))]
        if long_hair:
            self.hair.append(add(self.head, box("hairb", (0, 0.17, 0.17), (0.47, 0.13, 0.46), hair, 0.05)))
            for q in (-1, 1):
                self.hair.append(add(self.head, box("hairs", (q * 0.215, 0.05, 0.20), (0.06, 0.28, 0.38), hair, 0.03)))
        if cap:
            show(self.hair[0], False)
            self.hair[0].scale = (0, 0, 0)
            add(self.head, box("cap", (0, 0.01, 0.39), (0.475, 0.44, 0.13), cap, 0.055))
            add(self.head, box("peak", (0, -0.27, 0.345), (0.40, 0.17, 0.035), cap, 0.016))
        self.eye = [add(self.head, box("eye", (q * 0.10, -0.202, 0.19), (0.075, 0.02, 0.12), M["eye"], 0.01)) for q in (-1, 1)]
        self.brow = [add(self.head, box("brow", (q * 0.10, -0.206, 0.292), (0.095, 0.022, 0.022), hair, 0.008)) for q in (-1, 1)]
        e = M["eye"]
        arc = lambda a, w: [(w * math.cos(q), 0, a * math.sin(q)) for q in [PI + PI * k / 12 for k in range(13)]]    # noqa: E731
        self.mouths = {
            "smile": [tube("msmile", arc(0.042, 0.070), 0.0105, e)], "sad": [tube("msad", [(x, 0, -z - 0.035) for x, _, z in arc(0.036, 0.060)], 0.0105, e)],
            "flat": [box("mflat", (0, 0, 0), (0.11, 0.02, 0.020), e, 0.008)], "o": [blob("mo", (0, 0, 0), (0.036, 0.012, 0.044), e, 20)],
            "laugh": [prism("mlaugh", [(0.082 * math.cos(q), 0.082 * math.sin(q)) for q in [PI + PI * k / 14 for k in range(15)]], 0.018, e, bevel=0.004),
                      box("mteeth", (0, -0.011, -0.013), (0.135, 0.010, 0.026), M["white"], 0.004)],
            "yawn": [join("myawn", [blob("my", (0, 0, 0), (0.088, 0.014, 0.096), e, 28), blob("mtongue", (0, -0.008, -0.050), (0.052, 0.012, 0.034), mat("tongue", (0.80, 0.30, 0.28)), 20)])], "none": []}
        for k, os_ in self.mouths.items():
            for o in os_:
                o.parent = self.head
                o.location = V(o.location) + V((0, -0.203, 0.075 + (0.028 if k == "laugh" else 0.012 if k in ("smile", "sad") else 0)))
        self.arrow = None
        if you:
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.2, depth=0.32, location=(0, 0, 0), rotation=(PI, 0, PI / 4))
            self.arrow = bpy.context.object
            self.arrow.data.materials.append(M["accent_glow"])
            self.arrow.parent = self.root
        self.last = None

    def set(self, loc, face=0.0, s=1.0, armL=(0.0, 0.05), armR=(0.0, 0.05), legs=(0.0, 0.0), walk=None, look=(0.0, 0.0), tilt=0.0, lean=0.0, side=0.0,
            eyes=1.0, gaze=(0.0, 0.0), mouth="smile", brow=0.0, squash=1.0, t=None, arrow=True, hop=0.0, roll=0.0, pitch=0.0, sit=0.0, yawn=0.0, clear=True):
        """Angles in radians. arm (forward, out); legs forward; look (yaw, pitch up); walk = distance walked in the person's own size.
        t: blinks and breathes by itself. clear: a raised hand goes past the head, not into it."""
        k = self.k * s
        if k <= 1e-4:
            show(self.root, False)
            return self
        show(self.root, True)
        q = {}
        for what, which, f, d in Boneco.steps.get(self.no, ()):
            if f <= Boneco.now < f + SOFT:
                q[what, which] = q.get((what, which), 0.0) - d * (1 - smooth((Boneco.now - f + 1) / (SOFT + 1)))
        if q:
            g = lambda n, v: tuple(c + q.get((n, i), 0.0) for i, c in enumerate(v))          # noqa: E731
            armL, armR, look, legs = g("armL", armL), g("armR", armR), g("look", look), g("legs", legs)
            face, lean, side, tilt, hop, roll, pitch = (v + q.get((n, 0), 0.0) for n, v in (("face", face), ("lean", lean), ("side", side), ("tilt", tilt), ("hop", hop), ("roll", roll), ("pitch", pitch)))
        z = hop
        l0, l1 = legs
        a0, a1 = list(armL), list(armR)
        if walk is not None:
            q = walk * 2 * PI / 0.62
            l0, l1 = 0.62 * math.sin(q), -0.62 * math.sin(q)
            a0[0] -= 0.55 * math.sin(q)
            a1[0] += 0.55 * math.sin(q)
            z += 0.035 * abs(math.cos(q))
        if yawn > 0.02:                                         # a big yawn: mouth open, eyes shut, head back
            mouth, brow = "yawn", max(brow, yawn)
            eyes *= 1 - 0.95 * min(1.0, 1.5 * yawn)
            look = (look[0], look[1] + 0.16 * yawn)
            squash *= 1 + 0.05 * yawn
            self.mouths["yawn"][0].scale = (lerp(0.45, 1, yawn), 1, lerp(0.20, 1, yawn))
        if sit:
            l0 = l1 = 1.45 * sit
        if t is not None:
            q = (t + self.seed) % 3.3
            eyes *= 1 - max(0.0, 1 - abs(q - 0.12) / 0.07)
            squash *= 1 + 0.008 * math.sin(2.2 * t + self.seed)
        # a whole-body turn (roll, pitch) goes round the middle of the body
        self.M = T(V(loc) + V((0, 0, z * k))) @ R(face, 4, "Z") @ T((0, 0, 0.55 * k)) @ R(roll, 4, "Y") @ R(pitch, 4, "X") @ T((0, 0, -0.55 * k)) @ Matrix.Scale(k, 4)
        self.root.matrix_basis = self.M
        B = T((0, 0, 0.30)) @ R(lean, 4, "X") @ R(side, 4, "Y") @ Matrix.Diagonal((1 / math.sqrt(squash), 1 / math.sqrt(squash), squash, 1))
        self.body.matrix_basis = B
        self.H = T((0, 0, 0.37)) @ R(look[0], 4, "Z") @ R(-look[1], 4, "X") @ R(tilt, 4, "Y")
        self.head.matrix_basis = self.H
        self.B = B
        self.A = []
        Hi = self.H.inverted()
        for i, (a, q) in enumerate(((a0, -1), (a1, 1))):
            arm = lambda out: T((q * 0.235, 0, 0.30)) @ R(-q * out, 4, "Y") @ R(-a[0], 4, "X")     # noqa: E731,B023
            if clear and 2.2 < a[0] < 3.9:                      # raised: from here on a positive "out" leads the hand into the head
                out, u = a[1], smooth((a[0] - 2.2) / 0.3)
                while out > -0.9 and q * (Hi @ (arm(out) @ V((0, 0, -0.305)))).x < 0.272:
                    out -= 0.01
                if out < a[1]:                                  # "out" means away from the head again, so that waving stays waving
                    a[1] = lerp(a[1], out - 0.6 * max(0.0, a[1]), u)
            A = arm(a[1])
            self.arm[i].matrix_basis = A
            self.A.append(A)
        for i, (a, q) in enumerate(((l0, -1), (l1, 1))):
            self.leg[i].matrix_basis = T((q * 0.085, 0, 0.30)) @ R(-a, 4, "X")
        for i, q in enumerate((-1, 1)):
            self.eye[i].scale = (1, 1, max(0.10, eyes))
            self.eye[i].location = (q * 0.10 + 0.030 * gaze[0], -0.202, 0.19 + 0.025 * gaze[1])
            self.brow[i].location = (q * 0.10 + 0.010 * gaze[0], -0.206, 0.292 + 0.022 * max(0.0, brow) - 0.012 * max(0.0, -brow))
            self.brow[i].rotation_euler = (0, q * (0.30 * min(0.0, brow) * -1.0 + 0.12 * max(0.0, brow)), 0)
        for n_, os_ in self.mouths.items():
            show(os_, n_ == mouth)
        if self.arrow:
            show(self.arrow, arrow)
            self.arrow.location = (0, 0, 1.42 + 0.05 * math.sin((t or 0.0) * 5.0))
        return self

    def hide(self):
        show(self.root, False)

    def hand(self, i, p=(0, 0, -0.33)):
        """World matrix at the end of an arm (0 image-left when it faces us, 1 image-right); -z runs on along the arm."""
        return self.M @ self.B @ self.A[i] @ T(p)

    def at(self, p):
        """A point in the head's space (0,0,0.18 is the middle of the skull) in the world."""
        return self.M @ self.B @ self.H @ V(p)

    def top(self, dz=0.62):
        return tuple(self.M @ self.B @ self.H @ V((0, 0, dz)))


def yawning(t, t0, d=2.6):
    """How open the mouth is, 0 to 1, for a yawn that starts at t0."""
    u = (t - t0) / d
    return smooth(u / 0.34) * smooth((1 - u) / 0.22) if 0 < u < 1 else 0.0


def crowd(M, n, seed=1, **kw):
    r = random.Random(seed)
    return [Boneco(M, r.randrange(6), r.randrange(5), r.randrange(5), r.randrange(3), s=r.uniform(0.92, 1.05), long_hair=r.random() < 0.4, **kw) for _ in range(n)]


# ---- the stage ---------------------------------------------------------------------------------------------------
class Stage:
    def __init__(self, ep):
        self.ep = ep
        Boneco.steps = {}
        for no, what, which, f, d in (json.loads(STEPS.read_text(encoding="utf-8")) if STEPS.exists() else {}).get(" ".join(ep["title"]), []):
            Boneco.steps.setdefault(no, []).append((what, which, f, d))
        self.sc, self.M = kit.start(ep.get("style", "B"))
        self.sets, self.cur = {}, None
        self.seen = set(bpy.data.objects)
        self.fixed = set(self.seen)
        key = self.M["_key"]
        key.visible_camera = False
        self.lights = [(key, V((-7, -11, 13)), 5.5, 1850.0, (1.0, 0.86, 0.70))]
        for name, p, size, e, col in (("fill", (7, -12, 5.0), 7.0, 400.0, (0.80, 0.90, 1.0)), ("front", (0.5, -17, 7.0), 7.0, 330.0, (1.0, 0.93, 0.86)), ("rim", (5, 5.4, 9.0), 4.0, 420.0, (1.0, 0.80, 0.62))):
            li = bpy.data.lights.new(name, "AREA")
            o = _add(bpy.data.objects.new(name, li))
            o.visible_camera = False
            self.lights.append((o, V(p), size, e, col))
        self.fixed |= {q[0] for q in self.lights}
        self.seen |= self.fixed
        self.shots = ep["shots"]

    def set(self, name, W=5.6, D=4.4, top=(0.86, 0.76, 0.60), wall=(0.40, 0.56, 0.72), k=1.0, light=1.0, floor=True, dark=False):
        """Open a new set. k: how big it is (the lights grow with it); wall None: the open desk."""
        self.close()
        n = len(self.sets)
        x = STEP * (n if n < 5 else 4 - n)                      # the desk reaches 200 to each side: from the sixth set on go left
        S = dict(x=x, k=k, light=light, objs=[], dark=dark)
        self.sets[name] = S
        self.cur = name
        if floor:
            kit.slab(self.M, W, D, top=mat(f"top_{name}", top))
        if wall:                                                # its colour can change: st.sets[name]["wall"].color
            S["wall"] = box("backwall", (0, 5.5 * max(k, 1.0) + D / 2, 14), (STEP * 0.98, 0.4, 60), tint(f"wall_{name}"), 0.0)
            S["wall"].color = (*wall, 1)
        return S

    def close(self):
        """Everything made since the last call belongs to the open set: move it there."""
        new = [o for o in bpy.data.objects if o not in self.seen]
        self.seen |= set(new)
        if self.cur is None:
            self.fixed |= set(new)
            return
        S = self.sets[self.cur]
        if "root" not in S:
            S["root"] = _add(bpy.data.objects.new("set_" + self.cur, None))
            self.seen.add(S["root"])
            S["root"].location = (S["x"], 0, 0)
        for o in new:
            if o.parent is None:
                o.parent = S["root"]
                S["objs"].append(o)

    def w(self, name, p):
        """A point of a set in the world (for the overlay)."""
        return (p[0] + self.sets[name]["x"], p[1], p[2])

    def shot(self, t):
        """(set, target, frame height, az, el, start of the shot)"""
        ks = self.shots
        i = max([j for j, q in enumerate(ks) if q[0] <= t] or [0])
        a = ks[i]
        t0 = next(ks[j][0] for j in range(i, -1, -1) if j == 0 or ks[j][-1] == "cut")
        b = ks[i + 1] if i + 1 < len(ks) else a
        if b[-1] == "cut" or b[1] != a[1] or b is a:
            return a[1], V(a[2]), a[3], a[4], a[5], t0
        u = smooth((t - a[0]) / (b[0] - a[0]))
        return a[1], V(a[2]).lerp(V(b[2]), u), math.exp(lerp(math.log(a[3]), math.log(b[3]), u)), lerp(a[4], b[4], u), lerp(a[5], b[5], u), t0

    def frame(self, t):
        name, tgt, hf, az, el, t0 = self.shot(t)
        Boneco.now = round(t * FPS)
        S = self.sets[name]
        x = V((S["x"], 0, 0))
        for n, q in self.sets.items():
            if q.get("on") != (n == name):
                q["on"] = n == name
                show(q["objs"], n == name)
        for o, p, size, e, col in self.lights:
            k = S["k"]
            o.location = x + p * k
            o.data.size, o.data.energy, o.data.color = size * k, e * k * k * S["light"], col
            o.rotation_euler = (V((0, 0, 1.2 * k)) - p * k).to_track_quat("-Z", "Y").to_euler()
        dist = 44.0 * max(1.0, S["k"])
        fc = self.ep.get("focus", {}).get(name)
        kit.aim(self.M, x + tgt, az=-90 + az, el=el, dist=dist, lens=36.0 * dist / hf, focus=(x + V(fc)) if fc else None)
        self.M["_cam"].data.clip_end = 400
        self.M["_cam"].data.dof.aperture_fstop = self.ep.get("fstop", 3.4) / hf * (dist / 44.0) ** 0
        self.name, self.t0, self.hf = name, t0, hf
        return name


def words(ep, t):
    return max([c[0] for c in ep["caps"] if c[0] <= t] or [0.0])


# ---- running an episode ------------------------------------------------------------------------------------------
def main(ep, build, pose):
    if len(sys.argv) > 2 and sys.argv[2].endswith(".mp4"):
        return hud.run(lambda d, t, row, L: draw(ep, d, t, row, L), ep["cues"], ep["end"])
    st = Stage(ep)

    def b():
        O = build(st)
        st.close()
        for q in st.sets.values():
            show(q["objs"], False)
        for q in bpy.data.materials:
            q.cycles.emission_sampling = "NONE"
        return st.sc, O

    def p(sc, O, i):
        t = i / FPS
        name = st.frame(t)
        out = pose(st, O, t) or {}
        x = st.sets[name]["x"]
        out["pts"] = {k: (q[0] + x, q[1], q[2]) for k, q in out.get("pts", {}).items()}
        out["set"], out["hf"] = name, round(st.hf, 3)
        return out
    kit.run(b, p, int(round(ep["end"] * FPS)))


def one(s):
    """A counter that passes 1 on its way up: 1 VOO, not 1 VOOS."""
    return re.sub(r"(?<![\d.,×] )(?<![\d.,×])\b1 ([A-ZÀ-Ú]+)S\b", lambda m: "1 " + {"VEZE": "VEZ", "MÊ": "MÊS"}.get(m[1], m[1]), s) if s else s


def draw(ep, d, t, row, L):
    """The usual picture: title, captions, tags that follow a point, one counter, the recap card."""
    hud.title(d, ep["title"], size=76, y=120)
    until = ep["card"][0]
    hud.caption(d, t, ep["caps"], until=until)
    p = row["pts"]
    if t < until:
        for q in ep.get("tags", []):
            t0, t1, key, label, fill, ink, dy, size = (*q, *(TEAL, CREAM, -30, 38)[len(q) - 4:])
            if t0 <= t < t1 and key in p and 0.20 < p[key][1] < 0.82 and 0.02 < p[key][0] < 0.98:
                a = hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2)
                hud.tag(d, p[key], label(t, row) if callable(label) else label, size, fill, ink, dy=dy, a=int(255 * a))
        if ep.get("extra"):
            ep["extra"](d, t, row)
        c = ep["counter"](t, row) if ep.get("counter") else None
        if c:
            hud.counter(d, one(c[0]), one(c[1]) if len(c) > 1 else None, fill=c[2] if len(c) > 2 else CREAM, ink=c[3] if len(c) > 3 else INK, size=c[4] if len(c) > 4 else 62)
        if ep.get("note"):
            hud.outlined(d, hud.W // 2, 1806, ep["note"], 30, (255, 240, 220), a=230)
    else:
        hud.card(d, t, until, ep["card"][1], ep["card"][2], y0=ep.get("card_y", 1290))

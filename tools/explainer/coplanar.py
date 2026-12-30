"""Looks for surfaces that lie exactly in each other (they render as black specks or flicker), without rendering anything.

    python3 tools/explainer/coplanar.py <episode> [step in frames]

Two faces looking the same way in the same plane that overlap and that the camera sees. One line per pair of objects: when, which, how large the
overlap is, where it lies in the picture (0 to 1 from the left and from the top). Cure: make one of the two 0.005 or more thicker or shift it."""
import collections
import importlib.util
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE / "eps")]
name, step = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 15
sys.argv = sys.argv[:1]
import bpy              # noqa: E402
import cena             # noqa: E402
from bpy_extras.object_utils import world_to_camera_view        # noqa: E402
from mathutils import Vector as V       # noqa: E402

sp = importlib.util.spec_from_file_location("ep_" + name, HERE / "eps" / (name + ".py"))
ep = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ep)
st = cena.Stage(ep.EP)
O = ep.build(st)
st.close()
faces = {}


def local(me):
    """Corners, normals and areas of the larger faces."""
    if me.name not in faces:
        n = len(me.polygons)
        a = np.empty(n)
        me.polygons.foreach_get("area", a)
        faces[me.name] = [([me.vertices[v].co.copy() for v in me.polygons[i].vertices], me.polygons[i].normal.copy(), i) for i in np.nonzero(a > 3e-4)[0]] if n else []
    return faces[me.name]


def clip(p, q):
    """The part of the flat shape p inside the flat convex shape q (both lists of (x, y), anticlockwise)."""
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        out, side = [], lambda c: (bx - ax) * (c[1] - ay) - (by - ay) * (c[0] - ax)         # noqa: B023
        for c, d in zip(p, p[1:] + p[:1]):
            u, v = side(c), side(d)
            if u >= 0:
                out.append(c)
            if u * v < 0:
                k = u / (u - v)
                out.append((c[0] + k * (d[0] - c[0]), c[1] + k * (d[1] - c[1])))
        p = out
        if len(p) < 3:
            return []
    return p


area = lambda p: 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) if len(p) > 2 else 0.0      # noqa: E731
hits = collections.defaultdict(list)
for f in range(0, int(round(ep.EP["end"] * cena.FPS)), step):
    t = f / cena.FPS
    st.frame(t)
    ep.pose(st, O, t)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    cam = st.sc.camera
    eye = cam.matrix_world.translation
    box = collections.defaultdict(list)
    for o in st.sc.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        W = o.matrix_world
        if abs(W.determinant()) < 1e-7:
            continue
        N = W.to_3x3().inverted().transposed()
        for co, n, i in local(o.data):
            n = (N @ n).normalized()
            w = [W @ c for c in co]
            if n.dot(eye - w[0]) <= 0:
                continue
            d = n.dot(w[0])
            box[tuple(round(c * 400) for c in n), round(d / 5e-4)].append((o, i, w, n, d))
    for (kn, kd), v in box.items():
        w2 = v + box.get((kn, kd + 1), []) if (kn, kd + 1) in box else v
        for a in range(len(v)):
            for b in range(a + 1, len(w2)):
                (o1, i1, p1, n, d1), (o2, i2, p2, _, d2) = v[a], w2[b]
                if abs(d1 - d2) > 1.5e-5:
                    continue
                e = n.orthogonal().normalized()
                g = n.cross(e)
                q1, q2 = [[(c.dot(e), c.dot(g)) for c in p] for p in (p1, p2)]
                r = clip(q1, q2)
                s = area(r)
                if s < 6e-5:
                    continue
                x, y = sum(c[0] for c in r) / len(r), sum(c[1] for c in r) / len(r)
                p = e * x + g * y + n * d1
                k = world_to_camera_view(st.sc, cam, p)
                if not (0 < k.x < 1 and 0 < k.y < 1 and k.z > 0):
                    continue
                ok, loc, *_ = st.sc.ray_cast(dg, eye, (p - eye).normalized())
                if ok and (loc - p).length > 0.004:
                    continue
                hits[" / ".join(sorted((o1.name, o2.name)))].append((t, s, k.x, 1 - k.y))
for k, v in sorted(hits.items(), key=lambda q: -sum(c[1] for c in q[1])):
    m = max(v, key=lambda c: c[1])
    print(f"{name}: {k}  {min(c[0] for c in v):.1f}-{max(c[0] for c in v):.1f} s, {len({c[0] for c in v})} pictures, largest {m[1] * 1e4:.1f} cm2 at {m[0]:.1f} s ({m[2]:.2f}, {m[3]:.2f})")
print(f"{name}: done")

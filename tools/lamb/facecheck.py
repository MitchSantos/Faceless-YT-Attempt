"""Find things that pass through somebody's head (a bundle lifted into a face, a sail somebody walks through).

    python tools/lamb/facecheck.py tools/lamb/eps/viper.py [--step 2] [--near 0.72]

Every second picture is posed. For each head on screen, every part of every other actor is measured: how close does its
surface come to the middle of the head, as a share of the head's radius? 1.0 is touching, below --near is inside the face.
Things worn on that head (hold="paul.head") are left out. "held up" is something carried at the chest (hold="paul.robe")
that hangs in front of the bearer's own face, as when a kneeling person picks it up. One line per person, thing and stretch of time.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--step", type=int, default=2)
ap.add_argument("--near", type=float, default=0.72)
A = ap.parse_args()
spec = Path(A.spec).resolve()
sys.argv = [str(spec)]
sys.path[:0] = [str(spec.parents[1]), str(spec.parents[2] / "explainer")]
s = importlib.util.spec_from_file_location("ep", spec)
mod = importlib.util.module_from_spec(s)
s.loader.exec_module(mod)
EP = mod.EP
import bpy  # noqa: E402
import stage  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

stage._blender()
st = stage.Stage(EP)
sc, _ = st.build()
kind = {n: p.get("kind", "") for n, p in EP.get("props", {}).items()}
SOFT = {"glow", "beam", "flakes", "rain", "stars", "gleam", "nightlight", "stormcloud", "rainbow", "smoke", "dust"}


def tree(o):
    return [o] + [x for c in o.children for x in tree(c)]


dg = bpy.context.evaluated_depsgraph_get()
heads, parts = {}, {}
for n, a in st.A.items():
    if kind.get(n) in SOFT:
        continue
    mine = []
    for o in tree(a["root"]):
        if o.type not in ("MESH", "CURVE", "META"):
            continue
        me = o.evaluated_get(dg).to_mesh()
        if me is None or len(me.polygons) < 2:
            continue
        v = [w.co.copy() for w in me.vertices]
        mine.append((o, BVHTree.FromPolygons(v, [tuple(p.vertices) for p in me.polygons]), v))
    h = a.get("head")
    if h is not None and hasattr(h, "matrix_world"):
        own = {o.name for o in tree(h)}
        best = max((m for m in mine if m[0].name in own), key=lambda m: np.prod(np.ptp(np.array(m[2]), axis=0) + 1e-6), default=None)
        if best is not None:
            q = np.array(best[2])
            heads[n] = (best[0], Vector((q.min(0) + q.max(0)) / 2), float(np.sort(np.ptp(q, axis=0))[0]) / 2)
    parts[n] = [(o, b) for o, b, _ in mine]
seen = {}
for f in range(0, st.n_frames, A.step):
    st.pose_frame(sc, sc.objects, f)
    bpy.context.view_layer.update()
    vis = {}
    for n, ps in parts.items():
        if st.A[n]["root"].matrix_world.to_scale()[0] > 0.05:
            vis[n] = [(o, b, o.matrix_world.copy()) for o, b in ps if not o.hide_render and abs(o.matrix_world.determinant()) > 1e-7]
    for p, (ho, mid, r) in heads.items():
        if p not in vis or ho.hide_render:
            continue
        c, R = ho.matrix_world @ mid, r * min(ho.matrix_world.to_scale())
        v = world_to_camera_view(sc, sc.camera, c)
        if R < 0.03 or not (-0.05 < v.x < 1.05 and 0 < v.y < 1.05 and v.z > 0):
            continue
        for n, ps in vis.items():
            if n == p or str(st.state.get(n, {}).get("hold") or "").startswith(p + ".head"):
                continue
            low = 9.0
            for o, b, m in ps:
                q = b.find_nearest(m.inverted() @ c)[0]
                if q is not None:
                    low = min(low, ((m @ q) - c).length / R)
            up = False
            if str(st.state.get(n, {}).get("hold") or "").startswith(p + ".robe"):
                d = st.A[n]["root"].matrix_world.translation - c
                up = d.z > -0.75 * R and d.xy.length < 4 * R and d.z < 1.5 * R
            if up and low >= A.near:
                seen.setdefault((p, n + " held up"), []).append((f, low))
            if low < A.near:
                seen.setdefault((p, n), []).append((f, low))
out = []
for (p, n), fs in seen.items():
    run = [fs[0]]
    for x in fs[1:] + [(10 ** 9, 0)]:
        if x[0] - run[-1][0] > 6 * A.step:
            out.append((run[0][0], run[-1][0], p, n, min(run, key=lambda q: q[1])))
            run = []
        run.append(x)
print(f"facecheck {EP['slug']}: {len(out)} to look at")
for a, b, p, n, (f, low) in sorted(out):
    print(f"  {a / 24:6.2f}-{b / 24:.2f}s  {n} ({kind.get(n.split()[0], 'person')}) in the head of {p}, worst {low:.2f} at {f / 24:.2f}s")

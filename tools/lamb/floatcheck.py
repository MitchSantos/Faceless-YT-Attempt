"""Find things that hang in the air with nothing under them, nothing beside them and no hand on them, near a person or not.

    python tools/lamb/floatcheck.py tools/lamb/eps/nets.py [--step 12] [--gap 0.05]

Every twelfth picture is posed. A thing on screen that keeps still, starts more than 7 cm above the ground and touches
neither a hand, a person nor any other thing is reported for every stretch of half a second or more. Skies, lights and
flying things are left out.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--step", type=int, default=12)
ap.add_argument("--gap", type=float, default=0.05)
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
SOFT = {"glow", "beam", "flakes", "rain", "stars", "gleam", "nightlight", "stormcloud", "rainbow", "smoke", "dust", "heart", "puff", "sparkle", "sun", "moon", "cloud", "bird", "dove", "birds", "star", "sky"}


def tree(o):
    return [o] + [x for c in o.children for x in tree(c)]


dg = bpy.context.evaluated_depsgraph_get()
parts = {}
for n, a in st.A.items():
    if kind.get(n) in SOFT:
        continue
    for o in tree(a["root"]):
        if o.type not in ("MESH", "CURVE", "META"):
            continue
        me = o.evaluated_get(dg).to_mesh()
        if me is None or len(me.polygons) < 2:
            continue
        v = [w.co.copy() for w in me.vertices]
        low = v[:: max(1, len(v) // 60)]
        parts.setdefault(n, []).append((o, BVHTree.FromPolygons(v, [tuple(p.vertices) for p in me.polygons]), low))
who = [n for n, a in st.A.items() if a.get("kind") == "person" and a.get("hands")]
last, seen = {}, {}
for f in range(0, st.n_frames, A.step):
    st.pose_frame(sc, sc.objects, f)
    bpy.context.view_layer.update()
    vis = {}
    for n, ps in parts.items():
        if st.A[n]["root"].matrix_world.to_scale()[0] > 0.05:
            q = [(o, b, o.matrix_world.copy(), low) for o, b, low in ps if not o.hide_render and abs(o.matrix_world.determinant()) > 1e-7]
            if q:
                vis[n] = q
    hands = [(st.A[p]["root"].matrix_world.to_scale()[0], o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)) for p in who if p in vis for o in st.A[p]["hands"].values()]
    box = {n: (w.min(0), w.max(0)) for n, ps in vis.items() for w in [np.array([(m @ v)[:] for _, _, m, low in ps for v in low])]}
    for n, ps in vis.items():
        if n in who or st.A[n].get("kind") in ("person", "pip", "lamb"):
            continue
        pts = np.array([(m @ v)[:] for _, _, m, low in ps for v in low])
        lo, hi = pts.min(0), pts.max(0)
        c = Vector((lo + hi) / 2)
        was, last[n] = last.get(n), c
        if lo[2] < 0.07 or was is None or (c - was).length > 0.012 * A.step:
            continue
        v = world_to_camera_view(sc, sc.camera, c)
        if not (0 < v.x < 1 and 0 < v.y < 1 and v.z > 0):
            continue
        ds = [] if not hands else [((m @ q) - w).length - 0.06 * k for k, w in hands for _, b, m, _ in ps for q in [b.find_nearest(m.inverted() @ w)[0]] if q is not None]
        if ds and min(ds) < A.gap:
            continue
        touch = False
        for o2, qs in vis.items():
            if o2 == n or touch or (box[o2][0] > hi + 0.12).any() or (box[o2][1] < lo - 0.12).any():
                continue
            for _, b, m, low in qs:
                i = m.inverted()
                for x in pts[:: max(1, len(pts) // 90)]:
                    q = b.find_nearest(i @ Vector(x))[0]
                    if q is not None and ((m @ q) - Vector(x)).length < 0.05:
                        touch = True
                        break
                if touch:
                    break
                for _, b2, m2, _ in ps:
                    j = m2.inverted()
                    if any(((m2 @ q) - (m @ y)).length < 0.05 for y in low for q in [b2.find_nearest(j @ (m @ y))[0]] if q is not None):
                        touch = True
                        break
                if touch:
                    break
        if not touch:
            seen.setdefault(n, []).append((f, float(lo[2])))
out = []
for n, fs in seen.items():
    run = [fs[0]]
    for x in fs[1:] + [(10 ** 9, 0)]:
        if x[0] - run[-1][0] > 2 * A.step:
            if run[-1][0] - run[0][0] >= 12:
                out.append((run[0][0], run[-1][0], n, max(q[1] for q in run)))
            run = []
        run.append(x)
print(f"floatcheck {EP['slug']}: {len(out)} to look at")
for a, b, n, z in sorted(out):
    print(f"  {a / 24:6.2f}-{b / 24:.2f}s  {n} ({kind.get(n, '?')}) {z:.2f} above the ground")

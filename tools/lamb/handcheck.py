"""Find things that hang in the air in front of somebody whose hands are somewhere else (bread at the chest, hands below).

    python tools/lamb/handcheck.py tools/lamb/eps/ravens.py [--step 6] [--gap 0.05] [--big 0.75]

Every sixth picture is posed. A thing on screen, smaller than --big, close to a person and between the floor and that
person's chin is reported when no hand of anybody comes within --gap of its surface, nothing lies right under it and it is
not moving. Things that are worn (belt, crown, bag on the back) are normal hits. One line per thing, person and stretch of
time, only stretches of half a second or more.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--step", type=int, default=6)
ap.add_argument("--gap", type=float, default=0.05)
ap.add_argument("--big", type=float, default=0.75)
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
SOFT = {"glow", "beam", "flakes", "rain", "stars", "gleam", "nightlight", "stormcloud", "rainbow", "smoke", "dust", "heart", "puff", "sparkle"}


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
    people = []
    for p in who:
        if p in vis:
            k = st.A[p]["root"].matrix_world.to_scale()[0]
            h = st.A[p]["head"].matrix_world.translation
            people.append((p, k, st.A[p]["robe"].matrix_world.translation.copy(), h.copy(), [o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8) for o in st.A[p]["hands"].values()]))
    for n, ps in vis.items():
        if n in who:
            continue
        pts = np.array([(m @ v)[:] for _, _, m, low in ps for v in low])
        lo, hi = pts.min(0), pts.max(0)
        c = Vector((lo + hi) / 2)
        was, last[n] = last.get(n), c
        if max(hi - lo) > A.big or lo[2] < 0.05 or was is None or (c - was).length > 0.012 * A.step:
            continue
        v = world_to_camera_view(sc, sc.camera, c)
        if not (0 < v.x < 1 and 0 < v.y < 1 and v.z > 0):
            continue
        near = [(((c.xy - r.xy).length), p, k, h) for p, k, r, h, _ in people if (c.xy - r.xy).length < 0.60 * k and c.z < h.z]
        if not near:
            continue
        gap = min(((m @ q) - w).length - 0.06 * k for _, k, _, _, hs in people for w in hs for _, b, m, _ in ps for q in [b.find_nearest(m.inverted() @ w)[0]] if q is not None)
        if gap < A.gap:
            continue
        under = False
        for x in pts[np.argsort(pts[:, 2])[:6]]:
            for o2, qs in vis.items():
                if o2 == n or under:
                    continue
                for _, b, m, _ in qs:
                    i = m.inverted()
                    a, d = i @ Vector((x[0], x[1], x[2] + 0.03)), i.to_3x3() @ Vector((0, 0, -1))
                    hit = b.ray_cast(a, d.normalized())[0]
                    if hit is not None and x[2] + 0.03 - (m @ hit).z < 0.08:
                        under = True
                        break
        if not under:
            seen.setdefault((n, min(near)[1]), []).append((f, gap))
out = []
for (n, p), fs in seen.items():
    run = [fs[0]]
    for x in fs[1:] + [(10 ** 9, 0)]:
        if x[0] - run[-1][0] > 2 * A.step:
            if run[-1][0] - run[0][0] >= 12:
                out.append((run[0][0], run[-1][0], p, n, max(run, key=lambda q: q[1])))
            run = []
        run.append(x)
print(f"handcheck {EP['slug']}: {len(out)} to look at")
for a, b, p, n, (f, gap) in sorted(out):
    h = st.A[n]
    print(f"  {a / 24:6.2f}-{b / 24:.2f}s  {n} ({kind.get(n, '?')}) in front of {p}, nearest hand {gap:.2f} away at {f / 24:.2f}s")

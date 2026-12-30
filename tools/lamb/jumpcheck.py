"""Find people and things that jump from one place to another inside a shot (a sword that changes hands by itself).

    python tools/lamb/jumpcheck.py tools/lamb/eps/abigail.py [--far 0.16]

Every picture is posed. Printed is whatever is on screen in two pictures in a row, with no cut between them, and moves
further than --far from one to the next.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--far", type=float, default=0.16)
ap.add_argument("--raw", action="store_true", help="without the hand-over glide, as episodes up to EP75 were rendered")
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

stage._blender()
if A.raw:
    stage.Stage.hand_over = lambda self, t: False
st = stage.Stage(EP)
sc, _ = st.build()
kind = {n: p.get("kind", "") for n, p in EP.get("props", {}).items()}


def tree(o):
    return [o] + [x for c in o.children for x in tree(c)]


parts = {n: [o for o in tree(a["root"]) if o.type in ("MESH", "CURVE", "META")][:40] for n, a in st.A.items() if kind.get(n) not in ("glow", "beam", "flakes", "rain", "stars")}
MID = {o.name: sum((Vector(c) for c in o.bound_box), Vector()) / 8 for ps in parts.values() for o in ps}
prev, cam0, step = {}, None, {}
for f in range(st.n_frames):
    st.pose_frame(sc, sc.objects, f)
    bpy.context.view_layer.update()
    cam = sc.camera.matrix_world.copy()
    cut = cam0 is None or any((f - 1) / 24 < u + 1e-4 and u - 1e-4 <= f / 24 for u in st.cuts) or (cam.translation - cam0.translation).length > 0.25 or cam.to_quaternion().rotation_difference(cam0.to_quaternion()).angle > 0.12
    now = {}
    for n, ps in parts.items():
        if st.A[n]["root"].matrix_world.to_scale()[0] < 0.2:         # not there yet, or shrinking away
            continue
        q = [o.matrix_world @ MID[o.name] for o in ps if not o.hide_render and abs(o.matrix_world.determinant()) > 1e-6]
        if q:
            now[n] = sum(q, Vector()) / len(q)
    if not cut:
        for n in now.keys() & prev.keys():
            d = (now[n] - prev[n]).length
            step[n, f] = d, None, None
            if d > A.far:
                c = [world_to_camera_view(sc, sc.camera, p) for p in (prev[n], now[n])]
                if any(-0.05 < x.x < 1.05 and -0.05 < x.y < 1.05 and x.z > 0 for x in c):
                    step[n, f] = d, prev[n], now[n]
    prev, cam0 = now, cam
near = lambda n, f: step.get((n, f), (0,))[0]
hits = sorted((f, n, d, a, b) for (n, f), (d, a, b) in step.items() if a is not None and d > 2.2 * max(near(n, f - 1), near(n, f + 1)))   # a fast swing is not a jump
print(f"jumpcheck {EP['slug']}: {len(hits)} to look at")
for f, n, d, a, b in hits[:40]:
    print(f"  {f / 24:6.2f}s picture {f}  {n} ({kind.get(n, 'person')})  {d:.2f}  from ({a.x:.2f}, {a.y:.2f}, {a.z:.2f}) to ({b.x:.2f}, {b.y:.2f}, {b.z:.2f})")

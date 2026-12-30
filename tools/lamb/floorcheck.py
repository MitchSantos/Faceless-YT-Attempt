"""Find people and things that hover over the ground or sink into it, before a render is paid for.

    python tools/lamb/floorcheck.py tools/lamb/eps/damascus.py [--step 0.5]

Every sampled picture, a ray goes down from the lowest edge of each person and each loose thing to whatever is below it.
Printed is what stands still over nothing (HOVERS) or lies partly under the ground (SUNK) for a second or longer, on screen.
Things that fly or shine (light, clouds, birds, water) are left out by kind.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--step", type=float, default=0.5)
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
st = stage.Stage(EP)
sc, _ = st.build()
AIR = {"glow", "beam", "sunball", "moonball", "flakes", "star", "stars", "cloud", "stormcloud", "rainbow", "rain", "lightning", "hearts", "lake", "flood", "wave", "stream", "mud", "road", "lane"}
SETK = {"dune", "sinai", "mountain", "hill", "boulder", "bush", "olive", "palm", "tree", "house", "openhouse", "jericho", "camptent", "wall", "field", "wheat", "river", "sea", "shore"}
kind = {n: p.get("kind", "") for n, p in EP.get("props", {}).items()}
dg = bpy.context.evaluated_depsgraph_get()


def tree(o):
    return [o] + [x for c in o.children for x in tree(c)]


parts = {}
for n, a in st.A.items():
    if kind.get(n) in AIR | SETK:
        continue
    ps = []
    for o in tree(a["root"]):
        if o.type not in ("MESH", "CURVE", "META") or o.name.split(".")[0].endswith(("hair", "_fur")):
            continue
        me = o.evaluated_get(dg).to_mesh()
        if me is None or not len(me.vertices):
            continue
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        ps.append((o, v.reshape(-1, 3)))
    parts[n] = ps
mine = {n: {o.name for o in tree(st.A[n]["root"])} for n in parts}
hits, step = {}, A.step
for t in np.arange(0.1, st.n_frames / 24, step):
    st.pose_frame(sc, sc.objects, int(t * 24))
    bpy.context.view_layer.update()
    d2 = bpy.context.evaluated_depsgraph_get()
    for n, ps in parts.items():
        w = []
        for o, v in ps:
            m = np.array(o.matrix_world, np.float32)
            if abs(np.linalg.det(m[:3, :3])) < 1e-7 or o.hide_render:
                continue
            w.append(v @ m[:3, :3].T + m[:3, 3])
        if not w:
            continue
        w = np.concatenate(w)
        lo = w[w[:, 2].argmin()]
        c = world_to_camera_view(sc, sc.camera, Vector(lo))
        if not (0 < c.x < 1 and 0 < c.y < 1 and c.z > 0):
            continue
        sunk = float((w[:, 2] < -0.015).mean())
        if sunk > 0.06 or (n not in kind and lo[2] < -0.06):
            hits.setdefault((n, "SUNK"), []).append((t, sunk if n in kind else -lo[2], (round(float(w[:, 0].mean()), 2), round(float(w[:, 1].mean()), 2), round(float(lo[2]), 3))))
            continue
        if st.state[n].get("hold"):
            continue
        edge = w[w[:, 2] < lo[2] + 0.012]
        gap = []
        for p in edge[:: max(1, len(edge) // 14)][:16]:
            z = float(lo[2]) + 0.14                                  # start a little above: a loaf may sit slightly inside its plate
            for _ in range(40):
                ok, loc, _n, _i, ob, _m = sc.ray_cast(d2, Vector((float(p[0]), float(p[1]), z)), Vector((0, 0, -1)))
                if not ok or ob.original.name not in mine[n]:
                    break
                z = loc.z - 0.0005
            gap.append(float(lo[2]) - loc.z if ok else max(float(lo[2]), 0.0))
        g = min(gap)
        if g > 0.028:
            hits.setdefault((n, "HOVERS"), []).append((t, g, (round(float(w[:, 0].mean()), 2), round(float(w[:, 1].mean()), 2), round(float(lo[2]), 3))))
out = []
for (n, what), h in hits.items():
    run = [h[0]]
    for x in h[1:] + [(1e9, 0, (0, 0, 0))]:
        same = x[0] - run[-1][0] < 1.6 * step and (what == "SUNK" or abs(x[2][2] - run[-1][2][2]) < 0.02)
        if same:
            run.append(x)
            continue
        if run[-1][0] - run[0][0] >= 0.99:
            out.append((run[0][0], run[-1][0], what, n, kind.get(n, "person"), max(r[1] for r in run), run[0][2]))
        run = [x]
print(f"floorcheck {EP['slug']}: {len(out)} to look at")
for a, b, what, n, k, g, p in sorted(out):
    print(f"  {a:5.1f}-{b:5.1f}s  {what:6s} {n} ({k})  {g:.2f}  at {p}")

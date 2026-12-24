"""Find models that pass through each other, before a render is paid for.

    python tools/ci/clipcheck.py tools/lamb/eps/lepers.py [--step 0.25] [--min 0.04]
    python tools/ci/clipcheck.py tools/horror/eps/lantern.py

Every sampled frame, each actor or prop is tested against every other one, part by part: how deep do the vertices of one
sit inside the other, and is that spot on screen? Prints one line per pair and shot with the worst depth. Touching (a hug,
a hand on a head) is fine; the limit is how deep. An episode can allow a pair: EP["clip_ok"] = [("boat", "*"), ("a", "b")].
Exit code 1 when anything is over the limit.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("spec")
ap.add_argument("--step", type=float, default=0.25)
ap.add_argument("--min", type=float, default=0.045)
ap.add_argument("--range", default=None, help="t0-t1 seconds")
A = ap.parse_args()
spec = Path(A.spec).resolve()
sys.argv = [str(spec)]
sys.path[:0] = [str(spec.parents[1]), str(spec.parents[2] / "explainer")]
s = importlib.util.spec_from_file_location("ep", spec)
mod = importlib.util.module_from_spec(s)
s.loader.exec_module(mod)
EP = mod.EP
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

horror = "horror" in str(spec)
if horror:
    import nstage as stage
    st = stage.Stage(EP)
    sc, O = st.build()
    pose, groups = st.pose, st.clip_groups()
else:
    import stage
    stage._blender()
    st = stage.Stage(EP)
    sc, O = st.build()
    pose = st.pose_frame
    groups = {n: a["root"] for n, a in st.A.items()}
SOFT = {"lake", "flood", "stormcloud", "star", "rainbow", "mud", "wave", "road"}     # water, sky, ground: contact is meant
soft = {n for n, p in EP.get("props", {}).items() if p.get("kind") in SOFT} if not horror else set()


if not horror:                                    # scenery: people should not stand inside hills, trees or houses
    own = {id(r) for r in groups.values()}
    skip = ("base", "ground", "plinth", "road", "sky", "sun", "cloud", "stone", "Plane", "lake", "stream", "back", "desk", "floor", "mud")
    for o in list(bpy.data.objects):
        n = o.name.split(".")[0]
        if o.parent is None and o.type in ("MESH", "EMPTY") and not any(o == r for r in groups.values()) and not n.startswith(skip):
            groups["~" + o.name] = o


def tree(o):
    out = [o]
    for c in o.children:
        out += tree(c)
    return out


def thin(v):
    """How thick a flat board, wall or roof is (0.0 for anything that is not a big flat thing)."""
    e = sorted(v.max(0) - v.min(0))
    return float(e[0]) if e[0] < 0.16 and e[1] > 0.45 else 0.0


dg = bpy.context.evaluated_depsgraph_get()
parts = {}
for name, root in groups.items():
    ps = []
    for o in (tree(root) if not isinstance(root, list) else [x for r in root for x in tree(r)]):
        if o.type not in ("MESH", "CURVE", "META") or o.name.split(".")[0].endswith(("hair", "_fur")):
            continue
        me = o.evaluated_get(dg).to_mesh()
        if me is None or len(me.polygons) < 4:
            continue
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        ps.append((o, v, [tuple(p.vertices) for p in me.polygons], v if len(v) < 700 else v[:: max(1, len(v) // 700)], thin(v)))
    parts[name] = ps
ok = {frozenset(p) for p in EP.get("clip_ok", []) if "*" not in p}
star = {x for p in EP.get("clip_ok", []) if "*" in p for x in p if x != "*"}
held = {frozenset((n, str(k.get("hold", "")).split(".")[0])) for n, k in EP.get("props", {}).items() if k.get("hold")} if not horror else set()
names = [n for n in parts if n not in soft and n not in star and parts[n]]


def world(name):
    out = []
    for o, v, f, few, th in parts[name]:
        m = np.array(o.matrix_world, np.float32)
        if abs(np.linalg.det(m[:3, :3])) < 1e-7 or o.hide_render:
            continue
        w = v @ m[:3, :3].T + m[:3, 3]
        out.append(dict(o=o, w=w, f=f, few=few @ m[:3, :3].T + m[:3, 3], lo=w.min(0), hi=w.max(0), bvh=None, th=th))
    return out


def depth(a, b):
    """Deepest vertex of a inside b (closed parts, outward normals)."""
    k = ((a["few"] > b["lo"]) & (a["few"] < b["hi"])).all(1)
    if not k.any():
        return 0.0, None
    if b["bvh"] is None:
        b["bvh"] = BVHTree.FromPolygons([Vector(x) for x in b["w"]], b["f"])
    best, at = 0.0, None
    for p in a["few"][k]:
        q, n, _, d = b["bvh"].find_nearest(Vector(p))
        if q is not None and (Vector(p) - q).dot(n) < 0 and d > best:
            best, at = d, Vector(p)
    return best, at


def through(a, b):
    """Does a stick out on both sides of the flat board b?"""
    m = np.array(b["o"].matrix_world, np.float32)
    k = (a["w"] - m[:3, 3]) @ np.linalg.inv(m[:3, :3]).T
    c = (b["w"] - m[:3, 3]) @ np.linalg.inv(m[:3, :3]).T
    lo, hi = c.min(0), c.max(0)
    i = int(np.argmin(hi - lo))
    j = [x for x in range(3) if x != i]
    k = k[((k[:, j] > lo[j]) & (k[:, j] < hi[j])).all(1)]
    return len(k) > 0 and k[:, i].min() < lo[i] - 0.01 and k[:, i].max() > hi[i] + 0.01


def shot(t):
    if horror:
        return 0
    for j, sh in enumerate(EP["shots"]):
        if sh[0] is None or t < st.T(sh[0]):
            return j
    return len(EP["shots"]) - 1


t0, t1 = (map(float, A.range.split("-")) if A.range else (0, st.n_frames / 24))
worst = {}
for t in np.arange(t0, t1, A.step):
    pose(sc, O, int(t * 24))
    bpy.context.view_layer.update()
    W = {n: world(n) for n in names}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a[0] == b[0] == "~" or frozenset((a, b)) in ok or frozenset((a, b)) in held:
                continue
            for x in W[a]:
                for y in W[b]:
                    if (x["lo"] > y["hi"]).any() or (y["lo"] > x["hi"]).any():
                        continue
                    for p, q in ((x, y), (y, x)):
                        d, at = depth(p, q)
                        slab = q["th"] and d > 0.3 * q["th"] and through(p, q)       # a head in a ceiling: never deep, but out at the other side
                        if d < A.min and not slab:
                            continue
                        c = world_to_camera_view(sc, sc.camera, at)
                        if not (-0.05 < c.x < 1.05 and -0.05 < c.y < 1.05 and c.z > 0):
                            continue
                        k = (a, b, shot(t))
                        if d > worst.get(k, (0,))[0]:
                            old = worst.get(k)
                            worst[k] = (d, t, p["o"].name, q["o"].name, old[4] if old else t)
print(f"clipcheck {EP['slug']}: {len(names)} models, {len(worst)} problem(s)")
for (a, b, sh), (d, t, x, y, first) in sorted(worst.items(), key=lambda kv: -kv[1][0]):
    print(f"  {d * 100:5.1f} cm  {a} x {b}  shot {sh}  worst {t:.2f}s (from {first:.2f}s)  {x} in {y}")
sys.exit(1 if worst else 0)

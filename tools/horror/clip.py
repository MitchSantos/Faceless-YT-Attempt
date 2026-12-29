"""Clipping test for a decision story: does the wolf, the lantern, the tall one or the camera touch anything solid?
    python tools/horror/clip.py wolf [step] [t0 t1]      (parts can run side by side)
Moving things are tested against the scenery (stems, statues, house, gate, rocks), each other, and the road."""
import importlib.util
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dstage  # noqa: E402

s = importlib.util.spec_from_file_location("ep_" + sys.argv[1], HERE / "eps" / f"{sys.argv[1]}.py")
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
st = dstage.Stage(m.EP)
step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
span = [int(float(x) * 24) for x in sys.argv[3:5]] if len(sys.argv) > 4 else None
st.build()
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
if "movers" in m.EP:                                       # an episode can name its own moving things and what they may touch
    moving, free = m.EP["movers"](st)
    if os.environ.get("CLIP_ALL"):                          # the whole set counts, whatever the episode asks to leave out (more false alarms, nothing missed)
        free = tuple(q for q in os.environ["CLIP_ALL"].split(",") if q not in ("", "1")) or ("\0",)
    mine = {o.name for v in moving.values() for o in v} | {o.name for o in bpy.data.objects if o.name.startswith(free)}
else:
    moving = {"wolf": [st.wolf.ob], "lantern": st.ch.parts, "tall": [o for o in fam(st.tall)[1:]]}
    mine = {o.name for v in moving.values() for o in v} | {b[0].name for b in st.wolf.bits} | {st.ch.stick.name}
SKIP = ("fog", "ground", "Plane", "road", "yard", "mud", "litter", "tuft", "fern", "leaf", "handprint", "house_glow", "Cube")
trees, solid = {}, []
TRUNK = m.EP.get("trunks", ())                               # of these only the first material counts: needles and twigs are flat
SHEETS, INSIDE = m.EP.get("sheets", ((), (0, 0, 0)))          # open panels (a car door) and a point on their free side
LIVE = m.EP.get("live", False)                             # the scenery itself moves or is swapped between shots
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE") or o.name in mine or o.name.startswith(SKIP) or (o.parent and o.parent.name.startswith("wolf")):
        continue
    key = o.data.name
    if key not in trees:
        me = o.evaluated_get(dg).to_mesh()
        v = [x.co.copy() for x in me.vertices]
        f = [tuple(p.vertices) for p in me.polygons if o.name[:6] != "bamboo" or (p.material_index < 2 and len(p.vertices) == 4)]   # stems only: twigs and leaves are flat
        if TRUNK and o.name.startswith(TRUNK):
            f = [tuple(p.vertices) for p in me.polygons if p.material_index == 0]
        if not f:
            continue
        if o.name.startswith(SHEETS):
            q = o.matrix_world.inverted() @ Vector(INSIDE)
            f = [p if (v[p[1]] - v[p[0]]).cross(v[p[2]] - v[p[0]]).dot(q - v[p[0]]) > 0 else p[::-1] for p in f]
        c_ = np.array([tuple(x) for x in v])
        trees[key] = (BVHTree.FromPolygons(v, f), max(x.length for x in v), c_.min(0) - 0.26, c_.max(0) + 0.26)
    solid.append((o, o.matrix_world.inverted_safe(), o.matrix_world.translation.copy(), trees[key][1] * max(o.matrix_world.to_scale()), key))
rv = None
if "road" in bpy.data.objects:
    road = bpy.data.objects["road"]
    rm = road.evaluated_get(dg).to_mesh()
    rv = np.array([tuple(road.matrix_world @ x.co) for x in rm.vertices])
every = sum(1 for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.name.startswith(SKIP) and o.name not in {q.name for v in moving.values() for q in v})
print(len(solid), "solid things of", every, flush=True)
if len(solid) < 0.6 * every:
    print("WARNING: most of the set is left out of this test. Run it again with CLIP_ALL=1", flush=True)
bad = {}
for i in range(span[0] if span else 0, min(st.n_frames, span[1]) if span else st.n_frames, max(1, int(step * 24))):
    f = st.F[i]
    if f["still"]:
        continue
    st.pose(st.sc, {}, i)
    bpy.context.view_layer.update()
    pts = {}
    for n, obs in moving.items():
        P = []
        for o in obs:
            if o.hide_render or o.matrix_world.translation.length > 290 or o.data is None or o.type not in ("MESH", "CURVE"):
                continue
            d = o.data
            if o.type == "CURVE":
                P += [tuple(o.matrix_world @ Vector(p.co[:3])) for sp in d.splines for p in sp.points]
                continue
            k = len(d.vertices)
            v = np.empty(k * 3, np.float32)
            d.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            v = v[:29264:9] if n == "wolf" else v[:st.horse.n_body:12] if n == "horse" else v[::5]               # the body, not the tips of the fur
            mw = np.array(o.matrix_world)
            P += list(map(tuple, v @ mw[:3, :3].T + mw[:3, 3]))
        pts[n] = np.array(P) if P else np.zeros((0, 3))
        if len(pts[n]) > 9000:                                  # enough points to notice anything, few enough to finish
            pts[n] = pts[n][np.random.default_rng(i).permutation(len(pts[n]))[:9000]]
    pts["camera"] = np.array([tuple(st.cam_o.matrix_world.translation)])
    for n, P in pts.items():
        P = P[P[:, 1] > -80] if len(P) else P                   # spare bodies wait far away: leave those out, test the rest
        if not len(P):
            continue
        lo, hi = P.min(0), P.max(0)
        c, r = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2
        for o, inv, loc, rad, key in solid:
            if LIVE:
                if o.hide_render or o.matrix_world.translation.length > 290:
                    continue
                if abs(o.matrix_world.determinant()) < 1e-12:    # shrunk to nothing: not in the picture
                    continue
                inv, loc = o.matrix_world.inverted(), o.matrix_world.translation
            if (np.array(loc) - c)[0:2] @ (np.array(loc) - c)[0:2] > (rad + r + 0.2) ** 2:
                continue
            w, sc = 0.0, max(o.matrix_world.to_scale())
            near = P[((P - np.array(loc)) ** 2).sum(1) < (rad + 0.05 if n != "camera" else rad + 0.2) ** 2]
            im = np.array(inv)                                   # only points near the thing's own box can be within reach of it
            near = near @ im[:3, :3].T + im[:3, 3]
            near = near[((near > trees[key][2]) & (near < trees[key][3])).all(1)]
            for p in near:
                q = Vector(p)
                h = trees[key][0].find_nearest(q, 0.25 if n != "camera" else 0.12)
                if h[0] is None:
                    continue
                dd = (q - h[0]).dot(h[1])
                if n == "camera" or dd < 0:
                    w = max(w, h[3] * sc if n != "camera" else 0.12 - h[3] * sc)
            if w > 0.02:
                e = world_to_camera_view(st.sc, st.cam_o, Vector(c))
                k = (n, o.name.split(".")[0])
                if w > bad.get(k, (0,))[0]:
                    bad[k] = (w, i / 24, o.name, -0.3 < e.x < 1.3 and e.z > 0)
        if rv is not None and n in ("wolf", "lantern") and P[:, 2].min() < 1:
            low = P[P[:, 2] < lo[2] + 0.03]
            g = np.array([rv[np.argmin((rv[:, 0] - a) ** 2 + (rv[:, 1] - b) ** 2), 2] for a, b in low[::7, :2]])
            sink = float((g - low[::7, 2]).max()) if len(g) else 0
            if sink > 0.025 and P[:, 1].max() < 73.5 and sink > bad.get((n, "road"), (0,))[0]:
                bad[(n, "road")] = (sink, i / 24, "road", True)
    for a, b, *lim in m.EP.get("pairs", ()):                    # moving things that must not run into each other
        P = pts.get(a, np.zeros((0, 3)))
        P = P[P[:, 1] > -80] if len(P) else P
        if not len(P):
            continue
        lo, hi = P.min(0) - 0.02, P.max(0) + 0.02
        for o in moving[b]:
            if o.hide_render or o.matrix_world.translation.length > 290 or o.type != "MESH" or len(o.data.polygons) < 4 or len(o.data.polygons) > 60000:
                continue
            k = len(o.data.vertices)
            v = np.empty(k * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            mw = np.array(o.matrix_world)
            v = v.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
            if (v.min(0) > hi).any() or (v.max(0) < lo).any():
                continue
            near = P[((P > v.min(0)) & (P < v.max(0))).all(1)]
            if not len(near):
                continue
            bv, w = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(q.vertices) for q in o.data.polygons]), 0.0
            for q in near:
                h = bv.find_nearest(Vector(q), 0.25)
                if h[0] is not None and (Vector(q) - h[0]).dot(h[1]) < 0:
                    # really inside: a line in any direction has to leave through a wall
                    if all(bv.ray_cast(Vector(q), Vector(d))[0] is not None for d in ((1, 0.1, 0.2), (-1, 0.2, 0.1), (0.1, 1, -0.2), (0.2, -1, 0.1), (0.1, 0.2, 1), (0.2, 0.1, -1))):
                        w = max(w, h[3])
            if w > (lim[0] if lim else 0.012):
                k = (a, b + ":" + o.name.split(".")[0])
                if w > bad.get(k, (0,))[0]:
                    e = world_to_camera_view(st.sc, st.cam_o, Vector((lo + hi) / 2))
                    bad[k] = (w, i / 24, o.name, -0.3 < e.x < 1.3 and e.z > 0)
    A, B = pts.get("wolf", []), pts.get("lantern", [])
    if len(A) and len(B) and st.F[i]["t"] > 0:
        d = min(np.linalg.norm(A - b, axis=1).min() for b in B[::9])
        if d < 0.02:
            bad[("wolf", "lantern")] = (0.02, i / 24, "", True)
for k, v in sorted(bad.items(), key=lambda x: -x[1][0]):
    print(f"{v[0] * 100:5.1f} cm  {k[0]} x {k[1]}  at {v[1]:.2f}s  {'on screen' if v[3] else 'off screen'}  ({v[2]})")
print("clip check done:", len(bad), "contact(s)")

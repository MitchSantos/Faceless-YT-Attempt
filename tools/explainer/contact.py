"""Looks for hands inside heads or bodies and for feet off the floor, without rendering anything.

    python3 tools/explainer/contact.py <episode> [step in frames]

Prints one line per finding: when, who (number in the order of building), what, how deep or how high in the person's own size (a person is about
1.1 tall, a hand 0.09 wide). Jumps and floating in space show up too: look at a still before changing anything."""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE / "eps")]
name, step = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
sys.argv = sys.argv[:1]
import bpy              # noqa: E402
import cena             # noqa: E402
from mathutils import Matrix, Vector as V       # noqa: E402

sp = importlib.util.spec_from_file_location("ep_" + name, HERE / "eps" / (name + ".py"))
ep = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ep)

used, old = [], cena.Boneco.set


def set_(self, loc, face=0.0, s=1.0, *a, **k):
    r = old(self, loc, face, s, *a, **k)
    if self.k * s > 0.05:
        used.append((self, k))
    return r


cena.Boneco.set = set_
st = cena.Stage(ep.EP)
O = ep.build(st)
st.close()
inside = lambda p, lo, hi: min(min(p[i] - lo[i], hi[i] - p[i]) for i in range(3))      # noqa: E731
hits = {}


def note(b, what, t, v):
    hits.setdefault((b.nr, what), []).append((t, v))


kin = {}
for f in range(0, int(round(ep.EP["end"] * cena.FPS)), step):
    t = f / cena.FPS
    used.clear()
    sname = st.frame(t)
    ep.pose(st, O, t)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    x0 = V((st.sets[sname]["x"], 0, 0))
    for b, k in {id(b): (b, k) for b, k in used}.values():
        if not hasattr(b, "nr"):
            b.nr = len(kin)
            kin[b.nr] = {q.name for q in cena.family(b.root)}
        for i in (0, 1):
            for z in (-0.305, -0.22):
                p = b.H.inverted() @ (b.A[i] @ V((0, 0, z)))
                d = inside(p, (-0.22, -0.20, 0.0), (0.22, 0.20, 0.42))
                if d > 0.045:
                    note(b, "hand in head", t, d)
                    break
            p = b.A[i] @ V((0, 0, -0.305))
            d = inside(p, (-0.18, -0.11, -0.01), (0.18, 0.11, 0.37))
            if d > 0.045:
                note(b, "hand in body", t, d)
        gap = 9
        W = b.root.matrix_world
        size = W.to_scale()[2]
        for q in b.leg:
            o = W @ q.matrix_basis @ V((0, -0.018, -0.297)) + V((0, 0, 0.06 * size))
            g, left = 0.0, 4.0
            for _ in range(12):
                ok, loc, _, _, ob, _ = st.sc.ray_cast(dg, o, V((0, 0, -1)), distance=left)
                if not ok:
                    g = 9
                    break
                g += (o - loc).length
                if ob.name in kin[b.nr] or ob.hide_render:
                    o = loc - V((0, 0, 0.002))
                    g += 0.002
                    continue
                break
            gap = min(gap, g / size - 0.06 if g < 9 else 9)
        if gap > 0.05:
            note(b, "feet off the floor", t, gap)
for (n, what), v in sorted(hits.items()):
    run = []
    for t, d in v + [(1e9, 0)]:
        if run and t - run[-1][0] > step / cena.FPS + 1e-6:
            if len(run) * step / cena.FPS >= (0.7 if "feet" in what else 0.2):
                print(f"{name}: person {n} {what} {run[0][0]:.2f}-{run[-1][0]:.2f} s, up to {max(q[1] for q in run):.2f}, usually {sorted(q[1] for q in run)[len(run) // 2]:.2f}")
            run = []
        run.append((t, d))
print(f"{name}: done")

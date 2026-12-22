"""The bed sheet that is thrown over the clown (eps/clown.py), as a real piece of cloth: falls, settles, its head turns under it, it comes at you.
Bakes assets/horror/clown_sheet.npz once; den.Sheet plays it back.  python3 tools/horror/sheetbake.py"""
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

K, N, SIZE = 1.17, 112, 3.05
F_TURN, F_GO, F_END = (73, 91), (107, 141), 160               # frames after the sheet leaves your hands
FWD = 1.40


def ease(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = 24, 0, F_END
    col = sc.collection

    def solid(name, r, seg=28):
        """An ellipsoid that pushes cloth away; moved by keyframes."""
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
        o = bpy.context.object
        o.name = name
        for v in o.data.vertices:
            v.co = [a * b for a, b in zip(v.co, r)]
        m = o.modifiers.new("c", "COLLISION")
        m.settings.thickness_outer, m.settings.thickness_inner, m.settings.cloth_friction, m.settings.damping = 0.008, 0.03, 12.0, 0.6
        o.rotation_mode = "QUATERNION"
        return o

    def limb(name, L, r):
        o = solid(name, (r, r, r), 20)
        for v in o.data.vertices:
            v.co.z = v.co.z + (L / 2 if v.co.z > 0 else -L / 2)
        return o

    def key(o, f, M):
        o.matrix_world = M
        o.keyframe_insert("location", frame=f), o.keyframe_insert("rotation_quaternion", frame=f)

    head, nose, hat = solid("head", (0.108, 0.125, 0.150)), solid("nose", (0.024, 0.030, 0.024), 16), solid("hat", (0.050, 0.050, 0.120), 20)
    hair = [solid("hairl", (0.055, 0.075, 0.080), 18), solid("hairr", (0.055, 0.075, 0.080), 18)]
    body, shd, low = solid("body", (0.262, 0.205, 0.46)), solid("shd", (0.262, 0.150, 0.125)), solid("low", (0.26, 0.20, 0.42))
    arm = [(limb(f"u{i}", 0.30, 0.085), limb(f"f{i}", 0.28, 0.068), solid(f"h{i}", (0.050, 0.030, 0.105), 18)) for i in (0, 1)]

    def seg(a, b):
        d = b - a
        return Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()

    for f in range(0, F_END + 1, 2):
        g, tn = ease(f, *F_GO), -0.80 * (1 - ease(f, *F_TURN)) if f >= 0 else 0
        up = ease(f, F_GO[0] - 3, F_GO[0] + 16)
        lean = 0.22 * g
        B = Matrix.Translation((0.018 * math.sin(f * 0.9) * (0 < g < 1), -FWD * g, 0.018 * abs(math.sin(f * 0.62)) * (0 < g < 1))) @ Matrix.Rotation(lean, 4, "X")
        hd = B @ Matrix.Translation((0, 0.0, 1.455 * K)) @ Matrix.Rotation(tn, 4, "Z")
        key(head, f, hd), key(nose, f, hd @ Matrix.Translation((0, -0.140, -0.024))), key(hat, f, hd @ Matrix.Translation((0.050, 0.004, 0.200)) @ Matrix.Rotation(0.30, 4, "Y"))
        for s, o in zip((-1, 1), hair):
            key(o, f, hd @ Matrix.Translation((s * 0.122, 0.028, 0.030)))
        key(body, f, B @ Matrix.Translation((0, 0, 1.06))), key(shd, f, B @ Matrix.Translation((0, 0, 1.235 * K))), key(low, f, Matrix.Translation((0, -FWD * g, 0.52)))
        for i, s in enumerate((-1, 1)):
            sh = B @ Vector((s * 0.175, 0.005, 1.25 * K))
            still = Vector((-0.335 * K, -0.120 * K, 0.86 * K)) if i == 0 else Vector((0.355 * K, -0.150 * K, 1.36 * K))
            w = B @ still.lerp(Vector((s * 0.235, -0.60, 1.40 + 0.05 * s)), up)
            v = w - sh
            L = min(v.length, 0.545)
            v.normalize()
            w = sh + v * L
            q = Vector((s * 0.9, 0.35, -0.75))
            q = (q - v * q.dot(v)).normalized()
            el = sh + v * L / 2 + q * math.sqrt(max(1e-5, 0.275 ** 2 - L * L / 4))
            fd = (Vector((-0.34, -0.46, -0.80)) if i == 0 else Vector((0.16, -0.04, 1.0))).lerp(Vector((0, -0.55, 0.85)), up).normalized()
            key(arm[i][0], f, seg(sh, el)), key(arm[i][1], f, seg(el, w)), key(arm[i][2], f, Matrix.Translation(w + fd * 0.095) @ fd.to_track_quat("Z", "Y").to_matrix().to_4x4())
    fl = bpy.data.meshes.new("floor")
    fl.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
    fo = bpy.data.objects.new("floor", fl)
    col.objects.link(fo)
    fo.modifiers.new("c", "COLLISION").settings.thickness_outer = 0.01

    u = np.linspace(-0.5, 0.5, N)
    X, Y = np.meshgrid(u, u)
    r = np.random.default_rng(2)
    a = math.radians(38)                                        # a corner comes toward you
    x, y = X * SIZE, Y * SIZE
    x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    z = 2.42 + 0.16 * np.sin(2.3 * x + 0.6) * np.cos(1.7 * y) + 0.05 * np.sin(5 * x - 3 * y) + 0.16 * y - 0.10 * np.abs(x)
    z = np.maximum(z, 2.26 - 0.55 * np.clip(np.hypot(x, y) - 0.45, 0, None)) + r.normal(size=z.shape) * 0.0005
    me = bpy.data.meshes.new("sheet")
    i = np.arange(N * N).reshape(N, N)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me.from_pydata(np.stack([x, y, z], -1).reshape(-1, 3).tolist(), [], q.tolist())
    o = bpy.data.objects.new("sheet", me)
    col.objects.link(o)
    c = o.modifiers.new("cloth", "CLOTH")
    s = c.settings
    s.quality, s.mass, s.air_damping = 9, 0.22, 1.2
    s.tension_stiffness = s.compression_stiffness = 14
    s.shear_stiffness, s.bending_stiffness = 6, 0.18
    s.tension_damping = s.compression_damping = 6
    s.shear_damping, s.bending_damping = 5, 0.5
    k = c.collision_settings
    k.collision_quality, k.distance_min, k.use_self_collision, k.self_distance_min = 4, 0.008, True, 0.006
    c.point_cache.frame_start, c.point_cache.frame_end = 0, F_END
    P, t0 = [], time.time()
    for f in range(F_END + 1):
        sc.frame_set(f)
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        co = np.empty(3 * N * N, np.float32)
        e.data.vertices.foreach_get("co", co)
        P.append(co.reshape(-1, 3))
        if f % 20 == 0:
            print(f, round(time.time() - t0), "s  z", P[-1][:, 2].min().round(3), P[-1][:, 2].max().round(3), "y", P[-1][:, 1].min().round(2), flush=True)
    P = np.stack(P)
    out = HERE.parents[1] / "assets/horror/clown_sheet.npz"
    Q = np.round(P * 2000).astype(np.int32)                     # half a millimetre; only what changes from frame to frame is kept
    np.savez_compressed(out, d=np.concatenate([Q[:1], np.diff(Q, axis=0)]).astype(np.int16).transpose(0, 2, 1), n=N)
    print(out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()

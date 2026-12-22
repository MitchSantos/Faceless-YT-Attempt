"""The walls of Jericho in clay: a ring of separate stones round a little town, and how it falls.

    python tools/lamb/jcity.py          # drops the wall once with real physics -> assets/lamb/jericho_fall.npz
The render only plays the stored fall back, so every machine shows exactly the same one.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BAKE = ROOT / "assets/lamb/jericho_fall.npz"
R0, R1, CH, NC = 1.02, 1.18, 0.20, 4                 # inside and outside of the wall, height and number of the courses
RM = (R0 + R1) / 2
rad = math.radians
TOW, TR = (-108.0, -72.0), 0.145                     # the two gate towers
A0, A1 = -40.3, 244.7                                # the long run of wall, from Rahab's house round to the gate
RAHAB, RW, RD, RH, RR = -52.6, 0.45, 0.42, 1.10, 1.07       # her house stands on the wall: angle, size, distance
DH = 0.56


def chunks():
    """Every loose piece: ("arc", a0, a1, r0, r1, z0, z1) in degrees, ("drum", x, y, r, z0, z1) or ("door", side)."""
    o, n = [], 12
    w = (A1 - A0) / n
    for c in range(NC):
        cuts = [A0 + w * i for i in range(n + 1)] if c % 2 == 0 else [A0] + [A0 + w * (i + 0.5) for i in range(n)] + [A1]
        for a, b in zip(cuts, cuts[1:]):
            o.append(("arc", a + 0.28, b - 0.28, R0, R1, c * CH + 0.004, (c + 1) * CH - 0.004))
    for i in range(2 * n):                            # the teeth along the top, on the outer edge
        a = A0 + w * (i / 2 + 0.25)
        o.append(("arc", a - 3.1, a + 3.1, R1 - 0.075, R1 - 0.002, NC * CH + 0.002, NC * CH + 0.105))
    for t in TOW:
        for c in range(5):
            o.append(("drum", RM * math.cos(rad(t)), RM * math.sin(rad(t)), TR, c * CH + 0.004, (c + 1) * CH - 0.004))
        o.append(("drum", RM * math.cos(rad(t)), RM * math.sin(rad(t)), TR + 0.022, 5 * CH + 0.002, 5 * CH + 0.060))
    o.append(("arc", TOW[0] + 7.9, TOW[1] - 7.9, R0 + 0.015, R1 - 0.015, DH + 0.016, NC * CH))
    o += [("door", -1), ("door", 1)]
    return o


def door_box(side):
    """Half of the gate: hinge point and size. The gate looks to -Y."""
    w = RM * math.sin(rad(18)) - TR - 0.010
    return (side * w, -RM * 0.985, 0.0), (w - 0.006, 0.050, DH)


def shape(c):
    """Corner points and faces round the piece's own centre, and that centre."""
    if c[0] == "arc":
        _, a0, a1, r0, r1, z0, z1 = c
        n = max(2, int(round((a1 - a0) / 4)))
        m = rad((a0 + a1) / 2)
        cx, cy, cz = (r0 + r1) / 2 * math.cos(m), (r0 + r1) / 2 * math.sin(m), (z0 + z1) / 2
        vs, fs = [], []
        for i in range(n + 1):
            a = rad(a0 + (a1 - a0) * i / n)
            for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)):
                vs.append((r * math.cos(a) - cx, r * math.sin(a) - cy, z - cz))
        for i in range(n):
            q = 4 * i
            fs += [(q + j, q + (j + 1) % 4, q + 4 + (j + 1) % 4, q + 4 + j) for j in range(4)]
        fs += [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
        return vs, [tuple(reversed(f)) for f in fs], (cx, cy, cz)
    if c[0] == "drum":
        _, x, y, r, z0, z1 = c
        k, h = 28, (z1 - z0) / 2
        vs = [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k), s * h) for s in (-1, 1) for i in range(k)]
        return vs, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [tuple(reversed(range(k))), tuple(range(k, 2 * k))], (x, y, (z0 + z1) / 2)
    (hx, hy, _), (w, d, h) = door_box(c[1])
    cx = hx - c[1] * (w / 2)
    vs = [(sx * w / 2, sy * d / 2, sz * (h / 2 - 0.004)) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], (cx, hy, h / 2 + 0.004)


def houses():
    """The little town inside: (x, y, w, d, h)."""
    rng, o = random.Random(12), [(0.05, 0.32, 0.44, 0.40, 1.02)]
    for a, r in ((200, 0.60), (245, 0.66), (285, 0.62), (330, 0.66), (15, 0.68), (62, 0.70), (105, 0.74), (150, 0.70), (262, 0.24)):
        o.append((r * math.cos(rad(a)), r * math.sin(rad(a)), rng.uniform(0.26, 0.36), rng.uniform(0.24, 0.32), rng.uniform(0.38, 0.74)))
    return o


def simulate(frames=110):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = 24, 1, frames
    sc.gravity = (0, 0, -3.6)                         # a slow, heavy fall: this is a model of something huge
    bpy.ops.rigidbody.world_add()
    w = sc.rigidbody_world
    w.substeps_per_frame, w.solver_iterations = 24, 40
    w.point_cache.frame_start, w.point_cache.frame_end = 1, frames

    def body(o, kind):
        bpy.context.view_layer.objects.active = o
        for q in bpy.context.selected_objects:
            q.select_set(False)
        o.select_set(True)
        bpy.ops.rigidbody.object_add(type=kind)
        b = o.rigid_body
        b.collision_shape, b.friction, b.restitution = "CONVEX_HULL", 0.75, 0.02
        b.use_margin, b.collision_margin = True, 0.003
        b.linear_damping, b.angular_damping = 0.10, 0.30
        return b
    for x, y, z, a, b_, c, rz in [(0, 0, -0.5, 12, 12, 1.0, 0)] + [(x, y, h / 2, ww, d, h, 0) for x, y, ww, d, h in houses()] + [(RR * math.cos(rad(RAHAB)), RR * math.sin(rad(RAHAB)), RH / 2, RW, RD, RH, rad(RAHAB) + math.pi / 2)] \
            + [(2.06 * math.cos(rad(a)), 2.06 * math.sin(rad(a)), 0.10, 0.05, 0.40, 0.20, rad(a)) for a in range(0, 360, 10)]:      # (nothing rolls into the people)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=(0, 0, rz))
        o = bpy.context.object
        o.scale = (a, b_, c)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        body(o, "PASSIVE")
    obs, C = [], chunks()
    for k, c in enumerate(C):
        vs, fs, at = shape(c)
        me = bpy.data.meshes.new("c")
        me.from_pydata(vs, [], fs)
        o = bpy.data.objects.new(f"c{k}", me)
        sc.collection.objects.link(o)
        o.location = at
        b = body(o, "ACTIVE")
        b.mass = 1.0
        if c[0] == "drum":
            b.linear_damping, b.angular_damping = 0.25, 0.70
            if c[3] > TR:                             # the caps: no rolling away like coins
                b.linear_damping, b.angular_damping = 0.62, 0.92
        # a push that runs round the wall from the gate: each piece leans out over its foot, then it is let go
        th = math.atan2(at[1], at[0])
        off = abs((th + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) / math.pi
        s = 2 + int(round(11 * off))
        out = Vector((math.cos(th), math.sin(th), 0))
        ax = Vector((-math.sin(th), math.cos(th), 0))
        piv = out * (TR + RM if c[0] == "drum" else R1)
        rest = Matrix.Translation(at)
        b.kinematic = True
        b.keyframe_insert("kinematic", frame=1)
        n = 7
        o.rotation_mode = "QUATERNION"
        for i in range(n + 1):
            a = (0.22 if c[0] == "drum" else 0.085) * (i / n) ** 1.7
            M = Matrix.Translation(piv) @ Matrix.Rotation(a, 4, ax) @ Matrix.Translation(-piv) @ rest
            o.location, o.rotation_quaternion = M.to_translation(), M.to_quaternion()
            o.keyframe_insert("location", frame=s + i), o.keyframe_insert("rotation_quaternion", frame=s + i)
        b.kinematic = False
        b.keyframe_insert("kinematic", frame=s + n)
        obs.append(o)
    L, Q = np.zeros((frames, len(obs), 3), np.float32), np.zeros((frames, len(obs), 4), np.float32)
    for f in range(1, frames + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for k, o in enumerate(obs):
            M = o.evaluated_get(dg).matrix_world
            L[f - 1, k], Q[f - 1, k] = M.to_translation(), M.to_quaternion()
    for f in range(1, frames):                        # the short way round between two frames
        flip = (Q[f] * Q[f - 1]).sum(1) < 0
        Q[f][flip] *= -1
    np.savez_compressed(BAKE, loc=L.astype(np.float16), quat=Q.astype(np.float16))
    r = np.hypot(L[-1, :, 0], L[-1, :, 1])
    sp = np.abs(np.diff(L, axis=0)).max((1, 2))
    print(f"{len(obs)} pieces; at the end: highest centre {L[-1, :, 2].max():.2f}, farthest {r.max():.2f}, lowest {L[-1, :, 2].min():.2f}; still moving at the end {sp[-1]:.4f}")
    print("farthest pieces", sorted(((round(float(q), 2), C[i][0], round(float(L[-1, i, 0]), 2), round(float(L[-1, i, 1]), 2)) for i, q in enumerate(r)), reverse=True)[:6])
    print("tallest over time", [round(float(L[f, :, 2].max()), 2) for f in range(0, frames, 8)])
    print("quickest step", round(float(sp.max()), 3), BAKE.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    simulate()

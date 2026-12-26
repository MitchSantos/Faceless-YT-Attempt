"""CuboLab scene kit: the shared clay world (materials, desk, slab, people, light, camera) and the render CLI.

An episode file defines build() -> (scene, objects) and pose(scene, objects, i) -> dict, then calls
    kit.run(build, pose, n_frames)
pose() poses everything for frame i (0-based) and returns {"pts": {name: world position}, ...numbers} which
is written to labels.json (points projected to 0..1 screen coordinates) for the episode's overlay.
    python tools/explainer/<ep>.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N] [--labels-only]
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style_frames as sf  # noqa: E402

FPS = 24
box, mat, text, wood = sf.box, sf.mat, sf.text, sf.wood


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def lerp(a, b, k):
    return a + (b - a) * k


def ramp(t, t0, t1):
    """0 before t0, 1 after t1, smooth in between."""
    return smooth((t - t0) / (t1 - t0))


def pop(t, t0, d=0.3):
    """Scale for something that pops in at t0 with a small overshoot."""
    k = (t - t0) / d
    if k <= 0:
        return 0.0
    if k >= 1:
        return 1.0
    return 1 + 0.18 * math.sin(k * math.pi) - (1 - k) ** 2


def start(style="B"):
    """Empty scene in the house look. Returns (scene, materials)."""
    sf.S = S = sf.STYLES[style]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M = {
        "skin": [mat(f"skin{i}", c) for i, c in enumerate(sf.SKIN)],
        "hair": [mat(f"hair{i}", c) for i, c in enumerate(sf.HAIR)],
        "pants": [mat(f"pants{i}", c) for i, c in enumerate([(0.16, 0.20, 0.32), (0.22, 0.22, 0.24), (0.42, 0.36, 0.28)])],
        "shirt": [mat(f"shirt{i}", c) for i, c in enumerate(S["shirts"])],
        "eye": mat("eye", (0.02, 0.02, 0.025), 0.3, clay=0),
        "accent": mat("accent", S["accent"], emit=S["accent"], strength=0.3),
        "accent_glow": mat("accent_glow", S["accent"], emit=S["accent"], strength=1.8, clay=0),
        "red": mat("red", (0.80, 0.14, 0.10)),
        "red_glow": mat("red_glow", (1, 0.03, 0.02), emit=(1, 0.03, 0.02), strength=1.6, clay=0),
        "glow": mat("glow", S["glow"], emit=S["glow"], strength=S["glow_s"], clay=0),
        "floor": [mat("floorA", S["floor"][0]), mat("floorB", S["floor"][1])],
        "wall": mat("wall", S["wall"]), "trim": mat("trim", S["trim"]),
        "dark": mat("dark", S["belt"], 0.6), "shelf": mat("shelf", S["shelf"]),
        "baseA": mat("baseA", S["base"][0]), "baseB": mat("baseB", S["base"][1]),
        "leaf": mat("leaf", (0.24, 0.50, 0.26)), "white": mat("white", (0.93, 0.90, 0.84)),
    }
    table = wood(S["table"]) if S["wood"] else mat("table", S["table"], 0.6, clay=0)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.62))
    bpy.context.object.data.materials.append(table)
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*S["world"][0], 1)
    bg.inputs["Strength"].default_value = S["world"][1]
    sc.world = w
    if S["key"]:
        en, col, pos, size = S["key"]
        d = bpy.data.lights.new("key", "AREA")
        d.energy, d.color, d.size = en, col, size
        o = bpy.data.objects.new("key", d)
        sc.collection.objects.link(o)
        o.location = pos
        o.rotation_euler = (Vector((0, 0, 0.5)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        M["_key"] = o
    cam = bpy.data.cameras.new("cam")
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = S["fstop"]
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    M["_cam"] = co
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = S["view"], S["look"], S["exposure"]
    return sc, M


def slab(M, W, D, tiles=None, top=None, z=0.0):
    """The model's base. tiles=(nx, ny) for a checker floor, or top=material for a plain top."""
    box("base", (0, 0, z - 0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, 0, z - 0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    if tiles:
        nx, ny = tiles
        tw, td = W / nx, D / ny
        for i in range(nx):
            for j in range(ny):
                box("tile", (-W / 2 + tw * (i + 0.5), -D / 2 + td * (j + 0.5), z), (tw - 0.035, td - 0.035, 0.06),
                    M["floor"][(i + j) % 2], 0.02)
    elif top:
        box("top", (0, 0, z), (W, D, 0.06), top, 0.02)


def color_mat(name="bycolor", emission=0.0, clay=True):
    """Material whose colour is the object's .color, so it can change per frame."""
    m = mat(name, (1, 1, 1), clay=None if clay else 0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mix = next((n for n in nt.nodes if n.type == "MIX"), None)
    if mix:
        nt.links.new(oi.outputs["Color"], mix.inputs["A"])
    else:
        nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
    if emission:
        nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


def cyl(name, loc, r, h, m, verts=32, rot=(0, 0, 0), smooth_shade=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if smooth_shade:
        for p in o.data.polygons:
            p.use_smooth = True
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method, bv.angle_limit = min(0.05, r * 0.3, h * 0.3), 3, "ANGLE", math.radians(50)
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    o.data.materials.append(m)
    return o


def ball(name, loc, r, m, seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def group(name, objs, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = loc
    for o in objs:
        o.parent = e
    return e


def person(M, rng, you=False, shirt=None, marker=True):
    """A blocky clay person (about 1 unit tall), feet at the root's origin, facing -Y at rest."""
    shirt = shirt or (M["accent"] if you else M["shirt"][rng.randrange(6)])
    skin = M["skin"][1 if you else rng.randrange(len(sf.SKIN))]
    hair = M["hair"][0 if you else rng.randrange(len(sf.HAIR))]
    pants = M["pants"][rng.randrange(3)]
    parts = {
        "legL": box("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0.03),
        "legR": box("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0.03),
        "torso": box("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), shirt, 0.05),
        "armL": box("armL", (-0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0.03),
        "armR": box("armR", (0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0.03),
        "head": box("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0.09),
        "hair": box("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0.04),
        "eyeL": box("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.02, 0.12), M["eye"], 0.01),
        "eyeR": box("eyeR", (0.10, -0.202, 0.87), (0.075, 0.02, 0.12), M["eye"], 0.01),
    }
    if you and marker:
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.2, depth=0.32, location=(0, 0, 1.62),
                                        rotation=(math.pi, 0, math.pi / 4))
        parts["arrow"] = bpy.context.object
        parts["arrow"].data.materials.append(M["accent_glow"])
    root = group("person", parts.values())
    return dict(root=root, parts=parts, size=1.12 if you else rng.uniform(0.94, 1.05), jitter=rng.uniform(-0.1, 0.1))


def pose_person(r, loc, heading=(0, -1), moving=False, t=0.0, s=1.0, squint=False, arms_up=False, tilt=(0, 0)):
    """Place a person. heading is the (x, y) direction they face; moving adds the walk hop and steps."""
    root, parts = r["root"], r["parts"]
    if s <= 0:
        root.scale = (0, 0, 0)
        return
    cyc = math.sin(t * 2 * math.pi * 2.6 + r["jitter"] * 20)
    hop = 0.06 * abs(cyc) if moving else 0.0
    root.location = (loc[0], loc[1], (loc[2] if len(loc) > 2 else 0.03) + hop)
    root.rotation_euler = (tilt[0], tilt[1], math.atan2(heading[1], heading[0]) + math.pi / 2)
    k = r["size"] * s
    root.scale = (k, k, k)
    up = 0.06 if moving else 0.0
    parts["legL"].location.z = 0.15 + up * max(0.0, cyc)
    parts["legR"].location.z = 0.15 + up * max(0.0, -cyc)
    for e in ("eyeL", "eyeR"):
        parts[e].scale.z = 0.3 if squint else 1.0
    for a, sx in (("armL", -1), ("armR", 1)):
        parts[a].location = (sx * (0.27 if arms_up else 0.235), 0, 0.78 if arms_up else 0.47)
    if "arrow" in parts:
        parts["arrow"].location.z = 1.65 + 0.05 * math.sin(t * 5.0)


def aim(M, tgt, az=-76, el=47, dist=31.0, lens=66.0, focus=None):
    """Point the camera at tgt from azimuth/elevation (degrees). Focus defaults to the target."""
    co = M["_cam"] if isinstance(M, dict) else M
    tgt = Vector(tgt)
    a, e = math.radians(az), math.radians(el)
    co.location = tgt + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * dist
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    co.data.lens = lens
    co.data.dof.focus_distance = (Vector(focus if focus is not None else tgt) - co.location).length


def run(build, pose, n_frames, default_samples=16):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--frames", default=None)
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--samples", type=int, default=default_samples)
    ap.add_argument("--still", default=None, help="frame numbers (1-based), comma separated")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--labels-only", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sc, O = build()
    r = sc.render
    r.resolution_x, r.resolution_y = map(int, a.res.split("x"))
    r.resolution_percentage = 100
    cam = sc.camera

    def proj(v):
        p = world_to_camera_view(sc, cam, Vector(v))
        return [round(p.x, 4), round(1 - p.y, 4)]
    if a.labels_only or (a.still is None and a.frames is None):
        rows = []
        for i in range(n_frames):
            info = pose(sc, O, i) or {}
            bpy.context.view_layer.update()
            row = {"t": round(i / FPS, 4)}
            for k, v in info.items():
                row[k] = {n: proj(p) for n, p in v.items()} if k == "pts" else v
            rows.append(row)
        (out / "labels.json").write_text(json.dumps({"fps": FPS, "rows": rows}))
        if a.labels_only:
            return
    r.engine = "CYCLES"
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    r.use_persistent_data = True
    if a.device == "gpu":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
            except Exception:  # noqa: BLE001
                continue
            gpus = [d for d in prefs.devices if d.type == kind]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == kind
                sc.cycles.device = "GPU"
                break
        else:
            sys.exit("--device gpu asked for, but Blender found no GPU")   # never pay for a GPU and render on the CPU
        print("[kit] device", prefs.compute_device_type, flush=True)
    r.image_settings.file_format = "PNG"
    if a.still is not None:
        todo, name = [int(x) for x in a.still.split(",")], "still_{:04d}.png"
    else:
        spans = [[int(x) for x in q.split("-")] for q in (a.frames or f"1-{n_frames}").split(",")]          # "12-40" or "12-14,31-31,40-52"
        todo, name = [f for q in spans for f in range(q[0], q[-1] + 1)], "f_{:04d}.png"
    for f in todo:
        info = pose(sc, O, f - 1) or {}
        bpy.context.view_layer.update()
        r.filepath = str(out / name.format(f))
        if info.get("still") and a.still is None and (out / name.format(f - 1)).exists():
            shutil.copy(out / name.format(f - 1), r.filepath)      # a frozen picture: nothing new to render
            continue
        if f == todo[0]:                                            # the very first picture of a fresh machine can come out without its glow and dust cards: spend a neighbour on it, as a thumbnail
            n, r.resolution_percentage, sc.cycles.samples = sc.cycles.samples, 10, 1
            pose(sc, O, f if f < n_frames else max(0, f - 2))
            bpy.context.view_layer.update()
            bpy.ops.render.render(write_still=False)
            r.resolution_percentage, sc.cycles.samples = 100, n
            pose(sc, O, f - 1)
            bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)

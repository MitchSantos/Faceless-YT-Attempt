"""Style frames for the CuboLab "tiny world on the table" look.

One scene (supermarket queues, pilot #5) rendered in three looks so the look can be picked before any episode.
    python tools/explainer/style_frames.py OUT_DIR [--res 1080x1920] [--samples 96] [--only A]
"""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

STYLES = {
    "A": dict(  # toy daylight: bright plastic model in soft sun
        name="brinquedo", view="Standard", look="None", bevel=0.045, clay=0.0, rough=0.38,
        table=(0.80, 0.86, 0.92), wood=False, world=((0.78, 0.88, 1.0), 0.45),
        floor=((0.80, 0.76, 0.66), (0.70, 0.66, 0.56)), base=((0.20, 0.42, 0.72), (0.97, 0.96, 0.93)),
        wall=(0.30, 0.66, 0.60), trim=(0.85, 0.84, 0.80), counter=(0.85, 0.84, 0.82), belt=(0.16, 0.18, 0.22),
        shelf=(0.85, 0.62, 0.25), accent=(1.0, 0.22, 0.05), glow=(1.0, 0.92, 0.6), glow_s=1.2, accent_s=0.6,
        shirts=[(0.20, 0.55, 0.95), (0.98, 0.78, 0.15), (0.30, 0.78, 0.45), (0.62, 0.40, 0.90), (0.95, 0.50, 0.70),
                (0.20, 0.75, 0.80), (0.96, 0.96, 0.96)],
        sun=(2.6, (1.0, 0.95, 0.86), 40, 42), key=None, spots=0, fstop=0.55, exposure=0.0),
    "B": dict(  # craft: matte clay model on a wooden desk under a warm lamp
        name="massinha", view="AgX", look="AgX - Medium High Contrast", bevel=0.07, clay=0.35, rough=0.85,
        table=(0.36, 0.20, 0.10), wood=True, world=((0.30, 0.24, 0.20), 0.25),
        floor=((0.86, 0.76, 0.60), (0.78, 0.66, 0.50)), base=((0.45, 0.27, 0.17), (0.90, 0.82, 0.68)),
        wall=(0.74, 0.36, 0.24), trim=(0.92, 0.85, 0.72), counter=(0.92, 0.86, 0.74), belt=(0.22, 0.18, 0.16),
        shelf=(0.55, 0.36, 0.22), accent=(0.05, 0.72, 0.68), glow=(1.0, 0.75, 0.35), glow_s=2.0, accent_s=0.9,
        shirts=[(0.85, 0.62, 0.18), (0.48, 0.60, 0.42), (0.36, 0.48, 0.66), (0.70, 0.30, 0.22), (0.50, 0.32, 0.48),
                (0.90, 0.84, 0.72), (0.86, 0.50, 0.40)],
        sun=None, key=(900, (1.0, 0.82, 0.62), (-6, -5, 9), 5.0), spots=0, fstop=0.40, exposure=0.3),
    "C": dict(  # night model: dark set lit by its own lamps and screens
        name="noturno", view="Standard", look="None", bevel=0.045, clay=0.0, rough=0.45,
        table=(0.012, 0.014, 0.022), wood=False, world=((0.03, 0.05, 0.10), 0.6),
        floor=((0.10, 0.12, 0.17), (0.075, 0.09, 0.13)), base=((0.03, 0.04, 0.07), (0.16, 0.19, 0.27)),
        wall=(0.07, 0.10, 0.18), trim=(0.16, 0.19, 0.27), counter=(0.14, 0.17, 0.25), belt=(0.03, 0.03, 0.04),
        shelf=(0.12, 0.14, 0.22), accent=(1.0, 0.30, 0.05), glow=(0.15, 0.95, 1.0), glow_s=6.0, accent_s=3.0,
        shirts=[(0.25, 0.50, 0.95), (0.90, 0.75, 0.25), (0.30, 0.75, 0.50), (0.60, 0.42, 0.90), (0.90, 0.45, 0.65),
                (0.75, 0.78, 0.85), (0.20, 0.70, 0.75)],
        sun=None, key=(250, (0.55, 0.70, 1.0), (7, -8, 9), 6.0), spots=3, fstop=0.55, exposure=0.0),
}
SKIN = [(0.96, 0.78, 0.62), (0.80, 0.56, 0.38), (0.55, 0.36, 0.24), (0.36, 0.23, 0.15), (0.98, 0.85, 0.72)]
HAIR = [(0.08, 0.06, 0.05), (0.25, 0.14, 0.07), (0.60, 0.42, 0.18), (0.12, 0.12, 0.14), (0.55, 0.55, 0.58)]
S: dict = {}


def mat(name, col, rough=None, emit=None, strength=0.0, clay=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = S["rough"] if rough is None else rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    c = S["clay"] if clay is None else clay
    if c:  # hand-made surface: soft bumps and a little colour variation
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n1 = nt.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = 9
        n1.inputs["Detail"].default_value = 4
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = c
        bump.inputs["Distance"].default_value = 0.03
        nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
        nt.links.new(n1.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["A"].default_value = (*col, 1)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1)
        ramp.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1)
        nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def box(name, loc, size, m, bevel=None, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler.z = rot
    bv = S["bevel"] if bevel is None else bevel
    bv = min(bv, min(size) * 0.45)
    if bv > 0:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bv, 4
        for p in o.data.polygons:
            p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    o.data.materials.append(m)
    return o


def person(rng, loc, shirt, M, you=False, basket=False, face=-math.pi / 2):
    """Blocky person ~0.98 tall, facing `face` (default -Y, toward the camera side)."""
    x, y, z = loc
    skin = M["skin"][rng.randrange(len(SKIN))]
    hair = M["hair"][rng.randrange(len(HAIR))]
    pants = M["pants"][rng.randrange(len(M["pants"]))]
    root = bpy.data.objects.new("person", None)
    bpy.context.collection.objects.link(root)
    parts = [
        box("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0.03),
        box("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0.03),
        box("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), shirt, 0.05),
        box("armL", (-0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0.03),
        box("armR", (0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0.03),
        box("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0.09),
        box("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0.04),
        box("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.02, 0.12), M["eye"], 0.01),
        box("eyeR", (0.10, -0.202, 0.87), (0.075, 0.02, 0.12), M["eye"], 0.01),
    ]
    if basket:
        parts.append(box("basket", (0.30, -0.12, 0.33), (0.20, 0.26, 0.15), M["basket"], 0.03))
    for p in parts:
        p.parent = root
    root.location = (x, y, z)
    root.rotation_euler.z = face + math.pi / 2 + rng.uniform(-0.12, 0.12)
    s = 1.12 if you else rng.uniform(0.93, 1.06)
    root.scale = (s, s, s)
    if you:
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.24, depth=0.38, location=(x, y, z + 1.75),
                                        rotation=(math.pi, 0, math.pi / 4))
        bpy.context.object.data.materials.append(M["accent_glow"])
        bpy.ops.mesh.primitive_torus_add(major_radius=0.40, minor_radius=0.045, location=(x, y, z + 0.02))
        bpy.context.object.data.materials.append(M["accent_glow"])
    return root


def text(body, loc, size, m, rot=(math.pi / 2, 0, 0), extrude=0.02):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, extrude, "CENTER", "CENTER"
    o = bpy.data.objects.new("txt", cu)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    return o


def wood(col):
    m = bpy.data.materials.new("wood")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 5.0, 1)
    mp.inputs["Rotation"].default_value = (0, 0, 0.5)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[0].color = (col[0] * 0.55, col[1] * 0.5, col[2] * 0.45, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (col[0] * 1.35, col[1] * 1.3, col[2] * 1.2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def build(key):
    global S
    S = STYLES[key]
    rng = random.Random(7)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M = {
        "skin": [mat(f"skin{i}", c) for i, c in enumerate(SKIN)],
        "hair": [mat(f"hair{i}", c) for i, c in enumerate(HAIR)],
        "pants": [mat(f"pants{i}", c) for i, c in enumerate([(0.16, 0.20, 0.32), (0.22, 0.22, 0.24), (0.42, 0.36, 0.28)])],
        "shirt": [mat(f"shirt{i}", c) for i, c in enumerate(S["shirts"])],
        "eye": mat("eye", (0.02, 0.02, 0.025), 0.3, clay=0),
        "basket": mat("basket", (0.85, 0.2, 0.18)),
        "accent": mat("accent", S["accent"], emit=S["accent"], strength=S["accent_s"] * 0.35),
        "accent_glow": mat("accent_glow", S["accent"], emit=S["accent"], strength=max(S["accent_s"], 0.8) * 2.0, clay=0),
        "glow": mat("glow", S["glow"], emit=S["glow"], strength=S["glow_s"], clay=0),
        "floor": [mat("floorA", S["floor"][0]), mat("floorB", S["floor"][1])],
        "wall": mat("wall", S["wall"]), "trim": mat("trim", S["trim"]),
        "counter": mat("counter", S["counter"]), "belt": mat("belt", S["belt"], 0.6),
        "shelf": mat("shelf", S["shelf"]),
        "baseA": mat("baseA", S["base"][0]), "baseB": mat("baseB", S["base"][1]),
        "prod": [mat(f"prod{i}", c) for i, c in enumerate(S["shirts"])],
    }
    # desk
    table = wood(S["table"]) if S["wood"] else mat("table", S["table"], 0.6, clay=0)
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.62))
    bpy.context.object.data.materials.append(table)
    # the model's base: a thick slab with a lighter top band
    W, D = 6.4, 8.6
    box("base", (0, 0, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, 0, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    # floor tiles
    nx, ny = 8, 11
    tw, td = W / nx, (D - 0.05) / ny
    for i in range(nx):
        for j in range(ny):
            box("tile", (-W / 2 + tw * (i + 0.5), -D / 2 + td * (j + 0.5), 0.0), (tw - 0.035, td - 0.035, 0.06),
                M["floor"][(i + j) % 2], 0.02)
    # two walls (far side from the camera)
    H = 2.3
    box("wallBack", (0, D / 2 - 0.09, H / 2), (W, 0.18, H), M["wall"], 0.04)
    box("wallLeft", (-W / 2 + 0.09, 0.6, H / 2), (0.18, D - 1.2, H), M["wall"], 0.04)
    box("trimBack", (0, D / 2 - 0.09, H + 0.05), (W + 0.1, 0.26, 0.12), M["trim"], 0.04)
    box("trimLeft", (-W / 2 + 0.09, 0.49, H + 0.05), (0.26, 7.18, 0.12), M["trim"], 0.04)
    box("signPlate", (0.4, D / 2 - 0.21, 1.83), (3.3, 0.08, 0.62), M["trim"], 0.04)
    text("MERCADO", (0.4, D / 2 - 0.27, 1.83), 0.48, M["glow"])
    # shelves along the back and left walls, stocked
    def shelf(cx, cy, along_x):
        size = (1.5, 0.42, 1.25) if along_x else (0.42, 1.5, 1.25)
        box("shelf", (cx, cy, 0.03 + size[2] / 2), size, M["shelf"], 0.04)
        for lvl in range(3):
            for k in range(5):
                c = M["prod"][rng.randrange(len(M["prod"]))]
                h = rng.uniform(0.16, 0.26)
                off = -0.56 + k * 0.28
                z = 0.24 + lvl * 0.38 + h / 2
                if along_x:
                    box("prod", (cx + off, cy - 0.20, z), (0.20, 0.12, h), c, 0.025)
                else:
                    box("prod", (cx + 0.20, cy + off, z), (0.12, 0.20, h), c, 0.025)
    for cx in (-2.0, -0.35, 1.3):
        shelf(cx, D / 2 - 0.42, True)
    for cy in (0.2, 1.9):
        shelf(-W / 2 + 0.42, cy, False)
    # plant in the corner
    box("pot", (2.65, D / 2 - 0.55, 0.20), (0.36, 0.36, 0.34), M["trim"], 0.05)
    leaf = mat("leaf", (0.18, 0.55, 0.28))
    for dz, s in ((0.52, 0.5), (0.80, 0.38), (1.02, 0.24)):
        box("leaf", (2.65, D / 2 - 0.55, dz), (s, s, 0.26), leaf, 0.08, rot=rng.uniform(0, 1))
    # three checkouts near the front
    lanes = (-1.95, 0.0, 1.95)
    cy = -2.75
    for k, lx in enumerate(lanes):
        box("counter", (lx - 0.42, cy, 0.31), (0.62, 1.7, 0.56), M["counter"], 0.05)
        box("belt", (lx - 0.42, cy + 0.2, 0.60), (0.44, 1.1, 0.04), M["belt"], 0.015)
        box("till", (lx - 0.42, cy - 0.62, 0.74), (0.34, 0.26, 0.26), M["belt"], 0.04)
        box("screen", (lx - 0.42, cy - 0.62 + 0.135, 0.76), (0.24, 0.02, 0.15), M["glow"], 0.006)
        box("pole", (lx - 0.66, cy - 0.62, 1.05), (0.05, 0.05, 0.95), M["trim"], 0.02)
        box("lamp", (lx - 0.66, cy - 0.62, 1.63), (0.34, 0.34, 0.26), M["glow"], 0.05)
        text(str(k + 1), (lx - 0.66, cy - 0.62 - 0.175, 1.63), 0.2, M["eye"], extrude=0.008)
        for n in range(3):  # shopping on the belt
            box("item", (lx - 0.42 + rng.uniform(-0.08, 0.08), cy + 0.6 - n * 0.3, 0.70), (0.15, 0.15, 0.16),
                M["prod"][rng.randrange(len(M["prod"]))], 0.025)
        person(rng, (lx - 1.0, cy - 0.35, 0.03), M["shirt"][6], M, face=0.0)  # cashier faces the lane
    # the queues: you are in the middle one
    counts = (4, 6, 3)
    you_at = (1, 3)
    you_loc = None
    for k, lx in enumerate(lanes):
        for i in range(counts[k]):
            x = lx + 0.12 + rng.uniform(-0.05, 0.05)
            y = cy - 0.2 + i * 0.78 + rng.uniform(-0.05, 0.05)
            you = (k, i) == you_at
            shirt = M["accent"] if you else M["shirt"][rng.randrange(6)]
            person(rng, (x, y, 0.03), shirt, M, you=you, basket=(not you and rng.random() < 0.45))
            if you:
                you_loc = Vector((x, y, 0.6))
    # a few shoppers at the shelves
    for (x, y, f) in ((-2.1, 1.0, math.pi), (1.6, 3.2, math.pi / 2), (-0.6, 3.25, math.pi / 2)):
        person(rng, (x, y, 0.03), M["shirt"][rng.randrange(6)], M, basket=True, face=f)

    # lighting
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*S["world"][0], 1)
    bg.inputs["Strength"].default_value = S["world"][1]
    sc.world = w
    if S["sun"]:
        st, col, az, el = S["sun"]
        d = bpy.data.lights.new("sun", "SUN")
        d.energy, d.color, d.angle = st, col, math.radians(6)
        o = bpy.data.objects.new("sun", d)
        sc.collection.objects.link(o)
        o.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    if S["key"]:
        en, col, pos, size = S["key"]
        d = bpy.data.lights.new("key", "AREA")
        d.energy, d.color, d.size = en, col, size
        o = bpy.data.objects.new("key", d)
        sc.collection.objects.link(o)
        o.location = pos
        o.rotation_euler = (Vector((0, 0, 0.5)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    for k in range(S["spots"]):
        d = bpy.data.lights.new("spot", "SPOT")
        d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 900, (1.0, 0.84, 0.62), math.radians(70), 0.6, 0.15
        o = bpy.data.objects.new("spot", d)
        sc.collection.objects.link(o)
        o.location = (lanes[k] + 0.1, -1.4, 4.2)
    # camera: long lens from the front-right, focused on YOU, shallow focus for the miniature feel
    cam = bpy.data.cameras.new("cam")
    cam.lens = 70
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = S["fstop"]
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    target = Vector((0.1, -0.2, 0.55))
    az, el, dist = math.radians(-74), math.radians(34), 31.0
    co.location = target + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * dist
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    cam.dof.focus_distance = (you_loc - co.location).length
    sc.camera = co
    sc.view_settings.view_transform = S["view"]
    sc.view_settings.look = S["look"]
    sc.view_settings.exposure = S["exposure"]
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--res", default="1080x1920")
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--only", default="ABC")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for key in a.only:
        sc = build(key)
        r = sc.render
        r.engine = "CYCLES"
        r.resolution_x, r.resolution_y = map(int, a.res.split("x"))
        sc.cycles.samples = a.samples
        sc.cycles.use_denoising = True
        sc.cycles.device = "CPU"
        r.image_settings.file_format = "PNG"
        r.filepath = str(out / f"style_{key}_{STYLES[key]['name']}.png")
        bpy.ops.render.render(write_still=True)
        print("wrote", r.filepath)


if __name__ == "__main__":
    main()

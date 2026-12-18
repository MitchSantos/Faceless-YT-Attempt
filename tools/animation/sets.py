"""Cubópolis sets, built from parts in code: boxes, cylinders and wedges with tiling materials,
the way block-game maps are built. No downloaded assets: every texture is drawn by Pillow here.

  import sets; sets.build("square", end=30.0)

Layout contract (see setlist.py): the acting area x -2.5..3.2, y -3..3.5 stays empty, the front (-Y) stays open
for cameras, the ground top is z = 0.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import avatar as A
import blocky as B
import setlist

ROOT = Path(__file__).resolve().parents[2]
TEX = ROOT / "assets/textures"
FONT = str(ROOT / "assets/fonts/Inter-Black.otf")   # bundled, SIL OFL 1.1
_rnd = random.Random(11)


# ---------------------------------------------------------------- tiling textures (grey, tinted by the material)
def _noise(size, sigma=40):
    return Image.effect_noise((size, size), sigma).convert("L")


def tex(kind: str) -> Path:
    TEX.mkdir(parents=True, exist_ok=True)
    p = TEX / f"{kind}.png"
    if p.exists():
        return p
    N = 512
    r = random.Random(kind)
    im = Image.new("L", (N, N), 235)
    d = ImageDraw.Draw(im)
    if kind == "brick":
        im.paste(150, (0, 0, N, N))
        bh, bw = 64, 128
        for row in range(N // bh):
            off = (bw // 2) * (row % 2)
            for col in range(-1, N // bw + 1):
                x0 = col * bw + off
                d.rectangle((x0 + 4, row * bh + 4, x0 + bw - 4, row * bh + bh - 4), fill=r.randint(205, 250))
    elif kind == "planks":
        ph = 64
        for row in range(N // ph):
            x = r.randint(0, N)
            base = r.randint(200, 245)
            d.rectangle((0, row * ph, N, row * ph + ph), fill=base)
            for k in range(5):   # grain
                y = row * ph + r.randint(8, ph - 8)
                d.line((0, y, N, y + r.randint(-3, 3)), fill=base - 14, width=2)
            d.line((0, row * ph, N, row * ph), fill=130, width=4)
            d.line((x, row * ph, x, row * ph + ph), fill=130, width=4)
    elif kind in ("pavers", "cobble"):
        t = 128 if kind == "pavers" else 64
        im.paste(165, (0, 0, N, N))
        for y in range(0, N, t):
            for x in range(0, N, t):
                d.rounded_rectangle((x + 4, y + 4, x + t - 4, y + t - 4), radius=10, fill=r.randint(212, 248))
    elif kind in ("grass", "dirt", "static"):
        n = _noise(N, 60 if kind == "static" else 35)
        im = Image.blend(Image.new("L", (N, N), 225), n, 0.35 if kind != "static" else 0.8)
        if kind == "grass":
            d = ImageDraw.Draw(im)
            for _ in range(260):
                x, y = r.randint(0, N), r.randint(0, N)
                d.line((x, y, x + r.randint(-3, 3), y - r.randint(5, 12)), fill=255, width=2)
        if kind != "static":
            im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(p)
    return p


def tmat(kind: str, color: str, tile: float = 1.0, rough: float = 0.7) -> bpy.types.Material:
    """Box-projected tiling texture multiplied by a colour. tile = metres per texture repeat."""
    key = f"set-{kind}-{color}-{tile}-{rough}"
    if key in B._MATS:
        return B._MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile,) * 3
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(tex(kind)), check_existing=True)
    img.projection, img.projection_blend = "BOX", 0.2
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    h = color.lstrip("#")
    mix.inputs[7].default_value = (*[((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)], 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    B._MATS[key] = m
    return m


def glass_mat(color="#bfe6ff") -> bpy.types.Material:
    key = f"set-glass-{color}"
    if key not in B._MATS:
        m = B.mat(color, 0.05).copy()
        m.name = key
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.4
        B._MATS[key] = m
    return B._MATS[key]


# ---------------------------------------------------------------- parts
def part(name, size, loc, color, kind=None, tile=1.0, rot=(0, 0, 0), bevel=0.03, rough=0.6, emit=0.0, anchor="center",
         parent=None):
    ob = B.box(name, size, color, parent, loc, anchor, bevel=bevel, rough=rough, emit=emit, rot=rot)
    if kind == "glass":
        ob.data.materials[0] = glass_mat(color)
    elif kind:
        ob.data.materials[0] = tmat(kind, color, tile, rough)
    return ob


def cyl(name, r, h, loc, color, kind=None, tile=1.0, rot=(0, 0, 0), bevel=0.04, rough=0.5, emit=0.0, segs=32):
    ob = A.cylinder(name, r, h, color, None, loc, segs=segs, bevel=bevel, rough=rough)
    ob.rotation_euler = rot
    if kind:
        ob.data.materials[0] = tmat(kind, color, tile, rough)
    elif emit:
        ob.data.materials[0] = B.mat(color, rough, emit)
    return ob


def sign_tex(text: str, bg: str, fg: str, w=1024, h=200) -> Path:
    TEX.mkdir(parents=True, exist_ok=True)
    p = TEX / f"sign_{abs(hash((text, bg, fg))) % 10**8}.png"
    if not p.exists():
        im = Image.new("RGBA", (w, h), bg)
        d = ImageDraw.Draw(im)
        size = int(h * 0.62)
        f = ImageFont.truetype(FONT, size)
        while d.textlength(text, font=f) > w * 0.9:
            size -= 4
            f = ImageFont.truetype(FONT, size)
        d.text((w / 2, h / 2), text, font=f, fill=fg, anchor="mm")
        im.save(p)
    return p


def sign(name, text, loc, w, h, bg="#ffffff", fg="#222222", rot=(0, 0, 0)):
    ob = A.decal(name, sign_tex(text, bg, fg, 1024, int(1024 * h / w)), None, w, h, loc)
    ob.rotation_euler = rot
    return ob


# ---------------------------------------------------------------- sky and light
def sky(horizon, zenith, strength=1.2, top_at=0.45):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, (*horizon, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = top_at, (*zenith, 1)


def light(name, kind, energy, color, loc=(0, 0, 0), rot=(0, 0, 0), size=1.0):
    ob = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
    bpy.context.scene.collection.objects.link(ob)
    ob.data.energy, ob.data.color = energy, color
    if kind == "SUN":
        ob.data.angle = math.radians(6)
    elif kind == "AREA":
        ob.data.size = size
    elif kind == "POINT":
        ob.data.shadow_soft_size = size
    ob.location, ob.rotation_euler = loc, tuple(math.radians(a) for a in rot)
    return ob


def clouds(n, area, z, seed=2, color="#ffffff", emit=0.4, end=30.0):
    r = random.Random(seed)
    (x0, x1), (y0, y1) = area
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        ob = part(f"cloud{i}", (r.uniform(3, 7), r.uniform(1.5, 3), r.uniform(0.8, 1.4)), (x, y, z + r.uniform(-1, 1)),
                  color, bevel=0.35, rough=1.0, emit=emit)
        ob.keyframe_insert("location", frame=1)
        ob.location.x += end * 0.08    # slow drift: the sky is never frozen
        ob.keyframe_insert("location", frame=B.sec(end))
        for fc in _fcurves(ob):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def _fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []   # layered actions (Blender 4.4+)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


def spin(ob, axis: int, turns_per_s: float, end: float):
    ob.keyframe_insert("rotation_euler", index=axis, frame=1)
    r = list(ob.rotation_euler)
    r[axis] += turns_per_s * end * 2 * math.pi
    ob.rotation_euler = r
    ob.keyframe_insert("rotation_euler", index=axis, frame=B.sec(end))
    for fc in _fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def flicker(ob, end: float, rnd, rate=0.12, p_off=0.25):
    t, on = 0.0, True
    while t < end:
        nxt = rnd.random() > p_off
        if nxt != on:
            ob.hide_render = not nxt
            ob.keyframe_insert("hide_render", frame=max(1, B.sec(t)))
            on = nxt
        t += rate * rnd.uniform(0.5, 2.0)


# ---------------------------------------------------------------- reusable props
def tree(tag, x, y, h=3, leaves=("#3fae3a", "#52c046", "#46b83f"), trunk="#7a4f2c", r=None, big=1.0, z0=0.0):
    r = r or random.Random(tag)
    for z in range(h):
        part(f"trunk_{tag}{z}", (0.8 * big, 0.8 * big, 1), (x, y, z0 + z + 0.5), trunk, "planks", 1.2, bevel=0.05)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (0, 1, 2):
                if abs(dx) + abs(dy) + dz < 3 + (dz == 0):
                    part(f"leaf_{tag}{dx}{dy}{dz}", (1.2 * big,) * 3, (x + dx * big, y + dy * big, z0 + h + dz * big + 0.4),
                         r.choice(leaves), bevel=0.14, rough=0.75)


def house(tag, x, y, w, d, h, wall, roof, trim="#ffffff", door="#6b4226", kind=None):
    part(f"house_{tag}", (w, d, h), (x, y, h / 2), wall, kind, 1.2, bevel=0.04)
    fy = y - d / 2
    part(f"house_{tag}_door", (0.9, 0.1, 1.8), (x - w * 0.22, fy, 0.9), door, "planks", 0.8, bevel=0.02)
    for k, wx in enumerate((x + w * 0.18, x + w * 0.18 - 1.2) if w > 4.5 else (x + w * 0.2,)):
        part(f"house_{tag}_win{k}", (1.0, 0.08, 0.9), (wx, fy - 0.01, h * 0.55), "#a9dcff", "glass", bevel=0.01)
        part(f"house_{tag}_winf{k}", (1.16, 0.06, 1.06), (wx, fy + 0.02, h * 0.55), trim, bevel=0.02)
        part(f"house_{tag}_sill{k}", (1.3, 0.25, 0.1), (wx, fy - 0.1, h * 0.55 - 0.53), trim, bevel=0.02)
    a = 0.5
    half = d / 2 / math.cos(a) + 0.35
    for s in (-1, 1):
        part(f"house_{tag}_roof{s}", (w + 0.5, half, 0.22), (x, y + s * d / 4, h + math.tan(a) * d / 4 - 0.05),
             roof, "planks", 0.9, rot=(s * a, 0, 0), bevel=0.04)
    part(f"house_{tag}_gable", (w - 0.1, d * 0.98, 0.01), (x, y, h), wall)


def lamp_post(tag, x, y, h=3.2):
    cyl(f"lamp_{tag}_base", 0.22, 0.3, (x, y, 0), "#2b2f3a")
    cyl(f"lamp_{tag}_pole", 0.08, h, (x, y, 0), "#2b2f3a", bevel=0.02)
    part(f"lamp_{tag}_cap", (0.5, 0.5, 0.12), (x, y, h + 0.45), "#2b2f3a", bevel=0.03)
    part(f"lamp_{tag}_glow", (0.4, 0.4, 0.42), (x, y, h + 0.2), "#ffe7a6", emit=3.0, bevel=0.03)


def bench(tag, x, y, rot=0.0):
    root = B.empty(f"bench_{tag}", None, (x, y, 0))
    root.rotation_euler = (0, 0, rot)
    for k, z in enumerate((0.48, 0.52)):
        part(f"bench_{tag}_seat{k}", (2.0, 0.22, 0.08), (0, -0.14 + k * 0.26, z - k * 0.04), "#b77a44", "planks", 0.7,
             parent=root, bevel=0.02)
    part(f"bench_{tag}_back", (2.0, 0.08, 0.45), (0, 0.22, 0.85), "#b77a44", "planks", 0.7, parent=root, bevel=0.02)
    for sx in (-0.85, 0.85):
        part(f"bench_{tag}_leg{sx}", (0.1, 0.5, 0.48), (sx, 0, 0.24), "#2b2f3a", parent=root, bevel=0.01)


def flowers(tag, x, y, n=6, seed=1, spread=0.5):
    r = random.Random(seed)
    for i in range(n):
        fx, fy = x + r.uniform(-spread, spread), y + r.uniform(-spread / 2, spread / 2)
        part(f"stem_{tag}{i}", (0.04, 0.04, 0.3), (fx, fy, 0.15), "#3f8f3a", bevel=0.0)
        part(f"flower_{tag}{i}", (0.16, 0.16, 0.16), (fx, fy, 0.34), r.choice(["#ff4f8b", "#ffd23f", "#ffffff", "#9b6bff"]),
             bevel=0.04, rough=0.5)


# ---------------------------------------------------------------- the sets
def _square(end, r):
    sky((0.55, 0.78, 1.0), (0.12, 0.42, 1.0), 1.25)
    light("sun", "SUN", 4.2, (1.0, 0.95, 0.86), rot=(52, 8, -32))
    light("fill", "AREA", 250, (0.75, 0.85, 1.0), (-4, -6, 4), (60, 0, -35), 6)
    clouds(7, ((-30, 30), (25, 45)), 12, end=end)
    part("plaza", (44, 36, 0.4), (0, 4, -0.2), "#cdbfa6", "pavers", 1.6, bevel=0.0, rough=0.8)
    # a compass-star mosaic under the acting area gives the square an identity (and the floor some colour)
    cyl("mosaic_ring", 4.0, 0.02, (0.4, 0.8, 0), "#c0563a", "cobble", 0.7, bevel=0.0)
    cyl("mosaic_in", 3.6, 0.03, (0.4, 0.8, 0), "#e9dcbc", "cobble", 0.7, bevel=0.0)
    for k in range(8):
        a = k * math.pi / 4
        part(f"mosaic_ray{k}", (0.5, 3.0 if k % 2 == 0 else 2.0, 0.04), (0.4 + math.sin(a) * 1.3, 0.8 + math.cos(a) * 1.3, 0.0),
             "#3f7fd8" if k % 2 == 0 else "#ffd23f", rot=(0, 0, -a), bevel=0.0, rough=0.8)
    for x in range(-22, 22, 2):   # a kerb line and lawn strips at the back read as "town", not "parking lot"
        part(f"kerb{x}", (2, 0.4, 0.18), (x + 1, 12.4, 0.09), "#bdb6a6", bevel=0.03)
    part("lawn_back", (44, 6, 0.3), (0, 15.6, 0.0), "#5fbf3f", "grass", 2.0, bevel=0.0)
    # fountain
    fx, fy = -3.2, 6.8
    cyl("fountain_ring", 2.4, 0.03, (fx, fy, 0), "#b9b2a2", "cobble", 0.8, bevel=0.0)
    cyl("fountain_basin", 1.7, 0.6, (fx, fy, 0), "#d6cfbf", "cobble", 0.9, bevel=0.08)
    cyl("fountain_water", 1.52, 0.06, (fx, fy, 0.5), "#3fb6ff", rough=0.05, emit=0.25, bevel=0.0)
    cyl("fountain_col", 0.26, 1.5, (fx, fy, 0.4), "#d6cfbf", "cobble", 0.6)
    cyl("fountain_bowl", 0.75, 0.22, (fx, fy, 1.4), "#d6cfbf", "cobble", 0.6, bevel=0.06)
    cyl("fountain_top", 0.6, 0.04, (fx, fy, 1.6), "#3fb6ff", rough=0.05, emit=0.25, bevel=0.0)
    for i in range(10):   # falling water: thin glossy columns around the bowl
        a = i * 2 * math.pi / 10
        part(f"spout{i}", (0.06, 0.06, 1.05), (fx + 0.72 * math.cos(a), fy + 0.72 * math.sin(a), 0.95), "#7fd3ff",
             rough=0.05, emit=0.3, bevel=0.0)
    # Bento's shop
    sx, sy, w, d, h = 4.8, 8.2, 5.6, 4.2, 4.2
    part("shop", (w, d, h), (sx, sy, h / 2), "#f0e0c4", "brick", 1.0, bevel=0.04)
    fy = sy - d / 2
    part("shop_base", (w + 0.1, d + 0.1, 0.45), (sx, sy, 0.22), "#9b8f7d", "cobble", 0.7, bevel=0.03)
    part("shop_door", (1.1, 0.12, 2.1), (3.4, fy - 0.02, 1.05), "#7b4a2a", "planks", 0.8, bevel=0.02)
    part("shop_door_frame", (1.34, 0.08, 2.3), (3.4, fy + 0.02, 1.15), "#ffffff", bevel=0.02)
    part("shop_knob", (0.1, 0.08, 0.1), (3.75, fy - 0.1, 1.05), "#ffd23f", rough=0.2, bevel=0.02)
    part("shop_window_back", (2.4, 0.04, 1.6), (5.6, fy - 0.01, 1.7), "#2d3f55", bevel=0.0)
    for k in range(6):   # goods on display shelves behind the glass
        part(f"shop_goods{k}", (0.3, 0.12, 0.3), (4.7 + (k % 3) * 0.75, fy - 0.08, 1.3 + (k // 3) * 0.6),
             r.choice(["#ff4f8b", "#ffd23f", "#36d6ff", "#7bd35b", "#ff7a1a"]), bevel=0.04, rough=0.4)
        part(f"shop_shelf{k // 3}", (2.3, 0.2, 0.05), (5.6, fy - 0.1, 1.13 + (k // 3) * 0.6), "#ffffff", bevel=0.0)
    part("shop_window", (2.4, 0.04, 1.6), (5.6, fy - 0.2, 1.7), "#bfe6ff", "glass", bevel=0.0)
    part("shop_window_frame", (2.64, 0.06, 1.84), (5.6, fy - 0.17, 1.7), "#ffffff", bevel=0.02)
    for k in range(7):   # striped awning
        part(f"awning{k}", (w / 7 + 0.01, 1.3, 0.08), (sx - w / 2 + (k + 0.5) * w / 7, fy - 0.55, 3.0),
             "#e8453c" if k % 2 == 0 else "#ffffff", rot=(-0.42, 0, 0), bevel=0.02, rough=0.7)
    part("shop_signboard", (4.7, 0.16, 0.95), (sx, fy - 0.08, 3.78), "#7b4fc9", bevel=0.05)
    sign("shop_sign", "MERCADO DO BENTO", (sx, fy - 0.17, 3.78), 4.4, 0.75, bg="#7b4fc9", fg="#ffffff")
    part("shop_roof", (w + 0.4, d + 0.4, 0.35), (sx, sy, h + 0.17), "#5a3a9a", bevel=0.05)
    part("planter", (1.4, 0.6, 0.5), (7.0, fy - 0.45, 0.25), "#a0673a", "planks", 0.7, bevel=0.03)
    flowers("planter", 7.0, fy - 0.45, 7, seed=4, spread=0.55)
    # the rest of town
    house("a", -9.0, 10.0, 5.0, 4.0, 3.6, "#5ec8f0", "#e8453c")
    house("b", -2.6, 11.4, 4.2, 3.6, 3.2, "#ffd23f", "#3f7fd8", kind=None)
    house("c", 11.2, 10.0, 4.6, 4.0, 3.8, "#ff9fb2", "#6b4ea8")
    house("d", -15.0, 9.0, 4.2, 4.0, 3.4, "#7bd35b", "#c0563a")
    tree("t1", -9.6, 4.2, 3, r=r)
    tree("t2", 9.6, 5.4, 4, r=r)
    tree("t3", 15.4, 8.0, 3, r=r)
    for k, (x, y) in enumerate([(-6.2, 3.4), (1.4, 7.4), (8.0, 4.4)]):
        lamp_post(k, x, y)
    bench("a", -4.6, 2.5)
    part("hydrant", (0.32, 0.32, 0.6), (8.6, 3.2, 0.3), "#e8453c", bevel=0.08, rough=0.35)
    part("hydrant_cap", (0.24, 0.24, 0.14), (8.6, 3.2, 0.66), "#e8453c", bevel=0.05)
    flowers("fountain", fx + 2.6, fy + 0.6, 6, seed=7)
    part("bin", (0.5, 0.5, 0.8), (-6.9, 2.6, 0.4), "#3f8f4a", bevel=0.05)


def _workshop(end, r):
    sky((0.9, 0.8, 0.65), (0.6, 0.6, 0.7), 0.5)
    light("key", "AREA", 1500, (1.0, 0.9, 0.78), (1.0, -6.5, 3.6), (70, 0, 8), 7)
    light("fill", "AREA", 400, (0.7, 0.8, 1.0), (-6, -3, 3), (65, 0, -55), 4)
    for k, x in enumerate((-2.6, 2.6)):
        light(f"bulb_light{k}", "POINT", 160, (1.0, 0.8, 0.55), (x, 1.6, 3.2), size=0.3)
        part(f"bulb_cord{k}", (0.03, 0.03, 1.2), (x, 1.6, 4.0), "#222222", bevel=0.0)
        cyl(f"bulb{k}", 0.13, 0.26, (x, 1.6, 3.15), "#ffe2a8", emit=6.0, bevel=0.06)
    part("floor", (14.4, 16, 0.3), (0, -1.8, -0.15), "#c58a52", "planks", 2.0, bevel=0.0, rough=0.7)
    cyl("rug", 2.5, 0.02, (0.4, 0.8, 0.0), "#3f6fb5", bevel=0.0, rough=0.9)
    cyl("rug_ring", 2.1, 0.025, (0.4, 0.8, 0.0), "#ffd23f", bevel=0.0, rough=0.9)
    cyl("rug_in", 1.9, 0.03, (0.4, 0.8, 0.0), "#3f6fb5", bevel=0.0, rough=0.9)
    part("wall_back", (14.4, 0.4, 4.8), (0, 5.4, 2.4), "#8b5a3c", "planks", 1.4, rot=(0, 0.015, 0), bevel=0.0)
    for s in (-1, 1):
        part(f"wall_side{s}", (0.4, 11, 4.8), (s * 7.2, 0.3, 2.4), "#b8634a", "brick", 1.2, bevel=0.0)
    part("ceiling", (14.8, 11, 0.3), (0, 0.3, 4.75), "#6b4226", "planks", 1.6, bevel=0.0)
    for x in (-4.5, 0.0, 4.5):
        part(f"beam{x}", (0.35, 11, 0.4), (x, 0.3, 4.45), "#5a3a22", "planks", 1.0, bevel=0.03)
    cyl("pipe", 0.12, 14, (-7, 5.0, 4.15), "#c27a3a", rot=(0, math.pi / 2, 0), rough=0.3, bevel=0.02)
    # door in the middle of the back wall: the place everyone walks in from
    part("door", (1.2, 0.12, 2.2), (0.6, 5.16, 1.1), "#5a3a22", "planks", 0.7, bevel=0.02)
    part("door_frame", (1.45, 0.1, 2.4), (0.6, 5.2, 1.2), "#3d2716", bevel=0.02)
    part("door_knob", (0.1, 0.1, 0.1), (1.0, 5.08, 1.1), "#ffd23f", rough=0.2)
    # window with daylight
    part("window", (1.8, 0.06, 1.3), (2.9, 5.18, 2.5), "#cfeeff", emit=1.6, bevel=0.0)
    part("window_bar_v", (0.08, 0.08, 1.3), (2.9, 5.13, 2.5), "#3d2716", bevel=0.0)
    part("window_bar_h", (1.8, 0.08, 0.08), (2.9, 5.13, 2.5), "#3d2716", bevel=0.0)
    part("window_frame", (2.0, 0.1, 1.5), (2.9, 5.2, 2.5), "#3d2716", bevel=0.02)
    # workbench + pegboard (left)
    bx, by = -2.8, 4.3
    part("bench_top", (3.0, 1.1, 0.15), (bx, by, 1.0), "#d9a066", "planks", 0.8, bevel=0.03)
    for lx in (-1.35, 1.35):
        for ly in (-0.4, 0.4):
            part(f"bench_leg{lx}{ly}", (0.14, 0.14, 0.95), (bx + lx, by + ly, 0.47), "#6b4226", bevel=0.02)
    part("toolbox", (0.7, 0.35, 0.35), (bx - 0.8, by, 1.25), "#e8453c", bevel=0.04, rough=0.35)
    part("toolbox_handle", (0.4, 0.06, 0.08), (bx - 0.8, by, 1.47), "#2b2f3a", bevel=0.01)
    part("vise", (0.3, 0.4, 0.3), (bx + 1.1, by - 0.3, 1.22), "#4a6fa5", bevel=0.03, rough=0.3)
    part("gadget", (0.4, 0.4, 0.4), (bx + 0.3, by - 0.1, 1.28), "#ffd23f", bevel=0.08, rough=0.3)
    part("gadget_eye", (0.15, 0.04, 0.15), (bx + 0.3, by - 0.32, 1.3), "#36d6ff", emit=2.0, bevel=0.02)
    part("pegboard", (3.0, 0.06, 1.4), (bx, 5.17, 2.4), "#d9b98c", bevel=0.01)
    for k, (tx, tz, tw, th, c) in enumerate([(-1.0, 2.6, 0.1, 0.7, "#2b2f3a"), (-0.6, 2.5, 0.5, 0.1, "#9aa3ad"),
                                             (0.0, 2.3, 0.1, 0.9, "#e8453c"), (0.5, 2.6, 0.35, 0.35, "#9aa3ad"),
                                             (1.0, 2.4, 0.12, 0.8, "#4a6fa5")]):
        part(f"tool{k}", (tw, 0.06, th), (bx + tx, 5.1, tz), c, bevel=0.02, rough=0.35)
    # gears that turn all episode
    for k, (gx, gz, gr, sp) in enumerate([(4.6, 3.6, 0.6, 0.12), (5.55, 2.95, 0.4, -0.18), (4.2, 2.6, 0.32, -0.22)]):
        g = cyl(f"gear{k}", gr, 0.12, (gx, 5.12, gz), "#9aa3ad", rot=(math.pi / 2, 0, 0), rough=0.3, bevel=0.02, segs=24)
        for t in range(10):
            a = t * 2 * math.pi / 10
            part(f"gear{k}_t{t}", (0.14, 0.14, 0.12), (math.cos(a) * gr, math.sin(a) * gr, 0.06), "#9aa3ad",
                 rot=(0, 0, a), parent=g, bevel=0.02, rough=0.3)
        spin(g, 1, sp, end)
    # blueprint
    TEX.mkdir(parents=True, exist_ok=True)
    bp = TEX / "blueprint.png"
    if not bp.exists():
        im = Image.new("RGBA", (600, 450), "#2a5caa")
        d = ImageDraw.Draw(im)
        for i in range(0, 600, 30):
            d.line((i, 0, i, 450), fill="#3b6fc0", width=1)
        for i in range(0, 450, 30):
            d.line((0, i, 600, i), fill="#3b6fc0", width=1)
        d.rectangle((220, 140, 380, 300), outline="white", width=5)
        d.rectangle((250, 60, 350, 140), outline="white", width=5)
        d.ellipse((280, 85, 320, 115), outline="white", width=4)
        d.line((380, 180, 470, 120), fill="white", width=5)
        d.line((220, 180, 140, 240), fill="white", width=5)
        d.line((250, 300, 250, 380), fill="white", width=5)
        d.line((350, 300, 350, 380), fill="white", width=5)
        d.text((30, 395), "PROJETO: ROBÔ AJUDANTE v7", font=ImageFont.truetype(FONT, 30), fill="white")
        im.save(bp)
    A.decal("blueprint", bp, None, 1.6, 1.2, (-5.6, 5.17, 2.6))
    # half-built robot (right), one arm on the floor
    rx, ry = 4.6, 3.6
    part("robot_leg_l", (0.3, 0.3, 0.7), (rx - 0.22, ry, 0.35), "#9aa3ad", bevel=0.04, rough=0.3)
    part("robot_leg_r", (0.3, 0.3, 0.7), (rx + 0.22, ry, 0.35), "#9aa3ad", bevel=0.04, rough=0.3)
    part("robot_body", (0.95, 0.7, 0.95), (rx, ry, 1.15), "#c9d1d9", bevel=0.06, rough=0.3)
    part("robot_panel", (0.5, 0.04, 0.4), (rx, ry - 0.36, 1.2), "#2b2f3a", bevel=0.01)
    for k, c in enumerate(["#e8453c", "#ffd23f", "#36d6ff"]):
        part(f"robot_wire{k}", (0.06, 0.06, 0.35), (rx - 0.15 + k * 0.15, ry - 0.39, 1.2), c, emit=0.5, bevel=0.0)
    # unmistakably unfinished: the head sits on the floor beside it, loose wires spark out of the empty neck
    hx, hy = rx - 0.75, ry - 0.95
    part("robot_head", (0.62, 0.52, 0.5), (hx, hy, 0.25), "#c9d1d9", rot=(0, 0, 0.45), bevel=0.07, rough=0.3)
    part("robot_eye", (0.38, 0.04, 0.12), (hx + 0.12, hy - 0.24, 0.3), "#36d6ff", rot=(0, 0, 0.45), emit=3.0, bevel=0.02)
    for k, (c, dx, tilt) in enumerate([("#e8453c", -0.14, 0.5), ("#ffd23f", 0.0, -0.2), ("#36d6ff", 0.15, -0.6)]):
        part(f"robot_neckwire{k}", (0.05, 0.05, 0.45), (rx + dx, ry, 1.82), c, rot=(tilt, 0.3 * tilt, 0), emit=1.2, bevel=0.0)
    part("robot_arm", (0.26, 0.26, 0.8), (rx + 0.62, ry, 1.2), "#9aa3ad", bevel=0.04, rough=0.3)
    part("robot_arm_floor", (0.26, 0.8, 0.26), (rx - 1.1, ry - 0.5, 0.13), "#9aa3ad", rot=(0, 0, 0.6), bevel=0.04)
    cyl("robot_antenna", 0.03, 0.35, (hx, hy, 0.67), "#2b2f3a", bevel=0.0)
    cyl("robot_antenna_tip", 0.07, 0.1, (hx, hy, 1.0), "#e8453c", emit=2.0, bevel=0.03)
    # crates and shelves (left side)
    for k, (cx, cy, cz, rz) in enumerate([(-5.6, 3.6, 0.45, 0.1), (-4.6, 3.9, 0.45, -0.08), (-5.2, 3.7, 1.35, 0.25)]):
        part(f"crate{k}", (0.9, 0.9, 0.9), (cx, cy, cz), "#c98f4f", "planks", 0.45, rot=(0, 0, rz), bevel=0.04)
    for k, z in enumerate((1.5, 2.4)):
        part(f"shelf{k}", (0.5, 2.6, 0.08), (-6.75, 1.4, z), "#8b5a3c", "planks", 0.7, rot=(0.03 * (k + 1), 0, 0))
        for j in range(4):
            cyl(f"jar{k}{j}", 0.12, 0.3, (-6.75, 0.5 + j * 0.6, z + 0.04),
                r.choice(["#ff4f8b", "#ffd23f", "#36d6ff", "#7bd35b"]), rough=0.15, bevel=0.03)


def _edge(end, r):
    sky((1.0, 0.62, 0.32), (0.16, 0.32, 0.85), 1.3, top_at=0.5)
    light("sun", "SUN", 3.6, (1.0, 0.78, 0.55), rot=(72, 0, -28))
    light("fill", "AREA", 220, (0.6, 0.7, 1.0), (-4, -6, 4), (60, 0, -35), 6)
    light("rim", "SUN", 1.2, (1.0, 0.6, 0.35), rot=(-70, 0, 160))
    part("island_top", (36, 18, 1.0), (0, -3, -0.5), "#5fbf3f", "grass", 2.0, bevel=0.0, rough=0.85)
    for x in range(-18, 18):   # an uneven, blocky lip at the edge
        part(f"lip{x}", (1, 1, 1), (x + 0.5, 6.5, -0.5 - (0.25 if r.random() < 0.3 else 0)), "#5fbf3f", "grass", 2.0,
             bevel=0.05)
        for z in range(r.randint(2, 4)):
            part(f"cliff{x}_{z}", (1, 1, 1), (x + 0.5, 6.5 - r.uniform(0, 0.3), -1.5 - z), "#8a5a35" if z < 2 else "#8c8c94",
                 "dirt", 1.0, bevel=0.05)
    for x in range(-18, 18, 2):   # underside: hanging blocks
        for z in range(r.randint(1, 3)):
            part(f"under{x}_{z}", (2, 2, 1), (x + 1, 4.8 + r.uniform(-1, 1), -4.5 - z), "#8c8c94", "dirt", 1.2, bevel=0.06)
    # fence along the edge, with a gap at the lookout spot
    for k, x in enumerate([v * 1.6 for v in range(-8, 9)]):
        if -0.6 < x < 2.0:
            continue
        part(f"post{k}", (0.16, 0.16, 1.0), (x, 5.7, 0.5), "#c98f4f", "planks", 0.5, bevel=0.02)
        part(f"rail{k}", (1.62, 0.1, 0.12), (x + 0.8, 5.7, 0.8), "#c98f4f", "planks", 0.5, bevel=0.02)
    # the sea of clouds below and beyond, and far islands
    for i in range(46):
        part(f"cloudsea{i}", (r.uniform(4, 9), r.uniform(3, 6), r.uniform(1, 2)),
             (r.uniform(-40, 40), r.uniform(10, 70), r.uniform(-4.5, -2.5)), "#fff4e8", bevel=0.5, rough=1.0, emit=0.5)
    clouds(6, ((-40, 40), (30, 60)), 14, color="#ffe9d6", emit=0.6, end=end)
    for k, (ix, iy, iz, s) in enumerate([(-16, 32, 1.5, 3), (18, 44, 5, 4), (4, 70, 9, 5)]):
        part(f"far_isle{k}", (s * 2, s * 2, 0.8), (ix, iy, iz), "#5fbf3f", "grass", 2.0, bevel=0.1)
        part(f"far_isle{k}_b", (s * 1.4, s * 1.4, s), (ix, iy, iz - 0.4 - s / 2), "#8a5a35", "dirt", 1.5, bevel=0.1)
        part(f"far_isle{k}_c", (s * 0.7, s * 0.7, s * 0.8), (ix, iy, iz - s * 1.2), "#8c8c94", "dirt", 1.5, bevel=0.1)
        tree(f"far{k}", ix, iy, 2, r=r, z0=iz + 0.4)
    # the Tall Tree with Moss's lookout
    tx, ty, th = -5.4, 3.8, 7
    for z in range(th):
        part(f"tall_trunk{z}", (1.1, 1.1, 1), (tx, ty, z + 0.5), "#7a4f2c", "planks", 1.2, bevel=0.05)
    for z in range(1, 5):
        part(f"rung{z}", (0.7, 0.1, 0.1), (tx, ty - 0.6, z * 1.05), "#c98f4f", bevel=0.02)
    part("lookout", (3.2, 3.2, 0.2), (tx, ty, 5.0), "#c98f4f", "planks", 0.8, bevel=0.03)
    for k, (dx, dy) in enumerate([(-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5)]):
        part(f"lookout_post{k}", (0.12, 0.12, 0.8), (tx + dx, ty + dy, 5.5), "#c98f4f", bevel=0.02)
    for k, (dx, dy, w, d) in enumerate([(0, -1.5, 3.1, 0.1), (0, 1.5, 3.1, 0.1), (-1.5, 0, 0.1, 3.1), (1.5, 0, 0.1, 3.1)]):
        part(f"lookout_rail{k}", (w, d, 0.1), (tx + dx, ty + dy, 5.85), "#c98f4f", bevel=0.02)
    part("lookout_flag_pole", (0.06, 0.06, 1.4), (tx + 1.5, ty + 1.5, 6.4), "#2b2f3a", bevel=0.0)
    part("lookout_flag", (0.6, 0.04, 0.4), (tx + 1.8, ty + 1.5, 6.9), "#6cc04a", bevel=0.01)
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            for dz in range(3):
                if abs(dx) + abs(dy) + dz * 1.2 < 4.2 and r.random() < 0.92:
                    part(f"tall_leaf{dx}{dy}{dz}", (1.3,) * 3, (tx + dx * 1.15, ty + dy * 1.15, th + dz * 1.1 + 0.2),
                         r.choice(["#3fae3a", "#52c046", "#46b83f", "#ffb347"]), bevel=0.15, rough=0.75)
    tree("e1", 8.5, 3.0, 3, r=r)
    tree("e2", 12.0, -1.0, 4, r=r)
    for k, (x, y, s) in enumerate([(5.2, 4.4, 0.8), (6.0, 4.9, 0.5), (-8.5, 1.0, 0.9), (4.5, -4.5, 0.5)]):
        part(f"rock{k}", (s * 1.3, s, s * 0.8), (x, y, s * 0.35), "#9a9aa3", rot=(0, 0, r.uniform(0, 1)), bevel=0.15)
    flowers("e1", 3.6, 3.8, 8, seed=3, spread=0.8)
    flowers("e2", -2.5, 4.6, 6, seed=5, spread=0.6)
    flowers("e3", 6.5, 0.5, 6, seed=9, spread=0.6)


def _glitch(end, r):
    sky((0.26, 0.25, 0.3), (0.05, 0.05, 0.08), 0.9)
    light("sun", "SUN", 2.4, (0.85, 0.88, 0.95), rot=(55, 5, -30))
    light("fill", "AREA", 220, (0.5, 0.9, 1.0), (-4, -6, 4), (60, 0, -35), 6)
    greys = ["#6d6d72", "#7a7a80", "#616166", "#85858b"]
    rx, ry = 2.4, 4.8
    for x in range(-13, 13):
        for y in range(-10, 13):
            acting = -3.5 < x < 4.5 and -4 < y < 4
            if not acting and r.random() < 0.07 and abs(x - rx) + abs(y - ry) > 2.5:
                part(f"void{x}_{y}", (1, 1, 0.1), (x + 0.5, y + 0.5, -1.2), "#000000", bevel=0.0)
                continue
            c = r.choice(greys) if r.random() > 0.04 else r.choice(["#7fae6b", "#c9a46b"])   # last specks of colour
            part(f"gt{x}_{y}", (1, 1, 1), (x + 0.5, y + 0.5, -0.5 - (0.12 if r.random() < 0.1 else 0)), c, "static", 1.0,
                 bevel=0.04, rough=0.9)
    # drained house and trees
    house("grey", -5.5, 9.5, 5.0, 4.0, 3.6, "#8a8a90", "#55555b", trim="#a0a0a6", door="#4a4a50", kind="static")
    house("half", 8.6, 9.0, 4.4, 3.6, 3.2, "#5ec8f0", "#55555b", trim="#a0a0a6")   # half eaten by grey
    part("half_grey", (2.3, 3.7, 3.3), (9.7, 9.0, 1.65), "#7a7a80", "static", 1.0, bevel=0.0)
    tree("g1", -9.5, 4.0, 3, leaves=("#6d6d72", "#7a7a80"), trunk="#55555b", r=r)
    tree("g2", 10.5, 4.5, 3, leaves=("#6d6d72", "#7fae6b"), trunk="#55555b", r=r)
    # floating broken cubes: bob and tumble slowly, some flicker
    for i in range(26):
        while True:
            x, y = r.uniform(-11, 11), r.uniform(-2, 14)
            if not (-3.5 < x < 4.5 and y < 4.5):
                break
        s = r.uniform(0.35, 1.1)
        cube = part(f"float{i}", (s, s, s), (x, y, r.uniform(1.0, 5.5)), r.choice(greys), "static", 1.0,
                    rot=(r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)), bevel=0.03)
        if r.random() < 0.35:
            edge = part(f"float{i}_edge", (s * 1.04, s * 1.04, s * 0.12), (0, 0, 0), "#36f0ff", emit=4.0, bevel=0.0,
                        parent=cube)
            flicker(edge, end, r)
        spin(cube, r.randint(0, 2), r.uniform(-0.05, 0.05), end)
    # the rift: a vertical lens of flickering pixels
    light("rift_light", "POINT", 350, (0.3, 0.95, 1.0), (rx, ry - 0.8, 1.6), size=0.6)
    for ix in range(-6, 7):
        for iz in range(0, 15):
            u, v = ix / 6.5, (iz - 7) / 7.5
            if u * u + v * v * 0.9 > 1.0:
                continue
            c = r.choice(["#36f0ff", "#36f0ff", "#ffffff", "#c23bff", "#000000", "#000000"])
            px = part(f"rift{ix}_{iz}", (0.22, 0.1, 0.22), (rx + ix * 0.22, ry + r.uniform(-0.06, 0.06), 0.3 + iz * 0.22),
                      c, emit=0.0 if c == "#000000" else 5.0, bevel=0.0)
            if c != "#000000" and r.random() < 0.6:
                flicker(px, end, r, rate=0.08, p_off=0.35)


BUILDERS = {"square": _square, "workshop": _workshop, "edge": _edge, "glitch": _glitch}


def build(name: str | None, end: float = 30.0, seed: int = 1):
    """Build a set into the current scene. 'island' (or an unknown name) keeps the original test island."""
    name = name or setlist.DEFAULT
    if name == "island" or name not in BUILDERS:
        B.world(seed)
        return "island"
    BUILDERS[name](end, random.Random(seed))
    return name

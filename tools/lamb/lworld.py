"""Little Lamb Stories: style frames for the clay Bible-story look.

A hand-made clay diorama on a desk (same craft family as CuboLab, its own brand): rounded nativity-set
people instead of cubes, and Pip the lamb as the host (red ribbon + brass bell).
    python tools/lamb/lworld.py OUT_DIR [--res 1080x1920] [--samples 64] [--only host,shepherd,story,den]
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "explainer"))
import style_frames as sf  # noqa: E402  (clay material + bevelled box)

LOOKS = {
    # warm desk lamp, like CuboLab's clay look
    "day": dict(view="AgX", look="AgX - Medium High Contrast", bevel=0.07, clay=0.35, rough=0.85, exposure=0.25,
                world=((0.32, 0.26, 0.22), 0.30), key=(1100, (1.0, 0.84, 0.64), (-6, -7, 10), 6.0),
                sky=((0.99, 0.82, 0.55), (0.42, 0.64, 0.90)), table=(0.36, 0.20, 0.10), fstop=0.9),
    # storybook: brighter, softer, cooler sky card
    "story": dict(view="AgX", look="AgX - Medium High Contrast", bevel=0.07, clay=0.35, rough=0.85, exposure=0.2,
                  world=((0.40, 0.28, 0.30), 0.35), key=(1700, (1.0, 0.64, 0.38), (-9, -3, 3.5), 5.0),
                  sky=((1.0, 0.58, 0.30), (0.40, 0.36, 0.62)), table=(0.36, 0.20, 0.10), fstop=0.9),
    # night: dark set lit by its own lamps and moonlight
    "night": dict(view="AgX", look="AgX - High Contrast", bevel=0.07, clay=0.35, rough=0.85, exposure=0.4,
                  world=((0.03, 0.04, 0.09), 0.5), key=(260, (0.55, 0.68, 1.0), (3, -4, 12), 3.0),
                  sky=((0.10, 0.12, 0.26), (0.02, 0.03, 0.09)), table=(0.10, 0.07, 0.05), fstop=0.9),
}

C = dict(wool=(0.95, 0.91, 0.82), face=(0.20, 0.14, 0.11), ribbon=(0.78, 0.10, 0.09), brass=(0.86, 0.62, 0.22),
         grass=(0.46, 0.60, 0.30), grass2=(0.56, 0.66, 0.34), dirt=(0.72, 0.56, 0.38), stone=(0.62, 0.58, 0.52),
         trunk=(0.38, 0.25, 0.16), olive=(0.44, 0.52, 0.34), skin=(0.62, 0.40, 0.26), skin2=(0.56, 0.36, 0.23),
         robe=(0.80, 0.70, 0.54), robe2=(0.44, 0.30, 0.22), robe3=(0.36, 0.42, 0.56), sash=(0.62, 0.22, 0.16),
         cloth=(0.92, 0.88, 0.78), hair=(0.20, 0.13, 0.08), lion=(0.82, 0.58, 0.28), mane=(0.52, 0.28, 0.12),
         rock=(0.46, 0.40, 0.36), rock2=(0.36, 0.31, 0.28))


def M(name, col, **k):
    return sf.mat(name, col, **k)


def smooth_obj(o):
    for p in o.data.polygons:
        p.use_smooth = True


_SHAPES = {}


def shape(key, make):
    """A fresh object with its own copy of a basic mesh. Blender's add operators re-scan the whole scene each time, so each
    basic shape is made once and copied after that."""
    me = _SHAPES.get(key)
    try:
        me = me and (me.name and me)           # gone after the file is reset
    except ReferenceError:
        me = None
    if not me:
        make()
        t = bpy.context.object
        me = _SHAPES[key] = t.data
        me.use_fake_user = True
        bpy.data.objects.remove(t)
    o = bpy.data.objects.new("shape", me.copy())
    o.data.use_fake_user = False
    bpy.context.collection.objects.link(o)
    return o


def ball(loc, r, m, scale=(1, 1, 1), rot=(0, 0, 0), seg=40, name="ball"):
    o = shape(("ball", seg, r), lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r))
    o.name, o.location, o.rotation_euler, o.scale = name, loc, rot, scale
    smooth_obj(o)
    o.data.materials.append(m)
    return o


_made = [0]


def box(name, loc, size, m, bevel=None, rot=0.0):
    """style_frames.box, from the same copied cube. Every box grows by a tiny, always different amount (under two thousandths): two faces
    that lie exactly in each other render as black specks. tools/explainer/coplanar.py finds them."""
    _made[0] += 1
    g = 0.0018 * (_made[0] * 0.6180339887 % 1)
    size = tuple(c + min(g, 0.1 * c) for c in size)
    o = shape(("cube",), lambda: bpy.ops.mesh.primitive_cube_add())
    o.name, o.location, o.rotation_euler.z = name, loc, rot
    for v in o.data.vertices:
        v.co = (v.co.x * size[0] / 2, v.co.y * size[1] / 2, v.co.z * size[2] / 2)
    bv = min(sf.S["bevel"] if bevel is None else bevel, min(size) * 0.45)
    if bv > 0:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bv, 4
        smooth_obj(o)
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    o.data.materials.append(m)
    return o


def cone(loc, r1, r2, h, m, rot=(0, 0, 0), name="cone", bevel=0.04):
    o = shape(("cone", r1, r2, h), lambda: bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=h))
    o.name, o.location, o.rotation_euler = name, loc, rot
    smooth_obj(o)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, 4, "ANGLE", math.radians(40)
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    o.data.materials.append(m)
    return o


def rod(a, b, r, m, name="rod"):
    """Cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cone((a + b) / 2, r, r, d.length, m, name=name, bevel=min(0.02, r * 0.4))
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def parent(objs, name, loc=(0, 0, 0), rot_z=0.0, s=1.0):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.location, e.rotation_euler.z, e.scale = loc, rot_z, (s, s, s)
    return e


# ---------------------------------------------------------------- characters
def lamb(mats, rng, host=False, face=None):
    """A woolly clay lamb, about 0.75 tall, facing -Y, feet at z=0."""
    W, F = mats["wool"], face or mats["face"]
    o = [ball((0, 0, 0.42), 0.27, W, scale=(1.0, 1.35, 0.9), name="core")]
    for _ in range(46):  # wool: overlapping clay blobs on an ellipsoid
        u, v = rng.uniform(0, 2 * math.pi), rng.uniform(-0.25, 1.0)
        x, y, z = math.cos(u) * math.cos(v), math.sin(u) * math.cos(v), math.sin(v)
        o.append(ball((0.27 * x, 0.36 * y, 0.42 + 0.25 * z), rng.uniform(0.085, 0.12), W, seg=24, name="wool"))
    for x in (-0.13, 0.13):
        for y in (-0.2, 0.2):
            o.append(rod((x * 0.85, y, 0.0), (x * 0.85, y, 0.26), 0.045, F, name="leg"))
    hz, hy = 0.62, -0.44
    o.append(ball((0, hy, hz), 0.15, F, scale=(0.95, 1.15, 1.0), rot=(0.35, 0, 0), name="head"))
    for x in (-0.07, 0, 0.07):  # wool tuft on top
        o.append(ball((x, hy + 0.06, hz + 0.14), 0.07, W, seg=24, name="tuft"))
    for sx in (-1, 1):
        o.append(ball((sx * 0.17, hy + 0.05, hz + 0.03), 0.075, F, scale=(1.6, 0.6, 0.45),
                      rot=(0, sx * -0.45, 0), name="ear"))
        o.append(ball((sx * 0.065, hy - 0.125, hz + 0.03), 0.05, mats["eyewhite"], seg=24, name="eye"))
        o.append(ball((sx * 0.065, hy - 0.163, hz + 0.025), 0.03, mats["pupil"], seg=24, name="pupil"))
        o.append(ball((sx * 0.065 - 0.01, hy - 0.188, hz + 0.04), 0.008, mats["spark"], seg=12, name="spark"))
    o.append(ball((0, hy - 0.17, hz - 0.07), 0.025, mats["nose"], scale=(1.4, 0.7, 0.8), name="nose"))
    if host:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.04, location=(0, hy + 0.12, hz - 0.12),
                                         rotation=(1.15, 0, 0))
        t = bpy.context.object
        smooth_obj(t)
        t.data.materials.append(mats["ribbon"])
        o.append(t)
        o.append(ball((0, hy - 0.06, hz - 0.22), 0.078, mats["brass"], scale=(1, 1, 1.12), name="bell"))
        o.append(cone((0, hy - 0.06, hz - 0.3), 0.085, 0.085, 0.025, mats["brass"], name="bellrim", bevel=0.01))
        o.append(ball((0, hy - 0.07, hz - 0.32), 0.026, mats["pupil"], name="clapper"))
    return o


def figure(mats, robe, skin, cloth=None, beard=False, arms="down", sash=None, kneel=False):
    """A rounded nativity-set person, about 1.25 tall, facing -Y, feet at z=0. Returns (objs, hand points)."""
    o = []
    h = 0.62 if kneel else 0.85
    o.append(cone((0, 0, h / 2), 0.30, 0.17, h, robe, name="robe"))
    if sash:
        o.append(cone((0, 0, h * 0.62), 0.215, 0.205, 0.07, sash, name="sash", bevel=0.02))
    hz = h + 0.25
    o.append(ball((0, 0, h + 0.03), 0.17, robe, scale=(1.15, 1.0, 0.6), name="shoulders"))
    o.append(ball((0, 0, hz), 0.17, skin, name="head"))
    if cloth:  # headcloth: a shell over the head + band
        o.append(ball((0, 0.075, hz + 0.03), 0.2, cloth, scale=(1.0, 0.85, 1.0), name="hood"))
        o.append(ball((0, 0.11, hz - 0.12), 0.2, cloth, scale=(1.05, 0.7, 1.15), name="drape"))
        o.append(cone((0, 0.045, hz + 0.1), 0.19, 0.19, 0.045, mats["band"], name="band", bevel=0.01))
        face_y = -0.165
    else:
        o.append(ball((0, 0.03, hz + 0.06), 0.172, mats["hair"], scale=(1.02, 1, 0.85), name="hair"))
        face_y = -0.165
    for sx in (-1, 1):
        o.append(ball((sx * 0.06, face_y - 0.005, hz + 0.025), 0.032, mats["pupil"], scale=(0.9, 0.6, 1.15), seg=16,
                      name="eye"))
        o.append(ball((sx * 0.06 - 0.008, face_y - 0.028, hz + 0.04), 0.007, mats["spark"], seg=10, name="spark"))
    o.append(ball((0, face_y - 0.01, hz - 0.03), 0.028, skin, scale=(1, 1.1, 1.2), seg=16, name="nose"))
    if beard:
        o.append(ball((0, -0.115, hz - 0.115), 0.095, mats["hair"], scale=(1.2, 0.7, 0.8), name="beard"))
    hands = {}
    for sx in (-1, 1):
        sh = Vector((sx * 0.2, 0, h - 0.02))
        if arms == "pray":  # hands together in front of the chest
            hand = Vector((sx * 0.035, -0.26, h + 0.06))
        elif arms == "up":
            hand = Vector((sx * 0.3, -0.12, h + 0.42))
        elif arms == "carry":  # cradling something in front of the chest
            hand = Vector((sx * 0.17, -0.27, h - 0.2))
        elif arms == "staff" and sx > 0:
            hand = Vector((0.34, -0.2, h - 0.1))
        else:
            hand = Vector((sx * 0.26, -0.08, h - 0.33))
        o.append(rod(sh, hand, 0.06, robe, name="arm"))
        o.append(ball(hand, 0.06, skin, seg=20, name="hand"))
        hands["R" if sx > 0 else "L"] = hand
    return o, hands


def staff(mats, base, top=1.75):
    m = mats["wood"]
    x, y = base
    o = [rod((x, y, 0), (x, y, top), 0.028, m, name="staff")]
    pts = [Vector((x + 0.12 * (1 - math.cos(a)), y, top + 0.12 * math.sin(a))) for a in
           [i * math.pi / 6 for i in range(7)]]
    for a, b in zip(pts, pts[1:]):
        o.append(rod(a, b, 0.028, m, name="crook"))
    return o


def lion(mats, rng, lying=False):
    """Clay lion about 0.9 tall, facing -Y."""
    L, Mn = mats["lion"], mats["mane"]
    bz = 0.28 if lying else 0.5
    o = [ball((0, 0.15, bz), 0.32, L, scale=(0.85, 1.6, 0.8), name="body")]
    hz, hy = bz + 0.28, -0.42
    for i in range(16):
        a = i / 16 * 2 * math.pi
        o.append(ball((0.26 * math.cos(a), hy + 0.06, hz + 0.26 * math.sin(a)), rng.uniform(0.1, 0.13), Mn,
                      seg=20, name="mane"))
    o.append(ball((0, hy + 0.04, hz), 0.25, Mn, scale=(1, 0.8, 1), name="manecore"))
    o.append(ball((0, hy - 0.06, hz), 0.2, L, name="head"))
    o.append(ball((0, hy - 0.22, hz - 0.07), 0.1, mats["muzzle"], scale=(1.3, 0.9, 0.8), name="muzzle"))
    o.append(ball((0, hy - 0.3, hz - 0.03), 0.035, mats["nose"], scale=(1.4, 1, 0.8), name="nose"))
    for sx in (-1, 1):
        o.append(ball((sx * 0.08, hy - 0.22, hz + 0.07), 0.03, mats["lioneye"], seg=16, name="eye"))
        o.append(ball((sx * 0.15, hy + 0.0, hz + 0.18), 0.06, L, scale=(1, 0.6, 1), name="ear"))
    for x in (-0.16, 0.16):
        for y in (-0.22, 0.5):
            if lying:
                o.append(ball((x, y - 0.12, 0.07), 0.09, L, scale=(0.9, 1.8, 0.7), name="paw"))
            else:
                o.append(rod((x, y, 0), (x, y, bz), 0.08, L, name="leg"))
                o.append(ball((x, y - 0.03, 0.05), 0.09, L, scale=(1, 1.3, 0.6), name="paw"))
    o.append(rod((0, 0.62, bz), (0.25, 0.95, bz - 0.15 if lying else bz + 0.15), 0.035, L, name="tail"))
    o.append(ball((0.25, 0.95, bz - 0.15 if lying else bz + 0.15), 0.07, Mn, name="tuft"))
    return o


def tree(mats, rng, loc, s=1.0):
    o = [rod((0, 0, 0), (0.05, 0.02, 0.6), 0.07, mats["trunk"], name="trunk"),
         rod((0.04, 0.02, 0.45), (-0.2, 0.05, 0.75), 0.04, mats["trunk"], name="branch")]
    for _ in range(11):
        o.append(ball((rng.uniform(-0.35, 0.3), rng.uniform(-0.25, 0.25), rng.uniform(0.7, 1.05)),
                      rng.uniform(0.15, 0.22), mats["olive"], seg=24, name="leaves"))
    return parent(o, "tree", loc, rng.uniform(0, 6), s)


# ---------------------------------------------------------------- world
def setup(look):
    sf.S = S = dict(LOOKS[look])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mats = {k: M(k, v) for k, v in C.items()}
    mats.update(eyewhite=M("eyewhite", (0.97, 0.96, 0.93), rough=0.3, clay=0),
                pupil=M("pupil", (0.02, 0.02, 0.025), rough=0.25, clay=0),
                spark=M("spark", (1, 1, 1), emit=(1, 1, 1), strength=3.0, clay=0),
                nose=M("nose", (0.12, 0.06, 0.06), rough=0.5),
                band=M("band", (0.55, 0.20, 0.14)), wood=M("wood", (0.46, 0.30, 0.17)),
                muzzle=M("muzzle", (0.93, 0.82, 0.62)),
                lioneye=M("lioneye", (0.06, 0.04, 0.03), rough=0.3, clay=0),
                glow=M("glow", (1.0, 0.62, 0.25), emit=(1.0, 0.6, 0.22), strength=14, clay=0))
    table = sf.wood(S["table"]) if look != "night" else M("table", S["table"], rough=0.6, clay=0)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.62))
    bpy.context.object.data.materials.append(table)
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*S["world"][0], 1)
    bg.inputs["Strength"].default_value = S["world"][1]
    sc.world = w
    en, col, pos, size = S["key"]
    d = bpy.data.lights.new("key", "AREA")
    d.energy, d.color, d.size = en, col, size
    k = bpy.data.objects.new("key", d)
    sc.collection.objects.link(k)
    k.location = pos
    k.rotation_euler = (Vector((0, 0, 0.5)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.cameras.new("cam")
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = S["fstop"]
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    sc.view_settings.view_transform, sc.view_settings.look = S["view"], S["look"]
    sc.view_settings.exposure = S["exposure"]
    return sc, mats, co


def base(mats, r=4.2):
    """Round clay base with a raised rim, sitting on the desk."""
    o = cone((0, 0, -0.36), r + 0.15, r + 0.15, 0.5, mats["dirt"], name="plinth", bevel=0.08)
    o.data.materials[0] = M("plinth", (0.45, 0.27, 0.17))
    cone((0, 0, -0.08), r, r, 0.14, mats["grass"], name="ground", bevel=0.06)


def hills(mats, rng, n=9, r=4.0, ymin=0.6):
    for _ in range(n):
        x, y = rng.uniform(-r * 0.9, r * 0.9), rng.uniform(ymin, r * 0.85)
        if x * x + y * y > (r - 0.6) ** 2:
            continue
        ball((x, y, -0.25), rng.uniform(0.7, 1.4), mats["grass2" if rng.random() < 0.5 else "grass"],
             scale=(1.3, 1.0, 0.55), name="hill")


def stones(mats, rng, n=14, r=3.6):
    for _ in range(n):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(0.6, r)
        ball((d * math.cos(a), d * math.sin(a), 0.0), rng.uniform(0.05, 0.13), mats["stone"],
             scale=(1.2, 1.0, 0.6), rot=(0, 0, rng.uniform(0, 3)), seg=20, name="stone")


def sky_card(mats, look, y=4.6, w=11, h=8, curve=True):
    """Painted backdrop card behind the model: a vertical gradient, with a clay sun or moon."""
    S = LOOKS[look]
    m = bpy.data.materials.new("sky")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*S["sky"][0], 1)
    ramp.color_ramp.elements[1].color = (*S["sky"][1], 1)
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[1].position = 0.8
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.35 if look != "night" else 0.6
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=w / 2, depth=h, location=(0, y - w / 2 + 1.6, h / 2 - 0.6))
    o = bpy.context.object
    o.name = "sky"
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < 0.0 or abs(f.normal.z) > 0.5],
                     context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    smooth_obj(o)
    o.data.materials.append(m)
    return o


def clouds(mats, rng, spots, mat):
    for (x, y, z, s) in spots:
        for _ in range(6):
            ball((x + rng.uniform(-0.5, 0.5) * s, y, z + rng.uniform(-0.1, 0.15) * s), rng.uniform(0.25, 0.4) * s,
                 mat, scale=(1.2, 0.45, 0.8), seg=24, name="cloud")


def aim(co, tgt, az, el, dist, lens):
    tgt = Vector(tgt)
    a, e = math.radians(az), math.radians(el)
    co.location = tgt + Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * dist
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    co.data.lens = lens
    co.data.dof.focus_distance = (tgt - co.location).length


# ---------------------------------------------------------------- scenes
def scene_pasture(look, rng, host_close=False):
    sc, mats, co = setup(look)
    base(mats)
    hills(mats, rng)
    stones(mats, rng)
    sky_card(mats, look)
    sunm = M("sun", (1.0, 0.86, 0.5), emit=(1.0, 0.8, 0.45), strength=4.0, clay=0.2)
    ball((1.15, 4.4, 3.0), 0.5, sunm, scale=(1, 0.3, 1), name="sun")
    clouds(mats, rng, [(-2.4, 4.0, 4.6, 1.0), (1.0, 4.1, 5.3, 0.8)], M("cloudm", (0.98, 0.96, 0.92), rough=0.9))
    for loc, s in [((-2.6, 2.4, 0), 1.1), ((2.9, 2.2, 0), 0.9), ((-1.2, 3.2, 0), 0.8)]:
        tree(mats, rng, loc, s)
    for loc, rz in [((1.6, 0.9, 0), 0.6), ((2.3, 1.5, 0), -0.4), ((-1.8, 1.0, 0), 0.9), ((1.1, 1.9, 0), 2.6),
                    ((-0.9, 1.8, 0), -0.8)]:
        parent(lamb(mats, rng), "sheep", loc, rz, 0.55)
    # host lamb, front and centre-left
    hx, hy = (-0.55, -0.9) if host_close else (-0.4, -0.75)
    host = parent(lamb(mats, rng, host=True), "pip", (hx, hy, 0), 0.25, 0.9)
    # the shepherd, carrying a lamb across his shoulders
    objs, hands = figure(mats, M("srobe", (0.60, 0.42, 0.27)), mats["skin"], cloth=mats["cloth"], beard=True,
                         arms="carry", sash=mats["sash"])
    carried = parent(lamb(mats, rng), "carried", (0.0, -0.3, 0.5), math.pi / 2 + 0.25, 0.55)
    sh = parent(objs + [carried], "shepherd", (0.42, 0.15, 0), -0.3, 1.15)
    for o in staff(mats, (0.36, -0.22), top=1.6):
        o.parent = sh
    if host_close:
        aim(co, (-0.55, -0.9, 0.55), -82, 9, 4.4, 55)
        co.data.dof.focus_distance = (Vector((-0.55, -1.25, 0.6)) - co.location).length
    else:
        aim(co, (0.08, 0.3, 1.2), -86, 5, 6.2, 50)
        co.data.dof.focus_distance = (Vector((0.3, -0.2, 0.8)) - co.location).length
    return sc


def scene_den(rng):
    sc, mats, co = setup("night")
    base(mats, r=3.6)
    ground = bpy.data.objects["ground"]
    ground.data.materials[0] = M("denfloor", (0.42, 0.36, 0.30))
    sky_card(mats, "night")
    moon = M("moon", (0.9, 0.92, 1.0), emit=(0.85, 0.9, 1.0), strength=3.0, clay=0.3)
    ball((-1.6, 4.0, 4.6), 0.42, moon, scale=(1, 0.3, 1), name="moon")
    starm = M("star", (1, 1, 1), emit=(1, 0.95, 0.85), strength=8, clay=0)
    for _ in range(26):
        ball((rng.uniform(-4, 4), 4.3, rng.uniform(3.2, 6.5)), rng.uniform(0.02, 0.04), starm, seg=8, name="star")
    # the pit wall: a ring of big clay rocks, open towards the camera
    for i in range(30):
        a = math.radians(5 + i * (170 / 29))
        r = 3.0 + rng.uniform(-0.2, 0.2)
        for z in (0.2, 0.9, 1.6):
            ball((r * math.cos(a), r * math.sin(a), z + rng.uniform(-0.1, 0.1)), rng.uniform(0.42, 0.6),
                 mats["rock" if rng.random() < 0.5 else "rock2"], scale=(1.1, 1.0, 0.75), seg=24, name="rock")
    # Daniel kneeling, praying, in a pool of moonlight
    objs, _ = figure(mats, mats["robe3"], mats["skin2"], cloth=None, beard=True, arms="pray", kneel=True,
                     sash=mats["sash"])
    parent(objs, "daniel", (0, 0.1, 0), 0.0, 1.0)
    fl = bpy.data.lights.new("fill", "AREA")
    fl.energy, fl.color, fl.size = 70, (0.6, 0.7, 1.0), 2.0
    fo = bpy.data.objects.new("fill", fl)
    sc.collection.objects.link(fo)
    fo.location = (-0.5, -3.0, 1.6)
    fo.rotation_euler = (Vector((0, 0.1, 1.0)) - fo.location).to_track_quat("-Z", "Y").to_euler()
    for loc, rz, ly in [((-1.05, 0.75, 0), -0.9, True), ((1.1, 0.9, 0), 0.8, True), ((0.9, 1.9, 0), 0.3, False),
                        ((-0.9, 2.0, 0), -0.3, False)]:
        parent(lion(mats, rng, lying=ly), "lion", loc, rz, 1.0)
    # moonbeam from above + a warm oil lamp on a ledge
    sp = bpy.data.lights.new("beam", "SPOT")
    sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 2200, (0.75, 0.85, 1.0), 0.45, 0.4, 0.3
    so = bpy.data.objects.new("beam", sp)
    sc.collection.objects.link(so)
    so.location = (0.3, -0.4, 8.5)
    so.rotation_euler = (Vector((0, 0.1, 0)) - so.location).to_track_quat("-Z", "Y").to_euler()
    cone((2.0, 0.2, 0.08), 0.12, 0.07, 0.12, mats["dirt"], name="lamp")
    ball((2.0, 0.2, 0.2), 0.035, mats["glow"], name="flame")
    pl = bpy.data.lights.new("lampl", "POINT")
    pl.energy, pl.color, pl.shadow_soft_size = 60, (1.0, 0.6, 0.25), 0.1
    po = bpy.data.objects.new("lampl", pl)
    sc.collection.objects.link(po)
    po.location = (2.0, 0.2, 0.35)
    aim(co, (0, 0.8, 1.05), -90, 9, 5.6, 40)
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--res", default="1080x1920")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--only", default="host,story,den")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for key in a.only.split(","):
        rng = random.Random(7)
        if key == "host":
            sc = scene_pasture("story", rng, host_close=True)
        elif key == "shepherd":
            sc = scene_pasture("day", rng)
        elif key == "story":
            sc = scene_pasture("story", rng)
        else:
            sc = scene_den(rng)
        r = sc.render
        r.engine = "CYCLES"
        sc.cycles.samples = a.samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
        r.resolution_x, r.resolution_y = map(int, a.res.split("x"))
        r.resolution_percentage = 100
        r.filepath = str(out / f"lamb_{key}.png")
        bpy.ops.render.render(write_still=True)
        print("WROTE", r.filepath, flush=True)


if __name__ == "__main__":
    main()

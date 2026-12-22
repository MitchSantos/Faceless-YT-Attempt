"""Folklore-survival channel: style frames. One POV scene (night forest path, stone lantern, a tall figure far
down the path) in several looks. Procedural only (no downloaded assets).
    python tools/horror/style_frames.py OUT_DIR [--res 540x960] [--samples 48] [--only cine,vhs,ink,dusk]
"""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def bark():
    m, nt, b = node_mat("bark")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6, 6, 0.8)          # long vertical grooves
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 3.0
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 14
    no.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], no.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "ADD"
    nt.links.new(vo.outputs["Distance"], mix.inputs[0])
    nt.links.new(no.outputs["Fac"], mix.inputs[1])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.05
    nt.links.new(mix.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.020, 0.016, 0.013, 1)
    ramp.color_ramp.elements[1].color = (0.11, 0.09, 0.075, 1)
    nt.links.new(no.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    return m


def ground():
    m, nt, b = node_mat("ground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 3
    no.inputs["Detail"].default_value = 10
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 40       # leaf litter / pebbles
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.025, 0.022, 0.016, 1)
    ramp.color_ramp.elements[1].color = (0.12, 0.10, 0.07, 1)
    nt.links.new(no.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.7
    nt.links.new(vo.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.1     # matte: no moon glare off the path
    return m


def stone():
    m, nt, b = node_mat("stone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 9
    no.inputs["Detail"].default_value = 12
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.055, 0.045, 1)    # moss-dark
    ramp.color_ramp.elements[1].color = (0.30, 0.29, 0.26, 1)
    nt.links.new(no.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(no.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.85
    return m


def simple(name, col, rough=0.8, emit=None, strength=0.0):
    m, nt, b = node_mat(name)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True


def cyl(loc, r1, r2, h, m, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    smooth(o)
    o.data.materials.append(m)
    return o


def boxo(loc, s, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = (s[0] / 2, s[1] / 2, s[2] / 2)
    bv = o.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = min(s) * 0.12, 2
    o.data.materials.append(m)
    return o


def sph(loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    smooth(o)
    o.data.materials.append(m)
    return o


def tree(rng, x, y, M):
    h = rng.uniform(9, 16)
    r = rng.uniform(0.18, 0.42)
    t = cyl((x, y, h / 2 - 0.3), r, r * 0.35, h, M["bark"], rot=(rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0))
    for _ in range(rng.randint(2, 5)):  # bare, crooked branches
        z = rng.uniform(2.5, h * 0.85)
        a = rng.uniform(0, 2 * math.pi)
        L = rng.uniform(1.0, 3.0)
        d = Vector((math.cos(a), math.sin(a), rng.uniform(0.2, 0.9))).normalized()
        c = Vector((x, y, z)) + d * L / 2
        b = cyl(c, r * 0.3, 0.02, L, M["bark"], v=8)
        b.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return t


def lantern(M, loc):
    """Ishidoro (stone lantern) with a faint candle inside."""
    x, y = loc
    st = M["stone"]
    cyl((x, y, 0.12), 0.32, 0.36, 0.24, st, v=6)
    cyl((x, y, 0.62), 0.11, 0.13, 0.8, st, v=6)
    boxo((x, y, 1.08), (0.5, 0.5, 0.14), st)
    boxo((x, y, 1.33), (0.40, 0.40, 0.36), M["stone_dark"])
    for dx, dy in ((0, -0.205), (0.205, 0)):
        boxo((x + dx, y + dy, 1.33), (0.16 if dy else 0.02, 0.02 if dy else 0.16, 0.18), M["candle"])
    cyl((x, y, 1.66), 0.5, 0.05, 0.32, st, v=6)
    sph((x, y, 1.86), 0.08, st)
    lt = bpy.data.lights.new("candle", "POINT")
    lt.energy, lt.color, lt.shadow_soft_size = 6, (1.0, 0.55, 0.2), 0.03
    o = bpy.data.objects.new("candle", lt)
    bpy.context.collection.objects.link(o)
    o.location = (x, y, 1.33)


def figure(M, loc):
    """A yurei: white burial kimono, long black hair hanging over a bowed face, arms limp. Public-domain folklore."""
    x, y = loc
    robe, hair, skin = M["kimono"], M["hairblack"], M["paleskin"]
    cyl((x, y, 0.78), 0.34, 0.18, 1.56, robe, v=24)                                  # kimono, wide at the hem
    sph((x, y, 1.58), 0.2, robe, scale=(1.2, 0.85, 0.55))                            # shoulders
    sph((x, y - 0.03, 1.80), 0.12, skin, scale=(0.9, 0.95, 1.15))                    # head, bowed forward
    sph((x, y - 0.01, 1.84), 0.135, hair, scale=(1.0, 1.0, 1.05))                    # hair over the head
    for i in range(9):                                                                # strands down the front
        dx = -0.1 + 0.025 * i
        o = cyl((x + dx, y - 0.11, 1.45), 0.03, 0.012, 0.75, hair, v=8)
        o.rotation_euler = (0.06, 0.04 * (i - 4), 0)
    for sx in (-1, 1):                                                                # sleeves and pale hands
        a = cyl((x + sx * 0.25, y - 0.04, 1.2), 0.09, 0.07, 0.7, robe, v=12)
        a.rotation_euler = (0.12, sx * 0.06, 0)
        sph((x + sx * 0.27, y - 0.09, 0.82), 0.04, skin, scale=(0.7, 0.8, 1.5))
    for sx in (-1, 1):                                                                # one eye glints between strands
        if sx < 0:
            sph((x - 0.035, y - 0.125, 1.81), 0.011, M["eyes"])


def build(look, rng, bare=False):
    """bare: only camera, moon, sky and colour settings, for episodes that bring their own world."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M = dict(bark=bark(), ground=ground(), stone=stone(), stone_dark=simple("sd", (0.02, 0.02, 0.02), 0.9),
             candle=simple("candle", (1, 0.6, 0.3), emit=(1, 0.55, 0.2), strength=6),
             kimono=simple("kimono", (0.80, 0.80, 0.76), 0.9), hairblack=simple("hairb", (0.006, 0.006, 0.007), 0.5),
             paleskin=simple("pale", (0.62, 0.62, 0.60), 0.6),
             eyes=simple("eyes", (1, 1, 1), emit=(1.0, 0.92, 0.75) if look != "ink" else (1, 0.05, 0.02),
                         strength=6 if look != "dusk" else 0.0))
    if not bare:
        # ground with displacement
        bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 25, 0))
        g = bpy.context.object
        sub = g.modifiers.new("s", "SUBSURF")
        sub.subdivision_type, sub.levels, sub.render_levels = "SIMPLE", 6, 6
        tex = bpy.data.textures.new("gn", "CLOUDS")
        tex.noise_scale = 1.4
        dp = g.modifiers.new("d", "DISPLACE")
        dp.texture, dp.strength = tex, 0.35
        g.data.materials.append(M["ground"])
        # path: a slightly paler, sunken strip
        path = ground()
        path.node_tree.nodes["Color Ramp"].color_ramp.elements[1].color = (0.075, 0.062, 0.045, 1)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0.2, 20, 0.16))
        p = bpy.context.object
        p.scale = (1.6, 40, 1)
        p.data.materials.append(path)
        # trees: both sides of the path, thicker into the distance
        for _ in range(120):
            side = rng.choice((-1, 1))
            x = side * rng.uniform(1.8, 14)
            y = rng.uniform(1.0, 50)
            tree(rng, x, y, M)
        lantern(M, (1.7, 4.2))
        figure(M, (0.35, 7.5))
        # roots / rocks along the path
        rock = simple("rock", (0.05, 0.048, 0.042), 0.9)
        for _ in range(40):
            sph((rng.uniform(-1.6, 1.9), rng.uniform(1.5, 25), 0.12), rng.uniform(0.05, 0.22), rock,
                scale=(1.3, 1.0, 0.5))
    # world + fog
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    # fog lives in a box around the scene (a world volume would swallow the moonlight)
    fm = bpy.data.materials.new("fog")
    fm.use_nodes = True
    fnt = fm.node_tree
    fnt.nodes.remove(fnt.nodes["Principled BSDF"])
    vol = fnt.nodes.new("ShaderNodeVolumePrincipled")
    fnt.links.new(vol.outputs["Volume"], fnt.nodes["Material Output"].inputs["Volume"])
    if not bare:
        bpy.ops.mesh.primitive_cube_add(location=(0, 22, 6))
        fb = bpy.context.object
        fb.scale = (22, 26, 6.5)
        fb.data.materials.append(fm)
    LOOK = {
        "cine": dict(sky=(0.010, 0.014, 0.024), sky_s=0.6, fog=0.016, fog_col=(0.50, 0.58, 0.72), moon=(1.3, (0.55, 0.65, 1.0)),
                     torch=900, exposure=1.0),
        "vhs": dict(sky=(0.010, 0.012, 0.016), sky_s=0.4, fog=0.012, fog_col=(0.6, 0.6, 0.6), moon=(0.8, (0.7, 0.8, 1.0)),
                    torch=1400, exposure=1.8),
        "ink": dict(sky=(0.02, 0.02, 0.02), sky_s=0.6, fog=0.014, fog_col=(0.8, 0.8, 0.8), moon=(2.0, (1, 1, 1)),
                    torch=800, exposure=1.2),
        "dusk": dict(sky=(0.36, 0.38, 0.40), sky_s=1.0, fog=0.045, fog_col=(0.72, 0.74, 0.76), moon=(1.4, (0.85, 0.88, 0.95)),
                     torch=0, exposure=-0.2),
    }[look]
    bg.inputs["Color"].default_value = (*LOOK["sky"], 1)
    bg.inputs["Strength"].default_value = LOOK["sky_s"]
    vol.inputs["Density"].default_value = LOOK["fog"]
    vol.inputs["Color"].default_value = (*LOOK["fog_col"], 1)
    vol.inputs["Anisotropy"].default_value = 0.6
    sc.world = w
    sun = bpy.data.lights.new("moon", "SUN")
    sun.energy, sun.color = LOOK["moon"]
    sun.angle = 0.02
    so = bpy.data.objects.new("moon", sun)
    sc.collection.objects.link(so)
    so.location = (3, 70, 28)           # behind the scene: back-light through the fog, silhouettes
    so.rotation_euler = (Vector((0, 0, 0)) - so.location).to_track_quat("-Z", "Y").to_euler()
    # camera: POV, eye height, slight dutch tilt
    cam = bpy.data.cameras.new("cam")
    cam.lens = 24
    cam.dof.use_dof = True
    cam.dof.focus_distance = 6.0
    cam.dof.aperture_fstop = 2.8
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    co.location = (0.05, -1.0, 1.62)
    co.rotation_euler = (math.radians(88), math.radians(-2.0), 0)
    if LOOK["torch"]:
        sp = bpy.data.lights.new("torch", "SPOT")
        sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = LOOK["torch"], (1.0, 0.92, 0.78), 0.5, 0.35, 0.04
        to = bpy.data.objects.new("torch", sp)
        sc.collection.objects.link(to)
        to.location = (0.1, -1.0, 1.5)
        to.rotation_euler = (Vector((0.3, 9, 0.2)) - to.location).to_track_quat("-Z", "Y").to_euler()
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast" if look != "dusk" else "AgX - Medium Low Contrast"
    sc.view_settings.exposure = LOOK["exposure"]
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--only", default="cine,vhs,ink,dusk")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for look in a.only.split(","):
        sc = build(look, random.Random(5))
        r = sc.render
        r.engine = "CYCLES"
        sc.cycles.samples = a.samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 4
        sc.cycles.volume_step_rate = 2.0
        r.resolution_x, r.resolution_y = map(int, a.res.split("x"))
        r.filepath = str(out / f"raw_{look}.png")
        bpy.ops.render.render(write_still=True)
        print("WROTE", r.filepath, flush=True)


if __name__ == "__main__":
    main()

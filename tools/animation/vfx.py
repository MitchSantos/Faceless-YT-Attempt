"""Glow and effects: bloom, auras, shockwave rings, sparkles, light beams, a power-up flash, dust and hit bursts.

Every effect is emissive geometry with its own fading material, so bloom (compositor glare) makes it glow.
All times are in seconds.
"""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

import blocky as B

COLORS = {"gold": "#ffd23f", "cyan": "#36f0ff", "pink": "#ff4fb8", "green": "#5dff7a", "purple": "#a65bff",
          "red": "#ff4040", "white": "#ffffff"}
_n = [0]
PRE = 2.5 / B.FPS   # a "before" key must land on an earlier frame than the start key, or it overwrites it


def _uid(tag):
    _n[0] += 1
    return f"fx_{tag}{_n[0]}"


def _lin(hexc):
    h = COLORS.get(hexc, hexc).lstrip("#")
    return [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]


# ---------------------------------------------------------------- bloom
def bloom(threshold: float = 1.4, strength: float = 0.55, size: float = 0.55):
    """Compositor glare. Threshold sits above the sky and sunlit whites, so only lights and effects glow."""
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new("bloom", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    gl = ng.nodes.new("CompositorNodeGlare")
    out = ng.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Quality"].default_value = "Medium"
    gl.inputs["Threshold"].default_value = threshold
    gl.inputs["Strength"].default_value = strength
    gl.inputs["Size"].default_value = size
    ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ng.links.new(gl.outputs[0], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.compositor_device = "CPU"    # the GPU compositor needs EGL, which headless machines often lack
    sc.render.use_compositing = True


# ---------------------------------------------------------------- fading glow material
def glow_mat(color, strength=6.0, gradient=False, rim=False):
    """Emission mixed with transparency. Returns (material, fac socket, strength socket) for keyframing.
    gradient=True fades alpha toward the top of the object (generated Z): for auras and beams."""
    m = bpy.data.materials.new(_uid("mat"))
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*_lin(color), 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    fac = mix.inputs["Fac"]
    if gradient:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.95, (0, 0, 0, 1)
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mul.inputs[0])
        nt.links.new(mul.outputs[0], mix.inputs["Fac"])
        fac = mul.inputs[1]
        if rim:   # glow at the silhouette edges, clear in the middle: never hides the face inside
            lw = nt.nodes.new("ShaderNodeLayerWeight")
            lw.inputs["Blend"].default_value = 0.45
            pw = nt.nodes.new("ShaderNodeMath")
            pw.operation = "POWER"
            pw.inputs[1].default_value = 1.6
            mul2 = nt.nodes.new("ShaderNodeMath")
            mul2.operation = "MULTIPLY"
            nt.links.new(lw.outputs["Facing"], pw.inputs[0])
            nt.links.new(ramp.outputs["Color"], mul2.inputs[0])
            nt.links.new(pw.outputs[0], mul2.inputs[1])
            nt.links.new(mul2.outputs[0], mul.inputs[0])
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
            break
        except (AttributeError, TypeError):
            pass
    return m, fac, em.inputs["Strength"]


def kv(sock, t, v):
    sock.default_value = v
    sock.keyframe_insert("default_value", frame=max(1, B.sec(t)))


def fade(fac, t0, t_in, t_hold_end, t_out, peak=1.0):
    kv(fac, t0 - PRE, 0.0)
    kv(fac, t0 + t_in, peak)
    kv(fac, t_hold_end, peak)
    kv(fac, t_hold_end + t_out, 0.0)


def alive(ob, t_on, t_off):
    """Hidden from render outside [t_on, t_off]. A faded-out effect still costs a transparency layer; stack enough
    of them (shells, decals, name tags) and Cycles runs out of transparent bounces and paints BLACK."""
    for tt, hide in ((0, True), (t_on - PRE, False), (t_off + PRE, True)):
        ob.hide_render = hide
        ob.keyframe_insert("hide_render", frame=max(1, B.sec(tt)))


def kscale(ob, t, s):
    ob.scale = s if isinstance(s, tuple) else (s, s, s)
    ob.keyframe_insert("scale", frame=max(1, B.sec(t)))


def _mesh(name, verts, faces, mat, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    ob.parent, ob.location = parent, loc
    ob.visible_shadow = False
    return ob


def torus(name, mat, major=1.0, minor=0.06, seg=48, mseg=8, **kw):
    v, f = [], []
    for i in range(seg):
        a = i * 2 * math.pi / seg
        for j in range(mseg):
            b = j * 2 * math.pi / mseg
            rr = major + minor * math.cos(b)
            v.append((rr * math.cos(a), rr * math.sin(a), minor * math.sin(b)))
    for i in range(seg):
        for j in range(mseg):
            a, b = i * mseg + j, i * mseg + (j + 1) % mseg
            c, d = ((i + 1) % seg) * mseg + (j + 1) % mseg, ((i + 1) % seg) * mseg + j
            f.append((a, b, c, d))
    return _mesh(name, v, f, mat, **kw)


def tube(name, mat, r=1.0, h=1.0, seg=40, **kw):
    """An open cylinder (no caps): the body of an aura or a beam."""
    v = [(r * math.cos(i * 2 * math.pi / seg), r * math.sin(i * 2 * math.pi / seg), z) for z in (0, h) for i in range(seg)]
    f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    return _mesh(name, v, f, mat, **kw)


def disc(name, mat, r=1.0, seg=40, **kw):
    v = [(0, 0, 0)] + [(r * math.cos(i * 2 * math.pi / seg), r * math.sin(i * 2 * math.pi / seg), 0) for i in range(seg)]
    f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    return _mesh(name, v, f, mat, **kw)


def star(name, mat, r=0.5, spikes=10, **kw):
    """A spiky 3D burst (reads as a hit spark from any camera angle)."""
    rnd = random.Random(name)
    v, f = [(0, 0, 0)], []
    for i in range(spikes):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        side = d.orthogonal().normalized() * r * 0.18
        side2 = d.cross(side).normalized() * r * 0.18
        k = len(v)
        v += [tuple(d * r * rnd.uniform(0.7, 1.2)), tuple(side), tuple(side2), tuple(-side), tuple(-side2)]
        f += [(k + 1, k, k + 2), (k + 2, k, k + 3), (k + 3, k, k + 4), (k + 4, k, k + 1)]
        v[k] = v[k]
    return _mesh(name, v, [(a, b, c) for a, b, c in f], mat, **kw)


def point_light(name, color, t0, t1, energy=200, loc=(0, 0, 1), parent=None, t_in=0.15, t_out=0.3):
    ob = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    bpy.context.scene.collection.objects.link(ob)
    ob.data.color = _lin(color)
    ob.data.shadow_soft_size = 0.5
    ob.parent, ob.location = parent, loc
    for t, e in ((t0 - PRE, 0), (t0 + t_in, energy), (t1, energy), (t1 + t_out, 0)):
        ob.data.energy = e
        ob.data.keyframe_insert("energy", frame=max(1, B.sec(t)))
    return ob


# ---------------------------------------------------------------- effects
def ring(center, t, color="white", r1=3.0, dur=0.55, z=0.12, thick=0.07, vertical=False):
    """An expanding shockwave ring on the ground (or vertical, around a pop)."""
    m, fac, st = glow_mat(color, 8.0)
    ob = torus(_uid("ring"), m, 1.0, thick, loc=(center[0], center[1], center[2] if vertical else z))
    if vertical:
        ob.rotation_euler = (math.pi / 2, 0, 0)
    kscale(ob, t - PRE, 0.05)
    kscale(ob, t, 0.2)
    kscale(ob, t + dur, r1)
    kv(fac, t - PRE, 0.0)
    kv(fac, t, 1.0)
    kv(fac, t + dur * 0.4, 0.9)
    kv(fac, t + dur, 0.0)
    return ob


def sparkles(center, t, color="gold", n=22, spread=1.3, dur=0.9, seed=1, up=0.6):
    """A burst of twinkling glints that drift out and fade."""
    rnd = random.Random(seed)
    c = Vector(center)
    m, fac, st = glow_mat(color, 9.0)
    fade(fac, t, 0.05, t + dur * 0.6, dur * 0.4)
    for i in range(n):
        ob = star(_uid("glint"), m, r=rnd.uniform(0.1, 0.2), spikes=6, loc=tuple(c))
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 1) + up)).normalized() * spread * rnd.uniform(0.5, 1)
        ph = rnd.uniform(0, 0.25)
        kscale(ob, t + ph - PRE, 0.001)
        for k in range(6):
            tt = t + ph + k * dur / 5
            ob.location = tuple(c + d * (1 - (1 - k / 5) ** 2))
            ob.keyframe_insert("location", frame=B.sec(tt))
            kscale(ob, tt, (1.3 if k % 2 == 0 else 0.5) * (1 - k / 7))
        kscale(ob, t + ph + dur + PRE, 0.001)


def hit(center, t, color="white", size=0.6, dur=0.22):
    """A spiky hit spark: snaps big, then gone."""
    m, fac, st = glow_mat(color, 10.0)
    ob = star(_uid("hit"), m, r=1.0, spikes=12, loc=tuple(center))
    ob.rotation_euler = (random.random(), random.random(), random.random())
    kscale(ob, t - PRE, 0.001)
    kscale(ob, t + 0.05, size * 1.2)
    kscale(ob, t + dur, size * 0.5)
    kscale(ob, t + dur + PRE, 0.001)
    kv(fac, t, 1.0)
    kv(fac, t + dur, 0.0)
    return ob


def dust(center, t, n=9, seed=2, color="#f2efe8", spread=0.9):
    """Soft puffs kicked up by a fall or a landing (not glowing)."""
    rnd = random.Random(seed)
    c = Vector((center[0], center[1], 0.12))
    for i in range(n):
        a = i * 2 * math.pi / n + rnd.uniform(-0.3, 0.3)
        ob = B.box(_uid("dust"), (0.22, 0.22, 0.22), color, None, tuple(c), bevel=0.08, rough=1.0)
        ob.visible_shadow = False
        end = c + Vector((math.cos(a), math.sin(a), 0)) * spread * rnd.uniform(0.6, 1.0) + Vector((0, 0, rnd.uniform(0.1, 0.4)))
        kscale(ob, t - PRE, 0.001)
        ob.location = tuple(c)
        ob.keyframe_insert("location", frame=B.sec(t))
        kscale(ob, t + 0.1, rnd.uniform(0.9, 1.4))
        ob.location = tuple(end)
        ob.keyframe_insert("location", frame=B.sec(t + 0.55))
        kscale(ob, t + 0.55, 0.001)


def aura(root, t0, t1, color="gold", height=2.6, radius=0.75, seed=3):
    """A power-up aura that follows a character: glowing shells, a ground ring, rising motes, coloured light."""
    rnd = random.Random(seed)
    t1 = max(t1, t0 + 0.4)
    for k, (rr, hh, sp) in enumerate([(radius, height, 0.6), (radius * 0.82, height * 0.8, -0.9)]):
        m, fac, st = glow_mat(color, 6.0, gradient=True, rim=True)
        sh = tube(_uid("aura"), m, rr, hh, parent=root)
        fade(fac, t0, 0.2, t1, 0.3, peak=1.0 - k * 0.3)
        alive(sh, t0, t1 + 0.35)
        t = t0
        while t < t1 + 0.3:   # breathing pulse
            kscale(sh, t, (1.0, 1.0, 1.0))
            kscale(sh, t + 0.18, (1.08, 1.08, 1.05))
            t += 0.36
    m, fac, st = glow_mat(color, 8.0)
    gr = torus(_uid("aura_ring"), m, radius * 1.05, 0.05, parent=root, loc=(0, 0, 0.05))
    fade(fac, t0, 0.15, t1, 0.3)
    alive(gr, t0, t1 + 0.35)
    m2, fac2, st2 = glow_mat(color, 9.0)
    fade(fac2, t0, 0.15, t1, 0.3)
    n = int((t1 - t0) * 10) + 6
    for i in range(n):   # motes rise around the body, staggered over the aura's life
        a = rnd.uniform(0, 2 * math.pi)
        rr = radius * rnd.uniform(0.6, 1.0)
        mo = B.box(_uid("mote"), (0.07, 0.07, 0.14), "#ffffff", root, (rr * math.cos(a), rr * math.sin(a), 0.1), bevel=0.0)
        mo.data.materials[0] = m2
        mo.visible_shadow = False
        ts = t0 + (t1 - t0) * i / n
        alive(mo, ts, ts + 0.75)
        kscale(mo, ts - PRE, 0.001)
        mo.keyframe_insert("location", frame=B.sec(ts))
        kscale(mo, ts, 1.0)
        mo.location.z = rnd.uniform(1.6, height + 0.4)
        mo.keyframe_insert("location", frame=B.sec(ts + 0.7))
        kscale(mo, ts + 0.7, 0.001)
    point_light(_uid("aura_light"), color, t0, t1, 70, (0, -1.0, 1.4), parent=root)


def beam(pos, t0, t1, color="white", radius=0.7, height=25.0):
    """A pillar of light from the sky: the chosen-one / power-up moment."""
    m, fac, st = glow_mat(color, 3.5, gradient=True, rim=True)
    ob = tube(_uid("beam"), m, radius * 1.25, height, loc=(pos[0], pos[1], 0))
    kscale(ob, t0 - PRE, (0.05, 0.05, 1))
    kscale(ob, t0 + 0.15, (1.15, 1.15, 1))
    kscale(ob, t0 + 0.3, (1, 1, 1))
    kscale(ob, t1, (1, 1, 1))
    kscale(ob, t1 + 0.3, (0.05, 0.05, 1))
    fade(fac, t0, 0.12, t1, 0.3, peak=1.0)
    alive(ob, t0, t1 + 0.35)
    # the core is kept faint: whoever stands in the beam must stay readable (the first render washed Pip's face out)
    m2, fac2, _ = glow_mat(color, 4.0, gradient=True, rim=True)
    core = tube(_uid("beam_core"), m2, radius * 0.4, height, loc=(pos[0], pos[1], 0))
    fade(fac2, t0, 0.12, t1, 0.3, peak=0.25)
    alive(core, t0, t1 + 0.35)
    ring((pos[0], pos[1], 0), t0 + 0.05, color, r1=2.5, dur=0.5)
    point_light(_uid("beam_light"), color, t0, t1, 140, (pos[0], pos[1] - 0.8, 3.2))
    return ob, core


def flash(t, color="white", dur=0.25, peak=0.3):
    """Full-frame flash: a glowing card in front of every shot camera (call after the cameras exist)."""
    peak = min(peak, 0.35)   # never a white-out: the frame behind must stay readable
    m, fac, st = glow_mat(color, 1.0)
    kv(fac, t - PRE, 0.0)
    kv(fac, t, peak)
    kv(fac, t + dur, 0.0)
    for cam in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        card = _mesh(_uid("flash"), [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, parent=cam,
                     loc=(0, 0, -0.12))
        card.visible_shadow = False
        for tt, hide in ((0, True), (t - PRE, False), (t + dur + PRE, True)):   # other cameras' cards: never in frame
            card.hide_render = hide
            card.keyframe_insert("hide_render", frame=max(1, B.sec(tt)))

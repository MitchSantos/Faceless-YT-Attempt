"""The frozen sea at night: wind-carved snow, a window of clear black ice, northern lights, a small fishing cabin and what is under it.
The figure below the ice is only a pale face, drifting hair, a wet dark coat and long webbed hands."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import detail as D
import hag as H
import village as V
import wheat as W

IX, IY = 0.6, 27.0                         # the clear ice


def edge(a):
    """Radius of the clear ice in direction a."""
    return 4.6 + 0.9 * np.sin(2 * a + 0.6) + 0.55 * np.sin(5 * a + 2) + 0.22 * np.sin(11 * a)


# ---------------------------------------------------------------- sky
def aurora():
    """Curtains of light. Returns the socket that moves them and the one that sets their strength."""
    m = bpy.data.materials.new("aurora")
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    N = n.nodes.new
    uv, sp, cm, no, rp, mr, mu, mu2, vp, em, tr, mx, ou = (N(k) for k in ("ShaderNodeUVMap", "ShaderNodeSeparateXYZ", "ShaderNodeCombineXYZ", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMath",
                                                                         "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    uv.uv_map = "uv"
    n.links.new(uv.outputs[0], sp.inputs[0])
    sx = N("ShaderNodeMath")
    sx.operation, sx.inputs[1].default_value = "MULTIPLY", 34.0
    n.links.new(sp.outputs["X"], sx.inputs[0]), n.links.new(sx.outputs[0], cm.inputs["X"])
    sy = N("ShaderNodeMath")
    sy.operation, sy.inputs[1].default_value = "MULTIPLY", 0.55
    n.links.new(sp.outputs["Y"], sy.inputs[0]), n.links.new(sy.outputs[0], cm.inputs["Y"])
    no.noise_dimensions = "4D"
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.0, 4
    n.links.new(cm.outputs[0], no.inputs["Vector"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.36, 0.72
    n.links.new(no.outputs["Fac"], mr.inputs["Value"])
    e = vp.color_ramp.elements                                 # height profile
    e[0].position, e[0].color = 0.0, (0, 0, 0, 1)
    e[1].position, e[1].color = 1.0, (0, 0, 0, 1)
    for p, c in ((0.05, 0.75), (0.12, 1.0), (0.35, 0.42), (0.70, 0.12)):
        e.new(p).color = (c, c, c, 1)
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.08, 1.0, 0.36, 1)
    e[1].position, e[1].color = 1.0, (0.42, 0.10, 0.75, 1)
    e.new(0.40).color = (0.05, 0.80, 0.55, 1)
    n.links.new(sp.outputs["Y"], vp.inputs[0]), n.links.new(sp.outputs["Y"], rp.inputs[0])
    mu.operation = mu2.operation = "MULTIPLY"
    n.links.new(mr.outputs["Result"], mu.inputs[0]), n.links.new(vp.outputs[0], mu.inputs[1])
    n.links.new(mu.outputs[0], mu2.inputs[0])
    mu2.inputs[1].default_value = 1.0
    ue, us, ab, sm, mu3 = (N(k) for k in ("ShaderNodeUVMap", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeMath"))      # every curtain thins out toward its two ends
    ue.uv_map, ab.operation, ab.inputs[1].default_value, sm.interpolation_type, mu3.operation = "end", "PINGPONG", 0.5, "SMOOTHSTEP", "MULTIPLY"
    sm.inputs["From Min"].default_value, sm.inputs["From Max"].default_value = 0.01, 0.17
    n.links.new(ue.outputs[0], us.inputs[0]), n.links.new(us.outputs["X"], ab.inputs[0]), n.links.new(ab.outputs[0], sm.inputs["Value"])
    n.links.new(mu.outputs[0], mu3.inputs[0]), n.links.new(sm.outputs["Result"], mu3.inputs[1]), n.links.new(mu3.outputs[0], mu2.inputs[0])
    ad = N("ShaderNodeAddShader")
    n.links.new(rp.outputs[0], em.inputs["Color"]), n.links.new(mu2.outputs[0], em.inputs["Strength"])
    n.links.new(tr.outputs[0], ad.inputs[0]), n.links.new(em.outputs[0], ad.inputs[1]), n.links.new(ad.outputs[0], ou.inputs["Surface"])
    n.nodes.remove(mx)
    paths = [lambda u: (-300 + 600 * u, 230 + 30 * math.sin(u * 7 + 0.5) + 5 * math.sin(u * 23), 40, 135), lambda u: (260 - 560 * u, 150 + 55 * math.sin(u * 6 + 2) + 5 * math.sin(u * 27 + 1), 62, 120),
             lambda u: (-170 + 330 * u, 20 + 60 * math.sin(u * 5.5 + 1) + 14 * math.sin(u * 21), 95, 130), lambda u: (-320 + 640 * u, -210 - 50 * math.sin(u * 6), 50, 120)]
    for k, f in enumerate(paths):
        bm = bmesh.new()
        bm.loops.layers.uv.new("uv"), bm.loops.layers.uv.new("end")
        L, L2 = bm.loops.layers.uv["uv"], bm.loops.layers.uv["end"]
        prev = None
        for i in range(181):
            x, y, z, h = f(i / 180)
            row = [bm.verts.new((x + 0.10 * h * j / 8, y + 0.16 * h * j / 8, z + h * j / 8)) for j in range(9)]
            if prev:
                for j in range(8):
                    q = bm.faces.new((prev[j], row[j], row[j + 1], prev[j + 1]))
                    for lp, (a, b) in zip(q.loops, ((i - 1, j), (i, j), (i, j + 1), (i - 1, j + 1))):
                        lp[L].uv, lp[L2].uv = (a / 180 + k * 3.7, b / 8), (a / 180, 0)
            prev = row
        o = D.obj("aurora", bm, m)
        o.visible_shadow = o.visible_diffuse = False
    return no.inputs["W"], mu2.inputs[1]


def stars(rng, n=900):
    bm = bmesh.new()
    for _ in range(n):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) + 0.05)).normalized()
        c, s = d * 600, 0.42 * rng.uniform(0.5, 1) ** 2 * (2.1 if rng.random() < 0.06 else 1.2)
        u = d.cross(Vector((0.3, 0.2, 1))).normalized() * s
        v = d.cross(u).normalized() * s
        bm.faces.new([bm.verts.new(c + a) for a in (u, v, -u, -v)])
    o = D.obj("stars", bm, V.emit("star", (0.80, 0.88, 1.0), 2.2)[0], shade=False)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


# ---------------------------------------------------------------- the ice
def snow(rng):
    m = D.mat("snow", (0.60, 0.66, 0.74), 0.75, (0.50, 0.57, 0.66), 2.6, 0.5)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.35

    def h(x, y):
        z = 0.13 * V.nz(x, y, 0.13) + 0.050 * V.nz(x * 0.5 + y * 0.12, y * 1.9, 0.55, 3) + 0.016 * V.nz(x, y * 1.6, 2.1, 5)
        r, a = np.hypot(x - IX, y - IY), np.arctan2(y - IY, x - IX)
        k = np.clip((r - edge(a)) / 1.5, -0.4, 1)
        k = np.where(k > 0, k * k * (3 - 2 * k), k)
        z = np.where(k > 0, (z + 0.10) * k + 0.004 * (1 - k), np.maximum(-0.06, 0.004 + 0.42 * k))
        p = np.exp(-((x - 0.15 - 0.25 * np.sin(y * 0.3)) / 0.55) ** 2) * (y > 1) * (y < 22)      # a trodden way out
        z = z * (1 - 0.75 * p) + 0.02 * p
        b = np.clip((np.maximum(np.abs(x) - 1.75, np.maximum(-y - 3.8, y - 0.1))) / 1.0, 0, 1)     # flat under the cabin, a drift round it
        return z * b + 0.16 * np.exp(-((b - 0.35) / 0.25) ** 2) * (np.abs(x) > 0.9) * (b > 0)
    o = V.grid("snow", 330, 330, lambda u, v: (-24 + 48 * u, -14 + 58 * v, h(-24 + 48 * u, -14 + 58 * v)), m)
    bm = bmesh.new()                                            # nothing but water below the clear ice
    bm.from_mesh(o.data)
    gone = []
    for v in bm.verts:                                          # the last row before the hole is pulled onto its edge, or the edge would be a staircase
        d, a = Vector((v.co.x - IX, v.co.y - IY, 0)), math.atan2(v.co.y - IY, v.co.x - IX)
        lim = float(edge(a)) - 0.25
        if d.length < lim - 0.26:
            gone.append(v)
        elif d.length < lim:
            d = d.normalized() * lim
            v.co.x, v.co.y = IX + d.x, IY + d.y
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    def far(u, v):
        x, y = -420 + 840 * u, -420 + 840 * v
        return x, y, -0.30 + 0.35 * V.nz(x, y, 0.02) - 6.0 * ((np.abs(x) < 22) & (y > -12) & (y < 42))
    V.grid("snowfar", 141, 141, far, m)
    # footprints out to the ice
    prints = D.mat("snowdark", (0.34, 0.41, 0.50), 0.9)
    for k in range(34):
        y = 1.6 + 0.60 * k
        x = 0.15 + 0.25 * math.sin(y * 0.3) + (0.10 if k % 2 else -0.10)
        z = float(h(np.array([x]), np.array([y]))[0])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1, location=(x, y, z + 0.004))
        o = bpy.context.object
        o.name, o.scale, o.rotation_euler = "footprint", (0.052, 0.125, 0.006), (0, 0, rng.uniform(-0.12, 0.12))
        o.data.materials.append(prints)
    # pressure ridges: slabs pushed up on edge
    bl = D.mat("iceblock", (0.42, 0.58, 0.66), 0.35, (0.60, 0.68, 0.74), 1.8, 0.4)
    for k in range(150):
        a = rng.uniform(-1.35, 1.35) if k < 110 else math.pi + rng.uniform(-1, 1)
        r = rng.uniform(46, 62) + 9 * math.sin(a * 4)
        s = rng.uniform(0.5, 1.9)
        V.box("ridge", (math.sin(a) * r, math.cos(a) * r, s * 0.25), (s * rng.uniform(0.8, 1.8), s * rng.uniform(0.25, 0.5), s * rng.uniform(0.7, 1.4)), bl if rng.random() < 0.6 else m, 0.03, (rng.uniform(-0.7, 0.7), rng.uniform(-0.6, 0.6), rng.uniform(0, 3)))
    return h


def _veil(name, col, amount, scale):
    """White fractures and bubbles inside the ice: thin, patchy, half see-through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree
    b, ou = n.nodes["Principled BSDF"], n.nodes["Material Output"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*col, 1), 0.6
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*col, 1), 0.012
    tr, mx, no, mr, tc = n.nodes.new("ShaderNodeBsdfTransparent"), n.nodes.new("ShaderNodeMixShader"), n.nodes.new("ShaderNodeTexNoise"), n.nodes.new("ShaderNodeMapRange"), n.nodes.new("ShaderNodeTexCoord")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = scale, 5
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Max"].default_value = 0.35, 0.75, amount
    n.links.new(tc.outputs["Object"], no.inputs["Vector"]), n.links.new(no.outputs["Fac"], mr.inputs["Value"]), n.links.new(mr.outputs["Result"], mx.inputs["Fac"])
    n.links.new(tr.outputs[0], mx.inputs[1]), n.links.new(b.outputs[0], mx.inputs[2]), n.links.new(mx.outputs[0], ou.inputs["Surface"])
    return m


def clear_ice(rng):
    m = bpy.data.materials.new("clearice")
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    N = n.nodes.new
    gl, tr, mx, fr, no, bp, tc, ou = N("ShaderNodeBsdfGlossy"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeFresnel"), N("ShaderNodeTexNoise"), N("ShaderNodeBump"), N("ShaderNodeTexCoord"), N("ShaderNodeOutputMaterial")
    gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value = (0.85, 0.97, 1.0, 1), 0.035
    tr.inputs["Color"].default_value = (0.62, 0.88, 0.90, 1)
    fr.inputs["IOR"].default_value = 1.31
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.7, 4
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.10, 0.05
    n.links.new(tc.outputs["Object"], no.inputs["Vector"]), n.links.new(no.outputs["Fac"], bp.inputs["Height"]), n.links.new(bp.outputs["Normal"], gl.inputs["Normal"]), n.links.new(bp.outputs["Normal"], fr.inputs["Normal"])
    n.links.new(fr.outputs[0], mx.inputs["Fac"]), n.links.new(tr.outputs[0], mx.inputs[1]), n.links.new(gl.outputs[0], mx.inputs[2]), n.links.new(mx.outputs[0], ou.inputs["Surface"])
    V.grid("clearice", 50, 120, lambda u, v: (IX + np.cos(v * 2 * np.pi) * u * (edge(v * 2 * np.pi) + 1.2), IY + np.sin(v * 2 * np.pi) * u * (edge(v * 2 * np.pi) + 1.2), 0 * u), m)
    dk = D.mat("deep", (0.004, 0.016, 0.020), 0.9)
    dk.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.010, 0.060, 0.062, 1)
    dk.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.10
    V.grid("deepsea", 4, 4, lambda u, v: (IX - 9 + 18 * u, IY - 9 + 18 * v, -3.2 + 0 * u), dk)
    # fractures: long sheets that go down into the ice
    ve = _veil("fracture", (0.50, 0.70, 0.74), 0.26, 9.0)
    for k in range(34):
        a = rng.uniform(0, 6.283)
        p = Vector((IX + rng.uniform(-3.4, 3.4), IY + rng.uniform(-3.4, 3.4), 0))
        L, dp = rng.uniform(1.2, 5.5), rng.uniform(0.04, 0.17)
        lean = Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), -1)) * dp
        bm = bmesh.new()
        prev = None
        for i in range(int(L / 0.07)):
            a += rng.gauss(0, 0.085)
            p = p + Vector((math.cos(a), math.sin(a), 0)) * 0.07
            if (p - Vector((IX, IY, 0))).length > 5.6:
                break
            q = p + lean * (0.75 + 0.35 * noise.noise((i * 0.12, k, 0)))
            row = (bm.verts.new((p.x, p.y, -0.003)), bm.verts.new((p.x + lean.x * 0.4, p.y + lean.y * 0.4, lean.z * 0.45 - 0.003)), bm.verts.new((q.x, q.y, q.z)))
            if prev:
                bm.faces.new((prev[0], row[0], row[1], prev[1])), bm.faces.new((prev[1], row[1], row[2], prev[2]))
            prev = row
        D.obj("fracture", bm, ve)
    hl = D.mat("hairline", (0.40, 0.56, 0.60), 0.6)
    for k in range(16):
        a = rng.uniform(0, 6.283)
        p = Vector((IX + rng.uniform(-3, 3), IY + rng.uniform(-3, 3), 0.0006))
        P = [p.copy()]
        for i in range(rng.randint(12, 44)):
            a += rng.gauss(0, 0.16) + (rng.choice((-0.6, 0.6)) if rng.random() < 0.06 else 0)
            p = p + Vector((math.cos(a), math.sin(a), 0)) * 0.075
            P.append(p.copy())
        D.tube("hairline", P, 0.0006, hl, None)
    bu = _veil("bubble", (0.72, 0.86, 0.88), 0.75, 40)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=8, radius=1, location=(0, -300, 0))
    b0 = bpy.context.object
    b0.name = "bubble0"
    b0.data.materials.append(bu)
    for k in range(46):                                        # columns of frozen bubbles
        x, y = IX + rng.gauss(0, 1.7), IY + rng.gauss(0, 1.7)
        if abs(x - IX) < 0.34 and -0.35 < y - IY < 0.62:       # nothing in front of the face
            continue
        z = -rng.uniform(0.03, 0.10)
        for j in range(rng.randint(2, 7)):
            o = bpy.data.objects.new("bubble", b0.data)
            r = rng.uniform(0.006, 0.034)
            o.location, o.scale = (x + rng.gauss(0, 0.02), y + rng.gauss(0, 0.02), z), (r, r * rng.uniform(0.8, 1.1), 0.004)
            bpy.context.scene.collection.objects.link(o)
            z -= rng.uniform(0.03, 0.10)


# ---------------------------------------------------------------- what is under it
def murk(m):
    """Water swallows the light: the colour fades to black between 0.1 and 1.5 m below the ice."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = nt.nodes.new
    ge, sx, mr, mu = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeMix")
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1.5, -0.08
    nt.links.new(ge.outputs["Position"], sx.inputs[0]), nt.links.new(sx.outputs["Z"], mr.inputs["Value"])
    mu.data_type, mu.inputs["A"].default_value = "RGBA", (0.0005, 0.003, 0.004, 1)
    i = b.inputs["Base Color"]
    if i.links:
        nt.links.new(i.links[0].from_socket, mu.inputs["B"])
    else:
        mu.inputs["B"].default_value = i.default_value
    nt.links.new(mr.outputs["Result"], mu.inputs["Factor"]), nt.links.new(mu.outputs["Result"], i)
    e = b.inputs["Emission Strength"]
    if e.default_value:
        k = N("ShaderNodeMath")
        k.operation, k.inputs[1].default_value = "MULTIPLY", e.default_value
        nt.links.new(mr.outputs["Result"], k.inputs[0]), nt.links.new(k.outputs[0], e)
    return m


def skins():
    sk = D.mat("q_skin", (0.235, 0.345, 0.285), 0.30, (0.135, 0.225, 0.190), 26, 0.35)
    pad = D.mat("q_padm", (0.46, 0.56, 0.48), 0.35)
    co = D.mat("q_coat", (0.035, 0.048, 0.050), 0.45, (0.018, 0.026, 0.030), 12, 0.9)
    hr = D.mat("q_hair", (0.018, 0.030, 0.028), 0.35, (0.030, 0.048, 0.040), 30)
    ey = bpy.data.materials.new("q_eye")
    ey.use_nodes = True
    b = ey.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.42, 0.50, 0.44, 1), 0.10
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.60, 0.95, 0.80, 1), 0.10
    web = D.mat("q_web", (0.170, 0.265, 0.215), 0.25, (0.105, 0.180, 0.150), 34, 0.3)
    nail = D.mat("q_nail", (0.040, 0.050, 0.042), 0.25, (0.075, 0.080, 0.060), 30)
    for q in (sk, co, hr, ey, web, nail, pad):
        murk(q)
    return dict(skin=sk, cloth=co, hair=hr, eye=ey, web=web, nail=nail, pad=pad, dark=co)


def flat_hand(name, m, s, parent=None, curl=0.0, arm=1):
    """A long webbed hand pressed flat against something above it (+Z), fingers toward +Y. curl bends the finger ends down.
    One skin: every bone is a chain of balls melted together, so knuckles and tendons grow out of the palm."""
    e = H.empty(name, parent)
    bpy.ops.object.select_all(action="DESELECT")
    obs = []

    def cap(a, b, r0, r1, n=7, flat=1.0):
        a, b = Vector(a), Vector(b)
        for i in range(n):
            u = i / (n - 1)
            r = r0 + (r1 - r0) * u
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=a + (b - a) * u)
            o = bpy.context.object
            o.scale.z = flat
            obs.append(o)
    F = []
    for q in range(4):
        x = (-0.034 + 0.0225 * q) * s
        L = (0.104, 0.130, 0.126, 0.098)[q]
        a = (-0.27 + 0.18 * q) * s
        d = Vector((math.sin(a), math.cos(a), 0))
        z = [-0.0135, -0.0080, -0.0062 - 0.16 * curl * L, -0.0060 - 0.88 * curl * L]
        b = Vector((x, 0.046, 0))
        J = [b + d * L * u * (1 - 0.12 * abs(curl) * (u > 0.9)) + Vector((0, 0, k)) for u, k in zip((0, 0.46, 0.80, 1.08), z)]
        cap((x * 0.45, -0.040, -0.017), J[0], 0.0125, 0.0118, 8, 0.80)      # the tendon through the palm
        cap(J[0], J[1], 0.0104, 0.0088), cap(J[1], J[2], 0.0098, 0.0078), cap(J[2], J[3], 0.0088, 0.0072, 6, 0.82)
        F.append((J, d, L))
    cap((-0.026, -0.030, -0.017), (0.026, -0.030, -0.017), 0.0150, 0.0150, 7, 0.75), cap((-0.032, 0.020, -0.016), (0.032, 0.020, -0.016), 0.0135, 0.0135, 8, 0.75)
    th = [Vector((s * 0.022, -0.030, -0.018)), Vector((s * 0.052, 0.002, -0.012)), Vector((s * 0.074, 0.030, -0.009)), Vector((s * 0.086, 0.058, -0.0065 - 0.02 * curl))]
    cap(th[0], th[1], 0.0165, 0.0125), cap(th[1], th[2], 0.0112, 0.0092), cap(th[2], th[3], 0.0098, 0.0072, 6, 0.85)
    if arm < 0:                                                 # bent the other way: the arm goes down behind an edge
        A_ = [Vector((0, -0.040, -0.016)), Vector((0, -0.076, 0.000)), Vector((s * 0.004, -0.108, 0.070)), Vector((s * 0.01, -0.125, 0.20)), Vector((s * 0.02, -0.140, 0.50))]
    else:                                                       # straight down into the dark
        A_ = [Vector((0, -0.040, -0.018)), Vector((s * 0.002, -0.080, -0.038)), Vector((s * 0.006, -0.120, -0.110)), Vector((s * 0.012, -0.155, -0.26)), Vector((s * 0.02, -0.20, -0.62))]
    for (a, b), (r0, r1), n in zip(zip(A_, A_[1:]), ((0.0200, 0.0175), (0.0175, 0.0180), (0.0180, 0.0215), (0.0215, 0.0270)), (6, 8, 12, 22)):
        cap(a, b, r0, r1, n)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    h = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r = h.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", 0.0020
    q = h.modifiers.new("s", "SMOOTH")
    q.factor, q.iterations = 0.6, 6
    h.data.materials.clear()
    h.data.materials.append(m["skin"])
    bpy.context.view_layer.update()
    me = h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().copy()
    h.modifiers.clear()
    h.data = me
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    h.name, h.parent = "q_flesh", e
    for J, d, L in F:                                           # long dark nails
        f = (J[3] - J[2]).normalized()
        D.tube("q_nail", [J[3] - f * 0.003, J[3] + f * 0.013 + Vector((0, 0, -0.001)), J[3] + f * 0.027 + Vector((0, 0, -0.005))], 0.0046, m["nail"], e, flat=0.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1, location=J[3] - f * 0.004 + Vector((0, 0, 0.0030)))     # the pad goes pale where it presses
        o = bpy.context.object
        o.name, o.scale, o.parent = "q_pad", (0.0082, 0.0105, 0.0036), e
        o.data.materials.append(m["pad"])
    f = (th[3] - th[2]).normalized()
    D.tube("q_nail", [th[3] - f * 0.003, th[3] + f * 0.012, th[3] + f * 0.024 + Vector((0, 0, -0.004))], 0.0046, m["nail"], e)
    P = [(F[k][0], F[k + 1][0], 0.80) for k in range(3)] + [(F[3][0] if s > 0 else F[3][0], th, 0.55)]
    at = lambda J, u: (lambda k, w: J[k].lerp(J[k + 1], w))(min(2, int(u * 3)), u * 3 - min(2, int(u * 3)))    # noqa: E731
    for a_, b_, top in P:                                       # skin between the fingers
        bm = bmesh.new()
        prev = None
        for j in range(13):
            u = j / 12 * top
            a, b = at(a_, u), at(b_, u)
            row = [bm.verts.new(a.lerp(b, i / 8) + Vector((0, -0.030 * (j / 12) ** 2 * math.sin(math.pi * i / 8), -0.0005 - 0.004 * math.sin(math.pi * i / 8)))) for i in range(9)]
            if prev:
                for i in range(8):
                    bm.faces.new((prev[i], prev[i + 1], row[i + 1], row[i]))
            prev = row
        D.obj("q_webb", bm, m["web"], e).modifiers.new("t", "SOLIDIFY").thickness = 0.0016
    rows = []                                                   # a soaked sleeve
    for j in range(24):
        k = j / 23
        c = (Vector((s * 0.010, -0.150, -0.235)).lerp(Vector((s * 0.022, -0.215, -0.70)), k) if arm > 0 else Vector((s * 0.012, -0.128, 0.23)).lerp(Vector((s * 0.02, -0.140, 0.52)), k))
        r = 0.040 + 0.030 * k
        rows.append([tuple(c + Vector((math.cos(a) * r, math.sin(a) * r, 0)) * (1 + 0.10 * math.sin(5 * a + k * 6))) for a in [2 * math.pi * i / 40 for i in range(40)]])
    D.loft("q_sleeve", rows, m["cloth"], e, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.004
    return e


class Below:
    """The one under the ice: on its back, face up, hair and coat drifting. pose(x, y, z, heading, t, press)"""

    def __init__(self, sc):
        m = self.m = skins()
        self.root = H.empty("qalu")
        h = H.empty("q_head", self.root, (0, 0.02, -0.02))
        h.rotation_euler = (math.radians(-86), 0, 0)
        self.head = h
        fm = dict(skin=m["skin"], eye=m["eye"])
        for o in H.face(h, fm):
            o.name = "q_eyeball"
        for o in h.children:
            o.name = "q_" + o.name[2:] if o.name.startswith("g_") else o.name
        # hair drifting outward round the head
        rng = random.Random(8)
        bm = bmesh.new()
        for _ in range(1500):
            a = rng.uniform(0, 6.283)
            v = Vector((math.cos(a), 0.35 + 0.65 * math.sin(a), rng.uniform(-0.9, 0.15)))
            v = v.normalized()
            p = Vector((v.x * 0.074, 0.02 + v.y * 0.116, -0.05 + v.z * 0.075))
            d = Vector((v.x, v.y + 0.25, 0.10 + 0.2 * rng.random())).normalized()
            L, st = rng.uniform(0.35, 0.85), 16
            prev = None
            for j in range(st):
                u = j / (st - 1)
                n_ = Vector((noise.noise((p.x * 5, p.y * 5, 1.0)), noise.noise((p.x * 5, p.y * 5, 7.0)), 0.5 * noise.noise((p.x * 5, p.y * 5, 13.0))))
                d = (d + n_ * 0.55 + Vector((0, 0, -0.05))).normalized()
                p = p + d * L / st
                p.z = min(p.z, 0.05)
                w = d.cross(Vector((0, 0, 1))).normalized() * 0.0019 * (1 - 0.7 * u)
                row = (bm.verts.new(p - w), bm.verts.new(p + w))
                if prev:
                    bm.faces.new((prev[0], prev[1], row[1], row[0]))
                prev = row
        o = D.obj("q_hairo", bm, m["hair"], self.root)
        o.modifiers.new("w", "WAVE")
        w = o.modifiers["w"]
        w.height, w.width, w.narrowness, w.speed, w.time_offset = 0.020, 0.45, 3.0, 0.0, 0
        self.wave = w
        H.robe("q_coatb", m["cloth"], self.root, [(0, -1.25, -0.30), (0, -0.85, -0.20), (0, -0.50, -0.16), (0, -0.24, -0.13), (0, -0.09, -0.07)], [(0.30, 0.15), (0.24, 0.15), (0.20, 0.13), (0.215, 0.11), (0.055, 0.05)], 6, folds=0.09, rag=0.25)
        D.tube("q_neck", [Vector((0, -0.16, -0.09)), Vector((0, -0.09, -0.065)), Vector((0, -0.03, -0.05))], 0.036, m["skin"], self.root)
        self.hands = [flat_hand("q_hand", m, s) for s in (-1, 1)]
        self.grips = [flat_hand("q_grip", m, s, curl=-0.22, arm=-1) for s in (-1, 1)]

    def parts(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for r in [self.root, *self.hands, *self.grips] for o in fam(r) if o.type != "EMPTY"]

    def grip(self, i, p=None, pitch=0.0, turn=0.0):
        """Fingers over an edge toward -Y, palm down. pitch 1.57: they still point straight up."""
        M = Matrix.Translation(p) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(-pitch, 4, "X") @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.pi, 4, "Y") if p else Matrix.Translation((0, -400, 0))
        self.grips[i].matrix_world = M

    def pose(self, x=0, y=-400, z=-1, heading=0.0, hands=None, t=0.0, tilt=0.0):
        """hands: two (x, y, z, turn) or None (hidden)."""
        self.root.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
        for i, e in enumerate(self.hands):
            q = hands[i] if hands else None
            e.matrix_world = Matrix.Translation(q[:3]) @ Matrix.Rotation(math.radians(q[3]), 4, "Z") if q else Matrix.Translation((0, -400, 0))


# ---------------------------------------------------------------- clothes for the cold
def fur(name, m, parent, pts, rng, n=1500, L=(0.045, 0.085), out=None, w=0.0016):
    """Fur along a closed line of (point, outward direction)."""
    bm = bmesh.new()
    for _ in range(n):
        i = rng.randrange(len(pts))
        a, b = pts[i], pts[(i + 1) % len(pts)]
        u = rng.random()
        p, d = a[0].lerp(b[0], u), a[1].lerp(b[1], u)
        d = (d + Vector((rng.gauss(0, 0.35), rng.gauss(0, 0.35), rng.gauss(0, 0.35)))).normalized()
        ln = rng.uniform(*L)
        s = d.cross(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))).normalized() * w
        q = p + d * ln * 0.55 + Vector((0, 0, -0.10 * ln))
        e = p + d * ln + Vector((0, 0, -0.35 * ln))
        v = [bm.verts.new(x) for x in (p - s, p + s, q + s * 0.7, q - s * 0.7, e)]
        bm.faces.new(v[:4]), bm.faces.new((v[3], v[2], v[4]))
    return D.obj(name, bm, m, parent)


def furmat(name, a, b):
    return W._translucent(D.mat(name, a, 0.8, b, 60))


def mitten(name, m, fm, parent, rng, s=1, size=1.0, cuff=True):
    """A thick sewn mitten: origin at the wrist, fingers toward -Z, thumb to +X * s, back of the hand -Y."""
    e = H.empty(name, parent)
    rows = []
    for j in range(24):
        k = j / 23
        w = 0.040 + 0.013 * math.sin(math.pi * min(1, 0.1 + k * 0.75))
        end = math.sqrt(max(0.0, 1 - max(0, (k - 0.62) / 0.38) ** 2.2))
        rows.append([(math.cos(a) * w * max(0.04, end) * size, math.sin(a) * w * 0.66 * max(0.04, end) * size, (0.01 - 0.165 * k) * size) for a in [2 * math.pi * i / 36 for i in range(36)]])
    D.loft("m_mitt", rows, m, e)
    D.tube("m_mthumb", [Vector((s * 0.032, 0.0, -0.045)) * size, Vector((s * 0.058, -0.006, -0.068)) * size, Vector((s * 0.064, -0.010, -0.102)) * size], 0.0185 * size, m, e)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.0186 * size, location=Vector((s * 0.064, -0.010, -0.102)) * size)
    o = bpy.context.object
    o.name, o.parent = "m_mtip", e
    o.data.materials.append(m)
    if cuff:
        pts = [(Vector((math.cos(a) * 0.044, math.sin(a) * 0.034, 0.012)) * size, Vector((math.cos(a), math.sin(a), -0.5))) for a in [2 * math.pi * i / 24 for i in range(24)]]
        fur("m_cuff", fm, e, pts, rng, 700, (0.022 * size, 0.040 * size))
    return e


def child(rng):
    """What you see of yourself: two small boots, and a mitten on a fur-cuffed sleeve."""
    bt = D.mat("m_boot", (0.27, 0.19, 0.12), 0.9, (0.18, 0.125, 0.080), 18, 0.6)
    tr = D.mat("m_mit", (0.36, 0.085, 0.055), 0.95, (0.25, 0.060, 0.042), 42, 0.7)
    pk = D.mat("m_parka", (0.115, 0.150, 0.190), 0.95, (0.075, 0.100, 0.130), 26, 0.6)
    fm = furmat("m_fur", (0.56, 0.50, 0.40), (0.33, 0.25, 0.17))
    boots = []
    for s in (-1, 1):
        e = H.empty("m_bootr")
        D.tube("m_boots", [Vector((s * -0.02, -0.46, 0.98)), Vector((s * -0.01, -0.26, 0.72)), Vector((0, -0.09, 0.42)), Vector((0, -0.010, 0.20)), Vector((0, 0.004, 0.075))], 0.049, pk, e)
        rows = []
        for j in range(26):                                     # the foot, toe toward +Y
            k = j / 25
            w = 0.046 + 0.014 * math.sin(math.pi * min(1, 0.12 + k * 0.8))
            q = math.sqrt(max(0.0, 1 - max(0, (k - 0.72) / 0.28) ** 2.4)) * math.sqrt(max(0.0, 1 - max(0, (0.10 - k) / 0.10) ** 2.4))
            top = 0.098 - 0.036 * k
            rows.append([(math.cos(a) * w * max(0.05, q), -0.060 + 0.268 * k, 0.004 + (top / 2) * (1 + math.sin(a) * max(0.05, q))) for a in [2 * math.pi * i / 36 for i in range(36)]])
        D.loft("m_foot", rows, bt, e)
        ring = [(Vector((math.cos(a) * 0.054, math.sin(a) * 0.054, 0.150)), Vector((math.cos(a), math.sin(a), 0.5))) for a in [2 * math.pi * i / 24 for i in range(24)]]
        fur("m_bfur", fm, e, ring, rng, 700, (0.018, 0.034))
        boots.append(e)
    h = mitten("m_hand", tr, fm, None, rng, s=-1, size=0.80)
    D.tube("m_arm", [Vector((0, 0, 0.004)), Vector((0, 0.004, 0.10)), Vector((0.01, 0.01, 0.30)), Vector((0.03, 0.02, 0.62))], 0.043, pk, h)
    return boots, h


class Father:
    """In a caribou parka with a pale fur ruff. body 'stand' (his back to you at the door) or 'kneel' (facing you, arms round you)."""
    SH, EL = (0.215, -0.005, 1.345), (0.8, 0.45, -0.35)         # the shoulder; which way the elbow bends

    def __init__(self, sc):
        rng = random.Random(21)
        pk = D.mat("f_parka", (0.185, 0.120, 0.075), 0.98, (0.120, 0.078, 0.050), 30, 0.30)
        pf = furmat("f_short", (0.205, 0.135, 0.085), (0.125, 0.082, 0.052))
        tr = D.mat("f_trim", (0.40, 0.36, 0.29), 0.95, (0.30, 0.26, 0.20), 40, 0.5)
        dk = D.mat("f_pants", (0.050, 0.052, 0.060), 0.95, (0.032, 0.034, 0.040), 20, 0.6)
        fm = furmat("f_ruff", (0.52, 0.45, 0.35), (0.28, 0.20, 0.13))
        skin = D.mat("f_skin", (0.335, 0.205, 0.135), 0.55, (0.26, 0.150, 0.098), 40, 0.25)
        bt = D.mat("f_boot", (0.23, 0.17, 0.11), 0.9, (0.15, 0.11, 0.075), 18, 0.6)
        self.fur, self.pk, self.skin = fm, pk, skin
        self.body, self.heads = {}, {}
        for nm, pts, rad, neck in (("stand", [(0, 0.0, 0.48), (0, 0.0, 0.80), (0, 0.01, 1.10), (0, 0.0, 1.36), (0, -0.02, 1.50)], [(0.265, 0.205), (0.245, 0.185), (0.235, 0.165), (0.235, 0.145), (0.085, 0.080)], (0, -0.02, 1.50)),
                                   ("kneel", [(0, 0.05, 0.02), (0, 0.04, 0.30), (0, 0.03, 0.58), (0, -0.02, 0.86), (0, -0.09, 1.00)], [(0.300, 0.270), (0.270, 0.220), (0.245, 0.175), (0.240, 0.150), (0.085, 0.080)], (0, -0.09, 1.00))):
            r = self.body[nm] = H.empty("father_" + nm)
            H.robe("f_coat", pk, r, pts, rad, 11, folds=0.022, rag=0.0)
            z0 = pts[0][2]
            if nm == "stand":
                ring = [(Vector((math.cos(a) * 0.268, math.sin(a) * 0.208, z0 + 0.01)), Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, -0.8))) for a in [2 * math.pi * i / 48 for i in range(48)]]
                fur("f_hem", fm, r, ring, rng, 2200, (0.030, 0.060))
                D.loft("f_band", [[(math.cos(a) * (0.264 - 0.002 * k), math.sin(a) * (0.204 - 0.002 * k), z0 + 0.06 + 0.018 * k) for a in [2 * math.pi * i / 80 for i in range(80)]] for k in range(4)], tr, r, cap=False)
                for s in (-1, 1):
                    D.tube("f_leg", [Vector((s * 0.105, 0.01, 0.62)), Vector((s * 0.108, 0.0, 0.40)), Vector((s * 0.110, 0.01, 0.10))], 0.078, dk, r)
                    D.tube("f_boots", [Vector((s * 0.110, 0.02, 0.36)), Vector((s * 0.110, 0.02, 0.14)), Vector((s * 0.112, 0.02, 0.055))], 0.066, bt, r)
                    D.tube("f_boots", [Vector((s * 0.112, 0.05, 0.050)), Vector((s * 0.114, -0.06, 0.052)), Vector((s * 0.116, -0.16, 0.045))], 0.050, bt, r)
            h = self.heads[nm] = H.empty("f_head", r, neck)
            hc = Vector((0, -0.030, 0.135))
            D.tube("f_neck", [Vector((0, 0.01, -0.06)), Vector((0, 0.0, 0.02)), Vector((0, -0.015, 0.08))], 0.050, skin, h)
            key, fac = W._face(h, hc, skin)
            for o in h.children:
                if o.name.startswith("n_"):
                    o.name = "f_" + o.name[2:]
            key.value = fac.default_value = 0.22
            hrm = D.mat("f_hair", (0.012, 0.011, 0.011), 0.5)
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=60, v_segments=40, radius=1.03)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.5 or (v.co.y < -0.30 and v.co.z < 0.62)], context="VERTS")
            for v in bm.verts:
                v.co = hc + Vector((v.co.x * 0.082, v.co.y * 0.099, v.co.z * 0.124))
            D.obj("f_hairc", bm, hrm, h)
            rows = []                                          # the hood, open at the front
            for j in range(30):
                u = j / 29
                q = max(0.004, math.sqrt(max(0.0, 1 - u ** 2.8)))
                rows.append([(math.cos(a) * 0.122 * q * (1 + 0.02 * math.sin(5 * a + u * 4)), hc.y - 0.066 + 0.225 * u, hc.z - 0.004 - 0.028 * u + math.sin(a) * 0.158 * q * (1.0 if math.sin(a) > 0 else 1.05)) for a in [2 * math.pi * i / 72 for i in range(72)]])
            D.loft("f_hood", rows, pk, h, cap=False).modifiers.new("t", "SOLIDIFY").thickness = 0.010
            for j in range(1, 29):                              # short caribou fur over the hood
                rg = [(Vector(rows[j][k]), (Vector((rows[j][k][0], 0.10 * (j / 29) ** 2, rows[j][k][2] - hc.z))).normalized() * 0.55 + Vector((0, 0.75 * (1 - (j / 29) ** 4), -0.25))) for k in range(0, 72, 3)]
                fur("f_nap", pf, h, rg, rng, 420 if j < 24 else 260, (0.016, 0.030), w=0.0013)
            ring = [(Vector((math.cos(a) * 0.122, hc.y - 0.068, hc.z - 0.004 + math.sin(a) * 0.160)), Vector((math.cos(a) * 0.9, -0.55, math.sin(a) * 0.9))) for a in [2 * math.pi * i / 48 for i in range(48)]]
            fur("f_ruffo", fm, h, ring, rng, 4200, (0.045, 0.095))
        self.arms, self.mitts = [], []
        for s in (-1, 1):
            u, f = H.empty("f_upper"), H.empty("f_fore")
            for par, r0, r1 in ((u, 0.074, 0.062), (f, 0.064, 0.054)):
                rs = []
                for j in range(20):
                    k = j / 19
                    r = (r0 + (r1 - r0) * k) * (1 + 0.03 * math.sin(k * 17)) * (min(1, 0.45 + j / 4) if par is u else 1)
                    rs.append([(math.cos(a) * r, math.sin(a) * r, 0.02 - (H.A + 0.03) * k) for a in [2 * math.pi * i / 36 for i in range(36)]])
                D.loft("f_sleeve", rs, pk, par)
            self.arms.append((u, f)), self.mitts.append(mitten("f_mitt", tr, fm, None, rng, s=-s, size=1.22))

    def parts(self):
        fam = lambda o: [o] + [x for c in o.children for x in fam(c)]    # noqa: E731
        return [o for r in [*self.body.values(), *[x for a in self.arms for x in a], *self.mitts] for o in fam(r) if o.type != "EMPTY"]

    def pose(self, body=None, at=(0, 0, 0), heading=0.0, nod=0.0, turn=0.0, hands=None, palm=None, lean=0.0):
        far = Matrix.Translation((0, -450, 0))
        M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(lean, 4, "X")
        for k, r in self.body.items():
            r.matrix_world = M if k == body else far
        R = M.to_3x3()
        for i, (u, f) in enumerate(self.arms):
            if body is None:
                for e in (u, f, self.mitts[i]):
                    e.matrix_world = far
                continue
            s = (-1, 1)[i]
            self.heads[body].rotation_euler = (nod, 0, turn)
            sh = M @ (Vector((s * self.SH[0], self.SH[1], self.SH[2])) if body == "stand" else Vector((s * 0.215, -0.030, 0.845)))
            w = Vector(hands[i]) if hands and hands[i] is not None else sh + R @ Vector((s * 0.06, -0.10, -0.555))
            v = w - sh
            L = min(v.length, 2 * H.A - 0.004)
            v = v.normalized()
            w = sh + v * L
            hint = R @ Vector((s * self.EL[0], self.EL[1], self.EL[2]))
            hp = hint - v * hint.dot(v)
            el = sh + v * L / 2 + hp.normalized() * math.sqrt(max(1e-6, H.A ** 2 - L * L / 4))
            u.matrix_world, f.matrix_world = H.Arm._frame(sh, el - sh, hp), H.Arm._frame(el, w - el, hp)
            self.mitts[i].matrix_world = H.Arm._frame(w, w - el, palm or R @ Vector((-s, 0, 0)))


# ---------------------------------------------------------------- the cabin
def cabin(rng, sc):
    """From outside: 3.2 x 3.6 m of patched boards on the ice, front wall at y = 0, one lit window, smoke."""
    wd = D.mat("c_board", (0.150, 0.120, 0.095), 0.9, (0.095, 0.078, 0.064), 4, 0.7)
    rd = D.mat("c_red", (0.255, 0.060, 0.042), 0.85, (0.160, 0.048, 0.036), 5, 0.6)
    sn = D.mat("c_snow", (0.62, 0.68, 0.76), 0.8, (0.54, 0.60, 0.68), 3, 0.4)
    ir = D.mat("c_iron", (0.045, 0.043, 0.042), 0.6, (0.09, 0.05, 0.035), 12, 0.5)
    w, dp, h = 3.2, 3.6, 2.15
    n = 13
    for k in range(n):
        zz = h * (k + 0.5) / n
        cuts = ([(-0.42, 0.42)] if zz < 1.86 else []) + ([(0.72, 1.24)] if 0.98 < zz < 1.56 else [])
        p = -w / 2
        for a, b in sorted(cuts) + [(w / 2, w / 2)]:
            if a - p > 0.02:
                V.box("c_wall", ((p + a) / 2, 0, zz), (a - p, 0.05, h / n - 0.006), wd, 0.005, (0.06, 0, 0))
            p = b
        for s in (-1, 1):
            V.box("c_wall", (s * w / 2, -dp / 2, zz), (0.05, dp, h / n - 0.006), wd, 0.005)
    V.box("c_wall", (0, -dp, h / 2), (w, 0.06, h), wd)
    V.box("c_back", (0, -0.06, h / 2), (w - 0.1, 0.02, h), D.mat("c_dark", (0.02, 0.016, 0.012), 1.0))
    for k in range(5):
        V.box("c_door", (-0.32 + 0.16 * k, 0.005, 0.93), (0.155, 0.05, 1.84), rd, 0.006)
    for zz in (0.35, 1.45):
        V.box("c_doorb", (0, 0.045, zz), (0.76, 0.03, 0.11), rd, 0.006)
    glow = V.emit("c_glow", (1.0, 0.50, 0.17), 4.2)[0]
    V.box("c_pane", (0.98, -0.02, 1.27), (0.50, 0.01, 0.56), glow)
    for q, e in (((0, 0), (0.030, 0.04, 0.56)), ((0, 0), (0.50, 0.04, 0.030)), ((-0.27, 0), (0.06, 0.07, 0.66)), ((0.27, 0), (0.06, 0.07, 0.66)), ((0, 0.30), (0.60, 0.07, 0.06)), ((0, -0.30), (0.64, 0.11, 0.06))):
        V.box("c_win", (0.98 + q[0], 0.02, 1.27 + q[1]), e, rd, 0.005)
    # roof, a thick lid of snow, the stovepipe
    for s in (-1, 1):
        V.box("c_roof", (s * 0.93, -dp / 2, h + 0.27), (2.02, dp + 0.5, 0.07), wd, 0.01, (0, s * 0.36, 0))

        def f(u, v, s=s):
            x, y = s * 1.98 * u, 0.30 - (dp + 0.6) * v
            e = np.clip(np.minimum(np.minimum(v, 1 - v) * 22, (1 - u) * 14), 0, 1) ** 0.5
            return x, y, h + 0.655 - 0.376 * np.abs(x) + (0.16 + 0.05 * V.nz(x, y, 1.6, 2 + s)) * e - 0.02
        V.grid("c_roofsnow", 60, 90, f, sn)
    D.tube("c_pipe", [Vector((-0.85, -0.95, h + 0.2)), Vector((-0.85, -0.95, h + 0.7)), Vector((-0.85, -0.95, h + 1.15))], 0.060, ir, None)
    V.box("c_cap", (-0.85, -0.95, h + 1.24), (0.20, 0.20, 0.03), ir, 0.005)
    V.box("c_gable", (0, -0.02, h + 0.20), (2.4, 0.05, 0.42), wd)
    V.box("c_step", (0, 0.45, 0.06), (1.0, 0.45, 0.12), wd, 0.01)
    # the sled
    x0, y0 = -2.7, 2.7
    for s in (-1, 1):
        D.tube("sled", [Vector((x0 + s * 0.30, y0 - 1.2, 0.17)), Vector((x0 + s * 0.30, y0 - 0.4, 0.15)), Vector((x0 + s * 0.30, y0 + 0.8, 0.15)), Vector((x0 + s * 0.30, y0 + 1.35, 0.32))], 0.045, wd, None)
    for k in range(11):
        V.box("sled", (x0, y0 - 1.05 + 0.20 * k, 0.225), (0.86, 0.10, 0.03), wd, 0.006)
    skin = D.mat("s_hide", (0.30, 0.225, 0.150), 0.95, (0.42, 0.36, 0.28), 5, 0.8)
    V.grid("s_hide", 60, 60, lambda u, v: (x0 - 0.52 + 1.04 * u, y0 - 0.9 + 1.4 * v, 0.27 + 0.05 * V.nz(4 * u, 4 * v, 1.3) - 0.22 * np.clip((np.abs(u - 0.5) - 0.40) / 0.1, 0, 1) ** 1.5), skin)
    D.tube("sled_rope", [Vector((x0, y0 + 1.3, 0.30)), Vector((x0 + 0.5, y0 + 2.0, 0.08)), Vector((x0 + 1.3, y0 + 2.2, 0.07)), Vector((x0 + 1.7, y0 + 2.9, 0.08))], 0.012, D.mat("s_rope", (0.35, 0.29, 0.20), 1.0, (0.24, 0.19, 0.13), 40, 0.8), None)
    li = bpy.data.lights.new("winlight", "AREA")
    li.size, li.color, li.energy = 0.5, (1.0, 0.52, 0.20), 0
    o = bpy.data.objects.new("winlight", li)
    o.location, o.rotation_euler = (0.98, 0.10, 1.27), Vector((0.0, 1, -0.45)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    sc.collection.objects.link(o)
    return li


HX, HYY, HS = 0.30, 0.30, 0.31                                # the hole in the floor: centre and half size


def inside(X, rng, sc):
    """2.9 x 3.5 m: door in the far wall (+Y) at the right, stove on the left, two beds near you, the hole in the middle."""
    wl = D.mat("k_wall", (0.255, 0.180, 0.115), 0.85, (0.170, 0.118, 0.076), 3, 0.5)
    fl = D.mat("k_floor", (0.175, 0.120, 0.078), 0.6, (0.110, 0.076, 0.050), 5, 0.6)
    ir = D.mat("k_iron", (0.035, 0.034, 0.034), 0.5, (0.075, 0.045, 0.034), 12, 0.5)
    ir.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.6
    rd = D.mat("k_red", (0.200, 0.066, 0.052), 0.85, (0.125, 0.046, 0.038), 6, 0.7)
    ice = D.mat("k_ice", (0.38, 0.62, 0.68), 0.18, (0.55, 0.76, 0.80), 4, 0.6)
    ice.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.10, 0.50, 0.52, 1)
    ice.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.05
    x0, x1, y0, y1, Hh = -1.45, 1.45, -1.75, 1.75, 2.08
    dx, dw, dh = 0.72, 0.38, 1.84
    # floor boards run along X and are cut round the hole
    n = 24
    for k in range(n):
        yy = y0 + (y1 - y0) * (k + 0.5) / n
        d = (y1 - y0) / n
        segs = [(x0, x1)] if abs(yy - HYY) > HS + 0.02 else [(x0, HX - HS), (HX + HS, x1)]
        for a, b in segs:
            V.box("k_floorb", (X + (a + b) / 2, yy, -0.025 + rng.uniform(-0.001, 0.001)), (b - a, d - 0.004, 0.05), fl, 0.003)
    for sx, sy in ((-1, 0), (1, 0), (0, -1), (0, 1)):          # the rim, then the ice going down to the water
        V.box("k_rim", (X + HX + sx * (HS + 0.012), HYY + sy * (HS + 0.012), 0.012), (0.07 if sx else 2 * HS + 0.094, 0.07 if sy else 2 * HS - 0.047, 0.036), wl, 0.005)
        V.box("k_shaft", (X + HX + sx * (HS + 0.06), HYY + sy * (HS + 0.06), -0.42), (0.10 if sx else 2 * HS + 0.2, 0.10 if sy else 2 * HS + 0.2, 0.74), ice, 0.02)
    V.box("k_under", (X, 0, -0.85), (3.4, 4.0, 0.03), D.mat("k_black", (0.002, 0.004, 0.005), 1.0))
    wm = bpy.data.materials.new("k_water")
    wm.use_nodes = True
    b = wm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.003, 0.012, 0.015, 1), 0.045
    b.inputs["Transmission Weight"].default_value, b.inputs["IOR"].default_value = 0.0, 1.33
    wa = V.grid("k_waters", 70, 70, lambda u, v: (X + HX - HS - 0.02 + (2 * HS + 0.04) * u, HYY - HS - 0.02 + (2 * HS + 0.04) * v, -0.150 + 0 * u), wm)
    wa.shape_key_add(name="Basis")
    for q in range(2):
        k = wa.shape_key_add(name=f"r{q}")
        for v in k.data:
            r = math.hypot(v.co.x - X - HX, v.co.y - HYY)
            v.co.z += (0.010 if q == 0 else 0.0) * math.sin(r * 62) * math.exp(-r * 3) + (0.010 * math.cos(r * 62) * math.exp(-r * 3) if q else 0)
        k.slider_min = -1.0
    n = 14
    for k in range(n):
        zz = Hh * (k + 0.5) / n
        for a, b_ in ([(x0, dx - dw), (dx + dw, x1)] if zz < dh else [(x0, x1)]):
            V.box("k_far", (X + (a + b_) / 2, y1 + 0.03, zz), (b_ - a, 0.06, Hh / n - 0.004), wl, 0.004)
        V.box("k_near", (X, y0 - 0.03, zz), (x1 - x0, 0.06, Hh / n - 0.004), wl, 0.004)
        for s, x in ((-1, x0), (1, x1)):
            V.box("k_side", (X + x + s * 0.03, 0, zz), (0.06, y1 - y0, Hh / n - 0.004), wl, 0.004)
    sh = D.mat("k_shell", (0.03, 0.026, 0.022), 1.0)
    for c, s in (((X + x0 - 0.10, 0, 1.0), (0.05, 3.9, 2.6)), ((X + x1 + 0.10, 0, 1.0), (0.05, 3.9, 2.6)), ((X, y0 - 0.10, 1.0), (3.2, 0.05, 2.6)), ((X, y1 + 0.10, 1.0), (3.2, 0.05, 2.6)), ((X, 0, Hh + 0.09), (3.2, 3.9, 0.05))):
        V.box("k_shell", c, s, sh, 0.0)
    for k in range(12):
        V.box("k_ceil", (X, y0 + 0.146 + 0.292 * k, Hh + 0.02), (x1 - x0, 0.286, 0.04), wl, 0.004)
    for k in range(4):
        V.box("k_beam", (X, y0 + 0.45 + 0.88 * k, Hh - 0.05), (x1 - x0, 0.085, 0.10), fl, 0.006)
    # the door and its bolt
    for k in range(5):
        V.box("k_door", (X + dx - dw + 0.076 + 0.152 * k, y1 + 0.02, dh / 2), (0.148, 0.045, dh - 0.01), rd, 0.005)
    for zz in (0.40, 1.45):
        V.box("k_doorb", (X + dx, y1 - 0.015, zz), (2 * dw - 0.06, 0.028, 0.11), rd, 0.005)
    for s in (-1, 1):
        V.box("k_dframe", (X + dx + s * (dw + 0.04), y1 - 0.01, dh / 2 + 0.02), (0.08, 0.05, dh + 0.04), fl, 0.005)
    V.box("k_dframe", (X + dx, y1 - 0.01, dh + 0.05), (2 * dw + 0.16, 0.05, 0.09), fl, 0.005)
    for x in (-0.16, 0.0):
        V.box("k_boltk", (X + dx - dw + 0.20 + x, y1 - 0.024, 1.02), (0.035, 0.04, 0.07), ir, 0.004)
    V.box("k_boltk", (X + dx - dw - 0.065, y1 - 0.045, 1.02), (0.040, 0.03, 0.07), ir, 0.004)
    bolt = V.box("k_bolt", (X + dx - dw + 0.16, y1 - 0.052, 1.02), (0.30, 0.018, 0.022), ir, 0.004)
    # the stove, its pipe, the glow through the grate
    sx, sy = X - 0.98, 0.95
    V.box("k_stove", (sx, sy, 0.42), (0.46, 0.40, 0.48), ir, 0.02)
    V.box("k_stovet", (sx, sy, 0.675), (0.52, 0.46, 0.03), ir, 0.008)
    for a in (-1, 1):
        for b2 in (-1, 1):
            V.box("k_stovel", (sx + a * 0.18, sy + b2 * 0.15, 0.09), (0.04, 0.04, 0.18), ir, 0.005)
    ember = V.emit("k_ember", (1.0, 0.34, 0.07), 9)[0]
    V.box("k_mouth", (sx + 0.02, sy - 0.203, 0.42), (0.24, 0.006, 0.18), ember)
    for k in range(6):
        V.box("k_grate", (sx - 0.09 + 0.044 * k, sy - 0.210, 0.42), (0.016, 0.010, 0.20), ir, 0.002)
    V.box("k_grate", (sx + 0.02, sy - 0.212, 0.42), (0.30, 0.012, 0.024), ir, 0.002)
    D.tube("k_pipe", [Vector((sx - 0.08, sy + 0.08, 0.68)), Vector((sx - 0.08, sy + 0.08, 1.4)), Vector((sx - 0.08, sy + 0.08, Hh + 0.05))], 0.055, ir, None)
    ket = D.mat("k_kettle", (0.10, 0.13, 0.17), 0.25, (0.06, 0.08, 0.11), 6)
    ring = lambda cx, cy, p, n=40: [[(cx + math.cos(t) * r, cy + math.sin(t) * r, zz) for t in [2 * math.pi * i / n for i in range(n)]] for zz, r in p]    # noqa: E731
    D.loft("k_kettleb", ring(sx + 0.10, sy - 0.03, [(0.692, 0.085), (0.72, 0.098), (0.78, 0.090), (0.83, 0.055), (0.835, 0.045), (0.85, 0.040), (0.862, 0.012), (0.88, 0.014), (0.885, 0.002)]), ket, None)
    D.tube("k_kettles", [Vector((sx + 0.18, sy - 0.05, 0.74)), Vector((sx + 0.225, sy - 0.06, 0.79)), Vector((sx + 0.245, sy - 0.065, 0.83))], 0.013, ket, None)
    D.tube("k_kettleh", [Vector((sx + 0.02, sy - 0.03, 0.83)), Vector((sx + 0.10, sy - 0.03, 0.93)), Vector((sx + 0.18, sy - 0.03, 0.83))], 0.006, ir, None)
    # two beds against the walls
    bl = [D.mat("k_blanket", (0.105, 0.175, 0.205), 0.98, (0.070, 0.125, 0.150), 40, 0.8), D.mat("k_stripe", (0.42, 0.36, 0.26), 0.98, (0.32, 0.27, 0.19), 40, 0.8), D.mat("k_blanket2", (0.285, 0.070, 0.050), 0.98, (0.20, 0.050, 0.038), 40, 0.8)]
    for i, (a, b2) in enumerate(((x0 + 0.02, x0 + 0.68), (x1 - 0.62, x1 - 0.02))):
        ya, yb = y0 + 0.03, 0.02 if i == 0 else -0.18
        V.box("k_bedf", (X + (a + b2) / 2, (ya + yb) / 2, 0.30), (b2 - a, yb - ya, 0.09), fl, 0.01)
        for yy in (ya + 0.04, yb - 0.04):
            for xx in (a + 0.04, b2 - 0.04):
                V.box("k_bedl", (X + xx, yy, 0.13), (0.06, 0.06, 0.26), fl, 0.005)

        def f(u, v, a=a, b2=b2, ya=ya, yb=yb, i=i):
            x = a - 0.01 + (b2 - a + 0.02) * u
            y = ya + (yb - ya + 0.01) * v
            e = np.clip(np.minimum(u, 1 - u) * 16, 0, 1) ** 0.5 * np.clip(np.minimum(v, 1 - v) * 40, 0, 1) ** 0.5
            return X + x, y, 0.345 + 0.115 * e + 0.018 * V.nz(x, y, 4, i) * e + 0.010 * np.sin(y * 19 + 3 * u) * e
        o = V.grid("k_blank", 60, 130, f, bl[0] if i == 0 else bl[2])
        o.data.materials.append(bl[1])
        for p in o.data.polygons:
            v = (p.center.y - ya) / (yb - ya)
            if 0.80 < v < 0.84 or 0.87 < v < 0.89:
                p.material_index = 1
    # a shelf: mugs, a tin, coiled line; a coat on a nail
    V.box("k_shelf", (X - 0.55, y1 - 0.10, 1.48), (0.95, 0.17, 0.025), fl, 0.005)
    en = D.mat("k_enamel", (0.60, 0.60, 0.56), 0.3, (0.50, 0.50, 0.46), 5)
    for q in (-0.86, -0.70):
        D.loft("k_mug", ring(X + q, y1 - 0.10, [(1.494, 0.036), (1.50, 0.040), (1.575, 0.041), (1.576, 0.038), (1.51, 0.036), (1.508, 0.002)]), en, None)
    D.loft("k_tin", ring(X - 0.48, y1 - 0.10, [(1.494, 0.055), (1.62, 0.055), (1.622, 0.050), (1.622, 0.001)]), rd, None)
    rope = D.mat("k_rope", (0.40, 0.33, 0.22), 1.0, (0.28, 0.22, 0.14), 40, 0.8)
    for q in range(4):
        D.tube("k_coil", [Vector((X - 0.24 + 0.055 * math.cos(t), y1 - 0.10 + 0.055 * math.sin(t), 1.502 + 0.012 * q)) for t in [2 * math.pi * i / 12 for i in range(13)]], 0.007, rope, None)
    # fishing: a stick across the hole and a line going down
    stick = V.box("k_stick", (X + HX, HYY + 0.05, 0.045), (0.92, 0.028, 0.024), fl, 0.006, (0, 0, 0.10))
    line = D.tube("k_line", [Vector((0, 0, 0.0)), Vector((0, 0, -0.10)), Vector((0, 0, -0.21))], 0.0016, D.mat("k_linem", (0.55, 0.53, 0.46), 0.8), None)
    line.location = (X + HX, HYY + 0.05, 0.045)
    # the lid: four boards, two battens, a rope handle. Origin at the middle of its underside
    lid = H.empty("k_lidroot")
    for k in range(5):
        o = V.box("k_lid", (-0.30 + 0.150 * k, 0, 0.014), (0.146, 0.75, 0.028), fl, 0.004)
        o.parent = lid
    for s in (-1, 1):
        o = V.box("k_lidb", (0, s * 0.24, 0.040), (0.70, 0.075, 0.024), wl, 0.004)
        o.parent = lid
    D.tube("k_lidh", [Vector((-0.08, 0, 0.028)), Vector((-0.05, 0, 0.060)), Vector((0.0, 0.004, 0.072)), Vector((0.05, 0, 0.060)), Vector((0.08, 0, 0.028))], 0.010, rope, lid)
    # lamp on a hook, stove light, a little fill
    out = dict(bolt=bolt, water=wa.data.shape_keys.key_blocks, stick=stick, line=line, lid=lid, ember=ember, door=(X + dx, y1), hole=(X + HX, HYY))
    for nm, col, loc, sz in (("k_lampl", (1.0, 0.70, 0.42), (X + 0.10, 0.75, 1.62), 0.05), ("k_firel", (1.0, 0.42, 0.15), (sx + 0.02, sy - 0.32, 0.40), 0.10)):
        li = bpy.data.lights.new(nm, "POINT")
        li.color, li.shadow_soft_size, li.energy = col, sz, 0
        o = bpy.data.objects.new(nm, li)
        o.location = loc
        sc.collection.objects.link(o)
        out[nm] = li
    brs = D.mat("k_brass", (0.32, 0.20, 0.08), 0.4, (0.20, 0.13, 0.05), 9, 0.2)
    brs.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    lx, ly = X + 0.10, 0.75
    lp = H.empty("k_lamproot", None, (lx, ly, 1.98))
    rg = lambda p: ring(0, 0, p, 28)    # noqa: E731
    D.loft("k_lampb", rg([(-0.44, 0.060), (-0.43, 0.066), (-0.39, 0.066), (-0.375, 0.030), (-0.36, 0.032)]), brs, lp)
    D.loft("k_lampt", rg([(-0.215, 0.040), (-0.205, 0.046), (-0.18, 0.030), (-0.16, 0.034), (-0.145, 0.012)]), brs, lp)
    gl = D.loft("k_lampg", rg([(-0.36, 0.030), (-0.32, 0.044), (-0.27, 0.042), (-0.215, 0.030)]), V.emit("k_lampgl", (1.0, 0.56, 0.22), 7)[0], lp, cap=False)
    gl.visible_shadow = False
    for s in (-1, 1):
        D.tube("k_lampw", [Vector((s * 0.058, 0, -0.40)), Vector((s * 0.066, 0, -0.28)), Vector((s * 0.036, 0, -0.18))], 0.004, brs, lp)
    D.tube("k_lampw", [Vector((-0.034, 0, -0.17)), Vector((0, 0, -0.03)), Vector((0.034, 0, -0.17))], 0.0025, brs, lp)
    D.tube("k_hook", [Vector((lx, ly, 2.05)), Vector((lx, ly + 0.012, 1.98)), Vector((lx, ly - 0.004, 1.945))], 0.005, ir, None)
    out["lamp"] = lp
    return out

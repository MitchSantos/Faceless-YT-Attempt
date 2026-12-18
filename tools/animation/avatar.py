"""Roblox-style avatars, built from our own shapes and art (no Roblox assets).

The block-body silhouette is the genre look: R6-style limbs, a rounded cylinder head, drawn decal faces,
modelled hair, printed clothes. All drawn here or by Pillow at build time.

Avatar is a drop-in for blocky.Character (same attributes and actions), so the director, timeline
and every act keep working. Pick it with blocky.set_style("roblox").
"""
from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw

import blocky as B

ROOT = Path(__file__).resolve().parents[2]
TEX = ROOT / "assets/avatar"
S = 0.42                       # one "stud" in metres; limbs are 1x1x2 studs, torso 2x1x2
HEAD_R, HEAD_H = 0.31, 0.58

LOOKS = {
    "pip": dict(skin="#f2c49b", shirt="#ff7a1a", pants="#2f3b59", shoe="#26262b", hair="#4a2c1a", eyes="big",
                print="hoodie", hair_style="spiky", scale=1.0),
    "moss": dict(skin="#b9d99a", shirt="#3f8f4a", pants="#2c5a33", shoe="#1f2b22", hair="#2f5a2a", eyes="sleepy",
                 print="leaf_tee", hair_style="messy", scale=0.95),
    "lumi": dict(skin="#f5cfa8", shirt="#ffd23f", pants="#ff9fb2", shoe="#7a3e55", hair="#7a4a24", eyes="lash",
                 print="overalls", hair_style="long", scale=0.85),
    "bento": dict(skin="#e7b48d", shirt="#7b4fc9", pants="#3a2a5c", shoe="#2a1f33", hair="#6a6a6a", eyes="small",
                  print="apron", hair_style="side_part", scale=1.08),
}


# ---------------------------------------------------------------- textures (drawn with Pillow, cached)
def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _tex(name: str, draw_fn, size=(256, 256)) -> Path:
    TEX.mkdir(parents=True, exist_ok=True)
    p = TEX / f"{name}.png"
    if not p.exists():
        im = Image.new("RGBA", size, (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(im), *size)
        im.save(p)
    return p


def eye_tex(style: str, skin: str) -> Path:
    def d(dr, w, h):
        if style == "small":
            dr.ellipse((w * .28, h * .25, w * .72, h * .75), fill=(20, 20, 24, 255))
        else:
            dr.rounded_rectangle((w * .18, h * .08, w * .82, h * .92), radius=int(w * .3), fill=(20, 20, 24, 255))
        dr.ellipse((w * .5, h * .18, w * .7, h * .36), fill=(255, 255, 255, 255))      # highlight
        if style == "sleepy":   # heavy lid: the deadpan look
            dr.rectangle((0, 0, w, h * .48), fill=(*_rgb(skin), 255))
            dr.line((w * .08, h * .48, w * .92, h * .48), fill=(20, 20, 24, 255), width=int(h * .07))
        if style == "lash":
            dr.line((w * .7, h * .12, w * .95, h * .0), fill=(20, 20, 24, 255), width=int(w * .08))
    return _tex(f"eye_{style}_{skin.lstrip('#')}", d, (128, 160))


def mouth_tex() -> Path:
    def d(dr, w, h):    # open "D" mouth; squashed flat it reads as a closed smile line
        dr.chord((w * .05, -h * .9, w * .95, h * .95), 0, 180, fill=(70, 18, 24, 255))
        dr.chord((w * .3, h * .45, w * .7, h * .95), 180, 360, fill=(230, 110, 120, 255))
    return _tex("mouth", d, (200, 100))


def mouth_alt_tex(kind: str) -> Path:
    """Expression mouths that share the lip-sync of the main one: frown (annoyed) and o (shocked)."""
    def d(dr, w, h):
        if kind == "frown":   # upside-down D: the same mouth, sulking
            dr.chord((w * .05, h * .05, w * .95, h * 1.9), 180, 360, fill=(70, 18, 24, 255))
        else:                 # round "O"
            dr.ellipse((w * .3, h * .02, w * .7, h * .98), fill=(70, 18, 24, 255))
            dr.ellipse((w * .4, h * .55, w * .6, h * .9), fill=(230, 110, 120, 255))
    return _tex(f"mouth_{kind}", d, (200, 100))


def brow_tex() -> Path:
    return _tex("brow", lambda dr, w, h: dr.rounded_rectangle((0, h * .2, w, h * .8), radius=int(h * .3),
                                                             fill=(25, 20, 20, 255)), (160, 40))


def print_tex(kind: str, shirt: str) -> Path:
    c = _rgb(shirt)
    dark = tuple(max(0, int(v * .7)) for v in c)
    light = tuple(min(255, int(v * 1.25 + 30)) for v in c)

    def d(dr, w, h):
        if kind == "hoodie":
            dr.rectangle((w * .47, 0, w * .53, h), fill=(*dark, 255))                       # zipper
            dr.rounded_rectangle((w * .2, h * .6, w * .8, h * .85), radius=20, outline=(*dark, 255), width=8)  # pocket
            dr.polygon([(w * .3, h * .15), (w * .4, h * .15), (w * .34, h * .3), (w * .42, h * .3),
                        (w * .28, h * .5), (w * .33, h * .33), (w * .26, h * .33)], fill=(255, 230, 80, 255))  # bolt badge
        elif kind == "leaf_tee":
            dr.ellipse((w * .3, h * .25, w * .7, h * .65), fill=(*light, 255))
            dr.line((w * .35, h * .6, w * .65, h * .3), fill=(*dark, 255), width=8)
        elif kind == "overalls":
            dr.rectangle((w * .2, h * .35, w * .8, h), fill=(255, 159, 178, 255))
            for x in (.28, .72):
                dr.rectangle((w * (x - .05), 0, w * (x + .05), h * .4), fill=(255, 159, 178, 255))
                dr.ellipse((w * (x - .05), h * .3, w * (x + .05), h * .4), fill=(255, 255, 255, 255))
            dr.polygon([(w * .5, h * .78), (w * .4, h * .6), (w * .45, h * .53), (w * .5, h * .58),
                        (w * .55, h * .53), (w * .6, h * .6)], fill=(255, 80, 130, 255))      # heart
        elif kind == "apron":
            dr.rounded_rectangle((w * .15, h * .3, w * .85, h), radius=18, fill=(236, 230, 214, 255))
            dr.rectangle((w * .35, h * .55, w * .65, h * .72), outline=(190, 180, 160, 255), width=6)
            dr.line((w * .15, h * .3, w * .3, 0), fill=(236, 230, 214, 255), width=10)
            dr.line((w * .85, h * .3, w * .7, 0), fill=(236, 230, 214, 255), width=10)
    return _tex(f"print_{kind}_{shirt.lstrip('#')}", d, (256, 256))


def moustache_tex() -> Path:
    def d(dr, w, h):
        dr.chord((0, 0, w * .55, h * 1.6), 180, 360, fill=(58, 42, 32, 255))
        dr.chord((w * .45, 0, w, h * 1.6), 180, 360, fill=(58, 42, 32, 255))
    return _tex("moustache", d, (240, 80))


def decal_mat(path: Path, rough: float = 0.5) -> bpy.types.Material:
    key = f"decal-{path.name}"
    if key in B._MATS:
        return B._MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(path), check_existing=True)
    img.interpolation = "Closest" if B.STYLE == "pixel" else "Linear"
    nt.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(img.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = rough
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
            break
        except (AttributeError, TypeError):
            pass
    B._MATS[key] = m
    return m


def decal(name: str, path: Path, parent, w: float, h: float, loc=(0, 0, 0)):
    """A flat picture in the XZ plane facing -Y (so scale.z squashes it vertically, like a blink)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = (u, v)
    # vertex order already gives a -Y normal, and +X reads as image-right from the front
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(decal_mat(path))
    ob.parent = parent
    ob.location = loc
    return ob


# ---------------------------------------------------------------- shapes
def cylinder(name, r, h, color, parent, loc=(0, 0, 0), segs=40, bevel=0.07, rough=0.45):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(B.mat(color, rough))
    mod = ob.modifiers.new("round", "BEVEL")
    mod.width, mod.segments, mod.limit_method, mod.angle_limit = bevel, 4, "ANGLE", math.radians(50)
    for p in me.polygons:
        p.use_smooth = True
    ob.parent = parent
    ob.location = loc
    return ob


def cone(name, r, depth, color, parent, loc, rot, segs=8):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs, radius1=r, radius2=0.0, depth=depth)
    bmesh.ops.translate(bm, vec=(0, 0, depth / 2), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(B.mat(color, 0.55))
    for p in me.polygons:
        p.use_smooth = True
    ob.parent, ob.location, ob.rotation_euler = parent, loc, rot
    return ob


# ---------------------------------------------------------------- the avatar
class Avatar(B.Character):
    def __init__(self, key: str, loc=(0, 0, 0), facing_deg: float = 0):   # noqa: C901
        c = LOOKS[key]
        self.name = key
        self._stand = None
        self.hip_z = 2 * S
        self.head_mid = HEAD_H / 2
        self.head_top = 4 * S + HEAD_H
        self.brow_z = 0.0
        self.root = B.empty(f"{key}_root", loc=loc)
        self.root.rotation_euler = (0, 0, math.radians(facing_deg))
        self.root.scale = (c["scale"],) * 3
        self.hips = B.empty(f"{key}_hips", self.root, (0, 0, self.hip_z))
        g = 0.02    # visible gaps between parts, like a real block avatar
        self.leg_l = B.box(f"{key}_leg_l", (S - g, S, 2 * S), c["pants"], self.hips, (-S / 2, 0, 0), "top", bevel=0.02, rough=0.45)
        self.leg_r = B.box(f"{key}_leg_r", (S - g, S, 2 * S), c["pants"], self.hips, (S / 2, 0, 0), "top", bevel=0.02, rough=0.45)
        for leg in (self.leg_l, self.leg_r):
            B.box(f"{leg.name}_shoe", (S + 0.01, S + 0.04, 0.16), c["shoe"], leg, (0, -0.02, -2 * S + 0.08), bevel=0.02)
        self.torso = B.box(f"{key}_torso", (2 * S, S, 2 * S), c["shirt"], self.hips, (0, 0, 0), "bottom", bevel=0.02, rough=0.45)
        decal(f"{key}_print", print_tex(c["print"], c["shirt"]), self.torso, 2 * S * 0.98, 2 * S * 0.98, (0, -S / 2 - 0.003, S))
        self.neck = B.empty(f"{key}_neck", self.torso, (0, 0, 2 * S))
        self.head = cylinder(f"{key}_head", HEAD_R, HEAD_H, c["skin"], self.neck, (0, 0, 0.01))
        self.arm_l = B.box(f"{key}_arm_l", (S - g, S, 2 * S), c["shirt"], self.torso, (-1.5 * S - g, 0, 2 * S), "top", bevel=0.02, rough=0.45)
        self.arm_r = B.box(f"{key}_arm_r", (S - g, S, 2 * S), c["shirt"], self.torso, (1.5 * S + g, 0, 2 * S), "top", bevel=0.02, rough=0.45)
        for arm in (self.arm_l, self.arm_r):
            B.box(f"{arm.name}_hand", (S - g + 0.004, S + 0.004, 0.3), c["skin"], arm, (0, 0, -2 * S + 0.15), bevel=0.02, rough=0.45)

        # decal face on the curved front of the head: each part sits on an anchor turned to the surface
        def anchor(nm, x, z):
            th = math.asin(max(-0.95, min(0.95, x / HEAD_R)))
            a = B.empty(f"{key}_{nm}_at", self.head, (HEAD_R * math.sin(th) * 1.012, -HEAD_R * math.cos(th) * 1.012, z))
            a.rotation_euler = (0, 0, th)
            return a
        eye = eye_tex(c["eyes"], c["skin"])
        self.eyes = [decal(f"{key}_eye{sx}", eye, anchor(f"eye{sx}", sx, 0.33), 0.1, 0.125) for sx in (-0.1, 0.1)]
        # the anchor squashes the mouth to a closed line; talk() keys scale 1..3.2 on top, which opens it
        m_at = anchor("mouth", 0, 0.17)
        m_at.scale = (1, 1, 0.3)
        self.mouth = decal(f"{key}_mouth", mouth_tex(), m_at, 0.17, 0.085)
        # expression atlas: every mouth gets the same talk() keys; set_mouth() shows exactly one of them
        self.alt_mouths = {k: decal(f"{key}_mouth_{k}", mouth_alt_tex(k), m_at, 0.17, 0.085) for k in ("frown", "o")}
        for ob in self.alt_mouths.values():
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=1)
        self.brow_parts = [decal(f"{key}_brow{sx}", brow_tex(), anchor(f"brow{sx}", sx, 0.45), 0.11, 0.028)
                           for sx in (-0.1, 0.1)]
        getattr(self, f"_hair_{c['hair_style']}")(c)
        getattr(self, f"_extra_{key}", lambda c: None)(c)

    # ------------------------------------------------------------ hair
    def _cap(self, c, h=0.16, extra=0.03):
        """A hair dome: an ellipsoid sunk into the head, so the hairline sits just above the brows all round."""
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
        # shape baked into the mesh: object scale stays 1, so hair_frazzle's scale keys work on it like on any part
        bmesh.ops.scale(bm, vec=(HEAD_R + extra, HEAD_R + extra, h + 0.06), verts=bm.verts)
        me = bpy.data.meshes.new(f"{self.name}_hair_cap")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(B.mat(c["hair"], 0.6))
        ob.parent = self.head
        ob.location = (0, 0.02, HEAD_H - 0.03)
        return ob

    def _hair_spiky(self, c):
        self._cap(c)
        for i, (x, y, rx, ry, r, d) in enumerate([(-0.17, 0.02, 0.2, -0.55, 0.1, 0.32), (0.0, -0.08, -0.25, 0, 0.12, 0.38),
                                                  (0.17, 0.0, 0.15, 0.55, 0.1, 0.32), (-0.08, 0.15, 0.7, -0.3, 0.11, 0.34),
                                                  (0.1, 0.16, 0.7, 0.35, 0.11, 0.32), (0.0, 0.22, 1.0, 0, 0.1, 0.3),
                                                  (-0.22, -0.12, -0.5, -0.9, 0.07, 0.2), (0.22, -0.12, -0.5, 0.9, 0.07, 0.2)]):
            cone(f"{self.name}_hair_spike{i}", r, d, c["hair"], self.head, (x, y, HEAD_H - 0.02), (rx, ry, 0))
        cylinder(f"{self.name}_goggle_band", HEAD_R + 0.045, 0.06, "#3b3b44", self.head, (0, 0.02, HEAD_H - 0.07), bevel=0.015)
        for sx in (-0.11, 0.11):
            B.box(f"{self.name}_goggle{sx}", (0.15, 0.06, 0.11), "#36d6ff", self.head, (sx, -HEAD_R - 0.04, HEAD_H - 0.04),
                  rough=0.1, emit=0.3, bevel=0.03)

    def _hair_messy(self, c):
        self._cap(c, h=0.14)
        for i, (x, y, rx, ry) in enumerate([(-0.15, -0.1, -0.6, -0.4), (0.05, -0.16, -0.8, 0.2), (0.18, -0.05, -0.3, 0.7),
                                            (-0.05, 0.12, 0.6, 0)]):
            cone(f"{self.name}_hair_tuft{i}", 0.08, 0.16, c["hair"], self.head, (x, y, HEAD_H - 0.03), (rx, ry, 0), segs=6)

    def _hair_long(self, c):
        self._cap(c, h=0.2, extra=0.035)
        B.box(f"{self.name}_hair_back", (0.66, 0.16, 0.75), c["hair"], self.head, (0, 0.27, HEAD_H - 0.35), bevel=0.07, rough=0.6)
        for sx in (-0.3, 0.3):
            B.box(f"{self.name}_hair_side{sx}", (0.1, 0.36, 0.5), c["hair"], self.head, (sx, 0.08, HEAD_H - 0.24), bevel=0.04)
        B.box(f"{self.name}_bow_l", (0.2, 0.1, 0.17), "#ff4f8b", self.head, (-0.12, 0.05, HEAD_H + 0.08), rot=(0, 0, 0.4), bevel=0.04)
        B.box(f"{self.name}_bow_r", (0.2, 0.1, 0.17), "#ff4f8b", self.head, (0.12, 0.05, HEAD_H + 0.08), rot=(0, 0, -0.4), bevel=0.04)

    def _hair_side_part(self, c):
        cap = self._cap(c, h=0.12, extra=0.02)
        cap.rotation_euler = (0, 0.12, 0)
        B.box(f"{self.name}_hair_swoop", (0.5, 0.3, 0.1), c["hair"], self.head, (0.05, -0.12, HEAD_H + 0.02),
              rot=(0.25, 0.15, 0), bevel=0.04)

    # ------------------------------------------------------------ per-character extras
    def _extra_moss(self, c):
        B.box("moss_leaf", (0.28, 0.04, 0.13), "#6cc04a", self.head, (0.06, 0, HEAD_H + 0.12), rot=(0.4, 0, 0.5))
        B.box("moss_stem", (0.03, 0.03, 0.1), "#5a3d22", self.head, (0, 0, HEAD_H + 0.06), bevel=0.0)

    def _extra_bento(self, c):
        a = B.empty("bento_moustache_at", self.head, (0, -HEAD_R * 1.015, 0.235))
        decal("bento_moustache", moustache_tex(), a, 0.26, 0.085)

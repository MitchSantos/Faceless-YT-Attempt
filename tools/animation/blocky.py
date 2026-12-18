"""Code-built blocky characters, world, actions and cameras for Blender (bpy).

Everything here is original geometry made from boxes: no game assets.
Coordinates: Z is up, characters face -Y (toward a camera placed at -Y) at rotation 0.
"""
from __future__ import annotations

import json
import math
import os
import random

from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

FPS = 24


def sec(t: float) -> int:
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- art style
# plastic: smooth toy-like boxes (original look) | pixel: blocky pixel-textured surfaces, sharp cubes |
# toon: flat matte colours, ink outlines, bigger heads. Pick with env CUBO_STYLE or set_style().
STYLE = os.environ.get("CUBO_STYLE", "roblox")


def set_style(name: str):
    global STYLE
    STYLE = name
    _MATS.clear()


# ---------------------------------------------------------------- materials
_MATS: dict[str, bpy.types.Material] = {}


def _outline_mat() -> bpy.types.Material:
    if "outline" in _MATS:
        return _MATS["outline"]
    m = bpy.data.materials.new("outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.03, 0.02, 0.03, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    # hull a little bigger than the object: its near side faces the camera -> invisible; we see the inside of its
    # far side (backfacing) -> ink, which only peeks out around the silhouette
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    _MATS["outline"] = m
    return m


def _pixelize(m, rgb):
    """Per-texel brightness jitter on a 10-per-metre grid: reads as hand-made pixel art, not a game's textures."""
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeVectorMath")
    mp.operation = "SCALE"
    mp.inputs["Scale"].default_value = 10.0
    sn = nt.nodes.new("ShaderNodeVectorMath")
    sn.operation = "SNAP"
    sn.inputs[1].default_value = (1, 1, 1)
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["To Min"].default_value = 0.86
    rng.inputs["To Max"].default_value = 1.08
    mul = nt.nodes.new("ShaderNodeVectorMath")
    mul.operation = "SCALE"
    mul.inputs[0].default_value = rgb
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], sn.inputs[0])
    nt.links.new(sn.outputs[0], wn.inputs["Vector"])
    nt.links.new(wn.outputs["Value"], rng.inputs["Value"])
    nt.links.new(rng.outputs[0], mul.inputs["Scale"])
    nt.links.new(mul.outputs[0], bsdf.inputs["Base Color"])


def mat(hex_color: str, rough: float = 0.6, emit: float = 0.0) -> bpy.types.Material:
    key = f"{STYLE}-{hex_color}-{rough}-{emit}"
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    h = hex_color.lstrip("#")
    rgb = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
    if STYLE == "toon":   # flat, matte, a touch more saturated
        mx = max(rgb)
        rgb = [min(1.0, c + (c - mx) * -0.0 + (c - sum(rgb) / 3) * 0.25) for c in rgb]
        rough = 1.0
        bsdf.inputs["Specular IOR Level"].default_value = 0.1
    if STYLE == "pixel":
        rough = max(rough, 0.85)
        if not emit:
            _pixelize(m, rgb)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    _MATS[key] = m
    return m


# ---------------------------------------------------------------- geometry
def box(name: str, size, color: str, parent=None, loc=(0, 0, 0), anchor="center",
        bevel: float = 0.025, rough: float = 0.6, emit: float = 0.0, rot=(0, 0, 0)):
    """A beveled box. anchor: 'center' | 'top' (origin at top face) | 'bottom'."""
    sx, sy, sz = (s / 2 for s in size)
    dz = {"center": 0, "top": -sz, "bottom": sz}[anchor]
    verts = [(x * sx, y * sy, z * sz + dz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat(color, rough, emit))
    if STYLE == "pixel":
        bevel = min(bevel, 0.006)      # crisp cubes
    if STYLE == "toon" and not emit and not name.startswith(("confetti", "cloud", "g", "d")) and min(size) > 0.025:
        ob.data.materials.append(_outline_mat())
        sol = ob.modifiers.new("ink", "SOLIDIFY")
        sol.thickness = min(0.035, max(0.012, min(size) * 0.06))
        sol.offset = 1.0
        sol.use_rim = False
        sol.use_flip_normals = False
        sol.material_offset = 1
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width = min(bevel, min(size) * 0.45)
        mod.segments = 2
        mod.limit_method = "NONE"
    for p in ob.data.polygons:
        p.use_smooth = True
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def empty(name: str, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.empty_display_size = 0.2
    if parent:
        ob.parent = parent
    ob.location = loc
    return ob


# ---------------------------------------------------------------- characters
CAST = {
    "pip": dict(skin="#f2c49b", shirt="#ff7a1a", pants="#2f3b59", shoe="#26262b", scale=1.0,
                accessories="pip"),
    "moss": dict(skin="#b9d99a", shirt="#3f8f4a", pants="#2c5a33", shoe="#1f2b22", scale=0.9,
                 accessories="moss"),
    "lumi": dict(skin="#f5cfa8", shirt="#ffd23f", pants="#ff9fb2", shoe="#7a3e55", scale=0.75,
                 accessories="lumi"),
    "bento": dict(skin="#e7b48d", shirt="#7b4fc9", pants="#3a2a5c", shoe="#2a1f33", scale=1.1,
                  accessories="bento", wide=1.35),
}


class Character:
    def __init__(self, key: str, loc=(0, 0, 0), facing_deg: float = 0):
        c = CAST[key]
        self.name = key
        w = c.get("wide", 1.0)
        self.root = empty(f"{key}_root", loc=loc)
        self.root.rotation_euler = (0, 0, math.radians(facing_deg))
        self.root.scale = (c["scale"],) * 3
        self.hip_z, self.head_mid, self.head_top = 0.8, 0.4, 2.15
        self.hips = empty(f"{key}_hips", self.root, (0, 0, 0.8))
        self.leg_l = box(f"{key}_leg_l", (0.36, 0.38, 0.8), c["pants"], self.hips, (-0.2 * w, 0, 0), "top")
        self.leg_r = box(f"{key}_leg_r", (0.36, 0.38, 0.8), c["pants"], self.hips, (0.2 * w, 0, 0), "top")
        for leg in (self.leg_l, self.leg_r):
            box(f"{leg.name}_shoe", (0.38, 0.46, 0.14), c["shoe"], leg, (0, -0.04, -0.75))
        self.torso = box(f"{key}_torso", (0.8 * w, 0.46, 0.9), c["shirt"], self.hips, (0, 0, 0), "bottom")
        self.neck = empty(f"{key}_neck", self.torso, (0, 0, 0.9))
        if STYLE == "toon":
            self.neck.scale = (1.22, 1.22, 1.22)   # chibi proportions: bigger heads read better on a phone
        self.head = box(f"{key}_head", (0.82, 0.8, 0.8), c["skin"], self.neck, (0, 0, 0), "bottom", bevel=0.06)
        self.arm_l = box(f"{key}_arm_l", (0.28, 0.32, 0.82), c["shirt"], self.torso, (-(0.4 * w + 0.15), 0, 0.86), "top")
        self.arm_r = box(f"{key}_arm_r", (0.28, 0.32, 0.82), c["shirt"], self.torso, ((0.4 * w + 0.15), 0, 0.86), "top")
        for arm in (self.arm_l, self.arm_r):
            box(f"{arm.name}_hand", (0.27, 0.3, 0.2), c["skin"], arm, (0, 0, -0.8))
        # face (front of head is -Y)
        fy = -0.405
        self.eyes = []
        for sx in (-0.18, 0.18):
            white = box(f"{key}_eyew{sx}", (0.2, 0.03, 0.22), "#ffffff", self.head, (sx, fy, 0.47), bevel=0.01, rough=0.3)
            pupil = box(f"{key}_eyep{sx}", (0.13, 0.02, 0.16), "#141414", white, (0.02 * (1 if sx > 0 else -1), -0.02, -0.01), bevel=0.0, rough=0.2)
            self.eyes.append(white)
        self.mouth = box(f"{key}_mouth", (0.3, 0.03, 0.07), "#5a2626", self.head, (0, fy, 0.2), bevel=0.0)
        self.brow_parts = [box(f"{key}_brow{sx}", (0.22, 0.03, 0.05), "#3a2a20", self.head, (sx, fy, 0.64), bevel=0.0)
                      for sx in (-0.18, 0.18)]
        getattr(self, f"_acc_{c['accessories']}")()

    # accessories make silhouettes read at phone size
    def _acc_pip(self):
        h = self.head
        box("pip_hair", (0.86, 0.84, 0.18), "#4a2c1a", h, (0, 0.02, 0.86))
        box("pip_hair_spike1", (0.3, 0.3, 0.32), "#4a2c1a", h, (-0.2, 0.05, 1.05), rot=(0, 0.3, 0.2))
        box("pip_hair_spike2", (0.28, 0.28, 0.26), "#4a2c1a", h, (0.22, -0.05, 1.0), rot=(0.2, -0.35, 0))
        box("pip_goggle_band", (0.88, 0.84, 0.08), "#3b3b44", h, (0, 0, 0.76), bevel=0.0)
        for sx in (-0.18, 0.18):
            box(f"pip_goggle{sx}", (0.22, 0.06, 0.16), "#36d6ff", h, (sx, -0.43, 0.77), rough=0.1, emit=0.3)
        box("pip_hood", (0.86, 0.3, 0.2), "#e2660f", self.torso, (0, 0.2, 0.86))

    def _acc_moss(self):
        h = self.head
        for e in self.eyes:  # half-closed lids: the deadpan look
            box(f"{e.name}_lid", (0.22, 0.04, 0.12), CAST["moss"]["skin"], e, (0, -0.012, 0.06), bevel=0.0)
        box("moss_leaf", (0.36, 0.05, 0.16), "#6cc04a", h, (0.1, 0, 0.92), rot=(0.4, 0, 0.5))
        box("moss_stem", (0.04, 0.04, 0.14), "#5a3d22", h, (0, 0, 0.84), bevel=0.0)

    def _acc_lumi(self):
        h = self.head
        box("lumi_hair", (0.86, 0.84, 0.2), "#7a4a24", h, (0, 0.02, 0.86))
        box("lumi_bow_l", (0.26, 0.12, 0.22), "#ff4f8b", h, (-0.16, 0.1, 1.04), rot=(0, 0, 0.4))
        box("lumi_bow_r", (0.26, 0.12, 0.22), "#ff4f8b", h, (0.16, 0.1, 1.04), rot=(0, 0, -0.4))

    def _acc_bento(self):
        h = self.head
        box("bento_moustache", (0.56, 0.06, 0.12), "#3a2a20", h, (0, -0.43, 0.3))
        box("bento_apron", (0.9, 0.04, 0.7), "#d9d2c3", self.torso, (0, -0.25, 0.35), bevel=0.01)
        box("bento_hair", (0.86, 0.84, 0.1), "#555555", h, (0, 0.02, 0.84))

    # ------------------------------------------------------------ actions
    def key(self, ob, path, frame, value=None):
        if value is not None:
            setattr(ob, path, value)
        ob.keyframe_insert(data_path=path, frame=frame)

    _CLIPS: dict = {}
    # our arm_l hangs at -X, which is the clip rig's right side (both face -Y)
    _CLIP_PART = {"arm_l": "arm_r", "arm_r": "arm_l", "leg_l": "leg_r", "leg_r": "leg_l"}

    @classmethod
    def _clip(cls, name: str) -> dict:
        if name not in cls._CLIPS:
            root = Path(__file__).resolve().parents[2] / "assets/clips"
            cls._CLIPS[name] = json.loads((root / f"{name}.json").read_text())
            if "_base" not in cls._CLIPS:
                cls._CLIPS["_base"] = json.loads((root / "Idle_Loop.json").read_text())["frames"][0]
        return cls._CLIPS[name]

    def play_clip(self, t0: float, t1: float, name: str, weight: float = 0.7, parts=("arm_l", "arm_r"),
                  ramp: float = 0.25, step: float = 2 / 30):
        """Motion from a CC0 mocap-style clip (Quaternius UAL, baked by bake_clips.py) on our rigid limbs:
        each part turns by the clip's change from its idle pose, so our rest look stays and the motion is real.
        Blends in and out over `ramp` and hands the parts back exactly as they were."""
        c, base = self._clip(name), self._CLIPS["_base"]
        fr = c["frames"]
        obs = {p: getattr(self, p) for p in parts}
        rest = {p: ob.rotation_euler.copy() for p, ob in obs.items()}
        for p, ob in obs.items():
            self.key(ob, "rotation_euler", sec(t0), rest[p])
        t = t0 + step
        while t < t1:
            i = int((t - t0) * c["fps"])
            f = fr[i % len(fr)] if c["loop"] else fr[min(i, len(fr) - 1)]
            w = weight * min(1.0, (t - t0) / ramp, max(0.0, (t1 - t) / ramp))
            for p, ob in obs.items():
                k = self._CLIP_PART.get(p, p)
                q = Vector(base[k]).rotation_difference(Vector(f[k]))
                q = Quaternion().slerp(q, w)
                self.key(ob, "rotation_euler", sec(t), (q @ rest[p].to_quaternion()).to_euler("XYZ", rest[p]))
            t += step
        for p, ob in obs.items():
            self.key(ob, "rotation_euler", sec(t1), rest[p])

    def idle(self, t0: float, t1: float, energy: float = 1.0):
        """Breathing bob + slight arm sway so nobody is ever a frozen statue."""
        t = t0
        while t <= t1:
            ph = (t - t0) * 2 * math.pi / 1.6
            # torso only: arms belong to poses, so idle never stomps on a gesture
            self.key(self.torso, "scale", sec(t), (1, 1, 1 + 0.015 * energy * math.sin(ph)))
            self.key(self.torso, "rotation_euler", sec(t), (0, 0.012 * energy * math.sin(ph * 0.5), 0.02 * energy * math.sin(ph * 0.5)))
            t += 0.4

    def talk(self, t0: float, t1: float, text: str, loud: bool = False, words: list | None = None):
        """Lip-sync. With ElevenLabs word timings the mouth opens per syllable inside each real word."""
        vow = "aeiouáéíóúâêôãõy"
        nsyl = lambda w: max(1, sum(1 for i, ch in enumerate(w.lower()) if ch in vow and (i == 0 or w.lower()[i - 1] not in vow)))  # noqa: E731
        spans = [(t0 + w["s"], t0 + w["e"], w["w"]) for w in words] if words else [(t0, t1, text)]
        open_z = 3.2 if loud else 2.4
        for ws, we, w in spans:
            n = nsyl(w)
            step = max((we - ws) / n, 0.06)
            for i in range(n):
                ts = ws + i * step
                for m in self._all_mouths():
                    self.key(m, "scale", sec(ts), (1, 1, 1.15))
                    self.key(m, "scale", sec(ts + step * 0.5), (1.1 if loud else 1, 1, open_z * (1.15 if i == n - 1 else 1)))
            for m in self._all_mouths():
                self.key(m, "scale", sec(we), (1, 1, 1.15))
        for m in self._all_mouths():
            self.key(m, "scale", sec(t1 + 0.05), (1, 1, 1))
        # head nods land on word starts (X rotation only)
        for k, (ws, _, _) in enumerate(spans[::2]):
            self.neck.rotation_euler.x = (0.09 if k % 2 else -0.03) * (1.6 if loud else 1)
            self.neck.keyframe_insert("rotation_euler", index=0, frame=sec(ws))
        self.neck.rotation_euler.x = 0
        self.neck.keyframe_insert("rotation_euler", index=0, frame=sec(t1 + 0.2))

    def look(self, t: float, target, ease: float = 0.12):
        """Turn the head toward a world point (Z only), plus a matching eye dart."""
        here = self.root.matrix_world.translation
        d = Vector(target) - here
        yaw = math.atan2(d.x, -d.y) - self.root.rotation_euler.z
        yaw = max(-0.9, min(0.9, yaw))
        self.neck.keyframe_insert("rotation_euler", index=2, frame=sec(t))
        self.neck.rotation_euler.z = yaw
        self.neck.keyframe_insert("rotation_euler", index=2, frame=sec(t + ease))

    def jump(self, t: float, height: float = 0.6, dur: float = 0.45):
        """Anticipation squash, stretch on take-off, squash on landing."""
        h = self.hips
        base = h.location.z
        for dt, z, sq in [(0, base, 1), (0.08, base - 0.08, 0.85), (0.14, base + 0.1, 1.15), (dur / 2 + 0.1, base + height, 1.05),
                          (dur + 0.1, base, 0.85), (dur + 0.2, base, 1.0)]:
            h.location.z = z
            h.keyframe_insert("location", index=2, frame=sec(t + dt))
            self.root.scale.z = self.root.scale.x * sq
            self.root.keyframe_insert("scale", index=2, frame=sec(t + dt))
        h.location.z = base

    def nod(self, t: float, n: int = 2):
        for i in range(n):
            self.neck.rotation_euler.x = 0.25
            self.neck.keyframe_insert("rotation_euler", index=0, frame=sec(t + i * 0.25))
            self.neck.rotation_euler.x = -0.05
            self.neck.keyframe_insert("rotation_euler", index=0, frame=sec(t + i * 0.25 + 0.12))
        self.neck.rotation_euler.x = 0
        self.neck.keyframe_insert("rotation_euler", index=0, frame=sec(t + n * 0.25 + 0.1))

    def shake_head(self, t: float, n: int = 3):
        base = self.neck.rotation_euler.z
        self.neck.keyframe_insert("rotation_euler", index=2, frame=sec(t))
        for i in range(n):
            self.neck.rotation_euler.z = base + (0.35 if i % 2 == 0 else -0.35)
            self.neck.keyframe_insert("rotation_euler", index=2, frame=sec(t + 0.1 + i * 0.13))
        self.neck.rotation_euler.z = base
        self.neck.keyframe_insert("rotation_euler", index=2, frame=sec(t + 0.1 + n * 0.13))

    def walk(self, t: float, to, dur: float):
        r = self.root
        r.keyframe_insert("location", frame=sec(t))
        start = r.location.copy()
        r.location = (to[0], to[1], start.z)
        r.keyframe_insert("location", frame=sec(t + dur))
        steps = max(2, int(dur / 0.25))
        clip = os.environ.get("CLIPS", "1") != "0" and hasattr(self, "arm_l")
        if clip:   # CC0 walk cycle: legs and arms swing together, like a person and not a pair of scissors
            self.play_clip(t, t + dur, "Walk_Loop", weight=1.0, parts=("arm_l", "arm_r", "leg_l", "leg_r"), ramp=0.12)
        for i in range(steps + 1):
            a = 0.6 * (1 if i % 2 else -1) if i < steps else 0
            if not clip:
                self.leg_l.rotation_euler.x = a
                self.leg_r.rotation_euler.x = -a
                self.leg_l.keyframe_insert("rotation_euler", index=0, frame=sec(t + i * dur / steps))
                self.leg_r.keyframe_insert("rotation_euler", index=0, frame=sec(t + i * dur / steps))
            self.hips.location.z = self.hip_z + (0.06 if i % 2 else 0)
            self.hips.keyframe_insert("location", index=2, frame=sec(t + i * dur / steps))
        self.hips.location.z = self.hip_z

    def turn(self, t: float, facing_deg: float, ease: float = 0.2):
        self.root.keyframe_insert("rotation_euler", index=2, frame=sec(t))
        self.root.rotation_euler.z = math.radians(facing_deg)
        self.root.keyframe_insert("rotation_euler", index=2, frame=sec(t + ease))

    def pose(self, t: float, name: str, hold: float = 0.0, ease: float = 0.15):
        poses = {
            "rest": ((0, 0, -0.05), (0, 0, 0.05)),
            "arms_up": ((0, 2.6, 0), (0, -2.6, 0)),            # Y swings an arm out sideways (Z only spun it in place)
            "present": ((-1.2, 0, -0.65), (-1.2, 0, 0.65)),       # both arms forward, showing something
            "point": ((0, 0, -0.05), (-1.3, 0, 1.1)),         # forward and out to the side: never across the face
            "shrug": ((-0.45, 0.75, 0), (-0.45, -0.75, 0)),
            "hold_out": ((-1.35, 0, -0.25), (-1.35, 0, 0.25)),
        }
        l, r = poses[name]
        self.key(self.arm_l, "rotation_euler", sec(t), self.arm_l.rotation_euler.copy())
        self.key(self.arm_r, "rotation_euler", sec(t), self.arm_r.rotation_euler.copy())
        self.key(self.arm_l, "rotation_euler", sec(t + ease), l)
        self.key(self.arm_r, "rotation_euler", sec(t + ease), r)
        if hold:
            self.key(self.arm_l, "rotation_euler", sec(t + ease + hold), l)
            self.key(self.arm_r, "rotation_euler", sec(t + ease + hold), r)

    def blink(self, t: float):
        for e in self.eyes:
            self.key(e, "scale", sec(t), (1, 1, 1))
            self.key(e, "scale", sec(t + 0.06), (1, 1, 0.1))
            self.key(e, "scale", sec(t + 0.14), (1, 1, 1))

    def _all_mouths(self):
        return [self.mouth] + list(getattr(self, "alt_mouths", {}).values())

    def set_mouth(self, t: float, kind: str = "smile"):
        """Expression atlas: show one mouth from t on (hide_render is a constant-interpolated key)."""
        alts = getattr(self, "alt_mouths", None)
        if not alts:
            return
        for k, ob in [("smile", self.mouth)] + list(alts.items()):
            ob.hide_render = k != kind
            ob.keyframe_insert("hide_render", frame=max(1, sec(t)))

    def set_brows(self, t: float, mood: str):
        base = getattr(self, "brow_z", 0.64)
        z = base + {"up": 0.06, "flat": 0.0, "down": -0.04}[mood]
        rz = {"up": 0.15, "flat": 0.0, "down": -0.25}[mood]
        self.set_mouth(t + 0.05, "frown" if mood == "down" else "smile")
        for i, b in enumerate(self.brow_parts):
            s = -1 if i == 0 else 1
            self.key(b, "location", sec(t), b.location.copy())
            self.key(b, "location", sec(t + 0.1), (b.location.x, b.location.y, z))
            self.key(b, "rotation_euler", sec(t + 0.1), (0, s * rz, 0))

    def knocked_over(self, t: float, back: bool = True):
        """Cartoon fall: anticipation squash, then flat on the back with legs up."""
        self.set_mouth(t, "o")
        self.set_mouth(t + 1.3, "smile")
        r = self.root
        self._stand = (r.location.copy(), r.rotation_euler.copy())
        self.key(r, "rotation_euler", sec(t), r.rotation_euler.copy())
        self.key(r, "location", sec(t), r.location.copy())
        tip = r.rotation_euler.copy()
        tip.x = math.radians(-88 if back else 88)
        loc = r.location.copy()
        loc.y += 0.9 if back else -0.9
        loc.z += 0.35
        self.key(r, "location", sec(t + 0.12), (loc.x, loc.y, loc.z + 0.4))
        self.key(r, "rotation_euler", sec(t + 0.3), tip)
        self.key(r, "location", sec(t + 0.3), loc)
        self.pose(t, "arms_up", ease=0.15)
        self.key(self.leg_l, "rotation_euler", sec(t + 0.3), (0.5, 0, 0))
        self.key(self.leg_r, "rotation_euler", sec(t + 0.3), (0.2, 0, 0))

    def get_up(self, t: float, dur: float = 0.45):
        """Scramble back up after a fall: a little bounce, then the standing pose."""
        if not getattr(self, "_stand", None):
            return
        r = self.root
        loc, rot = self._stand
        self.key(r, "rotation_euler", sec(t), r.rotation_euler.copy())
        self.key(r, "location", sec(t), r.location.copy())
        self.key(r, "location", sec(t + dur * 0.6), (loc.x, loc.y, loc.z + 0.25))
        self.key(r, "rotation_euler", sec(t + dur), rot)
        self.key(r, "location", sec(t + dur), loc)
        self.key(self.leg_l, "rotation_euler", sec(t + dur), (0, 0, 0))
        self.key(self.leg_r, "rotation_euler", sec(t + dur), (0, 0, 0))
        self.pose(t + dur * 0.5, "rest", ease=0.15)
        self._stand = None

    def forward(self) -> Vector:
        yaw = self.root.rotation_euler.z
        return Vector((math.sin(yaw), -math.cos(yaw), 0))

    def step_back(self, t: float, dist: float = 0.7, dur: float = 0.45):
        """Startled step backwards, away from whatever is in front."""
        self.set_mouth(t, "o")
        self.set_mouth(t + 0.8, "smile")
        to = self.root.location - self.forward() * dist
        self.walk(t, (to.x, to.y), dur)

    def wink(self, t: float, hold: float = 0.35):
        e = self.eyes[-1]
        self.key(e, "scale", sec(t), (1, 1, 1))
        self.key(e, "scale", sec(t + 0.06), (1, 1, 0.1))
        self.key(e, "scale", sec(t + 0.06 + hold), (1, 1, 0.1))
        self.key(e, "scale", sec(t + 0.14 + hold), (1, 1, 1))

    def hair_frazzle(self, t: float):
        """The blast ruffles the spikes and tufts for a moment, then they settle back.
        Only the loose bits move: scaling the hair dome made the whole head look inflated, and the old version
        never scaled back, so the hair grew a little more with every pop."""
        for ob in bpy.data.objects:
            if not ob.name.startswith(f"{self.name}_hair") or not any(k in ob.name for k in ("spike", "tuft")):
                continue
            for dt, sc_ in ((0.0, (1, 1, 1)), (0.08, (1.1, 1.1, 1.35)), (0.35, (0.96, 0.96, 0.9)),
                            (0.6, (1.03, 1.03, 1.06)), (0.85, (1, 1, 1))):
                self.key(ob, "scale", sec(t + dt), sc_)


class Popper:
    """Bop: a round-cornered little cube that puffs up and pops into confetti."""

    def __init__(self, name="bop", loc=(0, 0, 0), parent=None):
        self.root = empty(f"{name}_root", parent, loc)
        self.body = box(f"{name}_body", (0.6, 0.55, 0.5), "#9ff0d6", self.root, (0, 0, 0), "bottom", bevel=0.2, rough=0.45)
        box(f"{name}_belly", (0.36, 0.03, 0.26), "#e8fff7", self.body, (0, -0.28, 0.18), bevel=0.05)
        self.eyes = []
        for sx in (-0.13, 0.13):
            e = box(f"{name}_eye{sx}", (0.15, 0.03, 0.17), "#141414", self.body, (sx, -0.285, 0.33), bevel=0.04, rough=0.1)
            box(f"{name}_shine{sx}", (0.05, 0.02, 0.05), "#ffffff", e, (0.03, -0.02, 0.04), bevel=0.0, emit=1.0)
            self.eyes.append(e)
        for sx in (-0.15, 0.15):
            box(f"{name}_foot{sx}", (0.16, 0.2, 0.08), "#6fcfb2", self.root, (sx, -0.05, 0.02), bevel=0.03)
        # bake a size-up into the meshes (frame review: Bop read as "a tiny dot"); object scales stay free for puff/hop
        size = 1.45
        for ob in [c for c in bpy.data.objects if c.name.startswith(f"{name}_") and c.type == "MESH"]:
            ob.data.transform(Matrix.Scale(size, 4))
            if ob.parent is not None:
                ob.location = ob.location * size

    def hop(self, t: float, height: float = 0.3, toward=None, step: float = 0.6):
        """A hop in place, or a hop `step` metres toward a world point."""
        r = self.root
        z = r.location.z
        p0 = r.location.copy()
        p1 = p0.copy()
        if toward is not None:
            d = Vector((toward[0] - p0.x, toward[1] - p0.y, 0))
            if d.length > 0.6:
                p1 = p0 + d.normalized() * min(step, d.length - 0.5)
        for dt, dz, sq in [(0, 0, 1), (0.06, 0, 0.8), (0.16, height, 1.15), (0.3, 0, 0.85), (0.38, 0, 1)]:
            f = min(max((dt - 0.06) / 0.24, 0), 1)
            r.location = (p0.x + (p1.x - p0.x) * f, p0.y + (p1.y - p0.y) * f, z + dz)
            r.keyframe_insert("location", frame=sec(t + dt))
            self.body.scale = (1 / sq ** 0.5, 1 / sq ** 0.5, sq)
            self.body.keyframe_insert("scale", frame=sec(t + dt))
        r.location.z = z

    def puff(self, t0: float, t1: float):
        """Trembling inflation: the 'uh-oh' beat."""
        n = int((t1 - t0) / 0.08)
        for i in range(n + 1):
            k = i / max(n, 1)
            s = 1 + 0.9 * k ** 1.6
            jitter = 0.06 * k * (1 if i % 2 else -1)
            self.body.scale = (s + jitter, s - jitter, s + jitter)
            self.body.keyframe_insert("scale", frame=sec(t0 + i * 0.08))

    def deflate(self, t: float, dur: float = 0.5):
        """Air whistles out of a puffed-up Popper: a visible 'no, that was true after all'."""
        self.body.keyframe_insert("scale", frame=sec(t))
        for k, (dt, sx) in enumerate([(dur * 0.5, 0.85), (dur * 0.75, 1.08), (dur, 1.0)]):
            self.body.scale = (sx, sx, 2 - sx if k == 0 else sx)
            self.body.keyframe_insert("scale", frame=sec(t + dt))

    def pop(self, t: float, reappear: float | None = None, seed: int = 3):
        self.body.keyframe_insert("scale", frame=sec(t) - 1)
        self.root.scale = (1, 1, 1)
        self.root.keyframe_insert("scale", frame=sec(t) - 1)
        self.root.scale = (0.001, 0.001, 0.001)
        self.root.keyframe_insert("scale", frame=sec(t))
        confetti(self.root.matrix_world.translation + Vector((0, 0, 0.5)), t, seed=seed)
        if reappear is not None:  # the poof rule: back, unharmed, smug
            self.body.scale = (1, 1, 1)
            self.body.keyframe_insert("scale", frame=sec(reappear) - 1)
            self.root.keyframe_insert("scale", frame=sec(reappear) - 1)
            self.root.scale = (1.25, 1.25, 0.8)
            self.root.keyframe_insert("scale", frame=sec(reappear) + 2)
            self.root.scale = (1, 1, 1)
            self.root.keyframe_insert("scale", frame=sec(reappear) + 6)


def confetti(center: Vector, t: float, n: int = 90, seed: int = 3, dur: float = 1.6):
    rnd = random.Random(seed)
    colors = ["#ff4f8b", "#ffd23f", "#36d6ff", "#9ff0d6", "#ffffff", "#ff7a1a"]
    for i in range(n):
        ob = box(f"confetti{i}", (0.16, 0.16, 0.03), rnd.choice(colors), None, center, bevel=0.0, rough=0.4)
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 0.6), rnd.uniform(0.6, 1.4))).normalized() * rnd.uniform(3, 6)
        spin = Vector((rnd.uniform(-12, 12) for _ in range(3)))
        ob.scale = (0.001,) * 3
        ob.keyframe_insert("scale", frame=sec(t) - 1)
        ob.scale = (1, 1, 1)
        for k in range(int(dur * FPS / 2) + 1):
            tt = k * 2 / FPS
            p = center + v * tt + Vector((0, 0, -4.9 * tt * tt * 0.6))
            p.z = max(p.z, 0.02)
            ob.location = p
            ob.rotation_euler = spin * tt
            ob.keyframe_insert("location", frame=sec(t) + k * 2)
            ob.keyframe_insert("rotation_euler", frame=sec(t) + k * 2)
            ob.keyframe_insert("scale", frame=sec(t) + k * 2)


# ---------------------------------------------------------------- world
def world(seed: int = 1, size: int = 14):
    rnd = random.Random(seed)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (0.85, 0.92, 1.0, 1)   # pale horizon
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.18, 0.45, 0.95, 1)  # deep blue zenith
    if STYLE == "roblox":   # game-engine sky: blue right down to the horizon, a bright sun, more ambient light
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.55, 0.78, 1.0, 1)
        ramp.color_ramp.elements[1].position = 0.45
        ramp.color_ramp.elements[1].color = (0.12, 0.42, 1.0, 1)
        bg.inputs["Strength"].default_value = 1.25
    for i, (cx, cy, cz, sx) in enumerate([(-7, 16, 7, 4), (5, 20, 9, 6), (12, 14, 6, 3), (-14, 22, 10, 5)]):
        box(f"cloud{i}", (sx, 1.5, 0.9), "#ffffff", None, (cx, cy, cz), bevel=0.3, rough=1.0, emit=0.4)
    # ground: a grid of blocks with two grass tones, on a floating island
    greens = ["#6fc24a", "#62b343", "#78cc52"]
    for x in range(-size // 2, size // 2):
        for y in range(-size // 2 + 2, size // 2 + 2):
            box(f"g{x}_{y}", (1, 1, 1), rnd.choice(greens), None, (x + 0.5, y + 0.5, -0.5), bevel=0.04, rough=0.85)
    for x in range(-size // 2, size // 2):  # dirt edge under the front row: reads as a floating island
        box(f"d{x}", (1, 1, 1), "#8a5a35", None, (x + 0.5, -size // 2 + 2.5, -1.5), bevel=0.04, rough=0.9)
    # trees
    for (tx, ty, h) in [(-4.5, 5.5, 3), (4.5, 7.5, 4), (-6, 9, 3)]:
        for z in range(h):
            box(f"trunk{tx}{z}", (0.8, 0.8, 1), "#7a4f2c", None, (tx, ty, z + 0.5), bevel=0.04, rough=0.9)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (0, 1):
                    if abs(dx) + abs(dy) + dz < 3:
                        box(f"leaf{tx}{dx}{dy}{dz}", (1, 1, 1), rnd.choice(["#3f9a3a", "#4aa843"]), None,
                            (tx + dx, ty + dy, h + dz + 0.5), bevel=0.05, rough=0.8)
    # Pip's lopsided workshop in the background
    for z in range(3):
        box(f"shop{z}", (3.2 - z * 0.1, 2.6, 1), "#d98c4a" if z % 2 else "#c77a3c", None, (1.6 + z * 0.08, 7.0, z + 0.5), bevel=0.05)
    box("roof", (3.8, 3.0, 0.5), "#b83b3b", None, (1.8, 7.0, 3.3), bevel=0.06, rot=(0, 0.08, 0))
    box("door", (0.8, 0.05, 1.5), "#5a3a22", None, (1.6, 5.68, 0.75), bevel=0.02)
    box("sign", (1.2, 0.08, 0.5), "#f3e3b5", None, (2.9, 5.6, 2.1), bevel=0.02)
    # lights: warm key sun + cool fill
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.data.energy = 4.2 if STYLE == "roblox" else 3.2
    sun.data.color = (1.0, 0.94, 0.84)
    sun.data.angle = math.radians(6)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
    sc.collection.objects.link(fill)
    fill.data.energy = 250
    fill.data.size = 6
    fill.data.color = (0.75, 0.85, 1.0)
    fill.location = (-4, -6, 4)
    fill.rotation_euler = (math.radians(60), 0, math.radians(-35))
    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "AREA"))
    sc.collection.objects.link(rim)
    rim.data.energy = 400
    rim.data.size = 4
    rim.data.color = (1.0, 0.9, 0.75)
    rim.location = (3, 6, 4.5)
    rim.rotation_euler = (math.radians(-60), 0, math.radians(150))


# ---------------------------------------------------------------- cameras
SHOT_SPECS = {"close": (2.9, 24, 2.15, -0.42), "reaction": (2.5, 26, 2.1, -0.4),
              "medium": (3.4, 20, 1.6, -0.3), "two": (3.6, 18, 1.5, -0.1),
              "wide": (4.3, 17, 1.8, 0.0), "low": (3.2, 18, 0.5, 0.3),
              "down": (0.9, 22, 2.3, 0.0), "floor": (1.5, 22, 0.35, 0.0)}


def place(target, kind: str, side: float = 0.0, yaw: float = 0.0, height: float | None = None):
    """Where a shot's camera starts and what it aims at. yaw = direction the camera sits in (0 = world front, -Y)."""
    dist, lens, h, aim_dz = SHOT_SPECS[kind]
    tgt = target if isinstance(target, Vector) else Vector(target)
    if kind == "down":   # top-down on a face lying on the ground (camera above the body, looking at the face)
        h = tgt.z + 2.3   # high above, a little toward the feet: a face lying on the ground points at the sky
    elif kind == "floor":  # ground level, beyond the head, for someone face-down in the grass
        h = 0.35
    elif tgt.z < 1.2 and kind in ("close", "reaction", "low"):   # small or lying subject: get down to its level
        h, aim_dz = tgt.z + (0.25 if kind == "low" else 0.55), 0.0
        dist *= 0.8
    elif kind in ("close", "reaction"):
        h = tgt.z + 0.05
    if height is not None:
        h = height
    ang = yaw + side * 0.6
    pos0 = tgt + Vector((math.sin(ang) * dist, -math.cos(ang) * dist, 0))
    pos0.z = h
    return pos0, tgt + Vector((0, 0, aim_dz)), lens, dist


def shot(name: str, t0: float, t1: float, target, kind: str = "medium", side: float = 0.0,
         push: float = 0.15, height: float | None = None, focus=None, whip_in: bool = False, whip_out: bool = False,
         yaw: float = 0.0, target_end=None):
    """One camera per shot; timeline markers cut between them.

    kind: close | medium | two | wide | reaction | low (hero angle, looking up).
    Close framings aim BELOW the face so the face sits in the upper half of a vertical frame,
    leaving the lower third free for captions.
    """
    # vertical frames: the sensor fits the HEIGHT, so horizontal field of view is narrow. Lenses are wide on purpose.
    pos0, aim, lens, dist = place(target, kind, side, yaw, height)
    cam_data = bpy.data.cameras.new(name)
    # 9:16: the 36mm sensor side fits the height. 16:9 keeps that vertical fit (heads stay in frame) with the lens
    # zoomed by LANDSCAPE_ZOOM, so the wide lenses chosen for vertical don't turn into fisheyes.
    cam_data.sensor_fit, cam_data.sensor_height = "VERTICAL", cam_data.sensor_width
    cam_data.lens = lens * LANDSCAPE_ZOOM
    # lens guard: a limb or body that swings within ~0.45 m of a moving camera is clipped away instead of
    # filling the frame (those were the solid black / solid orange frames)
    cam_data.clip_start = min(0.45, dist * 0.3)
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)

    def rot_for(p, a=None):
        return ((a if a is not None else aim) - p).to_track_quat("-Z", "Y").to_euler()

    # follow a subject that moves during the shot (walks): the camera travels with it, keeping the framing
    move = (Vector(target_end) - Vector(target)) if target_end is not None else Vector()
    move.z = 0
    aim1 = aim + move
    pos1 = pos0 + move + (aim - pos0).normalized() * (dist * push)
    r0, r1 = rot_for(pos0), rot_for(pos1, aim1)
    keys = [(t0, pos0, r0), (t1, pos1, r1)]
    if whip_in:  # arrive with a fast pan that motion blur smears
        keys.insert(0, (t0, pos0, (r0.x, r0.y, r0.z - 0.7)))
        keys[1] = (t0 + 0.12, pos0, r0)
    if whip_out:
        keys[-1] = (t1 - 0.12, pos1, r1)
        keys.append((t1, pos1, (r1.x, r1.y, r1.z + 0.7)))
    for t, p, r in keys:
        cam.location = p
        cam.rotation_euler = r
        cam.keyframe_insert("location", frame=sec(t))
        cam.keyframe_insert("rotation_euler", frame=sec(t))
    cam_data.dof.use_dof = kind in ("close", "reaction")
    cam_data.dof.aperture_fstop = 2.8
    if focus is not None:
        cam_data.dof.focus_object = focus
    else:
        cam_data.dof.focus_distance = (aim - pos0).length
    m = bpy.context.scene.timeline_markers.new(name, frame=sec(t0))
    m.camera = cam
    if t0 == 0:
        bpy.context.scene.camera = cam
    return cam


def punch(cam, t: float, amount: float = 1.22, attack: float = 0.14):
    """Snap zoom on a punch word: focal length jumps, then holds."""
    d = cam.data
    d.keyframe_insert("lens", frame=sec(t))
    base = d.lens
    d.lens = base * amount
    d.keyframe_insert("lens", frame=sec(t + attack))
    d.lens = base


def shake(cam, t: float, dur: float = 0.4, amp: float = 0.035, seed: int = 1):
    """Impact shake via lens shift (2D, so it never fights the camera's own move)."""
    rnd = random.Random(seed)
    d = cam.data
    f0, f1 = sec(t), sec(t + dur)
    d.keyframe_insert("shift_x", frame=f0 - 1)
    d.keyframe_insert("shift_y", frame=f0 - 1)
    for f in range(f0, f1 + 1):
        k = 1 - (f - f0) / max(f1 - f0, 1)
        d.shift_x = rnd.uniform(-amp, amp) * k
        d.shift_y = rnd.uniform(-amp, amp) * k
        d.keyframe_insert("shift_x", frame=f)
        d.keyframe_insert("shift_y", frame=f)
    d.shift_x = d.shift_y = 0
    d.keyframe_insert("shift_x", frame=f1 + 1)
    d.keyframe_insert("shift_y", frame=f1 + 1)


LANDSCAPE_ZOOM = 1.0   # director sets this for 16:9 renders


def use_gpu(prefer: str = "auto") -> str:
    """Switch Cycles to the best GPU backend available (OptiX > CUDA > HIP > Metal > oneAPI). Returns what it chose.

    On an RTX card OptiX is fastest and also gives the OptiX denoiser. Falls back to CPU silently (e.g. in the cloud).
    """
    if prefer == "cpu":
        return "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
    except KeyError:
        return "CPU"
    for backend in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except (TypeError, AttributeError):
            continue
        gpus = [d for d in prefs.devices if d.type == backend]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == backend
            sc = bpy.context.scene
            sc.cycles.device = "GPU"
            # OpenImageDenoise runs on the GPU too; the OptiX denoiser fails to start on Modal's L40S workers
            sc.cycles.denoiser = "OPTIX" if backend == "OPTIX" and os.environ.get("DENOISER") == "OPTIX" \
                else "OPENIMAGEDENOISE"
            return backend
    return "CPU"


def setup_render(width=720, height=1280, samples=12, t_end: float = 10.0, motion_blur=True):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 1
    sc.cycles.transparent_max_bounces = 64 if STYLE in ("toon", "roblox") else 2   # too few = black where see-through layers stack
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, sec(t_end)
    sc.render.use_motion_blur = motion_blur
    sc.render.motion_blur_shutter = 0.22   # crisp cartoon motion; 0.5 smeared fast moves into blobs
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    if STYLE == "roblox":   # game engines show colours straight, without filmic desaturation
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.view_settings.exposure = -0.35
    sc.render.image_settings.file_format = "PNG"

"""Code-built blocky characters, world, actions and cameras for Blender (bpy).

Everything here is original geometry made from boxes: no game assets.
Coordinates: Z is up, characters face -Y (toward a camera placed at -Y) at rotation 0.
"""
from __future__ import annotations

import math
import random

import bpy
from mathutils import Vector

FPS = 24


def sec(t: float) -> int:
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- materials
_MATS: dict[str, bpy.types.Material] = {}


def mat(hex_color: str, rough: float = 0.6, emit: float = 0.0) -> bpy.types.Material:
    key = f"{hex_color}-{rough}-{emit}"
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    h = hex_color.lstrip("#")
    rgb = [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)]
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
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width = min(bevel, min(size) * 0.45)
        mod.segments = 3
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
        self.hips = empty(f"{key}_hips", self.root, (0, 0, 0.8))
        self.leg_l = box(f"{key}_leg_l", (0.36, 0.38, 0.8), c["pants"], self.hips, (-0.2 * w, 0, 0), "top")
        self.leg_r = box(f"{key}_leg_r", (0.36, 0.38, 0.8), c["pants"], self.hips, (0.2 * w, 0, 0), "top")
        for leg in (self.leg_l, self.leg_r):
            box(f"{leg.name}_shoe", (0.38, 0.46, 0.14), c["shoe"], leg, (0, -0.04, -0.75))
        self.torso = box(f"{key}_torso", (0.8 * w, 0.46, 0.9), c["shirt"], self.hips, (0, 0, 0), "bottom")
        self.neck = empty(f"{key}_neck", self.torso, (0, 0, 0.9))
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

    def idle(self, t0: float, t1: float, energy: float = 1.0):
        """Breathing bob + slight arm sway so nobody is ever a frozen statue."""
        t = t0
        while t <= t1:
            ph = (t - t0) * 2 * math.pi / 1.6
            # torso only: arms belong to poses, so idle never stomps on a gesture
            self.key(self.torso, "scale", sec(t), (1, 1, 1 + 0.015 * energy * math.sin(ph)))
            self.key(self.torso, "rotation_euler", sec(t), (0, 0.012 * energy * math.sin(ph * 0.5), 0.02 * energy * math.sin(ph * 0.5)))
            t += 0.4

    def talk(self, t0: float, t1: float, text: str, loud: bool = False):
        vow = "aeiouáéíóúâêôãõy"
        syl = max(1, sum(1 for i, ch in enumerate(text.lower()) if ch in vow and (i == 0 or text.lower()[i - 1] not in vow)))
        step = (t1 - t0) / syl
        for i in range(syl):
            ts = t0 + i * step
            self.key(self.mouth, "scale", sec(ts), (1, 1, 1))
            self.key(self.mouth, "scale", sec(ts + step * 0.45), (1.1 if loud else 1, 1, 3.2 if loud else 2.4))
        self.key(self.mouth, "scale", sec(t1), (1, 1, 1))
        # head nods on stressed beats
        n = max(1, int((t1 - t0) / 0.6))
        for i in range(n + 1):
            ts = t0 + i * (t1 - t0) / n
            self.key(self.neck, "rotation_euler", sec(ts), ((0.08 if i % 2 else -0.03) * (1.6 if loud else 1), 0, 0.03 * math.sin(i)))
        self.key(self.neck, "rotation_euler", sec(t1 + 0.2), (0, 0, 0))

    def pose(self, t: float, name: str, hold: float = 0.0, ease: float = 0.15):
        poses = {
            "rest": ((0, 0, -0.05), (0, 0, 0.05)),
            "arms_up": ((0, 0, -2.6), (0, 0, 2.6)),
            "present": ((-1.2, 0, -0.5), (-1.2, 0, 0.5)),       # both arms forward, showing something
            "point": ((0, 0, -0.05), (-1.5, 0, 0.1)),
            "shrug": ((0, 0, -0.9), (0, 0, 0.9)),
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

    def set_brows(self, t: float, mood: str):
        z = {"up": 0.7, "flat": 0.64, "down": 0.6}[mood]
        rz = {"up": 0.15, "flat": 0.0, "down": -0.25}[mood]
        for i, b in enumerate(self.brow_parts):
            s = -1 if i == 0 else 1
            self.key(b, "location", sec(t), b.location.copy())
            self.key(b, "location", sec(t + 0.1), (b.location.x, b.location.y, z))
            self.key(b, "rotation_euler", sec(t + 0.1), (0, s * rz, 0))

    def knocked_over(self, t: float, back: bool = True):
        """Cartoon fall: anticipation squash, then flat on the back with legs up."""
        r = self.root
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

    def hair_frazzle(self, t: float):
        for ob in bpy.data.objects:
            if ob.name.startswith(f"{self.name}_hair") or ob.name.startswith("pip_hair"):
                self.key(ob, "scale", sec(t), (1, 1, 1))
                self.key(ob, "scale", sec(t + 0.1), (1.2, 1.2, 1.8))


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

    def puff(self, t0: float, t1: float):
        """Trembling inflation: the 'uh-oh' beat."""
        n = int((t1 - t0) / 0.08)
        for i in range(n + 1):
            k = i / max(n, 1)
            s = 1 + 0.9 * k ** 1.6
            jitter = 0.06 * k * (1 if i % 2 else -1)
            self.body.scale = (s + jitter, s - jitter, s + jitter)
            self.body.keyframe_insert("scale", frame=sec(t0 + i * 0.08))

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
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.42, 0.66, 0.98, 1)
    bg.inputs["Strength"].default_value = 0.9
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
    sun.data.energy = 3.2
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


# ---------------------------------------------------------------- cameras
def shot(name: str, t0: float, t1: float, target, kind: str = "medium", side: float = 0.0,
         push: float = 0.15, height: float | None = None, focus=None):
    """One camera per shot; timeline markers cut between them.

    kind: close | medium | wide | reaction (snappy push-in on a deadpan face)
    side: -1..1 swings the camera around the subject for angle variety.
    """
    # vertical frames: the sensor fits the HEIGHT, so horizontal field of view is narrow. Lenses are wide on purpose.
    dist, lens, h = {"close": (3.0, 24, 2.15), "medium": (4.6, 20, 1.45), "wide": (5.6, 16, 1.9),
                     "reaction": (2.6, 26, 2.1)}[kind]
    if height is not None:
        h = height
    tgt = target if isinstance(target, Vector) else Vector(target)
    ang = side * 0.6
    pos0 = tgt + Vector((math.sin(ang) * dist, -math.cos(ang) * dist, 0))
    pos0.z = h
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    aim = tgt + Vector((0, 0, h * 0.25 if kind == "wide" else 0))
    aim.z = max(aim.z, tgt.z)

    def look(p):
        d = aim - p
        cam.location = p
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    look(pos0)
    cam.keyframe_insert("location", frame=sec(t0))
    cam.keyframe_insert("rotation_euler", frame=sec(t0))
    pos1 = pos0 + (aim - pos0).normalized() * (dist * push)
    look(pos1)
    cam.keyframe_insert("location", frame=sec(t1))
    cam.keyframe_insert("rotation_euler", frame=sec(t1))
    for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points:
            kp.interpolation = "SINE"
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


def setup_render(width=720, height=1280, samples=12, t_end: float = 10.0, motion_blur=True):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = width, height
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, sec(t_end)
    sc.render.use_motion_blur = motion_blur
    sc.render.motion_blur_shutter = 0.4
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"

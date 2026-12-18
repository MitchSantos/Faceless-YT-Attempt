"""CuboLab pilot: "Por que a outra fila sempre anda mais rápido?" (clay look, smooth 24 fps).

A small queue simulation drives blocky clay people through three checkouts, then through one shared line.
    python tools/explainer/fila.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 24] [--still N] [--labels-only]
Writes f_0001.png ... (24 fps) and labels.json for fila_overlay.py.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style_frames as sf  # noqa: E402

FPS = 24
T_STALL, T_WHY, T_SIM, T_FIX, T_RECAP, END = 3.0, 14.0, 22.0, 32.0, 43.5, 47.5
LAPSE = 6                     # time-lapse speed between T_SIM and T_FIX
DT = 1 / FPS
LANES = (-1.95, 0.0, 1.95)
STAND = 0.12                  # customers stand this far right of the lane centre
TILL_Y, GAP, EXIT_Y, AISLE_Y = -2.55, 0.85, -3.85, 3.0
SPEED = 2.4
SINGLE = [Vector((STAND, -1.25)), Vector((STAND, 2.75)), Vector((2.75, 2.75))]   # the shared line's path
SGAP = 0.68
N_RIGS = 34


def along(path, d):
    for a, b in zip(path, path[1:]):
        L = (b - a).length
        if d <= L:
            return a + (b - a) * (d / L)
        d -= L
    return path[-1].copy()


class Person:
    def __init__(self, pos, lane, service, problem=False, you=False, rival=False, route=None, t=0.0, pop=True):
        self.pos, self.lane, self.service, self.problem = Vector(pos), lane, service, problem
        self.you, self.rival = you, rival
        self.route = [Vector(r) for r in (route or [])]
        self.state, self.timer, self.t0 = "queue", 0.0, t
        self.scale = 0.0 if pop else 1.0
        self.moving, self.heading, self.rig, self.wait = False, Vector((0, -1)), None, 0.0


class Sim:
    def __init__(self, single, rng):
        self.single, self.rng, self.t = single, rng, 0.0
        self.till = [None, None, None]
        self.queue = [[]] if single else [[], [], []]
        self.people, self.done = [], []

    def service(self, problem_p=0.0):
        if self.rng.random() < problem_p:
            return self.rng.uniform(7, 11), True
        return self.rng.uniform(1.7, 2.5), False

    def slot(self, p):
        if self.single:
            return along(SINGLE, self.queue[0].index(p) * SGAP)
        return Vector((LANES[p.lane] + STAND, TILL_Y + (self.queue[p.lane].index(p) + 1) * GAP))

    def add(self, p, placed=False):
        q = self.queue[0] if self.single else self.queue[p.lane]
        q.append(p)
        self.people.append(p)
        if placed:
            p.pos = self.slot(p)
        return p

    def seat(self, p, lane):          # put someone straight at a till (initial state)
        p.lane, p.state, p.pos = lane, "till", Vector((LANES[lane] + STAND, TILL_Y))
        self.till[lane] = p
        self.people.append(p)

    def shortest(self):
        n = [len(q) + (self.till[i] is not None) for i, q in enumerate(self.queue)]
        m = min(n)
        return self.rng.choice([i for i, v in enumerate(n) if v == m]), m

    def step(self):
        self.t += DT
        for l in range(3):
            if self.till[l] is None:
                q = self.queue[0] if self.single else self.queue[l]
                # only someone who has reached the front may step up
                if q and not q[0].route and (q[0].pos - self.slot(q[0])).length < 0.5:
                    p = q.pop(0)
                    p.lane, p.state, self.till[l] = l, "till", p
        for p in list(self.people):
            if p.state == "out":
                p.scale -= DT / 0.2
                if p.scale <= 0:
                    self.people.remove(p)
                    self.done.append(p)
                continue
            p.scale = min(1.0, p.scale + DT / 0.25)
            p.wait += DT
            if p.route:
                tgt = p.route[0]
            elif p.state == "queue":
                tgt = self.slot(p)
            elif p.state == "till":
                tgt = Vector((LANES[p.lane] + STAND, TILL_Y))
            else:
                tgt = Vector((LANES[p.lane] + STAND, EXIT_Y))
            d = tgt - p.pos
            step = min(SPEED * DT, max(d.length * 0.3, 0.015))      # ease into the stop
            p.moving = d.length > 0.03
            if d.length <= step:
                p.pos = tgt.copy()
                if p.route:
                    p.route.pop(0)
                elif p.state == "till":
                    p.timer += DT
                    if p.timer >= p.service:
                        p.state, self.till[p.lane] = "exit", None
                elif p.state == "exit":
                    p.state = "out"
            else:
                p.pos += d.normalized() * step
                want = d.normalized()
                p.heading = (p.heading * 0.75 + want * 0.25).normalized() if (p.heading + want).length > 0.2 else want
            if not p.moving and p.state in ("queue", "till"):
                p.heading = (p.heading * 0.8 + Vector((0, -1)) * 0.2).normalized()


def simulate():
    """Returns one snapshot per animation frame: {'t', 'people': [...], 'stuck': [...], ...}."""
    rng = random.Random(11)
    frames = []
    free = list(range(2, N_RIGS))     # rig 0 = you, rig 1 = the one who arrived with you

    def rig(p):
        if p.you:
            p.rig = 0
        elif p.rival:
            p.rig = 1
        elif free:
            p.rig = free.pop(rng.randrange(len(free)))
        return p.rig is not None

    def snap(sim, t, you, rival, phase):
        for p in sim.done:
            if p.rig is not None and p.rig > 1:
                free.append(p.rig)
        sim.done.clear()
        frames.append({
            "t": round(t, 4), "phase": phase,
            "people": [dict(rig=p.rig, x=p.pos.x, y=p.pos.y, hx=p.heading.x, hy=p.heading.y, s=max(p.scale, 0.0),
                            moving=p.moving, wait=p.wait, state=p.state) for p in sim.people],
            "stuck": [bool(o and o.problem and o.timer > 0) for o in sim.till],
            "you_wait": you.wait if you in sim.people else None,
            "you_final": you.final if hasattr(you, "final") else None,
            "rival_here": rival in sim.people,
        })

    # --- part 1: three separate queues -------------------------------------------------------------------
    s = Sim(False, rng)
    for lane, n in ((0, 4), (2, 3)):
        p = Person((0, 0), lane, s.service()[0], pop=False)
        rig(p)
        s.seat(p, lane)
        p.timer = rng.uniform(0.2, 1.2)
        for _ in range(n):
            q = Person((0, 0), lane, s.service()[0], pop=False)
            rig(q)
            s.add(q, placed=True)
    a = Person((0, 0), 1, 1.0, pop=False)
    rig(a)
    s.seat(a, 1)
    for service, problem in ((12.4, True), (2.0, False)):
        q = Person((0, 0), 1, service, problem, pop=False)
        rig(q)
        s.add(q, placed=True)
    you = Person((STAND, 3.3), 1, 2.0, you=True, route=[(LANES[1] + STAND, AISLE_Y)])
    rival = Person((LANES[2] + STAND, 3.3), 2, 2.0, rival=True, route=[(LANES[2] + STAND, AISLE_Y)])
    for p in (you, rival):
        rig(p)
        s.add(p)
    next_arrival = 1.6
    f = 0
    while f * DT < T_FIX:
        t = f * DT
        lapse = t >= T_SIM
        for _ in range(LAPSE if lapse else 1):
            s.step()
            if s.t >= next_arrival:
                next_arrival = s.t + (rng.uniform(0.6, 0.85) if lapse else rng.uniform(0.85, 1.25))
                lane, n = s.shortest()
                if n < 6:
                    sv, pr = s.service(0.10 if lapse else 0.0)
                    x = rng.uniform(2.3, 2.8)
                    p = Person((x, 3.5), lane, sv, pr, route=[(x, AISLE_Y), (LANES[lane] + STAND, AISLE_Y)])
                    if rig(p):
                        s.add(p)
            if you not in s.people and not hasattr(you, "final"):
                you.final = you.wait
        snap(s, t, you, rival, "lapse" if lapse else "lanes")
        f += 1
    wait1 = you.final
    # --- part 2: one shared line -------------------------------------------------------------------------
    free[:] = list(range(2, N_RIGS))
    rng2 = random.Random(5)
    s = Sim(True, rng2)
    for lane in range(3):
        p = Person((0, 0), lane, (11.5 if lane == 1 else s.service()[0]), problem=(lane == 1), pop=False)
        rig(p)
        s.seat(p, lane)
        p.timer = 0.3 if lane == 1 else rng2.uniform(0.2, 1.5)
    for _ in range(5):
        q = Person((0, 0), 0, s.service()[0], pop=False)
        rig(q)
        s.add(q, placed=True)
    you = Person((3.0, 3.3), 0, 2.0, you=True, route=[(2.9, 2.75)])
    rival = Person((3.0, 3.75), 0, 2.0, rival=True, route=[(2.9, 2.75)])
    rig(you), rig(rival)
    s.add(you)
    pending, next_arrival = [(0.55, rival)], 2.0
    while f * DT < END:
        t = f * DT
        s.step()
        if pending and s.t >= pending[0][0]:
            s.add(pending.pop(0)[1])
        if s.t >= next_arrival:
            next_arrival = s.t + rng2.uniform(1.2, 1.7)
            if len(s.queue[0]) < 10:
                p = Person((3.0, 3.5), 0, s.service()[0], route=[(2.9, 2.75)])
                if rig(p):
                    s.add(p)
        if you not in s.people and not hasattr(you, "final"):
            you.final = you.wait
        snap(s, t, you, rival, "single")
        f += 1
    return frames, wait1, getattr(you, "final", None)


# ---------------------------------------------------------------------------------------------------------
def make_rig(i, rng, M):
    you, rival = i == 0, i == 1
    shirt = M["accent"] if you else (M["rival"] if rival else M["shirt"][rng.randrange(6)])
    skin = M["skin"][1 if you else rng.randrange(len(sf.SKIN))]
    hair = M["hair"][0 if you else rng.randrange(len(sf.HAIR))]
    pants = M["pants"][rng.randrange(3)]
    root = bpy.data.objects.new(f"rig{i}", None)
    bpy.context.collection.objects.link(root)
    b = sf.box
    parts = {
        "legL": b("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0.03),
        "legR": b("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0.03),
        "torso": b("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), shirt, 0.05),
        "armL": b("armL", (-0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0.03),
        "armR": b("armR", (0.235, 0, 0.47), (0.10, 0.14, 0.34), shirt, 0.03),
        "head": b("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0.09),
        "hair": b("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0.04),
        "eyeL": b("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.02, 0.12), M["eye"], 0.01),
        "eyeR": b("eyeR", (0.10, -0.202, 0.87), (0.075, 0.02, 0.12), M["eye"], 0.01),
    }
    if not you and not rival and rng.random() < 0.4:
        parts["basket"] = b("basket", (0.30, -0.12, 0.33), (0.20, 0.26, 0.15), M["basket"], 0.03)
    if you:
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.2, depth=0.32, location=(0, 0, 1.62),
                                        rotation=(math.pi, 0, math.pi / 4))
        parts["arrow"] = bpy.context.object
        parts["arrow"].data.materials.append(M["accent_glow"])
        bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.04, location=(0, 0, 0.0))
        parts["ring"] = bpy.context.object
        parts["ring"].data.materials.append(M["accent_glow"])
    for p in parts.values():
        p.parent = root
    root.scale = (0, 0, 0)
    return dict(root=root, parts=parts, size=1.12 if you else rng.uniform(0.94, 1.05), jitter=rng.uniform(-0.1, 0.1))


def lamp_mat():
    m = bpy.data.materials.new("lamp")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 2.2
    return m


WARM, RED = (1.0, 0.75, 0.35, 1), (1.0, 0.03, 0.02, 1)


def build():
    sf.S = S = sf.STYLES["B"]
    rng = random.Random(7)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mat, box = sf.mat, sf.box
    M = {
        "skin": [mat(f"skin{i}", c) for i, c in enumerate(sf.SKIN)],
        "hair": [mat(f"hair{i}", c) for i, c in enumerate(sf.HAIR)],
        "pants": [mat(f"pants{i}", c) for i, c in enumerate([(0.16, 0.20, 0.32), (0.22, 0.22, 0.24), (0.42, 0.36, 0.28)])],
        "shirt": [mat(f"shirt{i}", c) for i, c in enumerate(S["shirts"])],
        "eye": mat("eye", (0.02, 0.02, 0.025), 0.3, clay=0),
        "basket": mat("basket", (0.85, 0.2, 0.18)),
        "accent": mat("accent", S["accent"], emit=S["accent"], strength=0.3),
        "rival": mat("rival", (0.86, 0.16, 0.12)),
        "accent_glow": mat("accent_glow", S["accent"], emit=S["accent"], strength=1.8, clay=0),
        "red_glow": mat("red_glow", (1, 0.03, 0.02), emit=(1, 0.03, 0.02), strength=1.6, clay=0),
        "glow": mat("glow", S["glow"], emit=S["glow"], strength=S["glow_s"], clay=0),
        "floor": [mat("floorA", S["floor"][0]), mat("floorB", S["floor"][1])],
        "wall": mat("wall", S["wall"]), "trim": mat("trim", S["trim"]),
        "counter": mat("counter", S["counter"]), "belt": mat("belt", S["belt"], 0.6),
        "shelf": mat("shelf", S["shelf"]),
        "baseA": mat("baseA", S["base"][0]), "baseB": mat("baseB", S["base"][1]),
        "prod": [mat(f"prod{i}", c) for i, c in enumerate(S["shirts"])],
        "lamp": lamp_mat(),
    }
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.62))
    bpy.context.object.data.materials.append(sf.wood(S["table"]))
    W, D = 6.4, 8.6
    box("base", (0, 0, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (0, 0, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    nx, ny = 8, 11
    tw, td = W / nx, (D - 0.05) / ny
    for i in range(nx):
        for j in range(ny):
            box("tile", (-W / 2 + tw * (i + 0.5), -D / 2 + td * (j + 0.5), 0.0), (tw - 0.035, td - 0.035, 0.06),
                M["floor"][(i + j) % 2], 0.02)
    H = 2.0
    box("wallBack", (0, D / 2 - 0.09, H / 2), (W, 0.18, H), M["wall"], 0.04)
    box("wallLeft", (-W / 2 + 0.09, 0.6, H / 2), (0.18, D - 1.2, H), M["wall"], 0.04)
    box("trimBack", (0, D / 2 - 0.09, H + 0.05), (W + 0.1, 0.26, 0.12), M["trim"], 0.04)
    box("trimLeft", (-W / 2 + 0.09, 0.49, H + 0.05), (0.26, 7.18, 0.12), M["trim"], 0.04)
    box("signPlate", (-0.3, D / 2 - 0.21, 1.58), (3.3, 0.08, 0.58), M["trim"], 0.04)
    sf.text("MERCADO", (-0.3, D / 2 - 0.27, 1.58), 0.46, M["glow"])

    def shelf(cx, cy, along_x):
        size = (1.5, 0.42, 1.1) if along_x else (0.42, 1.5, 1.1)
        box("shelf", (cx, cy, 0.03 + size[2] / 2), size, M["shelf"], 0.04)
        for lvl in range(3):
            for k in range(5):
                c = M["prod"][rng.randrange(len(M["prod"]))]
                h = rng.uniform(0.14, 0.22)
                off, z = -0.56 + k * 0.28, 0.22 + lvl * 0.33 + h / 2
                if along_x:
                    box("prod", (cx + off, cy - 0.20, z), (0.20, 0.12, h), c, 0.025)
                else:
                    box("prod", (cx + 0.20, cy + off, z), (0.12, 0.20, h), c, 0.025)
    for cx in (-2.0, -0.35, 1.3):
        shelf(cx, D / 2 - 0.42, True)
    for cy in (0.6, 2.25):
        shelf(-W / 2 + 0.42, cy, False)
    box("doormat", (2.75, D / 2 - 0.75, 0.035), (0.8, 1.0, 0.03), M["wall"], 0.01)

    lamps, marks, cashiers = [], [], []
    cy = TILL_Y - 0.2
    for k, lx in enumerate(LANES):
        box("counter", (lx - 0.42, cy, 0.31), (0.62, 1.7, 0.56), M["counter"], 0.05)
        box("belt", (lx - 0.42, cy + 0.2, 0.60), (0.44, 1.1, 0.04), M["belt"], 0.015)
        box("till", (lx - 0.42, cy - 0.62, 0.74), (0.34, 0.26, 0.26), M["belt"], 0.04)
        box("pole", (lx - 0.66, cy - 0.62, 1.05), (0.05, 0.05, 0.95), M["trim"], 0.02)
        lamp = box("lamp", (lx - 0.66, cy - 0.62, 1.66), (0.38, 0.38, 0.30), M["lamp"], 0.06)
        lamp.color = WARM
        lamps.append(lamp)
        sf.text(str(k + 1), (lx - 0.66, cy - 0.62 - 0.195, 1.66), 0.22, M["eye"], extrude=0.008)
        for n in range(3):
            box("item", (lx - 0.42 + rng.uniform(-0.08, 0.08), cy + 0.6 - n * 0.3, 0.70), (0.15, 0.15, 0.16),
                M["prod"][rng.randrange(len(M["prod"]))], 0.025)
        q = sf.text("?", (lx - 0.2, cy - 0.3, 2.25), 0.75, M["red_glow"], rot=(math.radians(62), 0, math.radians(16)),
                    extrude=0.05)
        q.scale = (0, 0, 0)
        marks.append(q)
        sf.person(rng, (lx - 1.0, cy - 0.35, 0.03), M["shirt"][6], M, face=0.0)
    # posts and ropes of the shared line (hidden until part 2)
    posts = []
    for x in (STAND - 0.5, STAND + 0.5):
        for y in (-0.9, 0.3, 1.5, 2.2 if x > STAND else 3.25):
            posts.append(box("post", (x, y, 0.28), (0.09, 0.09, 0.5), M["trim"], 0.03))
            posts.append(box("knob", (x, y, 0.57), (0.14, 0.14, 0.1), M["accent"], 0.04))
        y1 = 2.2 if x > STAND else 3.25
        posts.append(box("rope", (x, (-0.9 + y1) / 2, 0.46), (0.035, y1 + 0.9, 0.035), M["accent"], 0.012))
    posts.append(box("rope", ((STAND + 0.5 + 3.1) / 2, 2.2, 0.46), (3.1 - STAND - 0.5, 0.035, 0.035), M["accent"], 0.012))
    posts.append(box("post", (3.0, 2.2, 0.28), (0.09, 0.09, 0.5), M["trim"], 0.03))
    posts.append(box("knob", (3.0, 2.2, 0.57), (0.14, 0.14, 0.1), M["accent"], 0.04))
    posts.append(box("rope", ((STAND - 0.5 + 2.2) / 2, 3.25, 0.46), (2.2 - STAND + 0.5, 0.035, 0.035), M["accent"], 0.012))
    posts.append(box("post", (2.2, 3.25, 0.28), (0.09, 0.09, 0.5), M["trim"], 0.03))
    posts.append(box("knob", (2.2, 3.25, 0.57), (0.14, 0.14, 0.1), M["accent"], 0.04))
    for o in posts:
        o["home"] = 1
    rigs = [make_rig(i, rng, M) for i in range(N_RIGS)]

    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*S["world"][0], 1)
    bg.inputs["Strength"].default_value = S["world"][1]
    sc.world = w
    en, col, pos, size = S["key"]
    d = bpy.data.lights.new("key", "AREA")
    d.energy, d.color, d.size = en, col, size
    o = bpy.data.objects.new("key", d)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector((0, 0, 0.5)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.cameras.new("cam")
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = 0.45
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = S["view"], S["look"], S["exposure"]
    return sc, dict(rigs=rigs, lamps=lamps, marks=marks, posts=posts, cam=co)


WIDE = (Vector((-0.3, -0.1, 0.4)), 66.0)


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def camera_at(t, you_xy):
    """(target, lens): wide, a push-in on you while you are stuck, wide again, then a slow push on the shared line."""
    close = (Vector((you_xy[0] - 0.25, you_xy[1] - 0.9, 0.7)), 118.0) if you_xy else WIDE
    if t < 5.0:
        k = 0.0
    elif t < T_WHY:
        k = smooth((t - 5.0) / 1.5) * (1 - smooth((t - (T_WHY - 1.4)) / 1.2))
    else:
        k = 0.0
    tgt = WIDE[0].lerp(close[0], k)
    lens = WIDE[1] + (close[1] - WIDE[1]) * k
    if t >= T_FIX:
        lens += 5.0 * smooth((t - T_FIX) / 10.0)
    return tgt, lens


def apply(sc, O, frames, i):
    """Pose everything for animation frame i (0-based)."""
    fr = frames[i]
    t = fr["t"]
    used = {}
    for p in fr["people"]:
        used[p["rig"]] = p
    you_xy = None
    for k, r in enumerate(O["rigs"]):
        root, parts = r["root"], r["parts"]
        p = used.get(k)
        if not p or p["s"] <= 0:
            root.scale = (0, 0, 0)
            continue
        s = r["size"] * (p["s"] * (1.15 if 0 < p["s"] < 1 else 1.0))
        cyc = math.sin(t * 2 * math.pi * 2.6)
        hop = 0.06 * abs(cyc) if p["moving"] else 0.0
        rot = math.atan2(p["hy"], p["hx"]) + math.pi / 2 + r["jitter"]
        annoyed = False
        if k == 0:
            you_xy = (p["x"], p["y"])
            if p["state"] == "queue" and not p["moving"] and p["wait"] > 4.5 and fr["phase"] == "lanes":
                annoyed = True
                rot += 0.55 * max(-1.0, min(1.0, 2.2 * math.sin(p["wait"] * 1.9)))   # glances at the other queues
                ph = p["wait"] % 1.3
                hop = 0.10 * math.sin(math.pi * ph / 0.28) if ph < 0.28 else 0.0
            parts["arrow"].location.z = 1.65 + 0.05 * math.sin(t * 5.0)
            parts["ring"].location.z = -hop / max(s, 0.01)
        root.location = (p["x"], p["y"], 0.03 + hop)
        root.rotation_euler.z = rot
        root.scale = (s, s, s)
        up = 0.06 if p["moving"] else 0.0
        parts["legL"].location.z = 0.15 + up * max(0.0, cyc)
        parts["legR"].location.z = 0.15 + up * max(0.0, -cyc)
        for e in ("eyeL", "eyeR"):
            parts[e].scale.z = 0.3 if annoyed else 1.0
    for l in range(3):
        stuck = fr["stuck"][l]
        O["lamps"][l].color = RED if (stuck and (fr["phase"] == "lapse" or (t * 2.0) % 1.0 < 0.5)) else WARM
        m = O["marks"][l]
        m.scale = (1, 1, 1) if stuck else (0, 0, 0)
        m.location.z = 2.28 + 0.06 * math.sin(t * 5.0)
    show = fr["phase"] == "single"
    for o in O["posts"]:
        o.scale = (1, 1, 1) if show else (0, 0, 0)
    tgt, lens = camera_at(t, you_xy if fr["phase"] == "lanes" else None)
    co = O["cam"]
    az, el, dist = math.radians(-76), math.radians(47), 31.0
    co.location = tgt + Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))) * dist
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    co.data.lens = lens
    focus = Vector((you_xy[0], you_xy[1], 0.6)) if (you_xy and lens > 70) else tgt
    co.data.dof.focus_distance = (focus - co.location).length
    bpy.context.view_layer.update()
    return you_xy


def labels(sc, O, frames, out, wait1, wait2):
    res = []
    cam = O["cam"]

    def proj(v):
        p = world_to_camera_view(sc, cam, Vector(v))
        return [round(p.x, 4), round(1 - p.y, 4)]
    for i, fr in enumerate(frames):
        apply(sc, O, frames, i)
        row = {"t": fr["t"], "phase": fr["phase"], "stuck": fr["stuck"], "you_wait": fr["you_wait"],
               "rival_here": fr["rival_here"], "lamps": [proj(l.matrix_world.translation + Vector((0, 0, 0.3))) for l in O["lamps"]]}
        for p in fr["people"]:
            if p["rig"] in (0, 1) and p["s"] > 0.5:
                row["you" if p["rig"] == 0 else "rival"] = proj((p["x"], p["y"], 1.9 if p["rig"] == 0 else 1.45))
        res.append(row)
    (out / "labels.json").write_text(json.dumps({"fps": FPS, "wait1": wait1, "wait2": wait2, "rows": res}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--frames", default=None)
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--still", type=int, default=None)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--labels-only", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    frames, wait1, wait2 = simulate()
    print(f"[fila] {len(frames)} frames; your wait: {wait1:.1f}s in separate queues, "
          f"{wait2 if wait2 is None else round(wait2, 1)}s in the shared line")
    sc, O = build()
    r = sc.render
    r.resolution_x, r.resolution_y = map(int, a.res.split("x"))
    r.resolution_percentage = 100
    if a.labels_only or (a.still is None and a.frames is None):
        labels(sc, O, frames, out, wait1, wait2)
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
                for d in prefs.devices:
                    d.use = True
                sc.cycles.device = "GPU"
                break
            except Exception:  # noqa: BLE001
                continue
    r.image_settings.file_format = "PNG"
    if a.still is not None:
        todo, name = [a.still], "still_{:04d}.png"
    else:
        f0, f1 = map(int, a.frames.split("-")) if a.frames else (1, len(frames))
        todo, name = range(f0, f1 + 1), "f_{:04d}.png"
    for f in todo:
        apply(sc, O, frames, f - 1)
        r.filepath = str(out / name.format(f))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()

"""'Por que o Roblox laga?' isometric explainer test (Blender, all procedural).

Players send messages (dots) down a track to a server. Each server handles CAP dots/s; extra dots queue up in
front of it, and the queue IS the lag (ping is computed from it). Beats:
  1  (0-5 s)    1 player, 1 server, ping low
  2  (5-11 s)   49 more players pop in, traffic x10, the queue grows, server goes red, ping climbs
  3  (11-19 s)  2 more servers rise (their tracks grow with them) + a splitter pad: queue drains, ping down
  4  (19-28 s)  camera moves to YOU at home: weak Wi-Fi, your messages float slowly to the router, some get lost
  5  (28-36 s)  a cable plugs you in: your messages fly, your ping drops
  6  (36-40 s)  wide shot for the recap card

  blender-python: python tools/explainer/lag.py OUT_DIR [--frames 1-384] [--res 720x1280] [--samples 16] [--still N]
Also writes OUT_DIR/labels.json (screen positions + values for the 2D overlay, per frame).
"""
from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

FPS = 24
END = 40.0
T_RUSH, T_FIX, T_WIFI, T_CABLE, T_RECAP = 5.0, 11.0, 19.0, 28.0, 36.0
SPEED = 3.2            # units/s along the track
SPACING = 0.24         # queue spacing
CAP = {1: 3.0, 2: 3.0, 3: 3.0}
CAP_SHARED = 9.0

CAM_YAW = math.radians(38)
R = Vector((math.cos(CAM_YAW), math.sin(CAM_YAW), 0))      # ground direction that reads as screen-right
U = Vector((-math.sin(CAM_YAW), math.cos(CAM_YAW), 0))     # ground direction that reads as screen-up (x0.53)


ISO = CAM_YAW + math.radians(45)                            # objects sit at 45 deg to the camera: two faces show
A = Vector((math.cos(ISO), math.sin(ISO), 0))
B = Vector((-math.sin(ISO), math.cos(ISO), 0))


def G(r, u):
    return r * R + u * U


def P(a, b):
    """A spot on the iso grid: every track runs along A or B, so corners are clean right angles."""
    return a * A + b * B


DOT_Z = 0.145           # dots ride on the track top
PLAZA = P(4.6, 5.4)
PLAZA_EXIT = P(2.64, 4.0)
TRUNK_CORNER = P(0.5, 4.0)
JUNCTION = P(0.5, 0.5)
MERGE = P(0.5, 1.75)    # where your router's line joins the main track
SERVERS = {1: P(0.5, -3.0), 2: P(4.0, 0.5), 3: P(-2.1, -2.1)}
BRANCH_CORNER = {3: P(-2.1, 0.5)}      # server 3's line turns once (keeps it out from in front of YOU)
HOME = P(-0.9, 2.9)
ROUTER = P(-0.25, 1.75)
CABLE_CORNER = P(-0.9, 1.75)
WIFI_PATH = [HOME, ROUTER, MERGE, JUNCTION]
CABLE_PATH = [HOME, CABLE_CORNER, ROUTER, MERGE, JUNCTION]

COL = {"dot": (0.25, 1.0, 0.75, 1), "late": (1.0, 0.35, 0.3, 1), "ok": (0.2, 1.0, 0.45, 1),
       "hot": (1.0, 0.1, 0.25, 1), "idle": (0.1, 0.13, 0.22, 1), "you": (1.0, 0.75, 0.2, 1),
       "lost": (1.0, 0.15, 0.2, 1)}


# ------------------------------------------------------------------------------------------------ simulation
def path(server: int) -> list[Vector]:
    s = SERVERS[server]
    mid = [BRANCH_CORNER[server]] if server in BRANCH_CORNER else []
    last = mid[0] if mid else JUNCTION
    entry = s + (last - s).normalized() * 0.72
    return [PLAZA_EXIT, TRUNK_CORNER, JUNCTION] + mid + [entry]


def plen(p):
    return sum((p[i + 1] - p[i]).length for i in range(len(p) - 1))


def along(p, d):
    for i in range(len(p) - 1):
        seg = (p[i + 1] - p[i]).length
        if d <= seg:
            return p[i].lerp(p[i + 1], d / seg if seg else 0)
        d -= seg
    return p[-1]


def spawn_times():
    ts, t = [], 0.3
    while t < END - 0.5:
        ts.append(t)
        t += 0.55 if t < T_RUSH else 1 / 7.0
    return ts


def simulate():
    """Per dot: list of (t, pos, colour key, visible). Per frame: queue lengths + server loads."""
    dt = 1 / FPS
    dots = [{"t0": t, "server": None, "d": 0.0, "state": "wait"} for t in spawn_times()]
    rr = 0
    credit = {k: 0.0 for k in SERVERS}
    frames = []
    n = int(END * FPS) + 1
    for f in range(n):
        t = f * dt
        active = [1] if t < T_FIX + 0.6 else [1, 2, 3]
        q = {k: [d for d in dots if d["server"] == k and d["state"] == "queue"] for k in SERVERS}
        served = {k: 0 for k in SERVERS}
        for k in active:                       # each server takes CAP dots/s off the front of its queue
            cap = CAP[k] if len(active) == 1 else CAP_SHARED   # sharing: each one has spare room again
            credit[k] = min(credit[k] + cap * dt, 1.0)
            while q[k] and credit[k] >= 1.0:
                d = q[k].pop(0)
                d["state"] = "gone"
                credit[k] -= 1.0
                served[k] += 1
        for d in dots:
            if d["state"] == "wait" and t >= d["t0"]:
                d["state"] = "move"
                d["server"] = active[rr % len(active)]
                rr += 1
            if d["state"] == "move":
                p = path(d["server"])
                stop = plen(p) - len(q[d["server"]]) * SPACING
                d["d"] = min(d["d"] + SPEED * dt, stop)
                if d["d"] >= stop - 1e-6:
                    d["state"] = "queue"
                    q[d["server"]].append(d)
        # queued dots sit in line behind the server entry
        pos = {}
        for k in SERVERS:
            p = path(k)
            for i, d in enumerate(q[k]):
                d["d"] = plen(p) - i * SPACING
        for i, d in enumerate(dots):
            if d["state"] in ("move", "queue"):
                late = d["state"] == "queue" and len(q[d["server"]]) > 3
                pos[i] = (along(path(d["server"]), d["d"]), "late" if late else "dot")
        frames.append({"t": t, "pos": pos, "queue": {k: len(q[k]) for k in SERVERS}, "active": active})
    you = simulate_you(frames)
    return dots, frames, you


def simulate_you(frames):
    """YOUR messages: home -> router (Wi-Fi, slow, some lost) -> junction -> a server. Adds pos + your ping."""
    rnd = random.Random(7)
    dt = 1 / FPS
    ts, t = [], T_WIFI + 0.8
    while t < T_RECAP - 0.4:
        ts.append(t)
        t += 0.42
    you = [{"t0": t0, "d": 0.0, "lost_at": (rnd.uniform(0.35, 0.8) if t0 < T_CABLE and rnd.random() < 0.4 else None),
            "server": 1 + i % 3, "state": "wait", "lost_f": 0} for i, t0 in enumerate(ts)]
    ping = 40.0
    for f, fr in enumerate(frames):
        t = fr["t"]
        fr["you"] = {}
        for i, d in enumerate(you):
            if d["state"] == "wait" and t >= d["t0"]:
                d["state"] = "move"
            if d["state"] == "move":
                p = (WIFI_PATH if d["t0"] < T_CABLE else CABLE_PATH) + [path(d["server"])[-1]]
                wifi_len = (p[1] - p[0]).length
                slow = d["t0"] < T_CABLE and d["d"] < wifi_len
                d["d"] += (0.75 if slow else SPEED) * dt
                if d["lost_at"] is not None and d["d"] >= d["lost_at"] * wifi_len:
                    d["state"] = "lost"
                elif d["d"] >= plen(p):
                    d["state"] = "gone"
                else:
                    pos = along(p, d["d"])
                    hop = 0.35 * math.sin(math.pi * min(d["d"] / wifi_len, 1)) if d["t0"] < T_CABLE and d["d"] < wifi_len else 0
                    fr["you"][i] = (pos, hop, "you")
            if d["state"] == "lost" and d["lost_f"] < 8:       # flashes red, then it's gone
                d["lost_f"] += 1
                p = WIFI_PATH + [path(d["server"])[-1]]
                fr["you"][i] = (along(p, d["d"]), 0.35 * math.sin(math.pi * d["lost_at"]), "lost")
        if t < T_WIFI:
            ping = 40 + fr["queue"][1] * 45
        elif t < T_CABLE:
            ping += (rnd.uniform(320, 720) - ping) * 0.25
        else:
            ping += (rnd.uniform(30, 42) - ping) * 0.2
        fr["your_ping"] = round(ping)
    return you


# ------------------------------------------------------------------------------------------------ scene
def mat(name, base=(0.05, 0.06, 0.08), rough=0.55, emit=None, strength=0.0, use_obj_color=False, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit or use_obj_color:
        b.inputs["Emission Strength"].default_value = strength
        if use_obj_color:
            oi = nt.nodes.new("ShaderNodeObjectInfo")
            nt.links.new(oi.outputs["Color"], b.inputs["Emission Color"])
            nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
        else:
            b.inputs["Emission Color"].default_value = (*emit, 1)
    return m


def box(name, loc, size, m, parent=None, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 2
    o.data.materials.append(m)
    if parent:
        o.parent = parent
    return o


def _perp(v):
    v = Vector((v.x, v.y, 0)).normalized()
    return Vector((-v.y, v.x, 0))


def _offset(pts, d):
    """The polyline moved sideways by d, with mitred corners (exact for the 90 deg corners we use)."""
    out = []
    for i, p in enumerate(pts):
        if i == 0:
            n = _perp(pts[1] - pts[0])
        elif i == len(pts) - 1:
            n = _perp(pts[-1] - pts[-2])
        else:
            n0, n1 = _perp(p - pts[i - 1]), _perp(pts[i + 1] - p)
            n = (n0 + n1).normalized()
            n = n / max(n.dot(n0), 0.2)
        out.append(p + n * d)
    return out


def _ribbon(name, pts, half, z0, z1, m, off=0.0):
    """A solid strip of width 2*half along pts (left/right walls, top, end caps)."""
    L, Rr = _offset(pts, off + half), _offset(pts, off - half)
    verts, faces = [], []
    for l, r in zip(L, Rr):
        verts += [(l.x, l.y, z1), (r.x, r.y, z1), (l.x, l.y, z0), (r.x, r.y, z0)]
    for i in range(len(pts) - 1):
        a, b = 4 * i, 4 * (i + 1)
        faces += [(a, a + 1, b + 1, b), (a + 2, a, b, b + 2), (a + 1, a + 3, b + 3, b + 1)]
    n = 4 * (len(pts) - 1)
    faces += [(0, 2, 3, 1), (n, n + 1, n + 3, n + 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


TRACK_W = 0.5


def track(pts, m_top, m_rail, grow_at=None, grow_s=0.35, w=TRACK_W, ext0=0.0, ext1=0.0, rails=True):
    """A raised track with glowing edge rails along a grid polyline. A two-point track can grow out of its start."""
    pts = [Vector((p.x, p.y, 0)) for p in pts]
    pts[0] = pts[0] - (pts[1] - pts[0]).normalized() * ext0
    pts[-1] = pts[-1] + (pts[-1] - pts[-2]).normalized() * ext1
    root = bpy.data.objects.new("track", None)
    bpy.context.collection.objects.link(root)
    if len(pts) == 2:                    # local frame along the segment so scale.x grows it
        v = pts[1] - pts[0]
        root.location = pts[0]
        root.rotation_euler.z = math.atan2(v.y, v.x)
        local = [Vector((0, 0, 0)), Vector((v.length, 0, 0))]
    else:
        local = pts
    parts = [_ribbon("track_top", local, w / 2, -0.03, 0.05, m_top)]
    if rails:
        for side in (-1, 1):
            parts.append(_ribbon("rail", local, 0.025, 0.05, 0.075, m_rail, off=side * (w / 2 - 0.03)))
    for o in parts:
        o.parent = root
    if grow_at is not None:
        f0 = int(grow_at * FPS) + 1
        for f, sx in ((f0 - 1, 0.0), (f0, 0.0), (f0 + int(grow_s * FPS), 1.0)):
            root.scale = (max(sx, 0.001), 1.0 if sx else 0.001, 1.0 if sx else 0.001)
            root.keyframe_insert("scale", frame=f)
    return root


def plate(loc, size, m_base, m_edge, appear_at=None):
    """The glowing tile an object stands on (servers, router), like the plaza."""
    root = bpy.data.objects.new("plate", None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler.z = ISO
    box("plate_edge", (0, 0, -0.06), (size[0] + 0.12, size[1] + 0.12, 0.12), m_edge, root, 0.03)
    box("plate_top", (0, 0, 0.0), (size[0], size[1], 0.06), m_base, root, 0.015)
    if appear_at is not None:
        pop_in(root, appear_at, 1.1)
    return root


def tile_floor(center, n, size, m_tile, m_line):
    root = bpy.data.objects.new("plaza", None)
    bpy.context.collection.objects.link(root)
    b = box("plaza_base", (center.x, center.y, -0.12), (n * size + 0.2, n * size + 0.2, 0.24), m_line, bevel=0.05)
    b.rotation_euler.z = ISO
    for i in range(n):
        for j in range(n):
            q = center + A * (i - (n - 1) / 2) * size + B * (j - (n - 1) / 2) * size
            t = box("tile", (q.x, q.y, 0.01), (size * 0.92, size * 0.92, 0.04), m_tile, bevel=0.01)
            t.rotation_euler.z = ISO
    return root


def player(i, loc, colour, m_body, m_eye):
    root = bpy.data.objects.new(f"player_{i}", None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    box("legs", (0, 0, 0.07), (0.16, 0.1, 0.14), m_eye, root, 0.01)
    body = box("body", (0, 0, 0.22), (0.22, 0.13, 0.17), m_body, root, 0.015)
    head = box("head", (0, 0, 0.42), (0.24, 0.22, 0.22), m_body, root, 0.03)
    for x in (-0.05, 0.05):
        box("eye", (x, -0.112, 0.44), (0.035, 0.01, 0.05), m_eye, root, 0)
    for o in (body, head):
        o.color = colour
    root.rotation_euler.z = CAM_YAW + math.radians(25 + random.uniform(-15, 15))   # facing the camera
    return root


def server(k, loc, m_case, m_slot, m_light):
    root = bpy.data.objects.new(f"server_{k}", None)
    bpy.context.collection.objects.link(root)
    root.location = loc
    root.rotation_euler.z = ISO
    box("case", (0, 0, 0.85), (1.15, 1.15, 1.7), m_case, root, 0.06)
    for z in (0.3, 0.55, 0.8, 1.05, 1.3):
        s = box("slot", (0, 0, z), (0.02, 0.85, 0.06), m_slot, root, 0)
        s.location = (-0.585, 0, z)
    light = box("status", (0, 0, 1.73), (1.0, 1.0, 0.04), m_light, root, 0.02)
    bpy.ops.object.text_add(location=(0, -0.585, 0.85))
    txt = bpy.context.object
    txt.data.body = str(k)
    txt.data.size = 0.8
    txt.data.extrude = 0.01
    txt.data.align_x, txt.data.align_y = "CENTER", "CENTER"
    txt.rotation_euler = (math.radians(90), 0, 0)
    txt.data.materials.append(m_slot)
    txt.parent = root
    return root, light


def fcurves(o):
    """F-curves of an object's action (Blender 4.4+ keeps them per slot in a channelbag)."""
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    if hasattr(ad.action, "fcurves"):
        return list(ad.action.fcurves)
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(cb.fcurves) if cb else []


def pop_in(o, t, overshoot=1.2):
    f0 = int(t * FPS) + 1
    for f, s in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, overshoot), (f0 + 8, 1.0)):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=f)


ROUTER_BARS = []
CABLE = []
M_RAIL = []


def build_home(m_track, m_tile, m_line, m_obj, m_eye, m_case, m_glow):
    """YOU at home + your router; it all appears at T_WIFI."""
    root = bpy.data.objects.new("home", None)
    bpy.context.collection.objects.link(root)
    root.location = HOME
    base = box("home_base", (0, 0, -0.08), (1.3, 1.3, 0.16), m_line, root, 0.04)
    base.rotation_euler.z = ISO
    tile = box("home_tile", (0, 0, 0.01), (1.12, 1.12, 0.04), m_tile, root, 0.01)
    tile.rotation_euler.z = ISO
    you = player("you", Vector((0, 0, 0.03)), (1.0, 0.72, 0.2, 1), m_obj, m_eye)
    you.parent = root
    you.location = (0, 0, 0.03)
    you.scale = (1.5, 1.5, 1.5)
    pop_in(root, T_WIFI)
    r = bpy.data.objects.new("router", None)
    bpy.context.collection.objects.link(r)
    r.location = ROUTER
    r.rotation_euler.z = ISO
    box("router_body", (0, 0, 0.14), (0.7, 0.45, 0.2), m_case, r, 0.04)
    for x in (-0.22, 0.22):
        box("antenna", (x, 0.12, 0.42), (0.05, 0.05, 0.4), m_case, r, 0.01)
    for i in range(3):
        bar = box(f"bar_{i}", (-0.18 + i * 0.18, -0.05, 0.3 + i * 0.05), (0.12, 0.12, 0.12 + i * 0.1), m_glow, r, 0.01)
        ROUTER_BARS.append(bar)
    pop_in(r, T_WIFI + 0.25)
    plate(ROUTER, (0.95, 0.75), m_tile, m_line, appear_at=T_WIFI + 0.2)
    track([ROUTER, MERGE - A * (TRACK_W / 2 - 0.01)], m_track, M_RAIL[0], grow_at=T_WIFI + 0.45)
    m_cable = mat("cable", (0.2, 0.5, 0.3), 0.3, emit=(0.25, 1.0, 0.5), strength=2.5)
    CABLE.append(track([HOME, CABLE_CORNER], m_cable, m_cable, grow_at=T_CABLE, grow_s=0.3, w=0.1, rails=False, ext1=0.05))
    CABLE.append(track([CABLE_CORNER, ROUTER], m_cable, m_cable, grow_at=T_CABLE + 0.3, grow_s=0.25, w=0.1, rails=False))


def build(frames, dots, you_dots):
    random.seed(4)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.014, 0.024, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    m_floor = mat("floor", (0.018, 0.02, 0.03), 0.8)
    m_tile = mat("tile", (0.07, 0.08, 0.11), 0.6)
    m_line = mat("line", (0.04, 0.05, 0.07), 0.5, emit=(0.25, 0.45, 0.9), strength=0.6)
    m_track = mat("track", (0.075, 0.08, 0.115), 0.7)
    M_RAIL.append(mat("rail", (0.05, 0.08, 0.15), 0.4, emit=(0.3, 0.55, 1.0), strength=1.4))
    m_case = mat("case", (0.16, 0.17, 0.2), 0.35, metal=0.3)
    m_slot = mat("slot", (0.1, 0.12, 0.15), 0.4, emit=(0.4, 0.8, 1.0), strength=2.0)
    m_obj = mat("objcol", (1, 1, 1), 0.5, use_obj_color=True, strength=0.0)
    m_glow = mat("glow", (1, 1, 1), 0.3, use_obj_color=True, strength=2.2)
    m_eye = mat("eye", (0.01, 0.01, 0.01), 0.3)
    m_pad = mat("pad", (0.12, 0.06, 0.25), 0.4, emit=(0.55, 0.3, 1.0), strength=1.5)

    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.25))
    bpy.context.object.data.materials.append(m_floor)
    tile_floor(PLAZA, 6, 0.62, m_tile, m_line)
    p1 = path(1)
    track([PLAZA_EXIT, TRUNK_CORNER, JUNCTION, SERVERS[1]], m_track, M_RAIL[0], ext0=0.2)
    track([JUNCTION, SERVERS[2]], m_track, M_RAIL[0], grow_at=T_FIX - 0.1, grow_s=0.4)   # branches grow out
    track([JUNCTION, BRANCH_CORNER[3]], m_track, M_RAIL[0], grow_at=T_FIX - 0.1, grow_s=0.25, ext1=TRACK_W / 2)
    c3 = BRANCH_CORNER[3]
    track([c3 + (SERVERS[3] - c3).normalized() * TRACK_W / 2, SERVERS[3]], m_track, M_RAIL[0], grow_at=T_FIX + 0.15, grow_s=0.3)
    for k, loc in SERVERS.items():
        plate(loc, (1.45, 1.45), m_tile, m_line, appear_at=None if k == 1 else T_FIX)
    build_home(m_track, m_tile, m_line, m_obj, m_eye, m_case, m_glow)

    # players: 1 from the start, 49 pop in during the rush
    cols = [(1, .45, .2, 1), (.3, .7, 1, 1), (1, .8, .2, 1), (.6, .4, 1, 1), (.3, .9, .5, 1), (1, .4, .7, 1)]
    spots = [(i, j) for i in range(7) for j in range(7)]
    random.shuffle(spots)
    for n in range(50):
        if n == 0:
            loc = PLAZA + Vector((0.0, 0.0, 0.03))
        else:
            i, j = spots[n - 1]
            if (i, j) == (3, 3):
                i = 6 if j < 6 else 0
            loc = PLAZA + A * ((i - 3) * 0.5 + random.uniform(-.06, .06)) + B * ((j - 3) * 0.5 + random.uniform(-.06, .06))
            loc.z = 0.03
        p = player(n, loc, cols[n % len(cols)], m_obj, m_eye)
        t_in = 0.0 if n == 0 else T_RUSH + 0.15 + (n - 1) * 0.045
        f_in = int(t_in * FPS) + 1
        for f, s in ((f_in - 1, 0.001), (f_in, 0.001), (f_in + 3, 1.25), (f_in + 6, 1.0)):
            p.scale = (s, s, s)
            p.keyframe_insert("scale", frame=max(f, 0))

    # servers: 1 from the start; 2 and 3 rise out of the floor at T_FIX
    lights = {}
    for k, loc in SERVERS.items():
        root, light = server(k, loc, m_case, m_slot, m_glow)
        lights[k] = light
        if k != 1:
            f0 = int(T_FIX * FPS) + 1 + (k - 2) * 4
            for f, z in ((f0 - 1, -2.2), (f0 + 10, 0.12), (f0 + 14, 0.0)):
                root.location.z = z
                root.keyframe_insert("location", index=2, frame=f)
    # splitter pad at the junction
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.06, vertices=48, location=(JUNCTION.x, JUNCTION.y, 0.085))
    pad = bpy.context.object
    pad.data.materials.append(m_pad)
    bpy.ops.mesh.primitive_cone_add(radius1=0.22, depth=0.06, vertices=3, location=(0, 0, 0.07))
    arrow = bpy.context.object
    arrow.data.materials.append(m_glow)
    arrow.color = (1, 1, 1, 1)
    arrow.parent = pad
    fp = int(T_FIX * FPS) + 1
    for f, s in ((fp - 1, 0.001), (fp + 4, 1.2), (fp + 8, 1.0)):
        pad.scale = (s, s, s)
        pad.keyframe_insert("scale", frame=f)

    # router bars: one red bar on Wi-Fi, all green on the cable
    for f, cols in ((1, ("idle",) * 3), (int(T_WIFI * FPS), ("lost", "idle", "idle")),
                    (int(T_CABLE * FPS) + 10, ("ok", "ok", "ok"))):
        for bar, c in zip(ROUTER_BARS, cols):
            bar.color = COL[c]
            bar.keyframe_insert("color", frame=f)
    for bar in ROUTER_BARS:
        for fc in fcurves(bar):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"

    # status lights + arrow direction follow the simulation
    for f, fr in enumerate(frames, start=1):
        if f % 2 and f != 1:
            continue
        for k, light in lights.items():
            ql = fr["queue"][k]
            on = k in fr["active"]
            c = COL["idle"] if not on else (COL["hot"] if ql > 3 else COL["ok"])
            light.color = c
            light.keyframe_insert("color", frame=f)
        if fr["t"] >= T_FIX and f % 6 == 0:
            arrow.rotation_euler.z = math.atan2(*(BRANCH_CORNER.get(1 + (f // 6) % 3, SERVERS[1 + (f // 6) % 3]) - JUNCTION).yx) - math.pi / 2
            arrow.keyframe_insert("rotation_euler", index=2, frame=f)

    # dots
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, segments=12, ring_count=8)
    proto = bpy.context.object
    proto.data.materials.append(m_glow)
    proto.hide_render = True
    proto.location = (0, 0, -50)
    jobs = [("pos", i) for i in range(len(dots))] + [("you", i) for i in range(len(you_dots))]
    for key, i in jobs:
        o = bpy.data.objects.new(f"dot_{key}_{i}", proto.data)
        bpy.context.collection.objects.link(o)
        was = False
        for f, fr in enumerate(frames, start=1):
            vis = i in fr[key]
            if vis:
                if key == "pos":
                    p, ck = fr["pos"][i]
                    hop = 0
                else:
                    p, hop, ck = fr["you"][i]
                o.location = (p.x, p.y, DOT_Z + hop)
                o.color = COL[ck]
                o.scale = (1, 1, 1)
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("color", frame=f)
                o.keyframe_insert("scale", frame=f)
            elif was:
                o.scale = (0.001, 0.001, 0.001)
                o.keyframe_insert("scale", frame=f)
            was = vis
        if not o.animation_data:
            continue
        # constant interpolation for colour/scale, linear for moves
        for fc in fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR" if fc.data_path == "location" else "CONSTANT"
        first = next(fi for fi, fr in enumerate(frames, start=1) if i in fr[key])
        o.scale = (0.001, 0.001, 0.001)
        o.keyframe_insert("scale", frame=first - 1)

    # lights + camera (orthographic, isometric)
    bpy.ops.object.light_add(type="AREA", location=(2, -2, 9))
    L = bpy.context.object
    L.data.energy, L.data.size = 900, 12
    L.data.color = (0.75, 0.82, 1.0)
    bpy.ops.object.light_add(type="AREA", location=(-6, 4, 3))
    L2 = bpy.context.object
    L2.data.energy, L2.data.size = 250, 6
    L2.data.color = (0.9, 0.4, 1.0)
    L2.rotation_euler = (math.radians(70), 0, math.radians(-120))
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 14.0
    cam.rotation_euler = (math.radians(58), 0, CAM_YAW)
    back = cam.rotation_euler.to_matrix() @ Vector((0, 0, 30))
    wide, wide_s = G(0.0, 3.6) + Vector((0, 0, 0.4)), 12.8
    close, close_s = (HOME + ROUTER) / 2 + U * 0.5 + Vector((0, 0, 0.4)), 6.0
    for t, tgt, s in ((0, wide, wide_s), (T_WIFI - 0.5, wide, wide_s), (T_WIFI + 0.7, close, close_s),
                      (T_RECAP - 0.6, close, close_s), (T_RECAP + 0.4, wide, wide_s)):
        cam.location = tgt + back
        cam.data.ortho_scale = s
        f = int(t * FPS) + 1
        cam.keyframe_insert("location", frame=f)
        cam.data.keyframe_insert("ortho_scale", frame=f)
    cam.data.clip_end = 100
    cam.data.shift_y = 0.06     # leave the top quarter for the title + counters
    sc.camera = cam
    return sc, cam, lights


def labels(sc, cam, frames, lights, out):
    res = []
    for f, fr in enumerate(frames, start=1):
        sc.frame_set(f)
        row = {"t": round(fr["t"], 3), "queue": fr["queue"], "active": fr["active"], "servers": {}}
        for k, light in lights.items():
            if k not in fr["active"]:
                continue
            p = world_to_camera_view(sc, cam, light.matrix_world.translation + Vector((0, 0, 0.55)))
            row["servers"][k] = [round(p.x, 4), round(1 - p.y, 4)]
        p = world_to_camera_view(sc, cam, PLAZA + Vector((0, 0, 1.0)))
        row["plaza"] = [round(p.x, 4), round(1 - p.y, 4)]
        row["your_ping"] = fr["your_ping"]
        if fr["t"] >= T_WIFI + 0.3:
            p = world_to_camera_view(sc, cam, HOME + Vector((0, 0, 1.15)))
            row["you"] = [round(p.x, 4), round(1 - p.y, 4)]
            p = world_to_camera_view(sc, cam, ROUTER + Vector((0, 0, 0.95)))
            row["router"] = [round(p.x, 4), round(1 - p.y, 4)]
        row["lost"] = [[round(q.x, 4), round(1 - q.y, 4)] for q in
                       (world_to_camera_view(sc, cam, pp + Vector((0, 0, DOT_Z + h))) for pp, h, c in fr["you"].values() if c == "lost")]
        res.append(row)
    (out / "labels.json").write_text(json.dumps(res))


def main():
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--frames", default=None)
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--still", type=int, default=None)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--labels-only", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    dots, frames, you = simulate()
    sc, cam, lights = build(frames, dots, you)
    w, h = map(int, a.res.split("x"))
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100   # before labels: projection needs the aspect
    labels(sc, cam, frames, lights, out)
    if a.labels_only:
        return
    r.engine = "CYCLES"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
    r.use_persistent_data = True
    sc.cycles.max_bounces = 4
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
    if a.still:
        sc.frame_set(a.still)
        r.filepath = str(out / f"still_{a.still:04d}.png")
        bpy.ops.render.render(write_still=True)
        return
    f0, f1 = (map(int, a.frames.split("-")) if a.frames else (1, len(frames)))
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        r.filepath = str(out / f"f_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"[lag] {sum(1 for d in dots)} dots, max queue {max(fr['queue'][1] for fr in frames)}")


if __name__ == "__main__":
    main()

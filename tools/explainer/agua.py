"""CuboLab: "Quanta água existe na Terra?" (clay globe on a stand; all its water gathered into one ball).

Figures (US Geological Survey, rounded): water covers about 71% of the surface, the oceans are on average about
3.7 km deep on a planet 12,742 km wide. All the water (about 1.386 billion km3) makes a ball about 1,385 km across,
the liquid fresh water one of about 273 km, the water of lakes and rivers one of about 56 km. The three balls are
modelled at their true size against the dry globe (the sea itself is painted on: at this scale it would be a
thousandth of a unit thick).
Beats: hook (the dry globe and the ball), rewind (the water spreads back), a slow turn (71%), the plug is pulled
and the sea retreats into the ball, close-up (1,385 km), the fresh-water ball buds off (273 km), then the speck
(56 km), and back out to the whole model, where the speck cannot even be seen.
    python tools/explainer/agua.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402
from mathutils import Quaternion  # noqa: E402  (available once kit has imported bpy)

V = kit.Vector
END = 45.0
N = int(END * FPS)
T_REW, T_FULL, T_SPIN0, T_SPIN1, T_PLUG, T_BALL = 2.6, 4.1, 4.3, 9.9, 11.2, 17.0
T_F0, T_F1, T_S0, T_S1, T_ANS, T_OUT0, T_OUT1, T_CHEER, T_CARD = 24.8, 26.8, 29.9, 31.7, 33.6, 35.6, 37.6, 38.3, 40.0
GY, GZ = 0.5, 2.9                          # globe centre
RE = 1.66                                  # the dry globe: 12,742 km across
KM = 2 * RE / 12742.0                      # model units per km
R1, R2, R3 = 1385 * KM / 2, 273 * KM / 2, 56 * KM / 2      # the three balls, true relative size
LAT = math.radians(20)                     # the gathering point faces the camera
D = V((0.0, -math.cos(LAT), math.sin(LAT)))
EAST = V((1.0, 0.0, 0.0))
A2 = (R1 + R2 + 0.085) / RE                # where the fresh-water ball rests (angle east of the big one)
A3 = A2 + (R2 + R3 + 0.036) / RE           # and the speck
SINK = 0.9                                 # balls are pressed a little into the clay
YOU = (-1.95, -1.2)
PLUG_REST = V((1.55, -1.45, 0.115))
U_REST = 1.6


def gather(t):
    """Progress of the gathering (0 = wet planet, 1 = everything in the ball). The hook starts at the end."""
    if t < T_REW:
        return 1.0
    if t < T_PLUG:
        return 1.0 - kit.ramp(t, T_REW, T_FULL)
    return kit.ramp(t, T_PLUG + 0.15, T_BALL)


def shore(x):
    """Cosine of the shore's angle from the gathering point (-1.15 = sea everywhere, 1.1 = all gone).
    The camera faces the gathering point, so the far half is run through quickly; from the edge of the disc
    inwards the shore closes at a steady pace on screen (its radius, the sine, falls linearly)."""
    if x < 0.1:
        return -1.15 + 11.5 * x
    v = (x - 0.1) / 0.9
    return math.sqrt(max(0.0, 1 - (1 - v) ** 2)) + 0.1 * v ** 6


def theta(t):
    """The slow turn that shows the oceans (one whole turn, eased both ends)."""
    return 2 * math.pi * kit.ramp(t, T_SPIN0, T_SPIN1)


def plug_time(t):
    """Seconds since the plug popped out (0 = plug in place)."""
    if t < T_REW + 0.3:
        return U_REST
    if t < T_PLUG:
        return U_REST * (1 - kit.ramp(t, T_REW + 0.3, T_FULL))
    return t - T_PLUG


def _dir(a):
    """Unit vector (globe-local) at angle a east of the gathering point."""
    return D * math.cos(a) + EAST * math.sin(a)


def _world(p, th=0.0):
    c, s = math.cos(th), math.sin(th)
    return V((c * p.x - s * p.y, GY + s * p.x + c * p.y, GZ + p.z))


def _on_globe(lon, lat, r):
    return V((math.sin(lon) * math.cos(lat) * r, -math.cos(lon) * math.cos(lat) * r, math.sin(lat) * r))


def _blend(a, b, k):
    """Zoom from camera a to camera b, (target, lens): the lens moves in log space and the target follows the
    frame width, so the move reads as one push-in on a fixed point."""
    (ta, la), (tb, lb) = a, b
    if k <= 0:
        return a
    if k >= 1:
        return b
    lens = math.exp(kit.lerp(math.log(la), math.log(lb), k))
    kk = k if abs(la - lb) < 1e-6 else (1 / lens - 1 / la) / (1 / lb - 1 / la)
    return ta.lerp(tb, kk), lens


def _globe_mat(dry, wet):
    """Clay globe whose sea is a cap around the gathering point: wet where dot(direction, D) > the 'shore' value
    (set per frame), with a slightly wobbly, hand-made edge."""
    m = mat("globe", dry)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    tc = next(n for n in N if n.type == "TEX_COORD")
    noise = next(n for n in N if n.type == "TEX_NOISE")
    clay_mix = next(n for n in N if n.type == "MIX")
    bsdf = N["Principled BSDF"]
    norm = N.new("ShaderNodeVectorMath")
    norm.operation = "NORMALIZE"
    L.new(tc.outputs["Object"], norm.inputs[0])
    dot = N.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    L.new(norm.outputs["Vector"], dot.inputs[0])
    dot.inputs[1].default_value = tuple(D)
    shore_node = N.new("ShaderNodeValue")
    wob = N.new("ShaderNodeMath")                  # dot + 0.12 * noise
    wob.operation = "MULTIPLY_ADD"
    L.new(noise.outputs["Fac"], wob.inputs[0])
    wob.inputs[1].default_value = 0.12
    L.new(dot.outputs["Value"], wob.inputs[2])
    sub = N.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    L.new(wob.outputs[0], sub.inputs[0])
    L.new(shore_node.outputs[0], sub.inputs[1])
    edge = N.new("ShaderNodeMath")                 # a crisp but anti-aliased edge
    edge.operation = "MULTIPLY_ADD"
    edge.use_clamp = True
    L.new(sub.outputs[0], edge.inputs[0])
    edge.inputs[1].default_value = 90.0
    edge.inputs[2].default_value = -4.9            # centres the edge on the noise's mean (0.5 * 0.12 * 90 = 5.4)
    col = N.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs["A"].default_value = (*dry, 1)
    col.inputs["B"].default_value = (*wet, 1)
    L.new(edge.outputs[0], col.inputs["Factor"])
    L.new(col.outputs["Result"], clay_mix.inputs["A"])
    rough = N.new("ShaderNodeMath")                # the sea is a little smoother than the dry clay
    rough.operation = "MULTIPLY_ADD"
    L.new(edge.outputs[0], rough.inputs[0])
    rough.inputs[1].default_value = -0.33
    rough.inputs[2].default_value = 0.85
    L.new(rough.outputs[0], bsdf.inputs["Roughness"])
    return m, shore_node


def build():
    rng = random.Random(23)
    sc, M = kit.start("B")
    kit.slab(M, 6.6, 4.6, top=M["floor"][0])
    box("backwall", (0, 5.0, 12), (90, 0.4, 44), mat("backwall", (0.31, 0.24, 0.25)), 0.0)
    # ---- the stand
    kit.cyl("foot", (0, GY, 0.13), 1.0, 0.2, M["baseA"], 48)
    kit.cyl("column", (0, GY, 0.72), 0.25, 1.04, M["baseA"], 24)
    kit.cyl("cup", (0, GY, GZ - RE + 0.0), 0.6, 0.2, M["baseB"], 32)
    # ---- the dry globe, its continents and ice (the sea is in the globe's material)
    gm, shore_node = _globe_mat((0.47, 0.30, 0.175), (0.07, 0.36, 0.60))
    globe = kit.ball("globe", (0, GY, GZ), RE, gm, 128)
    land = [mat("land0", (0.36, 0.54, 0.27)), mat("land1", (0.50, 0.57, 0.27)), mat("land2", (0.74, 0.64, 0.38))]
    bits = []
    conts = [(-0.95, 0.30, 5), (1.30, 0.50, 5), (0.30, -0.85, 4), (2.3, -0.2, 4), (3.3, 0.35, 6), (4.3, -0.4, 4),
             (4.9, 0.6, 3)]
    for ci, (lon, lat, n) in enumerate(conts):
        for k in range(n):
            lo = lon + (rng.uniform(-0.28, 0.28) if k else 0.0)
            la = lat + (rng.uniform(-0.28, 0.28) if k else 0.0)
            p = _on_globe(lo, la, RE - 0.05)
            a, b = rng.uniform(0.27, 0.42), rng.uniform(0.25, 0.39)
            o = kit.ball("land", p, 1.0, land[(ci + (k == 2)) % 3], 24)
            o.scale = (a, b, 0.19)
            o.rotation_euler = p.normalized().to_track_quat("Z", "Y").to_euler()
            o.rotation_euler.rotate_axis("Z", rng.uniform(0, 3))
            bits.append(o)
    ice = []
    for sz in (1, -1):
        o = kit.ball("ice", (0, 0, sz * (RE - 0.06)), 1.0, M["white"], 24)
        ice.append(o)
    water = mat("water", (0.02, 0.33, 0.70), emit=(0.02, 0.30, 0.80), strength=0.45)
    balls = [kit.ball("allWater", (0, 0, 0), 1.0, water, 48), kit.ball("fresh", (0, 0, 0), 1.0, water, 32),
             kit.ball("lakes", (0, 0, 0), 1.0, water, 24)]
    for o in bits + ice + balls:
        o.parent = globe
    # ---- the plug
    pparts = [kit.cyl("plugBody", (0, 0, 0), 0.105, 0.19, M["red"], 24),
              kit.cyl("plugRim", (0, 0, 0.085), 0.135, 0.05, M["red"], 24),
              kit.ball("plugKnob", (0, 0, 0.15), 0.055, M["trim"], 16)]
    plug = kit.group("plug", pparts)
    plug.rotation_mode = "QUATERNION"
    # ---- VOCÊ, with a glass of water
    you = kit.person(M, rng, you=True)
    you["size"] = 1.45
    glass = kit.group("glass", [kit.cyl("glassBody", (0, 0, 0), 0.075, 0.17, M["white"], 20),
                                kit.cyl("glassWater", (0, 0, 0.078), 0.058, 0.03, water, 20)])
    glass.parent = you["root"]
    you["head0"] = {n: tuple(you["parts"][n].location) for n in ("head", "hair", "eyeL", "eyeR")}
    # ---- light
    key = M["_key"]
    key.location = (-8, -12, 14)
    key.data.energy, key.data.size = 2300, 7.0
    key.rotation_euler = (V((0, 0, 2.8)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = kit.bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 520, (1.0, 0.9, 0.8), 5.0
    o = kit.bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (4, -11, 2.5)
    o.rotation_euler = (V((0, 0, 2.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, globe=globe, shore=shore_node, ice=ice, balls=balls, plug=plug, you=you, glass=glass)


def _head(r, a):
    """Tip the head back by a radians (positive = looking up), about the neck."""
    pz = 0.68
    c, s = math.cos(a), math.sin(a)
    for n, (x, y, z) in r["head0"].items():
        o = r["parts"][n]
        o.location = (x, c * y + s * (z - pz), pz - s * y + c * (z - pz))
        o.rotation_euler.x = -a


def _plug(O, u, th):
    """The plug: in the gathering point (u = 0), then popped out, landing on the base."""
    plug = O["plug"]
    q_in = D.to_track_quat("Z", "Y")
    if u <= 0:
        qz = Quaternion((0, 0, 1), th)
        plug.location = _world(D * (RE + 0.045), th)
        plug.rotation_quaternion = qz @ q_in
        return V(plug.location)
    p0 = _world(D * (RE + 0.045))
    T = 0.85
    if u < T:
        s = u / T
        out = D * 0.9 * math.sin(math.pi * min(1.0, s * 1.0)) * (1 - s)
        pos = p0.lerp(PLUG_REST, s * s * (3 - 2 * s) * 0.35 + 0.65 * s) + V((0, out.y, 1.5 * 4 * s * (1 - s)))
        spin = 5.2 * u
    else:
        v = u - T
        pos = PLUG_REST + V((0.22 * (1 - math.exp(-v * 4)), 0, 0.22 * abs(math.sin(v * 9.5)) * math.exp(-v * 5)))
        spin = 5.2 * T + 1.2 * (1 - math.exp(-v * 5))
    q_rest = Quaternion((1, 0, 0), math.radians(-90))
    k = kit.smooth(u / T)
    plug.location = pos
    plug.rotation_quaternion = q_in.slerp(q_rest, k) @ Quaternion((0, 1, 0), spin - (5.2 * T + 1.2) * k)
    return V(pos)


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    x = gather(t)
    th = theta(t)
    O["globe"].rotation_euler.z = th
    O["shore"].outputs[0].default_value = shore(x)      # the shore is a circle closing on the gathering point
    for sz, o in zip((1, -1), O["ice"]):
        q = 1 - kit.smooth((x - 0.1) / 0.6)
        o.scale = (0.56 * (0.25 + 0.75 * q), 0.56 * (0.25 + 0.75 * q), 0.19 * q)
        o.location.z = sz * (RE - 0.07 - 0.14 * (1 - q))
    # the balls
    wob = 0.035 * math.sin(t * 11.0) * math.exp(-max(0.0, t - T_BALL) * 2.2) if t >= T_PLUG else 0.0
    r1 = R1 * math.sqrt(x)             # linear start, soft landing; volume share = (r1 / R1) ** 3
    b1, b2, b3 = O["balls"]
    b1.location = D * (RE + r1 * SINK)
    b1.scale = (r1 * (1 + wob), r1 * (1 + wob), r1 * (1 - 1.6 * wob)) if r1 > 1e-4 else (0, 0, 0)
    b1.rotation_euler = D.to_track_quat("Z", "Y").to_euler()
    f2 = kit.ramp(t, T_F0, T_F1)
    a2 = A2 * f2
    b2.location = _dir(a2) * (RE + R2 * SINK)
    b2.scale = (R2, R2, R2) if t >= T_F0 else (0, 0, 0)
    f3 = kit.ramp(t, T_S0, T_S1)
    a3 = kit.lerp(A2, A3, f3)
    b3.location = _dir(a3) * (RE + R3 * SINK)
    b3.scale = (R3, R3, R3) if t >= T_S0 else (0, 0, 0)
    plug_pos = _plug(O, plug_time(t), th)
    # VOCÊ: looks up at the globe, a hop of surprise in the hook, raises the glass at the end
    px, py = YOU
    hop = 0.16 * abs(math.sin((t - 0.35) * 7.5)) * kit.ramp(t, 0.35, 0.5) * (1 - kit.ramp(t, 1.0, 1.25))
    cheer = kit.ramp(t, T_CHEER, T_CHEER + 0.45)
    hop += 0.10 * abs(math.sin((t - T_CHEER) * 6.5)) * cheer * (1 - kit.ramp(t, T_CARD - 0.5, T_CARD))
    kit.pose_person(O["you"], (px, py, 0.03 + hop), (0.42 - 0.30 * cheer, -1.0), False, t, 1.0)
    _head(O["you"], 0.40 * (1 - cheer) - 0.06 * cheer)
    arm = O["you"]["parts"]["armR"]
    arm.location = (0.245 + 0.02 * cheer, -0.05 - 0.05 * cheer, 0.47 + 0.30 * cheer)
    O["glass"].location = (0.285, -0.20, 0.40 + 0.42 * cheer)
    O["you"]["parts"]["arrow"].scale = (1 - kit.ramp(t, T_CARD - 0.4, T_CARD),) * 3
    # camera: wide, the ball, the two small ones, and back out
    P1 = _world(D * (RE + R1))
    P2 = _world(_dir(A2) * (RE + R2))
    P3 = _world(_dir(A3) * (RE + R3))
    wide = (V((-0.3, 0.0, 2.2)), 165.0)
    z1 = (V((P1.x + 0.20, P1.y, P1.z - 0.04)), 400.0)
    z2 = (V(((P2.x + P3.x) / 2 - 0.035, P2.y, P2.z - 0.012)), 2050.0)
    cam = _blend(wide, z1, kit.ramp(t, 16.0, 17.9))
    cam = _blend(cam, z2, kit.ramp(t, 27.9, 29.7))
    cam = _blend(cam, wide, kit.ramp(t, T_OUT0, T_OUT1))
    tgt, lens = cam
    fy = kit.lerp(GY - RE, P2.y, kit.smooth((math.log(lens) - math.log(165)) / (math.log(400) - math.log(165))))
    kit.aim(M, tgt, az=-90, el=20, dist=40.0, lens=lens, focus=(tgt.x, fy, tgt.z))
    M["_cam"].data.dof.aperture_fstop = 1.0 * (lens / 165.0) ** 1.2
    c1 = _world(D * (RE + r1 * SINK), th)
    return {"pts": {"you": (px, py, 0.03 + hop + 2.75), "ball": tuple(c1), "ball_top": tuple(c1 + V((0, 0, r1))),
                    "fresh": tuple(_world(_dir(a2) * (RE + R2 * SINK), th) + V((0, 0, R2))),
                    "speck": tuple(_world(_dir(a3) * (RE + R3 * SINK), th) + V((0, 0, R3))),
                    "plug": tuple(plug_pos + V((0, 0, 0.2))), "globe_top": (0, GY, GZ + RE),
                    "glass": (px + 0.4, py - 0.25, 0.03 + hop + 1.45 * (0.5 + 0.42 * cheer))},
            "x": round(x, 5), "cover": round(min(1.0, max(0.0, (1 - shore(x)) / 2)), 4), "diam": round(1385 * math.sqrt(x), 1), "share": round(x ** 1.5, 4), "front": round(math.cos(th), 3),
            "f2": round(f2, 4), "f3": round(f3, 4), "lens": round(lens, 1), "plug_u": round(plug_time(t), 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

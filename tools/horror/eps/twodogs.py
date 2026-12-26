"""Nightmare Minutes EP88, told: Two Dogs (after "The Licked Hand", the oldest story there is about a hand that hangs off a bed). No gore, and nothing happens to the dog.
Rule for the pictures: the second dog is never in them. But the legs of the bed don't touch the floor, and whatever it has touched is wet and cold blue."""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "explainer"))


def look(p, q, ln, *cut, roll=0.0):
    d = [b - a for a, b in zip(p, q)]
    y = math.degrees(math.atan2(d[0], d[1]))
    return (p, y + 360 if y < -150 else y, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), roll, ln, *cut)


def ease(t, a, b):
    x = max(0.0, min(1.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def path(t, *keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            k = ease(t, a, b)
            return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return keys[-1][1]


SHOTS = (("0", "a2-0.12", "hook"), ("a2-0.12", "every-0.12", "biscuit"), ("every-0.12", "licks-0.55", "hang"), ("licks-0.55", "b1-0.20", "okay"), ("b1-0.20", "biscuit2-0.18", "lick"), ("biscuit2-0.18", "b2-0.20", "feet"),
         ("b2-0.20", "b3-0.10", "still"), ("b3-0.10", "b4-0.15", "said"), ("b4-0.15", "always1-0.22", "cold"), ("always1-0.22", "c1-0.15", "knew"), ("c1-0.15", "edge-0.62", "woke"), ("edge-0.62", "wagged-0.40", "edge"), ("wagged-0.40", "d1-0.15", "wag"),
         ("d1-0.15", "wet-0.50", "drop"), ("wet-0.50", "d2-0.15", "wet"), ("d2-0.15", "far-0.05", "throw"), ("far-0.05", "down2-0.62", "hall"), ("down2-0.62", "d3-0.15", "bang"), ("d3-0.15", "e1-0.15", "tall"),
         ("e1-0.15", "sat-0.45", "bolt"), ("sat-0.45", "side-0.62", "sits"), ("side-0.62", "f1-0.20", "gap"), ("f1-0.20", "locked2-0.42", "pillow"), ("locked2-0.42", "tall2-0.75", "locked"), ("tall2-0.75", "g1-0.12", "leg"),
         ("g1-0.12", "g2-0.12", "rules"), ("g2-0.12", "h1-0.15", "sit"), ("h1-0.15", "i1-0.15", "kitchen"), ("i1-0.15", "notme-0.15", "growl"), ("notme-0.15", "closet1-0.42", "notme"), ("closet1-0.42", "quietly+0.62", "closet"),
         ("quietly+0.62", "k3-0.30", "inside"), ("k3-0.30", "end", "good"))


def shot(T, t):
    for a, b, w in SHOTS:
        if T(a) <= t < T(b) or w == "good":
            return w, T(a), T(b)


X, KX = 1000.0, 2000.0                                          # the hall and the kitchen (biscuit.py); the bedroom is at 0
FIRST = ((1.42, -0.72, 0.92), (0.24, 1.10, 0.79), 30)           # the first picture, and the last one
BANG, SIT = 0.30, 0.40                                          # after "down" / after "Sit" the bed falls
UP = 0.215


def lift(T, t):
    """How far the legs of the bed are off the floor: it breathes, it falls, in the morning it is up again."""
    b = UP + 0.014 * math.sin(1.9 * t)
    if t < T("d2"):
        return b
    if t < T("f1") - 0.20:
        s = t - T("down2") - BANG
        return UP if s < 0 else UP * max(0.0, 1 - (s / 0.15) ** 2) if s < 0.15 else 0.030 * math.sin(math.pi * (s - 0.15) / 0.14) if s < 0.29 else 0.008 * math.sin(math.pi * (s - 0.29) / 0.09) if s < 0.38 else 0.0
    if T("g2") - 0.12 <= t < T("h1") - 0.15:
        s = t - T("sit") - SIT
        return b if s < 0 else b * max(0.0, 1 - (s / 0.13) ** 2) if s < 0.13 else 0.028 * math.sin(math.pi * (s - 0.13) / 0.13) if s < 0.26 else 0.0
    return b


def _camera():
    import dstage
    T = dstage.Clock(dict(slug="twodogs"))
    A = dict(
        hook=[("0", *FIRST), ("1", (1.34, -0.58, 0.92), (0.24, 1.10, 0.81), 31)],
        biscuit=[("0", (0.72, -0.42, 1.16), (0.24, 0.62, 1.15), 48), ("1", (0.66, -0.26, 1.16), (0.24, 0.62, 1.17), 50)],
        hang=[("0", (1.52, 0.42, 0.92), (0.44, 1.52, 0.86), 36), ("1", (1.44, 0.52, 0.80), (0.47, 1.52, 0.78), 39)],
        okay=[("0", (0.42, 0.72, 1.62), (0.24, 1.72, 1.10), 44), ("1", (0.40, 0.84, 1.58), (0.24, 1.72, 1.11), 47)],
        lick=[("0", (1.46, 0.66, 0.60), (0.55, 1.50, 0.60), 42), ("1", (1.36, 0.76, 0.58), (0.55, 1.50, 0.60), 45)],
        feet=[("0", (0.20, 1.56, 1.46), (0.26, 0.52, 0.96), 30), ("1", (0.21, 1.40, 1.40), (0.26, 0.52, 0.97), 33)],
        still=[("0", (0.72, 0.72, 1.52), (0.24, 1.74, 1.10), 47), ("pull+0.55", (0.76, 0.74, 1.48), (0.25, 1.74, 1.09), 47), ("know2-0.10", (1.40, 0.72, 0.66), (0.53, 1.52, 0.66), 44), ("1", (1.32, 0.80, 0.62), (0.55, 1.51, 0.62), 47)],
        said=[("0", (0.48, 0.80, 1.54), (0.24, 1.75, 1.10), 52), ("1", (0.46, 0.88, 1.50), (0.24, 1.75, 1.11), 55)],
        cold=[("0", (1.22, 1.96, 0.70), (0.56, 1.50, 0.58), 46), ("1", (1.10, 1.90, 0.66), (0.57, 1.50, 0.58), 49)],
        knew=[("0", (0.30, 0.86, 1.50), (0.24, 1.75, 1.11), 58), ("1", (0.30, 0.94, 1.46), (0.24, 1.75, 1.12), 64)],
        woke=[("0", (0.98, -0.12, 1.12), (0.26, 0.56, 1.00), 50), ("1", (0.94, -0.04, 1.14), (0.27, 0.58, 1.03), 52)],
        edge=[("0", (1.42, -0.02, 0.30), (0.46, 0.68, 0.86), 36), ("1", (1.36, 0.04, 0.28), (0.47, 0.68, 0.84), 38)],
        wag=[("0", (1.30, -1.10, 0.72), (0.34, 0.62, 0.66), 32), ("1", (1.24, -0.98, 0.70), (0.34, 0.62, 0.64), 33)],
        drop=[("0", (1.78, 0.56, 0.22), (0.55, 1.42, 0.42), 31), ("dropped+0.55", (1.76, 0.58, 0.20), (0.52, 1.40, 0.24), 32), ("rolled2-0.25", (1.72, 0.60, 0.19), (0.42, 1.36, 0.20), 34), ("1", (1.74, 0.56, 0.21), (0.78, 1.16, 0.12), 35)],
        wet=[("0", (1.55, 0.42, 0.30), (1.10, 0.98, 0.060), 58), ("1", (1.50, 0.48, 0.27), (1.10, 0.98, 0.060), 64)],
        throw=[("0", (0.98, -0.30, 1.50), (0.26, 1.50, 1.12), 36), ("1", (0.96, -0.36, 1.50), (0.28, 1.45, 1.14), 35)],
        hall=[("0", (X + 0.04, -4.35, 0.42), (X + 0.0, -0.2, 0.92), 25), ("big1-0.20", (X + 0.03, -4.30, 0.34), (X + 0.0, -0.2, 0.84), 26), ("ran+0.10", (X + 0.02, -4.32, 0.34), (X + 0.0, -0.2, 0.88), 26), ("1", (X + 0.00, -4.40, 0.36), (X + 0.0, -0.4, 1.00), 25)],
        bang=[("0", (1.50, -1.30, 0.58), (0.22, 0.95, 0.60), 31), ("1", (1.46, -1.22, 0.58), (0.22, 0.95, 0.56), 31.5)],
        tall=[("0", (1.02, -1.62, 0.92), (0.84, 0.35, 0.76), 40), ("1", (1.00, -1.50, 0.92), (0.83, 0.35, 0.78), 42)],
        bolt=[("0", (1.62, 0.30, 1.36), (2.28, -0.40, 1.18), 46), ("1", (1.68, 0.22, 1.34), (2.28, -0.40, 1.18), 50)],
        sits=[("0", (1.10, 0.92, 0.52), (2.14, -0.12, 0.34), 40), ("1", (1.20, 0.84, 0.48), (2.14, -0.12, 0.32), 43)],
        gap=[("0", (1.36, -1.02, 0.17), (2.27, -0.10, 0.15), 35), ("1", (1.44, -0.96, 0.15), (2.27, -0.13, 0.13), 38)],
        pillow=[("0", (-0.10, 0.94, 1.50), (0.055, 1.80, 1.06), 35), ("pillow+0.30", (-0.08, 0.98, 1.47), (0.045, 1.80, 1.07), 36), ("1", (-0.05, 1.00, 1.45), (0.04, 1.80, 1.08), 37)],
        locked=[("0", (1.60, 0.18, 1.20), (2.28, -0.40, 1.16), 52), ("1", (1.66, 0.12, 1.20), (2.28, -0.40, 1.16), 56)],
        leg=[("0", (1.24, -0.62, 0.22), (0.44, 0.22, 0.20), 40), ("1", (1.18, -0.56, 0.20), (0.44, 0.22, 0.18), 42)],
        rules=[("0", (0.02, 1.06, 1.62), (-0.10, 2.39, 1.70), 50), ("out-0.10", (0.00, 1.14, 1.63), (-0.10, 2.39, 1.72), 52), ("1", (-0.03, 1.44, 1.60), (-0.085, 2.39, 1.645), 58)],
        sit=[("0", (0.44, -2.22, 0.88), (0.02, 0.30, 0.68), 27), ("1", (0.41, -2.18, 0.86), (0.02, 0.30, 0.64), 27.5)],
        kitchen=[("0", (KX + 0.42, -3.00, 1.00), (KX + 0.16, 0.10, 0.88), 32), ("1", (KX + 0.36, -2.72, 0.96), (KX + 0.16, 0.10, 0.84), 33.5)],
        growl=[("0", (1.16, -1.12, 0.78), (0.24, 0.80, 0.72), 32), ("1", (1.06, -0.92, 0.80), (0.24, 0.80, 0.76), 34)],
        notme=[("0", (0.46, 0.70, 1.50), (0.24, 1.70, 1.14), 46), ("1", (0.45, 0.76, 1.48), (0.24, 1.70, 1.15), 48)],
        closet=[("0", (0.44, 1.62, 1.66), (0.54, -2.3, 0.98), 32), ("closed+0.10", (0.46, 1.50, 1.62), (0.60, -2.3, 1.00), 34), ("1", (0.52, 1.16, 1.54), (0.68, -2.3, 1.02), 40)],
        inside=[("0", (1.10, -3.02, 1.18), (0.42, 0.80, 0.98), 34), ("inside+0.90", (1.17, -3.08, 1.18), (0.40, 0.90, 1.02), 35), ("1", (1.17, -3.10, 1.18), (0.40, 0.90, 1.02), 35)],
        good=[("0", (1.22, -0.40, 0.98), (0.22, 1.12, 0.90), 34), ("1", *FIRST)],
    )
    out = []
    for a, b, w in SHOTS:
        t0, t1 = T(a), T(b)
        for i, (k, p, q_, ln) in enumerate(A[w]):
            t = t0 + (t1 - t0) * float(k) if k in ("0", "1") else T(k)
            t = max(t0, min(t1 - 0.002, t))
            out.append((f"{t:.4f}", *look(p, q_, ln, *(("cut",) if i == 0 and t0 > 0 else ()))))
    return out


def build(st):
    import bpy
    import birch as BI
    import nstage
    import biscuit as M
    from mathutils import Vector as V3
    sf = nstage.load_sf()
    sc = sf.build("cine", random.Random(5), bare=True)
    for o in list(bpy.data.objects):
        if o.name not in ("moon", "cam"):
            bpy.data.objects.remove(o)
    st.cam_o, st.sun, st.sc = sc.camera, bpy.data.objects["moon"], sc
    st.cam_o.data.clip_start, st.cam_o.data.clip_end = 0.02, 400
    st.cam_o.data.dof.use_dof = True
    st.f0 = None
    st.sky = BI.sky(sc)
    nt = sc.world.node_tree                                     # the sky as it is seen, and the light it gives
    lp, mx, mr = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]), nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs[1]), nt.links.new(mx.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
    st.amb = mr.inputs["To Min"]
    m = st.m = M.mats()
    st.got = {}
    st.make = dict(
        room=lambda: M.Room(m), bed=lambda: M.Bed(m), mass=lambda: M.Mass(m), tail=lambda: M.Tail(m), ton=lambda: M.Tongue(m), pup=lambda: M.Pup(m), me=lambda: M.me_(m), ball=lambda: M.Ball(m), hall=lambda: M.Hall(m), kit=lambda: M.Kitchen(m),
        mom=lambda: M.mom_(m), arm=lambda: M.sleeve(m, "bi_arm", 1), paws=lambda: M.Paws(m), puf=lambda: M.E.Puffs("bi_puf", 7, True), dust=lambda: M.E.Puffs("bi_dust", 12, True), rules=lambda: M.Rules(m), pud=lambda: M.Pud(m), steps=lambda: M.Steps(m),
        gap=lambda: M.Gap(m))
    st.area = [M.BZ.lamp(f"fill{k}", "AREA", (1, 1, 1), 0.0, 1.0) for k in range(5)]
    for q in st.area:
        q.visible_glossy = False
    st.sun.visible_glossy = False
    st.hero = V3((0, 0, 1.0))
    st.says = BI.words("twodogs", ("k1", "k2", "k3"))
    sc.cycles.use_light_tree = False
    sc.cycles.diffuse_bounces = 1
    sc.cycles.transparent_max_bounces = 32
    calm()
    return sc


def calm():
    import bpy
    for q in bpy.data.materials:
        q.cycles.emission_sampling = "NONE"


def fill(st, k, p, q, size, e, col):
    from mathutils import Matrix, Vector
    li = st.area[k]
    li.data.energy, li.data.color, li.data.size = e, col, size
    li.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()


def focus(st, f):
    p = f["cam"].inverted() @ st.hero
    return max(0.12, -p.z)


def animate(st, f):
    import birch as BI
    import numpy as np
    import biscuit as M
    from mathutils import Matrix, Vector as V3
    T, t = st.T, f["t"]
    tr, rot, S, C, PI, G = Matrix.Translation, Matrix.Rotation, math.sin, math.cos, math.pi, M.B.grip
    w, t0, t1 = shot(T, t)
    u = t - t0
    cam = f["cam"].translation.copy()
    c3 = f["cam"].to_3x3()
    L = lambda x, y, z: f["cam"] @ V3((x, y, z))    # noqa: E731
    Dv = lambda x, y, z: c3 @ V3((x, y, z))    # noqa: E731
    blink = lambda s=0.0: max(0.0, 1 - abs(((t + s) % 3.9) - 2.1) / 0.10)    # noqa: E731
    P = lambda x, y, z: V3((x, y, z))    # noqa: E731
    off_ = lambda q: q.set(False)    # noqa: E731
    none = lambda q: q.set()    # noqa: E731
    hide = lambda q: q.hide()    # noqa: E731

    def me_off(q):
        q.hide()
        M.legs(q, True)

    def room_off(q):
        q.set(False)
        q.dor.rotation_euler.z = -PI / 2
        q.clo.rotation_euler.z = 0.0
        q.bolt.location.x = -0.055

    def hall_off(q):
        q.set(False)
        q.dor.rotation_euler.z = 1.45
        q.lamp.rotation_euler = (0, 0, 0)
        for p in q.pics:
            p.rotation_euler.y = 0.0

    def kit_off(q):
        q.set(False)
        q.sack.location = (-0.30, 0.42, 0.0)
        q.sack.rotation_euler = (0, 0, 0)
    away = dict(room=room_off, bed=lambda q: q.off(), mass=none, tail=none, ton=none, pup=hide, me=me_off, ball=none, hall=hall_off, kit=kit_off, mom=hide, arm=lambda q: q.place(), paws=none, puf=hide, dust=hide, rules=none, pud=none, steps=none, gap=none)
    for k, q in st.got.items():
        away[k](q)

    def need(k):
        if k not in st.got:
            q = st.make[k]()
            st.got[k] = q
            away[k](q)
            calm()
        return st.got[k]

    for a in st.area:
        a.data.energy, a.visible_glossy = 0, False
    st.sun.data.energy = 0.0
    st.m["bi_shadek"].default_value, st.m["bi_hshadek"].default_value, st.m["bi_gapk"].default_value = 0.05, 2.2, 0.0
    F = lambda k, p, q, size, e, col: fill(st, k, V3(p), V3(q), size, e, col)    # noqa: E731
    WARM, ICE, PALE, COLD = (1.0, 0.72, 0.42), (0.52, 0.70, 1.0), (1.0, 0.92, 0.80), (0.34, 0.60, 1.0)

    def w_(p, d, n):
        """A hand in the world: wrist, where the fingers point, where the palm looks."""
        d = V3(d).normalized()
        n = V3(n)
        return G(V3(p), d, (n - d * n.dot(d)).normalized())

    def own(M0, k, p, d, n):
        """The same in somebody's own frame."""
        R = M0.to_3x3().normalized()
        return w_(M0 @ (V3(p) * k), R @ V3(d), R @ V3(n))

    def sunlight(e, col, p, q, size=0.02):
        st.sun.data.energy, st.sun.data.color, st.sun.data.angle = e, col, size
        st.sun.matrix_world = tr(p) @ (V3(q) - V3(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def night(lamp=1.0, ex=0.55, moon=2.6, amb=0.35):
        """Her room at night: the round lamp on the small table (or not), the moon through the window."""
        need("room").set(True)
        st.sky((0.030, 0.055, 0.120), (0.012, 0.022, 0.055), 1.0), BI.mist((0.02, 0.03, 0.05))
        st.sc.view_settings.exposure, st.amb.default_value = ex, amb
        st.m["bi_shadek"].default_value = 0.10 + 3.0 * lamp
        sunlight(moon, ICE, (3.0, 5.0, 3.9), (0.55, 0.85, 0.5))
        F(0, (-0.80, 1.78, 1.06), (0.25, 1.15, 0.85), 0.22, 15 * lamp, WARM), F(1, (1.45, 2.25, 1.75), (0.35, 0.75, 0.6), 0.7, 20, ICE)

    def morning(ex=0.45):
        need("room").set(True)
        st.sky((0.75, 0.80, 0.80), (0.95, 0.80, 0.60), 1.0), BI.mist((0.4, 0.4, 0.4))
        st.sc.view_settings.exposure, st.amb.default_value = ex, 0.55
        sunlight(5.5, (1.0, 0.80, 0.55), (3.4, 5.0, 4.0), (0.15, 0.95, 0.7), 0.03)
        F(1, (1.40, 2.20, 1.70), (0.2, 0.8, 0.7), 0.7, 34, PALE), F(2, (0.9, -1.9, 2.2), (0.3, 1.0, 0.8), 1.2, 26, PALE)

    up = lift(T, t)
    br = S(1.9 * t)
    there = t < T("big1") or t >= T("f1") - 0.20                # is it under the bed
    LAST = ease(t, T("sit") + SIT - 0.05, T("sit") + SIT + 0.15) if w == "sit" else 0.0
    growl = 0.0045 * S(2 * PI * 13.7 * t) * (0.6 + 0.4 * S(5.3 * t)) * ease(t, T("last") + 0.25, T("last") + 0.8) if T("i1") - 0.15 <= t < T("k3") - 0.30 else 0.0

    def bed(shake=0.0, mass=True):
        need("bed").put(up + shake, 1.0)
        if there and mass:
            need("mass").set(0.268 - 0.150 * LAST, br + 40 * shake, shake * 0.8)

    def beat(hz=2.6, a=1.0):
        """Both tails, always together."""
        return a * S(2 * PI * hz * t)

    def bigtail(k, high=0.0, at=(0.47, 0.86, 0.125), to=(0.30, -1.0, 0.02)):
        need("tail").set(M.frame(V3(at), V3(to), (0, 0, 1)), 0.62 * k, 0.55 + high)

    def lies(face=None, nod=0.45, yaw=0.0, tilt=0.0, sit=0.0, right="rest", left="hang", lp=(0, 0, 0), dz=0.0):
        """Me in bed. right: rest|pat|edge|chest; left: hang|chest|(matrix, sign)."""
        q = need("me")
        z = up + dz
        top = lambda x, y: z + float(M.cover(np.array(x), np.array(y)))    # noqa: E731
        HL = dict(rest=(w_((0.02, 1.235, top(0.02, 1.235) + 0.030), (0.45, -0.88, -0.10), (0.05, -0.05, -1)), "hang"),
                  pat=(w_((0.045, 1.225, z + 0.945), (-0.10, -0.95, 0.10), (-0.05, -0.10, -1)), "open"),
                  chest=(w_((0.150, 1.355, z + 0.955), (0.66, 0.20, 0.55), (0.10, 0.60, -0.75)), "hang"))
        HA = dict(hang=(w_(P(0.588, 1.515, z + 0.482) + V3(lp), (0.10 + 0.5 * lp[0], -0.06, -1), (-0.93, -0.25, -0.05)), "hang"),
                  chest=(w_((0.330, 1.355, z + 0.955), (-0.66, 0.20, 0.55), (-0.10, 0.60, -0.75)), "hang"))
        a, b = HL[right] if isinstance(right, str) else right, HA[left] if isinstance(left, str) else left
        q.g.hands[0].sign(a[1]), q.g.hands[1].sign(b[1])
        Mk = M.lie(q, z, face or dict(lids=1.0 - blink(0.4), smile=0.30), nod, yaw, tilt, (a[0], b[0]), sit)
        return Mk, b[0]

    def tongue(k, y=1.505, x=0.0, z=None, high=0.0):
        """k: 0 inside, 1 all the way up the hand. It comes from under the bed."""
        q = need("ton")
        if k <= 0.0:
            return
        z = (up + 0.482 - 0.225) if z is None else z            # its bend, below the finger tips
        a = [V3((0.12, y, z - 0.02)), V3((0.20, y, z - 0.03)), V3((0.28, y, z - 0.03)), V3((0.35, y, z - 0.02)), V3((0.41, y, z - 0.01))]
        b = [V3((0.26, y + 0.01, z - 0.04)), V3((0.46, y, z - 0.055)), V3((0.612 + x, y, z + 0.005)), V3((0.640 + x, y - 0.006, z + 0.125)), V3((0.612 + x, y - 0.012, z + 0.255 + high))]
        e = [min(1.0, k * 1.0 + 0.0 * i) for i in range(5)]
        q.set([p + (r - p) * h for p, r, h in zip(a, b, e)], 0.060, (-1, 0, 0.35), 0.30)

    def lick(at, long=0.95, high=0.0):
        """One long lick that starts at time at. Returns how far the hand is pushed."""
        s = (t - at) / long
        if not 0 < s < 1:
            return 0.0
        k = ease(s, 0, 0.42) if s < 0.55 else 1 - ease(s, 0.62, 1.0)
        tongue(k, high=high * ease(s, 0.25, 0.55))
        return ease(s, 0.25, 0.5) * (1 - ease(s, 0.6, 0.95))

    def breath(at, d, k, col=(0.30, 0.44, 0.66), n=7, size=1.0, every=1.65):
        """Cold air out of the dark."""
        q = need("puf")
        for i in range(n):
            s = ((t / every) + i * 0.07) % 1.0
            p = V3(at) + V3(d) * (0.05 + 0.34 * s) + P(0.02 * S(3 * i + t), 0.02 * C(2 * i), 0.10 * s * s + 0.012 * (i % 3))
            q.set(i, p, cam, (0.030 + 0.085 * s) * size, k * S(PI * min(1, s * 1.15)) * 0.040 if s < 0.87 else 0.0, col, 0.0)

    def dust(at0, k0=1.0, spots=((0.50, 0.15), (0.50, 2.2), (-0.50, 0.15), (0.0, 0.0))):
        s = t - at0
        if not 0 < s < 1.5:
            return
        q = need("dust")
        for i in range(12):
            x, y = spots[i % len(spots)]
            a = 2.4 * i
            r = 0.10 + 0.42 * (1 - math.exp(-3.2 * s))
            q.set(i, P(x + r * C(a), y + r * S(a) * 0.8, 0.05 + 0.16 * s + 0.02 * (i % 3)), cam, 0.09 + 0.16 * s, k0 * 0.11 * (1 - s / 1.5) ** 1.5, (0.72, 0.66, 0.56), 0.0)

    PUPK = 0.88

    def pup(x, y, z, a, how="sit", **k):
        q = need("pup")
        return q.pose(tr((x, y, z)) @ rot(a, 4, "Z"), how, k=PUPK, breath=S(3.1 * t), **k)
    FEET = up + 0.708                                           # the quilt over my feet
    hero, wide = P(0.24, 1.2, 1.0), 6.0
    RULE = lambda: need("rules").set((-0.10, 2.394, 1.555))    # noqa: E731
    PUD = P(1.10, 0.98, 0.0175)
    BR = M.Ball.R

    if w in ("hook", "good"):
        if w == "good":
            RULE()
        night(1.0, 0.36, 2.6, 0.40)
        bed()
        wag = beat(2.6, 0.85 if w == "good" else 0.75 * ease(t, 0.0, 0.05) + 0.0)
        psh = lick(T("boys") + 0.10, 0.92) if w == "good" else 0.0
        end_ = ease(t, T("k3") - 0.3, T("end"))
        del end_
        lies(dict(lids=1.0 - blink(0.4) - 0.10 * psh, smile=0.42, gaze=(0, 0), jaw=BI.talk(st.says, t) if w == "good" else 0.0), 0.62, 0.10, 0.05 * S(0.9 * t), lp=(-0.02 * psh, 0, 0.03 * psh), right="pat")
        pup(0.03, 0.98, up + 0.690, 0.62, "sit", head=(0.05 + 0.10 * S(1.1 * t), 0.02, 0.10 * S(0.8 * t)), tail=(0.25, wag), lids=1.0 - blink(1.7), look=cam, jaw=0.45 + 0.12 * S(9 * t), lick=0.35)
        bigtail(wag)
        F(2, (1.7, -1.6, 1.9), (0.2, 1.1, 0.8), 0.9, 13, (0.80, 0.84, 1.0)), F(3, (1.35, -0.35, 0.65), (0.62, 0.5, 0.15), 0.4, 2.2, COLD)
        hero, wide = P(0.12, 0.98, 0.98), 7.0
    elif w == "biscuit":
        night(1.0, 0.34)
        bed()
        lies(right="rest")
        a = ease(t, T("biscuit1") - 0.05, T("biscuit1") + 0.25)
        b = ease(t, T("biscuit1") + 0.70, T("biscuit1") + 1.0)
        pup(0.24, 0.64, FEET, 0.36, "sit", head=(0.0, 0.0, 0.34 * a - 0.62 * b * 0.9), ears=0.55 * a, tail=(0.25, beat(3.2, 0.8)), lids=1.0 - blink(1.1), look=cam, jaw=0.40 * a, lick=0.3)
        F(2, (1.15, -0.55, 1.75), (0.24, 0.6, 1.15), 0.5, 7.5, PALE), F(3, (-0.70, 0.2, 1.5), (0.24, 0.6, 1.1), 0.3, 5, WARM)
        hero, wide = P(0.26, 0.50, 1.15), 2.6
    elif w == "hang":
        night(1.0, 0.34)
        bed()
        k = ease(t, T("hang") - 0.75, T("hang") + 0.35)
        z = up
        A0, A1 = P(0.330, 1.300, z + 0.945), P(0.588, 1.515, z + 0.482)
        mid = P(0.62, 1.38, z + 0.90)
        p = A0 * (1 - k) ** 2 + mid * 2 * k * (1 - k) + A1 * k * k
        d = V3((-0.2, -0.85, -0.05)).lerp(V3((0.10, -0.06, -1)), k)
        n = V3((0.05, 0.05, -1)).lerp(V3((-0.93, -0.25, -0.05)), k)
        sw = 0.05 * S(5 * (t - T("hang"))) * math.exp(-1.4 * max(0, t - T("hang") - 0.3)) * (t > T("hang") + 0.3)
        lies(dict(lids=0.92 - blink(0.4) * 0.9, smile=0.35), 0.55, 0.20 * k, left=(w_(p + P(0, sw * 0.4, 0), d + P(0, sw, 0), n), "hang"))
        pup(0.24, 0.62, FEET, 0.9, "lie", head=(0.3, 0.1, 0.0), lids=0.8, tail=(0.2, beat(1.6, 0.4)))
        F(2, (1.7, 0.5, 1.6), (0.5, 1.5, 0.8), 0.6, 11, PALE), F(3, (1.5, 1.3, 0.35), (0.5, 1.4, 0.3), 0.4, 2.2, COLD)
        hero, wide = P(0.56, 1.48, z + 0.55), 4.0
    elif w == "okay":
        night(1.0, 0.34)
        bed()
        k = ease(t, T("licks") + 0.02, T("licks") + 0.35) * (1 - ease(t, T("licks") + 0.75, T("licks") + 1.10))
        s = ease(t, T("okay") + 0.20, T("okay") + 0.80)
        lies(dict(lids=1.0 - 0.45 * k - 0.97 * s * (1 - 0.45 * k) - blink(0.4) * (1 - s) * (1 - k), smile=0.60 + 0.25 * k + 0.05 * s, gaze=(16 * (1 - s) * ease(t, t0 + 0.1, t0 + 0.4) * (1 - k), -6)), 0.50 + 0.10 * s, 0.28 * (1 - s), 0.10 * k + 0.16 * s, lp=(-0.015 * k, 0, 0.03 * k))
        F(2, (0.95, 0.55, 1.95), (0.24, 1.7, 1.1), 0.5, 7.5, PALE), F(3, (-0.55, 1.05, 1.45), (0.24, 1.7, 1.1), 0.2, 3.4, WARM)
        hero, wide = P(0.24, 1.66, up + 0.92), 3.0
    elif w == "lick":
        night(0.0, 0.30, 3.4, 0.45)
        bed()
        p = lick(T("licked1") - 0.45, 1.75, 0.03)
        wet = ease(t, T("licked1") + 0.1, T("licked1") + 0.5)
        lies(dict(lids=0.0, smile=0.2), 0.55, 0.0, lp=(-0.030 * p, 0.0, 0.045 * p))
        breath((0.50, 1.50, 0.22), (0.9, -0.12, 0.05), 0.9)
        F(2, (1.75, 1.9, 1.15), (0.55, 1.5, 0.5), 0.5, 13, ICE), F(3, (1.35, 0.35, 0.30), (0.5, 1.4, 0.35), 0.35, 3.8, COLD), F(4, (0.95, 0.8, 1.25), (0.58, 1.5, 0.62), 0.25, 1.6 + 0.6 * wet, PALE)
        hero, wide = P(0.60, 1.49, up + 0.40), 3.6
    elif w == "feet":
        night(0.0, 0.38, 3.8, 0.45)
        bed()
        q = pup(0.24, 0.60, FEET - 0.012, 0.62, "sleep", lids=0.0, tail=(-0.05, 0.9))
        del q
        F(2, (1.6, 0.9, 2.0), (0.24, 0.6, 0.9), 0.6, 15, ICE), F(3, (-0.6, 1.5, 1.7), (0.24, 0.7, 0.9), 0.5, 4.0, PALE), F(4, (0.9, -0.9, 1.35), (0.24, 0.6, 0.95), 0.3, 5.5, ICE)
        hero, wide = P(0.24, 0.55, 0.98), 4.0
    elif w in ("still", "said", "knew", "notme"):
        if w == "notme":
            RULE()
        night(0.0, 0.36, 3.6, 0.45)
        bed(growl)
        if w == "still":
            tr_ = 0.006 * S(31 * t)
            sd = ease(t, T("pull") + 0.05, T("pull") + 0.35)
            fc = dict(lids=1.12 - 0.9 * blink(0.0), smile=-0.10, gaze=(20 * sd, -16 * sd))
            lies(fc, 0.42, 0.16 * sd, lp=(0.3 * tr_, 0, 0.4 * tr_))
            breath((0.50, 1.50, 0.24), (0.8, -0.15, 0.10), 1.0)
            c = ease(t, T("pull") + 0.7, T("know2") - 0.1)
            hero, wide = P(0.24, 1.66, up + 0.92).lerp(P(0.60, 1.49, up + 0.38), c), 3.2
        elif w == "said":
            j = BI.talk(st.says, t)
            a = ease(t, T("good1") - 0.35, T("good1") - 0.05)
            lies(dict(lids=1.10 - 0.9 * blink(0.6), smile=-0.05 + 0.42 * a, jaw=j, gaze=(14 * (1 - a), 2 * a)), 0.44, 0.06, 0.05 * a)
            hero, wide = P(0.24, 1.66, up + 0.92), 2.6
        elif w == "knew":
            a = ease(t, T("always1") + 0.15, T("always1") + 0.55)
            lies(dict(lids=0.98 + 0.20 * a - 0.9 * blink(2.7), smile=-0.12 * a, jaw=0.16 * a, gaze=(20 * (1 - a), -14 * (1 - a))), 0.44, 0.12 * (1 - a), 0.0)
            hero, wide = P(0.24, 1.66, up + 0.92), 2.4
        else:
            a = ease(t, T("notme") + 0.25, T("notme") + 0.60)
            lies(dict(lids=1.08 - 0.9 * blink(1.0), smile=-0.06, gaze=(-18 + 22 * a, -12 + 14 * a)), 0.55 - 0.13 * a, -0.10 + 0.14 * a, right="chest", left="chest")
            hero, wide = P(0.24, 1.66, up + 0.92), 3.0
        F(2, (1.05, 0.85, 1.75), (0.24, 1.7, 1.1), 0.5, 9.5, ICE), F(3, (-0.45, 0.95, 1.35), (0.24, 1.7, 1.1), 0.3, 4.0, PALE), F(4, (1.35, 0.35, 0.30), (0.5, 1.4, 0.35), 0.35, 3.4 if w == "still" else 0.0, COLD)
    elif w == "cold":
        night(0.0, 0.32, 3.4, 0.45)
        bed()
        p = lick(T("licked2") - 0.25, 1.35, 0.03) + lick(T("tongue") - 0.05, 1.45, 0.04) * (t >= T("tongue") - 0.05)
        lies(dict(lids=1.0, smile=-0.1), 0.42, 0.1, lp=(-0.030 * p, 0.0, 0.045 * p))
        breath((0.52, 1.44, 0.24), (0.8, 0.30, 0.10), 1.2)
        F(2, (1.75, 0.8, 1.05), (0.55, 1.5, 0.5), 0.5, 12, ICE), F(3, (1.35, 2.2, 0.35), (0.5, 1.5, 0.35), 0.35, 3.8, COLD), F(4, (0.95, 1.95, 1.25), (0.58, 1.5, 0.62), 0.25, 1.8, PALE)
        hero, wide = P(0.61, 1.51, up + 0.36), 3.4
    elif w == "woke":
        night(0.0, 0.40, 3.6, 0.45)
        bed()
        lies(dict(lids=1.05, smile=-0.05), 0.55)
        a, b = ease(t, T("woke") - 0.10, T("woke") + 0.12), ease(t, T("woke") + 0.15, T("woke") + 0.65)
        pup(0.24, 0.60, FEET - 0.012 * (1 - b), 0.62 - 0.10 * b, "sleep", to=("lie", b), lids=a - blink(0.9) * (b >= 1), head=(0.42 * ease(t, T("woke") + 0.75, T("woke") + 1.05), 0.0, 0.0), ears=0.75 * b, tail=(-0.05 + 0.2 * b, 0.9 - 0.5 * b), look=None)
        F(2, (1.45, -0.6, 1.8), (0.24, 0.55, 1.0), 0.6, 13, ICE), F(3, (-0.5, -0.3, 1.5), (0.24, 0.6, 1.0), 0.4, 5.0, PALE)
        hero, wide = P(0.33, 0.42, 1.04), 2.8
    elif w == "edge":
        night(0.0, 0.40, 3.4, 0.45)
        bed()
        lies(dict(lids=1.05, smile=-0.05), 0.55, 0.1)
        a = ease(t, t0 + 0.05, T("edge") + 0.35)
        pup(0.24 + 0.05 * a, 0.68, FEET - 0.030, 1.45, "stand", head=(-0.10, 0.20 + 0.75 * a, 0.12 * S(3 * t) * a), up=(0, -0.265 - 0.035 * a, 0.400 - 0.110 * a), ears=0.4, tail=(1.0, 0.0), lids=1.0)
        breath((0.50, 0.75, 0.24), (0.8, -0.3, 0.05), 0.8)
        F(2, (1.75, -0.4, 1.0), (0.45, 0.68, 0.85), 0.5, 11, ICE), F(3, (1.3, 1.5, 0.30), (0.4, 0.8, 0.3), 0.35, 2.4, COLD), F(4, (0.9, 0.1, 0.7), (0.5, 0.66, 0.95), 0.2, 1.8, PALE)
        hero, wide = P(0.52, 0.66, up + 0.90), 3.2
    elif w == "wag":
        night(0.0, 0.40, 3.6, 0.45)
        bed()
        lies(dict(lids=1.05 - blink(), smile=-0.05), 0.55, 0.05)
        a = ease(t, T("wagged") - 0.15, T("wagged") + 0.15)
        b = ease(t, T("wagged") + 0.95, T("wagged") + 1.25)
        k = beat(2.6)
        pup(0.29, 0.68, FEET - 0.030, 1.45, "stand", head=(-0.10, 0.80, 0.10 * S(3 * t)), up=(0, -0.30, 0.300), ears=0.4, tail=(1.15, 0.95 * k * a), lids=1.0)
        bigtail(k * b, 0.0 if b else -0.4, at=(0.44, 0.50 + 0.25 * (1 - b), 0.125), to=(0.42, -1.0, 0.03))
        F(2, (1.9, -1.2, 1.5), (0.3, 0.6, 0.8), 0.7, 17, ICE), F(3, (1.35, -0.55, 0.60), (0.62, 0.1, 0.15), 0.4, 4.5, COLD), F(4, (-0.4, -0.7, 1.4), (0.3, 0.6, 1.0), 0.3, 4.5, PALE)
        hero, wide = P(0.40, 0.45, 0.65), 5.5
    elif w in ("drop", "wet"):
        night(0.0, 0.40, 3.6, 0.45)
        bed()
        td = T("dropped") + 0.12
        q = need("ball")
        s = t - td
        z0, x0, y0 = up + 0.482 - 0.135, 0.605, 1.485
        h0 = z0 - BR
        tf = math.sqrt(2 * h0 / 9.0)
        # it falls, bounces twice, rolls away under the bed; it stops; it comes back
        X_ = lambda a: x0 - 0.62 * ease(a, tf + 0.55, tf + 2.6) - 0.05 * min(a, tf + 0.6)    # noqa: E731
        tb = T("rolled2") - 0.10
        if t < tb:
            if s < 0:
                p = P(x0 - 0.012, y0, z0)
            elif s < tf:
                p = P(x0 - 0.02 * s, y0, z0 - 4.5 * s * s)
            else:
                a = s - tf
                h = 0.0
                for v in (1.25, 0.70, 0.35):
                    d = 2 * v / 9.0
                    if a < d:
                        h = v * a - 4.5 * a * a
                        break
                    a -= d
                p = P(X_(s), y0 - 0.03 * ease(s, tf, tf + 2), BR + max(0.0, h))
        else:
            k = 1 - (1 - min(1.0, (t - tb) / 1.75)) ** 2
            p = P(-0.10, 1.44, BR).lerp(P(PUD.x, PUD.y, BR + 0.014), k)
        wet = t >= tb
        dst = (p - P(x0, y0, 0)).length if not wet else (p - P(PUD.x, PUD.y, 0)).length
        q.set(tuple(p), rot(0.5, 4, "X") @ rot((dst / BR) * (1 if wet else -1), 4, "Y"), wet)
        hold = ease(t, td - 0.03, td + 0.10)
        if s < 0.02:
            lies(dict(lids=1.0, smile=0.0), 0.5, 0.2, left=(w_((0.588, 1.515, up + 0.482), (0.10, -0.06, -1), (-0.93, -0.25, -0.05)), "fist"))
            q.set(tuple(P(0.578, 1.498, up + 0.482 - 0.098)), rot(0.5, 4, "X"), False)
        else:
            lies(dict(lids=1.0, smile=0.0), 0.5, 0.2, left=(w_((0.588, 1.515, up + 0.482 + 0.10 * ease(t, td + 1.2, td + 1.9)), (0.10, -0.06, -1), (-0.93, -0.25, -0.05)), "open" if hold < 1 or s < 0.9 else "hang"))
        pup(0.29, 0.68, FEET - 0.030, 1.45, "stand", head=(-0.10 + 0.35 * ease(t, td, td + 0.4), 0.80, 0.0), up=(0, -0.30, 0.300), ears=0.6, tail=(1.15, beat(2.6, 0.8)), lids=1.0)
        need("pud").set(tuple(PUD), ease(t, tb + 1.35, tb + 2.6))
        breath((0.50, 1.35, 0.24), (0.85, -0.25, 0.02), 0.7 if w == "drop" else 0.0)
        if w == "drop":
            F(2, (1.9, 1.7, 1.25), (0.6, 1.3, 0.2), 0.5, 14, ICE), F(3, (1.7, 0.1, 0.55), (0.6, 1.3, 0.15), 0.35, 5.5, PALE)
            hero, wide = p if t < T("rolled1") + 0.3 or t > tb + 0.5 else P(0.45, 1.40, 0.15), 4.0
        else:
            F(2, (1.75, 1.75, 0.9), (1.1, 0.98, 0.05), 0.4, 7.5, ICE), F(3, (1.75, 0.35, 0.7), (1.1, 0.98, 0.05), 0.25, 2.6, PALE), F(4, (0.8, 1.35, 0.35), (1.1, 0.98, 0.05), 0.2, 1.2, COLD)
            hero, wide = P(1.10, 0.96, 0.05), 2.2
    elif w == "throw":
        night(0.0, 0.50, 3.6, 0.45)
        bed()
        a = ease(t, t0 + 0.02, T("threw") + 0.10)               # back
        b = max(0.0, min(1.0, (t - T("threw") - 0.12) / 0.20)) ** 1.5    # forward
        sit = 0.62 * a
        ang = -0.45 * a + 2.35 * b
        sh = P(0.36, 1.50 - 0.08 * a, up + 0.90 + 0.10 * a)
        d = P(0.10 + 0.42 * b, -S(ang - 0.2), C(ang - 0.2)).normalized()
        rel = T("threw") + 0.12 + 0.13
        p = sh + d * 0.36
        n = P(0.0, -C(ang - 0.2), -S(ang - 0.2)) * 1.0
        lies(dict(lids=1.0 + 0.1 * a, smile=0.10, jaw=0.25 * b), 0.30, 0.25 * b, 0.0, sit=sit, right="rest", left=(w_(p, d, n), "open" if t > rel else "hang"))
        q = need("ball")
        hb = p + d * 0.074 + n * 0.046
        if t < rel:
            q.set(tuple(hb), None, True)
        else:
            s = t - rel
            q.set(tuple(hb + P(1.0, -4.4, 0.9) * s + P(0, 0, -3.0) * s * s), rot(14 * s, 4, "X"), True)
        pup(0.20, 0.70, FEET - 0.030, 0.75, "stand", head=(0.5 * b, -0.10, 0), ears=0.8, tail=(1.15, beat(2.6, 0.8)), lids=1.0)
        F(2, (1.35, 0.0, 2.1), (0.28, 1.4, 1.1), 0.6, 15, ICE), F(3, (-0.5, 0.4, 1.6), (0.28, 1.4, 1.1), 0.4, 6, PALE)
        hero, wide = P(0.28, 1.45, up + 0.95), 5.0
    elif w == "hall":
        h = need("hall")
        h.set(True)
        st.sky((0.02, 0.02, 0.03), (0.01, 0.01, 0.02), 1.0), BI.mist((0.02, 0.02, 0.03))
        st.sc.view_settings.exposure, st.amb.default_value = 0.55, 0.35
        s = t - t0
        rush = T("ran") + 0.02
        k = max(0.0, (t - rush) / 1.02)
        yb = 0.42 - 0.04 * ease(t, T("big1") - 0.05, rush) - (2.4 * k + 3.2 * k * k)    # the front of it
        sha = ease(t, T("big1"), T("big1") + 0.35)
        side = 1.10 * (1 - ease(t, T("big1") - 0.05, T("big1") + 0.50))
        fl = 1.0 - 0.45 * sha * (0.5 + 0.5 * S(47 * t) * S(31 * t))
        h.lamp.rotation_euler = (0.10 * sha * S(9 * t), 0.13 * sha * S(7.3 * t), 0)
        for i, p in enumerate(h.pics):
            yy = -0.62 - 0.82 * (i % 5)
            j = max(0.0, t - rush - (0.55 - yy) / 5.2)
            p.rotation_euler.y = (1 if i % 2 else -1) * (0.34 * (1 - math.exp(-9 * j)) + 0.30 * math.exp(-3.5 * j) * S(17 * j)) + 0.012 * sha * S(60 * t + i)
        st.m["bi_hshadek"].default_value = 2.4 * fl
        # the ball comes out of the dark door, bounces, stops in front of us
        q = need("ball")
        a = s / 1.55
        if a < 1:
            y = 0.9 - 4.60 * (1 - (1 - a) ** 1.7)
            z = BR + 0.55 * abs(math.cos(PI * 0.5 + min(a, 0.95) * PI * 2.6)) * (1 - a) ** 1.4
        else:
            y, z = -3.70, BR + 0.010
        far = ease(t, rush + 0.62, rush + 0.86)
        q.set((X + 0.11 - 0.10 * min(1, a), y - 0.5 * far, max(BR + 0.010, z)), rot(0.6, 4, "Z") @ rot((y / BR) * 0.35, 4, "X"), True)
        ms = need("mass")
        g = abs(S(2 * PI * 2.7 * (t - rush)))
        ms.put(tr((X + side + 0.03 * S(17 * t) * min(1, k * 4), yb + 0.0, 0.66 + 0.10 * g * min(1, k * 5))) @ rot(0.04 * S(17 * t) * min(1, k * 4), 4, "Y") @ Matrix.Diagonal((0.92, 1.6, 2.55, 1)))
        F(0, (X, -1.90, 2.02), (X, -1.9, 0.0), 0.30, 46 * fl, WARM), F(1, (X, -4.0, 2.3), (X, -2.6, 0.3), 0.5, 9 * fl, WARM), F(2, (X + 0.3, 1.2, 1.9), (X, 0.3, 0.6), 0.4, 9 * (1 - sha), ICE)
        F(3, (X, -4.2, 1.5), (X, 0.2, 1.0), 0.5, 13 * sha, COLD)
        hero, wide = (P(X, -3.70, 0.06) if t < T("big1") else P(X, max(-3.2, yb), 0.9)), 6.0
    elif w == "bang":
        night(0.0, 0.50, 3.8, 0.45)
        s = t - T("down2") - BANG
        hop = 0.0 if s < 0.0 else 0.17 * max(0.0, S(PI * (s + 0.02) / 0.42)) if s < 0.40 else 0.0
        bed()
        need("steps").set([tr((x, y, z)) @ rot(a, 4, "Z") for x, y, z, a in WALK])
        need("room").dor.rotation_euler.z = -PI / 2 - 1.25
        lk = ease(t, t0 + 0.15, t0 + 0.45) * (1 - ease(s, 0.10, 0.5))
        lies(dict(lids=1.05 + 0.15 * (s > 0) * (s < 0.7), smile=-0.05, jaw=0.55 * ease(s, 0.02, 0.12) * (1 - ease(s, 0.5, 0.9)), gaze=(18 * lk, 0)), 0.50, 0.35 * lk, 0.0, right="rest", left="chest", dz=hop * 0.7)
        pup(0.22, 0.66, up + 0.708 + hop * 1.5, 0.62, "stand", head=(0.55 * lk, 0.0, 0), ears=0.8 + 1.0 * (hop > 0.03), tail=(1.15, 0.0), lids=1.1)
        dust(T("down2") + BANG + 0.14, 1.2)
        F(2, (1.9, -1.6, 1.7), (0.2, 0.9, 0.6), 0.8, 21, ICE), F(3, (-0.6, -0.6, 1.5), (0.2, 0.9, 0.8), 0.4, 7, PALE), F(4, (-0.75, 1.9, 0.22), (0.3, 0.8, 0.10), 0.3, 5.0 * (1 - ease(s, 0.0, 0.15)), ICE)
        hero, wide = P(0.30, 0.50, 0.60), 6.5
    elif w == "tall":
        night(0.0, 0.50, 3.8, 0.45)
        bed()
        need("steps").set([tr((x, y, z)) @ rot(a, 4, "Z") for x, y, z, a in WALK])
        need("room").dor.rotation_euler.z = -PI / 2 - 1.25
        q = need("me")
        a, b = ease(t, t0, t0 + 0.10), ease(t, T("always2") + 0.72, T("always2") + 1.12)
        z = 0.862 - 0.215 * b
        hx = w_((0.560, 0.105, z), (-0.62, -0.72, 0.0), (0, 0, -1))
        q.g.hands[0].sign("open"), q.g.hands[1].sign("hang")
        q.stand(0.90, 0.32, 0.10, nod=0.10 + 0.20 * b * (1 - ease(t, T("tall1") + 0.55, T("tall1") + 0.8)), head=-0.55 * a * (1 - ease(t, T("tall1") + 0.55, T("tall1") + 0.80)), hands=(hx, None), hint=(0.75, 0.30, -0.45), face=dict(lids=1.0 - blink(1.6), smile=-0.05 - 0.15 * ease(t, T("tall1") + 0.6, T("tall1") + 0.8), gaze=(0, -5 * b)))
        pup(0.20, 0.72, 0.708 - 0.02, 0.5, "sit", head=(0.35, 0.0, 0.10 * S(2 * t)), ears=0.5, tail=(0.2, 0.2), lids=1.0 - blink(0.2))
        F(2, (1.7, -1.5, 1.9), (0.8, 0.3, 0.8), 0.7, 15, ICE), F(3, (0.0, -1.2, 1.5), (0.8, 0.3, 0.9), 0.4, 8, PALE)
        hero, wide = P(0.86, 0.24, 0.95), 4.5
    elif w in ("bolt", "locked"):
        r = None
        if w == "bolt":
            night(0.0, 0.55, 3.2, 0.45)
            r = need("room")
            k = ease(t, T("locked1") - 0.16, T("locked1") + 0.06)
            r.bolt.location.x = -0.055 * (1 - k)
            kx = P(2.30 + 0.022 - 0.087, 0.304 - (0.848 - 0.078) + 0.055 * (1 - k), 0.030 + 1.147)
            a = need("arm")
            a.h.set((0.62, 0.95, 1.05, 1.15), 0.62)
            out = ease(t, T("locked1") + 0.45, T("locked1") + 0.95)
            F_ = P(0.80, -0.52, 0.10).normalized()
            pp = kx + P(-0.012, 0.030, 0.012) - F_ * 0.098 + P(-0.10, 0.08, -0.12) * out
            a.place(w_(pp, F_, (-0.45, -0.55, -0.70)), L(0.34, -0.42, -0.16), Dv(0.65, -0.70, 0.1), 0.30)
            F(2, (1.35, 0.9, 2.0), (2.28, -0.4, 1.2), 0.5, 11, ICE), F(3, (1.7, -1.1, 1.4), (2.28, -0.4, 1.1), 0.3, 5, PALE)
        else:
            morning()
            r = need("room")
            r.bolt.location.x = 0.0
            k = math.exp(-5 * max(0, u - 0.25)) * S(60 * u) * (u > 0.25)
            del k
            F(3, (1.5, 0.7, 1.9), (2.28, -0.4, 1.2), 0.4, 11, (1.0, 0.86, 0.66))
        hero, wide = P(2.24, -0.42, 1.17), 3.0
    elif w in ("sits", "gap"):
        night(0.0, 0.55, 2.6, 0.40)
        r = need("room")
        r.bolt.location.x = 0.0
        need("bed").put(0.0, 1.0)
        need("gap").set(True)
        st.m["bi_gapk"].default_value = 11.0
        F(0, (3.02, -0.12, 0.085), (2.30, -0.12, 0.022), 0.10, 44, WARM)
        cry = max(0.0, S(2 * PI * 0.62 * (t - T("cried1")))) if t > T("cried1") - 0.2 else 0.0
        two = ease(t, T("side") - 0.15, T("side") + 0.35)
        c2 = ease(t, T("cried2") - 0.10, T("cried2") + 0.15)
        if two:
            need("paws").set([(2.56, -0.17 + 0.17 * sd + 0.9 * (1 - two), 0.0) for sd in (-1, 1)])
        r.dor.rotation_euler.z = -PI / 2 + (0.004 * S(40 * t) * c2 * math.exp(-1.5 * max(0, t - T("cried2"))))
        if w == "sits":
            pup(2.02, -0.10, 0.0, PI / 2 + 0.10, "sit", head=(0.0, 0.42 - 0.75 * cry, 0.10 * S(2.1 * t)), ears=0.0 + 0.2 * cry, tail=(-0.05, 0.25 * S(3 * t)), lids=0.72, jaw=0.45 * cry)
            F(2, (1.0, 1.5, 1.8), (2.0, -0.1, 0.3), 0.6, 9, ICE), F(3, (1.35, -0.9, 0.7), (2.0, -0.1, 0.3), 0.3, 3.0, PALE)
            hero, wide = P(1.95, -0.10, 0.36), 3.2
        else:
            j = ease(t, T("cried2") - 0.05, T("cried2") + 0.12)
            pup(1.95, 0.12, 0.0, PI / 2 - 0.16, "lie", up=(0, -0.250 + 0.03 * j, 0.110 + 0.10 * j), head=(0.0, 0.10 - 0.10 * j, 0.22 * j), ears=0.9 * j, tail=(0.1, beat(2.6, 0.7) * j), lids=0.75 + 0.25 * j)
            if t > T("cried2") - 0.2:
                breath((2.26, -0.12, 0.030), (-1.0, 0.10, 0.02), 1.5 * c2, size=0.9)
            F(2, (1.0, 1.5, 1.8), (2.0, -0.1, 0.3), 0.6, 7, ICE), F(3, (1.35, -1.2, 0.6), (1.9, -0.1, 0.2), 0.3, 2.0, PALE)
            hero, wide = P(2.10, -0.10, 0.12), 3.4
    elif w == "pillow":
        morning()
        bed()
        o = ease(t, T("pillow") + 0.02, T("pillow") + 0.16)
        s = ease(t, T("pillow") + 0.30, T("pillow") + 0.55)
        lies(dict(lids=1.12 * o, smile=0.05 - 0.10 * s, gaze=(0, -3) if s < 0.02 else (-24 * s, -3)), 0.10, -0.30 - 0.30 * s, -0.24 * (1 - s), right="rest")
        pm = tr((0, 0, up)) @ need("bed").pil[1].matrix_basis
        x_, y_ = -0.60, 0.20
        h = ((1 - x_ ** 4) * (1 - y_ ** 4)) ** 0.42
        c_ = pm @ P(x_, y_, h)
        need("ball").set(tuple(c_ + P(0, -0.45, 0.89) * (BR - 0.004)), rot(0.9, 4, "Y") @ rot(0.4, 4, "X"), True)
        F(3, (-0.55, 0.75, 1.75), (0.1, 1.8, 1.1), 0.4, 6.5, PALE)
        hero, wide = P(-0.05, 1.72, up + 0.88), 3.4
    elif w == "leg":
        morning(0.55)
        bed()
        F(3, (1.6, -0.9, 0.6), (0.45, 0.2, 0.15), 0.4, 7, PALE)
        hero, wide = P(0.50, 0.15, 0.15), 3.0
    elif w == "rules":
        morning(0.30)
        RULE()
        F(3, (-0.9, 0.9, 2.2), (-0.1, 2.39, 1.72), 0.5, 13, PALE)
        hero, wide = P(-0.10, 2.38, 1.70), 3.0
    elif w == "sit":
        morning(0.42)
        RULE()
        bed()
        q = need("me")
        s = t - T("sit") - SIT
        hop = 0.05 * max(0.0, S(PI * (s - 0.10) / 0.24)) if 0.10 < s < 0.34 else 0.0
        a = ease(t, t0 + 0.05, t0 + 0.45)
        b = ease(t, T("sit") - 0.14, T("sit") + 0.02)
        Mk = tr((-0.44, -0.34, hop)) @ rot(1.12, 4, "Z")
        q.g.hands[1].sign("point"), q.g.hands[0].sign("hang")
        z = 1.28 + 0.12 * a - 0.06 * b
        hx = own(Mk, 0.80, (0.168, -0.330 - 0.06 * b, z), (-0.10, -0.16 - 0.50 * b, 0.98 - 0.5 * b), (-0.25, -0.96, -0.06))
        c = ease(s, 0.30, 0.60)
        q.stand(-0.44, -0.34, 1.12, z=hop, nod=0.14 * (1 - c), head=-0.10 - 0.25 * c, tilt=0.0, hands=(None, hx), hint=(0.62, 0.35, -0.60), face=dict(lids=1.0 - blink(1.5) + 0.12 * (0 < s < 0.6), smile=0.20 + 0.25 * c, jaw=BI.talk(st.says, t), gaze=(0, -4 * (1 - c))))
        down = ease(t, T("sit") + 0.18, T("sit") + SIT)
        pup(0.46, -0.72, hop * 0.8, -1.05, "stand", to=("sit", down), head=(0.0, -0.30 * (1 - down) - 0.25 * down, 0.12 * S(2 * t) * (1 - down)), ears=0.7, tail=(1.0 * (1 - down) + 0.2 * down, beat(2.6, 0.8) * (1 - down * 0.4)), lids=1.05, jaw=0.35)
        if s < 0.0:
            bigtail(beat(2.6, 0.9) * a, -0.1, at=(0.46, 0.70, 0.125), to=(0.55, -1.0, 0.03))
        else:
            bigtail(0.25 * math.exp(-3 * s) * S(9 * s), -0.6, at=(0.46, 0.70, 0.075), to=(0.55, -1.0, 0.0))
        dust(T("sit") + SIT + 0.12, 1.1)
        F(3, (-0.9, -2.0, 1.9), (-0.1, -0.4, 0.8), 0.6, 15, PALE), F(4, (1.6, -1.9, 0.9), (0.5, 0.2, 0.3), 0.5, 6, (0.8, 0.9, 1.0))
        hero, wide = P(-0.05, -0.45, 0.80), 7.0
    elif w == "kitchen":
        k = need("kit")
        k.set(True)
        st.sky((0.6, 0.7, 0.8), (0.8, 0.8, 0.8), 1.0), BI.mist((0.4, 0.4, 0.4))
        st.sc.view_settings.exposure, st.amb.default_value = 0.35, 0.45
        d = need("mom")
        Mm = tr((KX + 0.66, 0.36, 0)) @ rot(-0.42, 4, "Z")
        a = ease(t, T("mom") + 0.30, T("mom") + 0.75)
        b = ease(t, T("much") - 0.35, T("much") + 0.10)
        h0 = own(Mm, 1.0, (-0.262 + 0.02 * a, -0.03 - 0.36 * a, 0.80 + 0.34 * a), (0.05 - 0.30 * a, -0.12 - 0.75 * a, -0.99 + 0.95 * a), (0.98 - 0.85 * a, 0.05, -0.05 + 0.95 * a))
        h1 = own(Mm, 1.0, (0.190, -0.105, 0.955), (-0.86, -0.40, -0.25), (0.0, 0.96, -0.15))
        d.pose(Mm, dict(smile=-0.10, lids=0.95 - blink(2.4), yaw=-0.30 + 0.12 * b, nod=0.26, tilt=0.08 * b, gaze=(0, -4)), hands=(h0, h1), hint=(0.80, 0.30, -0.50))
        d.g.hands[0].set((0.15, 0.15, 0.18, 0.22), 0.10), d.g.hands[1].set((0.35, 0.38, 0.42, 0.48), 0.20)
        pup(KX - 0.34, -0.52, 0.0, 0.40, "sit", head=(0.12 + 0.35 * ease(t, T("much") - 0.1, T("much") + 0.2), -0.02, 0.14 * S(1.7 * t)), ears=0.35, tail=(0.2, beat(3.0, 0.8)), lids=1.0 - blink(0.8), look=cam, jaw=0.55, lick=0.5 + 0.5 * S(5 * t))
        F(0, (KX - 0.14, 1.35, 1.75), (KX + 0.1, -0.4, 0.4), 0.6, 24, (0.86, 0.94, 1.0)), F(1, (KX - 1.5, -2.2, 2.2), (KX + 0.2, 0.0, 0.8), 0.9, 62, PALE), F(2, (KX + 1.7, -2.0, 1.6), (KX + 0.4, 0.0, 0.9), 0.8, 26, WARM)
        hero, wide = P(KX + 0.10, -0.20, 0.75), 6.5
    elif w == "growl":
        night(0.75, 0.40, 3.2, 0.42)
        RULE()
        need("room").clo.rotation_euler.z = 1.15
        bed(growl)
        lies(dict(lids=1.10 - blink(0.2), smile=-0.08, gaze=(-12, -10)), 0.62, -0.08, right="chest", left="chest", dz=growl)
        g = ease(t, T("last") + 0.15, T("last") + 0.55)
        q = pup(0.24 + 0.002 * S(80 * t) * g, 0.66, FEET - 0.030 + growl, 0.14, "stand", head=(-0.10 * g, 0.30 * g, 0.0), up=(0, -0.265 - 0.035 * g, 0.405 - 0.105 * g), ears=0.25 - 0.25 * g, tail=(1.45 * g + 0.5, 0.0), lids=1.0 - 0.42 * g, jaw=0.30 * g)
        del q
        F(2, (1.6, -1.6, 1.9), (0.2, 0.8, 0.8), 0.7, 17, ICE), F(3, (1.3, -0.5, 0.40), (0.4, 0.6, 0.25), 0.35, 2.8, COLD), F(4, (0.5, -1.0, 1.3), (0.24, 0.6, 1.05), 0.3, 4.0, PALE)
        hero, wide = P(0.24, 0.55, 0.95), 4.5
    elif w in ("closet", "inside"):
        night(0.75, 0.40, 3.0, 0.42)
        RULE()
        r = need("room")
        c0 = T("closed") - 0.10
        k = min(1.0, max(0.0, (t - c0) / (T("inside") + 0.95 - c0)))
        if w == "closet":
            r.clo.rotation_euler.z = 1.15 - 0.15 * max(0.0, (t - c0) / (T("quietly") + 0.62 - c0)) ** 1.3
        else:
            r.clo.rotation_euler.z = 1.00 * (1 - min(1.0, max(0.0, (t - t0) / (T("inside") + 0.92 - t0))) ** 1.4)
        del k
        bed(growl)
        if w == "closet":
            pup(0.24, 0.66, FEET - 0.030 + growl, 0.0, "stand", head=(0.0, 0.05, 0.0), up=(0, -0.265, 0.370), ears=0.25, tail=(1.5, 0.0), lids=0.8)
            F(2, (1.3, 0.3, 2.3), (0.65, -2.3, 1.1), 0.6, 22, ICE), F(3, (-0.8, -0.6, 1.8), (0.65, -2.3, 1.0), 0.4, 14, WARM), F(4, (0.9, 1.0, 1.9), (0.24, 0.9, 1.0), 0.3, 3.0, ICE)
            hero, wide = P(0.65, -2.28, 1.0), 6.0
        else:
            lies(dict(lids=1.12, smile=-0.10), 0.50, 0.0, right="chest", left="chest", dz=growl)
            pup(0.24, 0.62, FEET - 0.030 + growl, -0.12, "stand", head=(0.0, 0.05, 0.0), up=(0, -0.265, 0.370), ears=0.25, tail=(1.5, 0.0), lids=0.85, jaw=0.16)
            F(2, (1.4, -1.0, 2.2), (0.24, 0.8, 0.9), 0.6, 22, ICE), F(3, (-0.9, -0.8, 1.8), (0.24, 0.8, 0.9), 0.4, 12, WARM), F(4, (0.2, -1.4, 0.4), (0.24, 0.5, 0.25), 0.4, 3.5, COLD)
            hero, wide = P(0.24, 0.5, 0.95), 6.0
    st.hero = V3(hero)
    d = st.cam_o.data.dof
    st.f0 = st.f0 or d.aperture_fstop
    d.aperture_fstop = st.f0 * wide * 1.5
    d.focus_distance = focus(st, f)


WALK = ((0.80, 0.62, 0.0190, 0.95), (1.02, 0.28, 0.0190, 1.10), (1.30, 0.44, 0.0190, 1.30), (1.52, 0.06, 0.0190, 1.45), (1.82, 0.20, 0.0025, 1.57), (2.02, -0.22, 0.0025, 1.57), (2.22, 0.06, 0.0025, 1.57))


def movers(st):
    import bpy
    for k in st.make:
        if k not in st.got:
            st.got[k] = st.make[k]()
    bpy.context.view_layer.update()
    import biscuit as M
    g = st.got
    ok = lambda obs: [o for o in obs if o.type in ("MESH", "CURVE")]    # noqa: E731
    r = g["room"]
    return dict(me=ok(g["me"].objs()), pup=ok(g["pup"].objs()), mom=ok(g["mom"].objs()), ball=[g["ball"].o], ton=[g["ton"].o], arm=[g["arm"].h.ob], bed=ok(M.fam(g["bed"].root)), door=ok(M.fam(r.dor)), clo=ok(M.fam(r.clo)),
                tail=[o for o, _ in g["tail"].p]), ("fill", "bi_puf", "bi_dust", "bs_f", "bi_pud", "bi_step")

CAPS = []
RIDE = [("far-0.05", "down2-0.62", 0.5)]
BLACK = []
PAIRS = (("me", "pup"), ("mom", "pup"), ("ball", "me"), ("ball", "pup"), ("ton", "pup"), ("tail", "pup"), ("me", "bed"), ("pup", "bed"), ("ton", "bed"), ("tail", "bed"), ("arm", "bed"))
ONE, LOOP = dict(loop=False, fade=0.2, fadein=0.002), dict(fade=0.05, fadein=0.03)
_VO = json.loads((Path(__file__).resolve().parents[3] / "assets/horror/twodogs_vo.json").read_text())["marks"]


def _at(x):
    """Seconds of a mark such as "wagged+0.95"."""
    m, _, d = x.partition("+") if "+" in x else x.partition("-")
    return (0.0 if m == "0" else _VO[m]) + float(d or 0) * (-1 if "-" in x and "+" not in x else 1)


def one(name, at, long, vol, hit=0.0, **k):
    m, _, d = at.partition("+") if "+" in at else at.partition("-")
    d = (float(d or 0) * (-1 if "-" in at and "+" not in at else 1)) - hit
    return (name, f"{m}{d:+.3f}", f"{m}{d + long:+.3f}", vol, dict(ONE, **k))


def box(at, to, vol, bar=0, fade=0.5, fadein=0.01, **k):
    """The musical box; bar: 0..11, 1.32 s each."""
    return ("box88", at, to, vol, dict(loop=False, start=0.02 + 1.32 * bar, fade=fade, fadein=fadein, **k))


def low(at, to, vol, bar=0, fade=0.9, fadein=0.05, **k):
    """The same tune, from under the bed; bar: 0..11, 2.772 s each."""
    return ("low88", at, to, vol, dict(loop=False, start=0.02 + 2.772 * bar, fade=fade, fadein=fadein, **k))


ROOM = lambda a, b, v=0.18, start=0.0, **k: ("room88", a, b, v, dict(LOOP, start=start, **k))    # noqa: E731
BIG = lambda a, b, v=0.20, **k: ("breath88", a, b, v, dict(LOOP, start=_at(a) % 3.307, **dict(dict(fadein=0.25, fade=0.25), **k)))    # noqa: E731  in time with the bed
WAG = lambda a, b, v=0.24, big=False, **k: ("wagb88" if big else "wag88", a, b, v, dict(LOOP, start=_at(a) % 0.38462, **k))    # noqa: E731  in time with the tails

MIX = [
    # I have two dogs
    ROOM("0", "a2-0.12", 0.16, 0.4), box("0+0.05", "b1-0.35", 0.24, 0, 0.9), BIG("0", "a2-0.12", 0.14, fadein=0.05), WAG("0", "a2-0.12", 0.26), WAG("0", "a2-0.12", 0.24, True), one("pant88", "0+0.30", 2.0, 0.10),
    # this is Biscuit
    ROOM("a2-0.12", "every-0.12", 0.15, 5.0), WAG("a2-0.12", "every-0.12", 0.22), one("yip88", "biscuit1+0.62", 0.9, 0.30), one("pant88", "a2-0.10", 1.7, 0.12),
    # and he licks it
    ROOM("every-0.12", "b1-0.20", 0.17, 7.0), BIG("every-0.12", "b1-0.20", 0.18), one("wool_coat", "hang-0.75", 1.1, 0.12), one("lick88", "licks+0.02", 1.7, 0.34, 0.05, lp=2600),
    # something licked my hand
    ROOM("b1-0.20", "b2-0.20", 0.20, 2.0), BIG("b1-0.20", "b2-0.20", 0.26), low("b1-0.10", "biscuit2-0.40", 0.20, 0, 0.6), one("lickb88", "licked1-0.42", 2.0, 0.60, 0.05), one("breath_in", "licked1+1.55", 1.2, 0.14), low("asleep+0.20", "b2-0.15", 0.20, 3, 0.7),
    # if I did, it would know that I knew
    ROOM("b2-0.20", "b3-0.10", 0.17, 8.0), BIG("b2-0.20", "b3-0.10", 0.34), low("b2+0.10", "b3-0.15", 0.22, 4, 0.7),
    # good boy
    ROOM("b3-0.10", "b4-0.15", 0.17, 1.0), BIG("b3-0.10", "b4-0.15", 0.26), box("good1+0.05", "b4-0.10", 0.16, 4, 0.4),
    # its tongue was cold
    ROOM("b4-0.15", "c1-0.15", 0.17, 4.0), BIG("b4-0.15", "c1-0.15", 0.28), one("lick88", "licked2-0.22", 1.5, 0.60, 0.05), one("lickb88", "tongue+0.02", 1.8, 0.50, 0.05), low("tongue-0.10", "c1-0.25", 0.24, 7, 0.8),
    # Biscuit wakes up, looks over the edge, and wags his tail
    ROOM("c1-0.15", "d1-0.15", 0.17, 6.0), BIG("c1-0.15", "d1-0.15", 0.22), one("yip88", "woke+0.45", 0.9, 0.24), one("paws88", "edge-0.45", 0.7, 0.32, 0.05), one("sniff88", "edge+0.22", 1.4, 0.40),
    WAG("wagged-0.10", "d1-0.15", 0.40), WAG("wagged+1.00", "d1-0.15", 0.50, True, fadein=0.12), box("wagged-0.05", "d1-0.20", 0.24, 0, 0.4),
    # the ball
    ROOM("d1-0.15", "d2-0.15", 0.17, 9.0), BIG("d1-0.15", "rolled1+0.55", 0.24, fade=0.5), one("ball88", "dropped+0.48", 3.2, 0.52, 0.10), one("back88", "rolled2-0.10", 2.2, 0.60), one("wet88", "wet-0.42", 1.4, 0.44), BIG("rolled2+1.10", "d2-0.15", 0.22),
    low("rolled1+1.10", "rolled2-0.15", 0.16, 9, 0.4),
    # as far as I could; something very big ran after it
    ROOM("d2-0.15", "far-0.05", 0.16, 3.0), one("throw88", "threw+0.25", 0.9, 0.55, 0.28), one("halls88", "far-0.05", 2.3, 0.46, 0.02), ROOM("far-0.05", "down2-0.62", 0.12, 5.0, lp=1200), one("rush88", "big1-0.02", 3.0, 0.92, 0.05, fade=0.3), low("far+0.40", "ran-0.02", 0.20, 6, 0.3),
    # and my bed came down
    ROOM("down2-0.62", "d3-0.15", 0.14, 2.5), one("bang88", "down2+0.44", 2.4, 1.0, 0.05, fade=0.5),
    # a tall bed
    ROOM("d3-0.15", "e1-0.15", 0.17, 7.5), box("d3+0.05", "e1-0.20", 0.22, 4, 0.4),
    # I locked the door
    ROOM("e1-0.15", "f1-0.20", 0.18, 0.5), one("bolt88", "locked1-0.18", 1.0, 0.70), one("whine88", "cried1", 2.7, 0.40, 0.05, fade=0.5), low("side-0.30", "f1-0.30", 0.22, 0, 0.6), one("whineb88", "cried2-0.05", 2.6, 0.78, 0.05, fade=0.5),
    # in the morning
    ("dawn", "f1-0.20", "g2-0.12", 0.20, dict(LOOP, start=0.5, fadein=0.3)), BIG("f1-0.20", "g1-0.12", 0.18), box("f1-0.05", "locked2-0.50", 0.22, 6, 0.4), one("paws88", "pillow-0.15", 0.7, 0.20, 0.05), one("latch88", "locked2-0.05", 0.8, 0.30, 0.05), low("tall2-0.75", "g1-0.15", 0.18, 7, 0.4), one("creak88", "tall2-0.60", 1.6, 0.16, 0.0, start=0.4),
    # the rules
    one("splat88", "rules+0.35", 0.9, 0.42, 0.05), box("g1-0.05", "g2-0.10", 0.23, 0, 0.4), BIG("g1-0.12", "sit+0.38", 0.16),
    # sit!
    ("dawn", "g2-0.12", "h1-0.15", 0.17, dict(LOOP, start=4.0)), WAG("g2-0.12", "sit+0.25", 0.22), WAG("g2+0.10", "sit+0.30", 0.22, True), one("bang88", "sit+0.42", 1.9, 0.90, 0.05, fade=0.4), one("yip88", "sit+1.05", 0.8, 0.26),
    # one little dog can't eat that much
    ("kitchen_clock", "h1-0.15", "i1-0.15", 0.13, dict(LOOP, start=1.0)), box("h1-0.10", "i1-0.20", 0.22, 8, 0.4), one("tub88", "much-0.38", 1.6, 0.36, 0.05), one("pant88", "h1-0.10", 2.3, 0.14), ("wag88", "h1-0.15", "i1-0.15", 0.16, dict(LOOP, start=0.2)),
    # they both started to growl
    ROOM("i1-0.15", "k3-0.30", 0.17, 2.0), ("growl88", "last+0.20", "quietly+0.62", 0.36, dict(LOOP, fadein=0.35, fade=0.1)), ("growlb88", "last+0.55", "quietly+0.62", 0.50, dict(LOOP, fadein=0.5, fade=0.1, start=0.3)),
    ("growl88", "quietly+0.62", "inside+0.88", 0.20, dict(LOOP, lp=700, start=2.0, fade=0.04)), ("growlb88", "quietly+0.62", "inside+0.88", 0.34, dict(LOOP, lp=700, start=3.0, fade=0.04)),
    low("notme-0.10", "closed-0.15", 0.22, 3, 0.4), one("creak88", "closed-0.10", 3.95, 0.52, 0.05, fade=0.3), one("latch88", "inside+0.92", 0.75, 0.80, 0.05), one("breath_cold", "inside+0.10", 0.75, 0.12),
    # good boys
    ROOM("k3-0.30", "end", 0.16, 11.0), ("box88", "k3-0.28", "end", 0.24, dict(loop=False, start=14.04, fade=0.1, fadein=0.02)), BIG("k3-0.30", "end", 0.14, fade=0.05), WAG("k3-0.30", "end", 0.26), WAG("k3-0.30", "end", 0.24, True), one("lick88", "boys+0.12", 1.0, 0.30, 0.05, fade=0.1),
]
SOUND = dict(drone=[("0", 0.0), ("a3", 0.0), ("night", 0.10), ("licked1", 0.26), ("asleep", 0.36), ("b2", 0.30), ("knew", 0.36), ("good1", 0.16), ("tongue", 0.28), ("always1", 0.40), ("c1", 0.10), ("wagged-0.1", 0.0), ("wagged+1.0", 0.12), ("d1", 0.06), ("rolled1+0.6", 0.26), ("rolled2", 0.34), ("d2", 0.08),
                    ("big1", 0.40), ("down2-0.6", 0.10), ("down2+0.4", 0.0), ("e1", 0.04), ("side", 0.24), ("cried2", 0.36), ("f1", 0.06), ("tall2", 0.24), ("g1", 0.0), ("sit", 0.0), ("h1", 0.0), ("i1", 0.08), ("last", 0.24), ("notme", 0.30), ("closed", 0.44), ("inside+0.9", 0.50), ("k3-0.3", 0.0), ("end", 0.0)],
             booms=[("asleep+0.05", 0.18), ("down2+0.42", 0.30), ("inside+0.93", 0.22)], heart=[("b2+0.4", "b3-0.3"), ("notme", "closed-0.2")], sting=[])
EP = dict(
    slug="twodogs", look="biscuit", build=build, animate=animate, focus=focus, movers=movers, black_from=None, live=True, camera=_camera(), cap_y=CAPS, ride=RIDE, choices=[],
    spoken={},
    pairs=PAIRS, black=BLACK,
    mix=MIX, sound=SOUND,
    say=[
        dict(id="a1", text="I have two dogs. ... I've only ever seen one of them.", pre=0.40, post=0.45, marks={"two1": "two", "only": "only", "one1": "one"}),
        dict(id="a2", text="This is Biscuit. ... Every night, I let my hand hang off the bed, ... and he licks it.", post=0.35, gain=1.12, marks={"biscuit1": "Biscuit", "every": "Every", "hang": "hang", "licks": "licks"}),
        dict(id="a3", text="That's how I know everything's okay.", post=0.60, gain=1.12, marks={"okay": "okay"}),
        dict(id="b1", text="Then one night, something licked my hand. ... And Biscuit was asleep on my feet.", post=0.75, marks={"night": "night", "licked1": "licked", "biscuit2": "Biscuit", "asleep": "asleep"}),
        dict(id="b2", text="I didn't pull my hand away. ... If I did, it would know that I knew.", post=0.45, marks={"pull": "pull", "know2": "know", "knew": "knew"}),
        dict(id="b3", text="So I said:", post=0.25, gain=1.65, marks={"said1": "said:"}),
        dict(id="k1", voice="biskid", text="Good boy.", post=0.55, marks={"good1": "Good"}),
        dict(id="b4", text="It licked me again. ... Its tongue was cold. ... It had always been cold.", post=0.75, marks={"licked2": "licked", "tongue": "tongue", "always1": "always"}),
        dict(id="c1", text="Biscuit woke up. ... He looked over the edge. ... And he wagged his tail.", post=0.65, marks={"woke": "woke", "edge": "edge", "wagged": "wagged"}),
        dict(id="d1", text="So I dropped his ball. ... It rolled under the bed. ... It rolled back out. ... Wet.", post=0.55, marks={"dropped": "dropped", "rolled1": "rolled", "rolled2": "rolled@2", "wet": "Wet"}),
        dict(id="d2", text="I threw it down the hall, as far as I could. ... Something very big ran after it. ... And my bed came down.", post=0.85, marks={"threw": "threw", "far": "far", "big1": "big", "ran": "ran", "down2": "down@2"}),
        dict(id="d3", text="I'd always thought I just had a tall bed.", post=0.55, marks={"always2": "always", "tall1": "tall"}),
        dict(id="e1", text="I locked the door. ... Biscuit sat there all night and cried. ... And on the other side, something cried back.", post=0.95, gain=1.12, marks={"locked1": "locked", "sat": "sat", "cried1": "cried", "side": "side", "cried2": "cried@2"}),
        dict(id="f1", text="In the morning, the ball was on my pillow. ... The door was still locked. ... And my bed was tall again.", post=0.60, marks={"pillow": "pillow", "locked2": "locked", "tall2": "tall"}),
        dict(id="g1", text="So now we have rules. ... It doesn't come out, and I don't look.", post=0.40, marks={"rules": "rules", "out": "out", "look1": "look"}),
        dict(id="g2", text="We're practicing.", post=0.25, marks={"practicing": "practicing"}),
        dict(id="k2", voice="biskid", text="Sit!", post=1.45, gain=0.8, marks={"sit": "Sit"}),
        dict(id="h1", text="Mom says one little dog can't eat that much.", post=0.60, marks={"mom": "Mom", "much": "much"}),
        dict(id="i1", text="But last night, they both started to growl. ... Not at me. ... At the closet.", post=0.80, marks={"last": "last", "growl": "growl", "notme": "Not", "closet1": "closet"}),
        dict(id="i2", text="And the closet door closed. ... Very quietly. ... From the inside.", post=0.75, marks={"closed": "closed", "quietly": "quietly", "inside": "inside"}),
        dict(id="k3", voice="biskid2", text="Good boys.", post=0.35, marks={"boys": "boys"}),
        dict(id="tip", hold=0.15),
    ],
)


if __name__ == "__main__":
    import dstage
    dstage.main(EP)

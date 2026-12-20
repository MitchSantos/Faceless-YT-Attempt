"""CuboLab: "Quantos ossos um bebê tem?" (a clay baby and VOCÊ side by side, each with a cutaway window into the body).

Facts shown: a newborn has about 300 bones, many of them soft and in parts; as we grow, many fuse; an adult has 206.
The smallest bone is the stirrup (estribo), in the ear, about 3 mm. A baby's skull has soft gaps (moleiras).
The windows are a friendly schematic, not anatomy: a few clay pieces stand for the skeleton (spine, ribs, hips,
legs). The baby's pieces are split, with soft pink bits between them; as it grows they slide together and fuse.
The running counts are animation tallies that land on 206 and about 300. The ear lens is magnified, with a ruler.
Everything is a pure function of the frame index.
    python tools/explainer/ossos.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 45.5
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- facts ----
ADULT, BABY = 206, 300

# ---- timing (keep in step with ossos_overlay.py) ----
T_IN0, T_IN1 = 2.7, 4.5                   # push in to VOCÊ's window
T_CA0, T_CA1 = 4.7, 10.3                  # count VOCÊ's bones: 0 -> 206
T_TB0, T_TB1 = 10.9, 12.7                 # camera over to the baby
T_CB0, T_CB1 = 13.2, 19.6                 # count the baby's bones: 0 -> 300
T_SOFT0, T_SOFT1 = 20.6, 22.8             # the soft parts squish
T_CR0, T_CR1 = 22.8, 24.4                 # camera tilts down to the baby's head (moleiras)
T_W0, T_W1 = 26.0, 27.6                   # back to the wide shot
T_G0, T_G1 = 27.4, 31.8                   # the baby grows up, pieces fuse
T_E0, T_E1 = 32.8, 34.2                   # camera to VOCÊ's ear
T_LENS = 33.6                             # the magnifier pops in
T_RUL0, T_RUL1 = 34.8, 35.8               # the measure climbs the ruler (0 -> 3 mm)
T_B0, T_B1 = 36.4, 37.8                   # back to the wide shot
T_RW0, T_RW1 = 37.6, 38.6                 # rewind: back to the newborn
T_ANS, T_CARD = 38.8, 40.5

# ---- layout ----
XY = 0.98                                 # VOCÊ
XB0, XB1 = -0.80, -0.98                   # the baby (moves over a little as it grows)
S_ADULT, S_BABY = 2.4, 1.38
YOU_COL = (0.05, 0.72, 0.68)
BONE = (0.93, 0.88, 0.76)
SOFTB = (0.96, 0.80, 0.70)
PINK = (0.90, 0.56, 0.58)


def count_curve(x):
    """0..1 eased count: starts slow, runs, settles."""
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def adult_count(t):
    return ADULT * count_curve((t - T_CA0) / (T_CA1 - T_CA0))


def grow(t):
    return kit.ramp(t, T_G0, T_G1) * (1 - kit.ramp(t, T_RW0, T_RW1))


def fuse(t, j, nj):
    """Fusion of group j (staggered across the growth), undone by the rewind."""
    a = T_G0 + 0.4 + (T_G1 - T_G0 - 2.2) * j / max(nj - 1, 1)
    return kit.ramp(t, a, a + 1.6) * (1 - kit.ramp(t, T_RW0, T_RW1))


# ---- proportions: g = 0 newborn, g = 1 adult (local units of kit.person) ----
def props(g):
    Lh = kit.lerp(0.22, 0.30, g)          # legs
    Th = kit.lerp(0.30, 0.38, g)          # torso
    Tw = kit.lerp(0.40, 0.36, g)          # torso width (chubby baby)
    hs = kit.lerp(1.24, 1.0, g)           # head scale
    al = kit.lerp(0.25, 0.34, g)          # arm length
    return Lh, Th, Tw, hs, al


def zmap(z, g):
    """Adult body height z (0 feet .. 0.67 torso top) -> the same spot for proportions g, and the local z factor."""
    Lh, Th, _, _, _ = props(g)
    if z <= 0.30:
        return z * Lh / 0.30, Lh / 0.30
    return Lh + (z - 0.30) * (Th - 0.01) / 0.37, (Th - 0.01) / 0.37


# ---- the schematic skeleton ----
# each piece: dict(b=(x, z, rx, rz, rot), a=(x, z, rx, rz, rot), grp=fusion group or None, kind, count_b, count_a)
def skeleton():
    P = []
    grp = 0
    for k in range(8):                    # vertebrae: 3 parts in the baby, 1 in the adult
        z = 0.348 + 0.039 * k
        P.append(dict(b=(0, z, 0.019, 0.012, 0), a=(0, z, 0.034, 0.0145, 0), grp=grp, kind="bone", cb=True, ca=True))
        for sx in (-1, 1):
            P.append(dict(b=(sx * 0.037, z, 0.012, 0.0105, 0), a=(sx * 0.013, z, 0.022, 0.013, 0), grp=grp, kind="bone",
                          cb=True, ca=False))
        grp += 1
    for z in (0.592, 0.540, 0.488):       # ribs (they do not fuse)
        for sx in (-1, 1):
            P.append(dict(b=(sx * 0.083, z, 0.058, 0.0115, sx * 0.38), a=(sx * 0.083, z, 0.058, 0.0115, sx * 0.38),
                          grp=None, kind="bone", cb=True, ca=True))
    for sx in (-1, 1):                    # hips: 3 parts in the baby, 1 in the adult
        ax, az, arx, arz, art = sx * 0.066, 0.302, 0.060, 0.034, sx * 0.45
        P.append(dict(b=(sx * 0.050, 0.322, 0.030, 0.020, art), a=(ax, az, arx, arz, art), grp=grp, kind="bone", cb=True, ca=True))
        P.append(dict(b=(sx * 0.100, 0.300, 0.022, 0.018, art), a=(sx * 0.080, 0.300, 0.040, 0.024, art), grp=grp, kind="bone",
                      cb=True, ca=False))
        P.append(dict(b=(sx * 0.052, 0.268, 0.024, 0.014, 0), a=(sx * 0.055, 0.290, 0.034, 0.020, art), grp=grp,
                      kind="bone", cb=True, ca=False))
        P.append(dict(b=(sx * 0.072, 0.296, 0.016, 0.010, 0), a=(sx * 0.072, 0.296, 0.0, 0.0, 0), grp=grp, kind="soft",
                      cb=False, ca=False))
        grp += 1
    for sx in (-1, 1):                    # legs: shaft + 2 ends with soft gaps in the baby, one bone in the adult
        x = sx * 0.085
        P.append(dict(b=(x, 0.155, 0.016, 0.062, 0), a=(x, 0.155, 0.017, 0.088, 0), grp=None, kind="bone", cb=True, ca=True))
        for zb, za, zs, g_off in ((0.268, 0.252, 0.236, 0), (0.042, 0.058, 0.074, 1)):
            for dx in (-0.012, 0.012):
                P.append(dict(b=(x + dx, zb, 0.017, 0.017, 0), a=(x + dx, za, 0.020, 0.020, 0), grp=grp, kind="bone",
                              cb=(dx < 0), ca=False))
            P.append(dict(b=(x, zs, 0.020, 0.008, 0), a=(x, zs, 0.0, 0.0, 0), grp=grp, kind="soft", cb=False, ca=False))
            grp += 1
    return P, grp


SKEL, NGRP = skeleton()
ORDER_A = [k for k, p in enumerate(SKEL) if p["ca"]]        # flash order (built top to bottom below)
ORDER_B = [k for k, p in enumerate(SKEL) if p["cb"]]


def _top_down(idx):
    return sorted(idx, key=lambda k: (-round(SKEL[k]["a"][1], 2), SKEL[k]["a"][0]))


ORDER_A, ORDER_B = _top_down(ORDER_A), _top_down(ORDER_B)
# the baby's count crosses each piece at an even pace: piece n flashes when the tally passes (n + 0.5) / len * 300
B_SPEED = BABY / (T_CB1 - T_CB0)


def baby_count(t):
    """Tally of the baby's bones: counts up, then falls to 206 as pieces fuse, back up on the rewind."""
    if t < T_G0:
        return BABY * count_curve((t - T_CB0) / (T_CB1 - T_CB0))
    fz = sum(fuse(t, j, NGRP) for j in range(NGRP)) / NGRP
    return BABY - (BABY - ADULT) * fz


def flash_time(order, n, T0, T1, total):
    """The time the tally passes piece n of the order (inverse of count_curve by bisection)."""
    goal = (n + 0.5) / len(order)
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if count_curve(mid) < goal:
            lo = mid
        else:
            hi = mid
    return T0 + lo * (T1 - T0)


FLASH_A = {k: flash_time(ORDER_A, n, T_CA0, T_CA1, ADULT) for n, k in enumerate(ORDER_A)}
FLASH_B = {k: flash_time(ORDER_B, n, T_CB0, T_CB1, BABY) for n, k in enumerate(ORDER_B)}


# ---- helpers ----
def blob(name, loc, radii, m, seg=24):
    o = kit.ball(name, loc, 1.0, m, seg)
    o.scale = radii
    return o


def torus(name, loc, R, r, m, rot=(math.pi / 2, 0, 0), maj=48, mino=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj, minor_segments=mino,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def bone_mat():
    """Clay whose colour is the object's colour and whose teal glow is the object's alpha (the count flash)."""
    m = kit.color_mat("bones")
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = next(n for n in nt.nodes if n.type == "OBJECT_INFO")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 2.2
    nt.links.new(oi.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*YOU_COL, 1)
    return m


def parent(objs, root):
    for o in objs:
        o.parent = root


def make_window(M, root, inner):
    """Dark cutaway panel plus a 4-bar clay frame, built at adult size; posed per frame by pose_window."""
    panel = box("win", (0, -0.122, 0.33), (0.32, 0.056, 0.60), inner, 0.012)
    bars = [box("winBar", (0, -0.125, 0.0), (0.37, 0.07, 0.03), M["trim"], 0.012),
            box("winBar", (0, -0.125, 0.0), (0.37, 0.07, 0.03), M["trim"], 0.012),
            box("winBar", (0, -0.125, 0.0), (0.03, 0.07, 0.62), M["trim"], 0.012),
            box("winBar", (0, -0.125, 0.0), (0.03, 0.07, 0.62), M["trim"], 0.012)]
    parent([panel] + bars, root)
    return dict(panel=panel, bars=bars)


def pose_window(w, g):
    _, Th, Tw, _, _ = props(g)
    z0, z1 = 0.035, zmap(0.645, g)[0]
    hw = Tw / 2 - 0.02
    h = z1 - z0
    w["panel"].location = (0, -0.122, (z0 + z1) / 2)
    w["panel"].scale = (2 * hw / 0.32, 1, h / 0.60)
    top, bot, left, right = w["bars"]
    top.location, top.scale = (0, -0.125, z1 + 0.012), ((2 * hw + 0.05) / 0.37, 1, 1)
    bot.location, bot.scale = (0, -0.125, z0 - 0.012), ((2 * hw + 0.05) / 0.37, 1, 1)
    left.location, left.scale = (-hw - 0.012, -0.125, (z0 + z1) / 2), (1, 1, (h + 0.05) / 0.62)
    right.location, right.scale = (hw + 0.012, -0.125, (z0 + z1) / 2), (1, 1, (h + 0.05) / 0.62)


def estribo_mesh(name, m):
    """A clay stirrup: an arch on an oval footplate with a little head on top. About 1 tall, in the xz plane."""
    import bmesh
    o = torus(name + "Arch", (0, 0, 0), 0.30, 0.075, m, (math.pi / 2, 0, 0), 40, 10)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.02], context="VERTS")
    for v in bm.verts:                     # mesh y is world up (the torus is turned to face the camera)
        v.co.y *= 2.1
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    foot = blob(name + "Foot", (0, 0, -0.02), (0.42, 0.13, 0.085), m, 24)
    head = blob(name + "Head", (0, 0, 0.73), (0.11, 0.10, 0.11), m, 16)
    neck = blob(name + "Neck", (0, 0, 0.66), (0.07, 0.07, 0.07), m, 12)
    return [o, foot, head, neck]


# ---- the figures ----
def make_figure(M, rng, you, bones_m, inner, crown_mats=None):
    if you:
        fig = kit.person(M, rng, you=True)
    else:
        fig = kit.person(M, rng, shirt=mat("onesie", (0.86, 0.72, 0.40)))
        for leg in ("legL", "legR"):
            fig["parts"][leg].data.materials[0] = M["white"]          # a nappy
    root = fig["root"]
    fig["win"] = make_window(M, root, inner)
    fig["bones"] = []
    soft_m = mat("softPink", PINK)
    for p in SKEL:
        if not you or p["kind"] == "bone":
            o = blob("bone", (0, 0, 0), (1, 1, 1), bones_m if p["kind"] == "bone" else soft_m, 20)
            o.parent = root
            fig["bones"].append((p, o))
    ex = []
    if you:
        ear = blob("ear", (0.232, 0.0, 0.85), (0.045, 0.075, 0.095), M["skin"][1], 20)
        ex.append(ear)
        fig["ear"] = ear
    else:
        cheek_m = mat("cheekB", (0.94, 0.58, 0.52))
        fig["cheeks"] = [blob("cheek", (0, 0, 0), (1, 1, 1), cheek_m, 16) for _ in range(2)]
        paci_m = mat("paci", (0.56, 0.66, 0.78))
        shield = blob("paciShield", (0, 0, 0), (1, 1, 1), paci_m, 20)
        ring = torus("paciRing", (0, 0, 0), 1.0, 0.28, M["white"], (math.pi / 2, 0, 0), 32, 10)
        fig["paci"] = (shield, ring)
        # the crown window: a soft pink pad with 4 skull plates on it (the gaps between them are the moleiras)
        pad = box("crownPad", (0, 0, 0), (0.36, 0.33, 0.03), crown_mats[0], 0.012)
        rim = box("crownRim", (0, 0, 0), (0.40, 0.37, 0.024), M["trim"], 0.01)
        plates = [box("plate", (0, 0, 0), (0.15, 0.135, 0.03), crown_mats[1], 0.04) for _ in range(4)]
        fig["crown"] = (pad, rim, plates)
        ex += fig["cheeks"] + [shield, ring, pad, rim] + plates
    parent(ex, root)
    return fig


def pose_figure(fig, loc, g, t, s_root, turn=0.0, sway=0.0, hop=0.0, flash=None, soft=0.0, crown_open=1.0):
    """Proportions, window, bones and extras for growth g (0 newborn .. 1 adult)."""
    root, P = fig["root"], fig["parts"]
    Lh, Th, Tw, hs, al = props(g)
    root.location = (loc[0], loc[1], 0.03 + hop)
    root.rotation_euler = (0, sway, turn)
    root.scale = (s_root, s_root, s_root)
    for leg, sx in (("legL", -1), ("legR", 1)):
        P[leg].location = (sx * 0.085 * Tw / 0.36, 0, Lh / 2)
        P[leg].scale = (Tw / 0.36, 1, Lh / 0.30)
    ttop = Lh - 0.01 + Th
    P["torso"].location = (0, 0, Lh - 0.01 + Th / 2)
    P["torso"].scale = (Tw / 0.36, 1, Th / 0.38)
    for a, sx in (("armL", -1), ("armR", 1)):
        P[a].location = (sx * (Tw / 2 + 0.055), 0, ttop - 0.03 - al / 2)
        P[a].scale = (1, 1, al / 0.34)
    hb = ttop
    P["head"].location = (0, 0, hb + 0.19 * hs)
    P["head"].scale = (hs, hs, hs)
    eye = hs * (1.0 + 0.22 * (1 - g))
    for e, sx in (("eyeL", -1), ("eyeR", 1)):
        P[e].location = (sx * 0.10 * hs, -0.202 * hs, hb + 0.20 * hs)
        P[e].scale = (eye, 1, eye)
    hair = kit.ramp(g, 0.45, 0.85) if "crown" in fig else 1.0
    P["hair"].location = (0, 0.02 * hs, hb + 0.39 * hs + 0.01 * (1 - hair))
    P["hair"].scale = (hs, hs, hs * hair) if hair > 0.01 else (0, 0, 0)
    if "arrow" in P:
        P["arrow"].location = (0, 0, 1.29 + 0.03 * math.sin(t * 5.0))
        P["arrow"].scale = (0.6, 0.6, 0.6)
    if "ear" in fig:
        fig["ear"].location = (0.232 * hs, 0.0, hb + 0.18 * hs)

    pose_window(fig["win"], g)
    _, _, Tw_a, _, _ = props(1.0)
    wx = Tw / Tw_a
    for p, o in fig["bones"]:
        if "crown" in fig:
            f = fuse(t, p["grp"], NGRP) if p["grp"] is not None else g
            st = [kit.lerp(a, b, f) for a, b in zip(p["b"], p["a"])]
        else:
            f = 1.0
            st = list(p["a"])
        x, z, rx, rz, rot = st
        zz, kz = zmap(z, g)
        if rx < 0.002 or rz < 0.0015:
            o.scale = (0, 0, 0)
            continue
        wob = 0.0
        if soft > 0 and "crown" in fig and p["grp"] is not None:
            wob = soft * 0.16 * math.sin(t * 13 + 2.1 * p["grp"] + 7 * x) * (1 - f)
        o.location = (x * wx, -0.157 - (0.004 if abs(rot) > 0 else 0.0), zz)
        o.rotation_euler = (0, rot, 0)
        o.scale = (rx * wx * (1 + wob), 0.010, rz * max(kz, 0.75) * (1 - 0.6 * wob))
        if p["kind"] == "bone":
            col = tuple(kit.lerp(c0, c1, f) for c0, c1 in zip(SOFTB, BONE)) if "crown" in fig else BONE
            fl = 0.0
            if flash is not None and id(p) in flash:
                t0 = flash[id(p)]
                fl = max(0.0, 1 - abs(t - t0 - 0.12) / 0.45) if t >= t0 - 0.33 else 0.0
                fl = fl * fl * (3 - 2 * fl)
            o.color = (*[kit.lerp(c, a * 1.25, 0.55 * fl) for c, a in zip(col, YOU_COL)], fl)
    if "crown" in fig:
        sh, ring = fig["paci"]
        ps = (1 - kit.ramp(g, 0.1, 0.4)) * hs
        if ps < 0.01:
            sh.scale = ring.scale = (0, 0, 0)
        else:
            sh.location = (0, -0.212 * hs, hb + 0.075 * hs)
            sh.scale = (0.085 * ps, 0.02 * ps, 0.05 * ps)
            ring.location = (0, -0.235 * hs, hb + 0.06 * hs)
            ring.scale = (0.04 * ps, 0.04 * ps, 0.04 * ps)
        for c, sx in zip(fig["cheeks"], (-1, 1)):
            cs = hs * (1 - 0.6 * g)
            c.location = (sx * 0.165 * hs, -0.199 * hs, hb + 0.10 * hs)
            c.scale = (0.045 * cs, 0.01 * cs, 0.028 * cs)
        pad, rim, plates = fig["crown"]
        cv = 1 - kit.ramp(g, 0.5, 0.85)                       # the window gives way to hair as it grows up
        top = hb + 0.38 * hs
        if cv < 0.01:
            for o in (pad, rim, *plates):
                o.scale = (0, 0, 0)
        else:
            pad.location, pad.scale = (0, 0, top + 0.003), (hs * cv, hs * cv, 1)
            rim.location, rim.scale = (0, 0, top - 0.002), (hs * cv, hs * cv, 1)
            close = 1 - crown_open                            # 0 = newborn gaps, 1 = closed
            for pl, (sx, sy) in zip(plates, ((-1, -1), (1, -1), (-1, 1), (1, 1))):
                gap = kit.lerp(0.024, 0.0, close)
                px, py = 0.075 + gap, 0.0675 + gap
                k = kit.lerp(1.0, 1.04, close)
                pl.location = (sx * px * hs * cv, sy * py * hs * cv, top + 0.02)
                pl.scale = (hs * cv * k, hs * cv * k, 1)


def build():
    rng = random.Random(47)
    sc, M = kit.start("B")
    kit.slab(M, 6.4, 2.6, top=M["floor"][0])
    box("backwall", (0, 3.6, 9), (60, 0.4, 24), mat("backwall", (0.40, 0.31, 0.27)), 0.0)
    # a growth chart on a stand behind the two (a friendly clinic prop)
    board = mat("board", (0.90, 0.84, 0.70))
    box("chart", (-0.15, 1.05, 1.75), (0.62, 0.08, 3.3), board, 0.04)
    box("chartFoot", (-0.15, 1.05, 0.06), (0.9, 0.5, 0.12), M["baseB"], 0.04)
    for k in range(13):
        w = 0.30 if k % 4 == 0 else 0.16
        box("tick", (-0.15 - 0.31 + w / 2 + 0.02, 1.005, 0.25 + 0.25 * k), (w, 0.02, 0.035), M["dark"], 0.008)
    stripe = mat("stripe", (0.62, 0.70, 0.56))
    box("chartStripe", (-0.15 + 0.19, 1.005, 1.75), (0.12, 0.02, 3.1), stripe, 0.01)
    # a plant and a stool to dress the set
    pot = mat("pot", (0.70, 0.40, 0.28))
    kit.cyl("pot", (2.55, 0.6, 0.22), 0.26, 0.42, pot, 24)
    for k, (dx, dz, s) in enumerate(((0, 0.75, 0.30), (-0.16, 0.62, 0.22), (0.17, 0.66, 0.24), (0.05, 0.98, 0.18))):
        blob("leaf", (2.55 + dx, 0.6, dz), (s, s * 0.8, s), M["leaf"], 20)
    box("books", (-2.55, 0.55, 0.11), (0.7, 0.5, 0.18), M["red"], 0.04)
    box("books", (-2.55, 0.55, 0.29), (0.62, 0.46, 0.16), mat("bookB", (0.36, 0.48, 0.66)), 0.04)
    box("books", (-2.55, 0.55, 0.45), (0.66, 0.48, 0.15), M["shirt"][0], 0.04)

    bones_m = bone_mat()
    inner = mat("inner", (0.13, 0.17, 0.24), 0.9)
    crown_pad = mat("crownPad", PINK)
    crown_plate = mat("crownPlate", (0.95, 0.86, 0.74))
    you = make_figure(M, rng, True, bones_m, inner)
    baby = make_figure(M, rng, False, bones_m, inner, (crown_pad, crown_plate))
    for p, o in baby["bones"]:
        o.color = (*SOFTB, 0.0)
    for p, o in you["bones"]:
        o.color = (*BONE, 0.0)

    # the magnifier by VOCÊ's ear: lens frame, dark inside, the stirrup (estribo), a ruler, dots to the ear
    lens_in = mat("lensIn", (0.13, 0.17, 0.24), 0.9)
    ring = torus("lensRing", (0, 0, 0), 0.40, 0.055, M["trim"], (math.pi / 2, 0, 0), 64, 14)
    disc = kit.cyl("lensDisc", (0, 0.03, 0), 0.40, 0.04, lens_in, 48, (math.pi / 2, 0, 0))
    handle = box("lensHandle", (0.36, 0.02, -0.36), (0.09, 0.07, 0.34), M["shelf"], 0.03, rot=0)
    handle.rotation_euler = (0, -math.pi / 4, 0)
    est_m = mat("estribo", (0.93, 0.88, 0.76), emit=YOU_COL, strength=0.0)
    est = estribo_mesh("est", est_m)
    est_g = kit.group("estG", est, (0, 0, 0))
    est_g.location = (-0.07, -0.035, -0.13)
    est_g.scale = (0.33, 0.33, 0.33)
    rul_m = mat("ruler", (0.86, 0.72, 0.40))
    rx = 0.17
    ruler = [box("ruler", (rx, -0.03, -0.01), (0.07, 0.025, 0.36), rul_m, 0.01)]
    for k in range(4):
        ruler.append(box("rtick", (rx - 0.02, -0.045, -0.17 + 0.32 * k / 3), (0.05, 0.012, 0.012), M["dark"], 0.003))
    meter = box("meter", (rx, -0.05, -0.17), (0.085, 0.014, 0.02), M["accent_glow"], 0.004)
    lens = kit.group("lens", [ring, disc, handle, est_g, meter] + ruler, (0, 0, 0))
    dots = [blob("dot", (0, 0, 0), (1, 1, 1), M["trim"], 12) for _ in range(3)]

    key = M["_key"]
    key.location = (-9, -13, 16)
    key.data.energy, key.data.size = 3300, 8.0
    key.rotation_euler = (V((0.3, 0, 1.6)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 800, (1.0, 0.9, 0.8), 5.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (6.0, -12, 2.0)
    o.rotation_euler = (V((0.5, 0, 1.2)) - o.location).to_track_quat("-Z", "Y").to_euler()
    flash_a = {id(SKEL[k]): v for k, v in FLASH_A.items()}
    flash_b = {id(SKEL[k]): v for k, v in FLASH_B.items()}
    return sc, dict(M=M, you=you, baby=baby, lens=lens, meter=meter, est_m=est_m, dots=dots, fa=flash_a, fb=flash_b)


def baby_x(g):
    return kit.lerp(XB0, XB1, g)


def pose(sc, O, i):
    t = i / FPS
    M, you, baby = O["M"], O["you"], O["baby"]
    g = grow(t)
    xb = baby_x(g)
    sb = kit.lerp(S_BABY, S_ADULT, g)

    # VOCÊ: looks at the baby now and then, hops at the answer
    hop = 0.0
    for t0, hh in ((T_ANS, 0.16), (T_ANS + 0.55, 0.11)):
        if t0 <= t <= t0 + 0.5:
            hop += hh * math.sin(math.pi * (t - t0) / 0.5)
    look = kit.ramp(t, T_TB0, T_TB0 + 0.6) * (1 - kit.ramp(t, T_CR0, T_CR0 + 0.6)) \
        + kit.ramp(t, T_G0, T_G0 + 0.6) * (1 - kit.ramp(t, T_G1 - 0.4, T_G1 + 0.2)) \
        + kit.ramp(t, T_RW0, T_RW0 + 0.5) * (1 - kit.ramp(t, T_CARD, T_CARD + 0.6))
    ear_turn = kit.ramp(t, T_E0, T_E1) * (1 - kit.ramp(t, T_B0, T_B1))
    turn = -0.42 * min(look, 1.0) - 0.50 * ear_turn      # shows the camera its ear for the close-up
    pose_figure(you, (XY, 0.0), 1.0, t, S_ADULT, turn=turn, hop=hop, flash=O["fa"])
    a_s = 0.6 * (1 - ear_turn)                            # the arrow steps aside for the ear close-up
    you["parts"]["arrow"].scale = (a_s, a_s, a_s) if a_s > 0.01 else (0, 0, 0)

    # the baby: a gentle sway, squishy soft parts, bones flash as they are counted
    sway = 0.04 * math.sin(t * 1.9) * (1 - g)
    soft = kit.ramp(t, T_SOFT0, T_SOFT0 + 0.3) * (1 - kit.ramp(t, T_SOFT1 - 0.3, T_SOFT1))
    soft = max(soft, 0.35 * kit.ramp(t, 0.0, 0.01) * (1 - kit.ramp(t, 2.2, 2.6)))
    bhop = 0.0
    for t0 in (T_ANS, T_ANS + 0.5):
        if t0 <= t <= t0 + 0.42:
            bhop += 0.08 * math.sin(math.pi * (t - t0) / 0.42)
    crown_open = 1 - kit.ramp(t, T_G0 + 1.0, T_G0 + 3.0) * (1 - kit.ramp(t, T_RW0, T_RW1))
    pose_figure(baby, (xb, 0.0), g, t, sb, turn=0.10 * (1 - g), sway=sway, hop=bhop, flash=O["fb"], soft=soft,
                crown_open=crown_open)

    # the magnifier
    bpy.context.view_layer.update()
    ear_w = you["root"].matrix_world @ you["ear"].location
    lens_s = kit.pop(t, T_LENS, 0.35) * (1 - kit.ramp(t, T_B0, T_B0 + 0.4))
    lc = V((XY + 1.08, -0.75, 1.70))
    lens = O["lens"]
    if lens_s < 0.01:
        lens.scale = (0, 0, 0)
    else:
        lens.location = lc
        lens.scale = (1.15 * lens_s,) * 3
        lens.rotation_euler = (0, 0.0, math.radians(4))
    mk = kit.ramp(t, T_RUL0, T_RUL1)
    O["meter"].location = (0.17, -0.05, -0.17 + 0.32 * mk)
    est_glow = kit.ramp(t, T_LENS + 0.5, T_LENS + 1.0) * (1 - kit.ramp(t, T_RUL1 + 0.3, T_RUL1 + 1.0))
    O["est_m"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.9 * est_glow
    for n, dt in enumerate(O["dots"]):
        s = kit.pop(t, T_LENS + 0.15 + 0.08 * n, 0.25) * (1 - kit.ramp(t, T_B0, T_B0 + 0.3))
        if s < 0.01:
            dt.scale = (0, 0, 0)
            continue
        q = ear_w.lerp(lc + V((-0.40, 0.0, 0.26)), (n + 1) / 4)
        dt.location = q
        dt.scale = (0.035 * s,) * 3

    # camera: wide hook, push to VOCÊ, over to the baby, down to its head, wide for growing up, the ear, wide
    tg, fh, el, az = V((0.05, 0.0, 1.62)), 5.9, 12.0, -90.0
    fh -= 0.25 * kit.ramp(t, 0, T_IN0)
    k = kit.ramp(t, T_IN0, T_IN1)
    tg, fh = tg.lerp(V((XY, 0.0, 1.30)), k), kit.lerp(fh, 4.4, k)
    fh -= 0.15 * kit.ramp(t, T_IN1, T_TB0)
    k = kit.ramp(t, T_TB0, T_TB1)
    tg, fh = tg.lerp(V((XB0, 0.0, 0.66)), k), kit.lerp(fh, 2.6, k)
    k = kit.ramp(t, T_CR0, T_CR1)
    crown_w = V((XB0, 0.0, 0.03 + S_BABY * (props(0)[0] - 0.01 + props(0)[1] + 0.38 * props(0)[3])))
    tg, fh, el = tg.lerp(crown_w + V((0, 0.0, -0.08)), k), kit.lerp(fh, 1.75, k), kit.lerp(el, 52.0, k)
    k = kit.ramp(t, T_W0, T_W1)
    tg, fh, el = tg.lerp(V((0.0, 0.0, 1.62)), k), kit.lerp(fh, 6.5, k), kit.lerp(el, 12.0, k)
    k = kit.ramp(t, T_E0, T_E1)
    ear_tg = V((XY + 0.45, -0.3, 1.90))
    tg, fh, az = tg.lerp(ear_tg, k), kit.lerp(fh, 3.7, k), kit.lerp(az, -86.0, k)
    k = kit.ramp(t, T_B0, T_B1)
    tg, fh, az = tg.lerp(V((0.0, 0.0, 1.55)), k), kit.lerp(fh, 6.4, k), kit.lerp(az, -90.0, k)
    k = kit.ramp(t, T_CARD - 0.4, T_CARD + 1.4)
    tg, fh = tg.lerp(V((0.0, 0.0, 1.30)), k), kit.lerp(fh, 7.0, k)
    fh -= 0.15 * kit.ramp(t, T_ANS, T_CARD)
    # focus: on whoever the shot is about
    f_you = V((XY, -0.3, 1.0))
    f_baby = V((xb, -0.3, 0.7))
    fb_w = kit.ramp(t, T_TB0, T_TB1) * (1 - kit.ramp(t, T_W0, T_W1))
    focus = f_you.lerp(f_baby, fb_w)
    focus = focus.lerp(crown_w, kit.ramp(t, T_CR0, T_CR1) * (1 - kit.ramp(t, T_W0, T_W1)))
    wide = (1 - kit.ramp(t, T_IN0, T_IN1)) + kit.ramp(t, T_W0, T_W1) * (1 - kit.ramp(t, T_E0, T_E1)) + kit.ramp(t, T_B0, T_B1)
    focus = focus.lerp(V((0.0, -0.3, 1.0)), min(1.0, wide))
    focus = focus.lerp(lc, kit.ramp(t, T_E0, T_E1) * (1 - kit.ramp(t, T_B0, T_B1)))
    kit.aim(M, tg, az=az, el=el, dist=40.0, lens=36.0 * 40.0 / fh, focus=focus)
    M["_cam"].data.dof.aperture_fstop = 1.6 if wide < 0.5 else 2.6

    bpy.context.view_layer.update()

    def wp(fig, local):
        return tuple(fig["root"].matrix_world @ V(local))
    Lh, Th, Tw, hs, al = props(g)
    hb = Lh - 0.01 + Th
    soft_pt = wp(baby, (0.085 * Tw / 0.36 * 0 + Tw / 0.36 * 0.085, -0.16, zmap(0.236, g)[0]))
    gap_pt = wp(baby, (0, -0.06 * hs, hb + 0.40 * hs))
    lens_top = tuple(lc + V((0, 0, 0.52)))
    ruler_top = tuple(lc + V((0.22, -0.08, 0.20)))
    return {"pts": {"you": wp(you, (0, 0, 1.29)), "baby": wp(baby, (0, 0, hb + 0.52 * hs)),
                    "babyWin": wp(baby, (0, -0.16, zmap(0.66, g)[0])), "youWin": wp(you, (0, -0.16, 0.68)),
                    "soft": soft_pt, "gap": gap_pt, "lens": lens_top, "ruler": ruler_top,
                    "lensLow": tuple(lc + V((0, 0, -0.54)))},
            "adult": round(adult_count(t), 2), "baby": round(baby_count(t), 2), "g": round(g, 3),
            "mm": round(3.0 * mk, 3), "lens": round(lens_s, 3)}


if __name__ == "__main__":
    kit.run(build, pose, N)

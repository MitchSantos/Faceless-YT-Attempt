"""CuboLab: "Quantos blocos tem a Grande Pirâmide?" (a clay pyramid going up on the desk, block by block).

Facts shown: the Great Pyramid of Giza (Egito) has about 2,3 million stone blocks, about 2,5 tonnes each on
average; it was about 146 m tall when finished; it was built about 4.500 years ago, in about 20 years. 2,3 million
blocks in 20 years is about 315 blocks a day: on a 10-hour workday, about one block every 2 minutes. It was the
tallest structure made by people for about 3.800 years.
The model is stepped: 12 layers of clay blocks (the outer ring of each layer, around one core slab). The block
counter maps the model's built volume onto the real 2,3 million, and the year chip follows the counter (a steady
315 blocks a day). Crews push blocks up an earth ramp on the right side; the ramp comes down when the top is on.
The hook shows the pyramid half built, then cuts back to the empty desk and one block next to VOCÊ.
    python tools/explainer/piramide.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

END = 46.5
N = int(END * FPS)
V = kit.Vector
bpy = kit.bpy

# ---- timing (keep in step with piramide_overlay.py) ----
T_CUT = 3.0                     # the half-built hook cuts back to the empty desk
T_ONE = 3.25                    # the single block pops in next to VOCÊ
T_PULL0, T_PULL1 = 7.4, 10.6    # camera pulls out from VOCÊ to the whole site
T_B0, T_B1 = 6.8, 38.4          # the build: first block of layer 1 .. the capstone
T_RAMP0, T_RAMP1 = 19.4, 22.0   # camera in to the ramp ("1 bloco a cada 2 minutos")
T_RBACK0, T_RBACK1 = 26.0, 28.8 # ...and back out
T_DOWN0, T_DOWN1 = 38.9, 40.6   # the ramp comes down
T_ANS, T_TALL, T_CARD = 38.6, 40.2, 41.5
TOTAL = 2_300_000

# ---- the pyramid ----
NL = 12                         # layers; layer k has n = 12 - k blocks a side
B, HL = 0.55, 0.35              # block footprint and layer height (146 m / 230 m: the real slope)
CX, CY = -0.6, 0.9              # centre of the pyramid
CELLS = [(NL - k) ** 2 for k in range(NL)]
SUMC = sum(CELLS)               # 650 cells in the model = 2,3 million real blocks
WEIGHT = [(NL - k) ** 1.35 for k in range(NL)]
H_TOP = NL * HL


def _build_windows():
    tot, w, t = sum(WEIGHT), [], T_B0
    for k in range(NL):
        d = (T_B1 - T_B0) * WEIGHT[k] / tot
        w.append((t, t + d))
        t += d
    return w


BUILD = _build_windows()
HOOK = [(-100.0, -99.0)] * 6 + [(-2.4, 4.8)] + [(1e3, 1e3 + 1)] * (NL - 7)   # hook: layers 1-6 done, 7 going up


def ring(n):
    """The border cells of an n x n layer, front-left corner first, round the front, right, back and left."""
    if n == 1:
        return [(0, 0)]
    out = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, n)]
    out += [(i, n - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(n - 2, 0, -1)]
    return out


def block_t(win, k, m, nm):
    ta, tb = win[k]
    return ta + (tb - ta) * (0.06 + 0.88 * m / max(nm - 1, 1))


def layer_p(win, k, t):
    ta, tb = win[k]
    return min(max((t - ta) / (tb - ta), 0.0), 1.0)


def built(win, t):
    """(layers built as a float, cells built as a float)."""
    s = c = 0.0
    for k in range(NL):
        p = layer_p(win, k, t)
        s += p
        c += p * CELLS[k]
    return s, c


def wins(t):
    return HOOK if t < T_CUT else BUILD


def half_w(s):
    return (NL - s) * B / 2


# ---- the ramp and the crews ----
RAMP_Y, RAMP_W = CY, 1.2
XF = 5.55                       # foot of the ramp
X_START = 7.3                   # where the crews come in from (off screen)
S_CAP = 8.0                     # the ramp stops growing at the top of layer 8
UP, HOLD, DOWN = 2.8, 0.3, 2.8
TRIP = UP + HOLD + DOWN
TRIPS = [(-6.0 + 2.0 * k, True) for k in range(5)] + [(5.0 + 2.0 * k, False) for k in range(15)]
NCREW = 3
LANE_UP, LANE_DN = RAMP_Y - 0.28, RAMP_Y + 0.28


def ramp_state(t):
    """(tip x, tip z) of the earth ramp, or None while there is no ramp."""
    s, _ = built(wins(t), t)
    sr = min(s, S_CAP)
    zt = HL * sr * (1 - kit.ramp(t, T_DOWN0, T_DOWN1))
    if zt < 0.02 and t >= T_CUT and t < T_B0 + 0.5:
        zt = 0.02
    xt = CX + half_w(sr)
    return xt, zt


def surf(x, xt, zt):
    if x >= XF:
        return 0.0
    if x >= xt:
        return zt * (XF - x) / (XF - xt)
    return zt


AZ = -80.0
YOU_P = (-1.75, -3.7)
HERO = (-0.88, -3.62, 0.66)     # the single block next to VOCÊ: about 1 m against a 1,7 m person


def stone_mat():
    """Clay stone whose colour is the object's colour; the object's alpha drives a teal glow (fresh blocks)."""
    m = kit.color_mat("stone", clay=True)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    oi = next(n for n in nt.nodes if n.type == "OBJECT_INFO")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.1
    nt.links.new(oi.outputs["Alpha"], mul.inputs[0])
    b.inputs["Emission Color"].default_value = (0.05, 0.72, 0.68, 1)
    nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    return m


SANDS = [(0.86, 0.78, 0.62), (0.80, 0.71, 0.55), (0.90, 0.83, 0.68)]
TEAL = (0.05, 0.72, 0.68)


def wedge(name, m):
    """Unit ramp: foot at the origin, rising toward -x to height 1 at x = -1, 1 wide in y."""
    vs = [(0, -0.5, 0), (-1, -0.5, 0), (-1, -0.5, 1), (0, 0.5, 0), (-1, 0.5, 0), (-1, 0.5, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)])
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    return o


def palm(M, x, y, s, rng):
    trunk = mat("trunk", (0.46, 0.32, 0.20))
    parts = []
    for i in range(4):
        parts.append(kit.cyl("trunk", (0.03 * i, 0, 0.2 + 0.38 * i), 0.09 - 0.012 * i, 0.4, trunk, 12))
    for i in range(6):
        a = i * math.pi / 3 + rng.uniform(-0.2, 0.2)
        lf = box("leaf", (0.36 * math.cos(a) + 0.09, 0.36 * math.sin(a), 1.52), (0.66, 0.2, 0.05), M["leaf"], 0.02, rot=a)
        lf.rotation_euler.x = 0.0
        lf.rotation_mode = "ZYX"
        lf.rotation_euler = (0, 0.32, a)
        parts.append(lf)
    g = kit.group("palm", parts, (x, y, 0.03))
    g.scale = (s, s, s)
    return g


def build():
    rng = random.Random(34)
    sc, M = kit.start("B")
    box("backdrop", (0, 11.5, 9), (80, 0.4, 30), mat("backdrop", (0.27, 0.34, 0.40)), 0.0)

    # ---- the base: a desert slab ----
    X0, X1, Y0, Y1 = -4.7, 7.8, -4.7, 4.7
    W, D, xc, yc = X1 - X0, Y1 - Y0, (X0 + X1) / 2, (Y0 + Y1) / 2
    box("base", (xc, yc, -0.36), (W + 0.3, D + 0.3, 0.5), M["baseA"], 0.08)
    box("rim", (xc, yc, -0.07), (W + 0.12, D + 0.12, 0.12), M["baseB"], 0.04)
    sand = mat("sand", (0.60, 0.38, 0.21))
    box("top", (xc, yc, 0.0), (W, D, 0.06), sand, 0.02)
    dune = mat("dune", (0.55, 0.34, 0.19))
    for dx, dy, r in ((-4.0, 3.6, 0.9), (6.6, 3.7, 1.1), (-3.9, -1.0, 0.6), (6.8, -3.8, 0.7)):
        d = kit.ball("dune", (dx, dy, 0.0), r, dune, 24)
        d.scale = (1.0, 0.8, 0.22)
    for x, y, s in ((-4.05, 1.9, 1.05), (-3.7, 3.4, 0.85), (6.3, 3.0, 0.95)):
        palm(M, x, y, s, rng)

    stone = stone_mat()
    # spare blocks waiting by the ramp foot (the quarry pile)
    pile = []
    for i, (px, py, pz) in enumerate(((6.4, -1.0, 0), (6.95, -1.0, 0), (6.4, -1.55, 0), (6.7, -1.25, 1))):
        o = box("spare", (px, py, 0.03 + HL / 2 + pz * HL), (B - 0.03, B - 0.03, HL - 0.02), stone, 0.05,
                rot=rng.uniform(-0.1, 0.1))
        o.color = (*SANDS[i % 3], 0)
        pile.append(o)

    # ---- the pyramid: a core slab and a ring of blocks per layer, all hidden at rest ----
    layers = []
    for k in range(NL):
        n = NL - k
        z = 0.03 + k * HL + HL / 2
        cells = []
        for m, (i, j) in enumerate(ring(n)):
            x = CX + (i - (n - 1) / 2) * B
            y = CY + (j - (n - 1) / 2) * B
            if n == 1:                                   # the capstone: a little pyramid
                bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=B * 0.74, depth=HL * 1.5,
                                                location=(x, y, 0.03 + k * HL + HL * 0.75), rotation=(0, 0, math.pi / 4))
                o = bpy.context.object
                o.data.materials.append(stone)
                o.modifiers.new("bevel", "BEVEL").width = 0.02
            else:
                hz = HL - 0.025 + rng.uniform(-0.01, 0.01)
                o = box("blk", (x, y, z), (B - 0.03, B - 0.03, hz), stone, 0.05, rot=rng.uniform(-0.035, 0.035))
            o["sand"] = SANDS[rng.randrange(3)]
            o["home"] = tuple(o.location)
            cells.append(o)
        core = None
        if n >= 3:
            core = box("core", (CX, CY, z - 0.01), ((n - 2) * B + 0.04, (n - 2) * B + 0.04, HL - 0.05), stone, 0.04)
            core.color = (0.74, 0.65, 0.50, 0)
            core["home"] = tuple(core.location)
        layers.append(dict(cells=cells, core=core, n=n, z=z))

    # ---- the single block next to VOCÊ ----
    hero = box("hero", (HERO[0], HERO[1], 0.03 + HERO[2] / 2), (HERO[2], HERO[2] * 0.95, HERO[2]), stone, 0.07, rot=0.12)
    hero.color = (*SANDS[0], 0)

    # ---- the ramp ----
    ramp = wedge("ramp", mat("mud", (0.58, 0.40, 0.25)))
    ramp_lip = box("rampEdge", (0, 0, 0), (1, 1, 1), mat("mudEdge", (0.50, 0.34, 0.21)), 0.0)

    # ---- the crews: two people pushing a block on a sledge ----
    crews = []
    wood = mat("sled", (0.40, 0.26, 0.15))
    for c in range(NCREW):
        ppl = [kit.person(M, rng, marker=False) for _ in range(2)]
        sled = box("sled", (0, 0, 0.03), (B + 0.12, B - 0.05, 0.07), wood, 0.02)
        blk = box("load", (0, 0, 0.07 + HL / 2), (B - 0.03, B - 0.03, HL - 0.02), stone, 0.05)
        blk.color = (*SANDS[c % 3], 0)
        g = kit.group("cargo", [sled, blk])
        crews.append(dict(ppl=ppl, cargo=g, blk=blk))

    you = kit.person(M, rng, you=True)

    # ---- light ----
    key = M["_key"]
    key.location = (-8, -11, 14)
    key.data.energy, key.data.size = 2300, 7.0
    key.rotation_euler = (V((0, 0.5, 1.0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 560, (1.0, 0.9, 0.8), 6.0
    fill = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(fill)
    fill.location = (9, -12, 6)
    fill.rotation_euler = (V((0, 0, 1.0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, layers=layers, hero=hero, ramp=ramp, lip=ramp_lip, crews=crews, you=you, pile=pile)


def fresh(t, t0):
    """Teal glow of a block that has just gone in: 1 on landing, fading over 0.9 s."""
    k = (t - t0) / 0.9
    return 0.0 if k < 0 or k > 1 else (1 - k) ** 1.6


def tinted(sand, g):
    return (*(kit.lerp(a, b, 0.6 * g) for a, b in zip(sand, TEAL)), g)


def crew_pose(t, xt, zt):
    """For each trip that is on: (crew index, cargo x, people [(x, y, heading)], pushing, cargo scale)."""
    out = []
    for n, (t0, hook) in enumerate(TRIPS):
        if hook != (t < T_CUT):
            continue
        u = t - t0
        if u < 0 or u >= TRIP:
            continue
        x_top = xt + 0.34
        if u < UP:                                       # pushing up: cargo in front, two behind
            k = 1 - (1 - u / UP) ** 2                    # in from off screen, easing to a stop at the top
            cx = kit.lerp(X_START, x_top, k)
            ppl = [(cx + 0.62, LANE_UP + 0.17, math.pi), (cx + 1.12, LANE_UP - 0.17, math.pi)]
            out.append((n % NCREW, cx, LANE_UP, ppl, True, 1.0, True))
        elif u < UP + HOLD:                              # the block goes in; they turn round
            k = (u - UP) / HOLD
            cx = x_top
            ang = kit.lerp(math.pi, 0.0, kit.smooth(k))
            ppl = [(cx + 0.62, kit.lerp(LANE_UP + 0.17, LANE_DN - 0.15, kit.smooth(k)), ang),
                   (cx + 1.12, kit.lerp(LANE_UP - 0.17, LANE_DN + 0.15, kit.smooth(k)), ang)]
            out.append((n % NCREW, cx, LANE_UP, ppl, False, 1 - kit.smooth(k * 1.4), False))
        else:                                            # walking back down
            k = (u - UP - HOLD) / DOWN
            k = k * k                                    # set off gently, then off screen
            x0 = x_top
            ppl = [(kit.lerp(x0 + 0.62, X_START + 1.4, k), LANE_DN - 0.15, 0.0),
                   (kit.lerp(x0 + 1.12, X_START + 1.9, k), LANE_DN + 0.15, 0.0)]
            out.append((n % NCREW, None, LANE_UP, ppl, False, 0.0, True))
    return out


def slope_at(x, xt, zt):
    if xt < x < XF:
        return math.atan2(zt, XF - xt)
    return 0.0


def pose(sc, O, i):
    t = i / FPS
    M = O["M"]
    hook = t < T_CUT
    win = wins(t)
    s, c = built(win, t)

    # ---- the pyramid ----
    for k, L in enumerate(O["layers"]):
        cells = L["cells"]
        for m, o in enumerate(cells):
            tb = block_t(win, k, m, len(cells))
            sc_ = kit.pop(t, tb - 0.16, 0.28)
            o.scale = (sc_,) * 3
            hx, hy, hz = o["home"]
            o.location = (hx, hy, hz + 0.25 * (1 - min(sc_, 1.0)))
            g = fresh(t, tb) if not (hook and tb < -50) else 0.0
            if k == NL - 1:                              # the capstone glows a little longer
                g = max(g, kit.ramp(t, tb, tb + 0.1) * (1 - kit.ramp(t, tb + 0.9, tb + 2.6)))
            o.color = tinted(tuple(o["sand"]), g)
        core = L["core"]
        if core is not None:
            ta, tb_ = win[k]
            kz = kit.ramp(t, ta, ta + 0.3 * (tb_ - ta)) if ta > -50 else 1.0
            kz2 = max(kz, 0.25)                          # never squash it flat (the bevel would go black)
            core.scale = (1.0, 1.0, kz2) if kz > 0 else (0.0, 0.0, 0.0)
            hx, hy, hz = core["home"]
            core.location = (hx, hy, hz - (HL / 2) * (1 - kz) - (HL / 2) * (kz2 - kz))

    # ---- the single block next to VOCÊ ----
    hero = O["hero"]
    if hook:
        hs = 0.0
    else:
        hs = kit.pop(t, T_ONE, 0.32)
    hero.scale = (hs,) * 3
    hero.location.z = 0.03 + HERO[2] / 2 * max(hs, 0.0)
    hero.color = (*SANDS[0], 0)

    # ---- the ramp ----
    xt, zt = ramp_state(t)
    ramp, lip = O["ramp"], O["lip"]
    show_ramp = (hook or t >= T_B0 - 0.6) and zt > 0.015
    if show_ramp:
        L_ = XF - xt
        ramp.location = (XF, RAMP_Y, 0.03)
        ramp.scale = (L_, RAMP_W, zt)
        ang = math.atan2(zt, L_)
        lip.location = (XF - L_ / 2, RAMP_Y - RAMP_W / 2 - 0.04, 0.03 + zt / 2 - 0.02)
        lip.rotation_euler = (0, ang, 0)
        lip.scale = (math.hypot(L_, zt) + 0.05, 0.1, 0.08)
        lip.location.z = 0.03 + zt / 2 + 0.03
    else:
        ramp.scale = lip.scale = (0, 0, 0)
    grow = kit.ramp(t, T_B0 - 0.6, T_B0 + 0.4) if not hook else 1.0
    if show_ramp:
        ramp.scale = (ramp.scale[0], RAMP_W * grow, ramp.scale[2])

    # ---- the crews ----
    on = {}
    if show_ramp or hook:
        for cid, cx, lane, ppl, push, cs, show_c in crew_pose(t, xt, zt):
            on[cid] = (cx, lane, ppl, push, cs)
    for cid, cr in enumerate(O["crews"]):
        if cid not in on:
            for p in cr["ppl"]:
                kit.pose_person(p, (0, 0, 0), s=0)
            cr["cargo"].scale = (0, 0, 0)
            continue
        cx, lane, ppl, push, cs = on[cid]
        for (px, py, ang), p in zip(ppl, cr["ppl"]):
            z = 0.03 + surf(px, xt, zt)
            kit.pose_person(p, (px, py, z), (math.cos(ang), math.sin(ang)), True, t, 1.0)
            for a in ("armL", "armR"):
                arm = p["parts"][a]
                arm.rotation_euler.x = -1.15 if push else 0.0
                if push:
                    arm.location = (arm.location.x, -0.14, 0.58)
        if cx is None or cs <= 0:
            cr["cargo"].scale = (0, 0, 0)
        else:
            z = 0.03 + surf(cx, xt, zt)
            cr["cargo"].location = (cx, lane, z - 0.02)
            cr["cargo"].rotation_euler = (0, slope_at(cx, xt, zt), 0)
            cr["cargo"].scale = (cs,) * 3

    # ---- VOCÊ ----
    you = O["you"]
    look = kit.ramp(t, T_PULL0, T_PULL0 + 1.2)
    ang = -math.pi / 2 + 0.55 * look + 0.05 * math.sin(t * 1.2)
    if hook:
        ang = -math.pi / 2 + 0.5
    cheer = kit.ramp(t, T_ANS + 0.2, T_ANS + 0.6)
    hop = 0.12 * cheer * abs(math.sin((t - T_ANS) * 5.5)) * (1 - kit.ramp(t, T_CARD - 0.5, T_CARD + 0.5))
    kit.pose_person(you, (YOU_P[0], YOU_P[1], 0.03 + hop), (math.cos(ang), math.sin(ang)), False, t, 0.0 if hook else 1.0,
                    arms_up=cheer > 0.5 and t < T_CARD + 1.5)

    # ---- camera ----
    wide_t, wide_l, wide_e = V((-0.15, 0.2, 1.75)), 77.0, 33.0
    if hook:
        tgt, lens, el = V((0.6, 0.5, 1.25)), 96.0 + 6.0 * kit.ramp(t, 0, T_CUT), 29.0
        foc = V((2.6, RAMP_Y, 1.2))
    else:
        k1 = kit.ramp(t, T_PULL0, T_PULL1)
        k2 = kit.ramp(t, T_RAMP0, T_RAMP1)
        k3 = kit.ramp(t, T_RBACK0, T_RBACK1)
        k4 = kit.ramp(t, T_ANS + 0.4, T_CARD + 3.0)
        tgt, lens, el = V((YOU_P[0] + 0.45, YOU_P[1] + 0.05, 1.08)), 240.0 - 12.0 * kit.ramp(t, T_CUT, T_PULL0), 24.0
        tgt, lens, el = tgt.lerp(wide_t, k1), kit.lerp(lens, wide_l, kit.smooth(k1) ** 0.6), kit.lerp(el, wide_e, k1)
        rampt = V((3.7, RAMP_Y - 0.3, 0.75))
        tgt, lens, el = tgt.lerp(rampt, k2), kit.lerp(lens, 145.0, k2), kit.lerp(el, 26.0, k2)
        tgt, lens, el = tgt.lerp(V((-0.75, 0.2, 1.85)), k3), kit.lerp(lens, 68.0, k3), kit.lerp(el, wide_e, k3)
        tgt, lens = tgt.lerp(V((-0.75, 0.15, 1.8)), k4), kit.lerp(lens, 73.0, k4)
        foc = V((YOU_P[0], YOU_P[1], 0.6)).lerp(V((CX, CY - 2.0, 1.2)), k1)
        foc = foc.lerp(V((4.3, RAMP_Y - 0.3, 0.7)), k2).lerp(V((CX, CY - 2.0, 1.2)), k3)
    kit.aim(M, tgt, az=AZ, el=el, dist=31.0, lens=lens, focus=foc)
    close = max(0.0, min(1.0, (lens - 70.0) / 160.0))
    M["_cam"].data.dof.aperture_fstop = kit.lerp(1.8, 0.6, close)

    # ---- numbers for the overlay ----
    blocks = TOTAL * c / SUMC
    if not hook and t < T_B0:
        blocks = 1 if t >= T_ONE else 0
    deliv = [t - (t0 + UP) for t0, h in TRIPS if h == hook and t - (t0 + UP) >= 0]
    since = min(deliv) if deliv else -1.0
    ysz = you["size"]
    rx = CX - half_w(0) - 0.35
    return {"pts": {"you": (YOU_P[0], YOU_P[1], 0.03 + hop + 1.95 * ysz), "you_feet": (YOU_P[0], YOU_P[1], 0.0),
                    "hero": (HERO[0], HERO[1], HERO[2] + 0.25), "apex": (CX, CY, 0.03 + H_TOP + HL * 0.25),
                    "rul0": (rx, CY - 1.0, 0.03), "rul1": (rx, CY - 1.0, 0.03 + H_TOP + HL * 0.25),
                    "top": (CX, CY, 0.03 + HL * s), "ramp": (xt + 1.0, RAMP_Y, zt * 0.8 + 0.9)},
            "blocks": round(blocks), "s": round(s, 4), "since": round(since, 3), "hook": int(hook)}


if __name__ == "__main__":
    kit.run(build, pose, N)

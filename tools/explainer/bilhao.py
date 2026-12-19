"""CuboLab: "Quanto é 1 bilhão?" (clay money stacks, a scale model, a clock and a timeline on the desk).

Facts shown: R$ 1 milhão in R$ 100 notes is 10,000 notes, a stack about 1 m tall; R$ 1 bilhão is 1,000 of those
stacks, or one stack about 1 km tall (the tallest building is 828 m); 1 million seconds is 11.6 days and
1 billion seconds is 31.7 years; saving R$ 5,000 a month takes 16.7 years for a million and 16,667 years for a
billion (the pyramids are about 4,500 years old).
    python tools/explainer/bilhao.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N]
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

# ---- timing (keep in step with bilhao_overlay.py) ----
T_GROW0, T_GROW1 = 4.4, 11.2            # 1 stack -> 1,000 stacks
T_MAQ, T_PILE0, T_PILE1 = 12.6, 14.8, 18.6   # the scale model pops in; the single pile grows to 1 km
T_WALK0, T_WALK1 = 20.3, 21.9           # over to the clock
T_SEC0, T_SEC1, T_SEC2, T_SEC3 = 22.0, 24.0, 25.2, 29.2   # 1 million seconds, then 1 billion
T_LINE = 30.3                           # the clock goes, the timeline unrolls
T_M0, T_M1 = 31.4, 32.6                 # saving up the first million
T_BACK0, T_BACK1 = 33.4, 38.2           # walking back in time
T_CARD = 40.4

# ---- layout (1 unit is about 1.4 m: the subject is 1.25 units tall) ----
SH = 0.71                               # one stack of 10,000 notes: 1 m
CW, CD, PX, PY = 0.15, 0.08, 0.172, 0.10   # column footprint and pitch
BX, BY = 3.75, -0.45                    # the first stack (front left corner of the block)
FLOOR = 0.03
YOU0, YOUM, YOU1 = (3.17, -0.50), (1.95, -0.55), (0.60, -0.55)
MQX, MQY, MQTOP = 1.0, 0.35, 0.56
T_STEP0, T_STEP1 = 12.3, 13.4            # the subject steps over to the scale model      # scale model plinth
M_PER_UNIT = 828.0 / 4.0                # the model building is 4 units tall
CLK = (-0.72, 0.70, 1.95)               # clock centre
X0, LEN, LY = 0.0, 3.6, 0.05            # timeline: today at X0, 16,667 years ago at X0 - LEN
XE = X0 - LEN
YEARS_B = 200000 / 12.0                 # 1 billion / (R$ 5,000 a month) = 200,000 months
PYR_X = X0 - LEN * 4500.0 / YEARS_B

# stack k (0..999) appears at POP_T[k]; they fill layer by layer, sweeping away from the first stack
_cols = sorted(((ix, iy) for ix in range(10) for iy in range(10)), key=lambda c: (c[0] + 0.55 * c[1], c[1]))
ORDER = {c: n for n, c in enumerate(_cols)}
POP_T = [-9.0] + [T_GROW0 + (k / 999.0) ** (1 / 2.2) * (T_GROW1 - T_GROW0) for k in range(1, 1000)]
POP_D = 0.30


def _clock_angles():
    """Minute-hand angle per frame: calm for the million seconds, racing for the billion."""
    out, a = [], 0.0
    for i in range(N):
        t = i / FPS
        w = 0.9 + 2.2 * kit.ramp(t, T_SEC0, T_SEC0 + 0.5) * (1 - kit.ramp(t, T_SEC1 - 0.5, T_SEC1))
        w += 5.2 * kit.ramp(t, T_SEC2, T_SEC2 + 1.2) * (1 - kit.ramp(t, T_SEC3 - 1.0, T_SEC3))
        a += w / FPS
        out.append(a)
    return out


CLOCK_A = _clock_angles()


def track(keys, t):
    """Smooth interpolation through (time, value) keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return kit.lerp(a, b, kit.ramp(t, t0, t1))
    return keys[-1][1]


def money_mat(name, col, stripes=True):
    """Clay bank notes: world-space lines for every bundle and every 1 m stack, and a cream paper band."""
    m = mat(name, col)
    nt = m.node_tree
    new, link = nt.nodes.new, nt.links.new
    geo = new("ShaderNodeNewGeometry")
    noise = next(n for n in nt.nodes if n.type == "TEX_NOISE")
    link(geo.outputs["Position"], noise.inputs["Vector"])       # the clay does not slide when a column rises
    mixc = next(n for n in nt.nodes if n.type == "MIX")

    def mth(op, a, b=None, clamp=False):
        n = new("ShaderNodeMath")
        n.operation, n.use_clamp = op, clamp
        for k, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                link(v, n.inputs[k])
        return n.outputs[0]

    def mix(fac, a, b):
        n = new("ShaderNodeMix")
        n.data_type = "RGBA"
        for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, tuple):
                sock.default_value = (*v, 1) if len(v) == 3 else v
            elif isinstance(v, (int, float)):
                sock.default_value = v
            else:
                link(v, sock)
        return n.outputs[2]

    oi = new("ShaderNodeObjectInfo")
    tc = new("ShaderNodeTexCoord")
    sp, so, sn = new("ShaderNodeSeparateXYZ"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeSeparateXYZ")
    link(geo.outputs["Position"], sp.inputs[0])
    link(tc.outputs["Object"], so.inputs[0])
    link(geo.outputs["Normal"], sn.inputs[0])
    tint = mth("ADD", mth("MULTIPLY", oi.outputs["Random"], 0.22), 0.88)
    colr = mix(mth("LESS_THAN", mth("ABSOLUTE", so.outputs["X"]), 0.021 if stripes else -1.0), col, (0.90, 0.84, 0.70))
    side = mth("LESS_THAN", sn.outputs["Z"], 0.6)
    shade = tint
    if stripes:
        f = mth("FRACT", mth("DIVIDE", mth("SUBTRACT", sp.outputs["Z"], FLOOR), SH))
        line = mth("LESS_THAN", mth("FRACT", mth("MULTIPLY", f, 10.0)), 0.17)
        gap = mth("LESS_THAN", f, 0.05)
        dark = mth("MULTIPLY", side, mth("ADD", mth("MULTIPLY", line, 0.22), mth("MULTIPLY", gap, 0.45), clamp=True))
        shade = mth("MULTIPLY", tint, mth("SUBTRACT", 1.0, dark))
    top = mix(side, (1.12, 1.12, 1.12), (1.0, 1.0, 1.0))
    v = new("ShaderNodeVectorMath")
    v.operation = "SCALE"
    link(shade, v.inputs[3])
    mu = new("ShaderNodeMix")
    mu.data_type, mu.blend_type = "RGBA", "MULTIPLY"
    mu.inputs[0].default_value = 1.0
    link(colr, mu.inputs[6])
    link(top, mu.inputs[7])
    link(mu.outputs[2], v.inputs[0])
    link(v.outputs[0], mixc.inputs[6])
    return m


def build():
    rng = random.Random(11)
    sc, M = kit.start("B")
    bpy = kit.bpy
    kit.slab(M, 11.4, 3.5, tiles=(19, 6))
    box("backwall", (0, 4.6, 9), (70, 0.4, 26), mat("backwall", (0.25, 0.37, 0.38)), 0.0)
    green = (0.20, 0.40, 0.15)
    money = money_mat("money", green)
    plain = money_mat("moneyPlain", green, stripes=False)
    note = mat("note", (0.30, 0.52, 0.22))
    sand = mat("sand", (0.80, 0.55, 0.24))

    # 100 columns, each tall enough for 10 stacks; they rise out of the floor
    HC = 10 * SH
    cols = {}
    for (ix, iy) in _cols:
        cols[(ix, iy)] = box("col", (BX + ix * PX, BY + iy * PY, -5), (CW, CD, HC), money, 0.012)
    notes = [box("note", (0, 0, -3), (0.24, 0.11, 0.014), note, 0.005) for _ in range(7)]

    # scale model: the tallest building (828 m) and the single pile of notes (1 km)
    parts = [box("plinth", (0, 0, 0.26), (1.05, 0.9, 0.46), M["baseA"], 0.06),
             box("plinthTop", (0, 0, 0.51), (0.95, 0.8, 0.06), M["baseB"], 0.02)]
    z = MQTOP - FLOOR
    for w, h in ((0.40, 1.2), (0.32, 1.0), (0.24, 0.8), (0.16, 0.6), (0.08, 0.4)):
        parts.append(box("tower", (-0.20, 0, z + h / 2), (w, w, h), M["white"], 0.03))
        if w > 0.1:
            parts.append(box("ledge", (-0.20, 0, z + h), (w + 0.03, w + 0.03, 0.035), M["trim"], 0.012))
        z += h
    maq = kit.group("maquete", parts, (MQX, MQY, FLOOR))
    pile = box("pile", (MQX + 0.27, MQY - 0.05, -5), (0.12, 0.12, 5.2), plain, 0.03)

    # clock
    rot = (math.pi / 2, 0, 0)
    cparts = [box("post", (0, 0.06, -CLK[2] / 2), (0.13, 0.13, CLK[2]), M["shelf"], 0.04),
              box("postFoot", (0, 0.06, -CLK[2] + 0.07), (0.5, 0.4, 0.12), M["baseA"], 0.04),
              kit.cyl("rim", (0, 0.04, 0), 0.60, 0.14, M["shelf"], 64, rot),
              kit.cyl("face", (0, -0.02, 0), 0.52, 0.12, M["white"], 64, rot)]
    for k in range(12):
        a = k * math.pi / 6
        big = k % 3 == 0
        o = box("tick", (0.43 * math.sin(a), -0.085, 0.43 * math.cos(a)), (0.035, 0.02, 0.11 if big else 0.06),
                M["dark"], 0.006)
        o.rotation_euler = (0, a, 0)
        cparts.append(o)
    hands = []
    for L, w, y in ((0.40, 0.05, -0.10), (0.26, 0.065, -0.115)):
        h = box("hand", (0, 0, L / 2 - 0.03), (w, 0.02, L), M["red"] if L > 0.3 else M["dark"], 0.008)
        hands.append(kit.group("pivot", [h], (0, y, 0)))
    cparts += hands + [kit.cyl("hub", (0, -0.13, 0), 0.05, 0.03, M["dark"], 24, rot)]
    clock = kit.group("clock", cparts, CLK)

    # timeline on the floor: today on the right, 16,667 years ago on the left
    tparts = [box("strip", (-LEN / 2, 0, 0.03), (LEN, 0.26, 0.05), M["trim"], 0.02)]
    for k in range(1, 17):
        tparts.append(box("tk", (-LEN * k * 1000 / YEARS_B, 0, 0.035), (0.03, 0.26, 0.06), M["shelf"], 0.008))
    line = kit.group("timeline", tparts, (X0, LY, FLOOR))
    today = kit.group("today", [box("p", (0, 0, 0.3), (0.07, 0.07, 0.6), M["shelf"], 0.02),
                                box("pl", (0, -0.02, 0.66), (0.62, 0.07, 0.32), M["white"], 0.03)], (X0, LY + 0.5, FLOOR))
    peg = kit.group("peg", [box("pg", (0, 0, 0.15), (0.05, 0.08, 0.3), M["red"], 0.015)], (X0 - 0.03, LY - 0.2, FLOOR))
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.88, depth=0.85, location=(0, 0, 0.43), rotation=(0, 0, math.pi / 4))
    cone = bpy.context.object
    bv = cone.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.035, 3
    cone.data.materials.append(sand)
    pyr = kit.group("pyramid", [cone, box("pyrBase", (0, 0, 0.02), (1.4, 1.4, 0.05), sand, 0.02)],
                    (PYR_X, LY + 1.05, FLOOR))
    flag = kit.group("flag", [box("fp", (0, 0, 0.55), (0.07, 0.07, 1.1), M["shelf"], 0.02),
                              box("ff", (-0.24, 0, 0.92), (0.46, 0.05, 0.3), M["red"], 0.03)], (XE - 0.05, LY + 0.45, FLOOR))

    you = kit.person(M, rng, you=True)
    hair = kit.color_mat("hairAge")
    you["parts"]["hair"].data.materials[0] = hair

    key = M["_key"]
    key.location = (-10, -13, 17)
    key.data.energy, key.data.size = 4200, 8.0
    key.rotation_euler = (V((0.5, 0, 2.5)) - key.location).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fill", "AREA")
    d.energy, d.color, d.size = 700, (1.0, 0.9, 0.8), 6.0
    o = bpy.data.objects.new("fill", d)
    sc.collection.objects.link(o)
    o.location = (7, -12, 4)
    o.rotation_euler = (V((1.5, 0, 2.5)) - o.location).to_track_quat("-Z", "Y").to_euler()
    return sc, dict(M=M, you=you, cols=cols, notes=notes, maq=maq, pile=pile, clock=clock, hands=hands, line=line,
                    today=today, peg=peg, pyr=pyr, flag=flag)


def state(i):
    """Every number of frame i."""
    t = i / FPS
    n = sum(1 for tk in POP_T if tk <= t)
    pile_m = 1000.0 * kit.ramp(t, T_PILE0, T_PILE1)
    secs = 1e6 * kit.ramp(t, T_SEC0, T_SEC1) + (1e9 - 1e6) * kit.ramp(t, T_SEC2, T_SEC3)
    back = kit.ramp(t, T_BACK0, T_BACK1)
    yx = track([(T_STEP0, YOU0[0]), (T_STEP1, YOUM[0]), (T_WALK0, YOUM[0]), (T_WALK1, YOU1[0]), (T_BACK0, YOU1[0]),
                (T_BACK1, XE + 0.55)], t)
    months = 200.0 * kit.ramp(t, T_M0, T_M1)
    if t >= T_BACK0:
        months = max(200.0, 200.0 + 199800.0 * back)
    return t, n, pile_m, secs, yx, months


def pose(sc, O, i):
    t, n, pile_m, secs, yx, months = state(i)
    M, you = O["M"], O["you"]
    # the block of stacks
    HC = 10 * SH
    top = SH
    for c, o in O["cols"].items():
        k0 = ORDER[c]
        h = SH * sum(kit.ease((t - POP_T[L * 100 + k0]) / POP_D) for L in range(10))
        o.location.z = FLOOR + h - HC / 2 - 0.05 * (1 - min(1.0, h / 0.08))     # hidden under the tiles until it pops
        top = max(top, h)
    # notes fluttering down on the first stack (the hook)
    gone = 1 - kit.ramp(t, 3.3, 3.9)
    for k, o in enumerate(O["notes"]):
        u = ((t + 0.9) / 1.9 + k / 7.0) % 1.0
        s = kit.ramp(u, 0.0, 0.14) * (1 - kit.ramp(u, 0.88, 1.0)) * gone
        ph = k * 2.4
        o.location = (BX + (1 - u) * (0.34 * math.sin(ph) + 0.16 * math.sin(u * 9 + ph)),
                      BY + (1 - u) * 0.18 * math.cos(ph * 1.7), FLOOR + SH + 0.03 + 1.25 * (1 - u))
        o.rotation_euler = (0.5 * math.sin(u * 8 + ph), 0.45 * math.cos(u * 7 + ph * 2), ph + u * 2.2 * (1 - u))
        o.scale = (s, s, s)
    # scale model and the single pile
    s = kit.pop(t, T_MAQ, 0.4) * (1 - kit.ramp(t, T_WALK0, T_WALK0 + 0.4))
    O["maq"].scale = (s, s, s)
    ph_ = pile_m / M_PER_UNIT * (1 - kit.ramp(t, T_WALK0 - 0.35, T_WALK0 + 0.1))
    O["pile"].location.z = MQTOP + ph_ - 2.6 if ph_ > 0.005 else -5
    # clock
    s = kit.pop(t, T_WALK0 + 0.5, 0.4) * (1 - kit.ramp(t, T_LINE - 0.1, T_LINE + 0.35))
    O["clock"].scale = (s, s, s)
    a = CLOCK_A[i]
    O["hands"][0].rotation_euler = (0, a, 0)
    O["hands"][1].rotation_euler = (0, a / 12.0 + 1.1, 0)
    # timeline
    un = kit.ramp(t, T_LINE + 0.2, T_LINE + 1.3)
    O["line"].scale = (un, 1, 1) if un > 0 else (0, 0, 0)
    for name, t0 in (("today", T_LINE + 0.15), ("peg", T_M1 - 0.1), ("pyr", T_LINE + 0.6), ("flag", T_LINE + 1.3)):
        s = kit.pop(t, t0, 0.35)
        O[name].scale = (s, s, s)

    # the subject
    walking = T_STEP0 < t < T_STEP1 or T_WALK0 < t < T_WALK1 or T_BACK0 < t < T_BACK1
    yy = track([(T_STEP0, YOU0[1]), (T_STEP1, YOUM[1]), (T_BACK0, YOU1[1]), (T_BACK0 + 0.8, -0.62)], t)
    ang = track([(0.9, -28), (1.5, -100), (4.5, -100), (5.1, -42), (11.5, -42), (12.0, -100), (12.2, -100),
                 (12.5, -168), (13.2, -168), (13.6, -150), (20.2, -150), (20.5, -168), (21.7, -168), (22.1, -108), (T_BACK0 - 0.2, -100),
                 (T_BACK0 + 0.2, -168), (T_BACK1 - 0.2, -168), (T_BACK1 + 0.3, -100)], t)
    age = min(1.0, secs / 1e9) * (1 - kit.ramp(t, T_LINE - 0.1, T_LINE + 0.6))
    look_up = kit.ramp(t, 5.4, 9.0) * (1 - kit.ramp(t, 11.5, 12.0)) + kit.ramp(t, 15.5, 17.5) * (1 - kit.ramp(t, 19.9, 20.4))
    tilt = (-0.20 * look_up + 0.16 * age, 0.0)
    arms = 11.3 < t < 12.1 or 17.7 < t < 20.1 or t > T_BACK1 + 0.25
    hop = 0.0
    for t0 in (2.25, 11.3, 17.7, 29.3, T_BACK1 + 0.25):
        hop += 0.16 * math.sin(math.pi * kit.ramp(t, t0, t0 + 0.45)) if t0 <= t <= t0 + 0.45 else 0.0
    you["parts"]["hair"].color = (kit.lerp(0.08, 0.66, age), kit.lerp(0.06, 0.66, age), kit.lerp(0.05, 0.68, age), 1)
    kit.pose_person(you, (yx, yy, FLOOR + hop), (math.cos(math.radians(ang)), math.sin(math.radians(ang))), walking, t,
                    1.0, squint=age > 0.93, arms_up=arms, tilt=tilt)

    # camera: one move at a time, each blended from the previous shot
    tgt, fh, el = V((3.41, -0.3, 1.0)), 4.2, 13.0
    k = kit.ramp(t, 4.6, 11.0)                                    # pull back as the block rises
    tgt, fh, el = tgt.lerp(V((4.1, 0, 3.95)), k), fh * (13.6 / fh) ** k, kit.lerp(el, 15.0, k)
    k = kit.ramp(t, 12.2, 13.9)                                   # over to the scale model
    tgt, fh = tgt.lerp(V((1.0, 0, 2.95)), k), fh * (8.8 / fh) ** k
    k = kit.ramp(t, T_WALK0, T_WALK1 + 0.5)                       # the clock
    tgt, fh, el = tgt.lerp(V((-0.05, 0, 1.45)), k), fh * (5.0 / fh) ** k, kit.lerp(el, 13.0, k)
    k = kit.ramp(t, T_LINE, T_LINE + 1.6)                         # the timeline, following the subject
    tgt, fh, el = tgt.lerp(V((yx - 0.45, 0, 1.05)), k), fh * (5.6 / fh) ** k, kit.lerp(el, 22.0, k)
    k = kit.ramp(t, T_BACK1 - 0.6, T_BACK1 + 1.6)                 # the whole timeline
    tgt, fh = tgt.lerp(V(((X0 + XE) / 2 - 0.1, 0, 0.5)), k), fh * (8.4 / fh) ** k
    dist = 40.0
    lens = 36.0 * dist / fh
    kit.aim(M, tgt, az=-100, el=el, dist=dist, lens=lens, focus=(yx, yy, 0.7))
    M["_cam"].data.dof.aperture_fstop = max(0.4, 0.4 * (lens / 130.0) ** 2)

    years_s = months / 12.0
    return {"pts": {"you": (yx, yy, 1.98 + hop), "stack": (BX + 0.22, BY, SH + 0.32),
                    "block": (BX + 4.5 * PX, BY, top + 0.2), "tower": (MQX - 0.20, MQY, MQTOP + 4.0 + 0.3),
                    "pile": (MQX + 0.27, MQY, MQTOP + pile_m / M_PER_UNIT + 0.25), "plinth": (MQX, MQY - 0.5, 0.3),
                    "today": (X0, LY + 0.45, 0.60), "peg": (X0 - 0.62, LY - 0.2, 0.42), "pyr": (PYR_X, LY + 1.05, 1.05),
                    "flag": (XE - 0.3, LY + 0.45, 1.0)},
            "n": n, "pile_m": round(pile_m, 1), "secs": round(secs), "months": round(months, 2),
            "years_save": round(years_s, 3), "age": round(age, 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)

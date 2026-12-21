"""Little Lamb Stories EP01: The Rich Young Ruler (Mark 10:17-22). Golden-hour clay diorama.

Beat times come from the narration's word timings (assets/lamb/ruler_vo.json, written by tools/lamb/vo.py);
without that file the defaults below are used, so the scene can be blocked before the voice exists.
    python tools/lamb/ruler.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N] [--labels-only]
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "explainer"))
sys.path.insert(0, str(HERE))
import kit  # noqa: E402  (CuboLab render CLI: frames, stills, labels.json)
import lworld as W  # noqa: E402

FPS = 24
ROOT = HERE.parents[1]
VO = ROOT / "assets/lamb/ruler_vo.json"
# beat start times (s): hook, kneel+ask, commandments, "kept them", loved him, one thing, face fell, couldn't let go, ask
DEFAULT_BEATS = [0.0, 4.0, 11.0, 17.0, 21.0, 27.0, 34.0, 41.0, 47.0]
DEFAULT_END = 53.0
DEFAULT_MARKS = {"steal": 13.0, "lie": 14.2, "honor": 15.4, "sell": 29.0, "poor": 30.6, "follow": 32.4}


def timing():
    if VO.exists():
        v = json.loads(VO.read_text())
        return v["beats"], v["end"], v["marks"]
    return DEFAULT_BEATS, DEFAULT_END, DEFAULT_MARKS


BEATS, END, MARKS = timing()
N_FRAMES = int(round(END * FPS))
B = BEATS


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    return smooth((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, k):
    return a + (b - a) * k


def vlerp(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def pop(t, t0, d=0.35):
    k = (t - t0) / d
    if k <= 0:
        return 0.0
    if k >= 1:
        return 1.0
    return 1 + 0.2 * math.sin(k * math.pi) - (1 - k) ** 2


# ---------------------------------------------------------------- posable people
def empty(name, children=(), loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for o in children:
        o.parent = e
    e.location = loc
    return e


def person(mats, name, robe, skin, cloth=None, beard=False, sash=None, mantle=None, hair_col=None, brows=False,
           necklace=None, h=0.85, child=False):
    """Nativity-set person with pivots: root (feet) > robe (squashes from the floor) + torso > head, shoulders."""
    robe_o = W.cone((0, 0, 0), 0.30, 0.17, h, robe, name=name + "_robe")
    robe_o.data.transform(Matrix.Translation((0, 0, h / 2)))
    robe_o.location = (0, 0, 0)
    parts_torso = [W.ball((0, 0, 0.03), 0.17, robe, scale=(1.15, 1.0, 0.6), name=name + "_shoulders")]
    if sash:
        sash_o = W.cone((0, 0, h * 0.62), 0.215, 0.205, 0.07, sash, name=name + "_sash", bevel=0.02)
        sash_o.parent = robe_o
    if mantle:  # a cloth over one shoulder, across the chest
        m = W.ball((0.05, 0.0, -0.12), 0.2, mantle, scale=(0.95, 0.78, 1.35), rot=(0, 0.35, 0), name=name + "_mantle")
        parts_torso.append(m)
    if necklace:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.018, location=(0, -0.02, 0.06),
                                         rotation=(0.35, 0, 0))
        nk = bpy.context.object
        W.smooth_obj(nk)
        nk.data.materials.append(necklace)
        parts_torso.append(nk)
        parts_torso.append(W.ball((0, -0.16, -0.02), 0.035, necklace, name=name + "_pendant"))
    hz = 0.13
    hp = [W.ball((0, 0, hz), 0.17, skin, name=name + "_head")]
    if cloth:
        hp.append(W.ball((0, 0.075, hz + 0.03), 0.2, cloth, scale=(1.0, 0.85, 1.0), name=name + "_hood"))
        hp.append(W.ball((0, 0.11, hz - 0.12), 0.2, cloth, scale=(1.05, 0.7, 1.15), name=name + "_drape"))
        hp.append(W.cone((0, 0.045, hz + 0.1), 0.19, 0.19, 0.045, mats["band"], name=name + "_band", bevel=0.01))
    else:
        hp.append(W.ball((0, 0.03, hz + 0.06), 0.172, hair_col or mats["hair"], scale=(1.02, 1, 0.85),
                         name=name + "_hair"))
        if hair_col is not None and not child:  # longer hair at the back
            hp.append(W.ball((0, 0.07, hz - 0.06), 0.16, hair_col, scale=(1.0, 0.75, 1.1), name=name + "_hairback"))
    fy = -0.165
    eyes = []
    for sx in (-1, 1):
        e = W.ball((sx * 0.06, fy - 0.005, hz + 0.025), 0.032, mats["pupil"], scale=(0.9, 0.6, 1.15), seg=16,
                   name=name + "_eye")
        eyes.append(e)
        hp.append(e)
        hp.append(W.ball((sx * 0.06 - 0.008, fy - 0.028, hz + 0.04), 0.007, mats["spark"], seg=10, name=name + "_spk"))
    hp.append(W.ball((0, fy - 0.01, hz - 0.03), 0.028, skin, scale=(1, 1.1, 1.2), seg=16, name=name + "_nose"))
    if beard:
        hp.append(W.ball((0, -0.115, hz - 0.115), 0.095, hair_col or mats["hair"], scale=(1.2, 0.7, 0.8),
                         name=name + "_beard"))
    brow = []
    if brows:
        for sx in (-1, 1):
            b = kit.box(name + "_brow", (sx * 0.06, fy - 0.02, hz + 0.09), (0.075, 0.025, 0.018), mats["pupil"], 0.008)
            brow.append(b)
            hp.append(b)
    head = empty(name + "_neck", hp, (0, 0, 0.12))
    sh = {}
    for sx, k in ((-1, "L"), (1, "R")):
        arm = W.rod((0, 0, 0), (0, 0, -0.36), 0.06, robe, name=name + "_arm")
        hand = W.ball((0, 0, -0.39), 0.06, skin, seg=20, name=name + "_hand")
        sh[k] = empty(name + "_sh" + k, [arm, hand], (sx * 0.2, 0, -0.02))
    torso = empty(name + "_torso", parts_torso + [head, sh["L"], sh["R"]], (0, 0, h))
    root = empty(name, [robe_o, torso])
    return dict(root=root, robe=robe_o, torso=torso, head=head, sh=sh, eyes=eyes, brows=brow, h=h)


def pose(p, loc, face, t=0.0, kneel=0.0, walk=0.0, head=(0, 0, 0), armL=(0.1, -0.12), armR=(0.1, 0.12),
         lean=0.0, s=1.0, sad=0.0, blink_seed=0.0, proud=0.0):
    """face: angle (rad) the person looks along, 0 = -Y (towards camera). arm=(forward, out) shoulder angles."""
    bob = 0.05 * abs(math.sin(t * math.pi * 2 * 1.6)) * walk
    p["root"].location = (loc[0], loc[1], bob)
    p["root"].rotation_euler = (0, 0, face)
    p["root"].scale = (s, s, s)
    h = p["h"]
    p["robe"].scale = (1, 1, 1 - 0.5 * kneel)
    p["torso"].location = (0, 0, h * (1 - 0.5 * kneel))
    p["torso"].rotation_euler = (-lean + 0.12 * proud, 0, 0.05 * math.sin(t * 3.1) * walk)
    p["head"].rotation_euler = (head[0] + 0.35 * sad - 0.12 * proud, head[1], head[2])
    sw = 0.35 * math.sin(t * math.pi * 2 * 1.6) * walk
    p["sh"]["L"].rotation_euler = (armL[0] + sw, -armL[1], 0)
    p["sh"]["R"].rotation_euler = (armR[0] - sw, -armR[1], 0)
    # blink every ~3.5 s; sad eyes are half-closed
    ph = (t + blink_seed) % 3.7
    bl = 0.15 if ph < 0.09 else 1.0
    for e in p["eyes"]:
        e.scale = (0.9, 0.6, 1.15 * bl * (1 - 0.45 * sad))
    for i, b in enumerate(p["brows"]):
        sx = -1 if i == 0 else 1
        b.rotation_euler = (0, sx * 0.45 * sad, 0)
        b.location.z = 0.13 + 0.09 + 0.012 * sad


# ---------------------------------------------------------------- props
def tablet(mats, name):
    st = mats["tablet"]
    o = [kit.box(name + "_slab", (0, 0, 0.16), (0.24, 0.06, 0.26), st, 0.03)]
    top = W.cone((0, 0, 0.29), 0.12, 0.12, 0.05, st, rot=(math.pi / 2, 0, 0), name=name + "_top", bevel=0.02)
    o.append(top)
    for z in (0.22, 0.17, 0.12):
        o.append(kit.box(name + "_line", (0, -0.032, z), (0.15, 0.01, 0.014), mats["tabline"], 0.004))
    return empty(name, o)


def chest(mats, name, s=1.0):
    wood, gold = mats["chestwood"], mats["gold"]
    o = [kit.box(name + "_box", (0, 0, 0.13), (0.42, 0.28, 0.26), wood, 0.03),
         kit.box(name + "_lid", (0, 0.02, 0.3), (0.43, 0.29, 0.09), wood, 0.04),
         kit.box(name + "_band", (0, -0.142, 0.17), (0.05, 0.01, 0.3), gold, 0.005)]
    for i in range(9):  # coins spilling over the front
        o.append(W.cone((-0.15 + 0.04 * i, -0.17 - 0.02 * (i % 3), 0.01 + 0.015 * (i % 2)), 0.045, 0.045, 0.014, gold,
                        name=name + "_coin", bevel=0.004))
    return empty(name, o)


def coin_pile(mats, rng, name):
    o = []
    for i in range(26):
        a, r = rng.uniform(0, 6.3), rng.uniform(0, 0.2) * (1 - i / 34)
        o.append(W.cone((r * math.cos(a), r * math.sin(a), 0.012 + i * 0.008), 0.05, 0.05, 0.014, mats["gold"],
                        name=name + "_coin", bevel=0.004))
    return empty(name, o)


def urn(mats, name):
    o = [W.ball((0, 0, 0.16), 0.13, mats["clayjar"], scale=(1, 1, 1.25), name=name + "_body"),
         W.cone((0, 0, 0.33), 0.06, 0.07, 0.08, mats["clayjar"], name=name + "_neck", bevel=0.01)]
    return empty(name, o)


# ---------------------------------------------------------------- build
O: dict = {}


def build():
    rng = random.Random(11)
    sc, mats, co = W.setup("story")
    O["cam"] = co
    mats.update(
        tablet=W.M("tablet", (0.66, 0.62, 0.56)), tabline=W.M("tabline", (0.42, 0.38, 0.34)),
        chestwood=W.M("chestwood", (0.42, 0.24, 0.12)),
        gold=W.M("gold", (0.95, 0.70, 0.22), rough=0.35, emit=(0.9, 0.6, 0.15), strength=0.15, clay=0.1),
        clayjar=W.M("clayjar", (0.74, 0.42, 0.26)), road=W.M("road", (0.80, 0.64, 0.44)))
    W.base(mats, r=4.4)
    # the road across the model
    kit.box("road", (0, -0.05, -0.005), (8.6, 0.95, 0.03), mats["road"], 0.02)
    W.hills(mats, rng, n=10, r=4.2, ymin=0.9)
    W.stones(mats, rng, n=16, r=3.8)
    W.sky_card(mats, "story")
    sunm = W.M("sun", (1.0, 0.86, 0.5), emit=(1.0, 0.8, 0.45), strength=4.0, clay=0.2)
    W.ball((-1.6, 4.4, 2.6), 0.55, sunm, scale=(1, 0.3, 1), name="sun")  # setting, on the side he walks away to
    W.clouds(mats, rng, [(-2.6, 4.0, 4.4, 1.0), (1.4, 4.1, 5.2, 0.8), (3.0, 4.0, 3.9, 0.7)],
             W.M("cloudm", (0.98, 0.93, 0.88), rough=0.9))
    for loc, s in [((-2.9, 2.0, 0), 1.1), ((2.9, 1.8, 0), 0.95), ((-0.6, 2.9, 0), 0.85), ((1.6, 3.0, 0), 0.8)]:
        W.tree(mats, rng, loc, s)
    for loc, rz in [((-1.9, 2.4, 0), 0.6), ((-1.4, 2.7, 0), -0.4), ((2.2, 2.6, 0), 2.6)]:
        W.parent(W.lamb(mats, rng), "sheep", loc, rz, 0.45)

    O["jesus"] = person(mats, "jesus", W.M("jrobe", (0.93, 0.90, 0.83)), W.M("jskin", (0.60, 0.40, 0.26)),
                        beard=True, mantle=W.M("jmantle", (0.66, 0.16, 0.13)), hair_col=W.M("jhair", (0.24, 0.15, 0.09)))
    O["man"] = person(mats, "man", W.M("mrobe", (0.42, 0.20, 0.48)), W.M("mskin", (0.68, 0.47, 0.32)),
                      sash=mats["gold"], hair_col=W.M("mhair", (0.12, 0.08, 0.05)), brows=True, necklace=mats["gold"])
    O["dis"] = [person(mats, f"d{i}", W.M(f"drobe{i}", c), W.M(f"dskin{i}", sk), cloth=W.M(f"dcloth{i}", cl),
                       beard=i != 1)
                for i, (c, sk, cl) in enumerate([((0.36, 0.42, 0.56), (0.58, 0.38, 0.24), (0.88, 0.82, 0.70)),
                                                 ((0.48, 0.52, 0.36), (0.66, 0.45, 0.30), (0.80, 0.74, 0.60)),
                                                 ((0.56, 0.36, 0.24), (0.52, 0.34, 0.22), (0.90, 0.86, 0.76))])]
    O["mom"] = person(mats, "mom", W.M("prob", (0.50, 0.44, 0.38)), W.M("pskin", (0.58, 0.38, 0.25)),
                      cloth=W.M("pcloth", (0.62, 0.56, 0.48)))
    O["kid"] = person(mats, "kid", W.M("krob", (0.56, 0.48, 0.40)), W.M("kskin", (0.62, 0.42, 0.28)),
                      hair_col=W.M("khair", (0.14, 0.09, 0.05)), child=True, h=0.55)
    W.cone((1.55, -0.72, 0.04), 0.1, 0.07, 0.07, mats["clayjar"], name="bowl")
    O["pip"] = W.parent(W.lamb(mats, rng, host=True), "pip", (0.55, -1.0, 0), 0.0, 0.62)
    O["pip_head"] = [o for o in O["pip"].children if o.name.split(".")[0] in
                     ("head", "tuft", "ear", "eye", "pupil", "spark", "nose")]
    hp = empty("pip_neck", [], (0, -0.44, 0.55))
    hp.parent = O["pip"]
    for o in O["pip_head"]:
        o.parent = hp
        o.location = o.location - Vector((0, -0.44, 0.55))
    O["pip_neckpiv"] = hp
    # commandments, treasure (both pop in later)
    O["tabs"] = [tablet(mats, f"tab{i}") for i in range(3)]
    tr = [chest(mats, "chestA"), chest(mats, "chestB"), coin_pile(mats, rng, "pile"), urn(mats, "urnA"),
          urn(mats, "urnB")]
    offs = [(-2.55, 0.55, 0, 0.3), (-3.0, 0.25, 0, -0.4), (-2.45, 0.05, 0, 0), (-3.1, 0.7, 0, 0),
            (-2.15, 0.75, 0, 0)]
    O["treasure"] = list(zip(tr, offs))
    return sc, O


# ---------------------------------------------------------------- shots
JX, JY = 0.55, 0.15        # Jesus' spot
KNEEL_X = -0.25            # where the man kneels
POOR = (1.75, -0.45)


HOME = -2.0               # beside his treasure


def man_x(t):
    if t < B[0] + 2.6:
        return HOME
    if t < B[1] + 0.8:
        return lerp(HOME, KNEEL_X, ramp(t, B[0] + 2.6, B[1] + 0.8))
    if t < B[6] + 3.0:
        return KNEEL_X
    return lerp(KNEEL_X, -4.4, ramp(t, B[6] + 3.0, B[8] + 1.0))


SHOTS = [  # (until, target, az, el, dist, lens, drift)
    (lambda: B[0] + 2.6, (-2.35, 0.25, 0.75), -82, 7, 3.6, 50, 0.12),
    (lambda: B[1] + 1.6, (-0.9, 0.1, 0.8), -86, 8, 6.4, 45, 0.05),
    (lambda: B[2], (0.15, 0.15, 0.85), -70, 6, 4.2, 50, 0.06),
    (lambda: B[3], (0.55, 0.1, 1.3), -100, 4, 4.6, 50, 0.04),
    (lambda: B[4], ("man_head",), -72, 4, 2.6, 55, 0.05),
    (lambda: B[5], ("jesus_head",), -110, 3, 2.3, 60, 0.22),
    (lambda: B[6], ("pan",), -88, 8, 5.6, 42, 0.03),
    (lambda: B[6] + 3.2, ("man_head",), -70, 3, 2.2, 60, 0.08),
    (lambda: B[8], (-1.9, 0.2, 0.9), -58, 7, 6.4, 45, 0.04),
    (lambda: 999, ("pip",), -85, 6, 2.5, 60, 0.12),
]


def head_pos(p):
    return p["head"].matrix_world.to_translation() + Vector((0, 0, 0.12))


def camera(t):
    t0 = 0.0
    for until, tgt, az, el, dist, lens, drift in SHOTS:
        u = until()
        if t < u or u == 999:
            k = (t - t0) / max(0.1, u - t0) if u != 999 else (t - t0) / 6.0
            if tgt[0] == "pip":
                v = O["pip"].matrix_world.to_translation() + Vector((0, 0, 0.42))
            elif tgt[0] == "man_head":
                v = head_pos(O["man"])
            elif tgt[0] == "pan":   # his gold on "sell", the poor family on "poor", back to Jesus on "follow"
                x = lerp(-1.9, 1.2, ramp(t, MARKS["sell"] + 0.3, MARKS["poor"] + 0.2))
                x = lerp(x, 0.3, ramp(t, MARKS["follow"] - 0.4, MARKS["follow"] + 0.4))
                v = Vector((x, 0.1, 0.8))
            elif tgt[0] == "jesus_head":
                v = head_pos(O["jesus"])
            else:
                v = Vector(tgt)
            W.aim(O["cam"], v, az + 4 * k, el, dist * (1 - drift * k), lens)
            return
        t0 = u


def pose_frame(sc, O_, i):
    t = i / FPS
    J, M_ = O["jesus"], O["man"]
    # --- the rich man
    mx = man_x(t)
    running = B[0] + 2.6 <= t < B[1] + 0.8
    leaving = t >= B[6] + 2.6
    kneel = ramp(t, B[1] + 0.6, B[1] + 1.2) * (1 - ramp(t, B[3], B[3] + 0.5))
    proud = ramp(t, B[3] + 0.3, B[3] + 0.9) * (1 - ramp(t, B[4] + 0.5, B[4] + 1.2))
    sad = ramp(t, B[6] + 0.2, B[6] + 1.2)
    face = 0.85 if not leaving else lerp(0.85, -1.2, ramp(t, B[6] + 2.6, B[6] + 3.3))
    if t < B[0] + 2.6:
        face = 0.35            # the hook: standing by his gold, almost facing us
    look_treasure = ramp(t, B[5] + 1.0, B[5] + 1.8) * (1 - ramp(t, B[6] + 0.2, B[6] + 0.9))
    armsM = (-1.1 * kneel + 0.1, 0.25) if kneel > 0.05 else (0.1, 0.12)
    pose(M_, (mx, 0.05), face, t, kneel=kneel, walk=1.0 if running else (0.45 if leaving else 0.0),
         lean=0.25 if running else 0.1 * kneel, head=(0.1 * kneel, 0, -0.9 * look_treasure), proud=proud, sad=sad,
         armL=armsM, armR=armsM, blink_seed=1.3)
    # --- Jesus: faces the man; counts commandments; gestures to treasure and the poor; watches him go
    turn_poor = ramp(t, MARKS["poor"] - 0.3, MARKS["poor"] + 0.3) * (1 - ramp(t, MARKS["follow"], MARKS["follow"] + 0.5))
    face_j = lerp(-0.85, 0.35, turn_poor) - 0.35 * ramp(t, B[6] + 2.0, B[8])
    count = sum(ramp(t, MARKS[k] - 0.1, MARKS[k] + 0.2) for k in ("steal", "lie", "honor")) * (
        1 - ramp(t, B[3] - 0.4, B[3]))
    reach = ramp(t, MARKS["sell"] - 0.3, MARKS["sell"] + 0.2) * (1 - ramp(t, B[6], B[6] + 0.6))
    open_arms = ramp(t, MARKS["follow"] - 0.2, MARKS["follow"] + 0.3) * (1 - ramp(t, B[6], B[6] + 0.8))
    armR = (0.1 - 0.5 * count / 3 - 1.0 * reach - 0.4 * open_arms, 0.12 + 0.2 * reach + 0.5 * open_arms)
    armL = (0.1 - 0.4 * open_arms, 0.12 + 0.5 * open_arms)
    love = ramp(t, B[4] + 0.3, B[4] + 1.5) * (1 - ramp(t, B[5], B[5] + 0.5))
    pose(J, (JX, JY), face_j, t, head=(0.12 * love, 0.08 * love, 0), armL=armL, armR=armR, blink_seed=0.4)
    # --- disciples, idle
    for k, (d, (x, y, f)) in enumerate(zip(O["dis"], [(1.35, 0.9, 1.9), (1.85, 0.45, 1.7), (1.05, 1.45, 2.2)])):
        pose(d, (x, y), f + 0.05 * math.sin(t * 0.7 + k), t, head=(0, 0.06 * math.sin(t * 0.9 + k * 2), 0),
             blink_seed=k * 1.1)
    # --- poor family by the road, mother sitting
    pose(O["mom"], POOR, 0.5, t, kneel=1.0, armL=(-0.9, 0.2), armR=(-0.9, 0.2), blink_seed=2.2,
         head=(0.15, 0, 0))
    pose(O["kid"], (POOR[0] - 0.45, POOR[1] + 0.05), 0.2, t, armL=(0.1, 0.12), armR=(-0.4, 0.1), blink_seed=0.9,
         s=0.85)
    # --- Pip the lamb, at the front, watching; looks up at Jesus near the end
    up = ramp(t, B[7] + 1.5, B[7] + 2.5)
    O["pip"].rotation_euler = (0, 0, lerp(-0.25, 0.9, up) if t > B[1] else 0.15)
    O["pip_neckpiv"].rotation_euler = (-0.45 * up + 0.04 * math.sin(t * 2.0), 0, 0.15 * math.sin(t * 0.8))
    # --- tablets pop up one by one beside Jesus, then go
    for k, (tb, key) in enumerate(zip(O["tabs"], ("steal", "lie", "honor"))):
        s = pop(t, MARKS[key]) * (1 - ramp(t, B[3] - 0.3, B[3] + 0.1))
        tb.location = (JX - 0.55 + 0.55 * k, JY - 0.25, 1.62 + 0.12 * (k == 1) + 0.04 * math.sin(t * 2 + k))
        tb.rotation_euler = (0, 0, -0.25)
        tb.scale = (s, s, s)
    # --- treasure pops up around the man, then goes with him
    for k, (o, (x, y, z, rz)) in enumerate(O["treasure"]):
        o.location = (x, y, z)
        o.rotation_euler = (0, 0, rz)
    camera(t)
    pts = {"tab%d" % k: tuple(tb.matrix_world.to_translation() + Vector((0, 0, 0.42))) for k, tb in
           enumerate(O["tabs"])}
    pts["man"] = tuple(head_pos(M_) + Vector((0, 0, 0.3)))
    pts["jesus"] = tuple(head_pos(J) + Vector((0, 0, 0.3)))
    return {"pts": pts}


if __name__ == "__main__":
    kit.run(build, pose_frame, N_FRAMES)

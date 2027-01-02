"""Little Lamb Stories props, set pieces and animals, in the same hand-made clay look.

build(kind, mats, rng, args, W, kit, name=...) returns one empty holding the pieces, origin at its base
(a held thing: at the grip), facing -Y like the people.
"""
from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector


def materials(W):
    M = W.M
    return dict(
        tablet=M("tablet", (0.66, 0.62, 0.56)), tabline=M("tabline", (0.42, 0.38, 0.34)),
        chestwood=M("chestwood", (0.42, 0.24, 0.12)),
        gold=M("gold", (0.95, 0.70, 0.22), rough=0.35, emit=(0.9, 0.6, 0.15), strength=0.15, clay=0.1),
        copper=M("copper", (0.62, 0.36, 0.20), rough=0.45, clay=0.1),
        clayjar=M("clayjar", (0.74, 0.42, 0.26)), road=M("road", (0.80, 0.64, 0.44)),
        flame=M("flame", (1.0, 0.62, 0.22), emit=(1.0, 0.42, 0.08), strength=3.6, clay=0), flame2=M("flame2", (1.0, 0.86, 0.5), emit=(1.0, 0.72, 0.30), strength=6.5, clay=0), warmroom=M("warmroom", (1.0, 0.72, 0.42), emit=(1.0, 0.56, 0.24), strength=1.6, clay=0.2),
        wall=M("wall", (0.88, 0.78, 0.62)), wall2=M("wall2", (0.80, 0.68, 0.52)), roof=M("roof", (0.62, 0.48, 0.34)),
        door=M("door", (0.30, 0.18, 0.10)), marble=M("marble", (0.93, 0.90, 0.84)),
        donkey=M("donkey", (0.52, 0.47, 0.42)), donkey2=M("donkey2", (0.86, 0.82, 0.76)),
        mane2=M("mane2", (0.22, 0.18, 0.16)), bush=M("bush", (0.30, 0.42, 0.22)),
        thorn=M("thorn", (0.40, 0.28, 0.18)), sycamore=M("sycamore", (0.40, 0.55, 0.28)),
        water=M("water", (0.36, 0.62, 0.78), rough=0.25, clay=0.05), cloth2=M("cloth2", (0.94, 0.92, 0.86)),
        bread=M("bread", (0.82, 0.58, 0.30)), basketm=M("basketm", (0.66, 0.48, 0.26)),
        fish=M("fishm", (0.62, 0.66, 0.70)), armor=M("armor", (0.64, 0.44, 0.22), rough=0.38, clay=0.1),
        red=M("redcloth", (0.66, 0.16, 0.13)),
        straw=M("straw", (0.88, 0.72, 0.38)), plank=M("plank", (0.50, 0.33, 0.18)),
        swaddle=M("swaddle", (0.96, 0.94, 0.88)), babyskin=M("babyskin", (0.70, 0.50, 0.36)),
        starm=M("starm", (1.0, 0.90, 0.55), emit=(1.0, 0.85, 0.45), strength=6.0, clay=0.1),
        wing=M("wing", (0.97, 0.95, 0.90), rough=0.7),
        pig=M("pig", (0.93, 0.68, 0.64)), pig2=M("pig2", (0.80, 0.50, 0.48)),
        mud=M("mud", (0.42, 0.30, 0.20), rough=0.6),
        lake=M("lake", (0.30, 0.52, 0.66), rough=0.3, clay=0.05), foam=M("foam", (0.92, 0.95, 0.97), rough=0.5),
        stormc=M("stormc", (0.40, 0.42, 0.50), rough=0.9), sail=M("sail", (0.93, 0.89, 0.80), rough=0.8),
        fishbody=M("fishbody", (0.38, 0.52, 0.64)), fishbelly=M("fishbelly", (0.82, 0.86, 0.84)),
        wine=M("wine", (0.36, 0.035, 0.09), rough=0.22, clay=0.05), stonejar=M("stonejar", (0.80, 0.74, 0.64)), leaf=M("leaf", (0.36, 0.50, 0.25)),
        sand=M("sand", (0.90, 0.76, 0.50)), soil=M("soil", (0.36, 0.24, 0.16)), soil2=M("soil2", (0.46, 0.31, 0.20)), rainm=M("rainm", (0.80, 0.88, 0.96), rough=0.3, clay=0), iron=M("iron", (0.42, 0.42, 0.44), rough=0.45),
        reed=M("reed", (0.45, 0.55, 0.26)), reedtop=M("reedtop", (0.42, 0.27, 0.16)), palmleaf=M("palmleaf", (0.34, 0.52, 0.26)), sandstone=M("sandstone", (0.86, 0.72, 0.50)), pitch=M("pitch", (0.13, 0.09, 0.07), rough=0.45),
        petal=M("petal", (0.95, 0.62, 0.60)), petal2=M("petal2", (0.98, 0.88, 0.70)), linen=M("linen", (0.95, 0.92, 0.86)), grape=M("grape", (0.36, 0.16, 0.36), rough=0.5),
        shine=M("shine", (1.0, 0.95, 0.84), emit=(1.0, 0.86, 0.60), strength=0.55, clay=0.3), mouth=M("mouth", (0.18, 0.08, 0.08), rough=0.9), eyewhite=M("eyewhite", (0.97, 0.96, 0.92)),
    )


def _grp(name, objs, loc=(0, 0, 0), rz=0.0, s=1.0):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.location, e.rotation_euler.z, e.scale = loc, rz, (s, s, s)
    return e


def build(kind, mats, rng, args, W, kit, name=None):
    name = name or kind
    loc = args.pop("at", (0, 0, 0))
    if len(loc) == 2:
        loc = (*loc, 0)
    rz, s = args.pop("rz", 0.0), args.pop("s", 1.0)
    objs = globals()["p_" + kind](mats, rng, W, kit, name, **args)
    return _grp(name, objs, loc, rz, s)


# ---------------------------------------------------------------- small things
def p_tablet(m, rng, W, kit, n):
    o = [kit.box(n + "_slab", (0, 0, 0.16), (0.24, 0.06, 0.26), m["tablet"], 0.03),
         W.cone((0, 0, 0.29), 0.12, 0.12, 0.05, m["tablet"], rot=(math.pi / 2, 0, 0), name=n + "_top", bevel=0.02)]
    for z in (0.22, 0.17, 0.12):
        o.append(kit.box(n + "_line", (0, -0.032, z), (0.15, 0.01, 0.014), m["tabline"], 0.004))
    return o


def p_chest(m, rng, W, kit, n):
    o = [kit.box(n + "_box", (0, 0, 0.13), (0.42, 0.28, 0.26), m["chestwood"], 0.03),
         kit.box(n + "_lid", (0, 0.02, 0.3), (0.43, 0.29, 0.09), m["chestwood"], 0.04),
         kit.box(n + "_band", (0, -0.142, 0.17), (0.05, 0.01, 0.3), m["gold"], 0.005)]
    for i in range(9):
        o.append(W.cone((-0.15 + 0.04 * i, -0.17 - 0.02 * (i % 3), 0.01 + 0.015 * (i % 2)), 0.045, 0.045, 0.014,
                        m["gold"], name=n + "_coin", bevel=0.004))
    return o


def p_coins(m, rng, W, kit, n, count=26, metal="gold"):
    o = []
    for i in range(count):
        a, r = rng.uniform(0, 6.3), rng.uniform(0, 0.2) * (1 - i / (count + 8))
        o.append(W.cone((r * math.cos(a), r * math.sin(a), 0.012 + i * 0.008), 0.05, 0.05, 0.014, m[metal],
                        name=n + "_coin", bevel=0.004))
    return o


def p_coin(m, rng, W, kit, n, metal="gold", r=0.05):
    """One coin, standing up so it reads from the side."""
    return [W.cone((0, 0, 0), r, r, 0.016, m[metal], rot=(math.pi / 2, 0, 0), name=n + "_c", bevel=0.004)]


def p_urn(m, rng, W, kit, n):
    return [W.ball((0, 0, 0.16), 0.13, m["clayjar"], scale=(1, 1, 1.25), name=n + "_body"),
            W.cone((0, 0, 0.33), 0.06, 0.07, 0.08, m["clayjar"], name=n + "_neck", bevel=0.01)]


def p_staff(m, rng, W, kit, n, top=0.95, bottom=-0.8):
    """Shepherd's crook, origin at the hand grip."""
    o = [W.rod((0, 0, bottom), (0, 0, top), 0.028, m["wood"], name=n + "_pole")]
    pts = [(0.12 * (1 - math.cos(a)), 0, top + 0.12 * math.sin(a)) for a in [i * math.pi / 6 for i in range(7)]]
    for a, b in zip(pts, pts[1:]):
        o.append(W.rod(a, b, 0.028, m["wood"], name=n + "_crook"))
    return o


def p_basket(m, rng, W, kit, n, loaves=5, fish=2):
    o = [W.cone((0, 0, 0.08), 0.16, 0.2, 0.16, m["basketm"], name=n + "_b", bevel=0.03)]
    for i in range(loaves):
        a = i / max(1, loaves) * 6.28
        o.append(W.ball((0.09 * math.cos(a), 0.09 * math.sin(a), 0.18), 0.06, m["bread"], scale=(1.2, 1, 0.7),
                        name=n + "_loaf"))
    for i in range(fish):
        o.append(W.ball((-0.04 + 0.08 * i, 0.0, 0.22), 0.05, m["fish"], scale=(2.0, 0.6, 0.7), rot=(0, 0, 0.4 * i),
                        name=n + "_fish"))
    return o


def p_stone(m, rng, W, kit, n, r=0.05):
    return [W.ball((0, 0, 0), r, m["stone"], scale=(1.2, 1.0, 0.85), seg=20, name=n + "_s")]


def p_bandage(m, rng, W, kit, n):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.03, location=(0, 0, 0))
    t = bpy.context.object
    W.smooth_obj(t)
    t.data.materials.append(m["cloth2"])
    return [t]


# ---------------------------------------------------------------- set pieces
def p_house(m, rng, W, kit, n, w=1.3, d=1.0, h=0.95, wall="wall"):
    o = [kit.box(n + "_walls", (0, 0, h / 2), (w, d, h), m[wall], 0.06),
         kit.box(n + "_roof", (0, 0, h + 0.04), (w + 0.14, d + 0.14, 0.1), m["roof"], 0.04),
         kit.box(n + "_door", (0.2, -d / 2 - 0.005, 0.3), (0.3, 0.04, 0.58), m["door"], 0.03),
         W.cone((0.2, -d / 2 - 0.002, 0.59), 0.15, 0.15, 0.04, m["door"], rot=(math.pi / 2, 0, 0), name=n + "_arch",
                bevel=0.01),
         kit.box(n + "_win", (-0.32, -d / 2 - 0.005, 0.6), (0.2, 0.04, 0.18), m["door"], 0.02)]
    for i in range(5):  # the parapet's little clay bumps
        o.append(W.ball((-w / 2 + 0.1 + i * (w - 0.2) / 4, -d / 2 - 0.02, h + 0.1), 0.05, m["roof"], seg=16,
                        name=n + "_bump"))
    return o


def p_column(m, rng, W, kit, n, h=2.2):
    return [W.cone((0, 0, 0.06), 0.24, 0.24, 0.12, m["marble"], name=n + "_base", bevel=0.03),
            W.cone((0, 0, h / 2), 0.15, 0.13, h - 0.2, m["marble"], name=n + "_shaft", bevel=0.02),
            kit.box(n + "_cap", (0, 0, h - 0.05), (0.42, 0.42, 0.12), m["marble"], 0.03)]


def p_temple(m, rng, W, kit, n, cols=5, span=4.6, depth=1.2, h=2.2):
    o = [kit.box(n + "_step1", (0, 0, 0.05), (span + 0.6, depth + 0.6, 0.1), m["marble"], 0.03),
         kit.box(n + "_step2", (0, 0.1, 0.15), (span + 0.3, depth + 0.3, 0.1), m["marble"], 0.03),
         kit.box(n + "_back", (0, depth / 2 + 0.05, h / 2 + 0.2), (span + 0.2, 0.2, h), m["wall"], 0.04),
         kit.box(n + "_lintel", (0, 0.1, h + 0.35), (span + 0.5, depth + 0.4, 0.3), m["marble"], 0.04)]
    for i in range(cols):
        x = -span / 2 + i * span / (cols - 1)
        for c in p_column(m, rng, W, kit, n + "_c", h=h):
            c.location.x += x
            c.location.y += -depth / 2 + 0.1
            c.location.z += 0.2
            o.append(c)
    return o


def p_offering_box(m, rng, W, kit, n):
    """The temple's offering chest with a trumpet-shaped mouth."""
    return [kit.box(n + "_box", (0, 0, 0.22), (0.5, 0.4, 0.44), m["chestwood"], 0.04),
            kit.box(n + "_band", (0, -0.202, 0.3), (0.52, 0.02, 0.06), m["gold"], 0.01),
            W.cone((0, 0, 0.55), 0.06, 0.17, 0.26, m["gold"], name=n + "_horn", bevel=0.02)]


def p_sycamore(m, rng, W, kit, n, s=1.0):
    """A big low-branched sycamore fig: the branch at about 1.35 is where someone can sit."""
    t = m["trunk"]
    o = [W.rod((0, 0, 0), (0.05, 0, 1.2), 0.17, t, name=n + "_trunk"),
         W.rod((0.04, 0, 0.85), (0.8, -0.05, 1.15), 0.09, t, name=n + "_branch"),
         W.rod((0.0, 0, 1.05), (-0.6, 0.1, 1.55), 0.08, t, name=n + "_branch"),
         W.rod((0.05, 0, 1.15), (0.1, 0.25, 2.1), 0.08, t, name=n + "_branch")]
    leaves = 0
    while leaves < 26:
        x, y, z = rng.uniform(-1.1, 1.2), rng.uniform(-0.2, 0.7), rng.uniform(1.85, 2.6)
        if (x - 0.5) ** 2 + (y + 0.05) ** 2 + (z - 1.7) ** 2 < 0.62 ** 2:
            continue        # keep the sitter's head clear of leaves
        leaves += 1
        o.append(W.ball((x, y, z), rng.uniform(0.22, 0.34), m["sycamore" if rng.random() < 0.6 else "olive"], seg=24,
                        name=n + "_leaves"))
    return o


def p_bush(m, rng, W, kit, n, thorns=True, r=0.45):
    o = []
    for _ in range(9):
        o.append(W.ball((rng.uniform(-r, r), rng.uniform(-r * 0.6, r * 0.6), rng.uniform(0.12, 0.35)),
                        rng.uniform(0.14, 0.2), m["bush"], seg=20, name=n + "_leaf"))
    if thorns:
        for _ in range(14):
            a = rng.uniform(0, 6.28)
            x0, y0 = rng.uniform(-r * 0.6, r * 0.6), rng.uniform(-r * 0.4, r * 0.4)
            o.append(W.rod((x0, y0, 0.1), (x0 + 0.35 * math.cos(a), y0 + 0.25 * math.sin(a), rng.uniform(0.3, 0.55)),
                           0.014, m["thorn"], name=n + "_twig"))
    return o


def p_rocks(m, rng, W, kit, n, r=0.6, count=6):
    o = []
    for i in range(count):
        a = i / count * 6.28 + rng.uniform(-0.3, 0.3)
        o.append(W.ball((r * 0.6 * math.cos(a), r * 0.4 * math.sin(a), 0.1), rng.uniform(0.2, 0.34),
                        m["rock" if i % 2 else "rock2"], scale=(1.2, 1.0, 0.8), seg=24, name=n + "_rock"))
    return o


def p_stream(m, rng, W, kit, n, length=8.6, w=0.5):
    o = [kit.box(n + "_water", (0, 0, -0.005), (length, w, 0.035), m["water"], 0.015)]
    for i in range(12):
        o.append(W.ball((rng.uniform(-length / 2, length / 2), rng.choice([-1, 1]) * (w / 2 + 0.03), 0.0),
                        rng.uniform(0.05, 0.1), m["stone"], scale=(1.2, 1, 0.6), seg=16, name=n + "_pebble"))
    return o


def p_fence(m, rng, W, kit, n, length=2.0, posts=6):
    o = []
    for i in range(posts):
        x = -length / 2 + i * length / (posts - 1)
        o.append(W.rod((x, 0, 0), (x, 0, 0.45), 0.035, m["wood"], name=n + "_post"))
    for z in (0.18, 0.36):
        o.append(W.rod((-length / 2, 0, z), (length / 2, 0, z), 0.025, m["wood"], name=n + "_rail"))
    return o


# ---------------------------------------------------------------- animals
def p_donkey(m, rng, W, kit, n):
    D, L = m["donkey"], m["donkey2"]
    o = [W.ball((0, 0.05, 0.62), 0.24, D, scale=(0.95, 1.75, 0.95), name=n + "_body"),
         W.rod((0, -0.3, 0.7), (0, -0.48, 0.98), 0.1, D, name=n + "_neck"),
         W.ball((0, -0.58, 0.98), 0.13, D, scale=(0.9, 1.6, 0.95), rot=(0.5, 0, 0), name=n + "_head"),
         W.ball((0, -0.74, 0.9), 0.09, L, scale=(1.05, 1.0, 0.9), name=n + "_muzzle"),
         W.rod((0, 0.42, 0.72), (0, 0.55, 0.45), 0.025, D, name=n + "_tail"),
         W.ball((0, 0.56, 0.42), 0.04, m["mane2"], name=n + "_tailtip"),
         W.ball((0, 0.05, 0.62), 0.2, m["red"], scale=(1.12, 0.7, 0.9), name=n + "_blanket")]
    for i in range(5):
        o.append(W.ball((0, -0.3 - 0.05 * i, 0.82 + 0.05 * i), 0.04, m["mane2"], seg=16, name=n + "_mane"))
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.07, -0.5, 1.15), 0.05, D, scale=(0.6, 0.5, 2.1), rot=(0.2, sx * 0.25, 0),
                        name=n + "_ear"))
        o.append(W.ball((sx * 0.085, -0.66, 1.03), 0.025, m["pupil"], seg=16, name=n + "_eye"))
        o.append(W.ball((sx * 0.085 - 0.006, -0.68, 1.04), 0.006, m["spark"], seg=10, name=n + "_spk"))
        for y in (-0.22, 0.32):
            o.append(W.rod((sx * 0.13, y, 0.0), (sx * 0.13, y, 0.5), 0.05, D, name=n + "_leg"))
            o.append(W.ball((sx * 0.13, y - 0.01, 0.03), 0.055, m["mane2"], scale=(1, 1.2, 0.6), seg=16,
                            name=n + "_hoof"))
    return o


def p_lion(m, rng, W, kit, n, lying=False):
    return W.lion(m, rng, lying=lying)


def p_sheep(m, rng, W, kit, n):
    return W.lamb(m, rng)


# ---------------------------------------------------------------- armour and weapons (nothing sharp shown up close)
def p_spear(m, rng, W, kit, n, top=1.2, bottom=-0.9):
    """A long spear held upright, origin at the grip."""
    return [W.rod((0, 0, bottom), (0, 0, top), 0.03, m["wood"], name=n + "_shaft"),
            W.cone((0, 0, top + 0.08), 0.05, 0.0, 0.18, m["armor"], name=n + "_tip", bevel=0.0)]


def p_sling(m, rng, W, kit, n):
    """A shepherd's sling hanging from the hand: two cords and a little pouch."""
    return [W.rod((0, 0, 0), (0.03, 0, -0.28), 0.008, m["thorn"], name=n + "_cord"),
            W.rod((0, 0, 0), (-0.03, 0, -0.28), 0.008, m["thorn"], name=n + "_cord"),
            W.ball((0, 0, -0.3), 0.04, m["basketm"], scale=(1.2, 0.8, 0.7), name=n + "_pouch")]


def p_armor(m, rng, W, kit, n, h=0.95):
    """King Saul's armour, far too big: a bronze coat and helmet that swallow a boy."""
    return [W.cone((0, 0, h / 2), 0.36, 0.22, h, m["armor"], name=n + "_coat", bevel=0.04),
            W.ball((0, 0, h + 0.16), 0.22, m["armor"], scale=(1, 1, 0.8), name=n + "_helm"),
            W.cone((0, 0, h + 0.33), 0.03, 0.01, 0.12, m["armor"], name=n + "_crest", bevel=0.0)]


def p_tent(m, rng, W, kit, n, cloth="cloth2"):
    return [W.cone((0, 0, 0.45), 0.6, 0.02, 0.9, m[cloth], name=n + "_tent", bevel=0.02),
            kit.box(n + "_door", (0, -0.42, 0.2), (0.22, 0.12, 0.38), m["door"], 0.03)]


# ---------------------------------------------------------------- the nativity
def p_stable(m, rng, W, kit, n, w=1.7, d=1.0, h=1.15):
    """An open wooden stable: back wall, corner posts, a sloped roof with straw on the floor."""
    o = [kit.box(n + "_back", (0, d / 2, h / 2), (w, 0.1, h), m["plank"], 0.03),
         kit.box(n + "_floor", (0, 0.05, 0.03), (w - 0.1, d - 0.1, 0.04), m["straw"], 0.01),
         kit.box(n + "_roof", (0, 0.02, h + 0.1), (w + 0.25, d + 0.35, 0.08), m["roof"], 0.03)]
    o[-1].rotation_euler.x = -0.18
    for sx in (-1, 1):
        o.append(kit.box(n + "_side", (sx * w / 2, d / 4, h / 2), (0.08, d / 2, h), m["plank"], 0.02))
        o.append(W.rod((sx * w / 2, -d / 2 + 0.05, 0), (sx * w / 2, -d / 2 + 0.05, h + 0.02), 0.045, m["wood"],
                       name=n + "_post"))
    for i in range(14):
        x, y = rng.uniform(-w / 2 + 0.1, w / 2 - 0.1), rng.uniform(-d / 2 + 0.05, d / 2 - 0.1)
        o.append(W.ball((x, y, 0.03), rng.uniform(0.05, 0.09), m["straw"], scale=(1.6, 1.0, 0.4), seg=16,
                        name=n + "_hay"))
    return o


def p_manger(m, rng, W, kit, n):
    o = [kit.box(n + "_box", (0, 0, 0.2), (0.42, 0.24, 0.12), m["plank"], 0.02)]
    for sx in (-1, 1):
        o.append(W.rod((sx * 0.18, -0.1, 0), (sx * 0.18, -0.1, 0.22), 0.025, m["plank"], name=n + "_leg"))
        o.append(W.rod((sx * 0.18, 0.1, 0), (sx * 0.18, 0.1, 0.22), 0.025, m["plank"], name=n + "_leg"))
    for i in range(7):
        o.append(W.ball((rng.uniform(-0.15, 0.15), rng.uniform(-0.07, 0.07), 0.27), 0.05, m["straw"],
                        scale=(1.8, 0.8, 0.5), seg=16, name=n + "_hay"))
    return o


def p_baby(m, rng, W, kit, n, asleep=False):
    """Baby Jesus, swaddled and propped up on the hay, looking out (-Y); origin under him. asleep=True: eyes closed."""
    eye = dict(scale=(1.45, 0.6, 0.32)) if asleep else {}
    return [W.ball((0, 0.03, 0.08), 0.075, m["swaddle"], scale=(0.95, 0.85, 1.25), rot=(0.5, 0, 0), name=n + "_wrap"),
            W.ball((0, 0.0, 0.175), 0.055, m["babyskin"], name=n + "_head"),
            W.ball((0, 0.025, 0.19), 0.062, m["swaddle"], scale=(1.1, 0.9, 1.05), name=n + "_hood"),
            W.ball((-0.019, -0.05, 0.18), 0.009, m["pupil"], seg=12, **eye, name=n + "_eye"),
            W.ball((0.019, -0.05, 0.18), 0.009, m["pupil"], seg=12, **eye, name=n + "_eye"),
            W.ball((0, -0.054, 0.163), 0.007, m["babyskin"], seg=10, name=n + "_nose")]


def p_star(m, rng, W, kit, n, r=0.16):
    """The star over Bethlehem: a warm glowing ball with four rays, facing the camera (-Y)."""
    o = [W.ball((0, 0, 0), r, m["starm"], name=n + "_core")]
    for i in range(4):
        a = i * math.pi / 2
        o.append(W.cone((math.sin(a) * r * 1.3, 0, math.cos(a) * r * 1.3), r * 0.6, 0.0, r * 2.2, m["starm"],
                        rot=(0, a, 0), name=n + "_ray", bevel=0.0))
    return o


def p_wings(m, rng, W, kit, n):
    """Soft clay wings, to stand behind the angel."""
    o = []
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.2, 0.08, 0.95), 0.2, m["wing"], scale=(0.9, 0.25, 1.6), rot=(0, sx * 0.5, 0),
                        name=n + "_wing"))
        o.append(W.ball((sx * 0.3, 0.1, 0.72), 0.14, m["wing"], scale=(0.9, 0.25, 1.4), rot=(0, sx * 0.7, 0),
                        name=n + "_wing"))
    return o


def p_pig(m, rng, W, kit, n):
    """A round clay pig about 0.4 tall, facing -Y."""
    P, Q = m["pig"], m["pig2"]
    o = [W.ball((0, 0.05, 0.24), 0.17, P, scale=(0.95, 1.4, 0.9), name=n + "_body"),
         W.ball((0, -0.2, 0.3), 0.12, P, name=n + "_head"),
         W.cone((0, -0.32, 0.28), 0.055, 0.05, 0.06, Q, rot=(math.pi / 2, 0, 0), name=n + "_snout", bevel=0.01)]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.07, -0.21, 0.42), 0.04, Q, scale=(1, 0.5, 1.3), rot=(0.4, sx * 0.3, 0), name=n + "_ear"))
        o.append(W.ball((sx * 0.045, -0.3, 0.34), 0.016, m["pupil"], seg=12, name=n + "_eye"))
        o.append(W.ball((sx * 0.018, -0.36, 0.28), 0.01, m["pupil"], seg=10, name=n + "_nostril"))
        for y in (-0.09, 0.18):
            o.append(W.rod((sx * 0.08, y, 0), (sx * 0.08, y, 0.16), 0.035, P, name=n + "_leg"))
    o.append(W.ball((0, 0.28, 0.3), 0.025, Q, name=n + "_tail"))
    return o


def p_mud(m, rng, W, kit, n, r=0.9):
    return [W.ball((0, 0, 0.0), r, m["mud"], scale=(1.0, 0.7, 0.03), name=n + "_mud")]


def p_pouch(m, rng, W, kit, n):
    """A small money pouch hanging from the hand, with a gold coin peeking out."""
    return [W.ball((0, 0, -0.1), 0.075, m["chestwood"], scale=(1, 1, 1.1), name=n + "_bag"),
            W.cone((0, 0, -0.02), 0.03, 0.045, 0.04, m["chestwood"], name=n + "_neck", bevel=0.01),
            W.rod((0, 0, -0.035), (0, 0, 0.0), 0.012, m["thorn"], name=n + "_tie"),
            W.cone((0.03, -0.05, -0.04), 0.03, 0.03, 0.008, m["gold"], rot=(1.2, 0, 0), name=n + "_coin", bevel=0.002)]



# ---------------------------------------------------------------- the lake
def p_lake(m, rng, W, kit, n, rx=3.7, ry=1.9):
    """A flat clay lake laid over the ground, with a sandy shore line."""
    return [W.ball((0, 0, -0.01), 1.0, m["road"], scale=(rx + 0.15, ry + 0.12, 0.03), name=n + "_shore"),
            W.ball((0, 0, 0.0), 1.0, m["lake"], scale=(rx, ry, 0.03), name=n + "_water")]


def _bowl(W, name, rx, ry, depth, z, mat, thick=0.035, n=72, rows=16):
    """An open clay bowl (half an ellipsoid, open side up, rim at height z): a hull people can sit inside."""
    vs, fs = [], []
    for k in range(rows + 1):
        a = math.pi / 2 * k / rows
        for i in range(n):
            t = 2 * math.pi * i / n
            vs.append((rx * math.cos(t) * math.cos(a) ** 0.8, ry * math.sin(t) * math.cos(a) ** 0.8, z - depth * math.sin(a)))
    for k in range(rows):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            fs.append((a, a + n, b + n, b))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    sd = o.modifiers.new("t", "SOLIDIFY")
    sd.thickness, sd.offset = thick, 0
    W.smooth_obj(o)
    return o


def p_boat(m, rng, W, kit, n, length=1.25, width=0.36, sail=True):
    """A fishing boat along X, sitting in the water (the lake hides the lower half), open on top, with mast and sail."""
    L, w = length, width
    o = [_bowl(W, n + "_hull", L, w, 0.62, 0.395, m["plank"]),
         _bowl(W, n + "_inside", L - 0.05, w - 0.035, 0.57, 0.392, m["chestwood"], 0.01)]
    o.append(W.ball((0, 0, 0.07), 1.0, m["wood"], scale=(L * 0.80, w * 0.78, 0.014), name=n + "_deck"))
    pts = [(L * math.cos(t), w * math.sin(t), 0.4) for t in [2 * math.pi * i / 64 for i in range(64)]]
    o += [W.rod(a, b, 0.024, m["wood"], name=n + "_rim") for a, b in zip(pts, pts[1:] + pts[:1])]
    o += [W.rod((-0.25, 0, 0.0), (-0.25, 0, 1.55), 0.03, m["wood"], name=n + "_mast"),
          kit.box(n + "_sail", (-0.25 + 0.27, 0.0, 1.0), (0.5, 0.02, 0.85), m["sail"], 0.02)] if sail else []
    return o


def p_wave(m, rng, W, kit, n, r=0.35, count=5):
    """A clump of rolling clay waves with foamy tops."""
    o = []
    for i in range(count):
        x, rr = (i - (count - 1) / 2) * r * 0.7, r * rng.uniform(0.6, 1.0)
        o.append(W.ball((x, rng.uniform(-0.05, 0.05), 0.0), rr, m["lake"], scale=(1.1, 0.7, 0.6), name=n + "_w"))
        o.append(W.ball((x + rr * 0.15, -0.03, rr * 0.5), rr * 0.45, m["foam"], scale=(1.2, 0.8, 0.45), name=n + "_f"))
    return o


def p_stormcloud(m, rng, W, kit, n, r=0.6):
    o = []
    for i in range(6):
        o.append(W.ball((rng.uniform(-1.3, 1.3) * r, rng.uniform(-0.2, 0.2) * r, rng.uniform(-0.3, 0.3) * r),
                        r * rng.uniform(0.6, 1.0), m["stormc"], scale=(1.3, 0.8, 0.8), name=n + "_c"))
    return o



def p_bigfish(m, rng, W, kit, n):
    """Jonah's great fish: a big, friendly clay fish facing the camera (-Y) with a wide open mouth."""
    B, L = m["fishbody"], m["fishbelly"]
    o = [W.ball((0, 0.3, 0.35), 1.0, B, scale=(0.75, 1.35, 0.7), name=n + "_body"),
         W.ball((0, 0.1, 0.12), 1.0, L, scale=(0.62, 1.15, 0.42), name=n + "_belly"),
         W.ball((0, -0.86, 0.3), 1.0, m["mouth"], scale=(0.5, 0.24, 0.38), name=n + "_mouth"),
         W.ball((0, -0.9, 0.7), 1.0, B, scale=(0.56, 0.2, 0.12), name=n + "_lip"),
         W.cone((0, 1.75, 0.5), 0.05, 0.5, 0.55, B, rot=(math.pi / 2, 0, 0), name=n + "_tail", bevel=0.03),
         W.cone((0, 0.4, 1.05), 0.3, 0.02, 0.4, B, rot=(0.5, 0, 0), name=n + "_fin", bevel=0.02)]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.48, -0.6, 0.78), 0.14, m["eyewhite"], name=n + "_eyew"))
        o.append(W.ball((sx * 0.52, -0.7, 0.8), 0.07, m["pupil"], seg=16, name=n + "_eye"))
        o.append(W.ball((sx * 0.53, -0.76, 0.84), 0.018, m["spark"], seg=10, name=n + "_spk"))
        o.append(W.ball((sx * 0.75, 0.0, 0.3), 0.2, B, scale=(0.3, 1.0, 0.6), rot=(0, sx * 0.6, 0), name=n + "_flip"))
    return o


# ---------------------------------------------------------------- Noah
def p_ark(m, rng, W, kit, n, L=1.15):
    """The ark: a big wooden hull along X with a cabin, little windows and a door on the camera side."""
    o = [W.ball((0, 0, 0.2), 1.0, m["plank"], scale=(L, 0.48, 0.42), name=n + "_hull"),
         W.ball((0, 0, 0.5), 1.0, m["wood"], scale=(L * 0.95, 0.45, 0.02), name=n + "_deck"),
         kit.box(n + "_cabin", (0, 0, 0.78), (L * 1.2, 0.62, 0.52), m["chestwood"], 0.03),
         kit.box(n + "_roof", (0, 0, 1.08), (L * 1.32, 0.76, 0.1), m["roof"], 0.03),
         kit.box(n + "_door", (0.25, -0.315, 0.72), (0.26, 0.03, 0.38), m["door"], 0.02)]
    for x in (-0.45, -0.15, 0.55):
        o.append(kit.box(n + "_win", (x, -0.315, 0.86), (0.13, 0.03, 0.11), m["door"], 0.01))
    for z in (0.1, 0.24, 0.38):
        o.append(W.ball((0, -0.01, z), 1.0, m["chestwood"], scale=(L * (1.0 - 0.25 * (0.38 - z)), 0.485, 0.008),
                        name=n + "_plank"))
    return o


def p_flood(m, rng, W, kit, n, r=4.15):
    """Flood water: a flat disc over the whole base, raised and lowered by z."""
    return [W.cone((0, 0, 0.0), r, r, 0.06, m["lake"], name=n + "_water", bevel=0.02)]


def p_rainbow(m, rng, W, kit, n, r=1.9):
    """A clay rainbow arch standing in the sky, facing the camera."""
    cols = [(0.86, 0.30, 0.26), (0.92, 0.56, 0.24), (0.94, 0.80, 0.34), (0.46, 0.70, 0.36), (0.34, 0.56, 0.80),
            (0.52, 0.42, 0.72)]
    o = []
    for k, c in enumerate(cols):
        mat = W.M(f"rainbow{k}", c, rough=0.8)
        rr = r - k * 0.11
        for i in range(34):
            a = math.pi * i / 33
            o.append(W.ball((rr * math.cos(a), 0, rr * math.sin(a)), 0.065, mat, seg=12, name=n + "_band"))
    return o


def p_dove(m, rng, W, kit, n):
    """A small white dove holding an olive leaf, facing -Y."""
    D = m["wing"]
    o = [W.ball((0, 0, 0), 0.07, D, scale=(0.9, 1.5, 0.9), name=n + "_body"),
         W.ball((0, -0.1, 0.05), 0.045, D, name=n + "_head"),
         W.cone((0, -0.15, 0.05), 0.012, 0.0, 0.03, m["gold"], rot=(math.pi / 2, 0, 0), name=n + "_beak", bevel=0.0),
         W.ball((0, -0.17, 0.035), 0.03, m["sycamore"], scale=(1.6, 0.5, 0.25), name=n + "_leaf")]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.08, 0.02, 0.04), 0.06, D, scale=(1.3, 0.8, 0.25), rot=(0, sx * 0.4, 0), name=n + "_wing"))
        o.append(W.ball((sx * 0.025, -0.13, 0.065), 0.008, m["pupil"], seg=10, name=n + "_eye"))
    return o


# ---------------------------------------------------------------- the house with the hole in its roof
HOLE = (0.76, 0.40)      # half length and half width of the hole


def p_openhouse(m, rng, W, kit, n, w=3.1, d=2.2, h=1.55, hole=True, jamb=0.0):
    """A flat-roofed village house cut open at the front (-Y), a doorway in the right wall, a hole in the middle of the roof."""
    t, hx, hy = 0.10, *HOLE
    o = [kit.box(n + "_back", (0, d / 2 - t / 2, h / 2), (w, t, h), m["wall"], 0.03),
         kit.box(n + "_wallsL", (-w / 2 + t / 2, 0, h / 2), (t, d, h), m["wall"], 0.03),
         kit.box(n + "_wallsR", (w / 2 - t / 2, d / 4 + 0.10, h / 2), (t, d / 2 - 0.2, h), m["wall"], 0.03),
         kit.box(n + "_lintel", (w / 2 - t / 2, -d / 4 + 0.02 + (0.10 if jamb else 0.0), h - 0.10), (t, d / 2 - 0.04 + (0.20 if jamb else 0.0), 0.20), m["wall"], 0.02),
         kit.box(n + "_floor", (0, 0, 0.005), (w - 0.05, d, 0.03), m["wall2"], 0.01)]
    if jamb:                                                # a piece of wall in front of the doorway, so a door fits
        o.append(kit.box(n + "_wallsF", (w / 2 - t / 2, -d / 2 + jamb / 2, (h - 0.2) / 2), (t, jamb, h - 0.2), m["wall"], 0.02))
    for x0, x1, y0, y1 in ((-w / 2 - 0.07, w / 2 + 0.07, -d / 2 - 0.07, d / 2 + 0.07),) if not hole else ((-w / 2 - 0.07, -hx, -d / 2 - 0.07, d / 2 + 0.07), (hx, w / 2 + 0.07, -d / 2 - 0.07, d / 2 + 0.07),
                           (-hx, hx, hy, d / 2 + 0.07), (-hx, hx, -d / 2 - 0.07, -hy)):
        o.append(kit.box(n + "_roofs", ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.045), (x1 - x0, y1 - y0, 0.09), m["roof"], 0.012))
    for i in range(9):                                      # the parapet's clay bumps, as on the other houses
        o.append(W.ball((-w / 2 + 0.05 + i * (w - 0.1) / 8, -d / 2 - 0.05, h + 0.10), 0.05, m["roof"], seg=16, name=n + "_bump"))
    for i in range(5):                                      # beam ends under the front edge
        o.append(W.rod((-w / 2 + 0.3 + i * (w - 0.6) / 4, -d / 2 - 0.10, h - 0.045), (-w / 2 + 0.3 + i * (w - 0.6) / 4, -d / 2 + 0.12, h - 0.045), 0.035, m["plank"], name=n + "_beam"))
    o.append(kit.box(n + "_shelf", (-0.95, d / 2 - 0.17, 1.36), (0.55, 0.14, 0.03), m["plank"], 0.01))
    for x, r in ((-1.12, 0.055), (-0.95, 0.070), (-0.78, 0.050)):
        o.append(W.ball((x, d / 2 - 0.17, 1.375 + r * 0.95), r, m["clayjar"], seg=20, name=n + "_jar"))
        o.append(W.cone((x, d / 2 - 0.17, 1.375 + r * 2.0), r * 0.45, r * 0.6, r * 0.5, m["clayjar"], name=n + "_neck", bevel=0.004))
    for loc, aim, e, size, col in (((0, -2.7, 1.25), (0, 1, -0.12), 34, 1.5, (1.0, 0.86, 0.70)), ((0, 0, h + 1.5), (0, 0.001, -1), 26, 0.7, (1.0, 0.88, 0.66)))[:2 if hole else 1]:
        ld = bpy.data.lights.new(n + "_light", "AREA")       # daylight through the open front, and through the hole once it is open
        ld.energy, ld.size, ld.color = e, size, col
        lo = bpy.data.objects.new(n + "_light", ld)
        lo.location, lo.rotation_euler = loc, Vector(aim).to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(lo)
        o.append(lo)
    return o


def p_roofpiece(m, rng, W, kit, n):
    """One lifted piece of roof: clay on top, sticks underneath. Long side along Y."""
    o = [kit.box(n + "_clay", (0, 0, 0.0), (0.292, 2 * HOLE[1] - 0.012, 0.07), m["roof"], 0.014)]
    for x in (-0.09, 0.0, 0.09):
        o.append(W.rod((x, -HOLE[1] + 0.02, -0.045), (x, HOLE[1] - 0.02, -0.045), 0.016, m["straw"], name=n + "_stick"))
    return o


def p_mat(m, rng, W, kit, n, L=1.42, w=0.60):
    """A woven sleeping mat with two poles, long side along X; origin under its middle."""
    o = [kit.box(n + "_weave", (0, 0, 0.02), (L, w - 0.04, 0.035), m["straw"], 0.012)]
    for i in range(5):
        o.append(kit.box(n + "_band", (-L / 2 + 0.17 + i * (L - 0.34) / 4, 0, 0.022), (0.05, w - 0.03, 0.040), m["red"], 0.006))
    for sy in (-1, 1):
        o.append(W.rod((-L / 2 - 0.08, sy * (w / 2 - 0.01), 0.02), (L / 2 + 0.08, sy * (w / 2 - 0.01), 0.02), 0.022, m["wood"], name=n + "_pole"))
    return o


def p_ropes(m, rng, W, kit, n, L=1.42, w=0.60):
    """Four ropes going straight up from the corners of the mat, one unit long: stretch with sz."""
    return [W.rod((sx * (L / 2 - 0.02), sy * (w / 2 - 0.01), 0.0), (sx * (L / 2 - 0.02), sy * (w / 2 - 0.01), 1.0), 0.012, m["straw"], name=n + "_rope")
            for sx in (-1, 1) for sy in (-1, 1)]


def p_matroll(m, rng, W, kit, n):
    """The mat rolled up, long side along Y: it rides on his shoulders."""
    o = [W.rod((0, -0.34, 0), (0, 0.34, 0), 0.085, m["straw"], name=n + "_roll")]
    for y in (-0.2, 0.2):
        o.append(W.rod((0, y - 0.022, 0), (0, y + 0.022, 0), 0.090, m["red"], name=n + "_tie"))
    return o


# ---------------------------------------------------------------- the wise men's journey
def p_camel(m, rng, W, kit, n, blanket=(0.62, 0.16, 0.14), trim="gold"):
    """A one-humped clay camel looking out along -Y: long bent neck, small sleepy head, woven saddle cloth with tassels."""
    D, L = W.M("camel", (0.74, 0.55, 0.36)), W.M("camel2", (0.86, 0.72, 0.54))
    cl = W.M(n + "_blanketm", blanket)
    o = [W.ball((0, 0.05, 0.80), 0.25, D, scale=(0.92, 1.80, 0.98), name=n + "_body"),
         W.ball((0, 0.10, 1.02), 0.17, D, scale=(0.85, 1.15, 1.10), name=n + "_hump"),
         W.rod((0, -0.36, 0.80), (0, -0.60, 0.80), 0.105, D, name=n + "_neck"),
         W.rod((0, -0.58, 0.78), (0, -0.70, 1.20), 0.088, D, name=n + "_neck"),
         W.ball((0, -0.76, 1.25), 0.105, D, scale=(0.92, 1.35, 0.92), rot=(0.25, 0, 0), name=n + "_head"),
         W.ball((0, -0.88, 1.20), 0.075, L, scale=(1.0, 1.15, 0.85), name=n + "_muzzle"),
         W.ball((0, -0.71, 1.36), 0.055, W.M("camel3", (0.52, 0.36, 0.22)), scale=(1.1, 1.2, 0.8), seg=20, name=n + "_tuft"),
         W.rod((0, 0.47, 0.88), (0, 0.55, 0.58), 0.020, D, name=n + "_tail"),
         W.ball((0, 0.555, 0.54), 0.036, m["mane2"], name=n + "_tailtip"),
         W.ball((0, 0.10, 0.89), 0.245, cl, scale=(1.04, 0.92, 1.06), name=n + "_blanket"),
         W.ball((0, 0.10, 1.13), 0.10, m[trim], scale=(1.0, 1.25, 0.42), name=n + "_saddle")]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.078, -0.69, 1.34), 0.030, D, scale=(0.6, 0.7, 1.4), rot=(0, sx * 0.4, 0), seg=16, name=n + "_ear"))
        o.append(W.ball((sx * 0.080, -0.80, 1.285), 0.022, m["pupil"], seg=16, name=n + "_eye"))
        o.append(W.ball((sx * 0.080 - 0.005, -0.818, 1.294), 0.005, m["spark"], seg=10, name=n + "_spk"))
        o.append(W.ball((sx * 0.026, -0.955, 1.215), 0.008, m["mane2"], seg=10, name=n + "_nostril"))
        for y in (-0.05, 0.10, 0.25):                              # tassels along the edge of the cloth
            o.append(W.ball((sx * 0.232, y, 0.69), 0.024, m[trim], scale=(0.8, 0.8, 1.6), seg=12, name=n + "_tassel"))
        for y in (-0.27, 0.36):
            o.append(W.rod((sx * 0.125, y, 0.0), (sx * 0.125, y, 0.68), 0.046, D, name=n + "_leg"))
            o.append(W.ball((sx * 0.125, y, 0.36), 0.056, D, seg=16, name=n + "_knee"))
            o.append(W.ball((sx * 0.125, y - 0.015, 0.03), 0.060, L, scale=(1, 1.25, 0.55), seg=16, name=n + "_foot"))
    return o


def p_gift(m, rng, W, kit, n, what="gold"):
    """What the wise men carry: a little chest of gold, a lidded censer jar of frankincense, a tall stoppered flask of myrrh."""
    if what == "gold":
        o = [kit.box(n + "_box", (0, 0, 0.055), (0.20, 0.13, 0.11), m["chestwood"], 0.012), kit.box(n + "_band", (0, 0, 0.055), (0.03, 0.136, 0.116), m["gold"], 0.004),
             kit.box(n + "_lid", (0, 0.080, 0.150), (0.20, 0.022, 0.12), m["chestwood"], 0.008)]
        for i in range(16):
            o.append(W.ball((rng.uniform(-0.075, 0.075), rng.uniform(-0.040, 0.040), 0.112 + rng.uniform(0, 0.020)), 0.021, m["gold"], scale=(1, 1, 0.5), seg=14, name=n + "_coin"))
        return o
    if what == "frankincense":
        b = m["copper"]
        return [W.ball((0, 0, 0.085), 0.080, b, scale=(1, 1, 0.85), name=n + "_bowl"), W.cone((0, 0, 0.012), 0.062, 0.030, 0.030, b, name=n + "_foot", bevel=0.006),
                W.cone((0, 0, 0.165), 0.066, 0.020, 0.070, m["gold"], name=n + "_lid", bevel=0.008), W.ball((0, 0, 0.212), 0.018, m["gold"], seg=16, name=n + "_knob")]
    g = W.M("myrrhjar", (0.20, 0.42, 0.44), rough=0.4)
    return [W.ball((0, 0, 0.080), 0.068, g, scale=(1, 1, 1.12), name=n + "_flask"), W.cone((0, 0, 0.175), 0.030, 0.024, 0.075, g, name=n + "_neck", bevel=0.006),
            W.ball((0, 0, 0.222), 0.027, m["chestwood"], scale=(1, 1, 0.9), seg=16, name=n + "_stopper"), W.cone((0, 0, 0.145), 0.040, 0.040, 0.016, m["gold"], name=n + "_ring", bevel=0.004)]


def p_throne(m, rng, W, kit, n):
    """Herod's seat on two steps, with a red runner in front."""
    o = [kit.box(n + "_step", (0, 0, 0.05), (1.10, 0.90, 0.10), m["marble"], 0.02), kit.box(n + "_step2", (0, 0.10, 0.14), (0.84, 0.62, 0.08), m["marble"], 0.02),
         kit.box(n + "_seatback", (0, 0.36, 0.72), (0.66, 0.09, 1.10), m["chestwood"], 0.03), kit.box(n + "_cushion", (0, 0.305, 0.76), (0.48, 0.03, 0.86), m["red"], 0.02),
         kit.box(n + "_runner", (0, -1.05, 0.018), (0.62, 1.30, 0.022), m["red"], 0.006)]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.30, 0.36, 1.31), 0.055, m["gold"], name=n + "_knob"))
        o.append(kit.box(n + "_arm", (sx * 0.36, 0.17, 0.46), (0.08, 0.40, 0.07), m["chestwood"], 0.02))
        o.append(kit.box(n + "_armleg", (sx * 0.36, 0.02, 0.31), (0.07, 0.07, 0.28), m["chestwood"], 0.012))
    return o


def p_hall(m, rng, W, kit, n, w=3.4, d=2.7, h=2.35):
    """The end of a palace hall: polished floor, back wall with two hangings, four columns."""
    o = [kit.box(n + "_floor", (0, 0, 0.004), (w, d, 0.03), m["marble"], 0.01), kit.box(n + "_back", (0, d / 2, h / 2), (w, 0.12, h), m["wall2"], 0.03),
         kit.box(n + "_cornice", (0, d / 2 - 0.03, h + 0.04), (w + 0.14, 0.24, 0.10), m["marble"], 0.02)]
    for sx in (-1, 1):
        o.append(kit.box(n + "_hanging", (sx * 0.78, d / 2 - 0.085, 1.30), (0.46, 0.03, 1.50), m["red"], 0.012))
        o.append(kit.box(n + "_hem", (sx * 0.78, d / 2 - 0.088, 0.55), (0.47, 0.034, 0.07), m["gold"], 0.008))
        o.append(W.rod((sx * 0.78 - 0.28, d / 2 - 0.10, 2.06), (sx * 0.78 + 0.28, d / 2 - 0.10, 2.06), 0.022, m["gold"], name=n + "_rail"))
        for y in (d / 2 - 0.45, -d / 2 + 0.55):
            x = sx * (w / 2 - 0.28)
            o.append(W.cone((x, y, h / 2), 0.125, 0.105, h - 0.14, m["marble"], name=n + "_col", bevel=0.01))
            o.append(kit.box(n + "_foot", (x, y, 0.05), (0.34, 0.34, 0.10), m["marble"], 0.02))
            o.append(kit.box(n + "_cap", (x, y, h - 0.03), (0.34, 0.34, 0.10), m["marble"], 0.02))
    return o


def p_gate(m, rng, W, kit, n, w=5.0, h=1.75, op=1.04, spring=1.02, d=0.46):
    """The city wall of Jerusalem with an arched gate you can walk through, two towers, and roofs behind it."""
    o, r = [], op / 2
    for sx in (-1, 1):
        L = w / 2 - r
        o.append(kit.box(n + "_wall", (sx * (r + L / 2), 0, h / 2), (L, d, h), m["wall"], 0.03))
        x = sx * (r + 0.46)
        o.append(kit.box(n + "_tower", (x, -0.06, 1.12), (0.62, d + 0.26, 2.24), m["wall2"], 0.04))
        o.append(kit.box(n + "_towertop", (x, -0.06, 2.27), (0.74, d + 0.38, 0.10), m["wall"], 0.02))
        for i in range(3):
            o.append(kit.box(n + "_merlon", (x - 0.25 + 0.25 * i, -0.06 - (d + 0.30) / 2, 2.39), (0.15, 0.12, 0.16), m["wall"], 0.02))
        o.append(kit.box(n + "_slit", (x, -0.06 - (d + 0.26) / 2, 1.55), (0.09, 0.03, 0.30), m["door"], 0.01))
        q = r + 0.95
        while q < w / 2 - 0.05:
            o.append(kit.box(n + "_merlon", (sx * q, -d / 2 + 0.08, h + 0.08), (0.18, 0.14, 0.18), m["wall"], 0.02))
            q += 0.33
    o.append(kit.box(n + "_over", (0, 0, (spring + r + 2.02) / 2), (op + 0.04, d, 2.02 - spring - r), m["wall"], 0.0))
    k = 26
    for i in range(k):                                         # what the arch leaves standing in the corners
        x = -r + op * (i + 0.5) / k
        z = spring + math.sqrt(max(0.0, r * r - x * x))
        o.append(kit.box(n + "_spandrel", (x, 0, (z + spring + r + 0.02) / 2), (op / k + 0.002, d, spring + r + 0.02 - z), m["wall"], 0.0))
    for i in range(11):                                        # the stones of the arch
        a = math.pi * (i + 0.5) / 11
        b = kit.box(n + "_arch", (math.cos(a) * (r + 0.075), -d / 2 - 0.02, spring + math.sin(a) * (r + 0.075)), (0.15, 0.09, 0.155), m["marble"], 0.015)
        b.rotation_euler.y = -a
        o.append(b)
    for i in range(3):
        o.append(kit.box(n + "_merlon", (-0.30 + 0.30 * i, -d / 2 + 0.08, 2.10), (0.17, 0.14, 0.18), m["wall"], 0.02))
    for x, y, a, b, z, q in ((-1.85, 0.95, 0.9, 0.7, 2.25, "wall2"), (-0.85, 1.25, 0.8, 0.7, 2.75, "wall"), (1.15, 1.15, 0.9, 0.7, 2.60, "wall2"), (2.0, 0.90, 0.8, 0.6, 2.15, "wall")):
        o.append(kit.box(n + "_city", (x, y, z / 2), (a, b, z), m[q], 0.05))
        o.append(kit.box(n + "_cityroof", (x, y, z + 0.03), (a + 0.12, b + 0.12, 0.09), m["roof"], 0.03))
        o.append(kit.box(n + "_citywin", (x + 0.12, y - b / 2 - 0.005, z - 0.30), (0.16, 0.03, 0.18), m["door"], 0.015))
    return o


def p_court(m, rng, W, kit, n, w=5.0, d=3.4):
    """The temple court: pale paving, the steps and the columns of the temple behind it. Its front edge is at y = -d/2."""
    o = [kit.box(n + "_floor", (0, 0, 0.0), (w, d, 0.030), m["marble"], 0.01)]
    k = 6
    for i in range(1, k):
        o.append(kit.box(n + "_joint", (-w / 2 + w * i / k, 0, 0.0150), (0.012, d - 0.02, 0.002), m["wall2"], 0.0))
    for j in range(1, 5):
        o.append(kit.box(n + "_joint", (0, -d / 2 + d * j / 5, 0.0154), (w - 0.02, 0.012, 0.002), m["wall2"], 0.0))
    for q in p_temple(m, rng, W, kit, n + "_t", cols=5, span=4.3, depth=1.0, h=2.15):
        q.location.y += d / 2 + 0.72
        o.append(q)
    for sx in (-1, 1):                                         # a curtain between the outer columns
        o.append(kit.box(n + "_hanging", (sx * 1.08, d / 2 + 1.15, 1.35), (0.62, 0.03, 1.85), m["red"], 0.012))
        o.append(kit.box(n + "_hem", (sx * 1.08, d / 2 + 1.146, 0.46), (0.63, 0.036, 0.07), m["gold"], 0.008))
    return o


def p_scroll(m, rng, W, kit, n):
    """An open scroll held in front of the body, its text turned to the reader (+Y)."""
    o = [kit.box(n + "_sheet", (0, 0, 0), (0.30, 0.010, 0.23), m["swaddle"], 0.004)]
    for sx in (-1, 1):
        o.append(W.rod((sx * 0.16, 0, -0.17), (sx * 0.16, 0, 0.17), 0.016, m["chestwood"], name=n + "_rod"))
        o.append(W.rod((sx * 0.16, 0, -0.112), (sx * 0.16, 0, 0.112), 0.030, m["swaddle"], name=n + "_roll"))
        for z in (-0.175, 0.175):
            o.append(W.ball((sx * 0.16, 0, z), 0.023, m["gold"], name=n + "_knob"))
    for i in range(5):
        o.append(kit.box(n + "_line", (0.0, 0.0065, 0.078 - 0.039 * i), (0.21 - 0.05 * (i == 4), 0.003, 0.008), m["tabline"], 0.0))
    return o

def _mesh(W, name, vs, fs, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    W.smooth_obj(o)
    return o


def _tubes(W, name, segs, mat, n=10):
    """Many thin rods [(p0, p1, radius), ...] as one mesh: far quicker to build than one object each."""
    vs, fs = [], []
    for p0, p1, r in segs:
        a, b = Vector(p0), Vector(p1)
        q = (b - a).to_track_quat("Z", "Y")
        k = len(vs)
        for c, e in ((a, 1.0), (b, 1.0)):
            vs += [tuple(c + q @ Vector((r * e * math.cos(2 * math.pi * i / n), r * e * math.sin(2 * math.pi * i / n), 0))) for i in range(n)]
        fs += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
        fs += [tuple(k + i for i in reversed(range(n))), tuple(k + n + i for i in range(n))]
    return _mesh(W, name, vs, fs, mat)


def _balls(W, name, items, mat, n=12, m=8):
    """Many small ellipsoids [(centre, radii, euler), ...] as one mesh."""
    unit = [(0.0, 0.0, 1.0)] + [(math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), math.cos(math.pi * j / m)) for j in range(1, m) for i in range(n)] + [(0.0, 0.0, -1.0)]
    face = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    face += [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, m - 1) for i in range(n)]
    last = len(unit) - 1
    face += [(last, 1 + (m - 2) * n + (i + 1) % n, 1 + (m - 2) * n + i) for i in range(n)]
    vs, fs = [], []
    for c, r, e in items:
        R, k = Euler(e or (0, 0, 0)).to_matrix(), len(vs)
        vs += [tuple(Vector(c) + R @ Vector((x * r[0], y * r[1], z * r[2]))) for x, y, z in unit]
        fs += [tuple(k + i for i in f) for f in face]
    return _mesh(W, name, vs, fs, mat)


def _lathe(W, name, pts, mat, n=40, thick=0.0):
    """A turned pot: pts = [(radius, z), ...] from the foot, up the outside, over the lip and down the inside."""
    vs = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pts for i in range(n)]
    fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(pts) - 1) for i in range(n)]
    fs += [tuple(reversed(range(n))), tuple(range((len(pts) - 1) * n, len(pts) * n))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    W.smooth_obj(o)
    return o


def p_jar(m, rng, W, kit, n):
    """A big stone water jar, open at the top."""
    prof = [(0.115, 0.0), (0.125, 0.02), (0.165, 0.12), (0.192, 0.26), (0.185, 0.38), (0.155, 0.47), (0.142, 0.51), (0.158, 0.545), (0.168, 0.565), (0.158, 0.582),
            (0.138, 0.575), (0.124, 0.53), (0.132, 0.47), (0.162, 0.38), (0.168, 0.26), (0.14, 0.12), (0.10, 0.05)]
    return [_lathe(W, n + "_pot", prof, m["stonejar"], 48)] + [W.cone((0, 0, z), 0.196, 0.196, 0.014, m["wall2"], name=n + "_ring", bevel=0.004) for z in (0.30,)]


def p_fill(m, rng, W, kit, n, r=0.128, mat="water"):
    """The surface of whatever is in a jar or a cup."""
    return [W.cone((0, 0, 0), r, r, 0.012, m[mat], name=n + "_top", bevel=0.003)]


def p_jug(m, rng, W, kit, n):
    """A pouring jug; the origin is where the hand holds it, on the side of the neck."""
    prof = [(0.05, -0.20), (0.075, -0.18), (0.098, -0.10), (0.09, -0.02), (0.056, 0.05), (0.046, 0.085), (0.060, 0.115), (0.050, 0.115), (0.036, 0.085), (0.045, 0.04), (0.075, -0.03), (0.07, -0.14)]
    b = _lathe(W, n + "_pot", prof, m["clayjar"], 36)
    o = [b, W.ball((0, -0.062, 0.112), 0.026, m["clayjar"], scale=(0.9, 1.3, 0.55), seg=16, name=n + "_lip")]
    pts = [(0, 0.05, 0.085), (0, 0.115, 0.075), (0, 0.135, 0.02), (0, 0.092, -0.045)]
    for p0, p1 in zip(pts, pts[1:]):
        o.append(W.rod(p0, p1, 0.014, m["clayjar"], name=n + "_handle"))
    for q in o:
        q.location.y -= 0.075
    return o


def p_goblet(m, rng, W, kit, n):
    """A wedding cup, held round the stem (origin at the stem)."""
    prof = [(0.045, -0.075), (0.046, -0.066), (0.014, -0.052), (0.013, 0.0), (0.024, 0.014), (0.052, 0.045), (0.060, 0.09), (0.0625, 0.115), (0.056, 0.115), (0.052, 0.085), (0.042, 0.045), (0.01, 0.03)]
    return [_lathe(W, n + "_cup", prof, m["gold"], 36)]


def p_pour(m, rng, W, kit, n, mat="water"):
    """A thread of water falling from z=0 down to -1 (scale it with sz)."""
    return [W.rod((0, 0, -1.0), (0, 0, 0), 0.014, m[mat], name=n + "_thread")]


def p_feast(m, rng, W, kit, n, L=2.3, w=0.46, h=0.34):
    """A low table under a linen cloth, set for a feast."""
    o = [kit.box(n + "_top", (0, 0, h - 0.02), (L, w, 0.04), m["linen"], 0.012), kit.box(n + "_cloth", (0, -w / 2 - 0.004, h - 0.12), (L + 0.01, 0.012, 0.20), m["linen"], 0.004),
         kit.box(n + "_hem", (0, -w / 2 - 0.012, h - 0.205), (L + 0.012, 0.012, 0.022), m["red"], 0.003)]
    for sx in (-1, 1):
        o.append(kit.box(n + "_side", (sx * (L / 2), 0, h - 0.12), (0.012, w, 0.20), m["linen"], 0.004))
        o.append(kit.box(n + "_leg", (sx * (L / 2 - 0.10), 0, (h - 0.04) / 2), (0.06, w - 0.10, h - 0.04), m["plank"], 0.01))
    for i, x in enumerate((-0.92, -0.46, 0.0, 0.46, 0.92)):
        x *= L / 2.3
        if i % 2:
            o.append(_lathe(W, n + "_dish", [(0.05, h), (0.10, h + 0.035), (0.115, h + 0.05), (0.10, h + 0.05), (0.05, h + 0.02)], m["clayjar"], 28))
            o[-1].location = (x, 0.02, 0)
            q = [(rng.uniform(0, 6.28), rng.uniform(0, 0.06)) for k in range(11)]
            o.append(_balls(W, n + "_grape", [((x + r * math.cos(a), 0.02 + r * math.sin(a), h + 0.055 + 0.035 * (1 - r / 0.06)), (0.024,) * 3, None) for a, r in q], m["grape"]))
        else:
            for k in range(3):
                o.append(W.ball((x + 0.075 * (k - 1), 0.03 - 0.035 * (k % 2), h + 0.035 + 0.028 * (k == 1)), 0.055, m["bread"], scale=(1.25, 0.9, 0.7), name=n + "_loaf"))
    return o


def p_canopy(m, rng, W, kit, n, w=1.9, d=1.0, h=1.72):
    """The couple's wedding canopy: four posts, a linen top and a garland of flowers along the front."""
    o = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(W.rod((sx * w / 2, sy * d / 2, 0), (sx * w / 2, sy * d / 2, h), 0.032, m["plank"], name=n + "_post"))
            o.append(W.ball((sx * w / 2, sy * d / 2, h + 0.03), 0.055, m["gold"], seg=20, name=n + "_knob"))
    k = 10
    for i in range(k):                                          # the cloth sags a little between the posts
        x0, x1 = -w / 2 + w * i / k, -w / 2 + w * (i + 1) / k
        z = lambda x: h - 0.11 * (1 - (2 * x / w) ** 2)  # noqa: E731
        b = kit.box(n + "_cloth", ((x0 + x1) / 2, 0, (z(x0) + z(x1)) / 2), (math.hypot(x1 - x0, z(x1) - z(x0)) + 0.012, d + 0.06, 0.022), m["linen"], 0.004)
        b.rotation_euler.y = -math.atan2(z(x1) - z(x0), x1 - x0)
        o.append(b)
    leaf, fl = [], {"petal": [], "petal2": [], "red": []}
    for i in range(23):
        u = i / 22 * 2 - 1
        x, z0 = u * w / 2, h - 0.05 - 0.10 * abs(math.sin(u * math.pi * 1.5)) - 0.09 * (1 - u * u)
        leaf.append(((x, -d / 2 - 0.045 + rng.uniform(-0.01, 0.01), z0), (0.054, 0.028, 0.032), None))
        if i % 2 == 0:
            fl[("petal", "petal2", "red")[i // 2 % 3]].append(((x, -d / 2 - 0.082, z0 + rng.uniform(-0.012, 0.012)), (0.032, 0.022, 0.032), None))
    o += [_balls(W, n + "_leaf", leaf, m["leaf"], 14, 9)] + [_balls(W, n + "_flower", q, m[k], 14, 9) for k, q in fl.items()]
    return o


def p_wreath(m, rng, W, kit, n, r=0.178):
    """A ring of leaves and flowers, worn on the head."""
    c = 4 * math.ceil(4 * r / 0.178 - 1e-6)                           # 16 on a head, more on the big ones
    at = lambda i: (r * math.cos(2 * math.pi * i / c), r * math.sin(2 * math.pi * i / c), 0)  # noqa: E731
    o = [_balls(W, n + "_" + k, [(at(i), (0.030, 0.030, 0.024), None) for i in q], m[k]) for k, q in (("leaf", range(1, c, 2)), ("petal2", range(0, c, 4)), ("petal", range(2, c, 4)))]
    return o


def p_river(m, rng, W, kit, n, L=9.4, w=1.95):
    """The Nile, lying along X between two sandy banks; origin in the middle of the water."""
    o = [kit.box(n + "_bank", (0, 0, 0.000), (L, w + 0.34, 0.030), m["road"], 0.012), kit.box(n + "_water", (0, 0, 0.006), (L, w, 0.030), m["lake"], 0.012)]
    t = []
    for i in range(16):
        x, y, l = rng.uniform(-L / 2 + 0.6, L / 2 - 0.6), rng.uniform(-w / 2 + 0.15, w / 2 - 0.15), rng.uniform(0.10, 0.24)
        t.append(((x - l, y, 0.020), (x + l, y, 0.020), 0.007))
    return o + [_tubes(W, n + "_ripple", t, m["foam"])]


def p_reeds(m, rng, W, kit, n, count=9, r=0.16, h=0.80):
    """A clump of river reeds with brown tops."""
    stems, tops, blades = [], [], []
    for i in range(count):
        a, q, hh = i * 2.4, r * math.sqrt((i + 0.5) / count), h * rng.uniform(0.72, 1.08)
        x, y = q * math.cos(a), q * math.sin(a) * 0.7
        dx, dy = x * 0.35 + rng.uniform(-0.05, 0.05), y * 0.3
        stems.append(((x, y, 0), (x + dx, y + dy, hh), 0.015))
        tops.append(((x + dx, y + dy, hh + 0.02), (0.026, 0.026, 0.069), None))
        if i % 2:
            blades.append(((x + dx * 0.4 + 0.045, y + dy * 0.4, hh * 0.42), (0.016, 0.010, 0.21), (0, 0.35 * (1 if x > 0 else -1), 0)))
    return [_tubes(W, n + "_stem", stems, m["reed"]), _balls(W, n + "_top", tops, m["reedtop"]), _balls(W, n + "_blade", blades, m["reed"])]


def p_palm(m, rng, W, kit, n, h=1.75):
    k, leaf = 9, []
    pts = [(0.16 * (i / k) ** 2, 0, h * i / k) for i in range(k + 1)]
    prof = []
    for i in range(k):
        prof += [(0.100 - 0.004 * i, h * i / k + 0.004), (0.085 - 0.004 * i, h * (i + 1) / k - 0.004)]
    trunk = _lathe(W, n + "_trunk", prof, m["trunk"] if "trunk" in m else m["plank"], 24)
    for v in trunk.data.vertices:
        v.co.x += 0.16 * (v.co.z / h) ** 2
    tx, tz = pts[-1][0], pts[-1][2]
    for i in range(9):
        a, q = i * 2 * math.pi / 9 + 0.2, [(0.0, 0.03), (0.22, 0.13), (0.44, 0.10), (0.62, -0.05), (0.72, -0.24)]
        for (r0, z0), (r1, z1), wd in zip(q, q[1:], (0.075, 0.105, 0.09, 0.06)):
            mx, mz, l = (r0 + r1) / 2, (z0 + z1) / 2, math.hypot(r1 - r0, z1 - z0)
            leaf.append(((tx + mx * math.cos(a), mx * math.sin(a), tz + mz), (l * 0.62, wd, 0.022), (0, -math.atan2(z1 - z0, r1 - r0), a)))
    return [trunk, _balls(W, n + "_leaves", leaf, m["palmleaf"], 16, 8),
            _balls(W, n + "_date", [((tx + 0.075 * math.cos(i * 1.256), 0.075 * math.sin(i * 1.256), tz - 0.05), (0.042,) * 3, None) for i in range(5)], m["reedtop"], 16, 10)]


def p_pyramid(m, rng, W, kit, n, w=1.9, h=1.25, steps=9):
    o = []
    for i in range(steps):
        q = w * (1 - i / steps)
        o.append(kit.box(n + "_step", (0, 0, h * (i + 0.5) / steps), (q, q, h / steps + 0.004), m["sandstone"], 0.02))
    return o


def p_cradle(m, rng, W, kit, n):
    """The little papyrus basket; the origin is its floating line, open side up."""
    o = [_bowl(W, n + "_hull", 0.27, 0.185, 0.17, 0.115, m["basketm"], thick=0.024, n=48, rows=10)]
    for z, k in ((0.115, 1.03), (0.06, 1.045), (0.005, 1.0)):
        q = [(0.27 * k * math.cos(2 * math.pi * i / 30), 0.185 * k * math.sin(2 * math.pi * i / 30), z) for i in range(31)]
        o.append(_tubes(W, n + "_weave", [(a, b, 0.016 if z > 0.1 else 0.010) for a, b in zip(q, q[1:])], m["straw"] if z > 0.1 else m["basketm"]))
    o.append(W.ball((0, 0, 0.0), 0.15, m["swaddle"], scale=(1.35, 0.9, 0.40), name=n + "_pad"))
    return o


def p_coat(m, rng, W, kit, n):
    """The dark pitch that seals the basket (grow it with sz)."""
    return [_bowl(W, n + "_pitch", 0.296, 0.210, 0.19, 0.06, m["pitch"], thick=0.016, n=48, rows=10)]


def p_cradlelid(m, rng, W, kit, n):
    o = [W.ball((0, 0, 0.0), 1.0, m["basketm"], scale=(0.285, 0.20, 0.085), name=n + "_dome")]
    for k in (0.98, 0.66, 0.34):
        z = 0.085 * math.sqrt(max(0.0, 1 - k * k))
        q = [(0.285 * k * math.cos(2 * math.pi * i / 26), 0.20 * k * math.sin(2 * math.pi * i / 26), z + 0.004) for i in range(27)]
        o.append(_tubes(W, n + "_weave", [(a, b, 0.010) for a, b in zip(q, q[1:])], m["straw"]))
    return o


def p_pitchpot(m, rng, W, kit, n):
    o = [_lathe(W, n + "_pot", [(0.07, 0.0), (0.105, 0.04), (0.11, 0.11), (0.092, 0.15), (0.080, 0.15), (0.095, 0.10), (0.06, 0.03)], m["clayjar"], 30), W.cone((0, 0, 0.128), 0.086, 0.086, 0.012, m["pitch"], name=n + "_tar", bevel=0.003)]
    o.append(W.rod((0.02, 0, 0.12), (0.10, -0.02, 0.33), 0.012, m["plank"], name=n + "_stick"))
    return o


def p_circlet(m, rng, W, kit, n, r=0.183):
    """A thin gold crown with one stone in front (-Y)."""
    q = [(r * math.cos(2 * math.pi * i / 28), r * math.sin(2 * math.pi * i / 28), 0) for i in range(29)]
    return [_tubes(W, n + "_band", [(a, b, 0.013) for a, b in zip(q, q[1:])], m["gold"])] + [W.ball((0, -r - 0.006, 0.026), 0.026, m["lake"], scale=(1, 0.6, 1.3), seg=16, name=n + "_gem")]


def p_crag(m, rng, W, kit, n, w=1.62, d=1.30, h=0.30):
    """A mass of rock with a flat top at z = h, big enough to build a house on."""
    o = [kit.box(n + "_rock", (0, 0, h / 2 - 0.10), (w, d, h + 0.20), m["rock"], 0.09)]
    lumps = {"rock": [], "rock2": []}
    for i in range(20):
        a = 2 * math.pi * i / 20 + rng.uniform(-0.1, 0.1)
        x, y = max(-1, min(1, 1.25 * math.cos(a))) * w / 2, max(-1, min(1, 1.25 * math.sin(a))) * d / 2
        r = rng.uniform(0.13, 0.21)
        lumps["rock" if i % 3 else "rock2"].append(((x, y, rng.uniform(0.00, 0.09)), (r * 1.15, r * 0.95, min(r, h - 0.10)), (0, 0, rng.uniform(0, 3))))
    return o + [_balls(W, n + "_lump", q, m[k], 18, 11) for k, q in lumps.items()]


def p_dune(m, rng, W, kit, n, w=1.30, d=0.98, h=0.15):
    o = [W.ball((0, 0, 0), 1.0, m["sand"], scale=(w, d, h), seg=48, name=n + "_dune")]
    o.append(W.ball((w * 0.72, -0.18, 0), 1.0, m["sand"], scale=(w * 0.46, d * 0.52, h * 0.75), seg=40, name=n + "_dune2"))
    return o


def p_pit(m, rng, W, kit, n, r=0.42, rock=False):
    """A round hole being dug: a ring of thrown-up earth around dark soil (or, at last, bare rock)."""
    o = [W.cone((0, 0, 0.010), r, r, 0.020, m["rock2" if rock else "soil"], name=n + "_floor", bevel=0.004)]
    ring = {"soil": [], "soil2": []}
    for i in range(26):
        a, q = 2 * math.pi * i / 26, r + rng.uniform(-0.01, 0.05)
        s = rng.uniform(0.07, 0.11)
        ring["soil2" if i % 3 else "soil"].append(((q * math.cos(a), q * math.sin(a), 0.01), (s * 1.2, s, s * 0.95), (0, 0, a)))
    o += [_balls(W, n + "_earth", q, m[k], 14, 9) for k, q in ring.items()]
    if rock:
        q = [((rng.uniform(-0.2, 0.2), rng.uniform(-0.16, 0.16), 0.01), (rng.uniform(0.10, 0.17), rng.uniform(0.09, 0.14), 0.045), (0, 0, rng.uniform(0, 3))) for _ in range(9)]
        o.append(_balls(W, n + "_bed", q, m["rock"], 18, 11))
    return o


def p_dirtpile(m, rng, W, kit, n, r=0.26, h=0.24):
    q = [((r * 0.8 * k * math.cos(a), r * 0.6 * k * math.sin(a), h * (1 - k) * 0.8), (0.10, 0.09, 0.08), (0, 0, a)) for k, a in ((math.sqrt((i + 0.5) / 26), i * 2.4) for i in range(26))]
    return [W.ball((0, 0, 0), 1.0, m["soil2"], scale=(r, r * 0.8, h * 0.9), name=n + "_heap"), _balls(W, n + "_clod", q[::2], m["soil2"], 14, 9), _balls(W, n + "_clod2", q[1::2], m["soil"], 14, 9)]


def p_clods(m, rng, W, kit, n):
    """A little burst of earth in the air."""
    return [_balls(W, n + "_clods", [((rng.uniform(-0.10, 0.10), rng.uniform(-0.05, 0.05), rng.uniform(-0.09, 0.09)), (rng.uniform(0.018, 0.036),) * 3, None) for _ in range(9)], m["soil2"], 12, 8)]


def p_spade(m, rng, W, kit, n):
    """The origin is where the upper hand holds it; the blade points down."""
    return [W.rod((0, 0, 0.13), (0, 0, -0.34), 0.017, m["plank"], name=n + "_shaft"), W.rod((-0.055, 0, 0.13), (0.055, 0, 0.13), 0.015, m["plank"], name=n + "_grip"),
            W.ball((0, 0, -0.42), 1.0, m["iron"], scale=(0.075, 0.016, 0.115), seg=24, name=n + "_blade")]


def p_footing(m, rng, W, kit, n, w=1.20, d=0.92, rows=2):
    """The first rows of a wall: clay blocks around an empty floor."""
    o = []
    for z in range(rows):
        k = 6
        for i in range(k):
            x = -w / 2 + (i + 0.5) * w / k
            for y in (-d / 2, d / 2):
                if y < 0 and i == 4:
                    continue                      # the doorway
                o.append(kit.box(n + "_block", (x, y, 0.055 + 0.105 * z), (w / k - 0.012, 0.13, 0.098), m["wall"], 0.02))
        for i in range(4):
            for x in (-w / 2, w / 2):
                o.append(kit.box(n + "_block", (x, -d / 2 + (i + 0.5) * d / 4, 0.055 + 0.105 * z), (0.13, d / 4 - 0.012, 0.098), m["wall"], 0.02))
    return o


def p_block(m, rng, W, kit, n, mat="wall"):
    return [kit.box(n + "_block", (0, 0, 0), (0.19, 0.13, 0.098), m[mat], 0.02)]


RAIN = (0.22, 1.0)       # slant per metre, pattern height


def p_rain(m, rng, W, kit, n, w=5.4, d=2.6, h=4, count=95):
    """Slanting rain, the same pattern every metre so that it can fall for ever: use loop=(-0.22, -1.0, 0.25)."""
    k, P = RAIN
    q = []
    for _ in range(count):
        x, y, z = rng.uniform(-w / 2, w / 2), rng.uniform(-d / 2, d / 2), rng.uniform(0, P)
        l = rng.uniform(0.09, 0.17)
        for i in range(-1, h):
            zz = z + i * P
            q.append(((x + k * zz, y, zz), (x + k * (zz + l), y, zz + l), 0.0055))
    return [_tubes(W, n + "_rain", q, m["rainm"], 5)]


def p_splash(m, rng, W, kit, n):
    """A crown of clay water where something fell in."""
    a = lambda i, k: 2 * math.pi * i / k  # noqa: E731
    return [_balls(W, n + "_crown", [((0.42 * math.cos(a(i, 11)), 0.26 * math.sin(a(i, 11)), 0.10), (0.10, 0.08, 0.22), (0.5 * math.sin(a(i, 11)) * -1, 0.5 * math.cos(a(i, 11)), 0)) for i in range(11)], m["lake"], 16, 10),
            _balls(W, n + "_foam", [((0.52 * math.cos(a(i, 16) + 0.2), 0.32 * math.sin(a(i, 16) + 0.2), 0.02), (0.13, 0.10, 0.07), None) for i in range(16)], m["foam"], 16, 10),
            _balls(W, n + "_drops", [((0.62 * math.cos(a(i, 13)), 0.38 * math.sin(a(i, 13)), rng.uniform(0.30, 0.55)), (0.032, 0.032, 0.042), None) for i in range(13)], m["lake"], 12, 8)]


def p_oillamp(m, rng, W, kit, n):
    """A little clay oil lamp that sits in the palm; the spout points to -Y and the flame stands on it."""
    return [_bowl(W, n + "_bowl", 0.078, 0.078, 0.060, 0.030, m["clayjar"], thick=0.012, n=30, rows=8), W.ball((0, -0.085, 0.008), 1.0, m["clayjar"], scale=(0.026, 0.045, 0.018), seg=18, name=n + "_spout"),
            W.ball((0, 0.0, 0.004), 1.0, m["sandstone"], scale=(0.062, 0.062, 0.010), seg=20, name=n + "_oil")]


def p_flame(m, rng, W, kit, n, power=2.6):
    """The flame of an oil lamp with its own light; s shrinks it, lit=0 puts the light out."""
    import bpy as _b
    ld = _b.data.lights.new(n + "_light", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = power, (1.0, 0.60, 0.26), 0.05
    lo = _b.data.objects.new(n + "_light", ld)
    _b.context.collection.objects.link(lo)
    lo.location = (0, -0.03, 0.12)
    return [_lathe(W, n + "_outer", [(0.004, 0.0), (0.020, 0.012), (0.027, 0.036), (0.021, 0.066), (0.010, 0.100), (0.001, 0.128)], m["flame"], 20), _lathe(W, n + "_core", [(0.004, -0.004), (0.018, 0.006), (0.0285, 0.026), (0.020, 0.044), (0.002, 0.062)], m["flame2"], 18), lo]


def p_flask(m, rng, W, kit, n):
    """A small jug of spare oil, held by its neck (the origin)."""
    return [_lathe(W, n + "_body", [(0.028, -0.205), (0.062, -0.185), (0.075, -0.135), (0.058, -0.070), (0.026, -0.030), (0.024, 0.015), (0.034, 0.030), (0.020, 0.030), (0.014, 0.0)], m["jar" if "jar" in m else "clayjar"], 28)]


def p_torch(m, rng, W, kit, n, power=5.0, pole=0.22):
    """A torch (origin where a hand holds it). pole=0.9: a long stick that stands in the ground."""
    import bpy as _b
    ld = _b.data.lights.new(n + "_light", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = power, (1.0, 0.58, 0.24), 0.07
    lo = _b.data.objects.new(n + "_light", ld)
    _b.context.collection.objects.link(lo)
    lo.location = (0, -0.06, 0.52)
    return [W.rod((0, 0, -pole), (0, 0, 0.30), 0.020, m["plank"], name=n + "_stick"), W.cone((0, 0, 0.32), 0.030, 0.050, 0.08, m["iron"], name=n + "_cup", bevel=0.008),
            _lathe(W, n + "_outer", [(0.010, 0.345), (0.042, 0.365), (0.056, 0.410), (0.044, 0.470), (0.022, 0.535), (0.002, 0.600)], m["flame"], 22), _lathe(W, n + "_core", [(0.008, 0.340), (0.036, 0.352), (0.0575, 0.390), (0.040, 0.425), (0.003, 0.462)], m["flame2"], 20), lo]


def p_wedhouse(m, rng, W, kit, n, w=2.7, d=2.0, h=1.76, dw=0.68, dh=1.28, garland=True):
    """The wedding house: you can see the warm room through its doorway (people can walk in). The origin is the threshold."""
    import bpy as _b
    side = (w - dw) / 2
    o = [kit.box(n + "_wallsL", (-(dw + side) / 2, 0.07, h / 2), (side, 0.14, h), m["wall"], 0.03), kit.box(n + "_wallsR", ((dw + side) / 2, 0.07, h / 2), (side, 0.14, h), m["wall"], 0.03),
         kit.box(n + "_over", (0, 0.07, (h + dh) / 2), (dw + 0.06, 0.14, h - dh), m["wall"], 0.0), kit.box(n + "_roof", (0, d / 2, h + 0.05), (w + 0.16, d + 0.16, 0.12), m["roof"], 0.04),
         kit.box(n + "_back", (0, d, h / 2), (w, 0.10, h), m["warmroom"], 0.0), kit.box(n + "_sideL", (-w / 2 + 0.06, d / 2 + 0.06, h / 2), (0.10, d - 0.14, h - 0.02), m["wall"], 0.0), kit.box(n + "_sideR", (w / 2 - 0.06, d / 2 + 0.06, h / 2), (0.10, d - 0.14, h - 0.02), m["wall"], 0.0),
         kit.box(n + "_floor", (0, d / 2 - 0.02, 0.006), (w - 0.1, d, 0.020), m["road"], 0.0), kit.box(n + "_step", (0, -0.10, 0.012), (dw + 0.28, 0.24, 0.030), m["marble"], 0.01)]
    for x in (-dw / 2 - 0.035, dw / 2 + 0.035):
        o.append(kit.box(n + "_jamb", (x, -0.012, dh / 2), (0.07, 0.05, dh), m["door"], 0.012))
    o.append(kit.box(n + "_lintel", (0, -0.012, dh + 0.04), (dw + 0.22, 0.06, 0.08), m["door"], 0.012))
    for x in (-w * 0.33, w * 0.33):
        o.append(kit.box(n + "_win", (x, -0.004, 1.02), (0.27, 0.03, 0.30), m["warmroom"], 0.01))
        o.append(kit.box(n + "_bar", (x, -0.022, 1.02), (0.030, 0.03, 0.30), m["door"], 0.004))
    o.append(_balls(W, n + "_bump", [((-w / 2 + 0.12 + i * (w - 0.24) / 8, -0.05, h + 0.12), (0.055,) * 3, None) for i in range(9)], m["roof"], 16, 10))
    leaf, fl = [], {"petal": [], "petal2": [], "red": []}
    for i in range(33 if garland else 0):
        u = i / 32 * 2 - 1
        x, z0 = u * (w / 2 - 0.12), h - 0.10 - 0.13 * abs(math.sin(u * math.pi * 1.5))
        leaf.append(((x, -0.035 + rng.uniform(-0.01, 0.01), z0), (0.056, 0.030, 0.034), None))
        if i % 2 == 0:
            fl[("petal", "petal2", "red")[i // 2 % 3]].append(((x, -0.070, z0 + rng.uniform(-0.012, 0.012)), (0.034, 0.024, 0.034), None))
    if garland:
        o += [_balls(W, n + "_leaf", leaf, m["leaf"], 14, 9)] + [_balls(W, n + "_flower", q, m[k], 14, 9) for k, q in fl.items()]
    ld = _b.data.lights.new(n + "_light", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 26, (1.0, 0.62, 0.30), 0.16
    lo = _b.data.objects.new(n + "_light", ld)
    _b.context.collection.objects.link(lo)
    lo.location = (0, 0.55, 1.35)
    return o + [lo]


def p_doorleaf(m, rng, W, kit, n, w=0.68, h=1.28):
    """A door on its hinge (the origin, at the left jamb): rz=0 shut, rz=1.5 standing open into the room."""
    o = [kit.box(n + "_panel", (w / 2, 0.04, h / 2), (w - 0.012, 0.055, h - 0.012), m["plank"], 0.012)]
    o += [kit.box(n + "_brace", (w / 2, 0.006, z), (w - 0.08, 0.022, 0.075), m["door"], 0.008) for z in (0.24, 0.92)]
    return o + [W.ball((w - 0.10, -0.018, 0.60), 0.030, m["iron"], seg=16, name=n + "_knob")]


# ---------------------------------------------------------------- the first days: sea, land, lights, living things
def p_sea(m, rng, W, kit, n, r=5.2, lam=1.2, amp=0.030, cy=0.7, step=0.06):
    """Open water with low clay ripples. They repeat every `lam` along x, so loop=(lam, 0, period) keeps them rolling."""
    N = int(2 * r / step)
    vs, fs, idx = [], [], {}
    k = 2 * math.pi / lam
    for j in range(N + 1):
        for i in range(N + 1):
            x, y = -r + i * step, cy - r + j * step
            if x * x + (y - cy) ** 2 > r * r:
                continue
            p = 1.5 * math.sin(1.7 * y) + 0.9 * math.sin(3.9 * y + 1.0)
            z = 0.55 * (1 - abs(math.sin(k * x + p))) ** 1.4 + 0.30 * math.sin(k * x - 2.3 * y) + 0.25 * math.sin(2 * k * x + 5.1 * y + 0.7)
            idx[i, j] = len(vs)
            vs.append((x, y, amp * z * (0.75 + 0.25 * math.sin(2.6 * y + 0.5))))
    for (i, j), a in idx.items():
        q = (idx.get((i + 1, j)), idx.get((i + 1, j + 1)), idx.get((i, j + 1)))
        if None not in q:
            fs.append((a, *q))
    return [_mesh(W, n + "_sea", vs, fs, W.M("deepsea", (0.10, 0.40, 0.60), rough=0.42, clay=0.05))]


def _shore(t):
    """The outline of the island: how far it reaches in each direction (1 = the ellipse)."""
    return 1 + 0.055 * math.sin(2 * t + 0.6) + 0.045 * math.sin(3 * t + 1.9) + 0.025 * math.sin(5 * t + 0.4)


def _island(W, name, rx, ry, rings, mat, n=96):
    vs, fs = [(0.0, 0.0, rings[0][1])], []
    for q, z in rings[1:]:
        vs += [(rx * q * _shore(2 * math.pi * i / n) * math.cos(2 * math.pi * i / n), ry * q * _shore(2 * math.pi * i / n) * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    fs += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(rings) - 2):
        a = 1 + k * n
        fs += [(a + i, a + n + i, a + n + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    return _mesh(W, name, vs, fs, mat)


def p_land(m, rng, W, kit, n, rx=2.15, ry=1.75, h=0.16):
    """An island of wet sand: flat on top at z = h, a beach all the way round."""
    return [_island(W, n + "_land", rx, ry, [(0, h), (0.40, h), (0.84, h), (0.88, h * 0.93), (0.93, h * 0.62), (0.98, h * 0.28), (1.04, -0.03), (1.10, -0.22), (1.12, -0.6)], m["sand"])]


def p_green(m, rng, W, kit, n, rx=2.15, ry=1.75, t=0.03, q=0.87):
    """The grass on the island, with its middle at the origin so that it can spread outwards."""
    return [_island(W, n + "_green", rx * q, ry * q, [(0, t), (0.5, t), (0.93, t), (0.97, t * 0.6), (1.0, -t * 0.4), (0.99, -t * 1.5)], m["grass"])]


def p_mound(m, rng, W, kit, n, w=1.1, d=0.8, h=0.5, mat="grass2"):
    return [W.ball((0, 0, 0), 1.0, m[mat], scale=(w, d, h), seg=48, name=n + "_mound")]


def p_olive(m, rng, W, kit, n, s=1.0):
    return [W.tree(m, rng, (0, 0, 0), s)]


def p_sunball(m, rng, W, kit, n, r=0.46):
    return [W.ball((0, 0, 0), r, W.M("sunball", (1.0, 0.86, 0.5), emit=(1.0, 0.76, 0.40), strength=4.2, clay=0.2), scale=(1, 0.35, 1), name=n + "_disc")]


def p_moon(m, rng, W, kit, n, r=0.36):
    a, b = W.M("moonm", (0.93, 0.93, 0.88), emit=(0.86, 0.90, 1.0), strength=1.25, clay=0.3), W.M("moonm2", (0.74, 0.76, 0.80), emit=(0.70, 0.76, 0.92), strength=0.85, clay=0.3)
    o = [W.ball((0, 0, 0), r, a, scale=(1, 0.5, 1), name=n + "_disc")]
    for x, z, q in ((-0.10, 0.12, 0.085), (0.13, -0.02, 0.065), (-0.06, -0.15, 0.055), (0.05, 0.20, 0.035), (-0.20, -0.03, 0.035)):
        x, z = x * r / 0.36, z * r / 0.36
        y = -0.5 * r * math.sqrt(max(0.05, 1 - (x * x + z * z) / r ** 2))
        o.append(W.ball((x, y, z), q * r / 0.36, b, scale=(1, 0.12, 1), rot=(-0.9 * z / r * 0.5, 0, 0.9 * x / r * 0.5), seg=24, name=n + "_crater"))
    return o


def p_stars(m, rng, W, kit, n, count=26, x=2.3, z0=1.9, z1=5.0):
    """Part of the night sky: small round stars and a few with rays."""
    q = [((rng.uniform(-x, x), rng.uniform(-0.05, 0.05), z0 + (z1 - z0) * rng.random() ** 0.9), rng.uniform(0.016, 0.040)) for _ in range(count)]
    big = []                                                      # the ones with rays keep clear of each other ...
    for c, r in q:
        if len(big) < max(1, count // 6) and all(math.hypot(c[0] - d[0], c[2] - d[2]) > 0.42 for d, _ in big):
            big.append((c, r * 1.25))
    q = [(c, r) for c, r in q if all(c == d or math.hypot(c[0] - d[0], c[2] - d[2]) > 0.16 for d, _ in big)]      # ... and no small star sits in the rays
    o = [_balls(W, n + "_star", [(c, (r, r * 0.5, r), None) for c, r in q], m["starm"])]
    return o + [_balls(W, n + "_ray", [(c, (r * 3.2, r * 0.25, r * 0.30), None) for c, r in big] + [(c, (r * 0.30, r * 0.25, r * 3.2), None) for c, r in big], m["starm"])]


def p_glow(m, rng, W, kit, n, power=34.0, r=0.30, count=26, size=0.35):
    """A warm light with golden motes round it: God at work. Never a figure."""
    items = []
    for _ in range(count):
        a, b, q = rng.uniform(0, 2 * math.pi), rng.uniform(-1, 1), r * (0.35 + 0.9 * rng.random())
        e = rng.uniform(0.0028, 0.0085)
        items.append(((q * math.cos(a) * 1.5, q * math.sin(a) * 0.8, q * b), (e, e, e), None))
    d = bpy.data.lights.new(n + "_light", "POINT")
    d.energy, d.color, d.shadow_soft_size = power, (1.0, 0.72, 0.38), size
    L = bpy.data.objects.new(n + "_light", d)
    bpy.context.collection.objects.link(L)
    return [_balls(W, n + "_motes", items, W.M("mote", (1.0, 0.78, 0.40), emit=(1.0, 0.70, 0.28), strength=5.0, clay=0)), L]


def p_dustswirl(m, rng, W, kit, n, r=0.24, h=0.62, count=110):
    """Dust of the ground, rising in a loose turning swirl (turn it with rz)."""
    q = []
    for i in range(count):
        k = i / count
        a, d = 3.2 * math.pi * k + rng.uniform(-0.5, 0.5) + (math.pi if i % 2 else 0.0), r * (0.45 + 0.75 * k) * rng.uniform(0.75, 1.15)
        e = rng.uniform(0.007, 0.022) * (1.15 - 0.5 * k)
        q.append(((d * math.cos(a), d * math.sin(a), h * k + rng.uniform(-0.03, 0.03)), (e * 1.15, e, e * 0.9), (0, 0, a)))
    return [_balls(W, n + "_dust", q[::2], m["soil"], 9, 6), _balls(W, n + "_dust2", q[1::2], m["soil2"], 9, 6)]


def p_cloud(m, rng, W, kit, n, s=1.0):
    c = W.M("cloudm", (0.98, 0.93, 0.88), rough=0.9)
    return [_balls(W, n + "_puff", [((x * s, rng.uniform(-0.06, 0.06), z * s), (q * 1.2 * s, q * 0.5 * s, q * 0.85 * s), None) for x, z, q in
                                   ((-0.62, -0.05, 0.24), (-0.28, 0.08, 0.34), (0.12, 0.14, 0.40), (0.50, 0.02, 0.30), (0.80, -0.07, 0.20), (0.0, -0.08, 0.34))], c, 28, 18)]


def p_fishy(m, rng, W, kit, n, col=(0.95, 0.52, 0.22), belly=(0.98, 0.84, 0.58)):
    """A little clay fish, nose towards +X."""
    A, B = W.M(n + "_a", col, rough=0.45), W.M(n + "_b", belly, rough=0.45)
    o = [W.ball((0, 0, 0), 0.105, A, scale=(1.55, 0.72, 1.0), name=n + "_body"), W.ball((0.015, 0, -0.030), 0.09, B, scale=(1.45, 0.74, 0.85), name=n + "_belly"),
         W.ball((-0.215, 0, 0.050), 0.062, B, scale=(1.15, 0.28, 0.62), rot=(0, 0.75, 0), name=n + "_tail"), W.ball((-0.215, 0, -0.050), 0.062, B, scale=(1.15, 0.28, 0.62), rot=(0, -0.75, 0), name=n + "_tail"),
         W.ball((-0.02, 0, 0.105), 0.055, B, scale=(1.3, 0.25, 0.75), rot=(0, -0.35, 0), name=n + "_fin")]
    for sy in (-1, 1):
        o += [W.ball((0.095, sy * 0.056, 0.026), 0.024, m["eyewhite"], seg=18, name=n + "_eyew"), W.ball((0.104, sy * 0.071, 0.028), 0.014, m["pupil"], seg=14, name=n + "_eye"),
              W.ball((0.0, sy * 0.082, -0.03), 0.040, B, scale=(1.1, 0.35, 0.6), rot=(0, 0.5, 0), name=n + "_flip")]
    return o


def p_whale(m, rng, W, kit, n):
    """A round friendly whale, nose towards +X, about 1.5 long."""
    A, B = W.M("whale1", (0.30, 0.46, 0.60), rough=0.45), W.M("whale2", (0.84, 0.88, 0.88), rough=0.5)
    o = [W.ball((0.10, 0, 0), 0.36, A, scale=(1.55, 0.95, 0.88), name=n + "_body"), W.ball((0.16, 0, -0.095), 0.325, B, scale=(1.56, 0.93, 0.76), name=n + "_belly"),
         _balls(W, n + "_stem", [((-0.12 - 0.74 * k, 0, 0.40 * k ** 1.9), (0.10, 0.296 - 0.241 * k ** 0.95, 0.270 - 0.215 * k ** 0.95), (0, 0.9 * k, 0)) for k in [i / 70 for i in range(71)]], A, 36, 20)]
    for sy in (-1, 1):
        o += [W.ball((-0.88, sy * 0.15, 0.43), 0.15, A, scale=(0.62, 1.15, 0.28), rot=(0, 0.35, sy * -0.45), name=n + "_fluke"),
              W.ball((0.44, sy * 0.262, 0.045), 0.040, m["eyewhite"], seg=20, name=n + "_eyew"), W.ball((0.455, sy * 0.292, 0.050), 0.024, m["pupil"], seg=16, name=n + "_eye"),
              W.ball((0.467, sy * 0.312, 0.060), 0.006, m["spark"], seg=10, name=n + "_spk"), W.ball((0.12, sy * 0.36, -0.12), 0.13, A, scale=(0.8, 1.0, 0.25), rot=(sy * 0.6, 0, 0), name=n + "_flip")]
    return o


def p_spout(m, rng, W, kit, n):
    """The whale's fountain: drops that rise and fall over to both sides."""
    items = [((0, 0, 0.05 * i), (0.030 - 0.0012 * i, 0.030 - 0.0012 * i, 0.034), None) for i in range(10)]
    for sx in (-1, 1):
        for i in range(8):
            a = i / 7
            items.append(((sx * (0.03 + 0.24 * a), rng.uniform(-0.03, 0.03), 0.48 + 0.13 * math.sin(math.pi * (0.15 + 0.85 * a)) - 0.10 * a), (0.030 - 0.010 * a,) * 3, None))
    return [_balls(W, n + "_drops", items, m["foam"], 14, 9)]


def p_ripple(m, rng, W, kit, n, r=0.26):
    """Two rings of foam where something breaks the water."""
    o = []
    for q, t in ((r, 0.030), (r * 0.52, 0.022)):
        bpy.ops.mesh.primitive_torus_add(major_radius=q, minor_radius=t, major_segments=64, minor_segments=14)
        x = bpy.context.object
        x.name, x.scale = n + "_foam", (1.0, 0.8, 0.42)
        W.smooth_obj(x)
        x.data.materials.append(m["foam"])
        o.append(x)
    return o


def p_bird(m, rng, W, kit, n, col=(0.56, 0.40, 0.28), breast=(0.94, 0.86, 0.72), cap=None):
    """A small round songbird facing -Y, feet at z = 0. Its wings move on their own (see `flap` in stage.py)."""
    A, B, C = W.M(n + "_a", col), W.M(n + "_b", breast), W.M(n + "_c", cap or tuple(0.62 * c for c in col))
    o = [W.ball((0, 0.01, 0.105), 0.078, A, scale=(0.95, 1.25, 0.95), rot=(-0.25, 0, 0), name=n + "_body"), W.ball((0, -0.030, 0.092), 0.066, B, scale=(0.92, 0.95, 0.95), name=n + "_breast"),
         W.ball((0, -0.066, 0.188), 0.056, A, name=n + "_head"), W.ball((0, -0.052, 0.206), 0.050, C, scale=(0.98, 1.0, 0.80), name=n + "_cap"),
         W.cone((0, -0.133, 0.180), 0.016, 0.001, 0.036, m["gold"], rot=(math.pi / 2, 0, 0), name=n + "_beak", bevel=0.0),
         W.ball((0, 0.125, 0.120), 0.058, C, scale=(0.55, 1.25, 0.22), rot=(0.25, 0, 0), name=n + "_tail")]
    for sx, k in ((-1, "L"), (1, "R")):
        o += [W.ball((sx * 0.034, -0.105, 0.198), 0.0115, m["pupil"], seg=14, name=n + "_eye"), W.ball((sx * 0.034 - 0.003, -0.115, 0.203), 0.0032, m["spark"], seg=8, name=n + "_spk"),
              W.rod((sx * 0.026, 0.0, 0.0), (sx * 0.026, 0.0, 0.05), 0.007, m["iron"], name=n + "_leg"), W.ball((sx * 0.026, -0.010, 0.005), 0.014, m["iron"], scale=(0.9, 1.6, 0.4), seg=12, name=n + "_foot"),
              _grp(n + "_wing" + k, [W.ball((sx * 0.075, 0.020, 0.0), 0.075, C, scale=(1.15, 0.78, 0.16), rot=(0, 0, sx * -0.25), name=n + "_feather"),
                                     W.ball((sx * 0.125, 0.045, -0.004), 0.050, A, scale=(1.25, 0.62, 0.16), rot=(0, 0, sx * -0.55), name=n + "_feather")], (sx * 0.060, 0.010, 0.140))]
    return o


def p_elephant(m, rng, W, kit, n):
    """A small clay elephant looking out along -Y, about 1 tall; the trunk curls up at the end."""
    A, B, P = W.M("ele1", (0.52, 0.53, 0.58)), W.M("ele2", (0.80, 0.62, 0.60)), W.M("ivory", (0.95, 0.91, 0.82))
    o = [W.ball((0, 0.12, 0.60), 0.34, A, scale=(0.98, 1.30, 0.92), name=n + "_body"), W.ball((0, -0.38, 0.80), 0.235, A, scale=(1.0, 0.95, 1.02), name=n + "_head"),
         W.rod((0, 0.54, 0.66), (0, 0.63, 0.40), 0.020, A, name=n + "_tail"), W.ball((0, 0.635, 0.37), 0.036, m["mane2"], scale=(0.8, 0.8, 1.5), seg=16, name=n + "_tuft")]
    pts = [(0, -0.56, 0.76), (0, -0.66, 0.62), (0, -0.69, 0.46), (0, -0.72, 0.32), (0, -0.80, 0.25), (0, -0.88, 0.30)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        r = 0.088 - 0.010 * i
        o += [W.rod(a, b, r, A, name=n + "_trunk"), W.ball(b, r * 0.99, A, seg=20, name=n + "_joint")]
    for sx in (-1, 1):
        o += [W.ball((sx * 0.285, -0.31, 0.80), 0.205, A, scale=(0.95, 0.20, 1.12), rot=(0, sx * 0.12, sx * 0.40), name=n + "_ear"), W.ball((sx * 0.292, -0.335, 0.79), 0.155, B, scale=(0.92, 0.18, 1.10), rot=(0, sx * 0.12, sx * 0.40), name=n + "_ear2"),
              W.ball((sx * 0.108, -0.565, 0.855), 0.030, m["pupil"], seg=18, name=n + "_eye"), W.ball((sx * 0.108 - 0.008, -0.592, 0.868), 0.007, m["spark"], seg=10, name=n + "_spk"),
              W.rod((sx * 0.095, -0.555, 0.665), (sx * 0.125, -0.700, 0.610), 0.022, P, name=n + "_tusk")]
        for y in (-0.12, 0.36):
            o += [W.rod((sx * 0.185, y, 0.0), (sx * 0.185, y, 0.50), 0.102, A, name=n + "_leg")]
            o += [W.ball((sx * 0.185 + q, y - 0.092, 0.030), 0.024, P, scale=(1, 0.6, 1), seg=14, name=n + "_toe") for q in (-0.05, 0.0, 0.05)]
    return o


def p_giraffe(m, rng, W, kit, n):
    """A clay giraffe looking out along -Y, about 1.75 tall, with brown patches."""
    A, B, L = W.M("gir1", (0.93, 0.74, 0.42)), W.M("gir2", (0.58, 0.34, 0.18)), W.M("gir3", (0.96, 0.86, 0.66))
    bc, br = (0, 0.12, 0.84), (0.205, 0.325, 0.215)
    n0, n1 = Vector((0, -0.12, 0.90)), Vector((0, -0.36, 1.52))
    o = [W.ball(bc, 1.0, A, scale=br, name=n + "_body"), W.cone(tuple((n0 + n1) / 2), 0.118, 0.070, (n1 - n0).length, A, rot=tuple((n1 - n0).to_track_quat("Z", "Y").to_euler()), name=n + "_neck", bevel=0.02),
         W.ball(tuple(n0), 0.125, A, name=n + "_chest"), W.ball((0, -0.40, 1.555), 0.092, A, scale=(0.95, 1.20, 0.95), rot=(0.25, 0, 0), name=n + "_head"), W.ball((0, -0.505, 1.510), 0.062, L, scale=(1.0, 1.25, 0.82), rot=(0.20, 0, 0), name=n + "_muzzle"),
         W.rod((0, 0.43, 0.88), (0, 0.50, 0.60), 0.014, A, name=n + "_tail"), W.ball((0, 0.505, 0.57), 0.030, m["mane2"], scale=(0.8, 0.8, 1.6), seg=16, name=n + "_tuft")]
    spots, u = [], (n1 - n0).normalized()
    for i in range(30):                                                      # patches on the body
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(-0.35, 0.95)
        d = Vector((math.cos(a) * math.sqrt(1 - b * b), math.sin(a) * math.sqrt(1 - b * b), b))
        p = Vector([c + r * k for c, r, k in zip(bc, br, d)])
        nrm = Vector([k / r for k, r in zip(d, br)]).normalized()
        if all((p - Vector(q)).length > 0.088 for q, _, _ in spots):
            spots.append((tuple(p), (0.046, 0.046, 0.010), tuple(nrm.to_track_quat("Z", "Y").to_euler())))
    for i in range(18):                                                      # and up the neck
        k, a = (i // 3 + 0.8) / 6.6, 2 * math.pi * (i % 3) / 3 + (0.55 if (i // 3) % 2 else 0.0) + 0.5
        r = 0.118 + (0.070 - 0.118) * k
        side = Vector((1, 0, 0)) * math.cos(a) + u.cross(Vector((1, 0, 0))) * math.sin(a)
        spots.append((tuple(n0 + (n1 - n0) * k + side * r), (0.034 - 0.010 * k, 0.038 - 0.010 * k, 0.009), tuple(side.to_track_quat("Z", "Y").to_euler())))
    o.append(_balls(W, n + "_spots", spots, B, 16, 9))
    o.append(_balls(W, n + "_manes", [(tuple(n0 + (n1 - n0) * k + Vector((0, 1, 0.38)).normalized() * (0.112 - 0.045 * k)), (0.016, 0.030, 0.034), None) for k in [i / 11 for i in range(1, 12)]], B, 12, 8))
    for sx in (-1, 1):
        o += [W.rod((sx * 0.038, -0.365, 1.62), (sx * 0.046, -0.345, 1.715), 0.013, A, name=n + "_horn"), W.ball((sx * 0.046, -0.344, 1.725), 0.022, B, seg=16, name=n + "_knob"),
              W.ball((sx * 0.108, -0.355, 1.605), 0.040, A, scale=(1.3, 0.5, 0.62), rot=(0, sx * -0.35, 0), seg=18, name=n + "_ear"),
              W.ball((sx * 0.070, -0.462, 1.580), 0.021, m["pupil"], seg=16, name=n + "_eye"), W.ball((sx * 0.070 - 0.004, -0.480, 1.589), 0.005, m["spark"], seg=10, name=n + "_spk"),
              W.ball((sx * 0.024, -0.572, 1.520), 0.008, B, seg=10, name=n + "_nostril")]
        for y in (-0.08, 0.32):
            o += [W.rod((sx * 0.115, y, 0.03), (sx * 0.115, y, 0.76), 0.040, A, name=n + "_leg"), W.ball((sx * 0.115, y, 0.40), 0.050, A, seg=16, name=n + "_knee"), W.cone((sx * 0.115, y, 0.035), 0.050, 0.043, 0.07, B, name=n + "_hoof", bevel=0.012)]
    return o


LILY = {"white": (0.97, 0.94, 0.88), "pink": (0.94, 0.58, 0.62), "gold": (0.98, 0.76, 0.30), "violet": (0.62, 0.46, 0.80), "red": (0.86, 0.28, 0.22), "blue": (0.45, 0.56, 0.86)}


def p_lilies(m, rng, W, kit, n, count=7, w=0.45, d=0.25, h=0.24, cols=("white", "pink", "gold"), size=1.0, spots=None):
    """Lilies of the field: open flowers on stems, six petals each, with leaves at the foot."""
    stems, leaves, hearts, petals = [], [], [], {c: [] for c in cols}
    where = spots or []
    while len(where) < count:
        p = (rng.uniform(-w, w), rng.uniform(-d, d))
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 0.085 * size for q in where) or rng.random() < 0.02:
            where = where + [p]
    for i, (x, y) in enumerate(where):
        z = h * rng.uniform(0.78, 1.15)
        top = Vector((x + rng.uniform(-0.03, 0.03), y - 0.02, z))
        stems.append(((x, y, 0.0), tuple(top), 0.0085 * size))
        tilt = Euler((rng.uniform(0.35, 0.75), rng.uniform(-0.3, 0.3), 0)).to_matrix()      # the flower looks out at us, and up
        r = 0.050 * size * rng.uniform(0.88, 1.12)
        for k in range(6):
            a = 2 * math.pi * k / 6 + (0.1 * i)
            e = Euler((0, -0.62, 0)).to_matrix()
            R = tilt @ Euler((0, 0, a)).to_matrix() @ e
            petals[cols[i % len(cols)]].append((tuple(top + R @ Vector((r * 0.95, 0, 0))), (r * 0.98, r * 0.46, r * 0.13), tuple(R.to_euler())))
        hearts.append((tuple(top + tilt @ Vector((0, 0, r * 0.35))), (r * 0.26, r * 0.26, r * 0.42), tuple(tilt.to_euler())))
        for sx in (-1, 1):
            leaves.append(((x + sx * 0.032 * size, y, z * 0.26), (0.013 * size, 0.022 * size, z * 0.30), (0, sx * 0.35, 0)))
    o = [_tubes(W, n + "_stem", stems, m["reed"], 8), _balls(W, n + "_leaf", leaves, m["palmleaf"]), _balls(W, n + "_heart", hearts, W.M("lilyheart", (0.96, 0.66, 0.16)))]
    return o + [_balls(W, n + "_petal", q, W.M("lily_" + c, LILY[c], rough=0.7), 14, 9) for c, q in petals.items() if q]


def p_bloombush(m, rng, W, kit, n, w=0.60, d=0.16, h=0.82, blooms=38):
    """A thick flowering bush to stand behind: rounded clumps of leaves with small flowers all over the front."""
    big, small = [], []
    while len(big) < 54:
        q = rng.uniform(0.11, 0.17)
        x, z = rng.uniform(-w, w), rng.uniform(0.08, h - q)
        if z + q < h * (1.0 - 0.30 * (abs(x) / w) ** 2.5):
            big.append(((x, rng.uniform(-d, d), z), (q, q * 0.9, q * 0.95), None))

    def front(x, z):
        return min((c[1] - r[1] * math.sqrt(k) for c, r, _ in big for k in [1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2] if k > 0.02), default=None)
    while len(small) < 150:
        x, z = rng.uniform(-w - 0.1, w + 0.1), rng.uniform(0.03, h)
        y = front(x, z)
        if y is not None:
            e = rng.uniform(0.026, 0.044)
            small.append(((x, y + 0.004, z), (e, e * 0.42, e * 0.62), (rng.uniform(-0.5, 0.2), rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.6))))
    items, seen = {"pink": [], "white": [], "gold": []}, []
    while len(seen) < blooms:
        x, z = rng.uniform(-w - 0.08, w + 0.08), rng.uniform(0.10, h - 0.03)
        y = front(x, z)
        if y is None or any(math.hypot(x - a, z - b) < 0.095 for a, b in seen):
            blooms -= 0.05
            continue
        c = ("pink", "white", "gold")[len(seen) % 3]
        seen.append((x, z))
        for k in range(5):
            t = 2 * math.pi * k / 5 + 0.3
            items[c].append(((x + 0.021 * math.cos(t), y - 0.020, z + 0.021 * math.sin(t)), (0.017, 0.009, 0.017), None))
    hearts = [((x, front(x, z) - 0.027, z), (0.011, 0.009, 0.011), None) for x, z in seen]
    o = [_balls(W, n + "_leaf", big, m["bush"], 24, 15), _balls(W, n + "_leaf2", small, W.M("bush2", (0.40, 0.53, 0.28))), _balls(W, n + "_heart", hearts, W.M("lilyheart", (0.96, 0.66, 0.16)))]
    return o + [_balls(W, n + "_bloom", q, W.M("lily_" + c, LILY[c], rough=0.7)) for c, q in items.items()]


# ---------------------------------------------------------------- the birds and the flowers
def p_worry(m, rng, W, kit, n, r=0.145):
    """A small grey cloud that hangs over somebody's head."""
    c, c2 = W.M("worry", (0.40, 0.42, 0.52), rough=0.9), W.M("worryrain", (0.50, 0.62, 0.78), rough=0.4)
    q = [((-1.05, 0.0, -0.10), 0.62), ((-0.42, -0.05, 0.22), 0.80), ((0.30, 0.02, 0.32), 0.92), ((0.98, 0.0, -0.04), 0.66), ((0.0, 0.06, -0.12), 0.90)]
    o = [_balls(W, n + "_puff", [((x * r, y * r, z * r), (k * r * 1.08, k * r * 0.85, k * r * 0.82), None) for (x, y, z), k in q], c, 24, 15)]
    return o + [_balls(W, n + "_drop", [((x * r, 0.0, -r * z), (0.0085, 0.0085, 0.020), None) for x, z in ((-0.85, 1.25), (-0.30, 1.75), (0.28, 1.30), (0.80, 1.80))], c2)]


def p_nest(m, rng, W, kit, n, r=0.19):
    """A nest of twigs, open on top; the origin is its middle, at the bottom."""
    segs = []
    for i in range(150):
        a, q, z = rng.uniform(0, 2 * math.pi), r * rng.uniform(0.86, 1.10), rng.uniform(0.015, 0.125)
        q *= 0.78 + 0.22 * z / 0.12
        d = rng.uniform(0.28, 0.55)
        segs.append(((q * math.cos(a), q * math.sin(a), z), (q * math.cos(a + d), q * math.sin(a + d), z + rng.uniform(-0.03, 0.03)), rng.uniform(0.006, 0.010)))
    return [W.ball((0, 0, 0.035), 1.0, m["thorn"], scale=(r * 0.92, r * 0.92, 0.05), name=n + "_floor"), _tubes(W, n + "_twig", segs[::2], m["thorn"], 6), _tubes(W, n + "_twig2", segs[1::2], m["straw"], 6)]


def p_chick(m, rng, W, kit, n):
    """A hungry chick with its beak wide open, looking out along -Y and up; the origin is under it."""
    A, B = W.M("chick", (0.96, 0.84, 0.52)), W.M("chickin", (0.90, 0.36, 0.30))
    o = [W.ball((0, 0, 0.045), 0.060, A, scale=(1, 1, 1.05), name=n + "_body"), W.ball((0, -0.012, 0.118), 0.046, A, name=n + "_head"),
         W.cone((0, -0.052, 0.140), 0.010, 0.024, 0.036, m["gold"], rot=(0.95, 0, 0), name=n + "_beak", bevel=0.003), W.ball((0, -0.0665, 0.1505), 0.0195, B, scale=(1, 1, 0.20), rot=(0.95, 0, 0), name=n + "_mouth"),
         _tubes(W, n + "_fluff", [((x, 0.0, 0.158), (x * 2.2, 0.012, 0.188), 0.004) for x in (-0.010, 0.0, 0.010)], A, 6)]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.036, -0.036, 0.128), 0.0095, m["pupil"], seg=12, name=n + "_eye"))
    return o


def p_branch(m, rng, W, kit, n, L=1.6):
    """A thick branch with leaves, running along X, for a nest to sit on."""
    pts = [(-L / 2, 0.10, -0.16), (-L * 0.28, 0.04, -0.05), (0.0, 0.0, -0.03), (L * 0.25, 0.02, 0.02), (L / 2, 0.10, 0.12)]
    segs = [(a, b, 0.075 - 0.010 * i) for i, (a, b) in enumerate(zip(pts, pts[1:]))] + [((-0.05, 0.02, -0.04), (-0.30, 0.10, 0.20), 0.026), ((0.12, 0.03, -0.01), (0.34, 0.10, 0.24), 0.024), ((L * 0.3, 0.03, 0.03), (L * 0.42, -0.12, 0.10), 0.018)]
    joints = [(b, (0.074 - 0.010 * i,) * 3, None) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    leaves = []
    for cx, cy, cz, k in ((-0.34, 0.12, 0.26, 9), (0.40, 0.12, 0.30, 10), (-0.70, 0.12, -0.02, 11), (0.74, 0.08, 0.16, 11), (0.68, -0.14, 0.10, 5), (-0.52, -0.04, -0.16, 6)):
        for _ in range(k):
            e = rng.uniform(0.050, 0.075)
            leaves.append(((cx + rng.uniform(-0.14, 0.14), cy + rng.uniform(-0.07, 0.07), cz + rng.uniform(-0.09, 0.11)), (e * 1.25, e * 0.75, e * 0.28), (rng.uniform(0.3, 1.2), rng.uniform(-0.6, 0.6), rng.uniform(0, 6))))
    return [_tubes(W, n + "_wood", segs, m["trunk"], 16), _balls(W, n + "_knot", joints, m["trunk"], 16, 10), _balls(W, n + "_leaf", leaves[::2], m["sycamore"], 16, 9), _balls(W, n + "_leaf2", leaves[1::2], m["palmleaf"], 16, 9)]


def p_berry(m, rng, W, kit, n):
    return [W.ball((0, 0, 0), 0.020, m["red"], seg=20, name=n + "_berry"), W.rod((0, 0, 0.016), (0.006, 0, 0.034), 0.003, m["reed"], name=n + "_stalk")]


def p_sack(m, rng, W, kit, n):
    """A full sack of grain, tied at the top, standing."""
    prof = [(0.10, 0.0), (0.150, 0.02), (0.172, 0.10), (0.165, 0.20), (0.120, 0.285), (0.052, 0.325), (0.046, 0.345), (0.075, 0.385), (0.066, 0.392), (0.0, 0.355)]
    return [_lathe(W, n + "_bag", prof, W.M("sackcloth", (0.78, 0.64, 0.44)), 36), W.cone((0, 0, 0.334), 0.058, 0.058, 0.026, m["red"], name=n + "_tie", bevel=0.008)]


def p_sheaf(m, rng, W, kit, n, h=0.52, count=34):
    """A sheaf of ripe wheat, tied in the middle."""
    segs, ears = [], []
    for i in range(count):
        a, q = i * 2.4, math.sqrt((i + 0.5) / count)
        c, s = math.cos(a) * q, math.sin(a) * q
        top = (c * 0.150, s * 0.130, h * (1.0 - 0.10 * q))
        segs += [((c * 0.095, s * 0.085, 0.0), (c * 0.045, s * 0.045, h * 0.45), 0.0075), ((c * 0.045, s * 0.045, h * 0.45), top, 0.0065)]
        ears.append(((top[0] * 1.04, top[1] * 1.04, top[2] + 0.03), (0.0155, 0.0155, 0.050), (-s * 0.30, c * 0.30, 0)))
    return [_tubes(W, n + "_stalk", segs, m["straw"], 6), _balls(W, n + "_ear", ears, m["gold"], 10, 7), W.cone((0, 0, h * 0.45), 0.064, 0.064, 0.040, m["red"], name=n + "_tie", bevel=0.01)]


def p_barn(m, rng, W, kit, n, w=1.45, d=0.95, h=0.85):
    """A storehouse with a pitched roof and a wide open doorway; its ridge (z = h + 0.50) runs along X."""
    t, dw, dh = 0.09, 0.62, 0.66
    o = [kit.box(n + "_walls", (0, d / 2 - t / 2, h / 2), (w, t, h), m["wall2"], 0.02), kit.box(n + "_dark", (0, d / 2 - t - 0.01, h / 2), (w - 0.1, 0.02, h - 0.05), m["door"], 0.004)]
    for sx in (-1, 1):
        o += [kit.box(n + "_walls", (sx * (w / 2 - t / 2), 0, h / 2), (t, d - 2 * t + 0.02, h), m["wall2"], 0.004), kit.box(n + "_walls", (sx * (dw / 2 + (w - dw) / 4), -d / 2 + t / 2, h / 2), ((w - dw) / 2, t, h), m["wall"], 0.02),
              kit.box(n + "_post", (sx * (dw / 2 + 0.03), -d / 2 - 0.012, dh / 2), (0.07, 0.06, dh), m["plank"], 0.012)]
    o += [kit.box(n + "_walls", (0, -d / 2 + t / 2, (dh + h) / 2), (dw, t, h - dh), m["wall"], 0.004), kit.box(n + "_lintel", (0, -d / 2 - 0.012, dh + 0.035), (dw + 0.18, 0.07, 0.08), m["plank"], 0.012)]
    rise, over = 0.46, 0.13
    hd = d / 2 + over
    L, a = math.hypot(hd, rise * hd / (d / 2)), math.atan2(rise, d / 2)
    for sy in (-1, 1):
        r = kit.box(n + "_roof", (0, sy * hd / 2, h + rise - rise * hd / (d / 2) / 2 + 0.03), (w + 0.26, L + 0.03, 0.06), m["roof"], 0.02)
        r.rotation_euler = (-sy * a, 0, 0)
        o.append(r)
    for sx in (-1, 1):
        x = sx * (w / 2 - t / 2)
        o.append(_mesh(W, n + "_gable", [(x - t / 2, -d / 2, h - 0.01), (x - t / 2, d / 2, h - 0.01), (x - t / 2, 0, h + rise), (x + t / 2, -d / 2, h - 0.01), (x + t / 2, d / 2, h - 0.01), (x + t / 2, 0, h + rise)],
                       [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)], m["wall2"]))
    o.append(W.rod((-w / 2 - 0.13, 0, h + rise + 0.055), (w / 2 + 0.13, 0, h + rise + 0.055), 0.035, m["plank"], name=n + "_ridge"))
    return o


def p_furrows(m, rng, W, kit, n, w=1.0, rows=4, gap=0.20):
    """Ploughed earth: one soft patch of long ridges along X, and the first green shoots on the far ones."""
    hx, hy, step = w * 0.62, rows * gap * 0.62, 0.0125
    lumps = [(rng.uniform(-hx, hx), rng.uniform(-hy, hy), rng.uniform(0.035, 0.070), rng.uniform(0.35, 1.0)) for _ in range(int(130 * w))]

    def z(x, y):
        e = 1 - (x / hx) ** 2 - (y / hy) ** 2
        if e <= 0:
            return -0.02
        k = min(1.0, e * 3.2)
        r = (0.5 + 0.5 * math.cos(2 * math.pi * y / gap + (0 if rows % 2 else math.pi) + 0.25 * math.sin(5 * x))) ** 0.8
        b = sum(q * max(0.0, 1 - ((x - a) ** 2 + (y - c) ** 2) / d ** 2) for a, c, d, q in lumps if abs(x - a) < d and abs(y - c) < d)
        return -0.02 + k * (0.026 + 0.046 * r + 0.016 * min(1.4, b))
    N, K = int(2 * hx / step), int(2 * hy / step)
    vs = [(-hx + i * step, -hy + j * step, z(-hx + i * step, -hy + j * step)) for j in range(K + 1) for i in range(N + 1)]
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)]
    sprouts = []
    for i in range(rows // 2, rows):
        y = (i - (rows - 1) / 2) * gap
        for x in [-hx + 0.16 + 0.13 * k for k in range(int((2 * hx - 0.3) / 0.13))]:
            if (x / hx) ** 2 + (y / hy) ** 2 < 0.72:
                sprouts += [((x + sx * 0.014, y, z(x, y) + 0.022), (0.010, 0.014, 0.030), (0, sx * 0.55, 0)) for sx in (-1, 1)]
    return [_mesh(W, n + "_bed", vs, fs, m["soil2"]), _balls(W, n + "_shoot", sprouts, m["palmleaf"], 10, 7)]


def p_openbasket(m, rng, W, kit, n):
    """An empty basket: you can see all the way to the bottom."""
    o = [_lathe(W, n + "_wall", [(0.0, 0.008), (0.125, 0.0), (0.150, 0.03), (0.182, 0.105), (0.200, 0.165), (0.192, 0.172), (0.183, 0.162), (0.164, 0.105), (0.134, 0.035), (0.0, 0.022)], m["basketm"], 44)]
    for z, r in ((0.045, 0.163), (0.095, 0.183), (0.145, 0.199)):
        o.append(_tubes(W, n + "_band", [((r * math.cos(a), r * math.sin(a), z + 0.008 * (-1) ** i), (r * math.cos(b), r * math.sin(b), z - 0.008 * (-1) ** i), 0.0085) for i, (a, b) in enumerate((2 * math.pi * k / 32, 2 * math.pi * (k + 1) / 32) for k in range(32))], m["straw"], 8))
    return o


def p_crown(m, rng, W, kit, n, r=0.178):
    """A king's crown (worn: the origin is where it sits on the head)."""
    o = [_lathe(W, n + "_band", [(r, 0.0), (r + 0.010, 0.004), (r + 0.014, 0.030), (r + 0.010, 0.058), (r, 0.062), (r - 0.012, 0.055), (r - 0.012, 0.006), (r, 0.0)], m["gold"], 48)]
    pts, gems = [], []
    for i in range(8):
        a = 2 * math.pi * i / 8
        c, s = math.sin(a), -math.cos(a)
        o.append(W.cone((c * (r + 0.001), s * (r + 0.001), 0.092), 0.032, 0.004, 0.085, m["gold"], name=n + "_point", bevel=0.0))
        pts.append(((c * (r + 0.001), s * (r + 0.001), 0.140), (0.015,) * 3, None))
        gems.append(((c * (r + 0.014), s * (r + 0.014), 0.031), (0.012,) * 3, None))
    return o + [_balls(W, n + "_pearl", pts, m["gold"], 14, 9), _balls(W, n + "_gem", gems, m["red"], 12, 8)]


def p_rag(m, rng, W, kit, n, w=0.40, h=0.34):
    """A worn-out little cloak held up by its corners: two holes, a torn hem and two patches."""
    N, M_ = 84, 70
    vs, fs, idx = [], [], {}
    holes = [(-0.075, -0.135, 0.044), (0.095, -0.225, 0.032)]
    for j in range(M_ + 1):
        for i in range(N + 1):
            x, z = -w / 2 + w * i / N, -h * j / M_ * (1 + 0.10 * math.sin(9 * i / N) + 0.05 * math.sin(31 * i / N))
            sag = -0.035 * math.sin(math.pi * i / N) * (1 - 0.4 * j / M_)
            if any(math.hypot((x - a) * 1.0, z - b) < r for a, b, r in holes):
                continue
            idx[i, j] = len(vs)
            vs.append((x * (1 - 0.06 * j / M_), 0.020 * math.sin(4.5 * math.pi * i / N) * (0.3 + 0.7 * j / M_), z + sag))
    for (i, j), a in idx.items():
        q = (idx.get((i + 1, j)), idx.get((i + 1, j + 1)), idx.get((i, j + 1)))
        if None not in q:
            fs.append((a, *q))
    c = _mesh(W, n + "_cloth", vs, fs, W.M("ragm", (0.62, 0.50, 0.36), rough=0.95))
    sd = c.modifiers.new("t", "SOLIDIFY")
    sd.thickness, sd.offset = 0.012, 0
    o = [c]
    for x, z, a, k in ((0.085, -0.095, 0.2, "petal"), (-0.12, -0.255, -0.15, "armor")):
        b = kit.box(n + "_patch", (x, -0.026, z), (0.080, 0.014, 0.072), m[k], 0.006)
        b.rotation_euler = (0, a, 0)
        o.append(b)
    return o


def p_patches(m, rng, W, kit, n, h=0.55):
    """Patches sewn on a child's robe (worn: the origin is at the feet)."""
    o = []
    for a, z, w, k in ((-0.50, 0.17, 0.085, "petal"), (0.42, 0.28, 0.070, "armor"), (0.10, 0.11, 0.075, "leaf")):
        r = 0.241 + (0.17 - 0.241) * z / h + 0.004
        b = kit.box(n + "_patch", (r * math.sin(a), -r * math.cos(a), z), (w, 0.012, w), m[k], 0.005)
        b.rotation_euler = (-0.13, rng.uniform(-0.2, 0.2), a)
        o.append(b)
    return o


def p_sewing(m, rng, W, kit, n):
    """A long piece of cloth over the lap, with a thread and a needle (worn: the origin is at the feet of somebody kneeling)."""
    vs, fs, N, K = [], [], 16, 22
    for j in range(K + 1):
        k = j / K
        y, z = (-0.20 - 0.24 * min(1.0, k * 2.2) + 0.0, 0.47 - 0.03 * math.sin(k * 6)) if k < 0.45 else (-0.45 - 0.10 * (k - 0.45), 0.47 - 0.80 * (k - 0.45))
        for i in range(N + 1):
            x = (i / N - 0.5) * 0.36
            vs.append((x, y, max(0.02, z + 0.012 * math.sin(i * 1.3 + j * 0.4))))
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)]
    c = _mesh(W, n + "_cloth", vs, fs, W.M("newcloth", (0.36, 0.48, 0.68), rough=0.9))
    sd = c.modifiers.new("t", "SOLIDIFY")
    sd.thickness, sd.offset = 0.016, 0
    return [c]


def p_needle(m, rng, W, kit, n):
    return [W.rod((0, 0, 0.03), (0, -0.02, -0.12), 0.006, m["iron"], name=n + "_needle"), _tubes(W, n + "_thread", [((0, 0, 0.03), (0.02, 0.03, -0.02), 0.003), ((0.02, 0.03, -0.02), (0.03, 0.02, -0.10), 0.003)], m["red"], 6)]


def p_load(m, rng, W, kit, n):
    """Far too much to carry: a tower of bundles and sacks on somebody's back (worn: the origin is at the feet)."""
    o = []
    sk = [W.M("sackcloth", (0.78, 0.64, 0.44)), m["clayjar"], W.M("bundle1", (0.44, 0.50, 0.62)), W.M("bundle2", (0.66, 0.40, 0.34)), W.M("bundle3", (0.52, 0.56, 0.38))]
    z = 0.62
    for i, (r, x) in enumerate(((0.235, 0.0), (0.205, 0.03), (0.215, -0.04), (0.180, 0.03), (0.150, -0.02))):
        q = r * 0.72
        z += q
        o += [W.ball((x, 0.43, z), 1.0, sk[(0, 2, 3, 4, 0)[i]], scale=(r, r * 0.88, q), seg=32, name=n + "_bundle"), W.ball((x, 0.43, z), 1.0, m["straw"], scale=(0.020, r * 0.91, q * 1.035), seg=32, name=n + "_cord"), W.ball((x, 0.43, z), 1.0, m["straw"], scale=(r * 1.035, 0.018, q * 1.035), seg=32, name=n + "_cord")]
        z += q * 0.86
    return o


def p_king_lily(m, rng, W, kit, n):
    """One perfect lily in a small clay pot."""
    pot = _lathe(W, n + "_pot", [(0.07, 0.0), (0.095, 0.02), (0.110, 0.09), (0.098, 0.15), (0.115, 0.175), (0.105, 0.182), (0.088, 0.155), (0.0, 0.140)], m["clayjar"], 36)
    parts = p_lilies(m, rng, W, kit, n, count=3, h=0.40, cols=("white", "pink", "white"), size=1.9, spots=[(0.0, 0.0), (-0.055, 0.02), (0.055, 0.025)])
    for q in parts:
        q.location.z += 0.13
    return [pot] + parts


def p_loaves(m, rng, W, kit, n):
    """Two loaves, one on the other."""
    return [W.ball((0, 0, 0.035), 0.075, m["bread"], scale=(1.35, 0.85, 0.55), name=n + "_loaf"), W.ball((0.01, 0.0, 0.098), 0.068, m["bread"], scale=(1.30, 0.85, 0.55), rot=(0, 0, 0.5), name=n + "_loaf")]


# ---------------------------------------------------------------- the house of God at Shiloh (Samuel)
def _drape(W, n, x0, x1, y, z0, z1, mats, bands, folds=16, amp=0.030):
    """A hanging curtain in vertical bands of colour, with real folds; one mesh for each colour."""
    o, k = [], len(bands)
    f = lambda x: amp * math.sin(2 * math.pi * folds * (x - x0) / (x1 - x0)) + 0.4 * amp * math.sin(2 * math.pi * 0.37 * folds * (x - x0) / (x1 - x0) + 1)  # noqa: E731
    for c in sorted(set(bands)):
        vs, fs = [], []
        for i, b in enumerate(bands):
            if b != c:
                continue
            q, nx, nz = len(vs), 36, 9
            for j in range(nz + 1):
                for u in range(nx + 1):
                    x, v = x0 + (x1 - x0) * (i + u / nx) / k, j / nz
                    vs.append((x, y + f(x) * (1.15 - 0.45 * v), z0 + (z1 - z0) * v))
            fs += [(q + j * (nx + 1) + u, q + j * (nx + 1) + u + 1, q + (j + 1) * (nx + 1) + u + 1, q + (j + 1) * (nx + 1) + u) for j in range(nz) for u in range(nx)]
        c_ = _mesh(W, f"{n}_veil{c}", vs, fs, mats[c])
        c_.modifiers.new("t", "SOLIDIFY").thickness = 0.010
        o.append(c_)
    return o


def p_shiloh(m, rng, W, kit, n):
    """Two rooms, open at the front like a crib: on the left the holy place with its veil, on the right the old priest's little room."""
    o = [kit.box(n + "_floor", (-0.05, 0.72, 0.000), (5.06, 2.60, 0.036), m["wall2"], 0.01)]
    seg = []
    for i in range(11):                                           # joints between the floor slabs
        seg.append(((-2.55 + 0.5 * i, -0.56, 0.018), (-2.55 + 0.5 * i, 1.94, 0.018), 0.004))
    for j in range(5):
        seg.append(((-2.56, -0.55 + 0.5 * j, 0.018), (2.46, -0.55 + 0.5 * j, 0.018), 0.004))
    o.append(_tubes(W, n + "_joints", seg, m["tabline"], 6))
    H = 1.72
    o += [kit.box(n + "_back", (-0.05, 1.96, H / 2), (5.06, 0.12, H), m["wall"], 0.03), kit.box(n + "_left", (-2.52, 1.16, H / 2), (0.12, 1.60, H), m["wall"], 0.03), kit.box(n + "_right", (2.42, 1.16, H / 2), (0.12, 1.60, H), m["wall"], 0.03),
          kit.box(n + "_mid", (0.44, 1.43, H / 2), (0.11, 0.98, H), m["wall"], 0.03)]
    for x in (-2.52, 0.44, 2.42):                                 # a wooden post closes every wall
        y = 0.36 if abs(x) > 1 else 0.94
        o.append(kit.box(n + "_post", (x, y, H / 2 + 0.02), (0.17, 0.15, H + 0.04), m["chestwood"], 0.02))
    o.append(kit.box(n + "_plate", (-0.05, 1.96, H + 0.04), (5.24, 0.20, 0.10), m["chestwood"], 0.02))
    for x in (-2.52, 0.44, 2.42):
        o.append(kit.box(n + "_plate", (x, 1.14 if abs(x) > 1 else 1.42, H + 0.04), (0.17, 1.70 if abs(x) > 1 else 1.10, 0.10), m["chestwood"], 0.02))
    # the veil, on a gold rod between two gold pillars
    o += _drape(W, n, -1.98, -0.26, 1.48, 0.07, 1.42, {"blue": W.M("veilblue", (0.16, 0.24, 0.56)), "purple": W.M("veilpurple", (0.40, 0.17, 0.46)), "scarlet": m["red"]}, ["blue", "purple", "scarlet", "purple", "blue", "scarlet", "purple", "blue"])
    o.append(W.rod((-2.14, 1.48, 1.45), (-0.10, 1.48, 1.45), 0.026, m["gold"], name=n + "_rail"))
    for x in (-2.14, -0.10):
        o += [W.cone((x, 1.48, 0.77), 0.062, 0.054, 1.46, m["gold"], name=n + "_pillar", bevel=0.008), kit.box(n + "_foot", (x, 1.48, 0.05), (0.20, 0.20, 0.07), m["marble"], 0.015), W.ball((x, 1.48, 1.55), 0.075, m["gold"], name=n + "_knob")]
    # the old man's window: a deep blue night
    sky = W.M("nightpane", (0.05, 0.08, 0.22), emit=(0.10, 0.16, 0.42), strength=0.8, clay=0)
    o += [kit.box(n + "_pane", (1.02, 1.895, 1.20), (0.34, 0.02, 0.40), sky, 0.004)]
    for x, z, w, h in ((1.02, 1.42, 0.46, 0.06), (1.02, 0.98, 0.50, 0.06), (0.82, 1.20, 0.06, 0.46), (1.22, 1.20, 0.06, 0.46), (1.02, 1.20, 0.022, 0.42)):
        o.append(kit.box(n + "_frame", (x, 1.88, z), (w, 0.07, h), m["chestwood"], 0.012))
    o.append(_balls(W, n + "_stars", [((1.02 + a, 1.882, 1.20 + b), (r, 0.004, r), None) for a, b, r in ((-0.10, 0.10, 0.012), (0.09, 0.13, 0.008), (0.12, -0.04, 0.010), (-0.06, -0.10, 0.007), (0.05, 0.03, 0.006))], m["starm"]))
    # his shelf
    o.append(kit.box(n + "_shelf", (1.82, 1.82, 1.18), (0.78, 0.18, 0.04), m["chestwood"], 0.01))
    for x, r, h in ((1.56, 0.055, 0.15), (1.72, 0.070, 0.11)):
        o.append(_lathe(W, n + "_pot", [(r * 0.6, 0), (r, h * 0.35), (r * 0.9, h * 0.65), (r * 0.5, h * 0.85), (r * 0.62, h), (r * 0.4, h)], m["clayjar"], 26))
        o[-1].location = (x, 1.82, 1.20)
    for k in range(4):
        o.append(W.rod((1.90 + 0.058 * k, 1.75, 1.227), (1.90 + 0.058 * k, 1.89, 1.227), 0.027, m["swaddle"], name=n + "_scrollroll"))
    return o


def p_lampstand(m, rng, W, kit, n, power=9.0):
    """The golden lampstand with its seven lamps (its light answers to lit)."""
    seg, arc = [], lambda a, r: (r * math.cos(a), 0, 0.66 + r * math.sin(a))  # noqa: E731
    for r in (0.13, 0.26, 0.39):
        p = [arc(math.pi + math.pi * i / 18, r) for i in range(19)]
        p = [(-r, 0, 0.80)] + p + [(r, 0, 0.80)]
        seg += [(a, b, 0.017) for a, b in zip(p, p[1:])]
    o = [_tubes(W, n + "_arms", seg, m["gold"], 12), W.rod((0, 0, 0.05), (0, 0, 0.80), 0.024, m["gold"], name=n + "_stem"), _lathe(W, n + "_base", [(0.150, 0.018), (0.150, 0.045), (0.095, 0.060), (0.060, 0.095), (0.030, 0.150), (0.020, 0.150)], m["gold"], 40)]
    xs = [-0.39, -0.26, -0.13, 0.0, 0.13, 0.26, 0.39]
    o.append(_balls(W, n + "_buds", [((x, 0, z), (0.032, 0.032, 0.022), None) for x, z in [(0, 0.27), (0, 0.40), (0, 0.53), (0, 0.17)] + [(s * r * 0.72, 0.66 - r * 0.70) for s in (-1, 1) for r in (0.13, 0.26, 0.39)]], m["gold"], 18, 10))
    o.append(_balls(W, n + "_cups", [((x, 0, 0.812), (0.046, 0.046, 0.026), None) for x in xs], m["gold"], 20, 10))
    for x in xs:
        f = [_lathe(W, n + "_outer", [(0.004, 0.0), (0.020, 0.012), (0.027, 0.036), (0.021, 0.066), (0.010, 0.100), (0.001, 0.128)], m["flame"], 18), _lathe(W, n + "_core", [(0.004, -0.004), (0.018, 0.006), (0.0285, 0.026), (0.020, 0.044), (0.002, 0.062)], m["flame2"], 16)]
        for q in f:
            q.location = (x, 0, 0.834)
        o += f
    ld = bpy.data.lights.new(n + "_light", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = power, (1.0, 0.62, 0.28), 0.22
    lo = bpy.data.objects.new(n + "_light", ld)
    bpy.context.collection.objects.link(lo)
    lo.location = (0.10, -0.24, 1.06)
    return o + [lo]


def p_lowbed(m, rng, W, kit, n, L=1.50, w=0.66, h=0.20, col="cloth2"):
    """A low wooden bed, long side along X; its top is at h + 0.05."""
    o = [kit.box(n + "_frame", (0, 0, h - 0.03), (L, w, 0.07), m["chestwood"], 0.015), kit.box(n + "_mattress", (0, 0, h + 0.025), (L - 0.06, w - 0.06, 0.07), m[col], 0.03)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(kit.box(n + "_leg", (sx * (L / 2 - 0.06), sy * (w / 2 - 0.06), h / 2 - 0.02), (0.07, 0.07, h - 0.02), m["chestwood"], 0.012))
    return o


def p_pallet(m, rng, W, kit, n, L=1.12, w=0.56):
    """The boy's bed on the floor: a thick straw mat with a small pillow at -X."""
    o = [kit.box(n + "_weave", (0, 0, 0.040), (L, w, 0.045), m["straw"], 0.018)]
    o += [kit.box(n + "_band", (x, 0, 0.041), (0.035, w + 0.008, 0.050), m["wood"], 0.006) for x in (-L / 2 + 0.10, L / 2 - 0.10)]
    o.append(W.ball((-L / 2 + 0.20, 0, 0.085), 1.0, m["swaddle"], scale=(0.15, 0.23, 0.050), name=n + "_pillow"))
    return o


def p_blanket(m, rng, W, kit, n, L=0.66, w=0.34, h=0.42, col=(0.30, 0.42, 0.56), trim=(0.92, 0.80, 0.52), flat=False):
    """A blanket over somebody asleep (long side along X, the turned-down edge at -X); flat=True: thrown aside."""
    c, t = W.M(n + "_bl", col), W.M(n + "_bt", trim)
    vs, band = [], []
    nu, nv = 40, 44
    for i in range(nu + 1):
        u = i / nu
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            if flat:
                x, y = -L / 2 + L * u + 0.05 * math.sin(3 * v), w * 0.92 * v + 0.05 * math.sin(6 * u)
                z = 0.020 + 0.055 * (0.5 + 0.5 * math.sin(9 * u + 4 * v)) * (0.5 + 0.5 * math.cos(7 * v - 3 * u)) * (1 - abs(v) ** 6) * (1 - abs(2 * u - 1) ** 8)
            else:
                e = (1 - max(0.0, (u - 0.72) / 0.28) ** 2.4)
                q = (1 - abs(v) ** 2.7) ** 0.52
                x, y, z = -L / 2 + L * u, w * v * (0.94 + 0.06 * e), 0.012 + (h * (0.90 + 0.10 * u)) * q * max(0.0, e) ** 0.45 + 0.008 * math.sin(17 * u + 5 * v) * q
            vs.append((x, y, z))
    fs = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
    o = _mesh(W, n + "_cover", vs, fs, c)
    o.data.materials.append(t)
    for k, p in enumerate(o.data.polygons):
        i = k // nv
        p.material_index = 1 if i < 5 or i in (8, 9, 33, 34) else 0
    s = o.modifiers.new("t", "SOLIDIFY")
    s.thickness, s.offset = 0.020, 1.0
    return [o]


def p_pillow(m, rng, W, kit, n):
    return [W.ball((0, 0, 0.035), 1.0, m["swaddle"], scale=(0.15, 0.25, 0.060), name=n + "_pillow")]


def p_stool(m, rng, W, kit, n, h=0.27):
    """A small round table with three legs."""
    return [W.cone((0, 0, h), 0.17, 0.17, 0.035, m["chestwood"], name=n + "_top", bevel=0.01)] + [W.rod((0.09 * math.cos(a), 0.09 * math.sin(a), h), (0.14 * math.cos(a), 0.14 * math.sin(a), 0.015), 0.020, m["chestwood"], name=n + "_leg") for a in (0.5, 2.6, 4.7)]


# ---------------------------------------------------------------- Jericho
def _merge(W, name, objs):
    """Several finished objects as one (their modifiers baked in): quick to draw and easy to move."""
    dg = bpy.context.evaluated_depsgraph_get()
    vs, fs, mi, ms = [], [], [], []
    for o in objs:
        e = o.evaluated_get(dg)
        me, k, M = e.to_mesh(), len(vs), o.matrix_basis
        vs += [tuple(M @ v.co) for v in me.vertices]
        mt = o.data.materials[0]
        if mt not in ms:
            ms.append(mt)
        for p in me.polygons:
            fs.append(tuple(k + i for i in p.vertices))
            mi.append(ms.index(mt))
        e.to_mesh_clear()
    for o in objs:
        bpy.data.objects.remove(o)
    q = _mesh(W, name, vs, fs, ms[0])
    for x in ms[1:]:
        q.data.materials.append(x)
    q.data.polygons.foreach_set("material_index", mi)
    return q


def p_jericho(m, rng, W, kit, n):
    """The city: a ring wall of separate stones (jcity.py knows how they fall), the town inside, Rahab's house on the wall."""
    import jcity as J
    o = [W.cone((0, 0, 0.004), 1.62, 1.62, 0.016, m["road"], name=n + "_yard", bevel=0.004)]
    pal = [m["sandstone"], m["wall"], m["wall2"]]
    for x, y, w, d, h in J.houses():
        c = pal[rng.randrange(3)]
        o.append(kit.box(n + "_home", (x, y, h / 2), (w, d, h), c, 0.018))
        for sx, sy, a, b in ((0, -1, w, 0.03), (0, 1, w, 0.03), (-1, 0, 0.03, d), (1, 0, 0.03, d)):
            o.append(kit.box(n + "_rim", (x + sx * (w / 2 - 0.015), y + sy * (d / 2 - 0.015), h + 0.025), (a, b, 0.05), c, 0.008))
        for k in range(2):
            o.append(kit.box(n + "_win", (x + (k - 0.5) * w * 0.42, y - d / 2 - 0.001, h * 0.72), (0.055, 0.012, 0.085), m["door"], 0.004))
    # the loose stones, in the order of jcity.chunks()
    for k, c in enumerate(J.chunks()):
        vs, fs, at = J.shape(c)
        mt = m["chestwood"] if c[0] == "door" else m["marble"] if c[0] == "drum" and c[3] > J.TR else pal[(k * 7 + int(k / 5)) % 3]
        q = _mesh(W, f"{n}_chunk{k:03d}", vs, fs, mt)
        b = q.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = 0.016, 3, "ANGLE", math.radians(50)
        q.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
        q.location = at
        if c[0] == "door":                               # iron bands on the gate
            hw, dd, hh = J.door_box(c[1])[1]
            for z in (-0.18, 0.0, 0.18):
                z_ = kit.box(n + "_band", (0, -dd / 2 - 0.004, z), (hw - 0.02, 0.014, 0.035), m["iron"], 0.004)
                z_.parent = q
        o.append(q)
    # her house, built into the wall: it stays
    a = math.radians(J.RAHAB)
    e = [kit.box(n + "_rahab", (0, 0, J.RH / 2), (J.RW, J.RD, J.RH), m["wall"], 0.02), kit.box(n + "_rwin", (0, -J.RD / 2 - 0.002, 0.70), (0.15, 0.018, 0.19), m["warmroom"], 0.004), kit.box(n + "_rsill", (0, -J.RD / 2 - 0.018, 0.595), (0.20, 0.05, 0.025), m["chestwood"], 0.006)]
    for sx, sy, w, d in ((0, -1, J.RW, 0.035), (0, 1, J.RW, 0.035), (-1, 0, 0.035, J.RD), (1, 0, 0.035, J.RD)):
        e.append(kit.box(n + "_rrim", (sx * (J.RW / 2 - 0.018), sy * (J.RD / 2 - 0.018), J.RH + 0.035), (w, d, 0.07), m["wall"], 0.01))
    cord = [(0.03, -J.RD / 2 - 0.040, 0.62), (0.034, -J.RD / 2 - 0.052, 0.60), (0.032, -J.RD / 2 - 0.048, 0.45), (0.040, -J.RD / 2 - 0.046, 0.28), (0.030, -J.RD / 2 - 0.050, 0.13)]
    e.append(_tubes(W, n + "_cord", [(p, q, 0.0125) for p, q in zip(cord, cord[1:])], m["red"], 10))
    e.append(_balls(W, n + "_knot", [((0.030, -J.RD / 2 - 0.050, 0.12), (0.022, 0.022, 0.028), None)], m["red"], 14, 8))
    h = _grp(n + "_house", e, (J.RR * math.cos(a), J.RR * math.sin(a), 0), a + math.pi / 2)
    return o + [h]


def p_dust(m, rng, W, kit, n, count=64):
    """Clay puffs of dust round the wall; the episode blows them up and lets them shrink."""
    d = bpy.data.materials.new("dustpuff")               # soft at the edges, so it reads as dust and not as stones
    d.use_nodes = True
    nt = d.node_tree
    b, lw, mr = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMapRange")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (0.93, 0.83, 0.67, 1), 1.0
    lw.inputs["Blend"].default_value = 0.5
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.10, 0.85, 0.46, 0.0
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], b.inputs["Alpha"])
    bpy.context.scene.cycles.transparent_max_bounces = 32
    o = []
    for k in range(count):
        a = 2 * math.pi * (k + 0.5 * rng.random()) / count
        q = _balls(W, f"{n}_puff{k:02d}", [((0, 0, 0), (1, 1, 0.80), None)], d, 32, 20)
        q.visible_shadow = False
        q["a"], q["r"], q["d"], q["s"], q["z"] = a, 1.02 + 0.80 * rng.random(), 0.35 * rng.random(), 0.26 + 0.22 * rng.random(), 0.02 + 0.45 * rng.random()
        o.append(q)
    return o


def _horn(W, n, m, L=0.40):
    """A ram's horn, held at its narrow end (the origin), opening towards -Y and up."""
    vs, fs, k, N = [], [], 18, 22
    for i in range(N + 1):
        u = i / N
        a = 1.15 * u ** 1.6
        c = Vector((0.0, -L * (u - 0.10 * u * u), L * 0.62 * u ** 2.2 - 0.03 * math.sin(math.pi * u)))
        r = 0.011 + 0.040 * u ** 1.5
        y, z = Vector((0, -math.cos(a), math.sin(a))), Vector((0, math.sin(a), math.cos(a)))
        vs += [tuple(c + Vector((1, 0, 0)) * r * math.cos(2 * math.pi * j / k) + z * r * 0.86 * math.sin(2 * math.pi * j / k)) for j in range(k)]
    fs = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(N) for j in range(k)]
    fs += [tuple(reversed(range(k)))]
    o = _mesh(W, n + "_horn", vs, fs, W.M("ramhorn", (0.62, 0.47, 0.30), rough=0.55))
    s = o.modifiers.new("t", "SOLIDIFY")
    s.thickness, s.offset = 0.006, -1
    return o


def p_horn(m, rng, W, kit, n):
    return [_horn(W, n, m)]


def p_covenant(m, rng, W, kit, n):
    """The ark of the covenant on its two poles, 0.93 above the ground, moving to -Y."""
    z = 0.93
    o = [kit.box(n + "_box", (0, 0, z - 0.02), (0.34, 0.54, 0.30), m["gold"], 0.012), kit.box(n + "_lid", (0, 0, z + 0.145), (0.38, 0.58, 0.035), m["gold"], 0.01), kit.box(n + "_foot", (0, 0, z - 0.165), (0.37, 0.57, 0.03), m["gold"], 0.008)]
    for x in (-0.235, 0.235):
        o.append(W.rod((x, -0.98, z), (x, 0.98, z), 0.024, m["gold"], name=n + "_pole"))
        for y in (-0.18, 0.18):
            o.append(W.ball((x * 0.86, y, z), 0.035, m["gold"], seg=18, name=n + "_ring"))
    for s in (-1, 1):                                    # the two cherubim, wings meeting over the middle
        o += [W.ball((0, s * 0.20, z + 0.235), 1.0, m["gold"], scale=(0.055, 0.050, 0.085), seg=22, name=n + "_cherub"), W.ball((0, s * 0.185, z + 0.345), 0.036, m["gold"], seg=20, name=n + "_cherub")]
        for q in (-1, 1):
            o.append(W.ball((q * 0.075, s * 0.085, z + 0.355), 1.0, m["gold"], scale=(0.028, 0.135, 0.050), rot=(s * 0.42, 0, 0), seg=20, name=n + "_wing"))
    return o


def p_parade(m, rng, W, kit, n, R=2.36, s=0.30, only=None):
    """Everyone who marched, on a ring round the origin: turn it with rz. Armed men, seven horns, the ark, the people."""
    M, o = W.M, []
    skin = [M(f"psk{i}", c) for i, c in enumerate([(0.60, 0.40, 0.26), (0.52, 0.34, 0.22), (0.66, 0.46, 0.31)])]
    robe = [M(f"prb{i}", c) for i, c in enumerate([(0.36, 0.42, 0.56), (0.66, 0.36, 0.30), (0.48, 0.52, 0.36), (0.72, 0.56, 0.34), (0.42, 0.32, 0.46), (0.34, 0.50, 0.52)])]
    cl = [M(f"pcl{i}", c) for i, c in enumerate([(0.90, 0.85, 0.74), (0.82, 0.66, 0.46), (0.88, 0.78, 0.62)])]
    white, blue, mail = M("priestw", (0.95, 0.93, 0.87)), M("priestb", (0.22, 0.34, 0.62)), M("mailr", (0.50, 0.29, 0.22))
    line, th = [], math.radians(-90)
    k = 0

    def put(kind, gap, i):
        nonlocal th
        th -= gap / R
        line.append((kind, th, i))
    for i in range(6):
        put("soldier", 0.36, i)
    for i in range(7):
        put("priest", 0.40 if i else 0.50, i)
    put("ark", 0.66, 0)
    for i in range(4):
        put("soldier", 0.60 if i == 0 else 0.36, 6 + i)
    for i in range(17):
        put("folk", 0.33 if i else 0.46, i)
    for kind, a, i in line:
        q = 1.0
        if kind == "ark":
            parts = p_covenant(m, rng, W, kit, n + "a")
            for x in (-0.47, 0.47):
                for y in (-0.72, 0.72):
                    f, _ = W.figure(m, white, skin[(i + (x > 0) + (y > 0)) % 3], cloth=white, beard=y < 0, arms="down", sash=blue)
                    for z in f:
                        z.location.x += x
                        z.location.y += y
                    parts += f
        elif kind == "priest":
            parts, h = W.figure(m, white, skin[i % 3], cloth=white, beard=i % 2 == 0, arms="pray", sash=blue)
            z = _horn(W, n + "h", m, 0.44)
            z.location = (0, -0.235, 0.945)
            parts.append(z)
        elif kind == "soldier":
            parts, h = W.figure(m, mail, skin[i % 3], cloth=m["armor"], beard=True, arms="staff", sash=m["chestwood"])
            x, y, _ = h["R"]
            parts += [W.rod((x, y - 0.03, 0.02), (x, y - 0.03, 1.50), 0.018, m["wood"], name="pole"), W.cone((x, y - 0.03, 1.57), 0.036, 0.002, 0.16, m["iron"], name="tip", bevel=0)]
        else:
            q = 0.68 if i % 5 == 3 else rng.uniform(0.93, 1.03)
            parts, h = W.figure(m, robe[i % 6], skin[(i * 2) % 3], cloth=None if q < 0.8 else cl[i % 3], beard=i % 4 == 0 and q > 0.8, arms="down")
        bpy.context.view_layer.update()
        f = _merge(W, f"{n}_fig{k:02d}", parts)
        f.location, f.rotation_euler.z, f.scale = (R * math.cos(a), R * math.sin(a), 0), a + math.pi, (s * q,) * 3
        f["ph"] = 0.0 if kind == "ark" else (k * 0.37) % 1.0
        o.append(f)
        k += 1
    return o


def p_finger(m, rng, W, kit, n, col=(0.58, 0.38, 0.24)):
    """One raised finger, for "hush"."""
    return [W.ball((0, -0.030, 0.060), 1.0, W.M(n + "_skin", col), scale=(0.020, 0.020, 0.075), seg=18, name=n + "_finger")]


# ---------------------------------------------------------------- Babylon
def p_kiln(m, rng, W, kit, n, R=1.62, H=2.55, ow=1.06, spring=0.78, power=13.0):
    """A beehive furnace of clay bricks, open in front (-y), hot inside. kiln.0 light sits deep in its belly."""
    bm = [W.M(n + "_brick%d" % i, c) for i, c in enumerate(((0.66, 0.36, 0.22), (0.58, 0.30, 0.19), (0.72, 0.43, 0.27)))]
    mortar, hot = W.M(n + "_mortar", (0.40, 0.27, 0.20)), W.M(n + "_hot", (0.42, 0.10, 0.03), emit=(1.0, 0.16, 0.02), strength=0.30, clay=0.2)
    rad = lambda z: R * math.sqrt(max(0.02, 1 - (z / (H * 1.03)) ** 2.7))    # noqa: E731
    top = lambda x: spring + 0.92 * math.sqrt(max(0.0, ow * ow - x * x))    # noqa: E731
    gone = lambda x, y, z, g=0.0: y < 0 and abs(x) < ow + g and z < top(x * ow / (ow + g)) + g    # noqa: E731
    vs, fs, k = [], [], [[], [], []]
    rows, bh = 15, H * 0.955 / 15
    for j in range(rows):                                       # the bricks, course by course
        z, r = bh * (j + 0.5), rad(bh * (j + 0.5))
        lean = math.atan2(rad(bh * j) - rad(bh * (j + 1)), bh)
        c = max(7, int(2 * math.pi * r / 0.40))
        for i in range(c):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / c + rng.gauss(0, 0.006)
            w = 2 * math.pi * r / c * 0.485
            if any(gone((r) * math.sin(a + q * w / r), -r * math.cos(a), z + e, 0.05) for q in (-0.85, 0, 0.85) for e in (-0.4 * bh, 0.3 * bh)):
                continue
            k[rng.randrange(3)].append((r + rng.gauss(0, 0.008), a, z, w, bh * 0.445, lean, rng.gauss(0, 0.02)))
    o = []
    for q, mt in zip(k, bm):
        vs, fs = [], []
        for r, a, z, w, hh, lean, tw in q:
            u, v, t = Vector((math.sin(a), -math.cos(a), 0)), Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, 1))
            u, t = u * math.cos(lean) + t * math.sin(lean), t * math.cos(lean) - u * math.sin(lean)
            c, s0 = Vector((r * math.sin(a), -r * math.cos(a), z)), len(vs)
            for i in range(8):
                x, y, e = (1 if i & 1 else -1), (1 if i & 2 else -1), (1 if i & 4 else -1)
                vs.append(tuple(c + v * (w * x + tw * e * 0.3) + u * 0.085 * y + t * (hh * e + tw * x * 0.4)))
            fs += [tuple(s0 + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        b = _mesh(W, n + "_bricks", vs, fs, mt)
        e = b.modifiers.new("b", "BEVEL")
        e.width, e.segments = 0.022, 3
        o.append(b)
    for name, d, mt in (("_mortarshell", -0.03, mortar), ("_hotshell", -0.17, hot)):
        nt, nz, vs, fs = 96, 40, [], []
        P = [[((rad(H * 0.955 * j / nz) + d) * math.sin(2 * math.pi * i / nt), -(rad(H * 0.955 * j / nz) + d) * math.cos(2 * math.pi * i / nt), H * 0.955 * j / nz) for i in range(nt)] for j in range(nz + 1)]
        vs = [p for r in P for p in r]
        for j in range(nz):
            for i in range(nt):
                q = [P[j][i], P[j][(i + 1) % nt], P[j + 1][(i + 1) % nt], P[j + 1][i]]
                c = [sum(p[a] for p in q) / 4 for a in range(3)]
                if not gone(*c, 0.085):
                    fs.append((j * nt + i, j * nt + (i + 1) % nt, (j + 1) * nt + (i + 1) % nt, (j + 1) * nt + i))
        o.append(_mesh(W, n + name, vs, fs, mt))
    arch = []                                                   # the ring of stones round the mouth, thick enough to hide the edges
    jamb = [(sx * (ow + 0.10), spring * (i + 0.5) / 4, 0.0) for sx in (-1, 1) for i in range(4)]
    ring = [((ow + 0.10) * math.cos(a), spring + 0.92 * (ow + 0.10) * math.sin(a), a) for a in (math.pi * (i + 0.5) / 13 for i in range(13))]
    for i, (x, z, a) in enumerate(jamb + ring):
        y = -math.sqrt(max(0.05, rad(z) ** 2 - min(abs(x), rad(z) * 0.97) ** 2))
        b = kit.box(n + "_arch", (x, y + 0.12, z), (0.25, 0.52, spring / 4 - 0.015) if i < 8 else (0.25, 0.52, 0.262), bm[i % 3], 0.03)
        b.rotation_euler = (0, 0 if i < 8 else -a, 0)
        b.location.z = z
        arch.append(b)
    bpy.context.view_layer.update()
    o.append(_merge(W, n + "_archring", arch))
    zt = H * 0.955                                              # the mouth on top
    o.append(_lathe(W, n + "_rim", [(rad(zt) + 0.03, zt - 0.10), (rad(zt) + 0.09, zt - 0.04), (rad(zt) + 0.09, zt + 0.10), (rad(zt) - 0.02, zt + 0.13), (rad(zt) - 0.10, zt + 0.06), (rad(zt) - 0.12, zt - 0.10)], bm[1], 48))
    o.append(kit.box(n + "_step", (0, -R - 0.05, 0.03), (2.7, 0.75, 0.06), m["sandstone"], 0.02))
    o.append(_balls(W, n + "_embers", [((rng.uniform(-1.0, 1.0), rng.uniform(-0.9, 0.9), 0.02), (rng.uniform(0.05, 0.10),) * 3, None) for _ in range(60)], W.M(n + "_ember", (0.9, 0.3, 0.1), emit=(1.0, 0.28, 0.05), strength=1.3, clay=0.1)))
    for i, (p, e, s) in enumerate((((0, 0.35, 1.0), power, 0.35), ((0, -1.05, 0.35), power * 0.55, 0.25))):
        d = bpy.data.lights.new(n + "_light", "POINT")
        d.energy, d.color, d.shadow_soft_size = e, (1.0, 0.44, 0.13), s
        L = bpy.data.objects.new(n + "_light", d)
        bpy.context.collection.objects.link(L)
        L.location = p
        o.append(L)
    return o


def p_fire(m, rng, W, kit, n, spots=((0, 0, 1),)):
    """Big soft tongues of flame: spots = [(x, y, height)]. An episode's `each` makes them dance."""
    o, a, b = [], W.M("bigflame", (1.0, 0.34, 0.05), emit=(1.0, 0.20, 0.010), strength=0.75, clay=0.1), W.M("bigflame2", (1.0, 0.62, 0.06), emit=(1.0, 0.50, 0.03), strength=1.0, clay=0)
    for i, (x, y, h) in enumerate(spots):
        bend, ph = rng.uniform(-0.10, 0.10), rng.uniform(0, 6)
        for q, mt in ((1.0, a), (0.60, b)):
            prof = ((0.03, 0.0), (0.125, 0.05), (0.165, 0.17), (0.150, 0.33), (0.105, 0.52), (0.060, 0.72), (0.026, 0.89), (0.002, 1.0))
            f = _lathe(W, n + "_t%02d" % i, [(r * (0.75 + 0.25 * h) * (1.0 if q == 1 else 0.70), z * h * q) for r, z in prof], mt, 22)
            for v in f.data.vertices:
                u = v.co.z / h
                v.co.x += bend * u * u + 0.045 * h * math.sin(4.4 * u + ph) * u
                v.co.y += 0.03 * h * math.sin(3.7 * u + ph + 1) * u - (0.045 if q < 1 else 0)
            f.location = (x, y, 0)
            o.append(f)
    return o


def p_colossus(m, rng, W, kit, n):
    """The golden image: a king as tall as a house, on a stone block."""
    g = W.M(n + "_gold", (0.86, 0.47, 0.07), rough=0.30, emit=(0.9, 0.45, 0.05), strength=0.06, clay=0.12)
    o = [kit.box(n + "_base", (0, 0, 0.17), (1.30, 1.05, 0.34), m["sandstone"], 0.03), kit.box(n + "_base2", (0, 0, 0.41), (1.05, 0.82, 0.16), m["marble"], 0.02),
         _lathe(W, n + "_robe", [(0.36, 0.48), (0.375, 0.52), (0.335, 0.80), (0.300, 1.30), (0.290, 1.62), (0.330, 1.92), (0.345, 2.06), (0.290, 2.20), (0.140, 2.30)], g, 44),
         W.ball((0, 0, 2.14), 0.30, g, scale=(1.45, 0.86, 0.62), name=n + "_chest"), W.ball((0, -0.02, 2.58), 0.235, g, scale=(0.95, 0.95, 1.12), name=n + "_face"),
         _lathe(W, n + "_crown", [(0.236, 2.64), (0.252, 2.68), (0.250, 2.75), (0.225, 2.77), (0.235, 3.02), (0.262, 3.08), (0.10, 3.11)], g, 40)]
    o.append(kit.box(n + "_beard", (0, -0.17, 2.30), (0.25, 0.14, 0.34), g, 0.04))
    o += [kit.box(n + "_curl", (0, -0.243, 2.42 - 0.055 * i), (0.235, 0.022, 0.030), g, 0.010) for i in range(5)]
    for z in (0.70, 0.86, 1.70):
        o.append(_lathe(W, n + "_hem", [(0.345 if z < 1 else 0.300, z), (0.372 if z < 0.8 else 0.355 if z < 1 else 0.318, z + 0.012), (0.372 if z < 0.8 else 0.355 if z < 1 else 0.318, z + 0.05), (0.34 if z < 1 else 0.30, z + 0.062)], g, 44))
    for sx in (-1, 1):
        o += [W.rod((sx * 0.42, 0, 2.12), (sx * 0.435, -0.05, 1.62), 0.095, g, name=n + "_uparm"), W.rod((sx * 0.435, -0.05, 1.62), (sx * 0.16, -0.36, 1.66), 0.080, g, name=n + "_forearm"), W.ball((sx * 0.13, -0.38, 1.66), 0.095, g, name=n + "_fist"),
              W.ball((sx * 0.085, -0.225, 2.63), 0.034, g, scale=(1.25, 0.6, 0.8), name=n + "_eye"), W.ball((sx * 0.19, 0.03, 2.46), 0.12, g, scale=(0.75, 0.9, 1.5), name=n + "_hairside"), W.ball((sx * 0.13, -0.33, 0.52), 0.085, g, scale=(0.9, 1.5, 0.55), name=n + "_toe")]
    o.append(W.ball((0, -0.262, 2.565), 0.036, g, scale=(0.85, 1.0, 1.5), name=n + "_nose"))
    return o


def p_harp(m, rng, W, kit, n):
    """A small harp held against the chest."""
    pts = [(0.02 + 0.20 * math.sin(a * 0.5) * 1.05, 0, -0.17 + 0.40 * (a / math.pi)) for a in (math.pi * i / 12 for i in range(13))]
    arm = [((0.24 * (i / 8)), 0, 0.23 + 0.05 * math.sin(math.pi * i / 8)) for i in range(9)]
    return [_tubes(W, n + "_bow", [(a, b, 0.022) for a, b in zip(pts, pts[1:])], m["chestwood"]), _tubes(W, n + "_neck", [((x - 0.02, y, z), (p - 0.02, q, r), 0.018) for (x, y, z), (p, q, r) in zip(arm, arm[1:])], m["gold"]),
            _tubes(W, n + "_strings", [((0.02 + 0.028 * i, 0, 0.245), (pts[min(12, 2 + i)][0] + 0.002, 0, pts[min(12, 2 + i)][2]), 0.0035) for i in range(7)], m["linen"])]


def p_drum(m, rng, W, kit, n):
    """A hand drum, held flat."""
    return [_lathe(W, n + "_wood", [(0.150, -0.045), (0.160, -0.04), (0.160, 0.04), (0.150, 0.045)], m["chestwood"], 36), _lathe(W, n + "_skin", [(0.146, 0.044), (0.150, 0.052), (0.02, 0.056)], m["linen"], 36),
            _balls(W, n + "_jingles", [((0.165 * math.cos(a), 0.165 * math.sin(a), 0), (0.018, 0.018, 0.010), None) for a in (2 * math.pi * i / 9 for i in range(9))], m["gold"])]


def p_cloak(m, rng, W, kit, n, col=(0.30, 0.23, 0.18), h=0.62):
    """An old cloak round the shoulders, open in front; origin at the wearer's shoulders."""
    nu, nv, vs = 48, 14, []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            a = math.radians(54 + 252 * i / nu)
            r = 0.235 + 0.175 * v ** 0.8 + 0.020 * v * math.sin(a * 9 + 2 * v) + 0.010 * v * math.sin(a * 17)
            vs.append((r * math.sin(a), -r * math.cos(a) * 0.95 + 0.015, 0.075 - 0.02 * math.cos(a) - h * v * (1 + 0.03 * math.sin(a * 5))))
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = _mesh(W, n + "_cloth", vs, fs, W.M(n + "_wool", col))
    q = o.modifiers.new("t", "SOLIDIFY")
    q.thickness = 0.022
    s = o.modifiers.new("s", "SUBSURF")
    s.levels = s.render_levels = 1
    return [o] + [kit.box(n + "_patch", (r * math.sin(a), -r * math.cos(a) * 0.95 + 0.015, z), (0.11, 0.012, 0.10), W.M(n + "_patchm%d" % i, c), 0.006) for i, (a, r, z, c) in enumerate(())]


def p_begbowl(m, rng, W, kit, n, coins=1):
    """A wooden bowl for coins."""
    o = [_lathe(W, n + "_wood", [(0.045, 0.0), (0.060, 0.004), (0.105, 0.045), (0.118, 0.078), (0.110, 0.080), (0.092, 0.050), (0.045, 0.020), (0.001, 0.018)], m["plank"], 36)]
    for i in range(coins):
        c = W.cone((0.02 - 0.03 * i, 0.01 * i, 0.027 + 0.008 * i), 0.026, 0.026, 0.008, m["copper"], name=n + "_coin", bevel=0.002)
        c.rotation_euler = (0.12, 0.1 * i, 0)
        o.append(c)
    return o


# ---------------------------------------------------------------- EP30: the donkey who talked back
def _pivot(name, at, objs, base=(0, 0, 0)):
    """An empty at `at` (measured from the animal's root) that carries objs; `base` is where its own parent stands."""
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = Vector(at) - Vector(base)
    for o in objs:
        o.parent = e
        if not o.get("piv"):
            o.location = o.location - Vector(at)
    e["piv"] = 1
    return e


def p_jenny(m, rng, W, kit, n):
    """A donkey with a face: she nods, blinks, folds her ears, walks, lies down and talks (jenny_pose)."""
    D, L, H = m["donkey"], m["donkey2"], m["mane2"]
    b = lambda at, r, mt, q, **k: W.ball(at, r, mt, name=n + "_" + q, **k)    # noqa: E731
    body = [b((0, 0.05, 0.62), 0.245, D, "body", scale=(0.95, 1.72, 0.96)), b((0, 0.02, 0.53), 0.20, L, "belly", scale=(0.90, 1.60, 0.80)),
            b((0, 0.08, 0.655), 0.232, m["red"], "blanket", scale=(1.08, 0.92, 1.02)), b((0, 0.08, 0.860), 0.085, m["gold"], "saddle", scale=(1.25, 1.45, 0.32))]
    for sx in (-1, 1):
        for y in (-0.07, 0.08, 0.23):
            body.append(b((sx * 0.246, y, 0.52), 0.020, m["gold"], "tassel", scale=(0.8, 0.8, 1.6), seg=12))
    NK, JW = (0, -0.27, 0.74), (0, -0.585, 0.965)
    eyes, ears = [], []
    for sx in (-1, 1):
        at = (sx * 0.088, -0.622, 1.115)
        e = _pivot(n + f"_eye{'LR'[sx > 0]}", at, [b(at, 0.043, m["eyewhite"], "eyew", scale=(0.80, 0.80, 1.05)), b((at[0] + sx * 0.008, at[1] - 0.026, at[2]), 0.024, m["pupil"], "pupil", scale=(0.85, 0.6, 1.1), seg=20),
                                                   b((at[0] + sx * 0.004, at[1] - 0.041, at[2] + 0.011), 0.0062, m["spark"], "spk", seg=10)], NK)
        lid = _pivot(n + f"_lid{'LR'[sx > 0]}", at, [b((at[0] + sx * 0.002, at[1] - 0.001, at[2]), 0.0475, D, "lid", scale=(0.86, 0.90, 1.05))], NK)
        ea = (sx * 0.062, -0.500, 1.175)
        er = _pivot(n + f"_ear{'LR'[sx > 0]}", ea, [b((ea[0], ea[1], ea[2] + 0.135), 0.055, D, "ear", scale=(0.86, 0.50, 2.75)), b((ea[0], ea[1] - 0.016, ea[2] + 0.130), 0.040, m["pig"], "earin", scale=(0.80, 0.42, 2.75)), b((ea[0], ea[1] + 0.002, ea[2] + 0.262), 0.024, H, "eartip", scale=(0.9, 0.7, 1.3), seg=16)], NK)
        eyes += [e, lid]
        ears.append(er)
    jaw = _pivot(n + "_jaw", JW, [b((0, -0.700, 0.918), 0.080, L, "chin", scale=(0.92, 1.25, 0.46)), b((0, -0.715, 0.944), 0.058, m["pig2"], "tongue", scale=(0.80, 1.15, 0.24))], NK)
    head = [W.rod((0, -0.26, 0.72), (0, -0.47, 1.03), 0.112, D, name=n + "_neckr"), b((0, -0.545, 1.075), 0.140, D, "head", scale=(0.90, 1.18, 0.98)), b((0, -0.715, 0.995), 0.102, L, "muzzle", scale=(1.04, 1.15, 0.80)),
            b((0, -0.690, 0.955), 0.076, m["mouth"], "mouthin", scale=(0.95, 1.22, 0.45)), kit.box(n + "_teeth", (0, -0.792, 0.944), (0.070, 0.022, 0.036), m["eyewhite"], 0.008),
            b((0, -0.560, 1.215), 0.050, H, "forelock", scale=(0.9, 1.1, 0.9), seg=20), *[b((0, -0.27 - 0.050 * i, 0.880 + 0.062 * i), 0.046, H, "mane", scale=(0.75, 1.0, 1.1), seg=16) for i in range(5)]]
    for sx in (-1, 1):
        head.append(b((sx * 0.040, -0.826, 1.020), 0.013, H, "nostril", scale=(0.8, 0.5, 1.1), seg=12))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.106, minor_radius=0.012, location=(0, -0.660, 1.010), rotation=(PI_2 - 0.35, 0, 0))
    hal = bpy.context.object
    hal.name = n + "_halter"
    W.smooth_obj(hal)
    hal.data.materials.append(m["red"])
    neck = _pivot(n + "_neckp", NK, head + [hal] + eyes + ears + [jaw])
    legs = []
    for i, (sx, y) in enumerate(((-1, -0.23), (1, -0.23), (-1, 0.33), (1, 0.33))):
        legs.append(_pivot(n + f"_leg{i}", (sx * 0.130, y, 0.50), [W.rod((sx * 0.130, y, 0.03), (sx * 0.130, y, 0.52), 0.053, D, name=n + "_legr"), b((sx * 0.130, y, 0.245), 0.058, D, "knee", seg=16), b((sx * 0.130, y - 0.012, 0.034), 0.062, H, "hoof", scale=(1, 1.2, 0.56), seg=20)]))
    tail = _pivot(n + "_tailp", (0, 0.44, 0.74), [W.rod((0, 0.44, 0.74), (0, 0.56, 0.46), 0.022, D, name=n + "_tail"), b((0, 0.572, 0.42), 0.042, H, "tailtip", scale=(0.9, 0.9, 1.5), seg=16)])
    return body + [neck, tail] + legs


PI_2 = math.pi / 2


def jenny_pose(root, c, t, mouth=0.0, wide=0.0, lids=0.0):
    """c: her channels. head = (nod, tilt, turn), kneel 0..1 lies down, joy lifts the ears, sad drops them. mouth, wide, lids 0..1."""
    P = {}
    todo = list(root.children)
    while todo:
        o = todo.pop()
        todo += list(o.children)
        if o.type == "EMPTY":
            P[o.name.split(".")[0].rsplit("_", 1)[1]] = o
    S = math.sin
    nod, tilt, turn = c["head"]
    P["neckp"].rotation_euler = (nod + 0.05 * S(t * 1.9) + 0.07 * S(t * 2 * math.pi * 2.8) * c["walk"], tilt, turn)
    P["jaw"].rotation_euler = (0.42 * mouth, 0, 0.10 * S(t * 9) * min(1, mouth * 2))
    bl = max(lids, 1.0 if (t + 1.3) % 3.1 < 0.10 else 0.0)
    for k, sx in (("L", -1), ("R", 1)):
        P["eye" + k].scale = (1 + 0.24 * wide,) * 3
        up = 0.034 * (1 + 0.6 * wide)
        P["lid" + k].location.z = (1.115 - 0.74) + up * (1 - bl) + 0.004
        P["lid" + k].location.y = (-0.622 + 0.27) + 0.020 * (1 - bl) - 0.003 * bl
        P["lid" + k].scale = (1.02,) * 3 if bl > 0.02 or wide < 0.3 else (0.8,) * 3
        P["ear" + k].rotation_euler = (0.10 + 0.55 * c["sad"] - 0.20 * c["joy"] + 0.05 * S(t * 2.3 + sx), sx * (0.24 + 1.00 * c["sad"] - 0.14 * c["joy"]) + (0.10 * max(0, S(t * 1.7 + 2 * sx)) ** 8), 0)
    w, k = c["walk"], c["kneel"]
    ph = 2 * math.pi * 1.4 * t
    for i, q in enumerate((0, math.pi, math.pi, 0)):
        P[f"leg{i}"].rotation_euler = (0.50 * S(ph + q) * w * (1 - k) - 1.42 * k, 0, (-1, 1)[i % 2] * -0.18 * k)
    P["tailp"].rotation_euler = (0.10 * S(t * 2.1), 0.35 * S(t * 3.2) * (0.35 + 0.65 * max(0, S(t * 0.9))), 0)


def p_sword(m, rng, W, kit, n):
    """The angel's sword of light, held upright by the grip."""
    bl = W.M("blade", (1.0, 0.94, 0.78), emit=(1.0, 0.80, 0.42), strength=2.4, clay=0.05)
    o = [kit.box(n + "_blade", (0, 0, 0.44), (0.066, 0.022, 0.62), bl, 0.010), W.cone((0, 0, 0.795), 0.034, 0.002, 0.10, bl, name=n + "_tip", bevel=0.0), W.rod((0, 0, -0.10), (0, 0, 0.10), 0.022, m["chestwood"], name=n + "_grip"),
         W.rod((-0.115, 0, 0.115), (0.115, 0, 0.115), 0.022, m["gold"], name=n + "_guard"), W.ball((0, 0, -0.12), 0.034, m["gold"], seg=20, name=n + "_pommel")]
    return o


def p_lane(m, rng, W, kit, n, w=1.10, L=8.2, x=0.0):
    """A dirt road that runs away from the camera, with wheel marks."""
    return [kit.box(n + "_lane", (x, 0, -0.005), (w, L, 0.03), m["road"], 0.02), *[kit.box(n + "_rut", (x + s * w * 0.24, 0, 0.0045), (0.09, L, 0.012), m["soil2"], 0.004) for s in (-1, 1)]]


def p_lowwall(m, rng, W, kit, n, L=3.2, h=0.62, vines=True):
    """A dry-stone wall along Y, one stone thick, with vines hanging over it."""
    o, a, b = [], [], []
    rows = 5
    for j in range(rows):
        y = -L / 2 + (0.10 if j % 2 else 0.0)
        while y < L / 2 - 0.05:
            q = rng.uniform(0.19, 0.31)
            q = min(q, L / 2 - y)
            (a if rng.random() < 0.6 else b).append(((rng.uniform(-0.010, 0.010), y + q / 2, h * (j + 0.5) / rows), (rng.uniform(0.085, 0.105), q / 2 + 0.004, h / rows / 2 + 0.006)))
            y += q
    for items, mt, k in ((a, m["wall2"], "_st"), (b, m["sandstone"], "_st2")):
        for at, sc in items:
            o.append(W.ball(at, 1.0, mt, scale=sc, seg=14, name=n + k))
    out = [_merge(W, n + "_stones", o)]
    if vines:
        lv, gr = [], []
        for _ in range(int(L * 15)):
            y, u = rng.uniform(-L / 2 + 0.06, L / 2 - 0.06), rng.random()
            lv.append(W.ball((rng.uniform(-0.05, 0.05) + 0.075 * (1 if rng.random() < 0.5 else -1) * (u < 0.6), y, h + 0.03 - 0.26 * u * (u < 0.6)), rng.uniform(0.036, 0.062), m["leaf"], scale=(0.8, 1.1, 0.7), seg=12, name=n + "_vine"))
        for _ in range(int(L * 1.6)):
            y, s = rng.uniform(-L / 2 + 0.2, L / 2 - 0.2), rng.choice((-1, 1))
            gr += [W.ball((s * (0.118 + rng.uniform(-0.012, 0.012)), y + rng.uniform(-0.026, 0.026) * (1 - k / 9), h - 0.08 - 0.017 * k), 0.018, m["grape"], seg=10, name=n + "_grape") for k in range(8)]
        out += [_merge(W, n + "_vines", lv), _merge(W, n + "_grapes", gr)]
    return out


def p_field(m, rng, W, kit, n, w=2.2, d=2.4, count=210, h=0.34, gap=None):
    """Ripe wheat, a soft block of clay stalks. gap = (x0, x1): a strip that stays trodden down."""
    o = []
    for i in range(count):
        x, y = rng.uniform(-w / 2, w / 2), rng.uniform(-d / 2, d / 2)
        if gap and gap[0] < x < gap[1]:
            continue
        q = h * rng.uniform(0.8, 1.15)
        tx, ty = rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)
        o += [W.rod((x, y, 0), (x + tx, y + ty, q), 0.009, m["straw"], name=n + "_stalk"), W.ball((x + tx * 1.1, y + ty * 1.1, q + 0.03), 0.022, m["gold2"] if "gold2" in m else m["straw"], scale=(0.8, 0.8, 2.0), seg=10, name=n + "_earw")]
    return [_merge(W, n + "_wheat", o)]


def p_riderlegs(m, rng, W, kit, n, robe=(0.20, 0.36, 0.38), skin=(0.60, 0.41, 0.27)):
    """What hangs down on both sides of a donkey when somebody rides it: two legs in a robe and two sandals."""
    rb, sk = W.M(n + "_robe", robe), W.M(n + "_skin", skin)
    o = []
    for sx in (-1, 1):
        o += [W.rod((sx * 0.13, 0.04, 0.80), (sx * 0.292, -0.02, 0.44), 0.082, rb, name=n + "_leg"), W.ball((sx * 0.292, -0.02, 0.44), 0.082, rb, seg=24, name=n + "_hem"), W.rod((sx * 0.292, -0.02, 0.44), (sx * 0.305, -0.03, 0.33), 0.036, sk, name=n + "_shin"),
              W.ball((sx * 0.310, -0.065, 0.305), 0.046, sk, scale=(0.85, 1.7, 0.75), seg=20, name=n + "_foot"), W.ball((sx * 0.310, -0.065, 0.282), 0.050, m["chestwood"], scale=(0.90, 1.75, 0.34), seg=20, name=n + "_sole")]
    return o


# ---------------------------------------------------------------- EP31: Elijah under the tree, and the cave
def _lump(p, f=1.0, seed=0.0):
    """Rounded boulders pressed together: 1 on top of a stone, 0 in the seams."""
    from mathutils import noise
    d = noise.voronoi(Vector((p[0] * f + seed, p[1] * f + 3.1, p[2] * f + 7.7)))[0]
    return min(1.0, max(0.0, (d[1] - d[0]) * 1.7)) ** 0.55


def p_broom(m, rng, W, kit, n, h=1.62, count=620):
    """A broom tree of the desert: bent grey stems and a loose cloud of thin green twigs with small white flowers."""
    o, tw, fl, st = [], [], [], []
    for i in range(6):
        a = 2 * math.pi * i / 6 + rng.uniform(-0.3, 0.3)
        p = Vector((0.05 * math.cos(a), 0.05 * math.sin(a), -0.02))
        d = Vector((0.16 * math.cos(a), 0.16 * math.sin(a), 0.42))
        for k in range(4):
            q = p + d * (0.62 if k else 0.8)
            st.append((tuple(p), tuple(q), 0.046 - 0.009 * k))
            p, d = q, (d + Vector((0.14 * math.cos(a + 0.5 * k), 0.14 * math.sin(a + 0.5 * k), -0.05))) * 0.92
    wood = [W.rod(a, b, r, m["sycamorewood"] if "sycamorewood" in m else m["thorn"], name=n + "_stem") for a, b, r in st] + [W.ball(b, r, m["thorn"], seg=12, name=n + "_joint") for a, b, r in st]
    o.append(_merge(W, n + "_wood", wood))
    for i in range(count):
        a, u, v = rng.uniform(0, 2 * math.pi), rng.uniform(-0.75, 1.0), rng.random() ** 0.45
        r = 0.80 * v * math.sqrt(max(0.0, 1 - u * u * 0.9))
        c = (r * math.cos(a), 0.85 * r * math.sin(a), h - 0.36 + 0.42 * u * (0.7 + 0.3 * v) - 0.14 * v * v)
        e = (rng.uniform(-0.7, 0.7) + 0.5 * math.sin(a), rng.uniform(-0.7, 0.7) + 0.6 * math.cos(a), rng.uniform(0, 3))
        tw.append((c, (0.017, 0.017, rng.uniform(0.085, 0.150)), e))
        if i % 5 == 0:
            fl.append(((c[0] * 1.06, c[1] * 1.06, c[2] + 0.05), (0.020, 0.020, 0.020), None))
    g = W.M("broomleaf", (0.42, 0.52, 0.30)), W.M("broomleaf2", (0.53, 0.60, 0.36))
    return o + [_balls(W, n + "_twigs", tw[::2], g[0], 7, 6), _balls(W, n + "_twigs2", tw[1::2], g[1], 7, 6), _balls(W, n + "_flowers", fl, m["cloth2"], 9, 6)]


def p_bakestone(m, rng, W, kit, n):
    """A round flat bread baked on hot stones, still steaming."""
    hot = W.M("hotcoal", (0.75, 0.20, 0.06), emit=(1.0, 0.25, 0.04), strength=1.3, clay=0.1)
    o = [W.ball((0, 0, 0.045), 0.165, m["rock"], scale=(1.15, 0.95, 0.30), seg=32, name=n + "_slab")]
    for i in range(11):
        a = 2 * math.pi * i / 11
        o.append(W.ball((0.205 * math.cos(a), 0.175 * math.sin(a), 0.022), rng.uniform(0.030, 0.046), hot if i % 3 == 0 else m["rock2"], scale=(1.1, 0.9, 0.75), seg=16, name=n + "_coal"))
    o.append(W.ball((0, 0, 0.112), 0.118, m["bread"], scale=(1.10, 0.98, 0.42), seg=40, name=n + "_cake"))
    for i in range(-1, 2):
        o.append(W.ball((0.045 * i, -0.004, 0.158 - 0.006 * abs(i)), 0.034, m["basketm"], scale=(0.24, 1.35, 0.16), rot=(0, 0, 0.35), seg=14, name=n + "_cut"))
    return o


def p_steam(m, rng, W, kit, n, count=9):
    """Soft wisps over something warm; the episode lets them rise."""
    d = bpy.data.materials.new("steam")
    d.use_nodes = True
    nt = d.node_tree
    b, lw, mr = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMapRange")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (1.0, 0.97, 0.92, 1), 1.0
    lw.inputs["Blend"].default_value = 0.5
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.05, 1.00, 0.15, 0.0
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], b.inputs["Alpha"])
    o = []
    for k in range(count):
        q = _balls(W, f"{n}_wisp{k:02d}", [((0, 0, 0), (0.058, 0.058, 0.080), None)], d, 32, 24)
        q.visible_shadow = False
        q["ph"], q["x"], q["y"] = k / count, rng.uniform(-0.07, 0.07), rng.uniform(-0.05, 0.05)
        o.append(q)
    return o


def _arch(a, hw, hh):
    """The outline of a cave mouth: a from 0 (right foot) to pi (left foot)."""
    w = 1 + 0.07 * math.sin(3 * a + 0.6) + 0.05 * math.sin(7 * a + 2.0)
    return hw * math.cos(a) * w, hh * max(0.0, math.sin(a)) ** 0.72 * w


def p_cavemouth(m, rng, W, kit, n, hw=0.64, hh=1.62):
    """A rock face (its front at y = 0) with a dark cave going into it."""
    na = 150
    prof = [(1.0 + 0.085 * k ** 1.32, 0.0) for k in range(46, 0, -1)] + [(1.0, 0.10), (0.985, 0.25), (0.97, 0.45), (0.94, 0.70), (0.86, 0.95), (0.70, 1.15), (0.45, 1.27), (0.12, 1.32), (0.0, 1.33)]
    vs = []
    for r, dy in prof:
        for i in range(na + 1):
            a = math.pi * i / na
            x, z = _arch(a, hw, hh)
            z = z * r - 0.02
            x = x * r * (1 + 0.30 * max(0.0, r - 1))
            q = min(1.0, max(0.0, (r - 1) / 0.35))
            b = _lump((x, 0.6 * dy, z), 1.75)
            b2 = _lump((x, dy, z), 4.2, 5.0)
            y = dy - q * (0.34 * b + 0.07 * b2) - 0.10 * (1 - q) * b2 + 0.20 * q + 0.07 * max(0.0, r - 1.6) * abs(x) * 0.25
            if r <= 1.0:
                x, z = x * (1 - 0.05 * b2), z * (1 - 0.05 * b2)
            vs.append((x, y, z))
    row = na + 1
    fs = [(j * row + i, j * row + i + 1, (j + 1) * row + i + 1, (j + 1) * row + i) for j in range(len(prof) - 1) for i in range(na)]
    o = _mesh(W, n + "_face", vs, fs, W.M("cliff", (0.62, 0.45, 0.32), rough=0.85))
    o.data.materials.append(W.M("caveblack", (0.075, 0.050, 0.045), rough=1.0, clay=0.2))
    for k, p in enumerate(o.data.polygons):
        p.material_index = 1 if k // na >= 46 else 0
    return [o]


def p_caveview(m, rng, W, kit, n, hw=0.98, hh=2.05):
    """The same cave from the inside, looking out: a dark arch round the sky (its outer edge at y = 0.45)."""
    na = 170
    prof = [(1.0, 0.45), (1.0, 0.38), (1.01, 0.20), (1.03, -0.05), (1.07, -0.35), (1.13, -0.70), (1.22, -1.05), (1.34, -1.40), (1.50, -1.80), (1.75, -2.2), (2.3, -2.6), (3.4, -2.9), (5.0, -3.0)]
    fine = []
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        fine += [(r0 + (r1 - r0) * k / 5, y0 + (y1 - y0) * k / 5) for k in range(5)]
    vs = []
    for r, y in fine + [prof[-1]]:
        for i in range(na + 1):
            x, z = _arch(math.pi * i / na, hw, hh)
            b, c = _lump((x * r * 0.9, y, z * r * 0.9), 2.3, 2.0), _lump((x * r, y, z * r), 5.5, 9.0)
            k = r * (1 - 0.13 * b - 0.03 * c + 0.10)
            vs.append((x * k, y, z * k - 0.02))
    row, nr = na + 1, len(fine) + 1
    fs = [(j * row + i, (j + 1) * row + i, (j + 1) * row + i + 1, j * row + i + 1) for j in range(nr - 1) for i in range(na)]
    o = _mesh(W, n + "_in", vs, fs, W.M("cavewall", (0.165, 0.105, 0.085), rough=0.95))
    o.visible_shadow = False
    return [o]


def p_sinai(m, rng, W, kit, n, h=3.0, r=2.3):
    """The mountain of God, far away: steep, bare, many-shouldered."""
    from mathutils import noise
    na, nr = 150, 60
    vs = []
    for j in range(nr + 1):
        u = j / nr
        for i in range(na):
            a = 2 * math.pi * i / na
            x, y = r * u * math.cos(a), r * 0.62 * u * math.sin(a)
            rid = 0.5 + 0.5 * noise.noise(Vector((1.7 * math.cos(a), 1.7 * math.sin(a), 0.35 * u + 1.3)))
            z = h * (1 - u) ** 1.25 * (0.80 + 0.42 * rid) + 0.60 * u * (1 - u) * math.sin(5 * a + 1.0) + 0.42 * _lump((x, y, 0.0), 1.5, 4.0) * (1 - u) ** 0.35 * min(1.0, 3.5 * u) + 0.10 * _lump((x, y, 0), 4.5, 1.0) * (1 - u)
            vs.append((x, y, z - 0.10))
    fs = [(j * na + i, (j + 1) * na + i, (j + 1) * na + (i + 1) % na, j * na + (i + 1) % na) for j in range(nr) for i in range(na)]
    return [_mesh(W, n + "_mt", vs, fs, W.M("sinairock", (0.60, 0.38, 0.29), rough=0.9))]


def p_windbits(m, rng, W, kit, n, count=70):
    """Long streaks of dust, twigs and pebbles that a storm drives along (the episode moves them)."""
    o, streak = [], W.M("streak", (0.90, 0.80, 0.66), rough=1.0, clay=0)
    for k in range(count):
        if k % 3:
            L = rng.uniform(0.25, 0.75)
            q = _balls(W, f"{n}_bit{k:02d}", [((0, 0, 0), (L, 0.008, rng.uniform(0.006, 0.013)), None)], streak, 12, 8)
            q.visible_shadow = False
        else:
            e = rng.uniform(0.022, 0.060)
            q = _balls(W, f"{n}_bit{k:02d}", [((0, 0, 0), (e * 1.2, e, e * 0.8), None)], m["rock"] if k % 2 else m["thorn"], 10, 7)
        q["ph"], q["v"], q["y"], q["z"], q["s"] = rng.random(), rng.uniform(1.0, 1.9), rng.uniform(0.75, 2.6), rng.uniform(0.05, 2.5), float(k % 3 == 0)
        o.append(q)
    return o


def p_tumble(m, rng, W, kit, n, count=12):
    """Boulders, each its own piece (the episode stacks, breaks and drops them)."""
    o = []
    for k in range(count):
        r = rng.uniform(0.15, 0.30)
        q = W.ball((0, 0, 0), r, W.M("cliff", (0.62, 0.45, 0.32), rough=0.85) if k % 3 else m["rock2"], scale=(rng.uniform(1.0, 1.35), 1.0, rng.uniform(0.75, 0.95)), seg=28, name=f"{n}_rk{k:02d}")
        from mathutils import noise
        for v in q.data.vertices:
            v.co *= 0.90 + 0.18 * _lump(v.co / r + Vector((k * 3.0, 0, 0)), 1.1)
        q["r"] = r
        o.append(q)
    return o


def p_lookup(m, rng, W, kit, n):
    """Two marble pillars and a hanging, for a queen who does not like to hear no."""
    o = [kit.box(n + "_floor", (0, 0.2, 0.006), (4.2, 3.0, 0.03), m["marble"], 0.01)]
    for sx in (-1, 1):
        o += [W.cone((sx * 1.15, 0.75, 1.35), 0.17, 0.15, 2.7, m["marble"], name=n + "_pillar", bevel=0.02), kit.box(n + "_foot", (sx * 1.15, 0.75, 0.09), (0.46, 0.46, 0.16), m["marble"], 0.03), W.ball((sx * 1.15, 0.75, 0.22), 0.20, m["gold"], scale=(1, 1, 0.28), name=n + "_ring")]
    vs = []
    for j in range(30):
        for i in range(140):
            x = -1.7 + 3.4 * i / 139
            vs.append((x, 1.15 + 0.06 * math.sin(20 * x) + 0.02 * math.sin(47 * x), 3.1 * j / 29))
    o.append(_mesh(W, n + "_drape", vs, [(j * 140 + i, j * 140 + i + 1, (j + 1) * 140 + i + 1, (j + 1) * 140 + i) for j in range(29) for i in range(139)], W.M("royal", (0.30, 0.07, 0.20), rough=0.9)))
    return o


# ---------------------------------------------------------------- EP32: the woman who touched his robe
def p_tassels(m, rng, W, kit, n, r=0.302):
    """A blue band and four corner tassels at the hem of a robe; hold it on "x.robe"."""
    blue, white = W.M("tasselblue", (0.16, 0.30, 0.62)), W.M("tasselwhite", (0.95, 0.93, 0.88))
    o = []
    for z, w in ((0.075, 0.030), (0.120, 0.012)):
        a = r - 0.153 * (z - w / 2) + 0.004
        b = r - 0.153 * (z + w / 2) + 0.004
        o.append(W.cone((0, 0, z), a, b, w, blue, name=n + "_band", bevel=0.003))
    for k, q in enumerate((0.62, -0.62, math.pi - 0.50, math.pi + 0.50)):         # two in front, two behind (the front is -Y)
        x, y = (r + 0.012) * math.sin(q), -(r + 0.012) * math.cos(q)
        o.append(W.ball((x, y, 0.108), 0.021, blue, seg=16, name=n + "_knot"))
        o.append(_tubes(W, n + "_thread", [((x, y, 0.100), (x + 0.017 * math.cos(2 * math.pi * i / 7) + 0.010 * math.sin(q), y + 0.017 * math.sin(2 * math.pi * i / 7) - 0.010 * math.cos(q), 0.016), 0.0072) for i in range(7)], white, 8))
        o.append(W.ball((x, y, 0.084), 1.0, blue, scale=(0.020, 0.020, 0.008), seg=14, name=n + "_wrap"))
    return o


def p_fingertip(m, rng, W, kit, n, col=(0.58, 0.38, 0.25)):
    """One finger held out from a hand, pointing to -Y."""
    return [W.ball((0, -0.072, 0.004), 1.0, W.M(n + "_skin", col), scale=(0.018, 0.052, 0.018), seg=18, name=n + "_finger")]


# ---------------------------------------------------------------- EP33: Martha's kitchen
def p_cookpot(m, rng, W, kit, n, pot=True, fire=True, food=True):
    """A round clay pot of stew on three stones over the coals; or only one of the two, for a pot that is being put on. food=False: empty."""
    hot = W.M("hotcoal", (0.75, 0.20, 0.06), emit=(1.0, 0.25, 0.04), strength=1.3, clay=0.1)
    o = [W.ball((0.19 * math.cos(a), 0.19 * math.sin(a), 0.055), 0.072, m["rock"], scale=(1.1, 1.0, 0.95), seg=20, name=n + "_stone") for a in (0.5, 2.6, 4.7)]
    o += [W.ball((rng.uniform(-0.11, 0.11), rng.uniform(-0.11, 0.11), 0.025), rng.uniform(0.026, 0.040), hot if i % 3 else m["rock2"], scale=(1.1, 0.9, 0.7), seg=14, name=n + "_coal") for i in range(12)]
    if not fire:
        for x in o:
            bpy.data.objects.remove(x, do_unlink=True)
        o = []
    if not pot:
        return o
    prof = [(0.06, 0.105), (0.150, 0.125), (0.205, 0.205), (0.212, 0.285), (0.180, 0.350), (0.168, 0.372), (0.188, 0.398), (0.176, 0.402), (0.154, 0.372), (0.166, 0.340)]
    o.append(_lathe(W, n + "_pot", prof, m["clayjar"], 44))
    if not food:
        o.append(W.cone((0, 0, 0.300), 0.170, 0.170, 0.012, W.M("potdark", (0.10, 0.045, 0.03), clay=0.1), name=n + "_bottom", bevel=0.003))
    else:
        o.append(W.cone((0, 0, 0.352), 0.163, 0.163, 0.012, W.M("stew", (0.62, 0.27, 0.10), rough=0.35, clay=0.1), name=n + "_stew", bevel=0.003))
    veg = [W.M("carrot", (0.90, 0.46, 0.14)), m["leaf"], m["linen"]]
    o += [W.ball((0.11 * math.cos(a), 0.11 * math.sin(a) * (0.6 + 0.4 * (i % 2)), 0.362), 0.026, veg[i % 3], scale=(1.2, 0.9, 0.55), seg=14, name=n + "_bit") for i, a in enumerate(0.7 + 0.9 * k for k in range(7 if food else 0))]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.212, 0, 0.312), 1.0, m["clayjar"], scale=(0.036, 0.050, 0.020), seg=16, name=n + "_ear"))
    return o


def p_worktable(m, rng, W, kit, n, L=0.92, w=0.46, h=0.44):
    """A kitchen table: a round loaf, a bowl of olives, onions, a cucumber cut in slices."""
    o = [kit.box(n + "_top", (0, 0, h - 0.025), (L, w, 0.05), m["plank"], 0.012)]
    o += [kit.box(n + "_leg", (sx * (L / 2 - 0.07), sy * (w / 2 - 0.06), (h - 0.05) / 2), (0.055, 0.055, h - 0.05), m["chestwood"], 0.01) for sx in (-1, 1) for sy in (-1, 1)]
    green, white, skin = W.M("cucumber", (0.34, 0.52, 0.24)), W.M("cucin", (0.86, 0.92, 0.70)), W.M("onion", (0.80, 0.56, 0.40))
    o.append(kit.box(n + "_board", (0.05, -0.06, h + 0.009), (0.36, 0.20, 0.018), m["chestwood"], 0.006))
    o.append(W.rod((-0.09, -0.06, h + 0.045), (0.05, -0.06, h + 0.045), 0.029, green, name=n + "_cuke"))
    o.append(W.ball((-0.09, -0.06, h + 0.045), 0.029, green, seg=16, name=n + "_cuke"))
    for i in range(4):
        o.append(W.cone((0.095 + 0.034 * i, -0.06 + 0.012 * (-1) ** i, h + 0.026), 0.028, 0.028, 0.011, white, name=n + "_slice", bevel=0.002))
    o += [W.ball((-0.34 + 0.09 * i, 0.10 + 0.03 * (i % 2), h + 0.042), 0.045, skin, scale=(1, 1, 0.92), seg=20, name=n + "_onion") for i in range(3)]
    o.append(_lathe(W, n + "_bowl", [(0.045, h), (0.085, h + 0.022), (0.100, h + 0.052), (0.092, h + 0.054), (0.070, h + 0.030), (0.001, h + 0.020)], m["clayjar"], 32))
    o[-1].location = (0.33, 0.10, 0)
    o.append(_balls(W, n + "_olive", [((0.33 + 0.055 * math.cos(a) * q, 0.10 + 0.055 * math.sin(a) * q, h + 0.042 + 0.014 * (1 - q)), (0.017, 0.017, 0.020), None) for a, q in ((0.8 * i, (0.45, 1.0)[i % 2]) for i in range(13))], W.M("olivem", (0.30, 0.32, 0.14), rough=0.4), 12, 8))
    return o


def p_knife(m, rng, W, kit, n):
    """A small kitchen knife held at its handle, the blade toward -Y."""
    return [W.rod((0, 0.05, 0), (0, -0.05, 0), 0.014, m["chestwood"], name=n + "_grip"), kit.box(n + "_blade", (0, -0.125, -0.012), (0.006, 0.15, 0.040), m["iron"], 0.002)]


def p_ladle(m, rng, W, kit, n):
    """A long wooden spoon held in the middle, its bowl down."""
    return [W.rod((0, 0, 0.13), (0, 0, -0.20), 0.013, m["chestwood"], name=n + "_stick"), W.ball((0, 0, 0.13), 0.017, m["chestwood"], seg=14, name=n + "_end"),
            W.ball((0, -0.004, -0.235), 1.0, m["chestwood"], scale=(0.044, 0.022, 0.056), seg=24, name=n + "_bowl"), W.ball((0, -0.020, -0.235), 1.0, m["plank"], scale=(0.032, 0.012, 0.042), seg=20, name=n + "_hollow")]


def p_besom(m, rng, W, kit, n):
    """A besom of twigs, held near the top; it stands on the floor 0.42 below the hand."""
    o = [W.rod((0, 0, 0.26), (0, 0, -0.20), 0.013, m["plank"], name=n + "_stick")]
    o.append(_tubes(W, n + "_twigs", [((0.012 * math.cos(a), 0.012 * math.sin(a), -0.17), (r * math.cos(a), 0.6 * r * math.sin(a), -0.40 + 0.02 * (i % 3)), 0.0055) for i, (a, r) in enumerate((2.4 * k, 0.016 + 0.0024 * k) for k in range(34))], m["straw"], 6))
    o.append(W.cone((0, 0, -0.215), 0.026, 0.026, 0.040, m["red"], name=n + "_tie", bevel=0.006))
    return o


def p_crock(m, rng, W, kit, n, r=0.15, lid=True):
    """A heavy pot with two ears and a lid: made to be put down loudly. Origin under its foot."""
    k = r / 0.15
    prof = [(0.085, 0.0), (0.100, 0.008), (0.142, 0.075), (0.150, 0.135), (0.128, 0.195), (0.118, 0.212), (0.128, 0.226), (0.118, 0.228), (0.106, 0.205)]
    o = [_lathe(W, n + "_pot", [(a * k, z * k) for a, z in prof], m["clayjar"], 44), W.cone((0, 0, 0.120 * k), 0.1525 * k, 0.1525 * k, 0.018 * k, m["sandstone"], name=n + "_ring", bevel=0.004)]
    for sx in (-1, 1):
        o.append(W.ball((sx * 0.152 * k, 0, 0.150 * k), 1.0, m["clayjar"], scale=(0.032 * k, 0.022 * k, 0.028 * k), seg=16, name=n + "_ear"))
    if lid:
        o += [W.ball((0, 0, 0.230 * k), 1.0, m["clayjar"], scale=(0.124 * k, 0.124 * k, 0.030 * k), seg=32, name=n + "_lid"), W.ball((0, 0, 0.270 * k), 0.022 * k, m["clayjar"], seg=16, name=n + "_knob")]
    return o


def p_traypile(m, rng, W, kit, n):
    """A tray with far too much on it: bowls, loaves, a jug, grapes and one egg on top. Origin under the tray."""
    o = [kit.box(n + "_tray", (0, 0, 0.012), (0.44, 0.28, 0.024), m["plank"], 0.008), kit.box(n + "_rim", (0, -0.136, 0.030), (0.44, 0.014, 0.024), m["chestwood"], 0.005)]
    z = 0.024
    for i, (r, h, c) in enumerate(((0.105, 0.050, "clayjar"), (0.098, 0.046, "sandstone"), (0.092, 0.044, "clayjar"), (0.086, 0.042, "sandstone"))):      # a stack of bowls
        q = _lathe(W, n + "_bowl", [(0.5 * r, z), (0.85 * r, z + 0.4 * h), (r, z + h), (0.93 * r, z + h), (0.45 * r, z + 0.3 * h)], m[c], 32)
        q.location = (-0.085 + 0.008 * i, 0.012 * (-1) ** i, 0)
        o.append(q)
        z += 0.030
    o += [W.ball((-0.060, 0.0, z + 0.052), 0.062, m["bread"], scale=(1.2, 1.0, 0.72), name=n + "_loaf"), W.ball((-0.045, 0.004, z + 0.128), 0.052, m["bread"], scale=(1.15, 1.0, 0.72), name=n + "_loaf"),
          W.ball((-0.036, 0.0, z + 0.192), 1.0, m["linen"], scale=(0.025, 0.025, 0.033), seg=20, name=n + "_egg")]
    j = _lathe(W, n + "_jug", [(0.045, 0.024), (0.076, 0.055), (0.082, 0.110), (0.050, 0.180), (0.040, 0.215), (0.054, 0.245), (0.044, 0.245), (0.032, 0.215)], m["clayjar"], 32)
    j.location = (0.125, 0.0, 0)
    o += [j, _balls(W, n + "_grape", [((0.045 + 0.05 * math.cos(2.4 * i) * (1 - i / 16), -0.075 + 0.035 * math.sin(2.4 * i) * (1 - i / 16), 0.042 + 0.0036 * i), (0.020,) * 3, None) for i in range(14)], m["grape"], 14, 10)]
    return o


def p_dumpling(m, rng, W, kit, n):
    """One soft dumpling with a little stew on it."""
    return [W.ball((0, 0, 0.022), 1.0, m["linen"], scale=(0.050, 0.046, 0.030), seg=28, name=n + "_dough"), W.ball((0.006, -0.006, 0.040), 1.0, W.M("stew", (0.62, 0.27, 0.10), rough=0.35, clay=0.1), scale=(0.030, 0.028, 0.016), seg=20, name=n + "_sauce")]


# ---------------------------------------------------------------- the widow's oil
POTS = {  # half profiles at height 1: up the outside, over the lip, down the inside; the number is where the inside starts
    "round": ([(0.30, 0), (0.36, 0.02), (0.50, 0.28), (0.52, 0.45), (0.42, 0.70), (0.27, 0.84), (0.25, 0.90), (0.32, 0.98), (0.32, 1.0), (0.285, 1.0), (0.215, 0.90), (0.23, 0.84), (0.38, 0.68), (0.47, 0.45), (0.45, 0.28), (0.28, 0.06)], 9),
    "tall": ([(0.12, 0), (0.14, 0.02), (0.27, 0.30), (0.31, 0.52), (0.24, 0.74), (0.135, 0.86), (0.125, 0.93), (0.175, 0.985), (0.175, 1.0), (0.145, 1.0), (0.095, 0.92), (0.105, 0.86), (0.21, 0.73), (0.275, 0.52), (0.235, 0.30), (0.10, 0.06)], 9),
    "bowl": ([(0.40, 0), (0.45, 0.04), (0.80, 0.45), (0.98, 0.85), (1.0, 1.0), (0.93, 1.0), (0.90, 0.85), (0.72, 0.45), (0.35, 0.12)], 5),
    "crock": ([(0.36, 0), (0.40, 0.03), (0.42, 0.50), (0.40, 0.85), (0.44, 0.93), (0.44, 1.0), (0.39, 1.0), (0.36, 0.88), (0.37, 0.50), (0.35, 0.08)], 6),
    "cup": ([(0.28, 0), (0.30, 0.03), (0.38, 0.50), (0.46, 1.0), (0.41, 1.0), (0.33, 0.50), (0.25, 0.08)], 4),
    "giant": ([(0.17, 0), (0.20, 0.02), (0.33, 0.35), (0.36, 0.58), (0.28, 0.82), (0.23, 0.90), (0.28, 0.97), (0.28, 1.0), (0.235, 1.0), (0.19, 0.90), (0.245, 0.81), (0.32, 0.58), (0.29, 0.35), (0.14, 0.06)], 8),
}


def _oil(W):
    return W.M("oilm", (0.96, 0.68, 0.14), rough=0.16, emit=(1.0, 0.62, 0.10), strength=0.22, clay=0.0)


def p_vessel(m, rng, W, kit, n, shape="round", h=0.40, col=(0.74, 0.42, 0.26), band=None):
    """An empty borrowed pot, open at the top, with its own oil: oil_level() fills it. Origin under its foot."""
    q, k = POTS[shape]
    body = W.M(n + "_clay", col)
    o = [_lathe(W, n + "_pot", [(r * h, z * h) for r, z in q], body, 48)]
    if shape in ("tall", "giant"):                          # two ears
        z0, z1, r0, r1 = (0.70, 0.90, 0.265, 0.13) if shape == "tall" else (0.68, 0.86, 0.335, 0.26)
        for sx in (-1, 1):
            pts = [(sx * r0 * h, 0, z0 * h), (sx * (r0 + 0.07) * h, 0, (z0 + 0.06) * h), (sx * (r1 + 0.125) * h, 0, (z1 - 0.02) * h), (sx * r1 * h, 0, z1 * h)]
            o += [W.rod(a, b, 0.026 * h ** 0.5, body, name=n + "_ear") for a, b in zip(pts, pts[1:])]
            o += [W.ball(a, 0.026 * h ** 0.5, body, seg=12, name=n + "_ear") for a in pts[1:3]]
    if band:
        out = q[:k - 1]
        z = {"round": 0.58, "tall": 0.62, "bowl": 0.70, "crock": 0.60, "cup": 0.72, "giant": 0.68}[shape]
        for (r0, a), (r1, b) in zip(out, out[1:]):
            if a <= z < b:
                r = (r0 + (r1 - r0) * (z - a) / (b - a)) * h + 0.004
                sl = (r1 - r0) / (b - a) * 0.035 * h
                o.append(_lathe(W, n + "_band", [(r - sl - 0.012, z * h - 0.035 * h), (r - sl, z * h - 0.033 * h), (r + sl, z * h + 0.033 * h), (r + sl - 0.012, z * h + 0.035 * h)], W.M(n + "_bandm", band), 48))
    top = W.ball((0, 0, 0), 1.0, _oil(W), scale=(1, 1, 1), seg=40, name=n + "_oil")
    top["h"], top["iz"], top["ir"] = h, [z for r, z in reversed(q[k:])], [r for r, z in reversed(q[k:])]
    top.scale = (0, 0, 0)
    return o + [top]


def oil_level(o, u):
    """The oil of a p_vessel stands at u: 0 empty, 1 full to just under the lip. Returns its height."""
    if u <= 0.0:
        o.scale = (0, 0, 0)
        return 0.0
    iz, ir, h = list(o["iz"]), list(o["ir"]), o["h"]
    z = iz[0] + 0.02 + (0.955 - iz[0] - 0.02) * min(1.0, u)
    r = ir[-1]
    for i in range(len(iz) - 1):
        if iz[i] <= z <= iz[i + 1]:
            r = ir[i] + (ir[i + 1] - ir[i]) * (z - iz[i]) / (iz[i + 1] - iz[i])
    o.location, o.scale = (0, 0, z * h), ((r + 0.012) * h, (r + 0.012) * h, 0.006)
    return z * h


def p_oiljar(m, rng, W, kit, n):
    """The one little jar, with a blue glazed shoulder; held on the side of its neck (the origin). Its lip is at LIP."""
    glaze = W.M("glaze", (0.10, 0.42, 0.52), rough=0.25, clay=0.2)
    prof = [(0.05, -0.20), (0.075, -0.18), (0.098, -0.10), (0.09, -0.02), (0.056, 0.05), (0.046, 0.085), (0.060, 0.115), (0.050, 0.115), (0.036, 0.085), (0.045, 0.04), (0.075, -0.03), (0.07, -0.14)]
    o = [_lathe(W, n + "_pot", prof, m["clayjar"], 40), W.ball((0, -0.062, 0.112), 0.026, m["clayjar"], scale=(0.9, 1.3, 0.55), seg=16, name=n + "_lip"),
         _lathe(W, n + "_glaze", [(0.088, -0.045), (0.0985, -0.045), (0.0935, -0.018), (0.059, 0.048), (0.050, 0.048)], glaze, 40)]
    pts = [(0, 0.05, 0.085), (0, 0.115, 0.075), (0, 0.135, 0.02), (0, 0.092, -0.045)]
    o += [W.rod(a, b, 0.014, m["clayjar"], name=n + "_handle") for a, b in zip(pts, pts[1:])] + [W.ball(a, 0.014, m["clayjar"], seg=12, name=n + "_handle") for a in pts[1:3]]
    o.append(W.ball((0, 0, 0.098), 1.0, _oil(W), scale=(0.043, 0.043, 0.004), seg=28, name=n + "_oil"))
    for q in o:
        q.location.y -= 0.075
    return o


LIP = (0.0, -0.170, 0.118)


def p_oilthread(m, rng, W, kit, n):
    """Oil on its way down: from z=0 to -1 (scale it with sz)."""
    return [W.cone((0, 0, -0.5), 0.0085, 0.013, 1.0, _oil(W), name=n + "_thread", bevel=0.0), W.ball((0, 0, 0), 0.015, _oil(W), seg=14, name=n + "_top")]


def p_oildrop(m, rng, W, kit, n):
    return [W.ball((0, 0, 0), 1.0, _oil(W), scale=(0.013, 0.013, 0.018), seg=18, name=n + "_drop")]


def p_bill(m, rng, W, kit, n, L=1.0):
    """A very long bill. It hangs from the origin and faces -Y; sz pays it out."""
    o = [kit.box(n + "_sheet", (0, 0, -L / 2), (0.21, 0.008, L), m["swaddle"], 0.0)]
    return o + [kit.box(n + "_line", (-0.02 + 0.03 * (i % 2), -0.0055, -0.055 - (L - 0.09) * i / 15), (0.12 - 0.05 * (i % 3 == 2), 0.003, 0.010), m["tabline"], 0.0) for i in range(16)] + [
        kit.box(n + "_sum", (0.078, -0.0055, -0.055 - (L - 0.09) * i / 15), (0.026, 0.003, 0.012), m["redcloth" if "redcloth" in m else "red"], 0.0) for i in range(16)]


def p_billroll(m, rng, W, kit, n):
    """What is still rolled up of it, and the stick on top."""
    return [W.rod((-0.115, -0.012, 0), (0.115, -0.012, 0), 0.026, m["swaddle"], name=n + "_roll"), W.rod((-0.145, -0.012, 0), (0.145, -0.012, 0), 0.010, m["chestwood"], name=n + "_rod")]


def p_purse(m, rng, W, kit, n):
    """A fat purse standing on its own, full of coins. Origin under it."""
    o = [W.ball((0, 0, 0.075), 0.085, m["chestwood"], scale=(1, 1, 0.92), name=n + "_bag"), W.cone((0, 0, 0.160), 0.034, 0.060, 0.045, m["chestwood"], name=n + "_neck", bevel=0.01), W.cone((0, 0, 0.142), 0.040, 0.040, 0.014, m["red"], name=n + "_tie", bevel=0.004)]
    return o + [W.cone((0.022 * math.cos(2.1 * i), 0.022 * math.sin(2.1 * i), 0.182 + 0.004 * i), 0.026, 0.026, 0.008, m["gold"], rot=(0.5 * math.cos(3 * i), 0.5 * math.sin(3 * i), 0), name=n + "_coin", bevel=0.002) for i in range(4)]


# ---------------------------------------------------------------- Peter's night: the cell, the chains, the iron gate
def _stones(W, rng, name, x0, x1, z0, z1, y, mats, bw=0.42, bh=0.225, t=0.12, hole=None):
    """A wall of big cut stones along X, a little uneven; hole = (x0, x1, z0, z1) stays open."""
    import bmesh
    rows = max(1, round((z1 - z0) / bh))
    bh = (z1 - z0) / rows
    bms = [bmesh.new() for _ in mats]
    for r in range(rows):
        x = x0 - (bw * 0.5 if r % 2 else 0.0)
        while x < x1 - 0.02:
            w = bw * rng.uniform(0.82, 1.18)
            a, b = max(x, x0), min(x + w, x1)
            c, d = z0 + r * bh, z0 + (r + 1) * bh
            x += w
            if b - a < 0.05:
                continue
            parts = [(a, b)]
            if hole and c < hole[3] - 0.02 and d > hole[2] + 0.02:
                parts = [q for q in ((a, min(b, hole[0])), (max(a, hole[1]), b)) if q[1] - q[0] > 0.03]
            for a, b in parts:
                q = bmesh.ops.create_cube(bms[rng.randrange(len(bms))], size=1.0)["verts"]
                dy = rng.uniform(-0.012, 0.012)
                for v in q:
                    v.co = Vector(((a + b) / 2 + v.co.x * (b - a - 0.012), y + dy + v.co.y * t, (c + d) / 2 + v.co.z * (bh - 0.012)))
    o = []
    for i, (bm, mat) in enumerate(zip(bms, mats)):
        me = bpy.data.meshes.new(f"{name}{i}")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        mod = ob.modifiers.new("soft", "BEVEL")
        mod.width, mod.segments = 0.014, 2
        W.smooth_obj(ob)
        o.append(ob)
    return o


def _cut(W):
    return [W.M("cut0", (0.46, 0.44, 0.46)), W.M("cut1", (0.40, 0.38, 0.41)), W.M("cut2", (0.52, 0.49, 0.49))]


def p_cell(m, rng, W, kit, n, w=3.0, d=1.75, h=1.95):
    """A prison cell, open at the front: cut stone, a barred window, iron rings in the wall. Origin: middle of the floor, back wall at d."""
    st = _cut(W)
    o = [kit.box(n + "_floor", (0, d / 2 - 0.30, 0.000), (w + 0.1, d + 0.70, 0.036), st[1], 0.01), kit.box(n + "_mortar", (0, d + 0.075, h / 2), (w, 0.06, h), W.M("mortar", (0.24, 0.23, 0.25)), 0.0)]
    o += [kit.box(n + "_flag", (-w / 2 + 0.3 + 0.6 * i + (0.12 if j % 2 else 0), -0.35 + 0.5 * j, 0.016), (0.58, 0.48, 0.014), st[(i * 2 + j) % 3], 0.006) for i in range(int(w / 0.6)) for j in range(4)]
    o += _stones(W, rng, n + "_backs", -w / 2, w / 2, 0.02, h, d, st, hole=(0.42, 0.88, 1.18, 1.62))
    for sx in (-1, 1):
        for q in _stones(W, rng, n + "_sides", -d + 0.12, 0.35, 0.02, h, 0.0, st):
            q.rotation_euler.z, q.location = math.pi / 2 * sx, (sx * (w / 2 + 0.04), 0, 0)
            if sx > 0:
                q.scale.x = -1
            o.append(q)
    sky = W.M("nightpane", (0.05, 0.08, 0.22), emit=(0.10, 0.16, 0.42), strength=0.8, clay=0)
    o.append(kit.box(n + "_pane", (0.65, d + 0.04, 1.40), (0.50, 0.02, 0.48), sky, 0.0))
    o.append(_balls(W, n + "_star", [((0.65 + a, d + 0.022, 1.40 + b), (r, 0.004, r), None) for a, b, r in ((-0.12, 0.10, 0.013), (0.10, 0.13, 0.009), (0.13, -0.05, 0.011), (-0.05, -0.11, 0.008))], m["starm"]))
    o += [W.rod((0.65 + x, d - 0.02, 1.16), (0.65 + x, d - 0.02, 1.64), 0.017, m["iron"], name=n + "_bar") for x in (-0.14, 0.0, 0.14)]
    for x in (-0.44, 0.44):                                  # the rings the chains hang from
        o += [W.ball((x, d - 0.065, 0.86), 0.040, m["iron"], scale=(1, 0.6, 1), seg=20, name=n + "_plate"), _ring(W, n + "_ring", (x, d - 0.105, 0.835), 0.036, 0.010, m["iron"], (math.pi / 2, 0, math.pi / 2))]
    return o


def _ring(W, name, at, R, r, mat, rot=(0, 0, 0), stretch=1.0, n=22, k=9):
    vs = [((R + r * math.cos(2 * math.pi * j / k)) * math.cos(2 * math.pi * i / n), stretch * (R + r * math.cos(2 * math.pi * j / k)) * math.sin(2 * math.pi * i / n), r * math.sin(2 * math.pi * j / k)) for i in range(n) for j in range(k)]
    fs = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
    o = _mesh(W, name, vs, fs, mat)
    o.location, o.rotation_euler = at, rot
    return o


def p_links(m, rng, W, kit, n, count=17):
    """A chain of loose links and the cuff on its end; chain_pose() lays it out."""
    c = W.M("chainm", (0.74, 0.74, 0.78), rough=0.35, clay=0.2)
    o = [_ring(W, f"{n}_link{i:02d}", (0, 0, 0), 0.0180, 0.0070, c, stretch=1.55, n=16, k=7) for i in range(count)]
    return o + [_lathe(W, n + "_cuff", [(0.066, -0.026), (0.079, -0.026), (0.082, 0.0), (0.079, 0.026), (0.066, 0.026)], c, 32)]


def chain_pose(links, cuff, a, b, L, fall=0.0, side=1.0, floor=0.024, hand=None):
    """Links from the ring a to the wrist b, length L, sagging; fall 0..1 lets the free end drop to the floor."""
    a, b = Vector(a), Vector(b)
    n = 60

    def hang(p, q, L):
        d = (q - p).length
        s = math.sqrt(max(0.0, 0.375 * d * max(0.0, L - d))) if d < L else 0.0
        return [p.lerp(q, i / n) - Vector((0, 0, 4 * s * (i / n) * (1 - i / n))) for i in range(n + 1)]
    pts = hang(a, b, L)
    if fall > 0:                                             # straight down the wall, and the rest in a loose heap on the floor
        drop, end = a.z - floor, []
        for i in range(n + 1):
            u = L * i / n
            if u < drop:
                end.append(a + Vector((0, -0.10 * (u / drop) ** 2, -u)))
            else:
                v = u - drop
                end.append(Vector((a.x + side * (0.62 * v + 0.05 * math.sin(16 * v)), a.y - 0.10 - 0.75 * v + 0.04 * math.sin(11 * v), floor)))
        k = fall * fall
        pts = [p.lerp(q, k) for p, q in zip(pts, end)]
    pts = [Vector((p.x, p.y, max(p.z, floor))) for p in pts]
    acc = [0.0]
    for p, q in zip(pts, pts[1:]):
        acc.append(acc[-1] + (q - p).length)

    def at(u):
        for i in range(n):
            if acc[i + 1] >= u:
                return pts[i].lerp(pts[i + 1], (u - acc[i]) / max(1e-6, acc[i + 1] - acc[i])), (pts[i + 1] - pts[i]).normalized()
        return pts[-1], (pts[-1] - pts[-2]).normalized()
    m = len(links)
    for i, o in enumerate(links):
        p, t = at(acc[-1] * (i + 0.5) / m)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = t.to_track_quat("Y", "Z") @ Euler((0, math.pi / 2 * (i % 2) + 0.3, 0)).to_quaternion()
        o.location = p
        k = acc[-1] / m / 0.0445
        o.scale = (1, max(1.0, k), 1)
    cuff.rotation_mode = "QUATERNION"
    if fall <= 0 and hand is not None:
        cuff.location, cuff.rotation_quaternion = b, hand
    else:
        q = Euler((0.25, 0.1, 0)).to_quaternion()
        cuff.location = Vector((pts[-1].x, pts[-1].y, max(pts[-1].z, floor + 0.012)))
        cuff.rotation_quaternion = hand.slerp(q, min(1.0, fall)) if hand is not None else q


def p_squad(m, rng, W, kit, n, count=4, gap=0.62):
    """A row of guards with spears, as one model each."""
    skin = [W.M(f"psk{i}", c) for i, c in enumerate([(0.60, 0.40, 0.26), (0.52, 0.34, 0.22), (0.66, 0.46, 0.31)])]
    o = []
    for i in range(count):
        parts, h = W.figure(m, W.M("mailr", (0.50, 0.29, 0.22)), skin[rng.randrange(3)], cloth=m["armor"], beard=rng.random() < 0.6, arms="staff", sash=m["chestwood"])
        x, y, _ = h["R"]
        parts += [W.rod((x, y - 0.03, 0.02), (x, y - 0.03, 1.50), 0.018, m["wood"], name="pole"), W.cone((x, y - 0.03, 1.57), 0.036, 0.002, 0.16, m["iron"], name="tip", bevel=0)]
        bpy.context.view_layer.update()
        f = _merge(W, f"{n}_fig{i}", parts)
        f.location.x = (i - (count - 1) / 2) * gap
        o.append(f)
    return o


def p_bars(m, rng, W, kit, n, w=2.3, h=1.9, count=9):
    """The front of the cell: iron bars. Origin on the floor, in the middle."""
    o = [W.rod((-w / 2 + w * i / (count - 1), 0, 0.03), (-w / 2 + w * i / (count - 1), 0, h), 0.024, m["iron"], name=n + "_bar") for i in range(count)]
    return o + [kit.box(n + "_rail", (0, 0, z), (w + 0.08, 0.055, 0.075), m["iron"], 0.012) for z in (0.05, 0.62, h - 0.04)]


def p_citygate(m, rng, W, kit, n, w=1.30, h=1.85, side=1.15, t=0.36):
    """The prison's outer wall with its gateway. Origin on the ground in the middle of the gateway."""
    st = _cut(W)
    o = []
    for sx in (-1, 1):
        x0, x1 = sorted((sx * w / 2, sx * (w / 2 + side)))
        o += [kit.box(n + "_mortar", ((x0 + x1) / 2, 0, (h + 0.5) / 2), (side - 0.04, t - 0.06, h + 0.46), W.M("mortar", (0.24, 0.23, 0.25)), 0.0)] + _stones(W, rng, n + "_pier", x0, x1, 0.02, h + 0.5, 0.0, st, t=t)
    o += [kit.box(n + "_mortar2", (0, 0, h + 0.25), (w, t - 0.06, 0.46), W.M("mortar", (0.24, 0.23, 0.25)), 0.0)] + _stones(W, rng, n + "_lintel", -w / 2, w / 2, h, h + 0.5, 0.0, st, t=t, bw=0.36)
    for i in range(6):                                       # battlements
        o.append(kit.box(n + "_tooth", (-(w / 2 + side) + 0.17 + i * (w + 2 * side - 0.34) / 5, 0, h + 0.62), (0.30, t, 0.24), st[i % 3], 0.02))
    return o


def p_gateleaf(m, rng, W, kit, n, w=0.64, h=1.80, side=1):
    """One wing of the iron gate, on its hinge (the origin); side=1 reaches to +X."""
    o = [W.rod((side * (0.02 + (w - 0.04) * i / 4), 0, 0.05), (side * (0.02 + (w - 0.04) * i / 4), 0, h), 0.022, m["iron"], name=n + "_bar") for i in range(5)]
    o += [kit.box(n + "_rail", (side * w / 2, 0, z), (w, 0.055, 0.085), m["iron"], 0.012) for z in (0.12, 0.92, h - 0.10)]
    o += [W.ball((side * (0.02 + (w - 0.04) * i / 4), -0.030, z), 0.024, m["iron"], seg=14, name=n + "_rivet") for i in range(5) for z in (0.12, 0.92, h - 0.10)]
    return o + [_ring(W, n + "_pull", (side * (w - 0.10), -0.045, 0.78), 0.055, 0.012, m["iron"], (math.pi / 2, 0, 0))]


def p_walllamp(m, rng, W, kit, n, power=7.0):
    """An oil lamp on an iron arm, on a wall that faces -Y. Origin on the wall."""
    return [kit.box(n + "_plate", (0, -0.008, 0), (0.05, 0.016, 0.14), m["iron"], 0.004), W.rod((0, 0, 0.02), (0, -0.14, 0.02), 0.010, m["iron"], name=n + "_arm")] + [_at(q, (0, -0.15, 0.035)) for q in p_oillamp(m, rng, W, kit, n)] + [_at(q, (0, -0.255, 0.060)) for q in p_flame(m, rng, W, kit, n, power=power)]


def _at(o, d):
    o.location = o.location + Vector(d)
    return o


def p_zzz(m, rng, W, kit, n):
    """Z z z, made of clay."""
    c = W.M("zzzm", (0.92, 0.94, 1.0), emit=(0.7, 0.8, 1.0), strength=0.5, clay=0.2)
    o = []
    for k, (x, z, s) in enumerate(((0.0, 0.0, 0.055), (0.085, 0.11, 0.075), (0.20, 0.25, 0.10))):
        p = [(x - s / 2, 0, z + s / 2), (x + s / 2, 0, z + s / 2), (x - s / 2, 0, z - s / 2), (x + s / 2, 0, z - s / 2)]
        o += [W.rod(a, b, 0.17 * s, c, name=n + "_z") for a, b in zip(p, p[1:])] + [W.ball(a, 0.17 * s, c, seg=12, name=n + "_z") for a in p]
    return o



# ---------------------------------------------------------------- the coin in the fish (Matthew 17)
def p_tilapia(m, rng, W, kit, n, col=(0.42, 0.58, 0.70), belly=(0.98, 0.80, 0.64), dark=(0.26, 0.40, 0.52), u=0.0):
    """A fat lake fish, half a metre long, nose towards +X. Its round mouth opens: fish_mouth()."""
    A, B, C, K = W.M(n + "_a", col, rough=0.42), W.M(n + "_b", belly, rough=0.45), W.M(n + "_c", dark, rough=0.45), W.M("lips", (0.93, 0.56, 0.46), rough=0.45)
    o = [W.ball((0, 0, 0), 0.15, A, scale=(1.45, 0.62, 1.05), name=n + "_body"), W.ball((0.012, 0, -0.042), 0.138, B, scale=(1.40, 0.625, 0.86), name=n + "_belly")]
    for x in (-0.115, -0.045, 0.025):                       # bands over the back
        q = math.sqrt(1 - (x / 0.2175) ** 2)
        o.append(W.ball((x, 0, 0.020), 0.15, C, scale=(0.085, 0.632 * q, 0.945 * q), name=n + "_band"))
    for s, r in ((1, 0.80), (-1, -0.80)):
        o.append(W.ball((-0.285, 0, s * 0.062), 0.085, C, scale=(1.20, 0.22, 0.60), rot=(0, r, 0), name=n + "_tail"))
    o += [W.ball((-0.055 + 0.052 * i, 0, 0.158 - 0.012 * abs(i - 1)), 0.036, C, scale=(1.05, 0.28, 1.25), rot=(0, -0.55, 0), name=n + "_fin") for i in range(-1, 4)]
    o.append(W.ball((-0.075, 0, -0.150), 0.048, C, scale=(1.1, 0.25, 0.8), rot=(0, 0.6, 0), name=n + "_fin"))
    for sy in (-1, 1):
        o += [W.ball((0.128, sy * 0.066, 0.046), 0.038, m["eyewhite"], seg=22, name=n + "_eyew"), W.ball((0.143, sy * 0.092, 0.049), 0.021, m["pupil"], seg=16, name=n + "_eye"),
              W.ball((0.150, sy * 0.109, 0.058), 0.006, m["spark"], seg=10, name=n + "_spk"), W.ball((0.020, sy * 0.098, -0.035), 0.055, C, scale=(1.15, 0.28, 0.62), rot=(0, 0.45, sy * 0.35), name=n + "_flip")]
    bpy.ops.mesh.primitive_torus_add(major_radius=0.052, minor_radius=0.019, major_segments=40, minor_segments=14)
    t = bpy.context.object
    t.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
    t.name, t.location = n + "_lips", (0.205, 0, -0.014)
    t.data.materials.append(K)
    W.smooth_obj(t)
    g = W.ball((0, 0, 0), 0.052, m["mouth"], scale=(1, 1, 1), seg=24, name=n + "_gape")
    g.location = (0.196, 0, -0.014)
    fish_mouth([t, g], u)
    return o + [t, g]


def fish_mouth(objs, u):
    """Open the round mouth of a p_tilapia: 0 shut, 1 a big O."""
    for o in objs:
        if "_lips" in o.name:
            o.scale = (1.0, 0.72 + 0.28 * u, 0.34 + 0.76 * u)
        elif "_gape" in o.name:
            o.scale = (0.42, 0.70 + 0.28 * u, max(0.05, 0.10 + 0.98 * u))


def p_stater(m, rng, W, kit, n, r=0.050):
    """One silver coin, standing up, its face towards the camera: a raised rim and a little palm."""
    S = W.M("silver", (0.60, 0.65, 0.73), rough=0.22, emit=(0.75, 0.85, 1.0), strength=0.10, clay=0.04)
    D_ = W.M("silver2", (0.26, 0.30, 0.38), rough=0.35, clay=0.04)
    o = [W.cone((0, 0, 0), r, r, 0.014, S, rot=(math.pi / 2, 0, 0), name=n + "_c", bevel=0.003)]
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.90, minor_radius=r * 0.10, major_segments=44, minor_segments=10)
    t = bpy.context.object
    t.data.transform(Matrix.Scale(1.5, 4, (0, 0, 1)) @ Matrix.Identity(4))
    t.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    t.name = n + "_rim"
    t.data.materials.append(S)
    W.smooth_obj(t)
    o.append(t)
    for sy in (-1, 1):
        o.append(W.rod((0, sy * 0.008, -r * 0.62), (0, sy * 0.008, r * 0.10), r * 0.075, D_, name=n + "_palm"))
        for a in (-1.25, -0.62, 0.0, 0.62, 1.25):
            o.append(W.ball((r * 0.30 * math.sin(a), sy * 0.008, r * (0.16 + 0.26 * math.cos(a))), r * 0.25, D_, scale=(0.36, 0.22, 1.0), rot=(0, a, 0), seg=14, name=n + "_palm"))
    return o


def p_taxbox(m, rng, W, kit, n):
    """The collectors' money box: a slot in the lid, two brass bands."""
    o = [kit.box(n + "_case", (0, 0, 0.095), (0.30, 0.21, 0.19), m["chestwood"], 0.014), kit.box(n + "_lid", (0, 0, 0.202), (0.325, 0.235, 0.034), m["plank"], 0.010),
         kit.box(n + "_slot", (0, 0, 0.2165), (0.130, 0.026, 0.010), m["mouth"], 0.003)]
    for sx in (-1, 1):
        o.append(kit.box(n + "_bnd", (sx * 0.095, 0, 0.100), (0.030, 0.222, 0.204), m["copper"], 0.006))
    return o + [W.cone((0, -0.112, 0.105), 0.040, 0.040, 0.014, m["gold"], rot=(math.pi / 2, 0, 0), name=n + "_seal", bevel=0.004)]


def p_fishheap(m, rng, W, kit, n, count=17, w=0.62):
    """A heap of just-caught fish."""
    out = []
    for i in range(count):
        a, q = 2.4 * i, math.sqrt(i / count)
        x, y = w * q * math.cos(a), 0.55 * w * q * math.sin(a)
        z = 0.10 + 0.40 * (1 - q) ** 1.1
        col = ((0.42, 0.58, 0.70), (0.52, 0.62, 0.52), (0.62, 0.54, 0.56))[i % 3]
        parts = p_tilapia(m, rng, W, kit, f"{n}{i % 3}", col=col, dark=tuple(0.62 * c for c in col), u=(0.9 if i % 4 == 0 else 0.25))
        e = bpy.data.objects.new(f"{n}_f{i}", None)
        bpy.context.collection.objects.link(e)
        for p in parts:
            p.parent = e
        s = rng.uniform(0.78, 0.98)
        e.location, e.rotation_euler, e.scale = (x, y, z), (rng.uniform(-0.5, 0.5), rng.uniform(-0.45, 0.35), rng.uniform(0, 6.28) if i % 4 else rng.uniform(-1.9, -1.2)), (s, s, s)
        out.append(e)
    return out


def p_cork(m, rng, W, kit, n):
    """The float of a fishing line."""
    return [W.ball((0, 0, 0.02), 0.045, W.M("corkred", (0.86, 0.24, 0.16), rough=0.45), scale=(1, 1, 1.15), name=n + "_top"), W.cone((0, 0, 0.022), 0.0465, 0.0465, 0.018, m["cloth2"], name=n + "_ring", bevel=0.004)]


# ---------------------------------------------------------------- horses and chariots (2 Kings 6)
def _tongue(W, name, at, h, lean, mat, r=1.0, ph=0.0):
    """One soft tongue of flame: it starts at `at` and points along `lean`."""
    prof = ((0.03, 0.0), (0.125, 0.05), (0.165, 0.17), (0.150, 0.33), (0.105, 0.52), (0.060, 0.72), (0.026, 0.89), (0.002, 1.0))
    f = _lathe(W, name, [(q * r * (0.75 + 0.25 * h), z * h) for q, z in prof], mat, 16)
    for v in f.data.vertices:
        u = v.co.z / h
        v.co.x += 0.10 * h * math.sin(4.4 * u + ph) * u
    f.location, f.rotation_euler = at, Vector(lean).to_track_quat("Z", "Y").to_euler()
    return f


def _sweep(W, name, pts, r, mat, n=12):
    """One smooth round cord along a line of points."""
    pts, vs = [Vector(p) for p in pts], []
    k = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]).normalized()
        u = d.cross(Vector((0.13, 0.21, 1.0))).normalized()
        v = d.cross(u)
        vs += [tuple(p + r * (math.cos(2 * math.pi * j / n) * u + math.sin(2 * math.pi * j / n) * v)) for j in range(n)]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    return _mesh(W, name, vs, fs + [tuple(reversed(range(n))), tuple((k - 1) * n + j for j in range(n))], mat)


def _fires(W):
    return W.M("fireclay", (0.75, 0.10, 0.005), emit=(1.0, 0.155, 0.004), strength=0.62, clay=0.15), W.M("firegold", (0.80, 0.34, 0.02), emit=(1.0, 0.42, 0.02), strength=0.95, clay=0.05)


def _horse(m, W, n, coat, mane, hoof, fire=False, legs=(0, 0, 0, 0), nod=0.0, plume=None, band=None):
    """The pieces of a horse facing -Y, about 1.35 tall, by group: body, neck, leg0..3, tail (each group's own pivot in PIV)."""
    b = lambda at, r, mt, q, **k: W.ball(at, r, mt, name=n + "_" + q, **k)    # noqa: E731
    g = dict(body=[b((0, 0.02, 0.745), 0.215, coat, "body", scale=(0.90, 1.72, 0.95)), b((0, -0.255, 0.765), 0.195, coat, "chest", scale=(0.95, 1.0, 1.05)), b((0, 0.275, 0.775), 0.205, coat, "rump", scale=(0.95, 1.0, 1.0))])
    if band:
        g["body"] += [b((0, -0.265, 0.770), 0.200, band, "breast", scale=(0.965, 1.0, 0.30)), b((0, 0.02, 0.750), 0.2165, band, "girth", scale=(0.925, 0.22, 0.985))]
    nk = [_lathe(W, n + "_neckr", [(0.001, -0.06), (0.150, -0.02), (0.158, 0.08), (0.140, 0.20), (0.122, 0.32), (0.112, 0.40), (0.001, 0.42)], coat, 28), b((0, -0.505, 1.150), 0.122, coat, "poll"), b((0, -0.565, 1.175), 0.120, coat, "head", scale=(0.90, 1.12, 1.0)), W.rod((0, -0.58, 1.165), (0, -0.735, 1.060), 0.088, coat, name=n + "_nosebone"),
          b((0, -0.750, 1.050), 0.095, coat, "muzzle", scale=(0.98, 1.02, 0.88))]
    nk[0].matrix_basis = Matrix.Translation((0, -0.285, 0.80)) @ Vector((0, -0.52, 0.85)).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for sx in (-1, 1):
        nk += [b((sx * 0.090, -0.622, 1.200), 0.029, m["pupil"], "eye", scale=(0.60, 0.95, 1.1), seg=18), b((sx * 0.106, -0.634, 1.212), 0.0070, m["spark"], "spk", seg=10), b((sx * 0.034, -0.838, 1.066), 0.012, m["pupil"], "nostril", scale=(0.9, 0.5, 1.2), seg=12),
               b((sx * 0.056, -0.500, 1.310), 0.036, coat, "ear", scale=(0.72, 0.55, 1.75), seg=18)]
        if band:
            nk.append(W.rod((sx * 0.090, -0.715, 1.085), (sx * 0.108, -0.560, 1.160), 0.011, band, name=n + "_rein"))
    if fire:
        nk += [_tongue(W, n + "_flm", (0, -0.290 - 0.042 * i, 0.95 + 0.066 * i), 0.36 + 0.02 * (i % 2), (0.10 * (-1) ** i, 0.75, 0.75), mane, 0.62, i) for i in range(6)]
        tl = [_tongue(W, n + "_flm", (0.02 * k, 0.44, 0.84), 0.60 - 0.08 * abs(k), (0.12 * k, 1.0, 0.20 - 0.25 * abs(k)), mane, 0.80, k) for k in (-1, 0, 1)]
    else:
        nk += [b((0, -0.232 - 0.045 * i, 0.945 + 0.062 * i), 0.058, mane, "mane", scale=(0.62, 1.0, 1.15), seg=16) for i in range(6)] + [b((0, -0.565, 1.300), 0.046, mane, "forelock", scale=(0.8, 1.2, 0.8), seg=16)]
        tl = [W.rod((0, 0.455, 0.86), (0, 0.560, 0.70), 0.034, mane, name=n + "_tail"), b((0, 0.580, 0.560), 0.060, mane, "tailtip", scale=(0.80, 0.80, 2.5), seg=18)]
    if plume:
        nk += [b((0, -0.510 + 0.018 * i, 1.330 + 0.050 * i), 0.034 + 0.005 * i, plume, "plume", scale=(0.7, 0.8, 1.2), seg=16) for i in range(4)]
    g["neck"], g["tail"] = nk, tl
    for i, (sx, y) in enumerate(((-1, -0.245), (1, -0.245), (-1, 0.285), (1, 0.285))):
        x = sx * 0.112
        g[f"leg{i}"] = [_lathe(W, n + "_thigh", [(0.001, -0.62), (0.052, -0.62), (0.050, -0.46), (0.054, -0.36), (0.058, -0.30), (0.068, -0.20), (0.086, -0.08), (0.098, 0.04), (0.090, 0.10), (0.001, 0.13)], coat, 24), W.cone((x, y - 0.008, 0.050), 0.074, 0.054, 0.10, hoof, name=n + "_hoof", bevel=0.012)]
        g[f"leg{i}"][0].location = (x, y, 0.68)
        if fire:
            g[f"leg{i}"].append(_tongue(W, n + "_flm", (x, y + 0.03, 0.10), 0.26, (0, 0.8, 0.7), mane, 0.50, i))
    return g


HORSE = dict(neck=(0, -0.26, 0.82), tail=(0, 0.43, 0.84), leg0=(-0.112, -0.245, 0.68), leg1=(0.112, -0.245, 0.68), leg2=(-0.112, 0.285, 0.68), leg3=(0.112, 0.285, 0.68))
COATS = dict(bay=((0.42, 0.22, 0.12), (0.12, 0.08, 0.06), (0.16, 0.12, 0.10)), grey=((0.62, 0.60, 0.58), (0.86, 0.84, 0.80), (0.24, 0.22, 0.22)), black=((0.17, 0.14, 0.14), (0.08, 0.07, 0.07), (0.30, 0.27, 0.25)))


def _coat(W, coat):
    return [W.M(f"horse_{coat}{i}", c, rough=0.6) for i, c in enumerate(COATS[coat])]


def _turn(objs, at, R):
    """Turn finished pieces round a point (for a pose that is baked in)."""
    q = Matrix.Translation(at) @ R.to_4x4() @ Matrix.Translation(-Vector(at))
    for o in objs:
        o.matrix_basis = q @ o.matrix_basis


def p_horse(m, rng, W, kit, n, coat="bay", fire=False, war=True):
    """A horse that can run, nod and rear: horse_pose(). fire=True: all of it fire."""
    if fire:
        a, g = _fires(W)
        G = _horse(m, W, n, a, g, g, fire=True)
    else:
        G = _horse(m, W, n, *_coat(W, coat), plume=m["red"] if war else None, band=m["red"] if war else None)
    return G.pop("body") + [_pivot(f"{n}_{k}", HORSE[k], q) for k, q in G.items()]


def horse_pose(root, t, run=0.0, nod=0.0, rear=0.0, ph=0.0):
    """run 0..1: how hard it gallops on the spot; rear: how far the front legs fold up (the root itself is tipped by the episode)."""
    S = math.sin
    for o in root.children:
        if o.type != "EMPTY":
            continue
        k = o.name.split(".")[0].rsplit("_", 1)[1]
        w = 2 * math.pi * 2.4 * t + ph
        if k == "neck":
            o.rotation_euler = (nod + 0.05 * S(t * 1.7 + ph) + 0.10 * run * S(w), 0.04 * S(t * 1.1 + ph), 0.10 * S(t * 0.8 + ph))
        elif k == "tail":
            o.rotation_euler = (0.10 * S(t * 2.0 + ph) + 0.25 * run, 0, 0.25 * S(t * 2.7 + ph))
        else:
            i = int(k[-1])
            o.rotation_euler = (0.75 * run * S(w + (0, 0.7, math.pi, math.pi + 0.7)[i]) + (rear * (-1.15 + 0.35 * S(t * 7 + i * 2.6)) if i < 2 else 0.0), 0, 0)


def _chariot(m, W, kit, n, wood, trim, metal, fire=False):
    """A two-wheeled chariot behind a horse at the origin: its floor at z = 0.44, y about 1.05."""
    N, vs, r0 = 40, [], 0.335
    o = [kit.box(n + "_floor", (0, 1.06, 0.425), (0.62, 0.52, 0.05), wood, 0.012), W.rod((0, 0.90, 0.44), (0, -0.10, 0.60), 0.026, wood, name=n + "_pole"), W.rod((-0.44, 1.10, 0.345), (0.44, 1.10, 0.345), 0.026, metal, name=n + "_axle"), W.rod((-0.24, -0.10, 0.62), (0.24, -0.10, 0.62), 0.024, metal, name=n + "_yoke")]
    top = lambda a: 0.99 - 0.30 * (1 - max(0.0, math.cos(a))) ** 1.3    # noqa: E731
    A = [-1.95 + 3.90 * i / N for i in range(N + 1)]
    for rr in (r0, r0 - 0.028):
        for z in (0.0, 1.0):
            vs += [(rr * math.sin(a), 1.07 - 0.95 * rr * math.cos(a), 0.44 + (top(a) - 0.44) * z) for a in A]
    k, fs = N + 1, []
    for i in range(N):
        a, b_, c, d = i, k + i, 2 * k + i, 3 * k + i
        fs += [(a, a + 1, b_ + 1, b_), (c, d, d + 1, c + 1), (b_, b_ + 1, d + 1, d), (a, c, c + 1, a + 1)]
    fs += [(0, k, 3 * k, 2 * k), (N, 2 * k + N, 3 * k + N, k + N)]
    o.append(_mesh(W, n + "_tub", vs, fs, wood))
    rim = [(r0 * math.sin(a), 1.07 - 0.95 * r0 * math.cos(a), top(a) + 0.004) for a in A]
    o.append(_sweep(W, n + "_rim", rim, 0.021, trim))
    band = [((r0 + 0.004) * math.sin(a), 1.07 - 0.95 * (r0 + 0.004) * math.cos(a), 0.62) for a in A]
    o.append(_sweep(W, n + "_bnd", band, 0.017, trim))
    for sx in (-1, 1):
        x = sx * 0.415
        bpy.ops.mesh.primitive_torus_add(major_radius=0.305, minor_radius=0.034, major_segments=44, minor_segments=12)
        t = bpy.context.object
        t.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y"))
        t.name, t.location = n + "_wheel", (x, 1.10, 0.345)
        t.data.materials.append(trim if fire else wood)
        W.smooth_obj(t)
        o += [t, W.ball((x, 1.10, 0.345), 0.062, metal, scale=(0.75, 1, 1), seg=20, name=n + "_hub"),
              _tubes(W, n + "_spoke", [((x, 1.10, 0.345), (x, 1.10 + 0.30 * math.cos(math.pi * i / 4 + 0.2), 0.345 + 0.30 * math.sin(math.pi * i / 4 + 0.2)), 0.018) for i in range(8)], metal)]
    return o


def p_chariot(m, rng, W, kit, n, fire=False):
    """Its two wheels turn (roll_wheels)."""
    o = _chariot_parts(m, W, kit, n, fire)
    wh = {sx: [q for q in o if any(k in q.name for k in ("_wheel", "_hub", "_spoke")) and (q.name.count("_wheel") + q.name.count("_hub")) and q.location.x * sx > 0] for sx in (-1, 1)}
    sp = [q for q in o if "_spoke" in q.name]
    wh[-1].append(sp[0]); wh[1].append(sp[1])     # noqa: E702
    rest = [q for q in o if q not in wh[-1] and q not in wh[1]]
    return rest + [_pivot(f"{n}_roll{'LR'[sx > 0]}", (sx * 0.415, 1.10, 0.345), q) for sx, q in wh.items()]


def roll_wheels(root, dist):
    for o in root.children:
        if "_roll" in o.name:
            o.rotation_euler.x = dist / 0.335


def _chariot_parts(m, W, kit, n, fire=False):
    if not fire:
        return _chariot(m, W, kit, n, W.M("warwood", (0.46, 0.16, 0.13)), m["armor"], m["copper"])
    a, g = _fires(W)
    o = _chariot(m, W, kit, n, a, g, g, fire=True)
    o += [_tongue(W, n + "_flm", (x, 1.10 + y, 0.46), h, (x * 0.4, 0.45, 1), g, 1.0, x * 9) for x, y, h in ((0, 0.05, 0.85), (-0.16, 0.12, 0.62), (0.17, 0.10, 0.66))]
    return o + [_tongue(W, n + "_flm", (sx * 0.415, 1.10 + 0.31 * math.cos(q), 0.345 + 0.31 * math.sin(q)), 0.30, (0, 0.8 + math.cos(q), 0.3 + math.sin(q)), g, 0.50, q) for sx in (-1, 1) for q in (0.2, 1.1, 2.0)]


def _team(m, rng, W, kit, n, fire, pose=0, coat="bay", skin=None):
    """A horse in mid-stride, its chariot, and (for the king of Syria's men) a driver: one mesh."""
    if fire:
        a, g = _fires(W)
        G = _horse(m, W, n, a, g, g, fire=True)
    else:
        G = _horse(m, W, n, *_coat(W, coat), plume=m["red"], band=m["red"])
    for i, q in enumerate(((0.55, -0.50, -0.45, 0.60), (-0.95, -0.35, 0.35, 0.10), (0.0, 0.0, 0.0, 0.0))[pose]):
        _turn(G[f"leg{i}"], HORSE[f"leg{i}"], Euler((q, 0, 0)).to_matrix())
    _turn(G["neck"], HORSE["neck"], Euler(((-0.10, 0.14, 0.05)[pose], 0, 0.12 * (pose - 1))).to_matrix())
    parts = [x for q in G.values() for x in q] + _chariot_parts(m, W, kit, n + "c", fire)
    if not fire:
        f, h = W.figure(m, W.M("mailr", (0.50, 0.29, 0.22)), skin, cloth=m["armor"], beard=True, arms="staff", sash=m["chestwood"])
        x, y, _ = h["R"]
        f += [W.rod((x, y - 0.03, 0.10), (x, y - 0.03, 1.50), 0.018, m["wood"], name="pole"), W.cone((x, y - 0.03, 1.57), 0.036, 0.002, 0.16, m["iron"], name="tip", bevel=0)]
        bpy.context.view_layer.update()
        for z in f:
            z.matrix_basis = Matrix.Translation((0, 1.10, 0.45)) @ Matrix.Scale(0.92, 4) @ z.matrix_basis
    bpy.context.view_layer.update()
    return _merge(W, n, parts + (f if not fire else []))


def p_warteam(m, rng, W, kit, n, pose=2, coat="bay"):
    return [_team(m, rng, W, kit, n + "_team", False, pose, coat, W.M("psk0", (0.60, 0.40, 0.26)))]


def _ridge(x, y):
    """The mountain behind the city: a broad green shoulder with terraces, highest a little left of the middle."""
    k = min(1.0, max(0.0, (y - 1.95) / 1.75))
    k = k * k * (3 - 2 * k)
    return 3.05 * k * (0.86 + 0.16 * math.cos(1.05 * x + 0.35) - 0.018 * x * x) + 0.055 * math.sin(3.1 * x + 1.0) * k


def p_ridge(m, rng, W, kit, n):
    nx, ny = 150, 60
    vs = [(-5.2 + 10.4 * i / nx, 1.80 + 2.45 * j / ny, _ridge(-5.2 + 10.4 * i / nx, 1.80 + 2.45 * j / ny) + 0.05 * _lump((-5.2 + 10.4 * i / nx, 2.4 * j / ny, 0), 2.2, 3.0) - 0.05) for j in range(ny + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    o = [_mesh(W, n + "_mt", vs, fs, m["grass2"])]
    for i in range(16):
        x, y = rng.uniform(-3.4, 3.4), rng.uniform(2.35, 3.3)
        o.append(W.ball((x, y, _ridge(x, y) + 0.02), rng.uniform(0.06, 0.15), m["stone"] if "stone" in m else m["wall2"], scale=(1.3, 1, 0.75), seg=20, name=n + "_rockt"))
    return o


def p_firehost(m, rng, W, kit, n, s=0.47):
    """Horses and chariots of fire all over the mountain, row over row (one model each for two strides, used again and again)."""
    base = [_team(m, rng, W, kit, f"{n}_base{i}", True, i) for i in (0, 1)]
    out = []
    for r, (y, k) in enumerate(((2.36, 4), (2.62, 4), (2.86, 5), (3.12, 5), (3.40, 5), (3.74, 6))):
        sd = -1 if r % 2 else 1
        for i in range(k):
            x = (i - (k - 1) / 2) * 1.22 + 0.36 * (r % 3) - 0.30 + rng.uniform(-0.07, 0.07)
            b = base[(i + r) % 2]
            o = b if not b.get("used") else bpy.data.objects.new(f"{n}_t{r}{i}", b.data)
            if o is not b:
                bpy.context.collection.objects.link(o)
            b["used"] = 1
            rz = sd * (1.22 + rng.uniform(-0.12, 0.12))
            d = Vector((math.sin(rz), -math.cos(rz)))
            f, q = _ridge(x + 0.12 * d.x, y + 0.12 * d.y), _ridge(x - 0.50 * d.x, y - 0.50 * d.y)
            o.location, o.rotation_euler, o.scale = (x, y, (0.8 * f + 0.2 * q) + 0.012), (-math.atan2(f - q, 0.62), 0, rz), (s,) * 3
            o["ph"], o["z0"], o["row"], o["s0"] = rng.random(), o.location.z, r, s
            out.append(o)
    return out


def host_pose(root, t, u):
    """The mountain fills up from its foot to its top: u 0..1. After that everything breathes like flames."""
    for o in root.children:
        k = min(1.0, max(0.0, u * 1.9 - 0.12 * o["row"] - 0.30 * o["ph"]))
        k = k * k * (3 - 2 * k)
        q = o["s0"] * (k + 0.12 * math.sin(math.pi * k))
        o.scale = (max(1e-4, q), max(1e-4, q), max(1e-4, q * (1 + 0.030 * math.sin(t * 9 + 40 * o["ph"]))))
        o.location.z = o["z0"] + 0.014 * abs(math.sin(t * 5.5 + 20 * o["ph"])) * k
        o.hide_render = k < 0.01


def p_plan(m, rng, W, kit, n):
    """The secret plan: a table with a map, little clay soldiers, and an arrow."""
    h = 0.52
    o = [kit.box(n + "_top", (0, 0, h - 0.025), (1.05, 0.62, 0.05), m["plank"], 0.012)] + [kit.box(n + "_leg", (sx * 0.45, sy * 0.24, (h - 0.05) / 2), (0.06, 0.06, h - 0.05), m["chestwood"], 0.01) for sx in (-1, 1) for sy in (-1, 1)]
    o += [kit.box(n + "_map", (0, 0, h + 0.006), (0.86, 0.48, 0.012), W.M("parch", (0.90, 0.80, 0.58)), 0.004)]
    ink, red = W.M("inkm", (0.28, 0.18, 0.12)), m["red"]
    o.append(_tubes(W, n + "_road", [((-0.34 + 0.07 * i, -0.02 + 0.05 * math.sin(i * 0.9), h + 0.013), (-0.34 + 0.07 * (i + 1) - 0.022, -0.02 + 0.05 * math.sin((i + 0.7) * 0.9), h + 0.013), 0.0055) for i in range(9)], ink, 8))
    for x, y in ((0.31, 0.06), (0.25, 0.10), (0.36, 0.12)):
        o.append(kit.box(n + "_town", (x, y, h + 0.035), (0.05, 0.05, 0.05), m["wall"], 0.006))
    for i, (x, y) in enumerate(((-0.34, 0.10), (-0.27, 0.13), (-0.30, 0.04), (-0.21, 0.06), (-0.37, 0.01))):
        o += [W.cone((x, y, h + 0.042), 0.022, 0.012, 0.060, red, name=n + "_pawn", bevel=0.003), W.ball((x, y, h + 0.082), 0.017, m["armor"], seg=14, name=n + "_pawn")]
    return o


def p_warlord(m, rng, W, kit, n, w=2.9, d=2.0, h=1.95, cols=((0.44, 0.20, 0.17), (0.72, 0.52, 0.32)), rug=(0.40, 0.16, 0.22), key=""):
    """Inside the king of Syria's tent: striped cloth walls, two poles, a carpet."""
    c = [W.M("tentA" + key, cols[0], rough=0.9), W.M("tentB" + key, cols[1], rough=0.9)]
    o = [kit.box(n + "_carpet", (0, 0, 0.006), (w - 0.4, d - 0.3, 0.022), W.M("carpet" + key, rug), 0.006), kit.box(n + "_lining", (0, d / 2 + 0.05, h * 0.38), (w, 0.02, h * 0.76), c[0], 0.0)]
    N = 14
    for i in range(N):
        x0, x1 = -w / 2 + w * i / N, -w / 2 + w * (i + 1) / N
        z = lambda x: h - 0.42 * abs(x) / (w / 2)     # noqa: E731
        y = d / 2
        o.append(_mesh(W, n + "_back", [(x0, y + 0.03 * (i % 2), 0), (x1, y + 0.03 * (i % 2), 0), (x1, y + 0.03 * (i % 2), z(x1)), (x0, y + 0.03 * (i % 2), z(x0))], [(0, 1, 2, 3)], c[i % 2]))
        o.append(_mesh(W, n + "_top", [(x0, y + 0.04, z(x0)), (x1, y + 0.04, z(x1)), (x1, -d / 2, z(x1) + 0.14), (x0, -d / 2, z(x0) + 0.14)], [(0, 1, 2, 3)], c[i % 2]))
    for sx in (-1, 1):
        o += [W.rod((sx * (w / 2 - 0.22), 0.55, 0), (sx * (w / 2 - 0.22), 0.55, h - 0.30), 0.030, m["wood"], name=n + "_polet"), W.ball((sx * (w / 2 - 0.22), 0.55, h - 0.28), 0.045, m["gold"], seg=18, name=n + "_knob")]
    return o


def p_royalsword(m, rng, W, kit, n):
    """A king's shiny sword, held upright by the grip. It never gets used."""
    st = W.M("steelk", (0.78, 0.80, 0.84), rough=0.25)
    return [kit.box(n + "_blade", (0, 0, 0.40), (0.062, 0.020, 0.56), st, 0.008), W.cone((0, 0, 0.725), 0.032, 0.002, 0.10, st, name=n + "_tip", bevel=0.0), W.rod((0, 0, -0.09), (0, 0, 0.10), 0.022, m["red"], name=n + "_grip"),
            W.rod((-0.105, 0, 0.110), (0.105, 0, 0.110), 0.022, m["gold"], name=n + "_guard"), W.ball((0, 0, -0.11), 0.034, m["gold"], seg=20, name=n + "_pommel")]


def p_loaf(m, rng, W, kit, n, r=0.095):
    return [W.ball((0, 0, 0), r, m["bread"], scale=(1.30, 0.95, 0.72), name=n + "_loaf")] + [W.ball((dx, -0.012, 0.050), 0.030, W.M("crust", (0.90, 0.70, 0.42)), scale=(0.35, 1.7, 0.5), rot=(0, 0, 0.35), name=n + "_cut", seg=14) for dx in (-0.055, 0.0, 0.055)]


def p_helmet(m, rng, W, kit, n):
    """A soldier's round helmet with a red crest, for a head (its origin is the middle of the head)."""
    o = [_lathe(W, n + "_dome", [(0.001, 0.222), (0.075, 0.214), (0.140, 0.175), (0.186, 0.105), (0.206, 0.020), (0.214, -0.010), (0.232, -0.022), (0.232, -0.040), (0.208, -0.038), (0.196, 0.010), (0.176, 0.095), (0.120, 0.170), (0.001, 0.205)], m["armor"], 40)]
    o += [W.ball((0, -0.155 + 0.052 * i, 0.150 + 0.078 * math.sin(math.pi * (0.15 + 0.80 * i / 6))), 0.044, m["red"], scale=(0.45, 1.0, 1.15), seg=16, name=n + "_crest") for i in range(7)]
    return o


# ---------------------------------------------------------------- Gideon (Judges 7)
FOLK = [(0.36, 0.42, 0.56), (0.66, 0.36, 0.30), (0.48, 0.52, 0.36), (0.72, 0.56, 0.34), (0.42, 0.32, 0.46), (0.34, 0.50, 0.52)]
CLOTHS = [(0.90, 0.85, 0.74), (0.82, 0.66, 0.46), (0.88, 0.78, 0.62)]


def _folk(m, W, n, i, spear=False, dark=False, arms="down"):
    """One little person as one mesh (six kinds)."""
    skin = [W.M(f"psk{k}", c) for k, c in enumerate([(0.60, 0.40, 0.26), (0.52, 0.34, 0.22), (0.66, 0.46, 0.31)])]
    if dark:
        robe, cloth = W.M(f"mid{i % 3}", ((0.30, 0.13, 0.15), (0.22, 0.19, 0.28), (0.36, 0.22, 0.12))[i % 3]), W.M(f"midc{i % 2}", ((0.72, 0.20, 0.14), (0.80, 0.58, 0.22))[i % 2])
    else:
        robe, cloth = W.M(f"prb{i % 6}", FOLK[i % 6]), W.M(f"pcl{i % 3}", CLOTHS[i % 3])
    parts, h = W.figure(m, robe, skin[(i * 2) % 3], cloth=cloth, beard=i % 2 == 0, arms="staff" if spear else arms)
    if spear:
        x, y, _ = h["R"]
        parts += [W.rod((x, y - 0.03, 0.02), (x, y - 0.03, 1.50), 0.018, m["wood"], name="pole"), W.cone((x, y - 0.03, 1.57), 0.036, 0.002, 0.16, m["iron"], name="tip", bevel=0)]
    bpy.context.view_layer.update()
    return _merge(W, n, parts)


def _again(b, name):
    """The object itself the first time, after that another one with the same mesh."""
    if not b.get("used"):
        b["used"] = 1
        return b
    o = bpy.data.objects.new(name, b.data)
    bpy.context.collection.objects.link(o)
    return o


def _up(x, y):
    return max(0.0, _ridge(x, y))


def p_crowd(m, rng, W, kit, n, rows=((0.55, 7), (1.02, 8), (1.49, 8), (1.96, 9), (2.40, 9), (2.82, 9), (3.22, 9)), s=0.80, gap=0.50):
    """Gideon's thirty-two thousand, row over row up the hillside. crowd_pose() cheers them and sends most of them home."""
    base = [_folk(m, W, f"{n}_base{i}", i, spear=i in (1, 4)) for i in range(6)]
    out, j = [], 0
    for r, (y, k) in enumerate(rows):
        for i in range(k):
            x = (i - (k - 1) / 2) * gap + 0.22 * (r % 2) - 0.11 + rng.uniform(-0.04, 0.04)
            o = _again(base[(i * 5 + r * 2) % 6], f"{n}_t{r}{i}")
            o.location, o.rotation_euler, o.scale = (x, y, _up(x, y)), (0, 0, rng.uniform(-0.15, 0.15)), (s,) * 3
            o["x0"], o["y0"], o["rz0"], o["ph"], o["q"] = x, y, o.rotation_euler.z, rng.random(), ((j * 37) % 100) / 100
            out.append(o)
            j += 1
    return out


def crowd_pose(root, t, leave=0.0, cheer=0.0, share=0.69):
    """leave 0..1: that share of them hurries off to both sides; cheer 0..1: hopping."""
    for o in root.children:
        x, y, ph = o["x0"], o["y0"], o["ph"]
        z, rz = 0.10 * cheer * abs(math.sin(t * 8.0 + 6 * ph)), o["rz0"]
        if leave > 0 and o["q"] < share:
            u = max(0.0, leave * 1.35 - 0.35 * ph)
            sd = 1 if x + 0.3 * (ph - 0.5) > 0 else -1
            x += sd * 5.2 * u * u * (1.6 - 0.6 * min(1, u))
            if u > 0.02:
                rz, z = sd * PI_2 * min(1.0, u * 8), 0.07 * abs(math.sin(t * 14 + 6 * ph))
        o.location, o.rotation_euler.z = (x, y, _up(x, y) + z), rz
        o.hide_render = abs(x) > 4.6


def p_herd(m, rng, W, kit, n):
    """Camels, and behind them more camels."""
    base = [_merge(W, f"{n}_base{i}", p_camel(m, rng, W, kit, f"{n}{i}", blanket=c)) for i, c in enumerate(((0.62, 0.16, 0.14), (0.20, 0.36, 0.40), (0.42, 0.24, 0.44)))]
    out = []
    for r, (y, k) in enumerate(((0.55, 3), (1.45, 4), (2.40, 5), (3.05, 6), (3.65, 6))):
        for i in range(k):
            x = (i - (k - 1) / 2) * 0.86 + 0.40 * (r % 2) - 0.18
            o = _again(base[(i + r) % 3], f"{n}_t{r}{i}")
            o.location, o.rotation_euler, o.scale = (x, y, _up(x, y)), (0, 0, rng.uniform(-0.40, 0.40)), (0.86,) * 3
            o["rz0"], o["ph"], o["z0"], o["row"], o["s0"] = o.rotation_euler.z, rng.random(), o.location.z, r, 0.86
            out.append(o)
    return out


def herd_pose(root, t, u=1.0):
    """They look about; u 0..1 lets them step in, row after row."""
    for o in root.children:
        ph = o["ph"]
        k = min(1.0, max(0.0, u * 2.0 - 0.20 * o["row"] - 0.2 * ph))
        k = k * k * (3 - 2 * k)
        o.rotation_euler = (0.045 * math.sin(t * 1.6 + 6 * ph), 0, o["rz0"] + 0.16 * math.sin(t * 0.9 + 9 * ph))
        o.scale = (max(1e-4, o["s0"] * (k + 0.10 * math.sin(math.pi * k))),) * 3
        o.hide_render = k < 0.01


def p_camp(m, rng, W, kit, n, s=0.62):
    """The camp of Midian: tents without end, camels, little men. camp_pose() makes them run."""
    tents = [_merge(W, f"{n}_tent{i}", p_tent(m, rng, W, kit, f"{n}t{i}", cloth=c)) for i, c in enumerate(("cloth2", "red", "linen"))]
    men = [_folk(m, W, f"{n}_man{i}", i, dark=True) for i in range(4)]
    cam = _merge(W, n + "_camel", p_camel(m, rng, W, kit, n + "c"))
    out = []
    for r, (y, k) in enumerate(((0.25, 3), (0.80, 4), (1.35, 5), (1.90, 5), (2.35, 6), (2.80, 6))):
        for i in range(k):
            x = (i - (k - 1) / 2) * 0.98 + 0.42 * (r % 2) - 0.20 + rng.uniform(-0.08, 0.08)
            o = _again(tents[(i * 2 + r) % 3], f"{n}_tt{r}{i}")
            q = s * rng.uniform(0.92, 1.12)
            o.location, o.rotation_euler, o.scale = (x, y + rng.uniform(-0.05, 0.05), _up(x, y) - 0.02), (0, 0, rng.uniform(-0.3, 0.3)), (q,) * 3
            o["kind"], o["ph"], o["x0"], o["y0"], o["rz0"], o["s0"] = "tent", rng.random(), x, o.location.y, o.rotation_euler.z, q
            out.append(o)
            for d in (0.49,) if i < k - 1 else ():
                cm = (i + r) % 3 == 1
                b = _again(cam if cm else men[(i + 2 * r) % 4], f"{n}_x{r}{i}")
                q = s * (0.52 if cm else 0.62)
                b.location, b.rotation_euler, b.scale = (x + d, y - 0.12, _up(x + d, y - 0.12)), (0, 0, rng.uniform(-0.7, 0.7)), (q,) * 3
                b["kind"], b["ph"], b["x0"], b["y0"], b["rz0"], b["s0"] = "one", rng.random(), x + d, y - 0.12, b.rotation_euler.z, q
                out.append(b)
    return out


def camp_pose(root, t, run=0.0, shake=0.0):
    """run 0..1: every man and every camel off to the sides; shake: the tents tremble."""
    for o in root.children:
        ph = o["ph"]
        if o["kind"] == "tent":
            o.rotation_euler = (0.05 * shake * math.sin(t * 31 + 9 * ph), 0.07 * shake * math.sin(t * 27 + 5 * ph), o["rz0"])
            continue
        x, y, rz, z = o["x0"], o["y0"], o["rz0"], 0.05 * shake * abs(math.sin(t * 16 + 6 * ph)) * (run <= 0)
        if run > 0:
            u = max(0.0, run * 1.3 - 0.3 * ph)
            sd = 1 if x + 0.4 * (ph - 0.5) > 0 else -1
            x += sd * 5.0 * u
            y += 0.16 * math.sin(9 * u + 6 * ph)
            if u > 0.01:
                rz, z = sd * PI_2, 0.08 * abs(math.sin(t * 15 + 6 * ph))
        o.location, o.rotation_euler.z = (x, y, _up(x, y) + z), rz
        o.hide_render = abs(x) > 4.6


def p_hilllights(m, rng, W, kit, n, s=0.40):
    """Three hundred lights on the hills (as many as you can see): little men with their torches up. host_pose() lights them."""
    base = []
    for i in range(3):
        f = _folk(m, W, f"{n}_m{i}", i * 2 + 1)
        fl = [W.rod((0.27, -0.02, 0.80), (0.27, -0.02, 1.42), 0.022, m["plank"], name=n + "_stick"), _tongue(W, n + "_fl", (0.27, -0.02, 1.38), 0.42, (0, 0, 1), W.M("bigflame2", (1.0, 0.62, 0.06), emit=(1.0, 0.50, 0.03), strength=2.6, clay=0), 0.8, i)]
        bpy.context.view_layer.update()
        base.append(_merge(W, f"{n}_base{i}", [f] + fl))
    out = []
    for r, (y, k) in enumerate(((2.55, 8), (2.78, 9), (3.00, 9), (3.22, 10), (3.44, 10), (3.70, 11))):
        for i in range(k):
            x = (i - (k - 1) / 2) * 0.54 + 0.26 * (r % 2) + rng.uniform(-0.07, 0.07)
            o = _again(base[(i + r) % 3], f"{n}_t{r}{i}")
            o.location, o.rotation_euler, o.scale = (x, y, _up(x, y) - 0.01), (0, 0, rng.uniform(-0.3, 0.3)), (s,) * 3
            o["ph"], o["z0"], o["row"], o["s0"] = rng.random(), o.location.z, r, s
            out.append(o)
    return out


def p_shards(m, rng, W, kit, n, r=0.15, count=22, col=(0.74, 0.42, 0.26)):
    """The pieces of a clay jar in the moment it breaks: shards_pose(root, u)."""
    c, out = W.M(n + "_clay", col), []
    for i in range(count):
        a, b = 2.39996 * i, math.asin(1 - 2 * (i + 0.5) / count)
        d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
        w = rng.uniform(0.045, 0.075)
        k = rng.randrange(3, 6)
        pts = [(w * rng.uniform(0.7, 1.15) * math.cos(2 * math.pi * j / k + 0.3), w * rng.uniform(0.7, 1.15) * math.sin(2 * math.pi * j / k + 0.3)) for j in range(k)]
        vs = [(x, y, z - 1.6 * (x * x + y * y)) for z in (0.010, -0.010) for x, y in pts]
        o = _mesh(W, n + "_sh", vs, [tuple(range(k)), tuple(k + j for j in reversed(range(k)))] + [(j, k + j, k + (j + 1) % k, (j + 1) % k) for j in range(k)], c)
        for p in o.data.polygons:
            p.use_smooth = False
        o["d"], o["sp"], o["sn"] = tuple(d), rng.uniform(0.7, 1.5), rng.uniform(-9, 9)
        out.append(o)
    return out


def shards_pose(root, u, r=0.13):
    for o in root.children:
        d = Vector(o["d"])
        q = r + 0.75 * o["sp"] * u
        o.location = (d.x * q, d.y * q, d.z * q * 0.9 + 0.35 * u - 1.35 * u * u)
        o.rotation_euler = (d.to_track_quat("Z", "Y").to_euler().x + o["sn"] * u, d.to_track_quat("Z", "Y").to_euler().y, o["sn"] * 0.7 * u)


def p_runtent(m, rng, W, kit, n):
    """A tent that somebody is still inside of, running: two bare feet under the hem."""
    sk = W.M("psk0", (0.60, 0.40, 0.26))
    o = p_tent(m, rng, W, kit, n)
    for q in o:
        q.location.z += 0.36
    for i, sx in enumerate((-1, 1)):
        o.append(_pivot(f"{n}_leg{i}", (sx * 0.13, 0, 0.46), [W.rod((sx * 0.13, 0, 0.05), (sx * 0.13, 0, 0.48), 0.042, sk, name=n + "_shank"), W.ball((sx * 0.13, -0.045, 0.040), 0.058, sk, scale=(0.85, 1.5, 0.68), name=n + "_foot")]))
    return o


def runtent_pose(root, t, k=1.0):
    for o in root.children:
        if o.type == "EMPTY":
            o.rotation_euler.x = 0.75 * k * math.sin(2 * math.pi * 3.2 * t + (math.pi if o.name.split(".")[0].endswith("1") else 0))
        else:
            o.rotation_euler.y = 0.07 * k * math.sin(2 * math.pi * 3.2 * t)


FISHCOL = ((0.42, 0.58, 0.70), (0.52, 0.62, 0.52), (0.62, 0.54, 0.56))


def _tilapia(m, rng, W, kit, n, i, u=0.25, col=None):
    """One lake fish under its own empty."""
    col = col or FISHCOL[i % 3]
    e = bpy.data.objects.new(f"{n}_f{i:02d}", None)
    bpy.context.collection.objects.link(e)
    for q in p_tilapia(m, rng, W, kit, f"{n}{i % 3}", col=col, dark=tuple(0.62 * c for c in col), u=u):
        q.parent = e
    return e


def _lattice(W, name, f, nu, nv, mat, r=0.0055, k=4):
    """A net over any surface f(u, v), u once around (0..1), v from the rope (0) to the end (1): two families of slanting cords."""
    segs = []
    for sg in (1, -1):
        for i in range(nu):
            q = [f((i + sg * 0.5 * j / k) / nu, min(1.0, j / k / nv)) for j in range(nv * k + 1)]
            segs += [(a, b, r) for a, b in zip(q, q[1:]) if (Vector(a) - Vector(b)).length > 1e-4]
    return _tubes(W, name, segs, mat, 6)


def p_fishnet(m, rng, W, kit, n, count=13):
    """A net hanging from its rope: the origin is the hand that holds it. net_pose(root, u): 0 a limp empty rag, 1 bursting with fish."""
    c = W.M("cord", (0.80, 0.68, 0.46), rough=0.9)

    def f(u, v):
        a = 2 * math.pi * u
        z = -0.06 - 0.62 * v
        r = 0.035 + 0.300 * math.sin(math.pi * min(1.0, v * 0.97)) ** 0.62 * (0.55 + 0.45 * v)
        r *= 1 + 0.05 * math.sin(3 * a + 5 * v)
        return (r * math.cos(a), 0.88 * r * math.sin(a), z)
    bag = _grp(n + "_bag", [_lattice(W, n + "_cords", f, 15, 9, c)])
    rope = _tubes(W, n + "_rope", [((0, 0, 0.04), (0, 0, -0.075), 0.016)], c, 10)
    out = [bag, rope, W.ball((0, 0, -0.07), 0.034, c, scale=(1, 1, 0.8), seg=20, name=n + "_tie")]
    for i in range(count):
        e = _tilapia(m, rng, W, kit, n, i, u=0.9 if i % 3 == 0 else 0.25)
        a, q = 2.4 * i, math.sqrt(((i * 7) % count + 0.4) / count)
        z = -0.59 + 0.42 * (i / count)
        w = 0.150 * q
        e.location, e.rotation_euler, e.scale = (w * math.cos(a), w * math.sin(a), z), (rng.uniform(-0.4, 0.4), rng.uniform(-1.1, 0.7), a + rng.uniform(-0.6, 0.6)), (0.50,) * 3
        e["home"] = tuple(e.location)
        out.append(e)
    return out


def net_pose(root, u, t=0.0):
    fs = sorted((o for o in root.children if "_f" in o.name and o.type == "EMPTY"), key=lambda o: o.name)
    bag = next(o for o in root.children if o.name.split(".")[0].endswith("_bag"))
    k = 0.40 + 0.60 * u
    bag.scale = (k, k, 1.10 - 0.10 * u)
    for i, o in enumerate(fs):
        on = max(0.0, min(1.0, u * len(fs) * 1.02 - i))
        x, y, z = o["home"]
        o.location = (x * k, y * k, z)
        o.rotation_euler.x = 0.35 * math.sin(9 * t + 2.1 * i) * on
        o.scale = (0.50 * on + 1e-4,) * 3
        for q in o.children:
            q.hide_render = q.hide_viewport = on <= 0.02 or root.hide_render


def p_catch(m, rng, W, kit, n, count=21, w=0.58):
    """The net on the beach, bulging with fish, the rope thrown to one side."""
    c = W.M("cord", (0.80, 0.68, 0.46), rough=0.9)
    out = p_fishheap(m, rng, W, kit, n, count, w)

    def f(u, v):
        a = 2 * math.pi * u
        h = 0.5 * math.pi * v
        g = 1 + 0.06 * math.sin(5 * a) + 0.04 * math.sin(3 * a + 2)
        return ((w + 0.17) * g * math.cos(a) * math.cos(h) ** 0.62, (0.55 * w + 0.19) * g * math.sin(a) * math.cos(h) ** 0.62, 0.015 + (0.62 + 0.03 * math.sin(4 * a)) * math.sin(h) ** 0.9)
    out.append(_lattice(W, n + "_cords", f, 30, 11, c, 0.0058))
    pts = [(0.62 + 0.07 * i + 0.03 * math.sin(i * 1.3), -0.30 - 0.06 * math.sin(i * 0.8), 0.022) for i in range(9)]
    out.append(_tubes(W, n + "_rope", [(a, b, 0.016) for a, b in zip(pts, pts[1:])], c, 10))
    return out


def p_beachfire(m, rng, W, kit, n):
    """A small fire of coals between stones, a flat stone over it with three browned fish."""
    hot = W.M("hotcoal", (0.75, 0.20, 0.06), emit=(1.0, 0.25, 0.04), strength=1.3, clay=0.1)
    o = []
    for i in range(12):
        a = 2 * math.pi * i / 12
        o.append(W.ball((0.36 * math.cos(a), 0.27 * math.sin(a), 0.045), rng.uniform(0.062, 0.085), m["rock"] if i % 2 else m["rock2"], scale=(1.15, 0.95, 0.80), rot=(0, 0, a), seg=22, name=n + "_ring"))
    for i in range(22):
        a, q = 2.4 * i, math.sqrt(i / 22)
        o.append(W.ball((0.25 * q * math.cos(a), 0.17 * q * math.sin(a), 0.030), rng.uniform(0.024, 0.040), hot if i % 5 else m["pitch"], scale=(1.1, 0.9, 0.8), seg=14, name=n + "_coal"))
    o.append(W.ball((0, 0.01, 0.152), 0.25, m["rock"], scale=(1.12, 0.80, 0.13), seg=40, name=n + "_slab"))
    for x, y in ((-0.17, -0.11), (0.17, -0.11), (-0.16, 0.13), (0.16, 0.13)):
        o.append(W.ball((x, y, 0.075), 0.055, m["rock2"], scale=(1, 1, 1.1), seg=18, name=n + "_leg"))
    d = bpy.data.lights.new(n + "_light", "POINT")
    d.energy, d.color, d.shadow_soft_size = 7.0, (1.0, 0.46, 0.16), 0.12
    L = bpy.data.objects.new(n + "_light", d)
    L.location = (0, -0.30, 0.16)
    bpy.context.collection.objects.link(L)
    o.append(L)
    for i, (x, y, a) in enumerate(((-0.135, -0.02, 1.25), (0.005, 0.0, 1.50), (0.145, -0.01, 1.80))):
        e = _tilapia(m, rng, W, kit, n + "k", i, u=0.15, col=(0.80, 0.50, 0.22))
        e.location, e.rotation_euler, e.scale = (x, y, 0.225), (math.pi / 2 - 0.10, 0, a - math.pi / 2 * 0), (0.52,) * 3
        e["home"] = tuple(e.location)
        o.append(e)
    return o


def p_breadstone(m, rng, W, kit, n):
    """Warm flat loaves on a stone beside the fire."""
    o = [W.ball((0, 0, 0.035), 0.20, m["rock2"], scale=(1.25, 0.90, 0.24), seg=36, name=n + "_slab")]
    for x, y, z, a in ((-0.095, 0.02, 0.105, 0.3), (0.095, 0.03, 0.105, -0.4), (0.0, -0.055, 0.108, 1.2), (0.005, 0.02, 0.178, 0.1)):
        o.append(_grp(n + "_l", p_loaf(m, rng, W, kit, n), (x, y, z), a, 0.84))
    return o


def p_school(m, rng, W, kit, n, count=11, w=0.62):
    """A crowd of fish looking out of the water, all on one side. school_pose(root, t, u)."""
    out = []
    for i in range(count):
        e = _tilapia(m, rng, W, kit, n, i, u=0.75 if i % 2 else 0.2)
        a, q = 2.4 * i, math.sqrt((i + 0.3) / count)
        e.location, e.scale = (w * q * math.cos(a), 0.62 * w * q * math.sin(a), 0), (rng.uniform(0.62, 0.80),) * 3
        e.rotation_euler = (0, -0.85 + rng.uniform(-0.12, 0.12), -math.pi / 2 + rng.uniform(-0.45, 0.45))
        e["ph"] = rng.uniform(0, 6.28)
        out.append(e)
    return out


def school_pose(root, t, u):
    for i, o in enumerate(root.children):
        k = max(0.0, min(1.0, u * 1.6 - 0.6 * (i % 5) / 5))
        o.location.z = -0.34 + 0.40 * k * k * (3 - 2 * k) + 0.022 * math.sin(4.2 * t + o["ph"]) * k


def p_rollstone(m, rng, W, kit, n, r=0.62):
    """The round stone of a tomb, standing on its edge."""
    o = W.cone((0, 0, r), r, r, 0.17, m["rock"], rot=(math.pi / 2, 0, 0), name=n + "_disc", bevel=0.035)
    return [o] + [W.cone((0, -0.090, r), r * q, r * q, 0.012, m["rock2"], rot=(math.pi / 2, 0, 0), name=n + "_cut", bevel=0.004) for q in (0.20,)]


# ---------------------------------------------------------------- Naaman (2 Kings 5)
def p_plate(m, rng, W, kit, n):
    """A general's bronze breastplate with leather strips below, worn over a robe; origin at the wearer's feet."""
    b, lt = W.M("bronzeg", (0.80, 0.56, 0.24), rough=0.32), W.M("strap", (0.42, 0.15, 0.10))
    prof = [(0.258, 0.395), (0.276, 0.400), (0.276, 0.425), (0.262, 0.440), (0.252, 0.520), (0.262, 0.640), (0.262, 0.730), (0.240, 0.800), (0.200, 0.865), (0.160, 0.905), (0.140, 0.905), (0.170, 0.845), (0.210, 0.780), (0.225, 0.640), (0.225, 0.500), (0.240, 0.395)]
    o = [_lathe(W, n + "_shell", prof, b, 56)]
    for i in range(15):
        a = 2 * math.pi * i / 15
        q = kit.box(n + "_strap", (0.268 * math.sin(a), -0.268 * math.cos(a), 0.315), (0.082, 0.022, 0.190), lt, 0.010)
        q.rotation_euler = (-0.12 * math.cos(a), -0.12 * math.sin(a), a)
        o += [q, W.ball((0.283 * math.sin(a), -0.283 * math.cos(a), 0.245), 0.014, b, seg=12, name=n + "_stud")]
    o += [W.ball((0, -0.262, 0.690), 0.052, m["gold"], scale=(1, 0.35, 1), seg=24, name=n + "_sun")]
    o += [W.rod((0.062 * math.cos(a), -0.262, 0.690 + 0.062 * math.sin(a)), (0.098 * math.cos(a), -0.258, 0.690 + 0.098 * math.sin(a)), 0.009, m["gold"], name=n + "_ray") for a in [i * math.pi / 5 for i in range(10)]]
    o += [W.cone((0, 0, 0.548), 0.262, 0.262, 0.050, lt, name=n + "_belt", bevel=0.012), W.ball((0, -0.262, 0.548), 0.034, m["gold"], scale=(1.2, 0.4, 1), seg=20, name=n + "_buckle")]
    return o


SORES = [("head", (-0.74, -0.62, 0.40), 0.040), ("head", (0.66, -0.70, -0.26), 0.052), ("head", (-0.78, -0.55, -0.42), 0.036), ("head", (0.32, -0.80, 0.64), 0.030),
         ("L", (-0.25, -0.95, -0.12), 0.036), ("L", (-0.80, -0.60, -0.20), 0.046), ("L", (0.10, -0.98, -0.30), 0.032), ("R", (0.30, -0.93, -0.15), 0.044), ("R", (0.75, -0.66, -0.26), 0.036), ("R", (-0.20, -0.96, -0.31), 0.034)]


def p_sores(m, rng, W, kit, n):
    """Pale, dry patches of skin (a disease, but nothing nasty). `wear_sores` puts them on somebody."""
    s, o = W.M("sorek", (0.93, 0.74, 0.66)), []
    for i, (w, d, r) in enumerate(SORES):
        q = W.ball((0, 0, 0), r, s, scale=(1.15, 0.9, 0.22), seg=24, name=f"{n}_p{i:02d}")
        o.append(q)
    return o


def wear_sores(root, actor, W, bare=True):
    """Fix the patches to the head and the bare arms of a person; returns them, so that the episode can shrink them."""
    q = sorted((o for o in root.children if "_p" in o.name), key=lambda o: o.name)
    for o, (w, d, r) in zip(q, SORES):
        if w == "head":
            v = Vector(d).normalized()
            o.parent, o.location, up = actor["head"], Vector((0, 0, 0.13)) + v * 0.166, v
        else:
            v = Vector((d[0], d[1], 0)).normalized()
            o.parent, o.location, up = actor["sh"][w], Vector((v.x * 0.056, v.y * 0.056, d[2])), v
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.rotation_mode, o.rotation_quaternion = "QUATERNION", up.to_track_quat("Z", "Y")
        o["s"] = tuple(o.scale)
    if bare:
        for k in ("L", "R"):
            sk = actor["hands"][k].data.materials[0]
            for a in actor["sh"][k].children:
                if a.name.endswith("_arm") or "_arm" in a.name:
                    a.data.materials.clear()
                    a.data.materials.append(sk)
            c = W.ball((0, 0, -0.030), 0.082, actor["robe"].data.materials[0], scale=(1, 1, 1.05), seg=28, name=root.name + "_sleeve")
            c.parent = actor["sh"][k]
    return q


def p_jordan(m, rng, W, kit, n, L=9.6, w=2.3):
    """The muddy Jordan, lying along X; origin in the middle of the water, whose top is at z = 0.030."""
    mud, wat, lt = W.M("jmud", (0.36, 0.25, 0.16)), W.M("jwater", (0.52, 0.41, 0.26), rough=0.30), W.M("jfoam", (0.70, 0.59, 0.42))
    blobs, t = [], []
    for sy in (-1, 1):
        for i in range(34):
            x = -L / 2 + L * i / 33
            blobs.append(((x, sy * (w / 2 + 0.05 + 0.06 * math.sin(i * 1.7)), 0.004), (rng.uniform(0.17, 0.27), rng.uniform(0.11, 0.19), rng.uniform(0.030, 0.052)), None))
    for i in range(20):
        x, y, l = rng.uniform(-L / 2 + 0.6, L / 2 - 0.6), rng.uniform(-w / 2 + 0.22, w / 2 - 0.22), rng.uniform(0.08, 0.22)
        t.append(((x - l, y, 0.028), (x + l, y + 0.02, 0.028), 0.007))
    return [kit.box(n + "_water", (0, 0, 0.010), (L, w, 0.040), wat, 0.012), _balls(W, n + "_bank", blobs, mud, 24, 14), _tubes(W, n + "_ripple", t, lt)]


def p_mudsplash(m, rng, W, kit, n):
    """A crown of muddy water."""
    a = lambda i, k: 2 * math.pi * i / k  # noqa: E731
    wat, lt = W.M("jwater", (0.52, 0.41, 0.26), rough=0.30), W.M("jfoam", (0.70, 0.59, 0.42))
    return [_balls(W, n + "_crown", [((0.40 * math.cos(a(i, 13)), 0.27 * math.sin(a(i, 13)), 0.08), (0.075, 0.065, rng.uniform(0.13, 0.22)), (0.5 * math.sin(a(i, 13)) * -1, 0.5 * math.cos(a(i, 13)), 0)) for i in range(13)], wat, 20, 14),
            _balls(W, n + "_foam", [((0.50 * math.cos(a(i, 18) + 0.2), 0.34 * math.sin(a(i, 18) + 0.2), 0.015), (0.10, 0.08, 0.045), None) for i in range(18)], lt, 18, 12),
            _balls(W, n + "_drops", [((0.60 * math.cos(a(i, 15)), 0.40 * math.sin(a(i, 15)), rng.uniform(0.25, 0.52)), (0.030, 0.030, 0.042), None) for i in range(15)], wat, 14, 10)]


def p_mudring(m, rng, W, kit, n, r=0.30):
    """Two rings of muddy foam round something standing in the water."""
    o = []
    for q, t in ((r, 0.022), (r * 1.55, 0.014)):
        bpy.ops.mesh.primitive_torus_add(major_radius=q, minor_radius=t, major_segments=64, minor_segments=14)
        x = bpy.context.object
        x.name, x.scale = n + "_foam", (1.0, 0.85, 0.45)
        W.smooth_obj(x)
        x.data.materials.append(W.M("jfoam", (0.70, 0.59, 0.42)))
        o.append(x)
    return o


def p_frog(m, rng, W, kit, n):
    """A small green frog, sitting, about 0.17 tall, looking to -Y."""
    g, y, k = W.M("frogg", (0.36, 0.54, 0.22)), W.M("frogb", (0.80, 0.80, 0.50)), m["pupil"]
    o = [W.ball((0, 0.030, 0.062), 0.075, g, scale=(1.05, 1.25, 0.85), rot=(0.45, 0, 0), name=n + "_body"), W.ball((0, -0.045, 0.105), 0.064, g, scale=(1.20, 1.0, 0.70), name=n + "_head"), W.ball((0, -0.058, 0.066), 0.052, y, scale=(1.1, 0.8, 0.85), name=n + "_throat")]
    for sx in (-1, 1):
        o += [W.ball((sx * 0.045, -0.050, 0.150), 0.028, g, name=n + "_lid"), W.ball((sx * 0.047, -0.070, 0.154), 0.019, W.M("froge", (0.96, 0.90, 0.62), rough=0.3), name=n + "_eye", seg=20), W.ball((sx * 0.048, -0.086, 0.154), 0.0095, k, scale=(1.4, 0.6, 1), name=n + "_pup", seg=16),
              W.ball((sx * 0.082, 0.055, 0.040), 0.044, g, scale=(0.75, 1.35, 0.85), name=n + "_thigh"), W.rod((sx * 0.052, -0.035, 0.070), (sx * 0.070, -0.075, 0.012), 0.014, g, name=n + "_leg"),
              W.ball((sx * 0.074, -0.090, 0.010), 0.022, g, scale=(1.2, 1.3, 0.45), name=n + "_foot"), W.ball((sx * 0.100, 0.000, 0.010), 0.026, g, scale=(1.0, 1.7, 0.45), name=n + "_foot")]
    o.append(_tubes(W, n + "_mouth", [((-0.058 + 0.0145 * i, -0.100 - 0.0085 * math.sin(math.pi * i / 8), 0.094 - 0.006 * math.sin(math.pi * i / 8)), (-0.058 + 0.0145 * (i + 1), -0.100 - 0.0085 * math.sin(math.pi * (i + 1) / 8), 0.094 - 0.006 * math.sin(math.pi * (i + 1) / 8)), 0.0032) for i in range(8)], W.M("frogm", (0.20, 0.30, 0.12))))
    return o


def p_boulder(m, rng, W, kit, n, r=0.62):
    """A big grey rock, for a strong man to lift; origin at its middle."""
    g = W.M("boulder", (0.55, 0.51, 0.46))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=r)
    o = bpy.context.object
    o.name = n + "_rock"
    ph = [rng.uniform(0, 6) for _ in range(6)]
    for v in o.data.vertices:
        d = v.co.normalized()
        q = 1 + 0.07 * math.sin(3.1 * d.x + ph[0]) * math.sin(2.7 * d.z + ph[1]) + 0.05 * math.sin(5.3 * d.y + ph[2]) + 0.03 * math.sin(8.7 * d.x + ph[3]) * math.sin(7.9 * d.z + ph[4])
        v.co = Vector((d.x * 1.12, d.y * 0.95, d.z * 0.88)) * r * q
    W.smooth_obj(o)
    o.data.materials.append(g)
    return [o, _balls(W, n + "_moss", [((0.35 * r, -0.70 * r, 0.42 * r), (0.16 * r, 0.10 * r, 0.10 * r), None), ((-0.55 * r, -0.62 * r, -0.10 * r), (0.12 * r, 0.09 * r, 0.10 * r), None)], m["olive"], 20, 14)]


def p_towel(m, rng, W, kit, n):
    """A folded towel with a red stripe and a scrubbing brush on top; origin under its middle."""
    c = W.M("towel", (0.94, 0.90, 0.80))
    o = [kit.box(n + "_fold", (0, 0, 0.022 + 0.040 * i), (0.30 - 0.012 * i, 0.20, 0.040), c, 0.018) for i in range(3)]
    return o + [kit.box(n + "_stripe", (0.075, 0, 0.0635), (0.030, 0.206, 0.128), m["red"], 0.010), kit.box(n + "_brush", (-0.03, 0, 0.148), (0.15, 0.062, 0.030), m["wood"], 0.012), kit.box(n + "_hair", (-0.03, 0, 0.176), (0.135, 0.050, 0.030), W.M("bristle", (0.86, 0.74, 0.50)), 0.006)]


def p_fume(m, rng, W, kit, n, count=8):
    """Little clay puffs of steam; the episode blows them out of somebody's ears."""
    c, o = W.M("fume", (0.97, 0.95, 0.92)), []
    for k in range(count):
        q = _balls(W, f"{n}_wisp{k:02d}", [((0, 0, 0), (0.060, 0.055, 0.055), None), ((0.045, 0.010, 0.022), (0.042, 0.040, 0.040), None), ((-0.035, -0.010, 0.030), (0.038, 0.036, 0.036), None)], c, 20, 14)
        q["ph"], q["x"], q["y"] = k / count, rng.uniform(-0.10, 0.10), rng.uniform(-0.12, 0.12)
        o.append(q)
    return o


# ---------------------------------------------------------------- the burning bush (Exodus 3)
def _lick(W, name, h, w, mat, ph, k=1.0):
    """One slim tongue of flame standing on its tip, with a bend in it; origin at the foot."""
    prof = [(0.001, 0.0), (0.30, 0.05), (0.62, 0.13), (0.88, 0.24), (1.0, 0.35), (0.92, 0.47), (0.70, 0.60), (0.44, 0.73), (0.22, 0.86), (0.08, 0.95), (0.002, 1.0)]
    f = _lathe(W, name, [(r * w * k, z * h * k) for r, z in prof], mat, 24)
    for v in f.data.vertices:
        u = v.co.z / h
        v.co.x += 0.16 * h * math.sin(3.6 * u + ph) * u
        v.co.y = v.co.y * 0.72 + 0.07 * h * math.sin(3.1 * u + ph + 1.3) * u
    return f


def p_burnbush(m, rng, W, kit, n, count=1150, flames=30):
    """A thorn bush full of green leaves, with flames licking out between them; `burn_pose` makes them dance and the leaves stay as they are."""
    o, st, lv = [], [], {0: [], 1: [], 2: []}
    for i in range(8):
        a = 2 * math.pi * i / 8 + rng.uniform(-0.25, 0.25)
        p, d = Vector((0.04 * math.cos(a), 0.04 * math.sin(a), -0.02)), Vector((0.13 * math.cos(a), 0.11 * math.sin(a), 0.27))
        for k in range(3):
            q = p + d * 0.80
            st.append(((p.x, p.y, p.z), (q.x, q.y, q.z), 0.034 - 0.007 * k))
            p, d = q, (d + Vector((0.05 * math.cos(a + k), 0.05 * math.sin(a + k), -0.02))) * 0.90
    o.append(_tubes(W, n + "_stem", st, m["thorn"]))
    c = Vector((0, 0, 0.70))
    P = lambda v, k: c + Vector((v.x * 0.58 * k, v.y * 0.50 * k, v.z * (0.46 if v.z > 0 else 0.34) * k))  # noqa: E731
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        a, r = i * 2.39996, math.sqrt(max(0.0, 1 - z * z))
        v = Vector((r * math.cos(a), r * math.sin(a), z))
        p = P(v, rng.uniform(0.70, 1.05) + 0.07 * math.sin(5 * a) * r)
        lv[i % 3].append(((p.x, p.y, p.z), (0.034, 0.015, 0.060), (rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0), rng.uniform(0, 3))))
    for i, col in enumerate(((0.20, 0.42, 0.13), (0.30, 0.52, 0.18), (0.42, 0.62, 0.24))):
        o.append(_balls(W, n + "_leaf", lv[i], W.M(f"bushleaf{i}", col), 12, 8))
    f0, f1 = W.M("bushfire0", (1.0, 0.27, 0.02), emit=(1.0, 0.13, 0.004), strength=0.75, clay=0.05), W.M("bushfire1", (1.0, 0.66, 0.06), emit=(1.0, 0.46, 0.02), strength=1.0, clay=0)
    for i in range(flames):
        z = 0.96 - 1.36 * (i + 0.5) / flames
        a, r = i * 2.39996 + 0.7, math.sqrt(max(0.0, 1 - z * z))
        v = Vector((r * math.cos(a), r * math.sin(a), z))
        h = 0.26 + 0.24 * max(0.0, z) + 0.07 * math.sin(i * 2.3)
        w = 0.050 + 0.060 * h
        e = bpy.data.objects.new(f"{n}_fl{i:02d}", None)
        bpy.context.collection.objects.link(e)
        e.location = P(v, 0.94)
        e["i"], e["ax"], e["ay"] = i, -0.55 * v.y * (1 - 0.6 * max(0, v.z)), 0.55 * v.x * (1 - 0.6 * max(0, v.z))
        q, u = _lick(W, n + "_out", h, w, f0, i * 1.7), _lick(W, n + "_in", h, w, f1, i * 1.7, 0.60)
        q.parent, u.parent = e, e
        u.location = (0, -0.030 if v.y < 0.2 else 0.030, 0.012)
        o.append(e)
    return o


def burn_pose(fam, t, g=1.0):
    """The flames of a burning bush at time t, g = how high."""
    for o in fam:
        if "i" not in o:
            continue
        j = o["i"]
        q = math.sin(t * (6.3 + 0.7 * (j % 5)) + j * 1.9) * 0.55 + math.sin(t * (10.7 + 0.9 * (j % 3)) + j * 0.7) * 0.45
        o.scale = (1 - 0.08 * q, 1 - 0.08 * q, max(1e-3, g * (1 + 0.24 * q)))
        o.rotation_euler = (o["ax"] + 0.08 * math.sin(t * 5.1 + j), o["ay"] + 0.13 * math.sin(t * (4.3 + 0.5 * (j % 4)) + j * 2.3), 0)


def p_sandals(m, rng, W, kit, n):
    """A pair of old leather sandals, toes to -Y; origin between them on the ground."""
    l, d, o = W.M("sandal", (0.56, 0.36, 0.20)), W.M("sandals", (0.34, 0.20, 0.11)), []
    for sx in (-1, 1):
        x = sx * 0.075
        o += [W.ball((x, -0.045, 0.014), 0.058, l, scale=(0.95, 1.35, 0.26), seg=28, name=n + "_sole"), W.ball((x, 0.050, 0.014), 0.050, l, scale=(0.90, 1.30, 0.29), seg=28, name=n + "_heel")]
        arc = [(x + 0.052 * math.cos(math.pi * k / 10), 0.052 * math.sin(math.pi * k / 10)) for k in range(11)]
        o.append(_tubes(W, n + "_strap", [((a[0], -0.060, 0.012 + a[1]), (b[0], -0.060, 0.012 + b[1]), 0.010) for a, b in zip(arc, arc[1:])] + [((a[0], 0.030, 0.012 + 1.15 * a[1]), (b[0], 0.030, 0.012 + 1.15 * b[1]), 0.010) for a, b in zip(arc, arc[1:])] + [((x, -0.060, 0.064), (x, 0.030, 0.071), 0.009)], d))
    return o


def p_sledge(m, rng, W, kit, n):
    """A heavy block of stone on a wooden sledge, with a rope towards +X."""
    w, r = m["wood"], W.M("ropey", (0.74, 0.60, 0.40))
    o = [kit.box(n + "_stone", (0, 0, 0.36), (0.66, 0.50, 0.46), m["sandstone"], 0.035)] + [W.rod((-0.46, y, 0.060), (0.46, y, 0.060), 0.045, w, name=n + "_run") for y in (-0.17, 0.17)] + [W.rod((x, -0.22, 0.110), (x, 0.22, 0.110), 0.030, w, name=n + "_bar") for x in (-0.28, 0.0, 0.28)]
    pts = [(0.44 + 0.62 * k, 0.0, 0.10 + 0.52 * min(1.0, k / 1.0) - 0.02 * (k % 2)) for k in range(5)]
    return o + [_tubes(W, n + "_rope", [(a, b, 0.017) for a, b in zip(pts, pts[1:])], r)]


# ---------------------------------------------------------------- the treasure hidden in a field (Matthew 13:44)
def _hoard(m, W, n, rng, at=(0, 0, 0), w=0.52, d=0.30, h=0.22, lid=True):
    """An open old chest heaped with gold."""
    x0, y0, z0 = at
    wd, br = W.M("oldchest", (0.36, 0.22, 0.12)), W.M("chestbrass", (0.66, 0.46, 0.20), rough=0.35)
    kb = _hoard.box
    o = [kb(n + "_box", (x0, y0, z0 + h / 2), (w, d, h), wd, 0.022)]
    o += [kb(n + "_iron", (x0 + sx * w * 0.36, y0 - d / 2 - 0.004, z0 + h / 2), (0.040, 0.016, h + 0.008), br, 0.006) for sx in (-1, 1)] + [kb(n + "_lock", (x0, y0 - d / 2 - 0.010, z0 + h * 0.72), (0.075, 0.022, 0.085), br, 0.010)]
    if lid:                                                 # standing open behind
        q = kb(n + "_lid", (x0, y0 + d / 2 + 0.045, z0 + h + 0.115), (w, 0.050, 0.240), wd, 0.020)
        q.rotation_euler = (-0.28, 0, 0)
        o += [q] + [kb(n + "_iron", (x0 + sx * w * 0.36, y0 + d / 2 + 0.016, z0 + h + 0.115), (0.040, 0.020, 0.235), br, 0.006) for sx in (-1, 1)]
    o.append(W.ball((x0, y0, z0 + h - 0.015), 1.0, m["gold"], scale=(w * 0.45, d * 0.42, 0.085), seg=36, name=n + "_heap"))
    co = []
    for i in range(95):
        a, r = i * 2.39996, math.sqrt((i + 0.5) / 95)
        x, y = w * 0.44 * r * math.cos(a), d * 0.41 * r * math.sin(a)
        co.append(((x0 + x, y0 + y, z0 + h - 0.010 + 0.086 * math.sqrt(max(0.0, 1 - r * r * 0.92))), (0.030, 0.030, 0.007), (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 0)))
    o.append(_balls(W, n + "_coins", co, W.M("coingold", (0.98, 0.74, 0.22), rough=0.28), 16, 8))
    gem = [W.M("gemr", (0.70, 0.08, 0.12), rough=0.15), W.M("gemg", (0.10, 0.50, 0.30), rough=0.15), W.M("gemb", (0.12, 0.26, 0.66), rough=0.15)]
    o += [W.ball((x0 + dx, y0 + dy, z0 + h + dz), 0.030, gem[k], scale=(1, 0.9, 0.85), seg=18, name=n + "_gem") for k, dx, dy, dz in ((0, -0.12, -0.075, 0.050), (1, 0.05, -0.095, 0.046), (2, 0.15, -0.040, 0.058), (0, 0.02, 0.01, 0.090))]
    cup = _lathe(W, n + "_cup", [(0.001, 0.0), (0.045, 0.002), (0.040, 0.012), (0.013, 0.022), (0.012, 0.055), (0.040, 0.075), (0.052, 0.110), (0.050, 0.140), (0.044, 0.140), (0.044, 0.112), (0.030, 0.084), (0.001, 0.078)], m["gold"], 28)
    cup.location, cup.rotation_euler = (x0 - 0.10, y0 + 0.030, z0 + h + 0.050), (0.10, -0.35, 0)
    return o + [cup]


def p_hoard(m, rng, W, kit, n, lid=True):
    _hoard.box = kit.box
    return _hoard(m, W, n, rng, lid=lid)


def p_shutchest(m, rng, W, kit, n):
    """The same chest with its lid down."""
    wd, br = W.M("oldchest", (0.36, 0.22, 0.12)), W.M("chestbrass", (0.66, 0.46, 0.20), rough=0.35)
    o = [kit.box(n + "_box", (0, 0, 0.11), (0.52, 0.30, 0.22), wd, 0.022), kit.box(n + "_lid", (0, 0, 0.255), (0.54, 0.32, 0.075), wd, 0.032)]
    return o + [kit.box(n + "_iron", (sx * 0.187, -0.004, 0.150), (0.040, 0.324, 0.290), br, 0.010) for sx in (-1, 1)] + [kit.box(n + "_lock", (0, -0.162, 0.200), (0.075, 0.022, 0.095), br, 0.010)]


def p_undercut(m, rng, W, kit, n, w=3.4, h=1.45):
    """A slice through the field: grass on top (z = 0 is the ground people stand on), brown earth with roots, stones and a worm, and the chest down in its hollow."""
    e1, e2, dk, st = W.M("earth1", (0.44, 0.29, 0.18)), W.M("earth2", (0.34, 0.215, 0.13)), W.M("earth3", (0.16, 0.10, 0.065)), m["rock"]
    o = [kit.box(n + "_turf", (0, 0.45, -0.045), (w, 1.5, 0.11), W.M("turf", (0.42, 0.50, 0.20)), 0.030), kit.box(n + "_top", (0, 0.47, -0.30), (w - 0.03, 1.45, 0.44), e1, 0.020), kit.box(n + "_low", (0, 0.47, -0.52 - (h - 0.52) / 2), (w - 0.03, 1.45, h - 0.52), e2, 0.020)]
    o.append(_balls(W, n + "_seam", [((-w / 2 + 0.05 + i * w / 44, -0.262, -0.525 + 0.018 * math.sin(i * 1.3)), (0.055, 0.020, 0.034), None) for i in range(44)], e1, 14, 9))
    o.append(_balls(W, n + "_blade", [((-w / 2 + 0.03 + i * w / 120, -0.295 + 0.03 * math.sin(i * 2.1), 0.022), (0.009, 0.007, 0.050), (0.2 * math.sin(i), 0.25 * math.sin(i * 1.7), 0)) for i in range(120)], W.M("turf2", (0.36, 0.46, 0.17)), 8, 6))
    o.append(W.ball((0, -0.262, -0.86), 1.0, dk, scale=(0.46, 0.020, 0.27), seg=48, name=n + "_hollow"))
    o.append(_balls(W, n + "_stone", [((x, -0.262, z), (r * 1.25, 0.040, r), (0, rng.uniform(-0.4, 0.4), 0)) for x, z, r in ((-1.05, -0.36, 0.070), (-0.72, -0.98, 0.095), (0.78, -0.42, 0.060), (1.10, -0.88, 0.085), (0.66, -1.20, 0.070), (-1.28, -0.80, 0.055), (-0.30, -1.30, 0.060), (1.32, -0.30, 0.050))], st, 20, 14))
    rt = [((x + 0.030 * math.sin(k * 1.4 + x * 5), -0.268, -0.09 - 0.055 * k), (x + 0.030 * math.sin((k + 1) * 1.4 + x * 5), -0.268, -0.09 - 0.055 * (k + 1)), 0.010 - 0.0016 * k) for x in (-1.30, -0.86, -0.45, 0.40, 0.98, 1.22) for k in range(5)]
    o.append(_tubes(W, n + "_root", rt, W.M("rootc", (0.70, 0.58, 0.40))))
    wm = [(0.92 + 0.030 * k, -0.272, -0.62 + 0.022 * math.sin(k * 1.1)) for k in range(9)]
    o.append(_tubes(W, n + "_worm", [(a, b, 0.016) for a, b in zip(wm, wm[1:])], W.M("wormc", (0.86, 0.52, 0.46))))
    _hoard.box = kit.box
    return o + _hoard(m, W, n + "h", rng, at=(0, -0.330, -1.06), lid=True)


def p_strawhat(m, rng, W, kit, n):
    """A wide straw hat; origin = the middle of the head that wears it."""
    s, b = W.M("strawh", (0.88, 0.70, 0.38)), W.M("hatband", (0.62, 0.20, 0.15))
    o = [_lathe(W, n + "_hat", [(0.001, 0.262), (0.080, 0.258), (0.128, 0.235), (0.158, 0.190), (0.178, 0.110), (0.200, 0.092), (0.290, 0.070), (0.340, 0.078), (0.342, 0.090), (0.292, 0.084), (0.204, 0.108), (0.186, 0.122), (0.166, 0.200), (0.134, 0.247), (0.001, 0.275)], s, 56)]
    o.append(_lathe(W, n + "_band", [(0.178, 0.108), (0.196, 0.112), (0.186, 0.150), (0.170, 0.152), (0.178, 0.108)], b, 56))
    rings = []
    for r, z in ((0.225, 0.107), (0.258, 0.099), (0.292, 0.092), (0.322, 0.094)):
        q = [(r * math.cos(2 * math.pi * i / 60), r * math.sin(2 * math.pi * i / 60), z) for i in range(61)]
        rings += [(a, c, 0.0045) for a, c in zip(q, q[1:])]
    return o + [_tubes(W, n + "_weave", rings, W.M("strawh2", (0.74, 0.55, 0.26)))]


def p_signpost(m, rng, W, kit, n, text="FOR SALE", size=0.105, col=(0.20, 0.11, 0.06)):
    """A wooden signpost with painted words on it."""
    import bpy
    w = W.M("signwood", (0.58, 0.40, 0.23))
    cu = bpy.data.curves.new(n + "_words", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = text, size, 0.004, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(str(Path(__file__).resolve().parents[2] / "assets/fonts/Lora-Bold.ttf"), check_existing=True)
    tmp = bpy.data.objects.new(n + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    me.materials.append(W.M(f"signpaint{int(col[0] * 100)}", col))
    o = bpy.data.objects.new(n + "_words", me)
    o.location, o.rotation_euler = (0, -0.0605, 0.62), (math.pi / 2, 0, 0)
    bpy.context.scene.collection.objects.link(o)
    return [o] + [W.rod((0, 0, 0), (0, 0, 0.72), 0.028, m["wood"], name=n + "_post"), kit.box(n + "_board", (0, -0.035, 0.62), (0.52, 0.040, 0.27), w, 0.018)] + [kit.box(n + "_groove", (0, -0.0565, 0.62 + z), (0.50, 0.004, 0.008), m["wood"], 0.001) for z in (-0.045, 0.045)] + [W.ball((sx * 0.20, -0.058, 0.62), 0.011, m["iron"], seg=12, name=n + "_nail") for sx in (-1, 1)]


# ---------------------------------------------------------------- the bread from the sky (Exodus 16)
def p_camptent(m, rng, W, kit, n, w=1.75, h=1.55, d=1.45, col=(0.36, 0.25, 0.19), stripe=(0.80, 0.66, 0.46), shut=False):
    """A goat-hair tent with its door towards -Y, the flaps tied back. Origin on the ground under the ridge."""
    a, b, dk = W.M(n + "_hair", col, rough=0.95), W.M(n + "_stripe", stripe, rough=0.95), W.M("tentdark", (0.13, 0.085, 0.07), rough=1.0)
    prof = lambda u, v: (u * w / 2, -d / 2 + d * v, h * (1 - abs(u)) ** 1.22 * (1 - 0.07 * math.sin(math.pi * v)) + 0.012)  # noqa: E731
    nu, nv, o = 48, 18, []
    vs = [prof(-1 + 2 * i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    fs = [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    q = _mesh(W, n + "_cover", vs, fs, a)
    q.data.materials.append(b)
    for k, f in enumerate(q.data.polygons):
        f.material_index = 1 if min(k // nv, nu - 1 - k // nv) in (5, 6, 11, 12, 13, 18) else 0
    sm = q.modifiers.new("t", "SOLIDIFY")
    sm.thickness = 0.022
    o.append(q)
    for y, f in ((d / 2 - 0.03, dk), (-d / 2 + 0.55, dk)):                       # the back wall, and the dark inside
        side = [prof(-1 + 2 * i / 30, 0.5) for i in range(31)]
        o.append(_mesh(W, n + "_back", [(x, y, 0.0) for x, _, _ in side] + [(x, y, z) for x, _, z in side], [(i, i + 1, 32 + i, 31 + i) for i in range(30)], f))
    for sx in (-1, 1):                                                          # two flaps, gathered at the knot
        vs, N, K = [], 26, 9
        for i in range(N + 1):
            z = i / N
            u = 1 - z ** (1 / 1.22)                                              # where the roof is at that height
            open_ = 0.0 if shut else (0.60 * (1 - z) ** 0.75 * (1.0 - 0.18 * math.exp(-((z - 0.34) / 0.12) ** 2)) if z > 0.34 else 0.60 * 0.66 ** 0.75 * 0.82 + 0.05 * (0.34 - z))
            for j in range(K + 1):
                k = j / K
                x = u * (1 - k) + min(u, open_) * k
                vs.append((sx * x * w / 2, -d / 2 - 0.012 - 0.022 * math.sin(k * 14 + 3 * z) * min(1.0, 4 * u), z * h))
        fs = [(i * (K + 1) + j, i * (K + 1) + j + 1, (i + 1) * (K + 1) + j + 1, (i + 1) * (K + 1) + j) for i in range(N) for j in range(K)]
        g = _mesh(W, n + "_flap", vs, fs, b if sx > 0 else b)
        sg = g.modifiers.new("t", "SOLIDIFY")
        sg.thickness = 0.018
        o.append(g)
        if not shut:
            o.append(W.ball((sx * 0.375 * w / 2 * 1.06, -d / 2 - 0.045, 0.34 * h), 0.034, a, seg=14, name=n + "_knot"))
        for v in (0.04, 0.5, 0.96):                                             # ropes and pegs
            x, y, z = prof(sx * 0.62, v)
            o += [_tubes(W, n + "_rope", [((x, y, z), (sx * (w / 2 + 0.30), y * 1.08, 0.03), 0.008)], m["ropem"] if "ropem" in m else m["straw"], 6), W.rod((sx * (w / 2 + 0.29), y * 1.08, 0.0), (sx * (w / 2 + 0.33), y * 1.08, 0.09), 0.014, m["wood"], name=n + "_peg")]
    o.append(W.rod((0, -d / 2 - 0.10, h + 0.005), (0, d / 2 + 0.10, h + 0.005), 0.024, m["wood"], name=n + "_ridge"))
    return o


def _white(W):
    return W.M("mannam", (0.95, 0.97, 1.0), rough=0.85)


def p_mannaground(m, rng, W, kit, n, w=5.6, y0=-2.3, y1=2.6, count=3600, hole=None):
    """The morning ground: small white flakes everywhere, thick as frost. hole = (x, y, r) stays bare."""
    out = lambda x, y: hole and math.hypot(x - hole[0], y - hole[1]) < hole[2]  # noqa: E731
    q = []
    for _ in range(count):
        x, y, r = rng.uniform(-w / 2, w / 2), rng.uniform(y0, y1), rng.uniform(0.012, 0.029)
        if not out(x, y):
            q.append(((x, y, 0.4 * r), (r * rng.uniform(0.9, 1.4), r, r * 0.55), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 3))))
    from mathutils import noise
    nx, ny, vs = 150, 130, []                                                   # a thin crust that breaks up into soft patches
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -w / 2 + w * i / nx, y0 + (y1 - y0) * j / ny
            z = 0.016 + 0.045 * noise.noise(Vector((1.1 * x, 1.5 * y, 3.0))) + 0.022 * noise.noise(Vector((3.4 * x, 4.2 * y, 7.0))) + 0.006 * noise.noise(Vector((13 * x, 13 * y, 1.0)))
            e = min(1.0, 3 * min(x + w / 2, w / 2 - x), 3 * min(y - y0, y1 - y))
            z = min(0.030, z) * e - 0.03 * (1 - e)
            if hole:
                z -= 0.08 * max(0.0, 1 - math.hypot(x - hole[0], y - hole[1]) / hole[2])
            vs.append((x, y, max(-0.03, z)))
    fs = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]
    return [_balls(W, n + "_flakes", q, _white(W), 9, 6), _mesh(W, n + "_frost", vs, fs, _white(W))]


def p_mannafall(m, rng, W, kit, n, w=4.6, y0=-1.7, y1=2.4, h=5, count=95):
    """Flakes in the air, the same pattern every metre: use loop=(0, -1.0, 1.7)."""
    q = []
    for _ in range(count):
        x, y, z, r, e = rng.uniform(-w / 2, w / 2), rng.uniform(y0, y1), rng.random(), rng.uniform(0.014, 0.034), (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 3))
        q += [((x, y, z + i), (r * 1.25, r, r * 0.55), e) for i in range(0, h + 1)]
    return [_balls(W, n + "_air", q, _white(W), 9, 6)]


def p_tumbleweed(m, rng, W, kit, n, r=0.20):
    """A ball of dry twigs that the wind rolls along (origin in its middle)."""
    segs = []
    for _ in range(150):
        a = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        b = a.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
        q, L = r * rng.uniform(0.70, 1.0), rng.uniform(0.6, 1.5)
        p = [(a * math.cos(L * i / 6) + b * math.sin(L * i / 6)) * q for i in range(7)]
        segs += [(tuple(c), tuple(d), 0.0052) for c, d in zip(p, p[1:])]
    return [_tubes(W, n + "_twigs", segs, W.M("tumbletwig", (0.58, 0.42, 0.24), rough=0.9), 6)]


def p_flake(m, rng, W, kit, n, r=0.045):
    """One big flake, for a hand or a nose."""
    return [_balls(W, n + "_flake", [((0, 0, 0), (r * 1.2, r, r * 0.45), None), ((r * 0.5, r * 0.3, r * 0.2), (r * 0.6, r * 0.5, r * 0.35), None), ((-r * 0.5, -r * 0.2, r * 0.15), (r * 0.55, r * 0.6, r * 0.3), None)], _white(W), 18, 12)]


def p_mannaheap(m, rng, W, kit, n, r=0.165, h=0.10, count=230):
    """A heap of flakes (for a basket or a jar); its foot is at z=0."""
    q = [((0, 0, 0.0), (r * 0.98, r * 0.98, h * 0.86), None)]
    for i in range(count):
        a, k = 2.399963 * i, math.sqrt((i + 0.5) / count)
        e = rng.uniform(0.016, 0.028)
        q.append(((r * k * math.cos(a), r * k * math.sin(a), h * math.sqrt(max(0.0, 1 - k * k)) + 0.004), (e * 1.2, e, e * 0.6), (rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), a)))
    return [_balls(W, n + "_heap", q, _white(W), 12, 8)]


def p_crocklid(m, rng, W, kit, n, r=0.15):
    """The lid of p_crock(lid=False), origin at its own foot (rest it at 0.222 * r / 0.15)."""
    k = r / 0.15
    return [W.ball((0, 0, 0.008 * k), 1.0, m["clayjar"], scale=(0.124 * k, 0.124 * k, 0.030 * k), seg=32, name=n + "_lid"), W.ball((0, 0, 0.048 * k), 0.022 * k, m["clayjar"], seg=16, name=n + "_knob")]


def p_worms(m, rng, W, kit, n, count=6):
    """A jar full of silly clay worms: each stands on its own pivot; worms_pose() makes them rise and sway."""
    cols = [W.M(f"worm{i}", c, rough=0.6) for i, c in enumerate(((0.92, 0.50, 0.46), (0.86, 0.62, 0.36), (0.78, 0.46, 0.58)))]
    wh, bk = W.M("wormeye", (0.98, 0.97, 0.94), rough=0.4), W.M("wormpupil", (0.05, 0.04, 0.05), rough=0.3)
    spots = [(0.0, -0.055), (-0.062, -0.010), (0.062, -0.012), (-0.034, 0.050), (0.040, 0.050), (0.0, 0.006)]
    o = []
    for k in range(count):
        L, ph, body = (0.20, 0.165, 0.180, 0.235, 0.215, 0.285)[k % 6], 1.3 * k, []
        N = 13
        for i in range(N):
            u = i / (N - 1)
            r = 0.0235 * (1.0 + 0.10 * (i % 2)) * (1.0 if i < N - 1 else 1.22)
            body.append(((0.020 * math.sin(5.0 * u + ph) * u, 0.010 * math.cos(4.0 * u + ph) * u, L * u), (r, r, r * 0.92), None))
        hx, hy, hz = body[-1][0]
        q = _balls(W, f"{n}_worm{k}", body, cols[k % 3], 18, 12)
        eyes = _balls(W, f"{n}_eye{k}", [((hx + s * 0.0125, hy - 0.0235, hz + 0.010), (0.0105, 0.0080, 0.0125), None) for s in (-1, 1)], wh, 14, 10)
        pup = _balls(W, f"{n}_pup{k}", [((hx + s * 0.0120, hy - 0.0308, hz + 0.010), (0.0050, 0.0035, 0.0062), None) for s in (-1, 1)], bk, 12, 8)
        g = bpy.data.objects.new(f"{n}_pv{k}", None)
        bpy.context.collection.objects.link(g)
        for e in (q, eyes, pup):
            e.parent = g
        g["wx"], g["wy"], g["wk"] = *spots[k % 6], k
        o.append(g)
    return o


def worms_pose(root, t, up):
    """up 0..1: down inside the jar .. all out, looking about."""
    for g in root.children:
        if "wk" in g:
            k = int(g["wk"])
            u = min(1.0, max(0.0, up * 1.6 - 0.12 * k))
            u = u + 0.18 * math.sin(math.pi * u)
            g.location = (g["wx"], g["wy"], -0.30 + 0.285 * u + 0.012 * math.sin(6.0 * t + 1.7 * k) * u)
            g.rotation_euler = (0.16 * math.sin(3.1 * t + k) * u, 0.24 * math.sin(4.3 * t + 2.1 * k) * u, 0.5 * math.sin(1.7 * t + k))


def p_stink(m, rng, W, kit, n, count=4):
    """Green squiggles that rise from something that smells (stink_pose moves them)."""
    c, o = W.M("stinkm", (0.56, 0.66, 0.22), rough=0.7), []
    for k in range(count):
        L = 0.30 + 0.06 * (k % 2)
        p = [(0.036 * math.sin(13.0 * u + k), 0.0, L * u) for u in (i / 90 for i in range(91))]
        q = _balls(W, f"{n}_sq{k}", [(a, (0.0125 * (0.45 + 0.55 * math.sin(math.pi * (i + 1) / 92)),) * 3, None) for i, a in enumerate(p)], c, 12, 8)
        q["ph"], q["x"] = k / count, (-0.17, 0.06, 0.19, -0.05)[k % 4]
        o.append(q)
    return o


def stink_pose(root, t):
    for q in root.children:
        if "ph" in q:
            u = (t * 0.55 + q["ph"]) % 1.0
            k = math.sin(math.pi * u) ** 0.6
            q.location = (q["x"] * (0.7 + 0.8 * u), 0.03 * math.sin(6 * q["ph"]), 0.02 + 0.42 * u)
            q.scale = (k, k, k * (0.6 + 0.5 * u))
            q.rotation_euler = (0, 0.25 * math.sin(2.2 * t + 5 * q["ph"]), 0)


# ---------------------------------------------------------------- the stairway to heaven (Genesis 28)
STEPS, TREAD, RISE = 24, 0.150, 0.200


def step_at(k):
    """Middle of the top of step k (k may lie between two steps), and how wide it is there."""
    return 0.10 + TREAD * k, 0.10 + RISE * k, 1.24 - 0.026 * k


def p_stairway(m, rng, W, kit, n, folk=11):
    """Slabs of light climbing away from us, with small angels on them. Pose with stair_pose()."""
    slab = W.M("stairlight", (1.0, 0.88, 0.66), emit=(1.0, 0.70, 0.34), strength=0.55, clay=0.25)
    edge = W.M("stairedge", (1.0, 0.86, 0.52), emit=(1.0, 0.72, 0.32), strength=3.4, clay=0)
    white, sash = W.M("angelrobe", (0.95, 0.92, 0.85), emit=(1.0, 0.86, 0.62), strength=0.16), m["gold"]
    skin = [W.M(f"angelskin{i}", c) for i, c in enumerate([(0.62, 0.42, 0.28), (0.50, 0.33, 0.21), (0.70, 0.50, 0.35)])]
    hair = [W.M(f"angelhair{i}", c) for i, c in enumerate([(0.24, 0.15, 0.09), (0.12, 0.08, 0.05), (0.46, 0.28, 0.13)])]
    o = []
    for k in range(STEPS):
        y, z, w = step_at(k)
        a = [kit.box(n + "_slab", (0, 0, -0.032), (w, TREAD + 0.045, 0.064), slab, 0.022), kit.box(n + "_edge", (0, -(TREAD + 0.045) / 2 - 0.004, -0.018), (w - 0.05, 0.012, 0.014), edge, 0.005)]
        bpy.context.view_layer.update()
        q = _merge(W, f"{n}_step{k:02d}", a)
        q.location = (0, y, z)
        o.append(q)
    for i in range(folk):
        parts = [W.cone((0, 0, 0.425), 0.29, 0.165, 0.85, white, name="robe"), W.ball((0, 0, 0.88), 0.17, white, scale=(1.15, 1.0, 0.6)), W.cone((0, 0, 0.53), 0.222, 0.212, 0.06, sash, name="sash", bevel=0.02),
                 W.ball((0, 0, 1.10), 0.17, skin[i % 3], name="head"), W.ball((0, 0.035, 1.165), 0.174, hair[(i * 2 + 1) % 3], scale=(1.02, 1, 0.85)), W.ball((0, 0.075, 1.03), 0.162, hair[(i * 2 + 1) % 3], scale=(1.0, 0.75, 1.1)),
                 W.ball((0, -0.177, 1.075), 0.028, skin[i % 3], scale=(1, 1.1, 1.2), seg=16)]
        parts += [W.ball((sx * 0.06, -0.171, 1.125), 0.032, m["pupil"], scale=(0.9, 0.6, 1.15), seg=14) for sx in (-1, 1)]
        for sx in (-1, 1):                                # folded wings, and hands together in front
            parts += [W.ball((sx * 0.21, 0.185, 0.86), 0.2, m["wing"], scale=(0.80, 0.24, 1.55), rot=(0.08, sx * 0.42, 0)), W.ball((sx * 0.27, 0.205, 0.60), 0.15, m["wing"], scale=(0.80, 0.22, 1.50), rot=(0.08, sx * 0.30, 0))]
            parts += [W.rod((sx * 0.205, -0.01, 0.82), (sx * 0.055, -0.275, 0.70), 0.055, white), W.ball((sx * 0.040, -0.300, 0.70), 0.052, skin[i % 3], seg=18)]
        bpy.context.view_layer.update()
        f = _merge(W, f"{n}_angel{i:02d}", parts)
        o.append(f)
    return o


def stair_pose(root, t, u=1.0, speed=0.62, s=0.36, folk=1.0, t0=0.0):
    """u: how much of the stairway is there (0 to 1, from the ground up). The angels on the left climb, on the right they come down."""
    st = [o for o in root.children if "_step" in o.name]
    an = [o for o in root.children if "_angel" in o.name]
    up = u * (STEPS + 3)
    for k, o in enumerate(st):
        q = min(1.0, max(0.0, (up - k) / 2.6))
        e = 0.0 if q <= 0 else 1 + 0.22 * math.sin(math.pi * q) * (1 - q) - (1 - q) ** 3
        y, z, w = step_at(k)
        o.scale = (max(1e-4, e),) * 3
        o.location = (0, y, z - 0.10 * (1 - min(1.0, q)))
    for i, o in enumerate(an):
        climb, half = i % 2 == 0, (len(an) + 1) // 2
        run = ((t - t0) * speed / STEPS * 1.7 + (i // 2 + (0.0 if climb else 0.45)) / half) % 1.0
        g = run * (STEPS - 1)
        k, f = int(g), g - int(g)
        rise, go = min(1.0, max(0.0, f / 0.62)), min(1.0, max(0.0, (f - 0.40) / 0.60))
        rise, go = rise * rise * (3 - 2 * rise), go * go * (3 - 2 * go)
        if not climb:                                     # the same step, walked backwards in time
            k, f = STEPS - 1 - k - 1, f
            back = 1 - f
            rise, go = min(1.0, max(0.0, back / 0.62)), min(1.0, max(0.0, (back - 0.40) / 0.60))
            rise, go = rise * rise * (3 - 2 * rise), go * go * (3 - 2 * go)
        y0, z0, w0 = step_at(k)
        ends = min(1.0, run / 0.05, (1 - run) / 0.05) * min(1.0, max(0.0, (up - k - 3) / 2.0)) * folk
        o.location = ((-1 if climb else 1) * 0.275 * w0, y0 + TREAD * go - 0.028, z0 + RISE * rise)
        o.rotation_euler = (0, 0, math.pi if climb else 0.0)
        o.scale = (max(1e-4, s * ends),) * 3


def p_heavengate(m, rng, W, kit, n, r=0.62, power=60.0):
    """The bright place at the head of the stairs: a ring of cloud round a light. Nobody is shown in it."""
    c, lt = W.M("cloudlit", (1.0, 0.95, 0.86), rough=0.9, emit=(1.0, 0.74, 0.42), strength=0.42), W.M("heavenlight", (1.0, 0.95, 0.80), emit=(1.0, 0.80, 0.46), strength=4.6, clay=0)
    ring = []
    for i in range(26):
        a = 2 * math.pi * i / 26 + rng.uniform(-0.08, 0.08)
        q, e = r * rng.uniform(1.02, 1.32), rng.uniform(0.17, 0.30)
        ring.append(((q * 1.12 * math.cos(a), rng.uniform(-0.10, 0.06), q * math.sin(a)), (e * 1.15, e * 0.6, e), None))
    d = bpy.data.lights.new(n + "_light", "POINT")
    d.energy, d.color, d.shadow_soft_size = power, (1.0, 0.80, 0.50), 0.5
    L = bpy.data.objects.new(n + "_light", d)
    bpy.context.collection.objects.link(L)
    L.location = (0, -0.9, -0.1)
    rays = []
    for i in range(9):
        a = math.pi * i / 8
        q0, q1, wd = r * 1.62, r * (2.10 if i % 2 else 2.45), 0.030
        ca, sa = math.cos(a), math.sin(a)
        k = len(rays) * 4
        rays.append([(q0 * ca * 1.1 - sa * wd * 0.35, 0.05, q0 * sa + ca * wd * 0.35), (q0 * ca * 1.1 + sa * wd * 0.35, 0.05, q0 * sa - ca * wd * 0.35), (q1 * ca * 1.1 + sa * wd, 0.05, q1 * sa - ca * wd), (q1 * ca * 1.1 - sa * wd, 0.05, q1 * sa + ca * wd)])
    ry = _mesh(W, n + "_rays", [v for q in rays for v in q], [tuple(4 * i + j for j in range(4)) for i in range(len(rays))], W.M("heavenray", (1.0, 0.88, 0.58), emit=(1.0, 0.78, 0.42), strength=0.9, clay=0))
    return [_balls(W, n + "_ring", ring, c, 26, 16), W.ball((0, 0.05, 0), r * 1.05, lt, scale=(1.1, 0.05, 1.0), name=n + "_disc"), ry, L]


def p_pillowrock(m, rng, W, kit, n, lx=0.46, ly=0.34, h=0.13):
    """A flat field stone: a hard pillow lying down, a marker when it stands (turn it with ry)."""
    from mathutils import noise
    st, vs, fs, nu, nv = W.M("pillowrock", (0.60, 0.57, 0.53), rough=0.95), [], [], 40, 22
    sg = lambda c, e: math.copysign(abs(c) ** e, c)  # noqa: E731
    for j in range(nv + 1):
        a = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            b = 2 * math.pi * i / nu
            p = Vector((lx / 2 * sg(math.cos(a), 0.55) * sg(math.cos(b), 0.62), ly / 2 * sg(math.cos(a), 0.55) * sg(math.sin(b), 0.62), h / 2 * sg(math.sin(a), 0.60)))
            q = 1 + 0.075 * noise.noise(p * 7.0 + Vector((3.1, 0.4, 7.7))) + 0.025 * noise.noise(p * 24.0)
            vs.append((p.x * q, p.y * q, p.z * q + h / 2))
    fs = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
    return [_mesh(W, n + "_stone", vs, fs, st)]


# ---------------------------------------------------------------- the four grounds (Matthew 13)
GROUNDS = {"road": (0.80, 0.63, 0.43), "rock": (0.68, 0.55, 0.40), "thorn": (0.47, 0.33, 0.22), "good": (0.29, 0.18, 0.11)}


def p_plot(m, rng, W, kit, n, kind="good", w=1.7, d=0.95, top=0.07):
    """One patch of ground, soft at the edges: a hard road, thin soil over stones, soil full of thorns, or ploughed earth."""
    from mathutils import noise
    seed = Vector((sum(map(ord, kind)) % 17, 3.3, 1.7))
    step = 0.022
    N, K = int(w / step), int(d / step)

    def z(x, y):
        e = min(1.0, (w / 2 - abs(x)) / 0.09, (d / 2 - abs(y)) / 0.09)
        e = max(0.0, e) ** 0.6
        h = 0.010 * noise.noise(Vector((x, y, 0)) * 5 + seed)
        if kind == "good":
            h += 0.034 * (0.5 + 0.5 * math.cos(2 * math.pi * y / 0.19 + 0.3 * math.sin(4 * x))) + 0.010 * noise.noise(Vector((x, y, 0)) * 22 + seed)
        elif kind == "road":
            h += 0.003 * noise.noise(Vector((x, y, 0)) * 16 + seed)
            for y0 in (-0.24 * d, 0.24 * d):              # wheel marks
                h -= 0.016 * math.exp(-((y - y0) / 0.045) ** 2)
        else:
            h += 0.012 * noise.noise(Vector((x, y, 0)) * 13 + seed)
        return -0.015 + e * (top * (0.55 if kind == "road" else 1.0) + 0.015 + h)
    vs = [(-w / 2 + i * w / N, -d / 2 + j * d / K, z(-w / 2 + i * w / N, -d / 2 + j * d / K)) for j in range(K + 1) for i in range(N + 1)]
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)]
    o = [_mesh(W, n + "_earth", vs, fs, W.M("ground_" + kind, GROUNDS[kind], rough=0.95))]
    if kind == "rock":
        q = []
        for _ in range(int(26 * w * d)):
            r = rng.uniform(0.045, 0.125)
            q.append(((rng.uniform(-w / 2 + 0.1, w / 2 - 0.1), rng.uniform(-d / 2 + 0.1, d / 2 - 0.1), top * 0.75), (r, r * rng.uniform(0.7, 1.0), r * rng.uniform(0.55, 0.85)), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 3))))
        o.append(_balls(W, n + "_stones", q, W.M("fieldstone", (0.58, 0.55, 0.51), rough=0.95), 18, 12))
    return o


def p_sprouts(m, rng, W, kit, n, count=16, w=1.4, d=0.65, h=0.20, dry=False):
    """Young plants, two leaves and a crown each. They stand green (scale sz to let them grow), or hang dry."""
    a = W.M("sproutdry", (0.66, 0.50, 0.26), rough=0.95) if dry else W.M("sprout", (0.36, 0.62, 0.20))
    b = W.M("sproutdry2", (0.56, 0.40, 0.20), rough=0.95) if dry else W.M("sprout2", (0.50, 0.74, 0.28))
    tubes, leaf, spots = [], [], []
    while len(spots) < count:
        p = (rng.uniform(-w / 2, w / 2), rng.uniform(-d / 2, d / 2))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (0.55 * math.sqrt(w * d / count)) ** 2 for q in spots) or rng.random() < 0.02:
            spots.append(p)
    for x, y in spots:
        q, a0 = h * rng.uniform(0.8, 1.2), rng.uniform(0, 6.28)
        bend = Vector((math.cos(a0), math.sin(a0) * 0.6, 0))
        pts = [Vector((x, y, 0)) + (bend * (0.75 * q * u ** 2) + Vector((0, 0, q * (1.25 * u - 0.95 * u * u))) if dry else bend * (0.10 * q * u * u) + Vector((0, 0, q * u))) for u in (0, 0.25, 0.5, 0.75, 1.0)]
        tubes += [(p0, p1, 0.0085 * (1.15 - 0.12 * i)) for i, (p0, p1) in enumerate(zip(pts, pts[1:]))]
        for k in range(4):
            c, s = pts[2 if k < 2 else 4], (0.9 if k < 2 else 1.0) * q * 0.30
            t = a0 + math.pi * k + (0.9 if k >= 2 else 0)
            v = Vector((math.cos(t), math.sin(t), 0))
            leaf.append((tuple(c + v * s * 0.85 + Vector((0, 0, -0.35 * s if dry else 0.45 * s))), (s, s * 0.42, s * 0.12), (0, 0.45 if dry else -0.5, t)))
    return [_tubes(W, n + "_stems", tubes, a, 8), _balls(W, n + "_leaves", leaf, b, 12, 8)]


def p_brambles(m, rng, W, kit, n, count=13, w=1.5, d=0.65, h=0.42):
    """Thorny stems that arch over whatever grows between them (scale sz to let them grow)."""
    st, th = W.M("bramble", (0.30, 0.20, 0.15), rough=0.9), W.M("bramblethorn", (0.52, 0.32, 0.20), rough=0.8)
    tubes, cones = [], []
    for i in range(count):
        x = -w / 2 + w * (i + rng.random()) / count
        y, r, a = rng.uniform(-d / 2, d / 2), rng.uniform(0.18, 0.34), rng.choice((0, math.pi)) + rng.uniform(-0.7, 0.7)
        q = h * rng.uniform(0.65, 1.15)
        f = lambda u: Vector((x + 2 * r * (u - 0.35) * math.cos(a), y + 2 * r * (u - 0.35) * math.sin(a) * 0.6, q * math.sin(math.pi * u ** 0.85) + 0.012 * math.sin(19 * u + i)))  # noqa: E731
        ps = [f(u / 14) for u in range(15)]
        tubes += [(p0, p1, 0.0165 - 0.0007 * k) for k, (p0, p1) in enumerate(zip(ps, ps[1:]))]
        for k in range(1, 14):
            t = rng.uniform(0, 6.28)
            v = Vector((math.cos(t) * 0.8, math.sin(t) * 0.6, rng.uniform(-0.1, 1.0))).normalized()
            cones.append((tuple(ps[k] + v * 0.026), (0.0065, 0.0065, 0.030), tuple(v.to_track_quat("Z", "Y").to_euler())))
    return [_tubes(W, n + "_stems", tubes, st, 9), _balls(W, n + "_thorns", cones, th, 8, 6)]


def p_seeds(m, rng, W, kit, n, count=22):
    """A handful of seed. seeds_pose() throws it."""
    a = W.M("seedm", (0.93, 0.74, 0.36), emit=(1.0, 0.70, 0.30), strength=0.12)
    return [W.ball((0, 0, 0), 0.017, a, scale=(0.75, 0.75, 1.25), rot=(rng.uniform(-1, 1), rng.uniform(-1, 1), 0), seg=12, name=f"{n}_seed{i:02d}") for i in range(count)]


def seeds_pose(root, t, throws, fly=0.50):
    """throws = [(time, until, (x, y, z) of the hand, (x, y, z) where they land, (half width, half depth), bounce)]."""
    import random
    e = next((q for q in reversed(throws) if q[0] <= t < q[1]), None)
    for i, o in enumerate(sorted(root.children, key=lambda q: q.name)):
        if not e:
            o.scale = (1e-4,) * 3
            continue
        r = random.Random(1000 * throws.index(e) + i)
        a, b, half, hop = Vector(e[2]), Vector(e[3]), e[4], e[5]
        b = b + Vector((r.uniform(-1, 1) * half[0], r.uniform(-1, 1) * half[1], 0))
        u = (t - e[0] - r.uniform(0, 0.10)) / (fly * r.uniform(0.85, 1.15))
        if u < 0:
            o.scale = (1e-4,) * 3
            continue
        o.scale = (0.75, 0.75, 1.25)
        p = a.lerp(b, min(1.0, u)) + Vector((0, 0, 0.42 * 4 * u * (1 - u))) if u < 1 else b.copy()
        if u >= 1 and hop:                                # a hard road: they jump
            v = (u - 1) / 0.7
            p += Vector((r.uniform(-0.10, 0.10), r.uniform(-0.06, 0.06), 0)) * min(1.0, v) + Vector((0, 0, hop * r.uniform(0.6, 1.2) * max(0.0, 4 * v * (1 - v)))) if v < 1 else Vector((r.uniform(-0.10, 0.10), r.uniform(-0.06, 0.06), 0))
        o.location = p + Vector((0, 0, 0.012))
        o.rotation_euler = (r.uniform(-1.5, 1.5) + 9 * min(1.0, u), r.uniform(-1.5, 1.5), 0)


# ---------------------------------------------------------------- Jacob's well (John 4)
def p_well(m, rng, W, kit, n, r=0.44, h=0.44, frame=True, water=0.16, pail=True):
    """A round stone well, open at the top, with two posts, a beam and a rope with a bucket. Origin on the ground."""
    a, b, st = m["wall2"], m["sandstone"], [[], []]
    rows = 4
    for j in range(rows):
        k = 15
        for i in range(k):
            t = 2 * math.pi * (i + (0.5 if j % 2 else 0) + rng.uniform(-0.06, 0.06)) / k
            q = 2 * math.pi * r / k / 2
            st[rng.random() < 0.45].append(((r * math.cos(t), r * math.sin(t), h * (j + 0.5) / rows * 0.94), (q * 1.02, 0.085, h / rows / 2 + 0.008), (rng.uniform(-0.05, 0.05), 0, t + math.pi / 2)))
    cap = []
    for i in range(13):
        t = 2 * math.pi * (i + rng.uniform(-0.05, 0.05)) / 13
        cap.append(((r * math.cos(t), r * math.sin(t), h - 0.012), (2 * math.pi * r / 13 / 2 * 1.03, 0.120, 0.045), (0, 0, t + math.pi / 2)))
    o = [_balls(W, n + "_st", st[0], a, 16, 10), _balls(W, n + "_st2", st[1], b, 16, 10), _balls(W, n + "_cap", cap, b, 18, 10),
         _lathe(W, n + "_shaft", [(r - 0.052, 0.0), (r - 0.052, h - 0.02), (r - 0.036, h - 0.02), (r - 0.036, 0.0)], W.M("wellshade", (0.30, 0.24, 0.20), rough=1.0), 48), W.cone((0, 0, water), r - 0.05, r - 0.05, 0.02, m["water"], name=n + "_water", bevel=0.0)]
    if frame:
        o += [W.rod((sx * (r + 0.02), 0, 0), (sx * (r + 0.02), 0, 1.36), 0.034, m["wood"], name=n + "_post") for sx in (-1, 1)]
        o += [W.rod((-r - 0.14, 0, 1.36), (r + 0.14, 0, 1.36), 0.036, m["wood"], name=n + "_beam"), W.cone((0, 0, 1.36), 0.062, 0.062, 0.09, m["plank"], rot=(0, math.pi / 2, 0), name=n + "_drum", bevel=0.01)]
    if frame and pail:
        o += [W.rod((0, -0.062, 1.36), (0, -0.062, 0.80), 0.011, m["straw"], name=n + "_rope"), _lathe(W, n + "_pail", [(0.060, 0.60), (0.078, 0.74), (0.084, 0.74), (0.078, 0.735), (0.058, 0.615), (0.002, 0.612)], m["plank"], 26), *[W.rod((sx * 0.078, -0.0, 0.73), (0, -0.062, 0.83), 0.007, m["iron"], name=n + "_bail") for sx in (-1, 1)]]
    return o


def p_spring(m, rng, W, kit, n, count=46, h=0.75, r=0.34):
    """Bright water leaping up out of nowhere. Pose with spring_pose()."""
    w = W.M("livingwater", (0.62, 0.86, 1.0), rough=0.12, emit=(0.50, 0.82, 1.0), strength=0.55, clay=0)
    return [W.ball((0, 0, 0), 0.020, w, scale=(1, 1, 1), seg=12, name=f"{n}_drop{i:02d}") for i in range(count)]


def spring_pose(root, t, u=1.0, h=0.75, r=0.36):
    q = sorted(root.children, key=lambda o: o.name)
    for i, o in enumerate(q):
        a = 2.399963 * i
        T = 0.95 + 0.25 * ((i * 7) % 5) / 5
        k = (t / T + (i * 0.618034) % 1.0) % 1.0
        d = r * (0.25 + 0.75 * ((i * 13) % 11) / 11)
        z = h * (0.6 + 0.4 * ((i * 5) % 7) / 7) * 4 * k * (1 - k)
        o.location = (d * k * math.cos(a), d * k * math.sin(a), z)
        e = (0.55 + 0.75 * ((i * 3) % 5) / 5) * u * min(1.0, k / 0.08, (1 - k) / 0.08)
        o.scale = (max(1e-4, e * 0.85), max(1e-4, e * 0.85), max(1e-4, e * 1.25))


# ---------------------------------------------------------------- the tower of Babel (Genesis 11)
def _bricks(W, name, items, mat, ch=0.16):
    """Many clay bricks [(centre, (length, depth, height), turn), ...] with worn edges, as one mesh."""
    vs, fs = [], []
    for c, d, rz in items:
        k, cs, sn = len(vs), math.cos(rz), math.sin(rz)
        e = ch * min(d)
        hx, hy, hz = (q / 2 for q in d)
        for sz in (-1, 1):
            for ix, iy, zz in ((0, e, hz - e), (e, 0, hz - e), (e, e, hz)):
                for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                    x, y = sx * (hx - ix), sy * (hy - iy)
                    vs.append((c[0] + x * cs - y * sn, c[1] + x * sn + y * cs, c[2] + sz * zz))
        q = lambda lv, r, i: k + lv * 12 + r * 4 + i % 4  # noqa: E731  (level 0 low, 1 high; ring 0 x-face, 1 y-face, 2 top)
        for lv in (0, 1):
            f = [tuple(q(lv, 2, i) for i in range(4))]
            for i in range(4):
                a, b = (0, 1) if i % 2 == 0 else (1, 0)
                f.append((q(lv, 1 if i % 2 == 0 else 0, i), q(lv, 1 if i % 2 == 0 else 0, i + 1), q(lv, 2, i + 1), q(lv, 2, i)))
                f.append((q(lv, 0, i), q(lv, 1, i), q(lv, 2, i)))
            fs += f
        for i in range(4):
            r = 1 if i % 2 == 0 else 0
            fs.append((q(0, r, i), q(0, r, i + 1), q(1, r, i + 1), q(1, r, i)))
            fs.append((q(0, 0, i), q(0, 1, i), q(1, 1, i), q(1, 0, i)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


TOWER = [(1.02 - 0.112 * k, 0.46 - 0.018 * k) for k in range(8)]        # radius and height of each storey


def tower_top(u):
    """Height of the tower when u storeys stand."""
    return sum(h for _, h in TOWER[:int(u)]) + (TOWER[int(u)][1] * (u - int(u)) if u < len(TOWER) else 0)


def p_tower(m, rng, W, kit, n, ragged=True):
    """A round brick tower, storey on storey, with dark doorways; the last storey is broken off. Pose with tower_pose()."""
    ma, mb, dk = W.M("babel1", (0.80, 0.53, 0.33)), W.M("babel2", (0.69, 0.42, 0.26)), W.M("babeldark", (0.15, 0.09, 0.07), rough=1.0)
    led = W.M("babelledge", (0.88, 0.68, 0.46))
    out, z0 = [], 0.0
    for k, (r, h) in enumerate(TOWER):
        last = ragged and k == len(TOWER) - 1
        rows, a, b, doors = 4, [], [], max(5, 9 - k)
        bh = (h - 0.045) / rows
        for j in range(rows):
            c = max(10, int(2 * math.pi * r / 0.185))
            for i in range(c):
                t = 2 * math.pi * (i + (0.5 if j % 2 else 0)) / c
                if last and j > 1.2 + 1.5 * math.sin(t * 2 + 0.6) + rng.uniform(-0.5, 0.5):
                    continue
                dt = min(abs((t - 2 * math.pi * (q + 0.25 * (k % 2)) / doors - math.pi * 1.5 + math.pi) % (2 * math.pi) - math.pi) for q in range(doors))
                if j < 3 and dt * r < 0.075 and not last:
                    continue                              # a doorway
                w = 2 * math.pi * r / c
                (a if rng.random() < 0.62 else b).append(((r * math.cos(t), r * math.sin(t), bh * (j + 0.5)), (w * 0.95, 0.15 + rng.uniform(-0.012, 0.012), bh * 0.93), t + math.pi / 2))
        o = [_bricks(W, f"{n}_a{k}", a, ma), _bricks(W, f"{n}_b{k}", b, mb), W.cone((0, 0, h * (0.14 if last else 0.44)), r - 0.045, r - 0.045, h * (0.28 if last else 0.88), dk, name=f"{n}_in{k}", bevel=0.0)]
        if not last:
            o.append(_lathe(W, f"{n}_ledge{k}", [(r - 0.10, h - 0.045), (r + 0.095, h - 0.045), (r + 0.105, h - 0.022), (r + 0.095, h), (r - 0.10, h)], led, 72))
        e = _grp(f"{n}_storey{k}", o, (0, 0, z0))
        e["z0"] = z0
        z0 += h
        out.append(e)
    return out


def tower_pose(root, u):
    """u storeys stand (0 to 8); each new one drops into place."""
    for k, o in enumerate(sorted((q for q in root.children if "_storey" in q.name), key=lambda q: q.name)):
        q = min(1.0, max(0.0, u - k))
        e = 1 - (1 - q) ** 3
        o.scale = (max(1e-4, 0.6 + 0.4 * e) if q > 0 else 1e-4,) * 3
        o.location = (0, 0, o["z0"] + (0.55 * (1 - e) if q < 1 else 0.0))


def p_builders(m, rng, W, kit, n, R=1.62, count=15, s=0.27):
    """Small workers going round the tower, some with a brick on the shoulder: turn them with rz."""
    base = [_folk(m, W, f"{n}_base{i}", i, spear=False) for i in range(6)]
    br, o = W.M("babel1", (0.80, 0.53, 0.33)), []
    for i in range(count):
        a, q = 2 * math.pi * i / count + rng.uniform(-0.08, 0.08), R + rng.uniform(-0.12, 0.16)
        f = _again(base[(i * 5) % 6], f"{n}_w{i}")
        f.location, f.rotation_euler, f.scale = (q * math.cos(a), q * math.sin(a), 0), (0, 0, a + math.pi), (s,) * 3
        o.append(f)
        if i % 3:
            b = _bricks(W, f"{n}_load{i}", [((0, 0, 0), (0.115, 0.075, 0.062), 0.0)], br)
            b.location, b.rotation_euler = (q * math.cos(a), q * math.sin(a), 1.36 * s), (0, 0, a)
            o.append(b)
    for b in base:
        if not b.get("used"):
            b.hide_render = True
            o.append(b)
    return o


def p_brickpile(m, rng, W, kit, n, rows=5, w=0.92, step=0.23):
    """A stack of fresh bricks, four deep, narrowing upwards. The front faces us."""
    a, b = [], []
    for j in range(rows):
        k = int(round(w / step)) - j // 2
        for i in range(k):
            for y in range(2):
                (a if rng.random() < 0.6 else b).append((((i - (k - 1) / 2) * step + (0.03 if j % 2 else 0) + rng.uniform(-0.006, 0.006), 0.13 * y, 0.052 + 0.100 * j), (step * 0.93, 0.122, 0.094), rng.uniform(-0.04, 0.04)))
    return [_bricks(W, n + "_a", a, W.M("babel1", (0.80, 0.53, 0.33))), _bricks(W, n + "_b", b, W.M("babel2", (0.69, 0.42, 0.26)))]


def p_brick(m, rng, W, kit, n, s=1.0):
    return [_bricks(W, n + "_b", [((0, 0, 0), (0.24 * s, 0.13 * s, 0.10 * s), 0.0)], W.M("babel1", (0.80, 0.53, 0.33)))]


# ---------------------------------------------------------------- Queen Esther
def p_palacedoor(m, rng, W, kit, n, w=1.30, h=1.95, W0=3.8, H0=2.75):
    """A palace wall with a pair of tall doors, seen from outside (-Y). Open them with palacedoor_pose()."""
    r, wd, dk = w / 2, W.M("palaceblue", (0.16, 0.26, 0.42)), W.M("palacegold", (0.80, 0.58, 0.24), rough=0.35)
    side = (W0 - w) / 2
    o = [kit.box(n + "_wall", (sx * (r + side / 2), 0, H0 / 2), (side, 0.16, H0), m["wall2"], 0.02) for sx in (-1, 1)]
    o += [kit.box(n + "_over", (0, 0, (h + H0) / 2), (w + 0.02, 0.16, H0 - h), m["wall2"], 0.0), kit.box(n + "_cornice", (0, -0.02, H0 + 0.04), (W0 + 0.12, 0.24, 0.10), m["marble"], 0.02),
          kit.box(n + "_lintel", (0, -0.10, h + 0.06), (w + 0.34, 0.09, 0.13), dk, 0.02), kit.box(n + "_sill", (0, -0.16, 0.022), (w + 0.40, 0.36, 0.044), m["marble"], 0.012)]
    o += [kit.box(n + "_jamb", (sx * (r + 0.075), -0.10, h / 2), (0.13, 0.09, h), dk, 0.02) for sx in (-1, 1)]
    for sx in (-1, 1):
        q = [kit.box(n + "_panel", (-sx * r / 2, 0, h / 2), (r - 0.012, 0.07, h - 0.02), wd, 0.012)]
        q += [kit.box(n + "_band", (-sx * r / 2, -0.042, z), (r - 0.05, 0.022, 0.085), dk, 0.008) for z in (0.22, h / 2, h - 0.22)]
        q += [_balls(W, n + "_studs", [((-sx * r * (0.18 + 0.215 * i), -0.045, z), (0.024, 0.018, 0.024), None) for i in range(4) for z in (0.40, 0.60, 0.78, 1.17, 1.36, 1.55)], dk)]
        q += [W.cone((-sx * (r - 0.085), -0.055, h / 2 - 0.14), 0.052, 0.052, 0.018, dk, rot=(math.pi / 2, 0, 0), name=n + "_ring", bevel=0.004)]
        o.append(_grp(f"{n}_leaf{'L' if sx < 0 else 'R'}", q, (sx * r, 0.0, 0.0)))
    return o


def palacedoor_pose(root, u):
    """u = 0 shut, 1 wide open (into the hall, away from us)."""
    for o in root.children:
        if "_leaf" in o.name:
            o.rotation_euler.z = (1 if o.name.split("_leaf")[1][0] == "L" else -1) * 1.45 * u


def p_scepter(m, rng, W, kit, n):
    """A king's golden scepter; the origin is the grip, the head points up."""
    o = [W.rod((0, 0, -0.16), (0, 0, 0.44), 0.017, m["gold"], name=n + "_rod"), W.ball((0, 0, -0.17), 0.026, m["gold"], seg=20, name=n + "_foot"), W.ball((0, 0, 0.50), 0.058, m["gold"], seg=28, name=n + "_orb"),
         W.ball((0, -0.050, 0.50), 0.024, m["lake"], seg=18, name=n + "_gem"), W.cone((0, 0, 0.575), 0.020, 0.002, 0.06, m["gold"], name=n + "_tip", bevel=0.0)]
    return o + [W.cone((0, 0, z), 0.030, 0.030, 0.016, m["gold"], name=n + "_collar", bevel=0.004) for z in (0.06, 0.435)]


def p_decree(m, rng, W, kit, n):
    """A royal order: a tall sheet with a red seal, its text turned to us (-Y)."""
    o = [kit.box(n + "_sheet", (0, 0, 0), (0.34, 0.012, 0.44), m["swaddle"], 0.004)]
    o += [W.rod((-0.195, 0, z), (0.195, 0, z), 0.020, m["chestwood"], name=n + "_rod") for z in (-0.23, 0.23)]
    o += [kit.box(n + "_line", (0.0 if i else 0.0, -0.009, 0.15 - 0.045 * i), (0.24 if i % 3 != 2 else 0.17, 0.006, 0.013), m["tabline"], 0.0) for i in range(6)]
    return o + [W.ball((0.09, -0.012, -0.155), 0.036, m["red"], scale=(1, 0.35, 1), seg=20, name=n + "_seal")]


# ---------------------------------------------------------------- the lost coin
def p_plaintable(m, rng, W, kit, n, L=1.5, w=0.50, h=0.44):
    """A bare wooden table: two planks, four legs, a strip of cloth across the middle."""
    o = [kit.box(n + "_plank", (0, sy * w / 4, h - 0.025), (L, w / 2 - 0.006, 0.05), m["plank"], 0.012) for sy in (-1, 1)]
    o += [kit.box(n + "_leg", (sx * (L / 2 - 0.09), sy * (w / 2 - 0.07), (h - 0.05) / 2), (0.07, 0.07, h - 0.05), m["chestwood"], 0.012) for sx in (-1, 1) for sy in (-1, 1)]
    return o + [kit.box(n + "_apron", (0, -w / 2 + 0.07, h - 0.085), (L - 0.24, 0.03, 0.07), m["chestwood"], 0.006)]


def p_floorslab(m, rng, W, kit, n, w=4.4, d=2.6):
    """A trodden clay floor that runs on towards us from the open front of a house."""
    return [kit.box(n + "_floor", (0, 0, 0.004), (w, d, 0.03), m["wall2"], 0.01)]


# ---------------------------------------------------------------- the widow's last handful (1 Kings 17)
def p_flourjar(m, rng, W, kit, n, r=0.17, h=0.36):
    """A wide clay jar, open at the top, with flour at the bottom: flour_level() moves it."""
    prof = [(0.001, 0.0), (r * 0.70, 0.0), (r * 0.82, 0.02), (r * 1.10, h * 0.34), (r * 1.12, h * 0.52), (r * 0.98, h * 0.80), (r * 0.88, h * 0.90), (r * 0.98, h * 0.98), (r * 0.96, h), (r * 0.86, h * 0.99), (r * 0.78, h * 0.90), (r * 0.88, h * 0.78), (r * 1.00, h * 0.50), (r * 0.98, h * 0.34), (r * 0.70, 0.05), (0.001, 0.035)]
    fl = W.M("flour", (0.99, 0.97, 0.92), rough=1.0, emit=(1.0, 0.95, 0.86), strength=0.42)
    top = _lathe(W, n + "_flour", [(r * 0.86, -0.012), (r * 0.80, 0.0), (r * 0.52, 0.010), (r * 0.26, 0.030), (0.001, 0.040)], fl, 40)
    top.location = (0, 0, 0.06)
    return [_lathe(W, n + "_pot", prof, m["clayjar"], 56), top, _tubes(W, n + "_cord", [((r * 0.905 * math.cos(2 * math.pi * i / 28), r * 0.905 * math.sin(2 * math.pi * i / 28), h * 0.885), (r * 0.905 * math.cos(2 * math.pi * (i + 1) / 28), r * 0.905 * math.sin(2 * math.pi * (i + 1) / 28), h * 0.885), 0.010) for i in range(28)], m["straw"])]


def flour_level(root, u, h=0.36):
    """u = 0 nothing left, 0.12 one handful, 1 up to the neck."""
    for o in root.children:
        if "_flour" in o.name:
            o.location.z = 0.045 + (h * 0.78 - 0.045) * u
            k = 0.50 + 0.62 * min(1.0, u / 0.35) if u < 0.62 else 1.12 - 0.34 * (u - 0.62) / 0.38
            o.scale = (k, k, 1.0 + 1.1 * (1 - min(1.0, u / 0.5))) if u > 0.004 else (1e-4,) * 3


def p_handful(m, rng, W, kit, n, r=0.055):
    """A little heap of flour in the palm."""
    fl = W.M("flour", (0.99, 0.97, 0.92), rough=1.0, emit=(1.0, 0.95, 0.86), strength=0.42)
    return [W.ball((0, 0, 0), 1.0, fl, scale=(r, r, r * 0.62), seg=24, name=n + "_heap"), _balls(W, n + "_bits", [((r * 0.8 * math.cos(a), r * 0.8 * math.sin(a), -0.004), (0.014, 0.014, 0.009), None) for a in (0.4, 1.7, 2.9, 4.1, 5.3)], fl, 10, 7)]


def p_sticks(m, rng, W, kit, n, count=5, L=0.42):
    """An armful of dry sticks, lying along X; count=1 is a single stick on the ground."""
    segs, d = [], W.M("drystick", (0.42, 0.30, 0.20), rough=1.0)
    for i in range(count):
        a, q = 2.4 * i, 0.017 * math.sqrt(i)
        y, z, l = q * math.cos(a) * 1.15, q * math.sin(a) * 1.15 + 0.016 + (0.018 if count > 1 else 0), L * rng.uniform(0.82, 1.06)
        p0, p1, p2 = (-l / 2, y, z), (rng.uniform(-0.04, 0.04), y + rng.uniform(-0.012, 0.012), z + rng.uniform(0.0, 0.012)), (l / 2, y + rng.uniform(-0.02, 0.02), z)
        segs += [(p0, p1, 0.0145), (p1, p2, 0.0125), (p1, (p1[0] + 0.07, p1[1] - 0.012, p1[2] + 0.055), 0.0075)]
    return [_tubes(W, n + "_wood", segs, d)]


def p_hearthfire(m, rng, W, kit, n, power=9.0):
    """A small cooking fire between stones with a flat stone over it; lit answers for its light."""
    hot = W.M("hotcoal", (0.75, 0.20, 0.06), emit=(1.0, 0.25, 0.04), strength=1.3, clay=0.1)
    fa, fb = W.M("bigflame", (1.0, 0.34, 0.05), emit=(1.0, 0.20, 0.010), strength=0.75, clay=0.1), W.M("bigflame2", (1.0, 0.62, 0.06), emit=(1.0, 0.50, 0.03), strength=1.0, clay=0)
    o = [W.ball((0.21 * math.cos(a), 0.17 * math.sin(a) + 0.02, 0.055), 0.068, m["rock"], scale=(1.15, 1.0, 0.95), seg=20, name=n + "_stone") for a in (0.15, 1.0, 1.85, 2.9)]
    o.append(_balls(W, n + "_coals", [((rng.uniform(-0.12, 0.12), rng.uniform(-0.08, 0.10), 0.025), (0.034, 0.030, 0.026), None) for _ in range(16)], hot, 10, 7))
    o.append(_tubes(W, n + "_logs", [((-0.17, -0.06, 0.03), (0.10, 0.05, 0.055), 0.017), ((0.17, -0.07, 0.03), (-0.08, 0.05, 0.060), 0.016), ((0.0, -0.13, 0.03), (0.01, 0.08, 0.060), 0.015)], W.M("drystick", (0.42, 0.30, 0.20), rough=1.0)))
    for x, y, h in ((-0.075, -0.045, 0.13), (0.02, -0.060, 0.16), (0.095, -0.035, 0.12)):
        for q, mt, dy in ((1.0, fa, 0.0), (0.58, fb, -0.020)):
            prof = [(max(0.001, 0.036 * q * math.sin(math.pi * (i / 18) ** 0.62) * (1 - 0.35 * i / 18)), h * (0.45 + 0.55 * q) * i / 18) for i in range(19)]
            o.append(_lathe(W, n + "_flame", prof, mt, 24))
            o[-1].location = (x, y + dy, 0.03)
    o.append(W.ball((0, 0.03, 0.150), 1.0, m["rock2"], scale=(0.25, 0.17, 0.030), seg=36, name=n + "_slab"))
    d = bpy.data.lights.new(n + "_light", "POINT")
    d.energy, d.color, d.shadow_soft_size = power, (1.0, 0.52, 0.20), 0.10
    L = bpy.data.objects.new(n + "_light", d)
    bpy.context.collection.objects.link(L)
    L.location = (0.0, -0.22, 0.20)
    return o + [L]


def p_flatcake(m, rng, W, kit, n, r=0.10):
    """A small round flat bread with toasted spots."""
    return [W.ball((0, 0, 0.018), 1.0, m["bread"], scale=(r, r, 0.024), seg=32, name=n + "_cake"), _balls(W, n + "_spots", [((r * q * math.cos(a), r * q * math.sin(a), 0.036 - 0.010 * q), (0.015, 0.012, 0.004), None) for q, a in ((0.2, 0.3), (0.55, 1.6), (0.6, 3.0), (0.5, 4.4), (0.62, 5.5))], W.M("crust2", (0.62, 0.36, 0.16)), 12, 8)]


# ---------------------------------------------------------------- EP53 to EP64
def p_stocks(m, rng, W, kit, n, w=1.70, at=(-0.45, 0.45)):
    """A heavy wooden beam that shuts over two people's feet; stocks_pose() throws its upper half off to the front. The people sit behind it (+Y)."""
    wd, dk = W.M("stockwood", (0.44, 0.29, 0.17)), W.M("stockdark", (0.10, 0.06, 0.04), rough=1.0)
    o = [kit.box(n + "_low", (0, 0, 0.085), (w, 0.17, 0.15), wd, 0.018)]
    lid = [kit.box(n + "_up", (0, 0, 0.245), (w, 0.17, 0.15), wd, 0.018)] + [kit.box(n + "_strap", (sx * (w / 2 - 0.09), 0, 0.165), (0.06, 0.185, 0.325), m["iron"], 0.006) for sx in (-1, 1)]
    for i, x in enumerate(at):
        for sx in (-1, 1):
            X = x + sx * 0.115
            sk = W.M(f"stockskin{i}", ((0.52, 0.34, 0.22), (0.62, 0.42, 0.27))[i % 2])
            o.append(W.cone((X, 0, 0.168), 0.078, 0.078, 0.176, dk, rot=(math.pi / 2, 0, 0), name=n + "_hole", bevel=0.0))
            o.append(W.ball((X, -0.135, 0.168), 1.0, sk, scale=(0.054, 0.085, 0.064), seg=24, name=n + "_foot"))
            o.append(_balls(W, n + "_toes", [((X + (k - 2) * 0.021, -0.212 + 0.006 * abs(k - 1.6), 0.190 - 0.006 * abs(k - 2)), (0.0125, 0.016, 0.0135), None) for k in range(5)], sk, 12, 8))
    return o + [_grp(n + "_lid", lid)]


def stocks_pose(root, u):
    for o in root.children:
        if "_lid" in o.name:
            o.location.y, o.location.z, o.rotation_euler.y = -0.47 * u, 0.50 * math.sin(math.pi * u) - 0.17 * u, 0.10 * u


def p_bargate(m, rng, W, kit, n, w=0.80, h=1.86, side=1, count=6):
    """One leaf of a barred prison door. The origin is its hinge, on the floor; the leaf runs to +X (side=1) or -X (side=-1)."""
    o = [W.rod((side * (0.03 + (w - 0.06) * i / (count - 1)), 0, 0.05), (side * (0.03 + (w - 0.06) * i / (count - 1)), 0, h - 0.02), 0.022, m["iron"], name=n + "_bar") for i in range(count)]
    o += [kit.box(n + "_rail", (side * w / 2, 0, z), (w, 0.050, 0.070), m["iron"], 0.010) for z in (0.06, 0.92, h - 0.04)]
    return o + [kit.box(n + "_lock", (side * (w - 0.10), -0.045, 0.92), (0.15, 0.050, 0.17), W.M("ironrust", (0.46, 0.30, 0.22), rough=0.6), 0.012), W.ball((side * (w - 0.10), -0.072, 0.92), 0.020, m["pupil"], seg=14, name=n + "_keyhole")]


def p_note(m, rng, W, kit, n, two=False, col=(1.0, 0.82, 0.42)):
    """A music note made of clay; origin in its middle."""
    c = W.M("noteclay", col, emit=(1.0, 0.68, 0.26), strength=0.55, clay=0.4)
    o = []
    for x in ((-0.055, 0.055) if two else (0.0,)):
        o += [W.ball((x, 0, -0.075), 1.0, c, scale=(0.036, 0.022, 0.027), rot=(0, -0.4, 0), seg=20, name=n + "_head"), W.rod((x + 0.031, 0, -0.07), (x + 0.031, 0, 0.085), 0.0075, c, name=n + "_stem")]
    o.append(W.rod((-0.024, 0, 0.082), (0.086, 0, 0.082), 0.013, c, name=n + "_beam") if two else W.ball((0.056, 0, 0.056), 1.0, c, scale=(0.033, 0.010, 0.014), rot=(0, 0.7, 0), seg=16, name=n + "_flag"))
    return o


def p_ox(m, rng, W, kit, n, thin=False, col=(0.60, 0.36, 0.20), blaze=True):
    """An ox, or (thin=True) one that has not eaten for a long time. Looks to -Y."""
    D, L, h = W.M(n.split("_x")[0] + "_hide", col), W.M("oxcream", (0.93, 0.87, 0.76)), W.M("oxhorn", (0.86, 0.79, 0.62), rough=0.5)
    b, z = (0.66 if thin else 1.0), 0.60
    o = [W.ball((0, 0.10, z), 0.27, D, scale=(0.98 * b, 1.72, 0.96 * (0.80 if thin else 1)), name=n + "_body"), W.ball((0, -0.26, z + 0.07), 0.20, D, scale=(0.95 * b, 1.0, 1.05), name=n + "_chest"),
         W.ball((0, 0.44, z + 0.02), 0.20, D, scale=(1.0 * b, 0.95, 1.0), name=n + "_rump"), W.rod((0, -0.30, z + 0.08), (0, -0.48, z + 0.18), 0.115 * (0.75 if thin else 1), D, name=n + "_neck"),
         W.ball((0, -0.58, z + 0.20), 0.150, D, scale=(0.92, 1.20, 0.98), rot=(0.30, 0, 0), name=n + "_head"), W.ball((0, -0.735, z + 0.115), 0.098, L, scale=(1.12, 0.82, 0.86), name=n + "_muzzle"),
         W.rod((0, 0.61, z + 0.10), (0, 0.70, 0.26), 0.018, D, name=n + "_tail"), W.ball((0, 0.705, 0.23), 0.040, m["mane2"], scale=(0.9, 0.9, 1.5), seg=16, name=n + "_tuft")]
    if blaze:
        o.append(W.ball((0, -0.652, z + 0.262), 1.0, L, scale=(0.034, 0.075, 0.062), rot=(0.30, 0, 0), seg=20, name=n + "_blaze"))
    if thin:
        o += [_tubes(W, n + "_ribs", [((sx * (0.158 + 0.018 * math.sin(math.pi * k / 7)), y, z + 0.13 - 0.038 * k), (sx * (0.158 + 0.018 * math.sin(math.pi * (k + 1) / 7)), y, z + 0.13 - 0.038 * (k + 1)), 0.011) for sx in (-1, 1) for y in (-0.08, 0.02, 0.12, 0.22) for k in range(7)], D)]
    else:
        o += [_balls(W, n + "_patch", [((0.215, 0.10, z + 0.09), (0.07, 0.15, 0.12), None), ((-0.215, 0.26, z + 0.03), (0.07, 0.12, 0.13), None), ((-0.10, -0.02, z + 0.215), (0.12, 0.12, 0.050), None)], L, 20, 12)]
    for sx in (-1, 1):
        o.append(_tubes(W, n + "_horn", [((sx * 0.085, -0.53, z + 0.325), (sx * 0.165, -0.545, z + 0.355), 0.026), ((sx * 0.162, -0.545, z + 0.354), (sx * 0.200, -0.565, z + 0.425), 0.019), ((sx * 0.199, -0.565, z + 0.422), (sx * 0.196, -0.585, z + 0.480), 0.011)], h))
        o.append(W.ball((sx * 0.185, -0.50, z + 0.255), 1.0, D, scale=(0.080, 0.028, 0.044), rot=(0, sx * 0.25, 0), seg=20, name=n + "_ear"))
        o += [W.ball((sx * 0.098, -0.680, z + 0.235), 0.026, m["pupil"], seg=16, name=n + "_eye"), W.ball((sx * 0.098 - 0.006, -0.702, z + 0.247), 0.0065, m["spark"], seg=10, name=n + "_spk"), W.ball((sx * 0.042, -0.812, z + 0.128), 0.014, m["mouth"], scale=(1, 0.5, 1), seg=12, name=n + "_nostril")]
        for y in (-0.22, 0.40):
            r = 0.043 if thin else 0.062
            o += [W.rod((sx * 0.135 * (0.8 if thin else 1), y, 0.0), (sx * 0.135 * (0.8 if thin else 1), y, 0.50), r, D, name=n + "_leg"), W.ball((sx * 0.135 * (0.8 if thin else 1), y - 0.012, 0.030), r + 0.008, m["mane2"], scale=(1, 1.15, 0.62), seg=16, name=n + "_hoof")]
    return o


def p_oxrow(m, rng, W, kit, n, count=7, thin=False, col=(0.60, 0.36, 0.20), s=0.62):
    """Seven of them, two, three and two, all turned to the camera and a little to one side."""
    b = _merge(W, n + "_one", p_ox(m, rng, W, kit, n + "_x", thin=thin, col=col, blaze=not thin))
    o = []
    for i in range(count):
        q = _again(b, f"{n}_ox{i}")
        q.location = (*((-0.42, -0.62), (0.36, -0.66), (-0.80, 0.12), (0.0, 0.06), (0.80, 0.14), (-0.42, 0.82), (0.42, 0.86))[i], 0)
        q.scale = (s, s, s)
        q.rotation_euler.z = 0.42 + 0.20 * math.sin(i * 2.3)
        o.append(q)
    return o


def p_grasstuft(m, rng, W, kit, n, count=70, r=0.34, h=0.26):
    """Tall soft grass to graze on."""
    q = [((R * math.cos(a), 0.72 * R * math.sin(a), H * 0.46), (0.0105, 0.0085, H * 0.54), (0.26 * math.sin(i * 1.7), 0.30 * math.sin(i * 2.9), 0)) for i in range(count) for R, a, H in ((r * math.sqrt((i + 0.5) / count), i * 2.39996, h * rng.uniform(0.62, 1.1)),)]
    return [_balls(W, n + "_a", q[::2], W.M("grazeA", (0.42, 0.60, 0.22)), 8, 7), _balls(W, n + "_b", q[1::2], W.M("grazeB", (0.52, 0.70, 0.28)), 8, 7)]


def p_wildhair(m, rng, W, kit, n, col=(0.24, 0.17, 0.12), L=0.46):
    """Hair and beard nobody has cut for years, with bits of grass in it. Origin = the middle of the head that wears it."""
    a_, b_ = W.M("wildA", col), W.M("wildB", tuple(1.45 * c for c in col))
    st = [[], []]
    for i in range(96):
        a = math.radians(62 + 236 * ((i * 0.618034) % 1.0))           # 0 = the face
        k = L * rng.uniform(0.62, 1.05)
        e0 = rng.uniform(0.05, 0.55)
        p = [(0.196 * math.sin(e) * math.sin(a), 0.030 - 0.190 * math.sin(e) * math.cos(a), 0.034 + 0.178 * math.cos(e)) for e in (e0, 0.95, 1.45)]
        x, y, z = p[-1]
        f = rng.uniform(1.10, 1.34)
        p += [(x * (1 + (f - 1) * u) + 0.014 * math.sin(i + 5 * u), (y - 0.03) * (1 + (f - 1) * u) + 0.03 + 0.012 * math.cos(2 * i + 4 * u), z - k * u) for u in (0.35, 0.7, 1.0)]
        st[i % 2] += [(p[j], p[j + 1], (0.027, 0.027, 0.024, 0.018, 0.010)[j]) for j in range(5)]
    for i in range(30):
        x = 0.115 * math.sin(i * 2.4)
        k = 0.30 * rng.uniform(0.6, 1.0) * (1 - 2.4 * abs(x) ** 1.2)
        y0 = -0.150 + 1.6 * x * x
        p = [(x, y0, -0.080), (x * 1.12, y0 - 0.028, -0.080 - 0.5 * k), (x * 1.02 + 0.010 * math.sin(3 * i), y0 - 0.016, -0.080 - k)]
        st[i % 2] += [(p[0], p[1], 0.022), (p[1], p[2], 0.013)]
    bits = [((0.205 * math.sin(a), 0.03 - 0.200 * math.cos(a), z), (0.0065, 0.0065, 0.045), (1.1 * math.sin(3 * a), 1.0 * math.cos(5 * a), a)) for a, z in ((1.5, 0.05), (2.0, -0.12), (3.5, 0.08), (4.4, -0.06), (4.75, 0.10), (1.25, -0.20))]
    return [_tubes(W, n + "_a", st[0], a_, 8), _tubes(W, n + "_b", st[1], b_, 8), _balls(W, n + "_grass", bits, W.M("grazeB", (0.52, 0.70, 0.28)), 8, 6)]


def p_claws(m, rng, W, kit, n):
    """Long nails, on a hand (held; they point down)."""
    c = W.M("clawm", (0.88, 0.80, 0.62), rough=0.5)
    return [_tubes(W, n + "_c", [s for k in range(4) for x in ((k - 1.5) * 0.030,) for s in (((x, -0.030, -0.030), (x * 1.15, -0.044, -0.075), 0.0115), ((x * 1.15, -0.044, -0.074), (x * 1.1, -0.036, -0.118), 0.0065))], c)]


def p_vine(m, rng, W, kit, n, L=1.70, h=0.86):
    """A piece of a vineyard row: posts, a wire, a twisted trunk, leaves and dark grapes. It runs along X."""
    wd, lf, l2 = W.M("vinewood", (0.40, 0.27, 0.18), rough=0.95), W.M("vineleaf", (0.36, 0.56, 0.20)), W.M("vineleaf2", (0.50, 0.66, 0.26))
    o = [W.rod((sx * (L / 2 - 0.05), 0, 0), (sx * (L / 2 - 0.05), 0, h + 0.10), 0.024, m["plank"], name=n + "_post") for sx in (-1, 1)]
    o.append(_tubes(W, n + "_wire", [((-L / 2 + 0.05, 0, z), (L / 2 - 0.05, 0, z), 0.008) for z in (h * 0.62, h)], wd))
    tr = []
    for x0 in (-L / 4, L / 4):
        p = [(x0 + 0.035 * math.sin(k * 1.3), 0.02 * math.cos(k * 1.7), h * 0.95 * k / 7) for k in range(8)]
        tr += [(a, b, 0.034 - 0.0028 * k) for k, (a, b) in enumerate(zip(p, p[1:]))]
        for sx in (-1, 1):
            q = [(x0 + sx * L * 0.24 * k / 6, 0.02 * math.sin(k * 2.0 + x0), h * 0.92 + 0.045 * math.sin(k * 1.4)) for k in range(7)]
            tr += [(a, b, 0.017 - 0.0015 * k) for k, (a, b) in enumerate(zip(q, q[1:]))]
    o.append(_tubes(W, n + "_trunk", tr, wd))
    lv = [((rng.uniform(-L / 2 + 0.08, L / 2 - 0.08), rng.uniform(-0.115, 0.105), h * rng.uniform(0.60, 1.16)), (rng.uniform(0.050, 0.078), 0.017, rng.uniform(0.045, 0.066)), (rng.uniform(-0.7, 0.3), rng.uniform(-0.7, 0.7), rng.uniform(-0.6, 0.6))) for _ in range(96)]
    o += [_balls(W, n + "_leafA", lv[::2], lf, 12, 8), _balls(W, n + "_leafB", lv[1::2], l2, 12, 8)]
    gr = []
    for i in range(6):
        gx, gz = -L / 2 + 0.17 + (L - 0.34) * i / 5, h * (0.60 + 0.07 * (i % 2))
        gr += [((gx + 0.046 * (1 - k / 5.5) * math.cos(j * 2.1 + k), -0.110 + 0.036 * (1 - k / 5.5) * math.sin(j * 2.1 + k), gz - 0.034 * k), (0.0255,) * 3, None) for k in range(5) for j in range(3 if k < 4 else 1)]
    return o + [_balls(W, n + "_grape", gr, m["grape"], 14, 9)]


def p_grapebasket(m, rng, W, kit, n):
    """A basket heaped with grapes."""
    g = [((0.155 * math.sqrt((i + 0.5) / 46) * math.cos(i * 2.4), 0.155 * math.sqrt((i + 0.5) / 46) * math.sin(i * 2.4), 0.150 + 0.075 * (1 - (i + 0.5) / 46)), (0.030,) * 3, None) for i in range(46)]
    return p_openbasket(m, rng, W, kit, n) + [_balls(W, n + "_grape", g, m["grape"], 16, 10)]


MOTLEY = ((0.70, 0.17, 0.14), (0.95, 0.72, 0.26), (0.16, 0.42, 0.50), (0.93, 0.88, 0.76), (0.44, 0.20, 0.44), (0.34, 0.52, 0.24), (0.88, 0.46, 0.18))


def p_motley(m, rng, W, kit, n, h=0.66):
    """Joseph's coat of many colours, worn like the cloak: the origin is at the wearer's shoulders."""
    nu, nv, vs = 84, 16, []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            a = math.radians(20 + 320 * i / nu)
            r = 0.232 + 0.165 * v ** 0.85 + 0.014 * v * math.sin(a * 9 + 2 * v)
            vs.append((r * math.sin(a), -r * math.cos(a) * 0.95 + 0.012, 0.075 - 0.02 * math.cos(a) - h * v))
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = _mesh(W, n + "_cloth", vs, fs, W.M("motley0", MOTLEY[0]))
    for i, c in enumerate(MOTLEY[1:]):
        o.data.materials.append(W.M(f"motley{i + 1}", c))
    for k, p in enumerate(o.data.polygons):
        j, i = divmod(k, nu)
        p.material_index = 1 if j in (0, nv - 1) else (i // 6) % 7
    q = o.modifiers.new("t", "SOLIDIFY")
    q.thickness = 0.022
    return [o]


def p_cistern(m, rng, W, kit, n, w=3.6, h=1.50, r=0.50):
    """A slice through the ground with a deep dry well in it. z = 0 is the ground people stand on; the floor of the well is at z = -h."""
    e1, e2, dk, st = W.M("earth1", (0.44, 0.29, 0.18)), W.M("earth2", (0.34, 0.215, 0.13)), W.M("pitdark", (0.085, 0.058, 0.045), rough=1.0), m["rock"]
    o, side = [], w / 2 - r
    for sx in (-1, 1):
        x = sx * (r + side / 2)
        o += [kit.box(n + "_turf", (x, 0.45, -0.045), (side, 1.5, 0.11), W.M("turf", (0.42, 0.50, 0.20)), 0.030), kit.box(n + "_top", (x, 0.47, -0.32), (side - 0.02, 1.45, 0.50), e1, 0.02), kit.box(n + "_low", (x, 0.47, -0.54 - (h - 0.44) / 2), (side - 0.02, 1.45, h - 0.44), e2, 0.02)]
        o.append(_balls(W, n + "_stone", [((sx * (r + 0.02 + 0.035 * math.sin(k * 2.2)), -0.225, -0.13 - (h - 0.10) * k / 8), (0.085 + 0.022 * math.sin(k * 1.9), 0.075, (h - 0.1) / 17), (0, 0.12 * math.sin(k * 3.1), 0)) for k in range(9)], st, 20, 13))
    o += [kit.box(n + "_turf", (0, 0.98, -0.045), (2 * r + 0.1, 0.44, 0.11), W.M("turf", (0.42, 0.50, 0.20)), 0.030), kit.box(n + "_back", (0, 0.98, -h / 2 - 0.06), (2 * r + 0.1, 0.42, h), dk, 0.0), kit.box(n + "_floor", (0, 0.35, -h - 0.04), (2 * r + 0.1, 1.25, 0.10), e2, 0.0)]
    o.append(_balls(W, n + "_rim", [((1.10 * r * math.cos(a), 0.36 + 0.52 * math.sin(a), 0.035), (0.115, 0.085, 0.065), (0, 0, a)) for a in [math.radians(-28 + 236 * k / 12) for k in range(13)]], st, 20, 13))
    o.append(_balls(W, n + "_blade", [((x, -0.295 + 0.03 * math.sin(i * 2.1), 0.022), (0.009, 0.007, 0.050), (0.2 * math.sin(i), 0.25 * math.sin(i * 1.7), 0)) for i in range(120) for x in (-w / 2 + 0.03 + i * w / 120,) if abs(x) > r + 0.03], W.M("turf2", (0.36, 0.46, 0.17)), 8, 6))
    return o + [_balls(W, n + "_pebble", [((rng.uniform(-r + 0.08, r - 0.08), rng.uniform(-0.18, 0.1), -h + 0.03), (0.032, 0.028, 0.020), None) for _ in range(9)], st, 12, 8)]


def p_crutch(m, rng, W, kit, n, h=0.72):
    """A crutch. The origin is the grip; it stands on the floor h below."""
    w = m["plank"]
    return [W.rod((0, 0, -h + 0.012), (0, 0, 0.20), 0.019, w, name=n + "_pole"), W.rod((-0.075, 0, 0.215), (0.075, 0, 0.215), 0.026, W.M("crutchwrap", (0.62, 0.44, 0.30)), name=n + "_pad"), W.rod((-0.05, 0, 0.0), (0.05, 0, 0.0), 0.016, w, name=n + "_grip")]


def _axehead(m, W, n):
    """An iron axe head: the edge to -X, the socket at the origin."""
    p = [(0.050, 0.046), (0.0, 0.050), (-0.055, 0.052), (-0.150, 0.098), (-0.172, 0.0), (-0.150, -0.098), (-0.055, -0.052), (0.0, -0.050), (0.050, -0.046)]
    th = [0.030, 0.034, 0.026, 0.005, 0.003, 0.005, 0.026, 0.034, 0.030]
    k = len(p)
    vs = [(x, sy * t, z) for sy in (-1, 1) for (x, z), t in zip(p, th)]
    fs = [tuple(range(k)), tuple(reversed(range(k, 2 * k)))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]
    o = _mesh(W, n + "_iron", vs, fs, W.M("axeiron", (0.50, 0.52, 0.56), rough=0.35, clay=0.2))
    for q in o.data.polygons:
        q.use_smooth = False
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.006, 2
    e = _tubes(W, n + "_edge", [((-0.151, 0, 0.094), (-0.170, 0, 0.0), 0.0075), ((-0.170, 0, 0.0), (-0.151, 0, -0.094), 0.0075)], W.M("axeedge", (0.86, 0.88, 0.92), rough=0.25, clay=0.1))
    return [o, e]


def p_axehead(m, rng, W, kit, n):
    return _axehead(m, W, n)


def p_axe(m, rng, W, kit, n, head=True, L=0.62):
    """An axe, or only its handle. The origin is where it is held; the head is up (z = L - 0.12), the edge to -X."""
    o = [W.rod((0, 0, -0.12), (0, 0, L - 0.05), 0.020, m["plank"], name=n + "_handle"), W.ball((0, 0, -0.12), 0.027, m["plank"], seg=16, name=n + "_knob")]
    return o + ([_at(q, (0, 0, L - 0.12)) for q in _axehead(m, W, n)] if head else [])


def p_trunk(m, rng, W, kit, n, h=2.5, r=0.17, cut=0.62):
    """A tree by the river with a fresh notch in it, on its left (-X) side."""
    b1, b2, w = W.M("barkA", (0.40, 0.27, 0.18), rough=0.95), W.M("barkB", (0.32, 0.21, 0.14), rough=0.95), W.M("freshwood", (0.90, 0.72, 0.46))
    o = [_lathe(W, n + "_stem", [(r * 1.45, 0.0), (r * 1.18, 0.10), (r, 0.30), (r * 0.94, h * 0.6), (r * 0.80, h), (0.001, h)], b1, 40)]
    o.append(_tubes(W, n + "_bark", [((r * f * math.cos(a), r * f * math.sin(a), z), (r * f * math.cos(a + 0.05), r * f * math.sin(a + 0.05), z + l), 0.012) for i in range(44) for a, z, l in ((i * 2.4, 0.16 + (h - 0.7) * ((i * 0.618) % 1), rng.uniform(0.16, 0.34)),) for f in (0.99 - 0.05 * z / h,)], b2, 8))
    o.append(W.ball((-r * 0.86, -0.03, cut), 1.0, w, scale=(0.105, 0.150, 0.085), seg=28, name=n + "_notch"))
    lf = [((0.46 * math.cos(a) * q, 0.36 * math.sin(a) * q, h + 0.05 + z), (0.30, 0.27, 0.23), (0, 0, a)) for a, q, z in ((0.3, 1, 0.0), (1.6, 0.9, 0.1), (2.8, 1, -0.02), (4.0, 0.95, 0.06), (5.3, 1, 0.02), (0.9, 0.45, 0.30), (3.6, 0.45, 0.32))]
    return o + [_balls(W, n + "_crown", lf, W.M("rivertree", (0.38, 0.54, 0.25)), 28, 18), _balls(W, n + "_chips", [((-0.30 - 0.05 * (i % 4), -0.20 + 0.045 * i, 0.014), (0.028, 0.017, 0.008), (0.2 * i, 0.1, i)) for i in range(9)], w, 10, 7)]


def p_riverslice(m, rng, W, kit, n, w=4.0, h=1.10, bank=-0.42):
    """A slice through river and bank: grass and earth left of x = bank, water to its right, open to the camera. z = 0 is the ground and the water's face."""
    e1, e2 = W.M("earth1", (0.44, 0.29, 0.18)), W.M("earth2", (0.34, 0.215, 0.13))
    x0, x1 = -w / 2, w / 2
    lw, cx = bank - x0, (bank + x0) / 2
    o = [kit.box(n + "_turf", (cx, 0.45, -0.045), (lw, 1.5, 0.11), W.M("turf", (0.42, 0.50, 0.20)), 0.030), kit.box(n + "_top", (cx, 0.47, -0.32), (lw - 0.02, 1.45, 0.50), e1, 0.02), kit.box(n + "_low", (cx, 0.47, -0.54 - (h - 0.44) / 2), (lw - 0.02, 1.45, h - 0.44), e2, 0.02)]
    ww, wx = x1 - bank, (x1 + bank) / 2
    deep = [W.M(f"riverdeep{i}", c, emit=e, strength=0.35, clay=0.2) for i, (c, e) in enumerate((((0.34, 0.62, 0.70), (0.20, 0.46, 0.56)), ((0.24, 0.50, 0.62), (0.12, 0.34, 0.48)), ((0.16, 0.38, 0.52), (0.07, 0.24, 0.38)), ((0.11, 0.28, 0.42), (0.04, 0.16, 0.28))))]
    for i, d in enumerate(deep):
        z1, z0 = -h * i / 4 - 0.02, -h * (i + 1) / 4 - 0.02
        o.append(kit.box(n + "_deep", (wx, 0.62, (z0 + z1) / 2), (ww, 0.04, z1 - z0 + 0.002), d, 0.0))
    o += [kit.box(n + "_face", (wx, 0.92, -0.012), (ww, 0.62, 0.030), m["lake"], 0.006), kit.box(n + "_line", (wx, 0.600, -0.004), (ww, 0.035, 0.022), m["foam"], 0.006)]
    o.append(kit.box(n + "_bed", (wx, 0.18, -h - 0.05), (ww, 0.95, 0.16), W.M("jmud", (0.36, 0.25, 0.16)), 0.03))
    o.append(_balls(W, n + "_stones", [((bank + 0.18 + 0.30 * i, 0.36 + 0.14 * math.sin(i * 2.6), -h + 0.05), (0.095 + 0.03 * math.sin(i * 1.9), 0.075, 0.055), (0, 0, i)) for i in range(8)], m["rock2"], 20, 13))
    wd = [((x + 0.030 * math.sin(k * 0.9 + x * 7), 0.48, -h + 0.02 + 0.085 * k), (x + 0.030 * math.sin((k + 1) * 0.9 + x * 7), 0.48, -h + 0.02 + 0.085 * (k + 1)), 0.014 - 0.0017 * k) for x in (bank + 0.12, bank + 0.22, 1.02, 1.12, 1.24, 1.66) for k in range(5)]
    o.append(_tubes(W, n + "_weed", wd, W.M("riverweed", (0.28, 0.48, 0.24))))
    return o + [_balls(W, n + "_blade", [((x, -0.295 + 0.03 * math.sin(i * 2.1), 0.022), (0.009, 0.007, 0.050), (0.2 * math.sin(i), 0.25 * math.sin(i * 1.7), 0)) for i in range(70) for x in (x0 + 0.03 + i * (lw - 0.04) / 70,)], W.M("turf2", (0.36, 0.46, 0.17)), 8, 6)]


def p_goldhill(m, rng, W, kit, n, r=1.0, h=0.95, count=420):
    """A mountain of gold coins."""
    prof = [(r * (1 - (i / 14) ** 1.25) + 0.001, h * (i / 14) ** 0.92) for i in range(15)]
    o = [_lathe(W, n + "_core", prof, W.M("golddeep", (0.72, 0.48, 0.14), rough=0.5), 48)]
    q = []
    for i in range(count):
        u, a = (i + 0.5) / count, i * 2.39996
        k = (1 - math.sqrt(u)) ** 0.95
        R = r * (1 - k ** 1.25) * rng.uniform(0.985, 1.03)
        q.append(((R * math.cos(a), R * math.sin(a), h * k ** 0.92 + 0.012), (0.066, 0.066, 0.012), (rng.uniform(-0.5, 0.5) - 0.55 * math.sin(a), rng.uniform(-0.5, 0.5) + 0.55 * math.cos(a), a)))
    return o + [_balls(W, n + "_coins", q, m["gold"], 20, 8)]


def p_halfloaf(m, rng, W, kit, n, side=1):
    """Half of a round loaf, broken: the crumb looks to -X (side=1) or +X (side=-1). Two of them make a whole one."""
    nu, nv, r = 18, 22, 0.115
    vs = [(side * r * math.sin(math.pi * j / nv) * math.sin(math.pi * i / nu), -r * math.sin(math.pi * j / nv) * math.cos(math.pi * i / nu), 0.62 * r * math.cos(math.pi * j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    c = W.M("crumb", (0.97, 0.90, 0.74), rough=1.0)
    return [_mesh(W, n + "_crust", vs, fs, m["bread"]), W.ball((side * 0.004, 0, 0), 1.0, c, scale=(0.012, r * 0.97, 0.60 * r), seg=32, name=n + "_crumb"), _balls(W, n + "_hole", [((-side * 0.004, 0.028 * (i % 4 - 1.5), 0.022 * (i // 4 - 1)), (0.0065, 0.009, 0.007), None) for i in range(12)], W.M("crumb2", (0.86, 0.74, 0.52)), 10, 7)]


def p_threefloors(m, rng, W, kit, n, w=2.1, d=1.2, f=1.15):
    """A tall narrow house in a town, three floors, seen from the street. The third window stands wide open and lit (its sill: x = 0.30, z = 2 f + 0.36)."""
    h = 3 * f
    lit = W.M("loftglow", (1.0, 0.72, 0.42), emit=(1.0, 0.52, 0.20), strength=1.5, clay=0)
    dim = W.M("nightwin", (0.10, 0.12, 0.24), emit=(0.10, 0.14, 0.32), strength=0.4, clay=0)
    o = [kit.box(n + "_walls", (0, d / 2, h / 2), (w, d, h), m["wall"], 0.03), kit.box(n + "_roof", (0, d / 2, h + 0.05), (w + 0.16, d + 0.16, 0.12), m["roof"], 0.03)]
    o += [kit.box(n + "_band", (0, -0.015, k * f), (w + 0.05, 0.05, 0.07), m["roof"], 0.012) for k in (1, 2)]
    o.append(_balls(W, n + "_bump", [((-w / 2 + 0.10 + i * (w - 0.2) / 7, -0.03, h + 0.13), (0.055,) * 3, None) for i in range(8)], m["roof"], 16, 10))
    o += [kit.box(n + "_door", (-0.42, -0.012, 0.36), (0.42, 0.05, 0.72), m["door"], 0.02), kit.box(n + "_step", (-0.42, -0.12, 0.02), (0.60, 0.24, 0.05), m["marble"], 0.012)]
    for x, k, a in ((0.42, 0, dim), (-0.55, 1, dim), (0.45, 1, dim), (-0.55, 2, lit)):
        o += [kit.box(n + "_win", (x, -0.004, k * f + 0.62), (0.34, 0.03, 0.42), a, 0.006), kit.box(n + "_barv", (x, -0.022, k * f + 0.62), (0.026, 0.03, 0.42), m["door"], 0.004), kit.box(n + "_sill", (x, -0.04, k * f + 0.385), (0.46, 0.10, 0.045), m["door"], 0.008)]
    o += [kit.box(n + "_open", (0.30, -0.004, 2 * f + 0.66), (0.62, 0.03, 0.60), lit, 0.006), kit.box(n + "_osill", (0.30, -0.10, 2 * f + 0.335), (0.78, 0.24, 0.05), m["door"], 0.010)]
    o += [kit.box(n + "_shutter", (0.30 + sx * 0.475, -0.055, 2 * f + 0.66), (0.31, 0.035, 0.62), m["plank"], 0.010, rot=-sx * 0.35) for sx in (-1, 1)]
    ld = bpy.data.lights.new(n + "_light", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = 9, (1.0, 0.60, 0.28), 0.15
    lo = bpy.data.objects.new(n + "_light", ld)
    lo.location = (0.30, -0.42, 2 * f + 0.80)
    bpy.context.collection.objects.link(lo)
    return o + [lo]


def p_loft(m, rng, W, kit, n, w=3.5, d=2.2, h=1.90, x0=-0.42, x1=0.42, z0=0.62, z1=1.52):
    """The upper room, open to the camera, with a big window in its back wall: nothing is behind it but the night. Origin: middle of the floor."""
    t, y = 0.12, d / 2
    a = m["wall"]
    o = [kit.box(n + "_back", ((x0 - w / 2) / 2, y, h / 2), (x0 + w / 2, t, h), a, 0.0), kit.box(n + "_back", ((x1 + w / 2) / 2, y, h / 2), (w / 2 - x1, t, h), a, 0.0), kit.box(n + "_under", ((x0 + x1) / 2, y, z0 / 2), (x1 - x0, t, z0), a, 0.0), kit.box(n + "_above", ((x0 + x1) / 2, y, (z1 + h) / 2), (x1 - x0, t, h - z1), a, 0.0)]
    o += [kit.box(n + "_side", (sx * (w / 2 - 0.05), 0, h / 2), (0.10, d, h), a, 0.02) for sx in (-1, 1)] + [kit.box(n + "_floor", (0, -0.25, 0.005), (w - 0.05, d + 0.5, 0.03), m["wall2"], 0.01), kit.box(n + "_roof", (0, 0, h + 0.045), (w + 0.14, d + 0.14, 0.09), m["roof"], 0.012)]
    o += [kit.box(n + "_sill", ((x0 + x1) / 2, y - 0.05, z0 + 0.010), (x1 - x0 + 0.16, 0.30, 0.055), m["door"], 0.010), kit.box(n + "_head", ((x0 + x1) / 2, y - 0.075, z1 + 0.03), (x1 - x0 + 0.16, 0.05, 0.07), m["door"], 0.010)]
    o += [kit.box(n + "_frame", (x, y - 0.075, (z0 + z1) / 2), (0.06, 0.05, z1 - z0), m["door"], 0.010) for x in (x0 - 0.035, x1 + 0.035)]
    return o + [W.rod((-w / 2 + 0.35 + i * (w - 0.7) / 4, -d / 2 - 0.10, h - 0.045), (-w / 2 + 0.35 + i * (w - 0.7) / 4, d / 2, h - 0.045), 0.038, m["plank"], name=n + "_beam") for i in range(5)]


def p_dialstairs(m, rng, W, kit, n, steps=10, run=0.285, rise=0.115, d=0.95):
    """Ahaz's sundial: ten steps climbing to the right beside a tall pillar. dial_pose(root, u): u steps lie in the shadow, counted from the left."""
    st = [W.M("dialA", (0.92, 0.84, 0.68)), W.M("dialB", (0.85, 0.75, 0.58))]
    sh = W.M("dialshade", (0.20, 0.17, 0.27), rough=1.0)
    x0 = -steps * run / 2
    o = []
    for i in range(steps):
        x, z = x0 + (i + 0.5) * run, (i + 1) * rise
        o.append(kit.box(f"{n}_s", (x, 0, z / 2), (run, d, z), st[i % 2], 0.008))
        o.append(_grp(f"{n}_shade{i:02d}", [kit.box(f"{n}_tread", (run / 2, 0, z + 0.004), (run + 0.004, d + 0.006, 0.010), sh, 0.0), kit.box(f"{n}_front", (run / 2, -d / 2 - 0.004, z / 2 + 0.004), (run + 0.004, 0.010, z), sh, 0.0)], (x0 + i * run, 0, 0)))
    px = x0 - 0.26
    return o + [kit.box(n + "_foot", (px, 0, 0.09), (0.44, 0.44, 0.18), m["marble"], 0.02), W.cone((px, 0, 0.98), 0.145, 0.105, 1.62, m["marble"], name=n + "_pillar", bevel=0.012), W.cone((px, 0, 1.88), 0.125, 0.004, 0.22, m["gold"], name=n + "_tip", bevel=0.0), W.cone((px, 0, 1.79), 0.135, 0.135, 0.045, m["gold"], name=n + "_ring", bevel=0.008)]


def dial_pose(root, u):
    for o in root.children:
        if "_shade" in o.name:
            k = min(1.0, max(0.0, u - int(o.name.split("_shade")[1][:2])))
            o.scale = (max(k, 0.0001), 1.0 if k > 0 else 0.0, 1.0 if k > 0 else 0.0)


def p_folded(m, rng, W, kit, n):
    """Grave linen, folded, and the napkin in a place by itself."""
    c = m["linen"]
    o = [W.ball((-0.10, 0, 0.022 + 0.036 * i), 1.0, c, scale=(0.200 - 0.008 * i, 0.135 - 0.004 * i, 0.024), rot=(0, 0, 0.03 * (-1) ** i), seg=36, name=n + "_fold") for i in range(4)]
    return o + [W.rod((0.27, -0.09, 0.040), (0.27, 0.09, 0.040), 0.040, c, name=n + "_napkin"), W.ball((0.27, -0.092, 0.040), 0.026, W.M("linen2", (0.80, 0.76, 0.68)), scale=(1, 0.2, 1), seg=20, name=n + "_end")]


def p_tombroom(m, rng, W, kit, n, w=2.9, d=1.7, h=1.75):
    """Inside the empty tomb: rock walls and a stone bench. Open to the camera; the origin is the middle of the floor, the bench's top at z = 0.46."""
    a, b = W.M("tombrock", (0.62, 0.50, 0.39), rough=0.95), W.M("tombrock2", (0.54, 0.42, 0.33), rough=0.95)
    vs, nu, nv = [], 60, 18                                     # one vaulted shell: side, back, side
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            an = math.pi * u
            x, y = -w / 2 * math.copysign(abs(math.cos(an)) ** 0.55, math.cos(an)), d / 2 * (-1 + 2 * math.sin(an) ** 0.55)
            q = 1 - 0.42 * max(0.0, v - 0.45) ** 1.6
            k = 0.05 * _lump((x * 1.0, y, v * h), 2.6)
            vs.append((x * q * (1 - k), y * q - k, h * v))
    fs = [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1) for j in range(nv) for i in range(nu)]
    o = [_mesh(W, n + "_shell", vs, fs, a), kit.box(n + "_floor", (0, -0.15, 0.004), (w, d + 0.5, 0.03), b, 0.01), kit.box(n + "_roof", (0, 0.05, h + 0.02), (w * 0.95, d, 0.10), b, 0.02)]
    return o + [kit.box(n + "_bench", (0, 0.36, 0.23), (1.75, 0.60, 0.46), b, 0.045)]


def p_chair(m, rng, W, kit, n):
    """A guest's chair at a king's table: seat at z = 0.30, looks to -Y."""
    w, r = m["chestwood"], m["red"]
    o = [kit.box(n + "_seat", (0, 0, 0.275), (0.44, 0.40, 0.05), w, 0.012), kit.box(n + "_pad", (0, 0, 0.312), (0.38, 0.34, 0.035), r, 0.014), kit.box(n + "_rest", (0, 0.20, 0.72), (0.44, 0.05, 0.80), w, 0.016), kit.box(n + "_cloth", (0, 0.170, 0.76), (0.32, 0.02, 0.56), r, 0.012)]
    o += [kit.box(n + "_leg", (sx * 0.185, sy * 0.165, 0.125), (0.05, 0.05, 0.25), w, 0.008) for sx in (-1, 1) for sy in (-1, 1)]
    return o + [W.ball((sx * 0.20, 0.20, 1.14), 0.038, m["gold"], seg=20, name=n + "_knob") for sx in (-1, 1)]


def p_seapath(m, rng, W, kit, n, gap=0.62, h=2.1, folk=True):
    """The sea standing up on both sides of a dry path, seen from the shore; a few people on their way through."""
    wat, lt = W.M("seawall", (0.16, 0.42, 0.56), rough=0.35), W.M("seawall2", (0.34, 0.62, 0.72), rough=0.35)
    o = [kit.box(n + "_path", (0, 1.4, 0.004), (2 * gap + 0.5, 4.6, 0.03), m["sand"], 0.01)]
    for sx in (-1, 1):
        nu, nv, vs = 40, 24, []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv
                y = -0.75 + 4.2 * u
                z = h * v * (1 + 0.05 * math.sin(5 * u + sx))
                x = gap + 0.10 * math.sin(3.1 * y + 2.2 * z + sx) + 0.05 * math.sin(7.3 * y - 3 * z) + 0.10 * v * v
                vs.append((sx * x, y, z))
        fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        o.append(_mesh(W, n + "_inner", vs, fs if sx < 0 else [tuple(reversed(f)) for f in fs], wat))
        k = nu + 1
        fr = [vs[j * k] for j in range(nv + 1)] + [(sx * 2.7, -0.75, h * j / nv) for j in range(nv + 1)]          # the front, like a slice
        ff = [(j, j + 1, nv + 2 + j, nv + 1 + j) for j in range(nv)]
        o.append(_mesh(W, n + "_front", fr, ff if sx > 0 else [tuple(reversed(f)) for f in ff], wat))
        o.append(_balls(W, n + "_foam", [((sx * (gap + 0.10 + 0.17 * a), -0.72 + 0.20 * b, h * (1 + 0.04 * math.sin(b + a)) + 0.02), (0.135, 0.135, 0.095), None) for a in range(11) for b in range(6 if a < 3 else 2)] + [((sx * (gap + 0.12), -0.72 + 0.2 * b, h * (1 + 0.05 * math.sin(5 * b / 21 + sx))), (0.12, 0.13, 0.09), None) for b in range(22)], m["foam"], 16, 10))
        o.append(_balls(W, n + "_streak", [((sx * (gap + 0.42 + 0.33 * (i % 5)), -0.765, 0.25 + 0.27 * (i // 5) + 0.09 * (i % 2)), (0.12, 0.012, 0.016), None) for i in range(30)], lt, 14, 8))
        o.append(_balls(W, n + "_fishes", [((sx * (gap + 0.55 + 0.45 * i), -0.772, 0.55 + 0.42 * i), (0.085, 0.016, 0.042), None) for i in range(3)], m["fishbelly"], 16, 10))
    for i in range(7 if folk else 0):
        q = _folk(m, W, f"{n}_folk{i}", i)
        q.location, q.scale, q.rotation_euler.z = (0.26 * math.sin(i * 2.4), 0.25 + 0.42 * i, 0.02), (0.52,) * 3, math.pi + 0.15 * math.sin(i)
        o.append(q)
    return o


def p_bubble(m, rng, W, kit, n):
    """Three air bubbles, one under the other."""
    c = W.M("bubble", (0.80, 0.93, 0.96), rough=0.15, emit=(0.70, 0.90, 0.96), strength=0.35, clay=0.1)
    return [_balls(W, n + "_b", [((0, 0, 0), (0.046,) * 3, None), ((0.045, 0, -0.085), (0.029,) * 3, None), ((-0.030, 0, -0.140), (0.020,) * 3, None)], c, 20, 14)]


def p_cross(m, rng, W, kit, n):
    """A green hill far away with three empty crosses on it."""
    g, w = W.M("hillgreen", (0.36, 0.40, 0.22)), W.M("crosswood", (0.30, 0.19, 0.12), rough=0.95)
    o = [W.ball((0, 0, -0.10), 1.0, g, scale=(1.9, 0.9, 0.95), seg=56, name=n + "_hill")]
    for x, z, k in ((0.0, 0.80, 1.0), (-0.70, 0.70, 0.74), (0.72, 0.68, 0.74)):
        o += [kit.box(n + "_post", (x, 0, z + 0.44 * k), (0.075 * k, 0.065 * k, 0.95 * k), w, 0.010), kit.box(n + "_beam", (x, -0.004, z + 0.62 * k), (0.52 * k, 0.060 * k, 0.075 * k), w, 0.010)]
    return o + [_balls(W, n + "_stone", [((1.4 * math.cos(i * 2.4) * 0.8, -0.70 + 0.05 * math.sin(i * 1.7), 0.18 + 0.10 * math.sin(i * 2.9)), (0.07, 0.05, 0.05), (0, 0, i)) for i in range(9)], m["rock2"], 16, 10)]


# ---------------------------------------------------------------- EP65 to EP69: the log, the red rope, Lazarus, the writing on the wall, the pool
def _words(W, n, body, size, mat, at=(0, 0, 0), font="Lora-Bold.ttf", deep=0.004):
    """Words as a mesh, upright, facing -Y."""
    cu = bpy.data.curves.new(n, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, deep, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(str(Path(__file__).resolve().parents[2] / "assets/fonts" / font), check_existing=True)
    tmp = bpy.data.objects.new(n + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    me.materials.append(mat)
    o = bpy.data.objects.new(n, me)
    o.location, o.rotation_euler = at, (math.pi / 2, 0, 0)
    bpy.context.scene.collection.objects.link(o)
    return o


def p_eyelog(m, rng, W, kit, n, L=0.95, r=0.078):
    """A log sticking out of an eye: it starts at the origin and runs along -Y."""
    bark, end, ring = W.M("logbark", (0.40, 0.26, 0.16), rough=0.95), W.M("logend", (0.86, 0.68, 0.44)), W.M("logring", (0.62, 0.42, 0.24))
    nu, nv, vs = 40, 26, []
    for j in range(nv + 1):
        for i in range(nu):
            a = 2 * math.pi * i / nu
            q = r * (1 + 0.055 * math.sin(7 * a + 1.3 * math.sin(3 * j / nv * math.pi)) + 0.03 * math.sin(13 * a + j * 0.5)) * (1 + 0.05 * math.sin(j * 0.9))
            vs.append((q * math.cos(a), 0.02 - (L + 0.02) * j / nv, q * math.sin(a)))
    fs = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu) for j in range(nv) for i in range(nu)]
    o = [_mesh(W, n + "_bark", vs, fs, bark), W.cone((0, -L, 0), r * 0.96, r * 0.96, 0.024, end, rot=(math.pi / 2, 0, 0), name=n + "_end", bevel=0.004),
         W.cone((0, 0.012, 0), r * 0.96, r * 0.96, 0.024, end, rot=(math.pi / 2, 0, 0), name=n + "_end2", bevel=0.004)]      # the end that was in his eye is closed too
    for k in (0.74, 0.48, 0.22):
        bpy.ops.mesh.primitive_torus_add(major_radius=r * k, minor_radius=0.0032, location=(0, -L - 0.012, 0), rotation=(math.pi / 2, 0, 0))
        t = bpy.context.object
        t.name = n + "_ring"
        t.data.materials.append(ring)
        o.append(t)
    o += [W.rod((0.02, -L * 0.60, r * 0.8), (0.055, -L * 0.70, r + 0.10), 0.017, bark, name=n + "_twig"), W.ball((0.075, -L * 0.72, r + 0.125), 0.040, m["leaf"], scale=(1.2, 0.8, 0.35), rot=(0.4, 0.5, 0), seg=18, name=n + "_leafy")]
    return o


def p_speck(m, rng, W, kit, n, r=0.010):
    """One bit of sawdust."""
    return [W.ball((0, 0, 0), r, W.M("logend", (0.86, 0.68, 0.44)), scale=(1.5, 0.8, 0.7), rot=(0.3, 0.5, 0.2), seg=14, name=n + "_bit")]


def p_flaxpile(m, rng, W, kit, n, w=1.35, h=0.42):
    """Bundles of flax, drying on a roof; they lie along X, higher in the middle."""
    a, b, t = W.M("flaxA", (0.82, 0.68, 0.36)), W.M("flaxB", (0.70, 0.60, 0.32)), W.M("flaxtie", (0.52, 0.34, 0.18))
    o = []
    rows = [(0.00, 4), (0.15, 3), (0.28, 2)]
    for z, k in rows:
        for i in range(k):
            y, x0 = (i - (k - 1) / 2) * 0.21, 0.05 * math.sin(i * 2.7 + z * 9)
            L = w * (1 - 0.35 * z / h)
            st = []
            for q in range(34):
                u, v = q * 2.4, math.sqrt((q + 0.5) / 34)
                dy, dz = 0.098 * v * math.cos(u), 0.085 * v * math.sin(u)
                e = 0.05 * math.sin(q * 1.9)
                st.append(((x0 - L / 2 + e, y + dy * 1.25, z + 0.095 + dz * 1.2), (x0 + L / 2 + e, y + dy * 1.25, z + 0.095 + dz * 1.2), 0.0125))
            o += [_tubes(W, n + "_stalk", st[::2], a, 6), _tubes(W, n + "_stalk", st[1::2], b, 6)]
            for sx in (-0.26, 0.26):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.106, minor_radius=0.013, location=(x0 + sx * L, y, z + 0.095), rotation=(0, math.pi / 2, 0))
                r = bpy.context.object
                r.name = n + "_tie"
                r.data.materials.append(t)
                W.smooth_obj(r)
                o.append(r)
    return o


def _wallrows(kit, n, a, b):
    """Rows of wall stones: stones(x0, x1, z0, z1, y, tag) gives the blocks."""
    def stones(x0, x1, z0, z1, y, tag):
        o, it, r = [], [[], []], 0
        z = z0
        while z < z1 - 0.02:
            dz, x, k = min(0.20, z1 - z), x0 - 0.17 * (r % 2), 0
            while x < x1:
                q0, q1 = max(x, x0), min(x + 0.36, x1)
                if q1 - q0 > 0.06:
                    it[(k + r) % 2].append(((q0 + q1) / 2, y, z + dz / 2, q1 - q0 - 0.014, 0.10, dz - 0.014))
                x, k = x + 0.36, k + 1
            z, r = z + 0.20, r + 1
        for its, mt in zip(it, (a, b)):
            for x, yy, zz, dx, dy, dz in its:
                o.append(kit.box(f"{n}_{tag}", (x, yy, zz), (dx, dy, dz), mt, 0.016))
        return o
    return stones


def p_wallside(m, rng, W, kit, n, side=1, h=1.95, x0=0.62, half=2.3):
    """The city wall on one side of Rahab's house (it can fall over: rx)."""
    a, b = W.M("jwallA", (0.80, 0.63, 0.44)), W.M("jwallB", (0.72, 0.55, 0.38))
    p, q = (x0, half) if side > 0 else (-half, -x0)
    o = _wallrows(kit, n, a, b)(p, q, 0.0, h - 0.55, 0.05, "side") + [kit.box(n + "_sidecore", ((p + q) / 2, 0.34, (h - 0.6) / 2), (half - x0 - 0.02, 0.50, h - 0.62), b, 0.0)]
    return o + [kit.box(n + "_tooth", (side * (x0 + 0.20 + 0.36 * k), 0.10, h - 0.46), (0.20, 0.20, 0.18), a if k % 2 else b, 0.02) for k in range(int((half - x0) / 0.36))]


def p_wallhouse(m, rng, W, kit, n, h=1.95):
    """Rahab's house, built into the city wall. Its window (sill at z = h - 0.72) looks out at us; somebody can stand behind it, at y = 0.30."""
    a, b, c = W.M("jwallA", (0.80, 0.63, 0.44)), W.M("jwallB", (0.72, 0.55, 0.38)), m["wall"]
    hw = 0.62
    o = _wallrows(kit, n, a, b)(-hw, hw, 0.0, h - 1.05, 0.0, "stone")
    o.append(kit.box(n + "_core", (0, 0.32, (h - 0.80) / 2), (2 * hw - 0.05, 0.55, h - 0.80), a, 0.0))
    o += [kit.box(n + "_flank", (sx * (hw - 0.04), 0.34, h - 0.42), (0.07, 0.58, 0.86), c, 0.0) for sx in (-1, 1)]
    wz, ww, wh = h - 0.46, 0.44, 0.52                                         # the window
    for x, z, dx, dz in ((-(hw + ww / 2) / 2, h - 0.50, hw - ww / 2, 1.10), ((hw + ww / 2) / 2, h - 0.50, hw - ww / 2, 1.10), (0, h - 0.89, ww + 0.02, 0.34), (0, h - 0.075, ww + 0.02, 0.25)):
        o.append(kit.box(n + "_house", (x, 0.0, z), (dx, 0.12, dz), c, 0.004))
    o += [kit.box(n + "_room", (0, 0.62, h - 0.42), (2 * hw - 0.06, 0.03, 0.88), W.M("winroom", (0.80, 0.56, 0.36), emit=(1.0, 0.70, 0.42), strength=0.45, clay=0.2), 0.0), kit.box(n + "_sill", (0, -0.075, wz - wh / 2 - 0.01), (ww + 0.16, 0.13, 0.055), m["door"], 0.012), kit.box(n + "_head", (0, -0.065, wz + wh / 2 + 0.02), (ww + 0.14, 0.05, 0.06), m["door"], 0.010)]
    o += [kit.box(n + "_jamb", (sx * (ww / 2 + 0.02), -0.064, wz), (0.045, 0.04, wh), m["door"], 0.008) for sx in (-1, 1)]
    return o + [kit.box(n + "_roof", (0, 0.24, h + 0.07), (2 * hw + 0.12, 0.80, 0.09), m["roof"], 0.03)]


def p_redrope(m, rng, W, kit, n, L=1.25, r=0.020, tail=True):
    """The scarlet rope, hanging down from the origin."""
    c, d = W.M("scarlet", (0.78, 0.055, 0.050)), W.M("scarlet2", (0.60, 0.035, 0.040))
    k = max(6, int(L / 0.035))
    p = lambda q, i: (r * 0.62 * math.cos(i * 0.95 + q * math.pi), -0.03 + r * 0.62 * math.sin(i * 0.95 + q * math.pi), -L * i / k)      # noqa: E731
    o = [_tubes(W, n + f"_strand{q}", [(p(q, i), p(q, i + 1), r * 0.78) for i in range(k)], (c, d)[q], 8) for q in (0, 1)]
    if tail:
        o += [W.ball((0, -0.03, -L), r * 2.0, c, seg=18, name=n + "_knot"), _tubes(W, n + "_tassel", [((0, -0.03, -L), (0.035 * math.sin(i * 1.1), -0.03 + 0.03 * math.cos(i * 1.1), -L - 0.10), 0.006) for i in range(9)], d, 6)]
    return o


def p_rubble(m, rng, W, kit, n, x0=0.75, x1=2.5, h=0.55, count=64):
    """A fallen city wall: stones in two heaps, left and right of the middle."""
    a, b = W.M("jwallA", (0.80, 0.63, 0.44)), W.M("jwallB", (0.72, 0.55, 0.38))
    o = []
    for i in range(count):
        sx = -1 if i % 2 else 1
        u, v = rng.random(), rng.random()
        x, y = x0 + (x1 - x0) * u, -0.45 + 1.1 * rng.random()
        z = h * (0.10 + 0.72 * v * math.sin(math.pi * min(1.0, 0.25 + 0.75 * u))) * (1 - 0.5 * abs(y - 0.1))
        q = kit.box(n + "_block", (sx * x, y, z), (rng.uniform(0.20, 0.34), rng.uniform(0.16, 0.24), rng.uniform(0.13, 0.20)), a if i % 3 else b, 0.022)
        q.rotation_euler = (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(-1.5, 1.5))
        o.append(q)
    return o


def p_roofdeck(m, rng, W, kit, n, w=3.0, d=2.1, h=0.24):
    """A flat roof with a low edge all round; people stand at z = 0."""
    a = m["wall"]
    o = [kit.box(n + "_deck", (0, 0, -0.03), (w, d, 0.07), m["wall2"], 0.01), kit.box(n + "_back", (0, d / 2, h / 2), (w + 0.1, 0.13, h), a, 0.03)]
    o += [kit.box(n + "_side", (sx * w / 2, 0, h / 2), (0.13, d, h), a, 0.03) for sx in (-1, 1)]
    return o + [kit.box(n + "_front", (0, -d / 2 - 0.02, -0.30), (w + 0.1, 0.10, 0.56), a, 0.01)] + [W.rod((x, -d / 2 - 0.10, -0.10), (x, -d / 2 - 0.02, -0.10), 0.040, m["door"], name=n + "_beam") for x in (-1.2, -0.6, 0.0, 0.6, 1.2)]


def p_namepage(m, rng, W, kit, n, head="MATTHEW 1", names=("ABRAHAM", "ISAAC", "JACOB", "JUDAH", "RAHAB", "BOAZ", "DAVID"), hot="RAHAB", w=0.98, h=1.34):
    """A big open page with a family on it; one name in red, on its own little plaque that can glow. The origin is the foot of the page."""
    pg, ink, red = W.M("pagecol", (0.95, 0.89, 0.75)), W.M("pageink", (0.24, 0.15, 0.10)), W.M("pagered", (0.74, 0.07, 0.06))
    o = [kit.box(n + "_page", (0, 0, h / 2), (w, 0.045, h), pg, 0.018)] + [W.rod((-w / 2 - 0.06, 0, z), (w / 2 + 0.06, 0, z), 0.042, m["plank"], name=n + "_roll") for z in (0.0, h)]
    o += [W.ball((sx * (w / 2 + 0.08), 0, z), 0.052, m["gold"], seg=20, name=n + "_knob") for sx in (-1, 1) for z in (0.0, h)]
    o += [_words(W, n + "_head", head, 0.125, ink, (0, -0.027, h - 0.16)), kit.box(n + "_line", (0, -0.026, h - 0.26), (w * 0.62, 0.006, 0.010), ink, 0.001)]
    dz = (h - 0.46) / len(names)
    for i, s in enumerate(names):
        o.append(_words(W, n + ("_hot" if s == hot else "_name"), s, 0.118 if s == hot else 0.092, red if s == hot else ink, (0, -0.030 if s == hot else -0.027, h - 0.38 - dz * i)))
    return o


def p_wraps(m, rng, W, kit, n, face=True):
    """Grave clothes round a person (hold "x.robe", origin at the feet): strips of linen round the body, and a band round the head that leaves the eyes free."""
    c, d = W.M("wrapA", (0.93, 0.89, 0.80), rough=0.95), W.M("wrapB", (0.84, 0.79, 0.69), rough=0.95)
    o = []
    for i in range(13):
        z = 0.045 + 0.064 * i
        r = 0.302 - 0.133 * z / 0.85 + 0.010
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.036, major_segments=56, minor_segments=10, location=(0, 0, z), rotation=(0.10 * math.sin(i * 2.3), 0.13 * math.cos(i * 1.9), 0))
        t = bpy.context.object
        t.name, t.scale = n + "_strip", (1, 1, 0.80)
        t.data.materials.append(c if i % 2 else d)
        W.smooth_obj(t)
        o.append(t)
    for z, r, tx, ty in ((0.90, 0.215, 0.10, 0.05), (0.945, 0.190, -0.12, -0.08)) + (((1.185, 0.176, 0.18, 0.05), (1.235, 0.150, 0.10, -0.12), (1.005, 0.150, -0.10, 0.06)) if face else ()):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.030, major_segments=48, minor_segments=10, location=(0, 0.012, z), rotation=(tx, ty, 0))
        t = bpy.context.object
        t.name, t.scale = n + "_strip", (1, 1, 0.95)
        t.data.materials.append(c if int(z * 100) % 2 else d)
        W.smooth_obj(t)
        o.append(t)
    return o + [W.ball((0.235, -0.16, 0.42), 1.0, c, scale=(0.030, 0.016, 0.13), rot=(0.25, -0.2, 0), seg=18, name=n + "_loose")]


def p_wallpanel(m, rng, W, kit, n, w=3.0, h=1.65, z0=0.55, words=("MENE", "MENE", "TEKEL", "PERES")):
    """The plaster of the king's wall. write_pose(root, u): the first u letters of the writing are there."""
    pl, ink = W.M("plaster", (0.90, 0.82, 0.68)), W.M("scorch", (1.0, 0.72, 0.30), emit=(1.0, 0.52, 0.14), strength=2.6, clay=0.1)
    o = [kit.box(n + "_plaster", (0, 0, z0 + h / 2), (w, 0.06, h), pl, 0.012)]
    o += [kit.box(n + "_frame", (0, -0.01, z), (w + 0.10, 0.10, 0.07), m["gold"], 0.012) for z in (z0 - 0.01, z0 + h + 0.01)]
    k, dz = 0, h / (len(words) + 0.35)
    for j, s in enumerate(words):
        gap = 0.225
        for i, ch in enumerate(s):
            o.append(_words(W, f"{n}_ltr{k:02d}", ch, 0.30, ink, ((i - (len(s) - 1) / 2) * gap, -0.036, z0 + h - dz * (j + 0.68))))
            k += 1
    return o


def write_pose(root, u):
    for o in root.children:
        if "_ltr" in o.name:
            k = min(1.0, max(0.0, u - int(o.name.split("_ltr")[1][:2])))
            o.scale = (k, 1.0 if k > 0 else 0.0, k)


def letter_at(root, u):
    """Where the finger is while letter u is being written (the panel's own coordinates)."""
    q = {int(o.name.split("_ltr")[1][:2]): o.location for o in root.children if "_ltr" in o.name}
    i = min(max(q), max(0, int(u)))
    f = u - i
    return (q[i][0] - 0.07 + 0.14 * min(1.0, f), q[i][2] + 0.10 * math.cos(f * 9.0))


def p_lighthand(m, rng, W, kit, n, s=1.0):
    """A hand made of light, writing: the tip of the pointing finger is the origin, the wrist fades away up and to the right."""
    c, g = W.M("handlight", (1.0, 0.93, 0.78), emit=(1.0, 0.80, 0.48), strength=1.15, clay=0.25), W.M("handglow", (1.0, 0.90, 0.66), emit=(1.0, 0.72, 0.34), strength=3.0, clay=0)
    pt = lambda *a: tuple(s * q for q in a)                                   # noqa: E731
    seg = [(pt(0, -0.02, 0.015), pt(0.045, -0.07, 0.085), 0.027 * s), (pt(0.045, -0.07, 0.085), pt(0.115, -0.10, 0.150), 0.031 * s)]          # the pointing finger
    for k, (dx, dz) in enumerate(((0.055, -0.035), (0.095, -0.070), (0.128, -0.108))):
        seg += [(pt(0.115 + dx, -0.10, 0.150 + dz), pt(0.055 + dx, -0.125, 0.085 + dz), 0.029 * s), (pt(0.055 + dx, -0.125, 0.085 + dz), pt(0.080 + dx, -0.070, 0.060 + dz), 0.026 * s)]
    seg += [(pt(0.120, -0.055, 0.175), pt(0.052, -0.030, 0.120), 0.030 * s), (pt(0.052, -0.030, 0.120), pt(0.030, -0.045, 0.075), 0.025 * s)]    # the thumb
    o = [_tubes(W, n + "_fingers", seg, c, 14), _balls(W, n + "_joints", [(b, (r * 1.02,) * 3, None) for _, b, r in seg] + [(a, (r * 1.02,) * 3, None) for a, _, r in seg], c, 16, 10)]
    o.append(W.ball(pt(0.205, -0.085, 0.140), 1.0, c, scale=(0.105 * s, 0.062 * s, 0.098 * s), rot=(0, 0.65, 0), seg=28, name=n + "_palm"))
    o.append(W.rod(pt(0.25, -0.085, 0.175), pt(0.42, -0.085, 0.300), 0.058 * s, c, name=n + "_wrist"))
    return o + [_balls(W, n + "_spark", [(pt(0.40 + 0.05 * math.cos(i * 2.4) + 0.012 * i, -0.085 + 0.07 * math.sin(i * 1.7), 0.29 + 0.05 * math.sin(i * 2.4) + 0.010 * i), (0.012 * s,) * 3, None) for i in range(18)], g, 10, 7)]


def p_balance(m, rng, W, kit, n, h=1.25, arm=0.52, weight=True):
    """A pair of scales. balance_pose(root, a): a > 0 lets the right pan sink. On the left pan lies a heavy weight."""
    g, w = m["gold"], m["plank"]
    o = [W.cone((0, 0, 0.035), 0.24, 0.20, 0.07, w, name=n + "_foot", bevel=0.012), W.rod((0, 0, 0.05), (0, 0, h), 0.028, g, name=n + "_post"), W.ball((0, 0, h + 0.05), 0.050, g, seg=24, name=n + "_top")]
    o.append(_grp(n + "_beam", [W.rod((-arm, 0, 0), (arm, 0, 0), 0.024, g, name=n + "_bar")] + [W.ball((sx * arm, 0, 0), 0.034, g, seg=18, name=n + "_pin") for sx in (-1, 1)], (0, -0.035, h)))
    for sx, k in ((-1, "L"), (1, "R")):
        q = [_tubes(W, n + "_cord", [((0, 0, 0), (0.17 * math.cos(a), 0.17 * math.sin(a), -0.52), 0.006) for a in (0.5, 2.6, 4.7)], g, 8), _lathe(W, n + "_pan", [(0.001, -0.565), (0.10, -0.560), (0.175, -0.520), (0.195, -0.512), (0.170, -0.505), (0.09, -0.540), (0.001, -0.545)], g, 40)]
        if sx < 0 and weight:
            q += [W.cone((0, 0, -0.455), 0.105, 0.075, 0.16, m["iron"], name=n + "_weight", bevel=0.014), W.ball((0, 0, -0.355), 0.034, m["iron"], seg=16, name=n + "_grip")]
        o.append(_grp(n + "_pan" + k, q, (sx * arm, -0.035, h)))
    return o


def balance_pose(root, a, arm=0.52, h=1.25):
    for o in root.children:
        if o.name.split(".")[0].endswith("_beam"):
            o.rotation_euler.y = a
        elif o.name.split(".")[0].endswith("_panL"):
            o.location = (-arm * math.cos(a), -0.035, h + arm * math.sin(a))
        elif o.name.split(".")[0].endswith("_panR"):
            o.location = (arm * math.cos(a), -0.035, h - arm * math.sin(a))


def p_goldcup(m, rng, W, kit, n):
    """A gold cup from the temple; the origin is the grip on its stem."""
    g = m["gold"]
    return [_lathe(W, n + "_cup", [(0.001, -0.085), (0.062, -0.085), (0.058, -0.072), (0.018, -0.050), (0.016, -0.005), (0.050, 0.030), (0.074, 0.080), (0.078, 0.125), (0.070, 0.125), (0.060, 0.075), (0.001, 0.045)], g, 36), W.cone((0, 0, 0.100), 0.066, 0.068, 0.008, m["wine"], name=n + "_wine", bevel=0.0)]


def p_neckchain(m, rng, W, kit, n, r=0.15):
    """A gold chain with a round pendant, held up or worn; the origin is its middle."""
    g = m["gold"]
    return [_balls(W, n + "_links", [((r * math.cos(a), -0.02 * math.cos(a * 2), r * 1.15 * math.sin(a)), (0.021, 0.015, 0.021), None) for a in [2 * math.pi * i / 26 for i in range(26)]], g, 14, 9), W.cone((0, -0.02, -r * 1.15 - 0.055), 0.052, 0.052, 0.016, g, rot=(math.pi / 2, 0, 0), name=n + "_disc", bevel=0.005)]


def p_porchpool(m, rng, W, kit, n, w=3.3, d=1.25, front=-0.62, roof=True):
    """The pool of Bethesda: a stone basin (its water at z = 0.10, the rim at z = 0.17) in front of a row of columns. pool_pose(root, u) stirs the water."""
    st, s2, wat = W.M("poolstone", (0.90, 0.82, 0.68)), W.M("poolstone2", (0.82, 0.72, 0.57)), W.M("poolwater", (0.22, 0.52, 0.62), rough=0.18, clay=0.05)
    y0, y1 = front, front + d
    o = [kit.box(n + "_bed", (0, (y0 + y1) / 2, 0.02), (w, d, 0.05), s2, 0.0)]
    for x, y, dx, dy in ((0, y0, w + 0.30, 0.20), (0, y1, w + 0.30, 0.20), (-w / 2, (y0 + y1) / 2, 0.24, d), (w / 2, (y0 + y1) / 2, 0.24, d)):
        o.append(kit.box(n + "_rim", (x, y, 0.085), (dx, dy, 0.17), st, 0.022))
    nu, nv = 90, 36
    vs = [(-w / 2 + 0.08 + (w - 0.16) * i / nu, y0 + 0.07 + (d - 0.14) * j / nv, 0.10) for j in range(nv + 1) for i in range(nu + 1)]
    q = _mesh(W, n + "_water", vs, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], wat)
    o.append(q)
    o.append(kit.box(n + "_floor", (0, y1 + 0.62, 0.030), (w + 0.6, 1.15, 0.06), s2, 0.01))
    if roof:
        for i in range(5):
            x = -w / 2 + 0.05 + (w - 0.1) * i / 4
            o += [W.cone((x, y1 + 0.42, 0.98), 0.095, 0.080, 1.84, st, name=n + "_col", bevel=0.010), kit.box(n + "_foot", (x, y1 + 0.42, 0.10), (0.27, 0.27, 0.10), st, 0.012), kit.box(n + "_cap", (x, y1 + 0.42, 1.93), (0.27, 0.27, 0.09), st, 0.012)]
        o += [kit.box(n + "_lintel", (0, y1 + 0.42, 2.06), (w + 0.35, 0.30, 0.18), st, 0.015), kit.box(n + "_roof", (0, y1 + 0.75, 2.20), (w + 0.55, 1.05, 0.11), m["roof"], 0.03), kit.box(n + "_wall", (0, y1 + 1.12, 1.05), (w + 0.35, 0.10, 2.05), s2, 0.0)]
    return o


def pool_pose(root, t, k, at=(0.0, 0.0)):
    """Ripples: k = 0 still, 1 stirred; `at` is where they start (the pool's own coordinates)."""
    for o in root.children:
        if o.name.split(".")[0].endswith("_water"):
            if "x0" not in o:
                o["x0"] = 1
                o.data["base"] = [c for v in o.data.vertices for c in v.co]
            b = list(o.data["base"])
            for i in range(0, len(b), 3):
                r = math.hypot(b[i] - at[0], 1.25 * (b[i + 1] - at[1]))
                b[i + 2] += k * 0.030 * math.sin(11 * r - 7.5 * t) / (1 + 1.3 * r) + (0.004 + 0.006 * k) * math.sin(5.1 * b[i] + 1.7 * t) * math.cos(6.3 * b[i + 1] - 1.3 * t)
            o.data.vertices.foreach_set("co", b)
            o.data.update()


def _soft(name, col, most=0.46):
    """A cloudy material, soft at the edges."""
    d = bpy.data.materials.get(name)
    if d:
        return d
    d = bpy.data.materials.new(name)
    d.use_nodes = True
    nt = d.node_tree
    b, lw, mr = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMapRange")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*col, 1), 1.0
    lw.inputs["Blend"].default_value = 0.5
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.10, 0.85, most, 0.0
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], b.inputs["Alpha"])
    bpy.context.scene.cycles.transparent_max_bounces = 32
    return d


def p_puffs(m, rng, W, kit, n, x0=0.55, x1=2.4, count=26, r=0.30):
    """Dust that rises along the foot of a falling wall, left and right of the middle. puffs_pose(root, u): u from 0 (nothing) over 0.4 (thick) to 1 (gone)."""
    d, o = _soft("dustpuff2", (0.93, 0.83, 0.67)), []
    for k in range(count):
        q = _balls(W, f"{n}_puff{k:02d}", [((0, 0, 0), (1, 1, 0.80), None)], d, 32, 20)
        q.visible_shadow = False
        q["x"], q["y"], q["r"], q["d"], q["z"] = (1 if k % 2 else -1) * (x0 + (x1 - x0) * (k + rng.random()) / count), -0.15 - 0.45 * rng.random(), r * (0.7 + 0.6 * rng.random()), 0.25 * rng.random(), 0.12 + 0.35 * rng.random()
        o.append(q)
    return o


def puffs_pose(root, u):
    for o in root.children:
        v = min(1.0, max(0.0, (u - o["d"]) / 0.75))
        s = o["r"] * math.sin(math.pi * v) ** 0.7 if 0 < v < 1 else 0.0
        o.location, o.scale = (o["x"] * (1 + 0.12 * v), o["y"] - 0.25 * v, o["z"] + 0.35 * v), (max(1e-4, s),) * 3


def p_tear(m, rng, W, kit, n, r=0.017):
    """One tear."""
    t = W.M("tearm", (0.62, 0.82, 0.96), rough=0.08, clay=0.0)
    return [W.ball((0, 0, 0), r, t, scale=(0.85, 0.62, 1.15), seg=20, name=n + "_drop"), W.ball((0, 0, r * 1.1), r * 0.55, t, scale=(0.7, 0.6, 1.3), seg=16, name=n + "_tip")]


def tear_pose(st, t, name, who, side, t0, dur=1.3):
    """A tear runs down the cheek of `who` from t0 on, again and again while the prop is there."""
    c, M = st.state[name], stage_matrix()
    if c["vis"] < 0.5:
        return
    u = (t - t0) / dur
    s = 0.0 if u < 0 or st.state[who]["s"] < 0.1 else min(1.0, (u % 1.0) * 6) * min(1.0, (1.0 - u % 1.0) * 6)
    z = 0.118 - 0.115 * (u % 1.0) ** 1.4
    a = 0.44 * side
    q = 0.176 * math.sqrt(max(0.05, 1 - ((z - 0.13) / 0.17) ** 2))
    st.A[name]["root"].matrix_world = st.A[who]["head"].matrix_world @ M.Translation((q * math.sin(a), -q * math.cos(a), z)) @ M.Scale(max(1e-4, s), 4)


def stage_matrix():
    from mathutils import Matrix
    return Matrix


def p_hopper(m, rng, W, kit, n, col=(0.42, 0.62, 0.22)):
    """A grasshopper with a worried face, facing -Y."""
    g, d, lt = W.M(n[:3] + "hopA", col), W.M(n[:3] + "hopB", tuple(0.72 * c for c in col)), W.M("hopC", (0.80, 0.86, 0.52))
    o = [W.ball((0, 0.06, 0.120), 0.075, g, scale=(0.80, 2.10, 0.85), rot=(-0.22, 0, 0), name=n + "_body"), W.ball((0, 0.04, 0.100), 0.066, lt, scale=(0.78, 1.8, 0.75), rot=(-0.22, 0, 0), name=n + "_belly"),
         W.ball((0, -0.115, 0.185), 0.070, g, scale=(0.95, 0.90, 1.08), name=n + "_head")]
    for sx in (-1, 1):
        o += [W.ball((sx * 0.034, -0.168, 0.205), 0.0185, m["pupil"], scale=(0.9, 0.6, 1.15), seg=16, name=n + "_eye"), W.ball((sx * 0.034 - 0.005, -0.181, 0.213), 0.0050, m["spark"], seg=8, name=n + "_spk"),
              _tubes(W, n + "_feeler", [((sx * 0.025, -0.13, 0.245), (sx * 0.055, -0.19, 0.33), 0.0055), ((sx * 0.055, -0.19, 0.33), (sx * 0.095, -0.27, 0.345), 0.0045)], d, 8),
              _tubes(W, n + "_hindleg", [((sx * 0.060, 0.08, 0.13), (sx * 0.115, 0.19, 0.285), 0.018), ((sx * 0.115, 0.19, 0.285), (sx * 0.120, 0.27, 0.012), 0.0095), ((sx * 0.120, 0.27, 0.010), (sx * 0.125, 0.20, 0.008), 0.010)], g, 10),
              _tubes(W, n + "_leg", [((sx * 0.045, -0.06, 0.12), (sx * 0.105, -0.10, 0.065), 0.0085), ((sx * 0.105, -0.10, 0.065), (sx * 0.110, -0.14, 0.006), 0.0075), ((sx * 0.050, 0.02, 0.10), (sx * 0.115, 0.03, 0.060), 0.0085), ((sx * 0.115, 0.03, 0.060), (sx * 0.125, 0.00, 0.006), 0.0075)], d, 8),
              W.ball((sx * 0.044, 0.10, 0.150), 0.060, d, scale=(0.28, 2.1, 0.62), rot=(-0.20, 0, 0), name=n + "_wingc"), W.ball((sx * 0.115, 0.19, 0.285), 0.019, g, seg=14, name=n + "_knee")]
    return o


def p_grapepole(m, rng, W, kit, n, L=1.55):
    """One bunch of grapes, so big that two men carry it between them on a pole (Numbers 13:23). The origin is the middle of the pole."""
    a, b, q = W.M("grapeA", (0.34, 0.13, 0.36), rough=0.35, clay=0.15), W.M("grapeB", (0.46, 0.18, 0.42), rough=0.35, clay=0.15), [[], []]
    k = 0
    for j in range(9):
        z = -0.15 - 0.062 * j
        R = 0.205 * math.sin(math.pi * min(1.0, 0.30 + 0.080 * j)) + 0.012
        num = max(1, int(2 * math.pi * R / 0.082))
        for i in range(num):
            t = 2 * math.pi * i / num + 0.4 * j
            q[k % 2 if rng.random() < 0.8 else 0].append(((R * math.cos(t), R * math.sin(t), z + rng.uniform(-0.012, 0.012)), (0.048,) * 3, None))
            k += 1
    o = [_balls(W, n + "_grapeA", q[0], a, 18, 11), _balls(W, n + "_grapeB", q[1], b, 18, 11), W.rod((-L / 2, 0, 0), (L / 2, 0, 0), 0.026, m["wood"], name=n + "_pole"), W.rod((0, 0, 0.01), (0, 0, -0.16), 0.016, W.M("grapestem", (0.42, 0.44, 0.20)), name=n + "_stem")]
    leaf = W.M("grapeleaf", (0.34, 0.50, 0.20))
    o += [W.ball((sx * 0.13, -0.06, -0.085), 0.11, leaf, scale=(1.15, 0.85, 0.20), rot=(0.55, sx * 0.55, 0), seg=20, name=n + "_leafy") for sx in (-1, 1)]
    return o


def p_beam(m, rng, W, kit, n, h=4.2, r0=0.85, r1=0.45, power=70.0, a=0.13):
    """A shaft of light from above, brightest in its middle: God speaking. Never a figure."""
    d = bpy.data.materials.new(n + "_beamlight")
    d.use_nodes = True
    nt = d.node_tree
    b, lw, mr = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMapRange")
    b.inputs["Base Color"].default_value, b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0, 0, 0, 1), (1.0, 0.80, 0.46, 1), 1.9
    lw.inputs["Blend"].default_value = 0.5
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, 1.0, 1.0, 0.0
    pw, up, tc, sp, mz = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange")
    pw.operation, up.operation = "POWER", "MULTIPLY"                          # a soft edge: thin at the sides, thick in the middle, gone at the ground
    pw.inputs[1].default_value = 4.0
    mz.interpolation_type = "SMOOTHSTEP"
    mz.inputs["From Min"].default_value, mz.inputs["From Max"].default_value, mz.inputs["To Min"].default_value, mz.inputs["To Max"].default_value = 0.0, 0.5, 0.0, 1.45 * a
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"]), nt.links.new(mr.outputs[0], pw.inputs[0]), nt.links.new(tc.outputs["Object"], sp.inputs[0]), nt.links.new(sp.outputs["Z"], mz.inputs["Value"])
    nt.links.new(pw.outputs[0], up.inputs[0]), nt.links.new(mz.outputs[0], up.inputs[1]), nt.links.new(up.outputs[0], b.inputs["Alpha"])
    nu, vs = 64, []
    for z, r in ((0.02, r0), (h, r1)):
        vs += [(r * math.cos(2 * math.pi * i / nu), r * math.sin(2 * math.pi * i / nu), z) for i in range(nu)]
    o = _mesh(W, n + "_shaft", vs, [(i, (i + 1) % nu, nu + (i + 1) % nu, nu + i) for i in range(nu)], d)
    o.visible_shadow = False
    ld = bpy.data.lights.new(n + "_light", "SPOT")
    ld.energy, ld.color, ld.shadow_soft_size, ld.spot_size, ld.spot_blend = power * 14, (1.0, 0.86, 0.58), 0.35, 0.62, 0.7
    lo = bpy.data.objects.new(n + "_light", ld)
    bpy.context.collection.objects.link(lo)
    lo.location = (0, 0, h)
    return [o, lo]


def p_ironchain(m, rng, W, kit, n, L=0.62, cuffs=True):
    """A chain with a cuff on each end, hanging in a bow from the origin (a hand)."""
    c = W.M("chainm", (0.74, 0.74, 0.78), rough=0.35, clay=0.2)
    o, k = [], 27
    for i in range(k):
        u = (i + 0.5) / k * 2 - 1
        q = _ring(W, f"{n}_lk{i:02d}", (0, 0, 0), 0.0235, 0.0085, c, stretch=1.5, n=16, k=7)
        q.location = (0.11 * u, -0.03, -L * abs(u) ** 1.25)
        q.rotation_euler = (math.pi / 2 * (i % 2), (1.30 if u > 0 else -1.30) if abs(u) > 0.10 else 0.0, 0)
        o.append(q)
    if cuffs:
        for sx in (-1, 1):
            q = _ring(W, n + "_cuff", (0, 0, 0), 0.062, 0.015, c, n=36, k=12)
            q.location, q.rotation_euler = (sx * 0.118, -0.03, -L - 0.075), (math.pi / 2, 0, 0.3 * sx)
            o.append(q)
    return o


def p_guests(m, rng, W, kit, n, rows=((0.0, 5), (0.44, 6), (0.88, 5), (1.32, 6)), s=0.78, gap=0.50, mix=2):
    """A room full of people on a level floor. guests_pose() makes them cheer."""
    base = [_folk(m, W, f"{n}_base{i}", i) for i in range(6)]
    out, j = [], 0
    for r, (y, k) in enumerate(rows):
        for i in range(k):
            o = _again(base[(i * 5 + r * mix) % 6], f"{n}_g{r}{i}")
            o.location, o.rotation_euler, o.scale = ((i - (k - 1) / 2) * gap + rng.uniform(-0.04, 0.04), y, 0), (0, 0, rng.uniform(-0.2, 0.2)), (s,) * 3
            o["ph"] = rng.random()
            out.append(o)
    for b in base:                     # a look nobody in this group has would stand at the origin
        if not b.get("used"):
            bpy.data.objects.remove(b)
    return out


def guests_pose(root, t, cheer=0.0):
    for o in root.children:
        if "ph" in o:
            o.location.z = 0.09 * cheer * abs(math.sin(t * 8.0 + 6 * o["ph"]))


def p_flakes(m, rng, W, kit, n):
    """What fell from his eyes "as it had been scales" (Acts 9:18): two thin flakes. The episode drops them."""
    c = W.M("scalem", (0.86, 0.84, 0.76), rough=0.4)
    return [W.ball((0, 0, 0), 0.030, c, scale=(1.0, 0.25, 1.15), seg=20, name=f"{n}_flake{k}") for k in "LR"]


# ---------------------------------------------------------------- Abigail, the washing of the feet, Nehemiah, Malta, Cherith, Thomas, Jairus, Joash
def _bronze(m, W, kit, n, at=(0, 0, 0)):
    """A short bronze sword, held upright by the grip."""
    b, g, (x, y, z) = W.M("bronzeb", (0.74, 0.60, 0.36), rough=0.35, clay=0.2), W.M("bronzeg", (0.36, 0.22, 0.12)), at
    return [kit.box(n + "_blade", (x, y, z + 0.30), (0.060, 0.020, 0.42), b, 0.008), W.cone((x, y, z + 0.545), 0.030, 0.002, 0.075, b, name=n + "_tip", bevel=0.0), W.rod((x, y, z - 0.055), (x, y, z + 0.075), 0.018, g, name=n + "_grip"),
            W.rod((x - 0.070, y, z + 0.090), (x + 0.070, y, z + 0.090), 0.017, b, name=n + "_guard"), W.ball((x, y, z - 0.070), 0.024, b, seg=16, name=n + "_pommel")]


def p_bronzesword(m, rng, W, kit, n):
    return _bronze(m, W, kit, n)


def p_posse(m, rng, W, kit, n, rows=((0.0, 5), (0.46, 6), (0.92, 7), (1.38, 8)), s=0.74, gap=0.52, slope=0.0, mix=2):
    """David's angry men, row over row, each with a sword up. posse_pose() makes them march, stop and turn round."""
    base = []
    for i in range(6):
        skin = W.M(f"psk{i % 3}", [(0.60, 0.40, 0.26), (0.52, 0.34, 0.22), (0.66, 0.46, 0.31)][i % 3])
        robe = W.M(f"pss{i}", [(0.50, 0.30, 0.22), (0.34, 0.36, 0.30), (0.44, 0.38, 0.28), (0.40, 0.24, 0.26), (0.30, 0.34, 0.42), (0.52, 0.42, 0.26)][i])
        parts, h = W.figure(m, robe, skin, cloth=W.M(f"pcl{i % 3}", CLOTHS[i % 3]) if i % 2 else None, beard=i % 3 != 1, arms="staff")
        x, y, z = h["R"]
        parts += _bronze(m, W, kit, f"{n}_sw{i}", (x, y - 0.035, z))
        bpy.context.view_layer.update()
        base.append(_merge(W, f"{n}_base{i}", parts))
    out = []
    for r, (y, k) in enumerate(rows):
        for i in range(k):
            o = _again(base[(i * 5 + r * mix) % 6], f"{n}_g{r}{i}")
            o.location, o.rotation_euler, o.scale = ((i - (k - 1) / 2) * gap + rng.uniform(-0.05, 0.05), y, slope * y), (0, 0, rng.uniform(-0.15, 0.15)), (s,) * 3
            o["ph"], o["z0"], o["r0"] = rng.random(), slope * y, o.rotation_euler.z
            out.append(o)
    return out


def posse_pose(root, t, march=0.0, turn=0.0):
    """march 0..1: they stamp along; turn 0..1: one after the other they turn round."""
    for o in root.children:
        if "ph" in o:
            o.location.z = o["z0"] + 0.055 * march * abs(math.sin(t * 7.0 + 6 * o["ph"]))
            u = min(1.0, max(0.0, turn * 1.8 - 0.8 * o["ph"]))
            o.rotation_euler = (0, 0.05 * march * math.sin(t * 7.0 + 6 * o["ph"]), o["r0"] + math.pi * u * u * (3 - 2 * u))


def p_packass(m, rng, W, kit, n):
    """A donkey under far too much lunch: a basket of loaves on each side, fig cakes and a sack on top."""
    b, l, f = W.M("wicker", (0.62, 0.42, 0.22)), W.M("crustb", (0.80, 0.54, 0.28)), W.M("figcake", (0.40, 0.20, 0.17))
    o = p_donkey(m, rng, W, kit, n)
    for sx in (-1, 1):
        o.append(W.cone((sx * 0.335, 0.06, 0.60), 0.125, 0.165, 0.27, b, name=n + "_pannier", bevel=0.02))
        o.append(_ring(W, n + "_rim", (sx * 0.335, 0.06, 0.735), 0.160, 0.018, W.M("wicker2", (0.48, 0.31, 0.15)), n=30))
        o.append(_balls(W, n + "_bread", [((sx * 0.335 + 0.085 * math.cos(a), 0.06 + 0.085 * math.sin(a), 0.775 + 0.03 * (i % 2)), (0.075, 0.060, 0.048), (0.2 * (i % 3 - 1), 0.2, a)) for i, a in enumerate([k * 1.257 for k in range(5)])] + [((sx * 0.335, 0.06, 0.850), (0.080, 0.062, 0.050), (0, 0, 0.6))], l, 22, 14))
    o.append(kit.box(n + "_tray", (0, 0.08, 0.852), (0.34, 0.34, 0.035), m["wood"], 0.01))
    o += [W.cone((dx, 0.08 + dy, 0.892 + 0.045 * k), 0.072, 0.072, 0.040, f, name=n + "_fig", bevel=0.012) for dx, dy, h in ((-0.09, -0.08, 4), (0.085, -0.07, 5), (0.0, 0.085, 6)) for k in range(h)]
    return o


def p_figheap(m, rng, W, kit, n, stacks=((-0.20, 0.0, 6), (0.0, 0.04, 9), (0.19, -0.02, 7), (-0.10, -0.16, 5), (0.11, -0.17, 4))):
    """Fig cakes in wobbly stacks."""
    f, d, o = W.M("figcake", (0.40, 0.20, 0.17)), W.M("figseed", (0.78, 0.60, 0.36)), []
    for x, y, h in stacks:
        for k in range(h):
            a, b = x + rng.uniform(-0.012, 0.012), y + rng.uniform(-0.012, 0.012)
            o.append(W.cone((a, b, 0.024 + 0.047 * k), 0.082, 0.082, 0.042, f, name=n + "_cake", bevel=0.012))
        o.append(_balls(W, n + "_seed", [((a + 0.05 * math.cos(q), b + 0.05 * math.sin(q), 0.047 * h + 0.0), (0.009, 0.009, 0.006), None) for q in (0, 1.3, 2.5, 3.8, 5.0)], d, 8, 6))
    return o


def p_washbowl(m, rng, W, kit, n, r=0.25):
    """A wide clay basin with water in it; origin under its foot."""
    c = W.M("basin", (0.70, 0.40, 0.25))
    return [_lathe(W, n + "_basin", [(0.50 * r, 0.0), (0.56 * r, 0.016), (0.90 * r, 0.085), (1.0 * r, 0.145), (1.04 * r, 0.150), (0.99 * r, 0.157), (0.93 * r, 0.140), (0.80 * r, 0.075), (0.45 * r, 0.032)], c, 56), W.cone((0, 0, 0.102), 0.84 * r, 0.86 * r, 0.012, m["water"], name=n + "_wet", bevel=0.0)]


def p_footpair(m, rng, W, kit, n, skin=(0.62, 0.42, 0.28), gap=0.115):
    """Two bare feet, toes to -Y; origin on the ground between the heels. foot_pose() washes the dust off."""
    c, d, o = W.M(n + "_skin", skin), W.M("roaddust", (0.36, 0.25, 0.17)), []
    for sx, k in ((-1, "L"), (1, "R")):
        x = sx * gap / 2 * 1.35
        o.append(_balls(W, f"{n}_foot{k}", [((x, -0.070, 0.036), (0.050, 0.092, 0.036), None), ((x, 0.0, 0.050), (0.043, 0.056, 0.050), None)] + [((x + sx * (-0.034 + 0.0175 * i), -0.158 + 0.007 * i * i * 0.45, 0.026), (0.0125 if i else 0.017, 0.018, 0.0155), None) for i in range(5)], c, 24, 16))
        o.append(W.rod((x, 0.012, 0.050), (x, 0.030, 0.200), 0.036, c, name=f"{n}_ankle{k}"))
        q = _balls(W, f"{n}_dust{k}", [((x + dx, dy, dz), (r, r * 1.1, r * 0.45), None) for dx, dy, dz, r in ((-0.016, -0.100, 0.063, 0.026), (0.018, -0.062, 0.066, 0.024), (0.0, -0.020, 0.084, 0.022), (-0.030, -0.045, 0.054, 0.022), (0.030, -0.110, 0.054, 0.020), (0.0, -0.135, 0.050, 0.020))], d, 14, 10)
        q["side"] = sx
        o.append(q)
    return o


def foot_pose(root, left=0.0, right=0.0):
    """How clean: 0 dusty, 1 washed."""
    for o in root.children:
        if "side" in o:
            u = left if o["side"] < 0 else right
            o.scale = (max(1e-3, 1 - u),) * 3
            o.hide_render = u > 0.98


def p_citymend(m, rng, W, kit, n, w=3.3, h=1.20, bw=0.36, bh=0.20, y=0.0):
    """Jerusalem's wall, stone by stone: mend_pose(root, 0) is the ruin, 1 is finished with its battlements."""
    c, out, rows = [m["wall"], m["wall2"], m["sandstone"]], [], round(h / bh)
    base = [kit.box(f"{n}_s{k}", (0, 0, 0), (bw - 0.016, 0.26, bh - 0.014), c[k % 3], 0.022) for k in range(3)]
    st = []
    for r in range(rows):
        k = round(w / bw) + (r % 2)
        for i in range(k):
            x = -w / 2 + bw * (i + (0.5 if r % 2 == 0 else 0.0))
            st.append((x, r * bh + bh / 2, 1.0 if r % 2 == 0 or 0 < i < k - 1 else 0.5))
    st += [(-w / 2 + 0.30 + 0.55 * i, h + 0.085, 0.55) for i in range(round((w - 0.3) / 0.55))]
    keep = lambda x, z: z < 0.16 + 0.42 * max(0.0, math.sin(2.2 * x + 0.9)) + 0.16 * abs(x)     # what the fire left  # noqa: E731
    left = [q for q in st if not keep(q[0], q[1])]
    left.sort(key=lambda q: (int(q[1] / bh), abs(q[0]) + 0.5 * rng.random()))
    for i, (x, z, sx) in enumerate(st):
        o = _again(base[i % 3], f"{n}_st{i}")
        o.location, o.scale = (x + (0.0 if sx == 1.0 or z > h else 0.09 * (1 if x < 0 else -1)), y, z), (sx, 1.0, 1.0 if z < h else 0.85)
        o["u"], o["z0"], o["sx"], o["sz"] = (left.index((x, z, sx)) + 1) / len(left) if (x, z, sx) in left else 0.0, z, sx, 1.0 if z < h else 0.85
        out.append(o)
    for i in range(9):
        a = _again(base[i % 3], f"{n}_loose{i}")
        a.location, a.rotation_euler, a.scale = (rng.uniform(-w / 2, w / 2), y - rng.uniform(0.28, 0.62), 0.085), (rng.uniform(-0.3, 0.3), rng.uniform(-0.35, 0.35), rng.uniform(0, 3)), (rng.uniform(0.5, 0.85),) * 3
        a["loose"], a["s0"] = 0.10 + 0.08 * i, a.scale.x
        out.append(a)
    return out


def mend_pose(root, u, done=0.0):
    """The stones settle into place one after the other, and the loose ones go. done=1: nothing hangs in the air."""
    for o in root.children:
        if "u" in o:
            k = 1.0 if o["u"] == 0.0 else min(1.0, max(0.0, (u * 1.06 - o["u"]) / 0.05))
            k = k + (1.0 - k) * done if k > 0.0 else k
            o.hide_render = k <= 0.0
            o.location.z = o["z0"] + 0.22 * (1 - k) ** 2
            o.scale = (o["sx"] * (0.6 + 0.4 * k), 0.6 + 0.4 * k, o["sz"] * (0.6 + 0.4 * k))
        elif "loose" in o:
            k = min(1.0, max(0.0, (o["loose"] + 0.05 - u) / 0.05))
            o.hide_render, o.scale = k <= 0.0, (max(1e-3, o["s0"] * k),) * 3


def p_burntgate(m, rng, W, kit, n):
    """A city gate after the fire: two black posts and a leaning, broken door."""
    c, d, e = W.M("char", (0.085, 0.070, 0.062)), W.M("char2", (0.15, 0.11, 0.09)), W.M("emberr", (0.60, 0.16, 0.05), emit=(1.0, 0.28, 0.06), strength=1.6)
    o = [kit.box(n + "_post", (sx * 0.52, 0, h / 2), (0.13, 0.15, h), c, 0.02) for sx, h in ((-1, 1.36), (1, 1.02))]
    door = [kit.box(n + "_plank", (-0.27 + 0.135 * i, 0, q / 2), (0.120, 0.050, q), d if i % 2 else c, 0.012) for i, q in enumerate((1.05, 1.12, 0.80, 0.95, 0.58))] + [kit.box(n + "_batten", (0, -0.035, 0.30), (0.64, 0.030, 0.075), c, 0.01)]
    door.append(_balls(W, n + "_ember", [((-0.30 + 0.12 * i, -0.030, 0.06 + 0.05 * (i % 3)), (0.018, 0.010, 0.014), None) for i in range(6)], e, 10, 7))
    g = _grp(n + "_door", door, (-0.03, -0.06, 0.01), 0.10)
    g.rotation_euler = (-0.16, 0.13, 0.10)
    return o + [g]


def p_fox(m, rng, W, kit, n):
    """A small fox with a white bib and a big tail, facing -Y; paws at z = 0."""
    A, B, C, o = W.M("foxred", (0.80, 0.38, 0.14)), W.M("foxwhite", (0.95, 0.90, 0.82)), W.M("foxsock", (0.20, 0.12, 0.09)), []
    b = lambda at, r, mt, q, **k: W.ball(at, r, mt, name=n + "_" + q, **k)    # noqa: E731
    o += [b((0, 0.04, 0.200), 0.095, A, "body", scale=(0.92, 1.65, 0.92)), b((0, -0.085, 0.205), 0.075, B, "bib", scale=(0.80, 0.90, 1.05)), b((0, -0.155, 0.335), 0.090, A, "head", scale=(1.10, 0.95, 0.90)),
          W.cone((0, -0.262, 0.312), 0.050, 0.013, 0.105, B, rot=(math.pi / 2, 0, 0), name=n + "_snout", bevel=0.0), b((0, -0.315, 0.314), 0.017, m["pupil"], "nose", seg=14)]
    for sx in (-1, 1):
        o += [W.cone((sx * 0.060, -0.140, 0.440), 0.040, 0.004, 0.095, A, name=n + "_ear", bevel=0.0), W.cone((sx * 0.060, -0.153, 0.432), 0.024, 0.003, 0.062, C, name=n + "_earin", bevel=0.0), b((sx * 0.062, -0.210, 0.312), 0.040, B, "cheek", scale=(0.9, 0.7, 0.7), seg=18),
              b((sx * 0.042, -0.232, 0.355), 0.0145, m["pupil"], "eye", seg=14), b((sx * 0.042 - 0.004, -0.244, 0.361), 0.004, m["spark"], "spk", seg=8)]
        for y in (-0.080, 0.150):
            o += [W.rod((sx * 0.050, y, 0.055), (sx * 0.050, y, 0.180), 0.021, A, name=n + "_leg"), W.rod((sx * 0.050, y, 0.012), (sx * 0.050, y, 0.070), 0.022, C, name=n + "_sock")]
    o += [b((0, 0.250, 0.255), 0.070, A, "tail", scale=(0.85, 1.75, 0.85), rot=(0.55, 0, 0)), b((0, 0.365, 0.330), 0.052, B, "tailtip", scale=(0.85, 1.30, 0.85), rot=(0.55, 0, 0))]
    return o


def p_trowel(m, rng, W, kit, n):
    """A mason's trowel, held by the grip, blade up."""
    i = W.M("trowelm", (0.62, 0.62, 0.64), rough=0.35, clay=0.2)
    o = _mesh(W, n + "_blade", [(-0.075, -0.008, 0.12), (0.075, -0.008, 0.12), (0.0, -0.008, 0.34), (-0.075, 0.008, 0.12), (0.075, 0.008, 0.12), (0.0, 0.008, 0.34)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], i)
    return [o, W.rod((0, 0, 0.05), (0, 0, 0.14), 0.011, i, name=n + "_neck"), W.rod((0, 0, -0.07), (0, 0, 0.06), 0.021, m["wood"], name=n + "_grip")]


SNK, SNR = 44, 12


def p_viper(m, rng, W, kit, n, r=0.026):
    """A surprised little snake with a tongue. viper_pose() lays it along any path."""
    c, y = W.M("viper1", (0.42, 0.46, 0.22)), W.M("viper2", (0.86, 0.74, 0.36))
    vs, fs = [(0, 0, 0)] * (SNK * SNR), [(k * SNR + i, k * SNR + (i + 1) % SNR, (k + 1) * SNR + (i + 1) % SNR, (k + 1) * SNR + i) for k in range(SNK - 1) for i in range(SNR)] + [tuple(reversed(range(SNR))), tuple(range((SNK - 1) * SNR, SNK * SNR))]
    b = _mesh(W, n + "_coil", vs, fs, c)
    b.data.materials.append(y)
    for p in b.data.polygons:
        p.material_index = 1 if (p.vertices[0] // SNR) % 6 < 2 and len(p.vertices) == 4 else 0
    b["rr"] = r
    h = _grp(n + "_vhead", [W.ball((0, -0.030, 0.004), 0.050, c, scale=(0.92, 1.25, 0.68), name=n + "_skull"), W.ball((0, -0.050, -0.012), 0.040, y, scale=(0.90, 1.15, 0.50), name=n + "_jaw")] +
             [q for sx in (-1, 1) for q in (W.ball((sx * 0.030, -0.052, 0.034), 0.0190, m["white"] if "white" in m else y, seg=16, name=n + "_eyew"), W.ball((sx * 0.032, -0.067, 0.037), 0.0100, m["pupil"], seg=12, name=n + "_eye"))] +
             [_tubes(W, n + "_tongue", [((0, -0.088, -0.010), (0, -0.122, -0.012), 0.0040), ((0, -0.122, -0.012), (0.012, -0.142, -0.008), 0.0032), ((0, -0.122, -0.012), (-0.012, -0.142, -0.008), 0.0032)], m["red"], 8)])
    return [b, h]


def viper_pose(root, pts, face=(0, -1, 0)):
    """pts: the path from tail to neck in the snake's own coordinates; face: where the head looks."""
    p = [Vector(q) for q in pts]
    d = [0.0]
    for a, b in zip(p, p[1:]):
        d.append(d[-1] + (b - a).length)
    ring, k, N = [], 0, []
    for i in range(SNK):
        s = d[-1] * i / (SNK - 1)
        while k < len(p) - 2 and d[k + 1] < s:
            k += 1
        N.append(p[k].lerp(p[k + 1], (s - d[k]) / max(1e-6, d[k + 1] - d[k])))
    N = [N[0]] + [(N[i - 1] + 2 * N[i] + N[i + 1]) / 4 for i in range(1, SNK - 1)] + [N[-1]]
    o = next(c for c in root.children if "_coil" in c.name)
    for i, c in enumerate(N):
        t = (N[min(SNK - 1, i + 1)] - N[max(0, i - 1)])
        q = t.to_track_quat("Z", "Y") if t.length > 1e-6 else Euler((0, 0, 0)).to_quaternion()
        r = o["rr"] * min(1.0, 0.15 + 3.2 * i / SNK) * (1.0 if i < SNK * 0.86 else 0.88)
        ring += [c + q @ Vector((r * math.cos(2 * math.pi * j / SNR), r * math.sin(2 * math.pi * j / SNR), 0)) for j in range(SNR)]
    o.data.vertices.foreach_set("co", [v for c in ring for v in c])
    o.data.update()
    h = next(c for c in root.children if "_vhead" in c.name)
    h.location, h.rotation_euler = N[-1], Vector(face).to_track_quat("-Y", "Z").to_euler()


def p_cargoship(m, rng, W, kit, n, L=1.15, w=0.44, h=0.50):
    """A big grain ship along X, bow at +X, waterline at z = 0. ship_pose() breaks her in two."""
    pl, dk, rail, dark = m["plank"], m["chestwood"], m["wood"], W.M("shiphold", (0.13, 0.085, 0.06))
    def half(sx):
        nu, nv, vs, fs = 26, 17, [], []
        def sec(x, v):
            u = abs(x) / L
            b, top, bot = w * math.sqrt(max(0.0, 1 - u ** 2.6)) + 0.012, h + 0.24 * u ** 2.4, -0.26 + 0.30 * u ** 3
            a = math.pi * v / (nv - 1)
            return (sx * abs(x), -b * math.cos(a) * (1 - 0.10 * math.sin(a)), top - (top - bot) * math.sin(a) ** 0.72)
        for i in range(nu):
            for j in range(nv):
                x = L * (1 - (1 - i / (nu - 1)) ** 1.35)
                p = sec(x, j)
                vs.append((p[0] + (0.045 * math.sin(j * 2.7) if i == 0 else 0.0), p[1], p[2]))
        fs = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]
        hull = _mesh(W, f"{n}_hull{sx}", vs, fs, pl)
        k = len(vs[:nv])
        cap = _mesh(W, f"{n}_hold{sx}", [(v[0] + sx * 0.05, v[1] * 0.96, v[2]) for v in vs[:nv]], [tuple(range(k))], dark)
        deck = _mesh(W, f"{n}_deck{sx}", [(sx * L * i / 20, s * (w * math.sqrt(max(0.0, 1 - (i / 20) ** 2.6))) * 0.97, h - 0.075 + 0.20 * (i / 20) ** 2.4) for i in range(21) for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(20)], dk)
        edge = [_tubes(W, f"{n}_rail{sx}{s}", [(a, b, 0.024) for a, b in zip(q, q[1:])], rail, 10) for s in (0, nv - 1) for q in [[vs[i * nv + s] for i in range(nu)]]]
        return [hull, cap, deck] + edge
    bow, stern = half(1), half(-1)
    sail = _mesh(W, n + "_sailm", [(0.18 + 0.10 * math.sin(math.pi * j / 10) * math.sin(math.pi * (0.15 + 0.7 * i / 12)), -0.40 + 0.80 * i / 12, 0.78 + 0.86 * j / 10) for j in range(11) for i in range(13)], [(j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i) for j in range(10) for i in range(12)], m["sail"])
    sail.rotation_euler.z = 0.9
    bow += [W.rod((0.16, 0, 0.10), (0.16, 0, 1.78), 0.036, rail, name=n + "_mast"), sail, W.ball((0.16, 0, 1.80), 0.045, m["gold"], seg=18, name=n + "_knob")]
    stern += [kit.box(n + "_cabin", (-0.62, 0, h + 0.16), (0.46, 0.46, 0.30), pl, 0.02), kit.box(n + "_roof", (-0.62, 0, h + 0.33), (0.54, 0.54, 0.045), dk, 0.015), kit.box(n + "_cabdoor", (-0.62, -0.235, h + 0.12), (0.15, 0.02, 0.20), dark, 0.01),
              W.rod((-1.02, -0.30, 0.52), (-1.16, -0.36, -0.12), 0.026, rail, name=n + "_oar")]
    return [_grp(n + "_bowhalf", bow), _grp(n + "_sternhalf", stern)]


def ship_pose(root, u, roll=0.0):
    """u 0 whole .. 1 broken in two."""
    for o in root.children:
        k = 1 if "_bowhalf" in o.name else -1
        o.location, o.rotation_euler = (k * 0.26 * u, 0.03 * k * u, -0.10 * u), (roll + 0.10 * k * u, k * 0.30 * u, -k * 0.10 * u)


def p_driftplank(m, rng, W, kit, n, L=0.72):
    """A broken board from the ship, floating; origin at the waterline."""
    return [kit.box(n + "_board", (0, 0, 0.016), (L, 0.17, 0.045), m["plank"], 0.012), kit.box(n + "_bit", (L / 2 - 0.10, 0, 0.044), (0.05, 0.19, 0.022), m["chestwood"], 0.006)]


def p_brook(m, rng, W, kit, n, L=5.2, w=0.52):
    """A little stream along X. brook_pose(root, 1) is full, 0 is a cracked dry bed."""
    bed, ck, wt = W.M("brookbed", (0.44, 0.31, 0.20)), W.M("brookcrack", (0.25, 0.165, 0.105)), m["water"]
    mid = lambda x: 0.10 * math.sin(1.7 * x) + 0.05 * math.sin(3.9 * x + 1.0)     # noqa: E731
    N = 72
    def strip(name, half, z, mat):
        vs = [(-L / 2 + L * i / N, mid(-L / 2 + L * i / N) + s * half * (1 + 0.14 * math.sin(5 * i / 7 + s)), z) for i in range(N + 1) for s in (-1, 1)]
        return _mesh(W, name, vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)], mat)
    o = [strip(n + "_bed", w / 2 + 0.045, 0.012, bed)]
    sg = []
    for i in range(34):
        x = -L / 2 + 0.1 + (L - 0.2) * i / 33
        y0 = mid(x) + (w / 2) * rng.uniform(-0.75, 0.75)
        sg += [((x, y0, 0.013), (x + rng.uniform(0.05, 0.13), y0 + rng.uniform(-0.09, 0.09), 0.013), 0.0065), ((x, y0, 0.013), (x - rng.uniform(0.04, 0.11), y0 + rng.uniform(-0.10, 0.10), 0.013), 0.0055)]
    o.append(_tubes(W, n + "_cracks", sg, ck, 6))
    q = strip(n + "_flow", 1.0, 0.0, wt)
    q["mid"] = [mid(-L / 2 + L * i / N) for i in range(N + 1)]
    q["w"], q["L"] = w, L
    o.append(q)
    o.append(_balls(W, n + "_bank", [((x, mid(x) + s * (w / 2 + rng.uniform(0.05, 0.11)), 0.018), (rng.uniform(0.045, 0.09), rng.uniform(0.04, 0.07), rng.uniform(0.03, 0.05)), (0, 0, rng.uniform(0, 3))) for x in [-L / 2 + 0.12 + (L - 0.24) * i / 26 for i in range(27)] for s in (-1, 1)], m["stone"], 16, 11))
    return o


def brook_pose(root, u, t=0.0):
    q = next(c for c in root.children if "_flow" in c.name)
    q.hide_render = u < 0.015
    M, w, L, N, co = q["mid"], q["w"], q["L"], len(q["mid"]) - 1, []
    for i in range(N + 1):
        x = -L / 2 + L * i / N
        for s in (-1, 1):
            co += [x, M[i] + s * (w / 2) * max(0.02, u ** 0.8) * (1 + 0.14 * math.sin(5 * i / 7 + s) * u + 0.10 * math.sin(0.9 * i - 3.0 * t)), 0.016 + 0.014 * u + 0.006 * u * math.sin(0.7 * i - 5.0 * t)]
    q.data.vertices.foreach_set("co", co)
    q.data.update()


def p_meatbit(m, rng, W, kit, n):
    """A roasted drumstick."""
    return [W.ball((0, 0, 0.055), 0.058, W.M("roast", (0.52, 0.26, 0.13)), scale=(1.0, 0.95, 1.20), name=n + "_meat"), W.rod((0, 0, -0.075), (0, 0, 0.02), 0.013, W.M("bonew", (0.93, 0.88, 0.76)), name=n + "_bone"), W.ball((0.010, 0, -0.082), 0.018, W.M("bonew", (0.93, 0.88, 0.76)), seg=14, name=n + "_knob"), W.ball((-0.012, 0, -0.082), 0.018, W.M("bonew", (0.93, 0.88, 0.76)), seg=14, name=n + "_knob")]


def p_nailmark(m, rng, W, kit, n, r=0.021):
    """A healed mark, seen on both sides of the hand; origin in the middle of the hand."""
    return [W.ball((0, 0, 0), 1.0, W.M("healed", (0.40, 0.17, 0.12)), scale=(r, 0.0665, r * 1.25), seg=24, name=n + "_scar")]


def p_boltdoor(m, rng, W, kit, n, w=0.86, h=1.50):
    """A shut door in its frame with a heavy bar across; facing -Y, origin on the ground."""
    d, f, i = m["chestwood"], m["wood"], W.M("boltiron", (0.30, 0.29, 0.30), rough=0.4, clay=0.2)
    o = [kit.box(n + "_leaf", (-w / 2 + w * (k + 0.5) / 5, 0, h / 2), (w / 5 - 0.008, 0.055, h), d, 0.012) for k in range(5)]
    o += [kit.box(n + "_jamb", (sx * (w / 2 + 0.055), 0, h / 2 + 0.02), (0.11, 0.11, h + 0.04), f, 0.015) for sx in (-1, 1)] + [kit.box(n + "_lintel", (0, 0, h + 0.075), (w + 0.26, 0.12, 0.13), f, 0.015)]
    o += [kit.box(n + "_hook", (sx * (w / 2 - 0.13), -0.055, 0.74), (0.055, 0.09, 0.17), i, 0.01) for sx in (-1, 1)] + [_grp(n + "_bolt", [kit.box(n + "_barwood", (0, -0.075, 0.76), (w + 0.12, 0.060, 0.115), f, 0.018)])]
    return o


def p_snack(m, rng, W, kit, n):
    """A board with bread, cheese, grapes and a cup of milk."""
    o = [kit.box(n + "_board", (0, 0, 0.014), (0.40, 0.25, 0.028), m["wood"], 0.012), W.ball((-0.095, 0.01, 0.062), 0.075, W.M("crustb", (0.80, 0.54, 0.28)), scale=(1.05, 0.85, 0.62), name=n + "_bun")]
    o.append(_mesh(W, n + "_cheese", [(0.02, -0.07, 0.028), (0.13, -0.09, 0.028), (0.10, 0.02, 0.028), (0.02, -0.07, 0.095), (0.13, -0.09, 0.095), (0.10, 0.02, 0.095)], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], W.M("cheese", (0.94, 0.78, 0.36))))
    o.append(_balls(W, n + "_grapes", [((0.02 + 0.026 * (i % 3) + 0.012 * (i // 3 % 2), 0.075 + 0.022 * (i // 3 % 3), 0.045 + 0.022 * (i // 9)), (0.0175,) * 3, None) for i in range(14)], W.M("grapev", (0.42, 0.18, 0.40)), 14, 10))
    return o + _milkcup(W, n)


def _milkcup(W, n):
    c = _lathe(W, n + "_mug", [(0.034, 0.0), (0.038, 0.004), (0.046, 0.095), (0.049, 0.099), (0.043, 0.097), (0.034, 0.020)], W.M("cupclay", (0.68, 0.40, 0.25)), 30)
    k = W.cone((0, 0, 0.078), 0.040, 0.041, 0.006, W.M("milkw", (0.98, 0.96, 0.90)), name=n + "_milktop", bevel=0.0)
    return [_grp(n + "_milkgrp", [c, k], (0.155, 0.065, 0.028))]


def p_moneybox(m, rng, W, kit, n):
    """The chest with a hole bored in its lid (2 Kings 12:9); the lid's top is at z = 0.40."""
    d, g = W.M("boxhole", (0.045, 0.030, 0.022)), W.M("chestbrass", (0.66, 0.46, 0.20), rough=0.35)
    o = [kit.box(n + "_box", (0, 0, 0.165), (0.62, 0.40, 0.33), m["chestwood"], 0.025), kit.box(n + "_lid", (0, 0, 0.365), (0.66, 0.44, 0.070), m["wood"], 0.022)]
    o += [kit.box(n + "_strap", (sx * 0.22, 0, 0.202), (0.050, 0.452, 0.405), g, 0.010) for sx in (-1, 1)] + [_ring(W, n + "_rimh", (0, 0, 0.401), 0.075, 0.016, g, stretch=0.72, n=32), W.ball((0, 0, 0.399), 1.0, d, scale=(0.070, 0.050, 0.006), seg=32, name=n + "_hole")]
    return o + [kit.box(n + "_lock", (0, -0.212, 0.29), (0.085, 0.024, 0.10), g, 0.010)]


def p_brokencolumn(m, rng, W, kit, n):
    """A temple column that gave up: a cracked stump, and its drums on the floor."""
    c, d = m["marble"], W.M("crackd", (0.34, 0.28, 0.24))
    o = [kit.box(n + "_foot", (0, 0, 0.05), (0.34, 0.34, 0.10), c, 0.02), W.cone((0, 0, 0.34), 0.125, 0.120, 0.50, c, name=n + "_stump", bevel=0.01), W.ball((0.03, 0.0, 0.585), 0.110, c, scale=(1.0, 0.95, 0.45), rot=(0.25, 0.3, 0), name=n + "_ragged")]
    o.append(_tubes(W, n + "_crack", [(a, b, 0.0065) for a, b in zip([(-0.02, -0.1245, 0.56), (0.012, -0.1250, 0.47), (-0.018, -0.1250, 0.38), (0.010, -0.1255, 0.28), (-0.006, -0.1265, 0.20)], [(0.012, -0.1250, 0.47), (-0.018, -0.1250, 0.38), (0.010, -0.1255, 0.28), (-0.006, -0.1265, 0.20), (0.012, -0.1265, 0.13)])], d, 6))
    for x, y, a, q in ((0.42, -0.10, 0.5, 0.40), (0.78, 0.14, -0.4, 0.30)):
        k = W.cone((0, 0, 0), 0.118, 0.112, q, c, name=n + "_drum", bevel=0.012)
        k.location, k.rotation_euler = (x, y, 0.118), (math.pi / 2, 0, a)
        o.append(k)
    return o


def p_bunheap(m, rng, W, kit, n, rows=(6, 5, 4, 3, 2, 1), deep=3):
    """A mountain of round loaves, six wide at the bottom."""
    a, b = [], []
    for r, k in enumerate(rows):
        for j in range(max(1, deep - r // 2)):
            for i in range(k):
                (a if (i + j + r) % 3 else b).append((((i - (k - 1) / 2) * 0.150 + rng.uniform(-0.008, 0.008), (j - (max(1, deep - r // 2) - 1) / 2) * 0.140 + rng.uniform(-0.01, 0.01), 0.048 + 0.076 * r), (0.080, 0.072, 0.050), (rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(0, 3))))
    return [_balls(W, n + "_buns", a, W.M("crustb", (0.80, 0.54, 0.28)), 24, 15), _balls(W, n + "_buns2", b, W.M("crustc", (0.70, 0.43, 0.20)), 24, 15)]


def p_linen(m, rng, W, kit, n):
    """A long towel hanging over a hand; origin where it is held."""
    c, r = W.M("towel", (0.94, 0.90, 0.80)), m["red"]
    return [kit.box(n + "_front", (0, -0.030, -0.170), (0.200, 0.022, 0.350), c, 0.010), kit.box(n + "_back", (0, 0.030, -0.120), (0.196, 0.022, 0.250), c, 0.010), W.rod((-0.098, 0, 0.004), (0.098, 0, 0.004), 0.040, c, name=n + "_fold2"), kit.box(n + "_stripe1", (0, -0.0305, -0.285), (0.203, 0.0235, 0.028), r, 0.005), kit.box(n + "_stripe2", (0, -0.0305, -0.235), (0.203, 0.0235, 0.012), r, 0.004)]


# ---------------------------------------------------------------- EP80 to EP100
def p_bow(m, rng, W, kit, n, H=0.86):
    """A bow held upright by its grip, shooting towards +X. bow_pose(root, u) draws the string (and the arrow on it)."""
    w, c = W.M("bowwood", (0.46, 0.27, 0.13), rough=0.5), W.M("bowstring", (0.93, 0.88, 0.74))
    pts = [(-0.16 * (abs(k) / 12) ** 1.7 + 0.03 * (abs(k) / 12) ** 6, 0, H / 2 * k / 12) for k in range(-12, 13)]
    o = [_tubes(W, n + "_limb", [(a, b, 0.021 - 0.009 * abs(i - 11.5) / 12) for i, (a, b) in enumerate(zip(pts, pts[1:]))], w, 14), W.rod((0.0, 0, -0.06), (0.0, 0, 0.06), 0.027, m["red"], name=n + "_grip")]
    o[0].data.materials[0] = w
    for sz in (-1, 1):
        q = _tubes(W, n + "_str", [((0, 0, 0), (0, 0, 1), 0.0045)], c, 8)
        q.location = pts[0 if sz < 0 else -1]
        q["up"] = sz
        o.append(q)
    a = _grp(n + "_nocked", p_arrow(m, rng, W, kit, n + "_ar"))
    a["home"] = 0.26
    return o + [a]


def bow_pose(root, u, arrow=1.0):
    """u 0 at rest .. 1 fully drawn."""
    nk = Vector((-0.14 - 0.24 * u, 0, 0))
    for o in root.children:
        b = o.name.split(".")[0]
        if b.endswith("_str"):
            d = nk - o.location
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = d.to_track_quat("Z", "Y")
            o.scale = (1, 1, d.length)
        elif b.endswith("_nocked"):
            o.location = (nk.x + 0.26, 0, 0.012)
            for q in o.children:
                q.hide_render = q.hide_viewport = arrow < 0.5 or root.hide_render


def p_arrow(m, rng, W, kit, n, L=0.52, big=False):
    """An arrow along +X, its middle at the origin. big=True: thick, with red feathers, to be seen from afar."""
    f = W.M("arrowred", (0.80, 0.14, 0.10)) if big else W.M("arrowfeather", (0.92, 0.88, 0.80))
    k = 2.0 if big else 1.0
    o = [W.rod((-L / 2, 0, 0), (L / 2 - 0.04, 0, 0), 0.0085 * k, W.M("arrowpale", (0.80, 0.60, 0.34)) if big else m["wood"], name=n + "_shaft"), W.ball((L / 2 - 0.022, 0, 0), 0.020 * k ** 0.6, m["iron"], scale=(2.0, 0.55, 0.95), seg=16, name=n + "_tip")]
    for a in (0.0, 2.094, 4.189):
        q = kit.box(n + "_fea", (-L / 2 + 0.055, -0.024 * k * math.sin(a), 0.024 * k * math.cos(a)), (0.090 * k ** 0.6, 0.006 * k, 0.034 * k), f, 0.003)
        q.rotation_euler = (a, 0, 0)
        o.append(q)
    return o


def p_soupbowl(m, rng, W, kit, n, r=0.115):
    """A clay bowl of red lentil soup; its foot is at z = 0. The soup itself is the child "_soup" (scale it away when it is eaten)."""
    c, s, l = W.M("bowlclay", (0.60, 0.36, 0.22)), W.M("redsoup", (0.72, 0.20, 0.08), rough=0.35), W.M("lentil", (0.86, 0.38, 0.14))
    o = [_lathe(W, n + "_bowl", [(0.045, 0.0), (0.050, 0.006), (0.075, 0.020), (r, 0.075), (r + 0.006, 0.098), (r - 0.006, 0.100), (r - 0.016, 0.075), (0.060, 0.024)], c, 40)]
    top = [W.cone((0, 0, 0.0), r - 0.012, r - 0.011, 0.006, s, name=n + "_liq", bevel=0.0)]
    top.append(_balls(W, n + "_len", [((0.83 * r * math.sqrt((i + 0.4) / 26) * math.cos(2.4 * i), 0.83 * r * math.sqrt((i + 0.4) / 26) * math.sin(2.4 * i), 0.004), (0.0105, 0.0105, 0.005), None) for i in range(26)], l, 12, 8))
    return o + [_grp(n + "_soup", top, (0, 0, 0.084))]


def p_mustardplant(m, rng, W, kit, n, H=1.75):
    """A mustard bush as big as a tree: a bundle of stems, broad leaves and clouds of small yellow flowers. Grow it with s."""
    st, lf, l2, y = W.M("muststem", (0.42, 0.50, 0.22)), W.M("mustleaf", (0.36, 0.52, 0.22)), W.M("mustleaf2", (0.48, 0.60, 0.26)), W.M("mustflower", (0.98, 0.80, 0.16))
    seg, l, k, fl = [], [], [], []
    ends = []
    for i in range(11):
        a, q = i * 2 * math.pi / 11 + 0.3, 0.45 + 0.40 * ((i * 5) % 11) / 11
        p0, p1 = Vector((0.025 * math.cos(a), 0.025 * math.sin(a), 0.0)), Vector((0.10 * math.cos(a), 0.08 * math.sin(a), 0.42 * H))
        p2 = Vector((0.62 * q * math.cos(a), 0.48 * q * math.sin(a), H * (0.62 + 0.30 * ((i * 3) % 11) / 11)))
        pm = (p1 + p2) / 2 + Vector((0, 0, 0.07))
        seg += [(p0, p1, 0.034), (p1, pm, 0.026), (pm, p2, 0.019)]
        ends += [p2, pm]
    for i, p in enumerate(ends):
        for j in range(7):
            a = 2.4 * j + i
            c = p + Vector((0.16 * math.cos(a), 0.13 * math.sin(a), rng.uniform(-0.10, 0.10)))
            (l if (i + j) % 3 else k).append((c, (0.115, 0.085, 0.055), (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), a)))
        for j in range(6 if i % 2 == 0 else 2):
            a = 2.4 * j + 1.7 * i
            fl.append((p + Vector((0.13 * math.cos(a), 0.11 * math.sin(a) - 0.05, 0.10 + rng.uniform(-0.03, 0.06))), (0.030, 0.030, 0.026), None))
    for i in range(9):                                        # big leaves low down
        a = 2.4 * i
        l.append((Vector((0.17 * math.cos(a), 0.14 * math.sin(a), 0.16 + 0.055 * i)), (0.13, 0.055, 0.022), (0, -0.45, a)))
    return [_tubes(W, n + "_stem", seg, st, 12), _balls(W, n + "_leaves", l, lf, 18, 11), _balls(W, n + "_leaves2", k, l2, 18, 11), _balls(W, n + "_flowers", fl, y, 14, 9)]


def _idolstone(W):
    return W.M("idolst", (0.50, 0.55, 0.50), rough=0.6), W.M("idolband", (0.80, 0.56, 0.20), rough=0.35)


def p_idol(m, rng, W, kit, n, whole=True, block=True):
    """Dagon: a stone king 1.6 tall with crossed arms on a low block. whole=False leaves out the head and the hands. Origin on the floor."""
    a, g = _idolstone(W)
    z = 0.22 if block else 0.0
    o = [kit.box(n + "_block", (0, 0, 0.11), (0.86, 0.66, 0.22), m["sandstone"], 0.02)] if block else []
    o += [_lathe(W, n + "_skirt", [(0.235, z), (0.245, z + 0.02), (0.215, z + 0.35), (0.195, z + 0.62), (0.235, z + 0.92), (0.225, z + 1.00), (0.10, z + 1.06)], a, 40), _lathe(W, n + "_belt", [(0.196, z + 0.60), (0.212, z + 0.605), (0.214, z + 0.68), (0.198, z + 0.685)], g, 40), _lathe(W, n + "_hem", [(0.240, z + 0.03), (0.254, z + 0.035), (0.250, z + 0.085), (0.234, z + 0.09)], g, 40)]
    o.append(W.ball((0, 0, z + 0.93), 0.20, a, scale=(1.45, 0.90, 0.60), name=n + "_chest"))
    for sx in (-1, 1):
        o += [W.rod((sx * 0.275, 0, z + 0.93), (sx * 0.285, -0.06, z + 0.66), 0.058, a, name=n + "_uparm"), W.rod((sx * 0.285, -0.06, z + 0.66), (sx * 0.135, -0.245, z + 0.70), 0.050, a, name=n + "_fore")]
    if not whole:
        return o + [W.cone((0, 0, z + 1.075), 0.075, 0.060, 0.03, m["stone"], name=n + "_neckcut", bevel=0.004)]
    h = _grp(n + "_headg", p_idolhead(m, rng, W, kit, n + "_h"), (0, 0, z + 1.22))
    return o + [h] + [_grp(n + "_handg", p_idolhand(m, rng, W, kit, n + "_hd"), (sx * 0.115, -0.265, z + 0.705)) for sx in (-1, 1)]


def p_idolhead(m, rng, W, kit, n):
    """The head of the statue, facing -Y; origin in its middle (radius 0.17)."""
    a, g = _idolstone(W)
    d = W.M("idoldark", (0.24, 0.27, 0.25))
    o = [W.ball((0, 0, 0), 0.165, a, scale=(0.95, 0.95, 1.08), name=n + "_face"), kit.box(n + "_beard", (0, -0.110, -0.165), (0.185, 0.110, 0.20), a, 0.03), W.ball((0, -0.168, -0.010), 0.028, a, scale=(0.9, 1.0, 1.5), seg=18, name=n + "_nose"),
         _lathe(W, n + "_crown", [(0.160, 0.055), (0.176, 0.060), (0.176, 0.110), (0.165, 0.115), (0.172, 0.235), (0.190, 0.262), (0.05, 0.285)], g, 40), kit.box(n + "_mouth", (0, -0.169, -0.078), (0.070, 0.012, 0.012), d, 0.003)]
    o += [kit.box(n + "_curl", (0, -0.166, -0.125 - 0.040 * i), (0.165, 0.014, 0.020), d, 0.005) for i in range(4)]
    for sx in (-1, 1):
        o += [W.ball((sx * 0.060, -0.142, 0.022), 0.026, d, scale=(1.25, 0.55, 0.75), seg=18, name=n + "_eye"), W.ball((sx * 0.142, 0.03, -0.09), 0.075, a, scale=(0.7, 0.9, 1.6), name=n + "_hairside"), kit.box(n + "_brow", (sx * 0.060, -0.156, 0.058), (0.075, 0.018, 0.016), d, 0.005)]
    return o


def p_idolhand(m, rng, W, kit, n):
    """One stone fist."""
    a, _ = _idolstone(W)
    return [W.ball((0, 0, 0), 0.062, a, scale=(1.15, 0.95, 1.0), name=n + "_fist"), _balls(W, n + "_fingers", [((-0.036 + 0.024 * i, -0.050, 0.002), (0.0135, 0.018, 0.034), None) for i in range(4)], a, 12, 8)]


def p_cloudwall(m, rng, W, kit, n, w=5.6, h=2.6, dark=False):
    """The cloud that came between them: a high soft wall along X, glowing on its near side."""
    c = W.M("cloudnight", (0.17, 0.17, 0.24)) if dark else W.M("cloudlit", (1.0, 0.86, 0.62), emit=(1.0, 0.70, 0.36), strength=0.22, clay=0.5)
    c2 = W.M("cloudnight2", (0.12, 0.12, 0.18)) if dark else W.M("cloudlit2", (1.0, 0.92, 0.76), emit=(1.0, 0.76, 0.42), strength=0.38, clay=0.5)
    a, b = [], []
    for i in range(84):
        x, z = -w / 2 + w * (i % 14 + 0.5 * ((i // 14) % 2)) / 13.5, 0.05 + h * (i // 14) / 5
        r = rng.uniform(0.27, 0.40)
        (a if i % 3 else b).append(((x + rng.uniform(-0.08, 0.08), rng.uniform(-0.10, 0.10), z + rng.uniform(-0.08, 0.08)), (r * 1.15, r * 0.72, r), None))
    return [_balls(W, n + "_puffs", a, c, 24, 16), _balls(W, n + "_puffs2", b, c2, 24, 16)]


def p_waterskin(m, rng, W, kit, n):
    """A leather water bottle hanging from its neck (the origin); sz = how full it looks."""
    c, d = W.M("skinbag", (0.50, 0.30, 0.17), rough=0.55), W.M("skincork", (0.80, 0.62, 0.38))
    return [_lathe(W, n + "_bag", [(0.004, -0.300), (0.060, -0.290), (0.108, -0.235), (0.112, -0.165), (0.070, -0.090), (0.030, -0.050), (0.028, -0.012), (0.036, 0.0), (0.004, 0.002)], c, 32), W.rod((0, 0, -0.005), (0, 0, 0.030), 0.018, d, name=n + "_cork"), _ring(W, n + "_tie", (0, 0, -0.045), 0.032, 0.008, m["red"], n=20)]


def p_nameboard(m, rng, W, kit, n, words=("HIS NAME", "IS JOHN"), w=0.56, h=0.34, size=0.072):
    """A wax writing board held upright, its text turned to us (-Y); the origin is its middle. board_pose() writes it letter by letter."""
    wax, ink = W.M("waxb", (0.95, 0.86, 0.64), rough=0.45), W.M("waxink", (0.22, 0.12, 0.07))
    o = [kit.box(n + "_wood", (0, 0.004, 0), (w, 0.034, h), m["chestwood"], 0.012), kit.box(n + "_wax", (0, -0.014, 0), (w - 0.055, 0.014, h - 0.055), wax, 0.003)]
    k = 0
    for r, t in enumerate(words):
        z, step = size * 1.55 * ((len(words) - 1) / 2 - r), size * 0.80
        for i, ch in enumerate(t):
            if ch != " ":
                q = _words(W, n + f"_let{k:02d}", ch, size, ink, (step * (i - (len(t) - 1) / 2), -0.024, z))
                q["k"] = k
                o.append(q)
                k += 1
    return o


def board_pose(root, u):
    """u 0 empty .. 1 all written."""
    q = [o for o in root.children if "_let" in o.name]
    for o in q:
        o.hide_render = o.hide_viewport = root.hide_render or o["k"] >= u * len(q) - 1e-6


def p_singrock(m, rng, W, kit, n, r=0.26, col=(0.62, 0.55, 0.47)):
    """A stone with a face. rock_pose(root, open) moves its mouth."""
    c, d = W.M(n.split("_x")[0] + "_rk", col), W.M("rockmouth", (0.16, 0.08, 0.07), rough=0.9)
    o = [W.ball((0, 0, r * 0.80), r, c, scale=(1.18, 0.95, 0.88), name=n + "_body"), W.ball((-r * 0.55, 0.05, r * 0.45), r * 0.62, c, name=n + "_lump"), W.ball((r * 0.60, 0.03, r * 0.40), r * 0.55, c, name=n + "_lump")]
    for sx in (-1, 1):
        o += [W.ball((sx * r * 0.36, -r * 0.83, r * 1.12), r * 0.150, m["eyewhite"], seg=22, name=n + "_ew"), W.ball((sx * r * 0.35, -r * 0.945, r * 1.12), r * 0.088, m["pupil"], seg=18, name=n + "_ep"), W.ball((sx * r * 0.33, -r * 1.025, r * 1.155), r * 0.026, m["spark"], seg=10, name=n + "_es")]
    return o + [W.ball((0, -r * 0.90, r * 0.66), 1.0, d, scale=(r * 0.26, r * 0.07, r * 0.20), seg=24, name=n + "_sing")]


def rock_pose(root, k, r=0.26):
    for o in root.children:
        if "_sing" in o.name:
            o.scale = (r * (0.30 - 0.08 * k), r * 0.07, r * (0.035 + 0.215 * k))


def p_palmfrond(m, rng, W, kit, n, L=0.62):
    """A palm branch for waving: held at the foot of its stem (the origin), leaning up along +Z."""
    st = [(0.10 * (i / 8) ** 2, 0, L * i / 8) for i in range(9)]
    lv = []
    for i in range(1, 9):
        x, _, z = st[i]
        q = 0.20 * math.sin(math.pi * (0.18 + 0.74 * i / 8))
        for sx in (-1, 1):
            lv.append(((x + sx * q * 0.62, 0, z + 0.07), (q * 0.78, 0.010, 0.021), (0, -sx * 0.72, 0)))
    return [_tubes(W, n + "_rib", [(a, b, 0.012 - 0.0008 * i) for i, (a, b) in enumerate(zip(st, st[1:]))], W.M("frondrib", (0.55, 0.58, 0.28)), 10), _balls(W, n + "_leaf", lv, m["palmleaf"], 16, 9)]


def p_incense(m, rng, W, kit, n):
    """The little golden altar of incense, with glowing coals on top (its top is at z = 0.60)."""
    hot = W.M("hotcoal", (0.75, 0.20, 0.06), emit=(1.0, 0.25, 0.04), strength=1.3, clay=0.1)
    o = [kit.box(n + "_foot", (0, 0, 0.03), (0.42, 0.42, 0.06), m["gold"], 0.012), kit.box(n + "_body", (0, 0, 0.30), (0.34, 0.34, 0.50), m["gold"], 0.014), kit.box(n + "_top", (0, 0, 0.565), (0.44, 0.44, 0.07), m["gold"], 0.014)]
    o += [W.cone((sx * 0.18, sy * 0.18, 0.635), 0.036, 0.010, 0.09, m["gold"], name=n + "_horn", bevel=0.0) for sx in (-1, 1) for sy in (-1, 1)]
    return o + [_balls(W, n + "_coals", [((0.11 * math.sqrt(i / 12) * math.cos(2.4 * i), 0.11 * math.sqrt(i / 12) * math.sin(2.4 * i), 0.612), (0.030, 0.027, 0.022), None) for i in range(12)], hot, 14, 9)]


def p_goat(m, rng, W, kit, n, col=(0.42, 0.28, 0.18)):
    """A goat with a beard and short horns, facing -Y, about 0.75 tall."""
    D, L, h = W.M(n.split("_x")[0] + "_gt", col), W.M("oxcream", (0.93, 0.87, 0.76)), W.M("oxhorn", (0.86, 0.79, 0.62), rough=0.5)
    o = [W.ball((0, 0.06, 0.40), 0.165, D, scale=(0.92, 1.62, 0.98), name=n + "_body"), W.rod((0, -0.16, 0.45), (0, -0.27, 0.60), 0.075, D, name=n + "_neck"), W.ball((0, -0.32, 0.655), 0.098, D, scale=(0.88, 1.12, 1.0), name=n + "_head"),
         W.ball((0, -0.415, 0.615), 0.062, L, scale=(0.95, 1.05, 0.80), name=n + "_muz"), W.cone((0, -0.420, 0.520), 0.010, 0.032, 0.11, L, name=n + "_beard", bevel=0.0), W.ball((0, 0.345, 0.500), 0.036, D, scale=(0.8, 0.9, 1.4), rot=(-0.5, 0, 0), name=n + "_tail")]
    for sx in (-1, 1):
        hp = [(sx * 0.036, -0.295, 0.735), (sx * 0.050, -0.270, 0.800), (sx * 0.066, -0.225, 0.840), (sx * 0.080, -0.170, 0.850)]
        o += [_tubes(W, n + "_horn", [(a, b, 0.018 - 0.004 * i) for i, (a, b) in enumerate(zip(hp, hp[1:]))], h), W.ball((sx * 0.115, -0.285, 0.665), 1.0, D, scale=(0.060, 0.020, 0.030), rot=(0, sx * 0.45, 0), seg=18, name=n + "_ear"),
              W.ball((sx * 0.066, -0.385, 0.672), 0.019, m["pupil"], seg=14, name=n + "_eye"), W.ball((sx * 0.062, -0.402, 0.680), 0.0055, m["spark"], seg=8, name=n + "_spk"), W.ball((sx * 0.024, -0.478, 0.628), 0.009, m["mouth"], seg=10, name=n + "_nos")]
        for y in (-0.13, 0.25):
            o += [W.rod((sx * 0.080, y, 0.0), (sx * 0.080, y, 0.34), 0.032, D, name=n + "_leg"), W.ball((sx * 0.080, y - 0.006, 0.018), 0.036, m["mane2"], scale=(1, 1.1, 0.6), seg=14, name=n + "_hoof")]
    return o


def p_lips(m, rng, W, kit, n):
    """A small mouth, for the one woman whose lips move without a sound. Scale it with sz."""
    return [W.ball((0, 0, 0), 1.0, W.M("lipred", (0.56, 0.20, 0.18)), scale=(0.040, 0.012, 0.022), seg=24, name=n + "_lip"), W.ball((0, -0.006, 0), 1.0, m["mouth"], scale=(0.026, 0.010, 0.012), seg=20, name=n + "_in")]


def p_grainheap(m, rng, W, kit, n, r=0.70, h=0.62, count=900):
    """A golden heap of grain; its foot is at z = 0."""
    a, b = W.M("grainm", (0.90, 0.66, 0.26)), W.M("grainm2", (0.97, 0.80, 0.42))
    prof = [(r, 0.0), (r * 0.93, h * 0.09), (r * 0.70, h * 0.36), (r * 0.42, h * 0.68), (r * 0.16, h * 0.93), (0.001, h)]
    it = []
    for i in range(count):
        q = math.sqrt((i + 0.5) / count)
        a0 = 2.399963 * i
        z = next(z0 + (z1 - z0) * (r0 / r - q) / max(1e-6, (r0 - r1) / r) for (r0, z0), (r1, z1) in zip(prof, prof[1:]) if r1 / r <= q)
        it.append(((r * q * math.cos(a0), r * q * math.sin(a0), z + 0.012), (0.021, 0.012, 0.011), (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0, 3))))
    return [_lathe(W, n + "_core", prof, a, 48), _balls(W, n + "_g", it[::2], a, 8, 6), _balls(W, n + "_g2", it[1::2], b, 8, 6)]


def p_drinkcamel(m, rng, W, kit, n, blanket=(0.62, 0.16, 0.14), trim="gold"):
    """The clay camel with a neck that can go down to the water: camelneck_pose()."""
    o = p_camel(m, rng, W, kit, n, blanket=blanket, trim=trim)
    piv, up, seen = Vector((0, -0.60, 0.80)), [], 0
    for q in o:
        b = q.name.split(".")[0].rsplit("_", 1)[-1]
        if b == "neck":
            seen += 1
        if b in ("head", "muzzle", "tuft", "ear", "eye", "spk", "nostril") or (b == "neck" and seen == 2):
            q.location = q.location - piv
            up.append(q)
    return [q for q in o if q not in up] + [W.ball(piv, 0.100, W.M("camel", (0.74, 0.55, 0.36)), name=n + "_bend"), _grp(n + "_neckg", up, piv)]


def camelneck_pose(root, a, nod=0.0):
    """a 0 head up .. 1 muzzle in the water."""
    for o in root.children:
        if o.name.split(".")[0].endswith("_neckg"):
            o.rotation_euler = (1.72 * a + nod, 0, 0)


def p_camelrow(m, rng, W, kit, n, rows=((0.0, 3), (0.95, 4)), s=0.72, gap=0.80):
    """More camels behind the first ones, all looking at us. camelrow_pose() lets them sway."""
    base = [_merge(W, f"{n}_base{i}", p_camel(m, rng, W, kit, f"{n}{i}", blanket=c)) for i, c in enumerate(((0.20, 0.36, 0.40), (0.62, 0.16, 0.14), (0.42, 0.24, 0.44)))]
    out = []
    for r, (y, k) in enumerate(rows):
        for i in range(k):
            o = _again(base[(i + r) % 3], f"{n}_t{r}{i}")
            o.location, o.rotation_euler, o.scale = ((i - (k - 1) / 2) * gap + 0.12 * (r % 2), y, 0), (0, 0, rng.uniform(-0.30, 0.30)), (s,) * 3
            o["rz0"], o["ph"] = o.rotation_euler.z, rng.random()
            out.append(o)
    return out


def camelrow_pose(root, t):
    for o in root.children:
        o.rotation_euler = (0.035 * math.sin(t * 1.6 + 6 * o["ph"]), 0, o["rz0"] + 0.14 * math.sin(t * 0.9 + 9 * o["ph"]))


def p_trough(m, rng, W, kit, n, L=1.5, w=0.42, h=0.34, water=0.27):
    """A long stone drinking trough along X, with water in it."""
    a, t = m["sandstone"], 0.075
    o = [kit.box(n + "_side", (0, sy * (w / 2 - t / 2), h / 2), (L, t, h), a, 0.018) for sy in (-1, 1)] + [kit.box(n + "_end", (sx * (L / 2 - t / 2), 0, h / 2), (t, w - 2 * t + 0.02, h), a, 0.012) for sx in (-1, 1)]
    return o + [kit.box(n + "_floor", (0, 0, 0.03), (L - t, w - t, 0.05), a, 0.0), kit.box(n + "_water", (0, 0, water), (L - 2 * t + 0.02, w - 2 * t + 0.02, 0.012), m["water"], 0.0)]


def p_openpalm(m, rng, W, kit, n, col=(0.60, 0.40, 0.26)):
    """One big open hand, palm up, the fingers towards +X. Its middle is the origin; tilt it to the camera with rx."""
    a = W.M("bigpalm", col)
    o = [W.ball((0, 0, 0), 1.0, a, scale=(0.33, 0.27, 0.085), seg=48, name=n + "_palm"), W.rod((-0.24, 0, -0.012), (-0.95, 0, -0.05), 0.135, a, name=n + "_wrist"), W.ball((-0.13, -0.17, 0.035), 1.0, a, scale=(0.17, 0.095, 0.075), seg=32, name=n + "_heel"), W.ball((-0.10, 0.17, 0.028), 1.0, a, scale=(0.17, 0.085, 0.070), seg=32, name=n + "_heel2")]
    for i, (y, L) in enumerate(((-0.185, 0.30), (-0.065, 0.36), (0.060, 0.35), (0.180, 0.27))):
        p = [(0.20, y * 0.92, 0.0), (0.20 + 0.55 * L, y * 1.05, 0.035), (0.20 + L, y * 1.10, 0.100)]
        r = 0.064 if i < 3 else 0.055
        o += [_tubes(W, n + "_finger", [(p[0], p[1], r), (p[1], p[2], r * 0.95)], a, 24), W.ball(p[1], r * 1.005, a, name=n + "_joint"), W.ball(p[2], r * 0.95, a, name=n + "_tip")]
    t = [(-0.06, -0.20, 0.02), (0.10, -0.345, 0.075), (0.25, -0.385, 0.130)]
    return o + [_tubes(W, n + "_thumb", [(t[0], t[1], 0.072), (t[1], t[2], 0.066)], a, 24), W.ball(t[1], 0.072, a, name=n + "_joint"), W.ball(t[2], 0.066, a, name=n + "_tip")]


def p_soilslice(m, rng, W, kit, n, w=3.4, h=1.45):
    """A slice through a field: grass on top (z = 0 is the ground people stand on), brown earth with stones, roots and a worm. Its cut face is at y = -0.26."""
    e1, e2, st = W.M("earth1", (0.44, 0.29, 0.18)), W.M("earth2", (0.34, 0.215, 0.13)), m["rock"]
    o = [kit.box(n + "_turf", (0, 0.45, -0.045), (w, 1.5, 0.11), W.M("turf", (0.42, 0.50, 0.20)), 0.030), kit.box(n + "_top", (0, 0.47, -0.30), (w - 0.03, 1.45, 0.44), e1, 0.020), kit.box(n + "_low", (0, 0.47, -0.52 - (h - 0.52) / 2), (w - 0.03, 1.45, h - 0.52), e2, 0.020)]
    o.append(_balls(W, n + "_seam", [((-w / 2 + 0.05 + i * w / 44, -0.262, -0.525 + 0.018 * math.sin(i * 1.3)), (0.055, 0.020, 0.034), None) for i in range(44)], e1, 14, 9))
    o.append(_balls(W, n + "_blade", [((-w / 2 + 0.03 + i * w / 120, -0.295 + 0.03 * math.sin(i * 2.1), 0.022), (0.009, 0.007, 0.050), (0.2 * math.sin(i), 0.25 * math.sin(i * 1.7), 0)) for i in range(120)], W.M("turf2", (0.36, 0.46, 0.17)), 8, 6))
    o.append(_balls(W, n + "_stone", [((x, -0.262, z), (r * 1.25, 0.040, r), (0, rng.uniform(-0.4, 0.4), 0)) for x, z, r in ((-1.05, -0.36, 0.070), (-0.72, -0.98, 0.095), (0.78, -0.42, 0.060), (1.10, -0.88, 0.085), (0.36, -1.10, 0.070), (-1.28, -0.80, 0.055), (-0.30, -1.30, 0.060), (1.32, -0.30, 0.050), (-0.42, -0.62, 0.045))], st, 20, 14))
    wm = [(0.52 + 0.030 * k, -0.272, -0.72 + 0.022 * math.sin(k * 1.1)) for k in range(9)]
    return o + [_tubes(W, n + "_worm", [(a, b, 0.016) for a, b in zip(wm, wm[1:])], W.M("wormc", (0.86, 0.52, 0.46)))]


def p_twins(m, rng, W, kit, n):
    """Two newborn brothers on a blanket: the first one (red hair) lies at +X, and the second one holds him by the foot."""
    k, s1, s2 = m["babyskin"], m["swaddle"], W.M("swaddle2", (0.62, 0.74, 0.70))
    r, b = W.M("babyred", (0.55, 0.19, 0.08)), W.M("babybrown", (0.26, 0.15, 0.09))
    o = [W.ball((0, 0.02, 0.035), 1.0, W.M("babyrug", (0.52, 0.30, 0.34)), scale=(0.98, 0.36, 0.040), seg=48, name=n + "_rug")]
    for x, sw, hair, q in ((0.38, s1, r, 1), (-0.52, s2, b, 1)):
        o += [W.ball((x - 0.02, 0, 0.165), 0.150, sw, scale=(1.75, 0.95, 0.92), name=n + "_wrap"), W.ball((x + 0.33, -0.01, 0.215), 0.150, k, name=n + "_face"), W.ball((x + 0.355, 0.022, 0.250), 0.143, hair, scale=(1.0, 1.0, 0.95), name=n + "_hair")]
        for sx in (-1, 1):
            o += [W.ball((x + 0.318 + sx * 0.055, -0.143, 0.215), 0.021, m["pupil"], seg=16, name=n + "_eye"), W.ball((x + 0.312 + sx * 0.055, -0.162, 0.223), 0.0062, m["spark"], seg=8, name=n + "_spk"), W.ball((x + 0.318 + sx * 0.092, -0.118, 0.178), 0.026, m["pig"], scale=(1, 0.4, 0.8), seg=14, name=n + "_cheek")]
        o.append(W.ball((x + 0.318, -0.160, 0.190), 0.015, k, seg=12, name=n + "_nose"))
        o += [_tubes(W, n + "_band", [((x - 0.17 + 0.12 * i, -0.139 * (1 - 0.10 * abs(i - 1)), 0.10), (x - 0.10 + 0.12 * i, -0.139 * (1 - 0.10 * abs(i - 1)), 0.235), 0.010) for i in range(3)], W.M("swband", (0.80, 0.66, 0.44)))]
    o += [W.rod((0.16, -0.055, 0.155), (0.04, -0.075, 0.185), 0.040, k, name=n + "_leg"), W.ball((0.015, -0.080, 0.215), 1.0, k, scale=(0.036, 0.040, 0.066), rot=(0, 0.15, 0), seg=22, name=n + "_foot"), _balls(W, n + "_toes", [((-0.004 + 0.004 * i, -0.110 + 0.016 * i, 0.280 - 0.003 * abs(i - 1)), (0.0115, 0.0105, 0.012), None) for i in range(5)], k, 12, 8)]
    return o + [W.rod((-0.30, -0.100, 0.200), (-0.050, -0.112, 0.200), 0.036, s2, name=n + "_sleeve"), W.ball((-0.018, -0.114, 0.190), 0.046, k, name=n + "_hand"), _balls(W, n + "_fing", [((0.020, -0.128 + 0.004 * i, 0.212 - 0.019 * i), (0.026, 0.013, 0.0105), None) for i in range(4)], k, 12, 8)]


def p_mustardseed(m, rng, W, kit, n, r=0.013):
    """One tiny round golden-brown seed."""
    return [W.ball((0, 0, 0), r, W.M("mustseed", (0.72, 0.46, 0.14), rough=0.45), scale=(1.0, 0.94, 0.90), seg=24, name=n + "_seed")]


def p_seedling(m, rng, W, kit, n, h=0.16):
    """One little green shoot with two round leaves (grow it with s)."""
    a, b = W.M("sprout", (0.36, 0.62, 0.20)), W.M("sprout2", (0.50, 0.74, 0.28))
    p = [Vector((0.012 * math.sin(2.2 * i / 5), 0, h * i / 5)) for i in range(6)]
    o = [_tubes(W, n + "_stem", [(u, v, 0.0085) for u, v in zip(p, p[1:])], a, 14)]
    for sx in (-1, 1):
        o.append(W.ball(p[-1] + Vector((sx * 0.050, -0.006, 0.020)), 1.0, b, scale=(0.055, 0.034, 0.012), rot=(0.25, -sx * 0.42, 0), seg=28, name=n + "_leaf"))
    return o + [W.ball(p[-1], 0.013, a, seg=16, name=n + "_tip")]


def p_legion(m, rng, W, kit, n, rows=((0.0, 5), (0.46, 6), (0.92, 7), (1.38, 8)), s=0.74, gap=0.52, cols=None, tag=""):
    """Soldiers with round helmets and spears, row over row. legion_pose() makes them march."""
    base, sk, robe = [], [(0.60, 0.40, 0.26), (0.52, 0.34, 0.22), (0.66, 0.46, 0.31)], list(cols or [(0.46, 0.26, 0.20), (0.50, 0.29, 0.22), (0.42, 0.25, 0.22)])
    for i in range(3):
        parts, h = W.figure(m, W.M(f"lgr{tag}{i}", robe[i]), W.M(f"psk{i}", sk[i]), cloth=None, beard=i == 1, arms="staff")
        x, y, _ = h["R"]
        parts += [W.rod((x, y - 0.03, 0.02), (x, y - 0.03, 1.50), 0.018, m["wood"], name="pole"), W.cone((x, y - 0.03, 1.57), 0.036, 0.002, 0.16, m["iron"], name="tip", bevel=0)]
        hm = p_helmet(m, rng, W, kit, f"{n}_hm{i}")
        for q in hm:
            q.location = q.location + Vector((0, 0, 1.205))
        parts += hm
        bpy.context.view_layer.update()
        base.append(_merge(W, f"{n}_base{i}", parts))
    out = []
    for r, (y, k) in enumerate(rows):
        for i in range(k):
            o = _again(base[(i * 2 + r) % 3], f"{n}_g{r}{i}")
            o.location, o.rotation_euler, o.scale = ((i - (k - 1) / 2) * gap, y, 0), (0, 0, rng.uniform(-0.06, 0.06)), (s,) * 3
            o["row"], o["r0"] = r, o.rotation_euler.z
            out.append(o)
    return out


def legion_pose(root, t, march=0.0, turn=0.0):
    """march 0..1: they march on the spot in step; turn: which way they all look."""
    for o in root.children:
        if "r0" in o:
            o.location.z = 0.05 * march * abs(math.sin(t * 6.5))
            o.rotation_euler = (0, 0.05 * march * math.sin(t * 6.5), o["r0"] + turn)


def p_clothesline(m, rng, W, kit, n, cols=((0.62, 0.26, 0.22), (0.26, 0.44, 0.52), (0.84, 0.62, 0.26), (0.44, 0.52, 0.30)), w=1.9, h=1.02):
    """Finished coats and robes on a line between two poles."""
    o = [W.rod((sx * w / 2, 0, 0), (sx * w / 2, 0, h + 0.06), 0.026, m["wood"], name=n + "_pole") for sx in (-1, 1)]
    seg = [(Vector((-w / 2 + w * i / 16, 0, h - 0.045 * math.sin(math.pi * i / 16))), Vector((-w / 2 + w * (i + 1) / 16, 0, h - 0.045 * math.sin(math.pi * (i + 1) / 16))), 0.008) for i in range(16)]
    o.append(_tubes(W, n + "_line", seg, W.M("ropec", (0.72, 0.58, 0.38)), 10))
    k = len(cols)
    for i, c in enumerate(cols):
        x, a, b = (i - (k - 1) / 2) * w / (k + 0.35), W.M(f"{n}_w{i}", c, rough=0.9), W.M(f"{n}_t{i}", tuple(0.45 + 0.5 * q for q in c), rough=0.9)
        z = h - 0.050
        o += [W.cone((x, 0, z - 0.25), 0.165, 0.105, 0.46, a, name=n + "_robe", bevel=0.02), W.cone((x, 0, z - 0.455), 0.170, 0.167, 0.030, b, name=n + "_hem", bevel=0.008), W.cone((x, 0, z - 0.020), 0.050, 0.048, 0.020, b, name=n + "_neck", bevel=0.006)]
        for sx in (-1, 1):
            o += [W.rod((x + sx * 0.075, 0, z - 0.060), (x + sx * 0.190, 0, z - 0.235), 0.045, a, name=n + "_sleeve"), W.ball((x + sx * 0.190, 0, z - 0.235), 0.047, b, scale=(1, 1, 0.6), rot=(0, -sx * 0.55, 0), name=n + "_cuff"), W.ball((x + sx * 0.055, -0.012, z + 0.012), 0.016, m["wood"], scale=(0.7, 0.9, 1.8), seg=12, name=n + "_peg")]
    return o


def seapath_pose(root, u):
    """The sea of p_seapath: u 0 = closed and flat, 1 = two walls with the dry path between them."""
    k = max(0.0, min(1.0, u))
    k = k * k * (3 - 2 * k)
    for o in root.children:
        b = o.name.split(".")[0].rsplit("_", 1)[-1]
        if b.startswith("folk"):
            o.hide_render = u < 0.98
        elif b in ("inner", "front", "foam", "streak", "fishes"):
            if "sx" not in o:
                o["sx"] = 1.0 if sum(c[0] for c in o.bound_box) > 0 else -1.0
            o.location.x = -o["sx"] * 0.60 * (1 - k)
            o.scale = (1.0, 1.0, max(0.022, k))


def p_eldergroup(m, rng, W, kit, n, n_back=7):
    """Families on the move, seen from the front: grown-ups, children and bundles. eldergroup_pose() lets them walk."""
    out = []
    base = [_folk(m, W, f"{n}_base{i}", i, spear=i == 3) for i in range(6)]
    spots = [(-0.95, 0.10, 0.78), (0.0, 0.0, 0.80), (0.92, 0.12, 0.78), (-0.48, 0.42, 0.58), (0.48, 0.40, 0.55), (-1.30, 0.75, 0.80), (-0.10, 0.80, 0.78), (0.72, 0.85, 0.80), (1.40, 0.78, 0.60), (-0.72, 1.20, 0.78), (0.28, 1.25, 0.58), (1.12, 1.28, 0.80), (-1.55, 1.55, 0.78), (-0.25, 1.65, 0.80), (0.70, 1.70, 0.78), (1.60, 1.60, 0.80)]
    for i, (x, y, s) in enumerate(spots):
        o = _again(base[(i * 5 + 1) % 6], f"{n}_g{i:02d}")
        o.location, o.rotation_euler, o.scale = (x, y, 0), (0, 0, rng.uniform(-0.15, 0.15)), (s,) * 3
        o["ph"], o["r0"] = rng.random(), o.rotation_euler.z
        out.append(o)
    return out


def eldergroup_pose(root, t, walk=0.0, turn=0.0):
    for o in root.children:
        if "ph" in o:
            o.location.z = 0.045 * walk * abs(math.sin(t * 6.0 + 6 * o["ph"]))
            o.rotation_euler = (0, 0.05 * walk * math.sin(t * 6.0 + 6 * o["ph"]), o["r0"] + turn)


def p_ragheap(m, rng, W, kit, n, r=0.22, count=16):
    """A heap of old rags: crumpled, faded cloth in many colours."""
    from mathutils import noise
    cols = [W.M("ragc%d" % i, c, rough=1.0) for i, c in enumerate(((0.50, 0.42, 0.34), (0.38, 0.44, 0.48), (0.56, 0.34, 0.26), (0.62, 0.56, 0.42), (0.40, 0.42, 0.30)))]
    o = []
    for i in range(count):
        a, k = 2.4 * i, (1 - i / count) ** 0.7
        b = W.ball((r * k * math.cos(a), 0.75 * r * k * math.sin(a), 0.030 + 0.115 * (1 - k)), 1.0, cols[i % 5], scale=(rng.uniform(0.075, 0.105), rng.uniform(0.055, 0.080), rng.uniform(0.030, 0.045)), rot=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, 3)), seg=26, name=n + "_ragball")
        for v in b.data.vertices:
            v.co *= 1.0 + 0.55 * noise.noise(v.co * 3.1 + Vector((i, 2.0 * i, 0.0)))
        o.append(b)
    return o


def p_armsling(m, rng, W, kit, n, rags=True):
    """Worn on the robe, z = 0 under the arms: a loop of rope round the chest and, under each arm, old rags so that it does not hurt."""
    from mathutils import noise
    o = [_ring(W, n + "_loop", (0, 0, 0.0), 0.205, 0.014, m["straw"], n=36, k=10)]
    if rags:
        cols = [W.M("ragc%d" % i, c, rough=1.0) for i, c in enumerate(((0.50, 0.42, 0.34), (0.38, 0.44, 0.48), (0.56, 0.34, 0.26), (0.62, 0.56, 0.42), (0.40, 0.42, 0.30)))]
        for sx in (-1, 1):
            for i in range(5):
                a = math.radians(-60 + 30 * i)
                b = W.ball((sx * 0.215 * math.cos(a), 0.215 * math.sin(a), 0.004 + 0.010 * (i % 2)), 1.0, cols[(i + (2 if sx > 0 else 0)) % 5], scale=(0.040, 0.062, 0.034), rot=(0, 0, a if sx > 0 else math.pi - a), seg=24, name=n + "_pad")
                for v in b.data.vertices:
                    v.co *= 1.0 + 0.45 * noise.noise(v.co * 3.0 + Vector((i * sx, i, 1.0)))
                o.append(b)
    return o


def p_pullrope(m, rng, W, kit, n, r=0.013):
    """A straight rope along +X, one unit long: stretch with sx through its child."""
    return [_tubes(W, n + "_pull", [((0, 0, 0), (1.0, 0, 0), r)], m["straw"], 12)]


def pullrope_pose(root, a, b):
    """Stretch the rope from point a to point b (in the root's own space)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    for o in root.children:
        o.matrix_local = Matrix.Translation(a) @ d.to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Diagonal((max(1e-3, d.length), 1.0, 1.0, 1.0))


def p_scuffle(m, rng, W, kit, n, r=0.62, count=22):
    """A comic fight: a rolling ball of dust with helmets, spears and hands sticking out of it. scuffle_pose() turns it."""
    o = []
    d = W.M("scuffdust", (0.95, 0.90, 0.80), rough=1.0)
    for k in range(count):
        z = 1 - 2 * (k + 0.5) / count
        a, q = 2.39996 * k, math.sqrt(max(0.0, 1 - z * z))
        b = W.ball((0, 0, 0), 1.0, d, scale=(0.26 * r / 0.62,) * 3, seg=26, name=f"{n}_sc{k:02d}")
        b["a"], b["q"], b["zz"], b["ph"] = a, q * 0.62 * r / 0.62, z * 0.52 * r / 0.62, rng.random() * 6.28
        o.append(b)
    hand, tip = W.M("scuffhand", (0.60, 0.40, 0.26)), m["iron"]
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        up = 0.15 + 0.75 * rng.random()
        v = Vector((math.cos(a) * math.cos(up), 0.55 * math.sin(a) * math.cos(up) - 0.25, math.sin(up))).normalized()
        if k % 2:
            g = [W.rod(v * 0.35 * r / 0.62, v * 1.10 * r / 0.62, 0.017, m["wood"], name=n + "_scpole"), W.cone(tuple(v * 1.16 * r / 0.62), 0.036, 0.002, 0.15, tip, name=n + "_sctip", bevel=0)]
            g[1].rotation_euler = v.to_track_quat("Z", "Y").to_euler()
        else:
            g = [W.rod(v * 0.40 * r / 0.62, v * 0.92 * r / 0.62, 0.050, W.M("lgrA0" if k == 0 else "lgrC0", (0.30, 0.40, 0.52) if k == 0 else (0.62, 0.48, 0.20)), name=n + "_scarm"), W.ball(tuple(v * 0.97 * r / 0.62), 0.062, hand, name=n + "_schand")]
        bpy.context.view_layer.update()
        e = _merge(W, f"{n}_st{k}", g)
        e["ph"] = rng.random() * 6.28
        o.append(e)
    for k, (x, z) in enumerate(((-0.42, 0.55), (0.46, 0.48))):
        hm = p_helmet(m, rng, W, kit, f"{n}_sh{k}")
        bpy.context.view_layer.update()
        e = _merge(W, f"{n}_hl{k}", hm)
        e["x"], e["z"], e["ph"] = x * r / 0.62, z * r / 0.62, 3.0 * k
        o.append(e)
    return o


def scuffle_pose(root, t):
    for o in root.children:
        b = o.name.split(".")[0].rsplit("_", 1)[-1]
        if b.startswith("sc") and "q" in o:
            a = o["a"] + 2.6 * t
            k = 1.0 + 0.10 * math.sin(9.0 * t + o["ph"])
            o.location = (o["q"] * math.cos(a) * k, 0.62 * o["q"] * math.sin(a) * k, o["zz"] * k + 0.60)
        elif b.startswith("st"):
            o.matrix_local = Matrix.Translation((0, 0, 0.60 + 0.05 * math.sin(11 * t + o["ph"]))) @ Matrix.Rotation(0.28 * math.sin(7.0 * t + o["ph"]), 4, "Y") @ Matrix.Diagonal((1, 1, 1, 1)) @ Matrix.Scale(1.05 + 0.38 * abs(math.sin(5.0 * t + o["ph"])), 4)
        elif b.startswith("hl"):
            o.matrix_local = Matrix.Translation((o["x"], -0.30, 0.55 + o["z"] + 0.12 * abs(math.sin(8.0 * t + o["ph"])))) @ Matrix.Rotation(0.5 * math.sin(6.0 * t + o["ph"]), 4, "Y")


def p_royalcart(m, rng, W, kit, n, L=1.62):
    """A travelling carriage behind a horse at the origin (that faces -Y): floor at z = 0.44 from y 0.78 to 0.78 + L, a bench along +X so that two people sit side by side
    and look out over the low side (-X). Its four wheels turn with roll_wheels()."""
    wd, gd, gr = W.M("cartwood", (0.42, 0.12, 0.14)), m["gold"], W.M("cartgreen", (0.16, 0.36, 0.26))
    y0, y1, ym = 0.78, 0.78 + L, 0.78 + L / 2
    o = [kit.box(n + "_floor", (0, ym, 0.420), (0.80, L, 0.05), wd, 0.012), kit.box(n + "_back", (0.385, ym, 0.70), (0.045, L, 0.54), wd, 0.015), kit.box(n + "_low", (-0.385, ym, 0.495), (0.040, L, 0.13), wd, 0.012),
         kit.box(n + "_seat", (0.215, ym, 0.555), (0.30, L - 0.10, 0.20), gr, 0.030), kit.box(n + "_front", (0, y0 + 0.02, 0.60), (0.78, 0.045, 0.34), wd, 0.014), kit.box(n + "_rear", (0, y1 - 0.02, 0.60), (0.78, 0.045, 0.34), wd, 0.014)]
    o += [W.rod((-0.41, y0, z), (-0.41, y1, z), 0.018, gd, name=n + "_trim") for z in (0.435, 0.565)]
    o += [W.rod((0, y0 + 0.05, 0.44), (0, -0.10, 0.60), 0.026, wd, name=n + "_pole")]
    for x in (-0.37, 0.37):
        for y in (y0 + 0.04, y1 - 0.04):
            o.append(W.rod((x, y, 0.45), (x, y, 1.80), 0.018, gd, name=n + "_post"))
            o.append(W.ball((x, y, 1.90), 0.036, gd, name=n + "_knob"))
    o.append(kit.box(n + "_roof", (0, ym, 1.82), (0.92, L + 0.14, 0.05), m["red"], 0.022))
    tr = []
    for k in range(int(L / 0.09)):
        for x in (-0.455, 0.455):
            tr.append(((x, y0 - 0.03 + 0.09 * (k + 0.5) * (L + 0.06) / (int(L / 0.09) * 0.09), 1.765), (0.012, 0.030, 0.045), None))
    o.append(_balls(W, n + "_fringe", tr, gd, 12, 8))
    for i, (x, y) in enumerate(((-0.47, y0 + 0.30), (0.47, y0 + 0.30), (-0.47, y1 - 0.30), (0.47, y1 - 0.30))):
        parts = [_ring(W, f"{n}_rm{i}", (0, 0, 0), 0.290, 0.030, wd, rot=(0, math.pi / 2, 0), n=44, k=12), W.ball((0, 0, 0), 0.062, gd, scale=(0.8, 1, 1), name=f"{n}_hb{i}")]
        parts += [W.rod((0, 0, 0), (0, 0.285 * math.cos(a), 0.285 * math.sin(a)), 0.016, gd, name=f"{n}_sp{i}") for a in (2 * math.pi * q / 8 for q in range(8))]
        bpy.context.view_layer.update()
        w = _merge(W, f"{n}_roll{i}", parts)
        w.location = (x, y, 0.320)
        o.append(w)
    o += [W.rod((-0.47, y, 0.32), (0.47, y, 0.32), 0.022, wd, name=n + "_axle") for y in (y0 + 0.30, y1 - 0.30)]
    return o


def p_arkrest(m, rng, W, kit, n):
    """The ark of the covenant set down on two low stone blocks; origin on the ground, its long side along Y."""
    o = p_covenant(m, rng, W, kit, n)
    for q in o:
        q.location.z -= 0.55
    return o + [kit.box(n + "_stand", (0, y, 0.09), (0.46, 0.14, 0.20), m["sandstone"], 0.02) for y in (-0.17, 0.17)]


def p_oxcart(m, rng, W, kit, n):
    """A new flat cart behind an ox at the origin (that faces -Y): its bed at z = 0.44 from y 0.95 to 2.0. Wheels turn with roll_wheels()."""
    wd = W.M("newwood", (0.72, 0.50, 0.28))
    o = [kit.box(n + "_plank", (-0.27 + 0.18 * i, 1.48, 0.42), (0.165, 1.10, 0.045), wd, 0.010) for i in range(4)] + [kit.box(n + "_beam", (0, y, 0.375), (0.74, 0.07, 0.05), wd, 0.010) for y in (1.05, 1.90)]
    o += [W.rod((x, 0.98, 0.40), (x, -0.20, 0.55), 0.024, wd, name=n + "_shaft") for x in (-0.30, 0.30)] + [W.rod((-0.36, -0.20, 0.56), (0.36, -0.20, 0.56), 0.028, wd, name=n + "_yoke"), W.rod((-0.44, 1.48, 0.33), (0.44, 1.48, 0.33), 0.022, wd, name=n + "_axle")]
    for i, x in enumerate((-0.44, 0.44)):
        parts = [_ring(W, f"{n}_rm{i}", (0, 0, 0), 0.295, 0.034, wd, rot=(0, math.pi / 2, 0), n=44, k=12), W.ball((0, 0, 0), 0.066, wd, scale=(0.8, 1, 1), name=f"{n}_hb{i}")]
        parts += [W.rod((0, 0, 0), (0, 0.29 * math.cos(a), 0.29 * math.sin(a)), 0.020, wd, name=f"{n}_sp{i}") for a in (2 * math.pi * q / 6 for q in range(6))]
        bpy.context.view_layer.update()
        w = _merge(W, f"{n}_roll{i}", parts)
        w.location = (x, 1.48, 0.330)
        o.append(w)
    return o


def p_palmcrowd(m, rng, W, kit, n, rows=((0.0, 5), (0.46, 6), (0.92, 7)), s=0.80, gap=0.54):
    """A happy crowd, every one of them with a palm branch. palmcrowd_pose() makes them hop and wave."""
    base = [_folk(m, W, f"{n}_base{i}", i) for i in range(6)]
    fr = p_palmfrond(m, rng, W, kit, n + "_fr")
    bpy.context.view_layer.update()
    fb, out = _merge(W, f"{n}_frb", fr), []
    for r, (y, k) in enumerate(rows):
        for i in range(k):
            x, ph = (i - (k - 1) / 2) * gap + rng.uniform(-0.04, 0.04), rng.random()
            o = _again(base[(i * 5 + r * 2) % 6], f"{n}_g{r}{i}")
            o.location, o.rotation_euler, o.scale = (x, y, 0), (0, 0, rng.uniform(-0.2, 0.2)), (s,) * 3
            f = _again(fb, f"{n}_f{r}{i}")
            f.location, f.scale = (x + 0.24 * s, y - 0.10, 0.80 * s), (s * 1.05,) * 3
            f["fz"] = 0.80 * s
            for q in (o, f):
                q["ph"] = ph
                out.append(q)
    return out


def palmcrowd_pose(root, t, cheer=1.0):
    for o in root.children:
        if "ph" in o:
            z = 0.09 * cheer * abs(math.sin(t * 7.0 + 6 * o["ph"]))
            if "fz" in o:
                o.location.z = o["fz"] + z
                o.rotation_euler = (0, 0.15 + 0.45 * cheer * math.sin(t * 5.0 + 6 * o["ph"]), 0)
            else:
                o.location.z = z


def p_coatroad(m, rng, W, kit, n, count=9, L=2.6):
    """Coats spread out on the road along X, flat, in many colours."""
    cols = ((0.66, 0.24, 0.20), (0.24, 0.42, 0.58), (0.84, 0.62, 0.26), (0.36, 0.50, 0.32), (0.56, 0.32, 0.50), (0.88, 0.80, 0.66))
    o = []
    for i in range(count):
        x, y, a = -L / 2 + L * (i + 0.5) / count, 0.16 * math.sin(2.7 * i), 0.5 * math.sin(1.9 * i)
        c, z = W.M(f"rcoat{i % 6}", cols[i % 6], rough=1.0), 0.012 + 0.006 * (i % 3)
        g = [kit.box(f"{n}_ct{i}", (0, 0, 0), (0.40, 0.52, 0.022), c, 0.010)] + [kit.box(f"{n}_cs{i}", (sx * 0.27, 0.14, 0), (0.24, 0.17, 0.022), c, 0.010) for sx in (-1, 1)]
        for q, dx in zip(g[1:], (-1, 1)):
            q.rotation_euler = (0, 0, -0.35 * dx)
        bpy.context.view_layer.update()
        e = _merge(W, f"{n}_coat{i}", g)
        e.location, e.rotation_euler = (x, y, z), (0, 0, a)
        o.append(e)
    return o


def p_hitchpost(m, rng, W, kit, n):
    """A post with a ring, and a short rope going from it to -X."""
    return [W.rod((0, 0, 0), (0, 0, 0.82), 0.045, m["wood"], name=n + "_post"), _ring(W, n + "_ring", (0, -0.05, 0.66), 0.045, 0.010, m["iron"], rot=(math.pi / 2, 0, 0)), _tubes(W, n + "_rope", [((-0.62 * i / 8, -0.05, 0.66 - 0.16 * math.sin(math.pi * i / 8)), (-0.62 * (i + 1) / 8, -0.05, 0.66 - 0.16 * math.sin(math.pi * (i + 1) / 8)), 0.011) for i in range(8)], m["straw"], 10)]


def p_plinth(m, rng, W, kit, n, w=0.86, d=0.66, h=0.22):
    """The low stone block a statue stands on."""
    return [kit.box(n + "_plinth", (0, 0, h / 2), (w, d, h), m["sandstone"], 0.02)]


# ---------------------------------------------------------------- EP101 to EP121
def p_figtree(m, rng, W, kit, n, count=13):
    """A small fig tree with a low round crown and big leaves; its figs hang below it. figtree_pose() grows them."""
    t, a, b = W.M("figtrunk", (0.50, 0.41, 0.33)), W.M("figleaf", (0.22, 0.42, 0.16)), W.M("figleaf2", (0.32, 0.52, 0.20))
    o = [W.rod((0, 0, -0.02), (0.05, 0, 0.62), 0.085, t, name=n + "_trunk"), W.ball((0.05, 0, 0.62), 0.088, t, name=n + "_fork"), W.ball((0, 0, 0.02), 1.0, t, scale=(0.15, 0.13, 0.07), name=n + "_foot")]
    tips = [(-0.44, 0.02, 1.10), (0.02, 0.14, 1.28), (0.50, 0.04, 1.12), (0.16, -0.12, 1.16)]
    o += [W.rod((0.05, 0, 0.60), q, 0.048, t, name=n + "_limb") for q in tips]
    crown = [(-0.52, 0.02, 1.24, .27), (-0.26, 0.10, 1.46, .29), (0.04, 0.08, 1.60, .30), (0.34, 0.08, 1.48, .30), (0.60, 0.02, 1.26, .27), (0.04, -0.06, 1.34, .30), (-0.24, -0.10, 1.22, .24), (0.32, -0.10, 1.24, .25)]
    o += [W.ball(q[:3], q[3], a if i % 2 else b, scale=(1, 0.86, 0.80), seg=32, name=n + "_crown") for i, q in enumerate(crown)]
    leaf = []
    for i in range(64):                                   # single leaves sticking out of the crown
        q = crown[i % len(crown)]
        u, v = rng.uniform(-2.7, -0.4), rng.uniform(-0.5, 1.2)
        d = Vector((math.cos(u) * math.cos(v), math.sin(u) * math.cos(v) * 0.86, math.sin(v) * 0.80))
        leaf.append((tuple(Vector(q[:3]) + d * q[3] * 1.0), (0.085, 0.014, 0.098), (rng.uniform(-0.5, 0.5), rng.uniform(-0.7, 0.7), u + math.pi / 2)))
    o += [_balls(W, n + "_lvA", leaf[::2], a, 12, 8), _balls(W, n + "_lvB", leaf[1::2], b, 12, 8)]
    f, g = W.M("figfruit", (0.36, 0.13, 0.30), rough=0.5), W.M("figstem", (0.46, 0.52, 0.26))
    one = _merge(W, n + "_figone", [W.ball((0, 0, -0.075), 0.047, f, scale=(1, 1, 0.98), seg=24, name="b"), W.ball((0, 0, -0.030), 0.026, f, scale=(1, 1, 1.5), seg=18, name="t"), W.rod((0, 0, -0.01), (0, 0, 0.03), 0.008, g, name="s")])
    spots = [(-0.60, -0.16, 1.06), (-0.42, -0.24, 1.10), (-0.22, -0.30, 1.05), (-0.04, -0.32, 1.12), (0.16, -0.33, 1.05), (0.34, -0.31, 1.08), (0.52, -0.22, 1.08), (0.70, -0.14, 1.12), (-0.32, -0.36, 1.32), (0.06, -0.36, 1.38), (0.42, -0.36, 1.36), (-0.62, -0.22, 1.30), (0.68, -0.24, 1.34)]
    for i in range(min(count, len(spots))):
        q = _again(one, f"{n}_fig{i}")
        q.location, q["fig"] = spots[i], (i * 5 % 13) / 13.0
        o.append(q)
    return o


def figtree_pose(root, u, t=0.0):
    """u 0: not one fig; 1: all of them ripe."""
    for o in root.children:
        if "fig" in o:
            k = min(1.0, max(0.0, (u - 0.6 * o["fig"]) / 0.4))
            k = k * k * (3 - 2 * k) * (1 + 0.18 * math.sin(math.pi * k))
            o.scale = (max(1e-4, k),) * 3
            o.rotation_euler = (0.06 * math.sin(t * 1.7 + 6 * o["fig"]), 0.08 * math.sin(t * 1.3 + 9 * o["fig"]), 0)


def _robe_patch(W, name, za, zb, a1, mat, off, h=0.85, nx=36, nz=6):
    """A patch lying on the front of a person's robe: from za(k) to zb(k), k = -1..1 across; a1 its half width in radians."""
    vs, fs = [], []
    for i in range(nx + 1):
        k = -1 + 2 * i / nx
        lo, hi = za(k), max(za(k) + 1e-4, zb(k))
        for j in range(nz + 1):
            z = lo + (hi - lo) * j / nz
            r = 0.30 - 0.13 * z / h + off
            vs.append((r * math.sin(a1 * k), -r * math.cos(a1 * k), z))
    fs = [(i * (nz + 1) + j, (i + 1) * (nz + 1) + j, (i + 1) * (nz + 1) + j + 1, i * (nz + 1) + j + 1) for i in range(nx) for j in range(nz)]
    return _mesh(W, name, vs, fs, mat)


def p_robenotch(m, rng, W, kit, n, col=(0.13, 0.06, 0.07)):
    """The place in the hem of a robe where a piece is missing. Worn on the robe (hold = "king.robe")."""
    zz = lambda k: 0.17 + 0.020 * math.sin(k * 14) + 0.012 * math.sin(k * 31)          # noqa: E731
    return [_robe_patch(W, n + "_gap", lambda k: 0.002, zz, 0.52, W.M(n + "_dark", col), 0.012)]


def p_robetear(m, rng, W, kit, n, col=(0.90, 0.85, 0.74), edge=(0.20, 0.10, 0.09)):
    """A robe torn open from the neck down, the shirt under it showing. Worn on the robe."""
    top = lambda k: 0.835                                                              # noqa: E731
    lo = lambda k: 0.40 + 0.40 * abs(k) ** 0.85 + 0.014 * math.sin(k * 23)             # noqa: E731
    lo2 = lambda k: 0.36 + 0.44 * abs(k) ** 0.85 + 0.018 * math.sin(k * 19 + 1)        # noqa: E731
    return [_robe_patch(W, n + "_rim", lo2, top, 0.60, W.M(n + "_edge", edge), 0.010), _robe_patch(W, n + "_shirt", lo, top, 0.50, W.M(n + "_in", col), 0.016)]


def p_robebit(m, rng, W, kit, n, col=(0.48, 0.18, 0.22), w=0.27, h=0.19):
    """A piece cut off a king's robe: a cloth with a gold hem and fringes, hanging from its top edge (the origin)."""
    c, N = W.M(n + "_cloth", col), 22
    def at(i, z):                                         # noqa: E306
        x = -w / 2 + w * i / N
        return x, 0.012 * math.sin(i * 0.9) * (0.4 - z / h), z
    vs, fs = [], []
    for sy in (-1, 1):
        for j in range(5):
            vs += [(p[0], p[1] + sy * 0.006, p[2]) for p in (at(i, (0.010 * math.sin(i * 1.9) + 0.008 * math.sin(i * 4.1) if j == 0 else 0) - h * j / 4) for i in range(N + 1))]
    q, r = N + 1, 5 * (N + 1)
    fs = [(j * q + i, (j + 1) * q + i, (j + 1) * q + i + 1, j * q + i + 1) for j in range(4) for i in range(N)]
    fs += [tuple(r + k for k in reversed(f)) for f in fs]
    b = [i for i in range(q)] + [j * q + N for j in range(1, 5)] + [4 * q + i for i in range(N - 1, -1, -1)] + [j * q for j in range(3, 0, -1)]
    fs += [(a, b2, r + b2, r + a) for a, b2 in zip(b, b[1:] + b[:1])]
    o = [_mesh(W, n + "_bit", vs, fs, c)]
    o.append(_tubes(W, n + "_hem", [((*at(i, -h + 0.028)[:2], -h + 0.028), (*at(i + 1, -h + 0.028)[:2], -h + 0.028), 0.014) for i in range(N)], m["gold"], 10))
    o.append(_tubes(W, n + "_fringe", [((*at(i, -h)[:2], -h + 0.004), (at(i, -h)[0] + 0.004 * math.sin(i * 2.2), at(i, -h)[1], -h - 0.042), 0.0046) for i in range(0, N + 1)], m["gold"], 8))
    return o


POTSHAPES = dict(
    lump=[(0.150, 0), (0.176, 0.040), (0.170, 0.090), (0.140, 0.135), (0.095, 0.160), (0.060, 0.166), (0.045, 0.164), (0.030, 0.160), (0.016, 0.158), (0.0005, 0.157)],
    bowl=[(0.130, 0), (0.160, 0.040), (0.168, 0.100), (0.164, 0.160), (0.156, 0.205), (0.146, 0.215), (0.134, 0.205), (0.130, 0.150), (0.110, 0.075), (0.0005, 0.045)],
    tall=[(0.105, 0), (0.150, 0.085), (0.165, 0.190), (0.138, 0.310), (0.092, 0.395), (0.106, 0.455), (0.092, 0.455), (0.078, 0.390), (0.120, 0.270), (0.0005, 0.050)],
    flop=[(0.165, 0), (0.205, 0.050), (0.215, 0.105), (0.200, 0.150), (0.165, 0.178), (0.150, 0.195), (0.130, 0.186), (0.116, 0.155), (0.100, 0.110), (0.0005, 0.080)],
    vase=[(0.100, 0), (0.168, 0.075), (0.212, 0.190), (0.180, 0.315), (0.098, 0.395), (0.140, 0.470), (0.127, 0.472), (0.085, 0.390), (0.155, 0.280), (0.0005, 0.045)])
POTR, POTS_N = 41, 56


def _potprof(q):
    """The ten points of a pot, rounded off."""
    p = [Vector((*a, 0)) for a in q]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for k in range(POTR):
        s = k / (POTR - 1) * (len(q) - 1)
        i = min(int(s), len(q) - 2)
        f = s - i
        a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
        v = 0.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        out.append((max(0.0004, v.x), max(0.0, v.y)))
    return out


def p_potwheel(m, rng, W, kit, n, clay=(0.68, 0.36, 0.22)):
    """A potter's wheel: a flywheel for the feet, a head at z = 0.52 and a piece of clay on it. potwheel_pose() turns and shapes it."""
    w, s, c = m["plank"], W.M("wheelstone", (0.70, 0.64, 0.55)), W.M("potclay", clay, rough=0.55)
    o = [W.rod((0, 0, 0.02), (0, 0, 0.50), 0.045, w, name=n + "_axle")]
    o += [W.rod((sx * 0.52, 0.34, 0), (sx * 0.52, 0.34, 0.60), 0.040, w, name=n + "_leg") for sx in (-1, 1)] + [W.rod((-0.56, 0.34, 0.40), (0.56, 0.34, 0.40), 0.035, w, name=n + "_bar"), W.rod((0, 0.34, 0.40), (0, 0.02, 0.40), 0.034, w, name=n + "_bar")]
    fly = W.cone((0, 0, 0.09), 0.42, 0.42, 0.09, s, name=n + "_fly", bevel=0.02)
    head = W.cone((0, 0, 0.495), 0.300, 0.300, 0.05, s, name=n + "_head", bevel=0.012)
    marks = [W.ball((0.24 * math.cos(a), 0.24 * math.sin(a), 0.520), 1.0, m["tabline"], scale=(0.040, 0.014, 0.004), rot=(0, 0, a), seg=14, name=n + "_mark") for a in (0.0, 2.1, 4.2)]
    marks += [W.ball((0.34 * math.cos(a), 0.34 * math.sin(a), 0.135), 1.0, m["tabline"], scale=(0.060, 0.022, 0.005), rot=(0, 0, a), seg=14, name=n + "_mark") for a in (0.5, 2.6, 4.7)]
    e = _pivot(n + "_spin", (0, 0, 0), [fly, head] + marks)
    e["spin"] = 1
    k = _mesh(W, n + "_clay", [(0, 0, 0)] * (POTR * POTS_N), [(j * POTS_N + i, j * POTS_N + (i + 1) % POTS_N, (j + 1) * POTS_N + (i + 1) % POTS_N, (j + 1) * POTS_N + i) for j in range(POTR - 1) for i in range(POTS_N)], c)
    k["clay"], k.location = 1, (0, 0, 0.521)
    potclay_pose(k, 0.0)
    return o + [e, k]


def potclay_pose(k, u, ang=0.0, path=("lump", "bowl", "tall", "flop", "lump", "bowl", "vase"), wob=0.0):
    """u walks along the shapes in `path`: 0 the first one, 1 the second one ..."""
    i = min(int(max(0.0, u)), len(path) - 2)
    f = min(1.0, max(0.0, u - i))
    f = f * f * (3 - 2 * f)
    a, b = _potprof(POTSHAPES[path[i]]), _potprof(POTSHAPES[path[i + 1]])
    bad = (1 - f) * (path[i] == "flop") + f * (path[i + 1] == "flop")
    co = []
    for j, ((r0, z0), (r1, z1)) in enumerate(zip(a, b)):
        r, z = r0 + (r1 - r0) * f, z0 + (z1 - z0) * f
        ridge = 0.0022 * math.sin(z * 190) * (j < POTR * 0.55) * (1 - bad)          # the marks of the fingers
        for s in range(POTS_N):
            q = 2 * math.pi * s / POTS_N
            g = (r + ridge) * (1 + bad * (0.16 * math.sin(2 * q + 0.6) + 0.10 * math.sin(3 * q + 5 * z)))
            x, y = g * math.cos(q) + bad * 0.36 * z + wob * z * 0.20, g * math.sin(q)
            ca, sa = math.cos(ang), math.sin(ang)
            co += [x * ca - y * sa, x * sa + y * ca, max(0.0, z - bad * 0.045 * (1 + math.cos(q - 0.4)) * (z > 0.05))]
    k.data.vertices.foreach_set("co", co)
    k.data.update()


def potwheel_pose(root, u, ang, path=("lump", "bowl", "tall", "flop", "lump", "bowl", "vase"), wob=0.0):
    for o in root.children:
        if "spin" in o:
            o.rotation_euler.z = ang
        if "clay" in o:
            potclay_pose(o, u, ang, path, wob)


def p_potshelf(m, rng, W, kit, n, w=1.9):
    """Two boards on the wall with finished pots."""
    o, cols = [], ((0.74, 0.42, 0.26), (0.80, 0.56, 0.38), (0.60, 0.30, 0.20), (0.86, 0.68, 0.48))
    for r, z in enumerate((1.04, 1.52)):
        o.append(kit.box(n + "_board", (0, 0, z), (w, 0.26, 0.045), m["plank"], 0.012))
        for i in range(5):
            if r == 0 and i == 2:                                 # nothing right behind the potter's head (it would look like his hat)
                continue
            sh = ("round", "tall", "crock", "bowl", "round")[(i + 2 * r) % 5]
            q, k = POTS[sh]
            e = 0.20 if sh == "bowl" else 0.27
            g = _lathe(W, f"{n}_p{r}{i}", [(a * e, b * e) for a, b in q], W.M(f"shelfclay{(i + r) % 4}", cols[(i + r) % 4]), 36)
            g.location = (-w / 2 + 0.20 + (w - 0.40) * i / 4, 0, z + 0.022)
            o.append(g)
    return o


def p_oldshoes(m, rng, W, kit, n):
    """A pair of worn-out shoes with patches and a hole, toes to -Y."""
    a, d, p1, p2, st = W.M("oldleather", (0.44, 0.29, 0.18), rough=0.95), W.M("oldinside", (0.16, 0.09, 0.06)), W.M("patchA", (0.62, 0.24, 0.18)), W.M("patchB", (0.34, 0.44, 0.50)), m["swaddle"]
    o = []
    for i, sx in enumerate((-1, 1)):
        x, rz = sx * 0.115, sx * 0.14
        sole = [W.cone((0, y, 0.013), r0, r0, 0.026, m["pitch"], name="sole", bevel=0.008) for y, r0 in ((-0.085, 0.084), (0.095, 0.070))] + [kit.box("sole", (0, 0.005, 0.013), (0.140, 0.180, 0.026), m["pitch"], 0.006)]
        g = sole + [W.ball((0, -0.080, 0.036), 1.0, a, scale=(0.078, 0.090, 0.052), seg=36, name="toe"), W.ball((0, 0.010, 0.050), 1.0, a, scale=(0.066, 0.100, 0.062), seg=36, name="mid"), W.cone((0, 0.090, 0.085), 0.066, 0.058, 0.130, a, name="heel", bevel=0.012),
                    W.ball((0, 0.090, 0.148), 1.0, d, scale=(0.046, 0.046, 0.010), seg=28, name="in"), W.ball((0.010 * sx, -0.158, 0.046), 1.0, d, scale=(0.040, 0.022, 0.026), seg=20, name="hole")]
        g += [W.ball((0.010 * sx + k * 0.021, -0.176, 0.042), 0.0135, m["babyskin"], seg=16, name="toes") for k in (-1, 0, 1)]
        rg = _ring(W, "collar", (0, 0.090, 0.150), 0.056, 0.012, m["swaddle"] if i else W.M("patchC", (0.50, 0.42, 0.24)))
        g += [rg, _tubes(W, "lace", [((-0.046, y, 0.092 + 0.010 * k), (0.046, y + 0.022, 0.092 + 0.010 * k), 0.006) for k, y in enumerate((-0.040, -0.010, 0.020))], m["straw"], 8)]
        for c, at, rot in ((p1 if i else p2, (sx * 0.062, 0.075, 0.080), (0.0, sx * 1.52, 0.0)), (p2 if i else p1, (-0.022 * sx, -0.098, 0.084), (0.30, -sx * 0.30, 0.4))):
            q = kit.box("pt", at, (0.062, 0.058, 0.012), c, 0.005)
            q.rotation_euler = rot
            g.append(q)
            R = Euler(rot).to_matrix()
            g.append(_tubes(W, "stitch", [(tuple(Vector(at) + R @ Vector((u * 0.026, v * 0.024, 0.006))), tuple(Vector(at) + R @ Vector((u * 0.040, v * 0.037, 0.004))), 0.0030) for u in (-1, 0, 1) for v in (-1, 0, 1) if u or v], st, 6))
        bpy.context.view_layer.update()
        e = _merge(W, f"{n}_shoe{i}", g)
        e.location, e.rotation_euler = (x, 0.02 * i, 0), (0, 0, rz)
        o.append(e)
    return o


def p_moldbread(m, rng, W, kit, n, r=0.15):
    """A dry loaf with cracks and soft green patches of mould."""
    b, k, g1, g2 = W.M("drybread", (0.62, 0.45, 0.28), rough=1.0), W.M("breadcrack", (0.26, 0.16, 0.09)), W.M("mould1", (0.42, 0.62, 0.46), rough=1.0), W.M("mould2", (0.78, 0.86, 0.76), rough=1.0)
    o = [W.ball((0, 0, r * 0.50), 1.0, b, scale=(r, r * 0.92, r * 0.54), seg=48, name=n + "_loaf")]
    def on(a, q, d=1.0):                                  # noqa: E306
        return (r * d * math.cos(a) * math.sin(q), r * 0.92 * d * math.sin(a) * math.sin(q), r * 0.50 + r * 0.54 * d * math.cos(q))
    o.append(_tubes(W, n + "_crack", [(on(a, q), on(a + 0.13 * s, q + 0.17), 0.0055) for a0, s0 in ((-1.1, 1), (-2.2, -1), (0.4, 1)) for i, (a, q, s) in enumerate((a0 + 0.11 * (j % 2), 0.12 + 0.17 * j, s0 if j % 2 else -s0) for j in range(5))], k, 8))
    fur = []
    for a, q, c in ((-1.62, 0.92, 9), (-0.75, 0.62, 8), (-2.55, 0.80, 8), (-1.35, 0.25, 7), (-0.55, 1.20, 7), (-2.05, 1.30, 7)):
        for i in range(c):
            u, v = rng.gauss(0, 0.10), rng.gauss(0, 0.11)
            fur.append((on(a + u, q + v, 1.0), (0.021 * r / 0.15, 0.021 * r / 0.15, 0.015 * r / 0.15), None))
    return o + [_balls(W, n + "_fur", fur[::3] + fur[1::3], g1, 12, 8), _balls(W, n + "_fur2", fur[2::3], g2, 12, 8)]


def p_patchsack(m, rng, W, kit, n):
    """An old sack with patches."""
    o = p_sack(m, rng, W, kit, n)
    for c, a, z in ((W.M("patchA", (0.62, 0.24, 0.18)), -1.35, 0.17), (W.M("patchB", (0.34, 0.44, 0.50)), -2.10, 0.10), (W.M("patchC", (0.50, 0.42, 0.24)), -0.75, 0.09)):
        r = 0.168
        q = kit.box(n + "_patch", (r * math.cos(a), r * math.sin(a), z), (0.012, 0.082, 0.078), c, 0.005)
        q.rotation_euler = (0.2 * math.sin(9 * a), 0, a)
        o.append(q)
        o.append(_tubes(W, n + "_stitch", [((r + 0.007) * math.cos(a) * 1.0 + 0, 0, 0) and (((r + 0.008) * math.cos(a + s * 0.23), (r + 0.008) * math.sin(a + s * 0.23), z + k * 0.028), ((r + 0.004) * math.cos(a + s * 0.31), (r + 0.004) * math.sin(a + s * 0.31), z + k * 0.028), 0.0028) for s in (-1, 1) for k in (-1, 0, 1)], m["swaddle"], 6))
    return o


FIRSTSTARS = ((-0.62, 2.10), (0.06, 2.52), (0.66, 2.06), (-0.30, 3.00), (0.52, 3.12))


def p_bigstars(m, rng, W, kit, n, count=90, x=1.7, z0=1.75, z1=4.6):
    """Stars that come on one after another: five big ones first, then more than anybody can count."""
    s = m["starm"]
    one = _merge(W, n + "_starone", [_balls(W, "b", [((0, 0, 0), (0.030, 0.012, 0.030), None)], s), _balls(W, "r", [((0, 0, 0), (0.090, 0.006, 0.0085), None), ((0, 0, 0), (0.0085, 0.006, 0.090), None), ((0, 0, 0), (0.042, 0.005, 0.0065), (0, 0.785, 0)), ((0, 0, 0), (0.0065, 0.005, 0.042), (0, 0.785, 0))], s)])
    o, spots = [], list(FIRSTSTARS)
    while len(spots) < count:
        p = (rng.uniform(-x, x), z0 + (z1 - z0) * rng.random())
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.13 ** 2 for q in spots):
            spots.append(p)
    for i, (a, b) in enumerate(spots):
        q = _again(one, f"{n}_st{i}")
        q.location = (a, 0.02 * (i % 3), b)
        q["i"], q["k"] = i, 1.35 if i < 5 else rng.uniform(0.35, 0.85)
        o.append(q)
    return o


def bigstars_pose(root, k, t=0.0, dim=0.0):
    """k stars are on (5.0: the five big ones); each pops when it comes on. dim: how much of the others already shows."""
    for o in root.children:
        if "i" in o:
            f = min(1.0, max(0.0, (k - o["i"]) * (1.0 if o["i"] < 5 else 0.35)))
            pop = f * (1 + 0.9 * math.sin(math.pi * f))
            v = max(pop, 0.45 * dim if o["i"] >= 5 else 0.0) * o["k"] * (1 + 0.10 * math.sin(t * 2.4 + 2.1 * o["i"]))
            o.scale = (max(1e-4, v),) * 3


def p_rooster(m, rng, W, kit, n):
    """A proud clay rooster, about 0.55 tall, looking to -Y. rooster_pose() lets him crow."""
    A, B, C, R, Y = W.M("roo1", (0.78, 0.42, 0.16)), W.M("roo2", (0.10, 0.24, 0.22)), W.M("roo3", (0.92, 0.68, 0.28)), W.M("roored", (0.80, 0.10, 0.08)), W.M("rooyel", (0.94, 0.66, 0.18))
    o = [W.ball((0, 0.03, 0.235), 0.125, A, scale=(0.90, 1.30, 0.98), rot=(-0.25, 0, 0), name=n + "_body"), W.ball((0, -0.085, 0.225), 0.092, W.M("roo4", (0.24, 0.13, 0.10)), scale=(0.94, 0.90, 1.05), name=n + "_breast")]
    for i, (a, L) in enumerate(((0.25, 0.27), (0.60, 0.33), (0.95, 0.35), (1.30, 0.32), (1.62, 0.27))):      # the tail: five curved feathers, fanned
        for sx in (-1, 1):
            p0, d = Vector((sx * 0.020, 0.150, 0.285)), Vector((sx * 0.10 * (1 + 0.4 * i), math.cos(a) * 0.9 + 0.1, math.sin(a)))
            pts = [p0 + d * L * f + Vector((0, 0.08 * f * f, -0.17 * f * f * f)) for f in (k / 14 for k in range(15))]
            o.append(_balls(W, n + "_tail", [(tuple(v), (0.030 * math.sin(math.pi * (0.16 + 0.80 * k / 14)),) * 3, None) for k, v in enumerate(pts)], B if (i + (sx > 0)) % 2 else W.M("roo5", (0.16, 0.36, 0.30)), 10))
    for sx in (-1, 1):
        o += [W.rod((sx * 0.050, 0.02, 0.15), (sx * 0.052, 0.0, 0.015), 0.013, Y, name=n + "_leg"), _tubes(W, n + "_toes", [((sx * 0.052, 0.0, 0.014), (sx * 0.052 + dx, -0.062 if dx or 1 else 0, 0.010), 0.010) for dx in (-0.032, 0.0, 0.032)] + [((sx * 0.052, 0.0, 0.014), (sx * 0.052, 0.045, 0.010), 0.009)], Y, 8)]
        w = _pivot(f"{n}_wing{'LR'[sx > 0]}", (sx * 0.098, -0.02, 0.290), [W.ball((sx * 0.112, 0.055, 0.235), 1.0, W.M("roo6", (0.60, 0.28, 0.12)), scale=(0.030, 0.115, 0.078), rot=(-0.35, 0, sx * 0.08), seg=30, name=n + "_wing"), W.ball((sx * 0.120, 0.105, 0.205), 1.0, B, scale=(0.022, 0.082, 0.045), rot=(-0.40, 0, sx * 0.08), seg=26, name=n + "_wing2")])
        w["wing"] = sx
        o.append(w)
    hd = [W.rod((0, -0.095, 0.275), (0, -0.140, 0.400), 0.062, C, name=n + "_neck"), W.ball((0, -0.100, 0.290), 0.078, C, scale=(1.0, 0.9, 1.0), name=n + "_ruff"), W.ball((0, -0.150, 0.430), 0.066, C, name=n + "_head"),
          _balls(W, n + "_comb", [((0, -0.205 + 0.034 * i, 0.498 + (0.014, 0.024, 0.020, 0.004)[i]), (0.013, 0.021, 0.034), (0.25 - 0.18 * i, 0, 0)) for i in range(4)], R, 14, 10)]
    for sx in (-1, 1):
        hd += [W.ball((sx * 0.054, -0.180, 0.444), 0.0125, m["pupil"], seg=16, name=n + "_eye"), W.ball((sx * 0.057, -0.190, 0.449), 0.0036, m["spark"], seg=8, name=n + "_spk"), W.ball((sx * 0.018, -0.200, 0.368), 1.0, R, scale=(0.014, 0.014, 0.034), seg=16, name=n + "_wattle")]
    up = W.cone((0, 0, 0), 0.026, 0.003, 0.068, Y, name=n + "_beakup", bevel=0.002)
    up.location, up.rotation_euler = (0, -0.240, 0.432), (math.pi / 2, 0, 0)
    lo = W.cone((0, 0, 0), 0.020, 0.003, 0.052, Y, name=n + "_beaklo", bevel=0.002)
    jaw = _pivot(n + "_jaw", (0, -0.200, 0.418), [lo], base=(0, -0.080, 0.270))
    lo.location, lo.rotation_euler = (0, -0.028, 0.0), (math.pi / 2, 0, 0)
    jaw["jaw"] = 1
    e = _pivot(n + "_neckp", (0, -0.080, 0.270), hd + [up] + [jaw])
    e["neck"] = 1
    return o + [e]


def rooster_pose(root, u, t=0.0):
    """u 1: neck up, beak open, wings beating; 0: standing there and looking about."""
    for o in root.children:
        if "neck" in o:
            o.rotation_euler = (-0.50 * u + 0.05 * math.sin(t * 2.2) * (1 - u), 0, 0.45 * (1 - u) * (1 if math.sin(t * 1.7) > 0 else -1) * min(1.0, abs(math.sin(t * 1.7)) * 6))
            o.scale = (1, 1, 1 + 0.22 * u)
            for q in o.children:
                if "jaw" in q:
                    q.rotation_euler.x = 0.75 * u * (0.75 + 0.25 * math.sin(t * 26))
        if "wing" in o:
            o.rotation_euler.y = -o["wing"] * u * (0.55 + 0.45 * math.sin(t * 24))


def p_treefolk(m, rng, W, kit, n, count=3, gap=0.72):
    """Trees that walk like people: a trunk with two legs, two branches for arms, and a round green top."""
    o = []
    bk = (W.M("tfbark", (0.46, 0.31, 0.20)), W.M("tfbark2", (0.54, 0.38, 0.25)))
    gr = (W.M("tfgreen", (0.34, 0.54, 0.24)), W.M("tfgreen2", (0.46, 0.62, 0.28)), W.M("tfgreen3", (0.26, 0.46, 0.28)))
    for i in range(count):
        b, g, g2 = bk[i % 2], gr[i % 3], gr[(i + 1) % 3]
        body = [W.rod((0, 0, 0.16), (0.0, 0, 0.78), 0.105, b, name="tr"), W.ball((0, 0, 0.16), 0.105, b, name="hip")]
        body += [W.rod((sx * 0.07, 0, 0.60), (sx * 0.34, -0.03, 0.78 + 0.05 * i % 0.1), 0.034, b, name="br") for sx in (-1, 1)] + [W.ball((sx * 0.37, -0.03, 0.82), 0.095, g2, seg=22, name="tuft") for sx in (-1, 1)]
        body += [W.ball((x, y, z), r, c, seg=30, name="top") for x, y, z, r, c in ((0, 0, 1.05, 0.28, g), (-0.20, -0.02, 0.96, 0.20, g2), (0.21, 0.0, 0.97, 0.20, g), (0.02, -0.06, 1.24, 0.20, g2))]
        bpy.context.view_layer.update()
        q = _merge(W, f"{n}_tf{i}", body)
        legs = []
        for sx in (-1, 1):
            L = _merge(W, f"{n}_leg{i}{sx}", [W.rod((0, 0, 0), (0, 0, -0.16), 0.045, b, name="lg"), W.ball((0, -0.025, -0.160), 1.0, b, scale=(0.052, 0.085, 0.036), seg=20, name="ft")])
            L.location, L["leg"] = (sx * 0.058, 0, 0.185), sx
            legs.append(L)
        e = _grp(f"{n}_walker{i}", [q] + legs)
        e["i"], e["x0"] = i, (i - (count - 1) / 2) * gap
        o.append(e)
    return o


def treefolk_pose(root, t, dx=0.0, walk=1.0, face=0.0):
    """They stroll by; dx: how far they have come (along x)."""
    for e in root.children:
        if "x0" in e:
            p = t * 7.0 + 1.9 * e["i"]
            e.location = (e["x0"] + dx, 0.24 * (e["i"] % 2), 0.035 * abs(math.sin(p)) * walk)
            e.rotation_euler = (0, 0.07 * math.sin(p) * walk, face)
            for q in e.children:
                if "leg" in q:
                    q.rotation_euler.x = 0.65 * math.sin(p) * q["leg"] * walk


def p_talentbag(m, rng, W, kit, n):
    """A heavy bag of money with a gold coin on its front, tied at the top, standing."""
    c, t = W.M("talentsack", (0.50, 0.32, 0.18), rough=0.9), W.M("talenttie", (0.86, 0.64, 0.26))
    prof = [(0.085, 0.0), (0.135, 0.015), (0.160, 0.075), (0.150, 0.145), (0.105, 0.205), (0.044, 0.235), (0.040, 0.250), (0.074, 0.290), (0.064, 0.294), (0.0, 0.262)]
    o = [_lathe(W, n + "_bag", prof, c, 40), W.cone((0, 0, 0.242), 0.050, 0.050, 0.024, t, name=n + "_tie", bevel=0.008)]
    k = W.cone((0, -0.158, 0.105), 0.062, 0.062, 0.014, m["gold"], name=n + "_coin", bevel=0.004)
    k.rotation_euler = (math.pi / 2 + 0.05, 0, 0)
    return o + [k, _ring(W, n + "_rim", (0, -0.166, 0.105), 0.050, 0.0045, m["copper"], rot=(math.pi / 2 + 0.05, 0, 0))]


def p_grainplant(m, rng, W, kit, n, weed=False, ripe=0.0, h=0.62):
    """One stalk of wheat, or of the weed that looks just like it (thin ears, small and far apart)."""
    mix = lambda a, b: tuple(x + (y - x) * ripe for x, y in zip(a, b))                  # noqa: E731
    st, ear = W.M(f"gps{int(ripe * 9)}{int(weed)}", mix((0.40, 0.60, 0.24), (0.80, 0.62, 0.30)) if not weed else mix((0.38, 0.59, 0.25), (0.52, 0.50, 0.28))), W.M(f"gpe{int(ripe * 9)}{int(weed)}", mix((0.56, 0.68, 0.30), (0.93, 0.68, 0.26)) if not weed else mix((0.50, 0.64, 0.30), (0.34, 0.30, 0.24)))
    p = [Vector((0.030 * math.sin(1.7 * f) * f, 0, h * 0.74 * f)) for f in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    o = [_tubes(W, n + "_stem", [(a, b, 0.0095) for a, b in zip(p, p[1:])], st, 12)]
    for f, sx in ((0.18, -1), (0.40, 1), (0.60, -1)):                                  # long leaves that bend over
        a, L = p[0].lerp(p[-1], f), 0.24
        pts = [a + Vector((sx * L * g, -0.02 * g, L * (0.85 * g - 0.95 * g * g))) for g in (0, 0.25, 0.5, 0.75, 1.0)]
        o.append(_tubes(W, n + "_leaf", [(u, v, (0.013, 0.014, 0.011, 0.006)[j]) for j, (u, v) in enumerate(zip(pts, pts[1:]))], st, 10))
    top, N = p[-1], (11 if not weed else 8)
    grains = []
    for i in range(N):
        sx = -1 if i % 2 else 1
        z = i * (0.0215 if not weed else 0.032)
        grains.append((tuple(top + Vector((sx * (0.022 if not weed else 0.016), -0.004, z))), ((0.019, 0.017, 0.030) if not weed else (0.0095, 0.010, 0.026)), (0, sx * (0.42 if not weed else 0.55), 0)))
    grains.append((tuple(top + Vector((0, 0, N * (0.0215 if not weed else 0.032)))), ((0.015, 0.015, 0.030) if not weed else (0.008, 0.008, 0.024)), None))
    o.append(_balls(W, n + "_ear", grains, ear, 14, 10))
    o.append(_tubes(W, n + "_axis", [(top, top + Vector((0, 0, N * (0.0215 if not weed else 0.032))), 0.007)], st, 8))
    if not weed:
        o.append(_tubes(W, n + "_awn", [(tuple(top + Vector(((-1 if i % 2 else 1) * 0.032, -0.004, 0.0215 * i + 0.02))), tuple(top + Vector(((-1 if i % 2 else 1) * 0.062, -0.006, 0.0215 * i + 0.115))), 0.0022) for i in range(N)], ear, 6))
    return o


def p_mixfield(m, rng, W, kit, n, rows=6, cols=11, w=2.5, d=1.7, ripe=0.0, weeds=0.34, s=0.95):
    """A field with wheat and weeds, all mixed up. mixfield_pose() makes it grow."""
    a = [_merge(W, f"{n}_w{k}", p_grainplant(m, rng, W, kit, f"{n}_a{k}", weed=k > 0, ripe=ripe)) for k in (0, 1)]
    o, i = [W.ball((0, 0, 0.0), 1.0, m["soil2"], scale=(w * 0.60, d * 0.66, 0.045), seg=48, name=n + "_bed")], 0
    for r in range(rows):
        for c in range(cols):
            k = 1 if (i * 0.61803 + 0.21) % 1.0 < weeds else 0
            q = _again(a[k], f"{n}_g{i}")
            q.location = (-w / 2 + w * (c + 0.5 * (r % 2)) / (cols - 0.5) + rng.uniform(-0.04, 0.04), -d / 2 + d * r / max(1, rows - 1) + rng.uniform(-0.04, 0.04), 0.025)
            q.rotation_euler.z, q["ph"], q["wd"], q["ks"] = rng.uniform(-0.6, 0.6) + math.pi * (i % 2), rng.random(), k, s * rng.uniform(0.88, 1.12)
            o.append(q)
            i += 1
    return o


def mixfield_pose(root, u, t=0.0, weeds=1.0):
    """u: how far everything has come up (1: full height); weeds: the same for the weeds only."""
    for o in root.children:
        if "wd" in o:
            v = u * (weeds if o["wd"] else 1.0)
            f = min(1.0, max(0.0, v * 1.4 - 0.4 * o["ph"]))
            o.scale = (max(1e-4, o["ks"] * min(1.0, 2.2 * f)), max(1e-4, o["ks"] * min(1.0, 2.2 * f)), max(1e-4, o["ks"] * f))
            o.rotation_euler.y = 0.05 * math.sin(t * 1.8 + 6 * o["ph"])


def p_dustbook(m, rng, W, kit, n):
    """An old closed scroll on two rods, lying along X, under a thick layer of dust (dustbook_pose blows it off)."""
    c, d = W.M("oldpaper", (0.90, 0.80, 0.58)), W.M("bookdust", (0.62, 0.59, 0.56), rough=1.0)
    o = [W.rod((-0.24, sy * 0.062, 0.070), (0.24, sy * 0.062, 0.070), 0.066, c, name=n + "_roll") for sy in (-1, 1)] + [W.rod((-0.33, sy * 0.062, 0.070), (0.33, sy * 0.062, 0.070), 0.020, m["chestwood"], name=n + "_rod") for sy in (-1, 1)]
    o += [W.ball((sx * 0.345, sy * 0.062, 0.070), 0.034, m["gold"], seg=24, name=n + "_knob") for sx in (-1, 1) for sy in (-1, 1)] + [W.rod((x, -0.131, 0.070), (x, 0.131, 0.070), 0.0, m["red"], name=n + "_x") for x in ()]
    o.append(_ring(W, n + "_tie", (0, 0, 0.070), 0.104, 0.011, m["red"], rot=(0, math.pi / 2, 0)))
    o[-1].scale = (0.76, 1.36, 1.0)
    q = _balls(W, n + "_dustlay", [((-0.22 + 0.44 * rng.random(), rng.uniform(-0.085, 0.085), 0.129 + 0.004 * rng.random()), (rng.uniform(0.030, 0.075), rng.uniform(0.024, 0.045), 0.010), None) for _ in range(60)], d, 16, 9)
    q["dust"] = 1
    return o + [q]


def dustbook_pose(root, dust=1.0):
    for o in root.children:
        if "dust" in o:
            o.scale = (1, 1, max(1e-4, dust))
            o.location.z = -0.13 * (1 - max(1e-4, dust)) + 0.13 * (1 - max(1e-4, dust)) * 0.92
            o.hide_render = dust < 0.02


def p_alabaster(m, rng, W, kit, n, col=None):
    """A small white stone jar of perfume with a gold band and a stopper. Origin under it."""
    a = W.M("alabaster", (0.95, 0.90, 0.84), rough=0.32, clay=0.15) if col is None else W.M(n + "_alab", col, rough=0.32, clay=0.15)
    prof = [(0.036, 0.0), (0.062, 0.012), (0.078, 0.055), (0.066, 0.110), (0.030, 0.145), (0.026, 0.170), (0.040, 0.186), (0.034, 0.190), (0.0, 0.180)]
    return [_lathe(W, n + "_jar", prof, a, 40), W.cone((0, 0, 0.158), 0.034, 0.034, 0.014, m["gold"], name=n + "_band", bevel=0.004), W.ball((0, 0, 0.200), 0.024, m["gold"], seg=24, name=n + "_stop")]


def _sheetz(x, y, w, d, sag):
    """How high the great sheet hangs at (x, y): low in the middle, up at its four corners."""
    a, b = abs(2 * x / w), abs(2 * y / d)
    return sag * (0.10 * (a ** 2 + b ** 2) + 0.90 * (a * b) ** 2.2)


def p_bigsheet(m, rng, W, kit, n, w=2.6, d=1.5, sag=0.95, rope=3.4):
    """A great linen sheet let down by its four corners; its middle is the origin, animals can stand on it near z = 0.03."""
    c, N = W.M("greatsheet", (0.95, 0.93, 0.88), rough=1.0), 44
    vs, fs = [], []
    for side in (0, 1):
        for j in range(N + 1):
            for i in range(N + 1):
                x, y = -w / 2 + w * i / N, -d / 2 + d * j / N
                pull = 1 - 0.14 * (abs(2 * x / w) * abs(2 * y / d)) ** 2
                fold = 0.012 * math.sin(13 * x) * abs(2 * y / d) ** 3 + 0.010 * math.sin(15 * y) * abs(2 * x / w) ** 3
                vs.append((x * pull, y * pull, _sheetz(x, y, w, d, sag) + fold - 0.022 * side))
    q = N + 1
    for j in range(N):
        for i in range(N):
            a = j * q + i
            fs.append((a, a + 1, a + q + 1, a + q))
            k = a + q * q
            fs.append((k, k + q, k + q + 1, k + 1))
    ed = [i for i in range(N)] + [j * q + N for j in range(N)] + [N * q + i for i in range(N, 0, -1)] + [j * q for j in range(N, 0, -1)]
    fs += [(a, a + q * q, b + q * q, b) for a, b in zip(ed, ed[1:] + ed[:1])]
    o = [_mesh(W, n + "_linen", vs, fs, c)]
    z = _sheetz(w / 2, d / 2, w, d, sag)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * w / 2 * 0.86, sy * d / 2 * 0.86
            o += [W.ball((x, y, z + 0.01), 0.070, c, scale=(1, 1, 1.25), seg=24, name=n + "_knot"), W.rod((x, y, z), (x * 0.90, y * 0.90, z + rope), 0.016, m["straw"], name=n + "_cord")]
    return o


def p_bier(m, rng, W, kit, n, L=1.50, w=0.52):
    """A stretcher along X: two long poles and a woven bed between them. The origin is under its middle, at the height of the poles."""
    o = [W.rod((-L / 2 - 0.34, sy * w / 2, 0), (L / 2 + 0.34, sy * w / 2, 0), 0.030, m["wood"], name=n + "_pole") for sy in (-1, 1)]
    o.append(kit.box(n + "_bed", (0, 0, -0.005), (L, w, 0.045), W.M("bierweave", (0.80, 0.66, 0.44)), 0.014))
    return o + [kit.box(n + "_slat", (x, 0, 0.0), (0.045, w + 0.03, 0.060), m["wood"], 0.010) for x in (-L / 2, -L / 6, L / 6, L / 2)]


def p_ironhost(m, rng, W, kit, n, rows=((0.0, 4), (0.72, 5), (1.44, 5), (2.16, 6), (2.90, 7)), s=0.42, gap=0.66):
    """Row upon row of iron chariots with horses and drivers. ironhost_pose() lets them roll, or throws them into a muddle."""
    base = [_team(m, rng, W, kit, f"{n}_ib{i}", False, i, ("bay", "bay", "bay")[i], W.M("psk0", (0.60, 0.40, 0.26))) for i in (0, 1)]
    o = []
    for r, (y, k) in enumerate(rows):
        for i in range(k):
            q = _again(base[(i + r) % 2], f"{n}_ih{r}{i}")
            q["x0"], q["y0"], q["ph"], q["i"] = (i - (k - 1) / 2) * gap, y, rng.random(), i + 7 * r
            q.location, q.scale = (q["x0"], y, 0), (s, s, s)
            o.append(q)
    return o


def ironhost_pose(root, t, roll=1.0, mess=0.0, face=0.0):
    """roll: they come on (on the spot); mess 0..1: they slide, tip over and stand every way."""
    for o in root.children:
        if "x0" in o:
            p, i = o["ph"], o["i"]
            a, b = math.sin(i * 2.3 + 1), math.sin(i * 3.7)
            o.location = (o["x0"] + 0.22 * mess * a, o["y0"] + 0.24 * mess * b, 0.018 * roll * (1 - mess) * abs(math.sin(t * 9 + 6 * p)) - 0.055 * mess)
            o.rotation_euler = (0.16 * mess * a, 0.42 * mess * b * (0.8 + 0.2 * math.sin(t * 3 + 6 * p)), face + 1.5 * mess * a)


def p_bentrobe(m, rng, W, kit, n):
    """The robe of someone whose back is bent. bend_pose() puts it in place of the straight one."""
    N, S = 30, 40
    vs = [(0.0, 0.0, 0.001 * j) for j in range(N + 1) for _ in range(S)]
    fs = [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(N) for i in range(S)] + [tuple(range(N * S, (N + 1) * S))]
    return [_mesh(W, n + "_cloth", vs, fs, m["cloth2"])]


def bend_pose(st, name, who, u, s0=0.16, L=0.46):
    """Bend `who` forward at the waist by u (radians) with the help of the bentrobe prop `name`; 0 = straight."""
    A, B, c = st.A[who], st.A[name]["root"], st.state[who]
    q = B.children[0]
    if u < 0.01 or c["s"] < 0.02 or c["vis"] < 0.5:
        q.hide_render = True
        return
    h = A["h"] * (1 - 0.5 * c["kneel"])
    q.hide_render = False
    if q.data.materials[0] is not A["robe"].data.materials[0]:
        q.data.materials[0] = A["robe"].data.materials[0]
    N, S = 30, 40
    L = min(L, h - s0 - 0.05)

    def spine(s):
        if s <= s0:
            return 0.0, s, 0.0
        a = u * min(1.0, (s - s0) / L)
        r = L / u
        y, z = -r * (1 - math.cos(a)), s0 + r * math.sin(a)
        k = max(0.0, s - s0 - L)
        return y - k * math.sin(u), z + k * math.cos(u), a

    co = []
    for j in range(N + 1):
        s = h * j / N
        y, z, a = spine(s)
        r = (0.30 - 0.13 * j / N) * (1 - 0.35 * max(0.0, 1 - s / 0.03) * 0.25)
        for i in range(S):
            f = 2 * math.pi * i / S
            px, py = r * math.cos(f), r * math.sin(f)
            co += [px, y + py * math.cos(a), max(0.0, z + py * math.sin(a))]
    q.data.vertices.foreach_set("co", co)
    q.data.update()
    y, z, a = spine(h)
    A["robe"].scale = (0, 0, 0)
    A["torso"].location = (0, y, z)
    A["torso"].rotation_euler.x += u
    B.matrix_world = A["tilt"].matrix_world


def shrivel_pose(st, who, side, u):
    """One arm small and thin (u 1), or like the other one (0)."""
    k, f = 1 - 0.40 * u, 1 - 0.20 * u
    st.A[who]["sh"][side].scale = (k, k, f)


def p_yokes(m, rng, W, kit, n, count=5, s=0.60, gap=0.82, dx=0.30):
    """Five pairs of oxen, each pair under one yoke, one behind the other in a slanting line."""
    b = _merge(W, n + "_one", p_ox(m, rng, W, kit, n + "_x"))
    y0 = _merge(W, n + "_yk", [W.rod((-0.36, -0.40, 0.90), (0.36, -0.40, 0.90), 0.036, m["wood"], name="yk")] + [W.rod((sx * 0.22 + d, -0.40, 0.90), (sx * 0.22 + d, -0.43, 0.62), 0.016, m["wood"], name="yk") for sx in (-1, 1) for d in (-0.11, 0.11)])
    o = []
    for i in range(count):
        x, y = dx * (i - (count - 1) / 2), gap * i
        for sx in (-1, 1):
            q = _again(b, f"{n}_yo{i}{sx}")
            q.location, q.scale, q["ph"] = (x + sx * 0.22, y, 0), (s, s, s), 0.37 * i + 0.2 * (sx > 0)
            o.append(q)
        k = _again(y0, f"{n}_yj{i}")
        k.location, k.scale = (x, y, 0), (1.0, s, s)
        o.append(k)
    return o


def p_opensack(m, rng, W, kit, n, cup=False):
    """An open sack full of grain; with cup=True a silver cup stands in it."""
    prof = [(0.10, 0.0), (0.155, 0.02), (0.180, 0.10), (0.176, 0.20), (0.165, 0.27), (0.185, 0.300), (0.180, 0.312), (0.158, 0.290), (0.150, 0.255), (0.0, 0.250)]
    o = [_lathe(W, n + "_bag", prof, W.M("sackcloth", (0.78, 0.64, 0.44)), 40), W.ball((0, 0, 0.250), 1.0, m["straw"], scale=(0.150, 0.150, 0.045), seg=32, name=n + "_grain")]
    o.append(_balls(W, n + "_corn", [((0.142 * math.sqrt((i + .5) / 90) * math.cos(2.4 * i), 0.142 * math.sqrt((i + .5) / 90) * math.sin(2.4 * i), 0.296 - 0.040 * (i + .5) / 90), (0.015, 0.010, 0.009), (0, 0, 1.9 * i)) for i in range(90)], m["straw"], 8, 6))
    return o


def p_silvercup(m, rng, W, kit, n):
    """The big boss's silver cup, two handles; origin under its foot, 0.23 tall."""
    s = W.M("silver", (0.86, 0.88, 0.92), rough=0.22, emit=(0.7, 0.75, 0.85), strength=0.10, clay=0.06)
    prof = [(0.062, 0.0), (0.060, 0.012), (0.020, 0.030), (0.018, 0.062), (0.040, 0.080), (0.082, 0.115), (0.092, 0.165), (0.096, 0.222), (0.086, 0.224), (0.080, 0.165), (0.060, 0.115), (0.0, 0.095)]
    o = [_lathe(W, n + "_cup", prof, s, 44)]
    for sx in (-1, 1):
        p = [Vector((sx * (0.090 + 0.050 * math.sin(math.pi * i / 8)), 0, 0.205 - 0.085 * i / 8)) for i in range(9)]
        o.append(_tubes(W, n + "_ear", [(a, b, 0.0095) for a, b in zip(p, p[1:])], s, 12))
    return o + [_ring(W, n + "_rim", (0, 0, 0.150), 0.0915, 0.006, m["gold"])]


def p_claylump(m, rng, W, kit, n, r=0.13):
    """A lump of wet clay, pressed by hand."""
    c = W.M("potclay", (0.68, 0.36, 0.22), rough=0.55)
    return [W.ball((0, 0, r * 0.75), 1.0, c, scale=(r * 1.12, r, r * 0.82), seg=40, name=n + "_a"), W.ball((r * 0.35, -r * 0.30, r * 1.15), 1.0, c, scale=(r * 0.60, r * 0.55, r * 0.45), seg=32, name=n + "_b")]


def p_coinstacks(m, rng, W, kit, n, stacks=10, per=10, r=0.072, t=0.019):
    """Neat stacks of gold coins, one stack is 50 coins: a triangle of them, the widest row in front."""
    rows, left, k = [], stacks, max(1, int((math.sqrt(8 * stacks + 1) - 1) / 2 + 0.999))
    while left > 0:
        rows.append(min(k, left))
        left, k = left - rows[-1], max(1, k - 1)
    o = []
    for j, c in enumerate(rows):
        for i in range(c):
            x, y = (i - (c - 1) / 2) * 2.35 * r, j * 2.05 * r
            o += [W.cone((x + rng.uniform(-0.005, 0.005), y + rng.uniform(-0.005, 0.005), (q + 0.5) * t), r, r, t * 0.86, m["gold"], name=f"{n}_c", bevel=0.003) for q in range(per)]
    return [_merge(W, n + "_stacks", o)]


# ---------------------------------------------------------------- EP122 to EP142
def p_stonealtar(m, rng, W, kit, n, wood=True, stones=True):
    """Elijah's altar: twelve field stones in three rows, and an armful of split wood across the top (its top is at z = 0.62)."""
    o = []
    for j, (z, w, cnt) in enumerate(((0.11, 1.06, 5), (0.30, 0.90, 4), (0.47, 0.74, 3)) if stones else ()):
        for i in range(cnt):
            x = (i - (cnt - 1) / 2) * w / cnt
            o.append(W.ball((x, 0.0, z), 1.0, m["rock" if (i + j) % 2 else "rock2"], scale=(w / cnt * 0.62, 0.30 - 0.03 * j, 0.125), rot=(0, 0.10 * ((i * 7 + j * 3) % 5 - 2) / 2, 0.15 * ((i * 5 + j) % 3 - 1)), seg=30, name=n + "_st"))
    if wood:
        q = []
        for i in range(6):
            q.append((Vector((-0.40 + 0.02 * (i % 3), -0.17 + 0.07 * i, 0.60 + 0.012 * (i % 2))), Vector((0.40 - 0.03 * (i % 2), -0.17 + 0.07 * i, 0.61)), 0.034))
        for i in range(5):
            q.append((Vector((-0.28 + 0.14 * i, -0.23, 0.665)), Vector((-0.26 + 0.14 * i, 0.23, 0.668)), 0.032))
        for i in range(3):
            q.append((Vector((-0.32, -0.10 + 0.10 * i, 0.725)), Vector((0.32, -0.09 + 0.10 * i, 0.728)), 0.030))
        o.append(_tubes(W, n + "_wood", q, m["plank"], 12))
        o.append(_balls(W, n + "_ends", [(p, (0.012, r * 0.98, r * 0.98), None) for a, b, r in q[:6] + q[11:] for p in (a, b)] + [(p, (r * 0.98, 0.012, r * 0.98), None) for a, b, r in q[6:11] for p in (a, b)], m["straw"], 12, 8))
    return o


def _band(W, name, rx, ry, w, z, mat, h=0.020, k=72):
    """A flat oval ring on the ground, w wide."""
    vs, fs = [], []
    for i in range(k):
        a = 2 * math.pi * i / k
        for q, zz in ((-0.5, 0.0), (-0.36, h), (0.36, h), (0.5, 0.0)):
            vs.append(((rx + q * w) * math.cos(a), (ry + q * w) * math.sin(a), z + zz))
    for i in range(k):
        j = (i + 1) % k
        fs += [(4 * i + e, 4 * j + e, 4 * j + e + 1, 4 * i + e + 1) for e in range(3)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [f[::-1] for f in fs])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def p_trench(m, rng, W, kit, n, rx=0.92, ry=0.60, w=0.20):
    """The ditch round the altar: a dark ring with thrown-up earth on its outside."""
    o = [_band(W, n + "_ditch", rx, ry, w, 0.0, m["soil"], 0.012)]
    q = []
    for i in range(46):
        a = 2 * math.pi * (i + 0.3 * rng.random()) / 46
        r = rng.uniform(0.030, 0.060)
        q.append((((rx + w * 0.62) * math.cos(a), (ry + w * 0.62) * math.sin(a), 0.012), (r * 1.3, r, r * 0.8), (0, 0, a)))
    return o + [_balls(W, n + "_clods", q[::2], m["soil2"], 14, 9), _balls(W, n + "_clods2", q[1::2], m["soil"], 14, 9)]


def p_trenchwater(m, rng, W, kit, n, rx=0.92, ry=0.60, w=0.185):
    """The water that ran all the way round (let it appear with s, dry it up with sz)."""
    return [_band(W, n + "_water", rx, ry, w, 0.010, W.M("ditchwater", (0.16, 0.44, 0.68), rough=0.18, clay=0.05), 0.016)]


def p_goldcalf(m, rng, W, kit, n):
    """The golden calf on its little block: about 0.95 tall, facing -Y. A bit silly on purpose."""
    G = W.M("calfgold", (0.96, 0.68, 0.18), rough=0.30, emit=(0.95, 0.60, 0.12), strength=0.16, clay=0.08)
    o = [kit.box(n + "_block", (0, 0.02, 0.10), (0.62, 0.86, 0.20), m["rock2"], 0.03), W.ball((0, 0.10, 0.60), 0.20, G, scale=(0.92, 1.45, 0.92), seg=36, name=n + "_body"), W.rod((0, -0.12, 0.66), (0, -0.27, 0.82), 0.095, G, name=n + "_neck"),
         W.ball((0, -0.33, 0.87), 0.125, G, scale=(0.98, 1.10, 0.95), seg=36, name=n + "_head"), W.ball((0, -0.45, 0.83), 0.085, G, scale=(1.05, 0.95, 0.85), seg=30, name=n + "_muzzle")]
    for sx in (-1, 1):
        for y in (-0.10, 0.28):
            o += [W.rod((sx * 0.10, y, 0.20), (sx * 0.10, y, 0.54), 0.046, G, name=n + "_leg"), W.ball((sx * 0.10, y - 0.012, 0.215), 0.052, G, scale=(1, 1.2, 0.5), seg=20, name=n + "_hoof")]
        o += [W.ball((sx * 0.150, -0.29, 0.90), 0.055, G, scale=(1.6, 0.6, 0.8), rot=(0, sx * -0.25, 0), seg=20, name=n + "_ear"), W.rod((sx * 0.055, -0.31, 0.97), (sx * 0.085, -0.33, 1.06), 0.018, G, name=n + "_horn"),
              W.ball((sx * 0.055, -0.435, 0.905), 0.024, m["eyewhite"], seg=16, name=n + "_eye"), W.ball((sx * 0.050, -0.455, 0.905), 0.012, m["mouth"], seg=12, name=n + "_pupil"), W.ball((sx * 0.032, -0.530, 0.838), 0.011, m["mouth"], seg=10, name=n + "_nostril")]
    return o + [W.rod((0, 0.38, 0.68), (0.03, 0.44, 0.44), 0.016, G, name=n + "_tail"), W.ball((0.032, 0.445, 0.42), 0.034, G, scale=(0.8, 0.8, 1.3), seg=16, name=n + "_tuft")]


def p_earring(m, rng, W, kit, n, r=0.045):
    """One gold ring, standing up."""
    return [_tubes(W, n + "_r", [(Vector((r * math.cos(2 * math.pi * i / 20), 0, r * math.sin(2 * math.pi * i / 20))), Vector((r * math.cos(2 * math.pi * (i + 1) / 20), 0, r * math.sin(2 * math.pi * (i + 1) / 20))), r * 0.20) for i in range(20)], m["gold"], 10)]


def p_fleece(m, rng, W, kit, n, wet=False):
    """Gideon's sheepskin, spread out flat on the ground: about 1.15 wide. wet=True: heavy, darker, with drops on it."""
    c = W.M("fleecewet" if wet else "fleecedry", (0.74, 0.74, 0.72) if wet else (0.97, 0.94, 0.87), rough=0.45 if wet else 0.95)
    q, inside = [], lambda x, y: (x / 0.44) ** 2 + (y / 0.30) ** 2 < 1 or any((x - a) ** 2 + (y - b) ** 2 < 0.13 ** 2 for a, b in ((-0.44, 0.24), (0.44, 0.24), (-0.44, -0.24), (0.44, -0.24)))
    for i in range(1500):
        x, y = rng.uniform(-0.62, 0.62), rng.uniform(-0.42, 0.42)
        if inside(x, y):
            r = rng.uniform(0.040, 0.062)
            q.append(((x, y, 0.045 + 0.045 * max(0.0, 1 - (x / 0.46) ** 2 - (y / 0.32) ** 2) + rng.uniform(-0.01, 0.01)), (r, r, r * (0.55 if wet else 0.85)), None))
        if len(q) > 420:
            break
    o = [_balls(W, n + "_wool", q, c, 12, 8), W.ball((0, 0, 0.03), 1.0, c, scale=(0.46, 0.31, 0.045), seg=36, name=n + "_skin")]
    if wet:
        d = [((x, y, z + 0.045), (0.016, 0.016, 0.016), None) for (x, y, z), _, _ in q[::5]]
        o.append(_balls(W, n + "_drops", d, W.M("dewdrop", (0.70, 0.88, 1.0), rough=0.05, emit=(0.6, 0.85, 1.0), strength=0.35, clay=0), 12, 8))
    return o


def p_dew(m, rng, W, kit, n, w=4.6, y0=-1.7, y1=1.6, count=1500, hole=None):
    """Dew all over the ground: small bright drops. hole = (x, y, rx, ry) stays dry."""
    q = []
    while len(q) < count:
        x, y = rng.uniform(-w / 2, w / 2), rng.uniform(y0, y1)
        if hole and ((x - hole[0]) / hole[2]) ** 2 + ((y - hole[1]) / hole[3]) ** 2 < 1:
            continue
        r = rng.uniform(0.010, 0.021)
        q.append(((x, y, 0.012), (r, r, r * 0.8), None))
    return [_balls(W, n + "_dew", q, W.M("dewdrop", (0.70, 0.88, 1.0), rough=0.05, emit=(0.6, 0.85, 1.0), strength=0.35, clay=0), 10, 7)]


def p_mudeyes(m, rng, W, kit, n):
    """Mud on two closed eyes. The origin is between the eyes, on the skin; it faces -Y (an episode puts it on the head)."""
    c = W.M("wetmud", (0.17, 0.10, 0.06), rough=0.35)
    o = []
    for sx in (-1, 1):
        o += [W.ball((sx * 0.062, -0.004, 0.0), 1.0, c, scale=(0.054, 0.022, 0.048), rot=(0, 0, sx * 0.25), seg=28, name=n + "_dab"), W.ball((sx * 0.074, -0.004, -0.040), 1.0, c, scale=(0.022, 0.014, 0.036), rot=(0, sx * 0.15, sx * 0.30), seg=18, name=n + "_run")]
    return o


def p_gourd(m, rng, W, kit, n, r=0.10, spots=True):
    """A strange fruit: fat, green and purple, with yellow warts. Nobody knows what it is."""
    a = W.M("gourda", (0.44, 0.56, 0.22), rough=0.5)
    o = [W.ball((0, 0, r * 0.92), 1.0, a, scale=(r, r, r * 0.92), seg=36, name=n + "_a"), W.ball((0, 0, r * 2.05), 1.0, W.M("gourdb", (0.52, 0.28, 0.46), rough=0.5), scale=(r * 0.56, r * 0.56, r * 0.72), seg=30, name=n + "_b"), W.rod((0, 0, r * 2.65), (r * 0.22, 0, r * 3.05), r * 0.10, m["leaf"], name=n + "_stalk")]
    if spots:
        q = []
        for i in range(22):
            u, v = 2.4 * i, -0.4 + 1.2 * (i + 0.5) / 22
            q.append(((r * 0.98 * math.cos(u) * math.cos(v), r * 0.98 * math.sin(u) * math.cos(v), r * 0.92 + r * 0.90 * math.sin(v)), (r * 0.11,) * 3, None))
        o.append(_balls(W, n + "_wart", q, W.M("gourdw", (0.92, 0.78, 0.26), rough=0.5), 10, 7))
    return o


def p_gourdvine(m, rng, W, kit, n):
    """The wild vine it grew on: long runners over the ground, broad leaves and four of the strange fruits. About 1.9 wide."""
    seg, leaf = [], []
    for k in range(5):
        a, p = -0.5 + 0.95 * k, Vector((0, 0.05, 0.03))
        for i in range(9):
            a += rng.uniform(-0.35, 0.35)
            q = p + Vector((0.12 * math.cos(a), 0.055 * math.sin(a), 0.0))
            seg.append((p.copy(), q.copy(), 0.014))
            if i % 2 == 0:
                leaf.append(((q.x + rng.uniform(-0.03, 0.03), q.y + rng.uniform(-0.03, 0.03), 0.075 + rng.uniform(0, 0.05)), (0.085, 0.075, 0.012), (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0, 6))))
            p = q
    o = [_tubes(W, n + "_run", seg, m["leaf"], 8), _balls(W, n + "_leaf", leaf, m["bush"], 14, 8)]
    for i, (x, y, r) in enumerate(((-0.52, -0.16, 0.085), (0.02, -0.24, 0.105), (0.50, -0.12, 0.090), (0.26, 0.20, 0.080))):
        q = p_gourd(m, rng, W, kit, f"{n}_g{i}", r)
        g = _grp(f"{n}_gg{i}", q, (x, y, 0.0), 0.8 * i)
        o.append(g)
    return o


def p_wolf(m, rng, W, kit, n):
    """A grey clay wolf with a big nose, facing -Y, about 0.8 tall. More sneaky than scary."""
    A, B, D = W.M("wolfa", (0.36, 0.36, 0.40)), W.M("wolfb", (0.66, 0.64, 0.62)), W.M("wolfc", (0.22, 0.22, 0.26))
    o = [W.ball((0, 0.12, 0.44), 0.20, A, scale=(0.88, 1.75, 0.92), seg=36, name=n + "_body"), W.ball((0, -0.14, 0.44), 0.18, B, scale=(0.85, 0.85, 1.05), seg=32, name=n + "_chest"), W.rod((0, -0.16, 0.52), (0, -0.30, 0.68), 0.105, A, name=n + "_neck"),
         W.ball((0, -0.36, 0.72), 0.135, A, scale=(1.05, 1.0, 0.92), seg=36, name=n + "_head"), W.ball((0, -0.51, 0.675), 0.078, B, scale=(0.85, 1.45, 0.72), seg=30, name=n + "_snout"), W.ball((0, -0.625, 0.70), 0.034, m["mouth"], scale=(1.2, 0.8, 0.85), seg=18, name=n + "_nose"),
         W.ball((0, 0.52, 0.42), 0.075, A, scale=(0.9, 2.5, 0.9), rot=(-0.55, 0, 0), seg=28, name=n + "_tail"), W.ball((0, 0.68, 0.32), 0.052, D, scale=(0.9, 1.5, 0.9), rot=(-0.55, 0, 0), seg=20, name=n + "_tip")]
    for sx in (-1, 1):
        for y in (-0.12, 0.34):
            o += [W.rod((sx * 0.095, y, 0.04), (sx * 0.095, y, 0.36), 0.044, A, name=n + "_leg"), W.ball((sx * 0.095, y - 0.03, 0.032), 0.050, D, scale=(1, 1.3, 0.62), seg=18, name=n + "_paw")]
        o += [W.cone((sx * 0.085, -0.33, 0.875), 0.055, 0.006, 0.15, A, rot=(0.10, sx * 0.12, 0), name=n + "_ear", bevel=0.004), W.ball((sx * 0.055, -0.470, 0.765), 0.030, m["eyewhite"], seg=18, name=n + "_eye"), W.ball((sx * 0.050, -0.495, 0.765), 0.015, m["mouth"], seg=14, name=n + "_pupil"),
              W.rod((sx * 0.030, -0.478, 0.812), (sx * 0.090, -0.462, 0.835), 0.011, D, name=n + "_brow")]
        o.append(W.cone((sx * 0.030, -0.585, 0.632), 0.010, 0.001, 0.040, m["eyewhite"], rot=(math.pi, 0, 0), name=n + "_tooth", bevel=0.001))
    return o


def p_dovecage(m, rng, W, kit, n):
    """A cage of sticks with two doves in it, 0.46 wide; origin under it."""
    w, d, h = 0.23, 0.15, 0.34
    seg = []
    for z in (0.02, h):
        seg += [(Vector((-w, y, z)), Vector((w, y, z)), 0.013) for y in (-d, d)] + [(Vector((x, -d, z)), Vector((x, d, z)), 0.013) for x in (-w, w)]
    for i in range(8):
        x = -w + 2 * w * i / 7
        seg += [(Vector((x, y, 0.02)), Vector((x, y, h)), 0.007) for y in (-d, d)]
    for y in (-0.05, 0.05):
        seg += [(Vector((x, y, 0.02)), Vector((x, y, h)), 0.007) for x in (-w, w)]
    o = [_tubes(W, n + "_bars", seg, m["wood"], 8), kit.box(n + "_floor", (0, 0, 0.018), (2 * w, 2 * d, 0.02), m["plank"], 0.004)]
    for i, (x, rz) in enumerate(((-0.10, 0.5), (0.10, -0.6))):
        o.append(_grp(f"{n}_d{i}", p_dove(m, rng, W, kit, f"{n}_dv{i}"), (x, 0.0, 0.10), rz, 0.80))
    return o


def p_ropewhip(m, rng, W, kit, n):
    """A few cords tied together, hanging from a hand (the origin)."""
    q = [(Vector((0, 0, 0.05)), Vector((0, 0, -0.07)), 0.020)]
    for k in range(4):
        p = Vector((0.006 * (k - 1.5), 0, -0.06))
        for i in range(7):
            t = p + Vector((0.016 * (k - 1.5) * (1 - i / 9) + 0.012 * math.sin(1.7 * i + k), 0.010 * math.cos(1.3 * i + 2 * k), -0.052))
            q.append((p.copy(), t.copy(), 0.0085))
            p = t
    return [_tubes(W, n + "_cords", q, m["straw"], 8), _balls(W, n + "_knots", [(b, (0.013, 0.013, 0.013), None) for a, b, r in q[7::7]], m["straw"], 10, 7)]


def p_bolt(m, rng, W, kit, n):
    """A flat golden lightning bolt, 0.5 tall, for the people who thought they knew who that was."""
    pts = [(0.06, 0.26), (-0.12, -0.01), (-0.015, 0.0), (-0.08, -0.26), (0.13, 0.055), (0.02, 0.045), (0.12, 0.26)]
    k = len(pts)
    vs = [(x, y, z) for y in (-0.025, 0.025) for x, z in pts]
    fs = [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.materials.append(m["gold"])
    ob = bpy.data.objects.new(n + "_bolt", me)
    bpy.context.collection.objects.link(ob)
    b = ob.modifiers.new("b", "BEVEL")
    b.width, b.segments = 0.010, 3
    return [ob]


def p_winghat(m, rng, W, kit, n):
    """A round cap with two small wings (its origin is the middle of the head that wears it)."""
    o = [W.ball((0, 0.01, 0.105), 1.0, m["armor"], scale=(0.185, 0.185, 0.095), seg=36, name=n + "_cap"), W.cone((0, 0.01, 0.085), 0.215, 0.205, 0.022, m["armor"], name=n + "_rim", bevel=0.006)]
    for sx in (-1, 1):
        q = []
        for i, a in enumerate((0.30, 0.62, 0.95, 1.28)):                          # a fan of feathers, short below, long above
            L = 0.070 + 0.022 * i
            q.append(((sx * (0.175 + (L + 0.012) * math.cos(a)), 0.012 + 0.004 * i, 0.120 + (L + 0.012) * math.sin(a)), (L, 0.014, 0.034), (0, -sx * a, 0)))
        o.append(_balls(W, n + "_wing", q, m["wing"], 20, 12))
    return o


def p_rolledletter(m, rng, W, kit, n, open_=False):
    """Paul's letter. Rolled up with a string and a red seal (held in the middle), or open_=True: a sheet with lines, its text turned to us (-Y)."""
    if not open_:
        return [W.rod((-0.13, 0, 0), (0.13, 0, 0), 0.036, m["linen"], name=n + "_roll"), W.rod((-0.012, 0, 0), (0.012, 0, 0), 0.039, m["straw"], name=n + "_string"), W.ball((0, -0.038, 0.0), 1.0, m["red"], scale=(0.022, 0.010, 0.022), seg=20, name=n + "_seal")]
    o = [kit.box(n + "_sheet", (0, 0, 0), (0.34, 0.010, 0.44), m["linen"], 0.004), W.rod((-0.18, 0, 0.225), (0.18, 0, 0.225), 0.020, m["linen"], name=n + "_curl"), W.rod((-0.18, 0, -0.225), (0.18, 0, -0.225), 0.020, m["linen"], name=n + "_curl")]
    for i in range(8):
        w = 0.25 - 0.035 * ((i * 5) % 3)
        o.append(kit.box(n + "_line", (-0.125 + w / 2, -0.0075, 0.155 - 0.042 * i), (w, 0.004, 0.013), m["thorn"], 0.0015))
    return o


def p_sheepflock(m, rng, W, kit, n, spots=((-0.9, 0.0, 0.3), (0.0, 0.1, 0.0), (0.9, -0.05, -0.3), (-0.45, 0.75, 0.15), (0.5, 0.8, -0.2)), s=0.62):
    """Sheep that stand and look at us (one model, used again and again). flock_pose() lets them bob along or turn away."""
    b = _merge(W, n + "_one", W.lamb(m, rng))
    o = []
    for i, (x, y, rz) in enumerate(spots):
        q = _again(b, f"{n}_s{i}")
        q.location, q.scale, q.rotation_euler.z, q["x0"], q["y0"], q["rz0"], q["ph"] = (x, y, 0), (s, s, s), rz, x, y, rz, 0.9 * i
        o.append(q)
    return o


def flock_pose(root, t, walk=0.0, turn=0.0, spread=1.0):
    for q in root.children:
        if "x0" in q:
            q.location = (q["x0"] * spread, q["y0"] * spread, 0.05 * abs(math.sin(7.0 * t + q["ph"])) * walk)
            q.rotation_euler = (0.0, 0.05 * math.sin(7.0 * t + q["ph"]) * walk, q["rz0"] + turn)


def p_tongue(m, rng, W, kit, n, power=0.8):
    """A small quiet flame that sits above somebody and burns nothing."""
    ld = bpy.data.lights.new(n + "_light", "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = power, (1.0, 0.62, 0.28), 0.05
    lo = bpy.data.objects.new(n + "_light", ld)
    bpy.context.collection.objects.link(lo)
    lo.location = (0, -0.10, 0.06)
    prof = lambda r, h: [(0.0, 0.0), (r * 0.62, h * 0.06), (r, h * 0.24), (r * 0.80, h * 0.46), (r * 0.42, h * 0.70), (r * 0.15, h * 0.90), (0.0, h)]  # noqa: E731
    a, b = _lathe(W, n + "_out", prof(0.062, 0.215), m["flame"], 28), _lathe(W, n + "_in", prof(0.036, 0.125), m["flame2"], 24)
    b.location = (0, -0.034, 0.014)
    return [a, b, lo]


def p_heart(m, rng, W, kit, n):
    """A plump red clay heart, 0.36 tall, facing -Y; origin in its middle."""
    c = W.M("heartm", (0.78, 0.14, 0.13), rough=0.5, emit=(0.9, 0.16, 0.10), strength=0.10, clay=0.5)
    k, vs, fs = 48, [], []
    ring = lambda a: (0.0112 * 16 * math.sin(a) ** 3, 0.0112 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) + 0.022)  # noqa: E731
    lay = [(math.cos(0.5 * math.pi * j / 7), math.sin(0.5 * math.pi * j / 7)) for j in range(-7, 8)]
    for q, y in lay:
        vs += [(x * max(q, 0.001) ** 0.55, 0.085 * y, z * max(q, 0.001) ** 0.55) for x, z in (ring(2 * math.pi * i / k) for i in range(k))]
    for j in range(len(lay) - 1):
        fs += [(j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k) for i in range(k)]
    fs += [tuple(range(k)), tuple(range((len(lay) - 1) * k, len(lay) * k))[::-1]]
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(c)
    ob = bpy.data.objects.new(n + "_heart", me)
    bpy.context.collection.objects.link(ob)
    return [ob]


def p_word(m, rng, W, kit, n, text="?", size=0.42, col=(0.96, 0.72, 0.22), glow=0.25, deep=0.045):
    """A thick letter or word that hangs in the air, facing -Y; origin in its middle."""
    cu = bpy.data.curves.new(n + "_txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.align_x, cu.align_y = text, size, deep, 0.010, 2, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(str(Path(__file__).resolve().parents[2] / "assets/fonts/Nunito-Black.ttf"), check_existing=True)
    tmp = bpy.data.objects.new(n + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    me.materials.append(W.M("wordm%d%d%d" % tuple(int(99 * c) for c in col), col, rough=0.5, emit=col, strength=glow, clay=0.3))
    zs = [v.co.y for v in me.vertices]
    c = (min(zs) + max(zs)) / 2
    for v in me.vertices:
        v.co.y -= c
    o = bpy.data.objects.new(n + "_word", me)
    o.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.scene.collection.objects.link(o)
    return [o]


def p_landplot(m, rng, W, kit, n, w=0.95, d=0.70, gold=False):
    """A little piece of land: green furrows between four stones. gold=True: ripe."""
    g = m["straw"] if gold else m["leaf"]
    q = [((-w / 2 + w * (i + 0.5) / 13, -d / 2 + d * (j + 0.5) / 5, 0.045), (0.022, 0.020, 0.055), (0, 0, rng.uniform(0, 3))) for i in range(13) for j in range(5)]
    return [kit.box(n + "_soil", (0, 0, 0.012), (w, d, 0.030), m["soil2"], 0.012), _balls(W, n + "_sprout", q, g, 10, 7), _balls(W, n + "_stones", [((sx * w / 2, sy * d / 2, 0.045), (0.060, 0.055, 0.060), None) for sx in (-1, 1) for sy in (-1, 1)], m["rock"], 14, 9)]


def p_globe(m, rng, W, kit, n, r=0.20):
    """The whole world as a clay ball: blue sea, green land, two little clouds. Origin in its middle."""
    sea, land, sand = W.M("globesea", (0.10, 0.30, 0.52), rough=0.5), W.M("globeland", (0.24, 0.46, 0.20)), W.M("globesand", (0.72, 0.56, 0.32))
    cld = W.M("globecloud", (0.90, 0.88, 0.84))
    q = {land: [], sand: [], cld: []}
    for lon, lat, a, b, k in ((0.2, 0.5, 0.34, 0.26, land), (0.35, -0.15, 0.30, 0.42, sand), (0.1, 0.05, 0.22, 0.20, land), (1.3, 0.55, 0.50, 0.30, land), (1.7, 0.05, 0.22, 0.26, land), (2.3, -0.45, 0.28, 0.20, sand), (3.6, 0.55, 0.40, 0.32, land), (3.9, 0.12, 0.18, 0.16, land), (4.3, -0.35, 0.28, 0.44, land), (5.4, 0.85, 0.30, 0.18, cld), (0.9, 0.30, 0.30, 0.10, cld), (3.0, -0.10, 0.34, 0.11, cld), (5.2, -0.25, 0.32, 0.10, cld)):
        d = (math.cos(lat) * math.sin(lon), -math.cos(lat) * math.cos(lon), math.sin(lat))
        h = 0.955 if k is not cld else 1.03
        q[k].append((tuple(r * h * c for c in d), (r * a, r * 0.085, r * b), (-lat, 0, lon)))
    return [W.ball((0, 0, 0), r, sea, seg=48, name=n + "_sea")] + [_balls(W, f"{n}_l{i}", v, k, 20, 12) for i, (k, v) in enumerate(q.items())]


def p_housefront(m, rng, W, kit, n, w=3.6, h=2.05, dw=0.78, dh=1.42):
    """The front of a village house with a wooden door in its middle; warm light behind it. housefront_pose() opens the door (into the house)."""
    a, wood, iron = m["house"] if "house" in m else W.M("hfront", (0.80, 0.68, 0.52)), m["plank"], W.M("hfiron", (0.26, 0.24, 0.24), rough=0.4, clay=0.2)
    g = W.M("hfglow", (1.0, 0.74, 0.40), emit=(1.0, 0.66, 0.30), strength=1.3, clay=0.0)
    s = (w - dw) / 2
    o = [kit.box(n + "_wl", (-(dw + s) / 2, 0.12, h / 2), (s, 0.24, h), a, 0.03), kit.box(n + "_wr", ((dw + s) / 2, 0.12, h / 2), (s, 0.24, h), a, 0.03), kit.box(n + "_wt", (0, 0.121, (h + dh) / 2), (dw + 0.02, 0.236, h - dh), a, 0.012),
         kit.box(n + "_roof", (0, 0.10, h + 0.05), (w + 0.12, 0.40, 0.10), m["wood"], 0.03), kit.box(n + "_beam", (0, -0.012, dh + 0.05), (dw + 0.24, 0.05, 0.11), m["wood"], 0.015), kit.box(n + "_step", (0, -0.10, 0.025), (dw + 0.20, 0.24, 0.05), m["rock"], 0.015),
         kit.box(n + "_lit", (0, 0.95, dh / 2), (dw + 0.9, 0.02, dh + 0.3), g, 0.002), kit.box(n + "_flr", (0, 0.60, 0.010), (dw + 0.8, 0.72, 0.02), m["wood"], 0.002)]
    for q in (kit.box(n + "_leafA", (0, 0.06, dh / 2 + 0.03), (dw - 0.02, 0.055, dh - 0.02), wood, 0.012), kit.box(n + "_leafB", (0, 0.024, 0.36), (dw - 0.08, 0.030, 0.09), m["wood"], 0.010), kit.box(n + "_leafC", (0, 0.024, 1.08), (dw - 0.08, 0.030, 0.09), m["wood"], 0.010), W.ball((dw / 2 - 0.12, 0.010, 0.72), 0.035, iron, name=n + "_leafD")):
        q["hx"], q["hy"] = q.location.x + dw / 2, q.location.y - 0.06
        q["dw"] = dw
        o.append(q)
    return o


def housefront_pose(root, u):
    """u = 0 shut, 1 wide open (into the house, its hinge on our left)."""
    a = 1.45 * u
    for o in root.children:
        if "hx" in o:
            x, y = o["hx"], o["hy"]
            o.location.x, o.location.y, o.rotation_euler.z = -o["dw"] / 2 + x * math.cos(a) - y * math.sin(a), 0.06 + x * math.sin(a) + y * math.cos(a), a


# ---------------------------------------------------------------- EP143 to EP163: frogs, dry bones, two cows and a cart, a coin with a face, a worm, a plant for Jonah
def p_frogs(m, rng, W, kit, n, count=16, w=2.4, d=1.7, s=1.0, spots=None):
    """Many frogs sitting about on the ground (or on spots [(x, y, z, turn), ...]). frogs_pose() makes them hop."""
    b = _merge(W, n + "_one", p_frog(m, rng, W, kit, n + "_f"))
    q = list(spots or [])
    k = 0
    while not spots and len(q) < count and k < 4000:
        k += 1
        x, y = rng.uniform(-w / 2, w / 2), rng.uniform(-d / 2, d / 2)
        if all((x - a[0]) ** 2 + (y - a[1]) ** 2 > (0.27 * s) ** 2 for a in q):
            q.append((x, y, 0.0, rng.uniform(-0.8, 0.8)))
    o = []
    for i, (x, y, z, a) in enumerate(q):
        f = _again(b, f"{n}_g{i}")
        f.location, f.rotation_euler, f.scale = (x, y, z), (0, 0, a), (s * rng.uniform(0.85, 1.15),) * 3
        f["z0"], f["ph"] = z, rng.random()
        o.append(f)
    return o


def frogs_pose(root, t, hop=1.0):
    for o in root.children:
        if "z0" in o:
            u = (t * 0.95 + o["ph"]) % 1.0
            o.location.z = o["z0"] + hop * 0.17 * max(0.0, math.sin(math.pi * u / 0.36) if u < 0.36 else 0.0)


def _bone_mesh(W, n, L, r, mat):
    """One friendly clay bone along Z, its middle at the origin."""
    q = [_tubes(W, n + "_t", [((0, 0, -L / 2), (0, 0, L / 2), r)], mat, 14), _balls(W, n + "_e", [((sx * r * 0.95, 0, sz * L / 2), (r * 1.35, r * 1.25, r * 1.25), None) for sx in (-1, 1) for sz in (-1, 1)], mat, 14, 9)]
    return _merge(W, n, q)


def p_bonefield(m, rng, W, kit, n, men=((-0.62, 0.0), (0.62, 0.05), (0.0, 0.75)), extra=0, w=3.4, d=2.6, y0=0.4, clear=(), cr=0.44):
    """Dry clay bones lying about. bonefield_pose(u) sends every bone to its own place: at u = 1 they stand there as whole (smiling) skeletons."""
    iv, dk = W.M("boneclay", (0.86, 0.80, 0.66), rough=0.75), W.M("bonedark", (0.20, 0.15, 0.13))
    base = {k: _bone_mesh(W, f"{n}_b{k}", *v, iv) for k, v in dict(leg=(0.205, 0.024), arm=(0.165, 0.019), back=(0.30, 0.026), rib=(0.21, 0.017), hip=(0.17, 0.024)).items()}
    head = _merge(W, n + "_head0", [W.ball((0, 0, 0.012), 0.118, iv, scale=(1.0, 0.98, 0.96), name=n + "_hd"), W.ball((0, -0.028, -0.078), 0.070, iv, scale=(1.05, 0.95, 0.70), name=n + "_jaw")] + [W.ball((sx * 0.044, -0.104, 0.012), 0.027, dk, scale=(0.9, 0.45, 1.15), name=n + "_eye") for sx in (-1, 1)]
                  + [_tubes(W, n + "_smile", [((0.036 * math.sin(a), -0.094 - 0.006 * math.cos(a), -0.052 - 0.030 * math.cos(a)), (0.036 * math.sin(b), -0.094 - 0.006 * math.cos(b), -0.052 - 0.030 * math.cos(b)), 0.0045) for a, b in ((-1.2 + 0.3 * i, -0.9 + 0.3 * i) for i in range(8))], dk, 8)])
    X = math.pi / 2
    plan = [("leg", (sx * 0.085, 0, z), (0, 0, 0)) for sx in (-1, 1) for z in (0.145, 0.385)] + [("hip", (0, 0, 0.520), (0, X, 0)), ("back", (0, 0.012, 0.715), (0, 0, 0)), ("rib", (0, -0.02, 0.665), (0, X, 0)), ("rib", (0, -0.02, 0.735), (0, X, 0)), ("rib", (0, -0.02, 0.805), (0, X, 0)), ("hip", (0, 0, 0.885), (0, X, 0))]
    plan += [("arm", (sx * 0.165, 0, z), (0, -sx * 0.10, 0)) for sx in (-1, 1) for z in (0.790, 0.590)] + [("head", (0, -0.01, 1.045), (0, 0, 0))]
    o = []

    def away(x, y):
        """Bones keep clear of the places where somebody stands."""
        for _ in range(6):
            for cx, cy in clear:
                f = math.hypot(x - cx, y - cy)
                if f < cr:
                    x, y = (cx + (x - cx) * cr / f, cy + (y - cy) * cr / f) if f > 1e-3 else (cx + cr, cy)
        return x, y

    def lie():
        return Matrix.Translation((*away(rng.uniform(-w / 2, w / 2), y0 + rng.uniform(-d / 2, d / 2)), 0.030)) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(X, 4, "Y")
    for j, (mx, my) in enumerate(men):
        for i, (k, p, r) in enumerate(plan):
            q = _again(head if k == "head" else base[k], f"{n}_bn{j}_{i}")
            A = lie() if k != "head" else Matrix.Translation((*away(mx * 0.75 + rng.uniform(-0.25, 0.25), y0 + rng.uniform(-0.7, 0.2)), 0.115)) @ Matrix.Rotation(rng.uniform(-0.6, 0.6), 4, "Z") @ Matrix.Rotation(rng.uniform(-0.5, 0.5), 4, "Y")
            B = Matrix.Translation((mx, my, 0)) @ Matrix.Translation(p) @ Euler(r).to_matrix().to_4x4()
            q["A"], q["B"], q["ph"] = [c for row in A for c in row], [c for row in B for c in row], (0.10 * j + 0.9 * i / len(plan)) / (0.10 * len(men) + 0.9)
            o.append(q)
    for i in range(extra):
        q = _again(base[("leg", "arm", "rib", "back", "hip")[i % 5]], f"{n}_bx{i}")
        q["A"], q["ph"] = [c for row in lie() for c in row], rng.random()
        o.append(q)
    for b in list(base.values()) + [head]:
        if not b.get("used"):
            bpy.data.objects.remove(b)
    return o


def bonefield_pose(root, t, u=0.0, rattle=0.0):
    """u 0..1: from lying about to standing there; rattle 0..1: they hop and click on the ground."""
    for o in root.children:
        if "A" not in o:
            continue
        ph = o["ph"]
        A = Matrix([o["A"][4 * i:4 * i + 4] for i in range(4)])
        k = rattle * max(0.0, math.sin(17.0 * t + 40.0 * ph))
        A = Matrix.Translation((0, 0, 0.055 * k)) @ A @ Matrix.Rotation(0.30 * k * math.sin(9.0 * t + 20 * ph), 4, "X")
        if "B" in o:
            q = min(1.0, max(0.0, (u * 1.45 - ph) / 0.45))
            q = q * q * (3 - 2 * q)
            B = Matrix([o["B"][4 * i:4 * i + 4] for i in range(4)])
            r = A.to_quaternion().slerp(B.to_quaternion(), q)
            A = Matrix.Translation(A.translation.lerp(B.translation, q) + Vector((0, 0, 0.30 * math.sin(math.pi * q)))) @ r.to_matrix().to_4x4()
        o.matrix_local = A


def p_risers(m, rng, W, kit, n, spots=((-0.80, 0.0), (0.0, -0.05), (0.80, 0.0), (-0.42, 0.75), (0.42, 0.78), (-1.20, 0.85), (1.20, 0.85), (-0.82, 1.55), (0.0, 1.55), (0.82, 1.55)), s=0.80):
    """People lying on their backs, asleep. risers_pose(u) lets them stand up, one after the other, awake."""
    o = []
    for i in range(min(6, len(spots))):
        for wake in (0, 1):
            f = _folk(m, W, f"{n}_fk{i}_{wake}", i)
            if not wake:                                       # eyes shut: the eyes go, two dark lines come
                o.append(("A", i, f))
            else:
                o.append(("B", i, f))
    base = {(a, i): f for a, i, f in o}
    pup = {m[k].name for k in ("pupil", "spark") if k in m}
    for (a, i), f in base.items():
        if a == "A":
            keep = [j for j, q in enumerate(f.data.materials) if q and q.name in pup]
            f.data.materials.append(W.M("lidline", (0.22, 0.13, 0.09)))
            last = len(f.data.materials) - 1
            for p in f.data.polygons:
                if p.material_index in keep:
                    p.material_index = last
    out = []
    for i, (x, y) in enumerate(spots):
        for a in ("A", "B"):
            q = _again(base[(a, i % 6)], f"{n}_{a}{i}")
            q["px"], q["py"], q["k"], q["ph"], q["wake"] = x, y, s, ((i * 7) % 10) / 10, float(a == "B")
            out.append(q)
    return out


def risers_pose(root, t, u=0.0):
    for o in root.children:
        if "wake" in o:
            q = min(1.0, max(0.0, (u * 1.6 - 0.6 * o["ph"]) / 1.0))
            e = q * q * (3 - 2 * q)
            on = (o["wake"] > 0.5) == (q > 0.35)
            o.matrix_local = Matrix.Translation((o["px"], o["py"] + 0.42 * (1 - e), 0.17 * (1 - e) + 0.10 * math.sin(math.pi * q))) @ Matrix.Rotation(-math.pi / 2 * (1 - e), 4, "X") @ Matrix.Translation((0, -0.0, 0)) @ Matrix.Scale(o["k"] if on else 0.0001, 4)


def p_cowcart(m, rng, W, kit, n, k=0.80):
    """Two mother cows side by side in front of a new cart (they look to -Y; the bed of the cart at y 1.0 to 2.05, z 0.44). cowcart_pose() lets them walk."""
    wd = W.M("newwood", (0.72, 0.50, 0.28))
    o = []
    for tag, x, col in (("P", -0.33, (0.72, 0.46, 0.26)), ("Q", 0.33, (0.40, 0.25, 0.17))):
        c = _merge(W, f"{n}_cow{tag}", p_ox(m, rng, W, kit, f"{n}{tag}_x", col=col))
        c.location, c.scale, c["cx"], c["ph"] = (x, 0, 0), (k, k, k), x, 0.0 if tag == "P" else 0.45
        o.append(c)
    o += [kit.box(n + "_plank", (-0.27 + 0.18 * i, 1.52, 0.42), (0.165, 1.10, 0.045), wd, 0.010) for i in range(4)] + [kit.box(n + "_beam", (0, y, 0.375), (0.74, 0.07, 0.05), wd, 0.010) for y in (1.09, 1.94)]
    o += [W.rod((0, 1.05, 0.40), (0, -0.24, 0.72), 0.026, wd, name=n + "_pole"), W.rod((-0.56, -0.24, 0.755), (0.56, -0.24, 0.755), 0.030, wd, name=n + "_yoke"), W.rod((-0.44, 1.52, 0.33), (0.44, 1.52, 0.33), 0.022, wd, name=n + "_axle")]
    for i, x in enumerate((-0.44, 0.44)):
        parts = [_ring(W, f"{n}_rm{i}", (0, 0, 0), 0.295, 0.034, wd, rot=(0, math.pi / 2, 0), n=44, k=12), W.ball((0, 0, 0), 0.066, wd, scale=(0.8, 1, 1), name=f"{n}_hb{i}")]
        parts += [W.rod((0, 0, 0), (0, 0.29 * math.cos(a), 0.29 * math.sin(a)), 0.020, wd, name=f"{n}_sp{i}") for a in (2 * math.pi * q / 6 for q in range(6))]
        bpy.context.view_layer.update()
        w = _merge(W, f"{n}_roll{i}", parts)
        w.location = (x, 1.52, 0.330)
        o.append(w)
    return o


def cowcart_pose(root, t, walk=1.0):
    for o in root.children:
        if "cx" in o:
            a = 6.2 * t + 6.28 * o["ph"]
            o.location.z = 0.020 * walk * abs(math.sin(a))
            o.rotation_euler = (0.022 * walk * math.sin(a), 0.022 * walk * math.cos(a), 0)
        elif "_roll" in o.name:
            o.rotation_euler.x = 2.2 * t * walk


def p_facecoin(m, rng, W, kit, n, r=0.30, gold=False):
    """One big coin standing up, facing -Y: a man's head in profile with a wreath, and the word CAESAR."""
    A = W.M("coinA" + str(gold), (0.84, 0.60, 0.20) if gold else (0.62, 0.65, 0.70), rough=0.32, clay=0.05)
    B = W.M("coinB" + str(gold), (0.60, 0.38, 0.10) if gold else (0.36, 0.39, 0.45), rough=0.42, clay=0.05)
    o = [W.cone((0, 0, 0), r, r, 0.045, A, rot=(math.pi / 2, 0, 0), name=n + "_c", bevel=0.008), _ring(W, n + "_rim", (0, -0.020, 0), r * 0.93, r * 0.055, A, rot=(math.pi / 2, 0, 0), n=72, k=12)]
    P = [(-0.30, -0.40), (-0.22, -0.30), (-0.17, -0.12), (-0.20, 0.02), (-0.31, 0.14), (-0.355, 0.32), (-0.30, 0.50), (-0.16, 0.615), (0.02, 0.625), (0.15, 0.56), (0.215, 0.455), (0.225, 0.385), (0.205, 0.335), (0.240, 0.285), (0.315, 0.175), (0.300, 0.150), (0.225, 0.140), (0.235, 0.100), (0.262, 0.075), (0.235, 0.050), (0.250, 0.020), (0.225, -0.010), (0.232, -0.065), (0.190, -0.120), (0.085, -0.118), (0.045, -0.140), (0.055, -0.260), (0.135, -0.350), (0.215, -0.40), (0.0, -0.465)]
    cu = bpy.data.curves.new(n + "_prof", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", 0.012, 0.010, 4
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(P) - 1)
    sp.use_cyclic_u, sp.resolution_u = True, 6
    for q, (x, z) in zip(sp.bezier_points, P):
        q.co, q.handle_left_type, q.handle_right_type = (x * r, z * r, 0), "AUTO", "AUTO"
    tmp = bpy.data.objects.new(n + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.materials.clear()
    me.materials.append(B)
    f = bpy.data.objects.new(n + "_face", me)
    f.location, f.rotation_euler = (0, -0.024, 0), (math.pi / 2, 0, 0)
    bpy.context.scene.collection.objects.link(f)
    y = -0.046
    o += [f, _balls(W, n + "_eye", [((0.135 * r, y, 0.300 * r), (0.042 * r, 0.006, 0.020 * r), (0, 0.15, 0)), ((-0.075 * r, y, 0.215 * r), (0.036 * r, 0.008, 0.066 * r), (0, 0.2, 0)), ((0.140 * r, y, 0.352 * r), (0.070 * r, 0.006, 0.013 * r), (0, -0.12, 0))], A, 16, 9)]
    lf = []
    for i in range(10):
        u = i / 9
        x, z, g = -0.29 + 0.46 * u, 0.20 + 0.52 * u - 0.21 * u * u - 0.02, 0.85 - 0.55 * u
        lf += [((x * r, y, (z + 0.030) * r), (0.062 * r, 0.009, 0.022 * r), (0, -g - 0.45, 0)), (((x + 0.02) * r, y, (z - 0.030) * r), (0.062 * r, 0.009, 0.022 * r), (0, -g + 0.45, 0))]
    o += [_balls(W, n + "_leaf", lf, A, 14, 9)]
    return o + [_words(W, n + "_txt", "CAESAR", r * 0.23, B, (0, -0.028, -r * 0.68), deep=0.008)]


def p_worm(m, rng, W, kit, n, count=11, r=0.036):
    """One little pink worm with a face, crawling to +X. worm_pose() bends it."""
    c, c2 = W.M("wormA", (0.92, 0.50, 0.46), rough=0.6), W.M("wormB", (0.84, 0.40, 0.40), rough=0.6)
    wh, bk = W.M("wormeye", (0.98, 0.97, 0.94), rough=0.4), W.M("wormpupil", (0.05, 0.04, 0.05), rough=0.3)
    o = []
    for i in range(count):
        e = r * (0.62 + 0.38 * min(1.0, i / 3)) * (1.25 if i == count - 1 else 1.0)
        b = W.ball((0, 0, 0), e, c if i % 2 == 0 else c2, scale=(1.05, 1, 1), seg=24, name=f"{n}_sg{i}")
        b["i"], b["N"] = i, count
        o.append(b)
    for sx in (-1, 1):
        for mat_, q, dy in ((wh, 0.0135, 0.0), (bk, 0.0068, -0.010)):
            b = W.ball((0, 0, 0), q, mat_, seg=16, name=f"{n}_ey")
            b["i"], b["N"], b["ex"], b["ey"], b["ez"] = count - 1, count, 0.026 + 0.012 * (sx > 0), -0.034 + dy, 0.016
            b["sx"] = sx
            o.append(b)
    return o


def worm_pose(root, t, go=1.0, up=0.0):
    """go: the hump that runs along it; up: it lifts its head and looks at us."""
    for o in root.children:
        if "i" in o:
            i, N = o["i"], o["N"]
            u = i / (N - 1)
            x = 0.046 * (i - (N - 1) / 2) * (1.0 - 0.10 * go * math.sin(5.0 * t))
            z = 0.036 + 0.065 * go * max(0.0, math.sin(5.0 * t - 5.2 * u)) + 0.17 * up * max(0.0, u - 0.45) ** 1.2 * 1.9
            if "ex" in o:
                o.location = (x + 0.020 * o["sx"] + 0.004, o["ey"], z + o["ez"])
            else:
                o.location = (x, 0, z)


def p_shadeplant(m, rng, W, kit, n, dry=False):
    """The plant that grew up over Jonah: a stem at x 0.62 that bends over to x -0.55 at 1.55 high, with big round leaves. dry=True: brown, bent and bare."""
    st, lf, l2 = W.M("shst" + str(dry), (0.40, 0.27, 0.14) if dry else (0.34, 0.46, 0.18)), W.M("shlf" + str(dry), (0.50, 0.35, 0.17) if dry else (0.26, 0.50, 0.17)), W.M("shl2" + str(dry), (0.42, 0.28, 0.14) if dry else (0.38, 0.60, 0.23))
    P = [Vector(p) for p in (((0.62, 0.32, 0.0), (0.66, 0.32, 0.50), (0.62, 0.30, 0.98), (0.42, 0.26, 1.40), (0.05, 0.20, 1.58), (-0.32, 0.14, 1.56), (-0.62, 0.10, 1.40)) if not dry else ((0.62, 0.32, 0.0), (0.68, 0.32, 0.42), (0.62, 0.30, 0.76), (0.42, 0.24, 0.86), (0.22, 0.18, 0.70), (0.12, 0.14, 0.44), (0.10, 0.12, 0.26)))]
    C = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(6):
            u = j / 6
            C.append(0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    C.append(P[-1])
    seg = [(C[i], C[i + 1], 0.034 - 0.022 * i / len(C)) for i in range(len(C) - 1)]
    a_, b_ = [], []
    for i in range(3 if dry else 5, len(C), 4 if dry else 1):
        for s in (-1, 1):
            e = C[i] + Vector((0.16 * math.sin(2.4 * i + s), 0.17 * s, (-0.12 if dry else 0.05) + 0.03 * math.sin(3.1 * i)))
            seg.append((C[i], e, 0.009))
            q = 0.12 + 0.05 * ((i * 5) % 7) / 7
            (a_ if (i + (s > 0)) % 2 else b_).append((e, (q, q * 0.90, 0.016) if not dry else (0.035, 0.020, 0.085), (0.35 * s, 0.25 * math.sin(i), 0.8 * i)))
    return [_tubes(W, n + "_stem", seg, st, 12), _balls(W, n + "_lvA", a_, lf, 22, 12), _balls(W, n + "_lvB", b_, l2, 22, 12)]


def p_carrycross(m, rng, W, kit, n, L=2.05):
    """One wooden cross to be carried: origin where the two beams meet, the long end down (tilt it with ry)."""
    w = W.M("crosswood2", (0.36, 0.23, 0.14), rough=0.95)
    return [kit.box(n + "_post", (0, 0, 0.36 - L / 2), (0.120, 0.095, L), w, 0.014), kit.box(n + "_bm", (0, -0.006, 0), (1.05, 0.105, 0.115), w, 0.014)]


def p_onelamp(m, rng, W, kit, n, h=0.62):
    """A tall wooden stand with one small clay lamp on top (put a flame at z = h + 0.09)."""
    c, w = W.M("lampclay", (0.70, 0.42, 0.27)), m["wood"]
    o = [W.cone((0, 0, 0.022), 0.135, 0.115, 0.044, w, name=n + "_ft", bevel=0.01), W.rod((0, 0, 0.03), (0, 0, h), 0.026, w, name=n + "_st"), W.cone((0, 0, h + 0.010), 0.095, 0.105, 0.026, w, name=n + "_tp", bevel=0.006)] if h > 0.05 else []
    z = h + 0.022 if h > 0.05 else 0.0
    return o + [_lathe(W, n + "_dish", [(0.045, z), (0.082, z + 0.022), (0.086, z + 0.044), (0.062, z + 0.056), (0.024, z + 0.058), (0.022, z + 0.040)], c, 36), W.ball((0, -0.090, z + 0.042), 0.030, c, scale=(0.9, 1.5, 0.75), name=n + "_sp"), W.rod((0, -0.098, z + 0.045), (0, -0.104, z + 0.078), 0.007, m["pupil"], name=n + "_wk")]


def p_coverbowl(m, rng, W, kit, n, r=0.20):
    """A clay bowl turned upside down; origin in the middle of its rim."""
    c, b = W.M("bowlclay", (0.74, 0.42, 0.26)), W.M("bowlband", (0.36, 0.44, 0.52))
    k = r / 0.20
    pts = [(0.200, 0.0), (0.206, 0.012), (0.196, 0.075), (0.166, 0.140), (0.110, 0.182), (0.075, 0.192), (0.074, 0.214), (0.0005, 0.214)]
    return [_lathe(W, n + "_bw", [(a * k, z * k) for a, z in pts], c, 48), _ring(W, n + "_bd", (0, 0, 0.040 * k), 0.2035 * k, 0.0075 * k, b, n=60, k=10)]


def p_wristrope(m, rng, W, kit, n):
    """A rope wound three times round two wrists; origin in its middle."""
    return [_ring(W, f"{n}_w{i}", (0, 0, -0.022 + 0.022 * i), 0.088, 0.0125, m["straw"], rot=(0.10 * (i - 1), 0.06, 0), stretch=1.0, n=40, k=10) for i in range(3)] + [_tubes(W, n + "_tail", [((0.06, -0.06, 0.0), (0.10, -0.10, -0.10), 0.011), ((0.10, -0.10, -0.10), (0.09, -0.10, -0.24), 0.010)], m["straw"], 10)]


def p_clayoven(m, rng, W, kit, n):
    """A round clay oven with a dark mouth looking to -Y (its floor at z 0.16)."""
    c, d = W.M("ovenclay", (0.74, 0.52, 0.36)), W.M("ovendark", (0.10, 0.06, 0.05), rough=1.0)
    return [W.ball((0, 0, 0.10), 0.46, c, scale=(1.0, 0.92, 1.18), seg=56, name=n + "_dome"), W.ball((0, -0.325, 0.27), 0.20, d, scale=(1.0, 0.55, 0.92), seg=36, name=n + "_mouth"), _ring(W, n + "_lip", (0, -0.395, 0.27), 0.185, 0.034, c, rot=(math.pi / 2 - 0.18, 0, 0), stretch=1.0, n=44, k=12), W.cone((0, 0.05, 0.655), 0.10, 0.085, 0.09, c, name=n + "_top", bevel=0.01),
            kit.box(n + "_sill", (0, -0.44, 0.075), (0.46, 0.22, 0.07), m["rock"], 0.02)]


def p_splitheart(m, rng, W, kit, n):
    """The clay heart, one half warm and red, the other half cold and grey."""
    o = p_heart(m, rng, W, kit, n)
    me = o[0].data
    me.materials.append(W.M("heartcold", (0.24, 0.29, 0.38), rough=0.6))
    for p in me.polygons:
        if sum(me.vertices[i].co.x for i in p.vertices) / len(p.vertices) > 0 and len(p.vertices) == 4:
            p.material_index = 1
    return o


def p_tussle(m, rng, W, kit, n, r=0.55, count=20, cols=((0.62, 0.36, 0.20), (0.90, 0.87, 0.80))):
    """Two people wrestling in the dust: a rolling ball of dust, arms and feet in two colours. scuffle_pose() turns it."""
    o, d = [], W.M("scuffdust2", (0.72, 0.64, 0.54), rough=1.0)
    for k in range(count):
        z = 1 - 2 * (k + 0.5) / count
        a, q = 2.39996 * k, math.sqrt(max(0.0, 1 - z * z))
        b = W.ball((0, 0, 0), 1.0, d, scale=(0.26 * r / 0.62,) * 3, seg=26, name=f"{n}_sc{k:02d}")
        b["a"], b["q"], b["zz"], b["ph"] = a, q * r, z * 0.52 * r / 0.62, rng.random() * 6.28
        o.append(b)
    hand = W.M("scuffhand", (0.60, 0.40, 0.26))
    for k in range(6):
        a, up = 2 * math.pi * k / 6 + 0.3, 0.05 + 0.85 * rng.random()
        v = Vector((math.cos(a) * math.cos(up), 0.55 * math.sin(a) * math.cos(up) - 0.25, math.sin(up))).normalized() * (r / 0.62)
        g = [W.rod(v * 0.40, v * 0.92, 0.050, W.M(f"tus{k % 2}{n}", cols[k % 2]), name=n + "_scarm"), W.ball(tuple(v * 0.97), 0.062, hand, name=n + "_schand")]
        bpy.context.view_layer.update()
        e = _merge(W, f"{n}_st{k}", g)
        e["ph"] = rng.random() * 6.28
        o.append(e)
    return o


def p_liftbasket(m, rng, W, kit, n):
    """A basket big enough for a man, on four ropes that meet at z = 1.50; origin under its middle."""
    o = p_openbasket(m, rng, W, kit, n)
    bpy.context.view_layer.update()
    b = _merge(W, n + "_big", o)
    b.scale = (2.0, 2.0, 2.3)
    return [b, _tubes(W, n + "_ropes", [((0.39 * math.cos(a), 0.39 * math.sin(a), 0.37), (0.03 * math.cos(a), 0.03 * math.sin(a), 1.50), 0.014) for a in (0.785 + math.pi / 2 * i for i in range(4))], m["straw"], 10), W.ball((0, 0, 1.50), 0.045, m["straw"], name=n + "_knot")]


def p_ravennest(m, rng, W, kit, n):
    """A nest with three hungry raven chicks, their beaks wide open."""
    k, y, r = W.M("ravenk", (0.075, 0.075, 0.095), rough=0.6), W.M("ravenbk", (0.90, 0.56, 0.16), rough=0.5), W.M("raventh", (0.78, 0.26, 0.20))
    o = p_nest(m, rng, W, kit, n)
    for i, (x, dy, a, h) in enumerate(((-0.085, 0.0, 0.25, 0.0), (0.005, 0.035, 0.0, 0.045), (0.090, 0.0, -0.25, 0.010))):
        z = 0.115 + h
        o += [W.ball((x, dy, z), 0.056, k, scale=(1, 1, 1.15), seg=26, name=f"{n}_ch{i}"), W.ball((x, dy - 0.012, z + 0.072), 0.045, k, seg=24, name=f"{n}_hd{i}"), W.ball((x, dy - 0.046, z + 0.100), 0.021, r, scale=(1, 0.7, 1), seg=16, name=f"{n}_th{i}"),
              W.cone((x, dy - 0.062, z + 0.126), 0.021, 0.002, 0.055, y, rot=(0.85, 0, a), name=f"{n}_up{i}", bevel=0), W.cone((x, dy - 0.078, z + 0.082), 0.019, 0.002, 0.048, y, rot=(1.75, 0, a), name=f"{n}_lo{i}", bevel=0)]
        o += [W.ball((x + s * 0.026, dy - 0.040, z + 0.084 + 0.012), 0.0095, W.M("wormeye", (0.98, 0.97, 0.94), rough=0.4), seg=12, name=f"{n}_ew{i}") for s in (-1, 1)] + [W.ball((x + s * 0.028, dy - 0.048, z + 0.097), 0.0050, m["pupil"], seg=10, name=f"{n}_ep{i}") for s in (-1, 1)]
    return o


def p_snowshelf(m, rng, W, kit, n):
    """Where the snow is kept: a wooden shelf with jars and heaps of it, 1.3 wide and 1.35 high."""
    w, s, b = m["wood"], W.M("snowstore", (0.90, 0.93, 0.98), rough=0.9), W.M("snowjar", (0.42, 0.54, 0.66))
    o = [kit.box(n + "_brd", (0, 0, z), (1.30, 0.32, 0.045), w, 0.010) for z in (0.10, 0.50, 0.90, 1.32)] + [kit.box(n + "_sd", (sx * 0.65, 0, 0.71), (0.05, 0.33, 1.30), w, 0.010) for sx in (-1, 1)]
    q = []
    for z, xs in ((0.122, (-0.42, 0.02, 0.44)), (0.522, (-0.44, -0.02, 0.42)), (0.922, (-0.40, 0.04, 0.45))):
        for i, x in enumerate(xs):
            if (i + int(z * 10)) % 2:
                o.append(_lathe(W, f"{n}_jr{int(z * 10)}{i}", [(0.070, z), (0.110, z + 0.05), (0.115, z + 0.12), (0.080, z + 0.17), (0.088, z + 0.185), (0.070, z + 0.180)], b, 30))
                q += [((x + 0.05 * math.sin(2.4 * j), 0.05 * math.cos(2.4 * j), z + 0.19 + 0.022 * (j % 3)), (0.045, 0.045, 0.040), None) for j in range(6)]
                o[-1].location.x = x
            else:
                q += [((x + 0.035 * (5 - r_) * math.sin(2.4 * j + r_) * 0.75, 0.02 * (5 - r_) * math.cos(2.4 * j + r_), z + 0.040 + 0.048 * r_), (0.052, 0.050, 0.048), None) for r_ in range(5) for j in range(6 - r_)]
    return o + [_balls(W, n + "_snow", q, s, 16, 10)]


def p_clothbands(m, rng, W, kit, n, rows=((0.24, 0.030), (0.40, -0.035), (0.55, 0.030), (0.66, -0.020))):
    """Strips of cloth wound close round a grown-up's robe (worn: the origin is at the feet)."""
    c, k, vs, fs = m["cloth2"], 72, [], []
    for q, (z0, t) in enumerate(rows):
        b, w = len(vs), 0.030
        prof = [(-w, 0.001), (-w, 0.010), (w, 0.010), (w, 0.001)]
        for i in range(k):
            a = 2 * math.pi * i / k
            zc = z0 + t * math.sin(a + 1.3 * q) + 0.004 * math.sin(3 * a + q)
            for dz, e in prof:
                z = zc + dz
                r = 0.300 - 0.130 * z / 0.85 + e
                vs.append((r * math.cos(a), r * math.sin(a), z))
        fs += [(b + 4 * i + j, b + 4 * ((i + 1) % k) + j, b + 4 * ((i + 1) % k) + (j + 1) % 4, b + 4 * i + (j + 1) % 4) for i in range(k) for j in range(4)]
    return [_mesh(W, n + "_bands", vs, fs, c)]

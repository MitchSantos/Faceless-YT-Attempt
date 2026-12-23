"""Little Lamb Stories EP66: Rahab and the red rope (Joshua 2; 6; Matthew 1:5). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(roof=("deck", "starsk"), roofday=("deck",), house=("room", "door"), wall=("wh", "sdL", "sdR", "starsk"), street=("h1", "h2", "starsk"), city=("jer",), fallen=("wh", "rub", "sdL", "sdR"), page=("pg",), out=())
WHO = ("rahab", "sp1", "sp2", "so1", "so2", "ma", "pa", "bro", "pip")
THINGS = ("flax", "rope", "ropeH", "hl1", "hl2", "torchA", "moonl", "roomL", "dustA", "gleam", "bun")
place = places(SETS, WHO, THINGS)
SILL = 1.95 - 0.72


def roof(t):
    return thing(t, "deck", 0.0, 0.35) + thing(t, "starsk", 0.0, 4.4) + [(t, "moonl", dict(vis=1.0, lit=1.0), 0.04)]


def helmets(t, **k):
    return [x for n, w in (("hl1", "so1"), ("hl2", "so2")) for x in thing(t, n, 0.0, 0.0, 0.0, 1.0, 1.205, hold=w + ".robe", **k)]


def wall(t):
    return thing(t, "wh", 0.0, 1.05) + thing(t, "sdL", 0.0, 1.05) + thing(t, "sdR", 0.0, 1.05)


def fallen(t, y=1.05):
    """Only her house still stands."""
    return thing(t, "wh", 0.0, y) + thing(t, "sdL", vis=0.0, x=0.0, y=y) + thing(t, "sdR", vis=0.0, x=0.0, y=y) + thing(t, "rub", 0.0, y - 0.25)


def inwin(t, x=0.0, **ch):
    """At her window, looking out."""
    return who(t, "rahab", x, 1.36, 0.0, s=0.80, z=0.62, **ch)


EP = dict(
    slug="rahab", title="THE RED ROPE", ref="Joshua 2",
    verse=["\u201c\u2026thou shalt bind this line", "of scarlet thread", "in the window\u2026\u201d"],
    verse_ref="JOSHUA 2:18 (KJV)",
    vo=dict(
        text=("Two spies were hiding on her roof. And the soldiers were at her door.\n"
              "Her name was Rahab. She lived in Jericho, in a house built right into the city wall.\n"
              "She had covered the two men with bundles of flax. And she opened the door.\n"
              "\"Where are they?\" \"They left!\" she said. \"Hurry, and you'll catch them!\" And the soldiers ran off. The wrong way.\n"
              "Then she went back up to the roof. \"We heard what your God did. He dried up the sea. I know he's real. So when you come back... please, remember my family.\"\n"
              "And they promised. \"Tie this red rope in your window. And get everybody you love inside.\"\n"
              "And she let them down the wall, out of that same window.\n"
              "Then the day came. The walls of Jericho fell down. But in one window, there was a red rope. And those same two men ran in, and brought everybody out. Safe.\n"
              "She came from the enemy's city. But open the book of Matthew, chapter one. It's the family of Jesus. And she's in it.\n"
              "Who's the first person you would bring inside?"),
        beats=["Two spies were hiding", "Her name was Rahab.", "She had covered the", "\"Where are they?\" \"They", "Then she went back", "And they promised. \"Tie", "And she let them", "Then the day came.", "She came from the", "Who's the first person"],
        marks={"door": "And the soldiers were", "lived": "She lived", "opened": "And she opened", "left": "They left!", "ran": "And the soldiers ran", "wrong": "The wrong", "heard": "We heard", "dried": "He dried", "know": "I know", "please": "please,", "tie": "Tie this", "get": "And get", "out": "out of that", "fell": "The walls of", "one": "But in one", "red2": "a red rope.", "same": "And those same", "safe": "Safe.", "open": "But open", "shes": "And she's in", "inside": "bring inside"},
        hold=3.6),
    music=dict(sad="0", resolve="m:one"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=lambda st, t: st.P.puffs_pose(st.A["dustA"]["root"], (t - st.T("m:fell") - 0.55) / 2.6),
    mood=[("0", "night", 0.04), ("b1-0.10", "dusk", 0.04), ("b2-0.10", "night", 0.04), ("m:dried-0.12", "story", 0.04), ("m:know-0.12", "night", 0.04), ("b7-0.10", "story", 0.04), ("m:open-0.12", "firstlight", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("deck", "wh", "sdL", "sdR", "room", "door", "jer", "rub", "pg", "h1", "h2", "starsk", "seaP")],
    set=dict(road=False, hills=0, stones=6, trees=[(-3.6, 2.9, 0.9), (3.6, 3.0, 0.9)], sun=None, clouds=[], clear=[(-2.8, 2.8, -3.0, 2.5)],
             decor=[("mound", dict(at=(-2.0, 3.55), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.75), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.5), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        rahab=dict(preset="woman1", robe=(0.66, 0.24, 0.30), cloth=(0.92, 0.74, 0.46), s=0.0), sp1=dict(preset="man1", robe=(0.30, 0.42, 0.34), hair=(0.20, 0.13, 0.08), beard=True, s=0.0), sp2=dict(preset="man2", robe=(0.52, 0.40, 0.26), brows=True, s=0.0),
        so1=dict(preset="man4", robe=(0.46, 0.26, 0.20), brows=True, s=0.0), so2=dict(preset="man4", robe=(0.40, 0.24, 0.22), beard=True, brows=True, s=0.0), ma=dict(preset="woman3", s=0.0), pa=dict(preset="elder", s=0.0), bro=dict(preset="boy", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        deck=dict(kind="roofdeck", vis=0.0), starsk=dict(kind="stars", vis=0.0), room=dict(kind="openhouse", x=0.0, y=0.70, vis=0.0, args=dict(w=3.1, d=2.2, h=1.80, hole=False, jamb=0.50)), door=dict(kind="doorleaf", x=1.50, y=0.745, rz=-PI2, vis=0.0, args=dict(w=0.76, h=1.56)),
        wh=dict(kind="wallhouse", vis=0.0), sdL=dict(kind="wallside", vis=0.0, args=dict(side=-1)), sdR=dict(kind="wallside", vis=0.0, args=dict(side=1)), jer=dict(kind="jericho", vis=0.0), rub=dict(kind="rubble", vis=0.0, args=dict(x0=0.72, x1=2.7, h=0.62, count=96)), pg=dict(kind="namepage", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), seaP=dict(kind="seapath", vis=0.0),
        flax=dict(kind="flaxpile", vis=0.0, args=dict(w=1.55)), rope=dict(kind="redrope", vis=0.0, args=dict(L=1.10)), ropeH=dict(kind="redrope", vis=0.0, args=dict(L=0.55)), hl1=dict(kind="helmet", vis=0.0), hl2=dict(kind="helmet", vis=0.0), torchA=dict(kind="torch", vis=0.0, args=dict(power=8.0)), bun=dict(kind="sheaf", vis=0.0),
        dustA=dict(kind="puffs", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        roomL=dict(kind="glow", x=-0.60, y=-0.9, z=1.35, vis=0.0, args=dict(power=22.0, r=0.01, count=0, size=0.5)), moonl=dict(kind="glow", x=-0.9, y=-2.0, z=2.2, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.9)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=9.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # two spies on her roof
        *place("0", "roof", "sp1", "sp2", things=("flax", "moonl")), *roof("0"), *thing("0", "flax", 0.0, -0.22, 0.0, 1.0), *who("0", "sp1", -0.42, 0.22, 0.25, kneel=0.92, head=(0.10, 0, 0)), *who("0", "sp2", 0.42, 0.22, -0.25, kneel=0.92, head=(0.10, 0, 0)), ("0.6", "sp1", dict(kneel=0.55, head=(0, 0, 0.4)), 0.4), ("0.9", "sp2", dict(kneel=0.55, head=(0, 0, -0.4)), 0.4), ("1.7", "sp1", dict(kneel=0.95, head=(0.15, 0, 0)), 0.22), ("1.75", "sp2", dict(kneel=0.95, head=(0.15, 0, 0)), 0.22),
        *place("m:door-0.12", "house", "so1", "so2", "rahab", things=("hl1", "hl2", "roomL")), ("m:door-0.12", "roomL", dict(vis=1.0, lit=0.9), 0.04), *thing("m:door-0.12", "door", 1.50, 0.745, -PI2), *who("m:door-0.12", "rahab", 0.58, 0.35, PI2 - 0.55, sad=0.4, arms=(-1.5, -0.35)), *who("m:door-0.12", "so1", 2.00, 0.34, -PI2 + 0.1, armR=(-1.3, 0.05)), *who("m:door-0.12", "so2", 2.62, 0.62, -PI2 + 0.1), *helmets("m:door-0.12"), *[(f"m:door+{0.0 + 0.16 * i:.2f}", "so1", dict(armR=(-1.65 if i % 2 == 0 else -1.2, 0.05)), 0.15) for i in range(9)], ("m:door+0.2", "rahab", dict(lean=0.10), 0.2),
        # who she was
        *place("b1-0.10", "wall", "rahab", things=()), *wall("b1-0.10"), *thing("b1-0.10", "starsk", vis=0.0, x=0.0, y=0.0), *inwin("b1-0.10", joy=0.4), ("b1+0.6", "rahab", dict(armR=(-2.2, 0.35)), 0.3), ("b1+1.2", "rahab", dict(armR=(0.1, 0.16)), 0.3), ("m:lived+1.2", "rahab", dict(head=(0.15, 0, 0.35)), 0.5), ("m:lived+2.4", "rahab", dict(head=(0.05, 0, -0.3)), 0.5),
        # she covers them
        *place("b2-0.10", "roof", "rahab", "sp1", "sp2", things=("flax", "moonl", "bun")), *roof("b2-0.10"), *thing("b2-0.10", "flax", 0.0, -0.15, 0.0, 0.92), *who("b2-0.10", "sp1", -0.30, 0.34, 0.0, kneel=0.92), *who("b2-0.10", "sp2", 0.36, 0.34, 0.0, kneel=0.92), *who("b2-0.10", "rahab", -1.02, 0.10, PI2 - 0.35, arms=(-1.35, -0.25)), *thing("b2-0.10", "bun", 0.0, -0.44, 0.0, 0.95, 0.56, hold="rahab.robe"), ("b2+0.6", "bun", dict(hold=None, x=-0.45, y=-0.30, z=0.40, ry=1.45), 0.04), ("b2+0.55", "rahab", dict(arms=(-0.8, 0.1), lean=-0.14), 0.25), ("b2+0.7", "sp1", dict(kneel=1.0, head=(0.25, 0, 0)), 0.3), ("b2+0.9", "sp2", dict(kneel=1.0, head=(0.25, 0, 0)), 0.3), ("b2+1.6", "rahab", dict(armR=(-2.05, -0.40), armL=(0.1, 0.16), lean=0.0), 0.3),
        *place("m:opened-0.12", "house", "so1", "so2", "rahab", things=("hl1", "hl2", "roomL")), ("m:opened-0.12", "roomL", dict(vis=1.0, lit=0.9), 0.04), *thing("m:opened-0.12", "door", 1.50, 0.745, -PI2), *who("m:opened-0.12", "rahab", 0.72, 0.40, PI2 - 0.45, armL=(-1.2, 0.2)), *who("m:opened-0.12", "so1", 1.96, 0.40, -PI2 + 0.15, arms=(-0.3, 0.3)), *who("m:opened-0.12", "so2", 2.60, 0.55, -PI2 + 0.1), *helmets("m:opened-0.12"), ("m:opened+0.1", "door", dict(rz=-PI2 - 1.45), 0.40),
        # they left!
        ("b3-0.05", "so1", dict(armR=(-1.45, 0.25), lean=-0.10), 0.18), ("b3+0.7", "so1", dict(armR=(-0.4, 0.25), lean=0.0), 0.3), ("m:left-0.10", "rahab", dict(armL=(-0.6, 0.35), armR=(-1.45, 0.85), joy=0.2), 0.2), ("m:left+0.9", "rahab", dict(armR=(-1.7, 0.85)), 0.15), ("m:left+1.1", "rahab", dict(armR=(-1.4, 0.85)), 0.15), ("m:left+1.3", "rahab", dict(armR=(-1.7, 0.85)), 0.15), ("m:left+2.2", "so1", dict(face=PI2), 0.3),
        *place("m:ran-0.12", "street", "so1", "so2", things=("hl1", "hl2", "torchA", "moonl")), *thing("m:ran-0.12", "h1", -1.15, 1.9, 0.25, 1.3), *thing("m:ran-0.12", "h2", 1.25, 2.2, -0.25, 1.35), *thing("m:ran-0.12", "starsk", 0.0, 4.4), ("m:ran-0.12", "moonl", dict(vis=1.0, lit=1.3), 0.04), *who("m:ran-0.12", "so1", -0.75, -0.20, PI2 - 0.15, armR=(-2.0, 0.25), lean=-0.16), *who("m:ran-0.12", "so2", -1.65, 0.05, PI2 - 0.15, lean=-0.16, arms=(-0.7, 0.2)), *held("m:ran-0.12", "torchA", "so1.R", 0.0, 0.0, 0.04, 0.85), *helmets("m:ran-0.12"),
        ("m:ran-0.08", "so1", dict(x=1.75), 3.2), ("m:ran-0.08", "so2", dict(x=0.85), 3.2), *[(f"m:ran+{-0.06 + 0.16 * i:.2f}", n, dict(z=0.09 if (i + q) % 2 == 0 else 0.0), 0.15) for q, n in enumerate(("so1", "so2")) for i in range(20)],
        # back up on the roof
        *place("b4-0.10", "roof", "rahab", "sp1", "sp2", things=("flax", "moonl")), *roof("b4-0.10"), *thing("b4-0.10", "flax", 0.0, -0.95, 0.0, 0.75), *who("b4-0.10", "sp1", 0.28, 0.05, -0.35, kneel=0.92), *who("b4-0.10", "sp2", 0.92, 0.10, -0.55, kneel=0.92), *who("b4-0.10", "rahab", -1.15, 0.10, PI2 - 0.55), ("b4-0.02", "rahab", dict(x=-0.52), 0.9), ("b4+0.7", "sp1", dict(kneel=0.0, face=-PI2 + 0.55), 0.5), ("b4+1.0", "sp2", dict(kneel=0.0, face=-PI2 + 0.75), 0.5),
        ("m:heard-0.1", "rahab", dict(arms=(-0.9, 0.35)), 0.35),
        *place("m:dried-0.12", "out", things=()), *thing("m:dried-0.12", "seaP", 0.0, 0.6), ("m:know-0.12", "seaP", dict(vis=0.0), 0.04),
        *place("m:know-0.12", "roof", "rahab", "sp1", "sp2", things=("moonl",)), *roof("m:know-0.12"), *who("m:know-0.12", "sp1", 0.40, 0.05, -PI2 + 0.55), *who("m:know-0.12", "sp2", 1.04, 0.42, -PI2 + 0.55), *who("m:know-0.12", "rahab", -0.42, 0.02, PI2 - 0.65, armR=(-1.9, -0.52)), ("m:know+0.5", "rahab", dict(head=(-0.25, 0, 0)), 0.4), ("m:know+1.3", "rahab", dict(head=(0, 0, 0), arms=(-0.8, 0.3)), 0.4),
        ("m:please-0.15", "rahab", dict(arms=(-1.5, -0.42), sad=0.7, kneel=0.35), 0.4), ("m:please+1.0", "sp1", dict(head=(0.12, 0, 0)), 0.3),
        # the promise
        *place("b5-0.10", "roof", "rahab", "sp1", "sp2", things=("moonl", "ropeH")), *roof("b5-0.10"), *who("b5-0.10", "sp1", 0.40, 0.05, -PI2 + 0.55, armL=(-1.35, 0.10), joy=0.3), *who("b5-0.10", "sp2", 1.04, 0.42, -PI2 + 0.55), *who("b5-0.10", "rahab", -0.42, 0.02, PI2 - 0.65, sad=0.2), *held("b5-0.10", "ropeH", "sp1.L", 0.0, 0.03, 0.02, 0.95), *nod("b5+0.1", "sp1", 5), ("m:tie-0.05", "sp1", dict(armL=(-1.75, 0.10)), 0.3), ("m:tie+1.1", "ropeH", dict(hold="rahab.R"), 0.04), ("m:tie+0.8", "rahab", dict(armR=(-1.55, 0.05)), 0.3), ("m:tie+1.3", "sp1", dict(armL=(-0.5, 0.2)), 0.3), ("m:get+0.0", "rahab", dict(joy=0.9, sad=0.0), 0.4), ("m:get+0.4", "sp1", dict(arms=(-1.15, 0.55)), 0.35), ("m:get+1.4", "sp1", dict(arms=(-1.15, -0.25)), 0.4),
        # down the wall
        *place("b6-0.10", "wall", "rahab", "sp1", "sp2", things=("rope", "moonl")), *wall("b6-0.10"), *thing("b6-0.10", "starsk", 0.0, 4.4), ("b6-0.10", "moonl", dict(vis=1.0, lit=1.4), 0.04), *inwin("b6-0.10", arms=(-0.75, -0.05), head=(0.25, 0, 0)), *thing("b6-0.10", "rope", 0.0, 0.86, 0.0, 1.0, SILL), *who("b6-0.10", "sp1", 0.0, 0.62, PI, z=0.55, arms=(-2.75, -0.18)), *who("b6-0.10", "sp2", -0.62, 0.05, PI - 0.6, armR=(-1.9, 0.2)), ("b6+0.1", "sp1", dict(z=0.0), 1.9), *[(f"b6+{0.1 + 0.3 * i:.2f}", "sp1", dict(armL=(-2.75 if i % 2 == 0 else -2.25, -0.18), armR=(-2.25 if i % 2 == 0 else -2.75, -0.18)), 0.28) for i in range(6)], ("m:out+0.2", "sp1", dict(arms=(-0.5, 0.2)), 0.3), ("m:out+0.3", "sp1", dict(x=0.35, y=0.10, face=PI + 0.4), 0.7), ("m:out+0.5", "rahab", dict(armR=(-2.3, 0.4)), 0.3),
        # the day came
        *place("b7-0.10", "city", things=()), *thing("b7-0.10", "jer", 0.0, 0.9, 0.0, 1.0), 
        *place("m:fell-0.12", "fallen", "rahab", things=("dustA", "rope")), *wall("m:fell-0.12"), *inwin("m:fell-0.12", sad=0.8, arms=(-1.6, -0.45)), *thing("m:fell-0.12", "rope", 0.13, 0.86, 0.0, 0.80, SILL), *thing("m:fell-0.12", "rub", 0.0, 0.80, 0.0, 1.0, -0.75), *[(f"m:fell+{-0.06 + 0.09 * i:.2f}", n, dict(x=0.025 if (i + q) % 2 == 0 else -0.025), 0.08) for q, n in enumerate(("sdL", "sdR")) for i in range(9)],
        ("m:fell+0.75", "sdL", dict(rx=-1.35, z=-0.55), 0.85), ("m:fell+0.95", "sdR", dict(rx=-1.35, z=-0.55), 0.85), ("m:fell+0.95", "rub", dict(z=0.0), 0.55), ("m:fell+1.9", "sdL", dict(vis=0.0), 0.04), ("m:fell+2.0", "sdR", dict(vis=0.0), 0.04), *[(f"m:fell+{0.0 + 0.13 * i:.2f}", "rahab", dict(z=0.62 + (0.02 if i % 2 == 0 else 0.0)), 0.12) for i in range(14)],
        # one window
        *place("m:one-0.12", "fallen", "rahab", things=("rope",)), *fallen("m:one-0.12"), *inwin("m:one-0.12", sad=0.3), *thing("m:one-0.12", "rope", 0.13, 0.86, 0.0, 0.80, SILL),
        *place("m:same-0.12", "fallen", "sp1", "sp2", "rahab", things=("rope",)), *fallen("m:same-0.12"), *thing("m:same-0.12", "rope", 0.13, 0.86, 0.0, 0.80, SILL), *inwin("m:same-0.12", joy=0.9, armR=(-2.4, 0.45)), *who("m:same-0.12", "sp1", -0.38, -1.5, PI, lean=-0.14, arms=(-0.8, 0.2)), *who("m:same-0.12", "sp2", 0.38, -1.7, PI, lean=-0.14, arms=(-0.8, 0.2)), ("m:same-0.08", "sp1", dict(y=0.10), 1.7), ("m:same-0.08", "sp2", dict(y=0.0), 1.7), *[(f"m:same+{-0.06 + 0.16 * i:.2f}", n, dict(z=0.08 if (i + q) % 2 == 0 else 0.0), 0.15) for q, n in enumerate(("sp1", "sp2")) for i in range(11)],
        *place("m:same+2.05", "fallen", "sp1", "sp2", "rahab", "ma", "pa", "bro", things=("gleam", "rope")), *fallen("m:same+2.05", 2.1), *thing("m:same+2.05", "rope", 0.13, 1.91, 0.0, 0.80, SILL), *who("m:same+2.05", "rahab", 0.0, -0.15, 0.0, joy=1.0, arms=(-1.0, 0.45)), *who("m:same+2.05", "ma", -0.66, 0.05, 0.25, joy=0.8), *who("m:same+2.05", "pa", 0.66, 0.05, -0.25, joy=0.8), *who("m:same+2.05", "bro", 0.32, -0.85, -0.1, s=0.72, joy=1.0, arms=(-2.4, 0.4)), *who("m:same+2.05", "sp1", -0.98, 0.72, 0.2, joy=0.5), *who("m:same+2.05", "sp2", 0.98, 0.72, -0.2, joy=0.5), *thing("m:same+2.05", "gleam", 0.0, -0.1, 0.0, 1.2, 1.7, lit=0.5), *hop("m:same+2.2", "bro", 5, 0.09, 0.14), ("m:safe-0.1", "rahab", dict(arms=(-1.5, -0.45), eyes=1.0), 0.4),
        # the family of Jesus
        *place("b8-0.10", "wall", "rahab", things=("rope",)), *wall("b8-0.10"), *thing("b8-0.10", "starsk", vis=0.0, x=0.0, y=0.0), *inwin("b8-0.10", x=-0.02, joy=0.3), *thing("b8-0.10", "rope", 0.15, 0.86, 0.0, 0.80, SILL),
        *place("m:open-0.12", "page", things=("gleam",)), *thing("m:open-0.12", "pg", 0.0, 0.1, 0.0, 1.15, 0.12), *thing("m:open-0.12", "gleam", 0.0, -0.35, 0.0, 1.2, 0.95, lit=0.0), ("m:shes-0.2", "gleam", dict(lit=0.9), 0.7),
        # who would you bring inside?
        *place("b9-0.10", "wall", "pip", things=("ropeH",)), *wall("b9-0.10"), *thing("b9-0.10", "starsk", vis=0.0, x=0.0, y=0.0), *thing("b9-0.10", "ropeH", 0.10, 0.86, 0.0, 1.05, SILL), *pip("b9-0.10", 0.10, -0.35, 0.30, s=0.72), ("m:inside-0.2", "pip", dict(face=0.05, look=0.2), 0.4), *hop("m:inside+0.6", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:door-0.12", (0.0, 0.0, 0.52), -90, 9, 3.9, 45, 0.10),
        ("b1-0.10", (1.34, 0.4, 0.86), -90, 5, 5.5, 45, 0.08),
        ("b2-0.10", (0.0, 0.9, 1.20), -90, 1, 5.2, 45, 0.16),
        ("m:opened-0.12", (-0.12, 0.0, 0.58), -90, 10, 4.3, 45, 0.08),
        ("m:ran-0.12", (1.28, 0.4, 0.84), -90, 5, 4.6, 45, 0.08),
        ("b4-0.10", (0.10, 0.0, 0.80), -90, 5, 4.6, 45, 0.06),
        ("m:dried-0.12", (0.02, 0.0, 0.74), -90, 7, 5.6, 45, 0.10),
        ("m:know-0.12", (0.0, 0.6, 0.95), -90, 10, 6.4, 45, 0.12),
        ("b5-0.10", (0.22, 0.0, 0.86), -90, 4, 4.5, 45, 0.10),
        ("m:get-0.10", (0.05, 0.0, 0.82), -90, 4, 3.5, 45, 0.10),
        ("b6-0.10", (-0.30, 0.0, 0.98), -90, 3, 2.5, 45, 0.08),
        ("b7-0.10", (-0.05, 0.8, 1.02), -90, 3, 5.4, 45, 0.08),
        ("m:fell-0.12", (0.0, 0.9, 0.62), -90, 26, 6.6, 45, 0.10),
        ("m:one-0.12", (0.0, 0.6, 0.95), -90, 6, 7.2, 45, 0.10),
        ("m:same-0.12", (0.05, 0.9, 1.15), -90, 2, 3.6, 45, 0.12),
        ("m:same+2.05", (0.0, 0.6, 0.94), -90, 5, 5.8, 45, 0.08),
        ("b8-0.10", (0.0, 0.2, 0.86), -90, 6, 5.0, 45, 0.10),
        ("m:open-0.12", (0.02, 0.9, 1.35), -90, 1, 3.6, 45, 0.10),
        ("b9-0.10", (0.0, 0.0, 0.92), -90, 3, 3.6, 45, 0.16),
        (None, (0.0, 0.2, 0.72), -90, 7, 4.6, 45, 0.08),
    ],
    sfx=[("m:door+0.0", "knock.wav", 0.14), ("b2+0.6", "puff.wav", 0.05), ("m:opened+0.1", "squeak.wav", 0.06), ("m:ran-0.05", "crowd_walk.wav", 0.08), ("m:know+0.5", "sparkle.wav", 0.05), ("m:tie+1.1", "sparkle.wav", 0.06), ("b6+0.1", "slide-down.wav", 0.04), ("m:fell+0.0", "wall_fall.wav", 0.12), ("m:one+0.2", "sparkle.wav", 0.09), ("m:same-0.05", "crowd_walk.wav", 0.07), ("m:safe-0.05", "sparkle.wav", 0.08), ("m:shes-0.1", "sparkle.wav", 0.11)],
)

if __name__ == "__main__":
    stage.main(EP)

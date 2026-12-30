"""Little Lamb Stories EP72: Abigail and the four hundred men (1 Samuel 25). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("olvA",), home=("house", "tab"), farm=("fenA",), out=())
WHO = ("abi", "nabal", "david", "m1", "m2", "boyd", "gia", "pip")
FLOCK = tuple(f"sh{i}" for i in range(8))
THINGS = FLOCK + ("posse", "jenny", "legs", "ass", "asb", "buns", "figs", "figs2", "leg1", "leg2", "leg3", "leg4", "leg5", "drum", "swordD", "bowl", "cake", "loafD", "crown", "gleam", "sp1", "sp2", "slingB", "roomL")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    c = st.state["posse"]
    if c["vis"] >= 0.5:
        st.P.posse_pose(st.A["posse"]["root"], t, c["look"], c["sad"])
    c = st.state["jenny"]
    if c["vis"] >= 0.5:
        st.P.jenny_pose(st.A["jenny"]["root"], c, t, mouth=0.0, wide=c["look"], lids=c["eyes"])


def ride(t, **ch):
    """Abigail in the saddle."""
    d = dict(hold="jenny.robe", x=0.0, y=0.10, z=0.655, s=0.95, kneel=0.8, face=0.0, arms=(-0.75, 0.12), head=(0, 0, 0), lean=0.0, joy=0.0, sad=0.0, eyes=0.0)
    d.update(ch)
    return [(t, "abi", d, 0.04), (t, "legs", dict(vis=1.0), 0.04)]


def jen(t, x, y, face=0.0, **ch):
    d = dict(vis=1.0, x=x, y=y, z=0.0, kneel=0.0, face=face, head=(0, 0, 0), joy=0.0, sad=0.0, look=0.0, eyes=0.0, s=0.95)
    d.update(ch)
    return [(t, "jenny", d, 0.04)]


def abi(t, x, y, face=0.0, **ch):
    return who(t, "abi", x, y, face, **{**dict(hold=None), **ch})


def men(t, y=0.6, march=0.0, turn=0.0, x=0.0):
    return thing(t, "posse", x, y, 0.0, 1.0, look=march, sad=turn)


def home(t):
    return thing(t, "house", 0.0, 0.70) + thing(t, "tab", 0.0, 0.05) + [(t, "roomL", dict(vis=1.0, lit=0.9), 0.04)]


EP = dict(
    slug="abigail", title="SHE BROUGHT LUNCH", ref="1 Samuel 25",
    verse=["\u201c\u2026blessed be thou, which hast", "kept me this day\u2026\u201d"],
    verse_ref="1 SAMUEL 25:33 (KJV)",
    vo=dict(
        text=("Four hundred angry men were coming down the hill. And she went out to meet them... with lunch.\n"
              "Her name was Abigail. Her husband, Nabal, had three thousand sheep. And David's men had kept every one of them safe.\n"
              "So David asked him for some food. And Nabal said, \"David? Who's David?\"\n"
              "And David said, \"Get your swords.\"\n"
              "When she heard about it, she ran to the kitchen. Two hundred loaves of bread. Five sheep. Two hundred fig cakes! She packed it all on the donkeys. And she rode straight at them.\n"
              "She got down on her knees, in front of all those swords. \"Blame me,\" she said. \"But don't do this. One day, you'll be king. Don't carry this with you.\"\n"
              "And David stopped. \"God sent you to me today,\" he said. \"You kept me from doing something terrible.\"\n"
              "And he took the bread. And four hundred men turned around.\n"
              "That's the same David who beat Goliath. And she stopped him, with fig cakes.\n"
              "Who stopped you once... and now you're glad they did?"),
        beats=["Four hundred angry men", "Her name was Abigail.", "So David asked him", "And David said, \"Get", "When she heard about", "She got down on", "And David stopped. \"God", "And he took the", "That's the same David", "Who stopped you once..."],
        marks={"out": "And she went out", "lunch": "with lunch", "nab": "Her husband", "sheep": "three thousand", "kept": "And David's men", "nabal": "And Nabal said", "who": "Who's David", "get": "Get your swords", "ran": "she ran", "two": "Two hundred loaves", "five": "Five sheep", "fig": "Two hundred fig", "pack": "She packed", "rode": "And she rode", "front": "in front of all", "blame": "Blame me", "but": "But don't", "king": "you'll be king", "carry": "Don't carry", "god": "God sent you", "kept2": "You kept me", "turned": "And four hundred men", "she": "And she stopped", "cakes": "with fig cakes", "once": "once", "glad": "you're glad"},
        hold=3.6),
    music=dict(sad="0", resolve="b6"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("m:out-0.12", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("m:rode-0.12", "dusk", 0.04), ("b6-0.10", "firstlight", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("0.35", "m:out-0.25", "400 MEN"), ("m:two-0.05", "m:five-0.12", "200 LOAVES"), ("m:five-0.05", "m:fig-0.12", "5 SHEEP"), ("m:fig-0.05", "m:pack-0.20", "200 FIG CAKES")],
    clip_ok=[(n, "*") for n in THINGS + ("olvA", "house", "tab", "fenA")],
    set=dict(road=False, hills=0, stones=5, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        abi=dict(preset="woman1", robe=(0.26, 0.46, 0.52), cloth=(0.93, 0.80, 0.58), s=0.0), nabal=dict(preset="rich", brows=True, s=0.0),
        david=dict(preset="man4", robe=(0.50, 0.20, 0.24), hair=(0.42, 0.20, 0.09), brows=True, s=0.0), m1=dict(preset="man4", robe=(0.34, 0.36, 0.30), brows=True, s=0.0), m2=dict(preset="man3", robe=(0.44, 0.38, 0.28), s=0.0),
        boyd=dict(preset="boy", robe=(0.50, 0.20, 0.24), hair=(0.42, 0.20, 0.09), s=0.0), gia=dict(preset="giant", robe=(0.36, 0.22, 0.44), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        **{n: dict(kind="sheep", vis=0.0) for n in FLOCK},
        olvA=dict(kind="olive", vis=0.0), house=dict(kind="openhouse", vis=0.0, args=dict(w=3.1, d=2.15, h=1.78, hole=False)), tab=dict(kind="plaintable", vis=0.0, args=dict(L=1.9, w=0.56, h=0.44)), fenA=dict(kind="fence", vis=0.0, args=dict(length=3.4, posts=9)),
        posse=dict(kind="posse", vis=0.0, args=dict(slope=0.26)), jenny=dict(kind="jenny", vis=0.0), legs=dict(kind="riderlegs", hold="jenny.robe", vis=0.0, args=dict(robe=(0.26, 0.46, 0.52))), ass=dict(kind="packass", vis=0.0), asb=dict(kind="packass", vis=0.0),
        buns=dict(kind="bunheap", vis=0.0), figs=dict(kind="figheap", vis=0.0), figs2=dict(kind="figheap", vis=0.0, args=dict(stacks=((-0.17, 0.0, 9), (0.0, 0.05, 12), (0.17, 0.0, 10), (-0.09, -0.15, 7), (0.09, -0.15, 6)))),
        **{f"leg{i}": dict(kind="meatbit", vis=0.0) for i in range(1, 6)}, drum=dict(kind="meatbit", vis=0.0), swordD=dict(kind="bronzesword", vis=0.0), bowl=dict(kind="openbasket", vis=0.0), cake=dict(kind="figheap", vis=0.0, args=dict(stacks=((0.0, 0.0, 2),))), loafD=dict(kind="loaf", vis=0.0), crown=dict(kind="crown", vis=0.0),
        sp1=dict(kind="spear", vis=0.0), sp2=dict(kind="spear", vis=0.0), slingB=dict(kind="sling", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), roomL=dict(kind="glow", x=-0.60, y=-0.9, z=1.35, vis=0.0, args=dict(power=20.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=12.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # four hundred angry men; and she went out to meet them, with lunch
        *place("0", "out", "david", things=("posse", "swordD")), *men("0", 0.9, 1.0), *who("0", "david", 0.0, 0.25, 0.0, armR=(-1.5, 0.35), armL="hips", sad=0.2), *held("0", "swordD", "david.R", 0.0, -0.03, 0.0, 1.0), ("0.05", "david", dict(y=-0.35), 3.8), ("0.05", "posse", dict(y=0.35), 3.8),
        *place("m:out-0.12", "road", "abi", things=("jenny", "legs", "ass")), *thing("m:out-0.12", "olvA", 1.25, 2.2, 0.0, 1.3), *jen("m:out-0.12", 0.05, -0.10, 0.75), *ride("m:out-0.12", joy=0.3), *thing("m:out-0.12", "ass", -0.92, 1.05, 0.75, 0.95), ("m:out-0.08", "jenny", dict(x=0.42, y=-0.48), 2.2), ("m:out-0.08", "ass", dict(x=-0.55, y=0.67), 2.2), *[(f"m:out+{0.25 * i:.2f}", "ass", dict(z=0.03 if i % 2 == 0 else 0.0), 0.24) for i in range(9)],
        *place("m:lunch-0.12", "road", things=("ass",)), *thing("m:lunch-0.12", "olvA", -1.3, 2.4, 0.0, 1.3), *thing("m:lunch-0.12", "ass", 0.0, 0.0, 0.62, 1.0), *hop("m:lunch+0.0", "ass", 2, 0.05, 0.14),
        # her name was Abigail
        *place("b1-0.10", "home", "abi", things=("roomL",)), *home("b1-0.10"), *thing("b1-0.10", "tab", vis=0.0, x=0.0, y=0.0), *abi("b1-0.10", 0.0, -0.30, 0.0, joy=0.5), ("b1+0.6", "abi", dict(joy=1.0, armR=(-2.4, 0.35)), 0.3), ("b1+1.4", "abi", dict(armR=(-0.4, 0.2)), 0.35),
        *place("m:nab-0.12", "farm", "nabal", things=FLOCK), *thing("m:nab-0.12", "fenA", 0.0, 2.1, 0.0, 1.0), *who("m:nab-0.12", "nabal", -0.50, -0.45, 0.25, arms="hips", proud=0.8), *[k for i, n in enumerate(FLOCK) for k in thing("m:nab-0.12", n, (0.30, 0.82, -0.05, 0.52, 1.02, -0.75, 0.10, 0.72)[i], (0.10, 0.25, 0.75, 0.85, 0.95, 1.10, 1.45, 1.55)[i], (0.3, -0.3, 0.2, -0.3, 0.2, 0.3, -0.2, 0.2)[i], 0.62)], *[k for i, n in enumerate(FLOCK) for k in hop(f"m:sheep+{0.07 * i:.2f}", n, 3, 0.05, 0.14)],
        *place("m:kept-0.12", "farm", "m1", "m2", things=FLOCK + ("sp1", "sp2")), *thing("m:kept-0.12", "fenA", 0.0, 2.1, 0.0, 1.0), *[k for i, n in enumerate(FLOCK) for k in thing("m:kept-0.12", n, (-0.22, 0.24, -0.48, 0.02, 0.50, -0.25, 0.30, 0.02)[i], (0.10, 0.15, 0.62, 0.72, 0.66, 1.18, 1.22, 1.62)[i], (0.3, -0.3, 0.2, -0.3, 0.2, 0.3, -0.2, 0.2)[i], 0.60)], *who("m:kept-0.12", "m1", -0.80, -0.20, 0.20, armR=(-1.0, 0.25)), *who("m:kept-0.12", "m2", 0.80, -0.20, -0.20, armL=(-1.0, 0.25)), *held("m:kept-0.12", "sp1", "m1.R", 0.0, -0.03, 0.0, 0.9), *held("m:kept-0.12", "sp2", "m2.L", 0.0, -0.03, 0.0, 0.9), ("m:kept+0.6", "m1", dict(head=(0, 0, -0.7)), 0.4), ("m:kept+0.9", "m2", dict(head=(0, 0, 0.7)), 0.4), ("m:kept+1.8", "m1", dict(head=(0.1, 0, 0.6)), 0.4),
        # who's David?
        *place("b2-0.10", "home", "nabal", "m1", things=("roomL", "bowl", "buns", "drum")), *home("b2-0.10"), *thing("b2-0.10", "tab", 0.45, 0.35), *thing("b2-0.10", "buns", 0.70, 0.35, 0.0, 0.80, 0.445), *who("b2-0.10", "nabal", 0.48, -0.32, -PI2 + 0.50, proud=0.5, armL=(-1.5, 0.15)), *held("b2-0.10", "drum", "nabal.L", 0.0, -0.04, 0.05, 1.3), *who("b2-0.10", "m1", -0.62, -0.32, PI2 - 0.45, arms=(-1.2, 0.05)), *held("b2-0.10", "bowl", "m1.L", 0.12, -0.10, 0.0, 0.8), *nod("b2+0.5", "m1", 3),
        *place("m:nabal-0.12", "home", "nabal", things=("roomL", "buns", "drum")), *home("m:nabal-0.12"), *thing("m:nabal-0.12", "tab", 0.0, 0.35), *thing("m:nabal-0.12", "buns", 0.42, 0.35, 0.0, 0.80, 0.445), *who("m:nabal-0.12", "nabal", 0.0, -0.32, -0.25, armR=(-1.9, -0.25)), *held("m:nabal-0.12", "drum", "nabal.R", 0.0, -0.04, 0.05, 1.3), ("m:nabal+0.7", "nabal", dict(armR=(-1.1, 0.65), head=(0, 0.2, 0.2)), 0.25), ("m:who-0.05", "nabal", dict(arms=(-1.05, 0.85), head=(-0.08, 0.28, 0.1), joy=1.0, z=0.03), 0.2), *[(f"m:who+{0.35 + 0.13 * i:.2f}", "nabal", dict(z=0.05 if i % 2 == 0 else 0.0), 0.12) for i in range(8)],
        # get your swords
        *place("b3-0.10", "out", "david", things=("posse", "swordD")), *men("b3-0.10", 0.55), *who("b3-0.10", "david", 0.0, -0.40, 0.0, sad=0.4), *held("b3-0.10", "swordD", "david.R", 0.0, -0.03, 0.0, 1.0), ("b3-0.10", "swordD", dict(s=0.0), 0.04), ("m:get-0.12", "swordD", dict(s=1.05), 0.10), ("m:get-0.10", "david", dict(armR=(-2.75, 0.25), sad=0.2), 0.22), ("m:get+0.15", "posse", dict(look=1.0), 0.15),
        # she ran to the kitchen
        *place("b4-0.10", "home", "abi", things=("roomL",)), *home("b4-0.10"), *abi("b4-0.10", -1.05, -0.55, PI2 - 0.2), *run("b4+0.0", "abi", -1.05, -0.55, 0.0, -0.42, 1.4), ("b4+1.6", "abi", dict(face=0.0, z=0.0, arms=(-1.5, 0.8)), 0.25), ("b4+2.2", "abi", dict(head=(0, 0, 0.5)), 0.25), ("b4+2.6", "abi", dict(head=(0, 0, -0.5)), 0.25),
        *place("m:two-0.12", "home", "abi", things=("roomL", "buns", "figs", "figs2", "leg1", "leg2", "leg3", "leg4", "leg5")), *home("m:two-0.12"), *thing("m:two-0.12", "tab", 0.0, -0.30), *abi("m:two-0.12", 0.0, 0.18, 0.0, joy=0.4, arms=(-1.3, 0.5)), *[(f"m:two-0.10", n, dict(s=0.0), 0.04) for n in ("figs", "figs2", "leg1", "leg2", "leg3", "leg4", "leg5")], *thing("m:two-0.12", "buns", -0.48, -0.30, 0.0, 0.1, 0.445), ("m:two+0.0", "buns", dict(s=1.0), 0.25), *hop("m:two+0.28", "buns", 1, 0.05, 0.10, 0.445),
        *[k for i in range(1, 6) for k in ((f"m:five+{0.09 * i - 0.1:.2f}", f"leg{i}", dict(vis=1.0, x=-0.18 + 0.12 * i - 0.10, y=-0.47, z=0.53, s=0.2), 0.04), (f"m:five+{0.09 * i - 0.06:.2f}", f"leg{i}", dict(s=1.15), 0.14))], ("m:fig-0.10", "figs", dict(vis=1.0, x=0.42, y=-0.33, z=0.445, s=0.1), 0.04), ("m:fig-0.05", "figs", dict(s=1.0), 0.2), ("m:fig+0.35", "figs2", dict(vis=1.0, x=0.72, y=-0.20, z=0.445, s=0.1), 0.04), ("m:fig+0.40", "figs2", dict(s=1.05), 0.2), ("m:fig+0.7", "abi", dict(arms=(-2.5, 0.45), joy=1.0), 0.25), *hop("m:fig+0.75", "abi", 3, 0.07, 0.13),
        *place("m:pack-0.12", "road", "abi", things=("ass", "asb", "cake")), *thing("m:pack-0.12", "olvA", 1.3, 2.3, 0.0, 1.3), *thing("m:pack-0.12", "ass", 0.42, -0.05, -0.75, 0.95), *thing("m:pack-0.12", "asb", 0.55, 1.35, -0.75, 0.95), *abi("m:pack-0.12", -0.50, -0.25, PI2 - 0.25, arms=(-1.9, 0.0)), *held("m:pack-0.12", "cake", "abi.L", 0.16, -0.05, 0.02, 1.1), *[(f"m:pack+{0.30 * i + 0.1:.2f}", "abi", dict(z=0.06 if i % 2 == 0 else 0.0), 0.15) for i in range(6)],
        # straight at them
        *place("m:rode-0.12", "out", "abi", things=("posse", "jenny", "legs")), *men("m:rode-0.12", 2.0, 1.0), *jen("m:rode-0.12", 0.0, -1.15, PI), *ride("m:rode-0.12"), ("m:rode-0.08", "jenny", dict(y=-0.45), 2.2), ("m:rode-0.08", "posse", dict(y=1.45), 2.2),
        # on her knees
        *place("b5-0.10", "out", "abi", "david", things=("posse", "swordD")), *men("b5-0.10", 0.95), *who("b5-0.10", "david", 0.52, -0.25, -PI2 + 0.40, armR=(-1.5, 0.25), armL="hips", sad=0.2), *held("b5-0.10", "swordD", "david.R", 0.0, -0.03, 0.0, 1.0), *abi("b5-0.10", -0.52, -0.45, PI2 - 0.40), ("b5+0.25", "abi", dict(kneel=0.90, head=(0.15, 0, 0)), 0.6), ("m:front+0.2", "david", dict(head=(0.2, 0, 0)), 0.4),
        *place("m:blame-0.12", "out", "abi", things=("posse",)), *men("m:blame-0.12", 1.35), *abi("m:blame-0.12", 0.0, -0.45, 0.45, kneel=0.90, head=(-0.25, 0, 0.1), arms=(-1.3, -0.40)), ("m:but-0.1", "abi", dict(arms=(-1.2, 0.45), sad=0.4), 0.3), *shake("m:but+0.1", "abi", 5, 0.22, 0.15),
        *place("m:king-0.55", "out", "david", things=("posse", "crown", "gleam", "swordD")), *men("m:king-0.55", 0.95), *who("m:king-0.55", "david", 0.0, -0.45, -0.30, armR=(-0.6, 0.2)), *held("m:king-0.55", "swordD", "david.R", 0.0, -0.03, 0.0, 1.0), *thing("m:king-0.55", "crown", 0.0, -0.45, 0.0, 0.92, 2.1), *thing("m:king-0.55", "gleam", 0.0, -0.45, 0.0, 0.8, 1.5, lit=0.6), ("m:king-0.45", "crown", dict(z=1.30), 0.6), ("m:king+0.1", "david", dict(head=(-0.15, 0, 0)), 0.3),
        *place("m:carry-0.12", "out", "abi", "david", things=("posse", "swordD")), *men("m:carry-0.12", 0.95), *who("m:carry-0.12", "david", 0.52, -0.25, -PI2 + 0.40, armR=(-1.5, 0.25), head=(0.2, 0, 0)), *held("m:carry-0.12", "swordD", "david.R", 0.0, -0.03, 0.0, 1.0), *abi("m:carry-0.12", -0.52, -0.45, PI2 - 0.40, kneel=0.90, armL=(-1.7, 0.05), head=(-0.2, 0, 0)), *shake("m:carry+0.5", "abi", 4, 0.20, 0.15),
        # and David stopped
        *place("b6-0.10", "out", "david", things=("posse", "swordD")), *men("b6-0.10", 0.95), *who("b6-0.10", "david", 0.0, -0.45, -0.20, armR=(-1.9, 0.30), sad=0.3), *held("b6-0.10", "swordD", "david.R", 0.0, -0.03, 0.0, 1.0), ("b6+0.6", "david", dict(armR=(-0.35, 0.25), head=(0.2, 0, 0.3)), 0.7), ("m:god-0.1", "david", dict(head=(0, 0, -0.2), sad=0.0), 0.4), ("m:god+0.4", "david", dict(armL=(-1.2, 0.35), joy=0.3), 0.4), ("m:kept2-0.1", "swordD", dict(hold=None, x=0.30, y=-0.64, z=0.44, s=1.0), 0.04), ("m:kept2-0.06", "swordD", dict(x=0.40, z=0.05, ry=-1.50, y=-1.04), 0.30), ("m:kept2+0.2", "david", dict(head=(0.25, 0, 0.15), armL=(-1.6, -0.45)), 0.4), *shake("m:kept2+0.7", "david", 5, 0.18, 0.16),
        # he took the bread, and they turned round
        *place("b7-0.10", "out", "david", "abi", things=("posse", "loafD")), *men("b7-0.10", 1.05), *who("b7-0.10", "david", 0.48, -0.35, -PI2 + 0.45, armR=(-1.2, 0.0), joy=0.4), *abi("b7-0.10", -0.48, -0.40, PI2 - 0.45, joy=0.6, armL=(-1.3, 0.0)), *held("b7-0.10", "loafD", "abi.L", 0.03, -0.10, 0.0, 1.3), ("b7+0.55", "loafD", dict(hold="david.R", x=-0.02, y=-0.08, z=0.02), 0.04), ("b7+0.60", "abi", dict(armL=(-0.4, 0.2)), 0.35), ("b7+0.62", "david", dict(armR=(-1.5, 0.05), joy=0.8), 0.3),
        *place("m:turned-0.12", "out", "abi", things=("posse",)), *men("m:turned-0.12", 0.75, 0.3), *abi("m:turned-0.12", 0.0, -0.75, PI - 0.25, arms="hips"), ("m:turned+0.05", "posse", dict(sad=1.0), 1.0), ("m:turned+0.9", "posse", dict(look=1.0), 0.3), ("m:turned+1.0", "posse", dict(y=1.5), 1.4), ("m:turned+1.5", "abi", dict(face=0.15, joy=1.0), 0.35),
        # the same David
        *place("b8-0.10", "road", "boyd", "gia", things=("slingB",)), *thing("b8-0.10", "olvA", -1.35, 2.3, 0.0, 1.3), *who("b8-0.10", "gia", -0.42, 0.55, -PI2, s=1.15, lie=1.0, z=0.24, eyes=1.0), *who("b8-0.10", "boyd", -0.10, -0.45, 0.10, s=0.74, joy=1.0, armR=(-2.5, 0.35), armL="hips"), *held("b8-0.10", "slingB", "boyd.R", 0.0, -0.03, 0.0, 0.9),
        *place("m:she-0.12", "out", "abi", things=("figs", "cake")), *abi("m:she-0.12", 0.0, -0.10, 0.0, joy=0.4, armR=(-1.5, 0.15), armL="hips"), *thing("m:she-0.12", "figs", 0.52, -0.45, 0.0, 1.35), *held("m:she-0.12", "cake", "abi.R", 0.0, -0.05, 0.04, 1.25), ("m:cakes-0.1", "abi", dict(armR=(-2.1, 0.60), joy=1.0, head=(0, 0.15, 0)), 0.25),
        # who stopped you once?
        *place("b9-0.10", "road", "pip", things=("figs",)), *thing("b9-0.10", "olvA", -1.35, 2.3, 0.0, 1.3), *thing("b9-0.10", "figs", 0.42, -0.35, 0.0, 1.2), *pip("b9-0.10", -0.22, -0.40, PI2 - 0.5, s=0.74), ("m:once-0.3", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:glad+0.0", "pip", 3, 0.06, 0.13),
    ],
    shots=[
        ("m:out-0.12", (0.0, 0.4, 0.94), -90, 5, 5.4, 45, 0.14),
        ("m:lunch-0.12", (-0.02, 0.1, 0.90), -90, 6, 5.4, 45, 0.08),
        ("b1-0.10", (0.0, 0.0, 0.78), -90, 8, 3.7, 45, 0.08),
        ("m:nab-0.12", (0.0, -0.1, 0.94), -90, 3, 3.1, 45, 0.06),
        ("m:kept-0.12", (0.04, 0.3, 0.72), -90, 9, 5.7, 45, 0.10),
        ("b2-0.10", (0.0, 0.3, 0.74), -90, 9, 6.0, 45, 0.08),
        ("m:nabal-0.12", (0.0, 0.0, 0.84), -90, 5, 4.9, 45, 0.06),
        ("b3-0.10", (0.02, -0.1, 0.96), -90, 3, 3.3, 45, 0.08),
        ("b4-0.10", (0.0, 0.1, 1.04), -90, 4, 4.6, 45, 0.10),
        ("m:two-0.12", (0.0, 0.0, 0.84), -90, 5, 4.9, 45, 0.06),
        ("m:pack-0.12", (0.05, -0.1, 0.84), -90, 9, 4.4, 45, 0.12),
        ("m:rode-0.12", (0.05, 0.2, 0.82), -90, 6, 5.2, 45, 0.06),
        ("b5-0.10", (0.0, 0.6, 1.02), -90, 9, 6.4, 45, 0.10),
        ("m:blame-0.12", (0.0, 0.0, 0.80), -90, 5, 5.0, 45, 0.10),
        ("m:king-0.55", (0.0, -0.2, 0.66), -90, 4, 3.0, 45, 0.08),
        ("m:carry-0.12", (0.0, -0.2, 1.06), -90, 3, 3.3, 45, 0.06),
        ("b6-0.10", (0.0, 0.0, 0.80), -90, 5, 5.0, 45, 0.06),
        ("b7-0.10", (0.0, -0.2, 0.88), -90, 4, 3.9, 45, 0.10),
        ("m:turned-0.12", (0.0, 0.0, 0.82), -90, 5, 4.8, 45, 0.06),
        ("b8-0.10", (0.0, 0.4, 0.92), -90, 7, 5.6, 45, 0.10),
        ("m:she-0.12", (0.05, 0.0, 0.66), -90, 7, 4.4, 45, 0.06),
        ("b9-0.10", (0.10, -0.1, 0.80), -90, 5, 3.8, 45, 0.08),
        (None, (0.06, -0.1, 0.52), -90, 9, 3.5, 45, 0.08),
    ],
    sfx=[("0.1", "crowd_walk.wav", 0.10), ("m:lunch-0.05", "boing.wav", 0.08), ("m:who+0.3", "crowd_shout.wav", 0.03), ("m:get-0.1", "clink.wav", 0.12), ("m:get+0.2", "crowd_shout.wav", 0.08), ("m:two+0.0", "puff.wav", 0.07), ("m:five+0.0", "clonk.wav", 0.05), ("m:fig-0.05", "boing.wav", 0.07), ("m:rode+0.0", "crowd_walk.wav", 0.08), ("m:king-0.45", "sparkle.wav", 0.10), ("m:kept2+0.25", "clonk_big.wav", 0.08), ("m:turned+0.9", "crowd_walk.wav", 0.07), ("m:cakes+0.0", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

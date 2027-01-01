"""Little Lamb Stories EP108: before the rooster crows (Luke 22). Family-friendly: a fire, a rooster, one look, and a way back."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("house", "lampR", "lampS"), yard=("h1", "h2", "fireC", "warm"), out=("oli", "olj"), gateS=("cg",))
WHO = ("jesus", "peter", "g1", "g2", "girl", "m1", "m2", "bro1", "bro2", "pip")
THINGS = ("roo", "wall", "tL", "tR", "torA", "sunP", "starsB")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    if st.state["roo"]["vis"] > 0.5:
        P.rooster_pose(st.A["roo"]["root"], st.state["roo"]["look"], t)
    for n, sd in (("tL", -1), ("tR", 1)):
        P.tear_pose(st, t, n, "peter", sd, st.T("m:cried") - 0.2 + (0.5 if sd > 0 else 0.0))
    if st.state["fireC"]["vis"] > 0.5:
        for i, o in enumerate(x for x in st.family(st.A["fireC"]["root"]) if x.type == "MESH" and "_t" in x.name):
            if "z0" not in o:
                o["z0"] = o.scale.z
            o.scale.z = o["z0"] * (1.0 + 0.16 * math.sin(9.0 * t + 2.1 * i))
            o.rotation_euler.y = 0.10 * math.sin(6.0 * t + 1.7 * i)


def dark(t, lit=2.2):
    return thing(t, "starsB", 0.0, 3.6) + [(t, "fill", dict(lit=lit), 0.04)]


def room(t):
    return thing(t, "house", 0.0, 0.70) + thing(t, "lampR", -0.90, 1.10, 0.0, 1.0, 0.95) + thing(t, "lampS", 0.90, 1.10, 0.0, 1.0, 0.95) + [(t, "fill", dict(lit=1.0), 0.04)]


def yard(t, fy=-0.10):
    return dark(t) + thing(t, "h1", -1.15, 2.5, 0.20, 1.35) + thing(t, "h2", 1.25, 2.6, -0.25, 1.35) + thing(t, "fireC", 0.10, fy, 0.0, 0.9) + [(t, "warm", dict(vis=1.0, x=0.10, y=fy - 0.05, z=0.70, lit=1.0), 0.04)]


def peter(t, x, y, face, **ch):
    return who(t, "peter", x, y, face, **ch)


def jesus(t, x, y, face, **ch):
    return who(t, "jesus", x, y, face, **ch)


def both(t, **ch):
    return room(t) + jesus(t, -0.42, 0.05, PI2 - 0.45) + peter(t, 0.44, 0.05, -PI2 + 0.45, **ch)


def circle(t, **ch):
    """Around the fire: Peter on the right, the others left and behind."""
    return yard(t) + peter(t, 0.72, 0.18, -PI2 + 0.75, kneel=0.62, arms=(-1.15, 0.05), **ch) + who(t, "m1", -0.58, 0.22, PI2 - 0.75, kneel=0.62, arms=(-1.15, 0.05)) + who(t, "m2", 0.06, 0.80, 0.0, s=0.88)


EP = dict(
    slug="rooster", title="BEFORE THE ROOSTER CROWS", ref="Luke 22",
    verse=["\u201cBut I have prayed for thee,", "that thy faith fail not.\u201d"],
    verse_ref="LUKE 22:32 (KJV)",
    vo=dict(
        text=("\"I'm ready to die with you,\" he said. And that same night, he said, \"I don't even know him.\"\n"
              "Peter was Jesus' friend. And Jesus told him, \"Before the rooster crows, you'll say it three times. You'll say that you don't know me.\"\n"
              "And that night, they took Jesus away. And Peter followed him. But far behind.\n"
              "And he sat down by a fire. And a girl looked at him. \"He was with Jesus, too!\" \"I don't know him,\" said Peter. That's one.\n"
              "\"You're one of them!\" \"I am not!\" Two.\n"
              "\"I'm sure of it! He was with him!\" \"I don't know what you're talking about!\" And he wasn't even finished...\n"
              "And Jesus turned around. And he looked at Peter. And Peter went outside. And he cried, and cried.\n"
              "But do you know what Jesus told him, before all of this? \"I prayed for you. And when you come back... help your brothers.\"\n"
              "When you come back. He knew that he'd fall. And he knew that he'd get up again.\n"
              "What did you say, that you wish you could take back?"),
        beats=["\"I'm ready to die", "Peter was Jesus' friend.", "And that night, they", "And he sat down", "\"You're one of them!\"", "\"I'm sure of it!", "And Jesus turned around.", "But do you know", "When you come back.", "What did you say,"],
        marks={"die": "to die with you", "same": "And that same night", "dont1": "\"I don't even", "told": "And Jesus told him", "before": "\"Before the rooster", "three": "you'll say it three", "say": "You'll say that", "follow": "And Peter followed", "far": "But far", "sat": "sat down by", "girl": "And a girl", "too": "\"He was with", "dont2": "\"I don't know him,\"", "one": "That's one", "not": "\"I am not", "two": "Two.", "him": "He was with him", "what": "\"I don't know what", "fin": "And he wasn't", "looked": "And he looked at Peter", "outside": "And Peter went", "cried": "And he cried", "pray": "\"I prayed", "come": "And when you come", "help": "help your", "back": "When you come back. He", "fall": "He knew", "up": "And he knew that", "wish": "you wish"},
        hold=3.6),
    music=dict(sad="b2", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:same-0.12", "night", 0.04), ("b1-0.10", "story", 0.04), ("m:before-0.12", "night", 0.04), ("m:three-0.12", "story", 0.04), ("b2-0.10", "night", 0.04), ("b7-0.10", "story", 0.04), ("m:fall-0.12", "night", 0.04), ("m:up-0.12", "firstlight", 0.04), ("m:up+0.6", "morning", 1.4)],
    labels=[("m:one", "b4-0.25", "ONE"), ("m:two", "b5-0.20", "TWO")],
    clip_ok=[(n, "*") for n in THINGS + ("house", "lampR", "lampS", "h1", "h2", "fireC", "warm", "oli", "olj", "cg")] + [("jesus", "peter")],
    touch=[("jesus", "peter"), ("jesus", "g1"), ("jesus", "g2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), g1=dict(preset="soldier", s=0.0), g2=dict(preset="soldier", s=0.0),
        girl=dict(preset="woman3", robe=(0.36, 0.48, 0.52), brows=True, s=0.0), m1=dict(preset="man1", robe=(0.48, 0.36, 0.28), brows=True, s=0.0), m2=dict(preset="man2", robe=(0.42, 0.40, 0.52), brows=True, s=0.0), bro1=dict(preset="man4", robe=(0.36, 0.50, 0.40), brows=True, s=0.0), bro2=dict(preset="man1", robe=(0.60, 0.42, 0.26), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        house=dict(kind="openhouse", vis=0.0, args=dict(w=3.7, d=2.2, h=1.90, hole=False)), lampR=dict(kind="torch", vis=0.0, args=dict(power=8.0)), lampS=dict(kind="torch", vis=0.0, args=dict(power=8.0)), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), cg=dict(kind="citygate", vis=0.0), oli=dict(kind="olive", vis=0.0), olj=dict(kind="olive", vis=0.0),
        fireC=dict(kind="fire", vis=0.0, args=dict(spots=((0, 0, 0.42), (-0.12, 0.05, 0.30), (0.12, 0.04, 0.32)))), warm=dict(kind="glow", vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.4)), roo=dict(kind="rooster", vis=0.0), wall=dict(kind="lowwall", vis=0.0),
        tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), torA=dict(kind="torch", vis=0.0, args=dict(power=9.0)), sunP=dict(kind="sunball", vis=0.0), starsB=dict(kind="stars", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # I'm ready to die with you / I don't even know him
        *place("0", "room", "jesus", "peter"), *both("0", armR=(-1.0, 0.2)), ("0.3", "peter", dict(armR=(-1.75, -0.45), lean=-0.06), 0.3), ("m:die+0.2", "peter", dict(armL=(-1.5, 0.35)), 0.3),
        *place("m:same-0.12", "yard", "peter", "m1", "m2"), *circle("m:same-0.12"), ("m:dont1-0.1", "peter", dict(armL=(-1.4, 0.65), armR=(-1.4, 0.65), face=-0.3), 0.3), *shake("m:dont1+0.2", "peter", 5, 0.24, 0.13),
        # Jesus told him
        *place("b1-0.10", "room", "jesus", "peter"), *both("b1-0.10", joy=0.6), ("b1+0.3", "jesus", dict(armL=(-1.35, 0.05)), 0.4), ("m:told-0.1", "jesus", dict(armL=(-0.6, 0.3), sad=0.5), 0.35), ("m:told+0.4", "peter", dict(joy=0.0), 0.3),
        *place("m:before-0.12", "out", things=("roo", "wall", "starsB")), *dark("m:before-0.12", 2.0), *thing("m:before-0.12", "wall", 0.0, 0.20, PI2, 1.0), *thing("m:before-0.12", "roo", 0.0, 0.20, 0.7, 1.15, 0.68), ("m:before-0.12", "roo", dict(look=0.0), 0.04), *thing("m:before-0.12", "oli", -1.25, 2.4, 0.0, 1.2), *thing("m:before-0.12", "olj", 1.45, 2.7, 0.8, 1.2), ("m:before+0.9", "roo", dict(rz=0.2), 0.3),
        *place("m:three-0.12", "room", "jesus", "peter"), *both("m:three-0.12", sad=0.6), ("m:three+0.1", "jesus", dict(armR=(-2.2, 0.10), sad=0.5), 0.35), ("m:say-0.1", "jesus", dict(armR=(-0.6, 0.3)), 0.35), *shake("m:say+0.2", "peter", 5, 0.24, 0.14), ("m:say+0.0", "peter", dict(arms=(-1.3, 0.6)), 0.3),
        # they took Jesus away; Peter followed, far behind
        *place("b2-0.10", "out", "jesus", "g1", "g2", things=("torA", "starsB")), *dark("b2-0.10"), *thing("b2-0.10", "oli", -1.25, 2.2, 0.0, 1.3), *thing("b2-0.10", "olj", 1.45, 2.7, 0.8, 1.3), *jesus("b2-0.10", -0.10, 0.0, PI2 - 0.35, arms=(-1.25, -0.30), walk=0.4, sad=0.4), *who("b2-0.10", "g1", 0.62, 0.05, PI2 - 0.35, walk=1.0, armR=(-1.5, 0.1)), *who("b2-0.10", "g2", -0.82, 0.05, PI2 - 0.35, walk=1.0), *held("b2-0.10", "torA", "g1.R", 0.0, -0.03, 0.0, 0.9), ("b2+0.0", "oli", dict(x=-2.4), 2.8), ("b2+0.0", "olj", dict(x=0.45), 2.8),
        *place("m:follow-0.12", "out", "peter", "jesus", "g1", "g2", things=("torA", "starsB")), *dark("m:follow-0.12"), *thing("m:follow-0.12", "oli", -0.95, -0.10, 0.0, 1.5), *thing("m:follow-0.12", "olj", 1.55, 2.9, 0.8, 1.2), *peter("m:follow-0.12", -0.70, 0.35, PI2 - 0.55, lean=-0.10, arms=(-1.0, -0.2)), ("m:follow+0.2", "peter", dict(x=-0.28), 0.7), ("m:far-0.05", "peter", dict(head=(0.0, 0.0, 0.7)), 0.25), *jesus("m:follow-0.12", 0.55, 2.9, PI2, s=0.62), *who("m:follow-0.12", "g1", 0.98, 2.9, PI2, s=0.62, armR=(-1.5, 0.1)), *who("m:follow-0.12", "g2", 0.12, 2.9, PI2, s=0.62), *held("m:follow-0.12", "torA", "g1.R", 0.0, -0.03, 0.0, 0.9), *[("m:follow+0.0", k, dict(x=x), 2.9) for k, x in (("jesus", 0.95), ("g1", 1.38), ("g2", 0.52))],
        # by the fire
        *place("b3-0.10", "yard", "peter", "m1", "m2"), *circle("b3-0.10"), ("b3-0.10", "peter", dict(x=1.15, kneel=0.0), 0.04), ("b3+0.0", "peter", dict(x=0.72), 0.7), ("m:sat-0.05", "peter", dict(kneel=0.62), 0.4),
        *place("m:girl-0.12", "yard", "peter", "girl"), *yard("m:girl-0.12"), *peter("m:girl-0.12", 0.62, 0.20, -PI2 + 0.75, kneel=0.62, arms=(-1.15, 0.05)), *who("m:girl-0.12", "girl", -0.62, 0.35, PI2 - 0.45, lean=0.0), ("m:girl+0.4", "girl", dict(lean=-0.16, x=-0.45), 0.4), ("m:too-0.05", "girl", dict(lean=-0.05, armL=(-1.55, 0.05)), 0.22), ("m:too+0.4", "peter", dict(head=(0.0, 0.0, 0.5)), 0.2),
        *place("m:dont2-0.12", "yard", "peter"), *yard("m:dont2-0.12"), *peter("m:dont2-0.12", 0.0, 0.40, 0.0, kneel=0.45, arms=(-1.4, 0.65), sad=0.5), *shake("m:dont2+0.1", "peter", 6, 0.26, 0.13), ("m:one-0.1", "peter", dict(arms=(-1.0, -0.1), head=(0.22, 0, 0)), 0.3),
        # two
        *place("b4-0.10", "yard", "peter", "m1"), *yard("b4-0.10"), *peter("b4-0.10", 0.55, 0.30, -PI2 + 0.55, kneel=0.45), *who("b4-0.10", "m1", -0.52, 0.30, PI2 - 0.55), ("b4+0.0", "m1", dict(armL=(-1.6, 0.05), lean=-0.10), 0.2), ("m:not-0.05", "peter", dict(kneel=0.0, arms=(-1.5, 0.6), sad=-0.8), 0.2), *shake("m:not+0.1", "peter", 5, 0.26, 0.12), ("m:two-0.05", "peter", dict(arms=(-0.6, 0.15), sad=0.6, head=(0.15, 0, 0)), 0.3),
        # I don't know what you're talking about!
        *place("b5-0.10", "yard", "peter", "m1", "m2", "girl"), *yard("b5-0.10", -0.25), *peter("b5-0.10", 0.0, 0.30, 0.0, sad=0.4), *who("b5-0.10", "m1", -0.74, 0.35, PI2 - 0.5), *who("b5-0.10", "m2", 0.74, 0.35, -PI2 + 0.5), *who("b5-0.10", "girl", -0.42, 1.00, 0.4, s=0.86), ("b5+0.0", "m2", dict(armR=(-1.55, 0.05), lean=-0.08), 0.2), ("m:him-0.05", "m1", dict(armL=(-1.55, 0.05), lean=-0.08), 0.2), ("m:him+0.1", "peter", dict(head=(0, 0, 0.6)), 0.2),
        *place("m:what-0.12", "yard", "peter"), *yard("m:what-0.12", -0.35), *peter("m:what-0.12", 0.0, 0.35, 0.0, sad=-1.0, arms=(-1.7, 0.8)), *shake("m:what+0.1", "peter", 9, 0.26, 0.13), *[(f"m:what+{0.15 + 0.4 * i:.2f}", "peter", dict(arms=(-2.0 if i % 2 else -1.5, 0.8)), 0.25) for i in range(6)],
        *place("m:fin+1.45", "out", things=("roo", "wall", "starsB")), *dark("m:fin+1.45", 2.0), *thing("m:fin+1.45", "wall", 0.0, 0.20, PI2, 1.0), *thing("m:fin+1.45", "roo", 0.0, 0.20, 0.7, 1.15, 0.68), ("m:fin+1.45", "roo", dict(look=0.0), 0.04), ("m:fin+1.50", "roo", dict(look=1.0), 0.14), ("m:fin+2.55", "roo", dict(look=0.0), 0.12), *thing("m:fin+1.45", "oli", -1.25, 2.4, 0.0, 1.2), *thing("m:fin+1.45", "olj", 1.45, 2.7, 0.8, 1.2),
        # Jesus turned around, and he looked at Peter
        *place("b6-0.10", "yard", "jesus", "g1", "g2"), *yard("b6-0.10", -0.35), *jesus("b6-0.10", 0.0, 0.30, PI - 0.4, arms=(-1.10, -0.30)), *who("b6-0.10", "g1", -0.68, 0.55, 0.0), *who("b6-0.10", "g2", 0.68, 0.55, 0.0), ("m:looked-1.35", "jesus", dict(face=0.0), 0.7), ("m:looked-0.12", "fireC", dict(vis=0.0), 0.04), ("m:looked-0.1", "jesus", dict(sad=0.45, head=(0.05, 0.10, 0)), 0.5),
        *place("m:outside-0.12", "gateS", "peter", things=("starsB",)), *dark("m:outside-0.12"), *thing("m:outside-0.12", "cg", 0.0, 1.45, 0.0, 1.05), *peter("m:outside-0.12", 0.0, 1.10, 0.0, sad=1.0, head=(0.25, 0, 0)), *run("m:outside+0.0", "peter", 0.0, 1.10, 0.10, -0.10, 1.5, 0.05, 0.18),
        *place("m:cried-0.12", "gateS", "peter", things=("starsB", "tL", "tR")), *dark("m:cried-0.12"), *thing("m:cried-0.12", "cg", 0.0, 1.45, 0.0, 1.05), *peter("m:cried-0.12", 0.0, 0.0, 0.0, sad=1.0, kneel=0.85, arms=(-0.9, -0.30), head=(0.20, 0, 0)), *[(f"m:cried+{0.2 + 0.24 * i:.2f}", "peter", dict(lean=-0.10 if i % 2 else -0.04), 0.2) for i in range(9)],
        # I prayed for you
        *place("b7-0.10", "room", "jesus", "peter"), *both("b7-0.10"), ("b7+0.4", "jesus", dict(armL=(-1.35, 0.05)), 0.4),
        *place("m:pray-0.12", "room", "jesus"), *room("m:pray-0.12"), *jesus("m:pray-0.12", 0.0, 0.0, 0.25, joy=0.4, arms=(-0.6, 0.2)), ("m:pray+0.1", "jesus", dict(arms="pray", head=(0.10, 0, 0)), 0.4), ("m:come-0.1", "jesus", dict(arms=(-0.95, 0.45), head=(0, 0.08, 0), joy=0.8), 0.4),
        *place("m:help-0.12", "room", "jesus", "peter", "bro1", "bro2"), *both("m:help-0.12", sad=0.2), ("m:help-0.12", "jesus", dict(x=-0.60), 0.04), ("m:help-0.12", "peter", dict(x=0.62), 0.04), *who("m:help-0.12", "bro1", -0.21, 0.95, 0.06, s=0.84), *who("m:help-0.12", "bro2", 0.25, 0.95, -0.06, s=0.84), ("m:help+0.0", "jesus", dict(armR=(-1.1, 0.5)), 0.35), ("m:help+0.5", "bro1", dict(joy=0.7), 0.3), ("m:help+0.5", "bro2", dict(joy=0.7), 0.3),
        # when you come back
        *place("b8-0.10", "room", "jesus", "peter"), *both("b8-0.10"), ("b8+0.0", "jesus", dict(armL=(-1.35, 0.05), joy=0.7), 0.4),
        *place("m:fall-0.12", "gateS", "peter", things=("starsB", "tL", "tR")), *dark("m:fall-0.12"), *thing("m:fall-0.12", "cg", 0.0, 1.45, 0.0, 1.05), *peter("m:fall-0.12", 0.0, 0.0, 0.0, sad=1.0, kneel=0.85, arms=(-0.9, -0.30), head=(0.30, 0, 0)),
        *place("m:up-0.12", "gateS", "peter", things=("sunP",)), ("m:up-0.12", "fill", dict(lit=1.0), 0.04), *thing("m:up-0.12", "cg", 0.0, 1.45, 0.0, 1.05), *peter("m:up-0.12", 0.0, 0.0, 0.0, sad=0.5, kneel=0.85, arms=(-0.9, -0.30), head=(0.25, 0, 0)), ("m:up-0.12", "sunP", dict(vis=0.0), 0.04), ("m:up+0.5", "peter", dict(kneel=0.0, sad=0.0, joy=0.6, head=(-0.08, 0, 0), arms=(-0.5, 0.2)), 0.9),
        # what did you say, that you wish you could take back?
        *place("b9-0.10", "yard", "pip", things=("roo", "wall")), *thing("b9-0.10", "h1", -1.15, 2.6, 0.20, 1.35), *thing("b9-0.10", "h2", 1.25, 2.8, -0.25, 1.35), ("b9-0.10", "fireC", dict(vis=0.0), 0.04), ("b9-0.10", "warm", dict(vis=0.0), 0.04), *thing("b9-0.10", "wall", 0.0, 0.75, PI2, 0.9), *thing("b9-0.10", "roo", 0.52, 0.75, -0.4, 1.0, 0.61), ("b9-0.10", "roo", dict(look=0.0), 0.04), *pip("b9-0.10", -0.18, -0.35, PI2 - 0.5, s=0.76, head=(-0.15, 0, 0)), ("b9+0.8", "pip", dict(face=0.05, head=(0, 0, 0)), 0.4), *nod("m:wish-0.05", "pip", 3),
    ],
    shots=[
        ("m:same-0.12", (0.0, 0.0, 0.94), -90, 5, 4.2, 45, 0.08),
        ("b1-0.10", (0.05, 0.1, 0.80), -90, 7, 4.7, 45, 0.08),
        ("m:before-0.12", (0.0, 0.0, 0.94), -90, 5, 4.4, 45, 0.06),
        ("m:three-0.12", (0.0, 0.2, 0.92), -90, 2, 2.6, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.94), -90, 4, 4.0, 45, 0.06),
        ("m:follow-0.12", (-0.08, 0.0, 0.92), -90, 5, 5.0, 45, 0.05),
        ("b3-0.10", (0.05, 0.6, 0.86), -90, 8, 4.6, 45, 0.06),
        ("m:girl-0.12", (0.05, 0.1, 0.80), -90, 8, 5.0, 45, 0.05),
        ("m:dont2-0.12", (0.0, 0.2, 0.84), -90, 6, 4.4, 45, 0.06),
        ("b4-0.10", (0.0, 0.2, 0.80), -90, 4, 3.2, 45, 0.08),
        ("b5-0.10", (0.0, 0.2, 0.88), -90, 5, 4.4, 45, 0.05),
        ("m:what-0.12", (0.0, 0.2, 0.90), -90, 5, 4.9, 45, 0.05),
        ("m:fin+1.45", (0.0, 0.0, 0.96), -90, 3, 3.2, 45, 0.10),
        ("b6-0.10", (0.0, 0.2, 0.98), -90, 2, 2.4, 45, 0.08),
        ("m:looked-0.12", (0.0, 0.3, 0.92), -90, 5, 4.7, 45, 0.08),
        ("m:outside-0.12", (0.0, 0.3, 1.00), -90, 2, 2.7, 45, 0.10),
        ("m:cried-0.12", (0.0, 0.3, 0.92), -90, 6, 4.8, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.62), -90, 5, 2.9, 45, 0.08),
        ("m:pray-0.12", (0.0, 0.0, 0.94), -90, 5, 4.4, 45, 0.05),
        ("m:help-0.12", (0.0, 0.0, 0.98), -90, 3, 2.9, 45, 0.08),
        ("b8-0.10", (0.0, 0.2, 0.94), -90, 5, 4.4, 45, 0.05),
        ("m:fall-0.12", (0.0, 0.0, 0.96), -90, 4, 3.9, 45, 0.05),
        ("m:up-0.12", (0.0, 0.0, 0.60), -90, 6, 3.3, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 0.84), -90, 5, 4.2, 45, 0.08),
        (None, (0.10, 0.2, 0.66), -90, 6, 3.8, 45, 0.08),
    ],
    sfx=[("b2+0.2", "crowd_walk.wav", 0.04), ("b3+0.2", "fire_roar.wav", 0.03), ("m:fin+1.50", "rooster.wav", 0.16), ("m:up+0.6", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

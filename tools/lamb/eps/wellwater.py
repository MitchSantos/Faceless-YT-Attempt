"""Little Lamb Stories EP155: the water from the well of Bethlehem (2 Samuel 23:13-17). Family-friendly: a tiptoe past the camp, nobody fights."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(cave=("view",), road=("rkA", "rkB"), town=("gat", "wl"), camp=("tnA", "tnB", "tnC"), out=())
WHO = ("dav", "m1", "m2", "m3", "sA", "sB", "pip")
THINGS = ("lampF", "gob", "jugM", "bbl", "wlS", "legA", "moonA", "lgt", "beamL", "prA", "spl", "rkS", "gl", "zA", "zB")
place = places(SETS, WHO, THINGS)


def cave(t):
    return thing(t, "view", 0.0, 0.0) + thing(t, "lampF", 0.0, -1.7, 0.0, 1.0, 0.9)


def road(t):
    return thing(t, "rkA", -1.35, 2.0, 0.4, 1.2) + thing(t, "rkB", 1.40, 2.2, 2.0, 1.3)


def men(t, xs=(-0.62, 0.0, 0.62), y=0.0, face=0.0, **ch):
    return [k for n, x in zip(("m1", "m2", "m3"), xs) for k in who(t, n, x, y, face, **ch)]


EP = dict(
    slug="wellwater", title="THE WATER HE DIDN'T DRINK", ref="2 Samuel 23",
    verse=["\u201cOh that one would give me drink", "of the water of the well of Bethlehem,", "which is by the gate!\u201d"],
    verse_ref="2 SAMUEL 23:15 (KJV)",
    vo=dict(
        text=("Three men risked their lives for a cup of water. And he poured it on the ground.\n"
              "David was hiding in a cave. And his enemies had taken his hometown.\n"
              "And he said, \"Oh, I wish I had some water from the well back home. The one by the gate.\"\n"
              "He was only dreaming out loud. But three of his men heard him.\n"
              "And they looked at each other. And they went. Right through the middle of the enemy camp!\n"
              "And they came all the way back. \"Here you go. It's from your well.\"\n"
              "And David looked at that water. And he couldn't drink it.\n"
              "\"You could have died for this,\" he said. \"I can't drink that.\" And he poured it out. As a gift for God.\n"
              "It was the most expensive cup of water in the world. And he never even tasted it.\n"
              "Who did something for you, that you can never pay back?"),
        beats=["Three men risked their", "David was hiding in", "And he said, \"Oh,", "He was only dreaming", "And they looked at", "And they came all", "And David looked at", "\"You could have died", "It was the most", "Who did something for"],
        marks={"cup": "for a cup of water", "pour": "And he poured it on", "enemy": "And his enemies", "wish": "\"Oh, I wish", "one": "The one by the gate", "but": "But three of his men", "went": "And they went", "right": "Right through", "back": "all the way back", "here": "\"Here you go", "well": "It's from your well", "look": "looked at that water", "couldnt": "And he couldn't", "died": "\"You could have died", "cant": "\"I can't drink", "out": "And he poured it out", "gift": "As a gift", "never": "And he never even", "who": "Who did something", "pay": "that you can never"},
        hold=3.6),
    music=dict(sad="b6", resolve="m:out"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("m:right-0.12", "night", 0.04), ("b5-0.10", "firstlight", 0.04), ("m:out-0.12", "dusk", 0.04), ("b8-0.10", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("view", "rkA", "rkB", "gat", "wl", "tnA", "tnB", "tnC")],
    touch=[("dav", "m1")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        dav=dict(preset="man4", robe=(0.44, 0.52, 0.32), hair=(0.42, 0.20, 0.09), brows=True, s=0.0), m1=dict(preset="man1", robe=(0.52, 0.32, 0.22), brows=True, s=0.0), m2=dict(preset="man4", robe=(0.30, 0.38, 0.54), hair=(0.12, 0.08, 0.05), brows=True, s=0.0), m3=dict(preset="man2", robe=(0.58, 0.44, 0.24), brows=True, s=0.0), sA=dict(preset="soldier", brows=True, s=0.0), sB=dict(preset="soldier", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        view=dict(kind="caveview", vis=0.0, args=dict(hw=0.98, hh=2.05)), rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), gat=dict(kind="citygate", vis=0.0), wl=dict(kind="well", vis=0.0), tnA=dict(kind="tent", vis=0.0), tnB=dict(kind="tent", vis=0.0), tnC=dict(kind="tent", vis=0.0),
        lampF=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.01, count=0, size=0.4)), gob=dict(kind="goblet", vis=0.0), jugM=dict(kind="jug", vis=0.0), bbl=dict(kind="cloud", vis=0.0), wlS=dict(kind="well", vis=0.0), legA=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 3), (0.46, 4)))), moonA=dict(kind="moon", vis=0.0), lgt=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.01, count=0, size=0.8)), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=22.0, a=0.07)), prA=dict(kind="pour", vis=0.0), spl=dict(kind="splash", vis=0.0), rkS=dict(kind="plinth", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=6.0, r=0.35, count=70, size=0.3)), zA=dict(kind="zzz", vis=0.0), zB=dict(kind="zzz", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # three men risked their lives for a cup of water. And he poured it on the ground
        *place("0", "road", "dav", "m1", "m2", "m3", things=("gob",)), *road("0"), *who("0", "dav", 0.0, -0.10, 0.0, s=1.0, armL=(-1.35, 0.35)), *who("0", "m1", -0.80, 0.60, 0.6, s=0.90), *who("0", "m2", 0.72, 0.35, -0.6, s=0.90), *who("0", "m3", 0.28, 0.90, -0.2, s=0.90), *held("0", "gob", "dav.L", 0.0, -0.06, 0.02, 1.5), ("0", "prA", dict(vis=0.0), 0.02), ("m:pour-0.1", "dav", dict(armL=(-1.35, 0.75)), 0.3), ("m:pour+0.05", "gob", dict(ry=-1.9), 0.3), *thing("m:pour+0.30", "prA", -0.61, -0.438, 0.0, 1.0, 0.665, sz=0.625), *thing("m:pour+0.45", "spl", -0.61, -0.44, 0.0, 0.32, 0.0), ("m:pour+0.4", "m1", dict(arms=(-2.4, 0.05)), 0.25), ("m:pour+0.45", "m2", dict(arms=(-0.7, 0.9)), 0.25), ("m:pour+1.6", "prA", dict(vis=0.0), 0.02),
        # David was hiding in a cave
        *place("b1-0.10", "cave", "dav", "m1", "m2", things=("lampF",)), *cave("b1-0.10"), *who("b1-0.10", "dav", 0.0, -0.75, 0.0, s=0.94, kneel=0.7), *who("b1-0.10", "m1", -0.66, -0.55, 0.35, s=0.90), *who("b1-0.10", "m2", 0.66, -0.55, -0.35, s=0.90), ("b1+0.6", "dav", dict(head=(0, 0, 0.45)), 0.3), ("b1+1.2", "dav", dict(head=(0, 0, -0.35)), 0.4),
        *place("m:enemy-0.12", "town", things=("legA",)), *thing("m:enemy-0.12", "gat", 0.0, 1.6, 0.0, 1.0), ("m:enemy-0.12", "wl", dict(vis=0.0), 0.02), *thing("m:enemy-0.12", "legA", 0.0, 0.0),
        # oh, I wish I had some water from the well back home
        *place("b2-0.10", "cave", "dav", things=("lampF", "bbl", "wlS")), *cave("b2-0.10"), *who("b2-0.10", "dav", 0.0, -0.60, 0.15, s=0.98, joy=0.5, armR=(-1.95, -0.22), head=(-0.18, 0, 0.1)), *thing("b2-0.10", "bbl", 0.22, -0.35, 0.0, 0.0, 1.42), *thing("b2-0.10", "wlS", 0.24, -0.45, 0.0, 0.0, 1.52), ("m:wish+0.4", "bbl", dict(s=0.42), 0.3), ("m:wish+0.6", "wlS", dict(s=0.30), 0.3), ("m:one-0.1", "dav", dict(head=(-0.14, 0.14, 0.1)), 0.5),
        # three of his men heard him
        *place("b3-0.10", "cave", "dav", "m1", "m2", "m3", things=("lampF",)), *cave("b3-0.10"), *who("b3-0.10", "dav", 0.0, 0.15, 0.0, s=0.88, joy=0.4, head=(-0.18, 0, 0), eyes=1.0), *men("b3-0.10", (-0.66, 0.0, 0.66), -0.75, 0.0, s=0.92), ("m:but+0.2", "m1", dict(head=(0, 0, 0.9)), 0.2), ("m:but+0.4", "m3", dict(head=(0, 0, -0.9)), 0.2), ("m:but+0.6", "m2", dict(head=(-0.1, 0, 0.3)), 0.2),
        # they looked at each other. And they went
        *place("b4-0.10", "cave", "m1", "m2", "m3", things=("lampF",)), *cave("b4-0.10"), *who("b4-0.10", "m1", -0.60, -0.60, PI2 - 0.7, s=0.96), *who("b4-0.10", "m2", 0.0, -0.35, 0.0, s=0.96, head=(0, 0, 0.4)), *who("b4-0.10", "m3", 0.60, -0.60, -PI2 + 0.7, s=0.96), ("b4+0.6", "m2", dict(head=(0, 0, -0.4)), 0.25), *nod("b4+0.9", "m1", 2), *nod("b4+1.0", "m3", 2), *[(f"m:went-0.05", n, dict(y=1.6, face=PI), 0.8) for n in ("m1", "m2", "m3")],
        # right through the middle of the enemy camp
        *place("m:right-0.12", "camp", "m1", "m2", "m3", "sA", "sB", things=("moonA", "lgt", "zA", "zB")), *thing("m:right-0.12", "tnA", -1.05, 1.3, 0.2, 1.5), *thing("m:right-0.12", "tnB", 1.05, 1.6, -0.2, 1.6), *thing("m:right-0.12", "tnC", 0.05, 2.6, 0.0, 1.6), *thing("m:right-0.12", "moonA", 0.70, 5.0, 0.0, 0.8, 2.85), *thing("m:right-0.12", "lgt", 0.25, -1.5, 0.0, 0.8, 1.75), *who("m:right-0.12", "sA", -0.95, 0.80, 0.35, s=0.92, kneel=0.95, eyes=1.0, head=(0.35, 0.12, 0)), *who("m:right-0.12", "sB", 0.98, 0.85, -0.35, s=0.92, kneel=0.95, eyes=1.0, head=(0.35, -0.12, 0)), *thing("m:right-0.12", "zA", -0.85, 0.78, 0.0, 0.9, 0.98), *thing("m:right-0.12", "zB", 0.90, 0.83, 0.0, 0.9, 0.98), *[k for i, n in enumerate(("m1", "m2", "m3")) for k in who("m:right-0.12", n, -1.3 - 0.55 * i, -0.10, PI2 - 0.35, s=0.86, lean=0.14, arms=(-0.7, 0.35)) + [("m:right-0.05", n, dict(x=0.75 - 0.55 * i), 2.7)]],
        # it's from your well
        *place("b5-0.10", "cave", "m1", "m2", "m3", "dav", things=("lampF", "gob")), *cave("b5-0.10"), *who("b5-0.10", "dav", 0.50, -0.62, -0.8, s=0.94), *who("b5-0.10", "m1", -0.42, 1.6, 0.3, s=0.92, armL=(-1.35, 0.0)), *who("b5-0.10", "m2", -0.80, 2.0, 0.5, s=0.86), *who("b5-0.10", "m3", 0.05, 2.1, 0.2, s=0.86), *held("b5-0.10", "gob", "m1.L", 0.0, -0.06, 0.02, 1.4), ("b5-0.05", "m1", dict(y=-0.62, x=-0.42), 1.5), ("b5-0.05", "m2", dict(y=-0.10, x=-0.72), 1.6), ("b5-0.05", "m3", dict(y=0.05, x=0.02), 1.6), ("b5+1.4", "m1", dict(face=PI2 - 0.45), 0.3), ("m:here-0.05", "m1", dict(joy=1.0), 0.2), ("m:here+0.1", "dav", dict(armR=(-1.35, 0.05)), 0.3), ("m:well-0.05", "gob", dict(hold="dav.R"), 0.04), ("m:well+0.1", "dav", dict(joy=1.0), 0.2), ("m:well+0.1", "m1", dict(armL="down"), 0.3),
        # David looked at that water, and he couldn't drink it
        *place("b6-0.10", "cave", "dav", things=("lampF", "gob")), *cave("b6-0.10"), *who("b6-0.10", "dav", 0.0, -0.62, 0.0, s=1.04, armR=(-1.55, -0.18), head=(0.30, 0, -0.1)), *held("b6-0.10", "gob", "dav.R", 0.0, -0.06, 0.02, 1.4), ("m:couldnt-0.05", "dav", dict(sad=0.8, armR=(-1.15, 0.05)), 0.5), *shake("m:couldnt+0.4", "dav", 4),
        # you could have died for this
        *place("b7-0.10", "cave", "dav", "m1", "m2", "m3", things=("lampF", "gob")), *cave("b7-0.10"), *who("b7-0.10", "dav", 0.48, -0.65, -0.85, s=0.96, armR=(-1.2, 0.1), sad=0.8), *held("b7-0.10", "gob", "dav.R", 0.0, -0.06, 0.02, 1.4), *who("b7-0.10", "m1", -0.44, -0.65, PI2 - 0.6, s=0.92), *who("b7-0.10", "m2", -0.76, -0.05, 0.7, s=0.88), *who("b7-0.10", "m3", 0.02, 0.05, 0.1, s=0.88), ("m:died+0.3", "dav", dict(armL=(-0.8, 0.5)), 0.3), *shake("m:cant+0.1", "dav", 4),
        # and he poured it out, as a gift for God
        *place("m:out-0.12", "road", "dav", things=("gob", "beamL")), *road("m:out-0.12"), *thing("m:out-0.12", "beamL", -0.25, 0.75), *who("m:out-0.12", "dav", 0.18, 0.0, 0.10, s=1.0, armL=(-1.35, 0.55), head=(-0.05, 0, 0)), *held("m:out-0.12", "gob", "dav.L", 0.0, -0.06, 0.02, 1.4), ("m:out-0.12", "prA", dict(vis=0.0), 0.02), ("m:out-0.12", "spl", dict(vis=0.0), 0.02), ("m:out+0.1", "gob", dict(ry=-1.9), 0.35), *thing("m:out+0.35", "prA", -0.325, -0.423, 0.0, 1.0, 0.665, sz=0.625), *thing("m:out+0.5", "spl", -0.325, -0.42, 0.0, 0.30, 0.0), ("m:out+2.0", "prA", dict(vis=0.0), 0.02), ("m:out+2.2", "spl", dict(vis=0.0), 0.02), ("m:gift+0.0", "dav", dict(head=(-0.26, 0, 0)), 0.4),
        # the most expensive cup of water in the world
        *place("b8-0.10", "road", things=("gob", "rkS", "gl")), *road("b8-0.10"), *thing("b8-0.10", "rkS", 0.0, 0.10, 0.0, 1.0), *thing("b8-0.10", "gob", 0.0, 0.08, 0.0, 3.0, 0.46), *thing("b8-0.10", "gl", 0.0, 0.1, 0.0, 1.0, 0.65),
        # who did something for you, that you can never pay back?
        *place("b9-0.10", "road", "dav", "pip"), *road("b9-0.10"), *who("b9-0.10", "dav", -0.42, 0.05, 0.3, armL=(-1.95, -0.24)), *pip("b9-0.10", 0.38, -0.30, -0.6, s=0.72), ("m:who+0.4", "pip", dict(face=0.0), 0.35), *nod("m:pay+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.05, 0.1, 0.92), -90, 5, 4.7, 45, 0.05),
        ("m:enemy-0.12", (0.0, -0.4, 0.88), -90, 5, 4.4, 45, 0.05),
        ("b2-0.10", (0.0, 0.2, 1.05), -90, 6, 5.6, 45, 0.05),
        ("b3-0.10", (0.05, -0.4, 1.12), -90, 4, 3.8, 45, 0.05),
        ("b4-0.10", (0.0, -0.4, 0.92), -90, 5, 4.4, 45, 0.05),
        ("m:right-0.12", (0.0, -0.4, 0.92), -90, 5, 4.3, 45, 0.05),
        ("b5-0.10", (0.0, 0.1, 0.98), -90, 7, 5.4, 45, 0.05),
        ("b6-0.10", (0.0, -0.4, 0.92), -90, 5, 4.2, 45, 0.05),
        ("b7-0.10", (0.0, -0.6, 1.02), -90, 4, 3.3, 45, 0.05),
        ("m:out-0.12", (0.0, -0.4, 0.92), -90, 5, 4.2, 45, 0.05),
        ("b8-0.10", (0.05, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.62), -90, 7, 3.2, 45, 0.06),
        (None, (0.0, 0.0, 0.79), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:pour+0.45", "splash.wav", 0.05), ("m:wish+0.4", "puff.wav", 0.04), ("m:out+0.5", "splash.wav", 0.05), ("m:gift+0.0", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

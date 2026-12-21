"""Little Lamb Stories EP03: The Lost Sheep (Luke 15:3-7)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
FOLD = (-2.0, 0.6)            # the flock, by the fence
BUSH = (2.75, 1.25)           # where the lost lamb is stuck
LOST0 = (2.7, 1.02)

# the flock: a loose herd of grazing sheep left of the centre
FLOCK = [(-2.9, 0.2, 0.3), (-2.5, 0.9, -0.6), (-2.0, 0.15, 0.9), (-1.55, 0.75, 2.4), (-2.95, 1.2, 1.4),
         (-2.2, 1.45, -0.2), (-1.3, 1.5, 0.6), (-3.3, 0.7, 2.0), (-1.75, -0.25, -0.9), (-2.6, -0.35, 1.7)]

EP = dict(
    slug="lost_sheep", title="THE LOST SHEEP", ref="Luke 15:3\u20137",
    verse=["\u201cRejoice with me;", "for I have found my sheep", "which was lost.\u201d"],
    verse_ref="LUKE 15:6 (KJV)",
    vo=dict(
        text=("A shepherd had a hundred sheep... and one day, he counted only ninety-nine.\n"
              "One little lamb had wandered off, somewhere out in the hills.\n"
              "So the shepherd did something strange. He left the ninety-nine... and went looking for the one.\n"
              "Over the hills. Past the rocks. Searching everywhere.\n"
              "And there it was, stuck in a thorn bush, too scared to move.\n"
              "He didn't scold it. He lifted it onto his shoulders... and carried it all the way home.\n"
              "Then he called his friends and neighbors. \"Celebrate with me! I found my lost sheep!\"\n"
              "Jesus said heaven is just like that. There is more joy over one who comes back... than over "
              "ninety-nine who never left.\n"
              "Have you ever felt like the lost one? Someone is still out looking for you."),
        beats=["A shepherd", "One little", "So the shepherd", "Over the hills", "And there it was", "He didn't",
               "Then he called", "Jesus said", "Have you"],
        marks={"counted": "counted", "ninetynine": "ninety-nine.", "left": "He left", "one": "the one",
               "rocks": "Past", "stuck": "stuck", "lifted": "lifted", "home": "home", "celebrate": "Celebrate",
               "joy": "joy"}),
    music=dict(sad="b1", resolve="b5"),
    endcard_at="w:Someone-0.2",
    set=dict(r=4.4, road=(-0.75, 0.55), hills=12, stones=12,
             trees=[(-3.3, 2.3, 1.0), (0.4, 3.0, 0.9), (3.4, 2.2, 0.85)],
             decor=[("fence", dict(at=(-2.2, 2.0), rz=0.05, length=2.6)),
                    ("fence", dict(at=(-3.5, 1.0), rz=1.5, length=1.9)),
                    ("rocks", dict(at=(1.2, 1.4), r=0.7)), ("rocks", dict(at=(3.4, 0.4), r=0.5, count=5)),
                    ("bush", dict(at=BUSH, r=0.5)),
                    ("house", dict(at=(-0.4, 2.0), rz=-0.1, w=1.1, d=0.9, h=0.85)),
                    ("house", dict(at=(0.85, 2.3), rz=0.15, w=0.9, d=0.8, h=0.75, wall="wall2"))],
             sheep=[(x, y, rz) for x, y, rz in FLOCK]),
    cast=dict(
        shep=dict(preset="shepherd", x=-1.2, y=-0.2, face=-0.5, armR="hold"),
        lost=dict(kind="lamb", x=2.2, y=0.35, face=2.4, s=0.42),
        f1=dict(preset="man4", x=-1.0, y=1.0, face=0.4, vis=0.0),
        f2=dict(preset="woman2", x=-0.4, y=1.2, face=-0.3, vis=0.0),
        f3=dict(preset="woman3", x=-1.6, y=1.35, face=0.6, vis=0.0),
        f4=dict(preset="boy", x=-0.75, y=1.45, face=0.0, vis=0.0),
        pip=dict(kind="pip", x=0.35, y=-1.55, face=0.1),
    ),
    props=dict(staff=dict(kind="staff", hold="shep.R")),
    keys=[
        # counting the flock: he points along them, then stops
        ("m:counted-0.6", "shep", dict(armL="point", face=-PI2 - 0.2), 0.5),
        ("m:counted+0.4", "shep", dict(face=-PI2 + 0.3), 1.2),
        ("m:ninetynine", "shep", dict(armL="down", head=(0, 0, 0.2), sad=0.6), 0.4),
        # the lost lamb, alone in the hills; looks around
        ("b3", "lost", dict(x=LOST0[0], y=LOST0[1]), 0.1), ("b1+0.6", "lost", dict(face=1.2), 1.0), ("b1+2.0", "lost", dict(face=2.6, look=0.5), 1.0),
        # he leaves the 99
        ("m:left-0.2", "shep", dict(face=PI2, head=(0, 0, 0), sad=0.3), 0.5),
        ("m:left+0.4", "shep", dict(x=0.1, y=-0.45), "b3"),
        ("m:one", "shep", dict(head=(0, 0, -0.35)), 0.4),
        # over the hills, past the rocks
        ("b3", "shep", dict(x=1.2, y=0.55, face=0.9), "m:rocks+0.8"),
        ("m:rocks+0.9", "shep", dict(x=1.7, y=0.65, face=PI2), "b4-0.2"),
        ("b3+0.3", "shep", dict(head=(0, 0, 0.45)), 0.5), ("m:rocks", "shep", dict(head=(0, 0, -0.45)), 0.5),
        ("b4-0.5", "shep", dict(head=(0, 0, 0)), 0.4),
        # there it was: stuck in the thorns
        ("m:stuck-0.3", "lost", dict(face=-0.4, look=0.0), 0.5),
        ("m:stuck+0.2", "lost", dict(x=LOST0[0] - 0.03), 0.08), ("m:stuck+0.28", "lost", dict(x=LOST0[0] + 0.03), 0.08),
        ("m:stuck+0.36", "lost", dict(x=LOST0[0] - 0.03), 0.08), ("m:stuck+0.44", "lost", dict(x=LOST0[0]), 0.08),
        ("b4+0.2", "shep", dict(face="@lost", joy=0.6), 0.5),
        # he lifts it onto his shoulders
        ("b5", "shep", dict(x=2.15, y=0.9, face="@lost"), 0.8),
        ("m:lifted-0.4", "shep", dict(arms="reach", lean=0.3), 0.5),
        ("m:lifted+0.1", "staff", dict(vis=0.0), 0.05),
        ("m:lifted+0.1", "lost", dict(hold="shep.S"), 0.0),
        ("m:lifted+0.1", "shep", dict(arms="carry", lean=0.0, joy=1.0, sad=0.0), 0.4),
        # carried home
        ("m:lifted+1.2", "shep", dict(face=-PI2), 0.6),
        ("m:lifted+1.6", "shep", dict(x=-0.5, y=0.2), "b6"),
        # friends and neighbours come out to celebrate
        ("b6-0.6", "f1", dict(vis=1.0), 0.05), ("b6-0.6", "f2", dict(vis=1.0), 0.05),
        ("b6-0.6", "f3", dict(vis=1.0), 0.05), ("b6-0.6", "f4", dict(vis=1.0), 0.05),
        ("b6", "f1", dict(face="@shep", joy=1.0), 0.4), ("b6+0.1", "f2", dict(face="@shep", joy=1.0), 0.4),
        ("b6+0.2", "f3", dict(face="@shep", joy=1.0), 0.4), ("b6+0.2", "f4", dict(face="@shep", joy=1.0), 0.4),
        ("b6", "shep", dict(face=-0.5), 0.5),
        ("m:celebrate-0.2", "f1", dict(arms="up"), 0.4), ("m:celebrate", "f2", dict(arms="open", wave=1.0), 0.4),
        ("m:celebrate+0.1", "f4", dict(z=0.15), 0.15), ("m:celebrate+0.3", "f4", dict(z=0.0), 0.15),
        ("m:celebrate+0.6", "f4", dict(z=0.15), 0.15), ("m:celebrate+0.8", "f4", dict(z=0.0), 0.15),
        ("m:celebrate+0.2", "f3", dict(armR="up", wave=1.0), 0.4),
        ("b7", "f2", dict(wave=0.0, arms="down"), 0.5), ("b7", "f3", dict(wave=0.0, arms="down"), 0.5),
        ("b7", "f1", dict(arms="down"), 0.5),
        ("b8+0.5", "pip", dict(look=1.0, face=0.5), 0.8),
    ],
    shots=[
        ("b1", [("0", "@shep"), ("m:counted+1.6", (-2.0, 0.6, 0.6))], -78, 10, 4.2, 45, 0.05),
        ("b2", "@lost", -105, 8, 2.3, 55, 0.12),
        ("b3", "@shep", -96, 7, 4.0, 45, 0.04),
        ("b4", "@shep", -80, 5, 4.0, 45, 0.04),
        ("m:stuck+1.8", "@lost", -96, 16, 2.0, 60, 0.1),
        ("m:lifted+1.2", "@shep|lost", -62, 6, 3.0, 50, 0.06),
        ("b6", "@shep", -100, 5, 3.0, 50, 0.05),
        ("b7", (-0.6, 0.6, 0.9), -92, 8, 4.4, 45, 0.04),
        ("b8", (-1.3, 0.5, 0.7), -88, 14, 6.4, 42, 0.05),
        (None, "@pip", -85, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:ninetynine+0.1", "b1+0.5", "shep", "99"), ("b1+0.3", "b2-0.3", "lost", "1")],
    sfx=[("m:lifted+0.1", "puff.wav", 0.1), ("m:celebrate", "sparkle.wav", 0.1)],
)

if __name__ == "__main__":
    stage.main(EP)

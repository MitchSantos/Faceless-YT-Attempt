"""Little Lamb Stories EP02: Zacchaeus (Luke 19:1-10)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
TREE = (2.0, 0.9)
SIT = (2.5, 0.87, 1.04)     # on the low branch
JSTOP = (2.45, 0.12)

EP = dict(
    slug="zacchaeus", title="ZACCHAEUS", ref="Luke 19:1\u201310",
    verse=["\u201cFor the Son of man is come", "to seek and to save", "that which was lost.\u201d"],
    verse_ref="LUKE 19:10 (KJV)",
    vo=dict(
        text=("Everyone in Jericho knew this man... and nobody liked him.\n"
              "Zacchaeus was a chief tax collector. Very rich... and very short.\n"
              "When Jesus came to town, the crowd was so big he couldn't see a thing.\n"
              "So he ran ahead... and climbed a sycamore tree.\n"
              "Jesus stopped right under it, looked up, and said, \"Zacchaeus, come down quickly. Today I must stay "
              "at your house.\"\n"
              "The crowd grumbled, \"He's going to the house of a sinner!\"\n"
              "But Zacchaeus stood up and said, \"Look, Lord! Half of what I own, I give to the poor. And anyone I "
              "cheated, I will pay back four times.\"\n"
              "Jesus said, \"Today, salvation has come to this house.\"\n"
              "One rich man walked away from Jesus sad. This one climbed a tree... and came down changed. What would "
              "you do to see Jesus?"),
        beats=["Everyone", "Zacchaeus was", "When Jesus", "So he ran", "Jesus stopped", "The crowd grumbled",
               "But Zacchaeus", "Jesus said", "One rich man"],
        marks={"short": "short", "see": "see a", "climbed": "climbed", "looked": "looked up", "down": "come down",
               "sinner": "sinner", "half": "Half", "four": "four", "salvation": "salvation"}),
    music=dict(sad="b5", resolve="b6"),
    endcard_at="w:What-0.2",
    set=dict(trees=[(-3.2, 2.2, 1.0), (-0.8, 3.0, 0.85), (3.2, 2.6, 0.8)],
             decor=[("sycamore", dict(at=TREE, rz=0.0)), ("house", dict(at=(-2.75, 1.45), rz=0.12)),
                    ("chest", dict(at=(-2.25, 0.55), rz=0.25)), ("coins", dict(at=(-1.85, 0.75))),
                    ("urn", dict(at=(-3.1, 0.85)))],
             sheep=[(-1.6, 2.6, 0.5), (0.6, 2.9, -0.4)]),
    cast=dict(
        zac=dict(preset="rich", robe=(0.18, 0.40, 0.44), skin=(0.60, 0.41, 0.27), s=0.74, x=-1.65, y=0.2, face=0.35),
        jesus=dict(preset="jesus", x=4.3, y=0.05, face=-PI2),
        c1=dict(preset="man1", x=-1.05, y=0.5, face="@zac", arms="hips"),
        c2=dict(preset="man3", x=-0.75, y=-0.15, face="@zac"),
        c3=dict(preset="woman1", x=-0.95, y=0.65, face="@zac"),
        c4=dict(preset="man2", x=0.95, y=-0.1, face=PI2),
        c5=dict(preset="woman2", x=1.25, y=0.4, face=PI2),
        c6=dict(preset="man4", x=0.45, y=0.3, face=PI2),
        pip=dict(kind="pip", x=0.25, y=-1.3, face=0.15),
    ),
    props=dict(coins2=dict(kind="coins", x=3.55, y=-0.2, s=0.0)),
    keys=[
        # the hook: the crowd glares at him
        (0.0, "c1", dict(arms="hips")), (0.0, "c2", dict(arms="hips", sad=0.3)),
        ("m:short", "zac", dict(proud=1.0), 0.3), ("b2-0.3", "zac", dict(proud=0.0), 0.3),
        # Jesus comes; the crowd lines the road; Zacchaeus can't see over them
        ("b2-0.2", "c1", dict(x=0.15, y=-0.05, arms="down"), 2.0), ("b2+1.6", "c1", dict(face=PI2), 0.5),
        ("b2-0.1", "c2", dict(x=0.7, y=0.45, arms="down", sad=0.0), 2.0), ("b2+1.7", "c2", dict(face=PI2), 0.5),
        ("b2", "c3", dict(x=1.5, y=0.0), 2.0), ("b2+1.9", "c3", dict(face=PI2), 0.5),
        ("b2", "zac", dict(face=PI2), 0.3), ("b2+0.1", "zac", dict(x=0.85, y=0.88), 2.2),
        ("b2+2.3", "zac", dict(face=0.6), 0.3),
        ("b2+0.5", "jesus", dict(x=JSTOP[0], y=JSTOP[1]), "b4+1.0"),
        ("m:see-0.9", "zac", dict(z=0.2), 0.14), ("m:see-0.72", "zac", dict(z=0.0), 0.14),
        ("m:see-0.45", "zac", dict(z=0.22), 0.14), ("m:see-0.27", "zac", dict(z=0.0), 0.14),
        ("m:see", "zac", dict(z=0.2), 0.14), ("m:see+0.18", "zac", dict(z=0.0), 0.14),
        # runs ahead and climbs
        ("b3", "zac", dict(face=PI2 + 0.2), 0.25), ("b3+0.1", "zac", dict(x=2.3, y=0.62), 1.2),
        ("m:climbed", "zac", dict(x=SIT[0], y=SIT[1], z=SIT[2], kneel=0.5, face=0.2), 1.0),
        # Jesus stops and looks up
        ("m:looked-0.6", "jesus", dict(face="@zac"), 0.5), ("m:looked", "jesus", dict(head=(-0.55, 0, 0)), 0.5),
        ("m:down-0.2", "jesus", dict(arms="open"), 0.5), ("m:down+1.4", "jesus", dict(head=(0, 0, 0)), 0.5),
        ("m:looked+0.5", "zac", dict(head=(0.35, 0, 0)), 0.4),
        ("m:down+0.4", "zac", dict(x=3.2, y=0.12, z=0.0, kneel=0.0, head=(0, 0, 0)), 0.9),
        ("m:down+1.3", "zac", dict(joy=1.0, face="@jesus"), 0.4),
        # the crowd grumbles
        ("b5-0.3", "c1", dict(face="@zac", arms="hips", sad=0.5), 0.5),
        ("b5-0.2", "c2", dict(face="@zac", arms="hips", sad=0.5), 0.5),
        ("b5-0.1", "c3", dict(face="@zac", sad=0.5), 0.5), ("b5", "c4", dict(face="@zac", arms="hips"), 0.5),
        ("b5", "c5", dict(face="@zac", sad=0.5), 0.5), ("b5+0.1", "c6", dict(face="@zac", sad=0.4), 0.5),
        ("b5+0.4", "c1", dict(head=(0, 0, 0.3)), 0.25), ("b5+0.7", "c1", dict(head=(0, 0, -0.3)), 0.25),
        ("b5+1.0", "c1", dict(head=(0, 0, 0.3)), 0.25), ("b5+1.3", "c1", dict(head=(0, 0, 0)), 0.25),
        ("b5+0.5", "c4", dict(head=(0, 0, -0.3)), 0.25), ("b5+0.8", "c4", dict(head=(0, 0, 0.3)), 0.25),
        ("b5+1.1", "c4", dict(head=(0, 0, 0)), 0.25),
        # he stands up and gives
        ("b6", "zac", dict(face=-0.35, joy=0.6), 0.4),
        ("m:half-0.2", "zac", dict(armR="point", armL="down"), 0.4),
        ("m:half", "coins2", dict(s=1.0), 0.35),
        ("m:four-0.2", "zac", dict(armR=(-1.9, 0.6), armL="open"), 0.4),
        ("b7-0.4", "zac", dict(arms="down", face="@jesus", joy=1.0), 0.5),
        # salvation has come to this house
        ("b7", "jesus", dict(arms="open", face="@zac"), 0.5),
        ("b7+0.2", "c1", dict(arms="down", sad=0.0, face="@jesus"), 0.6),
        ("b7+0.3", "c2", dict(arms="down", sad=0.0), 0.6), ("b7+0.3", "c3", dict(sad=0.0), 0.6),
        ("b7+0.4", "c4", dict(arms="down"), 0.6), ("b7+0.4", "c5", dict(sad=0.0), 0.6),
        ("b7+0.4", "c6", dict(sad=0.0), 0.6),
        ("b8-0.5", "jesus", dict(arms="down"), 0.6),
        ("b8+1.0", "pip", dict(look=1.0, face=0.5), 0.8),
    ],
    shots=[  # (until, target, az, el, dist, lens, drift)
        ("b1", "@zac", -78, 6, 3.0, 50, 0.1),
        ("m:short-0.25", "@zac", -95, 3, 1.9, 60, 0.06),
        ("b2", "@zac|c1", -90, 5, 3.0, 50, 0.03),
        ("b3", (1.3, 0.35, 0.95), -90, 9, 6.2, 42, 0.04),
        ("m:looked", [("b3", (1.4, 0.6, 0.9)), ("m:climbed+1.0", (2.4, 0.8, 1.55))], -76, 7, 5.0, 45, 0.05),
        ("m:down+0.3", "@zac", -62, -6, 2.9, 50, 0.08),
        ("b5", "@jesus|zac", -88, 6, 3.6, 50, 0.05),
        ("b6", (0.75, 0.25, 1.0), -95, 6, 4.4, 48, 0.04),
        ("b7", "@zac", -62, 5, 2.6, 55, 0.06),
        ("b8", "@jesus|zac", -80, 6, 3.4, 50, 0.08),
        (None, "@pip", -85, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:half+0.1", "b7-0.3", "coins2", "HALF TO THE POOR"),
          ("m:four+0.15", "b7-0.3", "zac", "PAY BACK 4\u00d7")],
    sfx=[("m:climbed+0.2", "puff.wav", 0.10), ("m:half", "puff.wav", 0.12), ("m:four+0.1", "ding.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

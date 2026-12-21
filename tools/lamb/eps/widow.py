"""Little Lamb Stories EP04: The Widow's Offering (Mark 12:41-44)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
BOX = (0.4, 0.4)
AT_BOX = (1.0, 0.4)          # where a giver stands
MOUTH = (BOX[0], BOX[1], 0.72)  # the top of the offering box's horn


def drop(t, coin, giver):
    """Let go of a held coin over the box: it falls into the horn and is gone."""
    return [(t, coin, dict(hold=None, x=MOUTH[0] + 0.15, y=MOUTH[1], z=MOUTH[2] + 0.18), 0.0),
            (f"{t}+0.02", coin, dict(x=MOUTH[0], y=MOUTH[1], z=MOUTH[2] - 0.05, s=0.0), 0.4),
            (f"{t}-0.35", giver, dict(armR="reach"), 0.35), (f"{t}+0.5", giver, dict(armR="down"), 0.4)]


EP = dict(
    slug="widow", title="THE WIDOW\u2019S OFFERING", ref="Mark 12:41\u201344",
    verse=["\u201c\u2026this poor widow hath cast", "more in, than all they which", "have cast into the treasury.\u201d"],
    verse_ref="MARK 12:43 (KJV)",
    vo=dict(
        text=("Two tiny coins... worth more than all the gold in this temple.\n"
              "Jesus sat near the temple offering box, watching people give.\n"
              "Rich people came by, pouring in handfuls of gold. Loud... and everyone noticed.\n"
              "Then a poor widow came. She dropped in two small coins... almost nothing.\n"
              "Nobody looked twice. But Jesus called his disciples over.\n"
              "\"This poor widow has put in more than all the others.\"\n"
              "\"They gave out of what they had extra. She gave everything she had to live on.\"\n"
              "God doesn't just see how much you give... he sees what it costs you.\n"
              "What could you give today that really costs you something?"),
        beats=["Two tiny", "Jesus sat", "Rich people", "Then a poor", "Nobody", "\"This poor", "\"They gave",
               "God doesn't", "What could"],
        marks={"gold": "gold", "pour": "pouring", "loud": "Loud", "coins": "two small", "nothing": "nothing",
               "called": "called", "more": "more than", "extra": "extra", "everything": "everything"}),
    music=dict(sad=None, resolve=None),
    set=dict(road=(0.2, 3.4), hills=4, stones=0, sun=(2.2, 4.4, 3.3),
             trees=[(-3.6, 2.4, 0.9), (3.6, 2.3, 0.9)],
             decor=[("temple", dict(at=(0.0, 1.75), cols=5, span=4.4, depth=1.1, h=2.0)),
                    ("urn", dict(at=(-2.7, 1.05))), ("urn", dict(at=(2.75, 1.05), s=1.2))]),
    cast=dict(
        jesus=dict(preset="jesus", x=-1.7, y=-0.25, face="@box", kneel=0.5),
        d1=dict(preset="man1", x=-2.45, y=-0.05, face=1.0),
        d2=dict(preset="man4", x=-2.3, y=0.65, face=1.4),
        r1=dict(preset="rich", x=3.8, y=0.05, face=-PI2),
        r2=dict(preset="elder", x=4.3, y=-0.35, face=-PI2),
        o1=dict(preset="man2", x=-0.55, y=0.95, face="@box"),
        o2=dict(preset="woman3", x=2.3, y=1.05, face="@box"),
        widow=dict(preset="woman1", robe=(0.36, 0.35, 0.36), cloth=(0.22, 0.21, 0.24), x=4.2, y=-0.25,
                   face=-PI2, h=0.8, lean=0.1),
        pip=dict(kind="pip", x=-0.35, y=-1.5, face=-0.1),
    ),
    props=dict(
        box=dict(kind="offering_box", x=BOX[0], y=BOX[1]),
        g1=dict(kind="coins", args=dict(count=12), s=0.8, hold="r1.R", z=0.02),
        g2=dict(kind="coins", args=dict(count=12), s=0.8, hold="r2.R", z=0.02),
        w1=dict(kind="coin", args=dict(metal="copper", r=0.045), hold="widow.R", x=-0.03),
        w2=dict(kind="coin", args=dict(metal="copper", r=0.045), hold="widow.R", x=0.04, z=0.01),
    ),
    keys=[
        # rich men: in from the right, gold into the box, away to the left
        ("b1+1.5", "r1", dict(x=AT_BOX[0], y=AT_BOX[1], proud=1.0), "m:pour-0.2"),
        ("m:pour-0.2", "r1", dict(face="@box"), 0.3),
        *drop("m:pour+0.5", "g1", "r1"), *drop("m:loud+0.1", "g2", "r2"),
        ("m:pour+1.2", "r1", dict(face=0.6 + math.pi), 0.4), ("m:pour+1.4", "r1", dict(x=1.25, y=1.05), "m:pour+2.6"), ("m:pour+2.6", "r1", dict(face=-PI2), 0.4),
        ("m:pour+2.7", "r1", dict(x=-3.9, y=1.1), "b5"),
        ("b2+0.4", "r2", dict(x=AT_BOX[0] + 0.05, y=AT_BOX[1] - 0.02, proud=1.0), "m:loud-0.3"),
        ("m:loud-0.3", "r2", dict(face="@box"), 0.3),
        ("m:loud+0.5", "r2", dict(face=0.6 + math.pi), 0.4), ("m:loud+0.7", "r2", dict(x=1.3, y=1.0), "m:loud+1.9"), ("m:loud+1.9", "r2", dict(face=-PI2), 0.4),
        ("m:loud+2.0", "r2", dict(x=-3.9, y=0.95), "b6"),
        # everyone notices the gold
        ("m:loud-0.1", "o1", dict(face="@r2", joy=0.6), 0.4), ("m:loud", "o2", dict(face="@r2", joy=0.6), 0.4),
        ("m:loud+0.2", "d1", dict(face="@r2"), 0.4),
        # the widow: slow, alone
        ("b3", "widow", dict(x=AT_BOX[0] + 0.02, y=AT_BOX[1] - 0.02), "m:coins-0.3"),
        ("m:coins-0.3", "widow", dict(face="@box"), 0.4),
        ("m:nothing+0.3", "widow", dict(face=-0.3, armR="down"), 0.5),
        ("b4+0.6", "widow", dict(x=2.35, y=-0.55), "b6-0.5"),
        ("b6-0.5", "widow", dict(face=-0.9), 0.5),
        ("b7", "widow", dict(face=PI2), 0.5), ("b7+0.4", "widow", dict(x=4.2, y=-0.2), "b8+2.0"),
        # nobody looks twice: the crowd watches the rich men go
        ("b4", "o1", dict(face="@r1", joy=0.0), 0.6), ("b4", "o2", dict(face="@r2", joy=0.0), 0.6),
        # Jesus calls his disciples
        ("m:called-0.3", "jesus", dict(face="@d1", armR="open", wave=1.0), 0.4),
        ("m:called+1.0", "jesus", dict(wave=0.0, armR="down"), 0.4),
        ("m:called+0.2", "d1", dict(face="@jesus", x=-2.05, y=-0.55), 0.9),
        ("m:called+0.4", "d2", dict(face="@jesus", x=-2.25, y=0.2), 0.9),
        ("m:called+1.3", "d1", dict(face="@jesus"), 0.3), ("m:called+1.5", "d2", dict(face="@jesus"), 0.3),
        # "this poor widow has put in more"
        ("b5-0.2", "jesus", dict(face="@widow", armR="point"), 0.5),
        ("b5+0.4", "d1", dict(face="@widow"), 0.5), ("b5+0.6", "d2", dict(face="@widow"), 0.5),
        ("m:extra-0.6", "jesus", dict(face="@r2", armR="open"), 0.5),
        ("m:everything-0.4", "jesus", dict(face="@widow", armR="point"), 0.5),
        ("b7", "jesus", dict(armR="down", armL="down", face=-0.4), 0.6),
        ("b8+0.5", "pip", dict(look=1.0, face=0.4), 0.8),
    ],
    shots=[
        ("b1", (0.4, 0.6, 1.0), -90, 7, 6.2, 42, 0.3),
        ("b2", "@jesus", -58, 4, 2.6, 55, 0.06),
        ("m:loud+0.9", [("b2", "@r1"), ("m:pour+1.2", "@r2")], -96, 7, 3.8, 48, 0.04),
        ("b3", "@o1|o2", -92, 7, 4.2, 48, 0.04),
        ("m:coins+1.0", "@widow|box", -84, 6, 2.9, 50, 0.08),
        ("b4", (BOX[0] + 0.15, BOX[1], 0.7), -82, 22, 2.3, 55, 0.05),
        ("b5", "@jesus|d1", -66, 6, 3.4, 50, 0.04),
        ("b6", "@jesus", -58, 3, 2.2, 60, 0.12),
        ("b7", [("b6", "@jesus"), ("m:everything-0.2", "@widow")], -86, 6, 3.6, 48, 0.03),
        ("b8", "@widow", -112, 5, 3.0, 50, 0.04),
        (None, "@pip", -85, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:pour+0.6", "m:loud+0.6", "box", "HANDFULS OF GOLD"),
          ("m:coins+0.5", "b4+0.6", "box", "2 SMALL COINS"),
          ("m:everything+0.2", "b7", "widow", "EVERYTHING SHE HAD")],
    sfx=[("m:pour+0.55", "ding.wav", 0.14), ("m:pour+0.7", "ding.wav", 0.12), ("m:loud+0.6", "ding.wav", 0.14),
         ("m:loud+0.75", "ding.wav", 0.12), ("m:coins+0.6", "puff.wav", 0.08)],
)
# the widow's two coins go in one after the other
EP["keys"] += drop("m:coins+0.45", "w1", "widow")[:2] + drop("m:coins+0.75", "w2", "widow")[:2] + \
    [("m:coins+0.1", "widow", dict(armR="reach"), 0.35), ("m:coins+1.2", "widow", dict(armR="down"), 0.4)]

if __name__ == "__main__":
    stage.main(EP)

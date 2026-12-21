"""Little Lamb Stories EP05: The Good Samaritan (Luke 10:25-37)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
HURT = (0.2, -0.75)
INN_DOOR = (2.85, 0.45)
TALK = (-3.0, -2.45)          # Jesus and the man who asked, at the front of the model

EP = dict(
    slug="samaritan", title="THE GOOD SAMARITAN", ref="Luke 10:25\u201337",
    verse=["\u201cHe that shewed mercy on him.", "Then said Jesus unto him,", "Go, and do thou likewise.\u201d"],
    verse_ref="LUKE 10:37 (KJV)",
    vo=dict(
        text=("Two holy men walked right past a hurt man... and the one who stopped was the one nobody expected.\n"
              "Someone asked Jesus, \"Who is my neighbor?\" So Jesus told a story.\n"
              "A man traveling down to Jericho was robbed, and left hurt by the side of the road.\n"
              "A priest came by. He saw him... and crossed to the other side.\n"
              "Then a Levite, a temple worker, did the very same thing.\n"
              "Then came a Samaritan, someone his people didn't even get along with.\n"
              "But he stopped. He bandaged his wounds, put him on his own donkey, took him to an inn... and paid "
              "for everything.\n"
              "\"So which one was a neighbor?\" \"The one who showed mercy.\" Jesus said, \"Go and do the same.\"\n"
              "Who could you be a neighbor to this week?"),
        beats=["Two holy", "Someone asked", "A man traveling", "A priest", "Then a Levite", "Then came",
               "But he stopped", "\"So which", "Who could"],
        marks={"neighbor": "neighbor?", "robbed": "robbed", "saw": "saw him", "crossed": "crossed",
               "same": "same thing", "stopped": "stopped.", "bandaged": "bandaged", "donkey": "donkey",
               "inn": "inn", "paid": "paid", "mercy": "mercy", "go": "Go and"}),
    music=dict(sad="b2", resolve="b6"),
    set=dict(road=(0.0, 0.95), hills=12, stones=18,
             trees=[(-3.0, 2.0, 1.0), (-0.9, 2.8, 0.85), (1.4, 2.9, 0.8)],
             decor=[("house", dict(at=(3.2, 1.45), rz=-0.2, w=1.3, d=1.0, h=1.0)),
                    ("rocks", dict(at=(-1.6, -1.0), r=0.6)), ("rocks", dict(at=(1.3, 1.25), r=0.5, count=5)),
                    ("bush", dict(at=(0.95, -1.05), thorns=False, r=0.35)), ("urn", dict(at=(3.75, 0.85)))]),
    cast=dict(
        hurt=dict(preset="man3", x=HURT[0], y=HURT[1], face=PI2, lie=1.0, eyes=0.85),
        priest=dict(preset="elder", x=-3.9, y=0.0, face=PI2),
        levite=dict(preset="man2", sash=(0.62, 0.22, 0.16), brows=True, x=-4.3, y=0.05, face=PI2),
        sam=dict(preset="man4", robe=(0.22, 0.42, 0.40), sash=(0.70, 0.30, 0.16), cloth=(0.92, 0.86, 0.68),
                 x=-4.3, y=-0.05, face=PI2),
        donkey=dict(kind="donkey", x=-4.9, y=-0.05, face=PI2, h=1.0),
        keeper=dict(preset="man1", x=INN_DOOR[0] + 0.35, y=INN_DOOR[1] + 0.2, face=-0.6),
        jesus=dict(preset="jesus", x=TALK[0] - 0.4, y=TALK[1], face=1.3),
        asker=dict(preset="rich", robe=(0.30, 0.33, 0.52), x=TALK[0] + 0.45, y=TALK[1] + 0.05, face=-1.4),
        pip=dict(kind="pip", x=0.9, y=-1.9, face=-0.2),
    ),
    props=dict(oil=dict(kind="urn", x=HURT[0] - 0.45, y=HURT[1] - 0.15, s=0.0),
               pay=dict(kind="coins", args=dict(count=6), x=INN_DOOR[0] + 0.15, y=INN_DOOR[1] - 0.05, s=0.0)),
    keys=[
        # the question
        ("m:neighbor-0.8", "asker", dict(armR="open"), 0.4), ("m:neighbor+0.6", "asker", dict(armR="down"), 0.4),
        ("b1+2.6", "jesus", dict(armR="open"), 0.5), ("b2", "jesus", dict(armR="down"), 0.5),
        ("m:robbed", "hurt", dict(head=(0, 0, 0.2)), 0.6),
        # the priest: sees him, crosses over, keeps going
        ("b3-1.5", "priest", dict(x=-0.75, y=0.0), "m:saw"),
        ("m:saw", "priest", dict(face="@hurt", head=(0.25, 0, 0)), 0.4),
        ("m:crossed-0.3", "priest", dict(face=0.6 + PI2, head=(0, 0, 0)), 0.4),
        ("m:crossed", "priest", dict(x=-0.1, y=0.95), 0.9), ("m:crossed+0.9", "priest", dict(face=PI2), 0.3),
        ("m:crossed+1.0", "priest", dict(x=4.2, y=0.95), "b5+1.0"),
        # the Levite does the same
        ("b4-1.0", "levite", dict(x=-0.8, y=0.05), "b4+1.4"),
        ("b4+1.5", "levite", dict(face="@hurt", sad=0.3), 0.4),
        ("m:same-0.4", "levite", dict(face=0.6 + PI2, sad=0.0), 0.4),
        ("m:same-0.1", "levite", dict(x=0.0, y=1.0), 0.9), ("m:same+0.8", "levite", dict(face=PI2), 0.3),
        ("m:same+0.9", "levite", dict(x=4.4, y=1.0), "b6+1.0"),
        # the Samaritan and his donkey
        ("b5-0.6", "sam", dict(x=-0.5, y=-0.1), "m:stopped"),
        ("b5-0.6", "donkey", dict(x=-1.15, y=-0.1), "m:stopped"),
        ("m:stopped-0.2", "sam", dict(face="@hurt"), 0.4),
        ("m:stopped+0.2", "sam", dict(x=HURT[0] - 0.25, y=HURT[1] + 0.3, kneel=0.5, arms="reach", face="@hurt"),
         0.8),
        ("m:bandaged", "oil", dict(s=1.0), 0.35),
        ("m:bandaged+0.2", "hurt", dict(eyes=0.0, head=(0, 0, 0)), 0.6),
        # onto the donkey
        ("m:donkey-0.6", "donkey", dict(x=HURT[0] + 0.15, y=HURT[1] + 0.55), 0.8),
        ("m:donkey-0.2", "sam", dict(kneel=0.0, arms="down"), 0.4),
        ("m:donkey", "hurt", dict(lie=0.0, kneel=0.5, x=HURT[0] + 0.15, y=HURT[1] + 0.55, z=0.62, face=PI2,
                                  s=0.95), 0.6),
        ("m:donkey+0.4", "oil", dict(s=0.0), 0.3),
        # to the inn
        ("m:donkey+0.8", "sam", dict(face=PI2), 0.3),
        ("m:donkey+1.0", "sam", dict(x=INN_DOOR[0] - 0.85, y=INN_DOOR[1] - 0.45), "m:inn+0.8"),
        ("m:donkey+1.0", "donkey", dict(x=INN_DOOR[0] - 1.35, y=INN_DOOR[1] - 0.55), "m:inn+0.8"),
        ("m:donkey+1.0", "hurt", dict(x=INN_DOOR[0] - 1.35, y=INN_DOOR[1] - 0.55), "m:inn+0.8"),
        ("m:inn+0.6", "keeper", dict(x=INN_DOOR[0], y=INN_DOOR[1], face="@sam"), 0.8),
        ("m:paid-0.6", "sam", dict(face="@keeper", armR="reach"), 0.4),
        ("m:paid", "pay", dict(s=1.0), 0.3), ("m:paid+0.8", "sam", dict(armR="down"), 0.4),
        ("m:paid+0.3", "keeper", dict(joy=0.8), 0.4), ("m:paid+0.3", "hurt", dict(joy=0.6), 0.6),
        # back to the question
        ("b7", "jesus", dict(face="@asker", armR="open"), 0.4),
        ("m:mercy-0.6", "asker", dict(head=(0.25, 0, 0)), 0.4), ("m:mercy+0.4", "asker", dict(head=(0, 0, 0)), 0.4),
        ("m:go-0.2", "jesus", dict(armR="point"), 0.4), ("b8", "jesus", dict(armR="down"), 0.5),
        ("b8+0.5", "pip", dict(look=1.0, face=0.5), 0.8),
    ],
    shots=[
        ("b1", (HURT[0] - 0.85, HURT[1], 0.22), -80, 18, 2.6, 50, 0.2),
        ("b2", "@jesus|asker", -90, 5, 3.0, 50, 0.05),
        ("b3", (0.0, -0.2, 0.5), -95, 12, 5.0, 45, 0.05),
        ("m:crossed+1.6", "@priest|hurt", -96, 8, 4.0, 45, 0.04),
        ("b5", "@levite|hurt", -84, 8, 4.0, 45, 0.04),
        ("m:stopped+0.2", "@sam", -96, 6, 3.4, 48, 0.04),
        ("m:donkey+0.8", "@sam|hurt", -76, 12, 2.6, 50, 0.06),
        ("b7", "@sam", -92, 7, 4.2, 45, 0.03),
        ("b8", "@jesus|asker", -72, 5, 2.7, 55, 0.08),
        (None, "@pip", -85, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:crossed+0.2", "b4", "priest", "PASSED BY"), ("m:same+0.2", "b5", "levite", "PASSED BY"),
          ("m:bandaged+0.2", "m:donkey", "sam", "STOPPED TO HELP"), ("m:paid+0.2", "b7", "sam", "PAID FOR IT ALL")],
    sfx=[("m:bandaged", "puff.wav", 0.08), ("m:paid", "ding.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)

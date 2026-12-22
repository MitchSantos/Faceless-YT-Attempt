"""Little Lamb Stories EP09: The First Christmas (Luke 2) - a Christmas Eve special."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
MANGER = (1.0, 0.85)
DOOR = (-0.3, 1.25)          # the inn's door
ANGEL = (-2.55, 1.55)

EP = dict(
    slug="nativity", title="THE FIRST CHRISTMAS", ref="Luke 2",
    verse=["\u201cFor unto you is born this day", "in the city of David a Saviour,", "which is Christ the Lord.\u201d"],
    verse_ref="LUKE 2:11 (KJV)",
    vo=dict(
        text=("There was no room for them anywhere... so the King of the whole world was born in a stable.\n"
              "Mary and Joseph traveled all the way to Bethlehem. But there was no room in the inn.\n"
              "So they stayed where the animals slept. That night, baby Jesus was born, and Mary laid him in a "
              "manger.\n"
              "Out in the fields, shepherds were watching their sheep.\n"
              "Suddenly, an angel appeared! \"Don't be afraid. I bring you good news of great joy. A Savior has been "
              "born!\"\n"
              "The shepherds ran to Bethlehem... and found the baby, just like the angel said.\n"
              "And they went home praising God for everything they had seen.\n"
              "God's greatest gift didn't come in a palace. He came in a manger... for everyone.\n"
              "Merry Christmas! Who will you share this good news with?"),
        beats=["There was", "Mary and", "So they", "Out in", "Suddenly", "The shepherds ran", "And they", "God's",
               "Merry"],
        marks={"stable": "stable", "bethlehem": "Bethlehem", "inn": "inn", "animals": "animals", "born": "born,",
               "laid": "laid", "manger": "manger.", "sheep": "sheep", "angel": "angel appeared", "afraid": "afraid",
               "joy": "great joy", "savior": "Savior", "ran": "ran", "found": "found", "praising": "praising",
               "palace": "palace", "everyone": "everyone"}),
    music=dict(sad="b1", resolve="b2"),
    endcard_at="w:Who-0.2",
    set=dict(road=(-0.3, 0.7), hills=14, stones=14, sun=None,
             trees=[(-3.7, 2.2, 0.9), (3.6, 2.1, 0.9), (-1.5, 2.9, 0.8), (2.4, 2.9, 0.8)],
             sheep=[(-2.45, -0.95, 0.4), (-2.25, 1.15, -0.6), (-3.65, 1.15, 1.2), (-1.7, 1.35, 2.0), (0.45, 1.3, 0.5)],
             decor=[("stable", dict(at=(1.0, 1.0))), ("manger", dict(at=MANGER)),
                    ("house", dict(at=(-0.5, 1.75))), ("house", dict(at=(-1.45, 2.35), w=1.0, h=0.8, wall="wall2")),
                    ("house", dict(at=(0.45, 2.55), w=0.9, h=0.75)), ("rocks", dict(at=(-3.4, -0.9), r=0.45, count=4))]),
    cast=dict(
        mary=dict(preset="woman2", x=MANGER[0] - 0.45, y=MANGER[1] - 0.15, face=PI2 - 0.35, kneel=0.8, joy=1.0),
        joseph=dict(preset="man4", x=MANGER[0] + 0.5, y=MANGER[1] - 0.05, face=-PI2 + 0.35, joy=1.0),
        donkey=dict(kind="donkey", x=1.7, y=1.25, face=-1.1, s=0.75),
        inn=dict(preset="man2", x=DOOR[0], y=DOOR[1], face=0.0, s=0.0),
        s1=dict(preset="shepherd", x=-3.10, y=0.45, face=0.3, s=0.0),
        s2=dict(preset="man3", robe=(0.46, 0.40, 0.30), x=-3.68, y=0.62, face=0.25, s=0.0),
        sboy=dict(preset="boy", robe=(0.52, 0.44, 0.34), x=-1.95, y=0.55, face=-0.3, s=0.0),
        angel=dict(preset="woman3", robe=(0.97, 0.95, 0.90), cloth=(0.97, 0.95, 0.90), x=ANGEL[0], y=ANGEL[1],
                   z=0.12, face=-0.2, s=0.0, arms="open"),
        pip=dict(kind="pip", x=1.9, y=-1.6, face=-0.4),
    ),
    props=dict(
        star=dict(kind="star", x=1.0, y=1.4, z=2.25, s=1.0),
        wings=dict(kind="wings", x=ANGEL[0], y=ANGEL[1] + 0.05, z=0.12, rz=-0.2, s=0.0),
        staff=dict(kind="staff", hold="joseph.R"),
        crook=dict(kind="staff", hold="s1.R", s=0.0),
        baby=dict(kind="baby", x=MANGER[0], y=MANGER[1], z=0.25, rz=0.0, s=1.0),
    ),
    keys=[
        # (cut) the long road to Bethlehem; no room at the inn
        ("b1", "mary", dict(x=-3.0, y=-0.4, face=PI2, kneel=0.0, joy=0.0), 0.05),
        ("b1", "joseph", dict(x=-2.6, y=-0.25, face=PI2, joy=0.0), 0.05),
        ("b1", "donkey", dict(x=-3.45, y=-0.25, face=PI2), 0.05), ("b1", "baby", dict(s=0.0), 0.05),
        ("b1-0.3", "mary", dict(x=-1.05, y=0.55), "m:inn-1.6"), ("b1-0.3", "joseph", dict(x=-0.65, y=0.75), "m:inn-1.6"),
        ("b1-0.3", "donkey", dict(x=-1.6, y=0.35), "m:inn-1.6"),
        ("m:inn-1.6", "joseph", dict(face="@inn"), 0.3), ("m:inn-1.6", "mary", dict(face="@inn"), 0.3),
        ("m:inn-1.6", "inn", dict(s=1.0), 0.05),
        ("m:inn-1.2", "joseph", dict(armR="open"), 0.3),
        ("m:inn-0.6", "inn", dict(head=(0, 0, 0.35), sad=0.6), 0.2), ("m:inn-0.4", "inn", dict(head=(0, 0, -0.35)), 0.2),
        ("m:inn-0.2", "inn", dict(head=(0, 0, 0.35)), 0.2), ("m:inn", "inn", dict(head=(0, 0, 0), armL="open"), 0.3),
        ("m:inn+0.3", "mary", dict(sad=0.7), 0.4), ("m:inn+0.3", "joseph", dict(sad=0.6, armR="down"), 0.4),
        # (cut) the stable; the baby is born and laid in the manger
        ("b2", "mary", dict(x=MANGER[0] - 0.45, y=MANGER[1] - 0.15, face=PI2 - 0.35, sad=0.0, joy=0.3), 0.05),
        ("b2", "joseph", dict(x=MANGER[0] + 0.5, y=MANGER[1] - 0.05, face=-PI2 + 0.35, sad=0.0), 0.05),
        ("b2", "donkey", dict(x=1.7, y=1.25, face=-1.1), 0.05), ("b2", "inn", dict(s=0.0), 0.05),
        ("m:born-0.3", "baby", dict(s=1.0), 0.05),
        ("m:born", "mary", dict(kneel=0.8, joy=1.0, arms="hug"), 0.5),
        ("m:laid+0.2", "mary", dict(armL="reach", armR="reach", lean=0.2), 0.5),
        ("m:manger", "joseph", dict(joy=1.0, head=(0.2, 0, 0)), 0.5),
        # the shepherds and their sheep; the angel
        *[("b3", n, dict(s=1.0), 0.04) for n in ("s1", "s2", "sboy", "crook")],
        ("b3+0.3", "s1", dict(face=-0.1), 0.6), ("b3+1.0", "sboy", dict(face=0.4, joy=0.4), 0.5),
        ("m:angel-0.2", "angel", dict(s=1.0), 0.35), ("m:angel-0.2", "wings", dict(s=1.0), 0.35), ("m:angel-0.2", "angel", dict(z=0.34), 0.9), ("m:angel-0.2", "wings", dict(z=0.34), 0.9),
        ("m:angel", "s1", dict(face="@angel", lean=-0.2, sad=0.5, armL=(-2.0, 0.7)), 0.3),
        ("m:angel+0.1", "s2", dict(face="@angel", lean=-0.2, sad=0.5), 0.3),
        ("m:angel+0.2", "sboy", dict(face="@angel", lean=-0.2, joy=0.0, armR=(-2.0, 0.7)), 0.3),
        ("m:afraid", "angel", dict(armL="open", armR="open"), 0.3),
        ("m:joy-0.3", "s1", dict(lean=0.0, sad=0.0, joy=0.8, armL="down", face=-0.3), 0.5),
        ("m:joy-0.2", "s2", dict(lean=0.0, sad=0.0, joy=0.8, face="@s1"), 0.5),
        ("m:joy", "sboy", dict(lean=0.0, joy=1.0, armR="down", face=-0.6), 0.5),
        ("m:savior-0.2", "angel", dict(armR="up"), 0.4),
        # they run to Bethlehem and find him
        ("b5", "angel", dict(s=0.0), 0.3), ("b5", "wings", dict(s=0.0), 0.3),
        ("m:ran-0.2", "s1", dict(x=0.10, y=0.05, face=PI2), "m:found-0.3"), ("m:ran-0.1", "s2", dict(x=-0.42, y=0.50, face=PI2), "m:found-0.2"),
        ("m:ran", "sboy", dict(x=1.78, y=0.05, face=PI2), "m:found-0.2"),
        ("m:found-0.3", "s1", dict(face="@baby", kneel=0.7, arms="pray"), 0.4),
        ("m:found-0.2", "s2", dict(face="@baby", kneel=0.7), 0.4),
        ("m:found", "sboy", dict(face="@baby", joy=1.0, kneel=0.5), 0.4),
        ("m:found", "mary", dict(armL="down", armR="down", lean=0.0, face="@s1"), 0.5),
        # home, praising God
        ("b6", "s1", dict(kneel=0.0, arms="down", joy=1.0, x=-0.62, y=-0.15, face=-PI2 + 0.5), 1.2), ("b6+0.95", "s1", dict(arms="up"), 0.45),
        ("b6+0.2", "s2", dict(kneel=0.0, joy=1.0, x=-1.28, y=-0.55, face=-PI2 + 0.5), 1.2), ("b6+1.2", "s2", dict(armL="up"), 0.45),
        ("b6+0.4", "sboy", dict(kneel=0.0, x=0.0, y=-0.62, face=-PI2 + 0.6), 1.3), ("b6+1.45", "sboy", dict(arms="up"), 0.45),
        ("b7", "mary", dict(face=PI2 - 0.4, head=(0.3, 0, 0)), 0.5),
        ("b8+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("w:so-0.2", "@mary|joseph", -90, 6, 3.6, 46, 0.05),
        ("b1", "@baby", -92, 14, 1.4, 55, 0.08),
        ("m:inn-1.6", "@mary|joseph", -78, 6, 3.8, 48, 0.05),
        ("b2", "@inn", -95, 4, 2.2, 58, 0.06),
        ("m:born-0.3", "@mary|joseph", -90, 1, 3.6, 40, 0.05),
        ("m:manger+0.4", "@mary|baby", -84, 12, 2.7, 50, 0.06),
        ("b3", "@baby", -92, 16, 1.3, 55, 0.08),
        ("m:angel-0.2", (-2.72, 0.6, 0.72), -90, 8, 5.2, 46, 0.05),
        ("m:joy-0.3", (-2.55, 1.0, 0.92), -90, 6, 4.3, 46, 0.06),
        ("b5", (-2.68, 0.8, 0.85), -90, 8, 5.2, 46, 0.05),
        ("m:found-0.3", "@s1", -76, 6, 3.6, 46, 0.05),
        ("b6", (0.80, 0.6, 0.62), -90, 14, 5.9, 46, 0.05),
        ("b7", (-0.62, -0.3, 0.85), -90, 6, 5.0, 45, 0.05),
        ("b8", (1.0, 0.9, 0.9), -90, 6, 4.0, 42, 0.06),
        ("end-5.2", "@baby", -92, 14, 1.4, 55, 0.06),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:bethlehem", "m:inn-1.6", "joseph", "BETHLEHEM"), ("m:manger+0.6", "b3", "baby", "A MANGER")],
    sfx=[("m:angel-0.2", "sparkle.wav", 0.12), ("m:found", "ding.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

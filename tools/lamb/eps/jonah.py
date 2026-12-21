"""Little Lamb Stories EP12: Jonah and the Big Fish (Jonah 1-3). Family-friendly: a friendly fish."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
WAVES = [(-1.6, -0.35), (1.7, -0.3), (-1.2, 0.8), (1.4, 0.85), (0.1, -0.7)]
CLOUDS = [(-1.6, 2.4, 2.4), (0.4, 2.6, 2.7), (2.0, 2.3, 2.3)]

PI2 = math.pi / 2
LAKE = (-1.1, 0.65)
SHIP = (-1.2, 0.35)
EDGE = (-1.15, 0.12)       # Jonah at the side of the ship
FISH = (-1.15, 0.55)       # where the fish surfaces (mouth toward the camera)
SHORE = (1.65, -0.55)      # where he is spat out
CITY = (2.55, 0.55)
FW = [(x * 0.6 - 1.1, y) for x, y in WAVES]


def weather(t, up, dur=0.8):
    out = []
    for j in range(len(FW)):
        out.append((t, f"w{j}", dict(s=1.0 if up else 0.0), dur))
    for j, (x, y, z) in enumerate(CLOUDS):
        out.append((t, f"c{j}", dict(x=x - 0.8, z=z) if up else dict(x=x + (6 if j % 2 else -6), z=z + 1.0), dur * 1.5))
    return out


EP = dict(
    slug="jonah", title="JONAH AND THE BIG FISH", ref="Jonah 1-3",
    verse=["\u201cI cried by reason of mine affliction", "unto the LORD, and he heard me.\u201d"],
    verse_ref="JONAH 2:2 (KJV)",
    vo=dict(
        text=("God told Jonah to go one way... so he ran the other way.\n"
              "God said, \"Go to the city of Nineveh, and tell them to turn back to me.\" But Jonah didn't want to. "
              "So he got on a ship going the opposite way.\n"
              "Then a great storm hit the ship. Jonah knew it was his fault. \"Throw me into the sea,\" he said, "
              "\"and the storm will stop.\"\n"
              "So they did... and the sea went calm. But God sent a giant fish, and it swallowed Jonah whole!\n"
              "For three days and three nights, Jonah prayed inside the fish.\n"
              "Then the fish spat him out onto dry land.\n"
              "This time, Jonah went to Nineveh. And the people listened, and turned back to God.\n"
              "You can't run so far that God can't find you.\n"
              "Is God asking you to do something hard right now?"),
        beats=["God told", "God said", "Then a great", "So they did", "For three", "Then the fish", "This time",
               "You can't", "Is God"],
        marks={"ran": "ran", "nineveh": "Nineveh", "didnt": "didn't want", "ship": "ship", "storm": "great storm",
               "fault": "fault", "throw": "Throw", "stop": "stop.", "calm": "calm.", "fish": "giant fish",
               "swallowed": "swallowed", "prayed": "prayed", "spat": "spat", "land": "dry land", "went": "went to",
               "listened": "listened", "turned": "turned back to God", "find": "find you"}),
    music=dict(sad="b2", resolve="b5"),
    endcard_at="w:Is-0.2",
    set=dict(road=False, hills=8, stones=8, sun=None,
             trees=[(-3.6, 2.4, 0.9), (1.4, 2.9, 0.8), (3.6, 2.2, 0.9)],
             decor=[("lake", dict(at=LAKE, rx=2.35, ry=1.75)),
                    ("house", dict(at=(2.4, 1.5))), ("house", dict(at=(3.35, 0.85), w=1.0, h=0.8, wall="wall2")),
                    ("house", dict(at=(1.55, 2.2), w=0.9, h=0.75)),
                    ("rocks", dict(at=(3.4, -0.9), r=0.4, count=4))]),
    cast=dict(
        jonah=dict(preset="man1", robe=(0.46, 0.38, 0.58), x=SHORE[0] - 0.15, y=SHORE[1] + 0.25, face=-0.6),
        s1=dict(preset="man3", hold="ship.robe", x=-0.68, y=0.0, face=PI2 - 0.3, kneel=0.7),
        s2=dict(preset="man4", hold="ship.robe", x=0.08, y=0.0, face=-0.2, kneel=0.7),
        p1=dict(preset="woman1", x=CITY[0] + 0.55, y=CITY[1] + 0.25, face=-PI2 + 0.3),
        p2=dict(preset="king", x=CITY[0] + 0.15, y=CITY[1] + 0.55, face=-PI2 + 0.5),
        p3=dict(preset="man2", x=CITY[0] + 0.85, y=CITY[1] - 0.2, face=-PI2 + 0.2),
        pip=dict(kind="pip", x=0.6, y=-1.75, face=-0.3),
    ),
    props=dict(
        ship=dict(kind="boat", x=SHIP[0], y=SHIP[1], z=0.0, args=dict(length=1.5, width=0.46)),
        fish=dict(kind="bigfish", x=FISH[0], y=FISH[1], z=-1.4, s=0.85),
        **{f"w{j}": dict(kind="wave", x=x, y=y, s=0.0) for j, (x, y) in enumerate(FW)},
        **{f"c{j}": dict(kind="stormcloud", args=dict(r=0.85), x=x + (6 if j % 2 else -6), y=y, z=z + 1.0)
           for j, (x, y, z) in enumerate(CLOUDS)},
    ),
    keys=[
        # the hook: Jonah turns and runs from the city
        ("1.0", "jonah", dict(face=-PI2 + 0.55, sad=0.3), 0.3),
        ("1.3", "jonah", dict(x=SHORE[0] - 1.1, y=SHORE[1] + 0.1), "b1-0.1"),
        # (cut) God's call; he does not want to go
        ("b1", "jonah", dict(x=SHORE[0] + 0.2, y=SHORE[1] + 0.35, face=0.9, sad=0.0, head=(-0.35, 0, 0)), 0.05),
        ("m:nineveh+0.4", "jonah", dict(face=PI2 - 0.2, armR="point"), 0.4),
        ("m:didnt-0.3", "jonah", dict(armR="down", arms="hips", face=-0.3, sad=0.6, head=(0, 0, 0.2)), 0.4),
        # (cut) on the ship going the other way
        ("m:ship-0.6", "jonah", dict(x=SHIP[0] + 0.72, y=SHIP[1], face=-0.4, kneel=0.7, arms="down", head=(0, 0, 0)), 0.05),
        # the storm; "throw me into the sea"
        *weather("m:storm-0.5", up=True, dur=1.0),
        ("m:storm+0.2", "s1", dict(sad=1.0, arms="up", lean=-0.2), 0.3), ("m:storm+0.3", "s2", dict(sad=1.0, armL="hug", armR="hug"), 0.3),
        ("m:storm+0.1", "ship", dict(rx=0.07), 0.45), ("m:storm+0.55", "ship", dict(rx=-0.07), 0.45),
        ("m:storm+1.0", "ship", dict(rx=0.07), 0.45), ("m:storm+1.45", "ship", dict(rx=-0.07), 0.45),
        ("m:storm+1.9", "ship", dict(rx=0.06), 0.45), ("m:storm+2.35", "ship", dict(rx=-0.06), 0.45),
        ("m:storm+2.8", "ship", dict(rx=0.05), 0.45), ("m:storm+3.25", "ship", dict(rx=-0.05), 0.45),
        ("m:fault-0.3", "jonah", dict(sad=1.0, head=(0.35, 0, 0)), 0.5),
        ("m:throw-0.3", "jonah", dict(head=(0, 0, 0), face=-PI2 + 0.3, armL=(-1.9, 0.45), armR=(-1.9, 0.45)), 0.4),
        ("m:stop", "s1", dict(face=PI2 - 0.2, arms="down", lean=0.0), 0.4),
        # over the side, and the sea goes calm
        ("b3", "jonah", dict(x=EDGE[0] + 0.55, y=EDGE[1] - 0.62, z=0.35, kneel=0.0, arms="up"), 0.6),
        ("b3+0.6", "jonah", dict(z=-0.9, s=0.6), 0.6), ("b3+1.2", "jonah", dict(s=0.0), 0.05),
        ("m:calm-0.6", "ship", dict(rx=0.0), 0.8),
        *weather("m:calm-0.6", up=False, dur=1.2),
        ("m:calm", "s1", dict(sad=0.2, arms="down", lean=0.0), 0.5), ("m:calm", "s2", dict(sad=0.2, arms="down"), 0.5),
        # the ship sails off, and only then the giant fish rises and swallows him
        ("m:calm+0.2", "ship", dict(x=SHIP[0] - 2.4, y=SHIP[1] + 1.1, rz=-0.5), "m:fish+0.1"),
        ("m:fish+0.15", "ship", dict(s=0.0), 0.05),
        ("m:fish-0.4", "fish", dict(z=0.1), 1.2),
        ("m:swallowed", "fish", dict(z=0.02), 0.3), ("m:swallowed+0.3", "fish", dict(z=0.1), 0.3),
        # three days praying inside (he kneels in the fish's open mouth)
        ("b4-0.1", "jonah", dict(x=FISH[0], y=FISH[1] - 0.98, z=0.12, s=0.6, face=0.0, kneel=0.8, arms="pray",
                                 head=(-0.35, 0, 0), sad=0.5), 0.05),
        ("m:prayed+0.6", "jonah", dict(sad=0.0, joy=0.4), 0.8),
        # spat out onto dry land
        ("b5", "jonah", dict(s=0.0), 0.05),
        ("m:spat", "jonah", dict(x=SHORE[0], y=SHORE[1], z=0.0, s=1.0, face=-0.5, kneel=0.8, arms="down",
                                 head=(0, 0, 0), joy=0.0), 0.05),
        ("m:spat", "fish", dict(x=SHORE[0] - 1.6, y=SHORE[1] + 0.9), 0.05),
        ("m:land+0.2", "jonah", dict(kneel=0.0, joy=0.8), 0.6),
        # this time he goes; Nineveh listens
        ("b6", "jonah", dict(x=CITY[0] - 0.4, y=CITY[1] - 0.1, face=PI2 - 0.2, joy=0.4), 0.05),
        ("b6", "fish", dict(z=-1.5), 0.05),
        ("m:went+0.4", "jonah", dict(arms="open"), 0.4),
        ("m:listened-0.3", "p2", dict(face="@jonah", head=(0.2, 0, 0)), 0.4), ("m:listened-0.2", "p1", dict(face="@jonah"), 0.4),
        ("m:listened", "p3", dict(face="@jonah"), 0.4),
        ("m:turned-0.4", "p2", dict(kneel=0.7, arms="pray", head=(-0.3, 0, 0)), 0.6),
        ("m:turned-0.2", "p1", dict(kneel=0.7, arms="pray"), 0.6), ("m:turned", "p3", dict(kneel=0.7, arms="pray"), 0.6),
        ("b7", "jonah", dict(arms="down", face=-0.3, joy=1.0), 0.5),
        ("b8+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("b1", "@jonah", -118, 6, 2.6, 50, 0.06),
        ("m:ship-0.6", "@jonah", -80, 4, 2.2, 55, 0.06),
        ("b2+0.2", (SHIP[0], SHIP[1], 0.6), -92, 10, 3.6, 40, 0.05),
        ("m:fault-0.3", (SHIP[0], SHIP[1], 0.6), -95, 8, 3.4, 40, 0.05),
        ("b3", "@jonah", -75, 5, 2.2, 55, 0.06),
        ("m:fish-0.4", (SHIP[0], SHIP[1] - 0.2, 0.5), -90, 10, 3.8, 40, 0.04),
        ("b4-0.1", (FISH[0], FISH[1] - 0.3, 0.55), -90, 6, 3.6, 40, 0.04),
        ("b5", "@jonah", -90, 8, 2.4, 50, 0.06),
        ("b6", "@jonah", -75, 6, 2.5, 50, 0.06),
        ("b7", "@jonah|p2", -100, 6, 2.8, 48, 0.05),
        ("end-5.2", "@jonah", -80, 5, 2.2, 55, 0.08),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:nineveh+0.3", "m:didnt", "jonah", "GO TO NINEVEH"), ("m:prayed", "b5", "jonah", "3 DAYS + 3 NIGHTS")],
    sfx=[("b3+0.9", "puff.wav", 0.12), ("m:swallowed", "puff.wav", 0.10), ("m:spat", "boing.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

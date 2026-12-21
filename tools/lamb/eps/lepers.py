"""Little Lamb Stories EP16: The Ten Lepers, the one who came back to say thank you (Luke 17:11-19)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
JESUS = (0.95, 0.4)
AT_FEET = (0.52, 0.32)
# the ten, waiting in two rows far from the road; l0 (front right) is the one who comes back
SPOTS = [(-0.85, 0.7), (-1.1, 0.72), (-1.35, 0.68), (-1.6, 0.72), (-1.85, 0.7),
         (-0.98, 1.0), (-1.23, 1.02), (-1.48, 0.98), (-1.73, 1.02), (-1.98, 1.0)]
PRESETS = ["man3", "man1", "man2", "man4", "shepherd", "man2", "man4", "man1", "elder", "man3"]
MEN = [f"l{i}" for i in range(10)]
GONE = (-1.6, 1.5)   # the far side, toward the town and the priests (they walk out of the set)
BZ = 0.3             # height of the bandage ring round each sick man


def move(t, n, x, y, dur, **kw):
    """Keys that move a sick man and his bandage ring together."""
    return [(t, n, dict(x=x, y=y, **kw), dur), (t, "b" + n, dict(x=x, y=y), dur), (t, "c" + n, dict(x=x, y=y), dur)]


EP = dict(
    slug="lepers", title="THE TEN LEPERS", ref="Luke 17",
    verse=["\u201cAnd one of them,", "when he saw that he was healed,", "turned back,",
           "and with a loud voice glorified God.\u201d"],
    verse_ref="LUKE 17:15 (KJV)",
    vo=dict(
        text=("Ten men were healed... but only one came back to say thank you.\n"
              "Ten men had a terrible skin sickness. They had to live far away from everyone else, all alone.\n"
              "One day, they saw Jesus walking by. They shouted from far away, \"Jesus, Master, have mercy on us!\"\n"
              "Jesus called back, \"Go, show yourselves to the priests.\"\n"
              "So they went. And on the way... their sickness disappeared! They were all healed!\n"
              "Nine of them kept on running. But one of them turned around.\n"
              "He ran back, shouting praises to God, and knelt at Jesus' feet. \"Thank you!\"\n"
              "Jesus asked, \"Weren't there ten? Where are the other nine?\"\n"
              "Then he smiled. \"Get up and go. Your faith has made you well.\"\n"
              "God has done so much for us. Let's always remember to say thank you.\n"
              "What are you thankful for today?"),
        beats=["Ten men were", "Ten men had", "One day", "Jesus called", "So they went", "Nine of them",
               "He ran back", "Jesus asked", "Then he smiled", "God has done", "What are you"],
        marks={"thanks": "thank you.", "sickness": "skin sickness", "alone": "all alone", "saw": "saw Jesus",
               "shouted": "shouted", "mercy": "mercy", "go": "Go,", "priests": "priests", "went": "they went",
               "way": "on the way", "gone": "disappeared", "healed": "all healed", "running": "running",
               "turned": "turned around", "praises": "praises", "knelt": "knelt", "thankyou": "Thank you!",
               "ten": "ten?", "nine": "other nine", "smiled": "smiled", "getup": "Get up", "well": "well.",
               "remember": "remember"}),
    music=dict(sad="b1", resolve="b4"),
    endcard_at="w:What-0.2",
    set=dict(road=(0.6, 0.45), hills=10, stones=10, sun=(-1.8, 4.4, 2.5),
             trees=[(-3.6, 2.3, 0.9), (-2.3, 2.9, 0.8), (2.4, 2.8, 0.85), (3.6, 2.0, 0.9)],
             decor=[("rocks", dict(at=(-1.4, 1.45), r=0.5, count=6)), ("rocks", dict(at=(3.3, -0.9), r=0.4, count=4)),
                    ("bush", dict(at=(-2.5, 0.4), thorns=True, r=0.35))]),
    cast=dict(
        # the hook: the one who came back, kneeling at Jesus' feet
        jesus=dict(preset="jesus", x=JESUS[0], y=JESUS[1], face=-PI2 + 0.5, joy=0.8),
        d1=dict(preset="man4", x=1.35, y=0.75, face=-PI2 + 0.4, s=0.0),
        **{n: dict(preset=PRESETS[i], x=SPOTS[i][0], y=SPOTS[i][1], face=0.3, sad=0.8) for i, n in enumerate(MEN)
           if i > 0},
        l0=dict(preset="man3", x=AT_FEET[0], y=AT_FEET[1], face=PI2 - 0.2, kneel=0.9, lean=0.3, joy=1.0, arms="pray"),
        pip=dict(kind="pip", x=1.95, y=-1.6, face=-0.3),
    ),
    props={
        **{"b" + n: dict(kind="bandage", x=SPOTS[i][0], y=SPOTS[i][1], z=BZ, s=0.0 if i == 0 else 1.6)
           for i, n in enumerate(MEN)},
        **{"c" + n: dict(kind="bandage", x=SPOTS[i][0], y=SPOTS[i][1], z=BZ + 0.2, s=0.0 if i == 0 else 1.35)
           for i, n in enumerate(MEN)},
    },
    keys=[
        # hook pose for l0 (no bandage: he is already healed)
        # (cut) the ten, alone and sick, far from everyone
        ("b1", "l0", dict(x=SPOTS[0][0], y=SPOTS[0][1], face=0.3, kneel=0.0, lean=0.0, joy=0.0, sad=0.8,
                          arms="down"), 0.05),
        ("b1", "bl0", dict(s=1.6), 0.05), ("b1", "cl0", dict(s=1.35), 0.05),
        ("b1", "jesus", dict(x=2.6, y=0.3, s=0.0, joy=0.0), 0.05),
        *[(f"m:alone-{0.1 * i:.1f}", n, dict(head=(0.25, 0, 0)), 0.6) for i, n in enumerate(MEN[:5])],
        # Jesus walks by on the road
        ("b2-0.3", "jesus", dict(s=1.0), 0.3), ("b2-0.3", "d1", dict(x=2.9, y=0.7, s=1.0), 0.05),
        ("b2", "jesus", dict(x=JESUS[0], y=JESUS[1], face=-PI2 + 0.2), "m:mercy-0.4"),
        ("b2+0.4", "d1", dict(x=1.35, y=0.75, face=-PI2 + 0.2), "m:mercy-0.2"),
        *[(f"m:saw+{0.08 * i:.2f}", n, dict(head=(0, 0, 0), face=0.9), 0.4) for i, n in enumerate(MEN)],
        *[(f"m:shouted+{0.06 * i:.2f}", n, dict(arms="up" if i % 3 == 0 else "reach", lean=0.1), 0.3)
          for i, n in enumerate(MEN)],
        ("m:mercy-0.2", "jesus", dict(face=-PI2 + 0.45), 0.5),
        # "go, show yourselves to the priests"
        ("m:go-0.3", "jesus", dict(armR="point"), 0.3),
        *[(f"m:go+{0.05 * i:.2f}", n, dict(arms="down", lean=0.0), 0.4) for i, n in enumerate(MEN)],
        ("b4-0.4", "jesus", dict(armR="down"), 0.5),
        # they go; on the way, healed
        *[k for i, n in enumerate(MEN) for k in
          [(f"m:went-0.2", n, dict(face=PI2 + 2.4), 0.4)] +
          move(f"m:went+{0.04 * i:.2f}", n, SPOTS[i][0] - 0.25, SPOTS[i][1] + 0.35, "m:gone+0.2")],
        *[(f"m:gone+{0.05 * i:.2f}", r + n, dict(s=0.0), 0.35) for i, n in enumerate(MEN) for r in "bc"],
        *[(f"m:gone+{0.05 * i:.2f}", n, dict(sad=0.0, joy=1.0, face=0.2), 0.35) for i, n in enumerate(MEN)],
        *[(f"m:healed-0.2+{0.05 * i:.2f}", n, dict(arms="up"), 0.3) for i, n in enumerate(MEN)],
        # nine keep running; one turns around
        *[k for i, n in enumerate(MEN[1:], 1) for k in [
            (f"b5-0.2", n, dict(arms="down", face=PI2 + 2.4), 0.3),
            (f"b5+{0.05 * i:.2f}", n, dict(x=GONE[0] - 0.9 - 0.15 * i, y=GONE[1] + 0.25 * (i % 3)), 2.4),
            (f"b5+{2.2 + 0.05 * i:.2f}", n, dict(s=0.0), 0.3)]],
        ("b5-0.2", "l0", dict(arms="down"), 0.3),
        ("m:turned-0.2", "l0", dict(face=PI2 - 0.4), 0.5),
        # he runs back, praising God, and kneels at Jesus' feet
        ("b6-0.2", "l0", dict(x=AT_FEET[0], y=AT_FEET[1], arms="up"), "m:knelt"),
        ("m:praises+0.6", "l0", dict(arms="down"), 0.4),
        ("m:knelt-0.1", "l0", dict(face=PI2 - 0.2, kneel=0.9, lean=0.3, arms="pray"), 0.5),
        ("m:knelt", "jesus", dict(face="@l0", joy=0.7), 0.5),
        # "where are the other nine?"
        ("b7", "jesus", dict(joy=0.0, armL="open", face=-0.9), 0.4),
        ("m:nine-0.2", "jesus", dict(armL="down", face="@l0"), 0.5),
        ("m:nine", "l0", dict(lean=0.1, head=(-0.2, 0, 0)), 0.5),
        # "get up and go"
        ("m:smiled-0.2", "jesus", dict(joy=1.0), 0.4),
        ("m:getup-0.2", "jesus", dict(armR="reach"), 0.4),
        ("m:getup+0.3", "l0", dict(kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), face="@jesus"), 0.6),
        ("m:well", "jesus", dict(armR="down"), 0.5),
        ("b9", "jesus", dict(face=-0.3), 0.5), ("b9+0.2", "l0", dict(face=0.3), 0.5),
        ("b10+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("b1", "@l0|jesus", -90, 10, 2.5, 50, 0.05),
        ("b2", (-1.4, 0.85, 0.45), -90, 12, 3.9, 40, 0.04),
        ("m:shouted-0.2", "@jesus", -95, 8, 2.6, 48, 0.05),
        ("b3", (-1.4, 0.85, 0.5), -80, 9, 3.5, 42, 0.05),
        ("b4", "@jesus", -108, 6, 2.2, 52, 0.06),
        ("b5", (-1.6, 1.05, 0.45), -95, 12, 3.4, 40, 0.04),
        ("m:turned-0.3", (-1.6, 1.25, 0.45), -90, 12, 4.0, 40, 0.04),
        ("b6", "@l0", -72, 8, 2.6, 48, 0.05),
        ("m:knelt-0.6", "@l0", -80, 8, 2.4, 48, 0.05),
        ("b7", "@l0|jesus", -90, 10, 2.4, 50, 0.05),
        ("b8", "@jesus", -108, 6, 2.2, 52, 0.05),
        ("end-5.2", "@l0|jesus", -90, 8, 2.4, 50, 0.05),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:healed", "b5", "l5", "ALL 10 HEALED"), ("m:thankyou-0.4", "b7", "l0", "ONLY 1 CAME BACK")],
    sfx=[("m:gone", "sparkle.wav", 0.12), ("m:thankyou", "ding.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

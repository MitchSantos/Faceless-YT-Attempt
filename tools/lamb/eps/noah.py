"""Little Lamb Stories EP13: Noah's Ark (Genesis 6-9). Family-friendly: the flood is only rising water."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
ARK = (0.5, 0.95)
DOOR = (0.75, 0.3)
CLOUDS = [(-1.8, 2.4, 2.5), (0.3, 2.6, 2.8), (2.2, 2.3, 2.4)]
# two by two: (name, kind, scale, start x, delay)
PAIRS = [("lion1", "lion", 0.55, -3.0, 1.3), ("lion2", "lion", 0.5, -3.45, 1.45),
         ("sheep1", "lamb", 0.42, -3.0, 2.1), ("sheep2", "lamb", 0.4, -3.4, 2.25),
         ("donkey1", "donkey", 0.55, -3.1, 2.85), ("pig1", "pig", 0.8, -3.0, 3.85), ("pig2", "pig", 0.75, -3.35, 4.0)]
OUT = {"lion1": (1.75, 0.15, -0.5), "lion2": (2.15, 0.35, -0.7), "sheep1": (-0.45, 0.05, 0.4),
       "sheep2": (-0.75, 0.3, 0.6), "donkey1": (2.2, -0.35, -0.9), "pig1": (-1.2, -0.25, 0.5), "pig2": (-1.5, 0.05, 0.7)}

EP = dict(
    slug="noah", title="NOAH'S ARK", ref="Genesis 6-9",
    verse=["\u201cI do set my bow in the cloud,", "and it shall be for a token", "of a covenant between me",
           "and the earth.\u201d"],
    verse_ref="GENESIS 9:13 (KJV)",
    vo=dict(
        text=("Everyone laughed at him for building a giant boat... on dry land.\n"
              "Noah loved God, even when nobody else did. So God told him, \"Build an ark. A great flood is coming.\"\n"
              "So Noah built it, plank by plank, year after year, while people laughed.\n"
              "Then the animals came, two by two: lions, sheep, donkeys, even pigs... and Noah's family went inside.\n"
              "Then the rain began. It rained for forty days and forty nights, until water covered the whole earth.\n"
              "But inside the ark, everyone was safe.\n"
              "When the water went down, a dove brought back an olive leaf. And God put a rainbow in the sky... "
              "a promise to never flood the earth again.\n"
              "God always keeps his promises.\n"
              "What promise from God are you holding on to?"),
        beats=["Everyone laughed", "Noah loved", "So Noah", "Then the animals", "Then the rain", "But inside",
               "When the water", "God always", "What promise"],
        marks={"boat": "giant boat", "land": "dry land", "loved": "loved God", "ark": "Build an ark",
               "flood": "flood", "built": "built it", "plank": "plank by plank", "laughed": "laughed.",
               "animals": "animals came", "two": "two by two", "lions": "lions", "sheep": "sheep",
               "donkeys": "donkeys", "pigs": "pigs", "family": "family", "rain": "rain began", "forty": "forty days",
               "earth": "whole earth", "safe": "safe", "down": "went down", "dove": "dove", "leaf": "olive leaf",
               "rainbow": "rainbow", "promise": "promise", "keeps": "keeps"}),
    music=dict(sad="b4", resolve="b6"),
    endcard_at="w:What-0.2",
    set=dict(road=(-0.1, 0.7), hills=10, stones=10, sun=(-1.8, 4.4, 2.5),
             trees=[(-3.6, 2.3, 0.9), (-1.6, 2.9, 0.8), (2.7, 2.8, 0.85), (3.6, 2.0, 0.9)],
             decor=[("rocks", dict(at=(3.4, -0.9), r=0.4, count=4))]),
    cast=dict(
        noah=dict(preset="elder", x=-0.25, y=0.15, face=PI2 - 0.9),
        wife=dict(preset="woman2", x=-1.0, y=0.55, face=PI2 - 0.6),
        m1=dict(preset="man2", x=-1.9, y=-0.35, face=PI2 - 0.3, joy=1.0),
        m2=dict(preset="woman1", x=-2.35, y=0.3, face=PI2 - 0.5, joy=1.0),
        **{n: dict(kind=k, x=x0, y=-0.15 if i % 2 == 0 else 0.15, face=PI2, s=0.0, h=0.5)
           for i, (n, k, sc, x0, d) in enumerate(PAIRS)},
        pip=dict(kind="pip", x=1.9, y=-1.65, face=-0.3),
    ),
    props=dict(
        ark=dict(kind="ark", x=ARK[0], y=ARK[1], z=0.0),
        flood=dict(kind="flood", x=0.0, y=0.0, z=-0.2),
        rainbow=dict(kind="rainbow", x=ARK[0], y=2.7, z=0.3, s=0.0),
        dove=dict(kind="dove", x=-3.2, y=0.6, z=2.4, s=0.0),
        **{f"c{j}": dict(kind="stormcloud", args=dict(r=0.9), x=x + (6 if j % 2 else -6), y=y, z=z + 1.0)
           for j, (x, y, z) in enumerate(CLOUDS)},
    ),
    keys=[
        # the hook: people laughing at a giant boat on dry land
        *[(f"{0.2 + 0.35 * i:.2f}", m, dict(head=(-0.3 if i % 2 == 0 else -0.1, 0, 0)), 0.3)
          for i in range(10) for m in ("m1", "m2")],
        ("m:land", "m1", dict(armR="point"), 0.3),
        # Noah loves God; "build an ark"
        ("b1", "m1", dict(head=(0, 0, 0), armR="down", joy=0.0), 0.05), ("b1", "m2", dict(head=(0, 0, 0), joy=0.0), 0.05),
        ("b1+0.3", "noah", dict(face=-0.2, head=(-0.4, 0, 0), arms="pray"), 0.6),
        ("m:ark-0.2", "noah", dict(head=(-0.55, 0, 0), arms="open"), 0.5),
        # plank by plank, while people laughed
        ("b2", "noah", dict(x=0.1, y=0.3, face=PI2 - 0.5, head=(0, 0, 0), arms="down", armR="shoulder"), 0.05),
        ("m:built", "noah", dict(wave=1.0), 0.3), ("b3-0.3", "noah", dict(wave=0.0, armR="down"), 0.3),
        ("m:laughed-0.6", "m1", dict(joy=1.0, armR="point", head=(-0.3, 0, 0)), 0.3),
        ("m:laughed-0.4", "m2", dict(joy=1.0, head=(-0.3, 0, 0)), 0.3),
        ("m:laughed+0.1", "m1", dict(head=(-0.1, 0, 0)), 0.25), ("m:laughed+0.35", "m1", dict(head=(-0.3, 0, 0)), 0.25),
        ("m:laughed+0.2", "m2", dict(head=(-0.1, 0, 0)), 0.25),
        # (cut) the animals come two by two; the family goes in
        ("b3", "m1", dict(s=0.0), 0.05), ("b3", "m2", dict(s=0.0), 0.05),
        ("b3", "noah", dict(x=DOOR[0] + 0.55, y=DOOR[1] - 0.2, face=-PI2 + 0.4, armR="down", joy=0.8), 0.05),
        ("b3", "wife", dict(x=DOOR[0] + 0.95, y=DOOR[1] + 0.05, face=-PI2 + 0.3, joy=0.8), 0.05),
        *[k for i, (n, k_, sc, x0, d) in enumerate(PAIRS) for k in (
            (f"b3+{d:.2f}", n, dict(s=sc), 0.1),
            (f"b3+{d + 0.1:.2f}", n, dict(x=DOOR[0] - 0.25 - 0.18 * (i % 2), y=DOOR[1] - 0.05 + 0.12 * (i % 2)), 3.2),
            (f"b3+{d + 3.3:.2f}", n, dict(s=0.0), 0.25))],
        ("m:family", "noah", dict(x=DOOR[0], y=DOOR[1] + 0.1, face=PI2 + 1.2), 1.2),
        ("m:family+0.2", "wife", dict(x=DOOR[0] + 0.15, y=DOOR[1] + 0.2, face=PI2 + 1.2), 1.2),
        ("m:family+1.2", "noah", dict(s=0.0), 0.2), ("m:family+1.4", "wife", dict(s=0.0), 0.2),
        # the rain and the flood (nobody is shown in the water)
        ("b4", "pip", dict(s=0.0), 0.05),
        *[(f"b4-0.2", f"c{j}", dict(x=x, z=z), 1.4) for j, (x, y, z) in enumerate(CLOUDS)],
        ("m:rain", "flood", dict(z=0.42), "m:earth+0.4"), ("m:rain", "ark", dict(z=0.3), "m:earth+0.4"),
        # safe inside: Noah and his wife at the rail
        ("b5", "noah", dict(x=ARK[0] - 0.25, y=ARK[1] - 0.4, z=0.3 + 0.5, face=-0.2, s=0.75, joy=0.6), 0.05),
        ("b5", "wife", dict(x=ARK[0] + 0.25, y=ARK[1] - 0.4, z=0.3 + 0.5, face=-0.4, s=0.7, joy=0.6), 0.05),
        ("m:safe", "noah", dict(arms="open", joy=1.0), 0.4), ("m:safe+0.2", "wife", dict(joy=1.0), 0.4),
        # the water goes down; the dove; the rainbow
        *[(f"b6-0.2", f"c{j}", dict(x=x + (6 if j % 2 else -6), z=z + 1.0), 1.6) for j, (x, y, z) in enumerate(CLOUDS)],
        ("m:down-0.3", "flood", dict(z=-0.2), 1.6), ("m:down-0.3", "ark", dict(z=0.0), 1.6),
        ("m:down-0.3", "noah", dict(z=0.5, arms="down"), 1.6), ("m:down-0.3", "wife", dict(z=0.5), 1.6),
        ("m:dove-0.4", "dove", dict(s=1.0), 0.1),
        ("m:dove-0.3", "dove", dict(x=ARK[0] - 0.05, y=ARK[1] - 0.45, z=1.55), 1.4),
        ("m:dove-0.1", "noah", dict(armR="reach", face=-0.6), 0.5),
        ("m:rainbow-0.4", "rainbow", dict(s=1.0), 0.8),
        ("m:rainbow", "noah", dict(head=(-0.4, 0, 0), arms="up"), 0.5), ("m:rainbow+0.1", "wife", dict(head=(-0.4, 0, 0)), 0.5),
        # (cut) on dry ground again, the animals out and about
        ("b7", "noah", dict(x=0.05, y=0.05, z=0.0, s=1.0, face=-0.3, arms="open", head=(-0.2, 0, 0)), 0.05),
        ("b7", "wife", dict(x=0.55, y=0.15, z=0.0, s=1.0, face=-0.5), 0.05),
        ("b7", "dove", dict(x=0.32, y=-0.05, z=1.35), 0.05),
        *[(f"b7", n, dict(x=OUT[n][0], y=OUT[n][1], face=OUT[n][2], s=sc), 0.05) for n, k_, sc, x0, d in PAIRS],
        ("b7", "pip", dict(s=0.62), 0.05),
        ("b8+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("m:boat", "@m1|m2", -95, 5, 3.0, 48, 0.06),
        ("b1", (0.2, 0.6, 0.75), -90, 8, 4.8, 38, 0.05),
        ("b2", "@noah", -60, 6, 2.2, 55, 0.06),
        ("m:laughed-0.6", "@noah", -115, 6, 2.8, 48, 0.05),
        ("b3", "@m1|m2", -75, 5, 2.6, 50, 0.06),
        ("m:family", (-0.9, 0.05, 0.35), -90, 10, 3.6, 40, 0.04),
        ("b4", (DOOR[0] + 0.2, DOOR[1] + 0.2, 0.6), -95, 6, 2.8, 45, 0.05),
        ("b5+0.1", (ARK[0], ARK[1] - 0.2, 0.8), -90, 12, 5.0, 38, 0.04),
        ("b6", "@noah|wife", -85, 6, 2.6, 50, 0.05),
        ("m:rainbow-0.4", "@noah", -70, 8, 2.4, 52, 0.06),
        ("b7", (ARK[0], ARK[1] + 0.5, 1.2), -90, 4, 5.4, 36, 0.03),
        ("end-5.2", "@noah|wife", -80, 6, 2.6, 50, 0.06),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:two", "b4", "ark", "TWO BY TWO"), ("m:forty", "b5", "ark", "40 DAYS + 40 NIGHTS")],
    sfx=[("m:rain", "puff.wav", 0.06), ("m:rainbow-0.3", "sparkle.wav", 0.12), ("m:dove+0.8", "ding.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

"""Little Lamb Stories EP10: The Prodigal Son (Luke 15). Family-friendly: the 'wild living' is a party."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
FATHER = (-2.3, 0.45)
PARTY = (1.5, 0.2)
PEN = (2.6, 0.7)        # where the son sits by the pigs
HUG = (-0.3, -0.05)

EP = dict(
    slug="prodigal", title="THE LOST SON", ref="Luke 15",
    verse=["\u201cFor this my son was dead,", "and is alive again;", "he was lost, and is found.\u201d"],
    verse_ref="LUKE 15:24 (KJV)",
    vo=dict(
        text=("He took half his father's money... and walked away from home.\n"
              "A young man said to his father, \"Give me my share now.\" So his father did, and the son left for a "
              "faraway country.\n"
              "He spent it all on wild parties, until every coin was gone.\n"
              "Then a famine came, and the only job he could find was feeding pigs. He was so hungry, even the pigs' "
              "food looked good.\n"
              "Then he thought, \"My father's servants have plenty. I'll go home and say, I'm not worthy to be your "
              "son.\"\n"
              "But while he was still far away, his father saw him... and ran to him, and hugged him.\n"
              "\"Bring the best robe! Let's celebrate! My son was lost... and now he's found!\"\n"
              "No matter how far you've gone, God is waiting to run to you.\n"
              "Who do you need to welcome home today?"),
        beats=["He took", "A young", "He spent", "Then a famine", "Then he thought", "But while", "\"Bring", "No matter",
               "Who do"],
        marks={"share": "share", "left": "left", "parties": "parties", "gone": "gone.", "famine": "famine",
               "pigs": "pigs.", "hungry": "hungry", "servants": "servants", "home": "go home", "worthy": "worthy",
               "far": "far away", "saw": "saw him", "ran": "ran", "hugged": "hugged", "robe": "best robe",
               "celebrate": "celebrate", "lost": "lost", "found": "found!", "run": "run to you"}),
    music=dict(sad="b2", resolve="b5"),
    endcard_at="w:Who-0.2",
    set=dict(hills=12, stones=16, sun=(-1.8, 4.4, 2.6),
             trees=[(-3.6, 2.2, 1.0), (-1.4, 2.8, 0.85), (1.0, 2.9, 0.8), (3.6, 2.1, 0.9)],
             decor=[("house", dict(at=(-2.75, 1.35))), ("fence", dict(at=(2.65, 1.05), length=1.7, posts=6)),
                    ("mud", dict(at=(2.65, 1.55), r=0.8)), ("bush", dict(at=(0.6, 1.4), thorns=False)),
                    ("rocks", dict(at=(3.5, -0.6), r=0.4, count=4))]),
    cast=dict(
        father=dict(preset="elder", x=FATHER[0], y=FATHER[1], face=0.6),
        son=dict(preset="man2", robe=(0.44, 0.30, 0.56), x=-1.6, y=0.0, face=PI2, joy=0.6),
        p1=dict(preset="woman1", robe=(0.70, 0.52, 0.30), x=2.05, y=0.55, face=-1.0, s=0.0),
        p2=dict(preset="man3", x=1.0, y=0.6, face=1.0, s=0.0),
        pig1=dict(kind="pig", x=2.35, y=1.5, face=-0.4, s=0.0, h=0.4),
        pig2=dict(kind="pig", x=2.95, y=1.35, face=0.5, s=0.0, h=0.4),
        pig3=dict(kind="pig", x=2.65, y=1.8, face=0.1, s=0.0, h=0.4),
        pip=dict(kind="pip", x=-1.4, y=-1.7, face=0.3),
    ),
    props=dict(
        pouch=dict(kind="pouch", hold="son.R", s=1.0),
        coins=dict(kind="coins", args=dict(count=18), x=PARTY[0] + 0.05, y=PARTY[1] + 0.45, s=0.0),
        bread=dict(kind="basket", args=dict(loaves=5, fish=2), hold="p1.R", z=-0.06, s=0.0),
    ),
    keys=[
        # hook: walking away down the road, the father watching
        ("0.2", "son", dict(x=0.6, y=-0.05), "b1-0.2"),
        ("1.0", "father", dict(face=1.2, sad=0.6), 0.8),
        # (cut) back at home: "give me my share"
        ("b1", "son", dict(x=FATHER[0] + 0.65, y=FATHER[1] - 0.1, face=-PI2, joy=0.0), 0.05),
        ("b1", "father", dict(face=PI2, sad=0.0), 0.05),
        ("b1", "pouch", dict(s=0.0), 0.05),
        ("m:share-0.4", "son", dict(armR="reach"), 0.3), ("m:share+0.5", "son", dict(armR="down"), 0.4),
        ("m:share+1.0", "father", dict(armL="reach", sad=0.6), 0.4),
        ("m:share+1.3", "pouch", dict(s=1.0), 0.2), ("m:share+1.5", "father", dict(armL="down"), 0.4),
        ("m:left-0.2", "son", dict(face=PI2, joy=0.8), 0.3),
        ("m:left", "son", dict(x=0.4, y=-0.05), "b2"),
        ("m:left+0.5", "father", dict(head=(0.25, 0, 0)), 0.6),
        # (cut) the far country: parties until every coin is gone
        ("b2", "son", dict(x=PARTY[0], y=PARTY[1], face=0.0), 0.05),
        ("b2", "p1", dict(s=1.0), 0.05), ("b2", "p2", dict(s=1.0), 0.05), ("b2", "coins", dict(s=1.0), 0.05),
        ("b2+0.3", "son", dict(arms="up", joy=1.0), 0.4), ("b2+0.3", "p1", dict(joy=1.0, armR="up", wave=1.0), 0.4),
        ("b2+0.5", "p2", dict(joy=1.0, arms="up"), 0.4),
        ("m:parties+0.8", "son", dict(arms="open"), 0.3), ("m:parties+0.8", "pouch", dict(hold=None, x=PARTY[0] - 0.2, y=PARTY[1] + 0.1, z=0.0, rx=1.5), 0.0),
        ("m:gone-0.6", "coins", dict(s=0.0), 0.8),
        ("m:gone-0.2", "p1", dict(joy=0.0, wave=0.0, armR="down", face=PI2), 0.4),
        ("m:gone-0.1", "p2", dict(joy=0.0, arms="down", face=PI2), 0.4),
        ("m:gone+0.2", "p1", dict(x=3.4, y=0.2), 1.2), ("m:gone+0.3", "p2", dict(x=3.3, y=-0.3), 1.2),
        ("m:gone", "son", dict(arms="down", joy=0.0, sad=1.0, head=(0.3, 0, 0)), 0.5),
        ("b3", "p1", dict(s=0.0), 0.05), ("b3", "p2", dict(s=0.0), 0.05), ("b3", "pouch", dict(s=0.0), 0.05),
        # (cut) feeding pigs, hungry
        ("b3", "son", dict(x=PEN[0], y=PEN[1], face=0.15, kneel=0.8, head=(0.35, 0, 0)), 0.05),
        ("b3", "pig1", dict(s=1.0), 0.05), ("b3", "pig2", dict(s=1.0), 0.05), ("b3", "pig3", dict(s=1.0), 0.05),
        ("m:pigs", "pig2", dict(face=-0.6), 0.8), ("m:hungry", "pig1", dict(face=0.4), 0.8),
        ("m:hungry+0.3", "son", dict(armL="hug", armR="hug"), 0.5),
        # he comes to his senses and heads home
        ("b4+0.4", "son", dict(head=(-0.3, 0, 0), armL="down", armR="down"), 0.6),
        ("m:home-0.4", "son", dict(kneel=0.0, sad=0.5, head=(0, 0, 0), face=-PI2), 0.6),
        ("m:worthy", "son", dict(x=PEN[0] - 1.3, y=-0.05), "b5"),
        # far away, the father sees him and runs
        ("b5", "son", dict(x=1.4, y=-0.05, face=-PI2, sad=0.6, head=(0.25, 0, 0)), 0.05),
        ("b5", "son", dict(x=HUG[0] + 0.38, y=HUG[1]), "m:hugged-0.2"),
        ("b5", "father", dict(x=FATHER[0] + 0.1, y=FATHER[1] - 0.2, face=0.0, head=(0, 0, 0)), 0.05),
        ("m:saw-0.3", "father", dict(face=PI2, head=(-0.15, 0, 0), joy=0.6), 0.4),
        ("m:ran-0.1", "father", dict(x=HUG[0], y=HUG[1], arms="open", joy=1.0), "m:hugged-0.2"),
        ("m:hugged-0.2", "father", dict(arms="hug"), 0.3), ("m:hugged-0.1", "son", dict(arms="hug", head=(0.2, 0, 0)), 0.3),
        # "bring the best robe! let's celebrate!"
        ("b6", "p1", dict(x=HUG[0] - 0.55, y=HUG[1] + 0.55, face=0.5, s=1.0, joy=1.0, armR="carry"), 0.05),
        ("b6", "bread", dict(s=1.0), 0.05),
        ("b6", "p2", dict(x=HUG[0] + 0.85, y=HUG[1] + 0.6, face=-0.6, s=1.0, joy=1.0), 0.05),
        ("m:robe-0.3", "father", dict(armR="up"), 0.3),
        ("m:celebrate", "p2", dict(arms="up", wave=1.0), 0.4),
        ("m:lost", "son", dict(sad=0.0, joy=0.8, head=(0, 0, 0)), 0.5),
        ("m:found-0.2", "father", dict(armR="hug"), 0.4),
        ("b8+0.5", "pip", dict(look=1.0, face=0.5), 0.8),
    ],
    shots=[
        ("b1", "@son", -55, 6, 2.8, 50, 0.06),
        ("m:left-0.2", "@father|son", -90, 4, 2.7, 50, 0.05),
        ("b2", "@son", -55, 6, 2.6, 50, 0.06),
        ("m:gone-0.6", "@son|p1", -85, 6, 2.8, 48, 0.05),
        ("b3", "@son", -88, 5, 2.3, 55, 0.06),
        ("b4", "@son", -90, 10, 2.6, 48, 0.05),
        ("m:worthy", "@son", -70, 5, 2.4, 55, 0.06),
        ("b5", "@son", -118, 6, 2.6, 52, 0.06),
        ("m:ran-0.1", "@father", -60, 5, 2.5, 55, 0.06),
        ("m:hugged+0.8", "@father|son", -92, 4, 3.4, 45, 0.05),
        ("b7", "@father|son", -82, 6, 2.6, 52, 0.05),
        ("end-5.2", (HUG[0] + 0.1, HUG[1], 0.75), -90, 10, 3.8, 42, 0.04),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:share+1.4", "m:left", "pouch", "HALF THE MONEY"), ("m:pigs+0.2", "b4", "pig2", "FEEDING PIGS")],
    sfx=[("m:gone-0.6", "puff.wav", 0.08), ("m:hugged", "sparkle.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

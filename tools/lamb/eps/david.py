"""Little Lamb Stories EP06: David and Goliath (1 Samuel 17). Family-friendly: the giant falls, nothing more."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
GOL = (2.05, 0.35)          # Goliath's spot, mid-valley on the Philistine side
SLING_AT = (-0.85, 0.3)     # where David stands to sling
STREAM_X = -0.35
BROTHERS = [(-2.55, 0.35), (-2.15, 0.95), (-3.05, 0.85)]

EP = dict(
    slug="david", title="DAVID AND GOLIATH", ref="1 Samuel 17",
    verse=["\u201cThou comest to me with a sword,", "and with a spear, and with a shield:",
           "but I come to thee in the name", "of the LORD of hosts.\u201d"],
    verse_ref="1 SAMUEL 17:45 (KJV)",
    vo=dict(
        text=("Nine feet tall. Covered in bronze armor... and the only one brave enough to face him was a shepherd "
              "boy.\n"
              "For forty days, the giant Goliath shouted at Israel's army, \"Send someone to fight me!\" And everyone "
              "was afraid.\n"
              "Then young David came with food for his brothers. He heard the giant... and said, \"I'll go.\"\n"
              "King Saul gave him armor, but it was too big. So David took it off.\n"
              "He picked five smooth stones from the stream, took his sling... and walked out.\n"
              "Goliath laughed. But David said, \"You come with a sword and a spear. I come in the name of the "
              "Lord.\"\n"
              "He swung his sling, one stone flew... and the giant fell to the ground.\n"
              "David didn't win because he was big. He won because he trusted God.\n"
              "What giant are you facing right now?"),
        beats=["Nine feet", "For forty", "Then young", "King Saul", "He picked", "Goliath laughed", "He swung",
               "David didn't", "What giant"],
        marks={"shepherd": "shepherd", "shouted": "shouted", "afraid": "afraid", "food": "food", "go": "I'll go",
               "armor": "armor,", "big": "too big", "off": "took it off", "five": "five", "sling": "sling...",
               "walked": "walked out", "laughed": "laughed", "lord": "Lord.", "swung": "swung", "flew": "flew",
               "fell": "fell", "trusted": "trusted"}),
    music=dict(sad="b1", resolve="b2"),
    endcard_at="w:What-0.2",
    set=dict(road=False, hills=14, stones=20, sun=(1.2, 4.4, 2.9),
             trees=[(-3.6, 2.4, 0.9), (3.7, 2.4, 0.9)],
             decor=[("stream", dict(at=(STREAM_X, 0.0), rz=PI2, length=7.6, w=0.42)),
                    ("tent", dict(at=(-3.3, 1.7))), ("tent", dict(at=(-2.5, 2.2), s=0.85)),
                    ("tent", dict(at=(3.2, 1.9), cloth="wall2")), ("tent", dict(at=(2.5, 2.4), s=0.8, cloth="wall2")),
                    ("rocks", dict(at=(1.0, 1.6), r=0.6)), ("rocks", dict(at=(-1.4, -1.3), r=0.5, count=5))]),
    cast=dict(
        goliath=dict(preset="giant", x=GOL[0], y=GOL[1], face=-PI2, s=1.9, armR="hold"),
        david=dict(preset="boy", robe=(0.34, 0.48, 0.30), hair=(0.30, 0.14, 0.07), sash=(0.62, 0.22, 0.16), x=-3.6, y=-0.35, face=PI2,
                   s=1.15),
        saul=dict(preset="king", x=-1.8, y=0.6, face=PI2 + 0.3),
        s1=dict(preset="soldier", x=BROTHERS[0][0], y=BROTHERS[0][1], face=PI2),
        s2=dict(preset="soldier", robe=(0.40, 0.36, 0.26), x=BROTHERS[1][0], y=BROTHERS[1][1], face=PI2),
        s3=dict(preset="soldier", robe=(0.30, 0.34, 0.44), x=BROTHERS[2][0], y=BROTHERS[2][1], face=PI2),
        p1=dict(preset="soldier", robe=(0.52, 0.48, 0.36), x=3.1, y=0.75, face=-PI2),
        p2=dict(preset="soldier", robe=(0.36, 0.30, 0.28), x=3.45, y=0.2, face=-PI2),
        pip=dict(kind="pip", x=-1.6, y=-1.7, face=0.3),
    ),
    props=dict(
        spear=dict(kind="spear", hold="goliath.R"),
        food=dict(kind="basket", args=dict(loaves=4, fish=0), hold="david.L", z=-0.08),
        armor=dict(kind="armor", s=0.0, x=-1.5, y=0.25),
        sling=dict(kind="sling", s=0.0, hold="david.R"),
        stone=dict(kind="stone", args=dict(r=0.05), s=0.0),
    ),
    keys=[
        # forty days of shouting; the army afraid
        ("m:shouted-0.3", "goliath", dict(armL="open", head=(-0.2, 0, 0), proud=1.0), 0.4),
        ("m:shouted+1.8", "goliath", dict(armL="point"), 0.4),
        ("m:afraid-0.4", "s1", dict(sad=0.8, lean=-0.15), 0.4), ("m:afraid-0.3", "s2", dict(sad=0.8, x=-2.4), 0.6),
        ("m:afraid-0.2", "s3", dict(sad=0.8, lean=-0.15), 0.4), ("m:afraid-0.3", "saul", dict(sad=0.6), 0.4),
        ("b2-0.5", "goliath", dict(armL="down", head=(0, 0, 0)), 0.5),
        # David arrives with food for his brothers
        ("b2-0.4", "david", dict(x=-3.0, y=0.0), "m:food+0.8"),
        ("m:food+0.8", "david", dict(face="@s1"), 0.3),
        ("m:food+1.0", "s1", dict(face="@david", sad=0.3), 0.4),
        ("m:food+1.3", "food", dict(hold=None, x=-2.85, y=0.25, z=0.0), 0.0),
        ("m:go-1.4", "david", dict(face=PI2), 0.4), ("m:go-0.1", "david", dict(armR="up", joy=0.6), 0.3),
        ("m:go+0.2", "s1", dict(face="@david", joy=0.0, sad=0.0), 0.4), ("m:go+0.3", "s3", dict(face="@david"), 0.4),
        ("m:go+0.8", "david", dict(armR="down"), 0.4),
        # Saul's armour: far too big
        ("b3-0.2", "david", dict(x=-1.5, y=0.25), 1.0), ("b3+0.9", "david", dict(face="@saul"), 0.3),
        ("b3+0.2", "saul", dict(face="@david", sad=0.0), 0.4),
        ("m:armor", "armor", dict(s=1.0), 0.3),
        ("m:big", "armor", dict(x=-1.53), 0.1), ("m:big+0.12", "armor", dict(x=-1.47), 0.1),
        ("m:big+0.24", "armor", dict(x=-1.53), 0.1), ("m:big+0.36", "armor", dict(x=-1.5), 0.1),
        ("m:off", "armor", dict(x=-1.95, y=0.05, rx=1.45, z=0.12), 0.5),
        ("m:off+0.3", "david", dict(joy=1.0), 0.3),
        # five smooth stones from the stream, then out to meet him
        ("b4-0.2", "david", dict(face=PI2), 0.3), ("b4", "david", dict(x=STREAM_X - 0.35, y=-0.35), 0.9),
        ("m:five-0.3", "david", dict(kneel=0.5, armR="reach", lean=0.3, head=(0.4, 0, 0)), 0.4),
        ("m:sling-0.3", "david", dict(kneel=0.0, lean=0.0, armR="down", head=(0, 0, 0)), 0.4),
        ("m:sling", "sling", dict(s=1.0), 0.2),
        ("m:walked", "david", dict(x=SLING_AT[0], y=SLING_AT[1]), 1.2),
        # Goliath laughs; David answers
        ("m:laughed", "goliath", dict(head=(-0.35, 0, 0), proud=1.0), 0.25),
        ("m:laughed+0.25", "goliath", dict(head=(-0.2, 0, 0)), 0.15), ("m:laughed+0.4", "goliath", dict(head=(-0.35, 0, 0)), 0.15),
        ("m:laughed+0.55", "goliath", dict(head=(-0.2, 0, 0)), 0.15),
        ("m:laughed+0.8", "goliath", dict(head=(0.15, 0, 0), proud=0.0), 0.4),
        ("m:lord-1.2", "david", dict(armL="up", head=(-0.25, 0, 0)), 0.4),
        ("m:lord+0.6", "david", dict(armL="down", head=(0, 0, 0)), 0.4),
        # the sling, the stone, the fall
        ("m:swung-0.2", "david", dict(armR="sling", wave=1.0), 0.3),
        ("m:flew-0.1", "david", dict(wave=0.0, armR="point"), 0.15),
        ("m:flew-0.1", "stone", dict(x=SLING_AT[0] + 0.25, y=SLING_AT[1] - 0.1, z=1.05, s=1.0), 0.0),
        ("m:flew", "stone", dict(x=GOL[0] - 0.2, y=GOL[1] - 0.05, z=1.95), 0.45),
        ("m:flew+0.5", "stone", dict(s=0.0), 0.05),
        ("m:flew+0.45", "goliath", dict(head=(-0.3, 0, 0), armL="up", armR="up"), 0.2),
        ("m:fell-0.2", "goliath", dict(lie=-1.0, head=(0, 0, 0)), 0.9),
        ("m:fell-0.2", "spear", dict(hold=None, x=GOL[0] + 0.5, y=GOL[1] + 0.3, z=0.05, ry=PI2), 0.0),
        # Israel cheers
        ("b7", "s1", dict(joy=1.0, sad=0.0, arms="up", face="@david"), 0.4),
        ("b7+0.1", "s2", dict(joy=1.0, sad=0.0, armR="up", wave=1.0), 0.4),
        ("b7+0.2", "s3", dict(joy=1.0, sad=0.0, arms="up", lean=0.0), 0.4),
        ("b7+0.2", "saul", dict(joy=1.0, sad=0.0, arms="open"), 0.4),
        ("b7+0.3", "p1", dict(sad=1.0, face=PI2), 0.5), ("b7+0.4", "p2", dict(sad=1.0, face=PI2), 0.5),
        ("m:trusted-0.4", "david", dict(arms="open", head=(-0.4, 0, 0), joy=1.0, face=-0.3), 0.5),
        ("b8+0.5", "pip", dict(look=1.0, face=0.5), 0.8),
    ],
    shots=[
        ("m:shepherd-0.3", "@goliath", -146, -10, 3.8, 40, 0.06),
        ("b1", "@david", -55, 4, 2.4, 55, 0.06),
        ("m:afraid-0.4", "@goliath", -146, -5, 3.6, 42, 0.05),
        ("b2", "@s1|s3", -25, 5, 3.0, 50, 0.05),
        ("b3", "@david|s1", -50, 6, 3.2, 50, 0.04),
        ("b4", "@david|saul", -125, 5, 3.0, 50, 0.04),
        ("m:walked", "@david", -40, 8, 2.4, 55, 0.06),
        ("m:fell-0.4", "@david|goliath", -146, 3, 4.4, 38, 0.04),
        ("m:fell+1.4", (0.6, 0.3, 1.0), -92, 8, 6.0, 40, 0.02),
        ("b8", "@david", -78, 5, 2.6, 55, 0.08),
        (None, "@pip", -85, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:shouted+0.2", "m:afraid", "goliath", "9 FEET TALL"), ("m:five+0.2", "m:sling", "david", "5 SMOOTH STONES"),
          ("m:big+0.1", "m:off", "armor", "TOO BIG")],
    sfx=[("m:flew", "puff.wav", 0.10), ("m:fell+0.6", "puff.wav", 0.16), ("b7", "sparkle.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

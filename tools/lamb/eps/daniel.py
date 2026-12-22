"""Little Lamb Stories EP07: Daniel in the Lions' Den (Daniel 6). Family-friendly: the lions only lie down."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
HOME = (-2.7, 0.25)          # where Daniel kneels to pray, beside his house
KING = (-0.55, 0.75)          # Darius in front of his palace
DEN = (2.50, 0.35)           # inside the den (rocks around the back and sides)
DOOR = (2.50, -0.85)         # where the big stone ends up, across the den's mouth
LIONS = [(3.35, 1.25, -0.7), (3.60, 0.15, -0.35), (1.55, 0.90, 1.2)]

EP = dict(
    slug="daniel", title="DANIEL AND THE LIONS", ref="Daniel 6",
    verse=["\u201cMy God hath sent his angel,", "and hath shut the lions\u2019 mouths,",
           "that they have not hurt me.\u201d"],
    verse_ref="DANIEL 6:22 (KJV)",
    vo=dict(
        text=("Pray to anyone but the king... and you'll be thrown to the lions. Daniel prayed anyway.\n"
              "Daniel was the king's most trusted helper, and the other leaders were jealous. So they tricked King "
              "Darius into signing a new law.\n"
              "But Daniel went home, knelt by his window, and prayed to God three times a day, just like always.\n"
              "They caught him. The king was heartbroken... but the law could not be changed.\n"
              "So Daniel was put into the lions' den, and a big stone was rolled over the door.\n"
              "All night, the king couldn't sleep. At sunrise he ran to the den and called, \"Daniel! Has your God "
              "saved you?\"\n"
              "\"My God sent His angel... and shut the lions' mouths!\"\n"
              "Daniel walked out without a scratch, because he trusted God.\n"
              "Would you keep praying... even if everyone told you to stop?"),
        beats=["Pray to", "Daniel was", "But Daniel", "They caught", "So Daniel", "All night", "\"My God",
               "Daniel walked", "Would you"],
        marks={"lions": "lions.", "anyway": "anyway", "trusted": "trusted helper", "jealous": "jealous",
               "tricked": "tricked", "law": "new law", "home": "home", "knelt": "knelt", "prayed": "prayed to God",
               "three": "three", "caught": "caught", "heart": "heartbroken", "changed": "changed", "den": "den,",
               "stone": "stone", "rolled": "rolled", "sleep": "sleep", "sunrise": "sunrise", "ran": "ran",
               "called": "Daniel!", "angel": "angel", "shut": "shut", "out": "walked out", "scratch": "scratch",
               "god": "trusted God"}),
    music=dict(sad="b3", resolve="b6"),
    endcard_at="w:Would-0.2",
    set=dict(road=False, hills=12, stones=18, sun=(-1.4, 4.4, 2.7),
             trees=[(-3.7, 2.3, 0.9), (0.9, 3.1, 0.8), (-1.6, 2.9, 0.75)],
             decor=[("house", dict(at=(-2.9, 1.15))),
                    ("temple", dict(at=(-0.2, 2.0), cols=4, span=2.6, depth=0.9, h=1.9)),
                    ("rocks", dict(at=(2.6, 2.45), r=0.95, count=8)), ("rocks", dict(at=(4.65, 1.35), r=0.6, count=6)),
                    ("rocks", dict(at=(1.62, 2.15), r=0.5, count=5)), ("bush", dict(at=(-1.6, -1.2), thorns=False))]),
    cast=dict(
        daniel=dict(preset="elder", x=HOME[0], y=HOME[1], face=PI2 + 0.3, kneel=0.8, arms="pray", head=(-0.3, 0, 0)),
        king=dict(preset="king", x=KING[0], y=KING[1], face=0.0),
        o1=dict(preset="man2", x=0.35, y=0.45, face=-0.5),
        o2=dict(preset="man3", x=0.75, y=0.85, face=-0.7),
        lion1=dict(kind="lion", x=LIONS[0][0], y=LIONS[0][1], face=LIONS[0][2], s=0.85),
        lion2=dict(kind="lion", x=LIONS[1][0], y=LIONS[1][1], face=LIONS[1][2], s=0.8),
        lion3=dict(kind="lion", x=LIONS[2][0], y=LIONS[2][1], face=LIONS[2][2], s=0.8),
        rest1=dict(kind="lion", args=dict(lying=True), x=DEN[0] + 1.08, y=DEN[1] - 0.05, face=-1.45, s=0.0),
        rest2=dict(kind="lion", args=dict(lying=True), x=DEN[0] + 0.78, y=DEN[1] + 1.05, face=-0.7, s=0.0),
        rest3=dict(kind="lion", args=dict(lying=True), x=DEN[0] - 1.08, y=DEN[1] + 0.22, face=1.35, s=0.0),
        pip=dict(kind="pip", x=-1.3, y=-1.75, face=0.3),
    ),
    props=dict(
        tablet=dict(kind="tablet", hold="king.R", s=0.0),
        boulder=dict(kind="stone", args=dict(r=0.42), x=0.92, y=-1.15, z=0.38, s=1.0),
    ),
    keys=[
        # the hook: the lions; Daniel at his window, praying anyway
        ("m:lions-0.8", "lion2", dict(face=-0.05), 0.6), ("m:lions-0.5", "lion1", dict(face=-2.4), 1.0),
        ("m:lions", "lion2", dict(face=-2.0), 1.0),
        ("m:anyway", "daniel", dict(head=(-0.45, 0, 0)), 0.6),
        # (cut) at the palace: the king's most trusted helper; the jealous leaders; the trick
        ("b1", "daniel", dict(x=KING[0] - 0.6, y=KING[1] - 0.25, kneel=0.0, arms="down", head=(0, 0, 0), face=PI2 - 0.4), 0.05),
        ("b1+0.5", "king", dict(face="@daniel", joy=0.7), 0.4), ("b1+0.6", "daniel", dict(joy=0.5), 0.4),
        ("m:jealous-0.3", "o1", dict(face="@o2", sad=0.4, arms="hips"), 0.4),
        ("m:jealous-0.1", "o2", dict(face="@o1", sad=0.4, lean=0.15), 0.4),
        ("m:tricked-0.4", "daniel", dict(x=-2.0, y=0.1, face=-PI2, joy=0.0), 1.2),
        ("m:tricked-0.2", "o1", dict(x=KING[0] + 0.80, y=KING[1] + 0.02, face="@king", sad=0.0, joy=0.6, arms="open"), 0.8),
        ("m:tricked", "o2", dict(x=KING[0] + 1.25, y=KING[1] + 0.42, face="@king", sad=0.0, joy=0.5, lean=0.0), 0.8),
        ("m:tricked+0.3", "king", dict(face=0.7, joy=0.0), 0.4),
        ("m:law-0.3", "tablet", dict(s=1.0), 0.3), ("m:law-0.3", "king", dict(armR="hold", proud=0.6), 0.4),
        ("m:law+0.4", "o1", dict(armR="point"), 0.3),
        # home, kneeling at his window, praying as always; the leaders watch
        ("b2", "daniel", dict(x=-1.6, y=0.15, face=-PI2), 0.05),
        ("b2+0.05", "daniel", dict(x=HOME[0], y=HOME[1]), "m:knelt"),
        ("m:knelt", "daniel", dict(face=PI2 + 0.3), 0.3),
        ("m:knelt+0.2", "daniel", dict(kneel=0.8, arms="pray", head=(-0.3, 0, 0)), 0.5),
        ("b2", "king", dict(armR="down", proud=0.0), 0.05), ("b2", "tablet", dict(s=0.0), 0.05),
        ("b2", "o1", dict(x=-1.55, y=0.75, face="@daniel", arms="down", joy=0.0), 0.05),
        ("b2", "o2", dict(x=-1.3, y=1.05, face="@daniel", joy=0.0), 0.05),
        ("m:three", "o1", dict(lean=0.2), 0.4), ("m:three+0.3", "o2", dict(lean=0.2), 0.4),
        # caught; the king heartbroken (cut to the palace)
        ("m:caught-0.2", "o1", dict(armR="point", joy=0.5, lean=0.0), 0.3), ("m:caught", "o2", dict(lean=0.0), 0.3),
        ("m:caught+0.3", "daniel", dict(kneel=0.0, arms="down", head=(0, 0, 0), face="@o1"), 0.5),
        ("m:heart-0.5", "king", dict(face=0.2, sad=1.0, head=(0.35, 0, 0), armL="hug"), 0.6),
        ("m:changed+0.2", "king", dict(armL="down"), 0.5),
        # (cut) the den: Daniel walks in, calm; the stone is rolled across
        ("b4", "daniel", dict(x=1.40, y=-0.38, face=PI2 + 0.6, joy=0.0), 0.05),
        ("b4+0.05", "daniel", dict(x=DEN[0] - 0.1, y=DEN[1] - 0.05), "m:den+0.6"),
        ("b4", "o1", dict(x=0.72, y=-0.22, face=PI2 + 0.2, armR="down", joy=0.0), 0.05),
        ("b4", "o2", dict(x=0.16, y=-1.18, face=PI2, joy=0.0), 0.05),
        ("b4", "king", dict(x=0.10, y=0.15, face="@daniel", head=(0, 0, 0)), 0.05),
        ("m:den+0.6", "daniel", dict(face=-0.15, arms="pray"), 0.4),
        ("m:stone-0.3", "o2", dict(armL="reach", armR="reach", lean=0.3), 0.3),
        ("m:rolled-0.1", "boulder", dict(x=DOOR[0], y=DOOR[1], rx=-3.2), 1.3),
        ("m:rolled-0.1", "o2", dict(x=DOOR[0] - 0.78, y=DOOR[1] - 0.03), 1.3),
        ("b5-0.6", "o2", dict(armL="down", armR="down", lean=0.0), 0.4),
        # behind the stone the lions lie down (the camera is on the king here)
        ("b5", "lion1", dict(s=0.0), 0.05), ("b5", "lion2", dict(s=0.0), 0.05), ("b5", "lion3", dict(s=0.0), 0.05),
        ("b5", "rest1", dict(s=0.85), 0.05), ("b5", "rest2", dict(s=0.8), 0.05), ("b5", "rest3", dict(s=0.8), 0.05),
        ("b5", "daniel", dict(kneel=0.8, head=(-0.35, 0, 0)), 0.1),
        ("b5", "o1", dict(x=-1.2, y=1.0, face=PI2), 0.05), ("b5", "o2", dict(x=-1.4, y=0.5, face=PI2), 0.05),
        # the sleepless king; the run at sunrise
        ("b5", "king", dict(x=KING[0], y=KING[1] - 0.1, face=0.3, sad=1.0, armL="down"), 0.05),
        ("m:sleep-0.2", "king", dict(face=-0.6), 0.6), ("m:sleep+0.6", "king", dict(face=0.5), 0.7),
        ("m:ran-0.1", "king", dict(x=DOOR[0] - 0.80, y=DOOR[1] - 0.05, face=PI2), "m:called-0.3"),
        ("m:called-0.3", "boulder", dict(x=DOOR[0] + 1.35, y=DOOR[1] - 0.30, rx=-6.4), 1.2),
        ("m:called-0.3", "king", dict(armR=(-1.0, 0.25), armL=(-1.0, 0.25)), 0.25), ("m:called+0.6", "king", dict(face="@daniel", arms="open"), 0.4),
        ("m:called+1.0", "daniel", dict(kneel=0.0, arms="down", head=(0, 0, 0), face="@king"), 0.5),
        # the angel shut their mouths
        ("b6-0.1", "daniel", dict(arms="open", joy=1.0, head=(-0.25, 0, 0)), 0.5),
        ("m:shut-0.2", "rest1", dict(face=-1.15), 0.6), ("m:shut", "rest3", dict(face=1.05), 0.6),
        # he walks out without a scratch; the king rejoices
        ("b7-0.2", "daniel", dict(x=DOOR[0] + 0.05, y=DOOR[1] - 0.10, arms="down", head=(0, 0, 0)), 1.4),
        ("b7", "king", dict(sad=0.0, joy=1.0, armR="down", arms="open"), 0.5),
        ("m:scratch", "daniel", dict(face="@king", arms="hug"), 0.4),
        ("m:scratch", "king", dict(arms="hug"), 0.4),
        ("m:god-0.2", "daniel", dict(arms="up", face=-0.2, head=(-0.4, 0, 0)), 0.5),
        ("m:god-0.2", "king", dict(arms="down"), 0.4),
        ("b8+0.5", "pip", dict(look=1.0, face=0.5), 0.8),
    ],
    shots=[
        ("m:lions+0.5", "@lion1|lion2", -88, 7, 3.9, 46, 0.06),
        ("b1", "@daniel", -45, 6, 2.2, 55, 0.05),
        ("m:jealous-0.3", "@daniel|king", -80, 5, 2.8, 50, 0.05),
        ("m:tricked-0.2", "@o1|o2", -80, 6, 2.6, 50, 0.05),
        ("b2", "@king|o1", -92, 4, 2.8, 50, 0.05),
        ("m:three+0.6", "@daniel", -55, 6, 2.4, 55, 0.06),
        ("b3", "@o1|daniel", -25, 7, 3.0, 50, 0.04),
        ("m:heart-0.5", "@daniel|o1", -92, 6, 3.8, 45, 0.04),
        ("b4", "@king", -85, 4, 2.3, 58, 0.06),
        ("m:rolled-0.1", (2.35, 0.3, 0.60), -96, 9, 4.6, 45, 0.05),
        ("b5", "@boulder", -95, 9, 4.0, 45, 0.04),
        ("m:ran-0.1", "@king", -80, 5, 2.4, 55, 0.06),
        ("m:called+0.9", "@king|boulder", -84, 8, 4.4, 45, 0.05),
        ("b6", (2.40, 0.0, 0.60), -94, 10, 4.6, 45, 0.05),
        ("b7-0.2", (2.50, 0.45, 0.50), -90, 12, 4.3, 46, 0.05),
        ("m:scratch-0.3", (2.30, -0.4, 0.62), -92, 9, 4.6, 45, 0.04),
        ("b8", "@daniel|king", -86, 6, 3.7, 48, 0.05),
        ("end-5.2", "@daniel", -88, 6, 3.4, 50, 0.08),
        (None, "@pip", -85, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:three", "b3", "daniel", "3 TIMES A DAY"), ("m:law", "b2", "tablet", "THE KING'S LAW"),
          ("m:scratch", "b8", "daniel", "NOT A SCRATCH")],
    sfx=[("m:rolled+0.2", "puff.wav", 0.12), ("m:shut-0.3", "sparkle.wav", 0.12), ("m:called-0.1", "puff.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

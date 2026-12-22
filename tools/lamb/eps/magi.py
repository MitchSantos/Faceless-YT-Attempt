"""Little Lamb Stories EP18: the wise men (Matthew 2:1-12). The Bible gives no number, and it is a house, not the stable."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
M = ["a", "b", "c", "d", "e"]                        # the wise men
LINE = dict(a=(0.0, -0.58), b=(-0.80, -1.12), k1=(-1.62, -0.42), c=(-1.70, -1.16), d=(-2.55, -1.10), k2=(-3.45, -0.42), e=(-3.40, -1.14))   # the caravan
ROW = dict(a=(0.0, -0.62), b=(-0.66, -0.54), c=(0.66, -0.54), d=(-1.30, -0.40), e=(1.30, -0.40))      # the nativity-set pose
HX, HY = 0.60, 1.35                                  # the house at Bethlehem
CHILD = (0.70, 1.56)
IN = dict(a=(-0.06, 1.42), b=(-0.02, 0.76), c=(1.84, 0.95), d=(-0.68, 0.00), e=(2.20, 0.02))          # round the child, the front left open
GIFT = dict(gold=(0.42, 1.18), frankincense=(0.68, 1.02), myrrh=(0.94, 1.10))
HALL = dict(a=(-0.31, 0.10), b=(-0.92, -0.06), c=(0.50, 0.12), d=(-0.86, -0.72), e=(1.02, -0.62))
BEDS = dict(a=(0.0, -1.00), b=(0.08, -0.32), c=(-0.05, 0.36), d=(0.05, 1.04))
OFF, ON = dict(vis=0.0), dict(vis=1.0)


def caravan(t, x, dur, way=1):
    """The whole line walks to where its leader is at x; way -1 goes home to the left."""
    return [(t, n, dict(x=x + way * dx, y=y, face=way * PI2), dur) for n, (dx, y) in LINE.items()]


def everyone(t, dur=0.04, who=M, **ch):
    return [(t, n, dict(ch), dur) for n in who]


EP = dict(
    slug="magi", title="THE WISE MEN", ref="Matthew 2",
    verse=["\u201cWhen they saw the star,", "they rejoiced with", "exceeding great joy.\u201d"],
    verse_ref="MATTHEW 2:10 (KJV)",
    vo=dict(
        text=("Three wise men at the stable? The Bible never says that.\n"
              "It says wise men came from the east, because they had seen a star.\n"
              "In Jerusalem, they asked, \"Where is the one who was born king of the Jews?\"\n"
              "That troubled King Herod. \"Go and find him in Bethlehem,\" he said. \"Then come and tell me, so I can worship him too.\"\n"
              "But he didn't mean it.\n"
              "The star went on ahead of them... and stopped, right over the place where Jesus was.\n"
              "And Matthew calls it a house! Jesus may have been walking by then.\n"
              "They bowed down and worshiped him. Then they opened their gifts. Gold. Frankincense. And myrrh.\n"
              "But God warned them in a dream: don't go back to Herod. So they went home another way.\n"
              "So why do we picture three? Probably because of the three gifts.\n"
              "Matthew never tells us how many came... only why. They came to worship him.\n"
              "How many wise men are in your nativity set?"),
        beats=["Three wise", "It says", "In Jerusalem", "That troubled", "But he", "The star", "And Matthew", "They bowed", "But God", "So why", "Matthew never", "How many"],
        marks={"never": "never says", "east": "the east", "seen": "seen a star", "where": "Where is", "king": "born king", "troubled": "troubled", "go": "Go and find", "worship1": "worship him too",
               "mean": "mean it", "ahead": "ahead of", "stopped": "stopped,", "house": "a house", "walking": "walking by", "bowed": "bowed", "opened": "opened", "gold": "Gold.", "frank": "Frankincense",
               "myrrh": "And myrrh", "warned": "warned", "dream": "a dream", "back": "go back", "home": "went home", "picture": "picture three", "gifts": "three gifts", "many": "how many came", "why": "only why",
               "worship2": "worship him."}),
    music=dict(sad="b3", resolve="b6"),
    endcard_at="w:How-0.2",
    set=dict(road=(-0.80, 1.05), hills=12, stones=10, sun=(-2.7, 4.4, 2.2), trees=[(-3.7, 1.9, 1.0), (3.5, 2.3, 1.0), (3.9, 1.2, 0.8)], decor=[],
             clear=[(HX - 1.6, HX + 1.6, 0.0, 2.45), (-1.75, 1.75, -0.45, 2.45)]),
    cast=dict(
        a=dict(preset="elder", robe=(0.42, 0.18, 0.42), cloth=(0.90, 0.84, 0.70), sash="gold", x=ROW["a"][0], y=ROW["a"][1], face=0.0),
        b=dict(preset="man1", robe=(0.10, 0.36, 0.36), cloth=(0.86, 0.60, 0.24), sash="gold", brows=True, x=ROW["b"][0], y=ROW["b"][1], face=0.12),
        c=dict(preset="man4", robe=(0.60, 0.20, 0.13), cloth=(0.20, 0.30, 0.50), hair=None, skin=(0.36, 0.22, 0.14), sash="gold", x=ROW["c"][0], y=ROW["c"][1], face=-0.12),
        d=dict(preset="man2", robe=(0.22, 0.28, 0.52), cloth=(0.84, 0.76, 0.58), sash=(0.70, 0.55, 0.20), beard=True, x=-2.6, y=ROW["d"][1], face=PI2, s=0.0),
        e=dict(preset="man3", robe=(0.56, 0.40, 0.14), cloth=(0.56, 0.18, 0.16), sash=(0.70, 0.55, 0.20), x=2.6, y=ROW["e"][1], face=-PI2, s=0.0),
        k1=dict(kind="camel", x=-0.95, y=1.05, face=0.30, circles=((0.12, 0.34), (-0.25, 0.26), (-0.75, 0.16))),
        k2=dict(kind="camel", x=1.05, y=1.15, face=-0.30, circles=((0.12, 0.34), (-0.25, 0.26), (-0.75, 0.16)), args=dict(blanket=(0.16, 0.30, 0.50))),
        herod=dict(preset="king", x=0.0, y=1.62, z=0.18, face=0.0, s=0.0),
        mary=dict(preset="woman2", x=1.20, y=1.92, face=-0.35, joy=0.8, s=0.0),
        joseph=dict(preset="man4", x=1.76, y=1.70, face=-0.6, joy=0.8, s=0.0),
        child=dict(preset="boy", robe=(0.93, 0.90, 0.82), hair=(0.24, 0.15, 0.09), x=CHILD[0], y=CHILD[1], face=-0.2, joy=1.0, s=0.0),
        pip=dict(kind="pip", x=2.35, y=-1.70, face=-0.3, s=0.0),
    ),
    props=dict(
        star=dict(kind="star", x=0.15, y=2.6, z=2.55, s=1.0),
        hall=dict(kind="hall", x=0.0, y=0.95, vis=0.0), throne=dict(kind="throne", x=0.0, y=1.75, vis=0.0),
        house=dict(kind="openhouse", x=HX, y=HY, vis=0.0, args=dict(hole=False, d=2.1)),
        **{"bed_" + n: dict(kind="mat", x=x, y=y, z=0.0, vis=0.0) for n, (x, y) in BEDS.items()},
        gold=dict(kind="gift", args=dict(what="gold"), vis=0.0), frankincense=dict(kind="gift", args=dict(what="frankincense"), vis=0.0), myrrh=dict(kind="gift", args=dict(what="myrrh"), vis=0.0),
    ),
    keys=[
        # the three everybody knows... and then more of them
        ("m:never-0.15", "d", dict(s=1.0), 0.05), ("m:never-0.15", "e", dict(s=1.0), 0.05),
        ("m:never-0.1", "d", dict(x=ROW["d"][0]), 0.9), ("m:never-0.1", "e", dict(x=ROW["e"][0]), 0.9),
        ("m:never+0.8", "d", dict(face=0.15, joy=0.9, armL="up"), 0.4), ("m:never+0.8", "e", dict(face=-0.15, joy=0.9, armR="up"), 0.4),
        ("m:never+0.3", "b", dict(face="@d", head=(0, 0, 0)), 0.35), ("m:never+0.35", "c", dict(face="@e"), 0.35), ("m:never+0.6", "a", dict(head=(0, 0, 0.5)), 0.3), ("m:never+1.1", "a", dict(head=(0, 0, -0.5)), 0.4),
        # (cut) the caravan, following the star
        ("b1", "a", dict(head=(0, 0, 0)), 0.04), ("b1", "d", dict(armL="down", s=1.0), 0.04), ("b1", "e", dict(armR="down", s=1.0), 0.04),
        *caravan("b1", 0.2, 0.04), ("b1", "star", dict(x=1.5, y=2.6, z=2.75), 0.04), *caravan("b1+0.05", 2.4, "b2-0.02"),
        ("m:seen-0.2", "a", dict(armR=(-2.2, 0.15), head=(-0.35, 0, 0), joy=0.8), 0.5), ("m:seen", "c", dict(head=(-0.35, 0, 0), joy=0.6), 0.5), ("m:seen", "b", dict(head=(-0.35, 0, 0), joy=0.6), 0.5),
        # (cut) Herod's hall
        ("b2", "hall", ON, 0.04), ("b2", "throne", ON, 0.04), ("b2", "herod", dict(s=1.0), 0.04), ("b2", "star", dict(s=0.0), 0.04), ("b2", "k1", dict(s=0.0), 0.04), ("b2", "k2", dict(s=0.0), 0.04),
        *[("b2", n, dict(x=x, y=y, face="@herod", armR="down", head=(0, 0, 0), joy=0.0), 0.04) for n, (x, y) in HALL.items()],
        ("m:where-0.2", "a", dict(arms="open", joy=0.5), 0.4), ("m:king", "a", dict(armR=(-2.3, 0.2), armL="down"), 0.4), ("m:king+0.2", "herod", dict(lean=0.15, head=(0.1, 0, 0)), 0.5),
        # he is troubled; then he smiles
        ("b3", "a", dict(armR="down"), 0.3), ("m:troubled-0.15", "herod", dict(sad=1.0, lean=0.0, head=(0.15, 0, 0.35)), 0.4),
        ("m:go-0.35", "herod", dict(sad=0.0, joy=1.0, head=(0, 0, 0)), 0.5), ("m:go", "herod", dict(armR="point"), 0.35), ("m:worship1-1.4", "herod", dict(armR="down"), 0.4), ("m:worship1-0.3", "herod", dict(armR=(-1.15, -0.30), head=(0.15, 0.12, 0)), 0.5),
        ("b4-0.15", "herod", dict(joy=0.0, sad=-0.75, armR="down", head=(0.42, 0, -0.50)), 0.45),
        # (cut) the star goes ahead, and stops over a house
        *[("b5", n, OFF, 0.04) for n in ("hall", "throne")], ("b5", "herod", dict(s=0.0), 0.04), ("b5", "house", dict(vis=1.0, lit=0.25), 0.04), ("b6", "house", dict(lit=1.0), 0.04), ("b5", "k1", dict(s=1.0), 0.04), ("b5", "k2", dict(s=1.0), 0.04),
        ("b5", "mary", dict(s=1.0), 0.04), ("b5", "joseph", dict(s=1.0), 0.04), ("b5", "child", dict(s=0.68, x=1.16, y=1.48), 0.04),
        ("b5", "star", dict(s=1.0, x=-1.9, y=2.2, z=2.95), 0.04), ("b5+0.05", "star", dict(x=HX, y=1.6, z=2.42), "m:stopped"),
        *caravan("b5", -0.5, 0.04), *caravan("b5+0.05", 0.95, "m:stopped+0.6"),
        *everyone("m:stopped+0.7", 0.4, joy=1.0), ("m:stopped+0.7", "a", dict(arms="up", face=2.6), 0.4), ("m:stopped+0.8", "b", dict(face=2.6, armL="up"), 0.4), ("m:stopped+0.8", "c", dict(face=2.6, armR="up"), 0.4),
        # (cut) in the house: a little boy, on his own two feet
        *[("b6", n, dict(x=x, y=y, face="@child", arms="down", joy=0.8, head=(0.1, 0, 0)), 0.04) for n, (x, y) in IN.items()],
        ("b6", "k1", dict(x=3.15, y=0.75, face=-0.5), 0.04), ("b6", "k2", dict(x=-2.1, y=0.55, face=0.6), 0.04),
        ("b6", "child", dict(face=-0.5), 0.04), ("m:walking-0.9", "child", dict(x=CHILD[0], y=CHILD[1], armL=(-0.5, 0.75), armR=(-0.5, 0.75)), 1.5), ("m:walking+0.6", "child", dict(face=-0.25), 0.3),
        ("m:walking-0.9", "mary", dict(face="@child", armL="reach", lean=0.12), 0.4), ("m:walking+0.4", "mary", dict(armL="down", lean=0.0), 0.5),
        # they bow down; then the gifts
        *[(f"m:bowed+{0.12 * i - 0.2:.2f}", n, dict(kneel=0.85, lean=0.42, head=(0.35, 0, 0)), 0.7) for i, n in enumerate(M)],
        ("b7", "child", dict(arms="down"), 0.4), *[(f"m:opened-0.2", n, dict(lean=0.12, head=(0.05, 0, 0), arms="reach"), 0.5) for n in ("a", "b", "c")],
        *[k for g, m, (x, y), near in (("gold", "gold", GIFT["gold"], (0.33, 1.50)), ("frankincense", "frank", GIFT["frankincense"], (0.25, 1.06)), ("myrrh", "myrrh", GIFT["myrrh"], (1.50, 1.12)))
          for k in [("m:opened-0.1", g, dict(x=near[0], y=near[1], z=0.44, s=0.0, vis=1.0), 0.04), ("m:opened+0.1", g, dict(s=1.0), 0.3), (f"m:{m}-0.45", g, dict(x=x, y=y, z=0.022), 0.55)]],
        ("m:myrrh+0.3", "child", dict(armL="open", armR="open"), 0.4),
        # (cut) the warning, in a dream
        ("b8", "house", OFF, 0.04), *[("b8", n, dict(s=0.0), 0.04) for n in ("mary", "joseph", "child", "e")], *[("b8", g, OFF, 0.04) for g in GIFT], ("b8", "star", dict(s=0.0), 0.04),
        *[("b8", "bed_" + n, ON, 0.04) for n in BEDS], *[("b8", n, dict(x=x + 0.62, y=y, z=0.13, face=PI2, lie=1.0, kneel=0.0, lean=0.0, arms="down", eyes=1.0, joy=0.0, head=(0, 0, 0)), 0.04) for n, (x, y) in BEDS.items()],
        ("b8", "k1", dict(x=-0.95, y=2.05, face=0.9), 0.04), ("b8", "k2", dict(x=1.10, y=2.15, face=-0.7), 0.04),
        ("m:dream+0.1", "a", dict(eyes=0.0, sad=0.6), 0.15), ("m:back-0.3", "a", dict(lie=0.0, z=0.02), 0.6), ("m:back+0.35", "a", dict(armR="up", sad=0.3), 0.35), ("m:back+0.2", "b", dict(eyes=0.0), 0.1), ("m:back+0.5", "c", dict(eyes=0.0), 0.1), ("m:back+0.4", "d", dict(eyes=0.0), 0.1),
        # (cut) home, the other way
        *[("m:home-0.75", "bed_" + n, OFF, 0.04) for n in BEDS], *everyone("m:home-0.75", s=1.0, z=0.0, lie=0.0, eyes=0.0, sad=0.0, joy=0.7, arms="down", head=(0, 0, 0), kneel=0.0, lean=0.0),
        *caravan("m:home-0.75", 0.5, 0.04, -1), *caravan("m:home-0.7", -0.85, "b9", -1), ("m:home+0.3", "a", dict(armR=(-1.6, 0.2)), 0.4),
        # (cut) why three? three gifts
        *[("b9", n, dict(x=ROW[n][0], y=ROW[n][1], face=0.0, arms="carry", joy=0.8), 0.04) for n in ("a", "b", "c")], ("b9", "d", dict(x=-2.6, y=ROW["d"][1], face=PI2, s=0.0), 0.04), ("b9", "e", dict(x=2.6, y=ROW["e"][1], face=-PI2, s=0.0), 0.04),
        ("b9", "k1", dict(x=-0.95, y=1.05, face=0.30), 0.04), ("b9", "k2", dict(x=1.05, y=1.15, face=-0.30), 0.04), ("b9", "star", dict(s=1.0, x=0.15, y=2.6, z=2.55), 0.04),
        *[("b9", g, dict(hold=f"{n}.robe", x=0.0, y=-0.40, z=0.55, face=0.0, vis=1.0, s=1.0), 0.04) for g, n in (("gold", "a"), ("frankincense", "b"), ("myrrh", "c"))],
        *[(f"m:gifts+{0.18 * i - 0.25:.2f}", g, dict(z=0.62, s=1.2), 0.35) for i, g in enumerate(("frankincense", "gold", "myrrh"))],
        *[(f"m:gifts+{0.18 * i - 0.25:.2f}", n, dict(arms=(-1.02, -0.06)), 0.35) for i, n in enumerate(("b", "a", "c"))],
        ("m:many-0.8", "d", dict(s=1.0), 0.05), ("m:many-0.8", "e", dict(s=1.0), 0.05), ("m:many-0.75", "d", dict(x=ROW["d"][0]), 0.9), ("m:many-0.75", "e", dict(x=ROW["e"][0]), 0.9), ("m:many+0.1", "d", dict(face=0.15), 0.3), ("m:many+0.1", "e", dict(face=-0.15), 0.3),
        # (cut) why they came
        ("m:why+0.75", "house", ON, 0.04), ("m:why+0.75", "mary", dict(s=1.0), 0.04), ("m:why+0.75", "joseph", dict(s=1.0), 0.04), ("m:why+0.75", "child", dict(s=0.68, face=-0.1, joy=1.0, arms="open"), 0.04),
        *[("m:why+0.75", n, dict(x=x, y=y, face="@child", kneel=0.85, lean=0.35, arms="pray", joy=0.8, head=(0.2, 0, 0)), 0.04) for n, (x, y) in IN.items()],
        *[("m:why+0.75", g, dict(hold=None, x=x, y=y, z=0.022, s=1.0), 0.04) for g, (x, y) in GIFT.items()],
        ("m:why+0.75", "k1", dict(x=3.15, y=0.75, face=-0.5), 0.04), ("m:why+0.75", "k2", dict(x=-2.1, y=0.55, face=0.6), 0.04), ("m:why+0.75", "star", dict(x=HX, y=1.6, z=2.42), 0.04),
        ("m:why+0.75", "pip", dict(s=0.62), 0.04), ("b11+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("b1", (0, 0.1, 0.95), -92, 5, 6.4, 44, -0.36),
        ("b2", [("b1", (-0.35, -0.6, 1.02)), ("b2", (1.75, -0.6, 1.02))], -72, 7, 6.9, 44, 0.04),
        ("m:troubled-0.3", (0, 0.8, 1.05), -86, 12, 6.6, 44, 0.10),
        ("b4", "@herod", -90, 4, 2.9, 50, 0.06),
        ("b5", "@herod", -98, 5, 2.0, 54, 0.05),
        ("b6", (0.25, 0.8, 1.45), -90, 4, 8.2, 42, 0.05),
        ("m:bowed-0.3", "@child|mary", -92, 9, 3.5, 48, 0.05),
        ("m:gold-0.6", (0.70, 1.2, 0.85), -90, 12, 5.8, 44, 0.05),
        ("b8", (0.68, 1.25, 0.42), -92, 17, 3.1, 48, 0.06),
        ("m:home-0.75", (0.02, 0.15, 0.40), -88, 27, 6.2, 42, 0.05),
        ("b9", [("m:home-0.75", (0.80, -0.6, 1.02)), ("b9", (-0.50, -0.6, 1.02))], -106, 7, 6.9, 44, 0.04),
        ("m:many-0.9", (0, 0.0, 0.92), -90, 5, 5.0, 44, 0.05),
        ("m:why+0.75", (0, 0.1, 0.95), -92, 5, 7.6, 44, -0.14),
        ("b11", (0.70, 1.3, 1.0), -90, 9, 6.0, 44, 0.06),
        ("end-5.2", "@child", -92, 8, 2.7, 52, 0.06),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:never+0.6", "b1", "a", "HOW MANY?"), ("m:gold-0.2", "m:frank-0.3", "gold", "GOLD"), ("m:frank-0.2", "m:myrrh-0.3", "frankincense", "FRANKINCENSE"), ("m:myrrh-0.2", "b8", "myrrh", "MYRRH")],
    sfx=[("m:never-0.1", "ding.wav", 0.08), ("m:stopped", "sparkle.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)

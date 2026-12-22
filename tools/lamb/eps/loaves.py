"""Little Lamb Stories EP08: Feeding the Five Thousand (John 6, Mark 6)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
JESUS = (0.0, 0.25)


def toward(x, y, t=JESUS):
    return math.atan2(t[0] - x, -(t[1] - y))


SEATED = [("c1", "woman1", -2.35, 1.15), ("c2", "man2", -1.55, 1.45), ("c3", "woman2", -0.75, 1.65),
          ("c4", "elder", 0.15, 1.75), ("c5", "man3", 0.95, 1.6), ("c6", "woman3", 1.75, 1.35),
          ("c7", "girl", 2.45, 0.95), ("c8", "man4", -2.75, 0.45), ("c9", "woman1", 2.8, 0.2),
          ("c10", "man1", -2.0, 2.15), ("c11", "woman3", -1.15, 2.35), ("c12", "man3", -0.3, 2.5),
          ("c13", "woman2", 0.6, 2.5), ("c14", "man2", 1.45, 2.3), ("c15", "elder", 2.2, 2.05),
          ("c16", "boy", -2.7, 1.55), ("c17", "woman1", 2.95, 1.45)]
CROWD = {n: dict(preset=p, x=x, y=y, face=toward(x, y), kneel=0.8, sad=0.4) for n, p, x, y in SEATED}
CROWD["c9"]["robe"] = (0.36, 0.44, 0.52)
CROWD["c17"]["robe"] = (0.52, 0.30, 0.42)
CROWD["c12"]["robe"] = (0.40, 0.46, 0.34)
BASKETS = {f"k{i}": dict(kind="basket", args=dict(loaves=4, fish=1), s=0.0,
                         x=-1.65 + 0.3 * i, y=-0.72 - 0.12 * math.cos((i - 5.5) / 5.5 * 1.2), z=0.0)
           for i in range(12)}

EP = dict(
    slug="loaves", title="ONE BOY'S LUNCH", ref="John 6",
    verse=["\u201cThere is a lad here,", "which hath five barley loaves,", "and two small fishes.\u201d"],
    verse_ref="JOHN 6:9 (KJV)",
    vo=dict(
        text=("Five thousand hungry people... and all they had was one boy's lunch.\n"
              "The crowd had followed Jesus all day, far from any town. Now the sun was going down, and everyone was "
              "hungry.\n"
              "The disciples said, \"Send them away to buy food.\" But Jesus said, \"You give them something to eat.\"\n"
              "Then a little boy stepped forward with five small loaves and two fish. \"It's not much... but you can "
              "have it.\"\n"
              "Jesus took the bread, looked up to heaven, and gave thanks.\n"
              "Then they began to share it... and the food kept going. Everyone ate until they were full.\n"
              "And afterward, they picked up twelve baskets of leftovers!\n"
              "The boy gave a little... and Jesus made it more than enough.\n"
              "What small thing could you give to Jesus today?"),
        beats=["Five thousand", "The crowd", "The disciples", "Then a little", "Jesus took", "Then they", "And afterward",
               "The boy", "What small"],
        marks={"lunch": "lunch", "followed": "followed", "sun": "sun", "hungry": "hungry.", "away": "Send",
               "give": "You give", "boy": "little boy", "five": "five", "fish": "two fish", "have": "have it",
               "took": "took", "heaven": "heaven", "thanks": "thanks", "share": "share", "going": "kept going",
               "full": "full", "twelve": "twelve", "leftovers": "leftovers", "little": "a little",
               "enough": "enough"}),
    music=dict(sad="b1", resolve="b4"),
    endcard_at="w:What-0.2",
    set=dict(road=False, hills=14, stones=16, sun=(1.6, 4.4, 2.3),
             trees=[(-3.6, 2.3, 1.0), (3.6, 2.2, 0.9), (-1.2, 3.1, 0.8), (1.9, 3.0, 0.85)],
             decor=[("rocks", dict(at=(-3.2, 1.9), r=0.5, count=5)), ("bush", dict(at=(3.3, 1.4), thorns=False)),
                    ("bush", dict(at=(-3.5, -0.6), thorns=False, r=0.35))]),
    cast=dict(
        jesus=dict(preset="jesus", x=JESUS[0], y=JESUS[1], face=0.0),
        d1=dict(preset="man1", x=-0.95, y=-0.2, face=PI2 - 0.5),
        d2=dict(preset="man4", x=0.8, y=0.1, face=-PI2 + 0.2),
        boy=dict(preset="boy", x=-1.95, y=0.75, face=toward(-1.95, 0.75), kneel=0.8),
        pip=dict(kind="pip", x=1.4, y=-1.75, face=-0.3),
        **CROWD,
    ),
    props=dict(
        lunch=dict(kind="basket", args=dict(loaves=5, fish=2), hold="boy.R", z=-0.06),
        b1=dict(kind="basket", args=dict(loaves=6, fish=2), hold="d1.R", z=-0.06, s=0.0),
        b2=dict(kind="basket", args=dict(loaves=6, fish=2), hold="d2.L", z=-0.06, s=0.0),
        **BASKETS,
    ),
    keys=[
        # the hook: a hungry crowd, one small lunch
        ("w:all-0.4", "boy", dict(armR="carry", joy=0.4, face=0.3), 0.4),
        # all day, far from town; the sun going down; hungry
        ("m:sun", "c2", dict(head=(-0.3, 0, 0)), 0.6), ("m:sun+0.3", "c6", dict(head=(-0.3, 0, 0)), 0.6),
        ("m:hungry-0.4", "c3", dict(sad=1.0, head=(0.25, 0, 0)), 0.5), ("m:hungry-0.2", "c5", dict(sad=1.0), 0.5),
        ("m:hungry", "c2", dict(sad=1.0, head=(0.2, 0, 0)), 0.5), ("m:hungry", "c6", dict(sad=0.9, head=(0, 0, 0)), 0.5),
        # "send them away" ... "you give them something to eat"
        ("m:away-0.3", "d1", dict(arms="open", sad=0.4), 0.4), ("m:away", "jesus", dict(face="@d1"), 0.4),
        ("m:give-0.4", "d1", dict(arms="down"), 0.4),
        ("m:give-0.2", "jesus", dict(armR="open", face=-0.3, joy=0.4), 0.4),
        ("m:give+0.6", "d2", dict(face="@jesus", sad=0.6, armL="hips", armR="hips"), 0.4),
        ("m:give+0.6", "d1", dict(face="@jesus", sad=0.6), 0.4),
        # a little boy steps forward
        ("b3-0.2", "jesus", dict(armR="down", face=-0.2), 0.4),
        ("b3", "d1", dict(x=-0.72, y=0.90, face="@jesus"), 0.04), ("b3", "boy", dict(kneel=0.0), 0.4),
        ("b3+0.4", "boy", dict(x=-0.70, y=0.12), "m:five+0.2"),
        ("m:five+0.2", "boy", dict(face=0.85, armR=(-0.60, -0.60)), 0.3),
        ("m:five+0.5", "jesus", dict(face="@boy", joy=1.0), 0.4),
        ("m:fish+0.5", "boy", dict(head=(0.25, 0, 0), joy=0.0, sad=0.3), 0.4),
        ("m:have-0.8", "boy", dict(armR=(-0.80, -0.55), head=(-0.2, 0, 0), sad=0.0, joy=0.8), 0.4),
        ("m:have", "lunch", dict(hold="jesus.R"), 0.0), ("m:have", "jesus", dict(armR=(-0.92, 0.02)), 0.3),
        ("m:have+0.3", "boy", dict(armR="down"), 0.4),
        # thanks to heaven
        ("m:heaven-0.3", "jesus", dict(face=0.0, head=(-0.5, 0, 0), armR="up", armL="open"), 0.6),
        ("m:thanks+0.6", "jesus", dict(head=(0, 0, 0), armR="hold", armL="down"), 0.5),
        ("m:thanks", "boy", dict(head=(-0.4, 0, 0)), 0.5), ("m:thanks+0.2", "d1", dict(sad=0.0, head=(-0.3, 0, 0)), 0.5),
        # sharing: the baskets fill and keep going
        ("b5", "d1", dict(face="@jesus", armR="hold", head=(0, 0, 0)), 0.3), ("b5", "d2", dict(armL="hold", armR="down", sad=0.0), 0.3),
        ("m:share", "b1", dict(s=1.0), 0.3), ("m:share+0.2", "b2", dict(s=1.0), 0.3),
        ("m:share+0.3", "d1", dict(joy=1.0), 0.3), ("m:share+0.4", "d2", dict(joy=1.0), 0.3),
        ("m:going-0.6", "d1", dict(x=-1.25, y=1.0, face="@c2"), 1.6), ("m:going-0.5", "d2", dict(x=1.3, y=1.0, face="@c5"), 1.6),
        ("m:going+0.8", "c2", dict(sad=0.0, joy=1.0, head=(0, 0, 0), armR="reach"), 0.4),
        ("m:going+0.9", "c3", dict(sad=0.0, joy=1.0, head=(0, 0, 0)), 0.4),
        ("m:going+1.0", "c5", dict(sad=0.0, joy=1.0, armL="reach"), 0.4),
        ("m:going+1.1", "c6", dict(sad=0.0, joy=1.0), 0.4),
        ("m:full-0.6", "c1", dict(sad=0.0, joy=1.0, armR="hold"), 0.4), ("m:full-0.5", "c4", dict(sad=0.0, joy=1.0), 0.4),
        ("m:full-0.4", "c7", dict(sad=0.0, joy=1.0, arms="up"), 0.4), ("m:full-0.4", "c8", dict(sad=0.0, joy=1.0), 0.4),
        ("m:full-0.3", "c9", dict(sad=0.0, joy=1.0, armL="hold"), 0.4),
        ("m:full", "c2", dict(armR="down"), 0.4), ("m:full", "c5", dict(armL="down"), 0.4),
        # twelve baskets left over
        *[(f"m:twelve-0.3+{0.12 * i:.2f}", f"k{i}", dict(s=1.0), 0.18) for i in range(12)],
        ("b6", "d1", dict(x=-1.1, y=-0.3, face=0.3, armR="down"), 0.05), ("b6", "b1", dict(s=0.0), 0.05),
        ("b6", "d2", dict(x=0.95, y=-0.3, face=-0.3, armL="down"), 0.05), ("b6", "b2", dict(s=0.0), 0.05),
        ("b6", "boy", dict(x=-0.62, y=0.25, face=PI2), 0.05),
        ("m:leftovers", "d1", dict(arms="open"), 0.4), ("m:leftovers+0.1", "d2", dict(arms="open"), 0.4),
        ("m:leftovers+0.2", "boy", dict(arms="up", joy=1.0, head=(-0.2, 0, 0)), 0.4),
        # a little, made more than enough
        ("b7", "boy", dict(arms="down", face="@jesus", head=(-0.3, 0, 0)), 0.4),
        ("b7", "jesus", dict(face="@boy", armL="down", armR="down"), 0.4),
        ("b7", "lunch", dict(hold=None, x=0.25, y=-0.15, z=0.0), 0.0),
        ("m:enough-0.6", "jesus", dict(armR="reach", head=(0.2, 0, 0)), 0.4),
        ("b8+0.5", "pip", dict(look=1.0, face=-0.5), 0.8),
    ],
    shots=[
        ("w:all-0.2", (0.0, 1.4, 0.35), -90, 14, 5.6, 42, 0.04),
        ("b1", "@boy|lunch", -104, 9, 2.7, 52, 0.06),
        ("b2", (0.0, 1.2, 0.62), -90, 17, 5.4, 44, 0.05),
        ("m:give-0.2", "@d1|jesus", -84, 6, 3.4, 48, 0.05),
        ("b3", "@jesus", -88, 4, 2.3, 58, 0.06),
        ("m:five-0.3", "@boy|jesus", -86, 8, 4.0, 48, 0.05),
        ("b4", "@boy|jesus", -84, 8, 2.9, 50, 0.06),
        ("m:heaven-0.3", "@jesus|boy", -86, 6, 3.2, 50, 0.05),
        ("b5", "@jesus", -90, -6, 2.4, 52, 0.06),
        ("m:going-0.6", "@d1|jesus", -94, 7, 4.1, 48, 0.05),
        ("b6", (-0.85, 1.5, 0.42), -108, 17, 4.4, 45, 0.05),
        ("b7", (0.0, -0.55, 0.32), -90, 22, 3.9, 40, 0.04),
        ("b8", "@boy|jesus", -88, 5, 3.1, 50, 0.06),
        ("end-5.2", "@boy", -45, 4, 2.0, 58, 0.08),
        (None, "@pip", -95, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:five", "b4", "boy", "5 LOAVES + 2 FISH"), ("m:hungry-0.6", "b2", "c4", "5,000 PEOPLE"),
          ("m:twelve+0.2", "b7", "k5", "12 BASKETS LEFT OVER")],
    sfx=[("m:share", "sparkle.wav", 0.10), ("m:twelve", "ding.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

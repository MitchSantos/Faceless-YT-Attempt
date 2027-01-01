"""Little Lamb Stories EP113: she laughed (Genesis 18 and 21). Family-friendly: three visitors, a secret giggle, and a baby called Laughter."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("tentA", "oak"), near=("tentB",), out=())
WHO = ("abe", "sar", "t1", "t2", "t3", "pip")
THINGS = ("sunP", "bas", "lf1", "lf2", "babyI", "gleam", "jugA")
place = places(SETS, WHO, THINGS)


def camp(t, tx=1.05):
    """The tent on the right, the tree on the left."""
    return thing(t, "tentA", tx, 1.55, -0.30, 1.05) + thing(t, "oak", -1.15, 1.50, 0.0, 1.55)


def near(t):
    """Right in front of the tent door."""
    return thing(t, "tentB", 0.0, 1.15, 0.0, 1.45)


def abe(t, x, y, face, **ch):
    return who(t, "abe", x, y, face, **ch)


def sar(t, x, y, face, **ch):
    return who(t, "sar", x, y, face, **ch)


def giggle(t, n, k=5, d=0.15):
    """She shakes with laughter."""
    q = []
    for i in range(k):
        q += [(f"{t}+{2 * d * i:.2f}", n, dict(lean=0.10, z=0.035), d - 0.01), (f"{t}+{2 * d * i + d:.2f}", n, dict(lean=0.02, z=0.0), d - 0.01)]
    return q


def meal(t):
    """The three guests sit under the tree with bread."""
    return camp(t) + who(t, "t1", 0.0, 0.42, 0.0, kneel=0.75, arms=(-0.9, 0.15)) + who(t, "t2", -0.72, 0.10, PI2 - 0.55, kneel=0.75, arms=(-1.1, -0.1)) + who(t, "t3", 0.72, 0.10, -PI2 + 0.55, kneel=0.75, arms=(-1.1, -0.1)) + thing(t, "bas", 0.0, -0.12, 0.0, 1.1) + thing(t, "lf1", -0.33, -0.26, 0.4, 0.9, 0.062) + thing(t, "jugA", 0.32, -0.20, 0.0, 0.8, 0.16)


EP = dict(
    slug="laugh", title="SHE LAUGHED AT GOD'S PROMISE", ref="Genesis 18 & 21",
    verse=["\u201cIs any thing too hard", "for the LORD?\u201d"],
    verse_ref="GENESIS 18:14 (KJV)",
    vo=dict(
        text=("She heard a promise from God. And she laughed.\n"
              "Abraham was sitting by his tent. It was the hottest part of the day. And he looked up, and there were three visitors!\n"
              "And he ran! \"Sit down! Here, under the tree! Have some bread!\"\n"
              "And while they were eating, one of them said, \"Where's your wife, Sarah?\" \"In the tent.\" \"About this time next year, she'll have a son.\"\n"
              "And Sarah was listening, behind the door. And she was about ninety years old!\n"
              "And she laughed, all to herself. Me? Now?\n"
              "\"Why did Sarah laugh?\" he said. \"Is anything too hard for the Lord?\" \"I didn't laugh!\" said Sarah. \"Oh yes. You did.\"\n"
              "And the next year... there he was. A baby boy!\n"
              "And they called him Isaac. And do you know what that means? He laughs.\n"
              "What sounds too good for you to believe?"),
        beats=["She heard a promise", "Abraham was sitting by", "And he ran! \"Sit", "And while they were", "And Sarah was listening,", "And she laughed, all", "\"Why did Sarah laugh?\"", "And the next year...", "And they called him", "What sounds too good"],
        marks={"laughed0": "And she laughed. Abraham", "hot": "It was the hottest", "up": "And he looked up", "three": "three visitors", "ran": "And he ran", "sit": "\"Sit down", "here": "Here, under", "bread": "Have some", "eat": "And while they", "where": "\"Where's your", "tent": "\"In the tent", "about": "\"About this", "listen": "And Sarah was", "door": "behind the door", "ninety": "And she was about", "laughed": "And she laughed, all", "me": "Me?", "now": "Now?", "why": "\"Why did", "hard": "\"Is anything", "didnt": "\"I didn't", "oh": "\"Oh yes", "year": "And the next year", "there": "there he was", "baby": "A baby", "isaac": "Isaac.", "means": "what that means", "laughs": "He laughs", "good": "too good"},
        hold=3.6),
    music=dict(sad="m:ninety", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:listen-0.12", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("b7-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:ninety+0.6", "b5-0.25", "90 YEARS OLD")],
    clip_ok=[(n, "*") for n in THINGS + ("tentA", "oak", "tentB")] + [("abe", "sar")],
    touch=[("abe", "sar")],
    set=dict(road=False, desert=True, hills=0, stones=1, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62, mat="sand")), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50, mat="sand")), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66, mat="sand"))]),
    cast=dict(
        abe=dict(preset="elder", robe=(0.60, 0.42, 0.24), cloth=(0.92, 0.86, 0.72), beard_col=(0.88, 0.86, 0.82), brows=True, s=0.0), sar=dict(preset="woman1", robe=(0.52, 0.32, 0.44), cloth=(0.92, 0.84, 0.70), hair=(0.72, 0.70, 0.66), brows=True, s=0.0),
        t1=dict(preset="man1", robe=(0.44, 0.56, 0.62), cloth=(0.90, 0.88, 0.80), brows=True, s=0.0), t2=dict(preset="man4", robe=(0.70, 0.54, 0.34), beard=True, s=0.0), t3=dict(preset="man4", robe=(0.46, 0.54, 0.40), hair=(0.30, 0.18, 0.10), beard=False, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tentA=dict(kind="camptent", vis=0.0), tentB=dict(kind="camptent", vis=0.0), oak=dict(kind="olive", vis=0.0), sunP=dict(kind="sunball", vis=0.0), bas=dict(kind="basket", vis=0.0), lf1=dict(kind="loaf", vis=0.0), lf2=dict(kind="loaf", vis=0.0), babyI=dict(kind="baby", vis=0.0), jugA=dict(kind="jug", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=12.0, r=0.5, count=36, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # she heard a promise from God, and she laughed
        *place("0", "near", "sar"), *near("0"), *sar("0", 0.0, 0.05, 0.0, armL=(-2.25, 0.05), head=(0, 0.15, 0.3)), ("m:laughed0-0.1", "sar", dict(armL=(-1.95, -0.42), armR=(-0.8, -0.2), eyes=0.7, joy=1.0, head=(-0.08, 0, 0)), 0.3), *giggle("m:laughed0+0.0", "sar", 4),
        # the hottest part of the day
        *place("b1-0.10", "camp", "abe", things=("sunP",)), *camp("b1-0.10"), *thing("b1-0.10", "sunP", -0.10, 5.6, 0.0, 1.1, 4.0), *abe("b1-0.10", 0.42, 0.40, -0.25, kneel=0.72, eyes=0.5, head=(0.15, 0, 0)), *[(f"m:hot+{0.1 + 0.26 * i:.2f}", "abe", dict(armR=(-2.2, -0.05 if i % 2 else 0.30)), 0.22) for i in range(8)], ("m:up-0.05", "abe", dict(eyes=0.0, head=(-0.12, 0, -0.35), armR=(-0.8, 0.1)), 0.35),
        *place("m:up+1.10", "out", "t1", "t2", "t3", things=("sunP",)), *thing("m:up+1.10", "sunP", 0.55, 5.6, 0.0, 1.0, 3.9), *who("m:up+1.10", "t1", 0.0, 0.10, 0.0), *who("m:up+1.10", "t2", -0.68, 0.35, 0.1), *who("m:up+1.10", "t3", 0.68, 0.35, -0.1), ("m:three+0.0", "t1", dict(armL=(-2.4, 0.3)), 0.35),
        # and he ran!
        *place("b2-0.10", "camp", "abe"), *camp("b2-0.10"), *abe("b2-0.10", 0.95, 0.10, -PI2 + 0.35, lean=-0.18, arms=(-1.3, 0.3)), *run("b2+0.0", "abe", 0.95, 0.10, -0.75, 0.0, 1.8, 0.09, 0.15),
        *place("m:sit-0.12", "camp", "abe", "t1", "t2", "t3"), *camp("m:sit-0.12"), *who("m:sit-0.12", "t1", -0.84, 0.22, PI2 - 0.45), *who("m:sit-0.12", "t2", -0.44, 0.62, PI2 - 0.55, s=0.92), *who("m:sit-0.12", "t3", -0.06, 0.98, PI2 - 0.70, s=0.92), ("m:here+0.25", "t1", dict(head=(0, 0, 0.35)), 0.3), ("m:here+0.35", "t2", dict(head=(-0.05, 0, 0.3)), 0.3), ("m:here+0.15", "t3", dict(head=(0.12, 0, 0)), 0.2), ("m:here+0.4", "t3", dict(head=(0, 0, 0)), 0.2), *abe("m:sit-0.12", 0.50, 0.0, -PI2 + 0.45, joy=0.8, arms=(-1.4, 0.8)), ("m:here-0.05", "abe", dict(armL=(-2.15, 1.0), armR=(-0.6, 0.25)), 0.3), ("m:here+0.55", "abe", dict(armL=(-1.8, 1.0)), 0.25), ("m:here+0.85", "abe", dict(armL=(-2.15, 1.0)), 0.25),
        *place("m:bread-0.12", "camp", "abe", "t1", "t2", "t3", things=("bas", "lf1", "jugA")), *meal("m:bread-0.12"), ("m:bread-0.12", "abe", dict(s=0.0), 0.04), ("m:bread+0.1", "bas", dict(s=1.25), 0.12), ("m:bread+0.24", "bas", dict(s=1.1), 0.12), *nod("m:bread+0.3", "t1", 3),
        # where's your wife, Sarah? In the tent.
        *place("b3-0.10", "camp", "abe", "t1", "t2", "t3", things=("bas", "lf1", "jugA")), *meal("b3-0.10"), *abe("b3-0.10", 0.62, 0.85, -0.6, s=0.88), ("b3-0.05", "t3", dict(x=0.74), 0.04), ("m:eat+0.3", "t2", dict(arms=(-1.95, -0.30)), 0.3), ("m:eat+0.9", "t2", dict(arms=(-1.1, -0.1)), 0.3), ("m:where-0.05", "t1", dict(head=(0, 0, 0.5), armL=(-1.1, 0.7)), 0.3), ("m:tent+0.0", "abe", dict(armR=(-0.3, 2.1), face=-0.1, head=(0, 0, 0.5)), 0.3),
        *place("m:about-0.12", "camp", "t1"), *camp("m:about-0.12", 1.15), *who("m:about-0.12", "t1", 0.0, 0.10, 0.0, joy=0.6), ("m:about+0.1", "t1", dict(armL=(-1.9, 0.10)), 0.35), *nod("m:about+1.0", "t1", 3), ("m:about+2.3", "t1", dict(armL=(-1.2, -0.30), armR=(-1.2, -0.30)), 0.4),
        # and Sarah was listening, behind the door
        *place("m:listen-0.12", "near", "sar"), *near("m:listen-0.12"), *sar("m:listen-0.12", 0.28, 0.62, -0.35, armL=(-2.25, -0.02), head=(0.0, 0.18, 0.30)), ("m:listen+0.4", "sar", dict(lean=-0.12), 0.5),
        *place("m:ninety-0.12", "near", "sar"), *near("m:ninety-0.12"), *sar("m:ninety-0.12", 0.0, 0.10, 0.0, sad=0.5, armR=(-0.6, 0.2)), ("m:ninety+0.5", "sar", dict(arms=(-0.9, 0.8)), 0.35),
        # she laughed, all to herself
        *place("b5-0.10", "near", "sar"), *near("b5-0.10"), *sar("b5-0.10", 0.0, 0.10, 0.0, armL=(-1.95, -0.42), armR=(-0.8, -0.2), eyes=0.7, joy=1.0), *giggle("b5+0.2", "sar", 8), ("m:me-0.1", "sar", dict(eyes=0.0, armL=(-1.55, -0.45), lean=0.0), 0.25), ("m:now-0.1", "sar", dict(arms=(-1.2, 0.9), joy=0.3, head=(0, 0.2, 0)), 0.3),
        # why did Sarah laugh?
        *place("b6-0.10", "camp", "t1"), *camp("b6-0.10", 1.15), *who("b6-0.10", "t1", 0.0, 0.10, 0.2, joy=0.4, head=(0, 0, 0.35)), ("m:hard-0.1", "t1", dict(face=0.0, head=(-0.05, 0, 0), arms=(-1.3, 0.75)), 0.4),
        *place("m:didnt-0.12", "near", "sar"), *near("m:didnt-0.12"), *sar("m:didnt-0.12", 0.0, 0.0, 0.0, arms=(-1.4, 0.7), sad=0.3), *shake("m:didnt-0.05", "sar", 7, 0.28, 0.13),
        *place("m:oh-0.12", "camp", "t1", "sar"), *camp("m:oh-0.12", 1.15), *who("m:oh-0.12", "t1", -0.44, 0.0, PI2 - 0.55, joy=0.9), *sar("m:oh-0.12", 0.46, 0.0, -PI2 + 0.55, sad=0.2), *nod("m:oh+0.1", "t1", 3), ("m:oh+1.0", "t1", dict(armL=(-1.5, 0.05)), 0.3), ("m:oh+1.3", "sar", dict(armR=(-1.95, -0.42), joy=0.7, sad=0.0), 0.3), *giggle("m:oh+1.5", "sar", 2),
        # and the next year... there he was
        *place("b7-0.10", "near", "sar", "abe"), *near("b7-0.10"), *sar("b7-0.10", 0.34, 0.0, -0.25, arms=(-1.1, -0.15), head=(0.25, 0, 0), joy=0.8), *abe("b7-0.10", -0.38, 0.05, 0.55, head=(0.15, 0, 0.2), joy=0.8), *thing("b7-0.10", "babyI", 0.0, -0.34, 0.0, 0.0, 0.62, hold="sar.robe"), *thing("b7-0.10", "gleam", 0.30, -0.35, 0.0, 0.02, 0.80), ("m:there-0.05", "babyI", dict(s=1.0), 0.25), ("m:there+0.0", "gleam", dict(s=0.9), 0.4), ("m:baby+0.0", "abe", dict(arms=(-2.4, 0.4)), 0.25), *hop("m:baby+0.0", "abe", 3, 0.08, 0.14),
        # Isaac. He laughs.
        *place("b8-0.10", "near", "sar", "abe", things=("babyI",)), *near("b8-0.10"), *sar("b8-0.10", 0.34, 0.0, -0.10, arms=(-1.1, -0.15), joy=0.8), *abe("b8-0.10", -0.38, 0.0, 0.10, joy=0.8), *thing("b8-0.10", "babyI", 0.0, -0.34, 0.0, 1.0, 0.62, hold="sar.robe"), ("m:means+0.1", "abe", dict(armL=(-1.3, 0.7)), 0.3), ("m:laughs-0.1", "abe", dict(armL=(-0.6, 0.2), eyes=0.7), 0.2), ("m:laughs-0.1", "sar", dict(eyes=0.7), 0.2), *giggle("m:laughs-0.1", "abe", 4), *giggle("m:laughs-0.03", "sar", 4), *[(f"m:laughs+{0.0 + 0.16 * i:.2f}", "babyI", dict(z=0.70 if i % 2 else 0.62), 0.15) for i in range(6)], ("m:laughs+0.96", "babyI", dict(z=0.62), 0.1),
        # what sounds too good for you to believe?
        *place("b9-0.10", "near", "pip"), *near("b9-0.10"), *pip("b9-0.10", 0.0, -0.45, PI2 - 0.4, s=0.76), ("b9+0.8", "pip", dict(face=0.0), 0.4), *nod("m:good-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.94), -90, 4, 3.7, 45, 0.10),
        ("m:up+1.10", (0.0, 0.2, 1.02), -90, 5, 4.9, 45, 0.05),
        ("b2-0.10", (0.0, 0.2, 0.98), -90, 4, 4.7, 45, 0.05),
        ("m:sit-0.12", (0.0, 0.1, 0.94), -90, 5, 4.9, 45, 0.04),
        ("m:bread-0.12", (0.0, 0.1, 0.96), -90, 5, 4.8, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.74), -90, 8, 4.7, 45, 0.05),
        ("m:about-0.12", (0.0, 0.2, 0.84), -90, 8, 4.9, 45, 0.05),
        ("m:listen-0.12", (0.0, 0.0, 0.98), -90, 3, 2.9, 45, 0.08),
        ("m:ninety-0.12", (0.10, 0.4, 0.94), -90, 4, 3.8, 45, 0.06),
        ("b5-0.10", (0.0, 0.0, 0.94), -90, 4, 3.4, 45, 0.06),
        ("m:me-0.12", (0.0, 0.0, 0.92), -90, 4, 3.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 1.00), -90, 3, 2.7, 45, 0.08),
        ("m:didnt-0.12", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.08),
        ("m:oh-0.12", (0.0, 0.0, 0.94), -90, 4, 3.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 0.94), -90, 5, 4.5, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.90), -90, 5, 4.2, 45, 0.08),
        ("b9-0.10", (0.0, 0.0, 0.92), -90, 4, 3.9, 45, 0.06),
        (None, (0.0, 0.0, 0.60), -90, 8, 3.5, 45, 0.08),
    ],
    sfx=[("m:three+0.0", "ding.wav", 0.06), ("b2+0.0", "stomp.wav", 0.04), ("m:oh+1.0", "boing.wav", 0.05), ("m:there-0.05", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

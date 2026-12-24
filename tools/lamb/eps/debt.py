"""Little Lamb Stories EP59: the man who owed too much (Matthew 18:21-35). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
KY = 0.88                                    # the throne
SETS = dict(hall=("hall", "throne"), plain=("hall",), town=("wall",), cell=("cell", "gl", "gr"), out=())
WHO = ("king", "man", "fr", "g1", "g2", "jesus", "peter", "d1", "d2", "pip")
THINGS = ("crown", "mount", "bill", "half1", "half2", "purse", "gleam", "moonl", "hm1", "hm2", "olv")
place = places(SETS, WHO, THINGS)


def king(t, seat=True, x=0.0, y=0.0, face=0.0, **ch):
    k = 0.62 if seat else ch.get("kneel", 0.0)
    q = dict(kneel=0.62, z=0.18, arms=(-0.95, 0.12)) if seat else {}
    return who(t, "king", 0.0 if seat else x, KY + 0.05 if seat else y, face, **{**q, **ch}) + thing(t, "crown", 0.0, 0.05, 0.0, 1.0, 1.235 - 0.433 * k, hold="king.robe")


def beg(t, n, m1, m2, m3, x=0.0, y=-0.50):
    """The very same begging, twice: the knees, the hands, the promise."""
    return (who(t, n, x, y, 0.0, sad=1.0, arms=(-0.5, 0.2)) + [(f"{t}+0.45", n, dict(kneel=0.85), 0.35), (f"{m1}-0.10", n, dict(arms=(-1.25, -0.40), head=(-0.15, 0, 0)), 0.3)]
            + [(f"{m2}+{0.15 * i:.2f}", n, dict(arms=(-1.45 if i % 2 == 0 else -1.15, -0.40)), 0.14) for i in range(5)] + [(f"{m3}-0.05", n, dict(arms=(-1.15, 0.65), head=(-0.10, 0.10, 0)), 0.3), (f"{m3}+0.75", n, dict(arms=(-1.35, 0.75), head=(-0.10, -0.10, 0)), 0.3)])


def cell(t, open_):
    return thing(t, "cell", 0.0, 0.0) + thing(t, "gl", -1.33, -0.30, 1.75 * open_) + thing(t, "gr", 1.33, -0.30, -1.75 * open_) + [(t, "moonl", dict(vis=1.0, lit=1.9), 0.04)]


EP = dict(
    slug="debt", title="HE OWED TOO MUCH", ref="Matthew 18",
    verse=["\u201c\u2026Until seven times: but,", "Until seventy times", "seven.\u201d"],
    verse_ref="MATTHEW 18:22 (KJV)",
    vo=dict(
        text=("He owed the king so much money, it would take almost two hundred thousand years to pay it back.\n"
              "So he fell on his knees. \"Please! Give me time! I'll pay you everything!\"\n"
              "And the king felt sorry for him. And he let it all go. Every last coin. Free!\n"
              "He walked out the door. And there was a friend, who owed him a little money. About a hundred days of work.\n"
              "And the friend fell on his knees. \"Please! Give me time! I'll pay you everything!\"\n"
              "The very same words. And he said... no. And he had him thrown in jail.\n"
              "When the king heard that, he was furious. \"I let go of all of yours. You couldn't let go of his?\"\n"
              "Jesus told this story because Peter asked him, \"How many times do I have to forgive? Seven?\" And Jesus said, \"Seventy times seven.\"\n"
              "So who still owes you?"),
        beats=["He owed the king", "So he fell on", "And the king felt", "He walked out the", "And the friend fell", "The very same words.", "When the king heard", "Jesus told this story", "So who still owes"],
        marks={"would": "it would take", "pay": "to pay", "please": "Please!", "time": "Give me", "every": "everything", "let": "And he let", "last": "Every last", "free": "Free!", "friend": "And there was", "hundred": "About a hundred", "please2": "Please!", "time2": "Give me", "every2": "everything", "said": "And he said...", "no": "no.", "jail": "And he had", "furious": "he was furious", "yours": "I let go", "his": "You couldn't", "peter": "because Peter", "how": "How many", "seven": "Seven?", "said7": "And Jesus said", "seventy": "Seventy", "who": "who still"},
        hold=3.6),
    music=dict(sad="b4", resolve="m:said7"),
    endcard_at="b8-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:would-0.12", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("m:free-0.12", "story", 0.04), ("m:jail-0.12", "night", 0.04), ("b6-0.10", "dusk", 0.04), ("m:his-0.12", "dusk", 0.04), ("b7-0.10", "story", 0.04), ("m:seventy-0.12", "firstlight", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:would-0.05", "b1-0.15", "200,000 YEARS OF WORK"), ("m:hundred-0.05", "b4-0.15", "100 DAYS OF WORK"), ("m:seven-0.05", "m:said7-0.1", "7 TIMES?"), ("m:seventy-0.05", "b8-0.15", "70 \u00d7 7")],
    clip_ok=[(n, "*") for n in THINGS + ("hall", "throne", "wall", "cell", "gl", "gr")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.6, 0.9), (3.6, 2.7, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 2.6)]),
    cast=dict(
        king=dict(preset="king", s=0.0), man=dict(preset="man4", robe=(0.30, 0.44, 0.42), brows=True, sash=(0.72, 0.42, 0.18), s=0.0), fr=dict(preset="man2", robe=(0.62, 0.50, 0.34), cloth=(0.56, 0.62, 0.44), beard=True, brows=True, s=0.0),
        g1=dict(preset="man4", robe=(0.46, 0.26, 0.20), s=0.0), g2=dict(preset="man4", robe=(0.46, 0.26, 0.20), skin=(0.52, 0.34, 0.22), s=0.0),
        jesus=dict(preset="jesus", s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), d1=dict(preset="man1", s=0.0), d2=dict(preset="man4", robe=(0.52, 0.40, 0.56), beard=False, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", x=0.0, y=KY, vis=0.0), wall=dict(kind="gate", x=0.0, y=1.45, vis=0.0),
        cell=dict(kind="cell", vis=0.0), gl=dict(kind="bargate", x=-1.33, y=-0.30, vis=0.0, args=dict(w=1.32, count=8)), gr=dict(kind="bargate", x=1.33, y=-0.30, vis=0.0, args=dict(w=1.32, count=8, side=-1)), moonl=dict(kind="glow", x=0.5, y=-1.9, z=1.9, vis=0.0, args=dict(power=34.0, r=0.01, count=0, size=0.7)),
        crown=dict(kind="crown", vis=0.0), mount=dict(kind="goldhill", vis=0.0), bill=dict(kind="bill", vis=0.0), half1=dict(kind="bill", vis=0.0, args=dict(L=0.5)), half2=dict(kind="bill", vis=0.0, args=dict(L=0.5)), olv=dict(kind="olive", vis=0.0),
        purse=dict(kind="purse", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.5, count=46, size=0.4)), hm1=dict(kind="helmet", vis=0.0), hm2=dict(kind="helmet", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # so much money
        *place("0", "hall", "king", "man", "g1", "g2", things=("crown", "bill", "hm1", "hm2")), *king("0", head=(0.12, 0, 0)), *who("0", "g1", -0.52, -0.22, 0.25, armL=(-1.95, 0.30)), *who("0", "g2", 0.98, 0.42, -0.35), *held("0", "hm1", "g1.robe", 0.0, 0.0, 1.205), *held("0", "hm2", "g2.robe", 0.0, 0.0, 1.205), *who("0", "man", 0.44, -0.55, -0.35, sad=0.8, head=(0.0, 0, -0.5)), *held("0", "bill", "g1.L", 0.02, -0.04, 0.0, 1.6, sz=0.12), ("0.35", "bill", dict(sz=0.92), 1.4), ("1.2", "man", dict(head=(-0.05, 0, -0.4), arms=(-2.0, -0.50)), 0.3), *shake("1.5", "man", 4, 0.20, 0.12),
        *place("m:would-0.12", "out", "man", things=("mount",)), *thing("m:would-0.12", "mount", 0.0, 1.05, 0.0, 1.45, 0.0, sz=0.05), ("m:would-0.10", "mount", dict(sz=1.45), 1.1), *who("m:would-0.12", "man", 0.0, -0.78, PI, s=0.62, arms=(-2.3, 0.45), head=(-0.3, 0, 0)), ("m:would+1.3", "man", dict(face=0.35, sad=1.0, arms=(-2.0, -0.50), head=(0.05, 0, 0)), 0.45),
        # on his knees
        *place("b1-0.10", "plain", "man"), *beg("b1-0.10", "man", "m:please", "m:time", "m:every"),
        # the king lets it go
        *place("b2-0.10", "hall", "king", "man", things=("crown",)), *king("b2-0.10", head=(0.10, 0, 0)), *who("b2-0.10", "man", 0.0, -0.78, PI, kneel=0.85, arms=(-1.25, -0.40), head=(-0.2, 0, 0)), ("b2+0.5", "king", dict(sad=0.8, armR=(-1.8, -0.50), head=(0.12, 0.10, 0)), 0.5),
        *place("m:let-0.12", "hall", "king", things=("crown", "half1", "half2")), *king("m:let-0.12", joy=0.6, arms=(-1.45, -0.18), z=0.18), *held("m:let-0.12", "half1", "king.R", 0.095, -0.05, 0.10, 1.0), *held("m:let-0.12", "half2", "king.L", -0.095, -0.05, 0.10, 1.0), ("m:let+0.5", "king", dict(armL=(-1.45, 0.55), armR=(-1.45, 0.55)), 0.16), ("m:let+0.5", "half1", dict(ry=-0.25), 0.16), ("m:let+0.5", "half2", dict(ry=0.25), 0.16), ("m:let+0.95", "king", dict(arms=(-1.15, 0.65), joy=1.0), 0.3),
        *place("m:last-0.12", "out", "man", things=("mount",)), *thing("m:last-0.12", "mount", 0.0, 1.05, 0.0, 1.45, 0.0, sz=1.45), ("m:last-0.05", "mount", dict(sz=0.02, s=1.1), 1.15), ("m:last+1.1", "mount", dict(vis=0.0), 0.04), *who("m:last-0.12", "man", 0.0, -0.78, PI, s=0.62, arms=(-2.3, 0.45), head=(-0.2, 0, 0)), ("m:last+0.9", "man", dict(face=0.0, arms=(-0.4, 0.3), head=(0, 0, 0), joy=0.5), 0.35),
        *place("m:free-0.12", "plain", "man", things=("gleam",)), *who("m:free-0.12", "man", 0.0, -0.45, 0.0, joy=1.0, arms=(-2.5, 0.55)), *thing("m:free-0.12", "gleam", 0.0, -0.35, 0.0, 1.0, 1.2, lit=0.7), *hop("m:free-0.02", "man", 4, 0.12, 0.13),
        # out of the door: a friend
        *place("b3-0.10", "town", "man"), *who("b3-0.10", "man", -0.80, -0.30, PI2 - 0.45, joy=1.0, arms=(-0.5, 0.35)), ("b3-0.05", "man", dict(x=0.15), 1.9), *[(f"b3+{0.0 + 0.2 * i:.1f}", "man", dict(z=0.08 if i % 2 == 0 else 0.0, armL=(-0.7 if i % 2 == 0 else 0.3, 0.2), armR=(0.3 if i % 2 == 0 else -0.7, 0.2)), 0.19) for i in range(10)],
        *place("m:friend-0.12", "town", "man", "fr"), *who("m:friend-0.12", "man", -0.48, -0.32, PI2 - 0.55, joy=0.6), *who("m:friend-0.12", "fr", 0.48, -0.30, -PI2 + 0.55, joy=0.8, armR=(-2.4, 0.45)), *[(f"m:friend+{0.1 + 0.2 * i:.1f}", "fr", dict(armR=(-2.4, 0.25 if i % 2 == 0 else 0.60)), 0.19) for i in range(5)], ("m:friend+0.8", "man", dict(joy=0.0, sad=0.3, head=(0.08, 0, 0)), 0.4), ("m:friend+1.5", "man", dict(armL=(-1.35, 0.12)), 0.3), ("m:friend+1.6", "fr", dict(joy=0.0, sad=0.8, armR=(-0.3, 0.2), head=(0.15, 0, 0)), 0.4),
        *place("m:hundred-0.12", "town", "man", "fr", things=("purse",)), *who("m:hundred-0.12", "man", -0.78, 0.45, 0.6, arms=(-1.05, -0.45)), *who("m:hundred-0.12", "fr", 0.78, 0.45, -0.6, sad=0.8, head=(0.2, 0, 0)), *thing("m:hundred-0.12", "purse", 0.0, -0.35, 0.0, 2.0, 0.0), *hop("m:hundred-0.05", "purse", 1, 0.08, 0.12, z=0.0),
        # the same knees, the same words
        *place("b4-0.10", "town", "fr"), *beg("b4-0.10", "fr", "m:please2", "m:time2", "m:every2"),
        *place("b5-0.10", "town", "man", "fr"), *who("b5-0.10", "man", -0.44, -0.30, PI2 - 0.5, arms=(-1.05, -0.45), head=(0.20, 0, 0)), *who("b5-0.10", "fr", 0.46, -0.35, -PI2 + 0.4, kneel=0.85, sad=1.0, arms=(-1.25, -0.40), head=(-0.2, 0, 0)), ("b5+0.6", "man", dict(head=(0.0, 0, 0.5)), 0.4),
        *place("m:said-0.12", "town", "man"), *who("m:said-0.12", "man", 0.0, -0.42, 0.0, arms=(-1.05, -0.45), head=(0.10, 0, 0)), *shake("m:no-0.15", "man", 6, 0.34, 0.13),
        *place("m:jail-0.12", "cell", "fr", "g1", things=("moonl", "hm1")), *cell("m:jail-0.12", 1.0), *who("m:jail-0.12", "fr", -0.10, 0.45, 0.10, sad=1.0, arms=(-1.1, -0.30)), *who("m:jail-0.12", "g1", 1.05, -0.62, -PI2 + 0.7, armR=(-1.4, 0.3)), *held("m:jail-0.12", "hm1", "g1.robe", 0.0, 0.0, 1.205), ("m:jail+0.45", "gl", dict(rz=0.0), 0.30), ("m:jail+0.55", "gr", dict(rz=0.0), 0.30), ("m:jail+0.9", "fr", dict(y=0.12, arms=(-1.6, 0.10), head=(0.05, 0, 0)), 0.5),
        # the king hears of it
        *place("b6-0.10", "hall", "king", "g2", things=("crown", "hm2")), *king("b6-0.10"), *who("b6-0.10", "g2", 0.66, 0.12, PI + 0.65, armR=(-0.8, 0.2)), *held("b6-0.10", "hm2", "g2.robe", 0.0, 0.0, 1.205), ("m:furious-0.25", "king", dict(kneel=0.0, z=0.10, y=KY - 0.32), 0.22), ("m:furious-0.25", "crown", dict(z=1.235), 0.22), ("m:furious+0.0", "king", dict(arms=(-2.4, 0.60), head=(0.05, 0, 0)), 0.18), *shake("m:furious+0.15", "king", 5, 0.22, 0.10), *hop("m:furious+0.0", "g2", 2, 0.08, 0.12),
        *place("m:yours-0.12", "hall", "king", "man", things=("crown",)), *king("m:yours-0.12", False, -0.42, -0.28, PI2 - 0.55, armL=(-1.5, 0.10), head=(0.18, 0, 0)), *who("m:yours-0.12", "man", 0.46, -0.35, -PI2 + 0.55, kneel=0.75, sad=1.0, arms=(-1.1, -0.35), head=(0.15, 0, 0)), ("m:yours+0.9", "king", dict(armR=(-1.3, 0.95), armL=(-1.2, 0.75)), 0.3),
        *place("m:his-0.12", "out", "man", things=("mount", "purse")), *thing("m:his-0.12", "mount", -0.48, 1.05, 0.0, 1.10, 0.0, sz=1.25), *thing("m:his-0.12", "purse", 0.52, -0.25, 0.0, 1.3, 0.13), *who("m:his-0.12", "man", 0.52, 0.55, -0.15, sad=1.0, head=(0.35, 0, 0)), *hop("m:his+0.35", "purse", 2, 0.07, 0.13, z=0.13),
        # Peter's question
        *place("b7-0.10", "out", "jesus", "peter", "d1", "d2", things=("olv",)), *thing("b7-0.10", "olv", 0.0, 1.9, 0.0, 1.5), *who("b7-0.10", "jesus", 0.40, -0.22, -PI2 + 0.75, joy=0.4), *who("b7-0.10", "peter", -0.42, -0.25, PI2 - 0.75), *who("b7-0.10", "d1", -0.98, 0.42, 0.7), *who("b7-0.10", "d2", 0.98, 0.45, -0.7), ("m:peter+0.0", "peter", dict(armL=(-1.5, 0.35)), 0.3), ("m:how-0.1", "peter", dict(armL=(-1.2, 0.55), armR=(-1.2, 0.65), head=(0, 0.12, 0)), 0.35),
        *place("m:seven-0.15", "out", "peter", things=("olv",)), ("m:seven-0.15", "olv", dict(x=1.02), 0.04), *who("m:seven-0.15", "peter", 0.0, -0.42, 0.10, joy=0.9, proud=0.8, arms=(-2.45, 0.40), head=(-0.05, 0.10, 0)), *hop("m:seven+0.0", "peter", 2, 0.06, 0.13),
        *place("m:said7-0.12", "out", "jesus", things=("olv",)), *who("m:said7-0.12", "jesus", 0.0, -0.42, 0.0, joy=0.6, armR=(-0.5, 0.2)), ("m:said7+0.2", "jesus", dict(head=(0.04, 0.08, 0)), 0.4),
        *place("m:seventy-0.12", "out", "jesus", "peter", "d1", "d2", things=("gleam", "olv")), ("m:seventy-0.12", "olv", dict(x=0.0), 0.04), *who("m:seventy-0.12", "jesus", 0.40, -0.22, -PI2 + 0.75, joy=0.9, armR=(-1.3, 0.45)), *who("m:seventy-0.12", "peter", -0.42, -0.25, PI2 - 0.75, arms=(-1.9, -0.45), head=(-0.15, 0, 0)), *who("m:seventy-0.12", "d1", -0.98, 0.42, 0.7, arms=(-2.2, 0.4)), *who("m:seventy-0.12", "d2", 0.98, 0.45, -0.7, arms=(-2.2, 0.4)), *thing("m:seventy-0.12", "gleam", 0.0, 0.3, 0.0, 1.5, 1.5, lit=0.6), *hop("m:seventy+0.0", "peter", 1, 0.07, 0.10),
        # who still owes you?
        *place("b8-0.10", "out", "pip", things=("half1", "olv")), *thing("b8-0.10", "olv", -0.95, 1.5, 0.0, 1.2), *thing("b8-0.10", "half1", -0.36, -0.50, 0.25, 1.15, 0.60), *pip("b8-0.10", 0.34, -0.45, -0.85, s=0.72), ("m:who+0.5", "pip", dict(face=0.05, look=0.2), 0.4), ("b8+1.5", "half1", dict(ry=0.35), 0.35), *hop("b8+1.45", "pip", 2, 0.06, 0.14),
    ],
    shots=[
        ("m:would-0.12", (0.0, 0.2, 0.92), -90, 5, 4.6, 45, 0.12),
        ("b1-0.10", (0.0, 0.3, 0.92), -90, 5, 5.4, 45, 0.16),
        ("b2-0.10", (0.0, -0.4, 0.72), -90, 5, 2.9, 46, 0.12),
        ("m:let-0.12", (0.0, 0.2, 0.90), -90, 9, 4.6, 45, 0.08),
        ("m:last-0.12", (0.0, 0.8, 0.98), -90, 3, 3.1, 45, 0.08),
        ("m:free-0.12", (0.0, 0.3, 0.92), -90, 5, 5.4, 45, 0.08),
        ("b3-0.10", (0.0, -0.4, 0.98), -90, 2, 3.2, 45, 0.06),
        ("m:friend-0.12", (0.0, -0.1, 0.84), -90, 5, 4.3, 45, 0.08),
        ("m:hundred-0.12", (0.0, -0.2, 0.90), -90, 4, 3.6, 45, 0.08),
        ("b4-0.10", (0.0, 0.0, 0.66), -90, 5, 4.0, 45, 0.10),
        ("b5-0.10", (0.0, -0.4, 0.72), -90, 5, 2.9, 46, 0.12),
        ("m:said-0.12", (0.0, -0.3, 0.86), -90, 4, 3.6, 45, 0.06),
        ("m:jail-0.12", (0.0, -0.4, 0.96), -90, 3, 2.6, 46, 0.10),
        ("b6-0.10", (0.05, 0.1, 0.88), -90, 4, 4.4, 45, 0.08),
        ("m:yours-0.12", (0.0, 0.2, 0.92), -90, 3, 4.2, 45, 0.12),
        ("m:his-0.12", (0.0, -0.3, 0.88), -90, 4, 3.7, 45, 0.08),
        ("b7-0.10", (0.0, 0.2, 0.74), -90, 6, 4.9, 45, 0.08),
        ("m:seven-0.15", (0.0, -0.1, 0.88), -90, 4, 4.1, 45, 0.08),
        ("m:said7-0.12", (0.0, -0.4, 0.96), -90, 3, 2.9, 46, 0.06),
        ("m:seventy-0.12", (0.0, -0.4, 0.96), -90, 3, 2.7, 46, 0.06),
        ("b8-0.10", (0.0, -0.1, 0.88), -90, 4, 4.1, 45, 0.08),
        (None, (0.0, -0.4, 0.46), -90, 8, 3.4, 45, 0.08),
    ],
    sfx=[("0.35", "slide-down.wav", 0.06), ("m:would+0.0", "clink.wav", 0.10), ("m:would+0.35", "clink.wav", 0.09), ("m:would+0.7", "clink.wav", 0.08), ("m:let+0.5", "zip-up.wav", 0.08), ("m:free-0.02", "sparkle.wav", 0.12), ("m:hundred-0.05", "clink.wav", 0.08), ("m:jail+0.75", "iron_gate.wav", 0.12), ("m:furious-0.15", "stomp.wav", 0.12), ("m:his+0.35", "clink.wav", 0.07), ("m:seven+0.0", "ding.wav", 0.07), ("m:seventy-0.02", "sparkle.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)

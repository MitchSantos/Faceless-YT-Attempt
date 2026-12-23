"""Little Lamb Stories EP63: knocking at midnight (Luke 11:5-10). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
HX, HY = -0.95, 0.55                         # the neighbour's house, open at the front; its right wall is at x = 0.65
DX, DY = 0.65, 0.365                         # the middle of the door in that wall
OUT = 1.13                                   # where he stands to knock
SHUT, OPEN = -PI2, -PI2 - 1.32
SETS = dict(house=("house", "door", "bed", "pil", "pil2", "starsk", "nl", "ol"), home=("house2", "tb"), night=("lane", "h1", "h2", "starsk", "nl"), day=("olvA",), out=())
WHO = ("man", "nei", "boy", "girl", "vis", "jesus", "k1", "k2", "kid", "pip")
THINGS = ("empty", "full", "l1", "l2", "l3", "lampn", "staff", "gleam", "beam", "table", "blan")
place = places(SETS, WHO, THINGS)


def house(t, open_=0.0, lit=0.5):
    return (thing(t, "house", HX, HY) + thing(t, "door", DX, 0.745, SHUT + (OPEN - SHUT) * open_) + thing(t, "bed", CX, 0.92) + thing(t, "pil", CX - 0.78, 0.76, 0.0, 0.9, 0.27) + thing(t, "pil2", CX + 0.76, 0.76, 0.0, 0.9, 0.27)
            + [(t, "nl", dict(vis=1.0, lit=lit), 0.04), (t, "ol", dict(vis=1.0, lit=1.0), 0.04)] + thing(t, "starsk", 0.6, 4.3))


CX = -0.42                                   # the middle of the bed
UP = dict(kneel=0.60, z=0.30)                # the father, upright on it


def asleep(t, *up, **ch):
    """Boy and girl feet to feet in the bed, the father asleep sitting up behind them; whoever is named in `up` is handled by the caller."""
    q = []
    if "nei" not in up:
        q += who(t, "nei", CX, 1.12, 0.10, **{**UP, **dict(eyes=1.0, arms=(-0.5, 0.1), head=(0.12, 0.28, 0)), **ch})
    if "boy" not in up:
        q += who(t, "boy", CX - 0.03, 0.74, PI2, s=0.70, lie=1.0, z=0.325, eyes=1.0)
    if "girl" not in up:
        q += who(t, "girl", CX + 0.03, 0.74, -PI2, s=0.68, lie=1.0, z=0.325, eyes=1.0)
    return q


def outside(t, **ch):
    return who(t, "man", OUT, DY - 0.05, -PI2 + 0.15, **{**dict(armR=(-0.92, 0.02), sad=0.4), **ch})


def knock(t, k=3, dt=0.17):
    return [(f"{t}+{dt * i:.2f}", "man", dict(armR=(-1.32 if i % 2 == 0 else -0.92, 0.02)), dt * 0.9) for i in range(2 * k)]


EP = dict(
    slug="midnight", title="KNOCKING AT MIDNIGHT", ref="Luke 11",
    verse=["\u201c\u2026knock, and it shall be", "opened unto you.\u201d"],
    verse_ref="LUKE 11:9 (KJV)",
    vo=dict(
        text=("It's midnight. And somebody is banging on your door. He wants bread.\n"
              "Jesus told this one. A man got a surprise visit from a friend. And he had nothing to feed him. Not even a crumb.\n"
              "So he ran to his neighbor's house. \"Hey! Can I borrow three loaves of bread?\"\n"
              "\"Go away! The door is locked! And the kids are in bed with me!\"\n"
              "So he knocked again.\n"
              "\"I'm not getting up!\"\n"
              "So he knocked again. And again. And again.\n"
              "\"All right! All right!\" And he got up, and gave him everything he needed.\n"
              "And Jesus said, if a grumpy neighbor does that... how much more will your Father in heaven? And you never wake him up. He doesn't sleep.\n"
              "So ask. Keep looking. Keep knocking.\n"
              "What did you stop asking for?"),
        beats=["It's midnight. And somebody", "Jesus told this one.", "So he ran to", "\"Go away! The door", "So he knocked again.", "\"I'm not getting up!\"", "So he knocked again.", "\"All right! All right!\"", "And Jesus said, if", "So ask. Keep looking.", "What did you stop"],
        marks={"bang": "is banging", "wants": "He wants", "visit": "A man got", "nothing": "And he had", "crumb": "Not even", "hey": "Hey!", "can": "Can I", "locked": "The door is", "kids": "And the kids", "again2": "And again. And again.", "gotup": "And he got", "gave": "and gave him", "grumpy": "if a grumpy", "much": "how much", "wake": "And you never", "sleep": "He doesn't", "looking": "Keep looking", "knocking": "Keep knocking", "stop": "stop asking"},
        hold=3.6),
    music=dict(sad="0", resolve="b7"),
    endcard_at="b10-0.1",
    push=False, hands=False,
    mood=[("0", "night", 0.04), ("b1-0.10", "story", 0.04), ("m:visit-0.12", "dusk", 0.04), ("b2-0.10", "night", 0.04), ("b8-0.10", "story", 0.04), ("m:much-0.12", "night", 0.04), ("b9-0.10", "firstlight", 0.04), ("m:looking-0.12", "dusk", 0.04), ("m:knocking-0.12", "story", 0.04), ("b10-0.10", "story", 0.04)],
    labels=[("m:can-0.05", "b3-0.15", "3 LOAVES?")],
    clip_ok=[(n, "*") for n in THINGS + ("house", "door", "bed", "pil", "pil2", "house2", "tb", "lane", "h1", "h2", "olvA", "starsk")] + [("nei", "boy"), ("nei", "girl"), ("boy", "girl")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.9, 0.9), (3.6, 3.0, 0.9)], sun=None, clouds=[], clear=[(-2.8, 2.8, -3.0, 3.0)]),
    cast=dict(
        man=dict(preset="man4", robe=(0.60, 0.36, 0.26), brows=True, sash=(0.86, 0.66, 0.28), s=0.0), nei=dict(preset="man4", robe=(0.86, 0.80, 0.66), hair=(0.34, 0.30, 0.27), beard=True, brows=True, s=0.0), boy=dict(preset="boy", s=0.0), girl=dict(preset="girl", s=0.0),
        vis=dict(preset="man1", robe=(0.30, 0.44, 0.50), s=0.0), jesus=dict(preset="jesus", s=0.0), k1=dict(preset="man2", s=0.0), k2=dict(preset="woman3", s=0.0), kid=dict(preset="boy", robe=(0.36, 0.52, 0.56), brows=True, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        house=dict(kind="openhouse", x=HX, y=HY, vis=0.0, args=dict(w=3.3, d=2.15, h=1.78, hole=False, jamb=0.50)), door=dict(kind="doorleaf", x=DX, y=0.745, rz=SHUT, vis=0.0, args=dict(w=0.76, h=1.56)), bed=dict(kind="lowbed", vis=0.0, args=dict(L=1.92, w=1.00, h=0.20)), pil=dict(kind="pillow", vis=0.0), pil2=dict(kind="pillow", vis=0.0),
        house2=dict(kind="openhouse", x=0.0, y=0.70, vis=0.0, args=dict(w=3.1, d=2.2, h=1.80, hole=False)), tb=dict(kind="stool", x=0.0, y=-0.32, vis=0.0), lane=dict(kind="lane", vis=0.0, args=dict(w=1.6)), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), olvA=dict(kind="olive", vis=0.0), starsk=dict(kind="stars", vis=0.0),
        nl=dict(kind="glow", x=-0.60, y=-0.9, z=1.35, vis=0.0, args=dict(power=14.0, r=0.01, count=0, size=0.5)), ol=dict(kind="glow", x=1.5, y=-1.5, z=1.9, vis=0.0, args=dict(power=44.0, r=0.01, count=0, size=0.7)),
        empty=dict(kind="basket", vis=0.0, args=dict(loaves=0, fish=0)), full=dict(kind="basket", vis=0.0, args=dict(loaves=7, fish=0)), **{f"l{i}": dict(kind="loaf", vis=0.0) for i in (1, 2, 3)}, lampn=dict(kind="torch", vis=0.0, args=dict(power=7.0)), staff=dict(kind="staff", vis=0.0), blan=dict(kind="pillow", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), beam=dict(kind="glow", vis=0.0, args=dict(power=95.0, r=0.01, count=0, size=0.8)), table=dict(kind="stool", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=9.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # midnight, and somebody is banging on the door
        *place("0", "house", "man", "nei", "boy", "girl"), *house("0"), *asleep("0"), *outside("0"), *knock("0.15", 3), *knock("m:bang-0.05", 5, 0.15), ("m:bang+0.05", "nei", dict(eyes=0.0, head=(0.0, 0.25, 0)), 0.12), ("m:bang+0.2", "boy", dict(eyes=0.0), 0.10), ("m:bang+0.25", "girl", dict(eyes=0.0), 0.10), *[(f"m:bang+{0.0 + 0.15 * i:.2f}", "door", dict(rz=SHUT - (0.035 if i % 2 == 0 else 0.0)), 0.10) for i in range(10)],
        ("m:wants-0.05", "man", dict(face=0.10, arms=(-1.2, 0.45), head=(0, 0.1, 0)), 0.3),
        # Jesus tells it; the visit
        *place("b1-0.10", "day", "jesus", "k1", "k2"), *thing("b1-0.10", "olvA", -1.15, 2.3, 0.0, 1.4), *who("b1-0.10", "jesus", 0.0, -0.05, 0.0, joy=0.7, arms=(-0.6, 0.3)), *who("b1-0.10", "k1", -0.60, -0.62, PI - 0.60, **dict(kneel=0.8)), *who("b1-0.10", "k2", 0.60, -0.62, PI + 0.60, **dict(kneel=0.8)), ("b1+0.3", "jesus", dict(armR=(-1.3, 0.5)), 0.35),
        *place("m:visit-0.12", "home", "man", "vis", things=("staff",)), *who("m:visit-0.12", "man", -0.42, -0.25, PI2 - 0.55), *who("m:visit-0.12", "vis", 1.35, -0.32, -PI2 + 0.5, joy=0.9), *held("m:visit-0.12", "staff", "vis.R", 0.0, -0.02, 0.0, 0.95), *thing("m:visit-0.12", "tb", vis=0.0, x=0.0, y=0.0), ("m:visit-0.10", "vis", dict(x=0.50), 1.0), ("m:visit+0.8", "vis", dict(arms=(-1.3, 0.75)), 0.3), ("m:visit+0.9", "man", dict(arms=(-1.9, -0.45), head=(-0.05, 0, 0)), 0.25), *hop("m:visit+0.9", "man", 1, 0.07, 0.12), ("m:visit+1.7", "man", dict(arms=(-1.2, 0.55), joy=0.8, head=(0, 0, 0)), 0.35),
        *place("m:nothing-0.12", "home", "man", things=("empty",)), *who("m:nothing-0.12", "man", 0.0, -0.30, 0.0, sad=0.8, arms=(-1.05, -0.12), head=(0.35, 0, 0)), *thing("m:nothing-0.12", "tb", vis=0.0, x=0.0, y=0.0), *thing("m:nothing-0.12", "empty", 0.0, -0.36, 0.0, 1.25, 0.58, hold="man.robe"), ("m:nothing+0.9", "man", dict(head=(0.0, 0, 0)), 0.3), ("m:crumb-0.15", "empty", dict(ry=2.75, z=0.80, x=0.47, y=-0.42), 0.35), *[(f"m:crumb+{0.25 + 0.12 * i:.2f}", "empty", dict(z=0.85 if i % 2 == 0 else 0.78), 0.11) for i in range(6)], ("m:crumb-0.10", "man", dict(head=(0.05, 0.0, 0.45), armL=(-0.5, 0.1), armR=(-1.55, 0.55)), 0.30),
        # to the neighbour
        *place("b2-0.10", "night", "man", things=("lampn",)), *thing("b2-0.10", "lane", 0.0, 1.2), *thing("b2-0.10", "h1", -1.35, 1.7, 0.25, 1.15), *thing("b2-0.10", "h2", 1.35, 2.0, -0.25, 1.15), *thing("b2-0.10", "starsk", 0.0, 4.3), ("b2-0.10", "nl", dict(vis=1.0, lit=1.6), 0.04), *who("b2-0.10", "man", 0.05, 2.1, 0.0, armL=(-2.1, 0.3), armR=(-0.8, 0.2), lean=-0.14), *held("b2-0.10", "lampn", "man.L", 0.0, 0.0, 0.05, 0.9), ("b2-0.05", "man", dict(y=-0.35), 2.2), *[(f"b2+{-0.03 + 0.17 * i:.2f}", "man", dict(z=0.10 if i % 2 == 0 else 0.0), 0.16) for i in range(12)],
        *place("m:hey-0.12", "house", "man", "nei", "boy", "girl"), *house("m:hey-0.12"), *asleep("m:hey-0.12"), *outside("m:hey-0.12"), *knock("m:hey-0.10", 3, 0.13), ("m:hey+0.55", "man", dict(armL=(-1.9, -0.35)), 0.3), ("m:can+0.4", "man", dict(armL=(-2.3, 0.35)), 0.3),
        # go away!
        *place("b3-0.10", "house", "nei", "boy", "girl"), *house("b3-0.10", 0.0, 0.8), *asleep("b3-0.10", "nei"), *who("b3-0.10", "nei", CX, 1.12, 0.35, arms=(-0.5, 0.1), sad=0.3, **UP), ("b3-0.02", "nei", dict(armL=(-2.2, 0.6), armR=(-0.8, 0.3)), 0.18), *hop("b3+0.0", "nei", 2, 0.05, 0.12, z=0.30), ("m:locked-0.1", "nei", dict(armL=(-1.3, 0.95), face=0.6), 0.25), *shake("m:locked+0.3", "nei", 5, 0.25, 0.12),
        ("m:kids-0.05", "nei", dict(arms=(-1.1, 0.70), face=0.1, head=(0.30, 0, 0)), 0.3), ("m:kids+0.1", "boy", dict(eyes=0.0, head=(0.0, 0.3, 0)), 0.15), ("m:kids+0.25", "girl", dict(eyes=0.0, head=(0.0, 0.3, 0)), 0.15),
        # again
        *place("b4-0.10", "house", "man", "nei", "boy", "girl"), *house("b4-0.10"), *asleep("b4-0.10"), *outside("b4-0.10"), *knock("b4-0.05", 4, 0.17), ("b4+0.5", "nei", dict(eyes=0.0), 0.10),
        # not getting up
        *place("b5-0.10", "house", "nei", "boy", "girl", things=("blan",)), *house("b5-0.10", 0.0, 0.8), *asleep("b5-0.10", "nei"), *who("b5-0.10", "nei", CX, 1.12, 0.10, arms=(-2.25, 0.35), sad=0.5, head=(0.05, 0, 0), **UP), *thing("b5-0.10", "blan", 0.0, 0.0, 0.0, 1.35, 0.985, hold="nei.robe", vis=0.0, sz=2.2), *shake("b5-0.05", "nei", 5, 0.30, 0.11), ("b5+0.95", "blan", dict(vis=1.0), 0.04), ("b5+0.8", "nei", dict(eyes=1.0, arms=(-2.55, 0.10), head=(0.15, 0, 0)), 0.25),
        # and again, and again, and again
        *place("b6-0.10", "house", "man", "nei", "boy", "girl"), *house("b6-0.10"), *asleep("b6-0.10"), *outside("b6-0.10"), *knock("b6-0.05", 5, 0.16),
        *place("m:again2-0.12", "house", "man"), *house("m:again2-0.12"), *outside("m:again2-0.12", joy=0.5), *knock("m:again2-0.10", 5, 0.12),
        *place("m:again2+1.25", "house", "nei", "boy", "girl"), *house("m:again2+1.25", 0.0, 0.8), *asleep("m:again2+1.25", "nei", "boy", "girl"), *who("m:again2+1.25", "nei", CX, 1.12, 0.10, arms=(-2.0, -0.45), sad=1.0, head=(0.05, 0, 0), **UP), *who("m:again2+1.25", "boy", CX - 0.50, 0.66, 0.45, s=0.80, kneel=0.6, z=0.16, arms=(-2.1, 0.10)), *who("m:again2+1.25", "girl", CX + 0.50, 0.66, -0.35, s=0.76, kneel=0.6, z=0.16, arms=(-2.1, 0.10)), *[(f"m:again2+{1.3 + 0.13 * i:.2f}", n, dict(z=(0.30 if n == "nei" else 0.16) + (0.035 if i % 2 == 0 else 0.0)), 0.12) for i in range(8) for n in ("nei", "boy", "girl")],
        # all right! all right!
        ("b7-0.02", "nei", dict(arms=(-2.5, 0.60), z=0.27, kneel=0.05, head=(0, 0, 0)), 0.18), ("m:gotup-0.4", "nei", dict(arms=(-1.1, 0.6)), 0.25),
        *place("m:gotup-0.05", "house", "nei", "man"), *house("m:gotup-0.05"), *who("m:gotup-0.05", "nei", -0.45, 0.05, PI2 - 0.2), *outside("m:gotup-0.05"), ("m:gotup+0.0", "nei", dict(x=0.02), 0.7), ("m:gotup+0.55", "door", dict(rz=OPEN), 0.45),
        *place("m:gave-0.12", "house", "nei", "man", things=("full", "l1", "l2")), *house("m:gave-0.12", 1.0, 0.8), *who("m:gave-0.12", "nei", 0.36, -0.42, PI2 - 0.55, armL=(-1.15, 0.0), armR=(-1.15, 0.0), joy=0.3), *who("m:gave-0.12", "man", 1.22, -0.42, -PI2 + 0.55, joy=1.0, arms=(-1.0, 0.0)), *thing("m:gave-0.12", "full", 0.0, -0.40, 0.0, 1.35, 0.55, hold="nei.robe"), *thing("m:gave-0.12", "l1", vis=0.0, x=0.0, y=0.0), ("m:gave+0.55", "full", dict(hold="man.robe"), 0.04), ("m:gave+0.60", "nei", dict(arms=(-1.1, 0.6)), 0.3), *hop("m:gave+0.7", "man", 4, 0.08, 0.14),
        # how much more
        *place("b8-0.10", "day", "jesus", "k1", "k2"), *thing("b8-0.10", "olvA", -1.15, 2.3, 0.0, 1.4), *who("b8-0.10", "jesus", 0.0, -0.05, 0.0, joy=0.5, arms=(-0.6, 0.3)), *who("b8-0.10", "k1", -0.60, -0.62, PI - 0.60, kneel=0.8), *who("b8-0.10", "k2", 0.60, -0.62, PI + 0.60, kneel=0.8), ("m:grumpy+0.2", "jesus", dict(armL=(-1.2, 0.55), head=(0, 0.1, 0)), 0.35), ("m:grumpy+1.5", "jesus", dict(armR=(-1.2, 0.55), head=(0, 0, 0)), 0.35),
        *place("m:much-0.12", "out", "kid", things=("beam", "gleam")), *thing("m:much-0.12", "starsk", 0.0, 4.3), *who("m:much-0.12", "kid", 0.0, -0.10, 0.25, s=1.0, kneel=0.7, arms=(-1.35, -0.42), head=(-0.35, 0, 0)), *thing("m:much-0.12", "beam", 0.10, -1.3, 0.0, 1.0, 2.3, lit=0.4), ("m:much+0.2", "beam", dict(lit=1.5), 1.6), *thing("m:much-0.12", "gleam", 0.0, 0.1, 0.0, 1.5, 2.2, lit=0.3), ("m:much+0.2", "gleam", dict(lit=1.2), 1.6), ("m:wake+0.2", "kid", dict(joy=1.0), 0.5), ("m:sleep+0.1", "kid", dict(arms=(-0.6, 0.2), eyes=1.0, head=(-0.1, 0.2, 0)), 0.5),
        # ask, look, knock
        *place("b9-0.10", "day", "kid"), *thing("b9-0.10", "olvA", 0.8, 1.8, 0.0, 1.3), *who("b9-0.10", "kid", 0.0, -0.40, 0.0, s=1.0, joy=0.8, armR=(-2.6, 0.30)), *hop("b9+0.1", "kid", 2, 0.07, 0.13),
        *place("m:looking-0.12", "day", "kid", things=("lampn",)), *thing("m:looking-0.12", "olvA", -0.7, 1.4, 0.0, 1.3), *who("m:looking-0.12", "kid", -0.25, -0.35, PI2 - 0.45, s=1.0, armL=(-1.05, 0.65), lean=-0.10, head=(0.15, 0, 0)), *held("m:looking-0.12", "lampn", "kid.L", 0.0, 0.0, 0.05, 0.75), ("m:looking+0.0", "kid", dict(x=0.15), 1.2), ("m:looking+0.4", "kid", dict(head=(0.15, 0, -0.45)), 0.3), ("m:looking+0.8", "kid", dict(head=(0.15, 0, 0.6)), 0.3),
        *place("m:knocking-0.12", "house", "kid"), *house("m:knocking-0.12", 0.0, 1.0), *thing("m:knocking-0.12", "starsk", vis=0.0, x=0.0, y=0.0), *who("m:knocking-0.12", "kid", OUT, DY - 0.05, -PI2 + 0.15, s=1.0, joy=0.8, armR=(-1.1, 0.02)), *[(f"m:knocking+{-0.05 + 0.13 * i:.2f}", "kid", dict(armR=(-1.70 if i % 2 == 0 else -1.25, 0.02)), 0.12) for i in range(9)],
        # what did you stop asking for?
        *place("b10-0.10", "day", "pip", things=("l1", "l2", "l3")), *thing("b10-0.10", "olvA", -0.8, 1.6, 0.0, 1.3), *thing("b10-0.10", "l1", -0.46, -0.48, 0.2, 1.5, 0.05), *thing("b10-0.10", "l2", -0.18, -0.56, -0.2, 1.5, 0.05), *thing("b10-0.10", "l3", -0.32, -0.50, 0.5, 1.5, 0.19), *pip("b10-0.10", 0.36, -0.45, -0.55, s=0.72), ("m:stop-0.1", "pip", dict(face=0.05, look=0.2), 0.4), *hop("m:stop+0.7", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.10, 0.2, 0.84), -90, 6, 6.2, 45, 0.10),
        ("m:visit-0.12", (0.0, -0.2, 0.82), -90, 6, 4.4, 45, 0.08),
        ("m:nothing-0.12", (0.05, -0.1, 0.84), -90, 5, 4.3, 45, 0.08),
        ("b2-0.10", (0.0, -0.3, 0.86), -90, 4, 3.2, 45, 0.10),
        ("m:hey-0.12", (0.0, 0.2, 0.84), -90, 6, 4.5, 45, 0.08),
        ("b3-0.10", (0.10, 0.2, 0.84), -90, 6, 6.2, 45, 0.10),
        ("b4-0.10", (CX, 0.6, 0.90), -90, 7, 4.3, 45, 0.12),
        ("b5-0.10", (0.92, 0.2, 0.90), -90, 5, 3.9, 45, 0.06),
        ("b6-0.10", (CX, 0.6, 0.98), -90, 6, 3.6, 45, 0.08),
        ("m:again2-0.12", (0.10, 0.2, 0.84), -90, 6, 6.0, 45, 0.05),
        ("m:again2+1.25", (0.90, 0.2, 0.90), -90, 5, 3.8, 45, 0.06),
        ("m:gotup-0.05", (CX, 0.6, 0.98), -90, 7, 4.3, 45, 0.10),
        ("m:gave-0.12", (0.34, 0.2, 0.84), -90, 6, 5.2, 45, 0.06),
        ("b8-0.10", (0.78, -0.1, 0.82), -90, 5, 4.2, 45, 0.08),
        ("m:much-0.12", (0.0, -0.2, 0.82), -90, 6, 4.4, 45, 0.10),
        ("b9-0.10", (0.0, 0.0, 0.88), -90, 3, 3.7, 45, 0.14),
        ("m:looking-0.12", (0.0, -0.3, 0.68), -90, 5, 3.3, 45, 0.06),
        ("m:knocking-0.12", (0.0, -0.2, 0.70), -90, 5, 3.6, 45, 0.06),
        ("b10-0.10", (0.95, 0.2, 0.74), -90, 5, 3.6, 45, 0.06),
        (None, (0.0, -0.4, 0.48), -90, 8, 3.4, 45, 0.08),
    ],
    sfx=[("0.15", "knock.wav", 0.12), ("m:bang-0.05", "knock.wav", 0.14), ("m:visit+0.85", "boing.wav", 0.05), ("m:crumb-0.1", "zip-up.wav", 0.05), ("m:hey-0.12", "knock.wav", 0.10), ("b3-0.02", "stomp.wav", 0.07), ("b4-0.10", "knock.wav", 0.12), ("b5+0.9", "puff.wav", 0.08), ("b6-0.05", "knock.wav", 0.12), ("m:again2-0.10", "knock.wav", 0.13), ("m:again2+1.25", "knock.wav", 0.13), ("m:gotup+0.55", "squeak.wav", 0.07), ("m:gave+0.6", "sparkle.wav", 0.11), ("m:much+0.2", "sparkle.wav", 0.07), ("m:knocking-0.05", "knock.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

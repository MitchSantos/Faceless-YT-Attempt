"""Little Lamb Stories EP55: one hour, same pay (Matthew 20:1-16). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(town=("wall", "sign"), vines=("v1", "v2", "v3", "v4"), out=())
WHO = ("farmer", "a1", "a2", "n1", "n2", "t1", "l1", "l2", "l3", "jesus", "k1", "k2", "kid", "pip")
THINGS = ("coin", "coin2", "c1", "c2", "c3", "basket", "bask2", "purse", "sunb", "bread", "burst", "staff")
place = places(SETS, WHO, THINGS)


def town(t):
    return thing(t, "wall", 0.0, 1.45) + thing(t, "sign", -1.02, 0.42, 0.10, 1.0)


def vines(t):
    return thing(t, "v1", -0.95, 1.30, 0.05) + thing(t, "v2", 0.95, 1.30, -0.05) + thing(t, "v3", -0.62, 2.25, 0.0, 1.05) + thing(t, "v4", 1.20, 2.25, 0.0, 1.05)


def paid(t, n, who_, side="R", **ch):
    """A silver coin standing on somebody's open hand."""
    return held(t, n, f"{who_}.{side}", 0.0, -0.045, 0.085, 1.0, **ch)


PALM = (-1.45, 0.15)                         # an open hand, held out
EP = dict(
    slug="vineyard", title="ONE HOUR, SAME PAY", ref="Matthew 20",
    verse=["\u201cSo the last shall be first,", "and the first last\u2026\u201d"],
    verse_ref="MATTHEW 20:16 (KJV)",
    vo=dict(
        text=("They worked one hour. And they got paid for the whole day.\n"
              "Jesus told this story. Early in the morning, a farmer went to town to hire workers. \"One silver coin for the day.\" Deal!\n"
              "He hired more at nine. And at noon. And at three.\n"
              "And at five o'clock, some men were still standing there. \"Why aren't you working?\" \"Because nobody picked us.\" \"Then come with me.\"\n"
              "An hour later, it was time to get paid. And the last men got... a whole coin!\n"
              "So the first men thought, \"Then we'll get more!\" And they got... one coin.\n"
              "They were so mad! \"We worked all day in the hot sun! That's not fair!\"\n"
              "But the farmer said, \"Friend, I gave you what I promised. Are you mad... because I was kind?\"\n"
              "So was it fair? Tell me. And would you feel the same... if you were the one nobody picked?"),
        beats=["They worked", "Jesus told", "He hired", "And at five", "An hour", "So the first", "They were", "But the farmer", "So was"],
        marks={"paid": "And they got paid", "early": "Early in", "hire": "to hire", "onecoin": "One silver", "deal": "Deal!", "nine": "at nine", "noon": "And at noon", "three": "And at three", "some": "some men", "why": "Why aren't", "because": "Because nobody", "then": "Then come", "time": "it was time", "last": "And the last", "whole": "a whole coin", "more": "Then we'll", "got": "And they got...", "one": "one coin.", "worked": "We worked", "hot": "the hot", "fair": "That's not", "friend": "Friend", "mad": "Are you mad", "kind": "I was kind", "tell": "Tell me", "would": "And would", "picked": "the one nobody"},
        hold=3.6),
    music=dict(sad="b6", resolve="m:kind"),
    endcard_at="b8-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b1-0.10", "story", 0.04), ("m:early-0.12", "firstlight", 0.04), ("m:nine-0.45", "morning", 0.04), ("m:noon-0.12", "story", 0.04), ("m:three-0.12", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("m:worked-0.25", "story", 0.04), ("m:fair-0.12", "dusk", 0.04), ("m:friend-0.25", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    tags=[("0.15", "b1-0.15", "a1", "12 HOURS", 62), ("0.05", "b1-0.15", "l1", "1 HOUR", 62), ("m:because+0.05", "m:then-0.35", "l2", "NOBODY PICKED US", 54)],
    labels=[("m:nine-0.35", "m:noon-0.17", "9 AM"), ("m:noon-0.07", "m:three-0.17", "NOON"), ("m:three-0.07", "b3-0.15", "3 PM"), ("b3-0.03", "m:why-0.45", "5 PM"), ("m:last-0.05", "m:whole-0.1", "1 HOUR OF WORK"), ("m:got-0.05", "m:one-0.1", "12 HOURS OF WORK")],
    clip_ok=[(n, "*") for n in THINGS + ("wall", "sign", "v1", "v2", "v3", "v4")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.6, 0.9), (3.6, 2.7, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 2.8)]),
    cast=dict(
        farmer=dict(preset="elder", robe=(0.34, 0.46, 0.28), cloth=(0.92, 0.84, 0.64), sash=(0.62, 0.30, 0.16), beard_col=(0.62, 0.56, 0.50), s=0.0),
        a1=dict(preset="man3", robe=(0.60, 0.32, 0.22), brows=True, s=0.0), a2=dict(preset="man4", robe=(0.50, 0.44, 0.30), brows=True, s=0.0), n1=dict(preset="man2", s=0.0), n2=dict(preset="man1", s=0.0), t1=dict(preset="man4", robe=(0.44, 0.34, 0.50), beard=False, s=0.0),
        l1=dict(preset="man2", robe=(0.28, 0.42, 0.56), cloth=(0.86, 0.78, 0.62), brows=True, s=0.0), l2=dict(preset="elder", robe=(0.56, 0.50, 0.42), cloth=(0.70, 0.62, 0.50), sash=(0.36, 0.26, 0.18), s=0.0), l3=dict(preset="man4", robe=(0.40, 0.50, 0.44), beard=False, brows=True, h=0.72, s=0.0),
        jesus=dict(preset="jesus", s=0.0), k1=dict(preset="woman2", s=0.0), k2=dict(preset="man1", robe=(0.58, 0.40, 0.30), s=0.0), kid=dict(preset="girl", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        wall=dict(kind="gate", x=0.0, y=1.45, vis=0.0), sign=dict(kind="signpost", vis=0.0, args=dict(text="WORK\nWANTED", size=0.105, col=(0.96, 0.90, 0.74))),
        v1=dict(kind="vine", vis=0.0), v2=dict(kind="vine", vis=0.0), v3=dict(kind="vine", vis=0.0), v4=dict(kind="vine", vis=0.0),
        **{n: dict(kind="stater", vis=0.0, args=dict(r=0.072)) for n in ("coin", "coin2", "c1", "c2", "c3")},
        basket=dict(kind="grapebasket", vis=0.0), bask2=dict(kind="grapebasket", vis=0.0), purse=dict(kind="purse", vis=0.0), sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.26)), bread=dict(kind="loaf", vis=0.0), staff=dict(kind="staff", vis=0.0),
        burst=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.5, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=12.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # one hour, twelve hours, the same coin
        *place("0", "vines", "a1", "l1", things=("coin", "coin2")), *vines("0"), *who("0", "a1", -0.44, -0.30, 0.25, sad=0.8, lean=-0.14, arms=(-0.4, 0.1), head=(0.2, 0, 0)), *who("0", "l1", 0.44, -0.30, -0.15, joy=0.9), *thing("0", "coin", vis=0.0, x=0.0, y=0.0), *thing("0", "coin2", vis=0.0, x=0.0, y=0.0), ("0.4", "a1", dict(armL=(-2.1, -0.45)), 0.3), ("0.9", "a1", dict(armL=(-0.4, 0.1)), 0.3),
        ("m:paid-0.30", "a1", dict(armL=PALM, head=(0, 0, 0)), 0.3), ("m:paid-0.25", "l1", dict(armR=PALM), 0.3), *paid("m:paid+0.0", "coin", "a1", "L", rz=0.0), *paid("m:paid+0.0", "coin2", "l1", "R"), ("m:paid+0.02", "coin", dict(s=1.3), 0.15), ("m:paid+0.02", "coin2", dict(s=1.3), 0.15), ("m:paid+0.6", "a1", dict(head=(0.1, 0, 0.7), face=0.55), 0.35), *hop("m:paid+0.3", "l1", 4, 0.08, 0.15),
        # Jesus tells it
        *place("b1-0.10", "out", "jesus", "k1", "k2", "kid"), *who("b1-0.10", "jesus", 0.0, 0.05, 0.0, joy=0.6, arms=(-0.6, 0.35)), *who("b1-0.10", "k1", -0.78, -0.55, PI - 0.75, kneel=0.8), *who("b1-0.10", "k2", 0.80, -0.55, PI + 0.75, kneel=0.8), *who("b1-0.10", "kid", -0.24, -0.92, PI - 0.2, kneel=0.6), ("b1+0.3", "jesus", dict(armR=(-1.3, 0.55)), 0.4), ("b1+1.1", "jesus", dict(armL=(-1.3, 0.55), armR=(-0.6, 0.35)), 0.4),
        # early, the first ones
        *place("m:early-0.12", "town", "a1", "a2", "n1", "n2", "farmer"), *town("m:early-0.12"), *who("m:early-0.12", "a1", -0.42, -0.12, 0.35), *who("m:early-0.12", "a2", 0.24, -0.02, 0.35), *who("m:early-0.12", "n1", -0.66, 0.72, 0.4), *who("m:early-0.12", "n2", 0.02, 0.78, 0.3), *who("m:early-0.12", "farmer", 1.75, -0.35, -PI2 + 0.2, joy=0.6), ("m:early-0.10", "farmer", dict(x=0.95), 1.9), ("m:hire-0.6", "farmer", dict(armR=(-1.5, 0.35)), 0.35),
        *each_of(("a1", "a2", "n1", "n2"), lambda i, n: [(f"m:hire+{0.05 + 0.12 * i:.2f}", n, dict(armR=(-2.6, 0.30), joy=0.6), 0.25)]),
        *place("m:onecoin-0.25", "town", "farmer", "a1", things=("coin",)), *town("m:onecoin-0.25"), *who("m:onecoin-0.25", "farmer", 0.42, -0.38, -PI2 + 0.75, joy=0.6, armR=(-1.45, 0.20)), *paid("m:onecoin-0.25", "coin", "farmer", "R"), ("m:onecoin-0.2", "coin", dict(s=1.35), 0.15), *who("m:onecoin-0.25", "a1", -0.42, -0.38, PI2 - 0.75, joy=0.5), *nod("m:onecoin+0.9", "a1", 5, 0.16, 0.14), ("m:deal-0.15", "a1", dict(armL=(-1.5, -0.05), joy=1.0), 0.2), *hop("m:deal", "a1", 3, 0.08, 0.14),
        # nine, noon, three
        *place("m:nine-0.45", "town", "farmer", "n1"), *town("m:nine-0.45"), *who("m:nine-0.45", "farmer", 0.55, -0.35, -PI2 + 0.6, joy=0.5, armR=(-1.2, 0.2)), *who("m:nine-0.45", "n1", -0.40, -0.30, PI2 - 0.6), ("m:nine+0.1", "farmer", dict(armR=(-2.3, 0.3), face=PI2 - 0.4), 0.35), *hop("m:nine+0.15", "n1", 3, 0.08, 0.14), ("m:nine+0.2", "n1", dict(x=0.05), 0.8),
        *place("m:noon-0.12", "town", "farmer", "n2"), *town("m:noon-0.12"), *who("m:noon-0.12", "farmer", 0.55, -0.35, -PI2 + 0.6, joy=0.5, armR=(-1.2, 0.2)), *who("m:noon-0.12", "n2", -0.40, -0.30, PI2 - 0.6), ("m:noon+0.3", "farmer", dict(armR=(-2.3, 0.3), face=PI2 - 0.4), 0.3), *hop("m:noon+0.35", "n2", 3, 0.08, 0.14), ("m:noon+0.4", "n2", dict(x=0.05), 0.8),
        *place("m:three-0.12", "town", "farmer", "t1"), *town("m:three-0.12"), *who("m:three-0.12", "farmer", 0.55, -0.35, -PI2 + 0.6, joy=0.5, armR=(-1.2, 0.2)), *who("m:three-0.12", "t1", -0.40, -0.30, PI2 - 0.6), ("m:three+0.3", "farmer", dict(armR=(-2.3, 0.3), face=PI2 - 0.4), 0.3), *hop("m:three+0.35", "t1", 3, 0.08, 0.14), ("m:three+0.4", "t1", dict(x=0.05), 0.8),
        # five o'clock
        *place("b3-0.10", "town", "l1", "l2", "l3", things=("staff",)), *town("b3-0.10"), *who("b3-0.10", "l1", 0.10, 0.02, 0.10, sad=0.8, head=(0.25, 0, 0)), *who("b3-0.10", "l2", -0.55, 0.05, 0.25, sad=0.8, head=(0.2, 0, 0)), *held("b3-0.10", "staff", "l2.R", 0.0, -0.02, 0.0, 0.92), *who("b3-0.10", "l3", 0.72, 0.0, -0.20, sad=0.9, head=(0.25, 0, 0)), ("m:some+0.2", "l1", dict(head=(0.0, 0, 0.6)), 0.4), ("m:some+0.9", "l3", dict(lean=-0.05, head=(0.35, 0, 0)), 0.4), ("m:some+1.2", "l1", dict(head=(0.25, 0, 0)), 0.4),
        *place("m:why-0.40", "town", "farmer", "l1"), *town("m:why-0.40"), *who("m:why-0.40", "farmer", 0.48, -0.38, -PI2 + 0.55, arms=(-0.6, 0.45), head=(0, 0.10, 0)), *who("m:why-0.40", "l1", -0.46, -0.36, PI2 - 0.55, sad=0.8, head=(0.12, 0, 0)), ("m:why+0.2", "farmer", dict(arms=(-1.0, 0.65)), 0.3),
        *place("m:because-0.20", "town", "l1", "l2", "l3", things=("staff",)), *town("m:because-0.20"), *who("m:because-0.20", "l1", -0.56, -0.05, 0.15, sad=1.0), *who("m:because-0.20", "l2", 0.02, -0.18, 0.0, sad=1.0, head=(0.05, 0, 0)), *held("m:because-0.20", "staff", "l2.R", 0.0, -0.02, 0.0, 0.92), *who("m:because-0.20", "l3", 0.60, -0.05, -0.15, sad=1.0), ("m:because+0.5", "l2", dict(head=(0.35, 0, 0), eyes=1.0), 0.5), ("m:because+0.8", "l3", dict(head=(0.30, 0, 0)), 0.4),
        *place("m:then-0.30", "town", "farmer", "l1", "l2", "l3", things=("staff",)), *town("m:then-0.30"), *who("m:then-0.30", "farmer", 0.72, -0.40, -PI2 + 0.5, joy=0.9, armR=(-1.2, 0.35)), ("m:then+0.0", "farmer", dict(armR=(-2.3, 0.45)), 0.3), ("m:then+0.7", "farmer", dict(armR=(-1.3, 0.55)), 0.3), *who("m:then-0.30", "l1", 0.02, -0.20, PI2 - 0.5, sad=0.3), *who("m:then-0.30", "l2", -0.62, -0.10, PI2 - 0.5, sad=0.3), *held("m:then-0.30", "staff", "l2.R", 0.0, -0.02, 0.0, 0.92), *who("m:then-0.30", "l3", -0.24, 0.55, PI2 - 0.5, sad=0.3), *[(f"m:then+{0.5 + 0.1 * i:.1f}", n, dict(joy=1.0, sad=0.0), 0.2) for i, n in enumerate(("l1", "l3", "l2"))], *hop("m:then+0.6", "l1", 5, 0.09, 0.14), *hop("m:then+0.75", "l3", 5, 0.09, 0.14),
        # an hour later: pay
        *place("b4-0.10", "vines", "farmer", "l1", "l2", "l3", things=("basket", "purse")), *vines("b4-0.10"), *who("b4-0.10", "l1", -0.55, 0.05, 0.35, joy=0.4, arms=(-1.0, -0.12)), *thing("b4-0.10", "basket", 0.0, -0.33, 0.0, 0.8, 0.52, hold="l1.robe"), *who("b4-0.10", "l2", -1.12, 0.45, 0.45), *who("b4-0.10", "l3", 0.10, 0.45, 0.10), *who("b4-0.10", "farmer", 0.72, -0.25, -PI2 + 0.7, joy=0.6), *held("b4-0.10", "purse", "farmer.L", 0.0, -0.05, 0.02, 1.0), ("m:time-0.2", "farmer", dict(armR=(-2.3, 0.4)), 0.3), ("m:time+0.4", "farmer", dict(armR=(-0.6, 0.2)), 0.3),
        *place("m:last-0.15", "vines", "farmer", "l1", things=("purse", "coin")), *vines("m:last-0.15"), *who("m:last-0.15", "farmer", 0.46, -0.38, -PI2 + 0.75, joy=0.7, armR=(-0.6, 0.1), armL=(-0.7, 0.1)), *held("m:last-0.15", "purse", "farmer.L", 0.0, -0.05, 0.02, 1.0), *who("m:last-0.15", "l1", -0.44, -0.38, PI2 - 0.75, armL=PALM), *thing("m:last-0.15", "coin", vis=0.0, x=0.0, y=0.0), ("m:last+0.45", "farmer", dict(armR=(-1.45, 0.0)), 0.35), *paid("m:last+0.85", "coin", "l1", "L"), ("m:last+0.87", "coin", dict(s=1.3), 0.12), ("m:last+1.05", "farmer", dict(armR=(-0.6, 0.1)), 0.35), ("m:last+1.1", "l1", dict(head=(0.25, 0, 0)), 0.3),
        *place("m:whole-0.12", "vines", "l1", things=("coin", "burst")), *vines("m:whole-0.12"), *who("m:whole-0.12", "l1", 0.0, -0.45, 0.0, armL=(-1.9, 0.05), head=(0.0, 0, 0)), *paid("m:whole-0.12", "coin", "l1", "L"), ("m:whole-0.11", "coin", dict(s=1.5), 0.05), *thing("m:whole-0.12", "burst", 0.0, 0.0, 0.0, 1.0, 1.35, lit=0.6), ("m:whole+0.25", "l1", dict(joy=1.0, armR=(-2.5, 0.5)), 0.2), *hop("m:whole+0.3", "l1", 4, 0.10, 0.14),
        # we'll get more
        *place("b5-0.10", "vines", "a1", "a2", things=("c1", "c2", "c3")), *vines("b5-0.10"), *who("b5-0.10", "a1", -0.36, -0.35, 0.45, arms=(-1.1, -0.40)), *who("b5-0.10", "a2", 0.40, -0.30, -0.45), *each_of(("c1", "c2", "c3"), lambda i, n: thing("b5-0.10", n, -0.26 + 0.26 * i, -0.30, 0.0, 0.0, 1.52)), *each_of(("c1", "c2", "c3"), lambda i, n: [(f"m:more+{-0.1 + 0.22 * i:.2f}", n, dict(s=1.9), 0.2)] + [(f"m:more+{0.2 + 0.22 * i + 0.4 * k:.2f}", n, dict(z=1.58 if k % 2 == 0 else 1.52), 0.4) for k in range(4)]), ("m:more-0.2", "a1", dict(joy=1.0, face=0.15, head=(-0.25, 0, 0)), 0.3), ("m:more-0.1", "a2", dict(joy=1.0, face=-0.15, head=(-0.25, 0, 0)), 0.3), *[(f"m:more+{0.0 + 0.16 * i:.2f}", "a1", dict(armL=(-1.15, -0.36) if i % 2 else (-1.0, -0.42), armR=(-1.0, -0.42) if i % 2 else (-1.15, -0.36)), 0.15) for i in range(10)],
        *place("m:got-0.15", "vines", "farmer", "a1", things=("purse", "coin")), *vines("m:got-0.15"), *who("m:got-0.15", "farmer", 0.46, -0.38, -PI2 + 0.75, joy=0.5, armR=(-0.6, 0.1), armL=(-0.7, 0.1)), *held("m:got-0.15", "purse", "farmer.L", 0.0, -0.05, 0.02, 1.0), *who("m:got-0.15", "a1", -0.44, -0.38, PI2 - 0.75, joy=1.0, armL=PALM), *thing("m:got-0.15", "coin", vis=0.0, x=0.0, y=0.0), ("m:got+0.2", "farmer", dict(armR=(-1.45, 0.0)), 0.35), *paid("m:got+0.6", "coin", "a1", "L"), ("m:got+0.62", "coin", dict(s=1.3), 0.12), ("m:got+0.8", "farmer", dict(armR=(-0.6, 0.1)), 0.35), ("m:got+0.8", "a1", dict(head=(0.25, 0, 0), joy=0.4), 0.3),
        *place("m:one-0.12", "vines", "a1", things=("coin",)), *vines("m:one-0.12"), *who("m:one-0.12", "a1", 0.0, -0.45, 0.0, armL=(-1.9, 0.05), head=(0.0, 0, 0.1)), *paid("m:one-0.12", "coin", "a1", "L"), ("m:one-0.11", "coin", dict(s=1.5), 0.05), ("m:one+0.35", "a1", dict(sad=0.9, head=(0.12, 0.12, 0)), 0.25),
        # so mad
        *place("b6-0.10", "vines", "a1", "a2", "n1", "n2"), *vines("b6-0.10"), *who("b6-0.10", "a1", -0.44, -0.42, 0.25, sad=0.6, arms=(-2.3, 0.60)), *who("b6-0.10", "a2", 0.48, -0.40, -0.25, sad=0.6, arms=(-2.3, 0.60)), *who("b6-0.10", "n1", -1.05, 0.35, 0.4, sad=0.5), *who("b6-0.10", "n2", 1.10, 0.35, -0.4, sad=0.5), *hop("b6+0.0", "a1", 5, 0.09, 0.13), *hop("b6+0.1", "a2", 5, 0.09, 0.13),
        *place("m:worked-0.25", "vines", "a1", things=("sunb", "bask2")), *vines("m:worked-0.25"), *thing("m:worked-0.25", "sunb", 0.40, 1.0, 0.0, 1.0, 1.98), *thing("m:worked-0.25", "bask2", 0.62, -0.38, 0.0, 1.0), *who("m:worked-0.25", "a1", -0.10, -0.38, 0.20, sad=0.8, armL=(-0.6, 0.2), armR=(-0.5, 0.2)), ("m:worked+0.1", "a1", dict(armR=(-1.3, 0.85), head=(0, 0, 0.2)), 0.3), ("m:hot-0.15", "a1", dict(armL=(-2.35, 0.55), head=(-0.2, 0, -0.35)), 0.3), ("m:hot+0.6", "a1", dict(armR=(-2.1, -0.45), head=(0.1, 0, 0)), 0.3),
        *place("m:fair-0.12", "vines", "a1", "a2"), *vines("m:fair-0.12"), *who("m:fair-0.12", "a1", -0.32, -0.45, 0.12, sad=0.7, arms=(-1.05, -0.45), head=(0.05, 0, 0)), *who("m:fair-0.12", "a2", 0.36, -0.40, -0.12, sad=0.7, arms=(-1.05, -0.45), head=(0.05, 0, 0)), *shake("m:fair+0.1", "a1", 7, 0.32, 0.12), *shake("m:fair+0.16", "a2", 7, 0.32, 0.12),
        # friend
        *place("b7-0.10", "vines", "farmer", "a1"), *vines("b7-0.10"), *who("b7-0.10", "farmer", 0.45, -0.38, -PI2 + 0.60, joy=0.3), *who("b7-0.10", "a1", -0.45, -0.38, PI2 - 0.60, sad=0.7, arms=(-1.05, -0.45)), ("m:friend-0.1", "farmer", dict(armR=(-1.35, 0.10)), 0.35), ("m:friend+1.3", "farmer", dict(armR=(-0.7, 0.15), armL=(-1.2, 0.45)), 0.35), ("m:friend+1.9", "a1", dict(arms=(0.1, 0.16), head=(0.2, 0, 0)), 0.4),
        *place("m:mad-0.20", "vines", "farmer"), *vines("m:mad-0.20"), *who("m:mad-0.20", "farmer", 0.0, -0.45, -0.20, joy=0.4, arms=(-0.5, 0.35), head=(0.0, 0.10, 0)),
        *place("m:kind-0.45", "town", "l1", "kid", "k1", things=("bread",)), *town("m:kind-0.45"), *who("m:kind-0.45", "l1", -0.30, -0.35, PI2 - 0.55, joy=1.0, armL=(-1.2, 0.0), armR=(-0.5, 0.2)), *held("m:kind-0.45", "bread", "l1.L", 0.02, -0.05, 0.03, 1.25), *who("m:kind-0.45", "kid", 0.32, -0.50, -PI2 + 0.35, joy=1.0, arms=(-2.3, 0.35)), *who("m:kind-0.45", "k1", 0.82, -0.05, -0.75, joy=1.0, arms=(-1.1, -0.40)), *hop("m:kind-0.4", "kid", 6, 0.09, 0.14),
        # was it fair
        *place("b8-0.10", "vines", "pip", things=("coin",)), *vines("b8-0.10"), *pip("b8-0.10", 0.26, -0.45, -0.45, s=0.70), *thing("b8-0.10", "coin", -0.38, -0.62, 0.35, 1.8, 0.13, rx=-0.10), ("b8+0.2", "pip", dict(look=-0.3), 0.3), ("m:tell-0.1", "pip", dict(face=0.10, look=0.3), 0.4), *hop("m:tell+0.1", "pip", 2, 0.05, 0.14), ("m:would+0.3", "pip", dict(face=-0.20), 0.5),
    ],
    shots=[
        ("b1-0.10", (0.0, -0.3, 0.84), -90, 5, 3.8, 45, 0.12),
        ("m:early-0.12", (0.0, -0.2, 0.82), -90, 9, 4.3, 45, 0.08),
        ("m:onecoin-0.25", (0.22, 0.1, 0.82), -90, 6, 4.8, 45, 0.10),
        ("m:nine-0.45", (0.0, -0.35, 0.92), -90, 4, 3.4, 45, 0.10),
        ("m:noon-0.12", (0.06, -0.3, 0.88), -90, 5, 3.9, 45, 0.05),
        ("m:three-0.12", (0.06, -0.3, 0.88), -90, 5, 3.9, 45, 0.05),
        ("b3-0.10", (0.06, -0.3, 0.88), -90, 5, 3.9, 45, 0.05),
        ("m:why-0.40", (0.04, 0.1, 0.80), -90, 5, 4.4, 45, 0.12),
        ("m:because-0.20", (0.0, -0.35, 0.92), -90, 4, 3.5, 45, 0.08),
        ("m:then-0.30", (0.0, -0.1, 0.88), -90, 4, 3.4, 45, 0.10),
        ("b4-0.10", (0.04, -0.1, 0.84), -90, 5, 4.2, 45, 0.08),
        ("m:last-0.15", (0.0, 0.0, 0.80), -90, 6, 4.5, 45, 0.08),
        ("m:whole-0.12", (0.0, -0.4, 0.92), -90, 4, 3.2, 45, 0.10),
        ("b5-0.10", (0.0, -0.4, 1.00), -90, 3, 2.9, 45, 0.10),
        ("m:got-0.15", (0.02, -0.3, 1.02), -90, 3, 3.7, 45, 0.10),
        ("m:one-0.12", (0.0, -0.4, 0.92), -90, 4, 3.2, 45, 0.06),
        ("b6-0.10", (0.0, -0.4, 1.00), -90, 3, 2.9, 45, 0.10),
        ("m:worked-0.25", (0.04, -0.2, 0.88), -90, 4, 4.1, 45, 0.08),
        ("m:fair-0.12", (0.10, -0.2, 1.08), -90, 0, 4.2, 45, 0.08),
        ("b7-0.10", (0.0, -0.4, 0.92), -90, 3, 3.1, 45, 0.10),
        ("m:mad-0.20", (0.0, -0.35, 0.90), -90, 4, 3.4, 45, 0.08),
        ("m:kind-0.45", (0.0, -0.45, 0.96), -90, 3, 2.6, 46, 0.10),
        ("b8-0.10", (0.10, -0.3, 0.80), -90, 5, 3.6, 45, 0.08),
        (None, (0.0, -0.5, 0.44), -90, 9, 3.3, 45, 0.08),
    ],
    sfx=[("m:paid+0.0", "ding.wav", 0.10), ("m:deal-0.02", "clonk.wav", 0.07), ("m:nine-0.3", "clonk.wav", 0.05), ("m:noon-0.05", "clonk.wav", 0.05), ("m:three-0.05", "clonk.wav", 0.05), ("m:last+0.85", "clink.wav", 0.10), ("m:whole+0.25", "sparkle.wav", 0.10), ("m:more-0.1", "clink.wav", 0.08), ("m:more+0.12", "clink.wav", 0.08), ("m:more+0.34", "clink.wav", 0.08), ("m:got+0.6", "clink.wav", 0.10), ("b6+0.0", "stomp.wav", 0.06), ("m:kind-0.4", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

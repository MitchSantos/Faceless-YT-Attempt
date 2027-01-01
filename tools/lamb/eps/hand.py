"""Little Lamb Stories EP106: the hand that didn't work (Mark 3:1-6). Family-friendly: a room full of people, one tense question, one happy hand."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("court",), out=())
WHO = ("jesus", "man", "p1", "p2", "p3", "f1", "f2", "f3", "f4", "pip")
THINGS = ("guests", "benchA", "gleam", "scr")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["man"]["s"] > 0.1:
        u = 1.0 - st.state["gleam"]["look"]                    # 1 dried up ... 0 like the other one
        st.P.shrivel_pose(st, "man", "R", u)


def room(t, guests=False, **ch):
    return thing(t, "court", 0.0, 0.75) + (thing(t, "guests", 0.0, 1.00) if guests else [])


def well(t, v):
    return [(t, "gleam", dict(look=v), 0.04)]


def jesus(t, x, y, face, **ch):
    return who(t, "jesus", x, y, face, **ch)


def man(t, x, y, face, **ch):
    return who(t, "man", x, y, face, **{**dict(armR=(-0.35, 0.10)), **ch})


def watchers(t, y=0.0, face=0.0, x=0.0, s=0.92, **ch):
    """The three who hope for trouble, shoulder to shoulder."""
    return who(t, "p1", x - 0.68, y, face + 0.10, s=s, **ch) + who(t, "p2", x, y - 0.12, face, s=s, **ch) + who(t, "p3", x + 0.68, y, face - 0.10, s=s, **ch)


EP = dict(
    slug="hand", title="THE HAND THAT DIDN'T WORK", ref="Mark 3",
    verse=["\u201cAnd he stretched it out:", "and his hand was restored", "whole as the other.\u201d"],
    verse_ref="MARK 3:5 (KJV)",
    vo=dict(
        text=("They were hoping he'd do something good. So they could get him in trouble.\n"
              "It was the day of rest. And there was a man in the room, with a hand that didn't work. It was all dried up.\n"
              "But they weren't watching the man. They were watching Jesus. Will he heal him? Today? It's against the rules!\n"
              "And Jesus said to the man, \"Stand up. Come here, where everybody can see you.\"\n"
              "Then he asked them, \"What's right, on the day of rest? To do good? Or to do harm?\" And nobody said a word.\n"
              "And he looked at them, one by one. And he was angry. And he was sad, because their hearts were so hard.\n"
              "And he said to the man, \"Stretch out your hand.\"\n"
              "The one thing he couldn't do. And he did it! And it was as good as the other one!\n"
              "What good thing could you do today, that you keep putting off?"),
        beats=["They were hoping he'd", "It was the day", "But they weren't watching", "And Jesus said to", "Then he asked them,", "And he looked at", "And he said to", "The one thing he", "What good thing could"],
        marks={"trouble": "So they could", "man": "And there was a", "hand": "with a hand", "dried": "It was all", "watch": "They were watching", "heal": "Will he heal", "today": "Today?", "rules": "It's against", "stand": "\"Stand up.", "come": "Come here", "right": "\"What's right", "good": "To do good", "harm": "Or to do", "nobody": "And nobody", "one": "one by one", "angry": "And he was angry", "sad": "And he was sad", "stretch": "\"Stretch out", "did": "And he did", "as": "And it was as", "today2": "do today"},
        hold=3.6),
    music=dict(sad="b1", resolve="b6"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:sad-0.12", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("m:did-0.12", "morning", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("court",)],
    touch=[("p1", "p2"), ("p2", "p3")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), man=dict(preset="man4", robe=(0.56, 0.42, 0.26), hair=(0.20, 0.13, 0.08), beard=True, sash=(0.34, 0.24, 0.16), brows=True, s=0.0),
        p1=dict(preset="elder", robe=(0.30, 0.34, 0.50), cloth=(0.90, 0.88, 0.82), brows=True, s=0.0), p2=dict(preset="man1", robe=(0.44, 0.24, 0.32), cloth=(0.88, 0.84, 0.76), brows=True, s=0.0), p3=dict(preset="elder", robe=(0.28, 0.40, 0.36), cloth=(0.92, 0.86, 0.74), brows=True, s=0.0),
        f1=dict(preset="woman1", s=0.0), f2=dict(preset="man3", s=0.0), f3=dict(preset="boy", s=0.0), f4=dict(preset="woman3", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        court=dict(kind="court", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7)), s=0.80, gap=0.52)), benchA=dict(kind="stool", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.5, count=40, size=0.35)), scr=dict(kind="scroll", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # they were hoping he'd do something good
        *place("0", "room", "p1", "p2", "p3"), *room("0"), *well("0", 0.0), *watchers("0", 0.0, sad=-0.7), ("0.7", "p1", dict(face=PI2 - 0.5, head=(0, 0, 0.3)), 0.35), ("0.7", "p3", dict(face=-PI2 + 0.5, head=(0, 0, -0.3)), 0.35), ("1.4", "p2", dict(arms=(-1.2, -0.30), joy=0.7), 0.35), ("m:trouble+0.1", "p1", dict(armL=(-1.9, -0.25)), 0.3), *nod("m:trouble+0.4", "p2", 4),
        # the day of rest; a man with a hand that didn't work
        *place("b1-0.10", "room", "jesus", things=("guests", "scr")), *room("b1-0.10", True), *jesus("b1-0.10", 0.0, 0.0, 0.0, arms=(-1.05, -0.15), joy=0.5), *held("b1-0.10", "scr", "jesus.robe", 0.0, -0.40, 0.86, 1.0),
        *place("m:man-0.12", "room", "man", "f2", "f1", things=("guests",)), *room("m:man-0.12", True), *man("m:man-0.12", 0.0, 0.05, 0.0, sad=0.4), *who("m:man-0.12", "f2", -0.80, 0.38, 0.3), *who("m:man-0.12", "f1", 0.80, 0.38, -0.3), ("m:hand+0.1", "man", dict(head=(0.35, 0, -0.35), armL=(-0.9, -0.45)), 0.4), ("m:dried+0.0", "man", dict(sad=0.9, armR=(-0.75, -0.05)), 0.4), ("m:dried+0.2", "f1", dict(head=(0.2, 0, -0.35), sad=0.5), 0.35),
        # but they weren't watching the man
        *place("b2-0.10", "room", "p1", "p2", "p3", "man"), *room("b2-0.10"), *watchers("b2-0.10", 0.45, s=0.88, sad=-0.5), *man("b2-0.10", 0.05, -0.55, PI, s=0.92, sad=0.0), ("b2+0.9", "p1", dict(head=(0, 0, 0.75)), 0.3), ("b2+1.0", "p2", dict(head=(0, 0, 0.80)), 0.3), ("b2+1.1", "p3", dict(head=(0, 0, 0.75)), 0.3),
        *place("m:watch-0.12", "room", "jesus", "p1", "p2", "p3"), *room("m:watch-0.12"), *jesus("m:watch-0.12", 0.22, 0.45, 0.0), *who("m:watch-0.12", "p1", -0.86, -0.50, PI + 0.25, sad=-0.5), *who("m:watch-0.12", "p2", -0.34, -0.62, PI + 0.12, sad=-0.5), *who("m:watch-0.12", "p3", 0.80, -0.55, PI - 0.15, sad=-0.5), ("m:watch+0.9", "jesus", dict(head=(0, 0, 0.3)), 0.4),
        *place("m:heal-0.12", "room", "p1", "p2", "p3"), *room("m:heal-0.12"), *watchers("m:heal-0.12", 0.0, sad=-0.5), ("m:heal-0.05", "p1", dict(head=(0, 0.12, 0.55)), 0.25), ("m:heal+0.2", "p2", dict(head=(0, 0, -0.45), armL=(-1.9, -0.2)), 0.25), ("m:today-0.1", "p3", dict(head=(0, -0.12, -0.55), arms=(-1.1, 0.7)), 0.2), ("m:rules-0.1", "p2", dict(armL="down", armR=(-2.7, 0.15), head=(0, 0, 0), joy=0.0), 0.2), *shake("m:rules+0.15", "p1", 6, 0.26, 0.12), *shake("m:rules+0.20", "p3", 6, 0.26, 0.12),
        # stand up, come here
        *place("b3-0.10", "room", "jesus", "man", "f1", "f2", things=("guests",)), *room("b3-0.10", True), *jesus("b3-0.10", -0.62, 0.0, PI2 - 0.4, armL=(-1.45, 0.05)), *man("b3-0.10", 0.62, 0.20, -PI2 + 0.45, kneel=0.92, sad=0.3), *who("b3-0.10", "f1", 1.05, 0.70, -0.4, s=0.86), *who("b3-0.10", "f2", 0.05, 0.78, 0.1, s=0.86), ("m:stand-0.1", "jesus", dict(armL=(-1.9, 0.20)), 0.3), ("m:stand+0.2", "man", dict(kneel=0.0, head=(-0.05, 0, 0)), 0.55),
        *place("m:come-0.12", "room", "jesus", "man", things=("guests",)), *room("m:come-0.12", True), *jesus("m:come-0.12", -0.50, 0.05, PI2 - 0.55, armL=(-1.1, 0.30)), *man("m:come-0.12", 1.05, 0.25, -PI2 + 0.35, sad=0.3), *run("m:come-0.05", "man", 1.05, 0.25, 0.34, -0.10, 1.1, 0.04, 0.2), ("m:come+1.1", "man", dict(face=-0.20, head=(0.1, 0, 0)), 0.35), ("m:come+0.6", "jesus", dict(armL=(-0.9, 0.9), face=0.35), 0.4),
        # what's right, on the day of rest?
        *place("b4-0.10", "room", "jesus", "man", "p1", "p2", "p3"), *room("b4-0.10"), *jesus("b4-0.10", -0.38, 0.55, 0.0, s=0.90), *man("b4-0.10", 0.42, 0.62, -0.1, s=0.90), *watchers("b4-0.10", -0.70, PI, s=0.90), ("m:right-0.1", "jesus", dict(arms=(-1.0, 0.65)), 0.35), ("m:right+1.2", "jesus", dict(head=(0, 0, 0.3)), 0.4),
        *place("m:good-0.12", "room", "jesus", things=("guests",)), *room("m:good-0.12", True), *jesus("m:good-0.12", 0.0, 0.0, 0.0, armL="down", armR=(-1.35, 0.75), joy=0.5), ("m:harm-0.1", "jesus", dict(armR="down", armL=(-1.35, 0.75), joy=0.0, sad=0.3), 0.3),
        *place("m:nobody-0.12", "room", "p1", "p2", "p3"), *room("m:nobody-0.12"), *watchers("m:nobody-0.12", 0.0), ("m:nobody+0.0", "p1", dict(head=(-0.35, 0, 0.4)), 0.35), ("m:nobody+0.2", "p3", dict(head=(0.35, 0, -0.3)), 0.35), ("m:nobody+0.4", "p2", dict(head=(0.0, 0, 0.5)), 0.3), ("m:nobody+0.9", "p2", dict(head=(0.0, 0, -0.5)), 0.4),
        # and he looked at them, one by one
        *place("b5-0.10", "room", "jesus", things=("guests",)), *room("b5-0.10", True), *jesus("b5-0.10", 0.0, 0.0, 0.0, head=(0.0, 0, -0.55)), ("m:one-0.1", "jesus", dict(head=(0.0, 0, 0.0)), 0.5), ("m:one+0.7", "jesus", dict(head=(0.0, 0, 0.55)), 0.5), ("m:angry-0.1", "jesus", dict(head=(0.05, 0, 0.0), sad=-0.8), 0.35),
        *place("m:sad-0.12", "room", "jesus", "p1", "p2", "p3"), *room("m:sad-0.12"), *jesus("m:sad-0.12", 0.0, -0.25, 0.0, sad=0.9, head=(0.22, 0, 0.1), s=0.92), *watchers("m:sad-0.12", 0.85, s=0.88, sad=-0.6), ("m:sad+0.4", "p1", dict(armL=(-1.2, -0.45), armR=(-1.2, -0.45)), 0.4), ("m:sad+0.6", "p2", dict(arms=(-1.2, -0.45)), 0.4), ("m:sad+0.8", "p3", dict(arms=(-1.2, -0.45), head=(0, 0, -0.5)), 0.4),
        # stretch out your hand
        *place("b6-0.10", "room", "jesus", "man"), *room("b6-0.10"), *jesus("b6-0.10", -0.52, 0.0, PI2 - 0.45, joy=0.3), *man("b6-0.10", 0.50, 0.0, -PI2 + 0.55, sad=0.4), ("m:stretch-0.1", "jesus", dict(armL=(-1.55, 0.10)), 0.4), ("m:stretch+0.9", "man", dict(head=(0.35, 0, 0.0)), 0.4),
        # the one thing he couldn't do; and he did it
        *place("b7-0.10", "room", "man"), *room("b7-0.10"), *man("b7-0.10", 0.10, 0.0, -0.55, armR=(-0.75, 0.0), head=(0.25, 0, -0.2), sad=0.5), *[(f"b7+{0.4 + 0.28 * i:.2f}", "man", dict(armR=(-0.78 - 0.06 * i, 0.03 if i % 2 else -0.03)), 0.26) for i in range(6)],
        *place("m:did-0.12", "room", "man", "jesus", things=("guests", "gleam")), *room("m:did-0.12", True), *man("m:did-0.12", 0.10, -0.05, -0.45, armR=(-1.1, 0.0), head=(0.1, 0, -0.2)), *jesus("m:did-0.12", -0.76, 0.38, PI2 - 0.5, joy=0.7, s=0.88), *well("m:did-0.12", 0.0), *thing("m:did-0.12", "gleam", -0.10, -0.40, 0.0, 0.02, 0.95), ("m:did-0.05", "gleam", dict(s=0.8, look=1.0), 0.9), ("m:did+0.0", "man", dict(armR=(-1.65, 0.05)), 0.6), ("m:did+0.4", "man", dict(joy=1.0, sad=0.0, head=(0, 0, -0.1)), 0.3), ("m:as-0.2", "man", dict(face=0.0), 0.3), ("m:as-0.1", "gleam", dict(s=0.02), 0.3),
        *place("m:as-0.12", "room", "man", "jesus", "f3", things=("guests",)), *room("m:as-0.12", True), *well("m:as-0.12", 1.0), *man("m:as-0.12", 0.0, -0.10, 0.0, arms=(-2.35, 0.55), armR=(-2.35, 0.55), joy=1.0), *jesus("m:as-0.12", -0.76, 0.36, 0.45, joy=0.9, s=0.88), *who("m:as-0.12", "f3", 0.74, 0.30, -0.4, joy=1.0, arms=(-2.5, 0.4)), *hop("m:as+0.0", "man", 4, 0.09, 0.15), *hop("m:as+0.1", "f3", 4, 0.09, 0.14), ("m:as+1.3", "man", dict(head=(0, 0, 0.5)), 0.25), ("m:as+1.7", "man", dict(head=(0, 0, -0.5)), 0.3), ("m:as+2.1", "man", dict(head=(0, 0, 0)), 0.25),
        # what good thing could you do today?
        *place("b8-0.10", "room", "pip", things=("benchA",)), *room("b8-0.10"), *pip("b8-0.10", 0.0, -0.45, PI2 - 0.4, s=0.74), ("b8+0.8", "pip", dict(face=0.0), 0.4), *nod("m:today2-0.05", "pip", 3), ("b8-0.05", "benchA", dict(vis=0.0), 0.04),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.98), -90, 4, 5.0, 45, 0.10),
        ("m:man-0.12", (0.0, 0.2, 0.98), -90, 5, 4.4, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.86), -90, 4, 3.8, 45, 0.12),
        ("m:watch-0.12", (0.0, 0.0, 0.98), -90, 6, 4.6, 45, 0.05),
        ("m:heal-0.12", (0.0, 0.0, 0.98), -90, 7, 5.0, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 0.98), -90, 4, 4.9, 45, 0.06),
        ("m:come-0.12", (0.0, 0.1, 0.86), -90, 5, 4.5, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.92), -90, 5, 4.5, 45, 0.06),
        ("m:good-0.12", (0.0, 0.0, 0.98), -90, 7, 5.0, 45, 0.05),
        ("m:nobody-0.12", (0.0, 0.0, 0.98), -90, 3, 3.6, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.98), -90, 4, 4.9, 45, 0.06),
        ("m:sad-0.12", (0.0, 0.0, 1.02), -90, 2, 2.7, 45, 0.08),
        ("b6-0.10", (0.0, 0.1, 0.94), -90, 5, 4.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.08),
        ("m:did-0.12", (0.0, 0.0, 0.84), -90, 4, 2.7, 45, 0.10),
        ("m:as-0.12", (-0.20, 0.0, 0.94), -90, 4, 4.2, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.98), -90, 5, 4.8, 45, 0.06),
        (None, (0.0, 0.0, 0.56), -90, 8, 3.3, 45, 0.08),
    ],
    sfx=[("m:rules-0.05", "stomp.wav", 0.05), ("m:stand+0.2", "slide-down.wav", 0.03), ("m:did-0.05", "sparkle.wav", 0.09), ("m:as-0.05", "ding.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

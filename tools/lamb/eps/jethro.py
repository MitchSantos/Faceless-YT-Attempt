"""Little Lamb Stories EP157: Jethro's good advice (Exodus 18:13-27). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("tnA", "tnB"), out=())
WHO = ("mos", "jet", "a1", "a2", "h1", "h2", "h3", "pip")
THINGS = ("rkM", "lnA", "lnB", "lnC", "lnS", "gtA", "bldr", "moonA", "lgt", "stfM", "sunb", "sk1", "sk2", "sk3")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    """The people in the line shift from one foot to the other."""
    for n in ("lnA", "lnB", "lnC", "lnS"):
        if st.state[n]["vis"] > 0.5:
            st.P.guests_pose(st.A[n]["root"], t, 0.10)


def camp(t):
    return thing(t, "tnA", -1.35, 2.6, 0.2, 1.7) + thing(t, "tnB", 1.45, 3.0, -0.2, 1.8)


def judge(t, x=-0.55, y=0.0, face=0.6, **ch):
    """Moses on his rock."""
    return thing(t, "rkM", x, y + 0.02, 0.0, 0.92) + who(t, "mos", x, y, face, **{**dict(s=0.96, z=0.18), **ch})


EP = dict(
    slug="jethro", title="THE LONGEST LINE", ref="Exodus 18",
    verse=["\u201c\u2026this thing is too heavy for thee;", "thou art not able to perform it", "thyself alone.\u201d"],
    verse_ref="EXODUS 18:18 (KJV)",
    vo=dict(
        text=("Look at that line. And there was only one man to help them all.\n"
              "That was Moses. And every time that two people had a fight, they came to him.\n"
              "\"That's my goat!\" \"No, it's my goat!\" From the morning... until the night.\n"
              "And one day, his wife's father came to visit. And he watched. And he watched.\n"
              "And he said, \"What are you doing? Why are you sitting there all alone?\"\n"
              "\"Well... they need me,\" said Moses.\n"
              "And the old man said, \"This is not good. You'll wear yourself out. And them too. It's too heavy for you. You can't do it alone.\"\n"
              "\"Find some good people. Let them help with the small things. And you take the big ones.\"\n"
              "And Moses, the man who talked with God, listened to his father-in-law. And the line got short.\n"
              "So what are you carrying, that's too heavy for one person?"),
        beats=["Look at that line.", "That was Moses. And", "\"That's my goat!\" \"No,", "And one day, his", "And he said, \"What", "\"Well... they need me,\"", "And the old man", "\"Find some good people.", "And Moses, the man", "So what are you"],
        marks={"only": "And there was only one", "every": "And every time", "came": "they came to him", "mine": "\"That's my goat", "mine2": "\"No, it's my", "from": "From the morning", "night": "until the night", "father": "his wife's father", "wat": "And he watched. And", "doing": "\"What are you doing", "alone": "sitting there all", "need": "they need me", "notgood": "\"This is not good", "wear": "You'll wear yourself", "heavy": "It's too heavy", "cant": "You can't do it", "find": "\"Find some good", "small": "Let them help", "big": "And you take the big", "lis": "listened to his", "short": "And the line got", "what": "So what are you", "too": "that's too heavy for one"},
        hold=3.6),
    music=dict(sad="m:night", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:from-0.12", "morning", 0.04), ("m:night-0.10", "night", 0.35), ("b3-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("tnA", "tnB")],
    touch=[("mos", "jet")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        mos=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0), jet=dict(preset="elder", robe=(0.24, 0.40, 0.44), cloth=(0.80, 0.34, 0.22), skin=(0.56, 0.37, 0.24), beard_col=(0.94, 0.92, 0.88), brows=True, s=0.0), a1=dict(preset="man4", robe=(0.60, 0.26, 0.20), hair=(0.16, 0.10, 0.06), brows=True, s=0.0), a2=dict(preset="man4", robe=(0.28, 0.40, 0.58), hair=(0.40, 0.22, 0.10), brows=True, s=0.0), h1=dict(preset="man3", hair=(0.20, 0.13, 0.08), robe=(0.34, 0.50, 0.32), brows=True, s=0.0), h2=dict(preset="woman2", robe=(0.62, 0.34, 0.40), brows=True, s=0.0), h3=dict(preset="man2", robe=(0.62, 0.48, 0.22), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tnA=dict(kind="tent", vis=0.0), tnB=dict(kind="tent", vis=0.0), rkM=dict(kind="plinth", vis=0.0), lnA=dict(kind="guests", vis=0.0, args=dict(rows=tuple((0.50 * i, 1) for i in range(12)), mix=5)), lnB=dict(kind="guests", vis=0.0, args=dict(rows=tuple((0.46 * i, 1) for i in range(2)), mix=5)), lnC=dict(kind="guests", vis=0.0, args=dict(rows=tuple((0.46 * i, 1) for i in range(2)), mix=1)), lnS=dict(kind="guests", vis=0.0, args=dict(rows=tuple((0.46 * i, 1) for i in range(2)), mix=3)), gtA=dict(kind="goat", vis=0.0), bldr=dict(kind="boulder", vis=0.0), moonA=dict(kind="moon", vis=0.0), lgt=dict(kind="glow", vis=0.0, args=dict(power=20.0, r=0.01, count=0, size=0.8)), stfM=dict(kind="staff", vis=0.0), sunb=dict(kind="sunball", vis=0.0), sk1=dict(kind="boulder", vis=0.0, args=dict(r=0.62)), sk2=dict(kind="boulder", vis=0.0, args=dict(r=0.62)), sk3=dict(kind="boulder", vis=0.0, args=dict(r=0.62)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # look at that line
        *place("0", "camp", "mos", things=("rkM", "lnA")), *camp("0"), *judge("0", -0.52, -0.15, 0.55, s=0.94), *thing("0", "lnA", 0.28, -0.05, -0.16, 1.0), ("m:only-0.05", "mos", dict(face=0.0, sad=0.6), 0.35), ("m:only+0.6", "mos", dict(armL=(-2.35, -0.10)), 0.3),
        # that was Moses. Every time that two people had a fight
        *place("b1-0.10", "camp", "mos", things=("stfM",)), *camp("b1-0.10"), *who("b1-0.10", "mos", 0.0, 0.0, 0.0, s=1.04), *held("b1-0.10", "stfM", "mos.R", 0.0, -0.05, 0.10, 1.0),
        *place("m:every-0.12", "camp", "mos", "a1", "a2", things=("rkM",)), *camp("m:every-0.12"), *judge("m:every-0.12", 0.0, 0.45, 0.0, s=0.92), *who("m:every-0.12", "a1", -0.62, -0.20, PI2 - 0.5, armL=(-1.5, 0.2)), *who("m:every-0.12", "a2", 0.62, -0.20, -PI2 + 0.5, armR=(-1.5, 0.2)), *[(f"m:every+{0.2 + 0.24 * i:.2f}", "a1" if i % 2 else "a2", dict(lean=0.12 if (i // 2) % 2 == 0 else 0.0), 0.2) for i in range(8)], ("m:came-0.05", "a1", dict(face=PI - 0.7, armL=(-1.2, 0.4)), 0.3), ("m:came+0.05", "a2", dict(face=-PI + 0.7, armR=(-1.2, 0.4)), 0.3),
        # that's my goat! No, it's my goat!
        *place("b2-0.10", "camp", "a1", "a2", things=("gtA",)), *camp("b2-0.10"), *thing("b2-0.10", "gtA", 0.0, -0.20, 0.0, 0.92), *who("b2-0.10", "a1", -0.64, 0.05, 0.5, s=0.96), *who("b2-0.10", "a2", 0.64, 0.05, -0.5, s=0.96), ("m:mine-0.05", "a1", dict(armL=(-1.2, 0.0), lean=0.10), 0.2), ("m:mine-0.05", "gtA", dict(rz=-0.30), 0.25), ("m:mine2-0.05", "a2", dict(armR=(-1.2, 0.0), lean=0.10), 0.2), ("m:mine2-0.05", "gtA", dict(rz=0.30), 0.25), ("m:mine2+0.6", "gtA", dict(rz=0.0), 0.3),
        # from the morning until the night
        *place("m:from-0.12", "camp", "mos", things=("rkM", "lnA", "sunb")), *camp("m:from-0.12"), *judge("m:from-0.12", -0.52, -0.15, 0.55, s=0.94, armL=(-0.9, 0.3)), *thing("m:from-0.12", "lnA", 0.28, -0.05, -0.16, 1.0), *thing("m:from-0.12", "sunb", -0.85, 3.1, 0.0, 0.7, 1.7), ("m:from-0.05", "sunb", dict(x=0.0, z=2.45), 0.7), ("m:from+0.65", "sunb", dict(x=1.0, z=1.5), 0.7), ("m:night-0.10", "sunb", dict(vis=0.0), 0.02), *thing("m:night-0.05", "moonA", 0.72, 5.0, 0.0, 0.8, 2.75), *thing("m:night-0.05", "lgt", 0.0, -1.7, 0.0, 0.7, 1.7), ("m:night+0.0", "mos", dict(armL="down", sad=1.0, head=(0.32, 0, 0), eyes=1.0), 0.4),
        # his wife's father came to visit, and he watched
        *place("b3-0.10", "camp", "jet", things=("sk1",)), *camp("b3-0.10"), ("b3-0.10", "sk1", dict(vis=0.0), 0.02), *who("b3-0.10", "jet", -0.90, 0.0, PI2 - 0.5, s=1.0, joy=0.8), ("b3-0.05", "jet", dict(x=0.0), 1.4), ("m:father+0.6", "jet", dict(face=0.0, armL=(-2.4, 0.35)), 0.3),
        *place("m:wat-0.12", "camp", "jet", "mos", things=("rkM", "lnA")), *camp("m:wat-0.12"), *judge("m:wat-0.12", -0.35, 0.75, 0.6, s=0.86), *thing("m:wat-0.12", "lnA", 0.25, 0.75, -0.14, 0.92), *who("m:wat-0.12", "jet", -0.62, -0.45, PI2 + 0.25, s=0.94, armL=(-2.05, -0.22)), ("m:wat+0.9", "jet", dict(head=(0, 0.14, 0)), 0.4),
        # why are you sitting there all alone?
        *place("b4-0.10", "camp", "jet", "mos", things=("rkM",)), *camp("b4-0.10"), *judge("b4-0.10", -0.44, 0.05, 0.75, s=0.96), *who("b4-0.10", "jet", 0.44, 0.0, -0.80, s=0.96), ("m:doing-0.05", "jet", dict(arms=(-0.8, 0.9)), 0.3), ("m:alone-0.1", "jet", dict(armR=(-1.35, 0.15), armL="down", head=(0, 0.12, 0)), 0.3),
        # well, they need me
        *place("b5-0.10", "camp", "mos", things=("rkM",)), *camp("b5-0.10"), *judge("b5-0.10", 0.0, 0.0, 0.15, s=1.04, arms=(-0.75, 0.8), head=(0, 0.12, 0)), ("m:need+0.2", "mos", dict(head=(0.15, -0.08, 0)), 0.35),
        # it's too heavy for you
        *place("b6-0.10", "camp", "jet", "mos", things=("bldr",)), *camp("b6-0.10"), *who("b6-0.10", "jet", 0.50, 0.0, -0.75, s=0.94), *who("b6-0.10", "mos", -0.40, 0.0, 0.35, s=0.94), ("b6-0.10", "bldr", dict(vis=0.0), 0.02), *shake("m:notgood-0.05", "jet", 5), ("m:wear-0.05", "jet", dict(armR=(-1.3, 0.2)), 0.3), *thing("m:heavy-0.15", "bldr", -0.40, 0.0, 0.0, 0.72, 3.7), ("m:heavy-0.10", "bldr", dict(z=1.62), 0.35), ("m:heavy+0.2", "mos", dict(arms=(-2.75, 0.35), sad=1.0, head=(0.10, 0, 0), kneel=0.25), 0.2), ("m:heavy+0.25", "bldr", dict(z=1.42), 0.2), *[(f"m:heavy+{0.6 + 0.2 * i:.1f}", "mos", dict(rz=0.03 if i % 2 else -0.03), 0.18) for i in range(8)], ("m:cant-0.05", "jet", dict(arms=(-0.8, 0.9)), 0.3),
        # find some good people
        *place("b7-0.10", "camp", "mos", "h1", "h2", "h3", things=("bldr", "sk1", "sk2", "sk3")), *camp("b7-0.10"), *who("b7-0.10", "mos", 0.0, 0.10, 0.0, s=0.94, arms=(-2.75, 0.35), kneel=0.25, sad=0.6), *thing("b7-0.10", "bldr", 0.0, 0.10, 0.0, 0.72, 1.42), *who("b7-0.10", "h1", -2.0, -0.20, 0.35, s=0.86, joy=0.8), *run("m:find-0.02", "h1", -2.0, -0.20, -0.72, -0.20, 0.42, 0.08, 0.12), *who("b7-0.10", "h2", 2.0, -0.20, -0.35, s=0.86, joy=0.8), *run("m:find+0.18", "h2", 2.0, -0.20, 0.72, -0.20, 0.42, 0.08, 0.12), *who("b7-0.10", "h3", 2.2, 0.62, -0.2, s=0.84, joy=0.8), *run("m:find+0.40", "h3", 2.2, 0.62, 0.62, 0.62, 0.48, 0.08, 0.12), *[k for n, w, x, y in (("h1", "sk1", -0.72, -0.20), ("h2", "sk2", 0.72, -0.20), ("h3", "sk3", 0.62, 0.62)) for k in [("b7-0.10", w, dict(vis=0.0), 0.02)] + thing("m:small+0.3", w, 0.0, 0.10, 0.0, 0.20, 1.45) + [("m:small+0.341", w, dict(x=x, y=y, z=1.18, s=0.24), 0.28)] + [("m:small+0.2", n, dict(arms=(-2.75, 0.30)), 0.25)]], ("m:small+0.3", "bldr", dict(s=0.36, z=1.33), 0.25), ("m:small+0.35", "mos", dict(kneel=0.0, sad=0.0, joy=0.8), 0.3), ("m:small+0.5", "bldr", dict(z=1.42), 0.2),
        # Moses listened. And the line got short
        *place("b8-0.10", "camp", "mos", "jet", things=("rkM",)), *camp("b8-0.10"), *who("b8-0.10", "mos", -0.42, 0.0, 0.70, s=0.98, joy=0.6), *who("b8-0.10", "jet", 0.42, 0.0, -0.70, s=0.94, joy=0.8), ("b8-0.10", "rkM", dict(vis=0.0), 0.02), *nod("m:lis-0.2", "mos", 4),
        *place("m:short-0.12", "camp", "mos", "h1", "h2", things=("rkM", "lnB", "lnC", "lnS")), *camp("m:short-0.12"), *judge("m:short-0.12", -0.02, -0.25, 0.1, s=0.90, joy=1.0), *thing("m:short-0.12", "lnS", 0.36, 0.55, -0.1, 0.85), *who("m:short-0.12", "h1", -0.86, 0.25, 0.3, s=0.84, joy=0.8), *thing("m:short-0.12", "lnB", -0.52, 0.90, -0.1, 0.80), *who("m:short-0.12", "h2", 0.92, 0.25, -0.2, s=0.84, joy=0.8), *thing("m:short-0.12", "lnC", 1.05, 1.0, 0.1, 0.80), ("m:short+0.4", "mos", dict(arms=(-2.5, 0.4)), 0.3),
        # what are you carrying?
        *place("b9-0.10", "camp", "pip", things=("bldr",)), *camp("b9-0.10"), *pip("b9-0.10", 0.0, -0.15, 0.6, s=0.76), *thing("b9-0.10", "bldr", 0.0, 0.0, 0.0, 0.46, 0.79), ("m:what+0.6", "pip", dict(face=0.0), 0.35), *[(f"m:what+{1.2 + 0.25 * i:.2f}", "bldr", dict(rz=0.12 if i % 2 else -0.12), 0.22) for i in range(6)], *nod("m:too+0.4", "pip", 2),
    ],
    shots=[
        ("b1-0.10", (0.05, 0.2, 0.92), -90, 11, 5.2, 45, 0.05),
        ("m:every-0.12", (0.0, 0.0, 1.00), -90, 5, 3.7, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.92), -90, 6, 4.6, 45, 0.05),
        ("m:from-0.12", (0.0, 0.0, 0.84), -90, 6, 4.3, 45, 0.05),
        ("b3-0.10", (0.05, 0.2, 1.02), -90, 9, 5.4, 45, 0.05),
        ("m:wat-0.12", (0.0, 0.0, 0.98), -90, 5, 4.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.2, 0.90), -90, 9, 5.0, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.98), -90, 5, 4.1, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 1.04), -90, 4, 3.4, 45, 0.05),
        ("b7-0.10", (0.05, 0.0, 1.12), -90, 5, 4.9, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 1.02), -90, 6, 5.0, 45, 0.05),
        ("m:short-0.12", (0.0, 0.0, 0.98), -90, 5, 4.1, 45, 0.05),
        ("b9-0.10", (0.05, 0.2, 0.84), -90, 10, 5.2, 45, 0.05),
        (None, (0.0, 0.0, 0.76), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:mine-0.05", "squeak.wav", 0.03), ("m:mine2-0.05", "squeak.wav", 0.03), ("m:heavy+0.25", "stomp.wav", 0.07), ("m:small+0.3", "puff.wav", 0.06), ("m:short+0.2", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

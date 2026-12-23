"""Little Lamb Stories EP77: Thomas (John 20:19-29). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("loft", "lamp", "door"), street=("h1", "h2"), out=())
WHO = ("jesus", "tom", "peter", "john", "andrew", "pip")
THINGS = ("nmL", "nmR", "gleam", "roomL", "st1", "st2", "st3", "bskt", "lfA", "lfB", "aura")
place = places(SETS, WHO, THINGS)
SIT = dict(kneel=0.60, z=0.10)


def machinery(st, t):
    """The marks stay in the middle of his hands, whatever the arms do."""
    for n, s in (("nmL", "L"), ("nmR", "R")):
        if st.state[n]["vis"] >= 0.5:
            st.A[n]["root"].matrix_world = stage.Matrix.Translation((st.A["jesus"]["sh"][s].matrix_world @ stage.Matrix.Translation((0, 0, -0.392))).translation)


def room(t, k=0.55, lamp=True):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "door", 0.46, 1.60) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04)] + (thing(t, "lamp", 1.24, 1.10, 0.0, 1.0, 0.95) if lamp else [(t, "lamp", dict(vis=0.0), 0.04)])


def marks(t):
    return thing(t, "nmL", 0.0, 0.0) + thing(t, "nmR", 0.0, 0.0)


def sits(t, n, st_, x, y, face=0.0, **ch):
    return thing(t, st_, x, y + 0.02) + who(t, n, x, y, face, **{**SIT, **ch})


EP = dict(
    slug="thomas", title="HE SAID, PROVE IT", ref="John 20",
    verse=["\u201cBlessed are they that have not", "seen, and yet have believed.\u201d"],
    verse_ref="JOHN 20:29 (KJV)",
    vo=dict(
        text=("His friends said, \"Jesus is alive!\" And he said, \"Prove it.\"\n"
              "They'd been hiding behind a locked door, and Jesus stood right there in the room. Alive! But Thomas wasn't there. He missed it.\n"
              "\"We saw him!\" they said. And Thomas said, \"I won't believe it. Not until I touch the marks in his hands.\"\n"
              "And a day went by. And another one. A whole week.\n"
              "He didn't believe it. But he didn't leave, either.\n"
              "And the door was locked again. And there was Jesus. And he looked right at Thomas.\n"
              "He wasn't mad. He held out his hands. \"Go ahead,\" he said. \"Touch them.\"\n"
              "And Thomas said, \"My Lord... and my God.\"\n"
              "And Jesus said, \"You saw me, so you believe. Happy are the ones who never saw me... and still believe.\"\n"
              "So be honest. Would you have believed your friends?"),
        beats=["His friends said, \"Jesus", "They'd been hiding behind", "\"We saw him!\" they", "And a day went", "He didn't believe it.", "And the door was", "He wasn't mad. He", "And Thomas said, \"My", "And Jesus said, \"You", "So be honest. Would"],
        marks={"alive": "Jesus is alive", "prove": "And he said", "stood": "and Jesus stood", "alive2": "Alive! But", "but": "But Thomas", "missed": "He missed", "saw": "We saw him", "wont": "And Thomas said", "until": "Not until", "hands": "in his hands", "day": "And a day", "another": "And another", "week": "A whole week", "leave": "But he didn't leave", "locked": "And the door was", "there": "And there was Jesus", "looked": "And he looked right", "held": "He held out", "touch": "Touch them", "lord": "My Lord", "god": "and my God", "you": "You saw me", "happy": "Happy are", "still": "still believe", "honest": "Would you have"},
        hold=3.6),
    music=dict(sad="b3", resolve="b5"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "night", 0.04), ("m:but-0.12", "dusk", 0.04), ("b2-0.10", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("b3+0.35", "night", 0.45), ("m:another-0.25", "story", 0.45), ("m:another+0.35", "night", 0.45), ("m:week-0.05", "story", 0.45), ("b4-0.10", "dusk", 0.04), ("b5-0.10", "night", 0.04)],
    labels=[("m:week-0.05", "b4-0.15", "A WHOLE WEEK")],
    clip_ok=[(n, "*") for n in THINGS + ("loft", "lamp", "door", "h1", "h2")], touch=[("jesus", "tom")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), tom=dict(preset="man4", robe=(0.80, 0.48, 0.22), hair=(0.14, 0.09, 0.06), sash=(0.40, 0.20, 0.10), brows=True, s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), john=dict(preset="man4", robe=(0.36, 0.50, 0.40), brows=True, s=0.0),
        andrew=dict(preset="man1", robe=(0.42, 0.44, 0.58), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        loft=dict(kind="loft", vis=0.0, args=dict(x0=-0.98, x1=-0.34)), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), door=dict(kind="boltdoor", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), nmL=dict(kind="nailmark", vis=0.0, args=dict(r=0.020)), nmR=dict(kind="nailmark", vis=0.0, args=dict(r=0.020)),
        st1=dict(kind="stool", vis=0.0), st2=dict(kind="stool", vis=0.0), st3=dict(kind="stool", vis=0.0), bskt=dict(kind="openbasket", vis=0.0), lfA=dict(kind="loaf", vis=0.0), lfB=dict(kind="loaf", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), aura=dict(kind="glow", vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.5)), roomL=dict(kind="glow", x=-0.60, y=-1.0, z=1.45, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # "Jesus is alive!" "Prove it."
        *place("0", "room", "tom", "peter", "john", things=("roomL",)), *room("0", 0.7), *who("0", "tom", 0.0, -0.10, 0.0), *who("0", "peter", -0.78, -0.20, PI2 - 0.55, arms=(-1.6, 0.35), joy=1.0), *who("0", "john", 0.78, -0.20, -PI2 + 0.55, arms=(-1.6, 0.35), joy=1.0), *hop("0.1", "peter", 6, 0.07, 0.14), *hop("0.2", "john", 6, 0.07, 0.14), ("0.4", "tom", dict(head=(0, 0, -0.6)), 0.3), ("1.2", "tom", dict(head=(0, 0, 0.6)), 0.3), ("m:prove-0.15", "tom", dict(arms=(-1.35, -0.38), head=(0.05, 0, 0)), 0.3), *shake("m:prove+0.3", "tom", 5, 0.22, 0.15), ("m:prove+0.2", "peter", dict(joy=0.2, arms=(-0.6, 0.3)), 0.4), ("m:prove+0.3", "john", dict(joy=0.2, arms=(-0.6, 0.3)), 0.4),
        # behind a locked door
        *place("b1-0.10", "room", "peter", "john", "andrew", things=("roomL",)), *room("b1-0.10", 0.35), *who("b1-0.10", "john", -0.62, -0.10, 0.45, kneel=0.55, arms=(-1.4, -0.35), sad=0.6), *who("b1-0.10", "peter", 0.0, 0.05, 0.0, kneel=0.55, arms=(-1.4, -0.35), sad=0.6), *who("b1-0.10", "andrew", 0.62, -0.10, -0.45, kneel=0.55, arms=(-1.4, -0.35), sad=0.6), ("b1+0.6", "peter", dict(head=(0, 0, 0.8)), 0.3), ("b1+0.8", "andrew", dict(head=(0, 0, 0.7)), 0.3), ("b1+1.4", "john", dict(head=(0, 0, -0.5)), 0.3),
        *place("m:stood-0.12", "room", "jesus", "peter", "john", "andrew", things=("roomL", "gleam", "aura", "nmL", "nmR")), *room("m:stood-0.12", 0.5), *marks("m:stood-0.12"), *who("m:stood-0.12", "jesus", 0.0, 0.35, 0.0, arms=(-0.6, 0.5), joy=0.6), *who("m:stood-0.12", "john", -0.74, -0.45, PI - 0.85, kneel=0.5), *who("m:stood-0.12", "andrew", 0.74, -0.45, PI + 0.85, kneel=0.5), *who("m:stood-0.12", "peter", -0.92, 0.35, PI2, s=0.92, kneel=0.3), *thing("m:stood-0.12", "aura", 0.0, 0.0, 0.0, 1.0, 1.9, lit=1.0), *thing("m:stood-0.12", "gleam", 0.0, 0.2, 0.0, 1.1, 1.2, lit=0.6), ("m:stood+0.0", "jesus", dict(arms=(-1.1, 0.85)), 0.6), *[k for i, n in enumerate(("john", "andrew", "peter")) for k in [(f"m:alive2-{0.10 - 0.05 * i:.2f}", n, dict(kneel=0.0, arms=(-2.5, 0.40), joy=1.0), 0.25)] + hop(f"m:alive2+{0.15 + 0.05 * i:.2f}", n, 3, 0.09, 0.13)],
        # but Thomas wasn't there
        *place("m:but-0.12", "street", "tom", things=("bskt", "lfA", "lfB")), *thing("m:but-0.12", "h1", -1.00, 1.6, 0.20, 1.30), *thing("m:but-0.12", "h2", 1.20, 2.0, -0.25, 1.35), *who("m:but-0.12", "tom", -0.55, -0.25, PI2 - 0.45, armR=(-0.4, 0.1), armL=(-1.2, 0.05)), *thing("m:but-0.12", "bskt", 0.0, -0.34, 0.0, 0.8, 0.70, hold="tom.robe"), *thing("m:but-0.12", "lfA", -0.05, -0.34, 0.2, 0.75, 0.80, hold="tom.robe"), *thing("m:but-0.12", "lfB", 0.06, -0.36, -0.4, 0.7, 0.82, hold="tom.robe"), ("m:but-0.05", "tom", dict(x=0.05), 1.7), *[(f"m:but+{0.24 * i:.2f}", "tom", dict(z=0.05 if i % 2 == 0 else 0.0), 0.22) for i in range(7)], ("m:missed-0.1", "tom", dict(face=0.1, head=(0, 0.2, 0)), 0.35),
        # "I won't believe it."
        *place("b2-0.10", "room", "tom", "peter", "john", things=("roomL",)), *room("b2-0.10", 0.7), *who("b2-0.10", "tom", 0.62, -0.20, -PI2 + 0.45), *who("b2-0.10", "peter", -0.30, -0.25, PI2 - 0.45, arms=(-1.7, 0.25), joy=1.0), *who("b2-0.10", "john", -0.92, 0.10, PI2 - 0.55, arms=(-2.3, 0.35), joy=1.0), *hop("b2+0.0", "peter", 4, 0.07, 0.14), *hop("b2+0.1", "john", 4, 0.07, 0.14),
        *place("m:wont-0.12", "room", "tom", things=("roomL",)), *room("m:wont-0.12", 0.7), *who("m:wont-0.12", "tom", 0.0, -0.20, -0.25, arms=(-1.35, -0.38)), *shake("m:wont+0.7", "tom", 6, 0.28, 0.15), ("m:until-0.1", "tom", dict(armL=(-1.55, 0.12), armR=(-0.4, 0.2), face=-0.1), 0.3), ("m:until+1.2", "tom", dict(armR=(-1.62, -0.42), armL=(-1.35, 0.05), head=(0.25, 0, 0.1)), 0.35), *[(f"m:until+{1.6 + 0.16 * i:.2f}", "tom", dict(armR=(-1.62 if i % 2 else -1.50, -0.42)), 0.14) for i in range(6)],
        # a whole week
        *place("b3-0.10", "room", "tom", things=("roomL", "st1")), *room("b3-0.10", 0.7), *sits("b3-0.10", "tom", "st1", -0.30, -0.10, 0.25, head=(0.05, 0, 0.3)), ("b3+0.35", "roomL", dict(lit=0.35), 0.4), ("b3+0.8", "tom", dict(head=(0.35, 0, 0.1), eyes=1.0), 0.4), ("m:another-0.25", "roomL", dict(lit=0.75), 0.4), ("m:another-0.1", "tom", dict(head=(0.0, 0, -0.4), eyes=0.0), 0.3), ("m:another+0.35", "roomL", dict(lit=0.35), 0.4), ("m:another+0.6", "tom", dict(head=(0.35, 0, 0.1), eyes=1.0), 0.35), ("m:week-0.05", "roomL", dict(lit=0.75), 0.4), ("m:week+0.1", "tom", dict(head=(0.05, 0, 0.0), eyes=0.0), 0.3), ("m:week+0.6", "tom", dict(arms=(-1.35, -0.38)), 0.35),
        # but he didn't leave, either
        *place("b4-0.10", "room", "tom", "peter", "john", things=("roomL", "st1", "st2", "st3", "lfA")), *room("b4-0.10", 0.7), *sits("b4-0.10", "peter", "st2", -0.34, 0.05, 0.35), *sits("b4-0.10", "john", "st3", -0.92, -0.10, 0.65), *sits("b4-0.10", "tom", "st1", 0.62, -0.15, 0.45, arms=(-1.35, -0.38)), *held("b4-0.10", "lfA", "peter.L", 0.0, -0.05, 0.02, 0.85), ("b4+0.4", "tom", dict(head=(0, 0, -0.9)), 0.4), ("m:leave-0.1", "tom", dict(face=-0.35, head=(0, 0, -0.35), arms=(-0.4, 0.2)), 0.4), ("m:leave+0.0", "peter", dict(face=PI2 - 0.3, armL=(-1.5, 0.05)), 0.4), ("m:leave+0.45", "tom", dict(armR=(-1.45, -0.05), joy=0.4), 0.35),
        # the door was locked again
        *place("b5-0.10", "room", things=("roomL",)), *room("b5-0.10", 0.40),
        *place("m:there-0.12", "room", "jesus", "tom", "peter", "john", things=("roomL", "gleam", "aura", "nmL", "nmR")), *room("m:there-0.12", 0.5), *marks("m:there-0.12"), *who("m:there-0.12", "jesus", -0.05, 0.45, 0.0, arms=(-0.5, 0.35), joy=0.4), *who("m:there-0.12", "tom", 0.72, -0.40, PI + 0.95, arms=(-0.6, 0.3)), *who("m:there-0.12", "peter", -0.80, -0.35, PI - 0.95, arms=(-1.8, 0.4), joy=1.0), *who("m:there-0.12", "john", -1.00, 0.45, PI2 - 0.1, joy=1.0), *thing("m:there-0.12", "aura", -0.05, 0.05, 0.0, 1.0, 1.9, lit=1.0), *thing("m:there-0.12", "gleam", -0.05, 0.25, 0.0, 1.1, 1.2, lit=0.6), ("m:there+0.05", "tom", dict(arms=(-1.9, 0.55), head=(-0.15, 0, 0)), 0.2), *hop("m:there+0.1", "tom", 1, 0.10, 0.14), ("m:looked+0.1", "jesus", dict(face=0.75, head=(0.05, 0, 0.1)), 0.5), ("m:looked+0.6", "tom", dict(arms=(-0.5, 0.2)), 0.4),
        # he held out his hands
        *place("b6-0.10", "room", "jesus", "tom", things=("roomL", "nmL", "nmR", "aura")), *room("b6-0.10", 0.7), *marks("b6-0.10"), *who("b6-0.10", "jesus", -0.40, -0.10, 0.75, joy=0.5), *who("b6-0.10", "tom", 0.48, -0.15, -PI2 + 0.35, sad=0.4), *thing("b6-0.10", "aura", 0.0, -0.8, 0.0, 1.0, 1.7, lit=0.35),
        *place("m:held-0.12", "room", "jesus", things=("roomL", "nmL", "nmR", "aura")), *room("m:held-0.12", 0.7), *marks("m:held-0.12"), *who("m:held-0.12", "jesus", 0.0, -0.20, 0.15, arms=(-0.4, 0.2), joy=0.6), *thing("m:held-0.12", "aura", 0.0, -1.1, 0.0, 1.0, 1.6, lit=0.35), ("m:held-0.05", "jesus", dict(arms=(-1.90, 0.50)), 0.55),
        *place("m:touch-0.45", "room", "jesus", "tom", things=("roomL", "nmL", "nmR", "aura")), *room("m:touch-0.45", 0.7), *marks("m:touch-0.45"), *who("m:touch-0.45", "jesus", -0.42, -0.10, 0.70, armL=(-1.55, 0.20), armR=(-1.65, 0.55), joy=0.6), *who("m:touch-0.45", "tom", 0.48, -0.15, -PI2 + 0.35, arms=(-0.5, 0.2), sad=0.4), *thing("m:touch-0.45", "aura", 0.0, -0.9, 0.0, 1.0, 1.7, lit=0.35), ("m:touch+0.2", "tom", dict(armL=(-1.25, 0.05), head=(0.25, 0, 0)), 0.7),
        # "My Lord... and my God."
        *place("b7-0.10", "room", "jesus", "tom", things=("roomL", "nmL", "nmR", "aura", "gleam")), *room("b7-0.10", 0.7), *marks("b7-0.10"), *who("b7-0.10", "jesus", -0.42, 0.00, 0.80, arms=(-0.8, 0.35), joy=0.7, head=(0.15, 0, 0.15)), *who("b7-0.10", "tom", 0.48, -0.20, -PI2 + 0.40, sad=0.3), *thing("b7-0.10", "aura", 0.0, -0.9, 0.0, 1.0, 1.7, lit=0.4), *thing("b7-0.10", "gleam", 0.0, 0.0, 0.0, 1.1, 1.3, lit=0.3), ("b7+0.1", "tom", dict(kneel=0.80, arms=(-1.5, -0.30), head=(-0.25, 0, 0)), 0.75), ("m:god-0.1", "tom", dict(head=(0.35, 0, 0), sad=0.0, joy=0.5), 0.5), ("m:god+0.2", "jesus", dict(armL=(-0.95, 0.05)), 0.5),
        # the ones who never saw me
        *place("b8-0.10", "room", "jesus", "tom", things=("roomL", "nmL", "nmR", "aura")), *room("b8-0.10", 0.75), *marks("b8-0.10"), *who("b8-0.10", "jesus", -0.36, -0.05, 0.75, arms=(-0.5, 0.3), joy=0.7), *who("b8-0.10", "tom", 0.52, -0.15, -PI2 + 0.45, joy=0.7), *thing("b8-0.10", "aura", 0.0, -0.9, 0.0, 1.0, 1.7, lit=0.4), ("m:you-0.1", "jesus", dict(armL=(-1.35, 0.10)), 0.4), *nod("m:you+0.9", "tom", 4),
        *place("m:happy-0.12", "room", "jesus", things=("roomL", "nmL", "nmR", "aura", "gleam")), *room("m:happy-0.12", 0.8), *marks("m:happy-0.12"), *who("m:happy-0.12", "jesus", 0.0, -0.15, 0.35, arms=(-0.5, 0.3), joy=0.8), *thing("m:happy-0.12", "aura", 0.0, -1.1, 0.0, 1.0, 1.7, lit=0.4), *thing("m:happy-0.12", "gleam", 0.0, 0.1, 0.0, 1.2, 1.3, lit=0.2), ("m:happy+0.4", "jesus", dict(face=0.0, arms=(-1.15, 0.70)), 0.8), ("m:still-0.2", "jesus", dict(joy=1.0, head=(0, 0.12, 0)), 0.5), ("m:still-0.1", "gleam", dict(lit=0.8), 0.5),
        # would you have believed your friends?
        *place("b9-0.10", "room", "pip", things=("roomL",)), *room("b9-0.10", 0.8), *pip("b9-0.10", 0.0, -0.35, PI2 - 0.5, s=0.72), ("m:honest-0.2", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:honest+1.0", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.0, -0.1, 0.80), -90, 6, 4.8, 45, 0.10),
        ("m:stood-0.12", (0.04, 0.0, 0.70), -90, 8, 4.8, 45, 0.10),
        ("m:but-0.12", (-0.05, 0.1, 0.84), -90, 6, 5.0, 45, 0.10),
        ("b2-0.10", (0.05, 0.0, 0.78), -90, 6, 4.4, 45, 0.06),
        ("m:wont-0.12", (-0.05, -0.1, 0.80), -90, 5, 4.8, 45, 0.06),
        ("b3-0.10", (0.0, -0.2, 0.84), -90, 4, 3.6, 45, 0.16),
        ("b4-0.10", (-0.14, 0.0, 0.84), -90, 6, 4.4, 45, 0.10),
        ("b5-0.10", (-0.08, 0.0, 0.66), -90, 8, 4.8, 45, 0.08),
        ("m:there-0.12", (0.46, 1.5, 0.80), -90, 4, 3.4, 45, 0.16),
        ("b6-0.10", (-0.05, 0.0, 0.84), -90, 6, 5.0, 45, 0.10),
        ("m:held-0.12", (0.04, 0.0, 0.84), -90, 4, 3.8, 45, 0.04),
        ("m:touch-0.45", (0.0, -0.2, 0.94), -90, 3, 2.8, 45, 0.10),
        ("b7-0.10", (0.06, -0.1, 0.86), -90, 3, 3.1, 45, 0.10),
        ("b8-0.10", (0.02, 0.0, 0.76), -90, 6, 4.2, 45, 0.10),
        ("m:happy-0.12", (0.06, 0.0, 0.84), -90, 4, 3.8, 45, 0.06),
        ("b9-0.10", (0.0, -0.1, 0.88), -90, 3, 3.4, 45, 0.16),
        (None, (0.0, -0.3, 0.50), -90, 8, 3.8, 45, 0.08),
    ],
    sfx=[("m:stood-0.05", "sparkle.wav", 0.10), ("m:until+1.6", "puff.wav", 0.03), ("b3+0.4", "clink.wav", 0.03), ("m:another+0.35", "clink.wav", 0.03), ("b5+0.0", "clonk.wav", 0.10), ("m:there-0.05", "sparkle.wav", 0.10), ("m:god+0.0", "sparkle.wav", 0.05), ("m:still-0.1", "sparkle.wav", 0.09)],
)

if __name__ == "__main__":
    stage.main(EP)

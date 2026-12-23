"""Little Lamb Stories EP62: the shadow that went back (2 Kings 20:1-11). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("hall", "bed", "pil"), court=("dial", "olvA"), yard=("olvA", "olvB", "h1"), gate=("wall",), out=())
WHO = ("king", "isa", "g1", "serv", "pip")
THINGS = ("crown", "gleam", "beam", "sunb", "moonl", "staff")
place = places(SETS, WHO, THINGS)
BY = 0.55                                    # the bed
SITS = dict(kneel=0.62, z=0.15)              # on the edge of it


def machinery(st, t):
    """How many of the ten steps lie in the shadow."""
    st.P.dial_pose(st.A["dial"]["root"], st.state["dial"]["look"])


def room(t):
    return thing(t, "bed", 0.0, BY, 0.0, 1.0) + thing(t, "pil", -0.62, BY, 0.0, 1.0, 0.27)


def dial(t, u, x=0.16, y=0.9):
    return thing(t, "dial", x, y, 0.0, 1.0, look=u)


def crowned(t, z=1.235):
    return thing(t, "crown", 0.0, 0.05, 0.0, 1.0, z, hold="king.robe")


EP = dict(
    slug="shadow", title="THE SHADOW THAT WENT BACK", ref="2 Kings 20",
    verse=["\u201c\u2026I have heard thy prayer,", "I have seen thy tears\u2026\u201d"],
    verse_ref="2 KINGS 20:5 (KJV)",
    vo=dict(
        text=("One day, a shadow went backwards.\n"
              "King Hezekiah was very sick. And the prophet Isaiah told him, \"Get your house ready. You are not going to get better.\"\n"
              "The king didn't shout. He turned his face to the wall. And he cried. And he prayed.\n"
              "Isaiah was still in the courtyard, when God said, \"Go back! Tell him I heard his prayer. I saw his tears. I'm giving him fifteen more years.\"\n"
              "\"How will I know?\" said the king. And Isaiah said, \"Look at the shadow on the steps. Should it go ten steps forward? Or ten steps back?\"\n"
              "\"Forward is easy,\" said the king. \"Make it go back.\"\n"
              "And it did. One. Two. Three. Four... All ten!\n"
              "The answer was on its way, before the prophet was even out of the gate.\n"
              "What would you do with fifteen more years?"),
        beats=["One day, a shadow", "King Hezekiah was very", "The king didn't shout.", "Isaiah was still in", "\"How will I know?\"", "\"Forward is easy,\" said", "And it did. One.", "The answer was on", "What would you do"],
        marks={"back": "went backwards", "isa": "And the prophet", "get": "Get your", "not": "You are not", "turned": "He turned", "cried": "And he cried", "prayed": "And he prayed", "god": "when God", "go": "Go back", "heard": "Tell him", "tears": "I saw his", "years": "I'm giving", "said": "And Isaiah", "look": "Look at", "forward": "Should it", "or": "Or ten", "make": "Make it", "one": "One.", "two": "Two.", "three": "Three.", "four": "Four...", "ten": "All ten", "before": "before the", "what": "fifteen more"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:go"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "dusk", 0.04), ("m:cried-0.12", "night", 0.04), ("b3-0.10", "dusk", 0.04), ("m:heard-0.12", "night", 0.04), ("m:years-0.12", "story", 0.04), ("b4-0.10", "story", 0.04), ("m:ten-0.1", "firstlight", 0.8), ("b7-0.10", "firstlight", 0.04), ("b8-0.10", "story", 0.04)],
    tags=[("b1+0.1", "m:isa-0.15", "king", "KING HEZEKIAH", 56), ("m:isa+0.1", "m:get-0.15", "isa", "ISAIAH", 60)],
    labels=[("m:years-0.05", "b4-0.15", "15 MORE YEARS"), ("m:forward-0.05", "m:or-0.1", "10 STEPS FORWARD?"), ("m:or-0.05", "b5-0.15", "10 STEPS BACK?"), ("m:one-0.05", "m:two-0.1", "1"), ("m:two-0.05", "m:three-0.1", "2"), ("m:three-0.05", "m:four-0.1", "3"), ("m:four-0.05", "m:ten-0.1", "4\u2026"), ("m:ten-0.05", "b7-0.15", "ALL 10!")],
    clip_ok=[(n, "*") for n in THINGS + ("hall", "bed", "pil", "dial", "olvA", "olvB", "h1", "wall")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.9, 0.9), (3.6, 3.0, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.8, 2.8, -3.0, 3.0)]),
    cast=dict(
        king=dict(preset="king", robe=(0.34, 0.26, 0.50), hair=(0.30, 0.19, 0.12), s=0.0), isa=dict(preset="elder", robe=(0.30, 0.42, 0.44), cloth=(0.92, 0.84, 0.66), sash=(0.66, 0.42, 0.16), s=0.0),
        g1=dict(preset="man4", robe=(0.46, 0.26, 0.20), s=0.0), serv=dict(preset="woman2", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", x=0.0, y=-0.95, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), bed=dict(kind="lowbed", vis=0.0, args=dict(L=1.80, w=0.86, h=0.22, col="red")), pil=dict(kind="pillow", vis=0.0),
        dial=dict(kind="dialstairs", vis=0.0), olvA=dict(kind="olive", x=-1.75, y=2.4, vis=0.0), olvB=dict(kind="olive", x=1.6, y=1.8, vis=0.0), h1=dict(kind="house", x=-0.9, y=1.9, vis=0.0), wall=dict(kind="gate", x=0.0, y=1.45, vis=0.0),
        crown=dict(kind="crown", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), beam=dict(kind="glow", vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.7)), sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.34)), staff=dict(kind="staff", vis=0.0),
        moonl=dict(kind="glow", x=0.4, y=-2.2, z=2.0, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a shadow goes backwards
        *place("0", "court", things=("sunb",)), *dial("0", 9.0), *thing("0", "sunb", -0.85, 3.2, 0.0, 1.0, 2.55), ("m:back-0.75", "dial", dict(look=1.0), 1.75), ("m:back-0.75", "sunb", dict(x=0.55, z=3.0), 1.75),
        # the king is sick
        *place("b1-0.10", "room", "king", things=("crown",)), *room("b1-0.10"), *who("b1-0.10", "king", 0.56, BY, PI2, lie=1.0, z=0.31, sad=1.0, head=(0, 0, 0)), *thing("b1-0.10", "crown", 0.78, -0.12, 0.3, 1.0, 0.03), ("b1+0.6", "king", dict(eyes=1.0), 0.4), ("b1+1.5", "king", dict(eyes=0.3), 0.3),
        *place("m:isa-0.12", "room", "king", "isa"), *room("m:isa-0.12"), *who("m:isa-0.12", "king", -0.42, 0.42, 0.55, sad=0.8, arms=(-0.5, 0.1), **SITS), *who("m:isa-0.12", "isa", 0.50, -0.42, -PI2 + 0.50, head=(0.12, 0, 0)), ("m:get+0.0", "isa", dict(armR=(-1.2, 0.40)), 0.35), ("m:not-0.1", "isa", dict(armR=(-1.0, -0.40), sad=1.0, head=(0.25, 0, 0)), 0.45), ("m:not+0.6", "king", dict(sad=1.0, head=(0.0, 0.0, 0.2)), 0.4),
        # his face to the wall
        *place("b2-0.10", "room", "king"), *room("b2-0.10"), *who("b2-0.10", "king", 0.0, 0.42, 0.0, sad=1.0, arms=(-0.5, 0.1), head=(0.05, 0, 0), **SITS), ("b2+0.7", "king", dict(head=(0.32, 0, 0)), 0.5), ("m:turned+0.0", "king", dict(face=PI, head=(0.0, 0, 0)), 0.9), ("m:turned+1.1", "king", dict(head=(0.35, 0, 0)), 0.5),
        *place("m:cried-0.12", "room", "king", things=("moonl",)), *room("m:cried-0.12"), *who("m:cried-0.12", "king", 0.0, 0.30, 0.75, sad=1.0, eyes=1.0, arms=(-1.95, -0.50), head=(0.35, 0, 0), **SITS), *shake("m:cried+0.2", "king", 8, 0.10, 0.12), ("m:cried+0.18", "king", dict(head=(0.38, 0, 0)), 0.02),
        ("m:prayed-0.15", "king", dict(arms=(-1.40, -0.42), face=0.35, head=(-0.30, 0, 0)), 0.5),
        # go back!
        *place("b3-0.10", "yard", "isa", things=("staff",)), *who("b3-0.10", "isa", -0.55, -0.25, PI2 - 0.45, sad=0.8, head=(0.25, 0, 0)), *held("b3-0.10", "staff", "isa.L", 0.0, -0.02, 0.0, 0.92), ("b3-0.05", "isa", dict(x=0.20), 2.2), *[(f"b3+{0.0 + 0.28 * i:.2f}", "isa", dict(z=0.04 if i % 2 == 0 else 0.0), 0.27) for i in range(8)],
        ("m:god-0.1", "beam", dict(vis=1.0, x=0.10, y=-1.0, z=2.3, lit=0.0), 0.04), ("m:god+0.0", "beam", dict(lit=1.8), 0.6), *thing("m:god+0.0", "gleam", 0.10, -0.1, 0.0, 1.1, 1.6, lit=0.0), ("m:god+0.1", "gleam", dict(lit=1.0), 0.6), ("m:god+0.1", "isa", dict(sad=0.0, head=(-0.35, 0, 0), face=0.35), 0.35), *hop("m:go-0.05", "isa", 1, 0.08, 0.12), ("m:go+0.15", "isa", dict(face=-PI2 + 0.45, head=(0, 0, 0), joy=0.8, armR=(-1.2, 0.3)), 0.35),
        *place("m:heard-0.12", "room", "king", things=("moonl", "gleam")), *room("m:heard-0.12"), *who("m:heard-0.12", "king", 0.0, 0.30, 0.30, sad=0.8, eyes=1.0, arms=(-1.40, -0.42), head=(-0.20, 0, 0), **SITS), *thing("m:heard-0.12", "gleam", 0.0, 0.1, 0.0, 1.0, 1.35, lit=0.4), ("m:tears-0.1", "gleam", dict(lit=1.4), 0.9), ("m:tears+0.1", "king", dict(head=(-0.05, 0, 0)), 0.4),
        *place("m:years-0.12", "yard", "isa", things=("staff", "gleam")), *who("m:years-0.12", "isa", 0.85, -0.10, -PI2 + 0.35, joy=1.0, lean=-0.14, armR=(-1.0, 0.25)), *held("m:years-0.12", "staff", "isa.L", 0.0, -0.02, 0.0, 0.92), *thing("m:years-0.12", "gleam", 0.0, 0.1, 0.0, 1.4, 1.5, lit=0.7), ("m:years-0.08", "isa", dict(x=-0.55), 2.6), *[(f"m:years+{-0.05 + 0.19 * i:.2f}", "isa", dict(z=0.10 if i % 2 == 0 else 0.0), 0.18) for i in range(14)],
        # how will I know?
        *place("b4-0.10", "room", "king", "isa"), *room("b4-0.10"), *who("b4-0.10", "king", -0.42, 0.42, 0.55, arms=(-0.5, 0.1), joy=0.3, **SITS), *who("b4-0.10", "isa", 0.50, -0.42, -PI2 + 0.50, joy=0.8), ("b4+0.1", "king", dict(arms=(-1.1, 0.55), head=(0, 0.10, 0.2)), 0.35), ("m:said-0.1", "king", dict(arms=(-0.5, 0.1), head=(0, 0, 0.3)), 0.35), ("m:said+0.1", "isa", dict(armR=(-2.2, 0.55)), 0.4),
        *place("m:look-0.12", "court", "king", "isa", things=("crown", "sunb")), *dial("m:look-0.12", 10.0), *thing("m:look-0.12", "sunb", -0.85, 3.2, 0.0, 1.0, 2.55), *who("m:look-0.12", "king", -0.42, -1.05, PI + 0.30, s=0.80), *crowned("m:look-0.12"), *who("m:look-0.12", "isa", 0.42, -1.05, PI - 0.30, s=0.80, armL=(-1.9, 0.30)), ("m:forward+0.2", "isa", dict(armL=(-1.6, 0.95)), 0.4), ("m:forward+0.3", "king", dict(head=(0, 0, 0.4)), 0.35), ("m:or+0.1", "isa", dict(armL=(-0.3, 0.2), armR=(-1.6, 0.75)), 0.35), ("m:or+0.3", "king", dict(head=(0, 0, -0.4)), 0.35),
        # make it go back
        *place("b5-0.10", "yard", "king", things=("crown",)), *who("b5-0.10", "king", 0.0, -0.42, 0.05, armR=(-0.5, 0.2)), *crowned("b5-0.10"), ("b5+0.1", "king", dict(armL=(-1.2, 0.60), head=(0.0, 0.10, 0)), 0.3), ("b5+1.4", "king", dict(armL=(-0.4, 0.2), head=(0.0, 0, 0)), 0.35), ("m:make-0.1", "king", dict(armR=(-2.0, 0.55), joy=0.7, head=(-0.05, -0.08, 0)), 0.3),
        # one, two, three, four
        *place("b6-0.10", "court", "king", "isa", things=("crown", "sunb")), *dial("b6-0.10", 10.0), *thing("b6-0.10", "sunb", -0.85, 3.2, 0.0, 1.0, 2.55), *who("b6-0.10", "king", -0.42, -1.05, PI + 0.20, s=0.80), *crowned("b6-0.10"), *who("b6-0.10", "isa", 0.42, -1.05, PI - 0.20, s=0.80),
        *[(f"m:{m}-0.10", "dial", dict(look=float(u)), 0.35) for m, u in (("one", 9), ("two", 8), ("three", 7), ("four", 6))], *[(f"m:{m}-0.10", "sunb", dict(x=-0.85 + 0.10 * (10 - u), z=2.55 + 0.05 * (10 - u)), 0.35) for m, u in (("one", 9), ("two", 8), ("three", 7), ("four", 6))], ("m:four+0.45", "dial", dict(look=0.0), 1.15), ("m:four+0.45", "sunb", dict(x=0.60, z=3.05), 1.15), ("m:two+0.0", "king", dict(arms=(-1.9, -0.45)), 0.3), ("m:ten-0.05", "king", dict(arms=(-2.5, 0.50)), 0.2), ("m:ten+0.0", "isa", dict(arms=(-2.5, 0.50)), 0.2), *hop("m:ten+0.0", "king", 4, 0.09, 0.14), *hop("m:ten+0.08", "isa", 4, 0.09, 0.14),
        # before he was out of the gate
        *place("b7-0.10", "gate", "isa", things=("staff", "gleam")), *who("b7-0.10", "isa", 0.0, -0.10, PI, s=0.92), *held("b7-0.10", "staff", "isa.L", 0.0, -0.02, 0.0, 0.92), ("b7-0.05", "isa", dict(y=0.55), 1.9), *[(f"b7+{0.0 + 0.28 * i:.2f}", "isa", dict(z=0.04 if i % 2 == 0 else 0.0), 0.27) for i in range(6)], *thing("b7-0.10", "gleam", 0.0, -0.5, 0.0, 1.2, 2.6, lit=0.0), ("m:before-0.3", "gleam", dict(z=1.35, lit=1.2), 0.8), ("m:before+0.3", "isa", dict(face=0.15, joy=1.0, head=(-0.25, 0, 0)), 0.45), ("m:before+0.9", "isa", dict(armR=(-2.2, 0.45)), 0.35),
        # fifteen more years
        *place("b8-0.10", "court", "pip", things=("sunb",)), *dial("b8-0.10", 0.0, 0.16, 1.3), *thing("b8-0.10", "sunb", 0.60, 3.4, 0.0, 1.0, 3.05), *pip("b8-0.10", 0.10, -0.50, -0.30, s=0.74), ("m:what-0.2", "pip", dict(face=0.15, look=0.2), 0.4), *hop("m:what+0.8", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.04, 0.9, 1.30), -90, 7, 7.6, 45, 0.10),
        ("m:isa-0.12", (-0.05, 0.2, 0.68), -90, 9, 4.6, 45, 0.10),
        ("b2-0.10", (0.05, -0.1, 0.86), -90, 5, 4.4, 45, 0.10),
        ("m:cried-0.12", (0.0, 0.3, 0.86), -90, 5, 3.7, 45, 0.10),
        ("b3-0.10", (0.0, 0.1, 0.92), -90, 4, 2.9, 46, 0.12),
        ("m:heard-0.12", (0.0, 0.0, 0.96), -90, 3, 4.4, 45, 0.10),
        ("m:years-0.12", (0.0, 0.1, 0.92), -90, 4, 3.0, 46, 0.10),
        ("b4-0.10", (0.0, 0.0, 0.92), -90, 4, 4.4, 45, 0.08),
        ("m:look-0.12", (0.05, -0.1, 0.86), -90, 5, 4.4, 45, 0.08),
        ("b5-0.10", (0.04, 0.3, 1.22), -90, 9, 7.4, 45, 0.08),
        ("b6-0.10", (0.0, -0.4, 0.94), -90, 3, 2.9, 46, 0.10),
        ("b7-0.10", (0.04, 0.3, 1.22), -90, 9, 7.4, 45, 0.10),
        ("b8-0.10", (0.0, 0.3, 1.02), -90, 4, 4.6, 45, 0.10),
        (None, (0.04, 0.1, 0.92), -90, 7, 6.2, 45, 0.14),
    ],
    sfx=[("m:back-0.7", "slide-down.wav", 0.09), ("m:god+0.0", "sparkle.wav", 0.10), *[(f"m:{m}-0.08", "clonk.wav", 0.10) for m in ("one", "two", "three", "four")], ("m:four+0.45", "power-up.wav", 0.07), ("m:ten-0.02", "sparkle.wav", 0.13), ("b7+0.0", "clonk.wav", 0.04)],
)

if __name__ == "__main__":
    stage.main(EP)

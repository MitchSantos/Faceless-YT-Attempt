"""Little Lamb Stories EP148: Jonah, the plant and the worm (Jonah 3:10 to 4:11). Family-friendly; God only as light."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(sand=("duA", "duB"), city=("gt", "hA", "hB"), sea=("wat",), out=())
WHO = ("jon", "kin", "c1", "c2", "kid", "pip")
THINGS = ("plt", "dry", "wrm", "sunb", "beamL", "heartA", "fsh", "gst", "cow", "dnk", "shp", "gts", "qst", "scr", "lfA", "ctF")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["wrm"]["vis"] > 0.5:
        up = st.state["wrm"]["ry"]
        st.P.worm_pose(st.A["wrm"]["root"], t, 1.0 - 0.7 * up, up)
        st.A["wrm"]["root"].rotation_euler = (0, 0, st.state["wrm"]["rz"])


def sand(t):
    return thing(t, "duA", -1.3, 2.0, 0.2, 1.5) + thing(t, "duB", 1.3, 2.4, -0.2, 1.7)


def far(t):
    """The city, small, on the horizon."""
    return thing(t, "ctF", -0.55, 3.6, 0.0, 0.62) + sand(t)


def city(t):
    return thing(t, "gt", 0.0, 1.35, 0.0, 1.0) + thing(t, "hA", -1.75, 2.3, 0.1, 1.4) + thing(t, "hB", 1.75, 2.3, -0.1, 1.4)


EP = dict(
    slug="plant", title="JONAH AND THE PLANT", ref="Jonah 4",
    verse=["\u201cAnd should not I spare Nineveh,", "that great city\u2026\u201d"],
    verse_ref="JONAH 4:11 (KJV)",
    vo=dict(
        text=("He cared more about a plant than about a whole city.\n"
              "You know Jonah. The one with the fish. God sent him to a big city, to tell the people to stop doing bad things.\n"
              "And they stopped! And God forgave them! And Jonah was... furious.\n"
              "\"I knew it!\" he said. \"I knew that you'd be kind to them!\"\n"
              "So he sat down outside the city. And it was hot. And God made a plant grow, to give him shade. And Jonah was so happy!\n"
              "And the next morning, along came a little worm. Crunch. Crunch. Crunch. And that was the end of the plant.\n"
              "\"My plant!\" said Jonah. \"I'm so angry, I could die!\"\n"
              "And God said, \"You didn't plant it. You didn't water it. And you're sad that it's gone.\"\n"
              "\"There are more than a hundred and twenty thousand people in that city. And a lot of animals. Shouldn't I care about them?\"\n"
              "And that's where the book stops. With a question. So... what would you say?"),
        beats=["He cared more about", "You know Jonah. The", "And they stopped! And", "\"I knew it!\" he", "So he sat down", "And the next morning,", "\"My plant!\" said Jonah.", "And God said, \"You", "\"There are more than", "And that's where the"],
        marks={"whole": "than about a whole", "fish": "The one with the fish", "sent": "God sent him", "forg": "And God forgave", "furi": "And Jonah was...", "fur": "furious.", "kind": "\"I knew that", "hot": "And it was hot", "grow": "And God made a plant", "happy": "And Jonah was so happy", "worm": "along came a little", "c1": "Crunch. Crunch. Crunch", "end": "And that was the end", "die": "\"I'm so angry", "water": "You didn't water", "gone": "And you're sad", "anim": "And a lot of animals", "should": "Shouldn't I care", "quest": "With a question", "say": "what would you say"},
        hold=3.6),
    music=dict(sad="m:end", resolve="b8"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b5-0.10", "morning", 0.04), ("b6-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("duA", "duB", "gt", "hA", "hB", "wat")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jon=dict(preset="man1", robe=(0.46, 0.38, 0.58), brows=True, s=0.0), kin=dict(preset="king", s=0.0), c1=dict(preset="woman3", brows=True, s=0.0), c2=dict(preset="man2", brows=True, s=0.0), kid=dict(preset="girl", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        duA=dict(kind="dune", vis=0.0), duB=dict(kind="dune", vis=0.0), gt=dict(kind="citygate", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), ctF=dict(kind="citygate", vis=0.0), wat=dict(kind="lake", vis=0.0), plt=dict(kind="shadeplant", vis=0.0), dry=dict(kind="shadeplant", vis=0.0, args=dict(dry=True)), wrm=dict(kind="worm", vis=0.0), sunb=dict(kind="sunball", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=22.0, a=0.07)), heartA=dict(kind="heart", vis=0.0), fsh=dict(kind="bigfish", vis=0.0), gst=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 5), (1.32, 6)))),
        cow=dict(kind="ox", vis=0.0), dnk=dict(kind="donkey", vis=0.0), shp=dict(kind="sheepflock", vis=0.0), gts=dict(kind="goat", vis=0.0), qst=dict(kind="word", vis=0.0, args=dict(text="?", size=0.85, col=(0.62, 0.08, 0.05), glow=0.10)), scr=dict(kind="scroll", vis=0.0), lfA=dict(kind="branch", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he cared more about a plant than about a whole city
        *place("0", "sand", "jon", things=("plt", "ctF", "heartA")), *far("0"), *thing("0", "plt", 0.10, 0.10, 0.0, 1.0), *who("0", "jon", 0.05, 0.05, 0.30, s=0.90, joy=1.0, arms=(-1.1, 0.35)), *thing("0", "heartA", -0.60, -0.10, 0.0, 0.0, 1.05), ("0.5", "heartA", dict(s=0.8), 0.3), ("m:whole-0.1", "jon", dict(face=1.0, head=(0.05, 0, 0.3)), 0.4), ("m:whole-0.05", "heartA", dict(s=0.0), 0.2),
        # you know Jonah, the one with the fish
        *place("b1-0.10", "sand", "jon"), *sand("b1-0.10"), *who("b1-0.10", "jon", 0.0, 0.0, 0.0, s=1.02),
        *place("m:fish-0.12", "sea", "jon", things=("fsh",)), *thing("m:fish-0.12", "wat", 0.0, 1.1), *thing("m:fish-0.12", "fsh", -0.25, 1.1, 0.15, 0.92, 0.06), *who("m:fish-0.12", "jon", 0.62, -0.55, -0.5, s=0.86, arms=(-0.75, 0.9)), ("m:fish+0.2", "fsh", dict(z=0.16), 0.5), ("m:fish+0.4", "jon", dict(head=(0, 0, 0.4)), 0.3),
        *place("m:sent-0.12", "city", "jon"), *city("m:sent-0.12"), *who("m:sent-0.12", "jon", -0.95, -0.45, PI2 - 0.2), ("m:sent-0.05", "jon", dict(x=0.05), 2.4), ("m:sent+2.4", "jon", dict(face=0.0, arms=(-1.7, 0.7)), 0.35), *[(f"m:sent+{2.8 + 0.25 * i:.2f}", "jon", dict(arms=(-1.3 if i % 2 else -1.8, 0.7)), 0.22) for i in range(5)],
        # and they stopped, and God forgave them. And Jonah was furious
        *place("b2-0.10", "city", "kin", "c1", "c2"), *city("b2-0.10"), *who("b2-0.10", "kin", 0.0, 0.10, 0.0, kneel=0.8, arms="pray", sad=0.6, head=(0.2, 0, 0)), *who("b2-0.10", "c1", -0.66, 0.05, 0.3, kneel=0.8, arms="pray", sad=0.6), *who("b2-0.10", "c2", 0.66, 0.05, -0.3, kneel=0.8, arms="pray", sad=0.6),
        *thing("m:forg-0.05", "beamL", 0.0, 0.65), *[(f"m:forg+{0.2 + 0.1 * i:.1f}", n, dict(kneel=0.0, sad=0.0, joy=1.0, arms=(-2.5, 0.15) if n == "kin" else (-2.3, 0.25)), 0.4) for i, n in enumerate(("kin", "c1", "c2"))],
        *place("m:furi-0.12", "sand", "jon"), *sand("m:furi-0.12"), *who("m:furi-0.12", "jon", 0.0, 0.0, 0.25, s=1.04, arms=(-1.2, -0.30), sad=0.3), ("m:fur-0.05", "jon", dict(face=-0.25, lean=0.08, sad=0.0), 0.15), *[(f"m:fur+{0.15 + 0.12 * i:.2f}", "jon", dict(z=0.05 if i % 2 == 0 else 0.0), 0.11) for i in range(6)],
        # I knew that you'd be kind to them
        *place("b3-0.10", "sand", "jon", things=("beamL",)), *sand("b3-0.10"), *thing("b3-0.10", "beamL", 0.45, 0.65), *who("b3-0.10", "jon", -0.15, 0.0, 0.45, s=1.0, armL=(-2.3, 0.3), head=(-0.22, 0, 0)), *[(f"b3+{0.1 + 0.2 * i:.1f}", "jon", dict(armL=(-1.9 if i % 2 else -2.4, 0.3)), 0.18) for i in range(7)], ("m:kind-0.05", "jon", dict(arms=(-1.5, 0.8)), 0.25), ("m:kind+0.9", "jon", dict(arms=(-1.2, -0.30), face=-0.4, head=(0, 0, 0)), 0.3),
        # he sat down outside the city, and it was hot
        *place("b4-0.10", "sand", "jon", things=("ctF",)), *far("b4-0.10"), *who("b4-0.10", "jon", 0.10, 0.05, 0.40, arms=(-1.2, -0.30)), ("b4+0.4", "jon", dict(kneel=0.95), 0.4), *thing("m:hot-0.1", "sunb", 0.62, 3.2, 0.0, 0.2, 2.35), ("m:hot-0.05", "sunb", dict(s=1.05), 0.3), ("m:hot+0.2", "jon", dict(arms=(-2.45, -0.15), sad=0.8, head=(0.1, 0, 0)), 0.3),
        # and God made a plant grow
        *place("m:grow-0.12", "sand", "jon", things=("plt",)), *sand("m:grow-0.12"), *who("m:grow-0.12", "jon", 0.05, 0.05, 0.25, kneel=0.95, sad=0.4, arms=(-1.2, -0.30)), *thing("m:grow-0.12", "plt", 0.10, 0.36, 0.0, 0.02), ("m:grow+0.1", "plt", dict(s=1.0), 2.0), ("m:grow+0.9", "jon", dict(head=(-0.20, 0, -0.3), sad=0.0), 0.4), ("m:happy-0.1", "jon", dict(joy=1.0, arms=(-0.75, 0.9), head=(0, 0, 0)), 0.3), *[(f"m:happy+{0.2 + 0.3 * i:.1f}", "jon", dict(head=(0, 0.16 if i % 2 else -0.16, 0)), 0.28) for i in range(4)],
        # along came a little worm. Crunch
        *place("b5-0.10", "sand", things=("plt", "wrm")), *sand("b5-0.10"), *thing("b5-0.10", "plt", 0.10, 0.10, 0.0, 1.0), *thing("b5-0.10", "wrm", -0.42, 0.05, 0.0, 1.5), ("m:worm-0.1", "wrm", dict(x=0.30), 2.2),
        *place("m:c1-0.12", "sand", things=("plt", "wrm")), *sand("m:c1-0.12"), *thing("m:c1-0.12", "plt", 0.10, 0.10, 0.0, 1.0), *thing("m:c1-0.12", "wrm", 0.26, 0.05, 0.0, 1.5, 0.0, ry=0.7), *[k for i in range(3) for k in ((f"m:c1+{0.02 + 0.45 * i:.2f}", "wrm", dict(ry=1.0), 0.10), (f"m:c1+{0.16 + 0.45 * i:.2f}", "wrm", dict(ry=0.7), 0.12), (f"m:c1+{0.05 + 0.45 * i:.2f}", "plt", dict(rz=0.10), 0.08), (f"m:c1+{0.17 + 0.45 * i:.2f}", "plt", dict(rz=-0.04), 0.10))],
        *place("m:end-0.12", "sand", things=("dry", "wrm", "lfA")), *sand("m:end-0.12"), *thing("m:end-0.12", "dry", -0.15, 0.10, 0.0, 1.10), *thing("m:end-0.12", "wrm", 0.30, -0.45, 0.0, 1.5, 0.0, ry=1.0), ("m:end-0.12", "lfA", dict(vis=0.0), 0.01),
        # my plant!
        *place("b6-0.10", "sand", "jon", things=("dry",)), *sand("b6-0.10"), *thing("b6-0.10", "dry", 0.25, 0.25, 0.0, 1.0), *who("b6-0.10", "jon", -0.35, 0.0, 0.45, s=1.0, arms=(-2.6, 0.5), sad=1.0), ("b6+0.8", "jon", dict(kneel=0.8, arms=(-2.1, -0.28)), 0.4), ("m:die-0.05", "jon", dict(kneel=0.0, arms=(-1.2, -0.30), sad=0.4, face=-0.3), 0.3), *shake("m:die+0.4", "jon", 6),
        # you didn't plant it, you didn't water it
        *place("b7-0.10", "sand", "jon", things=("dry", "beamL")), *sand("b7-0.10"), *thing("b7-0.10", "dry", 0.32, 0.30, 0.0, 1.0), *thing("b7-0.10", "beamL", 0.45, 0.85), *who("b7-0.10", "jon", -0.40, 0.0, 0.70, s=0.98, arms=(-1.2, -0.30)), ("m:water-0.1", "jon", dict(arms=(-0.4, 0.2), head=(0.12, 0, 0)), 0.4), ("m:gone-0.05", "jon", dict(sad=1.0, head=(0.32, 0, 0)), 0.4),
        # more than a hundred and twenty thousand people
        *place("b8-0.10", "city", "kid", things=("gst",)), *city("b8-0.10"), *thing("b8-0.10", "gst", 0.0, 0.0), *who("b8-0.10", "kid", 0.0, -0.45, 0.0, s=1.0, joy=1.0, armL=(-2.4, 0.3)), *[(f"b8+{0.2 + 0.22 * i:.2f}", "kid", dict(armL=(-2.4, 0.1 if i % 2 else 0.6)), 0.2) for i in range(10)],
        *place("m:anim-0.12", "city", things=("cow", "dnk", "shp", "gts")), *city("m:anim-0.12"), *thing("m:anim-0.12", "cow", -0.38, 0.42, 0.25, 0.85), *thing("m:anim-0.12", "dnk", 0.42, 0.50, -0.25, 0.92), *thing("m:anim-0.12", "shp", 0.0, -0.55, 0.0, 0.62), ("m:anim-0.12", "gts", dict(vis=0.0), 0.01),
        *place("m:should-0.12", "sand", "jon", things=("ctF", "beamL")), *far("m:should-0.12"), *thing("m:should-0.12", "beamL", -0.45, 3.0), *who("m:should-0.12", "jon", 0.30, 0.0, PI - 0.9, s=0.96, arms=(-0.1, 0.16)), ("m:should+0.4", "jon", dict(head=(0.12, 0, 0)), 0.4),
        # that's where the book stops, with a question
        *place("b9-0.10", "sand", "jon", "pip"), *sand("b9-0.10"), *who("b9-0.10", "jon", -0.50, 0.10, 0.15, s=0.92, arms=(-0.1, 0.16)), *pip("b9-0.10", 0.42, -0.30, -0.5, s=0.72), *thing("m:quest-0.1", "qst", 0.0, 0.0, 0.0, 0.05, 1.42), ("m:quest-0.05", "qst", dict(s=1.0), 0.25), ("m:say-0.3", "pip", dict(face=0.0), 0.35), ("m:say-0.3", "jon", dict(face=0.0, armL=(-2.05, -0.22)), 0.35), *nod("m:say+0.5", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.96), -90, 5, 4.6, 45, 0.05),
        ("m:fish-0.12", (0.0, 0.0, 0.98), -90, 5, 3.8, 45, 0.05),
        ("m:sent-0.12", (0.0, 0.2, 0.80), -90, 7, 5.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.2, 1.05), -90, 5, 5.4, 45, 0.05),
        ("m:furi-0.12", (0.0, 0.1, 0.94), -90, 5, 4.8, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.00), -90, 5, 3.5, 45, 0.05),
        ("b4-0.10", (0.05, 0.0, 1.05), -90, 4, 4.4, 45, 0.05),
        ("m:grow-0.12", (0.0, 0.1, 1.02), -90, 5, 5.0, 45, 0.05),
        ("b5-0.10", (0.05, 0.1, 0.92), -90, 5, 4.6, 45, 0.05),
        ("m:c1-0.12", (0.18, 0.1, 0.36), -90, 7, 2.6, 45, 0.04),
        ("m:end-0.12", (0.40, 0.1, 0.42), -90, 7, 2.5, 45, 0.04),
        ("b6-0.10", (0.05, 0.0, 0.50), -90, 8, 3.4, 45, 0.05),
        ("b7-0.10", (0.05, 0.0, 0.92), -90, 5, 4.4, 45, 0.05),
        ("b8-0.10", (0.05, 0.1, 0.94), -90, 5, 4.5, 45, 0.05),
        ("m:anim-0.12", (0.0, 0.2, 0.98), -90, 8, 5.2, 45, 0.05),
        ("m:should-0.12", (0.0, 0.1, 0.78), -90, 8, 5.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.2, 1.10), -90, 5, 5.0, 45, 0.05),
        (None, (0.0, 0.0, 0.87), -90, 6, 4.4, 45, 0.06),
    ],
    sfx=[("m:fish+0.2", "splash.wav", 0.05), ("m:fur-0.02", "stomp.wav", 0.05), ("m:grow+0.1", "slide-down.wav", 0.03), *[(f"m:c1+{0.02 + 0.45 * i:.2f}", "clonk.wav", 0.05) for i in range(3)], ("m:quest-0.05", "ding.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

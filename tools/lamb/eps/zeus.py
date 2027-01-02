"""Little Lamb Stories EP139: they thought he was Zeus (Acts 14:8-18). Family-friendly: the oxen go home with their flowers on."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(city=("gt",), street=("hA", "hB"), field=("rkA", "ol"), out=())
WHO = ("pau", "bar", "man", "pri", "f1", "f2", "f3", "pip")
THINGS = ("mt", "folk", "blt", "whl", "oxA", "oxB", "wrA", "wrB", "trP", "trB", "rnA", "clA", "gbA", "lfA", "heartA", "wrP", "stp")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])


def city(t):
    return thing(t, "gt", 0.0, 1.5)


def street(t):
    return thing(t, "hA", -1.25, 2.6, 0.24, 1.40) + thing(t, "hB", 1.35, 2.8, -0.26, 1.40)


def field(t):
    return thing(t, "rkA", -1.40, 2.0, 0.4, 1.1) + thing(t, "ol", 1.35, 2.2, 0.0, 1.2)


EP = dict(
    slug="zeus", title="THEY THOUGHT HE WAS ZEUS", ref="Acts 14",
    verse=["\u201cSirs, why do ye", "these things? We also", "are men\u2026\u201d"],
    verse_ref="ACTS 14:15 (KJV)",
    vo=dict(
        text=("He helped one man. And the whole city thought that he was a god.\n"
              "Paul and Barnabas came to a new city. And there was a man there, who had never walked.\n"
              "And Paul looked at him. And he said, out loud, \"Stand up!\" And he jumped up! And he walked!\n"
              "And the people went crazy! \"The gods have come down! And they look like people!\"\n"
              "\"That one's Zeus! And the other one's Hermes, because he does all the talking!\"\n"
              "And here came the priest, with bulls! And with flowers! And it was all for them!\n"
              "And do you know what they did? They tore their clothes. And they ran into the crowd. \"Stop! We're just people! We're just like you!\"\n"
              "\"We came to tell you about the real God. He gives you the rain. And your food. And he makes your heart glad.\"\n"
              "And even then, they could hardly stop them.\n"
              "What would you do... if everybody thought that you were that great?"),
        beats=["He helped one man.", "Paul and Barnabas came", "And Paul looked at", "And the people went", "\"That one's Zeus! And", "And here came the", "And do you know", "\"We came to tell", "And even then, they", "What would you do..."],
        marks={"city0": "And the whole city", "man": "And there was a man", "stand": "\"Stand up", "jump": "And he jumped", "walk": "And he walked!", "gods": "\"The gods have", "people": "And they look", "herm": "And the other", "talk": "because he does", "bulls": "with bulls", "flow": "And with flowers", "them": "And it was all", "tore": "They tore", "ran": "And they ran", "stop": "\"Stop!", "just": "We're just people", "like": "We're just like", "rain": "He gives you the rain", "food": "And your food", "heart": "And he makes", "every": "if everybody", "great": "that you were"},
        hold=3.6),
    music=dict(sad="b6", resolve="m:heart"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:rain-0.12", "dusk", 0.04), ("m:food-0.12", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("b4+0.05", "m:herm-0.10", "\"ZEUS!\""), ("m:herm+0.0", "m:talk+0.6", "\"HERMES!\"")],
    clip_ok=[(n, "*") for n in THINGS + ("gt", "hA", "hB", "rkA", "ol")],
    touch=[("pau", "bar"), ("f1", "f2"), ("f2", "f3"), ("f1", "f3"), ("pri", "f1")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        pau=dict(preset="man4", robe=(0.34, 0.42, 0.50), beard=True, brows=True, s=0.0), bar=dict(preset="man4", robe=(0.52, 0.20, 0.15), hair=(0.32, 0.18, 0.09), beard=True, brows=True, h=1.12, s=0.0), man=dict(preset="man4", robe=(0.32, 0.44, 0.28), hair=(0.12, 0.08, 0.06), beard=False, brows=True, s=0.0), pri=dict(preset="elder", robe=(0.88, 0.84, 0.76), cloth=None, sash="gold", brows=True, s=0.0), f1=dict(preset="man1", s=0.0), f2=dict(preset="woman1", s=0.0), f3=dict(preset="man2", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        gt=dict(kind="gate", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), mt=dict(kind="mat", vis=0.0), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.76, gap=0.50)), blt=dict(kind="bolt", vis=0.0), whl=dict(kind="winghat", vis=0.0), oxA=dict(kind="ox", vis=0.0), oxB=dict(kind="ox", vis=0.0, args=dict(col=(0.40, 0.24, 0.16))), wrA=dict(kind="wreath", vis=0.0, args=dict(r=0.24)), wrB=dict(kind="wreath", vis=0.0, args=dict(r=0.24)), wrP=dict(kind="wreath", vis=0.0), trP=dict(kind="robetear", vis=0.0), trB=dict(kind="robetear", vis=0.0), rnA=dict(kind="rain", vis=0.0, loop=(-0.22, -1.0, 0.25)), clA=dict(kind="cloud", vis=0.0), gbA=dict(kind="grapebasket", vis=0.0), lfA=dict(kind="loaves", vis=0.0), heartA=dict(kind="heart", vis=0.0), stp=dict(kind="heart", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the whole city thought that he was a god
        *place("0", "city", "bar", "man", things=("folk",)), *city("0"), *who("0", "bar", 0.10, -0.10, 0.0, s=1.02), *who("0", "man", -0.66, 0.15, 0.5, joy=1.0, arms=(-2.4, 0.4)), *hop("0.1", "man", 5, 0.12, 0.16), *thing("0", "folk", 0.0, 1.0, look=0.0), ("m:city0-0.1", "folk", dict(look=1.0), 0.2), ("m:city0+0.3", "bar", dict(head=(0, 0, 0.5)), 0.3), ("m:city0+1.0", "bar", dict(head=(0, 0, -0.5)), 0.3),
        # Paul and Barnabas came to a new city
        *place("b1-0.10", "city", "pau", "bar"), *city("b1-0.10"), *who("b1-0.10", "pau", -0.95, -0.10, PI2 - 0.5), *who("b1-0.10", "bar", -1.45, 0.25, PI2 - 0.5), ("b1-0.05", "pau", dict(x=0.35), 2.8), ("b1-0.05", "bar", dict(x=-0.25), 2.8),
        *place("m:man-0.12", "city", "man", things=("mt",)), *city("m:man-0.12"), *thing("m:man-0.12", "mt", 0.0, 0.0, 0.0, 0.92), *who("m:man-0.12", "man", 0.0, 0.0, 0.0, kneel=1.0, sad=0.5, head=(0.15, 0, 0)), ("m:man+0.9", "man", dict(head=(-0.15, 0, 0.4), sad=0.0), 0.4),
        # stand up!
        *place("b2-0.10", "city", "man", "pau", things=("mt",)), *city("b2-0.10"), *thing("b2-0.10", "mt", -0.36, 0.0, 0.0, 0.92), *who("b2-0.10", "man", -0.36, 0.0, PI2 - 0.55, kneel=1.0, head=(-0.22, 0, 0)), *who("b2-0.10", "pau", 0.46, 0.0, -PI2 + 0.55, head=(0.15, 0, 0)), ("m:stand-0.1", "pau", dict(armR=(-2.0, 0.10)), 0.25), ("m:jump-0.1", "man", dict(kneel=0.0, z=0.30, arms=(-2.5, 0.5), joy=1.0), 0.28), ("m:jump+0.2", "man", dict(z=0.0), 0.2), ("m:walk-0.05", "man", dict(x=-0.62, y=-0.55, face=0.0, arms=(-0.8, 0.8)), 0.6), *hop("m:walk+0.6", "man", 3, 0.10, 0.16),
        # the gods have come down!
        *place("b3-0.10", "city", "f1", "f2", "f3", things=("folk",)), *city("b3-0.10"), *thing("b3-0.10", "folk", 0.0, 0.95, look=1.0), *who("b3-0.10", "f1", -0.62, 0.0, 0.3, arms=(-2.5, 0.5), joy=1.0), *who("b3-0.10", "f2", 0.0, 0.20, 0.0, arms=(-2.2, -0.30), joy=1.0), *who("b3-0.10", "f3", 0.62, 0.0, -0.3, arms=(-2.5, 0.5), joy=1.0), *hop("b3+0.0", "f1", 8, 0.10, 0.16), *hop("b3+0.1", "f3", 8, 0.10, 0.16), ("m:people-0.1", "f2", dict(armL=(-1.5, 0.2), armR="down"), 0.3), ("m:people+0.0", "f1", dict(arms=(-0.8, 0.6), head=(0, 0.14, 0)), 0.3),
        # Zeus, and Hermes
        *place("b4-0.10", "street", "bar"), *street("b4-0.10"), *who("b4-0.10", "bar", 0.0, 0.0, 0.0, s=1.02), *thing("b4+0.15", "blt", 0.0, -0.05, 0.0, 0.05, 1.92), ("b4+0.2", "blt", dict(s=0.85), 0.22), ("b4+0.4", "bar", dict(head=(-0.22, 0, 0.0), arms=(-0.7, 0.7)), 0.35),
        *place("m:herm-0.12", "street", "pau"), *street("m:herm-0.12"), *who("m:herm-0.12", "pau", 0.0, 0.0, 0.0, s=1.02, arms=(-1.1, 0.5)), *held("m:herm+0.2", "whl", "pau.robe", 0.0, 0.0, 1.50, 0.80), ("m:herm+0.25", "whl", dict(z=0.99), 0.22), *[(f"m:talk+{0.18 * i:.2f}", "pau", dict(armL=(-1.5, 0.3) if i % 2 == 0 else (-0.9, 0.6), armR=(-0.9, 0.6) if i % 2 == 0 else (-1.5, 0.3)), 0.16) for i in range(7)],
        # here came the priest, with bulls and flowers
        *place("b5-0.10", "city", "pri", things=("folk",)), *city("b5-0.10"), *thing("b5-0.10", "folk", 0.0, 1.0, look=1.0), *who("b5-0.10", "pri", -0.75, 0.0, PI2 - 0.45, arms=(-1.0, 0.5), joy=0.6), ("b5-0.05", "pri", dict(x=0.10), 1.6),
        *place("m:bulls-0.12", "city", "pri", things=("oxA", "oxB", "wrA", "wrB")), *city("m:bulls-0.12"), *thing("m:bulls-0.12", "oxA", -0.36, 0.55, 0.20, 0.92), *thing("m:bulls-0.12", "oxB", 0.42, 0.70, -0.20, 0.92), *who("m:bulls-0.12", "pri", 0.0, 0.95, 0.0, joy=0.6, arms=(-2.75, 0.62)),
        # he holds up a wreath in each hand and tosses them over the two heads
        *thing("m:bulls-0.12", "wrA", -0.42, 0.79, 0.2, 1.0, 1.10), *thing("m:bulls-0.12", "wrB", 0.42, 0.79, -0.2, 1.0, 1.10),
        ("m:flow-0.18", "pri", dict(armL=(-1.7, 0.45)), 0.16), ("m:flow-0.16", "wrA", dict(x=-0.256, y=0.036, z=1.42), 0.22), ("m:flow+0.06", "wrA", dict(z=0.78, rx=0.25), 0.18), ("m:flow+0.24", "wrA", dict(x=-0.287, y=0.189, z=0.68, rx=1.07, s=0.88), 0.18),
        ("m:flow+0.10", "pri", dict(armR=(-1.7, 0.45)), 0.16), ("m:flow+0.12", "wrB", dict(x=0.316, y=0.186, z=1.42), 0.22), ("m:flow+0.34", "wrB", dict(z=0.78, rx=0.25), 0.18), ("m:flow+0.52", "wrB", dict(x=0.347, y=0.339, z=0.68, rx=1.07, s=0.88), 0.18),
        *place("m:them-0.12", "city", "pau", "bar", things=("folk",)), *city("m:them-0.12"), *thing("m:them-0.12", "folk", 0.0, 1.05, look=1.0), *who("m:them-0.12", "pau", -0.34, 0.0, PI2 - 0.4, head=(0, 0, 0)), *who("m:them-0.12", "bar", 0.36, 0.0, -PI2 + 0.4), ("m:them+0.5", "pau", dict(face=0.0, arms=(-2.2, -0.30)), 0.3), ("m:them+0.6", "bar", dict(face=0.0, arms=(-0.8, 0.8)), 0.3),
        # they tore their clothes, and they ran into the crowd
        *place("b6-0.10", "city", "pau", "bar"), *city("b6-0.10"), *who("b6-0.10", "pau", -0.40, 0.0, 0.2, arms=(-1.75, -0.42)), *who("b6-0.10", "bar", 0.40, 0.0, -0.2, arms=(-1.75, -0.42)), ("m:tore+0.1", "pau", dict(arms=(-1.3, 0.55)), 0.2), ("m:tore+0.15", "bar", dict(arms=(-1.3, 0.55)), 0.2), *held("m:tore+0.18", "trP", "pau.robe", 0.0, 0.0, 0.0, 1.0), *held("m:tore+0.23", "trB", "bar.robe", 0.0, -0.012, 0.02, 1.10),
        *place("m:ran-0.12", "city", "pau", "bar", things=("folk", "trP", "trB")), *city("m:ran-0.12"), *thing("m:ran-0.12", "folk", 0.0, 1.05, look=0.6), *who("m:ran-0.12", "pau", -1.6, 0.05, PI2 - 0.4, arms=(-1.5, 0.7)), *who("m:ran-0.12", "bar", 1.6, 0.05, -PI2 + 0.4, arms=(-1.5, 0.7)), *held("m:ran-0.12", "trP", "pau.robe", 0.0, 0.0, 0.0, 1.0), *held("m:ran-0.12", "trB", "bar.robe", 0.0, -0.012, 0.02, 1.10), ("m:ran-0.05", "pau", dict(x=-0.36), 0.8), ("m:ran-0.05", "bar", dict(x=0.40), 0.8), ("m:stop-0.1", "pau", dict(face=0.0, arms=(-1.6, 0.35)), 0.2), ("m:stop-0.05", "bar", dict(face=0.0, arms=(-1.6, 0.35)), 0.2), ("m:stop+0.0", "folk", dict(look=0.0), 0.2), *shake("m:stop+0.2", "pau", 5, 0.26, 0.13), ("m:just-0.05", "pau", dict(armL=(-1.9, -0.32), armR="down"), 0.3), ("m:just+0.1", "bar", dict(armR=(-1.9, -0.32), armL="down"), 0.3), ("m:like+0.0", "pau", dict(arms=(-0.8, 0.8)), 0.3),
        # the real God gives you the rain, and your food, and he makes your heart glad
        *place("b7-0.10", "city", "bar", things=("folk", "trB")), *city("b7-0.10"), *thing("b7-0.10", "folk", 0.0, 1.05, look=0.0), *who("b7-0.10", "bar", 0.0, 0.0, 0.0, s=1.0, armL=(-1.2, 0.4)), *held("b7-0.10", "trB", "bar.robe", 0.0, -0.012, 0.02, 1.10), ("b7+1.4", "bar", dict(armL=(-2.5, 0.25), head=(-0.18, 0, 0)), 0.4),
        *place("m:rain-0.12", "field", "f1", things=("rnA", "clA")), *field("m:rain-0.12"), *thing("m:rain-0.12", "rnA", 0.0, 0.4), *thing("m:rain-0.12", "clA", 0.0, 1.4, 0.0, 1.25, 2.05), *who("m:rain-0.12", "f1", 0.0, 0.0, 0.0, arms=(-1.6, 0.7), head=(-0.25, 0, 0), joy=0.8),
        *place("m:food-0.12", "field", "f1", "f2", things=("gbA", "lfA")), *field("m:food-0.12"), *who("m:food-0.12", "f1", -0.44, 0.15, 0.3, joy=0.8, arms=(-0.8, 0.4)), *who("m:food-0.12", "f2", 0.44, 0.15, -0.3, joy=0.8), *thing("m:food-0.12", "gbA", 0.22, -0.42, 0.0, 1.25), *thing("m:food-0.12", "lfA", -0.32, -0.42, 0.0, 1.35), *thing("m:heart+0.2", "heartA", 0.0, 0.0, 0.0, 0.05, 1.42), ("m:heart+0.25", "heartA", dict(s=0.9), 0.3), ("m:heart+0.3", "f1", dict(arms=(-2.4, 0.4), joy=1.0), 0.3), ("m:heart+0.4", "f2", dict(arms=(-2.4, 0.4), joy=1.0), 0.3),
        # they could hardly stop them
        *place("b8-0.10", "city", "pau", "pri", things=("oxA", "folk", "wrA")), *city("b8-0.10"), *thing("b8-0.10", "folk", 0.0, 1.35, look=1.0), *who("b8-0.10", "pau", -0.48, 0.0, PI2 - 0.35, arms=(-1.55, 0.10), lean=0.15), *thing("b8-0.10", "oxA", 0.46, 0.05, -PI2 + 0.25, 0.92), *thing("b8-0.10", "wrA", 0.103, -0.041, -PI2 + 0.25, 0.88, 0.68), ("b8-0.08", "wrA", dict(rx=1.07), 0.0), *who("b8-0.10", "pri", 0.75, 0.70, -0.6, arms=(-1.6, 0.4), joy=0.6), ("b8+0.3", "oxA", dict(x=0.36), 0.5), ("b8+0.3", "wrA", dict(x=0.003), 0.5), ("b8+0.3", "pau", dict(x=-0.60), 0.5), ("b8+1.2", "oxA", dict(x=0.50), 0.4), ("b8+1.2", "wrA", dict(x=0.143), 0.4), ("b8+1.2", "pau", dict(x=-0.44), 0.4), ("b8+1.8", "oxA", dict(x=0.38), 0.4), ("b8+1.8", "wrA", dict(x=0.023), 0.4), ("b8+1.8", "pau", dict(x=-0.56), 0.4),
        # what would you do?
        *place("b9-0.10", "city", "pip", things=("folk", "wrP")), *city("b9-0.10"), *thing("b9-0.10", "folk", 0.0, 1.45, look=0.0), ("m:every-0.1", "folk", dict(look=1.0), 0.2), *pip("b9-0.10", 0.0, -0.35, 0.0, s=0.75), ("b9-0.10", "wrP", dict(s=0.0), 0.04), *thing("m:great-0.50", "wrP", 0.0, -0.46, 0.0, 0.0, 1.5), ("m:great-0.44", "wrP", dict(s=0.95), 0.14), ("m:great-0.3", "wrP", dict(z=0.62), 0.3), ("m:great+0.3", "pip", dict(look=0.35), 0.25),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.98), -90, 6, 4.8, 45, 0.06),
        ("m:man-0.12", (0.0, 0.1, 0.94), -90, 6, 4.8, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.80), -90, 7, 4.0, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 0.92), -90, 6, 4.8, 45, 0.05),
        ("b4-0.10", (0.0, 0.1, 0.96), -90, 7, 5.0, 45, 0.05),
        ("m:herm-0.12", (0.0, 0.0, 1.18), -90, 4, 4.3, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 1.06), -90, 4, 3.9, 45, 0.05),
        ("m:bulls-0.12", (0.0, 0.1, 0.96), -90, 6, 4.8, 45, 0.04),
        ("m:them-0.12", (0.0, 0.2, 0.92), -90, 8, 5.2, 45, 0.05),
        ("b6-0.10", (0.0, 0.1, 0.96), -90, 6, 4.8, 45, 0.04),
        ("m:ran-0.12", (0.0, 0.0, 0.92), -90, 5, 4.2, 45, 0.05),
        ("b7-0.10", (0.0, 0.1, 0.94), -90, 6, 4.8, 45, 0.05),
        ("m:rain-0.12", (0.0, 0.1, 0.96), -90, 5, 4.6, 45, 0.05),
        ("m:food-0.12", (0.0, 0.1, 1.10), -90, 5, 5.2, 45, 0.04),
        ("b8-0.10", (0.0, 0.1, 0.94), -90, 6, 4.6, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 0.92), -90, 7, 5.2, 45, 0.05),
        (None, (0.0, 0.0, 0.72), -90, 7, 4.3, 45, 0.06),
    ],
    sfx=[("m:city0+0.0", "crowd_shout.wav", 0.05), ("m:jump+0.0", "boing.wav", 0.06), ("b3+0.0", "crowd_shout.wav", 0.06), ("b4+0.2", "ding.wav", 0.06), ("m:herm+0.4", "ding.wav", 0.06), ("m:bulls+0.0", "stomp.wav", 0.05), ("m:rain+0.0", "rain_short.wav", 0.07), ("m:heart+0.25", "sparkle.wav", 0.07), ("m:great+0.0", "boing.wav", 0.04)],
)

if __name__ == "__main__":
    stage.main(EP)

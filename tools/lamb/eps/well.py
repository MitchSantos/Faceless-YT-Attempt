"""Little Lamb Stories EP46: the woman at the well (John 4:3-42). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(well=("well",), town=("h1", "h2"), plain=(), dry=())
WHO = ("woman", "jesus", "a1", "a2", "c1", "c2", "c3", "c4", "c5", "c6", "pip")
THINGS = ("jar", "seat", "spring", "blooms", "blooms2", "gleam", "sun1")
place = places(SETS, WHO, THINGS)
WX, WY = 0.42, 0.10                          # the well


def well(t, x=WX, y=WY):
    return thing(t, "well", x, y)


def jar_on(t):
    """The jar rides on her head."""
    return thing(t, "jar", 0.0, 0.045, 0.0, 0.52, 1.245, hold="woman.robe")


def jesus(t, x=-0.52, y=0.05, face=0.35, **ch):
    """He sits on a stone by the well."""
    return who(t, "jesus", x, y, face, s=0.96, **dict(dict(kneel=0.62, z=0.10, arms=(-0.55, 0.02)), **ch)) + thing(t, "seat", x, y + 0.10)


def water(st, t):
    a = st.A["spring"]["root"]
    if st.state["spring"]["vis"] >= 0.5:
        st.P.spring_pose(a, t, 1.0, h=0.85, r=0.40)


EP = dict(
    slug="well", title="THE WOMAN AT THE WELL", ref="John 4",
    verse=["\u201cCome, see a man, which told me", "all things that ever I did:", "is not this the Christ?\u201d"],
    verse_ref="JOHN 4:29 (KJV)",
    vo=dict(
        text=("She came to the well at noon. Alone. In the hottest part of the day.\n"
              "But somebody was already sitting there. And he asked her, \"Will you give me a drink?\"\n"
              "She almost dropped her jar. In those days, Jews and Samaritans didn't even talk to each other.\n"
              "Jesus said, \"If you knew who was asking you... you would ask me. And I would give you living water. You would never be thirsty again.\"\n"
              "\"Sir... give me that water!\"\n"
              "\"Go and call your husband.\"\n"
              "\"I have no husband.\"\n"
              "\"That's true,\" he said. \"You have had five.\"\n"
              "He knew everything she had ever done. And he was still sitting there. Still talking to her.\n"
              "\"I know the Messiah is coming,\" she said. And Jesus told her... \"I am he.\"\n"
              "She left her jar right there, and ran back to town. \"Come and see! He told me everything I ever did!\"\n"
              "And the people came out to meet him.\n"
              "She came for one jar of water... and she forgot the jar.\n"
              "What would you ask him, if he sat down next to you?"),
        beats=["She came to", "But somebody", "She almost", "Jesus said", "\"Sir", "\"Go and", "\"I have no", "\"That's true", "He knew", "\"I know", "She left", "And the people", "She came for", "What would you ask"],
        marks={"noon": "at noon", "alone": "Alone", "hot": "the hottest", "already": "already", "asked": "he asked", "drink": "a drink", "dropped": "dropped", "days": "In those", "talk": "even talk", "knew": "you knew", "ask": "would ask", "living": "living water", "never": "never be", "again": "again", "give": "give me that", "call": "Go and", "nohus": "no husband", "true": "That's", "five": "had five",
               "knew2": "everything she", "still": "still sitting", "talking": "Still talking", "messiah": "Messiah", "told": "And Jesus told", "iam": "I am he", "left": "left her", "ran": "ran back", "come": "Come and", "told2": "He told", "people": "people came", "one": "one jar", "forgot": "forgot", "what": "What would", "sat": "sat down"},
        hold=3.6),
    music=dict(sad="m:nohus", resolve="m:iam"),
    card_y=150, endcard_at="b13-0.1",
    push=False, hands=False,
    mood=[("0", "firstlight", 0.04), ("b1-0.10", "story", 0.04), ("m:living-0.40", "morning", 0.04), ("b4-0.10", "story", 0.04), ("b8-0.10", "dusk", 0.04), ("m:still-0.35", "story", 1.2), ("m:told-0.10", "firstlight", 0.8), ("b10-0.10", "story", 0.04)],
    labels=[("m:five-0.05", "m:five+0.95", "FIVE")],
    clip_ok=[(n, "*") for n in ("well", "jar", "seat", "spring", "blooms", "blooms2", "gleam")],
    set=dict(road=False, hills=8, stones=9, trees=[(-3.6, 2.7, 0.9), (3.7, 2.9, 0.85)], sun=None, clouds=[(1.6, 4.1, 5.0, 0.8), (-1.6, 4.1, 5.5, 0.7)], clear=[(-2.6, 2.6, -2.6, 2.5)], decor=[("mound", dict(at=(-2.0, 3.55), w=2.3, d=0.85, h=0.55)), ("mound", dict(at=(0.1, 3.75), w=2.0, d=0.8, h=0.42)), ("mound", dict(at=(2.1, 3.5), w=2.2, d=0.85, h=0.60))]),
    cast=dict(
        woman=dict(preset="woman3", robe=(0.70, 0.33, 0.27), cloth=(0.93, 0.80, 0.52), brows=True),
        jesus=dict(preset="jesus", s=0.0), a1=dict(preset="man1", brows=True, s=0.0), a2=dict(preset="man3", robe=(0.62, 0.40, 0.22), brows=True, s=0.0),
        c1=dict(preset="man2", beard=True, s=0.0), c2=dict(preset="woman2", s=0.0), c3=dict(preset="elder", s=0.0), c4=dict(preset="boy", brows=True, s=0.0), c5=dict(preset="man3", s=0.0), c6=dict(preset="girl", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        well=dict(kind="well", x=WX, y=WY, vis=0.0, args=dict(pail=False)), jar=dict(kind="jar", vis=0.0), seat=dict(kind="pillowrock", vis=0.0, args=dict(lx=0.66, ly=0.58, h=0.17)),
        spring=dict(kind="spring", vis=0.0), blooms=dict(kind="lilies", vis=0.0, args=dict(count=11, w=1.5, d=0.40, h=0.30)), blooms2=dict(kind="lilies", vis=0.0, args=dict(count=12, w=1.7, d=0.35, h=0.24)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.42, count=30, size=0.4)), sun1=dict(kind="sunball", x=-0.40, y=3.6, z=3.35, vis=0.0, args=dict(r=0.42)),
        h1=dict(kind="house", x=-0.85, y=1.15, vis=0.0, args=dict(w=1.35, d=1.0, h=1.15)), h2=dict(kind="house", x=0.98, y=1.45, vis=0.0, args=dict(w=1.45, d=1.0, h=1.42, wall="wall2")),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=20.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # noon, alone
        *place("0", "well", "woman", things=("jar", "sun1")), *well("0", 0.62, 0.15), *who("0", "woman", -0.82, -0.35, PI2 - 0.25, armL=(-2.75, 0.10), sad=0.5), *jar_on("0"), ("0.05", "woman", dict(x=-0.30, y=-0.30), 2.4), ("m:alone-0.1", "woman", dict(head=(0.02, 0, -0.55)), 0.35), ("m:alone+0.55", "woman", dict(head=(0.02, 0, 0.35)), 0.35), ("m:hot-0.05", "woman", dict(face=0.15, armR=(-2.35, -0.28), head=(0.05, 0.10, 0), sad=0.8), 0.35), ("m:hot+0.95", "woman", dict(armR=(-0.2, 0.2)), 0.3),
        # somebody was already sitting there
        *place("b1-0.10", "well", "woman", "jesus", things=("jar", "seat")), *well("b1-0.10"), *jesus("b1-0.10", -0.40, 0.00, 0.15), *who("b1-0.10", "woman", 1.08, -0.42, -PI2 + 0.35, armR=(-2.75, 0.10)), *jar_on("b1-0.10"), ("m:already+0.2", "jesus", dict(face=0.75, head=(-0.05, 0, 0.30), joy=0.5), 0.5),
        *place("m:asked-0.30", "well", "jesus", things=("seat",)), *well("m:asked-0.30", 0.78, 0.35), *jesus("m:asked-0.30", -0.12, 0.0, 0.30, joy=0.6, head=(-0.05, 0, 0.2)), ("m:asked+0.15", "jesus", dict(armR=(-1.15, 0.05), armL=(-1.05, -0.12)), 0.4), ("m:drink+0.0", "jesus", dict(head=(-0.12, 0, 0.3)), 0.3),
        # she almost dropped her jar
        *place("b2-0.10", "well", "woman", things=("jar",)), *well("b2-0.10", -0.68, 0.35), *who("b2-0.10", "woman", 0.10, -0.40, -PI2 + 0.75, armR=(-2.75, 0.10)), *jar_on("b2-0.10"), ("m:dropped-0.35", "jar", dict(x=0.24, y=0.0, z=1.08, ry=0.75), 0.26), ("m:dropped-0.30", "woman", dict(arms=(-1.6, 0.5), lean=0.10, head=(-0.05, 0.12, 0)), 0.2), ("m:dropped+0.0", "jar", dict(x=0.0, y=-0.34, z=0.66, ry=0.12), 0.20), ("m:dropped+0.0", "woman", dict(arms=(-1.10, -0.18), lean=-0.05, head=(0.10, 0, 0)), 0.18), *hop("m:dropped+0.02", "woman", 1, 0.06, 0.10), ("m:dropped+0.50", "woman", dict(head=(-0.02, 0, -0.35)), 0.3),
        *place("m:days-0.20", "plain", "a1", "a2", "c2", "c1"), *who("m:days-0.20", "a1", -0.52, -0.30, 0.55, arms=(-0.9, -0.42)), *who("m:days-0.20", "c2", -1.08, 0.10, 0.35), *who("m:days-0.20", "a2", 0.52, -0.30, -0.55, arms=(-0.9, -0.42)), *who("m:days-0.20", "c1", 1.08, 0.10, -0.35), ("m:talk-0.30", "a1", dict(face=-PI2 + 0.35, head=(-0.15, 0, 0), proud=0.8), 0.30), ("m:talk-0.20", "a2", dict(face=PI2 - 0.35, head=(-0.15, 0, 0), proud=0.8), 0.30), ("m:talk-0.05", "c2", dict(face=-PI2 + 0.5), 0.3), ("m:talk+0.05", "c1", dict(face=PI2 - 0.5), 0.3),
        # living water
        *place("b3-0.10", "well", "jesus", "woman", things=("seat", "jar")), *well("b3-0.10", 0.34, 0.50), *jesus("b3-0.10", -0.52, 0.0, 0.70, joy=0.6), *who("b3-0.10", "woman", 0.62, -0.35, -PI2 + 0.50, arms=(-1.10, -0.18)), *thing("b3-0.10", "jar", 0.0, -0.34, 0.0, 0.52, 0.66, hold="woman.robe"), ("m:knew-0.1", "jesus", dict(armR=(-0.9, 0.5)), 0.4), ("m:ask-0.1", "jesus", dict(armR=(-0.85, -0.50)), 0.35),
        *place("m:living-0.40", "dry", "woman", things=("spring", "blooms", "blooms2")), *who("m:living-0.40", "woman", 0.0, 0.20, 0.0, arms=(-0.6, 0.45), head=(0.15, 0, 0)), *thing("m:living-0.40", "spring", 0.0, -0.55, 0.0, 1.0, 0.0), *thing("m:living-0.40", "blooms", 0.0, -0.35, 0.0, 0.02, 0.0), *thing("m:living-0.40", "blooms2", 0.0, -0.95, 0.0, 0.02, 0.0), ("m:living+0.0", "blooms", dict(s=1.0), 0.9), ("m:living+0.35", "blooms2", dict(s=1.0), 0.9), ("m:living+0.1", "woman", dict(arms=(-1.2, 0.8), joy=1.0, head=(0.0, 0, 0)), 0.5), ("m:never+0.2", "woman", dict(arms=(-2.4, 0.55), head=(-0.2, 0, 0), eyes=1.0), 0.6),
        # give me that water
        *place("b4-0.10", "well", "woman", "jesus", things=("seat", "jar")), *well("b4-0.10", 0.30, 0.55), *jesus("b4-0.10", -0.60, 0.0, 0.75, joy=0.6), *who("b4-0.10", "woman", 0.40, -0.35, -PI2 + 0.45, arms=(-1.10, -0.18), joy=0.8), *thing("b4-0.10", "jar", 0.0, -0.34, 0.0, 0.52, 0.66, hold="woman.robe"), ("m:give-0.35", "woman", dict(arms=(-1.55, -0.12), lean=-0.16, x=0.30), 0.3), ("m:give-0.35", "jar", dict(z=0.82, y=-0.42), 0.3), *hop("m:give-0.1", "woman", 2, 0.07, 0.14),
        # call your husband
        *place("b5-0.10", "well", "jesus", things=("seat",)), *well("b5-0.10", 0.80, 0.35), *jesus("b5-0.10", -0.10, 0.0, 0.35, head=(0, 0, 0.25)), ("m:call+0.2", "jesus", dict(armR=(-1.25, 0.65), head=(0, 0, 0.55)), 0.35),
        *place("b6-0.10", "well", "woman", things=("jar",)), *well("b6-0.10", -0.70, 0.35), *who("b6-0.10", "woman", 0.10, -0.40, -PI2 + 0.85, arms=(-1.10, -0.18)), *thing("b6-0.10", "jar", 0.0, -0.34, 0.0, 0.52, 0.66, hold="woman.robe"), ("m:nohus-0.2", "woman", dict(head=(0.30, 0, 0.5), sad=1.0), 0.5),
        *place("b7-0.10", "well", "jesus", "woman", things=("seat", "jar")), *well("b7-0.10", 0.30, 0.55), *jesus("b7-0.10", -0.56, 0.0, 0.70), *who("b7-0.10", "woman", 0.55, -0.35, -PI2 + 0.55, arms=(-1.10, -0.18), sad=1.0, head=(0.30, 0, 0.45)), *thing("b7-0.10", "jar", 0.0, -0.34, 0.0, 0.52, 0.66, hold="woman.robe"), *nod("m:true+0.0", "jesus", 3, 0.10, 0.18), ("m:five-0.05", "woman", dict(head=(-0.10, 0, -0.10), sad=0.4, lean=0.10), 0.16), *hop("m:five-0.05", "woman", 1, 0.08, 0.10),
        # he knew everything, and he was still there
        *place("b8-0.10", "well", "woman", things=("jar",)), *well("b8-0.10", -0.80, 0.45), *who("b8-0.10", "woman", 0.0, -0.45, -0.20, arms="pray", sad=1.0, head=(0.14, 0, 0.1)), *thing("b8-0.10", "jar", 0.52, -0.40, 0.0, 0.52, 0.0), ("m:knew2+0.2", "woman", dict(head=(0.24, 0, 0.35)), 0.6),
        *place("m:still-0.35", "well", "jesus", "woman", things=("seat", "jar")), *well("m:still-0.35", 0.30, 0.55), *jesus("m:still-0.35", -0.56, 0.0, 0.70, joy=0.7), *who("m:still-0.35", "woman", 0.55, -0.35, -PI2 + 0.55, arms=(-1.10, -0.18), sad=0.8, head=(0.30, 0, 0.3)), *thing("m:still-0.35", "jar", 0.0, -0.34, 0.0, 0.52, 0.66, hold="woman.robe"), ("m:still+0.3", "woman", dict(head=(0.0, 0, 0.0), sad=0.2), 0.6), ("m:talking-0.1", "jesus", dict(armR=(-0.95, 0.35), head=(-0.05, 0.08, 0.1)), 0.4), *nod("m:talking+0.3", "jesus", 3, 0.10, 0.16),
        # I am he
        *place("b9-0.10", "well", "woman", things=("jar",)), *well("b9-0.10", -0.70, 0.35), *who("b9-0.10", "woman", 0.10, -0.40, -PI2 + 0.85, arms=(-1.10, -0.18)), *thing("b9-0.10", "jar", 0.0, -0.34, 0.0, 0.52, 0.66, hold="woman.robe"), ("m:messiah-0.1", "woman", dict(head=(-0.25, 0, 0.1), joy=0.3), 0.4),
        *place("m:told-0.10", "well", "jesus", things=("seat", "gleam")), *well("m:told-0.10", 0.78, 0.55), *jesus("m:told-0.10", 0.0, 0.0, 0.10, joy=0.7, arms=(-0.6, 0.15)), *thing("m:told-0.10", "gleam", 0.0, 0.55, 0.0, 0.02, 1.0, lit=0.0), ("m:iam-0.35", "gleam", dict(s=1.1, lit=1.0), 0.9), ("m:iam-0.15", "jesus", dict(arms=(-0.85, 0.60), joy=1.0, head=(-0.05, 0, 0)), 0.5),
        # she left her jar
        *place("b10-0.10", "well", "woman", "jesus", things=("jar", "seat")), *well("b10-0.10", -0.10, 0.45), *jesus("b10-0.10", -0.95, 0.10, 0.75, joy=1.0), *who("b10-0.10", "woman", 0.45, -0.40, -PI2 + 0.45, arms=(-0.9, 0.05), joy=1.0), *thing("b10-0.10", "jar", 0.05, -0.62, 0.0, 0.52, 0.0), ("m:left+0.1", "woman", dict(face=PI2 - 0.2, arms=(-1.3, 0.4)), 0.25), ("m:ran-0.45", "woman", dict(x=2.1, y=-0.2), 0.9), *hop("m:ran-0.45", "woman", 3, 0.08, 0.13),
        *place("m:come-0.45", "town", "woman", "c1", "c2", "c4", "c3"), *who("m:come-0.45", "woman", -1.25, -0.55, PI2 - 0.3, arms=(-2.5, 0.45), joy=1.0), ("m:come-0.42", "woman", dict(x=-0.10, y=-0.55), 0.55), ("m:come+0.10", "woman", dict(face=0.15), 0.25), *[(f"m:come+{0.2 + 0.17 * i:.2f}", "woman", dict(armL=(-2.6, 0.4) if i % 2 else (-1.7, 0.6), armR=(-1.7, 0.6) if i % 2 else (-2.6, 0.4), z=0.06 if i % 2 == 0 else 0.0), 0.15) for i in range(10)], *who("m:come-0.45", "c1", 0.78, -0.10, -PI2 + 0.7), *who("m:come-0.45", "c2", -0.86, 0.12, PI2 - 0.7), *who("m:come-0.45", "c3", 0.30, 0.32, -0.25), *who("m:come-0.45", "c4", 0.88, -0.75, -PI2 + 0.5, s=0.95), ("m:told2-0.1", "woman", dict(arms=(-1.2, 0.8), head=(0, 0, 0.4), z=0.0), 0.3), ("m:told2+0.7", "woman", dict(arms=(-2.45, -0.20), head=(0, 0, -0.3)), 0.3), *hop("m:told2+0.6", "c4", 3, 0.07, 0.15),
        # the people came out
        *place("b11-0.10", "well", "jesus", "woman", "c1", "c2", "c3", "c4", "c5", "c6", things=("seat",)), *well("b11-0.10", 0.62, 0.85), *jesus("b11-0.10", 0.62, 0.02, -0.30, joy=1.0, arms=(-0.8, 0.5)), *each_of((("woman", -0.32, -0.30), ("c1", -0.98, -0.02), ("c2", -0.40, 0.42), ("c3", -1.02, 0.62), ("c4", -0.62, -0.92), ("c5", -0.42, 1.10), ("c6", -0.05, -0.98)), lambda i, q: who("b11-0.10", q[0], q[1] - 1.9, q[2], PI2 - 0.2, joy=1.0, s=0.95 if q[0] in ("c4", "c6") else 0.92, arms=(-0.6, 0.3)) + [(f"b11+{0.05 * i:.2f}", q[0], dict(x=q[1]), 1.5)]), ("b11+0.9", "woman", dict(armL=(-1.5, 0.05)), 0.3),
        # and she forgot the jar
        *place("b12-0.10", "well", things=("jar",)), *well("b12-0.10", 0.30, 0.45), *thing("b12-0.10", "jar", -0.30, -0.50, 0.0, 0.62, 0.0), *pip("b12-0.10", -1.50, -0.62, PI2 - 0.2), ("m:one+0.4", "pip", dict(x=-0.86), 1.2), ("m:forgot-0.1", "pip", dict(look=-0.3), 0.3), ("m:forgot+0.4", "pip", dict(face=0.35, look=0.3), 0.4),
        # if he sat down next to you
        *place("b13-0.10", "well", "jesus", "pip", things=("seat", "jar")), *well("b13-0.10", 0.82, 0.60), *jesus("b13-0.10", -0.10, 0.10, 0.0, joy=0.8), *thing("b13-0.10", "jar", 0.78, -0.40, 0.0, 0.52, 0.0), *pip("b13-0.10", 0.62, -0.85, -0.5), ("m:sat-0.2", "jesus", dict(armL=(-0.85, 0.75), head=(0, 0, -0.3)), 0.5), ("m:sat+0.7", "jesus", dict(head=(-0.05, 0, 0.0)), 0.4),
    ],
    shots=[
        ("b1-0.10", (-0.05, 0.0, 0.95), -90, 4, 4.7, 45, 0.08),
        ("m:asked-0.30", (0.32, -0.1, 0.72), -90, 6, 5.3, 45, 0.08),
        ("b2-0.10", (0.02, 0.0, 0.62), -90, 5, 3.0, 46, 0.08),
        ("m:days-0.20", (0.02, -0.4, 0.92), -90, 3, 3.3, 46, 0.06),
        ("b3-0.10", (0.0, -0.1, 0.72), -90, 5, 4.9, 45, 0.08),
        ("m:ask-0.45", (0.05, -0.1, 0.72), -90, 5, 4.0, 45, 0.08),
        ("m:living-0.40", (-0.42, 0.0, 0.80), -90, 3, 2.5, 47, 0.10),
        ("b4-0.10", (0.0, -0.3, 0.66), -90, 7, 4.0, 45, 0.10),
        ("b5-0.10", (-0.02, -0.1, 0.72), -90, 5, 3.6, 46, 0.06),
        ("b6-0.10", (0.05, 0.0, 0.66), -90, 4, 3.0, 46, 0.08),
        ("b7-0.10", (0.04, -0.4, 0.92), -90, 3, 3.0, 47, 0.08),
        ("b8-0.10", (0.02, -0.1, 0.72), -90, 5, 3.9, 46, 0.08),
        ("m:still-0.35", (0.0, -0.45, 0.94), -90, 2, 2.6, 47, 0.10),
        ("b9-0.10", (0.02, -0.1, 0.72), -90, 5, 4.1, 46, 0.12),
        ("m:told-0.10", (0.05, -0.4, 0.92), -90, 3, 3.0, 47, 0.08),
        ("b10-0.10", (0.02, 0.0, 0.72), -90, 4, 3.0, 46, 0.14),
        ("m:come-0.45", (0.05, -0.2, 0.60), -90, 7, 4.7, 45, 0.06),
        ("b11-0.10", (0.0, -0.2, 0.74), -90, 5, 4.8, 45, 0.08),
        ("b12-0.10", (-0.10, 0.0, 0.66), -90, 8, 5.6, 44, 0.06),
        ("b13-0.10", (-0.42, -0.4, 0.42), -90, 8, 3.7, 46, 0.12),
        (None, (0.12, 0.0, 0.52), -90, 8, 4.6, 45, 0.10),
    ],
    sfx=[("m:hot+0.0", "drip.wav", 0.10), ("m:dropped-0.33", "squeak.wav", 0.08), ("m:dropped+0.0", "clonk.wav", 0.12), ("m:living-0.35", "splash.wav", 0.10), ("m:living+0.1", "sparkle.wav", 0.12), ("m:give-0.1", "boing.wav", 0.05), ("m:five-0.05", "clonk_big.wav", 0.10), ("m:iam-0.30", "sparkle.wav", 0.14), ("m:left-0.05", "clonk.wav", 0.09), ("m:ran-0.40", "zip-up.wav", 0.06), ("b11+0.0", "crowd_walk.wav", 0.07), ("m:forgot-0.1", "drip.wav", 0.10)],
    each=water,
)

if __name__ == "__main__":
    stage.main(EP)

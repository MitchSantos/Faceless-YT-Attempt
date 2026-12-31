"""Little Lamb Stories EP104: the dinner nobody came to (Luke 14:16-24). Family-friendly: funny excuses, open doors, a full house."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(hallR=("house",), street=("h1", "h2"), field=(), town=("h1", "h2"), out=())
WHO = ("host", "help", "e1", "e2", "e3", "bride", "jesus", "l1", "l2", "p1", "p2", "p3", "p4", "pip")
THINGS = ("feastT", "guests", "plotA", "signP", "oxen", "canop", "crut", "stick", "lampA", "knk", "gob", "apron", "wr")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["guests"]["vis"] > 0.5:
        st.P.guests_pose(st.A["guests"]["root"], t, st.state["guests"]["look"])


def host(t, x, y, face, **ch):
    return who(t, "host", x, y, face, **ch)


def helper(t, x, y, face, **ch):
    return who(t, "help", x, y, face, **ch)


def room(t, y=0.0, k=1.5):
    """The dining room with the long table."""
    return thing(t, "house", 0.0, 0.95) + thing(t, "feastT", 0.0, y) + [(t, "fill", dict(lit=k), 0.04)]


def street(t, y=2.7):
    return thing(t, "h1", -1.15, y, 0.20, 1.35) + thing(t, "h2", 1.25, y + 0.1, -0.25, 1.35) + [(t, "fill", dict(lit=1.0), 0.04)]


def excuse(t, n, x=0.34):
    """The helper at somebody's door: he asks, they shake their head."""
    return street(t, 1.75) + helper(t, -0.52, -0.05, PI2 - 0.45, armL=(-1.4, 0.10), joy=0.7) + who(t, n, x, 0.05, -PI2 + 0.55)


EP = dict(
    slug="party", title="THE DINNER NOBODY CAME TO", ref="Luke 14",
    verse=["\u201cGo out into the highways and hedges,", "and compel them to come in,", "that my house may be filled.\u201d"],
    verse_ref="LUKE 14:23 (KJV)",
    vo=dict(
        text=("He cooked for everybody. And nobody came.\n"
              "Jesus told this story. A man made a big dinner, and he invited so many people. And when it was ready, he sent his helper. \"Come on! It's all on the table!\"\n"
              "\"Oh, I can't,\" said the first one. \"I just bought a field. I have to go and look at it.\"\n"
              "\"I can't,\" said the next one. \"I bought ten oxen. I have to try them out.\"\n"
              "\"I can't,\" said another one. \"I just got married!\"\n"
              "So the man said, \"Then go out in the streets! Bring me the poor! Bring the ones who can't see, and the ones who can't walk!\"\n"
              "And they came! And the helper said, \"There's still room!\"\n"
              "\"Then go farther! Out to the country roads! I want my house to be full!\"\n"
              "And the first ones? They had a field, and oxen, and a wedding. And they missed the dinner.\n"
              "If somebody knocked on your door today... what would your excuse be?"),
        beats=["He cooked for everybody.", "Jesus told this story.", "\"Oh, I can't,\" said", "\"I can't,\" said the", "\"I can't,\" said another", "So the man said,", "And they came! And", "\"Then go farther! Out", "And the first ones?", "If somebody knocked on"],
        marks={"nobody": "And nobody came", "man": "A man made", "invited": "and he invited", "ready": "And when it was", "come": "\"Come on!", "table": "\"Oh, I can't", "field": "\"I just bought", "look": "I have to go", "no2": "\"I can't,\" said the next", "oxen": "\"I bought ten", "try": "I have to try", "no3": "\"I can't,\" said another", "wed": "\"I just got", "streets": "\"Then go out", "poor": "Bring me the poor", "see": "Bring the ones", "walk": "and the ones who can't walk", "came": "And they came", "helper": "And the helper", "room": "\"There's still", "farther": "\"Then go farther", "roads": "Out to the", "full": "I want my house", "had": "They had a field", "missed": "And they missed", "excuse": "what would your excuse"},
        hold=3.6),
    music=dict(sad="b0", resolve="b5"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04), ("m:missed-0.12", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:oxen+0.3", "b4-0.20", "10 OXEN")],
    clip_ok=[(n, "*") for n in THINGS + ("house", "h1", "h2")] + [("e3", "bride")],
    touch=[("e3", "bride"), ("p1", "help"), ("p3", "p4")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        host=dict(preset="rich", robe=(0.56, 0.22, 0.24), brows=True, s=0.0), help=dict(preset="man4", robe=(0.36, 0.50, 0.50), hair=(0.30, 0.18, 0.09), beard=False, sash=(0.88, 0.80, 0.64), brows=True, s=0.0), jesus=dict(preset="jesus", s=0.0),
        e1=dict(preset="man1", robe=(0.50, 0.42, 0.24), brows=True, s=0.0), e2=dict(preset="man4", robe=(0.62, 0.40, 0.22), hair=(0.12, 0.08, 0.05), beard=True, brows=True, s=0.0), e3=dict(preset="man4", robe=(0.30, 0.38, 0.58), hair=(0.24, 0.14, 0.07), beard=True, sash="gold", brows=True, s=0.0), bride=dict(preset="woman2", robe=(0.95, 0.92, 0.88), cloth=(0.97, 0.95, 0.92), sash="gold", s=0.0),
        l1=dict(preset="woman1", s=0.0), l2=dict(preset="man1", s=0.0), p1=dict(preset="elder", robe=(0.52, 0.46, 0.38), cloth=(0.76, 0.68, 0.54), s=0.0), p2=dict(preset="man4", robe=(0.46, 0.38, 0.30), hair=(0.30, 0.20, 0.12), beard=True, brows=True, s=0.0), p3=dict(preset="woman3", robe=(0.50, 0.42, 0.46), s=0.0), p4=dict(preset="girl", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        house=dict(kind="openhouse", vis=0.0, args=dict(w=3.9, d=3.2, h=1.95, hole=False)), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        feastT=dict(kind="feast", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.80, gap=0.50)), plotA=dict(kind="plot", vis=0.0), signP=dict(kind="signpost", vis=0.0, args=dict(text="SOLD")), oxen=dict(kind="yokes", vis=0.0), canop=dict(kind="canopy", vis=0.0),
        crut=dict(kind="crutch", vis=0.0), stick=dict(kind="staff", vis=0.0, args=dict(top=0.10, bottom=-0.66)), lampA=dict(kind="torch", vis=0.0, args=dict(power=8.0, pole=1.0)), knk=dict(kind="boltdoor", vis=0.0), gob=dict(kind="goblet", vis=0.0), apron=dict(kind="towel", vis=0.0), wr=dict(kind="wreath", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he cooked for everybody, and nobody came
        *place("0", "hallR", "host", things=("feastT",)), *room("0", -0.10), *host("0", 0.0, 0.62, 0.0, joy=0.9, arms=(-1.1, 0.85)), ("1.5", "host", dict(head=(0, 0, 0.5), joy=0.0), 0.3), ("m:nobody-0.1", "host", dict(head=(0, 0, -0.5)), 0.35), ("m:nobody+0.5", "host", dict(head=(0.35, 0, 0), sad=1.0, arms=(-0.3, 0.2)), 0.4),
        # Jesus told this story
        *place("b1-0.10", "town", "jesus", "l1", "l2"), *street("b1-0.10"), *who("b1-0.10", "jesus", 0.0, 0.25, 0.0, joy=0.6, arms=(-1.1, 0.6)), *who("b1-0.10", "l1", -0.62, -0.42, PI - 0.55), *who("b1-0.10", "l2", 0.64, -0.42, PI + 0.55),
        # a man made a big dinner
        *place("m:man-0.12", "hallR", "host", "help", things=("feastT",)), *room("m:man-0.12", -0.10), *host("m:man-0.12", -0.42, 0.62, 0.25, joy=0.9, armL=(-1.2, 0.2)), *helper("m:man-0.12", 1.45, 0.62, -PI2 + 0.2, arms=(-1.05, -0.2)), *run("m:man+0.1", "help", 1.45, 0.62, 0.48, 0.62, 1.4, 0.04, 0.2), ("m:invited-0.1", "host", dict(arms=(-1.3, 0.95), head=(0, 0, 0.2)), 0.35), ("m:invited+0.9", "host", dict(arms=(-1.0, 0.3)), 0.4), ("m:ready+0.4", "host", dict(face=PI2 - 0.5, armL=(-1.5, 0.1)), 0.35), *nod("m:ready+0.8", "help", 2), *run("m:ready+1.5", "help", 0.48, 0.62, 1.60, 0.40, 1.1, 0.08, 0.13),
        *place("m:come-0.12", "street", "help"), *street("m:come-0.12"), *helper("m:come-0.12", 0.0, 0.0, 0.0, joy=1.0, arms=(-2.4, 0.5)), *[(f"m:come+{0.0 + 0.24 * i:.2f}", "help", dict(arms=(-2.6 if i % 2 else -2.0, 0.45)), 0.22) for i in range(10)], *hop("m:come+0.1", "help", 5, 0.06, 0.15),
        # I just bought a field
        *place("b2-0.10", "street", "help", "e1"), *excuse("b2-0.10", "e1"), *shake("b2+0.1", "e1", 6, 0.3, 0.13), ("b2+0.6", "e1", dict(armR=(-1.4, 0.45)), 0.3), ("b2+1.2", "help", dict(joy=0.0, armL=(-0.4, 0.2)), 0.35),
        *place("m:field-0.12", "field", "e1", things=("plotA", "signP")), *thing("m:field-0.12", "plotA", 0.05, 0.15, 0.0, 1.15), *thing("m:field-0.12", "signP", 0.72, 0.62), *who("m:field-0.12", "e1", -0.55, 0.15, PI2 - 0.5, joy=0.9, arms="hips"), ("m:look-0.1", "e1", dict(lean=-0.22, head=(0.25, 0, 0), armL=(-2.0, -0.35)), 0.35), ("m:look+0.7", "e1", dict(face=PI2 - 0.1), 0.4),
        # I bought ten oxen
        *place("b3-0.10", "street", "help", "e2"), *excuse("b3-0.10", "e2"), *shake("b3+0.1", "e2", 6, 0.3, 0.13), ("b3+0.9", "e2", dict(armL=(-1.5, 0.35)), 0.3), ("b3+1.0", "help", dict(joy=0.0, armL=(-0.4, 0.2)), 0.35),
        *place("m:oxen-0.12", "field", "e2", things=("oxen",)), *thing("m:oxen-0.12", "oxen", 0.15, 0.80), *who("m:oxen-0.12", "e2", -0.62, -0.35, PI2 - 0.6, joy=0.9, armL=(-1.6, 0.25)), ("m:try-0.1", "e2", dict(face=0.3, arms=(-1.2, 0.8)), 0.35), *hop("m:try+0.1", "e2", 3, 0.06, 0.14),
        # I just got married
        *place("b4-0.10", "street", "help", "e3"), *excuse("b4-0.10", "e3"), *shake("b4+0.1", "e3", 6, 0.3, 0.13), ("b4+0.9", "help", dict(joy=0.0, armL=(-0.4, 0.2), head=(0.15, 0, 0)), 0.35),
        *place("m:wed-0.12", "field", "e3", "bride", things=("canop",)), *thing("m:wed-0.12", "canop", 0.0, 0.55, 0.0, 1.0), *who("m:wed-0.12", "e3", -0.34, 0.45, 0.30, joy=1.0, armL=(-1.0, 0.20)), *who("m:wed-0.12", "bride", 0.34, 0.45, -0.30, s=0.88, joy=1.0), *hop("m:wed+0.1", "e3", 3, 0.06, 0.14), ("m:wed+0.4", "bride", dict(armL=(-2.2, 0.5)), 0.25),
        # then go out in the streets!
        *place("b5-0.10", "hallR", "host", "help", things=("feastT",)), *room("b5-0.10", -0.10), *host("b5-0.10", -0.44, 0.62, PI2 - 0.55, sad=-0.7), *helper("b5-0.10", 0.50, 0.62, -PI2 + 0.5, sad=0.7, arms=(-0.8, 0.7)), ("m:streets-0.1", "host", dict(armL=(-1.7, 0.35)), 0.25), *hop("m:streets+0.0", "host", 2, 0.05, 0.13), ("m:poor-0.1", "host", dict(face=0.1, arms=(-1.4, 0.9), joy=0.7, sad=0.0), 0.35), ("m:poor+0.2", "help", dict(sad=0.0, joy=0.8, arms=(-0.4, 0.2)), 0.3),
        *place("m:see-0.12", "street", "p1", "p2", "p3", "p4", things=("stick", "crut")), *street("m:see-0.12"), *who("m:see-0.12", "p1", -0.42, 0.0, 0.10, eyes=1.0, armR=(-0.75, 0.15)), *held("m:see-0.12", "stick", "p1.R", 0.0, -0.02, 0.0, 1.0), *who("m:see-0.12", "p2", 0.45, 0.05, -0.10, lean=-0.10, armL=(-0.35, 0.35), sad=0.3), *thing("m:see-0.12", "crut", 0.74, 0.02, 0.0, 1.0, 0.72), *who("m:see-0.12", "p3", -0.98, 0.80, 0.2, s=0.86), *who("m:see-0.12", "p4", 0.0, 0.85, 0.0, s=0.80), ("m:see+0.3", "p1", dict(head=(-0.2, 0, 0.25)), 0.4), ("m:walk-0.1", "p2", dict(head=(0.0, 0, -0.3), sad=0.0), 0.4),
        # and they came!
        *place("b6-0.10", "hallR", "p1", "p2", "p3", "p4", "help", things=("feastT", "stick", "crut")), *room("b6-0.10", 0.15), *who("b6-0.10", "p1", 1.55, -0.50, -PI2 + 0.4, eyes=1.0, joy=0.9, armR=(-0.75, 0.15)), *held("b6-0.10", "stick", "p1.R", 0.0, -0.02, 0.0, 1.0), *helper("b6-0.10", 0.98, -0.52, -PI2 + 0.4, joy=0.9, armR=(-0.7, -0.2)), *run("b6+0.0", "help", 0.98, -0.52, -0.62, -0.52, 2.0, 0.04, 0.2), *run("b6+0.05", "p1", 1.60, -0.50, 0.02, -0.50, 2.0, 0.04, 0.22), *who("b6-0.10", "p4", -0.55, 0.72, 0.1, s=0.80, joy=1.0, arms=(-2.2, 0.5)), *who("b6-0.10", "p3", 0.05, 0.75, 0.0, s=0.88, joy=1.0), *who("b6-0.10", "p2", 0.66, 0.75, -0.2, joy=1.0), ("b6-0.05", "crut", dict(vis=0.0), 0.04), *hop("b6+0.2", "p4", 6, 0.07, 0.14),
        *place("m:helper-0.12", "hallR", "help", "host", "p3", "p4", things=("feastT",)), *room("m:helper-0.12", 0.35), *helper("m:helper-0.12", -0.42, -0.45, PI2 - 0.45, joy=0.8), *host("m:helper-0.12", 0.46, -0.45, -PI2 + 0.45, joy=0.6), *who("m:helper-0.12", "p3", -0.35, 1.05, 0.1, s=0.88, joy=1.0), *who("m:helper-0.12", "p4", 0.30, 1.05, -0.1, s=0.80, joy=1.0), ("m:room-0.1", "help", dict(armR=(-1.5, 0.85)), 0.3),
        # then go farther
        *place("b7-0.10", "hallR", "host", things=("feastT",)), *room("b7-0.10", 0.45), *host("b7-0.10", 0.0, -0.35, 0.0, joy=0.6, armR=(-1.7, 0.3)), ("b7+0.5", "host", dict(armR=(-2.4, 0.6)), 0.3), ("m:roads-0.1", "host", dict(armL=(-1.5, 1.1), armR=(-0.4, 0.3), head=(0, 0, 0.35)), 0.35), ("m:roads+1.0", "host", dict(armR=(-1.5, 1.1), head=(0, 0, -0.35)), 0.35),
        *place("m:full-0.12", "hallR", "host", "help", "p1", "p2", things=("feastT", "guests")), *room("m:full-0.12", 0.10), *thing("m:full-0.12", "guests", 0.0, 0.72), ("m:full-0.12", "guests", dict(look=1.0), 0.04), *host("m:full-0.12", 0.0, -0.42, 0.0, joy=1.0, arms=(-2.4, 0.6)), *helper("m:full-0.12", 0.70, -0.32, -0.3, joy=1.0, s=0.88, armL=(-2.2, -0.10), armR=(-2.2, 0.4)), *who("m:full-0.12", "p2", -0.70, -0.32, 0.3, joy=1.0, s=0.88, armL=(-2.2, 0.4), armR=(-2.2, -0.10)), *hop("m:full+0.1", "host", 4, 0.07, 0.14), *hop("m:full+0.15", "p2", 4, 0.07, 0.15), ("m:full-0.10", "p1", dict(s=0.0), 0.04),
        # and the first ones?
        *place("b8-0.10", "field", "e1", "e2", "e3", things=("plotA",)), ("b8-0.10", "fill", dict(lit=1.0), 0.04), ("b8-0.05", "plotA", dict(vis=0.0), 0.04), *who("b8-0.10", "e1", -0.62, 0.05, 0.10, arms="hips", joy=0.4), *who("b8-0.10", "e2", 0.0, -0.05, 0.0, armL=(-1.25, -0.45), armR=(-1.25, -0.45), joy=0.4), *who("b8-0.10", "e3", 0.62, 0.05, -0.10, arms="hips", joy=0.4), *hop("m:had-0.05", "e1", 1, 0.08, 0.14), *hop("m:had+1.0", "e2", 1, 0.08, 0.14), *hop("m:had+1.9", "e3", 1, 0.08, 0.14),
        *place("m:missed-0.12", "street", "e1", "e2", "e3", things=("lampA",)), *street("m:missed-0.12", 1.55), ("m:missed-0.12", "fill", dict(lit=2.0), 0.04), *thing("m:missed-0.12", "lampA", 0.0, 1.20, 0.0, 1.0, 1.0), *who("m:missed-0.12", "e1", -0.62, 0.05, PI - 0.3), *who("m:missed-0.12", "e2", 0.0, -0.05, PI), *who("m:missed-0.12", "e3", 0.62, 0.05, PI + 0.3), ("m:missed+0.7", "e2", dict(face=0.0, sad=1.0, head=(0.15, 0, 0)), 0.35), ("m:missed+0.8", "e1", dict(face=0.2, sad=1.0, head=(0.15, 0, 0)), 0.35), ("m:missed+0.9", "e3", dict(face=-0.2, sad=1.0, head=(0.15, 0, 0)), 0.35),
        # what would your excuse be?
        *place("b9-0.10", "street", "pip", things=("knk",)), *street("b9-0.10"), ("b9-0.10", "fill", dict(lit=1.0), 0.04), ("b9-0.05", "knk", dict(vis=0.0), 0.04), *pip("b9-0.10", 0.0, -0.45, PI2 - 0.4, s=0.74), ("b9+0.8", "pip", dict(face=0.0), 0.4), *nod("m:excuse-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.84), -90, 9, 4.6, 45, 0.10),
        ("m:man-0.12", (0.0, 0.0, 0.92), -90, 5, 4.8, 45, 0.05),
        ("m:come-0.12", (0.0, 0.2, 0.86), -90, 7, 4.8, 45, 0.06),
        ("b2-0.10", (0.0, 0.0, 0.92), -90, 3, 3.4, 45, 0.08),
        ("m:field-0.12", (-0.05, 0.0, 0.92), -90, 4, 4.0, 45, 0.05),
        ("b3-0.10", (0.05, 0.1, 0.80), -90, 9, 4.7, 45, 0.06),
        ("m:oxen-0.12", (-0.05, 0.0, 0.92), -90, 4, 4.0, 45, 0.05),
        ("b4-0.10", (0.05, 0.5, 0.92), -90, 11, 5.6, 45, 0.06),
        ("m:wed-0.12", (-0.05, 0.0, 0.92), -90, 4, 4.0, 45, 0.05),
        ("b5-0.10", (0.0, 0.3, 0.98), -90, 4, 4.4, 45, 0.08),
        ("m:see-0.12", (0.0, 0.2, 0.92), -90, 6, 4.6, 45, 0.06),
        ("b6-0.10", (0.0, 0.1, 0.90), -90, 5, 4.9, 45, 0.08),
        ("m:helper-0.12", (0.0, 0.0, 0.88), -90, 7, 4.8, 45, 0.05),
        ("b7-0.10", (0.02, 0.0, 0.92), -90, 5, 4.2, 45, 0.05),
        ("m:full-0.12", (0.0, 0.0, 0.94), -90, 3, 3.3, 45, 0.08),
        ("b8-0.10", (0.0, 0.2, 0.98), -90, 8, 5.0, 45, 0.08),
        ("m:missed-0.12", (0.0, 0.0, 0.92), -90, 4, 4.6, 45, 0.05),
        ("b9-0.10", (0.0, 0.2, 0.96), -90, 5, 4.6, 45, 0.08),
        (None, (0.0, 0.0, 0.58), -90, 8, 3.7, 45, 0.08),
    ],
    sfx=[("m:nobody+0.4", "slide-down.wav", 0.05), ("b2+0.1", "knock.wav", 0.05), ("b3+0.1", "knock.wav", 0.05), ("b4+0.1", "knock.wav", 0.05), ("m:wed+0.0", "ding.wav", 0.06), ("m:streets+0.0", "stomp.wav", 0.05), ("m:full+0.0", "crowd_shout.wav", 0.05), ("m:missed+0.8", "slide-down.wav", 0.05), ("m:excuse-1.8", "knock.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

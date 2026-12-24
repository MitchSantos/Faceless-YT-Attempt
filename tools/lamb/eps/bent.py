"""Little Lamb Stories EP120: all she saw was the ground (Luke 13:10-17). Family-friendly: eighteen years, and then the sky."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("court",), street=("hA", "hB"), out=())
WHO = ("jesus", "wom", "boss", "f1", "f2", "pip")
FEET = ("fA", "fB", "fC")
THINGS = ("bentB", "crw", "gleam", "jen", "post", "trg", "ropeA", "stf", "lil") + FEET
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    P.bend_pose(st, "bentB", "wom", 1.42 * st.state["bentB"]["look"])
    for n in FEET:
        c = st.state[n]
        if c["vis"] > 0.5:
            P.foot_pose(st.A[n]["root"], 0.15, 0.15)
    c = st.state["crw"]
    if c["vis"] > 0.5:
        P.guests_pose(st.A["crw"]["root"], t, c["look"])
    c = st.state["jen"]
    if c["vis"] > 0.5:
        P.jenny_pose(st.A["jen"]["root"], c, t, mouth=0.0, wide=0.0, lids=c["eyes"])


def room(t, crowd=False):
    return thing(t, "court", 0.0, 0.75) + (thing(t, "crw", 0.0, 1.05) if crowd else [])


def street(t):
    return thing(t, "hA", -1.10, 2.0, 0.20, 1.35) + thing(t, "hB", 1.25, 2.3, -0.25, 1.35)


def jesus(t, x, y, face, **ch):
    return who(t, "jesus", x, y, face, **ch)


def wom(t, x, y, face, bent=1.0, **ch):
    """The woman; bent 1: her back is bent, 0: she stands straight."""
    return who(t, "wom", x, y, face, **{**dict(arms=(-0.55, 0.04) if bent > 0.5 else (-0.12, 0.05)), **ch}) + thing(t, "bentB", 0.0, 0.0) + [(t, "bentB", dict(look=bent), 0.04)]


def boss(t, x, y, face, **ch):
    return who(t, "boss", x, y, face, **{**dict(sad=-1.0), **ch})


EP = dict(
    slug="bent", title="ALL SHE SAW WAS THE GROUND", ref="Luke 13",
    verse=["\u201cAnd immediately she was made straight,", "and glorified God.\u201d"],
    verse_ref="LUKE 13:13 (KJV)",
    vo=dict(
        text=("For eighteen years, all she saw was the ground.\n"
              "Her back was bent over. And she couldn't stand up straight. Not even a little. I bet she knew everybody by their feet.\n"
              "And one day, she came to where Jesus was teaching. And she didn't ask him for anything.\n"
              "But he saw her. And he stopped. And he called her. \"Come here.\"\n"
              "And he put his hands on her. \"You're free,\" he said.\n"
              "And she stood up! All the way up! And she thanked God, right there!\n"
              "But the man in charge got angry. \"Not today! Today's the day of rest! Come back some other day!\"\n"
              "And Jesus said, \"You untie your donkey on the day of rest, so he can drink. So why can't she be untied?\"\n"
              "And he had nothing to say. And all the people were so happy!\n"
              "Who do you know, that's always looking down?"),
        beats=["For eighteen years, all", "Her back was bent", "And one day, she", "But he saw her.", "And he put his", "And she stood up!", "But the man in", "And Jesus said, \"You", "And he had nothing", "Who do you know,"],
        marks={"all": "all she saw", "couldnt": "And she couldn't", "notev": "Not even", "feet": "I bet she", "came": "she came to", "didnt": "And she didn't", "stopped": "And he stopped", "called": "And he called", "here": "\"Come here", "free": "\"You're free", "way": "All the way", "thanked": "And she thanked", "right": "right there", "nott": "\"Not today", "rest": "Today's the", "back": "Come back", "donkey": "\"You untie", "drink": "so he can", "why": "So why", "people": "And all the", "down": "always looking"},
        hold=3.6),
    music=dict(sad="0", resolve="b5"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("b2-0.10", "story", 0.04), ("b5-0.10", "morning", 0.04), ("b6-0.10", "story", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:couldnt+0.1", "m:notev-0.15", "18 YEARS")],
    clip_ok=[(n, "*") for n in THINGS + ("court", "hA", "hB")] + [("jesus", "wom")],
    touch=[("jesus", "wom"), ("f1", "f2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), wom=dict(preset="woman1", robe=(0.38, 0.46, 0.60), cloth=(0.92, 0.84, 0.72), hair=(0.58, 0.54, 0.50), brows=True, s=0.0), boss=dict(preset="elder", robe=(0.46, 0.20, 0.24), cloth=(0.94, 0.90, 0.80), beard_col=(0.36, 0.32, 0.30), sash="gold", brows=True, s=0.0),
        f1=dict(preset="man1", robe=(0.56, 0.42, 0.28), brows=True, s=0.0), f2=dict(preset="woman2", robe=(0.44, 0.52, 0.36), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        court=dict(kind="court", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), bentB=dict(kind="bentrobe", vis=0.0), crw=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7)), s=0.80, gap=0.52)),
        fA=dict(kind="footpair", vis=0.0), fB=dict(kind="footpair", vis=0.0, args=dict(skin=(0.44, 0.28, 0.18))), fC=dict(kind="footpair", vis=0.0, args=dict(skin=(0.70, 0.50, 0.36))), jen=dict(kind="jenny", vis=0.0), post=dict(kind="hitchpost", vis=0.0), trg=dict(kind="trough", vis=0.0), ropeA=dict(kind="pullrope", vis=0.0, args=dict(r=0.016)), stf=dict(kind="staff", vis=0.0), lil=dict(kind="lilies", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.5, count=44, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # for eighteen years, all she saw was the ground
        *place("0", "street", "wom", things=("bentB",)), *street("0"), *wom("0", -0.55, 0.0, PI2 - 0.45, walk=0.6), ("0.0", "wom", dict(x=0.05), 3.4),
        # her back was bent over
        *place("b1-0.10", "street", "wom", things=("bentB",)), *street("b1-0.10"), *wom("b1-0.10", -0.10, 0.0, PI2 - 0.30, sad=0.5), ("m:couldnt+0.1", "bentB", dict(look=0.80), 0.6), ("m:notev-0.1", "bentB", dict(look=1.0), 0.5), ("m:notev+0.3", "bentB", dict(look=0.93), 0.3), ("m:notev+0.65", "bentB", dict(look=1.0), 0.3),
        *place("m:feet-0.12", "out", "f1", "f2", "boss", things=FEET), *who("m:feet-0.12", "f1", -0.34, 0.12, 0.10, z=0.07), *thing("m:feet-0.12", "fA", -0.33, -0.08, 0.10, 1.10), *who("m:feet-0.12", "f2", 0.02, 0.62, 0.0, z=0.07), *thing("m:feet-0.12", "fB", 0.02, 0.42, 0.0, 1.10), *who("m:feet-0.12", "boss", 0.37, 0.10, -0.10, z=0.07), *thing("m:feet-0.12", "fC", 0.36, -0.10, -0.10, 1.10), ("m:feet+0.5", "fA", dict(z=0.05), 0.12), ("m:feet+0.62", "fA", dict(z=0.0), 0.12), ("m:feet+1.0", "fB", dict(z=0.05), 0.12), ("m:feet+1.12", "fB", dict(z=0.0), 0.12), ("m:feet+1.5", "fC", dict(z=0.05), 0.12), ("m:feet+1.62", "fC", dict(z=0.0), 0.12),
        # she came to where Jesus was teaching
        *place("b2-0.10", "room", "jesus", "wom", things=("bentB", "crw")), *room("b2-0.10", True), *jesus("b2-0.10", 0.45, 0.35, -0.35, arms=(-1.2, 0.7)), *wom("b2-0.10", -1.15, -0.10, PI2 - 0.10, walk=0.6), ("m:came-0.4", "wom", dict(x=-0.50), 2.6),
        *place("m:didnt-0.12", "room", "wom", things=("bentB", "crw")), *room("m:didnt-0.12", True), *wom("m:didnt-0.12", -0.28, 0.0, PI2 - 0.40, sad=0.4), *shake("m:didnt+0.3", "wom", 3, 0.14, 0.2),
        # but he saw her, and he called her
        *place("b3-0.10", "room", "jesus", things=("crw",)), *room("b3-0.10", True), *jesus("b3-0.10", 0.0, 0.0, 0.30, arms=(-1.2, 0.7)), ("b3+0.2", "jesus", dict(face=-0.45, head=(0.12, 0, -0.2)), 0.4), ("m:stopped-0.1", "jesus", dict(arms=(-0.4, 0.1), sad=0.4), 0.4), ("m:here-0.1", "jesus", dict(arms=(-1.35, 0.35), sad=0.0, joy=0.4), 0.4),
        # he put his hands on her: "You're free"
        *place("b4-0.10", "room", "jesus", "wom", things=("bentB", "gleam")), *room("b4-0.10"), *wom("b4-0.10", -0.34, 0.0, PI2 - 0.30), *jesus("b4-0.10", 0.62, 0.05, -PI2 + 0.30, head=(0.25, 0, 0), arms=(-0.4, 0.05)), ("b4+0.2", "jesus", dict(arms=(-1.15, 0.05)), 0.45), *thing("b4-0.10", "gleam", 0.10, -0.10, 0.0, 0.02, 0.80), ("m:free-0.1", "gleam", dict(s=0.9), 0.5),
        # and she stood up! All the way up!
        *place("b5-0.10", "room", "wom", things=("bentB",)), *room("b5-0.10"), *wom("b5-0.10", 0.0, 0.0, 0.45), ("b5+0.25", "bentB", dict(look=0.0), 1.5), ("m:way-0.1", "wom", dict(joy=1.0, arms=(-1.2, 0.8), face=0.15), 0.35), ("m:way+0.6", "wom", dict(head=(-0.22, 0, 0)), 0.35),
        *place("m:thanked-0.12", "room", "wom", "jesus", things=("bentB", "crw")), *room("m:thanked-0.12", True), ("m:thanked-0.12", "crw", dict(look=0.6), 0.04), *jesus("m:thanked-0.12", 0.62, 0.35, -0.45, joy=0.8, s=0.90), *wom("m:thanked-0.12", -0.20, 0.0, 0.0, 0.0, joy=1.0, arms=(-2.75, 0.35), head=(-0.25, 0, 0)), *hop("m:thanked+0.1", "wom", 5, 0.08, 0.15),
        # but the man in charge got angry
        *place("b6-0.10", "room", "boss"), *room("b6-0.10"), *boss("b6-0.10", 0.0, 0.0, 0.2, arms="hips"), *shake("b6+0.6", "boss", 4, 0.22, 0.14), ("m:nott-0.1", "boss", dict(face=0.0, armL=(-1.6, 0.45), armR=(-0.6, 0.3)), 0.2), ("m:rest-0.1", "boss", dict(armL=(-2.7, 0.15)), 0.2), *[(f"m:rest+{0.1 + 0.2 * i:.2f}", "boss", dict(armL=(-2.35 if i % 2 else -2.7, 0.15)), 0.16) for i in range(6)], ("m:back-0.05", "boss", dict(armL=(-1.5, 1.0), face=0.3), 0.25),
        # you untie your donkey on the day of rest
        *place("b7-0.10", "room", "jesus", "boss"), *room("b7-0.10"), *jesus("b7-0.10", -0.46, 0.0, PI2 - 0.45), *boss("b7-0.10", 0.48, 0.05, -PI2 + 0.45, arms="hips"), ("b7+0.4", "jesus", dict(armL=(-1.3, 0.3)), 0.3),
        *place("m:donkey-0.12", "street", "boss", things=("jen", "trg", "post")), *street("m:donkey-0.12"), *thing("m:donkey-0.12", "post", -0.95, 0.65), *who("m:donkey-0.12", "boss", -0.62, 0.05, PI2 - 0.2, armL=(-1.1, 0.1)), (("m:donkey-0.12"), "jen", dict(vis=1.0, x=-0.05, y=0.35, z=0.0, s=0.80, face=PI2, eyes=0.0), 0.04), *thing("m:donkey-0.12", "trg", 0.95, 0.35, 0.0, 0.62), ("m:donkey+0.5", "jen", dict(x=0.08), 0.9), ("m:donkey+0.5", "boss", dict(x=-0.52), 0.9),
        *place("m:why-0.12", "room", "jesus", "wom", things=("bentB",)), *room("m:why-0.12"), *jesus("m:why-0.12", 0.46, 0.0, -0.25, armR=(-1.3, 0.75)), *wom("m:why-0.12", -0.46, 0.0, 0.2, 0.0, joy=0.6),
        # he had nothing to say, and all the people were so happy
        *place("b8-0.10", "room", "boss"), *room("b8-0.10"), *boss("b8-0.10", 0.0, 0.0, 0.0, sad=0.8, arms=(-0.4, 0.1)), ("b8+0.4", "boss", dict(armL=(-1.9, 0.10)), 0.25), ("b8+1.0", "boss", dict(armL=(-0.3, 0.05), head=(0.25, 0, 0)), 0.4),
        *place("m:people-0.12", "room", "jesus", "wom", things=("bentB", "crw")), *room("m:people-0.12", True), ("m:people-0.12", "crw", dict(look=1.0), 0.04), *jesus("m:people-0.12", 0.42, 0.10, -0.15, joy=0.9), *wom("m:people-0.12", -0.42, 0.05, 0.1, 0.0, joy=1.0, arms=(-2.6, 0.4)), *hop("m:people+0.1", "wom", 5, 0.08, 0.15),
        # who do you know, that's always looking down?
        *place("b9-0.10", "street", "pip", things=("lil",)), *street("b9-0.10"), *thing("b9-0.10", "lil", 0.62, 0.05, 0.0, 0.8), *pip("b9-0.10", -0.06, -0.45, 0.15, s=0.76, head=(0.40, 0, 0)), ("m:down-0.1", "pip", dict(head=(0.0, 0, 0), face=0.0), 0.5),
    ],
    shots=[
        ("b1-0.10", (0.22, 0.0, 0.80), -90, 6, 4.0, 45, 0.10),
        ("m:feet-0.12", (0.26, 0.0, 0.72), -90, 5, 3.5, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.02), -90, 17, 2.15, 45, 0.04),
        ("m:didnt-0.12", (0.0, 0.1, 0.90), -90, 6, 4.8, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.72), -90, 5, 3.2, 45, 0.06),
        ("b4-0.10", (0.0, 0.0, 0.96), -90, 4, 3.6, 45, 0.06),
        ("b5-0.10", (0.14, 0.0, 0.84), -90, 5, 4.0, 45, 0.06),
        ("m:thanked-0.12", (0.0, 0.0, 0.90), -90, 4, 3.7, 45, 0.06),
        ("b6-0.10", (0.05, 0.1, 1.00), -90, 5, 4.6, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 1.00), -90, 3, 3.4, 45, 0.08),
        ("m:donkey-0.12", (0.0, 0.0, 0.94), -90, 4, 3.8, 45, 0.05),
        ("m:why-0.12", (0.18, 0.2, 0.86), -90, 7, 5.4, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.94), -90, 4, 3.8, 45, 0.05),
        ("m:people-0.12", (0.0, 0.0, 0.96), -90, 4, 3.3, 45, 0.06),
        ("b9-0.10", (0.0, 0.1, 1.00), -90, 5, 4.5, 45, 0.05),
        (None, (0.08, 0.0, 0.58), -90, 8, 3.6, 45, 0.08),
    ],
    sfx=[("m:free-0.1", "sparkle.wav", 0.07), ("b5+0.4", "zip-up.wav", 0.05), ("m:nott-0.05", "stomp.wav", 0.05), ("m:people+0.0", "crowd_shout.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

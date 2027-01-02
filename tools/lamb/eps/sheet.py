"""Little Lamb Stories EP119: a giant sheet full of animals (Acts 10). Family-friendly: lunch, a riddle and a full house."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(roof=("deck",), street=("hA", "hB"), door=("hB", "doorA"), house=("room1",), out=())
WHO = ("pet", "m1", "m2", "sol", "cor", "pip")
ZOO = ("lio", "cam", "pg", "gt", "bd1", "bd2", "bd3", "snk", "frg")
THINGS = ("shA", "crw", "potA", "smk", "roomL", "beamL", "helmA", "helmB", "cloudA", "bubl", "bow1") + ZOO
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    if st.state["snk"]["vis"] > 0.5:
        P.viper_pose(st.A["snk"]["root"], [((0.5 - q) * 0.55, 0.05 * math.sin(9 * q + 3 * t), 0.03 + 0.09 * max(0.0, 1 - 2 * q) + (0.16 * max(0.0, q - 0.75) * 4)) for q in [i / 24 for i in range(25)]], (0.2, -1, 0.1))
    c = st.state["crw"]
    if c["vis"] > 0.5:
        P.guests_pose(st.A["crw"]["root"], t, c["look"])


def roof(t):
    return thing(t, "deck", 0.0, 0.35)


def street(t):
    return thing(t, "hA", -1.10, 2.0, 0.20, 1.35) + thing(t, "hB", 1.25, 2.3, -0.25, 1.35)


def gate(t):
    """In front of the house door."""
    return thing(t, "hB", -0.35, 1.45, 0.0, 1.75) + thing(t, "doorA", 0.0, 0.52)


def house(t):
    return thing(t, "room1", 0.0, 0.75) + [(t, "roomL", dict(vis=1.0, x=-0.60, y=-1.2, z=1.55, lit=0.8), 0.04)]


def pet(t, x, y, face, **ch):
    return who(t, "pet", x, y, face, **ch)


def sheet(t, x, y, z, s=0.80):
    """The sheet with all the animals in it."""
    k = thing(t, "shA", x, y, 0.0, s, z)
    for n, ax, ay, rz, q in (("lio", -0.52, 0.10, 0.55, 0.50), ("cam", 0.12, 0.38, -0.30, 0.52), ("pg", 0.50, -0.06, -0.5, 0.85), ("gt", -0.12, 0.05, 0.25, 0.62), ("bd1", -0.42, -0.34, 0.3, 0.9), ("bd2", 0.245, -0.14, -0.2, 0.9), ("bd3", 0.72, 0.28, -0.4, 0.9), ("snk", 0.36, -0.37, 0.0, 0.9), ("frg", -0.08, -0.40, 0.2, 1.0)):
        k += thing(t, n, ax, ay, 0.0, q, 0.03 + 0.10 * (abs(ax) / 0.8) ** 2, hold="shA.robe", face=rz)
    return k


EP = dict(
    slug="sheet", title="A SHEET FULL OF ANIMALS", ref="Acts 10",
    verse=["\u201cWhat God hath cleansed,", "that call not thou common.\u201d"],
    verse_ref="ACTS 10:15 (KJV)",
    vo=dict(
        text=("Peter was hungry. And then a giant sheet came down from the sky. Full of animals!\n"
              "He was up on the roof, praying. And lunch wasn't ready yet. And he saw it. A big sheet, held up by the four corners. With birds! And snakes! All of them!\n"
              "And a voice said, \"Get up, Peter. Eat.\" \"Oh no, Lord! I've never eaten anything like that! It's not allowed!\"\n"
              "And the voice said, \"If God made it clean... don't you call it dirty.\" Three times. And then it was gone.\n"
              "Peter had no idea what it meant. And right then, somebody was at the gate.\n"
              "Three men. They came from a Roman soldier, called Cornelius. And Peter wasn't supposed to go into a house like that.\n"
              "And now he got it. It was never about lunch.\n"
              "So he went. And the house was full of people, waiting for him!\n"
              "And he said, \"Now I see. God doesn't have favorites.\"\n"
              "Who's somebody that you never sit with?"),
        beats=["Peter was hungry. And", "He was up on", "And a voice said,", "And the voice said,", "Peter had no idea", "Three men. They came", "And now he got", "So he went. And", "And he said, \"Now", "Who's somebody that you"],
        marks={"giant": "And then a giant", "animals": "Full of animals", "roof": "He was up", "lunch": "And lunch", "saw": "And he saw", "big": "A big sheet", "birds": "With birds", "snakes": "And snakes", "all": "All of them", "voice": "And a voice", "ohno": "\"Oh no, Lord", "never": "I've never", "allowed": "It's not allowed", "clean": "\"If God made", "three": "Three times", "gone": "And then it was gone", "right": "And right then", "men": "Three men", "roman": "They came from", "supposed": "And Peter wasn't", "got": "And now he got", "about": "It was never", "went": "So he went", "full": "And the house", "now": "\"Now I see", "fav": "God doesn't", "sit": "never sit with"},
        hold=3.6),
    music=dict(sad="m:supposed", resolve="b8"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:voice-0.12", "morning", 0.04), ("b4-0.10", "story", 0.04), ("m:supposed-0.12", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:three+0.0", "m:gone-0.2", "3 TIMES")],
    clip_ok=[(n, "*") for n in THINGS + ("deck", "hA", "hB", "doorA", "room1")],
    touch=[("m1", "m2"), ("m1", "sol"), ("m2", "sol"), ("pet", "cor")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), m1=dict(preset="man1", robe=(0.52, 0.46, 0.30), brows=True, s=0.0), m2=dict(preset="man4", robe=(0.40, 0.44, 0.52), beard=False, brows=True, s=0.0),
        sol=dict(preset="man4", robe=(0.46, 0.26, 0.20), brows=True, s=0.0), cor=dict(preset="man4", robe=(0.56, 0.20, 0.17), hair=(0.30, 0.19, 0.12), beard=False, brows=True, sash="gold", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        deck=dict(kind="roofdeck", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), doorA=dict(kind="boltdoor", vis=0.0, args=dict(w=0.62, h=1.20)), room1=dict(kind="openhouse", vis=0.0, args=dict(w=3.7, d=2.2, h=1.90, hole=False)),
        shA=dict(kind="bigsheet", vis=0.0), lio=dict(kind="lion", vis=0.0), cam=dict(kind="camel", vis=0.0), pg=dict(kind="pig", vis=0.0), gt=dict(kind="goat", vis=0.0), snk=dict(kind="viper", vis=0.0), frg=dict(kind="frog", vis=0.0),
        bd1=dict(kind="bird", vis=0.0, args=dict(col=(0.30, 0.44, 0.60))), bd2=dict(kind="bird", vis=0.0, args=dict(col=(0.66, 0.30, 0.22))), bd3=dict(kind="bird", vis=0.0, args=dict(col=(0.86, 0.66, 0.24))),
        crw=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 7)), s=0.82, gap=0.50)), potA=dict(kind="cookpot", vis=0.0), smk=dict(kind="steam", vis=0.0), bow1=dict(kind="soupbowl", vis=0.0),
        roomL=dict(kind="glow", vis=0.0, args=dict(power=30.0, r=0.01, count=0)), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.46, r1=0.20, power=46.0, a=0.10)), helmA=dict(kind="helmet", vis=0.0), helmB=dict(kind="helmet", vis=0.0), cloudA=dict(kind="cloud", vis=0.0), bubl=dict(kind="cloud", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # Peter was hungry, and then a giant sheet came down
        *place("0", "roof", "pet"), *roof("0"), *pet("0", 0.0, 0.10, 0.0, arms=(-0.95, -0.42), sad=0.5, head=(0.15, 0, 0)), *[(f"{0.3 + 0.26 * i:.2f}", "pet", dict(head=(0.15, 0.10 if i % 2 else -0.10, 0)), 0.24) for i in range(4)],
        *place("m:giant-0.12", "roof", "pet", things=("shA",) + ZOO), *roof("m:giant-0.12"), *pet("m:giant-0.12", -0.55, -0.20, PI - 0.5, head=(-0.30, 0, 0), arms=(-1.0, 0.7)), *sheet("m:giant-0.12", 0.22, 0.95, 3.6), ("m:giant+0.0", "shA", dict(z=1.55), 2.4), ("m:animals+0.0", "pet", dict(arms=(-1.6, 0.9), lean=0.12), 0.25),
        # he was up on the roof, praying; lunch wasn't ready
        *place("b1-0.10", "roof", "pet"), *roof("b1-0.10"), *pet("b1-0.10", 0.0, 0.10, 0.0, kneel=0.75, arms="pray", eyes=1.0, head=(0.18, 0, 0)),
        *place("m:lunch-0.12", "street", "m1", things=("potA", "smk")), *street("m:lunch-0.12"), *thing("m:lunch-0.12", "potA", 0.30, -0.05, 0.0, 1.1), *thing("m:lunch-0.12", "smk", 0.30, -0.05, 0.0, 0.9, 0.55), *who("m:lunch-0.12", "m1", -0.42, 0.05, PI2 - 0.35, armL=(-1.15, 0.05)), *[(f"m:lunch+{0.1 + 0.3 * i:.2f}", "m1", dict(armL=(-1.15, 0.22 if i % 2 else -0.08)), 0.28) for i in range(5)],
        *place("m:saw-0.12", "roof", "pet"), *roof("m:saw-0.12"), *pet("m:saw-0.12", 0.0, 0.0, 0.0, arms=(-0.6, 0.1)), ("m:saw+0.1", "pet", dict(head=(-0.35, 0, 0.15), arms=(-1.3, 0.8), lean=0.10), 0.3),
        *place("m:big-0.12", "out", things=("shA",) + ZOO), *sheet("m:big-0.12", 0.0, 0.2, 2.2, 0.95), ("m:big+0.0", "shA", dict(z=0.62), 2.6),
        ("m:birds-0.1", "bd1", dict(z=0.22), 0.14), ("m:birds+0.05", "bd1", dict(z=0.06), 0.14), ("m:birds+0.0", "bd2", dict(z=0.20), 0.14), ("m:birds+0.15", "bd2", dict(z=0.05), 0.14), ("m:birds+0.1", "bd3", dict(z=0.26), 0.14), ("m:birds+0.25", "bd3", dict(z=0.12), 0.14), ("m:snakes-0.05", "snk", dict(s=1.15), 0.2), ("m:snakes+0.5", "snk", dict(s=1.0), 0.25), *[(f"m:all+{0.12 * i:.2f}", n, dict(z=0.14 if i % 2 == 0 else 0.05), 0.11) for i in range(8) for n in ("lio", "pg", "gt", "frg")],
        # get up, Peter. Eat.
        *place("m:voice-0.12", "roof", "pet", things=("beamL",)), *roof("m:voice-0.12"), *pet("m:voice-0.12", -0.12, 0.05, 0.35, kneel=0.75, head=(-0.25, 0, 0)), *thing("m:voice-0.12", "beamL", 0.55, 0.35, 0.0, 1.0), ("m:voice+1.2", "pet", dict(kneel=0.0), 0.5),
        *place("m:ohno-0.12", "roof", "pet"), *roof("m:ohno-0.12"), *pet("m:ohno-0.12", 0.0, 0.0, 0.0, arms=(-1.35, 0.7), sad=0.6), *shake("m:ohno+0.0", "pet", 6, 0.30, 0.14), ("m:never+0.0", "pet", dict(armL=(-1.95, -0.25), armR=(-0.8, 0.3)), 0.3), ("m:allowed-0.05", "pet", dict(arms=(-1.45, -0.32)), 0.3), *shake("m:allowed+0.1", "pet", 4, 0.28, 0.13),
        # if God made it clean, don't you call it dirty
        *place("b3-0.10", "roof", "pet", things=("shA",) + ZOO), *roof("b3-0.10"), *pet("b3-0.10", -0.55, -0.20, PI - 0.6, head=(-0.12, 0, 0)), *sheet("b3-0.10", 0.22, 0.95, 0.95), ("m:clean+1.0", "pet", dict(armR=(-1.95, -0.42)), 0.35),
        *place("m:three-0.12", "out", things=("shA",) + ZOO), *sheet("m:three-0.12", 0.0, 0.2, 0.62, 0.95), ("m:three+0.0", "shA", dict(z=1.15), 0.24), ("m:three+0.24", "shA", dict(z=0.62), 0.24), ("m:three+0.52", "shA", dict(z=1.15), 0.24), ("m:three+0.76", "shA", dict(z=0.62), 0.24), ("m:gone-0.15", "shA", dict(z=4.4), 1.3),
        # Peter had no idea; somebody was at the gate
        *place("m:gone+1.10", "roof", "pet"), *roof("m:gone+1.10"), *pet("m:gone+1.10", 0.0, 0.0, 0.0, head=(-0.35, 0, 0.1), arms=(-0.8, 0.5), sad=0.3), ("b4-0.1", "pet", dict(armL=(-0.3, 0.1), armR=(-2.05, -0.42), head=(0, 0.16, 0.2)), 0.35), ("b4+1.3", "pet", dict(head=(0, -0.14, -0.2)), 0.4),
        *place("m:right-0.12", "door", "m2"), *gate("m:right-0.12"), *who("m:right-0.12", "m2", -0.10, -0.12, PI + 0.25, armL=(-1.5, 0.05)), *[(f"m:right+{0.5 + 0.22 * i:.2f}", "m2", dict(armL=(-1.62 if i % 2 else -1.35, 0.05)), 0.12) for i in range(6)],
        # three men, from a Roman soldier called Cornelius
        *place("b5-0.10", "street", "m1", "m2", "sol", things=("helmA",)), *street("b5-0.10"), *who("b5-0.10", "sol", 0.0, 0.0, 0.0), *thing("b5-0.10", "helmA", 0.0, 0.0, 0.0, 1.0, 1.205, hold="sol.robe"), *who("b5-0.10", "m1", -0.68, 0.20, 0.1), *who("b5-0.10", "m2", 0.68, 0.20, -0.1),
        *place("m:roman-0.12", "house", "cor", things=("helmB",)), *house("m:roman-0.12"), *who("m:roman-0.12", "cor", 0.0, 0.05, 0.0, arms="hips"), *thing("m:roman-0.12", "helmB", 0.0, 0.0, 0.0, 1.0, 1.205, hold="cor.robe"), ("m:roman+1.2", "cor", dict(armL=(-1.70, -0.45), armR=(-0.4, 0.1)), 0.3), *nod("m:roman+1.3", "cor", 2),
        *place("m:supposed-0.12", "door", "pet"), *gate("m:supposed-0.12"), *pet("m:supposed-0.12", -0.10, -0.30, 0.5, sad=0.5, armR=(-1.95, -0.30)), ("m:supposed+0.6", "pet", dict(face=PI - 0.7), 0.4), ("m:supposed+1.6", "pet", dict(face=0.2, armR=(-0.8, 0.5), armL=(-0.8, 0.5)), 0.4),
        # and now he got it
        *place("b6-0.10", "roof", "pet"), *roof("b6-0.10"), *pet("b6-0.10", 0.0, 0.0, 0.0, armR=(-1.95, -0.30), sad=0.2), ("m:got+0.5", "pet", dict(armR=(-2.7, 0.25), sad=0.0, joy=1.0, head=(-0.1, 0, 0)), 0.2), *hop("m:got+0.5", "pet", 2, 0.08, 0.14), *shake("m:about+0.1", "pet", 4, 0.24, 0.14),
        # so he went, and the house was full
        *place("b7-0.10", "street", "pet", "m1", "sol", things=("helmA",)), *street("b7-0.10"), *pet("b7-0.10", 0.0, 0.0, PI2 - 0.5, walk=1.0, joy=0.5), *who("b7-0.10", "m1", -0.72, 0.15, PI2 - 0.5, walk=1.0), *who("b7-0.10", "sol", 0.72, 0.15, PI2 - 0.5, walk=1.0), *thing("b7-0.10", "helmA", 0.0, 0.0, 0.0, 1.0, 1.205, hold="sol.robe"),
        *place("m:full-0.12", "house", "pet", "cor", things=("crw",)), *house("m:full-0.12"), *thing("m:full-0.12", "crw", 0.0, 0.75), ("m:full-0.12", "crw", dict(look=0.7), 0.04), *pet("m:full-0.12", -0.44, -0.20, PI - 0.5), *who("m:full-0.12", "cor", 0.36, 0.05, -0.55, joy=1.0, arms=(-1.6, 0.8)), ("m:full+0.5", "pet", dict(arms=(-1.3, 0.8), lean=0.08), 0.3),
        # God doesn't have favorites
        *place("b8-0.10", "house", "pet", things=("crw",)), *house("b8-0.10"), *thing("b8-0.10", "crw", 0.0, 0.90), ("b8-0.10", "crw", dict(look=0.0), 0.04), *pet("b8-0.10", 0.0, 0.0, 0.0, armL=(-1.6, 0.5), joy=0.5), ("m:fav-0.1", "pet", dict(arms=(-1.3, 0.95)), 0.35), *shake("m:fav+0.2", "pet", 3, 0.20, 0.16),
        # who's somebody that you never sit with?
        *place("b9-0.10", "street", "pip", things=("lio",)), *street("b9-0.10"), *thing("b9-0.10", "lio", 0.42, 0.35, 0.0, 0.72, 0.0, face=-0.3), *pip("b9-0.10", -0.32, -0.45, PI2 - 0.3, s=0.72), ("b9+0.9", "pip", dict(face=0.0), 0.4), *nod("m:sit-0.05", "pip", 3),
    ],
    shots=[
        ("m:giant-0.12", (0.0, 0.0, 0.98), -90, 5, 3.4, 45, 0.10),
        ("b1-0.10", (0.0, 0.2, 1.16), -90, 5, 5.2, 45, 0.05),
        ("m:lunch-0.12", (0.0, 0.1, 0.78), -90, 9, 4.0, 45, 0.06),
        ("m:saw-0.12", (0.0, 0.1, 0.92), -90, 6, 4.2, 45, 0.05),
        ("m:big-0.12", (0.0, 0.0, 0.98), -90, 4, 3.4, 45, 0.06),
        ("m:voice-0.12", (0.0, 0.1, 1.28), -90, 5, 5.7, 45, 0.05),
        ("m:ohno-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.96), -90, 5, 3.5, 45, 0.06),
        ("m:three-0.12", (0.0, 0.2, 1.06), -90, 6, 5.0, 45, 0.05),
        ("m:gone+1.10", (0.0, 0.1, 1.28), -90, 5, 5.7, 45, 0.04),
        ("m:right-0.12", (0.0, 0.0, 0.96), -90, 5, 3.6, 45, 0.06),
        ("b5-0.10", (0.0, 0.2, 0.92), -90, 6, 4.2, 45, 0.06),
        ("m:roman-0.12", (0.0, 0.1, 0.94), -90, 5, 4.8, 45, 0.05),
        ("m:supposed-0.12", (0.0, 0.0, 0.94), -90, 4, 3.8, 45, 0.06),
        ("b6-0.10", (0.0, 0.1, 0.92), -90, 6, 4.2, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.98), -90, 5, 3.6, 45, 0.06),
        ("m:full-0.12", (0.0, 0.1, 0.94), -90, 5, 4.9, 45, 0.05),
        ("b8-0.10", (0.0, 0.2, 0.92), -90, 7, 4.8, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.96), -90, 5, 4.0, 45, 0.06),
        (None, (0.05, 0.0, 0.60), -90, 8, 4.0, 45, 0.08),
    ],
    sfx=[("m:giant+0.2", "sparkle.wav", 0.06), ("m:snakes+0.0", "boing.wav", 0.04), ("m:three+0.0", "puff.wav", 0.05), ("m:three+0.52", "puff.wav", 0.05), ("m:gone-0.1", "zip-up.wav", 0.05), ("m:right+0.6", "knock.wav", 0.07), ("m:full+0.0", "crowd_shout.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

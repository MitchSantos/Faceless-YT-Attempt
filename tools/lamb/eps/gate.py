"""Little Lamb Stories EP132: the man at the gate (Acts 3:1-10). Family-friendly and gentle."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(gate=("gt",), inside=("crt",), out=())
WHO = ("beg", "pet", "jon", "f1", "f2", "w1", "m1", "pip")
THINGS = ("mt", "bwl", "c1", "folk", "beamL", "heartA")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])


def gate(t, y=1.1):
    return thing(t, "gt", 0.0, y)


def beg(t, x=0.0, y=0.0, face=0.0, **ch):
    """He sits on his mat with his bowl in front of him."""
    return thing(t, "mt", x, y - 0.07, 0.0, 0.92) + who(t, "beg", x, y, face, **dict(dict(kneel=1.0), **ch))


EP = dict(
    slug="gate", title="HE ASKED FOR A COIN", ref="Acts 3",
    verse=["\u201cSilver and gold have I none;", "but such as I have", "give I thee.\u201d"],
    verse_ref="ACTS 3:6 (KJV)",
    vo=dict(
        text=("He asked them for a coin. And they didn't have one.\n"
              "He had never walked. Not once in his whole life. So every day, somebody carried him to the gate of the temple. And he sat there, and he asked for money.\n"
              "And one day, Peter and John came by. And they stopped. \"Look at us,\" said Peter.\n"
              "So he looked up. And he held out his hand.\n"
              "And Peter said, \"I don't have any silver. And I don't have any gold. But what I have, I'll give you.\"\n"
              "\"In the name of Jesus... get up, and walk.\" And he took him by the hand.\n"
              "And his feet got strong! And he stood up! And he walked! And then, he jumped!\n"
              "And he jumped all the way into the temple! And everybody stared. \"Isn't that the man from the gate?\"\n"
              "He only asked for a coin.\n"
              "What are you asking for... that's too small?"),
        beats=["He asked them for", "He had never walked.", "And one day, Peter", "So he looked up.", "And Peter said, \"I", "\"In the name of", "And his feet got", "And he jumped all", "He only asked for", "What are you asking"],
        marks={"didnt": "And they didn't", "once": "Not once", "every": "So every day", "sat": "And he sat", "stopped": "And they stopped", "look": "\"Look at us", "held": "And he held out", "silver": "\"I don't have any silver", "gold": "And I don't have any gold", "but": "But what I have", "name": "\"In the name", "up": "get up", "took": "And he took him", "stood": "And he stood up", "walked": "And he walked", "jumped": "And then, he jumped", "into": "And he jumped all", "stared": "And everybody stared", "isnt": "\"Isn't that", "small": "that's too small"},
        hold=3.6),
    music=dict(sad="m:once", resolve="m:stood"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b6-0.10", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("gt", "crt")],
    touch=[("beg", "pet"), ("pet", "jon"), ("beg", "f1"), ("beg", "f2")],
    near={("beg", "pet"): 0.44},
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        beg=dict(preset="man4", robe=(0.38, 0.42, 0.36), hair=(0.24, 0.14, 0.08), brows=True, s=0.0), pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), jon=dict(preset="man4", robe=(0.30, 0.46, 0.50), beard=False, brows=True, s=0.0), f1=dict(preset="man1", s=0.0), f2=dict(preset="man2", s=0.0), w1=dict(preset="woman1", s=0.0), m1=dict(preset="elder", robe=(0.44, 0.30, 0.40), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        gt=dict(kind="gate", vis=0.0), crt=dict(kind="court", vis=0.0), mt=dict(kind="mat", vis=0.0), bwl=dict(kind="begbowl", vis=0.0), c1=dict(kind="coin", vis=0.0, args=dict(r=0.06)), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.76, gap=0.50)), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.62, r1=0.26, power=46.0, a=0.10)), heartA=dict(kind="heart", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he asked for a coin; they didn't have one
        *place("0", "gate", "beg", "pet", "jon", things=("mt", "bwl")), *gate("0"), *beg("0", -0.35, -0.10, PI2 - 0.55, armL=(-1.35, 0.10), head=(-0.20, 0, 0)), *held("0", "bwl", "beg.L", 0.02, -0.02, 0.03, 1.1), *who("0", "pet", 0.50, 0.0, -0.75), *who("0", "jon", 0.86, 0.50, -0.6), ("m:didnt-0.05", "pet", dict(arms=(-0.75, 0.75)), 0.3), *shake("m:didnt+0.2", "jon", 4, 0.25, 0.13),
        # he had never walked
        *place("b1-0.10", "gate", "beg", things=("mt",)), *gate("b1-0.10"), *beg("b1-0.10", 0.0, 0.0, 0.0, sad=0.8, head=(0.12, 0, 0)), ("m:once+0.1", "beg", dict(head=(0.32, 0, 0), arms=(-0.6, 0.05)), 0.4),
        *place("m:every-0.12", "gate", "beg", "f1", "f2", things=("mt",)), *gate("m:every-0.12"), *thing("m:every-0.12", "mt", -1.2, 0.0, 0.0, 0.92, 0.42), *who("m:every-0.12", "beg", -1.2, 0.0, 0.0, kneel=1.0, z=0.45), *who("m:every-0.12", "f1", -2.0, 0.05, PI2 - 0.15, arms=(-0.95, 0.10)), *who("m:every-0.12", "f2", -0.40, 0.05, PI2 - 0.15, arms=(-0.25, 0.10)), *[("m:every-0.05", n, dict(x=x), 2.6) for n, x in (("mt", 0.10), ("beg", 0.10), ("f1", -0.70), ("f2", 0.90))],
        *place("m:sat-0.12", "gate", "beg", "w1", "m1", things=("mt", "bwl")), *gate("m:sat-0.12"), *beg("m:sat-0.12", 0.0, -0.10, 0.0, armL=(-1.2, 0.15)), *held("m:sat-0.12", "bwl", "beg.L", 0.02, -0.02, 0.03, 1.1), *who("m:sat-0.12", "w1", -1.5, 1.85, PI2 - 0.2), *who("m:sat-0.12", "m1", 1.5, 0.45, -PI2 + 0.2), ("m:sat-0.05", "w1", dict(x=0.70), 2.6), ("m:sat-0.05", "m1", dict(x=-0.75), 2.6),
        # Peter and John came by, and they stopped
        *place("b2-0.10", "gate", "beg", "pet", "jon", things=("mt", "bwl")), *gate("b2-0.10"), *beg("b2-0.10", -0.62, -0.15, 0.35, sad=0.4, head=(0.25, 0, 0), armL=(-1.2, 0.15)), *held("b2-0.10", "bwl", "beg.L", 0.02, -0.02, 0.03, 1.1), *who("b2-0.10", "pet", 1.55, 0.20, -PI2 + 0.3), *who("b2-0.10", "jon", 1.95, 0.34, -PI2 + 0.3), ("b2-0.05", "pet", dict(x=0.28), 1.7), ("b2-0.05", "jon", dict(x=0.74), 1.7), ("m:look-0.05", "pet", dict(armR=(-1.2, 0.3), head=(0.18, 0, 0)), 0.3),
        # he looked up, he held out his hand
        *place("b3-0.10", "gate", "beg", things=("mt",)), *gate("b3-0.10"), *beg("b3-0.10", 0.0, 0.0, 0.35, s=1.05, sad=0.3, head=(0.30, 0, 0)), ("b3+0.2", "beg", dict(head=(-0.25, 0, 0.1), sad=0.0), 0.45), ("m:held-0.05", "beg", dict(armL=(-1.55, 0.15), joy=0.4), 0.4),
        # no silver, no gold
        *place("b4-0.10", "gate", "pet", "jon"), *gate("b4-0.10"), *who("b4-0.10", "pet", -0.18, -0.05, -0.20, s=1.0, head=(0.15, 0, 0)), *who("b4-0.10", "jon", 0.55, 0.35, -0.35), ("m:silver+0.3", "pet", dict(arms=(-0.75, 0.80)), 0.3), *shake("m:silver+0.8", "pet", 3, 0.22, 0.14), *shake("m:gold+0.3", "pet", 3, 0.22, 0.14), ("m:but-0.05", "pet", dict(arms="down", armR=(-1.35, 0.10), joy=0.6), 0.4),
        # in the name of Jesus, get up and walk
        *place("b5-0.10", "gate", "beg", "pet", "jon", things=("mt", "beamL")), *gate("b5-0.10"), *beg("b5-0.10", -0.36, -0.10, PI2 - 0.30, head=(-0.22, 0, 0)), *who("b5-0.10", "pet", 0.17, -0.06, -1.20, head=(0.15, 0, 0), armR=(-1.0, 0.05)), *who("b5-0.10", "jon", 0.80, 0.55, -0.6), *thing("b5-0.10", "beamL", -0.30, 0.45, 0.0, 1.0), ("m:up-0.1", "pet", dict(armR=(-1.8, 0.10)), 0.3), ("m:took-0.05", "beg", dict(armL=(-1.95, 0.0)), 0.3), ("m:took+0.0", "pet", dict(armR=(-0.85, 0.0), lean=0.12), 0.35), ("m:took+0.7", "beg", dict(kneel=0.6, armL=(-1.55, 0.0)), 0.5), ("m:took+0.7", "pet", dict(armR=(-1.0, 0.0)), 0.5),
        # strong feet: he stood, he walked, he jumped
        *place("b6-0.10", "gate", "beg", "pet", things=("mt",)), *gate("b6-0.10"), *thing("b6-0.10", "mt", -0.36, -0.17, 0.0, 0.92), *who("b6-0.10", "beg", -0.30, -0.10, 0.3, kneel=0.75, s=0.98, head=(0.35, 0, 0)), *who("b6-0.10", "pet", 0.70, 0.35, -0.7, joy=0.6), ("m:stood-0.1", "beg", dict(kneel=0.0, head=(0, 0, 0), joy=0.8), 0.45), ("m:walked-0.1", "beg", dict(x=-0.14, y=-0.70, face=0.0, arms=(-0.8, 0.9)), 0.9), ("m:jumped-0.05", "beg", dict(arms=(-2.5, 0.5), joy=1.0, z=0.34), 0.28), ("m:jumped+0.25", "beg", dict(z=0.0), 0.22), ("m:jumped+0.55", "beg", dict(z=0.30), 0.25), ("m:jumped+0.82", "beg", dict(z=0.0), 0.2),
        # into the temple
        *place("b7-0.10", "inside", "beg", things=("folk",)), *thing("b7-0.10", "crt", 0.0, 1.0), *thing("b7-0.10", "folk", 0.0, 0.80), *who("b7-0.10", "beg", -1.45, -0.20, PI2 - 0.4, arms=(-2.5, 0.5), joy=1.0), ("b7-0.05", "beg", dict(x=-0.70, z=0.30), 0.40), ("b7+0.36", "beg", dict(x=-0.45, z=0.0), 0.25), ("b7+0.65", "beg", dict(x=-0.10, z=0.30), 0.35), ("b7+1.02", "beg", dict(x=0.10, z=0.0, face=0.0), 0.25), ("m:stared+0.0", "beg", dict(arms=(-0.8, 0.8)), 0.4),
        *place("m:isnt-0.12", "inside", "f1", "w1", "m1"), *thing("m:isnt-0.12", "crt", 0.0, 1.0), *who("m:isnt-0.12", "f1", -0.62, 0.0, 0.8), *who("m:isnt-0.12", "w1", 0.0, 0.35, -0.7), *who("m:isnt-0.12", "m1", 0.62, 0.0, -0.75), ("m:isnt-0.05", "f1", dict(armL=(-1.7, 0.4), head=(0, 0, 0.3)), 0.3), ("m:isnt+0.4", "w1", dict(arms=(-2.1, -0.28)), 0.3), *nod("m:isnt+0.6", "m1", 4),
        # he only asked for a coin
        *place("b8-0.10", "gate", things=("mt", "bwl")), *gate("b8-0.10"), *thing("b8-0.10", "mt", 0.0, 0.0, 0.0, 1.05), *thing("b8-0.10", "bwl", 0.0, -0.02, 0.0, 1.9, 0.045),
        # what are you asking for that's too small?
        *place("b9-0.10", "gate", "pip", things=("mt", "bwl")), *gate("b9-0.10"), *thing("b9-0.10", "mt", 0.40, 0.25, 0.0, 0.92), *thing("b9-0.10", "bwl", 0.36, -0.30, 0.0, 1.3), *pip("b9-0.10", -0.20, -0.30, 0.9, s=0.72), ("b9+0.8", "pip", dict(face=0.0), 0.35), *nod("m:small+0.4", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.10, 0.0, 0.94), -90, 7, 4.4, 45, 0.06),
        ("m:every-0.12", (0.0, 0.0, 0.80), -90, 7, 3.9, 45, 0.06),
        ("m:sat-0.12", (0.05, 0.1, 0.94), -90, 6, 5.2, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.90), -90, 7, 4.9, 45, 0.05),
        ("b3-0.10", (0.05, 0.1, 0.92), -90, 7, 4.7, 45, 0.05),
        ("b4-0.10", (0.05, 0.0, 0.76), -90, 6, 3.5, 45, 0.05),
        ("b5-0.10", (0.12, 0.0, 0.92), -90, 4, 3.7, 45, 0.05),
        ("b6-0.10", (0.05, 0.1, 0.90), -90, 6, 4.4, 45, 0.05),
        ("b7-0.10", (0.05, 0.0, 0.90), -90, 6, 4.4, 45, 0.05),
        ("m:isnt-0.12", (0.0, 0.2, 0.96), -90, 6, 5.0, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 0.92), -90, 5, 4.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.46), -90, 16, 3.6, 45, 0.06),
        (None, (0.05, 0.0, 0.60), -90, 9, 4.1, 45, 0.06),
    ],
    sfx=[("m:stood+0.0", "sparkle.wav", 0.08), ("m:jumped+0.0", "boing.wav", 0.07), ("b7+0.0", "boing.wav", 0.05), ("b7+0.65", "boing.wav", 0.05), ("m:stared+0.0", "crowd_shout.wav", 0.04), ("b8+0.1", "clink.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

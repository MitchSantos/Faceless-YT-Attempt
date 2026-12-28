"""Little Lamb Stories EP127: Gideon and the wet sheepskin (Judges 6:36-40). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(field=("rk", "ol"), out=())
WHO = ("gid", "f1", "f2", "pip")
THINGS = ("dry", "wetF", "dewA", "dewB", "bowl1", "thr", "spl", "bun", "beamL", "horn1", "mn", "strs", "heartA")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    pass


def field(t):
    return thing(t, "rk", -1.40, 1.7, 0.0, 0.95) + thing(t, "ol", 1.35, 2.0, 0.0, 1.1)


def night(t):
    return [(t, "strs", dict(x=0.0, y=3.6, vis=1.0, s=1.0), 0.02), (t, "mn", dict(x=0.72, y=3.2, z=2.85, s=0.85, vis=1.0), 0.02)]


EP = dict(
    slug="fleece", title="THE WET SHEEPSKIN TEST", ref="Judges 6",
    verse=["\u201cAnd God did so that night:", "for it was dry upon the fleece only,", "and there was dew on all the ground.\u201d"],
    verse_ref="JUDGES 6:40 (KJV)",
    vo=dict(
        text=("He asked God for a wet sheepskin. And then, he asked for a dry one.\n"
              "God had told Gideon, \"Go and save your people.\" And Gideon wasn't so sure.\n"
              "So he put a sheepskin on the ground, for the night. \"If the wool is wet in the morning, and the ground is dry... then I'll know.\"\n"
              "And in the morning, the ground was dry. And he squeezed the wool. And out came a whole bowl of water!\n"
              "So now he knew! Right?\n"
              "\"Please don't be mad,\" said Gideon. \"But... one more time? And this time, the other way around.\"\n"
              "And the next morning, there was water all over the ground. And the wool... was dry.\n"
              "And God didn't say, \"I already told you.\" He just did it again.\n"
              "And Gideon got up. And he went.\n"
              "How many times do you have to ask, before you're sure?"),
        beats=["He asked God for", "God had told Gideon,", "So he put a", "And in the morning,", "So now he knew!", "\"Please don't be mad,\"", "And the next morning,", "And God didn't say,", "And Gideon got up.", "How many times do"],
        marks={"dry1": "And then, he asked", "save": "\"Go and save", "sure": "And Gideon wasn't", "put": "So he put", "night": "for the night", "if": "\"If the wool", "know": "then I'll know", "ground": "the ground was dry", "sq": "And he squeezed", "bowl": "And out came", "right": "Right?", "mad": "\"Please don't", "more": "one more time", "way": "And this time", "all": "there was water", "wool": "And the wool", "was": "was dry.", "told": "\"I already", "again": "He just did", "went": "And he went", "many": "How many times"},
        hold=3.6),
    music=dict(sad="m:sure", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("m:if-0.12", "night", 0.04), ("b3-0.10", "morning", 0.04), ("b4-0.10", "story", 0.04), ("b6-0.10", "morning", 0.04), ("b7-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rk", "ol")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        gid=dict(preset="man4", robe=(0.78, 0.54, 0.20), skin=(0.60, 0.41, 0.27), brows=True, s=0.0), f1=dict(preset="man1", s=0.0), f2=dict(preset="man3", robe=(0.42, 0.48, 0.34), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rk=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), dry=dict(kind="fleece", vis=0.0), wetF=dict(kind="fleece", vis=0.0, args=dict(wet=True)), dewA=dict(kind="dew", vis=0.0, args=dict(hole=(0.0, 0.0, 0.62, 0.44))), dewB=dict(kind="dew", vis=0.0, args=dict(w=1.05, y0=-0.32, y1=0.32, count=160)),
        bowl1=dict(kind="washbowl", vis=0.0), thr=dict(kind="pour", vis=0.0), spl=dict(kind="splash", vis=0.0), bun=dict(kind="fleece", vis=0.0, args=dict(wet=True)), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.50, r1=0.22, power=46.0, a=0.10)), horn1=dict(kind="horn", vis=0.0), mn=dict(kind="moon", vis=0.0), strs=dict(kind="stars", vis=0.0), heartA=dict(kind="heart", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a wet one, and then a dry one
        *place("0", "field", "gid", things=("wetF",)), *field("0"), *who("0", "gid", 0.0, 0.62, 0.0, s=1.0, head=(0.20, 0, 0)), *thing("0", "wetF", 0.0, -0.30, 0.0, 1.0), ("0.8", "gid", dict(armL=(-1.2, 0.2)), 0.35), ("m:dry1+0.3", "wetF", dict(vis=0.0), 0.02), *thing("m:dry1+0.3", "dry", 0.0, -0.30, 0.0, 1.0), *thing("m:dry1+0.3", "dewA", 0.0, -0.30, 0.0, 1.0), ("m:dry1+0.35", "gid", dict(armL=(-0.6, 0.9), armR=(-0.6, 0.9), head=(0, 0, 0)), 0.3),
        # go and save your people. Who, me?
        *place("b1-0.10", "field", "gid", things=("beamL",)), *field("b1-0.10"), *who("b1-0.10", "gid", -0.18, 0.0, 0.35, head=(-0.25, 0, 0.1)), *thing("b1-0.10", "beamL", 0.55, 0.40, 0.0, 1.0), ("m:save+0.2", "gid", dict(armL=(-0.5, 0.2)), 0.3), ("m:sure-0.05", "gid", dict(head=(0, 0, -0.45), sad=0.6), 0.3), ("m:sure+0.6", "gid", dict(head=(0, 0, 0.2), armL=(-1.95, -0.30), armR=(-1.95, -0.30)), 0.35),
        # he put a sheepskin on the ground
        *place("b2-0.10", "field", "gid", things=("dry",)), *field("b2-0.10"), *who("b2-0.10", "gid", 0.0, 0.62, 0.0, lean=0.25, arms=(-1.3, 0.1)), *thing("b2-0.10", "dry", 0.0, 0.10, 0.0, 0.9, 0.62), ("m:put+0.3", "dry", dict(y=-0.30, z=0.0, s=1.0), 0.5), ("m:put+0.9", "gid", dict(lean=0.0, arms="hips"), 0.4),
        *place("m:if-0.12", "field", "gid", things=("dry", "strs", "mn")), *field("m:if-0.12"), *night("m:if-0.12"), *who("m:if-0.12", "gid", -0.12, 0.62, 0.0, lit=1.6, armL=(-1.55, 0.2), head=(0.15, 0, 0)), *thing("m:if-0.12", "dry", 0.0, -0.30, 0.0, 1.0), ("m:know-0.1", "gid", dict(head=(-0.20, 0, 0), arms="pray"), 0.4),
        # out came a whole bowl of water
        *place("b3-0.10", "field", "gid", things=("wetF",)), *field("b3-0.10"), *who("b3-0.10", "gid", 0.0, 0.62, 0.0, kneel=0.8, head=(0.25, 0, 0)), *thing("b3-0.10", "wetF", 0.0, -0.30, 0.0, 1.0), ("m:ground-0.05", "gid", dict(armR=(-1.0, 0.7)), 0.3),
        *place("m:sq-0.12", "field", "gid", things=("bun", "bowl1", "thr", "spl")), *field("m:sq-0.12"), *who("m:sq-0.12", "gid", 0.0, 0.30, 0.0, s=1.0, arms=(-1.25, -0.02)), *thing("m:sq-0.12", "bun", 0.0, -0.12, 0.0, 0.62, 0.74), *thing("m:sq-0.12", "bowl1", 0.0, -0.14, 0.0, 1.35), *thing("m:sq-0.12", "thr", 0.0, -0.16, 0.0, 1.0, 0.72), ("m:sq-0.11", "thr", dict(vis=0.0, sz=0.05), 0.01), *thing("m:sq-0.12", "spl", 0.0, -0.16, 0.0, 0.0, 0.18), ("m:sq+0.25", "bun", dict(s=0.50, sz=1.5), 0.4), ("m:sq+0.25", "gid", dict(arms=(-1.25, -0.22)), 0.4), ("m:bowl-0.15", "thr", dict(vis=1.0), 0.02), ("m:bowl-0.12", "thr", dict(sz=0.54), 0.18), ("m:bowl+0.08", "spl", dict(s=0.42), 0.12), *[(f"m:bowl+{0.3 + 0.3 * i:.2f}", "spl", dict(s=0.30 if i % 2 == 0 else 0.42), 0.15) for i in range(5)], *[(f"m:bowl+{0.25 + 0.4 * i:.2f}", "bun", dict(rz=0.20 if i % 2 else -0.20), 0.2) for i in range(4)],
        # so now he knew. Right?
        *place("b4-0.10", "field", "gid"), *field("b4-0.10"), *who("b4-0.10", "gid", 0.0, 0.0, 0.0, joy=0.8, arms=(-2.3, 0.5)), ("m:right-0.1", "gid", dict(arms="down", joy=0.0), 0.25), ("m:right+0.25", "gid", dict(head=(0, 0, -0.55)), 0.35),
        # one more time?
        *place("b5-0.10", "field", "gid", things=("beamL", "dry")), *field("b5-0.10"), *who("b5-0.10", "gid", -0.25, 0.0, 0.40, kneel=0.6, arms="pray", head=(-0.20, 0, 0.1)), *thing("b5-0.10", "beamL", 0.55, 0.50, 0.0, 1.0), *thing("b5-0.10", "dry", 0.42, -0.35, 0.0, 0.70), ("m:more-0.1", "gid", dict(kneel=0.3, armL=(-1.9, 0.10), armR="down"), 0.3), ("m:way+0.1", "gid", dict(armL=(-1.0, 0.7), armR=(-1.0, 0.7)), 0.3), ("m:way+0.8", "gid", dict(armL=(-1.0, -0.2), armR=(-1.0, -0.2)), 0.35),
        # water everywhere, and the wool was dry
        *place("b6-0.10", "field", "gid", things=("dry", "dewA")), *field("b6-0.10"), *who("b6-0.10", "gid", 0.0, 0.80, 0.0, s=1.0), *thing("b6-0.10", "dry", 0.0, -0.20, 0.0, 1.0), *thing("b6-0.10", "dewA", 0.0, -0.20, 0.0, 1.0), ("m:all+0.1", "gid", dict(arms=(-0.7, 0.9), head=(0, 0, 0.5)), 0.35), ("m:all+1.0", "gid", dict(head=(0, 0, -0.5)), 0.4), ("m:wool-0.1", "gid", dict(lean=0.35, arms=(-1.2, 0.05), head=(0.1, 0, 0)), 0.4), ("m:was+0.1", "gid", dict(lean=0.0, arms=(-2.4, 0.4), joy=1.0), 0.25),
        # God didn't say: I already told you
        *place("b7-0.10", "field", "gid", things=("beamL",)), *field("b7-0.10"), *who("b7-0.10", "gid", -0.18, 0.0, 0.35, head=(0.25, 0, 0)), *thing("b7-0.10", "beamL", 0.55, 0.40, 0.0, 1.0), ("m:again-0.1", "gid", dict(head=(-0.25, 0, 0.1), joy=0.6), 0.4),
        *place("m:again+0.55", "field", "gid", things=("beamL", "heartA")), *field("m:again+0.55"), *who("m:again+0.55", "gid", 0.0, 0.15, 0.0, head=(-0.12, 0, 0), joy=0.6, eyes=1.0, arms=(-0.6, 0.5)), *thing("m:again+0.55", "beamL", 0.0, 0.60, 0.0, 1.0), *thing("m:again+0.55", "heartA", 0.0, -0.18, 0.0, 0.10, 0.60), ("m:again+0.6", "heartA", dict(s=0.85), 0.3),
        # and he went
        *place("b8-0.10", "field", "gid", "f1", "f2", things=("horn1",)), *field("b8-0.10"), *who("b8-0.10", "gid", 0.0, 0.15, 0.0, kneel=0.7), *who("b8-0.10", "f1", -0.72, 0.65, 0.2), *who("b8-0.10", "f2", 0.72, 0.65, -0.2), *held("b8-0.10", "horn1", "gid.L", 0.0, -0.02, -0.02, 1.0), ("b8+0.1", "gid", dict(kneel=0.0, armL=(-2.4, 0.3)), 0.5), ("m:went-0.1", "gid", dict(y=-0.75), 1.6), ("m:went+0.05", "f1", dict(y=-0.05), 1.6), ("m:went+0.05", "f2", dict(y=-0.05), 1.6),
        # how many times do you have to ask?
        *place("b9-0.10", "field", "pip", things=("dry",)), *field("b9-0.10"), *thing("b9-0.10", "dry", 0.40, 0.25, 0.3, 0.75), *pip("b9-0.10", -0.10, -0.35, 1.0, s=0.72), ("b9+0.9", "pip", dict(face=0.0, sad=0.0), 0.35), *nod("m:many+1.4", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.92), -90, 13, 4.5, 45, 0.06),
        ("b2-0.10", (0.05, 0.1, 1.24), -90, 5, 5.2, 45, 0.06),
        ("b3-0.10", (0.0, 0.2, 0.98), -90, 11, 4.9, 45, 0.08),
        ("m:sq-0.12", (0.0, 0.0, 0.76), -90, 13, 4.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.76), -90, 9, 3.4, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.94), -90, 5, 3.8, 45, 0.06),
        ("b6-0.10", (0.05, 0.1, 1.08), -90, 6, 5.0, 45, 0.06),
        ("b7-0.10", (0.0, 0.1, 0.80), -90, 14, 4.7, 45, 0.05),
        ("m:again+0.55", (0.05, 0.1, 1.20), -90, 5, 5.0, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.2, 0.94), -90, 6, 5.0, 45, 0.05),
        (None, (0.05, 0.0, 0.56), -90, 8, 4.0, 45, 0.06),
    ],
    sfx=[("m:bowl-0.1", "pour_oil.wav", 0.07), ("m:right+0.2", "slide-down.wav", 0.04), ("m:was+0.1", "ding.wav", 0.06), ("m:again+0.6", "sparkle.wav", 0.06), ("m:went-0.1", "crowd_walk.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

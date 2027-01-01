"""Little Lamb Stories EP160: the servant whose ear was healed (Luke 22:47-53, John 18:10-11). Family-friendly: no wound is shown, only a hand over the ear."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(grd=("olA", "olB", "rkA"), home=("hA",), out=())
WHO = ("jes", "pet", "mal", "joh", "jam", "sA", "sB", "wif", "chd", "pip")
THINGS = ("tcA", "tcB", "swd", "legA", "moonA", "lgt", "gl", "rop", "warm", "pfA")
place = places(SETS, WHO, THINGS)


def grd(t, k=0.85):
    """The garden at night: olive trees, the moon."""
    return thing(t, "olA", -1.35, 1.9, 0.0, 1.35) + thing(t, "olB", 1.40, 2.4, 0.6, 1.45) + thing(t, "rkA", 0.6, 3.2, 0.4, 1.1) + thing(t, "moonA", 0.55, 5.0, 0.0, 0.8, 2.80) + thing(t, "lgt", 0.25, -1.5, 0.0, k, 1.75)


NIGHT = ("moonA", "lgt")


EP = dict(
    slug="ear", title="HE HEALED HIS ENEMY", ref="Luke 22",
    verse=["\u201cAnd Jesus answered and said,", "Suffer ye thus far. And he touched", "his ear, and healed him.\u201d"],
    verse_ref="LUKE 22:51 (KJV)",
    vo=dict(
        text=("He came to take Jesus away. And Jesus healed him.\n"
              "It was night. And Jesus was in a garden, with his friends. And a big crowd came, with torches and swords.\n"
              "And one of them was a servant. And his name was Malchus.\n"
              "And Peter panicked! He pulled out a sword. And he swung it!\n"
              "And he was a fisherman. He wasn't very good at this. And he cut off the man's ear.\n"
              "And everybody stopped.\n"
              "And Jesus said, \"Put your sword away.\" And he put out his hand, and he touched the man's ear. And it was healed.\n"
              "And Malchus had to go home that night, and explain that to his family.\n"
              "But first, they tied Jesus' hands. The same hands.\n"
              "So who is it hard for you to be kind to?"),
        beats=["He came to take", "It was night. And", "And one of them", "And Peter panicked! He", "And he was a", "And everybody stopped.", "And Jesus said, \"Put", "And Malchus had to", "But first, they tied", "So who is it"],
        marks={"heal": "And Jesus healed him", "grd": "And Jesus was in a garden", "crowd": "And a big crowd", "one": "And one of them", "name": "And his name was", "panic": "Peter panicked", "pull": "He pulled out", "swing": "And he swung", "fish": "And he was a fisherman", "good": "He wasn't very", "cut": "And he cut off", "stop": "And everybody stopped", "put": "\"Put your sword", "hand": "And he put out", "well": "And it was healed", "home": "And Malchus had to go", "expl": "and explain that", "first": "But first, they", "same": "The same hands", "who": "So who is it", "kind": "for you to be kind"},
        hold=3.6),
    music=dict(sad="b3", resolve="m:hand"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "night", 0.04), ("b7-0.10", "night", 0.04), ("b9-0.10", "story", 0.04)],
    tags=[("m:name-0.05", "b3-0.15", "mal", "MALCHUS", 48)],
    clip_ok=[(n, "*") for n in THINGS + ("olA", "olB", "rkA", "hA")],
    touch=[("jes", "mal")], near={("jes", "mal"): 0.50},
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jes=dict(preset="jesus", s=0.0), pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), mal=dict(preset="man4", robe=(0.62, 0.40, 0.18), hair=(0.14, 0.09, 0.06), beard=False, brows=True, sash=(0.30, 0.16, 0.12), s=0.0), joh=dict(preset="man4", robe=(0.30, 0.42, 0.52), hair=(0.34, 0.20, 0.10), beard=False, brows=True, s=0.0), jam=dict(preset="man1", robe=(0.36, 0.44, 0.30), brows=True, s=0.0), sA=dict(preset="soldier", brows=True, s=0.0), sB=dict(preset="soldier", brows=True, s=0.0), wif=dict(preset="woman1", robe=(0.36, 0.48, 0.44), cloth=(0.90, 0.78, 0.60), brows=True, s=0.0), chd=dict(preset="boy", robe=(0.70, 0.34, 0.26), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        olA=dict(kind="olive", vis=0.0), olB=dict(kind="olive", vis=0.0), rkA=dict(kind="rocks", vis=0.0), hA=dict(kind="house", vis=0.0),
        tcA=dict(kind="torch", vis=0.0, args=dict(power=6.0)), tcB=dict(kind="torch", vis=0.0, args=dict(power=6.0)), swd=dict(kind="bronzesword", vis=0.0), legA=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5)))), moonA=dict(kind="moon", vis=0.0), lgt=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.01, count=0, size=0.8)), gl=dict(kind="glow", vis=0.0, args=dict(power=8.0, r=0.40, count=70, size=0.35)), rop=dict(kind="wristrope", vis=0.0), warm=dict(kind="glow", vis=0.0, args=dict(power=20.0, r=0.01, count=0, size=0.8)), pfA=dict(kind="dustswirl", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he came to take Jesus away. And Jesus healed him
        *place("0", "grd", "jes", "mal", things=NIGHT + ("tcA",)), *grd("0", 1.0), *who("0", "jes", -0.42, 0.0, 0.65, s=1.02), *who("0", "mal", 0.95, 0.0, -PI2 + 0.45, s=0.98), *held("0", "tcA", "mal.L", 0.0, -0.05, 0.05, 1.0), ("0", "mal", dict(armL=(-1.6, 0.5)), 0.02), ("0.05", "mal", dict(x=0.46), 1.2), ("m:heal-0.10", "jes", dict(armL=(-1.55, 0.02)), 0.45), ("m:heal+0.4", "mal", dict(head=(-0.10, 0, 0), joy=0.5), 0.3), *thing("m:heal+0.3", "gl", 0.10, -0.05, 0.0, 0.0, 1.08), ("m:heal+0.35", "gl", dict(s=0.7), 0.4),
        # Jesus was in a garden, with his friends
        *place("b1-0.10", "grd", "jes", "pet", "joh", "jam", things=NIGHT), *grd("b1-0.10"), *who("b1-0.10", "jes", 0.0, 0.15, 0.0, s=0.98), *who("b1-0.10", "pet", -0.66, 0.0, 0.4, s=0.92), *who("b1-0.10", "joh", 0.66, 0.0, -0.4, s=0.90), *who("b1-0.10", "jam", 0.40, 0.75, -0.2, s=0.90),
        *place("m:crowd-0.12", "grd", "sA", "sB", "mal", things=NIGHT + ("legA", "tcA", "tcB")), *grd("m:crowd-0.12", 0.75), *thing("m:crowd-0.12", "legA", 0.0, 0.85, 0.0, 1.0), *who("m:crowd-0.12", "sA", -0.62, 0.25, 0.0, s=0.88, armL=(-1.9, 0.05)), *who("m:crowd-0.12", "sB", 0.62, 0.25, 0.0, s=0.88, armR=(-1.9, 0.05)), *who("m:crowd-0.12", "mal", 0.0, 0.0, 0.0, s=0.90), *held("m:crowd-0.12", "tcA", "sA.L", 0.0, -0.05, 0.05, 1.0), *held("m:crowd-0.12", "tcB", "sB.R", 0.0, -0.05, 0.05, 1.0), *[(f"m:crowd-0.05", n, dict(y=y), 1.8) for n, y in (("legA", 0.55), ("sA", -0.05), ("sB", -0.05), ("mal", -0.30))],
        # one of them was a servant: Malchus
        *place("b2-0.10", "grd", "mal", "sA", "sB", things=NIGHT), *grd("b2-0.10", 0.95), *who("b2-0.10", "mal", 0.0, 0.10, 0.0, s=1.0), *who("b2-0.10", "sA", -0.82, 0.75, 0.2, s=0.88), *who("b2-0.10", "sB", 0.82, 0.75, -0.2, s=0.88), ("m:name-0.05", "mal", dict(y=-0.10, armL=(-2.4, 0.35)), 0.35), *nod("m:name+0.5", "mal", 1),
        # Peter panicked! He pulled out a sword, and he swung it
        *place("b3-0.10", "grd", "pet", "joh", things=NIGHT + ("swd",)), *grd("b3-0.10", 0.95), *who("b3-0.10", "pet", 0.0, 0.0, 0.15, s=1.0, arms=(-2.3, 0.1)), *who("b3-0.10", "joh", -0.78, 0.55, 0.4, s=0.88), *shake("b3+0.1", "pet", 6, 0.05, 0.09), ("b3-0.10", "swd", dict(vis=0.0), 0.02), ("m:pull-0.05", "pet", dict(armL="down", armR=(-0.4, 0.2)), 0.2), *held("m:pull+0.25", "swd", "pet.L", 0.0, -0.04, 0.05, 0.10), ("m:pull+0.291", "swd", dict(s=1.25), 0.16), ("m:pull+0.25", "pet", dict(armR="down", armL=(-2.7, 0.35)), 0.3), ("m:pull+0.5", "joh", dict(arms=(-2.4, 0.1)), 0.25), ("m:swing-0.02", "pet", dict(armL=(-1.2, 0.9), face=0.5, eyes=1.0, lean=0.12), 0.16), ("m:swing+0.25", "pet", dict(armL=(-1.4, -0.30), face=-0.4), 0.2), ("m:swing+0.6", "pet", dict(armL=(-2.3, 0.5), face=0.3), 0.22),
        # he was a fisherman. He wasn't very good at this
        *place("b4-0.10", "grd", "pet", things=NIGHT + ("swd",)), *grd("b4-0.10", 1.0), *who("b4-0.10", "pet", 0.08, 0.0, 0.0, s=1.02, armL=(-2.0, 0.42)), *held("b4-0.10", "swd", "pet.L", 0.0, -0.04, 0.05, 1.25), ("m:good-0.05", "pet", dict(head=(0, 0, 0.5)), 0.25), ("m:good+0.4", "swd", dict(ry=0.7), 0.2), ("m:good+0.7", "swd", dict(ry=-0.5), 0.25), ("m:good+0.7", "pet", dict(rz=0.08), 0.25), ("m:good+1.0", "pet", dict(rz=0.0, head=(0, 0, 0)), 0.25),
        *place("m:cut-0.12", "grd", "mal", "pet", things=NIGHT + ("swd",)), *grd("m:cut-0.12", 0.95), *who("m:cut-0.12", "mal", 0.36, 0.0, -0.15, s=1.0, armL=(-2.62, -0.10), sad=1.0, eyes=1.0, head=(0.10, 0.16, 0)), *who("m:cut-0.12", "pet", -0.52, 0.10, 0.75, s=0.94, armR=(-0.3, 0.2), arms=(-0.4, 0.3)), *held("m:cut-0.12", "swd", "pet.R", 0.0, -0.04, 0.05, 1.20, rx=1.5), *hop("m:cut-0.05", "mal", 2, 0.10), ("m:cut+0.3", "pet", dict(head=(-0.12, 0, 0), armL=(-2.2, -0.05)), 0.3),
        # and everybody stopped
        *place("b5-0.10", "grd", "jes", "pet", "mal", "sA", "sB", "joh", things=NIGHT + ("tcA",)), *grd("b5-0.10", 0.9), *who("b5-0.10", "jes", 0.0, 0.55, 0.0, s=0.94), *who("b5-0.10", "pet", -0.70, 0.15, 0.6, s=0.88, arms=(-0.6, 0.7)), *who("b5-0.10", "mal", 0.34, -0.10, -0.2, s=0.90, armL=(-2.62, -0.10), sad=1.0), *who("b5-0.10", "sA", 0.95, 0.35, -0.5, s=0.86, armL=(-1.6, 0.4)), *who("b5-0.10", "sB", 0.72, 1.05, -0.3, s=0.86), *who("b5-0.10", "joh", -0.40, 1.20, 0.3, s=0.86, arms=(-2.3, 0.0)), *held("b5-0.10", "tcA", "sA.L", 0.0, -0.05, 0.05, 1.0),
        # put your sword away
        *place("b6-0.10", "grd", "jes", "pet", things=NIGHT + ("swd",)), *grd("b6-0.10", 0.95), *who("b6-0.10", "jes", 0.42, 0.0, -0.75, s=1.0), *who("b6-0.10", "pet", -0.46, 0.0, 0.75, s=0.94, armR=(-1.2, 0.3), sad=0.5), *held("b6-0.10", "swd", "pet.R", 0.0, -0.04, 0.05, 1.20), ("m:put-0.05", "jes", dict(armR=(-1.15, 0.10)), 0.3), ("m:put+0.5", "pet", dict(armR=(-0.1, 0.18), head=(0.25, 0, 0)), 0.5), ("m:put+0.5", "swd", dict(rx=2.6), 0.5),
        # he touched the man's ear, and it was healed
        *place("m:hand-0.12", "grd", "jes", "mal", things=NIGHT + ("gl",)), *grd("m:hand-0.12", 0.95), *who("m:hand-0.12", "jes", -0.36, 0.05, 1.20, s=1.10), *who("m:hand-0.12", "mal", 0.30, -0.02, -0.30, s=0.94, kneel=0.30, armL=(-2.62, -0.10), sad=1.0, eyes=1.0, head=(0.08, 0.10, 0)), *thing("m:hand-0.12", "gl", 0.14, -0.05, 0.0, 0.0, 0.92), ("m:hand+0.3", "jes", dict(armL=(-1.55, 0.0)), 0.6), ("m:hand+1.0", "gl", dict(s=0.9), 0.5), ("m:well-0.4", "mal", dict(armL="down", sad=0.0, eyes=0.0), 0.4), ("m:well+0.1", "mal", dict(joy=1.0, head=(-0.12, 0, -0.3), kneel=0.0), 0.35), ("m:well+0.0", "jes", dict(armL=(-0.8, 0.2)), 0.35),
        # Malchus had to go home, and explain that to his family
        *place("b7-0.10", "home", "mal", "wif", "chd", things=("moonA", "warm")), *thing("b7-0.10", "hA", 0.0, 1.5, 0.0, 1.5), *thing("b7-0.10", "moonA", -0.75, 5.0, 0.0, 0.7, 2.95), *thing("b7-0.10", "warm", 0.0, -1.5, 0.0, 1.0, 1.75), *who("b7-0.10", "mal", -0.50, 0.0, 0.7, s=0.96), *who("b7-0.10", "wif", 0.50, 0.10, -0.7, s=0.92), *who("b7-0.10", "chd", 0.10, -0.32, -0.3, s=0.94), ("m:home+0.6", "mal", dict(armR=(-1.3, 0.4)), 0.25), ("m:home+1.1", "mal", dict(armR=(-2.62, -0.05), head=(0, 0.12, 0)), 0.25), ("m:expl-0.05", "mal", dict(arms=(-0.75, 0.9), head=(0, -0.08, 0)), 0.3), ("m:expl+0.4", "wif", dict(head=(0, 0.16, 0), armL=(-2.05, -0.20)), 0.3), ("m:expl+0.6", "chd", dict(head=(-0.1, -0.15, -0.5)), 0.3),
        # but first, they tied Jesus' hands. The same hands
        *place("b8-0.10", "grd", "jes", "sA", "sB", things=NIGHT + ("rop",)), *grd("b8-0.10", 0.95), *who("b8-0.10", "jes", 0.0, -0.05, 0.0, s=1.02, arms=(-1.0, -0.40), head=(0.12, 0, 0)), *held("b8-0.10", "rop", "jes.robe", 0.0, -0.285, 0.665, 0.95), *who("b8-0.10", "sA", -0.80, 0.45, 0.5, s=0.88), *who("b8-0.10", "sB", 0.80, 0.45, -0.5, s=0.88),
        *place("m:same-0.12", "grd", "jes", things=NIGHT + ("rop", "gl")), *grd("m:same-0.12", 0.95), *who("m:same-0.12", "jes", 0.0, -0.05, 0.0, s=1.02, arms=(-1.0, -0.40), head=(0.30, 0, 0)), *held("m:same-0.12", "rop", "jes.robe", 0.0, -0.285, 0.665, 0.95), *thing("m:same-0.12", "gl", 0.0, -0.35, 0.0, 0.55, 0.70),
        # who is it hard for you to be kind to?
        *place("b9-0.10", "grd", "mal", "pip"), *thing("b9-0.10", "olA", -1.35, 2.2, 0.0, 1.3), *thing("b9-0.10", "olB", 1.40, 2.5, 0.6, 1.4), *thing("b9-0.10", "rkA", 0.6, 3.2, 0.4, 1.1), *who("b9-0.10", "mal", -0.42, 0.05, 0.35, armL=(-2.62, -0.05), joy=0.6), *pip("b9-0.10", 0.38, -0.30, -0.6, s=0.72), ("m:who+0.4", "pip", dict(face=0.0), 0.35), *nod("m:kind+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.05),
        ("m:crowd-0.12", (0.0, 0.1, 0.95), -90, 5, 4.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.2, 0.96), -90, 7, 5.2, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.02), -90, 4, 3.8, 45, 0.05),
        ("b4-0.10", (0.05, 0.0, 1.00), -90, 5, 4.0, 45, 0.05),
        ("m:cut-0.12", (0.0, 0.0, 1.04), -90, 4, 3.4, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b6-0.10", (0.05, 0.2, 0.90), -90, 7, 5.0, 45, 0.02),
        ("m:hand-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.96), -90, 4, 3.6, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 0.90), -90, 6, 4.4, 45, 0.05),
        ("m:same-0.12", (0.0, 0.0, 0.96), -90, 5, 4.2, 45, 0.05),
        ("b9-0.10", (0.0, -0.2, 0.86), -90, 5, 2.4, 45, 0.05),
        (None, (0.0, 0.0, 0.79), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:pull+0.25", "zip-up.wav", 0.04), ("m:swing+0.0", "slide-down.wav", 0.04), ("m:good+0.4", "clink.wav", 0.04), ("m:hand+1.0", "sparkle.wav", 0.07), ("m:heal+0.3", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

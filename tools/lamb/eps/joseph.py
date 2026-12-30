"""Little Lamb Stories EP56: the brother in the pit (Genesis 37 to 50). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(pit=("pit",), camp=("tent",), egypt=("pyr", "pa", "pb"), cell=("cell",), hall=("hall", "throne"), plain=("hall",), out=())
WHO = ("joe", "jos", "jacob", "b1", "b2", "b3", "b4", "trader", "phar", "g1", "g2", "pip")
THINGS = ("coat", "coat2", "lf1", "lf2", "camel", "purse", "sack", "s1", "s2", "s3", "s4", "fat", "thin", "gleam", "sheafA", "sheafB", "circ", "moonl")
place = places(SETS, WHO, THINGS)
G = 1.52                                     # how high the ground lies in the cut-open picture of the pit
KY = 0.88                                    # the throne
BRO = ("b1", "b2", "b3", "b4")


def pit(t):
    return thing(t, "pit", 0.0, 0.0, 0.0, 1.0, G)


def egypt(t):
    return thing(t, "pyr", 0.75, 3.05, 0.0, 1.15) + thing(t, "pa", -1.25, 1.75, 0.0, 0.95) + thing(t, "pb", 1.45, 1.55, 1.0, 0.85)


def pharaoh(t, **ch):
    return who(t, "phar", 0.0, KY + 0.05, 0.0, **{**dict(kneel=0.62, z=0.18, arms=(-0.95, 0.12)), **ch})


def coat(t, n, **ch):
    return thing(t, "coat", 0.0, 0.0, 0.0, 1.0, 0.83, hold=f"{n}.robe", **ch)


EP = dict(
    slug="joseph", title="THE BROTHER IN THE PIT", ref="Genesis 37\u201350",
    verse=["\u201c\u2026ye thought evil against", "me; but God meant it", "unto good\u2026\u201d"],
    verse_ref="GENESIS 50:20 (KJV)",
    vo=dict(
        text=("They threw their little brother in a pit. And then they sat down to eat.\n"
              "His name was Joseph. His father loved him so much, he made him a coat of many colors. And his brothers couldn't stand it.\n"
              "So they sold him. For twenty pieces of silver.\n"
              "He was a slave. Then he was in prison, for something he didn't do. But God was with him.\n"
              "And one day, he told the king of Egypt what his dream meant. Seven good years. Then seven hungry ones. So the king put Joseph in charge of all the food in Egypt.\n"
              "And when the hungry years came, guess who came to buy bread? His brothers. They bowed down to the ground. And they didn't know who he was.\n"
              "He could have done anything he wanted. But he cried so loud, the whole palace heard it.\n"
              "\"I'm Joseph,\" he said. \"Come closer. You meant it for bad. But God meant it for good.\"\n"
              "Who do you need to let come closer?"),
        beats=["They threw", "His name", "So they sold", "He was a slave", "And one day", "And when the hungry", "He could", "\"I'm Joseph", "Who do you"],
        marks={"sat": "And then they", "father": "His father", "coat": "a coat", "brothers": "And his brothers", "twenty": "For twenty", "prison": "Then he was", "god": "But God was", "dream": "his dream", "good7": "Seven good", "thin7": "Then seven", "charge": "So the king", "food": "all the food", "guess": "guess who", "his": "His brothers.", "bowed": "They bowed", "know": "And they didn't", "cried": "But he cried", "palace": "the whole palace", "closer": "Come closer", "bad": "You meant", "good": "But God meant", "who": "Who do"},
        hold=3.6),
    music=dict(sad="b1+6", resolve="b7"),
    endcard_at="b8-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b1-0.10", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("m:prison-0.12", "night", 0.04), ("b4-0.10", "story", 0.04), ("m:thin7-0.12", "dusk", 0.04), ("m:charge-0.12", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("m:his-0.15", "story", 0.04), ("m:bad-0.15", "dusk", 0.04), ("m:good-0.12", "firstlight", 0.04), ("b8-0.10", "story", 0.04)],
    tags=[("b1+0.1", "m:father-0.15", "joe", "JOSEPH"), ("m:his-0.05", "m:bowed-0.20", "b2", "THE BROTHERS", 58)],
    labels=[("m:twenty-0.1", "b3-0.15", "20 PIECES OF SILVER"), ("m:good7-0.05", "m:thin7-0.17", "7 GOOD YEARS"), ("m:thin7-0.05", "m:charge-0.17", "7 HUNGRY YEARS")],
    clip_ok=[(n, "*") for n in THINGS + ("pit", "tent", "pyr", "pa", "pb", "cell", "hall", "throne")],
    set=dict(road=False, desert=True, hills=6, stones=8, trees=[], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 2.8)], tall=1.3),
    cast=dict(
        joe=dict(preset="man4", robe=(0.90, 0.84, 0.70), hair=(0.20, 0.12, 0.07), beard=False, brows=True, h=0.74, s=0.0), jos=dict(preset="man4", robe=(0.94, 0.92, 0.86), skin=(0.62, 0.42, 0.27), cloth=(0.14, 0.34, 0.52), beard=False, brows=True, sash="gold", necklace="gold", s=0.0),
        jacob=dict(preset="elder", robe=(0.44, 0.34, 0.52), cloth=(0.90, 0.84, 0.70), s=0.0),
        b1=dict(preset="man3", robe=(0.52, 0.30, 0.20), brows=True, s=0.0), b2=dict(preset="man1", robe=(0.36, 0.42, 0.30), brows=True, s=0.0), b3=dict(preset="man2", robe=(0.46, 0.38, 0.52), beard=True, brows=True, s=0.0), b4=dict(preset="man4", robe=(0.60, 0.48, 0.30), brows=True, s=0.0),
        trader=dict(preset="man1", robe=(0.20, 0.38, 0.40), cloth=(0.86, 0.52, 0.24), sash=(0.62, 0.22, 0.16), s=0.0), phar=dict(preset="man4", robe=(0.93, 0.88, 0.74), skin=(0.56, 0.37, 0.23), cloth=(0.90, 0.66, 0.22), beard=False, brows=True, sash=(0.14, 0.34, 0.52), necklace="gold", s=0.0),
        g1=dict(preset="man4", robe=(0.90, 0.86, 0.76), hair=(0.08, 0.06, 0.05), beard=False, s=0.0), g2=dict(preset="man4", robe=(0.86, 0.80, 0.68), skin=(0.52, 0.34, 0.22), hair=(0.08, 0.06, 0.05), beard=False, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        pit=dict(kind="cistern", vis=0.0), tent=dict(kind="camptent", x=0.0, y=1.9, vis=0.0), pyr=dict(kind="pyramid", vis=0.0), pa=dict(kind="palm", vis=0.0), pb=dict(kind="palm", vis=0.0), cell=dict(kind="cell", vis=0.0),
        hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", x=0.0, y=KY, vis=0.0),
        coat=dict(kind="motley", vis=0.0), coat2=dict(kind="motley", vis=0.0), lf1=dict(kind="loaf", vis=0.0), lf2=dict(kind="loaf", vis=0.0), camel=dict(kind="camel", vis=0.0), purse=dict(kind="purse", vis=0.0), sack=dict(kind="sack", vis=0.0), **{f"s{i}": dict(kind="sack", vis=0.0) for i in (1, 2, 3, 4)},
        fat=dict(kind="oxrow", vis=0.0), thin=dict(kind="oxrow", vis=0.0, args=dict(thin=True, col=(0.50, 0.41, 0.33))), sheafA=dict(kind="sheaf", vis=0.0), sheafB=dict(kind="sheaf", vis=0.0), circ=dict(kind="circlet", vis=0.0, args=dict(r=0.204)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), moonl=dict(kind="glow", x=0.4, y=-1.7, z=1.9, vis=0.0, args=dict(power=24.0, r=0.01, count=0, size=0.7)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # down he goes; and they sit down to eat
        *place("0", "pit", "joe", "b1", "b2"), *pit("0"), *who("0", "b1", -0.86, 0.30, PI2 - 0.5, z=G, arms=(-1.5, 0.05)), *who("0", "b2", 0.86, 0.30, -PI2 + 0.5, z=G, arms=(-1.5, 0.05)), *who("0", "joe", 0.0, 0.28, 0.0, s=0.80, z=G + 0.30, arms=(-2.6, 0.45), head=(-0.2, 0, 0)), ("0.10", "joe", dict(z=0.02), 0.45), ("0.55", "joe", dict(kneel=0.7), 0.10), ("0.85", "joe", dict(kneel=0.0, arms=(-0.4, 0.2), sad=0.9, head=(-0.55, 0, 0)), 0.4), ("1.0", "b1", dict(arms=(0.1, 0.16), head=(0.30, 0, 0)), 0.3), ("1.1", "b2", dict(arms=(0.1, 0.16), head=(0.30, 0, 0)), 0.3), ("1.7", "joe", dict(arms=(-2.5, 0.30)), 0.4),
        *place("m:sat-0.15", "pit", "joe", "b1", "b2", "b3", "b4", things=("lf1", "lf2")), *pit("m:sat-0.15"), *who("m:sat-0.15", "joe", 0.0, 0.28, 0.0, s=0.80, z=0.02, sad=1.0, arms=(-2.5, 0.30), head=(-0.55, 0, 0)), *who("m:sat-0.15", "b1", -0.92, 0.15, 0.45, z=G), *who("m:sat-0.15", "b2", 0.92, 0.15, -0.45, z=G), *who("m:sat-0.15", "b3", -1.42, 0.62, 0.7, z=G, kneel=0.8), *who("m:sat-0.15", "b4", 1.42, 0.62, -0.7, z=G, kneel=0.8), ("m:sat+0.15", "b1", dict(kneel=0.85), 0.35), ("m:sat+0.2", "b2", dict(kneel=0.85), 0.35), *held("m:sat-0.15", "lf1", "b1.L", 0.0, -0.05, 0.02, 1.1), *held("m:sat-0.15", "lf2", "b2.R", 0.0, -0.05, 0.02, 1.1), *[(f"m:sat+{0.7 + 0.3 * i:.1f}", n, {a: (-1.75, -0.35) if i % 2 == 0 else (-1.0, -0.1)}, 0.28) for i in range(5) for n, a in (("b1", "armL"), ("b2", "armR"))],
        # his name; the coat; the brothers
        *place("b1-0.10", "camp", "joe"), *who("b1-0.10", "joe", 0.0, -0.45, 0.0, joy=0.9, s=1.0), ("b1+0.3", "joe", dict(armR=(-2.4, 0.5)), 0.25), ("b1+0.65", "joe", dict(armR=(-2.4, 0.3)), 0.2), ("b1+0.9", "joe", dict(armR=(-2.4, 0.6)), 0.2),
        *place("m:father-0.15", "camp", "joe", "jacob", things=("coat", "coat2")), *who("m:father-0.15", "jacob", 0.52, -0.25, -PI2 + 0.55, joy=0.9, arms=(-1.25, 0.15)), *who("m:father-0.15", "joe", -0.42, -0.35, PI2 - 0.55, joy=0.8, s=1.0), *thing("m:father-0.15", "coat", vis=0.0, x=0.0, y=0.0), *thing("m:father-0.15", "coat2", 0.10, -0.36, 0.45, 0.62, 0.86), ("m:father+0.4", "jacob", dict(armR=(-1.1, 0.0)), 0.4), ("m:coat-0.72", "coat2", dict(z=2.0), 0.36), ("m:coat-0.72", "jacob", dict(arms=(-2.3, 0.05)), 0.32), ("m:coat-0.50", "coat2", dict(x=-0.42, y=-0.35, rz=PI2 - 0.55, s=1.0), 0.28), ("m:coat-0.22", "coat2", dict(z=0.83), 0.30), ("m:coat+0.10", "coat2", dict(vis=0.0), 0.04), *coat("m:coat+0.10", "joe"), ("m:coat+0.12", "joe", dict(face=0.0, joy=1.0, arms=(-1.0, 1.0)), 0.3), *hop("m:coat+0.15", "joe", 4, 0.09, 0.15), ("m:coat+0.3", "jacob", dict(arms=(-0.5, 0.3)), 0.3),
        *place("m:brothers-0.15", "camp", "b1", "b2", "b3", "b4"), *who("m:brothers-0.15", "b1", -0.34, -0.30, 0.15, arms=(-1.05, -0.45), sad=0.3, head=(0.10, 0, 0.3)), *who("m:brothers-0.15", "b2", 0.36, -0.30, -0.10, arms=(-1.05, -0.45), sad=0.3, head=(0.10, 0, 0.3)), *who("m:brothers-0.15", "b3", -0.90, 0.35, 0.2, head=(0.05, 0, 0.3)), *who("m:brothers-0.15", "b4", 0.92, 0.35, -0.1, head=(0.05, 0, 0.2)), ("m:brothers+0.55", "b1", dict(head=(0.05, 0, 0.75)), 0.3), ("m:brothers+0.65", "b2", dict(head=(0.05, 0, -0.75)), 0.3), *nod("m:brothers+1.1", "b2", 4, 0.16, 0.13),
        # sold
        *place("b2-0.10", "out", "trader", "b1", "b2", "joe", things=("camel", "purse", "coat")), *thing("b2-0.10", "camel", 1.05, 1.25, -0.9, 1.0), *who("b2-0.10", "joe", 0.02, 0.25, 0.10, sad=1.0, s=0.95, arms=(-0.75, -0.42), head=(0.3, 0, 0)), *who("b2-0.10", "trader", 0.62, -0.40, -PI2 + 0.55, armR=(-1.25, 0.05)), *held("b2-0.10", "purse", "trader.R", 0.0, -0.05, 0.0, 1.1), *who("b2-0.10", "b1", -0.42, -0.42, PI2 - 0.55, armL=(-1.25, 0.05)), *who("b2-0.10", "b2", -1.02, 0.10, PI2 - 0.4), *thing("b2-0.10", "coat", 0.0, 0.0, 0.0, 0.62, 0.45, hold="b2.R"),
        ("m:twenty-0.35", "purse", dict(hold="b1.L"), 0.04), ("m:twenty-0.2", "b1", dict(armL=(-1.55, 0.0)), 0.18), ("m:twenty+0.0", "b1", dict(armL=(-1.25, 0.0)), 0.15), ("m:twenty+0.4", "joe", dict(head=(-0.05, 0, -0.7)), 0.5),
        # a slave, a prisoner
        *place("b3-0.10", "egypt", "joe", "g1", things=("sack",)), *egypt("b3-0.10"), *who("b3-0.10", "joe", -0.60, -0.35, PI2 - 0.35, s=1.0, sad=0.8, lean=-0.22, arms=(-2.35, 0.25), head=(0.1, 0, 0)), *thing("b3-0.10", "sack", 0.0, 0.02, 0.0, 0.85, 1.02, hold="joe.robe"), ("b3-0.05", "joe", dict(x=0.05), 2.0), *who("b3-0.10", "g1", 0.78, 0.05, -PI2 + 0.5, armR=(-1.35, 0.25)),
        *place("m:prison-0.12", "cell", "joe", things=("moonl", "gleam")), *who("m:prison-0.12", "joe", 0.0, 0.62, 0.10, s=1.0, kneel=0.85, sad=1.0, arms=(-1.1, -0.42), head=(0.40, 0, 0)), ("m:prison-0.12", "moonl", dict(vis=1.0, lit=0.9), 0.04), *thing("m:prison-0.12", "gleam", 0.15, 0.55, 0.0, 1.0, 1.35, lit=0.0), *shake("m:prison+1.7", "joe", 5, 0.25, 0.14), ("m:god-0.1", "gleam", dict(lit=1.3), 1.2), ("m:god+0.3", "joe", dict(head=(-0.35, 0, 0), sad=0.2, joy=0.4), 0.7),
        # the king's dream
        *place("b4-0.10", "hall", "phar", "jos", "g1", "g2"), *pharaoh("b4-0.10", arms=(-0.95, 0.12)), *who("b4-0.10", "g1", -1.10, 0.62, 0.4), *who("b4-0.10", "g2", 1.10, 0.62, -0.4), *who("b4-0.10", "jos", -0.42, -0.42, PI - 0.6, armR=(-0.5, 0.1)), ("m:dream-1.3", "jos", dict(armR=(-1.5, 0.45)), 0.4), ("m:dream-0.2", "phar", dict(armR=(-2.0, -0.50), head=(0.08, 0, 0.2)), 0.4),
        *place("m:good7-0.12", "out", things=("fat", "sheafA", "sheafB")), *thing("m:good7-0.12", "fat", 0.0, 0.10, 0.0, 1.0), *thing("m:good7-0.12", "sheafA", -1.15, 1.35, 0.0, 1.6), *thing("m:good7-0.12", "sheafB", 1.15, 1.35, 1.0, 1.6), *hop("m:good7+0.0", "fat", 4, 0.05, 0.2),
        *place("m:thin7-0.12", "out", things=("thin",)), *thing("m:thin7-0.12", "thin", 0.0, 0.10, 0.0, 1.0), ("m:thin7+0.6", "thin", dict(ry=0.02), 0.4), ("m:thin7+1.2", "thin", dict(ry=-0.02), 0.5),
        *place("m:charge-0.12", "hall", "phar", "jos"), *pharaoh("m:charge-0.12", armR=(-1.5, 0.30), joy=0.7), *who("m:charge-0.12", "jos", 0.0, -0.42, 0.0, joy=0.5), ("m:charge+0.6", "jos", dict(kneel=0.0, head=(0.2, 0, 0)), 0.3), ("m:charge+1.1", "jos", dict(head=(0, 0, 0), joy=0.9), 0.4),
        *place("m:food-0.35", "egypt", "jos", "g1", "g2", things=("s1", "s2", "s3", "s4", "sheafA")), *egypt("m:food-0.35"), *who("m:food-0.35", "jos", 0.0, -0.15, 0.0, joy=0.7, armR=(-1.3, 0.75), armL=(-0.5, 0.2)), *who("m:food-0.35", "g1", -0.95, 0.35, 0.5), *who("m:food-0.35", "g2", 0.95, 0.35, -0.5), *each_of(("s1", "s2", "s3", "s4"), lambda i, n: thing("m:food-0.35", n, (-0.72, -0.40, 0.42, 0.74)[i], (-0.55, -0.72, -0.72, -0.52)[i], 0.6 * i, 1.0, 0.0, sz=0.05) + [(f"m:food+{-0.30 + 0.2 * i:.2f}", n, dict(sz=1.0), 0.22)]), *thing("m:food-0.35", "sheafA", -1.30, 0.95, 0.0, 1.5),
        # the hungry years; guess who
        *place("b5-0.10", "out", "b1", "b2", "b3", "b4"), *each_of(BRO, lambda i, n: who("b5-0.10", n, -1.30 + 0.62 * i, (0.0, 0.35, 0.05, 0.40)[i], PI2 - 0.25, sad=0.9, lean=-0.12, head=(0.25, 0, 0), arms=(-0.4, 0.05)) + [("b5-0.05", n, dict(x=-0.85 + 0.62 * i), 4.6)]), ("m:guess+0.0", "b2", dict(armR=(-2.1, -0.5)), 0.4),
        *place("m:his-0.15", "plain", *BRO, things=("s1", "s2")), *who("m:his-0.15", "b1", -0.78, -0.30, 0.25, sad=0.8), *who("m:his-0.15", "b2", -0.10, -0.45, 0.05, sad=0.8, arms=(-0.9, 0.1)), *who("m:his-0.15", "b3", 0.55, -0.32, -0.15, sad=0.8), *who("m:his-0.15", "b4", 0.90, 0.28, -0.3, sad=0.8), *thing("m:his-0.15", "s1", vis=0.0, x=0.0, y=0.0), *thing("m:his-0.15", "s2", vis=0.0, x=0.0, y=0.0), *hop("m:his+0.0", "b2", 1, 0.06, 0.10),
        *place("m:bowed-0.15", "hall", "jos", *BRO), *who("m:bowed-0.15", "jos", 0.0, KY - 0.35, 0.0, z=0.10, arms=(-0.4, 0.2)), *each_of(BRO, lambda i, n: who("m:bowed-0.15", n, (-0.98, -0.34, 0.34, 0.98)[i], (-0.62, -0.78, -0.78, -0.62)[i], PI + (-0.30, -0.1, 0.1, 0.30)[i], arms=(-0.6, 0.1)) + [(f"m:bowed+{0.05 + 0.07 * i:.2f}", n, dict(kneel=0.95, lean=-0.95, arms=(-1.3, 0.15), head=(0.2, 0, 0)), 0.5)]),
        *place("m:know-0.15", "hall", "jos"), *who("m:know-0.15", "jos", 0.0, -0.40, 0.0, head=(0.18, 0, 0)), ("m:know+0.4", "jos", dict(head=(0.0, 0, 0), sad=0.6), 0.4), ("m:know+0.9", "jos", dict(armR=(-1.8, -0.55), head=(0.05, 0, 0.15)), 0.4),
        # anything he wanted; he cried
        *place("b6-0.10", "hall", "jos", "g1", "g2", *BRO), *who("b6-0.10", "jos", 0.0, KY - 0.35, 0.0, z=0.10, sad=0.4, arms=(-0.4, 0.2), head=(0.15, 0, 0)), *who("b6-0.10", "g1", -0.95, 0.72, 0.4), *who("b6-0.10", "g2", 0.95, 0.72, -0.4), *each_of(BRO, lambda i, n: who("b6-0.10", n, (-0.98, -0.34, 0.34, 0.98)[i], (-0.62, -0.78, -0.78, -0.62)[i], PI + (-0.30, -0.1, 0.1, 0.30)[i], kneel=0.95, lean=-0.95, arms=(-1.3, 0.15), head=(0.2, 0, 0))), ("b6+0.8", "jos", dict(armR=(-1.3, 0.55)), 0.4), ("b6+1.7", "jos", dict(armR=(-0.4, 0.2), head=(0.3, 0, 0), sad=1.0), 0.5),
        *place("m:cried-0.15", "hall", "jos"), *who("m:cried-0.15", "jos", 0.0, -0.40, 0.0, sad=1.0, eyes=1.0, arms=(-2.0, -0.50), head=(0.30, 0, 0)), ("m:cried+0.45", "jos", dict(head=(-0.55, 0, 0), arms=(-0.7, 0.65)), 0.25), *[(f"m:cried+{0.7 + 0.12 * i:.2f}", "jos", dict(head=(-0.55 if i % 2 else -0.45, 0.05 if i % 2 else -0.05, 0)), 0.11) for i in range(12)],
        *place("m:palace-0.12", "egypt", "g1", "g2", "trader"), *egypt("m:palace-0.12"), *who("m:palace-0.12", "g1", -0.50, -0.30, 0.2), *who("m:palace-0.12", "g2", 0.30, -0.35, -0.1), *who("m:palace-0.12", "trader", 0.98, 0.15, -0.3), ("m:palace+0.15", "g1", dict(head=(-0.05, 0, 0.8)), 0.2), ("m:palace+0.2", "g2", dict(head=(-0.05, 0, -0.8)), 0.2), ("m:palace+0.3", "trader", dict(head=(-0.05, 0, -0.7)), 0.2), *hop("m:palace+0.12", "g1", 1, 0.08, 0.1), *hop("m:palace+0.18", "g2", 1, 0.08, 0.1), *hop("m:palace+0.26", "trader", 1, 0.08, 0.1), ("m:palace+0.9", "g1", dict(armL=(-2.2, 0.45)), 0.3),
        # I'm Joseph
        *place("b7-0.10", "hall", "jos"), *who("b7-0.10", "jos", 0.0, -0.40, 0.0, sad=0.8, arms=(-0.4, 0.2)), ("b7+0.35", "jos", dict(armR=(-1.05, -0.45), head=(0.05, 0, 0)), 0.3),
        *place("m:closer-0.20", "hall", "jos", *BRO), *who("m:closer-0.20", "jos", 0.0, 0.15, 0.0, sad=0.3, joy=0.5, arms=(-0.6, 0.3)), ("m:closer-0.05", "jos", dict(arms=(-1.25, 0.65)), 0.35), *each_of(BRO, lambda i, n: who("m:closer-0.20", n, (-1.02, -0.44, 0.44, 1.02)[i], (-0.55, -0.85, -0.85, -0.55)[i], PI + (-0.55, -0.35, 0.35, 0.55)[i], kneel=0.85, sad=0.6, arms=(-0.5, 0.1), head=(-0.2, 0, 0)) + [(f"m:closer+{0.5 + 0.12 * i:.2f}", n, dict(kneel=0.0), 0.45)]),
        *place("m:bad-0.15", "pit", "joe", "b1", "b2"), *pit("m:bad-0.15"), *who("m:bad-0.15", "joe", 0.0, 0.28, 0.0, s=0.80, z=0.02, sad=1.0, kneel=0.8, arms=(-1.1, -0.42), head=(0.35, 0, 0)), *who("m:bad-0.15", "b1", -0.92, 0.15, PI2 - 0.4, z=G, arms=(-1.05, -0.45), head=(0.3, 0, 0)), *who("m:bad-0.15", "b2", 0.92, 0.15, -PI2 + 0.4, z=G, arms=(-1.05, -0.45), head=(0.3, 0, 0)),
        *place("m:good-0.12", "egypt", "jos", "jacob", *BRO, things=("gleam", "s1", "s2", "s3")), *egypt("m:good-0.12"), *who("m:good-0.12", "jos", -0.02, -0.05, 0.10, joy=1.0, eyes=0.4, arms=(-1.15, 0.75)), *who("m:good-0.12", "b1", -0.62, -0.18, 0.45, joy=0.9, sad=0.0, armL=(-1.0, 0.1)), *who("m:good-0.12", "b2", 0.62, -0.18, -0.45, joy=0.9, armR=(-1.0, 0.1)), *who("m:good-0.12", "b3", -1.05, 0.50, 0.4, joy=0.9), *who("m:good-0.12", "b4", 1.05, 0.50, -0.4, joy=0.9), *who("m:good-0.12", "jacob", 0.02, 0.72, 0.0, joy=1.0), *thing("m:good-0.12", "gleam", 0.0, 0.3, 0.0, 1.6, 1.6, lit=1.0), *thing("m:good-0.12", "s1", -0.42, -0.80, 0.0, 0.9), *thing("m:good-0.12", "s2", 0.05, -0.90, 0.8, 0.9), *thing("m:good-0.12", "s3", 0.48, -0.78, 1.6, 0.9), *hop("m:good+0.5", "b1", 4, 0.07, 0.16), *hop("m:good+0.6", "b2", 4, 0.07, 0.16),
        # who needs to come closer
        *place("b8-0.10", "camp", "pip", things=("coat2",)), *thing("b8-0.10", "coat2", -0.42, -0.35, 0.3, 0.62, 0.36), *pip("b8-0.10", 0.34, -0.45, -0.75, s=0.72), ("m:who+0.4", "pip", dict(face=-0.05, look=0.2), 0.4), ("b8+1.6", "pip", dict(y=-0.68), 0.6), *hop("b8+2.4", "pip", 2, 0.05, 0.14),
    ],
    shots=[
        ("m:sat-0.15", (0.0, 0.1, 1.40), -90, 2, 6.0, 45, 0.10),
        ("b1-0.10", (0.0, 0.1, 1.34), -90, 2, 6.2, 45, 0.16),
        ("m:father-0.15", (0.0, -0.4, 0.80), -90, 4, 3.1, 45, 0.10),
        ("m:brothers-0.15", (0.04, -0.3, 0.80), -90, 5, 3.6, 45, 0.10),
        ("b2-0.10", (0.0, -0.2, 0.92), -90, 4, 3.7, 45, 0.10),
        ("b3-0.10", (0.02, -0.1, 0.80), -90, 5, 4.2, 45, 0.08),
        ("m:prison-0.12", (0.05, 0.0, 0.86), -90, 4, 4.5, 45, 0.08),
        ("b4-0.10", (0.0, 0.5, 0.80), -90, 6, 4.1, 45, 0.20),
        ("m:good7-0.12", (0.0, 0.2, 0.88), -90, 5, 5.0, 45, 0.10),
        ("m:thin7-0.12", (0.0, 0.0, 0.42), -90, 17, 4.9, 45, 0.12),
        ("m:charge-0.12", (0.0, 0.0, 0.42), -90, 17, 4.9, 45, 0.12),
        ("m:food-0.35", (0.0, 0.0, 0.90), -90, 4, 4.3, 45, 0.08),
        ("b5-0.10", (0.0, 0.0, 0.78), -90, 6, 4.6, 45, 0.08),
        ("m:his-0.15", (0.0, 0.1, 0.78), -90, 5, 4.8, 45, 0.10),
        ("m:bowed-0.15", (0.04, -0.3, 0.88), -90, 4, 4.0, 45, 0.08),
        ("m:know-0.15", (0.0, 0.0, 0.84), -90, 8, 5.2, 45, 0.08),
        ("b6-0.10", (0.0, -0.4, 0.96), -90, 3, 2.7, 46, 0.12),
        ("m:cried-0.15", (0.0, 0.0, 0.86), -90, 8, 5.2, 45, 0.08),
        ("m:palace-0.12", (0.0, -0.4, 0.90), -90, 3, 2.9, 46, 0.10),
        ("b7-0.10", (0.10, 0.0, 0.86), -90, 4, 4.3, 45, 0.08),
        ("m:closer-0.20", (0.0, -0.4, 0.94), -90, 3, 2.7, 46, 0.10),
        ("m:bad-0.15", (0.0, -0.1, 0.80), -90, 7, 4.8, 45, 0.08),
        ("m:good-0.12", (0.0, 0.1, 1.34), -90, 2, 6.0, 45, 0.10),
        ("b8-0.10", (0.0, 0.1, 0.84), -90, 6, 4.9, 45, 0.08),
        (None, (0.0, -0.5, 0.46), -90, 8, 3.3, 45, 0.08),
    ],
    sfx=[("0.10", "slide-down.wav", 0.07), ("0.54", "clonk_big.wav", 0.08), ("m:coat+0.10", "sparkle.wav", 0.10), ("m:twenty-0.05", "clink.wav", 0.11), ("m:god+0.0", "sparkle.wav", 0.09), ("m:good7-0.05", "ding.wav", 0.08), ("m:food-0.28", "clonk.wav", 0.05), ("m:food+0.12", "clonk.wav", 0.05), ("m:palace+0.1", "boing.wav", 0.05), ("m:good+0.0", "sparkle.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)

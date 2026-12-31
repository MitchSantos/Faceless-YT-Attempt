"""Little Lamb Stories EP101: the fig tree that got one more year (Luke 13:6-9). Family-friendly: a garden, a spade, and an open ending."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(garden=("tree",), town=("h1", "h2"), out=())
WHO = ("own", "gar", "jesus", "l1", "l2", "l3", "pip")
THINGS = ("axe", "spade", "pile", "clods", "bask", "ox", "poop", "poopB", "jug", "spark", "rock")
place = places(SETS, WHO, THINGS)
TX, TY = 0.12, 0.60


def machinery(st, t):
    if st.state["tree"]["vis"] > 0.5:
        st.P.figtree_pose(st.A["tree"]["root"], st.state["tree"]["look"], t)


def tree(t, u=0.0, s=1.0):
    return thing(t, "tree", TX, TY, 0.0, s) + [(t, "tree", dict(look=u), 0.04)]


def own(t, x, y, face, **ch):
    return who(t, "own", x, y, face, **ch)


def gar(t, x, y, face, **ch):
    return who(t, "gar", x, y, face, **ch)


def axe(t, **ch):
    return held(t, "axe", "own.L", 0.0, -0.03, 0.0, 1.0, **{**dict(rz=PI, ry=0.35), **ch})          # the edge looks at the tree


def listen(t, **ch):
    return thing(t, "h1", -1.15, 2.6, 0.20, 1.35) + thing(t, "h2", 1.25, 2.8, -0.25, 1.35) + who(t, "jesus", 0.0, 0.25, 0.0, **ch) + who(t, "l1", -0.64, -0.42, PI - 0.55) + who(t, "l2", 0.66, -0.42, PI + 0.55) + who(t, "l3", 0.74, 0.42, -PI2 + 0.2)


def dig(m):
    """One spadeful at time m."""
    return [(m, "gar", dict(armR=(-0.42, 0.05), armL=(-0.35, -0.15), lean=-0.24), 0.20), (f"{m}+0.28", "gar", dict(armR=(-1.20, 0.10), armL=(-1.0, -0.10), lean=0.0), 0.22), (f"{m}+0.30", "clods", dict(vis=1.0, hold=None, x=0.42, y=0.10, z=0.16), 0.04), (f"{m}+0.34", "clods", dict(x=0.10, z=0.46), 0.14), (f"{m}+0.48", "clods", dict(x=-0.18, z=0.12), 0.12), (f"{m}+0.60", "clods", dict(vis=0.0), 0.04)]


EP = dict(
    slug="fig", title="THREE YEARS, NOT ONE FIG", ref="Luke 13",
    verse=["\u201cLord, let it alone this year also,", "till I shall dig about it, and dung it.\u201d"],
    verse_ref="LUKE 13:8 (KJV)",
    vo=dict(
        text=("Three years. And not one fig. \"Cut it down!\"\n"
              "Jesus told this story. A man had a fig tree in his garden. And every year, he came to look for figs.\n"
              "The first year, nothing. The second year, nothing. And the third year... nothing.\n"
              "\"Why is it still standing here? Cut it down!\"\n"
              "And the gardener stepped in front of the tree. \"Sir,\" he said, \"give it one more year.\"\n"
              "\"I'll dig all around it. And I'll put poop on it!\" Yes. That's really in the Bible.\n"
              "\"And if there are figs next year, great! And if not... then you can cut it down.\"\n"
              "And there, the story stops. Jesus never told them what happened to the tree.\n"
              "Maybe because that year isn't over yet.\n"
              "Who gave you one more chance?"),
        beats=["Three years. And not", "Jesus told this story.", "The first year, nothing.", "\"Why is it still", "And the gardener stepped", "\"I'll dig all around", "\"And if there are", "And there, the story", "Maybe because that year", "Who gave you one"],
        marks={"cut": "\"Cut it down!\"", "man": "A man had", "every": "And every year", "none1": "nothing. The second", "second": "The second year", "none2": "nothing. And the third", "third": "And the third", "none3": "nothing. \"Why", "cut2": "Cut it down!\" And", "sir": "\"Sir,\"", "more": "give it one", "poop": "And I'll put", "yes": "Yes.", "great": "great!", "ifnot": "And if not", "then": "then you can", "never": "Jesus never", "chance": "one more chance"},
        hold=3.6),
    music=dict(sad="b0", resolve="b4"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:second-0.12", "morning", 0.04), ("m:third-0.12", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("m:never-0.12", "story", 0.04), ("b8-0.10", "morning", 0.04)],
    labels=[("b2+0.1", "m:second-0.25", "YEAR 1"), ("m:second+0.05", "m:third-0.25", "YEAR 2"), ("m:third+0.05", "b3-0.20", "YEAR 3")],
    clip_ok=[(n, "*") for n in THINGS + ("tree", "h1", "h2")],
    touch=[("own", "gar")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        own=dict(preset="rich", brows=True, s=0.0), gar=dict(preset="man4", robe=(0.44, 0.54, 0.30), hair=(0.16, 0.10, 0.06), beard=True, sash=(0.62, 0.40, 0.18), brows=True, s=0.0), jesus=dict(preset="jesus", s=0.0),
        l1=dict(preset="woman1", s=0.0), l2=dict(preset="man1", s=0.0), l3=dict(preset="boy", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tree=dict(kind="figtree", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        axe=dict(kind="axe", vis=0.0), spade=dict(kind="spade", vis=0.0), pile=dict(kind="dirtpile", vis=0.0), clods=dict(kind="clods", vis=0.0), bask=dict(kind="openbasket", vis=0.0), ox=dict(kind="ox", vis=0.0),
        poop=dict(kind="dirtpile", vis=0.0), poopB=dict(kind="dirtpile", vis=0.0), jug=dict(kind="jug", vis=0.0), spark=dict(kind="glow", vis=0.0, args=dict(power=8.0, r=0.55, count=30, size=0.3)), rock=dict(kind="boulder", vis=0.0, args=dict(r=0.26)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # three years, and not one fig
        *place("0", "garden", "own", things=("axe",)), *tree("0"), *own("0", -0.72, -0.05, PI2 - 0.45, head=(-0.30, 0, 0), armR=(-0.6, 0.5)), *axe("0"), *shake("1.9", "own", 6, 0.32, 0.13), ("m:cut-0.25", "own", dict(armL=(-2.7, 0.25), sad=-0.7, head=(-0.1, 0, 0.2)), 0.22), *hop("m:cut+0.05", "own", 2, 0.07, 0.13),
        # he told this story
        *place("b1-0.10", "town", "jesus", "l1", "l2", "l3"), *listen("b1-0.10", joy=0.5, armR=(-1.2, 0.5)), ("b1+0.6", "jesus", dict(armR=(-1.5, 0.15), armL=(-1.2, 0.5), head=(0, 0, 0.3)), 0.4), ("b1+1.4", "jesus", dict(armR=(-0.7, 0.3), head=(0, 0, -0.25)), 0.4),
        # a man had a fig tree
        *place("m:man-0.12", "garden", "own", things=("bask",)), *tree("m:man-0.12"), *own("m:man-0.12", -1.30, -0.10, PI2 - 0.35, joy=0.9, arms=(-0.95, -0.25)), *thing("m:man-0.12", "bask", 0.0, -0.36, 0.0, 0.9, 0.46, hold="own.robe"), *run("m:every+0.1", "own", -1.30, -0.10, -0.62, -0.05, 1.8, 0.04, 0.22), ("m:every+1.9", "own", dict(head=(-0.35, 0, 0)), 0.3),
        # year one, year two, year three
        *place("b2-0.10", "garden", "own", things=("bask",)), *tree("b2-0.10"), *own("b2-0.10", -0.62, 0.0, PI2 - 0.4, head=(-0.35, 0, 0), arms=(-0.95, -0.25)), *thing("b2-0.10", "bask", 0.0, -0.36, 0.0, 0.9, 0.46, hold="own.robe"), ("b2+0.5", "own", dict(lean=-0.12, head=(-0.35, 0, 0.35)), 0.3), ("m:none1-0.1", "own", dict(lean=0.0, sad=0.7, head=(0.05, 0, 0)), 0.2), *shake("m:none1+0.15", "own", 4, 0.30, 0.13),
        *place("m:second-0.12", "garden", "own", things=("bask",)), *tree("m:second-0.12"), *own("m:second-0.12", 0.88, 0.0, -PI2 + 0.4, head=(-0.4, 0, 0), arms=(-2.5, 0.35)), *thing("m:second-0.12", "bask", 0.45, -0.42, 0.0, 0.9), ("m:second+0.6", "own", dict(head=(-0.4, 0, -0.35)), 0.25), ("m:none2-0.1", "own", dict(arms=(-0.5, 0.8), sad=0.8, head=(0.05, 0, 0.35)), 0.25), *shake("m:none2+0.2", "own", 4, 0.28, 0.13),
        *place("m:third-0.12", "garden", "own", things=("bask",)), *tree("m:third-0.12"), *own("m:third-0.12", -0.62, 0.0, PI2 - 0.4, head=(-0.35, 0, 0), arms=(-0.95, -0.25)), *thing("m:third-0.12", "bask", 0.0, -0.36, 0.0, 0.9, 0.46, hold="own.robe"), ("m:third+0.9", "own", dict(lean=-0.14, head=(-0.4, 0, 0)), 0.4), ("m:none3-0.15", "own", dict(lean=0.05, sad=1.0, head=(0.35, 0, -0.35), arms=(-0.3, 0.2)), 0.35), ("m:none3-0.12", "bask", dict(hold=None, x=-0.36, y=-0.34, z=0.40, rz=0.0), 0.04), ("m:none3-0.06", "bask", dict(z=0.0), 0.24),
        # cut it down
        *place("b3-0.10", "garden", "own", things=("axe",)), *tree("b3-0.10"), *own("b3-0.10", -0.62, -0.15, 0.25, sad=-0.8, armR=(-1.5, -0.5)), *axe("b3-0.10"), ("b3+0.7", "own", dict(armR=(-0.6, 0.7)), 0.25), ("m:cut2-0.25", "own", dict(face=PI2 - 0.4, armL=(-2.7, 0.2), armR=(-1.4, 0.2)), 0.25), *hop("m:cut2+0.05", "own", 3, 0.08, 0.13),
        # and the gardener stepped in front of the tree
        *place("b4-0.10", "garden", "own", "gar", things=("axe",)), *tree("b4-0.10"), *own("b4-0.10", -0.70, -0.10, PI2 - 0.3, sad=-0.8, armL=(-2.7, 0.2)), *axe("b4-0.10"), *gar("b4-0.10", 1.35, 0.0, -PI2 + 0.2, arms=(-0.6, 0.4)), *run("b4+0.05", "gar", 1.35, 0.0, 0.26, 0.0, 0.85, 0.09, 0.13), ("b4+0.75", "gar", dict(face=-0.75, arms=(-1.45, 1.35), sad=0.5), 0.2), ("b4+1.0", "own", dict(lean=0.14, armL=(-2.2, 0.4)), 0.2),
        # give it one more year
        *place("m:sir-0.12", "garden", "own", "gar", things=("axe",)), *tree("m:sir-0.12"), *own("m:sir-0.12", -0.46, -0.10, PI2 - 0.35, sad=-0.5, armL=(-0.75, 0.2)), *axe("m:sir-0.12", ry=1.15), *gar("m:sir-0.12", 0.42, -0.05, -PI2 + 0.45, arms="pray", sad=0.6), *nod("m:sir+0.3", "gar", 3), ("m:more-0.05", "gar", dict(armR=(-1.8, 0.25), armL=(-0.6, 0.3), head=(-0.1, 0, 0)), 0.25), ("m:more+0.8", "own", dict(armL=(-0.45, 0.15), sad=0.0, head=(0, 0.2, 0)), 0.5),
        # I'll dig, and I'll put poop on it
        *place("b5-0.10", "garden", "own", "gar", things=("spade", "pile")), *tree("b5-0.10"), *own("b5-0.10", -0.78, 0.20, PI2 - 0.3, armR="hips", armL="hips", s=0.88), *gar("b5-0.10", 0.80, 0.02, -PI2 + 0.25, armR=(-1.20, 0.10), armL=(-1.0, -0.10)), *thing("b5-0.10", "spade", 0.0, -0.02, 0.0, 1.0, 0.02, hold="gar.R"), *thing("b5-0.10", "pile", -0.24, 0.08, 0.0, 0.40), ("b5+0.3", "pile", dict(s=0.62), 1.6), *dig("b5+0.05"), *dig("b5+0.75"),
        *place("m:poop-0.12", "garden", "gar", "pip", things=("ox", "poopB", "bask", "poop")), *tree("m:poop-0.12"), *thing("m:poop-0.12", "ox", -0.76, 0.66, 0.45, 0.95), *gar("m:poop-0.12", 0.74, -0.05, -PI2 + 0.35, arms=(-1.0, -0.22), joy=0.8), *thing("m:poop-0.12", "bask", 0.0, -0.38, 0.0, 1.0, 0.48, hold="gar.robe"), *thing("m:poop-0.12", "poopB", 0.0, -0.38, 0.0, 0.34, 0.62, hold="gar.robe"), *thing("m:poop-0.12", "poop", 0.16, 0.10, 0.0, 0.0), ("m:poop+0.45", "gar", dict(lean=-0.30, arms=(-1.35, -0.15)), 0.2), ("m:poop+0.62", "poopB", dict(vis=0.0), 0.04), ("m:poop+0.62", "poop", dict(s=0.75), 0.18), *pip("m:poop-0.12", -0.36, -0.55, PI2 - 0.3, s=0.66), ("m:poop+0.70", "pip", dict(face=0.0, x=-0.52, look=0.0), 0.25), *hop("m:poop+0.70", "pip", 2, 0.12, 0.12),
        *place("m:yes-0.12", "garden", "pip", things=("poop",)), *tree("m:yes-0.12"), *thing("m:yes-0.12", "poop", 0.52, 0.02, 0.0, 0.62), *pip("m:yes-0.12", -0.04, -0.62, 0.0, s=0.78), *nod("m:yes+0.0", "pip", 4), ("m:yes+1.3", "pip", dict(face=PI2 - 0.55, look=0.2), 0.3), ("m:yes+2.0", "pip", dict(face=0.0, look=0.0), 0.3),
        # if there are figs, great; if not...
        *place("b6-0.10", "garden", "own", "gar", things=("spark",)), *tree("b6-0.10"), *own("b6-0.10", -0.72, -0.05, PI2 - 0.4, head=(-0.3, 0, 0)), *gar("b6-0.10", 0.82, -0.05, -PI2 + 0.4, armR=(-2.0, 0.2), head=(-0.3, 0, 0), joy=0.8), ("b6+0.3", "tree", dict(look=1.0), 1.4), *thing("b6-0.10", "spark", TX, TY - 0.4, 0.0, 0.02, 1.25), ("b6+0.9", "spark", dict(s=1.0), 0.6), ("m:great-0.1", "own", dict(arms=(-2.6, 0.45), joy=1.0), 0.2), ("m:great-0.1", "gar", dict(arms=(-2.6, 0.45), joy=1.0), 0.2), *hop("m:great-0.05", "own", 2, 0.10, 0.13), *hop("m:great+0.02", "gar", 2, 0.10, 0.13),
        *place("m:ifnot-0.12", "garden", "own", "gar", things=("axe", "rock")), *tree("m:ifnot-0.12"), *thing("m:ifnot-0.12", "rock", 0.02, -0.15, 0.0, 1.0, 0.10), *own("m:ifnot-0.12", -0.72, -0.05, PI2 - 0.45, armR="hips", armL="hips"), *gar("m:ifnot-0.12", 0.76, -0.05, -PI2 + 0.45, arms="pray", head=(0.15, 0, 0)), *thing("m:ifnot-0.12", "axe", 0.02, -0.44, 0.0, 1.05, 0.31, ry=-2.05), ("m:then-0.1", "own", dict(armL=(-1.3, 0.05), sad=0.4), 0.3), *nod("m:then+0.2", "gar", 3), ("m:then+1.0", "gar", dict(head=(0.30, 0, -0.2), sad=0.5), 0.3),
        # the story stops
        *place("b7-0.10", "garden", "gar", things=("spade",)), *tree("b7-0.10"), *gar("b7-0.10", 0.72, -0.05, -PI2 + 0.55, kneel=0.92, arms=(-0.8, -0.15), head=(-0.30, 0, 0)), *thing("b7-0.10", "spade", -0.50, 0.10, 0.3, 1.0, 0.50), ("b7+1.5", "gar", dict(head=(-0.12, 0, 0.35)), 0.5),
        *place("m:never-0.12", "town", "jesus", "l1", "l2", "l3"), *listen("m:never-0.12", arms="pray", joy=0.6), ("m:never+0.6", "l1", dict(arms=(-1.1, 0.7), lean=-0.08), 0.3), ("m:never+0.8", "l2", dict(arms=(-1.1, 0.7), lean=-0.08), 0.3), *hop("m:never+0.9", "l3", 4, 0.08, 0.14), ("m:never+1.3", "jesus", dict(head=(0.05, 0.12, 0.35), arms="open"), 0.4), ("m:never+2.2", "jesus", dict(head=(0.05, -0.05, -0.35)), 0.4),
        # maybe that year isn't over yet
        *place("b8-0.10", "garden", things=("spark",)), *tree("b8-0.10"), ("b8+0.4", "tree", dict(look=0.42), 1.6), *thing("b8-0.10", "spark", TX, TY - 0.55, 0.0, 0.02, 1.15), ("b8+0.8", "spark", dict(s=0.8), 0.8),
        # who gave you one more chance?
        *place("b9-0.10", "garden", "pip"), *tree("b9-0.10", 0.42), *pip("b9-0.10", -0.10, -0.55, PI2 - 0.5, s=0.72, head=(-0.25, 0, 0)), ("b9+0.7", "pip", dict(face=0.05, head=(0, 0, 0)), 0.4), *nod("m:chance-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (-0.12, 0.1, 1.02), -90, 5, 4.9, 45, 0.08),
        ("m:man-0.12", (0.0, 0.0, 0.92), -90, 5, 4.8, 45, 0.05),
        ("b2-0.10", (-0.15, 0.2, 0.98), -90, 6, 5.0, 45, 0.08),
        ("m:second-0.12", (-0.18, 0.2, 1.12), -90, 3, 3.9, 45, 0.06),
        ("m:third-0.12", (0.32, 0.2, 1.10), -90, 3, 4.2, 45, 0.06),
        ("b3-0.10", (-0.18, 0.2, 1.02), -90, 4, 4.2, 45, 0.08),
        ("b4-0.10", (-0.28, 0.0, 1.00), -90, 3, 3.6, 45, 0.08),
        ("m:sir-0.12", (0.0, 0.1, 1.02), -90, 5, 4.9, 45, 0.06),
        ("b5-0.10", (0.0, 0.0, 0.96), -90, 3, 3.8, 45, 0.06),
        ("m:poop-0.12", (0.0, 0.1, 0.96), -90, 7, 5.1, 45, 0.05),
        ("m:yes-0.12", (0.0, 0.1, 0.92), -90, 7, 5.0, 45, 0.05),
        ("b6-0.10", (0.10, -0.3, 0.52), -90, 6, 2.8, 45, 0.08),
        ("m:ifnot-0.12", (0.05, 0.1, 1.06), -90, 4, 5.1, 45, 0.06),
        ("b7-0.10", (0.02, 0.0, 0.96), -90, 6, 4.9, 45, 0.06),
        ("m:never-0.12", (0.08, 0.1, 1.00), -90, 5, 4.9, 45, -0.06),
        ("b8-0.10", (0.0, 0.0, 0.92), -90, 5, 4.8, 45, 0.05),
        ("b9-0.10", (TX, TY, 1.12), -90, 2, 2.9, 45, 0.10),
        (None, (0.02, 0.0, 0.56), -90, 7, 3.4, 45, 0.08),
    ],
    sfx=[("m:cut+0.05", "stomp.wav", 0.06), ("m:cut2+0.05", "stomp.wav", 0.07), ("b4+0.05", "zip-up.wav", 0.05), ("b5+0.10", "dig.wav", 0.08), ("b5+0.80", "dig.wav", 0.08), ("m:poop+0.60", "splash.wav", 0.05), ("m:poop+0.70", "boing.wav", 0.06), ("b6+0.6", "sparkle.wav", 0.07), ("m:great-0.05", "ding.wav", 0.06), ("m:then+0.1", "clonk.wav", 0.05), ("b8+0.6", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

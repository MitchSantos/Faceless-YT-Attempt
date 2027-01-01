"""Little Lamb Stories EP151: Nathanael under the fig tree (John 1:43-51). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(tree=("fgt", "rkA"), road=("rkB", "ol"), town=("hA", "hB"), out=())
WHO = ("nat", "phi", "jes", "f1", "f2", "pip")
THINGS = ("qst", "gate", "gl", "scr", "nzA", "nzB", "stA")
place = places(SETS, WHO, THINGS)


def tree(t):
    return thing(t, "fgt", -0.10, 0.85, 0.0, 1.22) + thing(t, "rkA", 1.35, 2.2, 0.6, 1.1)


def road(t):
    return thing(t, "rkB", -1.35, 2.0, 0.4, 1.1) + thing(t, "ol", 1.30, 2.1, 0.0, 1.2)


EP = dict(
    slug="undertree", title="UNDER THE FIG TREE", ref="John 1",
    verse=["\u201c\u2026when thou wast under", "the fig tree, I saw thee.\u201d"],
    verse_ref="JOHN 1:48 (KJV)",
    vo=dict(
        text=("\"Nazareth? Can anything good come from there?\"\n"
              "That's what Nathanael said, when his friend told him about Jesus.\n"
              "And Philip didn't argue. He just said, \"Come and see.\"\n"
              "So he came. And Jesus saw him, and he said, \"Now here's a man who says what he thinks!\"\n"
              "\"How do you know me?\" said Nathanael. \"We never met!\"\n"
              "And Jesus said, \"Before Philip called you, when you were under the fig tree... I saw you.\"\n"
              "And what happened under that tree? Nobody knows. The Bible doesn't tell us.\n"
              "But Nathanael knew. And he said, \"You are the Son of God!\"\n"
              "And Jesus said, \"You believe because of a tree? You'll see much bigger things than that.\"\n"
              "So where's the place... where you thought that nobody saw you?"),
        beats=["\"Nazareth? Can anything good", "That's what Nathanael said,", "And Philip didn't argue.", "So he came. And", "\"How do you know", "And Jesus said, \"Before", "And what happened under", "But Nathanael knew. And", "And Jesus said, \"You", "So where's the place..."],
        marks={"good": "Can anything good", "when": "when his friend", "said": "He just said", "come": "\"Come and see", "saw": "And Jesus saw him", "here": "\"Now here's a man", "says": "who says what", "how": "\"How do you", "met": "\"We never met", "bef": "\"Before Philip", "tree": "when you were under", "isaw": "I saw you.\"", "happ": "And what happened", "tell": "The Bible doesn't", "son": "\"You are the Son", "bec": "\"You believe", "big": "You'll see much", "where": "So where's the place", "nob": "where you thought"},
        hold=3.6),
    music=dict(sad="b4", resolve="m:isaw"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:tree-0.12", "firstlight", 0.04), ("m:isaw-0.12", "story", 0.04), ("b6-0.10", "firstlight", 0.04), ("b7-0.10", "story", 0.04), ("m:big-0.12", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("fgt", "rkA", "rkB", "ol", "hA", "hB")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        nat=dict(preset="man1", robe=(0.26, 0.44, 0.34), cloth=None, hair=(0.12, 0.08, 0.05), brows=True, s=0.0), phi=dict(preset="man4", robe=(0.62, 0.36, 0.22), hair=(0.34, 0.19, 0.09), brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), f1=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), f2=dict(preset="man2", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        fgt=dict(kind="figtree", vis=0.0), rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), nzA=dict(kind="house", vis=0.0), nzB=dict(kind="house", vis=0.0), qst=dict(kind="word", vis=0.0, args=dict(text="?", size=0.75, col=(0.62, 0.08, 0.05), glow=0.10)), gate=dict(kind="heavengate", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=7.0, r=0.5, count=60, size=0.4)), scr=dict(kind="scroll", vis=0.0), stA=dict(kind="rocks", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # Nazareth? Can anything good come from there?
        *place("0", "road", "nat", "phi", things=("nzA", "nzB")), *road("0"), *thing("0", "nzA", -0.35, 4.2, 0.1, 0.75), *thing("0", "nzB", 0.35, 4.6, -0.1, 0.75), *who("0", "nat", -0.34, 0.0, 0.25, s=1.0, arms=(-0.75, 0.9), head=(0, 0.14, 0)), *who("0", "phi", 0.50, 0.12, -0.8, s=0.94), ("0.5", "nat", dict(armL=(-0.75, 1.0), head=(-0.05, -0.14, 0.2)), 0.35), ("m:good-0.1", "nat", dict(face=0.6, arms=(-0.75, 0.9), head=(0, 0.12, 0)), 0.35), *shake("m:good+0.4", "nat", 6),
        # that's what Nathanael said when his friend told him about Jesus
        *place("b1-0.10", "tree", "nat", "phi"), *tree("b1-0.10"), *who("b1-0.10", "nat", -0.38, 0.05, 0.45, arms=(-1.2, -0.30)), *who("b1-0.10", "phi", 1.20, 0.0, -PI2 + 0.45), ("b1+0.0", "phi", dict(x=0.45), 0.9), ("m:when-0.05", "phi", dict(armR=(-1.5, 0.6), joy=1.0), 0.25), ("m:when+0.7", "phi", dict(armR=(-1.0, 0.4)), 0.25),
        # he just said: come and see
        *place("b2-0.10", "tree", "nat", "phi"), *tree("b2-0.10"), *who("b2-0.10", "nat", -0.45, 0.10, 0.65, s=0.92, arms=(-1.2, -0.30)), *who("b2-0.10", "phi", 0.40, -0.05, -0.55, s=1.0), ("b2+0.6", "phi", dict(arms=(-0.45, 0.55)), 0.3), ("m:come-0.05", "phi", dict(armR="down", armL=(-1.3, 0.35), joy=0.8, face=0.35), 0.3), ("m:come+0.5", "phi", dict(armL=(-0.8, 0.2)), 0.2), ("m:come+0.75", "phi", dict(armL=(-1.3, 0.35)), 0.2), ("m:come+0.6", "nat", dict(arms="down", head=(0, 0, 0.1)), 0.3),
        # so he came. And Jesus saw him
        *place("b3-0.10", "road", "nat", "phi"), *road("b3-0.10"), *who("b3-0.10", "phi", -0.05, 0.25, PI2 - 0.35, s=0.92), *who("b3-0.10", "nat", -0.75, 0.0, PI2 - 0.35, s=0.92), ("b3-0.05", "phi", dict(x=0.70), 1.8), ("b3-0.05", "nat", dict(x=0.05), 1.8),
        *place("m:saw-0.12", "road", "jes", "f1", "nat"), *road("m:saw-0.12"), *who("m:saw-0.12", "jes", 0.38, 0.0, -0.75, s=0.98), *who("m:saw-0.12", "f1", 0.80, 0.60, -0.8, s=0.90), *who("m:saw-0.12", "nat", -0.52, 0.05, PI2 - 0.55, s=0.92), ("m:here-0.05", "jes", dict(armR=(-1.35, 0.30), joy=0.8), 0.3), ("m:says+0.0", "f1", dict(head=(0, 0, -0.2)), 0.25), ("m:says+0.1", "nat", dict(head=(0, 0, -0.5), armL=(-1.9, -0.15)), 0.3),
        # how do you know me?
        *place("b4-0.10", "road", "nat"), *road("b4-0.10"), *who("b4-0.10", "nat", 0.0, 0.0, 0.35, s=1.04, armL=(-2.0, -0.22), head=(0, 0.10, 0)), ("m:met-0.05", "nat", dict(armL=(-0.75, 0.9), armR=(-0.75, 0.9), head=(0, -0.10, 0)), 0.25), *shake("m:met+0.3", "nat", 4),
        # before Philip called you, when you were under the fig tree
        *place("b5-0.10", "road", "jes", "nat"), *road("b5-0.10"), *who("b5-0.10", "jes", 0.35, 0.0, -0.70, s=1.0, armR=(-0.9, 0.35)), *who("b5-0.10", "nat", -0.45, 0.05, PI2 - 0.55, s=0.94),
        *place("m:tree-0.12", "tree", "nat", things=("gl",)), *tree("m:tree-0.12"), *who("m:tree-0.12", "nat", -0.05, 0.25, 0.0, s=0.92, kneel=0.95, arms="pray", head=(0.30, 0, 0), sad=0.7, eyes=1.0), *thing("m:tree-0.12", "gl", -0.05, 0.3, 0.0, 0.8, 1.0),
        *place("m:isaw-0.12", "road", "jes"), *road("m:isaw-0.12"), *who("m:isaw-0.12", "jes", 0.0, 0.0, -0.10, s=1.05, joy=0.6), ("m:isaw+0.0", "jes", dict(armR=(-1.9, -0.24)), 0.35),
        # what happened under that tree? Nobody knows
        *place("b6-0.10", "tree", things=("qst",)), *tree("b6-0.10"), *thing("b6-0.10", "qst", -0.10, -0.10, 0.0, 0.0, 0.62), ("m:happ+0.8", "qst", dict(s=0.9), 0.3), ("m:tell-0.1", "qst", dict(rz=0.35), 0.4), ("m:tell+0.5", "qst", dict(rz=-0.35), 0.5),
        # but Nathanael knew
        *place("b7-0.10", "road", "jes", "nat", "f1", "phi"), *road("b7-0.10"), *who("b7-0.10", "jes", 0.34, 0.0, -0.80, s=0.98), *who("b7-0.10", "nat", -0.42, 0.0, PI2 - 0.45, s=0.92, arms=(-2.0, -0.24)), *who("b7-0.10", "f1", 0.85, 0.65, -0.8, s=0.88), *who("b7-0.10", "phi", -0.90, 0.65, 0.8, s=0.88), ("m:son-0.1", "nat", dict(kneel=0.8, arms="pray", joy=1.0, head=(-0.20, 0, 0)), 0.45), ("m:son+0.4", "phi", dict(joy=1.0, armL=(-2.3, 0.4)), 0.3),
        # you'll see much bigger things than that
        *place("b8-0.10", "road", "jes", "nat"), *road("b8-0.10"), *who("b8-0.10", "jes", 0.32, 0.0, -0.75, s=1.0, joy=1.0), *who("b8-0.10", "nat", -0.42, 0.0, PI2 - 0.45, s=0.92, joy=0.6), ("m:bec+0.4", "jes", dict(armR=(-1.1, 0.35)), 0.3),
        *place("m:big-0.12", "road", "jes", "nat", things=("gate",)), *thing("m:big-0.12", "rkB", -1.35, 2.0, 0.4, 1.1), ("m:big-0.12", "ol", dict(vis=0.0), 0.02), *who("m:big-0.12", "jes", 0.34, -0.20, PI - 0.3, s=0.90, armR=(-2.4, 0.2)), *who("m:big-0.12", "nat", -0.34, -0.20, PI + 0.3, s=0.86), *thing("m:big-0.12", "gate", 0.0, 2.4, 0.0, 0.25, 2.05), ("m:big-0.05", "gate", dict(s=0.85), 1.6),
        # the place where you thought nobody saw you
        *place("b9-0.10", "tree", "pip"), *tree("b9-0.10"), *pip("b9-0.10", 0.0, -0.05, 0.7, s=0.72), ("m:where+0.6", "pip", dict(face=0.0), 0.35), *nod("m:nob+0.3", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.03, 0.0, 0.98), -90, 5, 4.2, 45, 0.05),
        ("b2-0.10", (0.05, 0.1, 1.08), -90, 5, 5.4, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.98), -90, 5, 4.2, 45, 0.05),
        ("m:saw-0.12", (0.0, 0.1, 0.92), -90, 5, 5.0, 45, 0.04),
        ("b4-0.10", (0.0, 0.1, 0.96), -90, 5, 4.6, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 1.02), -90, 4, 3.5, 45, 0.05),
        ("m:tree-0.12", (-0.02, 0.0, 0.96), -90, 5, 4.1, 45, 0.04),
        ("m:isaw-0.12", (-0.02, 0.2, 1.00), -90, 6, 5.0, 45, 0.06),
        ("b6-0.10", (0.0, 0.0, 1.05), -90, 4, 3.3, 45, 0.05),
        ("b7-0.10", (0.0, 0.2, 1.08), -90, 6, 5.4, 45, 0.06),
        ("b8-0.10", (0.0, 0.1, 0.90), -90, 6, 5.0, 45, 0.05),
        ("m:big-0.12", (0.0, 0.0, 0.96), -90, 5, 4.1, 45, 0.04),
        ("b9-0.10", (0.0, 0.2, 1.35), -90, 3, 5.6, 45, 0.05),
        (None, (0.0, 0.0, 0.88), -90, 6, 4.9, 45, 0.06),
    ],
    sfx=[("m:good-0.05", "boing.wav", 0.03), ("m:isaw+0.0", "sparkle.wav", 0.06), ("m:big-0.05", "shofar_short.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

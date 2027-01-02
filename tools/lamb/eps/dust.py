"""Little Lamb Stories EP117: the book that everybody forgot (2 Kings 22 and 23). Family-friendly: a king who listened."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(gods=("court",), hallS=("hall", "thr"), out=("oli",))
WHO = ("jos", "boy", "pri", "w1", "w2", "scr", "pip")
THINGS = ("book", "dustP", "crownJ", "beam1", "plk1", "plk2", "blkA", "blkB", "tearR", "tL", "tR", "scrl", "all1", "gleam", "beamL", "col1")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P, T, M = st.P, st.T, st.P.stage_matrix()
    c = st.state["book"]
    if c["vis"] > 0.5:
        P.dustbook_pose(st.A["book"]["root"], c["look"])
    P.puffs_pose(st.A["dustP"]["root"], (t - T("m:gods") + 0.75) / 2.4)
    c = st.state["all1"]
    if c["vis"] > 0.5:
        P.guests_pose(st.A["all1"]["root"], t, c["look"])
    for w, z, k in (("jos", 0.215, 1.0), ("boy", 0.200, 1.12)):
        if st.state[w]["s"] > 0.1 and st.state["crownJ"]["vis"] > 0.5:
            st.A["crownJ"]["root"].matrix_world = st.A[w]["head"].matrix_world @ M.Translation((0, 0.01, z)) @ M.Scale(k, 4)
    for n, sd in (("tL", -1), ("tR", 1)):
        P.tear_pose(st, t, n, "jos", sd, T("m:cried") - 0.1 + (0.5 if sd > 0 else 0.0))


def house(t):
    """God's old house."""
    return thing(t, "court", 0.0, 0.75)


def hall(t, throne=True):
    return thing(t, "hall", 0.0, -0.55) + (thing(t, "thr", 0.0, 0.88) if throne else [])


def jos(t, x, y, face, **ch):
    return who(t, "jos", x, y, face, **ch) + thing(t, "crownJ", 0.0, 0.0)


def sits(t, **ch):
    return hall(t) + jos(t, 0.0, 0.93, 0.0, **dict(dict(kneel=0.62, z=0.18, arms=(-0.95, 0.12)), **ch))


def scroll(t, who_, s=1.0):
    """An open book in somebody's hands."""
    return held(t, "scrl", who_ + ".robe", 0.0, -0.40, 0.78, s)


EP = dict(
    slug="dust", title="THE BOOK EVERYBODY FORGOT", ref="2 Kings 22",
    verse=["\u201cI have found the book of the law", "in the house of the LORD.\u201d"],
    verse_ref="2 KINGS 22:8 (KJV)",
    vo=dict(
        text=("They were fixing an old building. And they found something that everybody forgot.\n"
              "Josiah was a king. And he became the king when he was only eight years old! And now he was grown up. And he wanted to fix God's house.\n"
              "So the workers came, with wood, and with stones. And the priest looked around in there. And he found a book.\n"
              "And it was God's book! They'd lost it. In God's own house!\n"
              "So they took it to the king. And they read it to him.\n"
              "And the king tore his clothes. And he cried. Because it was all in there. And nobody was doing it.\n"
              "And God said, \"I heard you. Because your heart was soft.\"\n"
              "And Josiah called everybody. Big and small. And he read them the book. Every word!\n"
              "\"From now on,\" he said, \"we'll do it. With all our heart.\"\n"
              "Is there a book in your house, that's covered in dust?"),
        beats=["They were fixing an", "Josiah was a king.", "So the workers came,", "And it was God's", "So they took it", "And the king tore", "And God said, \"I", "And Josiah called everybody.", "\"From now on,\" he", "Is there a book"],
        marks={"found": "And they found", "josiah": "Josiah was", "eight": "when he was only", "grown": "And now he was", "fix": "And he wanted", "wood": "with wood", "priest": "And the priest", "book": "And he found a book", "gods": "it was God's", "lost": "They'd lost", "own": "In God's own", "read": "And they read it", "tore": "the king tore", "cried": "And he cried", "because": "Because it was", "nobody": "And nobody", "heard": "I heard you", "soft": "Because your heart", "called": "And Josiah called", "every": "Every word", "now": "\"From now", "heart": "With all our", "house": "Is there a book", "dust": "covered in dust"},
        hold=3.6),
    music=dict(sad="m:tore", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:priest-0.12", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("m:cried-0.12", "dusk", 0.04), ("b7-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:eight+0.2", "m:grown-0.25", "8 YEARS OLD")],
    clip_ok=[(n, "*") for n in THINGS + ("court", "hall", "thr", "oli")],
    touch=[("w1", "w2")],
    set=dict(road=False, hills=0, stones=1, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 4.2)],
             decor=[("mound", dict(at=(-2.0, 4.65), w=2.3, d=0.85, h=0.72)), ("mound", dict(at=(0.1, 4.80), w=2.0, d=0.8, h=0.58)), ("mound", dict(at=(2.1, 4.6), w=2.2, d=0.85, h=0.76))]),
    cast=dict(
        jos=dict(preset="king", robe=(0.30, 0.34, 0.58), hair=(0.36, 0.22, 0.12), brows=True, s=0.0), boy=dict(preset="boy", robe=(0.30, 0.34, 0.58), hair=(0.36, 0.22, 0.12), sash="gold", s=0.0), pri=dict(preset="elder", robe=(0.90, 0.88, 0.80), cloth=(0.94, 0.92, 0.86), sash=(0.62, 0.22, 0.24), beard_col=(0.70, 0.66, 0.60), brows=True, s=0.0),
        w1=dict(preset="man4", robe=(0.56, 0.40, 0.26), hair=(0.14, 0.09, 0.06), beard=True, brows=True, s=0.0), w2=dict(preset="man4", robe=(0.36, 0.48, 0.40), hair=(0.40, 0.24, 0.13), beard=False, brows=True, s=0.0), scr=dict(preset="man1", robe=(0.44, 0.36, 0.52), cloth=(0.88, 0.84, 0.76), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        court=dict(kind="court", vis=0.0), hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), thr=dict(kind="throne", vis=0.0), oli=dict(kind="olive", vis=0.0),
        book=dict(kind="dustbook", vis=0.0), dustP=dict(kind="puffs", vis=0.0, args=dict(x0=0.02, x1=0.62, count=22, r=0.13)), scrl=dict(kind="scroll", vis=0.0), crownJ=dict(kind="crown", vis=0.0),
        beam1=dict(kind="staff", vis=0.0, args=dict(top=0.0, bottom=1.7)), plk1=dict(kind="driftplank", vis=0.0, args=dict(L=1.5)), plk2=dict(kind="driftplank", vis=0.0, args=dict(L=1.2)), blkA=dict(kind="block", vis=0.0, args=dict(mat="rock")), blkB=dict(kind="block", vis=0.0), col1=dict(kind="brokencolumn", vis=0.0),
        tearR=dict(kind="robetear", vis=0.0), tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), all1=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 8)), s=0.82, gap=0.46)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=14.0, r=0.5, count=40, size=0.4)), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.46, r1=0.20, power=46.0, a=0.10)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # they were fixing an old building, and they found something
        *place("0", "gods", "w1", "w2", things=("plk1", "book")), *house("0"), *who("0", "w1", -0.62, 0.15, PI2 - 0.3, arms=(-0.9, 0.05)), *who("0", "w2", 0.62, 0.15, -PI2 + 0.3, arms=(-0.9, 0.05)), *thing("0", "plk1", 0.0, 0.02, 0.0, 0.85, 0.55), *thing("0", "book", 0.0, -0.42, 0.10, 0.90), ("0", "book", dict(look=1.0), 0.04),
        ("m:found-0.1", "w1", dict(head=(0.35, 0, 0.35)), 0.3), ("m:found+0.1", "w2", dict(head=(0.35, 0, -0.35)), 0.3), ("m:found+0.8", "w1", dict(lean=-0.10), 0.4),
        # Josiah became king when he was only eight
        *place("b1-0.10", "hallS", "jos", things=("crownJ",)), *sits("b1-0.10", joy=0.3),
        *place("m:eight-0.60", "hallS", "boy", things=("crownJ",)), *hall("m:eight-0.60"), *who("m:eight-0.60", "boy", 0.0, 0.88, 0.0, s=0.74, kneel=0.62, z=0.20, arms=(-0.9, 0.2), joy=0.4), *thing("m:eight-0.60", "crownJ", 0.0, 0.0), *[(f"m:eight+{0.5 + 0.3 * i:.2f}", "boy", dict(head=(0, 0.14 if i % 2 else -0.14, 0)), 0.26) for i in range(5)],
        *place("m:grown-0.12", "gods", "jos", things=("crownJ", "col1", "blkA", "blkB")), *house("m:grown-0.12"), *jos("m:grown-0.12", 0.10, 0.0, 0.0, arms="hips"), *thing("m:grown-0.12", "col1", -0.78, 0.55, 0.3, 0.85), *thing("m:grown-0.12", "blkA", 0.72, 0.10, 0.4, 1.4, 0.07), *thing("m:grown-0.12", "blkB", 0.55, 0.42, -0.3, 1.3, 0.07), ("m:fix-0.1", "jos", dict(face=-0.5, armR=(-1.6, 0.4)), 0.4), ("m:fix+0.9", "jos", dict(face=0.3, armR=(-0.6, 0.2), armL=(-1.6, 0.5), joy=0.6), 0.4),
        # the workers came, and the priest found a book
        *place("b2-0.10", "gods", "w1", "w2", things=("plk1", "blkA")), *house("b2-0.10"), *who("b2-0.10", "w1", -1.45, 0.25, PI2, armL=(-1.75, 0.10), armR=(-0.3, 0.1)), *thing("b2-0.10", "plk1", -0.265, -0.05, 0.0, 0.85, 0.88, hold="w1.robe", face=PI2), *who("b2-0.10", "w2", 1.25, -0.10, -PI2, arms=(-1.25, -0.10)), *thing("b2-0.10", "blkA", 0.0, -0.44, 0.0, 2.1, 0.66, hold="w2.robe"), *run("b2+0.0", "w1", -1.45, 0.25, -0.42, 0.25, 2.6, 0.03, 0.26), *run("b2+0.3", "w2", 1.25, -0.10, 0.50, -0.10, 2.0, 0.03, 0.26),
        *place("m:priest-0.12", "gods", "pri", things=("book",)), *house("m:priest-0.12"), *who("m:priest-0.12", "pri", 0.40, 0.25, 0.0, head=(0.1, 0, 0.6)), *thing("m:priest-0.12", "book", -0.30, -0.10, 0.15, 1.0), ("m:priest-0.12", "book", dict(look=1.0), 0.04), ("m:priest+0.7", "pri", dict(head=(0.1, 0, -0.6)), 0.5), ("m:book-0.25", "pri", dict(face=-0.65, head=(0.35, 0, 0), lean=-0.10), 0.35), ("m:book+0.2", "pri", dict(armR=(-1.3, 0.1)), 0.3),
        # it was God's book
        *place("b3-0.10", "gods", "pri", things=("book", "dustP", "gleam")), *house("b3-0.10"), *who("b3-0.10", "pri", 0.0, 0.42, 0.0, kneel=0.75, lean=-0.14, head=(0.18, 0, 0), arms=(-0.9, 0.1)), *thing("b3-0.10", "book", 0.0, -0.12, 0.0, 1.15), ("b3-0.10", "book", dict(look=1.0), 0.04), ("b3-0.10", "dustP", dict(vis=1.0, x=0.0, y=-0.20, z=0.10, s=1.0), 0.04), ("m:gods-0.55", "book", dict(look=0.0), 0.45), *thing("b3-0.10", "gleam", 0.0, -0.30, 0.0, 0.02, 0.32), ("m:gods+0.3", "gleam", dict(s=0.8), 0.5), ("m:gods+0.2", "pri", dict(joy=0.9, arms=(-1.6, 0.7), head=(0.05, 0, 0)), 0.35),
        *place("m:lost-0.12", "gods", "pri", things=("scrl",)), *house("m:lost-0.12"), *who("m:lost-0.12", "pri", 0.0, 0.0, 0.0, arms=(-1.05, -0.15), sad=0.4), *scroll("m:lost-0.12", "pri"), *shake("m:lost+0.1", "pri", 4, 0.26, 0.15), ("m:own+0.0", "pri", dict(head=(-0.15, 0, 0.4)), 0.35), ("m:own+0.8", "pri", dict(head=(-0.15, 0, -0.4)), 0.4),
        # they read it to the king
        *place("b4-0.10", "hallS", "jos", "scr", things=("crownJ", "scrl")), *sits("b4-0.10"), *who("b4-0.10", "scr", -0.62, -0.05, PI - 0.55, arms=(-1.05, -0.15)), *scroll("b4-0.10", "scr"), *nod("m:read+0.0", "scr", 5, 0.08, 0.2), ("m:read+0.4", "jos", dict(lean=-0.10), 0.5),
        # the king tore his clothes
        *place("b5-0.10", "hallS", "jos", things=("crownJ", "tearR")), *hall("b5-0.10", False), *jos("b5-0.10", 0.0, 0.0, 0.0, arms=(-1.75, -0.42), sad=0.8), *thing("b5-0.10", "tearR", 0.0, 0.0, 0.0, 1.0, 0.0, hold="jos.robe"), ("b5-0.10", "tearR", dict(vis=0.0), 0.04), ("m:tore+0.47", "jos", dict(arms=(-1.5, 0.7), sad=1.0), 0.16), ("m:tore+0.52", "tearR", dict(vis=1.0), 0.04),
        *place("m:cried-0.12", "hallS", "jos", things=("crownJ", "tearR", "tL", "tR")), *hall("m:cried-0.12", False), *jos("m:cried-0.12", 0.0, 0.0, 0.0, arms=(-0.8, -0.1), sad=1.0, head=(0.18, 0, 0)), *thing("m:cried-0.12", "tearR", 0.0, 0.0, 0.0, 1.0, 0.0, hold="jos.robe"),
        *place("m:because-0.12", "hallS", "jos", "scr", things=("crownJ", "tearR", "scrl")), *hall("m:because-0.12", False), *jos("m:because-0.12", 0.40, 0.0, -0.45, arms=(-0.8, 0.2), sad=0.9), *thing("m:because-0.12", "tearR", 0.0, 0.0, 0.0, 1.0, 0.0, hold="jos.robe"), *who("m:because-0.12", "scr", -0.46, 0.05, 0.45, arms=(-1.05, -0.15), sad=0.5), *scroll("m:because-0.12", "scr"), ("m:because+0.1", "jos", dict(armR=(-1.5, 0.1)), 0.35), *shake("m:nobody+0.0", "jos", 5, 0.24, 0.15),
        # and God said, I heard you
        *place("b6-0.10", "hallS", "jos", things=("crownJ", "tearR", "beamL")), *hall("b6-0.10", False), *jos("b6-0.10", 0.0, 0.0, 0.25, kneel=0.75, arms="pray", sad=0.6, head=(-0.12, 0, 0)), *thing("b6-0.10", "tearR", 0.0, 0.0, 0.0, 1.0, -0.325, hold="jos.robe"), *thing("b6-0.10", "beamL", 0.62, 0.40, 0.0, 1.0), ("m:soft-0.1", "jos", dict(armL=(-0.6, 0.1), armR=(-1.70, -0.45), sad=0.0), 0.5),
        # Josiah called everybody, and read them the book
        *place("b7-0.10", "gods", "jos", things=("crownJ", "all1")), *house("b7-0.10"), *thing("b7-0.10", "all1", 0.0, 0.85), ("b7-0.10", "all1", dict(look=0.0), 0.04), *jos("b7-0.10", 0.0, -0.05, 0.0, arms=(-1.2, 0.95), joy=0.4), *nod("b7+0.5", "jos", 2),
        *place("m:every-1.75", "gods", "jos", "boy", things=("crownJ", "scrl", "all1")), *house("m:every-1.75"), *thing("m:every-1.75", "all1", 0.0, 0.95), *jos("m:every-1.75", 0.0, 0.0, 0.0, arms=(-1.05, -0.15), head=(0.10, 0, 0)), *scroll("m:every-1.75", "jos"), *nod("m:every+0.0", "jos", 4, 0.10, 0.2),
        # from now on, we'll do it, with all our heart
        *place("b8-0.10", "gods", "jos", things=("crownJ", "scrl")), *house("b8-0.10"), *jos("b8-0.10", 0.0, 0.0, 0.0, armR=(-1.30, -0.10), armL=(-2.5, 0.2), joy=0.5), *held("b8-0.10", "scrl", "jos.robe", 0.0, -0.385, 0.74, 0.9),
        *place("m:heart-0.12", "gods", "jos", things=("crownJ", "all1")), *house("m:heart-0.12"), *thing("m:heart-0.12", "all1", 0.0, 0.75), ("m:heart-0.12", "all1", dict(look=1.0), 0.04), *jos("m:heart-0.12", 0.0, -0.05, 0.0, armR=(-1.70, -0.45), joy=1.0),
        # is there a book in your house, covered in dust?
        *place("b9-0.10", "gods", "pip", things=("book",)), *house("b9-0.10"), *thing("b9-0.10", "book", 0.42, -0.30, -0.2, 1.0), ("b9-0.10", "book", dict(look=1.0), 0.04), *pip("b9-0.10", -0.26, -0.35, PI2 - 0.4, s=0.76), ("b9+1.4", "pip", dict(face=0.0), 0.4), *nod("m:dust-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.50), -90, 8, 4.6, 45, 0.12),
        ("m:eight-0.60", (0.0, 0.5, 0.96), -90, 5, 4.4, 45, 0.05),
        ("m:grown-0.12", (0.0, 0.5, 0.86), -90, 6, 3.8, 45, 0.08),
        ("b2-0.10", (0.0, 0.1, 0.90), -90, 6, 4.6, 45, 0.05),
        ("m:priest-0.12", (0.0, 0.1, 0.86), -90, 7, 4.8, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 0.55), -90, 7, 4.0, 45, 0.06),
        ("m:lost-0.12", (0.0, 0.0, 0.56), -90, 11, 3.2, 45, 0.08),
        ("b4-0.10", (0.0, 0.0, 0.96), -90, 4, 3.2, 45, 0.06),
        ("b5-0.10", (0.0, 0.4, 0.96), -90, 5, 4.6, 45, 0.05),
        ("m:cried-0.12", (0.0, 0.0, 0.92), -90, 4, 3.4, 45, 0.06),
        ("m:because-0.12", (0.0, 0.0, 0.98), -90, 3, 2.6, 45, 0.08),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 4, 3.8, 45, 0.05),
        ("b7-0.10", (0.10, 0.0, 0.82), -90, 6, 4.1, 45, 0.06),
        ("m:every-1.75", (0.0, 0.3, 0.98), -90, 8, 5.0, 45, 0.06),
        ("b8-0.10", (0.0, 0.0, 0.98), -90, 4, 3.4, 45, 0.06),
        ("m:heart-0.12", (0.0, 0.0, 1.02), -90, 3, 3.4, 45, 0.06),
        ("b9-0.10", (0.0, 0.2, 0.96), -90, 7, 4.8, 45, 0.06),
        (None, (0.06, -0.1, 0.36), -90, 8, 3.6, 45, 0.08),
    ],
    sfx=[("m:found+0.0", "ding.wav", 0.05), ("m:gods-0.55", "puff.wav", 0.07), ("m:gods+0.3", "sparkle.wav", 0.07), ("m:tore+0.47", "zip-up.wav", 0.06), ("m:heart+0.0", "crowd_shout.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

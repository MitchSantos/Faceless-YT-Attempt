"""Little Lamb Stories EP111: the silver cup in the wrong bag (Genesis 44 and 45). Family-friendly: brothers who get a second chance."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(palace=("hall", "throne"), road=("pa", "pb"), out=(), egypt=("pyr", "pc"))
WHO = ("jos", "jud", "ben", "b2", "b3", "b4", "help", "pip")
THINGS = ("cup", "sA", "sB", "sC", "ass", "eleven", "court2", "tL", "tR", "tab", "coatM", "gleam")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    for n in ("eleven", "court2"):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.guests_pose(st.A[n]["root"], t, c["look"])
    for n, sd in (("tL", -1), ("tR", 1)):
        P.tear_pose(st, t, n, "jos", sd, st.T("m:cried") - 0.2 + (0.5 if sd > 0 else 0.0))


def palace(t, throne=True):
    return thing(t, "hall", 0.0, -0.55) + (thing(t, "throne", 0.0, 0.88) if throne else [(t, "throne", dict(vis=0.0), 0.04)])


def road(t):
    return thing(t, "pa", -1.15, 1.9, 0.3, 1.15) + thing(t, "pb", 1.30, 2.5, -0.4, 1.25)


def jos(t, x, y, face, **ch):
    return who(t, "jos", x, y, face, **ch)


def king(t, **ch):
    return jos(t, 0.0, 0.93, 0.0, **dict(dict(kneel=0.62, z=0.18, arms=(-0.95, 0.12)), **ch))


def three(t, u=(0.0, 0.0, 0.0)):
    """Three open bags in a row."""
    return thing(t, "sA", -0.62, 0.0, 0.0, 1.15) + thing(t, "sB", 0.0, -0.05, 0.0, 1.15) + thing(t, "sC", 0.62, 0.0, 0.0, 1.15)


EP = dict(
    slug="cup", title="THE CUP IN THE WRONG BAG", ref="Genesis 44\u201345",
    verse=["\u201cLet thy servant abide", "instead of the lad\u2026 and let the lad", "go up with his brethren.\u201d"],
    verse_ref="GENESIS 44:33 (KJV)",
    vo=dict(
        text=("They found the silver cup. And it was in the wrong bag.\n"
              "Eleven brothers came to Egypt, to buy food. And they didn't know, that the big boss there was Joseph. The brother they'd sold, years ago.\n"
              "And Joseph told his helper, \"Put my silver cup in the bag of the youngest one.\"\n"
              "And on the way home... \"Stop! You took the cup!\" \"Never! Look in our bags!\" One bag. And the next one. And the last one...\n"
              "And there it was. In Benjamin's bag.\n"
              "\"He stays here, and works for me,\" said Joseph. \"And the rest of you can go home.\"\n"
              "Years ago, they did just that. They went home without their brother. What would they do now?\n"
              "And Judah stepped up. \"Please! Take me! I'll stay here. But let the boy go home to his dad.\"\n"
              "And Joseph couldn't hold it in any more. He cried so loud, that the whole palace heard it. \"I'm Joseph! I'm your brother!\"\n"
              "Would you have taken his place?"),
        beats=["They found the silver", "Eleven brothers came to", "And Joseph told his", "And on the way", "And there it was.", "\"He stays here, and", "Years ago, they did", "And Judah stepped up.", "And Joseph couldn't hold", "Would you have taken"],
        marks={"wrong": "in the wrong", "didnt": "And they didn't", "sold": "The brother they'd", "put": "\"Put my silver", "young": "of the youngest", "stop": "\"Stop!", "took": "You took", "never": "\"Never!", "one": "One bag", "next": "And the next", "last": "And the last", "benj": "In Benjamin's", "rest": "\"And the rest", "went": "They went home", "would": "What would", "please": "\"Please!", "take": "Take me", "boy": "But let the", "cried": "He cried", "loud": "that the whole", "iam": "\"I'm Joseph", "bro": "I'm your", "taken": "taken his"},
        hold=3.6),
    music=dict(sad="b4", resolve="m:iam"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b6-0.10", "dusk", 0.04), ("m:would-0.12", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("hall", "throne", "pa", "pb", "pyr", "pc")] + [("jos", "jud"), ("jos", "ben"), ("jud", "ben")],
    touch=[("jud", "ben"), ("jos", "jud"), ("jos", "ben"), ("b2", "b3")],
    set=dict(road=False, desert=True, hills=0, stones=1, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.2, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62, mat="sand")), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50, mat="sand")), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66, mat="sand"))]),
    cast=dict(
        jos=dict(preset="man4", robe=(0.94, 0.92, 0.86), skin=(0.62, 0.42, 0.27), cloth=(0.14, 0.34, 0.52), beard=False, brows=True, sash="gold", necklace="gold", s=0.0),
        jud=dict(preset="man4", robe=(0.60, 0.48, 0.30), brows=True, beard=True, s=0.0), ben=dict(preset="man4", robe=(0.34, 0.50, 0.62), hair=(0.20, 0.12, 0.07), beard=False, brows=True, h=0.74, s=0.0), b2=dict(preset="man3", robe=(0.52, 0.30, 0.20), brows=True, s=0.0), b3=dict(preset="man1", robe=(0.36, 0.42, 0.30), brows=True, s=0.0), b4=dict(preset="man2", robe=(0.46, 0.38, 0.52), beard=True, brows=True, s=0.0),
        help=dict(preset="man4", robe=(0.90, 0.86, 0.76), hair=(0.08, 0.06, 0.05), beard=False, brows=True, sash=(0.14, 0.34, 0.52), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", vis=0.0), pa=dict(kind="palm", vis=0.0), pb=dict(kind="palm", vis=0.0), pc=dict(kind="palm", vis=0.0), pyr=dict(kind="pyramid", vis=0.0),
        cup=dict(kind="silvercup", vis=0.0), sA=dict(kind="opensack", vis=0.0), sB=dict(kind="opensack", vis=0.0), sC=dict(kind="opensack", vis=0.0), ass=dict(kind="packass", vis=0.0), coatM=dict(kind="motley", vis=0.0), tab=dict(kind="plinth", vis=0.0),
        eleven=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.46, 6)), s=0.80, gap=0.46)), court2=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.80, gap=0.46)),
        tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.32, count=30, size=0.35)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # they found the silver cup, in the wrong bag
        *place("0", "road", "ben", things=("sC", "cup", "gleam")), *road("0"), *who("0", "ben", 0.34, 0.50, -0.25, arms=(-0.6, 0.3)), *thing("0", "sC", -0.20, -0.10, 0.0, 1.35), *thing("0", "cup", -0.20, -0.10, 0.0, 1.1, 0.22), ("0.35", "cup", dict(z=0.40), 0.5), *thing("0", "gleam", -0.20, -0.10, 0.0, 0.02, 0.55), ("0.6", "gleam", dict(s=0.9), 0.4), ("0.7", "ben", dict(arms=(-2.3, 0.55), sad=0.8, lean=0.08), 0.25), ("m:wrong-0.1", "ben", dict(arms=(-1.3, 0.8)), 0.3), *shake("m:wrong+0.2", "ben", 5, 0.24, 0.13),
        # eleven brothers came to Egypt
        *place("b1-0.10", "egypt", things=("eleven", "ass")), *thing("b1-0.10", "pyr", 0.75, 3.9, 0.0, 1.0), *thing("b1-0.10", "pc", -1.10, 2.1, 0.3, 1.2), *thing("b1-0.10", "eleven", -0.25, 0.35), ("b1-0.10", "eleven", dict(look=0.25), 0.04), ("b1+0.0", "eleven", dict(x=0.10), 3.6), *thing("b1-0.10", "ass", 0.55, -0.45, PI2 - 0.7, 0.0),
        *place("m:didnt-0.12", "palace", "jos"), *palace("m:didnt-0.12"), *king("m:didnt-0.12"), ("m:didnt-0.05", "throne", dict(vis=1.0), 0.04), ("m:didnt+1.0", "jos", dict(armR=(-2.0, 0.35)), 0.4), ("m:didnt+2.6", "jos", dict(armR=(-0.95, 0.12)), 0.4),
        *place("m:sold-0.12", "palace", "jos", things=("coatM",)), *palace("m:sold-0.12", False), *jos("m:sold-0.12", 0.0, 0.10, 0.35, sad=0.7, armR=(-1.75, -0.45)), ("m:sold-0.12", "coatM", dict(vis=0.0), 0.04), ("m:sold+0.8", "jos", dict(head=(0.22, 0, 0.2)), 0.5), ("m:sold+1.7", "jos", dict(eyes=0.7), 0.3),
        # put my silver cup in the bag of the youngest one
        *place("b2-0.10", "palace", "jos", "help", things=("cup",)), *palace("b2-0.10", False), *jos("b2-0.10", -0.44, 0.10, PI2 - 0.45, armR=(-1.35, 0.10)), *who("b2-0.10", "help", 0.44, 0.10, -PI2 + 0.45), *thing("b2-0.10", "cup", 0.0, 0.0, 0.0, 0.85, 0.80, hold="jos.robe"), ("b2-0.08", "cup", dict(hold="jos.R", x=0.0, y=-0.05, z=-0.06), 0.04), ("m:put-0.1", "jos", dict(armR=(-1.45, 0.35), lean=-0.08), 0.3), *nod("m:put+0.2", "help", 3),
        *place("m:young-1.15", "palace", "help", things=("sC", "cup")), *palace("m:young-1.15", False), *who("m:young-1.15", "help", 0.0, 0.46, 0.0, arms=(-1.42, -0.22), head=(0.25, 0, 0), lean=-0.10), *thing("m:young-1.15", "sC", 0.0, 0.0, 0.0, 1.45), *thing("m:young-1.15", "cup", 0.0, 0.03, 0.0, 1.1, 0.60, hold=None), ("m:young-0.80", "help", dict(arms=(-0.95, -0.22), lean=-0.22), 0.5), ("m:young-0.80", "cup", dict(z=0.40), 0.5), ("m:young-0.28", "cup", dict(z=0.24, y=0.0), 0.2), ("m:young-0.28", "help", dict(arms=(-0.95, 0.10)), 0.2), ("m:young+0.3", "help", dict(armL=(-1.9, -0.45), head=(0.0, 0, 0)), 0.3), *shake("m:young+0.3", "help", 2, 0.3, 0.2),
        # on the way home
        *place("b3-0.10", "road", "jud", "ben", "b2", things=("ass",)), *road("b3-0.10"), *thing("b3-0.10", "ass", 0.42, 0.95, PI2 - 0.35, 0.92), *who("b3-0.10", "jud", -0.20, 0.0, PI2 - 0.4, walk=1.0), *who("b3-0.10", "ben", 0.50, -0.10, PI2 - 0.4, walk=1.0, joy=0.6), *who("b3-0.10", "b2", -0.82, 0.30, PI2 - 0.4, walk=1.0), ("b3+0.0", "pa", dict(x=-1.8), 1.9), ("b3+0.0", "pb", dict(x=0.75), 1.9),
        *place("m:stop-0.12", "road", "jud", "ben", "help"), *road("m:stop-0.12"), *who("m:stop-0.12", "help", -1.35, 0.10, PI2 - 0.4, armR=(-2.6, 0.2)), *run("m:stop-0.08", "help", -1.35, 0.10, -0.62, 0.10, 0.6, 0.05, 0.16), *who("m:stop-0.12", "jud", 0.10, 0.15, -PI2 + 0.45), *who("m:stop-0.12", "ben", 0.74, 0.0, -PI2 + 0.45), ("m:took-0.05", "help", dict(armR=(-0.5, 0.2), armL=(-1.55, 0.05), lean=-0.08), 0.25), ("m:never-0.05", "jud", dict(arms=(-1.3, 0.7), sad=-0.5), 0.25), *shake("m:never+0.0", "jud", 5, 0.26, 0.13), *shake("m:never+0.1", "ben", 5, 0.26, 0.13), ("m:never+1.4", "jud", dict(armL=(-0.9, 0.9)), 0.3),
        # one bag, and the next one, and the last one
        *place("m:one-0.12", "road", "help", "b2", "jud", "ben", things=("sA", "sB", "sC")), *road("m:one-0.12"), *three("m:one-0.12"), *who("m:one-0.12", "b2", -0.70, 0.95, 0.0, s=0.86), *who("m:one-0.12", "jud", 0.0, 1.00, 0.0, s=0.86), *who("m:one-0.12", "ben", 0.66, 0.90, 0.0, s=0.92), *who("m:one-0.12", "help", -0.95, -0.38, PI2 + 0.35, s=0.0), ("m:one+0.1", "sA", dict(rz=0.35), 0.15), ("m:one+0.3", "sA", dict(rz=-0.25), 0.18), ("m:one+0.55", "sA", dict(rz=0.0), 0.15), *shake("m:one+0.5", "b2", 4, 0.24, 0.13), ("m:next+0.0", "sB", dict(rz=0.35), 0.15), ("m:next+0.2", "sB", dict(rz=-0.25), 0.18), ("m:next+0.45", "sB", dict(rz=0.0), 0.15), *shake("m:next+0.4", "jud", 4, 0.24, 0.13), ("m:last+0.2", "ben", dict(head=(0.25, 0, 0)), 0.3), ("m:last+0.5", "sC", dict(rz=0.25), 0.2), ("m:last+0.8", "sC", dict(rz=0.0), 0.2), ("m:last+0.3", "jud", dict(head=(0.15, 0, 0.6)), 0.3), ("m:last+0.4", "b2", dict(head=(0.15, 0, 0.7)), 0.3),
        # and there it was
        *place("b4-0.10", "road", "ben", things=("sC", "cup", "gleam")), *road("b4-0.10"), *who("b4-0.10", "ben", 0.34, 0.50, -0.25, head=(0.25, 0, 0)), *thing("b4-0.10", "sC", -0.20, -0.10, 0.0, 1.35), *thing("b4-0.10", "cup", -0.20, -0.10, 0.0, 1.1, 0.22, hold=None), ("b4+0.2", "cup", dict(z=0.40, rz=0.8), 0.6), *thing("b4-0.10", "gleam", -0.20, -0.10, 0.0, 0.02, 0.62), ("b4+0.4", "gleam", dict(s=0.9), 0.4), ("b4+0.5", "ben", dict(arms=(-2.3, 0.55), sad=1.0, lean=0.08, head=(0, 0, 0)), 0.25), ("m:benj-0.05", "ben", dict(arms=(-1.75, -0.45)), 0.3), *shake("m:benj+0.2", "ben", 6, 0.22, 0.13),
        # he stays here; the rest of you can go home
        *place("b5-0.10", "palace", "jos", "ben", "jud", "b3"), *palace("b5-0.10"), *king("b5-0.10", sad=-0.4), *who("b5-0.10", "ben", 0.56, -0.05, PI - 0.5, kneel=0.75), *who("b5-0.10", "jud", -0.10, -0.35, PI, kneel=0.75), *who("b5-0.10", "b3", -0.74, -0.05, PI + 0.4, kneel=0.75), ("b5+0.1", "jos", dict(armL=(-1.5, 0.25), head=(0.1, 0, 0.35)), 0.3), ("m:rest-0.05", "jos", dict(armL=(-0.95, 0.12), armR=(-1.5, 0.9), head=(0.05, 0, -0.35)), 0.4),
        # years ago, they did just that
        *place("b6-0.10", "road", "jud", "b2", "b3", things=("coatM",)), *road("b6-0.10"), *who("b6-0.10", "b2", -0.55, 0.35, PI - 0.5, walk=1.0, head=(0.2, 0, 0)), *who("b6-0.10", "jud", 0.05, 0.15, PI - 0.5, walk=1.0, head=(0.2, 0, 0)), *who("b6-0.10", "b3", 0.62, 0.35, PI - 0.5, walk=1.0, head=(0.2, 0, 0)), ("b6-0.05", "coatM", dict(vis=0.0), 0.04), *[("b6+0.0", k, dict(x=x, y=2.6), 5.2) for k, x in (("b2", -0.36), ("jud", 0.30), ("b3", 0.96))],
        *place("m:would-0.12", "palace", "jud", "b2", "b3", "b4"), *palace("m:would-0.12", False), *who("m:would-0.12", "b2", -0.66, 0.25, 0.4, sad=0.6), *who("m:would-0.12", "b3", 0.0, 0.35, 0.0, sad=0.6), *who("m:would-0.12", "b4", 0.66, 0.25, -0.4, sad=0.6), ("m:would-0.12", "jud", dict(s=0.0), 0.04), ("m:would+0.3", "b2", dict(head=(0, 0, 0.5)), 0.25), ("m:would+0.4", "b4", dict(head=(0, 0, -0.5)), 0.25), ("m:would+0.7", "b3", dict(arms=(-1.1, 0.8)), 0.3),
        # Judah stepped up
        *place("b7-0.10", "palace", "jud", "b2", "b4"), *palace("b7-0.10", False), *who("b7-0.10", "b2", -0.66, 0.65, 0.2, sad=0.6, s=0.88), *who("b7-0.10", "b4", 0.66, 0.65, -0.2, sad=0.6, s=0.88), *who("b7-0.10", "jud", 0.0, 0.75, 0.0), *run("b7+0.2", "jud", 0.0, 0.75, 0.0, -0.10, 0.9, 0.05, 0.22),
        *place("m:please-0.12", "palace", "jos", "jud", "ben"), *palace("m:please-0.12"), *king("m:please-0.12"), *who("m:please-0.12", "jud", -0.20, -0.20, PI - 0.25, arms="pray", sad=0.6), *who("m:please-0.12", "ben", 0.62, -0.05, PI - 0.5, kneel=0.75, sad=0.6), ("m:please+0.1", "jud", dict(kneel=0.85), 0.4), ("m:please+0.3", "jos", dict(lean=-0.08, head=(0.15, 0, -0.1)), 0.3),
        *place("m:take-0.12", "palace", "jud", "ben"), *palace("m:take-0.12", False), *who("m:take-0.12", "jud", -0.24, 0.0, 0.05, kneel=0.30, sad=0.5, armR=(-1.75, -0.45)), *who("m:take-0.12", "ben", 0.48, 0.35, -0.2, sad=0.6), ("m:boy-0.1", "jud", dict(armR=(-0.7, 0.2), armL=(-1.2, 1.1), face=0.35), 0.4), ("m:boy+1.0", "jud", dict(arms="pray", face=0.05), 0.4),
        # Joseph couldn't hold it in
        *place("b8-0.10", "palace", "jos"), *palace("b8-0.10", False), *jos("b8-0.10", 0.0, 0.10, 0.0, sad=0.8, arms=(-0.6, 0.1)), ("b8+0.5", "jos", dict(armL=(-2.1, -0.52), armR=(-2.1, -0.52), head=(0.22, 0, 0)), 0.4), *[(f"b8+{0.7 + 0.2 * i:.2f}", "jos", dict(lean=-0.12 if i % 2 else -0.05), 0.18) for i in range(9)],
        *place("m:cried-0.12", "palace", "jos", things=("tL", "tR")), *palace("m:cried-0.12", False), *jos("m:cried-0.12", 0.0, 0.0, 0.0, sad=1.0, arms=(-1.0, 0.6), head=(-0.15, 0, 0)), *[(f"m:cried+{0.1 + 0.2 * i:.2f}", "jos", dict(head=(-0.22 if i % 2 else -0.10, 0, 0)), 0.18) for i in range(8)],
        *place("m:loud-0.12", "palace", "help", things=("court2",)), *palace("m:loud-0.12", False), *thing("m:loud-0.12", "court2", 0.0, 0.55), ("m:loud-0.12", "court2", dict(look=0.0), 0.04), *who("m:loud-0.12", "help", 0.0, -0.05, 0.0), ("m:loud+0.4", "help", dict(arms=(-0.6, 0.85), head=(0, 0, 0.6)), 0.2), ("m:loud+1.1", "help", dict(head=(0, 0, -0.6)), 0.3),
        *place("m:iam-0.12", "palace", "jos", "jud", "ben"), *palace("m:iam-0.12", False), *jos("m:iam-0.12", 0.0, 0.35, 0.0, joy=0.6, arms=(-1.2, 1.0), sad=0.2), *who("m:iam-0.12", "jud", -0.72, -0.15, PI2 + 0.5), *who("m:iam-0.12", "ben", 0.72, -0.15, -PI2 - 0.5), ("m:iam+0.3", "jud", dict(arms=(-2.2, 0.5), lean=0.10), 0.25), ("m:bro-0.1", "jud", dict(x=-0.42, y=0.10, arms=(-1.45, 0.15), lean=-0.08, face=PI2 + 0.3), 0.5), ("m:bro-0.1", "ben", dict(x=0.42, y=0.10, arms=(-1.65, 0.15), lean=-0.08, face=-PI2 - 0.3), 0.5), ("m:bro+0.1", "jos", dict(arms=(-1.35, 0.35), joy=1.0, head=(0.12, 0, 0)), 0.4),
        # would you have taken his place?
        *place("b9-0.10", "road", "pip", things=("cup", "tab")), *road("b9-0.10"), *thing("b9-0.10", "tab", 0.52, -0.15, 0.0, 0.62), *thing("b9-0.10", "cup", 0.52, -0.15, 0.0, 1.35, 0.14, hold=None), *pip("b9-0.10", -0.20, -0.42, PI2 - 0.4, s=0.76, head=(0.05, 0, 0)), ("b9+0.8", "pip", dict(face=0.05, head=(0, 0, 0)), 0.4), *nod("m:taken-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.66), -90, 8, 3.4, 45, 0.10),
        ("m:didnt-0.12", (0.0, 0.5, 0.96), -90, 5, 5.0, 45, 0.06),
        ("m:sold-0.12", (0.0, 0.6, 1.06), -90, 4, 4.0, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.98), -90, 3, 2.9, 45, 0.08),
        ("m:young-1.15", (0.0, 0.0, 0.94), -90, 5, 4.4, 45, 0.05),
        ("b3-0.10", (0.0, 0.2, 0.66), -90, 8, 3.4, 45, 0.08),
        ("m:stop-0.12", (0.0, 0.2, 0.94), -90, 5, 4.8, 45, 0.05),
        ("m:one-0.12", (0.0, 0.0, 0.94), -90, 5, 4.7, 45, 0.05),
        ("b4-0.10", (0.0, 0.3, 0.78), -90, 9, 4.7, 45, 0.06),
        ("b5-0.10", (0.0, 0.1, 0.68), -90, 7, 3.4, 45, 0.08),
        ("b6-0.10", (0.0, 0.4, 0.96), -90, 8, 5.0, 45, 0.05),
        ("m:would-0.12", (0.05, 0.6, 0.90), -90, 6, 4.6, 45, 0.04),
        ("b7-0.10", (0.0, 0.1, 0.96), -90, 4, 4.5, 45, 0.05),
        ("m:please-0.12", (0.0, 0.1, 0.96), -90, 4, 4.4, 45, 0.06),
        ("m:take-0.12", (0.05, 0.4, 0.98), -90, 7, 4.8, 45, 0.05),
        ("b8-0.10", (0.10, 0.0, 0.90), -90, 4, 3.9, 45, 0.06),
        ("m:cried-0.12", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.08),
        ("m:loud-0.12", (0.0, 0.0, 1.02), -90, 2, 2.6, 45, 0.08),
        ("m:iam-0.12", (0.0, 0.3, 0.96), -90, 6, 4.6, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 0.94), -90, 5, 4.9, 45, 0.08),
        (None, (0.10, 0.0, 0.56), -90, 8, 3.6, 45, 0.08),
    ],
    sfx=[("0.35", "clink.wav", 0.07), ("m:young-0.05", "clink.wav", 0.06), ("m:one+0.1", "zip-up.wav", 0.04), ("m:next+0.0", "zip-up.wav", 0.04), ("m:last+0.5", "zip-up.wav", 0.04), ("b4+0.2", "clink.wav", 0.09), ("m:iam-0.05", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

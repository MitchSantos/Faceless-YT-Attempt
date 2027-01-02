"""Little Lamb Stories EP118: nobody invited her (Luke 7:36-50). Family-friendly: tears, perfume and two debts."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("house1",), out=())
WHO = ("jesus", "wom", "sim", "g1", "g2", "o1", "o2", "len", "pip")
THINGS = ("table", "loafA", "gobA", "doorA", "roomL", "jar", "jarO", "fJ", "tL", "tR", "pile5", "pile1", "purA", "gleam", "bowlW", "stl", "shine", "drp1", "drp2")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P, T, M = st.P, st.T, st.P.stage_matrix()
    c = st.state["fJ"]
    if c["vis"] > 0.5:
        P.foot_pose(st.A["fJ"]["root"], c["look"], c["sad"])
    for n, sd in (("tL", -1), ("tR", 1)):
        P.tear_pose(st, t, n, "wom", sd, (T("m:stood") if t < T("b7") else T("m:washed")) - 0.4 + (0.6 if sd > 0 else 0.0))


def room(t, lit=0.8):
    return thing(t, "house1", 0.0, 0.80) + [(t, "roomL", dict(vis=1.0, x=-0.60, y=-1.2, z=1.55, lit=lit), 0.04)]


def dinner(t):
    """The table with bread and cups."""
    return thing(t, "table", 0.0, 0.10) + thing(t, "loafA", -0.24, -0.05, 0.4, 0.85, 0.48) + thing(t, "gobA", 0.49, -0.04, 0.0, 0.8, 0.482)


def jesus(t, x, y, face, **ch):
    return who(t, "jesus", x, y, face, **ch)


def wom(t, x, y, face, **ch):
    return who(t, "wom", x, y, face, **ch)


def sim(t, x, y, face, **ch):
    return who(t, "sim", x, y, face, **ch)


def feet(t, look=0.0, sad=0.0):
    """He sits, his feet peep out from under the robe; she kneels beside them."""
    return room(t, 0.6) + jesus(t, -0.26, 0.24, 0.12, kneel=0.45, head=(0.22, 0, 0.35), arms=(-0.8, 0.0)) + thing(t, "fJ", -0.25, 0.06, 0.12, 1.15, 0.0) + [(t, "fJ", dict(look=look, sad=sad), 0.04)]


EP = dict(
    slug="perfume", title="NOBODY INVITED HER", ref="Luke 7",
    verse=["\u201cHer sins, which are many, are forgiven;", "for she loved much\u2026\u201d"],
    verse_ref="LUKE 7:47 (KJV)",
    vo=dict(
        text=("Nobody invited her. But she came in anyway.\n"
              "Jesus was eating at the house of an important man, called Simon. And a woman came in, with a little jar of perfume. And everybody knew the bad things she'd done.\n"
              "And she stood behind Jesus. And she cried so much, that his feet got wet. And she dried them, with her hair.\n"
              "And she put the perfume on his feet. And Simon thought... if he knew who she was, he wouldn't let her touch him.\n"
              "He only thought it. But Jesus answered him.\n"
              "\"Simon,\" he said, \"two men owed money. One owed five hundred coins. The other one owed fifty. And nobody could pay. So they didn't have to. Which one will love him more?\"\n"
              "\"The one who owed more... I guess.\" \"That's right.\"\n"
              "\"I came to your house, and you gave me no water for my feet. She washed them with her tears.\"\n"
              "And he said to her, \"Your sins are forgiven. Go in peace.\"\n"
              "Are you more like Simon? Or more like her?"),
        beats=["Nobody invited her. But", "Jesus was eating at", "And she stood behind", "And she put the", "He only thought it.", "\"Simon,\" he said, \"two", "\"The one who owed", "\"I came to your", "And he said to", "Are you more like"],
        marks={"but": "But she came", "simon": "called Simon", "woman": "And a woman", "jar": "with a little", "knew": "And everybody", "stood": "And she stood", "cried": "And she cried", "wet": "that his feet", "dried": "And she dried", "perf": "And she put", "thought": "And Simon thought", "if": "if he knew", "only": "He only", "answered": "But Jesus", "two": "two men", "five": "One owed", "fifty": "The other", "pay": "And nobody", "didnt": "So they didn't", "which": "Which one", "guess": "I guess", "right": "\"That's right", "came": "\"I came", "water": "you gave me", "washed": "She washed", "said": "And he said", "forgiven": "\"Your sins", "peace": "Go in", "simon2": "Are you more", "her": "Or more"},
        hold=3.6),
    music=dict(sad="m:knew", resolve="b8"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:five+0.3", "m:fifty-0.10", "500"), ("m:fifty+0.3", "m:pay-0.25", "50")],
    clip_ok=[(n, "*") for n in THINGS + ("house1",)] + [("jesus", "wom")],
    touch=[("jesus", "wom"), ("g1", "g2"), ("sim", "g1"), ("sim", "g2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), wom=dict(preset="woman2", robe=(0.46, 0.36, 0.56), cloth=(0.72, 0.62, 0.74), brows=True, s=0.0), sim=dict(preset="elder", robe=(0.24, 0.30, 0.46), cloth=(0.92, 0.90, 0.84), beard_col=(0.44, 0.40, 0.37), sash="gold", brows=True, s=0.0),
        g1=dict(preset="man1", robe=(0.56, 0.42, 0.28), brows=True, s=0.0), g2=dict(preset="man3", robe=(0.38, 0.46, 0.36), brows=True, s=0.0), o1=dict(preset="man4", robe=(0.34, 0.48, 0.54), hair=(0.16, 0.10, 0.06), beard=True, brows=True, s=0.0), o2=dict(preset="man4", robe=(0.44, 0.52, 0.32), hair=(0.46, 0.24, 0.12), beard=False, brows=True, s=0.0), len=dict(preset="rich", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        house1=dict(kind="openhouse", vis=0.0, args=dict(w=3.7, d=2.2, h=1.90, hole=False)), table=dict(kind="feast", vis=0.0, args=dict(L=1.7, w=0.44, h=0.42)), loafA=dict(kind="loaf", vis=0.0), gobA=dict(kind="goblet", vis=0.0), doorA=dict(kind="boltdoor", vis=0.0),
        roomL=dict(kind="glow", vis=0.0, args=dict(power=30.0, r=0.01, count=0)), jar=dict(kind="alabaster", vis=0.0, args=dict(col=(0.72, 0.40, 0.16))), jarO=dict(kind="alabaster", vis=0.0, args=dict(col=(0.72, 0.40, 0.16))), fJ=dict(kind="footpair", vis=0.0), tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), stl=dict(kind="stool", vis=0.0), bowlW=dict(kind="washbowl", vis=0.0),
        pile5=dict(kind="coinstacks", vis=0.0, args=dict(stacks=10, per=14)), pile1=dict(kind="coinstacks", vis=0.0, args=dict(stacks=1, per=14)), purA=dict(kind="purse", vis=0.0), drp1=dict(kind="mustardseed", vis=0.0, args=dict(r=0.022)), drp2=dict(kind="mustardseed", vis=0.0, args=dict(r=0.022)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=8.0, r=0.42, count=50, size=0.35)), shine=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.55, count=44, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # nobody invited her, but she came in anyway
        *place("0", "room", "wom", "g1", "g2", things=("jar",)), *room("0"), *who("0", "g1", -0.72, 0.30, PI2 - 0.6, s=0.90), *who("0", "g2", 0.72, 0.30, -PI2 + 0.6, s=0.90), *wom("0", 0.0, 0.95, 0.0, arms=(-1.15, -0.20), sad=0.4, head=(0.15, 0, 0)), *held("0", "jar", "wom.robe", 0.0, -0.385, 0.625, 0.9), ("m:but-0.1", "wom", dict(y=-0.10), 1.6), *[(f"m:but+{0.3 + 0.1 * j:.2f}", k, dict(head=(0, 0, a)), 0.3) for j, (k, a) in enumerate((("g1", 0.2), ("g2", -0.2)))],
        # Jesus was eating at Simon's house
        *place("b1-0.10", "room", "jesus", "sim", "g1", things=("table", "loafA", "gobA")), *room("b1-0.10"), *dinner("b1-0.10"), *jesus("b1-0.10", 0.0, 0.52, 0.0, kneel=0.60, joy=0.4, arms=(-1.0, 0.0)), *sim("b1-0.10", 0.76, 0.56, -0.35, kneel=0.60, arms=(-1.0, 0.0)), *who("b1-0.10", "g1", -0.76, 0.56, 0.35, kneel=0.60, arms=(-1.0, 0.0)), ("m:simon-0.1", "sim", dict(armL=(-1.70, -0.45), joy=0.6, face=0.0), 0.35), *nod("m:simon+0.2", "sim", 2),
        *place("m:woman-0.12", "room", "wom", things=("jar",)), *room("m:woman-0.12"), *wom("m:woman-0.12", 0.0, 0.45, 0.0, arms=(-1.15, -0.20), sad=0.3), *held("m:woman-0.12", "jar", "wom.robe", 0.0, -0.385, 0.625, 0.9), ("m:woman+0.0", "wom", dict(y=0.0), 1.4), ("m:jar-0.05", "jar", dict(s=1.10), 0.2), ("m:jar+0.3", "jar", dict(s=0.94), 0.25),
        *place("m:knew-0.12", "room", "g1", "g2"), *room("m:knew-0.12"), *who("m:knew-0.12", "g1", -0.36, 0.0, PI2 - 0.6, sad=-0.5, armL=(-1.95, -0.25)), *who("m:knew-0.12", "g2", 0.40, 0.05, -PI2 + 0.6, sad=-0.4), *nod("m:knew+0.3", "g2", 3), ("m:knew+1.3", "g2", dict(armR=(-1.4, 0.5)), 0.3),
        # she stood behind Jesus, and she cried
        *place("b2-0.10", "room", "jesus", "wom", things=("table", "loafA", "gobA", "jar")), *room("b2-0.10"), *thing("b2-0.10", "table", -0.35, -0.10), *thing("b2-0.10", "loafA", -0.59, -0.25, 0.4, 0.85, 0.48), *thing("b2-0.10", "gobA", 0.14, -0.24, 0.0, 0.8, 0.482), *jesus("b2-0.10", -0.36, 0.34, -0.10, kneel=0.60, arms=(-1.0, 0.0)), *wom("b2-0.10", 0.40, 0.72, -0.25, arms=(-1.15, -0.20), sad=0.9, head=(0.18, 0, 0)), *held("b2-0.10", "jar", "wom.robe", 0.0, -0.385, 0.625, 0.9),
        *place("m:cried-0.12", "room", "wom", things=("tL", "tR")), *room("m:cried-0.12"), *wom("m:cried-0.12", 0.0, 0.0, 0.0, sad=1.0, head=(0.18, 0, 0), arms=(-0.8, -0.1)), *[(f"m:cried+{0.1 + 0.22 * i:.2f}", "wom", dict(lean=-0.10 if i % 2 else -0.04), 0.2) for i in range(5)],
        *place("m:wet-0.12", "room", "jesus", "wom", things=("fJ", "drp1", "drp2")), *feet("m:wet-0.12"), ("m:wet-0.12", "drp1", dict(s=0.0), 0.04), ("m:wet-0.12", "drp2", dict(s=0.0), 0.04), *wom("m:wet-0.12", 0.40, -0.12, -PI2 + 0.35, kneel=0.92, sad=0.9, lean=-0.30, head=(0.35, 0, 0), arms=(-0.6, 0.1)), *[k for i in range(4) for k in ((f"m:wet+{0.02 + 0.36 * i:.2f}", "drp1" if i % 2 else "drp2", dict(vis=1.0, x=0.13 if i % 2 else 0.16, y=-0.22, z=0.42, s=0.9), 0.03), (f"m:wet+{0.06 + 0.36 * i:.2f}", "drp1" if i % 2 else "drp2", dict(x=-0.05 if i % 2 else 0.02, y=-0.18, z=0.08), 0.24), (f"m:wet+{0.31 + 0.36 * i:.2f}", "drp1" if i % 2 else "drp2", dict(s=0.0), 0.04))], ("m:wet+0.4", "fJ", dict(look=0.7), 0.9), ("m:wet+0.7", "fJ", dict(sad=0.7), 0.9),
        ("m:dried-0.1", "wom", dict(lean=-0.55, head=(0.42, 0, 0), arms=(-1.0, 0.0)), 0.4), *[(f"m:dried+{0.35 + 0.3 * i:.2f}", "wom", dict(head=(0.42, 0.10 if i % 2 else -0.10, 0.16 if i % 2 else -0.16)), 0.28) for i in range(6)], ("m:dried+0.3", "fJ", dict(look=1.0, sad=1.0), 1.4),
        # perfume on his feet
        *place("b3-0.10", "room", "jesus", "wom", things=("fJ", "jarO", "gleam")), *feet("b3-0.10", 1.0, 1.0), *wom("b3-0.10", 0.46, -0.12, -PI2 + 0.35, kneel=0.92, joy=0.3, lean=-0.18, head=(0.28, 0, 0), armL=(-1.15, -0.05), armR=(-1.65, -0.38)), *held("b3-0.10", "jarO", "wom.R", -0.05, -0.02, -0.05, 0.85), ("b3+0.1", "jarO", dict(ry=-1.9, z=0.03, x=-0.02), 0.5), *thing("b3-0.10", "gleam", -0.18, -0.20, 0.0, 0.02, 0.16), ("b3+0.4", "gleam", dict(s=0.9), 0.5),
        *place("m:thought-0.12", "room", "sim"), *room("m:thought-0.12"), *sim("m:thought-0.12", 0.0, 0.0, 0.15, sad=-0.6, armR=(-1.95, -0.42)), ("m:if+0.0", "sim", dict(head=(0, 0.12, 0.45)), 0.4), *shake("m:if+1.4", "sim", 5, 0.20, 0.16),
        # he only thought it, but Jesus answered him
        *place("b4-0.10", "room", "sim", "jesus"), *room("b4-0.10"), *sim("b4-0.10", 0.46, 0.05, 0.25, sad=-0.5, armR=(-1.95, -0.42)), *jesus("b4-0.10", -0.46, 0.0, 0.10), ("m:answered-0.05", "jesus", dict(face=PI2 - 0.45, armL=(-1.2, 0.5)), 0.35), ("m:answered+0.3", "sim", dict(armR=(-0.6, 0.3), sad=0.4, face=-PI2 + 0.5, eyes=0.0, lean=0.12), 0.18),
        # two men owed money
        *place("b5-0.10", "room", "jesus"), *room("b5-0.10"), *jesus("b5-0.10", 0.0, 0.0, 0.35, armL=(-1.4, 0.5)),
        *place("m:two-0.12", "room", "o1", "o2", "len"), *room("m:two-0.12"), *who("m:two-0.12", "o1", -0.72, 0.10, 0.35, sad=0.5), *who("m:two-0.12", "o2", 0.72, 0.10, -0.35, sad=0.5), *who("m:two-0.12", "len", 0.0, 0.62, 0.0, arms="hips"),
        *place("m:five-0.12", "room", "o1", things=("pile5",)), *room("m:five-0.12"), *who("m:five-0.12", "o1", 0.0, 0.42, 0.0, sad=1.0, arms=(-2.2, -0.40)), *thing("m:five-0.12", "pile5", 0.0, -0.36, 0.0, 0.05), ("m:five+0.0", "pile5", dict(s=1.25), 0.35),
        *place("m:fifty-0.12", "room", "o2", things=("pile1",)), *room("m:fifty-0.12"), *who("m:fifty-0.12", "o2", 0.0, 0.42, 0.0, sad=0.6, arms=(-0.8, 0.6)), *thing("m:fifty-0.12", "pile1", 0.0, -0.20, 0.0, 0.05), ("m:fifty+0.0", "pile1", dict(s=1.25), 0.3),
        *place("m:pay-0.12", "room", "o1", "o2", "len"), *room("m:pay-0.12"), *who("m:pay-0.12", "o1", -0.72, 0.10, 0.35, sad=0.9, arms=(-0.9, 0.8)), *who("m:pay-0.12", "o2", 0.72, 0.10, -0.35, sad=0.9, arms=(-0.9, 0.8)), *who("m:pay-0.12", "len", 0.0, 0.62, 0.0), ("m:didnt-0.1", "len", dict(arms=(-1.2, 0.8), joy=0.8), 0.3), *shake("m:didnt+0.1", "len", 3, 0.24, 0.14), ("m:didnt+0.4", "o1", dict(arms=(-2.6, 0.3), sad=0.0, joy=1.0), 0.25), ("m:didnt+0.5", "o2", dict(arms=(-2.4, 0.4), sad=0.0, joy=1.0), 0.25), *hop("m:didnt+0.5", "o1", 3, 0.09, 0.14),
        *place("m:which-0.12", "room", "o1", "o2", things=("pile5", "pile1")), *room("m:which-0.12"), *who("m:which-0.12", "o1", -0.50, 0.42, 0.1, joy=0.7), *who("m:which-0.12", "o2", 0.55, 0.42, -0.1, joy=0.7), *thing("m:which-0.12", "pile5", -0.46, -0.32, 0.0, 1.0), *thing("m:which-0.12", "pile1", 0.54, -0.18, 0.0, 1.0),
        # the one who owed more, I guess
        *place("b6-0.10", "room", "sim", "jesus"), *room("b6-0.10"), *sim("b6-0.10", 0.46, 0.05, -PI2 + 0.7, armR=(-1.95, -0.30)), *jesus("b6-0.10", -0.46, 0.0, PI2 - 0.45), ("m:guess-0.1", "sim", dict(arms=(-0.9, 0.7), head=(0.1, 0.16, 0)), 0.3), *nod("m:right+0.0", "jesus", 3), ("m:right+0.0", "jesus", dict(joy=0.7), 0.3),
        # you gave me no water for my feet
        *place("b7-0.10", "room", "jesus", "sim", things=("bowlW",)), *room("b7-0.10"), *jesus("b7-0.10", -0.42, 0.10, PI2 - 0.6, armL=(-1.4, 0.2)), *sim("b7-0.10", 0.52, 0.25, -PI2 + 0.6), *thing("b7-0.10", "bowlW", 0.06, -0.32, 0.0, 1.0), ("m:water-0.1", "sim", dict(head=(0.32, 0, 0), sad=0.7), 0.4), ("m:water+0.0", "jesus", dict(armL=(-1.0, 0.25)), 0.3),
        *place("m:washed-0.12", "room", "jesus", "wom", things=("fJ", "tL", "tR")), *feet("m:washed-0.12", 1.0, 1.0), *wom("m:washed-0.12", 0.40, -0.12, -PI2 + 0.75, kneel=0.92, sad=0.6, head=(0.18, 0, 0.2), arms=(-0.8, 0.0)),
        # your sins are forgiven, go in peace
        *place("b8-0.10", "room", "jesus", "wom", things=("shine",)), *room("b8-0.10"), *jesus("b8-0.10", -0.42, 0.0, PI2 - 0.45, joy=0.4), *wom("b8-0.10", 0.42, 0.0, -PI2 + 0.45, kneel=0.75, sad=0.4, head=(-0.12, 0, 0)), ("m:forgiven-0.3", "jesus", dict(armL=(-1.25, 0.05), head=(0.15, 0, 0)), 0.4), ("b8-0.10", "shine", dict(vis=0.0), 0.04), *thing("m:forgiven-0.1", "shine", 0.30, -0.15, 0.0, 0.02, 0.8), ("m:forgiven+0.1", "shine", dict(s=0.9), 0.5), ("m:forgiven+0.2", "wom", dict(kneel=0.0, sad=0.0, joy=0.9, head=(0, 0, 0)), 0.7),
        *place("m:peace-0.12", "room", "wom"), *room("m:peace-0.12"), *wom("m:peace-0.12", 0.0, 0.0, 0.0, joy=1.0, armR=(-1.70, -0.45)), ("m:peace+0.2", "wom", dict(head=(-0.10, 0.08, 0)), 0.5),
        # more like Simon, or more like her?
        *place("b9-0.10", "room", "pip", things=("jar",)), *room("b9-0.10"), *pip("b9-0.10", -0.20, -0.40, PI2 - 0.4, s=0.76), *thing("b9-0.10", "jar", 0.42, -0.45, 0.0, 1.1), ("b9+0.8", "pip", dict(face=0.0), 0.4), ("m:her-0.1", "pip", dict(head=(0, 0.14, 0.4)), 0.3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.98), -90, 5, 4.4, 45, 0.10),
        ("m:woman-0.12", (0.0, 0.3, 0.70), -90, 8, 4.9, 45, 0.05),
        ("m:knew-0.12", (0.0, 0.0, 0.92), -90, 4, 3.4, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.98), -90, 3, 3.1, 45, 0.06),
        ("m:cried-0.12", (0.0, 0.2, 0.86), -90, 5, 4.0, 45, 0.06),
        ("m:wet-0.12", (0.0, 0.0, 0.98), -90, 3, 2.6, 45, 0.06),
        ("b3-0.10", (0.06, 0.0, 0.46), -90, 10, 2.8, 45, 0.05),
        ("m:thought-0.12", (0.06, 0.0, 0.46), -90, 10, 2.7, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.08),
        ("b5-0.10", (0.0, 0.0, 0.96), -90, 4, 3.7, 45, 0.05),
        ("m:two-0.12", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.06),
        ("m:five-0.12", (0.0, 0.2, 0.92), -90, 5, 4.7, 45, 0.05),
        ("m:fifty-0.12", (0.0, 0.0, 0.84), -90, 6, 3.7, 45, 0.05),
        ("m:pay-0.12", (0.0, 0.0, 0.84), -90, 6, 3.7, 45, 0.05),
        ("m:which-0.12", (0.0, 0.2, 0.92), -90, 5, 4.7, 45, 0.05),
        ("b6-0.10", (0.0, 0.1, 0.84), -90, 6, 4.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 0.96), -90, 4, 3.7, 45, 0.05),
        ("m:washed-0.12", (0.0, 0.0, 0.88), -90, 5, 4.1, 45, 0.05),
        ("b8-0.10", (0.06, 0.0, 0.48), -90, 8, 2.8, 45, 0.05),
        ("m:peace-0.12", (0.0, 0.0, 0.92), -90, 4, 3.8, 45, 0.06),
        ("b9-0.10", (0.0, 0.0, 0.98), -90, 3, 2.9, 45, 0.08),
        (None, (0.06, -0.1, 0.60), -90, 8, 3.5, 45, 0.08),
    ],
    sfx=[("m:wet+0.3", "drip.wav", 0.07), ("m:wet+1.0", "drip.wav", 0.06), ("b3+0.4", "sparkle.wav", 0.06), ("m:five+0.0", "chains_fall.wav", 0.04), ("m:fifty+0.0", "clink.wav", 0.06), ("m:forgiven+0.1", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

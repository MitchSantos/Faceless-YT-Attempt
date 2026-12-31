"""Little Lamb Stories EP83: Rebekah and the ten thirsty camels (Genesis 24:10-21). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(well=("wl",), herd=("wl", "cA", "cB", "cC", "row", "tr"), far=(), home=("tent",), city=("h1", "h2"), out=())
WHO = ("reb", "serv", "abe", "isaac", "pip")
THINGS = ("jug", "jug2", "splA", "gleam", "pail1", "pail2", "pail3", "pail4", "pail5", "pail6", "qm")
place = places(SETS, WHO, THINGS)
CAM = {"cA": (-0.92, 1.05, 0.30), "cB": (0.0, 1.15, 0.0), "cC": (0.92, 1.05, -0.30)}


def machinery(st, t):
    P = st.P
    for n in CAM:
        c = st.state[n]
        if c["vis"] > 0.5:
            P.camelneck_pose(st.A[n]["root"], c["look"], 0.05 * math.sin(5.5 * t + c["x"] * 3) * c["look"])
    if st.state["row"]["vis"] > 0.5:
        P.camelrow_pose(st.A["row"]["root"], t)


def camels(t, drink=0.0, y=0.0, trough=True, row=True):
    q = [k for n, (x, yy, a) in CAM.items() for k in thing(t, n, x, yy + y, a, 0.92, look=drink)]
    return q + (thing(t, "row", 0.0, 2.55 + y) if row else [(t, "row", dict(vis=0.0), 0.04)]) + (thing(t, "tr", 0.0, 0.05 + y, 0.0, 1.35) if trough else [(t, "tr", dict(vis=0.0), 0.04)]) + [(t, "wl", dict(vis=0.0), 0.04)]


def reb(t, x, y, face, jug=True, **ch):
    return who(t, "reb", x, y, face, **{**dict(s=0.88), **ch}) + (held(t, "jug", "reb.L", 0.0, -0.03, 0.0, 0.95) if jug else [])


def trip(t, x0, x1, y, d, back=False):
    """One run with the jug."""
    return [(t, "reb", dict(face=(PI2 if x1 > x0 else -PI2) * 0.92, lean=-0.10), 0.10)] + run(t, "reb", x0, y, x1, y, d, 0.08, 0.12)


LEFT, WELL = (-0.80, 0.03), (0.33, 0.45)     # where she stands at the trough, and behind the well


def leg(t, a, b, d):
    """One run between the trough and the well."""
    return [(t, "reb", dict(face=PI2 * 0.98 if b[0] > a[0] else -PI2 * 0.92, lean=-0.10, head=(0, 0, 0)), 0.10)] + run(t, "reb", *a, *b, d, 0.08, 0.12)


def splash(t, x, y, z, s=0.40):
    return [(t, "splA", dict(x=x, y=y, z=z, s=0.1), 0.04), (f"{t}+0.05", "splA", dict(s=s), 0.13), (f"{t}+0.2", "splA", dict(s=0.0), 0.22)]


def dip(t, up):
    """She leans over the wall and lets the jug down into the well; `up` seconds later it comes out full."""
    return [(t, "reb", dict(face=0.66, lean=0.0, armL=(-1.75, -0.20)), 0.22), (f"{t}+0.24", "reb", dict(lie=-0.16, kneel=0.25, armL=(-1.58, -0.40), head=(0.15, 0, 0)), 0.22), (f"{t}+0.24", "jug", dict(x=0.05, y=-0.08, z=-0.14, rx=-0.45, rz=0.66), 0.22),
            *splash(f"{t}+0.42", 0.70, -0.06, 0.30), (f"{t}+{up:.2f}", "reb", dict(lie=0.0, kneel=0.0, armL=(-1.75, -0.20), head=(0, 0, 0)), 0.25), (f"{t}+{up:.2f}", "jug", dict(x=0.0, y=-0.03, z=0.0, rx=0.0, rz=0.0), 0.25), (f"{t}+{up + 0.27:.2f}", "reb", dict(armL="down"), 0.2)]


def tip(t, back):
    """At the trough: the jug tips and the water goes in."""
    return [(t, "reb", dict(face=PI - 0.35, lean=0.0, lie=-0.06, armL=(-1.45, 0.05)), 0.2), (f"{t}+0.12", "jug", dict(rx=-1.2), 0.22), *splash(f"{t}+0.28", -0.64, 0.63, 0.26, 0.25), (f"{t}+{back:.2f}", "jug", dict(rx=0.0), 0.15), (f"{t}+{back:.2f}", "reb", dict(armL="down", lie=0.0), 0.18)]


EP = dict(
    slug="camels", title="TEN THIRSTY CAMELS", ref="Genesis 24",
    verse=["\u201cI will draw water for thy camels also,", "until they have done drinking.\u201d"],
    verse_ref="GENESIS 24:19 (KJV)",
    vo=dict(
        text=("He asked her for a little water. And she watered his ten camels, too.\n"
              "Do you know how much a thirsty camel drinks? More than twenty gallons. And he had ten of them!\n"
              "Abraham's servant had a big job. He had to find a wife for Isaac. In a city, far away, where he didn't know anybody.\n"
              "So he stopped at the well, and he prayed. \"God, I'll ask a girl for a drink. And if she says, I'll water your camels, too... then I'll know she's the one.\"\n"
              "And he wasn't even done praying, and there she came. Rebekah.\n"
              "\"Can I have a little water?\" \"Drink,\" she said. And then she looked at the camels. \"I'll get some for them, too. Until they're full.\"\n"
              "And she ran! Down to the well, and back up. And down, and back up. Over, and over, and over.\n"
              "And the servant just stood there, and watched her. He didn't say a word.\n"
              "She didn't know it was a test. She was just kind.\n"
              "What do you do, when you think nobody's looking?"),
        beats=["He asked her for", "Do you know how", "Abraham's servant had a", "So he stopped at", "And he wasn't even", "\"Can I have a", "And she ran! Down", "And the servant just", "She didn't know it", "What do you do,"],
        marks={"she": "And she watered", "more": "More than twenty", "ten": "And he had ten", "wife": "He had to find", "city": "In a city", "know": "where he didn't", "prayed": "and he prayed", "ask": "I'll ask a girl", "if": "And if she says", "water": "I'll water your", "one": "she's the one", "there": "and there she", "reb": "Rebekah", "can": "Can I have", "drink": "\"Drink,\"", "looked": "And then she looked", "get": "I'll get some", "full": "Until they're full", "ran": "And she ran", "down": "Down to the well", "back": "and back up", "down2": "And down, and", "over": "Over, and over", "watched": "and watched her", "word": "He didn't say", "test": "it was a test", "kind": "She was just kind", "nobody": "nobody's looking"},
        hold=3.6),
    music=dict(sad="b2", resolve="m:reb"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("b5-0.10", "story", 0.04), ("m:over-0.12", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:more-0.05", "m:ten-0.15", "20 GALLONS"), ("m:ten-0.05", "b2-0.15", "x 10"), ("m:over+0.0", "m:over+0.75", "3..."), ("m:over+0.75", "m:over+1.5", "17..."), ("m:over+1.5", "b7-0.15", "58...")],
    clip_ok=[(n, "*") for n in THINGS + ("wl", "cA", "cB", "cC", "row", "tr", "tent", "h1", "h2")],
    set=dict(desert=True, road=False, hills=0, stones=7, trees=[], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.6)],
             decor=[("mound", dict(at=(-2.0, 4.05), w=2.4, d=0.8, h=0.55)), ("mound", dict(at=(0.2, 4.15), w=2.1, d=0.7, h=0.40)), ("mound", dict(at=(2.2, 4.0), w=2.3, d=0.8, h=0.60))]),
    cast=dict(
        reb=dict(preset="woman2", robe=(0.80, 0.44, 0.30), cloth=(0.98, 0.86, 0.56), s=0.0), serv=dict(preset="elder", robe=(0.34, 0.44, 0.50), cloth=(0.90, 0.80, 0.60), sash=(0.60, 0.30, 0.16), brows=True, s=0.0), abe=dict(preset="elder", robe=(0.50, 0.32, 0.40), cloth=(0.94, 0.88, 0.76), brows=True, s=0.0), isaac=dict(preset="man4", robe=(0.44, 0.52, 0.34), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        wl=dict(kind="well", vis=0.0, args=dict(frame=False, pail=False, water=0.32)), cA=dict(kind="drinkcamel", vis=0.0), cB=dict(kind="drinkcamel", vis=0.0, args=dict(blanket=(0.20, 0.36, 0.40))), cC=dict(kind="drinkcamel", vis=0.0, args=dict(blanket=(0.42, 0.24, 0.44))), row=dict(kind="camelrow", vis=0.0), tr=dict(kind="trough", vis=0.0), tent=dict(kind="camptent", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        jug=dict(kind="jug", vis=0.0), jug2=dict(kind="jug", vis=0.0), splA=dict(kind="splash", vis=0.0), qm=dict(kind="splash", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), **{f"pail{i}": dict(kind="crock", vis=0.0, args=dict(r=0.15, lid=False)) for i in range(1, 7)},
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a little water; and ten camels
        *place("0", "far", "serv", "reb", things=("jug",)), *who("0", "serv", 0.45, -0.05, -PI2 + 0.45, arms=(-1.5, -0.25), head=(0.05, 0, 0)), *reb("0", -0.42, -0.10, PI2 - 0.40, armL=(-1.35, 0.05)), ("0.5", "reb", dict(armL=(-1.70, 0.02)), 0.4), ("0.9", "serv", dict(head=(-0.15, 0, 0), joy=0.4), 0.4),
        *place("m:she-0.12", "herd", "reb", things=("jug", "splA")), *camels("m:she-0.12", 0.9), *reb("m:she-0.12", 0.42, -0.62, PI - 0.35, armL=(-1.5, 0.05)), ("m:she+0.1", "jug", dict(rx=-1.1), 0.3), ("m:she-0.12", "splA", dict(x=0.35, y=-0.10, z=0.36, s=0.0), 0.04), ("m:she+0.35", "splA", dict(s=0.45), 0.2), ("m:she+0.7", "splA", dict(s=0.0), 0.3), ("m:she+1.0", "jug", dict(rx=0.0), 0.3), ("m:she+1.2", "reb", dict(face=0.15, armL=(-0.8, 0.3), joy=1.0), 0.4),
        # twenty gallons each
        *place("b1-0.10", "herd", things=()), *camels("b1-0.10", 0.0, y=-0.75, trough=False), ("b1+0.6", "cB", dict(look=0.25), 0.4), ("b1+1.2", "cB", dict(look=0.0), 0.4),
        *place("m:more-0.12", "far", things=tuple(f"pail{i}" for i in range(1, 7))), *thing("m:more-0.12", "cB", 0.0, 0.55, 0.0, 0.92, look=0.0), *[k for i in range(1, 7) for k in [("m:more-0.10", f"pail{i}", dict(s=0.0, x=(i - 3.5) * 0.30, y=-0.55 - 0.12 * (i % 2), z=0.0), 0.04), (f"m:more+{0.05 + 0.16 * i:.2f}", f"pail{i}", dict(s=0.85), 0.14)]],
        *place("m:ten-0.12", "herd", "serv", things=()), *camels("m:ten-0.12", 0.0, y=-0.25, trough=False), *who("m:ten-0.12", "serv", 0.0, -0.62, 0.0, arms=(-1.1, 0.85)), ("m:ten+0.6", "serv", dict(head=(0, 0.15, 0)), 0.3),
        # a wife for Isaac
        *place("b2-0.10", "home", "abe", "serv"), *thing("b2-0.10", "tent", 0.45, 1.65, -0.15, 1.35), *who("b2-0.10", "abe", 0.45, 0.0, -PI2 + 0.45), *who("b2-0.10", "serv", -0.42, -0.05, PI2 - 0.45), ("b2+0.6", "abe", dict(armR=(-1.3, 0.05)), 0.4), *nod("b2+1.4", "serv", 5),
        *place("m:wife-0.12", "home", "isaac"), *thing("m:wife-0.12", "tent", 0.15, 1.65, 0.0, 1.35), *who("m:wife-0.12", "isaac", 0.0, -0.05, 0.0), ("m:wife+0.4", "isaac", dict(head=(0.05, 0, 0.6)), 0.35), ("m:wife+0.95", "isaac", dict(head=(0.05, 0, -0.6)), 0.4), ("m:wife+1.5", "isaac", dict(head=(0, 0.2, 0), arms=(-1.0, 0.85)), 0.3),
        *place("m:city-0.12", "city", "serv"), *thing("m:city-0.12", "h1", -1.05, 1.9, 0.20, 1.40), *thing("m:city-0.12", "h2", 1.15, 2.2, -0.25, 1.40), *thing("m:city-0.12", "cC", 0.92, 0.35, -0.70, 0.88, look=0.0), *who("m:city-0.12", "serv", -0.25, -0.20, 0.10), ("m:city+0.4", "serv", dict(head=(-0.05, 0, 0.8)), 0.4), ("m:city+1.1", "serv", dict(head=(-0.05, 0, -0.7)), 0.5), ("m:know+0.2", "serv", dict(arms=(-1.1, 0.85), head=(0, 0.2, 0)), 0.35),
        # he prayed at the well
        *place("b3-0.10", "well", "serv"), *thing("b3-0.10", "wl", 0.60, 0.40, 0.0, 1.05), *thing("b3-0.10", "cA", -0.98, 1.15, 0.35, 0.90, look=0.0), *who("b3-0.10", "serv", -0.18, -0.20, 0.20), ("m:prayed-0.2", "serv", dict(kneel=0.85, arms=(-1.75, -0.32), head=(-0.22, 0, 0)), 0.6),
        ("m:ask-0.1", "serv", dict(armR=(-1.2, 0.30), armL=(-1.6, -0.25)), 0.35), ("m:if-0.1", "serv", dict(arms=(-1.75, -0.32)), 0.4), ("m:water+0.3", "cA", dict(look=0.30), 0.5), ("m:water+1.0", "cA", dict(look=0.0), 0.5), ("m:one-0.3", "serv", dict(arms=(-1.9, 0.30), head=(-0.30, 0, 0), eyes=1.0), 0.4),
        # and there she came
        *place("b4-0.10", "well", "serv", "reb", things=("jug",)), *thing("b4-0.10", "wl", 0.05, 0.85, 0.0, 1.05), *who("b4-0.10", "serv", -0.62, -0.25, PI2 - 0.60, kneel=0.85, arms=(-1.75, -0.32), eyes=1.0, head=(0.15, 0, 0)), *reb("b4-0.10", 1.65, -0.05, -PI2 + 0.30, armL=(-0.9, 0.35), joy=0.5), ("m:there-0.4", "reb", dict(x=1.65), 0.04), *run("m:there-0.35", "reb", 1.65, -0.05, 0.52, -0.10, 1.4, 0.05, 0.20), ("m:there+0.3", "serv", dict(eyes=0.0, head=(-0.12, 0, 0)), 0.12), ("m:reb+0.0", "serv", dict(arms=(-1.2, 0.6)), 0.3), ("m:reb+0.1", "reb", dict(face=-0.35), 0.4),
        # can I have a little water?
        *place("b5-0.10", "well", "serv", "reb", things=("jug",)), *thing("b5-0.10", "wl", 0.05, 1.10, 0.0, 1.05), *who("b5-0.10", "serv", -0.45, -0.05, PI2 - 0.45, arms=(-1.3, -0.15)), *reb("b5-0.10", 0.45, -0.10, -PI2 + 0.40, armR=(-0.5, 0.2)), ("b5-0.10", "jug", dict(hold="reb.R"), 0.04), ("m:drink-0.15", "reb", dict(armR=(-1.65, 0.0), joy=0.8), 0.3), ("m:drink+0.3", "serv", dict(arms=(-1.7, -0.22), head=(-0.15, 0, 0)), 0.35),
        *place("m:looked-0.12", "herd", "reb", things=("jug",)), *camels("m:looked-0.12", 0.0, trough=False, row=False, y=0.15), *reb("m:looked-0.12", -0.10, -0.45, 0.10), ("m:looked+0.35", "reb", dict(face=PI - 0.6), 0.45), ("m:looked+0.7", "cB", dict(look=0.22), 0.4), ("m:looked+1.3", "cB", dict(look=0.0), 0.3), ("m:get-0.1", "reb", dict(face=0.25, armR=(-1.6, 0.6), joy=1.0), 0.35), ("m:full-0.1", "reb", dict(armR=(-2.4, 0.4)), 0.3), *hop("m:full+0.1", "reb", 3, 0.07, 0.14),
        # and she ran!
        *place("b6-0.10", "well", "reb", things=("jug", "splA")), *thing("b6-0.10", "wl", 0.80, -0.12, 0.0, 0.95), *thing("b6-0.10", "tr", -1.15, 0.45, 0.35, 0.95), ("b6-0.10", "splA", dict(s=0.0), 0.04), *reb("b6-0.10", *LEFT, PI2, joy=1.0),
        *leg("b6-0.05", LEFT, WELL, 1.05), *dip("m:down-0.45", 1.05), *leg("m:back", WELL, LEFT, 0.80), *tip("m:back+0.86", 0.52), *leg("m:down2", LEFT, WELL, 0.72), *dip("m:down2+0.76", 0.72), *leg("m:down2+1.72", WELL, LEFT, 0.76), *tip("m:down2+2.52", 0.9),
        *place("m:over-0.12", "herd", "reb", things=("jug", "splA")), *camels("m:over-0.12", 0.95), ("m:over-0.12", "splA", dict(s=0.0), 0.04), *reb("m:over-0.12", 1.02, -0.55, -PI2, s=0.80), *[k for i in range(6) for k in trip(f"m:over+{0.0 + 0.62 * i:.2f}", 1.02 if i % 2 == 0 else -1.02, -1.02 if i % 2 == 0 else 1.02, -0.55, 0.58)],
        # he just watched
        *place("b7-0.10", "herd", "serv", things=()), *camels("b7-0.10", 0.9, y=0.35, trough=False, row=False), *who("b7-0.10", "serv", 0.0, -0.35, 0.0, armR=(-2.05, -0.45), armL=(-0.9, -0.35)), *[(f"b7+{0.2 + 0.75 * i:.2f}", "serv", dict(head=(0.02, 0, 0.75 if i % 2 == 0 else -0.75)), 0.6) for i in range(5)], ("m:word+0.0", "serv", dict(head=(0.0, 0.15, 0)), 0.5), ("m:word+0.5", "serv", dict(joy=1.0), 0.4),
        # she was just kind
        *place("b8-0.10", "herd", "reb", things=("jug", "gleam")), *camels("b8-0.10", 0.0, trough=False, row=False, y=0.0), ("b8-0.10", "cA", dict(vis=0.0), 0.04), ("b8-0.10", "cC", dict(vis=0.0), 0.04), *thing("b8-0.10", "cB", 0.42, 0.55, -0.35, 0.92, look=0.30), *reb("b8-0.10", -0.32, -0.15, PI2 - 0.55, armR=(-0.6, 0.2), joy=0.6), *thing("b8-0.10", "gleam", 0.0, 0.0, 0.0, 1.2, 1.3, lit=0.3), ("m:kind-0.6", "reb", dict(armL=(-1.75, 0.10), head=(-0.15, 0, 0)), 0.5), ("m:kind-0.6", "jug", dict(vis=0.0), 0.04), ("m:kind+0.0", "cB", dict(look=0.40), 0.4), ("m:kind+0.1", "reb", dict(joy=1.0), 0.3),
        # when nobody's looking
        *place("b9-0.10", "far", "pip", things=()), *thing("b9-0.10", "cC", 0.85, 0.75, -0.45, 0.85, look=0.9), *thing("b9-0.10", "tr", 0.35, 0.10, 0.0, 0.85), *pip("b9-0.10", -0.40, -0.45, PI2 - 0.4, s=0.72), ("m:nobody-0.5", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:nobody+0.6", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:she-0.12", (0.02, 0.0, 0.92), -90, 3, 3.4, 45, 0.06),
        ("b1-0.10", (0.0, 0.4, 0.84), -90, 9, 5.6, 45, 0.08),
        ("m:more-0.12", (0.0, 0.3, 1.02), -90, 3, 3.6, 45, 0.10),
        ("m:ten-0.12", (0.0, 0.0, 0.80), -90, 6, 4.6, 45, 0.06),
        ("b2-0.10", (0.0, 0.5, 0.92), -90, 9, 5.8, 45, 0.08),
        ("m:wife-0.12", (0.02, 0.0, 0.92), -90, 4, 3.6, 45, 0.05),
        ("m:city-0.12", (0.0, 0.0, 0.94), -90, 3, 3.2, 45, 0.06),
        ("b3-0.10", (0.05, 0.2, 0.92), -90, 4, 4.6, 45, 0.05),
        ("m:ask-0.12", (-0.02, 0.2, 0.78), -90, 6, 4.4, 45, 0.08),
        ("b4-0.10", (-0.10, 0.0, 0.62), -90, 6, 3.2, 45, 0.06),
        ("b5-0.10", (0.0, 0.0, 0.76), -90, 6, 4.4, 45, 0.06),
        ("m:looked-0.12", (0.0, 0.0, 0.92), -90, 3, 3.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.1, 0.92), -90, 5, 4.8, 45, 0.06),
        ("m:over-0.12", (0.0, 0.0, 0.72), -90, 9, 5.4, 45, 0.05),
        ("b7-0.10", (0.0, 0.3, 0.78), -90, 10, 5.8, 45, 0.10),
        ("b8-0.10", (0.0, 0.0, 0.92), -90, 4, 4.0, 45, 0.10),
        ("b9-0.10", (0.05, 0.0, 0.94), -90, 4, 4.2, 45, 0.08),
        (None, (0.06, 0.0, 0.62), -90, 8, 4.6, 45, 0.08),
    ],
    sfx=[("m:she+0.35", "splash.wav", 0.08), ("m:more+0.1", "clonk.wav", 0.05), ("m:more+0.5", "clonk.wav", 0.05), ("m:more+0.9", "clonk.wav", 0.05), ("m:ten-0.05", "boing.wav", 0.07), ("m:reb-0.1", "sparkle.wav", 0.07), ("b6+0.0", "zip-up.wav", 0.06), ("m:down+0.8", "splash.wav", 0.08), ("m:back+0.85", "splash.wav", 0.07), ("m:down2+0.8", "splash.wav", 0.08), ("m:down2+1.75", "splash.wav", 0.07), ("m:over+0.0", "zip-up.wav", 0.05), ("m:over+1.3", "slide-down.wav", 0.05), ("m:kind-0.1", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

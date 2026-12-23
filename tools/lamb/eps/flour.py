"""Little Lamb Stories EP52: the last handful of flour (1 Kings 17:8-16). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(gate=("wall", "bushA", "bushB"), home=("house", "floor", "stool", "oilj"), out=())
WHO = ("mom", "boy", "elijah", "pip")
THINGS = ("fj", "hand", "handg", "fire", "cake", "cake2", "sticks", "st1", "st2", "staff", "gleam", "nose", "drops")
place = places(SETS, WHO, THINGS)
HY = 0.70                                    # the middle of the house; its open front is at y = -0.4
JX, JY = 0.0, -0.75                          # the jar


def home(t, lit=0.8):
    return thing(t, "house", 0.0, HY, 0.0, 1.0, 0.0, lit=lit) + thing(t, "stool", 1.02, 0.62) + thing(t, "oilj", 1.02, 0.62, 0.3, 0.55, 0.29)


def jar(t, u, x=JX, y=JY, s=1.25, **ch):
    """The flour jar, filled to u."""
    return thing(t, "fj", x, y, 0.0, s, 0.0, look=u, **ch)


def gate(t):
    return thing(t, "wall", 0.0, 1.45) + thing(t, "bushA", -1.05, 0.55) + thing(t, "bushB", 1.25, 0.75)


def machinery(st, t):
    if st.state["fj"]["vis"] >= 0.5:
        st.P.flour_level(st.A["fj"]["root"], st.state["fj"]["look"])
    if not hasattr(st, "fl"):
        st.fl = [(o, i) for i, o in enumerate(q for q in st.family(st.A["fire"]["root"]) if "_flame" in q.name)]
    for o, i in st.fl:                       # small flames that never stand still
        o.scale = (1.0, 1.0, 1.0 + 0.16 * math.sin(11 * t + 1.7 * (i // 2)) + 0.09 * math.sin(17.3 * t + i // 2))


DAYS = (("m:day1", 0.18), ("m:day2", 0.17), ("m:day3", 0.18), ("m:day4", 0.17))
EP = dict(
    slug="flour", title="THE LAST HANDFUL", ref="1 Kings 17",
    verse=["\u201cAnd the barrel of meal", "wasted not, neither did", "the cruse of oil fail\u2026\u201d"],
    verse_ref="1 KINGS 17:16 (KJV)",
    vo=dict(
        text=("She had one handful of flour left. And a stranger asked her for bread.\n"
              "There had been no rain. And no food. She was picking up sticks for a fire, to cook one last little meal for her and her son.\n"
              "Then God's prophet, Elijah, called out to her. \"Bring me some water, please. And... a piece of bread.\"\n"
              "She said, \"I have nothing baked. Just a handful of flour, and a little oil. This is our last meal.\"\n"
              "And he said, \"Don't be afraid. But make mine first.\" Make mine first?!\n"
              "\"Because God says... the flour will not run out. And the oil will not run dry. Not until the day it rains.\"\n"
              "She looked in the jar. She looked at her boy. And she baked his first.\n"
              "The next morning, she opened the jar... and there was flour! And the next day. And the next. And the next!\n"
              "The Bible never says the jar was full. It just says... it never ran out.\n"
              "What would you have done with your last handful?"),
        beats=["She had one", "There had", "Then God's", "She said", "And he said", "\"Because God", "She looked in", "The next morning", "The Bible", "What would"],
        marks={"left": "flour left", "stranger": "a stranger", "bread": "for bread", "rain": "no rain", "food": "no food", "sticks": "sticks", "son": "her son", "called": "called out", "water": "water", "piece": "a piece", "nothing": "nothing baked", "handful": "a handful", "oil": "a little oil", "last": "our last", "afraid": "afraid", "mine": "make mine", "mine2": "Make mine", "flour": "the flour will", "dry": "run dry", "rains": "it rains",
               "boy": "her boy", "baked": "she baked", "day1": "she opened", "there": "there was", "day2": "And the next day", "day3": "the next. A", "day4": "the next!", "never": "never says", "ran": "never ran", "what": "What would", "hand": "last handful"},
        hold=3.6),
    music=dict(sad="0", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "dusk", 0.04), ("m:stranger-0.25", "story", 0.04), ("m:nothing-0.45", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("b5-0.10", "firstlight", 0.8), ("b6-0.10", "dusk", 0.04), ("m:day1-0.35", "firstlight", 0.04), ("m:day2-0.12", "story", 0.04), ("m:day3-0.05", "morning", 0.04), ("m:day4-0.05", "firstlight", 0.04), ("b8-0.10", "story", 0.04)],
    tags=[("m:day1+0.05", "m:day2-0.14", "fj", "DAY 2", 60, 330), ("m:day2-0.10", "m:day3-0.07", "fj", "DAY 3", 60, 330), ("m:day3-0.03", "m:day4-0.07", "fj", "DAY 4", 60, 330), ("m:day4-0.03", "m:day4+0.45", "fj", "DAY 5", 60, 330), ("m:day4+0.47", "b8-0.12", "fj", "MANY DAYS LATER", 54, 330)],
    clip_ok=[(n, "*") for n in THINGS + ("wall", "house", "floor", "stool", "oilj", "bushA", "bushB")],
    set=dict(road=False, desert=True, hills=6, stones=10, trees=[], sun=None, clouds=[], clear=[(-2.6, 2.6, -3.0, 2.4)]),
    cast=dict(
        mom=dict(preset="woman3", robe=(0.52, 0.34, 0.44), cloth=(0.88, 0.80, 0.66), brows=True, s=0.0), boy=dict(preset="boy", brows=True, s=0.0),
        elijah=dict(preset="elder", robe=(0.36, 0.25, 0.19), cloth=(0.34, 0.40, 0.56), skin=(0.62, 0.43, 0.29), hair=(0.40, 0.35, 0.32), beard_col=(0.44, 0.39, 0.36), sash=(0.26, 0.15, 0.09), brows=True, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        wall=dict(kind="gate", x=0.0, y=1.45, vis=0.0), bushA=dict(kind="tumbleweed", vis=0.0), bushB=dict(kind="tumbleweed", vis=0.0),
        house=dict(kind="openhouse", x=0.0, y=HY, vis=0.0, args=dict(w=3.7, d=2.2, h=1.86, hole=False)), floor=dict(kind="floorslab", x=0.0, y=-1.75, vis=0.0), stool=dict(kind="stool", vis=0.0), oilj=dict(kind="vessel", vis=0.0, args=dict(shape="tall", h=0.50, col=(0.62, 0.46, 0.30))),
        fj=dict(kind="flourjar", vis=0.0), hand=dict(kind="handful", vis=0.0), handg=dict(kind="handful", vis=0.0, args=dict(r=0.05)), fire=dict(kind="hearthfire", vis=0.0), cake=dict(kind="flatcake", vis=0.0), cake2=dict(kind="flatcake", vis=0.0), sticks=dict(kind="sticks", vis=0.0), st1=dict(kind="sticks", vis=0.0, args=dict(count=1)), st2=dict(kind="sticks", vis=0.0, args=dict(count=1)),
        staff=dict(kind="staff", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=7.0, r=0.42, count=22, size=0.30)), nose=dict(kind="handful", vis=0.0, args=dict(r=0.034)), drops=dict(kind="rain", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=16.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # one handful; and a stranger
        *place("0", "home", things=("fj",)), *home("0"), *jar("0", 0.18), ("0.4", "fj", dict(rz=0.25), 0.25), ("0.7", "fj", dict(rz=-0.2), 0.25), ("1.0", "fj", dict(rz=0.0), 0.2),
        *place("m:stranger-0.25", "home", "mom", "elijah", things=("fj", "staff")), *home("m:stranger-0.25"), *jar("m:stranger-0.25", 0.13, 0.0, -0.62), *who("m:stranger-0.25", "mom", -0.62, -0.30, PI2 - 0.55, arms=(-1.1, -0.05), sad=0.5), *who("m:stranger-0.25", "elijah", 0.66, -0.30, -PI2 + 0.55, armR=(-0.4, 0.1), joy=0.4), *held("m:stranger-0.25", "staff", "elijah.L", 0.0, -0.02, 0.0), ("m:bread-0.25", "elijah", dict(armR=(-1.4, 0.05)), 0.3), ("m:bread+0.0", "mom", dict(head=(-0.05, 0, -0.1), lean=0.06), 0.25),
        # sticks
        *place("b1-0.10", "gate", "mom", "boy", things=("sticks", "st1", "st2")), *gate("b1-0.10"), *who("b1-0.10", "mom", -0.20, -0.35, 0.35, armR=(-0.9, -0.35), sad=0.5), *thing("b1-0.10", "sticks", 0.06, -0.27, 0.1, 0.95, 0.60, hold="mom.robe"), *who("b1-0.10", "boy", 0.62, -0.45, -0.35, sad=0.5), *thing("b1-0.10", "st1", 0.20, -0.78, 0.5, 1.0), *thing("b1-0.10", "st2", 0.85, -0.85, -0.6, 0.9), ("m:rain-0.3", "mom", dict(head=(-0.40, 0, 0.2)), 0.4), ("m:food-0.1", "boy", dict(arms=(-1.0, -0.42), head=(0.25, 0, 0)), 0.35),
        ("m:sticks-0.35", "mom", dict(kneel=0.8, lean=-0.30, armL=(-0.95, 0.1), head=(0.2, 0, 0)), 0.35), ("m:sticks-0.35", "sticks", dict(z=0.60 - 0.34), 0.35), ("m:sticks+0.05", "st1", dict(vis=0.0), 0.04), ("m:sticks+0.12", "mom", dict(kneel=0.0, lean=0.0, armL=(-0.5, 0.1), head=(0, 0, 0)), 0.4), ("m:sticks+0.12", "sticks", dict(z=0.60, s=1.05), 0.4), ("m:son-0.35", "mom", dict(face=PI2 - 0.55, armL=(-1.2, 0.05)), 0.4), ("m:son-0.1", "boy", dict(face=-PI2 + 0.5, head=(-0.15, 0, 0)), 0.35),
        # Elijah
        *place("b2-0.10", "gate", "elijah", things=("staff",)), *gate("b2-0.10"), *who("b2-0.10", "elijah", 0.0, -0.10, 0.15, joy=0.3), *held("b2-0.10", "staff", "elijah.L", 0.0, -0.02, 0.0), ("b2-0.05", "elijah", dict(y=-0.45), 1.4), ("m:called-0.1", "elijah", dict(armR=(-2.4, 0.35)), 0.3),
        *place("m:water-0.55", "gate", "elijah", "mom", things=("staff", "sticks")), *gate("m:water-0.55"), *who("m:water-0.55", "elijah", 0.48, -0.40, -PI2 + 0.55, armR=(-1.3, 0.05), joy=0.3), *held("m:water-0.55", "staff", "elijah.L", 0.0, -0.02, 0.0), *who("m:water-0.55", "mom", -0.46, -0.40, PI2 - 0.55, armR=(-0.9, -0.35)), *thing("m:water-0.55", "sticks", 0.06, -0.27, 0.1, 0.95, 0.60, hold="mom.robe"), *nod("m:water+0.3", "mom", 2, 0.16), ("m:piece-0.1", "elijah", dict(head=(0.08, 0.12, 0)), 0.3), ("m:piece+0.2", "mom", dict(sad=1.0, head=(0.28, 0, 0)), 0.4),
        # nothing but a handful
        *place("b3-0.10", "gate", "mom", things=("hand",)), *gate("b3-0.10"), *who("b3-0.10", "mom", 0.0, -0.45, 0.25, sad=0.8, arms=(-0.7, 0.6)), *thing("b3-0.10", "hand", 0.0, 0.0, 0.0, 0.0), ("m:handful-0.35", "mom", dict(armL=(-1.45, -0.12), armR=(-0.3, 0.1), head=(0.16, 0, 0)), 0.35), *held("m:handful-0.10", "hand", "mom.L", 0.0, -0.035, 0.050, 0.05), ("m:handful-0.05", "hand", dict(s=1.2), 0.2), ("m:oil-0.05", "mom", dict(head=(0.16, 0.12, 0)), 0.3),
        *place("m:last-0.35", "gate", "mom", "boy"), *gate("m:last-0.35"), *who("m:last-0.35", "mom", -0.28, -0.42, 0.55, sad=1.0, armL=(-0.75, 0.25)), *who("m:last-0.35", "boy", 0.30, -0.48, -0.45, sad=1.0, head=(-0.12, 0, 0)), ("m:last+0.35", "mom", dict(eyes=1.0, head=(0.22, 0, 0.1)), 0.35),
        # make mine first
        *place("b4-0.10", "gate", "elijah", things=("staff",)), *gate("b4-0.10"), *who("b4-0.10", "elijah", 0.0, -0.45, -0.30, joy=0.5, armR=(-0.5, 0.2)), *held("b4-0.10", "staff", "elijah.L", 0.0, -0.02, 0.0), ("m:afraid-0.2", "elijah", dict(armR=(-1.2, 0.55), head=(0.08, 0, 0)), 0.35), ("m:mine-0.05", "elijah", dict(armR=(-0.9, -0.48)), 0.3),
        *place("m:mine2-0.30", "gate", "mom"), *gate("m:mine2-0.30"), *who("m:mine2-0.30", "mom", 0.0, -0.45, 0.30, arms=(-0.4, 0.2)), ("m:mine2-0.05", "mom", dict(arms=(-0.9, 0.85), lean=0.10, head=(-0.08, 0, 0)), 0.18), *hop("m:mine2-0.05", "mom", 1, 0.06, 0.10), ("m:mine2+0.55", "mom", dict(head=(-0.05, 0.14, 0)), 0.25),
        # because God says
        *place("b5-0.10", "gate", "elijah", "mom", things=("staff", "gleam")), *gate("b5-0.10"), *who("b5-0.10", "elijah", 0.46, -0.40, -PI2 + 0.75, joy=0.6, armR=(-0.6, 0.2)), *held("b5-0.10", "staff", "elijah.L", 0.0, -0.02, 0.0), *who("b5-0.10", "mom", -0.46, -0.40, PI2 - 0.55), *thing("b5-0.10", "gleam", 0.0, 0.1, 0.0, 1.6, 1.75, lit=0.0), ("b5+0.0", "gleam", dict(lit=1.0), 0.8), ("b5+0.1", "elijah", dict(armR=(-2.5, 0.75), head=(-0.25, 0, 0)), 0.45), ("m:flour-0.1", "elijah", dict(armR=(-1.4, 0.10), head=(0, 0, 0)), 0.4), ("m:dry-0.1", "mom", dict(arms=(-1.0, -0.40)), 0.4), ("m:rains-0.3", "elijah", dict(armR=(-2.5, 0.75), head=(-0.30, 0, 0)), 0.4), ("m:rains-0.1", "mom", dict(head=(-0.30, 0, 0)), 0.4),
        # she looked, she looked, she baked
        *place("b6-0.10", "home", "mom", things=("fj",)), *home("b6-0.10", 0.6), *jar("b6-0.10", 0.13, 0.0, -0.72), *who("b6-0.10", "mom", 0.0, -0.16, 0.0, lean=-0.30, arms=(-0.8, 0.12), head=(0.12, 0, 0), sad=0.5), ("m:boy-0.55", "mom", dict(lean=-0.05, head=(0.10, 0, 0.75)), 0.35), *who("b6-0.10", "boy", 1.35, -0.45, -PI2 + 0.4, sad=0.4), ("m:boy-0.55", "boy", dict(x=0.62), 0.6),
        *place("m:baked-0.20", "home", "mom", "elijah", things=("fire", "cake", "staff")), *home("m:baked-0.20", 0.6), *thing("m:baked-0.20", "fire", 0.0, -0.72, 0.0, 1.25), *thing("m:baked-0.20", "cake", 0.0, -0.70, 0.0, 1.15, 0.225), *who("m:baked-0.20", "mom", -0.55, -0.30, PI2 - 0.65, lean=-0.10, arms=(-1.0, -0.05)), *who("m:baked-0.20", "elijah", 0.72, -0.10, -PI2 + 0.65, joy=0.8), *held("m:baked-0.20", "staff", "elijah.L", 0.0, -0.02, 0.0), ("m:baked+0.05", "mom", dict(armL=(-0.95, 0.10), lean=-0.30), 0.3), *held("m:baked+0.36", "cake", "mom.L", 0.0, -0.05, 0.045, 1.0), ("m:baked+0.40", "mom", dict(armL=(-1.50, 0.12), armR=(-0.6, 0.1), lean=0.0), 0.45), ("m:baked+0.45", "elijah", dict(armR=(-1.3, 0.0)), 0.35),
        # every morning
        *[k for i, (d, u) in enumerate(DAYS) for a in ((d + "-0.35", d + "-0.12", d + "-0.05", d + "-0.05")[i],) for k in place(a, "home", things=("fj", "gleam")) + home(a, (0.7, 1.0, 1.1, 0.8)[i]) + jar(a, u) + thing(a, "gleam", JX, JY, 0.0, 0.9, 0.45, lit=0.5)],
        ("m:there-0.05", "fj", dict(sz=1.10), 0.10), ("m:there+0.05", "fj", dict(sz=1.0), 0.12), ("m:day2+0.05", "fj", dict(sz=1.10), 0.10), ("m:day2+0.15", "fj", dict(sz=1.0), 0.12), ("m:day3+0.05", "fj", dict(sz=1.10), 0.10), ("m:day3+0.15", "fj", dict(sz=1.0), 0.12), ("m:day4+0.05", "fj", dict(sz=1.10), 0.10), ("m:day4+0.15", "fj", dict(sz=1.0), 0.12), ("m:day4+0.46", "fj", dict(sz=1.10), 0.10), ("m:day4+0.56", "fj", dict(sz=1.0), 0.12), ("m:day4+0.76", "fj", dict(sz=1.12), 0.10), ("m:day4+0.86", "fj", dict(sz=1.0), 0.12),
        # it never ran out
        *place("b8-0.10", "home", "mom", "boy", "elijah", things=("fj", "fire", "cake", "cake2")), *home("b8-0.10", 0.9), *jar("b8-0.10", 0.13, -0.66, -0.62, 1.1), *thing("b8-0.10", "fire", 0.30, -0.72, 0.0, 1.15), *thing("b8-0.10", "cake", 0.22, -0.70, 0.0, 0.95, 0.205), *thing("b8-0.10", "cake2", 0.40, -0.68, 0.4, 0.95, 0.205), *who("b8-0.10", "mom", -0.45, -0.05, 0.25, joy=1.0, arms=(-0.9, -0.40)), *who("b8-0.10", "boy", 0.12, 0.02, 0.0, joy=1.0, arms=(-1.2, 0.2)), *who("b8-0.10", "elijah", 0.70, 0.05, -0.30, joy=1.0, arms=(-0.4, 0.2)), *hop("b8+0.3", "boy", 4, 0.07, 0.15), ("m:ran-0.2", "mom", dict(face=-0.25, armL=(-0.5, 0.1), armR=(-0.8, 0.10), head=(0.30, 0, -0.2)), 0.4), ("m:ran+0.1", "elijah", dict(armR=(-1.6, 0.6)), 0.4),
        # your last handful
        *place("b9-0.10", "home", "pip", things=("fj", "nose")), *home("b9-0.10", 0.9), *jar("b9-0.10", 0.13, -0.20, -0.80, 1.0), *pip("b9-0.10", 0.40, -0.62, -PI2 + 0.35, s=0.70), ("b9+0.0", "pip", dict(look=-0.9), 0.5), *thing("b9-0.10", "nose", 0.0, 0.0, 0.0, 0.0), ("m:hand-0.35", "pip", dict(look=0.3, face=-0.35), 0.35), *hop("m:hand+0.4", "pip", 3, 0.05, 0.14),
    ],
    shots=[
        ("m:stranger-0.25", (JX, JY, 0.24), -90, 68, 2.1, 45, 0.24),
        ("b1-0.10", (0.0, -0.3, 0.80), -90, 6, 4.3, 45, 0.08),
        ("b2-0.10", (0.14, -0.4, 0.74), -90, 6, 4.0, 45, 0.08),
        ("m:water-0.55", (0.0, -0.4, 0.86), -90, 4, 3.5, 45, 0.08),
        ("b3-0.10", (0.0, -0.4, 0.80), -90, 5, 3.9, 45, 0.08),
        ("m:last-0.35", (0.0, -0.45, 0.86), -90, 4, 2.9, 46, 0.10),
        ("b4-0.10", (0.0, -0.45, 0.72), -90, 5, 3.4, 45, 0.10),
        ("m:mine2-0.30", (0.0, -0.45, 0.88), -90, 3, 2.9, 46, 0.10),
        ("b5-0.10", (0.0, -0.45, 0.92), -90, 3, 2.6, 47, 0.10),
        ("m:dry-0.95", (0.0, -0.2, 0.98), -90, 3, 4.1, 45, 0.08),
        ("m:rains-1.05", (-0.38, -0.42, 0.88), -90, 4, 2.7, 45, 0.10),
        ("b6-0.10", (0.0, -0.2, 1.12), -90, -5, 4.0, 45, 0.08),
        ("m:baked-0.20", (0.10, -0.4, 0.70), -90, 9, 3.8, 45, 0.08),
        ("m:day1-0.35", (0.05, -0.45, 0.66), -90, 8, 3.8, 45, 0.08),
        ("m:day2-0.12", (JX, JY, 0.24), -90, 67, 2.15, 45, 0.10),
        ("m:day3-0.05", (JX, JY, 0.24), -90, 67, 2.0, 45, 0.05),
        ("m:day4-0.05", (JX, JY, 0.24), -90, 67, 1.85, 45, 0.05),
        ("b8-0.10", (JX, JY, 0.24), -90, 67, 1.7, 45, 0.10),
        ("b9-0.10", (0.0, -0.4, 0.68), -90, 8, 4.3, 45, 0.08),
        (None, (0.06, -0.65, 0.44), -90, 10, 3.0, 45, 0.08),
    ],
    sfx=[("0.42", "clonk.wav", 0.07), ("m:sticks+0.05", "clonk.wav", 0.08), ("m:mine2-0.05", "boing.wav", 0.07), ("b5+0.0", "sparkle.wav", 0.12), ("m:baked-0.1", "fire_roar.wav", 0.04), ("m:there-0.05", "ding.wav", 0.12), ("m:day2+0.05", "ding.wav", 0.12), ("m:day3+0.05", "ding.wav", 0.12), ("m:day4+0.05", "ding.wav", 0.12), ("m:day4+0.46", "ding.wav", 0.10), ("m:day4+0.76", "sparkle.wav", 0.12), ("m:hand-0.3", "puff.wav", 0.09)],
    each=machinery,
)

if __name__ == "__main__":
    stage.main(EP)

"""Little Lamb Stories EP86: Jacob meets Esau again (Genesis 32:3-33:11). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(hill=("posse",), camp=("tent",), sky=("moonP", "starsP"), herdset=("posse", "cam", "ox1", "ox2", "g1", "g2", "g3"), out=())
WHO = ("jacob", "esau", "w1", "w2", "k1", "k2", "k3", "jy", "ey", "pip", "pal")
THINGS = ("bag", "dst", "tL", "tR", "uL", "uR", "gleam", "staffJ")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    c = st.state["posse"]
    if c["vis"] > 0.5:
        P.posse_pose(st.A["posse"]["root"], t, c["look"])
    for a, who_, k in (("t", "jacob", 0.0), ("u", "esau", 0.35)):
        for n, sd in ((a + "L", -1), (a + "R", 1)):
            P.tear_pose(st, t, n, who_, sd, st.T("m:cried") - 0.2 + k + (0.5 if sd > 0 else 0.0))


def family(t, y=0.0, sad=0.5):
    q = who(t, "w1", -0.72, 0.62 + y, 0.12, s=0.84, sad=sad) + who(t, "w2", 0.74, 0.66 + y, -0.12, s=0.84, sad=sad)
    return q + who(t, "k1", -0.30, 0.86 + y, 0.05, s=0.60, sad=sad) + who(t, "k2", 0.30, 0.90 + y, -0.05, s=0.66, sad=sad) + who(t, "k3", 0.0, 1.22 + y, 0.0, s=0.72, sad=sad)


def bow_down(t, d=0.62):
    """Down to the ground and up again."""
    return [(t, "jacob", dict(kneel=0.95, lean=-0.42, head=(0.35, 0, 0), arms=(-1.3, 0.05)), d * 0.40), (f"{t}+{d * 0.58:.2f}", "jacob", dict(kneel=0.0, lean=0.0, head=(0.10, 0, 0), arms=(-0.3, 0.1)), d * 0.38)]


EP = dict(
    slug="brothers", title="FOUR HUNDRED MEN", ref="Genesis 33",
    verse=["\u201cAnd Esau ran to meet him,", "and embraced him\u2026 and they wept.\u201d"],
    verse_ref="GENESIS 33:4 (KJV)",
    vo=dict(
        text=("His brother was coming. With four hundred men.\n"
              "Twenty years before, Jacob had tricked his brother, Esau. And Esau was so angry, that Jacob had to run away.\n"
              "And now he was going home. And he was so scared, that he sent presents ahead. Goats. Cows. Camels. \"Maybe then he won't be mad.\"\n"
              "And that night, he prayed. \"God, please save me from my brother.\"\n"
              "In the morning, he looked up. And there was Esau. And all those men.\n"
              "So Jacob went out in front of his family. And he bowed down to the ground. One time. Two times. Seven times.\n"
              "And then Esau started running.\n"
              "And he ran right up to him... and he hugged him. And they both cried.\n"
              "\"What are all these animals for?\" \"They're for you. So you'll forgive me.\" And Esau said, \"I have enough, my brother.\"\n"
              "For twenty years, he was afraid of this day. And it was a hug.\n"
              "Who would you run to, if you saw them coming?"),
        beats=["His brother was coming.", "Twenty years before, Jacob", "And now he was", "And that night, he", "In the morning, he", "So Jacob went out", "And then Esau started", "And he ran right", "\"What are all these", "For twenty years, he", "Who would you run"],
        marks={"men": "With four hundred", "years": "Twenty years", "angry": "And Esau was", "ran": "that Jacob had", "home": "And now he", "scared": "And he was so", "sent": "that he sent", "goats": "Goats", "cows": "Cows", "camels": "Camels", "maybe": "Maybe then", "night": "And that night", "god": "God, please", "look": "In the morning", "there": "And there was", "all": "And all those", "bow": "And he bowed", "one": "One time", "two": "Two times", "seven": "Seven times", "run": "And then Esau", "hug": "and he hugged", "cried": "And they both", "what": "What are all", "for": "They're for you", "enough": "I have enough", "twenty": "For twenty", "was": "And it was", "who": "Who would", "saw": "if you saw"},
        hold=3.6),
    music=dict(sad="m:night", resolve="m:hug"),
    endcard_at="b10-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("m:years-0.12", "story", 0.04), ("m:home-0.12", "morning", 0.04), ("b3-0.10", "night", 0.04), ("b4-0.10", "morning", 0.04), ("m:run-0.10", "story", 0.04)],
    labels=[("m:men-0.05", "m:years-0.15", "400 MEN"), ("m:years-0.05", "m:angry-0.10", "20 YEARS BEFORE"), ("m:one-0.05", "m:one+0.70", "1"), ("m:two-0.05", "m:two+0.70", "2"), ("m:seven-0.05", "b6-0.15", "7")],
    clip_ok=[(n, "*") for n in THINGS + ("posse", "tent", "moonP", "starsP", "cam", "ox1", "ox2", "g1", "g2", "g3")] + [("jacob", "esau")],
    touch=[("jacob", "esau")],
    set=dict(road=False, hills=0, stones=5, trees=[(-3.7, 3.4, 1.0), (3.8, 3.5, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.3, 0.8), (1.7, 4.5, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jacob=dict(preset="man4", robe=(0.22, 0.44, 0.44), hair=(0.20, 0.12, 0.07), skin=(0.64, 0.44, 0.30), beard=True, brows=True, sash=(0.84, 0.62, 0.30), s=0.0), esau=dict(preset="man4", robe=(0.60, 0.34, 0.18), hair=(0.55, 0.19, 0.08), beard_col=(0.55, 0.19, 0.08), beard=True, brows=True, s=0.0),
        jy=dict(preset="man4", robe=(0.22, 0.44, 0.44), hair=(0.20, 0.12, 0.07), skin=(0.64, 0.44, 0.30), beard=False, brows=True, sash=(0.84, 0.62, 0.30), s=0.0), ey=dict(preset="man4", robe=(0.60, 0.34, 0.18), hair=(0.55, 0.19, 0.08), beard_col=(0.55, 0.19, 0.08), beard=True, brows=True, s=0.0),
        w1=dict(preset="woman1", robe=(0.56, 0.34, 0.44), cloth=(0.92, 0.84, 0.68), brows=True, s=0.0), w2=dict(preset="woman3", robe=(0.36, 0.46, 0.60), cloth=(0.94, 0.88, 0.78), brows=True, s=0.0), k1=dict(preset="boy", brows=True, s=0.0), k2=dict(preset="girl", brows=True, s=0.0), k3=dict(preset="boy", robe=(0.72, 0.44, 0.28), hair=(0.16, 0.10, 0.07), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0), pal=dict(kind="lamb", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        posse=dict(kind="posse", vis=0.0, args=dict(rows=((0.0, 6), (0.42, 7), (0.84, 8), (1.26, 9), (1.68, 10), (2.10, 11)), slope=0.10)), tent=dict(kind="camptent", vis=0.0), moonP=dict(kind="moon", vis=0.0), starsP=dict(kind="stars", vis=0.0), cam=dict(kind="camel", vis=0.0), ox1=dict(kind="ox", vis=0.0), ox2=dict(kind="ox", vis=0.0, args=dict(col=(0.86, 0.76, 0.62))), g1=dict(kind="goat", vis=0.0), g2=dict(kind="goat", vis=0.0, args=dict(col=(0.80, 0.72, 0.60))), g3=dict(kind="goat", vis=0.0, args=dict(col=(0.24, 0.18, 0.15))),
        bag=dict(kind="sack", vis=0.0), dst=dict(kind="puffs", vis=0.0), staffJ=dict(kind="staff", vis=0.0), tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), uL=dict(kind="tear", vis=0.0), uR=dict(kind="tear", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # his brother was coming
        *place("0", "out", "jacob"), *who("0", "jacob", 0.0, -0.15, PI, s=0.92), ("0.15", "jacob", dict(face=0.15), 0.55), ("0.75", "jacob", dict(armL=(-2.35, -0.40), armR=(-2.35, -0.40), sad=1.0), 0.3), *thing("0", "posse", 0.0, 1.35, look=1.0),
        *place("m:men-0.12", "hill", "esau"), *thing("m:men-0.12", "posse", 0.0, 0.55, look=1.0), *who("m:men-0.12", "esau", 0.0, -0.25, 0.0, armR="hips", armL="hips"), *hop("m:men+0.0", "esau", 5, 0.05, 0.22),
        # twenty years before
        *place("m:years-0.12", "camp", "jy", "ey"), *thing("m:years-0.12", "tent", 0.1, 1.85, 0.0, 1.40), *who("m:years-0.12", "jy", 0.50, 0.0, -PI2 + 0.45, s=0.88), *who("m:years-0.12", "ey", -0.50, 0.0, PI2 - 0.45), ("m:years+1.6", "ey", dict(armL=(-1.55, 0.05)), 0.3), ("m:years+2.0", "jy", dict(head=(0, 0, 0.5), arms=(-0.9, 0.7)), 0.3),
        *place("m:angry-0.12", "camp", "ey"), *thing("m:angry-0.12", "tent", 0.5, 1.95, 0.0, 1.40), *who("m:angry-0.12", "ey", 0.0, -0.10, 0.10, arms=(-2.5, 0.30), sad=-0.6), *hop("m:angry+0.0", "ey", 7, 0.08, 0.13), ("m:angry+1.0", "ey", dict(arms=(-0.9, 0.40)), 0.2),
        *place("m:ran-0.12", "out", "jy", things=("bag",)), *who("m:ran-0.12", "jy", -0.75, -0.10, PI2 * 0.95, s=0.88, armL=(-0.5, 0.1)), *held("m:ran-0.12", "bag", "jy.robe", 0.0, 0.33, 0.52, 0.50), *run("m:ran-0.10", "jy", -0.75, -0.10, 0.85, -0.10, 1.6, 0.09, 0.13),
        # and now he was going home
        *place("m:home-0.12", "out", "jacob", "w1", "k1", things=("staffJ",)), *who("m:home-0.12", "jacob", 0.25, -0.15, PI2 - 0.45, armL=(-1.0, 0.12)), *held("m:home-0.12", "staffJ", "jacob.L", 0.0, -0.03, 0.0, 0.9), *who("m:home-0.12", "w1", -0.45, 0.05, PI2 - 0.45, s=0.84), *who("m:home-0.12", "k1", -0.92, -0.20, PI2 - 0.45, s=0.60), *[k for i, (n, x, y) in enumerate((("jacob", 0.25, -0.15), ("w1", -0.45, 0.05), ("k1", -0.92, -0.20))) for k in run(f"m:home+{0.05 * i:.2f}", n, x, y, x + 0.35, y, 1.7, 0.05, 0.21)], ("m:scared+0.1", "jacob", dict(sad=1.0, head=(0.0, 0, -0.5)), 0.3), *[(f"m:scared+{0.3 + 0.12 * i:.2f}", "jacob", dict(rz=0.03 if i % 2 else -0.03), 0.1) for i in range(8)],
        *place("m:sent-0.12", "out", "jacob"), *who("m:sent-0.12", "jacob", 0.0, -0.10, 0.25, sad=0.6), ("m:sent+0.1", "jacob", dict(armL=(-1.55, 0.35)), 0.3),
        *place("m:goats-0.12", "herdset"), ("m:goats-0.12", "posse", dict(vis=0.0), 0.04), *[(("m:goats-0.12"), n, dict(vis=0.0), 0.04) for n in ("cam", "ox1", "ox2")], *[k for i, n in enumerate(("g1", "g2", "g3")) for k in thing("m:goats-0.12", n, -0.62 + 0.62 * i, 0.10 * (i % 2), 0.0, 1.05) + [(f"m:goats+{0.1 * i:.2f}", n, dict(rz=0.22 if i % 2 else -0.22), 0.25)]],
        *[("m:cows-0.12", n, dict(vis=0.0), 0.04) for n in ("g1", "g2", "g3")], *thing("m:cows-0.12", "ox1", -0.45, 0.10, 0.25, 1.05), *thing("m:cows-0.12", "ox2", 0.45, 0.25, -0.25, 1.05),
        *[("m:camels-0.12", n, dict(vis=0.0), 0.04) for n in ("ox1", "ox2")], *thing("m:camels-0.12", "cam", 0.0, 0.35, 0.35, 1.05),
        *place("m:maybe-0.12", "out", "jacob"), *who("m:maybe-0.12", "jacob", 0.0, -0.10, 0.10, sad=0.7, arms=(-1.75, -0.32)), *[(f"m:maybe+{0.2 + 0.2 * i:.2f}", "jacob", dict(arms=(-1.65 if i % 2 else -1.80, -0.32)), 0.16) for i in range(6)], ("m:maybe+1.5", "jacob", dict(head=(0, 0.2, 0), arms=(-1.0, 0.7)), 0.3),
        # that night he prayed
        *place("b3-0.10", "sky", "jacob"), *thing("b3-0.10", "moonP", 0.62, 3.4, 0.0, 0.85, 2.75), *thing("b3-0.10", "starsP", 0.0, 3.6), *who("b3-0.10", "jacob", -0.10, -0.05, 0.35, sad=0.8, head=(-0.10, 0, 0)), ("b3+0.2", "jacob", dict(kneel=0.88, arms=(-1.75, -0.32)), 0.6), ("m:god-0.1", "jacob", dict(head=(-0.35, 0, 0)), 0.4), ("m:god+2.0", "jacob", dict(head=(0.30, 0, 0), eyes=1.0), 0.6),
        # in the morning he looked up
        *place("b4-0.10", "camp", "jacob"), *thing("b4-0.10", "tent", -0.45, 1.45, 0.15, 1.30), *who("b4-0.10", "jacob", 0.0, -0.10, 0.10, kneel=0.0, head=(0.25, 0, 0)), ("b4+0.7", "jacob", dict(head=(-0.12, 0, 0)), 0.3), ("m:there-0.55", "jacob", dict(arms=(-0.9, 0.7), sad=1.0, lean=0.10), 0.25),
        *place("m:there-0.12", "hill", "esau"), *thing("m:there-0.12", "posse", 0.0, 0.65, look=0.0), *who("m:there-0.12", "esau", 0.0, -0.20, 0.0),
        ("m:all-0.12", "posse", dict(look=1.0), 0.04), ("m:all-0.12", "esau", dict(y=0.20, s=0.80), 0.04),
        # in front of his family; seven bows
        *place("b5-0.10", "out", "jacob", "w1", "w2", "k1", "k2", "k3"), *family("b5-0.10"), *who("b5-0.10", "jacob", 0.0, 0.40, 0.0, sad=0.5), *run("b5+0.4", "jacob", 0.0, 0.40, 0.0, -0.35, 1.2, 0.04, 0.24), ("b5+0.0", "k1", dict(head=(0, 0, 0.4)), 0.3),
        ("m:bow-0.05", "jacob", dict(kneel=0.95, lean=-0.42, head=(0.35, 0, 0), arms=(-1.3, 0.05)), 0.45), ("m:one-0.55", "jacob", dict(kneel=0.0, lean=0.0, head=(0.1, 0, 0), arms=(-0.3, 0.1)), 0.35), *bow_down("m:one-0.10"), *bow_down("m:two-0.10"), *bow_down("m:seven-0.10"), *bow_down("m:seven+0.62", 0.55), *bow_down("m:seven+1.22", 0.55),
        # and then Esau started running
        *place("b6-0.10", "hill", "esau"), *thing("b6-0.10", "posse", 0.0, 1.45, look=0.0), *who("b6-0.10", "esau", 0.0, 0.85, 0.0, armL=(-1.7, 0.55), armR=(-1.7, 0.55), lean=-0.12), *run("b6-0.05", "esau", 0.0, 0.85, 0.0, -0.95, 2.4, 0.09, 0.14),
        # and he hugged him
        *place("b7-0.10", "out", "jacob", "esau", things=("tL", "tR", "uL", "uR", "gleam")), *who("b7-0.10", "jacob", 0.35, -0.05, -PI2 + 0.35, sad=0.8, arms=(-0.6, 0.2)), *who("b7-0.10", "esau", -1.35, -0.05, PI2 - 0.10, arms=(-1.6, 0.60)), *run("b7-0.08", "esau", -1.35, -0.05, -0.18, -0.05, 1.25, 0.09, 0.14), ("m:hug-0.45", "jacob", dict(head=(-0.05, 0, 0), arms=(-0.9, 0.6)), 0.25), *thing("b7-0.10", "gleam", 0.0, 0.0, 0.0, 1.2, 1.2, lit=0.2),
        ("m:hug-0.12", "esau", dict(x=-0.20, lean=-0.10, face=PI2 - 0.22, arms=(-1.55, -0.30), eyes=1.0, joy=0.6, head=(0.10, 0, 0.10)), 0.22), ("m:hug+0.05", "jacob", dict(x=0.27, lean=-0.10, face=-PI2 + 0.22, arms=(-1.45, -0.30), eyes=1.0, sad=0.3, head=(0.10, 0, -0.10)), 0.3), *[(f"m:cried+{0.1 + 0.28 * i:.2f}", "esau", dict(rz=0.03 if i % 2 else -0.03), 0.26) for i in range(5)], *[(f"m:cried+{0.1 + 0.28 * i:.2f}", "jacob", dict(rz=0.03 if i % 2 else -0.03), 0.26) for i in range(5)],
        # what are all these animals for?
        *place("b8-0.10", "herdset", "jacob", "esau"), ("b8-0.10", "posse", dict(vis=0.0), 0.04), *thing("b8-0.10", "cam", 0.05, 1.45, 0.20, 0.95), *thing("b8-0.10", "ox1", -0.88, 1.05, 0.30, 0.90), *thing("b8-0.10", "ox2", 0.98, 1.15, -0.30, 0.90), *thing("b8-0.10", "g1", -0.30, 0.72, 0.15, 0.85), *thing("b8-0.10", "g2", 0.36, 0.76, -0.25, 0.85), ("b8-0.10", "g3", dict(vis=0.0), 0.04), *who("b8-0.10", "esau", -0.52, -0.10, PI2 - 0.55), *who("b8-0.10", "jacob", 0.52, -0.10, -PI2 + 0.55), ("b8+0.0", "esau", dict(armR=(-1.2, 0.80), head=(0, 0, -0.6)), 0.35), ("m:for-0.15", "esau", dict(armR=(-0.3, 0.2), head=(0, 0, 0)), 0.3), ("m:for-0.10", "jacob", dict(arms=(-1.3, 0.30), sad=0.4), 0.3), ("m:enough-0.6", "jacob", dict(arms=(-0.4, 0.2)), 0.3), ("m:enough-0.1", "esau", dict(armL=(-1.45, 0.15), joy=1.0), 0.35), *shake("m:enough+0.2", "esau", 4, 0.18, 0.18), ("m:enough+0.9", "jacob", dict(joy=1.0, sad=0.0, head=(-0.08, 0, 0)), 0.3),
        # and it was a hug
        *place("b9-0.10", "out", "jacob", "esau", "k1", "k2", "k3"), *who("b9-0.10", "jacob", 0.20, -0.05, -0.12, joy=0.6, armR=(-0.35, 0.85)), *who("b9-0.10", "esau", -0.24, -0.02, 0.12, joy=0.6, armL=(-0.35, 0.85)), *who("b9-0.10", "k1", -0.85, 0.30, 0.25, s=0.60), *who("b9-0.10", "k2", 0.80, 0.25, -0.25, s=0.66), *who("b9-0.10", "k3", 0.02, 0.85, 0.0, s=0.72), ("m:was-0.15", "jacob", dict(joy=1.0, head=(-0.05, 0, 0.35)), 0.3), ("m:was-0.10", "esau", dict(joy=1.0, head=(-0.05, 0, -0.35)), 0.3), *hop("m:was+0.1", "k1", 4, 0.08, 0.14), *hop("m:was+0.2", "k2", 4, 0.08, 0.14),
        # who would you run to?
        *place("b10-0.10", "out", "pip", "pal"), *pip("b10-0.10", -0.38, -0.35, 0.35, s=0.72), ("b10-0.10", "pal", dict(s=0.62, x=1.65, y=-0.15, z=0.0, face=-PI2 + 0.2), 0.04), ("m:saw-0.15", "pip", dict(face=PI2 - 0.3), 0.25), *run("m:saw+0.0", "pal", 1.65, -0.15, 0.62, -0.25, 1.0, 0.07, 0.14), *run("m:saw+0.15", "pip", -0.38, -0.35, -0.14, -0.30, 0.6, 0.06, 0.14), ("m:saw+1.6", "pip", dict(face=0.15, look=0.2), 0.4), ("m:saw+1.7", "pal", dict(face=-0.25), 0.4),
    ],
    shots=[
        ("m:men-0.12", (0.0, -0.1, 0.94), -90, 3, 3.6, 45, 0.10),
        ("m:years-0.12", (0.0, 0.2, 0.78), -90, 9, 5.0, 45, 0.10),
        ("m:angry-0.12", (0.0, 0.0, 0.88), -90, 4, 3.8, 45, 0.05),
        ("m:ran-0.12", (0.0, 0.0, 0.94), -90, 3, 3.6, 45, 0.05),
        ("m:home-0.12", (0.05, 0.0, 0.74), -90, 5, 4.6, 45, 0.05),
        ("m:sent-0.12", (0.0, 0.0, 0.84), -90, 4, 4.8, 45, 0.05),
        ("m:goats-0.12", (0.10, 0.0, 0.92), -90, 3, 3.6, 45, 0.05),
        ("m:cows-0.12", (0.0, 0.0, 0.50), -90, 6, 3.8, 45, 0.04),
        ("m:camels-0.12", (0.0, 0.0, 0.64), -90, 5, 4.6, 45, 0.04),
        ("m:maybe-0.12", (0.0, 0.0, 0.92), -90, 3, 4.6, 45, 0.04),
        ("b3-0.10", (0.0, 0.0, 0.94), -90, 3, 3.3, 45, 0.05),
        ("b4-0.10", (0.05, 0.2, 0.90), -90, 2, 4.6, 45, 0.06),
        ("m:there-0.12", (0.0, 0.0, 0.94), -90, 3, 3.7, 45, 0.05),
        ("m:all-0.12", (0.0, 0.0, 0.94), -90, 4, 3.6, 45, 0.06),
        ("b5-0.10", (0.0, 0.6, 0.92), -90, 12, 6.0, 45, 0.10),
        ("m:bow-0.10", (0.0, 0.2, 0.86), -90, 6, 4.8, 45, 0.06),
        ("b6-0.10", (0.0, 0.1, 0.72), -90, 8, 4.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.2, 0.86), -90, 4, 4.9, 45, 0.05),
        ("b8-0.10", (0.05, 0.0, 0.94), -90, 3, 3.6, 45, 0.10),
        ("b9-0.10", (0.0, 0.3, 0.88), -90, 7, 4.6, 45, 0.06),
        ("b10-0.10", (0.0, 0.1, 0.86), -90, 4, 4.2, 45, 0.08),
        (None, (0.10, -0.1, 0.52), -90, 9, 4.2, 45, 0.08),
    ],
    sfx=[("m:men+0.0", "crowd_walk.wav", 0.10), ("m:angry+0.0", "stomp.wav", 0.07), ("m:angry+0.4", "stomp.wav", 0.07), ("m:ran+0.0", "zip-up.wav", 0.05), ("m:all+0.0", "crowd_walk.wav", 0.09), ("m:one-0.05", "ding.wav", 0.05), ("m:two-0.05", "ding.wav", 0.05), ("m:seven-0.05", "ding.wav", 0.05), ("b6+0.0", "crowd_walk.wav", 0.05), ("m:hug-0.1", "sparkle.wav", 0.10), ("m:saw+0.1", "boing.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

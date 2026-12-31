"""Little Lamb Stories EP91: Paul's nephew hears the plan (Acts 23:12-24). Family-friendly: a boy speaks up."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(alley=("wl", "h1"), jail=("cl", "br"), fort=("hl",), road=(), bushes=("b1", "b2", "b3"), out=())
WHO = ("boy", "paul", "capt", "cent", "m1", "m2", "m3", "m4", "pip")
THINGS = ("men40", "legA", "legB", "tA", "tB", "horseP", "legsP", "helmC", "helmS", "spearS", "tbl", "bread", "cupA", "torch1", "torch2", "moonP", "starsP", "gleam", "jlight")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    for n in ("legA", "legB"):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.legion_pose(st.A[n]["root"], t, c["look"])
    c = st.state["men40"]
    if c["vis"] > 0.5:
        P.guests_pose(st.A["men40"]["root"], t, c["look"])
    if st.state["horseP"]["vis"] > 0.5:
        P.horse_pose(st.A["horseP"]["root"], t, st.state["horseP"]["look"])
    for i, n in enumerate(("tA", "tB")):
        if st.state[n]["vis"] > 0.5 and st.state[n]["look"] > 0:
            st.A[n]["root"].location.z += 0.05 * abs(math.sin(8.0 * t + 1.1 * i))


def boy(t, x, y, face, **ch):
    return who(t, "boy", x, y, face, **{**dict(s=0.66), **ch})


def cent(t, x, y, face, **ch):
    return who(t, "cent", x, y, face, **{**dict(s=0.88), **ch}) + held(t, "helmS", "cent.robe", 0.0, 0.0, 1.205, 1.0) + held(t, "spearS", "cent.R", 0.0, -0.03, 0.0, 0.85)


def capt(t, x, y, face, **ch):
    k = ch.get("kneel", 0.0)
    return who(t, "capt", x, y, face, **ch) + held(t, "helmC", "capt.robe", 0.0, 0.0, 1.205 - 0.433 * k, 1.0)


def jail(t, k=0.7, bars=False):
    return thing(t, "cl", 0.0, 0.0) + ([(t, "br", dict(vis=0.0), 0.04)] if not bars else thing(t, "br", 0.0, -0.62)) + [(t, "jlight", dict(vis=1.0, x=0.3, y=-0.9, z=1.5, lit=k), 0.04)]


def alley(t):
    return thing(t, "wl", -0.30, -0.35, 0.0, 1.0) + thing(t, "h1", -1.65, 1.30, 0.15, 1.5)


EP = dict(
    slug="nephew", title="THE BOY WHO HEARD THE PLAN", ref="Acts 23",
    verse=["\u201cAnd when Paul\u2019s sister\u2019s son heard\u2026", "he went and entered\u2026 and told Paul.\u201d"],
    verse_ref="ACTS 23:16 (KJV)",
    vo=dict(
        text=("Forty men made a secret plan. And a boy heard it.\n"
              "\"We won't eat,\" they said. \"We won't drink. Not until Paul is dead.\"\n"
              "Paul was locked up with the soldiers. And that boy was his nephew.\n"
              "He could've thought, I'm just a kid. Nobody will listen to me. But he went straight to his uncle, and he told him everything.\n"
              "And Paul called a soldier. \"Take him to the commander. He has something to tell him.\"\n"
              "And the commander took the boy by the hand, and went to a corner, where nobody could hear. \"What is it?\"\n"
              "\"Tomorrow they'll ask you to bring Paul out. Don't do it! Forty men are hiding, and waiting for him!\"\n"
              "And that same night, the commander sent Paul away. With two hundred soldiers. And two hundred spearmen. And seventy horsemen!\n"
              "Four hundred and seventy men got up in the dark. Because one boy spoke up.\n"
              "And the Bible doesn't even tell us his name.\n"
              "Is there something you know, that you should tell somebody?"),
        beats=["Forty men made a", "\"We won't eat,\" they", "Paul was locked up", "He could've thought, I'm", "And Paul called a", "And the commander took", "\"Tomorrow they'll ask you", "And that same night,", "Four hundred and seventy", "And the Bible doesn't", "Is there something you"],
        marks={"boy": "And a boy", "eat": "We won't eat", "drink": "We won't drink", "until": "Not until", "paul": "Paul was locked", "neph": "And that boy", "kid": "I'm just", "listen": "Nobody will", "but": "But he went", "told": "and he told", "called": "And Paul called", "take": "Take him", "hand": "And the comm", "corner": "and went to", "what": "What is it", "tom": "Tomorrow", "dont": "Don't do", "hiding": "Forty men are", "night": "And that same", "s200": "With two hundred", "p200": "And two hundred spear", "h70": "And seventy", "all": "Four hundred", "one": "Because one", "name": "And the Bible", "tell": "Is there"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:night"),
    endcard_at="b10-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("m:told-0.12", "dusk", 0.04), ("m:hand-0.12", "story", 0.04), ("m:hiding-0.12", "dusk", 0.04), ("m:night-0.12", "night", 0.04), ("m:name-0.12", "morning", 0.04), ("b10-0.10", "story", 0.04)],
    labels=[("0.05", "m:boy-0.15", "40 MEN"), ("m:s200-0.05", "m:p200-0.12", "200 SOLDIERS"), ("m:p200-0.05", "m:h70-0.12", "+ 200 SPEARMEN"), ("m:h70-0.05", "m:all-0.15", "+ 70 HORSEMEN"), ("m:all-0.05", "m:one-0.12", "470"), ("m:one-0.05", "m:name-0.15", "1")],
    clip_ok=[(n, "*") for n in THINGS + ("wl", "h1", "cl", "br", "hl", "b1", "b2", "b3")] + [("capt", "boy")],
    touch=[("capt", "boy")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.3, 0.8), (1.7, 4.5, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        boy=dict(preset="boy", robe=(0.30, 0.50, 0.56), hair=(0.18, 0.11, 0.07), brows=True, s=0.0), paul=dict(preset="man4", robe=(0.34, 0.42, 0.50), beard=True, brows=True, s=0.0), capt=dict(preset="man4", robe=(0.62, 0.16, 0.13), beard=False, brows=True, s=0.0), cent=dict(preset="man4", robe=(0.46, 0.26, 0.20), beard=False, brows=True, s=0.0),
        m1=dict(preset="man1", robe=(0.40, 0.30, 0.28), brows=True, s=0.0), m2=dict(preset="man2", robe=(0.34, 0.36, 0.30), brows=True, s=0.0), m3=dict(preset="man3", robe=(0.46, 0.38, 0.26), brows=True, s=0.0), m4=dict(preset="elder", robe=(0.36, 0.28, 0.36), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        wl=dict(kind="house", vis=0.0), h1=dict(kind="house", vis=0.0), cl=dict(kind="cell", vis=0.0), br=dict(kind="bars", vis=0.0), hl=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), b1=dict(kind="bush", vis=0.0), b2=dict(kind="bush", vis=0.0), b3=dict(kind="bush", vis=0.0),
        men40=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 7), (0.42, 8), (0.84, 8), (1.26, 9), (1.68, 8)), s=0.80, gap=0.46)), legA=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 8), (1.32, 9), (1.76, 10), (2.20, 11)), s=0.66, gap=0.44)), legB=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 5), (0.46, 6), (0.92, 7)))),
        tA=dict(kind="horse", vis=0.0), tB=dict(kind="horse", vis=0.0, args=dict(coat="grey")), horseP=dict(kind="horse", vis=0.0, args=dict(war=False)), legsP=dict(kind="riderlegs", vis=0.0, args=dict(robe=(0.34, 0.42, 0.50))), helmC=dict(kind="helmet", vis=0.0), helmS=dict(kind="helmet", vis=0.0), spearS=dict(kind="spear", vis=0.0),
        tbl=dict(kind="plaintable", vis=0.0), bread=dict(kind="bunheap", vis=0.0), cupA=dict(kind="goblet", vis=0.0), torch1=dict(kind="torch", vis=0.0, args=dict(power=16.0, pole=0.88)), torch2=dict(kind="torch", vis=0.0, args=dict(power=16.0, pole=0.88)), moonP=dict(kind="moon", vis=0.0), starsP=dict(kind="stars", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), jlight=dict(kind="glow", vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a secret plan
        *place("0", "road", "m1", "m2", "m3", "m4", things=("men40",)), *thing("0", "men40", 0.0, 0.75), *who("0", "m1", -0.55, -0.15, PI2 - 0.5), *who("0", "m2", 0.50, -0.15, -PI2 + 0.5), *who("0", "m3", -0.02, 0.30, 0.0), *who("0", "m4", -0.02, -0.75, PI, s=0.0), ("0.3", "m1", dict(armL=(-1.4, 0.0), lean=-0.10), 0.3), ("0.9", "m2", dict(lean=-0.10), 0.3), *nod("1.1", "m2", 4), *nod("1.3", "m3", 4),
        *place("m:boy-0.12", "alley", "boy", "m1", "m2"), *thing("m:boy-0.12", "wl", -0.95, 0.70, 0.0, 1.35), ("m:boy-0.12", "h1", dict(vis=0.0), 0.04), *who("m:boy-0.12", "m1", 0.62, 1.55, PI2 - 0.6), *who("m:boy-0.12", "m2", 1.20, 1.60, -PI2 + 0.6), *boy("m:boy-0.12", 0.22, -0.15, PI - 0.7), ("m:boy+0.2", "boy", dict(face=0.10, arms=(-1.2, 0.5), head=(-0.05, 0, 0)), 0.3), ("m:boy+0.9", "boy", dict(armR=(-2.15, -0.40)), 0.3),
        # we won't eat, we won't drink
        *place("b1-0.10", "road", "m1", "m2", "m3", things=("tbl", "bread", "cupA", "men40")), *thing("b1-0.10", "men40", 0.0, 1.35), *thing("b1-0.10", "tbl", 0.0, -0.30, 0.0, 1.05), *thing("b1-0.10", "bread", -0.28, -0.30, 0.0, 0.75, 0.47), *thing("b1-0.10", "cupA", 0.32, -0.30, 0.0, 1.1, 0.545), *who("b1-0.10", "m1", -0.55, 0.22, 0.30, sad=-0.5), *who("b1-0.10", "m2", 0.58, 0.22, -0.30, sad=-0.5), *who("b1-0.10", "m3", 0.0, 0.55, 0.0, sad=-0.5), ("m:eat-0.1", "m1", dict(armL=(-1.35, 0.10)), 0.2), ("m:eat+0.15", "bread", dict(x=-0.95), 0.3), *shake("m:eat+0.2", "m1", 5, 0.22, 0.14), ("m:drink-0.1", "m2", dict(armR=(-1.35, 0.10)), 0.2), ("m:drink+0.15", "cupA", dict(x=1.0), 0.3), *shake("m:drink+0.2", "m2", 5, 0.22, 0.14), ("m:until-0.1", "m3", dict(armR=(-2.4, 0.30)), 0.2), ("m:until+0.0", "m1", dict(armL=(-2.3, 0.35)), 0.25), ("m:until+0.1", "m2", dict(armR=(-2.3, 0.35)), 0.25),
        # Paul was locked up; that boy was his nephew
        *place("b2-0.10", "jail", "paul", "cent", things=("helmS", "spearS", "jlight")), *jail("b2-0.10"), *who("b2-0.10", "paul", -0.38, 0.45, 0.25), *cent("b2-0.10", 0.68, 0.10, -0.25, armR=(-1.0, 0.25)),
        *place("m:neph-0.12", "alley", "boy"), *thing("m:neph-0.12", "wl", 0.55, 1.35, -0.10, 1.35), *thing("m:neph-0.12", "h1", -1.35, 1.65, 0.20, 1.30), *boy("m:neph-0.12", 0.0, -0.20, 0.0, s=0.80), ("m:neph+0.5", "boy", dict(armR=(-2.4, 0.35), joy=0.8, wave=1.0), 0.3),
        # I'm just a kid
        *place("b3-0.10", "alley", "boy", "m1", "m2"), *thing("b3-0.10", "wl", 0.15, 1.75, 0.0, 1.45), ("b3-0.10", "h1", dict(vis=0.0), 0.04), *who("b3-0.10", "m1", -0.60, 0.45, 0.10, s=1.10), *who("b3-0.10", "m2", 0.62, 0.45, -0.10, s=1.10), *boy("b3-0.10", 0.0, -0.20, 0.0, sad=0.7), ("m:kid-0.1", "boy", dict(head=(-0.30, 0, 0.6)), 0.35), ("m:kid+0.6", "boy", dict(head=(-0.30, 0, -0.6)), 0.4), ("m:listen-0.05", "boy", dict(head=(0.30, 0, 0), arms=(-0.8, 0.6)), 0.4),
        *place("m:but-0.12", "alley", "boy"), *thing("m:but-0.12", "wl", 0.55, 1.35, -0.10, 1.35), *thing("m:but-0.12", "h1", -1.35, 1.65, 0.20, 1.30), *boy("m:but-0.12", -0.75, -0.20, PI2 * 0.95, s=0.72), *run("m:but-0.05", "boy", -0.75, -0.20, 1.05, -0.20, 1.9, 0.10, 0.12),
        *place("m:told-0.12", "jail", "boy", "paul", things=("jlight",)), *jail("m:told-0.12"), *who("m:told-0.12", "paul", 0.32, 0.10, -PI2 + 0.45, kneel=0.70, head=(0.05, 0.15, 0)), *boy("m:told-0.12", -0.36, -0.05, PI2 - 0.45, s=0.72, armL=(-1.5, 0.15), head=(-0.1, 0, 0)), *[(f"m:told+{0.3 + 0.35 * i:.2f}", "boy", dict(armL=(-1.9 if i % 2 else -1.2, 0.2), armR=(-1.2 if i % 2 else -1.8, 0.3)), 0.3) for i in range(6)], ("m:told+0.9", "paul", dict(arms=(-0.8, 0.5)), 0.3),
        # take him to the commander
        *place("b4-0.10", "jail", "boy", "paul", "cent", things=("jlight", "helmS", "spearS")), *jail("b4-0.10"), *who("b4-0.10", "paul", -0.62, 0.15, PI2 - 0.45), *boy("b4-0.10", -0.02, -0.25, PI2 - 0.7), *cent("b4-0.10", 0.62, 0.15, -PI2 + 0.45, armR=(-1.0, 0.25)), ("m:called-0.05", "paul", dict(armL=(-2.3, 0.35)), 0.3), ("m:take-0.1", "paul", dict(armL=(-1.4, 0.30)), 0.35), ("m:take+0.3", "cent", dict(head=(0.30, 0, 0)), 0.3), ("m:take+1.2", "cent", dict(head=(0, 0, 0)), 0.3), *nod("m:take+2.6", "cent", 3),
        # by the hand, to a corner
        *place("m:hand-0.12", "fort", "boy", "capt", "cent", things=("helmC", "helmS", "spearS")), *thing("m:hand-0.12", "hl", 0.0, -0.55), *cent("m:hand-0.12", 0.95, 0.75, -0.6, armR=(-1.0, 0.25)), *capt("m:hand-0.12", 0.25, 0.0, -PI2 + 0.35, armR=(0.45, 0.05)), *boy("m:hand-0.12", 0.73, 0.04, -PI2 + 0.35, armR=(-1.9, 0.0)), *run("m:hand+0.2", "capt", 0.25, 0.0, -0.42, 0.0, 2.4, 0.04, 0.24), *run("m:hand+0.2", "boy", 0.73, 0.04, 0.06, 0.04, 2.4, 0.03, 0.24),
        *place("m:what-0.35", "fort", "boy", "capt", things=("helmC",)), *thing("m:what-0.35", "hl", 0.75, -0.75), *capt("m:what-0.35", -0.36, 0.0, PI2 - 0.45, kneel=0.70, head=(0.05, 0, 0)), *boy("m:what-0.35", 0.34, -0.10, -PI2 + 0.45, s=0.72), ("m:what-0.10", "capt", dict(head=(0.05, 0.22, 0)), 0.25),
        # don't do it!
        ("m:tom-0.1", "boy", dict(armR=(-1.4, 0.3)), 0.3), ("m:tom+0.9", "boy", dict(armR=(-0.6, 0.3), armL=(-1.5, 0.4)), 0.3), ("m:dont-0.1", "boy", dict(arms=(-1.7, 0.45)), 0.2), *shake("m:dont+0.0", "boy", 6, 0.30, 0.13), *hop("m:dont+0.0", "boy", 2, 0.06, 0.13),
        *place("m:hiding-0.12", "bushes", "m1", "m2", "m3", things=("men40",)), *thing("m:hiding-0.12", "b1", -0.62, 0.0, 0.0, 1.35), *thing("m:hiding-0.12", "b2", 0.62, 0.0, 0.5, 1.35), *thing("m:hiding-0.12", "b3", 0.0, -0.10, 1.0, 1.35), *thing("m:hiding-0.12", "men40", 0.0, 1.10, 0.0, 0.92), *who("m:hiding-0.12", "m1", -0.62, 0.45, 0.2, z=-0.75), *who("m:hiding-0.12", "m2", 0.05, 0.50, 0.0, z=-0.75), *who("m:hiding-0.12", "m3", 0.68, 0.45, -0.2, z=-0.75), ("m:hiding+0.1", "m1", dict(z=-0.22), 0.3), ("m:hiding+0.35", "m2", dict(z=-0.22), 0.3), ("m:hiding+0.6", "m3", dict(z=-0.22), 0.3), ("m:hiding+1.1", "m1", dict(head=(0, 0, 0.6)), 0.3), ("m:hiding+1.3", "m3", dict(head=(0, 0, -0.6)), 0.3), ("m:hiding+1.9", "m1", dict(z=-0.60), 0.2), ("m:hiding+1.95", "m2", dict(z=-0.60), 0.2), ("m:hiding+2.0", "m3", dict(z=-0.60), 0.2),
        # that same night
        ("m:night-0.12", "fill", dict(lit=2.2), 0.04), ("m:name-0.12", "fill", dict(lit=1.0), 0.04),
        *place("m:night-0.12", "road", "paul", "capt", things=("helmC", "horseP", "legsP", "torch1", "moonP", "starsP")), *thing("m:night-0.12", "starsP", 0.0, 3.7), *thing("m:night-0.12", "moonP", 0.80, 3.5, 0.0, 0.8, 2.75), *thing("m:night-0.12", "torch1", -0.95, 0.70, 0.0, 1.3, 0.9), *thing("m:night-0.12", "horseP", 0.30, 0.20, 0.85, 1.0, look=0.0), ("m:night-0.12", "paul", dict(vis=1.0, hold="horseP.robe", x=0.0, y=0.10, z=0.80, s=0.95, kneel=0.8, face=0.0, arms=(-0.75, 0.12)), 0.04), *held("m:night-0.12", "legsP", "horseP.robe", 0.0, 0.10, 0.14, 1.0), *capt("m:night-0.12", -0.62, 0.0, PI2 - 0.55, armL=(-1.5, 0.35)), ("m:night+1.0", "capt", dict(armL=(-2.6, 0.2)), 0.3), ("m:night+1.4", "horseP", dict(look=0.35), 0.3),
        *place("m:s200-0.12", "road", things=("legB", "torch1", "torch2", "starsP")), ("m:s200-0.12", "paul", dict(hold=None), 0.04), *thing("m:s200-0.12", "starsP", 0.0, 3.7), *thing("m:s200-0.12", "legB", 0.0, 0.25, look=1.0), *thing("m:s200-0.12", "torch1", -0.72, -0.10, 0.0, 1.3, 1.1), *thing("m:s200-0.12", "torch2", 0.80, 0.00, 0.0, 1.3, 1.1),
        *place("m:p200-0.12", "road", things=("legA", "torch1", "torch2", "starsP")), *thing("m:p200-0.12", "starsP", 0.0, 3.9), *thing("m:p200-0.12", "legA", 0.0, 0.40, look=1.0), *thing("m:p200-0.12", "torch1", -1.05, 0.05, 0.0, 1.3, 1.1), *thing("m:p200-0.12", "torch2", 1.05, 0.05, 0.0, 1.3, 1.1),
        *place("m:h70-0.12", "road", "capt", "cent", things=("tA", "tB", "horseP", "torch1", "torch2", "starsP")), *thing("m:h70-0.12", "starsP", 0.0, 3.7), *thing("m:h70-0.12", "tA", -0.62, 0.35, 0.25, 1.0, look=1.0), *thing("m:h70-0.12", "tB", 0.66, 0.40, -0.25, 1.0, look=1.0), *thing("m:h70-0.12", "horseP", 0.02, 1.05, 0.0, 1.0, look=0.0), ("m:h70-0.12", "capt", dict(s=0.0), 0.04), ("m:h70-0.12", "cent", dict(s=0.0), 0.04), *thing("m:h70-0.12", "torch1", -1.15, 0.10, 0.0, 1.3, 1.0), *thing("m:h70-0.12", "torch2", 1.18, 0.10, 0.0, 1.3, 1.0),
        # because one boy spoke up
        *place("m:all-0.12", "road", things=("legA", "torch1", "torch2", "starsP", "tA", "tB")), *thing("m:all-0.12", "starsP", 0.0, 4.0), *thing("m:all-0.12", "legA", 0.0, 0.75, look=1.0), *thing("m:all-0.12", "tA", -0.95, 0.15, 0.15, 0.85, look=1.0), *thing("m:all-0.12", "tB", 0.95, 0.15, -0.15, 0.85, look=1.0), *thing("m:all-0.12", "torch1", -0.42, 0.25, 0.0, 1.2, 1.0), *thing("m:all-0.12", "torch2", 0.42, 0.25, 0.0, 1.2, 1.0),
        *place("m:one-0.12", "road", "boy", things=("starsP", "torch1", "gleam", "moonP")), *thing("m:one-0.12", "starsP", 0.0, 3.7), *thing("m:one-0.12", "moonP", 0.70, 3.5, 0.0, 0.8, 2.6), *thing("m:one-0.12", "torch1", -0.72, 0.30, 0.0, 1.3, 0.9), *boy("m:one-0.12", 0.0, -0.15, 0.0, s=0.80, joy=0.6), ("m:one-0.12", "gleam", dict(vis=0.0), 0.04), ("m:one+0.6", "boy", dict(armR=(-2.4, 0.35), joy=1.0, wave=1.0), 0.3),
        # his name
        *place("m:name-0.12", "alley", "boy"), *thing("m:name-0.12", "wl", 0.60, 1.55, -0.10, 1.35), *thing("m:name-0.12", "h1", -1.30, 1.85, 0.20, 1.30), *boy("m:name-0.12", -0.10, -0.10, PI - 0.35, s=0.76), *run("m:name+0.0", "boy", -0.10, -0.10, 0.18, 0.55, 2.4, 0.05, 0.20), ("m:name+2.2", "boy", dict(face=0.2), 0.3),
        # something you know
        *place("b10-0.10", "road", "pip", "boy"), *pip("b10-0.10", -0.36, -0.42, PI2 - 0.45, s=0.72), *boy("b10-0.10", 0.42, -0.30, -PI2 + 0.45, s=0.72, armR=(-1.5, 0.1), kneel=0.4), *nod("b10+0.6", "boy", 4), ("b10+1.8", "pip", dict(face=0.10, look=0.2), 0.45), ("b10+2.0", "boy", dict(face=0.0, armR=(-0.3, 0.2), joy=1.0), 0.4),
    ],
    shots=[
        ("m:boy-0.12", (0.0, 0.0, 0.88), -90, 7, 4.6, 45, 0.10),
        ("b1-0.10", (0.12, 0.1, 0.66), -90, 6, 3.7, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.84), -90, 6, 4.4, 45, 0.06),
        ("m:neph-0.12", (0.10, 0.2, 0.92), -90, 5, 4.4, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 0.68), -90, 5, 3.4, 45, 0.05),
        ("m:but-0.12", (0.0, 0.0, 0.84), -90, 5, 4.4, 45, 0.10),
        ("m:told-0.12", (0.0, 0.0, 0.72), -90, 5, 4.4, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.72), -90, 5, 3.6, 45, 0.06),
        ("m:hand-0.12", (0.0, 0.0, 0.84), -90, 5, 4.5, 45, 0.06),
        ("m:what-0.35", (0.05, 0.0, 0.86), -90, 6, 4.6, 45, 0.08),
        ("m:hiding-0.12", (0.0, 0.0, 0.74), -90, 5, 3.6, 45, 0.08),
        ("m:night-0.12", (0.0, 0.0, 0.74), -90, 6, 4.4, 45, 0.06),
        ("m:s200-0.12", (0.0, 0.1, 1.00), -90, 4, 4.8, 45, 0.06),
        ("m:p200-0.12", (0.0, 0.0, 0.96), -90, 5, 4.2, 45, 0.05),
        ("m:h70-0.12", (0.0, 0.3, 0.94), -90, 10, 5.4, 45, 0.06),
        ("m:all-0.12", (0.0, 0.1, 0.88), -90, 6, 4.8, 45, 0.05),
        ("m:one-0.12", (0.0, 0.4, 0.94), -90, 13, 6.0, 45, 0.08),
        ("m:name-0.12", (0.0, 0.0, 0.72), -90, 5, 3.5, 45, 0.06),
        ("b10-0.10", (0.05, 0.2, 0.74), -90, 6, 4.4, 45, 0.06),
        (None, (0.02, 0.0, 0.62), -90, 8, 4.2, 45, 0.08),
    ],
    sfx=[("m:eat+0.1", "clonk.wav", 0.06), ("m:drink+0.1", "clink.wav", 0.06), ("m:but+0.0", "zip-up.wav", 0.05), ("m:dont-0.05", "stomp.wav", 0.06), ("m:hiding+0.1", "boing.wav", 0.04), ("m:s200-0.05", "crowd_walk.wav", 0.09), ("m:p200-0.05", "crowd_walk.wav", 0.10), ("m:h70-0.05", "crowd_walk.wav", 0.10), ("m:one-0.05", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

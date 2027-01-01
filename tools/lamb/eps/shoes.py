"""Little Lamb Stories EP105: the neighbors with the old shoes (Joshua 9). Family-friendly: a funny trick with moldy bread, and a promise that is kept."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(home=("h1", "h2"), field=(), camp=("ct1", "ct2", "ct3"), room=("house", "tabl"), out=())
WHO = ("n1", "n2", "n3", "n4", "josh", "m1", "m2", "m3", "pip")
THINGS = ("shoes", "bread", "sackP", "ass", "stf", "stf2", "guests", "wood", "wskin", "jar", "puffA", "shoesB", "breadB", "ropeX")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["guests"]["vis"] > 0.5:
        st.P.guests_pose(st.A["guests"]["root"], t, st.state["guests"]["look"])


def homes(t, y=2.7):
    return thing(t, "h1", -1.15, y, 0.20, 1.35) + thing(t, "h2", 1.25, y + 0.1, -0.25, 1.35)


def camp(t):
    return thing(t, "ct1", -1.15, 2.05, 0.25, 0.95) + thing(t, "ct2", 0.25, 2.55, 0.0, 0.95) + thing(t, "ct3", 1.55, 2.05, -0.25, 0.95)


def room(t):
    return thing(t, "house", 0.0, 0.80) + thing(t, "tabl", 0.0, 0.10)


def n(t, i, x, y, face, **ch):
    return who(t, f"n{i}", x, y, face, **ch)


def josh(t, x, y, face, **ch):
    return who(t, "josh", x, y, face, **ch)


def meet(t, **ch):
    """The travelers on the left, Joshua on the right, the camp behind them."""
    return camp(t) + n(t, 1, -0.42, -0.05, PI2 - 0.45, **ch) + n(t, 2, -0.86, 0.45, PI2 - 0.35, s=0.88) + josh(t, 0.50, -0.05, -PI2 + 0.45) + who(t, "m1", 0.88, 0.50, -PI2 + 0.35, s=0.88)


def shakehands(t):
    """Both right arms go up and down together: the deal is made."""
    return tuple((f"{t}+{0.17 * k:.2f}", w, dict([(a, (-1.45 - (0.16 if k % 2 == 0 else 0.0), 0.05))]), 0.16) for k in range(5) for w, a in (("josh", "armR"), ("n1", "armL")))


EP = dict(
    slug="shoes", title="OLD SHOES ON PURPOSE", ref="Joshua 9",
    verse=["\u201cWe have sworn unto them", "by the LORD God of Israel: now therefore", "we may not touch them.\u201d"],
    verse_ref="JOSHUA 9:19 (KJV)",
    vo=dict(
        text=("They put on their oldest shoes. On purpose. And they packed moldy bread.\n"
              "They lived close by. And they were so scared of Joshua. So they made a plan.\n"
              "Old sacks. Old clothes. Old shoes, with patches. And bread that was dry, and green.\n"
              "And they went to Joshua. \"We come from so far away!\" they said. \"Look! This bread was hot, when we left home!\"\n"
              "\"Let's make a deal. Promise that you won't hurt us.\"\n"
              "And Joshua's men looked at the bread. But they forgot one thing. They didn't ask God. And Joshua promised.\n"
              "And three days later, he found out. They were his neighbors!\n"
              "And everybody was mad. But the leaders said, \"We gave our word, in front of God. So we won't touch them.\"\n"
              "So the neighbors had to carry the wood, and the water. But they were safe.\n"
              "Have you ever kept a promise, that was really hard to keep?"),
        beats=["They put on their", "They lived close by.", "Old sacks. Old clothes.", "And they went to", "\"Let's make a deal.", "And Joshua's men looked", "And three days later,", "And everybody was mad.", "So the neighbors had", "Have you ever kept"],
        marks={"purpose": "On purpose", "moldy": "And they packed", "scared": "And they were so", "plan": "So they made", "sacks": "Old sacks", "clothes": "Old clothes", "shoes": "Old shoes, with", "bread": "And bread that", "green": "and green", "went": "And they went", "far": "\"We come from", "look": "\"Look! This", "hot": "was hot", "deal": "\"Let's make", "prom": "Promise that", "looked": "looked at the", "forgot": "But they forgot", "ask": "They didn't ask", "promised": "And Joshua promised", "days": "And three days", "neigh": "They were his", "mad": "And everybody was", "leaders": "But the leaders", "word": "\"We gave our", "touch": "So we won't", "wood": "had to carry", "water": "and the water", "safe": "But they were safe", "keep": "hard to keep"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:leaders"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "dusk", 0.04), ("m:plan-0.12", "story", 0.04), ("m:forgot-0.12", "dusk", 0.04), ("b6-0.10", "morning", 0.04), ("m:mad-0.12", "story", 0.04)],
    labels=[("m:days+0.1", "m:neigh-0.25", "3 DAYS LATER")],
    clip_ok=[(k, "*") for k in THINGS + ("h1", "h2", "ct1", "ct2", "ct3", "house", "tabl")],
    touch=[("n1", "n2"), ("n2", "n3"), ("josh", "m1"), ("m1", "m2")],
    set=dict(road=False, desert=True, hills=0, stones=1, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62, mat="sand")), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50, mat="sand")), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66, mat="sand"))]),
    cast=dict(
        n1=dict(preset="man4", robe=(0.58, 0.44, 0.28), hair=(0.14, 0.09, 0.06), beard=True, sash=(0.40, 0.26, 0.16), brows=True, s=0.0), n2=dict(preset="man1", robe=(0.46, 0.40, 0.36), cloth=(0.70, 0.58, 0.42), brows=True, s=0.0), n3=dict(preset="man2", robe=(0.52, 0.34, 0.26), brows=True, s=0.0), n4=dict(preset="woman3", robe=(0.52, 0.42, 0.34), s=0.0),
        josh=dict(preset="man4", robe=(0.62, 0.26, 0.18), hair=(0.22, 0.13, 0.08), beard=True, brows=True, s=0.0), m1=dict(preset="man3", robe=(0.34, 0.42, 0.50), brows=True, s=0.0), m2=dict(preset="man1", robe=(0.40, 0.48, 0.34), brows=True, s=0.0), m3=dict(preset="elder", robe=(0.52, 0.40, 0.52), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), ct1=dict(kind="camptent", vis=0.0), ct2=dict(kind="camptent", vis=0.0, args=dict(col=(0.42, 0.30, 0.22))), ct3=dict(kind="camptent", vis=0.0), house=dict(kind="openhouse", vis=0.0, args=dict(w=3.7, d=2.2, h=1.90, hole=False)), tabl=dict(kind="plaintable", vis=0.0),
        shoes=dict(kind="oldshoes", vis=0.0), shoesB=dict(kind="oldshoes", vis=0.0), bread=dict(kind="moldbread", vis=0.0), breadB=dict(kind="moldbread", vis=0.0), sackP=dict(kind="patchsack", vis=0.0), ass=dict(kind="packass", vis=0.0), stf=dict(kind="staff", vis=0.0), stf2=dict(kind="staff", vis=0.0), guests=dict(kind="guests", vis=0.0),
        wood=dict(kind="sticks", vis=0.0, args=dict(count=7, L=0.62)), wskin=dict(kind="waterskin", vis=0.0), jar=dict(kind="jar", vis=0.0), puffA=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.4, count=24, size=0.3)), ropeX=dict(kind="torch", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # they put on their oldest shoes, on purpose
        *place("0", "room", things=("shoes", "bread", "sackP")), *room("0"), *thing("0", "shoes", 0.0, -0.02, 0.25, 1.25, 0.458), *thing("0", "sackP", 0.44, 0.16, 0.0, 0.85, 0.44), *thing("0", "bread", -0.42, 0.02, 0.0, 0.0, 0.44), ("m:purpose-0.1", "shoes", dict(z=0.56, rz=-0.25), 0.18), ("m:purpose+0.1", "shoes", dict(z=0.458), 0.16), ("m:moldy+0.2", "bread", dict(s=1.15), 0.25),
        # they lived close by, and they were scared of Joshua
        *place("b1-0.10", "home", "n1", "n2", "n3"), *homes("b1-0.10"), *n("b1-0.10", 1, 0.0, -0.05, 0.0, sad=0.8, arms=(-1.25, -0.40)), *n("b1-0.10", 2, -0.66, 0.15, 0.25, sad=0.8, arms=(-1.6, -0.35)), *n("b1-0.10", 3, 0.66, 0.15, -0.25, sad=0.8, arms=(-1.25, -0.40)), ("b1+0.5", "n1", dict(armL=(-1.5, 0.9)), 0.35), *[(f"m:scared+{0.1 + 0.10 * i:.2f}", k, dict(rz=0.05 if (i + j) % 2 else -0.05), 0.09) for i in range(14) for j, k in enumerate(("n1", "n2", "n3"))], *[(f"m:scared+1.55", k, dict(rz=0.0), 0.1) for k in ("n1", "n2", "n3")],
        *place("m:plan-0.12", "home", "n1", "n2", "n3"), *homes("m:plan-0.12"), *n("m:plan-0.12", 1, 0.0, 0.10, 0.0, joy=0.8, armR=(-2.6, 0.2)), *n("m:plan-0.12", 2, -0.62, -0.15, PI2 - 0.55, joy=0.6), *n("m:plan-0.12", 3, 0.62, -0.15, -PI2 + 0.55, joy=0.6), *nod("m:plan+0.5", "n2", 4), *nod("m:plan+0.6", "n3", 4), ("m:plan+0.7", "n1", dict(armR=(-1.2, -0.35), armL=(-1.2, -0.35), head=(0.2, 0, 0)), 0.35),
        # old sacks, old clothes, old shoes, moldy bread
        *place("b2-0.10", "room", "n1", things=("sackP",)), *room("b2-0.10"), *n("b2-0.10", 1, 0.0, 0.62, 0.0, joy=0.7, arms=(-1.35, 0.0)), *thing("b2-0.10", "sackP", 0.0, 0.05, 0.0, 0.0, 0.44), ("b2+0.05", "sackP", dict(s=1.15), 0.2), *hop("b2+0.05", "sackP", 1, 0.06, 0.12, 0.44),
        *place("m:clothes-0.12", "home", "n1", "n2"), *homes("m:clothes-0.12"), *n("m:clothes-0.12", 1, -0.36, 0.0, 0.0, arms=(-0.9, 0.85)), *n("m:clothes-0.12", 2, 0.40, 0.0, 0.0, arms="hips"), ("m:clothes+0.5", "n1", dict(face=0.7), 0.3), ("m:clothes+0.9", "n1", dict(face=-0.4), 0.35), ("m:clothes+0.6", "n2", dict(face=-0.7), 0.3),
        *place("m:shoes-0.12", "room", things=("shoes",)), *room("m:shoes-0.12"), *thing("m:shoes-0.12", "shoes", 0.0, -0.02, 0.45, 1.45, 0.461), ("m:shoes+0.1", "shoes", dict(rz=-0.35), 2.2),
        *place("m:bread-0.12", "room", "n1", things=("bread", "breadB")), *room("m:bread-0.12"), *n("m:bread-0.12", 1, 0.0, 0.62, 0.0, head=(0.25, 0, 0), arms=(-0.9, 0.2)), *thing("m:bread-0.12", "bread", -0.14, 0.0, 0.0, 1.35, 0.44), *thing("m:bread-0.12", "breadB", 0.24, 0.05, 1.8, 1.15, 0.44), ("m:green-0.1", "n1", dict(lean=0.16, armR=(-2.1, -0.40), sad=0.8, head=(-0.1, 0, 0.4)), 0.25),
        # and they went to Joshua
        *place("b3-0.10", "camp", "n1", "n2", "n3", things=("ass", "stf")), *camp("b3-0.10"), *thing("b3-0.10", "ass", -1.05, 0.55, PI2 - 0.5, 0.92), *n("b3-0.10", 1, -0.50, -0.10, PI2 - 0.4, lean=-0.12), *held("b3-0.10", "stf", "n1.L", 0.0, -0.02, 0.0, 0.92), *n("b3-0.10", 2, 0.12, 0.62, PI2 - 0.5, s=0.86, lean=-0.12), *n("b3-0.10", 3, -0.62, 1.0, PI2 - 0.4, s=0.0), *run("b3+0.0", "n1", -0.50, -0.10, 0.34, -0.10, 2.0, 0.03, 0.28), ("b3+0.0", "ass", dict(x=-0.35), 2.0), ("b3+0.0", "n2", dict(x=0.62), 2.0),
        *place("m:far-0.12", "camp", "n1", "n2", "josh", "m1", things=("stf",)), *meet("m:far-0.12", lean=-0.10, sad=0.5), *held("m:far-0.12", "stf", "n1.L", 0.0, -0.02, 0.0, 0.92), ("m:far+0.4", "n1", dict(armR=(-1.6, 1.2)), 0.35), ("m:far+1.4", "n1", dict(armR=(-1.8, -0.35), head=(0.1, 0.15, 0)), 0.35), ("m:far+1.2", "josh", dict(head=(0, 0.15, 0)), 0.3),
        *place("m:look-0.12", "camp", "n1", "josh", things=("bread", "puffA")), *camp("m:look-0.12"), *n("m:look-0.12", 1, -0.42, 0.0, PI2 - 0.50, armL=(-1.45, 0.15), armR=(-1.45, -0.15)), *josh("m:look-0.12", 0.46, 0.0, -PI2 + 0.50, head=(0.12, 0, 0)), *thing("m:look-0.12", "bread", 0.0, -0.40, 0.0, 1.0, 0.76, hold="n1.robe"), ("m:look-0.12", "puffA", dict(vis=0.0), 0.04), ("m:hot-0.1", "n1", dict(head=(-0.1, 0, 0), joy=0.5), 0.3), ("m:hot+0.3", "josh", dict(lean=0.12, head=(0.0, 0.1, 0.35)), 0.3),
        # let's make a deal
        *place("b4-0.10", "camp", "n1", "n2", "josh", "m1"), *meet("b4-0.10", arms=(-1.1, 0.5), joy=0.4), ("m:prom-0.1", "n1", dict(kneel=0.85, arms="pray", joy=0.0, sad=0.6), 0.45), ("m:prom+0.2", "n2", dict(kneel=0.85, arms="pray"), 0.45),
        # Joshua's men looked at the bread
        *place("b5-0.10", "camp", "josh", "m1", "m2", things=("bread",)), *camp("b5-0.10"), *josh("b5-0.10", 0.0, 0.10, 0.0, arms=(-1.25, -0.25), head=(0.25, 0, 0)), *thing("b5-0.10", "bread", 0.0, -0.40, 0.0, 1.0, 0.80, hold="josh.robe"), *who("b5-0.10", "m1", -0.66, 0.0, PI2 - 0.6, lean=-0.14, head=(0.25, 0, 0)), *who("b5-0.10", "m2", 0.66, 0.0, -PI2 + 0.6, lean=-0.14, head=(0.25, 0, 0)), *nod("m:looked+0.4", "m1", 4), *nod("m:looked+0.5", "m2", 4),
        *place("m:forgot-0.12", "camp", "josh"), *camp("m:forgot-0.12"), *josh("m:forgot-0.12", 0.0, 0.0, 0.0, armR=(-2.05, -0.35)), ("m:forgot+0.8", "josh", dict(head=(0, 0, 0.4)), 0.35), ("m:ask-0.05", "josh", dict(armR=(-0.4, 0.2), head=(-0.1, 0, 0)), 0.35), *shake("m:ask+0.6", "josh", 5, 0.24, 0.14),
        *place("m:promised-0.12", "camp", "n1", "n2", "josh", "m1"), *camp("m:promised-0.12"), *n("m:promised-0.12", 1, -0.378, -0.05, PI2 - 0.10, head=(0, 0, -0.40)), *n("m:promised-0.12", 2, -0.88, 0.45, PI2 - 0.35, s=0.88), *josh("m:promised-0.12", 0.378, -0.05, -PI2 + 0.10, head=(0, 0, 0.40)), *who("m:promised-0.12", "m1", 0.88, 0.50, -PI2 + 0.35, s=0.88), ("m:promised-0.05", "josh", dict(armR=(-1.45, 0.05)), 0.35), ("m:promised-0.05", "n1", dict(armR="down", armL=(-1.45, 0.05)), 0.35), ("m:promised+0.45", "n1", dict(joy=1.0), 0.25), *shakehands("m:promised+0.42"),
        # three days later: they were his neighbors!
        *place("b6-0.10", "home", "josh", "m1"), *homes("b6-0.10"), *josh("b6-0.10", -0.80, 0.0, PI2 - 0.4), *who("b6-0.10", "m1", -1.45, 0.55, PI2 - 0.4, s=0.0), *run("b6+0.0", "josh", -0.80, 0.0, -0.20, 0.0, 1.8, 0.04, 0.22), ("m:days+1.9", "josh", dict(lean=0.10, arms=(-0.9, 0.7)), 0.25), ("b6-0.05", "m1", dict(s=0.0), 0.04), *n("m:neigh-0.35", 1, 0.55, 0.20, -0.25, s=0.0),
        *place("m:neigh-0.12", "home", "josh", "n1", "n4"), *homes("m:neigh-0.12", 2.2), *josh("m:neigh-0.12", -0.50, -0.10, PI2 - 0.5, lean=0.12, arms=(-1.7, 0.7)), *n("m:neigh-0.12", 1, 0.40, 0.25, -0.35, joy=0.5, armL=(-2.4, 0.3)), *n("m:neigh-0.12", 4, 0.84, 0.75, -0.3, s=0.84), *[(f"m:neigh+{0.15 + 0.2 * i:.2f}", "n1", dict(armL=(-2.6 if i % 2 else -2.2, 0.35)), 0.18) for i in range(5)],
        *place("m:mad-0.12", "camp", "josh", "m2", things=("guests",)), *camp("m:mad-0.12"), *thing("m:mad-0.12", "guests", 0.0, 0.55), ("m:mad-0.12", "guests", dict(look=1.0), 0.04), *josh("m:mad-0.12", 0.0, -0.30, PI, arms=(-1.3, 0.9)), ("m:mad-0.05", "m2", dict(s=0.0), 0.04),
        # we gave our word
        *place("m:leaders-0.12", "camp", "josh", "m1", "m3"), *camp("m:leaders-0.12"), ("m:leaders-0.12", "guests", dict(look=0.0), 0.04), *josh("m:leaders-0.12", 0.0, -0.05, 0.0), *who("m:leaders-0.12", "m1", -0.64, 0.25, 0.1, s=0.88), *who("m:leaders-0.12", "m3", 0.64, 0.25, -0.1, s=0.88), ("m:word-0.1", "josh", dict(armR=(-1.25, -0.40), head=(-0.05, 0, 0)), 0.35), ("m:word+1.6", "josh", dict(armL=(-2.7, 0.2), head=(-0.3, 0, 0)), 0.4), ("m:touch-0.1", "josh", dict(arms=(-0.9, 0.8), head=(0, 0, 0)), 0.35), *shake("m:touch+0.3", "josh", 4, 0.2, 0.14), *shake("m:touch+0.35", "m1", 4, 0.2, 0.14),
        # the wood and the water
        *place("b8-0.10", "camp", "n1", "n2", "n4", things=("wood", "jar")), *camp("b8-0.10"), *n("b8-0.10", 1, -0.95, -0.05, PI2 - 0.35, arms=(-1.25, -0.10), lean=0.06), *thing("b8-0.10", "wood", 0.0, -0.38, 0.0, 1.1, 0.70, hold="n1.robe"), *n("b8-0.10", 4, -1.15, 0.62, PI2 - 0.35, s=0.86, armR=(-2.7, -0.15), armL=(-2.7, -0.15)), *thing("b8-0.10", "jar", 0.0, 0.0, 0.0, 0.62, 1.24, hold="n4.robe"), ("b8-0.05", "n2", dict(s=0.0), 0.04), *run("b8+0.0", "n1", -0.95, -0.05, 0.42, -0.05, 3.6, 0.03, 0.26), *run("b8+0.05", "n4", -1.15, 0.62, 0.62, 0.62, 4.2, 0.03, 0.26),
        *place("m:safe-0.12", "home", "n1", "n4", "n3"), *homes("m:safe-0.12"), *n("m:safe-0.12", 1, -0.34, 0.0, 0.2, joy=1.0, armL=(-1.3, 0.55)), *n("m:safe-0.12", 4, 0.34, 0.0, -0.2, s=0.88, joy=1.0), ("m:safe-0.05", "n3", dict(s=0.0), 0.04), *hop("m:safe+0.3", "n1", 2, 0.06, 0.14), *hop("m:safe+0.4", "n4", 2, 0.06, 0.14),
        # have you ever kept a promise that was hard to keep?
        *place("b9-0.10", "home", "pip", things=("shoesB",)), *homes("b9-0.10"), *thing("b9-0.10", "shoesB", 0.46, -0.30, -0.35, 1.3), *pip("b9-0.10", -0.22, -0.45, PI2 - 0.4, s=0.74, head=(0.15, 0, 0)), ("b9+0.8", "pip", dict(face=0.05, head=(0, 0, 0)), 0.4), *nod("m:keep-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.62), -90, 10, 3.4, 45, 0.10),
        ("m:plan-0.12", (0.0, 0.0, 0.94), -90, 4, 4.8, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.94), -90, 5, 4.7, 45, 0.06),
        ("m:clothes-0.12", (0.0, 0.2, 0.78), -90, 6, 3.2, 45, 0.06),
        ("m:shoes-0.12", (0.0, 0.0, 0.90), -90, 4, 3.9, 45, 0.05),
        ("m:bread-0.12", (0.0, 0.0, 0.58), -90, 12, 2.3, 45, 0.10),
        ("b3-0.10", (0.0, 0.2, 0.76), -90, 6, 3.0, 45, 0.06),
        ("m:far-0.12", (-0.05, 0.1, 0.94), -90, 6, 4.9, 45, 0.05),
        ("m:look-0.12", (0.0, 0.0, 0.94), -90, 5, 4.8, 45, 0.06),
        ("b4-0.10", (0.0, 0.0, 0.90), -90, 4, 3.7, 45, 0.06),
        ("b5-0.10", (0.0, 0.0, 0.90), -90, 5, 4.7, 45, 0.05),
        ("m:forgot-0.12", (0.0, 0.0, 0.94), -90, 5, 4.4, 45, 0.06),
        ("m:promised-0.12", (0.0, 0.0, 0.94), -90, 3, 3.3, 45, 0.08),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 5, 4.8, 45, 0.05),
        ("m:neigh-0.12", (0.0, 0.1, 0.96), -90, 5, 4.8, 45, 0.05),
        ("m:mad-0.12", (0.05, 0.1, 0.94), -90, 5, 4.7, 45, 0.05),
        ("m:leaders-0.12", (0.0, 0.2, 0.96), -90, 8, 4.9, 45, 0.06),
        ("b8-0.10", (0.0, 0.0, 0.94), -90, 4, 4.5, 45, 0.08),
        ("m:safe-0.12", (0.0, 0.1, 0.94), -90, 6, 4.9, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.90), -90, 5, 4.0, 45, 0.06),
        (None, (0.08, 0.0, 0.54), -90, 9, 3.6, 45, 0.08),
    ],
    sfx=[("m:purpose+0.2", "clonk.wav", 0.06), ("m:moldy+0.2", "clonk.wav", 0.05), ("b2+0.05", "puff.wav", 0.05), ("m:green-0.1", "slide-down.wav", 0.05), ("m:promised-0.05", "ding.wav", 0.06), ("m:neigh-0.05", "boing.wav", 0.07), ("m:mad+0.0", "crowd_shout.wav", 0.05), ("m:safe+0.2", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

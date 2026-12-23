"""Little Lamb Stories EP47: the tower of Babel (Genesis 11:1-9). Family-friendly. God is only ever a light, never a figure."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(site=("tower", "folk"), plain=(), above=("tower", "folk", "cl1", "cl2", "cl3", "cl4", "cl5"), sky=("tower", "cl1", "cl2"))
WHO = ("boss", "p1", "p2", "p3", "p4", "p5", "pip")
THINGS = ("way", "pile", "brick", "brick2", "fish", "crate", "beam", "donkey", "sign", "bagA", "bagB", "toy1", "toy2", "toy3")
place = places(SETS, WHO, THINGS)
TX, TY = 0.0, 1.55                           # the tower


def tower(t, x=TX, y=TY, s=1.0, z=0.0):
    return thing(t, "tower", x, y, 0.0, s, z) + thing(t, "folk", x, y, 0.0, s, z)


GROW = [("0", 5.2), ("m:until-0.9", 8), ("b1", 0), ("m:up1-0.25", 0), ("m:up1+0.55", 3), ("m:up2-0.10", 3), ("m:up2+0.55", 5.5), ("m:up3-0.10", 5.5), ("m:up3+0.7", 8), ("end", 8)]


def rise(st, t):
    a = st.A["tower"]["root"]
    if st.state["tower"]["vis"] >= 0.5:
        if not hasattr(st, "grow"):
            st.grow = [(st.T(q), u) for q, u in GROW]
        u = st.grow[0][1]
        for (t0, u0), (t1, u1) in zip(st.grow, st.grow[1:]):
            if t0 <= t:
                u = u0 if t1 - t0 < 0.05 or u1 < u0 else u0 + (u1 - u0) * min(1.0, (t - t0) / (t1 - t0))
        st.P.tower_pose(a, 8 if st.T("m:reached-0.6") < t else u)
    f = st.A["folk"]["root"]
    stop = st.T("m:stopped-0.3")
    f.rotation_euler.z = 0.55 * min(t, stop)
    for i, o in enumerate(sorted((q for q in f.children if "_w" in q.name or "_base" in q.name), key=lambda q: q.name)):
        o.location.z = 0.016 * abs(math.sin(9 * t + i)) if t < stop else 0.0


def shout(t, n, k=8, dt=0.17):
    return [(f"{t}+{dt * i:.2f}", n, dict(armL=(-1.5, 0.75) if i % 2 else (-0.9, 0.5), armR=(-0.9, 0.5) if i % 2 else (-1.5, 0.75), head=(-0.05, 0.06 if i % 2 else -0.06, 0)), dt) for i in range(k)]


EP = dict(
    slug="babel", title="THE TOWER OF BABEL", ref="Genesis 11",
    verse=["\u201cSo the LORD scattered them abroad", "from thence upon the face", "of all the earth.\u201d"],
    verse_ref="GENESIS 11:8 (KJV)",
    vo=dict(
        text=("Once, everyone on earth spoke the same language. Until one day... nobody understood anybody.\n"
              "The people said, \"Let's build a tower that touches the sky! And we'll be famous!\"\n"
              "So they made bricks. Thousands of bricks. And the tower went up. And up. And up!\n"
              "God had told them to fill the whole earth. But they wanted to stay right there, and make a name for themselves.\n"
              "They thought their tower reached all the way to heaven. But it was so small... God had to come down to see it.\n"
              "Then God mixed up their words.\n"
              "One man yelled, \"Pass me a brick!\" And his friend handed him... a fish.\n"
              "Nobody could understand a word. And the greatest building in the world... just stopped.\n"
              "So they packed up, and they spread out over the whole earth. Just like God had said.\n"
              "They wanted the whole world to know their names. And today... nobody knows a single one.\n"
              "So what are you building? And whose name is on it?"),
        beats=["Once", "The people", "So they made", "God had", "They thought", "Then God", "One man", "Nobody could", "So they packed", "They wanted the whole", "So what"],
        marks={"same": "the same", "until": "Until", "nobody": "nobody", "lets": "Let's", "sky": "the sky", "famous": "famous", "bricks": "bricks. T", "thousands": "Thousands", "up1": "up.", "up2": "And up.", "up3": "And up!", "fill": "to fill", "stay": "stay right", "name": "a name",
               "reached": "reached", "small": "so small", "down": "come down", "mixed": "mixed", "yelled": "yelled", "pass": "Pass me", "handed": "handed", "fish": "a fish", "word": "a word", "greatest": "greatest", "stopped": "just stopped", "packed": "packed", "spread": "spread", "said": "had said", "names": "their names", "today": "And today", "single": "a single", "building": "building?", "whose": "whose name"},
        hold=3.6),
    music=dict(sad="m:stopped", resolve="m:building"),
    endcard_at="b10-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:up1-0.45", "morning", 0.04), ("b3-0.10", "story", 0.04), ("m:down-0.40", "firstlight", 0.7), ("b5-0.10", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("m:stopped-0.35", "dusk", 0.8), ("b8-0.10", "story", 0.04), ("m:today-0.20", "dusk", 0.6), ("b10-0.10", "story", 0.04)],
    tags=[("m:fill+1.65", "m:stay-0.50", "p1", "NOPE.", 44), ("m:nobody-0.35", "b1-0.12", "p1", "WHAT?", 40), ("m:nobody-0.10", "b1-0.12", "p2", "\u00bfQU\u00c9?", 40), ("m:nobody+0.15", "b1-0.12", "p3", "QUOI?", 40, 105), ("m:nobody+0.40", "b1-0.12", "p4", "WAS?", 40, 105),
          ("m:pass-0.10", "m:handed-0.45", "p1", "BRICK!", 44), ("m:fish-0.45", "m:fish+1.0", "p2", "PEZ!", 44),
          ("b7+0.10", "m:greatest-0.45", "p1", "BRICK!", 38), ("b7+0.30", "m:greatest-0.45", "p2", "LADRILLO!", 38), ("b7+0.50", "m:greatest-0.45", "p3", "BRIQUE!", 38, 100), ("b7+0.70", "m:greatest-0.45", "p4", "ZIEGEL!", 38, 100)],
    clip_ok=[(n, "*") for n in ("tower", "folk", "way", "pile", "brick", "brick2", "fish", "crate", "beam", "sign", "bagA", "bagB", "toy1", "toy2", "toy3", "cl1", "cl2", "cl3", "cl4", "cl5")],
    set=dict(road=False, tall=1.6, hills=8, stones=7, trees=[(-3.7, 2.9, 0.85), (3.8, 3.0, 0.85)], sun=None, clouds=[(2.5, 4.3, 5.4, 0.7), (-2.6, 4.3, 5.0, 0.7)], clear=[(-2.6, 2.6, -2.6, 3.2)]),
    cast=dict(
        boss=dict(preset="rich", beard=True, s=0.0), p1=dict(preset="man1", brows=True, s=0.0), p2=dict(preset="man3", robe=(0.66, 0.42, 0.20), brows=True, s=0.0), p3=dict(preset="woman3", robe=(0.62, 0.30, 0.34), brows=True, s=0.0), p4=dict(preset="man4", robe=(0.34, 0.48, 0.40), brows=True, s=0.0), p5=dict(preset="woman2", brows=True, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tower=dict(kind="tower", x=TX, y=TY, vis=0.0), folk=dict(kind="builders", x=TX, y=TY, vis=0.0),
        pile=dict(kind="brickpile", vis=0.0), brick=dict(kind="brick", vis=0.0), brick2=dict(kind="brick", vis=0.0), fish=dict(kind="tilapia", vis=0.0), crate=dict(kind="brickpile", vis=0.0, args=dict(rows=2, w=0.70)),
        beam=dict(kind="glow", vis=0.0, args=dict(power=60.0, r=0.9, count=70, size=0.6)), donkey=dict(kind="donkey", vis=0.0), sign=dict(kind="signpost", vis=0.0, args=dict(text="FAMOUS", size=0.115)),
        way=dict(kind="signpost", vis=0.0, args=dict(text="THE WHOLE\nEARTH", size=0.098, col=(0.96, 0.90, 0.74))), bagA=dict(kind="sack", vis=0.0), bagB=dict(kind="sack", vis=0.0), toy1=dict(kind="brick", vis=0.0), toy2=dict(kind="brick", vis=0.0), toy3=dict(kind="brick", vis=0.0),
        cl1=dict(kind="cloud", vis=0.0), cl2=dict(kind="cloud", vis=0.0), cl3=dict(kind="cloud", vis=0.0), cl4=dict(kind="cloud", vis=0.0), cl5=dict(kind="cloud", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=20.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # one language, until one day
        *place("0", "site"), *tower("0"),
        *place("m:until-0.30", "plain", "p1", "p2", "p3", "p4", things=("pile",)), *thing("m:until-0.30", "pile", 0.0, 0.85, 0.0, 1.3), *who("m:until-0.30", "p1", -0.55, -0.46, 0.45), *who("m:until-0.30", "p2", 0.55, -0.46, -0.45), *who("m:until-0.30", "p3", -0.92, 0.18, 0.75), *who("m:until-0.30", "p4", 0.92, 0.18, -0.75), *[k for i, n in enumerate(("p1", "p2", "p3", "p4")) for k in shout(f"m:nobody+{-0.35 + 0.25 * i:.2f}", n, 9)],
        # let us build a tower
        *place("b1-0.10", "plain", "boss", "p1", "p2", "p3", "p4", things=("crate",)), *thing("b1-0.10", "crate", 0.0, 0.10), *who("b1-0.10", "boss", 0.0, 0.17, 0.0, z=0.205, proud=0.6), *who("b1-0.10", "p1", -0.95, -0.35, PI - 0.9), *who("b1-0.10", "p2", 0.95, -0.35, PI + 0.9), *who("b1-0.10", "p3", -0.52, -0.85, PI - 0.45), *who("b1-0.10", "p4", 0.52, -0.85, PI + 0.45), ("m:lets-0.1", "boss", dict(armL=(-1.6, 0.8), armR=(-1.6, 0.8)), 0.25), ("m:sky-0.55", "boss", dict(armR=(-2.9, 0.12), armL=(-0.4, 0.45), head=(-0.42, 0, 0)), 0.35), *[("m:sky-0.25", n, dict(head=(-0.45, 0, 0)), 0.35) for n in ("p1", "p2", "p3", "p4")],
        ("m:famous-0.35", "boss", dict(arms="hips", head=(-0.05, 0, 0.25), proud=1.0, joy=1.0), 0.28), *each_of(("p1", "p2", "p3", "p4"), lambda i, n: [("m:famous-0.10", n, dict(arms=(-2.6, 0.45), head=(-0.15, 0, 0), joy=1.0), 0.22)] + hop(f"m:famous+{0.05 * i:.2f}", n, 3, 0.09, 0.14)),
        # bricks, and up, and up, and up
        *place("b2-0.10", "plain", "p2", "p3", things=("brick", "crate")), *thing("b2-0.10", "crate", 0.0, -0.45, 0.0, 1.0), *who("b2-0.10", "p2", -0.72, -0.35, PI2 - 0.45, arms=(-1.1, -0.18)), *held("b2-0.10", "brick", "p2.robe", 0.0, -0.36, 0.68, 1.0), *who("b2-0.10", "p3", 0.74, -0.30, -PI2 + 0.45, arms=(-0.4, 0.1), joy=0.7), ("m:bricks-0.05", "p2", dict(lean=-0.30, arms=(-0.85, -0.18)), 0.25), ("m:bricks+0.20", "brick", dict(hold=None, x=0.0, y=-0.45, z=0.27, rz=0.1), 0.04), ("m:bricks+0.28", "p2", dict(lean=0.0, arms=(-0.4, 0.1)), 0.25),
        *place("m:thousands-0.12", "plain", "p2", "p3", things=("pile",)), *thing("m:thousands-0.12", "pile", 0.0, -0.45, 0.0, 1.15, 0.0, sz=0.30), *who("m:thousands-0.12", "p2", -0.90, -0.35, PI2 - 0.45, arms=(-0.4, 0.1)), *who("m:thousands-0.12", "p3", 0.92, -0.30, -PI2 + 0.45, arms=(-0.4, 0.1)), ("m:thousands-0.06", "pile", dict(sz=1.12), 0.35), ("m:thousands+0.30", "pile", dict(sz=1.0), 0.15), ("m:thousands+0.05", "p2", dict(arms=(-1.6, 0.7), head=(-0.1, 0, 0), joy=1.0), 0.25), ("m:thousands+0.12", "p3", dict(arms=(-1.6, 0.7), head=(-0.1, 0, 0), joy=1.0), 0.25),
        *place("m:up1-0.45", "site"), *tower("m:up1-0.45"),
        # fill the earth, or make a name
        *place("b3-0.10", "plain", "p1", "p5", "p4", things=("way",)), *thing("b3-0.10", "way", 0.80, 0.02, 0.0, 1.42), *who("b3-0.10", "p5", -1.10, -0.10, PI2 - 0.5), *who("b3-0.10", "p1", -0.50, -0.46, PI2 - 0.45), *who("b3-0.10", "p4", 0.17, -0.20, PI2 - 0.6),
        *[k for i, n in enumerate(("p1", "p4", "p5")) for k in ((f"m:fill+{1.25 + 0.12 * i:.2f}", n, dict(face=(0.0, -0.12, 0.25)[i], arms=(-0.95, -0.42), head=(0, 0, 0)), 0.35), *shake(f"m:fill+{1.65 + 0.12 * i:.2f}", n))],
        *place("m:stay-0.45", "site", "boss", "p1", "p2", things=("sign",)), *tower("m:stay-0.45"), *thing("m:stay-0.45", "sign", 0.60, -0.16, 0.0, 1.15), *who("m:stay-0.45", "boss", -0.02, -0.40, 0.0, arms=(-0.9, -0.42), proud=1.0), *who("m:stay-0.45", "p1", -0.72, -0.15, 0.25, arms=(-0.9, -0.42), proud=0.8), *who("m:stay-0.45", "p2", -0.40, 0.42, 0.1, proud=0.8), *shake("m:stay-0.1", "boss", 5, 0.20, 0.15), ("m:name-0.2", "boss", dict(armL=(-1.4, 0.45), armR=(-0.4, 0.2), head=(0, 0, 0.45), joy=0.8), 0.3),
        # so small that God had to come down
        *place("b4-0.10", "site", "boss", "p1"), *tower("b4-0.10"), *who("b4-0.10", "boss", -0.42, -1.10, PI - 0.25, arms="hips", head=(-0.45, 0, 0), s=0.92), *who("b4-0.10", "p1", 0.36, -1.15, PI + 0.2, arms=(-0.6, 0.5), head=(-0.45, 0, 0)), ("m:reached-0.1", "p1", dict(armR=(-2.7, 0.2)), 0.35),
        *place("m:small-0.75", "above", things=("beam",)), *tower("m:small-0.75", 0.0, 0.0, 0.17), *[k for n, x, y, z, s in (("cl1", -0.95, -0.75, 1.75, 0.55), ("cl2", 0.92, -0.45, 1.60, 0.60), ("cl3", -0.95, 0.75, 1.10, 0.62), ("cl4", 0.95, 1.05, 1.00, 0.55), ("cl5", 0.55, -1.75, 1.55, 0.50)) for k in thing("m:small-0.75", n, x, y, 0.0, s, z, rx=-0.95)], *thing("m:small-0.75", "beam", 0.0, -0.4, 0.0, 0.3, 2.9, lit=0.0), ("m:down-0.40", "beam", dict(z=0.75, lit=0.30, s=0.55), 1.4), *[("m:down-0.40", n, dict(x=x), 1.6) for n, x in (("cl1", -1.20), ("cl2", 1.20), ("cl5", 0.95))],
        # He mixed up their words
        *place("b5-0.10", "site", "p1", "p2", "p3", "p4", things=("beam",)), *tower("b5-0.10"), *who("b5-0.10", "p1", -0.42, -0.72, 0.45), *who("b5-0.10", "p2", 0.42, -0.72, -0.45), *who("b5-0.10", "p3", -0.98, -0.25, 0.65), *who("b5-0.10", "p4", 0.98, -0.25, -0.65), *thing("b5-0.10", "beam", 0.0, -0.55, 0.0, 0.8, 3.0, lit=0.3), ("b5+0.05", "beam", dict(z=0.95, lit=1.0, s=1.1), 0.9), *[(f"m:mixed+{0.10 * i:.2f}", n, dict(arms=(-2.3, -0.10), head=(0.05, 0.12 if i % 2 else -0.12, 0)), 0.3) for i, n in enumerate(("p1", "p2", "p3", "p4"))],
        # a brick, and a fish
        *place("b6-0.10", "site", "p1", "p2", things=("crate", "brick")), *tower("b6-0.10"), *thing("b6-0.10", "crate", -1.02, -0.05, 0.0, 0.9), *who("b6-0.10", "p1", -0.40, -0.50, PI2 - 0.55, armL=(-1.35, 0.10)), *who("b6-0.10", "p2", 0.46, -0.50, -PI2 + 0.55), ("m:yelled+0.0", "p1", dict(armL=(-2.2, 0.35), head=(-0.15, 0, 0)), 0.2), ("m:pass+0.0", "p1", dict(armL=(-1.45, 0.05), head=(0, 0, 0)), 0.25), ("m:pass+0.1", "p2", dict(head=(0, 0.22, 0.1)), 0.3), ("m:handed-0.35", "p2", dict(face=PI - 0.6, head=(0.2, 0, 0)), 0.25), ("m:handed+0.10", "p2", dict(face=-PI2 + 0.55, armR=(-1.45, 0.02), head=(0, 0, 0), joy=1.0), 0.28),
        *held("m:handed+0.22", "fish", "p2.R", -0.06, -0.02, 0.10, 0.85, rz=0.0, ry=-PI2 + 0.25), *[(f"m:fish+{0.10 * i:.2f}", "fish", dict(ry=-PI2 + (0.55 if i % 2 else -0.05)), 0.10) for i in range(12)], ("m:fish-0.05", "p1", dict(armL=(-0.7, 0.5), armR=(-0.7, 0.5), lean=0.12, head=(-0.05, 0, 0)), 0.15), *hop("m:fish-0.05", "p1", 1, 0.08, 0.10), *shake("m:fish+0.5", "p1", 5, 0.2, 0.13),
        # nobody understood; it stopped
        *place("b7-0.10", "site", "p1", "p2", "p3", "p4"), *tower("b7-0.10"), *who("b7-0.10", "p1", -0.56, -0.66, 0.75), *who("b7-0.10", "p2", 0.56, -0.66, -0.75), *who("b7-0.10", "p3", -0.95, -0.05, 0.75), *who("b7-0.10", "p4", 0.95, -0.05, -0.75), *[k for i, n in enumerate(("p1", "p2", "p3", "p4")) for k in shout(f"b7+{0.05 + 0.2 * i:.2f}", n, 11)],
        *place("m:greatest-0.40", "site"), *tower("m:greatest-0.40"),
        # packed up, spread out
        *place("b8-0.10", "site", "p1", "p5", "p2", "p3", things=("donkey", "bagA")), *tower("b8-0.10", 0.0, 2.3), *who("b8-0.10", "p1", -0.35, -0.55, -PI2 + 0.25, sad=0.4), *held("b8-0.10", "bagA", "p1.robe", 0.0, 0.31, 0.50, 0.65), *who("b8-0.10", "p5", -0.95, -0.15, -PI2 + 0.25, sad=0.4), *who("b8-0.10", "p2", 0.42, -0.55, PI2 - 0.25, sad=0.4), *thing("b8-0.10", "donkey", 0.60, 0.35, PI2 - 0.2, 0.85), *who("b8-0.10", "p3", 1.25, -0.20, PI2 - 0.25), ("m:packed+0.2", "p1", dict(x=-1.75), 2.6), ("m:packed+0.0", "p5", dict(x=-2.1), 2.4), ("m:packed+0.2", "p2", dict(x=1.85), 2.6), ("m:packed+0.1", "donkey", dict(x=1.95), 2.8), ("m:packed+0.0", "p3", dict(x=2.3), 2.2),
        *place("m:spread-0.20", "sky", "p1", "p5", "p2", "p4", things=("donkey",)), *thing("m:spread-0.20", "tower", 0.0, 3.6, 0.0, 0.42), *[k for n, x, y, z, s in (("cl1", -1.1, 3.4, 2.7, 0.5), ("cl2", 1.0, 3.6, 3.1, 0.6)) for k in thing("m:spread-0.20", n, x, y, 0.0, s, z)], *who("m:spread-0.20", "p1", -0.30, 0.10, -0.60, s=0.72), *who("m:spread-0.20", "p5", -0.10, 1.30, -PI2, s=0.62), *who("m:spread-0.20", "p2", 0.35, 0.0, 0.60, s=0.72), *who("m:spread-0.20", "p4", 0.30, 1.40, PI2, s=0.60), *thing("m:spread-0.20", "donkey", 0.15, 0.75, 0.1, 0.62), ("m:spread-0.1", "p1", dict(x=-1.05, y=-1.25), 3.4), ("m:spread-0.1", "p5", dict(x=-1.75), 3.4), ("m:spread-0.1", "p2", dict(x=1.05, y=-1.35), 3.4), ("m:spread-0.1", "p4", dict(x=1.85), 3.4), ("m:spread-0.1", "donkey", dict(x=0.05, y=-1.0), 3.4),
        # nobody knows their names
        *place("b9-0.10", "site", "boss", "p1", "p2", things=("sign",)), *tower("b9-0.10"), *thing("b9-0.10", "sign", 0.61, -0.20, 0.0, 1.15), *who("b9-0.10", "boss", 0.0, -0.45, 0.0, arms="hips", proud=1.0, joy=1.0), *who("b9-0.10", "p1", -0.66, -0.25, 0.2, arms=(-2.4, 0.5), joy=1.0), *who("b9-0.10", "p2", -0.35, 0.35, 0.1, arms=(-2.4, 0.5), joy=1.0), ("m:today-0.10", "boss", dict(s=0.02), 0.3), ("m:today+0.05", "p1", dict(s=0.02), 0.3), ("m:today+0.20", "p2", dict(s=0.02), 0.3), *[(f"m:today+{d}", n, dict(s=0.0), 0.04) for n, d in (("boss", 0.22), ("p1", 0.37), ("p2", 0.52))], ("m:single-0.2", "sign", dict(ry=0.42, z=-0.06), 0.3), ("m:today+0.0", "folk", dict(vis=0.0), 0.04),
        # what are you building?
        *place("b10-0.10", "plain", "pip", things=("toy1", "toy2", "toy3", "brick2")), *thing("b10-0.10", "toy1", -0.32, -0.55, 0.1, 1.5, 0.075), *thing("b10-0.10", "toy2", -0.02, -0.50, -0.15, 1.5, 0.075), *thing("b10-0.10", "toy3", -0.17, -0.53, 0.05, 1.5, 0.225), *thing("b10-0.10", "brick2", -0.16, -0.53, -0.08, 1.5, 1.8), ("b10+0.35", "brick2", dict(z=0.375), 0.35), *pip("b10-0.10", 0.52, -0.55, -PI2 + 0.55, s=0.70), ("b10+0.45", "pip", dict(look=0.5), 0.2), ("m:building+0.2", "pip", dict(look=0.0), 0.3), ("m:whose-0.1", "pip", dict(face=-0.25, look=0.35), 0.4),
    ],
    shots=[
        ("m:until-0.30", (0.0, 0.8, 1.55), -90, 3, 6.4, 38, 0.12),
        ("b1-0.10", (0.0, -0.1, 0.86), -90, 5, 4.4, 45, 0.08),
        ("b2-0.10", (0.0, -0.1, 0.86), -90, 4, 4.7, 45, 0.10),
        ("m:thousands-0.12", (0.0, -0.4, 0.52), -90, 7, 3.7, 46, 0.06),
        ("m:up1-0.45", (0.0, -0.4, 0.58), -90, 6, 4.5, 45, 0.06),
        ("b3-0.10", [("m:up1-0.45", (0.0, 1.2, 0.95)), ("m:up1+0.4", (0.0, 1.2, 1.15)), ("m:up3+0.8", (0.0, 1.2, 2.05))], -90, 3, 6.6, 38, 0.02),
        ("m:stay-0.45", (0.05, -0.1, 0.80), -90, 5, 5.4, 45, 0.08),
        ("b4-0.10", (0.02, -0.2, 0.78), -90, 4, 4.0, 45, 0.08),
        ("m:small-0.75", (0.0, 0.8, 2.15), -90, -13, 5.6, 36, 0.06),
        ("b5-0.10", (0.0, 0.10, 0.20), -90, 55, 4.3, 40, 0.22),
        ("b6-0.10", (0.0, -0.4, 0.94), -90, 4, 4.7, 45, 0.08),
        ("b7-0.10", (0.02, -0.4, 0.74), -90, 5, 4.0, 45, 0.08),
        ("m:greatest-0.40", (0.0, -0.3, 0.86), -90, 5, 4.7, 45, 0.06),
        ("b8-0.10", (0.0, 1.0, 1.62), -90, 2, 6.6, 38, 0.10),
        ("m:spread-0.20", (0.0, 0.0, 0.86), -90, 5, 4.8, 44, 0.04),
        ("b9-0.10", (0.0, 0.6, 0.72), -90, 17, 6.0, 42, -0.06),
        ("b10-0.10", (0.05, -0.2, 0.78), -90, 4, 4.3, 45, 0.06),
        (None, (0.12, -0.4, 0.42), -90, 9, 3.4, 45, 0.10),
    ],
    sfx=[("m:nobody-0.35", "crowd_shout.wav", 0.08), ("m:famous-0.10", "crowd_shout.wav", 0.06), ("m:bricks+0.20", "clonk.wav", 0.12), ("m:thousands-0.06", "zip-up.wav", 0.08), ("m:up1-0.10", "stomp.wav", 0.10), ("m:up1+0.25", "stomp.wav", 0.10), ("m:up2+0.10", "stomp.wav", 0.10), ("m:up2+0.45", "stomp.wav", 0.10), ("m:up3+0.10", "stomp.wav", 0.12), ("m:up3+0.55", "stomp.wav", 0.12),
         ("m:down-0.40", "slide-down.wav", 0.08), ("b5+0.05", "sparkle.wav", 0.14), ("m:fish-0.08", "squeak.wav", 0.12), ("m:fish+0.02", "splash.wav", 0.06), ("b7+0.05", "crowd_shout.wav", 0.09), ("m:stopped-0.05", "wall_fall.wav", 0.05), ("m:packed+0.1", "crowd_walk.wav", 0.06), ("m:today-0.05", "puff.wav", 0.10), ("m:today+0.15", "puff.wav", 0.10), ("m:single-0.1", "squeak.wav", 0.07), ("b10+0.66", "clonk.wav", 0.12)],
    each=rise,
)

if __name__ == "__main__":
    stage.main(EP)

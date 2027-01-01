"""Little Lamb Stories EP133: the queen and her hardest questions (1 Kings 10:1-10). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(sand=("pmA", "pmB"), palace=("hl",), home=("tnA", "pmB"), out=())
WHO = ("que", "sol", "msg", "g1", "g2", "pip")
QS = ("q1", "q2", "q3", "q4", "q5", "q6")
THINGS = ("cam1", "camR", "crnQ", "crnS", "thr", "gH", "jrA", "jrB", "chst", "fst", "beamL", "heartA", "sunb") + QS
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["camR"]["vis"] > 0.5:
        st.P.camelrow_pose(st.A["camR"]["root"], t)


def sand(t):
    return thing(t, "pmA", -1.25, 2.3, 0.0, 1.1) + thing(t, "pmB", 1.35, 2.6, 1.2, 1.05)


def palace(t, y=1.1):
    return thing(t, "hl", 0.0, y)


def que(t, x, y, face, **ch):
    return who(t, "que", x, y, face, **ch) + held(t, "crnQ", "que.robe", 0.0, 0.03, 1.235, 1.0)


def sol(t, x, y, face, **ch):
    return who(t, "sol", x, y, face, **ch) + held(t, "crnS", "sol.robe", 0.0, 0.05, 1.235, 1.0)


def asks(t, n, sd=-1, x1=0.10, z1=1.32):
    """One question jumps out of her and lands over his head."""
    return thing(t, n, sd * 0.45, 0.0, 0.0, 0.05, 1.10) + [(f"{t}+0.05", n, dict(s=0.75, x=sd * 0.10, z=1.62), 0.25), (f"{t}+0.32", n, dict(x=x1, z=z1), 0.25)]


EP = dict(
    slug="sheba", title="HER HARDEST QUESTIONS", ref="1 Kings 10",
    verse=["\u201cAnd, behold, the half", "was not told me.\u201d"],
    verse_ref="1 KINGS 10:7 (KJV)",
    vo=dict(
        text=("A queen came from the other side of the desert, just to ask one man her hardest questions.\n"
              "She had heard about a king named Solomon. They said that he was wiser than anybody. And she didn't believe it.\n"
              "So she went to see for herself. With camels. And gold. And spices. And every question that was in her heart.\n"
              "And she asked him all of them.\n"
              "And he answered. Every. Single. One.\n"
              "And then she saw his house. And the food on his table. And it took her breath away.\n"
              "\"So it was true,\" she said. \"And they didn't even tell me the half of it!\"\n"
              "And do you know where he got it? Once, God told him, \"Ask me for anything.\" And he didn't ask for gold. He asked for a heart that understands.\n"
              "And the queen thanked God for him. And she went home.\n"
              "So if you could ask one hard question... what would it be?"),
        beats=["A queen came from", "She had heard about", "So she went to", "And she asked him", "And he answered. Every.", "And then she saw", "\"So it was true,\"", "And do you know", "And the queen thanked", "So if you could"],
        marks={"hard": "just to ask one man", "said": "They said that he", "didnt": "And she didn't", "camels": "With camels", "gold": "And gold.", "spices": "And spices", "every": "And every question", "all": "all of them", "ev": "Every. Single", "single": "Single.", "one": "One.", "house": "And then she saw", "food": "And the food", "breath": "And it took", "true": "\"So it was", "half": "\"And they didn't", "know": "And do you know", "ask": "\"Ask me for", "nogold": "And he didn't ask", "heart": "He asked for a heart", "thanked": "And the queen thanked", "home": "And she went home", "could": "So if you could", "what": "what would it be"},
        hold=3.6),
    music=dict(sad="m:didnt", resolve="m:heart"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:ask-0.12", "dusk", 0.04), ("m:nogold-0.12", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("pmA", "pmB", "hl", "tnA")],
    touch=[("que", "g1"), ("que", "g2"), ("sol", "que")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        que=dict(preset="woman3", robe=(0.44, 0.14, 0.34), cloth=(0.86, 0.62, 0.22), skin=(0.30, 0.175, 0.11), sash="gold", brows=True, s=0.0), sol=dict(preset="king", robe=(0.17, 0.26, 0.48), hair=(0.16, 0.10, 0.06), s=0.0), msg=dict(preset="man4", robe=(0.36, 0.46, 0.34), skin=(0.36, 0.22, 0.14), beard=False, s=0.0), g1=dict(preset="man4", robe=(0.58, 0.40, 0.18), skin=(0.32, 0.19, 0.12), beard=False, s=0.0), g2=dict(preset="woman1", robe=(0.24, 0.42, 0.46), cloth=(0.80, 0.70, 0.50), skin=(0.36, 0.22, 0.14), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        pmA=dict(kind="palm", vis=0.0), pmB=dict(kind="palm", vis=0.0), hl=dict(kind="hall", vis=0.0), tnA=dict(kind="camptent", vis=0.0), cam1=dict(kind="camel", vis=0.0), camR=dict(kind="camelrow", vis=0.0), crnQ=dict(kind="crown", vis=0.0), crnS=dict(kind="crown", vis=0.0), thr=dict(kind="throne", vis=0.0), gH=dict(kind="goldhill", vis=0.0, args=dict(r=0.42, h=0.40, count=170)), jrA=dict(kind="flask", vis=0.0), jrB=dict(kind="jug", vis=0.0), chst=dict(kind="chest", vis=0.0), fst=dict(kind="feast", vis=0.0),
        beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.62, r1=0.26, power=46.0, a=0.10)), heartA=dict(kind="heart", vis=0.0), sunb=dict(kind="sunball", vis=0.0), **{q: dict(kind="word", vis=0.0, args=dict(text="?", size=0.62, col=c, glow=0.10)) for q, c in zip(QS, ((0.62, 0.08, 0.05), (0.05, 0.16, 0.42), (0.03, 0.24, 0.16), (0.62, 0.08, 0.05), (0.05, 0.16, 0.42), (0.03, 0.24, 0.16)))}, fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # across the desert, just to ask her hardest questions
        *place("0", "sand", "que", things=("crnQ", "camR", "q1", "q2", "q3")), *sand("0"), *thing("0", "camR", 0.10, 0.85), *que("0", 0.0, -0.45, 0.0), *thing("0", "q1", -0.62, -0.30, 0.15, 0.0, 1.10), *thing("0", "q2", 0.0, -0.30, 0.0, 0.0, 1.42), *thing("0", "q3", 0.62, -0.30, -0.15, 0.0, 1.10), ("0.2", "que", dict(y=-0.75), 2.6), *[(f"m:hard+{0.0 + 0.35 * i:.2f}", q, dict(s=0.80), 0.25) for i, q in enumerate(("q1", "q3", "q2"))], *[(f"m:hard+{1.5 + 0.12 * i:.2f}", q, dict(ry=0.18), 0.2) for i, q in enumerate(("q1", "q3", "q2"))],
        # a king named Solomon? she didn't believe it
        *place("b1-0.10", "home", "que", "msg", things=("crnQ",)), *thing("b1-0.10", "tnA", -0.35, 1.9, 0.0, 1.25), *thing("b1-0.10", "pmB", 1.25, 2.4, 1.2, 1.05), *que("b1-0.10", 0.40, 0.0, -0.85), *who("b1-0.10", "msg", -0.45, 0.05, PI2 - 0.6, arms=(-1.1, 0.4)), ("m:said-0.05", "msg", dict(arms=(-1.7, 0.6), joy=0.6), 0.35), ("m:said+1.0", "msg", dict(arms=(-1.2, 0.8)), 0.35), ("m:didnt-0.1", "que", dict(arms=(-1.2, -0.30), face=-0.25, head=(0, 0.12, 0)), 0.4), ("m:didnt+0.5", "que", dict(head=(0, -0.10, 0.3)), 0.35),
        # with camels, and gold, and spices
        *place("b2-0.10", "sand", "que", things=("crnQ", "cam1", "sunb")), *sand("b2-0.10"), *thing("b2-0.10", "sunb", 0.55, 3.6, 0.0, 1.0, 2.75), *thing("b2-0.10", "cam1", -0.60, 0.75, 0.55, 0.95), *que("b2-0.10", 0.45, 0.0, -0.45, armR=(-1.2, 0.55)), ("b2+0.5", "que", dict(face=0.15), 0.4),
        *place("m:camels-0.12", "sand", things=("camR",)), *sand("m:camels-0.12"), *thing("m:camels-0.12", "camR", 0.0, 0.0, 0.0, 1.05),
        *place("m:gold-0.12", "sand", "g1", things=("gH",)), *sand("m:gold-0.12"), *who("m:gold-0.12", "g1", 0.0, 0.62, 0.0, joy=0.6, arms=(-0.8, 0.7)), *thing("m:gold-0.12", "gH", 0.0, -0.05, 0.0, 1.25),
        *place("m:spices-0.12", "sand", "g2", things=("jrA", "jrB")), *sand("m:spices-0.12"), *who("m:spices-0.12", "g2", 0.0, 0.40, 0.0, arms=(-1.15, 0.0)), *held("m:spices-0.12", "jrA", "g2.L", 0.0, -0.04, -0.10, 1.2), *thing("m:spices-0.12", "jrB", 0.55, 0.0, 0.0, 1.15, 0.23),
        *place("m:every-0.12", "sand", "que", things=("crnQ",) + QS), *sand("m:every-0.12"), *que("m:every-0.12", 0.0, 0.0, 0.0, s=1.0), *[k for i, q in enumerate(QS) for k in thing("m:every-0.12", q, (-0.74, -0.52, -0.22, 0.22, 0.52, 0.74)[i], 0.05, 0.0, 0.0, (1.02, 1.36, 1.60, 1.60, 1.36, 1.02)[i]) + [(f"m:every+{0.05 + 0.14 * i:.2f}", q, dict(s=0.62), 0.2)]],
        # and she asked him all of them
        *place("b3-0.10", "palace", "que", "sol", things=("crnQ", "crnS")), *palace("b3-0.10"), *que("b3-0.10", -0.52, 0.0, PI2 - 0.50, armL=(-1.3, 0.3)), *sol("b3-0.10", 0.52, 0.0, -PI2 + 0.50), *[k for i, q in enumerate(QS) for k in asks(f"b3+{0.05 + 0.26 * i:.2f}", q, -1, 0.06 + 0.17 * i, 1.42 + 0.30 * (i % 2))],
        # every. single. one.
        *place("b4-0.10", "palace", "que", "sol", things=("crnQ", "crnS") + QS), *palace("b4-0.10"), *que("b4-0.10", -0.52, 0.0, PI2 - 0.50), *sol("b4-0.10", 0.52, 0.0, -PI2 + 0.50, armR=(-1.2, 0.3)), *[k for i, q in enumerate(QS) for k in thing("b4-0.10", q, 0.06 + 0.17 * i, 0.0, 0.0, 0.75, 1.42 + 0.30 * (i % 2))], *[k for a, qq in (("m:ev", QS[:2]), ("m:single", QS[2:4]), ("m:one", QS[4:])) for q in qq for k in [(f"{a}-0.05", q, dict(s=1.0), 0.10), (f"{a}+0.06", q, dict(s=0.0), 0.16)]], ("m:ev-0.05", "sol", dict(armR=(-1.8, 0.1)), 0.15), ("m:single-0.05", "sol", dict(armR=(-1.2, 0.3)), 0.15), ("m:one-0.05", "sol", dict(arms=(-0.9, 0.8), joy=0.8), 0.25), ("m:one+0.2", "que", dict(head=(0, 0, 0), arms=(-0.8, 0.6)), 0.3),
        # his house, his table: it took her breath away
        *place("b5-0.10", "palace", "que", things=("crnQ", "thr", "crnS")), *palace("b5-0.10", 1.3), *thing("b5-0.10", "thr", 0.42, 1.35, 0.0, 1.0), *que("b5-0.10", -0.45, -0.55, PI - 0.5, head=(-0.15, 0, 0)), ("b5-0.09", "crnS", dict(vis=0.0), 0.01), ("m:house+0.4", "que", dict(head=(-0.20, 0, 0.5)), 0.5),
        *place("m:food-0.12", "palace", "que", things=("crnQ", "fst")), *palace("m:food-0.12"), *thing("m:food-0.12", "fst", 0.0, -0.20, 0.0, 0.92), *que("m:food-0.12", 0.0, 0.45, 0.0, head=(0.25, 0, 0)), ("m:breath-0.05", "que", dict(arms=(-2.1, -0.28), head=(-0.10, 0, 0)), 0.3), ("m:breath+0.7", "que", dict(lean=-0.10), 0.4),
        # not even the half of it
        *place("b6-0.10", "palace", "que", "sol", things=("crnQ", "crnS")), *palace("b6-0.10"), *que("b6-0.10", -0.42, 0.0, PI2 - 0.55, joy=0.8, arms=(-0.8, 0.5)), *sol("b6-0.10", 0.45, 0.05, -PI2 + 0.55, joy=0.6), ("m:half-0.05", "que", dict(arms=(-1.6, 0.8)), 0.3), *shake("m:half+0.5", "que", 4, 0.22, 0.14),
        # where did he get it?
        *place("b7-0.10", "palace", "sol", things=("crnS",)), *palace("b7-0.10"), *sol("b7-0.10", 0.0, 0.0, 0.0, armL=(-2.05, -0.22)),
        *place("m:ask-0.12", "home", "sol", things=("beamL",)), *thing("m:ask-0.12", "pmB", 1.25, 2.4, 1.2, 1.05), ("m:ask-0.11", "tnA", dict(vis=0.0), 0.01), *who("m:ask-0.12", "sol", -0.12, 0.0, 0.25, kneel=0.8, head=(-0.28, 0, 0), arms="pray"), *thing("m:ask-0.12", "beamL", 0.10, 0.55, 0.0, 1.0),
        *place("m:nogold-0.12", "home", "sol", things=("beamL", "gH")), *thing("m:nogold-0.12", "pmB", 1.25, 2.4, 1.2, 1.05), ("m:nogold-0.11", "tnA", dict(vis=0.0), 0.01), *who("m:nogold-0.12", "sol", 0.0, 0.10, 0.0, kneel=0.3), *thing("m:nogold-0.12", "beamL", 0.0, 0.65, 0.0, 1.0), *thing("m:nogold-0.12", "gH", 0.72, -0.05, 0.0, 0.9), *shake("m:nogold+0.2", "sol", 4, 0.25, 0.13), ("m:nogold+0.9", "gH", dict(s=0.0), 0.35), *thing("m:heart+0.2", "heartA", 0.0, -0.28, 0.0, 0.05, 0.56), ("m:heart+0.25", "heartA", dict(s=0.95), 0.35), ("m:heart+0.4", "sol", dict(kneel=0.0, joy=0.8, arms=(-0.6, 0.6)), 0.5),
        # and she went home
        *place("b8-0.10", "palace", "que", "sol", things=("crnQ", "crnS")), *palace("b8-0.10"), *que("b8-0.10", -0.42, 0.0, 0.5, arms="pray", head=(-0.22, 0, 0), joy=0.6), *sol("b8-0.10", 0.45, 0.05, -PI2 + 0.55, joy=0.6),
        *place("m:home-0.12", "sand", "que", things=("crnQ", "cam1")), *sand("m:home-0.12"), *thing("m:home-0.12", "cam1", 0.15, 0.85, PI2 - 0.45, 0.95), *que("m:home-0.12", -0.45, 0.0, 0.35, joy=1.0, wave=1.0, armL=(-2.5, 0.35)),
        # one hard question
        *place("b9-0.10", "sand", "pip", things=("q1", "q2", "q3")), *sand("b9-0.10"), *pip("b9-0.10", 0.0, -0.30, 0.0, s=0.75), *thing("b9-0.10", "q1", -0.62, 0.10, 0.15, 0.0, 0.62), *thing("b9-0.10", "q2", 0.0, 0.20, 0.0, 0.0, 1.02), *thing("b9-0.10", "q3", 0.62, 0.10, -0.15, 0.0, 0.62), ("b9+0.2", "q1", dict(s=0.8), 0.25), ("b9+0.45", "q3", dict(s=0.8), 0.25), ("b9+0.7", "q2", dict(s=0.95), 0.25), ("b9+0.5", "pip", dict(face=0.5), 0.3), ("m:what-0.4", "pip", dict(face=0.0), 0.3), *nod("m:what+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 1.04), -90, 6, 5.2, 45, 0.10),
        ("b2-0.10", (0.0, 0.0, 0.94), -90, 4, 3.8, 45, 0.06),
        ("m:camels-0.12", (0.0, 0.2, 1.20), -90, 5, 5.2, 45, 0.05),
        ("m:gold-0.12", (0.0, 0.2, 0.86), -90, 6, 4.8, 45, 0.04),
        ("m:spices-0.12", (0.0, 0.1, 0.80), -90, 7, 4.0, 45, 0.04),
        ("m:every-0.12", (0.05, 0.1, 0.86), -90, 5, 3.7, 45, 0.04),
        ("b3-0.10", (0.0, 0.0, 1.06), -90, 4, 4.4, 45, 0.05),
        ("b4-0.10", (0.10, 0.0, 1.04), -90, 5, 4.6, 45, 0.05),
        ("b5-0.10", (0.10, 0.0, 1.04), -90, 5, 4.6, 45, 0.05),
        ("m:food-0.12", (0.0, 0.4, 1.02), -90, 7, 5.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.82), -90, 10, 4.3, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("m:ask-0.12", (0.0, 0.0, 0.96), -90, 4, 3.4, 45, 0.05),
        ("m:nogold-0.12", (0.05, 0.2, 1.12), -90, 5, 4.8, 45, 0.05),
        ("b8-0.10", (0.05, 0.1, 0.94), -90, 5, 4.2, 45, 0.05),
        ("m:home-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.2, 0.96), -90, 5, 4.7, 45, 0.05),
        (None, (0.0, 0.0, 0.62), -90, 6, 4.2, 45, 0.06),
    ],
    sfx=[("m:hard+0.0", "sparkle.wav", 0.04), ("m:gold+0.0", "clink.wav", 0.06), ("b3+0.1", "zip-up.wav", 0.04), ("m:ev-0.02", "ding.wav", 0.06), ("m:single-0.02", "ding.wav", 0.06), ("m:one-0.02", "ding.wav", 0.07), ("m:breath+0.0", "sparkle.wav", 0.05), ("m:heart+0.25", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

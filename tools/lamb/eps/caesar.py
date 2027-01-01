"""Little Lamb Stories EP147: whose face is on the coin? (Matthew 22:15-22; Genesis 1:27). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(court=("crt",), out=())
WHO = ("jes", "r1", "r2", "r3", "r4", "sol", "wom", "kid", "pip")
THINGS = ("coinB", "coinS", "trp", "ppl", "wdY", "wdN", "heartA", "gl", "legA", "crn", "warmL")
place = places(SETS, WHO, THINGS)


def court(t):
    return thing(t, "crt", 0.0, 1.0)


EP = dict(
    slug="caesar", title="WHOSE FACE IS THIS?", ref="Matthew 22",
    verse=["\u201cRender therefore unto Caesar", "the things which are Caesar\u2019s;", "and unto God the things", "that are God\u2019s.\u201d"],
    verse_ref="MATTHEW 22:21 (KJV)",
    vo=dict(
        text=("It was the perfect trap. There was no right answer.\n"
              "They came to Jesus, with big smiles. \"Teacher, you always tell the truth. So tell us. Should we pay taxes to Caesar?\"\n"
              "If he said yes, the people would be angry. And if he said no, the soldiers would come.\n"
              "\"Show me the coin,\" he said.\n"
              "And they gave him one. And he held it up. \"Whose face is this?\"\n"
              "\"Caesar's,\" they said.\n"
              "\"Then give Caesar the things that are Caesar's,\" he said. \"And give God the things that are God's.\"\n"
              "And they had nothing to say. They just walked away.\n"
              "The coin had Caesar's face on it. So it was his. But the Bible says that God made you to look like him.\n"
              "So who do you belong to?"),
        beats=["It was the perfect", "They came to Jesus,", "If he said yes,", "\"Show me the coin,\"", "And they gave him", "\"Caesar's,\" they said.", "\"Then give Caesar the", "And they had nothing", "The coin had Caesar's", "So who do you"],
        marks={"right": "There was no right", "teach": "\"Teacher, you", "should": "Should we pay", "yes": "If he said yes", "no": "And if he said no", "show": "\"Show me", "held": "And he held", "whose": "\"Whose face", "say": "\"Caesar's,\"", "give": "\"Then give Caesar", "god": "\"And give God", "just": "They just walked", "so": "So it was his", "but": "But the Bible", "you": "made you to look", "who": "do you belong"},
        hold=3.6),
    music=dict(sad="b2", resolve="m:god"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "story", 0.04)],
    labels=[("m:yes+0.2", "m:no-0.20", "YES? A TRAP."), ("m:no+0.2", "b3-0.25", "NO? A TRAP.")],
    clip_ok=[(n, "*") for n in THINGS + ("crt",)],
    touch=[("jes", "r1")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jes=dict(preset="jesus", s=0.0), r1=dict(preset="elder", robe=(0.44, 0.20, 0.30), cloth=(0.88, 0.82, 0.70), brows=True, s=0.0), r2=dict(preset="elder", robe=(0.26, 0.40, 0.40), cloth=(0.80, 0.62, 0.30), beard_col=(0.36, 0.26, 0.18), brows=True, s=0.0), r3=dict(preset="man1", robe=(0.52, 0.42, 0.26), brows=True, s=0.0), r4=dict(preset="man3", robe=(0.36, 0.30, 0.46), brows=True, s=0.0), sol=dict(preset="soldier", s=0.0), wom=dict(preset="woman2", brows=True, s=0.0), kid=dict(preset="girl", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        crt=dict(kind="court", vis=0.0), coinB=dict(kind="facecoin", vis=0.0, args=dict(r=0.36)), coinS=dict(kind="facecoin", vis=0.0, args=dict(r=0.075)), trp=dict(kind="dovecage", vis=0.0), ppl=dict(kind="palmcrowd", vis=0.0), legA=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5), (0.92, 6)))), wdY=dict(kind="word", vis=0.0, args=dict(text="YES", size=0.34, col=(0.30, 0.50, 0.24), glow=0.10)), wdN=dict(kind="word", vis=0.0, args=dict(text="NO", size=0.34, col=(0.66, 0.16, 0.12), glow=0.10)), heartA=dict(kind="heart", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=60, size=0.4)), crn=dict(kind="crown", vis=0.0), warmL=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.01, count=0, size=0.5)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the perfect trap
        *place("0", "court", "r1", "r2", "r3"), *court("0"), *who("0", "r1", -0.50, 0.0, PI2 - 0.55), *who("0", "r2", 0.50, 0.0, -PI2 + 0.55), *who("0", "r3", 0.0, 0.48, 0.0), ("0.3", "r1", dict(lean=0.10, armL=(-1.2, 0.1)), 0.4), ("0.3", "r2", dict(lean=0.10, joy=0.8), 0.4), ("0.4", "r3", dict(lean=0.12, joy=0.8), 0.4), *nod("m:right+0.0", "r2", 5), *nod("m:right+0.2", "r3", 5), ("m:right+0.1", "r1", dict(joy=1.0, arms=(-1.05, -0.20)), 0.3),
        # with big smiles: should we pay taxes to Caesar?
        *place("b1-0.10", "court", "jes", "r1", "r2"), *court("b1-0.10"), *who("b1-0.10", "jes", 0.62, 0.0, -PI2 + 0.55), *who("b1-0.10", "r1", -1.1, -0.05, PI2 - 0.5, joy=1.0), *who("b1-0.10", "r2", -1.5, 0.45, PI2 - 0.5, joy=1.0), ("b1-0.05", "r1", dict(x=-0.26), 1.1), ("b1-0.05", "r2", dict(x=-0.72), 1.1), ("m:teach-0.05", "r1", dict(arms=(-0.6, 0.6), lean=0.18), 0.35),
        *place("m:should-0.12", "court", "r1", "r2", "r3"), *court("m:should-0.12"), *who("m:should-0.12", "r1", 0.0, -0.05, 0.25, s=1.02, joy=1.0, armL=(-1.2, 0.35), head=(0, 0.10, 0)), *who("m:should-0.12", "r2", -0.62, 0.45, 0.35, joy=1.0), *who("m:should-0.12", "r3", 0.62, 0.45, -0.1, joy=1.0),
        # yes: angry people. no: soldiers
        *place("b2-0.10", "court", "wom", "r3", "r4", things=("wdY",)), *court("b2-0.10"), *who("b2-0.10", "wom", 0.0, 0.10, 0.0, sad=1.0, arms="hips"), *who("b2-0.10", "r3", -0.66, 0.25, 0.3, sad=1.0, armL=(-2.1, 0.3)), *who("b2-0.10", "r4", 0.66, 0.25, -0.3, sad=1.0, armR=(-2.1, 0.3)), *thing("b2-0.10", "wdY", 0.0, -0.05, 0.0, 1.0, 1.42), *[(f"m:yes+{0.3 + 0.2 * i:.1f}", n, dict([(a, (-1.7 if i % 2 else -2.2, 0.3))]), 0.18) for i in range(7) for n, a in (("r3", "armL"), ("r4", "armR"))],
        *place("m:no-0.12", "court", things=("wdN", "legA")), *court("m:no-0.12"), *thing("m:no-0.12", "legA", 0.0, 0.10, 0.0, 1.15), *thing("m:no-0.12", "wdN", 0.0, -0.25, 0.0, 1.0, 1.72), ("m:no-0.05", "legA", dict(y=-0.25), 1.6),
        # show me the coin
        *place("b3-0.10", "court", "jes"), *court("b3-0.10"), *who("b3-0.10", "jes", 0.0, 0.0, 0.0, s=1.04), ("m:show-0.05", "jes", dict(armL=(-1.15, 0.15), joy=0.4), 0.35),
        # he held it up: whose face is this?
        *place("b4-0.10", "court", "jes", "r1", things=("coinS",)), *court("b4-0.10"), *who("b4-0.10", "jes", 0.46, 0.0, -PI2 + 0.6), *who("b4-0.10", "r1", -0.50, 0.0, PI2 - 0.55, armL=(-1.45, 0.05)), *held("b4-0.10", "coinS", "r1.L", 0.0, -0.07, 0.03, 1.0), ("b4+0.2", "jes", dict(armR=(-1.45, 0.05)), 0.35), ("b4+0.7", "coinS", dict(hold="jes.R"), 0.04), ("b4+0.75", "r1", dict(armL="down"), 0.3), ("m:held-0.05", "jes", dict(armR=(-1.62, -0.05)), 0.35),
        *place("m:whose-0.12", "court", things=("coinB",)), *court("m:whose-0.12"), *thing("m:whose-0.12", "coinB", 0.0, -0.10, -0.25, 1.0, 0.98), ("m:whose-0.05", "coinB", dict(rz=0.10), 1.6),
        # Caesar's
        *place("b5-0.10", "court", "r1", "r2", "r3"), *court("b5-0.10"), *who("b5-0.10", "r1", -0.46, 0.0, 0.2), *who("b5-0.10", "r2", 0.46, 0.0, -0.2), *who("b5-0.10", "r3", 0.0, 0.50, 0.0), *[(f"m:say+{0.05 * i:.2f}", n, dict(arms=(-0.75, 0.42), head=(0.10, 0, 0)), 0.25) for i, n in enumerate(("r1", "r2", "r3"))],
        # give Caesar what is Caesar's, and God what is God's
        *place("b6-0.10", "court", "jes", "r1", things=("coinS",)), *court("b6-0.10"), *who("b6-0.10", "jes", 0.46, 0.0, -PI2 + 0.6, armR=(-1.62, -0.05)), *held("b6-0.10", "coinS", "jes.R", 0.0, -0.07, 0.03, 1.0), *who("b6-0.10", "r1", -0.50, 0.0, PI2 - 0.55), ("m:give+0.5", "jes", dict(armR=(-1.45, 0.05)), 0.4), ("m:give+0.6", "r1", dict(armL=(-1.45, 0.05)), 0.35), ("m:give+1.1", "coinS", dict(hold="r1.L"), 0.04), ("m:give+1.2", "jes", dict(armR="down"), 0.35), ("m:give+1.3", "r1", dict(armL=(-1.0, 0.0), head=(0.2, 0, 0)), 0.35),
        *place("m:god-0.12", "court", "jes", things=("gl",)), *court("m:god-0.12"), *who("m:god-0.12", "jes", 0.0, 0.0, 0.0, s=1.04, armL=(-1.2, 0.25)), ("m:god+0.1", "jes", dict(armL=(-2.75, 0.25), head=(-0.20, 0, 0)), 0.5), *thing("m:god-0.12", "gl", 0.0, 0.30, 0.0, 0.0, 1.20), ("m:god+0.1", "gl", dict(s=1.0), 0.8),
        # they just walked away
        *place("b7-0.10", "court", "r1", "r2", "r3"), *court("b7-0.10"), *who("b7-0.10", "r1", -0.50, 0.0, 0.1), *who("b7-0.10", "r2", 0.50, 0.0, -0.1), *who("b7-0.10", "r3", 0.0, 0.45, 0.0), ("b7+0.4", "r1", dict(armL=(-2.05, -0.22)), 0.3), ("b7+0.7", "r2", dict(head=(0, 0, 0.5)), 0.3), ("b7+0.9", "r1", dict(head=(0, 0, 0.5)), 0.3), ("m:just-0.2", "r1", dict(face=-PI2, arms="down", head=(0.25, 0, 0)), 0.3), ("m:just-0.2", "r2", dict(face=PI2, head=(0.25, 0, 0)), 0.3), ("m:just-0.1", "r3", dict(face=-PI2, head=(0.25, 0, 0)), 0.3), ("m:just+0.05", "r1", dict(x=-1.6), 1.3), ("m:just+0.05", "r2", dict(x=1.6), 1.3), ("m:just+0.15", "r3", dict(x=-1.7), 1.6),
        # Caesar's face was on the coin. God made you to look like him
        *place("b8-0.10", "court", things=("coinB",)), *court("b8-0.10"), *thing("b8-0.10", "coinB", 0.0, -0.10, 0.18, 1.0, 0.98), ("b8-0.05", "coinB", dict(rz=-0.10), 2.8), ("m:so-0.05", "coinB", dict(s=1.12), 0.2), ("m:so+0.2", "coinB", dict(s=1.0), 0.25),
        *place("m:but-0.12", "court", "kid", "wom", "r4", things=("gl",)), *court("m:but-0.12"), *who("m:but-0.12", "kid", 0.0, -0.30, 0.0, s=1.05), *who("m:but-0.12", "wom", -0.55, 0.15, 0.2), *who("m:but-0.12", "r4", 0.55, 0.15, -0.2), *thing("m:but-0.12", "gl", 0.0, -0.45, 0.0, 0.0, 0.75), ("m:you-0.2", "gl", dict(s=1.0), 0.6), *[(f"m:you+{0.1 * i:.1f}", n, dict(joy=1.0), 0.3) for i, n in enumerate(("kid", "wom", "r4"))], ("m:you+0.1", "kid", dict(arms=(-0.6, 0.6)), 0.35),
        # so who do you belong to?
        *place("b9-0.10", "court", "pip", things=("coinB",)), *court("b9-0.10"), *thing("b9-0.10", "coinB", -0.42, -0.10, 0.30, 0.72, 0.30), *pip("b9-0.10", 0.32, -0.30, -0.8, s=0.74), ("m:who-0.3", "pip", dict(face=0.0), 0.35), *nod("m:who+0.3", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.98), -90, 5, 4.2, 45, 0.05),
        ("m:should-0.12", (0.0, 0.1, 0.94), -90, 5, 4.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.98), -90, 5, 4.1, 45, 0.05),
        ("m:no-0.12", (0.0, 0.1, 0.98), -90, 5, 4.5, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 1.00), -90, 6, 5.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 1.02), -90, 5, 3.6, 45, 0.05),
        ("m:whose-0.12", (0.0, 0.0, 1.00), -90, 5, 4.1, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.98), -90, 2, 2.6, 45, 0.05),
        ("b6-0.10", (0.0, 0.1, 0.94), -90, 5, 4.0, 45, 0.05),
        ("m:god-0.12", (0.0, 0.0, 1.00), -90, 5, 4.1, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 1.08), -90, 5, 3.9, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 0.94), -90, 5, 4.4, 45, 0.05),
        ("m:but-0.12", (0.0, 0.0, 0.98), -90, 2, 2.7, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.84), -90, 5, 4.0, 45, 0.05),
        (None, (0.0, 0.0, 0.60), -90, 6, 3.9, 45, 0.06),
    ],
    sfx=[("m:yes+0.1", "clonk.wav", 0.05), ("m:no+0.1", "crowd_walk.wav", 0.05), ("b4+0.7", "clink.wav", 0.06), ("m:whose-0.1", "ding.wav", 0.05), ("m:give+1.1", "clink.wav", 0.05), ("m:god+0.3", "sparkle.wav", 0.06), ("m:you+0.0", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

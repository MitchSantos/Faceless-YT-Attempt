"""Little Lamb Stories EP48: the wise king and the two mothers (1 Kings 3:16-28). Family-friendly: the sword is never used."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(hall=("hall", "throne"), plain=("hall",))
WHO = ("king", "ma", "mb", "g1", "g2", "c1", "c2", "pip")
THINGS = ("baby", "basket", "lining", "stand", "sword", "crown", "gleam")
place = places(SETS, WHO, THINGS)
KY = 0.88                                    # the throne
BZ = 0.30                                    # the basket on its stand


def king(t, sit=True, x=0.0, y=KY + 0.05, face=0.0, **ch):
    k = 0.62 if sit else 0.0
    return who(t, "king", x, y, face, **dict(dict(kneel=k, z=0.18 if sit else 0.0, arms=(-0.75, 0.22) if sit else "down"), **ch)) + thing(t, "crown", 0.0, 0.05, 0.0, 1.0, 1.235 - 0.433 * k, hold="king.robe")


def crib(t, x=0.0, y=-0.45, baby=True):
    return thing(t, "stand", x, y, 0.0, 1.0) + thing(t, "basket", x, y, 0.0, 0.80, BZ) + thing(t, "lining", x, y, 0.0, 0.80, BZ) + (thing(t, "baby", x, y, 0.0, 1.30, BZ + 0.03) if baby else [])


def hug(t, n, **ch):
    """The baby in her arms."""
    return thing(t, "baby", 0.0, -0.285, 0.0, 1.30, 0.60, hold=n + ".robe", **ch)


CRIB = ("baby", "basket", "lining", "stand")
HOLD = (-1.02, -0.30)

EP = dict(
    slug="solomon", title="TWO MOTHERS, ONE BABY", ref="1 Kings 3",
    verse=["\u201c\u2026they saw that the wisdom", "of God was in him,", "to do judgment.\u201d"],
    verse_ref="1 KINGS 3:28 (KJV)",
    vo=dict(
        text=("Two women. One baby. And both of them said, \"He's mine!\"\n"
              "They stood in front of King Solomon. Nobody else had seen what happened. It was her word... against hers.\n"
              "\"She took my baby while I was asleep!\"\n"
              "\"No! This one is mine!\"\n"
              "Everybody looked at the king. And then he said something terrible.\n"
              "\"Bring me a sword. Cut the baby in two... and give each of them half.\"\n"
              "The room went silent.\n"
              "One woman said, \"Fine. Then nobody gets him.\"\n"
              "But the other one screamed. \"No! Please! Give him to her! Just let him live!\"\n"
              "And the king smiled.\n"
              "\"Give the baby to her. She is his mother.\"\n"
              "He never wanted to use that sword. He wanted to see the truth.\n"
              "Because a real mother would rather lose her child... than let anyone hurt him.\n"
              "How would you have found the truth?"),
        beats=["Two women", "They stood", "\"She took", "\"No! This", "Everybody", "\"Bring me", "The room", "One woman said", "But the other", "And the king smiled", "\"Give the baby", "He never", "Because a real", "How would"],
        marks={"one": "One baby", "both": "both of", "mine": "He's mine", "solomon": "King Solomon", "seen": "Nobody else", "her": "her word", "against": "against", "asleep": "asleep", "this": "This one", "looked": "looked at", "then": "And then", "terrible": "terrible", "sword": "a sword", "cut": "Cut the", "each": "give each", "half": "half", "silent": "silent", "fine": "Fine", "nobody": "Then nobody",
               "screamed": "screamed", "please": "Please", "give": "Give him", "live": "him live", "smiled": "smiled", "to": "to her", "mother": "his mother", "wanted": "wanted to use", "truth": "the truth", "real": "a real", "lose": "lose her", "hurt": "hurt him", "how": "How would"},
        hold=3.6),
    music=dict(sad="m:terrible", resolve="m:smiled"),
    endcard_at="b13-0.1", card_y=160,
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:then-0.10", "dusk", 0.9), ("m:smiled-0.35", "firstlight", 0.8), ("b11-0.10", "story", 0.04)],
    labels=[("m:silent+0.35", "b7-0.12", "...")],
    tags=[("m:mine-0.25", "b1-0.12", "ma", "MINE!", 46), ("m:mine+0.0", "b1-0.12", "mb", "MINE!", 46)],
    clip_ok=[(n, "*") for n in CRIB + ("sword", "crown", "gleam", "throne", "hall")],
    set=dict(road=False, hills=6, stones=0, trees=[], sun=None, clouds=[], clear=[(-2.6, 2.6, -3.0, 3.0)]),
    cast=dict(
        king=dict(preset="king", robe=(0.17, 0.26, 0.48), hair=(0.16, 0.10, 0.06), s=0.0),
        ma=dict(preset="woman3", robe=(0.66, 0.36, 0.34), cloth=(0.90, 0.80, 0.62), brows=True, s=0.0), mb=dict(preset="woman2", robe=(0.36, 0.50, 0.46), cloth=(0.86, 0.78, 0.68), brows=True, s=0.0),
        g1=dict(preset="soldier", s=0.0), g2=dict(preset="soldier", s=0.0), c1=dict(preset="elder", s=0.0), c2=dict(preset="man2", beard=True, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", x=0.0, y=KY, vis=0.0),
        baby=dict(kind="baby", vis=0.0), basket=dict(kind="cradle", vis=0.0), lining=dict(kind="coat", vis=0.0), stand=dict(kind="stool", vis=0.0, args=dict(h=0.29)),
        sword=dict(kind="royalsword", vis=0.0), crown=dict(kind="crown", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=12.0, r=0.40, count=28, size=0.35)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=24.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # two women, one baby
        *place("0", "plain", "ma", "mb", things=CRIB), *crib("0"), *who("0", "ma", -0.66, -0.30, PI2 - 0.55, arms=(-0.4, 0.1)), *who("0", "mb", 0.66, -0.30, -PI2 + 0.55, arms=(-0.4, 0.1)), ("0.15", "ma", dict(head=(0.15, 0, 0.45)), 0.3), ("0.55", "mb", dict(head=(0.15, 0, -0.45)), 0.3), ("m:one-0.2", "baby", dict(rz=-0.6), 0.25), ("m:one+0.45", "baby", dict(rz=0.6), 0.3), ("m:both-0.1", "baby", dict(rz=0.0), 0.25), ("m:one+0.1", "ma", dict(armL=(-0.9, -0.05)), 0.3), ("m:one+0.5", "mb", dict(armR=(-0.9, -0.05)), 0.3), ("m:both-0.1", "ma", dict(head=(0, 0, -0.1)), 0.3), ("m:both-0.1", "mb", dict(head=(0, 0, 0.1)), 0.3), ("m:mine-0.25", "ma", dict(armL=(-1.15, -0.10), armR=(-1.25, 0.20), lean=-0.16, z=0.0), 0.16), ("m:mine+0.0", "mb", dict(armL=(-1.25, 0.20), armR=(-1.15, -0.10), lean=-0.16), 0.16), *hop("m:mine-0.2", "ma", 2, 0.05, 0.12), *hop("m:mine+0.05", "mb", 2, 0.05, 0.12),
        # before the king
        *place("b1-0.10", "hall", "king", "ma", "mb", "g1", "g2", things=("crown", "baby")), *king("b1-0.10"), *who("b1-0.10", "g1", -0.92, 0.55, 0.35), *who("b1-0.10", "g2", 0.92, 0.55, -0.35), *who("b1-0.10", "ma", -0.45, -0.85, PI - 0.20, arms=(-0.4, 0.2)), *who("b1-0.10", "mb", 0.45, -0.85, PI + 0.20, arms=HOLD), *hug("b1-0.10", "mb"), ("m:solomon+0.1", "king", dict(armR=(-1.0, 0.45)), 0.4),
        *place("m:seen-0.30", "hall", "king", things=("crown",)), *king("m:seen-0.30", armR=(-2.0, -0.50), head=(0.08, 0, 0)), ("m:her-0.05", "king", dict(head=(0.05, 0, -0.55)), 0.35), ("m:against+0.0", "king", dict(head=(0.05, 0, 0.55)), 0.4),
        # she took my baby / no, he is mine
        *place("b2-0.10", "plain", "ma", "c1"), *who("b2-0.10", "ma", -0.02, -0.45, 0.35, sad=0.8, arms="pray"), *who("b2-0.10", "c1", -0.80, 0.50, 0.30), ("b2+0.05", "ma", dict(armL=(-0.7, -0.35), armR=(-1.45, 0.25), lean=-0.10), 0.25), ("m:asleep-0.2", "ma", dict(arms=(-1.10, -0.32), head=(0.10, 0, 0)), 0.35),
        *place("b3-0.10", "plain", "mb", "c2", things=("baby",)), *who("b3-0.10", "mb", 0.02, -0.45, -0.35, sad=0.6, arms=HOLD), *hug("b3-0.10", "mb"), *who("b3-0.10", "c2", 0.80, 0.50, -0.30), *shake("b3+0.05", "mb", 5, 0.28, 0.13), ("m:this-0.05", "mb", dict(face=-0.75, lean=0.06), 0.35),
        # everybody looked at the king
        *place("b4-0.10", "hall", "king", "g1", "g2", "c1", "c2", things=("crown",)), *king("b4-0.10", armR=(-2.0, -0.50), head=(0.12, 0, 0), eyes=1.0), *who("b4-0.10", "g1", -0.92, 0.55, 0.35), *who("b4-0.10", "g2", 0.92, 0.55, -0.35), *who("b4-0.10", "c1", -0.98, -0.42, 0.3), *who("b4-0.10", "c2", 0.98, -0.42, -0.3), *[(f"m:looked+{0.08 * i:.2f}", n, dict(face=f), 0.25) for i, (n, f) in enumerate((("g1", PI2 + 0.25), ("g2", -PI2 - 0.25), ("c1", PI - 0.75), ("c2", PI + 0.75)))],
        *place("m:then-0.10", "hall", "king", things=("crown",)), *king("m:then-0.10", eyes=1.0, head=(0.12, 0, 0)), ("m:then+0.35", "king", dict(eyes=0.0, head=(0.0, 0, 0), proud=0.6), 0.2),
        # bring me a sword
        *place("b5-0.10", "hall", "king", "g1", things=("crown", "sword")), *king("b5-0.10", armR=(-1.45, 0.35), proud=0.7), *who("b5-0.10", "g1", -0.62, -0.35, PI - 0.6, armL=(-1.3, 0.10)), *held("b5-0.10", "sword", "g1.L", 0.0, -0.02, 0.0, 1.0), ("m:sword+0.1", "g1", dict(armL=(-1.9, 0.20)), 0.35),
        *place("m:cut-0.12", "plain", things=CRIB), *crib("m:cut-0.12"), *[(f"m:cut+{0.25 + 0.22 * i:.2f}", "baby", dict(rz=0.28 if i % 2 == 0 else -0.28), 0.2) for i in range(6)],
        *place("m:each-0.15", "plain", "ma", "mb", things=CRIB), *crib("m:each-0.15"), *who("m:each-0.15", "ma", -0.72, -0.30, PI2 - 0.55, arms=(-0.4, 0.1), sad=0.4), *who("m:each-0.15", "mb", 0.72, -0.30, -PI2 + 0.55, arms=(-0.4, 0.1)), ("m:half-0.1", "ma", dict(head=(-0.1, 0, 0), arms=(-1.9, -0.25), sad=1.0), 0.25),
        # silence
        *place("b6-0.10", "hall", "king", "ma", "mb", "g1", "g2", "c1", "c2", things=("crown", "sword") + CRIB), *king("b6-0.10", proud=0.7), *crib("b6-0.10", 0.0, -0.25), *who("b6-0.10", "g1", -0.80, 0.25, 0.75, armL=(-1.5, 0.15)), *held("b6-0.10", "sword", "g1.L", 0.0, -0.02, 0.0, 1.0), *who("b6-0.10", "g2", 1.02, 0.45, -0.35), *who("b6-0.10", "ma", -0.62, -0.80, PI2 + 0.45, arms=(-1.9, -0.25)), *who("b6-0.10", "mb", 0.66, -0.80, -PI2 - 0.45), *who("b6-0.10", "c1", -1.15, -0.20, PI2 + 0.2), *who("b6-0.10", "c2", 1.18, -0.25, -PI2 - 0.2),
        # then nobody gets him
        *place("b7-0.10", "plain", "mb", "c2"), *who("b7-0.10", "mb", 0.02, -0.45, -0.25, arms=(-0.9, -0.42), proud=0.8), *who("b7-0.10", "c2", 0.80, 0.50, -0.30), ("m:fine-0.05", "mb", dict(head=(-0.10, 0.14, 0.35), eyes=1.0), 0.25), ("m:nobody-0.05", "mb", dict(head=(-0.10, -0.12, 0.55), eyes=0.0, armL=(-0.6, 0.75), armR=(-0.6, 0.75)), 0.3), ("m:nobody-0.02", "c2", dict(arms=(-2.3, -0.2)), 0.3),
        # no! please!
        *place("b8-0.10", "plain", "ma", "g1", things=("sword",) + CRIB), *crib("b8-0.10", 0.10, -0.35), *who("b8-0.10", "g1", 0.86, -0.10, -PI2 + 0.35, armR=(-1.5, 0.15)), *held("b8-0.10", "sword", "g1.R", 0.0, -0.02, 0.0, 1.0), *who("b8-0.10", "ma", -1.15, -0.55, PI2 - 0.3, arms=(-1.6, 0.4), sad=1.0), ("m:screamed-0.55", "ma", dict(x=-0.42, lean=-0.10), 0.40), ("m:screamed-0.10", "ma", dict(arms=(-2.1, 0.6), lean=0.05), 0.2),
        *place("m:please-0.45", "plain", "ma"), *who("m:please-0.45", "ma", 0.0, -0.45, 0.0, sad=1.0, arms="pray", kneel=0.0), ("m:please-0.30", "ma", dict(kneel=0.9, arms=(-1.35, -0.34), head=(-0.18, 0, 0)), 0.3), ("m:give-0.05", "ma", dict(armR=(-1.5, 0.45), head=(-0.05, 0, 0.45)), 0.3), ("m:live-0.45", "ma", dict(arms=(-1.35, -0.34), head=(-0.18, 0, 0), eyes=1.0), 0.35), *shake("m:live+0.0", "ma", 4, 0.14, 0.14),
        # the king smiled
        *place("m:smiled-0.60", "hall", "king", things=("crown",)), *king("m:smiled-0.60", head=(0.05, 0, 0)), ("m:smiled-0.1", "king", dict(joy=1.0, head=(-0.08, 0.10, 0)), 0.4),
        *place("b10-0.10", "hall", "king", "ma", "g1", things=("crown", "baby", "gleam")), *king("b10-0.10", False, 0.44, -0.15, -PI2 + 0.45, joy=1.0, arms=(-1.10, -0.22)), *thing("b10-0.10", "baby", 0.0, -0.36, 0.0, 1.30, 0.66, hold="king.robe"), *who("b10-0.10", "ma", -0.46, -0.45, PI2 - 0.45, sad=0.6, kneel=0.0, arms="pray"), *who("b10-0.10", "g1", -1.05, 0.55, 0.35), *thing("b10-0.10", "gleam", 0.0, -0.2, 0.0, 0.8, 0.9, lit=0.0), ("m:to-0.30", "king", dict(lean=-0.20), 0.4), ("m:to-0.15", "ma", dict(arms=(-1.25, -0.10), sad=0.0, lean=-0.10), 0.35),
        *place("m:mother-0.45", "hall", "ma", "king", things=("crown", "baby", "gleam")), *king("m:mother-0.45", False, 0.80, 0.30, -0.45, joy=1.0, armR="hips", armL=(-0.9, 0.3)), *who("m:mother-0.45", "ma", -0.12, -0.45, 0.10, joy=1.0, arms=HOLD, head=(0.20, 0, 0), eyes=1.0), *hug("m:mother-0.45", "ma"), *thing("m:mother-0.45", "gleam", 0.0, -0.1, 0.0, 0.8, 0.9), *[(f"m:mother+{-0.3 + 0.5 * i:.2f}", "ma", dict(rz=0.0, head=(0.20, 0.14 if i % 2 else -0.14, 0)), 0.5) for i in range(3)],
        # he never wanted the sword
        *place("b11-0.10", "hall", "king", "g1", things=("crown", "sword")), *king("b11-0.10", joy=0.5, armR=(-1.2, 0.3)), *who("b11-0.10", "g1", -0.62, -0.35, PI - 0.6, armL=(-1.9, 0.20)), *held("b11-0.10", "sword", "g1.L", 0.0, -0.02, 0.0, 1.0), ("m:wanted-0.05", "king", dict(armR=(-0.8, 0.5), head=(0, 0, -0.25)), 0.3), *shake("m:wanted+0.1", "king", 5, 0.18, 0.14), ("m:wanted+0.25", "g1", dict(armL=(-0.35, 0.10)), 0.5), ("m:wanted+0.25", "sword", dict(rx=2.6, z=-0.02), 0.5),
        *place("m:truth-0.60", "hall", "king", things=("crown",)), *king("m:truth-0.60", joy=0.8, head=(0, 0, 0)), ("m:truth-0.2", "king", dict(armR=(-1.75, -0.30), head=(0.05, 0.08, 0)), 0.35),
        # a real mother
        *place("b12-0.10", "plain", "ma", things=("baby", "gleam")), *who("b12-0.10", "ma", 0.0, -0.45, 0.0, joy=1.0, arms=HOLD, head=(0.22, 0.10, 0)), *hug("b12-0.10", "ma"), *thing("b12-0.10", "gleam", 0.0, -0.1, 0.0, 0.8, 0.9), ("m:lose-0.1", "ma", dict(head=(0.0, 0, 0.35), sad=0.6), 0.5), ("m:hurt-0.6", "ma", dict(head=(0.24, -0.10, 0), sad=0.0, eyes=1.0), 0.5), ("m:hurt-0.5", "baby", dict(rz=0.2), 0.4),
        # how would you have found the truth?
        *place("b13-0.10", "hall", "king", "pip", things=("crown",)), *king("b13-0.10", joy=0.8), *pip("b13-0.10", 0.62, -0.62, -0.5), ("m:how+0.3", "king", dict(armR=(-2.0, -0.50), head=(0.05, 0.10, 0)), 0.5), ("m:how+0.6", "pip", dict(look=0.5, face=-0.2), 0.5),
    ],
    shots=[
        ("b1-0.10", (0.0, -0.3, 0.72), -90, 7, 4.5, 45, 0.10),
        ("m:seen-0.30", (0.0, 0.1, 0.90), -90, 6, 5.0, 45, 0.08),
        ("b2-0.10", (0.0, KY, 0.92), -90, 3, 3.0, 46, 0.10),
        ("b3-0.10", (0.0, -0.4, 0.86), -90, 3, 3.3, 46, 0.08),
        ("b4-0.10", (0.0, -0.4, 0.86), -90, 3, 3.3, 46, 0.08),
        ("m:then-0.10", (0.0, 0.1, 0.86), -90, 5, 5.0, 45, 0.08),
        ("b5-0.10", (0.0, KY, 0.96), -90, 2, 2.7, 47, 0.14),
        ("m:cut-0.12", (0.0, 0.1, 0.92), -90, 4, 4.4, 45, 0.08),
        ("m:each-0.15", (0.0, -0.45, 0.46), -90, 14, 1.9, 47, 0.10),
        ("b6-0.10", (0.0, -0.3, 0.72), -90, 7, 4.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 0.82), -90, 8, 5.4, 45, 0.04),
        ("b8-0.10", (0.05, -0.4, 0.88), -90, 3, 3.1, 46, 0.08),
        ("m:please-0.45", (0.0, -0.3, 0.72), -90, 6, 4.4, 45, 0.06),
        ("m:smiled-0.60", (0.0, -0.45, 0.62), -90, 6, 2.9, 46, 0.12),
        ("b10-0.10", (0.0, KY, 0.98), -90, 2, 2.6, 47, 0.10),
        ("m:mother-0.45", (0.0, -0.3, 0.80), -90, 5, 4.0, 45, 0.08),
        ("b11-0.10", (0.10, -0.3, 0.84), -90, 4, 3.6, 46, 0.10),
        ("m:truth-0.60", (0.0, 0.1, 0.92), -90, 4, 4.4, 45, 0.06),
        ("b12-0.10", (0.0, KY, 0.96), -90, 2, 2.8, 47, 0.10),
        ("b13-0.10", (0.0, -0.45, 0.84), -90, 3, 2.7, 47, 0.12),
        (None, (0.05, 0.1, 0.62), -90, 7, 5.0, 45, 0.10),
    ],
    sfx=[("m:mine-0.2", "boing.wav", 0.06), ("m:mine+0.05", "boing.wav", 0.06), ("m:looked-0.05", "crowd_walk.wav", 0.05), ("m:sword+0.05", "clink.wav", 0.16), ("m:half-0.05", "clonk_big.wav", 0.08), ("m:silent+0.45", "drip.wav", 0.12), ("m:screamed-0.5", "stomp.wav", 0.09), ("m:smiled-0.1", "sparkle.wav", 0.10), ("m:mother-0.4", "sparkle.wav", 0.10), ("m:wanted+0.6", "clonk.wav", 0.09)],
)

if __name__ == "__main__":
    stage.main(EP)

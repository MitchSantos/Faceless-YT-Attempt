"""Little Lamb Stories EP156: the mountain where his face shone (Matthew 17:1-8). Family-friendly; the Father only as a bright cloud and a voice."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(top=("rkA", "rkB"), way=("sin",), out=())
WHO = ("jes", "jsh", "pet", "jam", "joh", "mos", "elj", "pip")
THINGS = ("sunB", "sunC", "front", "gl", "stfM", "t1", "t2", "t3", "cwl", "cl1", "cl2", "cl3")
place = places(SETS, WHO, THINGS)


def top(t):
    """The mountain top: rocks, and the clouds lower than we are."""
    return thing(t, "rkA", -1.45, 1.7, 0.4, 1.2) + thing(t, "rkB", 1.50, 1.9, 2.0, 1.2) + thing(t, "cl1", -1.5, 5.0, 0.0, 1.2, 0.55) + thing(t, "cl2", 1.4, 5.6, 0.0, 1.5, 0.75)


def bright(t, x=0.0, y=0.10, s=1.0, **ch):
    """Jesus as light: white clothes, the sun behind him."""
    return who(t, "jsh", x, y, 0.0, **{**dict(s=s), **ch}) + thing(t, "sunB", x, y + 0.75, 0.0, 1.55, 1.02) + thing(t, "gl", x, y + 0.2, 0.0, 1.0, 0.9) + thing(t, "front", x + 0.2, -1.6, 0.0, 1.0, 1.5)


def three(t, **ch):
    """Peter, James and John, down in front, their backs half to us."""
    return who(t, "pet", -0.80, -0.50, PI2 + 0.55, **{**dict(s=0.84), **ch}) + who(t, "jam", 0.92, -0.25, -PI2 - 0.55, **{**dict(s=0.84), **ch}) + who(t, "joh", 0.60, -0.80, PI + 0.4, **{**dict(s=0.80), **ch})


EP = dict(
    slug="shine", title="HIS FACE SHONE LIKE THE SUN", ref="Matthew 17",
    verse=["\u201cAnd Jesus came and touched them,", "and said, Arise,", "and be not afraid.\u201d"],
    verse_ref="MATTHEW 17:7 (KJV)",
    vo=dict(
        text=("His face started to shine. Like the sun.\n"
              "Jesus took three of his friends up a high mountain. Peter, and James, and John.\n"
              "And right in front of them, he changed. His face was shining! And his clothes were as white as light!\n"
              "And two men were talking with him. Moses! And Elijah! And they had lived hundreds and hundreds of years before!\n"
              "And Peter had no idea what to say. So of course... he said something.\n"
              "\"This is great! Let's put up three tents! One for you! And one for Moses! And one for Elijah!\"\n"
              "And he was still talking, when a bright cloud came. And a voice said, \"This is my Son. And I love him. Listen to him.\"\n"
              "And they fell down on their faces. They were so scared.\n"
              "And then, somebody touched them. \"Get up. Don't be afraid.\" And they looked up. And it was just Jesus.\n"
              "So when do you talk... when you should be listening?"),
        beats=["His face started to", "Jesus took three of", "And right in front", "And two men were", "And Peter had no", "\"This is great! Let's", "And he was still", "And they fell down", "And then, somebody touched", "So when do you"],
        marks={"sun": "Like the sun", "took": "Jesus took three", "pet": "Peter, and James", "chg": "he changed", "white": "And his clothes", "two": "And two men", "mos": "Moses!", "eli": "And Elijah!", "lived": "And they had lived", "idea": "had no idea", "said": "he said something", "great": "\"This is great", "one": "One for you", "tmos": "And one for Moses", "teli": "And one for Elijah", "still": "And he was still", "cloud": "when a bright cloud", "voice": "And a voice said", "listen": "Listen to him", "fell": "And they fell", "touch": "somebody touched", "up": "\"Get up", "look": "And they looked up", "just": "And it was just", "when": "So when do you", "should": "when you should be"},
        hold=3.6),
    music=dict(sad="b7", resolve="m:touch"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    tags=[("m:mos-0.05", "b4-0.12", "mos", "MOSES", 44), ("m:eli-0.05", "b4-0.12", "elj", "ELIJAH", 44)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB", "sin")],
    touch=[("jes", "pet")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jes=dict(preset="jesus", s=0.0), jsh=dict(preset="jesus", robe=(1.0, 1.0, 1.0), mantle=(1.0, 1.0, 1.0), s=0.0), pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), jam=dict(preset="man1", robe=(0.36, 0.44, 0.30), brows=True, s=0.0), joh=dict(preset="man4", robe=(0.30, 0.42, 0.52), hair=(0.34, 0.20, 0.10), beard=False, brows=True, s=0.0),
        mos=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0), elj=dict(preset="elder", robe=(0.36, 0.25, 0.19), cloth=(0.34, 0.40, 0.56), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), sin=dict(kind="sinai", vis=0.0, args=dict(h=2.6, r=2.1)), sunB=dict(kind="sunball", vis=0.0), sunC=dict(kind="sunball", vis=0.0), front=dict(kind="glow", vis=0.0, args=dict(power=60.0, r=0.01, count=0, size=0.8)), gl=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.7, count=110, size=0.4)), stfM=dict(kind="staff", vis=0.0), t1=dict(kind="tent", vis=0.0), t2=dict(kind="tent", vis=0.0), t3=dict(kind="tent", vis=0.0), cwl=dict(kind="cloudwall", vis=0.0), cl1=dict(kind="cloud", vis=0.0), cl2=dict(kind="cloud", vis=0.0), cl3=dict(kind="cloud", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # his face started to shine
        *place("0", "top", "jes", "jsh", things=("sunB", "gl", "front", "cl1", "cl2")), *top("0"), *who("0", "jes", 0.0, 0.10, 0.0, s=1.04, head=(-0.12, 0, 0)), *bright("0", s=1.04, head=(-0.12, 0, 0)), ("0", "jsh", dict(s=0.0), 0.02), ("0", "sunB", dict(s=0.05), 0.02), ("0", "gl", dict(vis=0.0), 0.02), ("0", "front", dict(vis=0.0), 0.02), ("0.35", "sunB", dict(s=1.55), 1.2), ("0.8", "gl", dict(vis=1.0), 0.02), ("0.8", "front", dict(vis=1.0), 0.02), ("0.95", "jes", dict(s=0.0), 0.02), ("0.95", "jsh", dict(s=1.04), 0.02), ("m:sun+0.0", "sunB", dict(s=1.75), 0.4),
        # he took three of his friends up a high mountain
        *place("b1-0.10", "way", "jes", "pet", "jam", "joh"), *thing("b1-0.10", "sin", 0.55, 3.2, 0.0, 1.0), *[k for i, n in enumerate(("jes", "pet", "jam", "joh")) for k in who("b1-0.10", n, -0.75 - 0.50 * i, 0.10 * (i % 2), PI2 - 0.45, s=0.86) + [("b1-0.05", n, dict(x=0.85 - 0.50 * i), 3.0)]],
        *place("m:pet-0.12", "way", "pet", "jam", "joh"), *thing("m:pet-0.12", "sin", 0.2, 3.4, 0.0, 1.0), *who("m:pet-0.12", "pet", -0.62, 0.0, 0.2), *who("m:pet-0.12", "jam", 0.0, 0.0, 0.0), *who("m:pet-0.12", "joh", 0.62, 0.0, -0.2), *hop("m:pet+0.0", "pet", 1, 0.09), *hop("m:pet+0.75", "jam", 1, 0.09), *hop("m:pet+1.5", "joh", 1, 0.09),
        # right in front of them, he changed
        *place("b2-0.10", "top", "jsh", "pet", "jam", "joh", things=("sunB", "gl", "front", "cl1", "cl2")), *top("b2-0.10"), *bright("b2-0.10", 0.0, 0.35, 0.98), *three("b2-0.10"), ("m:chg+0.0", "sunB", dict(s=1.85), 0.5), *[(f"m:chg+{0.1 + 0.1 * i:.1f}", n, dict(arms=(-2.3, 0.1)), 0.3) for i, n in enumerate(("pet", "jam", "joh"))],
        *place("m:white-0.12", "top", "jsh", things=("sunB", "gl", "front", "cl1", "cl2")), *top("m:white-0.12"), *bright("m:white-0.12", 0.0, 0.0, 1.06, arms=(-0.45, 0.65)),
        # two men were talking with him: Moses, Elijah
        *place("b3-0.10", "top", "jsh", "mos", "elj", things=("sunB", "gl", "front", "stfM", "cl1", "cl2")), *top("b3-0.10"), *bright("b3-0.10", 0.0, 0.20, 0.98), *who("b3-0.10", "mos", -0.74, 0.05, PI2 - 0.75, s=0.92), *who("b3-0.10", "elj", 0.74, 0.05, -PI2 + 0.75, s=0.92), *held("b3-0.10", "stfM", "mos.R", 0.0, -0.05, 0.10, 1.0), ("m:two+0.3", "mos", dict(armL=(-1.0, 0.3)), 0.3), ("m:two+0.6", "jsh", dict(head=(0, 0, -0.35)), 0.3), ("m:mos-0.05", "mos", dict(face=0.15, armL="down"), 0.3), ("m:eli-0.05", "elj", dict(face=-0.15), 0.3), ("m:lived+0.3", "jsh", dict(head=(0, 0, 0.35)), 0.4),
        # Peter had no idea what to say. So he said something
        *place("b4-0.10", "top", "pet", "jam", "joh", things=("cl1", "cl2")), *top("b4-0.10"), *who("b4-0.10", "pet", 0.0, -0.05, 0.15, s=1.0, armL=(-2.05, -0.22), head=(0, 0.10, 0.3)), *who("b4-0.10", "jam", -0.70, 0.35, 0.4, s=0.90), *who("b4-0.10", "joh", 0.70, 0.35, -0.4, s=0.90), ("m:idea+0.5", "pet", dict(head=(0, -0.10, -0.4)), 0.35), ("m:said-0.1", "pet", dict(armL=(-2.6, 0.35), joy=1.0, head=(0, 0, 0), face=0.0), 0.25), ("m:said+0.2", "jam", dict(head=(0, 0, 0.5)), 0.3), ("m:said+0.3", "joh", dict(head=(0, 0, -0.5)), 0.3),
        # let's put up three tents!
        *place("b5-0.10", "top", "pet", things=("t1", "t2", "t3", "cl1", "cl2")), *top("b5-0.10"), *who("b5-0.10", "pet", 0.0, -0.45, 0.0, s=0.88, joy=1.0, arms=(-0.8, 0.9)), *thing("b5-0.10", "t1", -0.98, 0.75, 0.0, 0.0), *thing("b5-0.10", "t2", 0.98, 0.75, 0.0, 0.0), *thing("b5-0.10", "t3", 0.0, 1.9, 0.0, 0.0), ("m:one-0.05", "t3", dict(s=2.1), 0.22), ("m:tmos+0.3", "t1", dict(s=1.35), 0.22), ("m:teli+0.3", "t2", dict(s=1.35), 0.22), ("m:one-0.05", "pet", dict(arms=(-2.5, 0.3)), 0.2), ("m:tmos+0.2", "pet", dict(armL="down", armR=(-1.6, 0.8), face=-0.2), 0.2), ("m:teli+0.2", "pet", dict(armR="down", armL=(-1.6, 0.8), face=0.2), 0.2), *hop("m:one+0.1", "pet", 2, 0.08),
        # he was still talking, when a bright cloud came
        *place("b6-0.10", "top", "pet", "jam", "joh", things=("cwl", "front", "cl1", "cl2")), *top("b6-0.10"), *who("b6-0.10", "pet", -0.05, -0.10, 0.25, s=0.92, armL=(-1.5, 0.6), joy=0.8), *who("b6-0.10", "jam", -0.72, 0.0, 0.3, s=0.88), *who("b6-0.10", "joh", 0.66, 0.0, -0.3, s=0.88), *[(f"b6+{0.1 + 0.25 * i:.2f}", "pet", dict(armL=(-1.2 if i % 2 else -1.8, 0.6)), 0.22) for i in range(6)], *thing("b6-0.10", "cwl", 0.0, 4.2, 0.0, 1.0, 2.9), ("m:cloud-0.2", "cwl", dict(y=1.3, z=0.15), 1.4), *thing("b6-0.10", "front", 0.2, -1.6, 0.0, 0.4, 1.5), *[(f"m:cloud+{0.5 + 0.1 * i:.1f}", n, dict(face=PI, arms=(-0.4, 0.4), joy=0.0), 0.35) for i, n in enumerate(("jam", "joh", "pet"))], ("m:voice+0.0", "cwl", dict(s=1.06), 1.5), ("m:listen-0.1", "pet", dict(armL=(-2.2, -0.30), armR=(-2.2, -0.30)), 0.3),
        # they fell down on their faces
        *place("b7-0.10", "top", "pet", "jam", "joh", things=("cwl", "front", "cl1", "cl2")), *top("b7-0.10"), *thing("b7-0.10", "cwl", 0.0, 1.5, 0.0, 1.0, 0.15), *thing("b7-0.10", "front", 0.2, -1.6, 0.0, 0.5, 1.5), *[k for n, x, y, f in (("jam", -0.68, 0.05, 0.3), ("pet", 0.0, -0.20, 0.0), ("joh", 0.68, 0.05, -0.3)) for k in who("b7-0.10", n, x, y, f, s=0.92, arms=(-2.2, -0.28)) + [("b7+0.1", n, dict(kneel=1.0, lean=0.42, head=(0.45, 0, 0), arms=(-2.6, -0.15)), 0.45)]],
        # somebody touched them: it was just Jesus
        *place("b8-0.10", "top", "pet", "jes", "joh", things=("cl1", "cl2")), *top("b8-0.10"), *who("b8-0.10", "pet", -0.25, -0.15, 0.35, s=0.92, kneel=1.0, lean=0.38, head=(0.42, 0, 0), arms=(-2.5, -0.15)), *who("b8-0.10", "joh", -0.85, 0.30, 0.4, s=0.88, kneel=1.0, lean=0.38, head=(0.42, 0, 0), arms=(-2.5, -0.15)), *who("b8-0.10", "jes", 0.42, 0.10, -0.80, s=0.98), ("m:touch-0.05", "jes", dict(armR=(-0.85, 0.05), lean=0.12), 0.4), ("m:up-0.05", "jes", dict(armR=(-1.3, 0.25), lean=0.0, joy=0.6), 0.4), ("m:up+0.7", "pet", dict(lean=0.0, head=(-0.15, 0, 0.2), arms="down"), 0.5), ("m:up+0.9", "joh", dict(lean=0.0, head=(-0.12, 0, 0.2), arms="down"), 0.5),
        *place("m:look-0.12", "top", "jes", "pet", "jam", "joh", things=("cl1", "cl2")), *top("m:look-0.12"), *who("m:look-0.12", "jes", 0.0, 0.40, 0.0, s=1.0), *who("m:look-0.12", "pet", -0.62, -0.10, PI2 - 0.3, s=0.88, kneel=0.7, head=(-0.15, 0, 0)), *who("m:look-0.12", "jam", 0.62, -0.05, -PI2 + 0.3, s=0.88, kneel=0.7, head=(-0.15, 0, 0)), *who("m:look-0.12", "joh", 0.80, 0.55, -PI2 + 0.3, s=0.86, kneel=0.7), ("m:look+0.3", "pet", dict(head=(0, 0, 0.7)), 0.3), ("m:look+0.8", "pet", dict(head=(-0.1, 0, 0)), 0.3), ("m:just-0.05", "jes", dict(joy=1.0, arms=(-0.45, 0.65)), 0.4),
        # when do you talk, when you should be listening?
        *place("b9-0.10", "top", "pet", "pip", things=("cl1", "cl2")), *top("b9-0.10"), *who("b9-0.10", "pet", -0.42, 0.05, 0.3, armR=(-2.15, -0.26), armL=(-2.15, -0.26)), *pip("b9-0.10", 0.40, -0.30, -0.6, s=0.72), ("m:when+0.5", "pip", dict(face=0.0), 0.35), *nod("m:should+0.3", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 1.02), -90, 4, 3.6, 45, 0.05),
        ("m:pet-0.12", (0.0, 0.2, 1.05), -90, 6, 5.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.92), -90, 5, 4.4, 45, 0.05),
        ("m:white-0.12", (0.0, 0.1, 0.92), -90, 7, 5.2, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.00), -90, 4, 3.7, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.98), -90, 5, 4.7, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.96), -90, 5, 4.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.2, 0.96), -90, 7, 5.6, 45, 0.05),
        ("b7-0.10", (0.0, 0.1, 1.05), -90, 5, 5.0, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.78), -90, 8, 4.6, 45, 0.05),
        ("m:look-0.12", (-0.10, 0.0, 0.86), -90, 6, 4.4, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 0.92), -90, 5, 4.6, 45, 0.05),
        (None, (0.0, 0.0, 0.79), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("0.35", "power-up.wav", 0.03), ("0.95", "sparkle.wav", 0.08), ("m:chg+0.0", "sparkle.wav", 0.07), ("m:one-0.02", "puff.wav", 0.05), ("m:tmos+0.3", "puff.wav", 0.05), ("m:teli+0.3", "puff.wav", 0.05), ("m:cloud+0.0", "wind_mighty.wav", 0.04), ("m:touch+0.3", "sparkle.wav", 0.04)],
)

if __name__ == "__main__":
    stage.main(EP)

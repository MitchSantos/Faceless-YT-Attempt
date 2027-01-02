"""Little Lamb Stories EP144: he touched him first (Mark 1:40-45). Told gently: the man is never a joke. Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("rkA", "ol"), wild=("rkA", "rkB"), town=("hsA", "hsB", "ol"), out=())
WHO = ("lep", "wel", "jes", "pet", "wom", "man", "kid", "pip")
THINGS = ("bdA", "bdC", "gl", "moonA", "strs", "fir", "bwl", "crw")
place = places(SETS, WHO, THINGS)


def road(t):
    return thing(t, "rkA", -1.45, 2.1, 0.4, 1.1) + thing(t, "ol", 1.35, 2.1, 0.0, 1.2)


def wild(t):
    return thing(t, "rkA", -1.35, 1.9, 0.4, 1.5) + thing(t, "rkB", 1.45, 2.2, 2.0, 1.6)


def town(t):
    return thing(t, "hsA", -0.95, 1.9, 0.12, 1.5) + thing(t, "hsB", 1.05, 2.1, -0.15, 1.4)


def lep(t, x, y, face, **ch):
    """The sick man: strips of cloth wound round his robe."""
    return who(t, "lep", x, y, face, **ch) + held(t, "bdA", "lep.robe", 0.0, 0.0, 0.0, 1.0)


EP = dict(
    slug="touch", title="HE TOUCHED HIM FIRST", ref="Mark 1",
    verse=["\u201cAnd Jesus, moved with compassion,", "put forth his hand,", "and touched him\u2026\u201d"],
    verse_ref="MARK 1:41 (KJV)",
    vo=dict(
        text=("Nobody was allowed to touch him. Nobody.\n"
              "He had a skin disease. And in those days, that meant that he had to live outside. Alone.\n"
              "And when somebody came near, he had to shout, \"Stay away! Stay away!\"\n"
              "But one day, he saw Jesus. And he didn't shout. He came close. And he went down on his knees.\n"
              "\"If you want to,\" he said, \"you can make me clean.\"\n"
              "Now, Jesus could have done it with one word. From far away.\n"
              "But he put out his hand. And he touched him.\n"
              "\"I want to,\" he said. \"Be clean.\" And it was gone! Just like that!\n"
              "And Jesus told him, \"Don't tell anybody.\" So of course... he told everybody.\n"
              "He touched him first. And then he was well. So who needs you to come a little closer?"),
        beats=["Nobody was allowed to", "He had a skin", "And when somebody came", "But one day, he", "\"If you want to,\"", "Now, Jesus could have", "But he put out", "\"I want to,\" he", "And Jesus told him,", "He touched him first."],
        marks={"nob": "Nobody.", "days": "And in those days", "alone": "Alone.", "shout": "he had to shout", "stay": "\"Stay away", "saw": "he saw Jesus", "close": "He came close", "knees": "And he went down", "clean": "you can make me", "far": "From far away", "touched": "And he touched him", "want": "I want to", "be": "\"Be clean", "gone": "And it was gone", "dont": "\"Don't tell", "course": "So of course", "every": "he told everybody", "then": "And then he was well", "who": "So who needs"},
        hold=3.6),
    music=dict(sad="b0", resolve="b6"),
    endcard_at="b9-0.1",
    push=False, hands=False, near={("jes", "lep"): 0.40, ("jes", "wel"): 0.40},
    mood=[("0", "story", 0.04), ("m:days-0.12", "dusk", 0.04), ("m:alone-0.40", "night", 0.04), ("b2-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB", "ol", "hsA", "hsB")],
    touch=[("jes", "lep"), ("jes", "wel"), ("wel", "man"), ("wel", "wom"), ("wel", "kid")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        lep=dict(preset="man4", robe=(0.40, 0.40, 0.44), hair=(0.30, 0.19, 0.11), brows=True, s=0.0), wel=dict(preset="man4", robe=(0.40, 0.40, 0.44), hair=(0.30, 0.19, 0.11), brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), wom=dict(preset="woman2", brows=True, s=0.0), man=dict(preset="man1", brows=True, s=0.0), kid=dict(preset="girl", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), hsA=dict(kind="house", vis=0.0), hsB=dict(kind="house", vis=0.0, args=dict(wall="wall")), bdA=dict(kind="clothbands", vis=0.0), bdC=dict(kind="ragheap", vis=0.0, args=dict(r=0.15, count=9)), gl=dict(kind="glow", vis=0.0, args=dict(power=12.0, r=0.5, count=50, size=0.4)), moonA=dict(kind="moon", vis=0.0), strs=dict(kind="stars", vis=0.0), fir=dict(kind="fire", vis=0.0), bwl=dict(kind="soupbowl", vis=0.0), crw=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 5)))), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # nobody was allowed to touch him
        *place("0", "road", "lep", "man", "wom", things=("bdA",)), *road("0"), *lep("0", 0.0, 0.0, 0.0, sad=1.0, head=(0.18, 0, 0)), *who("0", "man", -0.64, 0.45, PI2 - 0.4, arms=(-1.5, 0.3)), *who("0", "wom", 0.64, 0.45, -PI2 + 0.4, arms=(-1.5, 0.3)), ("0.5", "man", dict(x=-0.86, lean=-0.10), 0.8), ("0.6", "wom", dict(x=0.86, lean=-0.10), 0.8), ("m:nob+0.1", "lep", dict(head=(0.35, 0, 0)), 0.5),
        # he had to live outside. Alone
        *place("b1-0.10", "road", "lep", things=("bdA",)), *road("b1-0.10"), *lep("b1-0.10", 0.0, 0.0, 0.25, sad=1.0, s=1.02, armL=(-1.2, 0.15), head=(0.30, 0, 0.2)), ("b1+0.6", "lep", dict(armL=(-0.9, -0.1)), 0.5),
        *place("m:days-0.12", "town", "lep", things=("bdA",)), *town("m:days-0.12"), *lep("m:days-0.12", 0.0, 0.10, PI2 - 0.2, sad=1.0, head=(0.25, 0, 0)), ("m:days-0.05", "lep", dict(x=0.50, y=-0.60), 3.6),
        *place("m:alone-0.40", "wild", "lep", things=("bdA", "moonA", "strs", "fir")), *wild("m:alone-0.40"), *thing("m:alone-0.40", "strs", 0.0, 6.0), *thing("m:alone-0.40", "moonA", 0.55, 4.4, 0.0, 1.0, 2.75), *lep("m:alone-0.40", -0.30, 0.10, 0.45, kneel=0.7, sad=1.0, head=(0.25, 0, 0), arms=(-0.9, -0.2)), *thing("m:alone-0.40", "fir", 0.45, -0.25, 0.0, 0.45),
        # Stay away!
        *place("b2-0.10", "road", "lep", "man", "kid", things=("bdA",)), *road("b2-0.10"), *lep("b2-0.10", 0.62, 0.10, -PI2 + 0.45, sad=0.8), *who("b2-0.10", "man", -1.35, 0.15, PI2 - 0.4), *who("b2-0.10", "kid", -0.95, -0.22, PI2 - 0.4, s=0.95), ("b2-0.05", "man", dict(x=-0.62), 1.6), ("b2-0.05", "kid", dict(x=-0.20), 1.6), ("m:stay-0.1", "lep", dict(arms=(-1.5, 0.45)), 0.2), *[(f"m:stay+{0.15 + 0.22 * i:.2f}", "lep", dict(arms=(-1.3 if i % 2 else -1.7, 0.45)), 0.2) for i in range(6)], ("m:stay+0.4", "man", dict(x=-0.90, face=-PI2 + 0.3), 0.8), ("m:stay+0.4", "kid", dict(x=-0.42, face=-PI2 + 0.3), 0.8),
        # one day, he saw Jesus
        *place("b3-0.10", "road", "lep", "jes", "pet", things=("bdA",)), *road("b3-0.10"), *lep("b3-0.10", -0.84, 0.0, PI2 - 0.45, sad=0.5), *who("b3-0.10", "jes", 0.40, 0.10, -PI2 + 0.55), *who("b3-0.10", "pet", 0.84, 0.62, -PI2 + 0.6), ("m:saw-0.1", "lep", dict(head=(0, 0, 0.2)), 0.3), ("m:close-0.05", "lep", dict(x=-0.40), 1.1), ("m:close+0.5", "pet", dict(arms=(-1.5, 0.4), x=0.92), 0.4), ("m:knees-0.05", "lep", dict(kneel=0.9, arms="pray", sad=0.4), 0.6),
        # if you want to, you can make me clean
        *place("b4-0.10", "road", "lep", things=("bdA",)), *road("b4-0.10"), *lep("b4-0.10", 0.0, 0.0, 0.35, s=1.05, kneel=0.9, arms="pray", sad=0.7, head=(-0.20, 0, 0)), ("m:clean-0.1", "lep", dict(arms=(-0.6, 0.55)), 0.4),
        # one word, from far away
        *place("b5-0.10", "road", "jes", "lep", "pet", things=("bdA",)), *road("b5-0.10"), *who("b5-0.10", "jes", 0.72, 0.15, -PI2 + 0.5), *who("b5-0.10", "pet", 0.16, 0.85, -0.45, arms=(-1.2, -0.30)), *lep("b5-0.10", -0.72, 0.0, PI2 - 0.5, kneel=0.9, arms="pray", sad=0.5, head=(-0.15, 0, 0)), ("m:far+0.0", "pet", dict(head=(0.15, 0, 0)), 0.2), ("m:far+0.3", "pet", dict(head=(0, 0, 0)), 0.2),
        # but he put out his hand
        *place("b6-0.10", "road", "jes", "lep", things=("bdA", "gl")), *road("b6-0.10"), *lep("b6-0.10", -0.30, 0.02, PI2 - 0.55, s=0.94, kneel=0.45, arms="pray", sad=0.4, head=(-0.12, 0, 0)), *who("b6-0.10", "jes", 0.62, 0.02, -PI2 + 0.45, s=1.06), ("b6+0.1", "jes", dict(x=0.36, armR=(-1.0, 0.10)), 0.9), ("m:touched-0.15", "jes", dict(armR=(-1.45, 0.02), lean=0.08), 0.4), ("b6-0.10", "gl", dict(vis=0.0), 0.04), *thing("m:touched-0.12", "gl", -0.22, -0.20, 0.0, 0.0, 0.75), ("m:touched+0.2", "gl", dict(s=0.8), 0.5), ("m:touched+0.4", "lep", dict(sad=0.0, head=(-0.20, 0, 0.1)), 0.4),
        # be clean
        *place("b7-0.10", "road", "jes", things=()), *road("b7-0.10"), *who("b7-0.10", "jes", 0.0, 0.0, 0.0, s=1.04, joy=0.6, armL=(-1.2, 0.25)), ("m:be-0.05", "jes", dict(armL=(-1.6, 0.35)), 0.3),
        *place("m:gone-0.12", "road", "wel", things=("bdC", "gl")), *road("m:gone-0.12"), *who("m:gone-0.12", "wel", 0.0, 0.0, 0.0, s=1.02, joy=1.0, arms=(-1.5, 0.35)), *thing("m:gone-0.12", "gl", 0.0, -0.25, 0.0, 1.0, 0.75), *thing("m:gone-0.12", "bdC", 0.45, -0.30, 0.4, 1.0, 0.0), ("m:gone+0.4", "wel", dict(face=0.5, arms=(-1.0, 0.5)), 0.3), ("m:gone+0.9", "wel", dict(face=-0.5), 0.35), ("m:gone+1.4", "wel", dict(face=0.0, arms="up"), 0.3), *hop("m:gone+1.5", "wel", 3, 0.12),
        # don't tell anybody
        *place("b8-0.10", "road", "jes", "wel"), *road("b8-0.10"), *who("b8-0.10", "jes", 0.48, 0.0, -PI2 + 0.55), *who("b8-0.10", "wel", -0.48, 0.0, PI2 - 0.55, joy=1.0), ("m:dont-0.05", "jes", dict(armR=(-2.1, -0.15)), 0.3), *nod("m:dont+0.4", "wel", 6),
        *place("m:course-0.12", "town", "wel", "man", "wom", "kid"), *town("m:course-0.12"), *who("m:course-0.12", "wel", -1.35, -0.15, PI2 - 0.3, joy=1.0, arms="up"), ("m:course-0.05", "wel", dict(x=0.0), 1.1), *who("m:course-0.12", "man", -0.82, 0.55, 0.3), *who("m:course-0.12", "wom", 0.80, 0.50, -0.4), *who("m:course-0.12", "kid", 0.52, 0.05, -0.8, s=0.95),
        ("m:every-0.05", "wel", dict(face=0.0, arms=(-2.75, 0.30)), 0.25), *hop("m:every+0.1", "wel", 5, 0.12), *[(f"m:every+{0.1 + 0.1 * i:.1f}", n, dict(joy=1.0, arms=(-2.0, 0.5)), 0.3) for i, n in enumerate(("man", "wom", "kid"))],
        # who needs you to come a little closer?
        *place("b9-0.10", "road", "jes", "wel"), *road("b9-0.10"), *who("b9-0.10", "jes", 0.33, 0.0, -PI2 + 0.75, s=1.0, armR=(-1.40, 0.0), joy=0.6), *who("b9-0.10", "wel", -0.38, 0.02, PI2 - 0.75, joy=1.0, s=0.94),
        *place("m:who-0.12", "road", "pip", "kid"), *road("m:who-0.12"), *who("m:who-0.12", "kid", 0.45, 0.05, -0.35, s=1.0, kneel=0.5, sad=0.7, head=(0.3, 0, 0)), *pip("m:who-0.12", -0.75, -0.25, PI2 - 0.4, s=0.72), ("m:who+0.1", "pip", dict(x=-0.12), 1.0), ("m:who+1.1", "pip", dict(face=0.0), 0.3), ("m:who+0.9", "kid", dict(sad=0.0, joy=0.8, head=(0.1, 0, 0)), 0.4),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.96), -90, 5, 5.0, 45, 0.05),
        ("m:days-0.12", (0.0, 0.0, 1.00), -90, 5, 3.6, 45, 0.05),
        ("m:alone-0.40", (0.0, 0.2, 0.96), -90, 6, 5.4, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.90), -90, 6, 4.6, 45, 0.03),
        ("b3-0.10", (0.0, 0.1, 0.92), -90, 5, 5.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.1, 0.92), -90, 5, 5.1, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.80), -90, 6, 3.5, 45, 0.05),
        ("b6-0.10", (0.0, 0.1, 0.92), -90, 5, 5.0, 45, 0.05),
        ("b7-0.10", (0.05, 0.0, 0.88), -90, 5, 3.7, 45, 0.06),
        ("m:gone-0.12", (0.0, 0.0, 1.04), -90, 5, 3.5, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.98), -90, 5, 4.0, 45, 0.05),
        ("m:course-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 0.96), -90, 6, 4.9, 45, 0.05),
        ("m:who-0.12", (0.0, 0.0, 0.94), -90, 5, 3.9, 45, 0.05),
        (None, (0.05, 0.0, 0.58), -90, 7, 4.0, 45, 0.06),
    ],
    sfx=[("m:touched+0.0", "sparkle.wav", 0.07), ("m:gone+0.0", "sparkle.wav", 0.08), ("m:every+0.0", "crowd_shout.wav", 0.04), ("m:who+1.1", "ding.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

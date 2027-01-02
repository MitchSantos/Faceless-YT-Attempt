"""Little Lamb Stories EP153: "I believe; help my unbelief" (Mark 9:17-27). Family-friendly: the boy is simply ill, gently shown."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("rkA", "ol"), home=("hA", "hB"), out=())
WHO = ("dad", "boy", "jes", "f1", "f2", "f3", "pip")
THINGS = ("matA", "blk", "spl", "trL", "trR", "gl", "cr", "wdN", "hrA", "bwl")
place = places(SETS, WHO, THINGS)


def road(t):
    return thing(t, "rkA", -1.35, 2.0, 0.4, 1.1) + thing(t, "ol", 1.30, 2.1, 0.0, 1.2)


def home(t):
    return thing(t, "hA", -0.95, 2.0, 0.1, 1.3) + thing(t, "hB", 0.95, 2.3, -0.1, 1.2)


def lying(t, x=0.40, y=0.0, **ch):
    """The boy on his mat, his head on the left."""
    return thing(t, "matA", x - 0.35, y, 0.0, 0.92) + who(t, "boy", x, y, PI2, **{**dict(s=0.92, lie=1.0, z=0.10, eyes=1.0, arms=(-0.05, -0.02), head=(0, 0, -0.9)), **ch})


def tears(t, d=0.9, k=3):
    o = []
    for j, (n, x) in enumerate((("trL", -0.062), ("trR", 0.062))):
        o += held(t, n, "dad.head", x, -0.175, 0.10, 1.25)
        for i in range(k):
            a = 0.10 + d * i + 0.25 * j
            o += [(f"{t}+{a:.2f}", n, dict(z=-0.10), d * 0.7), (f"{t}+{a + d * 0.8:.2f}", n, dict(z=0.10), 0.02)]
    return o


EP = dict(
    slug="halfbelief", title="HALF SURE, HALF SCARED", ref="Mark 9",
    verse=["\u201cLord, I believe;", "help thou mine unbelief.\u201d"],
    verse_ref="MARK 9:24 (KJV)",
    vo=dict(
        text=("This might be the most honest prayer in the whole Bible.\n"
              "A father had a very sick boy. And he had tried everything. Even Jesus' friends couldn't help.\n"
              "So he came to Jesus. And he was so tired. \"If you can do anything... please. Help us.\"\n"
              "And Jesus said, \"Everything is possible, if you believe.\"\n"
              "But what do you say, when you only believe a little bit?\n"
              "The father started to cry. And he said, \"I do believe! Help me with the part of me that doesn't!\"\n"
              "And Jesus didn't say, \"Come back when you're sure.\"\n"
              "He healed the boy. And he took his hand. And the boy stood up!\n"
              "That father was half sure, and half scared. And it was enough.\n"
              "So which half is bigger today?"),
        beats=["This might be the", "A father had a", "So he came to", "And Jesus said, \"Everything", "But what do you", "The father started to", "And Jesus didn't say,", "He healed the boy.", "That father was half", "So which half is"],
        marks={"sick": "A father had", "tried": "And he had tried", "even": "Even Jesus' friends", "tired": "And he was so tired", "if": "\"If you can", "help": "Help us", "ever": "\"Everything is", "say": "what do you say", "bit": "when you only", "cry": "The father started", "do": "\"I do believe", "part": "Help me with", "back": "\"Come back", "heal": "He healed", "took": "And he took his", "stood": "And the boy stood", "half": "was half sure", "scar": "and half scared", "enough": "And it was enough", "which": "So which half"},
        hold=3.6),
    music=dict(sad="b1", resolve="b7"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "dusk", 0.04), ("m:even-0.12", "story", 0.04), ("b4-0.10", "dusk", 0.04), ("b6-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "ol", "hA", "hB")],
    touch=[("jes", "boy"), ("dad", "boy"), ("jes", "dad")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        dad=dict(preset="man4", robe=(0.30, 0.34, 0.50), hair=(0.16, 0.10, 0.06), brows=True, s=0.0), boy=dict(preset="boy", robe=(0.36, 0.52, 0.40), brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), f1=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), f2=dict(preset="man1", robe=(0.62, 0.42, 0.22), brows=True, s=0.0), f3=dict(preset="woman3", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), matA=dict(kind="mat", vis=0.0), blk=dict(kind="blanket", vis=0.0, args=dict(L=0.90, w=0.37, h=0.47, col=(0.62, 0.42, 0.22))), spl=dict(kind="splitheart", vis=0.0), trL=dict(kind="tear", vis=0.0), trR=dict(kind="tear", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=8.0, r=0.5, count=70, size=0.4)), cr=dict(kind="crowd", vis=0.0), wdN=dict(kind="word", vis=0.0, args=dict(text="?", size=0.5, col=(0.62, 0.08, 0.05), glow=0.10)), hrA=dict(kind="heart", vis=0.0), bwl=dict(kind="soupbowl", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the most honest prayer in the whole Bible
        *place("0", "road", "dad", things=("gl",)), *road("0"), *who("0", "dad", 0.0, 0.0, 0.15, s=1.04, arms="pray", sad=0.7, head=(-0.16, 0, 0)), *thing("0", "gl", 0.0, 0.2, 0.0, 0.8, 1.0),
        # a father had a very sick boy
        *place("b1-0.10", "home", "dad", "boy", things=("matA", "blk", "bwl")), *home("b1-0.10"), *lying("b1-0.10", 0.42, 0.05), *thing("b1-0.10", "blk", 0.27, 0.05, 0.0, 0.95, 0.04), *thing("b1-0.10", "bwl", 0.62, -0.42, 0.0, 1.1), *who("b1-0.10", "dad", 0.05, 0.66, -0.3, s=0.92, kneel=0.6, sad=1.0, head=(0.30, 0, 0), armL=(-0.9, 0.0)), *shake("m:tried+0.2", "dad", 4),
        # even Jesus' friends couldn't help
        *place("m:even-0.12", "road", "f1", "f2", "dad"), *road("m:even-0.12"), *who("m:even-0.12", "f1", 0.14, 0.05, -0.35, s=0.94, arms=(-0.75, 1.0), head=(0, 0.14, 0)), *who("m:even-0.12", "f2", 0.72, 0.25, -0.5, s=0.92, arms=(-0.75, 0.8), head=(0, -0.12, 0)), *who("m:even-0.12", "dad", -0.58, 0.10, PI2 - 0.6, s=0.92, sad=1.0), ("m:even+0.6", "dad", dict(head=(0.35, 0, 0)), 0.4),
        # so he came to Jesus, and he was so tired
        *place("b2-0.10", "road", "dad", "jes"), *road("b2-0.10"), *who("b2-0.10", "dad", -1.10, 0.0, PI2 - 0.45, s=0.92, sad=1.0, lean=0.12, head=(0.2, 0, 0)), *who("b2-0.10", "jes", 0.46, 0.0, -0.75, s=0.98), ("b2-0.05", "dad", dict(x=-0.40), 1.5), ("m:tired+0.4", "dad", dict(lean=0.18, arms=(-0.3, 0.1)), 0.4), ("m:if-0.05", "dad", dict(lean=0.0, arms=(-0.9, 0.3), head=(-0.10, 0, 0)), 0.3), ("m:help-0.1", "dad", dict(arms="pray", kneel=0.7), 0.4),
        # everything is possible, if you believe
        *place("b3-0.10", "road", "jes", "dad"), *road("b3-0.10"), *who("b3-0.10", "jes", 0.22, 0.05, -0.55, s=1.04), *who("b3-0.10", "dad", -0.50, -0.10, PI2 - 0.2, s=0.92, kneel=0.7, arms="pray", head=(-0.2, 0, 0)), ("m:ever-0.05", "jes", dict(armR=(-1.3, 0.25)), 0.35),
        # when you only believe a little bit?
        *place("b4-0.10", "road", "dad", things=("spl",)), *road("b4-0.10"), *who("b4-0.10", "dad", 0.0, 0.0, 0.0, s=1.0, sad=0.8, arms=(-0.6, 0.5), head=(-0.10, 0, 0)), *thing("b4-0.10", "spl", 0.0, -0.10, 0.0, 0.0, 1.48), ("m:bit-0.15", "spl", dict(s=1.35), 0.35), ("m:bit+0.5", "dad", dict(head=(-0.12, 0.10, 0)), 0.3),
        # he started to cry: I do believe!
        *place("b5-0.10", "road", "dad", things=("trL", "trR")), *road("b5-0.10"), *who("b5-0.10", "dad", 0.0, 0.0, 0.0, s=1.08, sad=1.0, arms=(-1.9, -0.26), head=(0.05, 0, 0)), *tears("b5-0.10", 0.95, 8), ("m:do-0.05", "dad", dict(head=(-0.14, 0, 0)), 0.25), *nod("m:do+0.2", "dad", 3), ("m:part-0.05", "dad", dict(arms="pray"), 0.35),
        # Jesus didn't say: come back when you're sure
        *place("b6-0.10", "road", "jes", "dad"), *road("b6-0.10"), *who("b6-0.10", "jes", 0.26, 0.05, -0.55, s=1.02, joy=0.5), *who("b6-0.10", "dad", -0.50, -0.10, PI2 - 0.3, s=0.92, kneel=0.7, sad=0.8, arms="pray"), *shake("m:back-0.1", "jes", 6), ("m:back+0.6", "jes", dict(armR=(-1.35, 0.05)), 0.4),
        # he healed the boy, and the boy stood up
        *place("b7-0.10", "road", "boy", "jes", "dad", things=("matA", "gl")), *road("b7-0.10"), *lying("b7-0.10", 0.10, -0.10), *who("b7-0.10", "jes", 0.52, 0.42, -0.6, s=0.96, armR=(-1.0, 0.05)), *who("b7-0.10", "dad", -0.78, 0.66, 0.5, s=0.90, arms="pray", sad=0.6), ("b7-0.10", "gl", dict(vis=0.0), 0.04), *thing("m:heal+0.1", "gl", -0.15, 0.0, 0.0, 0.02, 0.5), ("m:heal+0.14", "gl", dict(s=0.8), 0.45), ("m:heal+0.3", "boy", dict(eyes=0.0, joy=0.6), 0.2), ("m:heal+0.2", "jes", dict(x=0.13, y=0.40, face=-1.25), 0.6), ("m:took-0.05", "jes", dict(armR=(-0.85, 0.0), lean=0.15), 0.3), ("m:took+0.05", "boy", dict(armR=(-0.85, 0.0)), 0.3),
        ("m:stood-0.15", "boy", dict(lie=0.0, z=0.0, x=0.05, face=0.0, joy=1.0, head=(0, 0, 0)), 0.6), ("m:stood+0.0", "jes", dict(lean=0.0, joy=1.0, x=0.50, y=0.42, face=-0.60, armR=(-0.5, 0.2)), 0.6), ("m:stood+0.45", "boy", dict(arms=(-2.5, 0.4)), 0.25), ("m:stood+0.4", "dad", dict(sad=0.0, joy=1.0, arms=(-2.2, 0.5)), 0.3),
        # half sure and half scared. And it was enough
        *place("b8-0.10", "road", "dad", "boy", things=("spl", "hrA")), *road("b8-0.10"), *who("b8-0.10", "dad", -0.22, 0.05, 0.75, s=0.96, joy=1.0, armL=(-1.0, -0.12), armR=(-0.9, -0.1)), *who("b8-0.10", "boy", 0.22, -0.05, -0.6, s=0.98, joy=1.0), *thing("b8-0.10", "spl", 0.0, -0.05, 0.0, 1.05, 1.46), ("b8-0.10", "hrA", dict(vis=0.0), 0.02), *thing("m:enough-0.05", "hrA", 0.0, -0.05, 0.0, 1.25, 1.46), ("m:enough-0.05", "spl", dict(vis=0.0), 0.02), *hop("m:enough+0.1", "boy", 3, 0.10),
        # which half is bigger today?
        *place("b9-0.10", "road", "pip", things=("spl",)), *road("b9-0.10"), *pip("b9-0.10", 0.0, -0.15, 0.0, s=0.75, head=(-0.15, 0, 0)), *thing("b9-0.10", "spl", 0.0, 0.10, 0.0, 1.4, 1.22), ("m:which+0.4", "pip", dict(head=(0, 0, 0)), 0.35), *nod("m:which+1.0", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 1.05), -90, 4, 3.5, 45, 0.06),
        ("m:even-0.12", (0.0, 0.2, 0.58), -90, 22, 4.4, 45, 0.05),
        ("b2-0.10", (0.05, 0.0, 0.92), -90, 5, 4.7, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.92), -90, 5, 4.4, 45, 0.05),
        ("b4-0.10", (-0.10, 0.0, 0.96), -90, 5, 4.0, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 1.08), -90, 5, 4.0, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 1.14), -90, 3, 2.9, 45, 0.05),
        ("b7-0.10", (-0.08, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b8-0.10", (-0.02, 0.1, 0.70), -90, 15, 4.5, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 1.00), -90, 5, 4.0, 45, 0.05),
        (None, (0.0, 0.0, 0.87), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:heal+0.1", "sparkle.wav", 0.08), ("m:stood+0.0", "power-up.wav", 0.03), ("m:enough-0.05", "ding.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

"""Little Lamb Stories EP158: the lamp under the bowl (Matthew 5:14-16). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("wrm",), hill=("mnd", "ol"), out=())
WHO = ("dad", "mom", "kid", "bro", "jes", "fis", "old", "pip")
THINGS = ("lmp", "fl1", "bwl", "warm", "tbl", "jugA", "lmH", "fl2", "bwH", "crw", "crn", "kng", "lmK", "fl3", "lof", "glA", "glB", "glC", "leak", "face")
place = places(SETS, WHO, THINGS)


def room(t, lit=1.0):
    return thing(t, "wrm", 0.0, 0.35) + [(t, "wrm", dict(lit=lit), 0.04)]


def hill(t, y=2.1):
    return thing(t, "mnd", 0.0, y, 0.0, 1.0) + thing(t, "ol", 1.35, 2.6, 0.0, 1.2)


def lamp(t, x, y, on=True, cover=False):
    """The lamp on its stand; on = it burns and lights the room; cover = the bowl sits over it."""
    k = thing(t, "lmp", x, y, 0.0, 1.0) + thing(t, "fl1", x, y, 0.0, 1.0 if on else 0.0, 0.71)
    k += [(t, "warm", dict(vis=1.0 if on else 0.0), 0.04)]
    return k + (thing(t, "bwl", x, y, 0.0, 1.0, 0.62) if cover else [(t, "bwl", dict(vis=0.0), 0.02)])


EP = dict(
    slug="bowl", title="WHO TURNED OFF THE LIGHT?", ref="Matthew 5",
    verse=["\u201cLet your light so shine before men,", "that they may see your good works,", "and glorify your Father\u2026\u201d"],
    verse_ref="MATTHEW 5:16 (KJV)",
    vo=dict(
        text=("Hey! Who turned off the light?\n"
              "Nobody did. Somebody put a bowl on top of it.\n"
              "And Jesus said, \"Nobody lights a lamp, and then puts it under a bowl.\"\n"
              "Well, of course not! You'd bump into the table. And you'd step on somebody's toes.\n"
              "\"You put it on a stand,\" he said. \"And then it shines for everybody in the house.\"\n"
              "And then he said something amazing. \"You are the light of the world.\"\n"
              "And he wasn't talking to kings. He was talking to fishermen. And moms. And kids. On a hill.\n"
              "You don't have to be a big light. You just can't hide.\n"
              "\"So let your light shine,\" he said. \"And people will see the good things that you do. And they'll thank God for it.\"\n"
              "So what's the bowl... that's sitting on top of yours?"),
        beats=["Hey! Who turned off", "Nobody did. Somebody put", "And Jesus said, \"Nobody", "Well, of course not!", "\"You put it on", "And then he said", "And he wasn't talking", "You don't have to", "\"So let your light", "So what's the bowl..."],
        marks={"who": "Who turned off", "some": "Somebody put a bowl", "nobody": "\"Nobody lights", "under": "and then puts it", "well": "Well, of course", "table": "You'd bump into", "toes": "And you'd step", "stand": "\"You put it on a stand", "shines": "\"And then it shines", "amaz": "something amazing", "you": "\"You are the light", "kings": "And he wasn't talking", "fish": "He was talking to fishermen", "moms": "And moms", "kids": "And kids", "onhill": "On a hill", "big": "You don't have to be", "hide": "You just can't", "let": "\"So let your light", "good": "\"And people will see", "thank": "And they'll thank", "what": "So what's the bowl", "sit": "that's sitting on top"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:let"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("0.55", "night", 0.10), ("b2-0.10", "story", 0.04), ("b3-0.10", "night", 0.04), ("b4-0.10", "story", 0.04), ("m:big-0.12", "night", 0.04), ("b8-0.10", "dusk", 0.04), ("b9-0.10", "dusk", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("wrm", "mnd", "ol")],
    touch=[("kid", "old")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jes=dict(preset="jesus", s=0.0), dad=dict(preset="man4", robe=(0.28, 0.42, 0.52), hair=(0.18, 0.11, 0.07), brows=True, s=0.0), mom=dict(preset="woman1", robe=(0.70, 0.36, 0.34), cloth=(0.92, 0.80, 0.62), brows=True, s=0.0), kid=dict(preset="girl", robe=(0.86, 0.62, 0.22), brows=True, s=0.0), bro=dict(preset="boy", robe=(0.36, 0.54, 0.34), brows=True, s=0.0), fis=dict(preset="man3", hair=(0.20, 0.13, 0.08), robe=(0.34, 0.46, 0.50), brows=True, s=0.0), old=dict(preset="elder", robe=(0.46, 0.38, 0.52), cloth=(0.84, 0.76, 0.60), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        wrm=dict(kind="openhouse", vis=0.0, args=dict(hole=False)), mnd=dict(kind="mound", vis=0.0, args=dict(w=2.6, d=1.5, h=0.75)), ol=dict(kind="olive", vis=0.0),
        lmp=dict(kind="onelamp", vis=0.0), fl1=dict(kind="flame", vis=0.0, args=dict(power=9.0)), bwl=dict(kind="coverbowl", vis=0.0), warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), tbl=dict(kind="plaintable", vis=0.0), jugA=dict(kind="jug", vis=0.0), lmH=dict(kind="onelamp", vis=0.0, args=dict(h=0.05)), fl2=dict(kind="flame", vis=0.0, args=dict(power=3.0)), bwH=dict(kind="coverbowl", vis=0.0), crw=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.80, gap=0.50)), crn=dict(kind="crown", vis=0.0), kng=dict(kind="glow", vis=0.0, args=dict(power=3.0, r=0.3, count=20, size=0.3)), lmK=dict(kind="onelamp", vis=0.0, args=dict(h=0.05)), fl3=dict(kind="flame", vis=0.0, args=dict(power=7.0)), lof=dict(kind="loaf", vis=0.0), glA=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.40, count=50, size=0.3)), glB=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.40, count=50, size=0.3)), glC=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.40, count=50, size=0.3)), leak=dict(kind="glow", vis=0.0, args=dict(power=4.0, r=0.01, count=0, size=0.12)), face=dict(kind="glow", x=0.25, y=-1.5, z=1.75, vis=0.0, args=dict(power=13.0, r=0.01, count=0, size=0.8)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # who turned off the light?
        *place("0", "room", "dad", "mom", "kid", things=("lmp", "fl1", "bwl", "warm", "face")), *room("0"), *lamp("0", 0.0, -0.15), *thing("0", "bwl", 0.0, -0.15, 0.0, 1.0, 0.86), ("0", "face", dict(s=0.0), 0.02), *who("0", "dad", -0.50, -0.02, PI2 - 0.30, s=0.94, arms=(-2.05, 0.0)), *who("0", "mom", 0.62, 0.10, -0.5, s=0.92), *who("0", "kid", 0.36, -0.42, -0.4, s=0.92), ("0.12", "bwl", dict(z=0.62), 0.36), ("0.12", "dad", dict(arms=(-1.45, 0.0)), 0.36), ("0.46", "fl1", dict(s=0.0), 0.05), ("0.48", "warm", dict(vis=0.0), 0.02), ("0.46", "wrm", dict(lit=0.0), 0.06), ("0.50", "face", dict(s=0.55), 0.05), ("0.7", "dad", dict(x=-0.62, y=0.06, face=0.5, arms=(-0.75, 0.9), head=(0, 0, -0.5)), 0.35), ("0.8", "mom", dict(armL=(-2.4, 0.1), head=(0, 0, 0.5)), 0.25), ("0.9", "kid", dict(head=(-0.1, 0, 0.6)), 0.25), ("1.4", "dad", dict(head=(0, 0, 0.4)), 0.3), ("1.5", "mom", dict(head=(0, 0, -0.3)), 0.3),
        # somebody put a bowl on top of it
        *place("b1-0.10", "room", things=("lmp", "bwl", "leak", "face")), *room("b1-0.10", 0.0), *lamp("b1-0.10", 0.0, -0.15, False, True), *thing("b1-0.10", "face", 0.25, -1.5, 0.0, 0.85, 1.75), *thing("b1-0.10", "leak", 0.0, -0.40, 0.0, 0.0, 0.66), ("m:some+0.5", "bwl", dict(z=0.76, rx=0.35), 0.3), ("m:some+0.5", "leak", dict(s=1.0), 0.25), ("m:some+1.5", "bwl", dict(z=0.62, rx=0.0), 0.2), ("m:some+1.55", "leak", dict(s=0.0), 0.1),
        # nobody lights a lamp, and then puts it under a bowl
        *place("b2-0.10", "hill", "jes", things=("lmH", "fl2", "bwH")), *hill("b2-0.10"), *who("b2-0.10", "jes", 0.0, 0.0, 0.0, s=1.02, armR=(-1.25, 0.15), armL=(-1.25, 0.30)), *held("b2-0.10", "lmH", "jes.R", 0.0, -0.10, 0.02, 1.25), *held("b2-0.10", "fl2", "jes.R", 0.0, -0.10, 0.10, 1.0), *held("b2-0.10", "bwH", "jes.L", 0.0, -0.08, 0.02, 1.0), ("m:under-0.05", "jes", dict(armL=(-1.18, -0.22), head=(0.1, 0, 0.2)), 0.4), ("m:under+0.35", "fl2", dict(s=0.0), 0.08), ("m:under+0.9", "jes", dict(head=(0, 0.12, 0), joy=0.8), 0.3),
        # you'd bump into the table. And you'd step on somebody's toes
        *place("b3-0.10", "room", "dad", "bro", things=("tbl", "jugA", "face")), *room("b3-0.10", 0.0), *thing("b3-0.10", "face", 0.25, -1.5, 0.0, 0.55, 1.75), *thing("b3-0.10", "tbl", 0.42, 0.0, 0.0, 0.95), *thing("b3-0.10", "jugA", 0.45, 0.0, 0.0, 0.95, 0.609), *who("b3-0.10", "dad", -1.05, 0.0, PI2 - 0.35, s=0.94, arms=(-1.45, 0.25)), ("b3-0.10", "bro", dict(s=0.0), 0.02), ("b3+0.1", "dad", dict(x=-0.66), 1.6), ("m:table-0.05", "dad", dict(x=-0.46), 0.25), ("m:table+0.22", "dad", dict(x=-0.62, lean=-0.10, arms=(-2.3, 0.4)), 0.2), ("m:table+0.22", "tbl", dict(x=0.52), 0.15), ("m:table+0.25", "jugA", dict(x=0.55, ry=0.45, z=0.645), 0.15), ("m:table+0.45", "jugA", dict(ry=-0.25, z=0.632), 0.18), ("m:table+0.7", "jugA", dict(ry=0.0, z=0.609), 0.2),
        *place("m:toes-0.12", "room", "dad", "mom", things=("face",)), *room("m:toes-0.12", 0.0), *thing("m:toes-0.12", "face", 0.25, -1.5, 0.0, 0.55, 1.75), *who("m:toes-0.12", "dad", -0.62, -0.1, PI2 - 0.4, s=0.94, arms=(-1.45, 0.25)), *who("m:toes-0.12", "mom", 0.36, -0.1, -0.3, s=0.92), ("m:toes-0.05", "dad", dict(x=-0.24), 0.45), ("m:toes+0.45", "mom", dict(arms=(-2.4, 0.3), sad=1.0), 0.15), *hop("m:toes+0.5", "mom", 4, 0.13), ("m:toes+0.6", "dad", dict(x=-0.46, arms=(-2.1, -0.24)), 0.25),
        # you put it on a stand, and it shines for everybody in the house
        *place("b4-0.10", "room", "dad", "mom", "kid", "bro", things=("lmp", "fl1", "warm", "glA")), *room("b4-0.10", 0.15), ("m:shines-0.05", "wrm", dict(lit=0.45), 0.4), *lamp("b4-0.10", 0.0, -0.10), ("b4-0.10", "fl1", dict(s=0.25), 0.02), *thing("b4-0.10", "glA", 0.0, -0.05, 0.0, 0.0, 0.80), *who("b4-0.10", "dad", -0.72, 0.25, 0.4, s=0.98), *who("b4-0.10", "mom", 0.72, 0.25, -0.4, s=0.92), *who("b4-0.10", "kid", 0.40, -0.45, -0.4, s=0.90), *who("b4-0.10", "bro", -0.42, -0.45, 0.4, s=0.90), ("m:shines-0.05", "fl1", dict(s=1.5), 0.4), ("m:shines-0.05", "glA", dict(s=1.0), 0.4), *[(f"m:shines+{0.1 + 0.1 * i:.1f}", n, dict(joy=1.0), 0.2) for i, n in enumerate(("kid", "bro", "mom", "dad"))], ("m:shines+0.3", "kid", dict(arms=(-2.4, 0.4)), 0.25), ("m:shines+0.4", "bro", dict(arms=(-2.4, 0.4)), 0.25),
        # you are the light of the world
        *place("b5-0.10", "hill", "jes", things=("crw",)), *hill("b5-0.10", 1.3), *who("b5-0.10", "jes", 0.0, 0.95, 0.0, s=0.94, z=0.52, arms=(-0.45, 0.65)), *thing("b5-0.10", "crw", 0.0, -0.75, PI, 0.82),
        *place("m:you-0.12", "hill", "jes"), *hill("m:you-0.12"), *who("m:you-0.12", "jes", 0.0, 0.0, 0.0, s=1.06, joy=0.7, armL=(-1.0, 0.3)), ("m:you+0.3", "jes", dict(armL=(-1.35, 0.10)), 0.3),
        # not to kings: fishermen, and moms, and kids. On a hill
        *place("m:kings-0.12", "hill", "dad", things=("crn",)), *hill("m:kings-0.12"), *who("m:kings-0.12", "dad", 0.0, 0.0, 0.0, s=1.0, arms="hips"), *held("m:kings-0.12", "crn", "dad.robe", 0.0, 0.05, 1.235, 1.0), ("m:kings+0.7", "crn", dict(z=2.6), 0.35), ("m:kings+0.75", "dad", dict(head=(-0.2, 0, 0), arms="down"), 0.25),
        *place("m:fish-0.12", "hill", "fis", "mom", "kid", "bro", things=("glA", "glB", "glC")), *hill("m:fish-0.12"), *[k for n, g, x, y, w, sc in (("fis", "glA", -0.66, 0.0, "fish", 0.96), ("mom", "glB", 0.0, 0.10, "moms", 0.94), ("kid", "glC", 0.62, -0.10, "kids", 1.0)) for k in who("m:fish-0.12", n, x, y, 0.0, s=sc) + thing("m:fish-0.12", g, x, y + 0.1, 0.0, 0.0, 0.70) + [(f"m:{w}+0.1", g, dict(s=1.0), 0.3), (f"m:{w}+0.1", n, dict(joy=1.0), 0.2)] + hop(f"m:{w}+0.05", n, 1, 0.09)], ("m:fish-0.12", "bro", dict(s=0.0), 0.02),
        # you don't have to be a big light. You just can't hide
        *place("m:big-0.12", "hill", "kid", things=("lmK", "fl3")), *hill("m:big-0.12"), *who("m:big-0.12", "kid", 0.0, -0.10, 0.0, s=1.20, arms=(-1.15, -0.28), head=(0.15, 0, 0)), *held("m:big-0.12", "lmK", "kid.robe", 0.0, -0.32, 0.40, 1.0), *held("m:big-0.12", "fl3", "kid.robe", 0.0, -0.32, 0.47, 0.8), ("m:hide-0.05", "kid", dict(head=(-0.08, 0, 0), joy=1.0), 0.3), ("m:hide-0.05", "fl3", dict(s=1.4), 0.4),
        # people will see the good things that you do
        *place("b8-0.10", "hill", "kid", "old", things=("lof", "glC")), *hill("b8-0.10"), *who("b8-0.10", "kid", 0.40, -0.12, -0.75, s=1.10, arms=(-1.10, -0.20), joy=0.8), *who("b8-0.10", "old", -0.38, 0.0, 0.75, s=0.92, sad=0.6), *thing("b8-0.10", "glC", 0.40, 0.0, 0.0, 0.8, 0.5), *held("b8-0.10", "lof", "kid.robe", 0.0, -0.32, 0.44, 1.2), ("m:good+0.1", "old", dict(arms=(-1.10, -0.20), sad=0.0, joy=1.0), 0.3), *thing("m:good+0.6", "lof", 0.0, -0.10, 0.6, 1.2, 0.62), ("m:good+0.6", "lof", dict(hold="old.robe", x=0.0, y=-0.32, z=0.66, rz=0.0), 0.04), ("m:good+0.7", "kid", dict(arms="down"), 0.3), ("m:thank-0.05", "old", dict(head=(-0.28, 0, 0), eyes=1.0), 0.4),
        # what's the bowl on top of yours?
        *place("b9-0.10", "hill", "pip", things=("lmp", "fl1", "bwl")), *hill("b9-0.10"), *thing("b9-0.10", "lmp", -0.40, 0.05, 0.0, 0.92), *thing("b9-0.10", "fl1", -0.40, 0.05, 0.0, 0.0, 0.66), *thing("b9-0.10", "bwl", -0.40, 0.05, 0.0, 0.95, 0.575), *pip("b9-0.10", 0.34, -0.30, -0.8, s=0.76), ("m:what+0.5", "pip", dict(face=0.0), 0.35), *nod("m:sit+0.2", "pip", 2), ("m:sit+0.95", "bwl", dict(z=1.00), 0.25), ("m:sit+1.20", "bwl", dict(x=-0.07, y=0.02), 0.25), ("m:sit+1.45", "bwl", dict(z=0.0), 0.25), ("m:sit+1.1", "fl1", dict(s=1.3), 0.25),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.88), -90, 6, 4.4, 45, 0.05),
        ("b2-0.10", (0.0, -0.1, 0.66), -90, 6, 2.5, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.02), -90, 4, 3.5, 45, 0.05),
        ("m:toes-0.12", (0.06, 0.0, 0.84), -90, 6, 5.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.84), -90, 6, 4.0, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.86), -90, 6, 4.9, 45, 0.05),
        ("m:you-0.12", (0.0, 0.1, 1.05), -90, 9, 5.6, 45, 0.05),
        ("m:kings-0.12", (0.0, 0.0, 1.10), -90, 3, 3.4, 45, 0.05),
        ("m:fish-0.12", (0.0, 0.0, 1.04), -90, 4, 3.7, 45, 0.05),
        ("m:big-0.12", (0.0, 0.0, 0.86), -90, 6, 4.5, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.66), -90, 5, 2.7, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.78), -90, 6, 3.9, 45, 0.05),
        (None, (0.0, 0.0, 0.71), -90, 6, 4.0, 45, 0.06),
    ],
    sfx=[("0.46", "clonk.wav", 0.07), ("m:some+1.6", "clonk.wav", 0.05), ("m:table+0.2", "clonk_big.wav", 0.06), ("m:toes+0.45", "squeak.wav", 0.06), ("m:shines+0.0", "sparkle.wav", 0.06), ("m:kings+0.7", "slide-down.wav", 0.04), ("m:sit+1.1", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

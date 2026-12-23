"""Little Lamb Stories EP45: the farmer and the four grounds (Matthew 13:1-23). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("g_road",), rock=("g_rock",), thorn=("g_thorn",), good=("g_good",), shore=("lake", "boat"), plain=(), all=("g_road", "g_rock", "g_thorn", "g_good", "s1", "s2", "s3", "s4"))
WHO = ("tom", "n1", "n2", "jesus", "f1", "f2", "f3", "f4", "pip")
THINGS = ("bag", "green", "dry", "vines", "one", "w30", "w60", "w100", "sun1", "spade", "boulder", "pulled", "seeds", "grain", "gleam", "b1", "b2", "b3")
place = places(SETS, WHO, THINGS)
YP = -0.55                                   # where a patch lies when it is alone
ROWS = dict(g_road=-1.05, g_rock=-0.15, g_thorn=0.75, g_good=1.65)
HAND = (0.35, 0.02, 0.92)                    # the throwing hand of a farmer at the origin


def farmer(t, x, y, face=0.0, **ch):
    return who(t, "tom", x, y, face, **dict(dict(armL=(-0.45, -0.10), armR=(-0.45, -0.18)), **ch)) + held(t, "bag", "tom.robe", -0.24, -0.13, 0.30, 0.52)


def throw(t, far=0.55):
    """Hand in the bag, and out."""
    return [(f"{t}-0.30", "tom", dict(armR=(-0.55, -0.30), head=(0.12, 0, 0.10)), 0.18), (f"{t}-0.06", "tom", dict(armR=(-1.45, far), head=(0.05, 0, -0.15)), 0.18), (f"{t}+0.35", "tom", dict(armR=(-0.70, 0.10), head=(0.05, 0, 0)), 0.35)]


def patch(t, name, y=YP, **ch):
    return thing(t, name, 0.0, y, **ch)


THROWS = [  # time, until, the hand, where it lands, half sizes, how high it jumps
    ("0.42", "m:hard-0.42", (-0.35, 0.05, 0.90), (0.05, YP, 0.03), (0.55, 0.22), 0.10),
    ("m:hard-0.36", "m:who-0.35", (0.0, 0.1, 0.95), (0.0, YP, 0.03), (0.38, 0.22), 0.16),
    ("b2-0.10", "m:chomp+0.55", (0.0, 0.1, 0.60), (0.0, YP, 0.03), (0.50, 0.20), 0.0),
    ("b3+0.35", "m:shot-0.05", (0.35, 0.10, 0.92), (0.0, YP, 0.08), (0.55, 0.22), 0.03),
    ("b4+0.35", "m:grew-0.05", (0.35, 0.10, 0.92), (0.0, YP, 0.08), (0.55, 0.22), 0.0),
    ("b5+0.35", "m:one-0.35", (0.35, 0.10, 0.92), (0.0, YP, 0.08), (0.55, 0.22), 0.0),
    ("m:seed2+0.0", "m:sun2-0.10", (-0.25, 2.10, 1.05), (0.0, 0.30, 0.08), (0.70, 1.55), 0.0),
]


def fly(st, t):
    if not hasattr(st, "throws"):
        st.throws = [(st.T(a), st.T(b), *q) for a, b, *q in THROWS]
    st.P.seeds_pose(st.A["seeds"]["root"], t, st.throws)
    st.A["seeds"]["root"].scale = (1, 1, 1)


def peck(t, n, k=4):
    return [(f"{t}+{0.30 * i:.2f}", n, dict(rx=0.95 if i % 2 == 0 else 0.0), 0.10) for i in range(2 * k)]


def bird(t, n, x, y, face, z=0.03, s=1.15):
    return [(t, n, dict(vis=1.0, s=s, x=x, y=y, z=z, face=face, rx=0.0, wave=0.0), 0.04)]


EP = dict(
    slug="sower", title="THE FOUR GROUNDS", ref="Matthew 13",
    verse=["\u201cBut other fell into good ground,", "and brought forth fruit, some an", "hundredfold, some sixtyfold.\u201d"],
    verse_ref="MATTHEW 13:8 (KJV)",
    vo=dict(
        text=("A farmer threw good seed... on a hard road. Who does that?\n"
              "Jesus told this story. And you are in it.\n"
              "Some of the seed fell on the path. Chomp. The birds ate it.\n"
              "Some fell on the rocks. It shot up fast! But it had no roots... and the sun burned it.\n"
              "Some fell into the thorns. It grew, and it grew... until the thorns choked it.\n"
              "But some fell on good soil. And one little seed became thirty. Sixty. A hundred!\n"
              "His friends asked, \"What does it mean?\" And Jesus said, \"The seed is God's word. The ground... is your heart.\"\n"
              "Same farmer. Same seed. Same sunshine. Only the ground was different.\n"
              "And ground can change. A road can be dug up. Rocks can be carried away. And thorns can be pulled.\n"
              "So, be honest. Which ground are you today?"),
        beats=["A farmer", "Jesus told", "Some of", "Some fell on the rocks", "Some fell into", "But some", "His friends", "Same farmer", "And ground", "So, be"],
        marks={"threw": "threw", "hard": "a hard", "who": "Who does", "jesus": "Jesus", "you": "you are", "path": "the path", "chomp": "Chomp", "ate": "birds ate", "rocks": "the rocks", "shot": "shot up", "roots": "no roots", "sun": "the sun", "burned": "burned", "thorns": "the thorns", "grew": "It grew", "grew2": "it grew", "choked": "until the", "good": "good soil", "one": "And one", "thirty": "thirty", "sixty": "Sixty", "hundred": "hundred",
               "mean": "What does", "said": "And Jesus", "word": "The seed is", "ground": "The ground", "heart": "your heart", "seed2": "Same seed", "sun2": "Same sunshine", "only": "Only", "change": "can change", "dug": "A road", "carried": "Rocks can", "pulled": "And thorns", "honest": "honest", "which": "Which"},
        hold=4.2),
    music=dict(sad="m:choked", resolve="m:thirty"),
    endcard_at="b9+1.9",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:roots+0.2", "firstlight", 0.8), ("b4-0.10", "story", 0.04), ("m:choked-0.2", "dusk", 0.9), ("b5-0.10", "story", 0.04), ("m:one-0.35", "morning", 0.5), ("b6-0.10", "story", 0.04)],
    labels=[("m:hard+0.30", "m:who-0.40", "TINK TINK"), ("m:chomp-0.05", "m:chomp+0.65", "CHOMP"), ("m:thirty-0.05", "m:sixty-0.08", "30"), ("m:sixty-0.05", "m:hundred-0.20", "60"), ("m:hundred-0.15", "b6-0.15", "100!")],
    clip_ok=[(n, "*") for n in ("g_road", "g_rock", "g_thorn", "g_good", "bag", "green", "dry", "vines", "one", "w30", "w60", "w100", "spade", "boulder", "pulled", "seeds", "grain", "gleam", "boat", "lake")],
    set=dict(road=False, hills=9, stones=8, trees=[(-3.5, 2.9, 0.9), (3.6, 2.7, 0.95)], sun=None, clouds=[(1.5, 4.1, 4.9, 0.8), (-1.7, 4.1, 5.3, 0.8)], clear=[(-2.6, 2.6, -2.6, 2.5)], decor=[("mound", dict(at=(-2.0, 3.55), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.75), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.5), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        tom=dict(preset="man2", robe=(0.70, 0.48, 0.24), cloth=(0.92, 0.86, 0.72), skin=(0.62, 0.42, 0.28), brows=True, sash=(0.42, 0.26, 0.15), beard=True),
        n1=dict(preset="man1", brows=True, s=0.0), n2=dict(preset="woman3", robe=(0.44, 0.36, 0.54), s=0.0),
        jesus=dict(preset="jesus", s=0.0), f1=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), f2=dict(preset="woman2", s=0.0), f3=dict(preset="boy", brows=True, s=0.0), f4=dict(preset="girl", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        g_road=dict(kind="plot", y=YP, vis=0.0, args=dict(kind="road", w=2.5, d=0.82)), g_rock=dict(kind="plot", y=YP, vis=0.0, args=dict(kind="rock", w=2.3, d=0.82)), g_thorn=dict(kind="plot", y=YP, vis=0.0, args=dict(kind="thorn", w=2.3, d=0.82)), g_good=dict(kind="plot", y=YP, vis=0.0, args=dict(kind="good", w=2.3, d=0.82)),
        green=dict(kind="sprouts", y=YP, vis=0.0, args=dict(count=17, w=1.9, d=0.50, h=0.21)), dry=dict(kind="sprouts", y=YP, vis=0.0, args=dict(count=17, w=1.9, d=0.50, h=0.21, dry=True)), vines=dict(kind="brambles", y=YP, vis=0.0, args=dict(count=17, w=1.9, d=0.50, h=0.46)),
        one=dict(kind="sprouts", y=YP, vis=0.0, args=dict(count=1, w=0.02, d=0.02, h=0.24)),
        w30=dict(kind="field", y=YP, vis=0.0, args=dict(w=1.0, d=0.55, count=30, h=0.40)), w60=dict(kind="field", y=YP, vis=0.0, args=dict(w=1.6, d=0.60, count=60, h=0.50)), w100=dict(kind="field", y=YP, vis=0.0, args=dict(w=2.1, d=0.62, count=170, h=0.62)),
        s1=dict(kind="signpost", x=-0.86, vis=0.0, args=dict(text="ROAD", size=0.150)), s2=dict(kind="signpost", x=-0.86, vis=0.0, args=dict(text="ROCKS", size=0.135)), s3=dict(kind="signpost", x=-0.86, vis=0.0, args=dict(text="THORNS", size=0.115)), s4=dict(kind="signpost", x=-0.86, vis=0.0, args=dict(text="GOOD", size=0.150)),
        bag=dict(kind="sack", vis=0.0), sun1=dict(kind="sunball", x=0.55, y=2.4, z=3.4, vis=0.0, args=dict(r=0.52)), spade=dict(kind="spade", vis=0.0), boulder=dict(kind="stone", vis=0.0, args=dict(r=0.16)), pulled=dict(kind="brambles", vis=0.0, args=dict(count=3, w=0.22, d=0.10, h=0.34)),
        seeds=dict(kind="seeds", vis=1.0), grain=dict(kind="seeds", vis=0.0, args=dict(count=1)), gleam=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.16, count=16, size=0.2)),
        b1=dict(kind="bird", vis=0.0, args=dict(col=(0.30, 0.42, 0.60), breast=(0.94, 0.62, 0.36))), b2=dict(kind="bird", vis=0.0), b3=dict(kind="bird", vis=0.0, args=dict(col=(0.62, 0.40, 0.20), breast=(0.95, 0.88, 0.70))),
        lake=dict(kind="lake", x=0.0, y=1.55, vis=0.0, args=dict(rx=3.9, ry=1.35)), boat=dict(kind="boat", x=0.0, y=0.80, vis=0.0, args=dict(sail=False)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=20.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the hook: good seed on a hard road
        *place("0", "road", "tom", things=("bag",)), *patch("0", "g_road"), *farmer("0", -0.40, 0.08, 0.10, armR=(-0.55, -0.30)), *throw("0.42"), ("0.75", "tom", dict(x=0.10), 0.8),
        *place("m:hard-0.42", "road", "tom", things=("bag",)), *patch("m:hard-0.42", "g_road"), *farmer("m:hard-0.42", 0.10, 0.20, 0.0, armR=(-1.45, 0.55)), ("m:hard+0.1", "tom", dict(armR=(-0.60, 0.05), joy=0.6), 0.4),
        *place("m:who-0.35", "plain", "n1", "n2"), *who("m:who-0.35", "n1", -0.36, -0.35, 0.45, armL=(-2.35, 0.30), head=(0.02, 0.18, 0.1)), *who("m:who-0.35", "n2", 0.36, -0.35, -0.30, arms=(-0.5, 0.55), head=(0, -0.14, 0)), ("m:who+0.25", "n1", dict(head=(0, 0.18, 0.7)), 0.25), ("m:who+0.40", "n2", dict(head=(0, -0.14, -0.6), arms=(-0.75, 0.75)), 0.25),
        # Jesus told this story, and you are in it
        *place("b1-0.10", "shore", "jesus", "f1", "f2", "f3", "f4"), *who("b1-0.10", "jesus", 0.0, 0.80, 0.0, s=0.94, z=0.09, arms=(-0.8, 0.45), joy=0.6), *who("b1-0.10", "f1", -0.98, -0.62, PI - 0.70), *who("b1-0.10", "f2", 0.98, -0.70, PI + 0.65), *who("b1-0.10", "f3", -0.38, -0.92, PI - 0.25, s=0.95), *who("b1-0.10", "f4", 0.36, -0.95, PI + 0.25, s=0.95), ("m:jesus+0.7", "jesus", dict(arms=(-1.2, 0.8)), 0.45),
        ("m:you-0.30", "jesus", dict(armR=(-1.45, -0.10), armL=(-0.3, 0.2), joy=1.0, head=(0, 0, 0)), 0.28), *[("m:you+0.05", n, dict(face=f), 0.35) for n, f in (("f1", 0.5), ("f2", -0.5), ("f3", 0.2), ("f4", -0.2))],
        # the path, and the birds
        *place("b2-0.10", "road", things=("b1", "b2", "b3")), *patch("b2-0.10", "g_road"), *bird("b2-0.10", "b1", -1.5, 0.3, PI2 - 0.4, 1.35), *bird("b2-0.10", "b2", 1.6, 0.3, -PI2 + 0.4, 1.6), *bird("b2-0.10", "b3", 0.3, 1.2, 0.0, 1.8), *[("b2-0.06", n, dict(wave=1.0), 0.04) for n in ("b1", "b2", "b3")],
        ("b2+0.40", "b1", dict(x=-0.42, y=YP - 0.05, z=0.03), 0.95), ("m:path-0.60", "b2", dict(x=0.44, y=YP - 0.10, z=0.03), 0.95), ("m:path-0.35", "b3", dict(x=0.02, y=YP + 0.20, z=0.03), 0.95), *[(a, n, dict(wave=0.0), 0.2) for n, a in (("b1", "b2+1.30"), ("b2", "m:path+0.30"), ("b3", "m:path+0.55"))],
        *peck("m:chomp-0.10", "b1", 3), *peck("m:chomp-0.02", "b2", 3), *peck("m:chomp+0.06", "b3", 3), ("m:ate+0.75", "b1", dict(face=0.15), 0.2), ("m:ate+0.85", "b2", dict(face=-0.15), 0.2), ("m:ate+0.80", "b3", dict(face=0.0), 0.2),
        # the rocks
        *place("b3-0.10", "rock", "tom", things=("bag",)), *patch("b3-0.10", "g_rock"), *farmer("b3-0.10", 0.0, 0.10), *throw("b3+0.35"),
        *place("m:shot-0.35", "rock", "tom", things=("bag", "green")), *patch("m:shot-0.35", "g_rock"), *patch("m:shot-0.35", "green", z=0.05, sz=0.02), *farmer("m:shot-0.35", 0.0, 0.12, joy=0.4), ("m:shot-0.05", "green", dict(sz=1.35), 0.30), ("m:shot+0.25", "green", dict(sz=1.12), 0.18), ("m:shot+0.05", "tom", dict(arms=(-2.3, 0.6), joy=1.0, head=(0.1, 0, 0)), 0.22), *hop("m:shot+0.1", "tom", 3, 0.09, 0.15),
        *place("m:roots-0.30", "rock", things=("green", "sun1")), *patch("m:roots-0.30", "g_rock"), *patch("m:roots-0.30", "green", z=0.05, sz=1.12), *thing("m:roots-0.30", "sun1", 0.35, 2.4, 0.0, 0.8, 4.4), ("m:roots+0.10", "sun1", dict(z=2.05, s=1.45), 1.4), ("m:sun+0.1", "green", dict(sz=0.80), 0.5),
        ("m:burned+0.0", "green", dict(vis=0.0), 0.04), *patch("m:burned+0.0", "dry", z=0.05, sz=1.3), ("m:burned+0.04", "dry", dict(sz=0.85), 0.5),
        # the thorns
        *place("b4-0.10", "thorn", "tom", things=("bag", "vines")), *patch("b4-0.10", "g_thorn"), *patch("b4-0.10", "vines", z=0.045, sz=0.10), *farmer("b4-0.10", 0.0, 0.10), *throw("b4+0.35"),
        *place("m:grew-0.30", "thorn", things=("green", "vines")), *patch("m:grew-0.30", "g_thorn"), *patch("m:grew-0.30", "green", z=0.05, sz=0.02), *patch("m:grew-0.30", "vines", z=0.045, sz=0.10), ("m:grew-0.05", "green", dict(sz=0.75), 0.5), ("m:grew2-0.05", "green", dict(sz=1.30), 0.5), ("m:grew+0.15", "vines", dict(sz=0.30), 0.8), ("m:choked-0.30", "vines", dict(sz=1.08), 1.0),
        ("m:choked+0.75", "green", dict(vis=0.0), 0.04), *patch("m:choked+0.75", "dry", z=0.05, sz=1.2), ("m:choked+0.80", "dry", dict(sz=0.80), 0.6),
        # good soil: thirty, sixty, a hundred
        *place("b5-0.10", "good", "tom", things=("bag",)), *patch("b5-0.10", "g_good"), *farmer("b5-0.10", 0.0, 0.10, joy=0.5), *throw("b5+0.35"),
        *place("m:one-0.35", "good", things=("one",)), *patch("m:one-0.35", "g_good"), *patch("m:one-0.35", "one", z=0.075, sz=0.02), ("m:one+0.10", "one", dict(sz=1.2), 0.45), ("m:one+0.55", "one", dict(sz=1.0), 0.2),
        *place("m:thirty-0.15", "good", "tom", things=("w30",)), *patch("m:thirty-0.15", "g_good"), *patch("m:thirty-0.15", "w30", z=0.05, sz=0.02), *who("m:thirty-0.15", "tom", 0.0, 0.18, 0.0, arms=(-0.5, 0.4), joy=1.0, head=(0.15, 0, 0)), ("m:thirty-0.10", "w30", dict(sz=1.0), 0.28),
        ("m:sixty-0.10", "w30", dict(vis=0.0), 0.04), *patch("m:sixty-0.10", "w60", z=0.05, sz=0.55), ("m:sixty-0.06", "w60", dict(sz=1.0), 0.28), ("m:sixty-0.05", "tom", dict(arms=(-1.6, 0.7), head=(0, 0, 0)), 0.25),
        ("m:hundred-0.20", "w60", dict(vis=0.0), 0.04), *patch("m:hundred-0.20", "w100", z=0.05, sz=0.55), ("m:hundred-0.16", "w100", dict(sz=1.0), 0.28), ("m:hundred-0.15", "tom", dict(arms=(-2.6, 0.55), head=(-0.15, 0, 0)), 0.22), *hop("m:hundred-0.05", "tom", 5, 0.12, 0.16),
        # what does it mean?
        *place("b6-0.10", "shore", "jesus", "f1", "f2"), *who("b6-0.10", "jesus", 0.02, -0.55, -0.20, s=0.94, arms=(-0.3, 0.2)), *who("b6-0.10", "f1", -0.78, -0.42, PI2 - 0.45, armL=(-1.0, 0.35), head=(0, 0.16, 0)), *who("b6-0.10", "f2", 0.80, -0.42, -PI2 + 0.45, armR=(-2.2, -0.30), head=(0, -0.16, 0)), ("m:mean-0.2", "jesus", dict(head=(0, 0, -0.5)), 0.3), ("m:mean+0.4", "jesus", dict(joy=0.8, head=(0, 0, 0.1)), 0.4),
        *place("m:word-0.35", "shore", "jesus", things=("grain", "gleam")), *who("m:word-0.35", "jesus", 0.0, -0.55, 0.0, s=0.94, joy=0.8, armR=(-1.55, -0.20), head=(0.12, 0, 0.15)), *held("m:word-0.35", "grain", "jesus.R", 0.0, -0.05, 0.075, 1.7), *held("m:word-0.35", "gleam", "jesus.R", 0.0, -0.05, 0.10, 0.8),
        ("m:ground-0.05", "jesus", dict(head=(0.0, 0, 0)), 0.3), ("m:heart-0.30", "jesus", dict(armR=(-0.95, -0.55), joy=1.0), 0.35), ("m:heart-0.05", "grain", dict(s=0.05), 0.15), ("m:heart-0.05", "gleam", dict(x=-0.03, y=-0.03, z=0.02), 0.3),
        # same farmer, same seed, same sunshine
        *place("b7-0.10", "all", "tom", things=("bag", "w100", "vines", "dry")), *each_of(("g_road", "g_rock", "g_thorn", "g_good"), lambda i, n: patch("b7-0.10", n, ROWS[n]) + thing("b7-0.10", f"s{i + 1}", -0.86, ROWS[n] - 0.20, 0.0, 0.72, 0.03, vis=0.0)), *thing("b7-0.10", "w100", 0.0, ROWS["g_good"], z=0.05, vis=0.0), *thing("b7-0.10", "vines", 0.0, ROWS["g_thorn"], z=0.045, vis=0.0), *thing("b7-0.10", "dry", 0.0, ROWS["g_rock"], z=0.05, vis=0.0),
        *farmer("b7-0.10", -0.60, 2.35, 0.0, joy=0.4), *throw("m:seed2"), ("m:sun2-0.10", "tom", dict(armL=(-2.4, -0.10), head=(-0.2, 0, 0.1)), 0.3),
        ("m:only-0.15", "vines", dict(vis=1.0, sz=0.05), 0.04), ("m:only-0.10", "vines", dict(sz=1.0), 0.5), ("m:only-0.15", "w100", dict(vis=1.0, sz=0.05), 0.04), ("m:only-0.10", "w100", dict(sz=0.9), 0.5), ("m:only-0.15", "dry", dict(vis=1.0, sz=0.05), 0.04), ("m:only-0.10", "dry", dict(sz=0.9), 0.5), ("m:only+0.1", "tom", dict(arms=(-1.2, 0.7), head=(0.1, 0, 0)), 0.4),
        # and ground can change
        *place("b8-0.10", "road", "tom", things=("spade",)), *patch("b8-0.10", "g_road"), *who("b8-0.10", "tom", -0.42, YP + 0.05, PI2 - 0.55, z=0.03, armL=(-1.20, 0.05), armR=(-1.0, -0.10), joy=0.6), *held("b8-0.10", "spade", "tom.L", 0.0, -0.03, 0.02), *[k for d in (0.15, 0.95) for k in ((f"m:dug+{d}", "tom", dict(armL=(-0.62, 0.05), armR=(-0.55, -0.15), lean=-0.24), 0.20), (f"m:dug+{d + 0.32:.2f}", "tom", dict(armL=(-1.20, 0.05), armR=(-1.0, -0.10), lean=0.0), 0.25))],
        *place("m:carried-0.25", "rock", "tom", things=("boulder",)), *patch("m:carried-0.25", "g_rock"), *who("m:carried-0.25", "tom", -0.30, YP - 0.10, PI2 - 0.5, z=0.05, arms=(-1.05, -0.10), lean=0.12, joy=0.5), *held("m:carried-0.25", "boulder", "tom.robe", 0.0, -0.40, 0.62, 1.0), ("m:carried-0.20", "tom", dict(x=0.75), 1.7),
        *place("m:pulled-0.25", "thorn", "tom", things=("vines", "pulled")), *patch("m:pulled-0.25", "g_thorn"), *thing("m:pulled-0.25", "vines", 0.62, YP, 0.0, 0.62, 0.045), *who("m:pulled-0.25", "tom", -0.42, YP + 0.05, PI2 - 0.55, z=0.05, arms=(-0.75, -0.05), lean=-0.22), *held("m:pulled-0.25", "pulled", "tom.L", 0.06, -0.05, -0.24, 0.9), ("m:pulled+0.45", "tom", dict(arms=(-1.45, 0.05), lean=0.18, joy=1.0), 0.22), *hop("m:pulled+0.60", "tom", 2, 0.08, 0.14, 0.05),
        # which ground are you?
        *place("b9-0.10", "all", "pip", things=("w100", "vines", "dry")), *each_of(("g_road", "g_rock", "g_thorn", "g_good"), lambda i, n: patch("b9-0.10", n, ROWS[n]) + thing("b9-0.10", f"s{i + 1}", -0.60, ROWS[n] - 0.34, 0.0, 1.10, 0.03)), *thing("b9-0.10", "w100", 0.42, ROWS["g_good"], z=0.05, sz=0.85, s=0.80), *thing("b9-0.10", "vines", 0.44, ROWS["g_thorn"], z=0.045, s=0.78), *thing("b9-0.10", "dry", 0.42, ROWS["g_rock"], z=0.05, s=0.78),
        *pip("b9-0.10", 0.62, ROWS["g_road"], -0.35, z=0.03), ("m:which-0.2", "pip", dict(look=0.7), 0.4), ("m:which+0.6", "pip", dict(look=0.1, face=-0.15), 0.5),
    ],
    shots=[
        ("m:hard-0.42", (0.0, -0.2, 0.72), -90, 7, 4.7, 45, 0.10),
        ("m:who-0.35", (0.02, YP + 0.10, 0.30), -90, 12, 2.7, 46, 0.10),
        ("b1-0.10", (0.0, -0.3, 0.92), -90, 3, 3.3, 46, 0.08),
        ("m:you-0.30", (0.0, 0.2, 0.86), -90, 6, 5.6, 45, 0.12),
        ("b2-0.10", (0.0, 0.7, 1.16), -90, 2, 2.9, 46, 0.12),
        ("b3-0.10", (0.0, YP, 0.26), -90, 11, 2.9, 46, 0.14),
        ("m:shot-0.35", (0.02, -0.2, 0.62), -90, 9, 4.4, 45, 0.08),
        ("m:roots-0.30", (0.0, -0.3, 0.56), -90, 7, 3.6, 46, 0.08),
        ("b4-0.10", (0.05, -0.2, 0.62), -90, 7, 3.4, 45, 0.10),
        ("m:grew-0.30", (0.02, -0.2, 0.62), -90, 9, 4.4, 45, 0.08),
        ("b5-0.10", (0.0, YP, 0.30), -90, 9, 2.7, 46, 0.14),
        ("m:one-0.35", (0.02, -0.2, 0.62), -90, 9, 4.4, 45, 0.08),
        ("m:thirty-0.15", (0.0, YP, 0.20), -90, 10, 1.7, 47, 0.12),
        ("b6-0.10", (0.0, -0.2, 0.72), -90, 7, 4.3, 45, 0.06),
        ("m:word-0.35", (0.0, -0.4, 0.82), -90, 4, 4.2, 45, 0.08),
        ("b7-0.10", (0.04, -0.5, 0.96), -90, 3, 2.3, 47, 0.10),
        ("b8-0.10", (0.0, 0.55, 0.45), -90, 27, 6.6, 42, 0.08),
        ("m:carried-0.25", (0.05, -0.4, 0.62), -90, 7, 3.9, 46, 0.08),
        ("m:pulled-0.25", (0.12, -0.4, 0.62), -90, 7, 3.9, 46, 0.08),
        ("b9-0.10", (0.05, -0.4, 0.66), -90, 7, 3.9, 46, 0.08),
        (None, (0.0, 0.40, 0.72), -90, 25, 5.9, 42, 0.06),
    ],
    sfx=[("m:hard-0.02", "clink.wav", 0.05), ("m:hard+0.22", "clink.wav", 0.05), ("m:hard+0.44", "clink.wav", 0.04), ("m:chomp-0.05", "clonk.wav", 0.10), ("m:chomp+0.25", "clonk.wav", 0.07), ("m:shot-0.06", "boing.wav", 0.10), ("m:roots+0.10", "fire_roar.wav", 0.05), ("m:burned+0.0", "slide-down.wav", 0.07), ("m:grew-0.05", "zip-up.wav", 0.05), ("m:grew2-0.05", "zip-up.wav", 0.05), ("m:choked-0.2", "squeak.wav", 0.07),
         ("m:one+0.08", "ding.wav", 0.07), ("m:thirty-0.10", "zip-up.wav", 0.06), ("m:sixty-0.10", "zip-up.wav", 0.07), ("m:hundred-0.20", "sparkle.wav", 0.14), ("m:word-0.30", "sparkle.wav", 0.08), ("m:dug+0.25", "dig.wav", 0.16), ("m:dug+1.05", "dig.wav", 0.16), ("m:carried-0.1", "stomp.wav", 0.07), ("m:pulled+0.45", "puff.wav", 0.12)],
    each=fly,
)

if __name__ == "__main__":
    stage.main(EP)

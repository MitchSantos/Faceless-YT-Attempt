"""Little Lamb Stories EP70: giants and grasshoppers, and Caleb's mountain (Numbers 13-14; Joshua 14). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(land=("mtn", "palmA"), camp=("tentA", "tentB"), sand=("dune1",), peak=("mtn",), out=())
WHO = ("moses", "s1", "s2", "s3", "s4", "s5", "josh", "caleb", "gia", "gib", "old", "josh2", "kid", "pip")
THINGS = ("grapes", "hop1", "hop2", "jugA", "staff", "rockA", "rockB", "gleam", "sunb", "bowl", "flagp")
place = places(SETS, WHO, THINGS)
TEN = ("s1", "s2", "s3", "s4", "s5")


def land(t, y=3.4, s=1.0):
    return thing(t, "mtn", 0.55, y, 0.0, s) + thing(t, "palmA", -1.35, 1.7, 0.0, 1.1)


def camp(t):
    return thing(t, "tentA", -1.10, 1.9, 0.25, 1.0) + thing(t, "tentB", 1.20, 2.3, -0.25, 1.05)


def row(t, y=0.25, **ch):
    """Five of the ten."""
    return [k for i, n in enumerate(TEN) for k in who(t, n, (-0.92, -0.46, 0.0, 0.46, 0.92)[i], y + (0.30 if i % 2 else 0.0), (0.2, 0.1, 0.0, -0.1, -0.2)[i], s=0.84, **ch)]


def march(t, names, x0, x1, y, d, gap=0.66, **ch):
    """One behind the other, from left to right."""
    return [k for i, n in enumerate(names) for k in who(t, n, x0 - gap * i, y, PI2 - 0.12, **ch) + [(f"{t}+0.04", n, dict(x=x1 - gap * i), d)]]


EP = dict(
    slug="scouts", title="GIVE ME THE GIANTS", ref="Numbers 13",
    verse=["\u201c\u2026give me", "this mountain\u2026\u201d"],
    verse_ref="JOSHUA 14:12 (KJV)",
    vo=dict(
        text=("It took two men to carry one bunch of grapes. And almost everybody was too scared to go back for more.\n"
              "Moses had sent twelve of them to look at the land God promised. They were gone for forty days.\n"
              "\"It's beautiful!\" they said. \"There's milk, and honey, and look at these grapes! But...\"\n"
              "\"The people are giants! Next to them, we looked like grasshoppers!\"\n"
              "Ten of them said, \"We'll never make it.\"\n"
              "But Joshua and Caleb had seen the very same giants. And they said, \"God is with us. Let's go!\"\n"
              "Everybody listened to the ten. So they had to stay in the desert. For forty years.\n"
              "And when it was finally time to share the land, Caleb was eighty-five. And he said to Joshua, \"Give me the mountain... where the giants live.\"\n"
              "And he got it.\n"
              "What do you still want to do, when you're eighty-five?"),
        beats=["It took two men", "Moses had sent twelve", "\"It's beautiful!\" they said.", "\"The people are giants!", "Ten of them said,", "But Joshua and Caleb", "Everybody listened to the", "And when it was", "And he got it.", "What do you still"],
        marks={"scared": "And almost everybody", "look": "to look at", "gone": "They were gone", "milk": "There's milk", "these": "and look at these", "but": "But...", "next": "Next to them", "hoppers": "grasshoppers", "never": "We'll never", "seen": "had seen", "with": "God is with", "go": "Let's go", "stay": "So they had", "forty": "For forty years", "eighty": "Caleb was", "give": "Give me", "where": "where the giants", "you85": "when you're"},
        hold=3.6),
    music=dict(sad="b6", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("b5-0.10", "firstlight", 0.04), ("b6-0.10", "dusk", 0.04), ("m:stay-0.12", "story", 0.04), ("m:stay+1.2", "night", 0.7), ("m:stay+2.1", "story", 0.7), ("m:stay+3.0", "dusk", 0.7), ("b7-0.10", "story", 0.04), ("b8-0.10", "firstlight", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:gone+0.0", "b2-0.15", "40 DAYS"), ("m:forty-0.05", "b7-0.20", "40 YEARS")],
    clip_ok=[(n, "*") for n in THINGS + ("mtn", "palmA", "tentA", "tentB", "dune1")],
    set=dict(desert=True, road=False, hills=0, stones=6, trees=[], sun=None, clouds=[(-1.6, 4.0, 4.1, 0.8), (1.7, 4.1, 4.8, 0.7)], clear=[(-2.8, 2.8, -3.0, 3.0)],
             decor=[("dune", dict(at=(-2.0, 3.55), w=2.3, d=0.85, h=0.50)), ("dune", dict(at=(0.1, 3.85), w=2.0, d=0.8, h=0.40)), ("dune", dict(at=(2.1, 3.5), w=2.2, d=0.85, h=0.52))]),
    cast=dict(
        moses=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0),
        s1=dict(preset="man1", s=0.0), s2=dict(preset="man2", s=0.0), s3=dict(preset="man3", brows=True, s=0.0), s4=dict(preset="man1", robe=(0.50, 0.34, 0.44), s=0.0), s5=dict(preset="man2", robe=(0.36, 0.46, 0.50), brows=True, s=0.0),
        josh=dict(preset="man4", robe=(0.62, 0.26, 0.18), hair=(0.16, 0.10, 0.07), brows=True, sash=(0.88, 0.70, 0.34), s=0.0), caleb=dict(preset="man4", robe=(0.30, 0.48, 0.26), hair=(0.30, 0.18, 0.09), brows=True, sash=(0.86, 0.62, 0.24), s=0.0),
        old=dict(preset="man4", robe=(0.30, 0.48, 0.26), hair=(0.90, 0.88, 0.84), brows=True, sash=(0.86, 0.62, 0.24), s=0.0), josh2=dict(preset="man4", robe=(0.62, 0.26, 0.18), hair=(0.62, 0.60, 0.57), brows=True, sash=(0.88, 0.70, 0.34), s=0.0),
        gia=dict(preset="giant", robe=(0.36, 0.22, 0.44), s=0.0), gib=dict(preset="giant", robe=(0.22, 0.32, 0.26), s=0.0), kid=dict(preset="boy", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        mtn=dict(kind="sinai", vis=0.0, args=dict(h=2.3, r=2.1)), palmA=dict(kind="palm", vis=0.0), tentA=dict(kind="camptent", vis=0.0), tentB=dict(kind="camptent", vis=0.0, args=dict(shut=True)), dune1=dict(kind="dune", vis=0.0),
        grapes=dict(kind="grapepole", vis=0.0, args=dict(L=2.1)), hop1=dict(kind="hopper", vis=0.0), hop2=dict(kind="hopper", vis=0.0, args=dict(col=(0.52, 0.66, 0.24))), jugA=dict(kind="jug", vis=0.0), staff=dict(kind="staff", vis=0.0), rockA=dict(kind="boulder", vis=0.0, args=dict(r=0.40)), rockB=dict(kind="boulder", vis=0.0, args=dict(r=0.36)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.42)), bowl=dict(kind="crock", vis=0.0, args=dict(r=0.13, lid=False)), flagp=dict(kind="staff", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=11.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # two men, one bunch of grapes
        *place("0", "land", "s1", "s2", things=("grapes",)), *land("0"), *who("0", "s1", -0.86, -0.30, PI2, armL=(-1.79, 0.0)), *who("0", "s2", 0.38, -0.30, PI2, armL=(-1.79, 0.0)), *thing("0", "grapes", -0.24, -0.51, 0.0, 1.0, 0.915),
        ("0.04", "s1", dict(x=-0.42), 3.4), ("0.04", "s2", dict(x=0.82), 3.4), ("0.04", "grapes", dict(x=0.20), 3.4), *[(f"{0.04 + 0.33 * i:.2f}", "grapes", dict(z=0.905 if i % 2 == 0 else 0.925), 0.32) for i in range(10)],
        *place("m:scared-0.12", "camp", *TEN), *camp("m:scared-0.12"), *row("m:scared-0.12", sad=0.6), *[k for i, n in enumerate(TEN) for k in ((f"m:scared+{0.25 + 0.08 * i:.2f}", n, dict(arms=(-1.95, -0.35), kneel=0.35, sad=1.0), 0.3), *[(f"m:scared+{0.7 + 0.05 * i + 0.1 * j:.2f}", n, dict(head=(0.12, 0, 0.08 if j % 2 == 0 else -0.08)), 0.1) for j in range(20)])],
        # Moses sent twelve
        *place("b1-0.10", "camp", "moses", "josh", "caleb", "s1", "s2", things=("staff",)), *camp("b1-0.10"), *who("b1-0.10", "moses", -0.72, -0.10, PI2 - 0.50, armR=(-0.9, 0.2)), *held("b1-0.10", "staff", "moses.R", 0.0, -0.03, 0.0, 1.0), *who("b1-0.10", "caleb", 0.16, -0.30, -PI2 + 0.55, s=0.88), *who("b1-0.10", "josh", 0.80, -0.05, -PI2 + 0.55, s=0.88), *who("b1-0.10", "s1", 0.52, 0.52, -PI2 + 0.6, s=0.86), *who("b1-0.10", "s2", 1.18, 0.62, -PI2 + 0.6, s=0.86), ("b1+0.7", "moses", dict(armL=(-1.55, 0.35)), 0.4), ("m:look+0.2", "moses", dict(armL=(-1.55, 0.9), head=(0, 0, -0.5)), 0.4), *nod("m:look+0.9", "caleb", 4),
        *place("m:gone-0.12", "land", "caleb", "josh", things=("rockA", "rockB")), *land("m:gone-0.12"), *thing("m:gone-0.12", "rockA", -0.36, -0.55, 0.0, 1.15), *thing("m:gone-0.12", "rockB", 0.42, -0.45, 0.6, 1.15), *who("m:gone-0.12", "caleb", -0.40, 0.05, 0.1, kneel=0.9), *who("m:gone-0.12", "josh", 0.44, 0.12, -0.1, kneel=0.9), ("m:gone+0.2", "caleb", dict(kneel=0.35, head=(0, 0, 0.5)), 0.35), ("m:gone+0.55", "josh", dict(kneel=0.35, head=(0, 0, -0.5)), 0.35), ("m:gone+1.0", "caleb", dict(head=(0, 0, -0.5)), 0.35), ("m:gone+1.7", "caleb", dict(kneel=0.9), 0.2), ("m:gone+1.75", "josh", dict(kneel=0.9), 0.2),
        # it's beautiful! but...
        *place("b2-0.10", "camp", "s1", "s2", "s3", things=("grapes", "jugA", "bowl")), *camp("b2-0.10"), *who("b2-0.10", "s1", -0.74, -0.10, 0.0, joy=1.0, arms=(-1.45, 0.0), head=(0, 0, 0.25)), *who("b2-0.10", "s2", 0.74, -0.10, 0.0, joy=1.0, arms=(-1.45, 0.0), head=(0, 0, -0.25)), *who("b2-0.10", "s3", 0.0, 0.45, 0.0, joy=1.0, arms=(-2.4, 0.55)), *thing("b2-0.10", "grapes", 0.0, -0.487, 0.0, 1.0, 0.783), *thing("b2-0.10", "jugA", -0.42, -0.75, 0.0, 1.05), *thing("b2-0.10", "bowl", 0.44, -0.75, 0.0, 1.1), *hop("b2+0.0", "s3", 4, 0.08, 0.14), ("m:milk-0.05", "jugA", dict(z=0.10), 0.14), ("m:milk+0.12", "jugA", dict(z=0.0), 0.14), ("m:milk+0.75", "bowl", dict(z=0.10), 0.14), ("m:milk+0.92", "bowl", dict(z=0.0), 0.14), ("m:these+0.0", "grapes", dict(z=0.863), 0.2), ("m:these+0.3", "grapes", dict(z=0.783), 0.2), *[k for n in ("s1", "s2") for k in (("m:these+0.0", n, dict(arms=(-1.656, 0.0)), 0.2), ("m:these+0.3", n, dict(arms=(-1.45, 0.0)), 0.2))],
        *[k for i, n in enumerate(("s1", "s2", "s3")) for k in ((f"m:but-0.05", n, dict(joy=0.0, sad=0.8), 0.25),)], ("m:but+0.0", "s3", dict(arms=(-0.4, 0.2), head=(0.2, 0, 0)), 0.35), ("m:but+0.2", "s1", dict(head=(0, 0, 0.45)), 0.3), ("m:but+0.2", "s2", dict(head=(0, 0, -0.45)), 0.3),
        # giants, and grasshoppers
        *place("b3-0.10", "land", "gia", "s1", "s2"), *land("b3-0.10", 3.9), *who("b3-0.10", "gia", 0.36, 0.55, -0.15, s=1.72, arms="hips"), *who("b3-0.10", "s1", -0.62, -0.55, PI - 0.75, s=0.40, sad=1.0, head=(-0.45, 0, 0)), *who("b3-0.10", "s2", -0.30, -0.80, PI - 0.55, s=0.40, sad=1.0, head=(-0.45, 0, 0)), ("b3+0.3", "gia", dict(head=(0.40, 0, -0.35)), 0.6), ("b3+0.8", "s1", dict(arms=(-2.3, 0.4)), 0.2), ("b3+0.95", "s2", dict(arms=(-2.3, 0.4)), 0.2),
        *place("m:next-0.12", "land", "gia", "s1", "s2", things=()), *land("m:next-0.12", 3.9), *who("m:next-0.12", "gia", 0.45, 0.10, -0.25, s=1.72, arms="hips", head=(0.45, 0, -0.35)), *who("m:next-0.12", "s1", -0.42, -0.60, 0.25, s=0.40, sad=1.0), *who("m:next-0.12", "s2", -0.08, -0.80, -0.05, s=0.40, sad=1.0), *[(f"m:next+{0.09 * i:.2f}", n, dict(rz=0.05 if (i + q) % 2 == 0 else -0.05), 0.09) for q, n in enumerate(("s1", "s2")) for i in range(18)],
        ("m:hoppers-0.12", "s1", dict(s=0.0), 0.04), ("m:hoppers-0.12", "s2", dict(s=0.0), 0.04), *thing("m:hoppers-0.12", "hop1", -0.42, -0.60, 0.25, 0.3), *thing("m:hoppers-0.12", "hop2", -0.02, -0.80, -0.05, 0.3), ("m:hoppers-0.08", "hop1", dict(s=1.05), 0.16), ("m:hoppers-0.04", "hop2", dict(s=1.05), 0.16), *hop("m:hoppers+0.25", "hop1", 3, 0.16, 0.13), *hop("m:hoppers+0.40", "hop2", 3, 0.16, 0.13),
        # ten of them
        *place("b4-0.10", "camp", *TEN), *camp("b4-0.10"), *row("b4-0.10", sad=0.7, arms=(-0.5, 0.2)), *[k for i, n in enumerate(TEN) for k in shake(f"b4+{0.5 + 0.06 * i:.2f}", n, 10, 0.30, 0.15)], ("m:never+0.0", "s3", dict(arms=(-0.95, 0.8)), 0.25), ("m:never+0.15", "s1", dict(arms=(-0.95, 0.6)), 0.25),
        # but Joshua and Caleb
        *place("b5-0.10", "camp", "josh", "caleb", things=("gleam",)), *camp("b5-0.10"), *who("b5-0.10", "josh", 0.47, -0.25, -0.25, arms="hips"), *who("b5-0.10", "caleb", -0.47, -0.25, 0.25, arms="hips"), ("b5+0.9", "caleb", dict(head=(0, 0, 0.45)), 0.35), ("m:seen+0.3", "josh", dict(head=(0, 0, -0.45)), 0.35), *nod("m:seen+0.8", "caleb", 4), ("m:with-0.6", "josh", dict(head=(0, 0, 0)), 0.3), ("m:with-0.05", "caleb", dict(armL=(-2.6, 0.30), head=(-0.15, 0, 0), joy=0.8), 0.3), ("m:with+0.0", "gleam", dict(vis=1.0, x=0.0, y=-0.1, z=1.8, s=1.2, lit=0.7), 0.04), ("m:go-0.05", "caleb", dict(arms=(-2.65, 0.45), joy=1.0), 0.18), ("m:go+0.0", "josh", dict(arms=(-2.65, 0.45), joy=1.0), 0.18), *hop("m:go+0.05", "caleb", 5, 0.12, 0.13), *hop("m:go+0.12", "josh", 5, 0.12, 0.13),
        # everybody listened to the ten
        *place("b6-0.10", "camp", "josh", "caleb", "s1", "s2", "s3", "kid", things=()), *camp("b6-0.10"), *who("b6-0.10", "caleb", -0.50, 0.25, 0.25, arms=(-1.3, 0.7)), *who("b6-0.10", "josh", 0.50, 0.30, -0.25, arms=(-1.3, 0.7)), *who("b6-0.10", "s1", -0.72, -0.60, 0.6, s=0.88), *who("b6-0.10", "s2", 0.72, -0.60, -0.6, s=0.88), *who("b6-0.10", "s3", 0.02, -0.75, 0.0, s=0.88), ("b6-0.10", "kid", dict(s=0.0), 0.04), ("b6+0.2", "s1", dict(face=-0.9, x=-1.25), 1.6), ("b6+0.35", "s2", dict(face=0.9, x=1.25), 1.6), ("b6+0.3", "s3", dict(y=-1.30), 1.8), ("b6+0.9", "caleb", dict(arms=(-0.3, 0.2), sad=0.7), 0.5), ("b6+1.1", "josh", dict(arms=(-0.3, 0.2), sad=0.7), 0.5),
        *place("m:stay-0.12", "sand", "moses", "caleb", "josh", "s1", "kid", "s2", things=("sunb", "staff")), *thing("m:stay-0.12", "dune1", 1.1, 1.8, 0.0, 1.4), *march("m:stay-0.12", ("moses", "caleb", "josh", "kid", "s1", "s2"), 0.35, 2.45, -0.25, 4.7, 0.70, lean=-0.08), *held("m:stay-0.12", "staff", "moses.R", 0.0, -0.03, 0.0, 1.0), ("m:stay-0.10", "kid", dict(s=0.70), 0.04), *thing("m:stay-0.12", "sunb", -1.2, 3.9, 0.0, 1.0, 2.3), ("m:stay-0.08", "sunb", dict(x=0.9, z=3.2), 2.4), ("m:stay+2.3", "sunb", dict(x=1.9, z=2.2), 2.2),
        # Caleb was eighty-five
        *place("b7-0.10", "camp", "old", "josh2", things=("staff",)), *camp("b7-0.10"), *who("b7-0.10", "josh2", -0.55, -0.15, PI2 - 0.55, armL=(-0.9, 0.3)), *who("b7-0.10", "old", 1.45, -0.25, -PI2 + 0.45, lean=-0.10), *held("b7-0.10", "staff", "old.R", 0.0, -0.03, 0.0, 0.95), ("m:eighty-1.6", "old", dict(x=0.42), 1.9), ("m:eighty+0.5", "old", dict(lean=0.0, proud=0.6, face=-PI2 + 0.75), 0.4),
        *place("m:give-0.12", "peak", "old", "josh2", "gia", "gib"), *thing("m:give-0.12", "mtn", 0.10, 3.0, 0.0, 1.0), *who("m:give-0.12", "gia", -0.28, 2.6, 0.1, s=0.62, z=1.28, arms="hips"), *who("m:give-0.12", "gib", 0.52, 2.6, -0.1, s=0.62, z=1.12, arms="hips"), *who("m:give-0.12", "josh2", -0.62, -0.45, PI2 - 0.65, s=0.88), *who("m:give-0.12", "old", 0.30, -0.55, PI + 0.35, s=0.92), ("m:give+0.0", "old", dict(armL=(-2.05, 0.30)), 0.35), ("m:where-0.2", "josh2", dict(head=(-0.2, 0, 0.3), face=PI - 0.5), 0.4), ("m:where+0.4", "josh2", dict(arms=(-2.3, 0.05)), 0.3), ("m:where+0.6", "old", dict(face=-0.35, armL="hips", armR="hips", joy=0.8), 0.5),
        # and he got it
        *place("b8-0.10", "peak", "old", things=("gleam", "flagp")), *thing("b8-0.10", "mtn", 0.0, 0.62, 0.0, 0.50), *who("b8-0.10", "old", 0.0, 0.40, 0.0, z=0.90, s=0.92, joy=1.0, arms=(-2.6, 0.50)), *thing("b8-0.10", "gleam", 0.0, 0.3, 0.0, 1.2, 2.2, lit=0.6), ("b8-0.10", "flagp", dict(vis=0.0), 0.04), *hop("b8+0.05", "old", 5, 0.10, 0.13, 0.90),
        # what do you still want to do when you're eighty-five?
        *place("b9-0.10", "land", "pip", things=("grapes",)), *land("b9-0.10"), *thing("b9-0.10", "grapes", 0.62, -0.10, 0.0, 0.62, 0.40, ry=0.0), ("b9-0.10", "grapes", dict(vis=0.0), 0.04), *pip("b9-0.10", 0.0, -0.45, PI - 0.6, s=0.74), ("m:you85-0.5", "pip", dict(face=0.10, look=0.2), 0.5), *hop("m:you85+1.2", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:scared-0.12", (0.0, 0.0, 0.86), -90, 5, 5.5, 45, 0.08),
        ("b1-0.10", (0.0, 0.2, 0.76), -90, 6, 5.3, 45, 0.08),
        ("m:gone-0.12", (0.10, 0.2, 0.84), -90, 6, 5.4, 45, 0.08),
        ("b2-0.10", (0.02, 0.2, 0.90), -90, 6, 4.8, 45, 0.08),
        ("m:but-0.10", (0.0, 0.0, 0.84), -90, 6, 5.0, 45, 0.08),
        ("b3-0.10", (0.0, 0.1, 0.96), -90, 4, 3.4, 45, 0.08),
        ("m:next-0.12", (0.05, 0.2, 1.10), -90, 3, 6.0, 45, 0.10),
        ("b4-0.10", (-0.10, -0.2, 0.42), -90, 7, 3.2, 45, 0.06),
        ("b5-0.10", (0.0, 0.2, 0.82), -90, 5, 5.2, 45, 0.08),
        ("b6-0.10", (0.0, 0.0, 0.92), -90, 5, 4.4, 45, 0.08),
        ("m:stay-0.12", (0.0, 0.0, 0.78), -90, 8, 5.6, 45, 0.06),
        ("b7-0.10", (0.0, 0.4, 1.05), -90, 5, 5.8, 45, 0.08),
        ("m:eighty+0.35", (0.05, 0.0, 0.84), -90, 5, 4.7, 45, 0.06),
        ("m:give-0.12", (0.30, -0.2, 0.96), -90, 3, 3.0, 45, 0.10),
        ("b8-0.10", (0.0, 1.0, 1.20), -90, 5, 6.2, 45, 0.12),
        ("b9-0.10", (0.0, 0.3, 1.35), -90, 0, 4.6, 45, 0.08),
        (None, (0.02, -0.1, 0.62), -90, 6, 4.2, 45, 0.08),
    ],
    sfx=[("m:scared+0.3", "squeak.wav", 0.05), ("m:gone+0.2", "zip-up.wav", 0.04), ("b2+0.0", "sparkle.wav", 0.06), ("m:milk-0.05", "clonk.wav", 0.05), ("m:but+0.0", "slide-down.wav", 0.05), ("b3+0.1", "stomp.wav", 0.11), ("m:hoppers-0.1", "boing.wav", 0.12), ("m:go+0.0", "sparkle.wav", 0.10), ("m:stay+0.0", "wind_mighty.wav", 0.05), ("m:give+0.1", "sparkle.wav", 0.08), ("b8+0.0", "shofar_short.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

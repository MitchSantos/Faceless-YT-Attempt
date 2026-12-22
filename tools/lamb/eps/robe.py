"""Little Lamb Stories EP32: the woman who touched his robe (Mark 5:24-34). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
LANE = -0.50                                                     # Jesus walks along here, from left to right
WALK = dict(peter=(0.68, -0.22), c1=(0.62, 0.42), c2=(0.02, 0.66), c3=(-0.60, 0.62), c4=(-1.62, 0.16), c5=(-1.25, 0.80), c6=(1.32, 0.16), boy=(1.12, 0.66))
REACH = 0.622                                                    # how far behind him she is when her finger finds the hem


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def place(t, names, **ch):
    return [(t, n, dict(ch), 0.04) for n in names]


def crowd(t, x, on=True, face=PI2, y=LANE, **ch):
    return [(t, n, dict(dict(x=x + dx, y=y + dy, z=0.0, s=(0.74 if n == "boy" else 0.95) if on else 0.0, face=face, arms="down", head=(0, 0, 0), lean=0.0, joy=0.0, sad=0.0, kneel=0.0), **ch), 0.04) for n, (dx, dy) in WALK.items()]


def go(t, dx, dur, x0, y=LANE):
    return [(t, n, dict(x=x0 + dx + a, y=y + b), dur) for n, (a, b) in WALK.items()]


def jesus(t, x, y=LANE, **ch):
    return [(t, "jesus", arm(dict(x=x, y=y, s=1.0, face=PI2, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.3, sad=0.0), ch), 0.04)]


def she(t, x, y, **ch):
    return [(t, "she", arm(dict(x=x, y=y, z=0.0, s=0.95, face=0.0, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0), ch), 0.04)]


LOW = dict(face=PI2, kneel=1.0, lean=-0.42, head=(-0.34, 0, 0), armR=(-0.85, 0.10))      # crouched behind him
OFF = ("d1", "d2", "d3", "mum", "girl", "f1", "f2")


EP = dict(
    slug="robe", title="WHO TOUCHED ME?", ref="Mark 5:25-34",
    verse=["\u201cDaughter,", "thy faith hath", "made thee whole.\u201d"],
    verse_ref="MARK 5:34 (KJV)",
    vo=dict(
        text=("She only wanted to touch his robe. And nobody was ever supposed to know.\n"
              "She'd been sick for twelve years. She went to doctor after doctor, and spent everything she had. And it only got worse.\n"
              "And back then, if you were sick like that, nobody was allowed to touch you. No hugs. Not even a hand to hold. For twelve years.\n"
              "Then she heard that Jesus was coming.\n"
              "The crowd was huge! So she got down low, behind everyone... and she reached.\n"
              "\"If I just touch his robe,\" she thought, \"I'll be healed.\"\n"
              "One finger. And right away... she felt it. She was well!\n"
              "But Jesus stopped. \"Who touched me?\"\n"
              "\"Everybody's touching you!\" said his friends.\n"
              "But he kept looking. And she was so scared. So she knelt down, and told him everything.\n"
              "He wasn't angry. He called her... daughter.\n"
              "\"Daughter, your faith has healed you. Go in peace.\"\n"
              "In all the stories about Jesus, she's the only one he ever called that.\n"
              "So if you're hiding at the back of the crowd today... he already knows you're there."),
        beats=["She only", "She'd been", "And back then", "Then she heard", "The crowd", "\"If I just", "One finger", "But Jesus", "\"Everybody's", "But he kept", "He wasn't", "\"Daughter,", "In all the", "So if"],
        marks={"robe1": "his robe. And", "know": "to know", "twelve": "twelve years. She", "doctor": "doctor after", "doctor2": "doctor, and", "spent": "spent", "worse": "worse", "allowed": "allowed", "touch3": "touch you", "hugs": "No hugs", "hand": "a hand to", "years3": "For twelve", "heard": "heard", "coming": "coming", "huge": "huge", "low": "down low", "reached": "she reached",
               "ifi": "If I just", "healed6": "be healed", "finger": "One finger", "right": "right away", "felt": "felt it", "well": "was well", "stopped": "stopped", "who": "Who touched", "everybody": "Everybody", "friends": "his friends", "looking": "kept looking", "scared": "so scared", "knelt": "knelt", "told": "told him", "angry": "angry", "called": "called her", "daughter1": "daughter.", "faith": "your faith", "healed": "has healed", "peace": "in peace", "stories": "all the stories", "only": "the only one", "hiding": "hiding", "knows": "already knows"}),
    music=dict(sad="b1", resolve="m:felt"),
    endcard_at="b13-0.1",
    mood=[("0", "story", 0.04), ("m:worse-0.45", "dusk", 0.04), ("b2-0.06", "story", 0.04), ("m:years3-0.30", "dusk", 1.6), ("b3-0.06", "story", 0.04)],
    labels=[("m:doctor-0.35", "m:doctor2-0.02", "YEAR 1"), ("m:doctor2", "m:spent-0.15", "YEAR 5"), ("m:spent-0.13", "m:worse-0.47", "YEAR 9"), ("m:worse-0.45", "b2-0.08", "YEAR 12"), ("m:only-0.3", "b13-0.15", "HER FIRST HUG IN 12 YEARS")],
    clip_ok=[("aura", "*"), ("tassels", "jesus"), ("tip", "*"), ("glow", "*"), ("purse", "*")],
    near={("girl", "she"): 0.40, ("girl", "mum"): 0.38}, touch=[("she", "jesus"), ("she", "girl"), ("girl", "she"), ("mum", "girl"), ("girl", "mum")],
    set=dict(road=(-0.55, 1.25), hills=8, stones=8, trees=[(3.5, 2.5, 0.9), (-3.7, 2.7, 1.0)], sun=(0.55, 4.4, 3.5), clouds=[(-2.4, 4.1, 4.8, 0.9), (2.6, 4.1, 5.3, 0.8)],
             decor=[("house", dict(at=(-2.35, 1.55, 0.10), w=1.45, d=1.0, h=1.40)), ("house", dict(at=(2.25, 1.60, 0.10), w=1.35, d=1.0, h=1.25, wall="wall2")), ("house", dict(at=(-0.45, 1.80, 0.20), w=1.2, d=0.9, h=1.55)), ("palm", dict(at=(0.95, 1.95, 0), s=0.95)), ("olive", dict(at=(-1.30, 2.35, 0), s=0.8))]),
    cast=dict(
        she=dict(preset="woman1", robe=(0.44, 0.40, 0.56), cloth=(0.80, 0.70, 0.62), skin=(0.60, 0.41, 0.28), x=0.0, y=0.0),
        jesus=dict(preset="jesus", s=0.0),
        peter=dict(preset="man4", robe=(0.34, 0.46, 0.52), brows=True, s=0.0), c1=dict(preset="man1", s=0.0), c2=dict(preset="woman2", s=0.0), c3=dict(preset="man3", s=0.0), c4=dict(preset="man2", s=0.0), c5=dict(preset="woman3", s=0.0), c6=dict(preset="elder", s=0.0),
        boy=dict(preset="boy", h=0.80, robe=(0.80, 0.46, 0.24), s=0.0),
        f1=dict(preset="man2", robe=(0.60, 0.44, 0.28), s=0.0), f2=dict(preset="woman3", robe=(0.44, 0.52, 0.40), s=0.0),
        d1=dict(preset="elder", robe=(0.70, 0.62, 0.50), s=0.0), d2=dict(preset="man1", robe=(0.52, 0.30, 0.26), s=0.0), d3=dict(preset="rich", s=0.0),
        mum=dict(preset="woman2", s=0.0), girl=dict(preset="girl", h=0.55, s=0.0),
        pip=dict(kind="pip", x=0.0, y=-1.1, face=-0.3, s=0.0),
    ),
    props=dict(
        tassels=dict(kind="tassels", hold="jesus.robe", x=0.0, y=0.0, z=0.0), tip=dict(kind="fingertip", hold="she.L", vis=0.0, rz=PI2),
        glow=dict(kind="glow", x=0.0, y=0.0, z=0.12, s=0.02, lit=0.0, args=dict(power=3.0, r=0.10, count=30, size=0.10)), aura=dict(kind="glow", hold="she.robe", x=0.0, y=-0.30, z=0.55, s=0.02, lit=0.0, args=dict(power=12.0, r=0.26, count=34)),
        table=dict(kind="stool", x=0.02, y=0.02, s=0.0, args=dict(h=0.42)), v1=dict(kind="flask", x=0.0, y=0.02, z=0.65, s=0.0), v2=dict(kind="begbowl", x=0.0, y=0.02, z=0.44, s=0.0, args=dict(coins=4)), v3=dict(kind="bandage", x=0.0, y=0.02, z=0.52, s=0.0),
        purse=dict(kind="pouch", hold="she.L", vis=0.0), coin=dict(kind="coin", x=0.0, y=0.02, z=0.9, s=0.0, args=dict(metal="copper", r=0.042)),
    ),
    keys=[
        # the hook: a hand that almost gets there
        *jesus("0", 0.25), *crowd("0", 0.25), *she("0", 0.25 - REACH - 0.16, LANE + 0.04, **LOW), ("0", "she", dict(armL=(-0.55, 0.02)), 0.04), ("0", "tip", dict(vis=1.0), 0.04), ("0.35", "she", dict(armL=(-1.12, -0.02), x=0.25 - REACH - 0.08), 1.7), ("2.35", "she", dict(armL=(-0.80, 0.0)), 0.35),
        ("m:know-1.55", "tip", dict(vis=0.0), 0.04), ("m:know-1.55", "she", dict(head=(-0.20, 0, 0.75), armL=(-1.05, 0.14)), 0.04), ("m:know-0.55", "she", dict(head=(-0.20, 0, -0.65)), 0.45), ("m:know+0.25", "she", dict(head=(-0.05, 0, 0.0)), 0.4),
        # twelve years of doctors
        *jesus("b1-0.06", 0, s=0.0), *crowd("b1-0.06", 0, False), ("b1-0.06", "tip", dict(vis=0.0), 0.04), *she("b1-0.06", -0.05, 0.10, sad=0.7, armL=(-1.9, -0.45), head=(0.12, 0, 0.1)), ("b1+0.2", "she", dict(lean=-0.10, head=(0.2, 0, -0.1)), 0.8), ("b1+1.2", "she", dict(lean=0.02, head=(0.1, 0, 0.12)), 0.9),
        *she("m:doctor-0.35", -0.66, 0.02, face=PI2 - 0.30, armL=(-1.05, 0.05), sad=0.3), ("m:doctor-0.35", "purse", dict(vis=1.0), 0.04), *place("m:doctor-0.35", ("table",), s=1.0), ("m:doctor-0.35", "d1", dict(s=0.95, x=0.62, y=0.10, face=-PI2 + 0.30, armR=(-1.25, -0.1)), 0.04), ("m:doctor-0.35", "v1", dict(s=1.0), 0.04), ("m:doctor+0.0", "d1", dict(head=(0.25, 0, 0)), 0.3),
        ("m:doctor2", "d1", dict(s=0.0), 0.04), ("m:doctor2", "v1", dict(s=0.0), 0.04), ("m:doctor2", "v3", dict(s=1.0), 0.04), ("m:doctor2", "d2", dict(s=0.95, x=0.62, y=0.10, face=-PI2 + 0.30, arms="hips"), 0.04), ("m:doctor2+0.15", "d2", dict(head=(0.05, 0, 0.35)), 0.25), ("m:doctor2+0.42", "d2", dict(head=(0.05, 0, -0.35)), 0.3), ("m:doctor2", "she", dict(sad=0.55), 0.04),
        ("m:spent-0.13", "d2", dict(s=0.0), 0.04), ("m:spent-0.13", "v3", dict(s=0.0), 0.04), ("m:spent-0.13", "v2", dict(s=1.25), 0.04), ("m:spent-0.13", "d3", dict(s=0.95, x=0.62, y=0.10, face=-PI2 + 0.30, arms="down"), 0.04), ("m:spent-0.13", "she", dict(sad=0.8, armL=(-1.42, -0.16)), 0.04),
        ("m:spent+0.45", "coin", dict(s=1.0, x=-0.17, z=0.78), 0.04), ("m:spent+0.47", "coin", dict(x=0.0, z=0.50), 0.32), ("m:spent+0.80", "coin", dict(s=0.0), 0.04), ("m:spent+1.0", "purse", dict(rx=PI), 0.35), ("m:spent+1.0", "d3", dict(armR=(-1.3, 0.35), head=(0.05, 0, 0.3)), 0.4),
        *she("m:worse-0.45", -0.30, 0.20, kneel=1.0, sad=1.0, head=(0.30, 0, 0.15), arms=(-0.75, -0.25)), *place("m:worse-0.45", ("d3", "table", "v2"), s=0.0), ("m:worse-0.45", "purse", dict(vis=0.0), 0.04),
        # nobody was allowed to touch her
        *she("b2-0.06", -0.98, LANE, face=PI2, sad=0.6, head=(0.10, 0, 0)), ("b2", "she", dict(x=0.35), 5.2),
        ("b2-0.06", "f1", dict(s=0.95, x=1.75, y=LANE - 0.08, face=-PI2), 0.04), ("b2", "f1", dict(x=0.62), 1.9), ("m:allowed-0.55", "f1", dict(x=1.05, y=LANE + 0.92, face=-0.75, armR=(-1.3, 0.2), lean=0.12), 0.7), ("b2-0.06", "f2", dict(s=0.95, x=2.35, y=LANE + 0.40, face=-PI2), 0.04), ("b2", "f2", dict(x=1.25), 2.0), ("m:allowed-0.30", "f2", dict(x=1.72, y=LANE + 0.66, face=-0.95, lean=0.14, armL=(-1.3, 0.2)), 0.7),
        ("b2-0.06", "c4", dict(s=0.95, x=-0.40, y=0.42, face=-PI2), 0.04), ("b2+0.9", "c4", dict(x=-1.05, y=0.72, face=0.4, lean=0.12), 0.9),
        *place("m:hugs-0.30", ("f1", "f2", "c4"), s=0.0), *she("m:hugs-0.30", 0.72, 0.62, face=-0.75, sad=0.8, head=(0.05, 0, 0)), ("m:hugs-0.30", "mum", dict(s=0.95, x=-0.42, y=-0.55, face=PI2, kneel=0.55, arms=(-1.40, 0.28), lean=-0.10, joy=1.0, eyes=1.0), 0.04), ("m:hugs-0.30", "girl", dict(s=0.95, x=0.00, y=-0.55, face=-PI2, arms=(-0.86, 0.36), joy=1.0, eyes=1.0), 0.04), ("m:hugs+0.4", "she", dict(head=(0.22, 0, 0.1)), 0.7),
        *she("m:hand-0.42", -0.55, -0.30, face=PI2 - 0.35, sad=0.4), ("m:hand-0.42", "girl", dict(x=0.95, y=-0.42, face=-PI2, armL="down", eyes=0.0, joy=1.0, armR=(-1.35, 0.0)), 0.04), ("m:hand-0.42", "mum", dict(x=1.70, y=-0.20, face=-PI2, kneel=0.0, lean=0.0, arms="down", eyes=0.0, joy=0.0), 0.04),
        ("m:hand-0.38", "girl", dict(x=0.28), 0.75), ("m:hand-0.05", "she", dict(armL=(-1.15, -0.1), sad=0.0, joy=0.5), 0.45), ("m:hand+0.05", "mum", dict(x=0.86, y=-0.34, arms="reach", sad=0.6), 0.55), ("m:hand+0.62", "girl", dict(x=0.98, armR="down", joy=0.0, sad=0.5), 0.55), ("m:hand+0.62", "mum", dict(x=1.42), 0.55), ("m:hand+0.70", "she", dict(armL=(-0.45, 0.0), sad=0.9, joy=0.0), 0.7),
        *place("m:years3-0.30", ("mum", "girl"), s=0.0), *she("m:years3-0.30", 0.0, -0.45, face=0.0, sad=1.0, head=(0.25, 0, 0)), *[k for n, x, y, f in (("f1", -1.75, 0.55, -PI2), ("f2", 1.72, 0.62, PI2), ("c4", -2.25, 0.30, -PI2), ("c2", 2.28, 0.40, PI2)) for k in ((("m:years3-0.30"), n, dict(s=0.95, x=x, y=y, face=f, lean=0.0, arms="down", sad=0.0), 0.04), ("m:years3-0.25", n, dict(x=x + (-0.5 if x < 0 else 0.5)), 2.4))],
        # he is coming
        *place("b3-0.06", ("f1", "f2", "c4", "c2"), s=0.0), *she("b3-0.06", -0.55, 0.25, kneel=1.0, sad=0.6, head=(0.25, 0, 0.1), arms=(-0.7, -0.2)), ("b3-0.06", "boy", dict(s=0.74, x=-1.75, y=-0.42, face=PI2, joy=1.0, armR=(-1.6, 0.1)), 0.04), ("b3", "boy", dict(x=1.05), 1.9), ("m:heard-0.1", "she", dict(head=(-0.05, 0, 0.55), sad=0.2), 0.4), ("m:coming-0.45", "boy", dict(face=0.1, armL=(-1.6, 0.5), z=0.05), 0.25), ("m:coming-0.05", "she", dict(sad=0.0, joy=0.5, head=(-0.18, 0, 0.75)), 0.4), ("m:coming+0.2", "boy", dict(face=PI2, z=0.0), 0.3), ("m:coming+0.45", "boy", dict(x=2.6), 1.0),
        # the crowd
        *jesus("b4-0.06", -1.25), *crowd("b4-0.06", -1.25), ("b4", "jesus", dict(x=0.35), 3.2), *go("b4", 1.6, 3.2, -1.25), ("b4-0.06", "she", dict(s=0.0), 0.04), ("b4-0.06", "f1", dict(s=0.95, x=-0.55, y=-1.35, face=0.3 + PI, arms="up"), 0.04), ("b4-0.06", "f2", dict(s=0.95, x=1.25, y=-1.40, face=-0.3 + PI, armR=(-2.5, 0.3)), 0.04), ("b4+0.5", "f1", dict(wave=1.0), 0.3),
        *place("m:low-0.75", ("f1", "f2"), s=0.0), *jesus("m:low-0.75", -0.15), *crowd("m:low-0.75", -0.15), *she("m:low-0.75", -0.15 - 1.55, LANE + 0.24, face=PI2, sad=0.0, lean=-0.25, head=(-0.15, 0, 0)), ("m:low-0.75", "c4", dict(s=0.0), 0.04), ("m:low-0.70", "jesus", dict(x=1.30), 4.2), *[k for k in go("m:low-0.70", 1.45, 4.2, -0.15) if k[1] != "c4"],
        ("m:low-0.70", "she", dict(x=0.02), 3.2), ("m:low-0.15", "she", dict(kneel=1.0, lean=-0.42, head=(-0.34, 0, 0), armR=(-0.85, 0.10)), 0.55),
        *jesus("m:reached-0.42", 0.25), *crowd("m:reached-0.42", 0.25), ("m:reached-0.42", "c4", dict(s=0.0), 0.04), *she("m:reached-0.42", 0.25 - REACH - 0.22, LANE + 0.04, **LOW), ("m:reached-0.42", "she", dict(armL=(-0.40, 0.05)), 0.04), ("m:reached-0.1", "she", dict(armL=(-1.05, -0.02), x=0.25 - REACH - 0.10), 1.1),
        # if I just touch his robe
        ("b5", "she", dict(head=(-0.26, 0, 0.10), armL=(-0.95, 0.0)), 0.6), ("m:healed6-0.2", "she", dict(eyes=0.9), 0.35), ("m:healed6+0.45", "she", dict(eyes=0.0, head=(-0.16, 0, -0.05)), 0.4),
        # one finger
        ("b6-0.12", "tip", dict(vis=1.0), 0.04), *she("b6-0.12", 0.25 - REACH - 0.09, LANE + 0.04, **LOW), ("b6-0.12", "she", dict(armL=(-1.02, -0.02)), 0.04), ("b6-0.05", "she", dict(x=0.25 - REACH), 0.95), ("b6+0.80", "glow", dict(x=0.25 - 0.315, y=LANE + 0.02, z=0.11, s=1.0, lit=1.0), 0.35),
        ("m:right-0.10", "glow", dict(s=0.02, lit=0.0), 0.04), ("m:right-0.10", "aura", dict(s=1.0, lit=1.0), 1.0), ("m:right-0.10", "she", dict(armL=(-0.9, 0.0), head=(-0.10, 0, 0)), 0.04), ("m:felt-0.15", "she", dict(head=(-0.30, 0, 0), joy=0.6, lean=-0.10, arms=(-1.55, -0.40)), 0.6), ("m:well-0.25", "she", dict(kneel=0.0, lean=0.0, joy=1.0, face=0.35, head=(-0.18, 0, 0), x=0.25 - REACH - 0.10), 0.7), ("m:well-0.25", "tip", dict(vis=0.0), 0.04), ("m:well+0.45", "she", dict(eyes=1.0), 0.3),
        # who touched me?
        *jesus("b7-0.06", 0.05), *crowd("b7-0.06", 0.05), ("b7-0.06", "aura", dict(s=0.02, lit=0.0), 0.04), *she("b7-0.06", -0.85, LANE + 0.05, face=PI2, joy=0.8), ("b7-0.02", "jesus", dict(x=0.42), 0.65), *go("b7-0.02", 0.37, 0.65, 0.05), ("b7-0.02", "she", dict(x=-0.48), 0.65), *[(f"m:stopped+{0.02 + 0.06 * i:.2f}", n, dict(lean=-0.13 if i % 2 else 0.13, head=(0, 0, 0.3 if i % 2 else -0.3)), 0.2) for i, n in enumerate(WALK)], *[(f"m:stopped+{0.35 + 0.06 * i:.2f}", n, dict(lean=0.0), 0.3) for i, n in enumerate(WALK)], ("m:stopped+0.1", "she", dict(joy=0.0, head=(0.05, 0, 0)), 0.3),
        ("m:stopped+0.45", "jesus", dict(head=(0, 0, -0.75)), 0.5), ("m:who-0.25", "jesus", dict(face=0.15, head=(0.0, 0, -0.35)), 0.6), *[(f"m:who+{0.05 * i:.2f}", n, dict(face="@jesus"), 0.4) for i, n in enumerate(WALK)], ("m:who-0.1", "she", dict(face=PI - 0.35, lean=-0.16, head=(0.25, 0, 0)), 0.4),
        # everybody is
        ("b8-0.06", "she", dict(s=0.0), 0.04), *jesus("b8-0.06", 0.10, face=0.35, head=(0, 0, 0.1)), *[("b8-0.06", n, dict(x=0.10 + x, y=LANE + y, face=f), 0.04) for n, x, y, f in (("peter", 0.86, -0.24, -PI2 + 0.45), ("c1", 0.58, 0.46, -PI2 + 0.2), ("c2", 0.0, 0.64, 0.0), ("c3", -0.60, 0.42, PI2 - 0.2), ("c4", -0.66, -0.24, PI2 - 0.3), ("c5", -1.10, 0.62, 0.9), ("c6", 1.24, 0.20, -0.9), ("boy", 1.02, 0.72, -0.8))], ("m:everybody-0.1", "peter", dict(arms=(-1.45, 0.75), head=(-0.10, 0, 0.2)), 0.25), ("m:everybody+0.45", "peter", dict(arms=(-1.15, 0.95), head=(-0.05, 0, -0.35)), 0.3), ("m:everybody+0.9", "peter", dict(arms=(-1.5, 0.6)), 0.3), ("m:friends", "peter", dict(arms="hips", head=(0, 0, 0.1)), 0.4),
        # he kept looking
        *jesus("b9-0.06", 0.10, face=0.0, head=(0.02, 0, 0.55), joy=0.5), ("b9-0.06", "peter", dict(arms="down"), 0.04), ("b9+0.25", "jesus", dict(head=(0.02, 0, -0.45)), 1.2), ("m:looking+0.9", "jesus", dict(face=-0.55, head=(0.05, 0, -0.35)), 0.5),
        ("m:scared-0.55", "jesus", dict(s=0.0), 0.04), *place("m:scared-0.55", ("peter", "c1", "c4", "c6", "boy"), s=0.0), *she("m:scared-0.55", 0.0, -0.25, face=0.25, sad=0.9, arms=(-1.45, -0.42), head=(0.22, 0, 0)), *[("m:scared-0.55", n, dict(x=x, y=y, face=f), 0.04) for n, x, y, f in (("c2", 0.62, 0.35, 0.1), ("c3", -0.62, 0.30, -0.1), ("c5", 0.05, 0.62, 0.0))],
        *[(f"m:scared+{0.10 * i:.2f}", "she", dict(lean=0.03 * (-1) ** i, head=(0.24, 0, 0.05 * (-1) ** i)), 0.10) for i in range(12)], *[(f"m:scared+{0.25 + 0.15 * i:.2f}", n, dict(x=x, face=f, lean=0.10), 0.5) for i, (n, x, f) in enumerate((("c2", 0.95, -0.7), ("c3", -0.95, 0.7)))],
        # she kneels, and tells him everything
        *jesus("m:knelt-0.45", 0.55, y=-0.42, face=-PI2 + 0.18, joy=0.5), *she("m:knelt-0.45", -0.78, -0.42, face=PI2 - 0.18, sad=0.8, arms="pray", head=(0.25, 0, 0)), ("m:knelt-0.40", "she", dict(x=-0.42), 0.5), ("m:knelt+0.05", "she", dict(kneel=1.0), 0.45), *[("m:knelt-0.45", n, dict(s=0.74 if n == "boy" else 0.95, x=x, y=y, face=f, lean=0.0, arms="down", head=(0, 0, 0)), 0.04) for n, x, y, f in (("c3", -1.32, 0.42, 0.75), ("c5", -0.72, 0.72, 0.35), ("c2", -0.06, 0.78, 0.0), ("c1", 0.60, 0.72, -0.2), ("peter", 1.22, 0.18, -0.95), ("c6", 1.50, 0.75, -0.8))],
        ("m:told-0.2", "she", dict(arms=(-1.3, 0.35), head=(-0.15, 0, 0), sad=0.5), 0.4), ("m:told+0.45", "she", dict(arms=(-1.0, 0.05), head=(0.05, 0, 0.1)), 0.4), ("m:told+0.95", "she", dict(arms="pray", head=(0.32, 0, 0), sad=0.9), 0.5),
        # daughter
        ("b10-0.06", "jesus", dict(joy=0.9, head=(0.18, 0, 0)), 0.04), ("m:angry-0.25", "jesus", dict(head=(0.15, 0, -0.16)), 0.35), ("m:angry+0.15", "jesus", dict(head=(0.15, 0, 0.12)), 0.35), ("m:called-0.5", "jesus", dict(kneel=1.0, x=0.44, head=(0.02, 0, 0)), 0.75), ("m:called-0.5", "she", dict(face=PI2, y=-0.42), 0.4), ("m:called-0.5", "jesus", dict(face=-PI2), 0.5),
        ("m:daughter1-0.35", "jesus", dict(arms=(-1.38, -0.06)), 0.5), ("m:daughter1-0.15", "she", dict(arms=(-1.36, -0.06), head=(-0.05, 0, 0), sad=0.3), 0.5), ("m:daughter1+0.25", "she", dict(sad=0.0, joy=0.8, head=(-0.10, 0, 0)), 0.5), ("m:daughter1", "aura", dict(s=1.0, lit=0.55), 1.0),
        ("m:healed-0.1", "jesus", dict(head=(0.16, 0, 0)), 0.3), ("m:healed+0.4", "jesus", dict(head=(0.0, 0, 0), joy=1.0), 0.4), ("m:peace-0.3", "she", dict(joy=1.0, eyes=1.0, head=(0.12, 0, 0)), 0.4),
        # the first hug
        ("b12-0.06", "aura", dict(s=0.02, lit=0.0), 0.04), *crowd("b12-0.06", 0, False), ("b12-0.06", "jesus", dict(kneel=0.0, x=1.02, y=0.10, face=-PI2 + 0.75, arms="down", joy=1.0, head=(0.05, 0, 0)), 0.04), *she("b12-0.06", -0.10, -0.40, face=0.35, joy=1.0, head=(-0.15, 0, 0), arms="pray"), ("b12-0.06", "girl", dict(s=0.95, x=-1.95, y=-0.50, face=PI2, arms="open", joy=1.0, sad=0.0, eyes=0.0), 0.04), ("b12-0.06", "mum", dict(s=0.95, x=-1.45, y=0.42, face=PI2 - 0.4, arms="pray", joy=1.0, sad=0.0, kneel=0.0, lean=0.0), 0.04), ("b12-0.06", "c2", dict(s=0.95, x=0.42, y=0.75, face=-0.2, joy=1.0), 0.04), ("b12-0.06", "c5", dict(s=0.95, x=-0.55, y=0.82, face=0.2, joy=1.0), 0.04),
        ("m:stories+0.1", "girl", dict(x=-0.52, y=-0.42), 1.75), ("m:stories+0.6", "she", dict(face=-PI2 + 0.1, head=(0.05, 0, 0)), 0.5), ("m:only-0.75", "she", dict(kneel=0.62, arms="open"), 0.55), ("m:only-0.05", "girl", dict(arms=(-0.95, 0.30), eyes=1.0), 0.3), ("m:only-0.05", "she", dict(arms=(-1.62, 0.26), eyes=1.0, head=(0.12, 0, 0.15)), 0.35),
        # at the back of the crowd
        *place("b13-0.1", ("she", "girl", "mum", "c2", "c5"), s=0.0), ("b13-0.1", "jesus", dict(x=0.42, y=-0.35, face=-0.25, arms="down", head=(0, 0, 0), joy=1.0), 0.04), ("b13-0.1", "pip", dict(s=0.85, x=-0.34, y=-1.05, face=0.4, look=0.6), 0.04), ("m:knows-0.4", "jesus", dict(armR=(-0.85, 0.40), head=(0.12, 0, -0.1)), 0.6), ("m:knows+0.3", "pip", dict(face=-0.1, look=0.9), 0.7),
    ],
    shots=[
        ("m:know-1.55", (0.25 - 0.42, LANE - 0.13, 0.20), -92, 5, 1.45, 48, 0.10),
        ("b1-0.06", (0.25 - REACH - 0.02, LANE + 0.1, 0.46), -72, 4, 1.75, 48, 0.08),
        ("m:doctor-0.35", (-0.05, 0.1, 0.80), -90, 4, 2.6, 47, 0.08),
        ("m:worse-0.45", (0.0, 0.05, 0.72), -90, 6, 3.7, 46, 0.05),
        ("b2-0.06", (-0.30, 0.2, 0.45), -90, 8, 2.9, 46, -0.06),
        ("m:hugs-0.30", (0.10, 0.0, 0.80), -90, 13, 5.6, 45, 0.06),
        ("m:hand-0.42", (0.10, -0.2, 0.66), -96, 5, 3.4, 46, 0.06),
        ("m:years3-0.30", (0.12, -0.3, 0.62), -90, 6, 4.5, 46, 0.06),
        ("b3-0.06", (0.0, -0.1, 0.85), -90, 10, 5.4, 45, -0.10),
        ("b4-0.06", (0.0, 0.1, 0.62), -90, 6, 4.1, 45, 0.06),
        ("m:low-0.75", (0.12, -0.3, 0.82), -90, 12, 5.8, 45, 0.08),
        ("m:reached-0.42", [("m:low-0.70", (-0.95, LANE, 0.50)), ("m:reached-0.42", (0.35, LANE, 0.45))], -88, 6, 3.4, 45, 0.04),
        ("b5-0.05", (0.25 - 0.42, LANE - 0.13, 0.20), -92, 5, 1.6, 48, 0.08),
        ("m:ifi+1.25", (0.25 - REACH - 0.06, LANE + 0.1, 0.48), -66, 4, 1.65, 48, 0.06),
        ("m:healed6-0.30", (0.25 - 0.26, LANE - 0.15, 0.15), -96, 6, 1.0, 50, 0.10),
        ("b6-0.12", (0.25 - REACH - 0.06, LANE + 0.1, 0.48), -66, 4, 1.50, 48, 0.08),
        ("m:right-0.10", (0.25 - 0.33, LANE - 0.15, 0.115), -94, 6, 0.80, 50, 0.08),
        ("m:well-0.35", (0.25 - REACH - 0.02, LANE + 0.1, 0.52), -70, 2, 1.75, 48, 0.10),
        ("b7-0.06", (0.25 - REACH, LANE + 0.1, 0.84), -78, 3, 2.7, 47, 0.08),
        ("m:who-0.35", (0.10, -0.3, 0.80), -90, 7, 4.6, 45, 0.06),
        ("b8-0.06", (0.30, LANE, 0.94), -88, 3, 2.6, 47, 0.08),
        ("b9-0.06", (0.18, -0.4, 0.84), -90, 7, 4.0, 45, 0.06),
        ("m:scared-0.55", (0.10, LANE, 1.00), -90, 1, 2.1, 48, 0.10),
        ("m:knelt-0.45", (0.0, -0.2, 0.86), -90, 3, 2.7, 47, 0.10),
        ("b10-0.06", (0.05, -0.3, 0.72), -90, 6, 4.1, 45, 0.06),
        ("m:called-0.55", (0.50, -0.4, 1.02), -108, 0, 2.0, 48, 0.06),
        ("b11-0.05", (0.01, -0.4, 0.56), -90, 5, 2.9, 46, 0.10),
        ("m:peace-0.4", (0.01, -0.4, 0.58), -90, 3, 2.2, 47, 0.08),
        ("b13-0.1", [("b12", (-0.10, -0.2, 0.78)), ("m:only", (-0.28, -0.3, 0.66))], -90, 6, 4.0, 45, 0.16),
        (None, (0.04, -0.6, 0.94), -90, 5, 4.6, 45, 0.06),
    ],
    sfx=[("b2", "crowd_walk.wav", 0.10), ("m:spent+0.78", "clink.wav", 0.18), ("b3+0.2", "crowd_walk.wav", 0.14), ("b4-0.1", "crowd_walk.wav", 0.40), ("b6+0.80", "ding.wav", 0.12), ("m:right", "sparkle.wav", 0.14), ("m:well-0.3", "boing.wav", 0.05), ("b7-0.1", "crowd_walk.wav", 0.16), ("m:daughter1", "sparkle.wav", 0.10), ("m:only", "ding.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

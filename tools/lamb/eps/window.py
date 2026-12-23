"""Little Lamb Stories EP61: he fell asleep in church (Acts 20:7-12). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(street=("tower3", "moonl"), loft=("loft", "wl1", "wl2"), out=())
WHO = ("paul", "boy", "a", "b", "c", "d", "e", "pip")
THINGS = ("lampA", "loafA", "loafB", "gleam", "sign", "sunb", "stoolp", "warm", "feet")
place = places(SETS, WHO, THINGS)
CROWD = ("a", "b", "c", "d", "e")
SIT = dict(kneel=0.92)                       # on the floor


def loft(t, lit=1.0):
    return thing(t, "loft", 0.0, 0.0) + thing(t, "wl1", -1.02, 1.02, 0.0, 1.0, 1.28, lit=lit) + thing(t, "wl2", 1.02, 1.02, 0.0, 1.0, 1.28, lit=lit) + [(t, "warm", dict(vis=1.0, lit=lit), 0.04)]


def sill(t, **ch):
    """The young man, sitting in the open window, his feet on the inside."""
    return who(t, "boy", 0.0, 0.79, 0.0, s=0.84, **{**dict(kneel=0.62, z=0.42, arms=(-0.55, 0.12)), **ch}) + held(t, "feet", "boy.robe", 0.0, -0.10, -0.035, 1.35)


def crowd(t, **ch):
    """The others on the floor, on both sides, all turned to Paul."""
    sp = ((-1.00, 0.10, 0.95), (1.00, 0.10, -0.95), (-0.74, -0.62, 1.45), (0.74, -0.62, -1.45), (-0.62, 0.66, 0.45))
    return each_of(CROWD, lambda i, n: who(t, n, sp[i][0], sp[i][1], sp[i][2], **{**SIT, **ch}))


def talk(t, k=4, dt=0.32, a=0):
    """Paul's hands."""
    g = (((-1.45, 0.45), (-0.6, 0.2)), ((-0.6, 0.2), (-1.45, 0.45)), ((-1.25, 0.60), (-1.25, 0.60)), ((-2.2, 0.35), (-0.6, 0.2)))
    return [(f"{t}+{dt * i:.2f}", "paul", dict(armL=g[(i + a) % 4][0], armR=g[(i + a) % 4][1], head=(0.0, 0.07 if i % 2 else -0.07, 0.25 if i % 2 else -0.25)), dt * 0.9) for i in range(k)]


EP = dict(
    slug="window", title="ASLEEP IN CHURCH", ref="Acts 20",
    verse=["\u201c\u2026Trouble not yourselves;", "for his life is in him.\u201d"],
    verse_ref="ACTS 20:10 (KJV)",
    vo=dict(
        text=("He fell asleep in church. Sitting in a window. Three floors up.\n"
              "Paul was leaving in the morning. So he had a lot to say. And he talked. And he talked. And he talked. Until midnight!\n"
              "The lamps were warm. The boy's eyes got heavy. His head went down. And then... he was gone.\n"
              "Everybody ran down the stairs. And they thought it was too late.\n"
              "But Paul held him in his arms, and said, \"Don't worry. He's alive!\"\n"
              "So what did they do? They went back upstairs. They had something to eat. And Paul... kept talking! Until the sun came up.\n"
              "The Bible doesn't say where the boy sat the second time. But I don't think it was the window.\n"
              "So tell the truth. Did you ever fall asleep in church?"),
        beats=["He fell asleep in", "Paul was leaving in", "The lamps were warm.", "Everybody ran down the", "But Paul held him", "So what did they", "The Bible doesn't say", "So tell the truth."],
        marks={"sit": "Sitting in", "three": "Three floors", "lot": "So he had", "t1": "And he talked", "t2": "And he talked. And he talked. Until", "t3": "And he talked. Until", "until": "Until midnight", "eyes": "The boy's", "head": "His head", "gone": "And then", "was": "he was gone", "late": "And they thought", "dont": "Don't worry", "alive": "He's alive", "back": "They went", "eat": "They had", "kept": "And Paul...", "talking": "kept talking", "sun": "Until the sun", "but": "But I don't", "ever": "Did you"},
        hold=3.6),
    music=dict(sad="m:gone", resolve="m:alive"),
    endcard_at="b7-0.1",
    push=False, hands=False,
    mood=[("0", "night", 0.04), ("m:sun-0.12", "firstlight", 0.04), ("b6-0.10", "firstlight", 0.04), ("b7-0.10", "night", 0.04)],
    labels=[("m:three-0.05", "b1-0.15", "3 FLOORS UP"), ("m:until-0.05", "b2-0.15", "MIDNIGHT")],
    tags=[("b1+0.1", "m:lot-0.1", "paul", "PAUL", 64), ("m:eyes+0.1", "m:head-0.1", "boy", "EUTYCHUS", 58)],
    clip_ok=[(n, "*") for n in THINGS + ("tower3", "loft", "wl1", "wl2")] + [("boy", "*")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.9, 0.9), (3.6, 3.0, 0.9)], sun=None, clouds=[], clear=[(-2.6, 2.6, -3.0, 3.0)]),
    cast=dict(
        paul=dict(preset="man4", robe=(0.34, 0.42, 0.50), beard=True, brows=True, s=0.0), boy=dict(preset="man4", robe=(0.80, 0.62, 0.30), hair=(0.26, 0.15, 0.08), beard=False, brows=True, h=0.76, s=0.0),
        a=dict(preset="man2", s=0.0), b=dict(preset="woman2", s=0.0), c=dict(preset="elder", s=0.0), d=dict(preset="man1", s=0.0), e=dict(preset="woman3", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tower3=dict(kind="threefloors", x=0.0, y=0.6, vis=0.0), loft=dict(kind="loft", vis=0.0), wl1=dict(kind="walllamp", vis=0.0, args=dict(power=11.0)), wl2=dict(kind="walllamp", vis=0.0, args=dict(power=11.0)),
        lampA=dict(kind="oillamp", vis=0.0), loafA=dict(kind="loaf", vis=0.0), loafB=dict(kind="loaf", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.5, count=46, size=0.4)),
        sign=dict(kind="signpost", vis=0.0, args=dict(text="NO\nSITTING", size=0.112, col=(0.96, 0.90, 0.74))), sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.42)), stoolp=dict(kind="stool", vis=0.0), warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)),
        feet=dict(kind="sandals", vis=0.0), moonl=dict(kind="glow", x=0.4, y=-2.6, z=2.3, vis=0.0, args=dict(power=46.0, r=0.01, count=0, size=1.0)),
        fill=dict(kind="glow", x=0.3, y=-2.8, z=1.9, args=dict(power=7.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # asleep, in a window, three floors up
        *place("0", "loft", "boy", "paul", things=("warm", "feet")), *loft("0"), *sill("0", eyes=1.0, head=(0.20, 0, 0)), *who("0", "paul", -0.66, -0.10, PI2 - 0.75, arms=(-1.2, 0.5)), *talk("0.0", 7, 0.30), ("0.6", "boy", dict(head=(0.45, 0.10, 0)), 0.7), ("1.35", "boy", dict(head=(0.12, 0, 0), eyes=0.4), 0.18), ("1.7", "boy", dict(eyes=1.0, head=(0.40, -0.10, 0)), 0.5),
        *place("m:sit-0.12", "street", "boy"), *thing("m:sit-0.12", "tower3", 0.0, 0.6), *who("m:sit-0.12", "boy", 0.30, 0.48, PI + 0.35, s=0.58, z=2.56, kneel=0.62, eyes=1.0, head=(0.30, 0, 0)), *[(f"m:sit+{0.4 + 0.7 * i:.1f}", "boy", dict(ry=0.0, lean=0.10 if i % 2 == 0 else 0.0, head=(0.40 if i % 2 == 0 else 0.15, 0, 0)), 0.6) for i in range(5)],
        # Paul had a lot to say
        *place("b1-0.10", "loft", "paul", "boy", *CROWD, things=("warm", "feet")), *loft("b1-0.10"), *sill("b1-0.10", joy=0.3, head=(0.1, 0, 0)), *crowd("b1-0.10", joy=0.3), *who("b1-0.10", "paul", 0.0, -0.28, 0.0, s=0.96), *talk("b1+0.1", 14, 0.34),
        *place("m:t1-0.12", "loft", "paul", things=("warm",)), *loft("m:t1-0.12"), *who("m:t1-0.12", "paul", 0.0, -0.35, 0.10, s=0.96, joy=0.4), *talk("m:t1-0.10", 5, 0.30, 1),
        *place("m:t2-0.12", "loft", "c", "d", "paul", things=("warm",)), *loft("m:t2-0.12"), *who("m:t2-0.12", "c", -0.40, -0.40, 0.30, eyes=0.5, head=(0.10, 0.12, 0), **SIT), *who("m:t2-0.12", "d", 0.42, -0.40, -0.30, eyes=0.5, head=(0.10, -0.12, 0), **SIT), *who("m:t2-0.12", "paul", 0.0, 0.42, 0.0, s=0.96), *talk("m:t2-0.10", 6, 0.28, 2), ("m:t2+0.4", "c", dict(eyes=1.0, head=(0.40, 0.15, 0)), 0.7), ("m:t2+0.8", "d", dict(armR=(-1.95, -0.45), head=(-0.30, 0, 0), eyes=1.0), 0.4),
        *place("m:t3-0.12", "loft", "paul", things=("warm",)), *loft("m:t3-0.12"), *who("m:t3-0.12", "paul", 0.0, -0.45, -0.05, s=0.96, joy=0.6), *talk("m:t3-0.10", 5, 0.26, 3),
        *place("m:until-0.12", "loft", "paul", "boy", *CROWD, things=("warm", "feet")), *loft("m:until-0.12", 0.8), *sill("m:until-0.12", eyes=0.7, head=(0.25, 0, 0)), *crowd("m:until-0.12", eyes=1.0, head=(0.40, 0.1, 0)), *who("m:until-0.12", "paul", 0.0, -0.28, 0.0, s=0.96, joy=0.6), *talk("m:until-0.10", 5, 0.30),
        # warm lamps, heavy eyes
        *place("b2-0.10", "loft", "boy", things=("warm", "feet")), *loft("b2-0.10", 0.8), *sill("b2-0.10", eyes=0.35, head=(0.05, 0, 0.35)), ("b2+0.6", "boy", dict(eyes=0.7), 0.5),
        *place("m:eyes-0.12", "loft", "boy", things=("warm", "feet")), *loft("m:eyes-0.12", 0.9), *sill("m:eyes-0.12", eyes=0.3, head=(0.05, 0, 0)), ("m:eyes+0.5", "boy", dict(eyes=0.75), 0.5), ("m:eyes+1.1", "boy", dict(eyes=0.35, head=(-0.05, 0.05, 0)), 0.15), ("m:eyes+1.5", "boy", dict(eyes=1.0, head=(0.12, 0, 0)), 0.6), ("m:head-0.1", "boy", dict(head=(0.55, 0.08, 0)), 1.1), ("m:head+1.35", "boy", dict(lean=0.12, head=(0.30, 0, 0)), 0.6),
        *place("m:gone+0.35", "loft", things=("warm",)), *loft("m:gone+0.35", 0.55),
        # down the stairs
        *place("b3-0.10", "street", "paul", *CROWD), *thing("b3-0.10", "tower3", 0.0, 0.6), *each_of(("paul", "a", "b", "d"), lambda i, n: who("b3-0.10", n, -0.42, 0.50, 0.3, s=0.0) + [(f"b3+{0.05 + 0.42 * i:.2f}", n, dict(s=0.80), 0.04), (f"b3+{0.09 + 0.42 * i:.2f}", n, dict(x=2.05 - 0.66 * i, y=-0.50, face=1.0), 1.0)] + [(f"b3+{0.1 + 0.42 * i + 0.17 * k:.2f}", n, dict(z=0.08 if k % 2 == 0 else 0.0), 0.16) for k in range(6)]), (f"b3-0.09", "c", dict(s=0.0), 0.04), (f"b3-0.09", "e", dict(s=0.0), 0.04),
        *place("m:late-0.12", "street", *CROWD), *thing("m:late-0.12", "tower3", 0.0, 1.35), *each_of(CROWD, lambda i, n: who("m:late-0.12", n, (-0.40, 0.36, -0.95, 0.95, 0.0)[i], (-0.40, -0.40, 0.05, 0.05, 0.35)[i], (0.25, -0.25, 0.6, -0.6, 0.0)[i], sad=1.0, head=(0.30, 0, 0), arms=((-1.95, -0.5), (-1.1, -0.4), (-0.4, 0.1), (-1.95, -0.5), (-1.1, -0.4))[i])),
        # alive
        *place("b4-0.10", "street", "paul", "boy"), *thing("b4-0.10", "tower3", 0.0, 1.35), *who("b4-0.10", "paul", 0.22, -0.20, -0.25, kneel=0.75, arms=(-1.15, -0.10), sad=0.3, head=(0.30, 0, -0.3)), *who("b4-0.10", "boy", -0.16, -0.62, 0.30, s=0.84, kneel=0.92, ry=0.30, eyes=1.0, arms=(-0.3, 0.1), head=(0.12, 0.35, 0)), ("m:dont-0.15", "paul", dict(sad=0.0, joy=0.8, head=(0.0, 0, 0.1)), 0.4),
        ("m:alive-0.10", "boy", dict(eyes=0.0, ry=0.0, head=(0, 0, 0), joy=0.9), 0.16), ("m:alive+0.10", "boy", dict(arms=(-2.4, 0.45), kneel=0.80), 0.2), ("m:alive+0.0", "paul", dict(arms=(-2.2, 0.65), joy=1.0), 0.25),
        # so what did they do?
        *place("b5-0.10", "street", "a", "b", "boy", "paul"), *thing("b5-0.10", "tower3", 0.0, 1.35), *who("b5-0.10", "boy", -0.30, -0.45, 0.10, s=0.84, joy=0.9), *who("b5-0.10", "paul", 0.36, -0.35, -0.15, joy=0.6), *who("b5-0.10", "a", -0.95, 0.10, 0.5, joy=0.7), *who("b5-0.10", "b", 0.98, 0.10, -0.5, joy=0.7), ("b5+0.3", "boy", dict(arms=(-1.1, 0.65)), 0.25), ("b5+0.4", "paul", dict(armR=(-2.1, -0.45), head=(-0.05, 0.1, 0)), 0.3), ("b5+1.0", "paul", dict(armR=(-2.7, 0.15), head=(-0.25, 0, 0)), 0.3),
        *place("m:back-0.12", "street", "paul", "boy", "a", "b", "d"), *thing("m:back-0.12", "tower3", 0.0, 0.6), *each_of(("paul", "boy", "a", "b", "d"), lambda i, n: who("m:back-0.12", n, 0.95 + 0.66 * i, -0.45 - 0.40 * i, -PI2 - 0.4, s=0.80 if n != "boy" else 0.70, joy=0.6) + [("m:back-0.08", n, dict(x=-0.40, y=0.42), 0.75 + 0.37 * i), (f"m:back+{0.68 + 0.37 * i:.2f}", n, dict(s=0.0), 0.04)] + [(f"m:back+{-0.08 + 0.17 * k:.2f}", n, dict(z=0.07 if (k + i) % 2 == 0 else 0.0), 0.16) for k in range(4 + 2 * i)]),
        *place("m:eat-0.12", "loft", "boy", "a", "b", "paul", things=("warm", "loafA", "loafB")), *loft("m:eat-0.12"), *who("m:eat-0.12", "boy", -0.32, -0.40, 0.20, s=0.84, joy=1.0, armL=(-1.6, -0.25), **SIT), *who("m:eat-0.12", "b", 0.36, -0.38, -0.20, joy=0.8, armR=(-1.6, -0.25), **SIT), *who("m:eat-0.12", "a", -1.0, 0.15, 0.5, joy=0.6, **SIT), *who("m:eat-0.12", "paul", 0.98, 0.20, -0.5, joy=0.6, **SIT), *held("m:eat-0.12", "loafA", "boy.L", 0.0, -0.04, 0.02, 1.1), *held("m:eat-0.12", "loafB", "b.R", 0.0, -0.04, 0.02, 1.1), *[(f"m:eat+{0.2 + 0.3 * i:.1f}", n, {a: (-1.85, -0.38) if i % 2 == 0 else (-1.4, -0.2)}, 0.28) for i in range(5) for n, a in (("boy", "armL"), ("b", "armR"))],
        *place("m:kept-0.12", "loft", "paul", things=("warm",)), *loft("m:kept-0.12"), *who("m:kept-0.12", "paul", 0.0, -0.42, 0.0, s=0.96, armR=(-1.0, 0.1)), ("m:kept+0.5", "paul", dict(armL=(-2.4, 0.25), head=(-0.05, 0, 0)), 0.3), *[(k[0], *k[1:]) for k in talk("m:talking-0.05", 7, 0.24)],
        *place("m:sun-0.12", "loft", "paul", "boy", *CROWD, things=("warm", "sunb")), *loft("m:sun-0.12", 0.5), *thing("m:sun-0.12", "sunb", 0.0, 3.1, 0.0, 1.0, 0.80), ("m:sun-0.10", "sunb", dict(z=1.25), 1.6), *crowd("m:sun-0.12", eyes=1.0, head=(0.42, 0.12, 0)), *who("m:sun-0.12", "boy", -0.42, -0.62, 0.8, s=0.84, eyes=0.0, joy=0.4, **SIT), *who("m:sun-0.12", "paul", 0.30, -0.10, -0.15, s=0.96, joy=0.7), *talk("m:sun-0.10", 6, 0.28, 2),
        # the second time
        *place("b6-0.10", "loft", "paul", "a", "b", things=("warm", "sunb")), *loft("b6-0.10", 0.6), *thing("b6-0.10", "sunb", -0.22, 3.1, 0.0, 0.8, 1.35), *who("b6-0.10", "paul", 0.0, -0.05, 0.0, s=0.96), *who("b6-0.10", "a", -0.92, -0.25, 0.8, **SIT), *who("b6-0.10", "b", 0.92, -0.25, -0.8, **SIT), *talk("b6+0.0", 11, 0.32), ("b6+1.2", "a", dict(head=(0, 0, 0.7)), 0.3), ("b6+1.8", "b", dict(head=(0, 0, -0.7)), 0.3),
        *place("m:but-0.12", "loft", "boy", "a", things=("warm", "sign", "sunb")), *loft("m:but-0.12", 0.6), *thing("m:but-0.12", "sunb", -0.22, 3.1, 0.0, 0.8, 1.35), *thing("m:but-0.12", "sign", 0.34, 0.45, -0.10, 1.40), *who("m:but-0.12", "boy", -0.42, -0.55, 0.15, s=0.84, joy=0.6, kneel=0.92), *who("m:but-0.12", "a", 1.1, -0.2, -0.8, **SIT), ("m:but+0.5", "boy", dict(head=(0, 0, 0.9)), 0.35), ("m:but+1.1", "boy", dict(head=(0, 0, 0), arms=(-1.1, 0.6)), 0.3),
        # tell the truth
        *place("b7-0.10", "loft", "pip", things=("warm", "stoolp", "lampA")), *loft("b7-0.10", 0.7), *thing("b7-0.10", "stoolp", -0.55, -0.35, 0.0, 1.2), *thing("b7-0.10", "lampA", -0.55, -0.40, 0.2, 1.5, 0.42), *pip("b7-0.10", 0.20, -0.45, -0.20, s=0.72), ("b7+0.4", "pip", dict(rx=0.0, look=0.1), 0.3), ("m:ever-0.1", "pip", dict(face=0.15, look=0.3), 0.4), *hop("m:ever+0.9", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:sit-0.12", (-0.14, 0.4, 0.98), -90, 4, 3.9, 45, 0.16),
        ("b1-0.10", [("m:sit-0.12", (0.12, 0.4, 2.70)), ("m:three-0.3", (0.12, 0.4, 2.70)), ("m:three+0.6", (0.05, 0.4, 1.75))], -90, 1, [("m:sit-0.12", 3.4), ("m:three-0.3", 3.4), ("m:three+0.6", 8.4)], 45, 0.0),
        ("m:t1-0.12", (0.0, 0.0, 0.90), -90, 5, 4.6, 45, 0.10),
        ("m:t2-0.12", (0.0, -0.3, 0.92), -90, 3, 3.1, 46, 0.06),
        ("m:t3-0.12", (0.0, -0.2, 0.84), -90, 4, 3.7, 45, 0.06),
        ("m:until-0.12", (0.0, -0.4, 1.02), -90, 3, 2.3, 46, 0.06),
        ("b2-0.10", (0.0, 0.0, 0.90), -90, 5, 4.6, 45, 0.08),
        ("m:eyes-0.12", (0.44, 0.8, 1.14), -90, 2, 3.7, 46, 0.06),
        ("m:gone+0.35", (0.0, 0.8, 1.02), -90, 3, 3.0, 45, 0.20),
        ("b3-0.10", (0.0, 0.8, 1.02), -90, 3, 3.0, 45, 0.06),
        ("m:late-0.12", (0.10, 0.0, 0.92), -90, 5, 4.6, 45, 0.08),
        ("b4-0.10", (0.0, 0.0, 0.84), -90, 5, 4.4, 45, 0.10),
        ("b5-0.10", (0.0, -0.3, 0.70), -90, 6, 3.3, 45, 0.12),
        ("m:back-0.12", (0.0, -0.2, 0.86), -90, 5, 4.2, 45, 0.06),
        ("m:eat-0.12", (0.10, 0.0, 0.92), -90, 5, 4.6, 45, 0.06),
        ("m:kept-0.12", (0.0, -0.2, 0.72), -90, 6, 4.0, 45, 0.08),
        ("m:sun-0.12", (0.0, -0.4, 0.96), -90, 3, 2.7, 46, 0.12),
        ("b6-0.10", (0.0, 0.0, 0.88), -90, 5, 4.6, 45, 0.10),
        ("m:but-0.12", (0.0, 0.0, 0.88), -90, 5, 4.2, 45, 0.10),
        ("b7-0.10", (0.0, 0.0, 0.80), -90, 5, 4.0, 45, 0.10),
        (None, (-0.08, -0.4, 0.50), -90, 7, 3.4, 45, 0.08),
    ],
    sfx=[("m:three-0.2", "slide-down.wav", 0.07), ("m:until-0.05", "ding.wav", 0.07), *[(f"b3+{0.1 + 0.34 * i:.2f}", "stomp.wav", 0.05) for i in range(6)], ("m:alive-0.08", "sparkle.wav", 0.13), ("m:back+0.0", "clonk.wav", 0.05), ("m:back+0.35", "clonk.wav", 0.05), ("m:talking-0.05", "boing.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

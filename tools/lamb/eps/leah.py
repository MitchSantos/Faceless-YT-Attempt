"""Little Lamb Stories EP152: Jacob, Rachel and Leah (Genesis 29:15-32). Family-friendly; both sisters with dignity, no veil joke, nobody is laughed at."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(field=("rkA", "ol"), camp=("tA", "tB"), party=("fst", "tB"), wide=("tA",), night=("tC",), room=("wrm",), out=())
WHO = ("jac", "rac", "lea", "leB", "lab", "isa", "g1", "g2", "pip")
THINGS = ("hrA", "flk", "sunb", "moonA", "wl", "lpA", "lpB", "gl", "wdA", "wdB", "brd", "bed", "plw", "beamL", "bab", "warm", "hrB")
place = places(SETS, WHO, THINGS)


def field(t):
    return thing(t, "rkA", -1.35, 2.2, 0.4, 1.1) + thing(t, "ol", 1.30, 2.3, 0.0, 1.2)


def camp(t):
    return thing(t, "tA", -1.05, 1.9, 0.15, 1.0) + thing(t, "tB", 1.10, 2.2, -0.15, 1.0)


def days(t, n, d):
    """Suns that hurry across the sky, one after another."""
    o = thing(t, "sunb", -1.5, 3.1, 0.0, 0.75, 1.9)
    for i in range(n):
        a = f"{t}+{0.06 + d * i:.2f}"
        b = f"{t}+{0.06 + d * (i + 0.5):.2f}"
        o += [(a, "sunb", dict(x=0.0, z=2.75), d * 0.48), (b, "sunb", dict(x=1.5, z=1.9), d * 0.40), (f"{t}+{0.06 + d * (i + 0.94):.2f}", "sunb", dict(x=-1.5), 0.02)]
    return o


EP = dict(
    slug="leah", title="THE WRONG SISTER", ref="Genesis 29",
    verse=["\u201c\u2026and they seemed unto him", "but a few days, for the love", "he had to her.\u201d"],
    verse_ref="GENESIS 29:20 (KJV)",
    vo=dict(
        text=("He worked seven years for her. And then, he got the wrong sister.\n"
              "Jacob loved Rachel. And her father, Laban, said, \"Work for me for seven years. And then you can marry her.\"\n"
              "Seven years! And the Bible says that it felt like a few days, because he loved her so much.\n"
              "And then came the wedding! And there was a big party. And it was late. And it was dark.\n"
              "And the next morning, he looked at his bride. And it was Leah! Her big sister!\n"
              "\"What did you do to me?\" he said. \"Why did you trick me?\"\n"
              "But do you know what Jacob did, years before? He tricked his own father. He pretended to be his big brother.\n"
              "And now he knew how that feels.\n"
              "So he married Rachel too. And he had to work for her. For seven more years!\n"
              "And Leah? God saw that nobody loved her. And he gave her a son.\n"
              "Did you ever get caught in your own trick?"),
        beats=["He worked seven years", "Jacob loved Rachel. And", "Seven years! And the", "And then came the", "And the next morning,", "\"What did you do", "But do you know", "And now he knew", "So he married Rachel", "And Leah? God saw", "Did you ever get"],
        marks={"wrong": "he got the wrong", "lab": "And her father", "work": "\"Work for me", "marry": "And then you can", "few": "that it felt like", "party": "And there was a big", "late": "And it was late", "dark": "And it was dark", "look": "he looked at his", "leah": "And it was Leah", "why": "\"Why did you", "trick": "He tricked his own", "pret": "He pretended", "too": "So he married", "work2": "And he had to work", "more": "For seven more", "saw": "God saw that", "son": "And he gave her", "ever": "Did you ever"},
        hold=3.6),
    music=dict(sad="b6", resolve="m:son"),
    card_y=150, endcard_at="b10-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("m:late-0.12", "night", 0.04), ("b4-0.10", "morning", 0.04), ("b5-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04), ("b9-0.10", "dusk", 0.04), ("m:son-0.12", "morning", 0.04), ("b10-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "ol", "tA", "tB", "tC", "fst", "wrm")],
    touch=[("jac", "isa"), ("jac", "leB"), ("jac", "rac")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jac=dict(preset="man4", robe=(0.22, 0.44, 0.44), hair=(0.20, 0.12, 0.07), skin=(0.64, 0.44, 0.30), brows=True, s=0.0), rac=dict(preset="woman1", robe=(0.74, 0.34, 0.40), cloth=(0.94, 0.76, 0.62), brows=True, s=0.0), lea=dict(preset="woman2", robe=(0.36, 0.38, 0.62), cloth=(0.78, 0.80, 0.90), brows=True, s=0.0), leB=dict(preset="woman2", robe=(0.92, 0.86, 0.74), cloth=(0.96, 0.92, 0.84), brows=True, s=0.0), lab=dict(preset="rich", robe=(0.48, 0.30, 0.16), brows=True, s=0.0), isa=dict(preset="elder", robe=(0.50, 0.38, 0.46), cloth=(0.92, 0.86, 0.72), s=0.0), g1=dict(preset="man2", brows=True, s=0.0), g2=dict(preset="woman3", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), tA=dict(kind="camptent", vis=0.0), tB=dict(kind="camptent", vis=0.0, args=dict(col=(0.46, 0.24, 0.20))), tC=dict(kind="camptent", vis=0.0, args=dict(col=(0.44, 0.34, 0.24), shut=True)), fst=dict(kind="feast", vis=0.0), wrm=dict(kind="openhouse", vis=0.0, args=dict(hole=False)), hrA=dict(kind="heart", vis=0.0), hrB=dict(kind="splitheart", vis=0.0), flk=dict(kind="sheepflock", vis=0.0), sunb=dict(kind="sunball", vis=0.0), moonA=dict(kind="moon", vis=0.0), wl=dict(kind="well", vis=0.0), lpA=dict(kind="torch", vis=0.0), lpB=dict(kind="torch", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=18.0, r=0.01, count=0, size=0.8)),
        wdA=dict(kind="word", vis=0.0, args=dict(text="7 YEARS", size=0.26, col=(0.62, 0.08, 0.05), glow=0.10)), wdB=dict(kind="word", vis=0.0, args=dict(text="7 MORE", size=0.28, col=(0.62, 0.08, 0.05), glow=0.10)), brd=dict(kind="nameboard", vis=0.0, args=dict(words=("I AM", "ESAU"), w=0.50, h=0.36, size=0.095)), bed=dict(kind="lowbed", vis=0.0), plw=dict(kind="pillow", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=22.0, a=0.07)), bab=dict(kind="baby", vis=0.0),
        warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he worked seven years for her. And then he got the wrong sister
        *place("0", "field", "jac", "rac", "lea", things=("hrA",)), *field("0"), *who("0", "jac", 0.0, -0.10, -0.55, s=1.0, joy=1.0, arms=(-1.9, -0.24)), *who("0", "rac", -0.64, 0.20, 0.5, s=0.90, joy=0.6), *who("0", "lea", 0.64, 0.20, -0.5, s=0.94), *thing("0", "hrA", -0.32, -0.05, 0.0, 0.0, 1.42), ("0.4", "hrA", dict(s=0.75), 0.25), ("m:wrong-0.1", "jac", dict(face=0.6, joy=0.0, arms=(-0.7, 0.8), lean=-0.10), 0.3), ("m:wrong+0.0", "hrA", dict(s=0.0), 0.2), ("m:wrong+0.4", "lea", dict(armL=(-2.0, 0.3)), 0.3),
        # Jacob loved Rachel
        *place("b1-0.10", "field", "jac", "rac", things=("wl", "hrA")), *field("b1-0.10"), *thing("b1-0.10", "wl", 0.0, 0.75, 0.0, 0.95), *who("b1-0.10", "jac", -0.42, -0.05, PI2 - 0.55, joy=1.0, armL=(-1.9, -0.24)), *who("b1-0.10", "rac", 0.42, -0.05, -PI2 + 0.55, s=0.86, joy=1.0), *thing("b1-0.10", "hrA", 0.0, -0.25, 0.0, 0.0, 1.28), ("b1+0.3", "hrA", dict(s=0.8), 0.3),
        # work for me for seven years
        *place("m:lab-0.12", "camp", "lab", "jac", things=("wdA",)), *camp("m:lab-0.12"), *who("m:lab-0.12", "lab", 0.44, 0.0, -0.75, s=0.98), *who("m:lab-0.12", "jac", -0.46, 0.0, PI2 - 0.55), *thing("m:lab-0.12", "wdA", 0.0, 0.10, 0.0, 0.0, 1.60), ("m:work-0.05", "lab", dict(armR=(-1.5, 0.25)), 0.3), ("m:work+0.7", "wdA", dict(s=1.0), 0.25), ("m:marry-0.05", "jac", dict(joy=1.0, arms=(-2.4, 0.4)), 0.3), *hop("m:marry+0.2", "jac", 3, 0.10),
        # seven years! It felt like a few days
        *place("b2-0.10", "field", "jac", things=("flk", "sunb", "wdA")), *thing("b2-0.10", "rkA", -1.35, 2.2, 0.4, 1.1), ("b2-0.10", "ol", dict(vis=0.0), 0.02), *who("b2-0.10", "jac", 0.0, 0.35, 0.0, s=0.96), *thing("b2-0.10", "flk", 0.0, -0.35, 0.0, 0.55), *days("b2-0.10", 5, 1.25), ("b2-0.10", "wdA", dict(vis=0.0), 0.02), ("m:few-0.1", "jac", dict(joy=1.0, arms=(-1.9, -0.24), eyes=1.0), 0.4), *[(f"m:few+{0.4 + 0.45 * i:.2f}", "jac", dict(head=(0, 0.16 if i % 2 else -0.16, 0)), 0.42) for i in range(5)],
        # the wedding, a big party
        *place("b3-0.10", "party", "jac", "lab", "g1", "g2", things=("lpA", "lpB", "gl")), *thing("b3-0.10", "fst", 0.0, -0.10, 0.0, 0.92), *thing("b3-0.10", "tB", 0.0, 2.6, 0.0, 1.35), *thing("b3-0.10", "lpA", -1.0, 0.9), *thing("b3-0.10", "lpB", 1.0, 0.9), *thing("b3-0.10", "gl", 0.2, -1.6, 0.0, 1.0, 1.7), *who("b3-0.10", "jac", -0.24, 0.42, 0.0, joy=1.0), *who("b3-0.10", "lab", 0.30, 0.42, 0.0, joy=0.6), *who("b3-0.10", "g1", -0.80, 0.50, 0.3, s=0.88, joy=1.0), *who("b3-0.10", "g2", 0.86, 0.50, -0.3, s=0.88, joy=1.0), ("m:party-0.1", "jac", dict(arms=(-2.4, 0.4)), 0.3), *hop("m:party+0.1", "g1", 4, 0.09), *hop("m:party+0.3", "g2", 4, 0.09), ("m:party+0.6", "lab", dict(head=(0, 0, -0.4)), 0.3),
        # it was late and it was dark
        *place("m:late-0.12", "night", "jac", "leB", things=("moonA", "gl")), *thing("m:late-0.12", "tC", 0.0, 2.2, 0.0, 1.35), *thing("m:late-0.12", "moonA", 0.75, 5.0, 0.0, 0.8, 2.9), *thing("m:late-0.12", "gl", 0.2, -1.6, 0.0, 0.5, 1.7), *who("m:late-0.12", "jac", -0.28, 0.0, PI + 0.25, s=0.94), *who("m:late-0.12", "leB", 0.30, 0.0, PI - 0.25, s=0.90), ("m:late-0.05", "jac", dict(y=0.9), 2.6), ("m:late-0.05", "leB", dict(y=0.9), 2.6), ("m:dark-0.05", "gl", dict(lit=0.35), 0.5),
        # the next morning
        *place("b4-0.10", "night", "jac"), *thing("b4-0.10", "tC", 0.0, 1.7, 0.0, 1.35), *who("b4-0.10", "jac", -0.35, 0.0, 0.0, s=0.98, arms=(-2.6, 0.5), eyes=1.0, joy=0.6, head=(-0.12, 0, 0)), *who("b4-0.10", "leB", 0.45, 0.05, -0.2, s=0.94), ("m:look-0.2", "jac", dict(eyes=0.0, arms="down", head=(0, 0, 0)), 0.25), ("m:look+0.3", "jac", dict(face=0.75), 0.4),
        ("m:leah-0.05", "jac", dict(joy=0.0, arms=(-0.7, 0.9), lean=-0.14), 0.15), *hop("m:leah+0.0", "jac", 1, 0.16, 0.22), ("m:leah+0.4", "leB", dict(armL=(-1.9, 0.3), sad=0.4), 0.3),
        # what did you do to me?
        *place("b5-0.10", "camp", "jac", "lab"), *camp("b5-0.10"), *who("b5-0.10", "jac", -0.44, 0.0, PI2 - 0.55, s=0.96, armL=(-1.5, 0.15)), *who("b5-0.10", "lab", 0.44, 0.0, -0.70, s=0.98), *[(f"b5+{0.3 + 0.25 * i:.2f}", "jac", dict(armL=(-1.9 if i % 2 else -1.45, 0.15)), 0.22) for i in range(8)], ("m:why-0.05", "jac", dict(arms=(-0.8, 0.9)), 0.25), ("m:why+0.3", "lab", dict(arms=(-0.75, 1.0), head=(0, 0.14, 0)), 0.3),
        # he had tricked his own father, years before
        *place("b6-0.10", "room", "jac", things=("warm",)), *thing("b6-0.10", "wrm", 0.0, 0.0), ("b6-0.10", "warm", dict(vis=1.0), 0.02), *who("b6-0.10", "jac", 0.0, 0.0, 0.25, s=0.92, head=(0.12, 0, 0.3), arms=(-2.0, -0.26)), ("b6+1.4", "jac", dict(head=(0.05, 0, -0.5)), 0.4),
        *place("m:trick-0.12", "room", "jac", "isa", things=("warm", "bed", "plw", "brd")), *thing("m:trick-0.12", "wrm", 0.0, 0.0), ("m:trick-0.12", "warm", dict(vis=1.0), 0.02), *thing("m:trick-0.12", "bed", 0.40, 0.45, 0.0, 0.9), *thing("m:trick-0.12", "plw", 0.85, 0.45, PI, 0.9, 0.25), *who("m:trick-0.12", "isa", 0.42, 0.02, -PI2 + 0.45, s=0.90, eyes=1.0, joy=0.5), *who("m:trick-0.12", "jac", -0.42, 0.0, 0.30, s=0.90), ("m:trick-0.12", "brd", dict(vis=0.0), 0.02), ("m:trick+0.6", "isa", dict(armR=(-1.35, 0.1)), 0.4), *held("m:pret-0.05", "brd", "jac.robe", 0.0, -0.36, 0.62, 0.08), ("m:pret-0.009", "brd", dict(y=-0.36, z=0.80, s=1.35), 0.2), ("m:pret-0.05", "jac", dict(arms=(-0.85, 0.16), face=0.10, head=(0, 0, 0.3)), 0.2), ("m:pret+0.8", "jac", dict(head=(0, 0, -0.1)), 0.3), *nod("m:pret+1.0", "isa", 3),
        # and now he knew how that feels
        *place("b7-0.10", "camp", "jac"), *camp("b7-0.10"), *who("b7-0.10", "jac", 0.0, 0.0, 0.15, s=1.02, sad=1.0, head=(0.30, 0, 0), arms=(-1.9, -0.26)),
        # so he married Rachel too, seven more years
        *place("b8-0.10", "camp", "jac", "rac", things=("hrA",)), *camp("b8-0.10"), *who("b8-0.10", "jac", -0.32, 0.0, 0.55, joy=1.0), *who("b8-0.10", "rac", 0.32, 0.0, -0.55, s=0.86, joy=1.0), *thing("b8-0.10", "hrA", 0.0, -0.10, 0.0, 0.8, 1.40),
        *place("m:work2-0.12", "field", "jac", things=("flk", "sunb", "wdB")), *thing("m:work2-0.12", "rkA", -1.35, 2.2, 0.4, 1.1), ("m:work2-0.12", "ol", dict(vis=0.0), 0.02), *who("m:work2-0.12", "jac", 0.0, 0.35, 0.0, s=0.96, sad=0.4), *thing("m:work2-0.12", "flk", 0.0, -0.35, 0.0, 0.55), *days("m:work2-0.12", 3, 1.25), *thing("m:work2-0.12", "wdB", 0.0, 0.2, 0.0, 0.0, 1.72), ("m:more-0.05", "wdB", dict(s=1.0), 0.2), ("m:more+0.0", "jac", dict(arms=(-0.75, 0.9), head=(0.2, 0, 0)), 0.3),
        # and Leah? God saw that nobody loved her
        *place("b9-0.10", "camp", "lea", things=("beamL",)), *camp("b9-0.10"), *who("b9-0.10", "lea", 0.0, 0.0, 0.2, s=1.0, sad=1.0, head=(0.28, 0, 0), arms=(-0.5, -0.1)), ("b9-0.10", "beamL", dict(vis=0.0), 0.02), *thing("m:saw-0.05", "beamL", 0.10, 0.65), ("m:saw+0.5", "lea", dict(head=(-0.16, 0, 0)), 0.5),
        *place("m:son-0.12", "camp", "lea", things=("bab", "hrA")), *camp("m:son-0.12"), *who("m:son-0.12", "lea", 0.0, 0.0, 0.05, s=1.04, joy=1.0, arms=(-1.0, -0.42), head=(0.24, 0, 0)), *held("m:son-0.12", "bab", "lea.robe", 0.0, -0.30, 0.66, 0.95), *thing("m:son-0.12", "hrA", 0.0, -0.10, 0.0, 0.0, 1.52), ("m:son+0.5", "hrA", dict(s=0.75), 0.3), *[(f"m:son+{0.3 + 0.5 * i:.1f}", "lea", dict(lean=0.03, head=(0.24, 0.08 if i % 2 else -0.08, 0)), 0.48) for i in range(4)],
        # did you ever get caught in your own trick?
        *place("b10-0.10", "field", "jac", "pip"), *field("b10-0.10"), *who("b10-0.10", "jac", -0.42, 0.05, 0.3, armL=(-2.35, 0.05), sad=0.4), *pip("b10-0.10", 0.40, -0.30, -0.7, s=0.72), ("m:ever+0.4", "pip", dict(face=0.0), 0.35), *nod("m:ever+1.0", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.98), -90, 5, 4.5, 45, 0.05),
        ("m:lab-0.12", (0.0, 0.1, 0.92), -90, 5, 4.4, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 1.00), -90, 5, 4.3, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 1.05), -90, 6, 5.4, 45, 0.05),
        ("m:late-0.12", (0.0, 0.2, 0.92), -90, 7, 5.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.3, 1.08), -90, 5, 5.0, 45, 0.05),
        ("b5-0.10", (0.05, 0.0, 0.98), -90, 5, 4.2, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.96), -90, 5, 4.1, 45, 0.05),
        ("m:trick-0.12", (0.0, 0.0, 0.90), -90, 5, 4.2, 45, 0.05),
        ("b7-0.10", (0.05, 0.0, 0.86), -90, 6, 4.4, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.98), -90, 5, 3.7, 45, 0.05),
        ("m:work2-0.12", (0.0, 0.0, 0.98), -90, 5, 4.1, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 1.10), -90, 6, 5.4, 45, 0.05),
        ("m:son-0.12", (0.0, 0.0, 0.98), -90, 5, 3.9, 45, 0.05),
        ("b10-0.10", (0.0, 0.0, 0.98), -90, 5, 3.7, 45, 0.05),
        (None, (0.0, 0.0, 0.79), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:wrong-0.05", "boing.wav", 0.05), ("m:work+0.7", "stomp.wav", 0.05), ("m:party-0.1", "crowd_shout.wav", 0.03), ("m:leah-0.02", "boing.wav", 0.07), ("m:pret-0.05", "knock.wav", 0.04), ("m:more-0.05", "stomp.wav", 0.05), ("m:son+0.4", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

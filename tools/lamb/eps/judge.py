"""Little Lamb Stories EP149: the widow who didn't quit (Luke 18:1-8). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(court=("crt",), room=("wrm",), road=("rkA", "ol"), out=())
WHO = ("wid", "jud", "jes", "f1", "f2", "kid", "pip")
THINGS = ("chr", "bed", "plw", "blk", "tbl", "sop", "jugA", "prs", "scr", "beamL", "warm", "moonA", "bbl", "wdN", "cndl", "zz")
place = places(SETS, WHO, THINGS)


def court(t):
    return thing(t, "crt", 0.0, 1.1)


def room(t):
    return thing(t, "wrm", 0.0, 0.0) + [(t, "warm", dict(vis=1.0), 0.04)]


def road(t):
    return thing(t, "rkA", -1.35, 2.0, 0.4, 1.1) + thing(t, "ol", 1.30, 2.1, 0.0, 1.2)


def jud(t, x=0.45, y=0.25, face=-0.7, **ch):
    """The judge on his chair."""
    return thing(t, "chr", x, y + 0.10, face, 1.05) + who(t, "jud", x, y - 0.04, face, **{**dict(s=0.96), **ch})


def comes(t, d=0.55):
    """She walks in from the left once more."""
    return who(t, "wid", -1.25, -0.05, PI2 - 0.45, s=0.90) + [(f"{t}+0.04", "wid", dict(x=-0.42), d), (f"{t}+{d + 0.05:.2f}", "wid", dict(arms="pray"), 0.2)]


EP = dict(
    slug="judge", title="SHE DIDN'T QUIT", ref="Luke 18",
    verse=["\u201c\u2026men ought always to pray,", "and not to faint.\u201d"],
    verse_ref="LUKE 18:1 (KJV)",
    vo=dict(
        text=("She had no money. And no power. But she had one thing. She didn't quit.\n"
              "Jesus told this story. There was a judge, who didn't care about God. And he didn't care about people either.\n"
              "And there was a widow. Somebody had done her wrong. And she came to him. \"Please. Help me!\"\n"
              "\"No,\" he said.\n"
              "So she came back. \"No.\" And she came back. \"No!\" And she came back.\n"
              "She was there in the morning. She was there at lunch. She was probably there in his dreams.\n"
              "And finally, he said, \"I don't care about God. And I don't care about people. But this woman is wearing me out!\"\n"
              "And he helped her!\n"
              "And Jesus said, \"If even a bad judge will listen, what about God? Won't he help his own children, who call him day and night?\"\n"
              "So what did you stop asking for?"),
        beats=["She had no money.", "Jesus told this story.", "And there was a", "\"No,\" he said.", "So she came back.", "She was there in", "And finally, he said,", "And he helped her!", "And Jesus said, \"If", "So what did you"],
        marks={"one": "But she had one", "quit": "She didn't quit", "jud": "There was a judge", "peop": "And he didn't care about people", "wid": "And there was a widow", "came": "And she came to him", "no1": "\"No,\"", "back1": "So she came back", "no2": "\"No.\"", "back2": "And she came back. \"No!", "no3": "\"No!\"", "back3": "And she came back.", "lunch": "She was there at lunch", "dream": "She was probably", "wear": "But this woman", "even": "\"If even", "god": "what about God", "kids": "Won't he help", "what": "So what did you"},
        hold=3.6),
    music=dict(sad="b2", resolve="b7"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b5-0.10", "morning", 0.04), ("m:lunch-0.12", "story", 0.04), ("m:dream-0.12", "night", 0.04), ("b6-0.10", "story", 0.04), ("m:kids-0.12", "night", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("crt", "wrm", "rkA", "ol")],
    touch=[("jud", "wid"), ("jes", "f1")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        wid=dict(preset="woman1", robe=(0.26, 0.30, 0.44), cloth=(0.46, 0.42, 0.50), brows=True, s=0.0), jud=dict(preset="elder", robe=(0.40, 0.18, 0.40), cloth=(0.86, 0.70, 0.34), beard_col=(0.50, 0.46, 0.42), brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), f1=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), f2=dict(preset="woman2", brows=True, s=0.0), kid=dict(preset="girl", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        crt=dict(kind="court", vis=0.0), wrm=dict(kind="openhouse", vis=0.0, args=dict(hole=False)), rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), chr=dict(kind="chair", vis=0.0), bed=dict(kind="lowbed", vis=0.0), plw=dict(kind="pillow", vis=0.0), blk=dict(kind="blanket", vis=0.0, args=dict(L=0.80, w=0.40, h=0.42, col=(0.52, 0.26, 0.42))), tbl=dict(kind="plaintable", vis=0.0), sop=dict(kind="soupbowl", vis=0.0), jugA=dict(kind="jug", vis=0.0), prs=dict(kind="pouch", vis=0.0), scr=dict(kind="rolledletter", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=22.0, a=0.07)), moonA=dict(kind="moon", vis=0.0), bbl=dict(kind="cloud", vis=0.0), wdN=dict(kind="word", vis=0.0, args=dict(text="NO", size=0.40, col=(0.66, 0.16, 0.12), glow=0.10)), cndl=dict(kind="oillamp", vis=0.0), zz=dict(kind="zzz", vis=0.0),
        warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # no money, no power. But she didn't quit
        *place("0", "road", "wid"), *road("0"), *who("0", "wid", 0.0, 0.0, 0.0, s=1.0, sad=0.5, arms=(-0.75, 0.9)), ("m:one-0.05", "wid", dict(sad=0.0, arms=(-0.1, 0.16)), 0.3), ("m:quit-0.05", "wid", dict(arms="hips"), 0.25), *nod("m:quit+0.2", "wid", 4),
        # there was a judge
        *place("b1-0.10", "road", "jes", "f1", "f2"), *road("b1-0.10"), *who("b1-0.10", "jes", 0.40, 0.05, -PI2 + 0.7, armR=(-1.1, 0.35)), *who("b1-0.10", "f1", -0.62, 0.0, PI2 - 0.5), *who("b1-0.10", "f2", -0.30, 0.55, PI2 - 0.7),
        *place("m:jud-0.12", "court", "jud", things=("chr",)), *court("m:jud-0.12"), *jud("m:jud-0.12", 0.0, 0.0, 0.0, s=1.0), ("m:jud+0.7", "jud", dict(arms=(-1.2, -0.30)), 0.3), ("m:jud+1.2", "jud", dict(head=(-0.15, 0, 0.35)), 0.3), *shake("m:peop+0.2", "jud", 6),
        # and there was a widow. Please, help me
        *place("b2-0.10", "road", "wid"), *road("b2-0.10"), *who("b2-0.10", "wid", 0.0, 0.0, 0.25, s=1.0, sad=1.0, head=(0.22, 0, 0)),
        *place("m:came-0.12", "court", "wid", "jud", things=("chr",)), *court("m:came-0.12"), *jud("m:came-0.12"), *comes("m:came-0.12", 0.9), ("m:came+0.9", "wid", dict(sad=0.8, kneel=0.3), 0.3),
        # no
        *place("b3-0.10", "court", "jud", things=("chr", "wdN")), *court("b3-0.10"), *jud("b3-0.10", 0.0, 0.0, 0.0, s=1.04, arms=(-1.2, -0.30)), *thing("b3-0.10", "wdN", 0.0, -0.05, 0.0, 0.05, 1.62), ("m:no1-0.02", "wdN", dict(s=1.0), 0.15), ("m:no1-0.02", "jud", dict(armR=(-1.5, 0.15)), 0.2),
        # so she came back. No. And she came back. No. And she came back
        *place("b4-0.10", "court", "wid", "jud", things=("chr",)), *court("b4-0.10"), *jud("b4-0.10"), *comes("b4-0.10"), ("m:no2-0.05", "jud", dict(armR=(-1.6, 0.2)), 0.15),
        *place("m:back2-0.12", "court", "wid", "jud", things=("chr",)), *court("m:back2-0.12"), *jud("m:back2-0.12", head=(0.1, 0, 0)), *comes("m:back2-0.12"), ("m:no3-0.05", "jud", dict(arms=(-1.8, 0.4), lean=0.10), 0.15),
        *place("m:back3-0.12", "court", "wid", "jud", things=("chr",)), *court("m:back3-0.12"), *jud("m:back3-0.12", arms=(-2.2, -0.32), head=(0.2, 0, 0)), *comes("m:back3-0.12"),
        # in the morning, at lunch, in his dreams
        *place("b5-0.10", "room", "jud", "wid", things=("warm", "bed", "plw")), *room("b5-0.10"), *thing("b5-0.10", "bed", 0.15, 0.25, 0.0, 1.05), *thing("b5-0.10", "plw", -0.42, 0.25, 0.0, 1.0, 0.28), *who("b5-0.10", "jud", 0.35, -0.22, -0.4, arms=(-2.6, 0.5), head=(-0.15, 0, 0), eyes=1.0), *who("b5-0.10", "wid", -0.55, -0.22, 0.6, s=0.88, joy=0.5), ("b5+0.8", "jud", dict(eyes=0.0, arms=(-0.5, 0.3), head=(0, 0, -0.4)), 0.2), ("b5+0.9", "wid", dict(armL=(-2.3, 0.3)), 0.25),
        *place("m:lunch-0.12", "room", "jud", "wid", things=("warm", "tbl", "sop", "jugA")), *room("m:lunch-0.12"), *thing("m:lunch-0.12", "tbl", 0.10, 0.0, 0.0, 1.0), *thing("m:lunch-0.12", "sop", 0.35, -0.05, 0.0, 1.2, 0.44), *thing("m:lunch-0.12", "jugA", -0.35, 0.0, 0.0, 0.9, 0.621), *who("m:lunch-0.12", "jud", 0.35, 0.52, -0.1, armR=(-1.3, 0.0)), *who("m:lunch-0.12", "wid", -0.25, 0.60, 0.5, s=0.88, joy=0.5), ("m:lunch+0.5", "jud", dict(head=(0, 0, -0.55), armR="down"), 0.25), ("m:lunch+0.6", "wid", dict(arms="pray"), 0.25),
        *place("m:dream-0.12", "room", "jud", "wid", things=("bed", "plw", "blk", "bbl")), *thing("m:dream-0.12", "wrm", 0.0, 0.35), ("m:dream-0.12", "warm", dict(vis=0.0), 0.04), *thing("m:dream-0.12", "bed", 0.0, -0.05, 0.0, 1.10), *thing("m:dream-0.12", "plw", -0.55, -0.05, 0.0, 1.0, 0.29), *who("m:dream-0.12", "jud", 0.56, -0.05, PI2, s=0.92, lie=1.0, z=0.33, eyes=1.0, arms=(-0.05, -0.02)), *thing("m:dream-0.12", "blk", 0.22, -0.05, 0.0, 1.1, 0.26), *thing("m:dream-0.12", "bbl", -0.28, 0.25, 0.0, 0.0, 0.93), ("m:dream+0.1", "bbl", dict(s=0.50), 0.3), *who("m:dream-0.12", "wid", -0.28, 0.02, 0.0, s=0.02, z=0.98, arms="pray"), ("m:dream+0.2", "wid", dict(s=0.40), 0.3),
        # this woman is wearing me out
        *place("b6-0.10", "court", "jud", things=("chr",)), *court("b6-0.10"), *jud("b6-0.10", 0.0, 0.0, 0.0, s=1.02, arms=(-1.2, -0.30)), *shake("b6+1.8", "jud", 6), ("m:wear-0.1", "jud", dict(arms=(-2.25, -0.25), head=(0.25, 0, 0), sad=1.0), 0.3), *[(f"m:wear+{0.3 + 0.3 * i:.1f}", "jud", dict(head=(0.25, 0.14 if i % 2 else -0.14, 0)), 0.28) for i in range(4)],
        # and he helped her
        *place("b7-0.10", "court", "jud", "wid", things=("scr",)), *court("b7-0.10"), *who("b7-0.10", "jud", 0.46, 0.0, -PI2 + 0.55, armR=(-1.45, 0.05)), *who("b7-0.10", "wid", -0.44, 0.0, PI2 - 0.55, s=0.90, armL=(-1.45, 0.05), joy=1.0), *held("b7-0.10", "scr", "jud.R", 0.0, -0.05, 0.03, 1.3), ("b7+0.4", "scr", dict(hold="wid.L"), 0.04), ("b7+0.45", "wid", dict(armL=(-2.35, 0.95)), 0.25), *hop("b7+0.6", "wid", 3, 0.10),
        # what about God?
        *place("b8-0.10", "road", "jes", "kid"), *road("b8-0.10"), *who("b8-0.10", "jes", 0.0, 0.0, 0.0, s=1.02, armL=(-1.2, 0.3)), *who("b8-0.10", "kid", 0.60, 0.10, -0.6, s=0.95), ("m:god-0.1", "jes", dict(armL=(-2.6, 0.25), joy=0.6), 0.4),
        *place("m:kids-0.12", "road", "kid", "wid", things=("beamL", "moonA")), *road("m:kids-0.12"), *thing("m:kids-0.12", "moonA", -0.75, 4.4, 0.0, 0.85, 2.75), *thing("m:kids-0.12", "beamL", 0.0, 0.55), *who("m:kids-0.12", "kid", 0.26, -0.10, -0.1, s=1.0, kneel=0.7, arms="pray", eyes=1.0, joy=0.5), *who("m:kids-0.12", "wid", -0.36, 0.05, 0.1, s=0.92, kneel=0.7, arms="pray", eyes=1.0, joy=0.5), ("m:kids+1.6", "kid", dict(eyes=0.0, head=(-0.22, 0, 0)), 0.2), ("m:kids+1.8", "wid", dict(eyes=0.0, head=(-0.22, 0, 0)), 0.2),
        # what did you stop asking for?
        *place("b9-0.10", "road", "wid", "pip"), *road("b9-0.10"), *who("b9-0.10", "wid", -0.42, 0.05, 0.4, joy=0.8), *pip("b9-0.10", 0.36, -0.30, -0.6, s=0.72), ("m:what+0.2", "pip", dict(face=0.0), 0.35), *nod("m:what+0.9", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 1.00), -90, 5, 3.8, 45, 0.05),
        ("m:jud-0.12", (0.0, 0.1, 0.94), -90, 5, 4.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.98), -90, 5, 3.8, 45, 0.05),
        ("m:came-0.12", (0.0, 0.0, 0.94), -90, 5, 3.7, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.90), -90, 5, 4.4, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 1.10), -90, 5, 3.8, 45, 0.03),
        ("m:back2-0.12", (0.0, 0.0, 0.90), -90, 5, 4.4, 45, 0.03),
        ("m:back3-0.12", (0.0, 0.0, 0.90), -90, 5, 4.2, 45, 0.03),
        ("b5-0.10", (0.0, 0.0, 0.90), -90, 5, 4.0, 45, 0.03),
        ("m:lunch-0.12", (0.0, 0.0, 0.86), -90, 6, 4.3, 45, 0.04),
        ("m:dream-0.12", (0.05, 0.1, 0.84), -90, 7, 4.2, 45, 0.04),
        ("b6-0.10", (0.0, 0.0, 0.80), -90, 9, 4.6, 45, 0.04),
        ("b7-0.10", (0.0, 0.0, 0.98), -90, 5, 3.7, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.92), -90, 5, 4.1, 45, 0.05),
        ("m:kids-0.12", (0.15, 0.0, 0.98), -90, 5, 4.2, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.84), -90, 5, 4.4, 45, 0.05),
        (None, (0.0, 0.0, 0.79), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:no1-0.02", "clonk.wav", 0.06), ("m:no2-0.02", "clonk.wav", 0.06), ("m:no3-0.02", "clonk_big.wav", 0.05), ("b5+0.8", "boing.wav", 0.04), ("m:lunch+0.5", "boing.wav", 0.04), ("m:dream+0.2", "puff.wav", 0.05), ("b7+0.4", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

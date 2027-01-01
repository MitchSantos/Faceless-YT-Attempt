"""Little Lamb Stories EP123: the day the tables flew (John 2:13-17). Family-friendly: tables and coins tumble, nobody and no animal is hurt."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(temple=("crt",), out=())
WHO = ("jes", "m1", "m2", "pet", "jon", "boy", "pip")
MONEY = tuple(f"c{i}" for i in range(9))
THINGS = ("cowA", "cowB", "sh1", "sh2", "cage", "cageB", "tabA", "tabB", "stkA", "stkB", "whip", "beamL", "heartA", "flm", "bookA", "dv1", "dv2") + MONEY
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["flm"]["vis"] > 0.5:
        r = st.A["flm"]["root"]
        r.scale.z *= 1.0 + 0.10 * math.sin(11 * t) + 0.06 * math.sin(17.3 * t)


def temple(t, y=1.0):
    return thing(t, "crt", 0.0, y)


def jes(t, x, y, face, **ch):
    return who(t, "jes", x, y, face, **ch)


def shop(t, n, stack, x, y, s=0.86):
    return thing(t, n, x, y, 0.0, s) + thing(t, stack, x, y + 0.02, 0.0, 0.95, 0.44 * s)


def fly(t, x, y):
    """Coins that go up and come down all over the place."""
    k = []
    for i, n in enumerate(MONEY):
        a, far = -2.6 + 0.62 * i, 0.35 + 0.09 * ((i * 5) % 4)
        q = math.pi * math.ceil((4.5 + i) / math.pi)  # a whole number of half turns: the coin lands flat
        k += thing(t, n, x + 0.24 * math.cos(a), y - 0.06, 0.0, 1.0, 0.49 + 0.05 * (i % 3)) + [(f"{t}+0.02", n, dict(x=x + 0.6 * far * math.cos(a), y=y - 0.52, z=0.84 + 0.07 * (i % 3), ry=1.2 + 0.5 * i), 0.15), (f"{t}+0.18", n, dict(x=x + 0.9 * far * math.cos(a), y=y - 0.66, z=1.00 + 0.07 * (i % 3), ry=2.5 + i), 0.17), (f"{t}+0.36", n, dict(x=x + 1.25 * far * math.cos(a), y=y - 0.72 - 0.04 * (i % 4), z=0.022, ry=q, rx=PI / 2), 0.34)]
    return k


def flip(t, n, d=0.62):
    return [(t, n, dict(rx=1.7, z=0.72, y=-0.05), d * 0.5), (f"{t}+{d * 0.5:.2f}", n, dict(rx=PI, z=0.38, y=-0.22), d * 0.5), (f"{t}+{d + 0.02:.2f}", n, dict(z=0.44), 0.08), (f"{t}+{d + 0.12:.2f}", n, dict(z=0.38), 0.08)]


EP = dict(
    slug="tables", title="HE FLIPPED THE TABLES", ref="John 2",
    verse=["\u201cMake not my Father\u2019s house", "an house of merchandise.\u201d"],
    verse_ref="JOHN 2:16 (KJV)",
    vo=dict(
        text=("Do you know what made Jesus flip over the tables?\n"
              "He went to the temple. And the temple was the place where people came to talk to God.\n"
              "But when he walked in, it was a market! There were cows! And sheep! And doves! And money everywhere!\n"
              "Now close your eyes, and try to pray. Go ahead. Try it.\n"
              "So he made a whip out of rope. And he sent them all out. The sheep. The cows. Everybody.\n"
              "And he poured out the money. And he flipped over the tables!\n"
              "And he told the men with the doves, \"Take these out of here! Don't turn my Father's house into a store!\"\n"
              "And his friends remembered some old words from the Bible. \"I love your house so much, it burns in me like a fire.\"\n"
              "And then, it was quiet. And there was room again.\n"
              "What's too loud in your life, right now?"),
        beats=["Do you know what", "He went to the", "But when he walked", "Now close your eyes,", "So he made a", "And he poured out", "And he told the", "And his friends remembered", "And then, it was", "What's too loud in"],
        marks={"flip0": "flip over", "place": "And the temple was", "talk": "to talk to God", "market": "it was a market", "cows": "There were cows", "sheep": "And sheep", "doves": "And doves", "money": "And money", "close": "close your eyes", "go": "Go ahead", "try": "Try it", "rope": "out of rope", "sent": "And he sent", "s2": "The sheep. The", "c2": "The cows. Every", "eb": "Everybody.", "poured": "And he poured", "flip": "And he flipped", "men": "And he told", "take": "\"Take these", "dont": "Don't turn", "store": "into a store", "old": "some old words", "love": "\"I love your", "burns": "it burns", "quiet": "it was quiet", "room": "And there was room", "loud": "What's too loud"},
        hold=3.6),
    music=dict(sad="b2", resolve="b8"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    tags=[("m:cows+0.1", "m:doves-0.1", "cowA", "MOO!", 34, 30), ("m:sheep+0.1", "m:money-0.1", "sh1", "BAAA!", 30, 20), ("m:go-0.1", "m:try+1.6", "cowA", "MOO!", 34, 30), ("m:go+0.3", "m:try+1.6", "sh1", "BAAA!", 30, 20)],
    clip_ok=[(n, "*") for n in THINGS + ("crt",)],
    touch=[("pet", "jon"), ("jes", "boy")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jes=dict(preset="jesus", s=0.0), m1=dict(preset="man1", robe=(0.54, 0.38, 0.20), brows=True, s=0.0), m2=dict(preset="man2", robe=(0.40, 0.46, 0.40), brows=True, s=0.0), pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), jon=dict(preset="man4", robe=(0.36, 0.48, 0.44), beard=False, brows=True, s=0.0), boy=dict(preset="boy", robe=(0.28, 0.44, 0.62), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        crt=dict(kind="court", vis=0.0), cowA=dict(kind="ox", vis=0.0), cowB=dict(kind="ox", vis=0.0, args=dict(col=(0.34, 0.24, 0.18))), sh1=dict(kind="sheep", vis=0.0), sh2=dict(kind="sheep", vis=0.0), cage=dict(kind="dovecage", vis=0.0), cageB=dict(kind="dovecage", vis=0.0),
        tabA=dict(kind="plaintable", vis=0.0), tabB=dict(kind="plaintable", vis=0.0), stkA=dict(kind="coinstacks", vis=0.0), stkB=dict(kind="coinstacks", vis=0.0), whip=dict(kind="ropewhip", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.62, r1=0.26, power=46.0, a=0.10)),
        heartA=dict(kind="heart", vis=0.0), flm=dict(kind="tongue", vis=0.0, args=dict(power=2.0)), bookA=dict(kind="scroll", vis=0.0), dv1=dict(kind="dove", vis=0.0), dv2=dict(kind="dove", vis=0.0),
        **{n: dict(kind="coin", vis=0.0, args=dict(r=0.055)) for n in MONEY},
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # what made him flip over the tables?
        *place("0", "temple", "jes", "m1", things=("tabA", "stkA") + MONEY), *[("0", c, dict(z=-0.6), 0.04) for c in MONEY], *temple("0"), *jes("0", -0.10, 0.62, 0.0, arms=(-1.25, 0.12)), *who("0", "m1", 0.92, 0.75, -0.6, arms=(-1.5, 0.9), sad=0.4), *shop("0", "tabA", "stkA", 0.0, 0.10), ("m:flip0-0.15", "jes", dict(arms=(-2.0, 0.35), lean=0.10), 0.25), *flip("m:flip0-0.05", "tabA"), ("m:flip0+0.0", "stkA", dict(vis=0.0), 0.04), *fly("m:flip0-0.06", 0.0, 0.10), ("m:flip0+0.0", "m1", dict(x=1.05, arms=(-2.6, 0.5)), 0.3),
        # the place where people came to talk to God
        *place("b1-0.10", "temple", "jes"), *temple("b1-0.10"), *jes("b1-0.10", 0.0, -0.90, PI, walk=1.0), ("b1-0.05", "jes", dict(y=0.10), 2.2),
        *place("m:place-0.12", "temple", "boy", things=("beamL",)), *temple("m:place-0.12"), *who("m:place-0.12", "boy", 0.0, 0.0, 0.0, s=1.05, kneel=0.7, arms="pray", eyes=1.0), *thing("m:place-0.12", "beamL", 0.0, 0.55, 0.0, 1.0),
        # but it was a market!
        *place("b2-0.10", "temple", "jes", "m1", "m2", things=("cowB", "sh2", "tabB", "stkB", "cageB")), *temple("b2-0.10"), *jes("b2-0.10", 0.0, -0.45, PI), *who("b2-0.10", "m1", -0.80, 0.75, 0.3, arms=(-2.5, 0.4)), *who("b2-0.10", "m2", 0.86, 0.80, -0.3, arms=(-1.4, 0.7)), *shop("b2-0.10", "tabB", "stkB", 0.75, 0.42, 0.70), *thing("b2-0.10", "cowB", -0.05, 1.35, 0.25, 0.80), *thing("b2-0.10", "sh2", -0.85, 0.20, 0.5, 0.55), *thing("b2-0.10", "cageB", 0.10, 0.62, 0.0, 0.9), ("m:market-0.05", "jes", dict(arms=(-0.6, 0.9)), 0.25), *[(f"b2+{0.4 + 0.22 * i:.2f}", "m1", dict(armR=(-2.5 if i % 2 else -1.6, 0.4)), 0.2) for i in range(8)],
        *place("m:cows-0.12", "temple", things=("cowA",)), *temple("m:cows-0.12"), *thing("m:cows-0.12", "cowA", 0.05, 0.10, 0.15, 1.0), *hop("m:cows+0.0", "cowA", 1, 0.05, 0.14),
        *place("m:sheep-0.10", "temple", things=("sh1", "sh2")), *temple("m:sheep-0.10"), *thing("m:sheep-0.10", "sh1", -0.32, 0.0, 0.25, 0.85), *thing("m:sheep-0.10", "sh2", 0.42, 0.25, -0.25, 0.80), *hop("m:sheep+0.0", "sh1", 2, 0.07, 0.12),
        *place("m:doves-0.10", "temple", "m2", things=("cage", "cageB")), *temple("m:doves-0.10"), *who("m:doves-0.10", "m2", 0.0, 0.25, 0.0, arms=(-0.95, 0.05)), *held("m:doves-0.10", "cage", "m2.L", 0.18, -0.10, -0.24, 0.95), *thing("m:doves-0.10", "cageB", -0.55, 0.0, 0.2, 1.0),
        *place("m:money-0.10", "temple", "m1", things=("tabA", "stkA")), *temple("m:money-0.10"), *who("m:money-0.10", "m1", 0.0, 0.52, 0.0, joy=1.0, arms=(-1.0, 0.1), lean=0.10), *shop("m:money-0.10", "tabA", "stkA", 0.0, 0.05), ("m:money+0.3", "m1", dict(arms=(-0.9, -0.25)), 0.25), ("m:money+0.7", "m1", dict(arms=(-1.0, 0.2)), 0.25),
        # now try to pray
        *place("b3-0.10", "temple", "boy", things=("cowA", "sh1", "cageB")), *temple("b3-0.10"), *who("b3-0.10", "boy", 0.0, -0.15, 0.0, s=1.05, kneel=0.7, arms="pray"), *thing("b3-0.10", "cowA", -1.75, 0.35, 0.9, 0.95), *thing("b3-0.10", "sh1", 1.55, 0.20, -0.7, 0.80), *thing("b3-0.10", "cageB", 0.42, -0.55, -0.2, 0.75), ("m:close-0.1", "boy", dict(eyes=1.0, head=(0.18, 0, 0)), 0.3), ("m:close+0.6", "cowA", dict(x=-0.90), 0.9), ("m:close+0.9", "sh1", dict(x=0.80), 0.8), *hop("m:go-0.1", "cowA", 3, 0.06, 0.13), *hop("m:go+0.3", "sh1", 4, 0.08, 0.11), ("m:try-0.2", "boy", dict(eyes=0.0, sad=1.0, head=(0, 0, -0.4)), 0.12), ("m:try+0.5", "boy", dict(head=(0, 0, 0.4), arms=(-2.35, -0.20)), 0.3),
        # a whip out of rope
        *place("b4-0.10", "temple", "jes", things=("whip",)), *temple("b4-0.10"), *jes("b4-0.10", 0.0, 0.0, 0.0, armL=(-0.95, -0.15), armR=(-1.05, -0.10), head=(0.18, 0, 0)), *held("b4-0.10", "whip", "jes.R", 0.0, -0.02, 0.0, 1.1), *[(f"b4+{0.2 + 0.26 * i:.2f}", "jes", dict(armL=(-0.95 - 0.18 * (i % 2), -0.15 - 0.10 * (i % 2))), 0.24) for i in range(5)], ("m:rope+0.1", "jes", dict(armR=(-2.3, 0.2), armL="down", head=(0, 0, 0)), 0.35),
        *place("m:sent-0.12", "temple", "jes", "m1", things=("whip", "cowA", "cowB", "sh1", "sh2")), *temple("m:sent-0.12"), *jes("m:sent-0.12", -0.95, 0.75, PI2 - 0.35, armR=(-2.3, 0.2), armL=(-1.55, 0.2)), *held("m:sent-0.12", "whip", "jes.R", 0.0, -0.02, 0.0, 1.1), *[(f"m:sent+{0.1 + 0.32 * i:.2f}", "jes", dict(armR=(-2.6 if i % 2 else -1.6, 0.2)), 0.28) for i in range(9)],
        *thing("m:sent-0.12", "sh1", -0.15, 0.05, PI2, 0.62), *thing("m:sent-0.12", "sh2", -0.55, -0.20, PI2, 0.62), *thing("m:sent-0.12", "cowA", -1.70, 0.35, PI2, 0.78), *thing("m:sent-0.12", "cowB", -2.40, 0.10, PI2, 0.78), *who("m:sent-0.12", "m1", -2.6, -0.45, PI2, s=0.0),
        ("m:s2-0.5", "sh1", dict(x=2.0), 1.4), ("m:s2-0.35", "sh2", dict(x=2.0), 1.6), ("m:c2-0.6", "cowA", dict(x=2.3), 1.9), ("m:c2-0.1", "cowB", dict(x=2.4), 2.2), ("m:eb-0.25", "m1", dict(s=0.92), 0.04), ("m:eb-0.2", "m1", dict(x=1.7, arms=(-2.6, 0.5)), 1.5),
        # the money, and the tables
        *place("b5-0.10", "temple", "jes", "m1", things=("tabA", "stkA") + MONEY[:5]), *temple("b5-0.10"), *jes("b5-0.10", -0.10, 0.62, 0.0, arms=(-1.35, 0.10)), *who("b5-0.10", "m1", 0.92, 0.75, -0.6, arms=(-1.5, 0.9), sad=0.4), *thing("b5-0.10", "tabA", 0.0, 0.10, 0.0, 0.86), *thing("b5-0.10", "stkA", 0.33, 0.12, 0.0, 0.70, 0.38), *[k for i, n in enumerate(MONEY[:5]) for k in thing("b5-0.10", n, -0.28 + 0.09 * i, -0.02, 0.0, 1.0, 0.86 + 0.05 * i)], *[(f"m:poured+{0.0 + 0.09 * i:.2f}", n, dict(z=0.022, y=-0.34 - 0.05 * i, x=-0.55 + 0.26 * i, rx=PI / 2, ry=PI * (1 + i % 3)), 0.42) for i, n in enumerate(MONEY[:5])],
        *place("m:flip-0.12", "temple", "jes", "m1", things=("tabB", "stkB") + MONEY), *[("m:flip-0.12", c, dict(z=-0.6), 0.04) for c in MONEY], *temple("m:flip-0.12"), *jes("m:flip-0.12", -0.10, 0.62, 0.0, arms=(-1.25, 0.12)), *who("m:flip-0.12", "m1", 0.92, 0.75, -0.6, arms=(-1.5, 0.9), sad=0.4), *shop("m:flip-0.12", "tabB", "stkB", 0.0, 0.10), ("m:flip+0.2", "jes", dict(arms=(-2.0, 0.35), lean=0.10), 0.22), *flip("m:flip+0.32", "tabB"), ("m:flip+0.38", "stkB", dict(vis=0.0), 0.04), *fly("m:flip+0.31", 0.0, 0.10), ("m:flip+0.4", "m1", dict(x=1.05, arms=(-2.6, 0.5)), 0.3),
        # the men with the doves
        *place("b6-0.10", "temple", "jes", "m2", things=("cage",)), *temple("b6-0.10"), *jes("b6-0.10", -0.45, 0.0, PI2 - 0.45), *who("b6-0.10", "m2", 0.45, 0.05, -PI2 + 0.55, sad=0.6, arms=(-0.95, 0.05)), *held("b6-0.10", "cage", "m2.R", -0.16, -0.12, -0.02, 0.85), ("m:take-0.05", "jes", dict(armL=(-1.6, 0.6)), 0.3), ("m:take+1.0", "m2", dict(face=PI2 - 0.4, x=0.62), 0.6),
        *place("m:dont-0.12", "temple", "jes"), *temple("m:dont-0.12"), *jes("m:dont-0.12", 0.0, 0.0, 0.0, armR=(-1.75, 0.10)), *shake("m:dont+0.0", "jes", 4, 0.18, 0.16), ("m:store-0.3", "jes", dict(arms=(-1.2, 0.85)), 0.35),
        # some old words
        *place("b7-0.10", "temple", "pet", "jon", things=("bookA",)), *temple("b7-0.10"), *who("b7-0.10", "pet", -0.36, 0.0, 0.35, armR=(-1.0, -0.1)), *who("b7-0.10", "jon", 0.38, 0.05, -0.35, arms=(-1.05, -0.15)), *thing("b7-0.10", "bookA", 0.10, -0.42, PI - 0.25, 1.05, 0.66), ("m:old-0.1", "pet", dict(armL=(-1.95, -0.30)), 0.35), *nod("m:old+0.5", "jon", 3),
        *place("m:love-0.12", "temple", "jes", things=("heartA", "flm")), *temple("m:love-0.12"), *jes("m:love-0.12", 0.0, 0.10, 0.0, arms=(-0.9, 0.55)), *thing("m:love-0.12", "heartA", 0.0, -0.32, 0.0, 0.90, 0.58), *thing("m:love-0.12", "flm", 0.0, -0.43, 0.0, 0.0, 0.60), ("m:burns-0.05", "flm", dict(s=1.05), 0.35), *[(f"m:love+{0.5 + 0.40 * i:.2f}", "heartA", dict(s=1.02 if i % 2 == 0 else 0.90), 0.18) for i in range(7)],
        # quiet
        *place("b8-0.10", "temple", things=("beamL",)), *temple("b8-0.10"), *thing("b8-0.10", "beamL", 0.0, 0.45, 0.0, 1.0),
        *place("m:room-0.12", "temple", "boy", "jes", things=("beamL",)), *temple("m:room-0.12"), *who("m:room-0.12", "boy", 0.10, -0.10, 0.0, s=1.05, kneel=0.7, arms="pray", eyes=1.0, joy=0.4), *jes("m:room-0.12", -0.52, 0.30, 0.45, joy=0.4, head=(0.12, 0, 0)), *thing("m:room-0.12", "beamL", 0.10, 0.55, 0.0, 1.0),
        # what's too loud in your life?
        *place("b9-0.10", "temple", "pip", things=("cowA",)), *temple("b9-0.10"), *pip("b9-0.10", -0.34, -0.30, 0.05, s=0.72), *thing("b9-0.10", "cowA", 0.52, 0.40, -0.35, 0.85), *hop("b9+0.5", "cowA", 2, 0.05, 0.13), ("b9+0.9", "pip", dict(face=0.7), 0.25), ("b9+1.6", "pip", dict(face=0.0), 0.3), *nod("b9+2.0", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.96), -90, 6, 4.7, 45, 0.08),
        ("m:place-0.12", (0.0, 0.2, 1.10), -90, 5, 5.2, 45, 0.06),
        ("b2-0.10", (0.0, 0.1, 0.98), -90, 5, 4.4, 45, 0.08),
        ("m:cows-0.12", (0.0, 0.2, 0.98), -90, 7, 5.2, 45, 0.06),
        ("m:sheep-0.10", (0.0, 0.0, 0.86), -90, 5, 3.2, 45, 0.05),
        ("m:doves-0.10", (0.05, 0.0, 0.62), -90, 6, 3.4, 45, 0.05),
        ("m:money-0.10", (-0.05, 0.0, 0.86), -90, 6, 3.7, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 0.80), -90, 7, 3.5, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.72), -90, 5, 4.1, 45, 0.10),
        ("m:sent-0.12", (0.0, 0.0, 0.94), -90, 4, 3.5, 45, 0.06),
        ("b5-0.10", (0.0, 0.1, 0.92), -90, 7, 5.6, 45, 0.05),
        ("m:flip-0.12", (0.0, 0.0, 0.86), -90, 7, 4.7, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.92), -90, 6, 4.7, 45, 0.05),
        ("m:dont-0.12", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 0.98), -90, 4, 3.4, 45, 0.06),
        ("m:love-0.12", (0.0, 0.0, 0.90), -90, 6, 3.8, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.98), -90, 4, 3.3, 45, 0.08),
        ("m:room-0.12", (0.0, 0.3, 1.16), -90, 5, 5.4, 45, 0.05),
        ("b9-0.10", (-0.15, 0.0, 0.86), -90, 6, 4.1, 45, 0.06),
        (None, (0.05, 0.0, 0.66), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:flip0+0.2", "clonk_big.wav", 0.07), ("m:flip0+0.35", "clink.wav", 0.07), ("b2+0.1", "crowd_shout.wav", 0.05), ("m:go+0.0", "crowd_shout.wav", 0.06), ("m:sent+0.2", "stomp.wav", 0.05), ("m:poured+0.3", "clink.wav", 0.08), ("m:poured+0.55", "clink.wav", 0.06), ("m:flip+0.55", "clonk_big.wav", 0.08), ("m:flip+0.75", "clink.wav", 0.08), ("m:room+0.0", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

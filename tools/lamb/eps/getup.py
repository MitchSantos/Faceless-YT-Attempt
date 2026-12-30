"""Little Lamb Stories EP78: Jairus' daughter (Mark 5:21-43; Luke 8:40-56). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(street=("h1", "h2"), room=("loft", "lamp", "bed"), door=("h3",), out=())
WHO = ("jesus", "dad", "mom", "kid", "peter", "john", "w1", "w2", "m1", "m2", "m3", "pip")
THINGS = ("snk", "bitA", "gleam", "aura", "roomL", "pill", "guests", "blk", "blkF")
place = places(SETS, WHO, THINGS)
DAD = 0.94


def street(t, y=2.0):
    return thing(t, "h1", -1.10, y, 0.20, 1.35) + thing(t, "h2", 1.25, y + 0.3, -0.25, 1.35)


def room(t, k=0.6, bed=True):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "lamp", 1.24, 1.10, 0.0, 1.0, 0.95) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04)] + (thing(t, "bed", 0.0, -0.05, 0.0, 1.0) + thing(t, "pill", -0.49, -0.05, 0.0, 1.0, 0.27) if bed else [(t, "bed", dict(vis=0.0), 0.04), (t, "pill", dict(vis=0.0), 0.04)])


def asleep(t, **ch):
    """Her head on the pillow (image left), her feet on the right."""
    return who(t, "kid", 0.40, -0.05, PI2, s=0.78, lie=1.0, z=0.325, **{**dict(eyes=1.0), **ch}) + thing(t, "blk", 0.13, -0.05, 0.0, 1.0, 0.255)


def cry(t, n, k=6, d=0.16):
    return [(t, n, dict(arms=(-2.25, -0.40), head=(0.30, 0, 0), sad=1.0), 0.04)] + [(f"{t}+{0.06 + d * i:.2f}", n, dict(lean=-0.10 if i % 2 == 0 else -0.02), d - 0.02) for i in range(k)]


EP = dict(
    slug="getup", title="THEY LAUGHED AT HIM", ref="Mark 5",
    verse=["\u201cDamsel, I say unto thee,", "arise.\u201d"],
    verse_ref="MARK 5:41 (KJV)",
    vo=dict(
        text=("Everybody was crying. And Jesus said, \"She's only sleeping.\" And they laughed at him.\n"
              "Her dad was Jairus. He was an important man. And he got down on his knees, in front of everybody. \"Please. My little girl is dying. Come!\"\n"
              "So Jesus went with him. But the street was so full. And it took so long.\n"
              "And then somebody came from the house. \"Don't bother the teacher anymore. It's too late.\"\n"
              "And Jesus looked at her dad. \"Don't be afraid,\" he said. \"Just believe.\"\n"
              "At the house, he sent the crowd outside. Only her mom and dad came in, and three of his friends. And he took the girl by the hand. \"Little girl... get up.\"\n"
              "And she got up! She was twelve. And she walked all around the room!\n"
              "And do you know what he said next? \"Give her something to eat.\"\n"
              "He had just raised her from the dead. And the next thing on his mind... was a snack.\n"
              "What did people tell you... you were too late for?"),
        beats=["Everybody was crying. And", "Her dad was Jairus.", "So Jesus went with", "And then somebody came", "And Jesus looked at", "At the house, he", "And she got up!", "And do you know", "He had just raised", "What did people tell"],
        marks={"said": "And Jesus said", "laughed": "And they laughed", "knees": "And he got down", "please": "Please", "come": "Come!", "full": "But the street", "long": "And it took", "dont": "Don't bother", "late": "It's too late", "afraid": "Don't be afraid", "believe": "Just believe", "only": "Only her mom", "three": "and three of", "hand": "And he took the girl", "little": "Little girl", "getup": "get up.", "twelve": "She was twelve", "walked": "And she walked", "give": "Give her", "eat": "something to eat", "next": "And the next", "snack": "was a snack", "too": "you were too late"},
        hold=3.6),
    music=dict(sad="b1", resolve="b6"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=None,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("m:only-0.12", "dusk", 0.04), ("b6+0.1", "firstlight", 0.5), ("b7-0.10", "story", 0.04)],
    labels=[("m:twelve-0.05", "m:walked-0.12", "12 YEARS OLD"), ("m:snack+0.0", "b9-0.15", "A SNACK")],
    clip_ok=[(n, "*") for n in THINGS + ("loft", "lamp", "bed", "h1", "h2", "h3")], touch=[("jesus", "kid"), ("jesus", "dad"), ("mom", "kid"), ("dad", "kid"), ("mom", "dad")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), dad=dict(preset="man1", robe=(0.36, 0.30, 0.56), cloth=(0.94, 0.88, 0.74), sash=(0.86, 0.66, 0.28), brows=True, s=0.0), mom=dict(preset="woman1", robe=(0.66, 0.34, 0.36), cloth=(0.94, 0.86, 0.80), s=0.0), kid=dict(preset="girl", robe=(0.96, 0.80, 0.52), s=0.0),
        peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), john=dict(preset="man4", robe=(0.36, 0.50, 0.40), brows=True, s=0.0), w1=dict(preset="woman2", robe=(0.38, 0.40, 0.50), cloth=(0.70, 0.68, 0.72), s=0.0), w2=dict(preset="woman3", robe=(0.52, 0.42, 0.36), cloth=(0.80, 0.72, 0.62), s=0.0),
        m1=dict(preset="man2", robe=(0.56, 0.50, 0.34), brows=True, s=0.0), m2=dict(preset="man4", robe=(0.66, 0.36, 0.22), brows=True, s=0.0), m3=dict(preset="man3", robe=(0.30, 0.46, 0.50), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), h3=dict(kind="house", vis=0.0), loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), bed=dict(kind="lowbed", vis=0.0), pill=dict(kind="pillow", vis=0.0), blk=dict(kind="blanket", vis=0.0, args=dict(L=0.66, w=0.30, h=0.352, col=(0.36, 0.50, 0.56))), blkF=dict(kind="blanket", vis=0.0, args=dict(L=0.42, w=0.24, flat=True, col=(0.36, 0.50, 0.56))), snk=dict(kind="snack", vis=0.0), bitA=dict(kind="loaf", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), aura=dict(kind="glow", vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.5)), roomL=dict(kind="glow", x=-0.60, y=-1.2, z=1.55, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # everybody was crying
        *place("0", "door", "w1", "w2", "m1", "jesus"), *thing("0", "h3", 0.10, 1.55, 0.0, 1.5), *who("0", "w1", -0.74, -0.15, 0.35), *who("0", "m1", 0.0, 0.10, 0.0), *who("0", "w2", 0.74, -0.15, -0.35), *cry("0.05", "w1", 12), *cry("0.10", "m1", 12), *cry("0.15", "w2", 12), ("0", "jesus", dict(s=0.0), 0.04),
        *place("m:said-0.12", "door", "jesus", "w1", "w2"), *thing("m:said-0.12", "h3", 0.10, 1.55, 0.0, 1.5), *who("m:said-0.12", "jesus", 0.0, 0.05, 0.10, armR=(-1.2, 0.25)), *who("m:said-0.12", "w1", -0.80, -0.35, PI2 - 0.30, sad=1.0, arms=(-1.2, -0.3)), *who("m:said-0.12", "w2", 0.80, -0.35, -PI2 + 0.30, sad=1.0, arms=(-1.2, -0.3)), ("m:laughed-0.1", "w1", dict(sad=0.0, joy=1.0, lean=0.16, arms=(-0.75, -0.25), head=(-0.3, 0, 0)), 0.2), ("m:laughed-0.05", "w2", dict(sad=0.0, joy=1.0, lean=0.16, arms=(-0.75, -0.25), head=(-0.3, 0, 0)), 0.2), *hop("m:laughed+0.1", "w1", 6, 0.05, 0.13), *hop("m:laughed+0.15", "w2", 6, 0.05, 0.13), ("m:laughed+0.4", "jesus", dict(armR=(-0.4, 0.2), head=(0.1, 0, 0)), 0.4),
        # Jairus, on his knees
        *place("b1-0.10", "street", "dad", "m1", "w1"), *street("b1-0.10"), *who("b1-0.10", "dad", 0.0, -0.15, 0.0, s=DAD, armR=(-0.7, 0.35)), *who("b1-0.10", "m1", -0.86, 0.35, PI2 - 0.55), *who("b1-0.10", "w1", 0.86, 0.35, -PI2 + 0.55), *nod("b1+1.0", "m1", 4), *nod("b1+1.2", "w1", 4), ("b1+1.8", "dad", dict(head=(0, 0, 0.4)), 0.4),
        *place("m:knees-0.12", "street", "dad", "jesus", "m1", "w1", "m3"), *street("m:knees-0.12"), *who("m:knees-0.12", "jesus", -0.46, -0.05, PI2 - 0.45), *who("m:knees-0.12", "dad", 0.46, -0.20, -PI2 + 0.45, s=DAD, sad=0.8), *who("m:knees-0.12", "m1", -1.00, 0.85, 0.35), *who("m:knees-0.12", "m3", 0.05, 0.95, 0.0), *who("m:knees-0.12", "w1", 1.02, 0.85, -0.35), ("m:knees+0.15", "dad", dict(kneel=0.85, sad=1.0), 0.6), ("m:knees+0.5", "m1", dict(head=(0.2, 0, 0.3), arms=(-2.0, -0.35)), 0.3), ("m:knees+0.6", "w1", dict(head=(0.2, 0, -0.3), arms=(-2.0, -0.35)), 0.3), ("m:knees+0.7", "m3", dict(head=(0.25, 0, 0)), 0.3), ("m:please-0.1", "dad", dict(arms=(-1.75, -0.32), head=(-0.30, 0, 0)), 0.3), *[(f"m:please+{0.3 + 0.22 * i:.2f}", "dad", dict(lean=-0.08 if i % 2 == 0 else 0.0), 0.2) for i in range(12)], ("m:come-0.1", "dad", dict(arms=(-1.6, 0.30)), 0.25), ("m:come+0.2", "jesus", dict(armL=(-1.2, 0.05), head=(0.2, 0, 0)), 0.4),
        # the street was so full
        *place("b2-0.10", "street", "jesus", "dad", "m1", "w2", "m3", "w1", things=("guests",)), *street("b2-0.10", 2.6), *thing("b2-0.10", "guests", 0.0, 0.70), *who("b2-0.10", "jesus", -0.34, 0.05, 0.30), *who("b2-0.10", "dad", 0.30, -0.08, PI2 - 0.5, s=DAD, armR=(-1.0, 0.45), sad=0.7), *who("b2-0.10", "m1", -0.98, -0.30, PI2 - 0.4), *who("b2-0.10", "w2", 0.95, -0.35, -PI2 + 0.4), *who("b2-0.10", "m3", -0.62, -0.88, PI - 0.5), *who("b2-0.10", "w1", 0.62, -0.95, PI + 0.5), *[(f"b2+{0.3 * i:.2f}", n, dict(x=x + (0.05 if (i + q) % 2 else -0.05)), 0.28) for q, (n, x) in enumerate((("jesus", -0.34), ("dad", 0.30), ("m1", -0.98), ("w2", 0.95), ("m3", -0.62), ("w1", 0.62))) for i in range(19)], ("m:full+0.2", "dad", dict(armL=(-2.4, 0.35)), 0.3), *[(f"m:full+{0.5 + 0.18 * i:.2f}", "dad", dict(armL=(-2.4 if i % 2 else -2.1, 0.35)), 0.16) for i in range(8)], ("m:long+0.1", "dad", dict(armL=(-2.2, -0.40), head=(0.2, 0, 0), sad=1.0), 0.35),
        # it's too late
        *place("b3-0.10", "street", "dad", "jesus", "m2"), *street("b3-0.10"), *who("b3-0.10", "jesus", -0.88, 0.10, PI2 - 0.4), *who("b3-0.10", "dad", -0.18, -0.15, PI2 - 0.35, s=DAD, sad=0.5), *who("b3-0.10", "m2", 1.45, -0.20, -PI2 + 0.3, sad=0.6), *run("b3+0.0", "m2", 1.45, -0.20, 0.62, -0.20, 0.9), ("m:dont-0.1", "m2", dict(face=-PI2 + 0.35, armR=(-1.1, 0.25), lean=0.0), 0.3), *shake("m:dont+0.5", "m2", 5, 0.22, 0.18), ("m:late-0.1", "m2", dict(head=(0.35, 0, 0), armR=(-0.3, 0.1), sad=1.0), 0.4), ("m:late+0.2", "dad", dict(head=(0.40, 0, 0), sad=1.0, arms=(-2.25, -0.40)), 0.45), ("m:late+0.5", "dad", dict(kneel=0.35), 0.6),
        # don't be afraid
        *place("b4-0.10", "street", "dad", "jesus"), *street("b4-0.10"), *who("b4-0.10", "jesus", -0.40, 0.0, PI2 - 0.65), *who("b4-0.10", "dad", 0.40, -0.10, -PI2 + 0.60, s=DAD, sad=1.0, head=(0.35, 0, 0)), ("b4+0.5", "jesus", dict(armL=(-1.42, 0.02)), 0.5), ("m:afraid+0.1", "dad", dict(head=(-0.05, 0, 0), sad=0.6), 0.5), ("m:believe-0.1", "jesus", dict(joy=0.6), 0.4), *nod("m:believe+0.4", "dad", 4), ("m:believe+0.5", "dad", dict(sad=0.1), 0.6),
        # he sent the crowd outside
        *place("b5-0.10", "door", "jesus", "w1", "w2", "m1"), *thing("b5-0.10", "h3", 0.10, 1.55, 0.0, 1.5), *who("b5-0.10", "jesus", 0.10, 0.62, 0.25, armL=(-1.55, 0.25)), *who("b5-0.10", "w1", -0.45, -0.26, PI2 - 0.4, arms=(-0.5, 0.2)), *who("b5-0.10", "m1", 0.35, -0.50, PI2 - 0.4), *who("b5-0.10", "w2", -1.15, -0.45, PI2 - 0.4), *[k for i, (n, x) in enumerate((("w1", -0.45), ("m1", 0.35), ("w2", -1.15))) for k in [("b5+0.1", n, dict(x=x + 1.55), 3.2)] + [(f"b5+{0.1 + 0.26 * j + 0.05 * i:.2f}", n, dict(z=0.05 if j % 2 == 0 else 0.0), 0.24) for j in range(10)]],
        *place("m:only-0.12", "room", "kid", "mom", "dad", "jesus", things=("roomL", "pill", "blk")), *room("m:only-0.12", 0.45), *asleep("m:only-0.12"), *who("m:only-0.12", "jesus", 0.30, 0.60, -0.10), *who("m:only-0.12", "mom", -0.90, 0.48, 0.55, sad=1.0, arms=(-1.6, -0.35)), *who("m:only-0.12", "dad", -0.32, 0.75, 0.15, s=DAD, sad=0.8, head=(0.2, 0, 0)), *who("m:three-0.15", "peter", 1.55, 0.35, -PI2 + 0.3), *who("m:three-0.15", "john", 2.05, 0.95, -PI2 + 0.3), ("m:three-0.05", "peter", dict(x=1.02, y=0.28), 0.9), ("m:three+0.05", "john", dict(x=0.93), 1.1),
        *place("m:hand-0.12", "room", "kid", "jesus", things=("roomL", "pill", "aura", "blk")), *room("m:hand-0.12", 0.5), *asleep("m:hand-0.12", armR=(-0.5, 0.2)), *who("m:hand-0.12", "jesus", 0.40, 0.44, -1.0, kneel=0.18, arms=(-0.5, 0.1), head=(0.3, 0, 0)), *thing("m:hand-0.12", "aura", 0.1, -0.5, 0.0, 1.0, 1.7, lit=0.25), ("m:hand+0.2", "jesus", dict(lean=-0.24, armR=(-1.00, -0.10), armL=(-0.8, 0.1)), 0.7), ("m:hand+0.6", "kid", dict(armR=(-1.10, 0.05)), 0.5), ("m:little-0.2", "aura", dict(lit=0.7), 1.0), ("m:getup+0.0", "kid", dict(eyes=0.0), 0.12), ("m:getup+0.3", "kid", dict(head=(0.25, 0, 0)), 0.3),
        # and she got up!
        *place("b6-0.10", "room", "kid", "jesus", "mom", "dad", things=("roomL", "pill", "gleam", "blkF", "blk")), *room("b6-0.10", 0.7), *asleep("b6-0.10", eyes=0.0), ("b6-0.10", "blk", dict(vis=0.0), 0.04), *thing("b6-0.10", "blkF", 0.48, -0.05, 0.0, 1.0, 0.255), *who("b6-0.10", "jesus", 0.42, 0.62, -0.15, joy=0.8), *who("b6-0.10", "mom", -1.08, 0.40, 0.65, sad=0.5, arms=(-1.6, -0.35)), *who("b6-0.10", "dad", -0.35, 0.72, 0.15, s=DAD, sad=0.4), *thing("b6-0.10", "gleam", 0.0, 0.0, 0.0, 1.2, 1.2, lit=0.4), ("b6-0.04", "kid", dict(lie=0.0, x=0.02, y=-0.10, face=0.0, z=0.29), 0.45), ("b6+0.35", "kid", dict(arms=(-2.5, 0.45), joy=1.0), 0.25), *hop("b6+0.55", "kid", 4, 0.10, 0.13, 0.29), ("b6+0.4", "mom", dict(sad=0.0, joy=1.0, arms=(-2.4, 0.35)), 0.25), ("b6+0.45", "dad", dict(sad=0.0, joy=1.0, arms=(-2.4, 0.35)), 0.25), *hop("b6+0.7", "mom", 3, 0.07, 0.13), *hop("b6+0.75", "dad", 3, 0.07, 0.13),
        *place("m:walked-0.12", "room", "kid", "mom", "dad", things=("roomL",)), *room("m:walked-0.12", 0.75, bed=False), *who("m:walked-0.12", "mom", -0.78, 0.75, 0.3, joy=1.0, arms=(-1.6, -0.30)), *who("m:walked-0.12", "dad", 0.78, 0.75, -0.3, s=DAD, joy=1.0, arms=(-1.6, -0.30)), *who("m:walked-0.12", "kid", -0.55, -0.45, PI2, s=0.78, joy=1.0, arms=(-0.6, 0.6)), ("m:walked-0.05", "kid", dict(x=0.55), 1.1), ("m:walked+1.05", "kid", dict(face=PI, y=0.10), 0.35), ("m:walked+1.4", "kid", dict(face=PI + PI2, x=-0.50), 1.0), ("m:walked+2.4", "kid", dict(face=2 * PI, y=-0.40), 0.35), *[(f"m:walked+{0.22 * j:.2f}", "kid", dict(z=0.06 if j % 2 == 0 else 0.0), 0.2) for j in range(13)], ("m:walked+0.3", "mom", dict(head=(0.15, 0, 0.6)), 0.5), ("m:walked+0.3", "dad", dict(head=(0.15, 0, 0.1)), 0.5), ("m:walked+1.6", "mom", dict(head=(0.15, 0, 0.0)), 0.7), ("m:walked+1.6", "dad", dict(head=(0.15, 0, -0.6)), 0.7),
        # give her something to eat
        *place("b7-0.10", "room", "jesus", "mom", "dad", things=("roomL",)), *room("b7-0.10", 0.75, bed=False), *who("b7-0.10", "jesus", 0.0, -0.10, 0.0, joy=0.6), *who("b7-0.10", "mom", -0.78, -0.15, PI2 - 0.35, joy=0.8), *who("b7-0.10", "dad", 0.80, -0.15, -PI2 + 0.35, s=DAD, joy=0.8), ("m:give-0.6", "jesus", dict(armR=(-2.2, 0.20), head=(-0.05, 0.1, 0)), 0.3), ("m:give+0.0", "jesus", dict(armR=(-1.3, 0.35), joy=1.0), 0.3), ("m:eat+0.1", "mom", dict(arms=(-1.9, -0.32)), 0.25), ("m:eat+0.6", "mom", dict(face=PI2 + 0.8, arms=(-0.5, 0.2)), 0.3),
        *place("b8-0.10", "room", "kid", "jesus", things=("roomL", "pill", "blkF")), *room("b8-0.10", 0.75), *thing("b8-0.10", "blkF", 0.48, -0.05, 0.0, 1.0, 0.255), *who("b8-0.10", "kid", -0.10, -0.12, 0.10, s=0.78, kneel=0.62, z=0.20, joy=0.6), *who("b8-0.10", "jesus", 0.66, 0.30, -0.65, kneel=0.45, joy=0.7), ("m:next+0.2", "jesus", dict(head=(0.1, 0, -0.2)), 0.4), ("m:next+0.6", "kid", dict(head=(0.0, 0, 0.5)), 0.35),
        *place("m:snack-0.55", "room", "kid", "mom", "jesus", things=("roomL", "snk", "pill", "blkF")), *room("m:snack-0.55", 0.8), *thing("m:snack-0.55", "blkF", 0.48, -0.05, 0.0, 1.0, 0.255), *who("m:snack-0.55", "kid", 0.0, -0.12, 0.0, s=0.80, kneel=0.62, z=0.20, joy=0.6, arms=(-1.25, 0.10), head=(0.1, 0, -0.5)), *who("m:snack-0.55", "mom", -0.66, -0.68, PI2 + 0.35, joy=1.0, arms=(-1.25, -0.04), lean=0.0), *who("m:snack-0.55", "jesus", 0.60, 0.52, -0.75, joy=1.0),
        # mom hands her the tray: it lies in mom's hands, then in the girl's
        *thing("m:snack-0.55", "snk", -0.325, -0.558, 0.35 - PI2, 0.95, 0.637), ("m:snack-0.32", "snk", dict(x=0.0, y=-0.445, z=0.380, rz=0.0), 0.28), *held("m:snack-0.03", "snk", "kid.L", 0.191, -0.03, -0.012, 0.95), ("m:snack+0.02", "kid", dict(joy=1.0, head=(0.25, 0, 0)), 0.2), ("m:snack+0.05", "mom", dict(arms=(-0.5, 0.05)), 0.35), ("m:snack+0.35", "kid", dict(arms=(-1.50, 0.10), head=(-0.05, 0, 0)), 0.2), *hop("m:snack+0.35", "kid", 3, 0.05, 0.13, 0.20),
        # what were you too late for?
        *place("b9-0.10", "room", "pip", things=("roomL", "snk", "pill")), *room("b9-0.10", 0.8, bed=False), *thing("b9-0.10", "snk", 0.52, -0.40, 0.0, 1.05, 0.03), *pip("b9-0.10", -0.12, -0.35, PI2 - 0.4, s=0.72, look=0.5), ("m:too-0.6", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:too+0.4", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:said-0.12", (0.0, 0.0, 0.82), -90, 5, 5.0, 45, 0.08),
        ("b1-0.10", (0.0, -0.1, 0.84), -90, 5, 4.8, 45, 0.08),
        ("m:knees-0.12", (0.0, 0.0, 0.84), -90, 5, 4.4, 45, 0.10),
        ("m:please-0.12", (0.0, 0.1, 0.78), -90, 7, 5.2, 45, 0.08),
        ("b2-0.10", (0.05, -0.1, 0.72), -90, 6, 3.8, 45, 0.10),
        ("b3-0.10", (0.0, 0.1, 0.74), -90, 14, 5.6, 45, 0.08),
        ("b4-0.10", (0.0, 0.0, 0.80), -90, 5, 5.0, 45, 0.08),
        ("b5-0.10", (0.0, -0.1, 0.88), -90, 4, 3.5, 45, 0.10),
        ("m:only-0.12", (0.05, 0.1, 0.80), -90, 6, 5.2, 45, 0.06),
        ("m:hand-0.12", (0.05, 0.1, 0.70), -90, 11, 5.2, 45, 0.10),
        ("b6-0.10", (-0.02, 0.0, 0.62), -90, 11, 3.9, 45, 0.16),
        ("m:walked-0.12", (-0.10, 0.2, 0.84), -90, 7, 5.2, 45, 0.08),
        ("b7-0.10", (0.0, 0.0, 0.72), -90, 9, 5.0, 45, 0.06),
        ("b8-0.10", (0.0, -0.1, 0.84), -90, 5, 4.6, 45, 0.10),
        ("m:snack-0.55", (0.22, 0.0, 0.70), -90, 8, 4.2, 45, 0.10),
        ("b9-0.10", (-0.08, -0.1, 0.72), -90, 9, 5.0, 45, 0.10),
        (None, (0.08, -0.3, 0.48), -90, 10, 3.8, 45, 0.08),
    ],
    sfx=[("m:laughed-0.05", "crowd_shout.wav", 0.07), ("m:knees+0.65", "puff.wav", 0.05), ("b2+0.0", "crowd_walk.wav", 0.08), ("m:full+0.0", "crowd_shout.wav", 0.04), ("b5+0.2", "crowd_walk.wav", 0.05), ("m:getup+0.0", "sparkle.wav", 0.08), ("b6+0.3", "sparkle.wav", 0.10), ("m:give-0.55", "boing.wav", 0.05), ("m:snack-0.05", "power-up.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

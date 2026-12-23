"""Little Lamb Stories EP51: the woman and her lost coin (Luke 15:8-10). Family-friendly.
The coin can be seen in the picture long before she sees it: it leans against the tall jar on the right."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
HOME = ("house", "floor", "bed", "j1", "j2", "j3", "stool")
SETS = dict(home=HOME, table=("bench", "house", "floor"), out=())
WHO = ("mom", "f1", "f2", "f3", "jesus", "l1", "l2", "pip")
NINE = tuple(f"n{i}" for i in range(1, 10))
THINGS = ("coin", "lamp", "flame", "lampg", "besom", "pillow", "blanket", "fbasket", "dust", "gleam", "burst", "hbed", "gate") + NINE
place = places(SETS, WHO, THINGS)
HY = 0.70                                    # the middle of the house; its open front is at y = -0.4
CX, CY = 0.50, -0.42                         # the coin's hiding place
R = 0.052                                    # its radius times its size


def home(t, lit=0.30):
    """The room; the coin leans against the tall jar all the time."""
    return (thing(t, "house", 0.0, HY, 0.0, 1.0, 0.0, lit=lit) + thing(t, "bed", -0.92, 0.85, 0.0, 1.0) + thing(t, "j1", 0.72, -0.22, 0.0, 1.0) + thing(t, "j2", 1.10, 0.02, 0.4, 1.0) + thing(t, "j3", 0.98, 0.48, 0.0, 1.0)
            + thing(t, "stool", 0.30, 0.95, 0.0, 1.0) + lost(t))


def lost(t, x=CX, y=CY):
    return thing(t, "coin", x, y, 0.35, 1.0, 0.075, rx=-0.32)


def tries(t, far, dt):
    """The coin stands up, rolls off a little, and rolls back against the jar."""
    c, s = math.cos(0.35), math.sin(0.35)
    a = far / 0.079
    return [(t, "coin", dict(rx=0.0, z=0.079), 0.16), (f"{t}+0.18", "coin", dict(x=CX - far * c, y=CY - far * s, ry=-a), dt), (f"{t}+{0.24 + dt:.2f}", "coin", dict(x=CX, y=CY, ry=0.0), dt * 1.2),
            (f"{t}+{0.26 + 2.2 * dt:.2f}", "coin", dict(rx=-0.32, z=0.075), 0.12)]


def lamp(t, who_, side="R", power=1.0, dx=0.0, dy=-0.03):
    """The burning lamp on her palm."""
    h = f"{who_}.{side}"
    return thing(t, "lamp", dx, dy, 0.0, 1.0, 0.045, hold=h) + thing(t, "flame", dx, dy - 0.085, 0.0, 1.0, 0.075, hold=h, lit=power) + thing(t, "lampg", dx, dy - 0.05, 0.0, 1.0, 0.16, hold=h, lit=power)


def nine(t, x0=-0.44, y=-0.46, z=0.44, gap=0.11):
    return [k for i, n in enumerate(NINE) for k in thing(t, n, x0 + gap * i, y, 0.0, 0.66, z + 0.052, rx=-0.05)]


EP = dict(
    slug="coin", title="ONE LOST COIN", ref="Luke 15",
    verse=["\u201c\u2026there is joy in the presence", "of the angels of God over", "one sinner that repenteth.\u201d"],
    verse_ref="LUKE 15:10 (KJV)",
    vo=dict(
        text=("She had ten coins. She lost one. And she turned the whole house upside down.\n"
              "She lit a lamp. She swept the floor. She looked under the bed. Behind the jars.\n"
              "It was only one coin! She still had nine!\n"
              "But she would not stop... until she found it.\n"
              "And there it was!\n"
              "She called all her friends and her neighbors. \"Come celebrate with me! I found my coin!\"\n"
              "And Jesus said, \"That is how the angels celebrate in heaven... every time one lost person comes home.\"\n"
              "That coin couldn't find its own way back. It just lay there in the dark... while somebody was looking for it.\n"
              "So if you feel lost today... guess who is holding the lamp?"),
        beats=["She had ten", "She lit", "It was only", "But she would", "And there", "She called", "And Jesus", "That coin", "So if you"],
        marks={"lost": "She lost one", "turned": "she turned", "upside": "upside", "swept": "She swept", "bed": "under the bed", "behind": "Behind", "still": "She still", "nine": "nine", "stop": "not stop", "until": "until", "found": "she found it", "was": "it was!", "called": "called", "come": "Come celebrate", "ifound": "I found", "angels": "the angels", "one": "one lost", "home": "comes home", "way": "own way", "dark": "the dark", "looking": "looking for", "today": "lost today", "guess": "guess", "lamp": "the lamp?"},
        hold=3.8),
    music=dict(sad="m:lost", resolve="b4"),
    endcard_at="b8-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:lost+0.10", "dusk", 1.0), ("b1-0.10", "night", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "night", 0.04), ("b5-0.10", "story", 0.04), ("b7-0.10", "night", 0.04), ("b8-0.10", "night", 0.04), ("m:guess-0.10", "firstlight", 1.6)],
    labels=[("m:swept-0.10", "m:bed-0.45", "DO YOU SEE IT?"), ("m:nine-0.25", "b3-0.15", "9 OF 10")],
    clip_ok=[(n, "*") for n in THINGS + ("bench", "house", "j1", "j2", "j3", "stool", "bed")],
    set=dict(road=False, hills=8, stones=6, trees=[(-3.6, 2.6, 0.9), (3.6, 2.7, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -2.8, 2.4)]),
    cast=dict(
        mom=dict(preset="woman3", robe=(0.30, 0.44, 0.56), cloth=(0.93, 0.84, 0.66), brows=True, s=0.0), f1=dict(preset="woman1", brows=True, s=0.0), f2=dict(preset="woman2", s=0.0), f3=dict(preset="man2", beard=True, s=0.0),
        jesus=dict(preset="jesus", s=0.0), l1=dict(preset="woman3", robe=(0.60, 0.34, 0.28), s=0.0), l2=dict(preset="man4", robe=(0.42, 0.46, 0.34), s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        house=dict(kind="openhouse", x=0.0, y=HY, vis=0.0, args=dict(w=3.7, d=2.2, h=1.86, hole=False)), bed=dict(kind="lowbed", vis=0.0), j1=dict(kind="vessel", vis=0.0, args=dict(shape="tall", h=0.62)), j2=dict(kind="vessel", vis=0.0, args=dict(shape="round", h=0.42, col=(0.60, 0.50, 0.40))), j3=dict(kind="jar", vis=0.0), stool=dict(kind="stool", vis=0.0),
        bench=dict(kind="plaintable", x=0.0, y=-0.38, vis=0.0), floor=dict(kind="floorslab", x=0.0, y=-1.75, vis=0.0), hbed=dict(kind="lowbed", vis=0.0, args=dict(h=0.62)), gate=dict(kind="heavengate", vis=0.0),
        coin=dict(kind="stater", vis=0.0, args=dict(r=0.072)), **{n: dict(kind="stater", vis=0.0, args=dict(r=0.072)) for n in NINE},
        lamp=dict(kind="oillamp", vis=0.0), flame=dict(kind="flame", vis=0.0), lampg=dict(kind="glow", vis=0.0, args=dict(power=11.0, r=0.01, count=0, size=0.22)), besom=dict(kind="besom", vis=0.0),
        pillow=dict(kind="pillow", vis=0.0), blanket=dict(kind="blanket", vis=0.0, args=dict(flat=True)), fbasket=dict(kind="openbasket", vis=0.0), dust=dict(kind="dustswirl", vis=0.0, args=dict(r=0.18, h=0.34, count=70)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.20, count=26, size=0.16)), burst=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=1.1, count=110, size=0.6)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=12.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # ten coins, and one gets away
        *place("0", "table", "mom", things=NINE + ("coin",)), *thing("0", "house", 0.0, HY, 0.0, 1.0, 0.0, lit=0.9), *nine("0", x0=-0.495), *thing("0", "coin", -0.495 + 0.11 * 9, -0.46, 0.0, 0.66, 0.492, rx=-0.05), *who("0", "mom", 0.0, 0.10, 0.0, joy=1.0, arms=(-0.9, 0.15), head=(0.22, 0, -0.25)), ("0.2", "mom", dict(head=(0.22, 0, 0.25)), 1.0),
        ("m:lost-0.35", "coin", dict(x=0.86, ry=5.0), 0.55), ("m:lost+0.20", "coin", dict(x=1.05, z=0.065, ry=8.0), 0.28), ("m:lost+0.48", "coin", dict(x=1.75, ry=16.0), 0.6), ("m:lost+0.05", "mom", dict(armR=(-1.6, 0.6), joy=0.0, sad=0.6, head=(0.10, 0, 0.6), lean=0.05), 0.25),
        # the whole house upside down
        *place("m:turned-0.20", "home", "mom", things=("pillow", "blanket", "fbasket", "coin")), *home("m:turned-0.20", 0.9), *who("m:turned-0.20", "mom", -0.42, 0.10, 0.0, sad=0.4, arms=(-0.9, 0.2)), *thing("m:turned-0.20", "pillow", -0.75, 0.35, 0.3, 1.0, 0.55), *thing("m:turned-0.20", "blanket", -0.25, 0.42, 0.0, 0.9, 0.50), *thing("m:turned-0.20", "fbasket", -0.05, 0.30, 0.0, 1.0, 0.45),
        ("m:turned-0.10", "pillow", dict(x=-1.15, z=1.62, ry=3.0, rz=1.2), 0.38), ("m:turned+0.28", "pillow", dict(x=-1.35, y=-0.15, z=0.03, ry=6.28), 0.42), ("m:turned+0.20", "blanket", dict(x=-0.05, z=1.55, rx=2.2, rz=1.0), 0.40), ("m:turned+0.60", "blanket", dict(x=0.05, y=-0.30, z=0.02, rx=6.28, rz=1.6), 0.45), ("m:turned+0.55", "fbasket", dict(x=0.35, z=1.60, ry=3.0), 0.40), ("m:turned+0.95", "fbasket", dict(x=0.22, y=0.18, z=0.03, ry=6.28), 0.42),
        *[(f"m:turned+{-0.12 + 0.36 * i:.2f}", "mom", dict(armL=(-2.7, 0.3) if i % 2 else (-0.7, 0.2), armR=(-0.7, 0.2) if i % 2 else (-2.7, 0.3), face=0.5 if i % 2 else -0.5), 0.18) for i in range(6)],
        # she lit a lamp
        *place("b1-0.10", "home", "mom", things=("coin", "lamp", "flame", "lampg")), *home("b1-0.10", 0.06), *who("b1-0.10", "mom", -0.05, -0.30, 0.15, armR=(-1.25, 0.10), armL=(-0.3, 0.1)), *lamp("b1-0.10", "mom", power=0.0), ("b1+0.40", "flame", dict(lit=1.0), 0.25), ("b1+0.40", "lampg", dict(lit=1.0), 0.45), ("b1+0.5", "mom", dict(head=(0.05, 0, 0.30)), 0.4),
        # she swept the floor
        *place("m:swept-0.30", "home", "mom", things=("coin", "lamp", "flame", "lampg", "besom", "dust")), *home("m:swept-0.30", 0.14), *thing("m:swept-0.30", "lamp", 0.30, 0.95, 0.0, 1.2, 0.32), *thing("m:swept-0.30", "flame", 0.30, 0.86, 0.0, 1.2, 0.36), *thing("m:swept-0.30", "lampg", 0.22, 0.60, 0.0, 1.0, 0.62, lit=1.5), *who("m:swept-0.30", "mom", -0.42, -0.18, 0.55, armL=(-0.75, 0.05), armR=(-0.85, -0.40), lean=-0.16, head=(0.2, 0, 0)), *held("m:swept-0.30", "besom", "mom.L", 0.0, -0.02, 0.0, 1.0), *[(f"m:swept+{-0.25 + 0.26 * i:.2f}", "mom", dict(armL=(-0.95, 0.35) if i % 2 else (-0.60, -0.10), x=-0.42 + 0.05 * i), 0.24) for i in range(7)], *thing("m:swept-0.30", "dust", -0.12, -0.42, 0.0, 0.7, 0.03), ("m:swept-0.25", "dust", dict(rz=5.0, x=0.10, s=1.0), 2.0),
        # under the bed
        *place("m:bed-0.40", "home", "mom", things=("lamp", "flame", "lampg")), *home("m:bed-0.40", 0.06), *thing("m:bed-0.40", "bed", -0.92, 0.85, vis=0.0), *thing("m:bed-0.40", "coin", vis=0.0, x=0.0, y=0.0), *thing("m:bed-0.40", "stool", 0.30, 0.95, vis=0.0), *thing("m:bed-0.40", "hbed", 0.0, 0.0), *who("m:bed-0.40", "mom", 0.0, 0.98, 0.0, z=0.02, lie=-0.94, armR=(-2.2, 0.35), armL=(-2.2, 0.35), head=(-1.15, 0, 0)), *thing("m:bed-0.40", "lamp", 0.34, -0.20, 0.0, 1.1, 0.06), *thing("m:bed-0.40", "flame", 0.34, -0.29, 0.0, 1.1, 0.09), *thing("m:bed-0.40", "lampg", 0.30, -0.38, 0.0, 1.0, 0.34, lit=1.0), ("m:bed-0.1", "mom", dict(head=(-1.15, 0, 0.30)), 0.3), ("m:bed+0.35", "mom", dict(head=(-1.15, 0, -0.30)), 0.35),
        # behind the jars
        *place("m:behind-0.12", "home", "mom", things=("coin", "lamp", "flame", "lampg")), *home("m:behind-0.12", 0.08), *who("m:behind-0.12", "mom", 0.22, 0.18, PI2 - 0.5, lean=-0.28, armR=(-1.30, 0.25), armL=(-0.9, 0.15), head=(0.15, 0, 0)), *lamp("m:behind-0.12", "mom"), ("m:behind+0.1", "mom", dict(head=(0.15, 0, 0.35), lean=-0.36), 0.4), ("m:behind+0.7", "mom", dict(head=(-0.05, 0, -0.5), lean=-0.05), 0.35),
        # she still had nine
        *place("b2-0.10", "table", "mom", things=NINE), *thing("b2-0.10", "house", 0.0, HY, 0.0, 1.0, 0.0, lit=0.55), *nine("b2-0.10"), *who("b2-0.10", "mom", 0.0, 0.10, 0.0, sad=0.6, arms=(-1.1, -0.28), head=(0.25, 0, 0)), *[(f"m:still+{0.0 + 0.10 * i:.2f}", n, dict(z=0.55), 0.09) for i, n in enumerate(NINE)], *[(f"m:still+{0.10 + 0.10 * i:.2f}", n, dict(z=0.492), 0.11) for i, n in enumerate(NINE)], *shake("m:nine+0.25", "mom", 5, 0.25, 0.13),
        # she would not stop
        *place("b3-0.10", "home", "mom", things=("coin", "lamp", "flame", "lampg", "besom")), *home("b3-0.10", 0.10), *who("b3-0.10", "mom", -0.85, -0.10, PI2 - 0.55, armR=(-1.30, 0.20), armL=(-0.75, 0.05), lean=-0.12, head=(0.22, 0, 0), proud=0.4), *lamp("b3-0.10", "mom"), *held("b3-0.10", "besom", "mom.L", 0.0, -0.02, 0.0, 1.0), *[(f"b3+{0.0 + 0.27 * i:.2f}", "mom", dict(armL=(-0.95, 0.35) if i % 2 else (-0.60, -0.10)), 0.25) for i in range(7)], ("b3+0.0", "mom", dict(x=-0.25), 2.2), ("m:until-0.1", "mom", dict(head=(0.15, 0, 0.45)), 0.35), ("m:found-0.25", "mom", dict(head=(0.30, 0, 0.05), lean=-0.25, x=-0.10), 0.35),
        # there it is
        *place("b4-0.10", "home", "mom", things=("coin", "gleam", "lampg")), *home("b4-0.10", 0.10), *thing("b4-0.10", "gleam", CX, CY - 0.06, 0.0, 1.0, 0.12, lit=0.2), *thing("b4-0.10", "lampg", -0.30, -0.70, 0.0, 1.0, 0.55, lit=0.3), ("b4-0.05", "lampg", dict(x=0.25, lit=1.2), 0.45), ("m:was-0.1", "gleam", dict(lit=1.0, s=1.3), 0.25), *who("b4-0.10", "mom", -0.60, -0.10, PI2, s=0.0),
        ("m:was+0.10", "coin", dict(rx=0.0, z=0.13), 0.14), ("m:was+0.24", "coin", dict(rx=-0.32, z=0.075), 0.14),
        # come celebrate
        *place("b5-0.10", "home", "mom", "f1", "f2", "f3", things=("coin",)), *home("b5-0.10", 1.0), *who("b5-0.10", "mom", 0.0, -0.30, 0.0, joy=1.0, armR=(-2.75, 0.20), armL=(-0.6, 0.4)), *held("b5-0.10", "coin", "mom.R", 0.0, 0.0, -0.09, 1.1, rx=PI), *who("b5-0.10", "f1", -1.35, 0.05, PI2 - 0.4), *who("b5-0.10", "f2", 1.38, 0.05, -PI2 + 0.4), *who("b5-0.10", "f3", -1.55, 0.78, PI2 - 0.4), ("m:called-0.1", "f1", dict(x=-0.66), 0.9), ("m:called+0.0", "f2", dict(x=0.66), 0.9), ("m:called+0.1", "f3", dict(x=-0.26), 1.1),
        *hop("m:come-0.1", "mom", 9, 0.10, 0.14), *[k for i, n in enumerate(("f1", "f2", "f3")) for k in [(f"m:come+{0.1 * i:.1f}", n, dict(arms=(-2.5, 0.35), face=0.0, joy=1.0), 0.25)] + hop(f"m:come+{0.05 + 0.08 * i:.2f}", n, 8, 0.10, 0.14)],
        # the angels in heaven
        *place("b6-0.10", "out", "jesus", "l1", "l2", things=("burst", "gate")), *thing("b6-0.10", "gate", 0.0, 3.3, 0.0, 0.7, 2.1, lit=0.0), ("m:angels-0.1", "gate", dict(lit=1.0), 0.9), *who("b6-0.10", "jesus", 0.0, 0.05, 0.0, joy=0.7, arms=(-0.7, 0.35)), *who("b6-0.10", "l1", -0.58, -0.80, PI - 0.55), *who("b6-0.10", "l2", 0.58, -0.80, PI + 0.55), *thing("b6-0.10", "burst", 0.0, 1.2, 0.0, 1.0, 2.35, lit=0.0), ("m:angels-0.1", "burst", dict(lit=1.0), 0.8), ("m:angels-0.15", "jesus", dict(armR=(-2.6, 0.25), head=(-0.25, 0, 0)), 0.4), ("m:angels+0.2", "l1", dict(head=(-0.4, 0, 0)), 0.4), ("m:angels+0.3", "l2", dict(head=(-0.4, 0, 0)), 0.4), ("m:one-0.1", "jesus", dict(armR=(-1.0, -0.40), armL=(-1.0, -0.40), head=(0.05, 0, 0)), 0.5), ("m:home-0.1", "jesus", dict(arms=(-1.4, 0.75), joy=1.0), 0.5),
        # in the dark
        *place("b7-0.10", "home", "mom", things=("coin", "lamp", "flame", "lampg", "gleam")), *home("b7-0.10", 0.05), *thing("b7-0.10", "gleam", CX, CY - 0.06, 0.0, 0.02, 0.12, lit=0.0),
        # it tries to roll home, twice, and rolls back
        *tries("b7+0.45", 0.15, 0.42), *tries("m:way-0.05", 0.07, 0.26),
        # somebody comes by with the lamp
        *who("b7-0.10", "mom", -1.45, 0.15, PI2 - 0.40, armL=(-1.30, 0.20), armR=(-0.4, 0.1), head=(0.22, 0, 0.20)), *lamp("b7-0.10", "mom", "L"), ("m:dark-0.70", "mom", dict(x=-0.10), 2.3), ("m:looking-0.15", "mom", dict(head=(0.30, 0, -0.35), lean=-0.14), 0.45), ("m:looking+0.1", "gleam", dict(lit=0.8, s=1.0), 0.7),
        # who holds the lamp
        *place("b8-0.10", "out", "pip", things=("lampg",)), *pip("b8-0.10", 0.10, -0.55, 0.55, s=0.70), ("b8-0.10", "pip", dict(look=-0.6), 0.04), *thing("b8-0.10", "lampg", -2.0, -0.9, 0.0, 1.0, 1.0, lit=0.0), ("m:guess-0.3", "lampg", dict(lit=1.6, x=-0.75), 1.4), ("m:guess+0.1", "pip", dict(look=0.5, face=-0.55), 0.4), *hop("m:lamp+0.3", "pip", 3, 0.06, 0.14),
    ],
    shots=[
        ("m:turned-0.20", (0.10, -0.1, 0.72), -90, 9, 3.6, 45, 0.08),
        ("b1-0.10", (-0.02, 0.0, 0.58), -90, 7, 4.9, 45, 0.08),
        ("m:swept-0.30", (0.05, -0.3, 0.80), -90, 5, 3.4, 45, 0.10),
        ("m:bed-0.40", (0.0, -0.1, 0.42), -90, 9, 4.0, 45, 0.08),
        ("m:behind-0.12", (0.0, 0.0, 0.40), -90, 3, 2.7, 45, 0.08),
        ("b2-0.10", (0.45, 0.0, 0.66), -90, 6, 3.3, 45, 0.10),
        ("b3-0.10", (0.0, -0.1, 0.74), -90, 9, 3.3, 45, 0.08),
        ("b4-0.10", (0.0, -0.1, 0.42), -90, 7, 4.0, 45, 0.10),
        ("b5-0.10", (CX, CY, 0.20), -90, 8, 1.7, 46, 0.18),
        ("b6-0.10", (0.0, 0.0, 0.82), -90, 6, 4.8, 45, 0.08),
        ("b7-0.10", (0.0, 0.0, 1.06), -90, 1, 4.6, 45, 0.08),
        ("b8-0.10", (CX - 0.05, CY, 0.26), -90, 8, 2.1, 46, 0.14),
        (None, (0.06, -0.4, 0.46), -90, 8, 3.2, 45, 0.08),
    ],
    sfx=[("m:lost-0.35", "clink.wav", 0.10), ("m:lost+0.45", "ding.wav", 0.12), ("m:turned-0.05", "puff.wav", 0.09), ("m:turned+0.25", "puff.wav", 0.09), ("m:turned+0.62", "puff.wav", 0.09), ("m:turned+1.35", "clonk.wav", 0.10), ("m:still+0.0", "clink.wav", 0.05), ("m:still+0.4", "clink.wav", 0.05), ("m:still+0.8", "clink.wav", 0.05), ("m:was-0.05", "sparkle.wav", 0.14), ("m:was+0.24", "ding.wav", 0.12), ("m:come-0.1", "crowd_shout.wav", 0.09), ("m:angels-0.1", "sparkle.wav", 0.12), ("b7+1.60", "clink.wav", 0.06), ("m:way+0.75", "clink.wav", 0.05), ("m:guess-0.2", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

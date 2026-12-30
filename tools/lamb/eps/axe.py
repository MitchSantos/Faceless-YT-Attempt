"""Little Lamb Stories EP58: the iron that floated (2 Kings 6:1-7). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
G = 1.10                                     # how high the ground lies in the cut-open picture of the river
SETS = dict(slice=("slice",), river=("river", "tr1", "tr2"), bank=("river", "tr2"), home=("house",), sea=("sea",), shop=("h1", "h2"), out=())
WHO = ("ben", "eli", "s1", "s2", "s3", "s4", "lend", "sick", "nurse", "pip")
THINGS = ("axe", "haft", "iron", "axe2", "axe3", "axe4", "splash", "ring", "stick", "bed", "squad", "gleam", "bub1", "bub2", "bub3")
place = places(SETS, WHO, THINGS)
ELISHA = dict(preset="elder", robe=(0.56, 0.40, 0.27), cloth=(0.90, 0.84, 0.72), sash=(0.38, 0.24, 0.15))
BOYS = ("s1", "s2", "s3", "s4")
WX, WY = 0.42, 0.30                          # where the iron lies in the river


def slice_(t):
    return thing(t, "slice", 0.0, 0.0, 0.0, 1.0, G)


def river(t):
    return thing(t, "river", 0.0, 1.95) + thing(t, "tr1", 0.56, 0.42, 0.0, 0.95) + thing(t, "tr2", -1.20, 0.62, 1.4, 1.05)


def chop(t, k, dt=0.52):
    """k strokes against the tree on the right."""
    q = []
    for i in range(k):
        q += [(f"{t}+{dt * i:.2f}", "ben", dict(armL=(-2.75, 0.15), armR=(-2.75, 0.15), lean=0.06), 0.26), (f"{t}+{dt * i:.2f}", "axe", dict(ry=0.55), 0.26), (f"{t}+{dt * i + 0.28:.2f}", "ben", dict(armL=(-1.35, 0.0), armR=(-1.35, 0.0), lean=-0.10), 0.12), (f"{t}+{dt * i + 0.28:.2f}", "axe", dict(ry=-1.05), 0.12), (f"{t}+{dt * i + 0.40:.2f}", "tr1", dict(ry=0.012), 0.05), (f"{t}+{dt * i + 0.46:.2f}", "tr1", dict(ry=0.0), 0.06)]
    return q


def bubbles(t, x, y, z0, z1):
    return each_of(("bub1", "bub2", "bub3"), lambda i, n: thing(f"{t}+{0.1 + 0.16 * i:.2f}", n, x + 0.07 * (i - 1), y - 0.12, 0.0, 0.75 + 0.2 * (i % 2), z0) + [(f"{t}+{0.14 + 0.16 * i:.2f}", n, dict(z=z1, x=x + 0.11 * (i - 1)), 0.75), (f"{t}+{0.92 + 0.16 * i:.2f}", n, dict(vis=0.0), 0.04)])


EP = dict(
    slug="axe", title="THE IRON THAT FLOATED", ref="2 Kings 6",
    verse=["\u201c\u2026and the iron", "did swim.\u201d"],
    verse_ref="2 KINGS 6:6 (KJV)",
    vo=dict(
        text=("Iron can't float. But one day, it did.\n"
              "Elisha's students needed a bigger house. So they went down to the river, to cut some trees.\n"
              "One of them swung his axe. And the head flew off, and sank to the bottom.\n"
              "\"Oh no!\" he cried. \"It was borrowed!\"\n"
              "It wasn't a war. It wasn't a sickness. It was just somebody's tool. Would God even care about that?\n"
              "Elisha asked, \"Where did it fall?\" And he cut a stick, and threw it in the water.\n"
              "And up came the iron! It floated!\n"
              "\"Pick it up,\" he said. And the man reached out his hand... and took it.\n"
              "The God who split the sea... stopped for a borrowed axe.\n"
              "So what small thing are you worried about? He cares about that, too."),
        beats=["Iron can't float. But", "Elisha's students needed a", "One of them swung", "\"Oh no!\" he cried.", "It wasn't a war.", "Elisha asked, \"Where did", "And up came the", "\"Pick it up,\" he", "The God who split", "So what small thing"],
        marks={"but": "But one day", "did": "it did.", "went": "So they went", "cut": "to cut some", "off": "And the head", "flew": "flew off", "sank": "and sank", "borrowed": "It was borrowed", "sick": "It wasn't a sick", "tool": "It was just", "would": "Would God", "where": "Where did", "stick": "And he cut", "threw": "threw it", "floated": "It floated", "man": "And the man", "took": "and took it", "stopped": "stopped for", "cares": "He cares"},
        hold=3.6),
    music=dict(sad="b3", resolve="b6"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b1-0.10", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("b4-0.10", "dusk", 0.04), ("m:sick-0.12", "night", 0.04), ("m:tool-0.12", "story", 0.04), ("m:would-0.12", "dusk", 0.04), ("b5-0.10", "story", 0.04), ("b8-0.10", "story", 0.04), ("m:stopped-0.12", "firstlight", 0.04), ("b9-0.10", "story", 0.04)],
    tags=[("m:where-0.2", "m:stick-0.15", "eli", "ELISHA", 60)],
    clip_ok=[(n, "*") for n in THINGS + ("slice", "river", "tr1", "tr2", "house", "sea", "h1", "h2")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.9, 0.9), (3.6, 3.0, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 3.2)]),
    cast=dict(
        ben=dict(preset="man4", robe=(0.36, 0.50, 0.52), hair=(0.30, 0.17, 0.09), beard=False, brows=True, sash=(0.62, 0.30, 0.16), s=0.0), eli=dict(**ELISHA, s=0.0),
        s1=dict(preset="man4", robe=(0.62, 0.44, 0.26), beard=False, brows=True, s=0.0), s2=dict(preset="man4", robe=(0.44, 0.50, 0.30), skin=(0.56, 0.37, 0.24), beard=True, s=0.0), s3=dict(preset="man4", robe=(0.52, 0.36, 0.46), beard=False, hair=(0.42, 0.24, 0.12), s=0.0), s4=dict(preset="man4", robe=(0.70, 0.60, 0.42), beard=False, s=0.0),
        lend=dict(preset="man1", robe=(0.60, 0.34, 0.24), s=0.0), sick=dict(preset="man2", s=0.0), nurse=dict(preset="woman2", brows=True, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        slice=dict(kind="riverslice", vis=0.0), river=dict(kind="river", vis=0.0), tr1=dict(kind="trunk", vis=0.0), tr2=dict(kind="trunk", vis=0.0), house=dict(kind="openhouse", x=0.0, y=0.70, vis=0.0, args=dict(w=2.2, d=1.9, h=1.45, hole=False)), sea=dict(kind="seapath", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        axe=dict(kind="axe", vis=0.0), haft=dict(kind="axe", vis=0.0, args=dict(head=False)), iron=dict(kind="axehead", vis=0.0), **{f"axe{i}": dict(kind="axe", vis=0.0) for i in (2, 3, 4)}, splash=dict(kind="splash", vis=0.0), ring=dict(kind="ripple", vis=0.0), stick=dict(kind="sticks", vis=0.0, args=dict(count=1, L=0.46)),
        bed=dict(kind="lowbed", vis=0.0), squad=dict(kind="squad", vis=0.0, args=dict(count=5, gap=0.52)), gleam=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.45, count=40, size=0.4)), **{f"bub{i}": dict(kind="bubble", vis=0.0) for i in (1, 2, 3)},
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # iron sinks; and then it does not
        *place("0", "slice", "ben", "eli", things=("iron", "splash")), *slice_("0"), *who("0", "ben", -0.82, 0.10, PI2 - 0.45, z=G, sad=0.7, arms=(-1.9, -0.45), head=(0.30, 0, 0)), *who("0", "eli", -1.46, 0.45, PI2 - 0.45, z=G), *thing("0", "iron", WX, WY, 0.0, 2.1, G + 0.10, ry=0.3), *thing("0", "splash", WX, WY + 0.02, 0.0, 0.5, G - 0.02), ("0.02", "splash", dict(s=1.0), 0.18), ("0.25", "splash", dict(s=0.0), 0.3), ("0.04", "iron", dict(z=0.23, ry=-0.35), 1.15), ("1.2", "iron", dict(ry=0.0, z=0.19), 0.2), *bubbles("0.3", WX, WY, 0.45, G - 0.05),
        ("m:but+0.55", "iron", dict(z=G + 0.10, ry=0.25), 1.05), *bubbles("m:but+0.4", WX, WY, 0.25, G - 0.05), ("m:did-0.02", "splash", dict(vis=1.0, s=0.9), 0.15), ("m:did+0.25", "splash", dict(s=0.0), 0.3), ("m:did+0.12", "iron", dict(z=G + 0.04, ry=-0.12), 0.25), ("m:did+0.40", "iron", dict(z=G + 0.07, ry=0.10), 0.3), ("m:did+0.72", "iron", dict(z=G + 0.04, ry=-0.05), 0.3), ("m:did+0.05", "ben", dict(arms=(-2.4, 0.5), sad=0.0, joy=1.0, head=(0.1, 0, 0)), 0.2), *hop("m:did+0.1", "ben", 3, 0.08, 0.14, z=G),
        # a house that is too small
        *place("b1-0.10", "home", "eli", "ben", *BOYS), *thing("b1-0.10", "house", 0.0, 0.70), *who("b1-0.10", "eli", 0.0, 0.55, 0.0), *who("b1-0.10", "ben", -0.44, -0.12, 0.25), *who("b1-0.10", "s1", 0.42, -0.12, -0.2), *who("b1-0.10", "s2", -0.74, 0.62, 0.5), *who("b1-0.10", "s3", 0.74, 0.62, -0.5), *who("b1-0.10", "s4", 0.0, -0.62, 0.05, s=0.80), *each_of(("s2", "ben", "s4", "s1", "s3"), lambda i, n: [(f"b1+{0.3 + 0.34 * k + 0.07 * i:.2f}", n, dict(lean=0.0, ry=0.0, head=(0.05, 0.16 if (k + i) % 2 else -0.16, 0.3 if (k + i) % 2 else -0.3)), 0.3) for k in range(6)]),
        # down to the river
        *place("m:went-0.15", "bank", "ben", "s1", "s2", things=("axe2", "axe3", "axe4")), *thing("m:went-0.15", "river", 0.0, 1.95), *thing("m:went-0.15", "tr2", 0.95, 0.70, 1.4, 1.05), *each_of(("ben", "s1", "s2"), lambda i, n: who("m:went-0.15", n, -0.52 - 0.72 * i, -0.30 + 0.32 * i, PI2 - 0.35, joy=0.6, armL=(-2.05, 0.12)) + held("m:went-0.15", f"axe{i + 2}", f"{n}.L", 0.0, 0.0, 0.02, 0.9, rz=PI, ry=0.75) + [(f"m:went-0.10", n, dict(x=0.30 - 0.66 * i), 2.2)] + [(f"m:went+{0.18 * k:.2f}", n, dict(z=0.05 if (k + i) % 2 == 0 else 0.0), 0.17) for k in range(12)]),
        *place("m:cut-0.12", "river", "ben", "s2", things=("axe",)), *river("m:cut-0.12"), *who("m:cut-0.12", "ben", -0.12, 0.36, PI2, arms=(-2.75, 0.15)), *held("m:cut-0.12", "axe", "ben.L", 0.0, 0.10, 0.0, 1.0, rz=PI, ry=0.55), *who("m:cut-0.12", "s2", -0.95, 0.10, PI2 - 0.4, joy=0.4), *chop("m:cut-0.10", 3),
        # the head flies off
        *place("b2-0.10", "river", "ben", things=("axe",)), *river("b2-0.10"), *who("b2-0.10", "ben", -0.12, 0.36, PI2, arms=(-2.75, 0.15)), *held("b2-0.10", "axe", "ben.L", 0.0, 0.10, 0.0, 1.0, rz=PI, ry=0.55), *chop("b2-0.05", 3, 0.60),
        ("m:flew-0.42", "ben", dict(armL=(-2.85, 0.15), armR=(-2.85, 0.15), lean=0.10), 0.30), ("m:flew-0.42", "axe", dict(ry=0.75), 0.30), ("m:flew-0.06", "axe", dict(vis=0.0), 0.04), *held("m:flew-0.06", "haft", "ben.L", 0.0, 0.10, 0.0, 1.0, rz=PI, ry=0.75), *thing("m:flew-0.06", "iron", -0.20, 0.42, PI, 1.2, 1.55), ("m:flew-0.02", "haft", dict(ry=-1.05), 0.16), ("m:flew-0.02", "ben", dict(armL=(-1.35, 0.0), armR=(-1.35, 0.0), lean=-0.10), 0.16), ("m:flew-0.02", "iron", dict(x=0.22, y=1.0, z=2.02, ry=3.5), 0.34), ("m:flew+0.32", "iron", dict(x=0.52, y=1.55, z=0.02, ry=8.0), 0.36), *thing("m:flew+0.64", "splash", 0.52, 1.55, 0.0, 0.3, 0.03), ("m:flew+0.68", "splash", dict(s=1.1), 0.14), ("m:flew+0.40", "ben", dict(head=(0.0, 0, 0.75), lean=0.0), 0.25),
        *place("m:sank-0.12", "slice", "ben", things=("iron", "splash", "haft")), *slice_("m:sank-0.12"), *who("m:sank-0.12", "ben", -0.78, 0.10, PI2 - 0.45, z=G, sad=0.8, arms=(-1.3, 0.05), head=(0.30, 0, 0)), *held("m:sank-0.12", "haft", "ben.L", 0.0, -0.02, 0.0, 1.0, rz=PI, ry=-0.35), *thing("m:sank-0.12", "iron", WX, WY, 0.0, 2.1, G - 0.08, ry=0.5), ("m:sank-0.08", "iron", dict(z=0.62, ry=-0.45, x=WX + 0.10), 0.7), ("m:sank+0.62", "iron", dict(z=0.19, ry=0.0, x=WX), 0.7), *bubbles("m:sank+0.0", WX, WY, 0.55, G - 0.05), *bubbles("m:sank+1.15", WX, WY, 0.25, G - 0.05), *thing("m:sank-0.12", "splash", WX, WY + 0.02, 0.0, 0.9, G - 0.02), ("m:sank-0.05", "splash", dict(s=0.0), 0.3),
        # borrowed!
        *place("b3-0.10", "bank", "ben", things=("haft",)), *thing("b3-0.10", "river", 0.0, 1.95), *thing("b3-0.10", "tr2", -0.95, 0.90, 1.4, 1.05), *who("b3-0.10", "ben", 0.0, -0.40, 0.0, sad=1.0, armL=(-1.2, 0.05), armR=(-0.4, 0.1)), *held("b3-0.10", "haft", "ben.L", 0.0, -0.03, 0.0, 1.0), ("b3-0.05", "ben", dict(armR=(-2.55, 0.45), head=(-0.15, 0, 0)), 0.2), *shake("b3+0.5", "ben", 7, 0.30, 0.12),
        ("m:borrowed-0.12", "ben", dict(armL=(-1.45, 0.05), head=(0.05, 0.08, 0), armR=(-1.1, 0.55)), 0.25),
        # not a war, not a sickness
        *place("b4-0.10", "out", things=("squad",)), *thing("b4-0.10", "squad", 0.0, 0.05, 0.0, 1.0), *hop("b4+0.0", "squad", 3, 0.05, 0.16),
        *place("m:sick-0.12", "home", "sick", "nurse", things=("bed",)), *thing("m:sick-0.12", "house", 0.0, 0.70), *thing("m:sick-0.12", "bed", 0.10, 0.10, 0.0, 1.0), *who("m:sick-0.12", "sick", 0.62, 0.10, PI2, lie=1.0, z=0.36, eyes=1.0, sad=0.6), *who("m:sick-0.12", "nurse", 0.42, 0.72, -0.35, sad=0.8, arms=(-1.1, -0.4), head=(0.15, 0, -0.3)),
        *place("m:tool-0.12", "shop", "lend", "ben", things=("axe",)), *thing("m:tool-0.12", "h1", -1.05, 1.55, 0.1, 1.15), *thing("m:tool-0.12", "h2", 1.10, 1.60, -0.1, 1.15), *who("m:tool-0.12", "lend", 0.46, -0.32, -PI2 + 0.6, joy=0.8, armR=(-1.35, 0.10)), *who("m:tool-0.12", "ben", -0.46, -0.32, PI2 - 0.6, joy=0.7, armL=(-0.5, 0.1)), *held("m:tool-0.12", "axe", "lend.R", 0.0, -0.03, 0.0, 1.0), ("m:tool+0.5", "ben", dict(armL=(-1.35, 0.10)), 0.35), ("m:tool+0.95", "axe", dict(hold="ben.L"), 0.04), ("m:tool+1.1", "lend", dict(armR=(-0.5, 0.2)), 0.35), *nod("m:tool+1.2", "ben", 4, 0.16, 0.14),
        *place("m:would-0.12", "bank", "ben", things=("haft",)), *thing("m:would-0.12", "river", 0.0, 1.95), *thing("m:would-0.12", "tr2", 1.05, 0.90, 1.4, 1.05), *who("m:would-0.12", "ben", -0.15, 0.10, 0.25, sad=1.0, kneel=0.6, arms=(-1.0, -0.20), head=(0.20, 0, 0)), *held("m:would-0.12", "haft", "ben.L", 0.05, -0.06, -0.02, 1.0, ry=1.38), ("m:would+0.7", "ben", dict(head=(-0.40, 0, 0)), 0.8),
        # where did it fall?
        *place("b5-0.10", "bank", "ben", "eli", things=("haft",)), *thing("b5-0.10", "river", 0.0, 1.95), *thing("b5-0.10", "tr2", -1.15, 0.85, 1.4, 1.05), *who("b5-0.10", "eli", 0.46, -0.32, -PI2 + 0.55, armR=(-0.5, 0.1)), *who("b5-0.10", "ben", -0.46, -0.30, PI2 - 0.55, sad=0.8, armL=(-0.7, 0.05)), *held("b5-0.10", "haft", "ben.L", 0.0, -0.03, 0.0, 1.0), ("m:where-0.1", "eli", dict(armR=(-1.2, 0.55), head=(0, 0.10, 0)), 0.3), ("m:where+0.7", "ben", dict(armR=(-2.0, 0.55), head=(0, 0, 0.9), face=PI2 + 0.1), 0.35),
        *place("m:stick-0.12", "bank", "ben", "eli", things=("stick",)), *thing("m:stick-0.12", "river", 0.0, 1.95), *thing("m:stick-0.12", "tr2", -0.78, 0.50, 1.4, 1.05), *who("m:stick-0.12", "eli", -0.10, -0.02, PI2 - 0.25, armL=(-1.35, 0.1)), *held("m:stick-0.12", "stick", "eli.L", 0.0, -0.03, 0.02, 1.2, rz=0.5), *who("m:stick-0.12", "ben", 0.78, -0.25, -PI2 + 0.3, sad=0.5), ("m:stick+0.5", "eli", dict(armL=(-2.7, 0.35), lean=0.10, face=PI2 + 0.5), 0.45), ("m:threw+0.05", "eli", dict(armL=(-1.4, 0.2), lean=-0.14), 0.14), ("m:threw+0.10", "stick", dict(hold=None), 0.04), *thing("m:threw+0.10", "stick", 0.05, 0.10, 0.5, 1.2, 1.35), ("m:threw+0.12", "stick", dict(x=0.35, y=0.85, z=1.75, rz=2.5), 0.24), ("m:threw+0.36", "stick", dict(x=0.52, y=1.50, z=0.05, rz=5.0), 0.26), *thing("m:threw+0.60", "splash", 0.52, 1.50, 0.0, 0.3, 0.03), ("m:threw+0.64", "splash", dict(s=0.9), 0.14), ("m:threw+0.8", "splash", dict(s=0.0), 0.2), ("m:threw+0.4", "ben", dict(face=PI - 0.5), 0.3),
        # and up came the iron
        *place("b6-0.10", "slice", "ben", "eli", things=("iron", "stick", "gleam")), *slice_("b6-0.10"), *who("b6-0.10", "ben", -0.80, 0.05, PI2 - 0.45, z=G, head=(0.30, 0, 0), sad=0.3), *who("b6-0.10", "eli", -1.46, 0.45, PI2 - 0.45, z=G, joy=0.4, head=(0.2, 0, 0)), *thing("b6-0.10", "stick", WX + 0.10, WY + 0.12, 0.3, 1.2, G + 0.02), *thing("b6-0.10", "iron", WX, WY, 0.0, 2.1, 0.19), *thing("b6-0.10", "gleam", WX, WY - 0.1, 0.0, 0.7, 0.30, lit=0.0), ("b6-0.05", "gleam", dict(lit=0.8), 0.3), ("b6+0.1", "gleam", dict(z=G), 1.45), ("b6+0.1", "iron", dict(z=0.75, ry=0.4), 0.8), ("b6+0.9", "iron", dict(z=G + 0.12, ry=-0.15), 0.6), *bubbles("b6+0.1", WX, WY, 0.25, G - 0.05), *bubbles("b6+1.0", WX, WY, 0.6, G - 0.05), ("b6+1.1", "ben", dict(arms=(-2.3, 0.45), sad=0.0, joy=0.8), 0.3),
        *place("m:floated-0.12", "river", "ben", "eli", things=("iron", "ring", "stick", "gleam")), *thing("m:floated-0.12", "river", 0.0, 1.10), *thing("m:floated-0.12", "tr1", vis=0.0, x=0.0, y=0.0), *thing("m:floated-0.12", "tr2", vis=0.0, x=0.0, y=0.0), *who("m:floated-0.12", "ben", -0.62, 2.20, 0.35, joy=1.0, arms=(-2.4, 0.5)), *who("m:floated-0.12", "eli", 0.55, 2.25, -0.3, joy=0.9, arms=(-0.6, 0.3)), *thing("m:floated-0.12", "iron", 0.0, 0.62, 0.2, 2.1, 0.17), *thing("m:floated-0.12", "ring", 0.0, 0.62, 0.0, 1.5, 0.035), *thing("m:floated-0.12", "stick", 0.42, 0.95, 0.4, 1.0, 0.05), *thing("m:floated-0.12", "gleam", 0.0, 0.55, 0.0, 0.9, 0.35, lit=0.5), *[(f"m:floated+{-0.05 + 0.34 * i:.2f}", "iron", dict(z=0.21 if i % 2 == 0 else 0.15, ry=0.10 if i % 2 == 0 else -0.10), 0.33) for i in range(4)], *hop("m:floated+0.0", "ben", 4, 0.10, 0.14),
        # pick it up
        *place("b7-0.10", "bank", "eli", "ben"), *thing("b7-0.10", "river", 0.0, 1.95), *thing("b7-0.10", "tr2", -1.15, 0.95, 1.4, 1.05), *who("b7-0.10", "eli", 0.40, -0.32, -0.35, joy=0.9, armR=(-0.6, 0.2)), *who("b7-0.10", "ben", -0.42, -0.25, PI2 - 0.5, joy=0.6), ("b7+0.0", "eli", dict(armL=(-1.5, 0.55), head=(0, 0, -0.6)), 0.35), ("b7+1.1", "eli", dict(armL=(-1.9, 0.65)), 0.3),
        *place("m:man-0.12", "slice", "ben", "eli", things=("iron", "gleam")), *slice_("m:man-0.12"), *who("m:man-0.12", "ben", -0.72, 0.10, PI2 - 0.15, z=G, joy=0.4, kneel=0.75, armL=(-0.5, 0.0), head=(0.15, 0, 0)), *who("m:man-0.12", "eli", -1.46, 0.45, PI2 - 0.45, z=G, joy=0.7), *thing("m:man-0.12", "iron", -0.10, WY - 0.12, 0.0, 1.8, G + 0.10), *thing("m:man-0.12", "gleam", -0.10, WY - 0.2, 0.0, 0.6, G + 0.15, lit=0.4), *[(f"m:man+{0.0 + 0.36 * i:.2f}", "iron", dict(z=G + (0.05 if i % 2 == 0 else 0.10)), 0.34) for i in range(6)], ("m:man+0.7", "ben", dict(armL=(-1.15, -0.05), lean=-0.28), 0.9), ("m:took-0.05", "iron", dict(hold="ben.L", x=0.0, y=0.0, z=0.10, s=1.5), 0.04), ("m:took+0.05", "ben", dict(kneel=0.0, lean=0.0, face=0.45, armL=(-2.45, 0.80), joy=1.0, head=(0.0, 0, 0)), 0.45),
        # the sea; an axe
        *place("b8-0.10", "sea"), *thing("b8-0.10", "sea", 0.0, 0.0),
        *place("m:stopped-0.12", "bank", "ben", things=("axe", "gleam")), *thing("m:stopped-0.12", "river", 0.0, 1.95), *thing("m:stopped-0.12", "tr2", -0.95, 0.90, 1.4, 1.05), *who("m:stopped-0.12", "ben", 0.0, -0.40, 0.0, joy=1.0, arms=(-1.10, -0.35), head=(0.12, 0.14, 0)), *held("m:stopped-0.12", "axe", "ben.L", 0.02, -0.06, -0.02, 1.0, ry=-0.92), *thing("m:stopped-0.12", "gleam", 0.0, -0.4, 0.0, 0.9, 1.25, lit=0.6), ("m:stopped+0.7", "ben", dict(eyes=1.0, head=(0.05, -0.12, 0)), 0.5), ("m:stopped+1.5", "ben", dict(eyes=0.0, head=(-0.05, 0.08, 0)), 0.3),
        # what small thing
        *place("b9-0.10", "bank", "pip", things=("axe",)), *thing("b9-0.10", "river", 0.0, 1.95), *thing("b9-0.10", "tr2", -0.78, 0.55, 1.4, 1.05), *thing("b9-0.10", "axe", -0.20, -0.02, PI, 1.0, 0.13, ry=0.42), *pip("b9-0.10", 0.40, -0.45, -0.70, s=0.70), ("b9+1.0", "pip", dict(face=0.05, look=0.2), 0.4), *hop("m:cares+0.1", "pip", 3, 0.06, 0.14),
    ],
    shots=[
        ("b1-0.10", (-0.08, 0.2, 1.08), -90, 3, 5.1, 45, 0.10),
        ("m:went-0.15", (0.0, 0.0, 0.76), -90, 6, 4.5, 45, 0.08),
        ("m:cut-0.12", (0.05, 0.0, 0.86), -90, 5, 4.4, 45, 0.06),
        ("b2-0.10", (0.02, 0.2, 0.96), -90, 5, 4.6, 45, 0.08),
        ("m:sank-0.12", (0.12, 0.4, 1.12), -90, 7, 5.2, 45, 0.06),
        ("b3-0.10", (-0.08, 0.2, 1.02), -90, 3, 4.9, 45, 0.08),
        ("b4-0.10", (0.0, -0.35, 0.94), -90, 3, 2.9, 46, 0.12),
        ("m:sick-0.12", (0.0, 0.0, 0.80), -90, 5, 4.4, 45, 0.06),
        ("m:tool-0.12", (0.0, 0.1, 0.72), -90, 6, 4.4, 45, 0.06),
        ("m:would-0.12", (0.0, -0.3, 0.90), -90, 4, 3.4, 45, 0.06),
        ("b5-0.10", (0.10, 0.5, 0.95), -90, 7, 5.8, 45, 0.12),
        ("m:stick-0.12", (0.0, -0.2, 0.90), -90, 5, 3.6, 45, 0.08),
        ("b6-0.10", (0.10, 0.3, 0.98), -90, 7, 5.0, 45, 0.06),
        ("m:floated-0.12", (-0.08, 0.2, 1.06), -90, 3, 5.0, 45, 0.12),
        ("b7-0.10", (0.0, 1.2, 0.62), -90, 12, 4.8, 45, 0.08),
        ("m:man-0.12", (0.0, -0.2, 0.90), -90, 4, 3.4, 45, 0.08),
        ("b8-0.10", (-0.52, 0.1, 1.52), -90, 2, 4.4, 45, 0.08),
        ("m:stopped-0.12", (0.0, 0.6, 1.10), -90, 7, 6.6, 45, 0.30),
        ("b9-0.10", (0.0, -0.35, 0.94), -90, 3, 2.9, 46, 0.12),
        (None, (0.0, -0.3, 0.50), -90, 8, 3.7, 45, 0.08),
    ],
    sfx=[("0.02", "splash.wav", 0.09), ("m:did-0.02", "splash.wav", 0.07), ("m:did+0.05", "sparkle.wav", 0.10), *[(f"m:cut+{0.24 + 0.52 * i:.2f}", "clonk.wav", 0.07) for i in range(3)], *[(f"b2+{0.29 + 0.60 * i:.2f}", "clonk.wav", 0.07) for i in range(3)], ("m:flew-0.02", "boing.wav", 0.09), ("m:flew+0.62", "splash.wav", 0.10), ("m:threw+0.58", "splash.wav", 0.07), ("b6+0.1", "power-up.wav", 0.06), ("m:floated-0.05", "sparkle.wav", 0.11), ("m:took-0.03", "ding.wav", 0.09), ("b8-0.05", "wind_mighty.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

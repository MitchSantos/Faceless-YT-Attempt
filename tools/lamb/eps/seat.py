"""Little Lamb Stories EP57: a seat at the table (2 Samuel 9; 4:4). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(hall=("hall", "throne"), plain=("hall",), town=("h1", "h2"), home=("house",), far=("h1", "bushA", "bushB"), field=("wheat", "h2"))
WHO = ("david", "mep", "boy", "nurse", "g1", "g2", "p1", "p2", "p3", "jon", "dav0", "serv", "pip")
THINGS = ("crown", "cr1", "cr2", "table", "ch0", "ch1", "ch2", "ch3", "gleam", "hm1", "hm2", "band1", "band2", "horse", "staff", "cr3")
place = places(SETS, WHO, THINGS)
KY = 0.88                                    # the throne
TY = -0.52                                   # the long table
SEAT = dict(kneel=0.60, z=0.10)


def king(t, seat=True, x=0.0, y=0.0, face=0.0, **ch):
    k = 0.62 if seat else ch.get("kneel", 0.0)
    q = dict(kneel=0.62, z=0.18, arms=(-0.95, 0.12)) if seat else {}
    return who(t, "david", 0.0 if seat else x, KY + 0.05 if seat else y, face, **{**q, **ch}) + thing(t, "crown", 0.0, 0.05, 0.0, 1.0, 1.235 - 0.433 * k, hold="david.robe")


def crutches(t, sides="LR"):
    """One under each arm."""
    return [k for s in "LR" for k in (held(t, "cr1" if s == "L" else "cr2", f"mep.{s}", 0.0, -0.02, 0.0) if s in sides else thing(t, "cr1" if s == "L" else "cr2", vis=0.0, x=0.0, y=0.0))]


def guards(t):
    return held(t, "hm1", "g1.robe", 0.0, 0.0, 1.205) + held(t, "hm2", "g2.robe", 0.0, 0.0, 1.205)


ON = dict(arms=(-0.55, 0.34))                # leaning on both crutches


def table(t, chair=0.0):
    """David and his sons at the long table; chair: how far the fourth chair still is from its place."""
    return (thing(t, "table", 0.0, TY, 0.0, 1.0) + thing(t, "ch0", -0.36, TY + 0.50) + thing(t, "ch1", -0.98, TY + 0.50) + thing(t, "ch2", 0.98, TY + 0.50) + thing(t, "ch3", 0.31 + 0.0 * chair, TY + 0.50 + chair))


def family(t, **ch):
    j = dict(joy=0.7, **ch)
    return (king(t, False, -0.36, TY + 0.48, 0.0, **{**j, **SEAT, "kneel": 0.60, "arms": (-0.9, 0.05)}) + who(t, "p1", -0.98, TY + 0.48, 0.25, **{**j, **SEAT, "arms": (-0.9, 0.05)}) + who(t, "p2", 0.98, TY + 0.48, -0.25, **{**j, **SEAT, "arms": (-0.9, 0.05)}))


EP = dict(
    slug="seat", title="A SEAT AT THE TABLE", ref="2 Samuel 9",
    verse=["\u201c\u2026thou shalt eat bread", "at my table", "continually.\u201d"],
    verse_ref="2 SAMUEL 9:7 (KJV)",
    vo=dict(
        text=("The new king was looking for the old king's family. And everybody knew what that meant.\n"
              "There was one grandson left. He was five years old when he lost his father. And that same day, both his feet were hurt. He never walked right again.\n"
              "He grew up far away, hiding. And now the king's men were at his door.\n"
              "He bowed down to the floor. And he waited.\n"
              "And King David said... \"Don't be afraid. Your father was my best friend. And I made him a promise.\"\n"
              "\"Everything your family had is yours again. And you will eat at my table. Always.\"\n"
              "\"Why me?\" he said. \"I'm nobody.\"\n"
              "But from then on, there was one more seat at the king's table. Right next to the king's own sons.\n"
              "And when you sit at a table... nobody sees your feet.\n"
              "So who could use a seat at yours?"),
        beats=["The new king", "There was one", "He grew up", "He bowed", "And King", "\"Everything", "\"Why me", "But from", "And when you", "So who"],
        marks={"every": "And everybody", "five": "He was five", "same": "And that same", "never": "He never", "now": "And now", "door": "his door", "waited": "And he waited", "dont": "Don't be", "father": "Your father", "made": "And I made", "eat": "And you will", "always": "Always", "nobody": "I'm nobody", "more": "one more", "right": "Right next", "sees": "nobody sees", "who": "who could"},
        hold=3.6),
    music=dict(sad="0", resolve="b4"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:every-0.15", "dusk", 0.04), ("m:same-0.15", "storm", 0.04), ("m:never-0.12", "dusk", 0.04), ("m:now-0.15", "night", 0.04), ("b3-0.10", "story", 0.04), ("m:father-0.15", "firstlight", 0.04), ("b5-0.10", "story", 0.04), ("b9-0.10", "story", 0.04)],
    tags=[("m:five-0.05", "m:same-0.20", "boy", "5 YEARS OLD", 60), ("m:never+0.05", "b2-0.15", "mep", "MEPHIBOSHETH", 58), ("m:father+0.1", "m:made-0.15", "jon", "HIS FATHER", 56), ("m:father+0.1", "m:made-0.15", "dav0", "DAVID", 56)],
    clip_ok=[(n, "*") for n in THINGS + ("hall", "throne", "h1", "h2", "house", "bushA", "bushB", "wheat")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.6, 0.9), (3.6, 2.7, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 2.6)]),
    cast=dict(
        david=dict(preset="king", robe=(0.50, 0.20, 0.24), hair=(0.42, 0.20, 0.09), s=0.0), mep=dict(preset="man2", robe=(0.52, 0.44, 0.34), cloth=(0.76, 0.68, 0.54), beard=True, brows=True, s=0.0), boy=dict(preset="boy", robe=(0.52, 0.44, 0.34), brows=True, s=0.0),
        nurse=dict(preset="woman2", brows=True, s=0.0), g1=dict(preset="man4", robe=(0.46, 0.26, 0.20), s=0.0), g2=dict(preset="man4", robe=(0.46, 0.26, 0.20), skin=(0.52, 0.34, 0.22), s=0.0),
        p1=dict(preset="man4", robe=(0.22, 0.40, 0.48), beard=False, sash="gold", s=0.0), p2=dict(preset="man4", robe=(0.62, 0.44, 0.20), beard=False, sash="gold", hair=(0.30, 0.16, 0.08), s=0.0), p3=dict(preset="woman3", brows=True, s=0.0),
        jon=dict(preset="man4", robe=(0.24, 0.36, 0.56), hair=(0.18, 0.11, 0.06), sash="gold", s=0.0), dav0=dict(preset="man4", robe=(0.44, 0.52, 0.32), hair=(0.42, 0.20, 0.09), beard=False, sash=(0.62, 0.22, 0.16), s=0.0), serv=dict(preset="man1", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", x=0.0, y=KY, vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), house=dict(kind="openhouse", x=0.0, y=0.70, vis=0.0, args=dict(w=3.1, d=2.2, h=1.80, hole=False)),
        bushA=dict(kind="tumbleweed", vis=0.0), bushB=dict(kind="tumbleweed", vis=0.0), wheat=dict(kind="field", vis=0.0, args=dict(w=4.0, d=1.6, count=420)),
        crown=dict(kind="crown", vis=0.0), cr1=dict(kind="crutch", vis=0.0, args=dict(h=0.46)), cr2=dict(kind="crutch", vis=0.0, args=dict(h=0.46)), cr3=dict(kind="crutch", vis=0.0, args=dict(h=0.46)), table=dict(kind="feast", vis=0.0, args=dict(L=2.7, h=0.50, w=0.50)), **{f"ch{i}": dict(kind="chair", vis=0.0) for i in range(4)},
        gleam=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.5, count=40, size=0.4)), hm1=dict(kind="helmet", vis=0.0), hm2=dict(kind="helmet", vis=0.0), band1=dict(kind="bandage", vis=0.0), band2=dict(kind="bandage", vis=0.0), horse=dict(kind="donkey", vis=0.0), staff=dict(kind="staff", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the new king is looking for them
        *place("0", "hall", "david", "g1", "g2", things=("crown", "hm1", "hm2")), *king("0", proud=0.4), *who("0", "g1", -0.52, -0.42, PI - 0.4), *who("0", "g2", 0.52, -0.42, PI + 0.4), *guards("0"), ("0.7", "david", dict(armR=(-1.45, 0.45), head=(0.05, 0, 0.2)), 0.3), ("1.5", "david", dict(armR=(-1.45, 0.10)), 0.4), ("2.3", "g1", dict(face=-0.35), 0.4), ("2.35", "g2", dict(face=0.35), 0.4),
        *place("m:every-0.15", "town", "p3", "serv", "nurse"), *thing("m:every-0.15", "h1", -0.95, 1.55, 0.1, 1.15), *thing("m:every-0.15", "h2", 1.05, 1.60, -0.1, 1.15), *who("m:every-0.15", "p3", -0.42, -0.15, 0.55), *who("m:every-0.15", "serv", 0.30, -0.10, -0.55), *who("m:every-0.15", "nurse", 0.95, 0.42, -0.6), ("m:every+0.2", "p3", dict(head=(0, 0, 0.5), arms=(-2.0, -0.50), sad=1.0), 0.35), ("m:every+0.5", "serv", dict(head=(0.05, 0, -0.5), sad=1.0), 0.35), *shake("m:every+1.0", "serv", 5, 0.25, 0.14),
        # one grandson
        *place("b1-0.10", "home", "boy", "nurse"), *thing("b1-0.10", "house", 0.0, 0.70), *who("b1-0.10", "boy", 0.05, -0.35, 0.0, s=1.0), *who("b1-0.10", "nurse", -0.62, 0.10, 0.4, joy=0.3), ("b1+0.7", "boy", dict(head=(0.0, 0.10, 0.2)), 0.4),
        ("m:five-0.05", "boy", dict(armR=(-2.5, 0.35), joy=0.9, head=(0, 0, 0)), 0.3), ("m:five+1.2", "boy", dict(armR=(-0.2, 0.2), joy=0.0, sad=1.0, head=(0.25, 0, 0)), 0.5), ("m:five+1.2", "nurse", dict(sad=1.0, arms=(-1.9, -0.45)), 0.4),
        # that same day
        *place("m:same-0.15", "town", "nurse", "boy"), *thing("m:same-0.15", "h1", -0.95, 1.55, 0.1, 1.15), *thing("m:same-0.15", "h2", 1.05, 1.60, -0.1, 1.15), *who("m:same-0.15", "nurse", -0.70, -0.20, PI2 - 0.30, lean=-0.14, arms=(-1.0, -0.22), sad=0.8), *thing("m:same-0.15", "boy", vis=1.0, x=0.0, y=0.0), *who("m:same-0.15", "boy", 0.0, -0.36, 0.0, s=0.62, sad=0.9, arms=(-1.0, 0.1)), ("m:same-0.14", "boy", dict(hold="nurse.robe", x=0.0, y=-0.36, z=0.42, face=PI2, lean=0.35), 0.04), ("m:same-0.10", "nurse", dict(x=0.35), 1.3), *[(f"m:same+{-0.05 + 0.17 * i:.2f}", "nurse", dict(z=0.09 if i % 2 == 0 else 0.0), 0.16) for i in range(8)],
        *place("m:same+1.25", "home", "boy", "nurse", things=("band1", "band2")), *thing("m:same+1.25", "house", 0.0, 0.70), ("m:same+1.25", "boy", dict(hold=None, lean=0.0), 0.04), *who("m:same+1.25", "boy", 0.12, -0.30, 0.0, s=1.0, kneel=0.75, sad=1.0, arms=(-0.7, 0.1), head=(0.30, 0, 0)), *thing("m:same+1.25", "band1", 0.02, -0.66, 0.0, 0.9, 0.0), *thing("m:same+1.25", "band2", 0.26, -0.66, 0.0, 0.9, 0.0), *who("m:same+1.25", "nurse", -0.58, -0.10, PI2 - 0.5, kneel=0.7, sad=0.8, armL=(-1.0, 0.0)),
        *place("m:never-0.12", "far", "mep", things=("cr1", "cr2")), *thing("m:never-0.12", "h1", 0.85, 1.75, -0.1, 1.05), *thing("m:never-0.12", "bushA", -1.05, 0.6), *thing("m:never-0.12", "bushB", 1.25, 0.45), *who("m:never-0.12", "mep", -0.42, -0.20, 0.35, sad=0.5, lean=-0.10, **ON), *crutches("m:never-0.12"), ("m:never+0.0", "mep", dict(x=0.05, y=-0.42), 2.2), *[(f"m:never+{0.0 + 0.37 * i:.2f}", "mep", dict(ry=0.0, lean=-0.18 if i % 2 else -0.06), 0.35) for i in range(6)],
        # hiding; a knock
        *place("b2-0.10", "home", "mep", things=("cr1", "cr2")), *thing("b2-0.10", "house", 0.0, 0.70, lit=0.6), *who("b2-0.10", "mep", -0.15, -0.05, PI2 - 0.55, sad=0.6, lean=-0.06, **ON), *crutches("b2-0.10"), ("b2+0.9", "mep", dict(head=(0.0, 0, 0.7)), 0.4), ("b2+1.7", "mep", dict(head=(0.0, 0, -0.6)), 0.5),
        *place("m:now-0.15", "home", "mep", "g1", "g2", things=("cr1", "cr2", "hm1", "hm2")), *thing("m:now-0.15", "house", -0.45, 0.70, lit=1.0), *who("m:now-0.15", "mep", -0.62, 0.02, PI2 - 0.35, sad=0.8, lean=0.05, **ON), *crutches("m:now-0.15"), *who("m:now-0.15", "g1", 1.75, 0.10, -PI2 + 0.25), *who("m:now-0.15", "g2", 1.95, 0.62, -PI2 + 0.25), *guards("m:now-0.15"), ("m:now-0.1", "g1", dict(x=0.62), 1.4), ("m:now+0.0", "g2", dict(x=0.98), 1.4), *hop("m:door-0.05", "mep", 1, 0.06, 0.10),
        # he bowed, and waited
        *place("b3-0.10", "hall", "david", "mep", "g1", "g2", things=("crown", "cr1", "cr2", "hm1", "hm2")), *king("b3-0.10"), *who("b3-0.10", "g1", -1.08, 0.25, 0.4), *who("b3-0.10", "g2", 1.08, 0.25, -0.4), *guards("b3-0.10"), *who("b3-0.10", "mep", 0.0, -0.75, PI, **ON), *thing("b3-0.10", "cr1", 0.52, -0.55, 0.3, 1.0, 0.030, rx=PI2), *thing("b3-0.10", "cr2", 0.72, -0.60, 0.5, 1.0, 0.030, rx=PI2), ("b3+0.0", "mep", dict(kneel=0.95, lean=-0.95, arms=(-1.3, 0.15), head=(0.2, 0, 0)), 0.9),
        *place("m:waited-0.15", "hall", "mep"), *who("m:waited-0.15", "mep", 0.0, -0.35, 0.15, kneel=0.95, lean=-0.18, sad=1.0, eyes=1.0, arms=(-1.05, -0.40), head=(0.12, 0, 0)), ("m:waited+0.75", "mep", dict(eyes=0.0, head=(-0.08, 0, 0.1)), 0.25),
        # don't be afraid
        *place("b4-0.10", "hall", "david", things=("crown",)), *king("b4-0.10", head=(0.12, 0, 0)), ("b4+0.7", "david", dict(joy=0.5), 0.6), ("m:dont-0.1", "david", dict(armR=(-1.3, 0.35), joy=0.8, head=(0.08, 0.08, 0)), 0.4),
        *place("m:father-0.15", "field", "dav0", "jon"), *thing("m:father-0.15", "wheat", 0.0, 1.55), *thing("m:father-0.15", "h2", 1.15, 2.7, 0.0, 1.1), *who("m:father-0.15", "dav0", -0.38, -0.30, 0.35, joy=1.0, armL=(-1.2, 0.75)), *who("m:father-0.15", "jon", 0.38, -0.30, -0.35, joy=1.0, armR=(-1.2, 0.75)), *hop("m:father+0.2", "dav0", 4, 0.06, 0.16), *hop("m:father+0.3", "jon", 4, 0.06, 0.16),
        *place("m:made-0.15", "field", "dav0", "jon", things=("gleam",)), *thing("m:made-0.15", "wheat", 0.0, 1.55), *thing("m:made-0.15", "h2", 1.15, 2.7, 0.0, 1.1), *who("m:made-0.15", "dav0", -0.44, -0.35, PI2 - 0.40, joy=0.6, armL=(-1.35, -0.02)), *who("m:made-0.15", "jon", 0.44, -0.35, -PI2 + 0.40, joy=0.6, armR=(-1.35, -0.02)), *thing("m:made-0.15", "gleam", 0.0, -0.3, 0.0, 0.8, 0.95, lit=0.6), *[(f"m:made+{0.2 + 0.2 * i:.1f}", n, {a: (-1.50 if i % 2 == 0 else -1.30, -0.02)}, 0.18) for i in range(6) for n, a in (("dav0", "armL"), ("jon", "armR"))],
        # everything is yours; my table
        *place("b5-0.10", "hall", "david", "mep", things=("crown", "cr1", "cr2")), *king("b5-0.10", False, -0.42, -0.25, PI2 - 0.55, joy=0.7, armL=(-0.9, 0.1)), *who("b5-0.10", "mep", 0.44, -0.30, -PI2 + 0.55, kneel=0.85, sad=0.5, arms=(-0.5, 0.2), head=(-0.25, 0, 0)), *thing("b5-0.10", "cr1", 0.95, -0.35, 0.3, 1.0, 0.030, rx=PI2), *thing("b5-0.10", "cr2", 1.10, -0.40, 0.5, 1.0, 0.030, rx=PI2), ("b5+0.2", "david", dict(armR=(-1.3, 0.85)), 0.5), ("b5+1.3", "david", dict(armL=(-1.35, 0.05), armR=(-1.35, 0.05)), 0.4), ("b5+1.8", "mep", dict(kneel=0.0, head=(0, 0, 0), sad=0.2), 0.8), ("b5+1.8", "crown", dict(z=1.235), 0.04),
        *place("m:eat-0.15", "plain", "david", "p1", "p2", "mep", things=("crown", "table", "ch0", "ch1", "ch2", "cr1", "cr2")), *table("m:eat-0.15", 0.0), *thing("m:eat-0.15", "ch3", vis=0.0, x=0.0, y=0.0), *king("m:eat-0.15", False, -0.62, 0.32, 0.25, joy=0.9, armL=(-1.25, 0.55), armR=(-0.4, 0.1)), *who("m:eat-0.15", "mep", 0.10, 0.40, -0.05, **ON), *crutches("m:eat-0.15"), *thing("m:eat-0.15", "ch0", -0.36, TY + 0.50, vis=0.0), *thing("m:eat-0.15", "ch1", -1.10, TY + 0.50, vis=0.0), *thing("m:eat-0.15", "ch2", 0.98, TY + 0.50, vis=0.0), *who("m:eat-0.15", "p1", -1.25, 0.10, 0.5, joy=0.6), *who("m:eat-0.15", "p2", 1.05, 0.10, -0.5, joy=0.6), ("m:eat+0.5", "mep", dict(head=(0.1, 0, 0.0)), 0.5), ("m:always-0.15", "david", dict(armL=(-1.4, 0.25), joy=1.0), 0.35), ("m:always+0.1", "mep", dict(head=(-0.05, 0, -0.6), sad=0.0), 0.4),
        # why me
        *place("b6-0.10", "plain", "mep", things=("cr1", "cr2")), *who("b6-0.10", "mep", 0.0, -0.45, 0.10, sad=0.9, **ON), *crutches("b6-0.10"), ("b6+0.1", "mep", dict(head=(-0.05, 0.12, 0)), 0.3), ("m:nobody-0.1", "mep", dict(head=(0.35, 0, 0), eyes=0.6), 0.45),
        # one more seat
        *place("b7-0.10", "plain", "david", "p1", "p2", "serv", things=("crown", "table", "ch0", "ch1", "ch2", "ch3")), *table("b7-0.10", 1.35), *family("b7-0.10"), *who("b7-0.10", "serv", 0.31, TY + 2.25, 0.0, arms=(-1.15, 0.05), joy=0.4), ("m:more-0.55", "ch3", dict(y=TY + 0.50), 0.85), ("m:more-0.55", "serv", dict(y=TY + 1.22), 0.85), ("m:more+0.5", "serv", dict(y=TY + 1.6), 0.5), ("m:more-0.3", "p2", dict(head=(0, 0, -0.6)), 0.3), ("m:more-0.2", "david", dict(head=(0, 0, 0.6)), 0.3),
        *place("m:right-0.15", "plain", "david", "p1", "p2", "mep", things=("crown", "table", "ch0", "ch1", "ch2", "ch3")), *table("m:right-0.15"), *family("m:right-0.15"), *who("m:right-0.15", "mep", 0.31, TY + 0.48, 0.0, sad=0.0, joy=0.4, **{**SEAT, "arms": (-0.9, 0.05)}), ("m:right+0.3", "p2", dict(armR=(-1.3, 0.30), head=(0, 0, -0.5), joy=1.0), 0.4), ("m:right+0.8", "david", dict(armL=(-1.3, 0.35), head=(0, 0, 0.5), joy=1.0), 0.4), ("m:right+1.3", "mep", dict(joy=1.0, head=(-0.1, 0.08, 0)), 0.4),
        # nobody sees your feet
        *place("b8-0.10", "plain", "david", "p1", "p2", "mep", things=("crown", "table", "ch0", "ch1", "ch2", "ch3", "cr1", "cr2")), *table("b8-0.10"), *family("b8-0.10"), *who("b8-0.10", "mep", 0.31, TY + 0.48, 0.0, joy=1.0, **{**SEAT, "arms": (-0.9, 0.05)}), *thing("b8-0.10", "cr1", 1.32, -0.42, 0.0, 1.0, 0.47, ry=0.20), *thing("b8-0.10", "cr2", 1.42, -0.38, 0.3, 1.0, 0.47, ry=0.26), *each_of(("p1", "david", "mep", "p2"), lambda i, n: [(f"b8+{0.4 + 0.33 * k + 0.1 * i:.2f}", n, dict(head=(-0.12 if k % 2 == 0 else 0.05, 0.06 if (k + i) % 2 else -0.06, (0.35, -0.3, 0.35, -0.35)[i] if k < 4 else 0.0)), 0.3) for k in range(8)]),
        # a seat at yours
        *place("b9-0.10", "plain", "pip", things=("ch0", "ch3")), *thing("b9-0.10", "ch0", -0.42, -0.10, 0.25, 1.0), *thing("b9-0.10", "ch3", vis=0.0, x=0.0, y=0.0), *pip("b9-0.10", 0.38, -0.40, -0.85, s=0.70), ("m:who+0.4", "pip", dict(face=-0.05, look=0.2), 0.4), *hop("m:who+0.9", "pip", 2, 0.05, 0.14),
    ],
    shots=[
        ("m:every-0.15", (0.0, 0.3, 0.86), -90, 6, 4.5, 45, 0.12),
        ("b1-0.10", (0.02, 0.0, 0.82), -90, 5, 4.2, 45, 0.10),
        ("m:same-0.15", (-0.12, 0.0, 0.66), -90, 6, 3.8, 45, 0.12),
        ("m:same+1.25", (-0.20, 0.0, 0.76), -90, 5, 4.0, 45, 0.06),
        ("m:never-0.12", (-0.12, -0.2, 0.52), -90, 8, 3.2, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.76), -90, 5, 4.2, 45, 0.08),
        ("m:now-0.15", (0.0, 0.0, 0.76), -90, 5, 3.9, 45, 0.10),
        ("b3-0.10", (0.10, 0.1, 0.84), -90, 5, 4.6, 45, 0.08),
        ("m:waited-0.15", (0.0, 0.1, 0.82), -90, 8, 5.0, 45, 0.08),
        ("b4-0.10", (0.0, -0.3, 0.56), -90, 6, 2.7, 46, 0.10),
        ("m:father-0.15", (0.0, 0.8, 1.06), -90, 3, 3.1, 45, 0.14),
        ("m:made-0.15", (0.0, 0.0, 0.84), -90, 4, 4.0, 45, 0.10),
        ("b5-0.10", (0.0, -0.3, 0.90), -90, 3, 3.0, 45, 0.10),
        ("m:eat-0.15", (0.06, 0.0, 0.80), -90, 5, 4.3, 45, 0.08),
        ("b6-0.10", (-0.08, 0.0, 0.88), -90, 6, 4.6, 45, 0.10),
        ("b7-0.10", (0.0, -0.4, 0.90), -90, 3, 3.0, 46, 0.12),
        ("m:right-0.15", (0.0, 0.0, 0.76), -90, 9, 5.4, 45, 0.10),
        ("b8-0.10", (0.10, -0.2, 0.78), -90, 5, 4.4, 45, 0.10),
        ("b9-0.10", (0.10, -0.3, 0.66), -90, 3, 4.8, 45, 0.16),
        (None, (0.0, -0.3, 0.52), -90, 8, 3.6, 45, 0.08),
    ],
    sfx=[("m:door-0.10", "knock.wav", 0.12), ("m:waited-0.5", "clonk.wav", 0.05), ("m:dont+0.0", "sparkle.wav", 0.08), ("m:made+0.1", "ding.wav", 0.08), ("m:more+0.25", "clonk.wav", 0.09), ("m:right-0.05", "sparkle.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

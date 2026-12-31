"""Little Lamb Stories EP73: the towel (John 13:1-17). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("loft", "lamp"), supper=("loft", "lamp", "tab"), road=("lane", "olvA"), out=())
WHO = ("jesus", "peter", "john", "andrew", "judas", "boy", "pip")
FEET = ("fA", "fB", "fC", "fP")
THINGS = FEET + ("towel", "bowl", "jug", "pour", "st1", "st2", "st3", "loafA", "cupA", "cupB", "purse", "gleam", "roomL", "sanA", "sanB", "pf")
place = places(SETS, WHO, THINGS)
SIT = dict(kneel=0.365, z=0.0)


def machinery(st, t):
    """Every pair of feet knows how clean it is: look = the left one, sad = the right one."""
    for n in FEET:
        c = st.state[n]
        if c["vis"] >= 0.5:
            st.P.foot_pose(st.A[n]["root"], c["look"], c["sad"])


def room(t, k=0.55, w="room"):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "lamp", 1.18, 1.10, 0.0, 1.0, 0.95) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04)]


def sits(t, n, st_, f, x, y, face=0.0, clean=0.0, d=0.31, **ch):
    """Somebody on a stool, with bare feet out in front."""
    return thing(t, st_, x, y + (0.02 if abs(face) < 1 else 0.0)) + who(t, n, x, y, face, **{**SIT, **ch}) + thing(t, f, x + d * math.sin(face), y - d * math.cos(face), face, 1.0, 0.018, look=clean, sad=clean)


def wash(t, f, d=1.2):
    return [(t, f, dict(look=1.0), d * 0.45), (f"{t}+{d * 0.5:.2f}", f, dict(sad=1.0), d * 0.45)]


def rub(t, n="jesus", k=6, a=(-1.05, -0.12), dt=0.18):
    """Two hands going back and forth."""
    return [(f"{t}+{dt * i:.2f}", n, dict(armL=(a[0] + (0.14 if i % 2 else 0.0), a[1]), armR=(a[0] + (0.0 if i % 2 else 0.14), a[1])), dt) for i in range(k)]


KN = dict(kneel=0.85, lean=-0.30)

EP = dict(
    slug="feet", title="HE PICKED UP A TOWEL", ref="John 13",
    verse=["\u201cYe also ought to wash", "one another\u2019s feet.\u201d"],
    verse_ref="JOHN 13:14 (KJV)",
    vo=dict(
        text=("Jesus knew it was his last night. And he got up from the table... and picked up a towel.\n"
              "The roads were dusty. Everybody wore sandals. And washing feet was a servant's job.\n"
              "But he poured some water in a bowl, got down on the floor, and started to wash. One after another.\n"
              "Peter pulled his feet away. \"No! You are never going to wash my feet!\"\n"
              "\"If I don't,\" said Jesus, \"then you're not with me.\" And Peter said, \"Then don't stop at my feet! Do my hands! And my head!\"\n"
              "Judas was there, too. Jesus knew that Judas was going to turn him in. And he washed those feet, too.\n"
              "Then he sat back down. \"You call me teacher. And I just washed your feet. So now, do it for each other.\"\n"
              "So whose feet would be the hardest for you?"),
        beats=["Jesus knew it was", "The roads were dusty.", "But he poured some", "Peter pulled his feet", "\"If I don't,\" said", "Judas was there, too.", "Then he sat back", "So whose feet would"],
        marks={"got": "And he got up", "towel": "a towel.", "wore": "Everybody wore", "job": "And washing", "servant": "servant's job", "down": "got down", "wash": "started to wash", "after": "One after", "no": "No!", "never": "You are never", "then": "then you're", "peter": "And Peter said", "hands": "Do my hands", "head": "And my head", "knew": "Jesus knew that", "those": "And he washed those", "teacher": "You call me", "just": "And I just", "each": "do it for", "whose": "whose feet", "hard": "the hardest"},
        hold=3.6),
    music=dict(sad="b5", resolve="b6"),
    endcard_at="b7-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("b1-0.10", "story", 0.04), ("m:job-0.12", "night", 0.04)],
    labels=[("m:servant-0.05", "b2-0.15", "SERVANT'S JOB")],
    clip_ok=[(n, "*") for n in THINGS + ("loft", "lamp", "tab", "lane", "olvA")], touch=[("jesus", "peter"), ("jesus", "john"), ("jesus", "judas"), ("john", "andrew")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), john=dict(preset="man4", robe=(0.36, 0.50, 0.40), brows=True, s=0.0), andrew=dict(preset="man1", robe=(0.62, 0.44, 0.26), brows=True, s=0.0),
        judas=dict(preset="man4", robe=(0.38, 0.30, 0.42), hair=(0.12, 0.08, 0.06), brows=True, s=0.0), boy=dict(preset="boy", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), tab=dict(kind="plaintable", vis=0.0, args=dict(L=2.0, w=0.52, h=0.50)), lane=dict(kind="lane", vis=0.0, args=dict(w=1.6)), olvA=dict(kind="olive", vis=0.0),
        fA=dict(kind="footpair", vis=0.0), fB=dict(kind="footpair", vis=0.0, args=dict(skin=(0.54, 0.36, 0.24))), fC=dict(kind="footpair", vis=0.0, args=dict(skin=(0.60, 0.41, 0.27))), fP=dict(kind="footpair", vis=0.0),
        towel=dict(kind="linen", vis=0.0), bowl=dict(kind="washbowl", vis=0.0), jug=dict(kind="jug", vis=0.0), pour=dict(kind="pour", vis=0.0), st1=dict(kind="stool", vis=0.0), st2=dict(kind="stool", vis=0.0), st3=dict(kind="stool", vis=0.0),
        loafA=dict(kind="loaf", vis=0.0), cupA=dict(kind="goblet", vis=0.0), cupB=dict(kind="goblet", vis=0.0), purse=dict(kind="purse", vis=0.0), sanA=dict(kind="sandals", vis=0.0), sanB=dict(kind="sandals", vis=0.0), pf=dict(kind="puffs", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.6, count=36, size=0.4)), roomL=dict(kind="glow", x=-0.60, y=-1.0, z=1.45, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # his last night: he got up, and picked up a towel
        *place("0", "supper", "jesus", "peter", "john", things=("roomL", "loafA", "cupA", "cupB")), *room("0"), *thing("0", "tab", 0.0, -0.42), *thing("0", "loafA", 0.02, -0.42, 0.0, 1.3, 0.592), *thing("0", "cupA", -0.50, -0.45, 0.0, 1.0, 0.579), *thing("0", "cupB", 0.52, -0.45, 0.0, 1.0, 0.579), *who("0", "jesus", 0.0, 0.05, 0.0, head=(0.08, 0, 0), **SIT), *who("0", "peter", -0.70, 0.10, 0.45, **SIT), *who("0", "john", 0.70, 0.10, -0.45, **SIT), ("0.9", "jesus", dict(head=(0.0, 0, 0.45)), 0.5), ("1.7", "jesus", dict(head=(0.0, 0, -0.45)), 0.5),
        ("m:got-0.05", "jesus", dict(kneel=0.0, z=0.0, head=(0, 0, 0)), 0.6), ("m:got+0.5", "peter", dict(head=(-0.2, 0, 0.5)), 0.35), ("m:got+0.6", "john", dict(head=(-0.2, 0, -0.5)), 0.35),
        *place("m:towel-0.65", "room", "jesus", things=("roomL", "towel", "bowl", "jug")), *room("m:towel-0.65", 0.7), *thing("m:towel-0.65", "bowl", 0.62, -0.05, 0.0, 1.0), *who("m:towel-0.65", "jesus", 0.0, -0.35, 0.10, armR=(-0.4, 0.2)), *held("m:towel-0.65", "towel", "jesus.L", 0.0, -0.02, 0.0, 1.0), ("m:towel-0.5", "jesus", dict(armL=(-1.55, 0.10)), 0.35), ("m:towel+0.1", "jesus", dict(head=(0.12, 0, 0.25)), 0.4),
        # dusty roads, sandals
        *place("b1-0.10", "road", "john", "andrew", things=("fA", "fB", "sanA", "sanB")), *thing("b1-0.10", "lane", 0.0, 1.2), *thing("b1-0.10", "olvA", -1.35, 2.4, 0.0, 1.3), *who("b1-0.10", "john", -0.34, 0.75, 0.0, z=0.10), *who("b1-0.10", "andrew", 0.36, 1.05, 0.0, z=0.10), *thing("b1-0.10", "fA", -0.34, 0.60, 0.0, 1.0, 0.03), *thing("b1-0.10", "fB", 0.36, 0.90, 0.0, 1.0, 0.03), *thing("b1-0.10", "sanA", -0.34, 0.545, 0.0, 1.06), *thing("b1-0.10", "sanB", 0.36, 0.845, 0.0, 1.06),
        *[k for n, y0 in (("john", 0.75), ("fA", 0.60), ("sanA", 0.545), ("andrew", 1.05), ("fB", 0.90), ("sanB", 0.845)) for k in ((f"b1-0.05", n, dict(y=y0 - 1.15), 4.0),)], *[(f"b1+{0.30 * i:.2f}", n, dict(z=(0.13 if n in ("john", "andrew") else 0.06 if n[0] == "f" else 0.03) if i % 2 == 0 else (0.10 if n in ("john", "andrew") else 0.03 if n[0] == "f" else 0.0)), 0.28) for i in range(13) for n in ("john", "andrew", "fA", "fB", "sanA", "sanB")],
        *place("m:job-0.12", "room", "peter", "john", "andrew", things=("roomL", "bowl", "towel")), *room("m:job-0.12"), *thing("m:job-0.12", "bowl", 0.0, -0.62, 0.0, 1.05), *thing("m:job-0.12", "towel", 0.36, -0.58, 0.3, 0.9, 0.36), *who("m:job-0.12", "peter", -0.70, -0.05, 0.40, head=(0.25, 0, 0.2)), *who("m:job-0.12", "john", 0.0, 0.12, 0.0, head=(0.35, 0, 0)), *who("m:job-0.12", "andrew", 0.70, -0.05, -0.40, head=(0.25, 0, -0.2)), ("m:servant+0.1", "peter", dict(head=(-0.1, 0, -0.9), face=-0.2), 0.35), ("m:servant+0.35", "andrew", dict(head=(-0.1, 0, 0.9), face=0.2), 0.35), ("m:servant+0.6", "john", dict(head=(-0.5, 0, 0)), 0.35),
        # water, down on the floor, and one after another
        *place("b2-0.10", "room", "jesus", things=("roomL", "bowl", "jug", "pour", "towel")), *room("b2-0.10", 0.7), *thing("b2-0.10", "bowl", 0.25, -0.55, 0.0, 1.15), *who("b2-0.10", "jesus", -0.32, -0.40, PI2 - 0.35, armL=(-1.35, 0.0), armR=(-0.8, 0.2), head=(0.2, 0, 0)), *held("b2-0.10", "jug", "jesus.L", 0.03, -0.03, 0.0, 1.0), *held("b2-0.10", "towel", "jesus.R", 0.0, 0.0, 0.0, 0.8), ("b2-0.05", "jug", dict(ry=1.15), 0.35), ("b2+0.35", "pour", dict(vis=1.0, x=0.12, y=-0.50, z=0.68, s=1.0, sz=0.01), 0.04), ("b2+0.38", "pour", dict(sz=0.55), 0.18), ("m:down-0.55", "pour", dict(vis=0.0), 0.04), ("m:down-0.5", "jug", dict(ry=0.0), 0.3),
        *place("m:down-0.12", "room", "jesus", "john", things=("roomL", "bowl", "st1", "fA", "towel")), *room("m:down-0.12", 0.7), *sits("m:down-0.12", "john", "st1", "fA", 0.62, -0.30, -PI2 + 0.30), *thing("m:down-0.12", "bowl", 0.24, -0.52, 0.0, 0.0), *thing("m:down-0.12", "bowl", 0.30, -0.80, 0.0, 0.9), *who("m:down-0.12", "jesus", -0.52, -0.45, PI2 - 0.10, armR=(-0.6, 0.15)), *held("m:down-0.12", "towel", "jesus.R", 0.0, 0.0, 0.0, 0.7), ("m:down+0.15", "jesus", dict(kneel=0.85, x=-0.32), 0.75), ("m:wash-0.2", "jesus", dict(lean=-0.30, arms=(-1.05, -0.12), head=(0.10, 0, 0)), 0.4), ("m:wash-0.1", "towel", dict(vis=0.0), 0.04), *rub("m:wash+0.2", k=8), ("m:wash+0.3", "fA", dict(look=1.0), 0.6), ("m:wash+0.9", "fA", dict(sad=1.0), 0.6), ("m:wash+0.5", "john", dict(joy=0.5, head=(0.2, 0, 0)), 0.4),
        *place("m:after-0.12", "room", "john", "andrew", "peter", things=("roomL", "fA", "fB", "fC", "st1", "st2", "st3")), *room("m:after-0.12", 0.8), *sits("m:after-0.12", "john", "st1", "fA", -0.70, -0.10, 0.0, 1.0, joy=0.7), *sits("m:after-0.12", "andrew", "st2", "fB", 0.0, -0.10), *sits("m:after-0.12", "peter", "st3", "fC", 0.70, -0.10), ("m:after+0.35", "fB", dict(look=1.0), 0.35), ("m:after+0.75", "fB", dict(sad=1.0), 0.35), ("m:after+1.0", "andrew", dict(joy=0.8, head=(0.2, 0, 0)), 0.3), ("m:after+1.2", "peter", dict(head=(0.25, 0, 0.45)), 0.35), ("m:after+0.3", "john", dict(head=(0.1, 0, -0.45)), 0.35),
        # Peter pulled his feet away
        *place("b3-0.10", "room", "jesus", "peter", things=("roomL", "bowl", "st1", "fP")), *room("b3-0.10", 0.75), *sits("b3-0.10", "peter", "st1", "fP", 0.55, -0.30, -PI2 + 0.40), *thing("b3-0.10", "bowl", 0.26, -0.80, 0.0, 0.9), *who("b3-0.10", "jesus", -0.46, -0.45, PI2 - 0.20, arms=(-1.0, -0.10), **KN), ("b3+0.35", "fP", dict(x=0.52, y=-0.29, s=0.8), 0.14), ("b3+0.4", "peter", dict(lean=0.18, arms=(-2.0, 0.6), head=(-0.1, 0, 0), sad=0.4), 0.2), ("b3+0.7", "jesus", dict(lean=0.0, arms=(-0.5, 0.15), head=(-0.15, 0, 0)), 0.4),
        *place("m:no-0.12", "room", "peter", things=("roomL", "st1")), *room("m:no-0.12", 0.75), *thing("m:no-0.12", "st1", 0.0, -0.18), *who("m:no-0.12", "peter", 0.0, -0.20, -0.35, arms=(-1.35, -0.38), sad=0.4, **SIT), ("m:no+0.0", "peter", dict(kneel=0.16), 0.10), ("m:no+0.12", "peter", dict(kneel=0.365), 0.10), *shake("m:never+0.0", "peter", 11, 0.32, 0.15),
        # "If I don't, then you're not with me."
        *place("b4-0.10", "room", "jesus", "peter", things=("roomL", "st1")), *room("b4-0.10", 0.75), *thing("b4-0.10", "st1", 0.55, -0.30), *who("b4-0.10", "peter", 0.55, -0.30, -PI2 + 0.40, arms=(-1.35, -0.38), sad=0.5, **SIT), *who("b4-0.10", "jesus", -0.46, -0.40, PI2 - 0.45, kneel=0.85, arms=(-0.6, 0.2), head=(-0.15, 0, 0)), ("b4+0.5", "jesus", dict(armL=(-1.2, 0.15)), 0.4), ("m:then+0.2", "peter", dict(arms=(-0.4, 0.2), head=(0.15, 0, 0), sad=0.9), 0.5),
        *place("m:peter-0.12", "room", "jesus", "peter", things=("roomL", "st1", "bowl", "fP")), *room("m:peter-0.12", 0.75), *sits("m:peter-0.12", "peter", "st1", "fP", 0.55, -0.30, -PI2 + 0.40, d=0.05), *thing("m:peter-0.12", "bowl", 0.10, -0.86, 0.0, 0.9), *who("m:peter-0.12", "jesus", -0.52, -0.45, PI2 - 0.35, kneel=0.85, arms=(-0.5, 0.2)), ("m:peter+0.75", "peter", dict(lean=-0.10, joy=0.5), 0.15), ("m:peter+0.8", "fP", dict(x=0.55 - 0.30 * math.cos(0.40), y=-0.30 - 0.30 * math.sin(0.40) - 0.02), 0.15), ("m:hands-0.05", "peter", dict(arms=(-1.75, 0.10), kneel=0.16), 0.15), ("m:hands+0.12", "peter", dict(kneel=0.365), 0.12), *[(f"m:hands+{0.3 + 0.13 * i:.2f}", "peter", dict(arms=(-1.75 if i % 2 else -1.5, 0.10)), 0.12) for i in range(8)], ("m:head-0.05", "peter", dict(lean=-0.50, head=(0.55, 0, 0), arms=(0.4, 0.35)), 0.25), ("m:hands+0.4", "jesus", dict(joy=0.9), 0.4), *nod("m:head+0.35", "jesus", 5, 0.10, 0.13),
        # Judas was there, too
        *place("b5-0.10", "room", "judas", things=("roomL", "st1", "purse", "fC")), *room("b5-0.10", 0.40), *sits("b5-0.10", "judas", "st1", "fC", 0.0, -0.15, 0.10, sad=0.4), *held("b5-0.10", "purse", "judas.R", 0.0, -0.04, -0.04, 1.1), ("b5-0.05", "judas", dict(armR=(-1.2, -0.20)), 0.04), ("b5+0.9", "judas", dict(head=(0.05, 0, 0.6)), 0.6), ("b5+1.8", "judas", dict(head=(0.25, 0, -0.1)), 0.6),
        *place("m:knew-0.12", "room", "judas", "jesus", things=("roomL", "st1", "fC", "bowl")), *room("m:knew-0.12", 0.45), *sits("m:knew-0.12", "judas", "st1", "fC", 0.55, -0.30, -PI2 + 0.40, sad=0.5, head=(0.2, 0, -0.5)), *thing("m:knew-0.12", "bowl", 0.26, -0.82, 0.0, 0.9), *who("m:knew-0.12", "jesus", -0.50, -0.45, PI2 - 0.25, kneel=0.85, arms=(-0.5, 0.2), sad=0.5, head=(-0.10, 0, 0)),
        ("m:those-0.1", "jesus", dict(lean=-0.30, arms=(-1.05, -0.12), x=-0.42, head=(0.10, 0, 0)), 0.5), *rub("m:those+0.45", k=9), *wash("m:those+0.5", "fC", 1.5), ("m:those+1.2", "judas", dict(head=(0.35, 0, 0)), 0.6),
        # do it for each other
        *place("b6-0.10", "supper", "jesus", "peter", "john", things=("roomL", "loafA", "cupA", "cupB")), *room("b6-0.10", 0.7), *thing("b6-0.10", "tab", 0.0, -0.42), *thing("b6-0.10", "loafA", 0.02, -0.42, 0.0, 1.3, 0.592), *thing("b6-0.10", "cupA", -0.50, -0.45, 0.0, 1.0, 0.579), *thing("b6-0.10", "cupB", 0.52, -0.45, 0.0, 1.0, 0.579), *who("b6-0.10", "jesus", 0.0, 0.05, 0.0), *who("b6-0.10", "peter", -0.70, 0.10, 0.75, **SIT), *who("b6-0.10", "john", 0.70, 0.10, -0.75, **SIT), ("b6+0.0", "jesus", dict(**SIT), 0.6), ("m:teacher-0.1", "jesus", dict(armR=(-1.15, 0.30), head=(0, 0, 0.35)), 0.4), ("m:just-0.1", "jesus", dict(armL=(-1.15, 0.30), head=(0, 0, -0.35)), 0.4),
        *place("m:each-0.85", "room", "john", "andrew", things=("roomL", "st1", "fP", "bowl", "gleam", "towel")), *room("m:each-0.85", 0.85), *sits("m:each-0.85", "andrew", "st1", "fP", 0.55, -0.30, -PI2 + 0.40, joy=0.8, head=(0.15, 0, 0)), *thing("m:each-0.85", "bowl", 0.26, -0.82, 0.0, 0.9), *who("m:each-0.85", "john", -0.42, -0.45, PI2 - 0.25, joy=0.7, arms=(-1.05, -0.12), **KN), *rub("m:each-0.7", "john", 12), *wash("m:each-0.5", "fP", 1.6), *thing("m:each-0.85", "gleam", 0.0, -0.2, 0.0, 1.2, 1.2, lit=0.4), ("m:each-0.85", "towel", dict(vis=0.0), 0.04),
        # whose feet would be the hardest for you?
        *place("b7-0.10", "room", "pip", things=("roomL", "bowl", "towel")), *room("b7-0.10", 0.8), *thing("b7-0.10", "bowl", 0.44, -0.40, 0.0, 1.05), *thing("b7-0.10", "towel", -0.52, -0.25, 0.2, 0.95, 0.36), *pip("b7-0.10", -0.05, -0.38, PI2 - 0.5, s=0.72, look=0.6), ("m:whose+0.2", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:hard+0.2", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:towel-0.65", (0.0, -0.1, 0.82), -90, 6, 4.9, 45, 0.10),
        ("b1-0.10", (0.10, -0.2, 0.84), -90, 4, 3.9, 45, 0.08),
        ("m:job-0.12", (0.0, 0.0, 0.42), -90, 6, 3.6, 45, 0.05),
        ("b2-0.10", (0.0, -0.1, 0.70), -90, 9, 4.8, 45, 0.08),
        ("m:down-0.12", (0.0, -0.3, 0.66), -90, 10, 3.8, 45, 0.08),
        ("m:after-0.12", (0.05, -0.4, 0.56), -90, 9, 4.0, 45, 0.12),
        ("b3-0.10", (0.0, -0.2, 0.52), -90, 11, 4.8, 45, 0.06),
        ("m:no-0.12", (0.02, -0.4, 0.60), -90, 8, 4.4, 45, 0.06),
        ("b4-0.10", (0.0, -0.2, 0.76), -90, 3, 2.7, 45, 0.08),
        ("m:peter-0.12", (0.02, -0.3, 0.66), -90, 5, 3.9, 45, 0.10),
        ("b5-0.10", (0.0, -0.4, 0.58), -90, 8, 4.4, 45, 0.06),
        ("m:knew-0.12", (0.0, -0.2, 0.66), -90, 4, 3.0, 45, 0.10),
        ("b6-0.10", (0.02, -0.4, 0.56), -90, 8, 4.2, 45, 0.16),
        ("m:each-0.85", (0.0, -0.1, 0.80), -90, 6, 4.8, 45, 0.10),
        ("b7-0.10", (0.02, -0.4, 0.58), -90, 8, 4.2, 45, 0.08),
        (None, (0.04, -0.3, 0.48), -90, 9, 3.7, 45, 0.08),
    ],
    sfx=[("m:towel-0.5", "puff.wav", 0.05), ("m:job-0.05", "boing.wav", 0.04), ("b2+0.35", "pour_oil.wav", 0.10), ("m:wash+0.2", "splash.wav", 0.04), ("m:after+0.35", "squeak.wav", 0.05), ("m:after+0.75", "squeak.wav", 0.05), ("b3+0.35", "zip-up.wav", 0.07), ("m:peter+0.78", "boing.wav", 0.06), ("m:hands-0.05", "boing.wav", 0.05), ("m:head-0.05", "boing.wav", 0.06), ("m:those+0.6", "splash.wav", 0.03), ("m:each-0.5", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

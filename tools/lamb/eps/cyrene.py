"""Little Lamb Stories EP163: Simon of Cyrene carries the cross (Mark 15:21, Luke 23:26). Family-friendly: tired, never hurt; Simon with dignity."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("plA", "plB", "rkA"), gate=("gt",), street=("hsA", "hsB"), out=())
WHO = ("sim", "jes", "sA", "sB", "bA", "bB", "w1", "w2", "pip")
THINGS = ("crs", "sck", "sgn", "crwA", "stf", "gl", "hlA", "hlB", "spA", "spB")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    """The people in the street shift from foot to foot."""
    if st.state["crwA"]["vis"] > 0.5:
        st.P.guests_pose(st.A["crwA"]["root"], t, 0.12)


def road(t):
    return thing(t, "plA", -1.25, 1.6, 0.0, 1.25) + thing(t, "plB", 1.35, 2.4, 0.8, 1.45) + thing(t, "rkA", 0.9, 3.0, 0.4, 1.2)


def street(t):
    return thing(t, "hsA", -1.15, 2.9, 0.15, 1.5) + thing(t, "hsB", 1.20, 3.1, -0.15, 1.6)


def carry(t, n, x, y=0.0, s=0.94, face=PI2 - 0.85, **ch):
    """One man with the big cross over his shoulder; the long end drags behind him."""
    return who(t, n, x, y, face, **{**dict(s=s, lean=0.14, armR=(-2.0, 0.75), armL=(-0.75, 0.0), head=(0.12, 0, 0)), **ch}) + thing(t, "crs", x + 0.24, y + 0.30, 0.0, 0.95, 0.98, ry=1.02)


def walk(t, n, x, d):
    return [(t, n, dict(x=x), d), (t, "crs", dict(x=x + 0.24), d)]


EP = dict(
    slug="cyrene", title="HE WAS JUST WALKING BY", ref="Luke 23",
    verse=["\u201c\u2026they laid hold upon one Simon,", "a Cyrenian\u2026 and on him they laid the cross,", "that he might bear it after Jesus.\u201d"],
    verse_ref="LUKE 23:26 (KJV)",
    vo=dict(
        text=("He was just walking by.\n"
              "His name was Simon. And he came from Africa, from a city called Cyrene. And he was on his way into town.\n"
              "And the street was full of people. And soldiers. And in the middle, there was a man with a big, heavy cross.\n"
              "It was Jesus. And he was so tired.\n"
              "And the soldiers looked around. And they pointed. \"You! You carry it!\"\n"
              "He didn't ask for this. He was just there.\n"
              "But he picked it up. And he walked. Right behind Jesus.\n"
              "And the Bible remembers his name. And even the names of his two boys. Alexander, and Rufus.\n"
              "A whole city was watching that day. And one man helped to carry.\n"
              "So who's carrying something heavy... right next to you?"),
        beats=["He was just walking", "His name was Simon.", "And the street was", "It was Jesus. And", "And the soldiers looked", "He didn't ask for", "But he picked it", "And the Bible remembers", "A whole city was", "So who's carrying something"],
        marks={"name": "His name was Simon", "afr": "And he came from Africa", "way": "And he was on his way", "sold": "And soldiers", "mid": "And in the middle", "jesus": "It was Jesus", "tired": "And he was so tired", "point": "And they pointed", "you": "\"You!", "ask": "He didn't ask", "just": "He was just there", "pick": "But he picked", "walk": "And he walked", "behind": "Right behind", "bible": "And the Bible", "boys": "And even the names", "alex": "Alexander", "ruf": "and Rufus", "city": "A whole city", "one": "And one man", "who": "So who's carrying", "next": "right next to you"},
        hold=3.6),
    music=dict(sad="m:mid", resolve="m:pick"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b7-0.10", "story", 0.04), ("b8-0.10", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    tags=[("m:name-0.05", "m:way-0.15", "sim", "SIMON", 48), ("m:alex-0.05", "b8-0.15", "bA", "ALEXANDER", 36), ("m:ruf-0.05", "b8-0.15", "bB", "RUFUS", 36)],
    clip_ok=[(n, "*") for n in THINGS + ("plA", "plB", "rkA", "gt", "hsA", "hsB")],
    touch=[("sim", "bA"), ("sim", "bB")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        sim=dict(preset="man4", robe=(0.82, 0.54, 0.16), skin=(0.34, 0.21, 0.14), hair=(0.06, 0.04, 0.03), brows=True, sash=(0.14, 0.36, 0.32), s=0.0), jes=dict(preset="jesus", s=0.0), sA=dict(preset="soldier", brows=True, s=0.0), sB=dict(preset="soldier", brows=True, s=0.0), bA=dict(preset="boy", h=0.80, robe=(0.20, 0.44, 0.52), skin=(0.36, 0.22, 0.15), hair=(0.06, 0.04, 0.03), brows=True, s=0.0), bB=dict(preset="boy", h=0.66, robe=(0.66, 0.26, 0.22), skin=(0.34, 0.21, 0.14), hair=(0.06, 0.04, 0.03), brows=True, s=0.0), w1=dict(preset="woman1", robe=(0.42, 0.34, 0.52), brows=True, s=0.0), w2=dict(preset="man2", robe=(0.36, 0.44, 0.34), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        plA=dict(kind="palm", vis=0.0), plB=dict(kind="palm", vis=0.0), rkA=dict(kind="rocks", vis=0.0), gt=dict(kind="citygate", vis=0.0), hsA=dict(kind="house", vis=0.0), hsB=dict(kind="house", vis=0.0),
        crs=dict(kind="carrycross", vis=0.0), sck=dict(kind="sack", vis=0.0), sgn=dict(kind="signpost", vis=0.0, args=dict(text="CYRENE", size=0.13, col=(0.05, 0.02, 0.01))), crwA=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)), stf=dict(kind="staff", vis=0.0), hlA=dict(kind="helmet", vis=0.0), hlB=dict(kind="helmet", vis=0.0), spA=dict(kind="spear", vis=0.0), spB=dict(kind="spear", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=7.0, r=0.6, count=70, size=0.4)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he was just walking by
        *place("0", "road", "sim", things=("stf",)), *road("0"), *who("0", "sim", -0.55, 0.0, PI2 - 0.65, s=1.0, joy=0.6), *held("0", "stf", "sim.R", 0.0, -0.05, 0.10, 1.0), ("0.05", "sim", dict(x=0.35), 2.0),
        # Simon, from Africa, from a city called Cyrene
        *place("b1-0.10", "road", "sim", things=("sgn", "stf")), *road("b1-0.10"), *thing("b1-0.10", "sgn", 0.62, 0.45, -0.1, 1.15), *who("b1-0.10", "sim", -0.32, 0.0, 0.0, s=1.0, joy=0.5), *held("b1-0.10", "stf", "sim.L", 0.0, -0.05, 0.10, 1.0), ("m:name-0.05", "sim", dict(armR=(-2.4, 0.3), joy=1.0), 0.3), ("m:afr+0.2", "sim", dict(armR=(-1.5, 0.75)), 0.35),
        *place("m:way-0.12", "gate", "sim", things=("stf",)), *thing("m:way-0.12", "gt", 0.0, 1.9, 0.0, 1.15), *who("m:way-0.12", "sim", 0.0, -0.75, PI, s=0.96), *held("m:way-0.12", "stf", "sim.R", 0.0, -0.05, 0.10, 1.0), ("m:way-0.05", "sim", dict(y=1.0), 2.6),
        # the street was full of people, and soldiers; and in the middle a man with a cross
        *place("b2-0.10", "street", "sA", "sB", things=("crwA", "hlA", "hlB", "spA", "spB")), *street("b2-0.10"), *held("b2-0.10", "hlA", "sA.robe", 0.0, 0.0, 1.205, 1.0), *held("b2-0.10", "hlB", "sB.robe", 0.0, 0.0, 1.205, 1.0), *held("b2-0.10", "spA", "sA.L", 0.0, -0.04, 0.05, 0.95), *held("b2-0.10", "spB", "sB.R", 0.0, -0.04, 0.05, 0.95), *thing("b2-0.10", "crwA", 0.0, 0.35, 0.0, 1.0), ("b2-0.10", "sA", dict(s=0.0), 0.02), *who("m:sold-0.12", "sA", -1.3, -0.25, PI2 - 0.5, s=0.92), *who("m:sold-0.12", "sB", 1.3, -0.25, -PI2 + 0.5, s=0.92), ("m:sold-0.05", "sA", dict(x=-0.62), 0.6), ("m:sold-0.05", "sB", dict(x=0.62), 0.6),
        *place("m:mid-0.12", "street", "jes", "w1", "w2", things=("crs", "crwA")), *street("m:mid-0.12"), *thing("m:mid-0.12", "crwA", 0.0, 1.25, 0.0, 1.0), *carry("m:mid-0.12", "jes", -0.10, sad=0.6), *walk("m:mid-0.05", "jes", 0.42, 3.4), ("m:mid-0.12", "w1", dict(s=0.0), 0.02),
        # it was Jesus. And he was so tired
        *place("b3-0.10", "street", "jes", things=("crs", "crwA")), *street("b3-0.10"), *thing("b3-0.10", "crwA", 0.0, 1.35, 0.0, 1.0), *carry("b3-0.10", "jes", 0.0, s=1.0, sad=0.8, face=0.45), ("m:tired-0.05", "jes", dict(kneel=0.55, head=(0.34, 0, 0), eyes=1.0), 0.8), ("m:tired-0.05", "crs", dict(z=0.76, ry=1.20), 0.8),
        # the soldiers looked around. And they pointed: you!
        *place("b4-0.10", "street", "sA", "sB", things=("crwA", "hlA", "hlB", "spA", "spB")), *street("b4-0.10"), *held("b4-0.10", "hlA", "sA.robe", 0.0, 0.0, 1.205, 1.0), *held("b4-0.10", "hlB", "sB.robe", 0.0, 0.0, 1.205, 1.0), *held("b4-0.10", "spA", "sA.L", 0.0, -0.04, 0.05, 0.95), *held("b4-0.10", "spB", "sB.R", 0.0, -0.04, 0.05, 0.95), *thing("b4-0.10", "crwA", 0.0, 1.25, 0.0, 1.0), *who("b4-0.10", "sA", -0.36, 0.0, 0.0, s=0.98, head=(0, 0, 0.7)), *who("b4-0.10", "sB", 0.40, 0.10, 0.0, s=0.94, head=(0, 0, -0.7)), ("b4+0.7", "sA", dict(head=(0, 0, -0.6)), 0.35), ("b4+0.8", "sB", dict(head=(0, 0, 0.6)), 0.35), ("m:point-0.05", "sA", dict(head=(0, 0, 0), armR=(-1.55, -0.05)), 0.22), ("m:point+0.1", "sB", dict(head=(0, 0, 0), armL=(-1.55, -0.05)), 0.22),
        *place("m:you-0.12", "street", "sim", "w1", "w2", things=("crwA",)), *street("m:you-0.12"), *thing("m:you-0.12", "crwA", 0.0, 1.15, 0.0, 1.0), *who("m:you-0.12", "sim", 0.0, 0.0, 0.0, s=1.0), *who("m:you-0.12", "w1", -0.66, 0.25, PI2 - 0.4, s=0.90, head=(0, 0, 0)), *who("m:you-0.12", "w2", 0.66, 0.25, -PI2 + 0.4, s=0.90), ("m:you+0.25", "sim", dict(armL=(-1.95, -0.24), head=(-0.08, 0, 0)), 0.2), ("m:you+0.6", "w1", dict(x=-0.86), 0.4), ("m:you+0.6", "w2", dict(x=0.86), 0.4),
        # he didn't ask for this. He was just there
        *place("b5-0.10", "street", "sim", things=("crwA",)), *street("b5-0.10"), *thing("b5-0.10", "crwA", 0.0, 1.35, 0.0, 1.0), *who("b5-0.10", "sim", 0.0, 0.0, 0.0, s=1.06, arms=(-0.55, 0.4), head=(0, 0, 0.45)), ("m:ask+0.7", "sim", dict(head=(0, 0, -0.45)), 0.4), ("m:just-0.05", "sim", dict(head=(0.12, 0, 0), arms="down"), 0.35),
        # but he picked it up, and he walked, right behind Jesus
        *place("b6-0.10", "street", "sim", "jes", things=("crs", "crwA")), *street("b6-0.10"), *thing("b6-0.10", "crwA", 0.0, 1.35, 0.0, 1.0), *who("b6-0.10", "jes", 0.78, 0.05, -PI2 + 0.6, s=0.94, lean=0.06), *who("b6-0.10", "sim", -0.12, 0.0, PI2 - 0.85, s=0.98, kneel=0.5, armR=(-2.0, 0.75), armL=(-0.75, 0.0)), *thing("b6-0.10", "crs", 0.12, 0.30, 0.0, 0.95, 0.62, ry=1.32), ("m:pick+0.2", "sim", dict(kneel=0.0, lean=0.12), 0.6), ("m:pick+0.2", "crs", dict(z=0.98, ry=1.02), 0.6), ("m:walk-0.1", "jes", dict(face=PI2 - 0.6), 0.35), *walk("m:walk+0.1", "sim", 0.02, 3.0), ("m:walk+0.1", "jes", dict(x=0.96), 3.0),
        # the Bible remembers his name, and the names of his two boys
        *place("b7-0.10", "road", "sim", "bA", "bB", things=("gl",)), *road("b7-0.10"), *thing("b7-0.10", "gl", 0.0, 0.2, 0.0, 0.7, 0.8), *who("b7-0.10", "sim", 0.0, 0.15, 0.0, s=1.0, joy=0.8), *who("b7-0.10", "bA", -0.62, -0.10, 0.2, s=0.96, joy=1.0), *who("b7-0.10", "bB", 0.60, -0.12, -0.2, s=0.96, joy=1.0), *hop("m:alex+0.0", "bA", 1, 0.10), *hop("m:ruf+0.0", "bB", 1, 0.10), ("m:alex-0.05", "bA", dict(armL=(-2.4, 0.3)), 0.25), ("m:ruf-0.05", "bB", dict(armR=(-2.4, 0.3)), 0.25),
        # a whole city was watching. And one man helped to carry
        *place("b8-0.10", "gate", "sim", "jes", things=("crs", "crwA")), *thing("b8-0.10", "gt", 0.0, 3.2, 0.0, 1.35), *thing("b8-0.10", "crwA", 0.0, 1.05, 0.0, 1.0), *carry("b8-0.10", "sim", -0.30, s=0.96), *walk("b8-0.05", "sim", 0.05, 5.0), *who("b8-0.10", "jes", 0.62, 0.02, PI2 - 0.6, s=0.94, lean=0.06), ("b8-0.05", "jes", dict(x=0.97), 5.0),
        # who's carrying something heavy, right next to you?
        *place("b9-0.10", "road", "sim", "pip", things=("sck",)), *road("b9-0.10"), *who("b9-0.10", "sim", -0.42, 0.05, 0.35, joy=0.5), *pip("b9-0.10", 0.38, -0.28, -0.7, s=0.74), *thing("b9-0.10", "sck", 0.40, -0.10, 1.30, 0.72, 0.60, rx=1.45), ("m:who+0.5", "pip", dict(face=0.0), 0.35), *nod("m:next+0.1", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.94), -90, 5, 4.2, 45, 0.05),
        ("m:way-0.12", (0.10, 0.0, 0.96), -90, 5, 4.3, 45, 0.05),
        ("b2-0.10", (0.0, 0.3, 1.12), -90, 5, 5.8, 45, 0.05),
        ("m:mid-0.12", (0.0, 0.1, 0.90), -90, 8, 4.8, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.90), -90, 6, 5.6, 45, 0.04),
        ("b4-0.10", (0.05, 0.0, 0.90), -90, 5, 4.2, 45, 0.05),
        ("m:you-0.12", (0.0, 0.0, 0.96), -90, 4, 3.8, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.96), -90, 4, 4.2, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 1.02), -90, 4, 3.5, 45, 0.05),
        ("b7-0.10", (0.05, 0.0, 0.88), -90, 6, 5.6, 45, 0.04),
        ("b8-0.10", (0.0, 0.0, 0.90), -90, 5, 4.4, 45, 0.05),
        ("b9-0.10", (0.0, 0.2, 1.02), -90, 9, 6.0, 45, 0.04),
        (None, (0.0, 0.0, 0.79), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:tired+0.6", "stomp.wav", 0.04), ("m:point-0.05", "clonk.wav", 0.04), ("m:pick+0.3", "stomp.wav", 0.04), ("m:bible+0.2", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

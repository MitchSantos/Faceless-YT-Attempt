"""Little Lamb Stories EP87: Dorcas, who sewed coats (Acts 9:36-42). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("loft", "lamp", "bed"), shore=("seaP",), town=("h1", "h2"), shop=("line",), out=())
WHO = ("dor", "peter", "w1", "w2", "w3", "kid", "m1", "m2", "pip")
THINGS = ("roomL", "pill", "blk", "c1", "c2", "c3", "cK", "cP", "sew", "crownD", "helmD", "basketD", "gleam", "legion", "guests", "stl")
place = places(SETS, WHO, THINGS)
COAT = {"w1": ("c1", 0.88), "w2": ("c2", 0.88), "w3": ("c3", 0.88), "kid": ("cK", 0.70)}


def machinery(st, t):
    if st.state["legion"]["vis"] > 0.5:
        st.P.legion_pose(st.A["legion"]["root"], t, 0.0)
    if st.state["guests"]["vis"] > 0.5:
        st.P.guests_pose(st.A["guests"]["root"], t, st.state["guests"]["look"])


def room(t, k=0.6, bed=True):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "lamp", 1.24, 1.10, 0.0, 1.0, 0.95) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04)] + (thing(t, "bed", 0.0, 0.05, 0.0, 1.0) + thing(t, "pill", -0.49, 0.05, 0.0, 1.0, 0.27) if bed else [(t, "bed", dict(vis=0.0), 0.04), (t, "pill", dict(vis=0.0), 0.04)])


def asleep(t, **ch):
    return who(t, "dor", 0.42, 0.05, PI2, s=0.86, lie=1.0, z=0.325, **{**dict(eyes=1.0), **ch}) + thing(t, "blk", 0.14, 0.05, 0.0, 1.0, 0.255)


def coat(t, n):
    c, z = COAT[n]
    return held(t, c, n + ".robe", 0.0, 0.0, z, 1.0)


def woman(t, n, x, y, face, **ch):
    return who(t, n, x, y, face, **{**dict(s=0.86 if n != "kid" else 0.68), **ch}) + coat(t, n)


def women(t, **ch):
    """All of them in the room, each in something she made."""
    return woman(t, "w1", -0.78, 0.72, 0.35, **ch) + woman(t, "w2", 0.0, 1.02, 0.0, **ch) + woman(t, "w3", 0.90, 0.72, -0.35, **ch) + woman(t, "kid", 0.40, 0.55, -0.15, **ch)


EP = dict(
    slug="dorcas", title="SHE MADE THEM COATS", ref="Acts 9",
    verse=["\u201cThis woman was full of good works", "and almsdeeds which she did.\u201d"],
    verse_ref="ACTS 9:36 (KJV)",
    vo=dict(
        text=("When she died, everybody came. And they were all wearing something she made.\n"
              "Her name was Dorcas. She lived by the sea. She wasn't a queen. She didn't lead an army. She could sew.\n"
              "And if you were poor, or if you were all alone, she made you a coat.\n"
              "And then she got sick. And she died. And they laid her in a room upstairs.\n"
              "Peter was in the next town. So two men went to get him. \"Please! Don't wait!\"\n"
              "And the room was full of women, crying. And they showed him their clothes. \"Look. She made this one. And she made this one.\"\n"
              "And Peter sent them all out. And he got down on his knees, and he prayed. And he said her name. \"Tabitha. Get up.\"\n"
              "And she opened her eyes. And she saw Peter. And she sat up!\n"
              "He gave her his hand. And he called them all back in.\n"
              "She never made a speech. She made coats.\n"
              "What can your hands do for somebody today?"),
        beats=["When she died, everybody", "Her name was Dorcas.", "And if you were", "And then she got", "Peter was in the", "And the room was", "And Peter sent them", "And she opened her", "He gave her his", "She never made a", "What can your hands"],
        marks={"all": "And they were all", "name": "Her name was", "sea": "She lived by", "queen": "She wasn't a queen", "army": "She didn't lead", "sew": "She could sew", "poor": "And if you were", "coat": "she made you", "sick": "And then she got", "died": "And she died", "up": "And they laid", "peter": "Peter was in", "please": "Please", "women": "And the room", "showed": "And they showed", "one": "She made this one", "two": "And she made this", "out": "And Peter sent", "knees": "And he got down", "said": "And he said her", "tab": "Tabitha", "get": "Get up", "eyes": "And she opened", "saw": "And she saw", "sat": "And she sat", "hand": "He gave her", "called": "And he called", "speech": "She never made", "coats": "She made coats", "hands": "What can your"},
        hold=3.6),
    music=dict(sad="m:sick", resolve="m:eyes"),
    endcard_at="b10-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("m:eyes-0.12", "morning", 0.04), ("m:called-0.12", "story", 0.04)],
    labels=[("m:please-0.05", "b5-0.15", "HURRY!")],
    clip_ok=[(n, "*") for n in THINGS + ("loft", "lamp", "bed", "seaP", "h1", "h2", "line")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        dor=dict(preset="woman2", robe=(0.52, 0.34, 0.50), cloth=(0.96, 0.90, 0.78), brows=True, s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0),
        w1=dict(preset="woman1", robe=(0.72, 0.66, 0.56), cloth=(0.88, 0.80, 0.66), brows=True, s=0.0), w2=dict(preset="woman3", robe=(0.60, 0.58, 0.56), cloth=(0.80, 0.70, 0.60), brows=True, s=0.0), w3=dict(preset="woman1", robe=(0.66, 0.58, 0.48), cloth=(0.92, 0.88, 0.82), brows=True, s=0.0), kid=dict(preset="girl", robe=(0.70, 0.62, 0.52), brows=True, s=0.0),
        m1=dict(preset="man1", robe=(0.36, 0.44, 0.58), brows=True, s=0.0), m2=dict(preset="man2", robe=(0.60, 0.44, 0.26), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), bed=dict(kind="lowbed", vis=0.0), pill=dict(kind="pillow", vis=0.0), blk=dict(kind="blanket", vis=0.0, args=dict(L=0.72, w=0.32, h=0.37, col=(0.40, 0.46, 0.60))),
        seaP=dict(kind="lake", vis=0.0, args=dict(rx=4.0, ry=1.85)), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), line=dict(kind="clothesline", vis=0.0), stl=dict(kind="stool", vis=0.0),
        c1=dict(kind="cloak", vis=0.0, args=dict(col=(0.62, 0.20, 0.18))), c2=dict(kind="cloak", vis=0.0, args=dict(col=(0.20, 0.42, 0.52))), c3=dict(kind="cloak", vis=0.0, args=dict(col=(0.80, 0.56, 0.18))), cK=dict(kind="cloak", vis=0.0, args=dict(col=(0.36, 0.52, 0.28))), cP=dict(kind="cloak", vis=0.0, args=dict(col=(0.62, 0.20, 0.18))),
        sew=dict(kind="sewing", vis=0.0), crownD=dict(kind="crown", vis=0.0, args=dict(r=0.204)), helmD=dict(kind="helmet", vis=0.0), basketD=dict(kind="basket", vis=0.0), legion=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5), (0.92, 6)))), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 4), (0.42, 5)), s=0.80, gap=0.55)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), roomL=dict(kind="glow", x=-0.60, y=-1.2, z=1.55, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # everybody came, in something she made
        *place("0", "room", "w1", "w2", "w3", "kid", things=("roomL", "c1", "c2", "c3", "cK")), *room("0", 0.6, bed=False), *woman("0", "w1", -0.62, 0.30, 0.45, sad=1.0, head=(0.28, 0, 0)), *woman("0", "w2", 0.02, 0.62, 0.0, sad=1.0, head=(0.28, 0, 0)), *woman("0", "w3", 0.64, 0.30, -0.45, sad=1.0, head=(0.28, 0, 0)), *woman("0", "kid", 0.06, -0.12, 0.05, sad=1.0, head=(0.2, 0, 0)), *[k for i, n in enumerate(("w1", "w2", "w3")) for k in [(f"m:all+{0.35 * i:.2f}", n, dict(arms=(-1.0, 0.55), head=(0.35, 0, 0)), 0.3), (f"m:all+{0.35 * i + 0.9:.2f}", n, dict(arms=(-0.3, 0.2), head=(0.05, 0, 0)), 0.4)]], ("m:all+1.0", "kid", dict(arms=(-1.4, 0.75), head=(-0.05, 0, 0)), 0.3),
        # Dorcas, by the sea
        *place("b1-0.10", "shore", "dor", things=("basketD",)), *thing("b1-0.10", "seaP", 0.0, 2.05), *who("b1-0.10", "dor", 0.0, -0.40, 0.15, s=0.88, joy=0.5), *held("b1-0.10", "basketD", "dor.L", 0.0, -0.05, -0.24, 0.8), ("m:sea-0.1", "dor", dict(head=(0, 0, 0.55)), 0.4),
        ("m:queen-0.15", "basketD", dict(vis=0.0), 0.04), ("m:queen-0.15", "dor", dict(head=(0, 0, 0)), 0.2), *held("m:queen-0.05", "crownD", "dor.robe", 0.0, 0.0, 3.3, 1.0), ("m:queen-0.02", "crownD", dict(z=1.185), 0.24), *shake("m:queen+0.35", "dor", 4, 0.22, 0.14), ("m:queen+0.95", "crownD", dict(z=2.4, s=0.0), 0.2),
        *place("m:army-0.12", "out", "dor", things=("helmD", "legion")), *thing("m:army-0.12", "legion", 0.0, 0.65), *who("m:army-0.12", "dor", 0.0, -0.35, 0.0, s=0.88), *held("m:army-0.12", "helmD", "dor.robe", 0.0, 0.0, 1.215, 1.05), ("m:army+0.3", "dor", dict(armR=(-2.3, 0.35)), 0.2), *shake("m:army+0.6", "dor", 5, 0.22, 0.14),
        *place("m:sew-0.12", "shop", "dor", things=("sew", "stl")), *thing("m:sew-0.12", "line", 0.0, 0.85), ("m:sew-0.12", "stl", dict(vis=0.0), 0.04), *who("m:sew-0.12", "dor", 0.0, -0.30, 0.15, s=0.88, kneel=0.90, arms=(-1.25, -0.10), head=(0.25, 0, 0), joy=0.6), *held("m:sew-0.12", "sew", "dor.robe", 0.0, 0.0, 0.0, 1.0),
        # she made you a coat
        *place("b2-0.10", "town", "dor", "kid", things=("cP",)), *thing("b2-0.10", "h1", -1.10, 2.0, 0.20, 1.35), *thing("b2-0.10", "h2", 1.25, 2.3, -0.25, 1.35), *who("b2-0.10", "dor", -0.62, 0.0, PI2 - 0.45, s=0.88), *who("b2-0.10", "kid", 0.42, -0.10, 0.10, s=0.72, sad=1.0, arms=(-1.0, -0.35)), *[(f"b2+{0.2 + 0.12 * i:.2f}", "kid", dict(rz=0.035 if i % 2 else -0.035), 0.1) for i in range(12)], *held("b2-0.10", "cP", "kid.robe", 0.0, 0.0, 0.70, 1.0), ("b2-0.10", "cP", dict(s=0.0), 0.04), *run("m:coat-1.5", "dor", -0.62, 0.0, -0.30, 0.0, 0.5, 0.05, 0.2), ("m:coat-0.85", "dor", dict(arms=(-1.5, 0.05)), 0.3), ("m:coat-0.15", "cP", dict(s=1.0), 0.25), ("m:coat+0.0", "kid", dict(sad=0.0, joy=1.0, arms=(-1.2, 0.80), head=(-0.1, 0, -0.3)), 0.3), *hop("m:coat+0.35", "kid", 3, 0.08, 0.14),
        # and then she got sick
        *place("b3-0.10", "room", "dor", "w2", things=("roomL", "pill", "blk")), *room("b3-0.10", 0.45), *asleep("b3-0.10", sad=1.0, eyes=0.35), *who("b3-0.10", "w2", 0.50, 0.80, -0.35, s=0.86, sad=1.0, arms=(-1.2, -0.30), head=(0.35, 0, 0)), ("m:died-0.3", "dor", dict(eyes=1.0, sad=0.0), 0.4), ("m:died+0.1", "w2", dict(arms=(-2.35, -0.40)), 0.4), ("m:up-0.1", "roomL", dict(lit=0.30), 0.8),
        # two men ran to get Peter
        *place("b4-0.10", "town", "m1", "m2"), *thing("b4-0.10", "h1", -1.10, 2.4, 0.20, 1.35), *thing("b4-0.10", "h2", 1.25, 2.6, -0.25, 1.35), *who("b4-0.10", "m1", -0.75, -0.15, PI2 * 0.95, arms=(-1.0, 0.3)), *who("b4-0.10", "m2", -1.20, 0.30, PI2 * 0.95, arms=(-1.0, 0.3)), *run("b4-0.05", "m1", -0.75, -0.15, 1.10, -0.15, 2.6, 0.09, 0.14), *run("b4+0.0", "m2", -1.20, 0.30, 0.62, 0.30, 2.6, 0.09, 0.15),
        *place("m:please-0.35", "town", "peter", "m1", "m2"), *thing("m:please-0.35", "h1", 0.80, 1.55, -0.10, 1.55), ("m:please-0.35", "h2", dict(vis=0.0), 0.04), *who("m:please-0.35", "peter", 0.50, -0.05, -PI2 + 0.45), *who("m:please-0.35", "m1", -0.38, -0.10, PI2 - 0.45, arms=(-1.7, 0.05), sad=0.8), *who("m:please-0.35", "m2", -0.90, 0.35, PI2 - 0.45, sad=0.8), *hop("m:please-0.05", "m1", 4, 0.05, 0.13), ("m:please+0.6", "m2", dict(armL=(-1.7, 0.6)), 0.25), ("m:please+0.9", "peter", dict(arms=(-0.8, 0.5), head=(0.1, 0, 0)), 0.25),
        # she made this one
        *place("b5-0.10", "room", "peter", "w1", "w2", "w3", "kid", "dor", things=("roomL", "pill", "blk", "c1", "c2", "c3", "cK")), *room("b5-0.10", 0.6), *asleep("b5-0.10"), *women("b5-0.10", sad=1.0, head=(0.25, 0, 0)), *who("b5-0.10", "peter", -1.15, 0.0, PI2 - 0.35, sad=0.6), ("m:women+0.4", "w1", dict(arms=(-2.35, -0.40)), 0.3), ("m:women+0.9", "w3", dict(arms=(-2.35, -0.40)), 0.3),
        *place("m:showed-0.12", "room", "peter", "w1", "w2", things=("roomL", "c1", "c2")), *room("m:showed-0.12", 0.7, bed=False), *who("m:showed-0.12", "peter", -0.72, 0.0, PI2 - 0.55), *woman("m:showed-0.12", "w1", 0.10, 0.05, -PI2 + 0.75, sad=0.7), *woman("m:showed-0.12", "w2", 0.78, 0.25, -PI2 + 0.75, sad=0.7), ("m:showed+0.3", "w1", dict(arms=(-1.0, 0.75)), 0.3), ("m:one-0.1", "w1", dict(arms=(-1.35, 0.60), head=(0.2, 0, 0)), 0.25), ("m:one+0.9", "w1", dict(arms=(-0.4, 0.2)), 0.3),
        ("m:two-0.15", "w2", dict(arms=(-1.35, 0.75), head=(0.1, 0, 0)), 0.25), *nod("m:two+0.3", "peter", 4),
        # he sent them all out
        *place("b6-0.10", "room", "peter", "w1", "w3", "kid", "dor", things=("roomL", "pill", "blk", "c1", "c3", "cK")), *room("b6-0.10", 0.5), *asleep("b6-0.10"), *who("b6-0.10", "peter", -0.62, 0.78, PI2 - 0.55, armL=(-1.5, 0.35)), *[k for i, (n, x, y) in enumerate((("w1", 0.05, 0.95), ("w3", 0.70, 0.85), ("kid", 0.98, -0.45))) for k in woman("b6-0.10", n, x, y, PI2, sad=0.6) + run(f"b6+{0.1 + 0.08 * i:.2f}", n, x, y, x + 1.6, y, 1.4, 0.05, 0.18)],
        ("m:knees-0.35", "peter", dict(armL=(-0.3, 0.2), x=-0.05, face=0.0), 0.35), ("m:knees+0.05", "peter", dict(kneel=0.75, arms=(-1.75, -0.32), head=(0.30, 0, 0), eyes=1.0), 0.5), ("m:said-0.1", "peter", dict(eyes=0.0, head=(0.25, 0, 0.45), arms=(-0.8, 0.0)), 0.4), ("m:get-0.15", "peter", dict(armR=(-1.6, 0.25)), 0.3),
        # she opened her eyes
        *place("m:eyes-0.12", "room", "peter", "dor", things=("roomL", "pill", "blk")), *room("m:eyes-0.12", 0.75), *asleep("m:eyes-0.12"), *who("m:eyes-0.12", "peter", -0.05, 0.78, 0.0, kneel=0.75, head=(0.25, 0, 0.45), arms=(-0.9, 0.0)), ("m:eyes+0.15", "dor", dict(eyes=0.0), 0.12), ("m:eyes+0.55", "dor", dict(eyes=1.0), 0.08), ("m:eyes+0.68", "dor", dict(eyes=0.0), 0.08), ("m:saw-0.05", "dor", dict(head=(0, 0, 0.45)), 0.35), ("m:saw+0.2", "peter", dict(joy=1.0, arms=(-1.3, 0.7)), 0.25),
        *place("m:sat-0.12", "room", "peter", "dor", things=("roomL", "pill", "gleam")), *room("m:sat-0.12", 0.85), *thing("m:sat-0.12", "gleam", 0.0, 0.0, 0.0, 1.2, 1.1, lit=0.4), *who("m:sat-0.12", "dor", 0.0, -0.12, 0.25, s=0.86, kneel=0.62, z=0.15, joy=0.8), ("m:sat-0.12", "dor", dict(lean=0.35), 0.04), ("m:sat-0.05", "dor", dict(lean=0.0), 0.3), *who("m:sat-0.12", "peter", -0.78, 0.20, PI2 - 0.55, joy=1.0, arms=(-1.6, 0.6)), *hop("m:sat+0.1", "peter", 2, 0.06, 0.13),
        # he gave her his hand
        *place("b8-0.10", "room", "peter", "dor", things=("roomL", "pill")), *room("b8-0.10", 0.85), *who("b8-0.10", "dor", 0.30, -0.12, -0.45, s=0.86, kneel=0.62, z=0.15, joy=0.8, armL=(-1.0, 0.25)), *who("b8-0.10", "peter", -0.52, -0.25, PI2 - 0.40, joy=0.6, armL=(-1.35, 0.05)), ("b8+0.5", "dor", dict(kneel=0.0, z=0.0, x=0.14, y=-0.40, armL=(-1.35, 0.10)), 0.5),
        *place("m:called-0.12", "room", "peter", "dor", "w1", "w2", "w3", "kid", things=("roomL", "c1", "c2", "c3", "cK")), *room("m:called-0.12", 0.9, bed=False), *who("m:called-0.12", "dor", 0.0, -0.20, 0.0, s=0.86, joy=1.0, arms=(-1.1, 0.80)), *who("m:called-0.12", "peter", -0.92, 0.35, 0.65, joy=1.0), *woman("m:called-0.12", "w1", 1.75, 0.55, -PI2 + 0.3, joy=1.0, arms=(-2.4, 0.4)), *woman("m:called-0.12", "w2", 2.1, 0.95, -PI2 + 0.3, joy=1.0, arms=(-2.4, 0.4)), *woman("m:called-0.12", "w3", 2.5, 0.40, -PI2 + 0.3, joy=1.0, arms=(-2.4, 0.4)), *woman("m:called-0.12", "kid", 1.5, -0.35, -PI2 + 0.3, joy=1.0, arms=(-2.4, 0.4)), *run("m:called-0.05", "kid", 1.5, -0.35, 0.60, -0.32, 0.6, 0.08, 0.13), *run("m:called+0.0", "w1", 1.75, 0.55, 0.68, 0.42, 0.7, 0.08, 0.14), *run("m:called+0.05", "w2", 2.1, 0.95, -0.25, 0.92, 1.0, 0.08, 0.14), *run("m:called+0.1", "w3", 2.5, 0.40, 0.45, 1.05, 1.0, 0.08, 0.14),
        # she made coats
        *place("b9-0.10", "shop", "dor", things=("guests",)), ("b9-0.10", "line", dict(vis=0.0), 0.04), *thing("b9-0.10", "guests", 0.0, 0.55), *who("b9-0.10", "dor", 0.0, -0.45, 0.0, s=0.88, armR=(-2.3, 0.30)), *shake("b9+0.4", "dor", 6, 0.22, 0.15), ("b9+0.6", "dor", dict(armR=(-0.4, 0.2), joy=0.6), 0.3),
        *place("m:coats-0.12", "shop", "dor", things=("sew",)), *thing("m:coats-0.12", "line", 0.0, 0.70), *who("m:coats-0.12", "dor", 0.0, -0.40, 0.10, s=0.88, kneel=0.90, arms=(-1.25, -0.10), head=(0.20, 0, 0), joy=1.0), *held("m:coats-0.12", "sew", "dor.robe", 0.0, 0.0, 0.0, 1.0), ("m:coats+0.3", "dor", dict(head=(-0.05, 0, 0)), 0.4),
        # what can your hands do?
        *place("b10-0.10", "shop", "pip"), *thing("b10-0.10", "line", 0.10, 0.75), *pip("b10-0.10", -0.05, -0.45, PI - 0.6, s=0.72), ("b10+1.2", "pip", dict(face=0.10, look=0.2), 0.5), *hop("b10+2.0", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.88), -90, 6, 4.3, 45, 0.14),
        ("m:queen-0.15", (0.0, 0.0, 0.92), -90, 4, 4.4, 45, 0.05),
        ("m:army-0.12", (0.0, -0.2, 1.06), -90, 3, 3.2, 45, 0.03),
        ("m:sew-0.12", (0.0, 0.0, 0.98), -90, 4, 3.6, 45, 0.04),
        ("b2-0.10", (0.0, 0.0, 0.72), -90, 6, 3.9, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 0.80), -90, 5, 3.9, 45, 0.08),
        ("b4-0.10", (0.05, 0.2, 0.74), -90, 7, 4.3, 45, 0.10),
        ("m:please-0.35", (0.0, 0.0, 0.88), -90, 5, 4.6, 45, 0.05),
        ("b5-0.10", (-0.10, 0.0, 0.92), -90, 3, 4.0, 45, 0.06),
        ("m:showed-0.12", (-0.10, 0.3, 0.82), -90, 6, 5.0, 45, 0.06),
        ("b6-0.10", (0.05, 0.0, 0.92), -90, 4, 4.0, 45, 0.06),
        ("m:said-0.12", (0.05, 0.2, 0.74), -90, 7, 4.4, 45, 0.08),
        ("m:eyes-0.12", (-0.12, 0.25, 0.66), -90, 10, 3.2, 45, 0.06),
        ("m:sat-0.12", (-0.24, 0.15, 0.56), -90, 26, 2.5, 45, 0.05),
        ("b8-0.10", (-0.30, 0.0, 0.82), -90, 5, 4.0, 45, 0.05),
        ("m:called-0.12", (-0.05, 0.0, 0.80), -90, 5, 3.9, 45, 0.05),
        ("b9-0.10", (0.0, 0.2, 0.88), -90, 6, 5.0, 45, 0.06),
        ("m:coats-0.12", (0.0, 0.0, 0.92), -90, 4, 3.9, 45, 0.04),
        ("b10-0.10", (0.0, 0.0, 0.72), -90, 6, 3.9, 45, 0.06),
        (None, (0.03, 0.0, 0.62), -90, 8, 4.3, 45, 0.08),
    ],
    sfx=[("m:queen+0.1", "clink.wav", 0.06), ("m:army+0.0", "stomp.wav", 0.07), ("m:coat-0.1", "sparkle.wav", 0.07), ("b4+0.0", "crowd_walk.wav", 0.05), ("m:please-0.05", "knock.wav", 0.05), ("m:eyes+0.1", "sparkle.wav", 0.08), ("m:sat+0.0", "ding.wav", 0.07), ("m:called+0.0", "crowd_walk.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

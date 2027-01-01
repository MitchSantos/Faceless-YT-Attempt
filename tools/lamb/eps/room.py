"""Little Lamb Stories EP161: the room on the roof (2 Kings 4:8-17). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(out1=("hsA", "ol"), road=("rkA", "olB"), room=("wrm",), out=())
WHO = ("wom", "man", "eli", "pip")
THINGS = ("hsT", "stfE", "tbl", "sop", "lof", "bed", "plw", "tb2", "sto", "lmp", "fl1", "warm", "jug2", "bbl", "crn", "crd", "bab", "gl", "pfA")
place = places(SETS, WHO, THINGS)
TOP = 1.58     # the flat roof of the house, on which the little room stands


def house(t, top=True):
    """Her house; top = with the new little room on its roof."""
    return thing(t, "hsA", 0.10, 1.7, 0.0, 1.45) + thing(t, "ol", 1.55, 2.6, 0.0, 1.2) + (thing(t, "hsT", 0.45, 1.7, 0.0, 0.62, TOP) if top else [(t, "hsT", dict(vis=0.0), 0.02)])


def road(t):
    return thing(t, "rkA", -1.35, 2.2, 0.4, 1.1) + thing(t, "olB", 1.35, 2.5, 0.0, 1.2)


def room(t):
    return thing(t, "wrm", 0.0, 0.35) + [(t, "warm", dict(vis=1.0), 0.04)]


def inside(t, lamp=True):
    """Everything she put in: bed, table, chair, lamp."""
    return (thing(t, "bed", -0.62, 0.72, 0.0, 0.95) + thing(t, "plw", -1.05, 0.72, 0.0, 0.9, 0.26) + thing(t, "tb2", 0.58, 0.78, 0.0, 0.72) + thing(t, "sto", 0.50, 0.32, 0.0, 1.0)
            + thing(t, "lmp", 0.98, 0.45, 0.0, 1.05) + thing(t, "fl1", 0.98, 0.45, 0.0, 0.9 if lamp else 0.0, 0.75) + thing(t, "jug2", 0.52, 0.78, 0.0, 0.7, 0.458))


FULL = ("warm", "bed", "plw", "tb2", "sto", "lmp", "fl1", "jug2")

EP = dict(
    slug="room", title="SHE BUILT HIM A ROOM", ref="2 Kings 4",
    verse=["\u201cLet us make a little chamber\u2026 on the", "wall; and let us set for him there a bed,", "and a table, and a stool, and a candlestick\u2026\u201d"],
    verse_ref="2 KINGS 4:10 (KJV)",
    vo=dict(
        text=("She built a whole room, for a man who was just passing by.\n"
              "Elisha walked from town to town, to tell people about God. And every time he came by, she gave him dinner.\n"
              "And one day, she said to her husband, \"Let's build him a little room. Up on the roof.\"\n"
              "\"And we'll put in a bed. And a table. And a chair. And a lamp.\"\n"
              "And the next time he came, he opened the door. And it was all for him.\n"
              "And he said, \"What can I do for you? Do you want me to talk to the king?\"\n"
              "\"No, thank you,\" she said. \"I have everything I need.\" She didn't want anything back!\n"
              "But she had no children. And Elisha told her, \"Next year, you'll hold a baby in your arms.\"\n"
              "\"Oh, don't say that if it isn't true!\" she said. And the next year... there he was.\n"
              "She made room for somebody. So who could you make room for?"),
        beats=["She built a whole", "Elisha walked from town", "And one day, she", "\"And we'll put in", "And the next time", "And he said, \"What", "\"No, thank you,\" she", "But she had no", "\"Oh, don't say that", "She made room for"],
        marks={"pass": "for a man who was", "every": "And every time", "dinner": "she gave him dinner", "one": "And one day", "build": "\"Let's build", "roof": "Up on the roof", "bed": "\"And we'll put", "table": "And a table", "chair": "And a chair", "lamp": "And a lamp", "door": "he opened the door", "all": "And it was all for him", "do": "\"What can I do", "king": "Do you want me to talk", "no": "\"No, thank", "have": "\"I have everything", "back": "She didn't want", "but": "But she had no", "next": "\"Next year", "oh": "\"Oh, don't", "year": "And the next year", "there": "there he was", "made": "She made room", "could": "So who could you"},
        hold=3.6),
    music=dict(sad="b7", resolve="m:year"),
    endcard_at="b9-0.1",
    push=False, hands=False,
    clip_ok=[(n, "*") for n in THINGS + ("hsA", "ol", "rkA", "olB", "wrm")],
    touch=[("wom", "man")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        wom=dict(preset="woman2", robe=(0.46, 0.27, 0.50), cloth=(0.88, 0.58, 0.26), brows=True, s=0.0), man=dict(preset="elder", robe=(0.28, 0.42, 0.36), cloth=(0.82, 0.70, 0.48), brows=True, s=0.0), eli=dict(preset="elder", robe=(0.56, 0.40, 0.27), cloth=(0.90, 0.84, 0.72), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hsA=dict(kind="house", vis=0.0), ol=dict(kind="olive", vis=0.0), rkA=dict(kind="rocks", vis=0.0), olB=dict(kind="olive", vis=0.0), wrm=dict(kind="openhouse", vis=0.0, args=dict(hole=False)),
        hsT=dict(kind="house", vis=0.0), stfE=dict(kind="staff", vis=0.0), tbl=dict(kind="plaintable", vis=0.0), sop=dict(kind="soupbowl", vis=0.0), lof=dict(kind="loaf", vis=0.0), bed=dict(kind="lowbed", vis=0.0), plw=dict(kind="pillow", vis=0.0), tb2=dict(kind="plaintable", vis=0.0), sto=dict(kind="stool", vis=0.0), lmp=dict(kind="onelamp", vis=0.0), fl1=dict(kind="flame", vis=0.0, args=dict(power=5.0)), warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=9.0, r=0.01, count=0, size=0.8)), jug2=dict(kind="jug", vis=0.0), bbl=dict(kind="cloud", vis=0.0), crn=dict(kind="crown", vis=0.0), crd=dict(kind="cradle", vis=0.0), bab=dict(kind="baby", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=8.0, r=0.5, count=80, size=0.4)), pfA=dict(kind="dustswirl", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # she built a whole room, for a man who was just passing by
        *place("0", "out1", "wom", things=("hsT",)), *house("0"), *thing("0", "hsT", 0.45, 1.7, 0.0, 0.62, 3.6), ("0.05", "hsT", dict(z=TOP), 0.55), ("0.60", "hsT", dict(sz=0.52), 0.08), ("0.68", "hsT", dict(sz=0.62), 0.12), *who("0", "wom", -0.52, 0.0, 0.3, s=0.98, arms=(-2.5, 0.4), joy=1.0), ("1.2", "wom", dict(arms="hips", face=0.0), 0.3), *who("m:pass-0.05", "eli", 1.45, 0.35, -PI2 + 0.4, s=0.90), ("m:pass+0.0", "eli", dict(x=0.62), 1.4),
        # Elisha walked from town to town. And every time, she gave him dinner
        *place("b1-0.10", "road", "eli", things=("stfE",)), *road("b1-0.10"), *who("b1-0.10", "eli", -0.95, 0.0, PI2 - 0.6, s=0.98), *held("b1-0.10", "stfE", "eli.R", 0.0, -0.05, 0.10, 1.0), ("b1-0.05", "eli", dict(x=0.55), 4.0),
        *place("m:every-0.12", "out1", "wom", "eli", things=("tbl", "sop", "lof")), *house("m:every-0.12", False), *thing("m:every-0.12", "tbl", 0.0, -0.05, 0.0, 1.05), *thing("m:every-0.12", "sop", -0.22, -0.08, 0.0, 1.3, 0.46), *thing("m:every-0.12", "lof", 0.36, 0.05, 0.0, 1.3, 0.65), *who("m:every-0.12", "eli", -0.38, 0.52, 0.2, s=0.94, joy=0.5), *who("m:every-0.12", "wom", 0.36, 0.46, 0.0, s=0.92, joy=0.8, lean=-0.14, arms=(-1.30, -0.03), head=(0, 0, -0.35)), ("m:dinner-0.05", "lof", dict(z=0.552), 0.35), ("m:dinner-0.05", "wom", dict(arms=(-1.14, -0.03), lean=-0.21), 0.35), ("m:dinner+0.5", "wom", dict(arms=(-1.0, 0.5), lean=0.0), 0.3), ("m:dinner+0.5", "eli", dict(joy=1.0, armL=(-1.1, 0.0)), 0.3),
        # let's build him a little room, up on the roof
        *place("m:one-0.12", "out1", "wom", "man"), *house("m:one-0.12", False), *who("m:one-0.12", "wom", -0.44, 0.0, PI2 - 0.7, s=0.96), *who("m:one-0.12", "man", 0.46, 0.0, -PI2 + 0.7, s=0.96), ("m:build-0.05", "wom", dict(arms=(-0.8, 0.5), joy=1.0), 0.3), ("m:roof-0.05", "wom", dict(armL=(-2.7, 0.35), head=(-0.2, 0, 0)), 0.3), ("m:roof+0.4", "man", dict(head=(-0.3, 0, 0), armR=(-2.05, -0.22)), 0.4),
        # a bed, a table, a chair, a lamp
        *place("b3-0.10", "room", "wom", things=FULL), *room("b3-0.10"), *inside("b3-0.10", False), *who("b3-0.10", "wom", 0.0, -0.35, 0.0, s=0.92, joy=0.6), *[(t, n, dict(s=0.0), 0.02) for t in ("b3-0.10",) for n in ("bed", "plw", "tb2", "sto", "lmp", "jug2")], ("m:bed+0.45", "bed", dict(s=0.95), 0.22), ("m:bed+0.65", "plw", dict(s=0.9), 0.2), ("m:bed+0.4", "wom", dict(armR=(-1.6, 0.8), face=-0.4), 0.2), ("m:table+0.15", "tb2", dict(s=0.72), 0.22), ("m:table+0.45", "jug2", dict(s=0.7), 0.2), ("m:table+0.1", "wom", dict(armR="down", armL=(-1.6, 0.8), face=0.4), 0.25), ("m:chair+0.15", "sto", dict(s=1.0), 0.22), ("m:lamp+0.15", "lmp", dict(s=1.05), 0.22), ("m:lamp+0.45", "fl1", dict(s=1.0), 0.2), ("m:lamp+0.45", "wom", dict(joy=1.0, arms=(-2.4, 0.4), face=0.0), 0.25),
        # he opened the door. And it was all for him
        *place("b4-0.10", "room", "eli", "wom", things=FULL + ("stfE",)), *room("b4-0.10"), *inside("b4-0.10"), *who("b4-0.10", "eli", 1.75, -0.30, -PI2 + 0.5, s=0.94), *held("b4-0.10", "stfE", "eli.R", 0.0, -0.05, 0.10, 0.9), *who("b4-0.10", "wom", -0.78, -0.30, 0.7, s=0.88, joy=0.8), ("m:door-0.3", "eli", dict(x=0.10), 1.3), ("m:all-0.05", "eli", dict(arms=(-2.4, 0.2), head=(-0.1, 0, 0.6), face=0.2, joy=1.0), 0.3), ("m:all+0.6", "eli", dict(head=(0, 0, -0.5)), 0.4), ("m:all+0.4", "wom", dict(arms=(-0.6, 0.6)), 0.3),
        # do you want me to talk to the king?
        *place("b5-0.10", "room", "eli", "wom", things=("warm", "bed", "plw", "bbl", "crn")), *room("b5-0.10"), *thing("b5-0.10", "bed", -0.62, 0.72, 0.0, 0.95), *thing("b5-0.10", "plw", -1.05, 0.72, 0.0, 0.9, 0.26), *who("b5-0.10", "eli", -0.44, 0.0, 0.70, s=0.96), *who("b5-0.10", "wom", 0.46, 0.0, -0.70, s=0.92), *thing("b5-0.10", "bbl", 0.0, 0.25, 0.0, 0.0, 1.26), *thing("b5-0.10", "crn", 0.0, 0.05, 0.0, 0.0, 1.36), ("m:do-0.05", "eli", dict(arms=(-0.75, 0.6)), 0.3), ("m:king+0.1", "bbl", dict(s=0.34), 0.25), ("m:king+0.3", "crn", dict(s=1.0), 0.25), ("m:king+0.1", "eli", dict(armL=(-2.3, 0.25), armR="down"), 0.25),
        # no, thank you. I have everything I need
        *place("b6-0.10", "room", "wom", "eli", things=FULL), *room("b6-0.10"), *inside("b6-0.10"), *who("b6-0.10", "wom", 0.12, -0.20, -0.15, s=1.02, joy=0.8), *who("b6-0.10", "eli", -0.70, 0.10, 0.7, s=0.90), *shake("m:no+0.0", "wom", 4), ("m:have-0.05", "wom", dict(armR=(-1.95, -0.24)), 0.3), ("m:back+0.0", "eli", dict(head=(0, 0.14, 0), armL=(-2.05, -0.22)), 0.35),
        # but she had no children
        *place("m:but-0.12", "out1", "wom", things=("crd",)), *house("m:but-0.12"), *thing("m:but-0.12", "crd", 0.36, -0.05, 0.0, 1.05, 0.08), *who("m:but-0.12", "wom", -0.34, 0.0, 0.5, s=0.98, sad=0.9, head=(0.28, 0, 0.1), arms=(-0.95, -0.38)),
        *place("m:next-0.12", "out1", "eli", "wom"), *house("m:next-0.12"), *who("m:next-0.12", "eli", -0.42, 0.0, 0.75, s=0.98, armR=(-1.3, 0.1)), *who("m:next-0.12", "wom", 0.44, 0.0, -0.75, s=0.94), ("m:next+1.0", "eli", dict(arms=(-1.0, -0.40), head=(0.15, 0, 0)), 0.35), ("m:next+1.3", "wom", dict(arms=(-2.1, -0.28)), 0.3),
        # don't say that if it isn't true. And the next year, there he was
        *place("m:oh-0.12", "out1", "wom"), *house("m:oh-0.12"), *who("m:oh-0.12", "wom", 0.0, 0.0, -0.2, s=1.06, arms=(-2.1, -0.28), sad=0.6), *shake("m:oh+0.3", "wom", 5), ("m:oh+1.2", "wom", dict(arms=(-1.1, -0.36)), 0.35),
        *place("m:year-0.12", "out1", "wom", "man", things=("bab", "gl")), *house("m:year-0.12"), *who("m:year-0.12", "wom", -0.22, 0.0, 0.10, s=1.0, arms=(-1.0, -0.42), head=(0.24, 0, 0), joy=1.0), *held("m:year-0.12", "bab", "wom.robe", 0.0, -0.30, 0.66, 1.05), *who("m:year-0.12", "man", 0.50, 0.12, -0.6, s=0.96, joy=1.0, head=(0.12, 0, 0.1)), *thing("m:year-0.12", "gl", -0.22, 0.0, 0.0, 0.0, 0.85), ("m:there-0.1", "gl", dict(s=0.9), 0.5), ("m:there+0.0", "man", dict(arms=(-2.3, 0.3)), 0.3),
        # who could you make room for?
        *place("b9-0.10", "out1", "wom", "pip", things=("hsT",)), *house("b9-0.10"), *who("b9-0.10", "wom", -0.42, 0.0, 0.3, s=0.92, joy=0.6), *pip("b9-0.10", 0.36, -0.35, -0.6, s=0.72), ("m:could-0.1", "pip", dict(face=0.0), 0.35), *nod("m:could+0.6", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.10, 0.4, 1.18), -90, 5, 6.2, 45, 0.04),
        ("m:every-0.12", (0.0, 0.0, 0.96), -90, 5, 4.7, 45, 0.05),
        ("m:one-0.12", (0.05, 0.1, 0.84), -90, 8, 4.4, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.98), -90, 4, 4.1, 45, 0.05),
        ("b4-0.10", (0.0, 0.2, 0.84), -90, 8, 5.4, 45, 0.04),
        ("b5-0.10", (0.0, 0.2, 0.84), -90, 8, 5.2, 45, 0.04),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 4, 4.2, 45, 0.05),
        ("m:but-0.12", (-0.15, 0.0, 0.90), -90, 5, 4.2, 45, 0.05),
        ("m:next-0.12", (0.0, 0.0, 0.84), -90, 6, 4.0, 45, 0.05),
        ("m:oh-0.12", (0.0, 0.0, 0.92), -90, 5, 4.1, 45, 0.05),
        ("m:year-0.12", (0.0, 0.0, 1.02), -90, 4, 3.5, 45, 0.05),
        ("b9-0.10", (0.10, 0.0, 0.92), -90, 5, 4.0, 45, 0.05),
        (None, (0.0, 0.3, 0.92), -90, 6, 5.4, 45, 0.05),
    ],
    sfx=[("0.58", "stomp.wav", 0.07), ("m:bed+0.45", "knock.wav", 0.04), ("m:table+0.15", "knock.wav", 0.04), ("m:chair+0.15", "knock.wav", 0.04), ("m:lamp+0.45", "ding.wav", 0.05), ("m:king+0.1", "puff.wav", 0.04), ("m:there-0.1", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

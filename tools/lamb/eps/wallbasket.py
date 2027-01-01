"""Little Lamb Stories EP146: down the wall in a basket (Acts 9:22-25; 2 Corinthians 11:32-33). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("wrm",), gate=("gt",), wall=("wh",), road=("rkA", "ol"), out=())
WHO = ("pau", "f1", "f2", "f3", "a1", "a2", "w1", "w2", "pip")
THINGS = ("lft", "rope", "rope2", "bsk", "moonA", "strs", "trA", "trB", "spA", "spB", "chn", "warm", "crw", "lgt")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    """The rope runs from the knot of the basket up to the window sill, over it, and into the room: into the friend's hands, or off to the side where they pull."""
    if st.state["rope"]["vis"] > 0.5 and st.state["lft"]["vis"] > 0.5:
        a, b, c = st.A["lft"]["root"], st.A["rope"]["root"], st.A["rope2"]["root"]
        z, x = a.location.z + 1.48 * a.scale.z, st.A["wh"]["root"].location.x
        for o in (b, c):
            o.location, o.rotation_euler, o.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
        st.P.pullrope_pose(b, (a.location.x, a.location.y, z), (x, WY, max(WZ, z + 0.01)))
        st.P.pullrope_pose(c, (x, WY - 0.012, WZ - 0.006), HANDS if st.state["f1"]["s"] > 0.01 else (x + 0.75, 1.0, WZ + 0.30))
    elif st.state["rope"]["vis"] > 0.5:
        b = st.A["rope"]["root"]
        b.location, b.rotation_euler, b.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
        st.P.pullrope_pose(b, (-1.9, -0.18, 0.60), (1.25, -0.18, 0.53 + 0.008 * math.sin(3.0 * t)))


WY, WZ = 0.20, 2.962          # the front edge of the sill
HANDS = (0.0, 0.72, 3.23)     # where the friend at the window holds it


def night(t):
    return thing(t, "strs", 0.0, 6.0) + thing(t, "moonA", 0.85, 4.6, 0.0, 0.9, 3.5)


def wall(t, x=0.0):
    """The wall-house twice as high as a person's view: its window sill at z = 1.23 * 2.35."""
    return thing(t, "wh", x, 0.55, 0.0, 2.35) + thing(t, "lgt", x + 0.25, -1.5, 0.0, 1.0, 1.75)


def room(t):
    return thing(t, "wrm", 0.0, 0.0) + [(t, "warm", dict(vis=1.0), 0.04)]


def gate(t):
    return thing(t, "gt", 0.0, 1.15, 0.0, 1.0)


EP = dict(
    slug="wallbasket", title="THE MAN IN THE BASKET", ref="Acts 9",
    verse=["\u201cThen the disciples took him", "by night, and let him down", "by the wall in a basket.\u201d"],
    verse_ref="ACTS 9:25 (KJV)",
    vo=dict(
        text=("That's not the laundry. That's a man.\n"
              "His name was Paul. He used to hunt the people who loved Jesus. And now, he was one of them.\n"
              "And that made some people so angry, that they wanted to get rid of him.\n"
              "And they watched the gates. All of them. Day and night. There was no way out.\n"
              "But there was a window, high up in the wall. And his friends had a very big basket.\n"
              "\"You want me to get in that?\"\n"
              "And in the middle of the night, they let him down on a rope. Slowly. Slowly! And nobody looked up.\n"
              "And Paul went on, and he told half the world about Jesus. And that night, it was all hanging on one rope.\n"
              "And we don't even know who was holding it. The Bible just says, his friends.\n"
              "So who's holding your rope?"),
        beats=["That's not the laundry.", "His name was Paul.", "And that made some", "And they watched the", "But there was a", "\"You want me to", "And in the middle", "And Paul went on,", "And we don't even", "So who's holding your"],
        marks={"man": "That's a man", "hunt": "He used to hunt", "now": "And now, he was", "rid": "that they wanted", "all": "All of them", "way": "There was no way", "win": "But there was a window", "bas": "And his friends had", "you": "\"You want me", "down": "they let him down", "slow": "Slowly. Slowly", "nobody": "And nobody looked", "went": "And Paul went on", "that": "And that night", "who": "who was holding it", "says": "The Bible just says", "your": "your rope?"},
        hold=3.6),
    music=dict(sad="b2", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("b1-0.10", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "night", 0.04), ("b7-0.10", "morning", 0.04), ("m:that-0.12", "night", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("wrm", "gt", "wh", "rkA", "ol")],
    touch=[("f1", "f2"), ("pau", "f1"), ("pau", "f2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        pau=dict(preset="man4", robe=(0.34, 0.42, 0.50), beard=True, brows=True, s=0.0), f1=dict(preset="man2", robe=(0.62, 0.46, 0.24), brows=True, s=0.0), f2=dict(preset="man4", robe=(0.36, 0.50, 0.36), hair=(0.40, 0.21, 0.10), brows=True, s=0.0), f3=dict(preset="woman2", robe=(0.56, 0.30, 0.40), brows=True, s=0.0), a1=dict(preset="man1", robe=(0.44, 0.22, 0.20), brows=True, s=0.0), a2=dict(preset="man3", robe=(0.34, 0.26, 0.40), brows=True, s=0.0), w1=dict(preset="soldier", s=0.0), w2=dict(preset="soldier", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        wrm=dict(kind="openhouse", vis=0.0, args=dict(hole=False)), gt=dict(kind="citygate", vis=0.0), wh=dict(kind="wallhouse", vis=0.0), rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), lft=dict(kind="liftbasket", vis=0.0), rope=dict(kind="pullrope", vis=0.0, args=dict(r=0.022)), rope2=dict(kind="pullrope", vis=0.0, args=dict(r=0.022)), bsk=dict(kind="openbasket", vis=0.0), moonA=dict(kind="moon", vis=0.0), strs=dict(kind="stars", vis=0.0), trA=dict(kind="torch", vis=0.0), trB=dict(kind="torch", vis=0.0), spA=dict(kind="spear", vis=0.0), spB=dict(kind="spear", vis=0.0), chn=dict(kind="ironchain", vis=0.0), crw=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 5)))), lgt=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.01, count=0, size=0.7)),
        warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # that's not the laundry
        *place("0", "wall", "pau", things=("lgt", "lft", "rope", "rope2", "strs", "moonA")), *wall("0"), *night("0"), *thing("0", "lft", 0.0, -0.05, 0.0, 1.0, 1.10), *thing("0", "rope", 0.0, 0.0), *thing("0", "rope2", 0.0, 0.0), ("0.05", "lft", dict(z=0.62), 2.6), *who("0", "pau", 0.0, -0.04, 0.0, s=0.80, z=1.16, arms=(-0.9, 0.30), eyes=0.0), ("0.05", "pau", dict(z=0.68), 2.6), ("m:man-0.1", "pau", dict(armL=(-2.4, 0.3)), 0.25), *[(f"m:man+{0.15 + 0.17 * i:.2f}", "pau", dict(armL=(-2.4, 0.1 if i % 2 else 0.55)), 0.16) for i in range(5)],
        # his name was Paul
        *place("b1-0.10", "road", "pau"), *thing("b1-0.10", "rkA", -1.35, 2.0, 0.4, 1.1), *thing("b1-0.10", "ol", 1.30, 2.1, 0.0, 1.2), *who("b1-0.10", "pau", 0.0, 0.0, 0.0, s=1.02),
        *place("m:hunt-0.12", "road", "pau", "f2", "f3", things=("chn",)), *thing("m:hunt-0.12", "rkA", -1.35, 2.0, 0.4, 1.1), *thing("m:hunt-0.12", "ol", 1.30, 2.1, 0.0, 1.2), *who("m:hunt-0.12", "pau", -0.70, 0.0, PI2 - 0.4, armR=(-1.5, 0.1), sad=0.6), *held("m:hunt-0.12", "chn", "pau.R", 0.0, -0.05, 0.0, 1.0), *who("m:hunt-0.12", "f2", 0.35, 0.10, PI2 - 0.2, arms=(-1.6, 0.5)), *who("m:hunt-0.12", "f3", 1.05, 0.55, PI2 - 0.2, arms=(-1.6, 0.5)), ("m:hunt-0.05", "pau", dict(x=-0.25), 1.8), ("m:hunt-0.05", "f2", dict(x=0.95), 1.8), ("m:hunt-0.05", "f3", dict(x=1.70), 1.8),
        *place("m:now-0.12", "room", "pau", "f1", "f2", "f3", things=("warm",)), *room("m:now-0.12"), *who("m:now-0.12", "pau", 0.0, 0.05, 0.0, joy=1.0, arms=(-0.6, 0.45)), *who("m:now-0.12", "f1", -0.66, 0.10, 0.5, joy=1.0), *who("m:now-0.12", "f2", 0.66, 0.10, -0.5, joy=1.0), *who("m:now-0.12", "f3", 0.36, 0.62, -0.1, joy=1.0), ("m:now+0.6", "f1", dict(armL=(-1.2, 0.0)), 0.35),
        # some people wanted to get rid of him
        *place("b2-0.10", "road", "a1", "a2", "w1"), *thing("b2-0.10", "rkA", -1.35, 2.0, 0.4, 1.1), *thing("b2-0.10", "ol", 1.30, 2.1, 0.0, 1.2), *who("b2-0.10", "a1", -0.42, 0.0, PI2 - 0.6, sad=1.0), *who("b2-0.10", "a2", 0.42, 0.0, -PI2 + 0.6, sad=1.0), *who("b2-0.10", "w1", 0.0, 0.65, 0.0), ("b2+0.4", "a1", dict(armL=(-2.0, 0.3)), 0.25), *[(f"b2+{0.7 + 0.2 * i:.1f}", "a1", dict(armL=(-1.7 if i % 2 else -2.1, 0.3)), 0.18) for i in range(6)], ("m:rid-0.1", "a2", dict(armR=(-1.6, 0.6)), 0.3),
        # they watched the gates
        *place("b3-0.10", "gate", "w1", "w2", things=("spA", "spB", "trA", "trB", "strs")), *gate("b3-0.10"), *thing("b3-0.10", "strs", 0.0, 6.0), *who("b3-0.10", "w1", -0.42, 0.30, 0.15), *who("b3-0.10", "w2", 0.42, 0.30, -0.15), *held("b3-0.10", "spA", "w1.R", 0.0, -0.04, 0.05, 0.95), *held("b3-0.10", "spB", "w2.L", 0.0, -0.04, 0.05, 0.95), *thing("b3-0.10", "trA", -1.05, 0.75, 0.0, 1.0, 1.25), *thing("b3-0.10", "trB", 1.05, 0.75, 0.0, 1.0, 1.25), ("m:all+0.0", "w1", dict(head=(0, 0, 0.6)), 0.4), ("m:all+0.0", "w2", dict(head=(0, 0, 0.6)), 0.4), ("m:all+0.9", "w1", dict(head=(0, 0, -0.6)), 0.4), ("m:all+0.9", "w2", dict(head=(0, 0, -0.6)), 0.4), ("m:way-0.1", "w1", dict(head=(0, 0, 0)), 0.3), ("m:way-0.1", "w2", dict(head=(0, 0, 0)), 0.3),
        # but there was a window, high up in the wall
        *place("b4-0.10", "wall", "w1", things=("lgt", "strs", "moonA", "spA")), *wall("b4-0.10"), *night("b4-0.10"), *who("b4-0.10", "w1", -1.25, -0.2, PI2 - 0.3, s=0.62), *held("b4-0.10", "spA", "w1.R", 0.0, -0.04, 0.05, 0.95), ("b4-0.05", "w1", dict(x=1.4), 4.0),
        *place("m:bas-0.12", "room", "f1", "f2", things=("warm", "bsk")), *room("m:bas-0.12"), *who("m:bas-0.12", "f1", -0.55, 0.25, 0.35, joy=0.8, arms=(-0.9, 0.35)), *who("m:bas-0.12", "f2", 0.55, 0.25, -0.35, joy=0.8, arms=(-0.9, 0.35)), *thing("m:bas-0.12", "bsk", 0.0, -0.15, 0.0, 2.1),
        # you want me to get in that?
        *place("b5-0.10", "room", "pau", "f1", "f2", things=("warm", "bsk")), *room("b5-0.10"), *thing("b5-0.10", "bsk", 0.0, -0.42, 0.0, 1.9), *who("b5-0.10", "pau", 0.0, 0.32, 0.0, s=0.98, head=(0.35, 0, 0)), *who("b5-0.10", "f1", -0.72, 0.30, 0.5, joy=1.0), *who("b5-0.10", "f2", 0.72, 0.30, -0.5, joy=1.0), ("m:you+0.1", "pau", dict(armL=(-1.2, 0.1), head=(0.2, 0, 0)), 0.3), ("m:you+0.8", "pau", dict(head=(0, 0.1, 0.35), arms=(-0.75, 0.9)), 0.3), *nod("m:you+0.9", "f1", 6), *nod("m:you+1.0", "f2", 6),
        # in the middle of the night, they let him down
        *place("b6-0.10", "wall", "pau", "f1", things=("lgt", "lft", "rope", "rope2", "strs", "moonA")), *wall("b6-0.10"), *night("b6-0.10"), *who("b6-0.10", "f1", 0.0, 1.05, 0.0, s=0.92, z=2.60, arms=(-1.2, -0.30), head=(0.30, 0, 0)), *thing("b6-0.10", "lft", 0.0, -0.10, 0.0, 1.0, 1.50), *thing("b6-0.10", "rope", 0.0, 0.0), *thing("b6-0.10", "rope2", 0.0, 0.0), *who("b6-0.10", "pau", 0.0, -0.09, 0.0, s=0.80, z=1.56, arms=(-0.9, 0.30)), ("b6-0.05", "lft", dict(z=0.70), 3.4), ("b6-0.05", "pau", dict(z=0.76), 3.4),
        *place("m:slow-0.12", "wall", "pau", things=("lgt", "lft", "rope", "rope2")), *wall("m:slow-0.12"), *thing("m:slow-0.12", "lft", 0.0, -0.10, 0.0, 1.0, 0.95), *thing("m:slow-0.12", "rope", 0.0, 0.0), *thing("m:slow-0.12", "rope2", 0.0, 0.0), *who("m:slow-0.12", "pau", 0.0, -0.09, 0.0, s=0.80, z=1.01, arms=(-0.9, 0.30), head=(0.30, 0, 0)), ("m:slow-0.05", "lft", dict(z=0.62, rz=0.12), 1.6), ("m:slow-0.05", "pau", dict(z=0.68), 1.6), ("m:slow+0.9", "pau", dict(arms=(-2.1, -0.28)), 0.3),
        *place("m:nobody-0.12", "wall", "pau", "w1", "w2", things=("lgt", "lft", "rope", "rope2", "strs", "spA", "spB")), *wall("m:nobody-0.12", 0.50), *thing("m:nobody-0.12", "strs", 0.0, 6.0), *thing("m:nobody-0.12", "lft", 0.50, -0.02, 0.0, 0.85, 1.35), *thing("m:nobody-0.12", "rope", 0.0, 0.0), *thing("m:nobody-0.12", "rope2", 0.0, 0.0), *who("m:nobody-0.12", "pau", 0.50, -0.01, 0.0, s=0.70, z=1.40, arms=(-2.1, -0.28), head=(0.3, 0, 0)), *who("m:nobody-0.12", "w1", -0.75, -0.35, PI2 - 0.5), *who("m:nobody-0.12", "w2", -0.05, -0.35, -PI2 + 0.5), *held("m:nobody-0.12", "spA", "w1.R", 0.0, -0.04, 0.05, 0.95), *held("m:nobody-0.12", "spB", "w2.L", 0.0, -0.04, 0.05, 0.95), ("m:nobody+0.1", "w1", dict(armL=(-1.0, 0.4)), 0.3),
        # and he told half the world. It was all hanging on one rope
        *place("b7-0.10", "road", "pau", things=("crw",)), *thing("b7-0.10", "rkA", -1.35, 2.4, 0.4, 1.1), *thing("b7-0.10", "ol", 1.30, 2.6, 0.0, 1.2), *who("b7-0.10", "pau", 0.0, -0.25, 0.0, s=0.98, joy=0.8, arms=(-1.3, 0.6)), *thing("b7-0.10", "crw", 0.0, 0.75), ("b7+1.4", "pau", dict(arms=(-2.0, 0.6)), 0.4),
        *place("m:that-0.12", "wall", "pau", things=("lgt", "lft", "rope", "rope2", "strs")), *wall("m:that-0.12"), *thing("m:that-0.12", "strs", 0.0, 6.0), *thing("m:that-0.12", "lft", 0.0, -0.10, 0.0, 1.0, 1.25), *thing("m:that-0.12", "rope", 0.0, 0.0), *thing("m:that-0.12", "rope2", 0.0, 0.0), *who("m:that-0.12", "pau", 0.0, -0.09, 0.0, s=0.80, z=1.31, arms=(-0.9, 0.30)), ("m:that-0.05", "lft", dict(z=1.0), 3.0), ("m:that-0.05", "pau", dict(z=1.06), 3.0),
        # we don't even know who was holding it
        *place("b8-0.10", "room", "f1", "f2", "f3", things=("warm", "rope")), *room("b8-0.10"), *[k for i, n in enumerate(("f1", "f2", "f3")) for k in who("b8-0.10", n, -0.52 + 0.60 * i, 0.12, -PI2 + 0.75, armR=(-1.05, -0.12), armL=(-1.08, -0.28), lean=-0.10)], *[(f"b8+{0.2 + 0.5 * i:.1f}", n, dict(lean=-0.18 if i % 2 == 0 else -0.08), 0.45) for i in range(9) for n in ("f1", "f2", "f3")], ("m:says-0.1", "f1", dict(joy=1.0), 0.3), ("m:says+0.1", "f2", dict(joy=1.0), 0.3), ("m:says+0.3", "f3", dict(joy=1.0), 0.3),
        # who's holding your rope?
        *place("b9-0.10", "road", "pip", things=("bsk",)), *thing("b9-0.10", "rkA", -1.35, 2.0, 0.4, 1.1), *thing("b9-0.10", "ol", 1.30, 2.1, 0.0, 1.2), *thing("b9-0.10", "bsk", 0.10, -0.15, 0.0, 1.45), *pip("b9-0.10", 0.10, -0.13, 0.0, s=0.62, z=0.10), *nod("m:your+0.1", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 1.62), -90, 2, 5.0, 45, 0.05),
        ("m:hunt-0.12", (0.0, 0.0, 0.98), -90, 5, 3.6, 45, 0.05),
        ("m:now-0.12", (0.10, 0.1, 0.92), -90, 5, 4.5, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.86), -90, 7, 4.5, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.3, 1.15), -90, 5, 5.0, 45, 0.05),
        ("m:bas-0.12", (0.0, 0.2, 2.10), -90, -2, 7.2, 45, 0.05),
        ("b5-0.10", (0.0, 0.1, 0.78), -90, 8, 4.0, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.82), -90, 8, 4.3, 45, 0.05),
        ("m:slow-0.12", (0.0, 0.2, 2.15), -90, 0, 6.2, 45, 0.04),
        ("m:nobody-0.12", (0.0, 0.0, 1.42), -90, 3, 3.9, 45, 0.04),
        ("b7-0.10", (0.0, 0.0, 1.25), -90, 4, 5.4, 45, 0.04),
        ("m:that-0.12", (0.0, 0.2, 0.94), -90, 6, 5.0, 45, 0.05),
        ("b8-0.10", (0.0, 0.2, 2.25), -90, 0, 5.6, 45, 0.04),
        ("b9-0.10", (0.0, 0.1, 0.88), -90, 6, 4.0, 45, 0.05),
        (None, (0.05, 0.0, 0.56), -90, 7, 3.8, 45, 0.06),
    ],
    sfx=[("m:man+0.0", "boing.wav", 0.05), ("m:all+0.0", "iron_gate.wav", 0.04), ("m:bas-0.05", "clonk.wav", 0.05), ("m:slow+0.0", "squeak.wav", 0.04), ("m:slow+0.8", "squeak.wav", 0.04), ("m:your+0.0", "ding.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

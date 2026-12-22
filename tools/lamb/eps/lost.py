"""Little Lamb Stories EP19: Jesus in the temple at twelve (Luke 2:41-52)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
GX, GY = 0.0, 2.05                                   # the gate of Jerusalem
LINE = dict(c4=(0.0, -0.36), mary=(-0.62, -1.02), c2=(-1.10, -0.34), girl=(-1.24, -1.16), ass=(-2.28, -0.30), c3=(-2.40, -1.12), joseph=(-3.12, -1.04), c1=(-3.10, -0.34), kid=(-3.75, -0.98))
CROWD = ["c1", "c2", "c3", "c4", "girl", "kid", "ass"]
T4 = dict(t1=(-0.92, 0.60, PI2 - 0.35), t2=(0.92, 0.62, -PI2 + 0.35), t3=(-0.46, 1.22, 0.42), t4=(0.48, 1.24, -0.42))    # the teachers, round the boy
SEAT = (0.0, 0.42)
OFF, ON = dict(vis=0.0), dict(vis=1.0)


def caravan(t, x, dur, who=tuple(LINE)):
    """The whole company walks to where its leader is at x."""
    return [(t, n, dict(x=x + LINE[n][0], y=LINE[n][1], face=PI2), dur) for n in who]


def everyone(t, who, dur=0.04, **ch):
    return [(t, n, dict(ch), dur) for n in who]


def shake(t, n, k=0.45):
    """No."""
    return [(f"{t}+{0.20 * i:.2f}", n, dict(head=(0, 0, k * (1 if i % 2 else -1) * (i < 4))), 0.2) for i in range(5)]



EP = dict(
    slug="lost", title="LOST FOR THREE DAYS", ref="Luke 2",
    verse=["\u201cAnd Jesus increased in", "wisdom and stature, and in", "favour with God and man.\u201d"],
    verse_ref="LUKE 2:52 (KJV)",
    vo=dict(
        text=("Mary and Joseph once lost Jesus. For three days.\n"
              "He was twelve years old, and the family had gone to Jerusalem for the Passover.\n"
              "When it was over, they started home, in a big crowd of family and friends.\n"
              "They thought he was with the others. So they walked a whole day... before they went looking.\n"
              "\"Have you seen Jesus?\" Nobody had.\n"
              "They hurried back to Jerusalem. They searched... and searched.\n"
              "And after three days, they found him. In the temple! Sitting with the teachers, listening, and asking them questions.\n"
              "Everyone who heard him was amazed.\n"
              "\"Son, why did you do this to us?\" Mary said. \"We were so worried!\"\n"
              "\"Why were you looking for me?\" he asked. \"Didn't you know I had to be in my Father's house?\"\n"
              "They didn't understand what he meant. But he went home with them, and he obeyed them. And Mary kept it all in her heart.\n"
              "He was never really lost. He was right where he belonged.\n"
              "Have you ever lost someone in a crowd?"),
        beats=["Mary and", "He was twelve", "When it", "They thought", "\"Have you", "They hurried", "And after", "Everyone who", "\"Son", "\"Why were", "They didn't", "He was never", "Have you ever"],
        marks={"lost": "lost Jesus", "three": "three days", "jer": "Jerusalem for", "home": "started home", "crowd": "big crowd", "with": "with the others", "day": "whole day", "looking": "went looking", "nobody": "Nobody had",
               "search1": "searched...", "search2": "and searched", "found": "found him", "temple": "In the temple", "listen": "listening", "ask": "asking them", "amazed": "amazed", "why": "why did", "worried": "so worried",
               "me": "for me", "had": "I had to", "house": "Father's house", "under": "understand", "went": "went home", "obeyed": "obeyed", "heart": "her heart", "never": "never really", "right": "right where"}),
    music=dict(sad="b4", resolve="b6"),
    endcard_at="b12-0.2",
    set=dict(road=(-0.72, 1.25), hills=12, stones=10, sun=(-2.7, 4.4, 2.6), trees=[(-3.8, 1.5, 0.9), (3.8, 1.6, 0.9)], decor=[], clear=[(-2.7, 2.7, -1.4, 3.6)]),
    cast=dict(
        mary=dict(preset="woman2", x=-0.42, y=-0.55, face=0.5, sad=0.9),
        joseph=dict(preset="man4", x=0.48, y=-0.42, face=-0.5, sad=0.9),
        jesus=dict(preset="boy", robe=(0.93, 0.90, 0.83), hair=(0.24, 0.15, 0.09), h=0.62, x=0.0, y=0.5, s=0.0),
        c1=dict(preset="woman1", x=-1.9, y=0.32, face=PI2), c2=dict(preset="woman3", x=1.75, y=0.88, face=-PI2),
        c3=dict(preset="man1", x=3.0, y=0.88, face=-PI2), c4=dict(preset="man2", x=-2.5, y=1.42, face=PI2, s=0.0),
        girl=dict(preset="girl", x=-2.50, y=0.32, face=PI2), kid=dict(preset="boy", x=2.35, y=0.88, face=-PI2),
        ass=dict(kind="donkey", x=0, y=0, s=0.0, circles=((0.18, 0.26), (-0.22, 0.26))),
        t1=dict(preset="elder", x=T4["t1"][0], y=T4["t1"][1], face=T4["t1"][2], kneel=0.75, s=0.0),
        t2=dict(preset="man3", robe=(0.30, 0.38, 0.58), cloth=(0.94, 0.91, 0.84), beard_col=(0.55, 0.52, 0.48), sash="gold", x=T4["t2"][0], y=T4["t2"][1], face=T4["t2"][2], kneel=0.75, s=0.0),
        t3=dict(preset="man1", robe=(0.84, 0.80, 0.72), cloth=(0.56, 0.20, 0.18), sash=(0.70, 0.55, 0.20), x=T4["t3"][0], y=T4["t3"][1], face=T4["t3"][2], kneel=0.75, s=0.0),
        t4=dict(preset="man3", robe=(0.40, 0.46, 0.34), cloth=(0.86, 0.80, 0.64), beard_col=(0.88, 0.86, 0.82), sash=(0.70, 0.55, 0.20), x=T4["t4"][0], y=T4["t4"][1], face=T4["t4"][2], kneel=0.75, s=0.0),
        pip=dict(kind="pip", x=1.35, y=-0.75, face=-0.5, s=0.0),
    ),
    props=dict(
        gate=dict(kind="gate", x=GX, y=GY, vis=1.0), court=dict(kind="court", x=0.0, y=0.45, vis=0.0),
        urn=dict(kind="urn", x=-1.62, y=1.02, vis=0.0, s=1.5), bask=dict(kind="basket", x=1.42, y=0.92, vis=0.0, s=1.7, args=dict(loaves=0, fish=0)),
        home=dict(kind="house", x=2.35, y=1.15, vis=0.0, s=1.15), scroll=dict(kind="scroll", hold="t1.robe", x=0.0, y=-0.40, z=0.42, vis=0.0),
    ),
    keys=[
        # where is he?
        *[("0", n, dict(x=x), 5.6) for n, x in (("c1", 0.2), ("c2", -0.9), ("c3", 0.35), ("c4", -0.3), ("girl", -0.45), ("kid", -0.28))],
        ("0.1", "mary", dict(head=(0, 0, -0.9)), 0.5), ("0.3", "joseph", dict(head=(0, 0, 0.9), armR=(-2.35, 0.25)), 0.5), ("0.9", "mary", dict(face=-0.6, head=(0, 0, 0.6), arms="open"), 0.5),
        ("m:lost", "joseph", dict(face=0.6, head=(0, 0, -0.7)), 0.5), ("m:lost+0.2", "mary", dict(face=0.7, armL="down", armR=(-2.2, 0.3)), 0.5), ("m:three-0.3", "mary", dict(face="@joseph", arms="pray", head=(0, 0, 0)), 0.4), ("m:three-0.2", "joseph", dict(face="@mary", arms="open", head=(0, 0, 0)), 0.4),
        # (cut) the three of them come to Jerusalem
        *everyone("b1", CROWD, s=0.0), ("b1", "jesus", dict(s=1.0, x=-1.55, y=-0.75, face=PI2 - 0.5, joy=1.0), 0.04), ("b1", "mary", dict(x=-2.25, y=-0.55, face=PI2, sad=0.0, joy=0.8, arms="down"), 0.04), ("b1", "joseph", dict(x=-0.85, y=-0.45, face=PI2, sad=0.0, joy=0.8, arms="down"), 0.04),
        ("b1+0.05", "jesus", dict(x=0.02, y=-0.62), 2.7), ("b1+0.05", "mary", dict(x=-0.70), 2.7), ("b1+0.05", "joseph", dict(x=0.78), 2.7),
        ("b1+2.8", "jesus", dict(face=0.0, arms="open"), 0.35), ("m:jer-0.3", "jesus", dict(face=2.65, armL="down", armR="up"), 0.45), ("m:jer", "mary", dict(face=2.75, head=(-0.2, 0, 0)), 0.45), ("m:jer+0.1", "joseph", dict(face=-2.75, head=(-0.2, 0, 0)), 0.45),
        # (cut) home again, everybody together... and one of them stays
        *everyone("b2", CROWD, s=1.0, joy=0.6), *everyone("b2", ("mary", "joseph"), head=(0, 0, 0), arms="down"), *caravan("b2", 1.05, 0.04), *caravan("b2+0.05", 3.05, "b3-0.02"), ("b2", "girl", dict(s=1.0), 0.04),
        ("b2", "jesus", dict(x=-0.10, y=0.52, face=0.9, arms="down", head=(0, 0, 0)), 0.04), # (cut) the last of them go; he turns round and walks back in
        *everyone("m:home+0.6", ("c4", "c2", "girl", "mary", "c3"), s=0.0), ("m:home+0.6", "jesus", dict(x=-0.12, y=0.35, face=0.9, joy=0.6), 0.04),
        *[("m:home+0.6", n, dict(x=x, y=y), 0.04) for n, x, y in (("joseph", 0.55, -0.98), ("c1", 1.05, -0.36), ("kid", 0.02, -0.95), ("ass", 1.95, -0.60))], *[("m:home+0.65", n, dict(x=x), "b3-0.02") for n, x in (("joseph", 2.25), ("c1", 2.75), ("kid", 1.72), ("ass", 3.45))],
        ("m:home+1.5", "jesus", dict(face=PI - 0.35), 0.5), ("m:crowd+0.45", "jesus", dict(x=0.0, y=1.0, face=PI), 0.8), ("m:crowd+1.25", "jesus", dict(y=2.75), 1.45), ("b3-0.03", "jesus", dict(s=0.0), 0.02),
        # (cut) a whole day on the road
        ("b3", "gate", OFF, 0.04), ("b3", "jesus", dict(s=0.0), 0.04), *everyone("b3", ("c4", "c2", "girl", "mary", "c3"), s=1.0), *caravan("b3", 0.95, 0.04), *caravan("b3+0.05", 2.55, "m:looking-0.4"),
        ("m:with-0.3", "mary", dict(head=(0, 0, 0.9)), 0.5), ("m:with+0.9", "mary", dict(head=(0, 0, 0)), 0.5), ("m:with+0.2", "joseph", dict(armR=(-1.5, 0.2)), 0.4), ("m:with+1.2", "joseph", dict(armR="down"), 0.4),
        ("m:looking-0.2", "mary", dict(face=-0.4, joy=0.0, sad=0.6, head=(0, 0, 0.6)), 0.4), ("m:looking-0.1", "joseph", dict(face=0.5, joy=0.0, sad=0.6, head=(0, 0, -0.6), armR=(-2.35, 0.25)), 0.4),
        # have you seen him?
        *everyone("b4", ("girl", "kid", "c1"), s=0.0), ("b4", "ass", dict(x=2.35, y=0.55, face=-0.7), 0.04), ("b4", "mary", dict(x=-0.80, y=-0.62, face=PI2 - 0.35, head=(0, 0, 0), arms="open", sad=0.8), 0.04), ("b4", "c2", dict(x=-0.05, y=-0.52, face=-PI2 + 0.35, joy=0.0), 0.04),
        ("b4", "joseph", dict(x=1.45, y=-0.30, face=-PI2 + 0.3, head=(0, 0, 0), arms="open", sad=0.8), 0.04), ("b4", "c3", dict(x=0.74, y=-0.22, face=PI2 - 0.3, joy=0.0), 0.04), ("b4", "c4", dict(x=-1.75, y=0.15, face=0.9, joy=0.0), 0.04),
        ("b4+0.8", "mary", dict(arms="pray"), 0.4), *shake("m:nobody-0.5", "c2"), *shake("m:nobody-0.35", "c3"), ("m:nobody-0.4", "c2", dict(arms="open", sad=0.5), 0.35), ("m:nobody-0.3", "c3", dict(arms="open", sad=0.5), 0.35), *shake("m:nobody-0.2", "c4"),
        # (cut) back, as fast as they can
        *everyone("b5", CROWD, s=0.0), ("b5", "mary", dict(x=1.75, y=-0.95, face=-PI2, lean=0.22, arms=(-0.7, 0.35)), 0.04), ("b5", "joseph", dict(x=1.05, y=-0.45, face=-PI2, lean=0.22, arms="down", head=(0, 0, 0)), 0.04), ("b5+0.05", "mary", dict(x=-1.75), 2.3), ("b5+0.05", "joseph", dict(x=-2.45), 2.3),
        # (cut) searching the city
        *[("m:search1-0.55", n, ON, 0.04) for n in ("gate", "urn", "bask")], ("m:search1-0.55", "joseph", dict(x=-1.10, y=0.55, face=-2.35, lean=0.0), 0.04), ("m:search1-0.55", "mary", dict(x=0.25, y=-0.45, face=0.6, lean=0.0, arms="down"), 0.04),
        ("m:search1-0.55", "c1", dict(s=1.0, x=0.95, y=-0.30, face=-0.9, joy=0.0, arms="down"), 0.04), *shake("m:search1-0.3", "c1"), ("m:search1-0.4", "joseph", dict(lean=0.55, head=(0.4, 0, 0), arms="reach"), 0.45), ("m:search1-0.4", "mary", dict(face=PI2 - 0.4, arms="open"), 0.4),
        ("m:search2-0.35", "joseph", dict(lean=0.0, head=(0, 0, 0.5), face=0.3, arms="open"), 0.4), ("m:search2-0.45", "mary", dict(x=0.62, y=0.62, face=2.25, arms="down"), 0.7), ("m:search2-0.45", "c1", dict(x=2.2, y=-0.35, face=PI2), 1.4), ("m:search2+0.3", "mary", dict(lean=0.5, head=(0.4, 0, 0), arms="reach"), 0.4),
        # (cut) the third day, in the temple
        *[("b6", n, OFF, 0.04) for n in ("gate", "urn", "bask")], ("b6", "court", ON, 0.04), ("b6", "c1", dict(s=0.0), 0.04), ("b6", "mary", dict(x=-0.95, y=-0.98, face=0.35, lean=0.0, head=(0.25, 0, 0), arms="down", sad=1.0), 0.04), ("b6", "joseph", dict(x=-0.25, y=-0.92, face=0.1, head=(0.2, 0, 0), arms="down", sad=1.0), 0.04),
        ("b6+0.05", "mary", dict(x=-0.42), 1.7), ("b6+0.05", "joseph", dict(x=0.36), 1.7), ("m:found-0.45", "joseph", dict(head=(0, 0, 0), sad=0.0, joy=0.6, face=-0.2), 0.3), ("m:found-0.3", "mary", dict(head=(0, 0, 0), sad=0.0, joy=0.9, face=0.2), 0.3), ("m:found", "joseph", dict(armR="point"), 0.3), ("m:found+0.1", "mary", dict(arms="pray"), 0.35),
        *everyone("m:temple-0.35", tuple(T4), s=1.0), ("m:temple-0.35", "scroll", ON, 0.04), ("m:temple-0.35", "jesus", dict(s=1.0, x=SEAT[0], y=SEAT[1], face=0.0, kneel=0.7, joy=0.6, arms="hold", head=(0, 0, 0)), 0.04),
        ("m:temple-0.35", "mary", dict(x=-1.98, y=-0.72, face=PI2 + 0.5, joy=0.8, arms="pray"), 0.04), ("m:temple-0.35", "joseph", dict(x=-2.10, y=-0.05, face=PI2 + 0.2, joy=0.8, arms="down"), 0.04), ("m:temple-0.35", "pip", dict(s=0.62, x=1.55, y=-0.55, face=-0.9), 0.04),
        ("m:temple+0.9", "jesus", dict(face=-0.55, head=(0, 0, -0.35)), 0.5), ("m:temple+1.0", "t1", dict(armR=(-1.5, 0.3), lean=0.12), 0.4), ("m:listen-0.2", "jesus", dict(head=(0.08, 0.12, -0.45)), 0.4),
        ("m:ask-0.35", "t1", dict(armR="hold", lean=0.0), 0.4), ("m:ask-0.15", "jesus", dict(face=0.55, head=(0, 0, 0.35), armR=(-2.0, 0.35)), 0.4), ("m:ask+0.2", "t2", dict(lean=0.18, head=(0, 0, 0)), 0.5), ("m:ask+1.0", "jesus", dict(armR="open", armL="open"), 0.4),
        # amazed
        ("b7", "jesus", dict(face=0.1, head=(0, 0, 0), arms="open"), 0.4), ("b7+0.2", "t3", dict(head=(0, 0, 0.8), joy=0.9, arms="open"), 0.4), ("b7+0.35", "t4", dict(head=(0, 0, -0.8), joy=0.9, arms="open"), 0.4), ("m:amazed-0.4", "t2", dict(arms="up", joy=1.0, lean=0.0), 0.4), ("m:amazed-0.25", "t1", dict(head=(-0.2, 0, 0), joy=1.0), 0.4),
        # his mother
        ("b8-0.35", "jesus", dict(kneel=0.0, y=0.02, face=-0.5, arms="down", head=(0, 0, 0)), 0.5), ("b8-0.6", "mary", dict(x=-0.62, y=-0.06, face=PI2, arms="open", sad=0.7, joy=0.0), 0.85), ("b8-0.35", "joseph", dict(x=0.02, y=-0.95, face=PI, arms="down", sad=0.6, joy=0.0), 0.04),
        ("b8-0.30", "joseph", dict(x=0.70, y=-0.10, face=-PI2), 0.8), *everyone("b8-0.2", tuple(T4), 0.5, arms="down", head=(0, 0, 0)),
        ("b8+0.35", "mary", dict(arms="hug", lean=0.22, kneel=0.18), 0.4), ("m:why+0.2", "mary", dict(arms="reach", head=(0.1, 0, 0)), 0.4), ("m:worried-0.6", "mary", dict(armR=(-1.5, -0.55), armL="open", sad=1.0), 0.4), ("m:worried", "joseph", dict(arms="open"), 0.4),
        # my Father's house
        ("b9", "jesus", dict(joy=0.7, head=(-0.1, 0, 0), face=-0.55), 0.35), ("m:me-0.3", "jesus", dict(arms="open"), 0.35), ("m:me+0.2", "mary", dict(arms="down", lean=0.0, kneel=0.0, sad=0.5), 0.5), ("b9+1.5", "joseph", dict(arms="down"), 0.4), ("m:had-0.3", "jesus", dict(face=0.0, armL="down", armR=(-1.2, 0.6)), 0.4), ("m:house-0.35", "jesus", dict(armR=(-2.35, 0.85), armL="open", joy=1.0, head=(-0.25, 0, 0.35)), 0.4),
        ("b10-0.1", "jesus", dict(arms="down", head=(0, 0, 0)), 0.4), ("m:under-0.1", "mary", dict(face=0.7, head=(0, 0.15, 0.6), sad=0.3, armR=(-2.2, -0.30)), 0.4), ("m:under-0.3", "joseph", dict(face=-0.7, head=(0, -0.15, -0.6), sad=0.3, arms="open"), 0.4),
        # (cut) home, together
        ("m:went-0.55", "court", OFF, 0.04), ("m:went-0.55", "scroll", OFF, 0.04), *everyone("m:went-0.55", tuple(T4), s=0.0), ("m:went-0.55", "pip", dict(s=0.0), 0.04), ("m:went-0.55", "home", ON, 0.04), ("m:went-0.55", "ass", dict(s=1.0, x=-2.15, y=-0.45, face=PI2), 0.04),
        ("m:went-0.55", "mary", dict(x=-1.02, y=-0.88, face=PI2, sad=0.0, joy=0.9, arms="down", head=(0, 0, 0)), 0.04), ("m:went-0.55", "jesus", dict(x=-0.30, y=-0.92, face=PI2, joy=1.0, arms="down"), 0.04), ("m:went-0.55", "joseph", dict(x=0.42, y=-0.72, face=PI2, sad=0.0, joy=0.9, arms="down", head=(0, 0, 0)), 0.04),
        *[("m:went-0.5", n, dict(x=x), "m:heart-1.0") for n, x in (("mary", 0.18), ("jesus", 0.90), ("joseph", 1.62), ("ass", -0.95))], ("m:obeyed-0.4", "jesus", dict(head=(0, 0, 0.7)), 0.4), ("m:obeyed+0.6", "jesus", dict(head=(0, 0, 0)), 0.4),
        ("m:heart-0.95", "mary", dict(face=0.25, armR=(-1.05, -0.55), armL="down"), 0.5), ("m:heart-0.2", "mary", dict(head=(0.12, 0, 0.1), armL=(-1.05, -0.55)), 0.5),
        # (cut) right where he belonged
        ("b11", "court", ON, 0.04), ("b11", "home", OFF, 0.04), ("b11", "ass", dict(s=0.0), 0.04), ("b11", "scroll", ON, 0.04), *everyone("b11", tuple(T4), s=1.0, joy=0.8), ("b11", "jesus", dict(x=0.0, y=0.02, face=0.0, joy=1.0, arms="open", head=(0, 0, 0)), 0.04),
        ("b11", "mary", dict(x=-0.86, y=-0.12, face=PI2 - 0.6, arms="pray", joy=0.9, head=(0, 0, 0)), 0.04), ("b11", "joseph", dict(x=0.88, y=-0.12, face=-PI2 + 0.6, arms="down", joy=0.9, head=(0, 0, 0)), 0.04), ("b11", "pip", dict(s=0.62, x=1.38, y=-0.78, face=-0.4), 0.04),
        ("m:right-0.2", "jesus", dict(arms=(-2.45, 0.42)), 0.45), ("m:right+1.2", "jesus", dict(arms="open"), 0.5), ("b12+0.4", "pip", dict(look=1.0, face=-0.2), 0.8),
    ],
    shots=[
        ("b1", (0, 0.2, 0.92), -90, 6, 5.6, 44, -0.36),
        ("b2", (0.0, 0.5, 1.10), -94, 5, 7.4, 44, 0.05),
        ("m:home+0.6", (0.15, 0.6, 1.00), -87, 10, 7.4, 44, 0.05),
        ("b3", (0.18, 0.8, 0.95), -93, 9, 5.8, 45, 0.06),
        ("b4", [("b3", (-0.55, -0.6, 0.92)), ("m:looking", (0.95, -0.6, 0.92))], -92, 7, 6.6, 44, 0.04),
        ("b5", (0.28, -0.3, 0.92), -90, 6, 6.7, 45, 0.05),
        ("m:search1-0.55", [("b5", (0.9, -0.6, 0.85)), ("m:search1-0.55", (-1.2, -0.6, 0.85))], -90, 6, 5.6, 44, 0.04),
        ("m:search2-0.5", (-0.48, 0.3, 0.95), -94, 9, 6.6, 45, 0.05),
        ("b6", (0.45, 0.4, 0.85), -82, 9, 4.6, 46, 0.05),
        ("m:temple-0.35", (0.0, -0.8, 0.95), -90, 5, 3.6, 50, 0.05),
        ("m:listen-0.4", (0, 0.5, 0.85), -90, 12, 6.2, 44, 0.05),
        ("b7", (0, 0.55, 0.66), -90, 13, 5.4, 46, 0.05),
        ("b8-0.4", (0, 0.9, 0.76), -90, 10, 5.2, 47, 0.05),
        ("b9", (0.02, 0.0, 0.90), -90, 6, 4.9, 48, 0.05),
        ("b10", "@jesus", -88, 5, 2.7, 52, 0.06),
        ("m:went-0.55", (0.02, 0.0, 0.92), -90, 6, 4.9, 48, 0.05),
        ("m:heart-0.9", [("m:went-0.55", (0.05, -0.6, 0.9)), ("m:heart-0.9", (0.75, -0.6, 0.9))], -91, 7, 6.0, 44, 0.05),
        ("b11", "@mary", -88, 5, 2.6, 52, 0.06),
        ("b12", (0, 0.35, 1.05), -90, 7, 6.6, 44, 0.05),
        ("end-3.4", "@jesus|mary", -92, 6, 3.6, 50, 0.05),
        (None, "@pip", -93, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:three-0.2", "b1", "joseph", "3 DAYS"), ("b1+0.6", "m:jer-0.4", "jesus", "12 YEARS OLD")],
    sfx=[("m:found-0.1", "sparkle.wav", 0.12), ("m:nobody-0.4", "ding.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

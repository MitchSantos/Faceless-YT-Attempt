"""Little Lamb Stories EP121: seven words (Luke 18:9-14). Family-friendly: a very long prayer and a very short one."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("court",), out=("oli",), street=("hA", "hB"))
WHO = ("pha", "tax", "jesus", "f1", "f2", "pip")
THINGS = ("crw", "tbx", "plA", "cnA", "tL", "tR", "gleam", "loafA", "crownG", "cn1", "cn2", "tab", "bowA")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P, M = st.P, st.P.stage_matrix()
    c = st.state["crw"]
    if c["vis"] > 0.5:
        P.guests_pose(st.A["crw"]["root"], t, 0.0)
    for n, sd in (("tL", -1), ("tR", 1)):
        P.tear_pose(st, t, n, "tax", sd, st.T("b7") - 0.3 + (0.6 if sd > 0 else 0.0))


def room(t):
    return thing(t, "court", 0.0, 0.75)


def pha(t, x, y, face, **ch):
    return who(t, "pha", x, y, face, **ch)


def tax(t, x, y, face, **ch):
    return who(t, "tax", x, y, face, **{**dict(sad=0.8, head=(0.32, 0, 0)), **ch})


def beat_(t0, n=3, dt=0.5):
    """He hits his chest with his hand."""
    return [k for i in range(n) for k in ((f"{t0}+{dt * i:.2f}", "tax", dict(armR=(-1.45, -0.20)), 0.16), (f"{t0}+{dt * i + 0.20:.2f}", "tax", dict(armR=(-1.70, -0.47)), 0.10))]


EP = dict(
    slug="twomen", title="ONLY SEVEN WORDS", ref="Luke 18",
    verse=["\u201cGod be merciful to me a sinner.\u201d"],
    verse_ref="LUKE 18:13 (KJV)",
    vo=dict(
        text=("Two men went to pray. And one of them only talked about himself.\n"
              "Jesus told this story. The first man was important. And everybody thought he was so good.\n"
              "And he stood up tall. \"God, thank you that I'm not like other people. I don't steal. I don't cheat. And I'm not like that man over there!\"\n"
              "\"I skip my dinner twice a week! And I give away a tenth of everything!\"\n"
              "Did you hear it? He didn't ask God for one single thing.\n"
              "And the other man stood way in the back. He was a tax collector. And nobody liked him.\n"
              "He didn't even dare to look up. He hit his chest with his hand. And he said seven words.\n"
              "\"God, be merciful to me, a sinner.\"\n"
              "And Jesus said, \"That man went home right with God. And the first one didn't.\"\n"
              "If you only had seven words for God... what would you say?"),
        beats=["Two men went to", "Jesus told this story.", "And he stood up", "\"I skip my dinner", "Did you hear it?", "And the other man", "He didn't even dare", "\"God, be merciful to", "And Jesus said, \"That", "If you only had"],
        marks={"one": "And one of them", "first": "The first man", "every": "And everybody", "god": "\"God, thank", "like": "that I'm not", "steal": "I don't steal", "cheat": "I don't cheat", "that": "And I'm not like", "skip": "\"I skip", "give": "And I give", "ask": "He didn't ask", "tax": "He was a tax", "nobody": "And nobody", "hit": "He hit his", "seven": "And he said seven", "right": "\"That man went", "firstd": "And the first one didn't", "only": "If you only", "what": "what would you"},
        hold=3.6),
    music=dict(sad="b5", resolve="b8"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:give+0.4", "b4-0.25", "1 OUT OF 10"), ("m:seven+0.1", "b7-0.25", "7 WORDS")],
    clip_ok=[(n, "*") for n in THINGS + ("court", "oli", "hA", "hB")],
    touch=[("f1", "f2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        pha=dict(preset="elder", robe=(0.22, 0.34, 0.54), cloth=(0.95, 0.92, 0.84), beard_col=(0.62, 0.58, 0.54), sash="gold", necklace="gold", brows=True, s=0.0), tax=dict(preset="man4", robe=(0.50, 0.36, 0.24), hair=(0.18, 0.11, 0.07), beard=True, brows=True, s=0.0), jesus=dict(preset="jesus", s=0.0),
        f1=dict(preset="man1", robe=(0.58, 0.44, 0.30), brows=True, s=0.0), f2=dict(preset="woman2", robe=(0.52, 0.34, 0.40), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        court=dict(kind="court", vis=0.0), oli=dict(kind="olive", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), crw=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 4), (0.44, 5)), s=0.80, gap=0.50)),
        tbx=dict(kind="taxbox", vis=0.0), plA=dict(kind="purse", vis=0.0), cnA=dict(kind="coins", vis=0.0), tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), loafA=dict(kind="loaf", vis=0.0), crownG=dict(kind="circlet", vis=0.0), tab=dict(kind="plaintable", vis=0.0, args=dict(L=1.1)), bowA=dict(kind="soupbowl", vis=0.0),
        cn1=dict(kind="hoard", vis=0.0), cn2=dict(kind="coin", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=14.0, r=0.5, count=40, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # two men went to pray, one only talked about himself
        *place("0", "room", "pha", "tax"), *room("0"), *pha("0", -0.34, 0.10, 0.0, arms=(-1.2, 0.8), joy=0.5), *tax("0", 0.62, 0.80, 0.2, s=0.86), ("m:one-0.1", "pha", dict(armL=(-0.8, 0.3), armR=(-1.70, -0.45), head=(-0.15, 0, 0)), 0.3), *nod("m:one+0.4", "pha", 3),
        # Jesus told this story: the first man was important
        *place("b1-0.10", "out", "jesus", things=("crw",)), *thing("b1-0.10", "oli", -1.15, 2.6, 0.0, 1.35), *thing("b1-0.10", "crw", 0.0, 0.85), *who("b1-0.10", "jesus", 0.0, 0.0, 0.0, arms=(-1.2, 0.7), joy=0.4),
        *place("m:first-0.12", "street", "pha", "f1", "f2"), *thing("m:first-0.12", "hA", -1.10, 2.0, 0.20, 1.35), *thing("m:first-0.12", "hB", 1.25, 2.3, -0.25, 1.35), *pha("m:first-0.12", 0.0, 0.0, 0.0, arms="hips", head=(-0.18, 0, 0), eyes=0.3, joy=0.6), *who("m:first-0.12", "f1", -0.74, 0.30, 0.65, arms=(-1.4, -0.2), joy=0.6), *who("m:first-0.12", "f2", 0.74, 0.30, -0.65, arms=(-1.4, -0.2), joy=0.6), *nod("m:every+0.0", "f1", 4), *nod("m:every+0.1", "f2", 4),
        # "God, thank you that I'm not like other people"
        *place("b2-0.10", "room", "pha"), *room("b2-0.10"), *pha("b2-0.10", 0.0, 0.05, 0.0, arms=(-0.4, 0.1), joy=0.4), ("b2+0.3", "pha", dict(head=(-0.2, 0, 0), z=0.05), 0.4), ("m:god-0.1", "pha", dict(arms=(-2.5, 0.5), z=0.0), 0.35), ("m:like-0.1", "pha", dict(armL=(-1.4, 0.8), armR=(-1.70, -0.45), head=(-0.1, 0, 0.2)), 0.35),
        *place("m:steal-0.12", "room", "pha"), *room("m:steal-0.12"), *pha("m:steal-0.12", 0.0, 0.0, 0.0, joy=0.4, armR=(-1.70, -0.45), head=(-0.12, 0, 0), eyes=0.4), *shake("m:steal+0.1", "pha", 4, 0.24, 0.14), *shake("m:cheat+0.1", "pha", 4, 0.24, 0.14), ("m:cheat-0.05", "pha", dict(armL=(-1.5, 0.5)), 0.25),
        *place("m:that-0.12", "room", "pha", "tax"), *room("m:that-0.12"), *pha("m:that-0.12", -0.38, -0.05, 0.25, sad=-0.4), *tax("m:that-0.12", 0.62, 0.85, 0.1, s=0.86), ("m:that+0.4", "pha", dict(armL=(-1.55, 1.05), head=(-0.05, 0, 0.55), face=0.45), 0.3),
        # I skip my dinner twice a week, and I give away a tenth
        *place("b3-0.10", "room", "pha", things=("tab", "bowA", "loafA")), *room("b3-0.10"), *thing("b3-0.10", "tab", 0.0, -0.20), *thing("b3-0.10", "bowA", 0.18, -0.24, 0.0, 1.0, 0.44), *thing("b3-0.10", "loafA", -0.24, -0.24, 0.3, 0.9, 0.505), *pha("b3-0.10", 0.0, 0.42, 0.0, head=(-0.1, 0, -0.3), eyes=0.6, armL=(-1.5, 0.35), joy=0.4), ("m:skip+0.8", "bowA", dict(x=0.44), 0.5), ("m:skip+0.8", "loafA", dict(x=-0.42), 0.5),
        *place("m:give-0.12", "room", "pha", things=("cn2",)), *room("m:give-0.12"), *pha("m:give-0.12", 0.0, 0.05, 0.0, joy=0.6, armR=(-0.8, 0.3)), *thing("m:give-0.12", "cn2", 0.0, -0.05, 0.0, 1.5, 0.05, hold="pha.L"), ("m:give+0.0", "pha", dict(armL=(-2.5, 0.35), head=(-0.15, 0, -0.2)), 0.35), *hop("m:give+0.6", "pha", 2, 0.04, 0.14),
        # he didn't ask God for one single thing
        *place("b4-0.10", "room", "pha", "pip"), *room("b4-0.10"), *pha("b4-0.10", 0.26, 0.42, 0.0, arms="hips", head=(-0.18, 0, 0), eyes=0.4, joy=0.5), *pip("b4-0.10", -0.36, -0.35, 0.2, s=0.70), ("m:ask-0.1", "pip", dict(head=(0, 0, 0.55)), 0.3), ("m:ask+0.9", "pip", dict(head=(0, 0.14, 0)), 0.3), *shake("m:ask+1.4", "pip", 3, 0.22, 0.15),
        # the other man stood way in the back
        *place("b5-0.10", "room", "tax"), *room("b5-0.10"), *tax("b5-0.10", 0.40, 1.55, 0.0),
        *place("m:tax-0.12", "street", "tax", "f1", "f2", things=("tab", "tbx", "plA")), *thing("m:tax-0.12", "hA", -1.10, 2.0, 0.20, 1.35), *thing("m:tax-0.12", "hB", 1.25, 2.3, -0.25, 1.35), *thing("m:tax-0.12", "tab", 0.0, -0.10), *thing("m:tax-0.12", "tbx", -0.22, -0.10, 0.0, 0.8, 0.44), *thing("m:tax-0.12", "plA", 0.26, -0.12, 0.0, 1.0, 0.44), *tax("m:tax-0.12", 0.0, 0.40, 0.0, head=(0.08, 0, 0), sad=0.3), *who("m:tax-0.12", "f1", -0.80, 0.42, 0.5, sad=-0.6, s=0.88), *who("m:tax-0.12", "f2", 0.80, 0.42, -0.5, sad=-0.6, s=0.88), ("m:nobody-0.05", "f1", dict(face=-0.9, arms=(-1.35, -0.32)), 0.35), ("m:nobody+0.05", "f2", dict(face=0.9, arms=(-1.35, -0.32)), 0.35), ("m:nobody+0.3", "tax", dict(sad=0.9, head=(0.25, 0, 0)), 0.4),
        # he didn't dare to look up; he hit his chest
        *place("b6-0.10", "room", "tax"), *room("b6-0.10"), *tax("b6-0.10", 0.0, 0.05, 0.0, arms=(-0.6, -0.1)), ("b6+0.9", "tax", dict(head=(0.05, 0, 0)), 0.4), ("b6+1.5", "tax", dict(head=(0.38, 0, 0)), 0.35), *beat_("m:hit+0.1", 3, 0.5),
        *place("m:seven-0.12", "room", "tax"), *room("m:seven-0.12"), *tax("m:seven-0.12", 0.0, 0.05, 0.0, armR=(-1.70, -0.47)),
        # God, be merciful to me, a sinner
        *place("b7-0.10", "room", "tax", things=("tL", "tR")), *room("b7-0.10"), *tax("b7-0.10", 0.0, 0.0, 0.15, kneel=0.75, armR=(-1.70, -0.47), sad=1.0, head=(0.25, 0, 0)), *beat_("b7+0.5", 2, 0.9),
        # that man went home right with God
        *place("b8-0.10", "room", "jesus"), *room("b8-0.10"), *who("b8-0.10", "jesus", 0.0, 0.0, 0.0, arms=(-1.2, 0.7), joy=0.5),
        *place("m:right-0.12", "street", "tax", things=("gleam",)), *thing("m:right-0.12", "hA", -1.10, 2.0, 0.20, 1.35), *thing("m:right-0.12", "hB", 1.25, 2.3, -0.25, 1.35), *tax("m:right-0.12", -0.45, 0.0, PI2 - 0.6, sad=0.0, joy=1.0, head=(-0.05, 0, 0), walk=1.0), ("m:right+0.0", "tax", dict(x=0.35), 2.4), *thing("m:right-0.12", "gleam", 0.0, -0.10, 0.0, 0.02, 0.80), ("m:right+0.3", "gleam", dict(s=0.9), 0.5),
        *place("m:firstd-0.12", "room", "pha"), *room("m:firstd-0.12"), *pha("m:firstd-0.12", 0.0, 0.0, 0.0, arms="hips", head=(-0.12, 0, 0), eyes=0.4), ("m:firstd+0.7", "pha", dict(eyes=0.0, head=(0.05, 0.14, 0), sad=0.7, arms=(-0.3, 0.1)), 0.3),
        # if you only had seven words for God
        *place("b9-0.10", "room", "pip"), *room("b9-0.10"), *pip("b9-0.10", 0.0, -0.40, PI2 - 0.4, s=0.76), ("b9+0.8", "pip", dict(face=0.0), 0.4), *nod("m:what-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.08, 0.2, 0.94), -90, 5, 4.2, 45, 0.10),
        ("m:first-0.12", (0.0, 0.2, 0.94), -90, 5, 4.2, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.94), -90, 5, 4.9, 45, 0.05),
        ("m:steal-0.12", (0.0, 0.0, 1.04), -90, 2, 3.9, 45, 0.08),
        ("m:that-0.12", (0.0, 0.0, 1.00), -90, 3, 2.9, 45, 0.06),
        ("b3-0.10", (0.08, 0.2, 0.92), -90, 6, 4.4, 45, 0.05),
        ("m:give-0.12", (0.0, 0.0, 0.84), -90, 6, 3.7, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 1.06), -90, 3, 3.6, 45, 0.06),
        ("b5-0.10", (0.0, 0.0, 0.80), -90, 7, 3.9, 45, 0.06),
        ("m:tax-0.12", (0.10, 0.4, 1.06), -90, 5, 5.4, 45, 0.10),
        ("b6-0.10", (0.0, 0.1, 0.86), -90, 7, 5.0, 45, 0.05),
        ("m:seven-0.12", (0.0, 0.0, 0.94), -90, 4, 3.6, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 1.00), -90, 3, 2.7, 45, 0.08),
        ("b8-0.10", (0.0, 0.0, 0.74), -90, 4, 2.9, 45, 0.10),
        ("m:right-0.12", (0.0, 0.0, 0.96), -90, 4, 3.6, 45, 0.05),
        ("m:firstd-0.12", (0.0, 0.0, 0.94), -90, 5, 4.4, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.98), -90, 4, 3.6, 45, 0.05),
        (None, (0.0, 0.0, 0.60), -90, 8, 3.5, 45, 0.08),
    ],
    sfx=[("m:give+0.6", "ding.wav", 0.05), ("m:hit+0.3", "stomp.wav", 0.03), ("m:hit+0.8", "stomp.wav", 0.03), ("m:right+0.3", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

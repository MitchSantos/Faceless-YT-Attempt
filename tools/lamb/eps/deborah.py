"""Little Lamb Stories EP115: I won't go without her (Judges 4). Family-friendly: the chariots only end up in a comic heap."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(palmS=("plm",), field=(), camp=("ct1", "ct2"), crest=("crg",))
WHO = ("deb", "bar", "w1", "w2", "cap", "pip")
THINGS = ("iron", "irons", "army", "horn", "sunP", "puffB", "helmC")
place = places(SETS, WHO, THINGS)
H = 0.95


def machinery(st, t):
    P, T = st.P, st.T
    for n in ("iron", "irons"):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.ironhost_pose(st.A[n]["root"], t, c["look"], c["wave"], 0.0)
    c = st.state["army"]
    if c["vis"] > 0.5:
        P.legion_pose(st.A["army"]["root"], t, c["look"], 0.0)
    P.puffs_pose(st.A["puffB"]["root"], (t - T("m:mess") + 1.4) / 3.0)


def palm(t, x=-0.85, y=1.05):
    return thing(t, "plm", x, y, 0.3, 1.15)


def camp(t):
    return thing(t, "ct1", -1.15, 2.05, 0.25, 0.95) + thing(t, "ct2", 1.25, 2.15, -0.25, 0.95)


def deb(t, x, y, face, **ch):
    return who(t, "deb", x, y, face, **ch)


def bar(t, x, y, face, **ch):
    return who(t, "bar", x, y, face, **ch)


def army(t, x=0.0, y=0.75, s=1.0, march=0.0):
    return thing(t, "army", x, y, 0.0, s) + [(t, "army", dict(look=march), 0.04)]


def talk(t, d=None, **ch):
    """Deborah on the left under her palm, Barak on the right."""
    return palm(t, -0.95, 1.10) + deb(t, -0.44, 0.0, PI2 - 0.45, **(d or {})) + bar(t, 0.46, 0.0, -PI2 + 0.45, **ch)


EP = dict(
    slug="deborah", title="I WON'T GO WITHOUT HER", ref="Judges 4",
    verse=["\u201cIf thou wilt go with me,", "then I will go: but if thou wilt not", "go with me, then I will not go.\u201d"],
    verse_ref="JUDGES 4:8 (KJV)",
    vo=dict(
        text=("He could have ten thousand men. But he said, \"I won't go without her.\"\n"
              "Her name was Deborah. She sat under a palm tree. And when people had a fight, they came to her. And she told them what was right.\n"
              "And for twenty years, a mean king had pushed her people around. He had nine hundred chariots. Of iron!\n"
              "So Deborah called for a man named Barak. \"God says, go! Take ten thousand men. And he'll hand them over to you.\"\n"
              "And Barak said, \"If you come with me, I'll go. But if you don't come... I won't.\"\n"
              "\"Then I'm coming,\" she said. And she got up, and she went with him.\n"
              "And there they were. Nine hundred chariots! And Deborah said, \"Get up! Today's the day! God is going ahead of you!\"\n"
              "And he ran down the mountain. And ten thousand men ran after him. And God threw those chariots into a big mess.\n"
              "And their captain jumped off his chariot... and he ran away on foot!\n"
              "Who makes you brave, just by coming along?"),
        beats=["He could have ten", "Her name was Deborah.", "And for twenty years,", "So Deborah called for", "And Barak said, \"If", "\"Then I'm coming,\" she", "And there they were.", "And he ran down", "And their captain jumped", "Who makes you brave,"],
        marks={"but": "But he said", "wont": "\"I won't go", "palm": "She sat under", "fight": "And when people", "told": "And she told", "king": "a mean king", "nine": "He had nine", "iron": "Of iron", "called": "So Deborah called", "god": "\"God says", "take": "Take ten", "hand": "And he'll hand", "if": "\"If you come", "dont": "But if you", "nope": "I won't.\" \"Then", "coming": "\"Then I'm", "got": "And she got", "went": "and she went", "there": "And there they", "nine2": "Nine hundred chariots! And Deborah", "up": "\"Get up", "day": "Today's the", "ahead": "God is going", "ran": "And he ran", "after": "And ten thousand men ran", "threw": "And God threw", "mess": "into a big", "cap": "And their captain", "foot": "and he ran away", "along": "coming along"},
        hold=3.6),
    music=dict(sad="m:king", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:king-0.12", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("b6-0.10", "dusk", 0.04), ("m:up-0.12", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("plm", "ct1", "ct2", "crg")],
    touch=[("deb", "bar"), ("w1", "w2")],
    set=dict(road=False, hills=0, stones=1, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.65), w=2.3, d=0.85, h=0.72)), ("mound", dict(at=(0.1, 4.80), w=2.0, d=0.8, h=0.58)), ("mound", dict(at=(2.1, 4.6), w=2.2, d=0.85, h=0.76))]),
    cast=dict(
        deb=dict(preset="woman2", robe=(0.62, 0.30, 0.36), cloth=(0.95, 0.86, 0.66), brows=True, sash="gold", s=0.0), bar=dict(preset="man4", robe=(0.28, 0.42, 0.56), hair=(0.16, 0.10, 0.06), beard=True, brows=True, sash=(0.80, 0.60, 0.28), s=0.0),
        w1=dict(preset="man1", robe=(0.58, 0.44, 0.28), brows=True, s=0.0), w2=dict(preset="man3", robe=(0.38, 0.48, 0.34), brows=True, s=0.0), cap=dict(preset="man4", robe=(0.36, 0.22, 0.24), hair=(0.10, 0.07, 0.05), beard=True, brows=True, sash=(0.70, 0.52, 0.24), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        plm=dict(kind="palm", vis=0.0), ct1=dict(kind="camptent", vis=0.0), ct2=dict(kind="camptent", vis=0.0), crg=dict(kind="crag", vis=0.0, args=dict(w=2.6, d=1.2, h=H)),
        iron=dict(kind="ironhost", vis=0.0), irons=dict(kind="ironhost", vis=0.0, args=dict(rows=((0.0, 3), (0.72, 4), (1.44, 4)), s=0.62, gap=0.92)), army=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 7), (1.32, 8)), s=0.72, gap=0.46, cols=[(0.30, 0.44, 0.56), (0.36, 0.50, 0.42), (0.52, 0.46, 0.32)], tag="deb")),
        horn=dict(kind="horn", vis=0.0), sunP=dict(kind="sunball", vis=0.0), puffB=dict(kind="puffs", vis=0.0, args=dict(x0=0.1, x1=1.4, count=30, r=0.36)), helmC=dict(kind="helmet", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # ten thousand men, but "I won't go without her"
        *place("0", "field", "bar", things=("army",)), *army("0"), *bar("0", 0.0, -0.05, 0.0, armL=(-0.8, 0.9), armR=(-0.8, 0.9)), ("m:but-0.1", "bar", dict(arms=(-1.5, -0.30), sad=0.3), 0.35), *shake("m:wont+0.0", "bar", 6, 0.26, 0.14),
        # Deborah under her palm tree
        *place("b1-0.10", "palmS", "deb"), *palm("b1-0.10", -0.55, 0.75), *deb("b1-0.10", 0.10, 0.10, 0.0, joy=0.3, kneel=0.0), ("m:palm-0.05", "deb", dict(kneel=0.75, arms=(-0.9, -0.2)), 0.6),
        *place("m:fight-0.12", "palmS", "deb", "w1", "w2"), *palm("m:fight-0.12", -0.10, 1.05), *deb("m:fight-0.12", 0.0, 0.60, 0.0, kneel=0.60), *who("m:fight-0.12", "w1", -0.70, -0.10, PI2 + 0.1, sad=-1.0, armL=(-1.6, 0.05)), *who("m:fight-0.12", "w2", 0.70, -0.10, -PI2 - 0.1, sad=-1.0, armR=(-1.6, 0.05)), *[(f"m:fight+{0.3 + 0.3 * i:.2f}", k, dict(lean=-0.12 if (i + j) % 2 else 0.0), 0.26) for i in range(7) for j, k in enumerate(("w1", "w2"))], ("m:told-0.1", "deb", dict(kneel=0.0, arms=(-1.3, 0.95)), 0.4), ("m:told+0.4", "w1", dict(armL=(-0.4, 0.1), sad=0.3, lean=0.0, face=PI - 0.5), 0.35), ("m:told+0.4", "w2", dict(armR=(-0.4, 0.1), sad=0.3, lean=0.0, face=PI + 0.5), 0.35), *nod("m:told+1.0", "deb", 3),
        # nine hundred chariots, of iron
        *place("b2-0.10", "camp", "w1", "w2"), *camp("b2-0.10"), *who("b2-0.10", "w1", -0.40, 0.0, 0.2, sad=1.0, head=(0.25, 0, 0)), *who("b2-0.10", "w2", 0.42, 0.05, -0.2, sad=1.0, head=(0.25, 0, 0)),
        *place("m:king-0.12", "field", "cap", things=("irons", "helmC")), *thing("m:king-0.12", "irons", 0.0, 1.0), ("m:king-0.12", "irons", dict(look=0.0, wave=0.0), 0.04), *who("m:king-0.12", "cap", 0.0, -0.05, 0.0, sad=-1.0, arms="hips"), *thing("m:king-0.12", "helmC", 0.0, 0.0, 0.0, 1.0, 1.205, hold="cap.robe"), ("m:king+1.0", "cap", dict(armL=(-1.6, 0.1)), 0.2), ("m:king+1.3", "cap", dict(armL=(-1.0, 0.1)), 0.2), ("m:king+1.6", "cap", dict(armL=(-1.6, 0.1)), 0.2),
        *place("m:nine-0.12", "field", things=("iron",)), *thing("m:nine-0.12", "iron", 0.0, 0.0), ("m:nine-0.12", "iron", dict(look=1.0, wave=0.0), 0.04), ("m:nine+0.0", "iron", dict(y=-0.45), 3.0),
        *place("m:iron-0.12", "field", things=("irons",)), *thing("m:iron-0.12", "irons", 0.0, 0.30, 0.0, 1.15), ("m:iron-0.12", "irons", dict(look=1.0, wave=0.0), 0.04), ("m:iron+0.0", "irons", dict(y=-0.15), 1.6),
        # Deborah called for Barak
        *place("b3-0.10", "palmS", "deb", "bar"), *talk("b3-0.10"), ("b3-0.08", "bar", dict(x=1.05), 0.04), ("b3+0.2", "bar", dict(x=0.46), 1.4), ("b3+0.1", "deb", dict(armL=(-2.4, 0.4)), 0.3), ("b3+1.4", "deb", dict(armL=(-0.6, 0.2)), 0.4),
        *place("m:god-0.12", "palmS", "deb"), *palm("m:god-0.12", -0.60, 0.95), *deb("m:god-0.12", 0.0, 0.0, 0.30), ("m:god-0.05", "deb", dict(armR=(-2.5, 0.25), head=(-0.15, 0, 0)), 0.35), ("m:god+0.9", "deb", dict(armR=(-0.6, 0.3), armL=(-1.55, 0.05), head=(0, 0, 0)), 0.3), ("m:take+0.0", "deb", dict(arms=(-1.2, 0.9)), 0.35), ("m:hand-0.05", "deb", dict(arms=(-1.35, 0.10)), 0.35),
        # if you come with me, I'll go
        *place("b4-0.10", "palmS", "deb", "bar"), *talk("b4-0.10"), ("m:if-0.1", "bar", dict(armR=(-1.4, 0.10)), 0.3), ("m:if+1.0", "bar", dict(armR=(-0.8, 0.2), armL=(-0.8, 0.2)), 0.3), *nod("m:if+1.5", "bar", 2),
        *place("m:dont-0.12", "palmS", "bar"), *palm("m:dont-0.12", -0.95, 1.30), *bar("m:dont-0.12", 0.0, 0.0, -0.25, sad=0.5, arms=(-1.2, 0.8)), ("m:nope-0.1", "bar", dict(arms=(-1.45, -0.32), face=0.0), 0.35), *shake("m:nope+0.1", "bar", 4, 0.26, 0.14),
        # then I'm coming
        *place("b5-0.10", "palmS", "deb"), *palm("b5-0.10", -0.55, 0.75), *deb("b5-0.10", 0.10, 0.10, 0.0, kneel=0.75, arms=(-0.9, -0.2)), ("m:coming+0.0", "deb", dict(joy=0.8, armL=(-1.7, -0.45)), 0.3), ("m:got-0.1", "deb", dict(kneel=0.0, armL=(-0.4, 0.2), armR=(-0.4, 0.2)), 0.5),
        *place("m:went-0.12", "field", "deb", "bar", things=("army",)), *army("m:went-0.12", -0.30, 0.95, 0.95, 1.0), *deb("m:went-0.12", -0.42, 0.0, PI2 - 0.6, walk=1.0, joy=0.4), *bar("m:went-0.12", 0.34, 0.05, PI2 - 0.6, walk=1.0, joy=0.4),
        # and there they were
        *place("b6-0.10", "crest", "deb", "bar", things=("iron",)), *thing("b6-0.10", "crg", 0.0, -0.75), *deb("b6-0.10", -0.36, -0.80, PI + 0.15, z=H), *bar("b6-0.10", 0.38, -0.80, PI - 0.15, z=H), *thing("b6-0.10", "iron", 0.0, 1.10), ("b6-0.10", "iron", dict(look=0.6, wave=0.0), 0.04), ("m:nine2+0.0", "bar", dict(lean=0.12, arms=(-1.0, 0.8)), 0.25),
        *place("m:up-0.12", "crest", "deb", "bar", things=("sunP",)), *thing("m:up-0.12", "crg", 0.0, 0.55), *thing("m:up-0.12", "sunP", 0.62, 5.6, 0.0, 1.0, 2.3), *deb("m:up-0.12", -0.42, 0.50, PI2 - 0.6, z=H, joy=0.6), *bar("m:up-0.12", 0.42, 0.50, -PI2 + 0.6, z=H, sad=0.6, kneel=0.35), ("m:up-0.05", "deb", dict(armL=(-1.6, 0.1)), 0.25), ("m:up+0.3", "bar", dict(kneel=0.0, sad=0.0), 0.35), ("m:day-0.05", "deb", dict(armR=(-2.5, 0.5), armL=(-0.7, 0.3), face=0.3), 0.35), ("m:ahead-0.05", "deb", dict(armR=(-0.6, 0.2), armL=(-1.5, 0.9), face=0.1), 0.4), ("m:ahead+0.3", "bar", dict(face=-0.1, head=(-0.12, 0, 0)), 0.4),
        # he ran down the mountain, and ten thousand ran after him
        *place("b7-0.10", "field", "bar", things=("army",)), *army("b7-0.10", 0.0, 1.9, 1.0, 1.0), *bar("b7-0.10", 0.0, 1.10, 0.0, armR=(-2.7, 0.2), lean=-0.12), *run("b7+0.0", "bar", 0.0, 1.10, 0.0, -0.15, 2.0, 0.08, 0.16), ("m:after-0.4", "army", dict(y=0.65), 3.2),
        *place("m:threw-0.12", "field", things=("iron", "puffB")), *thing("m:threw-0.12", "iron", 0.0, 0.0), ("m:threw-0.12", "iron", dict(look=1.0, wave=0.0), 0.04), ("m:threw-0.12", "puffB", dict(vis=1.0, x=0.0, y=0.4, z=0.05, s=1.0), 0.04), ("m:mess-0.9", "iron", dict(look=0.0, wave=1.0), 0.8),
        # their captain ran away on foot
        *place("b8-0.10", "field", "cap", things=("irons", "helmC")), *thing("b8-0.10", "irons", 0.0, 1.0, 0.0, 1.1), ("b8-0.10", "irons", dict(look=0.0, wave=1.0), 0.04), *who("b8-0.10", "cap", -0.10, 0.85, 0.0, z=0.45, arms=(-2.4, 0.5)), *thing("b8-0.10", "helmC", 0.0, 0.0, 0.0, 1.0, 1.205, hold="cap.robe"), ("m:cap+0.55", "cap", dict(z=0.95, y=0.45), 0.28), ("m:cap+0.83", "cap", dict(z=0.0, y=0.0), 0.26), ("m:cap+1.2", "cap", dict(arms=(-0.9, 0.7), head=(0, 0, 0.5)), 0.25), ("m:cap+1.8", "cap", dict(head=(0, 0, -0.5)), 0.25), ("m:foot-0.35", "cap", dict(face=PI2 - 0.25, head=(0, 0, -0.6), lean=-0.16, arms=(-2.3, 0.5)), 0.2), *run("m:foot+0.0", "cap", -0.10, 0.0, 2.2, 0.0, 1.9, 0.10, 0.12),
        # who makes you brave?
        *place("b9-0.10", "palmS", "pip"), *palm("b9-0.10", -0.75, 0.95), *pip("b9-0.10", 0.05, -0.40, PI2 - 0.4, s=0.76), ("b9+0.8", "pip", dict(face=0.0), 0.4), *nod("m:along-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.3, 0.94), -90, 8, 4.4, 45, 0.10),
        ("m:fight-0.12", (0.0, 0.1, 0.94), -90, 5, 4.2, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.92), -90, 6, 4.9, 45, 0.04),
        ("m:king-0.12", (0.0, 0.2, 0.90), -90, 5, 4.2, 45, 0.06),
        ("m:nine-0.12", (0.0, 0.0, 1.00), -90, 4, 3.8, 45, 0.06),
        ("m:iron-0.12", (0.0, 1.0, 0.60), -90, 20, 6.2, 45, 0.08),
        ("b3-0.10", (0.0, 0.2, 0.60), -90, 6, 3.8, 45, 0.10),
        ("m:god-0.12", (0.0, 0.0, 0.94), -90, 5, 4.5, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.98), -90, 3, 3.3, 45, 0.06),
        ("m:dont-0.12", (0.0, 0.0, 0.94), -90, 5, 4.5, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.98), -90, 3, 3.1, 45, 0.08),
        ("m:went-0.12", (0.0, 0.1, 0.92), -90, 5, 4.0, 45, 0.05),
        ("b6-0.10", (0.0, 0.2, 0.94), -90, 6, 4.8, 45, 0.05),
        ("m:up-0.12", (0.0, 0.2, 1.25), -90, 13, 5.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.5, 1.80), -90, 2, 4.4, 45, 0.06),
        ("m:threw-0.12", (0.0, 0.3, 0.94), -90, 9, 5.0, 45, 0.05),
        ("b8-0.10", (0.0, 1.0, 0.60), -90, 20, 6.0, 45, 0.06),
        ("b9-0.10", (0.0, 0.3, 0.94), -90, 7, 4.9, 45, 0.05),
        (None, (0.0, 0.0, 0.62), -90, 8, 3.6, 45, 0.08),
    ],
    sfx=[("m:nine+0.0", "quake.wav", 0.05), ("m:after-0.3", "crowd_shout.wav", 0.06), ("m:mess-0.7", "clonk_big.wav", 0.07), ("m:mess-0.2", "chains_fall.wav", 0.06), ("m:cap+0.83", "boing.wav", 0.06), ("m:foot-0.05", "slide-down.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

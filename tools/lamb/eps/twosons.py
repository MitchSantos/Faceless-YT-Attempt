"""Little Lamb Stories EP128: the two sons (Matthew 21:28-31). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(farm=("vA", "vB", "vC"), yard=("hA", "ol"), out=())
WHO = ("dad", "s1", "s2", "jes", "pip")
THINGS = ("bkt", "bkt2", "zz", "folk", "sunb", "heartA")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])


def farm(t, y=0.9):
    return thing(t, "vA", -0.95, y, 0.0, 1.0) + thing(t, "vB", 0.95, y + 0.05, 0.0, 1.0) + thing(t, "vC", 0.0, y + 0.95, 0.0, 1.05)


def yard(t):
    return thing(t, "hA", -1.05, 2.4, 0.20, 1.45) + thing(t, "ol", 1.10, 1.4, 0.0, 1.15)


EP = dict(
    slug="twosons", title="ONE SAID NO, ONE SAID YES", ref="Matthew 21",
    verse=["\u201cHe answered and said, I will not:", "but afterward he repented,", "and went.\u201d"],
    verse_ref="MATTHEW 21:29 (KJV)",
    vo=dict(
        text=("One of them said no. The other one said yes. And only one showed up.\n"
              "Jesus told this story. A father had two sons. And he went to the first one. \"Son, go and work in my vineyard today.\"\n"
              "\"No! I don't want to!\"\n"
              "So he went to the other one, and he asked him, too. \"Yes, sir! I'm going!\"\n"
              "And the one who said yes... never went.\n"
              "But the one who said no, thought about it. And he was sorry. And he got up, and he went.\n"
              "And Jesus asked them, \"Which one did what his father wanted?\"\n"
              "The first one. The one who said no.\n"
              "It wasn't too late to change his mind.\n"
              "What did you say no to... that you could still go and do?"),
        beats=["One of them said", "Jesus told this story.", "\"No! I don't want", "So he went to", "And the one who", "But the one who", "And Jesus asked them,", "The first one. The", "It wasn't too late", "What did you say"],
        marks={"yes0": "The other one said yes", "only": "And only one", "two": "A father had", "first": "And he went to the first", "son": "\"Son, go", "no": "\"No!", "dont": "I don't want", "other": "So he went to the other", "yes": "\"Yes, sir", "going": "I'm going", "never": "never went", "thought": "thought about it", "sorry": "And he was sorry", "got": "And he got up", "went": "and he went", "which": "\"Which one", "noone": "The one who said no.", "mind": "to change his mind", "you": "What did you", "still": "that you could still"},
        hold=3.6),
    music=dict(sad="m:never", resolve="m:got"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:got-0.12", "morning", 0.04), ("b6-0.10", "story", 0.04)],
    tags=[("0.15", "m:yes0-0.1", "s1", "NO.", 40, 40), ("m:yes0+0.05", "m:only-0.05", "s2", "YES!", 40, 40), ("m:no+0.0", "b3-0.2", "s1", "NO!", 44, 44), ("m:yes+0.0", "b4-0.2", "s2", "YES, SIR!", 40, 40)],
    clip_ok=[(n, "*") for n in THINGS + ("vA", "vB", "vC", "hA", "ol")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        dad=dict(preset="man1", robe=(0.62, 0.46, 0.30), beard_col=(0.62, 0.58, 0.52), s=0.0), s1=dict(preset="man4", h=0.80, robe=(0.58, 0.17, 0.13), hair=(0.20, 0.12, 0.07), beard=False, brows=True, s=0.0), s2=dict(preset="man4", h=0.80, robe=(0.30, 0.48, 0.62), hair=(0.42, 0.24, 0.12), beard=False, brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        vA=dict(kind="vine", vis=0.0), vB=dict(kind="vine", vis=0.0), vC=dict(kind="vine", vis=0.0), hA=dict(kind="house", vis=0.0), ol=dict(kind="olive", vis=0.0), bkt=dict(kind="grapebasket", vis=0.0), bkt2=dict(kind="basket", vis=0.0), zz=dict(kind="zzz", vis=0.0), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.76, gap=0.50)), sunb=dict(kind="sunball", vis=0.0), heartA=dict(kind="heart", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # one said no, one said yes, one showed up
        *place("0", "farm", "s1", "s2"), *farm("0"), *who("0", "s1", -0.45, 0.0, 0.15, arms=(-1.2, -0.30)), *who("0", "s2", 0.45, 0.0, -0.15), *shake("0.15", "s1", 4, 0.30, 0.13), ("m:yes0-0.05", "s2", dict(armL=(-2.6, 0.2), joy=0.9), 0.25), *nod("m:yes0+0.2", "s2", 4), ("m:only-0.05", "s1", dict(arms="down", face=0.4, head=(0, 0, 0)), 0.3), ("m:only-0.05", "s2", dict(armL="down", face=-0.4), 0.3),
        # a father had two sons
        *place("b1-0.10", "yard", "dad", "s1", "s2"), *yard("b1-0.10"), *who("b1-0.10", "dad", 0.0, 0.25, 0.0), *who("b1-0.10", "s1", -0.66, 0.0, 0.2), *who("b1-0.10", "s2", 0.66, 0.0, -0.2), ("m:two+0.2", "dad", dict(arms=(-0.5, 1.10)), 0.4),
        *place("m:first-0.12", "yard", "dad", "s1"), *yard("m:first-0.12"), *who("m:first-0.12", "s1", 0.42, 0.0, -0.4, arms=(-1.2, -0.30)), *who("m:first-0.12", "dad", -1.15, 0.0, PI2 - 0.4), ("m:first-0.05", "dad", dict(x=-0.42), 1.1), ("m:son+0.0", "dad", dict(armL=(-1.55, 0.6)), 0.3), ("m:son+0.7", "s1", dict(face=-PI2 + 0.55), 0.3),
        # No!
        *place("b2-0.10", "yard", "s1"), *yard("b2-0.10"), *who("b2-0.10", "s1", 0.0, 0.0, 0.0, s=1.05, arms=(-1.2, -0.30)), *shake("b2-0.05", "s1", 4, 0.40, 0.11), ("m:dont-0.05", "s1", dict(z=0.06), 0.1), ("m:dont+0.08", "s1", dict(z=0.0), 0.1), ("m:dont+0.3", "s1", dict(face=0.9, sad=0.6), 0.35),
        # Yes, sir!
        *place("b3-0.10", "yard", "dad", "s2"), *yard("b3-0.10"), *who("b3-0.10", "s2", 0.42, 0.0, -0.75), *who("b3-0.10", "dad", -1.15, 0.0, PI2 - 0.4), ("b3-0.05", "dad", dict(x=-0.42), 1.1), ("m:yes-0.5", "dad", dict(armL=(-1.55, 0.6)), 0.3),
        ("m:yes-0.05", "s2", dict(armL=(-2.45, -0.12), z=0.05, joy=1.0, face=-0.35), 0.2), ("m:yes+0.2", "s2", dict(z=0.0), 0.12), ("m:going+0.0", "s2", dict(arms=(-0.9, 0.8)), 0.25), *hop("m:going+0.1", "s2", 2, 0.06, 0.14),
        # and never went
        *place("b4-0.10", "yard", "s2", things=("bkt2",)), *yard("b4-0.10"), *who("b4-0.10", "s2", -0.35, 0.10, 0.45, joy=0.6), *held("b4-0.10", "bkt2", "s2.L", 0.0, -0.02, -0.22, 0.75), ("b4+0.4", "s2", dict(x=0.05), 0.8),
        *place("m:never-0.15", "yard", "s2", things=("bkt2", "zz")), *yard("m:never-0.15"), *who("m:never-0.15", "s2", 0.62, 0.55, PI2 + 0.1, lie=1.0, z=0.0, eyes=1.0), *thing("m:never-0.15", "bkt2", -0.62, 0.10, 0.5, 0.75), *thing("m:never-0.15", "zz", -0.12, 0.40, 0.0, 0.0, 0.52), ("m:never+0.2", "zz", dict(s=1.1), 0.4),
        # but the one who said no thought about it
        *place("b5-0.10", "yard", "s1"), *yard("b5-0.10"), *who("b5-0.10", "s1", 0.0, 0.0, 0.9, arms=(-1.2, -0.30)), ("m:thought-0.1", "s1", dict(face=0.2, armL=(-2.15, -0.30), armR="down", head=(0.10, 0.12, 0)), 0.4), ("m:sorry-0.1", "s1", dict(face=0.0, head=(0.38, 0, 0), sad=1.0, armL="down"), 0.4),
        *place("m:got-0.12", "farm", "s1", things=("bkt2",)), *farm("m:got-0.12"), *who("m:got-0.12", "s1", -1.35, -0.05, PI2 - 0.3), *held("m:got-0.12", "bkt2", "s1.R", 0.0, -0.02, -0.22, 0.80), ("m:got-0.05", "s1", dict(x=0.0, joy=0.5), 1.8), ("m:went+0.7", "s1", dict(face=PI - 0.5, armL=(-1.7, 0.3)), 0.4),
        # which one did what his father wanted?
        *place("b6-0.10", "yard", "jes", things=("folk",)), *yard("b6-0.10"), *who("b6-0.10", "jes", 0.0, -0.10, 0.0), *thing("b6-0.10", "folk", 0.0, 1.05), ("m:which-0.05", "jes", dict(armR=(-1.3, 0.8)), 0.3), ("m:which+0.8", "jes", dict(armL=(-1.3, 0.8)), 0.3),
        # the first one
        *place("b7-0.10", "farm", "s1", things=("bkt",)), *farm("b7-0.10"), *who("b7-0.10", "s1", 0.0, 0.0, 0.0, s=1.05, joy=0.9, arms=(-1.05, -0.05)), *held("b7-0.10", "bkt", "s1.L", -0.16, -0.10, -0.08, 0.95), ("m:noone+0.3", "s1", dict(z=0.05), 0.12), ("m:noone+0.45", "s1", dict(z=0.0), 0.12),
        # it wasn't too late
        *place("b8-0.10", "farm", "s1", "dad", things=("bkt",)), *farm("b8-0.10"), *who("b8-0.10", "s1", -0.25, 0.0, 0.75, joy=1.0), *who("b8-0.10", "dad", 1.25, 0.05, -PI2 + 0.3, joy=1.0, arms="open"), *thing("b8-0.10", "bkt", -0.55, -0.35, 0.0, 1.0), ("b8-0.05", "dad", dict(x=0.33), 1.1), ("m:mind+0.0", "dad", dict(x=0.25, arms=(-1.62, 0.04)), 0.35), ("m:mind+0.0", "s1", dict(arms=(-1.05, -0.12), face=PI2 - 0.25, eyes=1.0), 0.35),
        # what did you say no to?
        *place("b9-0.10", "farm", "pip", things=("bkt2",)), *farm("b9-0.10"), *thing("b9-0.10", "bkt2", 0.42, -0.10, 0.4, 0.9), *pip("b9-0.10", -0.10, -0.30, -0.9, s=0.72), ("m:you+0.4", "pip", dict(face=0.0), 0.35), ("m:still-0.1", "pip", dict(face=0.9), 0.3), ("m:still+0.9", "pip", dict(face=0.0), 0.3), *nod("m:still+1.3", "pip", 3),
    ],
    near={("s1", "dad"): 0.44},
    touch=[("s1", "dad"), ("s1", "s2")],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.92), -90, 6, 4.4, 45, 0.06),
        ("m:first-0.12", (0.0, 0.1, 0.98), -90, 5, 4.9, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 0.92), -90, 4, 3.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.06),
        ("m:never-0.15", (0.0, 0.0, 0.88), -90, 5, 3.7, 45, 0.05),
        ("b5-0.10", (0.0, 0.2, 0.62), -90, 10, 4.3, 45, 0.05),
        ("m:got-0.12", (0.0, 0.0, 0.90), -90, 4, 3.2, 45, 0.06),
        ("b6-0.10", (0.0, 0.1, 0.92), -90, 6, 4.6, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 1.00), -90, 5, 4.4, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.88), -90, 5, 3.4, 45, 0.06),
        ("b9-0.10", (0.0, 0.0, 0.90), -90, 5, 4.0, 45, 0.05),
        (None, (0.05, 0.0, 0.58), -90, 8, 4.0, 45, 0.06),
    ],
    sfx=[("m:no+0.0", "stomp.wav", 0.05), ("m:yes+0.0", "ding.wav", 0.05), ("m:never+0.1", "slide-down.wav", 0.05), ("m:mind+0.0", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

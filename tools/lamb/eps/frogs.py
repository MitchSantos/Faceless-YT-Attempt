"""Little Lamb Stories EP143: a frog in the king's bed, and "Tomorrow" (Exodus 8:1-15). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(palace=("hl",), land=("pmA", "pmB"), river=("riv", "pmA", "pmB"), out=())
WHO = ("phr", "mos", "aar", "mg1", "mg2", "pip")
THINGS = ("bed", "plw", "frA", "frB", "frC", "ovn", "tbl", "bwl", "frM", "frL", "frN", "thr", "crn", "beamL", "stf", "moonA", "strs")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    for n in ("frM", "frL", "frN"):
        if st.state[n]["vis"] > 0.5:
            st.P.frogs_pose(st.A[n]["root"], t, 1.0)


def palace(t, y=1.1):
    return thing(t, "hl", 0.0, y)


def land(t):
    return thing(t, "pmA", -1.30, 2.2, 0.0, 1.05) + thing(t, "pmB", 1.35, 2.5, 1.2, 1.05)


def phr(t, x, y, face=0.0, **ch):
    return who(t, "phr", x, y, face, **ch) + held(t, "crn", "phr.robe", 0.0, 0.05, 1.235, 1.0)


def jumps(t, n, x, y, z, k=5, h=0.10, dt=0.20):
    """A single frog that hops on the spot."""
    return [(f"{t}+{dt * i:.2f}", n, dict(z=z + (h if i % 2 == 0 else 0.0)), dt) for i in range(2 * k)]


EP = dict(
    slug="frogs", title="FROGS EVERYWHERE", ref="Exodus 8",
    verse=["\u201cAnd he said,", "To morrow.\u201d"],
    verse_ref="EXODUS 8:10 (KJV)",
    vo=dict(
        text=("There was a frog in the king's bed.\n"
              "And in his oven. And in his bread bowl. There were frogs everywhere!\n"
              "Because God told the king of Egypt, \"Let my people go.\" And the king said no.\n"
              "So the frogs came up, out of the river. And they covered the whole land.\n"
              "And the king's magicians said, \"We can do that too!\" And they did. So now there were... more frogs.\n"
              "And the king had enough. He called Moses. \"Ask your God to take them away! And I'll let the people go!\"\n"
              "And Moses said, \"You pick. When do you want them gone?\"\n"
              "And the king said... \"Tomorrow.\"\n"
              "Tomorrow! He could have said, \"Right now!\" He wanted one more night with the frogs!\n"
              "And when they were gone, he changed his mind. And he didn't let the people go.\n"
              "So what are you putting off until tomorrow?"),
        beats=["There was a frog", "And in his oven.", "Because God told the", "So the frogs came", "And the king's magicians", "And the king had", "And Moses said, \"You", "And the king said...", "Tomorrow! He could have", "And when they were", "So what are you"],
        marks={"bread": "And in his bread bowl", "every": "There were frogs", "let": "\"Let my people go", "no": "And the king said no", "cover": "And they covered", "can": "\"We can do that", "did": "And they did", "more": "more frogs", "called": "He called Moses", "ask": "\"Ask your God", "ill": "And I'll let", "pick": "You pick", "when": "When do you", "said": "And the king said...", "tom": "\"Tomorrow.\"", "tom2": "Tomorrow! He", "right": "Right now", "night": "He wanted one more", "gone": "And when they were gone", "mind": "he changed his mind", "didnt": "And he didn't let", "until": "until tomorrow?"},
        hold=3.6),
    music=dict(sad="b2", resolve="b9"),
    endcard_at="b10-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("m:night-0.12", "night", 0.04), ("b9-0.10", "morning", 0.04), ("b10-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("hl", "riv", "pmA", "pmB")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        phr=dict(preset="king", robe=(0.16, 0.36, 0.50), beard=False, brows=True, s=0.0), mos=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0), aar=dict(preset="elder", robe=(0.36, 0.46, 0.60), cloth=(0.92, 0.88, 0.78), brows=True, s=0.0),
        mg1=dict(preset="man4", robe=(0.44, 0.24, 0.50), beard=False, sash="gold", brows=True, s=0.0), mg2=dict(preset="man4", robe=(0.60, 0.30, 0.22), skin=(0.52, 0.34, 0.22), beard=False, sash="gold", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hl=dict(kind="hall", vis=0.0), pmA=dict(kind="palm", vis=0.0), pmB=dict(kind="palm", vis=0.0), riv=dict(kind="river", vis=0.0), bed=dict(kind="lowbed", vis=0.0, args=dict(col="cloth2")), plw=dict(kind="pillow", vis=0.0), frA=dict(kind="frog", vis=0.0), frB=dict(kind="frog", vis=0.0), frC=dict(kind="frog", vis=0.0), ovn=dict(kind="clayoven", vis=0.0), tbl=dict(kind="plaintable", vis=0.0), bwl=dict(kind="washbowl", vis=0.0), frM=dict(kind="frogs", vis=0.0, args=dict(count=20, w=2.3, d=1.5)), frL=dict(kind="frogs", vis=0.0, args=dict(count=46, w=3.4, d=4.6, s=0.95)), frN=dict(kind="frogs", vis=0.0, args=dict(count=9, w=1.9, d=0.7)),
        thr=dict(kind="throne", vis=0.0), crn=dict(kind="crown", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=22.0, a=0.07)), stf=dict(kind="staff", vis=0.0), moonA=dict(kind="moon", vis=0.0), strs=dict(kind="stars", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a frog in the king's bed
        *place("0", "palace", "phr", things=("crn", "bed", "frA")), *palace("0"), *phr("0", 0.12, 0.62, 0.0, arms=(-2.2, 0.55), head=(0.22, 0, 0)), *thing("0", "bed", 0.0, 0.0, 0.0, 1.15), *thing("0", "frA", -0.20, -0.06, 0.15, 1.9, 0.29), *jumps("0.5", "frA", 0, 0, 0.29, 2, 0.12, 0.22), *[(f"{0.35 + 0.22 * i:.2f}", "phr", dict(lean=-0.10 if i % 2 else 0.04), 0.2) for i in range(6)],
        # in his oven, in his bread bowl, everywhere
        *place("b1-0.10", "palace", "phr", things=("crn", "ovn", "frA")), *palace("b1-0.10"), *thing("b1-0.10", "ovn", 0.22, 0.10, 0.0, 1.25), *thing("b1-0.10", "frA", 0.22, -0.42, 0.0, 1.1, 0.15), *phr("b1-0.10", -0.66, 0.0, PI2 - 0.55, armR=(-1.3, 0.1), head=(0.20, 0, 0)), *jumps("b1+0.5", "frA", 0, 0, 0.15, 2, 0.08, 0.2),
        *place("m:bread-0.12", "palace", "phr", things=("crn", "tbl", "bwl", "frA", "frB", "frC")), *palace("m:bread-0.12"), *thing("m:bread-0.12", "tbl", 0.0, -0.10, 0.0, 1.0), *thing("m:bread-0.12", "bwl", 0.0, -0.10, 0.0, 1.35, 0.44), *thing("m:bread-0.12", "frA", -0.13, -0.10, 0.25, 1.0, 0.60), *thing("m:bread-0.12", "frB", 0.14, -0.08, -0.25, 1.0, 0.60), *thing("m:bread-0.12", "frC", 0.0, 0.06, 0.0, 1.05, 0.64), *phr("m:bread-0.12", 0.0, 0.62, 0.0, arms=(-2.1, -0.28), head=(0.25, 0, 0)), *jumps("m:bread+0.2", "frC", 0, 0, 0.64, 2, 0.14, 0.2),
        *place("m:every-0.12", "palace", "phr", things=("crn", "frM", "frA")), *palace("m:every-0.12"), *phr("m:every-0.12", 0.0, 0.25, 0.0, arms=(-2.6, 0.5)), *thing("m:every-0.12", "frM", 0.0, 0.05), *held("m:every-0.12", "frA", "phr.robe", 0.0, 0.03, 1.33, 0.95), *[(f"m:every+{0.1 + 0.25 * i:.2f}", "phr", dict(face=0.6 if i % 2 else -0.6), 0.24) for i in range(8)],
        # Let my people go. And the king said no
        *place("b2-0.10", "palace", "mos", "phr", things=("crn", "beamL", "thr")), *palace("b2-0.10"), *who("b2-0.10", "mos", -0.52, 0.0, PI2 - 0.55), *thing("b2-0.10", "thr", 0.55, 0.75, -0.25, 0.95), *phr("b2-0.10", 0.50, -0.05, -PI2 + 0.55, arms="hips"), *thing("b2-0.10", "beamL", -0.56, 0.62), ("m:let-0.05", "mos", dict(armL=(-1.5, 0.35)), 0.3), ("m:no-0.05", "phr", dict(arms=(-1.2, -0.30), face=-0.2), 0.25), *shake("m:no+0.2", "phr", 6),
        # so the frogs came up out of the river
        *place("b3-0.10", "river", things=("frM", "frA")), *thing("b3-0.10", "riv", 0.0, 1.15), *thing("b3-0.10", "pmA", -1.35, 2.75, 0.0, 1.0), *thing("b3-0.10", "pmB", 1.35, 2.85, 1.2, 1.0), *thing("b3-0.10", "frM", 0.0, 1.10, 0.0, 1.0, -0.04), ("b3-0.05", "frM", dict(y=-0.45), 3.4), *thing("b3-0.10", "frA", 0.30, 0.10, -0.1, 1.5, 0.0), ("b3+0.2", "frA", dict(y=-1.0), 2.6), *jumps("b3+0.2", "frA", 0, 0, 0.0, 6, 0.16, 0.22),
        *place("m:cover-0.12", "land", things=("frL",)), *land("m:cover-0.12"), *thing("m:cover-0.12", "frL", 0.0, 0.55),
        # the king's magicians made even more
        *place("b4-0.10", "palace", "mg1", "mg2", "phr", things=("crn",)), *palace("b4-0.10"), *phr("b4-0.10", 0.0, 0.55, 0.0, arms="hips"), *who("b4-0.10", "mg1", -0.58, -0.05, 0.35), *who("b4-0.10", "mg2", 0.58, -0.05, -0.35), ("m:can-0.05", "mg1", dict(armL="up", joy=1.0), 0.3), ("m:can-0.05", "mg2", dict(armR="up", joy=1.0), 0.3), ("m:can+0.4", "phr", dict(head=(-0.05, 0, 0.3)), 0.3),
        ("m:did-0.1", "mg1", dict(armL=(-1.2, 0.2)), 0.2), ("m:did-0.1", "mg2", dict(armR=(-1.2, 0.2)), 0.2), *thing("m:did+0.05", "frN", 0.0, -0.55, 0.0, 0.1), ("m:did+0.08", "frN", dict(s=1.0), 0.25),
        *place("m:more-0.55", "palace", "phr", "mg1", "mg2", things=("crn", "frM", "frN", "frA")), *palace("m:more-0.55"), *phr("m:more-0.55", 0.0, 0.10, 0.0, arms=(-0.1, 0.16), sad=0.6), *who("m:more-0.55", "mg1", -0.70, 0.55, 0.25, joy=1.0, arms=(-0.75, 1.0)), *who("m:more-0.55", "mg2", 0.70, 0.55, -0.25, joy=1.0, arms=(-0.75, 1.0)), *thing("m:more-0.55", "frM", 0.0, 0.10), *thing("m:more-0.55", "frN", 0.0, -0.65), *held("m:more-0.55", "frA", "phr.robe", 0.0, 0.03, 1.33, 0.95), ("m:more+0.1", "phr", dict(head=(0.0, 0, 0.25)), 0.3), ("m:more+0.7", "phr", dict(head=(0.0, 0, -0.25)), 0.3),
        # the king had enough
        *place("b5-0.10", "palace", "phr", things=("crn", "frM", "frA")), *palace("b5-0.10"), *phr("b5-0.10", 0.0, 0.0, 0.0, s=1.0, arms=(-2.7, 0.4)), *thing("b5-0.10", "frM", 0.0, 0.25), *held("b5-0.10", "frA", "phr.robe", 0.0, 0.03, 1.33, 0.95), *[(f"b5+{0.05 + 0.17 * i:.2f}", "phr", dict(arms=(-2.3 if i % 2 else -2.8, 0.45)), 0.16) for i in range(8)],
        *place("m:called-0.12", "palace", "phr", "mos", things=("crn", "frM", "frA", "stf")), *palace("m:called-0.12"), *phr("m:called-0.12", 0.50, 0.0, -PI2 + 0.55, arms=(-1.2, 0.3)), *who("m:called-0.12", "mos", -0.52, 0.0, PI2 - 0.55), *held("m:called-0.12", "stf", "mos.R", 0.0, -0.05, 0.10, 1.0), *thing("m:called-0.12", "frM", 0.0, 0.45), *held("m:called-0.12", "frA", "phr.robe", 0.0, 0.03, 1.33, 0.95), ("m:ask-0.05", "phr", dict(arms="pray", kneel=0.35), 0.4), ("m:ill-0.05", "phr", dict(arms=(-0.8, 0.8), kneel=0.0), 0.35), ("m:ask-0.05", "crn", dict(z=1.235 - 0.149), 0.4), ("m:ask-0.05", "frA", dict(z=1.33 - 0.149), 0.4), ("m:ill-0.05", "crn", dict(z=1.235), 0.35), ("m:ill-0.05", "frA", dict(z=1.33), 0.35),  # the crown and the frog go down with him
        # you pick
        *place("b6-0.10", "palace", "mos", things=("stf", "frM")), *palace("b6-0.10"), *who("b6-0.10", "mos", 0.0, 0.0, 0.0, s=1.02), *held("b6-0.10", "stf", "mos.R", 0.0, -0.05, 0.10, 1.0), *thing("b6-0.10", "frM", 0.0, 0.85), ("m:pick-0.05", "mos", dict(armL=(-1.35, 0.25), joy=0.5), 0.3), ("m:when-0.05", "mos", dict(armL=(-0.75, 1.0), head=(0, 0.12, 0)), 0.3),
        # Tomorrow
        *place("b7-0.10", "palace", "phr", things=("crn", "frM", "frA")), *palace("b7-0.10"), *phr("b7-0.10", 0.0, 0.0, 0.0, s=1.04, armL=(-2.05, -0.22), head=(-0.08, 0.10, 0)), *thing("b7-0.10", "frM", 0.0, 0.75), *held("b7-0.10", "frA", "phr.robe", 0.0, 0.03, 1.33, 0.95), ("m:tom-0.05", "phr", dict(armL=(-2.35, 0.25), head=(0, 0, 0), joy=0.8), 0.2),
        # he could have said: right now
        *place("b8-0.10", "palace", "mos", "aar", things=("stf", "frM")), *palace("b8-0.10"), *who("b8-0.10", "mos", -0.40, 0.0, 0.25), *held("b8-0.10", "stf", "mos.R", 0.0, -0.05, 0.10, 1.0), *who("b8-0.10", "aar", 0.42, 0.05, -0.25), *thing("b8-0.10", "frM", 0.0, 0.75), ("m:tom2+0.2", "mos", dict(head=(0, 0, 0.45)), 0.3), ("m:tom2+0.2", "aar", dict(head=(0, 0, -0.45)), 0.3), ("m:right-0.1", "aar", dict(arms=(-0.75, 1.0), head=(0, 0, 0)), 0.3), ("m:right+0.2", "mos", dict(armL=(-2.0, -0.25), head=(0.12, 0, 0)), 0.35),
        *place("m:night-0.12", "palace", "phr", things=("crn", "bed", "frA", "frB", "frC", "frN")), *palace("m:night-0.12"), *thing("m:night-0.12", "bed", 0.0, -0.05, 0.0, 1.15), *phr("m:night-0.12", 0.0, 0.58, 0.0, sad=0.5, arms=(-1.2, -0.30)), *thing("m:night-0.12", "frA", -0.45, -0.08, 0.25, 1.5, 0.29), *thing("m:night-0.12", "frB", 0.0, -0.10, 0.0, 1.5, 0.29), *thing("m:night-0.12", "frC", 0.45, -0.08, -0.25, 1.5, 0.29), *thing("m:night-0.12", "frN", 0.0, -0.80), *jumps("m:night+0.2", "frB", 0, 0, 0.29, 4, 0.10, 0.22), *jumps("m:night+0.4", "frA", 0, 0, 0.29, 3, 0.08, 0.24), *jumps("m:night+0.55", "frC", 0, 0, 0.29, 3, 0.09, 0.21), ("m:night+0.8", "phr", dict(head=(0.20, 0, 0.3)), 0.4),
        # and when they were gone, he changed his mind
        *place("b9-0.10", "palace", "phr", things=("crn", "thr")), *palace("b9-0.10"), *thing("b9-0.10", "thr", 0.0, 0.85, 0.0, 1.0), *phr("b9-0.10", 0.0, -0.10, 0.0, s=1.0, joy=1.0, arms=(-0.6, 0.8)), ("m:mind-0.05", "phr", dict(arms=(-1.2, -0.30), joy=0.0, sad=0.4), 0.3), *shake("m:didnt+0.0", "phr", 8),
        # what are you putting off until tomorrow?
        *place("b10-0.10", "land", "pip", things=("frA",)), *land("b10-0.10"), *pip("b10-0.10", 0.30, -0.30, -0.8, s=0.72), *thing("b10-0.10", "frA", -0.38, -0.36, 0.35, 1.35), *jumps("b10+0.4", "frA", 0, 0, 0.0, 3, 0.12, 0.2), ("m:until-0.6", "pip", dict(face=0.0), 0.35), ("m:until-0.6", "frA", dict(rz=0.0), 0.3), *nod("m:until+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.92), -90, 7, 4.3, 45, 0.05),
        ("m:bread-0.12", (-0.10, 0.0, 0.74), -90, 7, 4.0, 45, 0.05),
        ("m:every-0.12", (0.0, 0.0, 0.86), -90, 9, 3.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.80), -90, 9, 4.7, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 0.96), -90, 5, 4.2, 45, 0.05),
        ("m:cover-0.12", (0.0, 0.2, 0.66), -90, 11, 4.9, 45, 0.05),
        ("b4-0.10", (0.0, 0.5, 0.62), -90, 16, 5.8, 45, 0.06),
        ("m:more-0.55", (0.0, 0.0, 0.84), -90, 8, 4.6, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.82), -90, 8, 4.7, 45, 0.05),
        ("m:called-0.12", (0.0, 0.0, 1.02), -90, 5, 4.1, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.92), -90, 6, 4.3, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.98), -90, 5, 3.6, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 1.08), -90, 5, 3.4, 45, 0.05),
        ("m:night-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.72), -90, 9, 4.4, 45, 0.05),
        ("b10-0.10", (0.0, 0.1, 0.94), -90, 5, 4.1, 45, 0.05),
        (None, (0.0, 0.0, 0.60), -90, 7, 4.0, 45, 0.06),
    ],
    sfx=[("0.5", "squeak.wav", 0.06), ("b1+0.5", "squeak.wav", 0.05), ("m:bread+0.2", "boing.wav", 0.05), ("m:every+0.1", "splash.wav", 0.05), ("b3+0.1", "splash.wav", 0.07), ("m:did+0.05", "power-up.wav", 0.05), ("m:tom-0.02", "ding.wav", 0.06), ("m:night+0.2", "squeak.wav", 0.05), ("b10+0.4", "boing.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

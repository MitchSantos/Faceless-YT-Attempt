"""Little Lamb Stories EP150: the valley of dry bones (Ezekiel 37:1-14). Friendly clay bones, nothing frightening; God only as light."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(val=("rkA", "rkB"), out=())
WHO = ("eze", "s1", "s2", "s3", "pip")
THINGS = ("bnF", "bnS", "ris", "beamL", "wnd", "swA", "swB", "swC", "swD", "bnP", "gl")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    """ry = how far they have come together / stood up; rx = how much they rattle."""
    for n in ("bnF", "bnS"):
        if st.state[n]["vis"] > 0.5:
            st.P.bonefield_pose(st.A[n]["root"], t, st.state[n]["ry"], st.state[n]["rx"])
            st.A[n]["root"].rotation_euler = (0, 0, 0)
    if st.state["ris"]["vis"] > 0.5:
        st.P.risers_pose(st.A["ris"]["root"], t, st.state["ris"]["ry"])
        st.A["ris"]["root"].rotation_euler = (0, 0, 0)


def val(t):
    return thing(t, "rkA", -1.45, 2.5, 0.4, 1.7) + thing(t, "rkB", 1.50, 2.6, 2.0, 1.8)


EP = dict(
    slug="bones", title="THE VALLEY OF BONES", ref="Ezekiel 37",
    verse=["\u201cSon of man,", "can these bones live?\u201d"],
    verse_ref="EZEKIEL 37:3 (KJV)",
    vo=dict(
        text=("A whole valley, full of bones. And then... they started to rattle.\n"
              "God showed this to a man called Ezekiel. And he asked him, \"Can these bones live?\"\n"
              "And Ezekiel was careful. He said, \"Only you know that.\"\n"
              "\"Talk to them,\" said God. Talk to... the bones?\n"
              "So he did. And there was a noise. Click. Click. Clack! And every bone went looking for its own bone.\n"
              "And there they were. A whole crowd of people. But nobody was breathing.\n"
              "\"Now call the wind,\" said God. And the wind came, from all four sides. And they took a breath. And they stood up!\n"
              "And God said, \"My people say, 'We're all dried up. There's no hope left.' Go and tell them. I'm not finished.\"\n"
              "So what did you give up on... that God didn't?"),
        beats=["A whole valley, full", "God showed this to", "And Ezekiel was careful.", "\"Talk to them,\" said", "So he did. And", "And there they were.", "\"Now call the wind,\"", "And God said, \"My", "So what did you"],
        marks={"then": "And then...", "ratt": "they started to rattle", "asked": "And he asked him", "care": "He said, \"Only", "talk": "Talk to... the", "noise": "And there was a noise", "cl1": "Click. Click. Clack", "every": "And every bone", "crowd": "A whole crowd", "but": "But nobody was", "wind": "And the wind came", "breath": "And they took", "stood": "And they stood up", "dried": "'We're all dried", "tell": "Go and tell", "not": "I'm not finished", "what": "So what did you", "god": "that God didn't"},
        hold=3.6),
    music=dict(sad="b0", resolve="m:breath"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("b1-0.10", "story", 0.04), ("m:crowd-0.60", "dusk", 0.04), ("b6-0.10", "dusk", 0.04), ("m:breath-0.12", "morning", 0.04), ("b7-0.10", "dusk", 0.04), ("m:tell-0.12", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        eze=dict(preset="elder", robe=(0.24, 0.42, 0.44), cloth=(0.88, 0.78, 0.60), beard_col=(0.60, 0.56, 0.50), brows=True, s=0.0), s1=dict(preset="man1", brows=True, s=0.0), s2=dict(preset="woman2", robe=(0.62, 0.34, 0.30), brows=True, s=0.0), s3=dict(preset="man3", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), bnF=dict(kind="bonefield", vis=0.0, args=dict(men=((-0.62, 0.0), (0.62, 0.05), (0.0, 0.75)), extra=60, w=3.4, d=3.2, y0=0.6, clear=((-0.35, -0.70), (0.0, -0.85), (-0.30, -0.65), (-0.55, -0.75)))), bnS=dict(kind="bonefield", vis=0.0, args=dict(men=((-0.62, 0.0), (0.62, 0.0), (0.0, 0.15)), extra=0, w=2.2, d=1.2, y0=-0.05)), ris=dict(kind="risers", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=22.0, a=0.07)), wnd=dict(kind="windbits", vis=0.0), swA=dict(kind="dustswirl", vis=0.0), swB=dict(kind="dustswirl", vis=0.0), swC=dict(kind="dustswirl", vis=0.0), swD=dict(kind="dustswirl", vis=0.0), bnP=dict(kind="bonefield", vis=0.0, args=dict(men=(), extra=2, w=0.1, d=0.1, y0=0.0)), gl=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.6, count=60, size=0.4)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a whole valley full of bones. And then they started to rattle
        *place("0", "val", things=("bnF",)), *val("0"), *thing("0", "bnF", 0.0, -0.1), ("m:ratt-0.15", "bnF", dict(rx=1.0), 0.15),
        # can these bones live?
        *place("b1-0.10", "val", "eze", things=("bnF", "beamL")), *val("b1-0.10"), *thing("b1-0.10", "bnF", 0.0, 0.35), *thing("b1-0.10", "beamL", 0.55, 0.75), *who("b1-0.10", "eze", -0.35, -0.35, 0.55, s=0.96, arms=(-0.75, 0.6)), ("m:asked-0.1", "eze", dict(head=(-0.20, 0, 0.2), arms="down"), 0.4),
        # Ezekiel was careful
        *place("b2-0.10", "val", "eze", things=("bnF",)), *val("b2-0.10"), *thing("b2-0.10", "bnF", 0.0, 0.75), *who("b2-0.10", "eze", 0.0, -0.10, 0.10, s=1.02, armL=(-2.05, -0.22), head=(0.05, 0.10, 0.3)), ("b2+0.8", "eze", dict(head=(0.05, -0.08, -0.35)), 0.4), ("m:care-0.05", "eze", dict(armL=(-0.75, 0.6), head=(-0.20, 0, 0)), 0.35),
        # talk to the bones?
        *place("b3-0.10", "val", "eze", things=("bnF", "beamL")), *val("b3-0.10"), *thing("b3-0.10", "bnF", 0.0, 0.35), *thing("b3-0.10", "beamL", 0.55, 0.75), *who("b3-0.10", "eze", -0.30, -0.30, 0.55, s=0.98, head=(-0.18, 0, 0.2)), ("m:talk-0.1", "eze", dict(face=0.0, head=(0, 0, 0), arms=(-0.75, 0.9)), 0.3), ("m:talk+0.6", "eze", dict(armL=(-1.2, 0.6), head=(0.15, 0, 0.5)), 0.3),
        # so he did. Click, click, clack
        *place("b4-0.10", "val", "eze", things=("bnF",)), *val("b4-0.10"), *thing("b4-0.10", "bnF", 0.0, 0.35), *who("b4-0.10", "eze", -0.55, -0.40, 0.85, s=0.92, arms=(-1.4, 0.5)), ("m:noise-0.1", "bnF", dict(rx=0.8), 0.2), ("m:noise+0.3", "eze", dict(arms=(-0.6, 0.5), lean=-0.10), 0.3),
        *place("m:cl1-0.12", "val", things=("bnS",)), *val("m:cl1-0.12"), *thing("m:cl1-0.12", "bnS", 0.0, 0.0, rx=0.7, ry=0.0), ("m:cl1-0.02", "bnS", dict(ry=0.22), 0.3), ("m:cl1+0.75", "bnS", dict(ry=0.45), 0.3), ("m:cl1+1.5", "bnS", dict(ry=0.62), 0.3), ("m:every-0.1", "bnS", dict(ry=1.0, rx=0.0), 2.0),
        # a whole crowd of people. But nobody was breathing
        *place("m:crowd-0.60", "val", things=("ris",)), *val("m:crowd-0.60"), *thing("m:crowd-0.60", "ris", 0.0, -0.10),
        *place("m:but-0.12", "val", "eze", things=("ris",)), *val("m:but-0.12"), *thing("m:but-0.12", "ris", 0.0, 0.45), *who("m:but-0.12", "eze", 0.0, -0.45, 0.0, s=0.94, sad=0.8, arms=(-0.4, 0.3), head=(0.15, 0, 0)),
        # call the wind. From all four sides
        *place("b6-0.10", "val", "eze"), *val("b6-0.10"), *who("b6-0.10", "eze", 0.0, 0.0, 0.0, s=1.0), ("b6+0.6", "eze", dict(arms="up", head=(-0.20, 0, 0)), 0.4),
        *place("m:wind-0.12", "val", things=("ris", "wnd", "swA", "swB", "swC", "swD")), *val("m:wind-0.12"), *thing("m:wind-0.12", "ris", 0.0, -0.05), *thing("m:wind-0.12", "wnd", -2.2, 1.0, 0.0, 1.0, 0.3), ("m:wind-0.05", "wnd", dict(x=2.0), 3.2), *[k for n, x0, y0, x1, y1 in (("swA", -1.5, -0.4, -0.45, 0.0), ("swB", 1.5, -0.4, 0.45, 0.0), ("swC", -1.3, 1.9, -0.35, 1.1), ("swD", 1.3, 1.9, 0.35, 1.1)) for k in thing("m:wind-0.12", n, x0, y0, 0.0, 1.3) + [("m:wind-0.05", n, dict(x=x1, y=y1, rz=9.0), 2.8)]],
        *place("m:breath-0.12", "val", things=("ris", "gl")), *val("m:breath-0.12"), *thing("m:breath-0.12", "ris", 0.0, -0.05), *thing("m:breath-0.12", "gl", 0.0, 0.0, 0.0, 1.0, 0.9), ("m:breath+0.3", "ris", dict(ry=0.18), 0.6), ("m:stood-0.1", "ris", dict(ry=1.0), 1.1),
        # my people say: there's no hope left
        *place("b7-0.10", "val", "s1", "s2", "s3"), *val("b7-0.10"), *who("b7-0.10", "s1", -0.62, 0.05, 0.3, sad=1.0, head=(0.3, 0, 0)), *who("b7-0.10", "s2", 0.0, -0.10, 0.0, sad=1.0, head=(0.3, 0, 0)), *who("b7-0.10", "s3", 0.62, 0.05, -0.3, sad=1.0, head=(0.3, 0, 0)), ("m:dried+0.2", "s2", dict(arms=(-2.1, -0.28)), 0.4), *shake("m:dried+0.4", "s1", 5),
        *place("m:tell-0.12", "val", "eze", "s1", "s2", "s3", things=("beamL",)), *val("m:tell-0.12"), *thing("m:tell-0.12", "beamL", 0.0, 1.05), *who("m:tell-0.12", "eze", -0.72, -0.05, PI2 - 0.6, armL=(-1.6, 0.35)), *[k for n, x, y in (("s1", 0.05, 0.10), ("s2", 0.52, -0.20), ("s3", -0.34, 0.70)) for k in who("m:tell-0.12", n, x, y, -PI2 + 0.9, s=0.88, sad=0.8, head=(0.2, 0, 0))], *[(f"m:not+{0.05 + 0.12 * i:.2f}", n, dict(sad=0.0, joy=1.0, head=(-0.12, 0, 0)), 0.35) for i, n in enumerate(("s1", "s2", "s3"))],
        # what did you give up on?
        *place("b8-0.10", "val", "pip", things=("bnP",)), *val("b8-0.10"), *thing("b8-0.10", "bnP", -0.30, -0.45, 0.0, 1.3), *pip("b8-0.10", 0.22, -0.20, -0.8, s=0.76), ("m:what+0.5", "pip", dict(face=0.0), 0.35), *nod("m:god+0.1", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.3, 0.74), -90, 11, 5.4, 45, 0.06),
        ("b2-0.10", (0.05, 0.0, 0.94), -90, 7, 4.6, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.00), -90, 5, 3.7, 45, 0.05),
        ("b4-0.10", (0.05, 0.0, 0.92), -90, 7, 4.5, 45, 0.05),
        ("m:cl1-0.12", (0.05, 0.1, 0.80), -90, 9, 4.7, 45, 0.05),
        ("m:crowd-0.60", (0.0, 0.0, 0.68), -90, 6, 4.7, 45, 0.05),
        ("m:but-0.12", (0.0, 0.5, 0.42), -90, 32, 5.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.88), -90, 9, 4.4, 45, 0.05),
        ("m:wind-0.12", (0.0, 0.0, 1.02), -90, 4, 4.0, 45, 0.05),
        ("m:breath-0.12", (0.0, 0.5, 0.52), -90, 28, 5.6, 45, 0.05),
        ("b7-0.10", (0.0, 0.4, 0.80), -90, 9, 5.6, 45, 0.06),
        ("m:tell-0.12", (0.0, 0.0, 0.92), -90, 5, 4.4, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 0.92), -90, 5, 4.9, 45, 0.05),
        (None, (0.0, 0.0, 0.58), -90, 7, 3.9, 45, 0.06),
    ],
    sfx=[*[(f"m:ratt+{0.0 + 0.22 * i:.2f}", "clonk.wav", 0.04) for i in range(6)], ("m:cl1-0.02", "clonk.wav", 0.07), ("m:cl1+0.75", "clonk.wav", 0.07), ("m:cl1+1.5", "clonk_big.wav", 0.06), *[(f"m:every+{0.2 + 0.22 * i:.2f}", "clonk.wav", 0.04) for i in range(8)], ("m:wind-0.1", "wind_mighty.wav", 0.07), ("m:stood+0.0", "sparkle.wav", 0.07), ("m:not+0.0", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

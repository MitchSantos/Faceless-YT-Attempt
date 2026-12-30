"""Little Lamb Stories EP76: dinner by bird (1 Kings 17:1-9; 18:10). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(brook=("brook", "tree"), palace=("hall", "throne"), town=("h1", "h2"), out=())
WHO = ("eli", "king", "man", "widow", "pip")
THINGS = ("rA", "rB", "lfA", "mtA", "lfB", "mtB", "lapL", "lapM", "crown", "rock", "sunb", "beamA", "staff", "nl", "gleam", "stk", "cloudA")
place = places(SETS, WHO, THINGS)
LOAD = {"rA": "lfA", "rB": "mtA"}
SIT = dict(kneel=0.90, z=0.0)


def machinery(st, t):
    M = stage.Matrix
    c = st.state["brook"]
    if c["vis"] >= 0.5:
        st.P.brook_pose(st.A["brook"]["root"], c["look"], t)
    for r, q in LOAD.items():                                # what a raven carries hangs from its beak
        c = st.state[r]
        if c["vis"] >= 0.5 and c["sad"] >= 0.5 and st.state[q]["vis"] >= 0.5:
            k = 0.62 if q == "lfA" else 0.80
            st.A[q]["root"].matrix_world = st.A[r]["root"].matrix_basis @ M.Translation((0, -0.165, 0.125 if q == "lfA" else 0.135)) @ M.Scale(k, 4)
    if st.state["crown"]["vis"] >= 0.5:
        st.A["crown"]["root"].matrix_world = st.A["king"]["head"].matrix_world @ M.Translation((0, 0.03, 0.262))


def brook(t, u=1.0):
    return thing(t, "brook", 0.0, -0.62, 0.0, 1.0, look=u) + thing(t, "tree", 1.25, 1.75, 0.0, 1.35)


def eli(t, x=0.0, y=0.15, face=0.0, **ch):
    return who(t, "eli", x, y, face, **{**SIT, **ch})


def perch(t, n, x, y, z, rz=0.0, s=1.75, **ch):
    return thing(t, n, x, y, rz, s, z, **{**dict(wave=0.0, sad=0.0, lean=0.0), **ch})


def fly(t, n, pts, s=1.75, carry=1.0, rz=0.0):
    """pts: (dt, x, y, z) from where it is to where it lands."""
    d0, x, y, z = pts[0]
    out = thing(t, n, x, y, rz, s, z, wave=1.0, sad=carry)
    if carry:
        out += [(t, LOAD[n], dict(vis=1.0, hold=None), 0.04)]
    at = 0.04
    for dt, x, y, z in pts[1:]:
        out.append((f"{t}+{at:.2f}", n, dict(x=x, y=y, z=z), dt))
        at += dt
    return out + [(f"{t}+{at - 0.1:.2f}", n, dict(wave=0.0), 0.25)]


EP = dict(
    slug="ravens", title="DINNER BY BIRD", ref="1 Kings 17",
    verse=["\u201cI have commanded the ravens", "to feed thee there.\u201d"],
    verse_ref="1 KINGS 17:4 (KJV)",
    vo=dict(
        text=("God sent him dinner. By bird.\n"
              "Elijah told the king, \"There won't be any rain. Not until I say so.\" And God told him, \"Now go and hide.\"\n"
              "\"Stay by the little stream. You can drink the water. And I told the ravens to feed you.\"\n"
              "The ravens? Ravens don't bring you food. Ravens take it!\n"
              "But in the morning, here they came. Bread, and meat. And in the evening? Bread, and meat.\n"
              "Every single day. Nobody else knew where he was. But the birds did.\n"
              "And then the stream got smaller. And smaller. And it was gone.\n"
              "And God said, \"Get up. Go to another town. There's a widow there. I already told her to feed you.\"\n"
              "He never got enough for the whole week. He got enough for today.\n"
              "What did God send you today?"),
        beats=["God sent him dinner.", "Elijah told the king,", "\"Stay by the little", "The ravens? Ravens don't", "But in the morning,", "Every single day. Nobody", "And then the stream", "And God said, \"Get", "He never got enough", "What did God send"],
        marks={"by": "By bird", "king": "told the king", "not": "Not until", "god": "And God told him", "hide": "Now go and hide", "drink": "You can drink", "told": "And I told the ravens", "dont": "Ravens don't", "take": "Ravens take it", "here": "here they came", "bread": "Bread, and meat", "eve": "And in the evening", "bread2": "Bread, and meat.", "nobody": "Nobody else", "birds": "But the birds", "small": "And smaller", "gone": "And it was gone", "up": "Get up", "town": "Go to another", "widow": "There's a widow", "week": "for the whole week", "today": "He got enough", "you": "send you today"},
        hold=3.6),
    music=dict(sad="b6", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "dusk", 0.04), ("m:god-0.12", "night", 0.04), ("b2-0.10", "story", 0.04), ("b4-0.10", "firstlight", 0.04), ("m:eve-0.12", "dusk", 0.04), ("b5-0.10", "story", 0.04), ("m:nobody-0.12", "story", 0.04), ("b7-0.10", "firstlight", 0.04), ("m:widow-0.12", "story", 0.04)],
    labels=[("m:bread-0.05", "m:eve-0.15", "BREAKFAST"), ("m:eve+0.55", "b5-0.15", "DINNER")],
    clip_ok=[(n, "*") for n in THINGS + ("brook", "tree", "hall", "throne", "h1", "h2")],
    set=dict(road=False, hills=0, stones=8, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        eli=dict(preset="elder", robe=(0.36, 0.25, 0.19), cloth=(0.34, 0.40, 0.56), skin=(0.62, 0.43, 0.29), hair=(0.40, 0.35, 0.32), beard_col=(0.44, 0.39, 0.36), sash=(0.26, 0.15, 0.09), brows=True, s=0.0),
        king=dict(preset="king", robe=(0.46, 0.18, 0.30), hair=(0.14, 0.09, 0.07), s=0.0), man=dict(preset="man1", robe=(0.62, 0.46, 0.26), brows=True, s=0.0), widow=dict(preset="woman2", robe=(0.44, 0.40, 0.46), cloth=(0.80, 0.76, 0.72), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        **{r: dict(kind="bird", vis=0.0, flap=(0.26 + 0.03 * i, 0.85), args=dict(col=(0.060, 0.062, 0.085), breast=(0.095, 0.095, 0.130), cap=(0.045, 0.046, 0.066))) for i, r in enumerate(("rA", "rB"))},
        lfA=dict(kind="loaf", vis=0.0), mtA=dict(kind="meatbit", vis=0.0), lfB=dict(kind="loaf", vis=0.0), mtB=dict(kind="meatbit", vis=0.0), lapL=dict(kind="loaf", vis=0.0), lapM=dict(kind="meatbit", vis=0.0),
        brook=dict(kind="brook", vis=0.0), tree=dict(kind="olive", vis=0.0), hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", vis=0.0), crown=dict(kind="crown", vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), rock=dict(kind="boulder", vis=0.0, args=dict(r=0.52)),
        sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.40)), beamA=dict(kind="beam", vis=0.0), staff=dict(kind="staff", vis=0.0), stk=dict(kind="sticks", vis=0.0), cloudA=dict(kind="cloud", vis=0.0), nl=dict(kind="glow", x=0.4, y=-1.8, z=2.3, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.9)), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # dinner, by bird
        *place("0", "brook", "eli", things=("rA", "lfA", "lapL")), *brook("0"), *eli("0", -0.05, 0.15, 0.25, head=(-0.25, 0, 0.3), arms=(-1.25, -0.22)), ("0", "lapL", dict(vis=0.0), 0.04), *fly("0", "rA", [(0, 1.05, 0.1, 2.05), (1.0, 0.42, -0.10, 1.35), (0.75, 0.22, -0.28, 0.80)], rz=-0.55), ("1.45", "eli", dict(head=(0, 0, 0.1)), 0.3), ("1.80", "lfA", dict(vis=0.0), 0.04), *thing("1.80", "lapL", 0.07, -0.50, 0.0, 1.02, 1.00), ("1.84", "lapL", dict(x=0.045, y=-0.228, z=0.376, s=0.95), 0.18), ("2.06", "lapL", dict(hold="eli.L", x=0.115, y=-0.03, z=0.075), 0.001), ("1.84", "rA", dict(sad=0.0, wave=1.0), 0.04), ("1.88", "rA", dict(x=0.62, y=0.05, z=1.55, rz=1.2), 0.7), ("m:by+0.2", "eli", dict(joy=1.0), 0.3), ("2.65", "rA", dict(x=1.5, z=2.4), 0.8),
        # no rain; now go and hide
        *place("b1-0.10", "palace", "eli", "king", things=("crown", "staff")), *thing("b1-0.10", "hall", 0.0, -0.55), *thing("b1-0.10", "throne", 0.0, 0.88), *who("b1-0.10", "king", 0.0, 0.93, 0.0, kneel=0.62, z=0.18, arms=(-0.95, 0.12)), *thing("b1-0.10", "crown", 0.0, 0.0), *who("b1-0.10", "eli", -0.58, -0.35, PI2 + 0.55, armR=(-0.9, 0.25)), *held("b1-0.10", "staff", "eli.R", 0.0, -0.03, 0.0, 1.0), ("m:king+0.6", "eli", dict(armL=(-2.6, 0.20)), 0.4), ("m:king+1.6", "eli", dict(armL=(-1.7, 0.15)), 0.35), *shake("m:king+1.7", "eli", 4, 0.22, 0.15), ("m:not-0.1", "king", dict(lean=-0.12, head=(0.05, 0, -0.35), sad=0.3), 0.35), ("m:not+0.4", "king", dict(arms=(-1.4, 0.35)), 0.3),
        *place("m:god-0.12", "out", "eli", things=("nl", "rock", "staff", "beamA")), ("m:god-0.12", "nl", dict(vis=1.0, lit=1.0), 0.04), *thing("m:god-0.12", "rock", 0.50, -0.55, 0.0, 1.0, 0.24), *who("m:god-0.12", "eli", -0.30, -0.10, 0.25, head=(-0.30, 0, 0.2), armR=(-0.9, 0.25)), *held("m:god-0.12", "staff", "eli.R", 0.0, -0.03, 0.0, 1.0), *thing("m:god-0.12", "beamA", -0.30, 0.95, 0.0, 0.85, lit=0.7), ("m:hide-0.05", "beamA", dict(vis=0.0), 0.04), *run("m:hide+0.0", "eli", -0.30, -0.10, 0.48, 0.05, 0.7), ("m:hide+0.05", "eli", dict(face=PI2, head=(0, 0, 0)), 0.2), ("m:hide+0.75", "eli", dict(face=0.0, kneel=0.75, z=0.0), 0.3), ("m:hide+1.2", "eli", dict(head=(0, 0, 0.6)), 0.25), ("m:hide+1.6", "eli", dict(head=(0, 0, -0.6)), 0.25),
        # by the little stream
        *place("b2-0.10", "brook", "eli", things=("rA", "rB")), *brook("b2-0.10"), *eli("b2-0.10", -0.10, 0.10, 0.10), *perch("b2-0.10", "rA", 0.86, 0.62, 0.0, -0.7), *perch("b2-0.10", "rB", 1.10, 0.10, 0.0, -0.9), ("b2-0.10", "rA", dict(vis=0.0), 0.04), ("b2-0.10", "rB", dict(vis=0.0), 0.04), ("b2+0.4", "eli", dict(head=(0.1, 0, 0.5)), 0.4), ("m:drink-0.1", "eli", dict(lean=-0.45, arms=(-1.05, 0.0), head=(0.25, 0, 0)), 0.5), ("m:drink+0.7", "eli", dict(lean=0.0, arms=(-2.15, -0.35), head=(-0.15, 0, 0)), 0.45),
        *[k for i, (n, x, y) in enumerate((("rA", 0.62, 0.02), ("rB", 0.98, 0.40))) for k in fly(f"m:told+{0.15 + 0.25 * i:.2f}", n, [(0, x + 0.7, y + 0.4, 1.9), (0.75, x, y, 0.02)], carry=0.0, rz=-0.8)], ("m:told+0.7", "eli", dict(head=(0.05, 0, 0.7), arms=(-0.5, 0.2)), 0.35), *[(f"m:told+{1.35 + 0.18 * i:.2f}", "rA", dict(rz=-0.8 + (0.35 if i % 2 == 0 else 0.0)), 0.16) for i in range(5)],
        # ravens don't bring food, ravens take it
        *place("b3-0.10", "town", "man", things=("lfA", "rA")), *thing("b3-0.10", "h1", -1.05, 1.9, 0.20, 1.35), *thing("b3-0.10", "h2", 1.30, 2.3, -0.25, 1.3), *who("b3-0.10", "man", 0.0, -0.25, 0.10, armR=(-1.45, 0.10), armL=(-0.4, 0.2), joy=0.6), *held("b3-0.10", "lfA", "man.R", -0.02, -0.06, 0.05, 0.85), *perch("b3-0.10", "rA", -1.30, 1.35, 1.35, 0.6), ("b3-0.05", "rA", dict(x=0.85, y=-0.20, z=0.0, rz=-1.1), 0.04), *[(f"b3+{0.25 + 0.55 * i:.2f}", "rA", dict(x=0.85 - 0.05 * (i + 1), z=0.05 if i % 2 == 0 else 0.0), 0.2) for i in range(6)], ("m:dont+0.2", "man", dict(armR=(-2.0, 0.10), head=(-0.05, 0, 0)), 0.5), ("m:dont+0.8", "man", dict(head=(-0.1, 0, -0.1)), 0.3),
        ("m:take-0.30", "rA", dict(wave=1.0), 0.08), ("m:take-0.28", "rA", dict(x=0.50, y=-0.485, z=0.70), 0.28), ("m:take+0.02", "lfA", dict(hold=None), 0.02), ("m:take+0.02", "rA", dict(sad=1.0), 0.04), ("m:take+0.04", "rA", dict(rz=1.0), 0.30), ("m:take+0.06", "rA", dict(x=1.05, y=-0.2, z=2.2), 0.75), ("m:take+0.10", "man", dict(armL=(-2.7, 0.35), armR=(-2.2, 0.6), sad=1.0, joy=0.0, head=(-0.25, 0, 0.35)), 0.2), *hop("m:take+0.2", "man", 4, 0.10, 0.13),
        # but in the morning, here they came
        *place("b4-0.10", "brook", "eli", things=("rA", "rB", "lfA", "mtA", "sunb")), *brook("b4-0.10"), *thing("b4-0.10", "sunb", -0.95, 3.7, 0.0, 1.0, 1.25), ("b4-0.05", "sunb", dict(z=1.75), 5.0), *eli("b4-0.10", -0.10, 0.15, 0.35, head=(-0.2, 0, 0.4)), *[(f"b4-0.10", n, dict(vis=0.0), 0.04) for n in ("rA", "rB", "lfA", "mtA")], *fly("m:here-0.35", "rA", [(0, 1.35, 0.5, 2.3), (1.3, 0.52, -0.22, 0.02)], rz=-0.75), *fly("m:here+0.05", "rB", [(0, 1.45, 0.8, 2.5), (1.4, 0.92, 0.10, 0.02)], rz=-0.75), ("m:here+0.3", "eli", dict(joy=0.7, head=(0, 0, 0.6)), 0.4), ("m:bread-0.1", "eli", dict(armL=(-1.4, 0.25), joy=1.0), 0.3), *[(f"m:bread+{0.2 + 0.2 * i:.2f}", "rA", dict(z=0.07 if i % 2 == 0 else 0.02), 0.18) for i in range(4)],
        *place("m:eve-0.12", "brook", "eli", things=("rA", "rB", "lfA", "mtA", "sunb", "nl")), *brook("m:eve-0.12"), ("m:eve-0.12", "nl", dict(vis=1.0, lit=0.4), 0.04), *thing("m:eve-0.12", "sunb", 1.0, 3.7, 0.0, 1.0, 1.75), ("m:eve-0.05", "sunb", dict(z=1.15), 4.5), *eli("m:eve-0.12", 0.10, 0.15, -0.35, head=(-0.2, 0, -0.4)), *[(f"m:eve-0.12", n, dict(vis=0.0), 0.04) for n in ("rA", "rB", "lfA", "mtA")], *fly("m:eve+0.1", "rA", [(0, -1.35, 0.5, 2.3), (1.0, -0.46, -0.22, 0.02)], rz=0.75), *fly("m:eve+0.35", "rB", [(0, -1.45, 0.8, 2.5), (1.1, -0.86, 0.10, 0.02)], rz=0.75), ("m:eve+1.2", "eli", dict(armR=(-1.4, 0.25), joy=1.0, head=(0.1, 0, -0.5)), 0.3), *hop("m:eve+1.9", "eli", 3, 0.05, 0.13),
        # every single day
        *place("b5-0.10", "brook", "eli", things=("rA", "rB", "lapL")), *brook("b5-0.10"), *eli("b5-0.10", 0.0, 0.10, 0.0, joy=0.7, arms=(-1.25, -0.22)), *held("b5-0.10", "lapL", "eli.L", 0.106, -0.03, 0.075, 0.95), *perch("b5-0.10", "rA", 0.62, -0.10, 0.02, -0.6), *perch("b5-0.10", "rB", -0.62, -0.10, 0.02, 0.6), *[(f"b5+{0.2 * i:.2f}", n, dict(z=0.07 if (i + q) % 2 == 0 else 0.02), 0.18) for q, n in enumerate(("rA", "rB")) for i in range(12)],
        *place("m:nobody-0.12", "brook", "eli", things=("rA", "rB")), *brook("m:nobody-0.12"), *eli("m:nobody-0.12", 0.0, 0.10, 0.0), ("m:nobody+0.3", "eli", dict(head=(0, 0, 0.6)), 0.35), ("m:nobody+1.1", "eli", dict(head=(0, 0, -0.6)), 0.35), ("m:birds-0.2", "eli", dict(head=(0, 0, 0), joy=0.9), 0.3), *perch("m:nobody-0.12", "rA", 0.0, 0.10, 0.80, 0.0, 1.4), *perch("m:nobody-0.12", "rB", 0.60, -0.10, 0.02, -0.5), ("m:nobody-0.12", "rA", dict(vis=0.0), 0.04), ("m:birds-0.35", "rA", dict(vis=1.0, x=0.5, z=1.6, wave=1.0), 0.04), ("m:birds-0.30", "rA", dict(x=0.0, y=0.12, z=0.815), 0.35), ("m:birds+0.05", "rA", dict(wave=0.0), 0.2),
        # the stream got smaller
        *place("b6-0.10", "brook", "eli", things=("sunb", "rA")), *brook("b6-0.10", 0.85), ("b6+0.5", "brook", dict(look=0.55), 1.6), ("m:small-0.1", "brook", dict(look=0.22), 1.3), ("m:gone-0.3", "brook", dict(look=0.0), 0.9), *thing("b6-0.10", "sunb", 0.55, 3.7, 0.0, 1.15, 3.3), *eli("b6-0.10", 0.0, 0.20, 0.0, head=(0.30, 0, 0)), *perch("b6-0.10", "rA", 0.72, 0.10, 0.02, -0.5), ("m:small+0.0", "eli", dict(sad=0.7, lean=-0.15), 0.5), ("m:gone+0.2", "eli", dict(arms=(-1.1, 0.7), sad=1.0, lean=0.0, head=(0.15, 0, 0)), 0.35),
        # get up
        *place("b7-0.10", "brook", "eli", things=("beamA", "staff")), *brook("b7-0.10", 0.0), *thing("b7-0.10", "beamA", 0.0, 1.25, 0.0, 1.0, lit=0.9), *eli("b7-0.10", 0.0, 0.15, 0.0, sad=0.5, head=(-0.25, 0, 0.1)), *held("b7-0.10", "staff", "eli.R", 0.0, -0.03, 0.0, 1.0, vis=0.0), ("m:up-0.05", "eli", dict(kneel=0.0, sad=0.0), 0.5), ("m:up+0.6", "staff", dict(vis=1.0), 0.04), ("m:up+0.55", "eli", dict(armR=(-0.9, 0.25)), 0.3), ("m:town+0.0", "eli", dict(face=PI2 - 0.4, head=(0, 0, 0)), 0.35), ("m:town+0.3", "eli", dict(x=0.62), 1.4),
        *place("m:widow-0.12", "town", "widow", "eli", things=("stk", "staff")), *thing("m:widow-0.12", "h1", -1.05, 1.9, 0.20, 1.35), *thing("m:widow-0.12", "h2", 1.30, 2.3, -0.25, 1.3), *who("m:widow-0.12", "widow", 0.42, -0.25, -0.30, arms=(-1.3, -0.05)), *thing("m:widow-0.12", "stk", 0.0, -0.36, 0.0, 0.9, 0.78, hold="widow.robe"), *who("m:widow-0.12", "eli", -1.55, 0.10, PI2 - 0.35, armR=(-0.9, 0.25)), *held("m:widow-0.12", "staff", "eli.R", 0.0, -0.03, 0.0, 1.0), ("m:widow+0.3", "eli", dict(x=-0.50), 2.4), ("m:widow+2.0", "widow", dict(face=-0.8, joy=0.4), 0.4),
        # enough for today
        *place("b8-0.10", "brook", "eli", things=("lapL", "lapM", "rA")), *brook("b8-0.10", 0.9), *eli("b8-0.10", 0.0, 0.10, 0.0, arms=(-1.25, 0.10), head=(0.25, 0, 0)), *held("b8-0.10", "lapL", "eli.L", 0.02, -0.03, 0.075, 0.85), *held("b8-0.10", "lapM", "eli.R", 0.0, -0.05, 0.10, 0.85, ry=0.3), *perch("b8-0.10", "rA", 0.66, -0.05, 0.02, -0.6), ("m:week-0.1", "eli", dict(head=(0.1, 0, 0.4)), 0.35), ("m:today-0.05", "eli", dict(head=(-0.05, 0, 0), joy=1.0), 0.35), *hop("m:today+0.1", "eli", 2, 0.05, 0.13),
        # what did God send you today?
        *place("b9-0.10", "brook", "pip", things=("rA", "lfA")), *brook("b9-0.10"), *pip("b9-0.10", -0.16, 0.05, PI2 - 0.5, s=0.72), *fly("b9-0.05", "rA", [(0, 1.25, 0.3, 1.6), (1.0, 0.50, -0.05, 0.02)], rz=-0.55), ("m:you-0.3", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:you+0.2", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.10, 0.0, 0.78), -90, 9, 4.4, 45, 0.10),
        ("m:god-0.12", (-0.05, 0.2, 0.92), -90, 6, 4.9, 45, 0.10),
        ("b2-0.10", (0.05, 0.0, 0.80), -90, 6, 4.4, 45, 0.06),
        ("b3-0.10", (0.10, -0.1, 0.62), -90, 12, 4.4, 45, 0.12),
        ("b4-0.10", (0.10, 0.0, 0.92), -90, 6, 4.6, 45, 0.06),
        ("m:eve-0.12", (0.14, 0.0, 0.78), -90, 9, 4.7, 45, 0.10),
        ("b5-0.10", (-0.10, 0.0, 0.78), -90, 9, 4.7, 45, 0.08),
        ("m:nobody-0.12", (0.0, -0.1, 0.60), -90, 11, 4.2, 45, 0.06),
        ("b6-0.10", (0.05, 0.0, 0.74), -90, 7, 3.4, 45, 0.08),
        ("b7-0.10", (0.0, -0.2, 0.62), -90, 14, 4.8, 45, 0.12),
        ("m:widow-0.12", (0.05, 0.0, 0.84), -90, 7, 4.8, 45, 0.08),
        ("b8-0.10", (0.0, 0.2, 0.80), -90, 5, 4.8, 45, 0.08),
        ("b9-0.10", (0.05, -0.1, 0.60), -90, 9, 3.6, 45, 0.10),
        (None, (0.08, -0.1, 0.46), -90, 12, 3.8, 45, 0.08),
    ],
    sfx=[("0.05", "zip-up.wav", 0.03), ("1.8", "boing.wav", 0.06), ("m:hide+0.0", "zip-up.wav", 0.05), ("b2+0.0", "drip.wav", 0.05), ("m:drink+0.1", "splash.wav", 0.04), ("m:take+0.0", "zip-up.wav", 0.09), ("m:here+0.9", "puff.wav", 0.05), ("m:bread+0.0", "sparkle.wav", 0.07), ("m:eve+1.2", "sparkle.wav", 0.06), ("m:birds+0.05", "boing.wav", 0.06), ("m:gone+0.1", "slide-down.wav", 0.05), ("m:up-0.05", "sparkle.wav", 0.08), ("m:today+0.0", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

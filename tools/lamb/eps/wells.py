"""Little Lamb Stories EP129: the man who kept digging (Genesis 26:15-25). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(dry1=("rkA",), dry2=("rkB", "pmA"), dry3=("pmA", "pmB"), out=())
WHO = ("isa", "d1", "d2", "sh1", "sh2", "sh3", "pip")
THINGS = ("wl", "sgA", "sgB", "sgC", "spd", "spdB", "pitA", "pileA", "cl", "gA", "gB", "goat1", "sunb", "folk")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])


def land(t, w):
    return {1: lambda: thing(t, "rkA", -1.35, 1.8, 0.3, 1.2), 2: lambda: thing(t, "rkB", 1.35, 1.8, 1.4, 1.1) + thing(t, "pmA", -1.25, 2.0, 0.0, 1.1), 3: lambda: thing(t, "pmA", -1.15, 1.8, 0.0, 1.15) + thing(t, "pmB", 1.20, 2.1, 1.2, 1.1)}[w]()


def dig(t, n, x, y, face, k, tool, dt=0.42):
    """Down goes the spade, up comes the earth."""
    o = who(t, n, x, y, face, lean=0.10, arms=(-0.95, -0.05)) + held(t, tool, f"{n}.L", -0.04, -0.03, 0.06, 1.0)
    for i in range(k):
        a = f"{t}+{0.1 + dt * i:.2f}"
        o += [(a, n, dict(lean=0.32, arms=(-0.75, -0.05)), dt * 0.45), (f"{a}+{dt * 0.5:.2f}", n, dict(lean=0.04, arms=(-1.25, -0.02)), dt * 0.45)]
    return o


def come(t, side=1, y=0.0):
    """The other shepherds arrive, all three of them."""
    o = []
    for i, n in enumerate(("sh1", "sh2", "sh3")):
        o += who(t, n, side * (1.75 + 0.45 * i), y + 0.30 * i, -side * (PI2 - 0.35), sad=0.7) + [(f"{t}+0.05", n, dict(x=side * (0.72 + 0.34 * i)), 1.0)]
    return o


EP = dict(
    slug="wells", title="SO HE DUG ANOTHER ONE", ref="Genesis 26",
    verse=["\u201cFor now the LORD hath", "made room for us.\u201d"],
    verse_ref="GENESIS 26:22 (KJV)",
    vo=dict(
        text=("They took his well. And he didn't fight them. He just picked up his shovel.\n"
              "Isaac lived in a dry, dry land. And out there, a well is everything.\n"
              "So his men dug, and dug. And they found water! And then some other shepherds came. \"That's our water!\"\n"
              "So Isaac gave that well a name. He called it... Argument. And he moved on.\n"
              "And they dug another one. \"That one's ours, too!\" So he called that one... Fight. And he moved on.\n"
              "And they dug a third one. And they waited. And nobody came.\n"
              "And he called that one... Room. \"Now God has made room for us,\" he said.\n"
              "If he had stayed to fight for the first one, he would never have found the third.\n"
              "What are you still fighting for... that you could just walk away from?"),
        beats=["They took his well.", "Isaac lived in a", "So his men dug,", "So Isaac gave that", "And they dug another", "And they dug a third", "And he called that", "If he had stayed", "What are you still"],
        marks={"fight0": "And he didn't fight", "picked": "He just picked", "every": "And out there", "found": "And they found", "came": "And then some", "ours": "\"That's our", "arg": "Argument.", "moved": "And he moved on", "ours2": "\"That one's", "fight": "Fight.", "moved2": "And he moved on", "waited": "And they waited", "nobody": "And nobody came", "room": "Room.", "now": "\"Now God has", "stayed": "If he had stayed", "third": "he would never", "still": "What are you still", "walk": "that you could"},
        hold=3.6),
    music=dict(sad="m:came", resolve="m:room"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("m:room-0.12", "morning", 0.04), ("b7-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB", "pmA", "pmB")],
    labels=[("m:arg-0.05", "b4-0.2", "WELL #1: ARGUMENT"), ("m:fight-0.05", "b5-0.2", "WELL #2: FIGHT"), ("m:room-0.05", "m:now-0.2", "WELL #3: ROOM")],
    touch=[("sh1", "sh2"), ("sh2", "sh3"), ("d1", "d2")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        isa=dict(preset="man4", robe=(0.34, 0.50, 0.46), hair=(0.30, 0.19, 0.11), brows=True, s=0.0), d1=dict(preset="man3", robe=(0.62, 0.46, 0.26), s=0.0), d2=dict(preset="man4", robe=(0.52, 0.34, 0.26), beard=False, s=0.0),
        sh1=dict(preset="shepherd", brows=True, s=0.0), sh2=dict(preset="man2", brows=True, s=0.0), sh3=dict(preset="man3", robe=(0.36, 0.30, 0.34), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), pmA=dict(kind="palm", vis=0.0), pmB=dict(kind="palm", vis=0.0), wl=dict(kind="well", vis=0.0), sgA=dict(kind="signpost", vis=0.0, args=dict(text="ARGUMENT", size=0.086, col=(0.05, 0.02, 0.01))), sgB=dict(kind="signpost", vis=0.0, args=dict(text="FIGHT", size=0.135, col=(0.05, 0.02, 0.01))), sgC=dict(kind="signpost", vis=0.0, args=dict(text="ROOM", size=0.145, col=(0.05, 0.02, 0.01))),
        spd=dict(kind="spade", vis=0.0), spdB=dict(kind="spade", vis=0.0), pitA=dict(kind="pit", vis=0.0), pileA=dict(kind="dirtpile", vis=0.0), cl=dict(kind="splash", vis=0.0), gA=dict(kind="sheep", vis=0.0), gB=dict(kind="sheep", vis=0.0), goat1=dict(kind="goat", vis=0.0), sunb=dict(kind="sunball", vis=0.0), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.74, gap=0.50)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # they took his well; he picked up his shovel
        *place("0", "dry1", "isa", "sh1", "sh2", things=("wl", "spd")), *land("0", 1), *thing("0", "wl", 0.45, 0.35, 0.0, 0.85), *who("0", "sh1", 0.95, -0.35, -0.7, arms="hips", sad=0.7), *who("0", "sh2", 1.05, 0.62, -0.7, arms=(-1.2, -0.30), sad=0.7), *who("0", "isa", -0.45, -0.10, PI2 - 0.55), *thing("0", "spd", -0.92, -0.20, 0.0, 1.0, 0.38), ("m:fight0+0.1", "isa", dict(arms=(-0.5, 0.7)), 0.3), ("m:picked-0.1", "isa", dict(face=-0.35, arms="down"), 0.35), ("m:picked+0.35", "spd", dict(hold="isa.R", x=0.0, y=-0.03, z=0.02), 0.04), ("m:picked+0.45", "isa", dict(armR=(-2.2, 0.35)), 0.3),
        # a dry, dry land
        *place("b1-0.10", "dry1", "isa", things=("sunb", "goat1")), *land("b1-0.10", 1), *thing("b1-0.10", "sunb", 0.70, 3.4, 0.0, 1.0, 2.75), *who("b1-0.10", "isa", 0.0, 0.0, 0.0, armL=(-2.45, -0.15), head=(-0.10, 0, 0)), *thing("b1-0.10", "goat1", 0.72, 0.30, -0.6, 0.8), ("m:every-0.1", "isa", dict(armL=(-0.6, 0.8), armR=(-0.6, 0.8), head=(0, 0, 0)), 0.35),
        # they dug, and they found water. That's ours!
        *place("b2-0.10", "dry1", "d1", "d2", things=("spd", "spdB", "pitA", "pileA")), *land("b2-0.10", 1), *thing("b2-0.10", "pitA", 0.0, 0.0, 0.0, 1.0), *thing("b2-0.10", "pileA", 0.75, 0.45, 0.0, 1.0), *dig("b2-0.10", "d1", -0.55, 0.30, 0.8, 5, "spd"), *dig("b2-0.08", "d2", 0.55, 0.30, -0.8, 5, "spdB", 0.47),
        *place("m:found-0.12", "dry1", "d1", "d2", "isa", things=("wl", "cl")), *land("m:found-0.12", 1), *thing("m:found-0.12", "wl", 0.0, 0.0, 0.0, 0.95), *thing("m:found-0.12", "cl", 0.0, -0.02, 0.0, 0.0, 0.30), ("m:found+0.0", "cl", dict(s=0.42, z=0.42), 0.2), ("m:found+0.8", "cl", dict(s=0.0, z=0.25), 0.3), *who("m:found-0.12", "d1", -0.78, 0.25, 0.6, joy=1.0, arms="up"), *who("m:found-0.12", "d2", 0.78, 0.25, -0.6, joy=1.0, arms="up"), *who("m:found-0.12", "isa", 0.0, 0.85, 0.0, joy=1.0, arms="up"), *hop("m:found+0.0", "d1", 4, 0.08, 0.14), *hop("m:found+0.1", "d2", 4, 0.08, 0.14),
        *place("m:came-0.12", "dry1", "isa", "sh1", "sh2", "sh3", things=("wl",)), *land("m:came-0.12", 1), *thing("m:came-0.12", "wl", 0.0, 0.62, 0.0, 0.85), *who("m:came-0.12", "isa", -0.62, -0.05, PI2 - 0.45), *come("m:came-0.12", 1, -0.10), ("m:ours-0.05", "sh1", dict(armL=(-1.6, 0.9)), 0.25), ("m:ours+0.1", "sh2", dict(arms="hips"), 0.25), ("m:ours+0.3", "isa", dict(head=(0.15, 0, 0)), 0.3),
        # Argument
        *place("b3-0.10", "dry1", "isa", things=("wl",)), *land("b3-0.10", 1), *thing("b3-0.10", "wl", -0.45, 0.45, 0.0, 0.90), *who("b3-0.10", "isa", 0.35, -0.10, -0.45, arms=(-1.1, 0.0)), *thing("m:arg-0.12", "sgA", 0.15, -0.55, 0.0, 0.05), ("m:arg-0.05", "sgA", dict(s=1.0), 0.25), ("m:arg+0.1", "isa", dict(arms="down", x=0.95, face=0.0), 0.3), ("m:moved-0.1", "isa", dict(face=PI2 - 0.2, x=1.7), 0.9),
        # Fight
        *place("b4-0.10", "dry2", "d1", "sh1", "sh2", "sh3", things=("wl",)), *land("b4-0.10", 2), *thing("b4-0.10", "wl", 0.0, 0.62, 0.0, 0.85), *who("b4-0.10", "d1", 0.60, -0.05, -PI2 + 0.45, joy=0.6, arms="up"), *come("m:ours2-0.95", -1, -0.10), ("m:ours2-0.05", "sh1", dict(armR=(-1.6, 0.9)), 0.25), ("m:ours2+0.1", "d1", dict(arms="down", joy=0.0, sad=0.6), 0.3),
        *place("m:fight-0.95", "dry2", "isa", things=("wl",)), *land("m:fight-0.95", 2), *thing("m:fight-0.95", "wl", -0.45, 0.45, 0.0, 0.90), *who("m:fight-0.95", "isa", 0.95, -0.10, -0.45), *thing("m:fight-0.95", "sgB", 0.15, -0.55, 0.0, 0.05), ("m:fight-0.05", "sgB", dict(s=1.0), 0.25), ("m:moved2-0.1", "isa", dict(face=PI2 - 0.2, x=1.7), 0.9),
        # a third one, and nobody came
        *place("b5-0.10", "dry3", "d1", "d2", things=("spd", "spdB", "pitA", "pileA")), *land("b5-0.10", 3), *thing("b5-0.10", "pitA", 0.0, 0.0, 0.0, 1.0), *thing("b5-0.10", "pileA", 0.75, 0.45, 0.0, 1.0), *dig("b5-0.10", "d1", -0.55, 0.30, 0.8, 5, "spd"), *dig("b5-0.08", "d2", 0.55, 0.30, -0.8, 5, "spdB", 0.47),
        *place("m:waited-0.12", "dry3", "isa", "d1", "d2", things=("wl",)), *land("m:waited-0.12", 3), *thing("m:waited-0.12", "wl", 0.0, 0.62, 0.0, 0.85), *who("m:waited-0.12", "isa", 0.0, -0.15, 0.0, head=(0, 0, -0.6)), *who("m:waited-0.12", "d1", -0.72, 0.10, -0.5), *who("m:waited-0.12", "d2", 0.72, 0.10, 0.5), ("m:waited+0.6", "isa", dict(head=(0, 0, 0.6)), 0.5), ("m:nobody+0.0", "isa", dict(head=(0, 0, 0), arms=(-0.6, 0.8)), 0.35),
        # Room
        *place("b6-0.10", "dry3", "isa", things=("wl",)), *land("b6-0.10", 3), *thing("b6-0.10", "wl", -0.45, 0.45, 0.0, 0.90), *who("b6-0.10", "isa", 0.95, -0.10, -0.45, joy=0.8), *thing("b6-0.10", "sgC", 0.15, -0.55, 0.0, 0.05), ("m:room-0.05", "sgC", dict(s=1.0), 0.25),
        *place("m:now-0.12", "dry3", "isa", "d1", "d2", things=("wl", "gA", "gB", "goat1")), *land("m:now-0.12", 3), *thing("m:now-0.12", "wl", 0.0, 0.55, 0.0, 0.90), *who("m:now-0.12", "isa", 0.0, -0.20, 0.0, joy=1.0, arms=(-2.2, 0.75), head=(-0.15, 0, 0)), *who("m:now-0.12", "d1", -0.75, 0.40, 0.3, joy=1.0), *who("m:now-0.12", "d2", 0.75, 0.40, -0.3, joy=1.0), *thing("m:now-0.12", "gA", -0.85, -0.20, 0.5, 0.55), *thing("m:now-0.12", "gB", 0.85, -0.25, -0.5, 0.55),
        # if he had stayed to fight
        *place("b7-0.10", "dry1", "isa", "sh1", things=("wl", "sgA")), *land("b7-0.10", 1), *thing("b7-0.10", "wl", 0.0, 0.75, 0.0, 0.85), *thing("b7-0.10", "sgA", 0.0, 0.05, 0.0, 0.80), *who("b7-0.10", "isa", -0.62, -0.20, PI2 - 0.40, sad=0.9, armL=(-1.6, 0.2)), *who("b7-0.10", "sh1", 0.62, -0.20, -PI2 + 0.40, sad=0.9, armR=(-1.6, 0.2)), *[(f"m:stayed+{0.2 + 0.3 * i:.2f}", n, dict(lean=0.10 if (i + j) % 2 else 0.0), 0.2) for i in range(6) for j, n in enumerate(("isa", "sh1"))],
        *place("m:third-0.12", "dry3", things=("wl", "sgC", "gA")), *land("m:third-0.12", 3), *thing("m:third-0.12", "wl", -0.30, 0.45, 0.0, 0.95), *thing("m:third-0.12", "sgC", 0.52, -0.20, 0.0, 1.0), *thing("m:third-0.12", "gA", -0.80, -0.35, 0.5, 0.6),
        # what are you still fighting for?
        *place("b8-0.10", "dry1", "pip", things=("wl", "sgA")), *land("b8-0.10", 1), *thing("b8-0.10", "wl", 0.50, 0.65, 0.0, 0.80), *thing("b8-0.10", "sgA", 0.50, -0.10, 0.0, 0.80), *pip("b8-0.10", -0.42, -0.30, 0.9, s=0.70), ("m:still+0.4", "pip", dict(face=0.0), 0.35), *nod("m:walk+0.4", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.12, 0.0, 0.98), -90, 7, 5.3, 45, 0.08),
        ("b2-0.10", (0.10, 0.2, 1.16), -90, 4, 5.0, 45, 0.06),
        ("m:found-0.12", (0.0, 0.1, 0.78), -90, 9, 4.2, 45, 0.06),
        ("m:came-0.12", (0.0, 0.1, 0.96), -90, 7, 4.6, 45, 0.05),
        ("b3-0.10", (0.05, 0.0, 0.96), -90, 6, 4.6, 45, 0.05),
        ("b4-0.10", (0.05, 0.0, 0.86), -90, 6, 4.3, 45, 0.05),
        ("m:fight-0.95", (-0.05, 0.0, 0.96), -90, 6, 4.6, 45, 0.05),
        ("b5-0.10", (0.05, 0.0, 0.86), -90, 6, 4.3, 45, 0.05),
        ("m:waited-0.12", (0.0, 0.1, 0.78), -90, 9, 4.2, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.96), -90, 5, 4.5, 45, 0.06),
        ("m:now-0.12", (0.05, 0.0, 0.86), -90, 6, 4.3, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.96), -90, 6, 4.9, 45, 0.05),
        ("m:third-0.12", (0.0, 0.0, 0.92), -90, 5, 4.1, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.84), -90, 6, 4.3, 45, 0.06),
        (None, (0.03, 0.0, 0.62), -90, 7, 4.3, 45, 0.06),
    ],
    sfx=[("b2+0.2", "dig.wav", 0.07), ("m:found+0.0", "splash.wav", 0.08), ("m:arg-0.05", "clonk.wav", 0.07), ("m:fight-0.05", "clonk.wav", 0.07), ("b5+0.2", "dig.wav", 0.07), ("m:room-0.05", "clonk.wav", 0.06), ("m:room+0.1", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

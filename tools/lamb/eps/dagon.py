"""Little Lamb Stories EP96: the statue that fell down (1 Samuel 5). Family-friendly: a stone statue on its face."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(temple=("hall", "plin", "ark"), door=("dr",), field=("tA",), road=("pa", "pb"), out=())
WHO = ("m1", "m2", "m3", "m4", "pip")
THINGS = ("ido", "idoB", "hd", "ha", "hb", "legP", "arkM", "oxA", "cartA", "rays", "glowA", "starsP", "moonP")
place = places(SETS, WHO, THINGS)
IX, IY = -0.62, 0.95                         # the statue's block; the ark stands to its right
AX = 0.55


def machinery(st, t):
    P = st.P
    if st.state["legP"]["vis"] > 0.5:
        P.legion_pose(st.A["legP"]["root"], t, st.state["legP"]["look"])
    if st.state["cartA"]["vis"] > 0.5:
        P.roll_wheels(st.A["cartA"]["root"], st.state["oxA"]["x"])


def temple(t, lit=0.0):
    return thing(t, "hall", 0.0, -0.10) + thing(t, "plin", IX, IY) + thing(t, "ark", AX, IY, PI2, 1.0) + [(t, "glowA", dict(vis=1.0, x=AX, y=IY - 0.45, z=0.75, lit=lit), 0.04)]


def up(t):
    """Dagon on his block."""
    return [(t, "ido", dict(vis=1.0, x=IX, y=IY, z=0.22, s=1.0, rx=0.0, ry=0.0, rz=0.0), 0.04)]


def down(t, n="ido"):
    """Dagon flat on his face, in front of the ark."""
    return [(t, n, dict(vis=1.0, x=-0.80, y=0.18, z=0.25, s=1.0, rx=1.54, ry=0.0, rz=PI2 - 0.06), 0.04)]


EP = dict(
    slug="dagon", title="THE STATUE THAT FELL DOWN", ref="1 Samuel 5",
    verse=["\u201cBehold, Dagon was fallen upon his face", "\u2026before the ark of the LORD.\u201d"],
    verse_ref="1 SAMUEL 5:3 (KJV)",
    vo=dict(
        text=("In the morning, their god was lying on his face.\n"
              "The Philistines had won a battle. And they took the ark, God's golden box. And they put it next to their own god. A big statue, called Dagon.\n"
              "\"Look what we've got!\" they said. And they closed the door, and they went to bed.\n"
              "And in the morning? The statue was on the floor. Flat on his face. In front of the golden box.\n"
              "\"Oops,\" they said. And they picked him up, and they put him back.\n"
              "Now, think about that. They had to pick up their god.\n"
              "And the next morning, he was down again. And this time, his head came off! And his hands, too!\n"
              "And nobody had been in there all night. Nobody... but God.\n"
              "And after that, they couldn't wait to give the box back.\n"
              "So what do you keep picking up... that should be holding you?"),
        beats=["In the morning, their", "The Philistines had won", "\"Look what we've got!\"", "And in the morning?", "\"Oops,\" they said. And", "Now, think about that.", "And the next morning,", "And nobody had been", "And after that, they", "So what do you"],
        marks={"face": "their god was lying", "won": "The Philistines", "took": "And they took", "put": "And they put it", "big": "A big statue", "lookw": "Look what", "closed": "And they closed", "bed": "and they went", "morn": "And in the morning?", "floor": "The statue was", "flat": "Flat on", "front": "In front of", "oops": "Oops", "pick": "And they picked", "back": "and they put him", "think": "Now, think", "had": "They had to", "next": "And the next", "head": "And this time", "hands": "And his hands", "nobody": "And nobody", "god": "but God", "after": "And after that", "box": "give the box", "keep": "So what do", "hold": "that should"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:after"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "morning", 0.04), ("m:won-0.12", "dusk", 0.04), ("m:closed-0.12", "night", 0.04), ("m:morn-0.12", "morning", 0.04), ("m:oops-0.12", "story", 0.04), ("m:next-0.12", "morning", 0.04), ("m:nobody-0.12", "night", 0.04), ("m:after-0.12", "story", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:morn+0.0", "m:floor-0.10", "DAY 1"), ("m:next+0.0", "m:head-0.15", "DAY 2")],
    clip_ok=[(n, "*") for n in THINGS + ("hall", "plin", "ark", "dr", "tA", "pa", "pb")],
    set=dict(road=False, hills=0, stones=4, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.5, 0.8), (1.7, 4.5, 5.0, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        m1=dict(preset="man4", robe=(0.60, 0.26, 0.22), beard=True, brows=True, s=0.0), m2=dict(preset="man1", robe=(0.36, 0.40, 0.54), brows=True, s=0.0), m3=dict(preset="man2", robe=(0.64, 0.50, 0.26), brows=True, s=0.0), m4=dict(preset="man3", robe=(0.46, 0.34, 0.46), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), plin=dict(kind="plinth", vis=0.0), ark=dict(kind="arkrest", vis=0.0), dr=dict(kind="boltdoor", vis=0.0), tA=dict(kind="camptent", vis=0.0), pa=dict(kind="palm", vis=0.0), pb=dict(kind="palm", vis=0.0),
        ido=dict(kind="idol", vis=0.0, args=dict(block=False)), idoB=dict(kind="idol", vis=0.0, args=dict(block=False, whole=False)), hd=dict(kind="idolhead", vis=0.0), ha=dict(kind="idolhand", vis=0.0), hb=dict(kind="idolhand", vis=0.0),
        legP=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 5), (0.46, 6), (0.92, 7)), cols=((0.60, 0.26, 0.22), (0.56, 0.24, 0.20), (0.62, 0.30, 0.24)), tag="P")), arkM=dict(kind="covenant", vis=0.0), oxA=dict(kind="ox", vis=0.0), cartA=dict(kind="oxcart", vis=0.0), rays=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.30, count=44, size=0.3)), glowA=dict(kind="glow", vis=0.0, args=dict(power=26.0, r=0.35, count=40, size=0.3)),
        starsP=dict(kind="stars", vis=0.0), moonP=dict(kind="moon", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # lying on his face
        *place("0", "temple", "m1"), *temple("0"), *down("0"), *who("0", "m1", 1.15, -0.45, -PI2 + 0.2, s=0.92), *run("0.05", "m1", 1.15, -0.45, 0.62, -0.45, 0.8, 0.04, 0.2), ("0.95", "m1", dict(arms=(-1.8, 0.7), head=(0.15, 0, 0)), 0.18), *hop("0.95", "m1", 1, 0.09, 0.15), ("2.0", "m1", dict(arms=(-1.6, -0.40), face=-0.35), 0.35),
        # they had won, and took the golden box
        *place("m:won-0.12", "field", things=("legP",)), *thing("m:won-0.12", "tA", 1.6, 2.6, -0.3, 1.0), *thing("m:won-0.12", "legP", 0.0, 0.15, look=1.0),
        *place("m:took-0.12", "field", "m1", "m2", "m3", "m4", things=("arkM",)), ("m:took-0.12", "tA", dict(vis=0.0), 0.04), *thing("m:took-0.12", "arkM", -0.30, 0.0, PI2, 1.0, -0.22), *who("m:took-0.12", "m1", 0.30, -0.47, PI2, s=0.90, armL=(-1.4, -0.1)), *who("m:took-0.12", "m2", 0.30, 0.47, PI2, s=0.90, armR=(-1.4, -0.1)), *who("m:took-0.12", "m3", -1.07, -0.47, PI2, s=0.90, armL=(-1.4, -0.1)), *who("m:took-0.12", "m4", -1.07, 0.47, PI2, s=0.90, armR=(-1.4, -0.1)), ("m:took-0.08", "arkM", dict(x=0.32), 2.7), *[k for n, x, y in (("m1", 0.30, -0.47), ("m2", 0.30, 0.47), ("m3", -1.07, -0.47), ("m4", -1.07, 0.47)) for k in ((("m:took-0.08"), n, dict(x=x + 0.62), 2.7),)],
        *place("m:put-0.12", "temple", "m1", "m2"), *temple("m:put-0.12", 0.25), *up("m:put-0.12"), ("m:put-0.12", "ark", dict(z=0.55), 0.04), *who("m:put-0.12", "m1", 0.02, 0.40, PI2 + 0.75 - 0.6, s=0.90, arms=(-1.6, 0.1)), *who("m:put-0.12", "m2", 1.10, 0.40, -PI2 - 0.75 + 0.6, s=0.90, arms=(-1.6, 0.1)), ("m:put+0.2", "ark", dict(z=0.0), 0.7), ("m:put+0.2", "m1", dict(arms=(-0.8, 0.1), lean=-0.10), 0.7), ("m:put+0.2", "m2", dict(arms=(-0.8, 0.1), lean=-0.10), 0.7),
        *place("m:big-0.12", "temple"), *temple("m:big-0.12", 0.2), *up("m:big-0.12"),
        # look what we've got!
        *place("m:lookw-0.12", "temple", "m1", "m2", "m3"), *temple("m:lookw-0.12", 0.25), *up("m:lookw-0.12"), *who("m:lookw-0.12", "m1", -0.74, -0.22, 0.25, s=0.90, joy=1.0, armR=(-1.8, 0.6), armL="hips"), *who("m:lookw-0.12", "m2", 0.02, -0.35, 0.0, s=0.90, joy=1.0, arms=(-2.4, 0.4)), *who("m:lookw-0.12", "m3", 0.78, -0.22, -0.25, s=0.90, joy=1.0, armL=(-1.8, 0.6), armR="hips"), *hop("m:lookw+0.1", "m2", 4, 0.07, 0.14), *hop("m:lookw+0.2", "m1", 3, 0.05, 0.14), *hop("m:lookw+0.3", "m3", 3, 0.05, 0.14),
        *place("m:closed-0.12", "door", "m1", "m2", things=("starsP", "moonP")), *thing("m:closed-0.12", "starsP", 0.0, 3.8), *thing("m:closed-0.12", "moonP", 0.85, 3.6, 0.0, 0.7, 2.75), *thing("m:closed-0.12", "dr", 0.0, 0.85, 0.0, 1.05), *who("m:closed-0.12", "m1", -0.45, 0.25, PI - 0.45, s=0.90, armR=(-1.5, 0.2)), *who("m:closed-0.12", "m2", 0.62, 0.0, 0.1, s=0.90), ("m:closed+1.0", "m1", dict(face=-0.3, armR=(-0.3, 0.2)), 0.3), ("m:bed+0.0", "m2", dict(arms=(-2.6, 0.5), head=(-0.25, 0, 0), eyes=1.0), 0.4), ("m:bed+0.7", "m2", dict(arms=(-0.3, 0.2), head=(0, 0, 0), eyes=0.0), 0.3),
        # in the morning?
        *place("m:morn-0.12", "temple", "m1", "m2"), *temple("m:morn-0.12", 0.1), ("m:morn-0.12", "ido", dict(vis=0.0), 0.04), *who("m:morn-0.12", "m1", -0.40, -0.45, PI - 0.30, s=0.90), *who("m:morn-0.12", "m2", 0.36, -0.45, PI + 0.30, s=0.90), *hop("m:morn+0.9", "m1", 1, 0.08, 0.14), *hop("m:morn+0.95", "m2", 1, 0.08, 0.14), ("m:morn+0.9", "m1", dict(armL=(-1.8, 0.10), armR=(-1.8, 0.7)), 0.15), ("m:morn+0.95", "m2", dict(armL=(-1.8, 0.7), armR=(-1.8, 0.10)), 0.15),
        *place("m:floor-0.12", "temple"), *temple("m:floor-0.12", 0.2), *down("m:floor-0.12"), ("m:front-0.1", "glowA", dict(lit=0.9), 0.6),
        # oops
        *place("m:oops-0.12", "temple", "m1", "m2"), *temple("m:oops-0.12", 0.2), *down("m:oops-0.12"), *who("m:oops-0.12", "m1", -0.45, -0.35, PI2 - 0.6, s=0.90, armR=(-1.8, -0.42), head=(0.15, 0, 0)), *who("m:oops-0.12", "m2", 0.45, -0.35, -PI2 + 0.6, s=0.90, arms=(-1.2, 0.6), head=(0.15, 0, 0)), ("m:pick-0.1", "m1", dict(face=PI - 0.2, arms=(-1.0, 0.1), lean=-0.16), 0.3), ("m:pick-0.1", "m2", dict(face=PI + 0.2, arms=(-1.0, 0.1), lean=-0.16), 0.3), ("m:pick+0.25", "ido", dict(rx=0.75, z=0.30), 0.7), ("m:pick+0.95", "ido", dict(rx=0.0, z=0.22, x=IX, y=IY, rz=0.0), 0.8), ("m:pick+0.4", "m1", dict(lean=0.10, arms=(-1.7, 0.1)), 0.8), ("m:pick+0.4", "m2", dict(lean=0.10, arms=(-1.7, 0.1)), 0.8), ("m:back+0.7", "m1", dict(lean=0.0, arms=(-0.4, 0.3)), 0.3), ("m:back+0.7", "m2", dict(lean=0.0, arms=(-0.4, 0.3)), 0.3),
        # they had to pick up their god
        *place("m:think-0.12", "temple", "m1"), *temple("m:think-0.12", 0.2), *up("m:think-0.12"), *who("m:think-0.12", "m1", -1.18, 0.45, PI2 + 0.35, s=0.88, arms=(-1.6, 0.0)), *[(f"m:think+{0.2 + 0.35 * i:.2f}", "ido", dict(ry=0.05 if i % 2 else -0.05), 0.33) for i in range(4)], ("m:think+1.7", "ido", dict(ry=0.0), 0.2), ("m:had+0.6", "m1", dict(face=0.4, arms=(-1.2, 0.7), head=(0, 0.15, 0)), 0.35),
        # down again
        *place("m:next-0.12", "temple", "m1", "m2"), *temple("m:next-0.12", 0.2), ("m:next-0.12", "ido", dict(vis=0.0), 0.04), *down("m:next-0.12", "idoB"), ("m:next-0.12", "hd", dict(vis=0.0), 0.04), *who("m:next-0.12", "m1", 0.40, -0.50, PI + 0.35, s=0.90, armL=(-1.8, 0.10), armR=(-1.8, 0.7)), *who("m:next-0.12", "m2", 0.98, -0.35, PI + 0.6, s=0.90, arms=(-1.6, -0.35)),
        *place("m:head-0.12", "temple", things=("ha", "hb")), *temple("m:head-0.12", 0.2), *down("m:head-0.12", "idoB"), ("m:head-0.12", "hd", dict(vis=1.0, x=0.48, y=0.12, z=0.22, s=1.1, ry=0.0, rx=0.2, rz=0.0), 0.04), ("m:head+0.35", "hd", dict(x=0.62, y=-0.30, z=0.19, ry=2.0), 0.35), ("m:head+0.70", "hd", dict(x=0.35, y=-0.45, ry=-0.25), 0.8), ("m:head-0.12", "ha", dict(vis=0.0), 0.04), ("m:head-0.12", "hb", dict(vis=0.0), 0.04), ("m:hands-0.1", "ha", dict(vis=1.0, x=-0.15, y=-0.30, z=0.40, s=1.3), 0.04), ("m:hands-0.06", "ha", dict(z=0.07, x=-0.22), 0.25), ("m:hands+0.15", "hb", dict(vis=1.0, x=-0.45, y=-0.30, z=0.40, s=1.3), 0.04), ("m:hands+0.19", "hb", dict(z=0.07, x=-0.52, y=-0.42), 0.25),
        # nobody in there all night
        *place("m:nobody-0.12", "door", things=("starsP", "moonP")), *thing("m:nobody-0.12", "starsP", 0.0, 3.8), *thing("m:nobody-0.12", "moonP", 0.85, 3.6, 0.0, 0.7, 2.75), *thing("m:nobody-0.12", "dr", 0.0, 0.85, 0.0, 1.05),
        *place("m:god-0.75", "temple", things=("rays",)), *temple("m:god-0.75", 0.5), *up("m:god-0.75"), *thing("m:god-0.75", "rays", AX, IY - 0.2, 0.0, 1.0, 1.35, lit=0.2), ("m:god-0.2", "glowA", dict(lit=1.6), 0.8), ("m:god-0.2", "rays", dict(lit=1.2), 0.8),
        # give the box back
        *place("m:after-0.12", "road", "m1", "m2", "m3", things=("oxA", "cartA", "arkM")), *thing("m:after-0.12", "pa", -1.3, 2.4, 0.0, 1.0), *thing("m:after-0.12", "pb", 1.5, 2.6, 0.8, 1.1), *thing("m:after-0.12", "oxA", 1.30, 0.25, PI2, 0.95), *thing("m:after-0.12", "cartA", 0.0, 0.0, 0.0, 1.0, hold="oxA.robe"), ("m:after-0.12", "arkM", dict(vis=1.0, hold="oxA.robe", x=0.0, y=1.48, z=-0.31, s=0.88, rz=0.0), 0.04), *who("m:after-0.12", "m1", -0.70, 1.00, PI2 - 0.5, s=0.90, arms=(-1.2, 0.3)), *who("m:after-0.12", "m2", -0.92, -0.45, PI2 - 0.4, s=0.88, armL=(-2.0, 0.4)), *who("m:after-0.12", "m3", -1.25, 0.45, PI2 - 0.3, s=0.88), ("m:after+0.2", "oxA", dict(x=2.55), 4.2), *[(f"m:after+{0.4 + 0.3 * i:.1f}", "m2", dict(armL=(-2.6 if i % 2 else -1.9, 0.4)), 0.28) for i in range(12)], ("m:box+0.2", "m1", dict(armL=(-2.4, 0.4), joy=1.0), 0.3),
        # what do you keep picking up?
        *place("b9-0.10", "temple", "pip", things=("ha", "hb")), *temple("b9-0.10", 0.2), ("b9-0.10", "ark", dict(vis=0.0), 0.04), ("b9-0.10", "glowA", dict(vis=0.0), 0.04), ("b9-0.10", "arkM", dict(hold=None, vis=0.0, z=0.0), 0.04), ("b9-0.10", "hd", dict(vis=1.0, x=0.40, y=-0.42, z=0.18, s=1.05, rx=0.0, ry=-0.35, rz=-0.3), 0.04), ("b9-0.10", "ha", dict(vis=0.0), 0.04), ("b9-0.10", "hb", dict(vis=0.0), 0.04), *pip("b9-0.10", -0.28, -0.42, PI2 - 0.35, s=0.72, head=(0.2, 0, 0)), ("b9+1.2", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45),
    ],
    shots=[
        ("m:won-0.12", (0.0, 0.2, 0.86), -90, 9, 4.8, 45, 0.10),
        ("m:took-0.12", (0.0, 0.2, 0.90), -90, 5, 4.4, 45, 0.05),
        ("m:put-0.12", (0.0, 0.0, 0.98), -90, 5, 5.9, 45, 0.05),
        ("m:big-0.12", (0.0, 0.5, 0.98), -90, 5, 4.6, 45, 0.05),
        ("m:lookw-0.12", (-0.25, 0.6, 1.08), -90, -2, 3.8, 45, 0.08),
        ("m:closed-0.12", (0.0, 0.2, 0.98), -90, 5, 4.8, 45, 0.05),
        ("m:morn-0.12", (0.0, 0.2, 0.92), -90, 4, 4.4, 45, 0.06),
        ("m:floor-0.12", (0.0, 0.2, 0.98), -90, 7, 5.0, 45, 0.05),
        ("m:oops-0.12", (0.0, 0.3, 0.72), -90, 16, 4.6, 45, 0.10),
        ("m:think-0.12", (0.0, 0.2, 0.96), -90, 7, 5.0, 45, 0.06),
        ("m:next-0.12", (-0.55, 0.4, 1.02), -90, 3, 4.0, 45, 0.08),
        ("m:head-0.12", (0.0, 0.2, 0.90), -90, 8, 4.9, 45, 0.05),
        ("m:nobody-0.12", (0.05, 0.0, 0.52), -90, 14, 3.9, 45, 0.06),
        ("m:god-0.75", (0.0, 0.5, 0.92), -90, 4, 4.2, 45, 0.05),
        ("m:after-0.12", (0.05, 0.6, 0.98), -90, 6, 4.8, 45, 0.14),
        ("b9-0.10", (0.05, 0.1, 0.94), -90, 5, 5.6, 45, 0.05),
        (None, (0.04, 0.0, 0.58), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("0.95", "boing.wav", 0.05), ("m:won-0.05", "crowd_walk.wav", 0.09), ("m:put+0.85", "stomp.wav", 0.08), ("m:closed+0.1", "iron_gate.wav", 0.07), ("m:morn+0.9", "boing.wav", 0.06), ("m:back+0.6", "stomp.wav", 0.09), ("m:head+0.30", "stomp.wav", 0.09), ("m:hands+0.1", "clonk.wav", 0.08), ("m:hands+0.4", "clonk.wav", 0.08), ("m:god-0.2", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

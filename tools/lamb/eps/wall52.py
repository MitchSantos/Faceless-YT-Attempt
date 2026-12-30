"""Little Lamb Stories EP74: Nehemiah's wall (Nehemiah 1-6). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(site=("mend",), palace=("hall", "throne"), out=())
WHO = ("neh", "king", "n1", "n2", "n3", "gold", "perf", "dad", "g1", "g2", "g3", "b1w", "b2w", "e1", "e2", "e3", "pip")
THINGS = ("bgate", "fox", "crown", "cup", "scrollA", "trow", "trow2", "spr", "spr2", "spr3", "spr4", "spr5", "brA", "brB", "brC", "flask", "chain", "sunb", "stars", "gleam", "nl")
place = places(SETS, WHO, THINGS)
WY = 0.62


def machinery(st, t):
    c = st.state["mend"]
    if c["vis"] >= 0.5:
        st.P.mend_pose(st.A["mend"]["root"], c["look"], c["sad"])
    if st.state["crown"]["vis"] >= 0.5:
        st.A["crown"]["root"].matrix_world = st.A["king"]["head"].matrix_world @ stage.Matrix.Translation((0, 0.03, 0.262))


def wall(t, u, y=WY, **ch):
    return thing(t, "mend", 0.0, y, 0.0, 1.0, look=u, **{**dict(sad=1.0), **ch})


def court(t):
    return thing(t, "hall", 0.0, -0.55) + thing(t, "throne", 0.0, 0.88) + who(t, "king", 0.0, 0.93, 0.0, kneel=0.62, z=0.18, arms=(-0.95, 0.12)) + thing(t, "crown", 0.0, 0.0)


def neighbours(t, y=-0.45, x=0.0, **ch):
    return who(t, "n1", x - 0.66, y, 0.30, **ch) + who(t, "n2", x, y + 0.12, 0.0, **ch) + who(t, "n3", x + 0.66, y, -0.30, **ch)


def laugh(t, names=("n1", "n2", "n3"), k=6):
    return [q for i, n in enumerate(names) for q in [(f"{t}+{0.05 * i:.2f}", n, dict(joy=1.0, lean=0.14, head=(-0.25, 0, 0)), 0.2)] + hop(f"{t}+{0.06 * i:.2f}", n, k, 0.05, 0.13)]


def build(t, n, k=6, side="armR"):
    """Tapping a stone into place."""
    return [(f"{t}+{0.24 * i:.2f}", n, {side: (-1.95 if i % 2 == 0 else -1.45, 0.15)}, 0.22) for i in range(k)]


EP = dict(
    slug="wall52", title="THEY LAUGHED AT HIS WALL", ref="Nehemiah 4",
    verse=["\u201c\u2026for the people had", "a mind to work.\u201d"],
    verse_ref="NEHEMIAH 4:6 (KJV)",
    vo=dict(
        text=("They laughed at his wall. They said a fox could knock it down.\n"
              "Nehemiah served a king, far away from home. And one day the king asked him, \"Why do you look so sad?\"\n"
              "\"Because my city, Jerusalem, is broken. The walls are down. The gates are burned.\" And the king said, \"Then go. And build it.\"\n"
              "So he went. And everybody took a piece of the wall. Goldsmiths. Perfume makers! A dad, and his daughters.\n"
              "And the neighbors laughed. \"Look at that! If a fox jumps on it, it'll fall over!\"\n"
              "And when the laughing didn't work, they got ready to attack. So the builders worked with one hand... and held a spear in the other.\n"
              "And they didn't stop. From sunrise, until the stars came out.\n"
              "And in fifty-two days... it was done. And nobody was laughing.\n"
              "What are you working on, that people laugh at?"),
        beats=["They laughed at his", "Nehemiah served a king,", "\"Because my city, Jerusalem,", "So he went. And", "And the neighbors laughed.", "And when the laughing", "And they didn't stop.", "And in fifty-two days...", "What are you working"],
        marks={"fox": "a fox could", "one": "And one day", "sad": "Why do you", "walls": "The walls are down", "gates": "The gates are burned", "then": "And the king said", "go": "Then go", "build": "And build it", "every": "And everybody took", "smith": "Goldsmiths", "perf": "Perfume", "dad": "A dad", "look": "Look at that", "fox2": "If a fox", "fall": "it'll fall", "ready": "they got ready", "so": "So the builders", "spear": "and held a spear", "sunrise": "From sunrise", "stars": "until the stars", "done": "it was done", "nobody": "And nobody", "people": "that people"},
        hold=3.6),
    music=dict(sad="b1", resolve="b7"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("m:then-0.12", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("m:so-0.12", "story", 0.04), ("b6-0.10", "firstlight", 0.04), ("m:sunrise+0.6", "story", 0.7), ("m:sunrise+1.4", "dusk", 0.5), ("m:stars-0.1", "night", 0.5), ("b7-0.10", "firstlight", 0.04), ("m:nobody-0.12", "story", 0.04)],
    labels=[("b7+0.05", "m:done-0.10", "52 DAYS"), ("m:done+0.05", "m:nobody-0.25", "DONE!")],
    clip_ok=[(n, "*") for n in THINGS + ("mend", "hall", "throne")], touch=[("dad", "g1"), ("g1", "g2"), ("g2", "g3")],
    set=dict(road=False, hills=0, stones=5, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        neh=dict(preset="man4", robe=(0.26, 0.42, 0.52), hair=(0.26, 0.17, 0.11), sash=(0.88, 0.66, 0.30), brows=True, s=0.0), king=dict(preset="king", robe=(0.44, 0.26, 0.46), hair=(0.18, 0.12, 0.09), s=0.0),
        n1=dict(preset="man1", robe=(0.46, 0.26, 0.22), brows=True, s=0.0), n2=dict(preset="rich", brows=True, s=0.0), n3=dict(preset="man2", robe=(0.30, 0.34, 0.24), cloth=(0.82, 0.54, 0.34), brows=True, s=0.0),
        gold=dict(preset="man3", robe=(0.78, 0.58, 0.24), s=0.0), perf=dict(preset="woman3", robe=(0.62, 0.40, 0.58), cloth=(0.94, 0.84, 0.88), s=0.0), dad=dict(preset="man2", robe=(0.36, 0.50, 0.40), s=0.0), g1=dict(preset="girl", s=0.0), g2=dict(preset="girl", robe=(0.84, 0.60, 0.34), s=0.0), g3=dict(preset="girl", robe=(0.50, 0.62, 0.78), s=0.0),
        b1w=dict(preset="man4", robe=(0.58, 0.44, 0.28), brows=True, s=0.0), b2w=dict(preset="man1", robe=(0.36, 0.44, 0.54), s=0.0), e1=dict(preset="man4", robe=(0.34, 0.16, 0.16), brows=True, s=0.0), e2=dict(preset="man3", robe=(0.24, 0.20, 0.28), brows=True, s=0.0), e3=dict(preset="man4", robe=(0.38, 0.22, 0.14), brows=True, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        mend=dict(kind="citymend", vis=0.0), hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", vis=0.0), bgate=dict(kind="burntgate", vis=0.0), fox=dict(kind="fox", vis=0.0), crown=dict(kind="crown", vis=0.0), cup=dict(kind="goblet", vis=0.0), scrollA=dict(kind="scroll", vis=0.0),
        trow=dict(kind="trowel", vis=0.0), trow2=dict(kind="trowel", vis=0.0), spr=dict(kind="spear", vis=0.0), spr2=dict(kind="spear", vis=0.0), spr3=dict(kind="spear", vis=0.0), spr4=dict(kind="spear", vis=0.0), spr5=dict(kind="spear", vis=0.0), brA=dict(kind="brick", vis=0.0), brB=dict(kind="brick", vis=0.0), brC=dict(kind="brick", vis=0.0), flask=dict(kind="flask", vis=0.0), chain=dict(kind="neckchain", vis=0.0),
        sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.42)), stars=dict(kind="stars", vis=0.0), nl=dict(kind="glow", x=0.4, y=-1.6, z=2.2, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.8)),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=12.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # they laughed at his wall
        *place("0", "site", "n1", "n3", "neh", things=("trow",)), *wall("0", 0.42), *who("0", "neh", 0.0, 0.16, PI - 0.15, armR=(-1.6, 0.15)), *held("0", "trow", "neh.R", 0.0, -0.03, 0.0, 1.0), *who("0", "n1", -0.72, -0.55, 0.75, arms=(-1.4, 0.35)), *who("0", "n3", 0.72, -0.55, -0.75, arms=(-1.4, 0.35)), *laugh("0.05", ("n1", "n3"), 8), ("1.2", "neh", dict(head=(0, 0, 0.7)), 0.4),
        ("m:fox-0.15", "n1", dict(face=PI2 + 0.35, armL=(-1.7, 0.10), lean=0.0), 0.3), *thing("m:fox-0.15", "fox", 0.05, -0.55, 0.0, 0.2, 0.0), ("m:fox-0.10", "fox", dict(s=1.15), 0.16), *hop("m:fox+0.15", "fox", 5, 0.10, 0.13), ("m:fox+0.3", "neh", dict(face=0.15, head=(0.25, 0, 0)), 0.4),
        # he served a king
        *place("b1-0.10", "palace", "king", "neh", things=("crown", "cup")), *court("b1-0.10"), *who("b1-0.10", "neh", -0.86, -0.35, PI2 + 0.45, armL=(-1.35, 0.05), sad=0.3), *held("b1-0.10", "cup", "neh.L", 0.0, -0.03, 0.03, 1.1), ("b1+0.6", "neh", dict(x=-0.62, y=-0.10), 1.3),
        *place("m:one-0.12", "palace", "king", "neh", things=("crown", "cup")), *court("m:one-0.12"), *who("m:one-0.12", "neh", -0.40, -0.55, 0.35, armL=(-1.2, 0.05), sad=1.0, head=(0.25, 0, 0)), *held("m:one-0.12", "cup", "neh.L", 0.0, -0.03, 0.03, 1.1), ("m:one+0.8", "king", dict(head=(0.05, 0, -0.35), armR=(-1.3, 0.3)), 0.4), ("m:sad-0.1", "king", dict(lean=-0.10, head=(0.1, 0.18, -0.35)), 0.35), ("m:sad+0.6", "neh", dict(head=(0.30, 0, 0)), 0.4),
        # Jerusalem is broken
        *place("b2-0.10", "site", "dad", "g1", things=("nl",)), *wall("b2-0.10", 0.0, 0.10), *who("b2-0.10", "dad", -0.30, -0.75, PI - 0.3, head=(0.25, 0, 0)), *who("b2-0.10", "g1", 0.16, -0.72, PI + 0.3, s=0.72, head=(0.1, 0, 0)), ("b2+1.6", "g1", dict(face=PI2 + 0.9, head=(-0.25, 0, 0.5)), 0.5), ("b2+2.4", "dad", dict(head=(0.35, 0, -0.5), armL=(-0.7, 0.2)), 0.5), *shake("b2+3.2", "dad", 5, 0.2, 0.2), ("b2-0.10", "nl", dict(vis=1.0, lit=0.4), 0.04), *place("m:gates-0.12", "out", things=("bgate", "nl")), ("m:gates-0.12", "nl", dict(vis=1.0, lit=0.4), 0.04), *thing("m:gates-0.12", "bgate", 0.0, 0.10, 0.0, 1.15),
        # then go, and build it
        *place("m:then-0.12", "palace", "king", "neh", things=("crown", "scrollA")), *court("m:then-0.12"), *held("m:then-0.12", "scrollA", "king.L", 0.0, -0.03, 0.0, 0.9), *who("m:then-0.12", "neh", 0.52, -0.05, PI - 0.55), ("m:go-0.1", "king", dict(armL=(-1.55, 0.15)), 0.3), ("m:go+0.35", "neh", dict(armR=(-1.6, 0.0)), 0.3), ("m:build-0.1", "scrollA", dict(hold="neh.R"), 0.04), ("m:build-0.05", "king", dict(armL=(-0.95, 0.12), joy=0.7), 0.4), ("m:build+0.1", "neh", dict(face=0.10, joy=1.0, armR=(-2.3, 0.35)), 0.4),
        # everybody took a piece of the wall
        *place("b3-0.10", "site", "neh", things=("scrollA",)), *wall("b3-0.10", 0.0), *who("b3-0.10", "neh", -1.6, -0.40, PI2 - 0.3, armL=(-1.2, 0.05)), *held("b3-0.10", "scrollA", "neh.L", 0.0, -0.03, 0.0, 0.9), ("b3-0.05", "neh", dict(x=-0.10), 1.6), ("b3+1.6", "neh", dict(face=PI - 0.6), 0.3),
        *place("m:every-0.12", "site", "neh", "b1w", "b2w", "gold", things=("trow", "trow2", "brA")), *wall("m:every-0.12", 0.04, sad=0.0), ("m:every-0.05", "mend", dict(look=0.30), 2.6), ("m:every+2.58", "mend", dict(sad=1.0), 0.25), *who("m:every-0.12", "neh", -0.82, 0.16, PI + 0.1), *who("m:every-0.12", "b1w", -0.22, 0.16, PI - 0.1), *who("m:every-0.12", "b2w", 0.40, 0.16, PI + 0.1), *who("m:every-0.12", "gold", 0.92, 0.16, PI - 0.1), *held("m:every-0.12", "trow", "neh.R", 0.0, -0.03, 0.0, 0.9), *held("m:every-0.12", "trow2", "b2w.R", 0.0, -0.03, 0.0, 0.9), *build("m:every+0.0", "neh", 10), *build("m:every+0.1", "b2w", 10), *build("m:every+0.05", "b1w", 10, "armL"), *build("m:every+0.15", "gold", 10, "armL"),
        *place("m:smith-0.12", "site", "gold", things=("brA", "chain")), *wall("m:smith-0.12", 0.36), *who("m:smith-0.12", "gold", 0.0, -0.10, 0.0, arms=(-1.45, -0.18), joy=0.7), *thing("m:smith-0.12", "brA", 0.0, -0.50, 0.0, 1.5, 0.80), *held("m:smith-0.12", "chain", "gold.robe", 0.0, -0.18, 0.72, 0.75), *hop("m:smith+0.1", "gold", 2, 0.05, 0.13), *hop("m:smith+0.1", "brA", 2, 0.05, 0.13, 0.80),
        *place("m:perf-0.12", "site", "perf", things=("brB", "flask", "gleam")), *wall("m:perf-0.12", 0.40), *who("m:perf-0.12", "perf", 0.0, -0.10, 0.10, armR=(-1.5, 0.15), armL=(-2.3, 0.30), joy=0.8), *held("m:perf-0.12", "flask", "perf.L", 0.0, -0.03, 0.05, 1.3), *held("m:perf-0.12", "brB", "perf.R", 0.0, -0.10, 0.03, 1.2), *thing("m:perf-0.12", "gleam", 0.35, -0.2, 0.0, 0.5, 1.45, lit=0.3), *hop("m:perf+0.1", "perf", 2, 0.05, 0.13),
        *place("m:dad-0.12", "site", "dad", "g1", "g2", "g3", things=("brA", "brB", "brC")), *wall("m:dad-0.12", 0.44), *who("m:dad-0.12", "dad", -0.70, -0.10, 0.45, arms=(-1.3, 0.05)), *who("m:dad-0.12", "g1", -0.14, -0.42, 0.10, s=0.76, arms=(-2.6, 0.12), joy=0.9), *who("m:dad-0.12", "g2", 0.42, -0.42, 0.0, s=0.68, arms=(-2.6, 0.12), joy=0.9), *who("m:dad-0.12", "g3", 0.90, -0.40, -0.10, s=0.58, arms=(-2.6, 0.12), joy=0.9), *thing("m:dad-0.12", "brC", -0.14, -0.572, 0.0, 1.48, 0.807), *hop("m:dad+0.40", "brC", 4, 0.05, 0.13, 0.807), *thing("m:dad-0.12", "brA", 0.42, -0.556, 0.0, 1.34, 0.738), *hop("m:dad+0.45", "brA", 4, 0.05, 0.13, 0.738), *thing("m:dad-0.12", "brB", 0.9, -0.516, 0.0, 1.16, 0.657), *hop("m:dad+0.50", "brB", 4, 0.05, 0.13, 0.657), *[q for i, n in enumerate(("g1", "g2", "g3")) for q in hop(f"m:dad+{0.4 + 0.05 * i:.2f}", n, 4, 0.05, 0.13)], *nod("m:dad+0.6", "dad", 4),
        # and the neighbours laughed
        *place("b4-0.10", "site", "n1", "n2", "n3"), *wall("b4-0.10", 0.46), *neighbours("b4-0.10"), *laugh("b4+0.1", k=7), ("m:look-0.1", "n2", dict(armR=(-2.0, 0.65), lean=0.0), 0.25), ("m:look+0.0", "n1", dict(head=(-0.05, 0, -0.9)), 0.3), ("m:look+0.0", "n3", dict(head=(-0.05, 0, 0.9)), 0.3),
        *place("m:fox2-0.12", "site", "n1", "n3", things=("fox",)), *wall("m:fox2-0.12", 0.46), *who("m:fox2-0.12", "n1", -0.78, -0.50, 0.55, joy=1.0), *who("m:fox2-0.12", "n3", 0.78, -0.50, -0.55, joy=1.0), *thing("m:fox2-0.12", "fox", 0.02, -0.30, 0.0, 1.1), ("m:fox2+0.35", "fox", dict(z=1.15, y=0.25), 0.28), ("m:fox2+0.63", "fox", dict(z=0.80, y=WY), 0.22), ("m:fall-0.05", "n1", dict(kneel=0.55, lean=0.16, arms=(-0.75, -0.30), head=(-0.35, 0, 0)), 0.3), ("m:fall+0.10", "n3", dict(kneel=0.55, lean=0.16, arms=(-0.75, -0.30), head=(-0.35, 0, 0)), 0.3), *shake("m:fall+0.45", "n1", 8, 0.10, 0.11), *shake("m:fall+0.5", "n3", 8, 0.10, 0.11), ("m:fall+0.7", "fox", dict(rz=0.4), 0.2), ("m:fall+1.0", "fox", dict(rz=-0.4), 0.2),
        # ready to attack
        *place("b5-0.10", "out", "e1", "e2", "e3", things=("spr3", "spr4", "spr5", "nl")), ("b5-0.10", "nl", dict(vis=1.0, lit=0.5), 0.04), *[k for i, (n, p) in enumerate((("e1", "spr3"), ("e2", "spr4"), ("e3", "spr5"))) for k in who("b5-0.10", n, (-0.70, 0.0, 0.70)[i], (0.75, 0.95, 0.75)[i], 0.0, armR=(-1.05, 0.12)) + held("b5-0.10", p, f"{n}.R", 0.0, -0.03, 0.0, 0.95) + [("b5-0.05", n, dict(y=(0.75, 0.95, 0.75)[i] - 1.0), 4.0)] + [(f"b5+{0.05 * i + 0.28 * j:.2f}", n, dict(z=0.05 if j % 2 == 0 else 0.0), 0.26) for j in range(14)]],
        *place("m:so-0.12", "site", "b1w", "neh", things=("trow", "trow2", "spr", "spr2")), *wall("m:so-0.12", 0.50, sad=0.0), ("m:so+0.0", "mend", dict(look=0.62), 4.2), ("m:so+4.22", "mend", dict(sad=1.0), 0.25), *who("m:so-0.12", "b1w", -0.44, -0.10, PI - 0.42, armR=(-0.55, 0.62)), *who("m:so-0.12", "neh", 0.46, -0.10, PI + 0.42, armL=(-0.55, 0.62)), *held("m:so-0.12", "trow", "b1w.L", 0.0, -0.03, 0.0, 1.0), *held("m:so-0.12", "trow2", "neh.R", 0.0, -0.03, 0.0, 1.0), *held("m:so-0.12", "spr", "b1w.R", 0.0, -0.03, 0.24, 0.85), *held("m:so-0.12", "spr2", "neh.L", 0.0, -0.03, 0.24, 0.85), *build("m:so+0.0", "b1w", 18, "armL"), *build("m:so+0.1", "neh", 18), *[k for d in (-0.05, 0.75) for k in (("m:spear%+.2f" % d, "b1w", dict(armR=(-1.25, 0.72)), 0.22), ("m:spear%+.2f" % (d + 0.24), "b1w", dict(armR=(-0.55, 0.62)), 0.14), ("m:spear%+.2f" % (d + 0.08), "neh", dict(armL=(-1.25, 0.72)), 0.22), ("m:spear%+.2f" % (d + 0.32), "neh", dict(armL=(-0.55, 0.62)), 0.14))],
        # from sunrise until the stars came out
        *place("b6-0.10", "site", "neh", "b1w", "b2w", "gold", "perf", things=("sunb", "trow", "trow2", "nl")), *wall("b6-0.10", 0.62, sad=0.0), ("b6+0.0", "mend", dict(look=0.92), 5.2), ("b6+5.22", "mend", dict(sad=1.0), 0.25), *[k for i, n in enumerate(("neh", "b1w", "perf", "b2w", "gold")) for k in who("b6-0.10", n, -1.05 + 0.525 * i, 0.12 - 0.05 * (i % 2), PI + (0.12 if i % 2 else -0.12), s=0.84) + build(f"b6+{0.07 * i:.2f}", n, 22, "armR")], *held("b6-0.10", "trow", "neh.R", 0.0, -0.03, 0.0, 0.9), *held("b6-0.10", "trow2", "b2w.R", 0.0, -0.03, 0.0, 0.9), *thing("b6-0.10", "sunb", -1.35, 3.6, 0.0, 1.0, 1.4), ("b6+0.1", "sunb", dict(x=0.0, z=3.3), 2.2), ("b6+2.3", "sunb", dict(x=1.35, z=1.2), 2.0), ("m:stars-0.15", "sunb", dict(vis=0.0), 0.04), ("m:stars-0.1", "stars", dict(vis=1.0, x=0.0, y=3.5, z=0.0, s=1.0, sz=1.0), 0.04), ("m:stars-0.1", "nl", dict(vis=1.0, lit=1.0), 0.4),
        # and in fifty-two days, it was done
        *place("b7-0.10", "site", "neh", "gold", "perf", "g1", things=("gleam", "trow")), *wall("b7-0.10", 0.90, sad=0.0), ("b7+0.2", "mend", dict(look=1.0), 2.6), *who("b7-0.10", "neh", 0.0, -0.20, 0.0, armR=(-0.8, 0.3)), *held("b7-0.10", "trow", "neh.R", 0.0, -0.03, 0.0, 1.0), *who("b7-0.10", "gold", -0.70, -0.05, 0.25), *who("b7-0.10", "perf", 0.70, -0.05, -0.25), *who("b7-0.10", "g1", 0.36, -0.62, -0.10, s=0.70), *thing("b7-0.10", "gleam", 0.0, 0.2, 0.0, 1.3, 1.9, lit=0.1), *[k for i, n in enumerate(("neh", "gold", "perf", "g1")) for k in [(f"m:done-0.05", n, dict(arms=(-2.6, 0.45), joy=1.0), 0.22)] + hop(f"m:done+{0.05 * i:.2f}", n, 5, 0.10, 0.13)], ("m:done+0.0", "gleam", dict(lit=0.8), 0.3),
        *place("m:nobody-0.12", "site", "n1", "n2", "n3", things=("fox",)), *wall("m:nobody-0.12", 1.0), *neighbours("m:nobody-0.12", -0.35, sad=0.8), *thing("m:nobody-0.12", "fox", -0.26, WY, 0.0, 1.1, 1.36), ("m:nobody+0.3", "n2", dict(head=(-0.35, 0, 0), face=PI), 0.5), ("m:nobody+0.5", "n1", dict(head=(-0.30, 0, 0), face=PI - 0.4), 0.5), ("m:nobody+0.6", "n3", dict(head=(-0.30, 0, 0), face=PI + 0.4), 0.5), *hop("m:nobody+1.1", "fox", 4, 0.12, 0.13, 1.36),
        # what are you working on?
        *place("b8-0.10", "site", "pip", things=("fox", "brA")), *wall("b8-0.10", 1.0), *thing("b8-0.10", "fox", 0.50, -0.10, -0.5, 1.1), *thing("b8-0.10", "brA", -0.62, -0.30, 0.3, 1.3), *pip("b8-0.10", -0.10, -0.40, PI2 - 0.4, s=0.72), ("m:people-0.4", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:people+0.7", "pip", 2, 0.06, 0.13), *hop("m:people+0.9", "fox", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.76), -90, 7, 4.9, 45, 0.10),
        ("m:one-0.12", (-0.05, 0.2, 0.92), -90, 6, 5.0, 45, 0.10),
        ("b2-0.10", (-0.10, 0.0, 0.92), -90, 4, 4.0, 45, 0.10),
        ("m:gates-0.12", (0.0, 0.0, 0.62), -90, 8, 4.8, 45, 0.16),
        ("m:then-0.12", (0.0, 0.0, 0.72), -90, 6, 3.9, 45, 0.08),
        ("b3-0.10", (0.10, 0.2, 0.92), -90, 6, 4.8, 45, 0.08),
        ("m:every-0.12", (0.0, 0.1, 0.70), -90, 7, 5.2, 45, 0.05),
        ("m:smith-0.12", (0.05, 0.2, 0.76), -90, 6, 5.2, 45, 0.08),
        ("m:perf-0.12", (0.0, -0.1, 0.92), -90, 4, 3.4, 45, 0.05),
        ("m:dad-0.12", (0.05, -0.1, 0.94), -90, 4, 3.4, 45, 0.05),
        ("b4-0.10", (0.05, -0.1, 0.76), -90, 6, 5.0, 45, 0.06),
        ("m:fox2-0.12", (0.0, 0.0, 0.84), -90, 6, 4.8, 45, 0.08),
        ("b5-0.10", (0.0, 0.0, 0.70), -90, 6, 5.2, 45, 0.06),
        ("m:so-0.12", (0.0, 0.1, 0.96), -90, 4, 5.0, 45, 0.06),
        ("b6-0.10", (0.0, 0.0, 0.90), -90, 5, 4.5, 45, 0.10),
        ("b7-0.10", (0.0, 0.3, 1.10), -90, 6, 5.8, 45, 0.10),
        ("m:nobody-0.12", (0.0, 0.0, 0.94), -90, 5, 5.2, 45, 0.10),
        ("b8-0.10", (0.0, 0.0, 1.05), -90, 3, 5.0, 45, 0.08),
        (None, (0.05, -0.1, 0.56), -90, 7, 4.0, 45, 0.08),
    ],
    sfx=[("0.1", "crowd_shout.wav", 0.06), ("m:fox-0.1", "boing.wav", 0.08), ("m:gates+0.0", "fire_roar.wav", 0.04), ("m:every+0.1", "clonk.wav", 0.07), ("m:every+0.6", "clink.wav", 0.06), ("m:every+1.1", "clonk.wav", 0.07), ("m:every+1.6", "clink.wav", 0.06), ("m:perf+0.1", "sparkle.wav", 0.07), ("b4+0.1", "crowd_shout.wav", 0.07), ("m:fox2+0.38", "boing.wav", 0.09), ("m:fall+0.05", "slide-down.wav", 0.06), ("b5+0.1", "crowd_walk.wav", 0.09), ("m:spear-0.05", "clink.wav", 0.10), ("m:sunrise+0.0", "clonk.wav", 0.05), ("m:sunrise+0.9", "clonk.wav", 0.05), ("m:done-0.05", "crowd_shout.wav", 0.10), ("m:done+0.05", "sparkle.wav", 0.10), ("m:nobody+1.1", "boing.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

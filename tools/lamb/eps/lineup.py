"""Little Lamb Stories EP122: seven sons in a row, and the one nobody called (1 Samuel 16). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(yard=("hA", "hB"), field=("rk", "ol"), out=())
SONS = ("b1", "b2", "b3", "b4", "b5", "b6", "b7")
WHO = ("sam", "jes", "dav", "pip") + SONS
FLOCK = ("s1", "s2", "s3", "s4")
THINGS = ("horn1", "oil", "beamL", "heartA", "flk", "stf", "drop") + FLOCK
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    c = st.state["flk"]
    if c["vis"] > 0.5:
        st.P.flock_pose(st.A["flk"]["root"], t, c["look"])


def yard(t):
    return thing(t, "hA", -1.25, 2.3, 0.22, 1.45) + thing(t, "hB", 1.30, 2.6, -0.25, 1.35)


def field(t):
    return thing(t, "rk", -1.30, 1.6, 0.0, 0.9) + thing(t, "ol", 1.35, 2.0, 0.0, 1.1)


def row(t, gone=0, sad=0.0):
    """Seven brothers, a little staggered. The first `gone` of them already know that it isn't them."""
    k = []
    for i, n in enumerate(SONS):
        k += who(t, n, -1.08 + 0.36 * i, 0.30 + (0.46 if i % 2 else 0.0), 0.0, s=(0.98, 0.90, 0.86, 0.84, 0.82, 0.80, 0.78)[i], sad=0.9 if i < gone else sad)
    return k


def sam(t, x, y, face, **ch):
    return who(t, "sam", x, y, face, **ch) + held(t, "horn1", "sam.R", 0.0, -0.02, -0.02, 1.25)


EP = dict(
    slug="lineup", title="THE ONE NOBODY CALLED", ref="1 Samuel 16",
    verse=["\u201cFor man looketh on the outward", "appearance, but the LORD", "looketh on the heart.\u201d"],
    verse_ref="1 SAMUEL 16:7 (KJV)",
    vo=dict(
        text=("He was sent to pick the next king. And he almost picked the wrong one.\n"
              "Samuel went to Jesse's house, with a horn full of oil. Because God had told him, \"One of his sons will be the king.\"\n"
              "So Jesse lined them up. And the first one was tall. And strong. And Samuel thought, \"That's him!\"\n"
              "But God said, \"No. Don't look at how tall he is. People look at the outside. I look at the heart.\"\n"
              "So here comes the next one. No. And the next one. No.\n"
              "Seven sons. And seven times... no.\n"
              "And Samuel looked around. \"Is that everybody?\" \"Well,\" said Jesse, \"there's the little one. But he's out with the sheep.\"\n"
              "They hadn't even called him! And Samuel said, \"Go and get him. Nobody sits down until he's here.\"\n"
              "And David came in from the field. And God said, \"That's the one.\"\n"
              "Who's the one that everybody forgot to call?"),
        beats=["He was sent to", "Samuel went to Jesse's", "So Jesse lined them", "But God said, \"No.", "So here comes the", "Seven sons. And seven", "And Samuel looked around.", "They hadn't even called", "And David came in", "Who's the one that"],
        marks={"wrong": "And he almost picked", "because": "Because God", "king": "will be the king", "tall": "And the first one", "strong": "And strong", "him": "\"That's him", "no": "\"No.", "outside": "People look", "heart": "I look at", "n2": "No. And the next", "next2": "And the next one", "n3": "No.", "seven": "Seven sons", "times": "And seven times", "nono": "no.", "every": "\"Is that everybody", "well": "\"Well,", "little": "\"there's the little", "sheep": "But he's out", "hadnt": "They hadn't", "get": "\"Go and get", "nobody": "Nobody sits", "came": "And David came", "one": "\"That's the one", "who": "Who's the one", "forgot": "forgot to"},
        hold=3.6),
    music=dict(sad="m:hadnt", resolve="b8"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:nono-0.05", "b6-0.25", "7 x NO")],
    clip_ok=[(n, "*") for n in THINGS + ("hA", "hB", "rk", "ol")],
    touch=[(a, b) for i, a in enumerate(SONS) for b in SONS[i + 1:]] + [("sam", "jes"), ("sam", "dav")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        sam=dict(preset="elder", s=0.0), jes=dict(preset="man1", robe=(0.52, 0.40, 0.26), beard_col=(0.62, 0.58, 0.52), s=0.0), dav=dict(preset="boy", robe=(0.22, 0.44, 0.56), hair=(0.44, 0.20, 0.09), skin=(0.70, 0.46, 0.30), s=0.0),
        b1=dict(preset="man4", h=1.02, robe=(0.42, 0.24, 0.20), sash="gold", brows=True, s=0.0), b2=dict(preset="man3", robe=(0.34, 0.44, 0.52), brows=True, s=0.0), b3=dict(preset="man4", robe=(0.50, 0.50, 0.32), beard=False, brows=True, s=0.0), b4=dict(preset="man2", robe=(0.62, 0.42, 0.26), brows=True, s=0.0),
        b5=dict(preset="man4", robe=(0.36, 0.40, 0.30), hair=(0.34, 0.20, 0.10), beard=False, brows=True, s=0.0), b6=dict(preset="man1", robe=(0.56, 0.32, 0.36), beard=False, brows=True, s=0.0), b7=dict(preset="man4", robe=(0.44, 0.50, 0.58), hair=(0.12, 0.08, 0.05), beard=False, brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), rk=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0),
        horn1=dict(kind="horn", vis=0.0), oil=dict(kind="oilthread", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.50, r1=0.22, power=46.0, a=0.10)), heartA=dict(kind="heart", vis=0.0), stf=dict(kind="staff", vis=0.0), drop=dict(kind="oildrop", vis=0.0),
        flk=dict(kind="sheepflock", vis=0.0, args=dict(spots=((-0.72, 0.65, 0.4), (0.70, 0.75, -0.35), (0.0, 1.15, 0.1), (-1.15, 1.30, 0.3), (1.10, 1.45, -0.2)), s=0.60)), s1=dict(kind="sheep", vis=0.0), s2=dict(kind="sheep", vis=0.0), s3=dict(kind="sheep", vis=0.0), s4=dict(kind="sheep", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he almost picked the wrong one
        *place("0", "yard", "sam", *SONS, things=("horn1",)), *yard("0"), *row("0"), *sam("0", -0.62, -0.70, PI - 0.5), ("0.5", "sam", dict(x=0.10, face=PI + 0.1), 1.6), ("m:wrong+0.1", "sam", dict(x=-0.62, face=PI - 0.45, armL=(-1.75, 0.0)), 0.9), *hop("m:wrong+0.6", "b1", 2, 0.06, 0.13),
        # a horn full of oil
        *place("b1-0.10", "yard", "sam", things=("horn1",)), *yard("b1-0.10"), *sam("b1-0.10", -0.75, -0.10, PI2 - 0.45), ("b1-0.05", "sam", dict(x=0.05), 2.0), ("b1+2.0", "sam", dict(face=0.0, armR=(-1.55, -0.10)), 0.4), ("b1+2.9", "sam", dict(armL=(-1.30, -0.30)), 0.3),
        *place("m:because-0.12", "yard", "sam", things=("horn1", "beamL")), *yard("m:because-0.12"), *sam("m:because-0.12", -0.18, 0.0, 0.35, head=(-0.25, 0, 0.1)), *thing("m:because-0.12", "beamL", 0.55, 0.40, 0.0, 1.0), ("m:king-0.1", "sam", dict(arms=(-1.1, 0.7), head=(-0.30, 0, 0)), 0.35),
        # they stood in a line, and the first one was tall
        *place("b2-0.10", "yard", "jes", *SONS), *yard("b2-0.10"), *row("b2-0.10"), *who("b2-0.10", "jes", -1.10, -0.70, PI2 - 0.2, armL=(-1.4, 0.3)), ("b2+0.1", "jes", dict(x=0.95, face=PI2 - 0.5), 1.5), *[(f"b2+{0.15 + 0.19 * i:.2f}", n, dict(z=0.10), 0.12) for i, n in enumerate(SONS)], *[(f"b2+{0.28 + 0.19 * i:.2f}", n, dict(z=0.0), 0.12) for i, n in enumerate(SONS)],
        *place("m:tall-0.12", "yard", "sam", "b1", things=("horn1",)), *yard("m:tall-0.12"), *who("m:tall-0.12", "b1", 0.30, 0.30, -0.30, s=1.18, proud=1.0, arms="hips"), *sam("m:tall-0.12", -0.45, -0.15, PI2 + 0.35, head=(-0.32, 0, 0)), ("m:strong-0.05", "b1", dict(arms=(-1.45, 1.15)), 0.25), ("m:strong+0.3", "b1", dict(arms=(-2.35, 1.05)), 0.3), ("m:him-0.05", "sam", dict(armL=(-1.9, 0.1), face=0.25, joy=0.8, head=(0, 0, 0)), 0.3),
        # God looks at something else
        *place("b3-0.10", "yard", "sam", things=("horn1", "beamL")), *yard("b3-0.10"), *sam("b3-0.10", -0.18, 0.0, 0.35, armL=(-1.6, 0.0), head=(-0.20, 0, 0.1)), *thing("b3-0.10", "beamL", 0.55, 0.40, 0.0, 1.0), ("m:no+0.0", "sam", dict(armL="down", sad=0.5), 0.35),
        *place("m:outside-0.12", "yard", "b1"), *yard("m:outside-0.12"), *who("m:outside-0.12", "b1", 0.0, 0.15, 0.0, s=1.10, proud=1.0, arms="hips"), ("m:outside+0.4", "b1", dict(arms=(-2.35, 1.05)), 0.3),
        *place("m:heart-0.12", "yard", "b1", things=("heartA",)), *yard("m:heart-0.12"), *who("m:heart-0.12", "b1", 0.0, 0.15, 0.0, s=1.10, arms=(0.1, 0.30)), *thing("m:heart-0.12", "heartA", 0.0, -0.22, 0.0, 0.05, 0.92), ("m:heart+0.1", "heartA", dict(s=1.15), 0.3), *[(f"m:heart+{0.5 + 0.36 * i:.2f}", "heartA", dict(s=1.35 if i % 2 == 0 else 1.10), 0.16) for i in range(4)],
        # the next one. No. And the next one. No.
        *place("b4-0.10", "yard", "sam", "b2", things=("horn1",)), *yard("b4-0.10"), *sam("b4-0.10", -0.55, -0.15, PI2 - 0.55), *who("b4-0.10", "b2", 1.6, 0.25, -PI2 + 0.3), ("b4-0.05", "b2", dict(x=0.32, face=-0.35), 1.0), *shake("m:n2-0.05", "sam", 4, 0.30, 0.12), ("m:n2+0.05", "b2", dict(sad=1.0), 0.2),
        *run("m:n2+0.60", "b2", 0.32, 0.25, 1.75, 0.45, 0.50, 0.08, 0.12), ("m:n2+0.60", "b2", dict(face=PI2 - 0.3), 0.15), *place("m:next2-0.12", "yard", "sam", "b3", things=("horn1",)), *yard("m:next2-0.12"), *sam("m:next2-0.12", -0.55, -0.15, PI2 - 0.55), *who("m:next2-0.12", "b3", 1.4, 0.25, -PI2 + 0.3), ("m:next2-0.07", "b3", dict(x=0.32, face=-0.35, arms=(-0.4, 0.9)), 0.8), *shake("m:n3-0.05", "sam", 4, 0.30, 0.12), ("m:n3+0.05", "b3", dict(sad=1.0, arms="down"), 0.2),
        # seven sons, and seven times no
        *place("b5-0.10", "yard", *SONS), *yard("b5-0.10"), *row("b5-0.10"), *[(f"m:times+{0.10 * i:.2f}", n, dict(sad=1.0, head=(0.28, 0, 0)), 0.16) for i, n in enumerate(SONS)],
        # is that everybody?
        *place("b6-0.10", "yard", "sam", "jes", things=("horn1",)), *yard("b6-0.10"), *sam("b6-0.10", -0.42, 0.0, 0.2), *who("b6-0.10", "jes", 0.42, 0.05, -0.25), ("b6+0.1", "sam", dict(head=(0, 0, -0.6)), 0.35), ("b6+0.6", "sam", dict(head=(0, 0, 0.6)), 0.4), ("m:every-0.05", "sam", dict(face=PI2 - 0.4, head=(0, 0, 0), arms=(-0.9, 0.7)), 0.3), ("m:well-0.05", "jes", dict(armL=(-2.35, -0.25), head=(0.10, 0.15, 0)), 0.35), ("m:little+0.1", "jes", dict(armL=(-0.55, 0.65), armR=(-0.1, 0.2)), 0.3),
        *place("m:sheep-0.12", "field", "dav", things=("flk", "stf")), *field("m:sheep-0.12"), *thing("m:sheep-0.12", "flk", 0.0, 0.0), *who("m:sheep-0.12", "dav", 0.0, -0.10, 0.0, joy=0.6, wave=1.0, armL=(-2.6, 0.35)), *held("m:sheep-0.12", "stf", "dav.R", 0.0, -0.02, 0.0, 0.62),
        # they hadn't even called him
        *place("b7-0.10", "yard", "sam", "jes", things=("horn1",)), *yard("b7-0.10"), *sam("b7-0.10", -0.42, 0.0, PI2 - 0.5, lean=0.10, arms=(-0.9, 0.6)), *who("b7-0.10", "jes", 0.42, 0.05, -0.35, sad=0.6, head=(0.20, 0, 0)), ("m:get-0.05", "sam", dict(armL=(-1.65, 0.45), lean=0.0), 0.3), ("m:get+0.3", "jes", dict(head=(0, 0, 0), sad=0.0), 0.3),
        *place("m:nobody-0.12", "yard", "jes", *SONS), *yard("m:nobody-0.12"), *row("m:nobody-0.12"), *who("m:nobody-0.12", "jes", 0.95, -0.70, -0.5), *[("m:nobody+0.0", n, dict(kneel=0.55), 0.35) for n in ("b2", "b5", "b7")], *[("m:nobody+0.75", n, dict(kneel=0.0), 0.15) for n in ("b2", "b5", "b7")],
        # that's the one
        *place("b8-0.10", "yard", "dav", things=("s1", "s2", "stf")), *yard("b8-0.10"), *who("b8-0.10", "dav", 0.10, 1.9, 0.0, joy=0.6), *held("b8-0.10", "stf", "dav.R", 0.0, -0.02, 0.0, 0.62), *thing("b8-0.10", "s1", -0.55, 1.15, 0.15, 0.55), *thing("b8-0.10", "s2", 0.68, 1.30, -0.15, 0.55), ("b8-0.05", "dav", dict(y=0.0), 1.9), ("b8-0.05", "s1", dict(y=0.35), 1.9), ("b8-0.05", "s2", dict(y=0.55), 1.9),
        *place("m:one-0.75", "yard", "sam", "dav", things=("horn1", "beamL", "oil")), *yard("m:one-0.75"), *who("m:one-0.75", "dav", 0.18, -0.05, 0.0, s=1.0, kneel=0.35, head=(0.10, 0, 0)), *who("m:one-0.75", "sam", -0.42, 0.16, PI2 - 0.25, s=0.96, armR=(-1.6, 0.0)), *held("m:one-0.75", "horn1", "sam.L", 0.0, 0.0, 0.0, 1.0, rz=PI2, ry=PI, rx=0.95), ("m:one-0.62", "horn1", dict(rx=0.35), 0.36), ("m:one-0.75", "sam", dict(armL=(-2.6, 0.0), armR="down"), 0.04), *thing("m:one-0.75", "beamL", 0.18, 0.55, 0.0, 1.0), *thing("m:one-0.75", "oil", 0.150, -0.072, 0.0, 1.0, 1.018, sz=0.01, vis=0.0), ("m:one-0.27", "oil", dict(vis=1.0), 0.04), ("m:one-0.25", "oil", dict(sz=0.118), 0.16), ("m:one+1.15", "oil", dict(z=0.895, sz=0.01), 0.18), ("m:one+1.34", "oil", dict(vis=0.0), 0.04), ("m:one+0.2", "dav", dict(joy=1.0, eyes=1.0), 0.3), ("m:one+1.4", "dav", dict(eyes=0.0), 0.2),
        # who does everybody forget to call?
        *place("b9-0.10", "field", "dav", "pip", things=("flk",)), *field("b9-0.10"), *thing("b9-0.10", "flk", 0.0, 0.35), *who("b9-0.10", "dav", -0.40, 0.0, 0.15), *pip("b9-0.10", 0.38, -0.35, -0.15, s=0.62), ("m:forgot-0.1", "dav", dict(armR=(-2.6, 0.30), joy=0.8), 0.35), *nod("m:forgot+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.2, 1.02), -90, 6, 6.2, 45, 0.10),
        ("m:because-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.08),
        ("b2-0.10", (0.05, 0.1, 1.24), -90, 5, 5.4, 45, 0.05),
        ("m:tall-0.12", (0.0, 0.2, 1.00), -90, 6, 6.2, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 1.06), -90, 3, 4.1, 45, 0.06),
        ("m:outside-0.12", (0.05, 0.1, 1.24), -90, 5, 5.4, 45, 0.05),
        ("m:heart-0.12", (0.0, 0.0, 1.06), -90, 3, 3.8, 45, 0.06),
        ("b4-0.10", (0.0, 0.0, 1.00), -90, 3, 3.2, 45, 0.08),
        ("b5-0.10", (0.0, 0.0, 0.96), -90, 5, 4.2, 45, 0.05),
        ("b6-0.10", (0.0, 0.2, 1.00), -90, 6, 6.2, 45, 0.05),
        ("m:sheep-0.12", (0.0, 0.0, 0.94), -90, 5, 3.8, 45, 0.06),
        ("b7-0.10", (0.0, 0.2, 0.70), -90, 8, 4.6, 45, 0.06),
        ("m:nobody-0.12", (0.0, 0.0, 0.94), -90, 5, 3.9, 45, 0.06),
        ("b8-0.10", (0.0, 0.2, 1.00), -90, 6, 6.2, 45, 0.05),
        ("m:one-0.75", (0.0, 0.2, 0.78), -90, 7, 4.4, 45, 0.06),
        ("b9-0.10", (-0.05, 0.1, 0.96), -90, 5, 4.2, 45, 0.08),
        (None, (0.0, 0.0, 0.62), -90, 7, 4.1, 45, 0.06),
    ],
    sfx=[("m:strong+0.0", "boing.wav", 0.04), ("m:him+0.0", "ding.wav", 0.05), ("m:heart+0.1", "sparkle.wav", 0.05), ("m:n2+0.0", "slide-down.wav", 0.04), ("m:n3+0.0", "slide-down.wav", 0.04), ("m:one-0.1", "sparkle.wav", 0.07), ("m:one+0.0", "ding.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

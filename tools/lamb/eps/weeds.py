"""Little Lamb Stories EP116: weeds in the field, and he said leave them (Matthew 13:24-30). Family-friendly: a farmer who would rather wait."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(farm=("hA",), out=(), shed=("barnA",))
WHO = ("far", "h1", "h2", "bad", "jesus", "pip")
THINGS = ("fldA", "fldB", "fldC", "whe", "wee", "weH", "shf", "shf2", "bagF", "bagB", "oli", "olj", *[f"sd{c}{i}" for c in "AB" for i in range(8)], "moonP", "starP", "crw", "soilA")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    P = st.P
    for n in ("fldA", "fldB", "fldC"):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.mixfield_pose(st.A[n]["root"], c["look"], t, 1.0)
    c = st.state["crw"]
    if c["vis"] > 0.5:
        P.guests_pose(st.A["crw"]["root"], t, 0.0)


def field(t, n="fldA", x=0.0, y=0.55, s=1.0, up=1.0):
    return thing(t, n, x, y, 0.0, s) + [(t, n, dict(look=up), 0.04)]


def farm(t):
    return thing(t, "hA", 1.10, 2.35, -0.25, 1.30)


def far(t, x, y, face, **ch):
    return who(t, "far", x, y, face, **ch)


def sow(t0, n, who_, hand, land, dt=0.42):
    """Handfuls of seed fly out of his hand, two at a time, and stay where they land. hand: where the hand is at the top of the swing."""
    q = []
    for i in range(len(land) // 2):
        q += [(f"{t0}+{dt * i:.2f}", who_, dict(armL=(-1.9, 0.7)), 0.16), (f"{t0}+{dt * i + 0.20:.2f}", who_, dict(armL=(-0.9, 0.1)), 0.18)]
        for j in (0, 1):
            x, y = land[2 * i + j]
            q += [(f"{t0}+{dt * i + 0.15:.2f}", f"{n}{2 * i + j}", dict(vis=1.0, x=hand[0], y=hand[1], z=hand[2], s=0.9), 0.01), (f"{t0}+{dt * i + 0.17 + 0.02 * j:.2f}", f"{n}{2 * i + j}", dict(x=x, y=y, z=0.050), 0.30)]
    return q


EP = dict(
    slug="weeds", title="HE LEFT THE WEEDS", ref="Matthew 13",
    verse=["\u201cLet both grow together", "until the harvest\u2026\u201d"],
    verse_ref="MATTHEW 13:30 (KJV)",
    vo=dict(
        text=("There were weeds all over his field. And the farmer said, \"Leave them.\"\n"
              "Jesus told this story. A man planted good seed. And that night, when everybody was asleep, somebody sneaked in. And he planted weeds.\n"
              "And nobody knew. Until they came up. \"Sir! Didn't you plant good seed? Where did all these weeds come from?\"\n"
              "\"An enemy did this.\" \"Should we pull them out? Right now?\" And he said, \"No.\"\n"
              "Look. One of these is wheat. And one is a weed. Which one would you pull out?\n"
              "\"If you pull out the weeds,\" he said, \"you'll pull out the wheat, too. Let them both grow, until the harvest.\"\n"
              "\"And then we'll sort them out. And my wheat goes in the barn.\"\n"
              "He'd rather wait with all those weeds... than lose one good plant.\n"
              "Is there somebody you gave up on, too soon?"),
        beats=["There were weeds all", "Jesus told this story.", "And nobody knew. Until", "\"An enemy did this.\"", "Look. One of these", "\"If you pull out", "\"And then we'll sort", "He'd rather wait with", "Is there somebody you"],
        marks={"said0": "And the farmer said", "man": "A man planted", "night": "And that night", "asleep": "when everybody was", "sneak": "somebody sneaked", "weeds": "And he planted weeds", "until": "Until they", "sir": "\"Sir!", "where": "Where did", "enemy": "\"An enemy", "pull": "\"Should we", "now": "Right now", "no": "\"No.", "look": "Look.", "one": "One of these", "other": "And one is a weed", "which": "Which one", "if": "\"If you pull", "too": "you'll pull out the wheat", "both": "Let them both", "harvest": "until the harvest", "sort": "\"And then we'll", "barn": "And my wheat", "wait": "He'd rather", "lose": "than lose", "gave": "Is there somebody", "soon": "too soon"},
        hold=3.6),
    music=dict(sad="m:night", resolve="b5"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:asleep-0.12", "night", 0.04), ("b2-0.10", "morning", 0.04), ("b3-0.10", "story", 0.04), ("b6-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:which+0.1", "b5-0.25", "WHICH ONE?")],
    clip_ok=[(n, "*") for n in THINGS + ("hA", "oli", "olj", "barnA")],
    touch=[("h1", "h2"), ("far", "h1"), ("far", "h2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        far=dict(preset="man4", robe=(0.60, 0.44, 0.24), hair=(0.30, 0.20, 0.12), beard=True, brows=True, sash=(0.34, 0.44, 0.26), s=0.0), h1=dict(preset="man4", robe=(0.36, 0.50, 0.56), hair=(0.14, 0.09, 0.06), beard=False, brows=True, s=0.0), h2=dict(preset="man1", robe=(0.56, 0.36, 0.30), brows=True, s=0.0),
        bad=dict(preset="man1", robe=(0.26, 0.24, 0.32), cloth=(0.22, 0.20, 0.28), brows=True, s=0.0), jesus=dict(preset="jesus", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hA=dict(kind="house", vis=0.0), oli=dict(kind="olive", vis=0.0), olj=dict(kind="olive", vis=0.0), barnA=dict(kind="barn", vis=0.0), moonP=dict(kind="moon", vis=0.0), starP=dict(kind="stars", vis=0.0),
        fldA=dict(kind="mixfield", vis=0.0), fldB=dict(kind="mixfield", vis=0.0, args=dict(rows=3, cols=9, w=2.5, d=0.7)), fldC=dict(kind="mixfield", vis=0.0, args=dict(ripe=1.0)),
        whe=dict(kind="grainplant", vis=0.0), wee=dict(kind="grainplant", vis=0.0, args=dict(weed=True)), weH=dict(kind="grainplant", vis=0.0, args=dict(weed=True)), shf=dict(kind="sheaf", vis=0.0), shf2=dict(kind="sheaf", vis=0.0),
        bagF=dict(kind="sack", vis=0.0), bagB=dict(kind="sack", vis=0.0), **{f"sd{c}{i}": dict(kind="mustardseed", vis=0.0, args=dict(r=0.026)) for c in "AB" for i in range(8)}, soilA=dict(kind="mound", vis=0.0, args=dict(at=(0, 0), w=1.8, d=0.6, h=0.10, mat="soil2")),
        crw=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 4), (0.44, 5)), s=0.80, gap=0.50)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # weeds all over his field, and the farmer said "Leave them."
        *place("0", "farm", "far"), *farm("0"), *field("0"), *far("0", 0.0, -0.95, 0.0, arms="hips", head=(0, 0, 0.5)), ("0.9", "far", dict(head=(0, 0, -0.5)), 0.6), ("m:said0-0.1", "far", dict(face=0.0, head=(0, 0, 0), arms=(-0.8, 0.9), joy=0.4), 0.35), *nod("m:said0+0.7", "far", 2),
        # Jesus told this story
        *place("b1-0.10", "out", "jesus", things=("crw", "oli")), *thing("b1-0.10", "oli", -1.15, 2.6, 0.0, 1.35), *thing("b1-0.10", "crw", 0.0, 0.85), *who("b1-0.10", "jesus", 0.0, 0.0, 0.0, arms=(-1.2, 0.7), joy=0.4),
        *place("m:man-0.12", "farm", "far", things=("bagF",)), *farm("m:man-0.12"), *field("m:man-0.12", up=0.0), *far("m:man-0.12", 0.35, 0.20, -0.35, armR=(-1.2, 0.0), joy=0.5), *thing("m:man-0.12", "bagF", 0.0, -0.02, 0.0, 0.70, -0.26, hold="far.R"), *sow("m:man+0.0", "sdA", "far", (-0.12, 0.08, 0.83), [(-0.42, -0.06), (-0.22, -0.28), (-0.62, -0.16), (-0.08, -0.38), (-0.46, -0.34), (-0.30, -0.14), (-0.70, 0.02), (-0.16, -0.16)]),
        *place("m:asleep-0.12", "farm", things=("moonP", "starP")), *farm("m:asleep-0.12"), *field("m:asleep-0.12", up=0.0), *thing("m:asleep-0.12", "moonP", -0.70, 5.6, 0.0, 1.0, 3.7), *thing("m:asleep-0.12", "starP", 0.0, 0.0),
        *place("m:sneak-0.12", "farm", "bad", things=("moonP", "starP", "bagB")), *farm("m:sneak-0.12"), *field("m:sneak-0.12", up=0.0), *thing("m:sneak-0.12", "moonP", -0.70, 5.6, 0.0, 1.0, 3.7), *thing("m:sneak-0.12", "starP", 0.0, 0.0), *who("m:sneak-0.12", "bad", -1.50, 0.05, PI2 - 0.2, lean=-0.18, arms=(-1.2, 0.0), sad=-0.8), *thing("m:sneak-0.12", "bagB", 0.0, -0.02, 0.0, 0.70, -0.26, hold="bad.R"), *run("m:sneak+0.0", "bad", -1.50, 0.05, 0.0, 0.05, 1.3, 0.04, 0.22),
        ("m:weeds-0.15", "bad", dict(face=0.1, lean=0.0, head=(0, 0, 0.5)), 0.2), *sow("m:weeds+0.0", "sdB", "bad", (-0.38, -0.25, 0.85), [(-0.62, -0.20), (-0.40, -0.42), (-0.76, -0.08), (-0.20, -0.42), (-0.58, -0.34), (-0.36, -0.28), (-0.68, 0.04), (-0.28, -0.36)], 0.40), ("m:weeds+1.0", "bad", dict(head=(0, 0, -0.5)), 0.25),
        # nobody knew, until they came up
        *place("b2-0.10", "farm"), *farm("b2-0.10"), *field("b2-0.10", up=0.0), ("b2+0.2", "fldA", dict(look=1.0), 2.4),
        *place("m:sir-0.12", "farm", "far", "h1", "h2"), *farm("m:sir-0.12"), *field("m:sir-0.12", "fldB", 0.0, 0.95), *far("m:sir-0.12", 0.55, 0.15, -PI2 + 0.45), *who("m:sir-0.12", "h1", -0.55, 0.0, PI2 - 0.45, armL=(-2.4, 0.4)), *who("m:sir-0.12", "h2", -0.98, 0.55, PI2 - 0.5, s=0.88), ("m:sir+0.7", "h1", dict(armL=(-0.6, 0.2), arms=(-1.2, 0.7)), 0.3), ("m:where-0.1", "h1", dict(armR=(-1.7, 0.7), armL=(-1.2, 0.3), sad=0.5), 0.3), *shake("m:where+0.4", "h2", 4, 0.24, 0.15),
        # an enemy did this. Should we pull them out?
        *place("b3-0.10", "farm", "far"), *farm("b3-0.10"), *field("b3-0.10", "fldB", 0.0, 0.95), *far("b3-0.10", 0.0, 0.0, -0.15, sad=0.6, arms=(-0.9, -0.30)), *nod("b3+0.3", "far", 2),
        *place("m:pull-0.12", "farm", "h1", "h2"), *farm("m:pull-0.12"), *field("m:pull-0.12", "fldB", 0.0, 1.05), *who("m:pull-0.12", "h1", -0.36, 0.0, 0.15, armL=(-0.9, 0.2)), *who("m:pull-0.12", "h2", 0.44, 0.15, -0.15, s=0.88), *thing("m:pull-0.12", "weH", 0.0, -0.02, 0.0, 0.62, -0.26, hold="h1.R"), ("m:pull-0.05", "h1", dict(armR=(-2.2, 0.25)), 0.3), ("m:now-0.1", "h2", dict(arms=(-2.0, 0.5)), 0.2), *hop("m:now+0.0", "h2", 2, 0.06, 0.13),
        *place("m:no-0.12", "farm", "far"), *farm("m:no-0.12"), *field("m:no-0.12", "fldB", 0.0, 0.95), *far("m:no-0.12", 0.0, -0.10, 0.0, armL=(-2.0, 0.30), sad=0.2), *shake("m:no+0.0", "far", 4, 0.28, 0.14),
        # which one would you pull out?
        *place("b4-0.10", "out", things=("whe", "wee")), *thing("b4-0.10", "soilA", 0.0, 0.0, 0.0, 1.0, -0.02), *thing("b4-0.10", "whe", -0.30, 0.0, 0.0, 1.15), *thing("b4-0.10", "wee", 0.34, 0.0, 0.3, 1.15), ("m:one-0.1", "whe", dict(s=1.24), 0.15), ("m:one+0.1", "whe", dict(s=1.15), 0.2), ("m:other-0.1", "wee", dict(s=1.24), 0.15), ("m:other+0.1", "wee", dict(s=1.15), 0.2), *[(f"m:which+{0.1 + 0.4 * i:.2f}", k, dict(rz=a), 0.36) for i in range(6) for k, a in (("whe", 0.35 if i % 2 else -0.35), ("wee", 0.65 if i % 2 else -0.05))],
        # you'd pull out the wheat too; let them both grow
        *place("b5-0.10", "farm", "far", "h1"), *farm("b5-0.10"), *field("b5-0.10", "fldB", 0.0, 0.95), *far("b5-0.10", 0.44, 0.0, -PI2 + 0.45), *who("b5-0.10", "h1", -0.44, 0.0, PI2 - 0.45, armL=(-0.8, 0.1)), ("m:if+0.1", "far", dict(armR=(-1.5, 0.3)), 0.3),
        *place("m:too-0.12", "out", things=("whe", "wee")), *thing("m:too-0.12", "soilA", 0.0, 0.0, 0.0, 1.0, -0.02), *thing("m:too-0.12", "whe", -0.10, 0.0, 0.0, 1.15), *thing("m:too-0.12", "wee", 0.14, 0.0, 0.3, 1.15), ("m:too+0.2", "wee", dict(z=0.42, ry=0.25), 0.5), ("m:too+0.3", "whe", dict(z=0.36, ry=-0.30), 0.5),
        *place("m:both-0.12", "farm", "far", "h1", "h2"), *farm("m:both-0.12"), *field("m:both-0.12", "fldB", 0.0, 0.95), *far("m:both-0.12", 0.0, -0.05, 0.0, arms=(-1.0, 0.95), joy=0.7), *who("m:both-0.12", "h1", -0.74, 0.30, 0.6, s=0.88), *who("m:both-0.12", "h2", 0.74, 0.30, -0.6, s=0.88), *nod("m:harvest+0.0", "h1", 3), *nod("m:harvest+0.1", "h2", 3),
        # the harvest: my wheat goes in the barn
        *place("b6-0.10", "shed", "far", "h1", things=("shf",)), *field("b6-0.10", "fldC", 0.0, 1.10), *thing("b6-0.10", "barnA", 0.0, 0.0, 0.0, 0.0), *far("b6-0.10", 0.46, -0.10, -0.2, joy=0.6, armL=(-1.5, 0.6)), *who("b6-0.10", "h1", -0.46, -0.10, 0.3, joy=0.5, arms=(-1.25, -0.10)), *thing("b6-0.10", "shf", 0.0, -0.40, 0.0, 0.80, 0.42, hold="h1.robe"),
        *place("m:barn-0.12", "shed", "far", "h1", "h2", things=("shf", "shf2")), *thing("m:barn-0.12", "barnA", 0.0, 1.55, 0.0, 1.35), *far("m:barn-0.12", 0.74, 0.30, -0.6, joy=1.0, armR=(-2.4, 0.4)), *who("m:barn-0.12", "h1", -0.98, -0.10, PI2 + 0.4, joy=0.6, arms=(-1.25, -0.10)), *thing("m:barn-0.12", "shf", 0.0, -0.40, 0.0, 0.80, 0.42, hold="h1.robe"), *who("m:barn-0.12", "h2", -0.30, 0.05, PI - 0.2, joy=0.6, arms=(-1.25, -0.10)), *thing("m:barn-0.12", "shf2", 0.0, -0.40, 0.0, 0.80, 0.42, hold="h2.robe"), ("m:barn+0.0", "h1", dict(x=-0.58, y=0.05), 1.5), ("m:barn+0.0", "h2", dict(x=0.08, y=0.62), 1.3),
        # he'd rather wait than lose one good plant
        *place("b7-0.10", "farm", "far"), *farm("b7-0.10"), *field("b7-0.10", "fldA", 0.0, 0.85), *far("b7-0.10", 0.0, -0.75, PI - 0.5, arms="back"), ("m:lose-0.3", "far", dict(face=0.35, kneel=0.75), 0.6), *thing("m:lose-0.3", "whe", 0.50, -1.02, 0.0, 0.70), ("m:lose+0.2", "far", dict(armL=(-1.0, -0.20), armR=(-1.0, -0.05), head=(0.15, 0, 0.2)), 0.4),
        # is there somebody you gave up on?
        *place("b8-0.10", "out", "pip", things=("whe", "wee", "oli")), *thing("b8-0.10", "oli", -1.15, 2.1, 0.0, 1.35), *thing("b8-0.10", "whe", 0.44, -0.10, 0.0, 0.95), *thing("b8-0.10", "wee", 0.66, 0.02, 0.4, 0.95), *pip("b8-0.10", -0.24, -0.45, PI2 - 0.4, s=0.76), ("b8+1.0", "pip", dict(face=0.0), 0.4), *nod("m:soon-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.2, 0.86), -90, 11, 5.0, 45, 0.10),
        ("m:man-0.12", (0.0, 0.2, 0.94), -90, 5, 4.2, 45, 0.05),
        ("m:asleep-0.12", (0.10, 0.0, 0.92), -90, 7, 4.1, 45, 0.05),
        ("m:sneak-0.12", (0.0, 0.3, 1.24), -90, 5, 5.4, 45, 0.05),
        ("b2-0.10", (-0.10, 0.0, 0.94), -90, 5, 4.4, 45, 0.05),
        ("m:sir-0.12", (0.0, 0.4, 0.66), -90, 14, 4.6, 45, 0.08),
        ("b3-0.10", (-0.15, 0.1, 0.92), -90, 5, 4.7, 45, 0.05),
        ("m:pull-0.12", (0.0, 0.0, 0.96), -90, 4, 3.3, 45, 0.06),
        ("m:no-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.98), -90, 3, 3.0, 45, 0.08),
        ("b5-0.10", (0.02, 0.0, 0.52), -90, 6, 3.0, 45, 0.06),
        ("m:too-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("m:both-0.12", (0.02, 0.0, 0.60), -90, 6, 3.0, 45, 0.06),
        ("b6-0.10", (0.0, 0.1, 0.92), -90, 5, 4.6, 45, 0.05),
        ("m:barn-0.12", (0.0, 0.2, 0.92), -90, 6, 4.2, 45, 0.05),
        ("b7-0.10", (0.0, 0.4, 0.98), -90, 7, 5.2, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.88), -90, 8, 4.7, 45, 0.08),
        (None, (0.08, -0.1, 0.60), -90, 8, 3.6, 45, 0.08),
    ],
    sfx=[("m:sneak+0.0", "wind_mighty.wav", 0.03), ("b2+0.2", "zip-up.wav", 0.05), ("m:sir+0.0", "ding.wav", 0.05), ("m:too+0.2", "boing.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

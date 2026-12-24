"""Little Lamb Stories EP102: David and the piece of the king's robe (1 Samuel 24). Family-friendly: a cave, a snip, and nobody gets hurt."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(front=("mouth",), inside=("view",), field=(), out=())
WHO = ("david", "saul", "f1", "f2", "f3", "s1", "s2", "pip")
THINGS = ("crownS", "seatS", "knife", "bitH", "bitF", "notch", "army", "tL", "tR", "lampF", "spear")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    M, P = st.P.stage_matrix(), st.P
    if st.state["crownS"]["vis"] > 0.5 and st.state["saul"]["s"] > 0.1:
        st.A["crownS"]["root"].matrix_world = st.A["saul"]["head"].matrix_world @ M.Translation((0, 0.01, 0.235))
    if st.state["army"]["vis"] > 0.5:
        P.legion_pose(st.A["army"]["root"], t, march=st.state["army"]["look"], turn=st.state["army"]["sad"])
    for n, sd in (("tL", -1), ("tR", 1)):
        P.tear_pose(st, t, n, "saul", sd, st.T("b8+0.6") + (0.5 if sd > 0 else 0.0))


def saul(t, x, y, face, **ch):
    return who(t, "saul", x, y, face, **{**dict(s=0.98), **ch}) + thing(t, "crownS", 0.0, 0.0)


def david(t, x, y, face, **ch):
    return who(t, "david", x, y, face, **ch)


def army(t, x, y, march=0.0, turn=0.0, s=1.0):
    return thing(t, "army", x, y, 0.0, s) + [(t, "army", dict(look=march, sad=turn), 0.04)]


def mouth(t, y=0.62):
    return thing(t, "mouth", 0.0, y)


def sits(t, **ch):
    """The king sits on a stone in the mouth of the cave and looks out; he has no idea."""
    return thing(t, "seatS", 0.30, 0.42, 0.4, 1.0, 0.10) + saul(t, 0.30, 0.40, 0.18, **{**dict(kneel=0.62, z=0.10, arms=(-0.75, -0.12)), **ch})


def side(t, u=0.0):
    """Close to the hem: the king from the side, David low behind him."""
    return thing(t, "seatS", 0.42, 0.30, 0.4, 1.0, 0.10) + saul(t, 0.40, 0.20, PI2 - 0.15, kneel=0.62, z=0.10, arms=(-0.75, -0.12))


EP = dict(
    slug="cave", title="A PIECE OF THE KING'S ROBE", ref="1 Samuel 24",
    verse=["\u201cThou art more righteous than I:", "for thou hast rewarded me good,", "whereas I have rewarded thee evil.\u201d"],
    verse_ref="1 SAMUEL 24:17 (KJV)",
    vo=dict(
        text=("The king was hunting David, with three thousand soldiers. And then he walked right into David's cave.\n"
              "David and his men were hiding way in the back, in the dark. And King Saul came in. All alone. And he had no idea.\n"
              "\"This is it!\" David's friends whispered. \"This is your chance! Get him!\"\n"
              "So David crept up behind him. Closer. And closer...\n"
              "And he cut a little piece... off the king's robe. And he crept back.\n"
              "And then he felt bad. Even about that. \"He's still the king,\" he said. \"I won't hurt him.\" And he held his men back.\n"
              "And Saul walked out. And David came out after him. \"My king! Look what I have in my hand!\"\n"
              "\"It's a piece of your robe. I was that close. And I didn't touch you.\"\n"
              "And the king started to cry. \"You're a better man than me,\" he said. \"I was mean to you. And you were good to me.\"\n"
              "If you had the chance to get even... would you take it?"),
        beats=["The king was hunting", "David and his men", "\"This is it!\" David's", "So David crept up", "And he cut a", "And then he felt", "And Saul walked out.", "\"It's a piece of", "And the king started", "If you had the"],
        marks={"three": "three thousand", "then": "And then he walked", "right": "right into", "came": "And King Saul came", "idea": "And he had no", "chance": "\"This is your", "get": "Get him!\"", "closer": "Closer. And", "closer2": "And closer...", "off": "off the king's", "crept": "And he crept back", "felt": "he felt bad", "still": "\"He's still", "wont": "\"I won't hurt", "held": "And he held", "out": "And David came", "my": "\"My king!", "look": "Look what", "robe": "your robe. I", "close": "I was that", "touch": "And I didn't touch", "better": "\"You're a better", "mean": "\"I was mean", "good": "And you were good", "take": "would you take"},
        hold=3.6),
    music=dict(sad="b0", resolve="b6"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "dusk", 0.04), ("m:idea-0.12", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("b5-0.10", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("b9-0.10", "dusk", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("mouth", "view")] + [("david", "f1"), ("david", "f2")],
    touch=[("david", "f1"), ("david", "f2"), ("david", "f3"), ("david", "saul")],
    set=dict(road=False, desert=True, hills=0, stones=2, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.72, mat="sand")), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.55, mat="sand")), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.76, mat="sand"))]),
    cast=dict(
        david=dict(preset="man4", robe=(0.44, 0.52, 0.32), hair=(0.42, 0.20, 0.09), beard=False, sash=(0.62, 0.22, 0.16), brows=True, s=0.0), saul=dict(preset="king", robe=(0.48, 0.18, 0.22), hair=(0.20, 0.13, 0.09), brows=True, s=0.0),
        f1=dict(preset="man1", robe=(0.46, 0.34, 0.24), brows=True, s=0.0), f2=dict(preset="man4", robe=(0.34, 0.38, 0.46), hair=(0.12, 0.08, 0.05), beard=True, brows=True, s=0.0), f3=dict(preset="man2", robe=(0.52, 0.40, 0.26), brows=True, s=0.0),
        s1=dict(preset="man1", robe=(0.46, 0.26, 0.20), brows=True, s=0.0), s2=dict(preset="man3", robe=(0.42, 0.25, 0.22), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        mouth=dict(kind="cavemouth", vis=0.0, args=dict(hw=0.95, hh=1.72)), view=dict(kind="caveview", vis=0.0, args=dict(hw=0.98, hh=2.05)),
        crownS=dict(kind="crown", vis=0.0), seatS=dict(kind="boulder", vis=0.0, args=dict(r=0.27)), knife=dict(kind="knife", vis=0.0), bitH=dict(kind="robebit", vis=0.0), bitF=dict(kind="robebit", vis=0.0, args=dict(w=0.40, h=0.28)), notch=dict(kind="robenotch", vis=0.0), army=dict(kind="legion", vis=0.0, args=dict(tag="sl")),
        tL=dict(kind="tear", vis=0.0), tR=dict(kind="tear", vis=0.0), lampF=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.01, count=0, size=0.4)), spear=dict(kind="spear", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the king was hunting David with three thousand soldiers
        *place("0", "field", "saul", things=("army", "crownS", "spear")), *army("0", 0.0, 0.85, 1.0), *saul("0", 0.0, -0.10, 0.0, sad=-0.8, armR=(-1.3, 0.25)), *held("0", "spear", "saul.R", 0.0, -0.03, 0.0, 0.95), *run("0.05", "saul", 0.0, 0.10, 0.0, -0.15, 4.0, 0.05, 0.22), ("m:three-0.2", "saul", dict(armL=(-1.6, 0.35), head=(0, 0, 0.4)), 0.3),
        # and then he walked right into David's cave
        *place("m:then-0.12", "front", "saul", "s1", "s2", things=("crownS",)), *mouth("m:then-0.12", 0.70), *who("m:then-0.12", "s1", -1.00, -0.30, 0.3), *who("m:then-0.12", "s2", 1.05, -0.30, -0.3), *saul("m:then-0.12", 0.0, -1.10, PI), *run("m:then+0.0", "saul", 0.0, -1.10, 0.0, 0.95, 3.2, 0.04, 0.22),
        # David and his men, way in the back, in the dark
        *place("b1-0.10", "inside", "david", "f1", "f2", "f3", things=("lampF",)), *thing("b1-0.10", "view", 0.0, 0.0), *david("b1-0.10", 0.0, -0.75, 0.0, kneel=0.75, arms="pray", sad=0.4), *who("b1-0.10", "f1", -0.66, -0.62, 0.25, kneel=0.6, sad=0.4), *who("b1-0.10", "f2", 0.66, -0.62, -0.25, kneel=0.6, sad=0.4), *who("b1-0.10", "f3", 0.36, 0.02, 0.0, s=0.88, sad=0.4), *thing("b1-0.10", "lampF", 0.0, -1.7, 0.0, 1.0, 0.9), ("b1+1.2", "david", dict(head=(0, 0, 0.4)), 0.3), ("b1+1.6", "f1", dict(head=(0, 0, 0.35)), 0.3), ("b1+2.0", "f2", dict(head=(0, 0, -0.4)), 0.3), ("b1+2.6", "david", dict(armR=(-2.05, -0.30), head=(0, 0, 0)), 0.3),
        # and King Saul came in, all alone
        *place("m:came-0.12", "inside", "saul", "david", "f1", things=("crownS", "lampF")), *thing("m:came-0.12", "view", 0.0, 0.0), *thing("m:came-0.12", "lampF", 0.0, -1.7, 0.0, 1.0, 0.9), *david("m:came-0.12", -0.60, -1.00, PI - 0.35, kneel=0.92, s=0.88), *who("m:came-0.12", "f1", 0.62, -1.00, PI + 0.35, kneel=0.92, s=0.88), *saul("m:came-0.12", 0.0, 2.10, 0.0), *run("m:came+0.0", "saul", 0.0, 2.10, 0.0, 0.40, 2.9, 0.04, 0.24), ("m:came+1.0", "f1", dict(head=(0, 0, 0.6)), 0.2), ("m:came+1.3", "david", dict(armL=(-2.2, -0.30), head=(0, 0, -0.4)), 0.25),
        # he had no idea
        *place("m:idea-0.12", "front", "saul", "david", "f1", things=("crownS", "seatS", "lampF")), *mouth("m:idea-0.12"), *sits("m:idea-0.12"), *thing("m:idea-0.12", "lampF", -0.35, 0.75, 0.0, 0.7, 1.0), *david("m:idea-0.12", -0.46, 1.25, 0.25, kneel=0.35, eyes=0.0), *who("m:idea-0.12", "f1", 0.10, 1.60, 0.0, kneel=0.1), ("m:idea+0.3", "saul", dict(arms=(-2.7, 0.55), head=(-0.30, 0, 0), eyes=1.0), 0.45), ("m:idea+1.4", "saul", dict(arms=(-0.75, -0.12), head=(0.05, 0, 0), eyes=0.0), 0.4),
        # this is your chance!
        *place("b2-0.10", "inside", "david", "f1", "f2", "f3", things=("lampF",)), *thing("b2-0.10", "view", 0.0, 0.0), *thing("b2-0.10", "lampF", 0.0, -1.7, 0.0, 1.0, 0.9), *david("b2-0.10", 0.0, -0.55, 0.0, s=0.92, head=(0.05, 0, -0.35)), *who("b2-0.10", "f1", -0.66, -0.55, PI2 - 0.55, lean=-0.10, armL=(-1.9, -0.35), joy=0.7), *who("b2-0.10", "f2", 0.70, -0.55, -PI2 + 0.55, lean=-0.06, arms="pray", joy=0.7), *who("b2-0.10", "f3", 0.36, 0.10, -0.2, s=0.86, joy=0.7), *nod("b2+0.2", "f1", 4), ("m:chance-0.1", "f2", dict(armR=(-1.45, 0.05), armL=(-0.5, 0.2)), 0.2), ("m:chance-0.05", "david", dict(head=(0.05, 0, 0.4)), 0.25), *nod("m:chance+0.1", "f2", 4), ("m:get-0.1", "f1", dict(arms=(-2.3, 0.4)), 0.15), ("m:get-0.1", "f3", dict(armR=(-2.6, 0.3)), 0.15), *hop("m:get-0.05", "f1", 2, 0.07, 0.12), ("m:get+0.2", "david", dict(head=(0.05, 0, 0), sad=0.3), 0.25),
        # he crept up behind him. Closer. And closer...
        *place("b3-0.10", "front", "saul", "david", things=("crownS", "seatS", "lampF", "knife")), *mouth("b3-0.10"), *sits("b3-0.10"), *thing("b3-0.10", "lampF", -0.45, 0.60, 0.0, 0.8, 1.0), *david("b3-0.10", -0.42, 1.75, 0.3, kneel=0.45, arms=(-1.1, 0.35)), *held("b3-0.10", "knife", "david.R", 0.0, -0.04, 0.0, 1.0), ("b3+0.3", "david", dict(y=1.35), 0.5), ("b3+1.3", "david", dict(y=1.05), 0.5), ("m:closer-0.1", "david", dict(y=0.80, lean=-0.10), 0.5), ("m:closer+0.2", "saul", dict(head=(0.0, 0, 0.45)), 0.35), ("m:closer+0.5", "saul", dict(head=(-0.1, 0.10, 0.0)), 0.35),
        *place("m:closer2-0.12", "front", "saul", "david", things=("crownS", "seatS", "lampF", "knife")), *mouth("m:closer2-0.12", 0.9), *side("m:closer2-0.12"), *thing("m:closer2-0.12", "lampF", -0.75, -0.5, 0.0, 0.8, 1.0), *david("m:closer2-0.12", -0.70, 0.18, PI2 - 0.25, kneel=0.85, arms=(-1.2, 0.15)), *held("m:closer2-0.12", "knife", "david.R", 0.0, -0.04, 0.0, 1.0), ("m:closer2+0.1", "david", dict(x=-0.50), 0.7),
        # snip
        *place("b4-0.10", "front", "saul", "david", things=("crownS", "seatS", "lampF", "knife", "bitH")), *mouth("b4-0.10", 0.9), *side("b4-0.10"), *thing("b4-0.10", "lampF", -0.75, -0.5, 0.0, 0.8, 1.0), *david("b4-0.10", -0.36, 0.10, PI2 - 0.35, kneel=0.92, lean=-0.12, arms=(-1.05, -0.02), head=(0.2, 0, 0)), *held("b4-0.10", "knife", "david.R", 0.0, -0.04, 0.0, 1.0), *thing("b4-0.10", "bitH", 0.0, -0.05, 0.0, 0.0, 0.0, hold="david.L"), *[(f"b4+{0.5 + 0.2 * i:.2f}", "david", dict(armR=(-1.20 if i % 2 else -0.95, -0.02)), 0.18) for i in range(7)], ("m:off-0.15", "bitH", dict(s=1.0), 0.12), ("m:off-0.05", "david", dict(armL=(-1.55, 0.10), lean=0.0), 0.35), ("m:off+0.1", "saul", dict(head=(-0.1, 0, 0.3)), 0.3),
        *place("m:crept-0.12", "front", "saul", "david", things=("crownS", "seatS", "lampF", "bitH")), *mouth("m:crept-0.12"), *sits("m:crept-0.12"), *thing("m:crept-0.12", "lampF", -0.45, 0.60, 0.0, 0.8, 1.0), *david("m:crept-0.12", -0.42, 0.85, 0.15, kneel=0.45, armL=(-1.6, 0.10)), *held("m:crept-0.12", "bitH", "david.L", 0.0, -0.05, 0.0, 1.0), ("m:crept+0.0", "david", dict(y=1.85), 1.3),
        # and then he felt bad
        *place("b5-0.10", "inside", "david", "f1", "f2", things=("lampF", "bitH")), *thing("b5-0.10", "view", 0.0, 0.0), *thing("b5-0.10", "lampF", 0.0, -1.7, 0.0, 1.0, 0.9), *david("b5-0.10", 0.0, -0.60, 0.0, armL=(-1.25, -0.25), head=(0.15, 0, -0.1)), *held("b5-0.10", "bitH", "david.L", 0.0, -0.05, 0.0, 1.0), *who("b5-0.10", "f1", -0.72, -0.25, 0.5, joy=0.9, arms=(-2.3, 0.4)), *who("b5-0.10", "f2", 0.74, -0.25, -0.5, joy=0.9, arms=(-2.3, 0.4)), ("m:felt-0.1", "david", dict(head=(0.35, 0, -0.1), sad=0.9), 0.4), ("m:felt+0.6", "f1", dict(arms=(-0.5, 0.6), joy=0.0, head=(0, 0.2, 0)), 0.4), ("m:felt+0.9", "f2", dict(arms=(-0.5, 0.6), joy=0.0, head=(0, -0.2, 0)), 0.4), *shake("m:felt+1.6", "david", 5, 0.22, 0.15),
        *place("m:still-0.12", "inside", "david", things=("lampF", "bitH")), *thing("m:still-0.12", "view", 0.0, 0.0), *thing("m:still-0.12", "lampF", 0.0, -1.7, 0.0, 1.0, 0.9), *david("m:still-0.12", 0.0, -0.50, -0.15, armL=(-1.0, 0.1), armR=(-1.5, 0.9), sad=0.3), *held("m:still-0.12", "bitH", "david.L", 0.0, -0.05, 0.0, 1.0), ("m:wont-0.1", "david", dict(armR=(-1.7, -0.35), face=0.1), 0.3), *shake("m:wont+0.1", "david", 5, 0.26, 0.14),
        *place("m:held-0.12", "inside", "david", "f1", "f2", "f3", things=("lampF",)), *thing("m:held-0.12", "view", 0.0, 0.0), *thing("m:held-0.12", "lampF", 0.0, -1.7, 0.0, 1.0, 0.9), *david("m:held-0.12", 0.0, 0.10, 0.0, arms=(-1.35, 1.40), s=0.94), *who("m:held-0.12", "f1", -0.70, -0.65, PI - 0.45, lean=-0.08, armR=(-1.4, 0.1)), *who("m:held-0.12", "f2", 0.72, -0.65, PI + 0.45, lean=-0.08, armL=(-1.4, 0.1)), *who("m:held-0.12", "f3", 0.0, -1.10, PI, s=0.84), *hop("m:held+0.1", "f1", 3, 0.05, 0.15), *shake("m:held+0.5", "david", 5, 0.24, 0.14), ("m:held+1.2", "f1", dict(lean=0.05, armR="down", head=(0.2, 0, 0)), 0.35), ("m:held+1.3", "f2", dict(lean=0.05, armL="down", head=(0.2, 0, 0)), 0.35),
        # and Saul walked out, and David came out after him
        *place("b6-0.10", "front", "saul", things=("crownS", "notch")), *mouth("b6-0.10", 0.75), *saul("b6-0.10", -0.20, 0.45, PI2 - 0.45, walk=1.0), *thing("b6-0.10", "notch", 0.0, 0.0, -0.75, 1.0, 0.0, hold="saul.robe"), ("b6+0.0", "saul", dict(x=0.72, y=-0.15), 1.9),
        *place("m:out-0.12", "front", "saul", "david", things=("crownS", "notch", "bitH")), *mouth("m:out-0.12", 1.05), *saul("m:out-0.12", 0.80, -0.35, PI2 - 0.5, walk=0.0), *thing("m:out-0.12", "notch", 0.0, 0.0, -0.75, 1.0, 0.0, hold="saul.robe"), *david("m:out-0.12", -0.40, 1.60, 0.0), *held("m:out-0.12", "bitH", "david.L", 0.0, -0.05, 0.0, 1.0), *run("m:out+0.0", "david", -0.40, 1.60, -0.48, 0.10, 1.3, 0.08, 0.14), ("m:my-0.15", "david", dict(face=PI2 - 0.55, armR=(-2.4, 0.5)), 0.2), ("m:my+0.45", "saul", dict(face=-PI2 + 0.45, head=(0, 0, 0)), 0.45), ("m:look-0.05", "david", dict(armL=(-2.0, 0.15), armR=(-0.6, 0.4)), 0.3), ("m:look+0.8", "saul", dict(lean=0.10, arms=(-0.9, 0.7)), 0.25),
        # a piece of your robe; I was that close
        *place("b7-0.10", "front", "david", things=("bitF",)), *mouth("b7-0.10", 1.30), *david("b7-0.10", 0.0, 0.0, 0.0, armL=(-1.35, -0.28), armR=(-1.35, -0.28)), *thing("b7-0.10", "bitF", 0.0, -0.46, 0.0, 1.0, 0.92), ("m:robe+0.1", "bitF", dict(z=0.96), 0.3),
        *place("m:close-0.12", "front", "saul", things=("crownS", "notch")), *mouth("m:close-0.12", 1.30), *saul("m:close-0.12", 0.0, 0.0, 0.10), *thing("m:close-0.12", "notch", 0.0, 0.0, 0.15, 1.0, 0.0, hold="saul.robe"), ("m:close+0.1", "saul", dict(head=(0.50, 0, 0), lean=-0.08), 0.3), ("m:close+0.9", "saul", dict(arms=(-1.75, -0.40), head=(0.05, 0, 0), lean=0.06), 0.25),
        *place("m:touch-0.12", "front", "david", things=("bitH",)), *mouth("m:touch-0.12", 1.30), *david("m:touch-0.12", 0.0, 0.0, 0.0, arms="pray", sad=0.4), *held("m:touch-0.12", "bitH", "david.L", 0.0, -0.05, 0.0, 1.0), ("m:touch+0.3", "david", dict(arms=(-0.9, 0.85), head=(0.10, 0, 0)), 0.4),
        # and the king started to cry
        *place("b8-0.10", "front", "saul", things=("crownS", "notch", "tL", "tR")), *mouth("b8-0.10", 1.30), *saul("b8-0.10", 0.0, 0.0, 0.0, sad=1.0, head=(0.15, 0, 0)), *thing("b8-0.10", "notch", 0.0, 0.0, 0.15, 1.0, 0.0, hold="saul.robe"), ("m:better-0.1", "saul", dict(armR=(-1.3, 0.05), head=(0.0, 0.10, 0)), 0.4),
        *place("m:mean-0.12", "front", "saul", "david", things=("crownS", "notch")), *mouth("m:mean-0.12", 1.10), *saul("m:mean-0.12", 0.46, 0.0, -PI2 + 0.55, sad=0.9, arms=(-1.35, -0.35), head=(0.2, 0, 0)), *thing("m:mean-0.12", "notch", 0.0, 0.0, 0.55, 1.0, 0.0, hold="saul.robe"), *david("m:mean-0.12", -0.44, 0.0, PI2 - 0.55), ("m:good-0.1", "saul", dict(armR=(-1.25, 0.05), armL="down", head=(0.0, 0, 0)), 0.35), ("m:good+0.5", "david", dict(lean=-0.18, head=(0.2, 0, 0)), 0.4),
        # would you take it?
        *place("b9-0.10", "front", "pip", things=("bitF", "seatS")), *mouth("b9-0.10", 0.80), *thing("b9-0.10", "seatS", 0.48, -0.15, 0.4, 1.0, 0.10), *thing("b9-0.10", "bitF", 0.48, -0.42, 0.0, 1.0, 0.36, rx=-0.35), *pip("b9-0.10", -0.24, -0.45, PI2 - 0.4, s=0.72, head=(0.1, 0, 0)), ("b9+0.8", "pip", dict(face=0.05, head=(0, 0, 0)), 0.4), *nod("m:take-0.05", "pip", 3),
    ],
    shots=[
        ("m:then-0.12", (0.0, 0.3, 0.98), -90, 7, 4.8, 45, 0.08),
        ("b1-0.10", (0.0, 0.1, 0.94), -90, 5, 5.0, 45, 0.10),
        ("m:came-0.12", (0.0, -0.4, 0.90), -90, 4, 4.3, 45, 0.08),
        ("m:idea-0.12", (0.0, 0.0, 0.92), -90, 5, 5.0, 45, 0.08),
        ("b2-0.10", (0.05, 0.5, 0.86), -90, 4, 3.8, 45, 0.06),
        ("b3-0.10", (0.0, -0.4, 0.94), -90, 4, 4.4, 45, 0.08),
        ("m:closer2-0.12", (0.0, 0.5, 0.86), -90, 4, 4.0, 45, 0.08),
        ("b4-0.10", (0.08, 0.2, 0.80), -90, 4, 4.0, 45, 0.08),
        ("m:crept-0.12", (0.12, 0.1, 0.66), -90, 6, 3.4, 45, 0.10),
        ("b5-0.10", (0.0, 0.5, 0.84), -90, 4, 3.9, 45, 0.04),
        ("m:still-0.12", (0.0, -0.4, 0.94), -90, 4, 4.4, 45, 0.06),
        ("m:held-0.12", (0.0, -0.4, 0.98), -90, 3, 2.9, 45, 0.06),
        ("b6-0.10", (0.0, -0.3, 0.88), -90, 8, 4.4, 45, 0.05),
        ("m:out-0.12", (0.25, 0.1, 0.86), -90, 5, 4.3, 45, 0.05),
        ("b7-0.10", (0.10, 0.1, 0.94), -90, 5, 5.3, 45, 0.06),
        ("m:close-0.12", (0.0, 0.0, 0.92), -90, 3, 2.8, 45, 0.08),
        ("m:touch-0.12", (0.0, 0.0, 0.76), -90, 5, 3.5, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.92), -90, 3, 3.0, 45, 0.06),
        ("m:mean-0.12", (0.0, 0.0, 0.98), -90, 2, 2.8, 45, 0.08),
        ("b9-0.10", (0.0, 0.0, 0.88), -90, 5, 3.9, 45, 0.06),
        (None, (0.10, 0.0, 0.58), -90, 8, 3.9, 45, 0.08),
    ],
    sfx=[*[(f"{0.1 + 0.45 * i:.2f}", "stomp.wav", 0.035) for i in range(9)], ("m:idea+0.3", "squeak.wav", 0.04), ("m:off-0.15", "zip-up.wav", 0.06), ("m:out+0.0", "slide-down.wav", 0.04), ("m:close+0.9", "boing.wav", 0.05), ("m:better-0.1", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

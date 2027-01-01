"""Little Lamb Stories EP110: people that look like trees (Mark 8:22-26). Family-friendly: a walk, two gentle hands, and a view that gets sharp."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(town=("h1", "h2"), out=())
WHO = ("jesus", "man", "a1", "a2", "a3", "a4", "pip")
THINGS = ("tfolk", "stick", "gleam", "lil", "but", "bsh")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    c = st.state["tfolk"]
    if c["vis"] > 0.5:
        st.P.treefolk_pose(st.A["tfolk"]["root"], t, dx=c["look"], walk=1.0, face=0.0)


def blurred(st, t):
    """What the man sees: out of focus at first, then sharp."""
    T, d = st.T, st.cam.data.dof
    if not hasattr(st, "fstop"):
        st.fstop = d.aperture_fstop
    u = 0.0
    if T("m:see-0.12") <= t < T("b4-0.12"):
        u = 0.62
    elif T("m:now-0.12") <= t < T("m:face-0.12"):
        u = 0.80 * (1 - stage.smooth(min(1.0, max(0.0, (t - T("m:look-0.15")) / 0.8))))
    d.aperture_fstop = st.fstop * (1 - 0.92 * u)
    d.focus_distance *= 1 - 0.72 * u


def town(t, y=2.7):
    return thing(t, "h1", -1.15, y, 0.20, 1.35) + thing(t, "h2", 1.25, y + 0.1, -0.25, 1.35)


def jesus(t, x, y, face, **ch):
    return who(t, "jesus", x, y, face, **ch)


def man(t, x, y, face, **ch):
    return who(t, "man", x, y, face, **ch)


def two(t, eyes=1.0, **ch):
    """Jesus and the man, face to face, outside the town."""
    return thing(t, "bsh", 1.05, 1.30, 0.0, 1.0) + jesus(t, -0.40, 0.0, PI2 - 0.45) + man(t, 0.42, 0.0, -PI2 + 0.45, eyes=eyes, **ch)


EP = dict(
    slug="trees", title="PEOPLE THAT LOOK LIKE TREES", ref="Mark 8",
    verse=["\u201cAnd he was restored,", "and saw every man clearly.\u201d"],
    verse_ref="MARK 8:25 (KJV)",
    vo=dict(
        text=("Jesus touched his eyes. And he could see... but only half.\n"
              "They brought a blind man to Jesus. And Jesus took him by the hand. And he walked with him, all the way out of the town.\n"
              "And he put his hands on him. \"Can you see anything?\"\n"
              "And the man looked up. \"I see people,\" he said. \"But they look like trees. And they're walking!\"\n"
              "He could've said, it's fine. It was better than before! But he told him the truth.\n"
              "And Jesus put his hands on his eyes. One more time.\n"
              "And now, look! Every face! Every leaf! He could see everything!\n"
              "It didn't happen all at once. But Jesus didn't send him home halfway.\n"
              "What in your life is only half done?"),
        beats=["Jesus touched his eyes.", "They brought a blind", "And he put his", "And the man looked", "He could've said, it's", "And Jesus put his", "And now, look! Every", "It didn't happen all", "What in your life"],
        marks={"see0": "And he could", "half": "but only half", "hand": "And Jesus took", "walk": "And he walked", "put": "And he put", "can": "\"Can you see", "up": "And the man looked", "see": "\"I see people", "trees": "\"But they look", "walking": "And they're walking", "fine": "He could've", "better": "It was better", "truth": "But he told", "again": "And Jesus put", "more": "One more", "now": "And now, look", "look": "look!", "face": "Every face", "leaf": "Every leaf", "could": "He could see", "didnt": "It didn't", "home": "But Jesus didn't", "half2": "is only half"},
        hold=3.6),
    music=dict(sad="b0", resolve="b6"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery, after=blurred,
    mood=[("0", "story", 0.04), ("m:now-0.12", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("h1", "h2")] + [("jesus", "man")],
    touch=[("jesus", "man")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), man=dict(preset="man4", robe=(0.50, 0.44, 0.30), hair=(0.18, 0.12, 0.08), beard=True, sash=(0.36, 0.26, 0.18), brows=True, s=0.0),
        a1=dict(preset="woman1", robe=(0.66, 0.34, 0.30), s=0.0), a2=dict(preset="man1", robe=(0.30, 0.44, 0.56), s=0.0), a3=dict(preset="boy", s=0.0), a4=dict(preset="man3", robe=(0.46, 0.36, 0.52), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), tfolk=dict(kind="treefolk", vis=0.0), stick=dict(kind="staff", vis=0.0, args=dict(top=0.10, bottom=-0.66)), gleam=dict(kind="glow", vis=0.0, args=dict(power=12.0, r=0.4, count=34, size=0.35)), lil=dict(kind="lilies", vis=0.0), but=dict(kind="bird", vis=0.0), bsh=dict(kind="bloombush", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # Jesus touched his eyes, and he could see, but only half
        *place("0", "out", "jesus", "man", things=("bsh",)), *two("0"), ("0.2", "jesus", dict(x=-0.12, face=PI2 - 0.20, armL=(-2.20, 0.0), armR=(-2.20, 0.0)), 0.4), ("0.2", "man", dict(face=-PI2 + 0.22, lean=-0.30, head=(0.06, 0, 0)), 0.4), ("m:see0-0.1", "man", dict(face=-PI2 + 0.45, lean=0.0, head=(0, 0, 0)), 0.35), ("m:see0-0.1", "jesus", dict(x=-0.40, face=PI2 - 0.45, armL=(-0.9, 0.1), armR=(-0.7, 0.2)), 0.35), ("m:see0+0.2", "man", dict(eyes=0.35), 0.4), ("m:half-0.1", "man", dict(head=(0, 0.22, 0)), 0.3), ("m:half+0.6", "man", dict(head=(0, -0.22, 0)), 0.35),
        # they brought a blind man to Jesus
        *place("b1-0.10", "town", "jesus", "man", "a1", "a2", things=("stick",)), *town("b1-0.10"), *jesus("b1-0.10", -0.62, 0.0, PI2 - 0.45, arms=(-0.9, 0.6)), *man("b1-0.10", 1.20, 0.0, -PI2 + 0.45, eyes=1.0, armR=(-0.75, 0.15)), *held("b1-0.10", "stick", "man.R", 0.0, -0.02, 0.0, 1.0), *who("b1-0.10", "a1", 1.55, 0.60, -PI2 + 0.4, s=0.86), *who("b1-0.10", "a2", 0.95, 0.75, -PI2 + 0.4, s=0.86), ("b1+0.0", "man", dict(x=0.40), 1.9), ("b1+0.0", "a1", dict(x=0.80), 1.9), ("b1+0.0", "a2", dict(x=0.12), 1.9),
        *place("m:hand-0.12", "town", "jesus", "man"), *town("m:hand-0.12"), *jesus("m:hand-0.12", -0.28, 0.0, PI2 - 0.45, armL=(-0.6, 0.2)), *man("m:hand-0.12", 0.28, 0.0, -PI2 + 0.45, eyes=1.0), ("m:hand+0.2", "jesus", dict(armL=(-1.25, -0.02)), 0.4), ("m:hand+0.35", "man", dict(armR=(-1.25, -0.02)), 0.4),
        # all the way out of the town
        *place("m:walk-0.12", "town", "jesus", "man"), *town("m:walk-0.12", 3.0), *jesus("m:walk-0.12", 0.15, 0.0, PI2 - 0.35, armL=(0.60, 0.30), walk=0.25), *man("m:walk-0.12", -0.42, 0.0, PI2 - 0.35, eyes=1.0, armL=(-0.78, 0.0), walk=0.25), *hop("m:walk+0.0", "jesus", 10, 0.04, 0.16), *hop("m:walk+0.0", "man", 10, 0.04, 0.16), ("m:walk+0.0", "h1", dict(x=-2.7), 3.4), ("m:walk+0.0", "h2", dict(x=-0.60), 3.4),
        # and he put his hands on him
        *place("m:put-0.12", "out", "jesus", "man", things=("bsh",)), *two("m:put-0.12"), ("m:put+0.1", "jesus", dict(x=-0.12, face=PI2 - 0.20, armL=(-2.20, 0.0), armR=(-2.20, 0.0)), 0.4), ("m:put+0.1", "man", dict(face=-PI2 + 0.22, lean=-0.30, head=(0.06, 0, 0)), 0.4), ("m:can-0.15", "man", dict(face=-PI2 + 0.45, lean=0.0, head=(0, 0, 0)), 0.35), ("m:can-0.15", "jesus", dict(x=-0.40, face=PI2 - 0.45, armL=(-0.9, 0.35), armR=(-0.7, 0.4), head=(0, 0.12, 0)), 0.35),
        *place("m:up-0.12", "out", "man", things=("bsh",)), *thing("m:up-0.12", "bsh", 1.05, 1.30), *man("m:up-0.12", 0.0, 0.0, 0.0, eyes=0.9, head=(0.15, 0, 0)), ("m:up+0.5", "man", dict(eyes=0.4, head=(-0.12, 0, 0)), 0.5), ("m:up+1.1", "man", dict(eyes=0.15, head=(-0.05, 0, 0.3)), 0.3),
        # people... like trees, walking
        *place("m:see-0.12", "town", things=("tfolk",)), *town("m:see-0.12"), *thing("m:see-0.12", "tfolk", 0.0, 0.40, 0.0, 1.0), ("m:see-0.12", "tfolk", dict(look=-0.9), 0.04), ("m:see+0.0", "tfolk", dict(look=0.9), 5.6),
        # he could've said, it's fine
        *place("b4-0.10", "out", "man", "jesus", things=("bsh",)), *thing("b4-0.10", "bsh", 1.05, 1.30), *man("b4-0.10", -0.10, 0.0, 0.0, eyes=0.2, armR=(-0.5, 0.3), head=(0, 0.15, 0)), ("b4-0.05", "jesus", dict(s=0.0), 0.04), ("m:fine+0.6", "man", dict(arms=(-1.0, 0.8)), 0.35), ("m:better-0.1", "man", dict(head=(0, -0.15, 0.25), arms=(-0.5, 0.3)), 0.35), *nod("m:better+0.3", "man", 3),
        *place("m:truth-0.12", "out", "jesus", "man", things=("bsh",)), *two("m:truth-0.12", 0.2), ("m:truth+0.2", "man", dict(armR=(-1.6, -0.25), sad=0.4), 0.35), *shake("m:truth+0.7", "man", 4, 0.2, 0.14),
        # one more time
        *place("m:again-0.12", "out", "jesus", "man", things=("bsh", "gleam")), *two("m:again-0.12", 0.2), ("m:again-0.05", "man", dict(eyes=1.0), 0.3), ("m:again+0.1", "jesus", dict(x=-0.12, face=PI2 - 0.20, armL=(-2.20, 0.0), armR=(-2.20, 0.0)), 0.4), ("m:again+0.1", "man", dict(face=-PI2 + 0.22, lean=-0.30, head=(0.06, 0, 0)), 0.4), *thing("m:again-0.12", "gleam", 0.10, -0.35, 0.0, 0.02, 1.05), ("m:more-0.1", "gleam", dict(s=0.8), 0.5),
        # and now, look!
        *place("m:now-0.12", "town", "a1", "a2", "a3", "a4"), *town("m:now-0.12"), *who("m:now-0.12", "a1", -0.70, 0.40, 0.15, joy=0.8), *who("m:now-0.12", "a2", 0.0, 0.35, 0.0, joy=0.8), *who("m:now-0.12", "a4", 0.70, 0.40, -0.15, joy=0.8), *who("m:now-0.12", "a3", 0.36, -0.20, 0.0, joy=0.8), ("m:look+0.3", "a2", dict(armR=(-2.5, 0.4)), 0.3), ("m:look+0.4", "a3", dict(arms=(-2.4, 0.4)), 0.3), *hop("m:look+0.4", "a3", 3, 0.08, 0.14),
        *place("m:face-0.12", "town", "a1", "a3"), *town("m:face-0.12"), *who("m:face-0.12", "a1", -0.30, 0.0, 0.10, joy=1.0), *who("m:face-0.12", "a3", 0.36, -0.05, -0.10, joy=1.0, s=0.98),
        *place("m:leaf-0.12", "out", things=("bsh", "but", "lil")), *thing("m:leaf-0.12", "bsh", 0.0, 0.40, 0.0, 1.35), *thing("m:leaf-0.12", "but", 0.0, -0.20, 0.3, 1.2, 0.0), *thing("m:leaf-0.12", "lil", -0.45, -0.05, 0.0, 1.0),
        *place("m:could-0.12", "town", "man", "a1", "a2", "a3"), *town("m:could-0.12"), *man("m:could-0.12", 0.0, -0.10, 0.0, eyes=0.0, joy=1.0, arms=(-2.3, 0.6)), *who("m:could-0.12", "a1", -0.72, 0.55, 0.3, joy=1.0, s=0.88), *who("m:could-0.12", "a2", 0.74, 0.55, -0.3, joy=1.0, s=0.88), ("m:could-0.05", "a3", dict(s=0.0), 0.04), *hop("m:could+0.0", "man", 4, 0.09, 0.15),
        # it didn't happen all at once
        *place("b7-0.10", "out", "jesus", "man", things=("bsh",)), *two("b7-0.10", 0.0, joy=0.9), ("b7+0.3", "jesus", dict(armL=(-1.30, 0.05)), 0.4), ("b7+0.6", "man", dict(arms="pray"), 0.4),
        *place("m:home-0.12", "town", "jesus", "man"), *town("m:home-0.12"), *jesus("m:home-0.12", -0.62, -0.10, PI2 - 0.5, armL=(-2.4, 0.3), joy=0.7), *man("m:home-0.12", 0.10, 0.10, PI2 - 0.2, joy=1.0, eyes=0.0), ("m:home+0.2", "man", dict(x=0.62, y=0.55), 2.4), *hop("m:home+0.2", "man", 6, 0.05, 0.2), ("m:home+1.6", "man", dict(face=-0.5, armR=(-2.5, 0.4)), 0.4),
        # what in your life is only half done?
        *place("b8-0.10", "town", "pip"), *town("b8-0.10"), *pip("b8-0.10", 0.0, -0.45, PI2 - 0.4, s=0.76), ("b8+0.8", "pip", dict(face=0.0), 0.4), *nod("m:half2-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.96), -90, 4, 3.6, 45, 0.10),
        ("m:hand-0.12", (0.0, 0.1, 0.94), -90, 5, 4.9, 45, 0.05),
        ("m:walk-0.12", (0.0, 0.0, 0.90), -90, 4, 3.7, 45, 0.06),
        ("m:put-0.12", (-0.20, 0.0, 0.92), -90, 5, 4.4, 45, 0.04),
        ("m:up-0.12", (0.0, 0.0, 0.96), -90, 4, 3.4, 45, 0.06),
        ("m:see-0.12", (0.0, 0.0, 1.00), -90, 3, 2.8, 45, 0.08),
        ("b4-0.10", (0.0, 0.3, 1.00), -90, 4, 4.9, 45, 0.05),
        ("m:truth-0.12", (0.0, 0.0, 0.94), -90, 4, 3.3, 45, 0.06),
        ("m:again-0.12", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.05),
        ("m:now-0.12", (0.0, 0.0, 0.98), -90, 3, 3.2, 45, 0.08),
        ("m:face-0.12", (0.0, 0.2, 0.96), -90, 4, 4.8, 45, 0.05),
        ("m:leaf-0.12", (0.0, 0.0, 0.98), -90, 2, 3.0, 45, 0.08),
        ("m:could-0.12", (0.0, 0.2, 0.52), -90, 8, 2.7, 45, 0.10),
        ("b7-0.10", (0.0, 0.0, 0.98), -90, 4, 4.7, 45, 0.06),
        ("m:home-0.12", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.05),
        ("b8-0.10", (0.05, 0.1, 0.94), -90, 5, 4.8, 45, 0.05),
        (None, (0.0, 0.0, 0.56), -90, 8, 3.5, 45, 0.08),
    ],
    sfx=[("m:see0-0.1", "sparkle.wav", 0.06), ("m:walking-0.05", "boing.wav", 0.05), ("m:more-0.1", "sparkle.wav", 0.07), ("m:look+0.1", "ding.wav", 0.08), ("m:could-0.05", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

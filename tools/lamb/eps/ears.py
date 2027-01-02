"""Little Lamb Stories EP126: the man who couldn't hear (Mark 7:31-37). Family-friendly and gentle: he is a man with friends, never a joke."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(town=("hA", "hB"), aside=("ol", "rk"), out=())
WHO = ("man", "jes", "f1", "f2", "w1", "m1", "m2", "g1", "pip")
NOTES = tuple(f"n{i}" for i in range(6))
THINGS = ("folk", "beamL", "roo", "heartA") + NOTES
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])
    if st.state["roo"]["vis"] > 0.5:
        st.P.rooster_pose(st.A["roo"]["root"], st.state["roo"]["look"], t)


def town(t):
    return thing(t, "hA", -1.25, 2.4, 0.22, 1.4) + thing(t, "hB", 1.30, 2.7, -0.25, 1.35)


def aside(t):
    return thing(t, "ol", 1.10, 1.5, 0.0, 1.15) + thing(t, "rk", -1.35, 1.7, 0.0, 0.9)


def bounce(t, step=0.42, many=6):
    """Notes that fly to his ears and drop down again."""
    k = []
    for i, n in enumerate(NOTES[:many]):
        sd = -1 if i % 2 else 1
        a = f"{t}+{step * i:.2f}"
        k += thing(a, n, sd * 1.15, -0.10, 0.0, 1.35, 1.20) + [(f"{a}+0.02", n, dict(x=sd * 0.30, z=0.98), 0.36), (f"{a}+0.39", n, dict(x=sd * 0.52, z=0.55, ry=sd * 1.2), 0.22), (f"{a}+0.62", n, dict(z=0.08, x=sd * 0.62, ry=sd * 1.7), 0.18), (f"{a}+1.0", n, dict(s=0.0), 0.2)]
    return k


def dance(t, dur, many=6, r=0.62, z=1.15):
    """Notes that stay and dance around his head."""
    k, step = [], 0.42
    for i, n in enumerate(NOTES[:many]):
        for j in range(int(dur / step)):
            a = 2 * PI * i / many + 0.55 * j
            c = dict(x=r * math.cos(a), y=0.22 * math.sin(a), z=z + 0.16 * math.sin(1.9 * a + i), ry=0.35 * math.sin(2.3 * j + i))
            k += thing(t, n, c["x"], c["y"], 0.0, 1.35, c["z"]) if j == 0 else [(f"{t}+{step * (j - 1) + 0.02:.2f}", n, c, step)]
    return k


EP = dict(
    slug="ears", title="THE FIRST WORD HE HEARD", ref="Mark 7",
    verse=["\u201cHe maketh both the deaf to hear,", "and the dumb to speak.\u201d"],
    verse_ref="MARK 7:37 (KJV)",
    vo=dict(
        text=("Listen. That's everything he could hear.\n"
              "He couldn't hear. And he couldn't talk very well. And some people brought him to Jesus. \"Please. Put your hand on him.\"\n"
              "And there was a big crowd. But Jesus took him to the side, away from everybody. Just the two of them.\n"
              "And how do you talk to a man who can't hear you? You use your hands.\n"
              "So he touched his ears. And he touched his tongue. And he looked up to heaven.\n"
              "And he said one word. \"Ephphatha.\" That means... \"Be opened.\"\n"
              "And maybe that was the first word that he ever heard.\n"
              "And he could hear! And he could talk! And everybody understood him!\n"
              "And Jesus told them, \"Don't tell anybody.\" So of course, they told everybody.\n"
              "What was the first thing that you heard today?"),
        beats=["Listen. That's everything he", "He couldn't hear. And", "And there was a", "And how do you", "So he touched his", "And he said one", "And maybe that was", "And he could hear!", "And Jesus told them,", "What was the first"],
        marks={"every": "That's everything", "talk": "And he couldn't talk", "brought": "And some people", "please": "\"Please.", "but": "But Jesus took", "two": "Just the two", "hands": "You use your hands", "ear": "So he touched", "tongue": "And he touched his tongue", "up": "And he looked up", "one": "And he said one", "eph": "\"Ephphatha", "means": "That means", "open": "\"Be opened", "first": "the first word", "could": "And he could talk", "under": "And everybody understood", "dont": "\"Don't tell", "course": "So of course", "today": "that you heard today"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:open"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:open-0.12", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:eph-0.05", "m:means-0.10", "EPHPHATHA"), ("m:open-0.05", "b6-0.25", "BE OPENED")],
    flash=[("m:open+0.05", 0.12, 0.60, 0.45)],
    clip_ok=[(n, "*") for n in THINGS + ("hA", "hB", "ol", "rk")],
    near={("man", "jes"): 0.46},
    touch=[("man", "jes"), ("f1", "man"), ("f2", "man")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        man=dict(preset="man4", robe=(0.30, 0.48, 0.34), hair=(0.16, 0.10, 0.06), beard=False, brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), f1=dict(preset="man1", s=0.0), f2=dict(preset="man3", robe=(0.42, 0.48, 0.34), hair=(0.32, 0.18, 0.10), s=0.0),
        w1=dict(preset="woman1", s=0.0), m1=dict(preset="man2", s=0.0), m2=dict(preset="man4", robe=(0.36, 0.48, 0.56), s=0.0), g1=dict(preset="girl", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), ol=dict(kind="olive", vis=0.0), rk=dict(kind="rocks", vis=0.0), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 5)), s=0.76, gap=0.50)), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.62, r1=0.26, power=46.0, a=0.10)),
        roo=dict(kind="rooster", vis=0.0), heartA=dict(kind="heart", vis=0.0), **{n: dict(kind="note", vis=0.0, args=dict(two=i % 3 == 1)) for i, n in enumerate(NOTES)}, fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # that's everything he could hear
        *place("0", "town", "man", things=("folk",) + NOTES), *town("0"), *who("0", "man", 0.0, -0.20, 0.0, s=1.0), *thing("0", "folk", 0.0, 0.95), ("0.02", "folk", dict(look=1.3), 0.05), *[("0.0", n, dict(s=0.0), 0.02) for n in NOTES], *bounce("0.15", 0.50, 6), ("m:every+0.0", "man", dict(head=(0, 0, 0.45)), 0.4), ("m:every+0.9", "man", dict(head=(0, 0, -0.45)), 0.5),
        # some people brought him to Jesus
        *place("b1-0.10", "town", "man"), *town("b1-0.10"), *who("b1-0.10", "man", 0.0, 0.0, 0.0, s=1.0, arms=(-2.45, -0.05)), ("b1+1.0", "man", dict(arms=(-0.5, 0.7), sad=0.6), 0.35), ("m:talk+0.3", "man", dict(armL=(-1.96, -0.33)), 0.3), *shake("m:talk+0.8", "man", 3, 0.25, 0.13),
        *place("m:brought-0.12", "town", "man", "f1", "f2", "jes"), *town("m:brought-0.12"), *who("m:brought-0.12", "jes", 0.72, 0.05, -PI2 + 0.35), *who("m:brought-0.12", "man", -0.95, 0.0, PI2 - 0.35), *who("m:brought-0.12", "f1", -1.60, 0.20, PI2 - 0.3, armL=(-1.1, 0.0)), *who("m:brought-0.12", "f2", -1.24, 0.75, PI2 - 0.45, armR=(-1.1, 0.0)), ("m:brought-0.05", "man", dict(x=-0.12), 1.6), ("m:brought-0.05", "f1", dict(x=-0.80), 1.6), ("m:brought-0.05", "f2", dict(x=-0.48), 1.6), ("m:please-0.05", "f1", dict(arms="pray"), 0.3), ("m:please+0.4", "jes", dict(armL=(-1.0, 0.3)), 0.35),
        # away from everybody
        *place("b2-0.10", "town", "man", "jes", things=("folk",)), *town("b2-0.10"), *thing("b2-0.10", "folk", 0.0, 0.85), ("b2+0.0", "folk", dict(look=0.9), 0.1), *who("b2-0.10", "man", 0.30, 0.0, -0.3), *who("b2-0.10", "jes", -0.32, -0.05, 0.3), ("m:but+0.0", "jes", dict(armL=(-1.1, 0.25)), 0.3),
        *place("m:but+0.9", "aside", "man", "jes"), *aside("m:but+0.9"), *who("m:but+0.9", "jes", -0.15, 0.75, 0.45, armR=(-0.4, 0.6)), *who("m:but+0.9", "man", -0.70, 1.15, 0.45), ("m:but+0.95", "jes", dict(x=0.40, y=0.0), 2.0), ("m:but+0.95", "man", dict(x=-0.36, y=0.0), 2.1), ("m:two-0.1", "jes", dict(face=-0.75, armR="down"), 0.4), ("m:two-0.1", "man", dict(face=0.75), 0.4),
        # you use your hands
        *place("b3-0.10", "aside", "man", "jes"), *aside("b3-0.10"), *who("b3-0.10", "jes", 0.38, 0.0, -0.95), *who("b3-0.10", "man", -0.36, 0.0, 0.95), ("b3+0.6", "man", dict(head=(0, 0.20, 0)), 0.35), ("m:hands-0.4", "man", dict(head=(0, 0, 0)), 0.3), ("m:hands-0.15", "jes", dict(arms=(-1.75, 0.35), face=-0.45), 0.35),
        # his ears, his tongue, and up to heaven
        *place("b4-0.10", "aside", "man", "jes"), *aside("b4-0.10"), *who("b4-0.10", "man", -0.10, 0.0, 0.0, s=0.94, kneel=0.30), *who("b4-0.10", "jes", 0.50, 0.10, -1.05, s=1.10, armR=(-1.2, 0.10)), ("m:ear+0.05", "jes", dict(armR=(-1.72, -0.05), x=0.46), 0.35), ("m:ear+0.45", "man", dict(eyes=1.0), 0.25), ("m:tongue-0.1", "man", dict(eyes=0.0, face=0.5), 0.3), ("m:tongue+0.1", "jes", dict(armR=(-1.52, -0.12)), 0.3), ("m:up-0.1", "jes", dict(head=(-0.40, 0, 0), face=-0.5, arms=(-0.9, 0.6), x=0.66), 0.3), ("m:up+0.4", "man", dict(head=(-0.35, 0, 0)), 0.35),
        # Ephphatha
        *place("b5-0.10", "aside", "jes", things=("beamL",)), *aside("b5-0.10"), *who("b5-0.10", "jes", 0.0, 0.0, -0.35, head=(-0.20, 0, 0)), *thing("b5-0.10", "beamL", 0.0, 0.55, 0.0, 1.0), ("m:eph-0.05", "jes", dict(face=-0.15, head=(0, 0, 0), armL=(-1.5, 0.25)), 0.3),
        *place("m:open-0.12", "aside", "man", "jes", things=NOTES), *aside("m:open-0.12"), *who("m:open-0.12", "man", 0.0, 0.0, 0.0, s=1.05), *who("m:open-0.12", "jes", 0.92, 0.45, -0.9, joy=0.5), *[k for i, n in enumerate(NOTES) for k in thing("m:open-0.12", n, (1.2 if i % 2 else -1.2), -0.05, 0.0, 1.35, 1.0 + 0.10 * i) + [(f"m:open+{0.05 + 0.12 * i:.2f}", n, dict(x=0.24 if i % 2 else -0.24, z=1.08, s=0.35), 0.35), (f"m:open+{0.42 + 0.12 * i:.2f}", n, dict(vis=0.0), 0.02)]], ("m:open+0.35", "man", dict(z=0.07, head=(-0.08, 0, 0)), 0.15), ("m:open+0.52", "man", dict(z=0.0), 0.15),
        # the first word he ever heard
        *place("b6-0.10", "aside", "man", "jes"), *aside("b6-0.10"), *who("b6-0.10", "man", -0.34, 0.0, 0.85, arms=(-2.75, 0.12)), *who("b6-0.10", "jes", 0.38, 0.0, -0.85, joy=0.5), ("m:first+0.1", "man", dict(arms=(-1.3, 0.35), joy=0.6), 0.4),
        # he could hear! and he could talk!
        *place("b7-0.10", "town", "man", things=NOTES), *town("b7-0.10"), *who("b7-0.10", "man", 0.0, 0.0, 0.0, s=1.0, joy=1.0, arms=(-2.4, 0.5)), *dance("b7-0.10", 3.3, z=1.60), *hop("b7+0.1", "man", 5, 0.08, 0.15),
        *place("m:under-0.12", "town", "man", "f1", "w1", "m1"), *town("m:under-0.12"), *who("m:under-0.12", "man", -0.42, -0.05, PI2 - 0.6, joy=1.0, arms=(-1.2, 0.5)), *who("m:under-0.12", "f1", 0.28, 0.0, -0.9, joy=0.8), *who("m:under-0.12", "w1", 0.70, 0.40, -0.8, joy=0.8), *who("m:under-0.12", "m1", 0.10, 0.75, -0.4, joy=0.8), *nod("m:under+0.2", "f1", 3), *nod("m:under+0.4", "w1", 3), ("m:under+0.4", "man", dict(arms=(-1.6, 0.15)), 0.25),
        # don't tell anybody. so of course they told everybody
        *place("b8-0.10", "town", "jes", "f1", "m1"), *town("b8-0.10"), *who("b8-0.10", "jes", -0.45, 0.0, PI2 - 0.55), *who("b8-0.10", "f1", 0.30, 0.0, -0.75), *who("b8-0.10", "m1", 0.72, 0.45, -0.7), ("m:dont-0.05", "jes", dict(face=0.45, head=(0, 0, 0.35), armL=(-1.95, -0.42)), 0.3), *nod("m:dont+0.6", "f1", 4), *nod("m:dont+0.7", "m1", 4),
        *place("m:course-0.12", "town", "f1", "f2", "w1", "m1", "m2", "g1"), *town("m:course-0.12"), *who("m:course-0.12", "f1", -1.16, 0.0, PI2 - 0.55, joy=1.0, armL=(-1.95, -0.1)), *who("m:course-0.12", "m1", -0.58, 0.10, -PI2 + 0.2), *who("m:course-0.12", "w1", 0.00, 0.0, PI2 - 0.2), *who("m:course-0.12", "f2", 0.58, 0.10, -PI2 + 0.2), *who("m:course-0.12", "m2", 1.16, 0.0, -PI2 + 0.2), *[(f"m:course+{0.15 + 0.38 * i:.2f}", n, dict(joy=1.0, face=f, arms=(-2.75, 0.12), z=0.05), 0.2) for i, (n, f) in enumerate((("m1", 0.45), ("w1", 0.35), ("f2", 0.25), ("m2", -0.2)))], *[(f"m:course+{0.38 + 0.38 * i:.2f}", n, dict(z=0.0), 0.12) for i, n in enumerate(("m1", "w1", "f2", "m2"))],
        # what did you hear today?
        *place("b9-0.10", "town", "pip", things=("roo",)), *town("b9-0.10"), *pip("b9-0.10", -0.30, -0.25, 0.10, s=0.72), *thing("b9-0.10", "roo", 0.42, 0.05, -0.35, 1.0), ("b9+0.3", "roo", dict(look=1.0), 0.25), ("b9+1.2", "roo", dict(look=0.0), 0.3), ("b9+0.4", "pip", dict(face=0.75), 0.2), ("m:today-0.2", "pip", dict(face=0.0), 0.3), *nod("m:today+0.4", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.2, 1.00), -90, 5, 4.7, 45, 0.06),
        ("m:brought-0.12", (0.0, 0.0, 0.96), -90, 4, 3.5, 45, 0.06),
        ("b2-0.10", (-0.12, 0.2, 0.98), -90, 5, 4.7, 45, 0.05),
        ("m:but+0.9", (0.0, 0.1, 0.98), -90, 5, 4.5, 45, 0.05),
        ("b3-0.10", (0.05, 0.2, 0.96), -90, 5, 4.5, 45, 0.06),
        ("b4-0.10", (0.0, 0.0, 0.96), -90, 4, 3.6, 45, 0.06),
        ("b5-0.10", (0.18, 0.0, 1.00), -90, 3, 3.2, 45, 0.05),
        ("m:open-0.12", (0.0, 0.0, 0.98), -90, 4, 3.8, 45, 0.06),
        ("b6-0.10", (0.10, 0.0, 1.00), -90, 4, 4.0, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.96), -90, 4, 3.5, 45, 0.06),
        ("m:under-0.12", (0.0, 0.0, 0.92), -90, 5, 4.2, 45, 0.05),
        ("b8-0.10", (0.05, 0.2, 0.96), -90, 5, 4.4, 45, 0.05),
        ("m:course-0.12", (0.08, 0.1, 0.96), -90, 5, 4.2, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.98), -90, 5, 6.5, 45, 0.05),
        (None, (0.05, 0.0, 0.62), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:open+0.05", "sparkle.wav", 0.10), ("m:open+0.35", "ding.wav", 0.07), ("b7+0.0", "crowd_shout.wav", 0.05), ("m:course+0.3", "crowd_walk.wav", 0.05), ("b9+0.3", "rooster.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)

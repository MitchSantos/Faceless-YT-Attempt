"""Little Lamb Stories EP107: count the stars (Genesis 15:1-6; 21:2-3). Family-friendly: a tent, a big sky, and a baby at the end. God is only heard, and seen as light."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("tentA",), sky=(), out=())
WHO = ("abe", "sarah", "s1", "s2", "pip")
THINGS = ("starsB", "beamA", "lampG", "cam1", "cam2", "sh1", "sh2", "sh3", "babyI", "tentB", "stoolA", "fireG")
place = places(SETS, WHO, THINGS)
COUNT = ("one", "two", "three", "four", "five")


def machinery(st, t):
    c = st.state["starsB"]
    if c["vis"] > 0.5:
        T, k = st.T, 0.0
        if t < T("b1-0.12"):
            k = 99.0
        elif T("b4-0.12") <= t < T("b5-0.12"):
            k = sum(min(1.0, max(0.0, (t - T(f"m:{m}")) / 0.25)) for m in COUNT)
            k += max(0.0, t - T("m:many")) * 34.0
        else:
            k = 99.0
        st.P.bigstars_pose(st.A["starsB"]["root"], k, t, dim=0.0)


def abe(t, x, y, face, **ch):
    return who(t, "abe", x, y, face, **ch)


def tent(t, x=0.70, y=1.45, rz=-0.20, s=1.15):
    return thing(t, "tentA", x, y, rz, s)


def night(t, tentx=0.95, glow=2.4):
    return tent(t, tentx, 1.70, -0.30, 1.0) + thing(t, "starsB", 0.0, 3.0) + [(t, "fill", dict(lit=glow), 0.04)]


EP = dict(
    slug="stars", title="COUNT THE STARS", ref="Genesis 15",
    verse=["\u201cLook now toward heaven,", "and tell the stars, if thou be able", "to number them.\u201d"],
    verse_ref="GENESIS 15:5 (KJV)",
    vo=dict(
        text=("God told an old man to count the stars. Do you want to try, too?\n"
              "His name was Abram. He had a big tent, and lots of animals. And nobody to leave them to. He had no children.\n"
              "And one night, God said to him, \"Don't be afraid, Abram.\" And Abram said, \"But what can you give me? I don't have a son.\"\n"
              "And God took him outside. \"Look up at the sky. And count the stars. If you can.\"\n"
              "One. Two. Three. Four. Five... How many do you have?\n"
              "Nobody can count them all. And God said, \"That's how big your family will be.\"\n"
              "He was old. His wife was old. And they didn't have one child. Not one!\n"
              "And Abram looked up at all those stars. And he believed him.\n"
              "And years later, he held his own little boy in his arms.\n"
              "So how far did you count?"),
        beats=["God told an old", "His name was Abram.", "And one night, God", "And God took him", "One. Two. Three. Four.", "Nobody can count them", "He was old. His", "And Abram looked up", "And years later, he", "So how far did"],
        marks={"want": "Do you want", "tent": "He had a big", "animals": "and lots of", "nobody": "And nobody to", "nochild": "He had no", "night": "And one night", "afraid": "\"Don't be", "said": "And Abram said", "give": "\"But what", "son": "I don't have", "look": "\"Look up", "count": "And count the", "can": "If you can", "one": "One.", "two": "Two.", "three": "Three.", "four": "Four.", "five": "Five...", "many": "How many", "god": "And God said", "family": "your family", "wife": "His wife", "didnt": "And they didn't", "notone": "Not one!", "abram": "And Abram looked", "believed": "And he believed", "boy": "he held his", "far": "how far"},
        hold=3.6),
    music=dict(sad="b1", resolve="b3"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("b1-0.10", "story", 0.04), ("m:nobody-0.12", "dusk", 0.04), ("b2-0.10", "night", 0.04), ("b6-0.10", "story", 0.04), ("b7-0.10", "night", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "night", 0.04)],
    labels=[("m:one-0.05", "m:two-0.15", "1"), ("m:two-0.05", "m:three-0.15", "2"), ("m:three-0.05", "m:four-0.15", "3"), ("m:four-0.05", "m:five-0.15", "4"), ("m:five-0.05", "m:many-0.10", "5"), ("m:many+0.1", "b5-0.20", "HOW MANY?")],
    clip_ok=[(n, "*") for n in THINGS + ("tentA",)],
    touch=[("abe", "sarah")],
    set=dict(road=False, desert=True, hills=0, stones=1, trees=[], sun=None, clouds=[], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62, mat="sand")), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50, mat="sand")), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66, mat="sand"))]),
    cast=dict(
        abe=dict(preset="elder", robe=(0.60, 0.42, 0.24), cloth=(0.92, 0.86, 0.72), beard_col=(0.88, 0.86, 0.82), brows=True, s=0.0), sarah=dict(preset="woman1", robe=(0.52, 0.32, 0.44), cloth=(0.92, 0.84, 0.70), hair=(0.72, 0.70, 0.66), s=0.0),
        s1=dict(preset="man2", s=0.0), s2=dict(preset="man3", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tentA=dict(kind="camptent", vis=0.0, args=dict(w=2.1, h=1.75)), tentB=dict(kind="camptent", vis=0.0, args=dict(w=1.9, h=1.6, col=(0.44, 0.31, 0.22))), starsB=dict(kind="bigstars", vis=0.0, args=dict(count=130, x=2.4, z0=1.5, z1=5.4)), beamA=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.46, r1=0.20, power=46.0, a=0.10)), lampG=dict(kind="torch", vis=0.0, args=dict(power=7.0)), fireG=dict(kind="glow", vis=0.0, args=dict(power=20.0, r=0.01, count=0, size=0.5)),
        cam1=dict(kind="camel", vis=0.0), cam2=dict(kind="camel", vis=0.0), sh1=dict(kind="sheep", vis=0.0), sh2=dict(kind="sheep", vis=0.0), sh3=dict(kind="sheep", vis=0.0), babyI=dict(kind="baby", vis=0.0), stoolA=dict(kind="stool", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # God told an old man to count the stars
        *place("0", "camp", "abe", things=("starsB",)), *night("0"), *abe("0", -0.10, 0.0, PI - 0.5, head=(-0.50, 0, 0), armR=(-2.4, 0.30)), *[(f"{0.5 + 0.45 * i:.2f}", "abe", dict(armR=(-2.5 + 0.15 * (i % 2), 0.25 + 0.22 * (i % 3))), 0.3) for i in range(6)], ("m:want-0.1", "abe", dict(face=0.10, head=(-0.05, 0, 0), armR=(-2.6, 0.35), joy=0.7), 0.4),
        # his name was Abram; a big tent, lots of animals
        *place("b1-0.10", "camp", "abe"), ("b1-0.10", "fill", dict(lit=1.0), 0.04), *tent("b1-0.10", 0.10, 1.35, -0.10, 1.25), *abe("b1-0.10", -0.30, -0.10, 0.10, joy=0.5), ("m:tent-0.1", "abe", dict(armL=(-1.3, 0.8)), 0.35),
        *place("m:animals-0.12", "camp", "s1", things=("cam1", "cam2", "sh1", "sh2", "sh3")), *tent("m:animals-0.12", 0.0, 2.6, -0.10, 1.2), *thing("m:animals-0.12", "cam1", -0.72, 1.05, 0.35, 0.95), *thing("m:animals-0.12", "cam2", 0.62, 1.20, -0.30, 0.95), *thing("m:animals-0.12", "sh1", -0.42, -0.10, 0.4, 0.9), *thing("m:animals-0.12", "sh2", 0.34, 0.05, -0.5, 0.9), *thing("m:animals-0.12", "sh3", 0.78, -0.35, -0.2, 0.9), *who("m:animals-0.12", "s1", -0.80, 0.35, 0.5, s=0.84), *hop("m:animals+0.2", "sh2", 2, 0.05, 0.14),
        *place("m:nobody-0.12", "camp", "abe", "sarah"), *tent("m:nobody-0.12", 0.0, 1.45, 0.0, 1.25), *abe("m:nobody-0.12", -0.36, 0.0, PI2 - 0.55, sad=0.5), *who("m:nobody-0.12", "sarah", 0.42, 0.02, -PI2 + 0.55, s=0.88, sad=0.5), ("m:nochild-0.1", "abe", dict(face=0.15, head=(0.3, 0, 0), sad=0.9), 0.4), ("m:nochild+0.1", "sarah", dict(face=-0.15, head=(0.3, 0, 0), sad=0.9), 0.4),
        # one night, God spoke
        *place("b2-0.10", "camp", "abe", things=("beamA", "lampG", "stoolA")), ("b2-0.10", "fill", dict(lit=2.0), 0.04), *tent("b2-0.10", 0.0, 1.05, 0.0, 1.35), *thing("b2-0.10", "stoolA", -0.05, 0.12, 0.0, 1.0), *abe("b2-0.10", -0.05, 0.08, 0.10, kneel=0.60, z=0.10, head=(0.25, 0, 0), sad=0.4), *thing("b2-0.10", "beamA", 0.66, 0.10, 0.0, 0.02), ("b2-0.05", "lampG", dict(vis=0.0), 0.04), ("m:afraid-0.6", "beamA", dict(s=1.0), 0.5), ("m:afraid-0.3", "abe", dict(head=(-0.25, 0, 0.65), arms=(-1.2, 0.7)), 0.3), ("m:afraid+1.2", "abe", dict(arms=(-0.5, 0.3)), 0.5),
        *place("m:said-0.12", "camp", "abe", things=("beamA", "stoolA")), *tent("m:said-0.12", 0.0, 1.05, 0.0, 1.35), *thing("m:said-0.12", "stoolA", -0.05, 0.12, 0.0, 1.0), *abe("m:said-0.12", -0.05, 0.08, 0.10, kneel=0.60, z=0.10, head=(-0.25, 0, 0.6)), *thing("m:said-0.12", "beamA", 0.66, 0.10, 0.0, 1.0), ("m:give-0.1", "abe", dict(arms=(-0.95, 0.60)), 0.35), ("m:son-0.1", "abe", dict(sad=1.0, head=(0.20, 0, 0), arms=(-1.15, -0.40)), 0.4), *shake("m:son+0.35", "abe", 4, 0.18, 0.14),
        # God took him outside
        *place("b3-0.10", "camp", "abe", things=("starsB",)), *night("b3-0.10", 0.55), *abe("b3-0.10", 0.55, 0.95, 0.0), *run("b3+0.0", "abe", 0.55, 0.95, -0.15, -0.10, 1.4, 0.04, 0.22), ("m:look-0.1", "abe", dict(head=(-0.55, 0, 0), face=PI - 0.4), 0.6), ("m:count-0.1", "abe", dict(armR=(-2.5, 0.25)), 0.4), *[(f"m:count+{0.35 + 0.35 * i:.2f}", "abe", dict(armR=(-2.6 + 0.2 * (i % 2), 0.15 + 0.25 * (i % 2))), 0.25) for i in range(4)],
        # one, two, three, four, five
        *place("b4-0.10", "sky", things=("starsB",)), *thing("b4-0.10", "starsB", 0.0, 3.0), ("b4-0.10", "tentA", dict(vis=0.0), 0.04),
        # nobody can count them all
        *place("b5-0.10", "camp", "abe", things=("starsB",)), *night("b5-0.10"), *abe("b5-0.10", -0.05, -0.10, 0.0, arms=(-2.0, 0.9), head=(-0.2, 0, 0)), *shake("b5+0.2", "abe", 5, 0.3, 0.13), ("m:god-0.1", "abe", dict(face=PI - 0.45, arms=(-0.4, 0.3), head=(-0.50, 0, 0)), 0.5),
        *place("m:family-0.55", "sky", "abe", things=("starsB",)), *thing("m:family-0.55", "starsB", 0.0, 3.0), *abe("m:family-0.55", 0.0, 0.0, PI, s=0.92, head=(-0.50, 0, 0), arms=(-0.5, 0.5)), ("m:family+0.1", "abe", dict(arms=(-1.6, 1.2)), 0.7),
        # he was old, his wife was old
        *place("b6-0.10", "camp", "abe"), ("b6-0.10", "fill", dict(lit=1.0), 0.04), *tent("b6-0.10", 0.0, 1.45, 0.0, 1.25), *abe("b6-0.10", 0.0, 0.0, 0.0, lean=-0.18, armR=(-0.8, -0.35), head=(0.05, 0, 0)), *nod("b6+0.3", "abe", 2),
        *place("m:wife-0.12", "camp", "abe", "sarah"), *tent("m:wife-0.12", 0.0, 1.45, 0.0, 1.25), *abe("m:wife-0.12", -0.40, 0.0, 0.15), *who("m:wife-0.12", "sarah", 0.42, 0.0, -0.10, s=0.88, lean=-0.18, armL=(-0.8, -0.35)), ("m:didnt-0.1", "abe", dict(face=PI2 - 0.6, sad=0.7), 0.4), ("m:didnt+0.1", "sarah", dict(face=-PI2 + 0.6, sad=0.7, lean=0.0, armL="down"), 0.4), ("m:notone-0.1", "abe", dict(arms=(-0.9, 0.85), face=0.2), 0.3), *shake("m:notone+0.05", "sarah", 4, 0.24, 0.13),
        # and he believed him
        *place("b7-0.10", "camp", "abe", things=("starsB",)), *night("b7-0.10"), *abe("b7-0.10", -0.05, -0.10, PI - 0.45, head=(-0.50, 0, 0)), ("m:abram+1.6", "abe", dict(arms=(-1.1, 0.7)), 0.6), ("m:believed-0.1", "abe", dict(face=0.10, head=(-0.10, 0, 0), joy=0.9, armR=(-1.25, -0.40), armL=(-1.25, -0.40)), 0.5),
        # his own little boy in his arms
        *place("b8-0.10", "camp", "abe", "sarah", things=("babyI",)), ("b8-0.10", "fill", dict(lit=1.0), 0.04), *tent("b8-0.10", 0.0, 1.45, 0.0, 1.25), *abe("b8-0.10", -0.26, 0.0, 0.25, joy=1.0, arms=(-1.10, -0.20), head=(0.15, 0, 0)), *thing("b8-0.10", "babyI", 0.0, -0.36, 0.0, 0.9, 0.62, hold="abe.robe"), *who("b8-0.10", "sarah", 0.52, 0.10, -PI2 + 0.7, s=0.88, joy=1.0, arms="pray"), ("m:boy+0.2", "sarah", dict(armR=(-1.3, 0.05)), 0.4), *[(f"b8+{0.4 + 0.5 * i:.2f}", "abe", dict(face=0.32 if i % 2 else 0.12), 0.48) for i in range(8)],
        # so how far did you count?
        *place("b9-0.10", "camp", "pip", things=("starsB",)), *night("b9-0.10"), *pip("b9-0.10", -0.05, -0.55, PI - 0.6, s=0.84, head=(-0.30, 0, 0)), ("b9+0.7", "pip", dict(face=0.05, head=(0, 0, 0)), 0.4), *nod("m:far-0.05", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.05, 0.3, 1.18), -90, 0, 4.9, 45, 0.08),
        ("m:animals-0.12", (0.0, 0.2, 0.98), -90, 4, 4.4, 45, 0.06),
        ("m:nobody-0.12", (0.0, 0.2, 0.82), -90, 8, 5.2, 45, 0.06),
        ("b2-0.10", (0.02, 0.0, 0.88), -90, 4, 4.0, 45, 0.08),
        ("m:said-0.12", (0.0, 0.1, 0.92), -90, 3, 4.1, 45, 0.06),
        ("b3-0.10", (0.0, 0.1, 0.80), -90, 3, 3.1, 45, 0.08),
        ("b4-0.10", (0.05, 0.3, 1.20), -90, -1, 5.0, 45, 0.06),
        ("b5-0.10", (0.0, 3.0, 2.55), -90, 0, 4.9, 45, 0.04),
        ("m:family-0.55", (0.02, 0.2, 1.05), -90, 1, 4.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.6, 1.70), -90, -3, 5.6, 45, -0.06),
        ("m:wife-0.12", (0.0, 0.0, 0.92), -90, 4, 3.6, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.90), -90, 4, 4.0, 45, 0.06),
        ("b8-0.10", (0.05, 0.2, 1.10), -90, 0, 4.6, 45, 0.08),
        ("b9-0.10", (0.10, 0.0, 0.88), -90, 4, 4.0, 45, 0.08),
        (None, (0.05, 0.2, 0.70), -90, 3, 4.1, 45, 0.08),
    ],
    sfx=[*[(f"m:{k}", "ding.wav", 0.06) for k in COUNT], ("m:many+0.2", "sparkle.wav", 0.09), ("m:afraid-0.6", "sparkle.wav", 0.05), ("m:family-0.4", "sparkle.wav", 0.06), ("b8+0.1", "ding.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

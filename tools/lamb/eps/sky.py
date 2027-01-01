"""Little Lamb Stories EP141: staring at the sky (Acts 1:6-14). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(hill=("mnd", "ol"), town=("hA", "hB"), out=())
WHO = ("jes", "pet", "jon", "mar", "tho", "w1", "w2", "a1", "a2", "c1", "pip")
THINGS = ("cl1", "cl2", "earth", "gl", "heartA", "beamL")
place = places(SETS, WHO, THINGS)
FR = (("pet", -0.74, 0.05, 0.25), ("mar", -0.28, 0.40, 0.10), ("jon", 0.28, 0.40, -0.10), ("tho", 0.74, 0.05, -0.25))


def machinery(st, t):
    if st.state["earth"]["vis"] > 0.5:
        st.A["earth"]["root"].rotation_euler.z = 0.7 * t


def hill(t):
    return thing(t, "mnd", 0.0, 2.2, 0.0, 1.0, -0.05) + thing(t, "ol", 1.40, 2.4, 0.0, 1.2)


def town(t):
    return thing(t, "hA", -1.25, 2.4, 0.24, 1.40) + thing(t, "hB", 1.35, 2.7, -0.26, 1.35)


def friends(t, dx=0.0, dy=0.0, k=1.0, **ch):
    return [q for n, x, y, f in FR for q in who(t, n, dx + x * k, dy + y, f, **ch)]


UP = dict(head=(-0.42, 0, 0))


EP = dict(
    slug="sky", title="STARING AT THE SKY", ref="Acts 1",
    verse=["\u201cYe men of Galilee, why", "stand ye gazing", "up into heaven?\u201d"],
    verse_ref="ACTS 1:11 (KJV)",
    vo=dict(
        text=("They just stood there. Staring at the sky.\n"
              "Jesus was alive again. And for forty days, he was with his friends.\n"
              "And then, on top of a hill, he told them, \"Go and tell everybody about me. Here. And next door. And all the way to the end of the world.\"\n"
              "And right in front of their eyes, he went up. And a cloud came. And they couldn't see him any more.\n"
              "And they kept looking. And looking. And looking.\n"
              "And then, there were two men in white, standing right next to them. \"Why are you standing there, looking at the sky?\"\n"
              "\"He's coming back. The same way that you saw him go.\"\n"
              "So they went back down the hill. And they told people. And those people told people. And that's how it got to you.\n"
              "So who told you?"),
        beats=["They just stood there.", "Jesus was alive again.", "And then, on top", "And right in front", "And they kept looking.", "And then, there were", "\"He's coming back. The", "So they went back", "So who told you?"],
        marks={"star": "Staring", "days": "And for forty", "go": "\"Go and tell", "here": "Here.", "next": "And next door", "end": "And all the way", "went": "he went up", "cloud": "And a cloud", "see": "And they couldn't", "l1": "And looking.", "l2": "And looking. And looking.", "white": "there were two", "why": "\"Why are you", "back": "\"He's coming", "same": "The same way", "told": "And they told", "those": "And those people", "you": "And that's how", "who": "who told you"},
        hold=3.6),
    music=dict(sad="m:see", resolve="b6"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "morning", 0.04), ("b4-0.10", "story", 0.04), ("b5-0.10", "morning", 0.04), ("b7-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("mnd", "ol", "hA", "hB")],
    touch=[("pet", "mar"), ("mar", "jon"), ("jon", "tho"), ("jes", "mar"), ("jes", "jon"), ("jes", "pet"), ("jes", "tho"), ("a1", "pet"), ("a2", "tho"), ("w1", "w2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jes=dict(preset="jesus", s=0.0), pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), jon=dict(preset="man4", robe=(0.30, 0.46, 0.50), beard=False, brows=True, s=0.0), mar=dict(preset="woman2", brows=True, s=0.0), tho=dict(preset="man4", robe=(0.36, 0.46, 0.26), hair=(0.30, 0.18, 0.10), brows=True, s=0.0), w1=dict(preset="woman1", robe=(0.56, 0.22, 0.18), s=0.0), w2=dict(preset="elder", robe=(0.44, 0.30, 0.44), s=0.0), c1=dict(preset="girl", h=0.72, s=0.0),
        a1=dict(preset="man4", robe=(0.95, 0.93, 0.88), hair=(0.34, 0.20, 0.10), beard=False, sash="gold", s=0.0), a2=dict(preset="man4", robe=(0.95, 0.93, 0.88), hair=(0.16, 0.10, 0.07), beard=False, sash="gold", skin=(0.40, 0.25, 0.16), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        mnd=dict(kind="mound", vis=0.0, args=dict(w=2.6, d=1.5, h=0.75)), ol=dict(kind="olive", vis=0.0), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), cl1=dict(kind="cloud", vis=0.0), cl2=dict(kind="cloud", vis=0.0), earth=dict(kind="globe", vis=0.0), heartA=dict(kind="heart", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=12.0, r=0.55, count=50, size=0.4)), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.62, r1=0.26, power=46.0, a=0.10)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # they just stood there, staring at the sky
        *place("0", "hill", "pet", "mar", "jon", "tho", things=("cl1",)), *hill("0"), *friends("0", 0.0, 0.0, 1.0, **UP), *thing("0", "cl1", 0.15, 2.6, 0.0, 0.8, 2.55), ("m:star+0.2", "pet", dict(armL=(-2.35, -0.15)), 0.4), ("m:star+0.7", "tho", dict(head=(-0.48, 0.10, 0)), 0.4),
        # Jesus was alive again
        *place("b1-0.10", "town", "jes", "pet", "mar", "jon", "tho"), *town("b1-0.10"), *who("b1-0.10", "jes", 0.0, 0.0, 0.0, joy=0.6, arms=(-0.7, 0.8)), *who("b1-0.10", "pet", -0.70, 0.10, 0.9, joy=1.0, armL=(-2.3, 0.4), armR=(-1.0, 0.25)), *who("b1-0.10", "mar", -0.40, 0.62, 0.4, joy=1.0), *who("b1-0.10", "jon", 0.42, 0.62, -0.4, joy=1.0), *who("b1-0.10", "tho", 0.72, 0.10, -0.9, joy=1.0, armR=(-2.3, 0.4), armL=(-1.0, 0.25)), *hop("b1+0.1", "pet", 4, 0.08, 0.16), ("m:days+0.0", "jes", dict(face=0.5, armL=(-1.3, 0.2)), 0.4), ("m:days+1.6", "jes", dict(face=-0.5, armL=(-0.7, 0.5), armR=(-1.3, 0.2)), 0.4),
        # go and tell everybody about me
        *place("b2-0.10", "hill", "jes", "pet", "mar", "jon", "tho"), *hill("b2-0.10"), *who("b2-0.10", "jes", 0.0, 0.62, 0.0), *who("b2-0.10", "pet", -0.80, 0.15, PI - 0.9), *who("b2-0.10", "mar", -0.86, 0.75, PI2 - 0.2), *who("b2-0.10", "jon", 0.86, 0.75, -PI2 + 0.2), *who("b2-0.10", "tho", 0.80, 0.15, PI + 0.9), ("b2+0.6", "jes", dict(arms=(-0.7, 0.8)), 0.35), ("m:go-0.1", "jes", dict(arms=(-1.5, 0.9), joy=0.4), 0.35),
        *place("m:here-0.12", "hill", "jes", things=()), *hill("m:here-0.12"), *who("m:here-0.12", "jes", -0.15, 0.05, 0.0, s=1.0, armL=(-0.7, 0.05), head=(0.2, 0, 0)), ("m:next-0.1", "jes", dict(armL=(-1.4, 0.7), head=(0, 0, 0.6)), 0.3), *thing("m:end-0.05", "earth", 0.42, -0.10, 0.0, 0.05, 1.05), ("m:end+0.0", "earth", dict(s=1.15), 0.3), ("m:end-0.05", "jes", dict(armL=(-1.9, 0.45), head=(-0.08, 0, 0.5)), 0.35),
        # he went up, and a cloud came
        *place("b3-0.10", "hill", "jes", "pet", "mar", "jon", "tho", things=("gl",)), *hill("b3-0.10"), *who("b3-0.10", "jes", 0.0, 0.50, 0.0, arms=(-0.9, 0.9)), *thing("b3-0.10", "gl", 0.0, 0.35, 0.0, 1.0, 0.70), *who("b3-0.10", "pet", -0.66, 0.0, PI - 0.85), *who("b3-0.10", "mar", -1.15, 0.45, PI - 0.95), *who("b3-0.10", "jon", 1.15, 0.45, PI + 0.95), *who("b3-0.10", "tho", 0.66, 0.0, PI + 0.85), ("m:went-0.1", "jes", dict(z=3.1), 3.5), ("m:went-0.1", "gl", dict(z=2.85), 4.0), *[(f"m:went+{0.3 + 0.1 * i:.2f}", n, dict(head=(-0.40, 0, 0)), 1.6) for i, n in enumerate(("pet", "mar", "jon", "tho"))], *thing("m:cloud-0.4", "cl1", -2.4, 0.15, 0.0, 1.25, 2.95), *thing("m:cloud-0.4", "cl2", 2.4, 0.10, 0.0, 1.15, 3.25), ("m:cloud-0.35", "cl1", dict(x=-0.22), 1.5), ("m:cloud-0.35", "cl2", dict(x=0.22), 1.5), ("m:see-0.45", "jes", dict(vis=0.0), 0.02), ("m:see-0.3", "gl", dict(s=0.0), 0.5),
        # and they kept looking. And looking. And looking.
        *place("b4-0.10", "hill", "pet", "mar", "jon", "tho", things=("cl1",)), *hill("b4-0.10"), *friends("b4-0.10", 0.0, 0.0, 1.0, **UP), *thing("b4-0.10", "cl1", 0.15, 2.6, 0.0, 0.8, 2.55), ("b4+0.0", "cl1", dict(x=0.35), 5.0),
        *place("m:l1-0.12", "hill", "pet"), *hill("m:l1-0.12"), *who("m:l1-0.12", "pet", 0.0, 0.0, 0.15, s=1.10, **UP), ("m:l1+0.1", "pet", dict(armL=(-2.35, -0.15)), 0.3),
        *place("m:l2+1.05", "hill", "tho"), *hill("m:l2+1.05"), *who("m:l2+1.05", "tho", 0.0, 0.0, -0.15, s=1.10, **UP), ("m:l2+1.4", "tho", dict(head=(-0.42, 0.14, 0)), 0.4), ("m:l2+2.0", "tho", dict(head=(-0.42, -0.14, 0)), 0.4),
        # two men in white, standing right next to them
        *place("b5-0.10", "hill", "pet", "mar", "jon", "tho"), *hill("b5-0.10"), *friends("b5-0.10", 0.0, 0.0, 0.86, **UP), *who("m:white+0.0", "a1", -1.14, -0.15, 0.55), *who("m:white+0.0", "a2", 1.14, -0.15, -0.55), ("m:white+0.9", "a1", dict(head=(-0.38, 0, 0)), 0.4), ("m:white+1.1", "a2", dict(head=(-0.38, 0, 0)), 0.4), ("m:why-0.5", "a1", dict(head=(0, 0, 0)), 0.3), ("m:why-0.05", "a1", dict(armL=(-1.3, 0.2)), 0.3), ("m:why+0.5", "pet", dict(head=(0, 0, 0), face=-0.75), 0.25), ("m:why+0.6", "mar", dict(head=(0, 0, 0), face=-0.75), 0.25), ("m:why+0.8", "jon", dict(head=(0, 0, 0), face=0.6), 0.25), ("m:why+0.9", "tho", dict(head=(0, 0, 0), face=0.75), 0.25),
        # he's coming back
        *place("b6-0.10", "hill", "a1", "a2", things=("cl1",)), *hill("b6-0.10"), *thing("b6-0.10", "cl1", 0.0, 2.6, 0.0, 0.8, 2.45), *who("b6-0.10", "a1", -0.40, 0.0, 0.2, joy=0.6), *who("b6-0.10", "a2", 0.42, 0.10, -0.2, joy=0.6), ("m:back+0.0", "a1", dict(armL=(-2.6, 0.15), head=(-0.15, 0, 0)), 0.35), ("m:same+0.0", "a2", dict(armR=(-2.6, 0.15), head=(-0.15, 0, 0)), 0.35),
        # so they went back down, and they told people, and those people told people
        *place("b7-0.10", "hill", "pet", "mar", "jon", "tho"), *hill("b7-0.10"), *[k for i, (n, x, y) in enumerate((("pet", 0.10, 0.0), ("mar", -0.45, 0.25), ("jon", -0.95, 0.0), ("tho", -1.45, 0.25))) for k in who("b7-0.10", n, x - 0.4, y, PI2 - 0.35, joy=0.8) + [("b7-0.05", n, dict(x=x + 0.9), 2.4)]],
        *place("m:told-0.12", "town", "pet", "w1", "w2"), *town("m:told-0.12"), *who("m:told-0.12", "pet", -0.66, 0.0, PI2 - 0.55, arms=(-1.2, 0.5), joy=0.8), *who("m:told-0.12", "w1", 0.05, 0.10, -PI2 + 0.55), *who("m:told-0.12", "w2", 0.82, 0.10, 0.0), ("m:those-0.1", "w1", dict(face=PI2 - 0.55, arms=(-1.1, 0.35), joy=0.8), 0.3), ("m:those+0.1", "w2", dict(face=-PI2 + 0.6), 0.3), ("m:those+0.9", "w2", dict(joy=0.8, arms=(-0.8, 0.5)), 0.3),
        *place("m:you-0.12", "town", "w2", "c1"), *town("m:you-0.12"), *who("m:you-0.12", "w2", -0.36, 0.10, PI2 - 0.55, head=(0.2, 0, 0), arms=(-1.1, 0.4), joy=0.8), *who("m:you-0.12", "c1", 0.36, 0.0, -PI2 + 0.55, head=(-0.12, 0, 0)), ("m:you+0.7", "c1", dict(face=0.0, head=(0, 0, 0), joy=1.0, armL=(-1.55, 0.25)), 0.3),
        # so who told you?
        *place("b8-0.10", "town", "pip"), *town("b8-0.10"), *pip("b8-0.10", 0.0, -0.30, 0.6, s=0.75), ("m:who-0.1", "pip", dict(face=0.0), 0.25), *hop("m:who+0.3", "pip", 2, 0.10, 0.16),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 1.10), -90, 5, 5.0, 45, 0.06),
        ("b2-0.10", (0.0, 0.2, 0.96), -90, 7, 5.0, 45, 0.05),
        ("m:here-0.12", (0.0, 0.3, 0.98), -90, 9, 5.4, 45, 0.05),
        ("b3-0.10", (0.05, 0.0, 0.98), -90, 5, 4.0, 45, 0.05),
        ("b4-0.10", (0.0, 0.4, 1.45), -90, 2, 6.2, 45, 0.04),
        ("m:l1-0.12", (0.0, 0.1, 1.16), -90, 4, 5.2, 45, 0.05),
        ("m:l2+1.05", (0.0, 0.0, 1.00), -90, 2, 3.3, 45, 0.04),
        ("b5-0.10", (0.0, 0.0, 1.06), -90, 2, 2.8, 45, 0.04),
        ("b6-0.10", (0.0, 0.1, 0.98), -90, 6, 6.4, 45, 0.05),
        ("b7-0.10", (0.0, 0.1, 1.20), -90, 4, 4.8, 45, 0.05),
        ("m:told-0.12", (0.0, 0.1, 0.92), -90, 7, 5.0, 45, 0.05),
        ("m:you-0.12", (0.05, 0.1, 0.92), -90, 6, 4.6, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.86), -90, 5, 3.8, 45, 0.05),
        (None, (0.0, 0.0, 0.62), -90, 7, 4.0, 45, 0.06),
    ],
    sfx=[("m:end+0.0", "ding.wav", 0.05), ("m:went-0.1", "sparkle.wav", 0.09), ("m:white+0.0", "sparkle.wav", 0.08), ("m:back+0.0", "ding.wav", 0.04), ("m:you+0.7", "ding.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

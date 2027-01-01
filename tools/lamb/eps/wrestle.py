"""Little Lamb Stories EP159: Jacob wrestles until the morning (Genesis 32:22-31). Family-friendly: a dusty tumble, nobody hurt but one hip."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
from math import cos, sin
SETS = dict(bank=("rkA", "rkB"), camp=("tnA",), out=())
WHO = ("jac", "str", "esa", "pip")
THINGS = ("tus", "moonA", "strs", "lgt", "firA", "bbl", "sunb", "gl", "wJ", "wI", "stf", "beamL", "pf")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["tus"]["vis"] > 0.5:
        st.P.scuffle_pose(st.A["tus"]["root"], t)


def bank(t):
    return thing(t, "rkA", -1.40, 2.0, 0.4, 1.2) + thing(t, "rkB", 1.45, 2.3, 2.0, 1.3)


def night(t, k=0.85):
    return thing(t, "moonA", 0.70, 5.0, 0.0, 0.8, 2.80) + thing(t, "strs", 0.0, 5.2) + thing(t, "lgt", 0.25, -1.5, 0.0, k, 1.75)


def grip(t, x=0.0, k=0.25, s=0.94):
    """The two hold on to each other, arm in arm."""
    return who(t, "jac", x - k, 0.0, PI2 - 0.12, s=s, lean=0.16, arms=(-1.35, 0.28)) + who(t, "str", x + k, 0.0, -PI2 + 0.12, s=s, lean=0.16, arms=(-1.35, 0.28))


def rock(t, n, dt=0.34, k=0.10):
    """They push each other to and fro."""
    return [(f"{t}+{i * dt:.2f}", w, dict(x=x + (k if i % 2 else -k), rz=0.05 if i % 2 else -0.05), dt * 0.9) for i in range(n) for w, x in (("jac", -0.25), ("str", 0.25))]


def swirl(t, d):
    """Dust that turns round their feet."""
    return thing(t, "pf", 0.0, 0.05, 0.0, 1.5, 0.0) + [(f"{t}+0.05", "pf", dict(rz=5.0 * d), d)]


EP = dict(
    slug="wrestle", title="HE WOULDN'T LET GO", ref="Genesis 32",
    verse=["\u201cAnd he said, Let me go, for the day", "breaketh. And he said, I will not let", "thee go, except thou bless me.\u201d"],
    verse_ref="GENESIS 32:26 (KJV)",
    vo=dict(
        text=("He wrestled with a stranger all night long. And he wouldn't let go.\n"
              "Jacob was scared. The next day, he had to meet his brother. And he had tricked him, years ago.\n"
              "And he was all alone, in the dark. And somebody came. And they wrestled.\n"
              "All night! Up, and down, and around, and around.\n"
              "And just before the morning, the stranger touched his hip. And... ow.\n"
              "\"Let me go,\" he said. \"The sun is coming up.\"\n"
              "But Jacob held on. \"I won't let you go, until you bless me!\"\n"
              "So he blessed him. And he gave him a new name. \"You're not Jacob any more. Your name is Israel.\"\n"
              "And the sun came up. And Jacob walked away, with a limp. And he said, \"I saw God face to face. And I'm still here.\"\n"
              "So what's the one thing... that you won't let go of?"),
        beats=["He wrestled with a", "Jacob was scared. The", "And he was all", "All night! Up, and", "And just before the", "\"Let me go,\" he", "But Jacob held on.", "So he blessed him.", "And the sun came", "So what's the one"],
        marks={"let": "And he wouldn't", "next": "The next day", "trick": "And he had tricked", "alone": "And he was all alone", "some": "And somebody came", "wres": "And they wrestled", "all": "All night", "up": "Up, and down", "round": "and around, and", "just": "And just before", "hip": "touched his hip", "ow": "ow.", "go": "\"Let me go", "sun": "\"The sun is", "held": "But Jacob held", "wont": "\"I won't let", "bless": "So he blessed", "gave": "And he gave him", "not": "\"You're not Jacob", "isr": "Your name is Israel", "rise": "And the sun came", "limp": "with a limp", "saw": "\"I saw God", "here": "And I'm still", "what": "So what's the one", "that": "that you won't let"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:bless"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("b1-0.10", "dusk", 0.04), ("b2-0.10", "night", 0.04), ("b4-0.10", "firstlight", 0.04), ("b7-0.10", "firstlight", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB", "tnA")],
    touch=[("jac", "str"), ("jac", "pip")], near={("jac", "str"): 0.40},
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jac=dict(preset="man4", robe=(0.22, 0.44, 0.44), hair=(0.20, 0.12, 0.07), skin=(0.64, 0.44, 0.30), brows=True, s=0.0), str=dict(preset="man4", robe=(0.90, 0.86, 0.76), hair=(0.30, 0.19, 0.11), beard=False, brows=True, sash="gold", s=0.0), esa=dict(preset="man4", robe=(0.60, 0.34, 0.18), hair=(0.55, 0.19, 0.08), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), tnA=dict(kind="tent", vis=0.0),
        tus=dict(kind="tussle", vis=0.0, args=dict(cols=((0.22, 0.44, 0.44), (0.90, 0.86, 0.76)))), moonA=dict(kind="moon", vis=0.0), strs=dict(kind="stars", vis=0.0), lgt=dict(kind="glow", vis=0.0, args=dict(power=24.0, r=0.01, count=0, size=0.8)), firA=dict(kind="fire", vis=0.0), bbl=dict(kind="cloud", vis=0.0), sunb=dict(kind="sunball", vis=0.0), gl=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.6, count=80, size=0.4)), wJ=dict(kind="word", vis=0.0, args=dict(text="JACOB", size=0.27, col=(0.30, 0.22, 0.18), glow=0.05)), wI=dict(kind="word", vis=0.0, args=dict(text="ISRAEL", size=0.30, col=(0.07, 0.26, 0.46), glow=0.05)), stf=dict(kind="staff", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=22.0, a=0.07)), pf=dict(kind="dustswirl", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he wrestled with a stranger all night long
        *place("0", "bank", "jac", "str", things=("moonA", "strs", "lgt")), *bank("0"), *night("0", 1.0), *grip("0", s=1.0), *rock("0", 9), ("m:let-0.05", "jac", dict(arms=(-1.45, 0.10), lean=0.24, head=(0.1, 0, 0), x=-0.25, rz=0.0), 0.25), ("m:let-0.05", "str", dict(arms=(-2.3, 0.5), lean=-0.08, x=0.28, rz=0.0), 0.25), *shake("m:let+0.4", "str", 4),
        # Jacob was scared: the next day he had to meet his brother
        *place("b1-0.10", "bank", "jac", "esa", things=("bbl",)), *bank("b1-0.10"), *who("b1-0.10", "jac", -0.10, 0.0, 0.0, s=1.0, sad=0.8, arms=(-2.0, -0.28)), *thing("b1-0.10", "bbl", 0.24, 0.30, 0.0, 0.0, 1.40), ("b1-0.10", "esa", dict(s=0.0), 0.02), ("m:next+0.2", "bbl", dict(s=0.50), 0.3), *who("m:next+0.30", "esa", 0.24, 0.14, 0.0, s=0.0, z=1.46, arms="hips"), ("m:next+0.36", "esa", dict(s=0.36), 0.25), ("m:next+0.4", "jac", dict(head=(-0.12, 0, 0.3)), 0.3), ("m:trick-0.05", "jac", dict(head=(0.28, 0, 0), arms=(-2.2, -0.30)), 0.4), *shake("m:trick+0.3", "esa", 4),
        # all alone, in the dark. And somebody came
        *place("b2-0.10", "bank", "jac", "str", things=("moonA", "strs", "lgt", "firA")), *bank("b2-0.10"), *night("b2-0.10", 0.7), *who("b2-0.10", "jac", -0.42, 0.0, 0.5, s=0.94, kneel=0.8, head=(0.12, 0, 0)), *thing("b2-0.10", "firA", 0.18, -0.35, 0.0, 0.55), *who("b2-0.10", "str", 1.6, 0.95, -0.9, s=0.90), ("m:some-0.1", "str", dict(x=0.66, y=0.30), 1.2), ("m:some+0.7", "jac", dict(kneel=0.0, head=(0, 0, 0.4), face=PI2 - 0.6), 0.3),
        *place("m:wres-0.12", "bank", "jac", "str", things=("pf", "moonA", "strs", "lgt")), *bank("m:wres-0.12"), *night("m:wres-0.12", 0.95), *grip("m:wres-0.12", s=0.98), *rock("m:wres+0.0", 6, 0.26, 0.12), *swirl("m:wres-0.12", 1.6),
        # all night! up, and down, and around
        *place("b3-0.10", "bank", "jac", "str", things=("pf", "moonA", "strs", "lgt")), *bank("b3-0.10"), *night("b3-0.10", 0.95), *thing("b3-0.10", "moonA", -0.75, 5.0, 0.0, 0.8, 2.2), ("b3-0.05", "moonA", dict(x=0.0, z=2.95), 2.2), ("b3+2.2", "moonA", dict(x=0.78, z=2.2), 2.4), *grip("b3-0.10", s=0.98), *rock("b3+0.0", 4, 0.30, 0.12), *swirl("b3-0.10", 5.0),
        ("m:up-0.10", "str", dict(z=0.42, x=0.22, rz=-0.10, arms=(-2.5, 0.5)), 0.35), ("m:up-0.10", "jac", dict(x=-0.22, rz=0.0, lean=-0.06), 0.3), ("m:up+0.60", "str", dict(z=0.0, x=0.25, rz=0.0, arms=(-1.35, 0.28)), 0.25), ("m:up+0.85", "jac", dict(z=0.42, x=-0.22, rz=0.10, arms=(-2.5, 0.5)), 0.35), ("m:up+1.40", "jac", dict(z=0.0, x=-0.25, rz=0.0, arms=(-1.35, 0.28), lean=0.16), 0.25),
        *[(f"m:round+{0.17 * i:.2f}", n, dict(x=sg * -0.27 * cos(0.785 * i), y=sg * -0.27 * sin(0.785 * i), face=sg * PI2 + 0.785 * i), 0.18) for i in range(1, 17) for n, sg in (("jac", 1), ("str", -1))],
        # the stranger touched his hip. And... ow
        *place("b4-0.10", "bank", "jac", "str", things=("lgt",)), *bank("b4-0.10"), *thing("b4-0.10", "lgt", 0.25, -1.5, 0.0, 0.35, 1.75), *grip("b4-0.10"), *rock("b4+0.0", 5), ("m:hip-0.25", "str", dict(armR=(-0.62, 0.0), x=0.32, rz=0.0, lean=0.10), 0.3), ("m:hip-0.25", "jac", dict(x=-0.25, rz=0.0), 0.2), ("m:ow-0.10", "jac", dict(sad=1.0, lean=-0.10, armR=(-2.4, 0.4), armL=(0.30, 0.45), x=-0.42, head=(-0.15, 0, 0)), 0.12), *hop("m:ow-0.05", "jac", 3, 0.14), ("m:ow+0.0", "str", dict(armR="down", armL="down", lean=0.0), 0.3),
        # let me go: the sun is coming up
        *place("b5-0.10", "bank", "jac", "str", things=("sunb", "lgt")), *bank("b5-0.10"), *thing("b5-0.10", "lgt", 0.25, -1.5, 0.0, 0.35, 1.75), *thing("b5-0.10", "sunb", 0.72, 3.1, 0.0, 0.9, -0.2), ("m:sun-0.4", "sunb", dict(z=0.75), 2.0), *who("b5-0.10", "str", 0.24, 0.05, 0.10, s=1.0), *who("b5-0.10", "jac", -0.24, -0.02, PI2 - 0.15, s=0.96, kneel=0.75, arms=(-1.45, 0.10), eyes=1.0), ("m:go-0.05", "str", dict(armL=(-2.5, 0.35), armR=(-0.7, 0.8), head=(0.1, 0, -0.4)), 0.3), ("m:sun-0.05", "str", dict(armR=(-1.6, 0.9), head=(0, 0, 0.5)), 0.3),
        # but Jacob held on
        *place("b6-0.10", "bank", "jac", "str", things=("lgt",)), *bank("b6-0.10"), *thing("b6-0.10", "lgt", 0.25, -1.5, 0.0, 0.35, 1.75), *who("b6-0.10", "str", 0.26, 0.05, -0.30, s=1.0, head=(0.18, 0, -0.3)), *who("b6-0.10", "jac", -0.22, -0.02, PI2 - 0.45, s=0.98, kneel=0.70, arms=(-1.45, 0.10)), *shake("m:held+0.1", "jac", 4), ("m:wont-0.05", "jac", dict(head=(-0.28, 0, 0)), 0.3),
        # he blessed him, and he gave him a new name
        *place("b7-0.10", "bank", "jac", "str", things=("gl", "lgt")), *bank("b7-0.10"), *thing("b7-0.10", "lgt", 0.25, -1.5, 0.0, 0.40, 1.75), *who("b7-0.10", "str", 0.34, 0.08, -0.85, s=1.06, head=(0.15, 0, 0)), *who("b7-0.10", "jac", -0.26, -0.05, 0.75, s=0.94, kneel=0.75, arms=(-1.1, -0.34), head=(0.22, 0, 0)), *thing("b7-0.10", "gl", -0.26, 0.05, 0.0, 0.0, 0.85), ("m:bless-0.05", "str", dict(armR=(-1.45, 0.02)), 0.35), ("m:bless+0.3", "gl", dict(s=1.0), 0.5), ("b7-0.10", "wJ", dict(vis=0.0), 0.02), ("b7-0.10", "wI", dict(vis=0.0), 0.02),
        *place("m:not-0.12", "bank", "jac", things=("gl", "lgt", "wJ")), *bank("m:not-0.12"), *thing("m:not-0.12", "lgt", 0.25, -1.5, 0.0, 0.40, 1.75), *who("m:not-0.12", "jac", 0.0, 0.0, 0.0, s=0.94, head=(-0.12, 0, 0)), *thing("m:not-0.12", "gl", 0.0, 0.15, 0.0, 0.8, 0.85), *thing("m:not-0.12", "wJ", 0.0, 0.0, 0.0, 1.0, 1.62), ("m:isr-0.20", "wJ", dict(s=0.0), 0.2), *thing("m:isr-0.10", "wI", 0.0, 0.0, 0.0, 0.0, 1.62), ("m:isr-0.05", "wI", dict(s=1.15), 0.2), ("m:isr+0.15", "wI", dict(s=1.0), 0.15), ("m:isr+0.1", "jac", dict(joy=1.0, arms=(-0.45, 0.65)), 0.3),
        # Jacob walked away, with a limp
        *place("b8-0.10", "bank", "jac", things=("sunb", "stf")), *bank("b8-0.10"), *thing("b8-0.10", "sunb", 0.35, 3.1, 0.0, 1.25, 1.10), *who("b8-0.10", "jac", -0.85, 0.0, PI2 - 0.55, s=0.96), *held("b8-0.10", "stf", "jac.R", 0.0, -0.05, 0.10, 1.0), ("b8-0.05", "jac", dict(x=0.05), 4.4), *[(f"b8+{0.05 + 0.42 * i:.2f}", "jac", dict(rz=0.12 if i % 2 == 0 else -0.02), 0.38) for i in range(11)],
        *place("m:saw-0.12", "bank", "jac", things=("sunb", "stf")), *bank("m:saw-0.12"), *thing("m:saw-0.12", "sunb", 0.0, 3.1, 0.0, 1.7, 1.30), *who("m:saw-0.12", "jac", 0.0, 0.0, 0.0, s=1.04, joy=0.7, armL=(-1.95, -0.24), head=(-0.14, 0, 0)), *held("m:saw-0.12", "stf", "jac.R", 0.0, -0.05, 0.10, 1.0), ("m:here-0.05", "jac", dict(joy=1.0, head=(0, 0.10, 0), armL=(-0.5, 0.6)), 0.3),
        # what won't you let go of?
        *place("b9-0.10", "bank", "jac", "pip", things=("stf",)), *bank("b9-0.10"), *who("b9-0.10", "jac", -0.40, 0.05, 0.35, rz=0.05), *held("b9-0.10", "stf", "jac.R", 0.0, -0.05, 0.10, 1.0), *pip("b9-0.10", 0.36, -0.28, -0.9, s=0.74), ("m:what+0.5", "pip", dict(face=0.0), 0.35), *nod("m:that+0.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.92), -90, 5, 3.9, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 1.12), -90, 4, 3.9, 45, 0.05),
        ("m:wres-0.12", (0.05, 0.0, 0.90), -90, 6, 4.6, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.92), -90, 6, 4.4, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 1.02), -90, 6, 5.0, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.90), -90, 5, 4.0, 45, 0.05),
        ("b6-0.10", (0.05, 0.0, 0.92), -90, 5, 4.2, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.92), -90, 4, 3.5, 45, 0.05),
        ("m:not-0.12", (0.0, 0.0, 0.90), -90, 5, 3.9, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 1.12), -90, 4, 3.9, 45, 0.05),
        ("m:saw-0.12", (0.0, 0.0, 0.98), -90, 5, 4.7, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 1.02), -90, 4, 3.6, 45, 0.05),
        (None, (0.0, 0.0, 0.79), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:ow-0.10", "boing.wav", 0.06), ("m:bless+0.3", "sparkle.wav", 0.06), ("m:isr-0.05", "ding.wav", 0.06), ("m:next+0.2", "puff.wav", 0.04)],
)

if __name__ == "__main__":
    stage.main(EP)

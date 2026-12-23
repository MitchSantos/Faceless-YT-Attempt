"""Little Lamb Stories EP69: thirty-eight years beside the pool (John 5:1-15). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(pool=("bath",), out=("olvA",))
WHO = ("man", "jesus", "a1", "a2", "a3", "ph1", "ph2", "pip")
THINGS = ("mat", "roll", "spl", "gleam", "crut", "staff")
place = places(SETS, WHO, THINGS)
BX, BY, MX, MY = 0.0, 0.78, -0.40, -0.52
SIT = dict(kneel=0.90, z=0.035)


def machinery(st, t):
    """The water stirs, and settles again."""
    k, at = 0.10, (0.0, 0.0)
    for m, d, p in (("m:moved", 4.2, (0.3, 0.0)), ("m:tried1", 2.2, (0.4, 0.0)), ("m:jumped", 1.8, (0.45, 0.0)), ("0.9", 3.4, (0.35, 0.0))):
        u = (t - st.T(m)) / d
        if 0 <= u <= 1:
            k, at = max(k, math.sin(math.pi * min(1.0, u * 1.02 + 0.04)) ** 0.5), p
    st.P.pool_pose(st.A["bath"]["root"], t, k, at)


def bath(t):
    return thing(t, "bath", BX, BY)


def laid(t, x=MX, y=MY, **ch):
    """On his mat."""
    return thing(t, "mat", x, y, 0.0, 0.95) + who(t, "man", x, y, ch.pop("face", 0.35), **{**SIT, **ch})


def jump(t, n, x0, y0, x1=0.35, y1=0.72, d=0.55):
    """A run, a leap over the rim, and he is under."""
    return [(f"{t}-0.02", n, dict(x=x1 + 0.35, y=y1 - 0.75), 0.5), (f"{t}+0.48", n, dict(z=0.62, arms=(-2.6, 0.5)), d * 0.5), (f"{t}+0.48", n, dict(x=x1, y=y1), d), (f"{t}+{0.48 + d * 0.5:.2f}", n, dict(z=-0.62), d * 0.6),
            (f"{t}+{0.44 + d:.2f}", "spl", dict(vis=1.0, x=x1, y=y1 + BY - 0.78, z=0.10, s=0.3, sz=1.0), 0.04), (f"{t}+{0.48 + d:.2f}", "spl", dict(s=1.0, z=0.16), 0.18), (f"{t}+{0.72 + d:.2f}", "spl", dict(s=0.55, sz=0.05, z=0.06), 0.26), (f"{t}+{1.0 + d:.2f}", "spl", dict(vis=0.0), 0.04), (f"{t}+{0.62 + d:.2f}", n, dict(z=-0.40, arms=(-2.0, 0.7), joy=1.0), 0.35)]


def rise(t, d=1.2):
    return [(t, "man", dict(kneel=0.55), d * 0.4), (f"{t}+{d * 0.45:.2f}", "man", dict(kneel=0.35), d * 0.2), (f"{t}+{d * 0.66:.2f}", "man", dict(kneel=0.0, z=0.02), d * 0.34)]


EP = dict(
    slug="pool", title="38 YEARS ON A MAT", ref="John 5",
    verse=["\u201cRise, take up thy bed,", "and walk.\u201d"],
    verse_ref="JOHN 5:8 (KJV)",
    vo=dict(
        text=("He couldn't walk for thirty-eight years. And somebody always cut in front of him.\n"
              "People said that when the water in this pool moved, the first one in would get well. Only the first one.\n"
              "So every time the water moved, he tried. And every time, somebody else jumped in before him.\n"
              "One day, a stranger stopped next to his mat, and asked him, \"Do you want to get well?\"\n"
              "And he didn't even say yes. He said, \"Sir... I don't have anybody to help me.\"\n"
              "The stranger was Jesus. And he said, \"Get up. Pick up your mat. And walk.\"\n"
              "And he got up. After thirty-eight years!\n"
              "And some people got mad at him. \"Hey! It's the day of rest! You can't carry a mat!\"\n"
              "Thirty-eight years. And that's what they saw. The mat.\n"
              "So what have you waited the longest for?"),
        beats=["He couldn't walk for", "People said that when", "So every time the", "One day, a stranger", "And he didn't even", "The stranger was Jesus.", "And he got up.", "And some people got", "Thirty-eight years. And that's", "So what have you"],
        marks={"cut": "And somebody always", "moved": "when the water", "first": "the first one", "only": "Only the first", "tried1": "he tried", "jumped": "somebody else jumped", "asked": "and asked", "want": "Do you want", "sir": "Sir...", "help": "to help me", "get": "\"Get up", "mat": "Pick up", "walk": "And walk", "after": "After thirty-eight", "hey": "Hey!", "cant": "You can't", "saw": "And that's what", "thematq": "The mat.", "longest": "the longest"},
        hold=3.6),
    music=dict(sad="0", resolve="b6"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b2-0.10", "dusk", 0.04), ("b3-0.10", "story", 0.04), ("b5-0.10", "firstlight", 0.04), ("b7-0.10", "story", 0.04)],
    labels=[("m:only-0.05", "b2-0.15", "ONLY THE FIRST"), ("b8-0.02", "m:saw-0.20", "38 YEARS")],
    clip_ok=[(n, "*") for n in THINGS + ("bath",)],
    set=dict(road=False, hills=0, stones=5, trees=[(-3.8, 3.2, 1.0), (3.8, 3.2, 1.0)], sun=None, clouds=[], clear=[(-2.8, 2.8, -3.0, 3.2)]),
    cast=dict(
        man=dict(preset="man4", robe=(0.60, 0.50, 0.38), hair=(0.42, 0.36, 0.31), brows=True, s=0.0), jesus=dict(preset="jesus", s=0.0), a1=dict(preset="man2", s=0.0), a2=dict(preset="man3", robe=(0.42, 0.32, 0.50), brows=True, s=0.0), a3=dict(preset="woman3", s=0.0),
        ph1=dict(preset="elder", robe=(0.20, 0.22, 0.34), cloth=(0.88, 0.84, 0.76), brows=True, s=0.0), ph2=dict(preset="man1", robe=(0.30, 0.20, 0.28), cloth=(0.80, 0.76, 0.70), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        bath=dict(kind="porchpool", vis=0.0), olvA=dict(kind="olive", vis=0.0), mat=dict(kind="mat", vis=0.0, args=dict(L=1.20, w=0.66)), roll=dict(kind="matroll", vis=0.0), spl=dict(kind="splash", vis=0.0), crut=dict(kind="crutch", vis=0.0), staff=dict(kind="staff", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=11.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # thirty-eight years, and somebody always cuts in front
        *place("0", "pool", "man", "a1", "a2", things=("mat",)), *bath("0"), *laid("0", sad=0.7), ("0.6", "man", dict(head=(0.05, 0, -0.35)), 0.6), *who("0", "a1", 1.45, -0.75, -PI2 - 0.6), *who("0", "a2", 1.9, -0.30, -PI2 - 0.6), ("m:cut-0.15", "man", dict(armL=(-1.4, 0.25), head=(-0.05, 0, 0.45), face=0.9), 0.4), *jump("m:cut+0.15", "a1", 1.45, -0.75), ("m:cut+1.55", "man", dict(armL=(-0.3, 0.2), head=(0.25, 0, 0.2), sad=1.0), 0.45),
        # the first one in would get well
        *place("b1-0.10", "pool", "a3", "a2", "man", things=("mat",)), *bath("b1-0.10"), *laid("b1-0.10", -0.90, -0.50, sad=0.4, face=0.8), *who("b1-0.10", "a3", 0.12, -0.42, PI + 0.2, kneel=0.7), *who("b1-0.10", "a2", 0.80, -0.40, PI + 0.4), ("m:first-0.1", "a3", dict(kneel=0.2, lean=-0.15), 0.25), ("m:first+0.0", "a2", dict(lean=-0.2, arms=(-0.8, 0.5)), 0.25), ("m:only+0.1", "a2", dict(armR=(-2.4, 0.2)), 0.3), ("m:only+0.2", "a3", dict(head=(0, 0, 0.5)), 0.3),
        # he tried; and somebody else
        *place("b2-0.10", "pool", "man", things=("mat",)), *bath("b2-0.10"), *thing("b2-0.10", "mat", -0.72, -1.20, 0.0, 0.95), *who("b2-0.10", "man", -0.72, -1.18, PI2 + 0.30, kneel=0.90, z=0.035, sad=0.5), *[k for i in range(6) for k in ((f"b2+{0.15 + 0.52 * i:.2f}", "man", dict(lean=-0.42, armL=(-1.75, 0.10), armR=(-1.75, 0.10)), 0.24), (f"b2+{0.40 + 0.52 * i:.2f}", "man", dict(x=-0.72 + 0.155 * (i + 1), y=-1.18 + 0.115 * (i + 1), lean=-0.12, armL=(-0.7, 0.10), armR=(-0.7, 0.10)), 0.24))],
        *place("m:jumped-0.75", "pool", "man", "a1", things=("mat",)), *bath("m:jumped-0.75"), *thing("m:jumped-0.75", "mat", vis=0.0, x=0.0, y=0.0), *who("m:jumped-0.75", "man", -0.42, -0.60, PI2 + 0.30, kneel=0.90, z=0.0, lean=-0.30, arms=(-1.6, 0.10), sad=0.6), *who("m:jumped-0.75", "a1", 1.7, -1.0, PI + 0.8), *jump("m:jumped-0.40", "a1", 1.7, -1.0, 0.45, 0.74), ("m:jumped+0.75", "man", dict(lean=0.05, arms=(-0.2, 0.2), head=(0.35, 0, -0.3), sad=1.0), 0.6),
        # a stranger
        *place("b3-0.10", "pool", "man", "jesus", things=("mat",)), *bath("b3-0.10"), *laid("b3-0.10", sad=0.7, head=(0.25, 0, 0)), *who("b3-0.10", "jesus", 1.75, -0.65, -PI2 + 0.35), ("b3-0.05", "jesus", dict(x=0.46), 1.9), ("m:asked-0.6", "man", dict(head=(-0.15, 0, 0.35), face=0.75), 0.4), ("m:asked+0.0", "jesus", dict(kneel=0.55, lean=-0.10), 0.5), ("m:want+0.0", "jesus", dict(armR=(-0.9, 0.25)), 0.35),
        # he didn't even say yes
        *place("b4-0.10", "pool", "man", "jesus", things=("mat",)), *bath("b4-0.10"), *laid("b4-0.10", sad=0.5, head=(-0.10, 0, 0.15), face=0.60), *who("b4-0.10", "jesus", 0.46, -0.65, -PI2 + 0.35, kneel=0.55, lean=-0.10), ("m:sir-0.9", "man", dict(head=(0.15, 0, 0)), 0.4), ("m:sir+0.0", "man", dict(head=(-0.05, 0, 0.1)), 0.4), ("m:sir+1.0", "man", dict(arms=(-0.9, 0.55), sad=0.9), 0.4), ("m:help+0.1", "man", dict(arms=(-0.3, 0.2), head=(0.32, 0, 0)), 0.6),
        # get up
        *place("b5-0.10", "pool", "man", "jesus", things=("mat",)), *bath("b5-0.10"), *laid("b5-0.10", sad=0.5, head=(-0.12, 0, 0.2), face=0.75), *who("b5-0.10", "jesus", 0.46, -0.65, -PI2 + 0.35, kneel=0.55, lean=-0.10, joy=0.3), ("m:get-0.35", "jesus", dict(kneel=0.0, lean=0.0), 0.4), ("m:get+0.05", "jesus", dict(armR=(-1.3, 0.05)), 0.3), ("m:get+0.5", "man", dict(sad=0.0, head=(-0.25, 0, 0.2)), 0.35), ("m:mat-0.05", "jesus", dict(armR=(-0.85, 0.05)), 0.3), ("m:walk-0.1", "jesus", dict(armR=(-1.45, 0.45)), 0.35),
        # and he got up
        *place("b6-0.10", "pool", "man", things=("mat", "gleam")), *bath("b6-0.10"), *laid("b6-0.10", -0.05, -0.62, face=0.10), *thing("b6-0.10", "gleam", 0.0, -0.4, 0.0, 1.2, 1.1, lit=0.2), *rise("b6+0.05", 1.5), ("b6+0.9", "gleam", dict(lit=0.8), 0.6), ("m:after-0.1", "man", dict(head=(0.35, 0, 0), arms=(-0.6, 0.6)), 0.3), ("m:after+0.6", "man", dict(head=(-0.1, 0, 0), arms=(-2.6, 0.5), joy=1.0), 0.3), *hop("m:after+0.7", "man", 6, 0.12, 0.13),
        # some people got mad
        *place("b7-0.10", "pool", "man", "ph1", "ph2", things=("roll",)), *bath("b7-0.10"), *who("b7-0.10", "man", -1.55, -0.55, PI2 - 0.35, joy=1.0, armL=(-1.95, 0.22)), *thing("b7-0.10", "roll", -0.30, 0.02, PI2, 0.80, 0.99, hold="man.robe"), ("b7-0.05", "man", dict(x=-0.42), 1.5), *who("b7-0.10", "ph1", 0.46, -0.52, -PI2 + 0.35, arms="hips"), *who("b7-0.10", "ph2", 1.06, -0.25, -PI2 + 0.35, arms=(-0.5, 0.3)), ("m:hey-0.15", "ph1", dict(armR=(-1.55, 0.10), lean=-0.10), 0.18), ("m:hey+0.1", "man", dict(joy=0.0, lean=0.10), 0.2), ("m:hey+0.7", "ph1", dict(armR=(-2.5, 0.2)), 0.3), ("m:cant-0.1", "ph2", dict(armR=(-1.45, 0.1), lean=-0.10), 0.25), *[(f"m:cant+{0.1 + 0.16 * i:.2f}", "ph1", dict(armR=(-1.65 if i % 2 == 0 else -1.35, 0.10)), 0.15) for i in range(8)], ("m:cant+0.4", "man", dict(head=(0, 0, 0.6)), 0.3),
        # thirty-eight years; the mat
        *place("b8-0.10", "pool", "man", things=("roll", "gleam")), *bath("b8-0.10"), *who("b8-0.10", "man", 0.0, -0.45, 0.10, joy=1.0, armL=(-1.95, 0.22), armR=(-0.6, 0.8)), *thing("b8-0.10", "roll", -0.30, 0.02, PI2, 0.80, 0.99, hold="man.robe"), *thing("b8-0.10", "gleam", 0.0, -0.2, 0.0, 1.2, 1.2, lit=0.5), *[(f"b8+{0.15 * i:.2f}", "man", dict(z=0.10 if i % 2 == 0 else 0.0), 0.14) for i in range(16)], *[(f"b8+{0.30 * i:.2f}", "man", dict(head=(0, 0.2 if i % 2 == 0 else -0.2, 0)), 0.28) for i in range(8)],
        *place("m:saw-0.12", "pool", "ph1", "ph2", things=("mat",)), *bath("m:saw-0.12"), *thing("m:saw-0.12", "mat", vis=0.0, x=0.0, y=0.0), *who("m:saw-0.12", "ph1", -0.34, -0.40, 0.45, arms="hips", head=(0.10, 0, 0)), *who("m:saw-0.12", "ph2", 0.36, -0.40, -0.35, armR=(-1.9, -0.45), head=(0.10, 0, 0)), *shake("m:saw+0.2", "ph1", 7, 0.22, 0.17),
        *place("m:thematq-0.12", "pool", "man", things=("roll",)), *bath("m:thematq-0.12"), *who("m:thematq-0.12", "man", 0.0, -0.45, 0.55, armL=(-1.95, 0.22)), *thing("m:thematq-0.12", "roll", -0.30, 0.02, PI2, 0.80, 0.99, hold="man.robe"), ("m:thematq+0.5", "man", dict(head=(0, 0, -0.5), joy=0.3), 0.45), ("m:thematq+1.2", "man", dict(head=(0, 0.1, 0), joy=1.0), 0.4),
        # what have you waited the longest for?
        *place("b9-0.10", "pool", "pip", things=("mat",)), *bath("b9-0.10"), *thing("b9-0.10", "mat", 0.0, -0.55, 0.0, 0.95), *pip("b9-0.10", 0.0, -0.52, 0.5, s=0.70, z=0.04), ("m:longest-0.2", "pip", dict(face=0.08, look=0.2), 0.45), *hop("m:longest+0.9", "pip", 2, 0.06, 0.13, 0.04),
    ],
    shots=[
        ("b1-0.10", (0.10, 0.2, 0.72), -90, 9, 5.4, 45, 0.10),
        ("m:only-0.10", (0.0, 0.4, 0.62), -90, 13, 5.9, 45, 0.12),
        ("b2-0.10", (0.42, 0.4, 0.70), -90, 9, 4.6, 45, 0.05),
        ("m:jumped-0.75", (-0.20, -0.3, 0.44), -90, 15, 4.4, 45, 0.10),
        ("b3-0.10", (0.10, 0.0, 0.62), -90, 12, 5.8, 45, 0.06),
        ("b4-0.10", (0.05, 0.0, 0.70), -90, 7, 4.8, 45, 0.10),
        ("b5-0.10", (-0.34, -0.3, 0.62), -90, 4, 2.7, 45, 0.10),
        ("b6-0.10", (0.02, 0.0, 0.76), -90, 5, 4.6, 45, 0.08),
        ("b7-0.10", (0.0, 0.0, 0.76), -90, 6, 4.4, 45, 0.10),
        ("b8-0.10", (0.10, 0.0, 0.78), -90, 6, 5.0, 45, 0.06),
        ("m:saw-0.12", (0.0, 0.0, 0.76), -90, 5, 4.2, 45, 0.08),
        ("m:thematq-0.12", (0.0, -0.2, 0.92), -90, 3, 3.0, 45, 0.05),
        ("b9-0.10", (-0.02, -0.2, 0.92), -90, 3, 2.7, 45, 0.06),
        (None, (0.0, 0.0, 0.56), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("m:cut+1.15", "splash.wav", 0.14), ("m:moved+0.1", "drip.wav", 0.06), ("m:tried1-0.3", "slide-down.wav", 0.03), ("m:jumped+0.62", "splash.wav", 0.14), ("m:get+0.0", "sparkle.wav", 0.08), ("b6+0.9", "sparkle.wav", 0.11), ("m:after+0.7", "boing.wav", 0.05), ("m:hey-0.1", "stomp.wav", 0.07), ("b8+0.0", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

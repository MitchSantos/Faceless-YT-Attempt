"""Little Lamb Stories EP109: arms up (Exodus 17:8-13). Family-friendly: tiny clay armies push each other about, nobody is hurt."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(hill=("crg", "sunP"), low=("tn1", "tn2"), out=())
WHO = ("mos", "aar", "hur", "josh", "boy", "girl", "kid", "pip")
THINGS = ("stf", "blue", "red", "dustA", "dustB", "rock", "swd")
place = places(SETS, WHO, THINGS)
H = 1.06            # how high the hilltop is
UP, SAG, DOWN = (-2.85, 0.42), (-1.75, 0.45), (-0.55, 0.22)


def machinery(st, t):
    P = st.P
    for n, turn in (("blue", PI2), ("red", -PI2)):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.legion_pose(st.A[n]["root"], t + (0.4 if n == "red" else 0.0), c["look"], turn if c["wave"] < 0.5 else (0.0 if n == "blue" else PI2))
    for i, n in enumerate(("dustA", "dustB")):
        if st.state[n]["vis"] > 0.5:
            P.scuffle_pose(st.A[n]["root"], t + 1.3 * i)


def hill(t, x=0.0, sun=4.3):
    return thing(t, "crg", 0.0, 1.05) + thing(t, "sunP", x, 5.6, 0.0, 1.0, sun)


def fight(t, line=0.0, march=0.35):
    """Two little armies below the hill. `line` is where they meet."""
    return thing(t, "blue", line - 0.62, -0.62) + thing(t, "red", line + 0.62, -0.62) + thing(t, "dustA", line - 0.02, -0.55, 0.0, 0.40, 0.18) + thing(t, "dustB", line + 0.04, -0.95, 0.0, 0.34, 0.14) + [(t, "blue", dict(look=march, wave=0.0), 0.04), (t, "red", dict(look=march, wave=0.0), 0.04)]


def shove(t, line, d):
    """The place where they meet moves to `line`."""
    return [(t, "blue", dict(x=line - 0.62), d), (t, "red", dict(x=line + 0.62), d), (t, "dustA", dict(x=line - 0.02), d), (t, "dustB", dict(x=line + 0.04), d)]


def mos(t, x=0.0, arms=UP, **ch):
    ch = dict(dict(z=H, y=1.0), **ch)
    return who(t, "mos", x, ch.pop("y"), 0.0, arms=arms, **ch)


def tent(t):
    return thing(t, "tn1", -1.10, 2.2, 0.25, 0.95) + thing(t, "tn2", 1.20, 2.3, -0.25, 0.95)


EP = dict(
    slug="arms", title="HOLD YOUR ARMS UP", ref="Exodus 17",
    verse=["\u201cAaron and Hur stayed up his hands,", "the one on the one side, and the other", "on the other side.\u201d"],
    verse_ref="EXODUS 17:12 (KJV)",
    vo=dict(
        text=("When his arms were up, they were winning. When his arms came down... they were losing.\n"
              "Moses stood on top of a hill, with his stick in his hand. And down in the valley, Joshua was fighting for all of them.\n"
              "And as long as Moses held his hands up, it went well. Now you try it! Put your arms up. And keep them there.\n"
              "They get heavy, right? And his hands went down. And down. And the other side started winning.\n"
              "But he had two friends up there with him. Aaron, and Hur. And they didn't say, try harder.\n"
              "They rolled him a big stone. \"Sit down.\" And one of them held up this arm. And the other one held up that arm.\n"
              "And they stood there with him. All day long. Until the sun went down.\n"
              "And his hands didn't move any more. And they won!\n"
              "So are your arms still up? And who holds them, when you get tired?"),
        beats=["When his arms were", "Moses stood on top", "And as long as", "They get heavy, right?", "But he had two", "They rolled him a", "And they stood there", "And his hands didn't", "So are your arms"],
        marks={"win1": "they were winning", "down1": "When his arms came", "lose1": "they were losing", "stick": "with his stick", "valley": "And down in", "you": "Now you try", "put": "Put your arms", "keep": "And keep them", "right": "right?", "down2": "And his hands went", "down3": "And down.", "other": "And the other side", "aaron": "Aaron, and", "didnt": "And they didn't", "rolled": "They rolled", "sit": "\"Sit down.\"", "this": "And one of them", "that": "And the other one", "all": "All day", "sun": "Until the sun", "still": "didn't move", "won": "And they won", "so": "So are", "who": "And who holds"},
        hold=3.6),
    music=dict(sad="m:down2", resolve="b5"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:down2-0.12", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("m:sun-0.1", "dusk", 1.8), ("m:won-0.12", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:put+0.05", "b3-0.25", "ARMS UP!")],
    clip_ok=[(n, "*") for n in THINGS + ("crg", "sunP", "tn1", "tn2")] + [("mos", "aar"), ("mos", "hur")],
    touch=[("mos", "aar"), ("mos", "hur"), ("boy", "girl"), ("boy", "kid")],
    set=dict(road=False, desert=True, hills=0, stones=1, trees=[], sun=None, clouds=[(-1.6, 4.4, 5.3, 0.8), (1.7, 4.5, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.72, mat="sand")), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.60, mat="sand")), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.76, mat="sand"))]),
    cast=dict(
        mos=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0), aar=dict(preset="elder", robe=(0.36, 0.46, 0.60), cloth=(0.92, 0.88, 0.78), s=0.0), hur=dict(preset="man3", robe=(0.44, 0.50, 0.30), brows=True, s=0.0),
        josh=dict(preset="man4", robe=(0.62, 0.26, 0.18), hair=(0.22, 0.13, 0.08), beard=True, brows=True, s=0.0), boy=dict(preset="boy", s=0.0), girl=dict(preset="girl", s=0.0), kid=dict(preset="boy", robe=(0.40, 0.52, 0.34), hair=(0.12, 0.08, 0.06), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        crg=dict(kind="crag", vis=0.0, args=dict(w=2.05, d=1.15, h=H)), sunP=dict(kind="sunball", vis=0.0), tn1=dict(kind="camptent", vis=0.0), tn2=dict(kind="camptent", vis=0.0),
        stf=dict(kind="staff", vis=0.0), swd=dict(kind="sword", vis=0.0), rock=dict(kind="boulder", vis=0.0, args=dict(r=0.33)),
        blue=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 3), (0.36, 3), (0.72, 3)), s=0.42, gap=0.32, cols=[(0.22, 0.40, 0.58), (0.26, 0.46, 0.62), (0.20, 0.36, 0.50)], tag="blu")), red=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 3), (0.36, 3), (0.72, 3)), s=0.42, gap=0.32, cols=[(0.66, 0.24, 0.16), (0.72, 0.30, 0.18), (0.58, 0.20, 0.16)], tag="red")),
        dustA=dict(kind="scuffle", vis=0.0), dustB=dict(kind="scuffle", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # arms up: winning. Arms down: losing.
        *place("0", "hill", "mos", things=("stf", "blue", "red", "dustA", "dustB")), *hill("0"), *mos("0"), *held("0", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *fight("0", -0.05), *shove("0.5", 0.42, 2.0), ("m:down1+0.3", "mos", dict(arms=DOWN, sad=0.7, head=(0.18, 0, 0)), 0.9), *shove("m:down1+0.9", -0.46, 2.4),
        # on top of a hill, with his stick
        *place("b1-0.10", "hill", "mos", things=("stf",)), *hill("b1-0.10"), *mos("b1-0.10", 0.0, (-0.7, 0.2)), *held("b1-0.10", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), ("m:stick-0.05", "mos", dict(armR=(-1.8, 0.35), head=(-0.08, 0, 0)), 0.4),
        *place("m:valley-0.12", "low", "josh", things=("blue", "swd")), *tent("m:valley-0.12"), *thing("m:valley-0.12", "blue", 0.0, 0.55, 0.0, 1.55), ("m:valley-0.12", "blue", dict(look=0.8, wave=1.0), 0.04), *who("m:valley-0.12", "josh", 0.0, -0.35, 0.0, sad=-0.6), *held("m:valley-0.12", "swd", "josh.R", 0.0, -0.03, 0.0, 0.95), ("m:valley+0.4", "josh", dict(armR=(-2.7, 0.25)), 0.3), ("m:valley+1.4", "josh", dict(armR=(-1.3, 0.1), lean=-0.10), 0.25), ("m:valley+2.1", "josh", dict(armR=(-2.7, 0.25), lean=0.0), 0.3),
        # as long as he held them up, it went well
        *place("b2-0.10", "hill", "mos", things=("stf", "blue", "red", "dustA", "dustB")), *hill("b2-0.10", 0.5, 4.0), *mos("b2-0.10"), *held("b2-0.10", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *fight("b2-0.10", -0.10), *shove("b2+0.2", 0.44, 3.2),
        # now you try it
        *place("m:you-0.12", "low", "boy", "girl", "pip"), *tent("m:you-0.12"), *who("m:you-0.12", "boy", -0.45, 0.05, 0.1), *who("m:you-0.12", "girl", 0.45, 0.05, -0.1), *pip("m:you-0.12", 0.0, -0.62, 0.0, s=0.62), ("m:you+0.1", "boy", dict(armL=(-1.4, -0.1)), 0.3), ("m:put+0.1", "boy", dict(arms=UP, joy=0.7), 0.35), ("m:put+0.2", "girl", dict(arms=UP, joy=0.7), 0.35), *hop("m:put+0.1", "boy", 2, 0.06, 0.14), *hop("m:put+0.2", "girl", 2, 0.06, 0.14), *nod("m:keep+0.0", "pip", 3),
        # heavy, right?
        *place("b3-0.10", "low", "boy", "girl"), *tent("b3-0.10"), *who("b3-0.10", "boy", -0.42, 0.0, 0.1, arms=(-2.6, 0.45), sad=0.4), *who("b3-0.10", "girl", 0.42, 0.0, -0.1, arms=(-2.6, 0.45), sad=0.4), *[(f"b3+{0.1 + 0.12 * i:.2f}", k, dict(arms=(-2.6 + 0.045 * i + (0.10 if i % 2 else 0.0), 0.45)), 0.11) for i in range(16) for k in ("boy", "girl")],
        *place("m:down2-0.12", "hill", "mos", things=("stf",)), *hill("m:down2-0.12", -0.4, 3.7), *mos("m:down2-0.12", 0.0, UP, sad=0.6), *held("m:down2-0.12", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), ("m:down2+0.1", "mos", dict(arms=SAG, eyes=0.4), 1.2), ("m:down3-0.2", "mos", dict(arms=DOWN, head=(0.25, 0, 0), sad=1.0), 0.9),
        *place("m:other-0.12", "hill", "mos", things=("stf", "blue", "red", "dustA", "dustB")), *hill("m:other-0.12", -0.4, 3.7), *mos("m:other-0.12", 0.0, DOWN, sad=1.0, head=(0.25, 0, 0)), *held("m:other-0.12", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *fight("m:other-0.12", 0.20), *shove("m:other-0.05", -0.50, 2.2),
        # two friends
        *place("b4-0.10", "hill", "mos", "aar", "hur", things=("stf",)), *hill("b4-0.10", 0.7, 3.5), *mos("b4-0.10", 0.0, DOWN, sad=0.8, head=(0.2, 0, 0)), *held("b4-0.10", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *who("b4-0.10", "aar", -1.30, 1.0, PI2 - 0.5, z=H), *who("b4-0.10", "hur", 1.30, 1.0, -PI2 + 0.5, z=H), ("b4+0.2", "aar", dict(x=-0.66), 1.6), ("b4+0.2", "hur", dict(x=0.66), 1.6), ("m:aaron-0.05", "aar", dict(armR=(-2.5, 0.35), face=0.3), 0.3), ("m:aaron+0.65", "hur", dict(armL=(-2.5, 0.35), face=-0.3), 0.3), ("m:aaron+0.2", "mos", dict(sad=0.2, head=(0, 0, -0.4)), 0.3), ("m:aaron+0.9", "mos", dict(head=(0, 0, 0.4)), 0.3),
        ("m:didnt-0.1", "aar", dict(armR=(-0.8, 0.2), face=PI2 - 0.6), 0.35), ("m:didnt-0.1", "hur", dict(armL=(-0.8, 0.2), face=-PI2 + 0.6), 0.35), *shake("m:didnt+0.4", "aar", 5, 0.24, 0.14), *shake("m:didnt+0.5", "hur", 5, 0.24, 0.14),
        # they rolled him a big stone
        *place("b5-0.10", "hill", "mos", "aar", "hur", things=("stf", "rock")), *hill("b5-0.10", 0.7, 3.3), *mos("b5-0.10", 0.0, DOWN, sad=0.3), *held("b5-0.10", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *who("b5-0.10", "aar", -0.72, 1.15, PI2 - 0.3, z=H), *who("b5-0.10", "hur", 1.25, 0.95, -PI2 + 0.2, z=H, lean=-0.2, arms=(-1.35, 0.0)), *thing("b5-0.10", "rock", 0.86, 0.92, 0.0, 1.0, H + 0.27), ("b5+0.0", "rock", dict(x=0.0, ry=-2.6, y=1.25), 1.9), ("b5+0.0", "hur", dict(x=0.62), 1.9), ("b5+0.6", "mos", dict(y=0.80), 0.8), ("m:sit-0.1", "hur", dict(lean=0.0, armL=(-0.9, 0.4), armR=(-0.9, 0.4)), 0.3), ("m:sit+0.2", "mos", dict(y=0.98, kneel=0.62, z=H + 0.10, sad=0.0), 0.5),
        *place("m:this-0.12", "hill", "mos", "aar", "hur", things=("stf", "rock")), *hill("m:this-0.12", 0.7, 3.2), *thing("m:this-0.12", "rock", 0.0, 1.25, 0.0, 1.0, H + 0.27), *mos("m:this-0.12", 0.0, (-1.3, 0.5), y=0.98, kneel=0.62, z=H + 0.10), *held("m:this-0.12", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *who("m:this-0.12", "aar", -0.66, 0.98, PI2 - 0.4, z=H, s=0.92), *who("m:this-0.12", "hur", 0.66, 0.98, -PI2 + 0.4, z=H, s=0.92), ("m:this+0.2", "mos", dict(armL=(-2.75, 0.60)), 0.6), ("m:this+0.2", "aar", dict(armL=(-1.80, -0.05), x=-0.62), 0.6), ("m:that+0.2", "mos", dict(armR=(-2.75, 0.60), joy=0.6), 0.6), ("m:that+0.2", "hur", dict(armR=(-1.80, -0.05), x=0.62), 0.6),
        # all day long, until the sun went down
        *place("b6-0.10", "hill", "mos", "aar", "hur", things=("stf", "rock", "blue", "red", "dustA", "dustB")), *hill("b6-0.10", 0.45, 4.1), *thing("b6-0.10", "rock", 0.0, 1.25, 0.0, 1.0, H + 0.27), *mos("b6-0.10", 0.0, (-2.75, 0.60), y=0.98, kneel=0.62, z=H + 0.10), *held("b6-0.10", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *who("b6-0.10", "aar", -0.62, 0.98, PI2 - 0.4, z=H, armL=(-1.80, -0.05)), *who("b6-0.10", "hur", 0.62, 0.98, -PI2 + 0.4, z=H, armR=(-1.80, -0.05)), *fight("b6-0.10", -0.20), *shove("b6+0.2", 0.30, 5.5), ("b6+0.2", "sunP", dict(z=0.10, x=0.75), 5.6),
        # and his hands didn't move any more
        *place("b7-0.10", "hill", "mos", "aar", "hur", things=("stf", "rock")), *hill("b7-0.10", 0.75, 0.0), *thing("b7-0.10", "rock", 0.0, 1.25, 0.0, 1.0, H + 0.27), *mos("b7-0.10", 0.0, (-2.75, 0.60), y=0.98, kneel=0.62, z=H + 0.10, joy=0.5), *held("b7-0.10", "stf", "mos.R", 0.0, -0.02, 0.0, 0.92), *who("b7-0.10", "aar", -0.62, 0.98, PI2 - 0.4, z=H, armL=(-1.80, -0.05)), *who("b7-0.10", "hur", 0.62, 0.98, -PI2 + 0.4, z=H, armR=(-1.80, -0.05)),
        *place("m:won-0.12", "low", "josh", things=("blue", "swd")), *tent("m:won-0.12"), *thing("m:won-0.12", "blue", 0.0, 0.55, 0.0, 1.55), ("m:won-0.12", "blue", dict(look=1.0, wave=1.0), 0.04), *who("m:won-0.12", "josh", 0.0, -0.35, 0.0, joy=1.0, arms=(-2.6, 0.45)), *held("m:won-0.12", "swd", "josh.R", 0.0, -0.03, 0.0, 0.95), *hop("m:won+0.0", "josh", 3, 0.10, 0.14),
        # so are your arms still up? And who holds them?
        *place("b8-0.10", "low", "boy", "girl", "kid", "pip"), *tent("b8-0.10"), *who("b8-0.10", "boy", 0.0, 0.05, 0.0, arms=(-2.5, 0.55), sad=0.4), *who("b8-0.10", "girl", 1.35, 0.05, -PI2 + 0.4), *who("b8-0.10", "kid", -1.35, 0.05, PI2 - 0.4), *pip("b8-0.10", 0.40, -0.72, -0.15, s=0.55), *[(f"b8+{0.1 + 0.14 * i:.2f}", "boy", dict(arms=(-2.5 + 0.05 * i + (0.12 if i % 2 else 0.0), 0.55)), 0.12) for i in range(15)], ("m:who-0.1", "girl", dict(x=0.64), 0.7), ("m:who-0.1", "kid", dict(x=-0.64), 0.7), ("m:who+0.6", "girl", dict(armR=(-1.80, -0.05)), 0.4), ("m:who+0.6", "kid", dict(armL=(-1.80, -0.05)), 0.4), ("m:who+0.7", "boy", dict(kneel=0.62, arms=(-2.75, 0.60), sad=0.0, joy=1.0), 0.4), *nod("m:who+1.4", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.3, 1.30), -90, 6, 6.0, 45, 0.10),
        ("m:valley-0.12", (0.0, 0.9, 1.90), -90, 0, 3.8, 45, 0.08),
        ("b2-0.10", (0.0, 0.0, 0.92), -90, 5, 4.6, 45, 0.08),
        ("m:you-0.12", (0.0, 0.3, 1.30), -90, 6, 6.0, 45, 0.06),
        ("b3-0.10", (0.0, 0.0, 0.78), -90, 5, 4.0, 45, 0.08),
        ("m:down2-0.12", (0.0, 0.0, 0.84), -90, 4, 3.9, 45, 0.06),
        ("m:other-0.12", (0.0, 0.9, 1.92), -90, 0, 3.5, 45, 0.06),
        ("b4-0.10", (0.0, 0.3, 1.30), -90, 6, 6.0, 45, 0.06),
        ("m:didnt-0.12", (0.0, 0.9, 1.86), -90, 1, 5.0, 45, 0.05),
        ("b5-0.10", (0.0, 0.9, 2.00), -90, 0, 4.2, 45, 0.05),
        ("m:this-0.12", (0.05, 0.9, 1.80), -90, 3, 4.9, 45, 0.05),
        ("b6-0.10", (0.0, 0.9, 1.92), -90, 0, 4.3, 45, 0.06),
        ("b7-0.10", (0.0, 0.3, 1.30), -90, 6, 6.0, 45, 0.06),
        ("m:won-0.12", (0.0, 0.9, 1.94), -90, 0, 4.2, 45, 0.06),
        ("b8-0.10", (0.0, 0.0, 0.96), -90, 5, 4.7, 45, 0.06),
        (None, (0.0, 0.0, 0.66), -90, 5, 4.4, 45, 0.06),
    ],
    sfx=[("0.3", "crowd_shout.wav", 0.04), ("m:down1+0.5", "slide-down.wav", 0.05), ("m:put+0.1", "ding.wav", 0.07), ("m:down2+0.3", "slide-down.wav", 0.05), ("b5+0.2", "quake.wav", 0.04), ("m:won-0.05", "crowd_shout.wav", 0.07), ("m:won+0.1", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

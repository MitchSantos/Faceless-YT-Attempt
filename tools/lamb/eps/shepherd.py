"""Little Lamb Stories EP134: the good shepherd (John 10:1-16). Family-friendly: the wolf is only seen far off, and nobody is hurt."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(hill=("rkA", "ol"), out=())
WHO = ("shp", "str1", "hir", "jes", "pip")
THINGS = ("flk", "stf", "wlf", "heartA", "sA", "nmA", "nmB", "nmC", "bag")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    c = st.state["flk"]
    if c["vis"] > 0.5:
        st.P.flock_pose(st.A["flk"]["root"], t, c["rx"], c["ry"], c["sz"])
        st.A["flk"]["root"].rotation_euler = (0, 0, c["rz"])
        st.A["flk"]["root"].scale = (c["s"],) * 3


def hill(t):
    return thing(t, "rkA", -1.40, 2.1, 0.4, 1.1) + thing(t, "ol", 1.35, 2.3, 0.0, 1.2)


def flk(t, x, y, rz=0.0, turn=0.0, walk=0.0, spread=1.0, s=1.0):
    """The flock borrows three channels: ry = which way the sheep look, rx = their legs, sz = how far apart they stand."""
    return thing(t, "flk", x, y, rz, s, 0.0, ry=turn, rx=walk, sz=spread)


EP = dict(
    slug="shepherd", title="THEY KNOW HIS VOICE", ref="John 10",
    verse=["\u201cI am the good shepherd,", "and know my sheep, and", "am known of mine.\u201d"],
    verse_ref="JOHN 10:14 (KJV)",
    vo=dict(
        text=("Go ahead. Call these sheep. They won't come to you.\n"
              "\"Here, sheep!\" Nothing. \"Here, sheepy, sheepy!\" And they run away!\n"
              "And now, here comes their shepherd. And he doesn't yell. He just calls them. And he knows every one of them by name.\n"
              "And they come running! Because they know his voice.\n"
              "And he walks in front. And they follow him.\n"
              "And Jesus said, \"That's me. I'm the good shepherd.\"\n"
              "\"When the wolf comes, a man who only does it for the money, runs away. Because they're not his sheep.\"\n"
              "\"But I would give my life for them.\"\n"
              "\"I know my sheep. And my sheep know me.\"\n"
              "Whose voice would you know... anywhere?"),
        beats=["Go ahead. Call these", "\"Here, sheep!\" Nothing. \"Here,", "And now, here comes", "And they come running!", "And he walks in", "And Jesus said, \"That's", "\"When the wolf comes,", "\"But I would give", "\"I know my sheep.", "Whose voice would you"],
        marks={"wont": "They won't", "nothing": "Nothing.", "here2": "\"Here, sheepy", "run": "And they run", "comes": "here comes", "yell": "And he doesn't", "calls": "He just calls", "name": "And he knows", "running": "running", "voice": "Because they know", "follow": "And they follow", "me": "\"That's me", "good": "I'm the good", "wolf": "wolf comes", "money": "a man who only", "runs": "runs away", "nothis": "Because they're not", "life": "my life", "they": "And my sheep", "any": "anywhere"},
        hold=3.6),
    music=dict(sad="m:wolf", resolve="b8"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b2-0.10", "morning", 0.04), ("b5-0.10", "story", 0.04), ("b6-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "ol")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        shp=dict(preset="shepherd", brows=True, s=0.0), str1=dict(preset="man1", robe=(0.52, 0.16, 0.14), brows=True, s=0.0), hir=dict(preset="man4", robe=(0.30, 0.34, 0.44), beard=False, brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), flk=dict(kind="sheepflock", vis=0.0), stf=dict(kind="staff", vis=0.0), wlf=dict(kind="wolf", vis=0.0), heartA=dict(kind="heart", vis=0.0), sA=dict(kind="sheep", vis=0.0), bag=dict(kind="purse", vis=0.0),
        nmA=dict(kind="word", vis=0.0, args=dict(text="DAISY", size=0.21, col=(0.62, 0.08, 0.05), glow=0.08)), nmB=dict(kind="word", vis=0.0, args=dict(text="BEN", size=0.21, col=(0.05, 0.16, 0.42), glow=0.08)), nmC=dict(kind="word", vis=0.0, args=dict(text="FLUFFY", size=0.21, col=(0.03, 0.24, 0.16), glow=0.08)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # go ahead, call them
        *place("0", "hill", things=("flk",)), *hill("0"), *flk("0", 0.0, 0.0, 0.0, 0.0, 0.0, 0.68, 1.12), ("m:wont-0.1", "flk", dict(ry=0.9), 0.35), ("m:wont+0.8", "flk", dict(ry=0.0), 0.35),
        # here, sheepy, sheepy!
        *place("b1-0.10", "hill", "str1", things=("flk",)), *hill("b1-0.10"), *who("b1-0.10", "str1", -0.62, -0.35, PI - 0.75, arms=(-0.6, 0.3)), *flk("b1-0.10", 0.40, 1.05, 0.0, 0.0, 0.0, 0.80, 1.0), ("b1+0.1", "str1", dict(arms=(-1.5, 0.7)), 0.3), ("m:nothing-0.1", "str1", dict(arms="down", head=(0, 0.15, 0)), 0.35), ("m:here2-0.1", "str1", dict(arms=(-1.6, 0.6), head=(0, 0, 0)), 0.3), *hop("m:here2+0.2", "str1", 4, 0.06, 0.16),
        ("m:run-0.15", "flk", dict(ry=PI - 0.2, rx=1.0), 0.25), ("m:run+0.1", "flk", dict(y=5.2, sz=1.9), 1.7), ("m:run+0.4", "str1", dict(arms=(-2.2, -0.30)), 0.3),
        # and here comes their shepherd
        *place("b2-0.10", "hill", "shp", things=("stf",)), *hill("b2-0.10"), *who("b2-0.10", "shp", -1.45, 0.0, PI2 - 0.35, joy=0.4), *held("b2-0.10", "stf", "shp.R", 0.0, -0.02, 0.0, 0.92), ("b2-0.05", "shp", dict(x=0.0), 2.2), ("m:yell-0.1", "shp", dict(face=0.0), 0.35), ("m:yell+0.5", "shp", dict(armL=(-0.9, 0.6)), 0.3), ("m:calls-0.05", "shp", dict(armL=(-2.05, -0.25), head=(-0.08, 0, 0)), 0.35),
        *place("m:name-0.12", "hill", things=("flk",)), *hill("m:name-0.12"), *flk("m:name-0.12", 0.0, 0.10, 0.0, 0.0, 0.0, 0.66, 1.0), *[k for i, (n, x, z) in enumerate((("nmA", -0.58, 0.96), ("nmB", 0.0, 1.16), ("nmC", 0.56, 0.96))) for k in thing(f"m:name+{0.35 + 0.42 * i:.2f}", n, x, -0.02, 0.0, 0.05, z) + [(f"m:name+{0.40 + 0.42 * i:.2f}", n, dict(s=1.0), 0.22)]],
        # they come running
        *place("b3-0.10", "hill", "shp", things=("flk", "stf")), *hill("b3-0.10"), *who("b3-0.10", "shp", -0.60, -0.05, PI - 0.8, joy=1.0, arms=(-1.3, 0.6)), *held("b3-0.10", "stf", "shp.R", 0.0, -0.02, 0.0, 0.92), *flk("b3-0.10", 0.45, 4.6, 0.0, 0.0, 1.0, 1.2, 1.0), ("b3-0.05", "flk", dict(y=0.55, sz=0.72), 2.1), ("m:voice+0.0", "flk", dict(rx=0.0), 0.2), ("m:voice-0.1", "shp", dict(face=0.55, armL=(-0.9, 0.3)), 0.4),
        # he walks in front, and they follow
        *place("b4-0.10", "hill", "shp", things=("flk", "stf")), *hill("b4-0.10"), *who("b4-0.10", "shp", -0.80, 0.15, PI2 - 0.25, s=0.98), *held("b4-0.10", "stf", "shp.R", 0.0, -0.02, 0.0, 0.92), ("b4-0.05", "shp", dict(x=0.62), 3.8), *flk("b4-0.10", -2.15, 0.15, 0.0, PI2 - 0.15, 1.0, 0.60, 0.95), ("b4-0.05", "flk", dict(x=-0.62), 3.8),
        # I'm the good shepherd
        *place("b5-0.10", "hill", "jes", things=("sA",)), *hill("b5-0.10"), *who("b5-0.10", "jes", 0.10, 0.0, 0.0, s=1.02), *thing("b5-0.10", "sA", -0.66, 0.10, 0.45, 0.80), ("m:me-0.05", "jes", dict(armL=(-2.0, -0.32)), 0.35), ("m:good+0.0", "jes", dict(arms=(-0.7, 0.75), joy=0.6), 0.4),
        # the wolf, and the man who only did it for the money
        *place("b6-0.10", "hill", "hir", things=("flk", "stf", "bag")), *hill("b6-0.10"), *who("b6-0.10", "hir", 0.42, -0.10, 0.0), *held("b6-0.10", "stf", "hir.R", 0.0, -0.02, 0.0, 0.92), *held("b6-0.10", "bag", "hir.L", 0.0, -0.03, -0.12, 1.0), *flk("b6-0.10", -0.72, 0.75, 0.0, 0.0, 0.0, 0.62, 0.92), *thing("m:wolf-0.5", "wlf", 1.75, 3.1, -PI2 + 0.75, 1.15), ("m:wolf-0.45", "wlf", dict(x=0.78, y=2.5), 1.2), ("m:money+0.0", "hir", dict(armL=(-1.4, 0.15), head=(0.2, 0, 0)), 0.3), ("m:runs-0.75", "hir", dict(face=PI - 0.6, head=(-0.1, 0, 0), arms=(-2.3, 0.4)), 0.25), ("m:runs-0.7", "stf", dict(hold=None, x=0.80, y=-0.20, z=0.05, rx=PI2, ry=0.0, rz=0.25), 0.28), ("m:runs-0.35", "hir", dict(face=-PI2 + 0.1, arms=(-1.6, 0.4)), 0.2), ("m:runs-0.10", "hir", dict(x=-2.6), 1.3), ("m:nothis+0.0", "flk", dict(ry=-0.35), 0.4),
        # but I would give my life for them
        *place("b7-0.10", "hill", "jes", things=("flk", "wlf")), *hill("b7-0.10"), *flk("b7-0.10", -0.02, 1.05, 0.0, 0.0, 0.0, 0.66, 0.92), *who("b7-0.10", "jes", 0.0, -0.05, 0.0, s=1.02, arms=(-0.9, 1.25)), ("b7-0.09", "wlf", dict(vis=0.0), 0.01),
        # I know my sheep
        *place("b8-0.10", "hill", "jes", things=("sA",)), *hill("b8-0.10"), *who("b8-0.10", "jes", 0.36, 0.05, -0.80, kneel=0.75, joy=0.8, armR=(-1.45, 0.10), head=(0.1, 0, 0)), *thing("b8-0.10", "sA", -0.46, 0.0, 0.75, 0.86), *thing("m:they+0.1", "heartA", -0.02, -0.10, 0.0, 0.05, 1.22), ("m:they+0.15", "heartA", dict(s=0.75), 0.35),
        # whose voice would you know?
        *place("b9-0.10", "hill", "pip"), *hill("b9-0.10"), *pip("b9-0.10", 0.0, -0.30, 0.0, s=0.75), ("b9+0.3", "pip", dict(face=0.8), 0.3), ("m:any-0.2", "pip", dict(face=0.0), 0.3), *hop("m:any+0.2", "pip", 2, 0.10, 0.16),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.76), -90, 6, 4.2, 45, 0.08),
        ("b2-0.10", (0.0, 0.2, 0.94), -90, 8, 4.9, 45, 0.05),
        ("m:name-0.12", (0.0, 0.0, 0.94), -90, 5, 4.2, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.84), -90, 6, 4.4, 45, 0.05),
        ("b4-0.10", (0.0, 0.2, 0.92), -90, 8, 4.9, 45, 0.05),
        ("b5-0.10", (0.0, 0.1, 0.92), -90, 6, 5.0, 45, 0.05),
        ("b6-0.10", (-0.05, 0.0, 0.94), -90, 5, 3.9, 45, 0.05),
        ("b7-0.10", (0.0, 0.2, 0.96), -90, 8, 5.0, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 0.94), -90, 6, 4.5, 45, 0.06),
        ("b9-0.10", (0.0, 0.0, 0.84), -90, 5, 3.8, 45, 0.05),
        (None, (0.0, 0.0, 0.62), -90, 7, 4.0, 45, 0.06),
    ],
    sfx=[("m:run+0.0", "zip-up.wav", 0.05), ("m:name+0.4", "ding.wav", 0.05), ("m:name+0.82", "ding.wav", 0.05), ("m:name+1.24", "ding.wav", 0.05), ("m:runs-0.1", "zip-up.wav", 0.05), ("m:they+0.15", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

"""Little Lamb Stories EP145: eighty-five, and he asked for the mountain (Joshua 14:6-15; 15:14). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("tnA", "tnB"), hill=("mtn", "rkA"), sand=("duA", "duB"), out=())
WHO = ("yng", "old", "jos", "jo2", "g1", "g2", "s1", "s2", "s3", "pip")
THINGS = ("gst", "chr", "plA", "plB", "plC", "stf", "sunb", "rkB", "flg", "heartA", "bskt", "dst")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["gst"]["vis"] > 0.5:
        st.P.guests_pose(st.A["gst"]["root"], t)


def camp(t):
    return thing(t, "tnA", -1.15, 1.9, 0.15, 1.05) + thing(t, "tnB", 1.25, 2.2, -0.2, 1.05)


def hill(t, x=0.0, y=3.0):
    return thing(t, "mtn", x, y) + thing(t, "rkA", -1.45, 1.4, 0.3, 1.1)


def sand(t):
    return thing(t, "duA", -1.2, 1.9, 0.2, 1.5) + thing(t, "duB", 1.2, 2.3, -0.2, 1.7)


EP = dict(
    slug="caleb", title="GIVE ME THE MOUNTAIN", ref="Joshua 14",
    verse=["\u201cNow therefore give me", "this mountain\u2026\u201d"],
    verse_ref="JOSHUA 14:12 (KJV)",
    vo=dict(
        text=("He was eighty-five years old. And he asked for the mountain with the giants on it.\n"
              "Forty-five years before, twelve men went to look at the land. And ten of them said, \"There are giants! We can't do it!\"\n"
              "But Caleb said, \"Yes, we can.\"\n"
              "And nobody listened. So they all walked around in the desert, for years and years and years.\n"
              "And now he was old. And they were giving out the land. And everybody got a piece.\n"
              "And he could have asked for something nice and flat. With a chair.\n"
              "But Caleb said, \"I'm as strong today as I was back then. So give me that mountain!\"\n"
              "And the giants? Oh, they were still up there.\n"
              "And he went up. And he won.\n"
              "So what are you not too old for?"),
        beats=["He was eighty-five years", "Forty-five years before, twelve", "But Caleb said, \"Yes,", "And nobody listened. So", "And now he was", "And he could have", "But Caleb said, \"I'm", "And the giants? Oh,", "And he went up.", "So what are you"],
        marks={"asked": "And he asked", "giants": "with the giants on it", "ten": "And ten of them", "there": "\"There are giants", "cant": "We can't do it", "yes": "\"Yes, we can", "walk": "So they all walked", "giving": "And they were giving", "piece": "And everybody got", "flat": "something nice and flat", "chair": "With a chair", "strong": "\"I'm as strong", "give": "So give me", "still": "they were still", "won": "And he won", "what": "So what are you"},
        hold=3.6),
    music=dict(sad="m:there", resolve="m:give"),
    card_y=150, endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:walk-0.12", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:give+0.0", "b7-0.25", "THAT MOUNTAIN!")],
    clip_ok=[(n, "*") for n in THINGS + ("tnA", "tnB", "mtn", "rkA", "duA", "duB")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        yng=dict(preset="man4", robe=(0.30, 0.48, 0.26), hair=(0.30, 0.18, 0.09), brows=True, sash=(0.86, 0.62, 0.24), s=0.0), old=dict(preset="man4", robe=(0.30, 0.48, 0.26), hair=(0.90, 0.88, 0.84), brows=True, sash=(0.86, 0.62, 0.24), s=0.0), jos=dict(preset="man4", robe=(0.62, 0.26, 0.18), hair=(0.16, 0.10, 0.07), brows=True, sash=(0.88, 0.70, 0.34), s=0.0), jo2=dict(preset="man4", robe=(0.62, 0.26, 0.18), hair=(0.62, 0.60, 0.57), brows=True, sash=(0.88, 0.70, 0.34), s=0.0),
        g1=dict(preset="giant", robe=(0.36, 0.22, 0.44), s=0.0), g2=dict(preset="giant", robe=(0.22, 0.32, 0.26), s=0.0), s1=dict(preset="man1", brows=True, s=0.0), s2=dict(preset="man2", brows=True, s=0.0), s3=dict(preset="man3", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tnA=dict(kind="camptent", vis=0.0), tnB=dict(kind="camptent", vis=0.0, args=dict(shut=True)), mtn=dict(kind="sinai", vis=0.0, args=dict(h=2.5, r=2.1)), rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="boulder", vis=0.0, args=dict(r=0.40)), duA=dict(kind="dune", vis=0.0), duB=dict(kind="dune", vis=0.0), gst=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 4), (0.44, 5), (0.88, 4)))), chr=dict(kind="chair", vis=0.0), plA=dict(kind="landplot", vis=0.0), plB=dict(kind="landplot", vis=0.0), plC=dict(kind="landplot", vis=0.0), stf=dict(kind="staff", vis=0.0), sunb=dict(kind="sunball", vis=0.0), flg=dict(kind="staff", vis=0.0), heartA=dict(kind="heart", vis=0.0), bskt=dict(kind="grapebasket", vis=0.0), dst=dict(kind="dust", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # eighty-five, and he asked for the mountain with the giants on it
        *place("0", "hill", "old", things=("stf",)), *hill("0", 0.75, 3.2), *who("0", "old", -0.32, 0.0, 0.25, s=1.0), *held("0", "stf", "old.R", 0.0, -0.05, 0.10, 1.0), ("m:asked-0.1", "old", dict(armL=(-1.9, 0.5), face=0.6, joy=0.8), 0.4),
        *place("m:giants-0.15", "hill", "g1", "g2"), *hill("m:giants-0.15", 0.0, 3.6), *who("m:giants-0.15", "g1", -0.50, 0.2, 0.2, s=1.30, arms="hips"), *who("m:giants-0.15", "g2", 0.55, 0.35, -0.2, s=1.25, arms=(-1.2, -0.30)),
        # twelve men went to look at the land. Ten said: giants!
        *place("b1-0.10", "camp", "s1", "s2", "s3", things=("gst", "bskt")), *camp("b1-0.10"), *who("b1-0.10", "s1", -0.62, 0.0, 0.35), *who("b1-0.10", "s2", 0.0, -0.10, 0.0), *who("b1-0.10", "s3", 0.62, 0.0, -0.35), *thing("b1-0.10", "gst", 0.0, 0.70),
        ("m:ten-0.1", "s1", dict(armL=(-0.75, 1.0), armR=(-0.75, 0.10)), 0.3), ("m:there-0.05", "s2", dict(arms=(-2.6, 0.5)), 0.25), ("m:there+0.1", "s1", dict(arms=(-2.1, -0.28), sad=0.8), 0.3), ("m:there+0.2", "s3", dict(arms=(-2.1, -0.28), sad=0.8), 0.3), ("m:cant+0.0", "s2", dict(arms=(-1.3, 0.5), sad=1.0), 0.25), *shake("m:cant+0.2", "s2", 5),
        # but Caleb said: yes, we can
        *place("b2-0.10", "camp", "yng", "jos"), *camp("b2-0.10"), *who("b2-0.10", "yng", 0.0, -0.10, 0.0, s=1.04), *who("b2-0.10", "jos", 0.62, 0.55, -0.3), ("m:yes-0.05", "yng", dict(armL=(-2.5, 0.25), joy=1.0), 0.25), *nod("m:yes+0.3", "jos", 4),
        # nobody listened. So they walked, for years and years
        *place("b3-0.10", "camp", "yng", "s1", "s2", "s3"), *camp("b3-0.10"), *who("b3-0.10", "yng", 0.0, 0.0, 0.0, sad=0.5, arms=(-0.75, 0.9)), *who("b3-0.10", "s1", -0.72, 0.35, -PI2 - 0.3), *who("b3-0.10", "s2", 0.72, 0.35, PI2 + 0.3), *who("b3-0.10", "s3", 0.0, 0.90, PI),
        *place("m:walk-0.12", "sand", "s1", "yng", "s2", "s3", things=("sunb", "stf")), *sand("m:walk-0.12"), *thing("m:walk-0.12", "sunb", -1.0, 3.8, 0.0, 0.9, 2.55), ("m:walk-0.05", "sunb", dict(x=0.9), 5.0), *[k for i, (n, y) in enumerate((("s1", 0.10), ("yng", -0.10), ("s2", 0.20), ("s3", 0.0))) for k in who("m:walk-0.12", n, -1.35 + 0.62 * i - 0.6, y, PI2 - 0.15, sad=0.6, head=(0.2, 0, 0)) + [("m:walk-0.05", n, dict(x=-1.35 + 0.62 * i + 1.0), 5.0)]], *held("m:walk-0.12", "stf", "yng.R", 0.0, -0.05, 0.10, 1.0),
        # now he was old, and they were giving out the land
        *place("b4-0.10", "camp", "old", things=("stf",)), *camp("b4-0.10"), *who("b4-0.10", "old", 0.0, 0.0, 0.0, s=1.02), *held("b4-0.10", "stf", "old.R", 0.0, -0.05, 0.10, 1.0),
        *place("m:giving-0.12", "camp", "jo2", "s1", "s2", things=("plA", "plB", "plC")), *camp("m:giving-0.12"), *who("m:giving-0.12", "jo2", 0.0, 0.62, 0.0, arms=(-0.9, 0.6)), *who("m:giving-0.12", "s1", -0.78, 0.30, 0.5), *who("m:giving-0.12", "s2", 0.78, 0.30, -0.5), *thing("m:giving-0.12", "plA", -0.72, -0.45, 0.0, 0.0, 0.02), *thing("m:giving-0.12", "plB", 0.0, -0.45, 0.0, 0.0, 0.02), *thing("m:giving-0.12", "plC", 0.72, -0.45, 0.0, 0.0, 0.02), *[(f"m:giving+{0.15 + 0.35 * i:.2f}", n, dict(s=0.70), 0.25) for i, n in enumerate(("plA", "plC", "plB"))], ("m:piece+0.0", "s1", dict(joy=1.0, arms=(-1.8, 0.5)), 0.3), ("m:piece+0.15", "s2", dict(joy=1.0, arms=(-1.8, 0.5)), 0.3),
        # something nice and flat. With a chair
        *place("b5-0.10", "camp", "old", things=("plA",)), *camp("b5-0.10"), *who("b5-0.10", "old", -0.42, -0.05, 0.35, armL=(-2.05, -0.22)), *thing("b5-0.10", "plA", 0.38, 0.05, 0.0, 0.0, 0.02), ("m:flat-0.2", "plA", dict(s=1.1), 0.3), *thing("m:chair-0.05", "chr", 0.38, 0.10, -0.2, 0.05, 0.09), ("m:chair+0.0", "chr", dict(s=0.85), 0.25), ("m:chair+0.3", "old", dict(head=(0.1, 0, 0.35)), 0.3),
        # as strong as I was. Give me that mountain!
        *place("b6-0.10", "camp", "old", "jo2"), *camp("b6-0.10"), *who("b6-0.10", "old", -0.44, 0.0, PI2 - 0.75), *who("b6-0.10", "jo2", 0.52, 0.05, -PI2 + 0.55), ("m:strong-0.1", "old", dict(arms=(-2.0, 0.75), joy=0.8), 0.3), ("m:strong+1.6", "old", dict(arms="hips"), 0.3), ("m:strong+1.7", "jo2", dict(arms=(-0.75, 0.9)), 0.35),
        *place("m:give-0.12", "hill", "old", "jo2"), *hill("m:give-0.12", 0.55, 3.2), *who("m:give-0.12", "old", -0.40, 0.0, PI2 + 0.55, s=1.0, armL=(-1.85, 0.35)), *who("m:give-0.12", "jo2", 0.62, -0.05, -0.55, arms=(-2.1, -0.28)),
        # they were still up there
        *place("b7-0.10", "hill", "g1", "g2"), *hill("b7-0.10", 0.0, 3.6), *who("b7-0.10", "g1", -0.52, 0.2, 0.35, s=1.32, arms="hips"), *who("b7-0.10", "g2", 0.55, 0.35, -0.35, s=1.27, arms="hips"), ("m:still-0.1", "g1", dict(armL=(-2.4, 0.4)), 0.3), *[(f"m:still+{0.2 + 0.2 * i:.1f}", "g1", dict(armL=(-2.4, 0.15 if i % 2 else 0.6)), 0.2) for i in range(5)], ("m:still+0.3", "g2", dict(head=(0.10, 0, 0)), 0.3),
        # and he went up. And he won
        *place("b8-0.10", "hill", "old", things=("stf",)), *hill("b8-0.10", 0.0, 2.6), *who("b8-0.10", "old", -1.1, 0.0, PI2 + 0.3, lean=0.12), *held("b8-0.10", "stf", "old.R", 0.0, -0.05, 0.10, 1.0), ("b8-0.05", "old", dict(x=0.0, y=0.25), 0.9),
        *place("m:won-0.12", "hill", "old", things=("rkB",)), *thing("m:won-0.12", "rkA", -1.35, 1.6, 0.3, 1.3), ("m:won-0.12", "mtn", dict(vis=0.0), 0.04), *thing("m:won-0.12", "rkB", 0.0, 0.0, 0.0, 1.30, 0.06), *who("m:won-0.12", "old", 0.0, 0.0, 0.0, s=1.0, z=0.50, arms="up", joy=1.0), *[(f"m:won+{0.1 + 0.18 * i:.2f}", "old", dict(z=0.62 if i % 2 == 0 else 0.50), 0.17) for i in range(6)],
        # what are you not too old for?
        *place("b9-0.10", "hill", "old", "pip", things=("stf",)), *hill("b9-0.10", 0.55, 3.4), *who("b9-0.10", "old", -0.42, 0.05, 0.35, joy=0.8), *held("b9-0.10", "stf", "old.R", 0.0, -0.05, 0.10, 1.0), *pip("b9-0.10", 0.38, -0.30, -0.5, s=0.72), ("m:what-0.1", "pip", dict(face=0.0), 0.35), ("m:what+0.2", "old", dict(armL=(-1.2, 0.3), face=0.1), 0.35), *nod("m:what+0.9", "pip", 3),
    ],
    shots=[
        ("m:giants-0.15", (0.0, 0.2, 1.12), -90, 3, 4.6, 45, 0.05),
        ("b1-0.10", (0.0, 0.2, 1.05), -90, 3, 5.4, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.94), -90, 6, 4.7, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.00), -90, 5, 3.9, 45, 0.05),
        ("m:walk-0.12", (0.0, 0.2, 0.92), -90, 6, 4.8, 45, 0.05),
        ("b4-0.10", (0.0, 0.2, 1.16), -90, 5, 5.2, 45, 0.04),
        ("m:giving-0.12", (0.0, 0.0, 1.00), -90, 5, 3.7, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.76), -90, 11, 4.7, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.86), -90, 7, 4.2, 45, 0.05),
        ("m:give-0.12", (0.0, 0.0, 0.94), -90, 5, 4.1, 45, 0.05),
        ("b7-0.10", (0.0, 0.2, 1.22), -90, 3, 5.0, 45, 0.05),
        ("b8-0.10", (0.0, 0.2, 1.05), -90, 3, 5.2, 45, 0.05),
        ("m:won-0.12", (0.0, 0.2, 1.10), -90, 4, 4.8, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 1.15), -90, 3, 4.4, 45, 0.05),
        (None, (0.0, 0.0, 0.85), -90, 5, 4.3, 45, 0.06),
    ],
    sfx=[("m:giants-0.1", "stomp.wav", 0.06), ("m:giving+0.15", "clonk.wav", 0.05), ("m:giving+0.5", "clonk.wav", 0.05), ("m:giving+0.85", "clonk.wav", 0.05), ("m:chair+0.0", "clonk.wav", 0.05), ("m:give+0.0", "quake.wav", 0.05), ("m:won+0.0", "shofar_short.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

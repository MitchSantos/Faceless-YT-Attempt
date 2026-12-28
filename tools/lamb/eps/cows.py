"""Little Lamb Stories EP154: the cows that brought the ark home (1 Samuel 6:7-13). Family-friendly; what happened to the cows afterwards is left out."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("rkA", "ol"), camp=("tnA", "tnB"), home=("hA", "fnc"), field=("fdA", "fdB"), out=())
WHO = ("ph1", "ph2", "ph3", "i1", "i2", "ikd", "pip")
THINGS = ("crt", "ark", "caA", "caB", "wrA", "wrB", "wrC", "sgH", "sgI", "gl", "shA", "shB", "coA", "qst", "sunb", "gst")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    """rx of the cart = are the cows walking (1) or standing (0)."""
    if st.state["crt"]["vis"] > 0.5:
        st.P.cowcart_pose(st.A["crt"]["root"], t, st.state["crt"]["rx"])
        st.A["crt"]["root"].rotation_euler = (0, 0, st.state["crt"]["rz"])


def road(t):
    return thing(t, "rkA", -1.45, 2.4, 0.4, 1.1) + thing(t, "ol", 1.40, 2.6, 0.0, 1.2)


def camp(t):
    return thing(t, "tnA", -1.05, 2.3, 0.2, 1.7) + thing(t, "tnB", 1.10, 2.6, -0.2, 1.8)


def team(t, x, y, s=1.0, walk=1.0):
    """The two cows with the cart, and the ark on it."""
    return thing(t, "crt", x, y, 0.0, s, 0.0, rx=walk) + thing(t, "ark", x, y + 1.52 * s, 0.0, s, -0.28 * s)


def go(t, x, y, d):
    """Both roll to (x, y)."""
    return [(t, "crt", dict(x=x, y=y), d), (t, "ark", dict(x=x, y=y + 1.52), d)]


EP = dict(
    slug="cows", title="TWO COWS, NO DRIVER", ref="1 Samuel 6",
    verse=["\u201cAnd the kine took the straight way\u2026", "and turned not aside to the right hand", "or to the left\u2026\u201d"],
    verse_ref="1 SAMUEL 6:12 (KJV)",
    vo=dict(
        text=("Two cows. No driver. And a whole country was watching.\n"
              "The Philistines had taken God's golden box, the ark. And ever since, everything went wrong for them.\n"
              "\"Is it God?\" they said. \"Or is it just bad luck? Let's do a test.\"\n"
              "So they took two mother cows, that had never pulled a cart before. And they left their babies at home.\n"
              "\"If they turn around, and go back to their babies,\" they said, \"it was only bad luck.\"\n"
              "\"But if they go straight to Israel... it was God.\"\n"
              "And a mother cow always goes back to her baby. And then... they let go.\n"
              "And the cows walked. Straight down the road! They were mooing the whole way. But they didn't turn left. And they didn't turn right.\n"
              "And the people of Israel were out in the field, cutting the wheat. And they looked up. And the ark was coming home!\n"
              "So what would it take, for you to believe it?"),
        beats=["Two cows. No driver.", "The Philistines had taken", "\"Is it God?\" they", "So they took two", "\"If they turn around,", "\"But if they go", "And a mother cow", "And the cows walked.", "And the people of", "So what would it"],
        marks={"nod": "No driver", "watch": "And a whole country", "box": "had taken God's", "wrong": "everything went wrong", "is": "\"Is it God", "luck": "\"Or is it just", "test": "Let's do a test", "took": "So they took", "babies": "And they left their babies", "turn": "\"If they turn", "bad": "\"it was only", "straight": "\"But if they go", "god": "it was God", "always": "And a mother cow", "go": "they let go", "walk": "And the cows walked", "down": "Straight down", "left": "But they didn't turn left", "right": "And they didn't turn right", "wheat": "cutting the wheat", "look": "And they looked up", "home": "And the ark was", "what": "So what would it", "bel": "for you to believe"},
        hold=3.6),
    music=dict(sad="m:wrong", resolve="m:look"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:wrong-0.12", "storm", 0.04), ("b2-0.10", "story", 0.04)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "ol", "tnA", "tnB", "hA", "fnc", "fdA", "fdB")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        ph1=dict(preset="man4", robe=(0.52, 0.24, 0.34), hair=(0.10, 0.07, 0.05), brows=True, s=0.0), ph2=dict(preset="man1", robe=(0.30, 0.30, 0.50), cloth=(0.78, 0.52, 0.30), brows=True, s=0.0), ph3=dict(preset="man4", robe=(0.60, 0.44, 0.18), hair=(0.32, 0.18, 0.09), brows=True, s=0.0), i1=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), i2=dict(preset="woman2", robe=(0.40, 0.50, 0.42), brows=True, s=0.0), ikd=dict(preset="girl", brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), tnA=dict(kind="tent", vis=0.0), tnB=dict(kind="tent", vis=0.0), hA=dict(kind="house", vis=0.0), fnc=dict(kind="fence", vis=0.0), fdA=dict(kind="field", vis=0.0), fdB=dict(kind="field", vis=0.0),
        crt=dict(kind="cowcart", vis=0.0), ark=dict(kind="covenant", vis=0.0), caA=dict(kind="ox", vis=0.0), caB=dict(kind="ox", vis=0.0), wrA=dict(kind="worry", vis=0.0), wrB=dict(kind="worry", vis=0.0), wrC=dict(kind="worry", vis=0.0), sgH=dict(kind="signpost", vis=0.0, args=dict(text="HOME", size=0.15, col=(0.05, 0.02, 0.01))), sgI=dict(kind="signpost", vis=0.0, args=dict(text="ISRAEL", size=0.13, col=(0.05, 0.02, 0.01))), gl=dict(kind="glow", vis=0.0, args=dict(power=8.0, r=0.6, count=80, size=0.4)), shA=dict(kind="sheaf", vis=0.0), shB=dict(kind="sheaf", vis=0.0), coA=dict(kind="ox", vis=0.0), qst=dict(kind="word", vis=0.0, args=dict(text="?", size=0.6, col=(0.62, 0.08, 0.05), glow=0.10)), sunb=dict(kind="sunball", vis=0.0), gst=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 7), (0.44, 8), (0.88, 7)))), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # two cows, no driver
        *place("0", "road", things=("crt", "ark")), *road("0"), *team("0", 0.0, 2.2), *go("0.05", 0.0, 0.35, 4.6),
        *place("m:watch-0.12", "road", things=("crt", "ark", "gst")), *thing("m:watch-0.12", "rkA", -1.45, 2.4, 0.4, 1.1), ("m:watch-0.12", "ol", dict(vis=0.0), 0.02), *team("m:watch-0.12", 0.0, -0.35, 0.92), *thing("m:watch-0.12", "gst", 0.0, 2.2, 0.0, 0.95), *go("m:watch-0.05", 0.0, -0.75, 1.6),
        # the Philistines had taken the ark
        *place("b1-0.10", "camp", "ph1", "ph2", things=("ark", "gl")), *camp("b1-0.10"), *thing("b1-0.10", "ark", 0.0, 0.55, PI2, 0.85, -0.55), *thing("b1-0.10", "gl", 0.0, 0.4, 0.0, 0.8, 0.7), *who("b1-0.10", "ph1", -0.60, -0.10, 0.5, arms="hips", joy=1.0, s=0.94), *who("b1-0.10", "ph2", 0.60, -0.10, -0.5, joy=1.0, s=0.94), ("m:box+0.2", "ph2", dict(armL=(-2.4, 0.4)), 0.3),
        *place("m:wrong-0.12", "camp", "ph1", "ph2", "ph3", things=("wrA", "wrB", "wrC")), *camp("m:wrong-0.12"), *[k for n, w, x, y, f in (("ph1", "wrA", -0.66, 0.0, 0.3), ("ph2", "wrB", 0.0, -0.15, 0.0), ("ph3", "wrC", 0.66, 0.0, -0.3)) for k in who("m:wrong-0.12", n, x, y, f, sad=1.0, head=(0.22, 0, 0)) + thing("m:wrong-0.12", w, x, y, 0.0, 0.0, 1.52) + [("m:wrong+0.0", w, dict(s=0.95), 0.25)]], ("m:wrong+0.5", "ph2", dict(arms=(-2.45, 0.0)), 0.3), *shake("m:wrong+0.7", "ph3", 5),
        # is it God, or is it just bad luck?
        *place("b2-0.10", "camp", "ph1", "ph2", "ph3"), *camp("b2-0.10"), *who("b2-0.10", "ph1", -0.62, 0.0, PI2 - 0.6), *who("b2-0.10", "ph2", 0.0, 0.40, 0.0), *who("b2-0.10", "ph3", 0.62, 0.0, -PI2 + 0.6), ("m:is-0.05", "ph1", dict(armL=(-2.6, 0.2), head=(-0.15, 0, 0)), 0.3), ("m:luck-0.05", "ph3", dict(arms=(-0.75, 0.9), head=(0, 0.14, 0)), 0.3), ("m:luck-0.05", "ph1", dict(armL="down", head=(0, 0, 0)), 0.3), ("m:test-0.05", "ph2", dict(armL=(-2.4, 0.35), joy=0.8), 0.25), *hop("m:test+0.0", "ph2", 1, 0.08),
        # two mother cows; and their babies stayed at home
        *place("m:took-0.12", "camp", "ph1", "ph2", things=("crt", "ark")), *camp("m:took-0.12"), *team("m:took-0.12", 0.0, -0.10, 1.0, 0.0), *who("m:took-0.12", "ph1", -0.92, 0.05, PI2 - 0.4, s=0.90, armL=(-1.1, 0.15)), *who("m:took-0.12", "ph2", 0.92, 0.05, -PI2 + 0.4, s=0.90),
        *place("m:babies-0.12", "home", things=("caA", "caB")), *thing("m:babies-0.12", "hA", 0.0, 1.9, 0.0, 1.5), *thing("m:babies-0.12", "fnc", 0.0, -0.42, 0.0, 1.15), *thing("m:babies-0.12", "caA", -0.32, 0.35, 0.25, 0.60), *thing("m:babies-0.12", "caB", 0.34, 0.45, -0.25, 0.55), *[(f"m:babies+{0.5 + 0.35 * i:.2f}", "caA", dict(rz=0.45 if i % 2 else 0.15), 0.3) for i in range(4)],
        # if they turn around: bad luck. If they go straight to Israel: God
        *place("b4-0.10", "road", "ph1", "ph2", things=("sgH", "caA")), *road("b4-0.10"), *thing("b4-0.10", "sgH", 0.45, 0.50, 0.0, 1.25), *thing("b4-0.10", "caA", 0.02, 1.0, 0.25, 0.55), *who("b4-0.10", "ph1", -0.55, -0.05, 0.55, s=0.98, armL=(-1.4, 0.3)), *who("b4-0.10", "ph2", -0.95, 0.60, 0.6, s=0.90), ("m:bad-0.05", "ph1", dict(arms=(-0.75, 0.9), head=(0, 0.14, 0), face=0.2), 0.3),
        *place("m:straight-0.12", "road", "ph1", "ph2", things=("sgI", "sunb")), *road("m:straight-0.12"), *thing("m:straight-0.12", "sgI", 0.45, 0.50, 0.0, 1.25), *thing("m:straight-0.12", "sunb", 0.55, 4.0, 0.0, 0.9, 1.75), *who("m:straight-0.12", "ph1", -0.55, -0.05, 0.55, s=0.98, armL=(-1.4, 0.3)), *who("m:straight-0.12", "ph2", -0.95, 0.60, 0.6, s=0.90), ("m:god-0.05", "ph1", dict(armL="down", arms=(-0.3, 0.1), head=(-0.22, 0, 0)), 0.4), ("m:god+0.1", "ph2", dict(head=(-0.22, 0, 0)), 0.4),
        # and then they let go
        *place("m:always-0.12", "road", "ph1", "ph3", things=("crt", "ark")), *road("m:always-0.12"), *team("m:always-0.12", 0.0, 0.05, 1.0, 0.0), *who("m:always-0.12", "ph1", -0.80, -0.10, PI2 - 0.3, s=0.92, armL=(-1.2, -0.1)), *who("m:always-0.12", "ph3", 0.80, -0.10, -PI2 + 0.3, s=0.92, armR=(-1.2, -0.1)), ("m:go-0.05", "ph1", dict(arms=(-2.2, 0.5), x=-0.94), 0.25), ("m:go-0.05", "ph3", dict(arms=(-2.2, 0.5), x=0.92), 0.25),
        # straight down the road
        *place("m:walk-0.12", "road", "ph1", "ph3", things=("crt", "ark")), *road("m:walk-0.12"), *team("m:walk-0.12", 0.0, 1.0), *who("m:walk-0.12", "ph1", -0.95, 1.7, 0.4, s=0.90), *who("m:walk-0.12", "ph3", 0.95, 1.7, -0.4, s=0.90), *go("m:walk-0.05", 0.0, 0.0, 3.6), ("m:walk+1.0", "ph1", dict(arms=(-0.7, 0.9)), 0.3), ("m:walk+1.4", "ph3", dict(arms=(-2.4, 0.05)), 0.3),
        *place("m:left-0.12", "road", things=("crt", "ark", "sgH", "sgI")), *road("m:left-0.12"), ("m:left-0.12", "sgI", dict(vis=0.0), 0.02), *thing("m:left-0.12", "sgH", 0.86, 1.5, -0.1, 1.0), *team("m:left-0.12", 0.0, 0.7), *go("m:left-0.05", 0.0, -0.45, 3.4),
        # the people of Israel were cutting the wheat
        *place("b8-0.10", "field", "i1", "i2", "ikd", things=("shA", "shB")), *thing("b8-0.10", "fdA", -1.0, 1.7, 0.0, 1.1), *thing("b8-0.10", "fdB", 1.0, 1.9, 0.0, 1.1), *thing("b8-0.10", "shA", -1.02, 0.05, 0.0, 1.0), *thing("b8-0.10", "shB", 1.02, 0.05, 0.0, 1.0), *who("b8-0.10", "i1", -0.42, 0.05, 0.4, lean=0.20, arms=(-0.8, 0.05), head=(0.15, 0, 0)), *who("b8-0.10", "i2", 0.45, 0.10, -0.4, s=0.90, lean=0.20, arms=(-0.8, 0.05), head=(0.15, 0, 0)), *who("b8-0.10", "ikd", 0.02, -0.30, 0.0, s=0.90, lean=0.12), *[(f"b8+{0.3 + 0.5 * i:.1f}", n, dict(lean=0.06 if i % 2 else 0.24), 0.45) for i in range(5) for n in ("i1", "i2")], *[(f"m:look+{0.08 * i:.2f}", n, dict(lean=0.0, arms="down", head=(-0.05, 0, 0), face=0.0), 0.3) for i, n in enumerate(("ikd", "i1", "i2"))],
        *place("m:home-0.12", "field", "i1", "i2", "ikd", things=("crt", "ark", "gl")), *thing("m:home-0.12", "fdA", -1.35, 2.2, 0.0, 1.0), *thing("m:home-0.12", "fdB", 1.35, 2.2, 0.0, 1.0), *team("m:home-0.12", 0.0, 0.9), *go("m:home-0.05", 0.0, 0.35, 2.6), *thing("m:home-0.12", "gl", 0.0, 1.6, 0.0, 0.9, 0.9), *who("m:home-0.12", "i1", -0.95, 0.85, PI2 - 0.7, s=0.90, joy=1.0, arms=(-2.5, 0.4)), *who("m:home-0.12", "i2", 0.92, 0.45, -PI2 + 0.7, s=0.88, joy=1.0, arms=(-2.5, 0.4)), *who("m:home-0.12", "ikd", -0.78, -0.10, 0.6, s=0.88, joy=1.0, arms=(-2.5, 0.4)), *hop("m:home+0.1", "ikd", 5, 0.10), *hop("m:home+0.2", "i1", 4, 0.07),
        # what would it take for you to believe it?
        *place("b9-0.10", "road", "pip", things=("coA",)), *road("b9-0.10"), *thing("b9-0.10", "coA", -0.36, 0.25, 0.25, 0.85), *pip("b9-0.10", 0.44, -0.30, -0.8, s=0.72), ("m:what+0.5", "pip", dict(face=0.0), 0.35), *nod("m:bel+0.2", "pip", 3),
    ],
    shots=[
        ("m:watch-0.12", (0.0, 0.0, 0.86), -90, 9, 5.0, 45, 0.04),
        ("b1-0.10", (0.0, 0.6, 1.00), -90, 13, 6.0, 45, 0.04),
        ("m:wrong-0.12", (0.0, 0.0, 0.86), -90, 6, 4.9, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.98), -90, 5, 4.5, 45, 0.05),
        ("m:took-0.12", (0.0, 0.1, 0.92), -90, 5, 4.4, 45, 0.05),
        ("m:babies-0.12", (0.0, 0.1, 0.78), -90, 9, 5.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.1, 0.62), -90, 7, 4.2, 45, 0.05),
        ("m:straight-0.12", (0.0, 0.1, 0.92), -90, 6, 4.8, 45, 0.05),
        ("m:always-0.12", (0.0, 0.1, 0.92), -90, 6, 4.8, 45, 0.05),
        ("m:walk-0.12", (0.0, 0.0, 0.78), -90, 8, 5.4, 45, 0.05),
        ("m:left-0.12", (0.0, 0.3, 0.82), -90, 11, 5.4, 45, 0.04),
        ("b8-0.10", (0.0, 0.3, 0.80), -90, 17, 5.2, 45, 0.04),
        ("m:home-0.12", (0.0, 0.1, 0.80), -90, 7, 4.7, 45, 0.05),
        ("b9-0.10", (0.0, 0.3, 0.92), -90, 10, 5.8, 45, 0.05),
        (None, (0.0, 0.0, 0.66), -90, 6, 4.1, 45, 0.06),
    ],
    sfx=[("m:wrong+0.0", "clonk_big.wav", 0.05), ("m:test-0.05", "ding.wav", 0.05), ("m:home-0.05", "shofar_short.wav", 0.05), ("m:home+0.6", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

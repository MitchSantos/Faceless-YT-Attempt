"""Little Lamb Stories EP85: Esau, Jacob and the most expensive bowl of soup (Genesis 25:24-34). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("tent", "pot", "steam", "stl"), rich=("tentB",), hunt=("bs1", "bs2"), out=())
WHO = ("jac", "esau", "isaac", "pip")
THINGS = ("bowl", "bow", "bag", "twins", "sh1", "sh2", "sh3", "ox1", "cam", "chest", "gleam", "ldl", "spark", "cr", "hare")
place = places(SETS, WHO, THINGS)
PX, PY = 0.30, 0.30


def machinery(st, t):
    if not hasattr(st, "K"):
        st.K = dict(wisp=[o for o in st.family(st.A["steam"]["root"]) if "_wisp" in o.name], soup=[o for o in st.family(st.A["bowl"]["root"]) if o.name.split(".")[0].endswith("_soup")][0])
        for i, o in enumerate(st.K["wisp"]):
            o["i"], o["x0"], o["y0"], o["s0"] = i, o.location.x, o.location.y, o.scale.x
    if st.state["bow"]["vis"] > 0.5:
        st.P.bow_pose(st.A["bow"]["root"], st.state["bow"]["look"], 1.0 if st.state["bow"]["look"] > 0.01 else 0.0)
    if st.state["steam"]["vis"] > 0.5:
        for o in st.K["wisp"]:
            u = (t * 0.42 + o["i"] * 0.131) % 1.0
            o.location = (o["x0"] * (0.5 + u) + 0.03 * math.sin(6 * u + o["i"]), o["y0"] * (0.5 + u), 0.62 * u)
            k = o["s0"] * (0.35 + 0.9 * u) * min(1.0, 6 * u) * min(1.0, 3.0 * (1 - u))
            o.scale = (max(1e-4, k),) * 3
    k = 1.0 - min(1.0, max(0.0, st.state["bowl"]["look"]))
    st.K["soup"].scale = (max(1e-3, k), max(1e-3, k), max(1e-3, k))
    st.K["soup"].location.z = 0.084 - 0.055 * (1 - k)


def pot(t, x=PX, y=PY, tent=True):
    return thing(t, "pot", x, y, 0.0, 1.15) + [(t, "steam", dict(vis=1.0, x=x, y=y, z=0.48, s=0.9), 0.04)] + (thing(t, "tent", 0.0, 1.95, 0.05, 1.45) if tent else [(t, "tent", dict(vis=0.0), 0.04)]) + [(t, "stl", dict(vis=0.0), 0.04)]


def flock(t, x, y, k=1.0):
    """What the first one gets."""
    return thing(t, "sh1", x - 0.42, y - 0.05, 0.35, 0.85) + thing(t, "sh2", x + 0.05, y + 0.32, -0.1, 0.85) + thing(t, "sh3", x + 0.48, y - 0.02, -0.3, 0.85) + thing(t, "ox1", x - 0.35, y + 0.95, 0.30, 0.95) + thing(t, "cam", x + 0.52, y + 1.05, -0.25, 0.85) + thing(t, "chest", x + 0.02, y - 0.38, 0.0, 0.9)


EP = dict(
    slug="soup", title="THE MOST EXPENSIVE SOUP", ref="Genesis 25",
    verse=["\u201c\u2026he did eat and drink, and rose up,", "and went his way.\u201d"],
    verse_ref="GENESIS 25:34 (KJV)",
    vo=dict(
        text=("This is the most expensive bowl of soup in the whole world.\n"
              "Jacob and Esau were twins. Esau came out first. And Jacob came right behind him, holding on to his foot.\n"
              "And being first meant something. One day, Esau would get the biggest part of everything their father had.\n"
              "Now, Esau was a hunter. And one day he came home, and he was so hungry. And Jacob was making soup. Red soup, with lentils.\n"
              "\"Give me some of that! I'm starving!\" \"Sure,\" said Jacob. \"If you give me your place. As the first one.\"\n"
              "\"I'm about to die!\" said Esau. \"What good is it to me?\" \"Promise?\" \"I promise.\"\n"
              "And he ate. And he drank. And he got up, and he left.\n"
              "The soup was gone in ten minutes. And what he gave away was gone, too. For the rest of his life.\n"
              "So what would you never trade... no matter how hungry you are?"),
        beats=["This is the most", "Jacob and Esau were", "And being first meant", "Now, Esau was a", "\"Give me some of", "\"I'm about to die!\"", "And he ate. And", "The soup was gone", "So what would you"],
        marks={"esau": "Esau came out", "jacob": "And Jacob came", "foot": "holding on", "first": "And being first", "day": "One day, Esau", "had": "their father", "hunter": "Now, Esau", "home": "he came home", "hungry": "he was so hungry", "soup": "And Jacob was making", "red": "Red soup", "give": "Give me some", "sure": "Sure", "place": "your place", "die": "I'm about to", "good": "What good", "promise": "Promise?", "yes": "I promise", "ate": "And he ate", "drank": "And he drank", "up": "And he got", "left": "and he left", "gone": "The soup was", "gave": "And what he", "rest": "For the rest", "never": "what would you never", "matter": "no matter"},
        hold=3.6),
    music=dict(sad="b6", resolve="b8"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:first-0.05", "m:day-0.10", "THE FIRST ONE")],
    clip_ok=[(n, "*") for n in THINGS + ("tent", "pot", "steam", "stl", "tentB", "bs1", "bs2")],
    set=dict(desert=True, road=False, hills=0, stones=6, trees=[], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.4, d=0.85, h=0.55)), ("mound", dict(at=(0.1, 3.95), w=2.1, d=0.8, h=0.40)), ("mound", dict(at=(2.1, 3.7), w=2.3, d=0.85, h=0.60))]),
    cast=dict(
        jac=dict(preset="man4", robe=(0.22, 0.44, 0.44), hair=(0.20, 0.12, 0.07), skin=(0.64, 0.44, 0.30), beard=False, brows=True, sash=(0.84, 0.62, 0.30), s=0.0), esau=dict(preset="man4", robe=(0.60, 0.34, 0.18), hair=(0.55, 0.19, 0.08), beard_col=(0.55, 0.19, 0.08), beard=True, brows=True, s=0.0), isaac=dict(preset="elder", robe=(0.50, 0.38, 0.46), cloth=(0.92, 0.86, 0.72), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tent=dict(kind="camptent", vis=0.0), tentB=dict(kind="camptent", vis=0.0), pot=dict(kind="cookpot", vis=0.0), steam=dict(kind="steam", vis=0.0, args=dict(count=8)), stl=dict(kind="stool", vis=0.0), bs1=dict(kind="bush", vis=0.0), bs2=dict(kind="bush", vis=0.0),
        bowl=dict(kind="soupbowl", vis=0.0), bow=dict(kind="bow", vis=0.0, args=dict(H=0.85)), bag=dict(kind="sack", vis=0.0), twins=dict(kind="twins", vis=0.0), ldl=dict(kind="ladle", vis=0.0), cr=dict(kind="crown", vis=0.0), hare=dict(kind="stool", vis=0.0),
        sh1=dict(kind="sheep", vis=0.0), sh2=dict(kind="sheep", vis=0.0), sh3=dict(kind="sheep", vis=0.0), ox1=dict(kind="ox", vis=0.0), cam=dict(kind="camel", vis=0.0), chest=dict(kind="chest", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), spark=dict(kind="glow", vis=0.0, args=dict(power=5.0, r=0.20, count=22, size=0.18)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the bowl of soup
        *place("0", "camp", "jac", "esau", things=("bowl", "spark")), *pot("0", 1.9, 1.2), *thing("0", "stl", 0.0, -0.20, 0.0, 1.5), *thing("0", "bowl", 0.0, -0.20, 0.0, 1.6, 0.405), ("0", "steam", dict(vis=1.0, x=0.0, y=-0.20, z=0.56, s=0.75), 0.04), *thing("0", "spark", 0.0, -0.20, 0.0, 1.0, 0.75, lit=0.35), *who("0", "jac", 0.62, 0.20, -PI2 + 0.55, s=0.88, head=(0.25, 0, 0)), *who("0", "esau", -0.62, 0.20, PI2 - 0.55, kneel=0.25, head=(0.22, 0, 0), arms=(-0.9, 0.1)), ("0.4", "esau", dict(lean=-0.14), 1.2), ("2.2", "jac", dict(armR=(-1.45, 0.05)), 0.4), ("2.8", "esau", dict(head=(0.0, 0, 0.0)), 0.3),
        # twins
        *place("b1-0.10", "rich", things=("twins",)), *thing("b1-0.10", "tentB", 0.0, 1.75, 0.0, 1.35), *thing("b1-0.10", "twins", 0.0, 0.0, 0.0, 1.0),
        ("m:foot-0.12", "twins", dict(rz=0.0), 0.04), *[(f"m:foot+{0.15 + 0.22 * i:.2f}", "twins", dict(rz=0.035 if i % 2 else -0.035), 0.2) for i in range(5)],
        # being first meant something
        *place("b2-0.10", "rich", "isaac", "esau", "jac"), *thing("b2-0.10", "tentB", 0.0, 1.75, 0.0, 1.45), *who("b2-0.10", "isaac", 0.0, 0.15, -0.35), *who("b2-0.10", "esau", -0.68, -0.15, 0.60), *who("b2-0.10", "jac", 0.70, -0.10, -0.50, s=0.88), ("b2+0.4", "isaac", dict(armR=(-1.5, 0.45)), 0.35), ("b2+0.8", "esau", dict(joy=1.0, head=(-0.1, 0, 0)), 0.3), ("b2+1.1", "jac", dict(sad=0.7, head=(0.2, 0, 0.3)), 0.4),
        *place("m:day-0.12", "out", "esau", "jac", things=("sh1", "sh2", "sh3", "ox1", "cam", "chest")), *flock("m:day-0.12", -0.30, 0.35), *who("m:day-0.12", "esau", -0.92, -0.25, 0.45, armR="hips", armL="hips", joy=1.0), *who("m:day-0.12", "jac", 0.92, -0.25, -PI2 + 0.45, s=0.88, sad=0.6), ("m:had-0.2", "esau", dict(armL=(-1.4, 0.85), armR=(-0.4, 0.4)), 0.4),
        # the hunter comes home
        *place("b3-0.10", "hunt", "esau", things=("bow",)), *thing("b3-0.10", "bs1", 0.95, 0.75, 0.0, 1.0), *thing("b3-0.10", "bs2", -0.95, 1.10, 0.0, 1.2), *who("b3-0.10", "esau", -0.20, 0.0, PI2 - 0.55, kneel=0.35, armL=(-1.55, 0.02), armR=(-1.25, -0.25)), *held("b3-0.10", "bow", "esau.L", 0.0, -0.02, 0.0, 1.0, rz=-0.55), ("b3+0.3", "bow", dict(look=0.55), 0.6), ("b3+0.5", "esau", dict(head=(0, 0, 0.35)), 0.4), ("b3+1.1", "esau", dict(head=(0, 0, 0)), 0.3),
        *place("m:home-0.15", "camp", "esau", things=("bow",)), *pot("m:home-0.15", 2.4, 1.2), *who("m:home-0.15", "esau", -0.78, 0.0, PI2 - 0.55, lean=-0.10, sad=1.0, arms=(-0.9, -0.42), head=(0.30, 0, 0)), *held("m:home-0.15", "bow", "esau.robe", 0.0, 0.185, 0.72, 0.9, rz=0.0, ry=0.45), *run("m:home-0.05", "esau", -0.78, 0.0, 0.10, -0.05, 1.7, 0.03, 0.42), *[(f"m:hungry+{0.0 + 0.3 * i:.2f}", "esau", dict(rz=0.06 if i % 2 else -0.06), 0.28) for i in range(4)],
        *place("m:soup-0.12", "camp", "jac", things=("ldl",)), *pot("m:soup-0.12", 0.22, -0.05), *who("m:soup-0.12", "jac", -0.42, 0.10, PI2 - 0.55, s=0.88, armL=(-1.15, -0.05), head=(0.25, 0, 0)), *held("m:soup-0.12", "ldl", "jac.L", 0.0, -0.05, -0.02, 1.0), *[(f"m:soup+{0.1 + 0.36 * i:.2f}", "jac", dict(armL=(-1.25 if i % 2 else -1.05, -0.22 if i % 2 else 0.12)), 0.34) for i in range(9)], ("m:red-0.1", "jac", dict(head=(0.10, 0, 0), joy=0.8), 0.3),
        # give me some of that!
        *place("b4-0.10", "camp", "jac", "esau", things=("ldl",)), *pot("b4-0.10", 0.0, 0.45), *who("b4-0.10", "jac", 0.58, 0.0, -PI2 + 0.45, s=0.88, armR=(-0.8, 0.1)), *held("b4-0.10", "ldl", "jac.R", 0.0, -0.05, -0.02, 1.0), *who("b4-0.10", "esau", -0.55, -0.05, PI2 - 0.45, arms=(-1.6, 0.05), lean=-0.08, sad=0.5), *shake("m:give+0.0", "esau", 5, 0.12, 0.14), ("m:sure-0.15", "jac", dict(joy=0.6, head=(0, 0.18, 0), armR=(-1.3, 0.20)), 0.3), ("m:sure+0.9", "jac", dict(armL=(-1.55, 0.05), head=(0, 0, 0)), 0.3), ("m:place-0.1", "esau", dict(arms=(-0.6, 0.35), head=(0, -0.2, 0)), 0.3),
        # I'm about to die!
        *place("b5-0.10", "camp", "esau"), *pot("b5-0.10", 0.72, 0.75), *who("b5-0.10", "esau", 0.0, -0.05, 0.20), ("m:die-0.05", "esau", dict(armR=(-2.55, -0.35), head=(-0.30, 0, 0), lean=0.14, sad=1.0, kneel=0.50), 0.25), ("m:good-0.1", "esau", dict(arms=(-1.1, 0.80), lean=0.0, head=(0, 0.15, 0.4), kneel=0.0), 0.3),
        *place("m:promise-0.15", "camp", "jac", "esau", things=("bowl",)), *pot("m:promise-0.15", 0.0, 0.75), *who("m:promise-0.15", "jac", 0.52, 0.0, -PI2 + 0.40, s=0.88, armR=(-0.4, 0.2), armL=(-1.35, 0.0)), *held("m:promise-0.15", "bowl", "jac.L", 0.0, -0.05, 0.03, 1.15), *who("m:promise-0.15", "esau", -0.50, -0.05, PI2 - 0.40), ("m:promise-0.05", "jac", dict(head=(0, 0.18, 0)), 0.2), ("m:yes-0.15", "esau", dict(armR=(-2.75, 0.10)), 0.22), *nod("m:yes+0.1", "esau", 3),
        # and he ate, and he drank
        *place("b6-0.10", "camp", "esau", "jac", things=("bowl",)), *pot("b6-0.10", 1.05, 1.05), *who("b6-0.10", "esau", -0.05, -0.10, 0.10, kneel=0.92, arms=(-1.35, -0.30), head=(0.25, 0, 0)), *held("b6-0.10", "bowl", "esau.robe", 0.0, -0.36, 0.30, 1.25), *who("b6-0.10", "jac", 0.78, 0.25, -0.75, s=0.88), *[(f"m:ate+{-0.1 + 0.22 * i:.2f}", "esau", dict(head=(0.42 if i % 2 == 0 else 0.22, 0, 0)), 0.2) for i in range(5)], ("m:ate+0.3", "bowl", dict(look=0.35), 0.9), ("m:drank-0.10", "esau", dict(head=(-0.25, 0, 0), arms=(-2.0, -0.30)), 0.25), ("m:drank-0.10", "bowl", dict(z=0.52, y=-0.30, rx=0.75), 0.25), ("m:drank+0.2", "bowl", dict(look=1.0), 0.5), ("m:up-0.15", "bowl", dict(hold=None, x=-0.05, y=-0.55, z=0.0, rx=0.0, look=1.0), 0.04), ("m:up-0.15", "esau", dict(arms=(-0.4, 0.2), head=(0, 0, 0), kneel=0.0), 0.35), ("m:left-0.35", "esau", dict(face=-PI2), 0.25), *run("m:left-0.15", "esau", -0.05, -0.10, -1.8, -0.10, 1.25, 0.05, 0.2),
        # gone
        *place("b7-0.10", "camp", things=("bowl",)), *pot("b7-0.10", 1.3, 1.2), ("b7-0.10", "steam", dict(vis=0.0), 0.04), *thing("b7-0.10", "bowl", 0.0, -0.10, 0.0, 2.0, 0.0, look=1.0),
        *place("m:gave-0.12", "out", "esau", "jac", things=("sh1", "sh2", "sh3", "ox1", "cam", "chest")), *flock("m:gave-0.12", 0.35, 0.55), *who("m:gave-0.12", "jac", 0.55, -0.35, -0.45, s=0.88), *who("m:gave-0.12", "esau", -0.45, -0.45, -PI2 + 0.25, sad=1.0, head=(0.25, 0, 0)), *run("m:gave+0.3", "esau", -0.45, -0.45, -1.25, -0.50, 3.6, 0.03, 0.40), ("m:rest-0.2", "esau", dict(face=-0.4), 0.5), ("m:rest+0.3", "esau", dict(face=PI2 - 0.3, head=(0.1, 0, 0)), 0.5),
        # what would you never trade
        *place("b8-0.10", "camp", "pip", things=("bowl",)), *pot("b8-0.10", 0.98, 0.55), *thing("b8-0.10", "bowl", 0.36, -0.42, 0.0, 1.5), *pip("b8-0.10", -0.30, -0.42, PI2 - 0.30, s=0.72), ("b8+0.5", "pip", dict(head=(0.25, 0, 0)), 0.4), ("b8+2.0", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45), *[(f"m:matter+{0.0 + 0.26 * i:.2f}", "pip", dict(face=0.10 + (0.25 if i % 2 else -0.25)), 0.24) for i in range(4)],
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.78), -90, 8, 4.1, 45, 0.10),
        ("m:foot-0.12", (0.10, 0.0, 0.42), -90, 10, 4.3, 45, 0.10),
        ("b2-0.10", (0.0, 0.0, 0.26), -90, 12, 1.9, 45, 0.08),
        ("m:day-0.12", (0.0, 0.1, 0.92), -90, 4, 4.6, 45, 0.06),
        ("b3-0.10", (0.0, 0.4, 0.82), -90, 8, 5.4, 45, 0.10),
        ("m:home-0.15", (0.05, 0.0, 0.88), -90, 4, 4.0, 45, 0.08),
        ("m:soup-0.12", (-0.10, 0.0, 0.92), -90, 4, 4.4, 45, 0.05),
        ("b4-0.10", (-0.05, 0.0, 0.76), -90, 9, 3.8, 45, 0.08),
        ("b5-0.10", (0.0, 0.0, 0.92), -90, 4, 3.9, 45, 0.06),
        ("m:promise-0.15", (0.05, 0.0, 0.94), -90, 3, 3.6, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 3, 3.6, 45, 0.05),
        ("b7-0.10", (0.10, 0.0, 0.76), -90, 6, 4.2, 45, 0.06),
        ("m:gave-0.12", (0.0, 0.0, 0.22), -90, 16, 2.3, 45, 0.12),
        ("b8-0.10", (0.0, 0.2, 0.86), -90, 7, 5.6, 45, 0.06),
        (None, (0.10, -0.05, 0.54), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("0.3", "sparkle.wav", 0.06), ("m:foot+0.1", "squeak.wav", 0.06), ("m:give-0.05", "boing.wav", 0.05), ("m:die+0.0", "slide-down.wav", 0.07), ("m:yes-0.1", "ding.wav", 0.07), ("m:drank+0.0", "slide-down.wav", 0.05), ("m:up+0.0", "clonk.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

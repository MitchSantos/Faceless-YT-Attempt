"""Little Lamb Stories EP97: four sick men and the empty camp (2 Kings 7:3-16). Family-friendly: the army runs from a noise."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("t1", "t2", "t3"), gate=("gt", "dr"), room=("loft", "lamp", "bed"), field=(), out=())
WHO = ("a1", "a2", "a3", "a4", "mom", "kid", "keep", "g1", "g2", "pip")
THINGS = ("fst", "bn1", "gb1", "gb2", "gold", "bowlE", "crut", "legS", "legR", "fireC", "warm", "roomL", "gst", "tb1", "bn2", "bn3", "helmA", "spA", "starsP", "moonP", "brd", "brd2", "digP")
place = places(SETS, WHO, THINGS)
FOUR = ("a1", "a2", "a3", "a4")


def machinery(st, t):
    P = st.P
    for n in ("legS", "legR"):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.legion_pose(st.A[n]["root"], t, c["look"], c["wave"])
    if st.state["gst"]["vis"] > 0.5:
        P.guests_pose(st.A["gst"]["root"], t, st.state["gst"]["look"])
    if st.state["bowlE"]["vis"] > 0.5:
        for o in st.family(st.A["bowlE"]["root"]):
            if "_soup" in o.name:
                o.hide_render = True
    if st.state["fireC"]["vis"] > 0.5:
        for i, o in enumerate(x for x in st.family(st.A["fireC"]["root"]) if x.type == "MESH" and "_t" in x.name):
            if "z0" not in o:
                o["z0"] = o.scale.z
            o.scale.z = o["z0"] * (1.0 + 0.16 * math.sin(9.0 * t + 2.1 * i))
            o.rotation_euler.y = 0.10 * math.sin(6.0 * t + 1.7 * i)


def camp(t, warm=0.8, night=True, sx=0.0):
    k = thing(t, "t1", -1.05, 1.55, 0.18, 1.15) + thing(t, "t2", 1.10, 1.70, -0.2, 1.15) + thing(t, "t3", 0.05, 2.75, 0.0, 1.15) + [(t, "warm", dict(vis=1.0, x=0.0, y=-0.2, z=0.75, lit=warm), 0.04)]
    return k + (stars(t, sx) if night else [])


def stars(t, x=0.0):
    return thing(t, "starsP", x, 3.9)


def gate(t):
    return thing(t, "gt", 0.0, 1.45, 0.0, 1.05) + thing(t, "dr", 0.0, 1.50, 0.0, 1.12)


def four(t, spots, **ch):
    """The four, each at (x, y, face)."""
    return [k for n, (x, y, f) in zip(FOUR, spots) for k in who(t, n, x, y, f, **{**dict(s=0.88), **ch})]


def walk4(t0, spots, dx, d):
    return [k for i, (n, (x, y, f)) in enumerate(zip(FOUR, spots)) for k in run(f"{t0}+{0.06 * i:.2f}", n, x, y, x + dx, y, d, 0.03, 0.28)]


def food(t, y=-0.15):
    return thing(t, "fst", 0.0, y) + thing(t, "bn1", -0.55, y, 0.0, 0.62, 0.34) + thing(t, "gb1", 0.20, y - 0.05, 0.0, 1.0, 0.416) + thing(t, "gb2", 0.62, y + 0.05, 0.0, 1.0, 0.416) + thing(t, "brd", 0.90, y, 0.3, 1.1, 0.34)


SX = -1.45                                  # the stars stand clear of the words at the top
LINE = ((-1.75, -0.30, PI2), (-2.45, -0.10, PI2), (-3.10, -0.35, PI2), (-3.75, -0.10, PI2))

EP = dict(
    slug="fourmen", title="THE EMPTY CAMP", ref="2 Kings 7",
    verse=["\u201cWe do not well: this day is a day of", "good tidings, and we hold our peace.\u201d"],
    verse_ref="2 KINGS 7:9 (KJV)",
    vo=dict(
        text=("The tents were full of food. And there was nobody there.\n"
              "An army was sitting around the city. Nobody could get out. And inside, the people were starving.\n"
              "And at the gate sat four sick men. Nobody would let them in. And one of them said, \"Why are we just sitting here? Let's go to the enemy. Maybe they'll feed us.\"\n"
              "So when it got dark, they walked over to the camp. And it was quiet. It was too quiet.\n"
              "God had made the army hear a noise. Horses! Chariots! They thought a giant army was coming. And they ran! And they left everything!\n"
              "So the four men went in. And they ate! And they drank! And they found gold, and they hid it.\n"
              "And then they stopped. \"This isn't right,\" they said. \"This is a day of good news. And we're keeping it to ourselves.\"\n"
              "So they went back, in the middle of the night. And they told the people who had kept them out.\n"
              "And the whole city ate.\n"
              "What good news are you keeping to yourself?"),
        beats=["The tents were full", "An army was sitting", "And at the gate", "So when it got", "God had made the", "So the four men", "And then they stopped.", "So they went back,", "And the whole city", "What good news are"],
        marks={"there": "And there was nobody", "army": "An army", "nobody": "Nobody could get", "starv": "And inside", "four": "And at the gate", "let": "Nobody would let", "one": "And one of them", "why": "Why are we", "enemy": "Let's go to", "feed": "Maybe they'll", "dark": "So when it got", "quiet": "And it was quiet", "too": "It was too", "noise": "God had made", "horses": "Horses!", "giant": "They thought", "ran": "And they ran", "left": "And they left", "ate": "And they ate", "drank": "And they drank", "gold": "And they found", "hid": "and they hid", "stop": "And then they", "right": "This isn't", "news": "This is a day", "keep": "And we're", "back": "So they went", "told": "And they told", "whole": "And the whole", "what": "What good"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:back"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("m:army-0.12", "dusk", 0.04), ("m:four-0.12", "story", 0.04), ("m:dark-0.12", "night", 0.04), ("m:whole-0.12", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:horses-0.05", "m:horses+1.6", "CLOP CLOP CLOP!")],
    clip_ok=[(n, "*") for n in THINGS + ("t1", "t2", "t3", "gt", "dr", "loft", "lamp", "bed")],
    set=dict(road=False, hills=0, stones=4, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.7, 0.8), (1.7, 4.5, 5.2, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        a1=dict(preset="man4", robe=(0.50, 0.46, 0.40), hair=(0.22, 0.15, 0.10), beard=True, brows=True, s=0.0), a2=dict(preset="man1", robe=(0.46, 0.42, 0.44), brows=True, s=0.0), a3=dict(preset="elder", robe=(0.54, 0.48, 0.38), brows=True, s=0.0), a4=dict(preset="man2", robe=(0.42, 0.46, 0.42), brows=True, s=0.0),
        mom=dict(preset="woman1", robe=(0.56, 0.36, 0.32), brows=True, s=0.0), kid=dict(preset="boy", brows=True, s=0.0), keep=dict(preset="man3", robe=(0.52, 0.34, 0.22), brows=True, s=0.0), g1=dict(preset="man2", robe=(0.36, 0.46, 0.56), brows=True, s=0.0), g2=dict(preset="woman3", robe=(0.70, 0.46, 0.30), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        t1=dict(kind="camptent", vis=0.0), t2=dict(kind="camptent", vis=0.0, args=dict(col=(0.50, 0.20, 0.16))), t3=dict(kind="camptent", vis=0.0, args=dict(col=(0.28, 0.30, 0.40))), gt=dict(kind="citygate", vis=0.0), dr=dict(kind="boltdoor", vis=0.0, args=dict(w=1.16, h=1.40)), loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), bed=dict(kind="lowbed", vis=0.0),
        fst=dict(kind="feast", vis=0.0), bn1=dict(kind="bunheap", vis=0.0), bn2=dict(kind="bunheap", vis=0.0), bn3=dict(kind="bunheap", vis=0.0), gb1=dict(kind="goblet", vis=0.0), gb2=dict(kind="goblet", vis=0.0), brd=dict(kind="loaves", vis=0.0), brd2=dict(kind="loaves", vis=0.0), gold=dict(kind="goldhill", vis=0.0, args=dict(r=0.42, h=0.34, count=130)), bowlE=dict(kind="soupbowl", vis=0.0), crut=dict(kind="crutch", vis=0.0), digP=dict(kind="pit", vis=0.0),
        legS=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 6), (0.46, 7), (0.92, 8)), s=0.70, gap=0.48, cols=((0.30, 0.28, 0.44), (0.34, 0.30, 0.46), (0.27, 0.26, 0.40)), tag="S")), legR=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 5), (0.46, 6)), s=0.78, gap=0.50, cols=((0.30, 0.28, 0.44), (0.34, 0.30, 0.46), (0.27, 0.26, 0.40)), tag="S")),
        fireC=dict(kind="fire", vis=0.0, args=dict(spots=((0, 0, 0.42), (-0.12, 0.05, 0.30), (0.13, 0.04, 0.32)))), warm=dict(kind="glow", vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.4)), roomL=dict(kind="glow", x=-0.60, y=-1.2, z=1.55, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        gst=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)), tb1=dict(kind="plaintable", vis=0.0), helmA=dict(kind="helmet", vis=0.0), spA=dict(kind="spear", vis=0.0), starsP=dict(kind="stars", vis=0.0), moonP=dict(kind="moon", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # food, and nobody there
        *place("0", "camp", things=("fst", "bn1", "gb1", "gb2", "brd", "warm", "fireC", "starsP")), *camp("0", 1.2, sx=SX), *food("0"), *thing("0", "fireC", 0.0, 0.72, 0.0, 1.0),
        # an army round the city
        *place("m:army-0.12", "gate", things=("legS",)), *gate("m:army-0.12"), *thing("m:army-0.12", "legS", 0.0, -0.10, 0.0, 1.0, wave=1.0),
        *place("m:starv-0.12", "room", "mom", "kid", things=("roomL", "bowlE")), *thing("m:starv-0.12", "loft", 0.0, 0.62), *thing("m:starv-0.12", "lamp", 1.24, 1.10, 0.0, 1.0, 0.95), ("m:starv-0.12", "bed", dict(vis=0.0), 0.04), ("m:starv-0.12", "roomL", dict(vis=1.0, lit=0.5), 0.04), *who("m:starv-0.12", "mom", -0.30, 0.0, 0.35, s=0.90, sad=1.0, arms=(-1.10, -0.32), head=(0.25, 0, 0)), *held("m:starv-0.12", "bowlE", "mom.robe", 0.0, -0.36, 0.60, 1.0), ("m:starv+0.8", "bowlE", dict(rx=0.75), 0.4), *who("m:starv-0.12", "kid", 0.38, -0.10, -0.75, s=0.72, sad=1.0, arms=(-1.0, -0.42)), ("m:starv+1.2", "kid", dict(head=(0.3, 0, 0)), 0.4),
        # four sick men at the gate
        *place("m:four-0.12", "gate", *FOUR, things=("crut",)), *gate("m:four-0.12"), *four("m:four-0.12", ((-0.66, 0.10, 0.30), (-0.05, 0.35, 0.05), (0.62, 0.10, -0.30), (0.98, 0.70, -0.45)), kneel=0.90, sad=0.9, head=(0.15, 0, 0)), *thing("m:four-0.12", "crut", 0.32, -0.25, 0.4, 0.8, 0.03, ry=1.5),
        ("m:let-0.1", "a2", dict(head=(-0.05, 0, 2.2)), 0.5), ("m:let+0.9", "a2", dict(head=(0.25, 0, 0)), 0.5), ("m:one+0.1", "a1", dict(kneel=0.0, sad=0.0, head=(0, 0, 0)), 0.45),
        *place("m:why-0.12", "gate", *FOUR, things=("crut",)), *gate("m:why-0.12"), *thing("m:why-0.12", "crut", 0.32, -0.42, 0.4, 0.8, 0.03, ry=1.5), *four("m:why-0.12", ((-0.48, -0.10, PI2 - 0.6), (0.18, 0.40, -0.45), (0.62, 0.0, -0.75), (1.05, 0.65, -0.75)), kneel=0.90, sad=0.6, head=(-0.10, 0, 0)), ("m:why-0.12", "a1", dict(kneel=0.0, sad=0.0, arms=(-1.2, 0.8)), 0.04), ("m:enemy-0.1", "a1", dict(armL=(-0.5, 0.2), armR=(-1.6, 0.85)), 0.3), *shake("m:enemy+0.4", "a3", 5, 0.25, 0.14), ("m:feed-0.05", "a1", dict(armR=(-1.75, -0.32), armL=(-0.9, 0.0)), 0.3), ("m:feed+0.7", "a2", dict(kneel=0.0, sad=0.0), 0.4), ("m:feed+0.9", "a4", dict(kneel=0.0, sad=0.0), 0.4), ("m:feed+1.1", "a3", dict(kneel=0.0, sad=0.0), 0.4),
        # it was too quiet
        ("m:dark-0.12", "fill", dict(lit=2.4), 0.04), ("m:quiet-0.12", "fill", dict(lit=1.6), 0.04), ("m:noise-0.12", "fill", dict(lit=1.0), 0.04), *place("m:dark-0.12", "field", *FOUR, things=("starsP", "moonP", "crut")), *stars("m:dark-0.12"), *thing("m:dark-0.12", "moonP", 0.80, 3.6, 0.0, 0.8, 2.75), *four("m:dark-0.12", tuple((x + 0.85, y, f) for x, y, f in LINE)), *walk4("m:dark-0.05", tuple((x + 0.85, y, f) for x, y, f in LINE), 2.2, 3.4), ("m:dark-0.12", "crut", dict(vis=0.0), 0.04),
        *place("m:quiet-0.12", "camp", *FOUR, things=("warm", "fireC", "starsP")), *camp("m:quiet-0.12", 1.1), *thing("m:quiet-0.12", "fireC", 0.55, 0.55, 0.0, 1.0), *four("m:quiet-0.12", ((-0.55, -0.35, PI2 - 0.4), (-1.05, 0.05, PI2 - 0.4), (-1.40, -0.55, PI2 - 0.4), (-1.75, 0.0, PI2 - 0.4)), lean=-0.10, arms=(-0.6, 0.35)), ("m:quiet+0.3", "a1", dict(head=(0, 0, 0.5)), 0.4), ("m:quiet+0.6", "a2", dict(head=(0, 0, -0.6)), 0.4), ("m:too-0.1", "a1", dict(head=(0, 0, -0.6)), 0.4), ("m:too+0.4", "a1", dict(face=0.1, head=(0, 0, 0), arms=(-1.2, 0.8)), 0.35),
        # the noise
        *place("m:noise-0.12", "camp", things=("legR", "warm", "fireC", "starsP")), *camp("m:noise-0.12", 1.2, sx=SX), *thing("m:noise-0.12", "legR", 0.0, 0.15, look=0.0, wave=0.0), *thing("m:noise-0.12", "fireC", 0.0, -0.55, 0.0, 0.8), ("m:horses-0.1", "legR", dict(look=1.0), 0.15),
        *place("m:giant-0.12", "camp", things=("legR", "warm", "fireC", "starsP", "helmA", "spA")), *camp("m:giant-0.12", 1.2, sx=SX), *thing("m:giant-0.12", "legR", 0.0, 0.15, look=1.0, wave=0.0), *thing("m:giant-0.12", "fireC", 0.0, -0.75, 0.0, 0.7), ("m:giant+0.2", "legR", dict(wave=1.45), 0.6), ("m:ran-0.1", "legR", dict(x=4.4), 1.5), ("m:ran+1.45", "legR", dict(vis=0.0), 0.04), ("m:giant-0.12", "helmA", dict(vis=0.0), 0.04), ("m:giant-0.12", "spA", dict(vis=0.0), 0.04), ("m:giant+0.3", "helmA", dict(vis=1.0, x=-1.90, y=-0.45, z=0.62, s=1.0, ry=-0.9, rz=0.5), 0.04), ("m:ran+0.20", "helmA", dict(x=-1.02, z=0.20, ry=-0.45), 0.26), ("m:ran+0.46", "helmA", dict(x=-0.80, z=0.30, ry=0.20), 0.14), ("m:ran+0.60", "helmA", dict(x=-0.62, z=0.045, ry=0.0), 0.15), ("m:giant+0.3", "spA", dict(vis=1.0, x=2.70, y=-0.46, z=0.90, s=0.60, ry=-1.0, rz=0.1), 0.04), ("m:ran+0.30", "spA", dict(x=1.05, z=0.035, ry=-1.55), 0.34),
        # they ate, they drank, they found gold
        *place("b5-0.10", "camp", *FOUR, things=("fst", "bn1", "gb1", "gb2", "brd", "warm", "starsP")), *camp("b5-0.10", 1.3), *food("b5-0.10", -0.30), *four("b5-0.10", ((-0.72, 0.30, 0.15), (-0.12, 0.32, 0.0), (0.45, 0.32, 0.0), (1.02, 0.30, -0.15)), joy=0.8, kneel=0.5), *[(f"m:ate+{0.0 + 0.22 * i:.2f}", n, dict(arms=(-1.75, -0.32) if (i + j) % 2 == 0 else (-1.0, 0.0)), 0.2) for i in range(7) for j, n in enumerate(("a1", "a2"))], ("m:drank-0.15", "gb1", dict(hold="a3.R", x=0.0, y=-0.05, z=0.02, vis=1.0), 0.04), ("m:drank-0.1", "a3", dict(armR=(-1.95, -0.28), head=(-0.2, 0, 0)), 0.25), ("m:drank-0.05", "a4", dict(armR=(-1.8, -0.30)), 0.25),
        *place("m:gold-0.12", "camp", "a1", "a2", things=("gold", "digP", "warm", "starsP")), ("m:gold-0.12", "gb1", dict(hold=None), 0.04), *camp("m:gold-0.12", 1.3), *thing("m:gold-0.12", "gold", 0.0, -0.15, 0.0, 1.0), *thing("m:gold-0.12", "digP", 0.0, -0.15, 0.0, 0.001), *who("m:gold-0.12", "a1", -0.62, 0.05, PI2 - 0.5, s=0.88, arms=(-1.8, 0.6), joy=1.0), *who("m:gold-0.12", "a2", 0.62, 0.05, -PI2 + 0.5, s=0.88, arms=(-1.8, 0.6), joy=1.0), ("m:hid-0.1", "digP", dict(s=1.1), 0.25), ("m:hid+0.1", "gold", dict(z=-0.40), 0.7), ("m:hid-0.05", "a1", dict(arms=(-0.9, 0.0), kneel=0.6, face=PI2 - 0.2), 0.3), ("m:hid-0.05", "a2", dict(arms=(-0.9, 0.0), kneel=0.6, head=(0, 0, 1.0)), 0.3),
        # this isn't right
        *place("m:stop-0.12", "camp", "a1", "a2", "a3", things=("warm", "starsP", "brd2")), *camp("m:stop-0.12", 1.2), ("m:stop-0.12", "warm", dict(y=-1.35, z=1.1, lit=1.0), 0.04), ("m:stop-0.12", "fill", dict(lit=1.8), 0.04), *who("m:stop-0.12", "a1", 0.0, -0.25, 0.0, s=0.92, joy=0.6, arms=(-1.45, -0.32)), *held("m:stop-0.12", "brd2", "a1.robe", 0.0, -0.36, 0.80, 0.9), *who("m:stop-0.12", "a2", -0.78, 0.35, 0.35, s=0.88, arms=(-1.6, -0.3)), *who("m:stop-0.12", "a3", 0.78, 0.35, -0.35, s=0.88, arms=(-1.6, -0.3)), ("m:stop+0.2", "a1", dict(joy=0.0, sad=0.7, arms=(-0.95, -0.32), head=(0.25, 0, 0)), 0.5), ("m:stop+0.2", "brd2", dict(z=0.58), 0.5), ("m:right-0.05", "a1", dict(head=(0, 0, 0.45)), 0.3), *shake("m:right+0.2", "a1", 4, 0.2, 0.18), ("m:right+0.3", "a2", dict(face=PI2 - 0.6, arms=(-0.6, 0.1)), 0.3), ("m:right+0.4", "a3", dict(face=-PI2 + 0.6, arms=(-0.6, 0.1)), 0.3), ("m:news-0.1", "a1", dict(head=(-0.05, 0, 0), sad=0.0), 0.3), ("m:keep+0.1", "a1", dict(sad=0.7, head=(0.2, 0, 0)), 0.4),
        # they told them
        ("m:back-0.12", "fill", dict(lit=2.4), 0.04), ("m:told-0.12", "fill", dict(lit=2.0), 0.04), ("m:whole-0.12", "fill", dict(lit=1.0), 0.04), *place("m:back-0.12", "field", *FOUR, things=("starsP", "moonP")), *stars("m:back-0.12"), *thing("m:back-0.12", "moonP", -0.80, 3.6, 0.0, 0.8, 2.75), *four("m:back-0.12", ((0.75, -0.30, -PI2), (1.45, -0.10, -PI2), (2.10, -0.35, -PI2), (2.75, -0.10, -PI2)), joy=0.6), *[k for i, (n, x, y) in enumerate((("a1", 0.75, -0.30), ("a2", 1.45, -0.10), ("a3", 2.10, -0.35), ("a4", 2.75, -0.10))) for k in run(f"m:back+{0.05 * i:.2f}", n, x, y, x - 2.6, y, 2.6, 0.07, 0.16)],
        *place("m:told-0.12", "gate", *FOUR, "keep", things=("starsP", "warm")), *gate("m:told-0.12"), *stars("m:told-0.12"), ("m:told-0.12", "dr", dict(vis=0.0), 0.04), ("m:told-0.12", "warm", dict(vis=1.0, x=0.0, y=0.9, z=1.2, lit=1.1), 0.04), *who("m:told-0.12", "keep", 0.05, 0.95, 0.0, s=0.92), *four("m:told-0.12", ((-0.60, -0.10, PI - 0.6), (0.66, -0.15, PI + 0.6), (-1.05, 0.55, PI2 + 0.3), (1.10, 0.50, -PI2 - 0.3)), joy=0.8), ("m:told+0.1", "a1", dict(armR=(-2.2, 0.4)), 0.3), ("m:told+0.4", "a2", dict(armL=(-2.2, 0.4)), 0.3), ("m:told+1.0", "keep", dict(arms=(-1.8, 0.7), joy=1.0), 0.25), *hop("m:told+1.0", "keep", 2, 0.07, 0.14),
        # and the whole city ate
        *place("m:whole-0.12", "gate", "kid", "mom", "a1", things=("gst", "tb1", "bn2")), *thing("m:whole-0.12", "gt", 0.0, 2.75, 0.0, 1.05), ("m:whole-0.12", "dr", dict(vis=0.0), 0.04), *thing("m:whole-0.12", "gst", 0.0, 0.95, look=1.0), *thing("m:whole-0.12", "tb1", 0.0, -0.10, 0.0, 1.05), *thing("m:whole-0.12", "bn2", 0.0, -0.10, 0.0, 1.0, 0.47), *who("m:whole-0.12", "mom", -0.62, 0.40, 0.2, s=0.90, joy=1.0, arms=(-1.75, -0.32)), *who("m:whole-0.12", "a1", 0.62, 0.40, -0.2, s=0.90, joy=1.0, arms=(-2.4, 0.4)), *who("m:whole-0.12", "kid", 0.0, 0.42, 0.0, s=0.80, joy=1.0, arms=(-1.75, -0.32)), *hop("m:whole+0.1", "kid", 5, 0.06, 0.14), *hop("m:whole+0.2", "a1", 5, 0.06, 0.14),
        # what good news?
        *place("b9-0.10", "gate", "pip", things=("bn3",)), *gate("b9-0.10"), *thing("b9-0.10", "bn3", 0.42, -0.35, 0.0, 0.8), *pip("b9-0.10", -0.30, -0.42, PI2 - 0.35, s=0.72, head=(0.2, 0, 0)), ("b9+0.8", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45),
    ],
    shots=[
        ("m:army-0.12", (0.0, 0.2, 0.74), -90, 9, 5.0, 45, 0.14),
        ("m:starv-0.12", (0.0, 0.4, 0.94), -90, 9, 5.6, 45, 0.08),
        ("m:four-0.12", (0.05, 0.0, 0.76), -90, 5, 3.7, 45, 0.06),
        ("m:why-0.12", (0.10, 0.2, 0.84), -90, 7, 4.8, 45, 0.08),
        ("m:dark-0.12", (0.10, 0.1, 0.80), -90, 5, 4.2, 45, 0.08),
        ("m:quiet-0.12", (0.0, 0.2, 0.98), -90, 4, 4.8, 45, 0.05),
        ("m:noise-0.12", (-0.20, 0.3, 0.88), -90, 7, 4.8, 45, 0.08),
        ("m:giant-0.12", (0.0, 0.2, 0.84), -90, 7, 4.4, 45, 0.06),
        ("b5-0.10", (0.0, 0.4, 0.84), -90, 9, 5.2, 45, 0.06),
        ("m:gold-0.12", (0.10, 0.0, 0.70), -90, 9, 4.6, 45, 0.05),
        ("m:stop-0.12", (0.0, 0.0, 0.74), -90, 10, 4.2, 45, 0.05),
        ("m:back-0.12", (0.0, 0.0, 0.94), -90, 4, 3.6, 45, 0.10),
        ("m:told-0.12", (-0.10, 0.1, 0.96), -90, 4, 4.8, 45, 0.05),
        ("m:whole-0.12", (0.0, 0.3, 0.88), -90, 7, 5.0, 45, 0.06),
        ("b9-0.10", (0.0, 0.2, 0.84), -90, 8, 4.8, 45, 0.08),
        (None, (0.06, 0.0, 0.60), -90, 9, 4.2, 45, 0.08),
    ],
    sfx=[("m:horses-0.1", "crowd_walk.wav", 0.12), ("m:horses+0.6", "quake.wav", 0.07), ("m:ran-0.1", "crowd_walk.wav", 0.11), ("m:ran+0.5", "clonk.wav", 0.07), ("m:gold-0.05", "chains_fall.wav", 0.05), ("m:told+0.95", "ding.wav", 0.07), ("m:whole-0.05", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

"""Little Lamb Stories EP142: the wind in the house (Acts 2:1-13, 41). Family-friendly: small quiet flames that burn nothing."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(room=("lft", "wl1", "wl2"), city=("hA", "hB"), out=())
FR = ("pet", "mar", "jon", "tho", "ann")
WHO = FR + ("e1", "r1", "l1", "c1", "m1", "m2", "pip")
TG = ("tg1", "tg2", "tg3", "tg4", "tg5")
NM = ("n1", "n2", "n3", "n4")
THINGS = TG + NM + ("wnd", "folk", "cup1", "cup2", "sunb", "heartA", "warm", "n3k", "stp")
place = places(SETS, WHO, THINGS)
POS = ((0.0, 0.10, 0.0), (-0.50, 0.42, 0.15), (0.50, 0.42, -0.15), (0.90, 0.05, -0.30), (-0.90, 0.05, 0.30))


def machinery(st, t):
    c = st.state["wnd"]
    if c["vis"] > 0.5:                                   # the wind goes through the house
        for o in st.family(st.A["wnd"]["root"]):
            if "ph" in o:
                u = (o["ph"] + t * o["v"] * 0.55) % 1.0
                o.location = (-3.0 + 6.0 * u, o["y"] * 0.55 - 0.45, 0.30 + o["z"] * 0.60 + 0.12 * math.sin(9 * u + 6 * o["ph"]))
                o.rotation_euler.y = o["s"] * 9.0 * t
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])
    for i, n in enumerate(TG):
        if st.state[n]["vis"] > 0.5:
            for o in st.family(st.A[n]["root"]):
                if o.type == "MESH":
                    o.scale = (1.0, 1.0, 1.0 + 0.10 * math.sin(10.0 * t + 1.7 * i))


def room(t):
    return thing(t, "lft", 0.0, 0.3) + thing(t, "wl1", -1.02, 1.32, 0.0, 1.0, 1.28) + thing(t, "wl2", 1.02, 1.32, 0.0, 1.0, 1.28)


def city(t):
    return thing(t, "hA", -1.25, 2.6, 0.24, 1.40) + thing(t, "hB", 1.35, 2.9, -0.26, 1.35)


def friends(t, **ch):
    return [q for n, (x, y, f) in zip(FR, POS) for q in who(t, n, x, y, f, **ch)]


def flames(t, names=FR, z=1.30):
    return [q for g, n in zip(TG, names) for q in held(t, g, f"{n}.robe", 0.0, 0.03, z, 1.0)]


def gusts(t, n, k, a=0.10, dt=0.22):
    """He leans against the wind."""
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(0.0, a * (1.5 if i % 2 else 0.6), 0.0)), dt * 0.9) for i in range(k)]


EP = dict(
    slug="wind", title="THE WIND IN THE HOUSE", ref="Acts 2",
    verse=["\u201cAnd how hear we every man", "in our own tongue, wherein", "we were born?\u201d"],
    verse_ref="ACTS 2:8 (KJV)",
    vo=dict(
        text=("It sounded like a storm. And it was inside the house.\n"
              "Jesus' friends were all together, waiting. And suddenly, there was a sound like a mighty wind. And it filled the whole house.\n"
              "And they saw fire! Little flames, on every one of them. And nobody got burned.\n"
              "And they started to talk. In languages that they had never learned!\n"
              "And the city was full of people, from all over the world. And they heard the noise, and they came running.\n"
              "\"Wait! That's my language!\" \"And that's mine!\" \"How do they know how to talk like that?\"\n"
              "And some people laughed. \"They drank too much wine!\" \"It's nine in the morning,\" said Peter.\n"
              "And he told them all about Jesus. And that same day, about three thousand people said yes.\n"
              "God could have taught all of them one language. But he spoke theirs.\n"
              "So how do you say \"God loves you\"... in your language?"),
        beats=["It sounded like a", "Jesus' friends were all", "And they saw fire!", "And they started to", "And the city was", "\"Wait! That's my language!\"", "And some people laughed.", "And he told them", "God could have taught", "So how do you"],
        marks={"in": "And it was inside", "sud": "And suddenly", "filled": "And it filled", "fire": "And they saw fire", "every": "on every one", "nobody": "And nobody got", "lang": "In languages", "world": "from all over", "heard": "And they heard the noise", "mine": "\"And that's mine", "how": "\"How do they", "wine": "\"They drank", "nine": "\"It's nine", "peter": "said Peter", "same": "And that same day", "three": "about three thousand", "his": "But he spoke", "say": "how do you say", "your": "in your language"},
        hold=3.6),
    music=dict(sad="b1", resolve="b7"),
    endcard_at="b9-0.1", card_y=150,
    push=False, hands=False, each=machinery,
    mood=[("0", "night", 0.04), ("m:lang-0.12", "firstlight", 0.04), ("b4-0.10", "morning", 0.04), ("b6-0.10", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    tags=[("m:world+0.2", "m:heard-0.15", "e1", "EGYPT", 62), ("m:world+0.5", "m:heard-0.15", "r1", "ROME", 62), ("m:world+0.8", "m:heard-0.15", "l1", "LIBYA", 62), ("m:world+1.1", "m:heard-0.15", "c1", "CRETE", 62)],
    labels=[("m:three-0.05", "b8-0.20", "3,000 PEOPLE!")],
    clip_ok=[(n, "*") for n in THINGS + ("lft", "wl1", "wl2", "hA", "hB")],
    touch=[(a, b) for i, a in enumerate(FR) for b in FR[i + 1:]] + [("e1", "r1"), ("r1", "l1"), ("l1", "c1"), ("e1", "l1"), ("r1", "c1"), ("m1", "m2"), ("pet", "e1")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        pet=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), mar=dict(preset="woman2", brows=True, s=0.0), jon=dict(preset="man4", robe=(0.30, 0.46, 0.50), beard=False, brows=True, s=0.0), tho=dict(preset="man4", robe=(0.36, 0.46, 0.26), hair=(0.30, 0.18, 0.10), brows=True, s=0.0), ann=dict(preset="woman3", robe=(0.58, 0.20, 0.20), brows=True, s=0.0),
        e1=dict(preset="man4", robe=(0.86, 0.80, 0.66), sash=(0.10, 0.36, 0.56), hair=(0.06, 0.05, 0.05), skin=(0.40, 0.25, 0.16), beard=False, brows=True, s=0.0), r1=dict(preset="man4", robe=(0.56, 0.12, 0.12), hair=(0.34, 0.22, 0.12), beard=False, brows=True, s=0.0), l1=dict(preset="woman1", robe=(0.74, 0.48, 0.12), cloth=(0.18, 0.34, 0.30), skin=(0.28, 0.165, 0.105), brows=True, s=0.0), c1=dict(preset="man4", robe=(0.16, 0.34, 0.54), hair=(0.12, 0.08, 0.06), brows=True, s=0.0),
        m1=dict(preset="man1", robe=(0.44, 0.40, 0.34), brows=True, s=0.0), m2=dict(preset="man2", robe=(0.40, 0.30, 0.42), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        lft=dict(kind="loft", vis=0.0), wl1=dict(kind="walllamp", vis=0.0, args=dict(power=11.0)), wl2=dict(kind="walllamp", vis=0.0, args=dict(power=11.0)), hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), wnd=dict(kind="windbits", vis=0.0, args=dict(count=44)), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 7)), s=0.76, gap=0.50)), cup1=dict(kind="goblet", vis=0.0), cup2=dict(kind="goblet", vis=0.0), sunb=dict(kind="sunball", vis=0.0), heartA=dict(kind="heart", vis=0.0), n3k=dict(kind="heart", vis=0.0), stp=dict(kind="heart", vis=0.0),
        **{g: dict(kind="tongue", vis=0.0) for g in TG}, **{n: dict(kind="word", vis=0.0, args=dict(text=w, size=0.26, col=c, glow=0.10)) for n, w, c in zip(NM, ("PAX!", "EIRENE!", "SALAM!", "?"), ((0.62, 0.08, 0.05), (0.05, 0.16, 0.42), (0.03, 0.24, 0.16), (0.62, 0.08, 0.05)))},
        warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # it sounded like a storm, and it was inside the house
        *place("0", "room", *FR, things=("wnd", "warm")), *room("0"), *friends("0", arms=(-1.9, -0.20)), *thing("0", "wnd", 0.0, 0.0), *[k for i, n in enumerate(FR) for k in gusts(f"{0.1 + 0.05 * i:.2f}", n, 18)], ("m:in+0.0", "pet", dict(arms=(-0.8, 0.9)), 0.35),
        # they were all together, waiting
        *place("b1-0.10", "room", *FR, things=("warm",)), *room("b1-0.10"), *friends("b1-0.10", kneel=0.6), ("b1+0.8", "mar", dict(arms="pray", eyes=1.0), 0.4), ("b1+1.2", "jon", dict(head=(0, 0, 0.4)), 0.4), ("m:sud-0.05", "pet", dict(head=(-0.2, 0, 0.5)), 0.2), ("m:sud+0.05", "tho", dict(head=(-0.2, 0, -0.4)), 0.2), ("m:sud+0.1", "ann", dict(head=(-0.2, 0, 0.3)), 0.2), ("m:sud+0.05", "mar", dict(eyes=0.0, arms="down"), 0.2),
        *place("m:filled-0.9", "room", *FR, things=("wnd", "warm")), *room("m:filled-0.9"), *friends("m:filled-0.9", kneel=0.3, arms=(-1.8, -0.20)), *thing("m:filled-0.9", "wnd", 0.0, 0.0), *[k for i, n in enumerate(FR) for k in gusts(f"m:filled+{-0.8 + 0.05 * i:.2f}", n, 14)],
        # little flames, on every one of them
        *place("b2-0.10", "room", *FR, things=("warm",)), *room("b2-0.10"), *friends("b2-0.10"), *[k for i, (g, n) in enumerate(zip(TG, FR)) for k in held(f"m:every+{-0.75 + 0.22 * i:.2f}", g, f"{n}.robe", 0.0, 0.03, 1.95, 0.3) + [(f"m:every+{-0.70 + 0.22 * i:.2f}", g, dict(z=1.30, s=1.0), 0.45), (f"m:every+{-0.60 + 0.22 * i:.2f}", n, dict(head=(-0.22, 0, 0)), 0.3)]],
        *place("m:nobody-0.12", "room", "jon", things=("warm", "tg3")), *room("m:nobody-0.12"), *who("m:nobody-0.12", "jon", 0.0, 0.0, 0.0, s=1.04, head=(-0.15, 0, 0)), *held("m:nobody-0.12", "tg3", "jon.robe", 0.0, 0.03, 1.30, 1.0), ("m:nobody+0.2", "jon", dict(armL=(-2.75, 0.10)), 0.35), ("m:nobody+0.9", "jon", dict(armL=(-0.8, 0.8), head=(0, 0.12, 0), joy=0.8), 0.35),
        # they started to talk, in languages that they had never learned
        *place("b3-0.10", "room", "pet", "mar", "tho", things=("warm", "tg1", "tg2", "tg4")), *room("b3-0.10"), *who("b3-0.10", "pet", 0.0, 0.0, 0.0), *who("b3-0.10", "mar", -0.66, 0.25, 0.35), *who("b3-0.10", "tho", 0.66, 0.25, -0.35), *held("b3-0.10", "tg1", "pet.robe", 0.0, 0.03, 1.30, 1.0), *held("b3-0.10", "tg2", "mar.robe", 0.0, 0.03, 1.30, 1.0), *held("b3-0.10", "tg4", "tho.robe", 0.0, 0.03, 1.30, 1.0), ("b3+0.3", "pet", dict(arms=(-1.3, 0.6), joy=1.0), 0.3), ("b3+0.6", "mar", dict(arms=(-1.3, 0.5), joy=1.0), 0.3), ("b3+0.9", "tho", dict(arms=(-1.3, 0.5), joy=1.0), 0.3),
        *place("m:lang-0.12", "city", "pet", "mar", "tho", things=("tg1", "tg2", "tg4")), *city("m:lang-0.12"), *who("m:lang-0.12", "pet", 0.0, -0.05, 0.0, arms=(-1.3, 0.6), joy=1.0), *who("m:lang-0.12", "mar", -0.64, 0.30, 0.2, arms=(-1.2, 0.4), joy=1.0), *who("m:lang-0.12", "tho", 0.64, 0.30, -0.2, arms=(-1.2, 0.4), joy=1.0), *held("m:lang-0.12", "tg1", "pet.robe", 0.0, 0.03, 1.30, 1.0), *held("m:lang-0.12", "tg2", "mar.robe", 0.0, 0.03, 1.30, 1.0), *held("m:lang-0.12", "tg4", "tho.robe", 0.0, 0.03, 1.30, 1.0), *[k for i, (n, x, z) in enumerate((("n1", -0.56, 1.72), ("n2", 0.0, 2.02), ("n3", 0.50, 1.72))) for k in thing(f"m:lang+{0.1 + 0.4 * i:.2f}", n, x, 0.0, 0.0, 0.05, z) + [(f"m:lang+{0.15 + 0.4 * i:.2f}", n, dict(s=1.0), 0.22)]],
        # people from all over the world
        *place("b4-0.10", "city", things=("folk",)), *city("b4-0.10"), *thing("b4-0.10", "folk", 0.0, 0.25, look=0.0),
        *place("m:world-0.12", "city", "e1", "r1", "l1", "c1"), *city("m:world-0.12"), *who("m:world-0.12", "e1", -0.84, 0.10, 0.2), *who("m:world-0.12", "r1", -0.29, 0.10, 0.05), *who("m:world-0.12", "l1", 0.29, 0.10, -0.05), *who("m:world-0.12", "c1", 0.84, 0.10, -0.2), *[(f"m:world+{0.2 + 0.3 * i:.2f}", n, dict(joy=0.8, armL=(-1.9, 0.5)), 0.25) for i, n in enumerate(("e1", "r1", "l1", "c1"))],
        *place("m:heard-0.12", "city", "e1", "r1", "l1", "c1"), *city("m:heard-0.12"), *[k for i, (n, x, y) in enumerate((("e1", 0.35, 0.0), ("r1", -0.23, 0.42), ("l1", -0.81, 0.0), ("c1", -1.39, 0.42))) for k in who("m:heard-0.12", n, x - 1.0, y, PI2 - 0.35, arms=(-1.2, 0.20)) + [("m:heard-0.05", n, dict(x=x + 0.55), 2.2)]],
        # that's my language!
        *place("b5-0.10", "city", "pet", "e1", "l1", things=("tg1",)), *city("b5-0.10"), *who("b5-0.10", "pet", -0.70, 0.05, PI2 - 0.6, arms=(-1.2, 0.5), joy=0.8), *held("b5-0.10", "tg1", "pet.robe", 0.0, 0.03, 1.30, 1.0), *who("b5-0.10", "e1", 0.16, 0.10, -0.5), *who("b5-0.10", "l1", 0.78, 0.25, -0.6), ("b5+0.35", "e1", dict(arms=(-2.4, 0.4), joy=1.0, z=0.07), 0.2), ("b5+0.6", "e1", dict(z=0.0), 0.15), ("m:mine-0.05", "l1", dict(arms=(-2.4, 0.4), joy=1.0, z=0.07), 0.2), ("m:mine+0.2", "l1", dict(z=0.0), 0.15), ("m:how-0.05", "e1", dict(face=PI2 - 0.6, arms=(-0.75, 0.8), joy=0.0), 0.3), ("m:how+0.1", "l1", dict(face=-PI2 + 0.6, arms=(-0.75, 0.8), joy=0.0), 0.3),
        # they drank too much wine!
        *place("b6-0.10", "city", "m1", "m2", things=("cup1",)), *city("b6-0.10"), *who("b6-0.10", "m1", -0.38, 0.0, 0.45, joy=1.0), *who("b6-0.10", "m2", 0.40, 0.05, -0.45, joy=1.0), *held("b6-0.10", "cup1", "m2.R", 0.0, -0.04, 0.03, 1.15), *[(f"b6+{0.1 + 0.2 * i:.2f}", n, dict(lean=-0.12 if i % 2 == 0 else 0.02), 0.18) for i in range(6) for n in ("m1", "m2")], ("m:wine-0.05", "m2", dict(armR=(-1.7, 0.35)), 0.25), ("m:wine+0.3", "m1", dict(armL=(-1.5, 0.5)), 0.25),
        *place("m:nine-0.12", "city", "pet", things=("sunb",)), *city("m:nine-0.12"), *thing("m:nine-0.12", "sunb", 0.72, 4.6, 0.0, 1.0, 2.15), *who("m:nine-0.12", "pet", -0.12, 0.0, 0.0, s=1.02, arms="hips", head=(0, 0.12, 0)), ("m:nine+0.2", "pet", dict(armL=(-2.35, 0.45), head=(0, 0, 0.3)), 0.35), ("m:peter+0.0", "pet", dict(head=(0, 0, 0), armL="hips"), 0.3),
        # he told them all about Jesus
        *place("b7-0.10", "city", "pet", things=("folk",)), *city("b7-0.10"), *thing("b7-0.10", "folk", 0.0, 0.85, look=0.0), *who("b7-0.10", "pet", 0.0, -0.25, 0.35, arms=(-1.2, 0.7), joy=0.6), ("b7+1.2", "pet", dict(face=-0.35, arms=(-0.8, 0.9)), 0.4), ("m:three-0.1", "folk", dict(look=1.0), 0.2), ("m:three-0.05", "pet", dict(face=0.0, arms=(-2.5, 0.5), joy=1.0), 0.3),
        # but he spoke theirs
        *place("b8-0.10", "city", "e1", "r1", "l1", "c1"), *city("b8-0.10"), *who("b8-0.10", "e1", -0.84, 0.10, 0.2), *who("b8-0.10", "r1", -0.29, 0.10, 0.05), *who("b8-0.10", "l1", 0.29, 0.10, -0.05), *who("b8-0.10", "c1", 0.84, 0.10, -0.2), *thing("m:his+0.0", "heartA", 0.0, 0.05, 0.0, 0.05, 1.50), ("m:his+0.05", "heartA", dict(s=1.1), 0.3), *[(f"m:his+{0.1 + 0.08 * i:.2f}", n, dict(joy=1.0, armL=(-1.9, -0.32)), 0.35) for i, n in enumerate(("e1", "r1", "l1", "c1"))],
        # how do you say "God loves you" in your language?
        *place("b9-0.10", "city", "pip"), *city("b9-0.10"), *pip("b9-0.10", 0.0, -0.30, 0.5, s=0.75), ("b9+0.6", "pip", dict(face=0.0), 0.3), *thing("m:say+0.4", "heartA", 0.0, -0.20, 0.0, 0.05, 0.98), ("m:say+0.45", "heartA", dict(s=0.8), 0.3), *hop("m:your+0.1", "pip", 2, 0.10, 0.16),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 1.06), -90, 5, 5.7, 45, 0.06),
        ("m:filled-0.9", (0.0, 0.1, 0.92), -90, 7, 5.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.1, 0.96), -90, 6, 5.5, 45, 0.05),
        ("m:nobody-0.12", (0.0, 0.1, 1.08), -90, 5, 5.4, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 1.06), -90, 4, 3.9, 45, 0.05),
        ("m:lang-0.12", (0.0, 0.1, 1.06), -90, 5, 4.7, 45, 0.05),
        ("b4-0.10", (0.0, 0.1, 1.18), -90, 5, 4.9, 45, 0.05),
        ("m:world-0.12", (0.0, 0.2, 0.96), -90, 9, 5.2, 45, 0.06),
        ("m:heard-0.12", (0.0, 0.1, 1.00), -90, 6, 5.4, 45, 0.05),
        ("b5-0.10", (0.0, 0.1, 0.92), -90, 6, 5.0, 45, 0.05),
        ("b6-0.10", (0.05, 0.1, 1.00), -90, 5, 4.9, 45, 0.05),
        ("m:nine-0.12", (0.0, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 1.10), -90, 4, 4.2, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 0.96), -90, 7, 4.8, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 1.00), -90, 6, 5.4, 45, 0.05),
        (None, (0.0, 0.0, 0.70), -90, 7, 4.3, 45, 0.06),
    ],
    sfx=[("0.0", "wind_mighty.wav", 0.16), ("m:sud+0.1", "wind_mighty.wav", 0.18), ("m:every-0.4", "sparkle.wav", 0.08), ("m:lang+0.15", "ding.wav", 0.05), ("m:lang+0.55", "ding.wav", 0.05), ("m:lang+0.95", "ding.wav", 0.05), ("m:heard+0.0", "crowd_walk.wav", 0.06), ("m:three+0.0", "crowd_shout.wav", 0.07), ("m:his+0.05", "sparkle.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

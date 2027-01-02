"""Little Lamb Stories EP131: death in the pot (2 Kings 4:38-41). Family-friendly: a bad soup, a handful of flour, and nobody is hurt."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("rkA", "ol"), wild=("rkA", "bshA"), out=())
WHO = ("els", "cook", "p1", "p2", "p3", "p4", "pip")
BOWLS = ("bw1", "bw2", "bw3", "bw4")
THINGS = ("pot", "potc", "stn", "fr", "ldl", "vne", "gd1", "gd2", "gd3", "stk", "smk", "fj", "hnd", "qm") + BOWLS
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["fr"]["vis"] > 0.5:
        for i, o in enumerate(x for x in st.family(st.A["fr"]["root"]) if x.type == "MESH" and "_t" in x.name):
            if "z0" not in o:
                o["z0"] = o.scale.z
            o.scale.z = o["z0"] * (1.0 + 0.15 * math.sin(9.0 * t + 2.1 * i))
    if st.state["fj"]["vis"] > 0.5:
        st.P.flour_level(st.A["fj"]["root"], 0.85)


def camp(t):
    return thing(t, "rkA", -1.40, 1.9, 0.4, 1.1) + thing(t, "ol", 1.30, 2.0, 0.0, 1.15)


def wild(t):
    return thing(t, "rkA", 1.35, 1.7, 1.4, 1.2) + thing(t, "bshA", -1.30, 1.6, 0.0, 1.5)


def soup(t, x=0.0, y=0.0, s=1.55):
    return thing(t, "pot", x, y, 0.0, s) + thing(t, "fr", x, y + 0.03, 0.0, 0.75)


EATERS = (("p1", "bw1", -0.98, 0.10, 0.45), ("p2", "bw2", -0.46, 0.46, 0.2), ("p3", "bw3", 0.46, 0.46, -0.2), ("p4", "bw4", 0.98, 0.10, -0.45))


def eaters(t, **ch):
    k = []
    for n, b, x, y, f in EATERS:
        k += who(t, n, x, y, f, arms=(-0.95, -0.12), **ch) + held(t, b, f"{n}.robe", 0.0, -0.40, 0.55, 1.15)
    return k


EP = dict(
    slug="stew", title="NOBODY EAT THE SOUP!", ref="2 Kings 4",
    verse=["\u201cO thou man of God,", "there is death in the pot.\u201d"],
    verse_ref="2 KINGS 4:40 (KJV)",
    vo=dict(
        text=("\"Stop! Don't eat the soup!\"\n"
              "There was no food in the land. And Elisha said, \"Put on the big pot. We'll make soup for everybody.\"\n"
              "So one man went out, to look for something to put in it. And he found a wild vine, with strange fruit on it. And he had no idea what it was.\n"
              "So of course... he put it in the soup.\n"
              "And they all took a bite. And they yelled, \"There's death in the pot!\" Yes. That's really in the Bible.\n"
              "And nobody could eat it. And it was all the food that they had.\n"
              "But Elisha didn't throw it away. He said, \"Bring me some flour.\" And he put it in the pot. \"Now give it to the people.\"\n"
              "And there was nothing wrong with it! And everybody ate!\n"
              "And the Bible never tells us who picked that fruit. But I bet he remembered it.\n"
              "What did you cook... that nobody could eat?"),
        beats=["\"Stop! Don't eat the", "There was no food", "So one man went", "So of course... he", "And they all took", "And nobody could eat", "But Elisha didn't throw", "And there was nothing", "And the Bible never", "What did you cook..."],
        marks={"dont": "Don't eat", "big": "\"Put on the big", "went": "So one man", "found": "And he found", "idea": "And he had no", "put": "he put it in", "bite": "And they all took", "yelled": "And they yelled", "death": "\"There's death", "really": "That's really", "nobody": "And nobody could", "all": "And it was all", "flour": "\"Bring me", "inpot": "And he put it in", "now": "\"Now give", "ate": "And everybody ate", "never": "And the Bible never", "bet": "But I bet", "cook": "What did you cook", "eat": "that nobody could"},
        hold=3.6),
    music=dict(sad="m:nobody", resolve="b7"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:nobody-0.12", "dusk", 0.04), ("b6-0.10", "story", 0.04), ("b7-0.10", "morning", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:death-0.05", "m:really-0.15", "DEATH IN THE POT!")],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "ol", "bshA")],
    touch=[("p1", "p2"), ("p3", "p4"), ("p2", "p3"), ("cook", "els")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        els=dict(preset="elder", robe=(0.56, 0.40, 0.27), cloth=(0.90, 0.84, 0.72), s=0.0), cook=dict(preset="man4", robe=(0.24, 0.44, 0.46), hair=(0.40, 0.21, 0.10), beard=False, brows=True, s=0.0), p1=dict(preset="man1", s=0.0), p2=dict(preset="man4", robe=(0.44, 0.50, 0.34), brows=True, s=0.0), p3=dict(preset="man3", brows=True, s=0.0), p4=dict(preset="man2", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), bshA=dict(kind="bush", vis=0.0), pot=dict(kind="cookpot", vis=0.0), potc=dict(kind="cookpot", vis=0.0, args=dict(fire=False)), stn=dict(kind="cookpot", vis=0.0, args=dict(pot=False)), fr=dict(kind="fire", vis=0.0, args=dict(spots=((0.02, -0.12, 0.26), (-0.22, 0.05, 0.34), (0.22, 0.04, 0.36)))), ldl=dict(kind="ladle", vis=0.0), vne=dict(kind="gourdvine", vis=0.0), gd1=dict(kind="gourd", vis=0.0), gd2=dict(kind="gourd", vis=0.0, args=dict(r=0.085)), gd3=dict(kind="gourd", vis=0.0, args=dict(r=0.09)),
        stk=dict(kind="sticks", vis=0.0), smk=dict(kind="puffs", vis=0.0), fj=dict(kind="flourjar", vis=0.0), hnd=dict(kind="handful", vis=0.0), qm=dict(kind="sack", vis=0.0), **{b: dict(kind="soupbowl", vis=0.0) for b in BOWLS}, fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # stop! don't eat the soup!
        *place("0", "camp", "p2", "p3", things=("pot", "fr", "bw2", "bw3")), *camp("0"), *soup("0", 0.0, -0.10, 1.35), *who("0", "p2", -0.55, 0.40, 0.25, arms=(-0.95, -0.12)), *held("0", "bw2", "p2.robe", 0.0, -0.40, 0.55, 1.15), *who("0", "p3", 0.55, 0.40, -0.25, arms=(-0.95, -0.12)), *held("0", "bw3", "p3.robe", 0.0, -0.40, 0.55, 1.15), ("0.05", "p2", dict(arms=(-2.5, 0.5), z=0.06, face=0.0), 0.2), ("0.25", "bw2", dict(hold=None, x=-0.55, y=-0.10, z=0.18, rx=2.2), 0.04), ("0.4", "p2", dict(z=0.0), 0.12), ("m:dont-0.05", "p3", dict(head=(-0.25, 0, 0), eyes=1.0), 0.25), *shake("m:dont+0.2", "p2", 5, 0.3, 0.12),
        # put on the big pot
        *place("b1-0.10", "camp", "els", things=("stk",)), *camp("b1-0.10"), *who("b1-0.10", "els", 0.0, 0.25, 0.0, arms=(-0.5, 0.8), sad=0.5), ("b1+0.9", "els", dict(head=(0, 0, 0.4)), 0.4), *thing("b1-0.10", "stk", 0.45, -0.25, 0.3, 1.0),
        *place("m:big-0.12", "camp", "els", "p1", "p4", things=("potc", "stn")), *camp("m:big-0.12"), *who("m:big-0.12", "els", 0.0, 0.72, 0.0, armL=(-1.5, 0.5), joy=0.6), *who("m:big-0.12", "p1", -0.76, 0.0, PI2 - 0.15, arms=(-1.25, -0.25)), *who("m:big-0.12", "p4", 0.76, 0.0, -PI2 + 0.15, arms=(-1.25, -0.25)), *thing("m:big-0.12", "stn", 0.0, -0.05, 0.0, 1.55), *thing("m:big-0.12", "potc", 0.0, -0.05, 0.0, 1.55, 0.22),
        # the two men carry it by its ears and let it down on the stones
        ("m:big+0.25", "potc", dict(z=0.0), 0.22), ("m:big+0.23", "p1", dict(arms=(-1.1, 0.15), x=-0.84), 0.25), ("m:big+0.23", "p4", dict(arms=(-1.1, 0.15), x=0.84), 0.25), *thing("m:big+0.75", "fr", 0.0, -0.02, 0.0, 0.05), ("m:big+0.8", "fr", dict(s=0.75), 0.3), ("m:big+1.1", "p1", dict(joy=1.0, arms=(-2.2, 0.4)), 0.3), ("m:big+1.3", "p4", dict(joy=1.0, arms=(-2.2, 0.4)), 0.3),
        # a wild vine with strange fruit
        *place("b2-0.10", "wild", "cook"), *wild("b2-0.10"), *who("b2-0.10", "cook", -1.3, 0.0, PI2 - 0.3, armL=(-2.45, -0.15)), ("b2-0.05", "cook", dict(x=0.05), 2.2), ("b2+2.2", "cook", dict(face=0.0, head=(0, 0, 0.5)), 0.3),
        *place("m:found-0.12", "wild", "cook", things=("vne",)), *wild("m:found-0.12"), *thing("m:found-0.12", "vne", 0.0, -0.20, 0.0, 1.15), *who("m:found-0.12", "cook", 0.0, 0.55, 0.0, arms=(-1.6, 0.7), joy=0.6, lean=0.15),
        *place("m:idea-0.12", "wild", "cook", things=("gd1",)), *wild("m:idea-0.12"), *who("m:idea-0.12", "cook", 0.0, 0.0, 0.0, s=1.05, armL=(-1.55, 0.10), head=(0, 0, 0.45)), *held("m:idea-0.12", "gd1", "cook.L", 0.02, -0.04, 0.02, 1.35), ("m:idea+0.6", "cook", dict(armR=(-2.35, 0.25), head=(0, 0.15, 0.3)), 0.35), ("m:idea+1.3", "cook", dict(head=(0, 0, 0), armR=(-0.6, 0.9)), 0.35),
        # so of course he put it in the soup
        *place("b3-0.10", "camp", "cook", things=("pot", "fr", "gd1", "gd2", "gd3")), *camp("b3-0.10"), *soup("b3-0.10"), *who("b3-0.10", "cook", 0.0, 0.62, 0.0, s=1.0, arms=(-1.45, 0.45), joy=0.8), *thing("b3-0.10", "gd1", -0.40, 0.18, 0.0, 1.0, 1.02), *thing("b3-0.10", "gd2", 0.40, 0.18, 0.5, 1.0, 1.02), *thing("b3-0.10", "gd3", 0.0, 0.20, 1.0, 1.0, 1.22),
        *[k for i, g in enumerate(("gd1", "gd2", "gd3")) for k in [(f"m:put+{0.0 + 0.32 * i:.2f}", g, dict(x=0.05 * (i - 1), y=0.0, z=0.98), 0.18), (f"m:put+{0.19 + 0.32 * i:.2f}", g, dict(z=0.42, s=0.7), 0.16), (f"m:put+{0.36 + 0.32 * i:.2f}", g, dict(vis=0.0), 0.02)]], ("m:put+1.0", "cook", dict(arms=(-0.6, 0.6)), 0.3),
        # they all took a bite
        *place("b4-0.10", "camp", "p1", "p2", "p3", "p4", things=("pot", "fr") + BOWLS), *camp("b4-0.10"), *soup("b4-0.10", 0.0, -0.15, 1.35), *eaters("b4-0.10"), *[(f"m:bite+{0.2 + 0.08 * i:.2f}", n, dict(arms=(-1.55, -0.20), head=(-0.12, 0, 0)), 0.25) for i, (n, *_r) in enumerate(EATERS)], *[(f"m:bite+{0.2 + 0.08 * i:.2f}", b, dict(z=0.80, y=-0.30), 0.25) for i, (_n, b, *_r) in enumerate(EATERS)], *[(f"m:yelled-{0.25 - 0.05 * i:.2f}", n, dict(eyes=1.0), 0.1) for i, (n, *_r) in enumerate(EATERS)],
        *place("m:death-0.12", "camp", "p2", "p3", things=("pot", "fr")), *camp("m:death-0.12"), *soup("m:death-0.12", 0.0, -0.10, 1.35), *who("m:death-0.12", "p2", -0.55, 0.40, 0.25, arms=(-2.5, 0.5), sad=1.0), *who("m:death-0.12", "p3", 0.55, 0.40, -0.25, arms=(-2.3, -0.30), sad=1.0), *hop("m:death+0.0", "p2", 3, 0.09, 0.13), *shake("m:death+0.1", "p3", 6, 0.35, 0.12), ("m:really-0.05", "p2", dict(arms="down", head=(0, 0, 0)), 0.3), *nod("m:really+0.2", "p2", 3),
        # all the food that they had
        *place("m:nobody-0.12", "camp", "p1", "p4", "cook", things=("pot",)), *camp("m:nobody-0.12"), *thing("m:nobody-0.12", "pot", 0.0, 0.0, 0.0, 1.45), *who("m:nobody-0.12", "p1", -0.85, 0.15, 0.55, sad=1.0, head=(0.28, 0, 0)), *who("m:nobody-0.12", "p4", 0.85, 0.15, -0.55, sad=1.0, head=(0.28, 0, 0)), *who("m:nobody-0.12", "cook", 0.0, 0.80, 0.0, sad=1.0, arms=(-2.2, -0.35)), ("m:all+0.1", "cook", dict(arms="down", head=(0.35, 0, 0)), 0.4),
        # bring me some flour
        *place("b6-0.10", "camp", "els", things=("pot",)), *camp("b6-0.10"), *thing("b6-0.10", "pot", 0.45, 0.0, 0.0, 1.35), *who("b6-0.10", "els", -0.42, 0.15, 0.55), ("b6+0.3", "els", dict(head=(0.12, 0, 0.35), armL=(-1.1, 0.3)), 0.35), ("m:flour-0.05", "els", dict(armL=(-1.7, 0.2), head=(0, 0, 0), face=0.2), 0.3), *thing("m:flour+0.7", "fj", -0.82, -0.42, 0.0, 0.05), ("m:flour+0.75", "fj", dict(s=1.1), 0.25),
        *place("m:inpot-0.12", "camp", "els", things=("pot", "fr", "hnd", "fj")), *camp("m:inpot-0.12"), *soup("m:inpot-0.12"), *who("m:inpot-0.12", "els", 0.0, 0.66, 0.0, s=1.0, armL=(-1.75, -0.05)), *thing("m:inpot-0.12", "fj", 0.70, -0.10, 0.0, 1.1), *held("m:inpot-0.12", "hnd", "els.L", 0.0, -0.03, 0.03, 1.5), ("m:inpot+0.3", "hnd", dict(hold=None, x=0.02, y=0.10, z=0.95), 0.04), ("m:inpot+0.35", "hnd", dict(z=0.62), 0.22), ("m:inpot+0.58", "hnd", dict(vis=0.0), 0.02), ("m:inpot+0.4", "els", dict(armL=(-1.2, 0.0)), 0.25), ("m:now-0.1", "els", dict(arms=(-1.2, 0.7), joy=0.8), 0.3),
        # everybody ate
        *place("b7-0.10", "camp", "p1", "p2", "p3", "p4", things=("pot", "fr") + BOWLS), *camp("b7-0.10"), *soup("b7-0.10", 0.0, -0.15, 1.35), *eaters("b7-0.10"), ("b7+0.2", "p2", dict(arms=(-1.55, -0.20)), 0.25), ("b7+0.2", "bw2", dict(z=0.80, y=-0.30), 0.25), ("b7+0.9", "p2", dict(joy=1.0, arms=(-0.95, -0.12), z=0.05), 0.25), ("b7+0.9", "bw2", dict(z=0.55, y=-0.40), 0.25), ("b7+1.2", "p2", dict(z=0.0), 0.12), *[(f"m:ate-{0.1 - 0.06 * i:.2f}", n, dict(arms=(-1.55, -0.20), joy=1.0), 0.25) for i, n in enumerate(("p1", "p3"))], ("m:ate+0.1", "p4", dict(arms=(-1.55, -0.20), joy=1.0), 0.25), ("m:ate-0.1", "bw1", dict(z=0.80, y=-0.30), 0.25), ("m:ate-0.04", "bw3", dict(z=0.80, y=-0.30), 0.25), ("m:ate+0.1", "bw4", dict(z=0.80, y=-0.30), 0.25),
        # who picked that fruit?
        *place("b8-0.10", "camp", "p1", "p2", "p3", "cook"), *camp("b8-0.10"), *who("b8-0.10", "p1", -0.92, 0.10, 0.9), *who("b8-0.10", "p2", -0.35, 0.45, 0.5), *who("b8-0.10", "p3", 0.25, 0.40, -0.3), *who("b8-0.10", "cook", 0.85, 0.0, 0.5, head=(0, 0, 0.3)), ("m:never+0.6", "p1", dict(face=PI2 - 0.35), 0.3), ("m:never+0.8", "p2", dict(face=PI2 - 0.35), 0.3), ("m:never+1.0", "p3", dict(face=PI2 - 0.3), 0.3), ("m:bet-0.1", "cook", dict(face=0.0, head=(0.20, 0, 0), armL=(-2.2, -0.30)), 0.35), ("m:bet+0.8", "cook", dict(head=(0.05, 0, 0), joy=0.5), 0.3),
        # what did you cook?
        *place("b9-0.10", "camp", "pip", things=("pot", "gd1")), *camp("b9-0.10"), *thing("b9-0.10", "pot", 0.45, 0.25, 0.0, 1.25), *thing("b9-0.10", "gd1", -0.72, -0.20, 0.3, 1.1), *pip("b9-0.10", -0.20, -0.35, 0.9, s=0.70), ("m:cook+0.5", "pip", dict(face=0.0), 0.3), ("m:eat-0.1", "pip", dict(face=0.8), 0.25), ("m:eat+0.6", "pip", dict(face=0.0), 0.3), *nod("m:eat+1.0", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.94), -90, 8, 4.5, 45, 0.05),
        ("m:big-0.12", (0.0, 0.0, 0.92), -90, 5, 3.9, 45, 0.05),
        ("b2-0.10", (0.0, 0.2, 0.90), -90, 8, 5.2, 45, 0.05),
        ("m:found-0.12", (0.0, 0.0, 0.94), -90, 5, 4.2, 45, 0.05),
        ("m:idea-0.12", (0.0, 0.1, 0.76), -90, 12, 4.5, 45, 0.06),
        ("b3-0.10", (0.05, 0.0, 0.94), -90, 4, 3.3, 45, 0.05),
        ("b4-0.10", (0.0, 0.1, 0.86), -90, 10, 4.4, 45, 0.06),
        ("m:death-0.12", (0.0, 0.1, 0.96), -90, 8, 5.6, 45, 0.06),
        ("m:nobody-0.12", (0.0, 0.1, 0.92), -90, 7, 4.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.1, 0.86), -90, 8, 4.8, 45, 0.05),
        ("m:inpot-0.12", (0.0, 0.0, 0.92), -90, 7, 4.3, 45, 0.05),
        ("b7-0.10", (0.05, 0.1, 0.86), -90, 11, 4.5, 45, 0.05),
        ("b8-0.10", (0.0, 0.1, 0.96), -90, 8, 5.6, 45, 0.06),
        ("b9-0.10", (0.0, 0.1, 0.92), -90, 5, 4.8, 45, 0.05),
        (None, (0.02, 0.0, 0.60), -90, 8, 4.2, 45, 0.06),
    ],
    sfx=[("0.05", "crowd_shout.wav", 0.05), ("m:big+0.45", "clonk_big.wav", 0.06), ("m:found+0.0", "ding.wav", 0.05), ("m:put+0.2", "splash.wav", 0.05), ("m:put+0.55", "splash.wav", 0.05), ("m:put+0.85", "splash.wav", 0.05), ("m:death+0.0", "crowd_shout.wav", 0.07), ("m:inpot+0.5", "puff.wav", 0.05), ("m:ate+0.0", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

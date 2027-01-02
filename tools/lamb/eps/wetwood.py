"""Little Lamb Stories EP124: water on the wood, and fire from the sky (1 Kings 18). Family-friendly: what became of the men afterwards is left out."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(hill=("rkA", "rkB"), out=())
WHO = ("eli", "m1", "m2", "pip")
THINGS = ("alt", "altB", "bare", "wod", "trn", "wat", "jrA", "jrB", "prA", "prB", "spA", "spB", "fireA", "bolt1", "beamL", "heartA", "baal", "folk", "zz", "heap", "smk")
place = places(SETS, WHO, THINGS)
EL = dict(armL="down", armR="down")


def machinery(st, t):
    P = st.P
    for n in ("baal", "folk"):
        if st.state[n]["vis"] > 0.5:
            P.guests_pose(st.A[n]["root"], t, st.state[n]["look"])
    for n in ("fireA", "bolt1"):
        if st.state[n]["vis"] > 0.5:
            for i, o in enumerate(x for x in st.family(st.A[n]["root"]) if x.type == "MESH" and "_t" in x.name):
                if "z0" not in o:
                    o["z0"] = o.scale.z
                o.scale.z = o["z0"] * (1.0 + 0.13 * math.sin(10.0 * t + 2.1 * i))
                o.rotation_euler.y = 0.08 * math.sin(6.5 * t + 1.7 * i)


def hill(t):
    return thing(t, "rkA", -1.55, 1.7, 0.4, 1.2) + thing(t, "rkB", 1.65, 1.9, 1.9, 1.3)


def altar(t, x=0.0, y=0.0, s=0.86, wet=False):
    return thing(t, "alt", x, y, 0.0, s) + thing(t, "trn", x, y, 0.0, s) + (thing(t, "wat", x, y, 0.0, s) if wet else [])


HOLD, UP, SPOUT = (0.61, 0.19, 0.73), (0.62, 0.17, 0.98), (0.235, 0.14, 0.87)      # the barrel in their hands, tipped over, where the water starts


def pour(t, d=1.5):
    """Two men tip two barrels over the wood, once; the barrels stay between their hands."""
    k = [(f"{t}-0.05", m, dict(arms=(-2.1, 0.0), lean=-0.16), 0.30) for m in ("m1", "m2")] + [(f"{t}+{d - 0.45:.2f}", m, dict(arms=(-1.75, 0.0), lean=0.0), 0.30) for m in ("m1", "m2")]
    for j, p, sp, sd in (("jrA", "prA", "spA", -1), ("jrB", "prB", "spB", 1)):
        k += [(f"{t}-0.05", j, dict(ry=-sd * 1.95, x=sd * UP[0], y=UP[1], z=UP[2]), 0.30), (f"{t}+0.20", p, dict(vis=1.0, sz=0.05), 0.02), (f"{t}+0.22", p, dict(sz=0.30), 0.20), (f"{t}+0.38", sp, dict(s=0.27), 0.10), (f"{t}+0.55", sp, dict(s=0.22), 0.2), (f"{t}+{d - 0.45:.2f}", sp, dict(s=0.0), 0.2),
              (f"{t}+{d - 0.50:.2f}", p, dict(vis=0.0), 0.02), (f"{t}+{d - 0.45:.2f}", j, dict(ry=-sd * 0.10, x=sd * HOLD[0], y=HOLD[1], z=HOLD[2]), 0.30)]
    return k


def barrels(t):
    k = []
    for j, p, sp, sd in (("jrA", "prA", "spA", -1), ("jrB", "prB", "spB", 1)):
        k += thing(t, j, sd * HOLD[0], HOLD[1], 0.0, 0.66, HOLD[2], ry=-sd * 0.10) + [(t, p, dict(x=sd * SPOUT[0], y=SPOUT[1], z=SPOUT[2], sz=0.05, s=1.0, vis=0.0), 0.02)] + thing(t, sp, sd * SPOUT[0], SPOUT[1], 0.0, 0.0, 0.62)
    return k + who(t, "m1", -0.93, 0.34, PI2 - 0.45, arms=(-1.75, 0.0)) + who(t, "m2", 0.93, 0.34, -PI2 + 0.45, arms=(-1.75, 0.0))


EP = dict(
    slug="wetwood", title="HE POURED WATER ON THE WOOD", ref="1 Kings 18",
    verse=["\u201cHear me, O LORD, hear me,", "that this people may know", "that thou art the LORD God.\u201d"],
    verse_ref="1 KINGS 18:37 (KJV)",
    vo=dict(
        text=("He wanted the wood to catch fire. So he poured water on it.\n"
              "Elijah was all alone. And on the other side, there were four hundred and fifty men, who prayed to Baal.\n"
              "\"Let's find out who's really God,\" he said. \"You ask yours for fire. And I'll ask mine.\"\n"
              "So they went first. And they shouted, all morning. And they jumped up and down. And nothing happened.\n"
              "\"Shout louder!\" said Elijah. \"Maybe he's asleep!\"\n"
              "And then it was his turn. And he put the wood on the stones. And he said, \"Now pour water on it.\" Four barrels!\n"
              "\"Do it again.\" And, \"Do it one more time.\" And the water ran all the way around.\n"
              "And he didn't shout. He just prayed. \"Let them know that you're God. And that you want them back.\"\n"
              "And fire came down from the sky! And it burned up the wood. And the stones! And it even drank up the water!\n"
              "Why do you think he made it so hard?"),
        beats=["He wanted the wood", "Elijah was all alone.", "\"Let's find out who's", "So they went first.", "\"Shout louder!\" said Elijah.", "And then it was", "\"Do it again.\" And,", "And he didn't shout.", "And fire came down", "Why do you think"],
        marks={"poured": "So he poured", "side": "And on the other side", "lets": "\"Let's find", "yours": "\"You ask yours", "mine": "And I'll ask", "shout": "And they shouted", "jump": "And they jumped", "nothing": "And nothing", "louder": "\"Shout louder", "asleep": "\"Maybe he's", "turn": "And then it was", "wood": "And he put the wood", "pour": "And he said, \"Now", "four": "Four barrels", "again": "\"Do it again", "more": "\"Do it one more", "around": "And the water ran", "prayed": "He just prayed", "know": "\"Let them know", "back": "And that you want", "fire": "And fire came", "burned": "And it burned", "stones": "And the stones", "drank": "And it even", "hard": "Why do you think"},
        hold=3.6),
    music=dict(sad="b2", resolve="m:fire"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("m:fire-0.12", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    flash=[("m:fire+0.05", 0.10, 0.55, 0.75)],
    labels=[("m:four-0.05", "b6-0.15", "x 1"), ("m:again-0.05", "m:more-0.15", "x 2"), ("m:more+0.05", "m:around-0.15", "x 3")],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        eli=dict(preset="elder", robe=(0.36, 0.25, 0.19), cloth=(0.34, 0.40, 0.56), s=0.0), m1=dict(preset="man4", robe=(0.50, 0.44, 0.30), beard=False, s=0.0), m2=dict(preset="man3", robe=(0.40, 0.46, 0.50), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), alt=dict(kind="stonealtar", vis=0.0), altB=dict(kind="stonealtar", vis=0.0), bare=dict(kind="stonealtar", vis=0.0, args=dict(wood=False)), wod=dict(kind="stonealtar", vis=0.0, args=dict(stones=False)), trn=dict(kind="trench", vis=0.0), wat=dict(kind="trenchwater", vis=0.0),
        jrA=dict(kind="jar", vis=0.0), jrB=dict(kind="jar", vis=0.0), prA=dict(kind="pour", vis=0.0), prB=dict(kind="pour", vis=0.0), spA=dict(kind="splash", vis=0.0), spB=dict(kind="splash", vis=0.0),
        fireA=dict(kind="fire", vis=0.0, args=dict(spots=((-0.30, 0.0, 0.80), (0.0, 0.05, 1.20), (0.30, 0.0, 0.85), (-0.15, -0.14, 0.62), (0.17, -0.14, 0.66)))), bolt1=dict(kind="fire", vis=0.0, args=dict(spots=((-0.08, 0.0, 2.2), (0.10, 0.04, 2.6), (0.02, -0.06, 1.9)))),
        beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.50, r1=0.22, power=46.0, a=0.10)), heartA=dict(kind="heart", vis=0.0), baal=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 5), (1.32, 6)), s=0.74, gap=0.50)), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 5)), s=0.76, gap=0.50)),
        zz=dict(kind="zzz", vis=0.0), heap=dict(kind="dirtpile", vis=0.0, args=dict(r=0.40, h=0.10)), smk=dict(kind="puffs", vis=0.0), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he wanted it to burn, so he poured water on it
        *place("0", "hill", "eli", "m1", "m2", things=("alt", "trn", "jrA", "jrB", "prA", "prB", "spA", "spB")), *hill("0"), *altar("0"), *who("0", "eli", 0.0, 0.74, 0.0, s=1.0, arms=(-0.9, 0.6)), *barrels("0"), *pour("m:poured+0.0", 1.7),
        # one man, and four hundred and fifty
        *place("b1-0.10", "hill", "eli"), *hill("b1-0.10"), *who("b1-0.10", "eli", 0.0, 0.0, 0.0, head=(0, 0, -0.5)), ("b1+0.7", "eli", dict(head=(0, 0, 0.5)), 0.4), ("b1+1.3", "eli", dict(head=(0, 0, 0)), 0.3),
        *place("m:side-0.12", "hill", things=("baal",)), *hill("m:side-0.12"), *thing("m:side-0.12", "baal", 0.0, 0.0), ("m:side-0.1", "baal", dict(look=0.35), 0.1),
        # let's find out
        *place("b2-0.10", "hill", "eli", things=("alt", "altB")), *hill("b2-0.10"), *who("b2-0.10", "eli", 0.0, -0.30, 0.0, armL=(-1.6, 0.3)), *thing("b2-0.10", "alt", 0.78, 0.55, 0.0, 0.62), *thing("b2-0.10", "altB", -0.78, 0.55, 0.0, 0.62), ("m:yours-0.05", "eli", dict(armL="down", armR=(-1.35, 0.95), head=(0, 0, -0.5)), 0.3), ("m:mine-0.05", "eli", dict(armR="down", armL=(-1.35, 0.95), head=(0, 0, 0.5)), 0.3),
        # they shout, all morning
        *place("b3-0.10", "hill", things=("baal", "altB")), *hill("b3-0.10"), *thing("b3-0.10", "altB", 0.0, -0.20, 0.0, 0.62), *thing("b3-0.10", "baal", 0.0, 0.62), ("m:shout-0.1", "baal", dict(look=0.7), 0.2), ("m:jump-0.05", "baal", dict(look=2.6), 0.3), ("m:nothing-0.15", "baal", dict(look=0.0), 0.15),
        # louder! maybe he's asleep
        *place("b4-0.10", "hill", "eli"), *hill("b4-0.10"), *who("b4-0.10", "eli", 0.0, 0.0, 0.25, armL=(-2.06, -0.16), armR=(-2.06, -0.16), joy=0.5, lean=0.06),
        *place("m:asleep-0.15", "hill", "eli", things=("altB", "zz")), *hill("m:asleep-0.15"), *who("m:asleep-0.15", "eli", -0.55, 0.10, 0.45, joy=0.6, armL=(-1.3, 0.35)), *thing("m:asleep-0.15", "altB", 0.42, 0.20, 0.0, 0.62), *thing("m:asleep-0.15", "zz", 0.42, 0.10, 0.0, 0.0, 0.62), ("m:asleep+0.1", "zz", dict(s=1.0), 0.4),
        # his turn
        *place("b5-0.10", "hill", "eli", things=("bare", "wod", "trn")), *hill("b5-0.10"), *thing("b5-0.10", "bare", 0.0, 0.0, 0.0, 0.86), *thing("b5-0.10", "trn", 0.0, 0.0, 0.0, 0.86), *who("b5-0.10", "eli", 0.0, 0.60, 0.0, s=1.0, arms=(-1.333, 0.508)), *thing("b5-0.10", "wod", 0.0, 0.10, 0.0, 0.86, 0.23),
        # he holds the wood by its ends, lifts it a little and lets it down on the stones
        ("m:wood-0.10", "eli", dict(arms=(-1.55, 0.508)), 0.30), ("m:wood-0.10", "wod", dict(z=0.303, y=0.09), 0.30), ("m:wood+0.35", "wod", dict(z=0.0, y=0.0), 0.24), ("m:wood+0.33", "eli", dict(arms=(-1.25, 0.85)), 0.26), ("m:wood+0.85", "eli", dict(arms=(-0.9, 0.6)), 0.40),
        *place("m:pour-0.12", "hill", "eli", "m1", "m2", things=("alt", "trn", "jrA", "jrB", "prA", "prB", "spA", "spB")), *hill("m:pour-0.12"), *altar("m:pour-0.12"), *who("m:pour-0.12", "eli", 0.0, 0.74, 0.0, s=1.0, armL=(-1.6, 0.3), armR="down"), *barrels("m:pour-0.12"), *shake("m:pour+0.5", "m1", 3, 0.25, 0.12), *pour("m:four+0.0", 1.4),
        # again, and one more time
        *place("b6-0.10", "hill", "eli", "m1", "m2", things=("alt", "trn", "jrA", "jrB", "prA", "prB", "spA", "spB")), *hill("b6-0.10"), *altar("b6-0.10"), *who("b6-0.10", "eli", 0.0, 0.74, 0.0, s=1.0, armL=(-1.6, 0.3), armR="down"), *barrels("b6-0.10"), *pour("m:again+0.05", 1.35), ("m:more-0.05", "eli", dict(armL=(-2.3, 0.2)), 0.25), *pour("m:more+0.15", 1.5),
        *place("m:around-0.12", "hill", things=("alt", "trn", "wat")), *hill("m:around-0.12"), *altar("m:around-0.12", s=1.15, wet=True), ("m:around-0.11", "wat", dict(sz=0.01, z=-0.03), 0.01), ("m:around+0.1", "wat", dict(sz=1.0, z=0.0), 0.9),
        # he didn't shout
        *place("b7-0.10", "hill", "eli"), *hill("b7-0.10"), *who("b7-0.10", "eli", 0.0, 0.0, 0.0, kneel=0.0, head=(-0.10, 0, 0)), ("m:prayed-0.2", "eli", dict(kneel=1.0, arms="pray", eyes=1.0, head=(0.12, 0, 0)), 0.6),
        *place("m:know-0.12", "hill", "eli", things=("beamL",)), *hill("m:know-0.12"), *who("m:know-0.12", "eli", 0.0, 0.0, 0.15, kneel=1.0, arms=(-1.9, 0.55), head=(-0.30, 0, 0)), *thing("m:know-0.12", "beamL", 0.0, 0.55, 0.0, 1.0),
        *place("m:back-0.10", "hill", things=("folk", "heartA")), *hill("m:back-0.10"), *thing("m:back-0.10", "folk", 0.0, 0.30), *thing("m:back-0.10", "heartA", 0.0, -0.15, 0.0, 0.3, 1.28), ("m:back+0.1", "heartA", dict(s=1.0), 0.35), ("m:back+0.7", "heartA", dict(s=1.15), 0.2), ("m:back+0.95", "heartA", dict(s=1.0), 0.2),
        # fire from the sky
        *place("m:fire-0.12", "hill", "eli", things=("alt", "trn", "wat", "bolt1")), *hill("m:fire-0.12"), *altar("m:fire-0.12", wet=True), *who("m:fire-0.12", "eli", -0.98, 0.55, PI2 - 0.5, arms=(-1.6, 0.6)), *thing("m:fire-0.12", "bolt1", 0.0, 0.0, 0.0, 1.0, 5.4, rx=PI), ("m:fire-0.05", "bolt1", dict(z=3.1), 0.18), ("m:fire+0.14", "eli", dict(x=-1.02, lean=-0.10, arms=(-2.4, 0.4)), 0.15), *thing("m:fire+0.13", "fireA", 0.0, 0.0, 0.0, 0.2, 0.50), ("m:fire+0.16", "fireA", dict(s=1.05), 0.25), ("m:fire+0.7", "bolt1", dict(sz=0.05, z=1.2), 0.4), ("m:fire+1.12", "bolt1", dict(vis=0.0), 0.02),
        ("m:burned+0.2", "bare", dict(x=0.0, y=0.0, z=0.0, rz=0.0, s=0.86, vis=1.0), 0.02), ("m:burned+0.2", "alt", dict(vis=0.0), 0.02), ("m:burned+0.2", "fireA", dict(z=0.40), 0.5), ("m:stones+0.1", "bare", dict(sz=0.12), 0.8), ("m:stones+0.1", "fireA", dict(z=0.05, s=0.95), 0.7), ("m:stones+0.92", "bare", dict(vis=0.0), 0.02), *thing("m:stones+0.75", "heap", 0.0, 0.0, 0.0, 1.0),
        ("m:drank+0.3", "wat", dict(sz=0.01, z=-0.03), 0.9), ("m:drank+1.3", "fireA", dict(s=0.0), 0.5),
        # why so hard?
        *place("b9-0.10", "hill", "pip", things=("heap", "trn")), *hill("b9-0.10"), *thing("b9-0.10", "heap", 0.0, 0.30, 0.0, 0.9), *thing("b9-0.10", "trn", 0.0, 0.30, 0.0, 0.86), *pip("b9-0.10", 0.0, -0.75, 0.6, s=0.66), ("b9+0.6", "pip", dict(face=0.0), 0.35), *nod("b9+1.2", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.2, 1.02), -90, 8, 5.9, 45, 0.06),
        ("m:side-0.12", (0.0, 0.0, 0.92), -90, 5, 4.6, 45, 0.06),
        ("b2-0.10", (0.0, 0.5, 0.98), -90, 7, 5.3, 45, 0.10),
        ("b3-0.10", (0.0, 0.1, 0.90), -90, 6, 5.1, 45, 0.05),
        ("b4-0.10", (0.0, 0.5, 0.92), -90, 8, 5.4, 45, 0.06),
        ("m:asleep-0.15", (0.0, 0.0, 0.94), -90, 4, 3.3, 45, 0.06),
        ("b5-0.10", (-0.05, 0.1, 0.90), -90, 6, 4.3, 45, 0.05),
        ("m:pour-0.12", (0.0, 0.2, 0.86), -90, 8, 4.6, 45, 0.06),
        ("b6-0.10", (0.0, 0.2, 0.96), -90, 8, 5.6, 45, 0.06),
        ("m:around-0.12", (0.0, 0.2, 0.92), -90, 9, 5.4, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 0.46), -90, 16, 4.8, 45, 0.08),
        ("m:know-0.12", (0.0, 0.0, 0.82), -90, 5, 3.9, 45, 0.06),
        ("m:back-0.10", (0.0, 0.1, 0.92), -90, 4, 4.2, 45, 0.06),
        ("m:fire-0.12", (0.0, 0.5, 0.98), -90, 6, 4.9, 45, 0.05),
        ("b9-0.10", (-0.10, 0.1, 1.02), -90, 7, 5.6, 45, 0.05),
        (None, (0.0, 0.0, 0.58), -90, 9, 4.2, 45, 0.06),
    ],
    sfx=[("m:poured+0.2", "pour_oil.wav", 0.06), ("m:jump+0.0", "crowd_shout.wav", 0.07), ("m:four+0.2", "splash.wav", 0.05), ("m:again+0.3", "splash.wav", 0.05), ("m:more+0.4", "splash.wav", 0.06), ("m:fire+0.05", "quake.wav", 0.08), ("m:fire+0.15", "fire_roar.wav", 0.10), ("m:drank+0.4", "puff.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

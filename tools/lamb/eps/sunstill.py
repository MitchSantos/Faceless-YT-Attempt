"""Little Lamb Stories EP137: Joshua talks to the sun (Joshua 10:5-14). Family-friendly: the battle is only two rows of soldiers and dust far away."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(field=("rkA", "rkB"), road=("ol", "rkB"), town=("wal", "rkB"), out=())
KG = ("k1", "k2", "k3", "k4", "k5")
WHO = ("jos", "gA", "gB", "o1") + KG + ("pip",)
THINGS = ("sunb", "moonA", "strs", "army", "army2", "shA", "shB", "dstA", "dstB", "crg", "warm", "swd")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["dstA"]["vis"] > 0.5:
        st.P.scuffle_pose(st.A["dstA"]["root"], t)
    for n in ("army", "army2"):
        c = st.state[n]
        if c["vis"] > 0.5:
            st.P.legion_pose(st.A[n]["root"], t, c["rx"], 0.0)
            st.A[n]["root"].rotation_euler = (0, 0, c["rz"])


def field(t):
    return thing(t, "rkA", -1.45, 2.2, 0.4, 1.2) + thing(t, "rkB", 1.50, 2.5, 1.6, 1.1)


def road(t):
    return thing(t, "ol", 1.40, 2.2, 0.0, 1.2) + thing(t, "rkB", -1.45, 2.3, 1.6, 1.1)


def sun(t, x, z, s=1.0):
    return thing(t, "sunb", x, 4.6, 0.0, s, z)


def moon(t, x, z, s=1.0):
    return thing(t, "moonA", x, 4.6, 0.0, s, z)


EP = dict(
    slug="sunstill", title="SUN, STAND STILL!", ref="Joshua 10",
    verse=["\u201cAnd there was no day", "like that before it", "or after it.\u201d"],
    verse_ref="JOSHUA 10:14 (KJV)",
    vo=dict(
        text=("The day was too short. So he talked to the sun.\n"
              "Do you remember the people who tricked Joshua, with their old shoes? Well, now they were in big trouble. Five kings were coming to get them.\n"
              "\"Help us! Hurry!\" And Joshua could have said, \"That's what you get.\"\n"
              "But he had made them a promise. So he got up. And he walked, all night long.\n"
              "And in the morning, they fought. And they were winning! But they needed more time.\n"
              "And Joshua looked up. And he said it, in front of everybody. \"Sun! Stand still!\"\n"
              "And it stood still. And the moon stopped, too. For almost a whole day.\n"
              "And the Bible says, there was never a day like that one. Not before. And not after.\n"
              "And all of that... for people who had lied to him.\n"
              "Who would you walk all night for?"),
        beats=["The day was too", "Do you remember the", "\"Help us! Hurry!\" And", "But he had made", "And in the morning,", "And Joshua looked up.", "And it stood still.", "And the Bible says,", "And all of that...", "Who would you walk"],
        marks={"so0": "So he talked", "tricked": "who tricked", "shoes": "old shoes", "now": "Well, now", "five": "Five kings", "hurry": "Hurry!", "could": "And Joshua could", "get": "\"That's what", "promise": "a promise", "got": "So he got up", "walked": "And he walked", "win": "And they were winning", "but": "But they needed", "up": "Joshua looked up", "front": "in front of", "sun": "\"Sun!", "still": "Stand still", "stood": "And it stood", "moon": "And the moon", "almost": "For almost", "before": "Not before", "after": "And not after", "lied": "for people who", "walk": "walk all night"},
        hold=3.6),
    music=dict(sad="b2", resolve="m:stood"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:got-0.12", "night", 0.04), ("b4-0.10", "morning", 0.04), ("m:but-0.12", "dusk", 0.04), ("m:stood-0.12", "story", 0.04), ("b7-0.10", "morning", 0.04), ("b8-0.10", "story", 0.04), ("b9-0.10", "night", 0.04)],
    flash=[("m:still+0.10", 0.10, 0.45, 0.35)],
    clip_ok=[(n, "*") for n in THINGS + ("rkA", "rkB", "ol", "wal")],
    touch=[("gA", "gB"), ("jos", "gA"), ("jos", "o1")] + [(a, b) for i, a in enumerate(KG) for b in KG[i + 1:]],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jos=dict(preset="man4", robe=(0.62, 0.26, 0.18), hair=(0.22, 0.13, 0.08), beard=True, brows=True, s=0.0), gA=dict(preset="man3", robe=(0.34, 0.42, 0.50), brows=True, s=0.0), gB=dict(preset="man1", robe=(0.40, 0.48, 0.34), brows=True, s=0.0), o1=dict(preset="man4", robe=(0.34, 0.40, 0.30), brows=True, s=0.0),
        k1=dict(preset="king", robe=(0.44, 0.12, 0.12), s=0.0), k2=dict(preset="king", robe=(0.14, 0.24, 0.44), s=0.0), k3=dict(preset="king", robe=(0.36, 0.16, 0.38), s=0.0), k4=dict(preset="king", robe=(0.14, 0.34, 0.24), s=0.0), k5=dict(preset="king", robe=(0.56, 0.38, 0.12), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        rkA=dict(kind="rocks", vis=0.0), rkB=dict(kind="rocks", vis=0.0), ol=dict(kind="olive", vis=0.0), wal=dict(kind="citygate", vis=0.0), sunb=dict(kind="sunball", vis=0.0), moonA=dict(kind="moon", vis=0.0), strs=dict(kind="stars", vis=0.0), army=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5), (0.92, 4)), s=0.66)), army2=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5), (0.92, 4)), s=0.66, tag="b")),
        shA=dict(kind="oldshoes", vis=0.0), shB=dict(kind="oldshoes", vis=0.0), dstA=dict(kind="scuffle", vis=0.0), dstB=dict(kind="heart", vis=0.0), crg=dict(kind="boulder", vis=0.0), swd=dict(kind="horn", vis=0.0),
        **{f"cr{i}": dict(kind="crown", vis=0.0) for i in range(1, 6)},
        warm=dict(kind="glow", x=0.0, y=-1.5, z=1.75, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.8)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the day was too short, so he talked to the sun
        *place("0", "field", "jos", things=("sunb", "crg")), *field("0"), *thing("0", "crg", 0.0, 0.20, 0.0, 0.55), *who("0", "jos", 0.0, -0.40, 0.45, s=0.98), *sun("0", 0.72, 1.90, 1.1), ("0.2", "jos", dict(head=(-0.20, 0, 0.25)), 0.4), ("m:so0-0.05", "jos", dict(armL=(-2.2, 0.35), face=0.75), 0.35), ("m:so0+0.6", "jos", dict(armR=(-1.6, 0.5)), 0.35),
        # the people with the old shoes
        *place("b1-0.10", "town", "gA", "gB", things=("shA", "shB")), *thing("b1-0.10", "wal", 0.0, 1.4), *thing("b1-0.10", "rkB", 1.6, 1.4, 1.6, 0.8), *who("b1-0.10", "gA", -0.40, 0.05, 0.25), *who("b1-0.10", "gB", 0.40, 0.05, -0.25), *thing("b1-0.10", "shA", -0.40, -0.48, 0.2, 1.7), *thing("b1-0.10", "shB", 0.40, -0.48, -0.2, 1.7), ("m:tricked+0.0", "gA", dict(armL=(-2.05, -0.30), head=(0, 0, 0.35)), 0.3), ("m:tricked+0.2", "gB", dict(armR=(-2.05, -0.30), head=(0, 0, -0.35)), 0.3), ("m:now-0.05", "gA", dict(arms=(-2.2, -0.32), head=(-0.1, 0, 0), sad=1.0), 0.3), ("m:now+0.1", "gB", dict(arms=(-2.4, 0.5), head=(-0.1, 0, 0), sad=1.0), 0.3), *shake("m:now+0.5", "gA", 5, 0.25, 0.12),
        *place("m:five-0.12", "field", *KG), *field("m:five-0.12"), *[k for i, n in enumerate(KG) for x, y in [((-0.86, 0.35), (-0.44, 0.75), (0.0, 0.25), (0.44, 0.75), (0.86, 0.35))[i]] for k in who("m:five-0.12", n, x, y + 1.0, 0.0, sad=0.8, arms="hips") + held("m:five-0.12", f"cr{i + 1}", f"{n}.robe", 0.0, 0.05, 1.235, 1.0) + [("m:five-0.05", n, dict(y=y), 2.2)]],
        # help us!
        *place("b2-0.10", "road", "jos", "gA"), *road("b2-0.10"), *who("b2-0.10", "jos", 0.42, 0.05, -0.85), *who("b2-0.10", "gA", -1.5, -0.10, PI2 - 0.4, arms=(-1.6, 0.4), sad=0.8), ("b2-0.05", "gA", dict(x=-0.40), 0.7), ("m:hurry-0.05", "gA", dict(kneel=0.5, arms=(-1.5, -0.10)), 0.3), ("m:could-0.05", "jos", dict(face=-0.15, arms=(-1.2, -0.30)), 0.4), ("m:get-0.05", "jos", dict(head=(0, 0.14, 0)), 0.3), *shake("m:get+0.4", "gA", 4, 0.22, 0.14),
        # but he had made them a promise
        *place("b3-0.10", "road", "jos"), *road("b3-0.10"), *who("b3-0.10", "jos", 0.0, 0.0, 0.0, s=1.05), ("b3+0.2", "jos", dict(armL=(-1.95, -0.32)), 0.4), *nod("m:promise+0.3", "jos", 2),
        *place("m:got-0.12", "road", "jos", things=("army", "strs", "moonA", "warm")), *road("m:got-0.12"), *thing("m:got-0.12", "strs", 0.0, 6.0), *moon("m:got-0.12", 0.70, 3.05, 1.1), *thing("m:got-0.12", "army", -0.10, 1.05, 0.0, 1.0, 0.0, rx=1.0), *who("m:got-0.12", "jos", 0.0, 0.35, 0.0, armL=(-0.5, 0.1)), ("m:got-0.05", "jos", dict(y=-0.35), 5.2), ("m:got-0.05", "army", dict(y=0.45), 5.2),
        # and in the morning they fought
        *place("b4-0.10", "field", things=("army", "army2", "sunb")), *field("b4-0.10"), *sun("b4-0.10", 0.35, 2.75), *thing("b4-0.10", "army", -1.55, 0.7, PI2 - 0.2, 0.80, 0.0, rx=1.0), *thing("b4-0.10", "army2", 1.55, 0.7, -PI2 + 0.2, 0.80, 0.0, rx=1.0), ("b4-0.05", "army", dict(x=-0.92), 1.3), ("b4-0.05", "army2", dict(x=0.92), 1.3), *thing("b4+1.0", "dstA", 0.0, 0.0, 0.0, 0.05, 0.30), ("b4+1.05", "dstA", dict(s=0.62), 0.3), ("m:win-0.1", "army2", dict(x=1.45), 2.2), ("m:win-0.1", "army", dict(x=-0.60), 2.2), ("m:win-0.1", "dstA", dict(x=0.40), 2.2),
        *place("m:but-0.12", "field", "jos", things=("sunb",)), *field("m:but-0.12"), *sun("m:but-0.12", 0.42, 2.20, 1.1), ("m:but-0.05", "sunb", dict(z=1.55), 3.0), *who("m:but-0.12", "jos", -0.25, 0.0, PI - 0.6, armL=(-2.3, -0.10)),
        # Sun! Stand still!
        *place("b5-0.10", "field", "jos", "o1", things=("sunb", "crg", "army")), *field("b5-0.10"), *sun("b5-0.10", 0.62, 2.30, 1.1), ("b5-0.05", "sunb", dict(z=1.95), 5.0), *thing("b5-0.10", "crg", -0.15, 0.30, 0.0, 0.80), *who("b5-0.10", "jos", -0.15, -0.35, 0.2, s=0.98), *thing("b5-0.10", "army", -0.9, 1.75, 0.15, 0.9), ("b5-0.09", "o1", dict(vis=0.0), 0.01), ("m:up-0.05", "jos", dict(head=(-0.28, 0, 0.3)), 0.4), ("m:front+0.0", "jos", dict(face=0.55, arms=(-0.6, 0.4)), 0.4), ("m:sun-0.05", "jos", dict(armL=(-2.5, 0.40), head=(-0.15, 0, 0.2)), 0.22), ("m:still-0.05", "jos", dict(armR=(-2.5, 0.40), lean=0.06), 0.2),
        # and it stood still; and the moon stopped, too
        *place("m:stood-0.12", "field", things=("sunb",)), *field("m:stood-0.12"), *sun("m:stood-0.12", 0.50, 1.95, 1.25), *thing("m:moon-0.3", "moonA", -3.4, 4.6, 0.0, 1.1, 1.75), ("m:moon-0.25", "moonA", dict(x=-0.55, z=2.45), 1.2),
        *place("m:almost-0.12", "field", "jos", "o1", things=("sunb", "moonA")), *field("m:almost-0.12"), *sun("m:almost-0.12", 0.62, 2.35, 1.0), *moon("m:almost-0.12", -0.62, 2.55, 0.95), *who("m:almost-0.12", "jos", -0.32, 0.0, PI - 0.4, arms=(-1.4, 0.7)), *who("m:almost-0.12", "o1", 0.36, 0.05, PI + 0.4, arms=(-2.2, -0.30)),
        # there was never a day like that one
        *place("b7-0.10", "field", "jos", things=("sunb", "army")), *field("b7-0.10"), *sun("b7-0.10", 0.0, 2.75, 1.3), *thing("b7-0.10", "army", 0.0, 1.0, 0.0, 1.0, 0.0), *who("b7-0.10", "jos", 0.0, 0.0, 0.0, joy=0.8, arms=(-0.8, 0.8)), *shake("m:before+0.1", "jos", 3, 0.24, 0.14), *shake("m:after+0.1", "jos", 3, 0.24, 0.14),
        # and all of that for people who had lied to him
        *place("b8-0.10", "town", "jos", "gA", "gB", things=("shA",)), *thing("b8-0.10", "wal", 0.0, 1.4), *thing("b8-0.10", "rkB", 1.6, 1.4, 1.6, 0.8), *who("b8-0.10", "jos", 0.50, 0.0, -0.75, joy=0.6), *who("b8-0.10", "gA", -0.26, 0.0, 0.75, kneel=0.3, head=(0.3, 0, 0), sad=0.4), *who("b8-0.10", "gB", -0.80, 0.35, 0.6, kneel=0.3, head=(0.3, 0, 0), sad=0.4), *thing("b8-0.10", "shA", 0.08, -0.50, 0.2, 1.4), ("m:lied+0.1", "jos", dict(armR=(-1.25, 0.05), lean=0.10), 0.4), ("m:lied+0.6", "gA", dict(kneel=0.0, head=(0, 0, 0), sad=0.0, joy=0.6), 0.5),
        # who would you walk all night for?
        *place("b9-0.10", "road", "pip", things=("moonA", "strs", "warm")), *road("b9-0.10"), *thing("b9-0.10", "strs", 0.0, 6.0), *moon("b9-0.10", -0.55, 2.55, 1.0), *pip("b9-0.10", -0.75, 0.25, PI2 - 0.5, s=0.75), ("b9-0.05", "pip", dict(x=0.05, y=-0.30), 1.5), ("m:walk+0.0", "pip", dict(face=0.0), 0.35), *nod("m:walk+0.6", "pip", 2),
    ],
    shots=[
        ("b1-0.10", (0.10, 0.1, 1.00), -90, 4, 4.8, 45, 0.06),
        ("m:five-0.12", (0.0, 0.0, 0.88), -90, 7, 4.6, 45, 0.05),
        ("b2-0.10", (0.0, 0.2, 0.94), -90, 6, 5.4, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.05),
        ("m:got-0.12", (0.0, 0.0, 0.96), -90, 4, 3.5, 45, 0.05),
        ("b4-0.10", (0.0, 0.2, 1.10), -90, 5, 5.2, 45, 0.05),
        ("m:but-0.12", (0.0, 0.2, 1.00), -90, 8, 5.6, 45, 0.05),
        ("b5-0.10", (0.0, 0.1, 1.08), -90, 4, 4.4, 45, 0.05),
        ("m:stood-0.12", (0.05, 0.1, 1.12), -90, 4, 4.8, 45, 0.06),
        ("m:almost-0.12", (0.0, 1.0, 1.45), -90, 3, 5.6, 45, 0.05),
        ("b7-0.10", (0.0, 0.2, 1.14), -90, 4, 4.8, 45, 0.05),
        ("b8-0.10", (0.0, 0.2, 1.14), -90, 5, 5.0, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 0.92), -90, 5, 4.4, 45, 0.05),
        (None, (0.0, 0.0, 0.74), -90, 7, 4.3, 45, 0.06),
    ],
    sfx=[("m:five+0.0", "stomp.wav", 0.06), ("m:five+0.6", "stomp.wav", 0.06), ("m:got+0.4", "crowd_walk.wav", 0.05), ("b4+0.6", "clink.wav", 0.05), ("b4+0.9", "clonk.wav", 0.05), ("m:still+0.12", "stomp.wav", 0.07), ("m:stood+0.0", "sparkle.wav", 0.08), ("m:moon+0.4", "ding.wav", 0.06)],
)

if __name__ == "__main__":
    stage.main(EP)

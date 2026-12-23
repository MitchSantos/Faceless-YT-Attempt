"""Little Lamb Stories EP44: Jacob's ladder (Genesis 28:10-19). Family-friendly. God is only ever a light, never a figure."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(home=("house",), wild=(), night=("stars",), dream=("stars", "stairs", "gate", "warm"), dawn=())
WHO = ("jacob", "esau", "f1", "f2", "pip")
THINGS = ("rock", "bed", "bag", "stick", "shine", "flask", "oil", "z")
place = places(SETS, WHO, THINGS)
RX, RY = -0.52, -0.55                        # where the hard pillow lies


def asleep(t, eyes=1.0, **ch):
    """On his back, head on the stone at the left."""
    return who(t, "jacob", RX + 1.02, RY, PI2, z=0.115, lie=1.0, eyes=eyes, **dict(dict(arms=(0.05, 0.10), head=(0.0, 0, 0)), **ch)) + thing(t, "rock", RX + 0.02, RY)


def dream(st, t):
    """The stairs build themselves from the ground up; then the angels walk on them."""
    sky = stage.bpy.data.objects["sky"]
    if sky.scale.z < 1.5:                    # a taller sky: here we look right up into it
        sky.scale.z, sky.location.z = 1.75, sky.location.z + 0.75 * 4.0
    a = st.A["stairs"]["root"]
    if st.state["stairs"]["vis"] < 0.5:
        return
    t0 = st.T("m:stairway-0.10")
    u = 0.10 if t < st.T("b1") else min(1.0, max(0.0, (t - t0) / 2.6))
    st.P.stair_pose(a, t, 1.0 if t > st.T("m:bottom") else u, speed=0.62, folk=1.0 if t > st.T("m:bottom-0.2") else 0.0)
    g = st.A["gate"]["root"]
    q = 0.0 if t < st.T("m:top-0.9") else min(1.0, (t - st.T("m:top-0.9")) / 0.6)
    g.scale = (max(1e-4, q),) * 3
    for o, e in st.lamps["gate"]:
        o.data.energy = e * q


EP = dict(
    slug="ladder", title="THE STAIRWAY TO HEAVEN", ref="Genesis 28",
    verse=["\u201cAnd, behold, I am with thee,", "and will keep thee in all places", "whither thou goest.\u201d"],
    verse_ref="GENESIS 28:15 (KJV)",
    vo=dict(
        text=("He used a rock for a pillow... and that night, he saw heaven open.\n"
              "Jacob had tricked his own brother. Now he was running away from home. No bed. No friends. Nobody.\n"
              "The sun went down, so he lay down right there in the dirt.\n"
              "And then... he dreamed.\n"
              "A stairway! The bottom was on the ground, and the top reached all the way to heaven. And angels were going up... and coming down.\n"
              "And God spoke to him. \"I am with you. I will watch over you wherever you go. And I will bring you back home.\"\n"
              "Not, \"Clean up your mess first.\" Just... \"I am with you.\"\n"
              "Jacob woke up. \"The Lord is in this place... and I didn't even know it!\"\n"
              "So he took his hard pillow, stood it up, and called that place the house of God.\n"
              "The loneliest night of his life... and he was never alone.\n"
              "When did you find out that God was with you?"),
        beats=["He used", "Jacob had", "The sun", "And then", "A stairway", "And God", "Not,", "Jacob woke", "So he took", "The loneliest", "When did"],
        marks={"rock": "a rock", "pillow": "a pillow", "open": "he saw heaven", "tricked": "tricked", "running": "running", "bed": "No bed", "friends": "No friends", "nobody": "Nobody", "sun": "sun went", "lay": "lay down", "dirt": "in the dirt", "dreamed": "he dreamed",
               "stairway": "stairway", "bottom": "bottom", "top": "the top", "heaven": "way to heaven", "angels": "angels", "up": "going up", "down": "coming down", "with": "I am with", "watch": "watch over", "bring": "bring you", "home": "back home", "mess": "Clean up", "just": "Just", "with2": "I am with",
               "woke": "woke", "lord": "The Lord", "didnt": "didn't", "took": "took his", "stood": "stood it", "called": "called that", "house": "house of God", "lonely": "loneliest", "never": "never alone", "find": "find out"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:stairway"),
    endcard_at="b10-0.1",
    push=False, hands=False,
    mood=[("0", "dusk", 0.04), ("m:open-0.45", "night", 0.04), ("b1-0.10", "story", 0.04), ("m:bed-0.40", "dusk", 0.04), ("m:lay-0.40", "night", 0.9), ("b7-0.10", "firstlight", 0.04), ("b9-0.10", "night", 0.04), ("b10-0.10", "story", 0.04)],
    labels=[("m:pillow-0.30", "m:pillow+0.45", "BONK"), ("m:just+0.0", "m:with2-0.10", "...")],
    clip_ok=[(n, "*") for n in ("rock", "stairs", "gate", "warm", "shine", "flask", "oil", "z", "stick", "bag")] + [("bed", "jacob"), ("f1", "f2")],
    set=dict(road=False, desert=False, hills=9, stones=16, trees=[(-3.6, 2.6, 0.8), (3.7, 2.9, 0.75)], sun=None, clouds=[(1.7, 4.4, 5.6, 0.7), (-2.3, 4.4, 5.9, 0.7)], clear=[(-2.6, 2.6, -2.4, 3.2)]),
    cast=dict(
        jacob=dict(preset="man4", robe=(0.22, 0.44, 0.44), hair=(0.20, 0.12, 0.07), skin=(0.64, 0.44, 0.30), beard=True, brows=True, sash=(0.84, 0.62, 0.30)),
        esau=dict(preset="man4", robe=(0.52, 0.30, 0.17), hair=(0.62, 0.22, 0.08), skin=(0.66, 0.42, 0.29), beard=True, brows=True, sash=(0.28, 0.18, 0.11), s=0.0),
        f1=dict(preset="man2", s=0.0), f2=dict(preset="man1", robe=(0.60, 0.34, 0.30), s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        house=dict(kind="wedhouse", x=-0.30, y=1.05, vis=0.0, args=dict(w=2.4, d=1.35, h=1.62, garland=False)),
        stars=dict(kind="stars", x=0.0, y=4.6, vis=0.0, args=dict(count=60, x=3.4, z0=1.6, z1=6.6)),
        stairs=dict(kind="stairway", x=0.0, y=0.30, z=0.0, vis=0.0), gate=dict(kind="heavengate", x=0.0, y=4.30, z=5.42, vis=0.0),
        warm=dict(kind="glow", x=0.0, y=0.15, z=0.75, vis=0.0, args=dict(power=16.0, r=0.8, count=46, size=0.5)),
        rock=dict(kind="pillowrock", x=RX, y=RY, vis=0.0), bed=dict(kind="lowbed", vis=0.0), bag=dict(kind="sack", vis=0.0, s=0.6), stick=dict(kind="staff", vis=0.0, args=dict(top=0.62, bottom=-0.62)),
        shine=dict(kind="glow", x=0.0, y=-1.6, z=1.9, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.5)),
        flask=dict(kind="flask", vis=0.0), oil=dict(kind="pour", vis=0.0, args=dict(mat="gold")), z=dict(kind="zzz", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the hook: a rock for a pillow, and heaven open
        *place("0", "wild", "jacob", things=("rock",)), *thing("0", "rock", RX + 0.02, RY), *who("0", "jacob", 0.30, RY, -PI2 + 0.55, kneel=0.85, arms=(-0.75, 0.0), head=(0.28, 0, 0)), ("m:rock-0.10", "jacob", dict(armR=(-1.20, 0.0), armL=(-1.20, 0.0)), 0.16), ("m:rock+0.12", "jacob", dict(arms=(-0.70, 0.05)), 0.12), ("m:rock+0.28", "jacob", dict(arms=(-1.10, 0.05), head=(0.10, 0, 0.3)), 0.2),
        *asleep("m:pillow-0.62", 0.0), ("m:pillow-0.62", "jacob", dict(lie=0.62), 0.04), ("m:pillow-0.55", "jacob", dict(lie=1.0), 0.34), ("m:pillow-0.20", "jacob", dict(lie=0.95), 0.10), ("m:pillow-0.08", "jacob", dict(lie=1.0), 0.10), ("m:pillow+0.05", "jacob", dict(sad=0.7, arms=(-0.35, 0.35)), 0.2),
        *place("m:open-0.45", "dream", "jacob", things=("shine",)), *who("m:open-0.45", "jacob", 0.0, -0.75, PI - 0.25, arms=(-0.35, 0.28)), *thing("m:open-0.45", "shine", 0.0, -0.05, 0.0, 1.0, 1.5), ("m:open-0.20", "jacob", dict(head=(-0.35, 0, 0), arms=(-0.8, 0.7), lean=0.08), 0.7),
        # he had tricked his own brother
        *place("b1-0.10", "home", "jacob", "esau"), *who("b1-0.10", "esau", -0.42, 0.10, 0.45, s=0.98, arms=(-2.35, 0.50), sad=0.0, head=(0.05, 0, 0.1)), *who("b1-0.10", "jacob", 0.42, -0.62, PI2 - 0.55, armL=(-1.0, 0.0), armR=(-0.9, -0.1), lean=-0.16, head=(0, 0, -0.75)), *held("b1-0.10", "bag", "jacob.robe", 0.0, 0.30, 0.58, 0.55),
        *[(f"b1+{0.10 + 0.20 * i:.2f}", "esau", dict(armL=(-2.5, 0.5) if i % 2 else (-1.9, 0.6), armR=(-1.9, 0.6) if i % 2 else (-2.5, 0.5), z=0.05 if i % 2 == 0 else 0.0), 0.18) for i in range(9)], ("m:tricked-0.1", "jacob", dict(x=0.86), 1.3),
        *place("m:running-0.55", "wild", "jacob"), *who("m:running-0.55", "jacob", -1.02, -0.5, PI2 - 0.18, arms=(-0.9, 0.2), lean=-0.20, sad=0.5), *held("m:running-0.55", "bag", "jacob.robe", 0.0, 0.30, 0.58, 0.55), *run("m:running-0.50", "jacob", -1.02, -0.4, 1.10, -0.6, 2.3, 0.08, 0.15), ("m:running+0.35", "jacob", dict(head=(0, 0, -0.9)), 0.3), ("m:running+0.95", "jacob", dict(head=(0, 0, 0.1)), 0.3),
        # no bed, no friends, nobody
        *place("m:bed-0.40", "wild", "jacob", "f1", "f2", things=("bed",)), *who("m:bed-0.40", "jacob", 0.0, -0.62, 0.0, sad=0.5, arms=(0.1, 0.12)), *who("m:bed-0.40", "f1", 0.72, 0.02, -0.25, arms=(-0.5, 0.4), joy=1.0), *who("m:bed-0.40", "f2", 1.30, 0.30, -0.35, armL=(-0.6, 0.2), joy=1.0), *thing("m:bed-0.40", "bed", -0.88, 0.05, 0.25, 0.85),
        ("m:bed+0.10", "bed", dict(s=0.02), 0.16), ("m:bed+0.0", "jacob", dict(head=(0.05, 0, -0.6)), 0.2), ("m:friends-0.05", "jacob", dict(head=(0.05, 0, 0.6)), 0.2), ("m:friends+0.10", "f1", dict(s=0.02), 0.16), ("m:friends+0.22", "f2", dict(s=0.02), 0.16), ("m:friends+0.38", "f1", dict(s=0.0), 0.04), ("m:friends+0.38", "f2", dict(s=0.0), 0.04),
        ("m:nobody-0.05", "jacob", dict(head=(0.25, 0, 0), sad=1.0, lean=-0.10), 0.35),
        # the sun went down
        *place("b2-0.10", "wild", "jacob", things=("rock",)), *thing("b2-0.10", "rock", RX + 0.02, RY), *who("b2-0.10", "jacob", 0.55, RY, -0.5, sad=0.4, arms=(-0.1, 0.15), head=(-0.10, 0, 0.35)), ("m:sun+0.2", "jacob", dict(armL=(-2.4, -0.30), head=(-0.15, 0.1, 0.2), eyes=1.0), 0.35), ("m:sun+0.85", "jacob", dict(armL=(-0.2, 0.15), head=(0.2, 0, -0.5), eyes=0.0), 0.3),
        *place("m:lay-0.40", "night", "jacob", things=("rock",)), *asleep("m:lay-0.40", 0.0, sad=0.4), ("m:lay-0.40", "jacob", dict(lie=0.70), 0.04), ("m:lay-0.36", "jacob", dict(lie=1.0), 0.45), ("m:lay+0.35", "jacob", dict(head=(0, 0, 0.45)), 0.25), ("m:lay+0.75", "jacob", dict(head=(0, 0, -0.35)), 0.25), ("m:dirt-0.10", "jacob", dict(head=(0.0, 0, 0.0), arms=(-0.15, -0.12)), 0.35), ("m:dirt+0.25", "jacob", dict(eyes=1.0), 0.2),
        # and then he dreamed
        *place("b3-0.10", "night", "jacob", things=("rock", "z", "shine")), *asleep("b3-0.10", 1.0, arms=(-0.15, -0.12)), *thing("b3-0.10", "z", RX + 0.06, RY + 0.05, 0.0, 0.8, 0.52), *thing("b3-0.10", "shine", -0.2, 0.9, 0.0, 1.0, 1.5, lit=0.0), ("m:dreamed-0.10", "shine", dict(lit=1.0), 0.8), ("m:dreamed-0.05", "z", dict(s=0.02), 0.25), ("m:dreamed+0.10", "jacob", dict(head=(0, 0, 0.22), sad=0.0, joy=0.4), 0.5),
        # a stairway
        *place("b4-0.10", "dream", "jacob", things=("rock",)), *asleep("b4-0.10", 1.0, joy=0.4, arms=(-0.15, -0.12)),
        *place("m:bottom-0.20", "dream", "jacob"), *who("m:bottom-0.20", "jacob", 0.0, -1.30, PI, arms=(-0.4, 0.3)), ("m:bottom+0.1", "jacob", dict(head=(-0.18, 0, 0.0)), 0.4), ("m:top-0.2", "jacob", dict(head=(-0.48, 0, 0), lean=0.12, arms=(-0.9, 0.75)), 0.9),
        *place("m:angels-0.35", "dream", "jacob"), *who("m:angels-0.35", "jacob", 0.98, -0.02, -PI2 - 0.55, arms=(-0.6, 0.4), joy=0.7, head=(-0.30, 0, 0.1)), ("m:up+0.0", "jacob", dict(head=(-0.52, 0, 0)), 0.6), ("m:down+0.0", "jacob", dict(head=(-0.10, 0, 0.1)), 0.6),
        # God spoke to him
        *place("b5-0.10", "dream", "jacob"), *who("b5-0.10", "jacob", 0.0, -1.30, PI, arms=(-0.5, 0.5), head=(-0.45, 0, 0), lean=0.10), ("m:with-0.5", "jacob", dict(kneel=0.9, arms=(-1.0, 0.45)), 0.9),
        *place("m:watch-0.45", "dream", "jacob", things=("shine",)), *who("m:watch-0.45", "jacob", 0.0, -1.05, 0.25, kneel=0.9, joy=0.6, arms="pray", head=(-0.25, 0, 0.18)), *thing("m:watch-0.45", "shine", 0.5, -1.9, 0.0, 1.0, 1.9),
        *place("m:bring-0.45", "dream", "jacob"), *who("m:bring-0.45", "jacob", 0.0, -1.30, PI - 0.15, joy=1.0, arms=(-0.9, 0.8), head=(-0.42, 0, 0)), ("m:home-0.1", "jacob", dict(arms=(-1.6, 0.9)), 0.4),
        # not "clean up your mess first"
        *place("b6-0.10", "dream", "jacob", things=("shine",)), *who("b6-0.10", "jacob", 0.0, -0.95, 0.0, sad=0.9, arms=(-0.35, 0.05), head=(0.18, 0, 0.35)), *thing("b6-0.10", "shine", 0.4, -1.9, 0.0, 1.0, 1.9, lit=0.25), *shake("m:mess+0.15", "jacob", 6, 0.22, 0.15), ("m:just-0.15", "jacob", dict(head=(0.05, 0, 0), sad=0.5), 0.3), ("m:with2-0.15", "shine", dict(lit=1.2), 0.6), ("m:with2-0.05", "jacob", dict(sad=0.0, joy=1.0, head=(-0.22, 0, 0), arms=(-1.35, -0.32)), 0.5),
        # he woke up
        *place("b7-0.10", "dawn", "jacob", things=("rock",)), *asleep("b7-0.10", 1.0), ("m:woke-0.05", "jacob", dict(eyes=0.0, lie=0.0, kneel=0.9, z=0.0, x=RX + 0.72, face=0.35, arms=(-0.7, 0.7)), 0.26), *hop("m:woke+0.25", "jacob", 1, 0.08, 0.12), ("m:woke+0.45", "jacob", dict(head=(0, 0, 0.7)), 0.16), ("m:woke+0.70", "jacob", dict(head=(0, 0, -0.7)), 0.2),
        *place("m:lord-0.30", "dawn", "jacob", things=("rock",)), *thing("m:lord-0.30", "rock", -0.72, -0.25), *who("m:lord-0.30", "jacob", 0.0, -0.50, 0.15, joy=0.6, arms=(-0.6, 0.6)), ("m:lord+0.15", "jacob", dict(armR=(-1.4, 0.6), head=(0, 0, 0.5)), 0.3), ("m:lord+0.75", "jacob", dict(armL=(-1.4, 0.6), head=(0, 0, -0.5)), 0.3), ("m:didnt-0.15", "jacob", dict(arms=(-2.45, -0.28), head=(0.02, 0, 0), joy=1.0), 0.3), *shake("m:didnt+0.2", "jacob", 6, 0.20, 0.13),
        # the hard pillow stands up
        *place("b8-0.10", "dawn", "jacob", things=("rock",)), *thing("b8-0.10", "rock", 0.34, -0.62, 1.25, 1.35), *who("b8-0.10", "jacob", -0.30, -0.45, PI2 - 0.55, kneel=0.8, arms=(-0.75, 0.0), head=(0.25, 0, 0)), ("m:took+0.0", "jacob", dict(arms=(-1.0, -0.05)), 0.3), ("m:stood-0.30", "rock", dict(ry=-PI2, x=0.26, z=0.31), 0.45), ("m:stood-0.30", "jacob", dict(kneel=0.35, arms=(-1.15, 0.05)), 0.45), ("m:stood+0.25", "jacob", dict(kneel=0.0, arms=(-0.5, 0.3), joy=1.0), 0.35),
        *place("m:called-0.25", "dawn", "jacob", things=("rock", "flask", "oil")), *thing("m:called-0.25", "rock", 0.26, -0.62, 1.25, 1.35, 0.31, ry=-PI2), *who("m:called-0.25", "jacob", -0.42, -0.35, PI2 - 0.50, joy=0.8, armL=(-1.35, 0.0), armR=(-0.4, 0.1), head=(0.12, 0, 0)), *held("m:called-0.25", "flask", "jacob.L", 0.0, -0.02, 0.02, 1.0, ry=1.2), *thing("m:called-0.25", "oil", 0.22, -0.60, 0.0, 0.02, 0.92),
        *place("m:house-0.35", "dawn", "jacob", things=("rock",)), *thing("m:house-0.35", "rock", 0.52, -0.50, 1.25, 1.35, 0.31, ry=-PI2), *who("m:house-0.35", "jacob", -0.28, -0.40, 0.20, joy=1.0, arms=(-1.0, 0.6)), ("m:house+0.0", "jacob", dict(arms=(-2.5, 0.55), head=(-0.18, 0, 0)), 0.35), *hop("m:house+0.35", "jacob", 3, 0.08, 0.16),
        # the loneliest night
        *place("b9-0.10", "night", "jacob", "pip", things=("rock", "shine")), *asleep("b9-0.10", 1.0, joy=0.3, arms=(-0.15, -0.12)), *pip("b9-0.10", 1.65, -1.05, -PI2), *thing("b9-0.10", "shine", 0.0, 0.8, 0.0, 1.0, 1.9, lit=0.15), ("b9+0.3", "pip", dict(x=0.42, y=-1.05), 1.8), ("m:never-0.3", "shine", dict(lit=1.0), 1.0), ("m:never+0.0", "pip", dict(look=-0.4), 0.4),
        # when did you find out?
        *place("b10-0.10", "dawn", "jacob", "pip", things=("rock",)), *thing("b10-0.10", "rock", 0.62, 0.05, 1.25, 1.35, 0.31, ry=-PI2), *who("b10-0.10", "jacob", -0.20, -0.30, 0.0, joy=1.0, arms=(-0.45, 0.45)), *pip("b10-0.10", 1.35, -0.72, -PI2 + 0.4), ("b10+0.3", "pip", dict(x=0.42, y=-0.78), 1.1), ("m:find+0.0", "jacob", dict(armL=(-1.3, 0.35), head=(0, 0.10, 0)), 0.5), ("m:find+0.9", "pip", dict(face=-0.35, look=0.3), 0.4), ("m:find+1.0", "jacob", dict(armL=(-0.5, 0.35), head=(0, 0, 0)), 0.4),
    ],
    shots=[
        ("m:pillow-0.62", (-0.10, -0.5, 0.42), -90, 9, 3.3, 47, 0.06),
        ("m:open-0.45", (-0.12, -0.5, 0.30), -90, 13, 3.1, 47, 0.06),
        ("b1-0.10", (0.0, 0.2, 1.05), -90, 2, 4.3, 42, 0.10),
        ("m:running-0.55", (0.12, 0.0, 0.76), -90, 5, 4.7, 45, 0.08),
        ("m:bed-0.40", (0.0, -0.4, 0.66), -90, 5, 5.2, 45, 0.05),
        ("m:nobody-0.10", (0.10, 0.0, 0.70), -90, 6, 5.0, 45, 0.04),
        ("b2-0.10", (0.0, 0.0, 1.10), -90, 4, 6.4, 45, -0.06),
        ("m:lay-0.40", (0.20, -0.4, 0.62), -90, 5, 4.3, 46, 0.06),
        ("b3-0.10", (0.05, -0.5, 0.42), -90, 12, 4.0, 46, 0.10),
        ("b4-0.10", (RX + 0.14, -0.5, 0.36), -90, 16, 2.4, 48, 0.16),
        ("m:bottom-0.20", [("b4-0.10", (0.0, 0.2, 0.95)), ("m:stairway+0.1", (0.0, 0.2, 1.05)), ("m:stairway+1.4", (0.0, 1.0, 2.10))], -90, 5, 6.2, 36, 0.02),
        ("m:top-0.85", (0.0, 0.2, 1.25), -90, 3, 6.0, 34, 0.06),
        ("m:angels-0.35", [("m:top-0.85", (0.0, 1.4, 2.45)), ("m:heaven+0.1", (0.0, 2.2, 3.40))], -90, -17, 6.0, 32, 0.02),
        ("m:up-0.25", (0.20, 0.6, 1.25), -90, 2, 4.1, 42, 0.08),
        ("m:down-0.25", (0.0, 2.6, 3.10), -90, -24, 5.0, 42, 0.08),
        ("b5-0.10", (0.10, 0.6, 1.30), -84, 8, 3.5, 46, 0.06),
        ("m:watch-0.45", [("b5-0.10", (0.0, 2.6, 4.40)), ("m:with+0.2", (0.0, 1.4, 2.70))], -90, -17, 6.6, 31, 0.05),
        ("m:bring-0.45", (0.0, -0.9, 0.78), -90, 3, 2.7, 47, 0.10),
        ("b6-0.10", (0.0, 1.2, 2.65), -90, -17, 6.4, 31, 0.08),
        ("b7-0.10", (0.0, -0.8, 0.98), -90, 3, 2.7, 47, 0.14),
        ("m:lord-0.30", (-0.05, -0.5, 0.50), -90, 8, 3.8, 46, 0.06),
        ("b8-0.10", (-0.05, -0.4, 0.78), -90, 4, 3.8, 46, 0.08),
        ("m:called-0.25", (0.0, -0.5, 0.56), -90, 7, 3.6, 47, 0.08),
        ("m:house-0.35", (-0.05, -0.5, 0.66), -90, 6, 3.4, 47, 0.08),
        ("b9-0.10", (0.10, -0.4, 0.78), -90, 3, 4.4, 45, 0.08),
        ("b10-0.10", (0.10, -0.3, 0.50), -90, 11, 4.5, 46, 0.14),
        (None, (0.10, -0.2, 0.62), -90, 7, 5.0, 45, 0.10),
    ],
    sfx=[("m:rock-0.02", "clonk.wav", 0.10), ("m:pillow-0.24", "clonk_big.wav", 0.18), ("m:open-0.45", "sparkle.wav", 0.12), ("b1+0.1", "stomp.wav", 0.08), ("b1+0.5", "stomp.wav", 0.08), ("b1+0.9", "stomp.wav", 0.08), ("m:running-0.45", "crowd_walk.wav", 0.05), ("m:bed+0.08", "puff.wav", 0.10), ("m:friends+0.08", "puff.wav", 0.10),
         ("m:lay-0.02", "clonk.wav", 0.10), ("m:dreamed-0.05", "sparkle.wav", 0.08), ("m:stairway-0.10", "power-up.wav", 0.05), ("m:top-0.85", "sparkle.wav", 0.14), ("m:with2-0.10", "sparkle.wav", 0.08), ("m:woke-0.05", "boing.wav", 0.07), ("m:stood+0.12", "clonk_big.wav", 0.14), ("m:never-0.2", "sparkle.wav", 0.08)],
    each=dream,
)

if __name__ == "__main__":
    stage.main(EP)

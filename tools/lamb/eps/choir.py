"""Little Lamb Stories EP94: the choir goes first (2 Chronicles 20:1-24). Family-friendly: the battle is a comic cloud of dust."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(field=(), city=("wall",), hallS=("hall", "throneP"), out=())
WHO = ("king", "s1", "s2", "s3", "s4", "kid", "mom", "pip")
THINGS = ("crownK", "guests", "choirB", "legU", "legA", "legB", "legC", "sA", "sB", "sC", "n1", "n2", "n3", "n4", "harpP", "rays", "hm1", "hm2", "hm3", "sp1", "sp2", "sp3", "sh1", "gleam")
place = places(SETS, WHO, THINGS)
NOTES = ("n1", "n2", "n3", "n4")


def machinery(st, t):
    P, M = st.P, st.P.stage_matrix()
    c = st.state["crownK"]
    if c["vis"] > 0.5 and st.state["king"]["s"] > 0.1:
        st.A["crownK"]["root"].matrix_world = st.A["king"]["head"].matrix_world @ M.Translation((0, 0.01, 0.235))
    for n in ("guests", "choirB"):
        if st.state[n]["vis"] > 0.5:
            P.guests_pose(st.A[n]["root"], t, st.state[n]["look"])
    for n in ("legU", "legA", "legB", "legC"):
        c = st.state[n]
        if c["vis"] > 0.5:
            P.legion_pose(st.A[n]["root"], t, c["look"], c["wave"])
    for n in ("sA", "sB", "sC"):
        if st.state[n]["vis"] > 0.5:
            P.scuffle_pose(st.A[n]["root"], t + 1.7 * ord(n[1]))
    for i, n in enumerate(NOTES):                       # notes rise out of the song, one after the other
        c = st.state[n]
        if c["vis"] > 0.5:
            r, u = st.A[n]["root"], ((t * 0.55 + 0.25 * i) % 1.0)
            r.location = (c["x"] + 0.10 * math.sin(5.0 * t + 2.0 * i), c["y"], c["z"] + 0.75 * u)
            r.scale = (max(1e-3, 1.25 * math.sin(math.pi * u) ** 0.6),) * 3
            r.rotation_euler = (0, 0.25 * math.sin(4.0 * t + i), 0)


def notes(t, y=-0.55, z=1.15, xs=(-0.62, -0.22, 0.25, 0.66)):
    return [(t, n, dict(vis=1.0, x=x, y=y, z=z, s=1.0), 0.04) for n, x in zip(NOTES, xs)]


def king(t, x, y, face, **ch):
    return who(t, "king", x, y, face, **ch) + thing(t, "crownK", 0.0, 0.0)


SING = (("s1", -0.73, 0.12), ("s2", -0.02, 0.0), ("s3", 0.71, 0.12))


def singers(t, y=-0.10, **ch):
    return [k for n, x, d in SING for k in who(t, n, x, y + d, -0.12 * x, s=0.88, **{**dict(joy=1.0, arms=(-1.35, 0.45), head=(-0.12, 0, 0)), **ch})] + who(t, "kid", 0.30, y - 0.42, 0.0, s=0.72, joy=1.0, arms=(-1.6, 0.5), head=(-0.12, 0, 0))


def sway(t, n, dt=0.42, a=0.07):
    """Singing together: everybody leans left, then right."""
    return [(f"{t}+{dt * i:.2f}", w, dict(ry=a if i % 2 else -a), dt * 0.95) for i in range(n) for w in ("s1", "s2", "s3", "kid")]


EP = dict(
    slug="choir", title="THEY SENT THE CHOIR FIRST", ref="2 Chronicles 20",
    verse=["\u201cBe not afraid\u2026 for the battle", "is not yours, but God\u2019s.\u201d"],
    verse_ref="2 CHRONICLES 20:15 (KJV)",
    vo=dict(
        text=("The army was marching into battle. And the choir went first.\n"
              "Three armies were coming for King Jehoshaphat. Three! And he was scared.\n"
              "So he called everybody together. The moms, the dads, the kids. And he prayed. \"God, we don't know what to do. But we're looking at you.\"\n"
              "And God said, \"Don't be afraid. This battle isn't yours. It's mine.\"\n"
              "So the next morning, the king picked some singers. And he put them in front. In front of the soldiers!\n"
              "No swords. No shields. Just a song. \"Give thanks to the Lord! His love never ends!\"\n"
              "And when they started to sing, the three armies got all mixed up. And they started fighting... each other!\n"
              "And when the choir got there, it was over. They never had to fight at all.\n"
              "They just had to show up... and sing.\n"
              "So what do you sing, when you're scared?"),
        beats=["The army was marching", "Three armies were coming", "So he called everybody", "And God said, \"Don't", "So the next morning,", "No swords. No shields.", "And when they started", "And when the choir", "They just had to", "So what do you"],
        marks={"first": "And the choir went", "three": "Three armies", "three2": "Three! And", "scared": "And he was scared", "called": "So he called", "moms": "The moms", "prayed": "And he prayed", "dont": "God, we don't", "look": "But we're", "afraid": "Don't be", "battle": "This battle", "mine": "It's mine", "next": "So the next", "front": "And he put", "front2": "In front of the", "sword": "No swords", "shield": "No shields", "song": "Just a song", "give": "Give thanks", "never": "His love", "start": "And when they started", "mixed": "the three armies got", "fight": "And they started", "each": "each other", "over": "And when the choir", "had": "They never", "show": "They just", "sing": "and sing", "what": "So what do"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:give"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:three-0.12", "dusk", 0.04), ("m:called-0.12", "story", 0.04), ("m:prayed-0.12", "dusk", 0.04), ("m:next-0.12", "morning", 0.04), ("m:mixed-0.12", "dusk", 0.04), ("m:over-0.12", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:three+0.1", "m:three2-0.05", "3 ARMIES"), ("m:sword-0.05", "m:shield-0.05", "NO SWORDS"), ("m:shield-0.05", "m:song-0.05", "NO SHIELDS"), ("m:song-0.05", "m:give-0.15", "JUST A SONG")],
    clip_ok=[(n, "*") for n in THINGS + ("wall", "hall", "throneP")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.4, 1.0), (3.8, 3.5, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.5, 0.8), (1.7, 4.5, 5.0, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        king=dict(preset="king", robe=(0.16, 0.42, 0.44), brows=True, s=0.0), s1=dict(preset="man2", robe=(0.90, 0.84, 0.70), brows=True, s=0.0), s2=dict(preset="woman1", robe=(0.92, 0.80, 0.56), cloth=(0.96, 0.92, 0.84), brows=True, s=0.0), s3=dict(preset="man4", robe=(0.84, 0.76, 0.62), beard=True, brows=True, s=0.0), s4=dict(preset="elder", robe=(0.88, 0.80, 0.66), brows=True, s=0.0), kid=dict(preset="boy", robe=(0.94, 0.88, 0.74), brows=True, s=0.0), mom=dict(preset="woman2", robe=(0.66, 0.40, 0.44), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        wall=dict(kind="citygate", vis=0.0), hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throneP=dict(kind="throne", vis=0.0), crownK=dict(kind="crown", vis=0.0),
        guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 8), (1.32, 9)), s=0.84, gap=0.50)), choirB=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7)), s=0.80, gap=0.48)),
        legU=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 6), (0.46, 7), (0.92, 8)), cols=((0.16, 0.36, 0.40), (0.20, 0.40, 0.42), (0.15, 0.33, 0.36)), tag="U")),
        legA=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5), (0.92, 6)), s=0.66, gap=0.44, cols=((0.30, 0.34, 0.52), (0.34, 0.38, 0.54), (0.28, 0.32, 0.48)), tag="A")), legB=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5), (0.92, 6)), s=0.66, gap=0.44, cols=((0.52, 0.18, 0.16), (0.56, 0.22, 0.18), (0.48, 0.17, 0.16)), tag="B")), legC=dict(kind="legion", vis=0.0, args=dict(rows=((0.0, 4), (0.46, 5), (0.92, 6)), s=0.66, gap=0.44, cols=((0.62, 0.46, 0.18), (0.66, 0.50, 0.22), (0.58, 0.42, 0.17)), tag="C")),
        sA=dict(kind="scuffle", vis=0.0), sB=dict(kind="scuffle", vis=0.0), sC=dict(kind="scuffle", vis=0.0), n1=dict(kind="note", vis=0.0), n2=dict(kind="note", vis=0.0, args=dict(two=True)), n3=dict(kind="note", vis=0.0), n4=dict(kind="note", vis=0.0, args=dict(two=True)), harpP=dict(kind="harp", vis=0.0), rays=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.25, count=36, size=0.3)),
        hm1=dict(kind="helmet", vis=0.0), hm2=dict(kind="helmet", vis=0.0), hm3=dict(kind="helmet", vis=0.0), sp1=dict(kind="spear", vis=0.0), sp2=dict(kind="spear", vis=0.0), sp3=dict(kind="spear", vis=0.0), sh1=dict(kind="sword", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the choir goes first
        *place("0", "field", "s1", "s2", "s3", "kid", things=("legU",) + NOTES), *thing("0", "legU", 0.0, 0.95, look=1.0), *singers("0"), *sway("0", 11), *notes("0"),
        # three armies
        *place("m:three-0.12", "field", things=("legA", "legB", "legC")), *thing("m:three-0.12", "legA", -1.15, 0.65, 0.18, 1.0, look=1.0), *thing("m:three-0.12", "legB", 0.0, 1.35, 0.0, 1.0, look=1.0), *thing("m:three-0.12", "legC", 1.15, 0.65, -0.18, 1.0, look=1.0),
        *place("m:three2-0.12", "hallS", "king", things=("crownK",)), *thing("m:three2-0.12", "hall", 0.0, -0.10), ("m:three2-0.12", "throneP", dict(vis=0.0), 0.04), *king("m:three2-0.12", 0.0, -0.15, 0.0, sad=0.9, arms=(-1.75, -0.30)), *shake("m:three2+0.1", "king", 5, 0.16, 0.10), ("m:scared+0.1", "king", dict(head=(0.25, 0, 0), arms=(-1.35, -0.42)), 0.3), *[(f"m:scared+{0.4 + 0.10 * i:.2f}", "king", dict(rz=0.03 if i % 2 else -0.03), 0.09) for i in range(8)],
        # everybody together
        *place("m:called-0.12", "field", "king", "mom", "kid", "s1", things=("crownK", "guests")), *thing("m:called-0.12", "guests", 0.0, 0.85), *king("m:called-0.12", 0.0, 0.0, 0.0, arms=(-1.3, 0.85)), *who("m:called-0.12", "mom", -1.35, -0.05, PI2 - 0.6, s=0.86), *who("m:called-0.12", "kid", -1.85, -0.35, PI2 - 0.6, s=0.70), *who("m:called-0.12", "s1", 1.45, -0.05, -PI2 + 0.6, s=0.92), *run("m:moms-0.2", "mom", -1.35, -0.05, -0.72, -0.05, 0.9, 0.03, 0.22), *run("m:moms+0.0", "kid", -1.85, -0.35, -0.62, -0.50, 1.6, 0.06, 0.14), *run("m:moms+0.3", "s1", 1.45, -0.05, 0.72, -0.05, 0.9, 0.03, 0.22),
        *place("m:prayed-0.12", "field", "king", things=("crownK", "guests")), *thing("m:prayed-0.12", "guests", 0.0, 1.05), *king("m:prayed-0.12", 0.0, -0.05, 0.10, kneel=0.75, arms=(-1.75, -0.32), eyes=1.0, head=(0.15, 0, 0)), ("m:dont-0.1", "king", dict(eyes=0.0, sad=0.8, arms=(-1.2, 0.6), head=(-0.10, 0, 0)), 0.35), ("m:look-0.15", "king", dict(arms=(-2.1, 0.40), head=(-0.34, 0, 0), sad=0.0), 0.5),
        # it's mine
        *place("b3-0.10", "field", "king", things=("crownK", "rays", "guests")), *thing("b3-0.10", "guests", 0.0, 1.05), *king("b3-0.10", 0.18, -0.05, -0.35, kneel=0.75, arms=(-1.5, 0.2), head=(-0.30, 0, 0)), *thing("b3-0.10", "rays", -0.55, -0.35, 0.0, 1.0, 1.70, lit=0.0), ("m:afraid-0.4", "rays", dict(lit=0.8), 0.6), ("m:mine-0.1", "rays", dict(lit=1.25), 0.25), ("m:mine+0.2", "king", dict(joy=1.0, arms=(-1.75, -0.32)), 0.35),
        # some singers, in front
        *place("m:next-0.12", "field", "king", "s1", "s2", "s3", things=("crownK",)), *king("m:next-0.12", -0.55, -0.15, PI2 - 0.45, armL=(-1.4, 0.25), joy=0.6), *who("m:next-0.12", "s1", 0.24, 0.10, -0.55, s=0.88), *who("m:next-0.12", "s2", 0.62, 0.55, -0.45, s=0.86), *who("m:next-0.12", "s3", 0.98, 0.15, -0.60, s=0.90), ("m:next+1.6", "s1", dict(joy=1.0, armR=(-2.2, 0.4)), 0.25), ("m:next+2.0", "king", dict(armL=(-1.7, 0.10)), 0.2), ("m:next+2.2", "s3", dict(joy=1.0, armR=(-2.2, 0.4)), 0.25),
        *place("m:front-0.12", "field", "s1", "s2", "s3", "kid", things=("legU",)), *thing("m:front-0.12", "legU", 0.0, 0.95, look=0.0), *singers("m:front-0.12", y=-0.10, arms=(-0.3, 0.2), head=(0, 0, 0)), *[("m:front-0.12", n, dict(s=0.0), 0.04) for n in ("s1", "s2", "s3", "kid")], *[(f"m:front+{0.10 + 0.32 * i:.2f}", n, dict(s=s), 0.16) for i, (n, s) in enumerate((("s1", 0.88), ("s2", 0.88), ("s3", 0.88), ("kid", 0.72)))], ("m:front2+0.2", "s2", dict(head=(0, 0, 0.9)), 0.3), ("m:front2+1.0", "s2", dict(head=(0, 0, 0)), 0.3),
        # no swords, no shields, just a song
        *place("m:sword-0.12", "field", "s3", "s2"), *who("m:sword-0.12", "s3", -0.34, 0.0, 0.10, s=0.92, armL=(-1.25, 0.70), armR=(-1.30, 0.0)), *who("m:sword-0.12", "s2", 0.36, 0.0, -0.10, s=0.88, arms=(-0.3, 0.05)), *shake("m:sword+0.0", "s3", 4, 0.2, 0.16), ("m:shield-0.1", "s2", dict(armR=(-1.25, 0.70), armL=(-1.30, 0.0)), 0.25), *shake("m:shield+0.1", "s2", 4, 0.2, 0.16), ("m:song-0.1", "s3", dict(joy=1.0, arms=(-0.9, -0.2)), 0.25), ("m:song-0.1", "s2", dict(joy=1.0, arms=(-1.0, -0.30)), 0.25),
        *place("m:give-0.12", "field", "s1", "s2", "s3", "kid", things=("choirB", "harpP", "gleam") + NOTES), *thing("m:give-0.12", "choirB", 0.0, 0.75, look=1.0), *singers("m:give-0.12"), *held("m:give-0.12", "harpP", "s1.robe", 0.02, -0.36, 0.72, 0.85), ("m:give-0.12", "s1", dict(arms=(-1.2, -0.10)), 0.04), *sway("m:give", 12), *notes("m:give-0.12"), *thing("m:give-0.12", "gleam", 0.0, 0.2, 0.0, 1.3, 1.3, lit=0.4),
        # the armies got all mixed up
        *place("m:start-0.12", "field", "s1", "s2", "s3", "kid", things=("choirB",) + NOTES), *thing("m:start-0.12", "choirB", 0.0, 0.75, look=1.0), *singers("m:start-0.12"), *sway("m:start", 6), *notes("m:start-0.12"),
        *place("m:mixed-0.12", "field", things=("legA", "legB", "legC")), *thing("m:mixed-0.12", "legA", -1.15, 0.65, 0.18, 1.0, look=1.0, wave=0.0), *thing("m:mixed-0.12", "legB", 0.0, 1.35, 0.0, 1.0, look=1.0, wave=0.0), *thing("m:mixed-0.12", "legC", 1.15, 0.65, -0.18, 1.0, look=1.0, wave=0.0), ("m:mixed+0.6", "legA", dict(wave=1.0, rz=0.9), 1.0), ("m:mixed+0.8", "legC", dict(wave=1.0, rz=-0.9), 1.0), ("m:mixed+0.7", "legB", dict(wave=0.6), 0.9),
        *place("m:fight-0.12", "field", things=("sA", "sB", "sC")), *thing("m:fight-0.12", "sA", 0.0, 0.0, 0.0, 0.95), *thing("m:fight-0.12", "sB", -1.05, 0.95, 0.0, 0.85), *thing("m:fight-0.12", "sC", 1.05, 0.95, 0.0, 0.85),
        # it was over
        *place("m:over-0.12", "field", "s1", "s2", "s3", "kid", things=("hm1", "hm2", "hm3", "sp1", "sp2", "sp3")), *singers("m:over-0.12", y=0.35, joy=0.0, arms=(-0.9, 0.55), head=(0.05, 0, 0)), *thing("m:over-0.12", "hm1", -0.55, -0.55, 0.4, 1.0, 0.06), *thing("m:over-0.12", "hm2", 0.72, -0.35, -0.5, 1.0, 0.06), ("m:over-0.12", "hm3", dict(vis=1.0, x=-0.95, y=0.15, z=0.12, s=1.0, ry=1.1), 0.04), ("m:over-0.12", "sp1", dict(vis=1.0, x=-0.15, y=-0.88, z=0.04, s=0.75, ry=1.52, rz=0.08), 0.04), ("m:over-0.12", "sp2", dict(vis=1.0, x=1.02, y=0.55, z=0.62, s=0.75, ry=0.28), 0.04), ("m:over-0.12", "sp3", dict(vis=1.0, x=-1.12, y=0.75, z=0.60, s=0.75, ry=-0.32), 0.04), ("m:over+0.6", "s2", dict(head=(0.05, 0, 0.6)), 0.4), ("m:over+0.8", "s1", dict(head=(0.05, 0, -0.5)), 0.4), ("m:over+1.4", "s2", dict(head=(0.05, 0, -0.5)), 0.4),
        ("m:had-0.1", "s1", dict(joy=1.0, arms=(-2.4, 0.5)), 0.25), ("m:had+0.05", "s2", dict(joy=1.0, arms=(-2.4, 0.5)), 0.25), ("m:had+0.15", "s3", dict(joy=1.0, arms=(-2.4, 0.5)), 0.25), ("m:had+0.0", "kid", dict(joy=1.0, arms=(-2.4, 0.5)), 0.2), *[k for i, n in enumerate(("s1", "s2", "s3", "kid")) for k in hop(f"m:had+{0.1 * i:.1f}", n, 4, 0.08, 0.15)],
        # show up and sing
        *place("m:show-0.12", "field", "king", "s1", "s2", "s3", "kid", things=("crownK", "choirB", "harpP") + NOTES), *thing("m:show-0.12", "choirB", 0.0, 0.95, look=1.0), *singers("m:show-0.12", y=0.0), *sway("m:show", 8), *notes("m:show-0.12"), *held("m:show-0.12", "harpP", "s1.robe", 0.02, -0.36, 0.72, 0.85), ("m:show-0.12", "s1", dict(arms=(-1.2, -0.10)), 0.04), *king("m:show-0.12", -0.28, -0.55, 0.0, s=0.0), ("m:show-0.12", "crownK", dict(vis=0.0), 0.04),
        # what do you sing?
        *place("b9-0.10", "field", "pip", things=NOTES), *pip("b9-0.10", 0.0, -0.35, 0.10, s=0.72), *notes("b9-0.10", -0.30, 0.55, (-0.55, -0.32, 0.36, 0.60)), *[(f"b9+{0.4 * i:.1f}", "pip", dict(ry=0.07 if i % 2 else -0.07), 0.38) for i in range(8)],
    ],
    shots=[
        ("m:three-0.12", (0.0, 0.0, 0.90), -90, 5, 4.6, 45, 0.10),
        ("m:three2-0.12", (0.0, 0.8, 0.88), -90, 14, 6.2, 45, 0.10),
        ("m:called-0.12", (0.0, 0.0, 0.92), -90, 3, 3.2, 45, 0.06),
        ("m:prayed-0.12", (0.0, 0.0, 0.88), -90, 7, 4.6, 45, 0.05),
        ("b3-0.10", (0.0, 0.0, 0.80), -90, 3, 3.6, 45, 0.08),
        ("m:next-0.12", (0.0, 0.0, 0.94), -90, 3, 4.0, 45, 0.08),
        ("m:front-0.12", (0.16, 0.1, 0.88), -90, 5, 4.6, 45, 0.05),
        ("m:sword-0.12", (0.0, 0.0, 0.90), -90, 5, 4.6, 45, 0.05),
        ("m:give-0.12", (0.0, 0.0, 0.90), -90, 4, 3.4, 45, 0.04),
        ("m:start-0.12", (0.0, 0.0, 0.94), -90, 5, 4.5, 45, 0.12),
        ("m:mixed-0.12", (0.0, 0.0, 0.96), -90, 4, 3.6, 45, 0.05),
        ("m:fight-0.12", (0.0, 0.8, 0.88), -90, 14, 6.2, 45, 0.08),
        ("m:over-0.12", (0.0, 0.2, 0.84), -90, 8, 4.8, 45, 0.10),
        ("m:show-0.12", (0.0, 0.1, 0.82), -90, 8, 4.8, 45, 0.05),
        ("b9-0.10", (0.0, 0.0, 0.94), -90, 5, 4.5, 45, 0.10),
        (None, (0.0, 0.0, 0.62), -90, 8, 4.0, 45, 0.08),
    ],
    sfx=[("m:three-0.05", "crowd_walk.wav", 0.10), ("m:afraid-0.4", "sparkle.wav", 0.06), ("m:front+0.1", "boing.wav", 0.04), ("m:front+0.42", "boing.wav", 0.04), ("m:front+0.74", "boing.wav", 0.04), ("m:front+1.06", "boing.wav", 0.04), ("m:give-0.1", "ding.wav", 0.06), ("m:mixed-0.05", "crowd_walk.wav", 0.08), ("m:fight-0.1", "crowd_shout.wav", 0.07), ("m:fight+0.3", "clonk.wav", 0.07), ("m:fight+0.8", "clink.wav", 0.07), ("m:fight+1.3", "clonk.wav", 0.07), ("m:had+0.0", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)

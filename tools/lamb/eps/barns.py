"""Little Lamb Stories EP89: the man who built bigger barns (Luke 12:16-21). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(farm=("bn",), big=("bA", "bB", "bC"), crowdset=("guests",), room=("loft", "lamp", "bed"), out=())
WHO = ("rich", "jesus", "f1", "wid", "pip")
THINGS = ("heap", "heap2", "s1", "s2", "s3", "s4", "roomL", "pill", "blk", "gleam", "beamP", "tbl", "snk", "besomP", "mallet", "dst", "field", "rob", "gob", "loafP", "starsP")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["guests"]["vis"] > 0.5:
        st.P.guests_pose(st.A["guests"]["root"], t, st.state["guests"]["look"])


def bigbarns(t, u=1.0):
    """The new barns: u 0 nothing yet, 1 built."""
    return thing(t, "bA", 0.0, 1.55, 0.0, 1.75 * u + 0.001) + thing(t, "bB", -1.75, 1.95, 0.22, 1.45 * u + 0.001) + thing(t, "bC", 1.75, 1.95, -0.22, 1.45 * u + 0.001)


def room(t, k=0.6):
    return thing(t, "loft", 0.0, 0.62) + thing(t, "lamp", 1.24, 1.10, 0.0, 1.0, 0.95) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04)] + thing(t, "bed", 0.0, 0.05, 0.0, 1.0) + thing(t, "pill", -0.49, 0.05, 0.0, 1.0, 0.27)


EP = dict(
    slug="barns", title="HE BUILT BIGGER BARNS", ref="Luke 12",
    verse=["\u201c\u2026then whose shall those things be,", "which thou hast provided?\u201d"],
    verse_ref="LUKE 12:20 (KJV)",
    vo=dict(
        text=("He had so much food, that he didn't know where to put it.\n"
              "Jesus told this story. A rich man had a farm. And that year, everything grew. The barn was so full, it was coming out the door!\n"
              "Now listen to him. And count how many times he says, I.\n"
              "\"What will I do? I know! I'll tear down my barns. And I'll build bigger ones! And I'll keep all my food in there. And all my stuff!\"\n"
              "\"And then I'll say to myself, you've got enough for years and years. Sit down. Eat. Drink. Have fun!\"\n"
              "Did you count? He never once said, we.\n"
              "And that same night, God said to him, \"You fool. Tonight is your last night. So who gets all of it now?\"\n"
              "And there they stood. The biggest barns in town.\n"
              "So what do you have too much of? And who could use it?"),
        beats=["He had so much", "Jesus told this story.", "Now listen to him.", "\"What will I do?", "\"And then I'll say", "Did you count? He", "And that same night,", "And there they stood.", "So what do you"],
        marks={"put": "where to put", "rich": "A rich man", "grew": "everything grew", "full": "The barn was so", "door": "it was coming", "count": "And count", "i0": "What will I", "i1": "I know", "i2": "I'll tear", "i3": "And I'll build", "i4": "And I'll keep", "stuff": "And all my", "i5": "And then I'll", "sit": "Sit down", "eat": "Eat.", "drink": "Drink.", "fun": "Have fun", "did": "Did you", "never": "He never", "we": "we.", "night": "And that same", "fool": "You fool", "tonight": "Tonight is", "who": "So who gets", "stood": "And there they", "much": "So what do", "use": "And who could"},
        hold=3.6),
    music=dict(sad="m:night", resolve="m:much"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:night-0.12", "night", 0.04), ("m:stood-0.12", "dusk", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:i0-0.05", "m:i1-0.05", "I"), ("m:i1-0.05", "m:i2-0.05", "I  I"), ("m:i2-0.05", "m:i3-0.05", "I  I  I"), ("m:i3-0.05", "m:i4-0.05", "I  I  I  I"), ("m:i4-0.05", "m:i5-0.05", "I  I  I  I  I"), ("m:i5-0.05", "m:sit-0.10", "I  I  I  I  I  I"), ("m:we-0.10", "b6-0.15", "WE?")],
    clip_ok=[(n, "*") for n in THINGS + ("bn", "bA", "bB", "bC", "guests", "loft", "lamp", "bed")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.4, 1.0), (3.8, 3.5, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.3, 0.8), (1.7, 4.5, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.05), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.20), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.0), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        rich=dict(preset="rich", robe=(0.46, 0.22, 0.40), brows=True, s=0.0), jesus=dict(preset="jesus", s=0.0), f1=dict(preset="man2", robe=(0.44, 0.48, 0.34), brows=True, s=0.0), wid=dict(preset="woman1", robe=(0.50, 0.46, 0.44), cloth=(0.80, 0.74, 0.66), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        bn=dict(kind="barn", vis=0.0), bA=dict(kind="barn", vis=0.0), bB=dict(kind="barn", vis=0.0), bC=dict(kind="barn", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)),
        loft=dict(kind="loft", vis=0.0), lamp=dict(kind="torch", vis=0.0, args=dict(power=9.0)), bed=dict(kind="lowbed", vis=0.0), pill=dict(kind="pillow", vis=0.0), blk=dict(kind="blanket", vis=0.0, args=dict(L=0.72, w=0.32, h=0.37, col=(0.46, 0.22, 0.40))),
        heap=dict(kind="grainheap", vis=0.0), heap2=dict(kind="grainheap", vis=0.0), s1=dict(kind="sack", vis=0.0), s2=dict(kind="sack", vis=0.0), s3=dict(kind="sack", vis=0.0), s4=dict(kind="sack", vis=0.0), field=dict(kind="field", vis=0.0, args=dict(w=3.4, d=1.6, count=230)), tbl=dict(kind="plaintable", vis=0.0), snk=dict(kind="snack", vis=0.0), besomP=dict(kind="bunheap", vis=0.0), mallet=dict(kind="axe", vis=0.0), dst=dict(kind="rubble", vis=0.0), rob=dict(kind="chair", vis=0.0), gob=dict(kind="goblet", vis=0.0), loafP=dict(kind="loaf", vis=0.0), starsP=dict(kind="stars", vis=0.0),
        beamP=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.5, count=30, size=0.35)), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), roomL=dict(kind="glow", x=-0.60, y=-1.2, z=1.55, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.5)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # nowhere to put it
        *place("0", "farm", "rich", things=("heap", "s1", "s2", "s3")), *thing("0", "bn", 0.15, 1.35, 0.0, 1.30), *thing("0", "heap", 0.15, 0.45, 0.0, 1.15), *thing("0", "s1", -0.80, 0.55, 0.2, 1.0), *thing("0", "s2", 1.05, 0.35, -0.3, 1.0), *thing("0", "s3", 0.98, 0.62, 0.4, 0.9, 0.0), *who("0", "rich", -0.35, -0.40, 0.45, arms=(-1.2, -0.42)), *held("0", "s4", "rich.robe", 0.0, -0.40, 0.55, 0.85), ("0.5", "rich", dict(face=-0.45), 0.4), ("1.2", "rich", dict(face=0.55), 0.4), ("1.9", "rich", dict(face=-0.35), 0.4), ("m:put-0.1", "rich", dict(face=0.10, head=(0, 0.2, 0)), 0.35),
        # Jesus told this story
        *place("b1-0.10", "crowdset", "jesus"), *thing("b1-0.10", "guests", 0.0, 0.85), *who("b1-0.10", "jesus", 0.0, -0.40, 0.15, armR=(-1.3, 0.55)), ("b1+0.8", "jesus", dict(armR=(-0.8, 0.8), head=(0, 0, 0.3)), 0.4),
        *place("m:rich-0.12", "farm", "rich", things=("field",)), *thing("m:rich-0.12", "bn", 0.55, 2.35, -0.15, 1.15), *thing("m:rich-0.12", "field", 0.0, 0.95, 0.0, 1.0), ("m:rich-0.12", "field", dict(sz=0.15), 0.04), *who("m:rich-0.12", "rich", 0.0, -0.35, 0.0, armR="hips", armL="hips"), ("m:grew-0.9", "field", dict(sz=1.0), 1.1), ("m:grew-0.4", "rich", dict(armR=(-1.3, 0.85), armL=(-1.3, 0.85), joy=1.0), 0.3),
        *place("m:full-0.12", "farm", things=("heap",)), *thing("m:full-0.12", "bn", 0.0, 1.05, 0.0, 1.45), *thing("m:full-0.12", "heap", 0.0, 0.62, 0.0, 0.70), ("m:door-0.4", "heap", dict(s=1.20, y=0.16), 1.1), *[(f"m:door+{0.0 + 0.16 * i:.2f}", "bn", dict(rz=0.018 if i % 2 else -0.018), 0.14) for i in range(6)], ("m:door+1.0", "bn", dict(rz=0.0), 0.1),
        # listen, and count
        *place("b2-0.10", "crowdset", "jesus"), *thing("b2-0.10", "guests", 0.0, 0.85), *who("b2-0.10", "jesus", 0.0, -0.45, 0.0, armR=(-2.1, 0.10)), ("m:count-0.1", "jesus", dict(armR=(-1.6, 0.35), head=(0.08, 0, 0)), 0.3),
        # what will I do?
        *place("b3-0.10", "farm", "rich", things=("heap",)), *thing("b3-0.10", "bn", 0.42, 1.35, 0.0, 1.25), *thing("b3-0.10", "heap", 0.42, 0.55, 0.0, 0.95), *who("b3-0.10", "rich", -0.30, -0.35, 0.15, armR=(-2.25, -0.42), head=(0.1, 0.12, 0)), ("m:i1-0.1", "rich", dict(armR=(-2.8, 0.15), head=(-0.1, 0, 0), joy=0.8), 0.18), *hop("m:i1-0.05", "rich", 1, 0.07, 0.14),
        *place("m:i2-0.12", "farm", "rich", things=("mallet", "dst")), *thing("m:i2-0.12", "bn", 0.40, 1.10, 0.0, 1.25), ("m:i2-0.12", "dst", dict(vis=1.0, x=0.40, y=0.75, s=0.0), 0.04), *who("m:i2-0.12", "rich", -0.48, -0.10, PI2 - 0.35, armL=(-2.7, 0.10)), *held("m:i2-0.12", "mallet", "rich.L", 0.0, -0.04, 0.02, 0.85, rz=PI, ry=0.45), ("m:i2+0.35", "rich", dict(armL=(-1.2, 0.10), lean=-0.15), 0.14), ("m:i2+0.35", "mallet", dict(ry=-1.25), 0.14), ("m:i2+0.48", "bn", dict(sz=0.06), 0.35), ("m:i2+0.50", "dst", dict(s=1.0), 0.2), ("m:i2+0.8", "rich", dict(armL=(-0.6, 0.2), lean=0.0), 0.3),
        *place("m:i3-0.12", "big", "rich", things=()), ("m:i3-0.12", "bn", dict(vis=0.0, sz=1.0), 0.04), *bigbarns("m:i3-0.12", 0.0), *who("m:i3-0.12", "rich", 0.0, -0.45, 0.0, s=0.85, arms=(-0.4, 0.2)), ("m:i3+0.1", "bB", dict(s=1.45), 0.3), ("m:i3+0.4", "bC", dict(s=1.45), 0.3), ("m:i3+0.7", "bA", dict(s=1.75), 0.35), ("m:i3+0.7", "rich", dict(arms=(-2.4, 0.5), joy=1.0), 0.3),
        *place("m:i4-0.12", "big", "rich", things=("heap", "s1", "s2", "s3", "s4", "gob")), *thing("m:i4-0.12", "bA", 0.0, 1.45, 0.0, 1.95), ("m:i4-0.12", "bB", dict(vis=0.0), 0.04), ("m:i4-0.12", "bC", dict(vis=0.0), 0.04), *thing("m:i4-0.12", "heap", 0.0, 0.95, 0.0, 0.85), *thing("m:i4-0.12", "s1", -0.80, 0.25, 0.2, 1.1), *thing("m:i4-0.12", "s2", 0.80, 0.25, -0.2, 1.1), *thing("m:i4-0.12", "s3", -1.05, -0.05, 0.4, 0.95), *thing("m:i4-0.12", "s4", 1.05, -0.05, -0.4, 0.95), ("m:i4-0.12", "gob", dict(vis=0.0), 0.04), *who("m:i4-0.12", "rich", 0.0, -0.40, 0.0, s=0.88, joy=1.0, arms=(-1.2, 0.80)), ("m:stuff-0.1", "rich", dict(arms=(-1.45, -0.25), head=(0.05, 0.15, 0)), 0.3),
        # sit down, eat, drink
        *place("b4-0.10", "big", "rich", things=("rob",)), *thing("b4-0.10", "bA", 0.0, 1.75, 0.0, 1.75), ("b4-0.10", "bB", dict(vis=0.0), 0.04), ("b4-0.10", "bC", dict(vis=0.0), 0.04), ("b4-0.10", "rob", dict(vis=0.0), 0.04), *who("b4-0.10", "rich", 0.0, -0.35, 0.10, joy=0.6, armR=(-1.2, 0.05), armL=(-0.3, 0.2)), ("b4+1.0", "rich", dict(armR=(-1.75, -0.30), head=(0, 0.15, 0)), 0.35), *nod("b4+1.6", "rich", 5),
        *place("m:sit-0.15", "big", "rich", things=("rob", "tbl", "besomP", "gob", "loafP")), *thing("m:sit-0.15", "bA", 0.0, 1.85, 0.0, 1.75), ("m:sit-0.15", "bB", dict(vis=0.0), 0.04), ("m:sit-0.15", "bC", dict(vis=0.0), 0.04), *thing("m:sit-0.15", "rob", 0.0, 0.30, 0.0, 1.0), *thing("m:sit-0.15", "tbl", 0.0, -0.32, 0.0, 1.0), *thing("m:sit-0.15", "besomP", -0.32, -0.32, 0.0, 0.75, 0.45), *held("m:sit-0.15", "gob", "rich.R", 0.0, -0.04, 0.002, 1.1), *held("m:sit-0.15", "loafP", "rich.L", 0.0, -0.05, 0.03, 0.8), *who("m:sit-0.15", "rich", 0.0, 0.22, 0.0, kneel=0.365, z=0.0, joy=1.0, armL=(-1.45, 0.05), armR=(-1.29, 0.12)), ("m:eat-0.1", "rich", dict(armL=(-1.85, -0.35), head=(0.10, -0.1, 0)), 0.2), ("m:drink-0.12", "rich", dict(armL=(-1.45, 0.10), armR=(-1.95, -0.30), head=(-0.2, 0, 0)), 0.2), ("m:fun-0.1", "rich", dict(armL=(-2.5, 0.4), armR=(-2.5, 0.4), head=(-0.05, 0, 0)), 0.2), *hop("m:fun+0.0", "rich", 3, 0.06, 0.13, 0.10),
        # did you count?
        *place("b5-0.10", "crowdset", "jesus"), *thing("b5-0.10", "guests", 0.0, 0.85), *who("b5-0.10", "jesus", 0.0, -0.45, 0.0, armR=(-1.9, 0.18), head=(0, 0.12, 0)), ("m:never-0.1", "jesus", dict(armR=(-0.6, 0.4), head=(0, 0, 0)), 0.35), *shake("m:never+0.3", "jesus", 5, 0.2, 0.2), ("m:we-0.15", "jesus", dict(arms=(-1.2, 0.80)), 0.3),
        # that same night
        *place("m:night-0.12", "room", "rich", things=("roomL", "pill", "blk", "starsP")), *room("m:night-0.12", 0.22), *thing("m:night-0.12", "starsP", 0.0, 3.4), *who("m:night-0.12", "rich", 0.42, 0.05, PI2, s=0.86, lie=1.0, z=0.325, eyes=1.0, joy=0.6), *thing("m:night-0.12", "blk", 0.14, 0.05, 0.0, 1.0, 0.255),
        *place("m:fool-0.12", "room", "rich", things=("roomL", "pill", "beamP")), *room("m:fool-0.12", 0.5), *thing("m:fool-0.12", "beamP", -0.75, -0.45, 0.0, 1.2, 1.75, lit=0.5), *who("m:fool-0.12", "rich", 0.05, -0.12, 0.0, s=0.88, kneel=0.62, z=0.15, sad=0.8, arms=(-0.9, 0.35)), ("m:fool+0.1", "rich", dict(head=(-0.20, 0, -0.55)), 0.3), ("m:tonight-0.05", "beamP", dict(lit=0.9), 0.6), ("m:tonight+0.2", "rich", dict(arms=(-1.75, -0.32), sad=1.0), 0.4), ("m:who+0.0", "rich", dict(head=(0.30, 0, 0.2), arms=(-0.8, 0.0)), 0.5),
        # and there they stood
        *place("m:stood-0.12", "big", things=("s1", "s2")), *bigbarns("m:stood-0.12"), *thing("m:stood-0.12", "s1", -0.85, 0.35, 0.2, 1.1), *thing("m:stood-0.12", "s2", 0.90, 0.30, -0.2, 1.1),
        # who could use it?
        *place("b8-0.10", "farm", "pip", things=("s1", "s2", "besomP")), *thing("b8-0.10", "bn", 0.35, 1.45, 0.0, 1.25), *thing("b8-0.10", "s1", 0.95, 0.40, -0.2, 1.0), ("b8-0.10", "s2", dict(vis=0.0), 0.04), *thing("b8-0.10", "besomP", 0.36, -0.42, 0.0, 0.85), *pip("b8-0.10", -0.32, -0.42, PI2 - 0.35, s=0.72), ("b8+0.5", "pip", dict(head=(0.25, 0, 0)), 0.4), ("m:use-0.2", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45), *hop("m:use+0.4", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.10, 0.2, 0.84), -90, 9, 4.8, 45, 0.14),
        ("m:rich-0.12", (0.0, -0.1, 0.94), -90, 3, 3.6, 45, 0.05),
        ("m:full-0.12", (0.0, 0.3, 0.86), -90, 10, 4.8, 45, 0.08),
        ("b2-0.10", (0.0, 0.4, 0.80), -90, 9, 5.2, 45, 0.10),
        ("b3-0.10", (0.0, -0.1, 0.94), -90, 3, 3.3, 45, 0.05),
        ("m:i2-0.12", (0.0, 0.0, 0.88), -90, 6, 4.4, 45, 0.06),
        ("m:i3-0.12", (0.0, 0.3, 0.84), -90, 6, 4.8, 45, 0.04),
        ("m:i4-0.12", (0.0, 0.6, 1.10), -90, 6, 7.0, 45, 0.06),
        ("b4-0.10", (0.0, 0.2, 0.92), -90, 7, 5.2, 45, 0.06),
        ("m:sit-0.15", (0.0, 0.0, 0.92), -90, 4, 3.8, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.72), -90, 9, 3.8, 45, 0.05),
        ("m:night-0.12", (0.0, -0.1, 0.94), -90, 3, 3.5, 45, 0.06),
        ("m:fool-0.12", (0.0, 0.2, 0.74), -90, 8, 4.2, 45, 0.06),
        ("m:stood-0.12", (-0.10, 0.1, 0.84), -90, 6, 3.9, 45, 0.10),
        ("b8-0.10", (0.0, 0.8, 1.05), -90, 8, 7.0, 45, 0.12),
        (None, (0.06, 0.0, 0.62), -90, 9, 4.6, 45, 0.08),
    ],
    sfx=[("m:grew-0.8", "slide-down.wav", 0.05), ("m:door-0.3", "slide-down.wav", 0.05), ("m:i1-0.1", "ding.wav", 0.07), ("m:i2+0.45", "wall_fall.wav", 0.09), ("m:i3+0.1", "stomp.wav", 0.07), ("m:i3+0.4", "stomp.wav", 0.07), ("m:i3+0.7", "stomp.wav", 0.09), ("m:we-0.1", "boing.wav", 0.05), ("m:fool-0.1", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

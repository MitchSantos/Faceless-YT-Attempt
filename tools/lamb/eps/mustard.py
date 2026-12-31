"""Little Lamb Stories EP84: the mustard seed (Matthew 13:31-32). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(field=("plA",), slab=("slab",), crowdset=("guests",), throneway=(), out=())
WHO = ("jesus", "man", "sneez", "king", "peter", "boy", "pip")
THINGS = ("palm", "seed", "seedB", "legion", "horse", "crownK", "shoot", "bushP", "b1", "b2", "b3", "b4", "legsK", "nest", "gleam", "spr", "pail", "hole", "glowS")
place = places(SETS, WHO, THINGS)
TOP = 1.45                                   # the ground on top of the slice through the field


def machinery(st, t):
    P = st.P
    if st.state["legion"]["vis"] > 0.5:
        P.legion_pose(st.A["legion"]["root"], t, st.state["legion"]["look"])
    if st.state["horse"]["vis"] > 0.5:
        P.horse_pose(st.A["horse"]["root"], t, 0.0)


def man(t, x, y, face, **ch):
    return who(t, "man", x, y, face, **ch)


EP = dict(
    slug="mustard", title="THE SMALLEST SEED", ref="Matthew 13",
    verse=["\u201cWhich indeed is the least of all seeds:", "but when it is grown\u2026 becometh a tree.\u201d"],
    verse_ref="MATTHEW 13:32 (KJV)",
    vo=dict(
        text=("You could lose this seed in your own hand. And Jesus said, \"God's kingdom is like this.\"\n"
              "It's a mustard seed. It's so small! One sneeze, and it's gone.\n"
              "People were waiting for something big. An army. A king on a horse. And Jesus talked about... a seed.\n"
              "A man took it, he said, and planted it in his field. And nothing happened. And nothing happened.\n"
              "And then... one little green leaf.\n"
              "And it grew. Up to his knees. Over his head! It was the biggest plant in the whole garden.\n"
              "And the birds came. And they made their home in the branches.\n"
              "And the seed never did anything big. It just let itself be planted.\n"
              "What's one small thing you could plant today?"),
        beats=["You could lose this", "It's a mustard seed.", "People were waiting for", "A man took it,", "And then... one little", "And it grew. Up", "And the birds came.", "And the seed never", "What's one small thing"],
        marks={"said": "And Jesus said", "small": "It's so small", "sneeze": "One sneeze", "gone": "it's gone", "army": "An army", "king": "A king on", "talked": "And Jesus talked", "seed": "a seed.", "took": "A man took", "planted": "and planted", "n1": "And nothing", "n2": "And nothing happened. And then", "then": "And then", "leaf": "little green", "grew": "And it grew", "knees": "Up to his", "head": "Over his", "big": "It was the biggest", "birds": "And the birds", "home": "And they made", "never": "And the seed", "let": "It just let", "today": "you could plant"},
        hold=3.6),
    music=dict(sad="m:n1", resolve="m:leaf"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:n1-0.12", "dusk", 0.04), ("m:n2-0.12", "morning", 0.04), ("b4-0.10", "firstlight", 0.04), ("b5-0.10", "story", 0.04), ("b7-0.10", "dusk", 0.04), ("m:let+1.2", "story", 0.6)],
    labels=[("m:sneeze+0.35", "m:gone-0.05", "ACHOO!"), ("m:n1-0.05", "m:n2-0.15", "DAY 1"), ("m:n2-0.05", "b4-0.15", "DAY 2")],
    clip_ok=[(n, "*") for n in THINGS + ("plA", "slab", "guests")],
    set=dict(road=False, hills=0, stones=3, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.0)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        jesus=dict(preset="jesus", s=0.0), man=dict(preset="man2", robe=(0.36, 0.46, 0.56), cloth=(0.94, 0.86, 0.66), brows=True, s=0.0), sneez=dict(preset="man1", robe=(0.66, 0.42, 0.24), brows=True, s=0.0), king=dict(preset="king", robe=(0.40, 0.20, 0.42), brows=True, s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0), boy=dict(preset="boy", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        plA=dict(kind="furrows", vis=0.0), slab=dict(kind="soilslice", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.44, 7), (0.88, 6)), s=0.84, gap=0.50)),
        palm=dict(kind="openpalm", vis=0.0), seed=dict(kind="mustardseed", vis=0.0, args=dict(r=0.020)), seedB=dict(kind="mustardseed", vis=0.0, args=dict(r=0.026)), legion=dict(kind="legion", vis=0.0), horse=dict(kind="horse", vis=0.0), crownK=dict(kind="crown", vis=0.0), legsK=dict(kind="riderlegs", vis=0.0, args=dict(robe=(0.40, 0.20, 0.42))), shoot=dict(kind="seedling", vis=0.0), bushP=dict(kind="mustardplant", vis=0.0, args=dict(H=1.95)), nest=dict(kind="nest", vis=0.0), hole=dict(kind="dirtpile", vis=0.0), spr=dict(kind="sprouts", vis=0.0, args=dict(count=14, w=2.4, d=0.8, h=0.16)), pail=dict(kind="jug", vis=0.0),
        **{f"b{i + 1}": dict(kind="bird", vis=0.0, flap=(0.24 + 0.03 * i, 0.85), args=dict(col=c, breast=(0.94, 0.86, 0.72))) for i, c in enumerate(((0.30, 0.46, 0.66), (0.72, 0.34, 0.22), (0.56, 0.40, 0.28), (0.30, 0.46, 0.66)))},
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), glowS=dict(kind="glow", vis=0.0, args=dict(power=3.0, r=0.10, count=14, size=0.10)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # lost in your own hand
        *place("0", "out", things=("palm", "seed")), *thing("0", "palm", 0.0, 0.0, 0.0, 1.0, 0.75, rx=0.80), *thing("0", "seed", 0.03, -0.070, 0.0, 1.0, 0.842), ("0.4", "seed", dict(x=0.09, y=-0.075), 0.5), ("1.1", "seed", dict(x=-0.01, y=-0.070), 0.5),
        *place("m:said-0.12", "crowdset", "jesus", "peter"), *thing("m:said-0.12", "guests", 0.0, 0.95), *who("m:said-0.12", "jesus", 0.0, -0.35, 0.15, armR=(-1.9, 0.18), armL=(-0.5, 0.35)), *who("m:said-0.12", "peter", -0.90, 0.25, 0.75), ("m:said+0.6", "jesus", dict(head=(0.05, 0, 0.25)), 0.4), ("m:said+1.2", "jesus", dict(armL=(-1.2, 0.75), head=(-0.05, 0, 0)), 0.4),
        # one sneeze
        *place("b1-0.10", "out", things=("palm", "seed")), *thing("b1-0.10", "palm", 0.0, 0.0, 0.0, 1.0, 0.75, rx=0.80), *thing("b1-0.10", "seed", 0.03, -0.070, 0.0, 1.0, 0.842),
        *place("m:sneeze-0.12", "out", "sneez", "boy", things=("seedB",)), *who("m:sneeze-0.12", "sneez", -0.20, -0.05, 0.55, armL=(-1.45, -0.10), head=(-0.35, 0, 0)), *who("m:sneeze-0.12", "boy", 0.62, 0.10, -0.85, s=0.70), *thing("m:sneeze-0.12", "seedB", -0.130, -0.462, 0.0, 1.0, 0.790), ("m:sneeze+0.30", "sneez", dict(head=(0.50, 0, 0), lean=-0.22, eyes=1.0), 0.10), ("m:sneeze+0.31", "seedB", dict(x=1.7, y=-0.8, z=1.45), 0.28), ("m:sneeze+0.40", "boy", dict(head=(-0.1, 0, -0.5), arms=(-1.0, 0.7)), 0.15), ("m:gone-0.05", "sneez", dict(head=(0.15, 0, 0.35), lean=0.0, eyes=0.0, sad=0.6), 0.25), ("m:gone+0.4", "sneez", dict(armR=(-1.2, 0.7)), 0.25),
        # an army, a king on a horse
        *place("b2-0.10", "crowdset", "peter"), *thing("b2-0.10", "guests", 0.0, 0.55), *who("b2-0.10", "peter", 0.0, -0.40, 0.0, armR=(-2.2, -0.42), head=(-0.05, 0, 0.5)), ("b2+0.9", "peter", dict(head=(-0.05, 0, -0.5)), 0.6),
        *place("m:army-0.12", "throneway", things=("legion",)), *thing("m:army-0.12", "legion", 0.0, 0.10, look=1.0),
        *place("m:king-0.12", "throneway", "king", things=("horse", "crownK")), *thing("m:king-0.12", "horse", 0.0, 0.15, 0.85, 1.0), ("m:king-0.12", "king", dict(vis=1.0, hold="horse.robe", x=0.0, y=0.10, z=0.80, s=0.95, kneel=0.8, face=0.0, arms=(-0.75, 0.12)), 0.04), *held("m:king-0.12", "legsK", "horse.robe", 0.0, 0.10, 0.14, 1.0), ("m:talked-0.12", "king", dict(hold=None), 0.04), *held("m:king-0.12", "crownK", "king.robe", 0.0, 0.0, 0.89, 1.0),
        *place("m:talked-0.12", "crowdset", "jesus", "peter"), *thing("m:talked-0.12", "guests", 0.0, 0.95), *who("m:talked-0.12", "jesus", 0.20, -0.35, -0.30, armR=(-0.5, 0.3)), *who("m:talked-0.12", "peter", -0.72, -0.10, 0.85), ("m:seed-0.35", "jesus", dict(armR=(-1.95, 0.10)), 0.3), ("m:seed+0.15", "peter", dict(head=(0.05, 0.25, 0)), 0.25),
        # planted, and nothing happened
        *place("b3-0.10", "field", "man", things=("seedB",)), *thing("b3-0.10", "plA", 0.0, 0.10), *man("b3-0.10", -0.10, -0.05, 0.30, armR=(-1.5, 0.05)), *held("b3-0.10", "seedB", "man.R", 0.0, -0.04, 0.035, 0.8),
        *place("m:planted-0.12", "slab", "man", things=("seedB", "hole")), *thing("m:planted-0.12", "slab", 0.0, 0.0, 0.0, 1.0, TOP), *man("m:planted-0.12", -0.08, 0.02, PI2 - 0.75, z=TOP, kneel=0.85, armL=(-1.0, -0.05), head=(0.30, 0, 0)), ("m:planted-0.12", "hole", dict(vis=0.0), 0.04), *thing("m:planted-0.12", "seedB", 0.040, -0.335, 0.0, 1.0, TOP + 0.168), ("m:planted+0.15", "seedB", dict(x=0.03, y=-0.285, z=TOP - 0.34), 0.34),
        *place("m:n1-0.12", "slab", "man", things=("seedB",)), *thing("m:n1-0.12", "slab", 0.0, 0.0, 0.0, 1.0, TOP), *thing("m:n1-0.12", "seedB", 0.03, -0.285, 0.0, 1.0, TOP - 0.34), *man("m:n1-0.12", -0.45, 0.10, PI2 - 0.75, z=TOP, head=(0.35, 0, 0)), ("m:n1+0.5", "man", dict(head=(0.35, 0.25, 0)), 0.4),
        *place("m:n2-0.12", "slab", "man", things=("seedB",)), *thing("m:n2-0.12", "slab", 0.0, 0.0, 0.0, 1.0, TOP), *thing("m:n2-0.12", "seedB", 0.03, -0.285, 0.0, 1.0, TOP - 0.34), *man("m:n2-0.12", 0.48, 0.10, -PI2 + 0.85, z=TOP, kneel=0.85, head=(0.45, 0, 0), arms=(-1.1, -0.25)), *[(f"m:n2+{0.4 + 0.3 * i:.2f}", "man", dict(head=(0.45, 0.12 if i % 2 else -0.12, 0)), 0.25) for i in range(3)],
        # one little green leaf
        *place("b4-0.10", "field", "man", things=("shoot", "gleam")), *thing("b4-0.10", "plA", 0.0, 0.30), ("b4-0.10", "shoot", dict(vis=1.0, x=-0.10, y=-0.42, z=0.035, s=0.0), 0.04), *thing("b4-0.10", "gleam", 0.0, 0.0, 0.0, 0.7, 0.5, lit=0.2), *man("b4-0.10", 0.62, 0.35, -0.75, s=0.0), ("m:leaf-0.55", "shoot", dict(s=0.5, sz=0.6), 0.35), ("m:leaf-0.05", "shoot", dict(s=1.35, sz=1.0), 0.55),
        # up to his knees, over his head
        *place("b5-0.10", "field", "man", things=("bushP", "spr")), *thing("b5-0.10", "plA", 0.0, 0.30), *thing("b5-0.10", "spr", 0.0, 0.95), *man("b5-0.10", -0.48, -0.10, PI2 - 0.55, head=(0.35, 0, 0)), *thing("b5-0.10", "bushP", 0.42, 0.05, 0.0, 0.10), ("m:knees-0.15", "bushP", dict(s=0.24), 0.30), ("m:knees+0.0", "man", dict(head=(0.20, 0, 0), arms=(-0.9, 0.5)), 0.3), ("m:head-0.35", "bushP", dict(s=0.62), 0.35), ("m:head+0.1", "bushP", dict(s=1.0), 0.45), ("m:head+0.05", "man", dict(head=(-0.40, 0, 0), arms=(-1.3, 0.75), lean=0.12), 0.35), *hop("m:head+0.3", "man", 1, 0.09, 0.16),
        *place("m:big-0.12", "field", "man", "boy", things=("bushP", "spr")), *thing("m:big-0.12", "plA", 0.0, 0.30), *thing("m:big-0.12", "spr", 0.0, 1.05), *thing("m:big-0.12", "bushP", 0.0, 0.35, 0.4, 1.12), *man("m:big-0.12", -0.95, -0.10, PI2 - 0.45, joy=1.0, arms=(-1.6, 0.75)), *who("m:big-0.12", "boy", 0.98, -0.10, -PI2 + 0.45, s=0.70, joy=1.0, arms=(-2.4, 0.35)), *hop("m:big+0.8", "boy", 3, 0.07, 0.14),
        # and the birds came
        *place("b6-0.10", "field", things=("bushP", "b1", "b2", "b3", "spr")), *thing("b6-0.10", "plA", 0.0, 0.30), *thing("b6-0.10", "spr", 0.0, 1.05), *thing("b6-0.10", "bushP", 0.0, 0.35, 0.4, 1.12), *[k for i, (n, x0, z0, x1, y1, z1, rz) in enumerate((("b1", -1.7, 2.6, -0.42, 0.02, 1.62, 0.5), ("b2", 1.8, 2.8, 0.40, 0.00, 1.80, -0.6), ("b3", 1.6, 1.9, 0.02, -0.06, 2.02, 0.2))) for k in [("b6-0.08", n, dict(x=x0, y=-0.2, z=z0, s=1.0, rz=PI2 if x0 < 0 else -PI2, wave=1.0), 0.04), (f"b6+{0.05 + 0.30 * i:.2f}", n, dict(x=x1, y=y1, z=z1), 0.85), (f"b6+{0.75 + 0.30 * i:.2f}", n, dict(rz=rz, wave=0.0), 0.2)]],
        *place("m:home-0.12", "field", things=("bushP", "b1", "b2", "nest", "spr")), *thing("m:home-0.12", "plA", 0.0, 0.30), *thing("m:home-0.12", "bushP", 0.0, 0.35, 0.4, 1.12), *thing("m:home-0.12", "nest", 0.0, -0.20, 0.0, 1.0, 1.55), *thing("m:home-0.12", "b1", 0.02, -0.22, 0.35, 1.0, 1.61), *thing("m:home-0.12", "b2", 0.36, -0.10, -0.75, 1.0, 1.66), ("m:home+0.9", "b1", dict(rz=-0.35), 0.25), ("m:home+1.3", "b2", dict(rz=0.2), 0.25),
        # it just let itself be planted
        *place("b7-0.10", "slab", things=("seedB", "glowS")), *thing("b7-0.10", "slab", 0.0, 0.0, 0.0, 1.0, TOP), *thing("b7-0.10", "seedB", 0.03, -0.290, 0.0, 1.15, TOP - 0.34), *thing("b7-0.10", "glowS", 0.03, -0.42, 0.0, 1.0, TOP - 0.34, lit=0.5),
        *place("m:let-0.12", "slab", things=("seedB", "glowS", "bushP")), *thing("m:let-0.12", "slab", 0.0, 0.0, 0.0, 1.0, TOP), *thing("m:let-0.12", "seedB", 0.03, -0.290, 0.0, 1.15, TOP - 0.34), *thing("m:let-0.12", "glowS", 0.03, -0.42, 0.0, 1.0, TOP - 0.34, lit=0.8), *thing("m:let-0.12", "bushP", 0.03, 0.02, 0.4, 0.02, TOP), ("m:let+0.6", "bushP", dict(s=0.86), 1.3), ("m:let+0.7", "glowS", dict(lit=1.0), 0.6),
        # one small thing
        *place("b8-0.10", "field", "pip", things=("shoot", "bushP")), *thing("b8-0.10", "plA", 0.0, 0.40), *thing("b8-0.10", "shoot", 0.30, -0.55, 0.0, 1.2, 0.035), *thing("b8-0.10", "bushP", 0.75, 1.60, 0.4, 0.95), *pip("b8-0.10", -0.28, -0.45, PI2 - 0.35, s=0.72), ("b8+0.4", "pip", dict(head=(0.30, 0, 0)), 0.4), ("m:today-0.7", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45), *hop("m:today+0.2", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:said-0.12", (0.05, 0.0, 0.76), -90, 6, 2.0, 45, 0.24),
        ("b1-0.10", (0.0, 0.0, 0.94), -90, 3, 3.6, 45, 0.06),
        ("m:sneeze-0.12", (0.04, -0.06, 0.82), -90, 10, 1.15, 45, 0.10),
        ("b2-0.10", (0.18, 0.0, 0.88), -90, 3, 3.6, 45, 0.05),
        ("m:army-0.12", (0.0, -0.1, 0.94), -90, 3, 3.4, 45, 0.06),
        ("m:king-0.12", (0.0, 0.2, 0.84), -90, 5, 4.6, 45, 0.10),
        ("m:talked-0.12", (0.0, 0.0, 1.10), -90, 3, 4.6, 45, 0.08),
        ("b3-0.10", (-0.15, -0.1, 0.94), -90, 3, 3.5, 45, 0.08),
        ("m:planted-0.12", (0.0, 0.0, 0.88), -90, 5, 3.8, 45, 0.05),
        ("m:n1-0.12", (0.0, 0.0, TOP + 0.28), -90, 3, 4.0, 45, 0.05),
        ("m:n2-0.12", (0.0, 0.0, TOP + 0.34), -90, 3, 4.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, TOP + 0.30), -90, 3, 4.0, 45, 0.05),
        ("b5-0.10", (-0.08, -0.40, 0.16), -90, 8, 1.35, 45, 0.06),
        ("m:big-0.12", (0.0, 0.0, 1.04), -90, 4, 5.2, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 1.10), -90, 4, 6.0, 45, 0.08),
        ("m:home-0.12", (0.0, 0.0, 1.35), -90, 3, 5.0, 45, 0.08),
        ("b7-0.10", (0.12, -0.10, 1.66), -90, 5, 2.3, 45, 0.08),
        ("m:let-0.12", (0.03, -0.2, TOP - 0.24), -90, 3, 2.0, 45, 0.08),
        ("b8-0.10", (0.0, 0.0, TOP + 0.62), -90, 4, 5.6, 45, 0.06),
        (None, (0.02, 0.0, 0.62), -90, 8, 4.6, 45, 0.08),
    ],
    sfx=[("m:sneeze+0.30", "puff.wav", 0.12), ("m:sneeze+0.40", "slide-down.wav", 0.06), ("m:army-0.05", "crowd_walk.wav", 0.10), ("m:king-0.05", "shofar_short.wav", 0.04), ("m:planted+0.45", "drip.wav", 0.07), ("m:leaf-0.10", "ding.wav", 0.08), ("m:knees-0.1", "boing.wav", 0.05), ("m:head-0.3", "slide-down.wav", 0.05), ("m:head+0.1", "boing.wav", 0.07), ("b6+0.0", "puff.wav", 0.05), ("m:let+0.5", "sparkle.wav", 0.09)],
)

if __name__ == "__main__":
    stage.main(EP)

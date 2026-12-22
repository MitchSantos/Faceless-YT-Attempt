"""Little Lamb Stories EP24: the first days (Genesis 1-2). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
OFF, ON = dict(vis=0.0), dict(vis=1.0)
G = 0.19                                    # height of the grass on the island
# name: (kind, x, y, face, size)
ANIMALS = dict(lion=("lion", -0.89, 0.56, 0.40, 0.62), ele=("elephant", 1.00, 1.64, -0.45, 0.90), gir=("giraffe", -0.94, 1.84, 0.30, 0.95), pig1=("pig", 0.46, 0.34, -0.30, 0.80),
               pig2=("pig", 0.86, 0.58, -0.60, 0.72), sheep1=("lamb", -0.26, 0.34, 0.20, 0.42), sheep2=("lamb", -1.24, 1.22, 0.50, 0.42))
# name: (kind, x, y, height, size, args)
PLANTS = dict(mound1=("mound", -0.85, 2.72, 0.15, 1.0, dict(w=1.0, d=0.42, h=0.42)), mound2=("mound", 1.05, 2.70, 0.15, 1.0, dict(w=0.9, d=0.42, h=0.36)), tree1=("olive", -1.42, 2.72, 0.40, 1.0, {}), tree2=("olive", 1.45, 2.66, 0.34, 1.05, {}), tree3=("olive", -0.30, 2.45, G, 0.85, {}),
              palm=("palm", 0.36, 2.42, G, 0.92, dict(h=1.55)), lil1=("lilies", -1.42, 0.78, G, 1.0, dict(count=6, w=0.13, d=0.13)), lil2=("lilies", 1.26, 0.98, G, 1.0, dict(count=6, w=0.18, d=0.14, cols=("violet", "white", "red"))), lil3=("lilies", 0.09, 0.27, G, 1.0, dict(count=4, w=0.12, d=0.05, h=0.17, cols=("gold", "pink"), size=0.85)))
CLOUDS = dict(cl1=(-1.35, 4.2, 3.7, 0.95), cl2=(1.25, 4.3, 4.25, 0.80), cl3=(1.75, 4.1, 2.75, 0.62))
BIRDS = dict(bird1=(dict(col=(0.40, 0.56, 0.80), breast=(0.96, 0.82, 0.66)), 1.7, 2.05, 0.0), bird2=(dict(col=(0.84, 0.40, 0.28), breast=(0.98, 0.90, 0.74)), 1.45, 1.72, 0.32), bird3=(dict(col=(0.95, 0.76, 0.32), breast=(0.99, 0.94, 0.78)), 1.60, 2.42, 0.55))
SUN, MOON = (-0.95, 4.45, 2.95), (0.80, 4.45, 3.05)


def pop(t, n, size=1.0):
    """Pops up out of the ground, a little too big and then right."""
    return [(t, n, dict(vis=1.0, s=size * 1.16), 0.16), (f"{t}+0.16", n, dict(s=size), 0.14)]


def gone(t, n, dur=0.18):
    return [(t, n, dict(s=0.0), dur)]


def world(t, animals=True, plants=True, sun=True, land=True, clouds=True):
    """Everything in its place, on a cut."""
    o = [(t, "land", dict(z=0.0 if land else -0.6), 0.04), (t, "green", dict(s=1.0 if plants else 0.0, z=0.16), 0.04), (t, "sun", dict(z=SUN[2] if sun else 6.4), 0.04)]
    o += [(t, n, dict(s=a[4] if animals else 0.0, x=a[1], y=a[2], z=G, face=a[3]), 0.04) for n, a in ANIMALS.items()]
    o += [(t, n, dict(s=a[4] if plants else 0.0), 0.04) for n, a in PLANTS.items()]
    return o + [(t, n, dict(x=a[0] if clouds else a[0] * 4), 0.04) for n, a in CLOUDS.items()]


def fly(t, n, d=2.6, back=False):
    """One bird crosses the sky."""
    k, y, z, late = BIRDS[n]
    a = -1 if back else 1
    return [(f"{t}+{late:.2f}", n, dict(vis=1.0, wave=1.0, x=-2.3 * a, y=y, z=z, face=PI2 * a), 0.04), (f"{t}+{late + 0.05:.2f}", n, dict(x=2.3 * a), d), (f"{t}+{late + 0.05:.2f}", n, dict(z=z + 0.22), d / 2), (f"{t}+{late + 0.05 + d / 2:.2f}", n, dict(z=z), d / 2)]


def leap(t, n, x0, x1, y, h=0.42, d=0.95):
    """One fish jumps out of the water and back in."""
    a = 1 if x1 > x0 else -1
    f = lambda q: f"{t}+{q:.2f}"  # noqa: E731
    return [(f(0), n, dict(vis=1.0, x=x0, y=y, z=-0.12, rz=0.0 if a > 0 else PI, ry=-0.95), 0.04), (f(0.05), n, dict(x=x1), d), (f(0.05), n, dict(ry=0.95), d), (f(0.05), n, dict(z=h), d / 2), (f(0.05 + d / 2), n, dict(z=-0.14), d / 2), (f(0.10 + d), n, OFF, 0.04)]


def ring(t, n, x, y):
    return [(t, n, dict(vis=1.0, x=x, y=y, s=0.35), 0.04), (f"{t}+0.05", n, dict(s=1.35), 0.6), (f"{t}+0.66", n, OFF, 0.04)]


def hop(t, n, z=G, h=0.10, d=0.36):
    return [(t, n, dict(z=z + h), d / 2), (f"{t}+{d / 2:.2f}", n, dict(z=z), d / 2)]


def everyone_off(t):
    return [(t, n, dict(s=0.0, x=a[1], y=a[2], z=G, face=a[3]), 0.04) for n, a in ANIMALS.items()] + [(t, n, OFF, 0.04) for n in ("whale", "spout", "fish1", "fish2", "fish3") + tuple(BIRDS)]


EP = dict(
    slug="creation", title="THE VERY FIRST DAYS", ref="Genesis 1",
    verse=["\u201cAnd God saw every thing", "that he had made, and, behold,", "it was very good.\u201d"],
    verse_ref="GENESIS 1:31 (KJV)",
    vo=dict(
        text=("Take away the animals. The trees. The sun. The land. Even the light.\n"
              "That's how it began. Just deep, dark water... and God.\n"
              "Then God said, \"Let there be light.\" And there was light!\n"
              "He stretched out the sky. He called the land up out of the sea, and it burst into green.\n"
              "He hung the sun for the day, and the moon and stars for the night.\n"
              "He filled the water with fish, and the air with birds.\n"
              "Then came the animals: lions, elephants, giraffes... even pigs!\n"
              "It was good. But God wasn't finished.\n"
              "He took dust from the ground, shaped it with care... and breathed. And the man opened his eyes.\n"
              "God made man and woman in his own image. And this time he didn't just say it was good. He said it was very good.\n"
              "Then, on the seventh day, he rested.\n"
              "The God who said, \"Let there be light,\" made you too. On purpose.\n"
              "So what's your favorite thing he made?"),
        beats=["Take away", "That's how", "Then God", "He stretched", "He hung", "He filled", "Then came", "It was good", "He took", "God made man", "Then, on", "The God who", "So what's"],
        marks={"animals": "animals.", "trees": "trees.", "sun0": "sun.", "land0": "land.", "light0": "the light.", "water": "deep, dark", "god": "and God.", "let": "Let there be light.", "was": "there was light!", "sky": "out the sky", "land": "land up", "sea": "sea, and", "green": "burst into", "sun": "sun for", "moon": "moon and", "stars": "stars", "fish": "fish", "birds": "birds", "came": "came the", "lions": "lions", "eles": "elephants", "gir": "giraffes", "pigs": "even pigs", "good": "was good", "but": "But God", "dust": "dust from", "shaped": "shaped", "breathed": "breathed", "opened": "opened his", "woman": "and woman", "this": "this time", "just": "just say", "very": "very good", "seventh": "seventh", "rested": "rested", "you": "made you", "purpose": "On purpose"}),
    music=dict(sad="m:light0", resolve="m:was"),
    endcard_at="b12-0.2",
    labels=[("m:was+0.15", "b3-0.05", "DAY ONE"), ("b3+0.1", "m:land-0.15", "DAY TWO"), ("m:land-0.05", "b4-0.05", "DAY THREE"), ("b4+0.05", "b5-0.05", "DAY FOUR"), ("b5+0.05", "b6-0.05", "DAY FIVE"), ("b6+0.05", "b8-0.05", "DAY SIX"), ("b10+0.05", "b11-0.05", "DAY SEVEN")],
    flash=[("m:was", 0.12, 0.7, 0.85), ("m:you-1.35", 0.12, 0.6, 0.7)],
    mood=[("m:sun0", "dusk", 0.6), ("m:light0-0.15", "void", 0.55), ("m:was-0.08", "firstlight", 0.25), ("b3+0.1", "story", 1.8), ("m:moon-0.45", "night", 0.7), ("b5", "story", 0.04), ("b10", "dusk", 0.04), ("b11", "void", 0.04), ("m:you-1.42", "firstlight", 0.22), ("m:you-0.12", "story", 0.04)],
    set=dict(road=False, hills=0, stones=0, sun=False, trees=[], clouds=[]),
    push=False, hands=True, clip_ok=[("land", "*"), ("sea", "*"), ("green", "*"), ("mound1", "*"), ("mound2", "*"), ("whale", "spout"), ("fish1", "ring1"), ("fish2", "ring2"), ("fish3", "ring3"), ("pile", "*"), ("dust", "*"), ("lionz", "bird3")],
    cast=dict(
        adam=dict(preset="man4", robe=(0.60, 0.40, 0.26), skin=(0.60, 0.40, 0.26), hair=(0.20, 0.12, 0.07), beard=True, x=-0.29, y=1.30, z=G, s=0.0), eve=dict(preset="woman3", robe=(0.66, 0.45, 0.30), skin=(0.66, 0.45, 0.30), cloth=None, hair=(0.30, 0.17, 0.09), locks=True, x=0.31, y=1.31, z=G, s=0.0),
        clayman=dict(preset="man4", robe=(0.33, 0.215, 0.145), skin=(0.33, 0.215, 0.145), hair=(0.27, 0.175, 0.115), beard=True, x=-0.29, y=1.30, z=-1.05, s=0.0, eyes=1.0),
        **{n: dict(kind=a[0], x=a[1], y=a[2], z=G, face=a[3], s=a[4]) for n, a in ANIMALS.items()},
        lionz=dict(kind="lion", args=dict(lying=True), x=-0.89, y=0.56, z=G, face=0.45, s=0.0),
        pip=dict(kind="pip", x=0.02, y=0.28, z=G, face=-0.15, s=0.0),
    ),
    props=dict(
        sea=dict(kind="sea", x=-0.6, y=0.0, z=0.05, loop=(1.2, 0.0, 3.2)), land=dict(kind="land", x=0.0, y=1.55), green=dict(kind="green", x=0.0, y=1.55, z=0.16),
        sun=dict(kind="sunball", x=SUN[0], y=SUN[1], z=SUN[2]), moon=dict(kind="moon", x=MOON[0], y=MOON[1], z=6.6, vis=0.0), **{f"stars{k}": dict(kind="stars", args=dict(count=c), x=0.0, y=4.6 + 0.05 * k, vis=0.0) for k, c in enumerate((16, 22, 26))},
        **{n: dict(kind="cloud", x=a[0], y=a[1], z=a[2], s=a[3]) for n, a in CLOUDS.items()}, **{n: dict(kind=a[0], x=a[1], y=a[2], z=a[3], s=a[4], args=dict(a[5])) for n, a in PLANTS.items()},
        **{n: dict(kind="bird", args=dict(a[0]), x=-2.4, y=a[1], z=a[2], s=1.25, vis=0.0, flap=(0.30 + 0.03 * k, 0.85)) for k, (n, a) in enumerate(BIRDS.items())},
        fish1=dict(kind="fishy", vis=0.0), fish2=dict(kind="fishy", args=dict(col=(0.32, 0.56, 0.84), belly=(0.96, 0.86, 0.40)), vis=0.0), fish3=dict(kind="fishy", args=dict(col=(0.90, 0.36, 0.44), belly=(0.99, 0.90, 0.82)), vis=0.0),
        whale=dict(kind="whale", x=0.10, y=-0.78, z=-0.75, vis=0.0), spout=dict(kind="spout", x=0.42, y=-0.78, z=0.36, vis=0.0), ring1=dict(kind="ripple", z=0.075, vis=0.0), ring2=dict(kind="ripple", z=0.075, vis=0.0), ring3=dict(kind="ripple", z=0.075, vis=0.0),
        glow=dict(kind="glow", x=-1.1, y=2.3, z=0.62, vis=0.0), burst=dict(kind="glow", args=dict(power=420.0, r=0.75, count=80, size=0.5), x=0.0, y=3.0, z=0.95, vis=0.0), breath=dict(kind="glow", args=dict(power=9.0, r=0.17, count=30), x=0.55, y=0.80, z=1.75, vis=0.0),
        pile=dict(kind="dirtpile", x=-0.29, y=1.22, z=G - 0.02, s=1.15, vis=0.0), dust=dict(kind="dustswirl", x=-0.29, y=1.22, z=0.4, vis=0.0), bush=dict(kind="bloombush", x=0.0, y=0.86, z=G + 0.06, vis=0.0),
    ),
    keys=[
        # the hook: the whole world, taken away again
        *hop("0.05", "sheep1", h=0.08), *hop("0.12", "pig1", h=0.10), *hop("0.30", "pig2", h=0.10), *hop("0.42", "lion", h=0.06),
        *[k for i, n in enumerate(("pig1", "sheep1", "lion", "pig2", "ele", "sheep2", "gir")) for k in gone(f"m:animals+{0.02 + 0.10 * i:.2f}", n)], *[k for i, n in enumerate(("lil3", "lil1", "palm", "lil2", "tree1", "tree3", "tree2", "lil3")) for k in gone(f"m:trees-0.06+{0.09 * i:.2f}", n)],
        ("m:sun0-0.05", "sun", dict(z=-0.9), 0.75), ("m:land0-0.15", "green", dict(s=0.0), 0.5), *gone("m:land0-0.1", "mound1", 0.3), *gone("m:land0-0.1", "mound2", 0.3), ("m:land0+0.10", "land", dict(z=-0.6), 0.9), *[(f"m:light0-0.3", n, dict(x=a[0] * 4), 0.8) for n, a in CLOUDS.items()],
        # dark water, and God
        ("b1+0.2", "glow", dict(vis=1.0, s=0.12, x=0.55, y=3.3, z=0.34), 0.04), ("b1+0.25", "glow", dict(s=0.75), 2.2), ("b1+0.25", "glow", dict(x=-0.45, y=1.9), "m:god-0.7"), ("m:god-0.7", "glow", dict(s=0.9, x=-0.55, y=2.3, z=0.42), 0.04), ("m:god-0.65", "glow", dict(x=0.15), 4.0), ("m:god+0.4", "glow", dict(z=0.55), 1.6),
        # let there be light
        ("m:let", "glow", dict(x=0.0, z=0.85), 1.6), ("m:let+0.4", "glow", dict(s=1.8), 1.7), ("m:was-0.02", "glow", OFF, 0.04), ("m:was-0.02", "burst", dict(vis=1.0, s=0.4), 0.04), ("m:was", "burst", dict(s=1.25), 1.6), ("b3-0.1", "burst", dict(lit=0.0), 1.2), ("b3-0.1", "burst", dict(z=3.4, s=0.5), 1.6), ("b3+1.6", "burst", OFF, 0.04),
        # the sky, the land, the green
        *[(f"b3+{0.05 + 0.15 * i:.2f}", n, dict(x=a[0]), 1.9) for i, (n, a) in enumerate(CLOUDS.items())], ("m:land-0.15", "land", dict(z=0.04), 0.95), ("m:land+0.80", "land", dict(z=0.0), 0.3), ("m:green-0.1", "green", dict(s=1.0, z=0.16), 0.75),
        *[k for i, (n, a) in enumerate(PLANTS.items()) for k in pop(f"m:green+{0.18 + 0.13 * i:.2f}", n, a[4])],
        # sun, moon and stars
        ("b4", "sun", dict(z=6.4), 0.04), ("m:sun-0.35", "sun", dict(z=SUN[2] - 0.22), 0.6), ("m:sun+0.25", "sun", dict(z=SUN[2]), 0.25), ("m:moon-0.55", "sun", dict(z=-0.9), 0.6), ("m:moon-0.2", "moon", ON, 0.04), ("m:moon-0.15", "moon", dict(z=MOON[2] - 0.2), 0.5), ("m:moon+0.35", "moon", dict(z=MOON[2]), 0.22),
        *[(f"m:stars+{-0.15 + 0.28 * k:.2f}", f"stars{k}", ON, 0.04) for k in range(3)],
        # fish and birds
        *[(("b5"), f"stars{k}", OFF, 0.04) for k in range(3)], ("b5", "moon", OFF, 0.04), *world("b5", animals=False), *leap("b5+0.10", "fish1", -0.62, 0.10, -1.45), *ring("b5+0.18", "ring1", -0.56, -1.45), *leap("b5+0.75", "fish2", 0.62, -0.08, -1.62, h=0.36), *ring("b5+0.83", "ring2", 0.56, -1.62), *leap("b5+1.75", "fish3", -0.55, 0.15, -1.55, h=0.38), *ring("b5+1.83", "ring3", -0.50, -1.55),
        ("m:fish-0.35", "whale", dict(vis=1.0, z=-0.60, ry=-0.30), 0.04), ("m:fish-0.3", "whale", dict(z=0.16, ry=-0.10), 0.9), ("m:fish+0.45", "spout", dict(vis=1.0, sz=0.1, s=0.9), 0.04), ("m:fish+0.48", "spout", dict(sz=1.0), 0.35),
        *[(f"m:birds-0.35", n, OFF, 0.04) for n in ("whale", "spout", "ring1", "ring2", "ring3")], *[k for n in BIRDS for k in fly("m:birds-0.75", n)],
        # the animals
        *everyone_off("b6"), *pop("m:lions-0.75", "lion", 0.62), *hop("m:lions-0.05", "lion", h=0.07), ("m:lions-0.3", "lion", dict(rz=0.16), 0.15), ("m:lions-0.15", "lion", dict(rz=-0.16), 0.2), ("m:lions+0.05", "lion", dict(rz=0.0), 0.2),
        *pop("m:eles-0.22", "ele", 0.90), *hop("m:eles+0.30", "ele", h=0.07, d=0.42), *pop("m:gir-0.18", "gir", 0.95), ("m:gir+0.35", "gir", dict(rz=0.20), 0.4), ("m:gir+0.8", "gir", dict(rz=-0.05), 0.5), ("m:but-0.4", "pig1", dict(s=0.0), 0.04), ("m:but-0.4", "pig2", dict(s=0.0), 0.04), *pop("m:pigs-0.75", "pig1", 0.80), *pop("m:pigs-0.55", "pig2", 0.72), *[k for i in range(4) for k in hop(f"m:pigs+{0.05 + 0.40 * i:.2f}", "pig1", h=0.13)], *[k for i in range(4) for k in hop(f"m:pigs+{0.22 + 0.40 * i:.2f}", "pig2", h=0.13)],
        # it was good, but not finished
        *world("b7"), ("b7", "bird1", dict(vis=1.0, wave=0.0, x=1.05, y=1.74, z=1.00, face=-0.5), 0.04), ("b7", "bird2", dict(vis=1.0, wave=0.0, x=-1.26, y=1.24, z=0.485, face=0.4), 0.04), ("b7", "bird3", OFF, 0.04), *hop("m:good", "sheep1", h=0.09), *hop("m:good+0.15", "pig1"), *hop("m:good+0.3", "lion", h=0.07),
        ("m:but-0.4", "sheep1", dict(x=0.50, y=0.34, face=-2.3), 0.04), ("m:but-0.35", "pile", dict(vis=1.0, s=0.2), 0.04), ("m:but-0.3", "pile", dict(s=1.15), 0.5),
        # dust, shaped, and breath
        ("b8", "sheep1", dict(x=0.50, y=0.34, face=-2.3), 0.04), ("b8", "pig1", dict(s=0.0), 0.04), ("b8", "pig2", dict(s=0.0), 0.04), ("m:dust-0.45", "dust", dict(vis=1.0, z=0.30, s=0.55, sz=0.12, rz=0.0), 0.04), ("m:dust-0.4", "dust", dict(rz=11.0), 4.2), ("m:dust-0.4", "dust", dict(s=1.05, sz=1.0), 1.3),
        ("m:dust-0.2", "breath", dict(vis=1.0, s=1.2, x=0.15, y=0.95, z=1.35), 0.04), ("m:dust-0.1", "breath", dict(x=-0.65), 1.2), ("m:shaped-0.6", "bush", dict(vis=1.0, s=0.08), 0.04), ("m:shaped-0.55", "bush", dict(s=1.06), 0.55), ("m:shaped", "bush", dict(s=1.0), 0.2),
        ("m:shaped-0.1", "clayman", dict(s=1.0), 0.04), ("m:shaped-0.05", "clayman", dict(z=G), 1.75), ("m:shaped+0.4", "pile", dict(s=0.1), 0.9), ("m:shaped+1.1", "dust", dict(s=0.2, sz=0.2), 0.7), ("m:shaped+1.85", "dust", OFF, 0.04), ("m:shaped+1.3", "pile", OFF, 0.04), ("m:shaped", "breath", dict(x=0.25, z=1.45), 1.0), ("m:shaped+1.0", "breath", dict(x=0.12, y=0.72, z=1.62), 0.8),
        ("m:breathed", "breath", dict(x=-0.29, y=1.05, z=1.27, s=0.55), 0.95), ("m:breathed+0.9", "breath", dict(s=0.1), 0.25), ("m:breathed+1.1", "breath", OFF, 0.04), ("m:breathed+1.0", "clayman", dict(s=0.0), 0.04), ("m:breathed+1.0", "adam", dict(s=1.0, eyes=1.0, head=(0.10, 0, 0)), 0.04),
        ("m:opened+0.15", "adam", dict(eyes=0.0), 0.18), ("m:opened+0.35", "adam", dict(head=(-0.12, 0, 0), joy=0.6), 0.35), ("m:opened+0.85", "adam", dict(head=(0.0, 0, 0.45)), 0.35), ("m:opened+1.3", "adam", dict(head=(0.0, 0, -0.35), joy=1.0), 0.4),
        # man and woman
        ("b9", "eve", dict(s=1.0, face=-0.35, joy=0.8, head=(0, 0, -0.25)), 0.04), ("b9", "adam", dict(face=0.35, joy=0.8, head=(0, 0, 0.25)), 0.04), ("b9", "sheep1", dict(x=-0.26, y=0.34, face=0.2), 0.04), ("m:woman", "eve", dict(head=(-0.05, 0, 0.1), face=0.0, joy=1.0), 0.5), ("m:woman+0.2", "adam", dict(head=(-0.05, 0, 0.0), face=0.0, joy=1.0), 0.5), ("m:woman+1.2", "eve", dict(head=(0.12, 0, -0.1)), 0.4), ("m:woman+1.4", "adam", dict(head=(0.12, 0, 0.2)), 0.4),
        ("m:this-0.35", "pig1", dict(s=0.80), 0.04), ("m:this-0.35", "pig2", dict(s=0.72), 0.04), ("m:this-0.35", "adam", dict(head=(0, 0, 0)), 0.04), ("m:this-0.35", "eve", dict(head=(0, 0, 0)), 0.04), ("m:this-0.35", "whale", dict(x=0.62, y=-1.25, z=0.10, ry=-0.1, vis=1.0, s=0.8), 0.04), ("m:this-0.35", "spout", dict(x=0.88, y=-1.25, z=0.30, vis=1.0, s=0.75, sz=1.0), 0.04), *[(f"m:this+{0.1 + 0.4 * i:.2f}", "spout", dict(sz=0.82 if i % 2 == 0 else 1.05), 0.4) for i in range(14)],
        *[k for n in ("bird3",) for k in fly("m:this-0.9", n, d=3.6)], *leap("m:just-0.6", "fish1", -0.80, -0.25, -2.05), *ring("m:just-0.52", "ring1", -0.75, -2.05), ("m:very-1.0", "whale", OFF, 0.04), ("m:very-1.0", "spout", OFF, 0.04), *[k for j, n in enumerate(("sheep1", "pig1", "lion", "pig2", "sheep2", "ele", "gir")) for i in range(2) for k in hop(f"m:very+{0.06 * j + 0.42 * i:.2f}", n, h=0.09)], *[k for i in range(2) for k in hop(f"m:very+{0.30 + 0.42 * i:.2f}", "bird1", z=1.00, h=0.09)], ("m:very-0.1", "adam", dict(armL=(-2.6, 0.28), joy=1.0), 0.35), ("m:very+0.05", "eve", dict(armR=(-2.6, 0.45), joy=1.0), 0.35),
        # the seventh day
        *world("b10"), ("b10", "sun", dict(z=1.55, x=-0.55), 0.04), ("b10", "lion", dict(s=0.0), 0.04), ("b10", "lionz", dict(s=0.62), 0.04), ("b10", "bird3", dict(vis=1.0, wave=0.0, x=-0.775, y=0.34, z=0.685, face=0.25), 0.04), *[("b10", n, dict(vis=0.0), 0.04) for n in ("whale", "spout")], *[("b10", n, dict(z=G - q), 0.04) for n, q in (("sheep1", 0.105), ("sheep2", 0.105), ("pig1", 0.11), ("pig2", 0.10), ("ele", 0.0))], ("b10", "bird2", dict(z=0.38), 0.04),
        ("b10", "adam", dict(arms="down", face=0.12, head=(0.16, 0.10, 0), eyes=1.0, joy=0.5), 0.04), ("b10", "eve", dict(arms="down", face=-0.12, head=(0.16, -0.12, 0), eyes=1.0, joy=0.5), 0.04), ("b10+0.1", "sun", dict(z=1.25), 3.4),
        # the same God made you
        *world("b11", animals=False, plants=False, sun=False, land=False, clouds=False), *[("b11", n, dict(vis=0.0), 0.04) for n in ("bush", "bird1", "bird2", "bird3")], *[("b11", n, dict(s=0.0), 0.04) for n in ("adam", "eve", "lionz")], ("b11", "glow", dict(vis=1.0, s=1.0, x=-0.35, y=2.3, z=0.55), 0.04), ("b11+0.1", "glow", dict(x=0.0, z=0.85, s=1.8), 1.5), ("m:you-1.37", "glow", OFF, 0.04), ("m:you-1.37", "burst", dict(vis=1.0, lit=1.0, s=0.4, z=0.95), 0.04), ("m:you-1.35", "burst", dict(s=1.25), 1.2), ("m:you-0.12", "burst", OFF, 0.04),
        *world("m:you-0.12"), *[("m:you-0.12", n, dict(vis=1.0), 0.04) for n in ("bush", "bird1")], ("m:you-0.12", "sun", dict(x=SUN[0]), 0.04), ("m:you-0.12", "sheep1", dict(s=0.0), 0.04), ("m:you-0.12", "lil3", dict(s=0.0), 0.04), *[("m:you-0.12", n, dict(s=1.0, eyes=0.0, head=(0, 0, 0), joy=1.0), 0.04) for n in ("adam", "eve")],
        *pop("m:you-0.05", "pip", 0.62), ("m:you+0.5", "pip", dict(look=0.6), 0.4), ("m:purpose", "pip", dict(look=-0.5), 0.25), ("m:purpose+0.3", "pip", dict(look=0.5), 0.3), ("b12+0.4", "pip", dict(look=1.0, face=-0.05), 0.7), *[k for i in range(3) for k in hop(f"b12+{1.6 + 1.3 * i:.2f}", "pig1", h=0.10)], ("b12+0.8", "eve", dict(armR=(-2.5, 0.4)), 0.4), ("b12+1.0", "adam", dict(armL=(-2.5, 0.4)), 0.4),
    ],
    shots=[
        ("m:light0-0.35", (0.0, 1.30, 0.90), -90, 8, 7.0, 45, 0.10),
        ("m:god-0.7", (0.0, 0.6, 0.62), -90, 7, 6.0, 45, 0.10),
        ("b2", (0.0, 0.8, 0.62), -88, 6, 4.8, 45, 0.10),
        ("m:was-0.12", (0.0, 0.8, 0.72), -90, 6, 5.0, 45, 0.18),
        ("m:land-0.35", (0.0, 1.0, 1.15), -90, 6, 6.6, 45, -0.08),
        ("b4", (0.0, 1.35, 0.72), -90, 9, 6.8, 45, 0.10),
        ("b5", (0.0, 1.50, 1.50), -90, 4, 7.4, 45, 0.04),
        ("m:birds-0.35", (0.0, -1.0, 0.26), -88, 9, 4.1, 45, 0.08),
        ("b6", (0.0, 1.5, 1.72), -92, 3, 5.2, 45, 0.05),
        ("m:eles-0.24", (-0.84, 0.42, 0.55), -80, 6, 2.7, 48, 0.12),
        ("m:gir-0.20", (0.92, 1.30, 0.78), -98, 5, 3.6, 48, 0.10),
        ("m:pigs-0.9", (-0.90, 1.72, 1.22), -84, 1, 4.2, 48, 0.08),
        ("b7", (0.62, 0.45, 0.42), -94, 8, 2.4, 48, 0.10),
        ("m:but-0.4", (0.0, 1.20, 0.80), -90, 8, 6.4, 45, 0.06),
        ("b8", (-0.25, 1.10, 0.50), -90, 14, 3.4, 47, 0.18),
        ("m:shaped-0.1", (-0.25, 1.10, 0.62), -90, 12, 2.7, 48, 0.08),
        ("m:breathed-0.1", (-0.15, 1.10, 0.92), -90, 6, 2.9, 48, 0.08),
        ("b9", (-0.22, 1.12, 1.12), -90, 3, 2.1, 50, 0.08),
        ("m:this-0.35", (0.0, 1.10, 0.92), -90, 5, 3.4, 47, 0.10),
        ("m:very-1.0", (0.0, 1.15, 0.80), -80, 9, 7.4, 45, 0.08),
        ("b10", (0.0, 1.10, 0.80), -92, 7, 5.8, 45, 0.08),
        ("b11", (0.0, 1.05, 0.66), -90, 7, 5.0, 45, 0.08),
        ("m:you-0.12", (0.0, 0.8, 0.72), -90, 6, 5.0, 45, 0.12),
        ("b12", (0.04, 0.35, 0.62), -90, 5, 3.0, 48, 0.08),
        (None, (0.0, 0.7, 1.26), -90, 5, 5.0, 45, 0.08),
    ],
    sfx=[("m:animals+0.05", "puff.wav", 0.05), ("m:trees-0.05", "puff.wav", 0.05), ("m:sun0-0.05", "slide-down.wav", 0.05), ("m:land0+0.15", "splash.wav", 0.08), ("m:was-0.05", "power-up.wav", 0.05), ("m:was+0.1", "sparkle.wav", 0.12), ("m:land", "splash.wav", 0.12), ("m:green+0.1", "sparkle.wav", 0.09), ("m:sun-0.1", "boing.wav", 0.05), ("m:stars-0.1", "sparkle.wav", 0.10),
         ("b5+0.15", "splash.wav", 0.10), ("b5+1.0", "splash.wav", 0.08), ("m:fish", "splash.wav", 0.14), ("m:lions-0.72", "boing.wav", 0.05), ("m:eles-0.2", "boing.wav", 0.05), ("m:gir-0.16", "boing.wav", 0.05), ("m:pigs-0.7", "boing.wav", 0.05), ("m:breathed+0.9", "sparkle.wav", 0.13), ("m:very", "ding.wav", 0.10), ("m:very+0.1", "sparkle.wav", 0.10), ("m:you-1.4", "sparkle.wav", 0.10), ("m:you-0.05", "boing.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)

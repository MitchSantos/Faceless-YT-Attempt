"""Little Lamb Stories EP21: the baby in the basket (Exodus 2:1-10). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
OFF, ON = dict(vis=0.0), dict(vis=1.0)


def everyone(t, who, dur=0.04, **ch):
    return [(t, n, dict(ch), dur) for n in who]


REEDS = [(-0.72, 0.60, 0.80), (0.92, 0.62, 0.74), (-1.95, 0.52, 0.86), (-2.65, 0.62, 0.76), (1.95, 0.56, 0.84), (2.75, 0.62, 0.78), (-1.40, 2.05, 0.70), (0.30, 2.12, 0.66), (1.55, 2.02, 0.72), (-2.9, 2.05, 0.7)]
NILE = ("river", "palm1", "palm2", "palm3", "pyr1", "pyr2") + tuple(f"r{i}" for i in range(len(REEDS)))
BASKET = (("cradle", 0.0), ("coat", 0.0), ("baby", 0.03))


def boat(t, x, y, dur, bank=True):
    """The basket, its coat and the baby in it, set down on the water at (x, y)."""
    return [(t, n, dict(x=x, y=y, z=0.055 + dz), dur) for n, dz in BASKET]


def drift(t, x0, y0, until, x1, y1):
    return [(t, n, dict(x=x1, y=y1, z=0.055 + dz), until) for n, dz in BASKET]


def afloat(t, x, y, until, what=(("cradle", 0.0), ("coat", 0.0), ("lid", 0.19)), n=13, step=1.0):
    """Bobbing gently on the water."""
    return [(f"{t}+{step * i:.2f}", k, dict(z=0.055 + dz + (0.022 if i % 2 == 0 else 0.0), rx=0.05 if i % 2 == 0 else -0.05), step) for i in range(n) for k, dz in what if True]


def weave(t, n):
    """Her hands work over the rim, left and right in turn."""
    return [(f"{t}+{0.28 * i:.2f}", "mom", dict(armR=(-0.95 if i % 2 else -0.62, -0.25), armL=(-0.62 if i % 2 else -0.95, -0.25)), 0.28) for i in range(n)]


EP = dict(
    slug="moses", title="THE BABY IN THE BASKET", ref="Exodus 2",
    verse=["\u201cAnd she called his name Moses:", "and she said, Because I drew him", "out of the water.\u201d"],
    verse_ref="EXODUS 2:10 (KJV)",
    vo=dict(
        text=("She hid her baby in a basket... and left it on the river.\n"
              "She had to. The king of Egypt was afraid of God's people, and no baby boy was safe.\n"
              "For three months, she kept him hidden. But babies get louder every day.\n"
              "So she made a little basket, and sealed it so no water could get in. And she set it down gently, in the tall reeds.\n"
              "His big sister hid nearby... and watched.\n"
              "Then somebody came down to the river. The king's own daughter!\n"
              "She opened the basket. The baby was crying... and her heart melted.\n"
              "And his sister did something very brave. She ran right up to the princess. \"Shall I find someone to nurse him for you?\"\n"
              "\"Yes,\" said the princess. \"Go!\"\n"
              "And who did she bring back? His own mother.\n"
              "So the baby went home, and nobody had to hide him anymore. The princess named him Moses... and one day, he would lead God's people to freedom.\n"
              "Who watched over you when you were little?"),
        beats=["She hid", "She had", "For three", "So she", "His big", "Then somebody", "She opened", "And his sister", "\"Yes", "And who", "So the", "Who watched"],
        marks={"basket": "basket...", "river": "on the river", "king": "king of Egypt", "safe": "was safe", "three": "three months", "louder": "louder", "made": "made a little", "sealed": "sealed", "set": "set it down", "reeds": "tall reeds", "sister": "big sister", "watched": "and watched", "down": "came down", "daughter": "own daughter", "opened": "opened", "crying": "crying", "melted": "melted", "brave": "very brave", "ran": "She ran", "shall": "Shall I", "go": "Go!", "bring": "bring back", "mother": "own mother", "home": "went home", "hide": "to hide him", "moses": "named him Moses", "one": "one day", "free": "freedom"}),
    music=dict(sad="b1", resolve="b9"),
    endcard_at="b11-0.2",
    set=dict(road=False, hills=9, stones=8, sun=(2.7, 4.4, 2.7), trees=[], clear=[(-4.4, 4.4, -1.3, 2.9)]),
    cast=dict(
        mom=dict(preset="woman1", robe=(0.72, 0.50, 0.34), cloth=(0.90, 0.80, 0.62), x=-0.50, y=-0.05, face=PI2 - 0.55, sad=0.8, kneel=0.6),
        miriam=dict(preset="girl", robe=(0.78, 0.40, 0.42), x=-1.6, y=-0.1, face=0.4, s=0.0),
        pharaoh=dict(preset="king", robe=(0.95, 0.91, 0.82), cloth=(0.20, 0.34, 0.60), mantle=None, x=0.0, y=0.62, z=0.18, face=0.0, sad=0.4, s=0.0),
        sol1=dict(preset="soldier", x=-0.95, y=0.35, face=0.2, s=0.0), sol2=dict(preset="soldier", x=0.95, y=0.35, face=-0.2, s=0.0),
        prin=dict(preset="woman2", robe=(0.96, 0.93, 0.86), cloth=None, hair=(0.07, 0.05, 0.05), skin=(0.58, 0.38, 0.24), sash="gold", necklace="gold", x=3.3, y=-0.30, face=-PI2 + 0.3, s=0.0),
        maid1=dict(preset="woman3", robe=(0.60, 0.70, 0.68), cloth=None, hair=(0.09, 0.06, 0.05), x=3.9, y=-0.45, face=-PI2 + 0.3, s=0.0), maid2=dict(preset="woman1", robe=(0.84, 0.70, 0.44), cloth=None, hair=(0.09, 0.06, 0.05), x=4.4, y=-0.15, face=-PI2 + 0.3, s=0.0),
        kid=dict(preset="boy", robe=(0.95, 0.91, 0.82), hair=(0.10, 0.06, 0.04), sash="gold", x=0.42, y=-0.1, face=0.0, s=0.0),
        moses=dict(preset="shepherd", robe=(0.62, 0.42, 0.28), cloth=(0.86, 0.80, 0.70), beard_col=(0.80, 0.77, 0.72), x=0.0, y=-0.35, face=0.0, s=0.0),
        p1=dict(preset="man2", x=-0.95, y=0.55, face=0.2, s=0.0), p2=dict(preset="woman3", x=0.95, y=0.55, face=-0.2, s=0.0), p3=dict(preset="man3", x=-0.42, y=1.05, face=0.1, s=0.0), p4=dict(preset="woman2", x=0.45, y=1.05, face=-0.1, s=0.0), p5=dict(preset="girl", x=1.45, y=0.10, face=-0.3, s=0.0), p6=dict(preset="man1", x=-1.55, y=0.9, face=0.3, s=0.0),
        pip=dict(kind="pip", x=0.85, y=-1.05, face=-0.4, s=0.0),
    ),
    props=dict(
        river=dict(kind="river", x=0.0, y=1.35), **{f"r{i}": dict(kind="reeds", x=x, y=y, args=dict(h=h)) for i, (x, y, h) in enumerate(REEDS)}, hide=dict(kind="reeds", x=-1.50, y=-0.52, args=dict(count=8, r=0.30, h=0.66), vis=0.0),
        palm1=dict(kind="palm", x=-2.55, y=2.85), palm2=dict(kind="palm", x=2.25, y=2.95, s=1.1), palm3=dict(kind="palm", x=3.55, y=2.6, s=0.85), pyr1=dict(kind="pyramid", x=-0.75, y=3.65), pyr2=dict(kind="pyramid", x=1.12, y=3.95, s=0.75),
        hall=dict(kind="hall", x=0.0, y=0.10, vis=0.0), throne=dict(kind="throne", x=0.0, y=0.62, vis=0.0), home=dict(kind="house", x=0.55, y=1.40, s=1.5, vis=0.0),
        cradle=dict(kind="cradle", x=0.02, y=-0.10, z=0.13), coat=dict(kind="coat", x=0.02, y=-0.10, z=0.13), lid=dict(kind="cradlelid", x=0.02, y=-0.10, z=0.30, vis=0.0), baby=dict(kind="baby", x=0.02, y=-0.10, z=0.16, s=1.35),
        pot=dict(kind="pitchpot", x=0.62, y=-0.62, vis=0.0), circ=dict(kind="circlet", hold="prin.robe", x=0.0, y=0.025, z=1.135), rod=dict(kind="staff", hold="moses.R", vis=0.0),
    ),
    keys=[
        # the hook: she lets the basket go
        ("0", "mom", dict(arms=(-1.0, -0.05), lean=0.25, head=(0.15, 0, 0)), 0.04), *boat("0.15", 0.05, 0.62, 1.5, bank=False), ("1.5", "mom", dict(arms=(-0.7, -0.30), lean=0.05, head=(0, 0, 0)), 0.6), *boat("1.7", 0.22, 0.95, 0.75), *drift("m:river-0.55", 0.22, 0.95, "b1-0.02", 0.36, 1.45),
        # the king who was afraid
        *everyone("b1", NILE + ("cradle", "coat", "baby", "circ"), vis=0.0), *everyone("b1", ("hall", "throne"), vis=1.0), *everyone("b1", ("pharaoh", "sol1", "sol2"), s=1.0), ("b1", "mom", dict(s=0.0), 0.04), ("b1", "pharaoh", dict(kneel=0.55, armL=(-0.7, 0.1), armR=(-0.7, 0.1)), 0.04),
        ("m:king+0.2", "pharaoh", dict(head=(0, 0, 0.4)), 0.5), ("m:king+1.1", "pharaoh", dict(head=(0.05, 0, -0.4), sad=1.0), 0.6), ("m:safe-1.9", "sol1", dict(face=0.9), 0.4),
        # a soldier walks by; she holds her baby close
        *everyone("m:safe-0.9", ("hall", "throne"), vis=0.0), *everyone("m:safe-0.9", ("pharaoh", "sol2"), s=0.0), ("m:safe-0.9", "home", ON, 0.04), ("m:safe-0.9", "mom", dict(s=1.0, x=0.72, y=0.28, face=-0.35, kneel=0.0, lean=0.0, arms="hug", sad=1.0, head=(0.2, 0, 0)), 0.04),
        ("m:safe-0.9", "baby", dict(vis=1.0, hold="mom.robe", x=0.0, y=-0.36, z=0.50, s=1.35), 0.04), ("m:safe-0.9", "sol1", dict(x=-1.75, y=-0.35, face=PI2 - 0.2), 0.04), ("m:safe-0.85", "sol1", dict(x=-0.35), 2.2),
        # three months of hiding, and louder every day
        ("b2", "sol1", dict(s=0.0), 0.04), ("b2", "mom", dict(x=0.05, y=0.30, face=0.0, sad=0.2, joy=0.4), 0.04), *[(f"b2+{0.3 + 0.7 * i:.2f}", "mom", dict(face=0.22 if i % 2 else -0.22), 0.7) for i in range(5)],
        *[(f"m:louder-0.9+{0.16 * i:.2f}", "baby", dict(z=0.50 + (0.045 if i % 2 == 0 else 0.0), s=1.45 if i % 2 == 0 else 1.35), 0.16) for i in range(14)], ("m:louder-0.4", "mom", dict(sad=1.0, joy=0.0, head=(0.15, 0, 0.5)), 0.3), ("m:louder+0.4", "mom", dict(head=(0.15, 0, -0.5)), 0.5),
        # the basket: woven, sealed, and set in the reeds
        ("b3", "mom", dict(x=-0.05, y=0.10, face=0.0, kneel=0.7, sad=0.0, joy=0.2, lean=0.12, head=(0.35, 0, 0)), 0.04), ("b3", "baby", dict(hold=None, vis=1.0, x=-0.62, y=-0.22, z=0.0, rz=0.35, s=1.35), 0.04), *everyone("b3", ("cradle",), vis=1.0, x=-0.02, y=-0.42, z=0.072), ("b3", "coat", dict(vis=0.0, x=-0.02, y=-0.42, z=0.13), 0.04),
        *weave("b3+0.1", 7), ("m:sealed-0.6", "pot", ON, 0.04), ("m:sealed-0.6", "cradle", dict(z=0.13), 0.3), ("m:sealed-0.6", "coat", dict(vis=1.0, sz=0.02), 0.04), ("m:sealed-0.5", "coat", dict(sz=1.0), 1.8), ("m:sealed+1.6", "mom", dict(head=(0.0, 0, 0), joy=0.6), 0.4),
        *everyone("m:set-0.4", NILE, vis=1.0), *everyone("m:set-0.4", ("home", "pot"), vis=0.0), ("m:set-0.4", "mom", dict(x=-0.42, y=0.00, face=PI2 - 0.45, kneel=0.6, lean=0.25, arms=(-1.0, -0.05), head=(0.15, 0, 0), joy=0.0, sad=0.5), 0.04), *everyone("m:set-0.4", ("cradle", "coat"), x=0.12, y=0.02, z=0.42), ("m:set-0.4", "baby", dict(x=0.12, y=0.02, z=0.45, rz=0.0), 0.04),
        *boat("m:set-0.3", 0.18, 0.62, 1.2), ("m:set+0.9", "lid", dict(vis=1.0, x=0.18, y=0.62, z=0.62), 0.04), ("m:set+0.95", "lid", dict(z=0.245), 0.7), ("m:set+1.65", "baby", dict(vis=0.0), 0.04), ("m:set+1.3", "mom", dict(arms=(-0.7, -0.30), lean=0.0, sad=0.9), 0.6),
        *afloat("m:reeds-0.3", 0.18, 0.62, "b6-0.05"),
        # his big sister keeps watch
        ("b4", "mom", dict(s=0.0), 0.04), ("b4", "hide", ON, 0.04), ("b4", "miriam", dict(s=1.0, x=-1.50, y=-0.02, face=0.35, kneel=0.35), 0.04), ("m:sister+0.6", "miriam", dict(kneel=0.0, head=(-0.1, 0, 0.3)), 0.5), ("m:watched-0.5", "miriam", dict(face=PI2 - 0.35, head=(0, 0, 0), lean=0.15), 0.5),
        # the princess comes down to the river
        ("b5", "circ", ON, 0.04), *everyone("b5", ("prin", "maid1", "maid2"), s=1.0), ("b5", "prin", dict(x=2.75, y=-0.28), 0.04), ("b5", "maid1", dict(x=3.45, y=-0.48), 0.04), ("b5", "maid2", dict(x=4.05, y=-0.12), 0.04),
        ("b5+0.05", "prin", dict(x=1.02, y=-0.12), "m:daughter-0.4"), ("b5+0.05", "maid1", dict(x=1.72, y=-0.38), "m:daughter-0.3"), ("b5+0.05", "maid2", dict(x=2.35, y=-0.05), "m:daughter-0.2"), ("m:down+0.7", "miriam", dict(kneel=0.5, head=(0, 0, 0)), 0.3), ("m:daughter-0.1", "prin", dict(armR="point", joy=0.3), 0.4), ("m:daughter+0.3", "maid1", dict(head=(0, 0, 0.3)), 0.4),
        # she opens it
        ("b6", "miriam", dict(s=0.0), 0.04), ("b6", "hide", OFF, 0.04), *everyone("b6", ("cradle", "coat"), x=0.0, y=-0.42, z=0.13), ("b6", "lid", dict(x=0.0, y=-0.42, z=0.245), 0.04), ("b6", "baby", dict(vis=1.0, x=0.0, y=-0.42, z=0.13), 0.04), ("b6", "prin", dict(x=0.62, y=-0.28, face=-PI2 + 0.42, kneel=0.6, arms=(-0.85, -0.05), head=(0.2, 0, 0)), 0.04), ("b6", "maid1", dict(x=1.25, y=0.02, face=-PI2 + 0.6), 0.04), ("b6", "circ", dict(z=0.880, y=0.0), 0.04), ("b7", "circ", dict(z=1.135, y=0.025), 0.04), ("b6", "maid2", dict(x=-0.65, y=0.02, face=0.6), 0.04),
        ("m:opened-0.1", "lid", dict(z=0.62), 0.45), ("m:opened+0.35", "lid", dict(x=-0.52, y=-0.72, z=0.03), 0.5), ("m:opened+0.2", "prin", dict(arms=(-0.55, -0.1), lean=0.12), 0.4), *[(f"m:crying-0.9+{0.17 * i:.2f}", "baby", dict(z=0.16 + (0.03 if i % 2 == 0 else 0.0), rz=0.12 if i % 2 else -0.12), 0.17) for i in range(12)],
        ("m:crying+0.2", "prin", dict(sad=0.8, head=(0.25, 0, 0.25)), 0.5), ("m:melted-0.4", "prin", dict(sad=0.0, joy=0.8, arms="hug", head=(0.15, 0, -0.2)), 0.6), ("m:melted-0.2", "maid1", dict(joy=0.7), 0.4),
        # his sister is very brave
        ("b7", "prin", dict(x=1.05, y=-0.20, face=-PI2 + 0.35, kneel=0.0, arms="hug", head=(0.15, 0, 0)), 0.04), ("b7", "baby", dict(hold="prin.robe", x=0.0, y=-0.36, z=0.50, rz=0.0, s=1.35), 0.04), *everyone("b7", ("cradle", "coat", "lid"), vis=0.0), ("b7", "maid1", dict(x=1.72, y=0.0, face=-PI2 + 0.4), 0.04), ("b7", "maid2", dict(x=2.30, y=-0.25, face=-PI2 + 0.3), 0.04),
        ("b7", "hide", ON, 0.04), ("b7", "miriam", dict(s=1.0, x=-1.50, y=-0.02, face=0.5, kneel=0.35, lean=0.0), 0.04), ("m:brave-0.2", "miriam", dict(kneel=0.0, face=0.9), 0.4), ("m:brave+0.5", "miriam", dict(head=(-0.15, 0, 0)), 0.4),
        ("m:ran-0.25", "miriam", dict(x=0.20, y=-0.22, face=PI2 - 0.2, head=(-0.2, 0, 0)), 1.7), ("m:ran+0.6", "prin", dict(head=(0.3, 0, 0)), 0.4), ("m:shall-0.2", "miriam", dict(armL=(-1.0, 0.75), armR=(-0.6, 0.3), joy=0.5), 0.4), ("m:shall+1.5", "miriam", dict(arms="pray", head=(-0.3, 0, 0)), 0.4),
        ("b8+0.05", "prin", dict(head=(0.1, 0, 0), joy=1.0), 0.25), ("b8+0.35", "prin", dict(head=(0.35, 0, 0)), 0.25), ("b8+0.65", "prin", dict(head=(0.1, 0, 0)), 0.25), ("m:go-0.2", "prin", dict(armR=(-1.3, 0.3)), 0.3), ("m:go", "miriam", dict(joy=1.0, arms="up", head=(0, 0, 0)), 0.3), ("m:go+0.45", "miriam", dict(face=-PI2, arms="down"), 0.25), ("m:go+0.6", "miriam", dict(x=-2.4), 1.2),
        # and brings back his own mother
        ("b9", "hide", OFF, 0.04), ("b9", "prin", dict(armR=(-1.15, -0.32), head=(0, 0, 0)), 0.04), ("b9", "miriam", dict(x=-1.55, y=-0.32, face=PI2 - 0.3), 0.04), ("b9", "mom", dict(s=1.0, x=-2.15, y=-0.10, face=PI2 - 0.3, kneel=0.0, sad=0.6, joy=0.0, lean=0.0, arms="down", head=(0, 0, 0)), 0.04), ("b9+0.05", "miriam", dict(x=-0.42, y=-0.45), 1.7), ("b9+0.05", "mom", dict(x=0.25, y=-0.08), 2.1),
        ("m:mother-0.5", "mom", dict(arms=(-1.0, 0.0), sad=0.0, joy=1.0), 0.4), ("m:mother+0.15", "baby", dict(hold="mom.robe"), 0.0), ("m:mother+0.15", "mom", dict(arms="hug", head=(0.25, 0, 0)), 0.4), ("m:mother+0.15", "prin", dict(arms="down"), 0.4),
        # home, with nobody to hide from
        *everyone("b10", NILE, vis=0.0), ("b10", "home", ON, 0.04), *everyone("b10", ("prin", "maid1", "maid2"), s=0.0), ("b10", "circ", OFF, 0.04), ("b10", "mom", dict(x=0.05, y=0.10, face=-0.1, joy=1.0, head=(0.1, 0, 0)), 0.04), ("b10", "miriam", dict(x=-0.72, y=-0.15, face=0.5, arms="up", joy=1.0), 0.04), *[(f"b10+{0.1 + 0.3 * i:.2f}", "miriam", dict(z=0.08 if i % 2 == 0 else 0.0), 0.3) for i in range(8)],
        ("m:hide-0.9", "sol1", dict(s=1.0, x=2.0, y=-0.55, face=-PI2 + 0.2), 0.04), ("m:hide-0.85", "sol1", dict(x=0.98), 1.6), ("m:hide+0.6", "sol1", dict(face=-0.7, armR=(-2.4, 0.4)), 0.4), ("m:hide+0.3", "mom", dict(face=0.45), 0.4),
        ("m:moses-1.0", "home", OFF, 0.04), *everyone("m:moses-1.0", ("hall", "circ"), vis=1.0), *everyone("m:moses-1.0", ("mom", "miriam", "sol1"), s=0.0), ("m:moses-1.0", "baby", dict(vis=0.0), 0.04), ("m:moses-1.0", "prin", dict(s=1.0, x=-0.32, y=0.05, face=0.45, arms="down", armR=(-0.75, 0.35), head=(0.15, 0, 0), joy=1.0), 0.04), ("m:moses-1.0", "kid", dict(s=1.0, x=0.36, y=-0.05, face=-0.45, joy=1.0), 0.04), ("m:moses", "kid", dict(face=0.0, arms="hips", head=(-0.1, 0, 0)), 0.4),
        ("m:one-0.3", "hall", OFF, 0.04), ("m:one-0.3", "circ", OFF, 0.04), *everyone("m:one-0.3", ("prin", "kid"), s=0.0), *everyone("m:one-0.3", ("palm1", "palm2", "palm3", "pyr1", "pyr2", "rod"), vis=1.0), *everyone("m:one-0.3", ("moses", "p1", "p2", "p3", "p4", "p5", "p6"), s=1.0, joy=0.6), ("m:one-0.3", "moses", dict(armR=(-0.9, 0.35)), 0.04), ("m:free-1.0", "moses", dict(armR=(-2.3, 0.55), joy=1.0), 0.6),
        *[(f"m:free-0.6+{0.08 * i:.2f}", n, dict(arms="up", joy=1.0), 0.4) for i, n in enumerate(("p1", "p2", "p3", "p4", "p5", "p6"))],
        ("b11", "pip", dict(s=0.62), 0.04), ("b11+0.5", "pip", dict(look=1.0, face=-0.2), 0.8),
    ],
    shots=[
        ("m:river-0.6", (-0.10, 0.10, 0.52), -88, 9, 3.0, 47, 0.05),
        ("b1", (0.20, 1.1, 0.40), -90, 12, 4.6, 45, 0.06),
        ("m:safe-0.9", (0.0, 0.45, 0.98), -90, 5, 5.0, 46, 0.08),
        ("b2", (0.10, 0.1, 0.78), -90, 5, 4.3, 46, 0.05),
        ("m:louder-0.5", (0.05, 0.2, 0.76), -90, 5, 3.4, 47, 0.06),
        ("b3", "@mom|baby", -90, 6, 2.4, 50, 0.08),
        ("m:set-0.4", (-0.16, -0.15, 0.42), -90, 18, 3.3, 47, 0.06),
        ("m:reeds-0.35", (-0.10, 0.15, 0.55), -88, 11, 3.4, 47, 0.04),
        ("b4", (0.18, 0.62, 0.36), -90, 14, 2.9, 46, 0.08),
        ("m:watched-0.55", (-1.50, -0.05, 0.55), -90, 5, 2.4, 50, 0.06),
        ("b5", (-0.62, 0.35, 0.50), -88, 12, 5.0, 45, 0.05),
        ("b6", (0.95, 0.15, 0.66), -90, 8, 4.8, 45, 0.05),
        ("m:crying-0.7", (0.28, -0.32, 0.50), -90, 14, 3.1, 47, 0.05),
        ("m:melted-0.55", "@baby", -90, 24, 1.7, 52, 0.08),
        ("b7", (0.36, -0.3, 0.52), -90, 9, 3.2, 47, 0.06),
        ("m:ran-0.3", (-1.40, -0.05, 0.52), -90, 6, 2.7, 48, 0.06),
        ("m:shall-0.35", (0.35, -0.1, 0.66), -90, 7, 4.3, 46, 0.05),
        ("b8", (0.62, -0.2, 0.66), -90, 5, 3.5, 47, 0.05),
        ("b9", (0.35, -0.2, 0.68), -90, 6, 3.8, 46, 0.05),
        ("m:mother-0.55", (0.16, -0.2, 0.68), -90, 6, 5.5, 45, 0.05),
        ("b10", (0.66, -0.15, 0.74), -90, 5, 3.4, 47, 0.05),
        ("m:hide-0.9", (-0.18, 0.05, 0.66), -90, 5, 3.6, 47, 0.05),
        ("m:moses-1.0", (0.30, 0.0, 0.72), -90, 6, 4.4, 46, 0.05),
        ("m:one-0.3", (0.02, 0.0, 0.78), -90, 5, 3.6, 47, 0.05),
        ("b11", (0.0, 0.2, 0.88), -90, 6, 5.0, 45, 0.07),
        (None, "@pip", -92, 6, 2.5, 60, 0.12),
    ],
    tags=[("m:three", "m:louder-0.6", "mom", "3 MONTHS OF HIDING"), ("m:moses-0.1", "m:one-0.4", "kid", "MOSES")],
    sfx=[("m:melted-0.3", "sparkle.wav", 0.10), ("m:mother+0.1", "ding.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

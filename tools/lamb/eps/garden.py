"""Little Lamb Stories EP64: she thought he was the gardener (John 20:1-18). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(tomb=("cave", "stoneR", "li1", "li2", "olvA"), garden=("olvA", "olvB", "li1", "li2", "li3", "li4", "stoneR"), inside=("room",), town=("h1", "h2"), hall=("hall", "throne"), court=("court",), out=())
WHO = ("mary", "jesus", "gard", "peter", "king", "pr1", "pr2", "pr3", "pip")
THINGS = ("lampn", "cloth", "crown", "gleam", "sunb", "hat", "tool", "starsk", "inl", "moonl", "basket")
place = places(SETS, WHO, THINGS)


def tomb(t, dark=0.0):
    return (thing(t, "cave", 0.15, 1.05, 0.0, 1.0) + thing(t, "stoneR", 1.28, 0.62, 0.10, 1.0) + thing(t, "li1", -1.05, 0.42) + thing(t, "li2", 1.05, -0.15, 0.6) + thing(t, "olvA", -1.75, 1.6, 0.0, 1.1)
            + ([(t, "moonl", dict(vis=1.0, lit=dark), 0.04)] if dark else []))


def garden(t):
    return (thing(t, "olvA", -1.35, 1.7, 0.0, 1.25) + thing(t, "olvB", 1.45, 2.1, 0.7, 1.35) + thing(t, "li1", -0.95, 0.75) + thing(t, "li2", 1.02, 0.65, 0.6) + thing(t, "li3", 0.35, 1.45, 1.4) + thing(t, "li4", -0.35, 1.25, 2.2) + thing(t, "stoneR", 1.70, 1.35, 0.3, 0.95))


EP = dict(
    slug="garden", title="NOT THE GARDENER", ref="John 20",
    verse=["\u201cJesus saith unto her,", "Mary.\u201d"],
    verse_ref="JOHN 20:16 (KJV)",
    vo=dict(
        text=("She was talking to Jesus. And she thought he was the gardener.\n"
              "It was early. It was still dark. Mary Magdalene came to the tomb. And the big stone... was rolled away.\n"
              "She ran to get Peter. He looked inside. There was nothing there but folded cloth. So he went home.\n"
              "But Mary stayed. She stood outside, crying.\n"
              "And a man asked her, \"Why are you crying? Who are you looking for?\"\n"
              "\"Sir, if you took him somewhere, please... just tell me where.\"\n"
              "And he said one word. \"Mary.\"\n"
              "And she knew. He was alive!\n"
              "He could have gone to the king. Or to the priests. But the first person he went to... was the one who stayed, and cried.\n"
              "And he knew her name. He knows yours, too. What would you say back?"),
        beats=["She was talking to", "It was early. It", "She ran to get", "But Mary stayed. She", "And a man asked", "\"Sir, if you took", "And he said one", "And she knew. He", "He could have gone", "And he knew her"],
        marks={"thought": "And she thought", "gard": "the gardener", "mary": "Mary Magd", "stone": "And the big", "rolled": "was rolled", "looked": "He looked", "nothing": "There was nothing", "home": "So he went", "stood": "She stood", "why": "Why are", "who": "Who are", "please": "please...", "word": "one word", "name": "Mary.", "alive": "He was alive", "priests": "Or to the", "first": "But the first", "was": "was the one", "cried": "and cried", "yours": "He knows", "what": "What would"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:name"),
    endcard_at="m:what-0.1",
    push=False, hands=False,
    mood=[("0", "firstlight", 0.04), ("b1-0.10", "night", 0.04), ("m:stone-0.12", "night", 0.04), ("b2-0.10", "night", 0.04), ("b3-0.10", "dusk", 0.04), ("b4-0.10", "dusk", 0.04), ("m:word-0.4", "dusk", 0.04), ("m:name+0.35", "firstlight", 1.4), ("b8-0.10", "story", 0.04), ("m:was-0.12", "firstlight", 0.04), ("b9-0.10", "firstlight", 0.04), ("m:what-0.12", "morning", 0.04)],
    tags=[("m:mary+0.1", "m:stone-0.15", "mary", "MARY MAGDALENE", 54), ("m:gard-0.15", "b1-0.15", "gard", "THE GARDENER?", 56)],
    clip_ok=[(n, "*") for n in THINGS + ("cave", "stoneR", "li1", "li2", "li3", "li4", "olvA", "olvB", "room", "hall", "throne", "court", "h1", "h2")],
    set=dict(road=False, hills=8, stones=8, trees=[(-3.6, 2.9, 0.9), (3.6, 3.0, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.8, 2.8, -3.0, 4.0)]),
    cast=dict(
        mary=dict(preset="woman2", robe=(0.56, 0.32, 0.40), cloth=(0.90, 0.80, 0.70), brows=True, s=0.0), jesus=dict(preset="jesus", s=0.0), gard=dict(preset="jesus", robe=(0.52, 0.56, 0.36), sash=(0.42, 0.28, 0.16), s=0.0), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True, s=0.0),
        king=dict(preset="king", s=0.0), pr1=dict(preset="elder", robe=(0.90, 0.88, 0.82), cloth=(0.30, 0.38, 0.62), s=0.0), pr2=dict(preset="elder", robe=(0.86, 0.80, 0.68), cloth=(0.62, 0.22, 0.24), s=0.0), pr3=dict(preset="elder", robe=(0.88, 0.86, 0.80), cloth=(0.30, 0.46, 0.44), s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        cave=dict(kind="cavemouth", vis=0.0), stoneR=dict(kind="rollstone", vis=0.0, args=dict(r=0.72)), **{f"li{i}": dict(kind="lilies", vis=0.0) for i in (1, 2, 3, 4)}, olvA=dict(kind="olive", vis=0.0), olvB=dict(kind="olive", vis=0.0),
        room=dict(kind="tombroom", vis=0.0), hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", x=0.0, y=0.88, vis=0.0), court=dict(kind="court", x=0.0, y=0.9, vis=0.0), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0),
        lampn=dict(kind="torch", vis=0.0, args=dict(power=7.0)), cloth=dict(kind="folded", vis=0.0), crown=dict(kind="crown", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), sunb=dict(kind="sunball", vis=0.0, args=dict(r=0.40)), hat=dict(kind="strawhat", vis=0.0), tool=dict(kind="spade", vis=0.0), starsk=dict(kind="stars", vis=0.0), basket=dict(kind="openbasket", vis=0.0),
        inl=dict(kind="glow", x=-0.4, y=-0.9, z=1.35, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.5)), moonl=dict(kind="glow", x=-0.6, y=-2.4, z=2.1, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.9)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=12.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # she was talking to Jesus
        *place("0", "garden", "mary", "jesus"), *garden("0"), *who("0", "mary", -0.42, -0.40, PI2 - 0.75, sad=0.9, arms=(-0.9, -0.10), head=(0.10, 0, 0)), *who("0", "jesus", 0.44, -0.20, -PI2 + 0.70, joy=0.4), ("0.3", "mary", dict(armL=(-1.2, 0.35)), 0.3), ("1.0", "mary", dict(head=(0.15, 0.10, 0)), 0.3),
        *place("m:thought-0.12", "garden", "mary"), *garden("m:thought-0.12"), *who("m:thought-0.12", "mary", 0.0, -0.45, 0.35, sad=0.7, armR=(-1.95, -0.45), head=(0.05, 0.10, 0)),
        *place("m:gard-0.30", "garden", "gard", things=("hat", "tool", "basket")), *garden("m:gard-0.30"), *who("m:gard-0.30", "gard", 0.0, -0.35, 0.0, joy=0.5, armR=(-0.75, 0.25)), *thing("m:gard-0.30", "hat", 0.0, 0.0, 0.0, 1.0, 1.15, hold="gard.robe"), *held("m:gard-0.30", "tool", "gard.R", 0.0, -0.03, 0.0, 1.0), *thing("m:gard-0.30", "basket", -0.58, -0.55, 0.0, 1.0), ("m:gard+0.1", "gard", dict(armL=(-2.4, 0.45)), 0.25),
        # early, and dark
        *place("b1-0.10", "garden", "mary", things=("lampn", "starsk", "moonl")), *garden("b1-0.10"), *thing("b1-0.10", "starsk", 0.0, 4.4), ("b1-0.10", "moonl", dict(vis=1.0, lit=0.6), 0.04), *who("b1-0.10", "mary", -0.10, 0.85, 0.10, sad=0.7, armL=(-1.9, 0.30)), *held("b1-0.10", "lampn", "mary.L", 0.0, 0.0, 0.04, 0.80), ("b1-0.05", "mary", dict(y=-0.40), 5.0), *[(f"b1+{0.0 + 0.32 * i:.2f}", "mary", dict(z=0.035 if i % 2 == 0 else 0.0), 0.31) for i in range(15)],
        *place("m:stone-0.12", "tomb", "mary", things=("lampn", "starsk", "moonl")), *tomb("m:stone-0.12", 0.8), *thing("m:stone-0.12", "starsk", 0.0, 4.4), *who("m:stone-0.12", "mary", -0.34, -0.50, PI - 0.55, s=0.86, armR=(-1.9, 0.30)), *held("m:stone-0.12", "lampn", "mary.R", 0.0, 0.0, 0.04, 0.80), ("m:rolled+0.0", "mary", dict(armL=(-2.1, -0.40), head=(-0.05, 0, 0)), 0.3), *hop("m:rolled+0.0", "mary", 1, 0.07, 0.12),
        # Peter
        *place("b2-0.10", "town", "mary", "peter", things=("starsk", "moonl")), *thing("b2-0.10", "h1", -1.05, 1.55, 0.1, 1.15), *thing("b2-0.10", "h2", 1.10, 1.60, -0.1, 1.15), *thing("b2-0.10", "starsk", 0.0, 4.4), ("b2-0.10", "moonl", dict(vis=1.0, lit=1.2), 0.04), *who("b2-0.10", "mary", -1.15, -0.35, PI2 - 0.4, lean=-0.12, arms=(-0.9, 0.35), sad=0.7), ("b2-0.05", "mary", dict(x=-0.28), 0.95), *[(f"b2+{-0.03 + 0.17 * i:.2f}", "mary", dict(z=0.09 if i % 2 == 0 else 0.0), 0.16) for i in range(6)], *who("b2-0.10", "peter", 0.52, -0.25, -PI2 + 0.5), ("b2+0.95", "mary", dict(armL=(-2.2, 0.75), lean=0.0), 0.25), ("b2+1.15", "peter", dict(arms=(-1.9, -0.45)), 0.25),
        *place("m:looked-0.12", "inside", "peter", things=("cloth", "inl")), *thing("m:looked-0.12", "room", 0.0, 0.0), ("m:looked-0.12", "inl", dict(vis=1.0, lit=1.0), 0.04), *thing("m:looked-0.12", "cloth", 0.05, 0.22, 0.0, 1.25, 0.47), *who("m:looked-0.12", "peter", -0.50, -0.30, PI2 - 0.4, head=(0.15, 0, 0)), ("m:looked+0.3", "peter", dict(head=(0.15, 0, 0.5)), 0.4), ("m:looked+0.9", "peter", dict(head=(0.15, 0, -0.6)), 0.5),
        *place("m:nothing-0.12", "inside", things=("cloth", "inl")), *thing("m:nothing-0.12", "room", 0.0, 0.0), ("m:nothing-0.12", "inl", dict(vis=1.0, lit=0.9), 0.04), *thing("m:nothing-0.12", "cloth", 0.05, 0.22, 0.0, 1.25, 0.47),
        *place("m:home-0.12", "tomb", "peter", "mary", things=("moonl",)), *tomb("m:home-0.12", 1.0), *who("m:home-0.12", "mary", -0.38, -0.35, 0.15, sad=1.0, arms=(-1.1, -0.35)), *who("m:home-0.12", "peter", 0.42, -0.55, PI2 - 0.2, sad=0.6, head=(0.30, 0, 0)), ("m:home-0.05", "peter", dict(x=1.35), 1.9), *[(f"m:home+{0.0 + 0.27 * i:.2f}", "peter", dict(z=0.035 if i % 2 == 0 else 0.0), 0.26) for i in range(7)], ("m:home+0.4", "mary", dict(head=(0, 0, 0.7)), 0.4),
        # but Mary stayed
        *place("b3-0.10", "tomb", "mary"), *tomb("b3-0.10"), *who("b3-0.10", "mary", -0.05, -0.35, 0.15, sad=1.0, arms=(-1.1, -0.35), head=(0.15, 0, 0)), ("m:stood+0.3", "mary", dict(eyes=1.0, arms=(-2.0, -0.50), head=(0.35, 0, 0)), 0.5), *[(f"m:stood+{0.95 + 0.14 * i:.2f}", "mary", dict(head=(0.40 if i % 2 == 0 else 0.32, 0, 0)), 0.13) for i in range(8)],
        # why are you crying?
        *place("b4-0.10", "garden", "mary", "jesus"), *garden("b4-0.10"), *who("b4-0.10", "mary", -0.34, -0.62, -0.15, sad=1.0, eyes=1.0, arms=(-2.0, -0.50), head=(0.30, 0, 0)), *who("b4-0.10", "jesus", 0.40, 0.75, -0.25, joy=0.2), ("m:why-0.15", "jesus", dict(armL=(-1.1, 0.45), head=(0.05, 0.08, -0.2)), 0.35), ("m:why+0.3", "mary", dict(eyes=0.0, head=(0.10, 0, 0.35), arms=(-1.1, -0.35)), 0.4), ("m:who-0.1", "jesus", dict(armR=(-1.1, 0.45)), 0.35),
        # sir, if you took him
        *place("b5-0.10", "garden", "mary", "jesus"), *garden("b5-0.10"), *who("b5-0.10", "mary", 0.0, -0.55, -0.10, sad=1.0, armL=(-1.2, 0.50), head=(0.10, 0, 0.35)), *who("b5-0.10", "jesus", 0.85, 0.95, -0.45), ("m:please-0.15", "mary", dict(arms=(-1.35, -0.42), head=(0.05, 0.12, 0)), 0.35), ("m:please+1.1", "mary", dict(head=(0.32, 0, 0), eyes=0.7), 0.5),
        # one word
        *place("m:word-0.45", "garden", "jesus", things=("gleam",)), *garden("m:word-0.45"), *who("m:word-0.45", "jesus", 0.0, -0.40, -0.20, joy=0.5, head=(0.05, 0, 0)), *thing("m:word-0.45", "gleam", 0.0, 0.2, 0.0, 0.9, 1.3, lit=0.15), ("m:name-0.25", "jesus", dict(joy=1.0, head=(0.05, 0.10, 0), armL=(-0.9, 0.35)), 0.4), ("m:name+0.1", "gleam", dict(lit=0.9), 0.9),
        *place("m:name+0.62", "garden", "mary"), *garden("m:name+0.62"), *who("m:name+0.62", "mary", 0.0, -0.50, -0.30, sad=0.8, arms=(-1.35, -0.42), head=(0.25, 0, 0)), ("m:name+0.80", "mary", dict(head=(-0.05, 0, 0.3), sad=0.0), 0.12),
        # and she knew
        ("b7-0.10", "mary", dict(face=0.55, head=(-0.05, 0, 0.4), arms=(-1.9, -0.45), joy=1.0), 0.35),
        *place("m:alive-0.12", "garden", "mary", "jesus", things=("gleam", "sunb")), *garden("m:alive-0.12"), *thing("m:alive-0.12", "sunb", 0.0, 3.9, 0.0, 1.0, 1.95), *who("m:alive-0.12", "mary", -0.50, -0.35, PI2 - 0.5, joy=1.0, arms=(-2.3, 0.50)), *who("m:alive-0.12", "jesus", 0.50, -0.25, -PI2 + 0.55, joy=1.0, arms=(-1.1, 0.65)), *thing("m:alive-0.12", "gleam", 0.2, 0.2, 0.0, 1.5, 1.5, lit=0.9), *hop("m:alive-0.05", "mary", 4, 0.10, 0.14),
        # the king, the priests, Mary
        *place("b8-0.10", "hall", "king", things=("crown",)), *who("b8-0.10", "king", 0.0, 0.93, 0.0, proud=0.6, kneel=0.62, z=0.18, arms=(-0.55, 0.15)), *thing("b8-0.10", "crown", 0.0, 0.05, 0.0, 1.0, 1.235 - 0.433 * 0.62, hold="king.robe"),
        *place("m:priests-0.12", "court", "pr1", "pr2", "pr3"), *who("m:priests-0.12", "pr1", -0.02, -0.42, 0.0, proud=0.6, arms=(-1.05, -0.45)), *who("m:priests-0.12", "pr2", -0.70, 0.05, 0.3, proud=0.6), *who("m:priests-0.12", "pr3", 0.68, 0.05, -0.3, proud=0.6),
        *place("m:first-0.12", "garden", "jesus", things=("sunb",)), *garden("m:first-0.12"), *thing("m:first-0.12", "sunb", 0.0, 3.9, 0.0, 1.0, 1.95), *who("m:first-0.12", "jesus", 0.55, 0.65, -PI2 + 0.35, joy=0.5), ("m:first-0.05", "jesus", dict(x=-0.25), 2.4), *[(f"m:first+{0.0 + 0.28 * i:.2f}", "jesus", dict(z=0.04 if i % 2 == 0 else 0.0), 0.27) for i in range(8)],
        *place("m:was-0.12", "tomb", "mary"), *tomb("m:was-0.12"), *who("m:was-0.12", "mary", -0.05, -0.35, 0.15, sad=0.8, arms=(-1.1, -0.35), head=(0.15, 0, 0)), ("m:cried-0.1", "mary", dict(eyes=1.0, arms=(-2.0, -0.50), head=(0.32, 0, 0)), 0.4),
        # he knew her name
        *place("b9-0.10", "garden", "mary", "jesus", things=("sunb", "gleam")), *garden("b9-0.10"), *thing("b9-0.10", "sunb", 0.0, 3.9, 0.0, 1.0, 1.95), *who("b9-0.10", "mary", -0.46, -0.35, PI2 - 0.6, joy=1.0, arms=(-1.35, -0.42)), *who("b9-0.10", "jesus", 0.46, -0.28, -PI2 + 0.65, joy=0.9, armR=(-1.1, 0.30)), *thing("b9-0.10", "gleam", 0.0, 0.2, 0.0, 1.2, 1.5, lit=0.5), ("m:yours-0.2", "jesus", dict(face=0.0, head=(0.02, 0.06, 0)), 0.5), ("m:yours+0.4", "jesus", dict(armL=(-1.2, 0.45), armR=(-0.4, 0.2)), 0.4),
        *place("m:what-0.12", "garden", "pip"), *garden("m:what-0.12"), *pip("m:what-0.12", 0.08, -0.45, -0.50, s=0.76), ("m:what+0.3", "pip", dict(face=0.05, look=0.25), 0.3), *hop("m:what+0.8", "pip", 3, 0.07, 0.13),
    ],
    shots=[
        ("m:thought-0.12", (0.0, 0.0, 0.88), -90, 4, 4.4, 45, 0.10),
        ("m:gard-0.30", (0.0, -0.4, 0.98), -90, 3, 2.8, 46, 0.06),
        ("b1-0.10", (0.0, -0.2, 0.86), -90, 4, 4.0, 45, 0.08),
        ("m:stone-0.12", (0.0, 0.1, 0.88), -90, 5, 4.6, 45, 0.10),
        ("b2-0.10", (0.20, 0.5, 0.92), -90, 4, 5.6, 45, 0.16),
        ("m:looked-0.12", (0.0, -0.1, 0.86), -90, 5, 4.4, 45, 0.06),
        ("m:nothing-0.12", (0.0, 0.0, 0.82), -90, 6, 4.4, 45, 0.08),
        ("m:home-0.12", (0.06, 0.2, 0.58), -90, 14, 2.6, 46, 0.14),
        ("b3-0.10", (0.10, 0.0, 0.84), -90, 5, 4.6, 45, 0.06),
        ("b4-0.10", (0.0, -0.2, 0.90), -90, 4, 4.0, 45, 0.18),
        ("b5-0.10", (0.0, 0.0, 0.92), -90, 5, 4.2, 45, 0.10),
        ("m:word-0.45", (0.12, -0.4, 0.94), -90, 4, 3.4, 45, 0.14),
        ("m:name+0.62", (0.0, -0.4, 0.98), -90, 3, 3.0, 46, 0.14),
        ("m:alive-0.12", (0.0, -0.4, 0.98), -90, 3, 2.7, 46, 0.12),
        ("b8-0.10", (0.0, 0.0, 0.92), -90, 3, 4.5, 45, 0.08),
        ("m:priests-0.12", (0.0, 0.5, 0.96), -90, 3, 4.6, 45, 0.10),
        ("m:first-0.12", (0.0, 0.0, 0.92), -90, 3, 4.2, 45, 0.10),
        ("m:was-0.12", (0.0, 0.2, 0.90), -90, 4, 4.4, 45, 0.08),
        ("b9-0.10", (0.0, -0.2, 0.90), -90, 4, 3.8, 45, 0.16),
        ("m:what-0.12", (0.0, -0.2, 0.90), -90, 4, 3.9, 45, 0.12),
        (None, (0.0, -0.4, 0.52), -90, 7, 3.5, 45, 0.08),
    ],
    sfx=[("m:rolled+0.0", "clonk_big.wav", 0.05), ("m:name+0.05", "sparkle.wav", 0.13), ("m:alive-0.05", "ding.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

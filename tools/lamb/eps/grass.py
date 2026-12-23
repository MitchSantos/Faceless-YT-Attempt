"""Little Lamb Stories EP54: the king who ate grass (Daniel 4:27-37). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(city=("zig", "h1", "h2", "h3", "pa", "pb"), hall=("hall", "throne"), field=("ox", "gA", "gB", "gC", "ox2"), plain=("hall",))
WHO = ("king", "daniel", "w1", "w2", "w3", "beggar", "g1", "g2", "pip")
THINGS = ("crown", "hair", "clL", "clR", "b1", "b2", "b3", "blade", "bowl", "scroll", "gleam", "sky", "zz")
place = places(SETS, WHO, THINGS)
KY = 0.88                                    # the throne
CRAWL = dict(kneel=0.85, lean=-0.95, armL=(-0.75, 0.12), armR=(-0.75, 0.12), head=(-0.55, 0, 0))


def city(t):
    return thing(t, "zig", 0.15, 3.35, 0.0, 1.55) + thing(t, "h1", -1.45, 2.05, 0.1, 0.9) + thing(t, "h2", 1.50, 2.15, -0.15, 0.95) + thing(t, "h3", -2.5, 2.7, 0.0, 1.1) + thing(t, "pa", -0.80, 2.35, 0.0, 0.75) + thing(t, "pb", 0.98, 2.60, 1.0, 0.85)


def field(t, ox=(0.92, 0.75, 0.55), two=True):
    return thing(t, "ox", ox[0], ox[1], ox[2], 0.95) + thing(t, "ox2", -1.55, 1.75, -0.7, 0.85, vis=1.0 if two else 0.0) + thing(t, "gA", 0.05, -0.62, 0.0, 1.0) + thing(t, "gB", -1.05, 0.45, 1.0, 0.9) + thing(t, "gC", 1.35, -0.25, 2.0, 0.85)


def king(t, seat=True, x=0.0, y=0.0, face=0.0, **ch):
    """With his crown: on the throne, or standing."""
    q = dict(kneel=0.62, z=0.18, arms=(-0.95, 0.12)) if seat else {}
    return who(t, "king", 0.0 if seat else x, KY + 0.05 if seat else y, face, **{**q, **ch}) + thing(t, "crown", 0.0, 0.0)


def wild(t, look=1.0, claws=1.0):
    """look = how long the hair is, claws = how long the nails are."""
    return thing(t, "hair", 0.0, 0.0, look=look) + thing(t, "clL", 0.0, 0.0, look=claws) + thing(t, "clR", 0.0, 0.0, look=claws)


def machinery(st, t):
    """What sits on his head moves with his head; what grows on his hands moves with his hands."""
    V, M = stage.Vector, stage.Matrix
    k = st.A["king"]
    on = st.state["king"]["s"] >= 0.1
    H = k["head"].matrix_world
    for n, z in (("hair", 0.12), ("crown", 0.255)):
        c, r = st.state[n], st.A[n]["root"]
        if c["vis"] < 0.5 or c["z"] > 0.01:           # a crown that lies or flies somewhere by itself
            continue
        up = c["look"] if n == "hair" else 1.0
        r.matrix_world = H @ M.Translation((0, 0.0, z + (0.075 if n == "crown" and st.state["hair"]["vis"] >= 0.5 else 0.0))) @ M.Diagonal(((1.0, 1.0, 0.45 + 0.55 * up, 1.0) if n == "hair" else (1.30, 1.30, 1.15, 1.0) if st.state["hair"]["vis"] >= 0.5 else (1.0, 1.0, 1.0, 1.0))) if on else M.Scale(0.0001, 4)
    for n, s in (("clL", "L"), ("clR", "R")):
        c = st.state[n]
        if c["vis"] >= 0.5 and on:
            st.A[n]["root"].matrix_world = k["sh"][s].matrix_world @ M.Translation((0, 0, -0.325)) @ M.Scale(max(0.001, c["look"]), 4)


EP = dict(
    slug="grass", title="THE KING WHO ATE GRASS", ref="Daniel 4",
    verse=["\u201c\u2026those that walk", "in pride he is able", "to abase.\u201d"],
    verse_ref="DANIEL 4:37 (KJV)",
    vo=dict(
        text=("A king bragged about his city. And in the same hour, he was eating grass.\n"
              "His name was Nebuchadnezzar. He looked out over Babylon, and he said, \"Look what I built! All by myself!\"\n"
              "Daniel had warned him, a whole year before. \"Be kind to the poor. And stop being so proud.\" He didn't listen.\n"
              "The words were still in his mouth... and his mind was gone. He started living like an ox.\n"
              "He slept in the fields. He ate grass. His hair grew like feathers. And his nails grew like claws.\n"
              "Until one day, he did something new. He stopped looking down. And he looked up.\n"
              "And his mind came back! And his kingdom, too!\n"
              "And the proudest king in the world wrote a letter to everybody, and told on himself. He said, God is able to bring down the proud.\n"
              "So... when was the last time you looked up?"),
        beats=["A king", "His name", "Daniel had", "The words", "He slept", "Until one", "And his mind came", "And the proudest", "So..."],
        marks={"same": "And in the same", "eating": "eating", "name": "Nebuchadnezzar", "out": "He looked out", "built": "Look what", "all": "All by", "kind": "Be kind", "stop": "And stop", "listen": "He didn't", "gone": "and his mind was", "living": "He started", "ate": "He ate", "hair": "His hair", "nails": "And his nails", "down": "He stopped", "up": "And he looked", "kingdom": "And his kingdom", "wrote": "wrote", "told": "and told", "said": "He said, God", "bring": "bring down", "when": "when was", "last": "looked up?"},
        hold=3.6),
    music=dict(sad="m:gone", resolve="m:up"),
    endcard_at="b8-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:same-0.15", "morning", 0.04), ("b1-0.10", "story", 0.04), ("m:gone-0.10", "dusk", 0.5), ("m:living-0.15", "dusk", 0.04), ("b4-0.10", "night", 0.04), ("m:ate-0.15", "morning", 0.04), ("m:hair-0.15", "dusk", 0.04), ("b5-0.10", "dusk", 0.04), ("m:up-0.15", "firstlight", 1.6), ("m:kingdom-0.15", "story", 0.04), ("b8-0.10", "morning", 0.04)],
    tags=[("m:name-0.10", "m:out-0.20", "king", "NEBUCHADNEZZAR", 58), ("b2+0.05", "m:kind-0.60", "daniel", "DANIEL"), ("m:all+0.10", "b2-0.15", "w2", "HELLO?")],
    labels=[("b2+0.0", "m:kind-0.60", "ONE YEAR EARLIER"), ("m:hair-0.05", "b5-0.15", "MONTHS LATER")],
    clip_ok=[(n, "*") for n in THINGS + ("hall", "throne", "gA", "gB", "gC", "ox", "ox2", "zig", "h1", "h2", "h3", "pa", "pb")],
    set=dict(road=False, hills=8, stones=6, trees=[(-3.6, 2.6, 0.9), (3.6, 2.7, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 2.8)]),
    cast=dict(
        king=dict(preset="king", robe=(0.16, 0.30, 0.52), skin=(0.60, 0.41, 0.27), hair=(0.20, 0.13, 0.08), s=0.0), daniel=dict(preset="man4", robe=(0.88, 0.80, 0.62), hair=(0.30, 0.25, 0.22), brows=True, sash=(0.62, 0.22, 0.16), s=0.0),
        w1=dict(preset="man4", robe=(0.56, 0.42, 0.30), s=0.0), w2=dict(preset="man2", brows=True, s=0.0), w3=dict(preset="man3", s=0.0), beggar=dict(preset="man1", robe=(0.42, 0.36, 0.30), cloth=(0.55, 0.48, 0.40), brows=True, s=0.0),
        g1=dict(preset="man2", robe=(0.62, 0.36, 0.22), s=0.0), g2=dict(preset="woman3", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        zig=dict(kind="pyramid", vis=0.0, args=dict(w=2.0, h=1.35, steps=7)), h1=dict(kind="house", vis=0.0), h2=dict(kind="house", vis=0.0), h3=dict(kind="house", vis=0.0), pa=dict(kind="palm", vis=0.0), pb=dict(kind="palm", vis=0.0),
        hall=dict(kind="hall", x=0.0, y=-0.55, vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", x=0.0, y=KY, vis=0.0),
        ox=dict(kind="ox", vis=0.0), ox2=dict(kind="ox", vis=0.0, args=dict(blaze=False)), gA=dict(kind="grasstuft", vis=0.0), gB=dict(kind="grasstuft", vis=0.0), gC=dict(kind="grasstuft", vis=0.0),
        crown=dict(kind="crown", vis=0.0), hair=dict(kind="wildhair", vis=0.0), clL=dict(kind="claws", vis=0.0), clR=dict(kind="claws", vis=0.0), b1=dict(kind="brickpile", vis=0.0), b2=dict(kind="brickpile", vis=0.0), b3=dict(kind="brickpile", vis=0.0), blade=dict(kind="sticks", vis=0.0, args=dict(count=1)), bowl=dict(kind="begbowl", vis=0.0), scroll=dict(kind="scroll", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=40, size=0.4)), sky=dict(kind="glow", vis=0.0, args=dict(power=30.0, r=0.8, count=60, size=0.8)), zz=dict(kind="zzz", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # he bragged; he ate grass
        *place("0", "city", "king", things=("crown",)), *city("0"), *king("0", False, 0.0, 0.0, 0.0, proud=1.0, arms=(-1.2, 1.0), head=(-0.15, 0, 0)), ("0.55", "king", dict(armR=(-2.5, 0.75), armL="hips"), 0.35), ("1.35", "king", dict(face=0.35, armR=(-1.3, 0.95)), 0.35),
        *place("m:same-0.15", "field", "king", things=("crown",)), *field("m:same-0.15"), *king("m:same-0.15", False, -0.46, -0.10, PI2 - 0.16, **CRAWL), ("m:same+0.75", "king", dict(head=(0.10, 0, -0.25), lean=-0.85), 0.4), *[(f"m:eating+{-0.15 + 0.22 * i:.2f}", "king", dict(head=(0.22 if i % 2 else -0.05, 0.06 if i % 2 else -0.06, -0.25)), 0.2) for i in range(8)],
        # his name; Babylon
        *place("b1-0.10", "city", "king", things=("crown",)), *city("b1-0.10"), *king("b1-0.10", False, 0.0, -0.35, 0.0, proud=1.0, arms="hips"), ("m:name+0.1", "king", dict(head=(-0.10, 0.08, 0)), 0.4),
        *place("m:out-0.20", "city", "king", things=("crown",)), *city("m:out-0.20"), *king("m:out-0.20", False, -0.10, -0.55, PI - 0.25, proud=0.8, armR=(-0.2, 0.2), armL=(-0.2, 0.2)), ("m:out+0.35", "king", dict(armR=(-1.35, 0.75)), 0.5), ("m:out+1.1", "king", dict(head=(0, 0, 0.35)), 0.4),
        *place("m:built-0.15", "city", "king", things=("crown",)), *city("m:built-0.15"), *king("m:built-0.15", False, 0.0, -0.45, 0.0, proud=1.0, arms=(-1.2, 1.0)), ("m:built+0.55", "king", dict(armR=(-0.95, -0.50), armL="hips"), 0.3),
        *place("m:all-0.15", "city", "king", "w1", "w2", "w3", things=("crown", "b1", "b2", "b3")), *city("m:all-0.15"), *king("m:all-0.15", False, 0.42, -0.75, 0.10, proud=1.0, armR=(-0.95, -0.50), armL="hips", eyes=0.6), *who("m:all-0.15", "w1", -0.98, 0.42, 0.45, arms=(-1.1, -0.10), sad=0.7, lean=0.05), *who("m:all-0.15", "w2", -0.30, 0.32, 0.55, arms=(-1.1, -0.10), sad=0.4), *who("m:all-0.15", "w3", 0.98, 0.62, -0.25, arms=(-1.1, -0.10), sad=0.7), *each_of(("w1", "w2", "w3"), lambda i, n: thing("m:all-0.15", f"b{i + 1}", 0.0, -0.34, 0.0, 0.62, 0.52, hold=f"{n}.robe")), ("m:all+0.45", "w2", dict(head=(0.0, 0.22, 0.0)), 0.3), ("m:all+0.6", "w1", dict(face=0.9), 0.3), ("m:all+0.7", "w3", dict(face=-0.9), 0.3),
        # Daniel had warned him
        *place("b2-0.10", "hall", "king", "daniel", things=("crown",)), *king("b2-0.10", proud=0.8, head=(0, 0, 0)), *who("b2-0.10", "daniel", -0.62, -0.30, PI - 0.75, armR=(-0.6, 0.1)), ("b2+0.9", "daniel", dict(armR=(-1.3, 0.15)), 0.4), ("b2+1.2", "king", dict(head=(0.05, 0, 0.35)), 0.4),
        *place("m:kind-0.15", "plain", "daniel", "beggar", things=("bowl",)), *who("m:kind-0.15", "daniel", -0.30, 0.0, PI2 - 0.70, armL=(-1.15, 0.15), armR=(-0.4, 0.1)), *who("m:kind-0.15", "beggar", 0.52, 0.05, -0.50, kneel=0.85, sad=0.9, arms=(-1.05, -0.10), head=(-0.15, 0, 0)), *held("m:kind-0.15", "bowl", "beggar.R", 0.05, -0.05, 0.02, 0.9),
        *place("m:stop-0.15", "hall", "daniel"), *who("m:stop-0.15", "daniel", 0.0, -0.45, 0.15, armR=(-0.6, 0.1)), ("m:stop+0.35", "daniel", dict(armR=(-1.9, 0.20), head=(0.08, 0, 0)), 0.3), *nod("m:stop+0.8", "daniel", 4, 0.14, 0.15),
        *place("m:listen-0.15", "hall", "king", things=("crown",)), *king("m:listen-0.15", proud=0.6, eyes=1.0, armR=(-2.0, -0.50), head=(-0.12, 0.10, 0)), ("m:listen+0.55", "king", dict(armR=(-1.3, 0.9), head=(-0.10, 0, -0.5)), 0.3), ("m:listen+0.8", "king", dict(armR=(-1.6, 0.9)), 0.12), ("m:listen+0.95", "king", dict(armR=(-1.3, 0.9)), 0.12),
        # his mind was gone
        *place("b3-0.10", "city", "king", things=("crown",)), *city("b3-0.10"), *king("b3-0.10", False, 0.0, -0.45, 0.0, proud=1.0, arms=(-1.2, 1.0)), ("b3+0.5", "king", dict(armR=(-2.5, 0.75)), 0.3), ("m:gone-0.25", "king", dict(arms=(0.1, 0.16), proud=0.0, head=(0.0, 0, 0)), 0.12), ("m:gone+0.05", "king", dict(head=(0.05, 0.42, 0)), 0.35), ("m:gone+0.55", "crown", dict(x=0.30, y=-0.45, z=1.06), 0.04), ("m:gone+0.60", "crown", dict(x=0.52, z=0.06, ry=2.6), 0.35), ("m:gone+0.95", "crown", dict(x=0.72, z=0.03, ry=6.28), 0.35), ("m:gone+1.1", "king", dict(kneel=0.85, lean=-0.6, head=(-0.35, 0.2, 0)), 0.45),
        # like an ox
        *place("m:living-0.15", "field", "king"), *field("m:living-0.15", (0.78, 0.10, -0.95), False), *who("m:living-0.15", "king", -0.62, 0.0, PI2 - 0.45, **CRAWL), ("m:living-0.10", "king", dict(x=-0.25), 1.3), *[(f"m:living+{0.05 + 0.3 * i:.2f}", "king", dict(armL=(-1.1, 0.12) if i % 2 else (-0.5, 0.12), armR=(-0.5, 0.12) if i % 2 else (-1.1, 0.12)), 0.28) for i in range(4)], ("m:living+1.45", "king", dict(head=(-0.55, 0.30, 0)), 0.3), ("m:living+1.3", "ox", dict(ry=0.05, rz=-0.85), 0.4),
        # the fields at night
        *place("b4-0.10", "field", "king", things=("zz", "hair", "clL", "clR")), *field("b4-0.10", (0.55, 0.95, 0.75)), *wild("b4-0.10", 0.0, 0.25), *who("b4-0.10", "king", 0.42, -0.42, PI2, lie=1, z=0.115, eyes=1.0, arms=(-0.5, 0.0)), *thing("b4-0.10", "zz", -0.62, -0.35, 0.0, 0.0, 0.42), ("b4+0.1", "zz", dict(s=1.1, z=0.52), 0.5),
        # breakfast
        *place("m:ate-0.15", "field", "king", things=("hair", "clL", "clR")), *field("m:ate-0.15", (0.98, 0.55, -0.55), False), *wild("m:ate-0.15", 0.25, 0.4), *who("m:ate-0.15", "king", -0.10, -0.05, 0.25, **CRAWL), ("m:ate-0.10", "king", dict(lean=-1.10, head=(0.30, 0, 0)), 0.25), *[(f"m:ate+{0.18 + 0.2 * i:.2f}", "king", dict(head=(0.30 if i % 2 else 0.05, 0.08 if i % 2 else -0.08, 0)), 0.18) for i in range(7)],
        # hair like feathers, nails like claws
        *place("m:hair-0.15", "field", "king", things=("hair", "clL", "clR")), *field("m:hair-0.15", (0.98, 0.95, -0.55), False), *wild("m:hair-0.15", 0.25, 0.4), *who("m:hair-0.15", "king", 0.0, -0.40, 0.0, kneel=0.8, lean=-0.12, sad=0.5, arms=(-0.5, 0.25), head=(0, 0, -0.35)), ("m:hair+0.1", "hair", dict(look=1.25), 1.5), ("m:hair+0.3", "king", dict(head=(0, 0, 0.35)), 1.2),
        *place("m:nails-0.12", "field", "king", things=("hair", "clL", "clR")), *field("m:nails-0.12", (0.98, 0.95, -0.55), False), *wild("m:nails-0.12", 1.25, 0.5), *who("m:nails-0.12", "king", 0.0, -0.40, 0.0, kneel=0.8, sad=0.6, arms=(-2.1, 0.35), head=(0.05, 0, -0.45)), ("m:nails+0.0", "clL", dict(look=1.5), 1.0), ("m:nails+0.0", "clR", dict(look=1.5), 1.0), ("m:nails+0.7", "king", dict(head=(0.05, 0, 0.45)), 0.5),
        # until one day
        *place("b5-0.10", "field", "king", things=("hair", "clL", "clR")), *field("b5-0.10", (0.85, 0.85, 0.4)), *wild("b5-0.10", 1.25, 1.2), *who("b5-0.10", "king", -0.20, -0.20, 0.35, sad=0.6, **{**CRAWL, "head": (0.35, 0, 0)}), *[(f"b5+{0.2 + 0.4 * i:.2f}", "king", dict(head=(0.40 if i % 2 else 0.20, 0, 0)), 0.38) for i in range(6)], ("m:down-0.3", "king", dict(head=(0.30, 0, 0)), 0.3),
        *place("m:down-0.15", "field", "king", things=("hair", "clL", "clR", "sky")), *field("m:down-0.15", (0.98, 0.95, -0.55), False), *wild("m:down-0.15", 1.25, 1.2), *who("m:down-0.15", "king", 0.0, -0.35, 0.10, kneel=0.85, lean=-0.40, sad=0.8, arms=(-0.4, 0.2), head=(0.30, 0, 0)), *thing("m:down-0.15", "sky", 0.0, 0.6, 0.0, 1.0, 2.6, lit=0.0), ("m:down+0.5", "king", dict(lean=-0.10), 1.2), ("m:up-0.1", "king", dict(lean=0.08, head=(-0.62, 0, 0), sad=0.0, arms=(-0.6, 0.5)), 1.1), ("m:up+0.1", "sky", dict(lit=1.0), 1.4),
        # his mind came back, and his kingdom
        *place("b6-0.10", "field", "king", things=("hair", "clL", "clR", "gleam")), *field("b6-0.10", (0.92, 0.85, -0.25), False), *wild("b6-0.10", 1.25, 1.2), *who("b6-0.10", "king", 0.0, -0.40, 0.0, kneel=0.85, arms=(-0.8, 0.5), head=(-0.2, 0, 0)), *thing("b6-0.10", "gleam", 0.0, -0.1, 0.0, 1.2, 1.35, lit=0.0), ("b6+0.2", "gleam", dict(lit=1.0), 0.6), ("b6+0.45", "king", dict(kneel=0.0, joy=1.0, head=(0, 0, 0)), 0.45), ("b6+1.0", "king", dict(arms=(-2.4, 0.6)), 0.3), *hop("b6+1.1", "king", 3, 0.09, 0.15),
        *place("m:kingdom-0.15", "hall", "king", "daniel", "g1", "g2", things=("hair", "crown")), *thing("m:kingdom-0.15", "hair", 0.0, 0.0, look=1.25), *who("m:kingdom-0.15", "king", 0.0, KY + 0.05, 0.0, kneel=0.62, z=0.18, joy=1.0, arms=(-0.95, 0.12)), *thing("m:kingdom-0.15", "crown", 0.0, KY - 0.05, 0.0, 0.92, 2.2), ("m:kingdom-0.05", "crown", dict(z=1.22), 0.42), ("m:kingdom+0.40", "crown", dict(z=0.0), 0.04), *who("m:kingdom-0.15", "daniel", -0.92, 0.20, 0.55, joy=1.0, arms=(-2.4, 0.5)), *who("m:kingdom-0.15", "g1", 0.92, 0.20, -0.55, joy=1.0, arms=(-2.4, 0.5)), *who("m:kingdom-0.15", "g2", 1.10, -0.55, -0.9, joy=1.0, arms=(-2.4, 0.5)), *each_of(("daniel", "g1", "g2"), lambda i, n: hop(f"m:kingdom+{0.35 + 0.1 * i:.2f}", n, 5, 0.09, 0.15)),
        # the letter
        *place("b7-0.10", "hall", "king", things=("crown", "scroll")), *king("b7-0.10", joy=0.4, arms=(-1.15, -0.18), head=(0.22, 0, 0)), *held("b7-0.10", "scroll", "king.L", -0.14, -0.05, 0.06, 1.1, rx=-0.5), *[(f"b7+{0.3 + 0.25 * i:.2f}", "king", dict(armR=(-1.30, -0.10) if i % 2 else (-1.12, -0.22)), 0.23) for i in range(11)],
        *place("m:told-0.60", "city", "g1", "g2", "w1", "w2", "daniel", things=("scroll",)), *city("m:told-0.60"), *who("m:told-0.60", "daniel", 0.0, 0.05, 0.0, joy=0.7, arms=(-1.15, -0.18), head=(0.12, 0, 0)), *held("m:told-0.60", "scroll", "daniel.L", -0.14, -0.05, 0.06, 1.1, rx=-0.3), *who("m:told-0.60", "g1", -0.72, -0.35, PI - 0.9), *who("m:told-0.60", "g2", 0.72, -0.35, PI + 0.9), *who("m:told-0.60", "w1", -1.05, 0.45, PI2 - 0.2), *who("m:told-0.60", "w2", 1.05, 0.45, -PI2 + 0.2), ("m:told+0.15", "g1", dict(head=(0, 0, 0.9)), 0.3), ("m:told+0.25", "g2", dict(head=(0, 0, -0.9), armL=(-2.0, -0.45)), 0.3), ("m:told+0.6", "w2", dict(armR=(-2.0, -0.45)), 0.3),
        *place("m:said-0.35", "hall", "king", "beggar", things=("crown",)), *king("m:said-0.35", False, -0.34, -0.20, PI2 - 0.60, joy=0.7, armL=(-0.7, 0.1), armR=(-0.4, 0.1)), *who("m:said-0.35", "beggar", 0.42, -0.10, -PI2 + 0.60, kneel=0.75, sad=0.3), ("m:said+0.9", "king", dict(armR=(-2.2, 0.55), head=(-0.30, 0, 0)), 0.45), ("m:bring-0.05", "king", dict(kneel=0.70, armR=(-0.4, 0.1), armL=(-1.15, 0.05), head=(0, 0, 0)), 0.75), ("m:bring+0.6", "beggar", dict(joy=1.0, sad=0.0, armR=(-1.1, 0.05)), 0.4),
        # when did you last look up
        *place("b8-0.10", "field", "pip"), *field("b8-0.10", (0.95, 0.95, -0.6), False), *thing("b8-0.10", "gA", 0.05, -0.95, 0.0, 0.9), *pip("b8-0.10", 0.10, -0.40, 0.25, s=0.72), ("b8-0.10", "pip", dict(look=-1.2), 0.04), ("m:when+0.2", "pip", dict(look=0.0), 0.5), ("m:last-0.2", "pip", dict(look=1.1), 0.6),
    ],
    shots=[
        ("m:same-0.15", (0.0, 0.4, 1.02), -90, 3, 4.6, 45, 0.12),
        ("b1-0.10", (0.04, 0.0, 0.58), -90, 7, 4.1, 45, 0.12),
        ("m:out-0.20", (0.0, -0.3, 0.98), -90, 3, 3.1, 45, 0.10),
        ("m:built-0.15", (0.0, 0.4, 1.05), -90, 7, 5.0, 45, 0.12),
        ("m:all-0.15", (0.0, -0.4, 0.98), -90, 2, 2.9, 45, 0.10),
        ("b2-0.10", (0.0, 0.0, 0.82), -90, 6, 4.6, 45, 0.08),
        ("m:kind-0.15", (-0.05, 0.3, 0.92), -90, 5, 4.6, 45, 0.10),
        ("m:stop-0.15", (0.08, 0.0, 0.70), -90, 5, 3.4, 45, 0.08),
        ("m:listen-0.15", (0.0, -0.45, 0.94), -90, 3, 2.7, 46, 0.10),
        ("b3-0.10", (0.0, 0.8, 1.10), -90, 4, 3.2, 45, 0.08),
        ("m:living-0.15", (0.10, -0.45, 0.82), -90, 5, 3.6, 45, 0.08),
        ("b4-0.10", (0.02, 0.0, 0.58), -90, 7, 4.2, 45, 0.08),
        ("m:ate-0.15", (-0.05, 0.0, 0.50), -90, 10, 4.2, 45, 0.08),
        ("m:hair-0.15", (0.05, -0.2, 0.48), -90, 6, 3.4, 45, 0.10),
        ("m:nails-0.12", (0.0, -0.4, 0.62), -90, 4, 3.2, 45, 0.10),
        ("b5-0.10", (0.0, -0.4, 0.70), -90, 4, 3.0, 45, 0.10),
        ("m:down-0.15", (0.0, 0.0, 0.62), -90, 7, 4.9, 45, 0.14),
        ("b6-0.10", (0.0, -0.35, 0.92), -90, -4, 3.4, 45, 0.14),
        ("m:kingdom-0.15", (0.0, -0.3, 0.80), -90, 4, 3.9, 45, 0.08),
        ("b7-0.10", (0.0, 0.3, 1.00), -90, 5, 5.0, 45, 0.08),
        ("m:told-0.60", (0.0, 0.8, 1.08), -90, 5, 3.4, 45, 0.10),
        ("m:said-0.35", (0.0, 0.0, 0.88), -90, 5, 4.8, 45, 0.08),
        ("b8-0.10", (0.0, 0.0, 0.78), -90, 5, 3.9, 45, 0.10),
        (None, (0.06, -0.5, 0.48), -90, 8, 3.3, 45, 0.08),
    ],
    sfx=[("m:same-0.1", "boing.wav", 0.07), ("m:gone+0.62", "clonk.wav", 0.08), ("m:gone+0.95", "clink.wav", 0.08), ("m:hair+0.1", "zip-up.wav", 0.06), ("m:nails+0.0", "zip-up.wav", 0.05), ("m:up+0.1", "sparkle.wav", 0.12), ("b6+0.2", "sparkle.wav", 0.12), ("m:kingdom+0.38", "ding.wav", 0.12), ("m:all+0.35", "puff.wav", 0.06)],
    each=machinery,
)

if __name__ == "__main__":
    stage.main(EP)

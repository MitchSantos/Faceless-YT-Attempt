"""Little Lamb Stories EP65: the man with a log in his eye (Matthew 7:1-5). Family-friendly comedy."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(yard=("h1", "olvA"), hill=("olvA", "olvB"), close=("olvB",), out=())
WHO = ("man", "fri", "jesus", "k1", "k2", "k3", "pip")
THINGS = ("log", "bit", "table", "jar", "loaf1", "loaf2", "cup", "shard", "wallA", "twig")
place = places(SETS, WHO, THINGS)
KNEE = dict(kneel=0.8)


def machinery(st, t):
    """The log belongs to his right eye: it goes where his head goes, until it comes out (lean: how far it is pulled)."""
    c, M = st.state["log"], stage.Matrix
    if c["vis"] >= 0.5 and c["look"] >= 0.5 and st.state["man"]["s"] > 0.1:
        k = 0.85 * st.state["man"]["s"]
        w = 0.010 * math.sin(t * 46.0) if c["wave"] >= 0.5 else 0.0
        st.A["log"]["root"].matrix_world = st.A["man"]["head"].matrix_world @ M.Translation((-0.066 + w, -0.150 - c["lean"], 0.155 + 0.6 * w)) @ M.Rotation(0.05, 4, "Z") @ M.Scale(0.80, 4)
    b = st.state["bit"]
    if b["vis"] >= 0.5 and b["look"] >= 0.5:
        st.A["bit"]["root"].matrix_world = st.A["fri"]["head"].matrix_world @ M.Translation((0.050, -0.197, 0.142)) @ M.Scale(b["s"], 4)


def logged(t, **ch):
    return thing(t, "log", 0.0, 0.0, 0.0, 1.0, **{**dict(look=1.0, lean=0.0, wave=0.0), **ch})


def yard(t):
    return thing(t, "h1", 0.55, 2.5, 0.0, 1.45) + thing(t, "olvA", -1.35, 1.9, 0.0, 1.25)


def hill(t):
    return (thing(t, "olvA", -1.15, 2.2, 0.0, 1.45) + thing(t, "olvB", 1.35, 2.6, 0.7, 1.35) + who(t, "jesus", 0.0, 0.20, 0.0, joy=0.5, arms=(-0.6, 0.3))
            + who(t, "k1", -0.66, -0.50, PI - 0.75, joy=0.6, **KNEE) + who(t, "k2", 0.66, -0.50, PI + 0.75, joy=0.6, **KNEE) + who(t, "k3", 0.98, 0.22, -PI2 - 0.10, s=0.72, joy=0.6))


def laugh(t, names, n=9):
    return [(f"{t}+{0.11 * i + 0.04 * q:.2f}", w, dict(lean=0.10 if i % 2 == 0 else -0.04, head=(-0.22 if i % 2 == 0 else -0.08, 0, 0)), 0.11) for q, w in enumerate(names) for i in range(n)]


EP = dict(
    slug="log", title="THE LOG IN HIS EYE", ref="Matthew 7",
    verse=["\u201c\u2026first cast out the beam", "out of thine own eye\u2026\u201d"],
    verse_ref="MATTHEW 7:5 (KJV)",
    vo=dict(
        text=("This man has a log in his eye. And he's worried about yours.\n"
              "Jesus told this one. A man looks at his friend and says, \"Hold still! You've got a little piece of sawdust in your eye. Let me get it.\"\n"
              "And his friend says, \"Um... you've got a log in yours.\"\n"
              "\"A log? What log?\" And he turned around. And there went the table.\n"
              "\"I don't see any log!\" And there went the jar.\n"
              "I think they laughed when Jesus told it. I would have.\n"
              "But then he said, \"First, take the log out of your own eye.\"\n"
              "So picture it. He pulls. And he pulls. And he pulls... pop!\n"
              "And now he can see. And it really was just one tiny little speck. So he got it out. Gently.\n"
              "So what bugs you in other people... that you do, too?"),
        beats=["This man has a", "Jesus told this one.", "And his friend says,", "\"A log? What log?\"", "\"I don't see any", "I think they laughed", "But then he said,", "So picture it. He", "And now he can", "So what bugs you"],
        marks={"worried": "And he's worried", "yours": "yours.", "aman": "A man looks", "hold": "Hold still!", "bit": "a little piece", "letme": "Let me", "um": "Um...", "inyours": "in yours", "what": "What log?", "turned": "And he turned", "table": "there went the table", "jarx": "And there went the jar", "have": "I would have", "first": "First, take", "own": "your own", "p1": "He pulls.", "p2": "And he pulls. And", "p3": "And he pulls... pop", "pop": "pop!", "really": "And it really", "got": "So he got", "gently": "Gently", "you": "you do, too"},
        hold=3.6),
    music=dict(sad="b6", resolve="b8"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b6-0.10", "firstlight", 0.04), ("b7-0.10", "story", 0.04)],
    labels=[("m:um+0.25", "b3-0.15", "UM\u2026")],
    clip_ok=[(n, "*") for n in THINGS] + [("log", "*"), ("k1", "k2")],
    set=dict(road=False, hills=0, stones=6, trees=[(-3.4, 2.9, 0.9), (3.5, 3.0, 0.9)], sun=None, clouds=[(-1.6, 4.0, 3.9, 0.8), (1.7, 4.1, 4.6, 0.7)], clear=[(-2.8, 2.8, -3.0, 2.5)],
             decor=[("mound", dict(at=(-2.0, 3.55), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.75), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.5), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        man=dict(preset="man4", robe=(0.74, 0.40, 0.22), hair=(0.26, 0.16, 0.10), beard=True, brows=True, sash=(0.36, 0.20, 0.12), s=0.0), fri=dict(preset="man2", robe=(0.30, 0.50, 0.56), hair=(0.18, 0.12, 0.08), brows=True, s=0.0),
        jesus=dict(preset="jesus", s=0.0), k1=dict(preset="woman3", s=0.0), k2=dict(preset="man1", s=0.0), k3=dict(preset="boy", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        h1=dict(kind="house", vis=0.0), olvA=dict(kind="olive", vis=0.0), olvB=dict(kind="olive", vis=0.0), log=dict(kind="eyelog", vis=0.0), twig=dict(kind="eyelog", vis=0.0), bit=dict(kind="speck", vis=0.0),
        table=dict(kind="plaintable", vis=0.0, args=dict(L=0.86, w=0.46, h=0.50)), jar=dict(kind="vessel", vis=0.0, args=dict(shape="round", h=0.46)), shard=dict(kind="shards", vis=0.0, args=dict(r=0.26, count=20)),
        loaf1=dict(kind="loaf", vis=0.0), loaf2=dict(kind="loaf", vis=0.0), cup=dict(kind="jug", vis=0.0), wallA=dict(kind="stool", vis=0.0, args=dict(h=0.62)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=10.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # a log in his eye, and he is worried about yours
        *place("0", "yard", "man", things=("log",)), *yard("0"), *logged("0"), *who("0", "man", -0.20, -0.25, 0.72, joy=0.3, arms="hips"), ("0.5", "man", dict(head=(0.0, 0.0, 0.15)), 0.5),
        ("m:worried-0.10", "man", dict(face=0.42, armR=(-1.35, 0.15), armL=(0.35, 0.5), joy=0.0, sad=0.25, lean=-0.16, head=(0.05, 0.0, 0.0)), 0.40), ("m:yours-0.05", "man", dict(armR=(-1.62, 0.10)), 0.12), ("m:yours+0.12", "man", dict(armR=(-1.35, 0.15)), 0.14), ("m:yours+0.35", "man", dict(armR=(-1.62, 0.10)), 0.12),
        # Jesus tells it
        *place("b1-0.10", "hill", "jesus", "k1", "k2", "k3"), *hill("b1-0.10"), ("b1+0.3", "jesus", dict(armR=(-1.3, 0.5)), 0.35), ("b1+1.1", "jesus", dict(armR=(-0.7, 0.35)), 0.35),
        # hold still
        *place("m:aman-0.10", "yard", "man", "fri", things=("log",)), *yard("m:aman-0.10"), *logged("m:aman-0.10"), *who("m:aman-0.10", "man", -0.86, -0.22, PI2 - 0.10, arms="hips"), *who("m:aman-0.10", "fri", 0.86, -0.22, -PI2 + 0.45, joy=0.5), ("m:aman+0.5", "man", dict(x=-0.74, lean=-0.10), 0.7), ("m:aman+1.0", "fri", dict(joy=0.0, lean=0.12, head=(-0.05, 0, 0)), 0.35),
        ("m:hold-0.08", "man", dict(arms=(-1.25, 0.35)), 0.18), ("m:hold+0.2", "fri", dict(arms=(-0.3, 0.45)), 0.2),
        *place("m:bit-0.12", "close", "fri", things=("bit",)), *thing("m:bit-0.12", "olvB", 1.0, 2.4, 0.0, 1.35), *who("m:bit-0.12", "fri", 0.0, -0.25, 0.22), *thing("m:bit-0.12", "bit", look=1.0, x=0.0, y=0.0), ("m:bit+0.6", "fri", dict(head=(0.0, 0.0, 0.18)), 0.3), ("m:bit+0.5", "fri", dict(eyes=0.45), 0.10), ("m:bit+0.8", "fri", dict(eyes=0.0), 0.10),
        *place("m:letme-0.12", "yard", "man", "fri", things=("log",)), *yard("m:letme-0.12"), *logged("m:letme-0.12"), *who("m:letme-0.12", "man", -0.74, -0.22, PI2 - 0.10, lean=-0.10, armR=(-1.55, 0.10), armL=(-0.5, 0.35)), *who("m:letme-0.12", "fri", 0.86, -0.22, -PI2 + 0.45, lean=0.12), ("m:letme+0.0", "man", dict(x=-0.56, lean=-0.18), 0.6), ("m:letme+0.15", "fri", dict(lean=0.42, x=0.90, arms=(-0.4, 0.75), head=(-0.10, 0, 0)), 0.4),
        # um
        *place("b2-0.10", "yard", "man", "fri", things=("log",)), *yard("b2-0.10"), *logged("b2-0.10"), *who("b2-0.10", "man", -0.98, -0.42, PI2 - 0.10, armR=(-1.3, 0.2)), *who("b2-0.10", "fri", 0.42, -0.10, -0.42), ("m:um-0.1", "fri", dict(armL=(-1.9, -0.35), head=(0.05, 0.18, 0)), 0.3), ("m:um+0.7", "fri", dict(head=(0, 0, -0.35)), 0.25), ("m:um+1.3", "fri", dict(armL=(-1.45, 0.42), head=(0, 0, 0)), 0.3), *[(f"m:inyours+{0.0 + 0.16 * i:.2f}", "fri", dict(armL=(-1.45 if i % 2 else -1.62, 0.42)), 0.15) for i in range(6)],
        # what log? there went the table
        *place("b3-0.10", "yard", "man", "fri", things=("log", "table", "loaf1", "loaf2", "cup")), *yard("b3-0.10"), *logged("b3-0.10"), *thing("b3-0.10", "table", 0.86, -0.18), *thing("b3-0.10", "loaf1", 0.66, -0.20, 0.0, 1.2, 0.50), *thing("b3-0.10", "loaf2", 0.86, -0.12, 0.6, 1.2, 0.50), *thing("b3-0.10", "cup", 1.10, -0.18, 0.0, 0.9, 0.50),
        *who("b3-0.10", "man", -0.42, -0.25, -0.35, arms=(-0.6, 0.75)), *who("b3-0.10", "fri", -0.05, 0.78, 0.05, s=0.92), ("m:what-0.05", "man", dict(head=(0.42, 0, -0.55)), 0.35), ("m:what+0.55", "man", dict(head=(0.42, 0, 0.35)), 0.40), ("m:turned+0.0", "fri", dict(arms=(-2.45, 0.05), head=(0.1, 0, 0)), 0.3),
        ("m:turned+0.05", "man", dict(head=(0.40, 0, -0.10), face=-0.75), 0.35), ("m:table-0.28", "man", dict(face=PI2 + 0.15, head=(0.36, 0, 0.0)), 0.42),
        ("m:table+0.02", "table", dict(rx=1.55, z=0.23, y=-0.30, x=0.98), 0.30), ("m:table+0.02", "loaf1", dict(x=0.45, y=-0.95, z=0.06, rx=5.0), 0.45), ("m:table+0.02", "loaf2", dict(x=0.92, y=-1.05, z=0.06, ry=5.5), 0.50), ("m:table+0.02", "cup", dict(x=1.25, y=-0.85, z=0.09, ry=1.65, rz=0.9), 0.40), *hop("m:table+0.05", "fri", 1, 0.08, 0.13), ("m:table+0.5", "man", dict(head=(0.0, 0, -0.45), arms=(-0.5, 0.6)), 0.35),
        # I don't see any log! there went the jar
        *place("b4-0.10", "yard", "man", "fri", things=("log", "wallA", "jar")), *yard("b4-0.10"), *logged("b4-0.10"), *thing("b4-0.10", "wallA", -0.84, -0.18), *thing("b4-0.10", "jar", -0.84, -0.18, 0.0, 1.15, 0.64), *who("b4-0.10", "man", 0.42, -0.25, 0.75, arms=(-1.3, 0.75), head=(-0.15, 0, 0)), *who("b4-0.10", "fri", 0.10, 0.78, -0.05, arms=(-1.2, 0.55)), ("b4+0.6", "man", dict(head=(-0.25, 0, -0.35)), 0.35), ("b4+1.1", "man", dict(head=(-0.25, 0, 0.35)), 0.35), ("m:jarx-0.35", "fri", dict(arms=(-2.45, 0.05)), 0.25),
        ("m:jarx-0.10", "man", dict(face=-PI2 - 0.12, head=(0.02, 0, 0), arms=(-0.5, 0.5)), 0.52), ("m:jarx+0.40", "jar", dict(x=-1.10, z=0.02, ry=-2.0), 0.28), ("m:jarx+0.42", "wallA", dict(ry=-0.18), 0.10), ("m:jarx+0.55", "wallA", dict(ry=0.0), 0.16), ("m:jarx+0.66", "jar", dict(vis=0.0), 0.04), ("m:jarx+0.66", "shard", dict(vis=1.0, x=-0.78, y=-0.62, z=0.0, s=0.8), 0.04), ("m:jarx+0.70", "shard", dict(s=1.9), 0.16), *hop("m:jarx+0.66", "fri", 1, 0.09, 0.13),
        # they laughed
        *place("b5-0.10", "hill", "jesus", "k1", "k2", "k3"), *hill("b5-0.10"), *who("b5-0.10", "k1", -0.66, -0.50, 0.55, joy=1.0, kneel=0.8), *who("b5-0.10", "k2", 0.66, -0.50, -0.55, joy=1.0, kneel=0.8, arms=(-1.1, -0.25)), ("b5-0.05", "jesus", dict(joy=1.0), 0.1), ("b5-0.05", "k3", dict(joy=1.0, face=-0.5), 0.1), *laugh("b5+0.05", ("k1", "k2", "k3"), 18), ("b5+0.5", "jesus", dict(head=(-0.10, 0.10, 0)), 0.3),
        *place("m:have-0.12", "close", "pip", things=()), *thing("m:have-0.12", "olvB", 0.8, 1.9, 0.0, 1.3), *pip("m:have-0.12", 0.0, -0.45, 0.35, s=0.78), *hop("m:have-0.05", "pip", 5, 0.06, 0.12),
        # first, your own
        *place("b6-0.10", "hill", "jesus", "k1", "k2"), *hill("b6-0.10"), ("b6-0.10", "k3", dict(s=0.0), 0.04), ("m:first-0.1", "jesus", dict(armR=(-1.2, 0.45), joy=0.3), 0.35), ("m:own-0.35", "jesus", dict(armR=(-2.10, -0.42)), 0.45), ("m:own+0.1", "k1", dict(head=(0.25, 0, 0), joy=0.0), 0.4),
        # he pulls
        *place("b7-0.10", "yard", "man", "fri", things=("log",)), *yard("b7-0.10"), *logged("b7-0.10"), *who("b7-0.10", "man", -0.42, -0.25, 0.95, armL=(-2.08, -0.40), armR=(-2.08, -0.62), head=(0, 0, 0)), *who("b7-0.10", "fri", 0.98, 0.45, -PI2 + 0.55, arms=(-0.5, 0.2)),
        *[k for i, m in enumerate(("m:p1", "m:p2", "m:p3")) for k in ((f"{m}-0.05", "man", dict(lean=0.18 + 0.06 * i, head=(-0.10, 0, 0.08), eyes=1.0), 0.30), (f"{m}+0.0", "log", dict(wave=1.0, lean=0.03 + 0.03 * i), 0.30), (f"{m}+0.70", "man", dict(lean=0.02, head=(0.05, 0, 0)), 0.22), (f"{m}+0.70", "log", dict(wave=0.0), 0.04))],
        ("m:p3+0.55", "man", dict(lean=0.38), 0.3), ("m:pop-0.08", "log", dict(x=-0.24, y=-0.45, z=1.03, rz=1.0, rx=0.0, s=0.736), 0.001), ("m:pop+0.0", "log", dict(look=0.0, lean=0.0), 0.001),
        # it flies up turning over once, and only comes down when it lies flat again (it never dips into the ground)
        ("m:pop+0.0", "log", dict(x=0.22, y=-1.0, rz=2.0), 0.46), ("m:pop+0.0", "log", dict(z=1.50), 0.20), ("m:pop+0.0", "log", dict(rx=-2 * PI), 0.36), ("m:pop+0.22", "log", dict(z=0.06), 0.25), ("m:pop+0.47", "log", dict(z=0.11), 0.09), ("m:pop+0.56", "log", dict(z=0.06), 0.09),
        ("m:pop+0.02", "man", dict(x=-0.62, lean=0.10, arms=(-0.9, 0.85), eyes=0.0, head=(0, 0, 0), kneel=0.55), 0.22), ("m:pop+0.55", "man", dict(kneel=0.0, joy=1.0), 0.35), *hop("m:pop+0.10", "fri", 2, 0.07, 0.13), ("m:pop+0.1", "fri", dict(joy=1.0, arms=(-1.0, 0.7)), 0.2),
        # now he can see
        *place("b8-0.10", "close", "man"), *thing("b8-0.10", "olvB", -0.9, 2.3, 0.0, 1.35), *who("b8-0.10", "man", 0.0, -0.25, 0.18, joy=0.6), ("b8+0.15", "man", dict(eyes=1.0), 0.10), ("b8+0.35", "man", dict(eyes=0.0), 0.10), ("b8+0.55", "man", dict(eyes=1.0), 0.10), ("b8+0.75", "man", dict(eyes=0.0, joy=1.0), 0.10), ("b8+1.0", "man", dict(head=(0, 0, 0.45)), 0.4),
        *place("m:really-0.12", "close", "fri", things=("bit",)), *thing("m:really-0.12", "olvB", 1.0, 2.4, 0.0, 1.35), *who("m:really-0.12", "fri", 0.0, -0.25, 0.22), *thing("m:really-0.12", "bit", look=1.0, x=0.0, y=0.0), ("m:really+0.9", "fri", dict(eyes=0.5), 0.10), ("m:really+1.15", "fri", dict(eyes=0.0), 0.10),
        *place("m:got-0.12", "yard", "man", "fri"), *yard("m:got-0.12"), *who("m:got-0.12", "man", -0.36, -0.25, PI2 - 0.40, armR=(-0.6, 0.1), lean=-0.05, joy=0.3), *who("m:got-0.12", "fri", 0.36, -0.25, -PI2 + 0.55, head=(-0.12, 0, 0)), ("m:got-0.02", "man", dict(armR=(-2.02, -0.10), lean=-0.12), 0.75), ("m:gently+0.35", "man", dict(armR=(-1.5, 0.35), lean=0.0, joy=1.0), 0.4), ("m:gently+0.45", "fri", dict(joy=1.0, eyes=0.0, head=(0, 0, 0)), 0.3), *hop("m:gently+0.7", "fri", 2, 0.05, 0.13),
        # what bugs you in other people?
        *place("b9-0.10", "yard", "pip", things=("twig",)), *yard("b9-0.10"), *pip("b9-0.10", 0.36, -0.42, -0.75, s=0.74), *thing("b9-0.10", "twig", -0.06, -0.20, -0.62, 0.95, 0.075), ("m:you-0.35", "pip", dict(face=0.05, look=0.2), 0.45), *hop("m:you+0.7", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.10, -0.3, 0.90), -90, 3, 3.3, 45, 0.12),
        ("m:aman-0.10", (0.05, 0.0, 0.80), -90, 7, 5.6, 45, 0.10),
        ("m:bit-0.12", (0.04, -0.2, 0.86), -90, 5, 5.3, 45, 0.08),
        ("m:letme-0.12", (0.02, -0.3, 1.02), -90, 2, 1.45, 50, 0.10),
        ("b2-0.10", (0.14, -0.2, 0.90), -90, 5, 5.0, 45, 0.06),
        ("b3-0.10", (-0.12, -0.3, 0.92), -90, 3, 4.1, 45, 0.08),
        ("b4-0.10", (0.30, -0.2, 0.72), -90, 9, 5.9, 45, 0.06),
        ("b5-0.10", (-0.18, -0.2, 0.74), -90, 8, 5.4, 45, 0.06),
        ("m:have-0.12", (0.08, 0.0, 0.76), -90, 6, 5.1, 45, 0.06),
        ("b6-0.10", (0.0, -0.4, 0.46), -90, 6, 2.5, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.84), -90, 5, 5.0, 45, 0.12),
        ("b8-0.10", (0.10, -0.2, 0.74), -90, 6, 4.6, 45, 0.10),
        ("m:really-0.12", (0.0, -0.3, 0.98), -90, 3, 2.2, 45, 0.10),
        ("m:got-0.12", (0.03, -0.35, 1.08), -90, 1, 1.05, 60, 0.12),
        ("b9-0.10", (0.0, -0.2, 0.86), -90, 4, 3.4, 45, 0.10),
        (None, (0.0, -0.3, 0.44), -90, 9, 3.3, 45, 0.08),
    ],
    sfx=[("0.45", "boing.wav", 0.05), ("m:letme+0.2", "zip-up.wav", 0.04), ("m:turned+0.1", "wind_mighty.wav", 0.03), ("m:table+0.02", "clonk_big.wav", 0.12), ("m:table+0.25", "clonk.wav", 0.09), ("m:jarx+0.35", "clonk.wav", 0.10), ("m:jarx+0.66", "chains_fall.wav", 0.10), ("m:p1+0.0", "squeak.wav", 0.05), ("m:p2+0.0", "squeak.wav", 0.06), ("m:p3+0.0", "squeak.wav", 0.07), ("m:pop+0.0", "boing.wav", 0.14), ("m:pop+0.45", "clonk_big.wav", 0.09), ("b8+0.75", "sparkle.wav", 0.08), ("m:gently+0.4", "sparkle.wav", 0.08)],
)

if __name__ == "__main__":
    stage.main(EP)

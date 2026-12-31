"""Little Lamb Stories EP95: Philip and the man in the chariot (Acts 8:26-39). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(road=("dA", "dB"), cart=("dA", "dB", "hor", "car"), water=("lk", "dA", "dB"), out=())
WHO = ("phil", "eth", "ang", "pip")
THINGS = ("wingsA", "aura", "circ", "scr", "scr2", "sunP", "pa", "pb", "bo1", "bo2", "lambP", "gleam", "rays", "ringA", "ringB", "splash", "gold")
place = places(SETS, WHO, THINGS)
HX = 1.60                                    # the horse; its carriage then stands round x = 0
SEATA, SEATB = 1.22, 1.94                    # the two seats on the bench, behind the horse


def machinery(st, t):
    P, M = st.P, st.P.stage_matrix()
    c = st.state["hor"]
    if c["vis"] > 0.5:
        P.horse_pose(st.A["hor"]["root"], t, c["look"])
        P.roll_wheels(st.A["car"]["root"], 1.25 * t * (1.0 if c["look"] > 0.1 else 0.0))
    if st.state["circ"]["vis"] > 0.5 and st.state["eth"]["s"] > 0.1:
        st.A["circ"]["root"].matrix_world = st.A["eth"]["head"].matrix_world @ M.Translation((0, 0.0, 0.200))
    for n in ("pa", "pb", "bo1", "bo2"):               # the road runs past while they ride
        c = st.state[n]
        if c["vis"] > 0.5 and c["look"] > 0.1:
            st.A[n]["root"].location.x = (c["x"] - 0.95 * t) % 7.6 - 3.8


def desert(t):
    return thing(t, "dA", -1.9, 2.6, 0.2, 1.0) + thing(t, "dB", 2.0, 2.9, -0.2, 1.1)


def ride(t, walk=1.0, hx=HX, y=0.35):
    """The carriage; while it rolls, the palms go by."""
    k = desert(t) + thing(t, "hor", hx, y, PI2, 1.0, look=walk) + thing(t, "car", 0.0, 0.0, 0.0, 1.0, hold="hor.robe")
    if walk > 0.1:
        for n, x, yy, s in (("pa", 0.5, 1.9, 1.0), ("pb", 4.2, 2.2, 1.1), ("bo1", 2.6, 1.5, 0.5), ("bo2", 6.0, -0.95, 0.35)):
            k += thing(t, n, x, yy, 0.4, s, look=1.0)
    return k


def seated(t, n, at, face=-PI2, **ch):
    return who(t, n, 0.20, at, face, **{**dict(kneel=0.62, z=0.50, hold="hor.robe"), **ch})


def eth(t, at=SEATA, **ch):
    return seated(t, "eth", at, **ch) + thing(t, "circ", 0.0, 0.0)


def scroll(t, n="scr", w="eth", z=0.46, x=0.0, y=-0.438):
    return held(t, n, f"{w}.robe", x, y, z, 1.0)


def angel(t, x, y, face, **ch):
    return who(t, "ang", x, y, face, **ch) + held(t, "wingsA", "ang.robe", 0.0, 0.10, 0.02, 1.0) + held(t, "aura", "ang.robe", 0.0, 0.40, 0.95, 1.0)


EP = dict(
    slug="philip", title="THE MAN READING IN THE CHARIOT", ref="Acts 8",
    verse=["\u201cUnderstandest thou what thou readest?", "\u2026How can I, except some man should guide me?\u201d"],
    verse_ref="ACTS 8:30\u201331 (KJV)",
    vo=dict(
        text=("An angel sent him to an empty road. And he didn't say why.\n"
              "So Philip went. It was hot. It was desert. And then... here came a chariot.\n"
              "Inside was a very important man. He took care of all the gold, for the queen of Ethiopia. And he was reading the Bible, out loud.\n"
              "And God's Spirit told Philip, \"Go over to that chariot.\" So Philip ran!\n"
              "And he was still running, when he asked, \"Do you understand what you're reading?\"\n"
              "And the important man didn't pretend. \"How can I? Nobody ever explained it to me. Come up here. Sit with me.\"\n"
              "He was reading about a lamb, that never said a word. \"Who is this about?\" And Philip told him about Jesus.\n"
              "And then the man said, \"Look! Water! What's stopping me?\" And they both went down into the water, and Philip baptized him.\n"
              "And he went home so happy. All the way to Ethiopia.\n"
              "What question have you always been afraid to ask?"),
        beats=["An angel sent him", "So Philip went. It", "Inside was a very", "And God's Spirit told", "And he was still", "And the important man", "He was reading about", "And then the man", "And he went home", "What question have you"],
        marks={"why": "And he didn't say", "went": "So Philip went", "hot": "It was hot", "des": "It was desert", "here": "here came", "inside": "Inside was", "gold": "He took care", "read": "And he was reading", "told": "And God's Spirit", "go": "Go over", "ran": "So Philip ran", "asked": "Do you understand", "pret": "And the important", "how": "How can I", "nobody": "Nobody ever", "come": "Come up here", "sit": "Sit with", "lamb": "He was reading about", "who": "Who is this", "jesus": "And Philip told", "look": "Look! Water", "stop": "What's stopping", "down": "And they both", "bap": "and Philip bap", "home": "And he went home", "all": "All the way", "what": "What question", "ask": "afraid to"},
        hold=3.6),
    music=dict(sad="m:nobody", resolve="m:down"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "dusk", 0.04), ("m:went-0.12", "story", 0.04), ("m:lamb-0.12", "dusk", 0.04), ("m:who-0.12", "story", 0.04), ("m:down-0.12", "morning", 0.04), ("m:home-0.12", "dusk", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[],
    clip_ok=[(n, "*") for n in THINGS + ("dA", "dB", "hor", "car", "lk")] + [("phil", "eth")],
    touch=[("phil", "eth")],
    set=dict(road=False, desert=True, hills=0, stones=0, trees=[], sun=None, clouds=[(-1.6, 4.4, 4.5, 0.8), (1.7, 4.5, 5.0, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.4)],
             decor=[("mound", dict(at=(-2.0, 4.15), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.30), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 4.1), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        phil=dict(preset="man3", robe=(0.34, 0.44, 0.28), brows=True, s=0.0), eth=dict(preset="man4", robe=(0.44, 0.14, 0.36), skin=(0.27, 0.165, 0.11), hair=(0.05, 0.035, 0.03), beard=True, beard_col=(0.05, 0.035, 0.03), sash=(0.88, 0.66, 0.24), brows=True, s=0.0),
        ang=dict(preset="man4", robe=(0.96, 0.94, 0.88), skin=(0.76, 0.56, 0.40), hair=(0.62, 0.44, 0.22), beard=False, sash=(0.92, 0.76, 0.36), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        dA=dict(kind="dune", vis=0.0), dB=dict(kind="dune", vis=0.0), hor=dict(kind="horse", vis=0.0, args=dict(war=False)), car=dict(kind="royalcart", vis=0.0), lk=dict(kind="lake", vis=0.0, args=dict(rx=3.4, ry=1.35)),
        wingsA=dict(kind="wings", vis=0.0), aura=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.42, count=50, size=0.35)), circ=dict(kind="circlet", vis=0.0), scr=dict(kind="scroll", vis=0.0), scr2=dict(kind="scroll", vis=0.0), sunP=dict(kind="sunball", vis=0.0),
        pa=dict(kind="palm", vis=0.0), pb=dict(kind="palm", vis=0.0), bo1=dict(kind="boulder", vis=0.0), bo2=dict(kind="boulder", vis=0.0), lambP=dict(kind="sheep", vis=0.0), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), rays=dict(kind="glow", vis=0.0, args=dict(power=22.0, r=0.25, count=36, size=0.3)),
        ringA=dict(kind="ripple", vis=0.0), ringB=dict(kind="ripple", vis=0.0), splash=dict(kind="splash", vis=0.0), gold=dict(kind="goldhill", vis=0.0),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=14.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # an empty road
        *place("0", "road", "phil", "ang", things=("wingsA", "aura")), *desert("0"), *angel("0", -0.48, 0.10, PI2 - 0.55, armL=(-0.6, 0.2)), *who("0", "phil", 0.48, 0.0, -PI2 + 0.45, arms=(-0.8, 0.4), head=(-0.08, 0, 0)), ("0.4", "ang", dict(armR=(-1.55, 0.75)), 0.35), ("0.9", "phil", dict(head=(-0.05, 0, 0.0)), 0.3),
        *place("m:why-0.12", "road", "phil"), *desert("m:why-0.12"), *who("m:why-0.12", "phil", 0.0, -0.25, 0.10), ("m:why+0.3", "phil", dict(arms=(-1.2, 0.80), head=(0, 0.16, 0)), 0.3), ("m:why+1.2", "phil", dict(arms=(-0.3, 0.2), head=(0, 0, 0.8)), 0.4),
        # it was hot
        *place("m:went-0.12", "road", "phil", things=("sunP", "bo1")), *desert("m:went-0.12"), *thing("m:went-0.12", "sunP", 0.75, 3.4, 0.0, 1.0, 2.75), *thing("m:went-0.12", "bo1", 0.75, 0.75, 0.0, 0.5), *who("m:went-0.12", "phil", -0.95, -0.15, PI2 - 0.15), *run("m:went-0.05", "phil", -0.95, -0.15, 0.05, -0.15, 3.6, 0.03, 0.30), ("m:hot+0.2", "phil", dict(armR=(-2.2, -0.30), head=(0.15, 0, 0)), 0.3), ("m:des+0.0", "phil", dict(armR=(-0.3, 0.2), face=0.2, sad=0.6), 0.3),
        *place("m:here-0.9", "cart", "phil", "eth", things=("circ", "pa", "sunP")), *desert("m:here-0.9"), *thing("m:here-0.9", "hor", 3.6, 1.25, -PI2 + 0.0, 0.80, look=1.0), ("m:here-0.9", "hor", dict(x=-2.4, rz=PI2), 0.04), *thing("m:here-0.9", "car", 0.0, 0.0, 0.0, 1.0, hold="hor.robe"), *eth("m:here-0.9"), ("m:here-0.9", "pa", dict(vis=0.0), 0.04), *who("m:here-0.9", "phil", 0.62, -0.45, PI - 0.4), ("m:here-0.86", "hor", dict(x=0.95), 2.0), ("m:here-0.3", "phil", dict(face=PI + 0.5), 0.3), *hop("m:here+0.1", "phil", 1, 0.07, 0.14),
        # a very important man
        *place("m:inside-0.12", "cart", "eth", things=("circ", "scr", "pa", "pb", "bo1", "bo2")), *ride("m:inside-0.12"), *eth("m:inside-0.12", 1.58, armR=(-0.9, -0.05), armL=(-0.9, -0.05), proud=0.6), ("m:inside-0.12", "scr", dict(vis=0.0), 0.04), ("m:inside+0.9", "eth", dict(head=(0, 0, 0.35)), 0.4), ("m:inside+1.8", "eth", dict(head=(0, 0, -0.2)), 0.4),
        *place("m:gold-0.12", "road", "eth", things=("circ", "gold")), *desert("m:gold-0.12"), *thing("m:gold-0.12", "gold", 0.0, 0.62, 0.0, 1.0), *who("m:gold-0.12", "eth", 0.0, -0.45, 0.0, hold=None, arms=(-1.3, 0.85), proud=0.6), *thing("m:gold-0.12", "circ", 0.0, 0.0), ("m:gold+1.2", "eth", dict(arms="hips"), 0.3),
        *place("m:read-0.12", "cart", "eth", things=("circ", "scr", "pa", "pb", "bo1", "bo2")), *ride("m:read-0.12"), *eth("m:read-0.12", 1.58, arms=(-1.25, -0.10), head=(0.18, 0, 0)), *scroll("m:read-0.12"), *[(f"m:read+{0.2 + 0.4 * i:.1f}", "eth", dict(head=(0.18, 0, 0.22 if i % 2 else -0.22)), 0.38) for i in range(5)],
        # so Philip ran
        *place("m:told-0.12", "road", "phil", things=("rays",)), *desert("m:told-0.12"), *who("m:told-0.12", "phil", 0.0, -0.10, -0.30, head=(-0.20, 0, 0)), *thing("m:told-0.12", "rays", -0.52, -0.35, 0.0, 1.0, 1.70, lit=0.8), ("m:go-0.05", "phil", dict(face=PI2 - 0.5, head=(0, 0, 0)), 0.3), ("m:go+0.4", "rays", dict(lit=1.2), 0.3),
        *run("m:ran-0.1", "phil", 0.0, -0.10, 1.5, -0.10, 0.9, 0.09, 0.11),
        # still running, he asked
        *place("m:ran+0.65", "cart", "eth", "phil", things=("circ", "scr", "pa", "pb", "bo1", "bo2")), *ride("m:ran+0.65"), *eth("m:ran+0.65", 1.42, arms=(-1.25, -0.10), head=(0.18, 0, 0)), *scroll("m:ran+0.65"), *who("m:ran+0.65", "phil", -0.86, -0.42, PI2 - 0.30, s=0.96), *[(f"m:ran+{0.70 + 0.12 * i:.2f}", "phil", dict(z=0.09 if i % 2 == 0 else 0.0, rz=0.05 if i % 4 < 2 else -0.05), 0.11) for i in range(52)], ("m:asked-0.1", "phil", dict(armL=(-1.9, 0.3), head=(-0.18, 0, 0.0)), 0.25), ("m:asked+0.5", "eth", dict(head=(0.10, 0, -0.75)), 0.3),
        # how can I?
        *place("m:pret-0.12", "cart", "eth", things=("circ", "scr")), *ride("m:pret-0.12", 0.0), *eth("m:pret-0.12", 1.58, arms=(-1.25, -0.10), head=(0.05, 0, -0.4)), *scroll("m:pret-0.12"), *shake("m:pret+1.2", "eth", 4, 0.18, 0.2), ("m:how-0.1", "eth", dict(arms=(-1.2, 0.80), sad=0.8, head=(0, 0.16, -0.3)), 0.3), ("m:how-0.10", "scr", dict(hold="eth.L", x=0.0, y=-0.066, z=-0.02), 0.04), ("m:nobody+0.0", "eth", dict(arms=(-0.8, 0.2), head=(0.25, 0, 0)), 0.4),
        *place("m:come-0.12", "cart", "eth", "phil", things=("circ", "scr")), *ride("m:come-0.12", 0.0), *eth("m:come-0.12", SEATA, armL=(-0.8, 0.1), armR=(-1.5, 0.45), joy=0.6, head=(0.05, 0, -0.6)), *scroll("m:come-0.12", z=0.30, x=-0.05), *who("m:come-0.12", "phil", -0.62, -0.62, PI - 0.2, head=(-0.1, 0, 0)), ("m:come+0.25", "phil", dict(z=0.62, y=-0.15), 0.28), ("m:come+0.55", "phil", dict(hold="hor.robe", x=-0.50, y=2.22, z=0.67, face=PI2 - 0.2), 0.001), ("m:come+0.56", "phil", dict(x=0.20, y=SEATB, z=0.50, face=-PI2 + 0.3, kneel=0.62), 0.36), ("m:sit+0.2", "eth", dict(head=(0, 0, -0.5), armR=(-0.8, 0.1)), 0.3),
        # a lamb that never said a word
        *place("m:lamb-0.12", "road", things=("lambP", "gleam")), *desert("m:lamb-0.12"), *thing("m:lamb-0.12", "lambP", 0.0, -0.15, 0.35, 1.1), *thing("m:lamb-0.12", "gleam", 0.0, 0.1, 0.0, 1.2, 0.9, lit=0.6),
        *place("m:who-0.12", "cart", "eth", "phil", things=("circ", "scr")), *ride("m:who-0.12", 0.0), *eth("m:who-0.12", SEATA, arms=(-1.2, -0.05), head=(0.10, 0, -0.55)), *seated("m:who-0.12", "phil", SEATB, armL=(-1.4, 0.15), head=(0.12, 0, 0.5)), *scroll("m:who-0.12", z=0.44), ("m:jesus-0.1", "phil", dict(armR=(-2.0, 0.35), armL=(-1.2, 0.35), joy=1.0, head=(-0.05, 0, 0.5)), 0.35), *[(f"m:jesus+{0.4 + 0.45 * i:.2f}", "phil", dict(armR=(-1.4 if i % 2 == 0 else -2.0, 0.35)), 0.4) for i in range(3)], ("m:jesus+0.6", "eth", dict(joy=1.0), 0.4),
        # look, water!
        *place("m:look-1.45", "cart", "eth", "phil", things=("circ", "pa", "pb", "bo1", "bo2")), *ride("m:look-1.45"), *eth("m:look-1.45", SEATA, joy=0.6), *seated("m:look-1.45", "phil", SEATB, joy=0.6), ("m:look-0.1", "eth", dict(kneel=0.0, z=0.47, x=0.0, armL=(-1.9, 0.5), joy=1.0, head=(0, 0, 0.35)), 0.25), ("m:stop+0.0", "eth", dict(arms=(-1.3, 0.6), head=(0, 0, -0.55)), 0.3),
        *place("m:down-0.12", "water", "eth", "phil", things=("circ", "ringA", "ringB", "pa", "pb", "splash")), *desert("m:down-0.12"), *thing("m:down-0.12", "lk", 0.0, 0.35), *thing("m:down-0.12", "pa", -1.15, 2.0, 0.0, 1.0, look=0.0), *thing("m:down-0.12", "pb", 1.25, 2.1, 0.8, 1.05, look=0.0), ("m:down-0.12", "circ", dict(vis=0.0), 0.04), *who("m:down-0.12", "eth", 0.34, 0.25, -PI2 + 0.5, z=0.0, hold=None, joy=0.8), *who("m:down-0.12", "phil", -0.34, 0.30, PI2 - 0.5, z=0.0, hold=None, joy=0.6), ("m:down+0.1", "eth", dict(z=-0.36), 1.3), ("m:down+0.0", "phil", dict(z=-0.36), 1.3), *thing("m:down-0.12", "ringA", 0.34, 0.25, 0.0, 0.8, 0.03), *thing("m:down-0.12", "ringB", -0.34, 0.30, 0.0, 0.8, 0.03), ("m:down-0.12", "splash", dict(vis=0.0), 0.04),
        ("m:bap-0.5", "phil", dict(armL=(-1.45, 0.05), armR=(-1.3, 0.25)), 0.4), ("m:bap-0.1", "eth", dict(z=-1.00, eyes=1.0, arms=(-1.75, -0.32)), 0.5), *thing("m:bap+0.30", "splash", 0.34, 0.10, 0.0, 0.6, 0.02), ("m:bap+0.75", "splash", dict(s=0.0), 0.3), ("m:bap+0.6", "eth", dict(z=-0.36, eyes=0.0, joy=1.0, arms=(-2.5, 0.45), face=-0.3), 0.35), ("m:bap+0.9", "phil", dict(arms=(-2.4, 0.45), joy=1.0, face=0.3), 0.3),
        # home so happy
        *place("m:home-0.12", "cart", "eth", things=("circ", "scr", "pa", "pb", "bo1", "bo2")), *ride("m:home-0.12"), *eth("m:home-0.12", 1.58, joy=1.0, arms=(-2.4, 0.45)), ("m:home-0.12", "scr", dict(vis=0.0), 0.04), *[(f"m:home+{0.2 + 0.3 * i:.1f}", "eth", dict(ry=0.0, rz=0.09 if i % 2 else -0.09), 0.28) for i in range(8)], ("m:all+0.0", "eth", dict(arms=(-1.2, 0.8)), 0.4),
        # what question?
        *place("b9-0.10", "road", "pip", things=("scr2", "pa")), *desert("b9-0.10"), *thing("b9-0.10", "pa", 1.05, 1.3, 0.0, 0.9, look=0.0), *pip("b9-0.10", -0.10, -0.40, PI2 - 0.5, s=0.72, head=(0.2, 0, 0)), ("b9-0.10", "scr2", dict(vis=1.0, x=0.48, y=-0.42, z=0.06, s=1.0, rx=-1.35, rz=0.3), 0.04), ("m:what+0.8", "pip", dict(face=0.10, look=0.2, head=(0, 0, 0)), 0.45),
    ],
    shots=[
        ("m:why-0.12", (0.0, 0.0, 0.92), -90, 4, 4.0, 45, 0.08),
        ("m:went-0.12", (0.0, 0.0, 0.92), -90, 5, 4.2, 45, 0.04),
        ("m:here-0.9", (0.0, 0.2, 1.06), -90, 3, 4.8, 45, 0.08),
        ("m:inside-0.12", (0.0, 0.3, 0.96), -90, 5, 5.6, 45, 0.08),
        ("m:gold-0.12", (0.02, 0.3, 1.18), -90, 3, 3.9, 45, 0.06),
        ("m:read-0.12", (0.0, 0.0, 0.92), -90, 5, 4.2, 45, 0.05),
        ("m:told-0.12", (0.02, 0.3, 1.16), -90, 3, 3.4, 45, 0.05),
        ("m:ran+0.65", (-0.05, 0.0, 0.96), -90, 4, 4.2, 45, 0.05),
        ("m:pret-0.12", (-0.18, 0.1, 1.04), -90, 4, 4.7, 45, 0.06),
        ("m:come-0.12", (0.02, 0.3, 1.18), -90, 3, 3.2, 45, 0.08),
        ("m:lamb-0.12", (0.0, 0.1, 1.06), -90, 5, 4.7, 45, 0.05),
        ("m:who-0.12", (0.0, 0.0, 0.62), -90, 6, 3.4, 45, 0.10),
        ("m:look-1.45", (0.02, 0.3, 1.16), -90, 4, 3.8, 45, 0.06),
        ("m:down-0.12", (0.02, 0.3, 1.22), -90, 4, 4.6, 45, 0.05),
        ("m:home-0.12", (0.0, 0.2, 0.74), -90, 7, 4.2, 45, 0.08),
        ("b9-0.10", (0.10, 0.3, 1.10), -90, 5, 5.2, 45, -0.20),
        (None, (0.08, 0.0, 0.58), -90, 9, 4.0, 45, 0.08),
    ],
    sfx=[("0.1", "sparkle.wav", 0.06), ("m:go-0.1", "sparkle.wav", 0.05), ("m:ran-0.05", "zip-up.wav", 0.05), ("m:come+0.3", "boing.wav", 0.04), ("m:look-0.05", "ding.wav", 0.07), ("m:bap+0.30", "splash.wav", 0.10), ("m:bap+0.65", "sparkle.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
